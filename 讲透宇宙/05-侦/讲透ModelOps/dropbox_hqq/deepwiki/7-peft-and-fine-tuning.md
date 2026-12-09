<!-- source: DeepWiki mcp.deepwiki.com · repo dropbox/hqq · page 7 PEFT and Fine-Tuning · fetched 2026-11-28 -->

# PEFT and Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hqq/core/peft.py](hqq/core/peft.py)

</details>



## Purpose and Scope

This document provides an overview of Parameter-Efficient Fine-Tuning (PEFT) capabilities in HQQ, focusing on how LoRA adapters can be added to quantized models for memory-efficient training. This page covers the architectural components and integration mechanisms. For detailed information about:
- Adding and managing LoRA adapters, see [LoRA Integration](#7.1)
- Complete training workflows and examples, see [Training Workflows](#7.2)
- Initial model quantization, see [Quantizing Models](#5.1)
- HuggingFace PEFT library integration, refer to the transformers documentation

## Overview

HQQ supports parameter-efficient fine-tuning through Low-Rank Adaptation (LoRA), enabling users to fine-tune large quantized models on consumer hardware. The system wraps frozen `HQQLinear` layers with trainable low-rank matrices, reducing trainable parameters to 0.1-1% of the full model while maintaining quantized base weights in memory.

### Key Features

| Feature | Description |
|---------|-------------|
| **Frozen Base Weights** | Quantized weights remain frozen during training, kept in low-bit format |
| **Low-Rank Adapters** | Trainable matrices of size `r × in_features` and `out_features × r` where `r << min(in_features, out_features)` |
| **Per-Layer Configuration** | Different LoRA ranks and parameters for different layer types (attention vs MLP) |
| **Memory Efficiency** | ~0.1-1% trainable parameters, full model stays quantized |
| **Multiple LoRA Types** | Default LoRA, LoRA with fake quantization, experimental grouped projection |
| **Flexible Training Dtype** | Train in float32/bfloat16 while base model stays in low-bit format |

Sources: [Readme.md:221-260](), [hqq/core/peft.py:1-555]()

## Core Architecture

The PEFT system in HQQ is built around wrapper modules that add trainable adapters to frozen quantized layers. The architecture maintains the base quantized model unchanged while enabling gradient flow through low-rank matrices.

```mermaid
graph TB
    subgraph "Base Quantized Layer"
        HQQLinear["HQQLinear<br/>Frozen quantized weights<br/>W_q, scale, zero"]
    end
    
    subgraph "LoRA Wrapper - HQQLinearLoRA"
        LoRA_Init["Initialization<br/>• Extract in_features, out_features<br/>• Set device, train_dtype<br/>• Handle bias"]
        
        LoRA_Params["LoRA Parameters<br/>• lora_A: in_features × r<br/>• lora_B: r × out_features<br/>• scaling: lora_alpha / r<br/>• dropout (optional)"]
        
        Forward["Forward Pass<br/>1. base_out = HQQLinear(x)<br/>2. lora_out = scaling * lora_B @ lora_A @ dropout(x)<br/>3. return base_out + lora_out + bias"]
    end
    
    subgraph "Utility Functions"
        PeftUtils["PeftUtils<br/>• add_lora()<br/>• merge_lora()<br/>• save_lora_weights()<br/>• load_lora_weights()<br/>• cast_lora_weights()"]
    end
    
    subgraph "Layer Patching"
        Patch["patch_linear_add_peft<br/>Wraps linear layers with LoRA"]
        
        MergePatch["patch_linear_merge_peft<br/>Merges LoRA back to quantized"]
        
        CastPatch["patch_linear_cast_peft<br/>Casts LoRA dtype"]
    end
    
    HQQLinear --> LoRA_Init
    LoRA_Init --> LoRA_Params
    LoRA_Params --> Forward
    
    PeftUtils --> Patch
    PeftUtils --> MergePatch
    PeftUtils --> CastPatch
    
    Patch --> Forward
    MergePatch --> HQQLinear
```

**Diagram: PEFT Architecture Components and Code Entities**

Sources: [hqq/core/peft.py:32-225](), [hqq/core/peft.py:414-555]()

## Key Components

### HQQLinearLoRA

The `HQQLinearLoRA` class is the primary wrapper that adds LoRA functionality to any linear layer (including `HQQLinear`). It maintains the original layer frozen while adding trainable low-rank matrices.

**Component Structure:**

```mermaid
graph LR
    subgraph "HQQLinearLoRA.__init__"
        Config["peft_config dict<br/>• r (rank)<br/>• lora_alpha<br/>• dropout<br/>• train_dtype<br/>• train_bias<br/>• lora_init (optional)"]
        
        InitLoRA["Initialize LoRA Matrices<br/>• lora_A: kaiming_uniform<br/>• lora_B: zeros<br/>• scaling = lora_alpha / r"]
        
        SetupBias["Bias Handling<br/>• Clone from linear_layer<br/>• Set requires_grad=train_bias<br/>• Cast to train_dtype if trainable"]
        
        Dropout["Dropout Layer<br/>nn.Dropout(p) or nn.Identity()"]
    end
    
    Config --> InitLoRA
    Config --> SetupBias
    Config --> Dropout
    
    subgraph "Forward Computation"
        Input["Input x"]
        BaseForward["linear_layer(x)<br/>Frozen weights"]
        LoRAForward["scaling * lora_B @ lora_A @ dropout(x)<br/>Trainable computation"]
        Combine["base_out + lora_out + bias"]
    end
    
    Input --> BaseForward
    Input --> LoRAForward
    BaseForward --> Combine
    LoRAForward --> Combine
```

**Diagram: HQQLinearLoRA Internal Structure**

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `__init__` | Initialize LoRA wrapper with configuration | [hqq/core/peft.py:33-128]() |
| `forward_lora` | Compute LoRA delta: `scaling * lora_B @ lora_A @ dropout(x)` | [hqq/core/peft.py:141-148]() |
| `forward` | Combined forward: base + lora + bias | [hqq/core/peft.py:150-165]() |
| `merge_and_quantize` | Merge LoRA into base weights and requantize | [hqq/core/peft.py:167-190]() |
| `cast` | Cast LoRA parameters to specified dtype | [hqq/core/peft.py:192-201]() |
| `state_dict` | Save LoRA parameters only | [hqq/core/peft.py:203-209]() |
| `load_state_dict` | Load LoRA parameters | [hqq/core/peft.py:211-224]() |

Sources: [hqq/core/peft.py:32-225]()

### LoRA Parameter Initialization

The initialization follows the original LoRA implementation with careful handling of data types:

```mermaid
graph TD
    Start["LoRA Weight Init"]
    
    CheckInit{"lora_init in<br/>peft_config?"}
    
    CustomInit["Use provided weights<br/>lora_A = peft_config['lora_init']['lora_A']<br/>lora_B = peft_config['lora_init']['lora_B']<br/>Cast to train_dtype"]
    
    DefaultInit["Default initialization<br/>lora_A: nn.init.kaiming_uniform_(a=sqrt(5))<br/>lora_B: nn.init.zeros_()"]
    
    AllocA["Allocate lora_A<br/>shape: (in_features, r)<br/>dtype: train_dtype<br/>device: layer.device<br/>requires_grad: True"]
    
    AllocB["Allocate lora_B<br/>shape: (r, out_features)<br/>dtype: train_dtype<br/>device: layer.device<br/>requires_grad: True"]
    
    Start --> AllocA
    Start --> AllocB
    AllocA --> CheckInit
    AllocB --> CheckInit
    CheckInit -->|Yes| CustomInit
    CheckInit -->|No| DefaultInit
```

**Diagram: LoRA Weight Initialization Flow**

Sources: [hqq/core/peft.py:89-128]()

### PeftUtils Class

The `PeftUtils` class provides high-level utilities for managing LoRA adapters on quantized models. All methods are class methods that operate on model instances.

**Method Overview:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_lora` | `(model, peft_config, base_class, verbose)` | Add LoRA adapters to all linear layers matching config |
| `merge_lora` | `(model, merge_lora_params, base_class, verbose)` | Merge LoRA weights back into quantized base weights |
| `cast_lora_weights` | `(model, dtype, base_class, verbose)` | Cast all LoRA parameters to specified dtype for faster inference |
| `save_lora_weights` | `(model, filename, base_class, verbose)` | Save only LoRA parameters (small file ~10-100MB) |
| `load_lora_weights` | `(model, filename, base_class, verbose)` | Load LoRA parameters and optionally create LoRA modules |

**add_lora Workflow:**

```mermaid
flowchart TD
    Start["PeftUtils.add_lora(model, peft_config)"]
    
    GetBase["Get base_class<br/>from model.base_class<br/>or argument"]
    
    Setup["base_class.setup_model(model)<br/>Initialize model structure"]
    
    Freeze["Freeze all parameters<br/>for param in model.parameters():<br/>    param.requires_grad = False"]
    
    Patch["base_class.patch_linearlayers(<br/>    model,<br/>    patch_linear_add_peft,<br/>    peft_config,<br/>    verbose<br/>)"]
    
    PatchFn["patch_linear_add_peft(layer, config)<br/>• Get lora_type from config<br/>• Create HQQLinearLoRA wrapper<br/>• Return wrapped layer"]
    
    AutoName["autoname_modules(model)<br/>Assign name attribute to each module"]
    
    SaveConfig["model.peft_config = peft_config<br/>Store config on model"]
    
    Start --> GetBase
    GetBase --> Setup
    Setup --> Freeze
    Freeze --> Patch
    Patch --> PatchFn
    PatchFn --> AutoName
    AutoName --> SaveConfig
```

**Diagram: PeftUtils.add_lora Execution Flow**

Sources: [hqq/core/peft.py:414-449]()

### LoRA Variants

HQQ provides three LoRA implementations for different use cases:

```mermaid
graph TB
    BaseClass["HQQLinearLoRA<br/>Standard LoRA implementation"]
    
    FakeQuant["HQQLinearLoRAWithFakeQuant<br/>Applies fake quantization during forward<br/>Merges weights then quantizes on each pass"]
    
    GroupedProj["HQQLinearGroupedProj<br/>Experimental: Grouped projections<br/>Uses eye matrices instead of low-rank"]
    
    Mapping["_HQQ_LORA_MAPPING dict<br/>• 'default' → HQQLinearLoRA<br/>• 'lora_with_fakequant' → HQQLinearLoRAWithFakeQuant<br/>• 'grouped_proj' → HQQLinearGroupedProj"]
    
    PatchFn["patch_linear_add_peft<br/>Selects class based on<br/>peft_config['lora_type']"]
    
    BaseClass --> Mapping
    FakeQuant --> Mapping
    GroupedProj --> Mapping
    Mapping --> PatchFn
```

**Diagram: LoRA Implementation Variants**

**Variant Details:**

| Variant | Class | Use Case | Forward Pass |
|---------|-------|----------|--------------|
| **Default** | `HQQLinearLoRA` | Standard training | Base output + LoRA delta computed separately |
| **Fake Quant** | `HQQLinearLoRAWithFakeQuant` | QAT-style training | Merges weights, applies fake quantization, then matmul |
| **Grouped Proj** | `HQQLinearGroupedProj` | Experimental | Applies grouped projections to dequantized weights |

Sources: [hqq/core/peft.py:228-370](), [hqq/core/peft.py:365-393]()

## Memory and Computational Benefits

### Trainable Parameter Reduction

The core benefit of LoRA with quantized models is the dramatic reduction in trainable parameters and memory usage.

**Parameter Count Comparison:**

For a linear layer with `in_features=4096` and `out_features=4096`:

| Configuration | Trainable Parameters | Memory (FP32) | Percentage |
|---------------|---------------------|---------------|------------|
| **Full Fine-tuning** | 16,777,216 | 64 MB | 100% |
| **LoRA r=8** | 65,536 | 256 KB | 0.39% |
| **LoRA r=16** | 131,072 | 512 KB | 0.78% |
| **LoRA r=32** | 262,144 | 1 MB | 1.56% |
| **LoRA r=64** | 524,288 | 2 MB | 3.12% |

**Formula:** `trainable_params = (in_features * r) + (r * out_features)`

### Memory Layout During Training

```mermaid
graph TB
    subgraph "GPU Memory Layout"
        Frozen["Frozen Base Weights<br/>HQQLinear W_q<br/>• 4-bit packed: ~1 MB<br/>• scale/zero: ~32 KB<br/>• Total: ~1.03 MB"]
        
        LoRA_A["lora_A weights<br/>• Shape: 4096 × 32<br/>• train_dtype (fp32): 512 KB<br/>• requires_grad=True"]
        
        LoRA_B["lora_B weights<br/>• Shape: 32 × 4096<br/>• train_dtype (fp32): 512 KB<br/>• requires_grad=True"]
        
        Gradients["Gradients<br/>• grad_lora_A: 512 KB<br/>• grad_lora_B: 512 KB<br/>• Total: 1 MB"]
        
        Activations["Activations & Temporaries<br/>Batch-dependent"]
    end
    
    Frozen -.->|"no gradients"| Frozen
    LoRA_A -->|"backward"| Gradients
    LoRA_B -->|"backward"| Gradients
```

**Diagram: Memory Distribution During LoRA Training**

**Key Observations:**
- Base weights remain in quantized format (~4-8 bits)
- Only LoRA matrices (`lora_A`, `lora_B`) require gradients
- Memory savings: ~98-99% compared to full fine-tuning
- Training dtype (`train_dtype`) independent of quantization dtype

Sources: [hqq/core/peft.py:42-46](), [hqq/core/peft.py:89-103]()

## Integration with Quantization System

### Layer Wrapping Mechanism

LoRA integration works through a patching system that wraps linear layers without modifying the quantization state:

```mermaid
flowchart LR
    Original["nn.Linear or<br/>HQQLinear<br/>Original layer"]
    
    Quantize["quantize_model()<br/>Convert to HQQLinear<br/>if not already"]
    
    AddLoRA["PeftUtils.add_lora()<br/>Wrap with HQQLinearLoRA"]
    
    Wrapped["HQQLinearLoRA<br/>• .linear_layer = HQQLinear (frozen)<br/>• .lora_A (trainable)<br/>• .lora_B (trainable)<br/>• .bias (optional, trainable)"]
    
    Forward["Forward Pass<br/>1. dequant = HQQLinear.forward(x)<br/>2. lora = lora_B @ lora_A @ x<br/>3. return dequant + lora"]
    
    Original --> Quantize
    Quantize --> AddLoRA
    AddLoRA --> Wrapped
    Wrapped --> Forward
```

**Diagram: Layer Transformation Pipeline**

### Forward Pass Computation

The forward pass combines frozen quantized computation with trainable LoRA computation:

**Mathematical Formula:**
```
output = W_dequant @ x + (lora_alpha / r) * (lora_B @ lora_A @ dropout(x)) + bias

where:
  W_dequant = HQQLinear.forward(x)  # Dequantizes W_q internally
  lora_A: (in_features, r)
  lora_B: (r, out_features)
  scaling: lora_alpha / r
```

**Implementation Flow:**

```mermaid
sequenceDiagram
    participant Input as Input x
    participant LoRA as HQQLinearLoRA
    participant Base as HQQLinear (frozen)
    participant Dropout as nn.Dropout
    participant MatMul as Matrix Operations
    
    Input->>Base: forward(x)
    Base->>Base: dequantize W_q using scale/zero
    Base->>Base: matmul(x, W_dequant)
    Base-->>LoRA: base_output
    
    Input->>Dropout: dropout(x)
    Dropout->>MatMul: x_dropped
    MatMul->>MatMul: x_dropped @ lora_A
    MatMul->>MatMul: result @ lora_B
    MatMul->>MatMul: result * (lora_alpha / r)
    MatMul-->>LoRA: lora_output
    
    LoRA->>LoRA: base_output + lora_output + bias
    LoRA-->>Input: final_output
```

**Diagram: Forward Pass Sequence with LoRA**

Sources: [hqq/core/peft.py:141-165]()

## Configuration and Usage Patterns

### Per-Layer Configuration

HQQ supports different LoRA configurations for different layer types, allowing fine-grained control over parameter allocation:

**Example Configuration Structure:**

```python
# Per-layer configuration from README
base_lora_params = {
    'lora_type': 'default',
    'r': 32,                    # rank
    'lora_alpha': 64,           # scaling factor
    'dropout': 0.05,            # dropout probability
    'train_dtype': torch.float32
}

lora_params = {
    'self_attn.q_proj': base_lora_params,
    'self_attn.k_proj': base_lora_params,
    'self_attn.v_proj': base_lora_params,
    'self_attn.o_proj': base_lora_params,
    'mlp.gate_proj': None,      # No LoRA on MLP layers
    'mlp.up_proj': None,
    'mlp.down_proj': None
}
```

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lora_type` | str | `'default'` | LoRA variant: `'default'`, `'lora_with_fakequant'`, `'grouped_proj'` |
| `r` | int | Required | Rank of LoRA matrices (typically 8-64) |
| `lora_alpha` | int | Required | Scaling parameter (typically 2*r) |
| `dropout` | float | `0.0` | Dropout probability for LoRA computation |
| `train_dtype` | torch.dtype | `torch.float32` | Training dtype for LoRA parameters |
| `train_bias` | bool | `False` | Whether to train bias parameters |
| `lora_init` | dict | `None` | Custom initialization for lora_A and lora_B |

Sources: [Readme.md:224-239](), [hqq/core/peft.py:83-87]()

## Serialization and Persistence

### State Format

LoRA weights are saved separately from base quantized weights, enabling flexible deployment:

**Save Format (v0.2):**
```python
{
    'peft_config': {
        # Original peft_config dict used during add_lora
    },
    'parameters': {
        'layer_name_1': {
            'lora_A': Tensor,
            'lora_B': Tensor,
            'scaling': float or Tensor,
            'bias': Tensor or None
        },
        'layer_name_2': { ... },
        ...
    }
}
```

**Loading Behavior:**
- If model has no LoRA modules: automatically calls `add_lora` with saved config
- If model already has LoRA modules: only loads weights
- Automatic dtype casting to `compute_dtype` during load

Sources: [hqq/core/peft.py:484-555](), [hqq/core/peft.py:203-224]()

## Relationship to Other Components

The PEFT system integrates with multiple HQQ components:

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| **HQQLinear** | Wrapped by `HQQLinearLoRA` | Provides frozen quantized base weights |
| **BaseHQQModel** | Uses `patch_linearlayers` | Model-level patching infrastructure |
| **Quantizer** | Used in `merge_and_quantize` | Requantizes merged weights |
| **Backend System** | Compatible with all backends | LoRA works with any dequantization backend |
| **HFGenerator** | Can be used for inference | Optimized generation with LoRA layers |

For detailed workflows including training loops, merging strategies, and inference optimization, see [Training Workflows](#7.2).

Sources: [hqq/core/peft.py:1-555](), [Readme.md:221-260]()

---

