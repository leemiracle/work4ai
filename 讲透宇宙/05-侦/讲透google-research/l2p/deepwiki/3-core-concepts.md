<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 3 Core Concepts · fetched 2026-11-24 -->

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

