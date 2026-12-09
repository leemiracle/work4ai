# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the task_vectors repository, which implements the **Task Arithmetic** paradigm for editing neural network behavior through weight-space operations. The system enables modification of pretrained models without retraining by computing and manipulating **task vectors**—directional changes in model weights that correspond to specific task adaptations.

This page covers:
- The fundamental concept of task arithmetic and task vectors
- High-level system architecture and workflow
- Core components and their relationships
- Supported arithmetic operations and their effects

For detailed implementation guides, see [Getting Started](#2). For in-depth explanations of task vector operations, see [Core Concepts: Task Vectors and Task Arithmetic](#3). For practical usage patterns, see [Usage Examples and Workflows](#7).

**Sources:** [README.md:1-16]()

---

## What is Task Arithmetic?

Task arithmetic is a paradigm for steering neural network behavior by performing **arithmetic operations on task vectors in weight space**. Rather than retraining models or requiring access to training data, task arithmetic enables direct manipulation of model capabilities through vector operations.

### Key Concept: Task Vectors

A **task vector** represents the directional change in model weights that improves performance on a specific task. It is computed as:

```
task_vector = finetuned_weights - pretrained_weights
```

This weight difference captures the knowledge acquired during task-specific fine-tuning. The `TaskVector` class in [src/task_vectors.py:4-62]() implements this concept, storing the weight differences and providing methods for manipulation.

### Supported Operations

| Operation | Syntax | Effect | Code Reference |
|-----------|--------|--------|----------------|
| **Negation** | `-task_vector` | Degrades performance on target task | [src/task_vectors.py:41-47]() |
| **Addition** | `tv_a + tv_b` | Combines capabilities from multiple tasks | [src/task_vectors.py:25-39]() |
| **Summation** | `sum([tv_a, tv_b, ...])` | Aggregates multiple task vectors | [src/task_vectors.py:36-39]() |
| **Analogy** | `tv_c + tv_b - tv_a` | Transfers knowledge using analogy relationships (A:B :: C:D) | Composition of operators |

**Sources:** [README.md:6-16](), [src/task_vectors.py:4-62]()

---

## Core Paradigm and Workflow

The following diagram illustrates the complete task arithmetic workflow, mapping concepts to specific code entities:

```mermaid
graph TB
    subgraph "Checkpoint Creation"
        PT["Pretrained Model<br/>checkpoint: zeroshot.pt"]
        FT["Fine-tune on Task<br/>src/finetune.py"]
        FT_PT["Finetuned Model<br/>checkpoint: finetuned.pt"]
    end
    
    subgraph "Task Vector Extraction"
        TV_INIT["TaskVector.__init__()<br/>src/task_vectors.py:5-23"]
        TV_OBJ["TaskVector Object<br/>self.vector: dict of tensors"]
    end
    
    subgraph "Arithmetic Operations"
        TV_NEG["__neg__()<br/>line 41-47"]
        TV_ADD["__add__()<br/>line 25-34"]
        TV_SUM["sum() with __radd__()<br/>line 36-39"]
        TV_RESULT["Modified TaskVector"]
    end
    
    subgraph "Model Application"
        TV_APPLY["apply_to(checkpoint, scaling_coef)<br/>line 49-61"]
        MOD_MODEL["Modified Model<br/>ImageEncoder instance"]
    end
    
    subgraph "Evaluation"
        EVAL["eval_single_dataset()<br/>src/eval.py"]
        METRICS["Performance Metrics<br/>accuracy on target tasks"]
    end
    
    PT --> FT
    FT --> FT_PT
    PT --> TV_INIT
    FT_PT --> TV_INIT
    TV_INIT --> TV_OBJ
    
    TV_OBJ --> TV_NEG
    TV_OBJ --> TV_ADD
    TV_OBJ --> TV_SUM
    TV_NEG --> TV_RESULT
    TV_ADD --> TV_RESULT
    TV_SUM --> TV_RESULT
    
    TV_RESULT --> TV_APPLY
    PT --> TV_APPLY
    TV_APPLY --> MOD_MODEL
    MOD_MODEL --> EVAL
    EVAL --> METRICS
```

**Workflow Steps:**

1. **Checkpoint Creation**: Fine-tune a pretrained model on a specific task using `src/finetune.py`, producing both `zeroshot.pt` (pretrained) and `finetuned.pt` checkpoints
2. **Task Vector Extraction**: Initialize a `TaskVector` object by passing checkpoint paths to `TaskVector.__init__()`, which computes weight differences
3. **Arithmetic Operations**: Apply negation (`__neg__`), addition (`__add__`), or summation (`__radd__`) to create modified task vectors
4. **Model Application**: Use `apply_to()` to add the task vector to a pretrained model's weights, optionally scaled by a coefficient
5. **Evaluation**: Assess modified model performance using `eval_single_dataset()` from [src/eval.py]()

**Sources:** [README.md:34-66](), [src/task_vectors.py:4-62]()

---

## System Architecture

The repository is organized into five major subsystems:

```mermaid
graph TB
    subgraph "1. Core Task Arithmetic"
        TV_CLASS["TaskVector<br/>src/task_vectors.py"]
    end
    
    subgraph "2. Model Architecture"
        IMG_ENC["ImageEncoder<br/>src/modeling.py"]
        CLS_HEAD["ClassificationHead<br/>src/heads.py"]
        IMG_CLS["ImageClassifier<br/>src/modeling.py"]
    end
    
    subgraph "3. Training Pipeline"
        FINETUNE["finetune()<br/>src/finetune.py"]
        ARGS["parse_arguments()<br/>src/args.py"]
    end
    
    subgraph "4. Evaluation Pipeline"
        EVAL_FN["eval_single_dataset()<br/>src/eval.py"]
    end
    
    subgraph "5. Dataset Management"
        REGISTRY["get_dataset()<br/>src/datasets/registry.py"]
        LOADERS["Dataset Loaders<br/>CIFAR, ImageNet, etc.<br/>src/datasets/*.py"]
        TEMPLATES["Dataset Templates<br/>src/datasets/templates.py"]
    end
    
    TV_CLASS --> IMG_ENC
    IMG_ENC --> IMG_CLS
    CLS_HEAD --> IMG_CLS
    
    FINETUNE --> IMG_CLS
    FINETUNE --> REGISTRY
    FINETUNE --> ARGS
    
    EVAL_FN --> IMG_CLS
    EVAL_FN --> REGISTRY
    EVAL_FN --> ARGS
    
    REGISTRY --> LOADERS
    TEMPLATES --> CLS_HEAD
```

### Component Responsibilities

| Subsystem | Primary Components | Responsibility |
|-----------|-------------------|----------------|
| **Core Task Arithmetic** | `TaskVector` class | Compute weight differences, implement arithmetic operators, apply vectors to models |
| **Model Architecture** | `ImageEncoder`, `ClassificationHead`, `ImageClassifier` | Wrap OpenCLIP models, create zero-shot classification heads, combine components |
| **Training Pipeline** | `finetune()`, `parse_arguments()` | Fine-tune models on tasks, manage configuration |
| **Evaluation Pipeline** | `eval_single_dataset()` | Measure model performance on datasets |
| **Dataset Management** | `get_dataset()`, dataset loaders, templates | Registry pattern for dataset access, text templates for zero-shot classification |

**Sources:** [README.md:17-136](), [src/task_vectors.py:4-62]()

---

## Key Components: Code Entity Mapping

This section maps high-level concepts to specific code entities.

### TaskVector Class

```mermaid
classDiagram
    class TaskVector {
        +dict vector
        +__init__(pretrained_checkpoint, finetuned_checkpoint, vector)
        +__add__(other) TaskVector
        +__radd__(other) TaskVector
        +__neg__() TaskVector
        +apply_to(pretrained_checkpoint, scaling_coef) model
    }
    
    class ModelState {
        <<PyTorch StateDict>>
        +dict parameters
    }
    
    TaskVector "computes difference" ..> ModelState : pretrained_state_dict
    TaskVector "computes difference" ..> ModelState : finetuned_state_dict
    TaskVector "applies to" ..> ModelState : modifies weights
```

**Key Methods:**

- **`__init__()`** [src/task_vectors.py:5-23](): Loads two checkpoints and computes `self.vector` as weight differences, skipping integer/byte tensors
- **`__add__()`** [src/task_vectors.py:25-34](): Element-wise addition of weight differences across matching keys
- **`__neg__()`** [src/task_vectors.py:41-47](): Element-wise negation of all weight differences
- **`apply_to()`** [src/task_vectors.py:49-61](): Loads pretrained model, adds scaled task vector to weights, returns modified model

**Sources:** [src/task_vectors.py:4-62]()

### Model Components

```mermaid
graph LR
    subgraph "Model Hierarchy"
        OPENCLIP["OpenCLIP Models<br/>ViT-B/32, ViT-B/16, ViT-L/14"]
        IMG_ENC["ImageEncoder<br/>wraps OpenCLIP model<br/>src/modeling.py"]
        CLS_HEAD["ClassificationHead<br/>built from text embeddings<br/>src/heads.py"]
        IMG_CLS["ImageClassifier<br/>combines encoder + head<br/>src/modeling.py"]
    end
    
    OPENCLIP --> IMG_ENC
    IMG_ENC --> IMG_CLS
    CLS_HEAD --> IMG_CLS
```

**Component Descriptions:**

| Component | File | Purpose |
|-----------|------|---------|
| `ImageEncoder` | [src/modeling.py]() | Wraps OpenCLIP vision encoder for feature extraction |
| `ClassificationHead` | [src/heads.py]() | Zero-shot classification head built from text embeddings |
| `ImageClassifier` | [src/modeling.py]() | Complete classifier combining encoder and head |
| `MultiHeadImageClassifier` | [src/modeling.py]() | Multi-task classifier with multiple heads sharing one encoder |

**Sources:** Diagram 1, 4 in system architecture overview

### Dataset Registry System

```mermaid
graph TB
    GET_DS["get_dataset(dataset_name, preprocess, location, batch_size)<br/>src/datasets/registry.py"]
    REGISTRY_MAP["_DATASETS = {<br/>'MNIST': MNIST,<br/>'CIFAR10': CIFAR10,<br/>'ImageNet': ImageNet,<br/>...}"]
    DS_CLASS["Dataset Class<br/>with get_train_sampler()<br/>get_test_loader()"]
    LOADERS["PyTorch DataLoader<br/>train_loader, test_loader"]
    
    GET_DS --> REGISTRY_MAP
    REGISTRY_MAP --> DS_CLASS
    DS_CLASS --> LOADERS
```

The registry pattern in [src/datasets/registry.py]() provides a centralized interface for accessing 12+ dataset implementations. Each dataset class implements `get_train_sampler()` and `get_test_loader()` methods returning PyTorch data loaders.

**Supported Datasets:** CIFAR10, CIFAR100, MNIST, ImageNet, Stanford Cars, DTD, EuroSAT, GTSRB, RESISC45, SUN397, SVHN, and others. See [Supported Datasets](#5.3) for complete list.

**Sources:** Diagram 3 in system architecture overview, [src/datasets/registry.py]()

---

## Arithmetic Operations: Effects on Model Behavior

The following table summarizes how each arithmetic operation affects model behavior:

| Operation | Mathematical Form | Implementation | Effect on Model | Use Case |
|-----------|------------------|----------------|-----------------|----------|
| **Identity** | `tv` | Direct application | Improves performance on task | Standard fine-tuning |
| **Negation** | `-tv` | `__neg__()` | Degrades performance on task, preserves control task performance | Remove unwanted behaviors (e.g., unlearning biases) |
| **Addition** | `tv_a + tv_b` | `__add__()` | Improves performance on both tasks simultaneously | Multi-task learning without joint training |
| **Summation** | `Σ tv_i` | `sum()` via `__radd__()` | Aggregates multiple task capabilities | Combine many tasks at once |
| **Analogy** | `tv_c + tv_b - tv_a` | Composition | Transfers knowledge using A:B :: C:D pattern | Zero-shot task adaptation |

**Scaling Coefficients:** All operations support optional scaling via the `scaling_coef` parameter in `apply_to()`. This controls the magnitude of the task vector's effect on the base model.

**Sources:** [README.md:45-66](), [src/task_vectors.py:25-61]()

---

## Basic Usage Pattern

The typical workflow for using task vectors involves the following code pattern:

```python
from task_vectors import TaskVector
from eval import eval_single_dataset
from args import parse_arguments

# Step 1: Configuration
args = parse_arguments()
args.data_location = '/path/to/data'
args.model = 'ViT-L-14'

# Step 2: Create task vector from checkpoints
pretrained_checkpoint = 'checkpoints/ViT-L-14/zeroshot.pt'
finetuned_checkpoint = 'checkpoints/ViT-L-14/MNIST/finetuned.pt'
task_vector = TaskVector(pretrained_checkpoint, finetuned_checkpoint)

# Step 3: Apply arithmetic operations
modified_vector = -task_vector  # or task_vector_a + task_vector_b

# Step 4: Apply to pretrained model
image_encoder = modified_vector.apply_to(pretrained_checkpoint, scaling_coef=0.5)

# Step 5: Evaluate
eval_single_dataset(image_encoder, 'MNIST', args)
```

This pattern is demonstrated in [README.md:76-136]() with examples for negation and addition operations.

**Sources:** [README.md:76-136]()

---

## Checkpoints and Model Support

The system operates on pretrained OpenCLIP models with the following architectures:

| Model | Architecture | Parameters | Checkpoint Format |
|-------|--------------|-----------|-------------------|
| ViT-B/32 | Vision Transformer Base, patch size 32 | ~88M | `{model_name}/zeroshot.pt` (pretrained)<br/>`{model_name}/{dataset}/finetuned.pt` (task-specific) |
| ViT-B/16 | Vision Transformer Base, patch size 16 | ~88M | Same as above |
| ViT-L/14 | Vision Transformer Large, patch size 14 | ~304M | Same as above |

Pre-finetuned checkpoints are available for eight tasks: Stanford Cars, DTD, EuroSAT, GTSRB, MNIST, RESISC45, SUN397, and SVHN. See [README.md:68-72]() for download links.

**Sources:** [README.md:68-72](), [README.md:86-92]()

---

## System Dependencies

The task_vectors repository is built on the following core dependencies:

```mermaid
graph TB
    TASK_VEC["task_vectors repository"]
    
    PYTORCH["PyTorch<br/>Neural network framework"]
    OPENCLIP["OpenCLIP<br/>Pretrained vision-language models"]
    TORCHVISION["TorchVision<br/>Dataset utilities, transforms"]
    NUMPY["NumPy<br/>Numerical operations"]
    SCIPY["SciPy<br/>Scientific computing"]
    
    TASK_VEC --> PYTORCH
    TASK_VEC --> OPENCLIP
    TASK_VEC --> TORCHVISION
    TASK_VEC --> NUMPY
    TASK_VEC --> SCIPY
```

Environment configuration is specified in `environment.yml`. See [Installation and Environment](#2.1) for setup instructions.

**Sources:** Diagram 4 in system architecture overview

---

## Next Steps

For detailed information on specific components:

- **Setup and Installation**: [Getting Started](#2)
- **Task Vector Implementation Details**: [Core Concepts: Task Vectors and Task Arithmetic](#3)
- **Model Architecture**: [Model Architecture](#4)
- **Dataset Configuration**: [Dataset Management](#5)
- **Training Models**: [Training and Evaluation](#6)
- **Practical Examples**: [Usage Examples and Workflows](#7)

**Sources:** Table of contents structure

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment.yml](environment.yml)
- [src/args.py](src/args.py)

</details>



This page provides an overview of the initial setup required to use the task_vectors repository, including environment installation, configuration, and a basic usage workflow. For detailed installation instructions, see [Installation and Environment](#2.1). For in-depth configuration details, see [Configuration and Command-Line Arguments](#2.2).

## Purpose and Scope

This document covers:
- Prerequisites for running the task_vectors codebase
- High-level setup process from clone to first execution
- Directory structure and key files
- Basic workflow for creating and using task vectors

For conceptual information about task vectors and task arithmetic, see [Core Concepts: Task Vectors and Task Arithmetic](#3). For specific training and evaluation procedures, see [Training and Evaluation](#6).

## Prerequisites

The task_vectors repository requires:

| Requirement | Specification | Purpose |
|------------|---------------|---------|
| Python | 3.10.4 | Core runtime environment |
| CUDA | 11.6.0 | GPU acceleration (optional but recommended) |
| Conda | Latest | Package and environment management |
| Storage | ~10GB+ | Model checkpoints and datasets |
| GPU Memory | 16GB+ recommended | For finetuning large vision models |

**Sources:** [environment.yml:1-109]()

## Setup Process Overview

The following diagram illustrates the complete setup flow from repository clone to first successful execution:

**Setup Flow Diagram**

```mermaid
graph TD
    Clone["Clone Repository<br/>git clone"]
    EnvFile["environment.yml<br/>Conda environment spec"]
    CreateEnv["conda env create<br/>-f environment.yml"]
    ActivateEnv["conda activate task-vectors"]
    
    DataLoc["Create Data Directory<br/>~/data (default)"]
    CheckpointDir["Create Checkpoint Directory<br/>checkpoints/"]
    OutputDir["Create Output Directory<br/>out/"]
    
    ArgsConfig["Configure Arguments<br/>src/args.py"]
    
    VerifyInstall["Verify Installation<br/>import torch, open_clip"]
    
    ReadyToRun["Ready for Finetuning<br/>& Task Vector Creation"]
    
    Clone --> EnvFile
    EnvFile --> CreateEnv
    CreateEnv --> ActivateEnv
    
    ActivateEnv --> DataLoc
    ActivateEnv --> CheckpointDir
    ActivateEnv --> OutputDir
    
    DataLoc --> ArgsConfig
    CheckpointDir --> ArgsConfig
    OutputDir --> ArgsConfig
    
    ArgsConfig --> VerifyInstall
    VerifyInstall --> ReadyToRun
```

**Sources:** [environment.yml:1-109](), [src/args.py:1-107](), [.gitignore:1-2]()

## Directory Structure

The repository follows a well-defined directory structure for organizing models, data, and outputs:

**Directory Structure and Configuration Files**

```mermaid
graph TB
    subgraph Root["Repository Root"]
        EnvYml["environment.yml<br/>Conda dependencies"]
        GitIgnore[".gitignore<br/>Excluded directories"]
        
        subgraph SrcDir["src/"]
            Args["args.py<br/>CLI argument definitions"]
            TaskVec["task_vectors.py<br/>TaskVector class"]
            Finetune["finetune.py<br/>Training script"]
            Eval["eval.py<br/>Evaluation script"]
            Modeling["modeling.py<br/>Model architecture"]
            Heads["heads.py<br/>Classification heads"]
            
            subgraph DatasetDir["datasets/"]
                Registry["registry.py<br/>Dataset catalog"]
                Common["common.py<br/>Utilities"]
                Templates["templates.py<br/>Zero-shot templates"]
            end
        end
        
        subgraph RuntimeDirs["Runtime Directories"]
            Checkpoints["checkpoints/<br/>Model .pt files<br/>(git-ignored)"]
            Out["out/<br/>Results & logs<br/>(git-ignored)"]
            Data["~/data<br/>Dataset storage<br/>(configurable)"]
        end
    end
    
    EnvYml -.specifies.-> SrcDir
    GitIgnore -.excludes.-> Checkpoints
    GitIgnore -.excludes.-> Out
    
    Args -.references.-> Data
    Args -.references.-> Checkpoints
    
    Finetune --> Args
    Eval --> Args
    
    Finetune --> Checkpoints
    Eval --> Checkpoints
    
    Registry --> Data
```

**Sources:** [.gitignore:1-2](), [src/args.py:9-12,84-94](), [environment.yml:1-109]()

### Key Directories

| Directory | Purpose | Configuration | Git Status |
|-----------|---------|---------------|------------|
| `checkpoints/` | Stores pretrained and finetuned model weights (.pt files) | Created automatically | Ignored |
| `out/` | Stores evaluation results and logs | Created automatically | Ignored |
| `~/data` (default) | Stores downloaded datasets | Configurable via `--data-location` | External |
| `src/` | Source code modules | N/A | Tracked |
| `src/datasets/` | Dataset loaders and utilities | N/A | Tracked |

**Sources:** [.gitignore:1-2](), [src/args.py:9-12]()

## Configuration System

The repository uses command-line arguments for configuration, defined in [src/args.py:1-107](). The `parse_arguments()` function returns a configuration object used throughout the codebase.

**Configuration Flow**

```mermaid
graph LR
    CLI["Command Line<br/>python src/finetune.py --args"]
    ParseArgs["parse_arguments()<br/>src/args.py:6-106"]
    ArgsObject["args object<br/>with attributes"]
    
    subgraph KeyParams["Key Parameters"]
        DataLoc["args.data_location<br/>Default: ~/data"]
        Model["args.model<br/>e.g., ViT-B-32"]
        BatchSize["args.batch_size<br/>Default: 128"]
        LR["args.lr<br/>Default: 0.001"]
        Epochs["args.epochs<br/>Default: 10"]
        Device["args.device<br/>cuda or cpu"]
    end
    
    subgraph Scripts["Entry Point Scripts"]
        Finetune["src/finetune.py"]
        Eval["src/eval.py"]
    end
    
    CLI --> ParseArgs
    ParseArgs --> ArgsObject
    
    ArgsObject --> DataLoc
    ArgsObject --> Model
    ArgsObject --> BatchSize
    ArgsObject --> LR
    ArgsObject --> Epochs
    ArgsObject --> Device
    
    ArgsObject --> Finetune
    ArgsObject --> Eval
```

**Sources:** [src/args.py:6-106]()

### Essential Arguments

The following table lists the most important command-line arguments for getting started:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data-location` | str | `~/data` | Root directory for datasets |
| `--model` | str | Required | Model architecture (e.g., `ViT-B-32`, `RN50`) |
| `--train-dataset` | str | Required | Dataset(s) for finetuning (comma-separated) |
| `--eval-datasets` | str | Optional | Dataset(s) for evaluation (comma-separated) |
| `--batch-size` | int | 128 | Batch size for training/evaluation |
| `--lr` | float | 0.001 | Learning rate for optimization |
| `--epochs` | int | 10 | Number of training epochs |
| `--save` | str | Optional | Path to save model checkpoint |
| `--load` | str | Optional | Path to load model checkpoint |
| `--cache-dir` | str | Optional | Directory for feature caching |

**Sources:** [src/args.py:8-100]()

## Basic Workflow

Once the environment is set up, the typical workflow follows these steps:

**End-to-End Task Vector Workflow**

```mermaid
graph TB
    Start["Environment Ready"]
    
    subgraph Phase1["1. Fine-tune Model"]
        FT_Script["python src/finetune.py<br/>--model ViT-B-32<br/>--train-dataset MNIST"]
        CreateCkpts["Saves checkpoints/<br/>zeroshot.pt<br/>finetuned.pt"]
    end
    
    subgraph Phase2["2. Create Task Vector"]
        LoadCkpts["Load checkpoint pair"]
        CreateTV["TaskVector()<br/>src/task_vectors.py"]
        TVObject["task_vector object<br/>= finetuned - pretrained"]
    end
    
    subgraph Phase3["3. Apply Operations"]
        ArithOps["Arithmetic operations:<br/>negation, addition,<br/>summation, analogy"]
        ApplyTo["apply_to()<br/>pretrained, scaling_coef"]
        ModModel["Modified model"]
    end
    
    subgraph Phase4["4. Evaluate"]
        EvalScript["python src/eval.py<br/>--model modified"]
        Results["Accuracy metrics<br/>saved to results DB"]
    end
    
    Start --> FT_Script
    FT_Script --> CreateCkpts
    
    CreateCkpts --> LoadCkpts
    LoadCkpts --> CreateTV
    CreateTV --> TVObject
    
    TVObject --> ArithOps
    ArithOps --> ApplyTo
    ApplyTo --> ModModel
    
    ModModel --> EvalScript
    EvalScript --> Results
```

**Sources:** [src/args.py:1-107]()

### Minimal Example Commands

Here are the basic commands to get started:

**Step 1: Fine-tune a model**
```bash
python src/finetune.py \
    --model ViT-B-32 \
    --train-dataset MNIST \
    --epochs 10 \
    --lr 0.001 \
    --save checkpoints/mnist
```

**Step 2: Create and use task vectors (in Python)**
```python
from src.task_vectors import TaskVector

# Create task vector from checkpoints
task_vector = TaskVector(
    'checkpoints/zeroshot.pt', 
    'checkpoints/mnist/finetuned.pt'
)

# Apply to pretrained model
modified_model = task_vector.apply_to(pretrained_model, scaling_coef=1.0)
```

**Step 3: Evaluate the modified model**
```bash
python src/eval.py \
    --model ViT-B-32 \
    --eval-datasets MNIST,CIFAR10 \
    --load checkpoints/mnist/finetuned.pt
```

## Device Configuration

The system automatically detects CUDA availability and sets the device:

```python
# From src/args.py:102
parsed_args.device = "cuda" if torch.cuda.is_available() else "cpu"
```

This configuration is used throughout all training and evaluation scripts. GPU is highly recommended for finetuning but optional for evaluation with cached features.

**Sources:** [src/args.py:102]()

## Checkpoint Management

Model checkpoints are saved and loaded from the `checkpoints/` directory (git-ignored):

| Checkpoint Type | Filename Pattern | Purpose |
|----------------|------------------|---------|
| Zero-shot model | `zeroshot.pt` | Pretrained model before finetuning |
| Finetuned model | `finetuned.pt` | Model after task-specific training |
| Custom saves | User-specified via `--save` | Custom checkpoint locations |

The difference between these checkpoint pairs defines task vectors. The system expects checkpoint files to contain model state dictionaries that can be loaded via PyTorch's standard checkpoint loading mechanism.

**Sources:** [.gitignore:1](), [src/args.py:78-88]()

## Next Steps

After completing the setup:

1. **For detailed installation**: Proceed to [Installation and Environment](#2.1) for step-by-step conda setup and dependency installation
2. **For configuration details**: See [Configuration and Command-Line Arguments](#2.2) for comprehensive argument documentation
3. **To understand task vectors**: Read [Core Concepts: Task Vectors and Task Arithmetic](#3) for the theoretical foundation
4. **To start training**: See [Fine-tuning Models](#6.1) for detailed training procedures
5. **For practical examples**: Jump to [Usage Examples and Workflows](#7) for complete end-to-end examples

## Verification Checklist

Before proceeding, verify your setup:

- [ ] Conda environment `task-vectors` created and activated
- [ ] Python 3.10.4 and PyTorch 1.12.1 installed
- [ ] CUDA 11.6 available (check with `nvidia-smi`)
- [ ] OpenCLIP library installed and importable
- [ ] Data directory exists (default: `~/data`)
- [ ] Checkpoint directory exists: `checkpoints/`
- [ ] Output directory exists: `out/`
- [ ] Can import core modules: `from src.task_vectors import TaskVector`

**Sources:** [environment.yml:1-109](), [src/args.py:1-107]()

---

# Page: Installation and Environment

# Installation and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment.yml](environment.yml)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up the development environment for the task_vectors repository. It covers conda environment creation, dependency installation, and system requirements. For information about configuring experiments and command-line arguments after installation, see [Configuration and Command-Line Arguments](#2.2).

## System Requirements

The task_vectors system requires a CUDA-capable GPU for optimal performance. The environment is configured for:

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.10.4 | Fixed version specified in [environment.yml:50]() |
| CUDA Toolkit | 11.6.0 | Required for GPU acceleration [environment.yml:15]() |
| Operating System | Linux (x86_64) | Based on conda platform specifications |

**Sources:** [environment.yml:50](), [environment.yml:15]()

## Conda Environment Setup

### Installation Command

The repository provides a conda environment specification file that defines all required dependencies. To create the environment:

```bash
conda env create -f environment.yml
conda activate task-vectors
```

The environment is named `task-vectors` as specified in [environment.yml:1]().

**Sources:** [environment.yml:1]()

### Environment Architecture

```mermaid
graph TB
    subgraph "Conda Environment: task-vectors"
        subgraph "Core Dependencies - Conda Channels"
            PYTHON["Python 3.10.4"]
            PYTORCH["PyTorch 1.12.1<br/>with CUDA 11.6"]
            CUDATOOLKIT["CUDA Toolkit 11.6.0"]
            MKL["Intel MKL<br/>BLAS Backend"]
        end
        
        subgraph "Pip Dependencies"
            OPENCLIP["open-clip-torch 2.0.2"]
            TORCHVISION["torchvision 0.13.1"]
            SCIPY["scipy 1.9.1"]
            NUMPY["numpy 1.23.3"]
            MATPLOTLIB["matplotlib 3.6.0"]
            PANDAS["pandas 1.5.0"]
            TQDM["tqdm 4.64.1"]
        end
        
        subgraph "System Components"
            TV["src/task_vectors.py<br/>TaskVector"]
            MODELING["src/modeling.py<br/>ImageEncoder<br/>ImageClassifier"]
            FINETUNE["src/finetune.py"]
            EVAL["src/eval.py"]
            DATASETS["src/datasets/*"]
        end
    end
    
    PYTHON --> PYTORCH
    CUDATOOLKIT --> PYTORCH
    MKL --> NUMPY
    
    PYTORCH --> OPENCLIP
    PYTORCH --> TORCHVISION
    PYTORCH --> TV
    PYTORCH --> MODELING
    
    OPENCLIP --> MODELING
    TORCHVISION --> DATASETS
    
    NUMPY --> SCIPY
    SCIPY --> DATASETS
    PANDAS --> EVAL
    MATPLOTLIB --> EVAL
    TQDM --> FINETUNE
    TQDM --> EVAL
    
    TV --> FINETUNE
    TV --> EVAL
    MODELING --> FINETUNE
    MODELING --> EVAL
    DATASETS --> FIRETUNE
    DATASETS --> EVAL
```

**Sources:** [environment.yml:1-108]()

## Core Dependencies

### Deep Learning Framework Stack

The system is built on PyTorch with GPU acceleration:

| Package | Version | Channel | Purpose |
|---------|---------|---------|---------|
| pytorch | 1.12.1 | conda-forge | Core neural network framework with CUDA support |
| pytorch-mutex | 1.0 | conda-forge | CUDA variant selector |
| cudatoolkit | 11.6.0 | conda-forge | NVIDIA CUDA for GPU acceleration |
| torchaudio | 0.12.1+cu116 | pip | Audio processing utilities (dependency) |
| torchvision | 0.13.1 | pip | Vision datasets and transforms |

The PyTorch installation includes CUDA 11.6 and cuDNN 8.3.2 as specified in [environment.yml:52]().

**Sources:** [environment.yml:15](), [environment.yml:52-53](), [environment.yml:102-103]()

### Vision-Language Models

| Package | Version | Source | Purpose |
|---------|---------|--------|---------|
| open-clip-torch | 2.0.2 | pip | OpenCLIP pretrained models and image encoders |
| ftfy | 6.1.1 | pip | Text normalization for CLIP |
| huggingface-hub | 0.10.0 | pip | Model checkpoint downloading |
| regex | 2022.9.13 | pip | Text tokenization support |

The `open-clip-torch` package provides the pretrained vision-language models used by `ImageEncoder` in [src/modeling.py]().

**Sources:** [environment.yml:78](), [environment.yml:72](), [environment.yml:73](), [environment.yml:93]()

### Scientific Computing Stack

| Package | Version | Source | Backend |
|---------|---------|--------|---------|
| numpy | 1.23.3 | pip | - |
| numpy-base | 1.23.1 | conda | - |
| scipy | 1.9.1 | pip | Optimization routines |
| mkl | 2021.4.0 | conda | Intel Math Kernel Library |
| mkl-service | 2.4.0 | conda | MKL runtime |
| mkl_fft | 1.3.1 | conda | Fast Fourier Transform |
| mkl_random | 1.2.2 | conda | Random number generation |

NumPy uses Intel MKL for optimized BLAS operations. The conda `numpy-base` provides the foundation, while pip installs the full `numpy` package.

**Sources:** [environment.yml:77](), [environment.yml:46](), [environment.yml:95](), [environment.yml:40-43]()

### Optimization and Modeling

| Package | Version | Purpose |
|---------|---------|---------|
| cvxpy | 1.2.2 | Convex optimization framework |
| ecos | 2.0.10 | ECOS solver backend |
| osqp | 0.6.2.post5 | OSQP solver backend |
| scs | 3.2.2 | SCS solver backend |
| qdldl | 0.1.5.post2 | Linear system solver |
| statsmodels | 0.13.2 | Statistical modeling |
| patsy | 0.5.2 | Statistical formula notation |

These packages support optimization operations and statistical analysis used in evaluation pipelines.

**Sources:** [environment.yml:67](), [environment.yml:69](), [environment.yml:79](), [environment.yml:96](), [environment.yml:92](), [environment.yml:99](), [environment.yml:82]()

### Visualization and Analysis

| Package | Version | Purpose |
|---------|---------|---------|
| matplotlib | 3.6.0 | Plotting and visualization |
| seaborn | 0.12.1 | Statistical data visualization |
| plotly | 5.11.0 | Interactive plots |
| pandas | 1.5.0 | Data manipulation and analysis |

These tools are used by evaluation scripts to generate performance metrics and visualizations.

**Sources:** [environment.yml:76](), [environment.yml:97](), [environment.yml:84](), [environment.yml:81]()

### Utilities and Support Libraries

| Package | Version | Purpose |
|---------|---------|---------|
| tqdm | 4.64.1 | Progress bars for training/evaluation loops |
| pyyaml | 6.0 | Configuration file parsing |
| requests | 2.28.1 | HTTP requests for downloading datasets/models |
| filelock | 3.8.0 | File-based locking for concurrent access |
| typing-extensions | 4.3.0 | Extended type hints support |

**Sources:** [environment.yml:104](), [environment.yml:91](), [environment.yml:94](), [environment.yml:70](), [environment.yml:105]()

## Dependency Flow to System Components

```mermaid
graph TB
    subgraph "External Libraries"
        TORCH["torch.nn<br/>torch.utils.data<br/>torch.optim"]
        OPENCLIP["open_clip<br/>create_model<br/>get_tokenizer"]
        TORCHVISION["torchvision.datasets<br/>torchvision.transforms"]
        NUMPY["numpy.ndarray"]
        SCIPY["scipy.optimize"]
    end
    
    subgraph "Core Module: src/task_vectors.py"
        TV_INIT["TaskVector.__init__"]
        TV_ADD["TaskVector.__add__"]
        TV_NEG["TaskVector.__neg__"]
        TV_APPLY["TaskVector.apply_to"]
    end
    
    subgraph "Model Module: src/modeling.py"
        IMG_ENC["ImageEncoder.__init__"]
        IMG_ENC_FWD["ImageEncoder.forward"]
        IMG_CLASS["ImageClassifier.__init__"]
    end
    
    subgraph "Training: src/finetune.py"
        FT_FUNC["finetune function"]
        FT_TRAIN["Training loop"]
        FT_SAVE["torch.save checkpoints"]
    end
    
    subgraph "Evaluation: src/eval.py"
        EVAL_FUNC["eval_single_dataset"]
        EVAL_ACC["accuracy calculation"]
    end
    
    subgraph "Datasets: src/datasets/"
        REGISTRY["registry.get_dataset"]
        COMMON["common.ImageFolderWithPaths"]
        SPECIFIC["Cars, CIFAR, DTD, etc."]
    end
    
    TORCH --> TV_INIT
    TORCH --> TV_ADD
    TORCH --> TV_NEG
    TORCH --> TV_APPLY
    
    OPENCLIP --> IMG_ENC
    TORCH --> IMG_ENC_FWD
    OPENCLIP --> IMG_CLASS
    
    TORCH --> FT_FUNC
    TORCH --> FT_TRAIN
    TORCH --> FT_SAVE
    
    TORCH --> EVAL_FUNC
    NUMPY --> EVAL_ACC
    
    TORCHVISION --> SPECIFIC
    TORCHVISION --> COMMON
    NUMPY --> COMMON
    SCIPY --> COMMON
    
    TV_APPLY --> IMG_ENC
    IMG_ENC --> FT_FUNC
    IMG_CLASS --> FT_FUNC
    REGISTRY --> FT_FUNC
    REGISTRY --> EVAL_FUNC
```

**Sources:** [environment.yml:52](), [environment.yml:78](), [environment.yml:103](), [environment.yml:77](), [environment.yml:95]()

## Image and Media Processing Dependencies

The system includes dependencies for image and video processing, primarily used by dataset loaders:

| Package | Version | Channel | Purpose |
|---------|---------|---------|---------|
| pillow | 9.2.0 | pip | Image loading and preprocessing |
| ffmpeg | 4.3 | conda | Video codec support |
| jpeg | 9e | conda | JPEG image format support |
| libpng | 1.6.37 | conda | PNG image format support |
| libtiff | 4.3.0 | conda | TIFF image format support |
| libwebp | 1.2.2 | conda | WebP image format support |
| giflib | 5.2.1 | conda | GIF image format support |

These libraries enable loading various image formats used by the datasets in [src/datasets/]().

**Sources:** [environment.yml:83](), [environment.yml:16](), [environment.yml:23](), [environment.yml:33](), [environment.yml:35](), [environment.yml:37-38](), [environment.yml:18]()

## Cryptography and Network Security

| Package | Version | Purpose |
|---------|---------|---------|
| openssl | 1.1.1o | SSL/TLS for secure connections |
| cryptography | 37.0.2 | Cryptographic primitives |
| certifi | 2022.9.24 | Root certificate bundle |
| pyopenssl | 22.0.0 | Python OpenSSL wrapper |
| pysocks | 1.7.1 | SOCKS proxy support |

These packages enable secure downloading of pretrained models and datasets from remote sources.

**Sources:** [environment.yml:48](), [environment.yml:14](), [environment.yml:64](), [environment.yml:86](), [environment.yml:88]()

## Post-Installation Verification

After installing the environment, verify the installation by checking key imports:

```bash
conda activate task-vectors
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}')"
python -c "import open_clip; print('OpenCLIP: OK')"
python -c "import torchvision; print(f'TorchVision: {torchvision.__version__}')"
```

Expected output should confirm:
- PyTorch version 1.12.1
- CUDA availability (True if GPU present)
- Successful OpenCLIP import
- TorchVision version 0.13.1

**Sources:** [environment.yml:52](), [environment.yml:78](), [environment.yml:103]()

## Directory Structure

The installation process does not create data directories. However, the [.gitignore:1-2]() file indicates that the following directories will be created during usage:

| Directory | Purpose | When Created |
|-----------|---------|--------------|
| `checkpoints/` | Model checkpoints (pretrained, finetuned) | During training via `finetune.py` |
| `out/` | Evaluation results and logs | During evaluation via `eval.py` |
| `__pycache__/` | Python bytecode cache | Automatically by Python interpreter |

These directories are gitignored and will be populated during the training and evaluation workflows described in [Fine-tuning Models](#6.1) and [Evaluation Pipeline](#6.2).

**Sources:** [.gitignore:1-2](), [.gitignore:5]()

## Development Environment Configuration

### Python Package Management

The environment uses a hybrid approach:

- **Conda packages** ([environment.yml:6-62]()): Core system dependencies including PyTorch, CUDA toolkit, and system libraries
- **Pip packages** ([environment.yml:63-108]()): Python-specific packages including OpenCLIP, scientific libraries, and utilities

This approach ensures:
1. System-level libraries (CUDA, FFmpeg, image codecs) are properly managed via conda
2. Pure Python packages get the latest compatible versions via pip

**Sources:** [environment.yml:6-62](), [environment.yml:63-108]()

### Compiler and Build Tools

The environment includes compiler toolchain components for building certain dependencies:

| Component | Version | Purpose |
|-----------|---------|---------|
| libgcc-ng | 11.2.0 | GNU C compiler runtime |
| libstdcxx-ng | 11.2.0 | GNU C++ standard library |
| libgomp | 11.2.0 | OpenMP runtime for parallel computing |
| ld_impl_linux-64 | 2.38 | GNU linker |

These are required for building native extensions in packages like numpy, scipy, and PyTorch.

**Sources:** [environment.yml:30](), [environment.yml:34](), [environment.yml:31](), [environment.yml:26]()

## Dependency Version Pinning

The environment specification uses exact version pinning for reproducibility:

```mermaid
graph LR
    subgraph "Version Pinning Strategy"
        CONDA["Conda Packages<br/>Exact versions<br/>e.g., pytorch=1.12.1"]
        PIP["Pip Packages<br/>Exact versions<br/>e.g., numpy==1.23.3"]
        
        REPRO["Reproducible<br/>Environment"]
        COMPAT["Cross-platform<br/>Compatibility"]
    end
    
    CONDA --> REPRO
    PIP --> REPRO
    REPRO --> COMPAT
```

All packages specify exact versions (using `=` for conda, `==` for pip) to ensure consistent behavior across installations. This is critical for reproducing experimental results with task vectors.

**Sources:** [environment.yml:1-108]()

## Troubleshooting Common Issues

### CUDA Compatibility

If CUDA is not available after installation:

1. Verify GPU is present: `nvidia-smi`
2. Check CUDA toolkit version matches: `nvcc --version` should show 11.6
3. Verify PyTorch CUDA build: `python -c "import torch; print(torch.version.cuda)"`

The environment specifies CUDA 11.6 in both the cudatoolkit package and the PyTorch build variant.

**Sources:** [environment.yml:15](), [environment.yml:52]()

### MKL Backend Issues

If encountering MKL-related errors, verify the Intel MKL packages are installed:

```bash
conda list | grep mkl
```

Should show mkl, mkl-service, mkl_fft, and mkl_random packages. These provide optimized linear algebra operations used throughout the codebase.

**Sources:** [environment.yml:40-43]()

### OpenCLIP Model Downloads

The first run will download pretrained OpenCLIP models. Ensure:
1. Internet connectivity for huggingface-hub downloads
2. Sufficient disk space in `~/.cache/` for model checkpoints
3. Proper SSL certificates (via certifi package)

The `open-clip-torch` package handles model downloading automatically via `huggingface-hub`.

**Sources:** [environment.yml:78](), [environment.yml:73](), [environment.yml:64]()

---

# Page: Configuration and Command-Line Arguments

# Configuration and Command-Line Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/args.py](src/args.py)

</details>



## Purpose and Scope

This document explains the command-line argument system used throughout the task_vectors repository to configure experiments. The configuration system is centralized in the [`parse_arguments()`](src/args.py:6-106) function, which provides a consistent interface for specifying datasets, model architectures, training hyperparameters, and checkpoint paths.

For information about setting up the environment and dependencies, see [Installation and Environment](#2.1). For details on how these arguments are used during training, see [Fine-tuning Models](#6.1). For evaluation usage, see [Evaluation Pipeline](#6.2).

**Sources:** [src/args.py:1-107]()

---

## Overview: The parse_arguments() Function

The configuration system is built around a single entry point: the `parse_arguments()` function defined in [src/args.py:6-106](). This function creates an `ArgumentParser`, defines all available command-line arguments, parses them, and returns a configuration object with both user-specified values and sensible defaults.

```python
# Usage pattern
from args import parse_arguments

args = parse_arguments()
# args object now contains all configuration parameters
```

The function automatically detects CUDA availability and sets `args.device` appropriately [src/args.py:102]().

### Integration with System Workflows

```mermaid
graph TB
    CLI["Command Line<br/>or Script"]
    PA["parse_arguments()<br/>(src/args.py:6)"]
    ARGS["args object<br/>(parsed configuration)"]
    
    FT["finetune()<br/>(src/finetune.py)"]
    EVAL["eval_single_dataset()<br/>(src/eval.py)"]
    DS_REG["get_dataset()<br/>(src/datasets/registry.py)"]
    MODEL["ImageClassifier<br/>(src/modeling.py)"]
    
    CLI --> PA
    PA --> ARGS
    
    ARGS --> FT
    ARGS --> EVAL
    
    FT --> DS_REG
    FT --> MODEL
    EVAL --> DS_REG
    EVAL --> MODEL
    
    ARGS -.provides data_location.-> DS_REG
    ARGS -.provides model type.-> MODEL
    ARGS -.provides lr, epochs, batch_size.-> FT
    ARGS -.provides eval_datasets.-> EVAL
```

**Sources:** [src/args.py:6-106](), [README.md:84-103]()

---

## Argument Categories

The command-line arguments are organized into six logical categories based on their role in the system:

### Category Overview Diagram

```mermaid
graph LR
    subgraph "Data Arguments"
        DL["--data-location"]
        ED["--eval-datasets"]
        TD["--train-dataset"]
    end
    
    subgraph "Model Arguments"
        M["--model"]
    end
    
    subgraph "Training Hyperparameters"
        BS["--batch-size"]
        LR["--lr"]
        WD["--wd"]
        LS["--ls"]
        WL["--warmup_length"]
        EP["--epochs"]
    end
    
    subgraph "Checkpoint Management"
        LOAD["--load"]
        SAVE["--save"]
    end
    
    subgraph "Caching"
        CD["--cache-dir"]
        OCD["--openclip-cachedir"]
    end
    
    subgraph "Experiment Organization"
        EN["--exp_name"]
        RDB["--results-db"]
    end
    
    DL --> DS_REG["get_dataset()"]
    ED --> EVAL_FN["eval_single_dataset()"]
    TD --> FT_FN["finetune()"]
    M --> MODEL_BUILD["ImageClassifier"]
    BS --> TRAINING["Training Loop"]
    LR --> TRAINING
    WD --> TRAINING
    LS --> TRAINING
    WL --> TRAINING
    EP --> TRAINING
    LOAD --> CKPT_LOAD["Load Checkpoints"]
    SAVE --> CKPT_SAVE["Save Checkpoints"]
    CD --> CACHE["Feature Caching"]
    OCD --> CACHE
    RDB --> RESULTS["Results Storage"]
```

**Sources:** [src/args.py:7-100]()

---

## Detailed Argument Reference

### Data Location and Dataset Selection

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data-location` | `str` | `~/data` | Root directory containing all datasets. Datasets are expected in subdirectories of this path. |
| `--eval-datasets` | `list[str]` | `None` | Comma-separated list of dataset names for evaluation (e.g., `MNIST,EuroSAT,ImageNet`). Parsed by splitting on commas. |
| `--train-dataset` | `list[str]` | `None` | Comma-separated list of dataset names for training/fine-tuning. |

**Implementation Details:**
- The `--eval-datasets` and `--train-dataset` arguments use a custom lambda parser: `type=lambda x: x.split(",")` [src/args.py:17,23]() to convert comma-separated strings into Python lists.
- The `data-location` argument uses `os.path.expanduser()` [src/args.py:11]() to support tilde (`~`) expansion for home directories.

**Sources:** [src/args.py:8-25]()

### Model Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | `str` | `None` | Model architecture identifier compatible with OpenCLIP (e.g., `RN50`, `ViT-B-32`, `ViT-L-14`). |

This argument specifies which pretrained model architecture to use from the OpenCLIP model zoo. Common values include:
- `RN50`: ResNet-50 vision backbone
- `ViT-B-32`: Vision Transformer Base with 32×32 patch size
- `ViT-B-16`: Vision Transformer Base with 16×16 patch size  
- `ViT-L-14`: Vision Transformer Large with 14×14 patch size

**Sources:** [src/args.py:39-43](), [README.md:86-90]()

### Training Hyperparameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--batch-size` | `int` | `128` | Number of samples per training batch. |
| `--lr` | `float` | `0.001` | Learning rate for the optimizer. |
| `--wd` | `float` | `0.1` | Weight decay coefficient for regularization. |
| `--ls` | `float` | `0.0` | Label smoothing factor (0.0 = no smoothing). |
| `--warmup_length` | `int` | `500` | Number of warmup steps for learning rate scheduling. |
| `--epochs` | `int` | `10` | Total number of training epochs. |

These hyperparameters control the fine-tuning process that creates the checkpoints used to build task vectors. The defaults are tuned for CLIP-based models on standard vision tasks.

**Sources:** [src/args.py:44-76]()

### Checkpoint Management

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--load` | `str` or `list[str]` | `None` | Path(s) to load pretrained classifier weights. Comma-separated for multiple classifiers. |
| `--save` | `str` | `None` | Directory path where checkpoints should be saved (e.g., `checkpoints/ViT-L-14`). |

**Implementation Details:**
- The `--load` argument uses a custom parser [src/args.py:79]() that splits on commas, allowing ensemble loading.
- Post-processing [src/args.py:104-105]() converts single-element lists to strings for convenience.

**Usage Pattern:**
```python
args.save = f'checkpoints/{model}'
pretrained_checkpoint = f'{args.save}/zeroshot.pt'
finetuned_checkpoint = f'{args.save}/{dataset}/finetuned.pt'
```

**Sources:** [src/args.py:78-88](), [README.md:90-92]()

### Caching and Optimization

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--cache-dir` | `str` | `None` | Directory for caching extracted features and encoder outputs to accelerate repeated evaluations. |
| `--openclip-cachedir` | `str` | `/gscratch/efml/gamaga/.cache/open_clip` | Directory where OpenCLIP downloads and caches pretrained model weights. |

The caching system improves performance when:
1. Running multiple evaluations on the same dataset
2. Downloading pretrained models repeatedly

For details on the feature caching mechanism, see [Feature Caching and Optimization](#8.1).

**Sources:** [src/args.py:90-100]()

### Experiment Organization

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--exp_name` | `str` | `None` | Human-readable experiment name for organizational purposes. Does not affect computation. |
| `--results-db` | `str` | `None` | Path to JSON file for storing evaluation results. If `None`, results are not persisted. |

These arguments help track experiments and store results for later analysis. The `--results-db` argument specifies where the evaluation pipeline should write metric outputs.

**Sources:** [src/args.py:27-37]()

---

## Device Configuration

The `parse_arguments()` function automatically configures the compute device based on CUDA availability:

```python
parsed_args.device = "cuda" if torch.cuda.is_available() else "cpu"
```

This sets `args.device` to:
- `"cuda"` if a CUDA-capable GPU is available
- `"cpu"` otherwise

The device setting is used throughout the codebase when moving models and tensors to the appropriate hardware.

**Sources:** [src/args.py:102]()

---

## Usage Patterns

### Command-Line Usage

```bash
# Basic fine-tuning
python src/finetune.py \
  --data-location ~/datasets \
  --train-dataset MNIST \
  --model ViT-L-14 \
  --lr 0.001 \
  --epochs 10 \
  --save checkpoints/ViT-L-14

# Evaluation on multiple datasets
python src/eval.py \
  --data-location ~/datasets \
  --eval-datasets MNIST,ImageNet,CIFAR10 \
  --model ViT-B-32 \
  --load checkpoints/ViT-B-32/zeroshot.pt
```

### Programmatic Usage

The configuration system also supports programmatic manipulation, as shown in the README examples:

```python
from args import parse_arguments

# Get base configuration from CLI or defaults
args = parse_arguments()

# Override specific values programmatically
args.data_location = '/path/to/data'
args.model = 'ViT-L-14'
args.save = f'checkpoints/{args.model}'

# Use in evaluation
from eval import eval_single_dataset
eval_single_dataset(image_encoder, 'MNIST', args)
```

This pattern allows scripts to:
1. Parse user-provided CLI arguments
2. Override specific values as needed
3. Pass the complete configuration object to downstream functions

**Sources:** [README.md:84-103]()

---

## Workflow Integration

### Configuration Flow in Training Pipeline

```mermaid
sequenceDiagram
    participant User
    participant PA as "parse_arguments()"
    participant Args as "args object"
    participant FT as "finetune()"
    participant DS as "get_dataset()"
    participant Model as "ImageClassifier"
    
    User->>PA: "Execute script with CLI args"
    PA->>Args: "Create configuration object"
    PA->>Args: "Set args.device based on CUDA"
    Args-->>User: "Return args"
    
    User->>FT: "finetune(args)"
    FT->>Args: "Read args.train_dataset"
    FT->>DS: "get_dataset(args.train_dataset, args.data_location)"
    DS-->>FT: "Return train_loader"
    
    FT->>Args: "Read args.model"
    FT->>Model: "Build ImageClassifier(args.model)"
    Model-->>FT: "Return model"
    
    FT->>Args: "Read args.lr, args.epochs, args.batch_size"
    FT->>FT: "Training loop using hyperparameters"
    
    FT->>Args: "Read args.save"
    FT->>FT: "Save checkpoint to args.save/dataset/finetuned.pt"
```

**Sources:** [src/args.py:6-106](), [README.md:84-103]()

### Configuration Flow in Evaluation Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Args as "args object"
    participant EVAL as "eval_single_dataset()"
    participant DS as "get_dataset()"
    participant Cache as "Feature Cache"
    participant RDB as "Results Database"
    
    User->>Args: "args = parse_arguments()"
    User->>EVAL: "eval_single_dataset(encoder, 'MNIST', args)"
    
    EVAL->>Args: "Read args.eval_datasets"
    EVAL->>Args: "Read args.data_location"
    EVAL->>DS: "get_dataset('MNIST', args.data_location)"
    DS-->>EVAL: "Return test_loader"
    
    EVAL->>Args: "Check args.cache_dir"
    alt "Cache enabled"
        EVAL->>Cache: "Load cached features if available"
        Cache-->>EVAL: "Return cached features"
    else "No cache"
        EVAL->>EVAL: "Extract features from encoder"
    end
    
    EVAL->>EVAL: "Compute accuracy metrics"
    
    EVAL->>Args: "Check args.results_db"
    alt "Results DB specified"
        EVAL->>RDB: "Write metrics to args.results_db"
    end
    
    EVAL-->>User: "Return accuracy"
```

**Sources:** [src/args.py:6-106](), [README.md:102-103]()

---

## Default Values and Best Practices

### Recommended Configurations

| Use Case | Recommended Settings |
|----------|---------------------|
| **Quick testing** | `--epochs 5 --batch-size 64` |
| **Standard fine-tuning** | `--epochs 10 --lr 0.001 --wd 0.1` (defaults) |
| **Large-scale experiments** | `--cache-dir /path/to/cache --results-db results.json` |
| **Multi-task evaluation** | `--eval-datasets MNIST,CIFAR10,ImageNet,Cars` |

### Common Patterns

1. **Checkpoint organization by model:**
   ```python
   args.save = f'checkpoints/{args.model}'
   # Creates: checkpoints/ViT-L-14/dataset/finetuned.pt
   ```

2. **Multiple evaluation datasets:**
   ```bash
   --eval-datasets MNIST,EuroSAT,GTSRB,RESISC45,SUN397
   ```

3. **Feature caching for repeated evaluations:**
   ```bash
   --cache-dir ~/.cache/task_vectors
   ```

**Sources:** [README.md:84-136](), [src/args.py:7-100]()

---

## Summary

The configuration system provides a centralized, consistent interface for controlling all aspects of training, evaluation, and task vector creation. Key characteristics:

- **Single entry point:** `parse_arguments()` function in [src/args.py:6-106]()
- **Flexible usage:** Supports both CLI and programmatic configuration
- **Automatic device detection:** Sets `args.device` based on CUDA availability
- **Organized categories:** Data, model, training, checkpoints, caching, and experiment metadata
- **Sensible defaults:** Tuned for CLIP-based models on standard vision tasks

The returned `args` object is passed throughout the codebase to `finetune()`, `eval_single_dataset()`, `get_dataset()`, and model constructors, ensuring consistent configuration across all system components.

**Sources:** [src/args.py:1-107](), [README.md:84-136]()

---

# Page: Core Concepts: Task Vectors and Task Arithmetic

# Core Concepts: Task Vectors and Task Arithmetic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This document introduces the fundamental concepts of **task vectors** and **task arithmetic**, which form the core paradigm of this codebase. Task vectors represent a method for editing neural network behavior by operating directly in weight space, enabling model modifications without retraining or access to training data.

This page provides a conceptual overview of task vectors and their arithmetic operations. For implementation details, see [TaskVector Class Implementation](#3.2). For step-by-step usage instructions, see [Usage Examples and Workflows](#7).

**Sources:** [README.md:1-16]()

---

## Task Vector Fundamentals

A **task vector** is a direction in the weight space of a pretrained model that represents the knowledge acquired during fine-tuning on a specific task. Mathematically, a task vector `τ` is computed as the element-wise difference between finetuned weights `θ_ft` and pretrained weights `θ_pre`:

```
τ = θ_ft - θ_pre
```

This simple operation captures the "delta" or "change" induced by task-specific learning. The key insight is that these deltas can be manipulated through arithmetic operations to steer model behavior in predictable ways.

### Weight Space Representation

```mermaid
graph LR
    subgraph "Weight Space"
        PT["θ_pre<br/>(Pretrained Weights)"]
        FT1["θ_ft1<br/>(Finetuned on Task A)"]
        FT2["θ_ft2<br/>(Finetuned on Task B)"]
        TV1["τ_A = θ_ft1 - θ_pre<br/>(Task Vector A)"]
        TV2["τ_B = θ_ft2 - θ_pre<br/>(Task Vector B)"]
    end
    
    PT -->|"Fine-tune on Task A"| FT1
    PT -->|"Fine-tune on Task B"| FT2
    PT -.->|"Subtract"| TV1
    FT1 -.->|"Subtract"| TV1
    PT -.->|"Subtract"| TV2
    FT2 -.->|"Subtract"| TV2
```

**Weight Space Representation** - Task vectors are computed by subtracting pretrained weights from finetuned weights, capturing the transformation induced by task-specific training.

**Sources:** [README.md:5-6](), [src/task_vectors.py:4-23]()

---

## TaskVector Class Overview

The `TaskVector` class in [src/task_vectors.py]() provides the implementation of task vectors and their operations. The class stores weight differences as a state dictionary and provides methods for arithmetic operations and model modification.

### Class Structure Mapping

```mermaid
classDiagram
    class TaskVector {
        +dict vector
        +__init__(pretrained_checkpoint, finetuned_checkpoint, vector)
        +__add__(other) TaskVector
        +__radd__(other) TaskVector
        +__neg__() TaskVector
        +apply_to(pretrained_checkpoint, scaling_coef) model
    }
    
    class torch_Module {
        <<external>>
        +state_dict()
        +load_state_dict()
    }
    
    TaskVector ..> torch_Module : loads and modifies
    
    note for TaskVector "Core implementation at\nsrc/task_vectors.py:4-62"
```

**TaskVector Class Structure** - The `TaskVector` class implements arithmetic operators and the `apply_to` method for modifying models.

### Key Attributes and Methods

| Member | Type | Purpose |
|--------|------|---------|
| `vector` | `dict[str, torch.Tensor]` | State dictionary containing weight differences for each parameter |
| `__init__()` | Constructor | Creates task vector from checkpoint pair or existing vector dict |
| `__add__()` | Operator | Adds two task vectors element-wise |
| `__neg__()` | Operator | Negates all elements in task vector |
| `apply_to()` | Method | Applies task vector to pretrained model with optional scaling |

**Sources:** [src/task_vectors.py:4-62]()

---

## Arithmetic Operations on Task Vectors

Task vectors support standard arithmetic operations that enable intuitive model behavior editing. Each operation has a specific effect on model capabilities.

### Supported Operations

```mermaid
graph TB
    subgraph "Operation Types"
        NEG["Negation: -τ<br/>__neg__()"]
        ADD["Addition: τ_A + τ_B<br/>__add__()"]
        SUM["Summation: sum([τ_1, τ_2, ..., τ_n])<br/>__radd__()"]
        ANALOG["Analogy: τ_C + τ_B - τ_A<br/>composition of operations"]
    end
    
    subgraph "Effects on Model"
        NEG_EFFECT["Degrades performance<br/>on target task"]
        ADD_EFFECT["Improves performance<br/>on both tasks"]
        SUM_EFFECT["Multi-task improvement<br/>across all tasks"]
        ANALOG_EFFECT["Transfer knowledge<br/>via analogy relationship"]
    end
    
    NEG --> NEG_EFFECT
    ADD --> ADD_EFFECT
    SUM --> SUM_EFFECT
    ANALOG --> ANALOG_EFFECT
```

**Arithmetic Operations and Effects** - Each operation type produces predictable changes in model behavior.

### Operation Details

#### Negation (`-τ`)
Implemented via `__neg__()` at [src/task_vectors.py:41-47](). Reverses the direction of weight changes, degrading performance on the target task while preserving behavior on control tasks.

```python
# From README example
neg_task_vector = -task_vector
```

#### Addition (`τ_A + τ_B`)
Implemented via `__add__()` at [src/task_vectors.py:25-34](). Combines task vectors element-wise, enabling simultaneous improvement on multiple tasks.

```python
# From README example
new_task_vector = task_vector_A + task_vector_B
```

#### Summation (`sum([τ_1, τ_2, ..., τ_n])`)
Supported via `__radd__()` at [src/task_vectors.py:36-39](). Aggregates multiple task vectors for multi-task learning scenarios.

```python
# From README example
task_vector_sum = sum(task_vectors)
```

#### Analogy (`τ_C + τ_B - τ_A`)
Composed from basic operations. Implements analogy relationships of the form "A is to B as C is to D", enabling knowledge transfer between related tasks.

```python
# From README example
new_task_vector = task_vector_C + task_vector_B - task_vector_A
```

**Sources:** [README.md:45-66](), [src/task_vectors.py:25-47]()

---

## Applying Task Vectors to Models

The `apply_to()` method modifies a pretrained model by adding the task vector (scaled by a coefficient) to the model's weights.

### Application Workflow

```mermaid
sequenceDiagram
    participant User
    participant TV as TaskVector<br/>src/task_vectors.py
    participant Ckpt as torch.load()
    participant Model as pretrained_model
    
    User->>TV: apply_to(pretrained_checkpoint,<br/>scaling_coef=0.8)
    TV->>Ckpt: Load pretrained checkpoint
    Ckpt-->>TV: pretrained_model object
    TV->>Model: Get state_dict()
    Model-->>TV: pretrained_state_dict
    
    loop For each parameter key
        TV->>TV: new_state_dict[key] =<br/>pretrained_state_dict[key] +<br/>scaling_coef * self.vector[key]
    end
    
    TV->>Model: load_state_dict(new_state_dict,<br/>strict=False)
    TV-->>User: Return modified model
```

**Task Vector Application Process** - The `apply_to()` method loads a pretrained model, adds scaled task vector weights, and returns the modified model.

### Scaling Coefficient

The `scaling_coef` parameter (default: 1.0) controls the magnitude of the task vector's effect:

| Coefficient | Effect |
|-------------|--------|
| `0.0` | No modification (returns pretrained model) |
| `0.5` | Half-strength task vector application |
| `1.0` | Full-strength task vector application |
| `> 1.0` | Amplified task vector effect (may improve or hurt performance) |

The coefficient enables fine-grained control over the trade-off between task performance and model stability.

**Sources:** [src/task_vectors.py:49-61](), [README.md:99-103]()

---

## End-to-End Task Arithmetic Pipeline

The following diagram shows how task vectors fit into the complete model editing workflow, mapping conceptual operations to concrete code entities.

```mermaid
flowchart TD
    subgraph Checkpoints["Model Checkpoints"]
        ZS["zeroshot.pt<br/>(Pretrained)"]
        FT_A["Task_A/finetuned.pt"]
        FT_B["Task_B/finetuned.pt"]
    end
    
    subgraph Creation["TaskVector Creation<br/>src/task_vectors.py:5-23"]
        INIT_A["TaskVector(__init__)<br/>pretrained=zeroshot.pt<br/>finetuned=Task_A/finetuned.pt"]
        INIT_B["TaskVector(__init__)<br/>pretrained=zeroshot.pt<br/>finetuned=Task_B/finetuned.pt"]
    end
    
    subgraph Arithmetic["Arithmetic Operations<br/>src/task_vectors.py:25-47"]
        NEG_OP["__neg__()<br/>-task_vector_A"]
        ADD_OP["__add__()<br/>task_vector_A + task_vector_B"]
        ANALOG_OP["Composition<br/>task_vector_C + task_vector_B - task_vector_A"]
    end
    
    subgraph Application["Model Modification<br/>src/task_vectors.py:49-61"]
        APPLY["apply_to()<br/>pretrained_checkpoint<br/>scaling_coef"]
        MOD_MODEL["Modified ImageEncoder"]
    end
    
    subgraph Evaluation["Evaluation<br/>src/eval.py"]
        EVAL_FUNC["eval_single_dataset()"]
        METRICS["Accuracy metrics"]
    end
    
    ZS --> INIT_A
    FT_A --> INIT_A
    ZS --> INIT_B
    FT_B --> INIT_B
    
    INIT_A --> NEG_OP
    INIT_A --> ADD_OP
    INIT_B --> ADD_OP
    INIT_A --> ANALOG_OP
    
    NEG_OP --> APPLY
    ADD_OP --> APPLY
    ANALOG_OP --> APPLY
    
    ZS -.pretrained model.-> APPLY
    APPLY --> MOD_MODEL
    MOD_MODEL --> EVAL_FUNC
    EVAL_FUNC --> METRICS
```

**Complete Task Arithmetic Pipeline** - This diagram maps the conceptual workflow to specific code entities, showing how checkpoints flow through `TaskVector` construction, arithmetic operations, application, and evaluation.

**Sources:** [README.md:34-136](), [src/task_vectors.py:4-62]()

---

## Key Implementation Details

### Weight Filtering During Creation

When creating a task vector, certain parameter types are excluded to avoid errors:

```python
# From src/task_vectors.py:21-23
if pretrained_state_dict[key].dtype in [torch.int64, torch.uint8]:
    continue
```

Integer and byte tensors (e.g., batch normalization running statistics) are skipped because arithmetic operations on these parameters are not meaningful for task arithmetic.

### Strict Loading Behavior

Task vectors are applied with `strict=False` in [src/task_vectors.py:60]():

```python
pretrained_model.load_state_dict(new_state_dict, strict=False)
```

This allows applying task vectors even when the task vector doesn't contain all model parameters (e.g., classification heads specific to certain tasks).

### Memory Efficiency

All operations use `torch.no_grad()` contexts [src/task_vectors.py:16,27,43,51]() to prevent gradient computation, reducing memory overhead during task vector manipulation.

**Sources:** [src/task_vectors.py:16-23](), [src/task_vectors.py:51-61]()

---

## Benefits of Task Arithmetic

Task arithmetic provides several advantages over traditional model editing approaches:

| Benefit | Description |
|---------|-------------|
| **No Retraining Required** | Models can be edited by manipulating existing checkpoints without additional training |
| **Data-Free Editing** | Task vectors can be combined and applied without access to the original training data |
| **Compositional Operations** | Multiple behaviors can be added or removed through simple arithmetic |
| **Interpretable Modifications** | Each operation has a predictable effect on model capabilities |
| **Efficient Experimentation** | Different scaling coefficients and combinations can be tested quickly |

This paradigm enables rapid iteration on model behavior and facilitates exploration of multi-task learning scenarios.

**Sources:** [README.md:5-6]()

---

## Relationship to Other Components

Task vectors interact with several other components in the codebase:

- **ImageEncoder** ([src/modeling.py]()): Task vectors modify `ImageEncoder` weights, which are then used for feature extraction. See [ImageEncoder](#4.1).
  
- **Fine-tuning** ([src/finetune.py]()): Creates the finetuned checkpoints needed to compute task vectors. See [Fine-tuning Models](#6.1).

- **Evaluation** ([src/eval.py]()): Measures the performance of models modified by task vectors. See [Evaluation Pipeline](#6.2).

- **Classification Heads** ([src/heads.py]()): Task vectors typically don't modify classification heads, only the encoder weights. See [Classification Heads](#4.2).

**Sources:** [README.md:78-136]()

---

## Summary

Task vectors represent learned task-specific knowledge as directions in weight space. The `TaskVector` class at [src/task_vectors.py]() provides a simple yet powerful API for:

1. **Creating** task vectors from checkpoint pairs via `__init__()`
2. **Combining** task vectors through arithmetic operators (`__add__`, `__neg__`)
3. **Applying** task vectors to models via `apply_to()` with optional scaling

This paradigm enables editing model behavior without retraining, supporting negation (to degrade performance), addition (for multi-task learning), and analogy operations (for knowledge transfer).

For detailed API documentation, see [TaskVector Class Implementation](#3.2). For practical examples, see [Usage Examples and Workflows](#7).

**Sources:** [README.md:1-137](), [src/task_vectors.py:1-63]()

---

# Page: What are Task Vectors?

# What are Task Vectors?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page explains the fundamental concept of **task vectors**, the core abstraction that enables model editing through weight-space arithmetic. A task vector is a direction in model weight space that encapsulates the knowledge gained from fine-tuning on a specific task. 

This document covers:
- The conceptual definition of task vectors
- Mathematical representation as weight differences
- How task vectors are created from checkpoint pairs
- What information task vectors encode

For implementation details of the `TaskVector` class and its methods, see [TaskVector Class Implementation](#3.2). For examples of arithmetic operations on task vectors, see [Arithmetic Operations](#3.3).

---

## Conceptual Definition

A **task vector** is a direction in the weight space of a neural network that represents the knowledge acquired when fine-tuning a pretrained model on a specific task. Task vectors are obtained by computing the difference between the weights of a fine-tuned model and its pretrained initialization.

The key insight is that this weight difference—the task vector—encodes the adaptations required to perform a specific task, and can be manipulated through arithmetic operations to steer model behavior without requiring access to training data or retraining.

**Sources:** [README.md:1-15]()

---

## Mathematical Representation

### Weight Space Differences

A task vector `τ` for a specific task is defined as:

```
τ = θ_finetuned - θ_pretrained
```

Where:
- `θ_pretrained` represents the weights of the pretrained model
- `θ_finetuned` represents the weights of the same model after fine-tuning on the task
- `τ` is the task vector capturing the weight changes induced by fine-tuning

This subtraction is performed element-wise across all model parameters (weights and biases in all layers).

### Weight Space Movement

The task vector represents a **direction** in weight space. Movement along this direction improves performance on the target task, while movement in the opposite direction degrades performance:

```
θ_modified = θ_pretrained + λ · τ
```

Where:
- `λ` is a scaling coefficient controlling the magnitude of movement
- `λ > 0` moves toward improved task performance
- `λ < 0` moves away from task performance (negation)
- `λ = 0` returns the pretrained model

### Diagram: Task Vector in Weight Space

```mermaid
graph LR
    subgraph "Weight Space"
        PT["θ_pretrained<br/>(Pretrained Weights)"]
        FT["θ_finetuned<br/>(Finetuned Weights)"]
        MOD["θ_modified<br/>(Modified Weights)"]
    end
    
    PT -->|"Fine-tuning<br/>on Task T"| FT
    PT -.->|"τ = θ_ft - θ_pt<br/>(Task Vector)"| FT
    PT -->|"θ_pt + λ·τ<br/>(Apply with scaling)"| MOD
    
    note1["Movement along τ<br/>improves task performance"]
    note2["Movement against τ<br/>degrades task performance"]
    
    FT -.-> note1
    PT -.-> note2
```

**Sources:** [README.md:6-15](), [src/task_vectors.py:4-23]()

---

## Creating Task Vectors from Checkpoints

### Required Inputs

Task vector creation requires two model checkpoints:

| Checkpoint Type | Description | When Created |
|----------------|-------------|--------------|
| **Pretrained** | Base model before any task-specific training | Before fine-tuning (also called "zeroshot" checkpoint) |
| **Finetuned** | Same model architecture after task-specific training | After fine-tuning on target task |

Both checkpoints must have the same model architecture and parameter names. The task vector is computed by subtracting the pretrained weights from the finetuned weights.

### Creation Process

```mermaid
flowchart TB
    subgraph "Input Checkpoints"
        PT_CKPT["pretrained_checkpoint<br/>(e.g., zeroshot.pt)"]
        FT_CKPT["finetuned_checkpoint<br/>(e.g., MNIST/finetuned.pt)"]
    end
    
    subgraph "TaskVector Creation"
        LOAD1["torch.load(pretrained_checkpoint)"]
        LOAD2["torch.load(finetuned_checkpoint)"]
        SD1["pretrained_state_dict"]
        SD2["finetuned_state_dict"]
        SUBTRACT["Compute Difference:<br/>vector[key] = ft[key] - pt[key]<br/>for each parameter"]
    end
    
    subgraph "Output"
        TV["TaskVector.vector<br/>(State dict of differences)"]
    end
    
    PT_CKPT --> LOAD1
    FT_CKPT --> LOAD2
    LOAD1 --> SD1
    LOAD2 --> SD2
    SD1 --> SUBTRACT
    SD2 --> SUBTRACT
    SUBTRACT --> TV
    
    note1["Only numeric parameters<br/>(float tensors) are included"]
    note2["Integer indices and<br/>uint8 masks are skipped"]
    
    SUBTRACT -.-> note1
    SUBTRACT -.-> note2
```

**Sources:** [README.md:38-43](), [src/task_vectors.py:4-23]()

### Code Entity Mapping

The task vector creation process maps to specific code entities:

```mermaid
graph TB
    subgraph "Python API"
        TV_INIT["TaskVector.__init__()"]
        TV_CLASS["TaskVector class"]
        TV_VECTOR["TaskVector.vector<br/>(dict attribute)"]
    end
    
    subgraph "File Locations"
        SRC_FILE["src/task_vectors.py:4-23"]
        README["README.md:38-43<br/>(Usage examples)"]
    end
    
    subgraph "Parameters"
        PARAM1["pretrained_checkpoint<br/>(str: path to .pt file)"]
        PARAM2["finetuned_checkpoint<br/>(str: path to .pt file)"]
        PARAM3["vector<br/>(dict: optional direct init)"]
    end
    
    TV_CLASS --> TV_INIT
    TV_INIT --> TV_VECTOR
    
    PARAM1 --> TV_INIT
    PARAM2 --> TV_INIT
    PARAM3 --> TV_INIT
    
    SRC_FILE -.documents.-> TV_CLASS
    README -.examples.-> TV_CLASS
    
    note1["Created via subtraction:<br/>vector = finetuned - pretrained"]
    note2["Stored as state_dict:<br/>{'layer.weight': tensor, ...}"]
    
    TV_INIT -.-> note1
    TV_VECTOR -.-> note2
```

**Sources:** [src/task_vectors.py:4-23](), [README.md:40-42]()

---

## What Task Vectors Encode

### Task-Specific Knowledge

Task vectors encode the **adaptations** a pretrained model makes to specialize for a particular task. This includes:

| Encoded Information | Description | Example |
|-------------------|-------------|---------|
| **Task-specific features** | New feature detectors learned during fine-tuning | Features for recognizing specific object classes |
| **Task-specific decision boundaries** | Adjustments to classification or prediction logic | Separating similar classes in fine-grained classification |
| **Domain adaptations** | Shifts to handle specific data distributions | Adapting from natural images to medical images |
| **Bias corrections** | Changes that reduce or introduce biases | Adjusting predictions for demographic fairness |

### Parameter Scope

The task vector includes differences for all trainable parameters:

```
TaskVector.vector = {
    'module.visual.conv1.weight': Δw_conv1,
    'module.visual.transformer.resblocks.0.attn.in_proj_weight': Δw_attn,
    'module.visual.transformer.resblocks.0.ln_1.weight': Δw_ln,
    ...
    'module.visual.proj': Δw_proj,
}
```

Where each `Δw` represents the weight change for that specific layer/parameter.

**Note:** Integer parameters (like indices) and uint8 parameters (like masks) are excluded from task vectors, as they represent structural information rather than learned knowledge.

**Sources:** [src/task_vectors.py:20-23](), [README.md:6-15]()

---

## Key Properties

### 1. **Linearity in Weight Space**

Task vectors assume that the effects of fine-tuning can be approximated as linear movements in weight space. This enables arithmetic operations:

```python
# Adding two task vectors combines their effects
combined_vector = task_vector_A + task_vector_B

# Negating reverses the effect
opposite_vector = -task_vector_A
```

**Sources:** [README.md:45-66]()

### 2. **Modularity**

Task vectors are modular and composable. Multiple task vectors can be:
- Combined through addition to create multi-task models
- Subtracted to remove unwanted behaviors
- Scaled to control the magnitude of effects

### 3. **Independence from Training Data**

Once created, task vectors can be manipulated **without access to the original training data**. This enables:
- Model editing without data privacy concerns
- Combining knowledge from different data sources
- Transferring capabilities between models

**Sources:** [README.md:6-15]()

### 4. **Model-Specific but Architecture-Agnostic**

Task vectors are:
- **Specific** to a particular pretrained model (cannot transfer between different pretrained initializations)
- **Compatible** across the same architecture (can be created for any model architecture that supports fine-tuning)

---

## Storage Format

Task vectors are stored as Python dictionaries mapping parameter names to tensor differences:

| Component | Type | Description |
|-----------|------|-------------|
| **Dictionary keys** | `str` | Parameter names from model state_dict (e.g., `'visual.conv1.weight'`) |
| **Dictionary values** | `torch.Tensor` | Weight differences (same shape as original parameters) |
| **Data type** | Varies | Typically `torch.float32` or `torch.float16` (matches model precision) |

Example structure:
```python
TaskVector.vector = {
    'encoder.layer1.weight': torch.Tensor([...]),  # Shape: [out_features, in_features]
    'encoder.layer1.bias': torch.Tensor([...]),    # Shape: [out_features]
    'encoder.layer2.weight': torch.Tensor([...]),
    ...
}
```

**Sources:** [src/task_vectors.py:19-23]()

---

## Relationship to Fine-Tuning

### Traditional Fine-Tuning Workflow

```mermaid
flowchart LR
    PT["Pretrained Model"]
    DATA["Training Data<br/>for Task T"]
    FT["Fine-tuning<br/>Process"]
    TRAINED["Task-Specific<br/>Model"]
    
    PT --> FT
    DATA --> FT
    FT --> TRAINED
    
    note1["Requires:<br/>- Training data<br/>- Compute for training<br/>- Storage for new model"]
    
    FT -.-> note1
```

### Task Vector Workflow

```mermaid
flowchart LR
    PT["Pretrained Model"]
    FT_MODELS["Multiple Finetuned<br/>Models"]
    VECTORS["Task Vectors<br/>(Small Δw)"]
    ARITHMETIC["Arithmetic<br/>Operations"]
    APPLY["Apply to<br/>Pretrained"]
    MODIFIED["Modified<br/>Models"]
    
    PT --> FT_MODELS
    FT_MODELS -->|"Extract τ"| VECTORS
    VECTORS --> ARITHMETIC
    ARITHMETIC --> APPLY
    PT --> APPLY
    APPLY --> MODIFIED
    
    note1["No data or training<br/>required after extraction"]
    note2["Efficient storage:<br/>only differences"]
    
    ARITHMETIC -.-> note1
    VECTORS -.-> note2
```

**Sources:** [README.md:6-15](), [README.md:38-136]()

---

## Summary

Task vectors provide a lightweight, data-free method for modifying neural network behavior by representing task-specific knowledge as weight-space differences. The key characteristics are:

- **Definition**: Weight differences between finetuned and pretrained models
- **Representation**: Dictionary of parameter-wise tensor differences
- **Creation**: Simple subtraction of checkpoint state dictionaries
- **Properties**: Linear, modular, composable, and training-data-free
- **Applications**: Enable model editing through arithmetic operations

This conceptual foundation enables the arithmetic operations and practical applications described in subsequent sections.

**Sources:** [README.md:1-15](), [src/task_vectors.py:4-23](), [README.md:38-136]()

---

# Page: TaskVector Class Implementation

# TaskVector Class Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page documents the technical implementation of the `TaskVector` class located at [src/task_vectors.py:4-62](). The `TaskVector` class is the core abstraction that enables task arithmetic operations by representing weight-space differences between pretrained and finetuned models.

For conceptual background on what task vectors represent, see [What are Task Vectors?](#3.1). For detailed examples of arithmetic operations and their effects, see [Arithmetic Operations](#3.3).

**Sources:** [src/task_vectors.py:4-62]()

---

## Class Structure Overview

The `TaskVector` class provides a lightweight wrapper around PyTorch state dictionaries that enables arithmetic manipulation of model weights. The class exposes five primary methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__()` | Initializes a task vector from checkpoints or an existing vector | `None` |
| `__add__()` | Adds two task vectors together | `TaskVector` |
| `__radd__()` | Enables right-hand addition and `sum()` compatibility | `TaskVector` |
| `__neg__()` | Negates a task vector | `TaskVector` |
| `apply_to()` | Applies the task vector to a pretrained model | Model object |

```mermaid
classDiagram
    class TaskVector {
        +dict vector
        +__init__(pretrained_checkpoint, finetuned_checkpoint, vector)
        +__add__(other) TaskVector
        +__radd__(other) TaskVector
        +__neg__() TaskVector
        +apply_to(pretrained_checkpoint, scaling_coef) Model
    }
    
    class PyTorchModel {
        +state_dict() dict
        +load_state_dict(dict)
    }
    
    TaskVector --> PyTorchModel : "creates from"
    TaskVector --> PyTorchModel : "applies to"
    
    note for TaskVector "Core class at\nsrc/task_vectors.py"
```

**Diagram:** TaskVector class structure and relationship to PyTorch models

**Sources:** [src/task_vectors.py:4-62]()

---

## Internal Representation

The `TaskVector` class stores the weight-space difference as a Python dictionary in the `self.vector` attribute. This dictionary structure mirrors PyTorch's state dictionary format:

```
self.vector = {
    'layer_name.weight': tensor([...]),  # Weight difference
    'layer_name.bias': tensor([...]),    # Bias difference
    ...
}
```

### Key Filtering

During initialization, the class filters out parameters with certain data types that should not be differenced:

| Filtered Type | Reason |
|---------------|--------|
| `torch.int64` | Integer indices and metadata (not trainable) |
| `torch.uint8` | Boolean flags and masks (not trainable) |

This filtering occurs at [src/task_vectors.py:21-23]() to ensure only differentiable, trainable parameters are included in the task vector.

**Sources:** [src/task_vectors.py:19-23]()

---

## Initialization Patterns

The `TaskVector` class supports two distinct initialization patterns, determined by which parameters are provided to `__init__()`:

```mermaid
flowchart TD
    Init["TaskVector.__init__()"]
    
    CheckVector{"vector\nparameter\nprovided?"}
    
    DirectAssign["Direct Assignment:\nself.vector = vector"]
    
    CheckCheckpoints{"pretrained_checkpoint\nand finetuned_checkpoint\nprovided?"}
    
    LoadCheckpoints["Load Checkpoints:\npretrained_state_dict = torch.load()\nfinetuned_state_dict = torch.load()"]
    
    ComputeDiff["Compute Differences:\nfor each key:\n  vector[key] = finetuned[key] - pretrained[key]"]
    
    FilterTypes["Filter non-trainable types:\nskip torch.int64, torch.uint8"]
    
    Error["AssertionError"]
    
    Done["TaskVector created"]
    
    Init --> CheckVector
    CheckVector -->|"Yes"| DirectAssign
    CheckVector -->|"No"| CheckCheckpoints
    
    CheckCheckpoints -->|"Yes"| LoadCheckpoints
    CheckCheckpoints -->|"No"| Error
    
    LoadCheckpoints --> FilterTypes
    FilterTypes --> ComputeDiff
    ComputeDiff --> Done
    DirectAssign --> Done
```

**Diagram:** TaskVector initialization flow with two entry paths

### Pattern 1: From Checkpoints

Creates a task vector by computing the weight difference between pretrained and finetuned models:

```python
task_vector = TaskVector(
    pretrained_checkpoint='path/to/zeroshot.pt',
    finetuned_checkpoint='path/to/finetuned.pt'
)
```

Implementation at [src/task_vectors.py:15-23]():
1. Loads both state dictionaries using `torch.load()`
2. Filters out integer and byte tensor types
3. Computes element-wise difference: `finetuned - pretrained`

### Pattern 2: Direct Vector Assignment

Creates a task vector from an existing dictionary (used internally by arithmetic operations):

```python
task_vector = TaskVector(vector=existing_vector_dict)
```

This pattern at [src/task_vectors.py:12-13]() bypasses checkpoint loading and directly assigns the provided dictionary to `self.vector`.

**Sources:** [src/task_vectors.py:5-23](), [README.md:40-43]()

---

## Arithmetic Operators

The `TaskVector` class overloads Python operators to enable intuitive arithmetic manipulation of weight spaces. All operations use `torch.no_grad()` context to prevent gradient tracking.

### Addition Operator (`__add__`)

Implements element-wise addition of two task vectors:

```python
combined = task_vector_A + task_vector_B
```

**Implementation:** [src/task_vectors.py:25-34]()

```mermaid
flowchart LR
    TV_A["TaskVector A\nvector_A"]
    TV_B["TaskVector B\nvector_B"]
    
    Add["__add__() method"]
    
    Iterate["For each key:\nnew_vector[key] = \nvector_A[key] + vector_B[key]"]
    
    Warn["Warning if key\nmissing in either"]
    
    Result["TaskVector(vector=new_vector)"]
    
    TV_A --> Add
    TV_B --> Add
    Add --> Iterate
    Iterate --> Warn
    Warn --> Result
```

**Diagram:** Addition operator flow

Key behaviors:
- Creates a new `TaskVector` with summed weights
- Issues warning at [src/task_vectors.py:31]() if keys don't match between vectors
- Skips keys present in only one vector

### Right Addition (`__radd__`)

Enables `sum()` function compatibility and right-hand addition:

```python
task_vector_sum = sum([tv1, tv2, tv3])  # Calls __radd__
```

**Implementation:** [src/task_vectors.py:36-39]()

Handles two special cases:
- `other is None`: Returns `self` (enables `sum()` initialization)
- `isinstance(other, int)`: Returns `self` (handles `sum()` start value of 0)
- Otherwise: Delegates to `__add__()`

### Negation Operator (`__neg__`)

Implements unary negation to reverse a task vector's effect:

```python
reversed_vector = -task_vector
```

**Implementation:** [src/task_vectors.py:41-47]()

Creates a new `TaskVector` where each weight difference is negated: `new_vector[key] = -self.vector[key]`

**Sources:** [src/task_vectors.py:25-47](), [README.md:45-66]()

---

## Model Application: The `apply_to()` Method

The `apply_to()` method applies a task vector to a pretrained model, returning a modified model:

```python
modified_model = task_vector.apply_to(
    pretrained_checkpoint='path/to/zeroshot.pt',
    scaling_coef=0.8
)
```

### Method Signature

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrained_checkpoint` | `str` | Required | Path to pretrained model `.pt` file |
| `scaling_coef` | `float` | `1.0` | Coefficient to scale the task vector magnitude |

### Application Process

```mermaid
flowchart TD
    Start["apply_to() called"]
    
    Load["Load pretrained model:\npretrained_model = torch.load()"]
    
    GetState["Get state dict:\npretrained_state_dict = \npretrained_model.state_dict()"]
    
    InitDict["Initialize:\nnew_state_dict = {}"]
    
    LoopStart["For each key in\npretrained_state_dict:"]
    
    CheckKey{"key in\nself.vector?"}
    
    Warn["Print warning:\nkey not in task vector"]
    
    Compute["Compute:\nnew_state_dict[key] = \npretrained_state_dict[key] +\nscaling_coef * self.vector[key]"]
    
    LoadState["Load modified state:\npretrained_model.load_state_dict()\nwith strict=False"]
    
    Return["Return modified model"]
    
    Start --> Load
    Load --> GetState
    GetState --> InitDict
    InitDict --> LoopStart
    LoopStart --> CheckKey
    CheckKey -->|"No"| Warn
    CheckKey -->|"Yes"| Compute
    Warn --> LoopStart
    Compute --> LoopStart
    LoopStart -->|"Done"| LoadState
    LoadState --> Return
```

**Diagram:** Model application process flow

### Implementation Details

**Location:** [src/task_vectors.py:49-61]()

The method performs three main steps:

1. **Load pretrained model:** Loads the complete model object from the checkpoint file
2. **Compute modified weights:** For each parameter, computes `new_weight = pretrained_weight + scaling_coef * task_vector_weight`
3. **Load modified state:** Updates the model with new weights using `strict=False` to allow partial updates

### Scaling Coefficient

The `scaling_coef` parameter controls the magnitude of the task vector's effect:

| Coefficient | Effect |
|-------------|--------|
| `0.0` | No modification (returns pretrained model) |
| `0.5` | Half-strength task vector application |
| `1.0` | Full-strength task vector application (default) |
| `-1.0` | Equivalent to applying negated task vector |
| `> 1.0` | Amplified task vector effect |

### Warning Messages

The method issues warnings in two scenarios:

1. **Missing key in task vector:** [src/task_vectors.py:57]() - When a key exists in the pretrained model but not in the task vector
2. **Missing key in second vector during addition:** [src/task_vectors.py:31]() - When keys don't match during vector addition

The `strict=False` parameter at [src/task_vectors.py:60]() allows the model to load even when some keys are missing, accommodating these partial updates.

**Sources:** [src/task_vectors.py:49-61](), [README.md:99-103]()

---

## Memory and Gradient Management

All `TaskVector` methods operate within `torch.no_grad()` context managers to ensure:

1. **No gradient tracking:** Prevents unnecessary gradient computation during weight arithmetic
2. **Memory efficiency:** Reduces memory overhead by not maintaining computation graphs
3. **Performance:** Faster execution without autograd overhead

### Context Manager Locations

| Method | Context Manager Location |
|--------|-------------------------|
| `__init__()` | [src/task_vectors.py:16]() |
| `__add__()` | [src/task_vectors.py:27]() |
| `__neg__()` | [src/task_vectors.py:43]() |
| `apply_to()` | [src/task_vectors.py:51]() |

This consistent pattern ensures all weight manipulations are inference-only operations, which is appropriate since task vectors represent static weight differences, not trainable parameters.

**Sources:** [src/task_vectors.py:16, 27, 43, 51]()

---

## Usage Examples from Codebase

### Example 1: Creating and Negating a Task Vector

From [README.md:76-104]():

```python
import torch
from task_vectors import TaskVector
from eval import eval_single_dataset
from args import parse_arguments

# Configuration
dataset = 'MNIST'
model = 'ViT-L-14'
args = parse_arguments()
args.model = model
args.save = f'checkpoints/{model}'

# Create task vector from checkpoints
pretrained_checkpoint = f'checkpoints/{model}/zeroshot.pt'
finetuned_checkpoint = f'checkpoints/{model}/{dataset}/finetuned.pt'
task_vector = TaskVector(pretrained_checkpoint, finetuned_checkpoint)

# Negate the task vector
neg_task_vector = -task_vector

# Apply with scaling coefficient
image_encoder = neg_task_vector.apply_to(pretrained_checkpoint, scaling_coef=0.5)

# Evaluate on target and control tasks
eval_single_dataset(image_encoder, dataset, args)
eval_single_dataset(image_encoder, 'ImageNet', args)
```

### Example 2: Adding Multiple Task Vectors

From [README.md:106-136]():

```python
import torch
from task_vectors import TaskVector
from eval import eval_single_dataset
from args import parse_arguments

# Configuration
datasets = ['MNIST', 'RESISC45']
model = 'ViT-L-14'
args = parse_arguments()
args.model = model
pretrained_checkpoint = f'checkpoints/{model}/zeroshot.pt'

# Create multiple task vectors
task_vectors = [
    TaskVector(pretrained_checkpoint, f'checkpoints/{model}/{dataset}/finetuned.pt')
    for dataset in datasets
]

# Sum task vectors using Python's sum()
task_vector_sum = sum(task_vectors)

# Apply combined vector
image_encoder = task_vector_sum.apply_to(pretrained_checkpoint, scaling_coef=0.8)

# Evaluate on all tasks
for dataset in datasets:
    eval_single_dataset(image_encoder, dataset, args)
```

**Sources:** [README.md:76-136]()

---

## Method Reference Table

Complete API reference for all `TaskVector` methods:

| Method | Parameters | Returns | Description | Location |
|--------|-----------|---------|-------------|----------|
| `__init__` | `pretrained_checkpoint=None`<br>`finetuned_checkpoint=None`<br>`vector=None` | `None` | Initializes task vector from checkpoints or existing vector | [src/task_vectors.py:5-23]() |
| `__add__` | `other: TaskVector` | `TaskVector` | Element-wise addition of two task vectors | [src/task_vectors.py:25-34]() |
| `__radd__` | `other: TaskVector \| None \| int` | `TaskVector` | Right-hand addition; enables `sum()` | [src/task_vectors.py:36-39]() |
| `__neg__` | None | `TaskVector` | Negates all elements in the task vector | [src/task_vectors.py:41-47]() |
| `apply_to` | `pretrained_checkpoint: str`<br>`scaling_coef: float = 1.0` | `Model` | Applies task vector to pretrained model with optional scaling | [src/task_vectors.py:49-61]() |

**Sources:** [src/task_vectors.py:4-62]()

---

## Implementation Characteristics

### Type Safety

The implementation handles PyTorch tensor types explicitly:

- **Filtered types:** `torch.int64`, `torch.uint8` are excluded during initialization [src/task_vectors.py:21]()
- **Supported types:** All floating-point tensor types (float16, float32, float64) that represent trainable parameters

### Error Handling

The class uses two approaches for error conditions:

1. **Assertions:** [src/task_vectors.py:15]() - Fails fast if neither initialization pattern is satisfied
2. **Warnings:** [src/task_vectors.py:31, 57]() - Issues warnings for missing keys but continues execution

### Immutability Pattern

All arithmetic operations create new `TaskVector` instances rather than modifying existing ones:

```mermaid
flowchart LR
    TV1["TaskVector A\n(immutable)"]
    TV2["TaskVector B\n(immutable)"]
    
    Op["Arithmetic\nOperation"]
    
    NewTV["New TaskVector\n(fresh instance)"]
    
    TV1 --> Op
    TV2 --> Op
    Op --> NewTV
    
    TV1 -.unchanged.-> TV1
    TV2 -.unchanged.-> TV2
```

**Diagram:** Immutability pattern - operations create new instances

This functional programming pattern prevents unexpected side effects and makes task vector manipulation safer for multi-step operations.

**Sources:** [src/task_vectors.py:25-47]()

---

# Page: Arithmetic Operations

# Arithmetic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page documents the arithmetic operations supported by the `TaskVector` class that enable modification and combination of task vectors. These operations form the core of the task arithmetic paradigm, allowing task vectors to be negated, added, summed, and combined through analogy relationships to steer model behavior without retraining.

For information about creating task vectors, see [TaskVector Class Implementation](#3.2). For practical examples of using these operations, see [Usage Examples and Workflows](#7).

**Sources:** [src/task_vectors.py](), [README.md:1-137]()

---

## Overview of Supported Operations

The `TaskVector` class implements four primary arithmetic operations through Python operator overloading. Each operation produces a new task vector that can be applied to a pretrained model to modify its behavior in predictable ways.

| Operation | Operator/Method | Effect on Model Behavior | Use Case |
|-----------|----------------|--------------------------|----------|
| **Negation** | `-task_vector` | Degrades performance on the target task | Removing unwanted capabilities or mitigating biases |
| **Addition** | `tv_a + tv_b` | Improves performance on both tasks | Combining capabilities from two task vectors |
| **Summation** | `sum([tv_a, tv_b, ...])` | Improves performance on multiple tasks | Multi-task learning with many task vectors |
| **Analogy** | `tv_c + tv_b - tv_a` | Transfers knowledge via analogy relationship | Solving "A:B :: C:D" task relationships |

**Sources:** [src/task_vectors.py:25-47](), [README.md:45-66]()

---

## Arithmetic Operations Architecture

```mermaid
graph TB
    subgraph "TaskVector Class"
        TV["TaskVector<br/>src/task_vectors.py"]
        VECTOR["self.vector: Dict[str, Tensor]<br/>weight differences"]
    end
    
    subgraph "Arithmetic Operators"
        NEG["__neg__()<br/>line 41-47"]
        ADD["__add__(other)<br/>line 25-34"]
        RADD["__radd__(other)<br/>line 36-39"]
    end
    
    subgraph "Python Operations"
        NEG_OP["-task_vector"]
        ADD_OP["tv_a + tv_b"]
        SUM_OP["sum([tv_a, tv_b, ...])"]
        ANALOG_OP["tv_c + tv_b - tv_a"]
    end
    
    subgraph "New Task Vector"
        NEW_TV["TaskVector(vector=new_vector)"]
        NEW_VECTOR["new weight differences"]
    end
    
    TV --> VECTOR
    VECTOR --> NEG
    VECTOR --> ADD
    
    NEG_OP --> NEG
    ADD_OP --> ADD
    SUM_OP --> RADD
    ANALOG_OP --> ADD
    ANALOG_OP --> NEG
    
    NEG --> NEW_TV
    ADD --> NEW_TV
    RADD --> NEW_TV
    
    NEW_TV --> NEW_VECTOR
```

**Diagram: Arithmetic Operations and Their Implementation**

This diagram shows how Python operators map to `TaskVector` methods, which manipulate the internal `vector` dictionary to produce new task vectors.

**Sources:** [src/task_vectors.py:4-62]()

---

## Negation Operation

### Implementation

The negation operation is implemented via the `__neg__()` method, which enables the unary `-` operator. It creates a new task vector where every weight difference is inverted.

**Code Implementation:** [src/task_vectors.py:41-47]()

```python
def __neg__(self):
    """Negate a task vector."""
    with torch.no_grad():
        new_vector = {}
        for key in self.vector:
            new_vector[key] = - self.vector[key]
    return TaskVector(vector=new_vector)
```

### Usage

```python
# Create a task vector
task_vector = TaskVector(pretrained_checkpoint, finetuned_checkpoint)

# Negate the task vector
neg_task_vector = -task_vector

# Apply the negated vector
image_encoder = neg_task_vector.apply_to(pretrained_checkpoint, scaling_coef=0.5)
```

### Behavioral Effect

Negating a task vector produces the opposite effect of the original fine-tuning. When applied to a pretrained model, it **degrades performance on the target task** while maintaining performance on control tasks. This is useful for:

- Removing unwanted capabilities from a model
- Mitigating biases learned during fine-tuning
- Studying what knowledge is encoded in specific task vectors

**Example:** Negating a task vector created from MNIST fine-tuning reduces accuracy on MNIST while leaving ImageNet performance largely unchanged [README.md:76-104]().

**Sources:** [src/task_vectors.py:41-47](), [README.md:48-50](), [README.md:76-104]()

---

## Addition Operation

### Implementation

The addition operation is implemented via the `__add__()` method, which enables the binary `+` operator. It combines two task vectors by element-wise addition of their weight differences.

**Code Implementation:** [src/task_vectors.py:25-34]()

```python
def __add__(self, other):
    """Add two task vectors together."""
    with torch.no_grad():
        new_vector = {}
        for key in self.vector:
            if key not in other.vector:
                print(f'Warning, key {key} is not present in both task vectors.')
                continue
            new_vector[key] = self.vector[key] + other.vector[key]
    return TaskVector(vector=new_vector)
```

### Key Implementation Details

- **Key Matching:** Only keys present in both task vectors are included in the result
- **Warning Messages:** Missing keys trigger warnings but don't cause errors
- **No Gradient Tracking:** All operations execute within `torch.no_grad()` context
- **Dictionary Structure:** The resulting vector maintains the same dictionary structure

### Usage

```python
# Add two task vectors
new_task_vector = task_vector_A + task_vector_B
```

### Behavioral Effect

Adding task vectors combines their effects, enabling the model to perform well on multiple tasks simultaneously. This achieves **multi-task learning without retraining** on combined data.

**Example:** Adding task vectors from MNIST and RESISC45 produces a model that performs better on both datasets than the pretrained model [README.md:106-136]().

**Sources:** [src/task_vectors.py:25-34](), [README.md:52-56]()

---

## Summation Operation

### Implementation

The summation operation is enabled by the `__radd__()` method, which supports Python's built-in `sum()` function for aggregating multiple task vectors.

**Code Implementation:** [src/task_vectors.py:36-39]()

```python
def __radd__(self, other):
    if other is None or isinstance(other, int):
        return self
    return self.__add__(other)
```

### Implementation Notes

- **Sum Compatibility:** The `__radd__` method handles the initial value (0 or None) from Python's `sum()` function
- **Delegation:** For non-trivial additions, delegates to `__add__()` method
- **Chaining:** Multiple task vectors are combined through repeated pairwise additions

### Usage

```python
# Sum multiple task vectors
task_vectors = [
    TaskVector(pretrained_checkpoint, f'checkpoints/{model}/{dataset}/finetuned.pt')
    for dataset in datasets
]
new_task_vector = sum(task_vectors)
```

### Behavioral Effect

Summation extends the binary addition operation to aggregate many task vectors efficiently. This is the primary method for creating models with capabilities across **multiple downstream tasks** simultaneously.

**Example:** Summing task vectors from multiple datasets (MNIST, RESISC45, Cars, DTD, etc.) creates a single model that improves on all tasks [README.md:129-130]().

**Sources:** [src/task_vectors.py:36-39](), [README.md:52-59](), [README.md:124-130]()

---

## Analogy Operations

### Concept

Analogy operations leverage arithmetic to express relationships of the form "A is to B as C is to D". This is implemented by combining addition and subtraction:

```
task_vector_D ≈ task_vector_C + task_vector_B - task_vector_A
```

This means: "Apply the transformation from A to B, but starting from C, to reach D."

### Implementation

Analogy operations use the existing `__add__()` and `__neg__()` methods in combination:

```python
# Task analogies: A:B :: C:D
new_task_vector = task_vector_C + task_vector_B - task_vector_A
```

This decomposes into:
1. Negate `task_vector_A` via `__neg__()`
2. Add the three vectors via repeated `__add__()` calls

### Usage Example

```python
# Example: supervised:unsupervised :: dataset_1:dataset_2
analogy_vector = task_vector_supervised_d2 + task_vector_unsupervised_d1 - task_vector_supervised_d1
image_encoder = analogy_vector.apply_to(pretrained_checkpoint, scaling_coef=1.0)
```

### Behavioral Effect

Analogies enable **knowledge transfer** between related tasks without accessing training data from the target task. This is particularly powerful when:

- Tasks share similar structure but differ in data source
- Learning objectives are related (e.g., supervised vs. unsupervised)
- Direct fine-tuning on the target task is difficult or impossible

**Example:** When tasks form an analogy like supervised and unsupervised learning on two different datasets, combining vectors from three of the four combinations can improve performance on the fourth [README.md:15]().

**Sources:** [src/task_vectors.py:25-47](), [README.md:61-66](), [README.md:15]()

---

## Operation Composition Workflow

```mermaid
graph LR
    subgraph "Input Checkpoints"
        PT["pretrained.pt"]
        FT_A["finetuned_A.pt"]
        FT_B["finetuned_B.pt"]
        FT_C["finetuned_C.pt"]
    end
    
    subgraph "Task Vector Creation"
        TV_A["TaskVector(PT, FT_A)"]
        TV_B["TaskVector(PT, FT_B)"]
        TV_C["TaskVector(PT, FT_C)"]
    end
    
    subgraph "Arithmetic Operations"
        NEG["-TV_A"]
        SUM["sum([TV_A, TV_B])"]
        ANALOG["TV_C + TV_B - TV_A"]
    end
    
    subgraph "Result"
        NEW_TV["Modified TaskVector"]
        APPLY["apply_to(PT, scaling_coef)"]
        MODIFIED["Modified Model"]
    end
    
    PT --> TV_A
    FT_A --> TV_A
    PT --> TV_B
    FT_B --> TV_B
    PT --> TV_C
    FT_C --> TV_C
    
    TV_A --> NEG
    TV_A --> SUM
    TV_B --> SUM
    
    TV_A --> ANALOG
    TV_B --> ANALOG
    TV_C --> ANALOG
    
    NEG --> NEW_TV
    SUM --> NEW_TV
    ANALOG --> NEW_TV
    
    NEW_TV --> APPLY
    PT -.base model.-> APPLY
    APPLY --> MODIFIED
```

**Diagram: Composition Workflow for Arithmetic Operations**

This diagram illustrates how multiple checkpoints are converted to task vectors, combined through various arithmetic operations, and then applied back to the pretrained model to create modified models with new behaviors.

**Sources:** [src/task_vectors.py:4-62](), [README.md:38-136]()

---

## Scaling Coefficients

While not strictly an arithmetic operation on task vectors themselves, the `apply_to()` method accepts a `scaling_coef` parameter that controls the magnitude of the applied task vector:

```python
image_encoder = task_vector.apply_to(pretrained_checkpoint, scaling_coef=0.5)
```

**Effect:** The scaling coefficient α interpolates between:
- α = 0.0: No change (pretrained model)
- α = 1.0: Full task vector applied
- α > 1.0: Amplified effect
- α < 0.0: Reversed effect (similar to negation)

This allows fine-grained control over how strongly a task vector modifies the base model.

**Implementation Details:** [src/task_vectors.py:49-61]()

**Sources:** [src/task_vectors.py:49-61](), [README.md:100](), [README.md:132]()

---

## Implementation Characteristics

### Memory Efficiency

All arithmetic operations create new task vectors without modifying the originals:

```python
# Original task vectors remain unchanged
new_task_vector = task_vector_A + task_vector_B
# task_vector_A and task_vector_B are unmodified
```

### No Gradient Tracking

All operations execute within `torch.no_grad()` context, preventing unnecessary gradient computation and memory overhead.

### Key Validation

The addition operation includes key validation to handle mismatches between task vector state dictionaries:

[src/task_vectors.py:30-32]()
```python
if key not in other.vector:
    print(f'Warning, key {key} is not present in both task vectors.')
    continue
```

This ensures robustness when combining task vectors from different model architectures or training configurations.

**Sources:** [src/task_vectors.py:16-47]()

---

## Summary Table

| Feature | Implementation | Line Reference |
|---------|---------------|----------------|
| Negation | `__neg__()` | [src/task_vectors.py:41-47]() |
| Addition | `__add__()` | [src/task_vectors.py:25-34]() |
| Right Addition | `__radd__()` | [src/task_vectors.py:36-39]() |
| Gradient Context | `torch.no_grad()` | Used throughout all methods |
| Key Validation | Warning messages | [src/task_vectors.py:30-32]() |
| Vector Storage | `self.vector` dict | [src/task_vectors.py:19-23]() |

**Sources:** [src/task_vectors.py:4-62]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heads.py](src/heads.py)
- [src/modeling.py](src/modeling.py)

</details>



This document describes the modular model architecture components in the Task Vectors repository. The architecture follows a compositional design with three primary building blocks: **ImageEncoder** for feature extraction, **ClassificationHead** for task-specific prediction, and **ImageClassifier** that combines them into complete models. This modular structure enables task vectors to modify model behavior by operating on individual component weights.

For information about how task vectors manipulate these models, see [Core Concepts: Task Vectors and Task Arithmetic](#3). For details on training these models, see [Training and Evaluation](#6).

## Architecture Overview

The model architecture is built on OpenCLIP vision-language models, decomposed into reusable components:

```mermaid
graph TB
    subgraph "External Dependencies"
        OPENCLIP["open_clip library"]
    end
    
    subgraph "src/modeling.py"
        IE["ImageEncoder<br/>(lines 8-48)"]
        CH["ClassificationHead<br/>(lines 52-80)"]
        IC["ImageClassifier<br/>(lines 82-111)"]
        MHIC["MultiHeadImageClassifier<br/>(lines 113-143)"]
    end
    
    subgraph "src/heads.py"
        BUILD["build_classification_head()<br/>(lines 13-51)"]
        GET["get_classification_head()<br/>(lines 54-66)"]
    end
    
    subgraph "Dataset Integration"
        TMPL["get_templates()"]
        DSET["get_dataset()"]
    end
    
    OPENCLIP --> IE
    TMPL --> BUILD
    DSET --> BUILD
    IE --> BUILD
    
    BUILD --> GET
    GET --> CH
    
    IE --> IC
    CH --> IC
    
    IE --> MHIC
    CH --> MHIC
```

**Sources:** [src/modeling.py:1-143](), [src/heads.py:1-67]()

## Component Hierarchy

The following table summarizes the model components and their responsibilities:

| Component | Class | File | Primary Responsibility |
|-----------|-------|------|------------------------|
| Feature Extractor | `ImageEncoder` | [src/modeling.py:8-48]() | Wraps OpenCLIP vision encoder, extracts image embeddings |
| Task-Specific Head | `ClassificationHead` | [src/modeling.py:52-80]() | Linear layer with normalization for classification |
| Single-Task Model | `ImageClassifier` | [src/modeling.py:82-111]() | Combines encoder + head for end-to-end prediction |
| Multi-Task Model | `MultiHeadImageClassifier` | [src/modeling.py:113-143]() | Shared encoder with multiple task-specific heads |
| Head Builder | `build_classification_head()` | [src/heads.py:13-51]() | Constructs zero-shot heads from text embeddings |
| Head Cache Manager | `get_classification_head()` | [src/heads.py:54-66]() | Loads cached heads or builds new ones |

**Sources:** [src/modeling.py:1-143](), [src/heads.py:1-67]()

## ImageEncoder

The `ImageEncoder` class wraps OpenCLIP vision models to provide a consistent interface for feature extraction.

### Class Structure

```mermaid
graph LR
    subgraph "ImageEncoder Initialization"
        ARGS["args object<br/>(model name, cache_dir)"]
        OPENCLIP_CREATE["open_clip.create_model_and_transforms()"]
        MODEL["self.model<br/>(OpenCLIP vision model)"]
        PREPROC["self.train_preprocess<br/>self.val_preprocess"]
    end
    
    ARGS --> OPENCLIP_CREATE
    OPENCLIP_CREATE --> MODEL
    OPENCLIP_CREATE --> PREPROC
    
    subgraph "Forward Pass"
        IMAGES["input images tensor"]
        ENCODE["self.model.encode_image()"]
        FEATURES["output features"]
    end
    
    IMAGES --> ENCODE
    MODEL --> ENCODE
    ENCODE --> FEATURES
```

**Sources:** [src/modeling.py:8-48]()

### Initialization Parameters

The `ImageEncoder.__init__(args, keep_lang=False)` method accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `args.model` | `str` | Model identifier, format: `name` or `name__pretrained__source` |
| `args.openclip_cachedir` | `str` | Cache directory for downloaded model weights |
| `args.cache_dir` | `str` | Directory for feature caching |
| `keep_lang` | `bool` | If `False`, removes text transformer to save memory |

**Model Name Format:** The `args.model` string can specify a pretrained source using the pattern `model_name__pretrained__source`. For example, `ViT-B-32__pretrained__openai` loads ViT-B-32 with OpenAI weights. If `__pretrained__` is omitted, defaults to OpenAI weights [src/modeling.py:13-17]().

**Language Model Removal:** When `keep_lang=False`, the text transformer is deleted via `delattr(self.model, 'transformer')` to reduce memory footprint during image-only operations [src/modeling.py:23-24]().

**Sources:** [src/modeling.py:8-25]()

### Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `forward()` | `forward(self, images) -> Tensor` | Encodes images to feature vectors via `self.model.encode_image()` |
| `__call__()` | `__call__(self, inputs) -> Tensor` | Alias for `forward()` |
| `save()` | `save(self, filename)` | Serializes encoder to disk using `utils.torch_save()` |
| `load()` | `load(cls, model_name, filename)` | Loads encoder from checkpoint (class method) |
| `load_from_state_dict()` | `load_from_state_dict(cls, model_name, state_dict)` | Loads encoder from state dictionary (class method) |

**Sources:** [src/modeling.py:26-48]()

### Feature Extraction Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant ImageEncoder
    participant OpenCLIP as "self.model<br/>(OpenCLIP)"
    
    Client->>ImageEncoder: images tensor<br/>(batch_size, 3, H, W)
    ImageEncoder->>OpenCLIP: encode_image(images)
    OpenCLIP->>OpenCLIP: Vision transformer<br/>forward pass
    OpenCLIP-->>ImageEncoder: features<br/>(batch_size, embed_dim)
    ImageEncoder-->>Client: features tensor
```

**Sources:** [src/modeling.py:26-31]()

## ClassificationHead

The `ClassificationHead` is a specialized linear layer that normalizes input features before classification. It inherits from `torch.nn.Linear` and adds optional L2 normalization.

### Architecture Details

```mermaid
graph LR
    subgraph "ClassificationHead Structure"
        INPUT["input features<br/>(batch_size, input_size)"]
        NORM["L2 normalization<br/>(if self.normalize)"]
        LINEAR["Linear layer<br/>(input_size → output_size)"]
        OUTPUT["logits<br/>(batch_size, output_size)"]
    end
    
    INPUT --> NORM
    NORM --> LINEAR
    LINEAR --> OUTPUT
    
    subgraph "Parameters"
        WEIGHTS["self.weight<br/>(output_size, input_size)"]
        BIASES["self.bias<br/>(output_size)"]
    end
    
    WEIGHTS --> LINEAR
    BIASES --> LINEAR
```

**Sources:** [src/modeling.py:52-80]()

### Initialization

The constructor `ClassificationHead(normalize, weights, biases=None)` accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `normalize` | `bool` | Enable L2 normalization of input features before linear transformation |
| `weights` | `Tensor` | Weight matrix of shape `(output_size, input_size)`, cloned as `nn.Parameter` |
| `biases` | `Tensor` or `None` | Optional bias vector; if `None`, initializes to zeros |

The `weights` tensor shape determines both `input_size` and `output_size` via `output_size, input_size = weights.shape` [src/modeling.py:54]().

**Sources:** [src/modeling.py:52-62]()

### Forward Pass with Normalization

The forward method [src/modeling.py:64-67]() implements:

```
if self.normalize:
    inputs = inputs / inputs.norm(dim=-1, keepdim=True)
return super().forward(inputs)  # torch.nn.Linear.forward()
```

This L2 normalization projects features onto the unit hypersphere, which is essential for zero-shot classification where the weights represent text embeddings already normalized during head construction.

**Sources:** [src/modeling.py:64-70]()

### Persistence Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `save(filename)` | Serializes entire `ClassificationHead` object to disk | Uses `utils.torch_save(self, filename)` [src/modeling.py:72-74]() |
| `load(filename)` | Loads `ClassificationHead` from checkpoint | Class method using `utils.torch_load(filename)` [src/modeling.py:76-79]() |

**Sources:** [src/modeling.py:72-79]()

## ImageClassifier

The `ImageClassifier` combines an `ImageEncoder` and `ClassificationHead` into a complete end-to-end model for image classification.

### Component Composition

```mermaid
graph TB
    subgraph "ImageClassifier.__init__()"
        IE_ARG["image_encoder:<br/>ImageEncoder instance"]
        CH_ARG["classification_head:<br/>ClassificationHead instance"]
        
        IE_STORED["self.image_encoder"]
        CH_STORED["self.classification_head"]
        PREPROC["self.train_preprocess<br/>self.val_preprocess"]
        
        IE_ARG --> IE_STORED
        CH_ARG --> CH_STORED
        IE_ARG --> PREPROC
    end
    
    subgraph "Forward Pass: forward(inputs)"
        INPUT["input images"]
        FEATURES["features = self.image_encoder(inputs)"]
        LOGITS["outputs = self.classification_head(features)"]
        
        INPUT --> FEATURES
        FEATURES --> LOGITS
    end
    
    IE_STORED -.used by.-> FEATURES
    CH_STORED -.used by.-> LOGITS
```

**Sources:** [src/modeling.py:82-101]()

### Initialization and Attributes

The constructor `ImageClassifier(image_encoder, classification_head)` stores references to both components and copies preprocessing transforms from the encoder [src/modeling.py:83-89]():

| Attribute | Source | Purpose |
|-----------|--------|---------|
| `self.image_encoder` | Constructor argument | Feature extraction component |
| `self.classification_head` | Constructor argument | Classification component |
| `self.train_preprocess` | From `image_encoder.train_preprocess` | Training image transformations |
| `self.val_preprocess` | From `image_encoder.val_preprocess` | Validation image transformations |

**Sources:** [src/modeling.py:82-89]()

### Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward()` | `forward(self, inputs) -> Tensor` | Chains encoder and head: `classification_head(image_encoder(inputs))` [src/modeling.py:95-98]() |
| `__call__()` | `__call__(self, inputs) -> Tensor` | Alias for `forward()` [src/modeling.py:100-101]() |
| `freeze_head()` | `freeze_head(self)` | Sets `requires_grad=False` for head weights and biases [src/modeling.py:91-93]() |
| `save()` | `save(self, filename)` | Serializes entire classifier [src/modeling.py:103-105]() |
| `load()` | `load(cls, filename)` | Loads classifier from checkpoint (class method) [src/modeling.py:107-110]() |

**Head Freezing:** The `freeze_head()` method disables gradient computation for the classification head, useful when fine-tuning only the encoder [src/modeling.py:91-93]().

**Sources:** [src/modeling.py:91-110]()

## MultiHeadImageClassifier

The `MultiHeadImageClassifier` extends the single-head design to support multiple classification tasks with a shared encoder.

### Multi-Head Architecture

```mermaid
graph TB
    subgraph "MultiHeadImageClassifier"
        IE["self.image_encoder<br/>(shared)"]
        HEADS["self.classification_heads<br/>(ModuleList)"]
        
        INPUT["input images"]
        HEAD_IDX["head_idx parameter"]
        
        INPUT --> IE
        IE --> FEATURES["features"]
        
        FEATURES --> HEAD0["classification_heads[0]"]
        FEATURES --> HEAD1["classification_heads[1]"]
        FEATURES --> HEADN["classification_heads[n]"]
        
        HEAD_IDX -.selects.-> HEAD0
        HEAD_IDX -.selects.-> HEAD1
        HEAD_IDX -.selects.-> HEADN
        
        HEAD0 --> OUTPUT["task-specific logits"]
        HEAD1 --> OUTPUT
        HEADN --> OUTPUT
    end
```

**Sources:** [src/modeling.py:113-143]()

### Initialization

The constructor `MultiHeadImageClassifier(image_encoder, classification_heads)` accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `image_encoder` | `ImageEncoder` | Shared feature extractor for all tasks |
| `classification_heads` | `list[ClassificationHead]` | List of task-specific heads, stored as `torch.nn.ModuleList` |

The heads are wrapped in `torch.nn.ModuleList` to ensure proper parameter registration [src/modeling.py:117]().

**Sources:** [src/modeling.py:113-120]()

### Forward Pass with Head Selection

The `forward(inputs, head_idx)` method requires explicit head selection:

```
features = self.image_encoder(inputs)
outputs = self.classification_heads[head_idx](features)
return outputs
```

The `head_idx` parameter determines which classification head processes the shared features [src/modeling.py:127-130]().

**Sources:** [src/modeling.py:127-133]()

### Multi-Head Operations

| Method | Purpose | Implementation Notes |
|--------|---------|---------------------|
| `freeze_head()` | Freezes all classification heads | Iterates through `self.classification_heads` setting `requires_grad=False` [src/modeling.py:122-125]() |
| `forward(inputs, head_idx)` | Processes inputs with selected head | Requires `head_idx` to route features to specific head [src/modeling.py:127-130]() |
| `save()` / `load()` | Persists entire multi-head model | Uses `utils.torch_save()` / `utils.torch_load()` [src/modeling.py:135-142]() |

**Sources:** [src/modeling.py:122-142]()

## Classification Head Construction

The classification heads are constructed from text embeddings using the CLIP zero-shot paradigm. This process is implemented in [src/heads.py]().

### Zero-Shot Head Building Process

```mermaid
sequenceDiagram
    participant Client
    participant get_classification_head as "get_classification_head()"
    participant build_classification_head as "build_classification_head()"
    participant Templates as "get_templates()"
    participant Dataset as "get_dataset()"
    participant OpenCLIP as "model.encode_text()"
    
    Client->>get_classification_head: args, dataset
    
    alt Head exists on disk
        get_classification_head->>get_classification_head: Load from cache
        get_classification_head-->>Client: cached ClassificationHead
    else Build new head
        get_classification_head->>build_classification_head: model, dataset_name, ...
        
        build_classification_head->>Templates: get_templates(dataset_name)
        Templates-->>build_classification_head: template functions
        
        build_classification_head->>Dataset: get_dataset(dataset_name, ...)
        Dataset-->>build_classification_head: dataset with classnames
        
        loop For each classname
            build_classification_head->>build_classification_head: Apply templates:<br/>["a photo of a {classname}"]
            build_classification_head->>OpenCLIP: encode_text(tokenized_texts)
            OpenCLIP-->>build_classification_head: text embeddings
            build_classification_head->>build_classification_head: Normalize and average<br/>embeddings
        end
        
        build_classification_head->>build_classification_head: Stack into weight matrix,<br/>scale by logit_scale
        build_classification_head-->>get_classification_head: ClassificationHead(weights)
        get_classification_head->>get_classification_head: Save to disk
        get_classification_head-->>Client: ClassificationHead
    end
```

**Sources:** [src/heads.py:13-66]()

### build_classification_head() Implementation

The `build_classification_head(model, dataset_name, template, data_location, device)` function [src/heads.py:13-51]() constructs zero-shot weights:

| Step | Line Numbers | Operation |
|------|--------------|-----------|
| 1. Get templates | [14]() | Retrieves dataset-specific text templates via `get_templates(dataset_name)` |
| 2. Load dataset | [17-21]() | Loads dataset to access `classnames` attribute |
| 3. Build class embeddings | [26-39]() | For each class: applies templates, tokenizes, encodes, normalizes, averages |
| 4. Stack embeddings | [41-42]() | Stacks class embeddings and transposes to shape `(embed_dim, num_classes)` |
| 5. Scale by logit_scale | [44]() | Multiplies by `logit_scale.exp()` for temperature scaling |
| 6. Create head | [49]() | Returns `ClassificationHead(normalize=True, weights=zeroshot_weights)` |

**Text Template Processing:** For each class name, multiple templates (e.g., "a photo of a {class}", "a rendering of a {class}") are applied, encoded, and averaged to create robust class representations [src/heads.py:28-39]().

**Normalization:** Text embeddings are L2-normalized before averaging `embeddings /= embeddings.norm(dim=-1, keepdim=True)` [src/heads.py:34](), and the averaged embedding is normalized again [src/heads.py:37]().

**Sources:** [src/heads.py:13-51]()

### get_classification_head() Caching

The `get_classification_head(args, dataset)` function [src/heads.py:54-66]() implements a disk cache:

```mermaid
graph TB
    CALL["get_classification_head(args, dataset)"]
    CHECK{"Head exists at<br/>args.save/head_{dataset}.pt?"}
    LOAD["Load from disk:<br/>ClassificationHead.load(filename)"]
    BUILD["Build new head:<br/>build_classification_head()"]
    SAVE["Save to disk:<br/>classification_head.save(filename)"]
    RETURN["Return ClassificationHead"]
    
    CALL --> CHECK
    CHECK -->|Yes| LOAD
    CHECK -->|No| BUILD
    LOAD --> RETURN
    BUILD --> SAVE
    SAVE --> RETURN
```

**Cache Filename Format:** `{args.save}/head_{dataset}.pt` [src/heads.py:55]()

**Sources:** [src/heads.py:54-66]()

## Model Persistence

All model components implement `save()` and `load()` methods for checkpoint management.

### Persistence API Summary

| Class | Save Method | Load Method | Serialization Format |
|-------|-------------|-------------|---------------------|
| `ImageEncoder` | `save(filename)` [src/modeling.py:33-35]() | `load(model_name, filename)` [src/modeling.py:37-41]() | Full object via `utils.torch_save()` |
| `ClassificationHead` | `save(filename)` [src/modeling.py:72-74]() | `load(filename)` [src/modeling.py:76-79]() | Full object via `utils.torch_save()` |
| `ImageClassifier` | `save(filename)` [src/modeling.py:103-105]() | `load(filename)` [src/modeling.py:107-110]() | Full object via `utils.torch_save()` |
| `MultiHeadImageClassifier` | `save(filename)` [src/modeling.py:135-137]() | `load(filename)` [src/modeling.py:139-142]() | Full object via `utils.torch_save()` |

All persistence methods use the `utils.torch_save()` and `utils.torch_load()` utilities for consistent serialization.

**Sources:** [src/modeling.py:33-48](), [src/modeling.py:72-79](), [src/modeling.py:103-110](), [src/modeling.py:135-142]()

## Integration with Task Vectors

The modular architecture enables task vector operations on individual components:

```mermaid
graph LR
    subgraph "Pretrained Model"
        PT_IE["ImageEncoder<br/>(pretrained weights)"]
        PT_CH["ClassificationHead"]
    end
    
    subgraph "Finetuned Model"
        FT_IE["ImageEncoder<br/>(finetuned weights)"]
        FT_CH["ClassificationHead"]
    end
    
    subgraph "TaskVector Operation"
        TV["TaskVector<br/>(weight differences)"]
        TV_OP["Arithmetic operations:<br/>+, -, sum()"]
        APPLY["apply_to(pretrained, scaling_coef)"]
    end
    
    subgraph "Modified Model"
        MOD_IE["ImageEncoder<br/>(modified weights)"]
        MOD_CH["ClassificationHead"]
    end
    
    PT_IE --> TV
    FT_IE --> TV
    TV --> TV_OP
    TV_OP --> APPLY
    PT_IE --> APPLY
    APPLY --> MOD_IE
```

**Task Vector Focus:** Task vectors primarily modify `ImageEncoder` weights, as the classification heads are typically task-specific and not subject to arithmetic operations. The encoder's shared representations are what enable cross-task transfer through weight-space arithmetic.

For detailed information on task vector operations, see [Core Concepts: Task Vectors and Task Arithmetic](#3).

**Sources:** [src/modeling.py:8-48](), [src/task_vectors.py]()

---

# Page: ImageEncoder

# ImageEncoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modeling.py](src/modeling.py)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

The `ImageEncoder` class is a PyTorch module wrapper around OpenCLIP vision models that provides feature extraction capabilities for the task vectors system. This document covers the implementation details, initialization process, feature extraction interface, and integration with other components in the repository.

For information about how classification heads use these features, see [Classification Heads](#4.2). For details on complete classifier models, see [ImageClassifier and MultiHeadImageClassifier](#4.3).

**Sources:** [src/modeling.py:8-48]()

---

## Overview

The `ImageEncoder` serves as the vision backbone for all image classification tasks in the repository. It wraps pretrained OpenCLIP models and exposes a simplified interface for extracting image features. The encoder's weights are the primary target for task vector arithmetic operations, enabling the core task arithmetic paradigm.

| Property | Description |
|----------|-------------|
| **Base Class** | `torch.nn.Module` |
| **Location** | [src/modeling.py:8-48]() |
| **Primary Role** | Extract image features from pretrained vision models |
| **Key Dependencies** | `open_clip` library, PyTorch |
| **Modified By** | `TaskVector.apply_to()` method |

**Sources:** [src/modeling.py:8-48]()

---

## Class Structure and Relationships

The following diagram shows how `ImageEncoder` fits into the model architecture and its relationships with other components:

```mermaid
graph TB
    subgraph "External Dependencies"
        OPENCLIP["open_clip library<br/>create_model_and_transforms()"]
        TORCH["torch.nn.Module"]
    end
    
    subgraph "ImageEncoder Class"
        IE_INIT["__init__(args, keep_lang)"]
        IE_MODEL["self.model<br/>(OpenCLIP vision model)"]
        IE_PREPROCESS["self.train_preprocess<br/>self.val_preprocess"]
        IE_FORWARD["forward(images)"]
        IE_SAVE["save(filename)"]
        IE_LOAD["load(model_name, filename)<br/>load_from_state_dict()"]
    end
    
    subgraph "Integration Points"
        IC["ImageClassifier<br/>(src/modeling.py:82-111)"]
        MHIC["MultiHeadImageClassifier<br/>(src/modeling.py:113-143)"]
        TV["TaskVector.apply_to()<br/>(src/task_vectors.py:49-61)"]
        FT["finetune()<br/>(src/finetune.py)"]
    end
    
    TORCH --> IE_INIT
    OPENCLIP --> IE_INIT
    IE_INIT --> IE_MODEL
    IE_INIT --> IE_PREPROCESS
    IE_MODEL --> IE_FORWARD
    
    IE_FORWARD --> IC
    IE_FORWARD --> MHIC
    IE_PREPROCESS --> IC
    IE_PREPROCESS --> MHIC
    
    IE_SAVE --> TV
    IE_LOAD --> TV
    IE_MODEL --> FT
```

**Sources:** [src/modeling.py:8-48](), [src/modeling.py:82-111](), [src/modeling.py:113-143](), [src/task_vectors.py:49-61]()

---

## Initialization and Configuration

### Constructor Signature

The `ImageEncoder` initializes with command-line arguments and an optional language model retention flag:

```python
def __init__(self, args, keep_lang=False)
```

[src/modeling.py:9]()

### Initialization Flow

```mermaid
flowchart TD
    START["ImageEncoder.__init__(args, keep_lang)"]
    PARSE["Parse args.model string"]
    SPLIT{"Contains<br/>'__pretrained__'?"}
    EXTRACT["Extract name and pretrained<br/>name, pretrained = args.model.split()"]
    DEFAULT["Use defaults<br/>name = args.model<br/>pretrained = 'openai'"]
    CREATE["open_clip.create_model_and_transforms()<br/>name, pretrained, cache_dir"]
    ASSIGN["Assign to self.model<br/>self.train_preprocess<br/>self.val_preprocess"]
    CACHE["Set self.cache_dir = args.cache_dir"]
    CHECK{"keep_lang==False<br/>AND has transformer?"}
    DELETE["Delete language model<br/>delattr(self.model, 'transformer')"]
    END["Initialization complete"]
    
    START --> PARSE
    PARSE --> SPLIT
    SPLIT -->|Yes| EXTRACT
    SPLIT -->|No| DEFAULT
    EXTRACT --> CREATE
    DEFAULT --> CREATE
    CREATE --> ASSIGN
    ASSIGN --> CACHE
    CACHE --> CHECK
    CHECK -->|Yes| DELETE
    CHECK -->|No| END
    DELETE --> END
```

**Sources:** [src/modeling.py:9-24]()

### Model Name Format

The `args.model` parameter accepts two formats:

| Format | Example | Description |
|--------|---------|-------------|
| Simple name | `"ViT-B-32"` | Uses OpenAI pretrained weights by default |
| Explicit pretrained | `"ViT-B-32__pretrained__laion2b_s34b_b79k"` | Specifies custom pretrained weights |

The double underscore `__pretrained__` delimiter separates the model architecture name from the pretrained weights identifier.

**Sources:** [src/modeling.py:13-17]()

### Language Model Removal

By default (`keep_lang=False`), the encoder removes the language transformer component to save memory and computation, since task vectors primarily operate on vision encoders:

```python
if not keep_lang and hasattr(self.model, 'transformer'):
    delattr(self.model, 'transformer')
```

[src/modeling.py:23-24]()

This optimization is safe because classification heads are built separately using text embeddings (see [Classification Heads](#4.2)).

**Sources:** [src/modeling.py:23-24]()

---

## Feature Extraction Interface

### Forward Method

The primary interface for extracting features from images:

```python
def forward(self, images):
    assert self.model is not None
    return self.model.encode_image(images)
```

[src/modeling.py:26-28]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `images` | `torch.Tensor` | Input image tensor, shape `(batch_size, channels, height, width)` |
| **Returns** | `torch.Tensor` | Feature tensor, shape `(batch_size, feature_dim)` |

### Callable Interface

The class implements `__call__` for convenience:

```python
def __call__(self, inputs):
    return self.forward(inputs)
```

[src/modeling.py:30-31]()

This allows using `encoder(images)` as shorthand for `encoder.forward(images)`.

**Sources:** [src/modeling.py:26-31]()

### Feature Extraction Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        RAW["Raw Images"]
        PREPROCESS["Preprocessing<br/>(train_preprocess or<br/>val_preprocess)"]
        TENSOR["Image Tensors<br/>(B, C, H, W)"]
    end
    
    subgraph "ImageEncoder"
        FORWARD["forward(images)"]
        ENCODE["self.model.encode_image()"]
    end
    
    subgraph "Output"
        FEATURES["Feature Vectors<br/>(B, feature_dim)"]
    end
    
    RAW --> PREPROCESS
    PREPROCESS --> TENSOR
    TENSOR --> FORWARD
    FORWARD --> ENCODE
    ENCODE --> FEATURES
```

**Sources:** [src/modeling.py:26-31](), [src/modeling.py:88-89]()

---

## Preprocessing Transforms

The encoder exposes preprocessing transforms that are specific to the underlying OpenCLIP model:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self.train_preprocess` | Transform | Image preprocessing for training (includes augmentation) |
| `self.val_preprocess` | Transform | Image preprocessing for validation/testing (no augmentation) |

[src/modeling.py:18-19]()

These transforms are automatically set by `open_clip.create_model_and_transforms()` and propagated to `ImageClassifier` instances that use this encoder:

```python
# From ImageClassifier.__init__
if self.image_encoder is not None:
    self.train_preprocess = self.image_encoder.train_preprocess
    self.val_preprocess = self.image_encoder.val_preprocess
```

[src/modeling.py:87-89]()

**Sources:** [src/modeling.py:18-19](), [src/modeling.py:87-89]()

---

## Model Persistence

### Saving Encoders

```python
def save(self, filename):
    print(f'Saving image encoder to {filename}')
    utils.torch_save(self, filename)
```

[src/modeling.py:33-35]()

The entire encoder (including the OpenCLIP model weights and configuration) is saved to the specified file path.

### Loading Encoders

The class provides two loading methods:

```python
@classmethod
def load(cls, model_name, filename):
    print(f'Loading image encoder from {filename}')
    state_dict = torch.load(filename)
    return cls.load(model_name, state_dict)

@classmethod
def load_from_state_dict(cls, model_name, state_dict):
    # Note: Implementation appears incomplete in source
    ...
```

[src/modeling.py:37-48]()

**Note:** The loading methods in the source appear to have implementation issues (recursive call in `load`, incomplete `load_from_state_dict`). In practice, encoders are typically loaded as part of complete `ImageClassifier` checkpoints via `torch.load()`.

**Sources:** [src/modeling.py:33-48]()

---

## Integration with Task Vectors

The `ImageEncoder` is the primary target for task vector operations. When a task vector is applied to a pretrained model, it modifies the encoder's weights:

```mermaid
sequenceDiagram
    participant TV as TaskVector
    participant CKPT as Checkpoint File
    participant MODEL as ImageClassifier
    participant ENCODER as ImageEncoder
    participant WEIGHTS as Model Weights
    
    TV->>CKPT: torch.load(pretrained_checkpoint)
    CKPT-->>TV: pretrained_model
    TV->>MODEL: pretrained_model.state_dict()
    MODEL->>ENCODER: Access image_encoder weights
    ENCODER-->>MODEL: State dict with encoder keys
    MODEL-->>TV: Complete state dict
    
    loop For each weight key
        TV->>TV: new_state_dict[key] = <br/>pretrained[key] + scaling_coef * vector[key]
    end
    
    TV->>MODEL: load_state_dict(new_state_dict)
    MODEL->>ENCODER: Update image_encoder weights
    ENCODER->>WEIGHTS: Modified weights applied
    MODEL-->>TV: Modified model
```

**Sources:** [src/task_vectors.py:49-61]()

### Weight Space Structure

The encoder's state dict contains keys for various components of the vision model:

| Key Pattern | Component | Example |
|-------------|-----------|---------|
| `image_encoder.model.visual.*` | Vision transformer weights | `image_encoder.model.visual.transformer.resblocks.0.attn.in_proj_weight` |
| `image_encoder.model.visual.proj` | Projection layer | Feature projection to embedding space |
| `image_encoder.model.visual.ln_*` | Layer normalization | Pre/post normalization layers |

Task vectors compute and store differences in these weights, enabling arithmetic operations in weight space.

**Sources:** [src/task_vectors.py:17-23](), [src/modeling.py:8-48]()

---

## Integration with Classifiers

### ImageClassifier Integration

The `ImageClassifier` combines an `ImageEncoder` with a `ClassificationHead`:

```mermaid
graph LR
    subgraph "ImageClassifier"
        IE["ImageEncoder<br/>self.image_encoder"]
        CH["ClassificationHead<br/>self.classification_head"]
    end
    
    INPUT["Input Images"] --> IE
    IE -->|"Features<br/>(B, feature_dim)"| CH
    CH --> OUTPUT["Logits<br/>(B, num_classes)"]
```

[src/modeling.py:82-111]()

**Sources:** [src/modeling.py:82-111]()

### MultiHeadImageClassifier Integration

The `MultiHeadImageClassifier` uses a shared `ImageEncoder` for multiple classification heads:

```mermaid
graph TD
    INPUT["Input Images"]
    IE["Shared ImageEncoder"]
    HEAD0["ClassificationHead 0<br/>(Dataset A)"]
    HEAD1["ClassificationHead 1<br/>(Dataset B)"]
    HEADN["ClassificationHead N<br/>(Dataset Z)"]
    
    INPUT --> IE
    IE -->|"Features"| HEAD0
    IE -->|"Features"| HEAD1
    IE -->|"Features"| HEADN
```

[src/modeling.py:113-143]()

The shared encoder allows efficient multi-task evaluation without redundant feature extraction.

**Sources:** [src/modeling.py:113-143]()

---

## Cache Directory Configuration

The encoder stores a reference to the cache directory for potential feature caching:

```python
self.cache_dir = args.cache_dir
```

[src/modeling.py:21]()

While the `cache_dir` attribute is set during initialization, actual feature caching is implemented at the dataset level (see [Feature Caching and Optimization](#8.1)).

**Sources:** [src/modeling.py:21]()

---

## OpenCLIP Model Zoo

The `ImageEncoder` supports any model from the OpenCLIP model zoo. Common configurations include:

| Model Architecture | Pretrained Dataset | Usage |
|-------------------|-------------------|-------|
| `ViT-B-32` | OpenAI CLIP | Default, balanced performance |
| `ViT-L-14` | OpenAI CLIP | Higher accuracy, more parameters |
| `ViT-B-32__pretrained__laion2b_s34b_b79k` | LAION-2B | Alternative pretraining |
| `ViT-B-16` | OpenAI CLIP | Higher resolution input |

The full list of available models is determined by the `open_clip` library. The model architecture affects:
- Feature dimensionality
- Input resolution requirements
- Preprocessing transforms
- Computational cost

**Sources:** [src/modeling.py:13-19]()

---

## State Dict Keys and Task Vector Compatibility

When task vectors are created from model checkpoints, they extract weight differences. The `ImageEncoder` state dict keys follow this structure:

```
image_encoder.model.visual.conv1.weight
image_encoder.model.visual.transformer.resblocks.0.ln_1.weight
image_encoder.model.visual.transformer.resblocks.0.ln_1.bias
image_encoder.model.visual.transformer.resblocks.0.attn.in_proj_weight
image_encoder.model.visual.transformer.resblocks.0.attn.in_proj_bias
...
```

The `TaskVector.__init__` method filters out non-trainable parameters:

```python
if pretrained_state_dict[key].dtype in [torch.int64, torch.uint8]:
    continue
```

[src/task_vectors.py:21-22]()

This ensures only floating-point parameters (actual weights) are included in task vectors, excluding integer-typed configuration parameters.

**Sources:** [src/task_vectors.py:17-23](), [src/modeling.py:8-48]()

---

## Summary

The `ImageEncoder` class provides a clean abstraction over OpenCLIP vision models with the following key characteristics:

1. **Initialization**: Flexible model loading with support for custom pretrained weights and optional language model removal
2. **Feature Extraction**: Simple forward interface that delegates to OpenCLIP's `encode_image()`
3. **Preprocessing**: Exposes model-specific transforms for both training and evaluation
4. **Persistence**: Save/load functionality for model checkpoints
5. **Task Vector Integration**: Weights are modified by task vector arithmetic operations
6. **Classifier Integration**: Serves as the feature backbone for both single-head and multi-head classifiers

The encoder is central to the task vectors paradigm, as its weights are the primary target of arithmetic operations that enable model behavior modification without retraining.

**Sources:** [src/modeling.py:8-48](), [src/task_vectors.py:49-61]()

---

# Page: Classification Heads

# Classification Heads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/templates.py](src/datasets/templates.py)
- [src/heads.py](src/heads.py)
- [src/modeling.py](src/modeling.py)

</details>



## Purpose and Scope

This document explains the classification head system in the task vectors repository, specifically how zero-shot classification heads are constructed from text embeddings. Classification heads convert image features into class predictions using weights derived from text descriptions of classes.

For information about the image encoder that produces features, see [ImageEncoder](#4.1). For details on how classification heads are integrated into complete classifiers, see [ImageClassifier and MultiHeadImageClassifier](#4.3). For comprehensive documentation on the text templates used to generate embeddings, see [Text Templates for Zero-Shot Classification](#5.4).

**Sources:** [src/heads.py](), [src/modeling.py:52-80]()

---

## Overview of Classification Heads

Classification heads in this system implement **zero-shot classification** by using text embeddings as classification weights. Instead of learning weights through training on labeled images, the system encodes text descriptions of classes using a vision-language model (OpenCLIP) and uses these text embeddings as the weights of a linear classifier.

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Zero-Shot Weights** | Text embeddings that serve as classifier weights without training on images |
| **Text Templates** | Dataset-specific prompt templates that describe each class (e.g., "a photo of a {class}") |
| **Embedding Averaging** | Multiple text variants per class are encoded and averaged to improve robustness |
| **Normalization** | Both text embeddings and image features are L2-normalized for cosine similarity |
| **Logit Scaling** | Temperature parameter from OpenCLIP applied to control prediction sharpness |

**Sources:** [src/heads.py:13-51](), [src/modeling.py:52-80]()

---

## Classification Head Architecture

### ClassificationHead Class

The `ClassificationHead` class extends `torch.nn.Linear` to implement a linear classifier with optional input normalization:

```
ClassificationHead(normalize, weights, biases=None)
```

**Key Features:**
- Inherits from `torch.nn.Linear` for compatibility with PyTorch training pipelines
- `normalize` parameter controls whether input features are L2-normalized before classification
- `weights` are initialized from pre-computed text embeddings
- `biases` typically set to zero for zero-shot classification
- Provides `save()` and `load()` methods for serialization

**Sources:** [src/modeling.py:52-80]()

### ClassificationHead Implementation Diagram

```mermaid
graph TB
    Input["Input Features<br/>(from ImageEncoder)"]
    Norm["Normalization<br/>(if self.normalize=True)"]
    Linear["Linear Layer<br/>(torch.nn.Linear)"]
    Output["Logits<br/>(class predictions)"]
    
    Weights["self.weight<br/>(text embeddings)"]
    Biases["self.bias<br/>(typically zeros)"]
    
    Input --> Norm
    Norm --> Linear
    Weights --> Linear
    Biases --> Linear
    Linear --> Output
    
    SaveLoad["save() / load()<br/>Serialization Methods"]
    Linear -.-> SaveLoad
```

**Sources:** [src/modeling.py:52-80]()

### Forward Pass Implementation

The forward pass normalizes inputs (if configured) and applies the linear transformation:

```
forward(inputs):
    if self.normalize:
        inputs = inputs / inputs.norm(dim=-1, keepdim=True)
    return super().forward(inputs)
```

**Key Points:**
- L2 normalization ensures features have unit norm
- After normalization, the linear layer computes cosine similarity between features and text embeddings
- The result is scaled logits suitable for cross-entropy loss or softmax

**Sources:** [src/modeling.py:64-67]()

---

## Building Classification Heads from Text Embeddings

### The Build Process

The `build_classification_head()` function constructs classification heads by encoding text descriptions of classes:

```mermaid
flowchart TD
    Start["build_classification_head()"]
    GetTemplates["get_templates(dataset_name)"]
    GetDataset["get_dataset(dataset_name)"]
    
    LoopStart["For each classname"]
    GenerateTexts["Generate text variants<br/>using templates"]
    Tokenize["open_clip.tokenize(texts)"]
    Encode["model.encode_text(texts)"]
    NormEmbed["Normalize embeddings"]
    AvgEmbed["Average across variants"]
    NormAvg["Normalize averaged embedding"]
    
    Stack["Stack all class embeddings"]
    Transpose["Transpose to<br/>[output_dim, input_dim]"]
    Scale["Multiply by logit_scale.exp()"]
    
    CreateHead["ClassificationHead(normalize=True,<br/>weights=zeroshot_weights)"]
    Return["Return classification_head"]
    
    Start --> GetTemplates
    Start --> GetDataset
    GetTemplates --> LoopStart
    GetDataset --> LoopStart
    
    LoopStart --> GenerateTexts
    GenerateTexts --> Tokenize
    Tokenize --> Encode
    Encode --> NormEmbed
    NormEmbed --> AvgEmbed
    AvgEmbed --> NormAvg
    NormAvg --> LoopStart
    
    LoopStart --> Stack
    Stack --> Transpose
    Transpose --> Scale
    Scale --> CreateHead
    CreateHead --> Return
```

**Sources:** [src/heads.py:13-51]()

### Detailed Steps

#### Step 1: Text Variant Generation

For each class, the system generates multiple text descriptions using templates:

```python
for classname in dataset.classnames:
    texts = []
    for t in template:
        texts.append(t(classname))
```

Example for CIFAR10 "airplane" class:
- "a photo of a airplane."
- "a blurry photo of a airplane."
- "a black and white photo of a airplane."
- ... (18 total variants)

**Sources:** [src/heads.py:28-31]()

#### Step 2: Text Encoding

Text variants are tokenized and encoded using OpenCLIP's text encoder:

```python
texts = open_clip.tokenize(texts).to(device)
embeddings = model.encode_text(texts)
embeddings /= embeddings.norm(dim=-1, keepdim=True)
```

Each text string becomes a normalized embedding vector in the same space as image features.

**Sources:** [src/heads.py:32-34]()

#### Step 3: Embedding Aggregation

Multiple text embeddings per class are averaged and re-normalized:

```python
embeddings = embeddings.mean(dim=0, keepdim=True)
embeddings /= embeddings.norm()
```

This produces a single robust embedding per class that captures multiple perspectives.

**Sources:** [src/heads.py:36-37]()

#### Step 4: Weight Matrix Construction

Class embeddings are stacked and transposed to form the weight matrix:

```python
zeroshot_weights = torch.stack(zeroshot_weights, dim=0)
zeroshot_weights = torch.transpose(zeroshot_weights, 0, 2)
zeroshot_weights *= logit_scale.exp()
zeroshot_weights = zeroshot_weights.squeeze().float()
zeroshot_weights = torch.transpose(zeroshot_weights, 0, 1)
```

The final shape is `[num_classes, embedding_dim]`, suitable for `torch.nn.Linear`.

**Sources:** [src/heads.py:41-47]()

---

## Text Templates

Text templates define how class names are converted into natural language descriptions. Each dataset has customized templates that reflect the visual domain.

### Template Structure

Templates are lambda functions that take a class name and return a formatted string:

```python
lambda c: f'a photo of a {c}.'
```

### Dataset-Specific Templates

| Dataset | Template Count | Example Templates |
|---------|----------------|-------------------|
| **MNIST** | 1 | `"a photo of the number: '{c}'"` |
| **CIFAR10/100** | 18 | `"a photo of a {c}."`, `"a blurry photo of a {c}."` |
| **ImageNet** | 80 | `"a photo of a {c}."`, `"a sculpture of a {c}."`, `"graffiti of a {c}."` |
| **Cars** | 8 | `"a photo of a {c}."`, `"a photo of my dirty {c}."` |
| **EuroSAT** | 3 | `"a centered satellite photo of {c}."` |
| **RESISC45** | 18 | `"satellite imagery of {c}."`, `"aerial view of {c}."` |
| **DTD** | 8 | `"a photo of a {c} texture."`, `"a photo of a {c} pattern."` |
| **GTSRB** | 3 | `"a zoomed in photo of a '{c}' traffic sign."` |

**Sources:** [src/datasets/templates.py:1-218]()

### Template Registry

The `dataset_to_template` dictionary maps dataset names to their template lists:

```python
dataset_to_template = {
    'Cars': cars_template,
    'CIFAR10': cifar10_template,
    'CIFAR100': cifar100_template,
    # ... 13 datasets total
}
```

The `get_templates()` function retrieves templates by dataset name, handling validation dataset variants:

```python
def get_templates(dataset_name):
    if dataset_name.endswith('Val'):
        return get_templates(dataset_name.replace('Val', ''))
    assert dataset_name in dataset_to_template
    return dataset_to_template[dataset_name]
```

**Sources:** [src/datasets/templates.py:204-225]()

---

## Caching and Retrieval

### Classification Head Caching

The `get_classification_head()` function implements a caching mechanism to avoid rebuilding heads:

```mermaid
graph TD
    Start["get_classification_head(args, dataset)"]
    BuildPath["filename = args.save / head_{dataset}.pt"]
    CheckExists{"File exists?"}
    
    Load["ClassificationHead.load(filename)"]
    ReturnCached["Return cached head"]
    
    BuildModel["model = ImageEncoder(args,<br/>keep_lang=True).model"]
    BuildHead["classification_head =<br/>build_classification_head(...)"]
    Save["classification_head.save(filename)"]
    ReturnNew["Return new head"]
    
    Start --> BuildPath
    BuildPath --> CheckExists
    CheckExists -->|Yes| Load
    Load --> ReturnCached
    
    CheckExists -->|No| BuildModel
    BuildModel --> BuildHead
    BuildHead --> Save
    Save --> ReturnNew
```

**Sources:** [src/heads.py:54-65]()

### Cache File Structure

Classification heads are saved with the naming convention:

```
{args.save}/head_{dataset}.pt
```

Example paths:
- `checkpoints/ViT-B-32/head_CIFAR10.pt`
- `checkpoints/ViT-B-32/head_ImageNet.pt`
- `checkpoints/ViT-B-32/head_Cars.pt`

### Benefits of Caching

| Benefit | Description |
|---------|-------------|
| **Performance** | Building heads requires encoding hundreds/thousands of text descriptions |
| **Consistency** | Same head used across experiments for fair comparison |
| **Reusability** | Heads can be shared across different fine-tuning runs |
| **Model Independence** | Heads are model-specific but task-agnostic |

**Sources:** [src/heads.py:54-65]()

---

## Integration with ImageClassifier

### Classification Head Usage

Classification heads are combined with image encoders to form complete classifiers:

```mermaid
graph LR
    subgraph "ImageEncoder"
        Images["Input Images"]
        VisualModel["OpenCLIP Visual Model"]
        Features["Image Features<br/>(normalized vectors)"]
    end
    
    subgraph "ClassificationHead"
        Weights["Text Embedding Weights"]
        LinearLayer["Linear Layer<br/>(cosine similarity)"]
        Logits["Class Logits"]
    end
    
    Images --> VisualModel
    VisualModel --> Features
    Features --> LinearLayer
    Weights --> LinearLayer
    LinearLayer --> Logits
```

**Sources:** [src/modeling.py:82-111]()

### ImageClassifier Construction

```python
image_encoder = ImageEncoder(args)
classification_head = get_classification_head(args, dataset)
classifier = ImageClassifier(image_encoder, classification_head)
```

The `ImageClassifier` forwards inputs through the encoder, then the head:

```python
def forward(self, inputs):
    features = self.image_encoder(inputs)
    outputs = self.classification_head(features)
    return outputs
```

**Sources:** [src/modeling.py:82-111]()

### Multi-Head Classification

For multi-task scenarios, `MultiHeadImageClassifier` shares an encoder across multiple heads:

```mermaid
graph TB
    Images["Input Images"]
    Encoder["Shared ImageEncoder"]
    Features["Shared Features"]
    
    Head1["ClassificationHead 1<br/>(Task A)"]
    Head2["ClassificationHead 2<br/>(Task B)"]
    HeadN["ClassificationHead N<br/>(Task N)"]
    
    Logits1["Logits for Task A"]
    Logits2["Logits for Task B"]
    LogitsN["Logits for Task N"]
    
    Images --> Encoder
    Encoder --> Features
    Features --> Head1
    Features --> Head2
    Features --> HeadN
    
    Head1 --> Logits1
    Head2 --> Logits2
    HeadN --> LogitsN
```

**Sources:** [src/modeling.py:113-143]()

---

## Classification Head Properties

### Relationship to Task Vectors

Classification heads have important properties in the task vector paradigm:

| Property | Implication |
|----------|-------------|
| **Task-Specific** | Different datasets require different classification heads |
| **Fixed During Fine-tuning** | Heads can be frozen (`freeze_head()`) to fine-tune only the encoder |
| **Zero-Shot Baseline** | Provide baseline performance before any task-specific training |
| **Reusable** | Same head used for pretrained, finetuned, and task-vector-modified models |

**Key Insight:** When creating task vectors, the classification head typically remains unchanged. Task vectors operate on the image encoder weights, while the classification head defines the output space. This separation enables:

1. **Transfer Learning:** Apply task vectors to different downstream tasks by swapping heads
2. **Multi-Task Learning:** Combine task vectors from different tasks, then evaluate with task-specific heads
3. **Task Negation:** Degrade performance on one task without affecting the ability to classify other tasks

**Sources:** [src/modeling.py:91-93](), [src/modeling.py:122-125]()

---

## Summary

Classification heads in the task vectors repository implement zero-shot classification through text embeddings:

1. **Text templates** provide dataset-specific descriptions of classes
2. **OpenCLIP's text encoder** converts descriptions into embedding vectors
3. **Embedding aggregation** averages multiple variants per class for robustness
4. **ClassificationHead** wraps text embeddings as linear classifier weights
5. **Caching mechanism** stores pre-built heads for reuse across experiments
6. **ImageClassifier** combines heads with image encoders for complete models

This architecture enables zero-shot classification and provides a consistent output space for evaluating task vectors and their arithmetic operations.

**Sources:** [src/heads.py](), [src/modeling.py:52-143](), [src/datasets/templates.py]()

---

# Page: ImageClassifier and MultiHeadImageClassifier

# ImageClassifier and MultiHeadImageClassifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heads.py](src/heads.py)
- [src/modeling.py](src/modeling.py)

</details>



## Purpose and Scope

This document describes the `ImageClassifier` and `MultiHeadImageClassifier` classes, which serve as complete image classification models by combining an image encoder with one or more classification heads. These classes represent the highest-level abstractions in the model architecture, providing a unified interface for both zero-shot classification and fine-tuned classification tasks.

For details on the encoder component, see [ImageEncoder](#4.1). For information on how classification heads are constructed, see [Classification Heads](#4.2).

**Sources:** [src/modeling.py:82-142]()

---

## Overview

The repository provides two complete classifier implementations:

| Class | Purpose | Architecture | Use Case |
|-------|---------|-------------|----------|
| `ImageClassifier` | Single-task classification | 1 encoder + 1 head | Standard classification, task vector creation |
| `MultiHeadImageClassifier` | Multi-task classification | 1 encoder + N heads | Efficient multi-task learning with shared features |

Both classes inherit from `torch.nn.Module` and provide a consistent interface for forward passes, saving, and loading. The key architectural difference is that `MultiHeadImageClassifier` maintains multiple classification heads sharing a single encoder, enabling efficient multi-task inference.

**Sources:** [src/modeling.py:82-142]()

---

## Architecture: ImageClassifier

### Class Definition

The `ImageClassifier` class combines an `ImageEncoder` and a `ClassificationHead` into a complete classification model.

```mermaid
graph TB
    Input["Input Images<br/>(batch_size, channels, height, width)"]
    
    subgraph ImageClassifier["ImageClassifier (torch.nn.Module)"]
        Encoder["image_encoder<br/>(ImageEncoder)"]
        Head["classification_head<br/>(ClassificationHead)"]
        
        Preprocess["train_preprocess<br/>val_preprocess<br/>(inherited from encoder)"]
    end
    
    Features["Image Features<br/>(batch_size, feature_dim)"]
    Output["Class Logits<br/>(batch_size, num_classes)"]
    
    Input --> Encoder
    Encoder --> Features
    Features --> Head
    Head --> Output
    
    Preprocess -.provided by.-> Encoder
```

**Diagram: ImageClassifier Architecture**

The `ImageClassifier` [src/modeling.py:82-110]() implements a two-stage pipeline where images are first encoded into feature representations, then mapped to class logits through a linear classification head.

**Sources:** [src/modeling.py:82-110]()

### Constructor

```python
ImageClassifier(image_encoder, classification_head)
```

**Parameters:**
- `image_encoder` (`ImageEncoder`): The image encoder component that extracts features from images
- `classification_head` (`ClassificationHead`): The classification head that maps features to class logits

**Behavior:**
- Stores references to both components [src/modeling.py:85-86]()
- Inherits preprocessing transforms from the encoder [src/modeling.py:87-89]()
- Sets `train_preprocess` and `val_preprocess` attributes for data augmentation/normalization

**Sources:** [src/modeling.py:83-89]()

### Forward Pass

```mermaid
sequenceDiagram
    participant Caller
    participant IC as ImageClassifier
    participant IE as image_encoder
    participant CH as classification_head
    
    Caller->>IC: forward(inputs)
    IC->>IE: encode_image(inputs)
    IE-->>IC: features
    IC->>CH: forward(features)
    CH-->>IC: logits
    IC-->>Caller: logits
```

**Diagram: ImageClassifier Forward Pass Sequence**

The forward method [src/modeling.py:95-98]() implements a straightforward two-stage computation:

1. **Feature Extraction**: `features = self.image_encoder(inputs)` - Encodes input images into feature vectors
2. **Classification**: `outputs = self.classification_head(features)` - Projects features to class logits

The `__call__` method [src/modeling.py:100-101]() delegates to `forward`, enabling direct invocation of the classifier instance.

**Sources:** [src/modeling.py:95-101]()

### Utility Methods

#### freeze_head()

```python
def freeze_head(self):
    self.classification_head.weight.requires_grad_(False)
    self.classification_head.bias.requires_grad_(False)
```

This method [src/modeling.py:91-93]() disables gradient computation for the classification head parameters. This is useful during fine-tuning when you want to adapt only the encoder while keeping the head fixed, or vice versa.

**Sources:** [src/modeling.py:91-93]()

#### save() and load()

The `save` method [src/modeling.py:103-105]() serializes the entire classifier (encoder + head) to disk using the utility function `utils.torch_save`.

The `load` class method [src/modeling.py:107-110]() deserializes a saved classifier from disk using `utils.torch_load`.

**Sources:** [src/modeling.py:103-110]()

---

## Architecture: MultiHeadImageClassifier

### Class Definition

The `MultiHeadImageClassifier` extends the single-head architecture to support multiple classification tasks simultaneously, sharing a common feature encoder across all tasks.

```mermaid
graph TB
    Input["Input Images<br/>(batch_size, channels, height, width)"]
    
    subgraph MHIC["MultiHeadImageClassifier (torch.nn.Module)"]
        Encoder["image_encoder<br/>(ImageEncoder)"]
        
        subgraph ModuleList["classification_heads<br/>(torch.nn.ModuleList)"]
            Head0["classification_heads[0]<br/>(ClassificationHead)"]
            Head1["classification_heads[1]<br/>(ClassificationHead)"]
            HeadN["classification_heads[n]<br/>(ClassificationHead)"]
        end
        
        Preprocess["train_preprocess<br/>val_preprocess<br/>(inherited from encoder)"]
    end
    
    Features["Shared Image Features<br/>(batch_size, feature_dim)"]
    
    Output0["Task 0 Logits<br/>(batch_size, num_classes_0)"]
    Output1["Task 1 Logits<br/>(batch_size, num_classes_1)"]
    OutputN["Task N Logits<br/>(batch_size, num_classes_n)"]
    
    Input --> Encoder
    Encoder --> Features
    
    Features -.shared.-> Head0
    Features -.shared.-> Head1
    Features -.shared.-> HeadN
    
    Head0 --> Output0
    Head1 --> Output1
    HeadN --> OutputN
    
    Preprocess -.provided by.-> Encoder
```

**Diagram: MultiHeadImageClassifier Architecture with Shared Encoder**

The key architectural principle is **feature sharing**: all classification heads operate on the same encoded features, eliminating redundant feature extraction when evaluating multiple tasks.

**Sources:** [src/modeling.py:113-142]()

### Constructor

```python
MultiHeadImageClassifier(image_encoder, classification_heads)
```

**Parameters:**
- `image_encoder` (`ImageEncoder`): The shared image encoder component
- `classification_heads` (`list[ClassificationHead]`): List of classification heads, one per task

**Behavior:**
- Stores the encoder [src/modeling.py:116]()
- Wraps the heads list in `torch.nn.ModuleList` for proper parameter registration [src/modeling.py:117]()
- Inherits preprocessing transforms from the encoder [src/modeling.py:118-120]()

**Sources:** [src/modeling.py:114-120]()

### Forward Pass with Head Selection

```mermaid
sequenceDiagram
    participant Caller
    participant MHIC as MultiHeadImageClassifier
    participant IE as image_encoder
    participant ML as classification_heads (ModuleList)
    participant CH as classification_heads[head_idx]
    
    Caller->>MHIC: forward(inputs, head_idx)
    MHIC->>IE: encode_image(inputs)
    IE-->>MHIC: features
    MHIC->>ML: access classification_heads[head_idx]
    ML-->>MHIC: selected head
    MHIC->>CH: forward(features)
    CH-->>MHIC: logits
    MHIC-->>Caller: logits
```

**Diagram: MultiHeadImageClassifier Forward Pass with Head Selection**

The forward method [src/modeling.py:127-130]() requires a `head_idx` parameter to select which classification head to use:

1. **Feature Extraction**: `features = self.image_encoder(inputs)` - Encodes input images (once, regardless of number of heads)
2. **Head Selection**: `self.classification_heads[head_idx]` - Selects the appropriate head for the task
3. **Classification**: `outputs = self.classification_heads[head_idx](features)` - Projects features through the selected head

The `__call__` method [src/modeling.py:132-133]() delegates to `forward` with the same signature: `(inputs, head_idx)`.

**Sources:** [src/modeling.py:127-133]()

### Utility Methods

#### freeze_head()

```python
def freeze_head(self):
    for idx in range(len(self.classification_heads)):
        self.classification_heads[idx].weight.requires_grad_(False)
        self.classification_heads[idx].bias.requires_grad_(False)
```

This method [src/modeling.py:122-125]() freezes **all** classification heads by iterating through the `ModuleList` and disabling gradients for each head's parameters. This is useful when fine-tuning only the shared encoder.

**Sources:** [src/modeling.py:122-125]()

#### save() and load()

The `save` and `load` methods [src/modeling.py:135-142]() work identically to `ImageClassifier`, serializing/deserializing the entire multi-head model including the encoder and all heads.

**Sources:** [src/modeling.py:135-142]()

---

## Component Integration

### How Classifiers Are Constructed

```mermaid
graph LR
    subgraph Construction["Classifier Construction Flow"]
        Args["args<br/>(configuration)"]
        
        subgraph EncoderBuild["Encoder Creation"]
            IEArgs["ImageEncoder(args)"]
            IEObj["ImageEncoder<br/>instance"]
        end
        
        subgraph HeadBuild["Head Creation"]
            GCH["get_classification_head()<br/>src/heads.py"]
            BCH["build_classification_head()<br/>src/heads.py"]
            CHObj["ClassificationHead<br/>instance"]
        end
        
        subgraph ClassifierBuild["Classifier Assembly"]
            IC["ImageClassifier<br/>(encoder, head)"]
            MHIC["MultiHeadImageClassifier<br/>(encoder, [heads])"]
        end
    end
    
    Args --> IEArgs
    IEArgs --> IEObj
    
    Args --> GCH
    GCH --> BCH
    BCH --> CHObj
    
    IEObj --> IC
    CHObj --> IC
    
    IEObj --> MHIC
    CHObj --> MHIC
```

**Diagram: Classifier Construction from Components**

The typical construction pattern involves:

1. **Create Encoder**: Instantiate `ImageEncoder` with configuration arguments, which loads a pretrained OpenCLIP model [src/modeling.py:8-31]()
2. **Build or Load Head**: Use `get_classification_head()` [src/heads.py:54-65]() to either load a cached head or build a new one using `build_classification_head()` [src/heads.py:13-51]()
3. **Assemble Classifier**: Combine the components into either `ImageClassifier` or `MultiHeadImageClassifier`

**Sources:** [src/modeling.py:82-142](), [src/heads.py:13-65]()

---

## Key Differences and Usage

### Single-Head vs Multi-Head Comparison

| Aspect | ImageClassifier | MultiHeadImageClassifier |
|--------|----------------|-------------------------|
| **Signature** | `forward(inputs)` | `forward(inputs, head_idx)` |
| **Heads** | Single `ClassificationHead` | `torch.nn.ModuleList` of heads |
| **Use Case** | One task at a time | Multiple tasks efficiently |
| **Memory** | Lower (1 head) | Higher (N heads) |
| **Compute** | Full forward for 1 task | Full forward for 1 task (amortized for N tasks) |
| **Freezing** | Freezes single head | Freezes all heads |

**Sources:** [src/modeling.py:82-142]()

### When to Use Each Class

**Use `ImageClassifier` when:**
- Working with a single classification task
- Creating task vectors (which operate on single-task fine-tuned models)
- Performing standard fine-tuning or evaluation on one dataset
- Memory efficiency is critical

**Use `MultiHeadImageClassifier` when:**
- Evaluating the same encoder on multiple datasets/tasks
- Feature extraction cost is high and should be amortized
- Building multi-task learning systems with shared representations
- Need to switch between tasks at inference time

**Sources:** [src/modeling.py:82-142]()

---

## Preprocessing Transforms

Both classifier classes inherit preprocessing transforms from the `ImageEncoder` component:

- `train_preprocess`: Data augmentation and normalization for training [src/modeling.py:88-89, 119-120]()
- `val_preprocess`: Normalization only for validation/inference

These transforms are set if the `image_encoder` is not `None`, and they originate from the OpenCLIP model's default transforms for the specific architecture being used.

**Usage Pattern:**
```python
classifier = ImageClassifier(encoder, head)
train_dataset = MyDataset(transform=classifier.train_preprocess)
val_dataset = MyDataset(transform=classifier.val_preprocess)
```

**Sources:** [src/modeling.py:87-89, 118-120]()

---

## Serialization

### Save Format

Both classifiers use `utils.torch_save()` to serialize the entire model state, including:
- All encoder parameters
- All head parameters (weights and biases)
- Model architecture/structure

This enables complete model persistence without needing to reconstruct the architecture manually.

**Sources:** [src/modeling.py:103-105, 135-137]()

### Load Pattern

The `load()` class method deserializes models using `utils.torch_load()`. This is a convenience method that handles the PyTorch loading mechanics.

```python
# Loading a saved classifier
classifier = ImageClassifier.load('path/to/checkpoint.pt')

# For multi-head
multi_classifier = MultiHeadImageClassifier.load('path/to/multi_checkpoint.pt')
```

**Sources:** [src/modeling.py:107-110, 139-142]()

---

## Integration with Task Vectors

The `ImageClassifier` is the primary model type used in task vector workflows:

1. **Initial State**: A zero-shot `ImageClassifier` is created with pretrained encoder and zero-shot head
2. **Fine-tuning**: The classifier is fine-tuned on a task, modifying encoder parameters
3. **Checkpoint Saving**: Both zero-shot and fine-tuned classifiers are saved
4. **Task Vector Creation**: The difference between fine-tuned and zero-shot encoder weights forms a task vector (see [TaskVector Class Implementation](#3.2))
5. **Task Arithmetic**: Task vectors can be added, negated, or combined (see [Arithmetic Operations](#3.3))
6. **Application**: Modified task vectors are applied back to the pretrained encoder, creating new `ImageClassifier` instances with edited behavior

While `MultiHeadImageClassifier` is not typically used in the core task vector workflow, it can be useful for efficiently evaluating task vector combinations across multiple target tasks.

**Sources:** [src/modeling.py:82-110]()

---

## Summary

The `ImageClassifier` and `MultiHeadImageClassifier` classes provide complete image classification models by combining encoders with classification heads:

- **`ImageClassifier`**: Single-task model with one encoder and one head, used throughout the task vector pipeline
- **`MultiHeadImageClassifier`**: Multi-task model with one shared encoder and multiple heads, optimized for multi-task evaluation

Both classes support freezing heads during training, serialization/deserialization, and inherit preprocessing transforms from their encoders. The key architectural decision between them depends on whether single-task or multi-task scenarios are being addressed.

**Sources:** [src/modeling.py:82-142]()

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/datasets/registry.py](src/datasets/registry.py)

</details>



This document provides an overview of the dataset management subsystem in the task_vectors repository. The dataset management system provides a standardized interface for loading, preprocessing, and accessing multiple computer vision datasets used for task vector creation and evaluation.

**Scope**: This page covers the high-level architecture and interaction patterns of the dataset subsystem. For detailed information on specific components, see:
- [Dataset Registry](#5.1) - The central registration and instantiation system
- [Common Dataset Utilities](#5.2) - Shared utilities including feature caching and custom dataset classes
- [Supported Datasets](#5.3) - Complete list of available datasets with their characteristics
- [Text Templates for Zero-Shot Classification](#5.4) - Dataset-specific text prompts for building classification heads

**Sources:** [src/datasets/registry.py:1-101](), [src/datasets/common.py:1-139]()

## System Overview

The dataset management subsystem implements a **registry pattern** that decouples dataset selection from dataset implementation. This enables the training and evaluation pipelines to work with any dataset through a uniform interface without requiring code changes when adding new datasets.

The system serves three primary functions:

1. **Dataset Registration and Discovery**: A central registry maps dataset names to implementation classes
2. **Standardized Data Access**: All datasets expose consistent interfaces (`train_loader`, `test_loader`, `classnames`)
3. **Performance Optimization**: Feature caching and pre-extraction mechanisms accelerate repeated experiments

**Sources:** [src/datasets/registry.py:22-24](), [src/datasets/registry.py:83-100]()

## Architecture and Components

The following diagram illustrates the core components of the dataset management system and how they relate to each other:

```mermaid
graph TB
    subgraph "Registry Layer"
        registry["registry dict<br/>(dataset_name → class)"]
        get_dataset["get_dataset()<br/>function"]
        GenericDataset["GenericDataset<br/>base class"]
    end
    
    subgraph "Dataset Implementations"
        CIFAR10["CIFAR10 class"]
        CIFAR100["CIFAR100 class"]
        MNIST["MNIST class"]
        ImageNet["ImageNet class"]
        Cars["Cars class"]
        DTD["DTD class"]
        EuroSAT["EuroSAT class"]
        GTSRB["GTSRB class"]
        RESISC45["RESISC45 class"]
        STL10["STL10 class"]
        SVHN["SVHN class"]
        SUN397["SUN397 class"]
    end
    
    subgraph "Common Utilities"
        ImageFolderWithPaths["ImageFolderWithPaths<br/>extends ImageFolder"]
        FeatureDataset["FeatureDataset<br/>cached features"]
        SubsetSampler["SubsetSampler<br/>index sampling"]
        get_features["get_features()<br/>feature extraction + caching"]
        get_dataloader["get_dataloader()<br/>loader factory"]
    end
    
    subgraph "Standard Interface"
        train_loader["train_loader<br/>DataLoader"]
        test_loader["test_loader<br/>DataLoader"]
        classnames["classnames<br/>list[str]"]
    end
    
    registry --> get_dataset
    get_dataset --> GenericDataset
    
    GenericDataset --> CIFAR10
    GenericDataset --> CIFAR100
    GenericDataset --> MNIST
    GenericDataset --> ImageNet
    GenericDataset --> Cars
    GenericDataset --> DTD
    GenericDataset --> EuroSAT
    GenericDataset --> GTSRB
    GenericDataset --> RESISC45
    GenericDataset --> STL10
    GenericDataset --> SVHN
    GenericDataset --> SUN397
    
    CIFAR10 --> train_loader
    CIFAR10 --> test_loader
    CIFAR10 --> classnames
    
    ImageFolderWithPaths -.used by.-> Cars
    ImageFolderWithPaths -.used by.-> DTD
    ImageFolderWithPaths -.used by.-> SUN397
    
    get_features --> FeatureDataset
    FeatureDataset --> get_dataloader
    get_dataloader --> train_loader
    get_dataloader --> test_loader
```

**Sources:** [src/datasets/registry.py:9-24](), [src/datasets/registry.py:27-34](), [src/datasets/common.py:16-24](), [src/datasets/common.py:26-48](), [src/datasets/common.py:120-131]()

## Dataset Registry Pattern

The registry pattern implementation consists of three key components:

### Registry Dictionary

The `registry` dictionary maps string names to dataset classes using Python's introspection capabilities:

```python
registry = {
    name: obj for name, obj in inspect.getmembers(sys.modules[__name__], inspect.isclass)
}
```

This automatically registers all classes imported into the registry module, eliminating manual registration code.

**Sources:** [src/datasets/registry.py:22-24]()

### GenericDataset Base Class

All dataset implementations inherit from or conform to the `GenericDataset` interface, which defines the contract:

| Attribute | Type | Description |
|-----------|------|-------------|
| `train_dataset` | `torch.utils.data.Dataset` | Raw training dataset |
| `train_loader` | `torch.utils.data.DataLoader` | Training data loader with batching |
| `test_dataset` | `torch.utils.data.Dataset` | Raw test/validation dataset |
| `test_loader` | `torch.utils.data.DataLoader` | Test data loader with batching |
| `classnames` | `list[str]` | Human-readable class names for zero-shot classification |

**Sources:** [src/datasets/registry.py:27-34]()

### get_dataset() Factory Function

The `get_dataset()` function serves as the primary entry point for dataset instantiation:

```python
get_dataset(dataset_name, preprocess, location, batch_size=128, 
            num_workers=16, val_fraction=0.1, max_val_samples=5000)
```

This function:
1. Resolves dataset names (including `Val` suffix for validation splits)
2. Retrieves the corresponding class from the registry
3. Instantiates the dataset with provided parameters
4. Optionally creates train/val splits for datasets with `Val` suffix

**Sources:** [src/datasets/registry.py:83-100]()

## Common Utilities

The `src/datasets/common.py` module provides shared functionality used across multiple dataset implementations. The following diagram maps the utility functions to their specific roles:

```mermaid
graph LR
    subgraph "Data Loading"
        ImageFolder["torchvision.datasets.ImageFolder"]
        ImageFolderWithPaths["ImageFolderWithPaths<br/>__getitem__ returns dict"]
        SubsetSampler["SubsetSampler<br/>samples by index"]
    end
    
    subgraph "Feature Extraction"
        get_features_helper["get_features_helper()<br/>extract features from loader"]
        get_features["get_features()<br/>with caching logic"]
        cache_dir["cache_dir/{dataset}/{split}/<br/>*.pt files"]
    end
    
    subgraph "Feature Dataset"
        FeatureDataset["FeatureDataset<br/>pre-computed features"]
        get_dataloader["get_dataloader()<br/>returns FeatureDataset loader<br/>or original loader"]
    end
    
    subgraph "Batch Processing"
        maybe_dictionarize["maybe_dictionarize()<br/>normalizes batch format"]
    end
    
    ImageFolder --> ImageFolderWithPaths
    
    ImageFolderWithPaths -.provides.-> get_features_helper
    get_features_helper --> get_features
    get_features -.reads/writes.-> cache_dir
    get_features --> FeatureDataset
    
    FeatureDataset --> get_dataloader
    SubsetSampler -.used with.-> get_dataloader
    
    get_features_helper --> maybe_dictionarize
```

**Sources:** [src/datasets/common.py:16-48](), [src/datasets/common.py:64-117](), [src/datasets/common.py:120-139]()

### Key Utility Classes and Functions

**ImageFolderWithPaths** [src/datasets/common.py:26-48]()  
Extends `torchvision.datasets.ImageFolder` to return dictionaries instead of tuples:
- Returns `{'images': tensor, 'labels': int, 'image_paths': str}`
- Supports label noise injection via `flip_label_prob` parameter
- Used by datasets stored in directory hierarchies (Cars, DTD, SUN397)

**SubsetSampler** [src/datasets/common.py:16-24]()  
Custom sampler that yields specific indices, used for creating train/validation splits without copying data.

**maybe_dictionarize()** [src/datasets/common.py:50-61]()  
Normalizes batch format by converting tuples to dictionaries with standard keys (`images`, `labels`, `metadata`).

**get_features()** [src/datasets/common.py:94-117]()  
Core feature extraction function with intelligent caching:
- Checks for cached features at `{cache_dir}/{dataset_name}/{split}/`
- If cache miss, extracts features using `get_features_helper()`
- Saves extracted features as `.pt` files for future use
- Returns dictionary with keys: `features`, `labels`, and other dataset-specific metadata

**FeatureDataset** [src/datasets/common.py:120-131]()  
PyTorch Dataset wrapper for pre-computed features, eliminating repeated feature extraction during fine-tuning experiments.

**get_dataloader()** [src/datasets/common.py:133-139]()  
Factory function that returns either:
- A `FeatureDataset` loader if an `image_encoder` is provided (for cached features)
- The original dataset's loader if no encoder is provided (for end-to-end training)

**Sources:** [src/datasets/common.py:1-139]()

## Feature Caching System

The feature caching system significantly accelerates experimentation by eliminating redundant forward passes through frozen image encoders. The following sequence diagram shows the caching logic:

```mermaid
sequenceDiagram
    participant Caller
    participant get_features
    participant FileSystem as "cache_dir/<br/>dataset/split/"
    participant get_features_helper
    participant ImageEncoder
    
    Caller->>get_features: get_features(is_train, encoder, dataset, device)
    
    alt cache_dir exists
        get_features->>FileSystem: glob(cache_dir/*)
        
        alt cached files found
            FileSystem-->>get_features: [features.pt, labels.pt, ...]
            loop for each cached file
                get_features->>FileSystem: torch.load(file)
                FileSystem-->>get_features: tensor data
            end
            get_features-->>Caller: cached data dict
        else no cached files
            get_features->>get_features_helper: extract features
            get_features_helper->>ImageEncoder: forward pass on batches
            ImageEncoder-->>get_features_helper: feature tensors
            get_features_helper-->>get_features: all_data dict
            
            loop for each data key
                get_features->>FileSystem: torch.save(data[key], cache_dir/key.pt)
            end
            
            get_features-->>Caller: fresh data dict
        end
    else no cache_dir
        get_features->>get_features_helper: extract features (no caching)
        get_features_helper->>ImageEncoder: forward pass on batches
        ImageEncoder-->>get_features_helper: feature tensors
        get_features_helper-->>get_features: all_data dict
        get_features-->>Caller: fresh data dict
    end
```

**Cache Directory Structure:**
```
{cache_dir}/
├── CIFAR10/
│   ├── train/
│   │   ├── features.pt
│   │   └── labels.pt
│   └── val/
│       ├── features.pt
│       └── labels.pt
├── ImageNet/
│   └── train/
│       ├── features.pt
│       ├── labels.pt
│       └── image_paths.pt
└── ...
```

**Sources:** [src/datasets/common.py:94-117](), [src/datasets/common.py:64-91]()

## Integration with Training and Evaluation Pipelines

The dataset management system integrates with the broader task vector workflow through well-defined interfaces:

```mermaid
flowchart TD
    subgraph "Pipeline Entry Points"
        finetune["finetune()<br/>src/finetune.py"]
        evaluate["evaluate()<br/>src/eval.py"]
    end
    
    subgraph "Dataset Resolution"
        args["args.train_dataset<br/>args.eval_datasets"]
        get_dataset_call["get_dataset(dataset_name, ...)"]
    end
    
    subgraph "Dataset System"
        registry_lookup["registry[dataset_name]"]
        dataset_instance["Dataset instance<br/>with loaders"]
    end
    
    subgraph "Usage Patterns"
        direct_loader["Use dataset.train_loader<br/>dataset.test_loader directly"]
        feature_loader["Use get_dataloader()<br/>with encoder for caching"]
    end
    
    subgraph "Model Training/Eval"
        training_loop["Training loop<br/>iterates over batches"]
        eval_loop["Evaluation loop<br/>iterates over batches"]
    end
    
    finetune --> args
    evaluate --> args
    
    args --> get_dataset_call
    get_dataset_call --> registry_lookup
    registry_lookup --> dataset_instance
    
    dataset_instance --> direct_loader
    dataset_instance --> feature_loader
    
    direct_loader --> training_loop
    feature_loader --> training_loop
    
    dataset_instance --> eval_loop
```

**Sources:** [src/datasets/registry.py:83-100](), [src/datasets/common.py:133-139]()

### Usage in Fine-tuning

During fine-tuning, the pipeline:
1. Calls `get_dataset(args.train_dataset, ...)` to obtain the training dataset
2. Optionally uses `get_dataloader()` with an `image_encoder` for feature caching
3. Iterates over `train_loader` for gradient updates
4. Evaluates on `test_loader` periodically

### Usage in Evaluation

During evaluation, the pipeline:
1. Iterates over `args.eval_datasets` (can be multiple datasets)
2. For each dataset, calls `get_dataset(dataset_name, ...)`
3. Runs inference on `test_loader`
4. Collects accuracy metrics

This separation allows task vectors to be evaluated on datasets different from those used for fine-tuning, enabling cross-task generalization analysis.

**Sources:** [src/datasets/registry.py:83-100](), [src/datasets/common.py:133-139]()

## Validation Split Creation

The system supports automatic train/validation splitting for datasets that don't provide separate validation sets. This is accomplished through the `Val` suffix convention:

```python
# Requesting 'MNISTVal' automatically creates train/val split from MNIST
dataset = get_dataset('MNISTVal', preprocess, location, 
                      val_fraction=0.1, max_val_samples=5000)
```

The `split_train_into_train_val()` function [src/datasets/registry.py:36-80]():
1. Computes validation size as `min(train_size * val_fraction, max_val_samples)`
2. Uses `torch.utils.data.random_split()` with a seeded generator for reproducibility
3. Creates a new dataset class dynamically with split train/val loaders
4. Preserves the original `classnames` attribute

**Split Logic:**
- `val_size = min(int(total_size * val_fraction), max_val_samples)`
- Default: 10% of training data, capped at 5000 samples
- Deterministic splitting using `seed=0` for reproducibility

**Sources:** [src/datasets/registry.py:36-80](), [src/datasets/registry.py:83-93]()

## Dataset Attributes and Batch Format

All datasets in the system expose a consistent interface, but batch formats may vary depending on the underlying implementation:

### Standard Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `train_dataset` | `Dataset` | Underlying PyTorch dataset for training data |
| `train_loader` | `DataLoader` | Batched training data with shuffling |
| `test_dataset` | `Dataset` | Underlying PyTorch dataset for test data |
| `test_loader` | `DataLoader` | Batched test data without shuffling |
| `classnames` | `list[str]` | Human-readable class labels for zero-shot classification |

### Batch Formats

After normalization by `maybe_dictionarize()` [src/datasets/common.py:50-61](), all batches are dictionaries with standard keys:

| Key | Type | Always Present | Description |
|-----|------|----------------|-------------|
| `images` | `Tensor[B, C, H, W]` | Yes | Batch of preprocessed images |
| `labels` | `Tensor[B]` or `LongTensor[B]` | Yes | Integer class labels |
| `metadata` | varies | No | Optional metadata (e.g., domain labels) |
| `image_paths` | `list[str]` | No | File paths (from `ImageFolderWithPaths`) |

When using `FeatureDataset` [src/datasets/common.py:120-131](), batches contain pre-computed features:

| Key | Type | Description |
|-----|------|-------------|
| `features` | `Tensor[B, D]` | Pre-computed feature vectors from image encoder |
| `labels` | `Tensor[B]` | Integer class labels |
| Other keys | varies | Dataset-specific metadata preserved from original |

**Sources:** [src/datasets/registry.py:27-34](), [src/datasets/common.py:50-61](), [src/datasets/common.py:120-131]()

## Summary

The dataset management system provides a flexible, performant infrastructure for working with multiple computer vision datasets. Key design principles include:

1. **Uniformity**: All datasets expose consistent interfaces (`train_loader`, `test_loader`, `classnames`)
2. **Extensibility**: The registry pattern enables easy addition of new datasets without modifying core code
3. **Performance**: Feature caching eliminates redundant computation in fine-tuning experiments
4. **Flexibility**: Support for validation splits, custom samplers, and multiple batch formats

For implementation details on specific components, refer to the sub-pages:
- [Dataset Registry](#5.1) - Registry implementation and dataset instantiation
- [Common Dataset Utilities](#5.2) - Shared utilities and helper functions
- [Supported Datasets](#5.3) - Individual dataset implementations and characteristics
- [Text Templates for Zero-Shot Classification](#5.4) - Template definitions for classification heads

**Sources:** [src/datasets/registry.py:1-101](), [src/datasets/common.py:1-139]()

---

# Page: Dataset Registry

# Dataset Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/datasets/registry.py](src/datasets/registry.py)

</details>



## Purpose and Scope

The Dataset Registry provides a centralized system for managing, discovering, and instantiating datasets throughout the task_vectors codebase. It implements a registry pattern that maps dataset names (strings) to dataset classes, enabling dynamic dataset selection via command-line arguments or configuration. The registry supports 12+ dataset implementations and provides utilities for creating validation splits from training data.

For documentation on the common utilities used by datasets (e.g., `ImageFolderWithPaths`, `FeatureDataset`), see [Common Dataset Utilities](#5.2). For details on individual dataset implementations, see [Supported Datasets](#5.3). For information on text templates used with datasets for zero-shot classification, see [Text Templates for Zero-Shot Classification](#5.4).

**Sources:** [src/datasets/registry.py:1-101]()

---

## Registry Pattern Architecture

The registry system uses Python's introspection capabilities to automatically register all dataset classes defined in the module. The pattern provides decoupled access to dataset implementations without requiring explicit imports at the call site.

```mermaid
graph TB
    subgraph "Registry Module (src/datasets/registry.py)"
        REG["registry dict<br/>(line 22-24)"]
        INSPECT["inspect.getmembers()<br/>Auto-registration"]
        GET_DS["get_dataset()<br/>(line 83-100)"]
    end
    
    subgraph "Dataset Imports (line 9-20)"
        CARS["Cars"]
        CIFAR10["CIFAR10"]
        CIFAR100["CIFAR100"]
        DTD["DTD"]
        EUROSAT["EuroSAT/EuroSATVal"]
        GTSRB["GTSRB"]
        IMAGENET["ImageNet"]
        MNIST["MNIST"]
        RESISC45["RESISC45"]
        STL10["STL10"]
        SVHN["SVHN"]
        SUN397["SUN397"]
    end
    
    subgraph "Base Class"
        GENERIC["GenericDataset<br/>(line 27-34)"]
    end
    
    subgraph "Consumers"
        FINETUNE["src/finetune.py"]
        EVAL["src/eval.py"]
        CLI["Command-line args"]
    end
    
    CARS --> INSPECT
    CIFAR10 --> INSPECT
    CIFAR100 --> INSPECT
    DTD --> INSPECT
    EUROSAT --> INSPECT
    GTSRB --> INSPECT
    IMAGENET --> INSPECT
    MNIST --> INSPECT
    RESISC45 --> INSPECT
    STL10 --> INSPECT
    SVHN --> INSPECT
    SUN397 --> INSPECT
    
    INSPECT --> REG
    GENERIC --> INSPECT
    
    CLI --> GET_DS
    FINETUNE --> GET_DS
    EVAL --> GET_DS
    
    GET_DS --> REG
    REG --> CARS
    REG --> CIFAR10
    REG --> IMAGENET
```

**Diagram: Registry Pattern Architecture**

The registry is populated automatically using `inspect.getmembers()` to find all classes in the module. When `get_dataset()` is called with a dataset name, it performs a dictionary lookup and instantiates the corresponding class.

**Sources:** [src/datasets/registry.py:22-24](), [src/datasets/registry.py:83-100]()

---

## The Registry Dictionary

The `registry` dictionary is the core data structure that maps string names to dataset classes. It is built dynamically using Python introspection:

```python
# src/datasets/registry.py:22-24
registry = {
    name: obj for name, obj in inspect.getmembers(sys.modules[__name__], inspect.isclass)
}
```

This dictionary comprehension inspects the current module (`sys.modules[__name__]`) and creates entries for all classes defined or imported into the module namespace.

| Feature | Description |
|---------|-------------|
| **Auto-registration** | Classes are registered automatically upon import; no manual registration required |
| **String-based lookup** | Dataset classes can be accessed by their class name as a string (e.g., `"CIFAR10"` → `CIFAR10` class) |
| **Dynamic discovery** | All classes in the module are included, making it easy to add new datasets |
| **Name collision handling** | Class names must be unique within the module to avoid collisions |

The registry includes both concrete dataset classes (e.g., `CIFAR10`, `ImageNet`) and the base `GenericDataset` class. It also includes special variants like `EuroSATVal` that are imported explicitly at [src/datasets/registry.py:13]().

**Sources:** [src/datasets/registry.py:1-24]()

---

## GenericDataset Interface

The `GenericDataset` class defines the standard interface that all dataset implementations follow. It serves as both a base class and a template for the expected attributes:

```python
# src/datasets/registry.py:27-34
class GenericDataset(object):
    def __init__(self):
        self.train_dataset = None
        self.train_loader = None
        self.test_dataset = None
        self.test_loader = None
        self.classnames = None
```

### Required Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `train_dataset` | `torch.utils.data.Dataset` | PyTorch dataset object for training data |
| `train_loader` | `torch.utils.data.DataLoader` | DataLoader configured for training (shuffled) |
| `test_dataset` | `torch.utils.data.Dataset` | PyTorch dataset object for test/validation data |
| `test_loader` | `torch.utils.data.DataLoader` | DataLoader configured for evaluation |
| `classnames` | `list[str]` | Human-readable class names for the dataset |

Dataset implementations (e.g., `CIFAR10`, `ImageNet`) are expected to populate these attributes during initialization. The loaders are typically pre-configured with appropriate batch sizes, shuffling, and worker processes.

The `classnames` attribute is particularly important for zero-shot classification, as it provides the text labels that are embedded to create classification heads (see [Text Templates for Zero-Shot Classification](#5.4)).

**Sources:** [src/datasets/registry.py:27-34]()

---

## The get_dataset() Function

The `get_dataset()` function is the primary interface for instantiating datasets. It handles dataset lookup, instantiation, and special processing for validation splits.

```mermaid
flowchart TD
    START["get_dataset(dataset_name, preprocess, location, ...)"]
    CHECK_VAL{"Does dataset_name<br/>end with 'Val'?"}
    CHECK_REG{"Is dataset_name<br/>in registry?"}
    GET_BASE["Get base dataset<br/>(remove 'Val' suffix)"]
    SPLIT["split_train_into_train_val()"]
    LOOKUP["registry[dataset_name]"]
    INSTANTIATE["dataset_class(preprocess, location, ...)"]
    RETURN["Return dataset object"]
    ERROR["Raise AssertionError"]
    
    START --> CHECK_VAL
    CHECK_VAL -->|Yes| CHECK_REG
    CHECK_VAL -->|No| LOOKUP
    CHECK_REG -->|Yes| LOOKUP
    CHECK_REG -->|No| GET_BASE
    GET_BASE --> SPLIT
    SPLIT --> RETURN
    LOOKUP --> INSTANTIATE
    INSTANTIATE --> RETURN
    LOOKUP -->|Not found| ERROR
```

**Diagram: get_dataset() Control Flow**

### Function Signature

```python
# src/datasets/registry.py:83
def get_dataset(dataset_name, preprocess, location, 
                batch_size=128, num_workers=16, 
                val_fraction=0.1, max_val_samples=5000)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_name` | `str` | Required | Name of the dataset (e.g., `"CIFAR10"`, `"ImageNetVal"`) |
| `preprocess` | Callable | Required | Preprocessing/transform function for images |
| `location` | `str` | Required | Base directory path where dataset files are stored |
| `batch_size` | `int` | `128` | Batch size for DataLoader |
| `num_workers` | `int` | `16` | Number of worker processes for data loading |
| `val_fraction` | `float` | `0.1` | Fraction of training data to use for validation (for "Val" variants) |
| `max_val_samples` | `int` | `5000` | Maximum number of samples in validation split |

### Logic Flow

1. **Check for "Val" suffix** at [src/datasets/registry.py:84](): If `dataset_name` ends with `"Val"`, special handling is triggered
2. **Registry lookup for explicit Val classes** at [src/datasets/registry.py:86-87](): Check if a class like `EuroSATVal` exists in the registry
3. **Dynamic split creation** at [src/datasets/registry.py:89-92](): If not explicitly registered, create validation split from base dataset by:
   - Removing the `"Val"` suffix to get the base dataset name
   - Recursively calling `get_dataset()` to get the base dataset
   - Calling `split_train_into_train_val()` to create train/val split
4. **Standard instantiation** at [src/datasets/registry.py:95-99](): For non-"Val" datasets, perform registry lookup and instantiate with provided parameters
5. **Error handling** at [src/datasets/registry.py:95](): Raise `AssertionError` if dataset name is not found in registry

**Sources:** [src/datasets/registry.py:83-100]()

---

## Validation Split Handling

The registry system provides automatic creation of validation splits from training data using the `split_train_into_train_val()` function. This enables evaluation on held-out data without requiring separate validation dataset implementations.

### The split_train_into_train_val() Function

```python
# src/datasets/registry.py:36
def split_train_into_train_val(dataset, new_dataset_class_name, 
                                batch_size, num_workers, 
                                val_fraction, max_val_samples=None, seed=0)
```

### Split Process

```mermaid
graph TD
    INPUT["Input: dataset with train_dataset"]
    CALC_SIZE["Calculate val_size<br/>= int(total_size * val_fraction)<br/>(line 39)"]
    APPLY_MAX["Apply max_val_samples cap<br/>(line 40-41)"]
    CALC_TRAIN["train_size = total_size - val_size"]
    RANDOM_SPLIT["torch.utils.data.random_split()<br/>with fixed seed (line 49-53)"]
    CREATE_CLASS["Create new GenericDataset subclass<br/>with custom name (line 60-61)"]
    TRAIN_LOADER["Create train_loader<br/>shuffle=True (line 64-69)"]
    TEST_LOADER["Create test_loader<br/>shuffle=False (line 72-76)"]
    COPY_NAMES["Copy classnames (line 78)"]
    OUTPUT["Return new dataset object"]
    
    INPUT --> CALC_SIZE
    CALC_SIZE --> APPLY_MAX
    APPLY_MAX --> CALC_TRAIN
    CALC_TRAIN --> RANDOM_SPLIT
    RANDOM_SPLIT --> CREATE_CLASS
    CREATE_CLASS --> TRAIN_LOADER
    TRAIN_LOADER --> TEST_LOADER
    TEST_LOADER --> COPY_NAMES
    COPY_NAMES --> OUTPUT
```

**Diagram: Validation Split Creation Process**

### Key Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Deterministic splitting** | Uses `torch.Generator().manual_seed(seed)` at [src/datasets/registry.py:52]() | Ensures reproducible splits across runs with same seed |
| **Configurable fraction** | `val_fraction` parameter (default 0.1) | Controls proportion of data allocated to validation |
| **Maximum sample cap** | `max_val_samples` parameter | Prevents excessively large validation sets for huge datasets |
| **Dynamic class creation** | `type(new_dataset_class_name, (GenericDataset,), {})` at [src/datasets/registry.py:60]() | Creates a new class with the requested name (e.g., `"MNISTVal"`) |
| **Shuffle control** | Train loader shuffles, test loader does not | Appropriate behavior for training vs. evaluation |
| **Metadata preservation** | Copies `classnames` at [src/datasets/registry.py:78]() | Maintains dataset metadata in split versions |

### Validation Convention

Validation splits are created by appending `"Val"` to the base dataset name:

- `"MNIST"` → `"MNISTVal"`: Creates a 10% validation split from MNIST training data
- `"CIFAR10"` → `"CIFAR10Val"`: Creates validation split from CIFAR-10 training data
- `"ImageNet"` → `"ImageNetVal"`: Creates validation split from ImageNet training data

The split respects the `val_fraction` (default 0.1 = 10%) and `max_val_samples` (default 5000) parameters passed to `get_dataset()`.

### Determinism Verification

The code includes a determinism check for MNIST at [src/datasets/registry.py:54-55]():

```python
if new_dataset_class_name == 'MNISTVal':
    assert trainset.indices[0] == 36044
```

This assertion verifies that the random split produces the expected first training index when using the default seed, ensuring reproducibility.

**Sources:** [src/datasets/registry.py:36-80]()

---

## Complete Dataset Instantiation Flow

The following diagram shows the complete flow from command-line argument to dataset object, including interactions with other system components:

```mermaid
sequenceDiagram
    participant CLI as "CLI/Config<br/>(args.py)"
    participant FT as "finetune.py or eval.py"
    participant REG as "get_dataset()<br/>(registry.py:83)"
    participant DICT as "registry dict<br/>(registry.py:22)"
    participant SPLIT as "split_train_into_train_val()<br/>(registry.py:36)"
    participant CLS as "Dataset Class<br/>(e.g., CIFAR10)"
    participant DS as "Dataset Object"
    
    CLI->>FT: "dataset_name='CIFAR10Val'<br/>location='/data'<br/>preprocess=fn"
    FT->>REG: "get_dataset('CIFAR10Val', preprocess, '/data')"
    
    REG->>REG: "Check: ends with 'Val'? Yes"
    REG->>DICT: "Look up 'CIFAR10Val'"
    DICT-->>REG: "Not found"
    
    REG->>REG: "Extract base: 'CIFAR10'"
    REG->>REG: "Recursive call: get_dataset('CIFAR10', ...)"
    
    REG->>DICT: "Look up 'CIFAR10'"
    DICT-->>REG: "Return CIFAR10 class"
    REG->>CLS: "CIFAR10(preprocess, '/data', ...)"
    CLS-->>REG: "Base dataset object"
    
    REG->>SPLIT: "split_train_into_train_val(dataset, 'CIFAR10Val', ...)"
    SPLIT->>SPLIT: "Calculate sizes with val_fraction=0.1"
    SPLIT->>SPLIT: "torch.utils.data.random_split()"
    SPLIT->>SPLIT: "Create new GenericDataset subclass"
    SPLIT->>SPLIT: "Create train_loader and test_loader"
    SPLIT-->>REG: "Val dataset object"
    
    REG-->>FT: "Return dataset"
    FT->>DS: "Access train_loader, test_loader, classnames"
```

**Diagram: Complete Dataset Instantiation Sequence**

This flow demonstrates:

1. **Argument propagation**: Configuration flows from CLI through training/evaluation scripts to the registry
2. **Registry lookup**: String-based dataset name is resolved to class via dictionary
3. **Recursive handling**: Validation splits trigger recursive calls to get base datasets
4. **Class instantiation**: Dataset classes are initialized with provided parameters
5. **Split creation**: Validation datasets are created dynamically when needed
6. **Interface compliance**: All returned objects follow the `GenericDataset` interface

**Sources:** [src/datasets/registry.py:83-100](), [src/datasets/registry.py:36-80]()

---

## Registered Datasets

The following table lists all datasets that are automatically registered by the module imports at [src/datasets/registry.py:9-20]():

| Dataset Name | Module | Typical Use Case |
|--------------|--------|------------------|
| `Cars` | `src.datasets.cars` | Stanford Cars (fine-grained vehicle classification) |
| `CIFAR10` | `src.datasets.cifar10` | CIFAR-10 (10-class natural images) |
| `CIFAR100` | `src.datasets.cifar100` | CIFAR-100 (100-class natural images) |
| `DTD` | `src.datasets.dtd` | Describable Textures Dataset |
| `EuroSAT` | `src.datasets.eurosat` | Satellite imagery classification |
| `EuroSATVal` | `src.datasets.eurosat` | EuroSAT with explicit validation split |
| `GTSRB` | `src.datasets.gtsrb` | German Traffic Sign Recognition Benchmark |
| `ImageNet` | `src.datasets.imagenet` | ImageNet-1K (1000-class natural images) |
| `MNIST` | `src.datasets.mnist` | MNIST (handwritten digits) |
| `RESISC45` | `src.datasets.resisc45` | Remote Sensing Image Scene Classification |
| `STL10` | `src.datasets.stl10` | STL-10 (10-class natural images, higher resolution) |
| `SVHN` | `src.datasets.svhn` | Street View House Numbers |
| `SUN397` | `src.datasets.sun397` | SUN397 (scene understanding) |

Additionally, validation splits can be created for any base dataset by appending `"Val"` to the name (e.g., `"CIFAR10Val"`, `"ImageNetVal"`), except for those that already have explicit validation variants like `EuroSATVal`.

For detailed information on each dataset implementation, see [Supported Datasets](#5.3).

**Sources:** [src/datasets/registry.py:9-20](), [src/datasets/registry.py:22-24]()

---

## Usage Examples

### Basic Dataset Instantiation

```python
from src.datasets.registry import get_dataset

# Instantiate CIFAR-10 with preprocessing
dataset = get_dataset(
    dataset_name='CIFAR10',
    preprocess=preprocess_fn,
    location='/path/to/data',
    batch_size=128,
    num_workers=8
)

# Access DataLoaders
train_loader = dataset.train_loader
test_loader = dataset.test_loader

# Get class names for zero-shot classification
classnames = dataset.classnames  # ['airplane', 'automobile', ...]
```

### Creating Validation Splits

```python
# Create 10% validation split from MNIST training data
mnist_val = get_dataset(
    dataset_name='MNISTVal',
    preprocess=preprocess_fn,
    location='/path/to/data',
    val_fraction=0.1,      # 10% for validation
    max_val_samples=5000   # Cap at 5000 samples
)

# Now train_loader has 90% of original training data
# And test_loader has 10% held-out validation data
```

### Checking Available Datasets

```python
from src.datasets.registry import registry

# List all registered datasets
available_datasets = list(registry.keys())
print(available_datasets)
# ['Cars', 'CIFAR10', 'CIFAR100', 'DTD', 'EuroSAT', 'EuroSATVal', ...]
```

**Sources:** [src/datasets/registry.py:83-100]()

---

# Page: Common Dataset Utilities

# Common Dataset Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/datasets/registry.py](src/datasets/registry.py)

</details>



## Purpose and Scope

This document covers the shared utility classes and functions in [src/datasets/common.py]() that provide foundational data handling capabilities across all datasets in the repository. These utilities handle three primary concerns: (1) standardized data structures and sampling, (2) batch format normalization, and (3) feature extraction with caching optimization.

For information about how datasets are registered and instantiated, see [Dataset Registry](#5.1). For details on specific dataset implementations, see [Supported Datasets](#5.3). For advanced feature caching usage, see [Feature Caching and Optimization](#8.1).

---

## Overview of Utilities

The [src/datasets/common.py]() module provides five key components that are used throughout the dataset subsystem:

| Component | Purpose | Primary Use Case |
|-----------|---------|------------------|
| `SubsetSampler` | Custom sampler for iterating over specific indices | Creating validation splits, subset training |
| `ImageFolderWithPaths` | Extended `torchvision.datasets.ImageFolder` | Returning file paths and supporting label noise injection |
| `maybe_dictionarize` | Batch format normalizer | Converting tuple/list batches to standardized dictionary format |
| Feature Caching System | Functions for extracting and caching image features | Optimizing repeated feature extraction from frozen encoders |
| `FeatureDataset` | Wrapper for precomputed features | Training linear classifiers on cached features |

**Sources:** [src/datasets/common.py:1-139]()

---

## Class Hierarchy and Relationships

The following diagram shows how the utility classes relate to PyTorch's base classes and each other:

```mermaid
classDiagram
    class Sampler {
        <<PyTorch>>
        +__iter__()
        +__len__()
    }
    
    class SubsetSampler {
        -indices: list
        +__init__(indices)
        +__iter__()
        +__len__()
    }
    
    class ImageFolder {
        <<TorchVision>>
        +samples: list
        +classes: list
        +__getitem__(index)
    }
    
    class ImageFolderWithPaths {
        -flip_label_prob: float
        +__init__(path, transform, flip_label_prob)
        +__getitem__(index) dict
    }
    
    class Dataset {
        <<PyTorch>>
        +__len__()
        +__getitem__(idx)
    }
    
    class FeatureDataset {
        -data: dict
        +__init__(is_train, image_encoder, dataset, device)
        +__len__()
        +__getitem__(idx) dict
    }
    
    Sampler <|-- SubsetSampler
    ImageFolder <|-- ImageFolderWithPaths
    Dataset <|-- FeatureDataset
    
    FeatureDataset --> "uses" get_features
    FeatureDataset --> "uses" get_features_helper
```

**Sources:** [src/datasets/common.py:16-24](), [src/datasets/common.py:26-48](), [src/datasets/common.py:120-131]()

---

## SubsetSampler

The `SubsetSampler` class provides a simple sampler implementation for iterating over a predefined set of indices.

### Implementation

```python
# src/datasets/common.py:16-24
class SubsetSampler(Sampler):
    def __init__(self, indices):
        self.indices = indices
```

| Method | Returns | Description |
|--------|---------|-------------|
| `__init__(indices)` | None | Stores the list of indices to sample |
| `__iter__()` | Iterator | Returns an iterator over the stored indices |
| `__len__()` | int | Returns the number of indices |

### Usage Context

This sampler is primarily used internally by PyTorch's `random_split` function in [src/datasets/registry.py:49-53]() when creating train/validation splits. It ensures deterministic ordering when sampling from a subset of a larger dataset.

**Sources:** [src/datasets/common.py:16-24]()

---

## ImageFolderWithPaths

The `ImageFolderWithPaths` class extends `torchvision.datasets.ImageFolder` to return image paths alongside image data and labels, and optionally supports label noise injection for robustness experiments.

### Key Features

1. **Path Tracking**: Returns the filesystem path for each image
2. **Dictionary Output**: Standardizes output format to `{'images': ..., 'labels': ..., 'image_paths': ...}`
3. **Label Flipping**: Optionally corrupts labels with specified probability

### Implementation Details

```python
# Constructor parameters:
# - path: Root directory path
# - transform: Image preprocessing transforms
# - flip_label_prob: Probability of randomly flipping labels (default: 0.0)
```

**Label Flipping Behavior** [src/datasets/common.py:30-39]():
- If `flip_label_prob > 0`, modifies `self.samples` in-place during initialization
- Each label is replaced with a random class index with probability `flip_label_prob`
- This corruption is applied once during initialization, not during iteration

**Output Format** [src/datasets/common.py:41-47]():

| Key | Type | Description |
|-----|------|-------------|
| `'images'` | Tensor | Preprocessed image tensor |
| `'labels'` | int | Class label (potentially corrupted if `flip_label_prob > 0`) |
| `'image_paths'` | str | Full filesystem path to the image file |

### Use Cases

- **Debugging**: Tracking which images cause errors or unusual predictions
- **Feature Attribution**: Mapping predictions back to source images
- **Robustness Testing**: Studying model behavior under label noise

**Sources:** [src/datasets/common.py:26-48]()

---

## Batch Format Normalization

### maybe_dictionarize Function

The `maybe_dictionarize` function normalizes batch formats from various dataset implementations into a consistent dictionary structure.

```mermaid
flowchart LR
    Input["Batch Input"]
    
    DictCheck{"Is dict?"}
    LenCheck{"Length?"}
    
    Dict2["Dict with 'images', 'labels'"]
    Dict3["Dict with 'images', 'labels', 'metadata'"]
    Error["ValueError"]
    PassThrough["Return as-is"]
    
    Input --> DictCheck
    DictCheck -->|Yes| PassThrough
    DictCheck -->|No| LenCheck
    LenCheck -->|"len=2"| Dict2
    LenCheck -->|"len=3"| Dict3
    LenCheck -->|"other"| Error
    
    Dict2 --> Output["Standardized Dict"]
    Dict3 --> Output
    PassThrough --> Output
```

**Conversion Rules** [src/datasets/common.py:50-61]():

| Input Format | Output Format |
|--------------|---------------|
| Already a dict | Returned unchanged |
| `(images, labels)` | `{'images': images, 'labels': labels}` |
| `(images, labels, metadata)` | `{'images': images, 'labels': labels, 'metadata': metadata}` |
| Other | Raises `ValueError` |

This function ensures that downstream code can always access batch data using dictionary keys, regardless of whether the dataset returns tuples or dictionaries.

**Sources:** [src/datasets/common.py:50-61]()

---

## Feature Caching System

The feature caching system is a performance optimization that precomputes and stores image features from frozen encoders, avoiding redundant forward passes through the image encoder during training and evaluation.

### System Architecture

```mermaid
flowchart TD
    Request["get_features(is_train, image_encoder, dataset, device)"]
    
    CheckCache{"Cache exists?<br/>(image_encoder.cache_dir)"}
    CacheFiles{"Cached files<br/>found?"}
    
    LoadCache["Load cached .pt files<br/>from cache_dir/dataset/split/"]
    
    ExtractFeatures["get_features_helper()<br/>Extract features via forward pass"]
    
    CheckCacheDir{"cache_dir<br/>specified?"}
    SaveCache["Save features as .pt files<br/>to cache_dir"]
    
    ReturnData["Return dict:<br/>{'features', 'labels', ...}"]
    
    Request --> CheckCache
    CheckCache -->|"cache_dir is None"| ExtractFeatures
    CheckCache -->|"cache_dir set"| CacheFiles
    
    CacheFiles -->|"Files exist"| LoadCache
    CacheFiles -->|"No files"| ExtractFeatures
    
    LoadCache --> ReturnData
    
    ExtractFeatures --> CheckCacheDir
    CheckCacheDir -->|Yes| SaveCache
    CheckCacheDir -->|No| ReturnData
    SaveCache --> ReturnData
```

**Sources:** [src/datasets/common.py:94-117]()

### get_features_helper Function

The `get_features_helper` function [src/datasets/common.py:64-91]() performs the actual feature extraction:

**Process:**
1. Wraps `image_encoder` with `torch.nn.DataParallel` for multi-GPU support
2. Sets encoder to evaluation mode
3. Iterates through dataloader with `torch.no_grad()` for memory efficiency
4. Normalizes batches using `maybe_dictionarize`
5. Extracts features and collects all batch data (labels, metadata, etc.)
6. Converts tensors to numpy arrays for efficient storage

**Output Format:**
```python
{
    'features': numpy.ndarray,  # Shape: (num_samples, feature_dim)
    'labels': numpy.ndarray,     # Shape: (num_samples,)
    'image_paths': list,         # Optional, if available
    # ... other batch keys
}
```

### get_features Function

The `get_features` function [src/datasets/common.py:94-117]() manages caching logic:

**Cache Directory Structure:**
```
{cache_dir}/
    {DatasetName}/
        train/
            features.pt
            labels.pt
            image_paths.pt
        val/
            features.pt
            labels.pt
```

**Caching Behavior:**

| Condition | Action |
|-----------|--------|
| `cache_dir is None` | Always extract features, never cache |
| `cache_dir` set, files exist | Load from cache |
| `cache_dir` set, no files | Extract features and save to cache |

**Dataset Name Detection:**
The function uses `type(dataset).__name__` [src/datasets/common.py:96]() to determine the dataset class name for organizing cached files.

**Sources:** [src/datasets/common.py:64-117]()

---

## FeatureDataset

The `FeatureDataset` class wraps precomputed features as a PyTorch `Dataset`, enabling efficient training of linear classifiers or other lightweight models on top of frozen feature representations.

### Implementation

```mermaid
classDiagram
    class Dataset {
        <<PyTorch Base>>
    }
    
    class FeatureDataset {
        -data: dict
        +__init__(is_train, image_encoder, dataset, device)
        +__len__() int
        +__getitem__(idx) dict
    }
    
    class get_features {
        <<Function>>
    }
    
    Dataset <|-- FeatureDataset
    FeatureDataset ..> get_features : calls during init
```

### Constructor

[src/datasets/common.py:121-122]()
```python
def __init__(self, is_train, image_encoder, dataset, device):
    self.data = get_features(is_train, image_encoder, dataset, device)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `is_train` | bool | Whether to use training or validation split |
| `image_encoder` | `ImageEncoder` | Encoder with optional `cache_dir` attribute |
| `dataset` | Dataset object | Must have `train_loader` and `test_loader` attributes |
| `device` | str/torch.device | Device for feature extraction (e.g., `'cuda'`) |

### Data Access

The `__getitem__` method [src/datasets/common.py:127-130]() returns a dictionary:

```python
{
    'features': torch.Tensor,  # Shape: (feature_dim,), dtype: float32
    'labels': type varies,      # Usually int or torch.Tensor
    # ... other keys from original batch
}
```

**Note:** Features are converted from numpy arrays back to torch tensors as float32 [src/datasets/common.py:129]() for compatibility with PyTorch training loops.

**Sources:** [src/datasets/common.py:120-131]()

---

## Integration with DataLoaders

The `get_dataloader` function [src/datasets/common.py:133-139]() provides a unified interface for creating dataloaders with optional feature caching:

```mermaid
flowchart TD
    Call["get_dataloader(dataset, is_train, args, image_encoder)"]
    
    CheckEncoder{"image_encoder<br/>provided?"}
    
    CreateFeatureDataset["FeatureDataset(is_train, image_encoder, dataset, args.device)"]
    CreateDataLoader["DataLoader(feature_dataset, batch_size, shuffle=is_train)"]
    
    UseOriginal["Use dataset.train_loader or dataset.test_loader"]
    
    Return["Return DataLoader"]
    
    Call --> CheckEncoder
    CheckEncoder -->|Yes| CreateFeatureDataset
    CheckEncoder -->|No| UseOriginal
    
    CreateFeatureDataset --> CreateDataLoader
    CreateDataLoader --> Return
    UseOriginal --> Return
```

### Usage Patterns

**Pattern 1: Direct Image Loading** (no caching)
```python
# image_encoder=None uses original dataset loaders
dataloader = get_dataloader(dataset, is_train=True, args, image_encoder=None)
# Batches contain raw images
```

**Pattern 2: Cached Feature Loading**
```python
# Passing image_encoder triggers feature caching
dataloader = get_dataloader(dataset, is_train=True, args, image_encoder=encoder)
# Batches contain precomputed features
```

### When to Use Feature Caching

| Scenario | Recommendation | Rationale |
|----------|---------------|-----------|
| Training linear probes | **Use caching** | Encoder is frozen; features computed once |
| Full model fine-tuning | **No caching** | Encoder weights change; features must be recomputed |
| Repeated evaluations | **Use caching** | Same features needed multiple times |
| Single evaluation run | **No caching** | Overhead of saving cache not worth it |

**Sources:** [src/datasets/common.py:133-139]()

---

## Data Flow Summary

The following diagram shows how data flows through the common utilities during a typical training or evaluation scenario:

```mermaid
flowchart TB
    Raw["Raw Dataset<br/>(ImageFolder, custom datasets)"]
    
    Wrapper["ImageFolderWithPaths<br/>wraps dataset"]
    
    Loader["Original DataLoader<br/>yields batches"]
    
    Normalize["maybe_dictionarize()<br/>standardizes format"]
    
    CheckFeatures{"Using feature<br/>caching?"}
    
    ExtractPath["get_features_helper()<br/>extracts via encoder"]
    
    CachePath["get_features()<br/>manages caching"]
    
    FeatureDS["FeatureDataset<br/>wraps cached features"]
    
    FeatureLoader["DataLoader<br/>(cached features)"]
    
    DirectUse["Direct image usage<br/>(training/eval)"]
    
    CachedUse["Cached feature usage<br/>(training/eval)"]
    
    Raw --> Wrapper
    Wrapper --> Loader
    Loader --> Normalize
    
    Normalize --> CheckFeatures
    
    CheckFeatures -->|No| DirectUse
    CheckFeatures -->|Yes| CachePath
    
    CachePath --> ExtractPath
    ExtractPath --> FeatureDS
    FeatureDS --> FeatureLoader
    FeatureLoader --> CachedUse
```

**Sources:** [src/datasets/common.py:1-139]()

---

## Implementation Notes

### Multi-GPU Support

The `get_features_helper` function [src/datasets/common.py:68]() automatically wraps the image encoder with `torch.nn.DataParallel` when multiple GPUs are available:

```python
image_encoder = torch.nn.DataParallel(
    image_encoder, 
    device_ids=[x for x in range(torch.cuda.device_count())]
)
```

This enables parallel feature extraction across all available GPUs during the caching process.

### Memory Efficiency

**During Feature Extraction:**
- Uses `torch.no_grad()` context [src/datasets/common.py:71]() to disable gradient computation
- Moves features to CPU immediately after extraction [src/datasets/common.py:76]()
- Stores cached features as numpy arrays rather than torch tensors for disk efficiency

**During Feature Loading:**
- Lazy conversion from numpy to torch tensors only when `__getitem__` is called [src/datasets/common.py:129]()
- Batch size controlled by `args.batch_size` parameter

### Error Handling

The system is designed to be robust to missing cache directories:
- If `cache_dir` is `None`, features are extracted but not saved [src/datasets/common.py:110-111]()
- If cache directory exists but is empty, features are extracted and saved [src/datasets/common.py:107-116]()
- No explicit error handling for corrupt cache files (assumes cache files are valid)

**Sources:** [src/datasets/common.py:64-139]()

---

# Page: Supported Datasets

# Supported Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/cars.py](src/datasets/cars.py)
- [src/datasets/cifar10.py](src/datasets/cifar10.py)
- [src/datasets/cifar100.py](src/datasets/cifar100.py)
- [src/datasets/dtd.py](src/datasets/dtd.py)
- [src/datasets/eurosat.py](src/datasets/eurosat.py)
- [src/datasets/gtsrb.py](src/datasets/gtsrb.py)
- [src/datasets/imagenet.py](src/datasets/imagenet.py)
- [src/datasets/mnist.py](src/datasets/mnist.py)

</details>



## Purpose and Scope

This page documents all datasets supported by the task_vectors repository, including their characteristics, implementation details, and usage patterns. Each dataset is implemented as a Python class that provides standardized train and test data loaders compatible with the task arithmetic system.

For information about how datasets are registered and accessed through the central registry system, see [Dataset Registry](#5.1). For common utilities used across dataset implementations, see [Common Dataset Utilities](#5.2). For the text templates used to create zero-shot classifiers for these datasets, see [Text Templates for Zero-Shot Classification](#5.4).

## Overview of Supported Datasets

The repository includes implementations for diverse visual recognition tasks spanning multiple domains. The following table summarizes the key characteristics of each supported dataset:

| Dataset | Domain | Classes | Train Size | Test Size | Image Type | Class Name |
|---------|--------|---------|------------|-----------|------------|------------|
| CIFAR-10 | Objects | 10 | 50,000 | 10,000 | 32×32 RGB | `CIFAR10` |
| CIFAR-100 | Objects | 100 | 50,000 | 10,000 | 32×32 RGB | `CIFAR100` |
| MNIST | Digits | 10 | 60,000 | 10,000 | 28×28 Gray | `MNIST` |
| ImageNet | Objects | 1,000 | 1,281,167 | 50,000 | Variable RGB | `ImageNet` |
| Stanford Cars | Vehicles | 196 | 8,144 | 8,041 | Variable RGB | `Cars` |
| DTD | Textures | 47 | ~3,760 | ~1,880 | Variable RGB | `DTD` |
| EuroSAT | Satellite | 10 | ~21,600 | ~5,400 | 64×64 RGB | `EuroSAT` |
| GTSRB | Traffic Signs | 43 | 39,209 | 12,630 | Variable RGB | `GTSRB` |

**Sources:** [src/datasets/cifar10.py](), [src/datasets/cifar100.py](), [src/datasets/mnist.py](), [src/datasets/imagenet.py](), [src/datasets/cars.py](), [src/datasets/dtd.py](), [src/datasets/eurosat.py](), [src/datasets/gtsrb.py]()

## Dataset Implementation Architecture

All dataset classes follow a common implementation pattern that ensures compatibility with the training and evaluation pipelines.

```mermaid
graph TB
    subgraph "Dataset Class Structure"
        INIT["__init__(preprocess, location, batch_size, num_workers)"]
        TRAIN_DS["self.train_dataset<br/>(PyTorch Dataset)"]
        TEST_DS["self.test_dataset<br/>(PyTorch Dataset)"]
        TRAIN_LD["self.train_loader<br/>(DataLoader)"]
        TEST_LD["self.test_loader<br/>(DataLoader)"]
        CLASSNAMES["self.classnames<br/>(List[str])"]
    end
    
    subgraph "Underlying PyTorch Datasets"
        PT_DS["torchvision.datasets.*"]
        CUSTOM_DS["Custom VisionDataset<br/>Implementations"]
        FOLDER_DS["ImageFolder"]
    end
    
    subgraph "Registry Integration"
        REG["get_dataset(dataset_name)"]
        INSTANCE["Dataset Instance"]
    end
    
    INIT --> TRAIN_DS
    INIT --> TEST_DS
    TRAIN_DS --> TRAIN_LD
    TEST_DS --> TEST_LD
    INIT --> CLASSNAMES
    
    PT_DS -.used by.-> TRAIN_DS
    PT_DS -.used by.-> TEST_DS
    CUSTOM_DS -.used by.-> TRAIN_DS
    CUSTOM_DS -.used by.-> TEST_DS
    FOLDER_DS -.used by.-> TRAIN_DS
    FOLDER_DS -.used by.-> TEST_DS
    
    REG --> INIT
    INIT --> INSTANCE
```

**Diagram: Standard Dataset Class Structure**

Each dataset class must implement:
- `__init__` method accepting `preprocess`, `location`, `batch_size`, and `num_workers` parameters
- `train_dataset` and `test_dataset` attributes containing PyTorch Dataset objects
- `train_loader` and `test_loader` attributes containing PyTorch DataLoader objects
- `classnames` attribute containing a list of human-readable class names

**Sources:** [src/datasets/cifar10.py:12-36](), [src/datasets/mnist.py:5-41](), [src/datasets/cars.py:130-156]()

## CIFAR-10

CIFAR-10 is a dataset of 60,000 32×32 color images in 10 object classes, with 6,000 images per class.

### Implementation

The `CIFAR10` class [src/datasets/cifar10.py:12-36]() wraps the PyTorch `CIFAR10` dataset:

```mermaid
graph LR
    CIFAR10_CLASS["CIFAR10 Class"]
    PT_CIFAR10["PyTorchCIFAR10<br/>(torchvision.datasets.CIFAR10)"]
    TRAIN_DS["train_dataset"]
    TEST_DS["test_dataset"]
    NAMES["classnames = ['airplane', 'automobile', ...]"]
    
    CIFAR10_CLASS --> TRAIN_DS
    CIFAR10_CLASS --> TEST_DS
    CIFAR10_CLASS --> NAMES
    PT_CIFAR10 -.instantiated as.-> TRAIN_DS
    PT_CIFAR10 -.instantiated as.-> TEST_DS
```

**Diagram: CIFAR-10 Dataset Structure**

**Key Attributes:**
- **Train size:** 50,000 images
- **Test size:** 10,000 images
- **Classes:** 10 object categories defined in `cifar_classnames` [src/datasets/cifar10.py:10]()
- **Download:** Automatic via `download=True` parameter [src/datasets/cifar10.py:19-20]()

**Class Names:** `['airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', 'truck']` [src/datasets/cifar10.py:10]()

**Sources:** [src/datasets/cifar10.py:1-36]()

## CIFAR-100

CIFAR-100 is similar to CIFAR-10 but with 100 classes containing 600 images each (500 training, 100 test).

### Implementation

The `CIFAR100` class [src/datasets/cifar100.py:5-29]() follows the same pattern as CIFAR-10:

**Key Attributes:**
- **Train size:** 50,000 images (500 per class)
- **Test size:** 10,000 images (100 per class)
- **Classes:** 100 fine-grained object categories
- **Base dataset:** `torchvision.datasets.CIFAR100` [src/datasets/cifar100.py:12-22]()

The implementation is minimal, leveraging PyTorch's built-in CIFAR-100 dataset with automatic downloading.

**Sources:** [src/datasets/cifar100.py:1-31]()

## MNIST

MNIST is a dataset of 70,000 grayscale images of handwritten digits (0-9).

### Implementation

The `MNIST` class [src/datasets/mnist.py:5-41]() wraps the PyTorch MNIST dataset:

**Key Attributes:**
- **Train size:** 60,000 images
- **Test size:** 10,000 images
- **Classes:** 10 digit classes (0-9)
- **Image format:** 28×28 grayscale
- **Class names:** `['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']` [src/datasets/mnist.py:41]()

**Sources:** [src/datasets/mnist.py:1-41]()

## ImageNet

ImageNet is a large-scale image classification dataset with 1.28M training images and 50K validation images across 1,000 object categories.

### Implementation

The `ImageNet` class [src/datasets/imagenet.py:176-232]() provides a more complex implementation with multiple variants:

```mermaid
graph TB
    BASE["ImageNet<br/>Base Class"]
    TRAIN["ImageNetTrain<br/>Training-only variant"]
    K_SHOT["ImageNetK<br/>K-shot learning variant"]
    
    BASE --> TRAIN
    BASE --> K_SHOT
    
    subgraph "ImageNet Base Components"
        POPULATE_TRAIN["populate_train()"]
        POPULATE_TEST["populate_test()"]
        GET_SAMPLER["get_train_sampler()"]
        GET_TEST_DS["get_test_dataset()"]
        CLASSNAMES["imagenet_classnames<br/>(1000 classes)"]
    end
    
    BASE --> POPULATE_TRAIN
    BASE --> POPULATE_TEST
    BASE --> GET_SAMPLER
    BASE --> GET_TEST_DS
    BASE --> CLASSNAMES
    
    TRAIN -.overrides.-> GET_TEST_DS
    K_SHOT -.overrides.-> GET_SAMPLER
```

**Diagram: ImageNet Class Hierarchy**

**Key Attributes:**
- **Train size:** 1,281,167 images
- **Test size:** 50,000 images
- **Classes:** 1,000 object categories
- **Image format:** Variable resolution RGB
- **Class names:** Comprehensive list of 1,000 categories [src/datasets/imagenet.py:8-174]()

### ImageNet Variants

**`ImageNet`** [src/datasets/imagenet.py:176-232](): Standard ImageNet with full training and validation sets.

**`ImageNetTrain`** [src/datasets/imagenet.py:233-236](): Only provides training data (no test dataset).

**`ImageNetK`** [src/datasets/imagenet.py:238-252](): Few-shot variant that samples K examples per class using `SubsetSampler` [src/datasets/imagenet.py:240-252]().

### Directory Structure

ImageNet expects the following directory structure:
- Training: `{location}/imagenet/train/`
- Validation: `{location}/imagenet/val_in_folder/` or `{location}/imagenet/val/`

**Sources:** [src/datasets/imagenet.py:1-252]()

## Stanford Cars

The Stanford Cars dataset contains 16,185 images of 196 car classes, with detailed make, model, and year annotations.

### Implementation

The `Cars` class [src/datasets/cars.py:130-156]() wraps a custom `PytorchStanfordCars` dataset implementation [src/datasets/cars.py:15-128]():

```mermaid
graph TB
    CARS["Cars Wrapper Class"]
    PT_CARS["PytorchStanfordCars<br/>Custom VisionDataset"]
    
    subgraph "PytorchStanfordCars Components"
        SCIPY["scipy.io.loadmat<br/>(reads .mat annotations)"]
        ANNOS_TRAIN["cars_train_annos.mat"]
        ANNOS_TEST["cars_test_annos_withlabels.mat"]
        META["cars_meta.mat<br/>(class names)"]
        DOWNLOAD["download() method"]
    end
    
    CARS --> PT_CARS
    PT_CARS --> SCIPY
    PT_CARS --> ANNOS_TRAIN
    PT_CARS --> ANNOS_TEST
    PT_CARS --> META
    PT_CARS --> DOWNLOAD
```

**Diagram: Stanford Cars Dataset Components**

**Key Attributes:**
- **Train size:** 8,144 images
- **Test size:** 8,041 images
- **Classes:** 196 car make/model/year combinations
- **Dependencies:** Requires SciPy for reading MATLAB annotation files [src/datasets/cars.py:46-49]()
- **Download URLs:** Stanford AI Lab servers [src/datasets/cars.py:100-121]()

**Implementation Details:**
- Custom `PytorchStanfordCars` class extends `VisionDataset` [src/datasets/cars.py:15-128]()
- Annotations stored in MATLAB `.mat` format, parsed with SciPy [src/datasets/cars.py:75]()
- Class labels are 1-indexed in the original dataset, adjusted to 0-indexed [src/datasets/cars.py:73]()
- Automatic download from Stanford servers with MD5 verification [src/datasets/cars.py:100-121]()

**Sources:** [src/datasets/cars.py:1-156]()

## DTD (Describable Textures Dataset)

DTD contains textures categorized into 47 classes based on human-describable attributes.

### Implementation

The `DTD` class [src/datasets/dtd.py:6-34]() uses `torchvision.datasets.ImageFolder`:

**Key Attributes:**
- **Train directory:** `{location}/dtd/train/`
- **Test directory:** `{location}/dtd/val/`
- **Classes:** 47 texture categories
- **Organization:** ImageFolder structure (subdirectories for each class)
- **Class name processing:** Underscores replaced with spaces [src/datasets/dtd.py:33-34]()

**Directory Structure:**
```
location/
└── dtd/
    ├── train/
    │   ├── banded/
    │   ├── blotchy/
    │   └── ...
    └── val/
        ├── banded/
        ├── blotchy/
        └── ...
```

**Sources:** [src/datasets/dtd.py:1-34]()

## EuroSAT

EuroSAT is a satellite imagery dataset with 10 land use/land cover classes from Sentinel-2 satellite images.

### Implementation

The `EuroSAT` class [src/datasets/eurosat.py:60-66]() and `EuroSATVal` variant [src/datasets/eurosat.py:69-75]() extend `EuroSATBase` [src/datasets/eurosat.py:14-58]():

```mermaid
graph TB
    BASE["EuroSATBase"]
    EUROSAT["EuroSAT<br/>(test split)"]
    EUROSATVAL["EuroSATVal<br/>(val split)"]
    
    BASE --> EUROSAT
    BASE --> EUROSATVAL
    
    subgraph "Class Name Processing"
        PRETIFY["pretify_classname()<br/>CamelCase to spaced"]
        MAPPING["ours_to_open_ai<br/>OpenAI CLIP template mapping"]
    end
    
    BASE --> PRETIFY
    BASE --> MAPPING
```

**Diagram: EuroSAT Class Structure**

**Key Attributes:**
- **Train size:** ~21,600 images (80% split)
- **Test size:** ~5,400 images (20% split)
- **Classes:** 10 land cover types
- **Image format:** 64×64 RGB satellite imagery
- **Splits:** Custom train/val/test splits in `EuroSAT_splits/` directory

**Class Name Processing:**
1. CamelCase to lowercase with spaces via `pretify_classname` [src/datasets/eurosat.py:6-12]()
2. Mapped to OpenAI CLIP-compatible names [src/datasets/eurosat.py:44-57]():
   - `annual crop` → `annual crop land`
   - `highway` → `highway or road`
   - `herbaceous vegetation` → `brushland or shrubland`
   - etc.

**Sources:** [src/datasets/eurosat.py:1-76]()

## GTSRB (German Traffic Sign Recognition Benchmark)

GTSRB contains images of 43 traffic sign categories photographed in various lighting and weather conditions.

### Implementation

The `GTSRB` class [src/datasets/gtsrb.py:124-206]() wraps a custom `PyTorchGTSRB` implementation [src/datasets/gtsrb.py:26-122]():

```mermaid
graph TB
    GTSRB["GTSRB Wrapper"]
    PT_GTSRB["PyTorchGTSRB<br/>Custom VisionDataset"]
    
    subgraph "Data Sources"
        TRAIN_IMGS["Training images<br/>(GTSRB/Training/*.ppm)"]
        TEST_IMGS["Test images<br/>(GTSRB/Final_Test/Images/*.ppm)"]
        TEST_CSV["GT-final_test.csv<br/>(test labels)"]
    end
    
    subgraph "Custom Class Names"
        DETAILED["161 detailed sign descriptions<br/>from OpenAI CLIP"]
    end
    
    GTSRB --> PT_GTSRB
    PT_GTSRB --> TRAIN_IMGS
    PT_GTSRB --> TEST_IMGS
    PT_GTSRB --> TEST_CSV
    GTSRB --> DETAILED
```

**Diagram: GTSRB Dataset Structure**

**Key Attributes:**
- **Train size:** 39,209 images
- **Test size:** 12,630 images
- **Classes:** 43 traffic sign categories
- **Image format:** Variable resolution PPM images
- **Download source:** ERDA (Electronic Research Data Archive) [src/datasets/gtsrb.py:103-121]()

**Notable Features:**
- Highly detailed class names optimized for OpenAI CLIP [src/datasets/gtsrb.py:161-205]()
  - Example: `'red and white circle 20 kph speed limit'`
  - Example: `'red and white triangle with person digging / construction / road work warning'`
- Training images organized by class subdirectories
- Test images in flat directory with CSV annotations [src/datasets/gtsrb.py:69-73]()

**Sources:** [src/datasets/gtsrb.py:1-206]()

## Common Implementation Patterns

### Initialization Parameters

All dataset classes accept the same initialization parameters:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `preprocess` | callable | Transform/augmentation pipeline | Required |
| `location` | str | Root directory for dataset storage | `~/data` or `~/datasets` |
| `batch_size` | int | Batch size for DataLoaders | 32-128 (varies) |
| `num_workers` | int | Number of data loading workers | 16 |

**Sources:** [src/datasets/cifar10.py:13-16](), [src/datasets/imagenet.py:177-181]()

### Required Attributes

Every dataset class must expose these attributes after initialization:

```mermaid
graph LR
    DATASET["Dataset Class Instance"]
    
    TRAIN_DS["train_dataset<br/>(torch.utils.data.Dataset)"]
    TEST_DS["test_dataset<br/>(torch.utils.data.Dataset)"]
    TRAIN_LD["train_loader<br/>(torch.utils.data.DataLoader)"]
    TEST_LD["test_loader<br/>(torch.utils.data.DataLoader)"]
    NAMES["classnames<br/>(List[str])"]
    
    DATASET --> TRAIN_DS
    DATASET --> TEST_DS
    DATASET --> TRAIN_LD
    DATASET --> TEST_LD
    DATASET --> NAMES
```

**Diagram: Required Dataset Attributes**

**Sources:** [src/datasets/cifar10.py:19-35](), [src/datasets/mnist.py:13-41]()

### DataLoader Configuration

DataLoaders are configured with:
- Training: `shuffle=True` for randomization [src/datasets/cifar10.py:24]()
- Testing: `shuffle=False` for reproducible evaluation [src/datasets/cifar10.py:32]()
- Configurable `batch_size` and `num_workers` for performance tuning

**Sources:** [src/datasets/cifar10.py:23-33](), [src/datasets/cars.py:139-151]()

### Download Mechanisms

Datasets implement automatic downloading through:
- **PyTorch built-in:** `download=True` parameter for CIFAR-10/100, MNIST [src/datasets/cifar10.py:19]()
- **Custom implementations:** Manual download logic for Cars, GTSRB using `torchvision.datasets.utils` [src/datasets/cars.py:96-121]()
- **Pre-downloaded:** ImageFolder-based datasets (DTD, EuroSAT) expect manual setup

**Sources:** [src/datasets/cifar10.py:19-20](), [src/datasets/cars.py:96-121](), [src/datasets/gtsrb.py:99-121]()

### Class Name Processing

Class names are processed to be compatible with zero-shot classification:
- Direct from dataset: CIFAR-10, CIFAR-100, MNIST
- Extracted from class folders: DTD, Cars, EuroSAT [src/datasets/cars.py:152-155]()
- Custom defined: GTSRB (detailed descriptions), ImageNet (1000 categories)
- Normalized: Underscores to spaces [src/datasets/dtd.py:33-34](), CamelCase processing [src/datasets/eurosat.py:6-12]()

**Sources:** [src/datasets/cars.py:152-155](), [src/datasets/dtd.py:31-34](), [src/datasets/eurosat.py:40-57](), [src/datasets/gtsrb.py:161-205]()

---

# Page: Text Templates for Zero-Shot Classification

# Text Templates for Zero-Shot Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/templates.py](src/datasets/templates.py)
- [src/heads.py](src/heads.py)

</details>



## Purpose and Scope

This document describes the text template system used to enable zero-shot classification in vision-language models. Text templates define how class names are converted into natural language prompts that can be encoded by the text encoder portion of CLIP-style models. These encoded text embeddings form the classification head weights for zero-shot inference.

For information about how classification heads are constructed using these templates, see [Classification Heads](#4.2). For details on the dataset registry system that provides class names to the templates, see [Dataset Registry](#5.1).

**Sources:** [src/datasets/templates.py](), [src/heads.py]()

---

## Overview of Text Templates

Text templates are dataset-specific collections of lambda functions that convert class names into natural language descriptions. These descriptions are designed to match the visual and linguistic patterns present in each dataset's domain.

### Role in Zero-Shot Classification

The zero-shot classification pipeline uses text templates as follows:

1. For each class in a dataset, apply all templates to the class name
2. Encode each resulting text prompt with the text encoder
3. Average the embeddings across all templates for that class
4. Use the resulting embedding as the classification weight for that class

This approach enables classification without task-specific training by leveraging the alignment between vision and language learned during CLIP pretraining.

**Sources:** [src/heads.py:13-51]()

---

## Template Structure and Format

### Lambda Function Format

Each template is defined as a lambda function that takes a class name `c` and returns a formatted string:

```python
lambda c: f'a photo of a {c}.'
```

This functional representation allows templates to be easily applied to any class name at runtime. Templates are organized into lists, with each dataset having its own list of template variations.

**Sources:** [src/datasets/templates.py:1-10]()

### Template Design Principles

Templates incorporate several design principles to improve robustness:

- **Determiners:** Use of "a", "the", "my" to provide linguistic variety
- **Visual attributes:** Descriptions like "blurry", "dark", "bright" to match image variations
- **Scale descriptors:** Terms like "small", "large", "close-up" to handle object size variations
- **Domain-specific context:** Specialized descriptions for particular dataset types (e.g., "satellite imagery" for remote sensing datasets)

**Sources:** [src/datasets/templates.py:12-166]()

---

## Dataset-Specific Templates

The following diagram shows the organization of templates by dataset and their integration into the classification pipeline:

**Diagram: Template System Architecture**

```mermaid
graph TB
    subgraph "Template Storage [templates.py]"
        CT["cars_template<br/>[8 templates]"]
        C10T["cifar10_template<br/>[18 templates]"]
        C100T["cifar100_template<br/>[18 templates]"]
        DTDT["dtd_template<br/>[8 templates]"]
        EST["eurosat_template<br/>[3 templates]"]
        F101T["food101_template<br/>[1 template]"]
        GTSRBT["gtsrb_template<br/>[3 templates]"]
        MNISTT["mnist_template<br/>[1 template]"]
        INT["imagenet_template<br/>[80 templates]"]
        R45T["resisc45_template<br/>[18 templates]"]
        STL10T["stl10_template<br/>[2 templates]"]
        SUN397T["sun397_template<br/>[2 templates]"]
        SVHNT["svhn_template<br/>[1 template]"]
    end
    
    subgraph "Template Registry"
        DICT["dataset_to_template<br/>dictionary"]
        GET["get_templates()<br/>function"]
    end
    
    subgraph "Usage [heads.py]"
        BCH["build_classification_head()"]
        GCH["get_classification_head()"]
    end
    
    CT --> DICT
    C10T --> DICT
    C100T --> DICT
    DTDT --> DICT
    EST --> DICT
    F101T --> DICT
    GTSRBT --> DICT
    MNISTT --> DICT
    INT --> DICT
    R45T --> DICT
    STL10T --> DICT
    SUN397T --> DICT
    SVHNT --> DICT
    
    DICT --> GET
    GET --> BCH
    GET --> GCH
```

**Sources:** [src/datasets/templates.py:204-218](), [src/heads.py:7-14]()

### Template Categories by Domain

| Dataset Category | Datasets | Template Characteristics | Template Count |
|-----------------|----------|-------------------------|----------------|
| General Objects | CIFAR10, CIFAR100, STL10, SUN397 | Photo quality variations, scale descriptors | 2-18 |
| Vehicles | Cars | Personal ownership context, condition descriptors | 8 |
| Textures | DTD | Texture/pattern-specific language | 8 |
| Remote Sensing | EuroSAT, RESISC45 | Satellite/aerial imagery context | 3-18 |
| Food | Food101 | Food type specification | 1 |
| Traffic Signs | GTSRB | Traffic sign context, positioning | 3 |
| Digits | MNIST, SVHN | Number recognition format | 1 |
| General Vision | ImageNet | Extensive variations covering rendering styles, conditions, scales | 80 |

**Sources:** [src/datasets/templates.py:1-218]()

### Notable Template Collections

#### ImageNet Templates

The most comprehensive template set with 80 variations covering:
- **Photo quality:** "bad photo", "blurry photo", "low resolution photo"
- **Artistic styles:** "painting", "sketch", "doodle", "graffiti", "embroidered"
- **Rendering types:** "rendering", "sculpture", "origami", "cartoon", "plushie"
- **Visual conditions:** "dark", "bright", "black and white", "jpeg corrupted", "pixelated"
- **Scale and framing:** "close-up", "cropped", "zoomed in"

**Sources:** [src/datasets/templates.py:85-166]()

#### Remote Sensing Templates (EuroSAT, RESISC45)

Domain-specific templates that emphasize satellite and aerial imagery context:

```python
eurosat_template = [
    lambda c: f'a centered satellite photo of {c}.',
    lambda c: f'a centered satellite photo of a {c}.',
    lambda c: f'a centered satellite photo of the {c}.',
]

resisc45_template = [
    lambda c: f'satellite imagery of {c}.',
    lambda c: f'aerial imagery of {c}.',
    # ... 16 total variations
]
```

**Sources:** [src/datasets/templates.py:65-187]()

#### Minimal Templates

Some datasets use minimal template sets:
- **Food101:** Single template emphasizing food type classification
- **MNIST/SVHN:** Single template for digit recognition with explicit number format

**Sources:** [src/datasets/templates.py:71-83](), [src/datasets/templates.py:199-201]()

---

## Accessing Templates

### Template Registry Dictionary

The `dataset_to_template` dictionary maps dataset names to their corresponding template lists:

```python
dataset_to_template = {
    'Cars': cars_template,
    'CIFAR10': cifar10_template,
    'CIFAR100': cifar100_template,
    # ... other mappings
}
```

**Sources:** [src/datasets/templates.py:204-218]()

### The `get_templates()` Function

The `get_templates(dataset_name)` function provides standardized access to templates with automatic handling of validation dataset variants:

**Diagram: Template Retrieval Flow**

```mermaid
flowchart TD
    START["get_templates(dataset_name)"]
    CHECK{"dataset_name<br/>ends with 'Val'?"}
    STRIP["Strip 'Val' suffix<br/>recursive call"]
    ASSERT{"dataset_name in<br/>dataset_to_template?"}
    ERROR["Raise AssertionError:<br/>'Unsupported dataset'"]
    RETURN["Return template list<br/>from dictionary"]
    
    START --> CHECK
    CHECK -->|"Yes"| STRIP
    CHECK -->|"No"| ASSERT
    STRIP --> ASSERT
    ASSERT -->|"No"| ERROR
    ASSERT -->|"Yes"| RETURN
```

**Implementation Details:**
- **Input:** Dataset name string (e.g., "CIFAR10", "CarsVal")
- **Output:** List of template lambda functions
- **Validation dataset handling:** Strips "Val" suffix to use the same templates as the base dataset
- **Error handling:** Raises assertion error for unsupported datasets

**Sources:** [src/datasets/templates.py:221-225]()

---

## Integration with Classification Heads

The following diagram shows how templates are used in the classification head construction process:

**Diagram: Template Usage in Classification Head Construction**

```mermaid
sequenceDiagram
    participant BCH as "build_classification_head()"
    participant GT as "get_templates()"
    participant TMPL as "Template List"
    participant CLS as "Dataset Classnames"
    participant TOK as "open_clip.tokenize()"
    participant ENC as "model.encode_text()"
    participant HEAD as "ClassificationHead"
    
    BCH->>GT: dataset_name
    GT->>TMPL: Return template list
    
    loop For each class in dataset
        BCH->>CLS: Get classname
        
        loop For each template
            BCH->>TMPL: Apply template(classname)
            TMPL-->>BCH: Text prompt string
        end
        
        BCH->>TOK: Tokenize all prompts
        TOK-->>BCH: Token tensors
        
        BCH->>ENC: Encode tokens
        ENC-->>BCH: Text embeddings
        
        BCH->>BCH: Average embeddings<br/>Normalize
    end
    
    BCH->>BCH: Stack & transpose<br/>Apply logit scale
    BCH->>HEAD: Create with weights
    HEAD-->>BCH: ClassificationHead object
```

**Sources:** [src/heads.py:13-51]()

### Template Application Process

The `build_classification_head()` function applies templates as follows:

1. **Template retrieval:** Calls `get_templates(dataset_name)` to obtain the template list [src/heads.py:14]()
2. **Class iteration:** Loops through all class names in the dataset [src/heads.py:28]()
3. **Template application:** For each class, applies all templates to generate text prompts [src/heads.py:29-31]()
4. **Tokenization:** Converts text prompts to token sequences using OpenCLIP's tokenizer [src/heads.py:32]()
5. **Encoding:** Encodes tokens with the text encoder [src/heads.py:33]()
6. **Normalization and averaging:** Normalizes individual embeddings, averages across templates, and renormalizes [src/heads.py:34-37]()
7. **Weight construction:** Assembles normalized embeddings into classification weights [src/heads.py:39-47]()

**Sources:** [src/heads.py:13-51]()

### Caching Classification Heads

The `get_classification_head()` function implements caching to avoid rebuilding heads:

```
Filename format: {save_dir}/head_{dataset}.pt
```

When a cached head exists, it is loaded directly. Otherwise, `build_classification_head()` is called to construct a new head, which is then saved for future use.

**Sources:** [src/heads.py:54-65]()

---

## Template Design Impact

### Ensemble Effect

Using multiple templates per class creates an ensemble effect where the final classification weight represents an average across different linguistic framings. This improves robustness by:
- Reducing sensitivity to specific phrasing choices
- Capturing multiple semantic aspects of the class concept
- Averaging out biases in individual template formulations

**Sources:** [src/heads.py:29-37]()

### Dataset-Specific Optimization

The varying number of templates per dataset (from 1 to 80) reflects different optimization strategies:
- **High-variation datasets (ImageNet):** More templates to cover diverse visual presentations
- **Constrained domains (MNIST, Food101):** Fewer templates as the visual domain is more uniform
- **Specialized contexts (EuroSAT, GTSRB):** Domain-specific language to match dataset characteristics

**Sources:** [src/datasets/templates.py:1-218]()

---

## Summary Table: All Supported Templates

| Dataset | Template Variable | Template Count | Example Template |
|---------|------------------|----------------|------------------|
| Cars | `cars_template` | 8 | `"a photo of my {c}."` |
| CIFAR10 | `cifar10_template` | 18 | `"a blurry photo of a {c}."` |
| CIFAR100 | `cifar100_template` | 18 | `"a high contrast photo of the {c}."` |
| DTD | `dtd_template` | 8 | `"a photo of a {c} texture."` |
| EuroSAT | `eurosat_template` | 3 | `"a centered satellite photo of {c}."` |
| Food101 | `food101_template` | 1 | `"a photo of {c}, a type of food."` |
| GTSRB | `gtsrb_template` | 3 | `"a zoomed in photo of a \"{c}\" traffic sign."` |
| MNIST | `mnist_template` | 1 | `"a photo of the number: \"{c}\"."` |
| ImageNet | `imagenet_template` | 80 | `"a rendering of a {c}."` |
| RESISC45 | `resisc45_template` | 18 | `"satellite imagery of {c}."` |
| STL10 | `stl10_template` | 2 | `"a photo of a {c}."` |
| SUN397 | `sun397_template` | 2 | `"a photo of the {c}."` |
| SVHN | `svhn_template` | 1 | `"a photo of the number: \"{c}\"."` |

**Sources:** [src/datasets/templates.py:1-218]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/eval.py](src/eval.py)
- [src/finetune.py](src/finetune.py)

</details>



## Purpose and Scope

This document provides an overview of the training and evaluation pipelines in the task_vectors repository. These pipelines serve two primary purposes: (1) fine-tuning pretrained models to create task-specific checkpoints that can be used to construct task vectors, and (2) evaluating model performance across multiple datasets to measure the effectiveness of task arithmetic operations.

The training pipeline is implemented in [src/finetune.py]() and handles the end-to-end process of fine-tuning vision models on specific tasks. The evaluation pipeline is implemented in [src/eval.py]() and provides standardized performance measurement across datasets.

For detailed information about the fine-tuning process, see [Fine-tuning Models](#6.1). For specifics on evaluation procedures and metrics, see [Evaluation Pipeline](#6.2). For information about how these pipelines integrate with task vector creation and manipulation, see [TaskVector Class Implementation](#3.2).

**Sources:** [src/finetune.py](), [src/eval.py]()

## Pipeline Architecture

The training and evaluation system consists of two primary modules that work together to support the task vector workflow. The fine-tuning pipeline creates the checkpoint pairs necessary for task vector construction, while the evaluation pipeline measures the effectiveness of both fine-tuned models and task vector operations.

### Training and Evaluation System Components

```mermaid
graph TB
    subgraph "Fine-tuning Pipeline [src/finetune.py]"
        FINETUNE["finetune(args)"]
        PRETRAINED["Pretrained Model<br/>(ImageEncoder)"]
        TRAIN_LOOP["Training Loop<br/>(epochs, batches)"]
        OPTIMIZER["Optimizer: AdamW<br/>Scheduler: cosine_lr"]
        ZS_CKPT["zeroshot.pt<br/>(checkpoint_0.pt)"]
        FT_CKPT["finetuned.pt<br/>(checkpoint_N.pt)"]
    end
    
    subgraph "Evaluation Pipeline [src/eval.py]"
        EVALUATE["evaluate(image_encoder, args)"]
        EVAL_SINGLE["eval_single_dataset<br/>(image_encoder, dataset_name, args)"]
        INFERENCE["Inference Loop<br/>(torch.no_grad)"]
        METRICS["Metrics Calculation<br/>(top1 accuracy)"]
        RESULTS_DB["Results Database<br/>(JSON file)"]
    end
    
    subgraph "Shared Components"
        DATASET_REG["get_dataset<br/>(registry.py)"]
        DATALOADER["get_dataloader<br/>(common.py)"]
        IMG_CLASSIFIER["ImageClassifier<br/>(modeling.py)"]
        CLASS_HEAD["get_classification_head<br/>(heads.py)"]
        ARGS["parse_arguments<br/>(args.py)"]
    end
    
    ARGS --> FINETUNE
    ARGS --> EVALUATE
    
    FINETUNE --> PRETRAINED
    PRETRAINED --> TRAIN_LOOP
    DATASET_REG --> TRAIN_LOOP
    DATALOADER --> TRAIN_LOOP
    CLASS_HEAD --> TRAIN_LOOP
    TRAIN_LOOP --> OPTIMIZER
    
    FINETUNE --> ZS_CKPT
    OPTIMIZER --> FT_CKPT
    
    FT_CKPT --> EVALUATE
    EVALUATE --> EVAL_SINGLE
    DATASET_REG --> EVAL_SINGLE
    DATALOADER --> EVAL_SINGLE
    CLASS_HEAD --> EVAL_SINGLE
    IMG_CLASSIFIER --> EVAL_SINGLE
    EVAL_SINGLE --> INFERENCE
    INFERENCE --> METRICS
    METRICS --> RESULTS_DB
```

**Sources:** [src/finetune.py:18-117](), [src/eval.py:16-80]()

## Core Pipeline Functions

### Fine-tuning Entry Point

The `finetune()` function in [src/finetune.py:18-117]() orchestrates the entire training process:

| Function | Location | Purpose |
|----------|----------|---------|
| `finetune(args)` | [src/finetune.py:18]() | Main entry point for fine-tuning a model on a training dataset |
| `parse_arguments()` | [src/args.py]() | Parses command-line arguments for training configuration |
| `ImageEncoder(args)` | [src/modeling.py]() | Creates the image encoder from pretrained OpenCLIP models |
| `get_classification_head()` | [src/heads.py]() | Builds dataset-specific classification head |
| `ImageClassifier()` | [src/modeling.py]() | Combines encoder and head into complete model |

The function performs these key operations:
1. Checks for existing checkpoints to avoid redundant training [src/finetune.py:23-27]()
2. Loads or creates an `ImageEncoder` [src/finetune.py:30-34]()
3. Constructs an `ImageClassifier` with a frozen classification head [src/finetune.py:36-40]()
4. Saves the zero-shot model as `zeroshot.pt` before training begins [src/finetune.py:67-71]()
5. Executes training loop with AdamW optimizer and cosine learning rate schedule [src/finetune.py:73-107]()
6. Saves the fine-tuned model as `finetuned.pt` [src/finetune.py:113-117]()

**Sources:** [src/finetune.py:18-117]()

### Evaluation Functions

The evaluation pipeline provides two main functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `eval_single_dataset(image_encoder, dataset_name, args)` | [src/eval.py:16]() | Evaluates a model on a single dataset |
| `evaluate(image_encoder, args)` | [src/eval.py:54]() | Evaluates a model across multiple datasets specified in args |

**Sources:** [src/eval.py:16-80]()

## Training and Evaluation Workflow

### Complete Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant finetune as "finetune()<br/>[finetune.py:18]"
    participant Registry as "get_dataset()<br/>[registry.py]"
    participant Model as "ImageClassifier<br/>[modeling.py]"
    participant Loop as "Training Loop<br/>[finetune.py:73-107]"
    participant Checkpoints as "Checkpoint Storage"
    participant evaluate as "evaluate()<br/>[eval.py:54]"
    participant eval_single as "eval_single_dataset()<br/>[eval.py:16]"
    participant DB as "results_db<br/>(JSON)"
    
    User->>finetune: "Run with args<br/>(train_dataset, epochs, lr)"
    
    finetune->>finetune: "Check existing checkpoints<br/>[finetune.py:23-27]"
    
    finetune->>Model: "Create ImageEncoder<br/>[finetune.py:31-34]"
    Model-->>finetune: "image_encoder"
    
    finetune->>Registry: "get_dataset(train_dataset)<br/>[finetune.py:45-50]"
    Registry-->>finetune: "dataset with train_loader"
    
    finetune->>Model: "ImageClassifier(encoder, head)<br/>[finetune.py:38]"
    Model-->>finetune: "model"
    
    finetune->>Checkpoints: "Save zeroshot.pt<br/>[finetune.py:70-71]"
    
    finetune->>Loop: "Train for epochs<br/>[finetune.py:73]"
    
    loop "For each epoch"
        Loop->>Loop: "Iterate batches<br/>[finetune.py:79-100]"
        Loop->>Loop: "Forward pass + loss.backward()"
        Loop->>Loop: "optimizer.step()"
    end
    
    Loop-->>finetune: "Trained model"
    
    finetune->>Checkpoints: "Save finetuned.pt<br/>[finetune.py:116]"
    
    finetune->>evaluate: "evaluate(image_encoder, args)<br/>[finetune.py:111]"
    
    loop "For each eval_dataset"
        evaluate->>eval_single: "eval_single_dataset()<br/>[eval.py:61]"
        eval_single->>Registry: "get_dataset(dataset_name)<br/>[eval.py:22-27]"
        Registry-->>eval_single: "validation dataset"
        
        eval_single->>eval_single: "Inference loop<br/>[eval.py:32-46]"
        eval_single->>eval_single: "Calculate top1 accuracy<br/>[eval.py:47]"
        eval_single-->>evaluate: "metrics dict"
        
        evaluate->>evaluate: "Print results<br/>[eval.py:64-68]"
    end
    
    evaluate->>DB: "Append results JSON<br/>[eval.py:74-75]"
    evaluate-->>User: "Return aggregated metrics"
```

**Sources:** [src/finetune.py:18-117](), [src/eval.py:16-80]()

## Checkpoint Management

The fine-tuning pipeline creates two critical checkpoints that enable task vector construction:

### Checkpoint Saving Strategy

```mermaid
graph LR
    subgraph "Before Training"
        PRETRAINED["Pretrained Model<br/>(from OpenCLIP)"]
        ZERO_SHOT["zeroshot.pt<br/>checkpoint_0.pt"]
    end
    
    subgraph "Training Process"
        INIT["Initialize from pretrained"]
        TRAIN["Training Loop"]
        OPTIMIZED["Optimized Weights"]
    end
    
    subgraph "After Training"
        FINETUNED["finetuned.pt<br/>checkpoint_N.pt"]
    end
    
    subgraph "Task Vector Creation"
        TASK_VEC["TaskVector = finetuned - zeroshot"]
    end
    
    PRETRAINED --> INIT
    INIT --> ZERO_SHOT
    INIT --> TRAIN
    TRAIN --> OPTIMIZED
    OPTIMIZED --> FINETUNED
    
    ZERO_SHOT --> TASK_VEC
    FINETUNED --> TASK_VEC
```

The checkpoint paths follow this structure:
- Zero-shot checkpoint: `{args.save}/{train_dataset}/zeroshot.pt` [src/finetune.py:70]()
- Fine-tuned checkpoint: `{args.save}/{train_dataset}/finetuned.pt` [src/finetune.py:115]()
- Alternative naming: `checkpoint_0.pt` and `checkpoint_{args.epochs}.pt` [src/finetune.py:23-24]()

The `finetune()` function checks for existing checkpoints and skips training if both already exist [src/finetune.py:25-27](), enabling efficient experimentation.

**Sources:** [src/finetune.py:23-27](), [src/finetune.py:67-71](), [src/finetune.py:113-117]()

## Training Configuration

### Key Hyperparameters

The training process is configured through command-line arguments parsed by [src/args.py](). Key parameters include:

| Parameter | Code Reference | Default/Example | Purpose |
|-----------|----------------|-----------------|---------|
| `--train_dataset` | [src/finetune.py:19]() | Required | Dataset to fine-tune on |
| `--epochs` | [src/finetune.py:73]() | Dataset-specific | Number of training epochs |
| `--lr` | [src/finetune.py:63]() | 1e-5 | Learning rate for AdamW optimizer |
| `--wd` | [src/finetune.py:63]() | - | Weight decay |
| `--batch_size` | [src/finetune.py:49]() | 128 | Training batch size |
| `--warmup_length` | [src/finetune.py:65]() | - | Warmup steps for learning rate schedule |
| `--ls` | [src/finetune.py:57-60]() | 0 | Label smoothing parameter |
| `--save` | [src/finetune.py:20]() | Required | Directory for saving checkpoints |

### Optimizer and Scheduler

The training loop uses:
- **Optimizer**: AdamW with configurable learning rate and weight decay [src/finetune.py:63]()
- **Scheduler**: Cosine learning rate schedule with warmup [src/finetune.py:65]()
- **Loss Function**: CrossEntropyLoss (or LabelSmoothing if `args.ls > 0`) [src/finetune.py:57-60]()
- **Gradient Clipping**: Clips gradients to norm of 1.0 [src/finetune.py:97]()

### Example Training Configuration

The file includes a reference implementation showing recommended epochs for different datasets [src/finetune.py:124-134]():

```python
epochs = {
    'Cars': 35,
    'DTD': 76,
    'EuroSAT': 12,
    'GTSRB': 11,
    'MNIST': 5,
    'RESISC45': 15,
    'SUN397': 14,
    'SVHN': 4,
    'ImageNet': 4
}
```

**Sources:** [src/finetune.py:57-65](), [src/finetune.py:124-134]()

## Evaluation System

### Single Dataset Evaluation

The `eval_single_dataset()` function [src/eval.py:16-52]() performs these steps:

```mermaid
graph TB
    START["eval_single_dataset<br/>(image_encoder, dataset_name, args)"]
    
    GET_HEAD["get_classification_head<br/>(args, dataset_name)<br/>[eval.py:17]"]
    
    BUILD_MODEL["ImageClassifier<br/>(image_encoder, classification_head)<br/>[eval.py:18]"]
    
    SET_EVAL["model.eval()<br/>[eval.py:20]"]
    
    GET_DATASET["get_dataset<br/>(dataset_name, preprocess)<br/>[eval.py:22-27]"]
    
    GET_LOADER["get_dataloader<br/>(dataset, is_train=False)<br/>[eval.py:28-29]"]
    
    INFERENCE["torch.no_grad() context<br/>[eval.py:32]"]
    
    LOOP["Iterate batches<br/>[eval.py:34-45]"]
    
    FORWARD["logits = get_logits(x, model)<br/>[eval.py:39]"]
    
    PREDICT["pred = logits.argmax(dim=1)<br/>[eval.py:41]"]
    
    ACCUMULATE["Accumulate correct predictions<br/>[eval.py:43-45]"]
    
    COMPUTE_ACC["top1 = correct / n<br/>[eval.py:47]"]
    
    RETURN["Return metrics dict<br/>[eval.py:49-52]"]
    
    START --> GET_HEAD
    GET_HEAD --> BUILD_MODEL
    BUILD_MODEL --> SET_EVAL
    SET_EVAL --> GET_DATASET
    GET_DATASET --> GET_LOADER
    GET_LOADER --> INFERENCE
    INFERENCE --> LOOP
    LOOP --> FORWARD
    FORWARD --> PREDICT
    PREDICT --> ACCUMULATE
    ACCUMULATE --> LOOP
    LOOP --> COMPUTE_ACC
    COMPUTE_ACC --> RETURN
```

The evaluation process:
1. Constructs an `ImageClassifier` with the provided encoder and dataset-specific head
2. Sets model to evaluation mode with `model.eval()`
3. Disables gradient computation using `torch.no_grad()` context
4. Iterates through validation data using `tqdm` for progress tracking
5. Computes predictions via `utils.get_logits()`
6. Accumulates correct predictions and computes top-1 accuracy

**Sources:** [src/eval.py:16-52]()

### Multi-Dataset Evaluation

The `evaluate()` function [src/eval.py:54-80]() orchestrates evaluation across multiple datasets:

1. Iterates through `args.eval_datasets` list [src/eval.py:58-61]()
2. Calls `eval_single_dataset()` for each dataset [src/eval.py:61]()
3. Prints results to console [src/eval.py:64-68]()
4. Aggregates results into an info dictionary [src/eval.py:57-68]()
5. Saves results to JSON file if `args.results_db` is specified [src/eval.py:70-76]()

### Results Storage Format

Results are saved as newline-delimited JSON in the file specified by `args.results_db` [src/eval.py:74-75](). Each line contains:
- All command-line arguments from `vars(args)`
- Per-dataset metrics with keys formatted as `{dataset_name}:{metric_name}`
- Top-1 accuracy and any additional metrics (F1, worst-case, etc.)

**Sources:** [src/eval.py:54-80]()

## Integration with Other Components

### Dataset Integration

Both pipelines integrate with the dataset management system through:

| Component | Usage in Training | Usage in Evaluation |
|-----------|-------------------|---------------------|
| `get_dataset()` | Loads training dataset [src/finetune.py:45]() | Loads validation dataset [src/eval.py:22]() |
| `get_dataloader()` | Creates training data loader [src/finetune.py:76]() | Creates evaluation data loader [src/eval.py:28]() |
| Preprocessing | Uses `model.train_preprocess` [src/finetune.py:42]() | Uses `model.val_preprocess` [src/eval.py:24]() |

For more details on the dataset system, see [Dataset Registry](#5.1) and [Supported Datasets](#5.3).

**Sources:** [src/finetune.py:45-50](), [src/eval.py:22-29]()

### Model Architecture Integration

The pipelines interact with model components:

```mermaid
graph LR
    subgraph "Training Pipeline"
        FT_ENCODER["ImageEncoder.load()<br/>or ImageEncoder(args)<br/>[finetune.py:31-34]"]
        FT_HEAD["get_classification_head()<br/>[finetune.py:36]"]
        FT_CLASSIFIER["ImageClassifier<br/>(encoder, head)<br/>[finetune.py:38]"]
    end
    
    subgraph "Evaluation Pipeline"
        EVAL_HEAD["get_classification_head()<br/>[eval.py:17]"]
        EVAL_CLASSIFIER["ImageClassifier<br/>(encoder, head)<br/>[eval.py:18]"]
    end
    
    subgraph "Model Components"
        ENCODER["ImageEncoder<br/>[modeling.py]"]
        HEAD["ClassificationHead<br/>[heads.py]"]
        CLASSIFIER["ImageClassifier<br/>[modeling.py]"]
    end
    
    FT_ENCODER --> ENCODER
    FT_HEAD --> HEAD
    FT_CLASSIFIER --> CLASSIFIER
    
    EVAL_HEAD --> HEAD
    EVAL_CLASSIFIER --> CLASSIFIER
```

For detailed information on these components, see:
- [ImageEncoder](#4.1)
- [Classification Heads](#4.2)
- [ImageClassifier and MultiHeadImageClassifier](#4.3)

**Sources:** [src/finetune.py:31-38](), [src/eval.py:16-18]()

### Task Vector Workflow Integration

The training pipeline produces the checkpoints required for task vector creation:

```mermaid
graph LR
    FINETUNE["finetune() produces<br/>zeroshot.pt + finetuned.pt"]
    TASKVECTOR["TaskVector<br/>(pretrained_checkpoint,<br/>finetuned_checkpoint)"]
    ARITHMETIC["Task Arithmetic<br/>(+, -, sum, analogy)"]
    APPLY["task_vector.apply_to<br/>(pretrained_model)"]
    EVALUATE["evaluate()<br/>measures performance"]
    
    FINETUNE --> TASKVECTOR
    TASKVECTOR --> ARITHMETIC
    ARITHMETIC --> APPLY
    APPLY --> EVALUATE
```

This workflow enables:
1. Fine-tuning multiple models on different tasks [src/finetune.py:18-117]()
2. Creating task vectors from checkpoint pairs (see [TaskVector Class Implementation](#3.2))
3. Performing arithmetic operations (see [Arithmetic Operations](#3.3))
4. Evaluating modified models [src/eval.py:54-80]()

**Sources:** [src/finetune.py:113-117](), [src/eval.py:54-80]()

## Distributed Training Support

The fine-tuning pipeline includes multi-GPU support via `torch.nn.DataParallel`:

```python
devices = list(range(torch.cuda.device_count()))
model = torch.nn.DataParallel(model, device_ids=devices)
```

- Automatically detects available GPUs [src/finetune.py:53-55]()
- Distributes batches across devices using `DataParallel`
- Saves checkpoints from the underlying module: `model.module.image_encoder.save()` [src/finetune.py:71]()

**Sources:** [src/finetune.py:53-55]()

## Command-Line Usage

### Running Fine-tuning

To fine-tune a model on a specific dataset:

```bash
python -m src.finetune \
    --model ViT-B-32 \
    --train_dataset Cars \
    --epochs 35 \
    --lr 1e-5 \
    --batch_size 128 \
    --data_location /path/to/data \
    --save checkpoints/ViT-B-32
```

This creates:
- `checkpoints/ViT-B-32/Cars/zeroshot.pt`
- `checkpoints/ViT-B-32/Cars/finetuned.pt`

### Running Evaluation

Evaluation is automatically triggered after fine-tuning [src/finetune.py:111](), or can be run independently through the evaluation module. To specify evaluation datasets, use the `--eval_datasets` argument with the evaluation system.

**Sources:** [src/finetune.py:120-149]()

## Performance Metrics

The evaluation system computes and reports:

| Metric | Calculation | Output |
|--------|-------------|--------|
| **Top-1 Accuracy** | `correct / total` [src/eval.py:47]() | Primary metric for classification |
| **Per-Dataset Metrics** | Stored with key `{dataset}:top1` [src/eval.py:68]() | Enables cross-dataset comparison |
| **Additional Metrics** | F1, worst-case, PM0 [src/eval.py:66-67]() | Dataset-specific performance indicators |

Results are:
- Printed to console during evaluation [src/eval.py:50](), [src/eval.py:64-67]()
- Aggregated into a dictionary [src/eval.py:57-68]()
- Saved to results database if specified [src/eval.py:74-75]()

**Sources:** [src/eval.py:47-80]()

---

# Page: Fine-tuning Models

# Fine-tuning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/registry.py](src/datasets/registry.py)
- [src/finetune.py](src/finetune.py)
- [src/modeling.py](src/modeling.py)

</details>



## Purpose and Scope

This document describes the fine-tuning pipeline that creates task vectors by training pretrained vision models on specific downstream tasks. Fine-tuning is the essential first step in the task arithmetic workflow: it produces the finetuned model checkpoints that, when subtracted from pretrained checkpoints, yield task vectors.

For information about using the resulting checkpoints to create task vectors, see [Creating Task Vectors from Checkpoints](#7.1). For details on the task vector concept itself, see [What are Task Vectors?](#3.1). For evaluation of finetuned or modified models, see [Evaluation Pipeline](#6.2).

**Sources:** [src/finetune.py:1-150](), [README.md]()

---

## Fine-tuning Pipeline Overview

The fine-tuning process transforms a pretrained vision encoder into a task-specific model by training on a target dataset. The pipeline is implemented in the `finetune()` function at [src/finetune.py:18-117]() and consists of five main stages:

1. **Model Construction**: Load pretrained `ImageEncoder` and attach task-specific `ClassificationHead`
2. **Dataset Preparation**: Retrieve dataset via registry system
3. **Training Loop**: Optimize model parameters with AdamW and cosine learning rate schedule
4. **Checkpoint Persistence**: Save both zeroshot (epoch 0) and finetuned (final epoch) models
5. **Evaluation**: Assess performance on target dataset

```mermaid
flowchart TB
    Args["parse_arguments()"]
    Check["Check existing checkpoints<br/>[finetune.py:23-27]"]
    LoadEncoder["Load ImageEncoder<br/>[finetune.py:30-34]"]
    GetHead["get_classification_head()<br/>[finetune.py:36]"]
    BuildClassifier["ImageClassifier<br/>(encoder + head)<br/>[finetune.py:38]"]
    FreezeHead["freeze_head()<br/>[finetune.py:40]"]
    GetDataset["get_dataset()<br/>[finetune.py:45-50]"]
    SaveZeroshot["Save zeroshot.pt<br/>[finetune.py:68-71]"]
    TrainLoop["Training Loop<br/>(epochs × batches)<br/>[finetune.py:73-107]"]
    Evaluate["evaluate()<br/>[finetune.py:111]"]
    SaveFinetuned["Save finetuned.pt<br/>[finetune.py:113-117]"]
    Return["Return (zs_path, ft_path)"]
    
    Args --> Check
    Check -->|"Checkpoints exist"| Return
    Check -->|"Need to train"| LoadEncoder
    LoadEncoder --> GetHead
    GetHead --> BuildClassifier
    BuildClassifier --> FreezeHead
    FreezeHead --> GetDataset
    GetDataset --> SaveZeroshot
    SaveZeroshot --> TrainLoop
    TrainLoop --> Evaluate
    Evaluate --> SaveFinetuned
    SaveFinetuned --> Return
```

**Diagram: Fine-tuning Pipeline Execution Flow**

The function returns paths to both checkpoints: `(zeroshot_path, finetuned_path)`. These checkpoint pairs are the input for `TaskVector` construction.

**Sources:** [src/finetune.py:18-117]()

---

## Model Initialization

### ImageEncoder Construction

The pretrained vision encoder is loaded from OpenCLIP model zoo via the `ImageEncoder` class [src/modeling.py:8-48]():

```python
# Initialization logic at finetune.py:30-34
if args.load is not None and args.load.endswith('pt'):
    image_encoder = ImageEncoder.load(args.load)
else:
    image_encoder = ImageEncoder(args, keep_lang=False)
```

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `args.model` | Model architecture name (e.g., `'ViT-B-32'`, `'ViT-L-14'`) | Required |
| `args.openclip_cachedir` | Cache directory for downloaded weights | System default |
| `keep_lang=False` | Whether to retain text transformer | `False` (removes text encoder) |

The `ImageEncoder.__init__()` method [src/modeling.py:9-24]() calls `open_clip.create_model_and_transforms()` to instantiate the model and preprocessing functions. Setting `keep_lang=False` deletes the text transformer to save memory since fine-tuning only requires the vision encoder.

### Classification Head Construction

A task-specific classification head is built using `get_classification_head()` [src/heads.py]():

```python
classification_head = get_classification_head(args, train_dataset)
```

This function:
1. Retrieves dataset-specific text templates from [src/datasets/templates.py]()
2. Encodes class names as text embeddings using the text encoder
3. Constructs a `ClassificationHead` [src/modeling.py:52-80]() with these embeddings as weights

The resulting linear layer maps image features to class logits using the CLIP-style zero-shot weights as initialization.

### ImageClassifier Assembly

The encoder and head are combined into an `ImageClassifier` [src/modeling.py:82-110]():

```python
model = ImageClassifier(image_encoder, classification_head)
model.freeze_head()
```

The `freeze_head()` call [src/modeling.py:91-93]() sets `requires_grad=False` on the classification head parameters, ensuring only the image encoder is fine-tuned. This is critical for task vector creation: the head weights remain identical between zeroshot and finetuned checkpoints, so the task vector captures only vision encoder changes.

**Sources:** [src/finetune.py:30-40](), [src/modeling.py:8-110](), [src/heads.py]()

---

## Training Loop Implementation

### Training Configuration

The training loop [src/finetune.py:73-107]() uses the following components:

| Component | Implementation | Configuration |
|-----------|----------------|---------------|
| **Optimizer** | `torch.optim.AdamW` | `lr=args.lr`, `weight_decay=args.wd` |
| **Scheduler** | `cosine_lr()` [src/utils.py]() | Warmup + cosine decay |
| **Loss Function** | `CrossEntropyLoss` or `LabelSmoothing` | Controlled by `args.ls` |
| **Gradient Clipping** | `clip_grad_norm_` | Max norm = 1.0 |
| **Multi-GPU** | `torch.nn.DataParallel` | Automatic across available GPUs |

```python
# Configuration at finetune.py:57-65
if args.ls > 0:
    loss_fn = LabelSmoothing(args.ls)
else:
    loss_fn = torch.nn.CrossEntropyLoss()

params = [p for p in model.parameters() if p.requires_grad]
optimizer = torch.optim.AdamW(params, lr=args.lr, weight_decay=args.wd)
scheduler = cosine_lr(optimizer, args.lr, args.warmup_length, args.epochs * num_batches)
```

### Training Iteration

Each training step [src/finetune.py:79-107]() performs:

```mermaid
flowchart LR
    Batch["Load batch<br/>from train_loader"]
    Dict["maybe_dictionarize()<br/>[common.py]"]
    ToDevice["Move to CUDA"]
    Forward["model(inputs)<br/>→ logits"]
    Loss["loss_fn(logits, labels)"]
    Backward["loss.backward()"]
    Clip["clip_grad_norm_<br/>(max=1.0)"]
    Step["optimizer.step()"]
    Schedule["scheduler(step)"]
    
    Batch --> Dict
    Dict --> ToDevice
    ToDevice --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Clip
    Clip --> Step
    Schedule --> Step
```

**Diagram: Single Training Iteration Flow**

The `maybe_dictionarize()` helper [src/datasets/common.py]() normalizes batch format to ensure `batch['images']` and `batch['labels']` keys exist regardless of dataset implementation.

**Sources:** [src/finetune.py:73-107](), [src/datasets/common.py]()

---

## Checkpoint Management

### Zeroshot Checkpoint

The **zeroshot checkpoint** is saved before training begins [src/finetune.py:67-71]():

```python
if args.save is not None:
    os.makedirs(ckpdir, exist_ok=True)
    model_path = os.path.join(ckpdir, f'zeroshot.pt')
    model.module.image_encoder.save(model_path)
```

This checkpoint captures the pretrained model state. When combined with the finetuned checkpoint, it forms the basis for task vector computation:

```
TaskVector = Finetuned Weights - Zeroshot Weights
```

**Important:** Only the `ImageEncoder` is saved, not the full `ImageClassifier`. This is because:
1. Classification heads are dataset-specific and reconstructable via `get_classification_head()`
2. Task vectors operate only on encoder weights
3. Reduces checkpoint size significantly

### Finetuned Checkpoint

The **finetuned checkpoint** is saved after training completes [src/finetune.py:113-117]():

```python
if args.save is not None:
    zs_path = os.path.join(ckpdir, 'zeroshot.pt')  
    ft_path = os.path.join(ckpdir, 'finetuned.pt')
    image_encoder.save(ft_path)
    return zs_path, ft_path
```

### Checkpoint Organization

Checkpoints are organized by dataset name in the save directory:

```
{args.save}/
├── {train_dataset}/
│   ├── zeroshot.pt          # Pretrained encoder
│   ├── finetuned.pt         # Finetuned encoder
│   └── checkpoint_{epoch}.pt # Optional intermediate checkpoints
```

The directory structure at [src/finetune.py:20]() is:
```python
ckpdir = os.path.join(args.save, train_dataset)
```

### Checkpoint Reuse

The pipeline checks for existing checkpoints [src/finetune.py:22-27]() to avoid redundant computation:

```python
zs_path = os.path.join(args.save, train_dataset, 'checkpoint_0.pt')  
ft_path = os.path.join(args.save, train_dataset, f'checkpoint_{args.epochs}.pt')
if os.path.exists(zs_path) and os.path.exists(ft_path):
    print(f'Skipping fine-tuning because {ft_path} exists.')
    return zs_path, ft_path
```

**Sources:** [src/finetune.py:22-27](), [src/finetune.py:67-71](), [src/finetune.py:113-117](), [src/modeling.py:33-35]()

---

## Hyperparameters and Configuration

### Command-Line Arguments

Fine-tuning is configured via `parse_arguments()` [src/args.py](). Key parameters:

| Argument | Purpose | Typical Values |
|----------|---------|----------------|
| `--model` | OpenCLIP model name | `'ViT-B-32'`, `'ViT-B-16'`, `'ViT-L-14'` |
| `--train-dataset` | Dataset name for fine-tuning | `'Cars'`, `'MNIST'`, `'DTD'`, etc. |
| `--epochs` | Number of training epochs | Dataset-dependent (see below) |
| `--lr` | Learning rate | `1e-5` (typical) |
| `--wd` | Weight decay | Default from args.py |
| `--batch-size` | Batch size | `128` (typical) |
| `--ls` | Label smoothing coefficient | `0.0` (disabled by default) |
| `--warmup-length` | LR warmup steps | Default from args.py |
| `--save` | Checkpoint save directory | `'checkpoints/{model}'` |
| `--data-location` | Root directory for datasets | System-specific |

### Dataset-Specific Epochs

The example at [src/finetune.py:120-149]() demonstrates recommended epochs per dataset:

```python
epochs = {
    'Cars': 35,
    'DTD': 76,
    'EuroSAT': 12,
    'GTSRB': 11,
    'MNIST': 5,
    'RESISC45': 15,
    'SUN397': 14,
    'SVHN': 4,
    'ImageNet': 4
}
```

These values are empirically determined to achieve good task-specific performance without overfitting. Smaller datasets (MNIST, SVHN) require fewer epochs, while fine-grained classification tasks (DTD, Cars) benefit from extended training.

### Validation Split Usage

The example code uses `'Val'` suffix [src/finetune.py:145]():

```python
args.train_dataset = dataset + 'Val'
```

This triggers the dataset registry's train/validation split logic [src/datasets/registry.py:84-93](), creating a held-out validation set from the training data. The `split_train_into_train_val()` function [src/datasets/registry.py:36-80]() allocates `val_fraction` (default 10%) of training data for validation, up to `max_val_samples` (default 5000).

**Sources:** [src/finetune.py:120-149](), [src/args.py](), [src/datasets/registry.py:36-93]()

---

## Integration with Task Vector Workflow

The fine-tuning process is the first step in creating task vectors. The complete workflow:

```mermaid
graph TB
    subgraph "1. Fine-tuning (this page)"
        FT_Start["finetune(args)"]
        FT_Train["Train on dataset"]
        FT_Save["Save zeroshot.pt<br/>and finetuned.pt"]
    end
    
    subgraph "2. Task Vector Creation (page 7.1)"
        TV_Init["TaskVector(<br/>pretrained_ckpt,<br/>finetuned_ckpt)"]
        TV_Compute["Compute weight<br/>differences"]
    end
    
    subgraph "3. Task Arithmetic (page 3.3)"
        TV_Ops["Negation, addition,<br/>aggregation, analogy"]
    end
    
    subgraph "4. Model Modification (page 3.2)"
        TV_Apply["task_vector.apply_to(<br/>pretrained_model,<br/>scaling_coef)"]
    end
    
    subgraph "5. Evaluation (page 6.2)"
        Eval["evaluate(modified_model)"]
    end
    
    FT_Start --> FT_Train
    FT_Train --> FT_Save
    FT_Save --> TV_Init
    TV_Init --> TV_Compute
    TV_Compute --> TV_Ops
    TV_Ops --> TV_Apply
    TV_Apply --> Eval
```

**Diagram: Fine-tuning in Context of Task Vector Pipeline**

The checkpoint pair `(zeroshot.pt, finetuned.pt)` output by `finetune()` serves as input to `TaskVector.__init__()` [src/task_vectors.py](). Multiple finetuned models on different tasks can be combined using task arithmetic to create multi-task or modified models without additional training.

**Sources:** [src/finetune.py:18-117](), [src/task_vectors.py](), [README.md]()

---

## Example Usage

### Basic Fine-tuning

```python
from src.args import parse_arguments
from src.finetune import finetune

# Configure fine-tuning
args = parse_arguments()
args.model = 'ViT-B-32'
args.train_dataset = 'MNISTVal'
args.epochs = 5
args.lr = 1e-5
args.batch_size = 128
args.save = 'checkpoints/ViT-B-32'
args.data_location = '/path/to/datasets'

# Run fine-tuning
zs_path, ft_path = finetune(args)
# Returns: ('checkpoints/ViT-B-32/MNISTVal/zeroshot.pt',
#           'checkpoints/ViT-B-32/MNISTVal/finetuned.pt')
```

### Batch Fine-tuning Multiple Datasets

The script at [src/finetune.py:120-149]() demonstrates batch processing:

```python
if __name__ == '__main__':
    data_location = '<your_data_location>'
    models = ['ViT-B-32', 'ViT-B-16', 'ViT-L-14']
    datasets = ['Cars', 'DTD', 'EuroSAT', 'GTSRB', 'MNIST', 
                'RESISC45', 'SUN397', 'SVHN']
    epochs = {
        'Cars': 35, 'DTD': 76, 'EuroSAT': 12, 'GTSRB': 11,
        'MNIST': 5, 'RESISC45': 15, 'SUN397': 14, 'SVHN': 4
    }

    for model in models:
        for dataset in datasets:
            args = parse_arguments()
            args.lr = 1e-5
            args.epochs = epochs[dataset]
            args.data_location = data_location
            args.train_dataset = dataset + 'Val'
            args.batch_size = 128
            args.model = model
            args.save = f'checkpoints/{model}'
            finetune(args)
```

This script fine-tunes three model architectures on eight datasets, creating 24 checkpoint pairs for subsequent task vector experiments.

### Custom Dataset Fine-tuning

To fine-tune on a custom dataset (see [Adding Custom Datasets](#8.3) for dataset implementation):

```python
args = parse_arguments()
args.model = 'ViT-L-14'
args.train_dataset = 'CustomDatasetVal'  # Must be registered in registry
args.epochs = 20
args.lr = 1e-5
args.warmup_length = 500
args.batch_size = 64
args.save = 'checkpoints/ViT-L-14'

zs_path, ft_path = finetune(args)
```

**Sources:** [src/finetune.py:120-149]()

---

## Performance Considerations

### Multi-GPU Training

The pipeline automatically uses `torch.nn.DataParallel` [src/finetune.py:53-55]() to distribute training across available GPUs:

```python
devices = list(range(torch.cuda.device_count()))
print('Using devices', devices)
model = torch.nn.DataParallel(model, device_ids=devices)
```

When accessing the encoder for saving, use `model.module.image_encoder` [src/finetune.py:71]() to unwrap the DataParallel container.

### Memory Optimization

To reduce memory usage:
1. **Remove text transformer**: `ImageEncoder(args, keep_lang=False)` [src/modeling.py:23-24]() deletes unused components
2. **Lower batch size**: Adjust `--batch-size` based on GPU memory
3. **Save encoder only**: Only `ImageEncoder` is persisted, not full classifier

### Training Time

Typical training times (single GPU, approximate):

| Dataset | Samples | Epochs | Model | Time |
|---------|---------|--------|-------|------|
| MNIST | ~60K | 5 | ViT-B-32 | 5-10 min |
| CIFAR-10 | 50K | 10 | ViT-B-32 | 15-20 min |
| DTD | ~5K | 76 | ViT-B-32 | 20-30 min |
| Cars | ~8K | 35 | ViT-B-32 | 30-40 min |
| ImageNet | ~1.2M | 4 | ViT-B-32 | 4-6 hours |

Larger models (ViT-L-14) require approximately 2-3× the training time of ViT-B-32.

**Sources:** [src/finetune.py:53-55](), [src/modeling.py:23-24]()

---

# Page: Evaluation Pipeline

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/registry.py](src/datasets/registry.py)
- [src/eval.py](src/eval.py)
- [src/modeling.py](src/modeling.py)

</details>



## Purpose and Scope

The Evaluation Pipeline is responsible for measuring model performance across one or more datasets. It provides the infrastructure to evaluate image classifiers, including models modified by task vectors, and persist accuracy metrics to a results database. This system coordinates dataset loading, model inference, metric computation, and results storage.

For information about creating models through fine-tuning, see [Fine-tuning Models](#6.1). For details on dataset management, see [Dataset Management](#5). For information about the model architecture being evaluated, see [Model Architecture](#4).

## Overview

The evaluation pipeline is implemented in [src/eval.py:1-80]() and provides two primary functions:
- `eval_single_dataset()` - Evaluates a model on a single dataset
- `evaluate()` - Orchestrates evaluation across multiple datasets and persists results

The pipeline integrates with the dataset registry system, model architecture components, and configuration management to provide a unified evaluation interface. It is commonly used after fine-tuning to measure baseline performance, and after applying task vectors to measure the effects of task arithmetic operations.

**Sources:** [src/eval.py:1-80]()

## Core Evaluation Functions

### eval_single_dataset Function

```python
def eval_single_dataset(image_encoder, dataset_name, args):
```

The `eval_single_dataset` function [src/eval.py:16-52]() evaluates an image encoder on a single dataset and returns accuracy metrics.

| Parameter | Type | Description |
|-----------|------|-------------|
| `image_encoder` | `ImageEncoder` | The encoder to evaluate (potentially modified by task vectors) |
| `dataset_name` | `str` | Name of the dataset (must exist in registry) |
| `args` | `Namespace` | Configuration object containing batch_size, device, data_location, etc. |

**Process Flow:**

1. **Build Classification Head** [src/eval.py:17](): Creates a zero-shot classification head for the dataset using `get_classification_head(args, dataset_name)`
2. **Create Image Classifier** [src/eval.py:18](): Combines the encoder and head into an `ImageClassifier`
3. **Load Dataset** [src/eval.py:22-27](): Retrieves the dataset from the registry using `get_dataset()`
4. **Create Dataloader** [src/eval.py:28-29](): Wraps the dataset in a dataloader with appropriate batching
5. **Inference Loop** [src/eval.py:32-46](): Iterates through batches, computing predictions and accuracy
6. **Return Metrics** [src/eval.py:49](): Returns a dictionary with `top1` accuracy

The function operates in `torch.no_grad()` mode for efficiency and uses the model's validation preprocessing pipeline.

**Sources:** [src/eval.py:16-52](), [src/modeling.py:82-111]()

### evaluate Function

```python
def evaluate(image_encoder, args):
```

The `evaluate` function [src/eval.py:54-80]() orchestrates evaluation across multiple datasets and handles results persistence.

**Process Flow:**

1. **Check Evaluation Datasets** [src/eval.py:55-56](): Returns early if `args.eval_datasets` is None
2. **Initialize Info Dictionary** [src/eval.py:57](): Creates a dictionary from args to store all results
3. **Iterate Datasets** [src/eval.py:58-68](): For each dataset in `args.eval_datasets`:
   - Calls `eval_single_dataset()` to compute metrics
   - Prints results to console
   - Stores metrics in info dictionary with keys like `{dataset_name}:{metric_name}`
4. **Persist Results** [src/eval.py:70-76](): If `args.results_db` is specified, appends results as JSON to the database file
5. **Return Results** [src/eval.py:80](): Returns the complete info dictionary

The function supports evaluating on multiple datasets in a single call, making it efficient for measuring task vector effects across various evaluation benchmarks.

**Sources:** [src/eval.py:54-80]()

## Evaluation Workflow Diagram

```mermaid
flowchart TD
    subgraph "Input"
        IE["ImageEncoder<br/>(potentially modified by TaskVector)"]
        ARGS["args<br/>(Configuration)"]
        EVAL_DS["args.eval_datasets<br/>(List of dataset names)"]
    end
    
    subgraph "eval_single_dataset()"
        GET_HEAD["get_classification_head()<br/>src/heads.py"]
        BUILD_MODEL["ImageClassifier()<br/>src/modeling.py:82-111"]
        GET_DS["get_dataset()<br/>src/datasets/registry.py:83-100"]
        GET_DL["get_dataloader()<br/>src/datasets/common.py"]
        INFER["Inference Loop<br/>torch.no_grad()"]
        CALC["Calculate Accuracy<br/>correct / total"]
    end
    
    subgraph "evaluate()"
        LOOP["For each dataset_name"]
        CALL["Call eval_single_dataset()"]
        STORE["Store metrics in info dict<br/>{dataset_name}:{metric}"]
    end
    
    subgraph "Output"
        METRICS["Metrics Dictionary<br/>{'top1': accuracy}"]
        CONSOLE["Print to Console"]
        DB["Results Database<br/>JSON file (args.results_db)"]
    end
    
    IE --> BUILD_MODEL
    ARGS --> GET_HEAD
    ARGS --> GET_DS
    ARGS --> GET_DL
    EVAL_DS --> LOOP
    
    GET_HEAD --> BUILD_MODEL
    BUILD_MODEL --> GET_DS
    GET_DS --> GET_DL
    GET_DL --> INFER
    INFER --> CALC
    CALC --> METRICS
    
    LOOP --> CALL
    IE --> CALL
    ARGS --> CALL
    CALL --> STORE
    STORE --> CONSOLE
    STORE --> DB
    
    METRICS --> CALL
```

**Evaluation Data Flow**

This diagram shows how data flows through the evaluation pipeline. The `ImageEncoder` (which may have been modified by task vectors) is combined with dataset-specific classification heads to create `ImageClassifier` instances. These are then evaluated on each dataset, with results collected and persisted.

**Sources:** [src/eval.py:16-80](), [src/modeling.py:82-111](), [src/datasets/registry.py:83-100]()

## Detailed Inference Process

The inference loop in `eval_single_dataset` performs the following operations:

```mermaid
sequenceDiagram
    participant DL as "DataLoader"
    participant ESD as "eval_single_dataset"
    participant MODEL as "ImageClassifier"
    participant UTILS as "utils.get_logits()"
    participant METRICS as "Metrics Accumulator"
    
    ESD->>DL: "Iterate batches"
    loop "For each batch"
        DL->>ESD: "data (images, labels)"
        ESD->>ESD: "maybe_dictionarize(data)"
        ESD->>MODEL: "x = images.to(device)"
        MODEL->>MODEL: "features = image_encoder(x)"
        MODEL->>MODEL: "logits = classification_head(features)"
        MODEL->>UTILS: "get_logits(x, model)"
        UTILS->>ESD: "logits"
        ESD->>ESD: "pred = logits.argmax(dim=1)"
        ESD->>METRICS: "correct += pred.eq(y).sum()"
        ESD->>METRICS: "n += batch_size"
    end
    METRICS->>ESD: "top1 = correct / n"
    ESD->>ESD: "return {'top1': top1}"
```

**Inference Sequence**

This sequence diagram illustrates the batch-wise inference process. Data flows from the dataloader through the model to produce logits, which are compared against labels to accumulate accuracy statistics.

**Sources:** [src/eval.py:32-52](), [src/modeling.py:95-98](), [src/datasets/common.py:9]()

## Metrics and Results

### Computed Metrics

The primary metric computed by the evaluation pipeline is:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| `top1` | Top-1 accuracy | Number of correct predictions divided by total samples |

The metric is computed per-dataset and stored with the naming convention: `{dataset_name}:top1`.

### Results Format

Results are stored in two ways:

1. **Console Output** [src/eval.py:50, 64-68](): Human-readable format printed during evaluation
   ```
   Done evaluating on MNIST. Accuracy: 98.45%
   MNIST Top-1 accuracy: 0.9845
   ```

2. **Results Database** [src/eval.py:70-76](): JSON lines format appended to `args.results_db`
   ```json
   {
     "model": "ViT-B-32",
     "dataset": "MNIST",
     "MNIST:top1": 0.9845,
     "batch_size": 128,
     ...
   }
   ```

Each JSON record contains:
- All command-line arguments from `vars(args)`
- Metrics for each evaluated dataset as `{dataset_name}:{metric_name}` keys
- Full configuration for reproducibility

**Sources:** [src/eval.py:49-52, 63-76]()

## Integration with Model Components

### ImageEncoder Integration

The evaluation pipeline accepts an `ImageEncoder` [src/modeling.py:8-48]() as input, enabling evaluation of:
- Pretrained encoders (baseline zero-shot performance)
- Fine-tuned encoders (task-specific performance)
- Task vector-modified encoders (arithmetic operation results)

The encoder's `val_preprocess` attribute [src/modeling.py:18-19, 89]() is used to ensure proper image preprocessing during evaluation.

### Classification Head Creation

For each dataset, the pipeline creates a zero-shot classification head [src/eval.py:17]() using:
```python
classification_head = get_classification_head(args, dataset_name)
```

This head is built from text embeddings of class names using dataset-specific templates. The head is specific to each dataset's classes but uses the encoder's feature space. See [Classification Heads](#4.2) for details on head construction.

### Dataset Loading

The pipeline uses the dataset registry [src/eval.py:22-27]() to load evaluation datasets:
```python
dataset = get_dataset(
    dataset_name,
    model.val_preprocess,
    location=args.data_location,
    batch_size=args.batch_size
)
```

The registry provides standardized access to 12+ datasets. See [Dataset Registry](#5.1) for details.

**Sources:** [src/eval.py:16-30](), [src/modeling.py:8-48, 82-98](), [src/datasets/registry.py:83-100]()

## Code Organization and Key Symbols

```mermaid
graph TB
    subgraph "src/eval.py"
        EVAL_SD["eval_single_dataset()<br/>Line 16-52"]
        EVAL["evaluate()<br/>Line 54-80"]
    end
    
    subgraph "src/modeling.py"
        IMG_ENC["ImageEncoder<br/>Line 8-48"]
        CLASS_HEAD["ClassificationHead<br/>Line 52-79"]
        IMG_CLASS["ImageClassifier<br/>Line 82-111"]
    end
    
    subgraph "src/heads.py"
        GET_HEAD["get_classification_head()<br/>Returns ClassificationHead"]
    end
    
    subgraph "src/datasets/registry.py"
        GET_DS["get_dataset()<br/>Line 83-100"]
    end
    
    subgraph "src/datasets/common.py"
        GET_DL["get_dataloader()<br/>Returns DataLoader"]
        MAYBE_DICT["maybe_dictionarize()<br/>Line 9"]
    end
    
    subgraph "src/utils.py"
        GET_LOGITS["get_logits()<br/>Model inference wrapper"]
    end
    
    EVAL --> EVAL_SD
    EVAL_SD --> GET_HEAD
    EVAL_SD --> IMG_CLASS
    EVAL_SD --> GET_DS
    EVAL_SD --> GET_DL
    EVAL_SD --> MAYBE_DICT
    EVAL_SD --> GET_LOGITS
    
    GET_HEAD --> CLASS_HEAD
    IMG_CLASS --> IMG_ENC
    IMG_CLASS --> CLASS_HEAD
    GET_DS --> GET_DL
```

**Module Dependencies**

This diagram shows the key functions and classes involved in evaluation and their dependencies. The `eval_single_dataset` function coordinates multiple components to perform evaluation, while `evaluate` provides the multi-dataset orchestration layer.

**Sources:** [src/eval.py:1-80](), [src/modeling.py:1-143](), [src/datasets/registry.py:83-100]()

## Common Usage Patterns

### Evaluating a Pretrained Model

```python
# After loading args with parse_arguments()
image_encoder = ImageEncoder(args)
results = evaluate(image_encoder, args)
```

### Evaluating After Task Vector Application

```python
# After creating and applying a task vector
task_vector = TaskVector(pretrained_checkpoint, finetuned_checkpoint)
modified_encoder = task_vector.apply_to(pretrained_encoder, scaling_coef=0.8)
results = evaluate(modified_encoder, args)
```

### Single Dataset Evaluation

```python
# Evaluate on just one dataset
metrics = eval_single_dataset(image_encoder, 'MNIST', args)
print(f"Accuracy: {metrics['top1']:.4f}")
```

### Configuration Requirements

The evaluation functions require specific arguments to be set:

| Argument | Purpose | Example |
|----------|---------|---------|
| `args.eval_datasets` | List of datasets to evaluate | `['MNIST', 'CIFAR10', 'Cars']` |
| `args.data_location` | Root directory for datasets | `'./data'` |
| `args.batch_size` | Batch size for inference | `128` |
| `args.device` | Computation device | `'cuda'` or `'cpu'` |
| `args.results_db` | Path to results JSON file | `'./results/exp1.jsonl'` |
| `args.model` | Model architecture name | `'ViT-B-32'` |

See [Configuration and Command-Line Arguments](#2.2) for complete argument documentation.

**Sources:** [src/eval.py:16-80]()

## Performance Considerations

### Batch Processing

The evaluation pipeline processes images in batches [src/eval.py:34-46]() for computational efficiency. Batch size is configurable via `args.batch_size` and affects:
- GPU memory usage
- Inference throughput
- Evaluation time

### No Gradient Computation

Evaluation operates in `torch.no_grad()` context [src/eval.py:32]() to:
- Disable autograd engine
- Reduce memory consumption
- Improve inference speed

### Feature Caching

While not implemented in the core evaluation functions, the system supports feature caching through the dataloader mechanism. When features are pre-cached, evaluation bypasses the encoder entirely. See [Feature Caching and Optimization](#8.1) for details.

**Sources:** [src/eval.py:32-46](), [src/datasets/common.py:9]()

---

# Page: Usage Examples and Workflows

# Usage Examples and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/finetune.py](src/finetune.py)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page provides practical examples and common workflows for using task vectors to edit model behavior. It demonstrates the end-to-end process from fine-tuning models to applying task arithmetic operations and evaluating results. Each workflow pattern shows concrete code usage, configuration requirements, and expected file structures.

For detailed implementation of specific operations, see:
- Creating task vectors: [7.1](#7.1)
- Task vector negation: [7.2](#7.2)  
- Multi-task learning: [7.3](#7.3)
- Task analogies: [7.4](#7.4)

For core concepts and theory, see [Core Concepts: Task Vectors and Task Arithmetic](#3).

---

## End-to-End Workflow Overview

The typical workflow for editing models with task vectors follows five sequential phases: configuration, fine-tuning, task vector creation, arithmetic operations, and evaluation.

**Diagram: Complete Task Vector Workflow Pipeline**

```mermaid
graph TB
    subgraph "Phase 1: Configuration"
        Args["parse_arguments()<br/>src/args.py"]
        Config["Configuration Object<br/>model, dataset, lr, epochs"]
    end
    
    subgraph "Phase 2: Fine-tuning"
        Finetune["finetune(args)<br/>src/finetune.py:18-118"]
        GetDataset["get_dataset(name)<br/>src/datasets/registry.py"]
        BuildModel["ImageClassifier()<br/>src/modeling.py"]
        TrainLoop["Training Loop<br/>optimizer, scheduler"]
    end
    
    subgraph "Phase 3: Checkpoints"
        ZSCheckpoint["zeroshot.pt<br/>(before training)"]
        FTCheckpoint["finetuned.pt<br/>(after training)"]
    end
    
    subgraph "Phase 4: Task Vector Creation"
        TVInit["TaskVector(pretrained, finetuned)<br/>src/task_vectors.py:5-23"]
        TVObject["TaskVector.vector<br/>weight differences"]
    end
    
    subgraph "Phase 5: Arithmetic Operations"
        Negate["__neg__()<br/>src/task_vectors.py:41-47"]
        Add["__add__(other)<br/>src/task_vectors.py:25-34"]
        Sum["sum(task_vectors)"]
        Analogy["tv_C + tv_B - tv_A"]
    end
    
    subgraph "Phase 6: Application"
        Apply["apply_to(checkpoint, scaling_coef)<br/>src/task_vectors.py:49-61"]
        ModifiedModel["Modified ImageEncoder"]
    end
    
    subgraph "Phase 7: Evaluation"
        EvalFunc["eval_single_dataset(encoder, dataset, args)<br/>src/eval.py"]
        Metrics["Accuracy Results"]
    end
    
    Args --> Config
    Config --> Finetune
    Finetune --> GetDataset
    Finetune --> BuildModel
    BuildModel --> TrainLoop
    TrainLoop --> ZSCheckpoint
    TrainLoop --> FTCheckpoint
    
    ZSCheckpoint --> TVInit
    FTCheckpoint --> TVInit
    TVInit --> TVObject
    
    TVObject --> Negate
    TVObject --> Add
    TVObject --> Sum
    TVObject --> Analogy
    
    Negate --> Apply
    Add --> Apply
    Sum --> Apply
    Analogy --> Apply
    
    ZSCheckpoint -.base model.-> Apply
    Apply --> ModifiedModel
    ModifiedModel --> EvalFunc
    EvalFunc --> Metrics
```

**Sources:** [README.md:34-136](), [src/task_vectors.py:4-62](), [src/finetune.py:18-118]()

---

## Common Workflow Patterns

### Pattern 1: Basic Task Vector Creation and Application

The most fundamental workflow involves fine-tuning a model, creating a task vector, and applying it to modify behavior.

**Diagram: Basic Task Vector Creation Workflow**

```mermaid
sequenceDiagram
    participant User
    participant finetune as "finetune(args)"
    participant ImageClassifier as "ImageClassifier"
    participant Checkpoints as "Checkpoint Files"
    participant TaskVector as "TaskVector"
    participant apply_to as "apply_to()"
    participant eval as "eval_single_dataset()"
    
    User->>finetune: "Configure: model, dataset, epochs"
    finetune->>ImageClassifier: "Build model with ImageEncoder + ClassificationHead"
    finetune->>finetune: "Training loop"
    finetune->>Checkpoints: "Save zeroshot.pt (epoch 0)"
    finetune->>Checkpoints: "Save finetuned.pt (final epoch)"
    
    User->>TaskVector: "TaskVector(zeroshot.pt, finetuned.pt)"
    TaskVector->>TaskVector: "Compute weight differences"
    TaskVector-->>User: "task_vector object"
    
    User->>apply_to: "task_vector.apply_to(zeroshot.pt, scaling_coef)"
    apply_to-->>User: "modified_encoder"
    
    User->>eval: "eval_single_dataset(modified_encoder, dataset, args)"
    eval-->>User: "accuracy metrics"
```

**File Structure:**
```
checkpoints/
└── ViT-L-14/
    ├── zeroshot.pt              # Pretrained checkpoint
    └── MNIST/
        ├── zeroshot.pt          # Same as parent (saved before training)
        └── finetuned.pt         # After fine-tuning on MNIST
```

**Code Example Reference:**

The complete workflow is demonstrated in [README.md:76-104]():

1. **Configuration:** Set up paths and model parameters
2. **Fine-tuning:** Run `finetune()` to create checkpoints (see [src/finetune.py:18-118]())
3. **Task Vector Creation:** Initialize `TaskVector` with checkpoint pair (see [src/task_vectors.py:5-23]())
4. **Application:** Call `apply_to()` with scaling coefficient (see [src/task_vectors.py:49-61]())
5. **Evaluation:** Use `eval_single_dataset()` to measure performance

**Sources:** [README.md:76-104](), [src/task_vectors.py:5-61](), [src/finetune.py:18-118]()

---

### Pattern 2: Model Editing via Arithmetic Operations

Task vectors can be negated, added, or combined through analogy operations to edit model behavior in specific ways.

**Diagram: Arithmetic Operations Decision Tree**

```mermaid
graph TB
    Start["Task Vector Created"]
    
    Question1{"What operation?"}
    
    Negate["Negation Operation<br/>-task_vector"]
    NegateEffect["Degrades performance<br/>on target task"]
    
    Add["Addition Operation<br/>tv_A + tv_B"]
    AddEffect["Improves performance<br/>on both tasks"]
    
    Sum["Summation Operation<br/>sum(task_vectors)"]
    SumEffect["Multi-task learning<br/>on N tasks"]
    
    Analogy["Analogy Operation<br/>tv_C + tv_B - tv_A"]
    AnalogyEffect["Transfer knowledge<br/>A:B :: C:D"]
    
    Apply["apply_to(pretrained, scaling_coef)"]
    
    Start --> Question1
    
    Question1 -->|"Degrade task"| Negate
    Question1 -->|"Combine 2 tasks"| Add
    Question1 -->|"Combine N tasks"| Sum
    Question1 -->|"Task relationship"| Analogy
    
    Negate --> NegateEffect
    Add --> AddEffect
    Sum --> SumEffect
    Analogy --> AnalogyEffect
    
    NegateEffect --> Apply
    AddEffect --> Apply
    SumEffect --> Apply
    AnalogyEffect --> Apply
```

**Operation Details:**

| Operation | Code Syntax | Implementation | Use Case |
|-----------|-------------|----------------|----------|
| **Negation** | `-task_vector` | [src/task_vectors.py:41-47]() | Degrade performance on specific task |
| **Addition** | `tv_A + tv_B` | [src/task_vectors.py:25-34]() | Combine two tasks |
| **Summation** | `sum([tv_1, ..., tv_N])` | Uses `__add__` and `__radd__` [src/task_vectors.py:36-39]() | Multi-task learning |
| **Analogy** | `tv_C + tv_B - tv_A` | Combination of `__add__` and `__neg__` | Transfer relationships between tasks |

**Sources:** [src/task_vectors.py:25-47](), [README.md:45-66]()

---

### Pattern 3: Multi-Dataset Evaluation Workflow

After applying task vectors, models are typically evaluated across multiple datasets to measure both target task performance and control task preservation.

**Diagram: Evaluation Strategy**

```mermaid
graph LR
    subgraph "Modified Model"
        Encoder["Modified ImageEncoder<br/>with task vector applied"]
    end
    
    subgraph "Target Datasets"
        Target1["MNIST<br/>eval_single_dataset()"]
        Target2["RESISC45<br/>eval_single_dataset()"]
    end
    
    subgraph "Control Datasets"
        Control1["ImageNet<br/>eval_single_dataset()"]
        Control2["Cars<br/>eval_single_dataset()"]
        Control3["DTD<br/>eval_single_dataset()"]
    end
    
    subgraph "Results"
        Metrics["Accuracy Metrics<br/>JSON Results"]
    end
    
    Encoder --> Target1
    Encoder --> Target2
    Encoder --> Control1
    Encoder --> Control2
    Encoder --> Control3
    
    Target1 --> Metrics
    Target2 --> Metrics
    Control1 --> Metrics
    Control2 --> Metrics
    Control3 --> Metrics
```

**Evaluation Pattern:**

```python
# Pattern shown in README.md:101-103 and README.md:133-136
# Evaluate on target task
eval_single_dataset(image_encoder, 'MNIST', args)

# Evaluate on control task (should remain largely unaffected)
eval_single_dataset(image_encoder, 'ImageNet', args)

# For multi-task, evaluate on all target tasks
for dataset in ['MNIST', 'RESISC45']:
    eval_single_dataset(image_encoder, dataset, args)
```

**Sources:** [README.md:101-103](), [README.md:133-136]()

---

## Configuration Requirements

### Minimum Configuration

All workflows require these configuration parameters, typically set through command-line arguments:

| Parameter | Purpose | Example Value | Set In |
|-----------|---------|---------------|--------|
| `args.data_location` | Path to datasets | `/path/to/data` | [README.md:88]() |
| `args.model` | Model architecture | `ViT-L-14` | [README.md:89]() |
| `args.save` | Checkpoint directory | `checkpoints/ViT-L-14` | [README.md:90]() |

**Sources:** [README.md:84-90](), [README.md:116-121]()

---

### Fine-tuning Configuration

When creating task vectors through fine-tuning, additional parameters control the training process:

| Parameter | Purpose | Default/Example | Referenced In |
|-----------|---------|-----------------|---------------|
| `args.train_dataset` | Dataset to fine-tune on | `MNIST`, `Cars`, etc. | [src/finetune.py:19]() |
| `args.lr` | Learning rate | `1e-5` | [src/finetune.py:63]() |
| `args.epochs` | Training epochs | Varies by dataset | [src/finetune.py:73]() |
| `args.batch_size` | Batch size | `128` | [src/finetune.py:49]() |
| `args.wd` | Weight decay | Default in optimizer | [src/finetune.py:63]() |
| `args.warmup_length` | Warmup steps | For scheduler | [src/finetune.py:65]() |
| `args.ls` | Label smoothing | `> 0` to enable | [src/finetune.py:57-60]() |

**Example configuration from [src/finetune.py:121-149]():**

```python
# Dataset-specific epoch counts
epochs = {
    'Cars': 35,
    'DTD': 76,
    'EuroSAT': 12,
    'GTSRB': 11,
    'MNIST': 5,
    'RESISC45': 15,
    'SUN397': 14,
    'SVHN': 4,
}
```

**Sources:** [src/finetune.py:18-149]()

---

## Checkpoint Management

### Checkpoint Naming Conventions

The codebase uses specific naming patterns for checkpoints:

| Checkpoint Type | Filename | When Created | Purpose |
|----------------|----------|--------------|---------|
| Pretrained | `zeroshot.pt` | Before any fine-tuning | Base model for task vectors |
| Fine-tuned | `finetuned.pt` | After training completes | Task-specific model |
| Epoch checkpoint | `checkpoint_{epoch}.pt` | During training | Intermediate states |

**Directory Structure:**

```
checkpoints/
└── {model}/                    # e.g., ViT-L-14
    ├── zeroshot.pt            # Pretrained (global)
    └── {dataset}/             # e.g., MNIST
        ├── zeroshot.pt        # Copy saved at epoch 0
        ├── checkpoint_0.pt    # Same as zeroshot.pt
        ├── checkpoint_{N}.pt  # Final checkpoint
        └── finetuned.pt       # Final model (same as checkpoint_{N})
```

**Checkpoint Saving Logic:**

[src/finetune.py:67-71]() saves the zero-shot checkpoint before training:
```python
model_path = os.path.join(ckpdir, f'zeroshot.pt')
model.module.image_encoder.save(model_path)
```

[src/finetune.py:113-117]() saves the fine-tuned checkpoint after training:
```python
ft_path = os.path.join(ckpdir, 'finetuned.pt')
image_encoder.save(ft_path)
```

**Sources:** [src/finetune.py:20-27](), [src/finetune.py:67-71](), [src/finetune.py:113-117]()

---

## Task Vector File Operations

### Loading and Creating Task Vectors

Task vectors are created from checkpoint pairs and stored as state dictionaries:

**Diagram: TaskVector Initialization Process**

```mermaid
graph TB
    subgraph "Input Checkpoints"
        Pretrained["pretrained_checkpoint<br/>(path string)"]
        Finetuned["finetuned_checkpoint<br/>(path string)"]
    end
    
    subgraph "TaskVector.__init__()"
        LoadPretrained["torch.load(pretrained_checkpoint)"]
        LoadFinetuned["torch.load(finetuned_checkpoint)"]
        GetStateDict1["pretrained_state_dict"]
        GetStateDict2["finetuned_state_dict"]
        ComputeDiff["for key in state_dict:<br/>vector[key] = finetuned - pretrained"]
        SkipDtypes["Skip int64, uint8 dtypes"]
    end
    
    subgraph "TaskVector Object"
        Vector["self.vector = {}<br/>Dict[str, torch.Tensor]"]
    end
    
    Pretrained --> LoadPretrained
    Finetuned --> LoadFinetuned
    LoadPretrained --> GetStateDict1
    LoadFinetuned --> GetStateDict2
    GetStateDict1 --> ComputeDiff
    GetStateDict2 --> ComputeDiff
    ComputeDiff --> SkipDtypes
    SkipDtypes --> Vector
```

**Implementation Details:**

The initialization in [src/task_vectors.py:5-23]() handles three scenarios:

1. **From checkpoint pair** (most common):
   - Loads both checkpoints with `torch.load()`
   - Extracts state dictionaries
   - Computes element-wise differences
   - Skips non-floating point tensors (int64, uint8)

2. **From existing vector** (for arithmetic results):
   - Directly assigns the vector dictionary
   - Used when returning results from `__add__` or `__neg__`

3. **Dtype filtering** [src/task_vectors.py:21-22]():
   - Skips parameters with `dtype` in `[torch.int64, torch.uint8]`
   - These typically represent non-trainable metadata

**Sources:** [src/task_vectors.py:5-23]()

---

### Applying Task Vectors to Models

The `apply_to()` method modifies a model by adding scaled task vector weights:

**Diagram: Task Vector Application Process**

```mermaid
graph TB
    subgraph "Inputs"
        TaskVec["TaskVector.vector<br/>weight differences"]
        PretrainedPath["pretrained_checkpoint<br/>(path string)"]
        ScalingCoef["scaling_coef<br/>(float, default 1.0)"]
    end
    
    subgraph "apply_to() Process"
        LoadModel["torch.load(pretrained_checkpoint)"]
        GetState["pretrained_state_dict"]
        CreateNew["new_state_dict = {}"]
        ComputeNew["for key in state_dict:<br/>new_state_dict[key] = <br/>pretrained[key] + scaling_coef * vector[key]"]
        LoadState["pretrained_model.load_state_dict(new_state_dict)"]
    end
    
    subgraph "Output"
        Modified["Modified Model<br/>(ImageEncoder)"]
    end
    
    TaskVec --> ComputeNew
    PretrainedPath --> LoadModel
    ScalingCoef --> ComputeNew
    LoadModel --> GetState
    GetState --> CreateNew
    CreateNew --> ComputeNew
    ComputeNew --> LoadState
    LoadState --> Modified
```

**Scaling Coefficient Usage:**

The `scaling_coef` parameter controls the magnitude of the task vector's effect:

- `scaling_coef = 1.0`: Full strength task vector
- `scaling_coef = 0.5`: Half strength (as in [README.md:100]())
- `scaling_coef = 0.8`: 80% strength (as in [README.md:132]())
- `scaling_coef = 0.0`: No effect (equivalent to pretrained model)

**Common scaling values from examples:**
- Negation: `0.5` [README.md:100]()
- Addition/Sum: `0.8` [README.md:132]()

**Sources:** [src/task_vectors.py:49-61](), [README.md:100](), [README.md:132]()

---

## Complete Example Workflows

### Workflow 1: Single Task Vector Negation

Complete code pattern from [README.md:76-104]():

| Step | Action | Code Entity | File Location |
|------|--------|-------------|---------------|
| 1 | Import modules | `from task_vectors import TaskVector` | [README.md:80]() |
| 2 | Import evaluation | `from eval import eval_single_dataset` | [README.md:81]() |
| 3 | Parse arguments | `args = parse_arguments()` | [README.md:87]() |
| 4 | Set configuration | `args.data_location`, `args.model`, `args.save` | [README.md:88-90]() |
| 5 | Define paths | `pretrained_checkpoint`, `finetuned_checkpoint` | [README.md:91-92]() |
| 6 | Create task vector | `TaskVector(pretrained, finetuned)` | [README.md:96]() |
| 7 | Negate | `neg_task_vector = -task_vector` | [README.md:98]() |
| 8 | Apply | `neg_task_vector.apply_to(pretrained, 0.5)` | [README.md:100]() |
| 9 | Evaluate target | `eval_single_dataset(encoder, 'MNIST', args)` | [README.md:102]() |
| 10 | Evaluate control | `eval_single_dataset(encoder, 'ImageNet', args)` | [README.md:103]() |

**Sources:** [README.md:76-104]()

---

### Workflow 2: Multi-Task Addition

Complete code pattern from [README.md:106-136]():

| Step | Action | Code Entity | File Location |
|------|--------|-------------|---------------|
| 1 | Define datasets | `datasets = ['MNIST', 'RESISC45']` | [README.md:116]() |
| 2 | Set configuration | `args` setup | [README.md:118-122]() |
| 3 | Create list of task vectors | List comprehension with `TaskVector()` | [README.md:125-128]() |
| 4 | Sum task vectors | `task_vector_sum = sum(task_vectors)` | [README.md:130]() |
| 5 | Apply sum | `task_vector_sum.apply_to(pretrained, 0.8)` | [README.md:132]() |
| 6 | Evaluate all | `for dataset in datasets: eval_single_dataset()` | [README.md:134-135]() |

**Sources:** [README.md:106-136]()

---

### Workflow 3: Task Analogy

Pattern from [README.md:61-66]():

```python
# Example: A is to B as C is to D
# Given task vectors for A, B, C, predict D
task_vector_D_predicted = task_vector_C + task_vector_B - task_vector_A

# Apply to pretrained model
modified_encoder = task_vector_D_predicted.apply_to(pretrained_checkpoint, scaling_coef=0.8)

# Evaluate on task D
eval_single_dataset(modified_encoder, 'TaskD', args)
```

**Use case:** Transfer relationships between tasks (e.g., supervised:unsupervised on one dataset is to supervised:? on another dataset).

**Sources:** [README.md:61-66]()

---

## Error Handling and Edge Cases

### Common Issues

**Missing Keys in Task Vectors:**

When adding task vectors, mismatched keys trigger warnings:

```python
# From src/task_vectors.py:30-32
if key not in other.vector:
    print(f'Warning, key {key} is not present in both task vectors.')
    continue
```

**Missing Keys in Pretrained Model:**

When applying task vectors, missing keys in the pretrained model trigger warnings:

```python
# From src/task_vectors.py:56-58
if key not in self.vector:
    print(f'Warning: key {key} is present in the pretrained state dict but not in the task vector')
    continue
```

**Checkpoint Already Exists:**

The fine-tuning process checks for existing checkpoints to avoid redundant training:

```python
# From src/finetune.py:22-27
zs_path = os.path.join(args.save, train_dataset, 'checkpoint_0.pt')  
ft_path = os.path.join(args.save, train_dataset, f'checkpoint_{args.epochs}.pt')
if os.path.exists(zs_path) and os.path.exists(ft_path):
    print(f'Skipping fine-tuning because {ft_path} exists.')
    return zs_path, ft_path
```

**Sources:** [src/task_vectors.py:30-32](), [src/task_vectors.py:56-58](), [src/finetune.py:22-27]()

---

## Next Steps

For detailed guides on specific operations:

- **Creating task vectors from scratch:** See [Creating Task Vectors from Checkpoints](#7.1) for complete fine-tuning and checkpoint creation workflows
- **Negation experiments:** See [Negating Task Vectors](#7.2) for degrading performance on specific tasks
- **Multi-task learning:** See [Multi-Task Learning via Addition](#7.3) for combining multiple task vectors
- **Transfer learning:** See [Task Analogies](#7.4) for applying analogy relationships

For implementation details:
- **TaskVector class API:** See [TaskVector Class Implementation](#3.2)
- **Arithmetic operations theory:** See [Arithmetic Operations](#3.3)
- **Evaluation details:** See [Evaluation Pipeline](#6.2)

**Sources:** [README.md:1-137](), [src/task_vectors.py:1-63](), [src/finetune.py:1-150]()

---

# Page: Creating Task Vectors from Checkpoints

# Creating Task Vectors from Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/finetune.py](src/finetune.py)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page provides a step-by-step guide to creating task vectors from model checkpoints. A task vector is constructed by computing the weight-space difference between a pretrained model and the same model after fine-tuning on a specific task. This process involves three main steps: obtaining a pretrained checkpoint, fine-tuning the model to create a finetuned checkpoint, and instantiating a `TaskVector` object from the checkpoint pair.

For conceptual background on what task vectors represent, see [What are Task Vectors?](#3.1). For details on the `TaskVector` class API and arithmetic operations, see [TaskVector Class Implementation](#3.2). This page focuses specifically on the practical workflow of checkpoint creation and task vector instantiation.

**Sources:** [README.md:1-137](), [src/task_vectors.py:1-63]()

---

## Prerequisites

Before creating task vectors, you need:

| Requirement | Description | Reference |
|------------|-------------|-----------|
| **Environment** | Conda environment with dependencies installed | [Installation and Environment](#2.1) |
| **Configuration** | Command-line arguments or `args` object configured | [Configuration and CLI Arguments](#2.2) |
| **Dataset** | Target task dataset registered and accessible | [Dataset Management](#5) |
| **Base Model** | Pretrained model (typically OpenCLIP-based) | [Model Architecture](#4) |

**Sources:** [README.md:19-32](), [src/args.py]()

---

## Checkpoint Organization Structure

The fine-tuning process creates a specific directory structure for organizing checkpoints:

```mermaid
graph TB
    ROOT["checkpoints/{model_name}/"]
    ZS["zeroshot.pt<br/>(pretrained encoder)"]
    TASK1["Cars/<br/>(task directory)"]
    TASK2["MNIST/<br/>(task directory)"]
    TASK3["RESISC45/<br/>(task directory)"]
    
    TASK1_ZS["zeroshot.pt<br/>(copy of pretrained)"]
    TASK1_FT["finetuned.pt<br/>(after training)"]
    
    TASK2_ZS["zeroshot.pt"]
    TASK2_FT["finetuned.pt"]
    
    TASK3_ZS["zeroshot.pt"]
    TASK3_FT["finetuned.pt"]
    
    ROOT --> ZS
    ROOT --> TASK1
    ROOT --> TASK2
    ROOT --> TASK3
    
    TASK1 --> TASK1_ZS
    TASK1 --> TASK1_FT
    
    TASK2 --> TASK2_ZS
    TASK2 --> TASK2_FT
    
    TASK3 --> TASK3_ZS
    TASK3 --> TASK3_FT
```

**Checkpoint Directory Structure:**
- **Root directory** (`checkpoints/{model_name}/`): Contains model-specific checkpoints
- **Task subdirectories**: Each fine-tuning task has its own subdirectory (e.g., `Cars/`, `MNIST/`)
- **zeroshot.pt**: Pretrained image encoder saved before fine-tuning begins
- **finetuned.pt**: Image encoder saved after fine-tuning completes

**Sources:** [src/finetune.py:20-27](), [src/finetune.py:68-71](), [src/finetune.py:113-117]()

---

## Step 1: Creating the Pretrained Checkpoint

The pretrained checkpoint serves as the baseline for task vector computation. This checkpoint is typically created by initializing an `ImageEncoder` from an OpenCLIP model and saving it before any task-specific fine-tuning occurs.

### Diagram: Pretrained Checkpoint Creation Flow

```mermaid
flowchart LR
    OPENCLIP["OpenCLIP<br/>Model Zoo"]
    ARGS["parse_arguments()<br/>(args.model)"]
    
    IE_INIT["ImageEncoder.__init__()<br/>(args, keep_lang=False)"]
    IE_OBJ["ImageEncoder<br/>instance"]
    
    SAVE_PATH["checkpoint path<br/>'{save}/{dataset}/zeroshot.pt'"]
    SAVE_METHOD["ImageEncoder.save()<br/>(model_path)"]
    ZS_FILE["zeroshot.pt<br/>(state_dict on disk)"]
    
    OPENCLIP --> IE_INIT
    ARGS --> IE_INIT
    IE_INIT --> IE_OBJ
    IE_OBJ --> SAVE_METHOD
    SAVE_PATH --> SAVE_METHOD
    SAVE_METHOD --> ZS_FILE
```

### Process Details

The pretrained checkpoint is created during the `finetune()` function execution:

1. **Initialize ImageEncoder**: An `ImageEncoder` is instantiated from OpenCLIP using the model name specified in `args.model` (e.g., `'ViT-B-32'`, `'ViT-L-14'`)
   - [src/finetune.py:30-34]()

2. **Build Complete Classifier**: The encoder is combined with a `ClassificationHead` to create an `ImageClassifier`
   - [src/finetune.py:36-38]()

3. **Save Before Training**: The zero-shot encoder is saved to `{args.save}/{train_dataset}/zeroshot.pt` before any training begins
   - [src/finetune.py:67-71]()

### Code Reference

The checkpoint creation occurs in the `finetune()` function:

```
Line 67-71: Saving zero-shot model checkpoint
if args.save is not None:
    os.makedirs(ckpdir, exist_ok=True)
    model_path = os.path.join(ckpdir, f'zeroshot.pt')
    model.module.image_encoder.save(model_path)
```

**Sources:** [src/finetune.py:18-71](), [src/modeling.py]() (ImageEncoder class)

---

## Step 2: Fine-tuning to Create Finetuned Checkpoint

Fine-tuning modifies the pretrained model weights to improve performance on a specific task. The fine-tuning process saves the modified encoder as the finetuned checkpoint.

### Diagram: Fine-tuning Process

```mermaid
flowchart TB
    subgraph INPUT["Input Configuration"]
        ARGS_TRAIN["args.train_dataset"]
        ARGS_LR["args.lr"]
        ARGS_EPOCHS["args.epochs"]
        ARGS_BS["args.batch_size"]
    end
    
    subgraph MODEL["Model Setup"]
        IE["ImageEncoder<br/>(from OpenCLIP)"]
        CH["ClassificationHead<br/>get_classification_head()"]
        IC["ImageClassifier<br/>(encoder + head)"]
        FH["freeze_head()"]
    end
    
    subgraph DATA["Data Pipeline"]
        DS_REG["get_dataset()<br/>(train_dataset, preprocess_fn)"]
        DL["DataLoader<br/>(train_loader)"]
    end
    
    subgraph TRAIN["Training Loop"]
        OPT["AdamW optimizer"]
        SCHED["cosine_lr scheduler"]
        FORWARD["Forward pass<br/>(logits = model(inputs))"]
        LOSS["CrossEntropyLoss<br/>or LabelSmoothing"]
        BACKWARD["loss.backward()"]
        CLIP["clip_grad_norm_(params, 1.0)"]
        STEP["optimizer.step()"]
    end
    
    subgraph OUTPUT["Output Checkpoints"]
        ZS_OUT["zeroshot.pt<br/>(saved before training)"]
        FT_OUT["finetuned.pt<br/>(saved after training)"]
    end
    
    ARGS_TRAIN --> DS_REG
    ARGS_LR --> OPT
    ARGS_EPOCHS --> TRAIN
    ARGS_BS --> DS_REG
    
    IE --> IC
    CH --> IC
    IC --> FH
    FH --> TRAIN
    
    DS_REG --> DL
    DL --> FORWARD
    
    IC --> ZS_OUT
    
    OPT --> STEP
    SCHED --> STEP
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> CLIP
    CLIP --> STEP
    
    STEP --> FT_OUT
```

### Training Configuration

The fine-tuning process requires several hyperparameters:

| Parameter | Typical Value | Source | Description |
|-----------|--------------|--------|-------------|
| `args.lr` | `1e-5` | [src/finetune.py:142]() | Learning rate |
| `args.epochs` | Task-specific (4-76) | [src/finetune.py:124-134]() | Number of training epochs |
| `args.batch_size` | `128` | [src/finetune.py:146]() | Batch size |
| `args.wd` | Default weight decay | [src/finetune.py:63]() | AdamW weight decay |
| `args.warmup_length` | Warmup steps | [src/finetune.py:65]() | Learning rate warmup |
| `args.ls` | Label smoothing value | [src/finetune.py:57-60]() | Label smoothing coefficient |

### Training Loop Details

The training process [src/finetune.py:73-108]():

1. **Model Setup**: 
   - `ImageClassifier` wraps encoder and classification head
   - Classification head is frozen via `model.freeze_head()`
   - Model distributed across GPUs with `torch.nn.DataParallel`

2. **Optimization**:
   - AdamW optimizer on encoder parameters only
   - Cosine learning rate schedule with warmup
   - Gradient clipping at norm 1.0

3. **Training Epochs**:
   - Iterate through training data loader
   - Forward pass computes logits
   - Cross-entropy loss (or label smoothing) computed
   - Backward pass and optimizer step

4. **Checkpoint Saving**:
   - After training completes, encoder saved to `finetuned.pt`
   - [src/finetune.py:113-117]()

### Example Task-Specific Epochs

Different tasks require different numbers of training epochs for optimal performance:

```
epochs = {
    'Cars': 35,      # Stanford Cars
    'DTD': 76,       # Describable Textures Dataset
    'EuroSAT': 12,   # Satellite imagery
    'GTSRB': 11,     # Traffic signs
    'MNIST': 5,      # Handwritten digits
    'RESISC45': 15,  # Remote sensing
    'SUN397': 14,    # Scene recognition
    'SVHN': 4,       # Street view house numbers
}
```

**Sources:** [src/finetune.py:18-117](), [src/finetune.py:124-134]()

---

## Step 3: Instantiating TaskVector from Checkpoints

Once both checkpoints exist, a `TaskVector` can be instantiated to capture the weight-space difference.

### Diagram: TaskVector Initialization Process

```mermaid
flowchart TB
    subgraph INPUT["Input: Checkpoint Paths"]
        PT_PATH["pretrained_checkpoint<br/>'checkpoints/ViT-L-14/MNIST/zeroshot.pt'"]
        FT_PATH["finetuned_checkpoint<br/>'checkpoints/ViT-L-14/MNIST/finetuned.pt'"]
    end
    
    subgraph LOAD["Load State Dictionaries"]
        LOAD_PT["torch.load(pretrained_checkpoint)"]
        LOAD_FT["torch.load(finetuned_checkpoint)"]
        SD_PT["pretrained_state_dict<br/>.state_dict()"]
        SD_FT["finetuned_state_dict<br/>.state_dict()"]
    end
    
    subgraph COMPUTE["Compute Weight Differences"]
        ITERATE["for key in pretrained_state_dict:"]
        CHECK_DTYPE["if dtype in [torch.int64, torch.uint8]:<br/>continue"]
        SUBTRACT["vector[key] = <br/>finetuned_state_dict[key] - <br/>pretrained_state_dict[key]"]
    end
    
    subgraph OUTPUT["Output: TaskVector"]
        TV_OBJ["TaskVector instance<br/>with self.vector dict"]
    end
    
    PT_PATH --> LOAD_PT
    FT_PATH --> LOAD_FT
    LOAD_PT --> SD_PT
    LOAD_FT --> SD_FT
    
    SD_PT --> ITERATE
    SD_FT --> ITERATE
    ITERATE --> CHECK_DTYPE
    CHECK_DTYPE --> SUBTRACT
    SUBTRACT --> TV_OBJ
```

### Initialization Methods

The `TaskVector.__init__()` method supports two initialization modes [src/task_vectors.py:5-23]():

**Mode 1: From Checkpoint Paths** (primary use case)
```
TaskVector(pretrained_checkpoint, finetuned_checkpoint)
```
- Loads both checkpoints from disk
- Computes weight differences automatically
- Skips non-float tensors (int64, uint8)

**Mode 2: From Existing Vector** (for internal operations)
```
TaskVector(vector=existing_vector_dict)
```
- Directly initializes from a pre-computed vector dictionary
- Used by arithmetic operations like `__add__()` and `__neg__()`

### Weight Difference Computation

The core computation iterates through all parameters [src/task_vectors.py:16-23]():

1. **Load State Dicts**: Both checkpoints loaded via `torch.load()`
2. **Extract State Dicts**: Call `.state_dict()` on loaded models
3. **Iterate Parameters**: Loop through all keys in pretrained state dict
4. **Filter Data Types**: Skip integer and byte tensors (typically for normalization statistics)
5. **Compute Difference**: `vector[key] = finetuned[key] - pretrained[key]`

The resulting `self.vector` dictionary contains the weight differences for all trainable parameters.

**Sources:** [src/task_vectors.py:4-23]()

---

## What Happens Under the Hood

### State Dictionary Structure

When a checkpoint is loaded, it contains an `ImageEncoder` model with the following state dictionary structure:

```mermaid
graph TB
    MODEL["ImageEncoder.state_dict()"]
    
    VISUAL["visual.*<br/>(vision transformer weights)"]
    ATTN["visual.transformer.resblocks.*.attn.*<br/>(attention layers)"]
    MLP["visual.transformer.resblocks.*.mlp.*<br/>(feedforward layers)"]
    LN["visual.transformer.resblocks.*.ln_*<br/>(layer norm)"]
    
    PROJ["visual.proj<br/>(projection layer)"]
    CLASS_EMB["visual.class_embedding"]
    POS_EMB["visual.positional_embedding"]
    
    MODEL --> VISUAL
    VISUAL --> ATTN
    VISUAL --> MLP
    VISUAL --> LN
    VISUAL --> PROJ
    VISUAL --> CLASS_EMB
    VISUAL --> POS_EMB
```

### Weight Difference Semantics

The task vector `self.vector` stores element-wise differences:

| Parameter Type | Pretrained Value | Finetuned Value | Task Vector Value |
|----------------|------------------|-----------------|-------------------|
| Attention weights | Generic features | Task-specific features | Direction of specialization |
| MLP weights | General representations | Adapted representations | Task-specific adjustments |
| Projection layers | Generic embedding | Task-optimized embedding | Embedding modifications |

These differences represent the **direction in weight space** that improves performance on the target task.

**Sources:** [src/task_vectors.py:16-23](), [src/modeling.py]()

---

## Complete End-to-End Example

### Example: Creating a Task Vector for MNIST

This example demonstrates the complete workflow from configuration through task vector creation.

### Diagram: End-to-End Workflow

```mermaid
sequenceDiagram
    participant USER as User/Script
    participant ARGS as parse_arguments()
    participant FT as finetune()
    participant DS as get_dataset()
    participant MODEL as ImageClassifier
    participant TV as TaskVector
    
    USER->>ARGS: Configure parameters<br/>(model='ViT-L-14', dataset='MNIST')
    ARGS-->>USER: args object
    
    USER->>FT: finetune(args)
    
    FT->>MODEL: Build ImageEncoder + ClassificationHead
    MODEL-->>FT: model instance
    
    FT->>MODEL: Save zeroshot.pt<br/>(before training)
    
    FT->>DS: get_dataset('MNIST', preprocess_fn)
    DS-->>FT: dataset with train_loader
    
    loop Training Epochs (5 epochs for MNIST)
        FT->>MODEL: Forward pass
        FT->>FT: Compute loss
        FT->>FT: Backward pass
        FT->>FT: Optimizer step
    end
    
    FT->>MODEL: Save finetuned.pt<br/>(after training)
    FT-->>USER: (zs_path, ft_path)
    
    USER->>TV: TaskVector(zs_path, ft_path)
    TV->>TV: Load both checkpoints
    TV->>TV: Compute weight differences
    TV-->>USER: task_vector instance
    
    USER->>USER: Ready for arithmetic operations
```

### Code Workflow

**Step 1: Configuration** [README.md:84-92]()
```
args = parse_arguments()
args.data_location = '/path/to/data'
args.model = 'ViT-L-14'
args.train_dataset = 'MNIST'
args.epochs = 5
args.lr = 1e-5
args.batch_size = 128
args.save = 'checkpoints/ViT-L-14'
```

**Step 2: Fine-tuning** [src/finetune.py:18-117]()
```
zs_path, ft_path = finetune(args)
# Creates:
#   checkpoints/ViT-L-14/MNIST/zeroshot.pt
#   checkpoints/ViT-L-14/MNIST/finetuned.pt
```

**Step 3: Task Vector Creation** [README.md:95-96]()
```
task_vector = TaskVector(zs_path, ft_path)
# Or directly:
task_vector = TaskVector(
    'checkpoints/ViT-L-14/MNIST/zeroshot.pt',
    'checkpoints/ViT-L-14/MNIST/finetuned.pt'
)
```

### Verification

After creation, verify the task vector structure:

| Property | Description | Expected Value |
|----------|-------------|----------------|
| `task_vector.vector` | Dictionary of weight differences | Dict with layer names as keys |
| `len(task_vector.vector)` | Number of parameter tensors | ~100-200 (depends on model) |
| `task_vector.vector.keys()` | Parameter names | `visual.*` keys from ImageEncoder |

**Sources:** [README.md:76-104](), [src/finetune.py:120-149]()

---

## Common Patterns and Best Practices

### Pattern 1: Batch Creating Task Vectors

When creating task vectors for multiple tasks, use a loop structure:

```
Reference implementation: src/finetune.py:136-149

for dataset in ['MNIST', 'RESISC45', 'Cars']:
    args.train_dataset = dataset
    args.epochs = epochs[dataset]  # Task-specific epochs
    zs_path, ft_path = finetune(args)
    task_vectors[dataset] = TaskVector(zs_path, ft_path)
```

### Pattern 2: Checkpoint Reuse

The pretrained checkpoint can be reused across multiple tasks:

```mermaid
graph LR
    ZS["Single zeroshot.pt<br/>(pretrained encoder)"]
    
    FT_MNIST["MNIST/finetuned.pt"]
    FT_CARS["Cars/finetuned.pt"]
    FT_RESISC["RESISC45/finetuned.pt"]
    
    TV_MNIST["TaskVector<br/>(MNIST)"]
    TV_CARS["TaskVector<br/>(Cars)"]
    TV_RESISC["TaskVector<br/>(RESISC45)"]
    
    ZS --> TV_MNIST
    FT_MNIST --> TV_MNIST
    
    ZS --> TV_CARS
    FT_CARS --> TV_CARS
    
    ZS --> TV_RESISC
    FT_RESISC --> TV_RESISC
```

### Pattern 3: Checkpoint Existence Checking

The `finetune()` function automatically checks for existing checkpoints to avoid redundant training [src/finetune.py:22-27]():

```
zs_path = os.path.join(args.save, train_dataset, 'checkpoint_0.pt')  
ft_path = os.path.join(args.save, train_dataset, f'checkpoint_{args.epochs}.pt')
if os.path.exists(zs_path) and os.path.exists(ft_path):
    print(f'Skipping fine-tuning because {ft_path} exists.')
    return zs_path, ft_path
```

### Best Practices Summary

| Practice | Rationale |
|----------|-----------|
| **Save both checkpoints** | Required for task vector creation and reproducibility |
| **Use consistent model architecture** | Ensures state dict keys match between checkpoints |
| **Keep `keep_lang=False`** | ImageEncoder doesn't need language model for fine-tuning |
| **Verify checkpoint paths** | Confirm files exist before TaskVector instantiation |
| **Use task-specific epochs** | Different tasks converge at different rates |
| **Consistent preprocessing** | Use same preprocessing as pretrained model |

### Common Pitfalls

1. **Mismatched State Dicts**: Ensure both checkpoints use the same model architecture
2. **Missing Checkpoints**: Verify both `zeroshot.pt` and `finetuned.pt` exist
3. **Incorrect Paths**: Double-check checkpoint directory structure matches expected pattern
4. **Memory Issues**: Loading large models requires sufficient GPU/CPU memory

**Sources:** [src/finetune.py:22-27](), [src/task_vectors.py:4-23](), [README.md:106-136]()

---

## Summary

Creating task vectors from checkpoints involves three key steps:

1. **Pretrained Checkpoint**: Save the zero-shot encoder before fine-tuning begins
2. **Fine-tuning**: Train the model on a specific task and save the adapted encoder
3. **TaskVector Instantiation**: Compute weight differences between the two checkpoints

The resulting `TaskVector` object captures the direction in weight space that improves performance on the target task, enabling arithmetic operations for model editing without retraining.

For next steps, see:
- [Arithmetic Operations](#3.3) for manipulating task vectors
- [Negating Task Vectors](#7.2) for degrading task performance
- [Multi-Task Learning via Addition](#7.3) for combining multiple tasks
- [Task Analogies](#7.4) for transfer learning through analogy

**Sources:** [README.md:1-137](), [src/task_vectors.py:1-63](), [src/finetune.py:1-150]()

---

# Page: Negating Task Vectors

# Negating Task Vectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/eval.py](src/eval.py)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page documents the negation operation on task vectors, which enables controlled degradation of model performance on specific tasks. Negation demonstrates that task vectors encode task-specific knowledge in a directional manner: moving in the opposite direction of a task vector reduces performance on that task while leaving control tasks largely unaffected.

For information about creating task vectors from checkpoints, see [Creating Task Vectors from Checkpoints](#7.1). For combining multiple task vectors, see [Multi-Task Learning via Addition](#7.3).

## Conceptual Overview

Task vector negation inverts the direction of knowledge encoded in the weight-space difference between a pretrained and finetuned model. If a task vector `τ = θ_finetuned - θ_pretrained` represents the weights learned for a specific task, then `-τ` represents the opposite direction in weight space.

When a negated task vector is applied to a pretrained model, it produces a model that performs *worse* on the target task compared to the original pretrained model, demonstrating that:

1. **Task vectors capture task-specific information**: The degradation is selective to the target task
2. **Weight-space arithmetic is meaningful**: Direction in parameter space corresponds to behavioral changes
3. **Control task preservation**: Performance on unrelated tasks remains stable

```mermaid
graph LR
    subgraph "Task Vector Creation"
        PT["Pretrained Model<br/>(θ_pretrained)"]
        FT["Finetuned Model<br/>(θ_finetuned)"]
        TV["Task Vector<br/>(τ = θ_ft - θ_pt)"]
    end
    
    subgraph "Negation Operation"
        NEG["Negated Task Vector<br/>(-τ)"]
    end
    
    subgraph "Application to Model"
        PT2["Pretrained Model<br/>(θ_pretrained)"]
        MOD["Modified Model<br/>(θ_pt + α·(-τ))"]
    end
    
    subgraph "Expected Effects"
        TARGET["Target Task:<br/>↓ Performance"]
        CONTROL["Control Tasks:<br/>≈ Same Performance"]
    end
    
    PT --> TV
    FT --> TV
    TV --> NEG
    NEG --> MOD
    PT2 --> MOD
    MOD --> TARGET
    MOD --> CONTROL
```

**Sources:** [README.md:15](), [README.md:45-50]()

## Implementation

The `TaskVector` class implements negation through the `__neg__` magic method, enabling the use of Python's unary minus operator (`-`).

### The `__neg__` Method

```python
def __neg__(self):
    """Negate a task vector."""
    with torch.no_grad():
        new_vector = {}
        for key in self.vector:
            new_vector[key] = - self.vector[key]
    return TaskVector(vector=new_vector)
```

**Implementation details:**
- Operates within `torch.no_grad()` context to prevent gradient tracking
- Creates a new dictionary containing negated weights for each parameter
- Iterates through all keys in `self.vector` (the internal state dict)
- Returns a new `TaskVector` instance with the negated weights
- The operation is element-wise: each weight tensor is multiplied by -1

**Sources:** [src/task_vectors.py:41-47]()

### Code Entity Mapping

```mermaid
graph TB
    subgraph "TaskVector Class"
        INIT["__init__()<br/>Creates task vector<br/>from checkpoints"]
        NEG["__neg__()<br/>Negates all weights"]
        APPLY["apply_to()<br/>Applies to model"]
        VECTOR["self.vector<br/>(state dict)"]
    end
    
    subgraph "Negation Workflow"
        USER["User Code:<br/>neg_tv = -task_vector"]
        ITER["Iterate over<br/>self.vector keys"]
        MULT["Multiply each<br/>tensor by -1"]
        NEW["Return new<br/>TaskVector instance"]
    end
    
    NEG --> USER
    USER --> ITER
    ITER --> MULT
    MULT --> NEW
    VECTOR -.stored in.-> NEG
    NEW --> APPLY
```

**Sources:** [src/task_vectors.py:4-47]()

## Basic Usage Pattern

Negating a task vector requires only a single operator:

```python
from task_vectors import TaskVector

# Create a task vector
task_vector = TaskVector(pretrained_checkpoint, finetuned_checkpoint)

# Negate it
negated_task_vector = -task_vector
```

The negated task vector can then be applied to a pretrained model using the `apply_to()` method:

```python
# Apply negated task vector to pretrained model
modified_encoder = negated_task_vector.apply_to(
    pretrained_checkpoint, 
    scaling_coef=0.5
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `pretrained_checkpoint` | str | Path to pretrained model checkpoint file |
| `scaling_coef` | float | Coefficient controlling magnitude of modification (default: 1.0) |
| **Returns** | `ImageEncoder` | Modified model with negated task vector applied |

**Sources:** [README.md:45-50](), [src/task_vectors.py:49-61]()

## Expected Effects and Behavior

When a negated task vector is applied to a pretrained model, the resulting behavior differs between the target task and control tasks:

| Task Type | Expected Performance | Explanation |
|-----------|---------------------|-------------|
| **Target Task** | ↓ Degraded | Model moves away from task-specific knowledge |
| **Control Tasks** | ≈ Unchanged | Task vector encodes task-specific, not general knowledge |
| **Zero-shot Tasks** | ≈ Unchanged | Pretrained capabilities remain largely intact |

### Performance Characteristics

```mermaid
graph LR
    subgraph "Before Negation"
        PT_BEFORE["Pretrained:<br/>Baseline accuracy"]
        FT_BEFORE["Finetuned:<br/>High accuracy on target"]
    end
    
    subgraph "After Applying Negation"
        TARGET_AFTER["Target Task:<br/>Below baseline"]
        CONTROL_AFTER["Control Tasks:<br/>Near baseline"]
    end
    
    PT_BEFORE -.finetuning.-> FT_BEFORE
    PT_BEFORE --> TARGET_AFTER
    PT_BEFORE --> CONTROL_AFTER
    FT_BEFORE -.negation.-> TARGET_AFTER
```

The magnitude of degradation on the target task can be controlled using the `scaling_coef` parameter:
- `scaling_coef=0.0`: No effect (equivalent to pretrained model)
- `scaling_coef=0.5`: Moderate degradation
- `scaling_coef=1.0`: Full negation effect
- `scaling_coef>1.0`: Amplified degradation

**Sources:** [README.md:15](), [README.md:99-100]()

## Complete Example Workflow

The following example demonstrates the complete workflow for negating a task vector trained on MNIST and evaluating its effects:

```mermaid
sequenceDiagram
    participant User
    participant TV as TaskVector
    participant PT as Pretrained Checkpoint
    participant FT as Finetuned Checkpoint
    participant EVAL as eval_single_dataset
    
    User->>TV: TaskVector(pretrained, finetuned)
    TV->>PT: Load pretrained weights
    TV->>FT: Load finetuned weights
    TV-->>User: Return task_vector
    
    User->>TV: -task_vector
    TV->>TV: __neg__() negates all weights
    TV-->>User: Return negated_task_vector
    
    User->>TV: apply_to(pretrained, scaling_coef)
    TV->>PT: Load pretrained model
    TV->>TV: Add scaled negated vector
    TV-->>User: Return modified_encoder
    
    User->>EVAL: eval_single_dataset(encoder, "MNIST", args)
    EVAL-->>User: Degraded accuracy on MNIST
    
    User->>EVAL: eval_single_dataset(encoder, "ImageNet", args)
    EVAL-->>User: Similar accuracy on ImageNet
```

**Sources:** [README.md:76-104]()

### Step-by-Step Code Example

The following example is adapted from [README.md:76-104]():

```python
import torch
from task_vectors import TaskVector
from eval import eval_single_dataset
from args import parse_arguments

# Step 1: Configuration
dataset = 'MNIST'
model = 'ViT-L-14'
args = parse_arguments()
args.data_location = '/path/to/data'
args.model = model
args.save = f'checkpoints/{model}'
pretrained_checkpoint = f'checkpoints/{model}/zeroshot.pt'
finetuned_checkpoint = f'checkpoints/{model}/{dataset}/finetuned.pt'

# Step 2: Create the task vector
task_vector = TaskVector(pretrained_checkpoint, finetuned_checkpoint)

# Step 3: Negate the task vector
neg_task_vector = -task_vector

# Step 4: Apply the negated task vector with scaling
image_encoder = neg_task_vector.apply_to(pretrained_checkpoint, scaling_coef=0.5)

# Step 5: Evaluate on target task (MNIST)
mnist_results = eval_single_dataset(image_encoder, dataset, args)

# Step 6: Evaluate on control task (ImageNet)
imagenet_results = eval_single_dataset(image_encoder, 'ImageNet', args)
```

**Key steps:**
1. **Configuration**: Set up paths to pretrained and finetuned checkpoints
2. **Creation**: Instantiate `TaskVector` from checkpoint pair
3. **Negation**: Use unary minus operator to negate
4. **Application**: Apply negated vector with optional scaling coefficient
5. **Target Evaluation**: Measure degraded performance on MNIST
6. **Control Evaluation**: Verify stable performance on ImageNet

**Sources:** [README.md:76-104](), [src/task_vectors.py:41-47](), [src/eval.py:16-52]()

## Scaling Coefficients with Negation

The `scaling_coef` parameter in `apply_to()` controls the magnitude of the negation effect. This enables fine-grained control over performance degradation:

```mermaid
graph TD
    NEG_TV["Negated Task Vector<br/>(-τ)"]
    
    subgraph "Scaling Options"
        SCALE_0["scaling_coef=0.0<br/>No effect"]
        SCALE_05["scaling_coef=0.5<br/>Moderate degradation"]
        SCALE_1["scaling_coef=1.0<br/>Full negation"]
        SCALE_15["scaling_coef=1.5<br/>Amplified degradation"]
    end
    
    subgraph "Resulting Models"
        MOD_0["θ_pt + 0·(-τ)<br/>= θ_pt"]
        MOD_05["θ_pt + 0.5·(-τ)"]
        MOD_1["θ_pt + 1.0·(-τ)"]
        MOD_15["θ_pt + 1.5·(-τ)"]
    end
    
    NEG_TV --> SCALE_0
    NEG_TV --> SCALE_05
    NEG_TV --> SCALE_1
    NEG_TV --> SCALE_15
    
    SCALE_0 --> MOD_0
    SCALE_05 --> MOD_05
    SCALE_1 --> MOD_1
    SCALE_15 --> MOD_15
```

### Mathematical Formulation

Given:
- `θ_pt`: Pretrained model weights
- `θ_ft`: Finetuned model weights
- `τ = θ_ft - θ_pt`: Task vector
- `α`: Scaling coefficient

The modified model weights are computed as:

```
θ_modified = θ_pt + α · (-τ)
           = θ_pt - α · (θ_ft - θ_pt)
           = θ_pt - α · θ_ft + α · θ_pt
           = (1 + α) · θ_pt - α · θ_ft
```

| Scaling Coefficient | Effective Weights | Expected Behavior |
|---------------------|-------------------|-------------------|
| `α = 0.0` | `θ_pt` | Pretrained baseline |
| `0 < α < 1` | Between pretrained and negated | Partial degradation |
| `α = 1.0` | `2·θ_pt - θ_ft` | Full negation |
| `α > 1.0` | Beyond full negation | Amplified degradation |

**Sources:** [src/task_vectors.py:49-61](), [README.md:100]()

## Integration with Evaluation Pipeline

Negated task vectors integrate seamlessly with the evaluation pipeline defined in [src/eval.py]():

```mermaid
graph TB
    NEG_TV["Negated Task Vector"]
    ENCODER["Modified ImageEncoder"]
    
    subgraph "eval_single_dataset"
        HEAD["Get ClassificationHead"]
        MODEL["Build ImageClassifier"]
        DATASET["Load Dataset"]
        INFER["Run Inference"]
        METRICS["Calculate Accuracy"]
    end
    
    NEG_TV --> ENCODER
    ENCODER --> HEAD
    HEAD --> MODEL
    DATASET --> INFER
    MODEL --> INFER
    INFER --> METRICS
```

The evaluation function `eval_single_dataset()` accepts the modified encoder and computes accuracy:

1. Retrieves the appropriate classification head for the dataset
2. Constructs an `ImageClassifier` combining encoder and head
3. Loads the evaluation dataset
4. Runs inference to generate predictions
5. Computes top-1 accuracy

**Sources:** [src/eval.py:16-52](), [README.md:102-103]()

## Common Use Cases

| Use Case | Description | Example |
|----------|-------------|---------|
| **Verification** | Confirm task vector captures task-specific knowledge | Negate MNIST vector, verify ImageNet unchanged |
| **Forgetting** | Intentionally degrade performance on specific tasks | Remove unwanted capabilities from models |
| **Ablation Studies** | Understand task vector contributions | Compare effects across different scaling coefficients |
| **Bias Mitigation** | Reduce unwanted biases learned during finetuning | Negate bias-related task vectors |

**Sources:** [README.md:6](), [README.md:15]()

## Implementation Notes

### Memory Efficiency

The negation operation creates a new `TaskVector` instance rather than modifying in-place:
- Original task vector remains unchanged
- Enables reuse of the same task vector with different operations
- Each negated vector maintains its own state dictionary

### Gradient Management

All operations occur within `torch.no_grad()` context [src/task_vectors.py:43]():
- No gradient tracking overhead
- Reduces memory consumption
- Suitable for inference-time model editing

### Compatibility

Negated task vectors support all standard operations:
- Can be added to other task vectors: `-task_vector_A + task_vector_B`
- Can be further negated: `--task_vector` (equivalent to original)
- Can be summed: `sum([-task_vector_A, -task_vector_B])`
- Can be used in analogies: `task_vector_C - (-task_vector_A) + task_vector_B`

**Sources:** [src/task_vectors.py:25-47]()

---

# Page: Multi-Task Learning via Addition

# Multi-Task Learning via Addition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/modeling.py](src/modeling.py)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This page demonstrates how to combine multiple task vectors using addition to improve model performance on several tasks simultaneously. This approach enables multi-task learning in weight space without requiring joint training on multiple datasets.

For information about creating individual task vectors from checkpoints, see [Creating Task Vectors from Checkpoints](#7.1). For details on the underlying `TaskVector` class implementation, see [TaskVector Class Implementation](#3.2). For the fine-tuning process that creates the required checkpoints, see [Fine-tuning Models](#6.1).

**Sources:** [README.md:106-136]()

---

## Conceptual Overview

Multi-task learning via addition leverages the linearity property of task vectors in weight space. When multiple task vectors are added together and applied to a pretrained model, the resulting model exhibits improved performance on all constituent tasks. This approach offers several advantages:

| Advantage | Description |
|-----------|-------------|
| **No Joint Training** | Avoids the complexity of balancing multiple loss functions or sampling strategies |
| **Modular Construction** | Task vectors can be created independently and combined later |
| **Scalability** | New tasks can be added by creating and summing additional task vectors |
| **Controlled Integration** | The `scaling_coef` parameter controls the magnitude of the combined effect |

The addition operation works because task vectors represent directions in weight space that improve performance on specific tasks. When these directions are summed, the resulting vector points in a direction that improves performance across all tasks.

**Sources:** [README.md:6](), [README.md:15]()

---

## Addition Operations in Code

### Workflow: Multi-Task Addition

```mermaid
flowchart TB
    subgraph "Input: Fine-tuned Checkpoints"
        PT["Pretrained Checkpoint<br/>checkpoints/{model}/zeroshot.pt"]
        FT1["Fine-tuned Checkpoint A<br/>checkpoints/{model}/MNIST/finetuned.pt"]
        FT2["Fine-tuned Checkpoint B<br/>checkpoints/{model}/RESISC45/finetuned.pt"]
        FTN["Fine-tuned Checkpoint N<br/>checkpoints/{model}/{dataset_n}/finetuned.pt"]
    end
    
    subgraph "Task Vector Creation"
        TV1["TaskVector(PT, FT1)<br/>task_vectors[0]"]
        TV2["TaskVector(PT, FT2)<br/>task_vectors[1]"]
        TVN["TaskVector(PT, FTN)<br/>task_vectors[n]"]
    end
    
    subgraph "Addition Operation"
        SUM["sum(task_vectors)<br/>or<br/>tv1 + tv2 + ... + tvn"]
        COMBINED["Combined TaskVector<br/>task_vector_sum"]
    end
    
    subgraph "Model Application"
        APPLY["task_vector_sum.apply_to(<br/>pretrained_checkpoint,<br/>scaling_coef=0.8)"]
        MOD["Modified ImageEncoder<br/>with multi-task capabilities"]
    end
    
    subgraph "Evaluation"
        EVAL1["eval_single_dataset(<br/>image_encoder, 'MNIST', args)"]
        EVAL2["eval_single_dataset(<br/>image_encoder, 'RESISC45', args)"]
        EVALN["eval_single_dataset(<br/>image_encoder, dataset_n, args)"]
        RESULTS["Performance Metrics<br/>for all tasks"]
    end
    
    PT --> TV1
    FT1 --> TV1
    PT --> TV2
    FT2 --> TV2
    PT --> TVN
    FTN --> TVN
    
    TV1 --> SUM
    TV2 --> SUM
    TVN --> SUM
    SUM --> COMBINED
    
    COMBINED --> APPLY
    PT -.base model.-> APPLY
    APPLY --> MOD
    
    MOD --> EVAL1
    MOD --> EVAL2
    MOD --> EVALN
    
    EVAL1 --> RESULTS
    EVAL2 --> RESULTS
    EVALN --> RESULTS
```

**Sources:** [README.md:109-136](), [src/task_vectors.py:25-39]()

---

### TaskVector Addition Implementation

The `TaskVector` class implements addition through two methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__add__` | `def __add__(self, other)` | Implements the `+` operator for pairwise addition |
| `__radd__` | `def __radd__(self, other)` | Enables use with Python's built-in `sum()` function |

#### Pairwise Addition with `+` Operator

The `__add__` method implements element-wise addition of task vector components:

```mermaid
flowchart LR
    subgraph "TaskVector A"
        VA_DICT["self.vector<br/>{key: weight_diff}"]
    end
    
    subgraph "TaskVector B"
        VB_DICT["other.vector<br/>{key: weight_diff}"]
    end
    
    subgraph "Addition Logic"
        ITERATE["for key in self.vector"]
        CHECK["if key in other.vector"]
        ADD["new_vector[key] =<br/>self.vector[key] +<br/>other.vector[key]"]
    end
    
    subgraph "Result"
        NEW_TV["TaskVector(vector=new_vector)"]
    end
    
    VA_DICT --> ITERATE
    ITERATE --> CHECK
    VB_DICT --> CHECK
    CHECK --> ADD
    ADD --> NEW_TV
```

The implementation performs element-wise addition for all matching keys in the state dictionaries. If a key exists in one task vector but not the other, a warning is printed and the key is skipped.

**Sources:** [src/task_vectors.py:25-34]()

#### Aggregation with `sum()` Function

The `__radd__` method enables use of Python's built-in `sum()` function:

```python
# Works because __radd__ handles sum() initialization
task_vector_sum = sum(list_of_task_vectors)
```

The `__radd__` implementation handles two cases:
- When `other` is `None` or `0` (sum's initial value), it returns `self`
- When `other` is a `TaskVector`, it delegates to `__add__`

**Sources:** [src/task_vectors.py:36-39](), [README.md:52-59]()

---

## Complete Workflow

### Code Structure for Multi-Task Addition

```mermaid
graph TB
    subgraph "1. Configuration Setup"
        ARGS["parse_arguments()<br/>from args.py"]
        CONFIG["Configure:<br/>- args.data_location<br/>- args.model<br/>- args.save<br/>- datasets list"]
    end
    
    subgraph "2. Checkpoint Path Construction"
        PT_PATH["pretrained_checkpoint =<br/>f'checkpoints/{model}/zeroshot.pt'"]
        FT_PATHS["finetuned_checkpoints = [<br/>f'checkpoints/{model}/{ds}/finetuned.pt'<br/>for ds in datasets]"]
    end
    
    subgraph "3. Task Vector Creation"
        TV_LIST["task_vectors = [<br/>TaskVector(PT_PATH, ft_path)<br/>for ft_path in FT_PATHS]"]
    end
    
    subgraph "4. Addition Operation"
        TV_SUM["task_vector_sum = sum(task_vectors)<br/>or<br/>tv[0] + tv[1] + ... + tv[n]"]
    end
    
    subgraph "5. Model Modification"
        APPLY["image_encoder =<br/>task_vector_sum.apply_to(<br/>pretrained_checkpoint,<br/>scaling_coef=0.8)"]
    end
    
    subgraph "6. Multi-Task Evaluation"
        EVAL_LOOP["for dataset in datasets:<br/>eval_single_dataset(<br/>image_encoder, dataset, args)"]
    end
    
    ARGS --> CONFIG
    CONFIG --> PT_PATH
    CONFIG --> FT_PATHS
    PT_PATH --> TV_LIST
    FT_PATHS --> TV_LIST
    TV_LIST --> TV_SUM
    TV_SUM --> APPLY
    APPLY --> EVAL_LOOP
```

**Sources:** [README.md:109-136]()

---

### Step-by-Step Process

#### Step 1: Prepare Fine-Tuned Checkpoints

Before creating task vectors, you must have:
- One pretrained checkpoint (typically `zeroshot.pt`)
- Multiple fine-tuned checkpoints, one per task

See [Fine-tuning Models](#6.1) for the fine-tuning process and [Creating Task Vectors from Checkpoints](#7.1) for checkpoint preparation.

#### Step 2: Create Individual Task Vectors

```python
from task_vectors import TaskVector

datasets = ['MNIST', 'RESISC45', 'Cars', 'DTD']
pretrained_checkpoint = 'checkpoints/ViT-L-14/zeroshot.pt'

task_vectors = [
    TaskVector(
        pretrained_checkpoint, 
        f'checkpoints/ViT-L-14/{dataset}/finetuned.pt'
    )
    for dataset in datasets
]
```

This list comprehension creates a `TaskVector` instance for each dataset, computing weight differences between the pretrained and fine-tuned models.

**Sources:** [README.md:124-128]()

#### Step 3: Sum the Task Vectors

Two equivalent approaches exist:

**Approach A: Using `sum()`**
```python
task_vector_sum = sum(task_vectors)
```

**Approach B: Using `+` operators**
```python
task_vector_sum = task_vectors[0] + task_vectors[1] + task_vectors[2] + task_vectors[3]
```

Both approaches produce identical results, but `sum()` is more concise for multiple task vectors.

**Sources:** [README.md:130](), [README.md:52-59]()

#### Step 4: Apply to Pretrained Model

```python
image_encoder = task_vector_sum.apply_to(
    pretrained_checkpoint, 
    scaling_coef=0.8
)
```

The `apply_to` method modifies the pretrained model weights by adding the scaled task vector. The `scaling_coef` parameter controls the magnitude of the modification (see Scaling Coefficient Considerations below).

**Sources:** [README.md:132](), [src/task_vectors.py:49-61]()

#### Step 5: Evaluate on All Tasks

```python
from eval import eval_single_dataset
from args import parse_arguments

args = parse_arguments()
args.data_location = '/path/to/data'
args.model = 'ViT-L-14'

for dataset in datasets:
    eval_single_dataset(image_encoder, dataset, args)
```

The evaluation loop measures performance on each task independently, allowing assessment of the multi-task model's capabilities.

**Sources:** [README.md:134-136]()

---

## Practical Example: Two-Task Addition

### Complete Code Example

The following example from the README demonstrates adding task vectors for MNIST and RESISC45:

```python
import torch
from task_vectors import TaskVector
from eval import eval_single_dataset
from args import parse_arguments

# Config
datasets = ['MNIST', 'RESISC45']
model = 'ViT-L-14'
args = parse_arguments()
args.data_location = '/path/to/data'
args.model = model
args.save = f'checkpoints/{model}'
pretrained_checkpoint = f'checkpoints/{model}/zeroshot.pt'

# Create the task vectors
task_vectors = [
    TaskVector(pretrained_checkpoint, f'checkpoints/{model}/{dataset}/finetuned.pt')
    for dataset in datasets
]
# Sum the task vectors
task_vector_sum = sum(task_vectors)
# Apply the resulting task vector
image_encoder = task_vector_sum.apply_to(pretrained_checkpoint, scaling_coef=0.8)
# Evaluate
for dataset in datasets:
    eval_single_dataset(image_encoder, dataset, args)
```

**Sources:** [README.md:109-136]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant TaskVector
    participant ImageEncoder
    participant eval_single_dataset
    
    User->>TaskVector: TaskVector(pretrained, mnist_finetuned)
    TaskVector-->>User: task_vector_mnist
    
    User->>TaskVector: TaskVector(pretrained, resisc_finetuned)
    TaskVector-->>User: task_vector_resisc
    
    User->>TaskVector: sum([task_vector_mnist, task_vector_resisc])
    TaskVector->>TaskVector: __radd__ initialized
    TaskVector->>TaskVector: __add__ called pairwise
    TaskVector-->>User: task_vector_sum
    
    User->>TaskVector: task_vector_sum.apply_to(pretrained, 0.8)
    TaskVector->>ImageEncoder: Load pretrained checkpoint
    TaskVector->>TaskVector: Compute new weights:<br/>pretrained + 0.8 * task_vector_sum
    TaskVector->>ImageEncoder: load_state_dict(new_weights)
    TaskVector-->>User: modified_image_encoder
    
    User->>eval_single_dataset: evaluate(encoder, 'MNIST', args)
    eval_single_dataset-->>User: MNIST accuracy
    
    User->>eval_single_dataset: evaluate(encoder, 'RESISC45', args)
    eval_single_dataset-->>User: RESISC45 accuracy
```

**Sources:** [README.md:109-136](), [src/task_vectors.py:25-61]()

---

## Scaling Coefficient Considerations

### Role of `scaling_coef`

The `scaling_coef` parameter in the `apply_to` method controls the magnitude of the task vector's effect:

```python
new_state_dict[key] = pretrained_state_dict[key] + scaling_coef * self.vector[key]
```

| Coefficient Value | Effect | Use Case |
|-------------------|--------|----------|
| `scaling_coef = 0.0` | No modification | Baseline (equivalent to pretrained model) |
| `scaling_coef = 0.5` | Half-strength application | Conservative multi-task integration |
| `scaling_coef = 0.8` | Strong application | Typical multi-task setting (README example) |
| `scaling_coef = 1.0` | Full-strength application | Maximum task vector influence |
| `scaling_coef > 1.0` | Amplified effect | Experimental extrapolation |

**Sources:** [src/task_vectors.py:49-61](), [README.md:132]()

### Choosing Appropriate Scaling

For multi-task addition, the scaling coefficient typically requires tuning based on:

1. **Number of Tasks**: More task vectors may require smaller coefficients to prevent interference
2. **Task Similarity**: Related tasks may tolerate higher coefficients
3. **Desired Balance**: Lower coefficients preserve more pretrained model behavior
4. **Empirical Performance**: Evaluation on validation sets guides final selection

The README example uses `scaling_coef=0.8`, which provides strong task vector influence while maintaining stability.

**Sources:** [README.md:132]()

---

## Performance Characteristics

### Multi-Task vs. Single-Task Models

Task vector addition produces models with different characteristics than individual task vectors:

```mermaid
graph LR
    subgraph "Single-Task Models"
        ST1["Apply TaskVector_A:<br/>High performance on Task A<br/>Pretrained performance on Task B"]
        ST2["Apply TaskVector_B:<br/>Pretrained performance on Task A<br/>High performance on Task B"]
    end
    
    subgraph "Multi-Task Model"
        MT["Apply (TaskVector_A + TaskVector_B):<br/>Improved performance on Task A<br/>Improved performance on Task B<br/>(typically lower than single-task)"]
    end
    
    ST1 -.trade-off.-> MT
    ST2 -.trade-off.-> MT
```

**Trade-offs:**
- Multi-task models generally achieve lower peak performance on individual tasks compared to single-task models
- Multi-task models provide improved average performance across all tasks
- Multi-task models require only one set of weights, reducing storage and deployment complexity

**Sources:** [README.md:6](), [README.md:15]()

---

## Integration with Evaluation Pipeline

### Connecting to `eval_single_dataset`

The evaluation function [src/eval.py]() provides standardized performance measurement:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `eval_single_dataset` | Evaluate model on single dataset | `image_encoder`, `dataset_name`, `args` |

The function handles:
1. Loading the appropriate dataset through the registry (see [Dataset Registry](#5.1))
2. Creating data loaders with correct preprocessing
3. Running inference over all test samples
4. Computing accuracy metrics

**Sources:** [README.md:134-136]()

### Results Collection

For systematic multi-task evaluation:

```python
results = {}
for dataset in datasets:
    accuracy = eval_single_dataset(image_encoder, dataset, args)
    results[dataset] = accuracy

# Average performance across tasks
avg_accuracy = sum(results.values()) / len(results)
```

This pattern enables quantitative comparison between multi-task models and alternative approaches (single-task models, traditional multi-task training, etc.).

**Sources:** [README.md:134-136]()

---

## Related Operations

### Comparison with Other Task Vector Operations

| Operation | Syntax | Purpose | Page Reference |
|-----------|--------|---------|----------------|
| **Addition** | `tv_a + tv_b` or `sum([tv_a, tv_b, ...])` | Multi-task learning | This page (7.3) |
| **Negation** | `-tv` | Degrade task performance | [Negating Task Vectors](#7.2) |
| **Analogy** | `tv_c + tv_b - tv_a` | Transfer knowledge via analogy | [Task Analogies](#7.4) |

Each operation serves a distinct purpose in the task arithmetic paradigm, with addition specifically enabling multi-task capabilities without joint training.

**Sources:** [README.md:45-66]()

---

# Page: Task Analogies

# Task Analogies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/task_vectors.py](src/task_vectors.py)

</details>



## Purpose and Scope

This document explains how to use task vector arithmetic to perform **analogy operations** of the form "A is to B as C is to D" (A:B :: C:D). Task analogies enable transferring knowledge from three related tasks to improve performance on a fourth task, even when no training data from the fourth task is available.

For basic task vector creation and arithmetic operations, see [Creating Task Vectors from Checkpoints](#7.1) and [Arithmetic Operations](#3.3). For combining multiple tasks through simple addition, see [Multi-Task Learning via Addition](#7.3).

**Sources:** README.md:1-137, src/task_vectors.py:1-63

---

## Analogy Concept

Task analogies leverage structural relationships between tasks. When four tasks form an analogy relationship (A:B :: C:D), the transformation from A to B is analogous to the transformation from C to D. By computing task vectors for three of these tasks (A, B, C), we can synthesize a task vector that improves performance on the fourth task (D).

### Common Analogy Patterns

| Analogy Type | Example | Application |
|--------------|---------|-------------|
| **Cross-Dataset Transfer** | Supervised-A : Unsupervised-A :: Supervised-B : Unsupervised-B | Transfer supervision style across datasets |
| **Cross-Objective Transfer** | Dataset-X with Loss-1 : Dataset-X with Loss-2 :: Dataset-Y with Loss-1 : Dataset-Y with Loss-2 | Transfer optimization objective across datasets |
| **Domain Adaptation** | Source-Labeled : Source-Unlabeled :: Target-Labeled : Target-Unlabeled | Adapt models to new domains |

**Sources:** README.md:6-15

---

## Analogy Operation Formula

The analogy operation follows the algebraic relationship:

```
D_vector = C_vector + B_vector - A_vector
```

Where:
- **A_vector**: Task vector for task A (baseline reference)
- **B_vector**: Task vector for task B (transformed reference)
- **C_vector**: Task vector for task C (baseline target)
- **D_vector**: Synthesized task vector for task D (transformed target)

### Conceptual Diagram: Analogy Relationship

```mermaid
graph TB
    subgraph "Reference Domain"
        A["Task A<br/>(baseline)"]
        B["Task B<br/>(transformed)"]
        TV_A["TaskVector A<br/>= FT_A - Pretrained"]
        TV_B["TaskVector B<br/>= FT_B - Pretrained"]
        TRANS_AB["Transformation<br/>A → B"]
    end
    
    subgraph "Target Domain"
        C["Task C<br/>(baseline)"]
        D["Task D<br/>(unknown)"]
        TV_C["TaskVector C<br/>= FT_C - Pretrained"]
        TV_D["TaskVector D<br/>(synthesized)"]
        TRANS_CD["Transformation<br/>C → D<br/>(analogous to A → B)"]
    end
    
    subgraph "Analogy Computation"
        FORMULA["D = C + B - A"]
    end
    
    A --> TV_A
    B --> TV_B
    TV_A --> TRANS_AB
    TV_B --> TRANS_AB
    
    C --> TV_C
    D -.inferred.-> TV_D
    TV_C --> TRANS_CD
    TV_D -.synthesized.-> TRANS_CD
    
    TV_A --> FORMULA
    TV_B --> FORMULA
    TV_C --> FORMULA
    FORMULA --> TV_D
    
    TRANS_AB -.analogous to.-> TRANS_CD
```

**Sources:** README.md:15, README.md:61-66

---

## Implementation in Code

### Basic Analogy Operation

The `TaskVector` class supports analogy operations through its arithmetic operators [src/task_vectors.py:25-47]().

```python
from task_vectors import TaskVector

# Load checkpoints for tasks A, B, C
pretrained = 'checkpoints/ViT-L-14/zeroshot.pt'
task_vector_A = TaskVector(pretrained, 'checkpoints/taskA/finetuned.pt')
task_vector_B = TaskVector(pretrained, 'checkpoints/taskB/finetuned.pt')
task_vector_C = TaskVector(pretrained, 'checkpoints/taskC/finetuned.pt')

# Compute analogy: D = C + B - A
task_vector_D = task_vector_C + task_vector_B - task_vector_A
```

### Code Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant TV_A as "TaskVector A"
    participant TV_B as "TaskVector B"
    participant TV_C as "TaskVector C"
    participant NEG as "__neg__()<br/>[task_vectors.py:41-47]"
    participant ADD as "__add__()<br/>[task_vectors.py:25-34]"
    participant TV_D as "TaskVector D<br/>(synthesized)"
    participant APPLY as "apply_to()<br/>[task_vectors.py:49-61]"
    participant Model as "Modified Model"
    
    User->>TV_A: Create from checkpoints
    User->>TV_B: Create from checkpoints
    User->>TV_C: Create from checkpoints
    
    User->>TV_A: -task_vector_A
    TV_A->>NEG: Call __neg__()
    NEG-->>User: Negated vector
    
    User->>TV_C: task_vector_C + task_vector_B
    TV_C->>ADD: Call __add__(task_vector_B)
    ADD-->>User: Intermediate sum
    
    User->>ADD: + (-task_vector_A)
    ADD-->>TV_D: Final analogy vector
    
    User->>TV_D: apply_to(pretrained, scaling_coef)
    TV_D->>APPLY: Modify pretrained weights
    APPLY-->>Model: Return modified model
```

**Sources:** src/task_vectors.py:4-61, README.md:61-66

---

## Detailed Example: Cross-Dataset Transfer

This example demonstrates transferring a learning paradigm (e.g., supervised vs. unsupervised) from one dataset to another.

### Setup

Assume we have:
- **Task A**: Supervised learning on Dataset 1
- **Task B**: Unsupervised learning on Dataset 1
- **Task C**: Supervised learning on Dataset 2
- **Task D**: Unsupervised learning on Dataset 2 (target we want to improve)

### Implementation

```python
import torch
from task_vectors import TaskVector
from eval import eval_single_dataset
from args import parse_arguments

# Configuration
model = 'ViT-L-14'
args = parse_arguments()
args.data_location = '/path/to/data'
args.model = model
pretrained_checkpoint = f'checkpoints/{model}/zeroshot.pt'

# Define checkpoint paths for the four tasks
checkpoints = {
    'A': f'checkpoints/{model}/dataset1_supervised/finetuned.pt',
    'B': f'checkpoints/{model}/dataset1_unsupervised/finetuned.pt',
    'C': f'checkpoints/{model}/dataset2_supervised/finetuned.pt',
    # Note: No checkpoint for D - we synthesize it
}

# Create task vectors for A, B, C
task_vector_A = TaskVector(pretrained_checkpoint, checkpoints['A'])
task_vector_B = TaskVector(pretrained_checkpoint, checkpoints['B'])
task_vector_C = TaskVector(pretrained_checkpoint, checkpoints['C'])

# Compute analogy: D = C + B - A
task_vector_D = task_vector_C + task_vector_B - task_vector_A

# Apply to pretrained model with scaling
image_encoder = task_vector_D.apply_to(
    pretrained_checkpoint, 
    scaling_coef=0.5
)

# Evaluate on target task D (dataset2 unsupervised)
eval_single_dataset(image_encoder, 'Dataset2', args)
```

### Operation Breakdown Table

| Step | Operation | Code | Result |
|------|-----------|------|--------|
| 1 | Load task vectors | `TaskVector(pretrained, finetuned)` | Three task vectors A, B, C |
| 2 | Negate A | `-task_vector_A` | Inverted direction of task A |
| 3 | Add C and B | `task_vector_C + task_vector_B` | Combined effects of C and B |
| 4 | Subtract A | `+ (-task_vector_A)` | Remove A's influence, yielding D |
| 5 | Apply to model | `task_vector_D.apply_to(pretrained, scaling_coef)` | Modified model for task D |

**Sources:** README.md:61-66, src/task_vectors.py:25-61

---

## Weight Space Operations

The analogy operation manipulates model weights directly. For each parameter in the model:

```
new_weight[key] = pretrained[key] + scaling_coef * (C[key] + B[key] - A[key])
```

### Weight Modification Diagram

```mermaid
graph TB
    subgraph "Pretrained Model"
        PT["Pretrained Weights<br/>pretrained_state_dict"]
    end
    
    subgraph "Task Vectors"
        VA["vector_A<br/>{key: weight_diff_A}"]
        VB["vector_B<br/>{key: weight_diff_B}"]
        VC["vector_C<br/>{key: weight_diff_C}"]
    end
    
    subgraph "Arithmetic [task_vectors.py:25-47]"
        NEG["__neg__(vector_A)<br/>new_vector[key] = -vector[key]"]
        ADD1["__add__(vector_C, vector_B)<br/>new_vector[key] = C[key] + B[key]"]
        ADD2["__add__(result, -vector_A)<br/>new_vector[key] = prev[key] + (-A[key])"]
        VD["vector_D<br/>{key: C[key] + B[key] - A[key]}"]
    end
    
    subgraph "Application [task_vectors.py:49-61]"
        APPLY["apply_to(pretrained, scaling_coef)<br/>new_state_dict[key] = pretrained[key] + scaling_coef * vector_D[key]"]
        MODEL["Modified Model<br/>for Task D"]
    end
    
    VA --> NEG
    VC --> ADD1
    VB --> ADD1
    NEG --> ADD2
    ADD1 --> ADD2
    ADD2 --> VD
    
    PT --> APPLY
    VD --> APPLY
    APPLY --> MODEL
```

**Sources:** src/task_vectors.py:41-61

---

## Complete Workflow

### Step-by-Step Process

```mermaid
flowchart TD
    START["Start: Define Analogy<br/>A:B :: C:D"]
    
    subgraph "Step 1: Fine-tune Models"
        FT_A["Fine-tune on Task A<br/>(e.g., supervised dataset1)"]
        FT_B["Fine-tune on Task B<br/>(e.g., unsupervised dataset1)"]
        FT_C["Fine-tune on Task C<br/>(e.g., supervised dataset2)"]
        CKPT["Save Checkpoints<br/>finetuned_A.pt, finetuned_B.pt, finetuned_C.pt"]
    end
    
    subgraph "Step 2: Create Task Vectors"
        TV_A["TaskVector(pretrained, finetuned_A)"]
        TV_B["TaskVector(pretrained, finetuned_B)"]
        TV_C["TaskVector(pretrained, finetuned_C)"]
    end
    
    subgraph "Step 3: Compute Analogy"
        ANALOG["D = C + B - A"]
    end
    
    subgraph "Step 4: Apply and Evaluate"
        APPLY["apply_to(pretrained, scaling_coef)"]
        EVAL["eval_single_dataset(model, dataset_D)"]
    end
    
    START --> FT_A
    START --> FT_B
    START --> FT_C
    FT_A --> CKPT
    FT_B --> CKPT
    FT_C --> CKPT
    
    CKPT --> TV_A
    CKPT --> TV_B
    CKPT --> TV_C
    
    TV_A --> ANALOG
    TV_B --> ANALOG
    TV_C --> ANALOG
    
    ANALOG --> APPLY
    APPLY --> EVAL
```

**Sources:** README.md:61-137, src/task_vectors.py:4-61

---

## Scaling Coefficient

The `scaling_coef` parameter in `apply_to()` [src/task_vectors.py:49-61]() controls the magnitude of the analogy effect:

| Scaling Coefficient | Effect | Use Case |
|---------------------|--------|----------|
| `0.0` | No modification | Baseline (pretrained model) |
| `0.3 - 0.5` | Conservative transfer | When tasks are loosely related |
| `0.8 - 1.0` | Strong transfer | When tasks are closely related |
| `> 1.0` | Amplified transfer | Experimental, may cause instability |

### Finding Optimal Scaling

```python
import torch
from task_vectors import TaskVector
from eval import eval_single_dataset

# Create analogy task vector
task_vector_D = task_vector_C + task_vector_B - task_vector_A

# Test multiple scaling coefficients
scaling_coefs = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
results = {}

for coef in scaling_coefs:
    image_encoder = task_vector_D.apply_to(pretrained_checkpoint, scaling_coef=coef)
    accuracy = eval_single_dataset(image_encoder, target_dataset, args)
    results[coef] = accuracy
    print(f"Scaling {coef}: {accuracy:.2%}")

# Select best scaling coefficient
best_coef = max(results, key=results.get)
```

**Sources:** src/task_vectors.py:49-61, README.md:100, README.md:132

---

## Key Implementation Details

### Vector Arithmetic Operators

The `TaskVector` class implements Python magic methods for arithmetic [src/task_vectors.py:25-47]():

| Operator | Method | Implementation |
|----------|--------|----------------|
| Addition | `__add__(self, other)` | Element-wise addition of weight differences |
| Right Addition | `__radd__(self, other)` | Supports `sum()` function |
| Negation | `__neg__(self)` | Element-wise negation of weight differences |
| Subtraction | N/A (derived) | Computed as `A + (-B)` |

### State Dict Handling

Task vectors store weight differences as dictionaries [src/task_vectors.py:12-23]():

```python
# Internal structure of task_vector.vector
{
    'encoder.layer1.weight': tensor(...),  # Difference for this parameter
    'encoder.layer2.bias': tensor(...),    # Difference for this parameter
    ...
}
```

Integer and uint8 parameters are excluded [src/task_vectors.py:21-23]() to avoid non-differentiable parameters.

**Sources:** src/task_vectors.py:4-61

---

## Evaluation Strategy

After computing and applying an analogy task vector, evaluate performance to validate the transfer:

```python
from eval import eval_single_dataset

# Apply analogy task vector
modified_model = task_vector_D.apply_to(pretrained_checkpoint, scaling_coef=0.5)

# Evaluate on target task D
target_accuracy = eval_single_dataset(modified_model, 'Dataset2', args)

# Evaluate on control tasks to ensure no degradation
control_accuracy_A = eval_single_dataset(modified_model, 'Dataset1', args)
control_accuracy_C = eval_single_dataset(modified_model, 'Dataset2_Supervised', args)

print(f"Target Task D: {target_accuracy:.2%}")
print(f"Control Task A: {control_accuracy_A:.2%}")
print(f"Control Task C: {control_accuracy_C:.2%}")
```

### Evaluation Metrics

| Metric | Description | Expected Result |
|--------|-------------|-----------------|
| **Target Task Accuracy** | Performance on task D | Improved over baseline |
| **Control Task Accuracy** | Performance on tasks A, B, C | Maintained or slightly degraded |
| **Transfer Efficiency** | Target improvement / control degradation | High ratio indicates successful transfer |

**Sources:** README.md:101-103, README.md:133-135

---

## Advantages and Limitations

### Advantages

| Advantage | Description |
|-----------|-------------|
| **No Training Data Required** | Synthesize task D vector without any data from task D |
| **Efficient Knowledge Transfer** | Leverage three related tasks to improve a fourth |
| **Compositional Reasoning** | Combine task transformations algebraically |
| **Interpretable Operations** | Clear algebraic relationship: D = C + B - A |

### Limitations

| Limitation | Mitigation Strategy |
|------------|---------------------|
| **Requires Analogy Structure** | Carefully select tasks with true analogy relationships |
| **Performance Depends on Task Similarity** | Use scaling coefficient to control transfer magnitude |
| **May Not Outperform Direct Training** | Best for scenarios where task D data is unavailable |
| **Requires Three Auxiliary Checkpoints** | Plan fine-tuning experiments to create necessary vectors |

**Sources:** README.md:6-15, src/task_vectors.py:4-61

---

## Summary

Task analogies enable transferring knowledge across related tasks using the formula **D = C + B - A**, where the transformation from A to B is analogous to the transformation from C to D. This technique is implemented through simple arithmetic operations on `TaskVector` objects [src/task_vectors.py:25-47](), applied to pretrained models via `apply_to()` [src/task_vectors.py:49-61](), and is particularly valuable when training data for the target task D is unavailable or limited.

For more information on:
- Creating task vectors: see [Creating Task Vectors from Checkpoints](#7.1)
- Basic arithmetic operations: see [Arithmetic Operations](#3.3)
- Multi-task combination: see [Multi-Task Learning via Addition](#7.3)

**Sources:** README.md:1-137, src/task_vectors.py:1-63

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/modeling.py](src/modeling.py)

</details>



This page covers advanced features and optimization techniques in the task_vectors repository. Topics include feature caching for accelerated training, multi-head classifiers for handling multiple tasks simultaneously, and guidance for extending the system with custom datasets. For basic usage of task vectors and arithmetic operations, see [Core Concepts](#3). For standard dataset management, see [Dataset Management](#5).

---

## Feature Caching and Optimization

The repository implements a feature caching system to avoid redundant feature extraction during training and evaluation. When training classification heads on top of frozen image encoders, extracting features repeatedly is computationally expensive. The caching system extracts features once and persists them to disk for reuse.

### Feature Caching Architecture

```mermaid
flowchart TB
    subgraph "Dataset Loading"
        DS["Dataset<br/>(e.g., CIFAR10)"]
        DL["DataLoader"]
    end
    
    subgraph "Feature Extraction Decision"
        CHECK{"Cache exists<br/>at cache_dir?"}
        ENCODER["ImageEncoder.forward()"]
        HELPER["get_features_helper()"]
    end
    
    subgraph "Cache Storage"
        CACHE_DIR["cache_dir/<br/>DatasetName/<br/>train|val/"]
        FEAT_FILE["features.pt"]
        LABEL_FILE["labels.pt"]
        META_FILE["metadata.pt"]
    end
    
    subgraph "Feature Dataset"
        FD["FeatureDataset"]
        FD_LOADER["Cached DataLoader"]
    end
    
    subgraph "Training"
        HEAD["ClassificationHead"]
        OPT["Optimizer"]
    end
    
    DS --> DL
    DL --> CHECK
    
    CHECK -->|"No cache"| ENCODER
    CHECK -->|"Cache exists"| FD
    
    ENCODER --> HELPER
    HELPER -->|"Extract features<br/>with torch.no_grad()"| CACHE_DIR
    
    CACHE_DIR --> FEAT_FILE
    CACHE_DIR --> LABEL_FILE
    CACHE_DIR --> META_FILE
    
    FEAT_FILE --> FD
    LABEL_FILE --> FD
    META_FILE --> FD
    
    FD --> FD_LOADER
    FD_LOADER --> HEAD
    HEAD --> OPT
```

**Feature Caching Workflow**

**Sources:** [src/datasets/common.py:94-118](), [src/datasets/common.py:120-131](), [src/datasets/common.py:133-139]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `get_features()` | Main caching coordinator; checks for cached features and either loads or extracts them | [src/datasets/common.py:94-118]() |
| `get_features_helper()` | Performs actual feature extraction with DataParallel support | [src/datasets/common.py:64-92]() |
| `FeatureDataset` | Wraps cached features as a PyTorch `Dataset` | [src/datasets/common.py:120-131]() |
| `get_dataloader()` | Factory function that returns either cached or standard dataloader | [src/datasets/common.py:133-139]() |
| `ImageEncoder.cache_dir` | Directory path for storing/loading cached features | [src/modeling.py:21]() |

### Caching Process

The caching mechanism follows this sequence:

```mermaid
sequenceDiagram
    participant Caller
    participant get_features
    participant Filesystem
    participant get_features_helper
    participant ImageEncoder
    participant DataLoader
    
    Caller->>get_features: get_features(is_train, image_encoder, dataset, device)
    
    get_features->>get_features: "Construct cache path:<br/>cache_dir/DatasetName/train|val"
    
    get_features->>Filesystem: "glob(cache_dir/*)"
    
    alt Cache exists
        Filesystem-->>get_features: "List of cached files"
        get_features->>Filesystem: "torch.load(features.pt)"
        get_features->>Filesystem: "torch.load(labels.pt)"
        Filesystem-->>get_features: "Cached data"
    else No cache
        get_features->>get_features_helper: "get_features_helper(image_encoder, dataloader, device)"
        get_features_helper->>ImageEncoder: "DataParallel wrap"
        
        loop For each batch
            get_features_helper->>DataLoader: "Get batch"
            DataLoader-->>get_features_helper: "images, labels, metadata"
            get_features_helper->>ImageEncoder: "encode_image(images)"
            ImageEncoder-->>get_features_helper: "features"
            get_features_helper->>get_features_helper: "Append to lists"
        end
        
        get_features_helper-->>get_features: "all_data dict"
        get_features->>Filesystem: "os.makedirs(cache_dir)"
        get_features->>Filesystem: "torch.save(features, cache_dir/features.pt)"
        get_features->>Filesystem: "torch.save(labels, cache_dir/labels.pt)"
    end
    
    get_features-->>Caller: "Return data dict"
```

**Feature Caching Sequence**

**Sources:** [src/datasets/common.py:94-118](), [src/datasets/common.py:64-92]()

### Usage Example

To enable feature caching, provide a `cache_dir` argument when creating the `ImageEncoder`:

```python
# Example: Enable caching (referenced in code)
args.cache_dir = '/path/to/cache'  # Set cache directory
image_encoder = ImageEncoder(args)  # Encoder with caching enabled

# The caching system automatically:
# 1. Checks /path/to/cache/CIFAR10/train/ for existing features
# 2. If not found, extracts features and saves them
# 3. If found, loads cached features (much faster)
```

The cache directory structure follows this pattern:

```
cache_dir/
├── CIFAR10/
│   ├── train/
│   │   ├── features.pt
│   │   ├── labels.pt
│   │   └── image_paths.pt
│   └── val/
│       ├── features.pt
│       └── labels.pt
├── MNIST/
│   ├── train/
│   └── val/
└── ...
```

### Performance Benefits

| Scenario | Without Caching | With Caching |
|----------|----------------|--------------|
| First training run | Full feature extraction required | Full feature extraction required + save to disk |
| Subsequent runs | Full feature extraction repeated | Load from disk (10-100× faster) |
| Multiple experiments with same encoder | N × extraction time | 1 × extraction time + (N-1) × load time |
| Hyperparameter tuning | Wasteful re-extraction | Efficient cached loading |

The caching system is particularly beneficial when:
- Training multiple classification heads on the same encoder
- Performing hyperparameter searches
- Running repeated evaluations
- Working with large datasets where feature extraction is slow

**Sources:** [src/datasets/common.py:64-139](), [src/modeling.py:8-32]()

---

## Multi-Head Classification

The `MultiHeadImageClassifier` enables a single image encoder to support multiple classification tasks simultaneously. Instead of creating separate models for each task, multiple classification heads share the same encoder backbone.

### Architecture Comparison

```mermaid
graph TB
    subgraph "Standard ImageClassifier"
        IMG1["Input Image"]
        ENC1["ImageEncoder"]
        HEAD1["ClassificationHead<br/>(Task A)"]
        OUT1["Output: Task A"]
        
        IMG1 --> ENC1
        ENC1 --> HEAD1
        HEAD1 --> OUT1
    end
    
    subgraph "MultiHeadImageClassifier"
        IMG2["Input Image"]
        ENC2["Shared ImageEncoder"]
        
        HEAD2A["ClassificationHead[0]<br/>(Task A)"]
        HEAD2B["ClassificationHead[1]<br/>(Task B)"]
        HEAD2C["ClassificationHead[2]<br/>(Task C)"]
        
        OUT2A["Output: Task A"]
        OUT2B["Output: Task B"]
        OUT2C["Output: Task C"]
        
        IMG2 --> ENC2
        ENC2 --> HEAD2A
        ENC2 --> HEAD2B
        ENC2 --> HEAD2C
        HEAD2A --> OUT2A
        HEAD2B --> OUT2B
        HEAD2C --> OUT2C
    end
```

**Single-Head vs Multi-Head Architecture**

**Sources:** [src/modeling.py:82-111](), [src/modeling.py:113-143]()

### MultiHeadImageClassifier Implementation

The `MultiHeadImageClassifier` class extends the standard classifier to support multiple heads:

| Component | Standard `ImageClassifier` | `MultiHeadImageClassifier` |
|-----------|---------------------------|----------------------------|
| Encoder | Single `ImageEncoder` | Single shared `ImageEncoder` |
| Head(s) | Single `ClassificationHead` | `torch.nn.ModuleList` of heads |
| Forward signature | `forward(inputs)` | `forward(inputs, head_idx)` |
| Use case | Single task | Multiple tasks with shared features |

**Key Methods:**

```python
# Constructor (referenced from code)
MultiHeadImageClassifier(image_encoder, classification_heads)
# - image_encoder: Shared ImageEncoder instance
# - classification_heads: List of ClassificationHead instances

# Forward pass (referenced from code)
forward(inputs, head_idx)
# - inputs: Batch of images
# - head_idx: Integer index selecting which head to use
# Returns: Outputs from the selected classification head

# Freeze all heads (referenced from code)
freeze_head()
# Sets requires_grad=False for all classification heads
```

**Sources:** [src/modeling.py:113-143]()

### Multi-Head Workflow

```mermaid
flowchart LR
    subgraph "Setup"
        ENCODER["Create ImageEncoder"]
        HEADS["Create multiple<br/>ClassificationHeads"]
        MULTI["MultiHeadImageClassifier<br/>(encoder, heads)"]
    end
    
    subgraph "Training/Inference"
        INPUT["Input Batch"]
        SELECT["Select head_idx"]
        FORWARD["multi_classifier.forward<br/>(input, head_idx)"]
        ENCODE["encoder.forward(input)"]
        HEAD_SELECT["heads[head_idx].forward<br/>(features)"]
        OUTPUT["Task-specific output"]
    end
    
    ENCODER --> MULTI
    HEADS --> MULTI
    
    INPUT --> SELECT
    SELECT --> FORWARD
    FORWARD --> ENCODE
    ENCODE --> HEAD_SELECT
    HEAD_SELECT --> OUTPUT
```

**Multi-Head Classification Workflow**

**Sources:** [src/modeling.py:113-143]()

### Use Cases

**1. Multi-Task Learning**

Train a single encoder on multiple tasks simultaneously:

```python
# Example workflow (referenced from code structure)
# Create encoder
image_encoder = ImageEncoder(args)

# Create classification heads for different tasks
head_cifar = build_classification_head(args, 'CIFAR10', image_encoder)
head_mnist = build_classification_head(args, 'MNIST', image_encoder)
head_cars = build_classification_head(args, 'Cars', image_encoder)

# Create multi-head classifier
multi_classifier = MultiHeadImageClassifier(
    image_encoder,
    [head_cifar, head_mnist, head_cars]
)

# Training loop (conceptual)
for batch_cifar, batch_mnist, batch_cars in zip(loader_cifar, loader_mnist, loader_cars):
    # Train on CIFAR10
    output = multi_classifier(batch_cifar['images'], head_idx=0)
    loss_cifar = criterion(output, batch_cifar['labels'])
    
    # Train on MNIST
    output = multi_classifier(batch_mnist['images'], head_idx=1)
    loss_mnist = criterion(output, batch_mnist['labels'])
    
    # Train on Cars
    output = multi_classifier(batch_cars['images'], head_idx=2)
    loss_cars = criterion(output, batch_cars['labels'])
    
    total_loss = loss_cifar + loss_mnist + loss_cars
    total_loss.backward()
```

**2. Task Vector Evaluation**

Evaluate a task vector's effect across multiple tasks without creating separate models:

```python
# Apply task vector to shared encoder
task_vector.apply_to(multi_classifier.image_encoder, scaling_coef=0.8)

# Evaluate on all tasks
for idx, dataset_name in enumerate(['CIFAR10', 'MNIST', 'Cars']):
    dataset = get_dataset(dataset_name, ...)
    accuracy = evaluate(multi_classifier, dataset, head_idx=idx)
```

**3. Memory-Efficient Multi-Task Storage**

Store one encoder + multiple small heads instead of multiple full models:

| Approach | Storage Cost |
|----------|--------------|
| N separate `ImageClassifier` models | N × (encoder + head) |
| One `MultiHeadImageClassifier` | 1 × encoder + N × head |
| Space savings | Significant, since encoder >> head typically |

**Sources:** [src/modeling.py:113-143]()

---

## Adding Custom Datasets

The repository uses a registry pattern to manage datasets. To add a custom dataset, implement a dataset class that conforms to the expected interface and register it.

### Dataset Interface Requirements

```mermaid
classDiagram
    class CustomDataset {
        +__init__(preprocess, location, batch_size)
        +train_loader : DataLoader
        +test_loader : DataLoader
        +classnames : List[str]
        +template : List[str] or str
    }
    
    class ImageFolderWithPaths {
        +__init__(path, transform, flip_label_prob)
        +__getitem__(index) : dict
    }
    
    class DatasetRegistry {
        +get_dataset(name, preprocess, location, batch_size)
        <<registry>>
    }
    
    DatasetRegistry --> CustomDataset : instantiates
    CustomDataset --> ImageFolderWithPaths : may use
```

**Custom Dataset Class Structure**

**Sources:** [src/datasets/common.py:26-48](), [src/datasets/registry.py]()

### Required Components

A custom dataset must provide:

| Component | Type | Purpose | Example |
|-----------|------|---------|---------|
| `train_loader` | `torch.utils.data.DataLoader` | DataLoader for training set | Batch size, shuffle, workers |
| `test_loader` | `torch.utils.data.DataLoader` | DataLoader for test/validation set | Batch size, no shuffle |
| `classnames` | `List[str]` | Human-readable class names | `['dog', 'cat', 'bird']` |
| `template` | `List[str]` or `str` | Text templates for zero-shot classification | See [Templates](#5.4) |

### Implementation Pattern

```python
# Conceptual example based on existing dataset implementations
import os
from torch.utils.data import DataLoader
from src.datasets.common import ImageFolderWithPaths

class MyCustomDataset:
    def __init__(self, preprocess, location, batch_size=128):
        """
        Args:
            preprocess: Transform/preprocessing function
            location: Root directory path for dataset
            batch_size: Batch size for dataloaders
        """
        # Define paths
        train_dir = os.path.join(location, 'train')
        test_dir = os.path.join(location, 'test')
        
        # Create datasets using ImageFolderWithPaths
        # This automatically creates dict batches with 'images', 'labels', 'image_paths'
        train_dataset = ImageFolderWithPaths(train_dir, transform=preprocess)
        test_dataset = ImageFolderWithPaths(test_dir, transform=preprocess)
        
        # Create dataloaders
        self.train_loader = DataLoader(
            train_dataset,
            batch_size=batch_size,
            shuffle=True,
            num_workers=4,
            pin_memory=True
        )
        self.test_loader = DataLoader(
            test_dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=4,
            pin_memory=True
        )
        
        # Define class names (must match directory names in ImageFolder)
        self.classnames = ['class_a', 'class_b', 'class_c']
        
        # Define template(s) for zero-shot classification
        # Can be a single string or list of strings
        self.template = [
            'a photo of a {}.',
            'an image of a {}.',
        ]
```

**Sources:** [src/datasets/common.py:26-48](), [src/datasets/registry.py]()

### Using ImageFolderWithPaths

The `ImageFolderWithPaths` utility extends `torchvision.datasets.ImageFolder` with additional features:

```mermaid
graph LR
    subgraph "Standard ImageFolder"
        IF["ImageFolder"]
        IF_OUT["Returns:<br/>(image, label)"]
    end
    
    subgraph "ImageFolderWithPaths"
        IFWP["ImageFolderWithPaths"]
        IFWP_OUT["Returns:<br/>{{'images': image,<br/>'labels': label,<br/>'image_paths': path}}"]
    end
    
    subgraph "Additional Features"
        FLIP["Label flipping<br/>for robustness testing"]
    end
    
    IF --> IF_OUT
    IFWP --> IFWP_OUT
    IFWP --> FLIP
```

**ImageFolderWithPaths Features**

Key features:

1. **Dictionary output format**: Returns dict with keys `'images'`, `'labels'`, `'image_paths'` instead of tuple
2. **Image path tracking**: Provides file path for each sample (useful for debugging/visualization)
3. **Label flipping**: Supports `flip_label_prob` parameter for noise injection during training

**Sources:** [src/datasets/common.py:26-48]()

### Dataset Directory Structure

For `ImageFolderWithPaths` to work correctly, organize your dataset as:

```
dataset_root/
├── train/
│   ├── class_a/
│   │   ├── image001.jpg
│   │   ├── image002.jpg
│   │   └── ...
│   ├── class_b/
│   │   ├── image001.jpg
│   │   └── ...
│   └── class_c/
│       └── ...
└── test/
    ├── class_a/
    ├── class_b/
    └── class_c/
```

The class names are automatically inferred from subdirectory names. Ensure your `classnames` attribute matches these directory names.

### Integration with Registry

After implementing your dataset class, integrate it with the dataset registry to make it available throughout the system. This typically involves:

1. **Create the dataset file**: Place implementation in `src/datasets/my_custom_dataset.py`
2. **Import in registry**: Add import statement in `src/datasets/registry.py`
3. **Register the dataset**: Add entry to the registry mapping

The registry pattern allows datasets to be instantiated by name:

```python
# Usage after registration
dataset = get_dataset(
    'MyCustomDataset',
    preprocess=preprocess_fn,
    location='/path/to/dataset',
    batch_size=128
)
```

**Sources:** [src/datasets/common.py:26-48](), [src/datasets/registry.py]()

### Advanced: Custom Data Loading

For datasets that don't fit the `ImageFolder` pattern, implement custom data loading:

```python
# Example: Custom loader for non-standard format
from torch.utils.data import Dataset
import your_data_format_library

class CustomFormatDataset(Dataset):
    def __init__(self, path, transform):
        self.data = your_data_format_library.load(path)
        self.transform = transform
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        image = self.data[idx]['image']
        label = self.data[idx]['label']
        
        if self.transform:
            image = self.transform(image)
        
        # Return dict format to match expected interface
        return {
            'images': image,
            'labels': label,
            'image_paths': self.data[idx]['path']
        }

class MyCustomFormatDataset:
    def __init__(self, preprocess, location, batch_size=128):
        train_dataset = CustomFormatDataset(
            os.path.join(location, 'train.dat'),
            transform=preprocess
        )
        test_dataset = CustomFormatDataset(
            os.path.join(location, 'test.dat'),
            transform=preprocess
        )
        
        self.train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        self.test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        self.classnames = ['class_a', 'class_b']
        self.template = 'a photo of a {}.'
```

### Batch Format Utility

The `maybe_dictionarize()` function normalizes batch formats across different dataset implementations:

```mermaid
flowchart TB
    INPUT["Batch from DataLoader"]
    CHECK{"Is batch<br/>already dict?"}
    
    LEN2["len(batch) == 2"]
    LEN3["len(batch) == 3"]
    ERROR["ValueError"]
    
    DICT2["{{'images': batch[0],<br/>'labels': batch[1]}}"]
    DICT3["{{'images': batch[0],<br/>'labels': batch[1],<br/>'metadata': batch[2]}}"]
    
    OUTPUT["Standardized dict"]
    
    INPUT --> CHECK
    CHECK -->|"Yes"| OUTPUT
    CHECK -->|"No"| LEN2
    LEN2 -->|"Yes"| DICT2
    LEN2 -->|"No"| LEN3
    LEN3 -->|"Yes"| DICT3
    LEN3 -->|"No"| ERROR
    DICT2 --> OUTPUT
    DICT3 --> OUTPUT
```

**Batch Format Normalization**

Use this utility if your custom dataset returns tuples instead of dicts:

```python
from src.datasets.common import maybe_dictionarize

# In training loop
for batch in dataloader:
    batch = maybe_dictionarize(batch)
    # Now batch is guaranteed to be a dict with 'images' and 'labels' keys
    images = batch['images']
    labels = batch['labels']
```

**Sources:** [src/datasets/common.py:50-62]()

---

## Summary

This page covered three advanced topics:

1. **Feature Caching**: Accelerates training by extracting and persisting image features, avoiding redundant computation across multiple training runs
2. **Multi-Head Classification**: Enables efficient multi-task learning and evaluation by sharing a single encoder across multiple classification heads
3. **Custom Datasets**: Provides patterns and utilities for extending the system with new datasets using the registry pattern and `ImageFolderWithPaths`

These features enable efficient experimentation, reduced computational costs, and extensibility of the task vectors framework.

**Sources:** [src/datasets/common.py](), [src/modeling.py]()

---

# Page: Feature Caching and Optimization

# Feature Caching and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/heads.py](src/heads.py)

</details>



## Purpose and Scope

This document explains the feature caching system that optimizes repeated feature extraction operations in the task_vectors repository. Feature caching is a performance optimization technique that pre-computes and persists image encoder outputs to disk, avoiding redundant forward passes through the encoder network during training and evaluation.

The caching system is primarily implemented in [src/datasets/common.py]() and is designed to work seamlessly with the dataset management system (see [Dataset Registry](#5.1)) and model architecture (see [ImageEncoder](#4.1)).

---

## System Overview

The feature caching system operates on a simple principle: when using a pretrained image encoder, the features extracted from a given image are deterministic and can be computed once and reused. This is particularly beneficial when:

- Fine-tuning only the classification head while keeping the encoder frozen
- Running multiple experiments on the same dataset with the same encoder
- Evaluating models repeatedly during hyperparameter tuning

The system automatically detects when features are cached and loads them from disk, falling back to on-the-fly extraction when no cache is available.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Input Layer"
        DL["DataLoader<br/>(raw images)"]
        IE["ImageEncoder<br/>(frozen pretrained)"]
    end
    
    subgraph "Caching System"
        GF["get_features()<br/>lines 94-117"]
        GFH["get_features_helper()<br/>lines 64-91"]
        CD["Cache Directory<br/>{cache_dir}/{dataset}/{split}/"]
    end
    
    subgraph "Cached Data Layer"
        FD["FeatureDataset<br/>lines 120-130"]
        CF["Cached Files<br/>features.pt<br/>labels.pt<br/>image_paths.pt"]
    end
    
    subgraph "Output Layer"
        FDL["Feature DataLoader<br/>(pre-computed features)"]
    end
    
    DL --> GFH
    IE --> GFH
    GFH --> GF
    
    GF -->|"cache miss"| GFH
    GF -->|"check cache"| CD
    CD -->|"cache hit"| CF
    CF --> GF
    
    GF -->|"save to cache"| CD
    GF --> FD
    FD --> FDL
    
    IE -.cache_dir attribute.-> CD
```

**Sources:** [src/datasets/common.py:64-139]()

---

## Cache Directory Structure

When feature caching is enabled, the system organizes cached features in a hierarchical directory structure:

```
{cache_dir}/
├── CIFAR10/
│   ├── train/
│   │   ├── features.pt
│   │   ├── labels.pt
│   │   └── image_paths.pt
│   └── val/
│       ├── features.pt
│       └── labels.pt
├── ImageNet/
│   ├── train/
│   └── val/
└── Cars/
    ├── train/
    └── val/
```

| Path Component | Description |
|---------------|-------------|
| `{cache_dir}` | Base cache directory, configured via `ImageEncoder.cache_dir` |
| `{dataset}` | Dataset class name (e.g., `CIFAR10`, `ImageNet`) |
| `{split}` | Data split: `train` or `val` |
| `*.pt` | Individual cache files for different data fields |

The cache directory is determined by the `cache_dir` attribute of the `ImageEncoder` instance passed to the caching functions.

**Sources:** [src/datasets/common.py:97-99]()

---

## Feature Extraction Process

### Feature Extraction Helper

The `get_features_helper()` function performs the actual feature extraction from raw images:

```mermaid
graph LR
    subgraph "get_features_helper Flow"
        Input["Input:<br/>image_encoder<br/>dataloader<br/>device"]
        Setup["Setup:<br/>Move to device<br/>DataParallel wrap<br/>Set to eval mode"]
        Loop["Iterate batches:<br/>Extract features<br/>Collect metadata"]
        Output["Output:<br/>all_data dict<br/>(features, labels, etc.)"]
    end
    
    Input --> Setup
    Setup --> Loop
    Loop --> Output
```

**Key Implementation Details:**

- **Line 67-68:** The image encoder is moved to the specified device and wrapped with `torch.nn.DataParallel` for multi-GPU support
- **Line 69:** Sets the encoder to evaluation mode (`eval()`) to disable dropout and batch normalization updates
- **Line 71-86:** Iterates through batches, extracting features and collecting all metadata
- **Line 74:** Performs the forward pass: `features = image_encoder(batch['images'].cuda())`
- **Line 76:** Features are moved to CPU to avoid GPU memory buildup
- **Line 87-90:** Concatenates all batched data into single tensors and converts to numpy arrays

**Sources:** [src/datasets/common.py:64-91]()

---

## Caching Logic

### Main Caching Function

The `get_features()` function implements the caching logic with cache checking and conditional extraction:

```mermaid
flowchart TD
    Start["get_features()<br/>(is_train, image_encoder,<br/>dataset, device)"]
    CheckDir{"cache_dir<br/>is not None?"}
    CheckFiles{"Cached files<br/>exist?"}
    LoadCache["Load from cache:<br/>torch.load(file)<br/>for each .pt file"]
    ExtractFeatures["Extract features:<br/>get_features_helper()"]
    SaveCache["Save to cache:<br/>torch.save(val, path)"]
    Return["Return data dict"]
    
    Start --> CheckDir
    CheckDir -->|"Yes"| CheckFiles
    CheckDir -->|"No"| ExtractFeatures
    CheckFiles -->|"Yes"| LoadCache
    CheckFiles -->|"No"| ExtractFeatures
    LoadCache --> Return
    ExtractFeatures --> CheckDir2{"cache_dir<br/>exists?"}
    CheckDir2 -->|"Yes"| SaveCache
    CheckDir2 -->|"No"| Return
    SaveCache --> Return
```

**Cache Hit Path (Lines 100-106):**

When cached features are found:
1. Constructs cache directory path: `{cache_dir}/{dataset_name}/{split}`
2. Uses `glob.glob()` to find all cached files in the directory
3. Loads each cached file using `torch.load()`
4. Returns the reconstructed data dictionary

**Cache Miss Path (Lines 107-117):**

When no cache exists:
1. Retrieves the appropriate dataloader from the dataset (`train_loader` or `test_loader`)
2. Calls `get_features_helper()` to extract features
3. If `cache_dir` is set, creates the cache directory with `os.makedirs(cache_dir, exist_ok=True)`
4. Saves each field in the data dictionary to a separate `.pt` file
5. Returns the extracted data

**Sources:** [src/datasets/common.py:94-117]()

---

## FeatureDataset Class

The `FeatureDataset` class wraps cached features into a PyTorch `Dataset` interface:

| Method | Description |
|--------|-------------|
| `__init__(is_train, image_encoder, dataset, device)` | Calls `get_features()` to load or extract features |
| `__len__()` | Returns the number of feature samples |
| `__getitem__(idx)` | Returns a dictionary containing features and metadata for a single sample |

**Key Implementation Details:**

- **Line 122:** Stores the complete data dictionary from `get_features()`
- **Line 129:** Converts numpy features back to PyTorch tensors with `.float()` type
- **Line 128:** Indexes all data fields consistently to maintain alignment

The class enables seamless integration with PyTorch's `DataLoader` for efficient batching and shuffling of cached features.

**Sources:** [src/datasets/common.py:120-130]()

---

## DataLoader Integration

### Unified DataLoader Creation

The `get_dataloader()` function provides a unified interface for creating dataloaders with or without feature caching:

```mermaid
graph TD
    Input["get_dataloader()<br/>(dataset, is_train,<br/>args, image_encoder)"]
    CheckEncoder{"image_encoder<br/>is not None?"}
    CreateFeatureDataset["Create FeatureDataset:<br/>FeatureDataset(is_train,<br/>image_encoder,<br/>dataset, device)"]
    CreateFeatureLoader["Create DataLoader:<br/>batch_size from args<br/>shuffle=is_train"]
    UseRegularLoader["Use regular loader:<br/>dataset.train_loader or<br/>dataset.test_loader"]
    Return["Return dataloader"]
    
    Input --> CheckEncoder
    CheckEncoder -->|"Yes (use caching)"| CreateFeatureDataset
    CheckEncoder -->|"No (raw images)"| UseRegularLoader
    CreateFeatureDataset --> CreateFeatureLoader
    CreateFeatureLoader --> Return
    UseRegularLoader --> Return
```

**Usage Pattern:**

- **With caching:** Pass an `ImageEncoder` instance with a configured `cache_dir`
- **Without caching:** Pass `None` as the `image_encoder` argument

This design allows the rest of the codebase to use a single function call regardless of whether features are cached.

**Sources:** [src/datasets/common.py:133-139]()

---

## Usage in Training and Evaluation

### Enabling Feature Caching

To enable feature caching, the `ImageEncoder` must be instantiated with a `cache_dir` attribute. This is typically configured through command-line arguments or configuration files.

**Example workflow:**

1. Create an `ImageEncoder` with caching enabled
2. Pass it to `get_dataloader()` when setting up training/evaluation
3. The system automatically handles cache checking, feature extraction, and storage

### Cache Behavior Table

| Scenario | Cache Directory | Cached Files | Behavior |
|----------|----------------|--------------|----------|
| First run | Set | Not present | Extract features, save to cache |
| Subsequent run | Set | Present | Load from cache, skip extraction |
| Caching disabled | `None` | N/A | Always extract features on-the-fly |
| Partial cache | Set | Some present | Load cached, extract missing |

**Sources:** [src/datasets/common.py:94-139]()

---

## Data Structure Format

### Cached Data Dictionary

The data dictionary returned by `get_features()` and used by `FeatureDataset` contains the following fields:

| Key | Type | Description |
|-----|------|-------------|
| `features` | `numpy.ndarray` or `torch.Tensor` | Extracted image features from the encoder |
| `labels` | `numpy.ndarray` or `torch.Tensor` | Ground truth labels for classification |
| `image_paths` | `list[str]` | File paths to original images (when available) |
| `metadata` | `numpy.ndarray` (optional) | Additional metadata from the dataset |

**Field Processing:**

- **Lines 87-90:** Tensor fields are concatenated and converted to numpy arrays
- **Line 76:** Features are moved to CPU to prevent GPU memory accumulation
- **Lines 78-85:** Non-tensor metadata (like paths) is collected in lists

**Sources:** [src/datasets/common.py:64-91]()

---

## Performance Considerations

### When to Use Feature Caching

**Recommended scenarios:**

- **Frozen encoder training:** When fine-tuning only the classification head
- **Repeated experiments:** Running multiple trials on the same dataset
- **Hyperparameter tuning:** When the encoder weights remain constant
- **Large datasets:** Where feature extraction is a bottleneck

**Not recommended scenarios:**

- **Encoder fine-tuning:** When the encoder weights are being updated
- **Limited disk space:** Cached features can consume significant storage
- **Single-use experiments:** When features won't be reused

### Performance Impact

| Metric | Without Caching | With Caching (Cache Hit) |
|--------|-----------------|-------------------------|
| Feature extraction time | Full forward pass per epoch | One-time initial extraction |
| GPU memory usage | Higher (images + gradients) | Lower (only classifier) |
| Disk I/O | Image loading | Feature loading (typically smaller) |
| Storage requirements | Dataset size | Dataset size + feature size |

**Trade-offs:**

- **Disk space:** Cached features require additional storage roughly proportional to `num_samples × feature_dim × 4 bytes` (for float32)
- **Initial overhead:** First run with caching enabled takes longer due to feature extraction and disk writes
- **Subsequent speedup:** Cache hits eliminate encoder forward passes, significantly speeding up training

**Sources:** [src/datasets/common.py:64-139]()

---

## Implementation Details

### Multi-GPU Support

The feature extraction process supports multi-GPU parallelization:

```python
# Line 68: Wrap encoder with DataParallel
image_encoder = torch.nn.DataParallel(
    image_encoder, 
    device_ids=[x for x in range(torch.cuda.device_count())]
)
```

This automatically distributes batches across available GPUs during feature extraction.

### Memory Management

To prevent GPU memory overflow during large-scale feature extraction:

- **Line 76:** Features are immediately moved to CPU: `all_data['features'].append(features.cpu())`
- **Line 71:** `torch.no_grad()` context manager disables gradient computation
- **Line 69:** Evaluation mode prevents unnecessary computation in batch normalization and dropout layers

### Batch Processing

The system uses `maybe_dictionarize()` to normalize batch formats:

- **Lines 50-61:** Converts tuple batches to dictionary format
- **Line 73:** Ensures consistent dictionary access: `batch['images'].cuda()`

This allows the caching system to work with datasets that return data in different formats.

**Sources:** [src/datasets/common.py:50-91]()

---

## Relationship to Classification Head Caching

While feature caching stores extracted image features, classification heads can also be cached separately using the system in [src/heads.py]():

```mermaid
graph LR
    subgraph "Two-Level Caching"
        Features["Feature Caching<br/>(ImageEncoder outputs)"]
        Heads["Head Caching<br/>(Zero-shot weights)"]
    end
    
    subgraph "Benefits"
        F1["Skip encoder<br/>forward passes"]
        F2["Skip text<br/>encoding"]
    end
    
    Features --> F1
    Heads --> F2
```

Both caching mechanisms work independently and can be used together for maximum performance optimization. See [Classification Heads](#4.2) for details on classification head caching.

**Sources:** [src/datasets/common.py:94-139](), [src/heads.py:54-65]()

---

# Page: Multi-Head Classification

# Multi-Head Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heads.py](src/heads.py)
- [src/modeling.py](src/modeling.py)

</details>



## Purpose and Scope

This document describes the `MultiHeadImageClassifier` class and the multi-head classification pattern used in the task_vectors repository. Multi-head classification enables a single shared image encoder to perform multiple classification tasks by attaching multiple task-specific classification heads.

For information about the standard single-head classifier, see [ImageClassifier and MultiHeadImageClassifier](#4.3). For details on how classification heads are built from text embeddings, see [Classification Heads](#4.2).

**Sources:** [src/modeling.py:113-142]()

---

## Overview

Multi-head classification is an architectural pattern where:

1. **One shared ImageEncoder** extracts features from input images
2. **Multiple ClassificationHead instances** are attached to the encoder, one per task
3. **Task selection** happens at inference time by specifying which head to use

This pattern is useful when training on multiple tasks simultaneously or when evaluating a single feature extractor across multiple classification tasks without switching models.

```mermaid
graph LR
    Input["Input Image"]
    Encoder["ImageEncoder<br/>(Shared)"]
    Head0["ClassificationHead 0<br/>(Task A)"]
    Head1["ClassificationHead 1<br/>(Task B)"]
    Head2["ClassificationHead 2<br/>(Task C)"]
    Out0["Output A"]
    Out1["Output B"]
    Out2["Output C"]
    
    Input --> Encoder
    Encoder --> Head0
    Encoder --> Head1
    Encoder --> Head2
    Head0 --> Out0
    Head1 --> Out1
    Head2 --> Out2
```

**Diagram: Multi-Head Architecture Pattern**

The shared encoder computes features once, then different heads apply task-specific transformations. At inference time, `head_idx` selects which head to use.

**Sources:** [src/modeling.py:113-142]()

---

## The MultiHeadImageClassifier Class

The `MultiHeadImageClassifier` class is implemented in [src/modeling.py:113-142]() and provides the multi-head classification functionality.

### Class Structure

| Component | Type | Description |
|-----------|------|-------------|
| `image_encoder` | `ImageEncoder` | Shared feature extractor (see [ImageEncoder](#4.1)) |
| `classification_heads` | `torch.nn.ModuleList` | List of `ClassificationHead` instances, one per task |
| `train_preprocess` | Transform | Training image preprocessing pipeline from encoder |
| `val_preprocess` | Transform | Validation image preprocessing pipeline from encoder |

### Initialization

```python
# From src/modeling.py:114-120
def __init__(self, image_encoder, classification_heads):
    super().__init__()
    self.image_encoder = image_encoder
    self.classification_heads = torch.nn.ModuleList(classification_heads)
    if self.image_encoder is not None:
        self.train_preprocess = self.image_encoder.train_preprocess
        self.val_preprocess = self.image_encoder.val_preprocess
```

The constructor takes:
- `image_encoder`: An `ImageEncoder` instance wrapping an OpenCLIP model
- `classification_heads`: A list of `ClassificationHead` instances

**Sources:** [src/modeling.py:113-120]()

---

## Forward Pass and Head Selection

The forward pass differs from `ImageClassifier` by requiring a `head_idx` parameter to select which classification head to apply.

```mermaid
sequenceDiagram
    participant Input as "inputs (images)"
    participant Encoder as "image_encoder"
    participant Heads as "classification_heads[head_idx]"
    participant Output as "outputs (logits)"
    
    Input->>Encoder: forward(inputs)
    Encoder-->>Heads: features
    Heads->>Heads: normalize features
    Heads->>Heads: linear transformation
    Heads-->>Output: logits
```

**Diagram: Forward Pass with Head Selection**

### Forward Method Implementation

From [src/modeling.py:127-130]():

```python
def forward(self, inputs, head_idx):
    features = self.image_encoder(inputs)
    outputs = self.classification_heads[head_idx](features)
    return outputs
```

### Key Characteristics

1. **Single Feature Extraction**: `image_encoder(inputs)` is called once, regardless of which head is used
2. **Head Selection**: `head_idx` is an integer index selecting from `classification_heads`
3. **Per-Head Transformation**: Each head applies its own linear transformation to the shared features
4. **Normalization**: If the head's `normalize=True`, features are L2-normalized before transformation (see [src/modeling.py:64-67]())

**Example Usage:**
```python
# Assuming multi_head_classifier has 3 heads for tasks 0, 1, 2
logits_task_0 = multi_head_classifier(images, head_idx=0)
logits_task_1 = multi_head_classifier(images, head_idx=1)
logits_task_2 = multi_head_classifier(images, head_idx=2)
```

**Sources:** [src/modeling.py:127-133]()

---

## Head Management

### Freezing Classification Heads

The `freeze_head` method freezes all classification heads, preventing gradient updates during training. This is useful when you want to train only the image encoder.

From [src/modeling.py:122-125]():

```python
def freeze_head(self):
    for idx in range(len(self.classification_heads)):
        self.classification_heads[idx].weight.requires_grad_(False)
        self.classification_heads[idx].bias.requires_grad_(False)
```

This iterates through all heads and sets `requires_grad=False` for both weight and bias parameters.

### Accessing Individual Heads

```python
# Access a specific head
first_head = multi_head_classifier.classification_heads[0]

# Number of heads
num_heads = len(multi_head_classifier.classification_heads)

# Iterate through all heads
for idx, head in enumerate(multi_head_classifier.classification_heads):
    # Process each head
    pass
```

**Sources:** [src/modeling.py:122-125](), [src/modeling.py:117]()

---

## Comparison: MultiHeadImageClassifier vs ImageClassifier

| Aspect | `ImageClassifier` | `MultiHeadImageClassifier` |
|--------|------------------|---------------------------|
| **Location** | [src/modeling.py:82-110]() | [src/modeling.py:113-142]() |
| **Classification Heads** | Single `ClassificationHead` | List of `ClassificationHead` (ModuleList) |
| **Forward Signature** | `forward(inputs)` | `forward(inputs, head_idx)` |
| **Head Selection** | N/A (only one head) | Required `head_idx` parameter |
| **Feature Extraction** | Once per forward pass | Once per forward pass (shared) |
| **Use Case** | Single task classification | Multiple task classification |
| **Freeze Method** | Freezes one head | Freezes all heads |

```mermaid
graph TB
    subgraph "ImageClassifier"
        IE1["ImageEncoder"]
        CH1["ClassificationHead"]
        IE1 --> CH1
    end
    
    subgraph "MultiHeadImageClassifier"
        IE2["ImageEncoder<br/>(Shared)"]
        CH2A["ClassificationHead[0]"]
        CH2B["ClassificationHead[1]"]
        CH2C["ClassificationHead[2]"]
        IE2 --> CH2A
        IE2 --> CH2B
        IE2 --> CH2C
    end
```

**Diagram: Architecture Comparison**

**Sources:** [src/modeling.py:82-110](), [src/modeling.py:113-142]()

---

## Building Multi-Head Classifiers

While the repository provides helper functions for building single classification heads (see [src/heads.py:54-65]()), multi-head classifiers are typically constructed manually:

```python
# Example construction pattern
from src.modeling import ImageEncoder, MultiHeadImageClassifier
from src.heads import get_classification_head

# Create shared encoder
image_encoder = ImageEncoder(args, keep_lang=False)

# Build heads for multiple datasets
head_cars = get_classification_head(args, 'Cars')
head_dtd = get_classification_head(args, 'DTD')
head_cifar10 = get_classification_head(args, 'CIFAR10')

# Construct multi-head classifier
multi_head_classifier = MultiHeadImageClassifier(
    image_encoder=image_encoder,
    classification_heads=[head_cars, head_dtd, head_cifar10]
)

# Use with head selection
logits_cars = multi_head_classifier(images, head_idx=0)
logits_dtd = multi_head_classifier(images, head_idx=1)
logits_cifar = multi_head_classifier(images, head_idx=2)
```

**Sources:** [src/modeling.py:113-142](), [src/heads.py:54-65]()

---

## Use Cases for Multi-Head Classification

### 1. Multi-Task Training

Train a shared encoder on multiple tasks simultaneously, where each task has its own classification head. The encoder learns a unified representation useful across tasks.

```mermaid
graph TB
    Batch["Training Batch"]
    Encoder["Shared ImageEncoder"]
    Loss["Combined Loss"]
    
    Task1["Task 1 Head"]
    Task2["Task 2 Head"]
    Task3["Task 3 Head"]
    
    L1["Loss 1"]
    L2["Loss 2"]
    L3["Loss 3"]
    
    Batch --> Encoder
    Encoder --> Task1
    Encoder --> Task2
    Encoder --> Task3
    
    Task1 --> L1
    Task2 --> L2
    Task3 --> L3
    
    L1 --> Loss
    L2 --> Loss
    L3 --> Loss
```

**Diagram: Multi-Task Training Flow**

### 2. Efficient Multi-Dataset Evaluation

Evaluate a single encoder across multiple datasets without repeatedly loading different models. The encoder processes images once, then different heads provide task-specific predictions.

### 3. Task Vector Experiments

When applying task vectors to modify an encoder, evaluate the impact across multiple tasks efficiently:
- Apply a task vector to modify the encoder
- Evaluate on multiple tasks using their respective heads
- Compare performance without reloading models

### 4. Zero-Shot Capabilities Across Tasks

Build multiple zero-shot classification heads for different datasets (using text templates from [src/datasets/templates.py]()), attach them to a single pretrained encoder, and switch between tasks dynamically.

**Sources:** [src/modeling.py:113-142](), [src/heads.py:13-51](), [src/datasets/templates.py]()

---

## Saving and Loading

### Saving

```python
multi_head_classifier.save('path/to/multi_head_model.pt')
```

This uses [src/modeling.py:135-137]() to serialize the entire model including the encoder and all heads.

### Loading

```python
from src.modeling import MultiHeadImageClassifier

multi_head_classifier = MultiHeadImageClassifier.load('path/to/multi_head_model.pt')
```

This uses [src/modeling.py:139-142]() to deserialize the model.

**Note:** The serialization uses `utils.torch_save` and `utils.torch_load` utilities, which handle PyTorch object serialization.

**Sources:** [src/modeling.py:135-142]()

---

## Implementation Details

### ModuleList for Head Storage

The heads are stored in a `torch.nn.ModuleList` [src/modeling.py:117](), which:
- Properly registers all heads as submodules for PyTorch
- Ensures parameters from all heads are included in `model.parameters()`
- Enables correct serialization/deserialization
- Allows iteration and indexing: `classification_heads[idx]`

### Preprocessing Pipeline Inheritance

Both `MultiHeadImageClassifier` and `ImageClassifier` copy preprocessing pipelines from the encoder [src/modeling.py:118-120]():

```python
if self.image_encoder is not None:
    self.train_preprocess = self.image_encoder.train_preprocess
    self.val_preprocess = self.image_encoder.val_preprocess
```

This ensures that the classifier has the correct image transformations for the encoder's expected input format.

### Callable Interface

Like `ImageClassifier`, `MultiHeadImageClassifier` implements `__call__` [src/modeling.py:132-133]() to forward to the `forward` method, enabling Python's callable syntax:

```python
# These are equivalent
logits = multi_head_classifier.forward(images, 0)
logits = multi_head_classifier(images, 0)
```

**Sources:** [src/modeling.py:113-142](), [src/modeling.py:88-89]()

---

## Related Components

The multi-head classifier integrates with several other system components:

| Component | Purpose | Reference |
|-----------|---------|-----------|
| `ImageEncoder` | Provides the shared feature extractor | [ImageEncoder](#4.1) |
| `ClassificationHead` | Individual task-specific linear classifiers | [Classification Heads](#4.2) |
| `build_classification_head` | Constructs zero-shot heads from text templates | [src/heads.py:13-51]() |
| `get_classification_head` | Loads or builds heads with caching | [src/heads.py:54-65]() |
| Text Templates | Dataset-specific text prompts for zero-shot heads | [Text Templates for Zero-Shot Classification](#5.4) |

**Sources:** [src/modeling.py:113-142](), [src/heads.py]()

---

# Page: Adding Custom Datasets

# Adding Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/cifar10.py](src/datasets/cifar10.py)
- [src/datasets/common.py](src/datasets/common.py)
- [src/datasets/registry.py](src/datasets/registry.py)

</details>



This guide explains how to implement custom dataset loaders that integrate with the task vectors repository's dataset registry system. By following these patterns, custom datasets can seamlessly work with the training, evaluation, and task vector pipelines without modifying core code.

For information about the dataset registry system and how it manages existing datasets, see [Dataset Registry](#5.1). For details on common utilities like feature caching, see [Common Dataset Utilities](#5.2).

## Dataset Interface Requirements

All dataset classes in the repository follow a standardized interface pattern that enables automatic registration and integration with the training and evaluation pipelines.

### Required Attributes

Every dataset class must provide the following attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `train_dataset` | `torch.utils.data.Dataset` | PyTorch dataset for training data |
| `train_loader` | `torch.utils.data.DataLoader` | DataLoader for training batches |
| `test_dataset` | `torch.utils.data.Dataset` | PyTorch dataset for test/evaluation data |
| `test_loader` | `torch.utils.data.DataLoader` | DataLoader for test batches |
| `classnames` | `list[str]` | List of human-readable class names |

### Constructor Signature

The `__init__` method must accept these parameters in this order:

```python
def __init__(self, preprocess, location, batch_size=128, num_workers=16)
```

- `preprocess`: Torchvision transform for image preprocessing (typically from OpenCLIP)
- `location`: Root directory for storing/loading dataset files
- `batch_size`: Number of samples per batch
- `num_workers`: Number of worker processes for data loading

**Sources:** [src/datasets/cifar10.py:12-35](), [src/datasets/registry.py:27-34]()

## Dataset Class Structure

```mermaid
classDiagram
    class GenericDataset {
        +train_dataset: Dataset
        +train_loader: DataLoader
        +test_dataset: Dataset
        +test_loader: DataLoader
        +classnames: list
    }
    
    class CustomDataset {
        +__init__(preprocess, location, batch_size, num_workers)
        +train_dataset: Dataset
        +train_loader: DataLoader
        +test_dataset: Dataset
        +test_loader: DataLoader
        +classnames: list
    }
    
    class CIFAR10 {
        +__init__(preprocess, location, batch_size, num_workers)
        +train_dataset: PyTorchCIFAR10
        +train_loader: DataLoader
        +test_dataset: PyTorchCIFAR10
        +test_loader: DataLoader
        +classnames: list
    }
    
    class PyTorchDataset {
        <<PyTorch>>
        +__getitem__(index)
        +__len__()
    }
    
    GenericDataset <|.. CustomDataset : "implements interface"
    GenericDataset <|.. CIFAR10 : "implements interface"
    PyTorchDataset <|-- "train_dataset" : "uses"
    PyTorchDataset <|-- "test_dataset" : "uses"
```

**Diagram: Dataset Class Interface Pattern**

This diagram shows how custom datasets implement the `GenericDataset` interface. The `CIFAR10` class serves as a reference implementation, demonstrating how to structure the required attributes.

**Sources:** [src/datasets/registry.py:27-34](), [src/datasets/cifar10.py:12-36]()

## The Registry System

The dataset registry automatically discovers and registers dataset classes using Python's introspection capabilities.

### Registration Mechanism

```mermaid
flowchart TB
    ModuleImport["Import dataset modules<br/>(Cars, CIFAR10, CIFAR100, etc.)"]
    Inspect["inspect.getmembers(sys.modules[__name__], inspect.isclass)"]
    Registry["registry = {name: obj}"]
    GetDataset["get_dataset(dataset_name, ...)"]
    Lookup["registry[dataset_name]"]
    Instantiate["dataset_class(preprocess, location, ...)"]
    Return["Return dataset instance"]
    
    ModuleImport --> Inspect
    Inspect --> Registry
    GetDataset --> Lookup
    Lookup --> Instantiate
    Instantiate --> Return
    
    Registry -.provides.-> Lookup
```

**Diagram: Dataset Registry Auto-Discovery Flow**

The registry system uses `inspect.getmembers()` to automatically discover all classes in the datasets module. When `get_dataset()` is called, it looks up the class by name and instantiates it with the provided parameters.

**Sources:** [src/datasets/registry.py:22-24](), [src/datasets/registry.py:83-100]()

### Adding a Dataset to the Registry

To register a custom dataset:

1. **Create a new Python file** in `src/datasets/` (e.g., `src/datasets/mydataset.py`)
2. **Import the class** in `src/datasets/registry.py`
3. **The class is automatically registered** by the inspection mechanism

Example import statement in [src/datasets/registry.py:9-20]():

```python
from src.datasets.mydataset import MyDataset
```

The registry dictionary at [src/datasets/registry.py:22-24]() will automatically include `MyDataset` with key `"MyDataset"`.

**Sources:** [src/datasets/registry.py:1-24]()

## Implementation Patterns

### Pattern 1: Wrapping Existing PyTorch Datasets

The simplest pattern wraps an existing `torchvision.datasets` class. This is demonstrated by the `CIFAR10` implementation.

**Implementation Structure:**

```mermaid
flowchart LR
    Init["__init__(preprocess, location, ...)"]
    CreateTrain["PyTorchCIFAR10(root=location,<br/>train=True, transform=preprocess)"]
    CreateTest["PyTorchCIFAR10(root=location,<br/>train=False, transform=preprocess)"]
    WrapTrain["torch.utils.data.DataLoader(<br/>train_dataset, batch_size, shuffle=True)"]
    WrapTest["torch.utils.data.DataLoader(<br/>test_dataset, batch_size, shuffle=False)"]
    Classnames["self.classnames = test_dataset.classes"]
    
    Init --> CreateTrain
    Init --> CreateTest
    CreateTrain --> WrapTrain
    CreateTest --> WrapTest
    CreateTest --> Classnames
```

**Diagram: Standard PyTorch Dataset Wrapping Pattern**

**Reference Implementation (CIFAR10):**

The complete implementation is at [src/datasets/cifar10.py:12-36](). Key steps:

1. Instantiate the PyTorch dataset with `download=True` for automatic downloading
2. Pass the `preprocess` transform to the dataset constructor
3. Wrap datasets in `DataLoader` with appropriate `shuffle` settings
4. Extract classnames from the dataset's `classes` attribute

**Sources:** [src/datasets/cifar10.py:12-36]()

### Pattern 2: Image Folder Datasets

For datasets organized as directory structures (one folder per class), use the `ImageFolderWithPaths` utility.

**Directory Structure Expected:**

```
location/
├── train/
│   ├── class1/
│   │   ├── image1.jpg
│   │   ├── image2.jpg
│   ├── class2/
│   │   ├── image1.jpg
│   │   └── image2.jpg
└── test/
    ├── class1/
    └── class2/
```

**Implementation Pattern:**

The `ImageFolderWithPaths` class extends `torchvision.datasets.ImageFolder` with additional functionality:

- Returns dictionaries with keys `'images'`, `'labels'`, and `'image_paths'`
- Supports label noise injection via `flip_label_prob` parameter
- Compatible with the `maybe_dictionarize()` function used throughout the codebase

**Example Usage Pattern:**

```python
from src.datasets.common import ImageFolderWithPaths

class MyImageFolderDataset:
    def __init__(self, preprocess, location, batch_size=128, num_workers=16):
        train_path = os.path.join(location, 'train')
        test_path = os.path.join(location, 'test')
        
        self.train_dataset = ImageFolderWithPaths(train_path, transform=preprocess)
        self.test_dataset = ImageFolderWithPaths(test_path, transform=preprocess)
        
        self.train_loader = torch.utils.data.DataLoader(
            self.train_dataset, batch_size=batch_size, 
            shuffle=True, num_workers=num_workers
        )
        self.test_loader = torch.utils.data.DataLoader(
            self.test_dataset, batch_size=batch_size,
            shuffle=False, num_workers=num_workers
        )
        
        self.classnames = self.train_dataset.classes
```

**Sources:** [src/datasets/common.py:26-48]()

## Integration with Feature Caching

Custom datasets automatically support the feature caching system without additional implementation. The caching system extracts and stores image features to accelerate repeated training runs.

### How Feature Caching Works

```mermaid
sequenceDiagram
    participant Pipeline as "Training/Eval Pipeline"
    participant GetDataloader as "get_dataloader()"
    participant GetFeatures as "get_features()"
    participant Cache as "Cache Directory"
    participant Encoder as "ImageEncoder"
    participant Dataset as "Custom Dataset"
    
    Pipeline->>GetDataloader: "Request dataloader"
    GetDataloader->>GetFeatures: "is_train, image_encoder, dataset"
    
    alt Cache exists
        GetFeatures->>Cache: "Check cache_dir/{DatasetName}/{split}/*"
        Cache-->>GetFeatures: "Load cached features"
    else Cache missing
        GetFeatures->>Dataset: "Get train_loader or test_loader"
        Dataset-->>GetFeatures: "DataLoader"
        GetFeatures->>Encoder: "Extract features from batches"
        Encoder-->>GetFeatures: "Feature tensors"
        GetFeatures->>Cache: "Save features to cache_dir"
    end
    
    GetFeatures->>Pipeline: "FeatureDataset"
```

**Diagram: Feature Caching Integration Flow**

The caching system uses the dataset class name (`type(dataset).__name__`) to organize cached features. Custom datasets benefit from this automatically if the `ImageEncoder` has a `cache_dir` configured.

**Cache Directory Structure:**

```
cache_dir/
├── CIFAR10/
│   ├── train/
│   │   ├── features.pt
│   │   └── labels.pt
│   └── val/
│       ├── features.pt
│       └── labels.pt
└── MyCustomDataset/
    ├── train/
    └── val/
```

The dataset class name is extracted at [src/datasets/common.py:96]() using `type(dataset).__name__`, which returns the class name string.

**Sources:** [src/datasets/common.py:94-117](), [src/datasets/common.py:120-131](), [src/datasets/common.py:133-139]()

## Batch Format Requirements

The dataset's data loaders must return batches in one of two formats, which are automatically normalized by the `maybe_dictionarize()` function.

### Supported Batch Formats

| Format | Structure | Converted To |
|--------|-----------|--------------|
| **Tuple (2 elements)** | `(images, labels)` | `{'images': images, 'labels': labels}` |
| **Tuple (3 elements)** | `(images, labels, metadata)` | `{'images': images, 'labels': labels, 'metadata': metadata}` |
| **Dictionary** | `{'images': images, 'labels': labels, ...}` | Unchanged |

The normalization happens at [src/datasets/common.py:50-61]() and is applied throughout the training and evaluation pipelines.

**Requirements:**
- The `'images'` key must contain image tensors with shape `(batch_size, channels, height, width)`
- The `'labels'` key must contain integer class labels with shape `(batch_size,)`
- Additional keys (e.g., `'image_paths'`, `'metadata'`) are preserved but optional

**Sources:** [src/datasets/common.py:50-61]()

## Validation Split Support

The registry system supports automatic creation of validation splits from training data using the `Val` suffix naming convention.

### Validation Split Mechanism

```mermaid
flowchart TB
    Request["get_dataset('MNISTVal', ...)"]
    CheckRegistry{"'MNISTVal' in registry?"}
    CheckSuffix{"dataset_name.endswith('Val')?"}
    BaseDataset["Get base dataset: 'MNIST'"]
    Split["split_train_into_train_val(base_dataset, ...)"]
    RandomSplit["torch.utils.data.random_split(train_dataset, lengths)"]
    CreateNew["Create new GenericDataset subclass"]
    WrapLoaders["Create train_loader and test_loader"]
    Return["Return new dataset"]
    
    Request --> CheckRegistry
    CheckRegistry -->|Yes| DirectReturn["Return registry['MNISTVal']"]
    CheckRegistry -->|No| CheckSuffix
    CheckSuffix -->|Yes| BaseDataset
    BaseDataset --> Split
    Split --> RandomSplit
    RandomSplit --> CreateNew
    CreateNew --> WrapLoaders
    WrapLoaders --> Return
```

**Diagram: Validation Split Generation Flow**

To use validation splits with a custom dataset, users can request `'MyDatasetVal'` instead of `'MyDataset'`. The system:

1. Detects the `Val` suffix at [src/datasets/registry.py:84]()
2. Loads the base dataset (`'MyDataset'`)
3. Splits the training set into train/val using `random_split()` at [src/datasets/registry.py:49-53]()
4. Creates a new dataset class dynamically at [src/datasets/registry.py:60-61]()

**Configuration Parameters:**
- `val_fraction`: Proportion of training data for validation (default: 0.1)
- `max_val_samples`: Maximum number of validation samples (default: 5000)
- `seed`: Random seed for reproducible splits (default: 0)

These are set in the `get_dataset()` call at [src/datasets/registry.py:83]().

**Sources:** [src/datasets/registry.py:36-80](), [src/datasets/registry.py:83-100]()

## Implementation Checklist

When implementing a custom dataset, verify these requirements:

### Required Components

- [ ] **Class name**: Choose a descriptive, CamelCase name
- [ ] **Import**: Add import statement to `src/datasets/registry.py`
- [ ] **Constructor**: Implement `__init__(self, preprocess, location, batch_size=128, num_workers=16)`
- [ ] **Training data**: Set `self.train_dataset` and `self.train_loader`
- [ ] **Test data**: Set `self.test_dataset` and `self.test_loader`
- [ ] **Class names**: Set `self.classnames` as a list of strings

### Data Format

- [ ] **Image preprocessing**: Apply `preprocess` transform to images
- [ ] **Batch format**: Return tuples or dictionaries compatible with `maybe_dictionarize()`
- [ ] **Label format**: Use integer class indices (0 to num_classes-1)
- [ ] **DataLoader settings**: Use `shuffle=True` for train, `shuffle=False` for test

### Optional Features

- [ ] **Download support**: Implement automatic downloading if needed (like PyTorch datasets)
- [ ] **Custom transforms**: Add dataset-specific augmentations if required
- [ ] **Metadata**: Include additional information (paths, attributes) in batch dictionaries
- [ ] **Text templates**: Add zero-shot classification templates to `src/datasets/templates.py` (see [Text Templates for Zero-Shot Classification](#5.4))

**Sources:** [src/datasets/cifar10.py:12-36](), [src/datasets/common.py:26-48](), [src/datasets/registry.py:83-100]()

## Complete Example: Custom Dataset Implementation

This example demonstrates a complete custom dataset implementation following all patterns.

### File: `src/datasets/mydataset.py`

```python
import os
import torch
from torchvision.datasets import ImageFolder

class MyDataset:
    """
    Custom dataset implementation example.
    
    Expected directory structure:
        location/MyDataset/
        ├── train/
        │   ├── class1/
        │   └── class2/
        └── test/
            ├── class1/
            └── class2/
    """
    def __init__(self, preprocess, location=os.path.expanduser('~/data'),
                 batch_size=128, num_workers=16):
        
        # Define paths
        data_root = os.path.join(location, 'MyDataset')
        train_path = os.path.join(data_root, 'train')
        test_path = os.path.join(data_root, 'test')
        
        # Create datasets with preprocessing
        self.train_dataset = ImageFolder(train_path, transform=preprocess)
        self.test_dataset = ImageFolder(test_path, transform=preprocess)
        
        # Create data loaders
        self.train_loader = torch.utils.data.DataLoader(
            self.train_dataset,
            batch_size=batch_size,
            shuffle=True,
            num_workers=num_workers
        )
        
        self.test_loader = torch.utils.data.DataLoader(
            self.test_dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=num_workers
        )
        
        # Extract class names
        self.classnames = self.train_dataset.classes
```

### File: `src/datasets/registry.py` (add import)

```python
from src.datasets.mydataset import MyDataset
```

### Usage

After implementation, the dataset is immediately available:

```python
from src.datasets.registry import get_dataset

# Get the dataset
dataset = get_dataset(
    dataset_name='MyDataset',
    preprocess=preprocess_function,
    location='~/data',
    batch_size=128,
    num_workers=16
)

# Access components
train_loader = dataset.train_loader
test_loader = dataset.test_loader
classnames = dataset.classnames

# Validation split (automatic)
dataset_val = get_dataset(
    dataset_name='MyDatasetVal',  # Note the 'Val' suffix
    preprocess=preprocess_function,
    location='~/data'
)
```

**Sources:** [src/datasets/cifar10.py:12-36](), [src/datasets/registry.py:22-24](), [src/datasets/registry.py:83-100]()

## Testing Custom Datasets

After implementing a custom dataset, verify it works correctly with the training and evaluation pipelines.

### Manual Testing

```python
# Test instantiation
from src.datasets.registry import get_dataset
import open_clip

# Get preprocessing function
model, _, preprocess = open_clip.create_model_and_transforms('ViT-B-32', pretrained='openai')

# Instantiate dataset
dataset = get_dataset('MyDataset', preprocess, location='~/data')

# Verify attributes
assert hasattr(dataset, 'train_loader')
assert hasattr(dataset, 'test_loader')
assert hasattr(dataset, 'classnames')
assert len(dataset.classnames) > 0

# Test batch loading
batch = next(iter(dataset.train_loader))
print(f"Batch keys: {batch.keys() if isinstance(batch, dict) else 'tuple'}")
print(f"Number of classes: {len(dataset.classnames)}")
print(f"Train batches: {len(dataset.train_loader)}")
print(f"Test batches: {len(dataset.test_loader)}")
```

### Integration Testing

Test the dataset with the fine-tuning pipeline:

```bash
# Test fine-tuning
python src/finetune.py \
    --model ViT-B-32 \
    --dataset MyDataset \
    --data-location ~/data \
    --epochs 1 \
    --batch-size 64

# Test evaluation
python src/eval.py \
    --model ViT-B-32 \
    --eval-datasets MyDataset \
    --data-location ~/data
```

If these commands complete without errors, the dataset is correctly integrated with the system.

**Sources:** [src/datasets/registry.py:83-100]()