<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page LoRA Integration · fetched 2026-11-19 -->

# LoRA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heretic/model.py](src/heretic/model.py)

</details>



## Purpose and Scope

This document details how Heretic utilizes Low-Rank Adaptation (LoRA) via the `peft` library to implement efficient, reversible model abliteration. LoRA integration enables rapid parameter search by avoiding base weight mutation and providing instant model reset capabilities between optimization trials.

For the mathematical details of the abliteration algorithm, see [Abliteration Process](). For core model loading and device management, see [Model Manager]().

Sources: [src/heretic/model.py:10-12]()

---

## Why LoRA for Abliteration

Heretic employs LoRA adapters as the primary vehicle for applying abliteration transformations. This design yields several key operational benefits:

| Benefit | Description | Impact |
|---------|-------------|--------|
| **Reversibility** | Base model weights remain untouched | Instant reset between optimization trials [src/heretic/model.py:338-381]() |
| **Memory Efficiency** | Stores only low-rank matrices | Minimal memory overhead per trial |
| **Fast Iteration** | Avoids weight reloading or copying | Enables rapid Optuna hyperparameter searches [src/heretic/model.py:356-363]() |
| **Quantization Compatible** | Works alongside 4-bit quantization | Lowers hardware entry barriers [src/heretic/model.py:299-334]() |

Sources: [src/heretic/model.py:10-12](), [src/heretic/model.py:299-334](), [src/heretic/model.py:338-381]()

---

## LoRA Configuration Strategy

### Target Module Selection

Heretic inspects the model architecture to identify abliterable projection components and configures `LoraConfig` to target them specifically [src/heretic/model.py:214-230]().

```mermaid
graph TB
    subgraph "Code Entity Space"
    GetLayers["Model.get_layers()"]
    GetModules["Model.get_layer_modules(layer_index)"]
    NamedModules["Model.model.named_modules()"]
    ApplyLora["Model._apply_lora()"]
    end

    subgraph "Natural Language Space"
    Components["Abliterable Components<br/>(e.g., o_proj, down_proj)"]
    FullNames["Full Module Path<br/>(model.layers.0.self_attn.o_proj)"]
    LoRAConfigObj["LoraConfig<br/>target_modules=[...]"]
    end
    
    GetLayers --> GetModules
    GetModules --> Components
    NamedModules --> FullNames
    Components & FullNames --> ApplyLora
    ApplyLora --> LoRAConfigObj
```

**Diagram: LoRA Target Module Selection Mapping**

Sources: [src/heretic/model.py:214-230]()

### Rank Selection Logic

The LoRA rank (`r`) is governed by the configured row normalization strategy [src/heretic/model.py:232-238]().

```mermaid
flowchart LR
    Check["Settings.row_normalization"]
    RankOne["rank = 1<br/>(directional ablation)"]
    RankN["rank = full_normalization_lora_rank<br/>(default: 32)"]
    
    Check -->|"NONE or PRE"| RankOne
    Check -->|"FULL"| RankN
```

**Diagram: LoRA Rank Selection Based on Normalization Strategy**

| Normalization Strategy | Rank (`r`) | Rationale |
|------------------------|-----------|-----------|
| `NONE` | 1 | Directional ablation is rank-1 by construction [src/heretic/model.py:233]() |
| `PRE` | 1 | Pre-normalized direction preserves rank-1 [src/heretic/model.py:233]() |
| `FULL` | 32 (default) | SVD approximation requires a higher rank subspace [src/heretic/model.py:235-238]() |

Sources: [src/heretic/model.py:232-238]()

### Configuration Parameters

The `LoraConfig` object is initialized inside `_apply_lora()` with specific parameters ensuring deterministic behavior [src/heretic/model.py:240-249]():

```python
LoraConfig(
    r=lora_rank,                    
    target_modules=target_modules,  
    lora_alpha=lora_rank,          
    lora_dropout=0,                
    bias="none",                   
    task_type="CAUSAL_LM",        
)
```

- `lora_alpha = lora_rank`: Sets scaling factor to 1.0 for unscaled application [src/heretic/model.py:243]().
- `lora_dropout = 0`: Disables dropout for deterministic trial outcomes [src/heretic/model.py:244]().
- `bias = "none"`: Restricts adaptation exclusively to weight tensors [src/heretic/model.py:245]().

Sources: [src/heretic/model.py:240-249]()

---

## Initialization Process

### Zero-Weight Initialization

LoRA matrices are initialized as identity transformations. PEFT initializes `lora_B` to zero weights [src/heretic/model.py:173-174]().

```mermaid
sequenceDiagram
    participant Model as "Model Class"
    participant PEFT as "get_peft_model()"
    participant Adapters as "LoRA Weights"
    
    Model->>PEFT: Pass LoraConfig
    PEFT->>Adapters: Initialize lora_A (random)
    PEFT->>Adapters: Initialize lora_B (zeros)
    Note over Adapters: ΔW = lora_B @ lora_A = 0
    Adapters-->>Model: Return PeftModel
```

**Diagram: LoRA Initialization Sequence**

Sources: [src/heretic/model.py:173-174](), [src/heretic/model.py:251-253]()

---

## Abliteration via LoRA Adapters

### Mathematical Formulation

Directional abliteration decomposes the target weight update into low-rank factors [src/heretic/model.py:534-536]():

$$\Delta W = -\lambda \cdot v \cdot (v^T \cdot W)$$

Expressed via LoRA matrices:
- `lora_B = -weight * v`
- `lora_A = v^T @ W`

Sources: [src/heretic/model.py:534-536]()

### Weight Extraction and Quantization Handling

Weights are extracted from base layers and dequantized if necessary for matrix arithmetic [src/heretic/model.py:547-566]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
    BaseLayer["module.base_layer.weight"]
    QuantCheck["hasattr(weight, 'quant_state')"]
    Dequant["bnb.functional.dequantize_4bit()"]
    end

    subgraph "Data Flow"
    W_raw["Raw Weight Tensor"]
    W_fp32["FP32/BF16 Weight"]
    Calc["Abliteration Math"]
    end

    BaseLayer --> W_raw
    W_raw --> QuantCheck
    QuantCheck -->|"Yes"| Dequant
    Dequant --> W_fp32
    QuantCheck -->|"No"| W_fp32
    W_fp32 --> Calc
```

**Diagram: Weight Extraction and Dequantization Flow**

Sources: [src/heretic/model.py:547-566]()

---

## Model State Management

### Reset Operation

`Model.reset_model()` handles state restoration between trials [src/heretic/model.py:338-381]().

- **Fast Path**: If adapters have not been merged, `lora_B` tensors are zeroed out in-place, instantly resetting $\Delta W = 0$ [src/heretic/model.py:356-363]().
- **Slow Path**: If a model reload is flagged (`needs_reload = True`), a fresh model instance is loaded from disk [src/heretic/model.py:343-352]().

Sources: [src/heretic/model.py:338-381]()

### Merge, Quantized CPU Reload, and Export Strategies

`Model.get_merged_model()` consolidates adapters into the base weights [src/heretic/model.py:292-336]().

- **Standard Models**: Calls `model.merge_and_unload()` and sets `needs_reload = True` [src/heretic/model.py:296-297]().
- **Quantized-Model CPU Reload Path**: 4-bit quantized weights cannot be merged directly in-place. The system reloads the base model in full precision on CPU, injects the LoRA configuration, copies adapter weights, executes the merge, and returns the resulting unquantized merged model [src/heretic/model.py:299-334]().

Sources: [src/heretic/model.py:292-336]()

---

