<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 9 LoRA and Low-Rank Networks · fetched 2026-11-19 -->

# LoRA and Low-Rank Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/test_lora_compile_scalars.py](testing/test_lora_compile_scalars.py)
- [toolkit/kohya_lora.py](toolkit/kohya_lora.py)
- [toolkit/lora_special.py](toolkit/lora_special.py)
- [toolkit/lycoris_special.py](toolkit/lycoris_special.py)
- [toolkit/models/DoRA.py](toolkit/models/DoRA.py)
- [toolkit/models/lokr.py](toolkit/models/lokr.py)
- [toolkit/network_mixins.py](toolkit/network_mixins.py)

</details>



## Purpose and Scope

This document describes the LoRA (Low-Rank Adaptation) system in AI Toolkit, which enables parameter-efficient fine-tuning of diffusion models by training small adapter weights instead of the entire model. This page covers network architecture, module injection, variant types, configuration options, and weight management.

For training processes that use LoRA networks, see [SDTrainer Implementation](#3.3). For adapter systems (IP-Adapter, ControlNet), see [Custom Adapter System](#10).

## System Overview

LoRA networks work by injecting trainable low-rank decomposition matrices into existing model layers. Instead of updating the original weights `W`, LoRA learns two smaller matrices `A` and `B` such that the output is modified by `W + (B × A) × scale`. This dramatically reduces trainable parameters while maintaining fine-tuning effectiveness.

**LoRA System Architecture**

```mermaid
graph TB
    subgraph "Configuration"
        NC["NetworkConfig"]
    end
    
    subgraph "Network Layer"
        LSN["LoRASpecialNetwork"]
        LSN_modules["List[LoRAModule]"]
    end
    
    subgraph "Module Types"
        LM["LoRAModule"]
        LKM["LokrModule"]
        DM["DoRAModule"]
        LCM["LoConSpecialModule"]
        FM["FullModule"]
    end
    
    subgraph "Base Model"
        Unet["UNet/Transformer"]
        OrigLayers["Original Layers<br/>Linear/Conv2d"]
    end
    
    subgraph "Forward Pass"
        OrgForward["org_forward"]
        LoRAForward["LoRA forward"]
        Output["output = org + LoRA * scale"]
    end
    
    subgraph "Weight Management"
        SaveWeights["save_weights"]
        LoadWeights["load_weights"]
        MergeIn["merge_in"]
    end
    
    NC --> LSN
    LSN --> LSN_modules
    LSN_modules --> LM
    LSN_modules --> LKM
    LSN_modules --> DM
    LSN_modules --> LCM
    LSN_modules --> FM
    
    LM -.->|wraps| OrigLayers
    LKM -.->|wraps| OrigLayers
    DM -.->|wraps| OrigLayers
    LCM -.->|wraps| OrigLayers
    FM -.->|wraps| OrigLayers
    
    Unet --> OrigLayers
    
    OrigLayers --> OrgForward
    LM --> LoRAForward
    OrgForward --> Output
    LoRAForward --> Output
    
    LSN --> SaveWeights
    LSN --> LoadWeights
    LSN --> MergeIn
```

Sources: [toolkit/lora_special.py:155-425](), [toolkit/network_mixins.py:26-27](), [toolkit/config_modules.py:163-221]()

## LoRA Network Architecture

### LoRASpecialNetwork Class

The `LoRASpecialNetwork` class orchestrates all LoRA modules for a model. It manages module creation, multiplier settings, and state management. It inherits from `ToolkitNetworkMixin` and `LoRANetwork` [toolkit/lora_special.py:155-155](). It specifically handles the mapping of LoRA keys to the base model using keymaps [toolkit/network_mixins.py:16-17]().

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `lora_dim` | int | Default rank for linear layers [toolkit/lora_special.py:191-191]() |
| `conv_lora_dim` | int | Rank for convolutional layers [toolkit/lora_special.py:197-197]() |
| `alpha` | float | Scaling parameter [toolkit/lora_special.py:161-161]() |
| `multiplier` | float | Global weight multiplier [toolkit/lora_special.py:190-190]() |
| `is_active` | bool | Controls if LoRA is applied [toolkit/network_mixins.py:258-258]() |

**Module Injection and Memory Integration:**

The network can integrate with the `MemoryManager` to handle offloading of base weights while keeping LoRA modules active on the GPU. It also supports Accuracy Recovery Adapters (ARA) which are linked to original modules to mitigate quantization loss [toolkit/lora_special.py:73-75]().

For details, see [LoRA Network Architecture](#9.1).

Sources: [toolkit/lora_special.py:155-425](), [toolkit/network_mixins.py:258-332]()

### LoRAModule Class

Individual `LoRAModule` instances wrap original layers. Each module contains two trainable matrices: `lora_down` and `lora_up` [toolkit/lora_special.py:100-111](). The module uses a `_runtime_scale` buffer to maintain numerical stability during compiled forward passes [toolkit/network_mixins.py:182-196]().

**Forward Pass Logic:**
The forward pass is hijacked by replacing the original module's `forward` method with the LoRA module's implementation [toolkit/lora_special.py:132-134](). It supports various dropout types: standard dropout, `rank_dropout`, and `module_dropout` [toolkit/network_mixins.py:198-213]().

Sources: [toolkit/lora_special.py:46-136](), [toolkit/network_mixins.py:171-213]()

## LoRA Variants

AI Toolkit supports several LoRA variants for different performance and efficiency requirements. For details, see [LoRA Variants](#9.2).

### Standard LoRA and LoCon
`LoRAModule` handles standard linear and convolutional layers [toolkit/lora_special.py:46-136](). `LoConSpecialModule` (LyCORIS) provides extended convolutional support with optional CP decomposition [toolkit/lycoris_special.py:24-108]().

### LokrModule (Kronecker Product)
Uses Kronecker product factorization to reduce parameter count in large layers [toolkit/models/lokr.py:79-108](). It decomposes weights into `lokr_w1` and `lokr_w2` matrices [toolkit/models/lokr.py:134-140](). It includes a `_fast_linear` path for optimized Linear layer execution [toolkit/models/lokr.py:108-108]().

### DoRAModule (Weight-Decomposed)
Implements Weight-Decomposed Low-Rank Adaptation, separating magnitude and direction [toolkit/models/DoRA.py:36-100](). It introduces a trainable `magnitude` parameter [toolkit/models/DoRA.py:99-99]().

### FullModule
Used for layers that do not support low-rank decomposition (like Norm layers). It holds a trainable delta added directly to the original weight [toolkit/lora_special.py:148-184]().

Sources: [toolkit/lora_special.py:148-184](), [toolkit/models/lokr.py:79-175](), [toolkit/lycoris_special.py:24-108](), [toolkit/models/DoRA.py:36-100]()

## LoRA Configuration and Module Targeting

The toolkit provides granular control over which layers are adapted using `NetworkConfig` [toolkit/config_modules.py:163-221]().

*   **Rank and Alpha:** Controlled via `lora_dim` and `alpha`. If alpha is 0 or None, it defaults to the rank [toolkit/lora_special.py:115-117]().
*   **Targeting:** Modules are filtered using `only_if_contains`, `ignore_if_contains`, and `target_lin_modules` [toolkit/lora_special.py:311-425]().
*   **Quantization Support:** LoRA can be applied to quantized models. If the base weight is quantized (e.g., via `torchao`), the LoRA module handles dequantization on the fly during the forward pass [toolkit/lora_special.py:156-158]().

For details, see [LoRA Configuration and Module Targeting](#9.3).

Sources: [toolkit/config_modules.py:163-221](), [toolkit/lora_special.py:311-425]()

## LoRA Weight Management

### Optimizer and State Dicts
The system prepares optimizer parameters by filtering for `requires_grad` modules [toolkit/network_mixins.py:390-410](). It manages state dicts for saving and loading in multiple formats, including Diffusers and LDM keymaps [toolkit/network_mixins.py:648-892]().

### Extraction
`ExtractableModuleMixin` allows extracting LoRA weights from pre-trained full-rank layers using SVD-based methods like `extract_linear` and `extract_conv` [toolkit/network_mixins.py:112-147]().

For details, see [LoRA Weight Management](#9.4).

Sources: [toolkit/network_mixins.py:112-892]()

## LoRM Training

LoRM (Low-Rank Modules) is an advanced feature that replaces standard layers with low-rank counterparts for the UNet [toolkit/lorm.py:14-15](). It is notably used in the advanced generator extensions to convert a standard UNet into a LoRM-based architecture. `LoRMConfig` controls extraction parameters such as `extract_mode`, `parameter_threshold`, and `do_conv` [toolkit/config_modules.py:133-146]().

For details, see [LoRM Training](#9.5).

Sources: [toolkit/lorm.py:1-15](), [toolkit/config_modules.py:133-146]()

## Inference-Time LoRA Application

During inference, LoRA weights can be applied to a base model in various ways. The `InferenceLoRA` and `LoRAStack` classes in `toolkit/inference_lora.py` manage this process. This includes parsing `safetensors` keys, applying LoRA in either "hook" or "merge" modes, and handling stochastic rounding for quantized base models. The LoRA browser and upload UI paths facilitate user interaction with these features.

For details, see [Inference-Time LoRA Application](#9.6).

Sources: [toolkit/kohya_lora.py:135-171]()

---

