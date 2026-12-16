<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/diffusers · page 8 Advanced Pipeline Systems · fetched 2026-11-19 -->

# Advanced Pipeline Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/en/api/models/autoencoderkl.md](docs/source/en/api/models/autoencoderkl.md)
- [docs/source/en/api/models/bria_transformer.md](docs/source/en/api/models/bria_transformer.md)
- [docs/source/en/api/models/ltx2_diffusion_decoder.md](docs/source/en/api/models/ltx2_diffusion_decoder.md)
- [docs/source/en/api/pipelines/bria_3_2.md](docs/source/en/api/pipelines/bria_3_2.md)
- [docs/source/en/api/pipelines/controlnet_sdxl.md](docs/source/en/api/pipelines/controlnet_sdxl.md)
- [docs/source/en/api/pipelines/cosmos3.md](docs/source/en/api/pipelines/cosmos3.md)
- [docs/source/en/api/pipelines/flux3.md](docs/source/en/api/pipelines/flux3.md)
- [docs/source/en/api/pipelines/minimax_h3_image.md](docs/source/en/api/pipelines/minimax_h3_image.md)
- [docs/source/en/api/pipelines/prx.md](docs/source/en/api/pipelines/prx.md)
- [docs/source/en/api/pipelines/sana_video.md](docs/source/en/api/pipelines/sana_video.md)
- [docs/source/en/api/pipelines/stable_diffusion/overview.md](docs/source/en/api/pipelines/stable_diffusion/overview.md)
- [src/diffusers/modular_pipelines/cosmos/modular_pipeline.py](src/diffusers/modular_pipelines/cosmos/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline.py](src/diffusers/modular_pipelines/modular_pipeline.py)
- [src/diffusers/modular_pipelines/modular_pipeline_utils.py](src/diffusers/modular_pipelines/modular_pipeline_utils.py)
- [tests/modular_pipelines/test_conditional_pipeline_blocks.py](tests/modular_pipelines/test_conditional_pipeline_blocks.py)

</details>



Purpose and scope: This page provides a high-level overview of advanced pipeline systems, modern transformer and diffusion families, modular pipeline composition, advanced guidance strategies, and inference optimization frameworks in `diffusers`. For full technical details and implementation specifics, refer to the respective child pages.

---

## Flux Pipelines

The **Flux** pipelines leverage large-scale Rectified Flow Transformers, implementing the MMDiT (Multimodal Diffusion Transformer) architecture via the `FluxTransformer2DModel`. These pipelines support a rich variety of generation tasks including text-to-image, image-to-image, inpainting, conditional control, and special use cases:

- Core text-to-image pipeline employing dual text encoders (e.g., CLIP and T5).
- Variants for image modification such as `FluxImg2ImgPipeline`, `FluxInpaintPipeline`, and a focused `FluxFillPipeline`.
- Conditional generation through specialized control mechanisms: `FluxControlNetPipeline` for external spatial conditioning, integrated `FluxControlPipeline`, and combined control-inpainting/image-to-image pipelines.
- Contextual and prior-conditioning variants like `FluxKontextPipeline` and `FluxPriorReduxPipeline`, providing enhanced compositional control, alongside newer Flux2 and Flux3 variants (e.g. `Flux3Transformer2DModel`) [docs/source/en/api/pipelines/flux3.md:17-40]().

