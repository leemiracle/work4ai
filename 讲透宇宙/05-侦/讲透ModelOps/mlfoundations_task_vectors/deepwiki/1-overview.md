<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 1 Overview · fetched 2026-11-28 -->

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

