<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · page 1 LTX-2 Overview · fetched 2026-11-19 -->

# LTX-2 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [LICENSE-2](LICENSE-2)
- [LICENSE-2_x](LICENSE-2_x)
- [README.md](README.md)
- [packages/ltx-core/src/ltx_core/color/yuv.py](packages/ltx-core/src/ltx_core/color/yuv.py)
- [packages/ltx-core/src/ltx_core/devices.py](packages/ltx-core/src/ltx_core/devices.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the LTX-2 audio-video foundation model and its codebase. It covers the model's core capabilities, repository organization, and key architectural components. For detailed information about specific subsystems, see:
- Repository structure and package organization: [Repository Structure](#1.1)
- Installation and environment setup: [Installation and Setup](#1.2)
- Model checkpoint downloads: [Model Downloads and Assets](#1.3)
- Detailed architecture documentation: [Architecture Overview](#2)
- Core model components: [LTX-Core Package](#3)
- Inference pipelines: [LTX-Pipelines Package](#4)
- Training and fine-tuning: [LTX-Trainer Package](#5)

---

## What is LTX-2?

LTX-2 is a DiT-based (Diffusion Transformer) audio-video foundation model that generates synchronized audio and video from text, image, and audio inputs. It is the first open-access model to combine multimodal generation capabilities (audio-visual synthesis), multiple performance modes (quality vs. speed trade-offs), and production-ready outputs in a single unified architecture [README.md:9-10]().

The model operates in latent space using Variational Autoencoders (VAEs) to compress video and audio into efficient representations, then applies a transformer-based diffusion process to generate new content. Text prompts are encoded using Google's Gemma language model, providing rich semantic understanding for generation [README.md:36]().

**Key Model Variants:**
- **LTX-2.5-22B-dev**: Base model for production-quality generation [README.md:94]().
- **LTX-2.5-22B-distilled**: Optimized model for fast generation (typically 8 steps) [README.md:35]().
- **LTX-2.5-Spatial-Upscaler**: Component for 2x spatial resolution enhancement [README.md:39]().
- **DFR (Diffusion Fidelity Rendering)**: A high-fidelity production path using a detailing IC-LoRA and temporal upsampling [README.md:66-70]().

**Sources:** [README.md:1-10](), [README.md:30-41](), [README.md:66-70]()

---

## Repository Organization

The LTX-2 codebase is structured as a Python monorepo using `uv` workspaces.

### Monorepo Dependency Graph
```mermaid
graph TB
    subgraph "LTX-2 Monorepo"
        Core["ltx-core<br/>packages/ltx-core/"]
        Pipelines["ltx-pipelines<br/>packages/ltx-pipelines/"]
        Trainer["ltx-trainer<br/>packages/ltx-trainer/"]
        Kernels["ltx-kernels<br/>packages/ltx-kernels/"]
    end
    
    subgraph "External Dependencies"
        HF["HuggingFace Hub<br/>Model Checkpoints"]
        Gemma["google/gemma-4-12b"]
        PyTorch["PyTorch Framework"]
    end
    
    PyTorch --> Core
    Gemma --> Core
    HF --> Core
    Core --> Pipelines
    Core --> Trainer
    Kernels -.-> Pipelines
    Kernels -.-> Trainer
    
    Pipelines --> Users["End Users<br/>Inference"]
    Trainer --> Users2["ML Engineers<br/>Fine-tuning"]
```

| Package | Purpose | Dependencies |
|---------|---------|--------------|
| **ltx-core** | Model architecture, VAEs, diffusion utilities, weight loading | `torch`, `transformers`, `safetensors` |
| **ltx-pipelines** | High-level generation pipelines (DFR, Distilled, TI2Vid) | `ltx-core`, `av`, `pillow` |
| **ltx-trainer** | Training infrastructure for LoRA and full fine-tuning | `ltx-core`, `accelerate`, `optimum-quanto` |
| **ltx-kernels** | Custom CUDA extensions for FP8, NVFP4, and multi-GPU SP | `cutlass`, `torch` [CHANGELOG.md:64-65]() |

For detailed package structure, see [Repository Structure](#1.1).

**Sources:** [README.md:27](), [CHANGELOG.md:64-65](), [packages/ltx-core/src/ltx_core/color/yuv.py:1-6]()

---

## Core Capabilities

LTX-2 supports several generation modes through specialized pipelines:

| Capability | Pipeline | Description |
|------------|----------|-------------|
| **Production Video** | `DFRPipeline` | Highest quality via keyframe grids and detailing passes [CHANGELOG.md:65]() |
| **Fast Inference** | `DistilledPipeline` | Rapid 8-step generation using distilled weights [README.md:64]() |
| **Image-to-Video** | `TI2VidTwoStagesPipeline` | Animate still images with text guidance |
| **Video-to-Video** | `ICLoraPipeline` | Transform videos using IC-LoRA conditioning |
| **Audio-to-Video** | `A2VidPipelineTwoStage` | Generate synchronized video from audio input |

### Two-Stage and DFR Generation Patterns

Most high-quality pipelines use multi-stage architectures:
- **Distilled Two-Stage**: Stage 1 generates low-res latents; Stage 2 applies a `Spatial Upscaler` [README.md:50-60]().
- **DFR (Diffusion Fidelity Rendering)**: Adds a detailing IC-LoRA, interior keyframe generation, and optional temporal upsampling rounds for smoother motion [CHANGELOG.md:65]().

For details, see [Architecture Overview](#2) and [Pipeline Selection Guide](#4.1).

**Sources:** [README.md:50-60](), [README.md:66-70](), [CHANGELOG.md:65]()

---

## Key Components and Data Flow

### High-Level Architecture
This diagram bridges natural language concepts to specific code entities within the `ltx-core` and `ltx-pipelines` packages.

```mermaid
graph LR
    subgraph "Input Processing"
        TextPrompt["Text Prompt"]
        ImageInput["Image Input"]
        AudioInput["Audio Input"]
    end
    
    subgraph "ltx-core Components"
        GemmaEnc["GemmaTextEncoder<br/>ltx_core/models/gemma_text_encoder.py"]
        VidVAE["VideoEncoder<br/>ltx_core/models/video_vae.py"]
        AudVAE["AudioEncoder<br/>ltx_core/models/audio_vae.py"]
        Transformer["BasicAVTransformerBlock<br/>ltx_core/models/ltxv.py"]
        Scheduler["LTX2Scheduler<br/>ltx_core/diffusion/schedulers/ltx2.py"]
    end
    
    subgraph "ltx-pipelines Layer"
        Pipeline["Pipeline Classes<br/>DFRPipeline / DistilledPipeline"]
        ComponentMgmt["PipelineBlock<br/>ltx_pipelines/pipelines/pipeline_block.py"]
    end
    
    TextPrompt --> GemmaEnc
    ImageInput --> VidVAE
    AudioInput --> AudVAE
    
    GemmaEnc --> Transformer
    VidVAE --> Transformer
    AudVAE --> Transformer
    
    Scheduler --> Transformer
    
    ComponentMgmt --> Transformer
    Pipeline --> ComponentMgmt
    
    Transformer --> VidDecoder["VideoDecoder<br/>ltx_core/models/video_vae.py"]
    Transformer --> AudDecoder["AudioDecoder<br/>ltx_core/models/audio_vae.py"]
    
    VidDecoder --> Output["Video + Audio"]
    AudDecoder --> Output
```

**Sources:** [CHANGELOG.md:9-15](), [CHANGELOG.md:53-65](), [packages/ltx-core/src/ltx_core/color/yuv.py:1-6]()

---

## Model Loading and Configuration

### Configuration Architecture
The following diagram maps the model instantiation process from configuration files to active code objects.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Configurator["ModelConfigurator<br/>ltx_core/models/model_configurator.py"]
    end
    
    subgraph "Weight Loading"
        SDOps["SDOps<br/>ltx_core/ops/safetensors_ops.py"]
        Builder["SingleGPUModelBuilder<br/>ltx_core/ops/builder.py"]
        Quantization["QuantizationPolicy<br/>ltx_core/ops/quantization.py"]
    end
    
    subgraph "Model Instances"
        TransformerModel["LTX Transformer<br/>BasicAVTransformerBlock"]
        VAEModels["VAE Encoders/Decoders"]
        TextEncoder["Gemma Text Encoder"]
    end
    
    Configurator --> Builder
    Builder --> SDOps
    
    SDOps --> TransformerModel
    SDOps --> VAEModels
    SDOps --> TextEncoder
    
    Quantization --> TransformerModel
```

**Model Configuration Flow:**
1. Configuration defined via YAML or Python dictionaries.
2. `ModelConfigurator` translates configuration to architecture parameters.
3. `Builder` classes construct model instances, supporting single-GPU and streaming modes.
4. `SDOps` loads weights from `.safetensors` files, supporting split-checkpoint loading [CHANGELOG.md:66]().
5. Advanced quantization (FP8, NVFP4) applied during loading via `ltx-kernels` [CHANGELOG.md:64]().

For detailed loading documentation, see [Model Configurators and Loading](#3.7).

**Sources:** [CHANGELOG.md:64-66](), [README.md:62]()

---

## Training and Fine-Tuning

The `ltx-trainer` package provides infrastructure for customizing LTX-2 models. It supports:
- **LoRA Training**: Parameter-efficient fine-tuning for video, audio, and cross-modal attention.
- **Flexible Training Strategy**: A unified conditioning framework that replaces legacy strategies with a config-driven approach.
- **Memory Optimizations**: Support for 32GB GPUs via INT8/FP8 quantization and optimizer offloading.
- **Train-Model Agent Skill**: An AI-orchestrated workflow for automated training setup.

For detailed training documentation, see [LTX-Trainer Package](#5).

**Sources:** [README.md:62](), [CHANGELOG.md:51-52]()

---

## Model Assets and Dependencies

### Required Downloads (LTX-2.5)

**Base Model Checkpoint** (choose one):
- `ltx-2.5-22b-dev-transformer-bf16.safetensors` - Base model for production quality.
- `ltx-2.5-22b-distilled-transformer-bf16.safetensors` - Distilled model for fast inference [README.md:35]().

**VAEs and Upsamplers**:
- `ltx-2.5-video-vae-bf16.safetensors` [README.md:37]().
- `ltx-2.5-audio-vae-bf16.safetensors` [README.md:38]().
- `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` [README.md:39]().

**Text Encoder**:
- `gemma4-12b-with-proj-ltx-2.5-bf16.safetensors` [README.md:36]().

All assets available at: https://huggingface.co/Lightricks/LTX-2.5

For complete download instructions, see [Model Downloads and Assets](#1.3).

**Sources:** [README.md:30-41]()

---

## Navigation to Detailed Documentation

- [Repository Structure](#1.1) - Monorepo organization and package roles.
- [Installation and Setup](#1.2) - Environment setup with `uv` and CUDA requirements.
- [Model Downloads and Assets](#1.3) - Detailed guide to checkpoints and LoRAs.
- [Architecture Overview](#2) - Deep dive into system design and data flow.
- [LTX-Core Package](#3) - Documentation for the core building blocks.
- [LTX-Pipelines Package](#4) - Documentation for inference pipelines.
- [LTX-Trainer Package](#5) - Documentation for the training system.

---

