<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 4 LTX-Pipelines Package · fetched 2026-11-19 -->

# LTX-Pipelines Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/pyproject.toml](packages/ltx-pipelines/pyproject.toml)
- [packages/ltx-pipelines/src/ltx_pipelines/__init__.py](packages/ltx-pipelines/src/ltx_pipelines/__init__.py)
- [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py](packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py)

</details>



The **ltx-pipelines** package provides production-ready, high-level inference implementations for generating audio-video content with the LTX-2 model. It abstracts the complexity of model loading, diffusion orchestration, conditioning, and output generation into user-facing pipeline classes.

This package consumes core building blocks from [LTX-Core Package](#3) (transformer, VAE, schedulers, guiders, noisers, patchifiers) and combines them into complete workflows for text-to-video, image-to-video, video-to-video, audio-to-video, keyframe interpolation, and video editing tasks. Each pipeline handles the full inference lifecycle: model initialization, prompt encoding, latent initialization, denoising loops, upsampling (for two-stage pipelines), VAE decoding, and output file writing.

For training and fine-tuning pipelines, see [LTX-Trainer Package](#5). For the underlying model architecture and components, see [LTX-Core Package](#3).

**Sources:** [packages/ltx-pipelines/README.md:1-11](), [packages/ltx-pipelines/pyproject.toml:1-7](), [packages/ltx-pipelines/src/ltx_pipelines/__init__.py:1-19]()

---

## Package Structure

The `ltx-pipelines` package is organized into pipeline implementations and supporting utilities:

```
packages/ltx-pipelines/
├── src/ltx_pipelines/
│   ├── dfr_pipeline.py              # DFRPipeline (Production High-Quality)
│   ├── ti2vid_two_stages.py         # TI2VidTwoStagesPipeline
│   ├── ti2vid_one_stage.py          # TI2VidOneStagePipeline
│   ├── distilled.py                 # DistilledPipeline
│   ├── ic_lora.py                   # ICLoraPipeline
│   ├── keyframe_interpolation.py    # KeyframeInterpolationPipeline
│   ├── a2vid_two_stage.py           # A2VidPipelineTwoStage
│   ├── retake.py                    # RetakePipeline
│   ├── dubit.py                     # DubItPipeline (formerly LipDub)
│   ├── t2a_one_stage.py             # T2AOneStagePipeline (Audio only)
│   └── utils/
│       ├── blocks.py                # Pipeline blocks (Modern model lifecycle)
│       ├── gpu_model.py             # GPU context management
│       ├── helpers.py               # Conditioning, denoising loops
│       ├── constants.py             # Default parameters
│       └── iclora_utils.py          # IC-LoRA specific helpers
```

Each pipeline module is directly executable as a command-line script using `python -m ltx_pipelines.<module_name>`. Modern pipelines utilize **Pipeline Blocks** (see [Pipeline Blocks and Component Management](#4.10)) for model lifecycle management.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/__init__.py:24-50](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5]()

---

## Pipeline Ecosystem

### Pipeline Selection Decision Flow

This diagram maps user requirements to the specific code entities (Pipeline classes) responsible for handling them.

```mermaid
graph TD
    subgraph "Natural Language Requirement"
        R1["'I want to transform an existing video'"]
        R2["'I want to drive video with audio'"]
        R3["'I need production-quality 4K video'"]
        R4["'I need fast inference (8 steps)'"]
        R5["'I want to interpolate between images'"]
    end

    subgraph "Code Entity Space (ltx_pipelines)"
        P1["ICLoraPipeline<br/>(ic_lora.py)"]
        P2["A2VidPipelineTwoStage<br/>(a2vid_two_stage.py)"]
        P3["DFRPipeline<br/>(dfr_pipeline.py)"]
        P4["DistilledPipeline<br/>(distilled.py)"]
        P5["KeyframeInterpolationPipeline<br/>(keyframe_interpolation.py)"]
    end

    R1 --> P1
    R2 --> P2
    R3 --> P3
    R4 --> P4
    R5 --> P5
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/__init__.py:24-49]()

### Pipeline Feature Matrix

| Pipeline Class | Stages | Guidance | Resolution | Conditioning Types | Primary Use Case |
|---------------|--------|----------|------------|-------------------|------------------|
| `DFRPipeline` | Multi | ✓ (CFG/STG) | Up to 4K | Keyframe Slots | Production Fidelity Rendering |
| `TI2VidTwoStagesPipeline` | 2 | ✓ (CFG/STG) | 2× Scale | Image | High-quality T2V/I2V |
| `DistilledPipeline` | 2 | ✗ (Fixed 8-step) | 2× Scale | Image | Fastest inference |
| `ICLoraPipeline` | 2 | ✓ (CFG only) | 2× Scale | Image + Video | Video-to-video |
| `KeyframeInterpolationPipeline` | 2 | ✓ (CFG/STG) | 2× Scale | Keyframe images | Animation/interpolation |
| `A2VidPipelineTwoStage` | 2 | ✓ (CFG/STG) | 2× Scale | Audio + Image | Audio-driven video |
| `RetakePipeline` | 1 | ✓ (CFG/STG) | Native | Source video | Video region regeneration |
| `DubItPipeline` | 2 | ✓ (CFG/STG) | 2× Scale | Video + Audio | Lip-syncing / re-voicing |

For a detailed comparison to help choose the right pipeline, see [Pipeline Selection Guide](#4.1).

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/__init__.py:4-12]()

---

## Core Components and Management

### Component Lifecycle (Pipeline Blocks)

Modern pipelines use **Pipeline Blocks** (e.g., `PromptEncoder`, `DiffusionStage`, `VideoDecoder`) defined in `ltx_pipelines.utils.blocks`. Each block owns its model lifecycle, building the model on `__call__` and freeing GPU memory afterward. This eliminates the need for a central model-coordinator.

```mermaid
graph LR
    subgraph "ltx_pipelines.utils.blocks"
        PE["PromptEncoder<br/>(Gemma)"]
        DS["DiffusionStage<br/>(LTXModel)"]
        VD["VideoDecoder<br/>(VAE)"]
    end

    subgraph "Resource Management"
        GPU["GPU Memory"]
        Offload["OffloadMode (CPU/Disk)"]
    end

    PE -- "gpu_model context" --> GPU
    DS -- "gpu_model context" --> GPU
    VD -- "gpu_model context" --> GPU
    GPU -- "Block Finish" --> Offload
```

For details on component lifecycle and offload modes, see [Pipeline Blocks and Component Management](#4.10).

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5](), [packages/ltx-pipelines/src/ltx_pipelines/utils/gpu_model.py:1-10]()

### Conditioning and Guidance

Pipelines utilize the `MultiModalGuider` and `GuidedDenoiser` to steer generation using **Classifier-Free Guidance (CFG)** and **Spatio-Temporal Guidance (STG)**. Conditioning is applied through several mechanisms:
- **Keyframe Slots**: Managed via `VideoGeneratedKeyframeSlots` in DFR.
- **IC-LoRA**: Appending reference tokens for video control.
- **Audio Latents**: Driving generation in `A2VidPipelineTwoStage`.

For implementation details, see [Conditioning Methods](#4.11) and [Multimodal Guidance](#4.12).

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:25-29](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:109-114]()

---

## Production Generation Patterns

### Diffusion Fidelity Rendering (DFR)
The `DFRPipeline` is the recommended production path, utilizing a complex grid of keyframe segments, spatial detailing passes, and temporal upscaling rounds to achieve high-fidelity 4K output. For details, see [DFRPipeline](#4.2).

### Two-Stage Generation
Standard high-quality generation (e.g., `TI2VidTwoStagesPipeline`) uses a two-stage pattern:
1. **Stage 1**: Generates low-resolution video with full guidance.
2. **Upsampling**: Increases spatial resolution using `LatentUpsampler`.
3. **Stage 2**: Refines the upsampled video using a **Distilled LoRA** for fast high-frequency detail generation.

For details, see [TI2VidTwoStagesPipeline](#4.3).

---

## Inference Optimization and Multi-GPU

LTX-Pipelines supports advanced optimizations:
- **Quantization**: Support for FP8 and NVFP4 (for Blackwell).
- **Block Streaming**: Loading weights from Disk/CPU on-demand via `StreamingModelBuilder`.
- **Multi-GPU**: The `MGPUController` enables sequence parallelism (SP) and tiled data parallelism (TDP) across multiple GPUs.

For details, see [Inference Optimization](#4.13) and [Multi-GPU Inference](#4.14).

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:20-24](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:84-85]()

---

