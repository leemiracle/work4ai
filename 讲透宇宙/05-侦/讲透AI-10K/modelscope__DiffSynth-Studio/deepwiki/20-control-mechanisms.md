<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 20 Control Mechanisms · fetched 2026-11-19 -->

# Control Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/flux_controlnet.py](diffsynth/models/flux_controlnet.py)
- [diffsynth/models/flux_infiniteyou.py](diffsynth/models/flux_infiniteyou.py)
- [diffsynth/models/flux_value_control.py](diffsynth/models/flux_value_control.py)
- [diffsynth/models/step1x_connector.py](diffsynth/models/step1x_connector.py)
- [examples/flux/model_inference_low_vram/FLEX.2-preview.py](examples/flux/model_inference_low_vram/FLEX.2-preview.py)
- [examples/flux/model_inference_low_vram/FLUX.1-Kontext-dev.py](examples/flux/model_inference_low_vram/FLUX.1-Kontext-dev.py)
- [examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Inpainting-Beta.py](examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Inpainting-Beta.py)
- [examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Union-alpha.py](examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Union-alpha.py)
- [examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Upscaler.py](examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Upscaler.py)
- [examples/flux/model_inference_low_vram/FLUX.1-dev-IP-Adapter.py](examples/flux/model_inference_low_vram/FLUX.1-dev-IP-Adapter.py)

</details>



This page provides an overview of the various control mechanisms available across DiffSynth-Studio pipelines. Control mechanisms enable fine-grained manipulation of the generation process by providing additional conditioning signals beyond text prompts, including spatial controls, reference images, entity-level constraints, and value-based guidance.

