<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/diffusers · page 3 Stable Diffusion Pipelines · fetched 2026-11-19 -->

# Stable Diffusion Pipelines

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
- [docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md](docs/source/en/api/pipelines/stable_diffusion/stable_diffusion_2.md)

</details>



This page provides an overview of the Stable Diffusion pipeline family in the `diffusers` library. As a parent page, it introduces the high-level architecture and task-specific variants, linking to child pages for deep technical details.

Sources:
[docs/source/en/api/pipelines/stable_diffusion/overview.md:13-23]()

---

## Overview of the Stable Diffusion Family

The Stable Diffusion pipeline family includes text-to-image, image-to-image, inpainting, and guided generation pipelines built around latent diffusion models. These pipelines share core neural components—such as the VAE, text encoders, and UNet/Transformer backbones—managed by flexible loader and utility mixins.

For details on the base architecture and shared inference flow, see [Base Pipeline Architecture](#3.1).

Sources:
[docs/source/en/api/pipelines/stable_diffusion/overview.md:13-23]()

### Pipeline Architecture Overview

```mermaid
graph TB
    subgraph "Base Classes"
        DiffusionPipeline["DiffusionPipeline<br/>(pipeline_utils.py)"]
        StableDiffusionMixin["StableDiffusionMixin<br/>(pipeline_utils.py)"]
    end
    
    subgraph "Core SD Pipelines"
        StableDiffusionPipeline["StableDiffusionPipeline<br/>pipeline_stable_diffusion.py"]
        StableDiffusionImg2ImgPipeline["StableDiffusionImg2ImgPipeline<br/>pipeline_stable_diffusion_img2img.py"]
        StableDiffusionInpaintPipeline["StableDiffusionInpaintPipeline<br/>pipeline_stable_diffusion_inpaint.py"]
    end
    
    DiffusionPipeline --> StableDiffusionMixin
    StableDiffusionMixin --> StableDiffusionPipeline
    StableDiffusionMixin --> StableDiffusionImg2ImgPipeline
    StableDiffusionMixin --> StableDiffusionInpaintPipeline
```

Sources:
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161]()

---

## Sub-Topics and Child Page Links

- **Base Pipeline Architecture**: Common SD architecture including VAE, UNet, text encoder, scheduler, and inference flow. For details, see [Base Pipeline Architecture](#3.1).
- **Text-to-Image Pipeline**: `StableDiffusionPipeline`, prompt encoding, and classifier-free guidance. For details, see [Text-to-Image Pipeline](#3.2).
- **Image-to-Image and Inpainting**: img2img strength, latent encoding, and inpainting mask handling. For details, see [Image-to-Image and Inpainting](#3.3).
- **Stable Diffusion XL Pipelines**: SDXL dual text encoders, refiner, and model variants. For details, see [Stable Diffusion XL Pipelines](#3.4).
- **ControlNet and Conditional Generation**: ControlNet, T2I-Adapter, and control guidance parameters. For details, see [ControlNet and Conditional Generation](#3.5).
- **Community and Specialized Pipelines**: Community-contributed pipelines in `examples/community`. For details, see [Community and Specialized Pipelines](#3.6).

Sources:
[docs/source/en/api/pipelines/stable_diffusion/overview.md:27-114]()

---

## Natural Language Space to Code Entity Space Mappings

### Diagram 1: Core Generation and Editing Pipelines

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_T2I["Text-to-Image Generation"]
        NL_I2I["Image-to-Image Translation"]
        NL_Inpaint["Inpainting and Masking"]
    end

    subgraph "Code Entity Space"
        SDP["StableDiffusionPipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py"]
        SDI2I["StableDiffusionImg2ImgPipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py"]
        SDInpaint["StableDiffusionInpaintPipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py"]
    end

    NL_T2I --> SDP
    NL_I2I --> SDI2I
    NL_Inpaint --> SDInpaint
```

Sources:
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py:154-161](),
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_img2img.py:182-189](),
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_inpaint.py:128-135]()

### Diagram 2: Conditional and Specialized Pipelines

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Control["Spatial Conditioning and ControlNet"]
        NL_Upscale["Super-Resolution Upscaling"]
    end

    subgraph "Code Entity Space"
        ControlNetPipe["StableDiffusionXLControlNetPipeline<br/>src/diffusers/pipelines/controlnet/pipeline_controlnet_sd_xl.py"]
        UpscalePipe["StableDiffusionUpscalePipeline<br/>src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py"]
    end

    NL_Control --> ControlNetPipe
    NL_Upscale --> UpscalePipe
```

Sources:
[docs/source/en/api/pipelines/controlnet_sdxl.md:37-41](),
[src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion_upscale.py:78-84]()

---

