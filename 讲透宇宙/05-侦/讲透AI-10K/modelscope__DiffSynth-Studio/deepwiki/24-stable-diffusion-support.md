<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 24 Stable Diffusion Support · fetched 2026-11-19 -->

# Stable Diffusion Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/diffusion/ddim_scheduler.py](diffsynth/diffusion/ddim_scheduler.py)
- [diffsynth/pipelines/stable_diffusion.py](diffsynth/pipelines/stable_diffusion.py)
- [diffsynth/pipelines/stable_diffusion_xl.py](diffsynth/pipelines/stable_diffusion_xl.py)
- [diffsynth/utils/lora/sdxl.py](diffsynth/utils/lora/sdxl.py)
- [diffsynth/utils/state_dict_converters/sdxl.py](diffsynth/utils/state_dict_converters/sdxl.py)
- [examples/stable_diffusion/model_training/train.py](examples/stable_diffusion/model_training/train.py)
- [examples/stable_diffusion_xl/model_training/lora/stable-diffusion-xl-base-1.0.sh](examples/stable_diffusion_xl/model_training/lora/stable-diffusion-xl-base-1.0.sh)
- [examples/stable_diffusion_xl/model_training/train.py](examples/stable_diffusion_xl/model_training/train.py)

</details>



DiffSynth-Studio provides comprehensive support for the legacy Stable Diffusion (SD) and Stable Diffusion XL (SDXL) model families. While the codebase has evolved to support modern architectures like FLUX and WAN, the SD and SDXL implementations serve as the foundation for the project's modular pipeline architecture and VRAM management systems.

## Overview of Pipelines

The support is primarily delivered through two specialized pipeline classes: `StableDiffusionPipeline` for SD 1.x/2.x models [diffsynth/pipelines/stable_diffusion.py:17]() and `StableDiffusionXLPipeline` for SDXL [diffsynth/pipelines/stable_diffusion_xl.py:32](). Both inherit from `BasePipeline`, utilizing the `PipelineUnit` system to modularize inference steps such as prompt embedding and noise initialization.

### System Architecture to Code Entity Mapping

The following diagram illustrates how high-level Stable Diffusion components map to specific code entities within the DiffSynth-Studio framework.

**Stable Diffusion Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SD_Pipe["Stable Diffusion Pipeline"]
        SDXL_Pipe["SDXL Pipeline"]
        UNet_Comp["UNet Denoiser"]
        CLIP_Comp["CLIP Text Encoder"]
        VAE_Comp["VAE Decoder"]
        DDIM_Sched["DDIM Scheduler"]
    end

    subgraph "Code Entity Space"
        SD_Class["StableDiffusionPipeline [diffsynth/pipelines/stable_diffusion.py:17]"]
        SDXL_Class["StableDiffusionXLPipeline [diffsynth/pipelines/stable_diffusion_xl.py:32]"]
        UNet_Model["UNet2DConditionModel [diffsynth/models/stable_diffusion_unet.py:13]"]
        SDXL_UNet["SDXLUNet2DConditionModel [diffsynth/models/stable_diffusion_xl_unet.py:13]"]
        CLIP_Model["SDTextEncoder [diffsynth/models/stable_diffusion_text_encoder.py:12]"]
        VAE_Model["StableDiffusionVAE [diffsynth/models/stable_diffusion_vae.py:15]"]
        DDIM_Class["DDIMScheduler [diffsynth/diffusion/ddim_scheduler.py:4]"]
    end

    SD_Pipe --> SD_Class
    SDXL_Pipe --> SDXL_Class
    UNet_Comp --> UNet_Model
    UNet_Comp --> SDXL_UNet
    CLIP_Comp --> CLIP_Model
    VAE_Comp --> VAE_Model
    DDIM_Sched --> DDIM_Class
