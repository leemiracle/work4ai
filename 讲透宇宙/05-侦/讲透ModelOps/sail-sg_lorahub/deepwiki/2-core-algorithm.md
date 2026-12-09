<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/lorahub · page 2 Core Algorithm · fetched 2026-11-28 -->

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

