<!-- source: DeepWiki mcp.deepwiki.com · repo meituan-longcat/LongCat-Video · page 8 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/lora_utils.py
- longcat_video/modules/quantization.py

</details>



This page documents optional advanced capabilities available in LongCat-Video that enable fine-tuning, performance optimization, and customization of the video generation system. These features are designed for users who need to adapt the model to specific domains, improve inference efficiency, or understand the underlying technical mechanisms that power the generation process.

The main advanced features covered are:
- **LoRA (Low-Rank Adaptation)**: For efficient fine-tuning and task-specific adaptation (e.g., distillation or upscaling).
- **Multi-Stage Refinement**: A strategy for high-quality video generation through sequential distillation and refinement.
- **Coarse-to-Fine Generation**: Temporal and spatial strategies for handling high-resolution video.
- **Weight-Only Quantization**: INT8 optimization for reducing VRAM requirements.

For details on specific features, see the following child pages:
- [LoRA Adapters](#8.1)
- [Multi-Stage Refinement Pipeline](#8.2)
- [Coarse-to-Fine Generation](#8.3)

---

## LoRA Adapters

LoRA (Low-Rank Adaptation) enables efficient adaptation of the LongCat-Video model by training low-rank decomposition matrices that are added to existing linear layers. This approach allows domain adaptation and task-specific behavior with minimal trainable parameters compared to full model fine-tuning.

### LoRA Architecture and Implementation
The system uses `LoRAModule` [longcat_video/modules/lora_utils.py:27-78]() to wrap individual `Linear` or `QuantizedLinear` layers. For multi-head outputs, `LoRAUPParallel` [longcat_video/modules/lora_utils.py:15-24]() is used to split the input and apply separate projections.

The `LoRANetwork` [longcat_video/modules/lora_utils.py:81-181]() manages these modules, providing a unified interface to:
- Load state dicts and map them to model components [longcat_video/modules/lora_utils.py:102-146]().
- Adjust the `multiplier` for effect intensity [longcat_video/modules/lora_utils.py:158-161]().
- Toggle LoRA on or off during inference via `set_use_lora` [longcat_video/modules/lora_utils.py:163-166]().

In the LongCat-Video pipeline, specific LoRAs are used for different stages:
- **`cfg_step_lora`**: Used during the distillation stage (16 steps) to maintain quality at lower step counts.
- **`refinement_lora`**: Applied during the refinement stage for 720p upscaling.

For details, see [LoRA Adapters](#8.1).

Sources: [longcat_video/modules/lora_utils.py:15-181]()

---

## Multi-Stage Refinement Pipeline

LongCat-Video employs a three-stage strategy to achieve high-fidelity video generation while maintaining computational efficiency.

| Stage | Description | Key Mechanism |
|-------|-------------|---------------|
| **Base Generation** | Initial video generation at 480p. | Standard Diffusion/Flow-matching |
| **Distillation** | Fast sampling refinement (16 steps). | `cfg_step_lora` adaptation |
| **Refinement** | Upscaling to 720p with enhanced detail. | `refinement_lora` & `generate_refine` |

The `generate_refine` method orchestrates these transitions, often involving spatial or temporal refinement to boost resolution and smoothness.

For details, see [Multi-Stage Refinement Pipeline](#8.2).

---

## Coarse-to-Fine Generation

To handle the complexity of high-resolution video, the system implements a coarse-to-fine strategy across both temporal and spatial axes. This allows the model to first establish global structure (coarse) before filling in fine-grained textures and motion details (fine).

- **Temporal Coarse-to-Fine**: Managing frame consistency across long durations.
- **Spatial Coarse-to-Fine**: Progressing from base latent resolutions to high-definition outputs.

For details, see [Coarse-to-Fine Generation](#8.3).

---

## INT8 Weight-Only Quantization

To enable inference on consumer hardware, LongCat-Video supports INT8 weight-only quantization via the `QuantizedLinear` layer [longcat_video/modules/quantization.py:12-51]().

### Quantization Logic
The system uses per-channel symmetric quantization. The weights are scaled and rounded to `int8` range [-128, 127] [longcat_video/modules/quantization.py:41-42](). During the forward pass, weights are dequantized back to the input's `compute_dtype` (e.g., `bfloat16`) for the linear operation [longcat_video/modules/quantization.py:27-31]().

```mermaid
graph LR
    subgraph "Quantization Process (quantize_model)"
        LINEAR["nn.Linear<br/>(FP32/BF16)"]
        SKIP_CHECK{"In Skip Patterns?"}
        QL_CREATE["QuantizedLinear.from_linear()"]
        
        LINEAR --> SKIP_CHECK
        SKIP_CHECK -- No --> QL_CREATE
        SKIP_CHECK -- Yes --> LINEAR
    end

    subgraph "QuantizedLinear Forward"
        X["Input x"]
        W_INT8["weight_int8"]
        W_SCALE["weight_scale"]
        DEQUANT["Dequantize:<br/>W_INT8 * W_SCALE"]
        F_LINEAR["F.linear(x, weight, bias)"]
        
        X --> F_LINEAR
        W_INT8 --> DEQUANT
        W_SCALE --> DEQUANT
        DEQUANT --> F_LINEAR
    end
```
**Quantization Lifecycle**

The `quantize_model` function [longcat_video/modules/quantization.py:60-90]() automatically replaces `nn.Linear` layers while skipping precision-sensitive layers like `final_layer.linear` [longcat_video/modules/quantization.py:55-57]().

Sources: [longcat_video/modules/quantization.py:12-90]()

---

## System Integration Diagram

The following diagram illustrates how advanced features like LoRA and Quantization interface with the core `LongCatVideoTransformer3DModel`.

```mermaid
graph TD
    subgraph "Transformer Block"
        subgraph "Attention / MLP"
            direction TB
            BASE_OP["QuantizedLinear<br/>(INT8 Weights)"]
            LORA_MOD["LoRAModule<br/>(Rank Decomposition)"]
            
            INPUT["Input Tensor"] --> BASE_OP
            INPUT --> LORA_MOD
            
            BASE_OP --> ADD["Summation"]
            LORA_MOD --> ADD
            ADD --> OUTPUT["Output Tensor"]
        end
    end

    PIPELINE["LongCatVideoPipeline"] -- "set_use_lora()" --> LORA_MOD
    LOADER["load_quantized_dit()"] -- "Instantiates" --> BASE_OP
```
**Advanced Feature Integration in Code Entity Space**

Sources: [longcat_video/modules/lora_utils.py:27-78](), [longcat_video/modules/quantization.py:12-51](), [longcat_video/modules/quantization.py:158-188]()

---