For full details, see [Flux Pipelines](#8.1).

Sources: [src/diffusers/pipelines/flux/pipeline_flux.py:146-171](), [src/diffusers/pipelines/flux/pipeline_flux_img2img.py:169-172](), [src/diffusers/pipelines/flux/pipeline_flux_fill.py:168-174](), [src/diffusers/pipelines/flux/pipeline_flux_controlnet.py:180-182](), [src/diffusers/pipelines/flux/pipeline_flux_control.py:159-162](), [src/diffusers/pipelines/flux/pipeline_flux_kontext.py:188-190](), [src/diffusers/pipelines/flux/pipeline_flux_prior_redux.py:118-120](), [docs/source/en/api/pipelines/flux3.md:17-40]()

---

## Stable Diffusion 3 and DiT Pipelines

The Stable Diffusion 3 (SD3) pipelines incorporate a triple text encoder setup with the MMDiT architecture, enabling richer multimodal latent representations. This family includes the flagship SD3 pipelines plus a variety of Diffusion Transformer (DiT) based models such as AuraFlow, PixArt-alpha, Sana, Lumina, Qwen-Image, Z-Image, Bria, PRX, and others [docs/source/en/api/pipelines/bria_3_2.md:13-25]().

This collection focuses on transformer-based denoising backends with advanced cross-attention and conditioning mechanisms, unified under the SD3 and DiT architectural framework.

For comprehensive documentation, see [Stable Diffusion 3 and DiT Pipelines](#8.2).

Sources: [src/diffusers/models/transformers/transformer_cosmos.py:1-173](), [src/diffusers/pipelines/cosmos/__init__.py:25-59](), [docs/source/en/api/pipelines/bria_3_2.md:13-25]()

---

## Video and Audio Generation Pipelines

Video and audio generation models in the library deploy spatio-temporal architectures, 3D causal transformers, and unified world foundation models to enable text-to-video, image-to-video, audio-visual, and video-to-world synthesis. Supported frameworks include:

- **AnimateDiff** and **Stable Video Diffusion (SVD)**, targeting high-quality frame-coherent generation using spatio-temporal UNets.
- Transformer-based systems like **CogVideoX**, **HunyuanVideo**, the **Wan** model family, **LTX/LTX2** [docs/source/en/api/models/ltx2_diffusion_decoder.md:14-25](), **Cosmos/Cosmos3** [docs/source/en/api/pipelines/cosmos3.md:15-38](), **Sana-Video** [docs/source/en/api/pipelines/sana_video.md:22-28](), and audio generation pipelines.
- Modularized pipelines such as `WanModularPipeline` and `Wan22ModularPipeline` [src/diffusers/modular_pipelines/modular_pipeline.py:144-152]() exemplify the shift towards modular design in video pipelines.

For a detailed walkthrough, see [Video and Audio Generation Pipelines](#8.3).

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:89-152](), [src/diffusers/pipelines/cosmos/pipeline_cosmos2_5_predict.py:1-138](), [src/diffusers/pipelines/cosmos/pipeline_cosmos2_5_transfer.py:1-130](), [docs/source/en/api/pipelines/cosmos3.md:15-38](), [docs/source/en/api/models/ltx2_diffusion_decoder.md:14-25](), [docs/source/en/api/pipelines/sana_video.md:22-28]()

---

## Modular Pipeline System

The **Modular Pipeline System** introduces an experimental architecture that breaks down pipelines into reusable and composable blocks (`PipelineBlocks`) rather than monolithic scripts. This system manages component loading through `ComponentsManager`, maintains pipeline state using `BlockState`, and orchestrates execution flow via `ModularPipeline` [src/diffusers/modular_pipelines/modular_pipeline.py:52-72]().

### Code Entity Mapping: Modular Pipeline System
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Modular Pipeline"]
        B["Component Management"]
        C["Execution State"]
    end

    subgraph "Code Entity Space"
        A --- D["ModularPipeline"]
        D --- E["ModularPipelineBlocks"]
        B --- F["ComponentsManager"]
        C --- G["BlockState"]
    end

    E --> H["SequentialPipelineBlocks"]
    E --> I["ConditionalPipelineBlocks"]
    E --> J["LoopSequentialPipelineBlocks"]
    G --> K["values: dict"]
    G --> L["kwargs_mapping: dict"]
```

This modular system encourages extensibility and easier pipeline customization for advanced models like MiniMax-H3-Image [docs/source/en/api/pipelines/minimax_h3_image.md:12-28]().

For full architectural details, see [Modular Pipeline System](#8.4).

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:52-164](), [src/diffusers/modular_pipelines/modular_pipeline_utils.py:60-91](), [docs/source/en/api/pipelines/minimax_h3_image.md:12-28]()

---

## Guidance Techniques

Guidance in `diffusers` has evolved beyond classic Classifier-Free Guidance (CFG) and now includes several advanced algorithms implemented as modular "guider" objects. The guidance framework supports:

- Standard Classifier-Free Guidance as a base.
- Advanced guidance algorithms such as Perturbed Attention Guidance (PAG), Skip Layer Guidance (SLG), and specialized guider pipelines integrated into modern transformer architectures.
- These guiders can be composed or swapped to fine-tune generation steering without rewriting pipeline logic.

This approach enables flexible and powerful control over model outputs and sampling dynamics.

For detailed information, see [Guidance Techniques](#8.5).

Sources: [src/diffusers/pipelines/flux/pipeline_flux.py:40-80](), [src/diffusers/pipelines/flux/pipeline_flux_controlnet.py:70-90]()

---

## Inference Optimization Hooks and Caching

To enable efficient inference on large models, the library provides an extensible hooks system offering multiple caching and optimization strategies:

- **Caching hooks** such as `FasterCache`, `FirstBlockCache`, `MagCache`, `SeaCache`, `TextKVCache`, and `TaylorSeer` reduce redundant computations.
- **Memory optimizations** including group offloading, disk offloading, and layerwise mixed precision casting.
- **Compute shortcuts** like `PyramidAttentionBroadcast` improve attention mechanism efficiency.

### Code Entity Mapping: Inference Optimization Hooks
```mermaid
graph LR
    subgraph "Optimization Strategies"
        Cache["Caching Mechanisms"]
        Memory["Memory Management"]
        Compute["Compute Shortcuts"]
    end

    subgraph "Implementation Entities"
        Cache --> FC["FasterCache"]
        Cache --> FBC["FirstBlockCache"]
        Cache --> MC["MagCache"]
        Cache --> TSC["TaylorSeer"]
        Memory --> GO["group_offloading"]
        Compute --> PAB["PyramidAttentionBroadcast"]
    end
```

These hooks transparently boost inference throughput and reduce VRAM footprint without modifying pipeline APIs.

For implementation details, see [Inference Optimization Hooks and Caching](#8.6).

Sources: [src/diffusers/modular_pipelines/modular_pipeline.py:1-60]()

---

## Legacy and Multi-Stage Pipelines

A collection of legacy and multi-stage pipelines remains supported to facilitate transitions and cater to specialized domains:

- Kandinsky prior and decoder pipelines chain multiple stages for image synthesis.
- DeepFloyd IF cascades employ multi-model superresolution stages for ultra-high quality.
- Latent Consistency Models (LCM) enhance training and sampling consistency.
- unCLIP and deprecated or legacy pipeline families preserve backward compatibility.

These pipelines preserve important research milestones and specialized utilities.

For details, see [Legacy and Multi-Stage Pipelines](#8.7).

Sources: [src/diffusers/pipelines/flux/pipeline_flux.py:146-171]()

---

## Summary Table of Advanced Systems

| System                         | Key Classes / Concepts                                  | Purpose / Highlights                                                |
|-------------------------------|--------------------------------------------------------|--------------------------------------------------------------------|
| **Flux Pipelines**             | `FluxTransformer2DModel`, `FluxPipeline`, variants    | Rectified flow transformers for multi-task, controlled generation |
| **Stable Diffusion 3 & DiT**  | SD3 pipelines, MMDiT architecture, triple encoders     | Multimodal transformer latent denoisers                            |
| **Video & Audio Pipelines**    | `WanModularPipeline`, `AnimateDiff`, `Cosmos3OmniPipeline` | Spatio-temporal and 3D transformer video/audio synthesis        |
| **Modular Pipeline System**   | `ModularPipeline`, `ComponentsManager`, `BlockState`   | Pipeline component reuse and composable execution                   |
| **Guidance Techniques**        | `ClassifierFreeGuidance`, PAG, SLG                      | Modular, advanced guidance algorithms for generation steering     |
| **Inference Optimization Hooks**| `FasterCache`, `FirstBlockCache`, `group_offloading` | Memory and speed optimizations during inference                     |
| **Legacy & Multi-Stage**       | Kandinsky, DeepFloyd IF cascades, unCLIP, LCM          | Specialized and legacy pipeline families                           |

---

This page outlines the landscape of advanced pipeline systems in `diffusers`, bridging state-of-the-art model architectures with flexible, reusable components and efficient optimized inference. Explore detailed child pages for comprehensive technical information.

# References

- `src/diffusers/pipelines/flux/pipeline_flux.py:40-171`
- `src/diffusers/pipelines/flux/pipeline_flux_img2img.py:169-172`
- `src/diffusers/pipelines/flux/pipeline_flux_fill.py:168-174`
- `src/diffusers/pipelines/flux/pipeline_flux_controlnet.py:70-182`
- `src/diffusers/pipelines/flux/pipeline_flux_control.py:159-162`
- `src/diffusers/pipelines/flux/pipeline_flux_kontext.py:188-190`
- `src/diffusers/pipelines/flux/pipeline_flux_prior_redux.py:118-120`
- `src/diffusers/models/transformers/transformer_cosmos.py:1-173`
- `src/diffusers/pipelines/cosmos/__init__.py:25-59`
- `src/diffusers/modular_pipelines/modular_pipeline.py:14-164`
- `src/diffusers/modular_pipelines/modular_pipeline_utils.py:60-91`
- `docs/source/en/api/pipelines/flux3.md:17-40`
- `docs/source/en/api/pipelines/cosmos3.md:15-38`
- `docs/source/en/api/pipelines/sana_video.md:22-28`
- `docs/source/en/api/models/ltx2_diffusion_decoder.md:14-25`
- `docs/source/en/api/pipelines/minimax_h3_image.md:12-28`
- `docs/source/en/api/pipelines/bria_3_2.md:13-25`

---

