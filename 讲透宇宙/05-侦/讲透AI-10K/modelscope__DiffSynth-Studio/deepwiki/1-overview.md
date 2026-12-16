<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [diffsynth/configs/model_configs.py](diffsynth/configs/model_configs.py)
- [diffsynth/configs/vram_management_module_maps.py](diffsynth/configs/vram_management_module_maps.py)
- [diffsynth/diffusion/flow_match.py](diffsynth/diffusion/flow_match.py)
- [diffsynth/models/ideogram4_dit.py](diffsynth/models/ideogram4_dit.py)
- [diffsynth/models/ideogram4_vae.py](diffsynth/models/ideogram4_vae.py)
- [diffsynth/models/qwen_image_dit.py](diffsynth/models/qwen_image_dit.py)
- [diffsynth/pipelines/ideogram4.py](diffsynth/pipelines/ideogram4.py)
- [diffsynth/pipelines/qwen_image.py](diffsynth/pipelines/qwen_image.py)
- [diffsynth/utils/ses/README.md](diffsynth/utils/ses/README.md)
- [diffsynth/utils/ses/__init__.py](diffsynth/utils/ses/__init__.py)
- [diffsynth/utils/ses/ses.py](diffsynth/utils/ses/ses.py)
- [diffsynth/utils/state_dict_converters/anima_dit.py](diffsynth/utils/state_dict_converters/anima_dit.py)
- [docs/en/Model_Details/Anima.md](docs/en/Model_Details/Anima.md)
- [docs/en/Model_Details/Ideogram-4.md](docs/en/Model_Details/Ideogram-4.md)
- [docs/en/README.md](docs/en/README.md)
- [docs/en/Research_Tutorial/inference_time_scaling.ipynb](docs/en/Research_Tutorial/inference_time_scaling.ipynb)
- [docs/en/Research_Tutorial/inference_time_scaling.md](docs/en/Research_Tutorial/inference_time_scaling.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/Model_Details/Anima.md](docs/zh/Model_Details/Anima.md)
- [docs/zh/Model_Details/Ideogram-4.md](docs/zh/Model_Details/Ideogram-4.md)
- [docs/zh/README.md](docs/zh/README.md)
- [docs/zh/index.rst](docs/zh/index.rst)
- [examples/flux/README.md](examples/flux/README.md)
- [examples/ideogram4/model_inference/ideogram-4-fp8.py](examples/ideogram4/model_inference/ideogram-4-fp8.py)
- [examples/qwen_image/README.md](examples/qwen_image/README.md)

</details>



## Purpose and Scope