```

Sources: [diffsynth/pipelines/stable_diffusion.py:17-17](), [diffsynth/pipelines/stable_diffusion_xl.py:32-32](), [diffsynth/diffusion/ddim_scheduler.py:4-4](), [diffsynth/pipelines/stable_diffusion_xl.py:12-15]()

## Pipeline Architecture and Inference

The pipelines utilize a sequence of `PipelineUnit` objects to prepare inputs before entering the main denoising loop. For instance, the `StableDiffusionPipeline` initializes with units like `SDUnit_PromptEmbedder` and `SDUnit_NoiseInitializer` [diffsynth/pipelines/stable_diffusion.py:31-36]().

### Core Components
*   **UNet Architecture**: SD uses a standard `UNet2DConditionModel` [diffsynth/pipelines/stable_diffusion.py:13](), while SDXL employs a larger `SDXLUNet2DConditionModel` [diffsynth/pipelines/stable_diffusion_xl.py:13]() which includes additional conditioning for image size and crop coordinates.
*   **Text Encoding**: SDXL utilizes dual text encoders: `SDTextEncoder` (CLIP ViT-L/14) and `SDXLTextEncoder2` (CLIP ViT-bigG/14) [diffsynth/pipelines/stable_diffusion_xl.py:40-41]().
*   **Scheduler**: Both pipelines default to the `DDIMScheduler` [diffsynth/diffusion/ddim_scheduler.py:4](), which supports both `epsilon` and `v_prediction` types [diffsynth/diffusion/ddim_scheduler.py:56-66]().

For detailed documentation on pipeline parameters, UNet blocks, and the dual-encoder architecture, see **[StableDiffusionPipeline and SDXL](#24.1)**.

Sources: [diffsynth/pipelines/stable_diffusion.py:17-38](), [diffsynth/pipelines/stable_diffusion_xl.py:32-55](), [diffsynth/diffusion/ddim_scheduler.py:4-21]()

## Training and LoRA Support

DiffSynth-Studio provides a unified training interface for Stable Diffusion models via the `DiffusionTrainingModule`. This module facilitates both full-parameter fine-tuning and Low-Rank Adaptation (LoRA). Specialized modules like `StableDiffusionTrainingModule` [examples/stable_diffusion/model_training/train.py:8]() and `StableDiffusionXLTrainingModule` [examples/stable_diffusion_xl/model_training/train.py:9]() wrap the pipelines for training tasks.

**Training Logic Flow**
```mermaid
graph LR
    subgraph "Training Module [examples/stable_diffusion_xl/model_training/train.py]"
        SDXL_TM["StableDiffusionXLTrainingModule"]
        FM_LOSS["FlowMatchSFTLoss"]
        DD_LOSS["DirectDistillLoss"]
    end

    subgraph "Pipeline Entities"
        SDXL_PIPE["StableDiffusionXLPipeline [diffsynth/pipelines/stable_diffusion_xl.py:32]"]
        UNIT_RUNNER["PipelineUnitRunner"]
    end

    SDXL_TM --> SDXL_PIPE
    SDXL_TM --> FM_LOSS
    SDXL_TM --> DD_LOSS
    SDXL_PIPE --> UNIT_RUNNER
```

### Key Training Features
*   **LoRA Integration**: The framework supports LoRA training for UNet components. SDXL uses `SdxlLoRAConverter` to align weights with open-source formats [diffsynth/utils/lora/sdxl.py:25]().
*   **VRAM Optimization**: Supports memory-efficient training through gradient checkpointing and model offloading configurations [examples/stable_diffusion_xl/model_training/train.py:44-45]().
*   **State Dict Management**: Includes extensive mapping dictionaries for converting between DiffSynth and external formats like Diffusers or SD-WebUI [diffsynth/utils/state_dict_converters/sdxl.py:1-66]().

For details on training scripts, dataset configuration, and LoRA hyperparameters, see **[Stable Diffusion Training](#24.2)**.

Sources: [examples/stable_diffusion/model_training/train.py:8-54](), [examples/stable_diffusion_xl/model_training/train.py:9-56](), [diffsynth/utils/lora/sdxl.py:25-66](), [diffsynth/utils/state_dict_converters/sdxl.py:1-66]()

---

