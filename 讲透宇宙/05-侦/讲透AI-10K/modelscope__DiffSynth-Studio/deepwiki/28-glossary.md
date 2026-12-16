<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 28 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [diffsynth/configs/model_configs.py](diffsynth/configs/model_configs.py)
- [diffsynth/configs/vram_management_module_maps.py](diffsynth/configs/vram_management_module_maps.py)
- [diffsynth/core/attention/attention.py](diffsynth/core/attention/attention.py)
- [diffsynth/core/data/operators.py](diffsynth/core/data/operators.py)
- [diffsynth/core/device/__init__.py](diffsynth/core/device/__init__.py)
- [diffsynth/core/device/npu_compatible_device.py](diffsynth/core/device/npu_compatible_device.py)
- [diffsynth/core/vram/layers.py](diffsynth/core/vram/layers.py)
- [diffsynth/diffusion/base_pipeline.py](diffsynth/diffusion/base_pipeline.py)
- [diffsynth/diffusion/flow_match.py](diffsynth/diffusion/flow_match.py)
- [diffsynth/models/ace_step_conditioner.py](diffsynth/models/ace_step_conditioner.py)
- [diffsynth/models/ace_step_dit.py](diffsynth/models/ace_step_dit.py)
- [diffsynth/models/anima_dit.py](diffsynth/models/anima_dit.py)
- [diffsynth/models/demucs.py](diffsynth/models/demucs.py)
- [diffsynth/models/dinov3_image_encoder.py](diffsynth/models/dinov3_image_encoder.py)
- [diffsynth/models/flux2_dit.py](diffsynth/models/flux2_dit.py)
- [diffsynth/models/flux_dit.py](diffsynth/models/flux_dit.py)
- [diffsynth/models/ideogram4_dit.py](diffsynth/models/ideogram4_dit.py)
- [diffsynth/models/ideogram4_vae.py](diffsynth/models/ideogram4_vae.py)
- [diffsynth/models/qwen_image_dit.py](diffsynth/models/qwen_image_dit.py)
- [diffsynth/models/siglip2_image_encoder.py](diffsynth/models/siglip2_image_encoder.py)
- [diffsynth/models/wan_video_dit.py](diffsynth/models/wan_video_dit.py)
- [diffsynth/models/z_image_dit.py](diffsynth/models/z_image_dit.py)
- [diffsynth/pipelines/ace_step.py](diffsynth/pipelines/ace_step.py)
- [diffsynth/pipelines/anima_image.py](diffsynth/pipelines/anima_image.py)
- [diffsynth/pipelines/flux2_image.py](diffsynth/pipelines/flux2_image.py)
- [diffsynth/pipelines/flux_image.py](diffsynth/pipelines/flux_image.py)
- [diffsynth/pipelines/ideogram4.py](diffsynth/pipelines/ideogram4.py)
- [diffsynth/pipelines/ltx2_audio_video.py](diffsynth/pipelines/ltx2_audio_video.py)
- [diffsynth/pipelines/mova_audio_video.py](diffsynth/pipelines/mova_audio_video.py)
- [diffsynth/pipelines/qwen_image.py](diffsynth/pipelines/qwen_image.py)
- [diffsynth/pipelines/wan_video.py](diffsynth/pipelines/wan_video.py)
- [diffsynth/pipelines/z_image.py](diffsynth/pipelines/z_image.py)
- [diffsynth/utils/state_dict_converters/dino_v3.py](diffsynth/utils/state_dict_converters/dino_v3.py)
- [diffsynth/utils/xfuser/__init__.py](diffsynth/utils/xfuser/__init__.py)
- [diffsynth/utils/xfuser/xdit_context_parallel.py](diffsynth/utils/xfuser/xdit_context_parallel.py)
- [docs/en/Model_Details/Ideogram-4.md](docs/en/Model_Details/Ideogram-4.md)
- [docs/en/Model_Details/LTX-2.md](docs/en/Model_Details/LTX-2.md)
- [docs/en/Pipeline_Usage/GPU_support.md](docs/en/Pipeline_Usage/GPU_support.md)
- [docs/en/Pipeline_Usage/Setup.md](docs/en/Pipeline_Usage/Setup.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/Model_Details/Ideogram-4.md](docs/zh/Model_Details/Ideogram-4.md)
- [docs/zh/Model_Details/LTX-2.md](docs/zh/Model_Details/LTX-2.md)
- [docs/zh/Pipeline_Usage/GPU_support.md](docs/zh/Pipeline_Usage/GPU_support.md)
- [docs/zh/Pipeline_Usage/Setup.md](docs/zh/Pipeline_Usage/Setup.md)
- [docs/zh/index.rst](docs/zh/index.rst)
- [examples/flux/README.md](examples/flux/README.md)
- [examples/ideogram4/model_inference/ideogram-4-fp8.py](examples/ideogram4/model_inference/ideogram-4-fp8.py)
- [examples/ltx2/model_inference/JoyAI-Echo-T2AV.py](examples/ltx2/model_inference/JoyAI-Echo-T2AV.py)
- [examples/ltx2/model_inference_low_vram/JoyAI-Echo-T2AV.py](examples/ltx2/model_inference_low_vram/JoyAI-Echo-T2AV.py)
- [examples/ltx2/model_training/full/JoyAI-Echo-T2AV-splited.sh](examples/ltx2/model_training/full/JoyAI-Echo-T2AV-splited.sh)
- [examples/ltx2/model_training/lora/JoyAI-Echo-T2AV-splited.sh](examples/ltx2/model_training/lora/JoyAI-Echo-T2AV-splited.sh)
- [examples/ltx2/model_training/validate_full/JoyAI-Echo-T2AV.py](examples/ltx2/model_training/validate_full/JoyAI-Echo-T2AV.py)
- [examples/ltx2/model_training/validate_lora/JoyAI-Echo-T2AV.py](examples/ltx2/model_training/validate_lora/JoyAI-Echo-T2AV.py)
- [examples/qwen_image/README.md](examples/qwen_image/README.md)
- [examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh](examples/qwen_image/model_training/special/npu_training/Qwen-Image-Edit-2509-NPU.sh)
- [examples/wanvideo/README.md](examples/wanvideo/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This glossary provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout DiffSynth-Studio.

## Core Concepts & Architecture

### BasePipeline
The abstract foundation for all generative pipelines in DiffSynth-Studio. It manages device allocation, model loading via `ModelPool`, and orchestrates the denoising loop through `PipelineUnit` objects.
* **Code Pointer:** `diffsynth/diffusion/base_pipeline.py` [diffsynth/diffusion/base_pipeline.py:61-86]()

### PipelineUnit
A modular processing block within a pipeline. Each unit handles a specific task (e.g., prompt embedding, noise initialization, or ControlNet injection). Units are executed sequentially by the `PipelineUnitRunner`.
* **Code Pointer:** `diffsynth/diffusion/base_pipeline.py` [diffsynth/diffusion/base_pipeline.py:14-31]()

### ModelPool
A management system that handles the lifecycle of models, including downloading, caching, and fetching specific model components (DiT, VAE, Text Encoder) based on their registered names.
* **Code Pointer:** `diffsynth/models/model_loader.py` (referenced in `diffsynth/diffusion/base_pipeline.py`) [diffsynth/diffusion/base_pipeline.py:9-9]()

### CFG (Classifier-Free Guidance)
A technique used to improve the alignment between the generated output and the prompt by combining conditional and unconditional (negative prompt) predictions. In the `PipelineUnit` system, this is often handled by a `CfgMerger` unit.
* **Code Pointer:** `diffsynth/pipelines/wan_video.py` [diffsynth/pipelines/wan_video.py:76-76]()

### DiT (Diffusion Transformer)
The backbone architecture for modern diffusion models (like FLUX, WAN, and Qwen-Image) that replaces the traditional U-Net with a Transformer-based structure.
* **Code Pointer:** `diffsynth/models/wan_video_dit.py` [diffsynth/models/wan_video_dit.py:88-88](), `diffsynth/models/qwen_image_dit.py` [diffsynth/pipelines/qwen_image.py:15-15]()

### AutoTorchModule
A base class used in DiffSynth-Studio to wrap standard PyTorch modules, providing extended functionality for weight loading and VRAM management.
* **Code Pointer:** `diffsynth/core/__init__.py` [diffsynth/diffusion/base_pipeline.py:6-6]()

---

## Technical & Domain Terms

### RoPE (Rotary Positional Embedding)
A method for encoding positional information in transformers by rotating the query and key representations. DiffSynth-Studio implements various versions, including 1D, 3D, and mRoPE.
* **1D/3D RoPE:** `diffsynth/models/wan_video_dit.py` [diffsynth/models/wan_video_dit.py:70-102]()
* **mRoPE (Multimodal RoPE):** Used in Ideogram 4 and Qwen-Image for handling varying image aspect ratios and text sequences simultaneously.
* **Code Pointer:** `diffsynth/models/ideogram4_dit.py` [diffsynth/models/ideogram4_dit.py:1-20]()

### FlowMatchScheduler
A scheduler implementing Flow Matching, a simulation-based approach to diffusion that often results in straighter ODE paths and faster convergence compared to traditional DDIM/SDE.
* **Code Pointer:** `diffsynth/diffusion/flow_match.py` [diffsynth/pipelines/wan_video.py:15-15]()

### TeaCache
A performance optimization technique that caches and reuses attention outputs across timesteps if the noise change is below a certain threshold, significantly speeding up inference.
* **Code Pointer:** `diffsynth/pipelines/wan_video.py` [diffsynth/pipelines/wan_video.py:75-75]()

### USP (Unified Sequence Parallel)
A distributed training and inference strategy that splits long sequences (especially in high-resolution video) across multiple GPUs/NPUs using methods like Ulysses or Ring Attention. It leverages the `xfuser` library.
* **Code Pointer:** `diffsynth/pipelines/wan_video.py` [diffsynth/pipelines/wan_video.py:89-109]()

### Patchifier
A module that converts raw pixel or latent data into a sequence of patches (tokens) suitable for Transformer processing.
* **Code Pointer:** `diffsynth/models/ltx2_video_vae.py` [diffsynth/pipelines/ltx2_audio_video.py:20-20](), [diffsynth/pipelines/ltx2_audio_video.py:52-53]()

### SES (Spectral Evolution Search)
An optimization algorithm used in FLUX.2 for finding optimal sampling trajectories via wavelet decomposition and cross-entropy methods.
* **Code Pointer:** Referenced in Update History [README_zh.md:87-89]()

### DMD2 (Distribution Matching Distillation)
A distillation technique used to create "Turbo" or "Fast" versions of models, enabling high-quality generation in very few steps (1-4 steps).
* **Code Pointer:** Referenced in model configurations for various Turbo variants.

---

## VRAM Management States

DiffSynth-Studio uses a four-stage state machine to optimize memory usage by offloading parameters to CPU/Disk when not in active computation.

| State | Description | Code Reference |
| :--- | :--- | :--- |
| `offload` | Model weights reside in system RAM or Disk. | `diffsynth/core/vram/layers.py` |
| `onload` | Weights are moved to GPU memory but not yet prepared for calculation. | `diffsynth/core/vram/layers.py` |
| `preparing` | Weights are cast to the target computation dtype (e.g., FP8/BF16). | `diffsynth/core/vram/layers.py` |
| `computation` | Weights are actively used in the forward/backward pass. | `diffsynth/core/vram/layers.py` |

* **Code Pointer:** `diffsynth/configs/vram_management_module_maps.py` [diffsynth/configs/vram_management_module_maps.py:1-10]()

---

## Model-Specific Terminology

### EliGen (Entity-Level Control)
A system for precise layout control where different entities (defined by prompts and masks) are processed with specific attention masks to ensure they appear in the correct regions.
* **Code Pointer:** `diffsynth/pipelines/qwen_image.py` [diffsynth/pipelines/qwen_image.py:55-55](), [diffsynth/pipelines/qwen_image.py:124-127]()

### IC-LoRA (In-Context LoRA)
A technique where a LoRA is used to inject "context" from reference videos or images into the generation process, allowing for identity preservation or motion transfer.
* **Code Pointer:** `diffsynth/pipelines/ltx2_audio_video.py` [diffsynth/pipelines/ltx2_audio_video.py:116-117]()

### Kontext
A FLUX-specific conditioning mechanism that integrates textual context more deeply into the DiT blocks via a dedicated `PipelineUnit`.
* **Code Pointer:** `diffsynth/pipelines/flux_image.py` [diffsynth/pipelines/flux_image.py:93-93]()

### VACE / VAP
* **VACE (Video-Aligned Contextual Embedding):** Used in WAN for maintaining temporal consistency.
* **VAP (Video-As-Prompt):** A model variant where a video serves as the primary conditioning prompt.
* **Code Pointer:** `diffsynth/pipelines/wan_video.py` [diffsynth/pipelines/wan_video.py:48-50]()

### MOT (Motion Control)
A mechanism in the WAN pipeline used to control movement within generated videos, implemented via `WanMotionControllerModel`.
* **Code Pointer:** `diffsynth/pipelines/wan_video.py` [diffsynth/pipelines/wan_video.py:27-27]()

### LongCat
A model variant (LongCat-Video) supported within the WAN framework for video extension and high-resolution generation.
* **Code Pointer:** `diffsynth/models/longcat_video_dit.py` [diffsynth/pipelines/wan_video.py:29-29]()

### Retake
A feature in the LTX-2 pipeline that allows for selective regeneration of specific video or audio regions while keeping the rest of the sequence intact.
* **Code Pointer:** `diffsynth/pipelines/ltx2_audio_video.py` [diffsynth/pipelines/ltx2_audio_video.py:62-63]()

### WanToDance
A specialized unit and model extension for WAN focused on music-driven dance video generation.
* **Code Pointer:** `diffsynth/models/wantodance.py` [diffsynth/models/wan_video_dit.py:9-9](), [diffsynth/pipelines/wan_video.py:78-80]()

### AceStep
A text-to-music generation model family (e.g., ACE-Step-1.5) supported for inference and LoRA training.
* **Code Pointer:** `diffsynth/pipelines/ace_step.py` [diffsynth/pipelines/ace_step.py:1-20]()

### UiT (Unified Image Transformer)
A unified architecture used in HiDream-O1 that combines VAE, DiT, and Text Encoder components into a single pixel-level transformer framework.
* **Code Pointer:** `diffsynth/pipelines/hidream_o1_image.py` (referenced in documentation)

---

## System Architecture Diagrams

### From Natural Language to Code Entities: Video Generation Flow

This diagram bridges user-facing concepts to the internal class structures specifically for the WAN Video pipeline.

```mermaid
graph TD
    User["User Prompt & Video Ref"] --> Pipe["WanVideoPipeline"]
    
    subgraph "Execution Orchestration"
        Pipe --> Units["List of PipelineUnit (WanVideoUnit_...)"]
        Units --> Runner["PipelineUnitRunner"]
    end
    
    subgraph "Model Components"
        Runner --> DiT["WanModel (DiT)"]
        Runner --> VACE["VaceWanModel"]
        Runner --> VAP["MotWanModel (VAP)"]
        Runner --> VAE["WanVideoVAE"]
    end
    
    subgraph "Distributed & Perf"
        DiT --> USP["usp_dit_forward (xfuser)"]
        Runner --> TC["WanVideoUnit_TeaCache"]
    end
    
    DiT --> Output["Latent Video"]
    Output --> VAE --> FinalVideo["Generated MP4/GIF"]
```
Sources: [diffsynth/pipelines/wan_video.py:32-85](), [diffsynth/models/wan_video_dit.py:88-128](), [diffsynth/pipelines/wan_video.py:89-109]()

### Data Flow: Multi-Modal Audio-Video Processing

Mapping the LTX-2 pipeline's unique handling of synchronized audio and video.

```mermaid
graph LR
    Input["Prompt + Ref Audio/Video"] --> Pipe["LTX2AudioVideoPipeline"]
    
    subgraph "Latent Preparation"
        Pipe --> V_Patch["VideoLatentPatchifier"]
        Pipe --> A_Patch["AudioPatchifier"]
    end
    
    subgraph "Dual-Modality DiT"
        V_Patch --> DiT["LTXModel"]
        A_Patch --> DiT
        DiT --> FM["FlowMatchScheduler (LTX-2)"]
    end
    
    subgraph "Decoding"
        FM --> V_VAE["LTX2VideoDecoder"]
        FM --> A_VAE["LTX2AudioDecoder"]
        A_VAE --> Vocoder["LTX2Vocoder"]
    end
    
    V_VAE --> OutV["Video Frames"]
    Vocoder --> OutA["Audio Waveform"]
```
Sources: [diffsynth/pipelines/ltx2_audio_video.py:28-79](), [diffsynth/models/ltx2_dit.py:1-20](), [diffsynth/models/ltx2_audio_vae.py:21-21]()