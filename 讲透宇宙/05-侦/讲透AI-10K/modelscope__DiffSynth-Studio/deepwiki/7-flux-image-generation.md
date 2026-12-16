<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 7 FLUX Image Generation · fetched 2026-11-19 -->

# FLUX Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/anima_dit.py](diffsynth/models/anima_dit.py)
- [diffsynth/models/flux2_dit.py](diffsynth/models/flux2_dit.py)
- [diffsynth/models/flux_dit.py](diffsynth/models/flux_dit.py)
- [diffsynth/pipelines/anima_image.py](diffsynth/pipelines/anima_image.py)
- [diffsynth/pipelines/flux2_image.py](diffsynth/pipelines/flux2_image.py)
- [diffsynth/pipelines/flux_image.py](diffsynth/pipelines/flux_image.py)
- [diffsynth/pipelines/mova_audio_video.py](diffsynth/pipelines/mova_audio_video.py)

</details>



This page provides an overview of the FLUX image generation model family supported by DiffSynth-Studio. FLUX models are state-of-the-art text-to-image diffusion models developed by Black Forest Labs, featuring a dual-transformer architecture and advanced conditioning mechanisms.

For detailed information on specific aspects of FLUX:
- Pipeline implementation details: see [FluxImagePipeline Architecture](#7.1)
- Model internal structure: see [FluxDiT Model Architecture](#7.2)
- Conditioning systems (ControlNet, IP-Adapter, etc.): see [FLUX Conditioning Mechanisms](#7.3)
- LLM-guided generation: see [Nexus-Gen Integration](#7.4)
- Training procedures: see [FLUX Training](#7.5)

For other image generation models, see [Qwen-Image Generation](#6), [FLUX.2 Image Generation](#8), and [Z-Image Generation](#9).

## Model Family Overview

DiffSynth-Studio supports multiple FLUX model variants and an extensive ecosystem of derived models. The FLUX.1 family includes the base model and specialized variants, while numerous community models extend FLUX with additional capabilities.

### FLUX.1 Model Lineage

```mermaid
graph TB
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["FLUX.1-Krea-dev<br/>Aesthetic photography"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["FLUX.1-Kontext-dev<br/>Multi-image context"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["Inpainting ControlNet<br/>alimama-creative"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["Union ControlNet<br/>InstantX"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["Upscaler ControlNet<br/>jasperai"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["IP-Adapter<br/>InstantX"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["InfiniteYou<br/>ByteDance<br/>Face preservation"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["EliGen<br/>DiffSynth-Studio<br/>Entity control"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["LoRA-Encoder<br/>DiffSynth-Studio"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["Flex.2-preview<br/>ostris<br/>Multi-modal control"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["Step1X-Edit<br/>stepfun-ai<br/>Image editing"]
    ["FLUX.1-dev<br/>black-forest-labs/FLUX.1-dev"] --> ["Nexus-GenV2<br/>DiffSynth-Studio<br/>LLM-guided"]
```

Sources: [diffsynth/pipelines/flux_image.py:86-104]()

## Key Capabilities

FLUX models in DiffSynth-Studio support the following capabilities:

| Capability | Description | Implementation |
|------------|-------------|----------------|
| Text-to-Image | Generate images from text prompts using dual text encoders (CLIP + T5) | `FluxTextEncoderClip`, `FluxTextEncoderT5` |
| Image-to-Image | Modify existing images with controlled denoising strength | `FluxVAEEncoder` with `denoising_strength` parameter |
| Multi-resolution | Generate images at arbitrary resolutions | `height_division_factor=16`, `width_division_factor=16` |
| ControlNet | Spatial conditioning with multiple ControlNet models | `MultiControlNet` wrapper |
| IP-Adapter | Image-prompt conditioning via K/V injection | `interact_with_ipadapter` in `FluxDiT` |
| Entity Control | Region-specific prompt binding with attention masking | `FluxImageUnit_EntityControl` |
| Face Preservation | Maintain identity with InfiniteYou | `FluxImageUnit_InfiniteYou` |
| Value Control | Camera motion and continuous parameter conditioning | `MultiValueEncoder` |
| LoRA Support | Load and merge LoRA weights | `FluxLoRALoader` |
| LLM-Guided Gen | Use Qwen2.5-VL for understanding and editing | `Nexus-GenV2` integration |
| TeaCache | Inference acceleration via cached computations | `FluxImageUnit_TeaCache` |
| VRAM Management | Layer-level disk/CPU offload for low-memory GPUs | `AutoWrappedLinear` and `ModelConfig` |

Sources: [diffsynth/pipelines/flux_image.py:57-108](), [diffsynth/models/flux_dit.py:6-11](), [diffsynth/pipelines/flux_image.py:19-21]()

## Pipeline Architecture

The `FluxImagePipeline` orchestrates the complete image generation process through a modular unit-based architecture consisting of over 70 pipeline units in the internal runner.

### Pipeline Component Structure

```mermaid
graph TB
    subgraph "FluxImagePipeline_Space"
        ["FluxImagePipeline<br/>BasePipeline"] --> ["text_encoder_1<br/>FluxTextEncoderClip"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["text_encoder_2<br/>FluxTextEncoderT5"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["dit<br/>FluxDiT"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["vae_encoder<br/>FluxVAEEncoder"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["vae_decoder<br/>FluxVAEDecoder"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["controlnet<br/>MultiControlNet"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["value_controller<br/>MultiValueEncoder"]
        
        ["FluxImagePipeline<br/>BasePipeline"] --> ["FluxImageUnit_ShapeChecker"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["FluxImageUnit_NoiseInitializer"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["FluxImageUnit_PromptEmbedder"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["FluxImageUnit_IPAdapter"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["FluxImageUnit_NexusGen"]
        
        ["FluxImagePipeline<br/>BasePipeline"] --> ["model_fn_flux_image"]
        ["FluxImagePipeline<br/>BasePipeline"] --> ["FlowMatchScheduler"]
    end
```

Sources: [diffsynth/pipelines/flux_image.py:57-108]()

### Model Loading System

The `from_pretrained` factory method downloads and loads models according to `ModelConfig` specifications. Each config defines VRAM management parameters and file patterns for model discovery. It supports loading specialized encoders like `Step1xEditEmbedder` for editing tasks.

Sources: [diffsynth/pipelines/flux_image.py:120-175](), [diffsynth/pipelines/flux_image.py:20]()

## Core Components

### FluxDiT Architecture

The `FluxDiT` is a dual-stream transformer with joint and single transformer blocks. It processes latent representations through joint blocks followed by single blocks.

```mermaid
graph TB
    subgraph "FluxDiT_Code_Space"
        ["Latent Input<br/>B x 64 x H/8 x W/8"] --> ["FluxJointTransformerBlock<br/>Joint Attention A & B"]
        ["FluxJointTransformerBlock<br/>Joint Attention A & B"] --> ["FluxSingleTransformerBlock<br/>Single Attention"]
        
        ["RoPEEmbedding<br/>3D Position IDs"] --> ["FluxJointTransformerBlock<br/>Joint Attention A & B"]
        ["RoPEEmbedding<br/>3D Position IDs"] --> ["FluxSingleTransformerBlock<br/>Single Attention"]
        
        ["interact_with_ipadapter<br/>KV Injection"] --> ["FluxJointTransformerBlock<br/>Joint Attention A & B"]
        
        ["TimestepEmbeddings<br/>AdaLayerNorm"] --> ["FluxJointTransformerBlock<br/>Joint Attention A & B"]
        ["TimestepEmbeddings<br/>AdaLayerNorm"] --> ["FluxSingleTransformerBlock<br/>Single Attention"]
    end
```

Key architectural features:
- **Dual-stream processing**: `FluxJointTransformerBlock` processes both image and text tokens simultaneously [diffsynth/models/flux_dit.py:108-148]().
- **RoPE positional encoding**: `RoPEEmbedding` with 3D position information [diffsynth/models/flux_dit.py:14-42]().
- **Modulation**: `AdaLayerNorm` based conditional processing [diffsynth/models/flux_dit.py:111-112]().

Sources: [diffsynth/models/flux_dit.py:14-150]()

### Text Encoding Pipeline

FLUX uses a dual text encoder system combining CLIP (77 tokens) and T5 (configurable, typically 512 tokens).
- `FluxTextEncoderClip`: Primary CLIP-based encoder [diffsynth/pipelines/flux_image.py:67]().
- `FluxTextEncoderT5`: T5-XXL based encoder for complex prompt following [diffsynth/pipelines/flux_image.py:68]().

Sources: [diffsynth/pipelines/flux_image.py:65-68]()

## Advanced Features Overview

### Multi-ControlNet Support

The `MultiControlNet` wrapper allows simultaneous use of multiple ControlNet models with different processors and scales. Each ControlNet is processed independently via `process_single_controlnet` and their outputs are summed before injection into the DiT blocks.

Sources: [diffsynth/pipelines/flux_image.py:23-54]()

### VRAM Management

FLUX models support sophisticated VRAM management. With `AutoWrappedLinear`, the pipeline can manage memory at a granular level. The `enable_lora_merger` method specifically integrates LoRA parameters into these managed layers.

Sources: [diffsynth/pipelines/flux_image.py:21](), [diffsynth/pipelines/flux_image.py:109-118]()

### TeaCache Acceleration

`TeaCache` accelerates inference by skipping redundant DiT computations when the modulated input changes slowly. It is implemented as a specialized pipeline unit `FluxImageUnit_TeaCache`.

Sources: [diffsynth/pipelines/flux_image.py:99]()

## Related Documentation

- **[FluxImagePipeline Architecture](#7.1)**: Detailed pipeline implementation and unit system
- **[FluxDiT Model Architecture](#7.2)**: Internal transformer structure and attention mechanisms
- **[FLUX Conditioning Mechanisms](#7.3)**: ControlNet, IP-Adapter, EliGen, and other control systems
- **[Nexus-Gen Integration](#7.4)**: LLM-guided generation and editing using Nexus-GenV2
- **[FLUX Training](#7.5)**: Training module implementation and configuration

---

