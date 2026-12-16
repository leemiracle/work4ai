<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/core/__init__.py](diffsynth/core/__init__.py)
- [diffsynth/core/gradient/gradient_checkpoint.py](diffsynth/core/gradient/gradient_checkpoint.py)
- [diffsynth/diffusion/base_pipeline.py](diffsynth/diffusion/base_pipeline.py)
- [diffsynth/diffusion/runner.py](diffsynth/diffusion/runner.py)
- [diffsynth/models/dinov3_image_encoder.py](diffsynth/models/dinov3_image_encoder.py)
- [diffsynth/models/longcat_video_dit.py](diffsynth/models/longcat_video_dit.py)
- [diffsynth/models/nexus_gen_ar_model.py](diffsynth/models/nexus_gen_ar_model.py)
- [diffsynth/models/siglip2_image_encoder.py](diffsynth/models/siglip2_image_encoder.py)
- [diffsynth/models/step1x_text_encoder.py](diffsynth/models/step1x_text_encoder.py)
- [diffsynth/models/z_image_dit.py](diffsynth/models/z_image_dit.py)
- [diffsynth/pipelines/z_image.py](diffsynth/pipelines/z_image.py)
- [diffsynth/utils/state_dict_converters/dino_v3.py](diffsynth/utils/state_dict_converters/dino_v3.py)
- [examples/qwen_image/model_training/special/low_vram_training/Qwen-Image-LoRA.sh](examples/qwen_image/model_training/special/low_vram_training/Qwen-Image-LoRA.sh)
- [examples/qwen_image/model_training/special/low_vram_training/deepspeed_zero3_cpuoffload.yaml](examples/qwen_image/model_training/special/low_vram_training/deepspeed_zero3_cpuoffload.yaml)
- [examples/qwen_image/model_training/special/low_vram_training/ds_z3_cpuoffload.json](examples/qwen_image/model_training/special/low_vram_training/ds_z3_cpuoffload.json)

</details>



This document describes the high-level system architecture of DiffSynth-Studio, including the foundational `BasePipeline` class, the `PipelineUnit` orchestration system, and the model component organization. For specific details on these subsystems, refer to the child pages linked in each section.

## System Overview

DiffSynth-Studio is structured as a unified framework supporting multiple model families (FLUX, WAN, Qwen-Image, Z-Image, LTX-2, etc.) built on a shared infrastructure. The architecture follows a modular design where complex inference flows are broken down into reusable "units" managed by a central pipeline.

### Core Architectural Patterns

The framework employs three key architectural patterns:

*   **Pipeline Abstraction**: All pipelines (e.g., `WanVideoPipeline`, `ZImagePipeline`, `Flux2ImagePipeline`) inherit from `BasePipeline` [diffsynth/diffusion/base_pipeline.py:62](). This provides a consistent interface for device management, VRAM optimization, and model loading.
*   **PipelineUnit Orchestration**: Instead of monolithic `__call__` methods, logic is encapsulated in `PipelineUnit` objects [diffsynth/diffusion/base_pipeline.py:15](). These units are executed by a `PipelineUnitRunner` [diffsynth/diffusion/base_pipeline.py:83](), allowing for highly composable and readable inference logic.
*   **Model Component Decoupling**: Pipelines compose multiple independent model components (Text Encoders, DiT/UNet, VAEs, Schedulers) managed by a `ModelPool` [diffsynth/diffusion/base_pipeline.py:9]().

Sources: [diffsynth/diffusion/base_pipeline.py:1-96](), [diffsynth/pipelines/z_image.py:27-58](), [diffsynth/diffusion/runner.py:33-49]()

## Pipeline Class Hierarchy

```mermaid
graph TB
    BasePipeline["BasePipeline<br/>(diffsynth/diffusion/base_pipeline.py)"]
    
    BasePipeline --> WanVideoPipeline["WanVideoPipeline<br/>(diffsynth/pipelines/wan_video.py)"]
    BasePipeline --> ZImagePipeline["ZImagePipeline<br/>(diffsynth/pipelines/z_image.py)"]
    BasePipeline --> LTX2Pipeline["LTX2AudioVideoPipeline<br/>(diffsynth/pipelines/ltx2_audio_video.py)"]
    BasePipeline --> MovaPipeline["MovaAudioVideoPipeline<br/>(diffsynth/pipelines/mova_audio_video.py)"]
    
    subgraph "Model Components (ModelPool)"
        ZImageModels["dit: ZImageDiT<br/>vae: FluxVAEEncoder/Decoder<br/>text_encoder: ZImageTextEncoder"]
        WanModels["dit: WanModel<br/>vae: WanVideoVAE<br/>text_encoder: WanTextEncoder"]
        LTX2Models["dit: LTXModel<br/>video_vae: LTX2VideoDecoder<br/>audio_vae: LTX2AudioDecoder"]
    end
    
    ZImagePipeline -.-> ZImageModels
    WanVideoPipeline -.-> WanModels
    LTX2Pipeline -.-> LTX2Models
    
    subgraph "Orchestration"
        UnitRunner["PipelineUnitRunner<br/>(diffsynth/diffusion/base_pipeline.py)"]
        Units["List[PipelineUnit]<br/>(e.g., ZImageUnit_PromptEmbedder)"]
    end
    
    BasePipeline --> UnitRunner
    ZImagePipeline --> Units
```
Sources: [diffsynth/diffusion/base_pipeline.py:62-85](), [diffsynth/pipelines/z_image.py:27-58](), [diffsynth/pipelines/wan_video.py:32-81]()

