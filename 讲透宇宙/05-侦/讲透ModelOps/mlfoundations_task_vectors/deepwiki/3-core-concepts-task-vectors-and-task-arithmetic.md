<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 3 Core Concepts: Task Vectors and Task Arithmetic · fetched 2026-11-28 -->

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

