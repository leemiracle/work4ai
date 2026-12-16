<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 13 Advanced Model Features · fetched 2026-11-19 -->

# Advanced Model Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extensions_built_in/diffusion_models/wan22/__init__.py](extensions_built_in/diffusion_models/wan22/__init__.py)
- [extensions_built_in/diffusion_models/wan22/wan22_14b_i2v_model.py](extensions_built_in/diffusion_models/wan22/wan22_14b_i2v_model.py)
- [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py](extensions_built_in/diffusion_models/wan22/wan22_14b_model.py)
- [extensions_built_in/diffusion_models/wan22/wan22_5b_model.py](extensions_built_in/diffusion_models/wan22/wan22_5b_model.py)
- [extensions_built_in/diffusion_models/wan22/wan22_pipeline.py](extensions_built_in/diffusion_models/wan22/wan22_pipeline.py)
- [toolkit/models/wan21/autoencoder_kl_wan.py](toolkit/models/wan21/autoencoder_kl_wan.py)
- [toolkit/models/wan21/wan21.py](toolkit/models/wan21/wan21.py)
- [toolkit/models/wan21/wan21_i2v.py](toolkit/models/wan21/wan21_i2v.py)
- [toolkit/models/wan21/wan_utils.py](toolkit/models/wan21/wan_utils.py)

</details>



This page documents advanced model-specific features used across multiple architectures for specialized training and inference scenarios. These features allow the toolkit to handle massive models like Wan 2.2 14B on consumer hardware and recover quality lost during model compression.