## Core Components

### 3.1 BasePipeline Foundation
The `BasePipeline` class is the root of all generative workflows in DiffSynth-Studio. It handles:
*   **Device & Dtype Management**: Standardizes execution across CUDA, NPU, and CPU [diffsynth/diffusion/base_pipeline.py:72-74]().
*   **Shape Utilities**: Provides `check_resize_height_width` to ensure inputs match model requirements (e.g., division factors for height, width, and time) [diffsynth/diffusion/base_pipeline.py:98-115]().
*   **VRAM Management**: Integrates with the `ModelPool` to dynamically `offload` and `onload` models during the denoising loop to fit within hardware limits [diffsynth/diffusion/base_pipeline.py:158-167]().
*   **Media Preprocessing**: Standard methods for converting PIL images/videos to tensors and back [diffsynth/diffusion/base_pipeline.py:118-149]().

For details, see [BasePipeline Foundation](#3.1).

### 3.2 PipelineUnit Pattern
The `PipelineUnit` system replaces long, procedural inference functions with a chain of specialized processors. 
*   **Encapsulation**: Each unit (e.g., `ZImageUnit_PromptEmbedder`) handles one task, such as encoding text or initializing noise [diffsynth/pipelines/z_image.py:46-55]().
*   **CFG Handling**: Units can specify `seperate_cfg=True` to automatically handle positive and negative prompt processing [diffsynth/diffusion/base_pipeline.py:26]().
*   **Input/Output Mapping**: Units define `input_params` and `output_params` to communicate within the pipeline runner [diffsynth/diffusion/base_pipeline.py:20-21]().

For details, see [PipelineUnit Pattern](#3.2).

### 3.3 Model Component Architecture
DiffSynth-Studio treats models as modular blocks registered in a central configuration system. A typical pipeline like `ZImagePipeline` assembles:
*   **DiT (Diffusion Transformer)**: The core denoising engine (e.g., `ZImageDiT`) [diffsynth/models/z_image_dit.py:156-203]().
*   **VAE (Variational Autoencoder)**: For encoding/decoding image latents (e.g., `FluxVAEEncoder`, `FluxVAEDecoder`) [diffsynth/pipelines/z_image.py:37-38]().
*   **Text Encoders**: For multi-modal conditioning (e.g., `ZImageTextEncoder`) [diffsynth/models/z_image_text_encoder.py:1-50]().
*   **Schedulers**: Managing the noise trajectory, such as the `FlowMatchScheduler` supporting templates like "Z-Image", "FLUX.1", and "Wan" [diffsynth/pipelines/z_image.py:34](), [diffsynth/diffusion/flow_match.py:5-18]().

For details, see [Model Component Architecture](#3.3).

## Execution Flow Overview

```mermaid
graph TB
    Start["Pipeline.__call__()"] --> Init["Initialize Scheduler<br/>(FlowMatchScheduler.set_timesteps)"]
    Init --> UnitLoop["Run PipelineUnits via UnitRunner<br/>(ShapeChecker -> PromptEmbedder -> NoiseInitializer)"]
    UnitLoop --> DenoiseLoop["Denoising Loop<br/>(for t in timesteps)"]
    
    subgraph "Denoising Step"
        DenoiseLoop --> Load["load_models_to_device(['dit'])"]
        Load --> ModelFn["model_fn(latents, t, ...)<br/>(diffsynth/pipelines/z_image.py)"]
        ModelFn --> CFG["cfg_guided_model_fn"]
        CFG --> Step["scheduler.step()"]
    end
    
    Step --> LoopEnd{"Done?"}
    LoopEnd -- No --> DenoiseLoop
    LoopEnd -- Yes --> Decode["VAE Decode (vae_decoder)"]
    Decode --> End["Return Generated Image/Video"]
```
Sources: [diffsynth/pipelines/z_image.py:127-168](), [diffsynth/diffusion/base_pipeline.py:158-167](), [diffsynth/diffusion/runner.py:78-91]()

## Hardware and Performance Optimizations
DiffSynth-Studio includes deep integration for high-performance hardware and training efficiency:
*   **NPU Support**: Specialized detection and compatibility layers for Ascend NPU hardware [diffsynth/core/device/npu_compatible_device.py:9-11]().
*   **Gradient Checkpointing**: Logic to reduce VRAM usage during training and inference by recomputing activations via `gradient_checkpoint_forward` [diffsynth/core/gradient/gradient_checkpoint.py:30-65]().
*   **DeepSpeed Integration**: Support for ZeRO-3 and activation checkpointing offload to CPU for low-VRAM training [examples/qwen_image/model_training/special/low_vram_training/ds_z3_cpuoffload.json:13-37](), [diffsynth/diffusion/runner.py:133-146]().

Sources: [diffsynth/core/gradient/gradient_checkpoint.py:30-65](), [diffsynth/diffusion/runner.py:69-77](), [diffsynth/core/device/npu_compatible_device.py:9-12]()

---