For detailed implementation of specific control systems, see:
- [ControlNet System](#20.1) — Document ControlNet implementations: MultiControlNet, BlockwiseControlNet, ControlNetInput structure, and integration patterns
- [Entity-Level Control (EliGen)](#20.2) — Detail EliGen partition control: entity prompts, entity masks, attention masking, and per-entity conditioning
- [IP-Adapter and Style Transfer](#20.3) — Cover IP-Adapter implementation: reference image encoding, attention injection, scaling, and InfiniteYou identity preservation

For training control models, see [Training Framework](#21).

---

## Control Mechanism Architecture

Control mechanisms in DiffSynth-Studio follow a modular architecture where `PipelineUnit` classes preprocess control inputs and inject conditioning signals into the diffusion model's forward pass. In complex pipelines like `FluxImagePipeline`, units manage everything from `ControlNet` injection to `IP-Adapter` attention manipulation [diffsynth/pipelines/flux_image.py:86-104]().

### Control Flow Overview

The following diagram illustrates how various user inputs are processed by specific `PipelineUnit` implementations and integrated into the Diffusion Transformer (DiT) architecture.

**Control Logic Flow**
```mermaid
graph TB
    subgraph "User Inputs"
        PI["Prompt (text)"]
        CI["Control Images (ControlNetInput)"]
        EM["Entity Masks (EliGen)"]
        RI["Reference Images (IP-Adapter)"]
        VC["Value Control (Scalars)"]
    end
    
    subgraph "Code Entity: PipelineUnits"
        PU1["PromptEmbedder"]
        PU2["FluxImageUnit_ControlNet"]
        PU3["QwenImageUnit_EntityControl"]
        PU4["FluxImageUnit_IPAdapter"]
        PU5["FluxImageUnit_ValueControl"]
    end
    
    subgraph "Conditioning Encoders"
        TE["Text Encoder"]
        VENC["VAE Encoder"]
        IENC["SigLIP Image Encoder"]
        SVE["SingleValueEncoder"]
    end
    
    subgraph "Model Space: DiT Forward"
        ATT["Attention Blocks"]
        MOD["Modulation"]
        RES["Residual Connections"]
    end
    
    PI --> PU1
    CI --> PU2
    EM --> PU3
    RI --> PU4
    VC --> PU5
    
    PU1 --> TE
    PU2 --> VENC
    PU4 --> IENC
    PU5 --> SVE
    
    TE --> ATT
    VENC --> RES
    IENC --> ATT
    SVE --> ATT
    
    PU3 --> ATT
    
    style ATT fill:#ffffff
    style PU2 fill:#ffffff
    style PU3 fill:#ffffff
    style PU4 fill:#ffffff
    style PU5 fill:#ffffff
```
**Sources:** [diffsynth/pipelines/qwen_image.py:46-57](), [diffsynth/pipelines/flux_image.py:86-104](), [diffsynth/models/flux_value_control.py:22-32]()

---

## Control Mechanism Types

### Spatial Controls

Spatial control mechanisms guide generation based on spatial structure or layout information. In `FluxControlNet`, the model mirrors the DiT structure with `FluxJointTransformerBlock` and `FluxSingleTransformerBlock` to process conditioning images [diffsynth/models/flux_controlnet.py:71-75]().

| Control Type | Pipelines | Input Format | Processing | Integration Point |
|-------------|-----------|--------------|------------|-------------------|
| **ControlNet** | Qwen-Image, FLUX | `ControlNetInput` | VAE encode → `patchify` | Residual addition to DiT blocks [diffsynth/models/flux_controlnet.py:138-144]() |
| **Blockwise ControlNet** | Qwen-Image | `ControlNetInput` list | Per-block conditioning | Block-specific residuals |
| **Multi-ControlNet** | FLUX | `ControlNetInput` list | Parallel processing | Stacked residuals |
| **Flex Control** | FLUX | Image + mask | VAE encode + scaling | Conditional residual [examples/flux/model_inference_low_vram/FLEX.2-preview.py:44-50]() |

**Sources:** [diffsynth/models/flux_controlnet.py:61-80](), [diffsynth/pipelines/qwen_image.py:198-225](), [diffsynth/pipelines/flux_image.py:23-54]()

### Entity and Region Controls

Entity-level controls enable per-region conditioning with different prompts for different areas. This is implemented via attention masking and prompt partitioning.

| Control Type | Pipelines | Key Parameters | Mechanism |
|-------------|-----------|----------------|-----------|
| **EliGen** | Qwen-Image, FLUX | `eligen_entity_prompts` | Attention masking per entity |
| **Entity Masks** | Qwen-Image, FLUX | `eligen_entity_masks` | Spatial attention constraints |
| **Inpainting** | Qwen-Image, FLUX | `inpaint_mask` | Masked region regeneration via `ControlNetInput` [examples/flux/model_inference_low_vram/FLUX.1-dev-Controlnet-Inpainting-Beta.py:42-46]() |

**Sources:** [diffsynth/pipelines/qwen_image.py:404-482](), [diffsynth/pipelines/flux_image.py:523-612]()

### Reference Image and Value Controls

Reference image controls transfer style or identity, while Value controls allow for scalar-based steering (e.g., aesthetic score, depth).

| Control Type | Pipelines | Encoder | Purpose |
|-------------|-----------|---------|---------|
| **IP-Adapter** | FLUX | SigLIP vision model | Style and content transfer [examples/flux/model_inference_low_vram/FLUX.1-dev-IP-Adapter.py:23-24]() |
| **InfiniteYou** | FLUX | `InfiniteYouImageProjector` | Identity preservation using Perceiver Attention [diffsynth/models/flux_infiniteyou.py:28-42]() |
| **Kontext** | FLUX | VAE encoder | Context image guidance [examples/flux/model_inference_low_vram/FLUX.1-Kontext-dev.py:35-41]() |
| **Value Control** | FLUX | `SingleValueEncoder` | Steering via scalar values [diffsynth/models/flux_value_control.py:22-32]() |

**Sources:** [diffsynth/models/flux_infiniteyou.py:76-116](), [diffsynth/models/flux_value_control.py:5-20](), [diffsynth/pipelines/flux_image.py:494-520]()

---

## ControlNet Architecture

The `ControlNetInput` dataclass is the universal interface for passing control information. The `FluxControlNet` class implements the neural architecture for FLUX-based spatial control [diffsynth/models/flux_controlnet.py:61]().

**ControlNet Code Entity Map**
```mermaid
classDiagram
    class ControlNetInput {
        +Image image
        +float scale
        +int controlnet_id
        +str processor_id
        +Image inpaint_mask
        +float start
        +float end
    }
    
    class FluxControlNet {
        +RoPEEmbedding pos_embedder
        +TimestepEmbeddings time_embedder
        +ModuleList blocks
        +ModuleList controlnet_blocks
        +patchify(hidden_states)
        +forward(hidden_states, controlnet_conditioning)
    }
    
    class MultiControlNet {
        +ModuleList models
        +forward(latents, controlnet_inputs)
    }
    
    class FluxImageUnit_ControlNet {
        +process(input_data)
    }
    
    ControlNetInput --> FluxImageUnit_ControlNet : "passed as list"
    FluxImageUnit_ControlNet --> MultiControlNet : "orchestrates"
    MultiControlNet --> FluxControlNet : "calls forward"
```
**Sources:** [diffsynth/models/flux_controlnet.py:61-110](), [diffsynth/pipelines/flux_image.py:23-54](), [diffsynth/pipelines/flux_image.py:112-117]()

### ControlNet Parameters

The `FluxControlNet` forward pass takes `controlnet_conditioning` which is processed via `patchify` to match the latent space dimensions [diffsynth/models/flux_controlnet.py:100-101, 138]().

| Parameter | Type | Purpose |
|-----------|------|---------|
| `image` | `PIL.Image` | Conditioning image (e.g., canny, depth) |
| `scale` | `float` | Conditioning strength multiplier |
| `processor_id`| `str` | Maps to `mode_dict` for specific processors (e.g., "canny", "depth") [diffsynth/models/flux_controlnet.py:130]() |
| `start`/`end` | `float` | Timestep range for applying control [diffsynth/pipelines/flux_image.py:41-54]() |

**Sources:** [diffsynth/models/flux_controlnet.py:112-140](), [diffsynth/pipelines/flux_image.py:41-54]()

---

## Control Timing and Scaling

Many control mechanisms support temporal control through `start` and `end` parameters, allowing controls to be applied only during specific portions of the denoising process. This is typically managed within the `PipelineUnit` or `MultiControlNet` wrapper.

### Temporal Control Logic

The following pattern is used to filter active controls based on the current `progress`:

```python
# Logic found in pipeline execution
progress = (num_inference_steps - 1 - progress_id) / max(num_inference_steps - 1, 1)
if progress < controlnet_input.start or progress > controlnet_input.end:
    continue  # Skip this control at this timestep
```

**Sources:** [diffsynth/pipelines/flux_image.py:41-54](), [diffsynth/pipelines/qwen_image.py:216-224]()

---

## Summary

DiffSynth-Studio provides a comprehensive suite of control mechanisms organized through the `PipelineUnit` architecture. For more details on each specific implementation, refer to the child pages:

- For Spatial/ControlNet details: [ControlNet System](#20.1)
- For Region/EliGen details: [Entity-Level Control (EliGen)](#20.2)
- For Reference/IP-Adapter details: [IP-Adapter and Style Transfer](#20.3)

**Sources:** [diffsynth/pipelines/qwen_image.py](), [diffsynth/pipelines/flux_image.py](), [diffsynth/models/flux_controlnet.py](), [diffsynth/models/flux_value_control.py]()

---

