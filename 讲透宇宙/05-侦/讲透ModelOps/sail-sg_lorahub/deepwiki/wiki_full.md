# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figure/overview.jpg](figure/overview.jpg)
- [figure/pipeline.jpg](figure/pipeline.jpg)

</details>



This document provides a comprehensive introduction to LoRAHub, a framework for efficient cross-task generalization through dynamic Low-Rank Adaptation (LoRA) composition. LoRAHub enables users to combine pre-trained LoRA modules from different tasks to achieve strong performance on new, unseen tasks using only a few examples, without requiring additional training or parameters.

For hands-on usage instructions, see [Quick Start Guide](#1.1). For detailed algorithm explanations, see [Core Algorithm](#2). For training your own LoRA modules, see [Training Pipeline](#4).

## System Architecture

LoRAHub operates as a modular system centered around dynamic LoRA module composition. The architecture consists of core learning algorithms, a module registry, and supporting infrastructure for training and deployment.

### High-Level Component Relationships

```mermaid
graph TB
    subgraph "Core Learning System"
        algorithm["lorahub/algorithm.py"]
        learning_func["lorahub_learning()"]
        inference_func["lorahub_inference()"]
        load_func["load_base_model_and_lora_modules()"]
    end
    
    subgraph "Module Registry"
        constants["lorahub/constant.py"]
        module_names["LORA_MODULE_NAMES"]
        hf_modules["Hugging Face Hub<br/>lorahub/* modules"]
    end
    
    subgraph "User Interfaces"
        example["example.py"]
        reproduce["reproduce_bbh.py"]
        predict["predict.py"]
    end
    
    subgraph "Training Infrastructure"
        train_model["train_model.py"]
        download_flan["download_flan.py"]
        run_script["run.sh"]
    end
    
    algorithm --> learning_func
    algorithm --> inference_func
    algorithm --> load_func
    
    constants --> module_names
    module_names --> hf_modules
    hf_modules --> load_func
    
    learning_func --> example
    inference_func --> example
    learning_func --> reproduce
    inference_func --> reproduce
    learning_func --> predict
    inference_func --> predict
    
    download_flan --> train_model
    run_script --> train_model
    train_model --> hf_modules
```

Sources: [README.md:109-114](), [README.md:46-47]()

### Two-Stage Learning Architecture

The core innovation of LoRAHub lies in its two-stage learning process that dynamically composes and adapts LoRA modules for new tasks.

```mermaid
graph LR
    subgraph "Stage 1: Compose"
        lora_list["lora_module_list<br/>List[str]"]
        module_weights["module_weights<br/>numpy.ndarray"]
        unified_module["Unified LoRA Module<br/>∑(wi × LoRAi)"]
    end
    
    subgraph "Stage 2: Adapt"  
        examples_in["example_inputs<br/>List[str]"]
        examples_out["example_outputs<br/>List[str]"]
        loss_func["get_loss()<br/>optimization objective"]
        regular_func["get_regular()<br/>L1 regularization"]
        optimizer["Gradient-free optimizer<br/>nevergrad"]
    end
    
    subgraph "lorahub_learning Function"
        max_steps["max_inference_step<br/>K iterations"]
        batch_size["batch_size"]
        seed_param["seed=42"]
    end
    
    lora_list --> unified_module
    module_weights --> unified_module
    
    examples_in --> loss_func
    examples_out --> loss_func
    unified_module --> loss_func
    module_weights --> regular_func
    
    loss_func --> optimizer
    regular_func --> optimizer
    optimizer --> module_weights
    
    max_steps --> optimizer
    batch_size --> loss_func
    seed_param --> optimizer
```

Sources: [README.md:31](), [README.md:92-101]()

## Core Components

### Primary Algorithm Functions

The system centers around three main functions in [lorahub/algorithm.py]():

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `lorahub_learning` | Two-stage compose-adapt process | LoRA module list, examples, hyperparameters | Optimized weights, model, tokenizer |
| `lorahub_inference` | Apply composed LoRA modules | Model, tokenizer, input text | Generated output |
| `load_base_model_and_lora_modules` | Load and prepare LoRA modules | Module names, base model path | Loaded models and components |

### Module Registry System

The [lorahub/constant.py]() file maintains the `LORA_MODULE_NAMES` constant, which serves as the central registry of available LoRA modules. These modules are hosted on Hugging Face Hub under the `lorahub/*` namespace and represent task-specific adaptations trained on approximately 196 distinct tasks from the FLAN dataset.

Sources: [README.md:111-112](), [README.md:121](), [README.md:127]()

## Learning Process Flow

LoRAHub's learning process follows a systematic workflow that transforms a collection of task-specific LoRA modules into a unified adaptation for new tasks.

### Data Flow Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        task_examples["Few-shot Examples<br/>{input, output} pairs"]
        module_selection["Module Selection<br/>random.sample(LORA_MODULE_NAMES, 20)"]
    end
    
    subgraph "Compose Stage"
        weight_init["Weight Initialization<br/>w = [w1, w2, ..., w20]"]
        module_loading["load_base_model_and_lora_modules()"]
        linear_combination["Linear Combination<br/>Unified LoRA = ∑(wi × LoRAi)"]
    end
    
    subgraph "Adapt Stage"
        evaluation["Model Evaluation<br/>Calculate loss on examples"]
        optimization["Gradient-free Optimization<br/>NGOpt (nevergrad)"]
        weight_update["Weight Update<br/>Refine w for K iterations"]
    end
    
    subgraph "Output Generation"
        final_weights["Optimized module_weights"]
        composed_model["Adapted Model + Tokenizer"]
        inference_ready["Ready for lorahub_inference()"]
    end
    
    task_examples --> evaluation
    module_selection --> module_loading
    
    weight_init --> linear_combination
    module_loading --> linear_combination
    linear_combination --> evaluation
    
    evaluation --> optimization
    optimization --> weight_update
    weight_update --> evaluation
    
    weight_update --> final_weights
    weight_update --> composed_model
    composed_model --> inference_ready
```

Sources: [README.md:79-84](), [README.md:62-66]()

## Module Ecosystem

LoRAHub operates within a broader ecosystem of pre-trained LoRA modules and supporting infrastructure.

### Training and Distribution Pipeline

The system maintains a complete pipeline for creating and distributing LoRA modules:

1. **Data Acquisition**: [download_flan.py]() retrieves datasets from the FLAN collection
2. **Module Training**: [train_model.py]() creates task-specific LoRA adaptations  
3. **Batch Processing**: [run.sh]() orchestrates training across multiple tasks
4. **Distribution**: Trained modules are published to Hugging Face Hub under `lorahub/*`
5. **Registry**: [lorahub/constant.py]() maintains the authoritative list in `LORA_MODULE_NAMES`

### Performance Characteristics

LoRAHub achieves computational efficiency by performing composition at the task level rather than per example. This design maintains inference throughput similar to zero-shot learning while approaching the performance of few-shot in-context learning on benchmarks like Big-Bench Hard (BBH).

The gradient-free optimization approach eliminates the need for backpropagation through the large language model, making the adaptation process both memory-efficient and fast.

Sources: [README.md:23](), [README.md:31]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)

</details>



This guide demonstrates basic usage of LoRAHub with simple examples to get you started with dynamic LoRA composition. It covers installation, core workflow, and practical examples using the main learning and inference functions.

For detailed algorithm internals, see [Core Algorithm](#2). For production deployment, see [Deployment](#5). For training your own LoRA modules, see [Training Pipeline](#4).

## Installation and Setup

Install LoRAHub via pip:

```bash
pip install lorahub
```

The system requires access to pre-trained LoRA modules hosted on Hugging Face Hub under the `lorahub/*` namespace. These modules are automatically downloaded when referenced.

**Sources:** [README.md:38-42]()

## Core Workflow Overview

LoRAHub follows a two-stage process to adapt multiple LoRA modules for new tasks:

```mermaid
graph TD
    subgraph "User Input"
        EX["Few-shot Examples<br/>{input, output} pairs"]
        TASK["New Task"]
    end
    
    subgraph "Stage 1: Compose"
        SELECT["get_lora_module_list()<br/>Select from LORA_MODULE_NAMES"]
        COMBINE["lorahub_learning()<br/>Linear combination w=[w1...wN]"]
    end
    
    subgraph "Stage 2: Adapt"
        OPT["Gradient-free optimization<br/>NGOpt (nevergrad)"]
        WEIGHTS["Optimized module weights"]
    end
    
    subgraph "Inference"
        INFER["lorahub_inference()<br/>Apply composed model"]
        PRED["Task predictions"]
    end
    
    EX --> COMBINE
    TASK --> SELECT
    SELECT --> COMBINE
    COMBINE --> OPT
    EX --> OPT
    OPT --> WEIGHTS
    WEIGHTS --> INFER
    EX --> INFER
    INFER --> PRED
```

**Sources:** [README.md:27-31](), [example.py:204-209](), [lorahub/algorithm.py]()

## Basic Usage Example

### Step 1: Import Core Functions

```python
from lorahub.algorithm import lorahub_learning, lorahub_inference
from lorahub.constant import LORA_MODULE_NAMES
import random
```

The main functions are:
- `lorahub_learning`: Composes and adapts LoRA modules
- `lorahub_inference`: Performs predictions with composed model
- `LORA_MODULE_NAMES`: List of available LoRA modules (196+ modules)

**Sources:** [example.py:1-3](), [README.md:47-48]()

### Step 2: Prepare Training Examples

```python
def get_examples_for_learning():
    return [
        {"input": "Infer the date from context.\n\nQ: Jane is celebrating...", 
         "output": "(E)"},
        # Additional examples...
    ]
```

Provide 1-5 input-output examples that demonstrate the task you want to solve. These examples guide the optimization process to find optimal LoRA module weights.

**Sources:** [example.py:6-21](), [README.md:52-59]()

### Step 3: Select LoRA Modules

```python
def get_lora_module_list():
    random.seed(42)
    return random.sample(LORA_MODULE_NAMES, 20)
```

Select a subset of available LoRA modules. Common strategies:
- Random sampling (as shown)
- Task-specific filtering
- Top-k selection based on relevance

**Sources:** [example.py:182-187](), [README.md:61-66]()

### Step 4: Run LoRAHub Learning

```python
modules = get_lora_module_list()
example_inputs = [ex["input"] for ex in get_examples_for_learning()]
example_outputs = [ex["output"] for ex in get_examples_for_learning()]

module_weights, model, tokenizer = lorahub_learning(
    lora_module_list=modules,
    example_inputs=example_inputs,
    example_outputs=example_outputs,
    max_inference_step=40,
    batch_size=5
)
```

This performs the two-stage compose-adapt process and returns:
- `module_weights`: Optimized weights for each LoRA module
- `model`: The composed model ready for inference
- `tokenizer`: Associated tokenizer

**Sources:** [example.py:194-209](), [README.md:79-84]()

### Step 5: Perform Inference

```python
predictions, accuracy = lorahub_inference(
    example_inputs=test_inputs,
    model_or_name_path=model,
    tokenizer_or_tokenizer_path=tokenizer,
    batch_size=10,
    example_outputs=test_outputs  # Optional for evaluation
)
```

Use the composed model to make predictions on new examples.

**Sources:** [example.py:222-228]()

## Function Interface Reference

### lorahub_learning Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `lora_module_list` | `List[str]` | List of LoRA module names to compose |
| `example_inputs` | `List[str]` | Input examples for optimization |
| `example_outputs` | `List[str]` | Expected outputs for examples |
| `max_inference_step` | `int` | Maximum optimization iterations |
| `model_name_or_path` | `str` | Base model path (optional) |
| `batch_size` | `int` | Batch size for inference |
| `get_loss` | `function` | Loss function (default: cross-entropy) |
| `get_regular` | `function` | Regularization function (default: L1) |
| `seed` | `int` | Random seed (default: 42) |

**Sources:** [README.md:92-101]()

### lorahub_inference Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `example_inputs` | `List[str]` | Input texts to predict |
| `model_or_name_path` | `str/model` | Composed model or path |
| `tokenizer_or_tokenizer_path` | `str/tokenizer` | Tokenizer or path |
| `batch_size` | `int` | Batch size for inference |
| `example_outputs` | `List[str]` | Ground truth for evaluation (optional) |

## Code-to-Function Mapping

```mermaid
flowchart LR
    subgraph "example.py Functions"
        MAIN["main()"]
        GET_EX["get_examples_for_learning()"]
        GET_MOD["get_lora_module_list()"]
        GET_INF["get_examples_for_inference()"]
    end
    
    subgraph "lorahub.algorithm"
        LEARN["lorahub_learning()"]
        INFER["lorahub_inference()"]
    end
    
    subgraph "lorahub.constant" 
        NAMES["LORA_MODULE_NAMES"]
    end
    
    MAIN --> GET_EX
    MAIN --> GET_MOD
    MAIN --> LEARN
    MAIN --> INFER
    GET_MOD --> NAMES
    GET_EX --> LEARN
    GET_MOD --> LEARN
    LEARN --> INFER
    GET_INF --> INFER
```

**Sources:** [example.py:190-233](), [lorahub/algorithm.py](), [lorahub/constant.py]()

## Complete Working Example

The full working example is available in [example.py]() and can be run directly:

```python
python example.py
```

This example:
1. Selects 20 random LoRA modules from the available 196+ modules
2. Uses 5 date inference examples for learning  
3. Optimizes module weights over 40 iterations
4. Performs inference on 100 test examples
5. Reports task accuracy

Expected output includes optimized module weights and task performance metrics.

**Sources:** [example.py:6-233](), [README.md:103]()

## Key Configuration Options

- **Module Selection**: Adjust the number and selection strategy in `get_lora_module_list()`
- **Optimization Steps**: Increase `max_inference_step` for better convergence
- **Batch Size**: Adjust based on available GPU memory
- **Examples**: More examples generally improve performance but increase optimization time

**Sources:** [README.md:92-101](), [example.py:182-187]()

---

# Page: Core Algorithm

# Core Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lorahub/algorithm.py](lorahub/algorithm.py)

</details>



This document provides a comprehensive overview of LoRAHub's core learning and inference algorithms implemented in [`lorahub/algorithm.py`](). The core algorithm enables dynamic composition of multiple LoRA modules to achieve good performance on unseen tasks without additional training parameters.

For basic usage examples of these algorithms, see [Basic Usage Example](#3.1). For detailed explanation of the learning process stages, see [Learning Process](#2.1). For inference implementation details, see [Inference System](#2.2).

## Algorithm Overview

LoRAHub implements a two-stage **Compose-Adapt** algorithm that dynamically combines pre-trained LoRA modules for new tasks. The system treats LoRA modules as composable components that can be weighted and merged to create task-specific adaptations.

### Two-Stage Architecture

```mermaid
graph TB
    subgraph "Stage 1: Compose"
        A["`lora_module_list`<br/>List[str]"]
        B["`load_base_model_and_lora_modules()`"]
        C["`cache: Dict[str, StateDict]`"]
        D["`weights: List[float]`"]
        E["`get_final_weights()`"]
        F["`final_state_dict`"]
    end
    
    subgraph "Stage 2: Adapt"
        G["`example_inputs`<br/>List[str]"]
        H["`example_outputs`<br/>List[str]"]
        I["`load_dataset()`"]
        J["`get_score_partial()`"]
        K["`ng.optimizers.NGOpt`"]
        L["`recommendation.value`"]
    end
    
    subgraph "Output"
        M["`model: PeftModel`"]
        N["`tokenizer: AutoTokenizer`"]
        O["`optimized_weights`"]
    end
    
    A --> B
    B --> C
    C --> E
    D --> E
    E --> F
    
    G --> I
    H --> I
    I --> J
    J --> K
    K --> L
    L --> D
    
    F --> M
    B --> N
    L --> O
```

**Sources:** [`lorahub/algorithm.py:244-286`](), [`lorahub/algorithm.py:171-184`]()

The algorithm operates through two distinct stages that correspond directly to the main functions in the codebase:

| Stage | Function | Purpose | Input | Output |
|-------|----------|---------|--------|---------|
| Compose | `get_final_weights()` | Linearly combine LoRA modules | `weights`, `lora_module_list`, `cache` | `final_state_dict` |
| Adapt | `ng.optimizers.NGOpt.minimize()` | Optimize composition weights | `get_score_partial` function | `recommendation.value` |

## Module Loading and Caching System

The system implements an efficient caching mechanism to manage multiple LoRA modules from Hugging Face Hub.

### Module Loading Process

```mermaid
flowchart TD
    A["`lora_module_list: List[str]`"]
    B["`PeftConfig.from_pretrained()`"]
    C["`AutoModelForSeq2SeqLM.from_pretrained()`"]
    D["`PeftModel.from_pretrained()`"]
    E["`get_peft_model_state_dict()`"]
    F["`cache[peft_model_id] = state_dict`"]
    G["`Architecture Validation`"]
    H["`peft_model: PeftModel`"]
    I["`tokenizer: AutoTokenizer`"]
    J["`cache: Dict[str, StateDict]`"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    G --> H
    C --> I
    F --> J
    
    G -->|"Shape mismatch"| K["`Exception: Cannot merge`"]
```

**Sources:** [`lorahub/algorithm.py:18-65`]()

The `load_base_model_and_lora_modules()` function implements several critical validations:

1. **Base Model Detection**: Automatically infers base model from the first LoRA module's config if not provided ([`lorahub/algorithm.py:30-31`]())
2. **Architecture Validation**: Ensures all LoRA modules have compatible tensor shapes ([`lorahub/algorithm.py:58-63`]())
3. **State Dictionary Caching**: Stores each LoRA's parameters for efficient composition ([`lorahub/algorithm.py:53`]())

## Composition Algorithm

The core composition mechanism combines multiple LoRA state dictionaries through weighted linear combination.

### Mathematical Implementation

```mermaid
graph LR
    subgraph "Input LoRA Modules"
        L1["`LoRA₁: state_dict₁`"]
        L2["`LoRA₂: state_dict₂`"]
        LN["`LoRAₙ: state_dictₙ`"]
    end
    
    subgraph "Weights Vector"
        W1["`w₁`"]
        W2["`w₂`"]
        WN["`wₙ`"]
    end
    
    subgraph "Composition Logic"
        MULT1["`w₁ × state_dict₁`"]
        MULT2["`w₂ × state_dict₂`"]
        MULTN["`wₙ × state_dictₙ`"]
        SUM["`Σ(wᵢ × state_dictᵢ)`"]
    end
    
    subgraph "Output"
        FINAL["`final_state_dict`"]
    end
    
    L1 --> MULT1
    L2 --> MULT2
    LN --> MULTN
    W1 --> MULT1
    W2 --> MULT2
    WN --> MULTN
    
    MULT1 --> SUM
    MULT2 --> SUM
    MULTN --> SUM
    SUM --> FINAL
```

**Sources:** [`lorahub/algorithm.py:171-184`](), [`lorahub/algorithm.py:144-169`]()

The composition is implemented in `get_final_weights()` and `get_score()` through tensor-level operations:

```python
# Core composition logic from get_final_weights()
for i, peft_model_id in enumerate(lora_module_list):
    lora_state_dict = cache[peft_model_id]
    if i == 0:
        for key in keys:
            final_state_dict[key] = weights[i] * lora_state_dict[key]
    else:
        for key in keys:
            final_state_dict[key] = (
                final_state_dict[key] + weights[i] * lora_state_dict[key]
            )
```

## Gradient-Free Optimization Process

LoRAHub uses the Nevergrad library's `NGOpt` optimizer to find optimal composition weights without backpropagation.

### Optimization Pipeline

```mermaid
sequenceDiagram
    participant LH as "lorahub_learning()"
    participant NG as "ng.optimizers.NGOpt"
    participant GS as "get_score_partial()"
    participant Model as "PeftModel"
    
    LH->>NG: Initialize with budget=max_inference_step
    Note over NG: Parametrization: weights ∈ [-1.5, 1.5]ⁿ
    
    loop K iterations (max_inference_step)
        NG->>GS: Propose weights candidate
        GS->>Model: set_peft_model_state_dict(final_state_dict)
        Model->>GS: Calculate loss + L1_regularization
        GS->>NG: Return objective score
        NG->>NG: Update internal state
    end
    
    NG->>LH: Return recommendation.value
    LH->>Model: Apply final weights & merge_and_unload()
```

**Sources:** [`lorahub/algorithm.py:273-285`](), [`lorahub/algorithm.py:144-169`]()

### Objective Function Components

The optimization minimizes a composite objective function implemented in `get_score()`:

| Component | Function | Purpose | Implementation |
|-----------|----------|---------|----------------|
| Task Loss | `get_loss()` | Measures task performance | `default_get_loss()` computes cross-entropy loss |
| Regularization | `get_regular()` | Prevents overfitting | `default_l1_regularization()` with 0.05 coefficient |
| Bounds | `ng.p.Array` | Constrains weight range | `[-1.5, 1.5]` per weight dimension |

## Core Function Interfaces

### `lorahub_learning()` Function

The main entry point implements the complete learning pipeline:

```python
def lorahub_learning(lora_module_list: List[str], 
                     example_inputs: List[str], 
                     example_outputs: List[str], 
                     max_inference_step: int,
                     model_name_or_path=None,
                     batch_size=None,
                     get_loss=default_get_loss, 
                     get_regular=default_l1_regularization,
                     seed=42)
```

**Sources:** [`lorahub/algorithm.py:244-252`]()

### `lorahub_inference()` Function  

Handles model inference with the composed LoRA configuration:

```python
def lorahub_inference(example_inputs: List[str],
                      model_or_name_path: Union[AutoModelForSeq2SeqLM, str],
                      tokenizer_or_tokenizer_path: Union[AutoTokenizer, str],
                      batch_size: int,
                      example_outputs: List[str]=None)
```

**Sources:** [`lorahub/algorithm.py:186-191`]()

## Implementation Architecture

```mermaid
classDiagram
    class LoRAHubLearning {
        +lora_module_list: List[str]
        +example_inputs: List[str] 
        +example_outputs: List[str]
        +lorahub_learning() Tuple[weights, model, tokenizer]
    }
    
    class ModuleManager {
        +load_base_model_and_lora_modules() Tuple[model, tokenizer, cache]
        +get_final_weights() Dict[str, Tensor]
        +cache: Dict[str, StateDict]
    }
    
    class OptimizationEngine {
        +get_score() float
        +default_get_loss() float
        +default_l1_regularization() float
        +ng.optimizers.NGOpt optimizer
    }
    
    class InferenceEngine {
        +lorahub_inference() Tuple[predictions, accuracy]
        +load_dataset() Dataset
        +preprocess_function() Dict[str, Tensor]
    }
    
    LoRAHubLearning --> ModuleManager : loads modules
    LoRAHubLearning --> OptimizationEngine : optimizes weights  
    ModuleManager --> OptimizationEngine : provides composed model
    LoRAHubLearning --> InferenceEngine : final model output
```

**Sources:** [`lorahub/algorithm.py:18-286`]()

The algorithm's modular design enables flexible customization of loss functions, regularization terms, and optimization strategies while maintaining a consistent interface for LoRA module composition and adaptation.

---

# Page: Learning Process

# Learning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/algorithm.py](lorahub/algorithm.py)

</details>



This document explains the core learning algorithm implemented in `lorahub_learning`, which performs the two-stage Compose-Adapt process that makes LoRAHub unique. The learning process dynamically composes multiple LoRA modules and optimizes their combination weights for a target task using few-shot examples.

For information about using the composed models after learning, see [Inference System](#2.2). For details about module loading and caching mechanisms, see [Module Management](#2.3).

## Two-Stage Learning Architecture

The `lorahub_learning` function implements a novel two-stage approach to adapt pre-trained LoRA modules to new tasks without requiring gradient-based training.

### Learning Process Flow

```mermaid
graph TD
    START["lorahub_learning()"] 
    
    subgraph "Stage 1: Compose"
        LOAD["load_base_model_and_lora_modules()"]
        CACHE["Build module cache"]
        COMBINE["Linear combination: Σ(wi × LoRAi)"]
    end
    
    subgraph "Stage 2: Adapt" 
        DATASET["load_dataset()"]
        SCORE["get_score_partial()"]
        OPT["NGOpt optimizer"]
        EVAL["minimize(get_score_partial)"]
    end
    
    subgraph "Output"
        WEIGHTS["recommendation.value"]
        FINAL["get_final_weights()"]
        MODEL["model.merge_and_unload()"]
    end
    
    START --> LOAD
    LOAD --> CACHE
    CACHE --> COMBINE
    COMBINE --> DATASET
    DATASET --> SCORE
    SCORE --> OPT
    OPT --> EVAL
    EVAL --> WEIGHTS
    WEIGHTS --> FINAL
    FINAL --> MODEL
    
    style START fill:#ffecb3
    style WEIGHTS fill:#e8f5e8
    style MODEL fill:#e8f5e8
```

**Sources:** [lorahub/algorithm.py:244-286]()

## Stage 1: Compose

The composition stage loads and prepares LoRA modules for dynamic combination.

### Module Loading and Caching

The `load_base_model_and_lora_modules` function performs several critical operations:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Load base model | `AutoModelForSeq2SeqLM.from_pretrained()` |
| 2 | Load first LoRA | `PeftModel.from_pretrained()` creates initial PEFT model |
| 3 | Cache all modules | `get_peft_model_state_dict()` extracts state dictionaries |
| 4 | Validate compatibility | Check tensor shapes match for composition |

```mermaid
graph LR
    subgraph "Module Loading Process"
        BASE["base_model"]
        FIRST["default_peft_model_id"]
        PEFT["peft_model"] 
        CACHE_DICT["cache = {}"]
        
        subgraph "For each lora_module_list"
            LOAD_MODULE["PeftModel.from_pretrained()"]
            GET_STATE["get_peft_model_state_dict()"]
            STORE["cache[peft_model_id]"]
            VALIDATE["Assert shapes match"]
        end
    end
    
    BASE --> FIRST
    FIRST --> PEFT
    PEFT --> CACHE_DICT
    CACHE_DICT --> LOAD_MODULE
    LOAD_MODULE --> GET_STATE
    GET_STATE --> STORE
    STORE --> VALIDATE
    
    style CACHE_DICT fill:#f0f0f0
    style VALIDATE fill:#fff3cd
```

**Sources:** [lorahub/algorithm.py:18-65]()

### Linear Combination Logic

The composition uses weighted linear combination of LoRA state dictionaries:

```mermaid
graph TD
    WEIGHTS["weights = [w1, w2, ..., wN]"]
    CACHE["cache[peft_model_id]"]
    
    subgraph "get_final_weights() Process"
        INIT["final_state_dict = {}"]
        LOOP["For i, peft_model_id in enumerate()"]
        FIRST_CHECK["if i == 0"]
        FIRST_OP["final_state_dict[key] = weights[i] * lora_state_dict[key]"]
        ELSE_OP["final_state_dict[key] += weights[i] * lora_state_dict[key]"]
    end
    
    WEIGHTS --> LOOP
    CACHE --> LOOP
    LOOP --> FIRST_CHECK
    FIRST_CHECK -->|"Yes"| FIRST_OP
    FIRST_CHECK -->|"No"| ELSE_OP
    
    style WEIGHTS fill:#e3f2fd
    style INIT fill:#f0f0f0
```

**Sources:** [lorahub/algorithm.py:171-184](), [lorahub/algorithm.py:146-169]()

## Stage 2: Adapt

The adaptation stage uses gradient-free optimization to find optimal composition weights.

### Optimization Framework

The learning process uses the `nevergrad` library's `NGOpt` optimizer to minimize a composite objective function:

```mermaid
graph TD
    subgraph "Optimization Setup"
        PARAM["ng.p.Array(init=[0]*N, upper=[1.5]*N, lower=[-1.5]*N)"]
        OPT["ng.optimizers.NGOpt(parametrization=instrum, budget=max_inference_step)"]
    end
    
    subgraph "Objective Function: get_score()"
        APPLY_WEIGHTS["set_peft_model_state_dict(model, final_state_dict)"]
        LOSS["get_loss(example_dataset, model, batch_size)"]
        REGULAR["get_regular(weights)"]
        COMBINE["loss + regularization"]
    end
    
    subgraph "Optimization Loop"
        MINIMIZE["optimizer.minimize(get_score_partial)"]
        RECOMMEND["recommendation = optimizer result"]
        VALUE["recommendation.value"]
    end
    
    PARAM --> OPT
    OPT --> MINIMIZE
    MINIMIZE --> APPLY_WEIGHTS
    APPLY_WEIGHTS --> LOSS
    LOSS --> REGULAR
    REGULAR --> COMBINE
    COMBINE --> RECOMMEND
    RECOMMEND --> VALUE
    
    style PARAM fill:#fff3cd
    style COMBINE fill:#e8f5e8
    style VALUE fill:#e8f5e8
```

**Sources:** [lorahub/algorithm.py:274-281](), [lorahub/algorithm.py:144-169]()

### Loss Calculation and Regularization

The objective function combines task-specific loss with regularization:

| Component | Function | Implementation |
|-----------|----------|----------------|
| **Task Loss** | `default_get_loss()` | Cross-entropy loss on few-shot examples |
| **Regularization** | `default_l1_regularization()` | L1 penalty: `0.05 * mean(abs(weights))` |
| **Objective** | `get_score()` | `loss + regularization` |

The `default_get_loss` function processes examples in batches and computes average loss:

```mermaid
graph LR
    subgraph "Loss Computation Process"
        DATASET["example_dataset"]
        DATALOADER["DataLoader(batch_size, collate_fn=default_data_collator)"]
        FORWARD["model(**batch)"]
        EXTRACT["outputs.loss"]
        AVERAGE["total_loss / len(examples)"]
    end
    
    DATASET --> DATALOADER
    DATALOADER --> FORWARD
    FORWARD --> EXTRACT
    EXTRACT --> AVERAGE
    
    style DATASET fill:#e3f2fd
    style AVERAGE fill:#e8f5e8
```

**Sources:** [lorahub/algorithm.py:112-135](), [lorahub/algorithm.py:137-142]()

## Key Functions and Parameters

### Core Learning Function

The `lorahub_learning` function signature and key parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `lora_module_list` | `List[str]` | Required | LoRA module names from Hugging Face |
| `example_inputs` | `List[str]` | Required | Few-shot input examples |
| `example_outputs` | `List[str]` | Required | Corresponding output labels |
| `max_inference_step` | `int` | Required | Optimization budget (iterations) |
| `model_name_or_path` | `str` | `None` | Base model path (auto-detected if None) |
| `batch_size` | `int` | `None` | Batch size for loss computation |
| `get_loss` | `function` | `default_get_loss` | Loss computation function |
| `get_regular` | `function` | `default_l1_regularization` | Regularization function |
| `seed` | `int` | `42` | Random seed for reproducibility |

**Sources:** [lorahub/algorithm.py:244-252]()

### Weight Bounds and Initialization

The optimization constrains weights within bounds to prevent instability:

```mermaid
graph TD
    subgraph "Weight Configuration"
        INIT["init = [0] * number_of_loras"]
        UPPER["upper = [1.5] * number_of_loras"] 
        LOWER["lower = [-1.5] * number_of_loras"]
        INSTRUM["ng.p.Array(init, upper, lower)"]
    end
    
    subgraph "Interpretation"
        ZERO["Weight = 0: No contribution"]
        POS["Weight > 0: Positive contribution"]
        NEG["Weight < 0: Inverse contribution"]
        BOUND["Bounds prevent extreme values"]
    end
    
    INIT --> INSTRUM
    UPPER --> INSTRUM
    LOWER --> INSTRUM
    
    INSTRUM --> ZERO
    INSTRUM --> POS
    INSTRUM --> NEG
    INSTRUM --> BOUND
    
    style INSTRUM fill:#f0f0f0
    style BOUND fill:#fff3cd
```

**Sources:** [lorahub/algorithm.py:274-279]()

## Output and Model Finalization

The learning process returns three key outputs:

1. **Optimal Weights** (`recommendation.value`): The optimized composition weights
2. **Composed Model**: Base model with merged LoRA adaptations
3. **Tokenizer**: Compatible tokenizer for inference

The final model preparation involves:
- Applying optimal weights via `set_peft_model_state_dict()`
- Merging adapters into base model with `model.merge_and_unload()`
- Returning a standard `AutoModelForSeq2SeqLM` ready for inference

**Sources:** [lorahub/algorithm.py:282-286]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/algorithm.py](lorahub/algorithm.py)

</details>



This document explains the LoRAHub inference system, which performs prediction tasks using composed LoRA models. The inference system accepts a model that has already been optimized through the learning process and uses it to generate predictions on new examples. For information about the learning and composition process, see [Learning Process](#2.1). For details on module management and caching, see [Module Management](#2.3).

## System Purpose and Architecture

The inference system serves as the prediction engine for LoRAHub, designed to work with models that have been composed from multiple LoRA modules during the learning phase. It provides a standardized interface for batch processing input examples and generating text outputs, with optional performance evaluation capabilities.

```mermaid
graph TD
    subgraph "Input Processing"
        INPUTS["example_inputs: List[str]"]
        MODEL["model_or_name_path"]
        TOKENIZER["tokenizer_or_tokenizer_path"]
        BATCH_SIZE["batch_size: int"]
        OUTPUTS["example_outputs: List[str] (optional)"]
    end
    
    subgraph "Core Inference Engine"
        LOAD_MODEL["Load Model & Tokenizer"]
        PROCESS_DATASET["load_dataset()"]
        DEVICE_SETUP["Move to GPU/CPU"]
        BATCH_PROCESS["Batch Processing Loop"]
    end
    
    subgraph "Generation Pipeline"
        TOKENIZE["tokenizer()"]
        GENERATE["model.generate()"]
        DECODE["tokenizer.batch_decode()"]
    end
    
    subgraph "Output Generation"
        PREDICTIONS["example_predictions: List[str]"]
        ACCURACY["task_perf: float (optional)"]
        ACCURACY_CALC["accuracy_score()"]
    end
    
    INPUTS --> PROCESS_DATASET
    MODEL --> LOAD_MODEL
    TOKENIZER --> LOAD_MODEL
    BATCH_SIZE --> BATCH_PROCESS
    OUTPUTS --> ACCURACY_CALC
    
    PROCESS_DATASET --> DEVICE_SETUP
    LOAD_MODEL --> DEVICE_SETUP
    DEVICE_SETUP --> BATCH_PROCESS
    
    BATCH_PROCESS --> TOKENIZE
    TOKENIZE --> GENERATE
    GENERATE --> DECODE
    
    DECODE --> PREDICTIONS
    PREDICTIONS --> ACCURACY_CALC
    ACCURACY_CALC --> ACCURACY
```

**Title: LoRAHub Inference System Architecture**

Sources: [lorahub/algorithm.py:186-241]()

## Inference Process Flow

The inference system operates through a sequential pipeline that transforms input text into predictions. The core function `lorahub_inference` orchestrates this entire process.

```mermaid
flowchart TD
    subgraph "lorahub_inference Function Flow"
        START["lorahub_inference()"]
        
        subgraph "Model Preparation"
            CHECK_MODEL{"isinstance(model_or_name_path, str)"}
            LOAD_MODEL_STR["AutoModelForSeq2SeqLM.from_pretrained()"]
            USE_MODEL_OBJ["Use provided model object"]
            
            CHECK_TOKENIZER{"isinstance(tokenizer_or_tokenizer_path, str)"}
            LOAD_TOKENIZER_STR["AutoTokenizer.from_pretrained()"]
            USE_TOKENIZER_OBJ["Use provided tokenizer object"]
        end
        
        subgraph "Data Processing"
            LOAD_DATASET["load_dataset(example_inputs, example_outputs, tokenizer)"]
            DEVICE_MOVE["model.to(device)"]
        end
        
        subgraph "Batch Inference Loop"
            BATCH_LOOP["for i in range(0, len(dataset), batch_size)"]
            TOKENIZE_BATCH["tokenizer(dataset[i:i+batch_size])"]
            MODEL_GENERATE["model.generate(max_new_tokens=256)"]
            DECODE_OUTPUTS["tokenizer.batch_decode()"]
            EXTEND_PREDICTIONS["example_predictions.extend(outputs)"]
        end
        
        subgraph "Optional Evaluation"
            CHECK_OUTPUTS{"example_outputs is not None"}
            CALC_ACCURACY["accuracy_score(example_predictions, example_outputs)"]
            NO_ACCURACY["task_perf = None"]
        end
        
        RETURN["return example_predictions, task_perf"]
    end
    
    START --> CHECK_MODEL
    CHECK_MODEL -->|"True"| LOAD_MODEL_STR
    CHECK_MODEL -->|"False"| USE_MODEL_OBJ
    
    LOAD_MODEL_STR --> CHECK_TOKENIZER
    USE_MODEL_OBJ --> CHECK_TOKENIZER
    CHECK_TOKENIZER -->|"True"| LOAD_TOKENIZER_STR
    CHECK_TOKENIZER -->|"False"| USE_TOKENIZER_OBJ
    
    LOAD_TOKENIZER_STR --> LOAD_DATASET
    USE_TOKENIZER_OBJ --> LOAD_DATASET
    LOAD_DATASET --> DEVICE_MOVE
    DEVICE_MOVE --> BATCH_LOOP
    
    BATCH_LOOP --> TOKENIZE_BATCH
    TOKENIZE_BATCH --> MODEL_GENERATE
    MODEL_GENERATE --> DECODE_OUTPUTS
    DECODE_OUTPUTS --> EXTEND_PREDICTIONS
    EXTEND_PREDICTIONS --> BATCH_LOOP
    BATCH_LOOP --> CHECK_OUTPUTS
    
    CHECK_OUTPUTS -->|"True"| CALC_ACCURACY
    CHECK_OUTPUTS -->|"False"| NO_ACCURACY
    CALC_ACCURACY --> RETURN
    NO_ACCURACY --> RETURN
```

**Title: LoRAHub Inference Process Flow**

Sources: [lorahub/algorithm.py:186-241]()

## Technical Implementation Details

### Model and Tokenizer Loading

The inference system supports flexible model loading through union types, accepting either pre-loaded objects or string paths for lazy loading:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_or_name_path` | `Union[AutoModelForSeq2SeqLM, str]` | Pre-loaded model or HuggingFace model path |
| `tokenizer_or_tokenizer_path` | `Union[AutoTokenizer, str]` | Pre-loaded tokenizer or HuggingFace tokenizer path |

The loading logic is implemented with type checking at lines [lorahub/algorithm.py:204-213]():

```python
# Model loading decision
if isinstance(model_or_name_path, str):
    model = AutoModelForSeq2SeqLM.from_pretrained(model_or_name_path)
else:
    model = model_or_name_path

# Tokenizer loading decision  
if isinstance(tokenizer_or_tokenizer_path, str):
    tokenizer = AutoTokenizer.from_pretrained(tokenizer_or_tokenizer_path)
else:
    tokenizer = tokenizer_or_tokenizer_path
```

### Dataset Processing Pipeline

The inference system reuses the same dataset processing pipeline as the learning system through the `load_dataset` function. This ensures consistent tokenization and formatting between learning and inference phases.

The preprocessing applies standard sequence-to-sequence formatting with the following parameters:
- Maximum sequence length: 2048 tokens
- Padding: Applied to batch maximum length
- Truncation: Enabled for sequences exceeding max length
- Return tensors: PyTorch tensors

Sources: [lorahub/algorithm.py:93-109](), [lorahub/algorithm.py:67-90](), [lorahub/algorithm.py:216]()

### Batch Processing and Generation

The inference engine processes inputs in configurable batch sizes to optimize memory usage and throughput:

```mermaid
graph LR
    subgraph "Batch Processing Loop"
        INPUT_BATCH["dataset[i:i+batch_size]"]
        TOKENIZE["tokenizer(inputs, max_length=2048, padding=True)"]
        GPU_MOVE["inputs.to(device)"]
        GENERATE["model.generate(max_new_tokens=256)"]
        CPU_MOVE["outputs.to('cpu')"]
        DECODE["tokenizer.batch_decode(skip_special_tokens=True)"]
        EXTEND["example_predictions.extend(outputs)"]
    end
    
    INPUT_BATCH --> TOKENIZE
    TOKENIZE --> GPU_MOVE
    GPU_MOVE --> GENERATE
    GENERATE --> CPU_MOVE
    CPU_MOVE --> DECODE
    DECODE --> EXTEND
```

**Title: Batch Processing Pipeline**

The generation process uses the following configuration:
- `max_new_tokens`: 256 tokens maximum for generated sequences
- `skip_special_tokens`: True during decoding to produce clean text output

Sources: [lorahub/algorithm.py:221-234]()

## Performance Evaluation System

The inference system includes an optional accuracy evaluation component that compares generated predictions against ground truth outputs. The evaluation uses exact string matching with normalization.

### Accuracy Calculation Function

The `accuracy_score` function implements a strict comparison algorithm:

```python
def accuracy_score(outputs, ground_truths):
    correct = 0
    total = 0
    for output, truth in zip(outputs, ground_truths):
        if output.strip().lower().replace(".", "") == truth.strip().lower().replace(".", ""):
            correct += 1
        total += 1
    return correct / total * 100
```

**Normalization Steps:**
1. Strip whitespace from both strings
2. Convert to lowercase
3. Remove periods
4. Perform exact string comparison

The evaluation is triggered only when `example_outputs` parameter is provided, returning `None` for `task_perf` otherwise.

Sources: [lorahub/algorithm.py:193-200](), [lorahub/algorithm.py:236-239]()

## Integration with Learning System

The inference system is designed to work seamlessly with models produced by the learning system. The typical workflow involves:

1. **Learning Phase**: `lorahub_learning` composes LoRA modules and returns optimized weights, composed model, and tokenizer
2. **Inference Phase**: `lorahub_inference` accepts the composed model and tokenizer for prediction tasks

This design allows for efficient reuse of composed models across multiple inference sessions without requiring recomposition of LoRA modules.

Sources: [lorahub/algorithm.py:244-286](), [lorahub/algorithm.py:186-241]()

---

# Page: Module Management

# Module Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/algorithm.py](lorahub/algorithm.py)
- [lorahub/constant.py](lorahub/constant.py)

</details>



This document covers LoRAHub's system for discovering, loading, caching, and composing LoRA modules. The module management system handles the lifecycle of LoRA adapters from their registry definitions through dynamic composition into unified models.

For information about the learning algorithms that use these modules, see [Learning Process](#2.1). For details about inference with composed modules, see [Inference System](#2.2).

## Module Registry

LoRAHub maintains a centralized registry of available LoRA modules in the `LORA_MODULE_NAMES` constant. This registry contains 198 pre-trained LoRA modules, each targeting specific tasks from the FLAN-T5 dataset.

| Registry Component | Location | Purpose |
|-------------------|----------|---------|
| `LORA_MODULE_NAMES` | [lorahub/constant.py:1-198]() | Master list of available LoRA modules |
| Module Naming | HuggingFace Hub | `lorahub/flan_t5_large-{task_name}` format |

The registry follows a consistent naming convention where each module is identified by:
- Namespace: `lorahub/`  
- Base model: `flan_t5_large`
- Task identifier: Derived from original FLAN task names

**Module Registry Architecture**
```mermaid
graph TB
    subgraph "Module Registry"
        CONST["LORA_MODULE_NAMES<br/>constant.py"]
        HF["HuggingFace Hub<br/>lorahub/* namespace"]
    end
    
    subgraph "Module Categories"
        QA["Question Answering<br/>qasc, quoref, coqa"]
        CLS["Classification<br/>ag_news, imdb, sentiment"]
        NLG["Generation<br/>gem_e2e_nlg, newsroom"]
        TRANS["Translation<br/>wmt14, wmt16, para_crawl"]
    end
    
    subgraph "Loading System"
        LOADER["load_base_model_and_lora_modules()"]
        CACHE["Module Cache<br/>Dict[str, StateDict]"]
    end
    
    CONST --> LOADER
    HF --> LOADER
    LOADER --> CACHE
    
    QA --> HF
    CLS --> HF
    NLG --> HF
    TRANS --> HF
```

Sources: [lorahub/constant.py:1-198](), [lorahub/algorithm.py:18-65]()

## Module Loading and Caching

The `load_base_model_and_lora_modules()` function handles the complete loading pipeline, including base model initialization, LoRA module discovery, and caching optimization.

### Loading Process

```mermaid
graph TD
    subgraph "Initialization"
        INPUT["lora_module_list<br/>model_name_or_path"]
        DEVICE["Device Detection<br/>CUDA/CPU"]
        DEFAULT["Default Module<br/>lora_module_list[0]"]
    end
    
    subgraph "Base Model Setup"
        CONFIG["PeftConfig.from_pretrained()"]
        BASE["AutoModelForSeq2SeqLM.from_pretrained()"]
        TOK["AutoTokenizer.from_pretrained()"]
        PEFT["PeftModel.from_pretrained()"]
    end
    
    subgraph "Module Caching"
        LOOP["Iterator over module list"]
        LOAD["PeftModel.from_pretrained()"]
        EXTRACT["get_peft_model_state_dict()"]
        VALIDATE["Architecture Validation"]
        STORE["cache[module_id] = state_dict"]
    end
    
    INPUT --> DEVICE
    INPUT --> DEFAULT
    DEFAULT --> CONFIG
    CONFIG --> BASE
    CONFIG --> TOK
    BASE --> PEFT
    
    PEFT --> LOOP
    LOOP --> LOAD
    LOAD --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE --> STORE
```

Sources: [lorahub/algorithm.py:18-65]()

### Caching Architecture

The module cache is implemented as a dictionary mapping module identifiers to their PEFT state dictionaries:

```python
cache: Dict[str, Dict[str, torch.Tensor]]
```

| Cache Component | Type | Purpose |
|----------------|------|---------|
| Key | `str` | Module identifier from HuggingFace Hub |
| Value | `Dict[str, torch.Tensor]` | PEFT state dictionary with LoRA weights |
| Validation | Architecture check | Ensures all modules have compatible shapes |

The caching system provides several optimizations:

- **Memory Efficiency**: Only state dictionaries are cached, not full models
- **Lazy Loading**: Modules loaded on-demand during cache population  
- **Architecture Validation**: Early detection of incompatible LoRA configurations
- **Deep Copy Protection**: Prevents cache corruption through `copy.deepcopy()`

Sources: [lorahub/algorithm.py:46-64]()

## Module Composition

The core innovation of LoRAHub is dynamic module composition through weighted linear combinations. The `get_final_weights()` and `get_score()` functions implement this composition mechanism.

### Composition Mathematics

For a set of LoRA modules `{LoRA₁, LoRA₂, ..., LoRAₙ}` with weights `{w₁, w₂, ..., wₙ}`, the composed module is:

```
ComposedLoRA = Σᵢ(wᵢ × LoRAᵢ)
```

**Module Composition Flow**
```mermaid
graph LR
    subgraph "Input Modules"
        M1["Module 1<br/>state_dict_1"]
        M2["Module 2<br/>state_dict_2"]
        MN["Module N<br/>state_dict_n"]
    end
    
    subgraph "Weight Vector"
        W["weights = [w1, w2, ..., wn]<br/>NGOpt optimization"]
    end
    
    subgraph "Composition Logic"
        INIT["Initialize final_state_dict"]
        LOOP["for i, module in enumerate(modules)"]
        WEIGHT["weighted_module = weights[i] * module"]
        SUM["final_state_dict += weighted_module"]
    end
    
    subgraph "Output"
        FINAL["Unified LoRA Module<br/>final_state_dict"]
        APPLY["set_peft_model_state_dict()"]
    end
    
    M1 --> LOOP
    M2 --> LOOP  
    MN --> LOOP
    W --> WEIGHT
    
    LOOP --> INIT
    INIT --> WEIGHT
    WEIGHT --> SUM
    SUM --> FINAL
    FINAL --> APPLY
```

Sources: [lorahub/algorithm.py:171-184](), [lorahub/algorithm.py:144-169]()

### State Dictionary Operations

The composition process operates at the tensor level within PEFT state dictionaries:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Extraction | `get_peft_model_state_dict()` | Convert PEFT model to state dictionary |
| Composition | `get_final_weights()` | Linearly combine multiple state dictionaries |
| Application | `set_peft_model_state_dict()` | Apply composed weights to model |

The key insight is that LoRA adapters are linear transformations, so their weighted combinations remain valid LoRA transformations with the same rank and architecture.

Sources: [lorahub/algorithm.py:171-184]()

## Compatibility Validation

The module management system enforces strict compatibility requirements to ensure successful composition.

### Architecture Validation

```python
# Shape compatibility check
for key in first_dict.keys():
    assert first_dict[key].shape == cache[peft_model_id][key].shape
```

**Validation Process**
```mermaid
graph TD
    subgraph "Validation Pipeline"
        FIRST["first_dict = cache[first_module]"]
        ITER["for each subsequent module"]
        CHECK["Compare tensor shapes<br/>first_dict[key].shape == module[key].shape"]
        PASS["✓ Compatible"]
        FAIL["✗ Exception: Cannot merge<br/>different arch (rank)"]
    end
    
    FIRST --> ITER
    ITER --> CHECK
    CHECK --> PASS
    CHECK --> FAIL
```

Sources: [lorahub/algorithm.py:58-63]()

### Compatibility Requirements

| Requirement | Validation | Error Condition |
|-------------|------------|-----------------|
| Base Model | `PeftConfig.base_model_name_or_path` | Mismatched base architectures |
| LoRA Rank | Tensor shape comparison | Different rank values |
| Target Modules | State dict key matching | Incompatible module targeting |
| Device | CUDA availability check | Device mismatch |

## State Management

The module management system maintains several state components throughout the composition process:

### State Components

```mermaid
graph TB
    subgraph "Model State"
        BASE["Base Model<br/>AutoModelForSeq2SeqLM"]
        PEFT["PEFT Model<br/>PeftModel wrapper"]
        TOK["Tokenizer<br/>AutoTokenizer"]
    end
    
    subgraph "Module State"
        CACHE["Module Cache<br/>Dict[str, StateDict]"]
        WEIGHTS["Composition Weights<br/>List[float]"]
        FINAL["Final State Dict<br/>Composed LoRA"]
    end
    
    subgraph "Optimization State"
        OPT["NGOpt Optimizer<br/>nevergrad.optimizers"]
        REC["Recommendation<br/>Optimal weights"]
    end
    
    BASE --> PEFT
    CACHE --> FINAL
    WEIGHTS --> FINAL
    FINAL --> PEFT
    
    OPT --> WEIGHTS
    REC --> WEIGHTS
```

Sources: [lorahub/algorithm.py:18-65](), [lorahub/algorithm.py:244-286]()

### Memory Management

The system implements several memory optimization strategies:

- **Selective Caching**: Only active modules loaded into memory
- **State Dict Focus**: Full models discarded after state extraction  
- **Device Management**: Automatic GPU/CPU placement based on availability
- **Deep Copy Safety**: Prevents unintended cache modifications

The module management system provides the foundation for LoRAHub's dynamic composition capabilities, enabling efficient discovery, loading, and combination of task-specific LoRA modules.

Sources: [lorahub/algorithm.py:18-65](), [lorahub/constant.py:1-198]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.py](example.py)
- [reproduce_bbh.py](reproduce_bbh.py)

</details>



This document demonstrates practical applications of the LoRAHub system through two key scenarios: basic usage with date inference tasks and comprehensive evaluation on the Big-Bench Hard benchmark. The examples show how to use the core LoRAHub learning and inference algorithms in real-world scenarios.

For information about the core algorithms themselves, see [Core Algorithm](#2). For deployment in production environments, see [Deployment](#5).

## Basic Usage Example

The primary usage demonstration is provided in [example.py:1-234](), which implements a complete date inference task to show LoRAHub's two-stage learning process. This example uses a specific subset of reasoning tasks focused on temporal date calculations.

### Example Workflow

The basic usage follows a structured workflow that demonstrates both the learning and inference phases:

**Example Workflow - Date Inference Task**
```mermaid
graph TD
    Examples["get_examples_for_learning()"] --> Learning["lorahub_learning()"]
    Modules["get_lora_module_list()"] --> Learning
    Learning --> Weights["module_weights"]
    Learning --> Model["composed_model"]
    Learning --> Tokenizer["tokenizer"]
    
    TestData["get_examples_for_inference()"] --> Inference["lorahub_inference()"]
    Model --> Inference
    Tokenizer --> Inference
    Weights --> Inference
    
    Inference --> Predictions["predictions"]
    Inference --> Performance["task_accuracy"]
    
    Learning --> |"max_inference_step=40<br/>batch_size=5"| Learning
    Inference --> |"batch_size=10"| Inference
```

Sources: [example.py:190-234]()

### Learning Phase Configuration

The learning phase uses a carefully selected set of examples and modules:

| Component | Configuration | Code Reference |
|-----------|---------------|----------------|
| **Training Examples** | 5 date inference problems | [example.py:10-21]() |
| **LoRA Modules** | 20 randomly selected from pool | [example.py:182-187]() |
| **Optimization Steps** | 40 maximum iterations | [example.py:208]() |
| **Batch Size** | 5 examples per batch | [example.py:209]() |

The `get_lora_module_list()` function implements a simple random sampling strategy with a fixed seed for reproducibility:

```python
random.seed(42)
return random.sample(LORA_MODULE_NAMES, 20)
```

Sources: [example.py:182-187]()

### Inference Phase Evaluation  

The inference phase processes a substantially larger test set to evaluate the learned composition:

| Metric | Value | Description |
|--------|-------|-------------|
| **Test Examples** | 179 date inference problems | [example.py:24-179]() |
| **Batch Size** | 10 examples per inference batch | [example.py:225]() |
| **Output Format** | Multiple choice (A-F options) | [example.py:12-20]() |

**Data Flow in Basic Example**
```mermaid
graph LR
    subgraph "Learning Data"
        L1["5 training examples<br/>get_examples_for_learning()"]
        L2["20 LoRA modules<br/>LORA_MODULE_NAMES"]
    end
    
    subgraph "LoRAHub Learning"
        LA["lorahub_learning()<br/>algorithm.py"]
    end
    
    subgraph "Model Output"
        W["module_weights"]
        M["model"]
        T["tokenizer"]
    end
    
    subgraph "Inference Data"
        I1["179 test examples<br/>get_examples_for_inference()"]
    end
    
    subgraph "LoRAHub Inference"
        LI["lorahub_inference()<br/>algorithm.py"]
    end
    
    subgraph "Results"
        P["predictions"]
        A["accuracy"]
    end
    
    L1 --> LA
    L2 --> LA
    LA --> W
    LA --> M
    LA --> T
    
    I1 --> LI
    M --> LI
    T --> LI
    LI --> P
    LI --> A
```

Sources: [example.py:190-230]()

## Big-Bench Hard Evaluation

The [reproduce_bbh.py:1-119]() script implements comprehensive evaluation against the Big-Bench Hard benchmark, comparing LoRAHub against baseline FLAN-T5 models across multiple evaluation scenarios.

### Evaluation Methodology

The BBH evaluation implements three distinct evaluation strategies:

**BBH Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Dataset Preparation"
        Download["wget data_bbh.zip<br/>reproduce_bbh.py:110"]
        Unzip["unzip data_bbh.zip<br/>reproduce_bbh.py:112"]
    end
    
    subgraph "Evaluation Methods"
        ZS["evaluate_flan_results_zero_shot()<br/>reproduce_bbh.py:10-26"]
        FS["evaluate_flan_results_few_shot()<br/>reproduce_bbh.py:28-44"]
        LH["evaluate_lorahub_results_few_shot()<br/>reproduce_bbh.py:46-105"]
    end
    
    subgraph "Baselines"
        FLAN["google/flan-t5-large<br/>Zero-shot & Few-shot"]
    end
    
    subgraph "LoRAHub Approach"
        SEEDS["5 random seeds<br/>reproduce_bbh.py:76-77"]
        MODULES["20 random LoRA modules<br/>reproduce_bbh.py:80"]
        LEARN["lorahub_learning()<br/>reproduce_bbh.py:85-89"]
        INFER["lorahub_inference()<br/>reproduce_bbh.py:96-101"]
    end
    
    Download --> Unzip
    Unzip --> ZS
    Unzip --> FS  
    Unzip --> LH
    
    ZS --> FLAN
    FS --> FLAN
    
    LH --> SEEDS
    SEEDS --> MODULES
    MODULES --> LEARN
    LEARN --> INFER
```

Sources: [reproduce_bbh.py:107-119]()

### Multi-Seed Robustness Testing

The LoRAHub evaluation implements robust statistical testing using multiple random seeds:

| Parameter | Configuration | Purpose |
|-----------|---------------|---------|
| **Seeds** | 1, 2, 3, 4, 5 | Statistical robustness |
| **Examples per Task** | 5 learning examples | Few-shot learning |
| **Module Selection** | 20 random per seed | Composition diversity |
| **Optimization Steps** | 40 maximum | Learning convergence |

The evaluation process for each task follows this pattern:

```python
for seed in range(1, 6):
    random.seed(seed)
    modules = random.sample(LORA_MODULE_NAMES, 20)
    module_weights, model, tokenizer = lorahub_learning(...)
    _, task_acc = lorahub_inference(...)
    task_perf_list.append(task_acc)
```

Sources: [reproduce_bbh.py:76-102]()

### Dataset Structure

The BBH dataset follows a standardized format across all evaluation tasks:

**BBH Dataset Structure**
```mermaid
graph LR
    subgraph "data_bbh/"
        subgraph "task_name/"
            EX["example.jsonl<br/>Learning examples"]
            ZS["zero_shot.jsonl<br/>Test examples"]
            FS["few_shot.jsonl<br/>Few-shot examples"]
        end
    end
    
    subgraph "JSON Line Format"
        CTX["context: input text"]
        COMP["completion: expected output"]
    end
    
    EX --> CTX
    EX --> COMP
    ZS --> CTX
    ZS --> COMP
    FS --> CTX
    FS --> COMP
```

Sources: [reproduce_bbh.py:16-19](), [reproduce_bbh.py:34-37](), [reproduce_bbh.py:54-57]()

### Performance Reporting

The evaluation system calculates comprehensive performance metrics:

```python
avg_perf = sum(task_perf_list) / len(task_perf_list)
max_perf = max(task_perf_list)
print("average perf:", avg_perf, "best perf:", max_perf)
```

This provides both central tendency (average across seeds) and best-case performance (maximum across seeds) for each task, enabling robust comparison against baseline methods.

Sources: [reproduce_bbh.py:103-104]()

---

# Page: Basic Usage Example

# Basic Usage Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example.py](example.py)

</details>



This page demonstrates the complete LoRAHub workflow through the main example script. It covers the end-to-end process of composing LoRA modules for a new task and evaluating their performance, providing a concrete implementation walkthrough of the two-stage Compose-Adapt algorithm.

For detailed information about the underlying algorithms, see [Core Algorithm](#2). For evaluation methodologies and benchmarks, see [Big-Bench Hard Evaluation](#3.2).

## Overview and Workflow

The example demonstrates LoRAHub on a date inference task, where the model must answer multiple-choice questions about dates based on contextual clues. The complete workflow follows these stages:

```mermaid
graph TB
    subgraph "Setup Phase"
        A[get_lora_module_list] --> B["Select 20 modules from LORA_MODULE_NAMES"]
        C[get_examples_for_learning] --> D["Prepare 5 few-shot examples"]
    end
    
    subgraph "Learning Phase"
        B --> E[lorahub_learning]
        D --> E
        E --> F["Optimized module weights"]
        E --> G["Composed model + tokenizer"]
    end
    
    subgraph "Inference Phase"
        H[get_examples_for_inference] --> I["Prepare 178 test examples"]
        F --> J[lorahub_inference]
        G --> J
        I --> J
        J --> K["Predictions + accuracy"]
    end
    
    style E fill:#ffecb3
    style J fill:#ffecb3
```

**Example Workflow in `example.py`**

Sources: [example.py:190-233]()

## Module Selection Strategy

The example implements a simple random selection strategy to choose 20 LoRA modules from the available pool. This demonstrates how users can implement custom filtering logic based on their specific requirements.

```mermaid
graph LR
    A["LORA_MODULE_NAMES<br/>(196+ modules)"] --> B[get_lora_module_list]
    B --> C["random.sample(LORA_MODULE_NAMES, 20)"]
    C --> D["Selected modules list"]
    
    style B fill:#e3f2fd
```

**Module Selection Process**

The selection process is implemented in [example.py:182-187]():

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `get_lora_module_list()` | Select subset of LoRA modules | Random sampling with seed=42 |
| Input | `LORA_MODULE_NAMES` from constant.py | 196+ available modules |
| Output | List of 20 module names | Reproducible selection |

Sources: [example.py:182-187](), [lorahub/constant.py]()

## Learning Examples Preparation

The learning phase requires few-shot examples that demonstrate the target task. The example provides 5 carefully crafted date inference problems that serve as the foundation for module composition.

```mermaid
graph TD
    A[get_examples_for_learning] --> B["5 date inference examples"]
    B --> C["Input: Date reasoning prompt"]
    B --> D["Output: Multiple choice answer"]
    
    E["Example format:<br/>{'input': 'context + question',<br/> 'output': '(A)'}"] --> F[example_inputs]
    E --> G[examples_outputs]
    
    F --> H[lorahub_learning]
    G --> H
```

**Learning Examples Structure**

Each learning example follows a consistent format combining context, question, and multiple-choice options. The examples are defined in [example.py:6-21]():

| Component | Description | Example |
|-----------|-------------|---------|
| Context | Date-related scenario | "Jane is celebrating the last day of Jan 2012" |
| Question | What date to infer | "What is the date tomorrow in MM/DD/YYYY?" |
| Options | Multiple choice answers | "(A) 02/02/2012 (B) 02/15/2012 ..." |
| Output | Correct answer label | "(E)" |

Sources: [example.py:6-21](), [example.py:198-202]()

## LoRAHub Learning Process

The learning process implements the core Compose-Adapt algorithm, taking the selected modules and few-shot examples to produce optimized module weights and a composed model.

```mermaid
graph TB
    subgraph "Inputs to lorahub_learning"
        A["lora_module_list<br/>(20 modules)"]
        B["example_inputs<br/>(5 prompts)"]
        C["examples_outputs<br/>(5 answers)"]
        D["max_inference_step: 40"]
        E["batch_size: 5"]
    end
    
    subgraph "Learning Algorithm"
        F[lorahub_learning]
        A --> F
        B --> F
        C --> F
        D --> F
        E --> F
    end
    
    subgraph "Outputs"
        F --> G["module_weights<br/>(optimized coefficients)"]
        F --> H["model<br/>(composed LoRA model)"]
        F --> I["tokenizer<br/>(text processor)"]
    end
    
    style F fill:#ffecb3
```

**Learning Function Invocation**

The learning call is executed in [example.py:205-209]() with specific hyperparameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `lora_module_list` | 20 selected modules | Modules to compose |
| `example_inputs` | 5 input prompts | Learning examples |
| `example_outputs` | 5 target answers | Expected responses |
| `max_inference_step` | 40 | Optimization iterations |
| `batch_size` | 5 | Processing batch size |

The function returns optimized weights that determine how much each LoRA module contributes to the final composed model.

Sources: [example.py:205-209](), [lorahub/algorithm.py]()

## Inference Examples and Evaluation

After learning, the system evaluates the composed model on a larger set of test examples to measure task performance. The inference phase uses 178 additional date inference problems.

```mermaid
graph TB
    subgraph "Inference Setup"
        A[get_examples_for_inference] --> B["178 test examples"]
        B --> C["example_inputs (prompts)"]
        B --> D["examples_outputs (ground truth)"]
    end
    
    subgraph "Inference Execution"
        E["Composed model + tokenizer<br/>(from learning phase)"]
        C --> F[lorahub_inference]
        D --> F
        E --> F
        G["batch_size: 10"] --> F
    end
    
    subgraph "Results"
        F --> H["example_predictions<br/>(model outputs)"]
        F --> I["perf<br/>(task accuracy)"]
    end
    
    style F fill:#ffecb3
```

**Inference Function Configuration**

The inference process is configured in [example.py:222-227]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `example_inputs` | 178 test prompts | Questions to answer |
| `model_or_name_path` | Composed model | Optimized LoRA composition |
| `tokenizer_or_tokenizer_path` | Tokenizer | Text processing component |
| `batch_size` | 10 | Inference batch size |
| `example_outputs` | Ground truth answers | For accuracy calculation |

The function returns both the model's predictions and the calculated accuracy score.

Sources: [example.py:222-227](), [example.py:24-179]()

## Complete Execution Flow

The main execution function orchestrates the entire workflow, demonstrating how all components work together to solve a new task through LoRA module composition.

```mermaid
graph TD
    A[main] --> B["Print selected modules"]
    B --> C["Prepare learning examples"]
    C --> D["Execute lorahub_learning"]
    D --> E["Print module weights"]
    E --> F["Prepare inference examples"]
    F --> G["Execute lorahub_inference"]
    G --> H["Print predictions & accuracy"]
    
    I["Module Selection"] -.-> B
    J["Learning Phase"] -.-> D
    K["Inference Phase"] -.-> G
    
    style D fill:#ffecb3
    style G fill:#ffecb3
```

**Main Function Structure**

The main function in [example.py:190-233]() provides a complete demonstration with diagnostic output:

1. **Module Selection**: Displays the 20 randomly selected LoRA modules
2. **Learning Execution**: Runs the composition algorithm and shows optimized weights
3. **Inference Execution**: Evaluates the composed model and reports accuracy

This structure serves as a template for implementing LoRAHub on new tasks, showing exactly how to prepare data, configure parameters, and interpret results.

Sources: [example.py:190-233]()

## Key Code Entities Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `lorahub_learning` | [lorahub/algorithm.py]() | Core learning algorithm |
| `lorahub_inference` | [lorahub/algorithm.py]() | Inference with composed model |
| `LORA_MODULE_NAMES` | [lorahub/constant.py]() | Available LoRA modules registry |
| `get_examples_for_learning` | [example.py:6-21]() | Learning examples generator |
| `get_examples_for_inference` | [example.py:24-179]() | Test examples generator |
| `get_lora_module_list` | [example.py:182-187]() | Module selection strategy |
| `main` | [example.py:190-233]() | Complete workflow orchestration |

Sources: [example.py:1-233](), [lorahub/algorithm.py](), [lorahub/constant.py]()

---

# Page: Big-Bench Hard Evaluation

# Big-Bench Hard Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reproduce_bbh.py](reproduce_bbh.py)

</details>



This page documents the Big-Bench Hard (BBH) evaluation system implemented in LoRAHub, which provides a comprehensive benchmarking framework to measure the performance of LoRAHub's dynamic LoRA composition against baseline approaches. The evaluation reproduces the BBH benchmark results reported in the LoRAHub paper and demonstrates the effectiveness of the two-stage Compose-Adapt algorithm on challenging reasoning tasks.

For basic usage examples of LoRAHub, see [Basic Usage Example](#3.1). For details about the core learning and inference algorithms being evaluated, see [Learning Process](#2.1) and [Inference System](#2.2).

## Evaluation Overview

The BBH evaluation system implements three distinct evaluation modes to provide comprehensive performance comparison:

1. **Zero-shot FLAN baseline** - Direct evaluation of the base FLAN-T5 model without any task-specific adaptation
2. **Few-shot FLAN baseline** - FLAN-T5 model evaluated with few-shot in-context learning examples  
3. **LoRAHub few-shot** - LoRAHub's dynamic LoRA composition trained on few-shot examples

### BBH Evaluation Pipeline

```mermaid
graph TD
    subgraph "Data Acquisition"
        DOWNLOAD["wget BBH dataset<br/>data_bbh.zip"]
        EXTRACT["unzip data_bbh.zip<br/>Extract task directories"]
    end
    
    subgraph "Dataset Structure"
        TASKS["BBH Tasks<br/>Multiple subdirectories"]
        ZERO["zero_shot.jsonl<br/>Test examples"]
        FEW["few_shot.jsonl<br/>In-context examples"]
        EXAMPLES["example.jsonl<br/>Training examples"]
    end
    
    subgraph "Evaluation Modes"
        EVAL_ZERO["evaluate_flan_results_zero_shot()<br/>Base model only"]
        EVAL_FEW["evaluate_flan_results_few_shot()<br/>Base model + context"]
        EVAL_LORAHUB["evaluate_lorahub_results_few_shot()<br/>LoRAHub composition"]
    end
    
    subgraph "Core Functions"
        LEARNING["lorahub_learning()<br/>Compose + Adapt"]
        INFERENCE["lorahub_inference()<br/>Evaluate performance"]
    end
    
    DOWNLOAD --> EXTRACT
    EXTRACT --> TASKS
    TASKS --> ZERO
    TASKS --> FEW  
    TASKS --> EXAMPLES
    
    ZERO --> EVAL_ZERO
    FEW --> EVAL_FEW
    EXAMPLES --> EVAL_LORAHUB
    ZERO --> EVAL_LORAHUB
    
    EVAL_ZERO --> INFERENCE
    EVAL_FEW --> INFERENCE
    EVAL_LORAHUB --> LEARNING
    LEARNING --> INFERENCE
```

*Sources: [reproduce_bbh.py:108-118]()*

## Dataset Structure and Acquisition

The BBH evaluation automatically downloads the benchmark dataset from the LoRAHub releases if not already present. The dataset follows a structured format with separate files for different evaluation scenarios.

### Data Organization

| File Type | Purpose | Usage |
|-----------|---------|--------|
| `zero_shot.jsonl` | Test examples without context | Zero-shot baseline evaluation |
| `few_shot.jsonl` | Test examples with in-context examples | Few-shot baseline evaluation |  
| `example.jsonl` | Training examples for learning | LoRAHub learning phase |

Each JSONL file contains records with `context` and `completion` fields representing input prompts and expected outputs respectively.

*Sources: [reproduce_bbh.py:108-112]()*

## Evaluation Methodologies

### Zero-Shot FLAN Baseline

The zero-shot evaluation provides a baseline by testing the unmodified FLAN-T5 model directly on BBH tasks without any task-specific examples or adaptation.

```mermaid
graph LR
    subgraph "Zero-Shot Process"
        TASK_DIR["Task Directory<br/>sub_dir"]
        ZERO_FILE["zero_shot.jsonl<br/>Test data"]
        PARSE["Parse JSONL<br/>context + completion"]
        INFERENCE_ZERO["lorahub_inference()<br/>flan_model_name, batch_size=16"]
        RESULTS_ZERO["Task Performance<br/>Accuracy metrics"]
    end
    
    TASK_DIR --> ZERO_FILE
    ZERO_FILE --> PARSE
    PARSE --> INFERENCE_ZERO
    INFERENCE_ZERO --> RESULTS_ZERO
```

*Sources: [reproduce_bbh.py:10-25]()*

### Few-Shot FLAN Baseline

The few-shot evaluation tests the base FLAN model's in-context learning capabilities by providing example demonstrations within the input context.

```mermaid
graph LR
    subgraph "Few-Shot Process"
        TASK_DIR_FEW["Task Directory<br/>sub_dir"]
        FEW_FILE["few_shot.jsonl<br/>Context with examples"]
        PARSE_FEW["Parse JSONL<br/>context + completion"]
        INFERENCE_FEW["lorahub_inference()<br/>flan_model_name, batch_size=16"]
        RESULTS_FEW["Task Performance<br/>Accuracy metrics"]
    end
    
    TASK_DIR_FEW --> FEW_FILE
    FEW_FILE --> PARSE_FEW
    PARSE_FEW --> INFERENCE_FEW
    INFERENCE_FEW --> RESULTS_FEW
```

*Sources: [reproduce_bbh.py:28-43]()*

### LoRAHub Few-Shot Evaluation

The LoRAHub evaluation implements the complete two-stage Compose-Adapt process, using few-shot examples for learning optimal LoRA module combinations.

#### LoRAHub Evaluation Process

```mermaid
graph TD
    subgraph "Data Preparation"
        EXAMPLE_FILE["example.jsonl<br/>Learning examples"]
        ZERO_TEST["zero_shot.jsonl<br/>Test examples"]
        RANDOM_SELECT["random.seed(42)<br/>Select 5 examples"]
        SELECTED["5 example_inputs<br/>5 example_outputs"]
    end
    
    subgraph "Multi-Seed Evaluation"
        SEED_LOOP["for seed in range(1, 6)<br/>5 random seeds"]
        MODULE_SAMPLE["random.sample()<br/>20 LoRA modules"]
        LEARNING_STAGE["lorahub_learning()<br/>max_inference_step=40"]
        INFERENCE_STAGE["lorahub_inference()<br/>batch_size=10"]
        COLLECT_PERF["task_perf_list.append()<br/>Collect accuracy"]
    end
    
    subgraph "Results Analysis"
        AVG_PERF["avg_perf = sum/len<br/>Average performance"]
        MAX_PERF["max_perf = max()<br/>Best performance"]
        REPORT["Print results<br/>avg and best perf"]
    end
    
    EXAMPLE_FILE --> RANDOM_SELECT
    ZERO_TEST --> SELECTED
    RANDOM_SELECT --> SELECTED
    
    SELECTED --> SEED_LOOP
    SEED_LOOP --> MODULE_SAMPLE
    MODULE_SAMPLE --> LEARNING_STAGE
    LEARNING_STAGE --> INFERENCE_STAGE
    INFERENCE_STAGE --> COLLECT_PERF
    
    COLLECT_PERF --> AVG_PERF
    COLLECT_PERF --> MAX_PERF
    AVG_PERF --> REPORT
    MAX_PERF --> REPORT
```

*Sources: [reproduce_bbh.py:46-104]()*

## LoRAHub Learning Configuration

The BBH evaluation uses specific hyperparameters optimized for the benchmark tasks:

### Learning Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_inference_step` | 40 | Number of optimization iterations |
| `batch_size` (learning) | 5 | Batch size for learning phase |
| `batch_size` (inference) | 10 | Batch size for evaluation phase |
| `lora_module_count` | 20 | Number of LoRA modules to compose |
| `example_count` | 5 | Number of few-shot examples |
| `seed_count` | 5 | Number of random seeds for stability |

### Module Selection Process

The evaluation implements a robust module selection and evaluation strategy:

```python
def get_lora_module_list():
    return random.sample(LORA_MODULE_NAMES, 20)
```

This function randomly samples 20 LoRA modules from the complete set of available modules defined in `LORA_MODULE_NAMES` constant, ensuring diverse composition experiments across different seeds.

*Sources: [reproduce_bbh.py:79-82]()*

## Results Reporting and Analysis

The evaluation system provides comprehensive performance metrics through multiple statistical measures:

### Performance Aggregation

For each BBH task, the system collects performance across 5 different random seeds and reports:
- **Average Performance**: Mean accuracy across all seeds
- **Best Performance**: Maximum accuracy achieved across seeds

This multi-seed approach ensures statistical robustness and accounts for the stochastic nature of both the module selection and optimization processes.

### Evaluation Output

The system prints detailed progress information including:
- Task names being evaluated
- Optimized module weights for each composition
- Individual seed performances
- Final aggregated statistics

*Sources: [reproduce_bbh.py:76-104]()*

## Integration with Core Algorithm

The BBH evaluation seamlessly integrates with LoRAHub's core algorithm components:

### Algorithm Integration

```mermaid
graph TB
    subgraph "reproduce_bbh.py Functions"
        EVAL_ZERO_FUNC["evaluate_flan_results_zero_shot"]
        EVAL_FEW_FUNC["evaluate_flan_results_few_shot"] 
        EVAL_LORAHUB_FUNC["evaluate_lorahub_results_few_shot"]
    end
    
    subgraph "lorahub.algorithm Components"
        LEARNING_ALG["lorahub_learning()<br/>Compose + Adapt"]
        INFERENCE_ALG["lorahub_inference()<br/>Model evaluation"]
    end
    
    subgraph "lorahub.constant"
        MODULE_NAMES["LORA_MODULE_NAMES<br/>Available modules"]
    end
    
    EVAL_ZERO_FUNC --> INFERENCE_ALG
    EVAL_FEW_FUNC --> INFERENCE_ALG
    EVAL_LORAHUB_FUNC --> LEARNING_ALG
    EVAL_LORAHUB_FUNC --> INFERENCE_ALG
    EVAL_LORAHUB_FUNC --> MODULE_NAMES
```

*Sources: [reproduce_bbh.py:1-5](), [reproduce_bbh.py:85-101]()*

## Execution Workflow

The complete BBH evaluation executes through a sequential workflow that provides comprehensive benchmark coverage:

1. **Dataset Verification**: Automatically downloads BBH dataset if not present
2. **Zero-Shot Baseline**: Evaluates base FLAN-T5 performance without adaptation
3. **Few-Shot Baseline**: Evaluates FLAN-T5 with in-context learning
4. **LoRAHub Evaluation**: Performs dynamic LoRA composition and adaptation
5. **Results Comparison**: Enables direct comparison between all three approaches

This systematic approach enables researchers to reproduce the paper's results and validate LoRAHub's performance claims against established baselines.

*Sources: [reproduce_bbh.py:107-118]()*

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download_flan.py](download_flan.py)
- [run.sh](run.sh)
- [train_model.py](train_model.py)

</details>



The LoRAHub training pipeline transforms raw FLAN datasets into task-specific LoRA modules that can be dynamically composed during inference. This pipeline consists of three main stages: data acquisition from FLAN datasets, individual LoRA module training, and batch orchestration across multiple tasks.

The training pipeline produces the LoRA modules referenced in `LORA_MODULE_NAMES` and used by the core learning algorithms. For information about how these trained modules are used during inference, see [Core Algorithm](#2). For deployment of trained models, see [Deployment](#5).

## Pipeline Architecture

The training pipeline follows a systematic approach to create a diverse pool of LoRA modules:

```mermaid
graph TD
    subgraph "Data Acquisition Stage"
        FLAN_SOURCE["FLAN Dataset Source<br/>conceptofmind/FLAN_2022<br/>or lorahub/flanv2"]
        DOWNLOAD["download_flan.py<br/>download_flan_v2()"]
        FILTER["Task Filtering<br/>template_type == zs_noopt"]
        SPLIT["Task-wise Splitting<br/>196+ individual tasks"]
        TASK_FILES["Individual Task Files<br/>flan_task/*.json"]
    end
    
    subgraph "Training Stage"
        TRAIN_SCRIPT["train_model.py<br/>Seq2SeqTrainer"]
        LORA_CONFIG["LoraConfig<br/>r=16, alpha=32"]
        BASE_MODEL["google/flan-t5-large<br/>Base Model"]
        TRAINED_MODULE["Trained LoRA Module<br/>checkpoints_flan_t5_large/"]
    end
    
    subgraph "Orchestration Stage"
        RUN_SCRIPT["run.sh<br/>Batch Processing"]
        ACCELERATE["accelerate launch<br/>Distributed Training"]
        MULTIPLE_MODULES["196+ LoRA Modules<br/>Task-specific Adapters"]
    end
    
    subgraph "Model Registry"
        HF_HUB["Hugging Face Hub<br/>lorahub/* namespace"]
        CONSTANT_PY["lorahub/constant.py<br/>LORA_MODULE_NAMES"]
    end
    
    FLAN_SOURCE --> DOWNLOAD
    DOWNLOAD --> FILTER
    FILTER --> SPLIT
    SPLIT --> TASK_FILES
    
    TASK_FILES --> TRAIN_SCRIPT
    BASE_MODEL --> TRAIN_SCRIPT
    LORA_CONFIG --> TRAIN_SCRIPT
    TRAIN_SCRIPT --> TRAINED_MODULE
    
    RUN_SCRIPT --> ACCELERATE
    ACCELERATE --> TRAIN_SCRIPT
    TRAINED_MODULE --> MULTIPLE_MODULES
    
    MULTIPLE_MODULES --> HF_HUB
    HF_HUB --> CONSTANT_PY
```

Sources: [download_flan.py:1-35](), [train_model.py:1-648](), [run.sh:1-47]()

## Data Processing Flow

The data acquisition stage transforms the monolithic FLAN dataset into task-specific training files:

```mermaid
graph LR
    subgraph "Raw Dataset"
        FLAN22["conceptofmind/FLAN_2022<br/>Raw FLAN Dataset"]
        FLANV2["lorahub/flanv2<br/>Preprocessed Alternative"]
    end
    
    subgraph "Processing Pipeline"
        LOAD["load_dataset()<br/>Load from Hub"]
        FILTER_TYPE["Filter by template_type<br/>zs_noopt only"]
        GROUP_TASKS["Group by task_name<br/>dataset.unique()"]
        SAMPLE_SIZE["Size Limiting<br/>max 10,000 examples"]
        SAVE_JSON["Save to JSON<br/>flan_task/*.json"]
    end
    
    subgraph "Output Structure"
        TASK1["task1.json<br/>inputs/targets"]
        TASK2["task2.json<br/>inputs/targets"] 
        TASKN["taskN.json<br/>196+ task files"]
    end
    
    FLAN22 --> LOAD
    FLANV2 --> LOAD
    LOAD --> FILTER_TYPE
    FILTER_TYPE --> GROUP_TASKS
    GROUP_TASKS --> SAMPLE_SIZE
    SAMPLE_SIZE --> SAVE_JSON
    
    SAVE_JSON --> TASK1
    SAVE_JSON --> TASK2
    SAVE_JSON --> TASKN
```

Sources: [download_flan.py:7-24](), [download_flan.py:25-29]()

## Training Configuration

The LoRA training process uses specific configurations optimized for seq2seq tasks:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `lora_r` | 16 | LoRA rank parameter |
| `lora_alpha` | 32 | LoRA scaling factor |
| `lora_dropout` | 0.1 | Dropout rate for LoRA layers |
| `task_type` | SEQ_2_SEQ_LM | PEFT task type |
| `base_model` | google/flan-t5-large | Foundation model |
| `batch_size` | 10 (train) / 48 (eval) | Training batch sizes |
| `learning_rate` | 2e-4 | Optimizer learning rate |
| `num_epochs` | 20 | Maximum training epochs |
| `max_seq_length` | 1024 | Input sequence limit |
| `max_answer_length` | 256 | Output sequence limit |

Sources: [train_model.py:389-395](), [run.sh:1-2](), [run.sh:23-44]()

## LoRA Module Training Process

The `train_model.py` script implements the core training logic using HuggingFace transformers and PEFT:

```mermaid
graph TD
    subgraph "Model Setup"
        ARGS["ModelArguments<br/>DataTrainingArguments<br/>Seq2SeqTrainingArguments"]
        CONFIG["AutoConfig.from_pretrained()<br/>google/flan-t5-large"]
        TOKENIZER["AutoTokenizer.from_pretrained()"]
        BASE["AutoModelForSeq2SeqLM.from_pretrained()"]
        PEFT_CONFIG["LoraConfig<br/>SEQ_2_SEQ_LM task"]
        PEFT_MODEL["get_peft_model(model, peft_config)"]
    end
    
    subgraph "Data Processing"
        RAW_DATA["load_dataset('json')<br/>Task-specific file"]
        TRAIN_SPLIT["80% training split"]
        VAL_SPLIT["20% validation split"]
        PREPROCESS["preprocess_function()<br/>Tokenize inputs/targets"]
        DATA_COLLATOR["DataCollatorForSeq2Seq"]
    end
    
    subgraph "Training Loop"
        TRAINER["Seq2SeqTrainer<br/>HuggingFace trainer"]
        TRAIN["trainer.train()<br/>20 epochs max"]
        EVAL["trainer.evaluate()<br/>exact_match + BLEU"]
        SAVE["trainer.save_model()<br/>LoRA weights only"]
    end
    
    ARGS --> CONFIG
    CONFIG --> TOKENIZER
    CONFIG --> BASE
    BASE --> PEFT_CONFIG
    PEFT_CONFIG --> PEFT_MODEL
    
    RAW_DATA --> TRAIN_SPLIT
    RAW_DATA --> VAL_SPLIT
    TRAIN_SPLIT --> PREPROCESS
    VAL_SPLIT --> PREPROCESS
    PREPROCESS --> DATA_COLLATOR
    
    PEFT_MODEL --> TRAINER
    DATA_COLLATOR --> TRAINER
    TRAINER --> TRAIN
    TRAIN --> EVAL
    EVAL --> SAVE
```

Sources: [train_model.py:367-396](), [train_model.py:348-357](), [train_model.py:436-451](), [train_model.py:569-578](), [train_model.py:580-598]()

## Batch Orchestration

The `run.sh` script automates training across all task files in the `flan_task` directory:

```mermaid
graph TD
    subgraph "Environment Setup"
        ENV_VARS["export LORA_RANK=16<br/>export OUTPUT_PREFIX=checkpoints_flan_t5_large"]
    end
    
    subgraph "File Processing Loop"
        SCAN_DIR["for file in flan_task/*"]
        CHECK_FILE["if [ -f '$file' ]"]
        EXTRACT_NAME["basename + prefix extraction<br/>Handle colons in filenames"]
        CHECK_EXISTS["if [ ! -d '$OUTPUT_PREFIX/$prefix' ]"]
    end
    
    subgraph "Training Execution"
        ACCELERATE_CMD["accelerate launch train_model.py"]
        TRAIN_ARGS["--model_name_or_path google/flan-t5-large<br/>--dataset_name $file<br/>--lora_r $LORA_RANK<br/>--output_dir $OUTPUT_PREFIX/$prefix"]
    end
    
    subgraph "Output Organization"
        CHECKPOINT_DIR["checkpoints_flan_t5_large/<br/>task1/<br/>task2/<br/>...taskN/"]
    end
    
    ENV_VARS --> SCAN_DIR
    SCAN_DIR --> CHECK_FILE
    CHECK_FILE --> EXTRACT_NAME
    EXTRACT_NAME --> CHECK_EXISTS
    CHECK_EXISTS --> ACCELERATE_CMD
    ACCELERATE_CMD --> TRAIN_ARGS
    TRAIN_ARGS --> CHECKPOINT_DIR
```

Sources: [run.sh:1-2](), [run.sh:4-16](), [run.sh:17-44]()

## Training Metrics and Evaluation

The training process uses multiple evaluation metrics to assess LoRA module quality:

| Metric | Function | Implementation |
|--------|----------|----------------|
| Exact Match | `get_exact_match()` | Case-insensitive string comparison |
| BLEU Score | `bleu_eval.compute()` | HuggingFace evaluate library |
| Training Loss | Built-in | Seq2SeqTrainer cross-entropy |
| Validation Loss | Built-in | Held-out 20% validation set |

The `compute_metrics` function combines these metrics during evaluation:

```python
# Implemented in train_model.py:541-558
def compute_metrics(eval_preds):
    # Decode predictions and labels
    decoded_preds = tokenizer.batch_decode(preds, skip_special_tokens=True)
    decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)
    
    # Calculate exact match and BLEU
    result = get_exact_match(predictions=decoded_preds, references=decoded_labels)
    bleu_result = bleu_eval.compute(predictions=decoded_preds, references=decoded_labels)
    return {"exact_match": result, "bleu": bleu_result["bleu"]}
```

Sources: [train_model.py:530-539](), [train_model.py:541-558](), [train_model.py:57-58]()

## Output Structure and Model Registry

The training pipeline produces organized LoRA modules ready for composition:

```
checkpoints_flan_t5_large/
├── task1/
│   ├── adapter_config.json
│   ├── adapter_model.bin
│   └── training_args.bin
├── task2/
│   ├── adapter_config.json
│   ├── adapter_model.bin
│   └── training_args.bin
└── ...196+ task directories
```

These trained modules are then uploaded to HuggingFace Hub under the `lorahub/*` namespace and registered in `LORA_MODULE_NAMES` for use by the core learning algorithms.

Sources: [run.sh:43](), [train_model.py:631-639]()

---

# Page: Data Acquisition

# Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download_flan.py](download_flan.py)

</details>



This document explains how to download and prepare the FLAN datasets that serve as the foundation for training individual LoRA modules in the LoRAHub system. The data acquisition process transforms the raw FLAN dataset into task-specific JSON files that can be consumed by the training pipeline.

For information about training LoRA modules using the acquired data, see [LoRA Model Training](#4.2). For orchestrating the complete training process, see [Training Orchestration](#4.3).

## Overview

The LoRAHub system requires a diverse collection of training tasks to create effective LoRA modules. The FLAN (Finetuning Language Models) dataset provides 196 distinct NLP tasks that serve this purpose. The data acquisition process downloads this dataset and organizes it into individual task files for efficient training.

**FLAN Dataset Processing Flow**

```mermaid
graph TD
    subgraph "Data Sources"
        ORIG["conceptofmind/FLAN_2022<br/>(deprecated)"]
        MIRROR["lorahub/flanv2<br/>(current)"]
    end
    
    subgraph "Processing Pipeline"
        DOWNLOAD["download_flan_v2()"]
        FILTER["Filter template_type<br/>== 'zs_noopt'"]
        GROUP["Group by task_name<br/>196 unique tasks"]
        SAMPLE["Sample large tasks<br/>max 10,000 examples"]
        SAVE["Save to JSON files<br/>flan_task/ directory"]
    end
    
    subgraph "Output Structure"
        TASKDIR["flan_task/"]
        JSONFILES["task1.json<br/>task2.json<br/>...<br/>task196.json"]
    end
    
    MIRROR --> DOWNLOAD
    DOWNLOAD --> FILTER
    FILTER --> GROUP
    GROUP --> SAMPLE
    SAMPLE --> SAVE
    SAVE --> TASKDIR
    TASKDIR --> JSONFILES
```

Sources: [download_flan.py:1-35]()

## Dataset Acquisition Methods

The system provides two methods for acquiring the FLAN dataset, implemented as separate functions in the acquisition script.

### Current Method: Snapshot Download

The primary acquisition method uses `download_flan_v2()` which downloads preprocessed files from a hosted repository:

| Function | Repository | Method | Status |
|----------|------------|--------|---------|
| `download_flan_v2()` | `lorahub/flanv2` | `snapshot_download()` | Active |
| `download_flan()` | `conceptofmind/FLAN_2022` | `load_dataset()` + processing | Deprecated |

The current implementation bypasses the filtering and processing steps by using pre-processed data:

- Downloads directly from `lorahub/flanv2` dataset repository
- Uses `snapshot_download()` from `huggingface_hub` 
- Saves files to local `flan_task` directory without symbolic links
- Eliminates the need for runtime filtering and sampling

Sources: [download_flan.py:25-29](), [download_flan.py:32-34]()

### Legacy Method: Direct Processing

The original `download_flan()` function demonstrates the complete processing pipeline but is no longer used due to dataset availability:

**Dataset Filtering Pipeline**

```mermaid
graph LR
    subgraph "Raw Dataset"
        FLAN["conceptofmind/FLAN_2022<br/>Full dataset"]
    end
    
    subgraph "Filter Stage"
        TEMPLATE["template_type filter<br/>== 'zs_noopt'"]
        UNIQUE["extract unique()<br/>task_name values"]
    end
    
    subgraph "Task Processing"
        TASKLOOP["For each task_name"]
        TASKFILTER["filter by task_name<br/>num_proc=32"]
        SIZECHECK["len > 10000?"]
        SHUFFLE["shuffle() + select()<br/>first 10,000"]
        SANITIZE["replace '/' with '_'<br/>in filename"]
        EXPORT["to_json()<br/>flan_task/{task}.json"]
    end
    
    FLAN --> TEMPLATE
    TEMPLATE --> UNIQUE
    UNIQUE --> TASKLOOP
    TASKLOOP --> TASKFILTER
    TASKFILTER --> SIZECHECK
    SIZECHECK -->|Yes| SHUFFLE
    SIZECHECK -->|No| SANITIZE
    SHUFFLE --> SANITIZE
    SANITIZE --> EXPORT
```

Sources: [download_flan.py:7-24]()

## Processing Parameters

The data acquisition process applies several filtering and sampling parameters to ensure manageable dataset sizes:

### Template Type Filtering

- **Filter Condition**: `template_type == "zs_noopt"`
- **Purpose**: Selects zero-shot examples without additional optimization prompts
- **Implementation**: Applied with 32 parallel processes for efficiency

### Task Size Management  

- **Size Threshold**: 10,000 examples per task
- **Sampling Strategy**: Random shuffle followed by selection of first 10,000 examples
- **Rationale**: Prevents memory issues and training imbalances from oversized tasks

### File Naming Convention

- **Character Replacement**: Forward slashes (`/`) replaced with underscores (`_`)
- **Purpose**: Ensures filesystem compatibility across platforms
- **Example**: `task/subtask` becomes `task_subtask.json`

Sources: [download_flan.py:10](), [download_flan.py:17-20](), [download_flan.py:22-23]()

## Output Structure

The acquisition process generates a structured directory of task-specific JSON files that serve as input for the LoRA training pipeline.

### Directory Layout

```
flan_task/
├── task1_name.json
├── task2_name.json
├── ...
└── task196_name.json
```

### Task File Format

Each JSON file contains filtered examples for a single task, structured as a HuggingFace datasets export:

- **Format**: JSON Lines with dataset metadata
- **Content**: Training examples with input/output pairs
- **Size Limit**: Maximum 10,000 examples per task
- **Encoding**: UTF-8 with filesystem-safe naming

**Dataset Organization by Task**

```mermaid
graph TB
    subgraph "FLAN Dataset Structure"
        DATASET["FLAN_2022 Dataset<br/>Multiple tasks mixed"]
    end
    
    subgraph "Task Grouping Process"
        EXTRACT["unique('task_name')<br/>Extract 196 task names"]
        SPLIT["filter() by task_name<br/>Create task-specific subsets"]
    end
    
    subgraph "Output Files"
        T1["task1.json<br/>Examples for task 1"]
        T2["task2.json<br/>Examples for task 2"]
        TN["task196.json<br/>Examples for task N"]
    end
    
    DATASET --> EXTRACT
    EXTRACT --> SPLIT
    SPLIT --> T1
    SPLIT --> T2  
    SPLIT --> TN
```

Sources: [download_flan.py:11-23]()

## Usage

The data acquisition script is designed to be run as a standalone module:

```bash
python download_flan.py
```

This executes the `download_flan_v2()` function by default, downloading the preprocessed FLAN dataset to the `flan_task` directory. The script automatically creates the output directory if it doesn't exist.

### Integration with Training Pipeline

The acquired task files serve as direct inputs to the LoRA training process:

- **Consumer**: `train_model.py` reads individual task JSON files
- **Directory**: `flan_task/` serves as the data root for training scripts
- **Format**: JSON files are compatible with HuggingFace datasets loading

Sources: [download_flan.py:5](), [download_flan.py:31-34]()

---

# Page: LoRA Model Training

# LoRA Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_model.py](train_model.py)

</details>



This document covers the individual LoRA module training system implemented in [train_model.py](). This script handles the fine-tuning of base language models with LoRA (Low-Rank Adaptation) on specific tasks to create specialized modules that can later be composed dynamically by the LoRAHub learning system.

For information about composing and using trained LoRA modules, see [Core Algorithm](#2). For orchestrating batch training of multiple modules, see [Training Orchestration](#4.3).

## Configuration System

The training system uses two main configuration dataclasses to manage model and data parameters:

### Training Configuration Architecture

```mermaid
graph TD
    subgraph "Configuration Classes"
        MA[ModelArguments]
        DTA[DataTrainingArguments] 
        STA[Seq2SeqTrainingArguments]
    end
    
    subgraph "ModelArguments Fields"
        MA_PATH["model_name_or_path"]
        MA_LORA_R["lora_r: 16"]
        MA_USE_LORA["use_lora_tuning: True"]
        MA_CACHE["cache_dir"]
    end
    
    subgraph "DataTrainingArguments Fields"
        DTA_DATASET["dataset_name"]
        DTA_INPUT["input_column: 'inputs'"]
        DTA_OUTPUT["output_column: 'outputs'"]
        DTA_MAX_SEQ["max_seq_length: 1024"]
        DTA_MAX_ANS["max_answer_length: 30"]
    end
    
    subgraph "Parser System"
        PARSER[HfArgumentParser]
        JSON_CONFIG["JSON config file"]
        CMD_ARGS["Command line args"]
    end
    
    MA --> MA_PATH
    MA --> MA_LORA_R
    MA --> MA_USE_LORA
    MA --> MA_CACHE
    
    DTA --> DTA_DATASET
    DTA --> DTA_INPUT
    DTA --> DTA_OUTPUT
    DTA --> DTA_MAX_SEQ
    DTA --> DTA_MAX_ANS
    
    PARSER --> MA
    PARSER --> DTA
    PARSER --> STA
    
    JSON_CONFIG --> PARSER
    CMD_ARGS --> PARSER
```

**Sources:** [train_model.py:60-104](), [train_model.py:106-265](), [train_model.py:272-278]()

### Key Configuration Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `model_name_or_path` | Required | Base model identifier (e.g., "google/flan-t5-base") |
| `lora_r` | 16 | LoRA rank parameter controlling adaptation capacity |
| `use_lora_tuning` | True | Enable/disable LoRA fine-tuning vs full fine-tuning |
| `dataset_name` | "sail/symbolic-instruction-tuning" | Dataset path for training |
| `input_column` | "inputs" | Column name for input sequences |
| `output_column` | "outputs" | Column name for target outputs |
| `max_seq_length` | 1024 | Maximum input sequence length |
| `max_answer_length` | 30 | Maximum output sequence length |

**Sources:** [train_model.py:66-103](), [train_model.py:112-171]()

## Training Pipeline Architecture

The training system follows a standard sequence-to-sequence fine-tuning pipeline with LoRA adaptation:

### Complete Training Flow

```mermaid
graph TD
    subgraph "Initialization"
        ARGS[parse_args_into_dataclasses]
        SEED[set_seed]
        LOGGING[setup_logging]
    end
    
    subgraph "Model Setup"
        CONFIG[AutoConfig.from_pretrained]
        TOKENIZER[AutoTokenizer.from_pretrained] 
        MODEL[AutoModelForSeq2SeqLM.from_pretrained]
        LORA_CONFIG[LoraConfig]
        PEFT_MODEL[get_peft_model]
    end
    
    subgraph "Data Pipeline"
        LOAD_DATASET[load_dataset]
        SPLIT[train_test_split]
        PREPROCESS[preprocess_function]
        DATA_COLLATOR[DataCollatorForSeq2Seq]
    end
    
    subgraph "Training Loop"
        TRAINER[Seq2SeqTrainer]
        TRAIN[trainer.train]
        EVALUATE[trainer.evaluate]
        SAVE[trainer.save_model]
    end
    
    subgraph "Publishing"
        PUSH_HUB[trainer.push_to_hub]
        LORAHUB_NS["lorahub/* namespace"]
    end
    
    ARGS --> SEED
    SEED --> LOGGING
    LOGGING --> CONFIG
    
    CONFIG --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> LORA_CONFIG
    LORA_CONFIG --> PEFT_MODEL
    
    PEFT_MODEL --> LOAD_DATASET
    LOAD_DATASET --> SPLIT
    SPLIT --> PREPROCESS
    PREPROCESS --> DATA_COLLATOR
    
    DATA_COLLATOR --> TRAINER
    TRAINER --> TRAIN
    TRAIN --> EVALUATE
    EVALUATE --> SAVE
    
    SAVE --> PUSH_HUB
    PUSH_HUB --> LORAHUB_NS
```

**Sources:** [train_model.py:267-321](), [train_model.py:367-396](), [train_model.py:569-578](), [train_model.py:631-639]()

## LoRA Configuration Setup

The system configures LoRA adaptation parameters specifically for sequence-to-sequence tasks:

### LoRA Parameter Configuration

```mermaid
graph LR
    subgraph "LoRA Setup Process"
        MODEL_LOADED[model: AutoModelForSeq2SeqLM]
        CHECK_LORA{use_lora_tuning?}
        LORA_CONFIG_OBJ[LoraConfig]
        PEFT_WRAP[get_peft_model]
        PRINT_PARAMS[print_trainable_parameters]
    end
    
    subgraph "LoraConfig Parameters"
        TASK_TYPE["task_type: SEQ_2_SEQ_LM"]
        INFERENCE_MODE["inference_mode: False"]
        LORA_R_VAL["r: model_args.lora_r"]
        LORA_ALPHA["lora_alpha: 32"]
        LORA_DROPOUT["lora_dropout: 0.1"]
    end
    
    MODEL_LOADED --> CHECK_LORA
    CHECK_LORA -->|True| LORA_CONFIG_OBJ
    LORA_CONFIG_OBJ --> TASK_TYPE
    LORA_CONFIG_OBJ --> INFERENCE_MODE
    LORA_CONFIG_OBJ --> LORA_R_VAL
    LORA_CONFIG_OBJ --> LORA_ALPHA
    LORA_CONFIG_OBJ --> LORA_DROPOUT
    
    LORA_CONFIG_OBJ --> PEFT_WRAP
    PEFT_WRAP --> PRINT_PARAMS
```

**Sources:** [train_model.py:388-396]()

The LoRA configuration uses:
- **Task Type**: `TaskType.SEQ_2_SEQ_LM` for sequence-to-sequence language modeling
- **Rank (r)**: Configurable via `model_args.lora_r` (default 16)
- **Alpha**: Fixed at 32 (controls scaling of LoRA updates)
- **Dropout**: 0.1 for regularization during training

## Data Processing Pipeline

The training script processes datasets through a standardized tokenization and formatting pipeline:

### Data Preprocessing Flow

```mermaid
graph TD
    subgraph "Dataset Loading"
        RAW_LOAD[load_dataset]
        JSON_FILES["JSON data files"]
        VALIDATION_SPLIT[train_test_split]
    end
    
    subgraph "preprocess_function"
        INPUT_COL[examples[input_column]]
        OUTPUT_COL[examples[output_column]]
        TOKENIZE_INPUT[tokenizer inputs]
        TOKENIZE_TARGET[tokenizer targets]
        LABEL_PROCESS["Replace pad_token_id with -100"]
    end
    
    subgraph "Batch Processing"
        MAP_PREPROCESS[dataset.map preprocess_function]
        BATCH_TRUE["batched=True"]
        REMOVE_COLS[remove_columns]
    end
    
    subgraph "Final Dataset"
        TRAIN_DATASET[train_dataset]
        EVAL_DATASET[eval_dataset]
        PREDICT_DATASET[predict_dataset]
    end
    
    JSON_FILES --> RAW_LOAD
    RAW_LOAD --> VALIDATION_SPLIT
    
    VALIDATION_SPLIT --> INPUT_COL
    INPUT_COL --> OUTPUT_COL
    OUTPUT_COL --> TOKENIZE_INPUT
    TOKENIZE_INPUT --> TOKENIZE_TARGET
    TOKENIZE_TARGET --> LABEL_PROCESS
    
    LABEL_PROCESS --> MAP_PREPROCESS
    MAP_PREPROCESS --> BATCH_TRUE
    BATCH_TRUE --> REMOVE_COLS
    
    REMOVE_COLS --> TRAIN_DATASET
    REMOVE_COLS --> EVAL_DATASET
    REMOVE_COLS --> PREDICT_DATASET
```

**Sources:** [train_model.py:348-357](), [train_model.py:436-451](), [train_model.py:462-474]()

The `preprocess_function` handles:
- **Input tokenization**: Maximum length of `max_seq_length` (default 1024)
- **Target tokenization**: Maximum length of `max_answer_length` (default 30)
- **Label processing**: Replaces padding tokens with -100 to ignore them in loss computation
- **Format conversion**: Transforms raw text into model-ready tensor format

## Training Process

The system uses Hugging Face's `Seq2SeqTrainer` for the complete training loop:

### Training Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Trainer** | `Seq2SeqTrainer` | Handles training loop, evaluation, and checkpointing |
| **Data Collator** | `DataCollatorForSeq2Seq` | Batches and pads sequences for efficient training |
| **Optimizer** | AdamW (default) | Configured through `Seq2SeqTrainingArguments` |
| **Scheduler** | Linear warmup | Configured through training arguments |
| **Checkpointing** | Automatic | Saves model state for resumption |

**Sources:** [train_model.py:569-578](), [train_model.py:521-528](), [train_model.py:581-598]()

The training process supports:
- **Resume from checkpoint**: Automatic detection and resumption
- **Mixed precision**: FP16 training for efficiency
- **Distributed training**: Multi-GPU support
- **Early stopping**: Optional callback for overfitting prevention

## Evaluation and Metrics

The training system implements comprehensive evaluation metrics for monitoring model performance:

### Metrics Computation Pipeline

```mermaid
graph TD
    subgraph "compute_metrics Function"
        EVAL_PREDS[eval_preds]
        EXTRACT_PREDS["preds, labels = eval_preds"]
        DECODE_PREDS[tokenizer.batch_decode]
        DECODE_LABELS[tokenizer.batch_decode]
        POSTPROCESS[postprocess_text]
    end
    
    subgraph "Metric Calculations"
        EXACT_MATCH[get_exact_match]
        BLEU_EVAL[bleu_eval.compute]
        RESULT_DICT["{'exact_match': result, 'bleu': bleu_result}"]
    end
    
    subgraph "get_exact_match Logic"
        COMPARE["prediction.lower() == reference.lower()"]
        COUNT_CORRECT[correct_num / len predictions]
    end
    
    EVAL_PREDS --> EXTRACT_PREDS
    EXTRACT_PREDS --> DECODE_PREDS
    DECODE_PREDS --> DECODE_LABELS
    DECODE_LABELS --> POSTPROCESS
    
    POSTPROCESS --> EXACT_MATCH
    POSTPROCESS --> BLEU_EVAL
    
    EXACT_MATCH --> COMPARE
    COMPARE --> COUNT_CORRECT
    COUNT_CORRECT --> RESULT_DICT
    BLEU_EVAL --> RESULT_DICT
```

**Sources:** [train_model.py:541-558](), [train_model.py:530-539](), [train_model.py:561-564]()

### Supported Metrics

| Metric | Implementation | Purpose |
|--------|---------------|---------|
| **Exact Match** | `get_exact_match()` | Case-insensitive string comparison |
| **BLEU Score** | `evaluate.load("bleu")` | N-gram overlap evaluation |
| **Postprocessing** | `postprocess_text()` | Strips whitespace from predictions and labels |

The evaluation runs during training for validation monitoring and after training for final assessment.

## Model Publishing

Trained LoRA modules are automatically published to the Hugging Face Hub under the `lorahub/*` namespace:

### Publishing Process

```mermaid
graph LR
    subgraph "Model Naming"
        DATASET_NAME[data_args.dataset_name]
        SPLIT_SLASH["split('/')[1]"]
        REMOVE_COLON["split(':')[0]"]
        PREFIX["'lorahub/' +"]
        FINAL_NAME[model_name]
    end
    
    subgraph "Hub Upload"
        KWARGS[kwargs dict]
        FINETUNED_FROM[finetuned_from]
        TASKS[tasks]
        MODEL_NAME_KW[model_name]
        PUSH_TO_HUB[trainer.push_to_hub]
    end
    
    DATASET_NAME --> SPLIT_SLASH
    SPLIT_SLASH --> REMOVE_COLON
    REMOVE_COLON --> PREFIX
    PREFIX --> FINAL_NAME
    
    FINAL_NAME --> KWARGS
    KWARGS --> FINETUNED_FROM
    KWARGS --> TASKS
    KWARGS --> MODEL_NAME_KW
    
    KWARGS --> PUSH_TO_HUB
```

**Sources:** [train_model.py:631-639]()

The publishing process:
1. **Extracts model name** from dataset identifier
2. **Adds lorahub/ prefix** for namespace organization  
3. **Sets metadata** including base model and training task
4. **Uploads automatically** when `--push_to_hub` flag is used

Published models become available in the module pool for dynamic composition by the LoRAHub learning algorithm (see [Core Algorithm](#2)).

---

# Page: Training Orchestration

# Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run.sh](run.sh)

</details>



This document covers the automated batch training system that creates multiple LoRA modules from FLAN datasets. The orchestration system coordinates the training of individual task-specific LoRA modules that populate the module pool used by the core LoRAHub algorithm.

For information about downloading the FLAN datasets that feed this system, see [Data Acquisition](#4.1). For details about the underlying training process for individual modules, see [LoRA Model Training](#4.2). For information about how trained modules are registered for use, see [Configuration and Constants](#6.2).

## Overview

The training orchestration system automates the creation of the extensive LoRA module library that enables LoRAHub's dynamic composition capabilities. Rather than manually training each task-specific module, the `run.sh` script processes all available FLAN task datasets in batch, creating a comprehensive collection of specialized LoRA adapters.

## Batch Processing Architecture

The orchestration system implements a simple but effective batch processing pattern that iterates through task datasets and launches individual training jobs.

### Orchestration Flow

```mermaid
flowchart TD
    START["run.sh execution"]
    ENV["Set environment variables<br/>LORA_RANK=16<br/>OUTPUT_PREFIX=checkpoints_flan_t5_large"]
    SCAN["Scan flan_task/ directory<br/>for dataset files"]
    LOOP["For each task file"]
    PARSE["Extract task prefix<br/>from filename"]
    CHECK["Check if output directory<br/>OUTPUT_PREFIX/prefix exists"]
    SKIP["Skip training<br/>Module already exists"]
    TRAIN["Launch accelerate train_model.py<br/>with task-specific parameters"]
    NEXT["Next task file"]
    END["All tasks processed"]

    START --> ENV
    ENV --> SCAN
    SCAN --> LOOP
    LOOP --> PARSE
    PARSE --> CHECK
    CHECK -->|"Directory exists"| SKIP
    CHECK -->|"Directory missing"| TRAIN
    SKIP --> NEXT
    TRAIN --> NEXT
    NEXT --> LOOP
    LOOP -->|"No more files"| END
```

Sources: [run.sh:1-47]()

## Environment Configuration

The orchestration script uses environment variables to maintain consistency across all training runs:

| Variable | Value | Purpose |
|----------|--------|---------|
| `LORA_RANK` | 16 | Rank parameter for all LoRA modules |
| `OUTPUT_PREFIX` | `checkpoints_flan_t5_large` | Base directory for all trained models |

These variables ensure uniform configuration across the entire module collection while allowing easy modification of global training parameters.

Sources: [run.sh:1-2]()

## Task File Processing

The system processes task datasets from the `flan_task/` directory, with intelligent filename parsing to generate appropriate output directory names.

### Filename Processing Logic

```mermaid
flowchart TD
    FILE["Task file in flan_task/"]
    BASENAME["Extract basename from path"]
    COLON_CHECK{"Contains ':' character?"}
    COLON_PREFIX["prefix = filename before ':'"]
    DOT_PREFIX["prefix = filename before '.'"]
    OUTPUT["Use prefix for output directory<br/>OUTPUT_PREFIX/prefix"]

    FILE --> BASENAME
    BASENAME --> COLON_CHECK
    COLON_CHECK -->|"Yes"| COLON_PREFIX
    COLON_CHECK -->|"No"| DOT_PREFIX
    COLON_PREFIX --> OUTPUT
    DOT_PREFIX --> OUTPUT
```

This logic handles various filename formats in the FLAN dataset collection, extracting meaningful task identifiers that become directory names and model identifiers.

Sources: [run.sh:6-13]()

## Training Launch Configuration

For each task, the system launches `train_model.py` using the `accelerate` framework with a comprehensive set of parameters optimized for LoRA training:

### Core Training Parameters

```mermaid
graph LR
    subgraph "Model Configuration"
        MODEL["google/flan-t5-large<br/>Base model"]
        RANK["LORA_RANK=16<br/>LoRA rank parameter"]
    end

    subgraph "Data Configuration"
        DATASET["dataset_name=$file<br/>Task-specific dataset"]
        INPUT["input_column=inputs"]
        OUTPUT["output_column=targets"]
    end

    subgraph "Training Hyperparameters"
        BATCH["train_batch_size=10<br/>eval_batch_size=48"]
        LR["learning_rate=2e-4"]
        EPOCHS["num_train_epochs=20"]
        STEPS["gradient_accumulation_steps=1"]
    end

    subgraph "Generation & Sequence"
        GEN_MAX["generation_max_length=256"]
        SEQ_MAX["max_seq_length=1024"]
        ANS_MAX["max_answer_length=256"]
    end

    MODEL --> TRAIN_LAUNCH["accelerate launch train_model.py"]
    RANK --> TRAIN_LAUNCH
    DATASET --> TRAIN_LAUNCH
    INPUT --> TRAIN_LAUNCH
    OUTPUT --> TRAIN_LAUNCH
    BATCH --> TRAIN_LAUNCH
    LR --> TRAIN_LAUNCH
    EPOCHS --> TRAIN_LAUNCH
    STEPS --> TRAIN_LAUNCH
    GEN_MAX --> TRAIN_LAUNCH
    SEQ_MAX --> TRAIN_LAUNCH
    ANS_MAX --> TRAIN_LAUNCH
```

Sources: [run.sh:17-44]()

## Output Management

The orchestration system implements intelligent checkpoint management to avoid redundant training and organize the growing collection of LoRA modules.

### Directory Structure

```
checkpoints_flan_t5_large/
├── task1_prefix/          # Individual LoRA module
│   ├── adapter_config.json
│   ├── adapter_model.bin
│   └── training logs...
├── task2_prefix/
└── ...
```

The system checks for existing output directories before launching training jobs, preventing accidental overwriting of completed modules and enabling resumable batch processing.

Sources: [run.sh:15-16]()

## Integration Points

The training orchestration connects several system components:

- **Input**: Uses datasets prepared by `download_flan.py` from the `flan_task/` directory
- **Processing**: Launches individual training jobs via `train_model.py` 
- **Output**: Creates organized checkpoints that feed into the module registry in `constant.py`
- **Infrastructure**: Leverages the `accelerate` framework for distributed training support

This orchestrated approach enables the creation of the comprehensive LoRA module library that powers LoRAHub's dynamic composition capabilities, transforming raw task datasets into a structured collection of reusable adapters.

Sources: [run.sh:1-47]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cog.yaml](cog.yaml)
- [predict.py](predict.py)

</details>



This document covers the production deployment of LoRAHub using Cog containerization. LoRAHub provides a containerized web service that allows users to perform dynamic LoRA module composition through a REST API. The deployment system packages the core learning algorithms into a GPU-enabled container that can be deployed on cloud platforms.

For information about the core algorithms being deployed, see [Core Algorithm](#2). For training the LoRA modules that are used during deployment, see [Training Pipeline](#4).

## Deployment Architecture

LoRAHub deployment uses Cog, a containerization platform designed for machine learning models. The deployment consists of two main components: the Cog configuration that defines the runtime environment, and the prediction interface that handles incoming requests.

```mermaid
graph TB
    subgraph "External Interface"
        USER["User Request"]
        API["REST API Endpoint"]
    end
    
    subgraph "Cog Container"
        PREDICT["predict.py::Predictor"]
        SETUP["Predictor.setup()"]
        PREDICT_METHOD["Predictor.predict()"]
    end
    
    subgraph "Core Components"
        ALGORITHM["lorahub.algorithm"]
        LEARNING["lorahub_learning()"]
        CONSTANTS["lorahub.constant"]
        MODULE_NAMES["LORA_MODULE_NAMES"]
    end
    
    subgraph "External Resources"
        HF_MODULES["Hugging Face Hub<br/>LoRA Modules"]
        GPU["GPU Resources"]
    end
    
    USER --> API
    API --> PREDICT
    PREDICT --> SETUP
    PREDICT --> PREDICT_METHOD
    
    PREDICT_METHOD --> LEARNING
    LEARNING --> ALGORITHM
    PREDICT_METHOD --> MODULE_NAMES
    MODULE_NAMES --> CONSTANTS
    
    LEARNING --> HF_MODULES
    SETUP --> GPU
    PREDICT_METHOD --> GPU
    
    style PREDICT fill:#e1f5fe
    style LEARNING fill:#fff3e0
    style MODULE_NAMES fill:#f3e5f5
```

*Sources: cog.yaml, predict.py*

## Container Configuration

The Cog configuration is defined in [cog.yaml:1-17](). This file specifies the runtime environment, dependencies, and entry point for the containerized service.

### Build Environment

The container is configured with GPU support and Python 3.11:

| Configuration | Value |
|---------------|-------|
| GPU Support | `true` |
| Python Version | `3.11` |
| Entry Point | `predict.py:Predictor` |

### Dependencies

The deployment includes pinned versions of core dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | `2.0.1` | Deep learning framework |
| `transformers` | `4.31.0` | Hugging Face transformers |
| `peft` | `0.4.0` | Parameter-efficient fine-tuning |
| `nevergrad` | `0.11.0` | Gradient-free optimization |
| `datasets` | `2.14.3` | Dataset handling |
| `numpy` | `1.25.2` | Numerical computing |
| `tqdm` | `4.65.0` | Progress bars |

*Sources: cog.yaml:4-15*

## Prediction Interface

The `Predictor` class in [predict.py:19-95]() implements the Cog prediction interface. It handles HTTP requests and orchestrates the LoRAHub learning process.

### Request Parameters

The prediction interface accepts the following parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `example_inputs` | `str` | Input examples, one per line | Sample date inference task |
| `example_outputs` | `str` | Output examples, one per line | Corresponding answers |
| `lora_modules_specified` | `str` | Comma-separated LoRA module names | `None` (random selection) |
| `num_random_lora_modules` | `int` | Number of modules to sample | `20` |
| `max_inference_step` | `int` | Optimization iterations | `40` |
| `seed` | `int` | Random seed for reproducibility | `None` (random) |

*Sources: predict.py:24-52*

### Prediction Flow

The prediction process follows a structured flow from request validation to model composition:

```mermaid
graph TD
    subgraph "Request Processing"
        REQUEST["predict() method"]
        VALIDATE["Input Validation"]
        SEED_GEN["Seed Generation"]
    end
    
    subgraph "Module Selection"
        MODULE_CHECK{"lora_modules_specified?"}
        PARSE_MODULES["Parse specified modules"]
        RANDOM_SAMPLE["random.sample(LORA_MODULE_NAMES)"]
        VALIDATE_MODULES["Validate against LORA_MODULE_NAMES"]
    end
    
    subgraph "Learning Process"
        SPLIT_INPUTS["Split input/output lines"]
        LORAHUB_LEARNING["lorahub_learning()"]
        WEIGHTS_OUTPUT["Print module weights"]
    end
    
    subgraph "Response"
        SAVE_MODEL["torch.save(model)"]
        RETURN_PATH["Return Path(/tmp/out.bin)"]
    end
    
    REQUEST --> VALIDATE
    VALIDATE --> SEED_GEN
    SEED_GEN --> MODULE_CHECK
    
    MODULE_CHECK -->|"Yes"| PARSE_MODULES
    MODULE_CHECK -->|"No"| RANDOM_SAMPLE
    PARSE_MODULES --> VALIDATE_MODULES
    
    VALIDATE_MODULES --> SPLIT_INPUTS
    RANDOM_SAMPLE --> SPLIT_INPUTS
    SPLIT_INPUTS --> LORAHUB_LEARNING
    LORAHUB_LEARNING --> WEIGHTS_OUTPUT
    WEIGHTS_OUTPUT --> SAVE_MODEL
    SAVE_MODEL --> RETURN_PATH
    
    style LORAHUB_LEARNING fill:#fff3e0
    style MODULE_CHECK fill:#e8f5e8
    style RETURN_PATH fill:#e1f5fe
```

*Sources: predict.py:54-95*

### Module Validation

The system validates LoRA module specifications against the registry of available modules. When specific modules are provided via `lora_modules_specified`, each module name is checked against `LORA_MODULE_NAMES` from [lorahub.constant:16](). If no modules are specified, the system randomly samples from the available modules.

*Sources: predict.py:60-67*

### Learning Orchestration

The core learning process is orchestrated through the `lorahub_learning` function call at [predict.py:76-86](). The prediction interface provides the following configuration:

- **Module List**: Either user-specified or randomly sampled modules
- **Examples**: Parsed input/output pairs from the request
- **Optimization**: Maximum iteration steps and loss functions
- **Regularization**: L1 regularization with default coefficients
- **Model Path**: Automatic selection based on LoRA module configurations

The learning process returns optimized module weights, the composed model, and the tokenizer. The weights are logged for user inspection, and the final model is serialized using `torch.save()` and returned as a file path.

*Sources: predict.py:76-95, lorahub/algorithm.py (via import)*

## Deployment Considerations

### Resource Requirements

The deployment requires GPU resources due to the nature of transformer model inference and the optimization process. The container automatically handles model loading and GPU memory management.

### Model Persistence

The prediction interface saves the composed model to `/tmp/out.bin` and returns the path. This allows clients to download the optimized model for subsequent use or analysis.

### Error Handling

The system includes validation for:
- Module name verification against the registry
- Input/output length matching
- Parameter bounds for iteration steps and module counts

*Sources: predict.py:62-73*

---

# Page: Cog Configuration

# Cog Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cog.yaml](cog.yaml)

</details>



This document explains the Cog build configuration for deploying LoRAHub as a containerized web service. The configuration defines the runtime environment, dependencies, and entry point for the LoRAHub prediction system.

For details about the actual prediction interface implementation, see [Prediction Interface](#5.2). For the broader deployment context, see [Deployment](#5).

## Purpose and Scope

Cog is a containerization tool that packages machine learning models for easy deployment. The `cog.yaml` file specifies the build environment and dependencies required to run LoRAHub's inference system in a production container. This configuration ensures reproducible deployments across different environments.

## Cog Build System Overview

```mermaid
graph TB
    subgraph "Deployment Environment"
        YAML[cog.yaml]
        PREDICT["predict.py:Predictor"]
    end
    
    subgraph "Build Configuration"
        GPU["gpu: true"]
        PYTHON["python_version: 3.11"]
        DEPS["python_packages"]
    end
    
    subgraph "Runtime Dependencies"
        TORCH["torch==2.0.1"]
        TRANSFORMERS["transformers==4.31.0"]
        PEFT["peft==0.4.0"]
        NEVERGRAD["nevergrad==0.11.0"]
        DATASETS["datasets==2.14.3"]
        UTILS["numpy, tqdm"]
    end
    
    subgraph "Container Output"
        CONTAINER["Docker Container"]
        API["HTTP API Endpoint"]
    end
    
    YAML --> GPU
    YAML --> PYTHON
    YAML --> DEPS
    YAML --> PREDICT
    
    DEPS --> TORCH
    DEPS --> TRANSFORMERS
    DEPS --> PEFT
    DEPS --> NEVERGRAD
    DEPS --> DATASETS
    DEPS --> UTILS
    
    GPU --> CONTAINER
    PYTHON --> CONTAINER
    DEPS --> CONTAINER
    PREDICT --> API
    API --> CONTAINER
```

**Sources:** [cog.yaml:1-17]()

## Build Configuration Details

### Hardware Requirements

The configuration specifies GPU support as required:

```yaml
gpu: true
```

This ensures the container has access to CUDA-enabled GPU resources, which are essential for efficient transformer model inference and LoRA module composition.

### Python Environment

The build uses Python 3.11 as the base environment:

```yaml
python_version: "3.11"
```

This version provides compatibility with all required dependencies while maintaining performance optimizations for modern Python features.

**Sources:** [cog.yaml:4-6]()

## Dependency Specification

The configuration defines exact versions for all Python packages to ensure reproducible builds:

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | 1.25.2 | Numerical computing foundation |
| `torch` | 2.0.1 | PyTorch deep learning framework |
| `peft` | 0.4.0 | Parameter-Efficient Fine-Tuning library |
| `transformers` | 4.31.0 | Hugging Face transformers library |
| `nevergrad` | 0.11.0 | Gradient-free optimization for LoRA weight adaptation |
| `datasets` | 2.14.3 | Hugging Face datasets library |
| `tqdm` | 4.65.0 | Progress bar utility |

### Core ML Stack Dependencies

```mermaid
graph TD
    subgraph "Deep Learning Core"
        TORCH["torch==2.0.1<br/>PyTorch Framework"]
        NUMPY["numpy==1.25.2<br/>Numerical Computing"]
    end
    
    subgraph "Transformer Ecosystem"
        TRANSFORMERS["transformers==4.31.0<br/>Model Loading & Inference"]
        PEFT["peft==0.4.0<br/>LoRA Module Management"]
        DATASETS["datasets==2.14.3<br/>Data Handling"]
    end
    
    subgraph "LoRAHub Specific"
        NEVERGRAD["nevergrad==0.11.0<br/>Gradient-Free Optimization"]
        TQDM["tqdm==4.65.0<br/>Progress Monitoring"]
    end
    
    subgraph "LoRAHub Algorithm"
        LEARNING["lorahub_learning()"]
        INFERENCE["lorahub_inference()"]
    end
    
    TORCH --> TRANSFORMERS
    NUMPY --> TORCH
    TRANSFORMERS --> PEFT
    TRANSFORMERS --> DATASETS
    
    PEFT --> LEARNING
    NEVERGRAD --> LEARNING
    TRANSFORMERS --> LEARNING
    
    LEARNING --> INFERENCE
    PEFT --> INFERENCE
    TRANSFORMERS --> INFERENCE
```

**Sources:** [cog.yaml:7-15]()

## Prediction Interface Configuration

The configuration specifies the entry point for the prediction service:

```yaml
predict: "predict.py:Predictor"
```

This directive tells Cog to use the `Predictor` class from `predict.py` as the main interface for handling inference requests. The prediction interface implements methods for:

- Model initialization and LoRA module loading
- Request handling and input validation  
- LoRAHub learning and inference execution
- Response formatting and output generation

**Sources:** [cog.yaml:16]()

## Version Compatibility Matrix

The dependency versions are carefully selected for compatibility:

```mermaid
graph LR
    subgraph "PyTorch Ecosystem"
        TORCH_201["torch 2.0.1"]
        CUDA["CUDA 11.8+"]
    end
    
    subgraph "HuggingFace Stack"
        TRANSFORMERS_431["transformers 4.31.0"]
        PEFT_040["peft 0.4.0"]
        DATASETS_214["datasets 2.14.3"]
    end
    
    subgraph "Optimization"
        NEVERGRAD_011["nevergrad 0.11.0"]
        NUMPY_125["numpy 1.25.2"]
    end
    
    subgraph "Python Runtime"
        PYTHON_311["Python 3.11"]
    end
    
    PYTHON_311 --> TORCH_201
    PYTHON_311 --> TRANSFORMERS_431
    PYTHON_311 --> NEVERGRAD_011
    
    TORCH_201 --> CUDA
    TORCH_201 --> TRANSFORMERS_431
    TRANSFORMERS_431 --> PEFT_040
    TRANSFORMERS_431 --> DATASETS_214
    NUMPY_125 --> TORCH_201
    NUMPY_125 --> NEVERGRAD_011
```

This matrix ensures that:
- PyTorch 2.0.1 provides optimal performance with CUDA support
- Transformers 4.31.0 supports the required model architectures
- PEFT 0.4.0 is compatible with the LoRA implementation used
- Nevergrad 0.11.0 provides stable gradient-free optimization

**Sources:** [cog.yaml:6-15]()

## Container Build Process

When Cog processes this configuration, it:

1. Creates a base container with Python 3.11 and GPU support
2. Installs the specified Python packages in exact versions
3. Copies the prediction code and makes `predict.py:Predictor` available
4. Configures the HTTP API endpoint for receiving requests
5. Sets up the runtime environment for LoRAHub inference

The resulting container can be deployed on any Cog-compatible platform and provides a consistent API for LoRAHub's dynamic LoRA composition capabilities.

**Sources:** [cog.yaml:1-17]()

---

# Page: Prediction Interface

# Prediction Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [predict.py](predict.py)

</details>



This document covers the web service API for LoRAHub provided through the Cog containerization framework. The prediction interface allows users to submit few-shot examples and receive an optimally composed LoRA model tailored to their specific task. For information about the underlying learning algorithms, see [Core Algorithm](#2). For details about the Cog deployment configuration, see [Cog Configuration](#5.1).

## Interface Overview

The LoRAHub prediction interface is implemented as a Cog predictor that exposes the core LoRAHub learning algorithm as a web service. Users can submit input/output example pairs along with configuration parameters to receive a trained model optimized for their specific task.

**Core Predictor Architecture**
```mermaid
graph TB
    subgraph "Cog Framework"
        BP["BasePredictor"]
        P["Predictor"]
        BP --> P
    end
    
    subgraph "Input Processing"
        EI["example_inputs<br/>(multiline string)"]
        EO["example_outputs<br/>(multiline string)"]
        LM["lora_modules_specified<br/>(comma-separated)"]
        NM["num_random_lora_modules<br/>(integer)"]
        MS["max_inference_step<br/>(integer)"]
        S["seed<br/>(integer)"]
    end
    
    subgraph "Core Algorithm Integration"
        LA["lorahub_learning()"]
        CONST["LORA_MODULE_NAMES"]
    end
    
    subgraph "Output Generation"
        MW["module_weights"]
        M["model"]
        T["tokenizer"]
        OUT["torch model file<br/>(/tmp/out.bin)"]
    end
    
    P --> EI
    P --> EO
    P --> LM
    P --> NM
    P --> MS
    P --> S
    
    EI --> LA
    EO --> LA
    LM --> LA
    CONST --> LA
    NM --> LA
    MS --> LA
    S --> LA
    
    LA --> MW
    LA --> M
    LA --> T
    
    M --> OUT
```

Sources: [predict.py:1-96]()

## Input Parameters

The prediction interface accepts the following parameters through the Cog Input specification:

| Parameter | Type | Description | Default | Constraints |
|-----------|------|-------------|---------|-------------|
| `example_inputs` | string | Input examples, one per line | Date inference example | Required |
| `example_outputs` | string | Output examples, one per line | Multiple choice answers | Must match input count |
| `lora_modules_specified` | string | Comma-separated LoRA module names | None | Must be valid module names |
| `num_random_lora_modules` | int | Number of random modules to use | 20 | 2-196 range |
| `max_inference_step` | int | Maximum optimization iterations | 40 | 10-100 range |
| `seed` | int | Random seed for reproducibility | None | Auto-generated if None |

**Parameter Validation Flow**
```mermaid
graph TD
    subgraph "Input Validation"
        IV["Input Validation"]
        SC["Seed Check<br/>Generate if None"]
        LMV["LoRA Module<br/>Validation"]
        EV["Example Count<br/>Validation"]
    end
    
    subgraph "Module Selection Logic"
        MSL{"lora_modules_specified<br/>provided?"}
        SMS["Split by comma<br/>Validate against<br/>LORA_MODULE_NAMES"]
        RMS["Random sample<br/>from LORA_MODULE_NAMES"]
    end
    
    subgraph "Processing"
        SL["Split examples<br/>into lists"]
        AC["Assert count<br/>match"]
        CALL["Call lorahub_learning()"]
    end
    
    IV --> SC
    SC --> LMV
    LMV --> EV
    EV --> MSL
    
    MSL -->|Yes| SMS
    MSL -->|No| RMS
    
    SMS --> SL
    RMS --> SL
    SL --> AC
    AC --> CALL
```

Sources: [predict.py:24-74]()

## Processing Workflow

The prediction interface follows a structured workflow that transforms user inputs into a composed LoRA model:

1. **Input Processing**: Raw string inputs are parsed and validated
2. **Module Selection**: Either use specified modules or randomly sample from available modules
3. **Algorithm Execution**: Core `lorahub_learning` function is called with processed parameters
4. **Output Generation**: Resulting model is saved and returned as a file path

**Detailed Processing Pipeline**
```mermaid
graph TB
    subgraph "predict() Method Flow"
        START["predict() called"]
        SEED["Generate seed<br/>if not provided"]
        
        subgraph "Module Resolution"
            MSC{"Modules<br/>specified?"}
            PARSE["Parse comma-separated<br/>module names"]
            VALIDATE["Validate against<br/>LORA_MODULE_NAMES"]
            SAMPLE["random.sample()<br/>from available modules"]
        end
        
        subgraph "Example Processing"
            SPLIT["splitlines() on<br/>inputs and outputs"]
            ASSERT["Assert equal<br/>lengths"]
        end
        
        subgraph "Core Learning"
            LEARN["lorahub_learning(<br/>lora_module_list,<br/>example_inputs,<br/>example_outputs,<br/>max_inference_step,<br/>seed)"]
            WEIGHTS["Extract module_weights"]
            MODEL["Extract model"]
            TOKENIZER["Extract tokenizer"]
        end
        
        subgraph "Output"
            PRINT["Print recommended<br/>weights"]
            SAVE["torch.save(<br/>model, '/tmp/out.bin')"]
            RETURN["return Path(out)"]
        end
    end
    
    START --> SEED
    SEED --> MSC
    MSC -->|Yes| PARSE
    MSC -->|No| SAMPLE
    PARSE --> VALIDATE
    VALIDATE --> SPLIT
    SAMPLE --> SPLIT
    SPLIT --> ASSERT
    ASSERT --> LEARN
    LEARN --> WEIGHTS
    LEARN --> MODEL
    LEARN --> TOKENIZER
    WEIGHTS --> PRINT
    MODEL --> SAVE
    SAVE --> RETURN
```

Sources: [predict.py:56-95]()

## Algorithm Integration

The prediction interface serves as a wrapper around the core LoRAHub learning algorithm, providing web service accessibility while maintaining all the sophisticated optimization capabilities.

**Core Algorithm Parameters Mapping**
```mermaid
graph LR
    subgraph "Prediction Interface"
        PI_LM["lora_module_list"]
        PI_EI["example_inputs"]
        PI_EO["example_outputs"] 
        PI_MS["max_inference_step"]
        PI_S["seed"]
    end
    
    subgraph "lorahub_learning() Call"
        LA_LM["lora_module_list"]
        LA_EI["example_inputs"]
        LA_EO["example_outputs"]
        LA_MS["max_inference_step"] 
        LA_MN["model_name_or_path=None"]
        LA_BS["batch_size=None"]
        LA_GL["get_loss=default_get_loss"]
        LA_GR["get_regular=default_l1_regularization"]
        LA_S["seed"]
    end
    
    subgraph "Default Functions"
        DGL["default_get_loss"]
        DLR["default_l1_regularization"]
    end
    
    PI_LM --> LA_LM
    PI_EI --> LA_EI
    PI_EO --> LA_EO
    PI_MS --> LA_MS
    PI_S --> LA_S
    
    DGL --> LA_GL
    DLR --> LA_GR
```

Sources: [predict.py:11-15](), [predict.py:76-86]()

## Output Format

The prediction interface returns a `Path` object pointing to a serialized PyTorch model file. Additionally, it prints the optimized module weights to the console for debugging and analysis purposes.

**Output Generation Process**
```mermaid
graph TD
    subgraph "lorahub_learning Returns"
        MW["module_weights<br/>(list of floats)"]
        M["model<br/>(PyTorch model)"]
        T["tokenizer<br/>(transformers tokenizer)"]
    end
    
    subgraph "Console Output"
        PRINT["Print recommended<br/>weight set"]
        LOOP["For each weight, module<br/>print f'{weight:.4f}: {module}'"]
    end
    
    subgraph "File Output"
        SAVE["torch.save(model,<br/>'/tmp/out.bin')"]
        PATH["return Path('/tmp/out.bin')"]
    end
    
    MW --> PRINT
    MW --> LOOP
    M --> SAVE
    SAVE --> PATH
```

The output file contains the complete composed model that can be loaded and used for inference on similar tasks. The printed weights provide insight into which LoRA modules contributed most significantly to the final composition.

Sources: [predict.py:88-95]()

## Usage Considerations

### Memory Management
The `setup()` method is currently empty but provides a hook for loading models into memory for efficient repeated predictions. Currently, models are loaded fresh for each prediction call.

### File System Usage
Output files are written to `/tmp/out.bin` and returned as temporary files. Users should download or process the returned model immediately as temporary files may be cleaned up by the system.

### Parameter Selection Guidelines
- **Module Count**: Use 20 modules for balanced performance vs. speed
- **Optimization Steps**: Set `max_inference_step` to roughly 2x the number of modules
- **Module Selection**: Specify modules when you know relevant domains, otherwise use random sampling

### Error Handling
The interface includes validation for:
- Module name verification against `LORA_MODULE_NAMES`
- Input/output count matching
- Parameter range constraints

Sources: [predict.py:20-22](), [predict.py:60-73]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/__init__.py](lorahub/__init__.py)
- [lorahub/constant.py](lorahub/constant.py)
- [setup.py](setup.py)

</details>



This document covers the development environment configuration, package structure, and installation requirements for LoRAHub. It provides guidance on setting up a local development environment and understanding the codebase organization.

For detailed information about specific configuration options and LoRA module constants, see [Configuration and Constants](#6.2). For repository-specific setup including licensing and development practices, see [Repository Setup](#6.3). For understanding the overall package structure and module organization, see [Package Structure](#6.1).

## Package Overview

LoRAHub is distributed as a Python package that provides dynamic LoRA module composition capabilities. The package follows standard Python packaging conventions with a clear separation between core functionality and external dependencies.

### Package Structure Diagram

```mermaid
graph TD
    subgraph "lorahub Package"
        INIT["lorahub/__init__.py<br/>\"Package Initialization\""]
        CONST["lorahub/constant.py<br/>\"LORA_MODULE_NAMES\""]
        ALG["lorahub/algorithm.py<br/>\"Core Learning Functions\""]
    end
    
    subgraph "Root Directory"
        SETUP["setup.py<br/>\"Package Configuration\""]
        README["README.md<br/>\"Documentation\""]
    end
    
    subgraph "Scripts & Examples"
        EXAMPLE["example.py<br/>\"Usage Demonstration\""]
        TRAIN["train_model.py<br/>\"LoRA Training\""]
        PREDICT["predict.py<br/>\"Cog Interface\""]
        REPRO["reproduce_bbh.py<br/>\"Benchmark Evaluation\""]
    end
    
    SETUP --> INIT
    CONST --> ALG
    ALG --> EXAMPLE
    ALG --> TRAIN
    ALG --> PREDICT
    ALG --> REPRO
```

Sources: [lorahub/__init__.py:1](), [lorahub/constant.py:1-198](), [setup.py:1-34]()

## Dependencies and Requirements

The LoRAHub package requires several key dependencies for machine learning, optimization, and data processing functionality. These are specified in the package configuration and must be available in the development environment.

### Core Dependencies

| Package | Purpose | Usage in LoRAHub |
|---------|---------|------------------|
| `transformers` | Hugging Face model library | Base model loading, tokenization |
| `peft` | Parameter-Efficient Fine-Tuning | LoRA module management |
| `nevergrad` | Gradient-free optimization | Weight optimization in learning phase |
| `torch` | PyTorch deep learning framework | Model computation, tensor operations |
| `tqdm` | Progress bars | Training and processing progress |
| `pandas` | Data manipulation | Dataset processing |
| `numpy` | Numerical computing | Array operations |
| `datasets` | Hugging Face datasets library | Data loading and preprocessing |

### Dependency Installation Diagram

```mermaid
graph LR
    subgraph "setup.py Configuration"
        SETUP_PY["setup.py<br/>install_requires"]
    end
    
    subgraph "Core ML Dependencies"
        TRANSFORMERS["transformers<br/>\"Model Loading\""]
        PEFT["peft<br/>\"LoRA Management\""]
        TORCH["torch<br/>\"Deep Learning\""]
    end
    
    subgraph "Optimization & Utils"
        NEVERGRAD["nevergrad<br/>\"Gradient-Free Optimization\""]
        TQDM["tqdm<br/>\"Progress Tracking\""]
        PANDAS["pandas<br/>\"Data Processing\""]
        NUMPY["numpy<br/>\"Numerical Operations\""]
        DATASETS["datasets<br/>\"Data Loading\""]
    end
    
    SETUP_PY --> TRANSFORMERS
    SETUP_PY --> PEFT
    SETUP_PY --> TORCH
    SETUP_PY --> NEVERGRAD
    SETUP_PY --> TQDM
    SETUP_PY --> PANDAS
    SETUP_PY --> NUMPY
    SETUP_PY --> DATASETS
```

Sources: [setup.py:24-33]()

## Installation Process

### Package Metadata

The package is configured with the following metadata in `setup.py`:

- **Name**: `lorahub`
- **Version**: `0.1`
- **Author**: `lorahub team`
- **License**: `MIT License`
- **Python Version**: `Python 3`
- **Repository**: `https://github.com/sail-sg/lorahub`

### Installation Commands

```bash
# Development installation from source
pip install -e .

# Standard installation
pip install .

# Installation with all dependencies
pip install -r requirements.txt  # if available
```

### Package Discovery

The package uses `setuptools.find_packages()` for automatic package discovery, which will include the `lorahub` package and any subpackages that contain `__init__.py` files.

Sources: [setup.py:9-23]()

## Development Environment Setup

### Python Environment Requirements

- **Python Version**: Python 3.6 or higher (specified as `"Programming Language :: Python :: 3"`)
- **Operating System**: OS Independent
- **License Compatibility**: MIT License compliant

### Environment Configuration

1. **Virtual Environment Creation**:
   ```bash
   python -m venv lorahub-env
   source lorahub-env/bin/activate  # On Windows: lorahub-env\Scripts\activate
   ```

2. **Package Installation**:
   ```bash
   pip install -e .  # Editable installation for development
   ```

3. **Verification**:
   ```bash
   python -c "import lorahub; print('LoRAHub package imported successfully')"
   ```

### Development Workflow

```mermaid
graph TD
    subgraph "Development Setup"
        CLONE["git clone repository<br/>\"Local Copy\""]
        VENV["python -m venv<br/>\"Virtual Environment\""]
        INSTALL["pip install -e .<br/>\"Editable Installation\""]
    end
    
    subgraph "Core Development"
        CONST_EDIT["Edit lorahub/constant.py<br/>\"Module Configuration\""]
        ALG_EDIT["Edit lorahub/algorithm.py<br/>\"Core Functionality\""]
        TEST_RUN["python example.py<br/>\"Test Functionality\""]
    end
    
    subgraph "Validation"
        REPRODUCE["python reproduce_bbh.py<br/>\"Benchmark Testing\""]
        TRAIN_TEST["python train_model.py<br/>\"Training Verification\""]
    end
    
    CLONE --> VENV
    VENV --> INSTALL
    INSTALL --> CONST_EDIT
    INSTALL --> ALG_EDIT
    CONST_EDIT --> TEST_RUN
    ALG_EDIT --> TEST_RUN
    TEST_RUN --> REPRODUCE
    TEST_RUN --> TRAIN_TEST
```

Sources: [setup.py:1-34](), [lorahub/__init__.py:1]()

## Module Configuration

The `lorahub/constant.py` file contains the central configuration for available LoRA modules. This file defines `LORA_MODULE_NAMES` as a list of 197 different LoRA module identifiers, each following the naming pattern `lorahub/flan_t5_large-{task_name}`.

### Module Naming Convention

- **Prefix**: `lorahub/flan_t5_large-`
- **Task Identifier**: Descriptive name of the training task
- **Examples**: 
  - `lorahub/flan_t5_large-qasc_qa_with_separated_facts_3`
  - `lorahub/flan_t5_large-ag_news_subset`
  - `lorahub/flan_t5_large-web_questions_whats_the_answer`

This configuration is essential for the dynamic module composition process and must be maintained when adding new LoRA modules to the system.

Sources: [lorahub/constant.py:1-198]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/__init__.py](lorahub/__init__.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the LoRAHub Python package structure, installation requirements, and organization of core components. It covers the package layout, dependency management, and how different modules are organized within the codebase.

For information about specific configuration constants and LoRA module management, see [Configuration and Constants](#6.2). For repository setup and development practices, see [Repository Setup](#6.3).

## Python Package Organization

LoRAHub is structured as a standard Python package with a clean separation between the core library, training infrastructure, evaluation tools, and deployment components.

### Package Layout

```mermaid
graph TD
    subgraph "Root Directory"
        setup["setup.py<br/>Package Configuration"]
        readme["README.md<br/>Documentation"]
        cog["cog.yaml<br/>Deployment Config"]
    end
    
    subgraph "lorahub/ Package"
        init["__init__.py<br/>Package Marker"]
        algorithm["algorithm.py<br/>Core Functions"]
        constant["constant.py<br/>Module Registry"]
    end
    
    subgraph "Training Scripts"
        train["train_model.py<br/>LoRA Training"]
        download["download_flan.py<br/>Data Acquisition"]
        orchestrate["run.sh<br/>Batch Training"]
    end
    
    subgraph "Usage & Evaluation"
        example["example.py<br/>Demo Usage"]
        reproduce["reproduce_bbh.py<br/>BBH Evaluation"]
        predict["predict.py<br/>Cog Interface"]
    end
    
    setup --> init
    setup --> algorithm
    setup --> constant
    
    algorithm --> example
    algorithm --> reproduce
    algorithm --> predict
    
    constant --> train
    download --> train
    orchestrate --> train
```

**Sources:** [setup.py:1-34](), [lorahub/__init__.py:1]()

### Core Package Structure

The main `lorahub` package contains the essential components for LoRA module composition and inference:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Package Root | `lorahub/__init__.py` | Python package initialization (empty) |
| Core Algorithm | `lorahub/algorithm.py` | `lorahub_learning()` and `lorahub_inference()` functions |
| Module Registry | `lorahub/constant.py` | `LORA_MODULE_NAMES` configuration |

**Sources:** [lorahub/__init__.py:1]()

## Package Configuration and Dependencies

The package is configured through `setup.py` using standard Python packaging tools. The configuration defines metadata, dependencies, and installation requirements.

### Setup Configuration

```mermaid
graph LR
    subgraph "setup.py Configuration"
        meta["Package Metadata<br/>name: 'lorahub'<br/>version: '0.1'<br/>author: 'lorahub team'"]
        deps["Dependencies<br/>install_requires"]
        desc["Description<br/>README.md content"]
    end
    
    subgraph "Core Dependencies"
        transformers["transformers<br/>Model Loading"]
        peft["peft<br/>LoRA Management"] 
        nevergrad["nevergrad<br/>Optimization"]
        torch["torch<br/>Deep Learning"]
    end
    
    subgraph "Support Libraries"
        tqdm["tqdm<br/>Progress Bars"]
        pandas["pandas<br/>Data Handling"]
        numpy["numpy<br/>Numerical Operations"]
        datasets["datasets<br/>HF Datasets"]
    end
    
    deps --> transformers
    deps --> peft
    deps --> nevergrad
    deps --> torch
    deps --> tqdm
    deps --> pandas
    deps --> numpy
    deps --> datasets
```

**Sources:** [setup.py:9-33]()

### Installation Requirements

The package defines eight core dependencies in `install_requires`:

| Dependency | Purpose | Usage Context |
|------------|---------|---------------|
| `transformers` | Hugging Face model loading and tokenization | Core algorithm, training scripts |
| `peft` | Parameter-Efficient Fine-Tuning with LoRA support | Core algorithm, module management |
| `nevergrad` | Gradient-free optimization algorithms | `lorahub_learning()` weight optimization |
| `torch` | PyTorch deep learning framework | Model operations, training |
| `tqdm` | Progress bar utilities | Training and evaluation scripts |
| `pandas` | Data manipulation and analysis | Dataset processing |
| `numpy` | Numerical computing | Mathematical operations |
| `datasets` | Hugging Face datasets library | FLAN dataset downloading |

**Sources:** [setup.py:24-33]()

## Component Distribution

The codebase is organized into three main categories of components, each serving different purposes in the LoRAHub ecosystem:

### Library vs Script Organization

```mermaid
graph TB
    subgraph "Core Library (lorahub/)"
        lib_algorithm["algorithm.py<br/>lorahub_learning()<br/>lorahub_inference()"]
        lib_constant["constant.py<br/>LORA_MODULE_NAMES"]
        lib_init["__init__.py<br/>Package Marker"]
    end
    
    subgraph "Executable Scripts (Root)"
        script_example["example.py<br/>Demo Usage"]
        script_train["train_model.py<br/>Individual LoRA Training"]
        script_download["download_flan.py<br/>Dataset Acquisition"]
        script_reproduce["reproduce_bbh.py<br/>Benchmark Evaluation"]
        script_predict["predict.py<br/>Cog API Interface"]
        script_orchestrate["run.sh<br/>Batch Training"]
    end
    
    subgraph "Configuration Files"
        config_setup["setup.py<br/>Package Setup"]
        config_cog["cog.yaml<br/>Container Deployment"]
    end
    
    lib_algorithm --> script_example
    lib_algorithm --> script_reproduce  
    lib_algorithm --> script_predict
    lib_constant --> script_train
    
    config_setup --> lib_algorithm
    config_setup --> lib_constant
    config_cog --> script_predict
```

**Sources:** [setup.py:18](), [lorahub/__init__.py:1]()

### Package Installation Model

The `setup.py` configuration uses `setuptools.find_packages()` to automatically discover the `lorahub` package, making it installable via standard Python package management tools:

```python
packages=setuptools.find_packages()
```

This approach ensures that only the `lorahub/` directory is installed as a Python package, while the root-level scripts remain as standalone executables for development and evaluation workflows.

**Sources:** [setup.py:18]()

The package structure reflects a clear separation between the reusable library components (in `lorahub/`) and the application-specific scripts (in root directory), following Python packaging best practices for research codebases.

---

# Page: Configuration and Constants

# Configuration and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lorahub/constant.py](lorahub/constant.py)

</details>



This document covers the configuration system and constants used throughout LoRAHub, with particular focus on the available LoRA modules and their organization. For information about package structure and dependencies, see [Package Structure](#6.1). For repository setup and development practices, see [Repository Setup](#6.3).

## Module Registry System

LoRAHub uses a centralized constant registry to manage the complete catalog of available LoRA modules. This registry serves as the authoritative source for all pre-trained LoRA adapters that can be dynamically composed during the learning process.

### LORA_MODULE_NAMES Constant

The core configuration is defined in the `LORA_MODULE_NAMES` constant, which contains 197 pre-trained LoRA module identifiers. Each module represents a task-specific adaptation of the FLAN-T5-Large base model.

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONST["LORA_MODULE_NAMES<br/>constant.py"]
    end
    
    subgraph "Core System"
        ALG["lorahub_learning()<br/>algorithm.py"]
        INF["lorahub_inference()<br/>algorithm.py"]
        LOAD["load_base_model_and_lora_modules()<br/>algorithm.py"]
    end
    
    subgraph "External Storage"
        HF["Hugging Face Hub<br/>lorahub/* namespace"]
    end
    
    subgraph "Applications"
        EXAMPLE["example.py"]
        REPRODUCE["reproduce_bbh.py"]
        PREDICT["predict.py"]
    end
    
    CONST --> ALG
    CONST --> LOAD
    ALG --> INF
    LOAD --> HF
    
    ALG --> EXAMPLE
    ALG --> REPRODUCE
    ALG --> PREDICT
```

**Module Registry Architecture**

Sources: [lorahub/constant.py:1-198]()

### Module Naming Convention

All LoRA modules follow a consistent naming pattern: `lorahub/flan_t5_large-{dataset}_{task_variant}`. This structure enables systematic organization and discovery of task-specific adaptations.

| Component | Description | Example |
|-----------|-------------|---------|
| `lorahub/` | Hugging Face namespace | Fixed prefix |
| `flan_t5_large` | Base model identifier | FLAN-T5-Large |
| `dataset` | Source dataset name | `qasc`, `wiki_hop`, `race_high` |
| `task_variant` | Specific task formulation | `qa_with_separated_facts_1` |

Sources: [lorahub/constant.py:1-198]()

## Module Categories

The 197 LoRA modules span diverse NLP tasks and can be categorized by their primary capabilities:

```mermaid
graph TD
    subgraph "Question Answering"
        QA_READING["Reading Comprehension<br/>qasc, quoref, race_*"]
        QA_FACTUAL["Factual QA<br/>web_questions, wiki_qa"]
        QA_MULTI["Multi-hop QA<br/>wiki_hop_*, hotpotqa"]
    end
    
    subgraph "Text Classification"
        CLS_SENT["Sentiment Analysis<br/>amazon_polarity, imdb_reviews"]
        CLS_TOPIC["Topic Classification<br/>ag_news, dbpedia_14"]
        CLS_NLI["Natural Language Inference<br/>snli, anli_*, glue_mnli"]
    end
    
    subgraph "Language Tasks"
        LANG_TRANS["Translation<br/>wmt14_*, wmt16_*, para_crawl"]
        LANG_GEN["Text Generation<br/>gem_*, newsroom"]
        LANG_PROC["Language Processing<br/>word_segment, fix_punct"]
    end
    
    subgraph "Reasoning"
        REASON_SCI["Scientific Reasoning<br/>sciq, quartz, wiqa"]
        REASON_COMMON["Commonsense Reasoning<br/>social_i_qa, quarel"]
        REASON_MATH["Mathematical Reasoning<br/>math_dataset_algebra"]
    end
    
    subgraph "LORA_MODULE_NAMES[197]"
        CONST_REF["constant.py:1-198"]
    end
    
    CONST_REF --> QA_READING
    CONST_REF --> QA_FACTUAL
    CONST_REF --> QA_MULTI
    CONST_REF --> CLS_SENT
    CONST_REF --> CLS_TOPIC
    CONST_REF --> CLS_NLI
    CONST_REF --> LANG_TRANS
    CONST_REF --> LANG_GEN
    CONST_REF --> LANG_PROC
    CONST_REF --> REASON_SCI
    CONST_REF --> REASON_COMMON
    CONST_REF --> REASON_MATH
```

**LoRA Module Task Distribution**

Sources: [lorahub/constant.py:1-198]()

### Dataset-Specific Module Variants

Many datasets have multiple task formulations, creating specialized LoRA modules for different prompt styles and answer formats:

| Dataset | Module Count | Variant Examples |
|---------|--------------|------------------|
| `qasc` | 6 | `qa_with_separated_facts_1`, `is_correct_1`, `qa_with_combined_facts_1` |
| `adversarial_qa` | 8 | `dbert_question_context_answer`, `dbidaf_based_on`, `droberta_tell_what_it_is` |
| `wiki_hop` | 7 | `choose_best_object_affirmative_1`, `generate_subject`, `explain_relation` |
| `race_high` | 5 | `Taking_a_test`, `Select_the_best_answer`, `Is_this_the_right_answer` |
| `ropes` | 9 | `given_background_situation`, `plain_no_background`, `prompt_bottom_hint_beginning` |

Sources: [lorahub/constant.py:2-198]()

## System Integration

The `LORA_MODULE_NAMES` constant integrates with the core LoRAHub algorithms through several key mechanisms:

```mermaid
flowchart LR
    subgraph "Module Selection"
        SAMPLE["Random Sampling<br/>20 modules selected"]
        CONST["LORA_MODULE_NAMES<br/>197 available modules"]
    end
    
    subgraph "Loading Pipeline"
        CACHE["Module Cache<br/>load_base_model_and_lora_modules()"]
        HF_LOAD["Hugging Face<br/>Model Loading"]
    end
    
    subgraph "Composition System"
        WEIGHTS["Weight Optimization<br/>lorahub_learning()"]
        COMBINE["Linear Combination<br/>Σ(wi × LoRAi)"]
    end
    
    subgraph "Inference Engine"
        UNIFIED["Unified LoRA Module"]
        PREDICT["Task Prediction<br/>lorahub_inference()"]
    end
    
    CONST --> SAMPLE
    SAMPLE --> CACHE
    CACHE --> HF_LOAD
    HF_LOAD --> WEIGHTS
    WEIGHTS --> COMBINE
    COMBINE --> UNIFIED
    UNIFIED --> PREDICT
```

**Module Integration Pipeline**

Sources: [lorahub/constant.py:1-198](), [lorahub/algorithm.py]()

### Usage Patterns

The constant is accessed throughout the codebase in three primary contexts:

1. **Module Sampling**: Random selection of 20 modules from the complete registry
2. **Module Loading**: Batch loading of selected modules from Hugging Face Hub
3. **System Initialization**: Validation and configuration of available adapters

Sources: [lorahub/constant.py:1-198]()

## Configuration Management

### Static Configuration

LoRAHub uses a static configuration approach where all available modules are explicitly listed. This design provides several advantages:

- **Reproducibility**: Exact module versions are pinned
- **Reliability**: No dynamic discovery that might fail
- **Performance**: No runtime enumeration overhead
- **Validation**: Pre-verified module availability

### Module Availability

Each module in `LORA_MODULE_NAMES` corresponds to a trained LoRA adapter available on Hugging Face Hub under the `lorahub/` organization. The modules are organized by their training dataset and task formulation.

```mermaid
graph TB
    subgraph "Training Pipeline"
        FLAN["FLAN Dataset<br/>196 tasks"]
        TRAIN["train_model.py<br/>LoRA Training"]
        UPLOAD["Hugging Face Upload<br/>lorahub/* namespace"]
    end
    
    subgraph "Registry Update"
        UPDATE["Manual Registry Update<br/>constant.py"]
        VERIFY["Module Verification<br/>Testing"]
    end
    
    subgraph "System Usage"
        CONST["LORA_MODULE_NAMES<br/>197 modules"]
        SELECT["Module Selection<br/>algorithm.py"]
    end
    
    FLAN --> TRAIN
    TRAIN --> UPLOAD
    UPLOAD --> UPDATE
    UPDATE --> VERIFY
    VERIFY --> CONST
    CONST --> SELECT
```

**Module Lifecycle and Registry Management**

Sources: [lorahub/constant.py:1-198]()

### Extension and Customization

To add new LoRA modules to the system:

1. Train new LoRA adapters using the training pipeline
2. Upload modules to Hugging Face Hub under `lorahub/` namespace
3. Update `LORA_MODULE_NAMES` constant with new module identifiers
4. Validate module loading and compatibility

The static nature of the configuration ensures system stability while allowing controlled expansion of the module catalog.

Sources: [lorahub/constant.py:1-198]()

---

# Page: Repository Setup

# Repository Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page covers the repository configuration, licensing, and development practices for the LoRAHub codebase. It includes license terms, version control setup, and development workflow guidelines. For detailed package structure information, see [Package Structure](#6.1). For system configuration options, see [Configuration and Constants](#6.2).

## License and Copyright

The LoRAHub repository is released under the MIT License, providing broad permissions for use, modification, and distribution.

### License Details

| Aspect | Details |
|--------|---------|
| License Type | MIT License |
| Copyright Holder | Sea AI Lab |
| Copyright Year | 2023 |
| File Location | [LICENSE:1-22]() |

The MIT License grants the following permissions:
- Commercial use
- Modification
- Distribution
- Private use

The license requires:
- License and copyright notice inclusion
- No warranty or liability guarantees

**Repository License Structure**
```mermaid
graph TD
    LICENSE[LICENSE] --> MIT["MIT License"]
    MIT --> COPYRIGHT["Copyright (c) 2023 Sea AI Lab"]
    MIT --> PERMISSIONS["Permissions"]
    MIT --> CONDITIONS["Conditions"]
    MIT --> LIMITATIONS["Limitations"]
    
    PERMISSIONS --> USE["Commercial Use"]
    PERMISSIONS --> MODIFY["Modification"]
    PERMISSIONS --> DISTRIBUTE["Distribution"]
    PERMISSIONS --> PRIVATE["Private Use"]
    
    CONDITIONS --> NOTICE["Include License Notice"]
    CONDITIONS --> RETAIN["Retain Copyright"]
    
    LIMITATIONS --> WARRANTY["No Warranty"]
    LIMITATIONS --> LIABILITY["No Liability"]
```

Sources: [LICENSE:1-22]()

## Version Control Configuration

The repository uses Git with a comprehensive `.gitignore` configuration to exclude development artifacts and temporary files.

### Ignored File Categories

The `.gitignore` file excludes the following categories of files:

| Category | Examples | Lines |
|----------|----------|-------|
| Python Bytecode | `__pycache__/`, `*.pyc`, `*.pyo` | [.gitignore:1-4]() |
| Build Artifacts | `build/`, `dist/`, `*.egg-info/` | [.gitignore:9-27]() |
| Virtual Environments | `.venv`, `venv/`, `ENV/` | [.gitignore:122-129]() |
| IDE Files | `.idea/`, `.spyderproject` | [.gitignore:155-160]() |
| Testing | `.pytest_cache/`, `.coverage` | [.gitignore:39-52]() |
| Documentation | `docs/_build/` | [.gitignore:71-72]() |

### Python-Specific Exclusions

The configuration follows Python best practices by excluding:

- Compiled Python files ([.gitignore:1-4]())
- Package distribution artifacts ([.gitignore:9-27]())
- Virtual environment directories ([.gitignore:122-129]())
- Test coverage reports ([.gitignore:39-52]())
- IDE-specific configuration files ([.gitignore:155-160]())

**Version Control File Exclusion Flow**
```mermaid
graph TD
    GITIGNORE[".gitignore"] --> PYTHON["Python Files"]
    GITIGNORE --> BUILD["Build Artifacts"]
    GITIGNORE --> ENV["Environments"]
    GITIGNORE --> IDE["IDE Files"]
    GITIGNORE --> TEST["Test Files"]
    
    PYTHON --> PYCACHE["__pycache__/"]
    PYTHON --> BYTECODE["*.pyc, *.pyo"]
    PYTHON --> CLASS["*$py.class"]
    
    BUILD --> DIST["dist/"]
    BUILD --> WHEELS["wheels/"]
    BUILD --> EGGINFO["*.egg-info/"]
    
    ENV --> VENV[".venv, venv/"]
    ENV --> CONDA["env/"]
    ENV --> PIPENV[".pipenv"]
    
    IDE --> PYCHARM[".idea/"]
    IDE --> VSCODE[".vscode/"]
    IDE --> SPYDER[".spyderproject"]
    
    TEST --> PYTEST[".pytest_cache/"]
    TEST --> COVERAGE[".coverage"]
    TEST --> HTMLCOV["htmlcov/"]
```

Sources: [.gitignore:1-161]()

## Development Workflow

### Repository Structure

The repository follows a standard Python project layout with specialized LoRAHub components:

```mermaid
graph TD
    REPO["Repository Root"] --> LORAHUB["lorahub/"]
    REPO --> SCRIPTS["Training Scripts"]
    REPO --> CONFIG["Configuration"]
    REPO --> DEPLOY["Deployment"]
    
    LORAHUB --> ALGORITHM["algorithm.py"]
    LORAHUB --> CONSTANT["constant.py"]
    
    SCRIPTS --> TRAIN["train_model.py"]
    SCRIPTS --> DOWNLOAD["download_flan.py"]
    SCRIPTS --> RUN["run.sh"]
    
    CONFIG --> LICENSE["LICENSE"]
    CONFIG --> GITIGNORE[".gitignore"]
    
    DEPLOY --> COG["cog.yaml"]
    DEPLOY --> PREDICT["predict.py"]
```

Sources: [LICENSE:1-22](), [.gitignore:1-161]()

### File Management Practices

The repository configuration supports the following development practices:

1. **Clean Working Directory**: Temporary files, build artifacts, and IDE-specific files are automatically excluded from version control
2. **Environment Isolation**: Virtual environment directories are ignored to prevent accidental commits of environment-specific files
3. **Cross-Platform Compatibility**: The `.gitignore` covers platform-specific files and common development tools
4. **Testing Support**: Test artifacts and coverage reports are excluded while maintaining test source code

### Development Environment Setup

For developers working with the repository:

1. **License Compliance**: All contributions must comply with the MIT License terms specified in [LICENSE:1-22]()
2. **Clean Commits**: The `.gitignore` configuration ensures only source code and essential configuration files are committed
3. **Environment Management**: Use virtual environments (excluded by [.gitignore:122-129]()) for dependency isolation
4. **IDE Compatibility**: Common IDE configuration directories are excluded ([.gitignore:155-160]())

The repository configuration supports standard Python development workflows while maintaining clean version control history and proper licensing compliance.

Sources: [LICENSE:1-22](), [.gitignore:1-161]()