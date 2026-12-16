<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 5 Model Architectures & Generation Backends · fetched 2026-11-19 -->

# Model Architectures & Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx](docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx)
- [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx](docs/src/content/docs/configuration/Optimization/fp8-storage.mdx)
- [invokeai/app/invocations/sd3/sd3_model_loader.py](invokeai/app/invocations/sd3/sd3_model_loader.py)
- [invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py](invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py)
- [invokeai/backend/architectures/facets/default_settings.py](invokeai/backend/architectures/facets/default_settings.py)
- [invokeai/backend/clip/clip_text_encoder.py](invokeai/backend/clip/clip_text_encoder.py)
- [invokeai/backend/quantization/fp8_scaled.py](invokeai/backend/quantization/fp8_scaled.py)
- [tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py](tests/backend/model_manager/load/test_scaled_fp8_fold_axis.py)
- [tests/backend/quantization/test_fp8_scaled.py](tests/backend/quantization/test_fp8_scaled.py)

</details>



This page provides a high-level overview of the model architectures, quantization formats, and generation backends supported by InvokeAI. InvokeAI supports a wide array of generative media families—ranging from classic Stable Diffusion (SD 1.x, 2.x, SDXL) and SD3 to modern next-generation transformer models like FLUX.1/2/3, Qwen-Image, Z-Image, Anima, MOSS-Image, Wan, LTX-2, Krea-2, and Ideogram 4. 

For deep technical details, implementation specifics, and runtime configurations, please refer to the dedicated child pages linked below.

Sources: [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:1-42]()

---

## 5.1. Diffusion & Text Encoder Pipelines

Stable Diffusion and SD3 architectures rely on modular component pipelines where text encoders (CLIP, T5, Qwen), denoisers (UNet or DiT transformers), tokenizers, and variational autoencoders (VAE) interact during execution. InvokeAI provides specialized model loaders, such as `Sd3ModelLoaderInvocation`, to assemble these submodels into coherent graph execution blocks.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SD3LOADER["Sd3ModelLoaderInvocation<br/>(invokeai/app/invocations/sd3/sd3_model_loader.py:38)"]
        DIFFPIPE["StableDiffusionGeneratorPipeline<br/>(invokeai/backend/stable_diffusion/diffusers_pipeline.py:114)"]
        CLIPENC["clip_text_config / load_bundled_clip_tokenizer<br/>(invokeai/backend/clip/clip_text_encoder.py:27)"]
        VAESTATE["AutoencoderKL Estimators<br/>(invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py:52)"]
    end
    
    subgraph "Pipeline Flow"
        MODELS["Model Files / Diffusers Folder"] --> SD3LOADER
        SD3LOADER --> CLIPENC
        CLIPENC --> DIFFPIPE
        DIFFPIPE --> VAESTATE
    end
```
*Pipeline Component Assembly and Execution Flow*

For details on diffusion pipelines, denoise invocations, text encoder integration, VAE previews, and tiling utilities, see [Diffusion & Text Encoder Pipelines](#5.1).

Sources: [invokeai/app/invocations/sd3/sd3_model_loader.py:31-115](), [invokeai/backend/clip/clip_text_encoder.py:27-47]()

---

## 5.2. Next-Gen Image Families (FLUX, Qwen-Image, Z-Image, MOSS)

Next-generation image models replace traditional UNet architectures with high-capacity flow-matching or diffusion transformers (DiT). These include FLUX.1, FLUX.2, and FLUX.3, Qwen-Image / Qwen-Image-2.1, Z-Image, Anima, and MOSS-Image. These families benefit heavily from advanced precision management, including GGUF, NF4, SDNQ, and scaled FP8 storage options (`Fp8ScaledLayer` in `invokeai/backend/quantization/fp8_scaled.py`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        FP8SCALED["Fp8ScaledLayer<br/>(invokeai/backend/quantization/fp8_scaled.py:65)"]
        DEFAULTS["DefaultSettingsFacet<br/>(invokeai/backend/architectures/facets/default_settings.py:30)"]
        CALIBRATION["DecodeLines / PLANNABLE_BASES<br/>(invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py:52)"]
    end
    
    subgraph "Runtime Dispatch"
        MODELLOAD["Next-Gen Model Loader"] --> FP8SCALED
        FP8SCALED --> DEFAULTS
        DEFAULTS --> CALIBRATION
    end
```
*Next-Gen Model Quantization and Working Memory Calibration*

For loaders, runtime configurations, quantized variants, and VAE working memory calibration details, see [Next-Gen Image Families (FLUX, Qwen-Image, Z-Image, MOSS)](#5.2).

Sources: [invokeai/backend/quantization/fp8_scaled.py:1-76](), [invokeai/backend/architectures/facets/default_settings.py:30-81](), [invokeai/app/services/working_memory_calibration/working_memory_calibration_plan.py:52-106]()

---

## 5.3. Video Generation (Wan 2.2 and friends)

Video generation architectures like Wan 2.2 introduce temporal consistency layers, dual-expert Mixture of Experts (MoE) weight swapping, and specialized video denoise invocations. These models handle high-dimensional latent tensors and require careful VRAM budgeting and resolution constraints.

```mermaid
graph LR
    subgraph "Video Processing"
        CONFIG["Model Config & Defaults"] --> LOADER["Wan Model Loader"]
        LOADER --> MOE["Dual-Expert MoE Swapper"]
        MOE --> DENOISE["Video Denoise Invocation"]
        DENOISE --> WIDGET["Frontend Video Widget"]
    end
```
*Wan 2.2 Video Generation and MoE Pipeline*

For Wan model loaders, dual-expert MoE swapping, video denoise pipelines, ideal dimensions, and frontend video widgets, see [Video Generation (Wan 2.2 and friends)](#5.3).

Sources: [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:47-57](), [docs/src/content/docs/configuration/Optimization/fp8-storage.mdx:57-58]()

---

## 5.4. Conditioning & Controls

Advanced generation relies on multi-modal conditioning frameworks. InvokeAI unifies ControlNet, ControlNet-Union, IP-Adapter, FLUX Redux, regional guidance, HiDiffusion, DyPE, and PiD decodes into modular components that attach to base model forward passes.

```mermaid
graph TB
    subgraph "Conditioning Systems"
        CN["ControlNet / Union"]
        IPA["IP-Adapter & Redux"]
        RG["Regional Guidance"]
        HIDIF["HiDiffusion / DyPE"]
    end
    
    subgraph "Pipeline Integration"
        ATTN["Custom Attention Processor"]
        UNET["Base Denoiser / Transformer"]
    end
    
    CN --> ATTN
    IPA --> ATTN
    RG --> ATTN
    HIDIF --> UNET
    ATTN --> UNET
```
*Conditioning and Control Integration*

For ControlNet-Union, IP-Adapter, regional guidance, HiDiffusion, and DyPE/PiD decode implementations, see [Conditioning & Controls](#5.4).

Sources: [docs/src/content/docs/Users Guide/03.Models/02.model-families.mdx:58-65]()

---