- **Dual Transformer Architecture** (see [Dual Transformer Architecture](#13.1)): How `DualWanTransformer3DModel` routes denoising across two separate `WanTransformer3DModel` instances based on the current timestep.
- **Multi-Stage Training** (see [Multi-Stage Training Configuration](#13.2)): Stage-targeted LoRA training and weight splitting for per-stage files.
- **Aggressive Offloading Pipeline** (see [Aggressive Offloading Pipeline](#13.3)): Component-level CPU-GPU swapping during inference via `Wan22Pipeline`, `AggressiveWanUnloadPipeline`, and `AggressiveWanI2VUnloadPipeline`.
- **Accuracy Recovery Adapters** (see [Accuracy Recovery Adapters](#13.4)): LoRA/LoKR adapters applied after quantization to compensate for precision loss.

For general model architecture abstractions, see [Model Architecture Abstraction](#5). For quantization basics, see [Quantization System](#6.1). For memory management, see [Memory Manager and Layer Offloading](#6.2). For LoRA networks, see [LoRA and Low-Rank Networks](#9).

## Overview of Advanced Features

Title: Advanced Features Relationship Diagram
```mermaid
graph TB
    subgraph "Quantization & Compression"
        ARA["Accuracy Recovery Adapter<br/>(ARA)"]
        QUANT["Model Quantization<br/>(8-bit, 4-bit)"]
        LAYER_OFF["Layer Offloading<br/>(CPU-GPU Bouncing)"]
    end
    
    subgraph "Training Optimizations"
        MULTISTAGE["Multi-Stage Training<br/>(Dual Transformers)"]
        SPLIT_LORA["Split LoRA Weights<br/>(Per-Stage Files)"]
        GRAD_CKPT["Gradient Checkpointing"]
    end
    
    subgraph "Inference Optimizations"
        AGGRESSIVE["Aggressive Offloading<br/>(Pipeline-Stage Swapping)"]
        DYNAMIC["Dynamic Shifting<br/>(Resolution-Aware)"]
        COMPILE["Model Compilation"]
    end
    
    subgraph "Model Support"
        WAN22["Wan 2.2 14B<br/>(Dual Transformers)"]
        QWEN["QwenImage<br/>(Quantization)"]
        FLUX["Flux<br/>(Assistant LoRA)"]
    end
    
    ARA --> QUANT
    QUANT --> LAYER_OFF
    MULTISTAGE --> SPLIT_LORA
    MULTISTAGE --> WAN22
    AGGRESSIVE --> WAN22
    QUANT --> QWEN
    LAYER_OFF --> WAN22
    LAYER_OFF --> QWEN
```

**Sources:** [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:69-162](), [toolkit/util/quantize.py:144-181]()

---

## <a name="13.1"></a> Dual Transformer Architecture

The Wan 2.2 14B models utilize a novel `DualWanTransformer3DModel` architecture that employs two separate transformers for different noise stages of the diffusion process. This design specializes each transformer for specific timestep ranges.

### DualWanTransformer3DModel Class

The `DualWanTransformer3DModel` is a wrapper module that manages two `WanTransformer3DModel` instances and automatically switches between them based on the current timestep [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:69-87]().

Title: Dual Transformer Routing Logic
```mermaid
graph TB
    Input["Latent Input<br/>+ Timestep"]
    
    DualWrapper["DualWanTransformer3DModel<br/>boundary_ratio: 0.875"]
    
    BoundaryCheck{"timestep ><br/>boundary?"}
    
    T1["transformer_1<br/>(High Noise)<br/>timesteps 1000-875"]
    
    T2["transformer_2<br/>(Low Noise)<br/>timesteps 875-0"]
    
    LowVRAMSwap["Low VRAM Mode:<br/>CPU-GPU Swapping"]
    
    Output["Noise Prediction"]
    
    Input --> DualWrapper
    DualWrapper --> BoundaryCheck
    BoundaryCheck -->|"t > boundary"| T1
    BoundaryCheck -->|"t ≤ boundary"| T2
    T1 --> LowVRAMSwap
    T2 --> LowVRAMSwap
    LowVRAMSwap --> Output
```

**Key Components:**

| Property | Description | Default Value |
|----------|-------------|---------------|
| `transformer_1` | Handles high noise (early denoising steps) | `WanTransformer3DModel` |
| `transformer_2` | Handles low noise (final refinement steps) | `WanTransformer3DModel` |
| `boundary_ratio` | Timestep ratio for switching (0.0-1.0) | 0.875 (T2V) / 0.9 (I2V) [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:34-35]() |
| `boundary` | Computed threshold: `boundary_ratio * 1000` | 875 or 900 [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:85]() |
| `low_vram` | Enable CPU-GPU swapping during inference | `False` [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:86]() |

**Sources:** [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:69-162]()

### Forward Pass Logic

The forward pass determines which transformer to use based on the mean timestep value [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:130-136](). When `low_vram=True`, inactive transformers are automatically offloaded to CPU to conserve GPU memory [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:150-155](). The model also supports `MemoryManager` attachment for granular layer offloading [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:141-145]().

**Sources:** [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:120-174](), [toolkit/memory_management/manager.py:99-140]()

---

## <a name="13.2"></a> Multi-Stage Training Configuration

Wan 2.2 14B models support independent training of high-noise and low-noise stages, enabling fine-grained control over which parts of the denoising process to optimize.

### Training Stage Control

The model configuration and the `DualWanTransformer3DModel` wrapper allow for independent management of the two stages. During training, the `boundary` parameter [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:85-86]() determines which weights receive updates for a given timestep.

### Split LoRA Management

When training with LoRA on a dual-transformer architecture, the toolkit handles weight management for both instances. The `DualWanTransformer3DModel` exposes both `transformer_1` and `transformer_2` for LoRA injection [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:80-82]().

**Sources:** [extensions_built_in/diffusion_models/wan22/wan22_14b_model.py:70-120]()

---

## <a name="13.3"></a> Aggressive Offloading Pipeline

The `Wan22Pipeline` and `AggressiveWanUnloadPipeline` implement component-level offloading during inference, keeping only the active component (VAE, Text Encoder, or Transformer) in GPU memory [toolkit/models/wan21/wan21.py:86-108]().

### Inference Execution Flow

Title: Component Lifecycle in AggressiveWanUnloadPipeline
```mermaid
sequenceDiagram
    participant Pipeline as AggressiveWanUnloadPipeline
    participant VAE as AutoencoderKLWan
    participant TE as UMT5EncoderModel
    participant T1 as WanTransformer3DModel
    
    Note over Pipeline: Phase 1: Text Encoding
    Pipeline->>VAE: to("cpu")
    Pipeline->>TE: to(GPU)
    Pipeline->>TE: encode_prompt()
    Pipeline->>TE: to("cpu")
    
    Note over Pipeline: Phase 2: Denoising
    Pipeline->>T1: to(GPU)
    loop Denoising Steps
        Pipeline->>T1: forward()
    end
    Pipeline->>T1: to("cpu")
    
    Note over Pipeline: Phase 3: Decode
    Pipeline->>VAE: to(GPU)
    Pipeline->>VAE: decode()
```

This strategy ensures only one large model component is in GPU memory at any time, enabling inference on consumer VRAM systems [toolkit/models/wan21/wan21.py:143-152](). The `Wan22Pipeline` further refines this by checking `_aggressive_offload` flags before moving components like `transformer_2` [extensions_built_in/diffusion_models/wan22/wan22_pipeline.py:94-103](). The `AggressiveWanI2VUnloadPipeline` in `toolkit/models/wan21/wan21_i2v.py` also employs this aggressive offloading strategy, moving the `image_encoder` and `vae` to CPU before text encoding, and then moving the `text_encoder` to CPU before the transformer is loaded for denoising [toolkit/models/wan21/wan21_i2v.py:112-114](), [toolkit/models/wan21/wan21_i2v.py:154-157]().

**Sources:** [toolkit/models/wan21/wan21.py:86-186](), [extensions_built_in/diffusion_models/wan22/wan22_pipeline.py:16-150](), [toolkit/models/wan21/wan21_i2v.py:47-186]()

---

## <a name="13.4"></a> Accuracy Recovery Adapters (ARA)

Accuracy Recovery Adapters are specialized LoRA or LoKr networks applied after quantization to mitigate precision loss. The toolkit provides infrastructure to handle these adapters during the model loading and quantization lifecycle.

### ARA and Quantization Workflow

When `quantize_model` is called, sensitive modules can be excluded to maintain precision [toolkit/util/quantize.py:144-162](). For modules that are quantized, ARAs can be trained to learn the error residual. The toolkit supports multiple quantization backends including `optimum.quanto`, `torchao`, and custom `ostris` backends like `OstrisLinear` [toolkit/util/quantize.py:20-25](), [toolkit/util/quantize.py:44-51](). The `AutoencoderKLWan` also supports gradient checkpointing, which can be used in conjunction with quantization to manage memory during training [toolkit/models/wan21/autoencoder_kl_wan.py:33-34]().

**Sources:** [toolkit/util/quantize.py:67-93](), [toolkit/util/quantize.py:111-126](), [toolkit/models/v2/_mixin.py:127-130](), [toolkit/models/wan21/autoencoder_kl_wan.py:33-34]()

---

