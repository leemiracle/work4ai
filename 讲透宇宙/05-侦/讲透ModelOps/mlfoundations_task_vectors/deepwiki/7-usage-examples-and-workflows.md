<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 7 Usage Examples and Workflows · fetched 2026-11-28 -->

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