DiffSynth-Studio is an open-source diffusion model engine developed for aggressive technical exploration and research in generative AI. Developed and maintained by the [ModelScope Community](https://www.modelscope.cn/), this framework provides comprehensive infrastructure for running and training state-of-the-art image, video, and music generation models with advanced memory management and flexible training capabilities.

**Scope of this documentation**: This Overview page introduces the entire DiffSynth-Studio system, its architecture, supported model families, and key capabilities. For detailed information on specific topics:
- Installation and environment setup: see **Installation and Setup**
- Core architectural patterns: see **Core Architecture**
- VRAM optimization strategies: see **VRAM Management and Optimization**
- Model-specific details: see sections for **Qwen-Image**, **FLUX**, **Z-Image**, **Anima**, **LTX-2**, **WAN Video**, **MOVA**, **ERNIE-Image**, **JoyAI-Image**, **HiDream-O1**, **Ideogram 4**, **Krea-2**, and **ACE-Step**
- Training procedures: see **Training Framework**

**Sources**: [README.md:13-29](), [README_zh.md:13-29]()

## Relationship to DiffSynth-Engine

DiffSynth comprises two complementary projects:

| Project | Focus | Target Audience | Characteristics |
|---------|-------|----------------|-----------------|
| **DiffSynth-Studio** | Technical exploration | Academia & Research | Cutting-edge models, experimental features, rapid iteration |
| **DiffSynth-Engine** | Stable deployment | Industry & Production | Higher computational performance, stable features, optimized inference |

DiffSynth-Studio serves as the innovation incubator where new techniques are developed and validated before being integrated into production-ready DiffSynth-Engine. Both projects serve as core engines for the ModelScope AIGC ecosystem.

**Sources**: [README.md:17-24](), [README_zh.md:17-24]()

## System Architecture Overview

### Code Organization

```mermaid
graph TB
    subgraph "Repository Root"
        diffsynth["diffsynth/"]
        examples["examples/"]
        docs["docs/"]
    end
    
    subgraph "diffsynth/ Package"
        pipelines["pipelines/<br/>Pipeline implementations"]
        models["models/<br/>Model architectures"]
        training_mod["training/<br/>Training modules"]
        utils["utils/<br/>Utilities & data"]
        schedulers["schedulers/<br/>Noise schedulers"]
        dataset["dataset/<br/>Data loading"]
        core["core/<br/>Core primitives"]
    end
    
    subgraph "Pipeline Modules"
        qwen_pipe["qwen_image.py<br/>QwenImagePipeline"]
        flux_pipe["flux_image.py<br/>FluxImagePipeline"]
        wan_pipe["wan_video.py<br/>WanVideoPipeline"]
        ltx_pipe["ltx2_audio_video.py<br/>LTX2AudioVideoPipeline"]
        ideo_pipe["ideogram4.py<br/>Ideogram4Pipeline"]
        ace_pipe["ace_step.py<br/>AceStepPipeline"]
    end
    
    subgraph "Model Components"
        dit_models["DiT Models<br/>QwenImageDiT, FluxDiT, WanModel, LTXModel, Ideogram4DiT"]
        vae_models["VAE Models<br/>WanVideoVAE, LTX2VideoVAE, Ideogram4VAE"]
        encoders["Encoders<br/>WanTextEncoder, LTX2TextEncoder, QwenImageTextEncoder"]
    end
    
    subgraph "Training Infrastructure"
        train_module["training_module.py<br/>DiffusionTrainingModule"]
        unified_dataset["unified_dataset.py<br/>UnifiedDataset"]
        loss_functions["loss.py<br/>FlowMatchSFTLoss"]
    end
    
    diffsynth --> pipelines
    diffsynth --> models
    diffsynth --> training_mod
    diffsynth --> utils
    diffsynth --> schedulers
    diffsynth --> dataset
    diffsynth --> core
    
    pipelines --> qwen_pipe
    pipelines --> flux_pipe
    pipelines --> wan_pipe
    pipelines --> ltx_pipe
    pipelines --> ideo_pipe
    pipelines --> ace_pipe
    
    models --> dit_models
    models --> vae_models
    models --> encoders
    
    training_mod --> train_module
    training_mod --> unified_dataset
    training_mod --> loss_functions
```

**Diagram 1**: Repository structure mapping natural language concepts to actual code modules and classes.

**Sources**: [diffsynth/pipelines/qwen_image.py:24-60](), [diffsynth/pipelines/ideogram4.py:12-40](), [docs/en/index.rst:4-91](), [README.md:37-53]()

### Pipeline Factory Pattern

```mermaid
graph LR
    subgraph "User Code"
        user["User Script"]
        config["ModelConfig objects"]
    end
    
    subgraph "Pipeline Factory"
        from_pretrained["Pipeline.from_pretrained()"]
        model_pool["model_pool<br/>ModelPool.fetch_model()"]
    end
    
    subgraph "Model Loading"
        download["download_and_load_models()"]
        state_dict["State Dict Loading"]
        converter["State Dict Converters"]
    end
    
    subgraph "Execution"
        units["PipelineUnit chain"]
        model_fn["model_fn()<br/>Core iteration"]
        scheduler["FlowMatchScheduler"]
        vram_mgr["VRAM Manager"]
    end
    
    user --> config
    config --> from_pretrained
    from_pretrained --> model_pool
    model_pool --> download
    download --> state_dict
    state_dict --> converter
    
    from_pretrained --> units
    from_pretrained --> model_fn
    from_pretrained --> scheduler
    
    model_fn --> vram_mgr
```

**Diagram 2**: The factory pattern used by all pipelines showing key code entry points.

**Sources**: [diffsynth/pipelines/qwen_image.py:63-96](), [diffsynth/pipelines/ideogram4.py:42-75](), [diffsynth/configs/model_configs.py:1-130]()

## Supported Model Families

DiffSynth-Studio provides unified support for multiple state-of-the-art model families across image, video, and audio:

### Image Generation Models

| Family | Base Models | Key Features | Pipeline Class |
|--------|-------------|--------------|----------------|
| **Qwen-Image** | Qwen-Image, Edit-2511, EliGen | Entity control, layered separation, IC-Edit LoRA | `QwenImagePipeline` |
| **FLUX.1** | FLUX.1-dev, FLUX.1-schnell | Dual-stream transformer, extensive ControlNet support | `FluxImagePipeline` |
| **FLUX.2** | FLUX.2-klein-4B/9B | Spectral Evolution Search (SES) optimization | `Flux2ImagePipeline` |
| **Z-Image** | Z-Image, Z-Image-Turbo | Image-to-Latent (i2L) support, Omni mode | `ZImagePipeline` |
| **Ideogram 4** | Ideogram 4 | Flow-matching, JSON-structured prompts, FP8 support | `Ideogram4Pipeline` |
| **HiDream-O1** | HiDream-O1-Image | Unified Pixel-Level Transformer (UiT) | `HiDreamO1ImagePipeline` |
| **Krea-2** | Krea-2 | Real-time generation, SingleStreamDiT backbone | `Krea2Pipeline` |
| **ERNIE-Image**| ERNIE-Image | 8B parameter single-stream attention model | `ErnieImagePipeline` |
| **JoyAI-Image**| JoyAI-Image | Instruction-guided image editing | `JoyAIImagePipeline` |

**Sources**: [README.md:37-61](), [diffsynth/pipelines/qwen_image.py:24-57](), [diffsynth/pipelines/ideogram4.py:12-40](), [diffsynth/configs/model_configs.py:1-81]()

### Video, Audio, and Music Generation Models

| Series | Models | Capabilities | Pipeline Class |
|--------|--------|--------------|----------------|
| **Wan 2.1/2.2** | T2V, I2V, S2V, VACE | Text/Image/Speech-to-video, motion control (MOT) | `WanVideoPipeline` |
| **LTX-2** | LTX-2.3 | Joint audio-video, Retake system, IC-LoRA | `LTX2AudioVideoPipeline` |
| **MOVA** | MOVA-720p/360p | Dual-tower DiT, image-to-audio-video | `MovaAudioVideoPipeline` |
| **ACE-Step** | ACE-Step-1.5 | Text-to-music, cover, and repaint tasks | `AceStepPipeline` |

**Sources**: [README.md:35-45](), [README_zh.md:72-83](), [diffsynth/configs/model_configs.py:83-130]()

## Core Capabilities

### 1. Advanced VRAM Management
DiffSynth-Studio implements a sophisticated VRAM management system allowing high-parameter models to run on consumer hardware. It uses a multi-stage state machine and automated module wrapping.

**Key Features**:
- **Layer-level Disk Offload**: Moves model weights layer-by-layer between CPU/Disk and GPU to reduce VRAM usage during training and inference.
- **Auto-Wrapped Modules**: Uses classes like `AutoWrappedLinear` and `AutoWrappedModule` to handle memory states.
- **Dtype Configuration**: Support for FP8, BF16, and quantized states.

**Sources**: [diffsynth/configs/vram_management_module_maps.py:1-100](), [README.md:50-51](), [README_zh.md:50-51]()

### 2. Unified Training Framework
The framework supports diverse training paradigms across all supported model families.

- **Image-to-LoRA V2**: Compresses hours of training into a single model inference step for style LoRAs.
- **Offload Training**: Enables LoRA training of large models on consumer-grade GPUs by moving weights between CPU and GPU.
- **FP8 Training**: Enables low-precision training for non-trainable components.
- **Diffusion Templates**: A plugin framework that lowers the barrier to training controllable generative models.

**Sources**: [README.md:41-44, 50-51, 54-61](), [README_zh.md:41-44, 50-51, 54-61]()

### 3. Joint Audio-Video and Music Generation
Flagship capabilities include joint generation pipelines:
- **LTX-2 Retake System**: Selective regeneration of video or audio regions.
- **ACE-Step Music**: Specialized for text-to-music generation with task variants like `vocals2music`.

**Sources**: [README.md:39-40, 74-75](), [README_zh.md:39-40, 74-75]()

### 4. Specialized Control and Metrics
- **EliGen (Entity Control)**: Partitioned layout control for Qwen-Image.
- **Spectral Evolution Search (SES)**: Wavelet decomposition-based inference optimization for FLUX.2.
- **Image Quality Metrics**: Support for evaluation models including FID, CLIP, Aesthetic, PickScore, ImageReward, HPSv2, and HPSv3.

**Sources**: [README.md:48-49](), [diffsynth/pipelines/qwen_image.py:55](), [diffsynth/utils/ses/ses.py:1-20]()

## Model Component Architecture

```mermaid
graph TB
    subgraph "Diffusion Transformers (DiT)"
        qwen_dit["QwenImageDiT<br/>QwenEmbedRope"]
        flux_dit["FluxDiT<br/>Joint/Single blocks"]
        wan_dit["WanModel<br/>3D RoPE, DiTBlock"]
        ideo_dit["Ideogram4DiT<br/>MRoPE"]
        ace_dit["AceStepDiTModel"]
    end
    
    subgraph "Conditioning & Encoders"
        text_enc["Text Encoders<br/>T5, Gemma, Qwen2, WanTextEncoder"]
        img_enc["Image Encoders<br/>CLIP, SigLIP2, DINOv3"]
        aud_enc["Audio Encoders<br/>LTX2AudioEncoder, DacVAE"]
    end
    
    subgraph "VAE Backend"
        vvae["Video VAE<br/>WanVideoVAE, LTX2VideoVAE"]
        ivae["Image VAE<br/>QwenImageVAE, Ideogram4VAE"]
        avae["Audio VAE<br/>LTX2AudioVAE, AceStepVAE"]
    end
    
    qwen_dit --> text_enc
    qwen_dit --> img_enc
    qwen_dit --> ivae
    
    ideo_dit --> text_enc
    ideo_dit --> ivae
    
    wan_dit --> text_enc
    wan_dit --> vvae
```

**Diagram 3**: Model component interaction and class relationships.

**Sources**: [diffsynth/pipelines/qwen_image.py:15-21](), [diffsynth/models/qwen_image_dit.py:14-60](), [diffsynth/pipelines/ideogram4.py:12-25](), [diffsynth/configs/model_configs.py:1-130]()

## Project Status

**Development Team**: Primarily maintained by **Artiprocher** and **mi804** within the ModelScope Community.
**Version**: Currently at 2.0+, featuring major upgrades in VRAM management, training infrastructure, and support for the latest DiT architectures like WAN, LTX-2, and Ideogram 4.

**Sources**: [README.md:31-35](), [README_zh.md:31-35]()

---

