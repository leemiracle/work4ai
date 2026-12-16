# Page: LTX-2 Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/pyproject.toml](packages/ltx-core/pyproject.toml)
- [packages/ltx-trainer/pyproject.toml](packages/ltx-trainer/pyproject.toml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the physical organization of the LTX-2 repository, including its monorepo structure, package boundaries, and dependency relationships. For information about how to install and set up the repository, see [Installation and Setup](). For details about downloading required model checkpoints, see [Model Downloads and Assets]().

## Monorepo Organization

The LTX-2 repository follows a monorepo architecture with four primary Python packages organized under a `packages/` directory. The repository uses `uv` for dependency management and workspace organization, allowing for a shared virtual environment while maintaining distinct package boundaries [pyproject.toml:17-21]().

```mermaid
graph TB
    Root["LTX-2 Repository Root"]
    
    Root --> Packages["packages/"]
    Root --> RootConfig["pyproject.toml<br/>(workspace config)"]
    Root --> UV[".venv/<br/>(shared environment)"]
    
    Packages --> Core["ltx-core/"]
    Packages --> Pipelines["ltx-pipelines/"]
    Packages --> Trainer["ltx-trainer/"]
    Packages --> Kernels["ltx-kernels/"]
    
    Core --> CorePyproject["pyproject.toml"]
    Pipelines --> PipelinesPyproject["pyproject.toml"]
    Trainer --> TrainerPyproject["pyproject.toml"]
    Kernels --> KernelsBuild["setup.py / C++ source"]
    
    UV -.provides runtime for.-> Core
    UV -.provides runtime for.-> Pipelines
    UV -.provides runtime for.-> Trainer
```

**Sources:** [pyproject.toml:1-45](), [packages/ltx-core/pyproject.toml:1-3](), [packages/ltx-trainer/pyproject.toml:1-3]()

## Package Architecture

The packages form a layered architecture where higher-level workflows build upon foundational primitives and custom performance kernels.

| Package | Purpose | Primary Consumers |
|---------|---------|-------------------|
| `ltx-core` | Foundational model components, inference primitives, and utilities. | `ltx-pipelines`, `ltx-trainer` |
| `ltx-pipelines` | User-facing inference pipelines for video generation workflows. | End users, ComfyUI integration |
| `ltx-trainer` | Training infrastructure, dataset processing, and fine-tuning. | Data scientists, researchers |
| `ltx-kernels` | Custom CUDA/C++ extensions for multi-GPU and FP8 performance. | `ltx-core`, `ltx-pipelines` |

### ltx-core Package
The `ltx-core` package provides the foundational building blocks. It contains neural network architectures (Transformer, VAE), diffusion components (Schedulers, Guiders), and weight loading utilities. It includes support for `natten` (Neighborhood Attention) for the `DiffVAE` decoder [packages/ltx-core/pyproject.toml:34-40]().

**Key Responsibilities:**
- **Model Architecture**: Implementation of the DiT-based transformer and VAE.
- **Inference Stack**: Schedulers and multi-modal guidance.
- **Weight Loading**: Utilities for loading `safetensors` and managing model configurations.

**Sources:** [packages/ltx-core/pyproject.toml:1-40](), [packages/ltx-trainer/pyproject.toml:11-11]()

### ltx-pipelines Package
The `ltx-pipelines` package provides high-level inference APIs. It encapsulates complete workflows, managing the transition between different generation stages (e.g., Stage 1 generation and Stage 2 upsampling).

**Key Responsibilities:**
- **Pipeline Orchestration**: Managing components like `PromptEncoder`, `DiffusionStage`, and `VideoDecoder`.
- **Optimization**: Support for quantization (FP8, NVFP4) and block streaming.

**Sources:** [pyproject.toml:3-3]()

### ltx-trainer Package
The `ltx-trainer` package provides the infrastructure for training and fine-tuning. It includes the main training loop, dataset preprocessing scripts, and memory optimization integrations like `optimum-quanto` [packages/ltx-trainer/pyproject.toml:21-21]() and `bitsandbytes` [packages/ltx-trainer/pyproject.toml:14-14]().

**Key Responsibilities:**
- **Training Orchestration**: The `LtxvTrainer` class using `accelerate` [packages/ltx-trainer/pyproject.toml:12-12]().
- **Data Processing**: Scripts for scene detection, captioning, and audio/video latent extraction.
- **Optimization**: Support for `peft` LoRA adapters [packages/ltx-trainer/pyproject.toml:23-23]().

**Sources:** [packages/ltx-trainer/pyproject.toml:1-42]()

### ltx-kernels Package
`ltx-kernels` contains custom CUDA extensions required for advanced features like Sequence Parallelism (SP) and FP8 GEMM. It is excluded from the standard workspace `uv sync` to avoid forcing a CUDA toolchain requirement unless explicitly requested via the `kernels` group [pyproject.toml:19-21](), [pyproject.toml:45-45]().

**Key Responsibilities:**
- **Communication**: `all2all_cpp` for multi-GPU tensor parallelism.
- **Quantization**: `ops_cpp`, `blockwise_cpp`, and `nvfp4_cpp` for performance on Hopper and Blackwell architectures.

**Sources:** [pyproject.toml:4-7](), [pyproject.toml:42-45]()

## Package Dependencies

The following diagram illustrates the dependency flow between the internal packages and external libraries.

```mermaid
graph TB
    subgraph External["External Dependencies"]
        PyTorch["torch / torchaudio / torchvision"]
        HF["transformers / accelerate"]
        Quanto["optimum-quanto"]
        PEFT["peft"]
        Natten["natten"]
    end
    
    subgraph Kernels["ltx-kernels Package"]
        CUDA["Custom CUDA Extensions"]
    end
    
    subgraph Core["ltx-core Package"]
        CoreModels["Model Architectures"]
        CoreDiff["Diffusion Logic"]
    end
    
    subgraph Pipelines["ltx-pipelines Package"]
        PipeImpl["Pipeline Implementations"]
    end
    
    subgraph Trainer["ltx-trainer Package"]
        LtxvTrainer["LtxvTrainer"]
        DataProc["Data Processing"]
    end
    
    PyTorch --> CoreModels
    HF --> CoreModels
    Natten --> CoreModels
    CUDA -.optional speedup.-> CoreModels
    
    CoreModels --> PipeImpl
    CoreDiff --> PipeImpl
    
    CoreModels --> LtxvTrainer
    HF --> LtxvTrainer
    Quanto --> LtxvTrainer
    PEFT --> LtxvTrainer
    
    DataProc --> LtxvTrainer
```

**Dependency Rules:**
- `ltx-core` is the base for both `ltx-pipelines` and `ltx-trainer` [packages/ltx-trainer/pyproject.toml:11-11]().
- `ltx-pipelines` and `ltx-trainer` are parallel consumers of `ltx-core`.
- `ltx-kernels` provides low-level acceleration for `ltx-core` and `ltx-pipelines` but requires manual opt-in during sync [pyproject.toml:42-45]().

**Sources:** [packages/ltx-core/pyproject.toml:7-31](), [packages/ltx-trainer/pyproject.toml:10-42](), [pyproject.toml:1-5]()

## Entity Mapping: Natural Language to Code

This section bridges conceptual systems to their specific implementations.

### Inference and Core Mapping

| Concept | Code Entity | Package Location |
|---------|-------------|---------------|
| **Multi-Modal Transformer** | `BasicAVTransformerBlock` | `ltx-core` |
| **Diffusion Scheduler** | `LTX2Scheduler` | `ltx-core` |
| **Guidance Control** | `MultiModalGuider` | `ltx-core` |
| **Video VAE Decoder** | `NADiffusionDecoder` | `ltx-core` |
| **Text Encoding** | `GemmaTextEncoder` | `ltx-core` |
| **Multi-GPU Parallelism** | `all2all_cpp` | `ltx-kernels` |

**Sources:** [packages/ltx-core/pyproject.toml:7-31](), [pyproject.toml:38-40]()

### Training System Mapping

| Concept | Code Entity | Package Location |
|---------|-------------|---------------|
| **Training Orchestrator** | `LtxvTrainer` | `ltx-trainer` |
| **Conditioning Strategy** | `TrainingStrategy` | `ltx-trainer` |
| **Audio Processing** | `torchaudio` / `torchcodec` | `ltx-trainer` (deps) |
| **LoRA Integration** | `peft` | `ltx-trainer` (dep) |
| **Scene Detection** | `scenedetect` | `ltx-trainer` (dep) |

**Sources:** [packages/ltx-trainer/pyproject.toml:10-42]()

## Navigation Guidelines

1. **Neural Network Logic**: Search `packages/ltx-core` for layer definitions, VAE architecture, and diffusion math.
2. **Inference Flow**: Search `packages/ltx-pipelines` for how components are stitched together and how multi-GPU distribution is handled.
3. **Training & Data**: Search `packages/ltx-trainer` for the training loop, LoRA configurations, and video preprocessing scripts like `process_videos.py`.
4. **Performance Kernels**: Search `packages/ltx-kernels` for C++/CUDA implementations of attention or communication ops.

**Sources:** [pyproject.toml:1-21](), [packages/ltx-core/pyproject.toml:1-40](), [packages/ltx-trainer/pyproject.toml:1-42]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/pyproject.toml](packages/ltx-core/pyproject.toml)
- [packages/ltx-pipelines/docs/installation.md](packages/ltx-pipelines/docs/installation.md)
- [packages/ltx-trainer/pyproject.toml](packages/ltx-trainer/pyproject.toml)

</details>



This document covers the installation of the LTX-2 repository and setup of the required environment. It includes system requirements, dependency installation, model asset downloads, and environment verification. For information about training workflows, see [Quick Start Guide](). For inference pipeline usage, see [Pipeline Selection Guide]().

---

## Prerequisites

### Hardware Requirements

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **GPU** | NVIDIA GPU with 24GB+ VRAM | 80GB VRAM (A100/H100/H200) | For inference: 24GB sufficient with optimizations |
| **CUDA** | 11.8+ | 12.4+ | Required for all operations |
| **RAM** | 32GB | 64GB+ | Dataset preprocessing is memory-intensive |
| **Storage** | 100GB free | 500GB+ free | Models (~50GB) + datasets |
| **OS** | Linux | Ubuntu 20.04+ | **Required for training and custom kernels** |

**Important Notes:**
- **Inference only:** Can run on Windows/macOS with sufficient VRAM.
- **Training:** Requires Linux due to `bitsandbytes` [packages/ltx-trainer/pyproject.toml:14-14]() and `triton` dependencies.
- **Low VRAM setups:** 32GB GPUs supported with quantization and optimization flags.
- **Apple Silicon:** Support for Apple's fused `MPSGraph` SDPA via the `mps-sdpa` package is included for `arm64` Darwin platforms [packages/ltx-core/pyproject.toml:25-30]().

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| **Python** | 3.10+ | Runtime environment [packages/ltx-core/pyproject.toml:6-6]() |
| **CUDA Toolkit** | 11.8+ | GPU acceleration |
| **uv** | Latest | Package and environment management [packages/ltx-core/pyproject.toml:66-67]() |
| **Git** | Any recent | Repository cloning |

**Sources:** [packages/ltx-core/pyproject.toml:6-31](), [packages/ltx-trainer/pyproject.toml:9-14]()

---

## Installation Flow

The following diagram shows the complete installation workflow, from repository cloning through environment verification:

**Figure 1: LTX-2 Installation Pipeline**
```mermaid
graph TB
    subgraph "Step 1: Environment Setup"
        [Clone] --> [Navigate]
        [Navigate] --> [Sync]
        [Clone] -- "git clone<br/>Lightricks/LTX-2" --> [Navigate]
        [Navigate] -- "cd LTX-2" --> [Sync]
        [Sync] -- "uv sync --frozen" --> [CorePkg]
    end
    
    subgraph "Step 2: Package Installation"
        [CorePkg] -- "ltx-core" --> [VEnv]
        [PipelinesPkg] -- "ltx-pipelines" --> [VEnv]
        [TrainerPkg] -- "ltx-trainer" --> [VEnv]
        
        [VEnv] -- ".venv/" --> [Kernels]
    end
    
    subgraph "Step 3: Optional Kernels & Optimizations"
        [Kernels] -- "uv sync --group kernels" --> [Natten]
        [Natten] -- "uv sync --extra natten" --> [MainModel]
    end
    
    subgraph "Step 4: Model Assets"
        [Download] -- "HuggingFace Hub" --> [MainModel]
        [MainModel] -- "ltx-2.5-*.safetensors" --> [Upscaler]
        [Upscaler] -- "Spatial upscaler" --> [GemmaDir]
        [GemmaDir] -- "Gemma 4 text encoder" --> [Verify]
    end
    
    subgraph "Step 5: Verification"
        [Verify] -- "Run pipeline --help" --> [Success]
    end
```

**Sources:** [packages/ltx-core/pyproject.toml:7-31](), [packages/ltx-pipelines/docs/installation.md:3-11]()

---

## Step 1: Clone Repository and Install Dependencies

### 1.1 Install uv Package Manager

The LTX-2 repository uses [uv](https://docs.astral.sh/uv/) for fast, reliable dependency management. It handles multi-package workspaces and complex resolution markers for different platforms [packages/ltx-core/pyproject.toml:42-63]().

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 1.2 Clone and Setup

```bash
# Clone the repository
git clone https://github.com/Lightricks/LTX-2.git
cd LTX-2

# Install all dependencies (creates .venv/ automatically)
uv sync --frozen
```

**Important:** The `--frozen` flag ensures reproducible installs by using the exact versions specified in the lockfile [packages/ltx-pipelines/docs/installation.md:7-7]().

### 1.3 Install Optional Extras (Natten)

For the `DiffVAE` (neighborhood attention) used in LTX-2.5, you may need the `natten` extra, which includes pinned wheels for specific CUDA/Torch versions [packages/ltx-core/pyproject.toml:34-40]().

```bash
# Install with neighborhood attention support
uv sync --extra natten
```

**Sources:** [packages/ltx-core/pyproject.toml:33-40](), [packages/ltx-pipelines/docs/installation.md:1-11]()

---

## Step 2: Package Structure and Entities

The monorepo structure organizes code into three primary packages. The diagram below bridges the natural language concepts to specific code entities.

**Figure 2: Code Entity Mapping**
```mermaid
graph TD
    subgraph "ltx-core [Model Primitives]"
        ["ltx.models.transformers.ltxv_model.LTXVModel"]
        ["ltx.models.vae.video_vae.VideoVAE"]
        ["ltx.models.gemma_text_encoder.gemma_text_encoder.GemmaTextEncoder"]
    end
    
    subgraph "ltx-pipelines [Inference APIs]"
        ["ltx_pipelines.ti2vid_two_stages.TI2VidTwoStagesPipeline"]
        ["ltx_pipelines.distilled.DistilledPipeline"]
        ["ltx_pipelines.dfr_pipeline.DFRPipeline"]
    end
    
    subgraph "ltx-trainer [Training Engine]"
        ["ltx_trainer.training.ltxv_trainer.LtxvTrainer"]
        ["ltx_trainer.training.strategies.base.TrainingStrategy"]
    end

    ["ltx.models.transformers.ltxv_model.LTXVModel"] -. "used by" .-> ["ltx_pipelines.dfr_pipeline.DFRPipeline"]
    ["ltx.models.vae.video_vae.VideoVAE"] -. "used by" .-> ["ltx_pipelines.ti2vid_two_stages.TI2VidTwoStagesPipeline"]
    ["ltx.models.gemma_text_encoder.gemma_text_encoder.GemmaTextEncoder"] -. "used by" .-> ["ltx_trainer.training.ltxv_trainer.LtxvTrainer"]
```

### Package Dependency Chain

| Package | Key Dependencies | Purpose |
|---------|------------------|---------|
| **ltx-core** | `torch~=2.7`, `transformers>=5.8.0,<5.15`, `safetensors` | Foundational model blocks [packages/ltx-core/pyproject.toml:7-22]() |
| **ltx-pipelines** | `ltx-core`, `av`, `opencv-python` | High-level inference workflows [packages/ltx-pipelines/docs/installation.md:72-84]() |
| **ltx-trainer** | `ltx-core`, `accelerate`, `optimum-quanto`, `bitsandbytes` | Training orchestration [packages/ltx-trainer/pyproject.toml:10-21]() |

**Sources:** [packages/ltx-core/pyproject.toml:1-31](), [packages/ltx-trainer/pyproject.toml:1-42]()

---

## Step 3: Download Required Model Assets

### 3.1 Core Assets Mapping

The following diagram maps required files to the code classes that load them.

**Figure 3: Asset to Code Entity Mapping**
```mermaid
graph LR
    subgraph "HuggingFace Assets"
        ["ltx-2.5-22b-distilled-transformer-bf16.safetensors"]
        ["gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"]
        ["ltx-2.5-video-vae-bf16.safetensors"]
    end

    subgraph "Code Loaders"
        ["ltx.loading.sd_ops.SDOps"]
        ["ltx.loading.model_paths.ModelPaths"]
        ["ltx.models.gemma_text_encoder.gemma_text_encoder.GemmaTextEncoder"]
    end

    ["ltx-2.5-22b-distilled-transformer-bf16.safetensors"] --> ["ltx.loading.sd_ops.SDOps"]
    ["ltx.loading.sd_ops.SDOps"] --> ["ltx.loading.model_paths.ModelPaths"]
    ["gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"] --> ["ltx.models.gemma_text_encoder.gemma_text_encoder.GemmaTextEncoder"]
    ["ltx-2.5-video-vae-bf16.safetensors"] --> ["ltx.loading.model_paths.ModelPaths"]
```

### 3.2 Checkpoint Layouts

Every pipeline CLI accepts one of two mutually exclusive path sets [packages/ltx-pipelines/docs/installation.md:40-42]():

*   **Monolith (Legacy):** One large `.safetensors` file plus a HuggingFace Gemma directory [packages/ltx-pipelines/docs/installation.md:44-48]().
*   **Split (Comfy-aligned):** One file per component (Transformer, Text Encoder, Video VAE, Audio VAE). In this mode, HuggingFace sidecars are embedded in the text encoder file, so no `--gemma-root` is required [packages/ltx-pipelines/docs/installation.md:52-68]().

**Sources:** [packages/ltx-pipelines/docs/installation.md:13-68]()

---

## Step 4: Environment Verification

### 4.1 Basic Verification Command

Use the `--help` flag on any pipeline module to verify that the environment is correctly set up and all dependencies are discoverable.

```bash
# Verify ltx-pipelines and ltx-core
python -m ltx_pipelines.distilled --help
```

### 4.2 Common Issues

*   **Transformers Version:** `ltx-core` requires `transformers>=5.8.0,<5.15`. Version 5.15.0 is known to be incompatible with Gemma 4 text encoder building [packages/ltx-core/pyproject.toml:16-21]().
*   **Torch Version:** `ltx-core` requires `torch~=2.7` [packages/ltx-core/pyproject.toml:8-8](). `ltx-trainer` requires `torch>=2.6.0` [packages/ltx-trainer/pyproject.toml:31-31]().
*   **Audio Preprocessing:** Requires `torchcodec>=0.8.1,<1.0.0` to match the torch version for C++ ABI compatibility [packages/ltx-trainer/pyproject.toml:33-37]().
*   **Apple Silicon:** The `mps-sdpa` package is a hard requirement on macOS `arm64` as it is the only viable attention kernel [packages/ltx-core/pyproject.toml:25-30]().

**Sources:** [packages/ltx-core/pyproject.toml:8-31](), [packages/ltx-trainer/pyproject.toml:31-37](), [packages/ltx-pipelines/docs/installation.md:86-86]()

---

# Page: Model Downloads and Assets

# Model Downloads and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This page catalogs all model checkpoints, LoRAs, and external assets required to run LTX-2.5 inference and training. These assets are distributed via HuggingFace and must be downloaded before using the system.

For installation and environment setup, see [Installation and Setup](1.2). For guidance on which pipeline to use with these assets, see [Pipeline Selection Guide](4.1).

---

## Overview of Asset Categories

LTX-2.5 requires several types of assets, each serving a specific purpose in the generation pipeline:

| Asset Category | Purpose | Download Source | Size Range |
|---|---|---|---|
| **Transformer Checkpoints** | 22B parameter audio-video DiT weights | `Lightricks/LTX-2.5` | ~44 GiB |
| **Text Encoder** | Gemma 2 12B backbone + custom projection | `Lightricks/LTX-2.5` | ~25 GiB |
| **VAEs** | Video and Audio latent compression models | `Lightricks/LTX-2.5` | ~1 GiB each |
| **Spatial Upscaler** | Latent-space 2x resolution enhancement | `Lightricks/LTX-2.5` | ~1 GiB |
| **Detailing IC-LoRA** | Required for production-quality DFR outputs | `Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler` | ~1.5 GiB |

**Sources:** [README.md:30-43](), [README.md:73-76]()

---

## Core Model Checkpoints

The main transformer model is available in variants optimized for different inference speeds and quality levels.

### Available Variants

```mermaid
graph TB
    subgraph "Model Checkpoint Variants"
        Dev["ltx-2.5-22b-dev-transformer-bf16.safetensors<br/>Standard quality variant<br/>Optimized for ~40-50 steps"]
        Distilled["ltx-2.5-22b-distilled-transformer-bf16.safetensors<br/>Optimized for 8-step inference<br/>Recommended for DFR"]
    end
    
    subgraph "Pipeline Compatibility"
        DFR["DFRPipeline<br/>(Production Quality)"]
        DistilledPipe["DistilledPipeline<br/>(Fast Prototyping)"]
        Standard["TI2VidTwoStagesPipeline<br/>TI2VidOneStagePipeline"]
    end
    
    Distilled --> DFR
    Distilled --> DistilledPipe
    Dev --> Standard
```

**Asset Selection Decision Matrix**

| Checkpoint | Use Case | VRAM Required | Compatible Pipelines |
|---|---|---|---|
| `ltx-2.5-22b-distilled-transformer-bf16.safetensors` | **Recommended.** Production quality (via DFR) or fast prototyping. | 44GB (BF16) / ~25GB (FP8) | `DFRPipeline`, `DistilledPipeline` |
| `ltx-2.5-22b-dev-transformer-bf16.safetensors` | Standard CFG/STG guided inference. | 44GB (BF16) / ~25GB (FP8) | `TI2VidTwoStagesPipeline`, `TI2VidOneStagePipeline` |

**Sources:** [README.md:30-43](), [README.md:66-69](), [packages/ltx-pipelines/README.md:12-14]()

---

## VAEs and Upscalers

LTX-2.5 utilizes a multi-modal latent space requiring specific encoders and decoders for video and audio.

### Video and Audio VAEs
*   **Video VAE:** `ltx-2.5-video-vae-bf16.safetensors`. Encodes pixels to spatio-temporal latents.
*   **Audio VAE:** `ltx-2.5-audio-vae-bf16.safetensors`. Encodes audio spectrograms to latents.

### Spatial Upscaler
The `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` is a latent-space model used in two-stage pipelines to increase spatial resolution (e.g., from 512px to 1024px) before final VAE decoding.

```mermaid
graph LR
    Input["Low-res Latents<br/>(Stage 1)"]
    Upscaler["LatentUpsamplerConfigurator<br/>(Spatial Upscaler)"]
    Output["High-res Latents<br/>(Stage 2)"]
    
    Input --> Upscaler
    Upscaler --> Output
```

**Sources:** [README.md:37-39](), [packages/ltx-core/README.md:37-41]()

---

## Text Encoder (Gemma)

LTX-2.5 uses a modified Gemma 2 12B architecture. Unlike standard Gemma models, this version includes a custom projection layer to align text embeddings with the LTX-2.5 transformer's latent space.

*   **File:** `gemma4-12b-with-proj-ltx-2.5-bf16.safetensors`
*   **Implementation:** `GemmaTextEncoder` [packages/ltx-core/README.md:40-40]()
*   **Function:** Produces separate embeddings for video and audio conditioning [packages/ltx-core/README.md:40-40]().

**Sources:** [README.md:36-36](), [packages/ltx-core/README.md:40-40]()

---

## DFR and IC-LoRAs

**DFR (Diffusion Fidelity Rendering)** is the production-quality path. It requires the **Distilled Transformer** plus a specialized detailing LoRA.

### Detailing LoRA
*   **Repository:** `Lightricks/LTX-2.5-22b-IC-LoRA-Pixel-Spatial-Upscaler`
*   **File:** `ltx-2.5-22b-ic-lora-pixel-spatial-upscaler-x2-1.0.safetensors`
*   **Usage:** Passed to `DFRPipeline` via the `--detailing-lora` flag [README.md:84-84]().

### IC-LoRA Logic
IC-LoRAs (Image-Conditioned LoRAs) append reference tokens to the transformer input sequence to provide structural or detail guidance.

```mermaid
graph TB
    subgraph "DFR Execution Flow"
        TPath["--transformer-path<br/>(Distilled)"]
        LPath["--detailing-lora<br/>(IC-LoRA)"]
        UPath["--spatial-upsampler-path"]
    end
    
    subgraph "Code Implementation"
        DFRPipe["ltx_pipelines.dfr_pipeline"]
        Builder["SingleGPUModelBuilder"]
        Fuse["FuseRule / SDOps"]
    end
    
    TPath --> Builder
    LPath --> Builder
    Builder --> Fuse
    Fuse --> DFRPipe
```

**Sources:** [README.md:66-85](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:6-6]()

---

## Loading and Quantization Assets

When loading these assets, the system can apply quantization to fit models into smaller VRAM footprints.

### FP8 Cast Implementation
The `Fp8CastLinear` class [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-104]() allows loading BF16 weights and casting them to FP8 in-memory. This is triggered by the `--quantization fp8-cast` flag.

### Block Streaming
For extremely memory-constrained environments, the system can stream transformer blocks from the CPU or disk using `block_streaming` [packages/ltx-core/README.md:59-59](), allowing the 22B model to run on GPUs with less than 24GB VRAM.

```mermaid
graph LR
    subgraph "Weight Management"
        Disk["Disk / CPU Pinned Memory"]
        GPU["GPU Block Buffer"]
    end
    
    subgraph "Logic"
        Streamer["BlockStreamingWeightSystem"]
        Forward["LTXModel.forward()"]
    end
    
    Disk -- "Load Block N" --> GPU
    GPU -- "Compute" --> Forward
    Forward -- "Next Block" --> Streamer
    Streamer -- "Evict N, Load N+1" --> GPU
```

**Sources:** [README.md:62-62](), [packages/ltx-core/README.md:11-11](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-130]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This document describes the high-level architecture of the LTX-2 audio-video generation system, including its asymmetric dual-stream transformer design, component organization, and data flow. For detailed implementation of specific components, see [LTX-Core Package](#3). For inference pipeline implementations, see [LTX-Pipelines Package](#4). For training infrastructure, see [LTX-Trainer Package](#5).

## Purpose and Scope

This page provides an architectural overview of the LTX-2 system, explaining:

- The four-package monorepo structure and separation of concerns.
- The asymmetric dual-stream transformer architecture (approx. 22B parameters total).
- Core design principles: multi-modal joint modeling, two-stage generation, and memory-efficient inference.
- Component hierarchy and how models, encoders, and diffusion components integrate.
- High-level data flow from input to output.

This document focuses on architectural patterns and component relationships rather than implementation details. For specific model implementations, configuration systems, or training procedures, refer to the respective package-specific pages.

---

## Monorepo Package Architecture

The LTX-2 repository is organized as a monorepo containing packages with distinct responsibilities. This separation enables independent development cycles while sharing common infrastructure.

### Package Structure and Dependencies

```mermaid
graph TB
    subgraph "Monorepo [LTX-2]"
        subgraph "Core [ltx-core]"
            CoreModels["model/<br/>LTXModel<br/>VideoEncoder/VideoDecoder<br/>AudioEncoder/AudioDecoder<br/>SpatialUpsampler"]
            CoreText["text_encoders/gemma/<br/>GemmaTextEncoder<br/>GemmaFeatureExtractorV1/V2"]
            CoreComponents["components/<br/>LTX2Scheduler<br/>MultiModalGuider<br/>GaussianNoiser<br/>VideoPatchifier/AudioPatchifier"]
            CoreLoader["loader/<br/>SingleGPUModelBuilder<br/>ModelConfigurator<br/>SDOps"]
        end
        
        subgraph "Pipelines [ltx-pipelines]"
            TwoStage["ti2vid_two_stages.py<br/>TI2VidTwoStagesPipeline"]
            Distilled["distilled.py<br/>DistilledPipeline"]
            ICLora["ic_lora.py<br/>ICLoraPipeline"]
            A2Vid["a2vid_two_stage.py<br/>A2VidPipelineTwoStage"]
            DFR["dfr_pipeline.py<br/>DFRPipeline"]
            PipelineBlocks["blocks/<br/>PromptEncoder<br/>DiffusionStage<br/>VideoDecoder"]
        end
        
        subgraph "Trainer [ltx-trainer]"
            TrainerMain["ltxv_trainer.py<br/>LtxvTrainer"]
            TrainData["scripts/<br/>process_dataset.py<br/>process_videos.py<br/>process_captions.py"]
            TrainConfig["config.py<br/>ModelConfig<br/>LoraConfig<br/>TrainingConfig"]
        end

        subgraph "Kernels [ltx-kernels]"
            CUDAKernels["all2all_cpp<br/>ops_cpp<br/>blockwise_cpp<br/>nvfp4_cpp"]
        end
    end
    
    CoreModels --> TwoStage
    CoreModels --> Distilled
    CoreModels --> TrainerMain
    
    CoreText --> TwoStage
    CoreText --> TrainerMain
    
    CoreComponents --> TwoStage
    CoreComponents --> TrainerMain
    
    CoreLoader --> PipelineBlocks
    PipelineBlocks --> TwoStage
    
    CUDAKernels --> CoreComponents
    CUDAKernels --> PipelineBlocks
    CUDAKernels --> CoreModels
```

### Package Responsibilities

| Package | Purpose | Key Components |
|---------|---------|----------------|
| **ltx-core** | Foundation layer providing model definitions, diffusion utilities, and loading infrastructure. [packages/ltx-core/README.md:1-13]() | `LTXModel`, `VideoEncoder`, `VideoDecoder`, `AudioEncoder`, `AudioDecoder`, `GemmaTextEncoder`, `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser`, `VideoPatchifier`, `AudioPatchifier`, `SingleGPUModelBuilder` |
| **ltx-pipelines** | High-level inference implementations for production use. [packages/ltx-pipelines/README.md:1-14]() | `TI2VidTwoStagesPipeline`, `DistilledPipeline`, `DFRPipeline`, `ICLoraPipeline`, `A2VidPipelineTwoStage`, `PromptEncoder`, `DiffusionStage` |
| **ltx-trainer** | Training infrastructure and dataset preprocessing. | `LtxvTrainer`, `ModelConfig`, `LoraConfig`, `TrainingConfig`, `process_dataset.py`, `process_videos.py`, `process_captions.py` |
| **ltx-kernels** | Custom CUDA extensions for performance optimization (SP, FP8, NVFP4, fused ops). | `all2all_cpp`, `ops_cpp`, `blockwise_cpp`, `nvfp4_cpp` |

**Sources:**
- [packages/ltx-core/README.md:1-13]()
- [packages/ltx-pipelines/README.md:1-27]()

---

## Asymmetric Dual-Stream Transformer

The core of LTX-2 is an asymmetric dual-stream diffusion transformer that jointly models video and audio distributions. The 22B-parameter model allocates parameters asymmetrically to reflect the different information densities of video and audio.

### LTXModel Architecture

The `LTXModel` class [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143]() implements a stack of `BasicAVTransformerBlock` layers that process video and audio through separate but interconnected streams.

```mermaid
graph TB
    subgraph "Input Preparation"
        VideoLatent["Video Latents<br/>from VideoEncoder"]
        AudioLatent["Audio Latents<br/>from AudioEncoder"]
        TextVideo["video_context<br/>from GemmaTextEncoder"]
        TextAudio["audio_context<br/>from GemmaTextEncoder"]
    end
    
    subgraph "Patchification Layer"
        VideoPatch["VideoPatchifier.to_sequence()"]
        AudioPatch["AudioPatchifier.to_sequence()"]
    end
    
    subgraph "LTXModel [model/transformer/model.py]"
        subgraph "Block [BasicAVTransformerBlock]"
            VideoStream["Video Stream<br/>attn1, attn2, ff"]
            AudioStream["Audio Stream<br/>audio_attn1, audio_attn2, audio_ff"]
            
            SelfAttn["Self-Attention<br/>attn1 (Video)<br/>audio_attn1 (Audio)"]
            TextCrossAttn["Text Cross-Attention<br/>attn2 (Video)<br/>audio_attn2 (Audio)"]
            AVCrossAttn["Bidirectional Cross-Attention<br/>audio_to_video_attn<br/>video_to_audio_attn"]
            FFN["Feed-Forward Networks<br/>ff (Video)<br/>audio_ff (Audio)"]
        end
    end
    
    subgraph "Unpatchification Layer"
        VideoUnpatch["VideoPatchifier.to_spatial()"]
        AudioUnpatch["AudioPatchifier.to_spatial()"]
    end
    
    VideoLatent --> VideoPatch
    AudioLatent --> AudioPatch
    
    VideoPatch --> VideoStream
    AudioPatch --> AudioStream
    TextVideo --> VideoStream
    TextAudio --> AudioStream
    
    VideoStream --> SelfAttn
    AudioStream --> SelfAttn
    SelfAttn --> TextCrossAttn
    TextCrossAttn --> AVCrossAttn
    AVCrossAttn --> FFN
    
    VideoStream --> VideoUnpatch
    AudioStream --> AudioUnpatch
```

### Parameter Allocation and Configuration

The model is instantiated via configurators like `LTXModelConfigurator` [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-72](), which defines dimensions for both modalities:

| Component | Video Stream | Audio Stream | Notes |
|-----------|--------------|--------------|-------|
| Hidden Dimension | 4096 (approx) | 2048 (approx) | `inner_dim` vs `audio_inner_dim` [packages/ltx-core/src/ltx_core/model/transformer/model.py:101,114]() |
| Attention Heads | 32 | 32 | `num_attention_heads` vs `audio_num_attention_heads` [packages/ltx-core/src/ltx_core/model/transformer/model.py:100,113]() |
| AdaLN Table | `scale_shift_table` | `audio_scale_shift_table` | Modulation for MSA and MLP [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:124,149]() |
| Cross-Modal AdaLN | `scale_shift_table_a2v_ca_video` | `scale_shift_table_a2v_ca_audio` | Modulation for cross-modal attention [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:176,177]() |

### BasicAVTransformerBlock Processing Flow

Each `BasicAVTransformerBlock` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-185]() implements the following sequential operations:

1. **Video/Audio Self-Attention**: `attn1` for video and `audio_attn1` for audio. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:102,127]()
2. **Text Cross-Attention**: `attn2` for video context and `audio_attn2` for audio context. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:112,137]()
3. **Bidirectional Audio-Video Cross-Attention**: 
   - `audio_to_video_attn`: Queries from video, K/V from audio. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:153]()
   - `video_to_audio_attn`: Queries from audio, K/V from video. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:165]()
4. **Feed-Forward Networks (FFN)**: `ff` for video and `audio_ff` for audio. [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:122,147]()

**Sources:**
- [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143]()
- [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-185]()

---

## Core Design Principles

LTX-2's architecture is built on fundamental design principles, detailed in [Core Design Principles](#2.1):

### 1. Multi-modal Joint Modeling
The system models video and audio simultaneously within a single transformer, ensuring temporal synchronization between visual and auditory cues. [README.md:9]()

### 2. Multi-Stage Generation and DFR
The architecture supports different quality/speed tradeoffs:
- **Distilled Pipeline**: Fast 8-step inference. [README.md:64]()
- **DFR (Diffusion Fidelity Rendering)**: The production-quality path using a detailing IC-LoRA, extra generated keyframes, and a spatial detailing pass. [README.md:66-68]()
- **Spatial Upsampling**: Use of a `SpatialUpsampler` for resolution enhancement. [README.md:55]()

### 3. Advanced Inference Optimization
The architecture supports extensive optimization:
- **Quantization**: Support for `fp8-cast`, `fp8-scaled-mm`, and `nvfp4` (Blackwell). [packages/ltx-core/README.md:58]() [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-118]()
- **Block Streaming**: Loading only necessary transformer blocks sequentially to run large models on limited VRAM. [packages/ltx-core/README.md:59]()
- **Multi-GPU Latency Reduction**: Sequence Parallelism (SP) and Tiled Data Parallelism (TDP). [packages/ltx-pipelines/README.md:48]()

**Sources:**
- [README.md:9-89]()
- [packages/ltx-core/README.md:1-62]()
- [packages/ltx-pipelines/README.md:1-48]()

---

## Data Flow Architecture

For a deep dive into how data moves through the system, see [Data Flow and Latent Space](#2.2).

### Generation Flow Diagram

```mermaid
graph LR
    subgraph "Conditioning"
        Prompt["Text Prompt"]
        ImgCond["Image Condition<br/>(Optional)"]
    end

    subgraph "Encoding Space"
        Gemma["GemmaTextEncoder"]
        VEncoder["VideoEncoder"]
    end

    subgraph "Latent Space (Diffusion)"
        Transformer["LTXModel<br/>(Denoising Loop)"]
        Scheduler["LTX2Scheduler"]
    end

    subgraph "Decoding Space"
        VDecoder["VideoDecoder<br/>(DiffVAE / NADiffusionDecoder)"]
        ADecoder["AudioDecoder"]
        Vocoder["Vocoder"]
    end

    Prompt --> Gemma
    ImgCond --> VEncoder
    Gemma --> Transformer
    VEncoder --> Transformer
    Scheduler --> Transformer
    Transformer --> VDecoder
    Transformer --> ADecoder
    ADecoder --> Vocoder
    VDecoder --> Output["Final MP4"]
    Vocoder --> Output
```

### Key Data Interfaces
- **Modality Objects**: The `LTXModel.forward()` method accepts `Modality` objects containing tokens and conditioning contexts. [packages/ltx-core/src/ltx_core/model/transformer/model.py:168]()
- **TransformerArgs**: Internal representation of attention masks, RoPE frequencies, and indices. [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:21]()
- **Video VAE**: The latest version includes a high-quality `NADiffusionDecoder` (Neighborhood Attention Diffusion Decoder). [packages/ltx-core/README.md:37]()

**Sources:**
- [packages/ltx-core/src/ltx_core/model/transformer/model.py:168]()
- [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:21]()
- [packages/ltx-core/README.md:34-42]()

---

# Page: Core Design Principles

# Core Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/model/transformer/model.py](packages/ltx-core/src/ltx_core/model/transformer/model.py)
- [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py](packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py)
- [packages/ltx-core/src/ltx_core/model/transformer/transformer.py](packages/ltx-core/src/ltx_core/model/transformer/transformer.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



## Purpose and Scope

This document describes the fundamental design principles that govern the LTX-2 architecture. It covers the multi-modal design philosophy, two-stage generation pattern, modular package organization, latent space operations, and control mechanisms. These principles inform all implementation decisions across inference and training.

For detailed implementation of specific components, see:
- Model architecture details: [LTXModel [packages/ltx-core/src/ltx_core/model/transformer/model.py:42-153]](), [Video VAE [packages/ltx-core/README.md:37-37]](), [Audio VAE [packages/ltx-core/README.md:38-38]]()
- Pipeline implementations: [Pipeline Selection Guide [packages/ltx-pipelines/README.md:42-42]]()
- Training systems: [Training Implementation [packages/ltx-trainer/README.md:54-54]]()

---

## 1. Multi-Modal Architecture

LTX-2 implements a unified transformer that processes video and audio as distinct but synchronized modalities. Each modality maintains its own processing pipeline with dedicated self-attention, cross-attention to text, and feed-forward layers. Audio-visual synchronization is achieved through bidirectional cross-modal attention layers defined in `BasicAVTransformerBlock` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:87-208]().

### Multi-Modal Transformer Structure

```mermaid
graph TB
    subgraph Input["Input Processing"]
        TextPrompt["Text Prompt"]
        ImageCond["Image/Video<br/>Conditioning"]
        AudioCond["Audio<br/>Conditioning"]
        
        TextPrompt --> GemmaEnc["GemmaTextEncoder"]
        ImageCond --> VideoVAE["VideoEncoder"]
        AudioCond --> AudioVAE["AudioEncoder"]
        
        GemmaEnc --> VideoEmbed["video_embeddings"]
        GemmaEnc --> AudioEmbed["audio_embeddings"]
        VideoVAE --> VideoLatent["video_latent"]
        AudioVAE --> AudioLatent["audio_latent"]
    end
    
    subgraph Transformer["BasicAVTransformerBlock (N layers)"]
        subgraph VideoBranch["Video Branch"]
            VidSelfAttn["attn1<br/>(video self-attention)"]
            VidCrossAttn["attn2<br/>(video×text cross-attention)"]
            VidFF["ff<br/>(video feed-forward)"]
        end
        
        subgraph AudioBranch["Audio Branch"]
            AudSelfAttn["audio_attn1<br/>(audio self-attention)"]
            AudCrossAttn["audio_attn2<br/>(audio×text cross-attention)"]
            AudFF["audio_ff<br/>(audio feed-forward)"]
        end
        
        subgraph CrossModal["Cross-Modal Attention"]
            A2V["audio_to_video_attn<br/>(Q: video, KV: audio)"]
            V2A["video_to_audio_attn<br/>(Q: audio, KV: video)"]
        end
    end
    
    subgraph Output["Output Decoding"]
        VidLatOut["video_latent_out"]
        AudLatOut["audio_latent_out"]
        
        VidLatOut --> VideoDecoder["VideoDecoder"]
        AudLatOut --> AudioDecoder["AudioDecoder"]
        AudioDecoder --> Vocoder["Vocoder"]
        
        VideoDecoder --> VideoFrames["video_frames"]
        Vocoder --> AudioWaveform["audio_waveform"]
    end
    
    VideoEmbed --> Transformer
    AudioEmbed --> Transformer
    VideoLatent -.conditioning.-> Transformer
    AudioLatent -.conditioning.-> Transformer
    
    Transformer --> VidLatOut
    Transformer --> AudLatOut
```

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:87-208](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:42-153]()

### Key Design Characteristics

| Aspect | Implementation | Purpose |
|--------|---------------|---------|
| **Separate Modality Branches** | Each `BasicAVTransformerBlock` contains distinct `attn1`, `attn2`, `ff` for video and `audio_attn1`, `audio_attn2`, `audio_ff` for audio [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:102-150]() | Independent processing allows modality-specific optimization and enables video-only or audio-only generation. |
| **Bidirectional Cross-Modal Attention** | `audio_to_video_attn` (video queries, audio keys/values) and `video_to_audio_attn` (audio queries, video keys/values) [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:152-175]() | Synchronizes temporal features between modalities for coherent audio-visual generation. |
| **Separate VAE Encoders/Decoders** | `VideoEncoder`/`VideoDecoder` for video, `AudioEncoder`/`AudioDecoder` + vocoder for audio [packages/ltx-core/README.md:37-39]() | Each modality has optimized compression ratios and reconstruction quality. |
| **Independent Text Embeddings** | Text encoder produces separate embeddings for video and audio conditioning [packages/ltx-core/README.md:40-40]() | Allows modality-specific semantic conditioning via `caption_projection` and `audio_caption_projection` [packages/ltx-core/src/ltx_core/model/transformer/model.py:74-75](). |
| **Asymmetric Stream Design** | Video stream (~14B params) vs Audio stream (~5B params) [packages/ltx-core/README.md:36-36]() | Allocates model capacity proportionally to the complexity of the modality. |

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:87-208](), [packages/ltx-core/README.md:30-41](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:48-81]()

### Attention Flow Pattern

Within each `BasicAVTransformerBlock`, the processing path differs based on the `LTXModelType` [packages/ltx-core/src/ltx_core/model/transformer/model.py:30-40](). In `AudioVideo` mode, the following operations execute:

```mermaid
graph LR
    subgraph VideoPath["Video Processing Path"]
        V_Input["video_x"] --> V_SA["Self-Attention<br/>(attn1)"]
        V_SA --> V_CA["Text Cross-Attention<br/>(attn2)"]
        V_CA --> V_A2V["Audio→Video Cross-Attention<br/>(audio_to_video_attn)"]
        V_A2V --> V_FF["Feed-Forward<br/>(ff)"]
        V_FF --> V_Output["video_x + residuals"]
    end
    
    subgraph AudioPath["Audio Processing Path"]
        A_Input["audio_x"] --> A_SA["Self-Attention<br/>(audio_attn1)"]
        A_SA --> A_CA["Text Cross-Attention<br/>(audio_attn2)"]
        A_CA --> A_V2A["Video→Audio Cross-Attention<br/>(video_to_audio_attn)"]
        A_V2A --> A_FF["Feed-Forward<br/>(audio_ff)"]
        A_FF --> A_Output["audio_x + residuals"]
    end
    
    V_Output -.provides KV.-> A_V2A
    A_Output -.provides KV.-> V_A2V
```

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:152-175](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:129-133]()

Each attention operation uses AdaLN (Adaptive Layer Normalization) modulation controlled by timestep embeddings via `scale_shift_table` parameters [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:125-150](). The cross-modal attention gates are independently controlled via `scale_shift_table_a2v_ca_video` and `scale_shift_table_a2v_ca_audio` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:177-178]().

---

## 2. Two-Stage Generation Pattern

The recommended architecture for production-quality generation separates semantic generation from spatial refinement. This pattern is utilized by high-level pipelines like `TI2VidTwoStagesPipeline` [packages/ltx-pipelines/README.md:9-13]().

### Two-Stage Architecture

```mermaid
graph TB
    Input["User Input<br/>(prompt, images, audio)"]
    
    subgraph Stage1["Stage 1: Semantic Generation"]
        S1_Encode["Encode at H/2 × W/2"]
        S1_Noise["Initialize Noise Latent<br/>(GaussianNoiser)"]
        S1_Denoise["Denoising Loop<br/>(Euler/Res2s sampler)"]
        S1_Guide["Full Guidance<br/>(MultiModalGuider)"]
        S1_Model["LTXModel + Base LoRAs"]
        
        Input --> S1_Encode
        S1_Encode --> S1_Noise
        S1_Noise --> S1_Denoise
        S1_Model --> S1_Denoise
        S1_Guide --> S1_Denoise
        
        S1_Denoise --> S1_VidLat["video_latent<br/>(H/2 × W/2)"]
        S1_Denoise --> S1_AudLat["audio_latent"]
    end
    
    subgraph InterStage["Inter-Stage Processing"]
        S1_VidLat --> Upsampler["SpatialUpsampler<br/>(2× or 1.5×)"]
        Upsampler --> S2_VidLat["upsampled_video_latent<br/>(H × W)"]
        
        S1_AudLat --> S2_AudLat["audio_latent<br/>(unchanged)"]
    end
    
    subgraph Stage2["Stage 2: Detail Refinement"]
        S2_Encode["Re-encode at H × W"]
        S2_Denoise["Denoising Loop<br/>(4-8 steps)"]
        S2_Guide["Simplified Guidance"]
        S2_Model["LTXModel + Distilled LoRA"]
        
        S2_VidLat --> S2_Denoise
        S2_AudLat --> S2_Denoise
        S2_Encode --> S2_Denoise
        S2_Model --> S2_Denoise
        S2_Guide --> S2_Denoise
        
        S2_Denoise --> S2_VidOut["refined_video_latent"]
        S2_Denoise --> S2_AudOut["refined_audio_latent"]
    end
    
    subgraph Decode["Decoding"]
        S2_VidOut --> VidDecoder["VideoDecoder"]
        S2_AudOut --> AudDecoder["AudioDecoder + Vocoder"]
        
        VidDecoder --> FinalVid["video_frames"]
        AudDecoder --> FinalAud["audio_waveform"]
    end
```

**Sources:** [packages/ltx-pipelines/README.md:9-15](), [packages/ltx-core/README.md:41-41]()

### Stage Characteristics

| Property | Stage 1 | Stage 2 |
|----------|---------|---------|
| **Resolution** | Lower (e.g. H/2 × W/2) | Target (e.g. H × W) |
| **Primary Task** | Semantic generation, temporal coherence | Detail refinement, sharpening |
| **Steps** | 30-40 (standard) | 8 (distilled) [packages/ltx-pipelines/README.md:12-12]() |
| **LoRAs** | Base LoRAs (camera control, IC-LoRA) | Distilled LoRA [packages/ltx-pipelines/README.md:26-26]() |
| **Upscaler** | N/A | `SpatialUpsampler` [packages/ltx-core/README.md:41-41]() |

**Sources:** [packages/ltx-pipelines/README.md:9-15](), [packages/ltx-core/README.md:41-41]()

---

## 3. Latent Space Operations

All generation, training, and conditioning operations occur in compressed latent space. Data is bundled into a `Modality` dataclass for processing [packages/ltx-core/src/ltx_core/model/transformer/modality.py:11-11]().

### Latent Space Compression Ratios

| Modality | Spatial Compression | Temporal Compression | Implementation |
|----------|---------------------|---------------------|----------------|
| **Video** | 8× (H, W) | 4× (T) | `Video VAE` [packages/ltx-core/README.md:37-37]() |
| **Audio** | N/A | Temporal | `Audio VAE` [packages/ltx-core/README.md:38-38]() |

### Spatial Upsampler Implementation

The `SpatialUpsampler` is a component used to bridge Stage 1 and Stage 2 by upsampling latent representations [packages/ltx-core/README.md:41-41](). It handles the resolution increase before the second-stage refinement.

---

## 4. Modular Package Architecture

The LTX-2 repository follows a monorepo structure with four primary packages [packages/ltx-pipelines/README.md:5-5]():

### Package Responsibilities

| Package | Responsibility | Key Entities |
|---------|---------------|-------------|
| **ltx-core** | Foundational library, raw model definitions, loading logic [packages/ltx-core/README.md:3-3]() | `LTXModel`, `VideoEncoder`, `LTX2Scheduler`, `SingleGPUModelBuilder` |
| **ltx-pipelines** | High-level inference pipelines for video generation [packages/ltx-pipelines/README.md:3-3]() | `TI2VidTwoStagesPipeline`, `DistilledPipeline`, `DFRPipeline` |
| **ltx-trainer** | Training and fine-tuning system [packages/ltx-trainer/README.md:1-1]() | `LtxvTrainer`, `ValidationSampler`, `TrainingStrategy` |
| **ltx-kernels** | Custom CUDA/C++ extensions for performance [packages/ltx-core/README.md:58-58]() | `all2all_cpp`, `nvfp4_cpp`, `blockwise_cpp` |

**Sources:** [packages/ltx-pipelines/README.md:1-5](), [packages/ltx-core/README.md:1-15]()

### Code Entity Association

```mermaid
graph TD
    subgraph CoreEntities["ltx-core"]
        M1["LTXModel<br/>(transformer/model.py)"]
        M2["VideoEncoder<br/>(video_vae)"]
        M3["AudioEncoder<br/>(audio_vae)"]
        L1["SingleGPUModelBuilder<br/>(loader)"]
        Q1["build_policy<br/>(quantization/fp8_scaled_mm.py)"]
    end
    
    subgraph PipelineEntities["ltx-pipelines"]
        P1["TI2VidTwoStagesPipeline<br/>(ti2vid_two_stages.py)"]
        P2["DistilledPipeline<br/>(distilled.py)"]
        P3["DFRPipeline<br/>(dfr_pipeline.py)"]
    end
    
    subgraph TrainerEntities["ltx-trainer"]
        T1["LtxvTrainer"]
        T2["TrainingStrategy"]
    end
    
    M1 --> P1
    M1 --> T1
    L1 --> P1
    Q1 --> L1
```

**Sources:** [packages/ltx-core/README.md:30-66](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:42-42](), [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:128-128]()

---

## 5. Guidance and Control Mechanisms

LTX-2 provides multiple mechanisms for controlling generation, primarily through `Guiders` [packages/ltx-core/README.md:46-46]() and various LoRA adapters.

### LoRA Ecosystem

LTX-2 supports extensive control via LoRA adapters:
- **Fast Generation**: Distilled LoRA for fast Stage 2 refinement [packages/ltx-pipelines/README.md:26-26]().
- **Conditioning Control**: IC-LoRAs for video-to-video transformations and conditioning [packages/ltx-pipelines/README.md:9-10]().
- **Camera Control**: Specific LoRAs for dolly, jib, and static camera movements.
- **Detailing**: Detailing LoRAs used in the DFR (Diffusion Fidelity Rendering) pipeline [packages/ltx-pipelines/README.md:33-33]().

### Quantization and Optimization

For memory-efficient inference, `ltx-core` provides multiple quantization backends [packages/ltx-core/README.md:120-147]():
- **FP8 Scaled MM**: Uses PyTorch's `torch._scaled_mm` for efficient FP8 matrix multiplication with per-tensor scaling [packages/ltx-core/README.md:123-126]().
- **FP8 Cast**: nn.Linear storing weights in fp8, upcasting to input dtype during forward [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-104]().
- **NVFP4**: Support for Blackwell-specific 4-bit quantization via `ltx-kernels` [packages/ltx-core/README.md:14-14]().
- **Block Streaming**: Streams transformer blocks through the GPU one at a time to handle models larger than available VRAM [packages/ltx-core/README.md:59-60]().

The `SingleGPUModelBuilder` handles the fusion of LoRAs and application of quantization policies during the model build process [packages/ltx-core/README.md:62-95]().

**Sources:** [packages/ltx-core/README.md:62-147](), [packages/ltx-pipelines/README.md:10-15](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-130]()

---

# Page: Data Flow and Latent Space

# Data Flow and Latent Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py](packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This document traces the complete data flow through the LTX-2 audio-video generation system, from raw inputs (video pixels, audio waveforms, text prompts) through encoding, transformer processing, and decoding to final outputs. Each stage shows tensor shape transformations and the specific code components responsible for processing.

## Overview: Complete Data Pipeline

The LTX-2 system processes data through seven main stages: text encoding, latent initialization, VAE encoding, patchification, transformer denoising, unpatchification, and VAE decoding. The system maintains separate but synchronized processing streams for video and audio modalities within an asymmetric dual-stream architecture.

### Natural Language to Code Entity Mapping

The following diagram bridges natural language concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["Text Prompt"]
        VIDEO["Video Input"]
        AUDIO["Audio Input"]
    end

    subgraph "Code Entity Space"
        G_ENC["GemmaTextEncoder"]
        V_VAE["VideoEncoder / VideoDecoder"]
        A_VAE["AudioEncoder / AudioDecoder"]
        TRANSFORMER["LTXModel / BasicAVTransformerBlock"]
        PATCH["VideoLatentPatchifier / AudioPatchifier"]
        MOD["Modality"]
    end

    PROMPT -->|"Tokenized & Encoded"| G_ENC
    VIDEO -->|"Compressed to Latents"| V_VAE
    AUDIO -->|"Compressed to Latents"| A_VAE
    G_ENC -->|"Cross-Attention Conditioning"| TRANSFORMER
    V_VAE -->|"Patchified to Tokens"| PATCH
    A_VAE -->|"Patchified to Tokens"| PATCH
    PATCH -->|"Packaged for Model"| MOD
    MOD -->|"Processed by"| TRANSFORMER
```
**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/model.py:29-38](), [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:150-173]()

## Text Encoding: Gemma Text Encoder

Text prompts are processed by the `GemmaTextEncoder` to produce modality-specific embeddings. The encoder generates separate context embeddings for video and audio, enabling specialized modality conditioning.

- **Video Context:** Typically 4096 dimensions.
- **Audio Context:** Typically 2048 dimensions.

The `LTXModel` uses these via `caption_projection` and `audio_caption_projection` to align text features with the transformer's internal dimensions.

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/model.py:47-76]()

## Encoding Stage: VAE Compression

### Video VAE Encoding

The `VideoEncoder` compresses video pixels into a latent representation. The total compression is determined by an initial spatial patchify operation followed by sequential compression blocks [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:150-153]().

**Compression Ratios:**
- **Initial Patchify:** `patch_size=4` reduces H and W by 4x [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:152]().
- **Temporal Compression:** Standard configuration uses blocks like `compress_time_res` resulting in `F' = 1 + (F-1)/8` (8x compression) [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:161-162]().
- **Spatial Compression:** Standard configuration uses blocks resulting in `H' = H/32` and `W' = W/32` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:161-162]().
- **Latent Channels:** 128 [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:174]().

**Latent Shape Calculation:**
The `VideoLatentShape.from_pixel_shape` method implements the logic for calculating latent dimensions from pixel inputs [packages/ltx-core/src/ltx_core/types.py:74-89]().
- `frames = (pixel_frames - 1) // 8 + 1`
- `height = pixel_height // 32`
- `width = pixel_width // 32`

**Constraint:** Input must have `1 + 8*k` frames (e.g., 1, 9, 17, 25, 33...) to satisfy the causal temporal compression [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:170]().

**Sources:** [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:150-173](), [packages/ltx-core/src/ltx_core/types.py:19-36](), [packages/ltx-core/src/ltx_core/types.py:74-89]()

### Audio VAE Encoding

The Audio VAE encoder compresses mel spectrograms into audio latents.

- **Input:** Mel spectrogram `[B, mel_bins, T]`.
- **Latent Shape:** `(batch, channels, frames, mel_bins)` [packages/ltx-core/src/ltx_core/types.py:100-109]().
- **Compression:** Audio latents are calculated based on duration, sample rate, and a downsample factor (typically 4) [packages/ltx-core/src/ltx_core/types.py:131-147]().

**Sources:** [packages/ltx-core/src/ltx_core/types.py:100-167]()

## Patchification and Latent Space Flow

Patchifiers convert 5D/4D latent tensors into sequence format `[B, seq_len, dim]` for transformer processing.

### Data Flow to Transformer

```mermaid
graph LR
    subgraph "Video Path"
        V_LAT["Video Latents<br/>[B, 128, F', H/32, W/32]"]
        V_PATCH["VideoLatentPatchifier"]
        V_TOK["Video Tokens<br/>[B, N_v, dim]"]
    end

    subgraph "Audio Path"
        A_LAT["Audio Latents<br/>[B, 128, T', F']"]
        A_PATCH["AudioPatchifier"]
        A_TOK["Audio Tokens<br/>[B, N_a, dim]"]
    end

    subgraph "Transformer Input"
        MOD["Modality Class"]
        LTX["LTXModel.forward()"]
    end

    V_LAT --> V_PATCH --> V_TOK --> MOD
    A_LAT --> A_PATCH --> A_TOK --> MOD
    MOD --> LTX
```

**Implementation Details:**
- **VideoLatentPatchifier:** Uses `einops.rearrange` to convert `[B, C, F, H, W]` to sequence `[B, (F H W), (C P1 P2 P3)]` [packages/ltx-core/src/ltx_core/components/patchifiers.py:27-39]().
- **Coordinates:** Patchifiers provide grid bounds (e.g., `[B, 3, num_patches, 2]` for video) used for positional encoding and RoPE [packages/ltx-core/src/ltx_core/components/patchifiers.py:64-134]().
- **Pixel Mapping:** `get_pixel_coords` maps latent bounds back to pixel coordinates, accounting for `causal_fix` where the first frame is treated differently in temporal compression [packages/ltx-core/src/ltx_core/components/patchifiers.py:137-169]().

**Sources:** [packages/ltx-core/src/ltx_core/components/patchifiers.py:11-169](), [packages/ltx-core/src/ltx_core/types.py:186-212]()

## Transformer Processing: Dual-Stream Flow

The `LTXModel` implements an asymmetric dual-stream architecture with bidirectional cross-modal attention.

### Block Architecture

The `BasicAVTransformerBlock` orchestrates the interaction between modalities:
1.  **Self-Attention:** Video attends to video, Audio attends to audio.
2.  **Text Cross-Attention:** Both modalities attend to their respective text context embeddings.
3.  **Cross-Modal Attention:** Bidirectional attention between video and audio streams allowing joint modeling.

### Conditioning and Guidance

The flow is conditioned via:
- **AdaLN-Single:** Timestep and text embeddings modulate layer normalization parameters. `AdaLayerNormSingle` computes scale/shift values from integrated embeddings [packages/ltx-core/src/ltx_core/model/transformer/model.py:162]().
- **Flexible Conditioning:** Training and inference can be conditioned on various inputs like `first_frame`, `prefix`, `suffix`, `mask`, or `spatial_crop` [packages/ltx-trainer/src/ltx_trainer/config.py:22-113](). These are managed through `LatentState` which tracks `latent`, `denoise_mask`, and `clean_latent` [packages/ltx-core/src/ltx_core/types.py:186-212]().

### Quantization in Data Flow
To optimize memory during the transformer forward pass, LTX-2 supports **FP8 Cast**. In this mode, specific linear layers (like attention projections and feed-forward networks) store weights in `float8_e4m3fn`. During the forward pass, these weights are upcast to the input's dtype (e.g., `bfloat16`), optionally using stochastic rounding via Triton kernels [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-117]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/model.py:122-143](), [packages/ltx-trainer/src/ltx_trainer/config.py:22-161](), [packages/ltx-core/src/ltx_core/types.py:186-212](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-165]()

## Decoding and Upsampling

After denoising, the tokens are unpatchified and decoded back to pixel/waveform space.

1.  **Unpatchification:** Reverses the sequence-to-spatial mapping. For video, it rearranges `[B, (F H W), D]` back to `[B, C, F, H, W]` [packages/ltx-core/src/ltx_core/components/patchifiers.py:41-62]().
2.  **Video Decoding:** `VideoDecoder` converts latents back to pixels.
3.  **Audio Decoding:** `AudioDecoder` converts latents to mel spectrograms, which the **Vocoder** then synthesizes into raw waveforms.

**Sources:** [packages/ltx-core/src/ltx_core/components/patchifiers.py:41-62](), [packages/ltx-core/src/ltx_core/types.py:91-97]()

---

# Page: LTX-Core Package

# LTX-Core Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/pyproject.toml](packages/ltx-core/pyproject.toml)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)
- [packages/ltx-trainer/pyproject.toml](packages/ltx-trainer/pyproject.toml)

</details>



## Purpose and Scope

The `ltx-core` package is the foundational library of the LTX-2 repository, providing the raw model implementations, diffusion components, and loading utilities required for audio-video generation. This package serves as a dependency for both the `ltx-pipelines` package (for inference workflows) and the `ltx-trainer` package (for training and fine-tuning). [packages/ltx-core/README.md:1-5]()

This document provides an overview of the `ltx-core` package structure, organization, and key components. Detailed documentation for specific components is available in the following sub-pages:
- [LTX-2 Transformer](#3.1) — Deep dive into `BasicAVTransformerBlock`, multi-modal attention, and model architecture. Document `LTXModel`, AdaLN, RoPE, perturbations, and the X0/LegacyX0 prediction variants.
- [Video VAE](#3.2) — Document `VideoEncoder` and `VideoDecoder` architecture, tiled processing, and latent compression. Cover `SpatioTemporalScaleFactors`, causal mode, memory-efficient decode, and the new DiffVAE (`NADiffusionDecoder`) with neighborhood attention.
- [Audio VAE and Vocoder](#3.3) — Explain audio encoding/decoding pipeline and vocoder functionality. Document the `AudioEncoder`, `AudioDecoder`, causal convolutions, and the vocoder for waveform synthesis.
- [Gemma Text Encoder](#3.4) — Document `GemmaTextEncoder`, feature extractors (V1/V2), embeddings processing, and the connector architecture that bridges text embeddings to video and audio streams.
- [Spatial Upsampler](#3.5) — Explain the 2x spatial upsampling component used in two-stage pipelines. Document the `LatentUpsamplerConfigurator`, pixel shuffle, blur downsample, and rational resampler.
- [Diffusion Components](#3.6) — Document schedulers, guiders, noisers, and the diffusion process. Cover `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser`, `EulerDiffusionStep`, `Res2sDiffusionStep`, and the `res_2s` second-order sampler.
- [Model Configurators and Loading](#3.7) — Explain how models are instantiated from configs and weights are loaded via `SDOps`. Document `SingleGPUModelBuilder`, `StreamingModelBuilder`, registry, and the safetensors loading pipeline.

**Sources:** [packages/ltx-core/README.md:1-16](), [packages/ltx-core/pyproject.toml:1-5]()

## Package Overview

The `ltx-core` package acts as the foundational layer in the LTX-2 architecture. It provides three primary categories of functionality:

1. **Model Architecture** - Neural network implementations including `LTXModel`, `BasicAVTransformerBlock`, `VideoEncoder`/`VideoDecoder`, `AudioEncoder`/`AudioDecoder`, and `GemmaTextEncoder`. [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-45](), [packages/ltx-core/README.md:34-41]()
2. **Core Utilities** - Diffusion components such as `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser`, and `VideoLatentPatchifier`/`AudioPatchifier`. [packages/ltx-core/README.md:43-49]()
3. **Model Loading & Optimization** - Weight loading via `LTXModelConfigurator`, LoRA fusion through `SingleGPUModelBuilder`, FP8 quantization backends (including `Fp8CastLinear`), and `block_streaming` for low-VRAM execution. [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-16](), [packages/ltx-core/README.md:56-63](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-104]()

The package does not provide end-to-end inference pipelines; instead, it offers modular building blocks that are composed by `ltx-pipelines` for inference and `ltx-trainer` for training.

```mermaid
graph TB
    subgraph External["External Dependencies"]
        PyTorch["PyTorch 2.7<br/>CUDA 13.2"]
        HF["HuggingFace<br/>transformers < 5.15"]
        OTHER["einops, safetensors<br/>accelerate, scipy"]
    end
    
    subgraph Core["ltx-core Package"]
        ModelArch["Model Architecture<br/>BasicAVTransformerBlock<br/>VideoEncoder/Decoder<br/>AudioEncoder/Decoder<br/>GemmaTextEncoder"]
        CoreUtils["Core Utilities<br/>LTX2Scheduler<br/>MultiModalGuider<br/>GaussianNoiser<br/>Patchifiers"]
        ModelLoad["Model Loading & Opt<br/>LTXModelConfigurator<br/>SingleGPUModelBuilder<br/>BlockStreaming<br/>FP8 Quantization"]
    end
    
    subgraph Downstream["Downstream Packages"]
        Pipelines["ltx-pipelines<br/>TI2VidTwoStagesPipeline<br/>ICLoraPipeline<br/>DistilledPipeline"]
        Trainer["ltx-trainer<br/>LtxvTrainer<br/>process_dataset.py"]
    end
    
    PyTorch --> Core
    HF --> Core
    OTHER --> Core
    
    ModelArch --> Pipelines
    CoreUtils --> Pipelines
    ModelLoad --> Pipelines
    
    ModelArch --> Trainer
    CoreUtils --> Trainer
    ModelLoad --> Trainer
```

**Diagram: ltx-core in the LTX-2 Architecture**

**Sources:** [packages/ltx-core/README.md:1-57](), [packages/ltx-core/pyproject.toml:7-21]()

## Directory Structure to Code Entities Mapping

The `ltx-core` package follows a modular directory structure where each subdirectory contains related functionality.

```mermaid
graph TB
    ROOT["packages/ltx-core/"]
    
    SRC["src/ltx_core/"]
    
    COMP["components/<br/>schedulers.py: LTX2Scheduler<br/>guiders.py: MultiModalGuider<br/>noisers.py: GaussianNoiser<br/>patchifiers.py: Patchifier<br/>diffusion_step.py"]
    
    COND["conditioning/<br/>item.py: ConditioningItem<br/>by_keyframe_index.py<br/>by_latent_index.py"]
    
    GUIDE["guidance/<br/>perturbations.py: PerturbationType<br/>BatchedPerturbationConfig"]
    
    LOADER["loader/<br/>lora_fusion.py: apply_loras()<br/>model_builder.py: SingleGPUModelBuilder<br/>sd_ops.py: SDOps"]
    
    MODEL["model/"]
    
    TRANS["transformer/<br/>model.py: LTXModel<br/>transformer.py: BasicAVTransformerBlock<br/>modality.py: Modality<br/>model_configurator.py: LTXModelConfigurator"]
    
    VVAE["video_vae/<br/>VideoAutoencoder<br/>VideoEncoder<br/>VideoDecoder<br/>diffusion_video_decoder.py: NADiffusionDecoder"]
    
    AVAE["audio_vae/<br/>AudioAutoencoder<br/>AudioEncoder<br/>AudioDecoder<br/>Vocoder"]
    
    TEXT["text_encoders/gemma/<br/>GemmaTextEncoder<br/>AVGemmaTextEncoderModel"]
    
    QUANT["quantization/<br/>fp8_cast.py: Fp8CastLinear<br/>policy.py: QuantizationPolicy"]
    
    ROOT --> SRC
    SRC --> COMP
    SRC --> COND
    SRC --> GUIDE
    SRC --> LOADER
    SRC --> MODEL
    SRC --> QUANT
    
    MODEL --> TRANS
    MODEL --> VVAE
    MODEL --> AVAE
    
    SRC --> TEXT
```

**Diagram: ltx-core Directory Structure and Key Classes**

### Directory Descriptions

| Directory | Key Classes | Purpose |
|-----------|-------------|---------|
| `components/` | `LTX2Scheduler`, `MultiModalGuider`, `GaussianNoiser` | Diffusion logic: noise schedules, guidance, and noise application. [packages/ltx-core/README.md:43-49]() |
| `conditioning/` | `ConditioningItem` | Tools for preparing latent states and applying conditioning (image, video, keyframes). [packages/ltx-core/README.md:50-52]() |
| `guidance/` | `BatchedPerturbationConfig`, `PerturbationType` | Perturbation system for control over attention mechanisms. [packages/ltx-core/README.md:52-54]() |
| `loader/` | `SingleGPUModelBuilder`, `SDOps` | Model initialization, LoRA fusion, and weight loading from `.safetensors`. [packages/ltx-core/README.md:56-57](), [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:3-3]() |
| `model/transformer/` | `LTXModel`, `BasicAVTransformerBlock`, `LTXModelConfigurator` | The asymmetric dual-stream LTX-2 transformer implementation. [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-45](), [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-16]() |
| `model/video_vae/` | `VideoEncoder`, `VideoDecoder`, `NADiffusionDecoder` | Video VAE: encodes/decodes video pixels to/from latent space. Includes DiffVAE support. [packages/ltx-core/README.md:37-37]() |
| `model/audio_vae/` | `AudioEncoder`, `AudioDecoder`, `Vocoder` | Audio VAE and neural vocoder for waveform synthesis. [packages/ltx-core/README.md:38-39]() |
| `text_encoders/` | `GemmaTextEncoder` | Gemma-based multilingual encoder for multi-modal conditioning. [packages/ltx-core/README.md:40-40]() |
| `quantization/` | `Fp8CastLinear`, `QuantizationPolicy` | FP8 and blockwise quantization support. [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-104]() |

**Sources:** [packages/ltx-core/README.md:7-13](), [packages/ltx-core/README.md:32-60]()

## Component Interaction Architecture

This diagram maps the high-level component categories to their actual Python modules and shows how they interact during a typical generation process.

```mermaid
graph LR
    subgraph InputProc["Input Processing"]
        INPUT["User Inputs"]
        GemmaEnc["GemmaTextEncoder.encode()"]
        VideoEnc["VideoEncoder.encode()"]
        AudioEnc["AudioEncoder.encode()"]
    end
    
    subgraph DiffSetup["Diffusion Setup"]
        GetSigmas["LTX2Scheduler.get_sigmas()"]
        ApplyNoise["GaussianNoiser.apply_noise()"]
    end
    
    subgraph DenoisingLoop["Denoising Loop"]
        Patchify["VideoLatentPatchifier.patchify()"]
        LTXFwd["LTXModel.forward()"]
        BasicBlock["BasicAVTransformerBlock.forward()"]
        Guide["MultiModalGuider.guide()"]
        EulerStep["EulerDiffusionStep.step()"]
        Unpatchify["Patchifier.unpatchify()"]
    end
    
    subgraph OutputDec["Output Decoding"]
        Upscale["SpatialUpsampler.forward()"]
        VideoDec["VideoDecoder.decode()"]
        NADiffDec["NADiffusionDecoder.decode()"]
        AudioDec["AudioDecoder.decode()"]
        Vocoder["Vocoder.forward()"]
        OUTPUT["Generated Output"]
    end
    
    INPUT --> GemmaEnc
    INPUT --> VideoEnc
    INPUT --> AudioEnc
    
    GemmaEnc --> LTXFwd
    VideoEnc --> ApplyNoise
    AudioEnc --> ApplyNoise
    GetSigmas --> ApplyNoise
    ApplyNoise --> Patchify
    
    Patchify --> LTXFwd
    LTXFwd --> BasicBlock
    BasicBlock --> Guide
    Guide --> EulerStep
    EulerStep --> Unpatchify
    Unpatchify -.->|"loop"| Patchify
    
    Unpatchify --> Upscale
    Upscale --> VideoDec
    Upscale --> NADiffDec
    Upscale --> AudioDec
    AudioDec --> Vocoder
    VideoDec --> OUTPUT
    NADiffDec --> OUTPUT
    Vocoder --> OUTPUT
```

**Diagram: Component Interaction During Inference**

This diagram shows the actual Python classes and methods involved in a generation pipeline. The flow represents how `ltx-pipelines` orchestrates these `ltx-core` components:

1. **Input Processing**: `GemmaTextEncoder` processes text prompts to produce context embeddings for both video and audio branches. [packages/ltx-core/README.md:40-40]()
2. **Diffusion Setup**: `LTX2Scheduler` generates the noise schedule and `GaussianNoiser` initializes noisy latents. [packages/ltx-core/README.md:45-47]()
3. **Denoising Loop**: `Patchifiers` convert spatial latents to sequences. `LTXModel` processes inputs through `BasicAVTransformerBlock` layers. `MultiModalGuider` computes guidance, and `EulerDiffusionStep` updates the sample. [packages/ltx-core/README.md:46-48](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:130-139]()
4. **Output Decoding**: `SpatialUpsampler` optionally upsamples 2×. `VideoDecoder` or `NADiffusionDecoder` (DiffVAE) and `AudioDecoder` convert latents back to pixels/spectrograms, and the `Vocoder` produces the final audio waveform. [packages/ltx-core/README.md:37-41]()

**Sources:** [packages/ltx-core/README.md:32-52](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143]()

## Installation and Build Configuration

The `ltx-core` package is managed through the `uv` build system, optimized for CUDA 13.2. [packages/ltx-core/pyproject.toml:50-52]()

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `torch` | ~=2.7 | Core deep learning framework (CUDA 13.2). [packages/ltx-core/pyproject.toml:8-8]() |
| `torchaudio` | Latest | Audio processing utilities. [packages/ltx-core/pyproject.toml:9-9]() |
| `einops` | Latest | Tensor shape manipulation. [packages/ltx-core/pyproject.toml:13-13]() |
| `transformers` | >=5.8.0, <5.15 | HF transformers library for Gemma 4. [packages/ltx-core/pyproject.toml:21-21]() |
| `safetensors` | Latest | Safe tensor serialization. [packages/ltx-core/pyproject.toml:22-22]() |
| `accelerate` | Latest | Multi-GPU support. [packages/ltx-core/pyproject.toml:23-23]() |
| `natten` | 0.21.7 | Neighborhood Attention for DiffVAE. [packages/ltx-core/pyproject.toml:38-38]() |

### Optimization Backends

- **FP8 Scaled MM**: Uses `torch._scaled_mm` for efficient FP8 matrix multiplication. [packages/ltx-core/README.md:121-123]()
- **FP8 Cast**: `Fp8CastLinear` stores weights in FP8 and upcasts during forward, supporting stochastic rounding via Triton kernels. [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-116]()
- **Block Streaming**: Memory-efficient inference that streams transformer blocks through the GPU one at a time from CPU or disk. [packages/ltx-core/README.md:11-11](), [packages/ltx-core/README.md:59-60]()
- **NVFP4**: Support for Blackwell-native FP4 quantization via `ltx-kernels`. [packages/ltx-core/README.md:58-58]()

**Sources:** [packages/ltx-core/pyproject.toml:1-63](), [packages/ltx-core/README.md:117-124](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:17-52]()

## Summary

The `ltx-core` package provides the fundamental building blocks for LTX-2:
- **Models**: Dual-stream transformer (`LTXModel`), Video/Audio VAEs (including Neighborhood Attention based DiffVAE), and Gemma Text Encoder.
- **Diffusion**: Schedulers, Guiders, and Noisers following a modular protocol-based design.
- **Loading & Efficiency**: Utilities for loading weights via `SingleGPUModelBuilder`, fusing LoRA adapters, multiple FP8/FP4 quantization paths, and block streaming for memory-constrained environments.

For detailed documentation on specific components, refer to the sub-pages linked in the [Purpose and Scope](#purpose-and-scope) section. For pipeline implementations using these components, refer to page 4 (LTX-Pipelines Package). For training workflows, see page 5 (LTX-Trainer Package).

---

# Page: LTX-2 Transformer

# LTX-2 Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/src/ltx_core/loader/fuse_loras.py](packages/ltx-core/src/ltx_core/loader/fuse_loras.py)
- [packages/ltx-core/src/ltx_core/model/transformer/attention.py](packages/ltx-core/src/ltx_core/model/transformer/attention.py)
- [packages/ltx-core/src/ltx_core/model/transformer/model.py](packages/ltx-core/src/ltx_core/model/transformer/model.py)
- [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py](packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py)
- [packages/ltx-core/src/ltx_core/model/transformer/transformer.py](packages/ltx-core/src/ltx_core/model/transformer/transformer.py)

</details>



## Purpose and Scope

This document covers the **LTX-2 Transformer** architecture, the core denoising model in the LTX-2 diffusion pipeline. The transformer processes latent representations of video and audio through a series of multi-modal attention blocks to generate synchronized audio-visual content. It implements an asymmetric dual-stream DiT (Diffusion Transformer) design.

**Scope:** This page focuses on the transformer model architecture, `BasicAVTransformerBlock`, attention mechanisms, RoPE, and adaptive normalization. For information about how the transformer is used within inference pipelines, see [4.1 Pipeline Selection Guide](). For details on training the transformer, see [5.4 Training Implementation]().

---

## Architecture Overview

The LTX-2 Transformer is a **multi-modal diffusion transformer** that operates on latent representations. The architecture consists of a stack of `BasicAVTransformerBlock` layers (typically 48 layers), each processing video and audio tokens while enabling cross-modal communication.

### Model Variants
The model is defined in `LTXModel` [packages/ltx-core/src/ltx_core/model/transformer/model.py:42-42]() and supports three types via the `LTXModelType` enum [packages/ltx-core/src/ltx_core/model/transformer/model.py:30-33]():
- **Audio-Video**: `LTXModelType.AudioVideo` (14B video stream, 5B audio stream).
- **Video-Only**: `LTXModelType.VideoOnly`.
- **Audio-Only**: `LTXModelType.AudioOnly`.

### Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Transformer["Transformer Model"]
        Block["Transformer Block"]
        Normalization["Adaptive Norm"]
        Position["Positional Encoding"]
        ModalityData["Modality Data"]
        Configurator["Model Builder"]
    end

    subgraph "Code Entity Space"
        LTXModel["LTXModel"]
        BasicAVTransformerBlock["BasicAVTransformerBlock"]
        AdaLayerNormSingle["AdaLayerNormSingle"]
        LTXRopeType["LTXRopeType"]
        Modality["Modality"]
        LTXModelConfigurator["LTXModelConfigurator"]
    end

    Transformer -- "implements" --> LTXModel
    Block -- "is defined by" --> BasicAVTransformerBlock
    Normalization -- "uses" --> AdaLayerNormSingle
    Position -- "configured by" --> LTXRopeType
    ModalityData -- "represented as" --> Modality
    Configurator -- "instantiates" --> LTXModelConfigurator
```

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/model.py:30-42](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:87-95](), [packages/ltx-core/src/ltx_core/model/transformer/modality.py:10-41](), [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:12-16]()

---

## Modality and TransformerArgs

Data is passed through the transformer using structured containers to manage the multi-modal state.

### Modality Class
The `Modality` class [packages/ltx-core/src/ltx_core/model/transformer/modality.py:10-41]() bundles:
- `latent`: Patchified tokens of shape `(B, T, D)` [packages/ltx-core/src/ltx_core/model/transformer/modality.py:43-45]().
- `sigma`: Current noise level used for cross-attention timestep calculation [packages/ltx-core/src/ltx_core/model/transformer/modality.py:46-46]().
- `timesteps`: Per-token timestep embeddings [packages/ltx-core/src/ltx_core/model/transformer/modality.py:47-47]().
- `positions`: Coordinates for RoPE, supporting both midpoint derivation and legacy integer indices [packages/ltx-core/src/ltx_core/model/transformer/modality.py:48-51]().
- `context`: Text conditioning embeddings from the prompt encoder [packages/ltx-core/src/ltx_core/model/transformer/modality.py:52-52]().

### TransformerArgs Class
Internal to the transformer forward pass, `TransformerArgs` [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:22-47]() carries the expanded state for a specific modality, including precomputed RoPE frequencies (`positional_embeddings`) and perturbation masks for guidance.

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/modality.py:10-55](), [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:22-47]()

---

## BasicAVTransformerBlock

The `BasicAVTransformerBlock` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:87-95]() is the fundamental unit. It implements an asymmetric dual-stream design where video and audio have separate hidden dimensions and attention heads.

### Block Data Flow

```mermaid
graph TB
    subgraph "BasicAVTransformerBlock.forward"
        subgraph "Video_Stream[video.dim]"
            VSelf["attn1 (Self-Attention)"]
            VText["attn2 (Text Cross-Attention)"]
            VFF["ff (Feed Forward)"]
        end

        subgraph "Audio_Stream[audio.dim]"
            ASelf["audio_attn1 (Self-Attention)"]
            AText["audio_attn2 (Text Cross-Attention)"]
            AFF["audio_ff (Feed Forward)"]
        end

        subgraph "Cross-Modal Bridge"
            A2V["audio_to_video_attn"]
            V2A["video_to_audio_attn"]
        end
        
        VSelf --> VText
        VText --> A2V
        A2V --> VFF
        
        ASelf --> AText
        AText --> V2A
        V2A --> AFF
    end
```

### Key Components
- **Self-Attention**: `attn1` (video) and `audio_attn1` (audio) handle intra-modality spatial and temporal dependencies [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:103-112](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:128-137]().
- **Text Cross-Attention**: `attn2` and `audio_attn2` condition the generation on prompt embeddings [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:113-122](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:138-147]().
- **Cross-Modal Attention**: `audio_to_video_attn` (Video Q, Audio K/V) and `video_to_audio_attn` (Audio Q, Video K/V) synchronize the two streams [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:154-175]().
- **Gated Attention**: Optional gating mechanism `PytorchGatedAttention` [packages/ltx-core/src/ltx_core/model/transformer/ops.py:94-106]() that modulates attention outputs using learned gates.
- **Pluggable Ops**: Attention backends are configurable via `TransformerOpsConfig` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:41-50](), supporting `FlashAttention3` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:150-152](), `FlashAttention4` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:175-177](), and Apple's `MPSSdpaAttention` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:105-124]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:87-186](), [packages/ltx-core/src/ltx_core/model/transformer/ops.py:94-106](), [packages/ltx-core/src/ltx_core/model/transformer/attention.py:105-177]()

---

## Positional Encoding (RoPE)

LTX-2 uses Rotary Positional Embeddings (RoPE). The implementation supports two types defined in `LTXRopeType` [packages/ltx-core/src/ltx_core/model/transformer/rope.py:11-13]():
1. `INTERLEAVED`: Legacy mode.
2. `SPLIT`: Preferred mode for modern LTX-2 checkpoints.

### Midpoint Derivation
If `use_middle_indices_grid` is True, RoPE frequencies are evaluated at the *middle* of the patch range `[start, end)` to produce a smoother signal than indexing by the patch's start [packages/ltx-core/src/ltx_core/model/transformer/rope.py:147-151]().

### Frequency Generation
Frequencies are precomputed based on `positional_embedding_theta` and `max_pos` [packages/ltx-core/src/ltx_core/model/transformer/rope.py:144-159](). The `apply_split_rotary_emb` function handles the complex rotation of query and key tensors using `addcmul_` for efficiency [packages/ltx-core/src/ltx_core/model/transformer/rope.py:43-84]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/rope.py:11-160](), [packages/ltx-core/src/ltx_core/model/transformer/modality.py:21-29]()

---

## Adaptive Layer Normalization (AdaLN)

AdaLN modulates the hidden states based on the diffusion timestep.

- **`AdaLayerNormSingle`**: Used at the input of the transformer to project timesteps into modulation parameters [packages/ltx-core/src/ltx_core/model/transformer/adaln.py:45]().
- **Scale-Shift Tables**: Each `BasicAVTransformerBlock` contains `scale_shift_table` parameters [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:125-125](). These are combined with timestep embeddings to produce the `shift`, `scale`, and `gate` values used by `PytorchAdaZeroFunction` [packages/ltx-core/src/ltx_core/model/transformer/ops.py:50-59]().
- **Prompt AdaLN**: LTX-2.5 supports `use_prompt_adaln_single=False` to drop the timestep-dependence of cross-attention K/V, enabling KV-caching across steps [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:73-75]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/adaln.py:45](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:125-150](), [packages/ltx-core/src/ltx_core/model/transformer/ops.py:50-59](), [packages/ltx-core/src/ltx_core/model/transformer/model_configurator.py:73-75]()

---

## Perturbations and Guidance

The transformer supports a perturbation system for fine-grained control, such as Spatio-Temporal Guidance (STG).

- **`BlockPerturbationsProcessor`**: Prepares per-block masks for self-attention and cross-attention by checking `all_in_batch` and `any_in_batch` flags [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:49-90]().
- **`PerturbationType`**: Defines what to skip or modify (e.g., `SKIP_VIDEO_SELF_ATTN`) [packages/ltx-core/src/ltx_core/guidance/perturbations.py:6-14]().

If a perturbation is active, the block can skip specific attention operations for certain samples in a batch based on `self_attn_all_perturbed` or `cross_attn_skip_all` flags [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:44-46]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/transformer_args.py:49-90](), [packages/ltx-core/src/ltx_core/guidance/perturbations.py:6-14]()

---

## Prediction Variants and Keyframes

The transformer is typically used to predict the denoised latent ($x_0$). 

- **`to_denoised`**: A utility in `ltx_core.utils` [packages/ltx-core/src/ltx_core/utils.py:25-25]() that converts model outputs into the $x_0$ prediction required by solvers.
- **Keyframe Embeddings**: New to LTX-2.5, the transformer can use absolute positional embeddings for generated keyframes if `use_keyframes_abs_pos_embedding` is enabled [packages/ltx-core/src/ltx_core/model/transformer/model.py:80-80](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:158-166]().
- **LoRA Fusion**: LoRAs (like camera control or distilled variants) are fused into the transformer weights using `fuse_lora_weights` [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:119-125](), which aggregates products of LoRA A/B factors [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:99-102]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/model.py:80-166](), [packages/ltx-core/src/ltx_core/utils.py:25-25](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:99-125]()

---

## Compilation and Optimization

LTX-2 supports `torch.compile` and FP8 quantization to improve performance and reduce memory.

- **`compile_transformer`**: Wraps `model.transformer_blocks` with `torch.compile` [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:90-115]().
- **`_SeqDynamicMarkingProcessor`**: A specialized processor that marks sequence dimensions as dynamic using `torch._dynamo.mark_dynamic` so the compiled kernels can handle varying video lengths without recompilation [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:30-88]().
- **FP8 Kernels**: The transformer can use custom kernels from `ltx-kernels` for blockwise quantization and optimized GEMM operations.

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:30-115]()

---

# Page: Video VAE

# Video VAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/src/ltx_core/model/video_vae/conv_video_decoder.py](packages/ltx-core/src/ltx_core/model/video_vae/conv_video_decoder.py)
- [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py](packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py)
- [packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py](packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py)
- [packages/ltx-core/src/ltx_core/model/video_vae/model_configurator.py](packages/ltx-core/src/ltx_core/model/video_vae/model_configurator.py)
- [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py](packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py)

</details>



The Video VAE (Variational Autoencoder) is responsible for compressing video pixels into a compact latent representation and reconstructing them during generation. In LTX-2, the VAE architecture has evolved to include both a traditional convolutional variant and a new high-fidelity **DiffVAE** (Neighborhood Attention Diffusion Decoder). The VAE operates at 32× spatial compression and 8× temporal compression, reducing a typical 512×512×33-frame video to 16×16×5 latent tokens.

---

## Architecture Overview

The Video VAE consists of two primary components: `VideoEncoder` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:150-150]() and a `VideoDecoder` protocol [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:326-326](). 

### VAE Variants

LTX-2 supports two distinct decoder architectures:
1.  **ConvVideoDecoder**: A standard 3D convolutional network using residual blocks and specialized upsampling layers [packages/ltx-core/src/ltx_core/model/video_vae/conv_video_decoder.py:149-149]().
2.  **DiffusionVideoDecoder (DiffVAE)**: A transformer-based decoder using Neighborhood Attention (NATTEN). It treats decoding as a short diffusion process (typically 2 steps) to achieve higher reconstruction fidelity [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:72-72]().

```mermaid
graph TB
    subgraph InputSpace["Pixel Space"]
        PixelVideo["Video Pixels<br/>[B, 3, F, H, W]"]
    end
    
    subgraph VideoVAE["Video VAE Code Entities"]
        Encoder["VideoEncoder class"]
        Latents["Latent Representation<br/>[B, 128, F', H/32, W/32]"]
        
        subgraph DecoderVariants["Decoder Implementations"]
            ConvDec["ConvVideoDecoder"]
            DiffDec["DiffusionVideoDecoder (DiffVAE)"]
        end
    end
    
    subgraph OutputSpace["Pixel Space"]
        ReconVideo["Reconstructed Video<br/>[B, 3, F'', H, W]"]
    end
    
    PixelVideo --> Encoder
    Encoder --> Latents
    Latents --> ConvDec
    Latents --> DiffDec
    ConvDec --> ReconVideo
    DiffDec --> ReconVideo

    subgraph Config["ModelConfigurator Logic"]
        isDiff["is_diffusion_video_vae()"]
        Builder["VideoDecoderConfigurator"]
    end
    
    isDiff -.->|detects class_name| Builder
    Builder -.->|instantiates| ConvDec
    Builder -.->|instantiates| DiffDec
```

**Sources:** [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:150-170](), [packages/ltx-core/src/ltx_core/model/video_vae/model_configurator.py:26-35](), [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:72-105]()

---

## The DiffVAE (DiffusionVideoDecoder)

The `DiffusionVideoDecoder` (also known as `NADiffusionDecoder`) uses a Neighborhood Attention backbone to reconstruct pixels. It consists of four deterministic upsampling stages followed by a fifth diffusion stage [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:75-77]().

### Neighborhood Attention (NATTEN)
The decoder utilizes `NABlock` [packages/ltx-core/src/ltx_core/model/video_vae/transformer/blocks.py:15-15]() and `CombinedDiffusionNABlock` [packages/ltx-core/src/ltx_core/model/video_vae/transformer/blocks.py:90-90]() which restrict attention to a local spatio-temporal neighborhood (e.g., 3x7x7). This provides the benefits of attention while maintaining linear scaling with respect to resolution [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:57-63]().

### Keyframe Context
DiffVAE supports a "dual-stream" decode where a video volume and a stack of keyframe planes are processed together [packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py:2-5](). The `DecodeKeyframes` class manages these planes, ensuring they are spatially cropped and temporally aligned with the video tiles [packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py:28-42]().
*   **Context Slots**: The decoder typically looks at 2 keyframe context slots [packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py:24-24]().
*   **RoPE Alignment**: Both streams share a common temporal origin for Rotary Positional Embeddings to ensure correct cross-stream attention [packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py:121-122]().

**Sources:** [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:72-87](), [packages/ltx-core/src/ltx_core/model/video_vae/keyframes.py:1-25]()

---

## Compression Mechanics

### Block-based Compression
The `VideoEncoder` uses specialized blocks defined in `_make_encoder_block` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:41-50]().

| Block Name | Function | Code Entity |
|------------|----------|-------------|
| `compress_time_res` | 2x temporal reduction | `SpaceToDepthDownsample` (stride 2,1,1) [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:133-141]() |
| `compress_space_res`| 2x spatial reduction | `SpaceToDepthDownsample` (stride 1,2,2) [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:124-132]() |
| `compress_all_res`  | 2x reduction in T, H, W | `SpaceToDepthDownsample` (stride 2,2,2) [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:115-123]() |
| `attn`              | 3D Attention | `AttnBlock3D` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:142-143]() |

### Causal Mode
The VAE supports a **causal mode** for temporal processing. In this mode, convolutions only look at current and past frames [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:160-162](). This is implemented via `CausalConv3d` [packages/ltx-core/src/ltx_core/model/video_vae/convolution.py:45-45]() and is standard for the `ConvVideoDecoder` [packages/ltx-core/src/ltx_core/model/video_vae/conv_video_decoder.py:160-164]().

**Sources:** [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:41-147](), [packages/ltx-core/src/ltx_core/model/video_vae/conv_video_decoder.py:149-165]()

---

## Tiling and Scale Factors

The VAE uses `SpatioTemporalScaleFactors` [packages/ltx-core/src/ltx_core/types.py:15-15]() to track compression ratios across dimensions.

| Dimension | Scale Factor | Latent Math |
|-----------|--------------|-------------|
| **Temporal (T)** | 8 | `1 + (F-1)/8` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:168-168]() |
| **Height (H)** | 32 | `H / 32` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:168-168]() |
| **Width (W)** | 32 | `W / 32` [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:168-168]() |

### Tiled Processing
For high-resolution inference, the VAE supports spatial and temporal tiling via `TilingConfig` [packages/ltx-core/src/ltx_core/tiling.py:27-27]().
*   **Spatial Tiling**: Splitting the H/W dimensions into tiles with overlaps [packages/ltx-core/src/ltx_core/tiling.py:136-136]().
*   **Temporal Tiling**: For causal decoders, temporal tiling is handled via `group_tiles_by_temporal_slice` [packages/ltx-core/src/ltx_core/tiling.py:476-476]().
*   **Diffusion Tiling**: The `DiffusionVideoDecoder` uses specialized tiling logic in `ltx_core.model.video_vae.diffusion_tiling` to handle the NATTEN window constraints and padding [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:84-86]().

**Sources:** [packages/ltx-core/src/ltx_core/model/video_vae/video_vae.py:157-170](), [packages/ltx-core/src/ltx_core/tiling.py:27-35](), [packages/ltx-core/src/ltx_core/model/video_vae/diffusion_video_decoder.py:72-87]()

---

## Memory-Efficient Decoding

To reduce peak VRAM usage, the system provides an optimized `ConvVideoDecoder` path via `enable_memory_efficient_decode` [packages/ltx-core/src/ltx_core/model/video_vae/memory_efficient_decode.py:27-27]().

1.  **Workspace Buffers**: Uses pre-allocated buffers to avoid repeated `torch.cat` or `F.pad` operations during causal convolution [packages/ltx-core/src/ltx_core/model/video_vae/memory_efficient_decode.py:4-7]().
2.  **In-place Operations**: SiLU and PixelNorm are applied in-place on workspace views [packages/ltx-core/src/ltx_core/model/video_vae/memory_efficient_decode.py:12-13]().
3.  **Temporal Chunking**: Large tensors are processed in chunks to keep intermediate activations small [packages/ltx-core/src/ltx_core/model/video_vae/memory_efficient_decode.py:109-109]().

**Sources:** [packages/ltx-core/src/ltx_core/model/video_vae/memory_efficient_decode.py:1-30]()

---

# Page: Audio VAE and Vocoder

# Audio VAE and Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



## Purpose and Scope

This document describes the Audio VAE and Vocoder components in the LTX-2 architecture. The Audio VAE encodes mel spectrograms into a compressed latent representation and decodes them back, while the Vocoder converts mel spectrograms to audio waveforms. These components enable audio generation in the joint audio-video diffusion model.

The audio pipeline features causal convolutions for temporal consistency, a Snake-based activation system for improved waveform modeling, and anti-aliased resampling to minimize artifacts during synthesis.

**Sources:** [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:11-186](), [packages/ltx-core/src/ltx_core/model/audio_vae/resnet.py:1-11]()

---

## Overview

The Audio VAE and Vocoder form the audio encoding-decoding pipeline in LTX-2. Unlike the Video VAE which processes pixel data directly, the audio pipeline operates on mel spectrograms as an intermediate representation before final waveform synthesis.

```mermaid
graph LR
    subgraph "Audio Input Processing"
        WAVE_IN["Audio Waveform<br/>Stereo (2 channels)"]
        MEL["Mel Spectrogram<br/>[B, mel_bins, T]<br/>16 kHz"]
    end
    
    subgraph "Audio VAE (src/ltx_core/model/audio_vae/)"
        ENCODER["AudioEncoder<br/>Compression: 4x temporal<br/>Variable → 16 frequency bins"]
        LATENT["Audio Latents<br/>[B, 8, T/4, 16]<br/>128-dim feature vector"]
        DECODER["AudioDecoder<br/>Expansion: 4x temporal<br/>16 → mel_bins frequency"]
    end
    
    subgraph "Audio Output Processing"
        MEL_OUT["Mel Spectrogram<br/>[B, mel_bins, T*4]"]
        VOCODER["Generator (BigVGAN/HiFi-GAN)<br/>Mel → Waveform<br/>16 kHz → 24 kHz upsampling"]
        WAVE_OUT["Audio Waveform<br/>24 kHz stereo"]
    end
    
    WAVE_IN --> MEL
    MEL --> ENCODER
    ENCODER --> LATENT
    LATENT --> DECODER
    DECODER --> MEL_OUT
    MEL_OUT --> VOCODER
    VOCODER --> WAVE_OUT
```

**Diagram: Audio VAE and Vocoder Pipeline**

The audio processing flow has three main stages:
1. **Pre-VAE**: Waveform to mel spectrogram conversion (external preprocessing, stereo support via channel concatenation).
2. **VAE Encoding/Decoding**: Compression to latent space and back via `AudioEncoder` and `AudioDecoder`. It uses 4× temporal downsampling and maps variable mel bins to 16 fixed frequency bins.
3. **Post-VAE**: A neural vocoder (`Generator`) converts mel spectrograms back to waveforms, performing upsampling and stereo synthesis.

**Sources:** [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:231-245]()

---

## Audio VAE Encoder

The `AudioEncoder` compresses mel spectrograms into a compact latent representation suitable for diffusion modeling.

### Encoder Architecture

```mermaid
graph TB
    INPUT["Mel Spectrogram Input<br/>[B, mel_bins, T]"]
    
    subgraph "AudioEncoder (ltx_core/model/audio_vae/)"
        TEMP_DOWN["Temporal Downsampling<br/>4x compression (T → T/4)"]
        FREQ_COMPRESS["Frequency Compression<br/>mel_bins → 16 fixed bins"]
        LATENT_CHAN["Latent Channels<br/>8 channels"]
    end
    
    OUTPUT["Latent Representation<br/>[B, 8, T/4, 16]"]
    
    INPUT --> TEMP_DOWN
    TEMP_DOWN --> FREQ_COMPRESS
    FREQ_COMPRESS --> LATENT_CHAN
    LATENT_CHAN --> OUTPUT
```

**Diagram: Audio VAE Encoder Data Flow**

### Encoder Specifications

| Property | Value | Description |
|----------|-------|-------------|
| **Input Shape** | `[B, mel_bins, T]` | Batch, frequency bins, time steps |
| **Input Mel Frequency** | 16 kHz | Input mel spectrogram sampling rate |
| **Output Shape** | `[B, 8, T/4, 16]` | Batch, channels, compressed time, fixed frequency bins |
| **Temporal Compression** | 4× | Latent downsample factor |
| **Frequency Bins (Latent)** | 16 | Fixed in latent space |
| **Latent Channels** | 8 | Compressed representation channels |

---

## Audio VAE Decoder

The `AudioDecoder` expands the compressed latent representation back into mel spectrograms.

### Decoder Architecture

```mermaid
graph TB
    LATENT_IN["Latent Input<br/>[B, 8, T, 16]"]
    
    subgraph "AudioDecoder (ltx_core/model/audio_vae/)"
        LATENT_PROC["Latent Processing<br/>8-channel input"]
        FREQ_EXPAND["Frequency Expansion<br/>16 → mel_bins"]
        TEMP_EXPAND["Temporal Expansion<br/>4x upsampling (T → T*4)"]
    end
    
    MEL_OUT["Mel Spectrogram Output<br/>[B, mel_bins, T*4]"]
    
    LATENT_IN --> LATENT_PROC
    LATENT_PROC --> FREQ_EXPAND
    FREQ_EXPAND --> TEMP_EXPAND
    TEMP_EXPAND --> MEL_OUT
```

**Diagram: Audio VAE Decoder Data Flow**

---

## Vocoder and Waveform Synthesis

The Vocoder converts mel spectrograms into audio waveforms. It is implemented in `vocoder.py` and is based on an anti-aliased BigVGAN-style architecture.

### Vocoder Implementation Details

The vocoder uses several specialized components to ensure high-fidelity synthesis:

1.  **Anti-Aliased Resampling**: Uses `LowPassFilter1d` [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:72-101]() and `UpSample1d` [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:103-148]() with Kaiser-windowed sinc filters [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:51-69]() to prevent aliasing artifacts during upsampling.
2.  **Snake Activations**: Implements `Snake` [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:186-218]() and `SnakeBeta` [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:221-255]() periodic activation functions, which are superior for modeling time-domain waveforms compared to standard ReLU.
3.  **Generator**: The `Generator` class [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:332-458]() orchestrates the upsampling layers and residual blocks. It supports an MPS compatibility mode using the `_module_in_fp32` context manager [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:18-35]().

### Vocoder Architecture Diagram

```mermaid
graph TD
    subgraph "Generator (src/ltx_core/model/audio_vae/vocoder.py)"
        G_IN["Input Mel<br/>[B, mel_bins, T]"]
        G_PRE["nn.Conv1d Pre-process"]
        
        subgraph "Upsampling Blocks"
            UP1["UpSample1d + AMPResBlock1"]
            UP2["UpSample1d + AMPResBlock1"]
            UP3["..."]
        end
        
        G_ACT["Activation1d (Snake)"]
        G_POST["nn.Conv1d Post-process"]
        G_OUT["Waveform<br/>[B, 1 or 2, T_wave]"]
    end

    G_IN --> G_PRE
    G_PRE --> UP1
    UP1 --> UP2
    UP2 --> UP3
    UP3 --> G_ACT
    G_ACT --> G_POST
    G_POST --> G_OUT
```

**Diagram: Vocoder Generator Architecture**

| Property | Value | Description |
|----------|-------|-------------|
| **Architecture** | BigVGAN / HiFi-GAN | Anti-aliased neural vocoder |
| **Upsampling Ratios** | Configurable (e.g., `[8, 8, 2, 2]`) | [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:343]() |
| **ResBlock Kernels** | Configurable (e.g., `[3, 7, 11]`) | [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:344]() |
| **Activation** | `Snake` / `SnakeBeta` | Periodic activation for waveforms |
| **Filtering** | Kaiser-sinc | Low-pass filters in `Activation1d` [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:166-184]() |

**Sources:** [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:1-458]()

---

## Compression and Latent Space

The Audio VAE applies temporal and frequency compression to reduce the sequence length for the transformer.

### Latent Space Structure

```mermaid
graph TB
    subgraph "Mel Spectrogram Space"
        MEL_SPACE["Shape: [B, mel_bins, T]<br/>16 kHz sampling rate"]
    end
    
    subgraph "Latent Space"
        LATENT_SPACE["Shape: [B, 8, T/4, 16]<br/>8 learned channels<br/>16 fixed frequency bins<br/>4x temporal compression"]
    end
    
    subgraph "Key Properties"
        PROP1["Temporal Downsample = 4"]
        PROP2["Fixed 16 frequency bins"]
        PROP3["8 latent channels"]
        PROP4["128-dim: 8 × 16 = 128"]
    end
    
    MEL_SPACE -->|"AudioEncoder"| LATENT_SPACE
    LATENT_SPACE -->|"AudioDecoder"| MEL_SPACE
    
    LATENT_SPACE -.-> PROP1
    LATENT_SPACE -.-> PROP2
    LATENT_SPACE -.-> PROP3
    LATENT_SPACE -.-> PROP4
```

**Diagram: Audio Latent Space Structure**

### Feature Vector Dimension

When flattened for transformer processing, each latent token becomes a 128-dimensional feature vector:
- 8 channels × 16 frequency bins = 128 dimensions.
- This mapping allows the audio latent to be treated as a sequence of tokens similar to video patches.

**Sources:** [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:332-350]()

---

## Integration with LTX-2 Pipeline

The Audio VAE and Vocoder integrate with the transformer via patchification.

### Patchification Interface

After encoding, the audio latents `[B, 8, T/4, 16]` are processed for the transformer.

- **Input to Transformer Logic**: `[B, 8, T/4, 16]` - Encoded audio latents.
- **Flattening Operation**: `C * F = 8 * 16 = 128` - Channels × Frequency bins.
- **Sequence Mapping**: Each time step in the latent space (T/4) corresponds to one audio token in the transformer's sequence.

The transformer then processes these tokens using specialized attention mechanisms to maintain cross-modal alignment with video.

**Sources:** [packages/ltx-core/src/ltx_core/model/audio_vae/vocoder.py:231-245]()

---

# Page: Gemma Text Encoder

# Gemma Text Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py](packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This page documents the Gemma text encoding system used in LTX-2 to convert text prompts into embeddings that condition the video/audio generation transformer. The system wraps Google's Gemma language models (Gemma 3 or Gemma 4) and processes hidden states through feature extractors and connectors to produce video and audio embeddings suitable for multimodal generation.

## Purpose and Scope

The Gemma text encoder is responsible for:
- **Tokenizing** text prompts into token IDs using `LTXGemmaTokenizer` [packages/ltx-core/src/ltx_core/text_encoders/gemma/tokenizer.py:18-63]().
- **Encoding** tokens through the Gemma language model backbone to extract hidden states via `LTXGemmaTextEncoder.encode` [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:30-71]().
- **Feature extraction** from multi-layer hidden states using normalization and aggregation [packages/ltx-core/src/ltx_core/text_encoders/gemma/feature_extractor.py:77-129]().
- **Projection** into separate video and audio embedding spaces via `Embeddings1DConnector` [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_connector.py:72-127]().
- **Prompt Enhancement** using Gemma's native generation capabilities to expand simple prompts into detailed descriptions for T2V and I2V tasks [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:92-163]().

This document covers the text encoding components in `ltx-core/src/ltx_core/text_encoders/gemma/`.

## Architecture Overview

The Gemma text encoder system consists of three main layers: the Gemma LLM backbone, feature extraction, and embeddings processing.

**Diagram: Gemma Text Encoder Component Architecture**

```mermaid
graph TB
    subgraph Input["Input Layer"]
        TextPrompt["Text Prompt<br/>(string)"]
        Tokenizer["LTXGemmaTokenizer<br/>tokenizer.py"]
        TokenIDs["Token IDs + Attention Mask<br/>(torch.Tensor)"]
    end
    
    subgraph GemmaBackbone["Gemma LLM Backbone"]
        GemmaModel["Gemma3ForConditionalGeneration<br/>(HuggingFace Transformers)"]
        HiddenStates["Hidden States<br/>[B, T, D] × num_layers"]
    end
    
    subgraph FeatureExtraction["Feature Extraction Layer"]
        V1["FeatureExtractorV1<br/>feature_extractor.py"]
        V2["FeatureExtractorV2<br/>feature_extractor.py"]
        NormV1["Per-segment normalization"]
        NormV2["Per-token RMS normalization"]
        AggregateV1["Single aggregate_embed<br/>(Linear layer)"]
        AggregateV2["Dual aggregate embeds<br/>(video + audio Linear layers)"]
        Features["Video/Audio Features<br/>[B, T, D]"]
    end
    
    subgraph ConnectorLayer["Connector Layer"]
        VideoConn["Embeddings1DConnector<br/>video_connector"]
        AudioConn["Embeddings1DConnector<br/>audio_connector"]
        VideoEmbed["Video Embeddings<br/>[B, T, video_dim]"]
        AudioEmbed["Audio Embeddings<br/>[B, T, audio_dim]"]
    end
    
    subgraph WrapperClasses["Wrapper Classes"]
        TextEncoder["LTXGemmaTextEncoder<br/>base_encoder.py"]
        EmbedProc["EmbeddingsProcessor<br/>embeddings_processor.py"]
    end
    
    TextPrompt --> Tokenizer
    Tokenizer --> TokenIDs
    TokenIDs --> GemmaModel
    GemmaModel --> HiddenStates
    
    HiddenStates --> V1
    HiddenStates --> V2
    
    V1 --> NormV1
    NormV1 --> AggregateV1
    AggregateV1 --> Features
    
    V2 --> NormV2
    NormV2 --> AggregateV2
    AggregateV2 --> Features
    
    Features --> VideoConn
    Features --> AudioConn
    VideoConn --> VideoEmbed
    AudioConn --> AudioEmbed
    
    GemmaModel -.wrapped by.-> TextEncoder
    V1 -.used by.-> EmbedProc
    V2 -.used by.-> EmbedProc
    VideoConn -.owned by.-> EmbedProc
    AudioConn -.owned by.-> EmbedProc
    
    VideoEmbed --> Output["Output: video_enc, audio_enc, attention_mask"]
    AudioEmbed --> Output
```

Sources: [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:30-71](), [packages/ltx-core/src/ltx_core/text_encoders/gemma/feature_extractor.py:77-129](), [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_processor.py:50-116]()

## Core Components

### LTXGemmaTextEncoder

The `LTXGemmaTextEncoder` class wraps the `PreTrainedModel` (typically Gemma 3 or 4). It provides methods for both raw encoding and LLM-based prompt enhancement.

- **`encode(prompts)`**: Tokenizes the input and calls the inner model (`self.model.model`) to skip the `lm_head` logits computation, saving approximately 500 MiB of VRAM. It pads every prompt to `max_length` (1024) [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:49-71]().
- **`enhance_t2v(prompt, ...)`**: Uses a system prompt to expand a user prompt into a more descriptive text for text-to-video generation [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:126-140]().
- **`enhance_i2v(prompt, image, ...)`**: Performs image-conditioned prompt enhancement for image-to-video tasks using a vision-aware system prompt [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:142-163]().
- **`_enhance(...)`**: The internal generation loop. It supports `static_cache` for performance and uses `torch.random.fork_rng` to ensure deterministic generation based on a provided seed [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:92-124]().

Sources: [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/base_encoder.py:30-163]()

### EmbeddingsProcessor

The `EmbeddingsProcessor` manages the bridge between raw LLM hidden states and the LTX-2 Transformer. It handles feature extraction and modality-specific connectors.

- **`process_hidden_states(...)`**: The full inference pipeline. It calls the `feature_extractor`, converts masks to additive form via `convert_to_additive_mask`, and then applies the connectors [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_processor.py:96-116]().
- **`create_embeddings(...)`**: A lower-level method that applies connectors to pre-computed features. It ensures right-padding alignment for the connectors by computing a permutation index via `_compute_right_pad_order` and applying it via `_apply_right_pad_order` [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_processor.py:69-94]().

Sources: [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_processor.py:50-116]()

### Embeddings1DConnector

The `Embeddings1DConnector` is a small transformer-based module that processes sequential embeddings. It includes:
- **Learnable Registers**: Optional parameters (`learnable_registers`) that replace padded tokens to provide additional context capacity [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_connector.py:129-148]().
- **Rotary Positional Encodings (RoPE)**: Applied within the `_BasicTransformerBlock1D` blocks [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_connector.py:168-175]().
- **Transformer Blocks**: `_BasicTransformerBlock1D` instances containing self-attention and feed-forward networks using RMS normalization [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_connector.py:15-69]().

Sources: [packages/ltx-core/src/ltx_core/text_encoders/gemma/embeddings_connector.py:72-183]()

## Feature Extractor Variants

LTX-2 supports two versions of feature extractors, determined by the model configuration in `_create_feature_extractor` [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/encoder_configurator.py:65-101]().

### FeatureExtractorV1 (19B Models)
This version uses a per-segment normalization approach via `_norm_and_concat_padded_batch`. It calculates the masked mean and range for the entire batch/layer and normalizes hidden states before projecting them through a single `aggregate_embed` linear layer [packages/ltx-core/src/ltx_core/text_encoders/gemma/feature_extractor.py:77-97]().

### FeatureExtractorV2 (22B Models)
This version uses per-token RMS normalization (`norm_and_concat_per_token_rms`). It rescales the normalized tokens via `_rescale_norm` before projecting them through dual aggregate embeds: `video_aggregate_embed` and `audio_aggregate_embed` [packages/ltx-core/src/ltx_core/text_encoders/gemma/feature_extractor.py:100-129]().

**Diagram: Feature Extraction Logic**

```mermaid
graph TD
    subgraph HS_Processing["[HS_Processing] Hidden State Processing"]
        HS["hidden_states<br/>tuple of Tensors"]
        Stack["Stack layers<br/>[B, T, D, L]"]
    end

    subgraph V1_Logic["[FeatureExtractorV1]"]
        NormV1["_norm_and_concat_padded_batch"]
        ProjV1["aggregate_embed<br/>Linear(D*L, D)"]
    end

    subgraph V2_Logic["[FeatureExtractorV2]"]
        NormV2["norm_and_concat_per_token_rms"]
        Rescale["_rescale_norm<br/>sqrt(target_dim / source_dim)"]
        ProjV2V["video_aggregate_embed<br/>Linear(D*L, video_inner)"]
        ProjV2A["audio_aggregate_embed<br/>Linear(D*L, audio_inner)"]
    end

    HS --> Stack
    Stack --> V1_Logic
    Stack --> V2_Logic
    
    NormV1 --> ProjV1
    NormV2 --> Rescale
    Rescale --> ProjV2V
    Rescale --> ProjV2A
```

Sources: [packages/ltx-core/src/ltx_core/text_encoders/gemma/feature_extractor.py:12-129](), [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/encoder_configurator.py:65-101]()

## Configuration and Weight Mapping

The system uses `SDOps` to map weights from HuggingFace-style or LTX-specific checkpoints to the internal module structure.

| SDOps Object | Role | Key Mappings |
|--------------|------|--------------|
| `GEMMA_LLM_KEY_OPS` | Maps Gemma LLM weights | `language_model.model.` → `model.model.language_model.` [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/encoder_configurator.py:119-120]() |
| `EMBEDDINGS_PROCESSOR_KEY_OPS` | Maps projection and connector weights | `text_embedding_projection.video_aggregate_embed.` → `feature_extractor.video_aggregate_embed.` [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/encoder_configurator.py:152-153]() |

The `GemmaTextEncoderConfigurator` handles the instantiation of the Gemma model on the `meta` device before weight loading [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/encoder_configurator.py:26-33]().

Sources: [packages/ltx-core/src/ltx_core/text_encoders/gemma/encoders/encoder_configurator.py:107-160]()

---

# Page: Spatial Upsampler

# Spatial Upsampler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



## Purpose and Scope

The **Spatial Upsampler** is a neural network component that performs 2× spatial upsampling of video latents in the LTX-2 generation pipeline. It operates entirely in latent space, converting video latents from half resolution ($H/2 \times W/2$) to full resolution ($H \times W$) between Stage 1 and Stage 2 of two-stage generation pipelines.

This page documents the upsampler's architecture, its role in the two-stage generation pattern, and how it integrates with other components. For information about the overall two-stage generation workflow, see [TI2VidTwoStagesPipeline](). For details about the video latent space and VAE architecture, see [Video VAE]().

---

## Role in Two-Stage Generation

The spatial upsampler bridges Stage 1 and Stage 2 in production-quality generation pipelines. Stage 1 generates semantically coherent video at half the target resolution to reduce computational cost, then the upsampler increases spatial resolution before Stage 2 refines details.

### Two-Stage Pipeline Flow

```mermaid
graph TB
    subgraph "Stage 1: Low Resolution Generation"
        S1Input["Noise Latent<br/>Shape: [B, C, T, H/2, W/2]"]
        S1Denoise["Denoising Loop<br/>30-40 steps with CFG/STG"]
        S1Output["Video Latent<br/>Shape: [B, C, T, H/2, W/2]"]
        
        S1Input --> S1Denoise
        S1Denoise --> S1Output
    end
    
    subgraph "Inter-Stage: Spatial Upsampling"
        VideoEncoder["VideoEncoder<br/>from Video VAE"]
        Upsampler["LatentUpsampler<br/>learned 2x upsampling"]
        UpsampleFunc["upsample_video()<br/>orchestration function"]
        UpOutput["Upsampled Latent<br/>Shape: [B, C, T, H, W]"]
        
        S1Output --> UpsampleFunc
        VideoEncoder --> UpsampleFunc
        Upsampler --> UpsampleFunc
        UpsampleFunc --> UpOutput
    end
    
    subgraph "Stage 2: High Resolution Refinement"
        S2Denoise["Denoising Loop<br/>4-8 steps with distilled LoRA"]
        S2Output["Refined Latent<br/>Shape: [B, C, T, H, W]"]
        
        UpOutput --> S2Denoise
        S2Denoise --> S2Output
    end
```

**Diagram: Spatial Upsampler Position in Two-Stage Pipeline**

Sources: [packages/ltx-core/README.md:41](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

### Why Upsample in Latent Space

Operating in latent space provides significant computational and memory benefits:

| Aspect | Latent Space Upsampling | Pixel Space Upsampling |
|--------|------------------------|------------------------|
| **Data Size** | 128 channels × ($H/2 \times W/2$) → ($H \times W$) | 3 channels × ($8H/2 \times 8W/2$) → ($8H \times 8W$) |
| **Memory** | ~128 MB for 720p 121 frames | ~8 GB for same video |
| **Speed** | Single forward pass (~50ms) | VAE decode + upscale + encode (~2s) |
| **Quality** | Learned from training data | Generic interpolation |

The upsampler is trained to predict high-resolution latent features that the Video VAE can decode into sharp pixel-space videos, rather than simply interpolating existing features.

Sources: [packages/ltx-core/README.md:37-41]()

---

## Architecture and Components

### Core Classes

The spatial upsampler implementation consists of three key components within the `ltx_core.model.upsampler` module:

```mermaid
graph LR
    subgraph "ltx_core.model.upsampler"
        Config["LatentUpsamplerConfigurator<br/>ModelConfigurator protocol"]
        Model["LatentUpsampler<br/>nn.Module with learned layers"]
        Func["upsample_video()<br/>function"]
    end
    
    subgraph "Inputs"
        Latent["video_latent: Tensor<br/>[B, C, T, H/2, W/2]"]
        Encoder["video_encoder: VideoEncoder<br/>from Video VAE"]
        UpsamplerInst["upsampler: LatentUpsampler<br/>model instance"]
    end
    
    subgraph "Output"
        Result["upsampled_latent: Tensor<br/>[B, C, T, H, W]"]
    end
    
    Config -->|"instantiates"| Model
    Latent --> Func
    Encoder --> Func
    UpsamplerInst --> Func
    Func --> Result
```

**Diagram: Spatial Upsampler Code Architecture**

Sources: [packages/ltx-core/README.md:41](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

### LatentUpsampler

The `LatentUpsampler` class is a PyTorch `nn.Module` that implements learned 2× spatial upsampling. It processes video latents through convolutional layers designed to increase spatial resolution while preserving temporal coherence.

**Key characteristics:**
- **Input channels:** 128 (matches Video VAE latent dimension).
- **Output channels:** 128 (maintains latent dimension).
- **Upsampling factor:** 2× in both height and width dimensions.
- **Temporal preservation:** Frame count $T$ remains unchanged.
- **Implementation details:** Utilizes learned operations such as **pixel shuffle**, **blur downsample**, and **rational resamplers** to map low-resolution latent grids to high-resolution grids.

Sources: [packages/ltx-core/README.md:41]()

### LatentUpsamplerConfigurator

The `LatentUpsamplerConfigurator` follows the `ModelConfigurator` protocol to instantiate `LatentUpsampler` from checkpoint files. It reads model architecture parameters from configuration dictionaries and loads pre-trained weights via the `SingleGPUModelBuilder` or `StreamingModelBuilder`.

Sources: [packages/ltx-core/README.md:63-73](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

---

## Integration and Loading

The upsampler is managed via the `ltx_core.loader` system, allowing for flexible loading and optional LoRA fusion.

### Loading Pattern

```mermaid
graph TB
    subgraph "Model Loading Flow"
        Path["Upsampler Path (.safetensors)"]
        Builder["SingleGPUModelBuilder"]
        Config["LatentUpsamplerConfigurator"]
        
        Path --> Builder
        Config --> Builder
        Builder -->|"build(device)"| Model["LatentUpsampler Instance"]
    end
    
    subgraph "Internal Components"
        Model -->|"contains"| PixelShuffle["Pixel Shuffle Layers"]
        Model -->|"contains"| Conv["Convolutional Blocks"]
        Model -->|"contains"| Rational["Rational Resampler"]
    end
```

**Diagram: Upsampler Loading Sequence**

Sources: [packages/ltx-core/README.md:63-73](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

### Factory Usage

The upsampler is typically initialized using the `SingleGPUModelBuilder`:

```python
from ltx_core.loader import SingleGPUModelBuilder
from ltx_core.model.upsampler import LatentUpsamplerConfigurator

builder = SingleGPUModelBuilder(
    model_class_configurator=LatentUpsamplerConfigurator,
    model_path="/path/to/upsampler.safetensors",
)
upsampler = builder.build(device=torch.device("cuda"))
```

**Key behaviors:**
- **Device placement:** Uses the builder to move weights to the target CUDA device during construction [packages/ltx-core/README.md:74-76]().
- **Evaluation mode:** Pipelines typically set the model to `.eval()` mode after building to disable dropout or batch norm updates.
- **Precision:** Supports loading in `bfloat16` or `float32` as specified during the build process.

Sources: [packages/ltx-core/README.md:63-76](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

---

## Memory Management

### Memory-Efficient Pipeline Pattern

The spatial upsampler integrates into a carefully orchestrated memory management strategy within two-stage pipelines. Because the upsampler is only needed between Stage 1 and Stage 2, it is often loaded and then offloaded (or deleted) to save VRAM for the large Transformer models. This is handled by the `gpu_model` context manager in `ltx-pipelines` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:189-200]().

Sources: [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:81-90](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:189-200]()

### VRAM Requirements

| Component | Approximate VRAM | Stage |
|-----------|-----------------|-------|
| **Transformer (Stage 1)** | 6-8 GB | Stage 1 |
| **VideoEncoder** | 2-3 GB | Inter-stage |
| **LatentUpsampler** | 0.5-1 GB | Inter-stage |
| **Transformer (Stage 2)** | 6-8 GB | Stage 2 |

The upsampler's small memory footprint (0.5-1 GB) allows it to remain loaded alongside the VideoEncoder during inter-stage processing without exceeding typical GPU memory budgets.

Sources: [packages/ltx-core/README.md:37-41](), [packages/ltx-core/README.md:119-123]()

---

## Configuration and Checkpoints

### Checkpoint Format

The spatial upsampler checkpoint is typically a `.safetensors` file containing:
- **Model state dict:** Learned convolutional layer weights, pixel shuffle parameters, and resampler coefficients.
- **Architecture metadata:** Channel counts and layer configurations.
- **Compatibility:** Designed to work with the `LatentUpsamplerConfigurator` and `SDOps` remapping [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:24-30]().

The checkpoint is loaded via the `SingleGPUModelBuilder` class using the standard `SDOps` weight loading and remapping pipeline [packages/ltx-core/README.md:63-64]().

Sources: [packages/ltx-core/README.md:63-73](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

---

## Summary

The Spatial Upsampler is a critical component in LTX-2's two-stage generation architecture:

- **Purpose:** 2× spatial upsampling of video latents between pipeline stages.
- **Efficiency:** Operates in compressed latent space rather than pixel space.
- **Architecture:** `LatentUpsampler` neural network with learned upsampling layers (pixel shuffle, blur downsample, rational resamplers).
- **Integration:** Managed by `SingleGPUModelBuilder` and configured via `LatentUpsamplerConfigurator`.
- **Memory:** Lightweight (~0.5-1 GB), fitting comfortably in the gap between heavy transformer execution stages.

By performing learned upsampling in latent space, the spatial upsampler enables high-quality video generation at full resolution while keeping computational costs manageable.

Sources: [packages/ltx-core/README.md:41](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-78]()

---

# Page: Diffusion Components

# Diffusion Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/modality_tiling.py](packages/ltx-core/src/ltx_core/modality_tiling.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



## Purpose and Scope

This page documents the diffusion components in `ltx-core` and `ltx-pipelines` that implement the core diffusion process for audio-video generation. The components are organized into schedulers (sigma generation), guiders (guidance computation), noisers (noise initialization), and diffusion steps (integration methods).

The components are primarily located in [packages/ltx-core/src/ltx_core/components/]() and use Python protocols to define interfaces. This allows pipelines to compose different strategies by passing component instances to denoising functions like `euler_denoising_loop` or `res2s_audio_video_denoising_loop`.

**Sources:** [packages/ltx-core/src/ltx_core/components/protocols.py:1-101](), [packages/ltx-pipelines/src/ltx_pipelines/utils/__init__.py:1-49]()

## Component System Overview

The diffusion components system is built on Python's `Protocol` type hint mechanism, defining structural interfaces that allow implementations to be swapped without modifying pipeline code.

| Component Type | Purpose | Protocol | Key Implementations |
|:---|:---|:---|:---|
| **Schedulers** | Generate sigma (noise level) schedules | `SchedulerProtocol` | `LTX2Scheduler`, `LinearQuadraticScheduler`, `BetaScheduler` |
| **Guiders** | Compute guidance deltas for conditional generation | `GuiderProtocol` | `CFGGuider`, `STGGuider`, `LtxAPGGuider`, `MultiModalGuider` |
| **Noisers** | Initialize latent tensors with noise | N/A (Concrete) | `GaussianNoiser` |
| **Diffusion Steps** | Numerical integration for sample updates | `DiffusionStepProtocol` | `EulerDiffusionStep`, `Res2sDiffusionStep`, `EulerCfgPpDiffusionStep` |

### Protocol Interface Definitions

The interfaces are defined in [packages/ltx-core/src/ltx_core/components/protocols.py]().

*   **`SchedulerProtocol`**: Requires an `execute(steps: int, **kwargs)` method returning a `torch.FloatTensor` of sigmas. [packages/ltx-core/src/ltx_core/components/protocols.py:65-71]()
*   **`GuiderProtocol`**: Requires a `delta(cond, uncond)` method to return guidance deltas and an `enabled()` check. [packages/ltx-core/src/ltx_core/components/protocols.py:74-91]()
*   **`DiffusionStepProtocol`**: Requires a `step(sample, denoised_sample, sigmas, step_index)` method to advance the sample to the next noise level. [packages/ltx-core/src/ltx_core/components/protocols.py:93-101]()

**Sources:** [packages/ltx-core/src/ltx_core/components/protocols.py:1-101]()

## Schedulers

Schedulers control the noise levels (sigmas) used during the diffusion process.

### LTX2Scheduler
The default scheduler for LTX-2. It implements token-count-dependent shifting. The `sigma_shift` is calculated based on the number of latent tokens, allowing the schedule to adapt to different video resolutions or lengths. It also supports "stretching" to ensure the final sigma reaches a specified `terminal` value (default 0.1).
[packages/ltx-core/src/ltx_core/components/schedulers.py:14-58]()

### Other Schedulers
*   **`LinearQuadraticScheduler`**: Transitions from linear steps to quadratic steps based on a noise threshold. [packages/ltx-core/src/ltx_core/components/schedulers.py:60-88]()
*   **`BetaScheduler`**: Samples timesteps from a beta distribution using `scipy.stats.beta.ppf`. [packages/ltx-core/src/ltx_core/components/schedulers.py:91-121]()

**Sources:** [packages/ltx-core/src/ltx_core/components/schedulers.py:1-130]()

## Guidance and Denoisers

The guidance system manages how the model is steered using Classifier-Free Guidance (CFG), Spatio-Temporal Guidance (STG), and Adaptive Projected Guidance (APG).

### Guider Implementations
*   **`CFGGuider`**: Standard Classifier-Free Guidance. Computes `(scale - 1) * (cond - uncond)`. [packages/ltx-core/src/ltx_core/components/guiders.py:11-28]()
*   **`STGGuider`**: Spatio-Temporal Guidance. Computes guidance in the direction of `(pos_denoised - perturbed_denoised)`. [packages/ltx-core/src/ltx_core/components/guiders.py:56-75]()
*   **`LtxAPGGuider`**: Adaptive Projected Guidance. Decomposes the guidance delta into parallel and orthogonal components relative to the conditioned sample to minimize distribution offset. [packages/ltx-core/src/ltx_core/components/guiders.py:78-126]()
*   **`MultiModalGuider`**: A specialized guider that coordinates guidance across multiple modalities (video and audio). It allows for modality-specific guidance scales and handles the merging of deltas. [packages/ltx-core/src/ltx_core/components/guiders.py:134-222]()

### Denoiser Implementations
Denoisers are high-level wrappers that invoke the transformer and guider.
*   **`SimpleDenoiser`**: Single transformer call, no guidance. [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:16-25]()
*   **`GuidedDenoiser`**: Orchestrates complex guidance passes (cond, uncond, perturbed) and modality-specific isolated generation. [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:28-112]()

### Multi-Modal Guidance Data Flow
The following diagram maps the logical denoiser components to the concrete code entities used in the pipeline.

```mermaid
graph TD
    subgraph "Denoiser Logic Space"
        GD["GuidedDenoiser"]
        SD["SimpleDenoiser"]
    end

    subgraph "Code Entity Space"
        G_DENOISE["ltx_pipelines.utils.denoisers.GuidedDenoiser"]
        MM_GUIDER["ltx_core.components.guiders.MultiModalGuider"]
        TRANSFORMER["ltx_core.model.transformer.model.LTXModel"]
        MODALITY["ltx_core.model.transformer.modality.Modality"]
    end

    GD -- "uses" --> MM_GUIDER
    MM_GUIDER -- "invokes" --> TRANSFORMER
    MM_GUIDER -- "manipulates" --> MODALITY
```

**Sources:** [packages/ltx-core/src/ltx_core/components/guiders.py:1-222](), [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:1-112](), [packages/ltx-core/src/ltx_core/model/transformer/modality.py:1-10]()

## Diffusion Steps and Samplers

The diffusion steps implement the numerical integration required to move from $x_t$ to $x_{t-1}$.

### Diffusion Step Classes
*   **`EulerDiffusionStep`**: Standard first-order Euler method. It computes velocity using `to_velocity` and applies `sample + velocity * dt`. [packages/ltx-core/src/ltx_core/components/diffusion_steps.py:25-40]()
*   **`Res2sDiffusionStep`**: A second-order step used for `res_2s` sampling. It involves SDE noise injection via `get_sde_coeff` to produce variance-preserving transitions. [packages/ltx-core/src/ltx_core/components/diffusion_steps.py:43-124]()
*   **`EulerCfgPpDiffusionStep`**: Implements the CFG++ correction, where the ODE derivative is computed from the unconditioned prediction to improve guidance quality. [packages/ltx-core/src/ltx_core/components/diffusion_steps.py:127-164]()

### Sampling Loops
Sampling loops orchestrate the iteration over sigmas.
*   **`euler_denoising_loop`**: Standard first-order loop. [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:25-78]()
*   **`res2s_audio_video_denoising_loop`**: Specialized loop for the `res_2s` second-order sampler, requiring `Res2sDiffusionStep`. [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:143-238]()
*   **`gradient_estimating_euler_denoising_loop`**: Implements velocity correction to speed up convergence by estimating the gradient of the velocity. [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:81-140]()

### Sampler to Step Mapping
This diagram bridges the high-level sampling loop concepts to the specific step implementations in code.

```mermaid
graph LR
    subgraph "Natural Language Space"
        SAMPLER["Denoising Sampler"]
        STEP["Integration Step"]
        SIGMA["Noise Schedule"]
    end

    subgraph "Code Entity Space"
        EULER_LOOP["ltx_pipelines.utils.samplers.euler_denoising_loop"]
        RES2S_LOOP["ltx_pipelines.utils.samplers.res2s_audio_video_denoising_loop"]
        EULER_STEP["ltx_core.components.diffusion_steps.EulerDiffusionStep"]
        RES2S_STEP["ltx_core.components.diffusion_steps.Res2sDiffusionStep"]
        LTX2_SCHED["ltx_core.components.schedulers.LTX2Scheduler"]
    end

    SAMPLER --> EULER_LOOP
    SAMPLER --> RES2S_LOOP
    STEP --> EULER_STEP
    STEP --> RES2S_STEP
    SIGMA --> LTX2_SCHED
    
    EULER_LOOP -- "calls" --> EULER_STEP
    RES2S_LOOP -- "calls" --> RES2S_STEP
```

**Sources:** [packages/ltx-core/src/ltx_core/components/diffusion_steps.py:1-164](), [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:1-238]()

## Noisers and Masking

### GaussianNoiser
The `GaussianNoiser` initializes latents with standard Gaussian noise. It respects the `denoise_mask` within a `Modality`. If a mask is provided, it only applies noise to regions where the mask allows, preserving "clean" latents for tasks like inpainting or image-to-video. [packages/ltx-core/src/ltx_core/components/noisers.py:11-37]()

### Attention Masking
The `ConditioningItemAttentionStrengthWrapper` and `update_attention_mask` utility manage complex self-attention patterns when appending conditioning tokens (like reference frames for IC-LoRA).

*   **`build_attention_mask`**: Constructs a block-diagonal mask of shape `(B, N+M, N+M)`. It ensures that noisy tokens can attend to reference tokens (via the `cross_mask`), but different reference groups do not attend to each other. [packages/ltx-core/src/ltx_core/conditioning/mask_utils.py:136-163]()
*   **`VideoConditionByReferenceLatent`**: Specifically handles IC-LoRA reference tokens. It appends reference tokens to the sequence, translates their positions into the target frame, and applies a `denoise_mask` based on the conditioning `strength`. [packages/ltx-core/src/ltx_core/conditioning/types/reference_video_cond.py:12-102]()
*   **`ConditioningItemAttentionStrengthWrapper`**: A wrapper that separates token layout logic from attention masking. It allows applying a specific `attention_mask` (scalar or tensor) to the tokens generated by an inner conditioning item. [packages/ltx-core/src/ltx_core/conditioning/types/attention_strength_wrapper.py:13-71]()

**Sources:** [packages/ltx-core/src/ltx_core/conditioning/mask_utils.py:1-163](), [packages/ltx-core/src/ltx_core/conditioning/types/attention_strength_wrapper.py:13-71](), [packages/ltx-core/src/ltx_core/conditioning/types/reference_video_cond.py:1-102](), [packages/ltx-core/src/ltx_core/components/noisers.py:1-37]()

---

# Page: Model Configurators and Loading

# Model Configurators and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py](packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This document describes the configuration-driven model instantiation and weight loading system used throughout LTX-2. It covers the `ModelConfigurator` protocol, `SDOps` weight mapping, `SingleGPUModelBuilder`, and the registry system for weight caching.

## Purpose and Scope

The configurator and loading system provides a uniform mechanism for:
- Instantiating models from configuration dictionaries stored in checkpoints [packages/ltx-core/src/ltx_core/loader/helpers.py:41-47]().
- Loading and remapping weights from various formats (ComfyUI, HuggingFace) via `SDOps` [packages/ltx-core/src/ltx_core/loader/sd_ops.py:61-68]().
- Applying LoRA adapters on top of base weights during the build process [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:87-119]().
- Integrating module-level mutations (e.g., quantization) via `ModuleOps` [packages/ltx-core/src/ltx_core/loader/module_ops.py:1-10]().
- Caching weights across multiple model instances via a `Registry` [packages/ltx-core/src/ltx_core/loader/registry.py:11-21]().
- Enabling memory-efficient execution via block streaming [packages/ltx-core/README.md:59-60]().

## Configuration-Driven Instantiation Pattern

LTX-2 models are instantiated using a two-step process: configuration parsing followed by weight loading. Each model type has a corresponding configurator class implementing the `ModelConfigurator` protocol [packages/ltx-core/src/ltx_core/model/model_protocol.py:24-31]().

### System Architecture to Code Entity Mapping

The following diagram bridges high-level loading concepts to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Checkpoint Space"
        SFT[".safetensors file"]
        Metadata["Header Metadata"]
    end

    subgraph "Code Entity Space: Loading & Remapping"
        Loader["SafetensorsModelStateDictLoader"]
        SDOps["SDOps"]
        ApplySD["apply_to_key_value()"]
    end

    subgraph "Code Entity Space: Model Construction"
        Builder["SingleGPUModelBuilder"]
        Meta["create_meta_model()"]
        Configurator["LTXModelConfigurator"]
        ModuleOps["ModuleOps"]
    end

    Metadata --> Configurator
    Configurator --> Meta
    Meta --> Builder
    SFT --> Loader
    Loader --> SDOps
    SDOps --> ApplySD
    ApplySD --> Builder
    ModuleOps --> Builder
    Builder --> FinalModel["LTXModel (Initialized)"]
```
**Sources:** [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:191-215](), [packages/ltx-core/src/ltx_core/loader/helpers.py:50-62](), [packages/ltx-core/src/ltx_core/loader/sft_loader.py:48-67]()

## Model Builders

LTX-2 provides two primary builder implementations for different hardware constraints.

### SingleGPUModelBuilder
The `SingleGPUModelBuilder` is the standard implementation for building PyTorch models residing on a single GPU [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:122-143](). It uses an immutable builder pattern, where methods like `lora()` or `with_sd_ops()` return a new instance of the builder with updated parameters [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:238-256]().

#### The Build Pipeline
The `build()` method orchestrates the following flow [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:191-215]():
1. **Config Retrieval**: Reads the model configuration from the checkpoint metadata using `read_model_config` [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:193]().
2. **Meta Instantiation**: Creates the model on the `meta` device using `create_meta_model`, applying any requested `ModuleOps` [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:195-199]().
3. **Weight Loading**: Calls `_load_model_weights` to fetch the state dict, apply `SDOps`, and fuse LoRAs [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:204-206]().
4. **Finalization**: Checks for uninitialized parameters (remaining on `meta` device) via `_check_uninitialized` and moves the model to the target `device` and `dtype` [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:208-214]().

### StreamingModelBuilder
For environments with limited VRAM, `StreamingModelBuilder` enables memory-efficient inference by streaming transformer blocks through the GPU one at a time from pinned CPU buffers or directly from disk [packages/ltx-core/README.md:59-60](). This is particularly useful for the 19B parameter dual-stream transformer on consumer hardware.

**Sources:** [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:191-215](), [packages/ltx-core/src/ltx_core/loader/helpers.py:11-17](), [packages/ltx-core/README.md:59-60]()

## LoRA Loading and Fusion

LoRAs are integrated during the build process. The system supports memory-efficient loading by staging LoRA weights on the CPU before fusion [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:138-141]().

### Fusion Pipeline to Code Entities

```mermaid
graph LR
    subgraph "Input"
        LPath["LoraPathStrengthAndSDOps"]
    end
    
    subgraph "Processing"
        LoadSD["load_state_dict()"]
        Apply["apply_loras()"]
        Rule["FuseRule"]
    end
    
    subgraph "Target"
        MetaModel["meta_model.load_state_dict()"]
    end

    LPath --> LoadSD
    LoadSD --> Apply
    Rule --> Apply
    Apply --> MetaModel
```

- **CPU Staging**: By default, `lora_load_device` is `torch.device("cpu")` to reduce peak GPU memory usage during fusion [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:165]().
- **Weight Remapping**: Each LoRA can have its own `SDOps` for key remapping (e.g., `LTXV_LORA_COMFY_RENAMING_MAP`) [packages/ltx-core/src/ltx_core/loader/sd_ops.py:135-137]().
- **In-place Fusion**: Base weights and LoRAs are combined using `apply_loras` and loaded into the meta model using `load_state_dict(..., assign=True)` [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:109-119]().

**Sources:** [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:87-119](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:10-15]()

## Weight Remapping with SDOps

`SDOps` (State Dict Operations) provides a functional API for transforming state dict keys and values during the loading pipeline. This allows the core model to remain agnostic to external checkpoint formats like ComfyUI.

| Operation | Description | Code Reference |
| :--- | :--- | :--- |
| `with_matching` | Filters keys by prefix, suffix, or substring. | [packages/ltx-core/src/ltx_core/loader/sd_ops.py:76-80]() |
| `with_replacement` | Performs string replacement on keys. | [packages/ltx-core/src/ltx_core/loader/sd_ops.py:70-74]() |
| `with_kv_operation` | Applies custom logic to both key and tensor value (e.g., FP8 downcasting). | [packages/ltx-core/src/ltx_core/loader/sd_ops.py:89-99]() |
| `apply_to_key` | Evaluates the chain of renames for a single key. | [packages/ltx-core/src/ltx_core/loader/sd_ops.py:101-122]() |

### FP8 and Quantization Ops
The `SDOps` system is also used to apply quantization policies at load time. For example, `_naive_weight_or_bias_downcast` is used within `SDOps` to convert `bf16` weights to `float8_e4m3fn` as they are read from the safetensors file [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:55-59]().

**Sources:** [packages/ltx-core/src/ltx_core/loader/sd_ops.py:61-131](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:55-59]()

## Registry and Weight Caching

The `Registry` protocol defines a cache for loaded state dicts and model shells to avoid redundant I/O [packages/ltx-core/src/ltx_core/loader/registry.py:11-21]().

- **`ModelRegistry`**: The default implementation. It can cache model shells (uninitialized meta models) and state dicts [packages/ltx-core/src/ltx_core/loader/registry.py:37-43]().
- **Cache Keying**: Registry entries are keyed by the source path and the applied `SDOps`. If the same model is requested with different `SDOps` (e.g., one with FP8 casting and one without), they are treated as distinct entries [packages/ltx-core/src/ltx_core/loader/registry.py:46-50]().
- **Memory Management**: In `SingleGPUModelBuilder`, the registry defaults to `cache_models=True` and `cache_weights=False` to save memory while speeding up repeated meta-model creation [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:164]().

**Sources:** [packages/ltx-core/src/ltx_core/loader/registry.py:11-53](), [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:164]()

---

# Page: LTX-Pipelines Package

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

# Page: Pipeline Selection Guide

# Pipeline Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/docs/pipeline-selection.md](packages/ltx-pipelines/docs/pipeline-selection.md)
- [packages/ltx-pipelines/docs/pipelines.md](packages/ltx-pipelines/docs/pipelines.md)

</details>



## Purpose and Scope

This page provides guidance for selecting the appropriate pipeline implementation from the `ltx-pipelines` package based on your generation requirements. The LTX-2 repository includes specialized pipeline implementations optimized for different use cases, quality-speed trade-offs, and conditioning scenarios. These pipelines abstract away the complexity of the diffusion process, model loading, and memory management [packages/ltx-pipelines/docs/pipeline-selection.md:9-12]().

The recommended production path for high-fidelity rendering is the **DFR (Diffusion Fidelity Rendering)** pipeline, which replaces the legacy two-stage patterns for top-tier results [packages/ltx-pipelines/docs/pipeline-selection.md:38-45]().

**Sources:** [packages/ltx-pipelines/docs/pipeline-selection.md:9-12](), [packages/ltx-pipelines/docs/pipeline-selection.md:38-45]()

---

## Decision Framework

The following decision tree helps determine which pipeline to use based on your specific requirements:

```mermaid
flowchart TD
    Start["Generation Task"]
    
    Q_Edit{"Existing video to modify?"}
    Q_Audio{"Audio drives generation?"}
    Q_HDR{"Need HDR / EXR I/O?"}
    Q_V2V{"Reference video for V2V?"}
    Q_Keyframe{"Multiple keyframes<br/>to interpolate?"}
    Q_Speed{"Need maximum speed?"}
    Q_Prod{"Need production quality<br/>or high FPS?"}
    
    Retake["RetakePipeline<br/>(Regenerate time region)"]
    A2Vid["A2VidPipelineTwoStage<br/>(Audio-to-video)"]
    HDR["HDRICLoraPipeline<br/>(LogC3/EXR flow)"]
    ICLora["ICLoraPipeline<br/>(Video-to-video)"]
    Keyframe["KeyframeInterpolationPipeline<br/>(Interpolation)"]
    Distilled["DistilledPipeline<br/>(8-step starting point)"]
    DFR["DFRPipeline<br/>(Production Path)"]
    TwoStage["TI2VidTwoStagesPipeline<br/>(Guided CFG/STG)"]
    
    Start --> Q_Edit
    Q_Edit -->|Yes| Retake
    Q_Edit -->|No| Q_Audio
    Q_Audio -->|Yes| A2Vid
    Q_Audio -->|No| Q_HDR
    Q_HDR -->|Yes| HDR
    Q_HDR -->|No| Q_V2V
    Q_V2V -->|Yes| ICLora
    Q_V2V -->|No| Q_Keyframe
    Q_Keyframe -->|Yes| Keyframe
    Q_Keyframe -->|No| Q_Speed
    Q_Speed -->|Yes| Distilled
    Q_Speed -->|No| Q_Prod
    Q_Prod -->|Yes| DFR
    Q_Prod -->|No| TwoStage
```

**Sources:** [packages/ltx-pipelines/docs/pipeline-selection.md:5-36]()

---

## Pipeline Comparison Matrix

| Pipeline | Source Module | Stages | Multimodal Guidance | Upsampling | Conditioning | Best For |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DFRPipeline** | `dfr_pipeline` | 2+ | ❌ | Spatial + Temporal | Image + Keyframe Slots | **Production quality** [packages/ltx-pipelines/docs/pipeline-selection.md:45]() |
| **DistilledPipeline** | `distilled` | 2 | ❌ | ✅ | Image | Fastest inference [packages/ltx-pipelines/docs/pipeline-selection.md:44]() |
| **TI2VidTwoStages** | `ti2vid_two_stages` | 2 | ✅ | ✅ | Image | Guided CFG/STG [packages/ltx-pipelines/docs/pipeline-selection.md:46]() |
| **TI2VidTwoStagesHQ**| `ti2vid_two_stages_hq`| 2 | ✅ | ✅ | Image | `res_2s` sampler [packages/ltx-pipelines/docs/pipeline-selection.md:47]() |
| **ICLoraPipeline** | `ic_lora` | 2 | ✅ | ✅ | Image + Video | Video-to-video [packages/ltx-pipelines/docs/pipeline-selection.md:49]() |
| **KeyframeInterpolation**| `keyframe_interpolation`| 2 | ✅ | ✅ | Keyframes | Animation [packages/ltx-pipelines/docs/pipeline-selection.md:50]() |
| **A2VidPipeline** | `a2vid_two_stage` | 2 | ✅ | ✅ | Audio + Image | Audio-driven video [packages/ltx-pipelines/docs/pipeline-selection.md:51]() |
| **RetakePipeline** | `retake` | 1 | ✅ | ❌ | Source Video | Regional regeneration [packages/ltx-pipelines/docs/pipeline-selection.md:52]() |
| **HDRICLoraPipeline** | `hdr_ic_lora` | 2 | ❌ | ✅ | Video | HDR IC-LoRA flow [packages/ltx-pipelines/docs/pipeline-selection.md:53]() |
| **DubItPipeline** | `dub_it` | 2 | ✅ | ✅ | Video + Audio | Lip-syncing [packages/ltx-pipelines/docs/pipeline-selection.md:54]() |
| **T2AOneStage** | `t2a_one_stage` | 1 | Audio only | ❌ | Text | Text-to-audio [packages/ltx-pipelines/docs/pipeline-selection.md:55]() |

**Sources:** [packages/ltx-pipelines/docs/pipeline-selection.md:42-55]()

---

## Technical Architecture and Implementation

The following diagram maps high-level pipeline concepts to the code entities and classes that implement them:

```mermaid
flowchart TB
    subgraph "DFR Flow (dfr_pipeline.py)"
        DFR_M["DFRPipeline"]
        DFR_Grid["dfr_layout Canvas"]
        DFR_Detail["Detailing Pass"]
        DFR_Temp["Temporal Upscaling Rounds"]
        
        DFR_M --> DFR_Grid
        DFR_Grid --> DFR_Detail
        DFR_Detail --> DFR_Temp
    end
    
    subgraph "Distilled Flow (distilled.py)"
        D_Main["DistilledPipeline"]
        D_Denoiser["SimpleDenoiser"]
        D_Schedule["DISTILLED_SIGMAS (8 Steps)"]
        
        D_Main --> D_Denoiser
        D_Denoiser --> D_Schedule
    end
    
    subgraph "Conditioning Logic (conditioning.py)"
        C_Slots["Generated Keyframe Slots"]
        C_Mask["Noise Mask Conditioning"]
        C_Ref["Reference Video Conditioning"]
    end
    
    DFR_M -.-> C_Slots
    D_Main -.-> C_Mask
```

**Sources:** [packages/ltx-pipelines/docs/pipelines.md:45-54](), [packages/ltx-pipelines/docs/pipelines.md:123-146](), [packages/ltx-pipelines/docs/pipeline-selection.md:45]()

---

## Detailed Pipeline Selection

### 1. Production Quality: DFRPipeline
**Implementation:** `ltx_pipelines.dfr_pipeline` [packages/ltx-pipelines/docs/pipelines.md:13]().

The **Diffusion Fidelity Rendering (DFR)** pipeline is the recommended production path. It utilizes a distilled checkpoint combined with a spatial detailing pass and optional temporal upscaling rounds (2x/4x) [packages/ltx-pipelines/docs/pipeline-selection.md:45](). It introduces the `dfr_layout` canvas coordinate system and uses [generated keyframe slots](conditioning.md#generated-keyframe-slots) for enhanced temporal stability [packages/ltx-pipelines/docs/pipeline-selection.md:45]().

### 2. Guided Generation: TI2VidTwoStages (HQ)
**Implementation:** `ltx_pipelines.ti2vid_two_stages` and `ltx_pipelines.ti2vid_two_stages_hq` [packages/ltx-pipelines/docs/pipelines.md:11-23]().

*   **TI2VidTwoStagesPipeline**: Standard two-stage generation with Stage 1 (low-res) using multimodal guidance (CFG/STG) and Stage 2 (upsampling) using a distilled LoRA [packages/ltx-pipelines/docs/pipelines.md:13]().
*   **TI2VidTwoStagesHQPipeline**: Uses the `res_2s` second-order sampler instead of Euler, allowing for fewer steps with comparable or higher quality [packages/ltx-pipelines/docs/pipelines.md:25]().

### 3. Speed Optimized: DistilledPipeline
**Implementation:** `ltx_pipelines.distilled` [packages/ltx-pipelines/docs/pipelines.md:49]().

This pipeline is the fastest starting point, utilizing a fixed 8-step schedule for Stage 1 and 4 steps for Stage 2 [packages/ltx-pipelines/docs/pipelines.md:51](). It uses the `SimpleDenoiser` and requires no guidance [packages/ltx-pipelines/docs/pipeline-selection.md:44]().

### 4. Specialized Use Cases
*   **ICLoraPipeline**: Best for video-to-video transformations. It requires an IC-LoRA trained model and can only be used with a distilled base [packages/ltx-pipelines/docs/pipelines.md:65]().
*   **RetakePipeline**: Used to regenerate a specific time region `[start_time, end_time]` of a source video while keeping the rest of the content unchanged [packages/ltx-pipelines/docs/pipelines.md:101-103]().
*   **A2VidPipelineTwoStage**: Generates video driven by input audio. It encodes audio via the Audio VAE but returns the original waveform in the output to preserve fidelity [packages/ltx-pipelines/docs/pipelines.md:89]().
*   **HDRICLoraPipeline**: A specialized flow for HDR output using an HDR IC-LoRA (e.g., LogC3). Note that standard pipelines also support native HDR/EXR via the `--hdr` flag [packages/ltx-pipelines/docs/pipelines.md:121]().
*   **T2AOneStagePipeline**: A single-stage pipeline that produces audio-only output from text prompts [packages/ltx-pipelines/docs/pipeline-selection.md:55]().

---

## Data Flow: Pipeline Component Management

LTX-2 pipelines use `PipelineBlocks` (e.g., `PromptEncoder`, `DiffusionStage`) to manage the model lifecycle, replacing legacy patterns with the `gpu_model` context manager for efficient VRAM offloading [packages/ltx-pipelines/docs/pipeline-selection.md:4.10]().

```mermaid
graph LR
    subgraph "Input Processing"
        Prompt["Text/Audio Prompt"]
        Ref["Reference Image/Video"]
    end

    subgraph "Pipeline Blocks (ltx-pipelines)"
        PE["PromptEncoder"]
        DS1["DiffusionStage (Stage 1)"]
        UPS["Spatial/Temporal Upsampler"]
        VD["VideoDecoder"]
    end

    subgraph "Resource Management"
        GM["gpu_model Context Manager"]
        Offload["Offload Modes"]
    end

    Prompt --> PE
    Ref --> DS1
    PE --> DS1
    DS1 --> UPS
    UPS --> VD
    GM -.-> DS1
    GM -.-> UPS
```

**Sources:** [packages/ltx-pipelines/docs/pipelines.md:7-121](), [packages/ltx-pipelines/docs/pipeline-selection.md:4.10]()

---

# Page: DFRPipeline

# DFRPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py](packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py)
- [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py](packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py)

</details>



## Purpose and Scope

`DFRPipeline` (Diffusion Fidelity Rendering) is the high-fidelity production pipeline for LTX-2 [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:1-46](). Unlike standard one-stage or two-stage pipelines, DFR employs a complex scheduling strategy involving a keyframe segment grid, a dedicated spatial detailing pass, and iterative temporal upscaling rounds [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:1-3]().

DFR is designed for high-resolution output (up to 4K) and long-duration video generation. It utilizes a `dfr_layout` coordinate system to manage overlapping temporal windows and keyframe "anchors" that maintain consistency across long sequences [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:1-50]().

**Use DFR when:**
- High spatial fidelity and temporal consistency are required for production-quality video.
- Generating videos at 4K resolution using the tiled spatial epilogue [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:463-470]().
- The hardware allows for multi-GPU inference, as DFR is optimized for `MGPUController` integration [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:192, 230]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:1-46, 463-470](), [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:1-50]()

---

## DFR Layout and Coordinate System

The `dfr_layout` module defines the canvas logic for DFR. It partitions the video into segments (typically 24 or 32 frames) to create a grid of keyframes [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:12-26]().

### Key Concepts
- **Keyframe Segments**: The canvas length is rounded up to a multiple of a segment length (24 or 32) [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:20-26]().
- **Anchors**: Fixed frames that serve as conditioning for subsequent temporal windows [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:109]().
- **Slots**: Intermediate frames between anchors where generation occurs [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:111]().
- **TemporalTilePlan**: Manages the partitioning of the latent space into overlapping windows for upsampling [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:85-113]().

```mermaid
graph LR
    subgraph "DFR Canvas (dfr_layout.py)"
        C["resolve_canvas()"] --> Seg["choose_segment_length()"]
        Seg --> P["positions (Keyframe Grid)"]
        P --> TTP["TemporalTilePlan"]
    end

    subgraph "TemporalTile (Code Entity)"
        TTP --> T1["TemporalTile 1"]
        TTP --> T2["TemporalTile 2"]
        T1 --> A["anchors (pixel_frame)"]
        T1 --> S["slots (pixel_frame)"]
    end
```

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:12-26, 49-50, 85-113]()

---

## Pipeline Architecture

The `DFRPipeline` orchestrates multiple stages of diffusion, moving from a low-resolution base to a high-detail refined video.

### System Entity Mapping

```mermaid
graph TB
    subgraph "Stage 0: Keyframe Base"
        DS0["DiffusionStage (Base)"]
        VGK["VideoGeneratedKeyframeSlots"]
    end

    subgraph "Stage 1: Spatial Detailing"
        DS1["DiffusionStage (Detailing)"]
        DL["_DETAILING_LORA_STRENGTH (0.5)"]
    end

    subgraph "Stage 2: Temporal Upscaling"
        TTP_C["TemporalTilePlan"]
        DS2["DiffusionStage (Upscaling)"]
        SDL["STAGE_2_DISTILLED_SIGMAS"]
    end

    subgraph "Stage 3: Tiled Spatial Epilogue (4K)"
        TMW["_TiledModelWrapper"]
        VD["VideoDecoder (Tiled)"]
    end

    DS0 --> VGK
    VGK --> DS1
    DS1 --> TTP_C
    TTP_C --> DS2
    DS2 --> TMW
    TMW --> VD
```

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:108, 180-200, 260-275, 463-470, 520-540]()

---

## Execution Flow

### 1. Keyframe Base Generation
The pipeline first generates a sparse set of keyframes at the segment boundaries [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:488-510](). These are stored in `VideoGeneratedKeyframeSlots` [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:511]().

### 2. Spatial Detailing Pass
A detailing pass is applied to the keyframes. This stage typically uses a detailing LoRA at `_DETAILING_LORA_STRENGTH = 0.5` to enhance spatial features before temporal interpolation begins [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:108, 514-520]().

### 3. Temporal Upscaling Rounds
The pipeline performs iterative temporal upscaling using the `TemporalTilePlan` [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:527-535]().
- **Anchors**: Existing frames are pinned at `_ANCHOR_KEYFRAME_STRENGTH = 0.95` to allow the model to settle seams while maintaining consistency [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:88, 307]().
- **Sampling**: Uses `EulerAncestralDiffusionStep` with `_TEMPORAL_ANCESTRAL_ETA = 0.5` for high-quality motion [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:89, 314]().

### 4. Tiled Spatial Epilogue (4K Path)
For 4K generation, the pipeline uses `_TiledModelWrapper` to run the transformer on spatial tiles, blending them to avoid artifacts [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:180-200]().
- **Overlap**: Uses `_EPILOGUE_SPATIAL_OVERLAP = 12` latent units to ensure seamless blending [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:106, 214]().
- **Tiling**: Clamps tiling configurations to latent extents via `_clamp_tile_to_latent` [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:167-177]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:88-108, 167-200, 488-535](), [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:85-113]()

---

## Implementation Details

### Multi-GPU Support
`DFRPipeline` is designed to scale across multiple GPUs. It utilizes `MGPUController` to distribute temporal tiles or sequence segments [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:192, 230](). When running in multi-GPU mode, the pipeline synchronizes conditioning and latents across the device group [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:240-255]().

### Video Decoder Tiling
To handle 4K resolutions, the `VideoDecoder` block is configured with `TilingConfig` [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:653-665](). It uses `tiling_scale_factors_for_vae` to align tile boundaries with the VAE's spatial and temporal compression [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:75]().

| Parameter | Default/Value | Role |
| :--- | :--- | :--- |
| `SEGMENT_CANDIDATES` | `(24, 32)` | Valid keyframe grid intervals [dfr_layout.py:12]() |
| `_ANCHOR_KEYFRAME_STRENGTH` | `0.95` | Noise level for anchor conditioning [dfr_pipeline.py:88]() |
| `_EPILOGUE_SPATIAL_OVERLAP` | `12` | Latent overlap for 4K tiled blending [dfr_pipeline.py:106]() |
| `_DETAILING_LORA_STRENGTH` | `0.5` | Strength of spatial detailing LoRA [dfr_pipeline.py:108]() |

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/dfr_pipeline.py:88-108, 192, 230, 653-665](), [packages/ltx-pipelines/src/ltx_pipelines/dfr_layout.py:12](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:75]()

---

# Page: TI2VidTwoStagesPipeline

# TI2VidTwoStagesPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py](packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py)
- [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py](packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py)
- [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py](packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py)

</details>



## Purpose and Scope

`TI2VidTwoStagesPipeline` is the production-quality inference pipeline for text-to-video and image-to-video generation within the LTX-2 framework [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:61-68](). It implements a guided two-stage generation strategy: Stage 1 generates low-resolution video with Classifier-Free Guidance (CFG) and optional Spatio-Temporal Guidance (STG), and Stage 2 applies 2x spatial upsampling followed by refinement using a distilled LoRA for higher quality output [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:63-68]().

This pipeline utilizes a "Block" architecture, where each component (e.g., `DiffusionStage`, `VideoUpsampler`) manages its own lifecycle and GPU memory allocation via the `gpu_model` context manager [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:81-125]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:61-68](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:81-125]()

---

## Architecture and Data Flow

The pipeline orchestrates data flow between specialized "Blocks" that wrap core `ltx-core` components.

### System Entity Mapping

The following diagram maps high-level pipeline concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Text Processing [PromptEncoder]"
        PE["PromptEncoder"]
        Gemma["GemmaTextEncoderConfigurator"]
        EP["EmbeddingsProcessor"]
    end

    subgraph "Conditioning [ImageConditioner]"
        IC["ImageConditioner"]
        VEnc["VideoEncoderConfigurator"]
    end

    subgraph "Generation Core [DiffusionStage]"
        S1["DiffusionStage (Stage 1)"]
        S2["DiffusionStage (Stage 2)"]
        Trans["LTXModelConfigurator / X0Model"]
    end

    subgraph "Refinement [VideoUpsampler]"
        VU["VideoUpsampler"]
        LU["LatentUpsamplerConfigurator"]
    end

    PE -- "initializes" --> Gemma
    Gemma -- "feeds" --> EP
    IC -- "initializes" --> VEnc
    S1 -- "builds" --> Trans
    S2 -- "builds" --> Trans
    VU -- "builds" --> LU
```

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:89-157](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:35-76, 192-205, 335-345]()

### Two-Stage Generation Flow

The pipeline executes a sequence of block calls, automatically handling memory offloading between them if configured. The `A2VidPipelineTwoStage` variant follows a similar flow but incorporates audio conditioning [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:58-67]().

```mermaid
graph TD
    Input["Input: Prompt, Images, Dimensions"]
    
    subgraph "Initialization [__init__]"
        InitPE["PromptEncoder"]
        InitS1["DiffusionStage (Stage 1)"]
        InitS2["DiffusionStage (Stage 2 + Distilled LoRA)"]
    end

    subgraph "Execution [__call__]"
        Step1["PromptEncoder() -> v_context, a_context"]
        Step2["ImageConditioner() -> stage_1_conditionings"]
        Step3["DiffusionStage_1() -> low_res_latents"]
        Step4["VideoUpsampler(low_res_latents) -> upscaled_latents"]
        Step5["ImageConditioner() -> stage_2_conditionings"]
        Step6["DiffusionStage_2(upscaled_latents) -> refined_latents"]
        Step7["VideoDecoder() -> pixel_frames"]
    end

    Input --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
```

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:159-248](), [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:58-67](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5]()

---

## Pipeline Variants

### Standard vs. HQ Pipeline
The framework provides two primary two-stage implementations:
1.  **TI2VidTwoStagesPipeline**: Uses standard Euler diffusion steps [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:61]().
2.  **TI2VidTwoStagesHQPipeline**: Uses the `Res2sDiffusionStep` (second-order sampler) for higher quality with fewer steps [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:59-69](). It also allows different distilled LoRA strengths for Stage 1 and Stage 2 [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:75-76]().

### Audio-to-Video (A2Vid)
The `A2VidPipelineTwoStage` extends the two-stage pattern to include audio conditioning. Stage 1 generates video at half resolution with frozen audio conditioning, while Stage 2 refines both modalities [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:60-63]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:61](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:59-76](), [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:60-63]()

---

## Pipeline Components

The pipeline is composed of high-level blocks defined in `ltx_pipelines.utils.blocks`.

### Stage 1: DiffusionStage
`DiffusionStage` owns the transformer lifecycle. It builds the `LTXModel` on each call and frees it upon exit [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:192-196](). 
- **Guidance**: Uses `FactoryGuidedDenoiser` to apply Multi-Modal Guidance (CFG/STG) [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:192-205]().
- **Resolution**: Generates at half the target width and height by default during Stage 1 [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:164-165]().

### Stage 2: Refinement and Upsampling
Stage 2 utilizes a `DiffusionStage` initialized with a `distilled_lora` to speed up the refinement process [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:151]().
- **Upsampling**: The `VideoUpsampler` block uses `LatentUpsamplerConfigurator` to double the spatial resolution of Stage 1 latents [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:218](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:335-345]().
- **Denoising**: Uses `SimpleDenoiser` (no CFG) to refine the upscaled latents using a fixed sigma schedule `STAGE_2_DISTILLED_SIGMAS` [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:236-248]().

### Image Conditioning
The `ImageConditioner` block handles encoding input images into the latent space for both stages [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:98-104](). It uses `combined_image_conditionings` to resize and encode images at the appropriate resolution for each stage [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:221-231]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:98-104, 151, 164-165, 192-205, 218, 236-248](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:192-196, 335-345]()

---

## Memory Management

Memory management is handled by the `gpu_model` context manager and the `OffloadMode` setting [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:81, 189]().

### Offload Modes
The pipeline supports `OffloadMode` variants:
1.  **NONE**: Models remain on GPU.
2.  **CPU**: Models are moved to CPU memory when not in use.
3.  **DISK**: Models are streamed from disk, utilizing `StreamingModelBuilder` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:138-159]().

### Block Lifecycle
Each block follows a strict build-use-teardown pattern:
- **Build**: Instantiates the model using a `Builder` or `StreamingModelBuilder` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:237]().
- **Use**: Executes the diffusion loop or processing [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:246-258]().
- **Teardown**: Deletes the model and calls `cleanup_memory()` to trim the allocator [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:154-159]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:81, 138-159, 189, 237-258]()

---

## Implementation Details

### Component Table

| Block | Role | File Reference |
| :--- | :--- | :--- |
| `PromptEncoder` | Encodes text prompts via Gemma | [ltx_pipelines/utils/blocks.py:365]() |
| `ImageConditioner` | Encodes conditioning images | [ltx_pipelines/utils/blocks.py:307]() |
| `AudioConditioner` | Encodes audio for A2Vid | [ltx_pipelines/utils/blocks.py:397]() |
| `DiffusionStage` | Manages Transformer denoising | [ltx_pipelines/utils/blocks.py:192]() |
| `VideoUpsampler` | Spatial latent upsampling (x2) | [ltx_pipelines/utils/blocks.py:335]() |
| `VideoDecoder` | Decodes latents to video pixels | [ltx_pipelines/utils/blocks.py:423]() |

### Stage 2 Distilled Sigmas
Stage 2 uses a specialized, short sigma schedule for refinement:
- **Constant**: `STAGE_2_DISTILLED_SIGMAS` [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:39]()
- **Usage**: Passed to the Stage 2 `DiffusionStage` to perform high-speed refinement (typically 4-8 steps) [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:178, 248]().

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages.py:178, 248](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:192, 307, 335, 365, 397, 423](), [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:39]()

---

# Page: TI2VidOneStagePipeline

# TI2VidOneStagePipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py](packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py)

</details>



## Purpose and Scope

`TI2VidOneStagePipeline` is a single-stage text-to-video and image-to-video generation pipeline designed for rapid prototyping and use cases where lower resolution output is acceptable. This pipeline generates video directly at the target resolution in a single diffusion pass, omitting the spatial upsampling stage used in production-grade two-stage pipelines. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:60-64]()

**When to Use**: Quick iteration, prototyping, testing, or when resolutions like 512×768 are sufficient. For production-quality high-resolution results, use `TI2VidTwoStagesPipeline` which achieves 2× higher resolution through a secondary spatial upsampling stage.

**Key Characteristics**:
- **Single Stage**: Performs a single denoising pass at the target resolution. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:60-64]()
- **Model Requirements**: Assumes a full non-distilled model is provided in the `checkpoint_path`. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:65-66]()
- **Conditioning**: Supports text prompts and optional image conditioning (I2V) via the `images` parameter. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:63-64]()
- **Duration Prediction**: Integrated with `DurationPredictor` (for LTX 2.5+) to automatically determine video length based on prompt context. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:128-132]()
- **Architecture**: Built using modular `Pipeline Blocks` for model lifecycle management, memory offloading, and memory allocator trimming. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:84-125]()

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:59-132]()

---

## Architecture and Code Entities

The pipeline utilizes a "Block" architecture. Each block (e.g., `DiffusionStage`, `VideoDecoder`) encapsulates a model's lifecycle, loading weights and initializing components only when required, and managing memory based on the configured `OffloadMode`. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:76-80]()

### Natural Language to Code Entity Mapping

The following diagram maps high-level generation concepts to specific classes and functions implemented in the `ltx-pipelines` package.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Prompt Encoding"]
        P2["Image Conditioning"]
        P3["Diffusion Stage"]
        P4["VAE Decoding"]
        P5["Duration Inference"]
    end

    subgraph "Code Entity Space"
        E1["PromptEncoder"]
        E2["ImageConditioner"]
        E3["DiffusionStage"]
        E4["VideoDecoder"]
        E5["AudioDecoder"]
        E6["DurationPredictor"]
        
        F1["combined_image_conditionings()"]
        F2["FactoryGuidedDenoiser"]
        F3["LTX2Scheduler"]
    end

    P1 --> E1
    P2 --> E2
    P2 --> F1
    P3 --> E3
    P3 --> F2
    P3 --> F3
    P4 --> E4
    P4 --> E5
    P5 --> E6
```
**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:84-132](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:168-183](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:27-36]()

### Component Initialization

During `__init__`, the pipeline instantiates specialized blocks. These blocks are configured with shared parameters like `dtype` (defaulting to `torch.bfloat16`), `device`, `registry`, and `offload_mode`. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:81-125]()

| Block Class | Responsibility | File Pointer |
| :--- | :--- | :--- |
| `PromptEncoder` | Encodes text via Gemma; handles prompt enhancement. | [ti2vid_one_stage.py:84]() |
| `ImageConditioner` | Encodes reference images into the latent space. | [ti2vid_one_stage.py:93]() |
| `DiffusionStage` | Manages the Transformer and the denoising loop. | [ti2vid_one_stage.py:100]() |
| `VideoDecoder` | Decodes video latents back to pixel space. | [ti2vid_one_stage.py:111]() |
| `AudioDecoder` | Decodes audio latents back to waveform. | [ti2vid_one_stage.py:119]() |
| `DurationPredictor`| Predicts video duration from text/audio features. | [ti2vid_one_stage.py:128]() |

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:81-132]()

---

## Data Flow

The data flow is a linear sequence where input modalities are transformed into a shared latent space for denoising, then decoded into output media.

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant U as User / main()
    participant P as TI2VidOneStagePipeline
    participant B as Pipeline Blocks (Encoder/Conditioner)
    participant S as DiffusionStage Block
    participant D as Decoders (Video/Audio)

    U->>P: __call__(prompt, images, steps)
    
    P->>B: PromptEncoder([prompt, negative_prompt])
    B-->>P: v_context, a_context (Positive/Negative)

    P->>B: DurationPredictor(v_context, a_context)
    B-->>P: resolved_num_frames
    
    P->>B: ImageConditioner(combined_image_conditionings)
    B-->>P: stage_1_conditionings
    
    P->>P: create_multimodal_guider_factory()
    Note right of P: Setup CFG for Video & Audio
    
    P->>S: DiffusionStage(FactoryGuidedDenoiser, sigmas, video/audio ModalitySpec)
    Note over S: Executes Transformer Denoising
    S-->>P: video_state, audio_state (LatentState)
    
    P->>D: VideoDecoder(video_state.latent)
    D-->>P: decoded_video
    
    P->>D: AudioDecoder(audio_state.latent)
    D-->>P: decoded_audio
    
    P-->>U: PipelineOutput(video, audio)
```
**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:134-185](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:228-251]()

### Execution Logic in `__call__`

1.  **Resolution Validation**: The pipeline asserts that the requested resolution is valid for a single-stage process. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:158]()
2.  **Prompt Processing**: The `PromptEncoder` generates video and audio encodings. If `enhance_prompt` is enabled, it uses the first image (if provided) and the seed to refine the prompt. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:168-175]()
3.  **Duration Resolution**: If `num_frames` is set to `AUTO_DURATION`, the `DurationPredictor` determines the frame count based on text and audio context. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:177-183]()
4.  **Image Latent Encoding**: `ImageConditioner` processes the `images` list. It uses `combined_image_conditionings` to resize and encode images into latents matching the target `height` and `width`. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:192-201]()
5.  **Guidance Configuration**: It creates guider factories for both video and audio modalities, enabling Classifier-Free Guidance (CFG) using the negative contexts generated during prompt encoding. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:207-214]()
6.  **Denoising**: The `DiffusionStage` is called with a `FactoryGuidedDenoiser`. This stage performs the iterative denoising using `sigmas` obtained from the `LTX2Scheduler`. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:216-248]()
7.  **Decoding**: The final video and audio latents are passed to their respective decoders. The `VideoDecoder` supports `tiling_config` for memory-efficient processing of high-frame-count videos. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:250-262]()

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:134-265]()

---

## Configuration and Parameters

### Core Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `num_inference_steps` | `int` | Number of denoising steps. [ti2vid_one_stage.py:142]() |
| `video_guider_params` | `MultiModalGuiderParams` | Guidance parameters (CFG scale, etc.) for video. [ti2vid_one_stage.py:143]() |
| `images` | `list[ImageConditioningInput]` | Input images for image-to-video generation. [ti2vid_one_stage.py:145]() |
| `num_frames` | `int \| AutoDuration` | Number of frames to generate; can be automated. [ti2vid_one_stage.py:146]() |
| `offload_mode` | `OffloadMode` | Model offloading strategy (`NONE`, `CPU`, `DISK`). [ti2vid_one_stage.py:76]() |
| `quantization` | `QuantizationPolicy` | Policy for model quantization (e.g., FP8). [ti2vid_one_stage.py:73]() |
| `generated_keyframes` | `int \| Sequence[int]` | Indices for keyframe conditioning. [ti2vid_one_stage.py:154]() |

### Implementation Details
- **Dtype**: The pipeline uses `torch.bfloat16` for internal operations. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:81]()
- **Scheduling**: Uses `LTX2Scheduler` to generate the noise schedule (sigmas) unless external sigmas are provided. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:83](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:216]()
- **HDR Support**: Supports HDR color spaces and automatic VAE dtype adjustment for HDR processing. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:153](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:260-262]()

**Sources**: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:68-155](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_one_stage.py:250-262]()

---

# Page: DistilledPipeline

# DistilledPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/distilled.py](packages/ltx-pipelines/src/ltx_pipelines/distilled.py)

</details>



## Purpose and Scope

`DistilledPipeline` provides the fastest inference path for text-to-video and image-to-video generation in the LTX-2 system [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:88-92](). It achieves maximum throughput by using a **distilled model checkpoint** with a **fixed 8-step inference** in Stage 1 and **4-step inference** in Stage 2 [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:203-204]().

Unlike the standard production pipelines, it utilizes the `SimpleDenoiser` [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-223](), which trades complex multimodal guidance (CFG/STG) for significant speed improvements by executing a single transformer pass per step [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:240-243](). This pipeline is ideal for high-throughput production environments where latency is the primary constraint.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:88-92](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:203-204](), [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-223](), [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:240-243]()

---

## Architecture and Code Entity Mapping

The `DistilledPipeline` orchestrates several high-level "Block" classes defined in `ltx_pipelines.utils.blocks`. Each block encapsulates a specific model's lifecycle, managing model instantiation and GPU memory.

### Pipeline Entity Relationship
The following diagram maps the high-level generation stages to the specific code entities responsible for them.

Title: DistilledPipeline Entity Mapping
```mermaid
graph TD
    subgraph "ltx_pipelines.distilled"
        DP["DistilledPipeline"]
        DP_CALL["DistilledPipeline.__call__"]
        DP_INIT["DistilledPipeline.__init__"]
    end

    subgraph "ltx_pipelines.utils.blocks"
        PE["PromptEncoder"]
        IC["ImageConditioner"]
        DS["DiffusionStage"]
        VU["VideoUpsampler"]
        VD["VideoDecoder"]
        AD["AudioDecoder"]
        DP_BLOCK["DurationPredictor"]
    end

    subgraph "ltx_pipelines.utils.denoisers"
        SD["SimpleDenoiser"]
    end

    DP_INIT -- "instantiates" --> PE
    DP_INIT -- "instantiates" --> IC
    DP_INIT -- "instantiates" --> DS
    DP_INIT -- "instantiates" --> VU
    DP_INIT -- "instantiates" --> DP_BLOCK
    
    DP_CALL -- "executes" --> PE
    DP_CALL -- "executes" --> IC
    DP_CALL -- "uses" --> SD
    DP_CALL -- "executes" --> DS
    DP_CALL -- "executes" --> VU
    DP_CALL -- "executes" --> VD
```

**Key Implementation Details:**
- **Prompt Encoding:** The `PromptEncoder` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:111-119]() processes the text input and optional enhancement image using the Gemma LLM.
- **Image Conditioning:** `ImageConditioner` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:120-126]() handles encoding reference images into the latent space via `combined_image_conditionings` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:236-243]().
- **Diffusion Orchestration:** `DiffusionStage` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:127-137]() manages the transformer lifecycle, loading the distilled checkpoint for both generation (Stage 1) and refinement (Stage 2).
- **Simple Denoiser:** Instead of the `MultiModalGuider`, this pipeline uses `SimpleDenoiser` [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-223](), which performs a single forward pass per step without CFG or STG overhead.
- **Duration Prediction:** `DurationPredictor` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:163-167]() is used to automatically determine the number of frames if not explicitly provided, a feature introduced in LTX 2.5.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:111-137](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:163-167](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:236-243](), [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-223]()

---

## Two-Stage Data Flow

The pipeline follows a two-stage process: generating a low-resolution latent, upscaling it spatially, and then refining it.

Title: Distilled Data Flow
```mermaid
sequenceDiagram
    participant DP as "DistilledPipeline"
    participant PE as "PromptEncoder"
    participant DS as "DiffusionStage"
    participant VU as "VideoUpsampler"

    DP->>PE: encode(prompt)
    PE-->>DP: video_context, audio_context
    DP->>DS: Stage 1 (8 steps)
    Note over DS: Uses DISTILLED_SIGMAS
    DS-->>DP: low_res_latent
    DP->>VU: upscale(low_res_latent)
    VU-->>DP: upscaled_latent
    DP->>DS: Stage 2 (4 steps)
    Note over DS: Uses STAGE_2_DISTILLED_SIGMAS
    DS-->>DP: refined_latent
```

### Stage 1: Generation
Stage 1 generates a video at half the target resolution (e.g., width // 2, height // 2) [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:234-234](). It uses the `DISTILLED_SIGMAS` schedule, which consists of exactly 8 steps [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:203-203](). 

For LTX 2.5+ models, the pipeline uses an **ancestral (SDE) Euler sampler** for Stage 1 [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:60-62](). This is triggered by `should_use_ancestral_sampler` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:76-84](), which injects noise during the denoising loop using `EulerAncestralDiffusionStep` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:179-179]().

### Stage 2: Upsampling and Refinement
1. **Upscaling:** The Stage 1 latent is passed to `VideoUpsampler` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:284-284](), which utilizes the spatial upsampler model to increase resolution by 2x.
2. **Refinement:** The upscaled latent is used as the `initial_latent` for a second `DiffusionStage` call [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:314-314](). This stage uses `STAGE_2_DISTILLED_SIGMAS` (4 steps) to add high-frequency detail and correct upscaling artifacts [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:204-204](). In this stage, the `noise_scale` is set to the first value of the stage 2 sigmas to properly noise the upscaled latent [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:313-313]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:60-84](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:179-314](), [packages/ltx_pipelines/src/ltx_pipelines/utils/constants.py:36-37]()

---

## Distilled Sigma Schedules

The efficiency of this pipeline stems from its fixed sigma schedules defined in `ltx_pipelines.utils.constants`. These are hardcoded tensors that define the noise levels for each step, bypassing the need for a dynamic `LTX2Scheduler`.

| Schedule Constant | Steps | Usage |
| :--- | :--- | :--- |
| `DISTILLED_SIGMAS` | 8 | Stage 1: Initial generation from noise [packages/ltx_pipelines/src/ltx_pipelines/utils/constants.py:36-36](). |
| `STAGE_2_DISTILLED_SIGMAS` | 4 | Stage 2: Refinement of upscaled latents [packages/ltx_pipelines/src/ltx_pipelines/utils/constants.py:37-37](). |

**Sources:** [packages/ltx_pipelines/src/ltx_pipelines/utils/constants.py:36-37](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:203-204]()

---

## SimpleDenoiser Implementation

The `SimpleDenoiser` [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-223]() is a lightweight alternative to the `GuidedDenoiser`. It is designed for speed by eliminating the multiple forward passes required for Guidance (CFG/STG).

- **No Guidance:** It does not support `MultiModalGuider` parameters and ignores guidance logic [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-223]().
- **Single Pass:** The `__call__` method invokes the transformer exactly once per timestep [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:240-243]().
- **Data Flow:** It takes the current `video_state` and `audio_state` (if present) and returns the denoised result directly from the model's prediction [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:242-243]().

**Sources:** [packages/ltx_pipelines/src/ltx_pipelines/utils/denoisers.py:218-243](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:255-255]()

---

## Memory and Model Lifecycle

The pipeline utilizes the block-based architecture to manage VRAM through component-level offloading and memory cleanup.

1. **Block-Based Lifecycle:** Each component (e.g., `VideoDecoder`, `PromptEncoder`) is a "Block" that manages its own loading and offloading [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:111-160]().
2. **Offload Modes:** Supports `OffloadMode` to handle models larger than available VRAM by moving parameters between devices [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:103-103]().
3. **Quantization:** The `DiffusionStage` can be initialized with a `QuantizationPolicy` to reduce the memory footprint of the transformer during inference [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:132-132]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:103-160](), [packages/ltx_pipelines/src/ltx_pipelines/utils/types.py:58-58]()

---

# Page: ICLoraPipeline

# ICLoraPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py](packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py)
- [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py](packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py)

</details>



## Purpose and Scope

The `ICLoraPipeline` is a two-stage video generation pipeline that implements In-Context (IC) LoRA support for video-to-video and image-to-video transformations [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:61-64](). It allows conditioning generated video on control signals such as depth maps, human pose, or image edges via the `video_conditioning` parameter [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:62-63](). 

The pipeline generates video at half resolution in Stage 1, then performs a 2x spatial upsampling and refinement in Stage 2 [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:65-66](). Both stages utilize distilled models for high efficiency, typically using fixed sigma schedules like `DISTILLED_SIGMAS` and `STAGE_2_DISTILLED_SIGMAS` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:67](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:252-253]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:59-68]()

---

## Technical Architecture

The `ICLoraPipeline` coordinates several high-level blocks to manage the diffusion process and media processing. It utilizes a two-stage approach where the first stage handles the primary generation with IC-LoRA conditioning, and the second stage handles spatial upsampling and refinement.

```mermaid
graph TD
    subgraph "ICLoraPipeline [packages/ltx_pipelines/src/ltx_pipelines/ic_lora.py]"
        INIT["__init__"]
        CALL["__call__"]
    end

    subgraph "Pipeline Blocks [packages/ltx_pipelines/src/ltx_pipelines/utils/blocks.py]"
        PROMPT_ENC["PromptEncoder"]
        IMG_COND["ImageConditioner"]
        DIFF_S1["DiffusionStage (Stage 1)"]
        DIFF_S2["DiffusionStage (Stage 2)"]
        UPSAMPLER["VideoUpsampler"]
        V_DEC["VideoDecoder"]
    end

    subgraph "Conditioning Utilities [packages/ltx_pipelines/src/ltx_pipelines/iclora_utils.py]"
        APPEND_COND["append_ic_lora_reference_video_conditionings"]
        READ_SCALE["read_lora_reference_downscale_factor"]
        READ_TEMP["read_lora_reference_temporal_scale_factor"]
    end

    INIT --> READ_SCALE
    INIT --> READ_TEMP
    INIT --> PROMPT_ENC
    INIT --> DIFF_S1
    INIT --> DIFF_S2

    CALL --> APPEND_COND
    CALL --> DIFF_S1
    CALL --> UPSAMPLER
    CALL --> DIFF_S2
    CALL --> V_DEC
```
**Diagram: ICLoraPipeline Component Interaction**

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:87-147](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-49]()

---

## IC-LoRA Conditioning and Helpers

The pipeline relies on `iclora_utils.py` to handle logic for reference video conditioning. A key feature is the `reference_downscale_factor` and `reference_temporal_scale_factor`, which allow IC-LoRAs trained on low-resolution or temporally subsampled references to correctly process input conditioning during inference [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:1-3]().

### Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `read_lora_reference_downscale_factor` | [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-39]() | Extracts `reference_downscale_factor` from LoRA safetensors metadata. |
| `read_lora_reference_temporal_scale_factor` | [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:41-49]() | Extracts `reference_temporal_scale_factor` from LoRA safetensors metadata. |
| `append_ic_lora_reference_video_conditionings` | [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:93-170]() | Encodes reference videos via VAE and appends `VideoConditionByReferenceLatent` items. |
| `downsample_mask_video_to_latent` | [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:52-84]() | Downsamples pixel-space masks to match latent token dimensions for attention weighting. |
| `temporal_subsample` | [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:87-90]() | Subsamples video frames to match training temporal density (keeps frame 0, then every Nth). |

### Reference Video Processing Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        REF_VID["Reference Video File"]
        MASK["Control Mask"]
        SCALE["Scale Factors"]
    end

    subgraph "Code Entity Space [packages/ltx_pipelines/src/ltx_pipelines/iclora_utils.py]"
        V_DEC_FRAME["decode_video_by_frame"]
        V_PRE["video_preprocess"]
        T_SUB["temporal_subsample"]
        V_ENC["VideoEncoder.tiled_encode"]
        D_MASK["downsample_mask_video_to_latent"]
        COND_ITEM["VideoConditionByReferenceLatent"]
    end

    REF_VID --> V_DEC_FRAME
    V_DEC_FRAME --> V_PRE
    SCALE --> T_SUB
    V_PRE --> T_SUB
    T_SUB --> V_ENC
    MASK --> D_MASK
    V_ENC --> COND_ITEM
    D_MASK --> COND_ITEM
```
**Diagram: Reference Video to Conditioning Item Flow**

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:119-170]()

---

## Data Flow and Implementation

The `__call__` method of `ICLoraPipeline` orchestrates the generation process. It supports both image conditioning (via `ImageConditioner`) and IC-LoRA video conditioning [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:174-201]().

1.  **Prompt Encoding**: The text prompt is encoded using the `PromptEncoder` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:203-210]().
2.  **Conditioning Preparation**:
    *   Image conditionings are combined using `combined_image_conditionings` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:221-228]().
    *   IC-LoRA video references are processed and appended to the conditioning list via `append_ic_lora_reference_video_conditionings` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:230-246]().
3.  **Stage 1 Generation**:
    *   Uses a `DiffusionStage` initialized with the provided LoRAs [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:103-113]().
    *   Operates at the base resolution (half of target height/width) [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:257-273]().
4.  **Upsampling**:
    *   The Stage 1 output is passed through `VideoUpsampler` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:278-283]().
5.  **Stage 2 Refinement**:
    *   A second `DiffusionStage` (without the IC-LoRAs) refines the upsampled latents [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:114-124](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:285-298]().
6.  **Decoding**:
    *   Final latents are decoded into pixel space using `VideoDecoder` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:309-313]().

### Attention Masking
The pipeline supports `conditioning_attention_mask`, a pixel-space mask that controls the influence of the IC-LoRA reference [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:151-160](). This mask is downsampled to latent space using `downsample_mask_video_to_latent` and multiplied by `conditioning_attention_strength` before being wrapped in a `ConditioningItemAttentionStrengthWrapper` [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:152-169]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:203-313](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:52-84](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:151-170]()

---

## Implementation Details

### LoRA Management
The pipeline validates that all provided LoRAs share compatible `reference_downscale_factor` and `reference_temporal_scale_factor` values [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:152-173](). If conflicting factors are found in the metadata of different LoRAs, a `ValueError` is raised [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:158-163](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:167-172]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:152-173]()

### Precision and Offloading
The pipeline defaults to `torch.bfloat16` and supports `OffloadMode` for memory management [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:85-92](). Components like `PromptEncoder`, `DiffusionStage`, and `VideoDecoder` are initialized with these settings to ensure consistent execution and resource efficiency across the two stages [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:87-147]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:85-147]()

---

# Page: KeyframeInterpolationPipeline

# KeyframeInterpolationPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py](packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py)

</details>



The `KeyframeInterpolationPipeline` is a specialized two-stage inference pipeline designed to generate video sequences by smoothly interpolating between multiple user-provided keyframe images. Unlike standard image-to-video pipelines that typically use "replacing" latents (which overwrite noise at specific indices), this pipeline utilizes **guiding latents** (additive conditioning) to create fluid transitions, making it ideal for animation and motion interpolation [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:54-62]().

**Scope**: This page documents the technical implementation of the keyframe interpolation workflow, its conditioning logic, and the interaction between its two stages.

---

## Overview

`KeyframeInterpolationPipeline` generates a video sequence where the content transitions between keyframes specified at arbitrary indices. 

**Key Characteristics**:
- **Two-stage generation**: Stage 1 generates video at half the target resolution. Stage 2 upsamples by 2x and refines the result with additional denoising steps for high-quality output [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:58-59]().
- **Efficiency via Distillation**: Stage 1 uses the full model. Stage 2 leverages a distilled LoRA to efficiently refine the upsampled latents, reducing the total inference steps required for high-resolution results [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:60-61]().
- **Additive Conditioning**: Employs `image_conditionings_by_adding_guiding_latent` to provide guidance rather than strict pixel replacement, allowing the model to bridge the gap between keyframes naturally [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:186-193]().
- **Synchronized Audio**: Includes an `AudioDecoder` to generate and decode synchronized audio alongside the video [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:138-144]().

Sources: [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:54-62](), [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:138-144]()

---

## Pipeline Architecture

### Component Organization
The pipeline is composed of several high-level blocks that manage the lifecycle of underlying models, including text encoders, VAEs, and the transformer [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:83-144]().

Title: Pipeline Component Architecture
```mermaid
graph TB
    Input["User Inputs (Prompt, Keyframes)"]
    
    subgraph "Initialization [KeyframeInterpolationPipeline.__init__]"
        PE["PromptEncoder"]
        IC["ImageConditioner"]
        S1["DiffusionStage (Stage 1)"]
        S2["DiffusionStage (Stage 2 + Distilled LoRA)"]
        VU["VideoUpsampler"]
        VD["VideoDecoder"]
        AD["AudioDecoder"]
    end

    subgraph "Execution [KeyframeInterpolationPipeline.__call__]"
        EncPrompt["PromptEncoder: Encode Text"]
        EncKF["ImageConditioner: Encode Keyframes"]
        
        GenS1["Stage 1: Low-Res Generation<br/>(Guiding Latents)"]
        
        Upscale["VideoUpsampler: 2x Spatial Scaling"]
        
        GenS2["Stage 2: High-Res Refinement<br/>(Distilled Sigmas)"]
        
        DecVideo["VideoDecoder: Latent to Pixels"]
    end
    
    Input --> EncPrompt
    Input --> EncKF
    EncPrompt --> GenS1
    EncKF --> GenS1
    GenS1 --> Upscale
    Upscale --> GenS2
    GenS2 --> DecVideo
    DecVideo --> FinalVideo["Final Video Output"]
```

Sources: [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:83-144](), [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:167-245]()

---

## Keyframe Conditioning Mechanism

The pipeline relies on `ImageConditioner` to process input images and convert them into latent conditioning items that the transformer can ingest.

### Guiding Latent Logic
Instead of replacing noisy latents at specific indices, this pipeline uses "Guiding" conditioning. The keyframes are encoded into latents and then added to the sequence. The `denoise_mask` is updated to ensure the model attends to these keyframes while generating the content between them [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:41]().

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `ImageConditioner` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:28]() | Handles VAE encoding of input images and resolution management. |
| `image_conditionings_by_adding_guiding_latent` | [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:41]() | Factory function to create guiding conditioning items for multiple images. |
| `PromptEncoder` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:29]() | Encodes text prompts into embeddings for the transformer. |

### Conditioning Data Flow

Title: Keyframe Conditioning Data Flow
```mermaid
graph LR
    subgraph "Conditioning Preparation"
        KF["Keyframe Image Input"]
        IC["ImageConditioner.resolve_crf()"]
        GL["image_conditionings_by_adding_guiding_latent()"]
    end

    subgraph "Latent Processing"
        LS["LatentState"]
        S1["DiffusionStage.stage_1"]
    end

    KF --> IC
    IC --> GL
    GL --> S1
    LS --> S1
    S1 --> NewLS["Interpolated Latents"]
```

Sources: [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:168-193](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:41]()

---

## Two-Stage Generation Process

### Stage 1: Initial Generation
Stage 1 operates at half the target spatial resolution [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:58-59](). It uses a `FactoryGuidedDenoiser` to combine video and audio contexts for multimodal guidance [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:207-210](). The output is a low-resolution latent representation of the interpolated video.

### Stage 2: Refinement and Upsampling
The low-resolution latents from Stage 1 are passed to the `VideoUpsampler`, which performs a 2x spatial scaling [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:223](). Stage 2 then runs a refinement pass using `STAGE_2_DISTILLED_SIGMAS` [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:165](). This stage uses a distilled LoRA to achieve high-quality results in fewer steps than a full diffusion pass [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:60-62]().

Title: Two-Stage Execution Sequence
```mermaid
sequenceDiagram
    participant P as KeyframeInterpolationPipeline
    participant S1 as DiffusionStage (Stage 1)
    participant U as VideoUpsampler
    participant S2 as DiffusionStage (Stage 2)
    
    P->>S1: Denoise (low-res, full model)
    S1-->>P: low_res_latents
    P->>U: upsample(low_res_latents)
    U-->>P: upsampled_latents
    P->>S2: Refine (high-res, distilled LoRA)
    S2-->>P: high_res_latents
```

Sources: [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:58-62](), [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:207-236]()

---

## Implementation Details

### Component Management
The pipeline uses `DiffusionStage.from_checkpoint` to initialize both stages. `stage_2` is initialized with both the base LoRAs and the `distilled_lora` [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:110-121](). This allows the second stage to benefit from both general fine-tuning and the distillation for speed.

### Tiling and Memory
For high-resolution decoding, the pipeline supports `TilingConfig` and `AutoTiling` [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:160](). The `VideoDecoder` uses these configurations to process large latent tensors in chunks, preventing out-of-memory errors during the final pixel-space reconstruction [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:245-253]().

Sources: [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:110-121](), [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:160](), [packages/ltx-pipelines/src/ltx_pipelines/keyframe_interpolation.py:245-253]()

---

# Page: A2VidPipelineTwoStage

# A2VidPipelineTwoStage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py](packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py)
- [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py](packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py)

</details>



## Purpose and Scope

`A2VidPipelineTwoStage` implements audio-to-video generation where an input audio file conditions the generated video content. This pipeline generates videos synchronized to the provided audio track using a two-stage generation process. Stage 1 generates semantically coherent video at half resolution with audio conditioning applied as cross-modal guidance, and Stage 2 upsamples and refines the output using a distilled LoRA. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:59-67]()

Unlike standard text-to-video pipelines, this pipeline treats audio as a fixed conditioning signal (frozen) during Stage 1 while denoising only the video latents to match the rhythm and semantics of the provided audio. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:161-173]()

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:59-67](), [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:161-173]()

---

## Overview

The `A2VidPipelineTwoStage` class coordinates audio-conditioned video generation through two distinct denoising stages with spatial upsampling between them. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:61-63]()

### Key Characteristics

| Characteristic | Value |
|---------------|-------|
| **Primary Conditioning** | Audio file (WAV, MP3, etc.) decoded via `decode_audio_from_file` [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:186]() |
| **Secondary Conditioning** | Text prompt, optional images [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:153-162]() |
| **Stage 1 Resolution** | Half target (e.g., 384×640 for 768×1280 output) [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:202-208]() |
| **Stage 2 Resolution** | Full target resolution [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:228-231]() |
| **Audio Processing** | `vae_encode_audio` → latent conditioning [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:196]() |
| **Audio Output** | Original input audio (preserves fidelity) [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:262]() |
| **Memory Pattern** | Modular `PipelineBlock` instances with `offload_mode` support [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:88-149]() |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:59-262]()

---

## Architecture and Components

### Component Initialization

The pipeline utilizes modular blocks defined in `ltx_pipelines.utils.blocks` to manage model lifecycles and offloading. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:23-30]()

```mermaid
graph TB
    subgraph "A2VidPipelineTwoStage_Components"
        ["A2VidPipelineTwoStage.__init__"] --> PE["prompt_encoder<br/>PromptEncoder"]
        ["A2VidPipelineTwoStage.__init__"] --> IC["image_conditioner<br/>ImageConditioner"]
        ["A2VidPipelineTwoStage.__init__"] --> AC["audio_conditioner<br/>AudioConditioner"]
        ["A2VidPipelineTwoStage.__init__"] --> S1["stage_1<br/>DiffusionStage"]
        ["A2VidPipelineTwoStage.__init__"] --> S2["stage_2<br/>DiffusionStage"]
        ["A2VidPipelineTwoStage.__init__"] --> US["upsampler<br/>VideoUpsampler"]
        ["A2VidPipelineTwoStage.__init__"] --> VD["video_decoder<br/>VideoDecoder"]
    end
    
    subgraph "Transformer_LoRA_Assignment"
        S1 -->|"loras"| Stage1Transformer["LTXModel (Stage 1)"]
        S2 -->|"loras + distilled_lora"| Stage2Transformer["LTXModel (Stage 2)"]
    end
```

**Diagram: A2VidPipelineTwoStage Component Architecture**

The pipeline maintains two `DiffusionStage` instances. Stage 2 includes both the user-provided LoRAs and the `distilled_lora` required for the refinement process. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:111-133]()

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:88-149](), [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:111-133]()

---

## Two-Stage Generation Process

### Stage 1: Low-Resolution Generation with Audio Conditioning

Stage 1 performs semantic video generation at half the target resolution. The audio latent is encoded and used as conditioning. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:202-218]()

```mermaid
graph TB
    ["A2VidPipelineTwoStage.__call__"] --> EncodePrompts["prompt_encoder()<br/>GemmaTextEncoder"]
    
    EncodePrompts --> DecodeAudio["decode_audio_from_file()"]
    
    DecodeAudio --> EncodeAudio["audio_conditioner(vae_encode_audio)<br/>AudioEncoder"]
    
    EncodeAudio --> EncodeImages["image_conditioner(combined_image_conditionings)<br/>VideoEncoder"]
    
    EncodeImages --> Stage1Denoise["stage_1()<br/>GuidedDenoiser"]
    
    subgraph "Conditioning_Setup"
        ["GuidedDenoiser"] --> VG["video_guider:<br/>MultiModalGuider(video_guider_params)"]
        ["GuidedDenoiser"] --> AG["audio_guider:<br/>MultiModalGuider(MultiModalGuiderParams)"]
    end
    
    Stage1Denoise --> Stage2["Stage 2 begins..."]
```

**Diagram: Stage 1 Execution Flow**

In Stage 1, the `GuidedDenoiser` is configured with a `MultiModalGuider` for video that uses user-provided parameters (CFG, STG, modality scale). [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:203-214]() The audio guider is initialized with default parameters, ensuring the audio conditioning drives the video without being modified itself. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:207-210]()

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:151-225]()

### Audio Conditioning Mechanism

Audio is treated as a reference conditioning signal. The reference audio latents are extracted and truncated to match the temporal length of the video. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:196-198]()

```mermaid
graph LR
    AudioFile["Audio File"] --> Decode["decode_audio_from_file"]
    
    Decode --> VAEEncode["vae_encode_audio"]
    
    VAEEncode --> AudioLatent["Audio Latent<br/>[B, 8, 16, frames]"]
    
    AudioLatent --> ACBR["AudioConditionByReferenceLatent"]
    
    ACBR --> Transformer["LTXModel<br/>BasicAVTransformerBlock"]
```

**Diagram: Audio Conditioning Implementation**

The reference audio tokens are used as conditioning during the denoising loop. The `audio_conditioner` block handles the execution of the `vae_encode_audio` function within the pipeline's memory management context. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:196]()

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:191-198]()

### Stage 2: Upsampling and Refinement

Stage 2 upsamples the Stage 1 video latent and refines it using a distilled LoRA. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:228-241]()

```mermaid
graph TB
    S1Latent["Stage 1 Video Latent"] --> Upsample["upsampler()<br/>VideoUpsampler"]
    
    Upsample --> S2Denoise["stage_2()<br/>SimpleDenoiser"]
    
    subgraph "Refinement_Logic"
        ["SimpleDenoiser"] --> DLoRA["Distilled LoRA Applied"]
        ["SimpleDenoiser"] --> Sigmas["STAGE_2_DISTILLED_SIGMAS<br/>(4 steps)"]
    end
    
    S2Denoise --> Decode["video_decoder()<br/>VideoDecoder"]
    
    Decode --> Final["Final Video + Original Audio"]
```

**Diagram: Stage 2 Execution Flow**

Stage 2 utilizes `SimpleDenoiser`, which does not use CFG or STG. It relies on the distilled LoRA and a specific sigma schedule (`STAGE_2_DISTILLED_SIGMAS`) to perform high-quality upscaling and refinement in a small number of steps. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:249-257]()

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:228-262]()

---

## Key Parameters

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_paths` | `ModelPaths` | Object containing paths to all required model components. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:71]() |
| `distilled_lora` | `list[LoraPathStrengthAndSDOps]` | LoRA used for Stage 2 refinement. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:72]() |
| `spatial_upsampler_path` | `str` | Path to the 2x spatial upsampler weights. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:73]() |
| `offload_mode` | `OffloadMode` | Control for CPU/GPU model offloading (e.g., `SEQUENTIAL`). [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:79]() |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:69-83]()

### Generation Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio_path` | `str` | Path to the input audio file. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:163]() |
| `audio_start_time` | `float` | Offset in the audio file to start from. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:164]() |
| `video_guider_params` | `MultiModalGuiderParams` | Contains `cfg_scale`, `stg_scale`, and `modality_scale`. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:161]() |
| `stage_2_sigmas` | `torch.Tensor` | The sigma schedule for Stage 2 (defaults to `STAGE_2_DISTILLED_SIGMAS`). [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:172]() |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:151-174]()

---

## Implementation Details

### Audio-Video Synchronization

The pipeline ensures synchronization by calculating the exact number of audio latent frames required for the video duration based on the frame rate and snapping to the VAE temporal grid. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:64-67]()

```python
audio_shape = AudioLatentShape.from_duration(
    batch=1, 
    duration=num_frames / frame_rate, 
    channels=8, 
    mel_bins=16
)
encoded_audio_latent = encoded_audio_latent[:, :, : audio_shape.frames]
```

This truncation ensures that the transformer receives an audio conditioning signal that perfectly matches the temporal extent of the video being generated. [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:197-198]()

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:64-67](), [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:197-198]()

### Comparison with TI2VidTwoStagesHQ

While `A2VidPipelineTwoStage` focuses on external audio conditioning, the `TI2VidTwoStagesHQPipeline` variant uses the `res_2s` second-order sampler for higher quality. [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:59-69]()

| Feature | A2VidPipelineTwoStage | TI2VidTwoStagesHQPipeline |
|---------|-----------------------|---------------------------|
| **Sampler** | Euler (default via `DiffusionStage`) [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:111]() | `Res2sDiffusionStep` [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:7]() |
| **Audio Source** | External File [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:163]() | Generated/Noise |
| **Stage 2** | Distilled LoRA [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:122]() | Distilled LoRA (High Quality) [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:161-171]() |
| **Audio Guider** | Frozen (Empty Params) [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:207]() | Active (Guided) [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:184]() |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py:59-262](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:59-171]()

---

# Page: Specialized Pipelines

# Specialized Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/src/ltx_core/block_streaming/builder.py](packages/ltx-core/src/ltx_core/block_streaming/builder.py)
- [packages/ltx-core/src/ltx_core/block_streaming/disk.py](packages/ltx-core/src/ltx_core/block_streaming/disk.py)
- [packages/ltx-core/src/ltx_core/block_streaming/provider.py](packages/ltx-core/src/ltx_core/block_streaming/provider.py)
- [packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py](packages/ltx-pipelines/src/ltx_pipelines/a2vid_two_stage.py)
- [packages/ltx-pipelines/src/ltx_pipelines/dubit.py](packages/ltx-pipelines/src/ltx_pipelines/dubit.py)
- [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py](packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py)
- [packages/ltx-pipelines/src/ltx_pipelines/retake.py](packages/ltx-pipelines/src/ltx_pipelines/retake.py)
- [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py](packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py)
- [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py](packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py)

</details>



This section documents the specialized inference pipelines in the LTX-2 repository designed for specific high-level tasks: temporal region regeneration (**Retake**), lip-syncing and dubbing (**DubIt**), high-fidelity sampling (**TI2Vid HQ**), audio-to-video generation (**A2Vid**), text-to-audio generation (**T2A**), and High Dynamic Range video generation (**HDR IC-LoRA**).

## RetakePipeline

The `RetakePipeline` is designed for temporal video editing. It allows users to select a specific time window within an existing video and regenerate only that segment while keeping the surrounding content intact [packages/ltx-pipelines/src/ltx_pipelines/retake.py:52-57]().

### Implementation and Data Flow
The pipeline operates by masking the temporal region defined by `start_time` and `end_time`. It uses a `TemporalRegionMask` to guide the diffusion process, ensuring that the latent states outside the target window remain anchored to the original video's latents [packages/ltx-pipelines/src/ltx_pipelines/retake.py:11-11]().

1.  **Latent Extraction**: The source video is encoded into latent space using the `VideoEncoder` (via `video_latent_from_file`) [packages/ltx-pipelines/src/ltx_pipelines/retake.py:204-207]().
2.  **Masking**: A `TemporalRegionMask` is created based on the provided time window [packages/ltx-pipelines/src/ltx_pipelines/retake.py:214-222]().
3.  **Denoising**: The `DiffusionStage` runs the denoising loop. Inside the target window, the model generates new content based on the prompt; outside the window, the latents are constrained to the original video [packages/ltx-pipelines/src/ltx_pipelines/retake.py:246-261]().

**Retake System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Prompt String"]
    end

    subgraph "Code Entity Space (RetakePipeline)"
        PE["PromptEncoder"]
        VC["VideoEncoder (via ImageConditioner)"]
        DS["DiffusionStage"]
        TRM["TemporalRegionMask"]
        VD["VideoDecoder"]
    end

    Prompt --> PE
    PE --> DS
    SourceVideo["Source Video File"] --> VC
    VC --> DS
    TRM --> DS
    DS --> VD
    VD --> FinalVideo["Edited Video"]
```
Sources: [packages/ltx-pipelines/src/ltx_pipelines/retake.py:52-144](), [packages/ltx-pipelines/src/ltx_pipelines/retake.py:150-261]()

---

## DubItPipeline

The `DubItPipeline` is a specialized two-stage pipeline for lip-syncing and dubbing. It combines **IC-LoRA** (Image-Conditioned LoRA) for visual identity preservation with reference audio conditioning to drive the lip movements [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:66-67]().

### Key Mechanisms
-   **IC-LoRA Conditioning**: Uses a reference video to maintain the character's appearance. Reference frames are encoded and appended as conditioning tokens via `append_ic_lora_reference_video_conditionings` [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:168-182]().
-   **Audio Reference**: This pipeline encodes a reference audio file into latents and appends them to the transformer's context using `AudioConditionByReferenceLatent` to drive the video generation [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:12-12](), [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:236-241]().
-   **Two-Stage Upsampling**: Stage 1 generates the lip-synced video at half resolution; Stage 2 uses the `VideoUpsampler` to refine the output to the target resolution [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:122-129]().

**DubIt Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Inputs"
        RefVid["reference_video_path"]
        RefAud["audio_path"]
    end

    subgraph "Code Entities (DubItPipeline)"
        ICL["append_ic_lora_reference_video_conditionings"]
        ACR["AudioConditionByReferenceLatent"]
        DS["DiffusionStage"]
        VU["VideoUpsampler"]
    end

    RefVid --> ICL
    RefAud --> ACR
    ICL --> DS
    ACR --> DS
    DS --> VU
    VU --> Output["Lip-Synced Video"]
```
Sources: [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:66-145](), [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:193-270]()

---

## TI2VidTwoStagesHQPipeline

The `TI2VidTwoStagesHQPipeline` is a high-quality variant of the standard text-to-video pipeline. Its primary distinction is the use of the `res_2s` second-order sampler [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:59-69]().

### res_2s Sampler
The `Res2sDiffusionStep` allows for higher quality generation with fewer inference steps compared to standard Euler sampling. This is achieved by estimating the second-order derivative of the diffusion flow [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:7-7]().

| Feature | TI2VidTwoStagesPipeline | TI2VidTwoStagesHQPipeline |
| :--- | :--- | :--- |
| **Sampler** | `EulerDiffusionStep` | `Res2sDiffusionStep` |
| **Loop Function** | `denoising_loop` | `res2s_audio_video_denoising_loop` |
| **Performance** | Standard | High Fidelity / Lower Steps |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:59-171](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:55-55](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:228-244]()

---

## T2AOneStagePipeline

The `T2AOneStagePipeline` is a specialized pipeline for text-to-audio generation. It is unique because it completely excludes the video modality during inference, running an audio-only transformer [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:43-51]().

### Audio-Only Optimization
- **Model Configuration**: Uses `LTXAudioOnlyModelConfigurator` and `LTXV_AUDIO_ONLY_MODEL_COMFY_RENAMING_MAP` to ensure that only audio weights are instantiated and loaded from the checkpoint [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:81-93]().
- **Context Handling**: The `PromptEncoder` extracts only the `audio_encoding` from the Gemma embeddings [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:133-134]().
- **Modality Specification**: The `DiffusionStage` is called with `video=None`, significantly reducing VRAM usage and computation [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:153-169]().

Sources: [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:43-107](), [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:109-171]()

---

## HDRICLoraPipeline

The `HDRICLoraPipeline` extends standard IC-LoRA workflows to support High Dynamic Range (HDR) video output. It produces linear HDR float tensors intended for professional color grading workflows [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:1-5]().

### HDR Implementation
- **Text Embeddings**: Unlike other pipelines that encode text on the fly, this pipeline expects pre-computed embeddings passed via `text_embeddings_path` [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:6-10]().
- **Tiling Logic**: To support resolutions up to 4K, it implements aggressive tiling via `TileCountConfig` and `DimensionTilingConfig` [packages/ltx-core/src/ltx_core/tiling.py:52-52](), [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:96-100]().
- **HDR Conversion**: The pipeline uses `to_hdr_linear` to transform the decoded pixel values into a linear HDR color space [packages/ltx-core/src/ltx_core/hdr.py:44-44](), [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:44-44]().

**HDR Data Flow**
```mermaid
graph LR
    subgraph "Input"
        RefVideo["Conditioning Video"]
    end

    subgraph "Processing (hdr_ic_lora.py)"
        V_Enc["VideoEncoder (Tiled)"]
        DS["DiffusionStage"]
        V_Dec["VideoDecoder"]
        HDR_Post["to_hdr_linear"]
    end

    RefVideo --> V_Enc
    V_Enc --> DS
    DS --> V_Dec
    V_Dec --> HDR_Post
    HDR_Post --> FinalHDR["Linear HDR Output"]
```
Sources: [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:1-25](), [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:96-104]()

---

## Block Streaming for Specialized Tasks

Specialized pipelines can leverage `StreamingModelBuilder` and `WeightsProvider` to manage memory when running high-resolution or multi-LoRA tasks [packages/ltx-core/src/ltx_core/block_streaming/builder.py:56-82]().

- **Disk Loading**: `DiskTensorReader` and `DiskBlockReader` facilitate reading block weights from safetensors on demand [packages/ltx-core/src/ltx_core/block_streaming/disk.py:23-51]().
- **LoRA Fusion**: LoRA adapters are fused into weights at H2D copy time via `WeightsProvider._fuse_block_loras`, which is essential for pipelines like `DubIt` and `HDRICLora` that rely on specific LoRA combinations [packages/ltx-core/src/ltx_core/block_streaming/provider.py:139-165]().

Sources: [packages/ltx-core/src/ltx_core/block_streaming/builder.py:56-97](), [packages/ltx-core/src/ltx_core/block_streaming/provider.py:31-64]()

---

## Technical Comparison of Specialized Components

| Pipeline / Utility | Key Class/Block | Unique Conditioning | Primary Goal |
| :--- | :--- | :--- | :--- |
| **Retake** | `TemporalRegionMask` | Noise Masking | In-place temporal editing |
| **DubIt** | `AudioConditionByReferenceLatent` | Appended Audio Tokens | Audio-driven facial animation |
| **HQ** | `Res2sDiffusionStep` | N/A (Sampler Optimization) | High fidelity generation |
| **T2A** | `LTXAudioOnlyModelConfigurator` | Audio Only | Text-to-audio generation |
| **HDR IC-LoRA** | `HDRICLoraPipeline` | LogC3 Compressed Latents | High dynamic range output |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/retake.py:11](), [packages/ltx-pipelines/src/ltx_pipelines/dubit.py:12](), [packages/ltx-pipelines/src/ltx_pipelines/ti2vid_two_stages_hq.py:7](), [packages/ltx-pipelines/src/ltx_pipelines/t2a_one_stage.py:15](), [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:44]()

---

# Page: Pipeline Blocks and Component Management

# Pipeline Blocks and Component Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/pyproject.toml](packages/ltx-pipelines/pyproject.toml)
- [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py](packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py)
- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py](packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py)

</details>



## Purpose and Scope

This document describes the **Pipeline Blocks** architecture and the **Component Management** system in the `ltx-pipelines` package. This architecture replaces the legacy `ModelLedger` pattern with a modular, block-based approach where each stage of the pipeline (Prompt Encoding, Diffusion, Decoding) owns its model lifecycle.

Key features documented here include:
- **Block-based lifecycle management**: Models are built on-demand, used, and then freed automatically [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5]().
- **Offload modes**: Native support for CPU and Disk streaming of model weights via `StreamingModelBuilder` [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py:113-128]().
- **`gpu_model` context manager**: Automated GPU memory management that moves models to the `meta` device to release underlying storage [packages/ltx-pipelines/src/ltx_pipelines/utils/gpu_model.py:15-34]().
- **Quantization and Compilation**: Integration of FP8 casting, LoRA fusion, and `torch.compile` into the block loading process [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:101-134]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5](), [packages/ltx-pipelines/src/ltx_pipelines/utils/gpu_model.py:15-34](), [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py:113-128]()

---

## Pipeline Blocks Architecture

In LTX-2, pipelines are composed of high-level "Blocks". Each block is self-contained, instantiating its required model components via configurators and ensuring memory is released upon completion.

### Block-to-Code Entity Mapping

The following diagram bridges the natural language pipeline stages to the specific code classes and builders used to implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["Prompt Encoding"]
        Gen["Video Generation"]
        Dec["Video Decoding"]
        Up["Spatial Upsampling"]
        ADec["Audio Decoding"]
    end

    subgraph "Code Entity Space"
        PromptEncoder["PromptEncoder<br/>(ltx_pipelines.utils.blocks)"]
        DiffusionStage["DiffusionStage<br/>(ltx_pipelines.utils.blocks)"]
        VideoDecoder["VideoDecoder<br/>(ltx_pipelines.utils.blocks)"]
        VideoUpsampler["VideoUpsampler<br/>(ltx_pipelines.utils.blocks)"]
        AudioDecoder["AudioDecoder<br/>(ltx_pipelines.utils.blocks)"]
        
        GemmaBuilder["GemmaTextEncoderConfigurator<br/>(ltx_core.text_encoders.gemma)"]
        LTXBuilder["LTXModelConfigurator<br/>(ltx_core.model.transformer)"]
        VAEBuilder["VideoDecoderConfigurator<br/>(ltx_core.model.video_vae)"]
        AVAEBuilder["AudioDecoderConfigurator<br/>(ltx_core.model.audio_vae)"]
    end

    Prompt --> PromptEncoder
    Gen --> DiffusionStage
    Dec --> VideoDecoder
    Up --> VideoUpsampler
    ADec --> AudioDecoder

    PromptEncoder -.uses.-> GemmaBuilder
    DiffusionStage -.uses.-> LTXBuilder
    VideoDecoder -.uses.-> VAEBuilder
    AudioDecoder -.uses.-> AVAEBuilder
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:279-284](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:192-200](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:461-465](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:581-585](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:516-520]()

---

## Component Lifecycle Management

The core philosophy of the Pipeline Blocks is that **blocks own their model lifecycle**. Instead of a central ledger holding model references, blocks build the model on each `__call__`, use it, and then free the memory [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5]().

### The `gpu_model` Context Manager

The `gpu_model` utility is the primary mechanism for ensuring models are correctly moved to the GPU and cleaned up afterward. It moves parameters to the `meta` device on exit, which releases underlying storage on both GPU and CPU [packages/ltx-pipelines/src/ltx_pipelines/utils/gpu_model.py:30-34](). It also supports an `AllocatorTrimStrategy` to trigger aggressive memory cleanup via `cleanup_accelerator_memory()` [packages/ltx-pipelines/src/ltx_pipelines/utils/gpu_model.py:34]().

```python
@contextmanager
def gpu_model(model: _M, alloc_trim_strategy: AllocatorTrimStrategy = AllocatorTrimStrategy.TRIM) -> Iterator[_M]:
    try:
        yield model
    finally:
        if alloc_trim_strategy == AllocatorTrimStrategy.TRIM:
            synchronize_device()
            model.to("meta")
            cleanup_memory()
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/gpu_model.py:15-34](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:61-62]()

### Data Flow in `DiffusionStage`

The `DiffusionStage` manages the transformer model. It supports LoRA application, quantization, and optional `torch.compile`. It typically executes a denoising loop such as `euler_denoising_loop` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:259-264]().

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant DS as DiffusionStage
    participant B as SingleGPUModelBuilder
    participant GPU as GPU Memory

    P->>DS: __call__(video_spec, audio_spec, denoiser)
    DS->>B: build(device, dtype)
    B-->>DS: transformer instance
    DS->>GPU: Move transformer to GPU (via gpu_model)
    DS->>DS: euler_denoising_loop()
    DS->>GPU: Move transformer to 'meta' & cleanup
    DS-->>P: denoised latents
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:192-275](), [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:86-87]()

---

## Offload Modes and Weight Streaming

To support inference on hardware with limited VRAM, LTX-2 implements advanced weight offloading via the `StreamingModelBuilder` [packages/ltx-core/src/ltx_core/block_streaming/__init__.py:20-20]().

### Offload Mode Definitions

| Mode | Enum Value | Description |
| :--- | :--- | :--- |
| **None** | `OffloadMode.NONE` | All weights reside on GPU. Fastest performance [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py:116-117](). |
| **CPU** | `OffloadMode.CPU` | Weights pinned in CPU RAM; streamed layer-by-layer to GPU [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py:118-121](). |
| **Disk** | `OffloadMode.DISK` | Weights read from disk on demand using `DISK_CPU_SLOTS` [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py:122-125](). |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py:113-128]()

### Weight Streaming Implementation

When `offload_mode` is not `NONE`, blocks use the `_streaming_model` helper which utilizes `StreamingModelBuilder` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:138-151](). This wraps the model in a streaming interface that manages active parameters and ensures `teardown()` is called to release I/O resources [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:155-159]().

```python
def _streaming_model(
    builder: StreamingModelBuilder,
    target_device: torch.device,
    dtype: torch.dtype,
    alloc_trim_strategy: AllocatorTrimStrategy = AllocatorTrimStrategy.TRIM,
) -> Iterator:
    wrapped = builder.build(device=target_device, dtype=dtype)
    try:
        yield wrapped
    finally:
        wrapped.teardown()
        if alloc_trim_strategy == AllocatorTrimStrategy.TRIM:
            wrapped.to("meta")
            cleanup_memory()
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:137-160]()

---

## Block Implementations

### PromptEncoder
Manages the Gemma text encoder and the embeddings processor [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:279-284](). It handles prompt enhancement via `generate_enhanced_prompt` and feature extraction via the `EmbeddingsProcessor` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:328-344]().
- **Key Function:** `__call__(prompt, negative_prompt, ...)` returns `PromptEncoderOutput`.

### DiffusionStage
The most complex block, managing the DiT transformer. It handles:
- Noising initial latents based on `ModalitySpec` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:244-249]().
- LoRA fusion via `LoraPathStrengthAndSDOps` and `bf16_fuse_rule` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:201-204]().
- Quantization (FP8 casting) via `fp8_cast_fuse_rule` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:205-207]().
- Execution of the denoising loop (e.g., `euler_denoising_loop`) [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:259-264]().

### VideoDecoder
Manages the Video VAE Decoder [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:461-465](). It supports memory-efficient tiled decoding and specialized keyframe decoding via `DecodeKeyframes` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:489-504]().
- **Key Function:** `__call__(latents)` returns decoded video pixels.

### VideoUpsampler
Manages the spatial upsampler component used in two-stage pipelines to increase resolution [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:581-585](). It utilizes the `LatentUpsamplerConfigurator` and the `upsample_video` tool [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:609-619]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:192-625]()

---

## Advanced Optimizations: Compilation and Quantization

### Compilation Flow
If a `CompilationConfig` is provided, it triggers a rewrite of the `SDOps` and `ModuleOps` via `modify_sd_ops_for_compilation` to support `torch.compile` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:115-125](). This ensures parameters land under the `_orig_mod` attribute required by compiled modules [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:122-123]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:115-134]()

### Quantization Flow
Quantization is applied by chaining `SDOps` via `_chain_quantization` [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:101-105](). If a `QuantizationPolicy` is present, its specific key mappings and module replacement rules (e.g., `fp8_cast_fuse_rule`) are appended to the model's base configuration [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:106-112]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:101-112](), [packages/ltx-core/src/ltx_core/quantization/__init__.py:17]()

---

# Page: Conditioning Methods

# Conditioning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py](packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py)
- [packages/ltx-pipelines/src/ltx_pipelines/utils/types.py](packages/ltx-pipelines/src/ltx_pipelines/utils/types.py)

</details>



## Purpose and Scope

This page documents the primary conditioning strategies used in LTX-2 pipelines to control video and audio generation by incorporating reference visual or auditory information. These methods determine how input signals guide the diffusion process by modifying the latent state, positional encodings, and attention masks during inference.

For information about the specific pipelines that use these methods, see the Pipeline Selection Guide ([4.1]()). For text conditioning via Gemma embeddings, see Gemma Text Encoder ([3.4]()). For training-time conditioning strategies, see Training Strategy Configuration ([5.3.3]()).

---

## Conditioning Architecture

Conditioning in LTX-2 is managed through the `ConditioningItem` abstraction. This system allows for flexible injection of information into the `LatentState` object used by the transformer.

### Key Classes and Data Flow

The conditioning logic is centralized in the `ltx_core.conditioning` package. The `apply_to` method is the primary interface for modifying the generation state.

Title: Conditioning System Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRef["Reference Video/Audio"]
        UserKey["Keyframes"]
        UserMask["Inpainting Mask"]
        UserHDR["HDR/EXR Data"]
    end

    subgraph "Code Entity Space (ltx_core.conditioning)"
        Item["ConditioningItem (Protocol)<br/>ltx_core.conditioning.item"]
        State["LatentState<br/>ltx_core.types"]
        Tools["VideoLatentTools / LatentTools<br/>ltx_core.tools"]
        
        Keyframe["VideoConditionByKeyframeIndex<br/>ltx_core.conditioning.types.keyframe_cond"]
        RefVid["VideoConditionByReferenceLatent<br/>ltx_core.conditioning.types.reference_video_cond"]
        RefAud["AudioConditionByReferenceLatent<br/>ltx_core.conditioning.types.reference_audio_cond"]
        GenSlots["VideoGeneratedKeyframeSlots<br/>ltx_core.conditioning.types.generated_keyframe_slots"]
        Wrapper["ConditioningItemAttentionStrengthWrapper<br/>ltx_core.conditioning.types.attention_strength_wrapper"]
    end

    subgraph "Media IO (ltx_pipelines.utils.media_io)"
        EXRLoader["load_exr_folder_conditioning_hdr"]
    end

    UserRef --> RefVid
    UserRef --> RefAud
    UserKey --> Keyframe
    UserKey --> GenSlots
    UserHDR --> EXRLoader
    EXRLoader --> RefVid
    
    Item -.->|defines apply_to| Keyframe
    Item -.->|defines apply_to| RefVid
    Item -.->|defines apply_to| RefAud
    Item -.->|defines apply_to| GenSlots
    
    Keyframe -->|modifies| State
    RefVid -->|modifies| State
    RefAud -->|modifies| State
    GenSlots -->|modifies| State
    
    Tools -->|provides metadata| Keyframe
    Tools -->|provides metadata| RefVid
    
    Wrapper -->|wraps| Item
    Wrapper -->|calls update_attention_mask| State
```

**Sources:**
- [packages/ltx-core/src/ltx_core/conditioning/__init__.py:1-23]()
- [packages/ltx-core/src/ltx_core/conditioning/types/__init__.py:1-17]()
- [packages/ltx-core/src/ltx_core/conditioning/item.py:1-10]()
- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:7-12]()

---

## Keyframe Conditioning

### VideoConditionByKeyframeIndex

This method conditions video generation on specific keyframe latents at a specific frame index. It is typically used in interpolation or image-to-video tasks where specific frames are known.

**Mechanism:**
1. **Patchification**: The keyframe latents are converted into tokens using the `patchifier.patchify` method [packages/ltx-core/src/ltx_core/conditioning/types/keyframe_cond.py:41-41]().
2. **Positional Encoding**: It calculates spatial and temporal coordinates for the keyframe using `get_pixel_coords`. The temporal index is offset by `frame_idx` and normalized by the FPS [packages/ltx-core/src/ltx_core/conditioning/types/keyframe_cond.py:46-59]().
3. **Latent Injection**: The keyframe tokens are concatenated to the `latent_state.latent` as placeholder zeros and to `latent_state.clean_latent` as the actual signal [packages/ltx-core/src/ltx_core/conditioning/types/keyframe_cond.py:78-82]().
4. **Denoise Masking**: A denoise mask is generated where the value is `1.0 - strength`. A strength of 1.0 means the keyframe is treated as clean (not denoised) [packages/ltx-core/src/ltx_core/conditioning/types/keyframe_cond.py:61-66]().

### VideoGeneratedKeyframeSlots

Introduced for DFR and high-quality generation, this conditioning type reserves slots for keyframes that the model will generate. Unlike static keyframes, these are not provided as inputs but are part of the predicted sequence that other tokens can attend to with specific temporal logic.

**Sources:**
- [packages/ltx-core/src/ltx_core/conditioning/types/keyframe_cond.py:10-84]()
- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:11-11]()

---

## Reference Video and Audio Conditioning (IC-LoRA)

Reference conditioning is the foundation for IC-LoRA (Image/Video-Conditioned LoRA) inference. It involves appending reference tokens to the latent sequence so the model can attend to them.

### VideoConditionByReferenceLatent

Used for video-to-video tasks where a reference video guides the generation.

*   **Downscale Factor**: Supports training where the reference video is lower resolution than the target. The `downscale_factor` scales the spatial positions of the reference tokens to match the target coordinate space [packages/ltx-core/src/ltx_core/conditioning/types/reference_video_cond.py:75-77]().
*   **Temporal Scaling**: The `temporal_scale_factor` allows reference videos at different frame rates. Positions are adjusted to ensure temporal alignment between reference and target [packages/ltx-core/src/ltx_core/conditioning/types/reference_video_cond.py:64-74]().
*   **Token Concatenation**: Appends the reference tokens to the sequence, allowing the transformer to learn cross-attention between reference and target [packages/ltx-core/src/ltx_core/conditioning/types/reference_video_cond.py:96-102]().

### AudioConditionByReferenceLatent

Replicates the IC-LoRA setup for audio. It appends patchified reference audio tokens and their RoPE positions to the `LatentState` [packages/ltx-core/src/ltx_core/conditioning/types/reference_audio_cond.py:53-59](). This allows the target audio tokens to remain in the primary noisy positions while attending to the reference.

**Sources:**
- [packages/ltx-core/src/ltx_core/conditioning/types/reference_video_cond.py:12-103]()
- [packages/ltx-core/src/ltx_core/conditioning/types/reference_audio_cond.py:12-60]()

---

## HDR and EXR Conditioning

LTX-2 supports High Dynamic Range (HDR) conditioning, specifically through the processing of EXR frame sequences.

*   **EXR Loading**: The `load_exr_folder_conditioning_hdr` function handles reading directories of `.exr` files [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:47-47]().
*   **Color Space Management**: HDR inputs are associated with `HDRColorSpace` configurations to ensure correct normalization before encoding into latents [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:52-52]().
*   **Encoding**: HDR pixel data is passed through the `VideoEncoder` similar to standard video, but retains higher precision and dynamic range in the resulting latent representation [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:178-188]().

**Sources:**
- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:46-52]()
- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:178-200]()

---

## Attention Masking

Conditioning often requires controlling which tokens can "see" each other in the transformer's attention blocks to prevent information leakage or to focus the model on specific signals.

### ConditioningItemAttentionStrengthWrapper

This wrapper separates the attention-masking concern from the underlying conditioning logic. It wraps any `ConditioningItem` and builds/updates the self-attention mask so that newly added tokens interact with the noisy tokens according to a specified `attention_mask` strength [packages/ltx-core/src/ltx_core/conditioning/types/attention_strength_wrapper.py:13-33]().

### Mask Utilities

The `update_attention_mask` and `build_attention_mask` functions manage the complex 2D block structure required for multi-modal and reference conditioning.

Title: Attention Mask Block Structure
```mermaid
graph TD
    subgraph "Attention Mask Matrix (B, N+M, N+M)"
        Noisy["Noisy Tokens (N_noisy)"]
        PrevRef["Previous Ref Tokens"]
        NewRef["New Ref Tokens (M)"]
        
        Block1["Existing Mask / 1.0"]
        Block2["Cross Mask (B, M)"]
        Block3["Zero (No Cross-Ref Attention)"]
        Block4["1.0 (Self-Attention)"]
    end
    
    Noisy --- Block1
    PrevRef --- Block1
    NewRef --- Block2
    NewRef --- Block3
    NewRef --- Block4
```

The mask structure ensures that while noisy tokens can attend to all conditioning, different reference groups (e.g., two different IC-LoRA inputs) do not necessarily attend to each other, which is controlled by the `0` blocks in the matrix [packages/ltx-core/src/ltx_core/conditioning/mask_utils.py:145-163]().

**Sources:**
- [packages/ltx-core/src/ltx_core/conditioning/types/attention_strength_wrapper.py:13-71]()
- [packages/ltx-core/src/ltx_core/conditioning/mask_utils.py:85-174]()

---

## Guidance Methods

Guidance methods steer the denoising process by calculating a "delta" between different model predictions. These are implemented as `GuiderProtocol` classes.

| Guider Class | Logic | Implementation |
| :--- | :--- | :--- |
| `CFGGuider` | `(scale - 1) * (cond - uncond)` | [packages/ltx-core/src/ltx_core/components/guiders.py:11-28]() |
| `STGGuider` | `scale * (pos - perturbed)` | [packages/ltx-core/src/ltx_core/components/guiders.py:56-74]() |
| `LtxAPGGuider` | Adaptive Projected Guidance (Orthogonal/Parallel decomposition) | [packages/ltx-core/src/ltx_core/components/guiders.py:78-126]() |
| `CFGStarRescalingGuider` | Rescales `uncond` based on `cond` norm | [packages/ltx-core/src/ltx_core/components/guiders.py:31-52]() |

### APG and Momentum
The `LegacyStatefulAPGGuider` supports guidance accumulation over time using a momentum coefficient: `running_avg = momentum * running_avg + guidance` [packages/ltx-core/src/ltx_core/components/guiders.py:156-170](). This is useful for stabilizing semantic updates across the diffusion trajectory.

**Sources:**
- [packages/ltx-core/src/ltx_core/components/guiders.py:11-170]()
- [packages/ltx-core/src/ltx_core/components/protocols.py:74-91]()

---

## Diffusion Schedulers

Schedulers define the `sigmas` schedule used during the denoising process. The `LTX2Scheduler` is the default, featuring token-count-dependent shifting.

*   **Shift Logic**: The `sigma_shift` is calculated based on the total number of tokens in the latent, interpolating between `base_shift` and `max_shift` [packages/ltx-core/src/ltx_core/components/schedulers.py:32-40]().
*   **Terminal Stretching**: If `stretch` is enabled, sigmas are adjusted so the final value matches a `terminal` threshold (default 0.1) [packages/ltx-core/src/ltx_core/components/schedulers.py:49-55]().

**Sources:**
- [packages/ltx-core/src/ltx_core/components/schedulers.py:14-57]()
- [packages/ltx-core/src/ltx_core/components/protocols.py:65-71]()

---

# Page: Multimodal Guidance

# Multimodal Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/utils/__init__.py](packages/ltx-pipelines/src/ltx_pipelines/utils/__init__.py)

</details>



## Purpose and Scope

This page documents the multimodal guidance system used by LTX-2 pipelines to control the diffusion process during video and audio generation. Multimodal guidance steers generation through a combination of text prompt adherence (CFG), temporal coherence (STG), and audio-visual synchronization (modality guidance). It explains the implementation of the `MultiModalGuider`, the `GuidedDenoiser` logic, and the perturbation-based mechanisms used for Spatio-Temporal Guidance.

---

## Overview

LTX-2's multimodal guidance system controls both video and audio generation streams independently through separate guider instances, each with configurable parameters. During the denoising loop, the guider computes corrections to the model's predictions by combining three guidance signals:

1.  **CFG (Classifier-Free Guidance)**: Steers output toward the text prompt.
2.  **STG (Spatio-Temporal Guidance)**: Improves temporal coherence through perturbation-based guidance.
3.  **Modality Guidance**: Prevents audio-visual desynchronization by isolating modality interactions.

The system supports per-modality (video/audio) configuration and can selectively disable individual guidance components via the `MultiModalGuiderParams` [packages/ltx-core/src/ltx_core/components/guiders.py:302-315]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:10-10](), [packages/ltx-core/src/ltx_core/components/guiders.py:302-315]()

---

## Guidance Architecture

The guidance system is centered around the `MultiModalGuider` class, which implements the `calculate` method to combine multiple denoising passes.

### System Components Diagram

```mermaid
graph TD
    subgraph "ltx_pipelines.utils.denoisers"
        GD["GuidedDenoiser"]
        GDF["_guided_denoise"]
        SD["SimpleDenoiser"]
    end

    subgraph "ltx_core.components.guiders"
        MMG["MultiModalGuider"]
        MMGP["MultiModalGuiderParams"]
        CFG["CFGGuider"]
        STG["STGGuider"]
        MOD["ModalityGuider"]
        APG["LtxAPGGuider"]
    end

    subgraph "ltx_core.model.transformer"
        X0["LTXModel"]
    end

    GD --> GDF
    GDF -- "calls" --> X0
    GDF -- "uses" --> MMG
    MMG -- "config" --> MMGP
    MMG -- "contains" --> CFG
    MMG -- "contains" --> STG
    MMG -- "contains" --> MOD
    MMG -- "optional" --> APG
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:10-10](), [packages/ltx-core/src/ltx_core/components/guiders.py:343-356]()

---

## Guidance Components

### Classifier-Free Guidance (CFG)
CFG steers generation toward the text prompt by computing the difference between conditional and unconditional predictions. The implementation in `CFGGuider` computes the delta as `(scale - 1) * (cond - uncond)` [packages/ltx-core/src/ltx_core/components/guiders.py:23-24](). LTX-2 also supports `CFGStarRescalingGuider` and `LtxAPGGuider` (Adaptive Projected Guidance) for more advanced steering. `LtxAPGGuider` decomposes the guidance into parallel and orthogonal components relative to the conditioned sample [packages/ltx-core/src/ltx_core/components/guiders.py:78-122]().

### Spatio-Temporal Guidance (STG)
STG improves temporal coherence by perturbing specific transformer blocks during inference and steering away from the perturbed output. The `STGGuider` computes the delta as `scale * (pos_denoised - perturbed_denoised)` [packages/ltx-core/src/ltx_core/components/guiders.py:70-71](). Perturbations typically involve skipping self-attention in specific blocks [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:109-117]().

### Modality Guidance
Modality guidance prevents desynchronization in joint generation by steering away from predictions where cross-modal attention is skipped. It uses the `ModalityGuider` to compute corrections based on isolated modality passes [packages/ltx-core/src/ltx_core/components/guiders.py:257-268](). This is implemented by skipping `SKIP_A2V_CROSS_ATTN` and `SKIP_V2A_CROSS_ATTN` [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:121-134]().

---

## MultiModalGuider Implementation

The `MultiModalGuider` orchestrates the combination of different signals. It aggregates deltas from CFG, STG, and Modality guiders and applies a final rescale to match the conditional variance [packages/ltx-core/src/ltx_core/components/guiders.py:369]().

### Guidance Calculation Logic
The `calculate` function performs the following steps:
1.  Collects deltas from `cfg_guider`, `stg_guider`, and `modality_guider` [packages/ltx-core/src/ltx_core/components/guiders.py:369]().
2.  Summates these deltas into the conditioned prediction [packages/ltx-core/src/ltx_core/components/guiders.py:369]().
3.  Applies `rescale_noise_cfg` if `rescale_scale > 0` to prevent over-saturation by matching the standard deviation of the guided output to the original conditioned output [packages/ltx-core/src/ltx_core/components/guiders.py:369]().

**Sources:** [packages/ltx-core/src/ltx_core/components/guiders.py:369]()

---

## Denoiser Classes

The `ltx-pipelines` package provides standard implementations for running these guiders during inference.

### GuidedDenoiser
The `GuidedDenoiser` is the primary class for handling inference with CFG and STG. It does not store the transformer but receives it at call time [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:57-59]().

Key features:
*   **Batching Passes**: It uses `_guided_denoise` to batch all required passes (conditional, unconditional, perturbed, isolated modality) into a single transformer call [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:72-80]().
*   **Modality Isolation**: It handles the logic for creating `PerturbationConfig` objects to skip cross-attention (A2V/V2A) for modality guidance [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:121-134]().
*   **State Repetition**: To handle batched passes, it repeats the `LatentState` along the batch dimension using `_repeat_state` [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:36-54]().

### SimpleDenoiser
The `SimpleDenoiser` is used when no guidance is required (e.g., in distilled pipelines). It performs a single transformer call and returns the result directly [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:149-185]().

### Guidance Data Flow Diagram

```mermaid
sequenceDiagram
    participant P as "TI2VidTwoStagesPipeline"
    participant S as "euler_denoising_loop"
    participant GD as "GuidedDenoiser"
    participant T as "LTXModel (Transformer)"
    participant MMG as "MultiModalGuider"

    P->>S: sigmas, video_state, denoiser
    loop for each sigma in sigmas
        S->>GD: __call__(transformer, video_state, audio_state, sigmas, step_idx)
        GD->>GD: _guided_denoise()
        Note over GD: Determine needed passes:<br/>"cond", "uncond", "ptb", "mod"
        GD->>T: forward(batched_latent, ptb_configs)
        T-->>GD: batched_predictions
        GD->>MMG: calculate(cond, uncond, ptb, mod)
        MMG-->>GD: guided_result
        GD-->>S: DenoisedLatentResult
        S->>S: _step_state()
    end
    S-->>P: Final LatentStates
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:57-185](), [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:22-28]()

---

## Perturbation Mechanism

STG relies on the ability to perturb the transformer's forward pass. This is managed via the `PerturbationConfig` and `BatchedPerturbationConfig` classes [packages/ltx-core/src/ltx_core/guidance/perturbations.py:49-110]().

### Perturbation Types
*   `SKIP_VIDEO_SELF_ATTN`: Skips self-attention for video tokens [packages/ltx-core/src/ltx_core/guidance/perturbations.py:16]().
*   `SKIP_AUDIO_SELF_ATTN`: Skips self-attention for audio tokens [packages/ltx-core/src/ltx_core/guidance/perturbations.py:17]().
*   `SKIP_A2V_CROSS_ATTN`: Skips cross-attention from audio to video [packages/ltx-core/src/ltx_core/guidance/perturbations.py:18]().
*   `SKIP_V2A_CROSS_ATTN`: Skips cross-attention from video to audio [packages/ltx-core/src/ltx_core/guidance/perturbations.py:19]().

### Implementation in Transformer
In `BasicAVTransformerBlock`, the model checks the `perturbations` object to decide whether to skip an operation:
*   **Self-Attention**: Uses `perturbations.all_in_batch` to check if the current block index should skip self-attention [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:217-221]().
*   **Cross-Attention**: Similarly checks for `SKIP_A2V_CROSS_ATTN` and `SKIP_V2A_CROSS_ATTN` [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:291-325]().

**Sources:** [packages/ltx-core/src/ltx_core/guidance/perturbations.py:12-25](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:217-354]()

---

## Configuration: MultiModalGuiderParams

The `MultiModalGuiderParams` dataclass specifies guidance behavior for a single modality:

| Parameter | Type | Description |
|-----------|------|-------------|
| `cfg_scale` | `float` | Scale for CFG. 1.0 is disabled. |
| `stg_scale` | `float` | Scale for STG. 0.0 is disabled. |
| `stg_blocks` | `list[int] \| None` | Indices of transformer blocks to perturb for STG. |
| `rescale_scale` | `float` | Factor for rescaling guided noise to match conditional variance. |
| `modality_scale` | `float` | Scale for modality isolation guidance. |
| `skip_step` | `int` | Frequency of applying guidance (e.g., every N steps). |

**Sources:** [packages/ltx-core/src/ltx_core/components/guiders.py:302-315]()

---

## Gradient Estimation Sampling

For reduced step counts, LTX-2 provides `gradient_estimating_euler_denoising_loop`. This sampler uses a `ge_gamma` parameter (default 2.0) to apply velocity correction during the denoising loop, effectively estimating the gradient of the velocity to improve convergence speed [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:79-112]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:26-26](), [packages/ltx-pipelines/src/ltx_pipelines/utils/samplers.py:79-147]()

---

# Page: Inference Optimization

# Inference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/src/ltx_core/block_streaming/builder.py](packages/ltx-core/src/ltx_core/block_streaming/builder.py)
- [packages/ltx-core/src/ltx_core/block_streaming/disk.py](packages/ltx-core/src/ltx_core/block_streaming/disk.py)
- [packages/ltx-core/src/ltx_core/block_streaming/provider.py](packages/ltx-core/src/ltx_core/block_streaming/provider.py)
- [packages/ltx-core/src/ltx_core/quantization/__init__.py](packages/ltx-core/src/ltx_core/quantization/__init__.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py](packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py)
- [packages/ltx-core/src/ltx_core/quantization/policy.py](packages/ltx-core/src/ltx_core/quantization/policy.py)
- [packages/ltx-pipelines/docs/optimization.md](packages/ltx-pipelines/docs/optimization.md)
- [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py](packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py)

</details>



This document documents quantization, memory optimizations, block streaming, and performance tuning for LTX-2 inference. It covers precision reduction (FP8/NVFP4), attention acceleration, LoRA fusion, and the block streaming weight system for running large models on memory-constrained hardware.

## Overview

LTX-2 inference optimization focuses on five key areas:

1.  **Precision Reduction**: FP8 weight storage (via `fp8-cast` or `fp8-scaled-mm`) and NVFP4 for Blackwell GPUs to reduce memory footprint and increase throughput [packages/ltx-pipelines/docs/optimization.md:5-16]().
2.  **Block Streaming**: A weight-management system that streams transformer blocks from CPU RAM or disk to GPU VRAM on-demand [packages/ltx-core/src/ltx_core/block_streaming/builder.py:56-82]().
3.  **Compilation (`torch.compile`)**: Opt-in compilation of transformer blocks with support for shape-polymorphic sequence dimensions and CUDA-graph capture [packages/ltx-pipelines/docs/optimization.md:72-117]().
4.  **Attention Acceleration**: Integration with FlashAttention 4, FlashAttention 3, and xFormers for high-speed attention kernels [packages/ltx-core/src/ltx_core/model/transformer/attention.py:147-194]().
5.  **Step Reduction**: Optimized distilled pipelines and second-order samplers to reduce denoising iterations [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:61-62]().

**Sources:** [packages/ltx-core/src/ltx_core/block_streaming/builder.py:56-82](), [packages/ltx-pipelines/docs/optimization.md:1-120](), [packages/ltx-core/src/ltx_core/model/transformer/attention.py:147-194]()

## Precision Reduction and Quantization

LTX-2 supports several quantization strategies defined through the `QuantizationPolicy` class [packages/ltx-core/src/ltx_core/quantization/policy.py:10-24](). These policies manage how weights are stored, loaded, and fused with LoRAs.

### Quantization Policies

| Policy | Implementation | Hardware | Key Code Entities |
| :--- | :--- | :--- | :--- |
| **FP8 Cast** | Weights stored in `float8_e4m3fn`. Upcast to input dtype during forward. | Any CUDA GPU | `Fp8CastLinear`, `fp8_cast_fuse_rule` |
| **FP8 Scaled MM** | Weights stored in `float8_e4m3fn` with per-tensor scales. Uses `torch._scaled_mm`. | Hopper+ (H100+) | `FP8Linear`, `fp8_scaled_mm_fuse_rule` |
| **NVFP4 Cast** | Online BF16→NVFP4 for allowlisted DiT Linears. | Blackwell (SM 10.0) | `ltx_kernels.nvfp4`, `nvfp4_cpp` |
| **NVFP4 Prequant** | Load pre-quantized NVFP4 checkpoints (uint8 packed + scales). | Blackwell (SM 10.0) | `NVFP4Linear`, `nvfp4_cpp` |

**Sources:** [packages/ltx-pipelines/docs/optimization.md:9-16](), [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:23-48](), [packages/ltx-core/src/ltx_core/quantization/policy.py:10-24]()

### FP8 Scaled Matrix Multiplication (`fp8-scaled-mm`)
Designed for Hopper architecture, this mode replaces `nn.Linear` with `FP8Linear` [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:111-133](). 
- **Operation**: It uses `torch._scaled_mm` with `use_fast_accum=True` for high performance [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:59-66]().
- **Discovery**: `get_fp8_swap_module_ops` automatically identifies layers to swap by checking for `.weight_scale` siblings in the checkpoint [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:136-152]().

### NVFP4 Quantization
For Blackwell architecture (SM 10.0), LTX-2 provides specialized NVFP4 support via `ltx-kernels` [packages/ltx-pipelines/docs/optimization.md:15-16]().
- **NVFP4 Cast**: Performs online conversion of BF16 weights to NVFP4 [packages/ltx-pipelines/docs/optimization.md:15]().
- **NVFP4 Prequant**: Loads packed uint8 weights and block scales from a pre-quantized checkpoint. Every discovered NVFP4 Linear is hosted as an `NVFP4Linear` [packages/ltx-pipelines/docs/optimization.md:16]().

### LoRA Fusion Logic
Fusion is handled by `fuse_lora_weights`, which iterates through affected keys and applies a `FuseRule` [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:119-151]().
- **Aggregation**: LoRA $B \times A$ products are accumulated in `aggregation_dtype` (usually BF16) via `aggregate_lora_products` [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:99-116]().
- **Scaled Fusion**: For `fp8-scaled-mm`, the fusion process (`_fp8_scaled_mm_fuse`) dequantizes the weight using its `.weight_scale`, adds the LoRA delta, and re-quantizes to find the new optimal scale [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:167-187]().

## Block Streaming System

The Block Streaming system allows running models that exceed GPU VRAM by keeping only a subset of transformer blocks on the GPU at any time.

### Architecture Overview

```mermaid
graph TD
    subgraph "CPU/Disk Storage"
        D_SFT["DiskTensorReader (Safetensors)"]
        D_LORA["LoraSource (Pinned Memory)"]
        PINNED["PinnedBlock (CPU Buffer)"]
    end

    subgraph "Streaming Logic"
        S_BUILDER["StreamingModelBuilder"]
        S_READER["DiskBlockReader"]
        S_PROV["WeightsProvider"]
    end

    subgraph "GPU Execution"
        G_POOL["BufferPool (GPU Slots)"]
        G_SYNC["StreamSync (Copy Stream)"]
        G_BLOCK["CachedBlock (GPU Views)"]
    end

    D_SFT --> S_READER
    S_READER --> PINNED
    PINNED --> S_PROV
    D_LORA --> S_PROV
    S_PROV --> G_SYNC
    G_SYNC --> G_POOL
    G_POOL --> G_BLOCK
    
    style G_BLOCK stroke-width:4px
```
**Sources:** [packages/ltx-core/src/ltx_core/block_streaming/builder.py:56-82](), [packages/ltx-core/src/ltx_core/block_streaming/provider.py:31-63](), [packages/ltx-core/src/ltx_core/block_streaming/disk.py:23-49]()

### Key Components
- **`StreamingModelBuilder`**: Immutable builder that constructs a `BlockStreamingWrapper`. It handles model configuration and sets up the streaming strategy [packages/ltx-core/src/ltx_core/block_streaming/builder.py:56-109]().
- **`WeightsProvider`**: Provides GPU-ready weights via H2D copy. It coordinates copy-vs-compute ordering and manages the block cache [packages/ltx-core/src/ltx_core/block_streaming/provider.py:31-64]().
- **`LoraSource`**: Pinned-memory cache of matched LoRA A/B factors backed by a single buffer, allowing fusion during the H2D transfer [packages/ltx-core/src/ltx_core/block_streaming/disk.py:85-128]().
- **`DiskBlockReader`**: Reads one block at a time from safetensors into provided buffers, optionally applying `SDOps` [packages/ltx-core/src/ltx_core/block_streaming/disk.py:50-80]().

### On-the-Fly LoRA Fusion
When streaming, LoRAs are fused during the H2D transfer in `_fuse_block_loras` [packages/ltx-core/src/ltx_core/block_streaming/provider.py:139-165](). It uses `aggregate_lora_products` to accumulate deltas before applying the `fuse_rule` directly into GPU memory [packages/ltx-core/src/ltx_core/block_streaming/provider.py:161-165]().

## Compilation and Graph Capture

LTX-2 supports `torch.compile` for speeding up inference, with specialized modes for CUDA graphs [packages/ltx-pipelines/docs/optimization.md:72-76]().

| Feature | Code Parameter | Description |
| :--- | :--- | :--- |
| **Dynamic Sequence** | `seq_dim_dynamic=true` | Marks the block's sequence dimension as dynamic to serve any token count without recompiling [packages/ltx-pipelines/docs/optimization.md:113](). |
| **CUDA-Graph Capture** | `capture=true` | Compiles each block once, then captures one CUDA graph around the whole block loop. Replays copy activations into static input buffers [packages/ltx-pipelines/docs/optimization.md:115-119](). |
| **STG Recompilation** | `recompile_perturbed_block` | Controls whether a separate block graph is traced for the STG-perturbed pass [packages/ltx-pipelines/docs/optimization.md:114](). |

**Sources:** [packages/ltx-pipelines/docs/optimization.md:72-117]()

## Attention Acceleration

LTX-2 selects the most efficient attention backend available at runtime via the `AttentionCallable` protocol [packages/ltx-core/src/ltx_core/model/transformer/attention.py:48-53]().

### Backend Dispatcher

```mermaid
graph TD
    subgraph "Attention Dispatcher"
        A_CALL["AttentionCallable Protocol"]
        A_DET["Backend Check (ltx_core.model.transformer.attention)"]
    end

    subgraph "Backends"
        B_FA4["FlashAttention4"]
        B_FA3["FlashAttention3"]
        B_MPS["MPSSdpaAttention"]
        B_PT["PytorchAttention (SDPA)"]
    end

    A_DET -->|Imported| B_FA4
    A_DET -->|Imported| B_FA3
    A_DET -->|Apple Silicon| B_MPS
    A_DET -->|Default| B_PT

    B_FA4 -.->|Calls| FA4_LIB["flash_attn_4_func"]
    B_MPS -.->|Calls| MPS_LIB["mps_sdpa.sdpa_opt"]
    B_PT -.->|Calls| PT_LIB["F.scaled_dot_product_attention"]
```
**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/attention.py:31-46](), [packages/ltx-core/src/ltx_core/model/transformer/attention.py:147-194]()

### Supported Backends
1.  **FlashAttention 4**: The highest performance backend for supported CUDA GPUs, utilizing `flash_attn_4_func` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:172-194]().
2.  **FlashAttention 3**: Targeted at Hopper GPUs via `flash_attn_interface.flash_attn_func` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:147-170]().
3.  **MPS-SDPA**: Specialized for Apple Silicon, routing to `mps_sdpa.sdpa_opt` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:102-144]().
4.  **PyTorch SDPA**: The default fallback using `torch.nn.functional.scaled_dot_product_attention` [packages/ltx-core/src/ltx_core/model/transformer/attention.py:66-99]().

## Performance Tuning for Pipelines

### Tiled VAE Processing
For high-resolution video, VAE encoding and decoding are memory-intensive. Pipelines use `TilingConfig` and `TileCountConfig` to process latents in spatial and temporal tiles [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:48, 89-95]().
- **`TILED_VAE_ENCODE_PIXEL_THRESHOLD`**: Defaults to 512x768. Resolutions above this trigger tiled encoding [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:88]().

### Distilled Sigma Schedules
Inference speed is boosted by using distilled models and LoRAs with fixed step counts.
- **Stage 1**: Uses `DISTILLED_SIGMA_VALUES` (typically 8 steps) [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:61]().
- **Stage 2**: Uses `STAGE_2_DISTILLED_SIGMA_VALUES` (typically 2-step refinement) [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:61, 94]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/hdr_ic_lora.py:61-105](), [packages/ltx-pipelines/docs/optimization.md:62-70]()

---

# Page: Multi-GPU Inference

# Multi-GPU Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/docs/multigpu/README.md](packages/ltx-pipelines/docs/multigpu/README.md)
- [packages/ltx-pipelines/docs/multigpu/controller.md](packages/ltx-pipelines/docs/multigpu/controller.md)
- [packages/ltx-pipelines/docs/multigpu/pipeline-setup.md](packages/ltx-pipelines/docs/multigpu/pipeline-setup.md)
- [packages/ltx-pipelines/docs/multigpu/sequence-parallel.md](packages/ltx-pipelines/docs/multigpu/sequence-parallel.md)
- [packages/ltx-pipelines/src/ltx_pipelines/dfr_mgpu.py](packages/ltx-pipelines/src/ltx_pipelines/dfr_mgpu.py)
- [packages/ltx-pipelines/src/ltx_pipelines/multigpu/fleet.py](packages/ltx-pipelines/src/ltx_pipelines/multigpu/fleet.py)

</details>



Multi-GPU (MGPU) inference in LTX-2 is a latency-reduction tool designed to speed up a single generation by splitting denoising steps and VAE decoding across multiple GPUs on a single server (e.g., H100, B200 nodes). It is **not** a memory-saving tool for fitting larger models; the working copy of the transformer is replicated on every GPU to ensure high-speed execution [packages/ltx-pipelines/docs/multigpu/README.md:7-15]().

## Architecture Overview

The system is orchestrated by the `MGPUController`, which manages a fleet of worker processes (one per GPU) running in SPMD (Single Program, Multiple Data) lockstep [packages/ltx-pipelines/docs/multigpu/controller.md:5-7]().

### Code Entity Mapping: Multi-GPU Orchestration

The following diagrams show how high-level multi-GPU concepts map to specific classes and functions within the codebase.

**System to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MGPU Controller"]
        B["Sequence Parallelism"]
        C["Tiled Data Parallelism"]
        D["Weight Tracking"]
    end

    subgraph "Code Entity Space"
        A1["MGPUController"]
        A2["MGPURunner"]
        B1["SequenceParallelBuilder"]
        B2["ltx_kernels.All2All"]
        C1["TiledDataParallelBuilder"]
        C2["DistributedDecoderBuilder"]
        D1["TransformerWeightTracker"]
        D2["ModelRegistry"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
**Sources:** [packages/ltx-pipelines/docs/multigpu/README.md:38-45](), [packages/ltx-pipelines/docs/multigpu/controller.md:35-40](), [packages/ltx-pipelines/docs/multigpu/pipeline-setup.md:21-22]().

**Data Flow: Controller to Workers**
```mermaid
sequenceDiagram
    participant C as MGPUController
    participant R as Relay (Rank 0)
    participant W as Workers (Rank 1..N)
    
    C->>R: dispatch(_Job)
    Note over R: Extract Tensors
    R-->>W: NCCL broadcast_object_list (Skeleton)
    R-->>W: NCCL broadcast (Tensors)
    Note over R,W: Execute MGPURunner.__call__
    W->>C: Result Queue (Yields)
    R->>C: Result Queue (Yields)
    C->>User: Stream Output
```
**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/multigpu/fleet.py:76-99](), [packages/ltx-pipelines/src/ltx_pipelines/multigpu/fleet.py:113-130]().

---

## Core Components

### MGPUController and MGPURunner
The `MGPUController` spawns worker processes and manages the job lifecycle. It uses a `Stream` object to return results to the user as they are yielded by the workers [packages/ltx-pipelines/docs/multigpu/controller.md:28-34]().
*   **One job at a time:** The controller enforces a single-job contract; concurrent `stream()` calls raise `ControllerBusyError` [packages/ltx-pipelines/docs/multigpu/controller.md:90-95]().
*   **Transparent Tensors:** Top-level tensors passed to `stream()` are automatically broadcast over NCCL, while return tensors use shared memory/CUDA IPC to avoid pickling overhead [packages/ltx-pipelines/docs/multigpu/controller.md:75-87]().

### TransformerWeightTracker
This class manages the two copies of weights required for efficient LoRA hot-swapping in a multi-GPU environment [packages/ltx-pipelines/docs/multigpu/pipeline-setup.md:82-84]():
1.  **Working Copy:** A full replica on every GPU. LoRAs are fused here in place [packages/ltx-pipelines/docs/multigpu/pipeline-setup.md:91-97]().
2.  **Clean Weights:** An immutable backup sharded across GPUs (~1/N memory per rank). This allows resetting the working copy to a pre-LoRA state without reloading from disk [packages/ltx-pipelines/docs/multigpu/pipeline-setup.md:98-105]().

---

## Parallelism Techniques

### Sequence Parallelism (SP)
SP splits the **token (sequence) dimension** across GPUs. It is numerically equivalent to single-GPU inference [packages/ltx-pipelines/docs/multigpu/sequence-parallel.md:5-18]().
*   **AttentionManager:** Manages the `all2all` buffers and sequence length updates [packages/ltx-core/src/ltx_core/multigpu/transformer/attention.py:18-25]().
*   **ltx-kernels:** Requires the `ltx_kernels.All2All` CUDA op for high-speed head exchange between ranks [packages/ltx-pipelines/docs/multigpu/sequence-parallel.md:36-40]().
*   **Usage:** Default for Stage 1 in two-stage pipelines and both stages in DFR [packages/ltx-pipelines/docs/multigpu/sequence-parallel.md:20-24]().

### Tiled Data Parallelism (TDP)
Used for Stage 2 upscaling, TDP assigns one spatial tile per GPU. It is primarily used for resolutions outside the original training distribution [packages/ltx-pipelines/docs/multigpu/README.md:41]().

### Distributed Decoder
The `DistributedDecoderBuilder` allows latent tiles to be decoded in parallel across the fleet. Rank 0 (the driver) assembles the final pixel-space video [packages/ltx-pipelines/docs/multigpu/README.md:42](), [packages/ltx-pipelines/src/ltx_pipelines/dfr_mgpu.py:53-55]().

### Distributed Gemma
Text encoding is parallelized using two strategies:
1.  **AccelerateGemmaBuilder:** Uses Accelerate `device_map` to shard the Gemma model across GPUs [packages/ltx-pipelines/docs/multigpu/README.md:106]().
2.  **BatchParallelGemmaBuilder:** Replicates the model and splits prompts across the fleet [packages/ltx-pipelines/docs/multigpu/README.md:106]().

---

## Multi-GPU Runners

LTX-2 provides pre-configured runners for common pipelines:
*   **`ti2vid_two_stages_mgpu`**: SP for Stage 1, TDP for Stage 2 [packages/ltx-pipelines/docs/multigpu/README.md:57]().
*   **`dfr_mgpu`**: SP for both DFR base and detailing stages. Designed for 4K generation, supporting up to ~514k tokens [packages/ltx-pipelines/src/ltx_pipelines/dfr_mgpu.py:48-52]().
*   **`distilled_mgpu`**: SP for the shared distilled stage [packages/ltx-pipelines/docs/multigpu/README.md:59]().

**Sources:**
* [packages/ltx-pipelines/docs/multigpu/README.md:1-106]()
* [packages/ltx-pipelines/docs/multigpu/controller.md:1-115]()
* [packages/ltx-pipelines/docs/multigpu/pipeline-setup.md:1-121]()
* [packages/ltx-pipelines/docs/multigpu/sequence-parallel.md:1-104]()
* [packages/ltx-pipelines/src/ltx_pipelines/dfr_mgpu.py:1-60]()
* [packages/ltx-pipelines/src/ltx_pipelines/multigpu/fleet.py:39-153]()

---

# Page: LTX-Trainer Package

# LTX-Trainer Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



The **ltx-trainer** package provides a complete training and fine-tuning infrastructure for LTX-2 audio-video generation models. It implements data preprocessing pipelines, configurable training strategies (LoRA, full fine-tuning, IC-LoRA), validation sampling, and memory optimization techniques that enable training 19B-parameter models on consumer GPUs.

This document covers the package architecture, core components, and system design. For step-by-step usage instructions, see the [Quick Start Guide](#5.1). For detailed configuration options, see the [Configuration System](#5.3). For information about the models being trained, see the [LTX-Core Package](#3).

## Package Structure and Dependencies

The ltx-trainer package is organized as a self-contained training framework within the LTX-2 monorepo. It depends on `ltx-core` for model definitions and components, and provides the foundation for fine-tuning models used in `ltx-pipelines`.

```mermaid
graph TB
    subgraph "ltx-trainer Package Structure"
        Scripts["scripts/<br/>━━━━━━━━━━━━━━<br/>train.py<br/>process_dataset.py<br/>process_videos.py<br/>process_captions.py<br/>decode_latents.py<br/>split_scenes.py<br/>caption_videos.py"]
        
        TrainerCore["ltx_trainer/<br/>━━━━━━━━━━━━━━<br/>trainer.py<br/>validation_runner.py"]
        
        Config["ltx_trainer/config/<br/>━━━━━━━━━━━━━━<br/>config.py<br/>training_strategy.py"]
        
        Strategies["ltx_trainer/training_strategies/<br/>━━━━━━━━━━━━━━<br/>flexible_training_strategy.py<br/>base_training_strategy.py"]
        
        DataLoading["ltx_trainer/datasets/<br/>━━━━━━━━━━━━━━<br/>precomputed.py"]
        
        ConfigFiles["configs/<br/>━━━━━━━━━━━━━━<br/>t2v_lora.yaml<br/>t2v_lora_low_vram.yaml<br/>v2v_ic_lora.yaml"]
    end
    
    subgraph "External Dependencies"
        LTXCore["ltx-core Package<br/>━━━━━━━━━━━━━━<br/>LTXModel<br/>VideoVAE<br/>AudioVAE<br/>Schedulers<br/>Guiders"]
        
        Accelerate["Accelerate Library<br/>━━━━━━━━━━━━━━<br/>DistributedDataParallel<br/>Mixed Precision<br/>Gradient Accumulation"]
        
        PEFT["PEFT Library<br/>━━━━━━━━━━━━━━<br/>LoraConfig<br/>get_peft_model"]
        
        Quanto["Optimum-Quanto<br/>━━━━━━━━━━━━━━<br/>INT8/INT4/FP8<br/>Quantization"]
    end
    
    Scripts --> TrainerCore
    Scripts --> Config
    Scripts --> DataLoading
    
    ConfigFiles --> Config
    Config --> Strategies
    TrainerCore --> Strategies
    TrainerCore --> DataLoading
    
    TrainerCore --> LTXCore
    TrainerCore --> Accelerate
    TrainerCore --> PEFT
    TrainerCore --> Quanto
    
    Strategies --> LTXCore
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:12-54](), [packages/ltx-trainer/docs/configuration-reference.md:8-21]()

## Training System Architecture

The trainer follows a three-phase workflow: data preparation (offline preprocessing), training execution (iterative optimization), and validation (periodic quality checks). The unified `FlexibleTrainingStrategy` allows all modes (T2V, I2V, IC-LoRA, etc.) to be expressed through configuration.

```mermaid
graph TB
    subgraph "Phase 1: Data Preparation"
        RawVideos["Raw Videos<br/>+ Captions"]
        
        ProcessDataset["scripts/process_dataset.py<br/>━━━━━━━━━━━━━━<br/>Orchestrator script"]
        
        ProcessCaptions["scripts/process_captions.py<br/>━━━━━━━━━━━━━━<br/>Text encoding with Gemma"]
        
        ProcessVideos["scripts/process_videos.py<br/>━━━━━━━━━━━━━━<br/>Video encoding with VideoVAE"]
        
        Precomputed[".precomputed/<br/>━━━━━━━━━━━━━━<br/>latents/<br/>conditions/<br/>audio_latents/<br/>metadata.jsonl"]
    end
    
    subgraph "Phase 2: Training Execution"
        TrainScript["scripts/train.py<br/>━━━━━━━━━━━━━━<br/>Entry point"]
        
        LtxvTrainer["trainer.LtxvTrainer<br/>━━━━━━━━━━━━━━<br/>Main training loop"]
        
        Strategy["FlexibleTrainingStrategy<br/>━━━━━━━━━━━━━━<br/>Conditioning Logic<br/>ModalityConfig"]
        
        DataLoader["datasets.PrecomputedDataset<br/>━━━━━━━━━━━━━━<br/>Precomputed latents"]
        
        ModelSetup["Model Initialization<br/>━━━━━━━━━━━━━━<br/>load_transformer()<br/>quantize_model()<br/>get_peft_model()"]
    end
    
    subgraph "Phase 3: Validation"
        ValRunner["validation_runner.ValidationRunner<br/>━━━━━━━━━━━━━━<br/>Generate test outputs"]
        
        SigmaTracker["sigma_tracker.SigmaBucketTracker<br/>━━━━━━━━━━━━━━<br/>Monitor loss per sigma"]
        
        SaveCheckpoints["Checkpoint Management<br/>━━━━━━━━━━━━━━<br/>save_file()<br/>ConfigFingerprint"]
    end
    
    RawVideos --> ProcessDataset
    ProcessDataset --> ProcessCaptions
    ProcessDataset --> ProcessVideos
    ProcessCaptions --> Precomputed
    ProcessVideos --> Precomputed
    
    TrainScript --> LtxvTrainer
    LtxvTrainer --> Strategy
    LtxvTrainer --> ModelSetup
    
    Precomputed --> DataLoader
    DataLoader --> Strategy
    
    Strategy --> ValRunner
    ValRunner --> SaveCheckpoints
    LtxvTrainer --> SigmaTracker
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-133](), [packages/ltx-trainer/docs/configuration-reference.md:23-42]()

## Core Training Components

The training system is built around several key classes that orchestrate the training process. The `LtxvTrainer` class serves as the main coordinator.

### LtxvTrainer Class

The `LtxvTrainer` class implements the main training loop, model initialization, and checkpoint management [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-133](). It coordinates between the configuration system, data loading, training strategies, and validation sampling.

Key responsibilities:
- **Model Loading:** Initializes the transformer and embeddings processor from local `.safetensors` files, supporting both unified and split layout checkpoints [packages/ltx-trainer/docs/configuration-reference.md:63-98]().
- **Quantization:** Applies model quantization (INT8, INT4, FP8) via `optimum-quanto` for memory efficiency, utilizing a block-by-block approach for large transformers [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]().
- **PEFT Integration:** Configures LoRA adapters including rank, alpha, and target modules (e.g., `to_q`, `to_k`, `to_v`) [packages/ltx-trainer/docs/configuration-reference.md:132-141]().
- **Loss Monitoring:** Tracks loss across different noise levels using `SigmaBucketTracker` [packages/ltx-trainer/src/ltx_trainer/trainer.py:131]().
- **State Management:** Uses `ConfigFingerprint` to ensure resume compatibility [packages/ltx-trainer/src/ltx_trainer/trainer.py:52]().

### Flexible Training Strategy

The `FlexibleTrainingStrategy` uses a `ModalityConfig` to define which modalities (video, audio) are generated (contribute to loss) and which act as conditioning [packages/ltx-trainer/src/ltx_trainer/config.py:8]().

- **Conditioning Types:** Supports `first_frame`, `prefix`, `suffix`, `mask`, `spatial_crop`, and `reference` [packages/ltx-trainer/src/ltx_trainer/config.py:36-128]().
- **Modality Control:** The `is_generated` flag determines if a modality is being trained or just providing context.
- **Unified Interface:** Allows switching from T2V to V2V (IC-LoRA) or A2V entirely through YAML configuration.

For details, see [Flexible Training Strategy](#5.8).

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:147-159](), [packages/ltx-trainer/docs/configuration-reference.md:27-41]()

### Validation Runner

The `ValidationRunner` manages sample generation during training. It loads model instances, caches prompt embeddings, and generates videos/audio to monitor progress [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:54]()

## Data Processing Pipeline

The preprocessing system transforms raw videos and captions into training-ready latents. This upfront computation enables efficient training by avoiding repeated encoding operations during the training loop.

- **Caption Processing:** Uses Gemma to encode text into embeddings via `process_captions.py`.
- **Video Processing:** Uses `VideoVAE` to encode pixels into latents via `process_videos.py`.
- **Audio Processing:** Extracts and encodes audio tracks into latents when enabled.
- **Resolution Bucketing:** Managed during the end-to-end `process_dataset.py` workflow.

For detailed preprocessing instructions, see [Dataset Preparation](#5.2).

## Configuration System

The trainer uses a hierarchical YAML configuration system based on Pydantic models [packages/ltx-trainer/src/ltx_trainer/config.py:4-10]().

- **ModelConfig:** Paths to checkpoints and training mode (LoRA vs Full) [packages/ltx-trainer/docs/configuration-reference.md:59-122]().
- **LoraConfig:** Rank, alpha, and target modules for adapters [packages/ltx-trainer/docs/configuration-reference.md:127-141]().
- **OptimizationConfig:** Learning rate, optimizer type (e.g., AdamW), and scheduler settings.
- **AccelerationConfig:** Quantization levels and 8-bit text encoder settings.
- **ValidationConfig:** Prompts, inference steps, and guidance scales.

For detailed configuration documentation, see [Configuration System](#5.3).

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:1-22]()

## Memory Optimization Architecture

The trainer implements a comprehensive multi-layered memory optimization strategy that enables training 19B-parameter models on consumer GPUs (e.g., 32GB VRAM).

### Optimization Techniques
- **Block-by-Block Quantization:** Quantizes transformer blocks one by one on GPU to minimize peak VRAM during setup [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151]().
- **8-bit Text Encoder:** Optional loading of Gemma in 8-bit precision [packages/ltx-trainer/src/ltx_trainer/trainer.py:117]().
- **Model Quantization:** Supports `int8-quanto`, `int4-quanto`, and `fp8-quanto` [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]().
- **Optimizer State Management:** Ability to free GPU memory and manage optimizer states during validation cycles [packages/ltx-trainer/src/ltx_trainer/trainer.py:39]().

For details, see [Memory Optimization](#5.6).

## Utility Scripts

The package includes helper scripts for dataset preparation and debugging:

| Script | Purpose |
| :--- | :--- |
| `process_dataset.py` | End-to-end orchestration of latent and embedding computation. |
| `decode_latents.py` | Decodes precomputed latents to verify data quality. |
| `split_scenes.py` | Detects scenes and splits long videos. |
| `caption_videos.py` | Auto-generates captions for videos. |
| `train.py` | Main entry point for starting training runs. |

For details, see [Utility Scripts](#5.7).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/.gitignore](packages/ltx-trainer/.gitignore)
- [packages/ltx-trainer/README.md](packages/ltx-trainer/README.md)
- [packages/ltx-trainer/docs/quick-start.md](packages/ltx-trainer/docs/quick-start.md)
- [packages/ltx-trainer/docs/troubleshooting.md](packages/ltx-trainer/docs/troubleshooting.md)

</details>



This page provides a step-by-step guide to get started with training LTX-2 models. It covers installation, dataset preparation, configuration, and running your first training session using the `ltx-trainer` package, including support for the latest **LTX 2.5** models.

**Scope**: This guide focuses on the minimal steps required to train a LoRA adapter. For detailed information on specific topics, refer to:
- Dataset preprocessing details: [5.2 Dataset Preparation]()
- Configuration options: [5.3 Configuration System]()
- Training implementation details: [5.4 Training Implementation]()
- Memory optimization strategies: [5.6 Memory Optimization]()

---

## Prerequisites

Before beginning, ensure you have the following resources and hardware available:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **LTX Model Checkpoint** | `.safetensors` file(s) | Supports LTX-2, LTX-2.3, and **LTX 2.5** [packages/ltx-trainer/docs/quick-start.md:9-11](). |
| **Gemma Text Encoder** | Local directory or file | **LTX 2.5** requires fine-tuned Gemma 4 root (e.g., `gemma4-12b-ltx-v1`) [packages/ltx-trainer/docs/quick-start.md:12-15](). |
| **Operating System** | Linux with CUDA 13+ | Required for `triton` dependency [packages/ltx-trainer/docs/quick-start.md:16](). |
| **GPU** | 80GB VRAM (recommended) | 32GB GPUs: use `t2v_lora_low_vram.yaml` [packages/ltx-trainer/docs/quick-start.md:17-19](). |

**Checkpoint Layouts**:
- **Unified**: A single `.safetensors` file containing the transformer, VAEs, and vocoder [packages/ltx-trainer/README.md:37-38]().
- **Split (LTX 2.5)**: Individual files for transformer, packed text encoder, video VAE, and audio VAE [packages/ltx-trainer/README.md:39-40]().

Sources: [packages/ltx-trainer/docs/quick-start.md:5-20](), [packages/ltx-trainer/README.md:34-46]()

---

## Installation

### Step 1: Install uv Package Manager

The LTX-2 trainer uses `uv` for dependency management. Install it if not already available:

```bash
# Install uv (see https://docs.astral.sh/uv/getting-started/installation/)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Step 2: Clone Repository and Install Dependencies

```bash
# Clone the LTX-2 repository
git clone https://github.com/Lightricks/LTX-2
cd LTX-2

# Install all monorepo dependencies from root
uv sync

# Navigate to trainer package
cd packages/ltx-trainer
```

The `ltx-trainer` package automatically installs internal dependencies `ltx-core` and `ltx-pipelines` from the monorepo [packages/ltx-trainer/docs/quick-start.md:39-41]().

**Important**: Always use `uv run` to execute scripts to ensure the correct virtual environment is used [packages/ltx-trainer/docs/troubleshooting.md:121-123]().

Sources: [packages/ltx-trainer/docs/quick-start.md:21-42](), [packages/ltx-trainer/docs/troubleshooting.md:109-123]()

---

## Training Workflow Overview

The following diagram shows the complete quick start workflow from raw data to trained model:

### Data and Execution Flow
```mermaid
graph TB
    subgraph "Prerequisites"
        ModelCkpt["LTX Checkpoint (.safetensors)"]
        GemmaDir["Gemma Root/File"]
        RawVideos["Raw Videos"]
    end
    
    subgraph "Step 1: Preprocessing"
        SplitScript["scripts/split_scenes.py"]
        CaptionScript["scripts/caption_videos.py"]
        DatasetJSON["dataset.json"]
    end
    
    subgraph "Step 2: Compute Latents"
        ProcessScript["scripts/process_dataset.py"]
        
        subgraph "Preprocessing Outputs"
            PrecompDir[".precomputed/"]
            LatentsDir["latents/"]
            ConditionsDir["conditions/"]
        end
    end
    
    subgraph "Step 3: Configure Training"
        ConfigYAML["configs/t2v_lora.yaml"]
        
        subgraph "Configuration Entities"
            ModelCfg["ModelConfig"]
            DataCfg["DataConfig"]
        end
    end
    
    subgraph "Step 4: Execute Training"
        TrainScript["scripts/train.py"]
        LtxvTrainer["LtxvTrainer"]
        
        subgraph "Training Logic"
            LoadModels["LtxvTrainer._load_models"]
            TrainLoop["LtxvTrainer.train() loop"]
            Validation["ValidationSampler"]
        end
        
        OutputDir["outputs/"]
    end
    
    RawVideos --> SplitScript
    SplitScript --> CaptionScript
    CaptionScript --> DatasetJSON
    
    DatasetJSON --> ProcessScript
    ModelCkpt --> ProcessScript
    GemmaDir --> ProcessScript
    
    ProcessScript --> PrecompDir
    
    ModelCkpt --> ConfigYAML
    GemmaDir --> ConfigYAML
    PrecompDir --> ConfigYAML
    
    ConfigYAML --> TrainScript
    TrainScript --> LtxvTrainer
    
    LtxvTrainer --> LoadModels
    LoadModels --> TrainLoop
    TrainLoop --> Validation
    Validation --> OutputDir
```

Sources: [packages/ltx-trainer/docs/quick-start.md:50-131](), [packages/ltx-trainer/README.md:28-31]()

---

## Step 1: Prepare Your Dataset

### 1.1 Optional: Split Long Videos into Scenes

```bash
uv run python scripts/split_scenes.py input.mp4 scenes_output_dir/ --filter-shorter-than 5s
```

Sources: [packages/ltx-trainer/docs/quick-start.md:61-62]()

### 1.2 Optional: Auto-Generate Captions

```bash
uv run python scripts/caption_videos.py scenes_output_dir/ --output dataset.json
```

Sources: [packages/ltx-trainer/docs/quick-start.md:64-65]()

### 1.3 Required: Preprocess Dataset

Compute latent representations and text embeddings. **Note**: LTX 2.5 features are not interchangeable with LTX-2.3; use a fresh directory or `--overwrite` [packages/ltx-trainer/docs/troubleshooting.md:163-172]().

```bash
uv run python scripts/process_dataset.py dataset.json \
    --resolution-buckets "960x544x49" \
    --model-path /path/to/checkpoint.safetensors \
    --text-encoder-path /path/to/gemma-root
```

**Alignment Constraint**: Frames must satisfy `(frames - 1) % T == 0`. For default VAE ($T=8$), valid counts include 1, 9, 17, 25, 33, 41, 49, etc [packages/ltx-trainer/docs/troubleshooting.md:196-202]().

Sources: [packages/ltx-trainer/docs/quick-start.md:67-80](), [packages/ltx-trainer/docs/troubleshooting.md:163-207]()

---

## Step 2: Configure Training

### Configuration Templates

| Config File | Use Case | Key Features |
|------------|----------|--------------|
| `t2v_lora.yaml` | Standard T2V | Baseline LoRA training [packages/ltx-trainer/docs/quick-start.md:88](). |
| `t2v_lora_low_vram.yaml` | 32GB GPUs | INT8, 8-bit opt, gradient checkpointing [packages/ltx-trainer/docs/quick-start.md:89](). |
| `v2v_ic_lora.yaml` | Video-to-Video | Uses reference video conditioning [packages/ltx-trainer/docs/quick-start.md:90](). |

### Model Path Configuration

For **Unified** checkpoints:
```yaml
model:
  model_path: "/path/to/ltx-2.x-checkpoint.safetensors"
  text_encoder_path: "/path/to/gemma-root"
```

For **Split** packs (LTX 2.5):
```yaml
model:
  model_path: "/path/to/transformer.safetensors"
  text_encoder_path: "/path/to/packed-text-encoder.safetensors"
  video_vae_path: "/path/to/video-vae.safetensors"
  audio_vae_path: "/path/to/audio-vae.safetensors"
```

Sources: [packages/ltx-trainer/docs/quick-start.md:94-115](), [packages/ltx-trainer/docs/troubleshooting.md:143-151]()

---

## Step 3: Start Training

### Execution Commands

**Single GPU**:
```bash
uv run python scripts/train.py configs/t2v_lora.yaml
```

**Multi-GPU (Accelerate)**:
```bash
uv run accelerate launch scripts/train.py configs/t2v_lora.yaml
```

Sources: [packages/ltx-trainer/docs/quick-start.md:119-131]()

---

## Agent-Assisted Training

Use the `train-model` skill for an end-to-end guided run. It implement a 9-phase workflow to automate hardware probing, dataset preprocessing, and monitoring [packages/ltx-trainer/README.md:28-30]().

### Skill Orchestration
```mermaid
graph LR
    subgraph "train-model Agent Skill"
        Intent["Intent Analysis"] --> Probe["Hardware/Data Probe"]
        Probe --> Plan["Training Plan"]
        Plan --> Preproc["Preprocess Latents"]
        Preproc --> Launch["Launch scripts/train.py"]
        Launch --> Monitor["Monitor/Validate"]
    end
```

Sources: [packages/ltx-trainer/docs/quick-start.md:45-49](), [packages/ltx-trainer/README.md:28-31]()

---

## Testing Trained Models

### Verifying Precomputed Data
Use `decode_latents.py` to verify that your preprocessed data is correct before training:
```bash
uv run python scripts/decode_latents.py .precomputed/latents/ debug_output/ --model-path /path/to/model.safetensors
```

### Running Inference
Trained LoRA adapters are saved in `output_dir/checkpoints/`. Use the `inference.py` script to test them:
```bash
uv run python scripts/inference.py --checkpoint /path/to/trained_lora.safetensors ...
```

Sources: [packages/ltx-trainer/docs/quick-start.md:155-157](), [packages/ltx-trainer/docs/troubleshooting.md:250-253]()

---

## Common Troubleshooting

| Issue | Solution |
|-------|----------|
| **VRAM OOM** | Enable `enable_gradient_checkpointing: true` or `load_text_encoder_in_8bit: true` [packages/ltx-trainer/docs/troubleshooting.md:16-32](). |
| **Gemma Mismatch** | LTX 2.5 requires LTX-specific Gemma 4; do not use vanilla Gemma 4 [packages/ltx-trainer/docs/troubleshooting.md:155-161](). |
| **Split Pack Error** | Explicitly define `video_vae_path` and `audio_vae_path` in config [packages/ltx-trainer/docs/troubleshooting.md:141-151](). |
| **Validation OOM** | Enable `offload_optimizer_during_validation: true` [packages/ltx-trainer/docs/troubleshooting.md:91-100](). |

Sources: [packages/ltx-trainer/docs/troubleshooting.md:5-103]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_dataset.py](packages/ltx-trainer/scripts/process_dataset.py)
- [packages/ltx-trainer/scripts/process_videos.py](packages/ltx-trainer/scripts/process_videos.py)

</details>



## Purpose and Scope

This page provides an overview of the dataset preparation workflow for training LTX-2 models. Dataset preparation is a **one-time preprocessing step** that converts raw videos, audio, and captions into latent representations and text embeddings. This enables faster and more memory-efficient training by avoiding redundant encoding during the training loop.

This document covers:
- The rationale for preprocessing data.
- High-level workflow and convention-based column detection.
- Output structure and organization.
- Resolution bucketing concepts.

For detailed step-by-step instructions, see:
- [Processing Captions](#5.2.1) — Text embedding computation and Gemma encoding.
- [Processing Videos and Audio](#5.2.2) — Video/audio latent computation and scene detection.
- [Complete Dataset Processing](#5.2.3) — The `process_dataset.py` script and resolution bucketing.

## Why Preprocess Data?

The LTX-2 training system operates entirely in **latent space** rather than pixel space. During training, the following components are typically **frozen** and used only for feature extraction:

- **Video VAE Encoder** — Compresses video frames into latent representations [packages/ltx-trainer/scripts/process_videos.py:5-13]().
- **Audio VAE Encoder** — Compresses audio waveforms into latent representations [packages/ltx-trainer/scripts/process_videos.py:166-174]().
- **Gemma Text Encoder** — Converts text prompts into embeddings [packages/ltx-trainer/scripts/process_dataset.py:123-136]().

Since these encoders are frozen, their outputs are deterministic and can be **precomputed once**.

| Benefit | Description |
|---------|-------------|
| **Training Speed** | Loading precomputed `.pt` files is significantly faster than encoding raw media on every step [packages/ltx-trainer/scripts/process_dataset.py:4-15](). |
| **Memory Efficiency** | Latent tensors are much smaller than raw video frames, reducing GPU VRAM pressure. |
| **Determinism** | Ensures identical inputs across training runs. |
| **Debugging** | Precomputed latents can be verified using `LatentsDecoder` before launching large-scale training [packages/ltx-trainer/scripts/process_dataset.py:24-24](). |

Sources: [packages/ltx-trainer/scripts/process_dataset.py:4-15](), [packages/ltx-trainer/scripts/process_videos.py:5-13]()

## Preprocessing Workflow

Preprocessing bridges the gap between raw media files and the training-ready latent space.

**Workflow Diagram: Natural Language to Code Entity Space**
```mermaid
graph TB
    subgraph "Input Preparation"
        RawVideos["Raw Video Files<br/>.mp4, .avi, etc."]
        RawCaptions["Text Captions<br/>manual or generated"]
        
        RawVideos --> SplitScenes["split_scenes.py<br/>(Scene Detection)"]
        SplitScenes --> Scenes["Scene Segments"]
        
        Scenes --> CaptionGen["caption_videos.py<br/>(Auto-Captioning)"]
        RawCaptions --> CaptionGen
        
        CaptionGen --> DatasetFile["dataset.json/csv/jsonl"]
    end
    
    subgraph "Preprocessing (Code Space)"
        DatasetFile --> process_dataset["process_dataset.py"]
        
        process_dataset --> compute_captions_embeddings["compute_captions_embeddings"]
        process_dataset --> compute_latents["compute_latents"]
        
        compute_captions_embeddings --> Gemma["GemmaTextEncoder"]
        compute_latents --> VideoVAE["load_video_vae_encoder"]
        compute_latents --> AudioVAE["load_audio_vae_encoder"]
    end
    
    subgraph "Output Storage"
        Gemma --> ConditionsDir[".precomputed/conditions/"]
        VideoVAE --> LatentsDir[".precomputed/latents/"]
        AudioVAE --> AudioLatentsDir[".precomputed/audio_latents/"]
    end
    
    subgraph "Training Ready"
        ConditionsDir --> LtxvTrainer["LtxvTrainer<br/>(DataLoader)"]
        LatentsDir --> LtxvTrainer
        AudioLatentsDir --> LtxvTrainer
    end
```

**Workflow Steps:**

1.  **Detect Columns**: `process_dataset.py` uses `detect_dataset_columns` to find relevant media and text fields [packages/ltx-trainer/scripts/process_dataset.py:88-88]().
2.  **Phase 1: Text encoder**: Precompute embeddings via `compute_captions_embeddings` [packages/ltx-trainer/scripts/process_dataset.py:123-136]().
3.  **Phase 2: Video VAE**: Precompute visual latents via `compute_latents` [packages/ltx-trainer/scripts/process_dataset.py:148-162]().

Sources: [packages/ltx-trainer/scripts/process_dataset.py:87-162](), [packages/ltx-trainer/scripts/process_videos.py:26-34]()

## Convention-Based Column Detection

The `process_dataset.py` script uses a convention-based approach defined in `_KNOWN_ROLES` to determine which encoder to use for each column in your metadata file [packages/ltx-trainer/scripts/process_dataset.py:51-51]().

| Column Name | Encoder | Output Directory |
| :--- | :--- | :--- |
| `video` (or `media_path`) | Video VAE | `latents/` |
| `audio` | Audio VAE | `audio_latents/` |
| `reference_video` | Video VAE | `reference_latents/` |
| `reference_audio` | Audio VAE | `reference_audio_latents/` |
| `video_mask` | Downsampler | `video_masks/` |
| `audio_mask` | Downsampler | `audio_masks/` |
| `caption` | Text Encoder | `conditions/` |

[packages/ltx-trainer/scripts/process_dataset.py:7-15](), [packages/ltx-trainer/scripts/process_dataset.py:51-52]()

## Dataset File Structure and Code Mapping

The following diagram shows how `process_dataset.py` maps dataset metadata to the file system.

```mermaid
graph TB
    subgraph "Dataset Directory Structure"
        Metadata["dataset.json"]
        Videos["videos/*.mp4"]
        Precomputed[".precomputed/"]
    end
    
    subgraph "Internal Script Logic"
        Detect["detect_dataset_columns"]
        Resolve["_resolve_columns"]
        ComputeC["compute_captions_embeddings"]
        ComputeL["compute_latents"]
    end
    
    Metadata --> Detect
    Detect --> Resolve
    Resolve --> ComputeC
    Resolve --> ComputeL
    
    ComputeC --> Conditions[".precomputed/conditions/*.pt"]
    ComputeL --> Latents[".precomputed/latents/*.pt"]
    ComputeL --> ALatents[".precomputed/audio_latents/*.pt"]
    ComputeL --> RLatents[".precomputed/reference_latents/*.pt"]
```

**Directory Layout Example:**
By default, the script creates a `.precomputed` directory relative to the dataset file [packages/ltx-trainer/scripts/process_dataset.py:116-116]().

```text
dataset_root/
├── dataset.json                          
├── videos/                               
└── .precomputed/                         
    ├── latents/                          # Video latents [line 152]
    ├── conditions/                       # Text embeddings [line 125]
    ├── audio_latents/                    # Audio latents [line 143]
    └── reference_latents/                # IC-LoRA reference latents [line 177]
```

Sources: [packages/ltx-trainer/scripts/process_dataset.py:107-185]()

## Resolution Buckets

Resolution buckets define the spatial and temporal dimensions for preprocessing. The `MediaDataset` class handles resizing and cropping media to fit these buckets [packages/ltx-trainer/scripts/process_videos.py:83-92]().

- **Format**: Specified as a list of `(frames, height, width)` tuples [packages/ltx-trainer/scripts/process_videos.py:99-99]().
- **Bucket Selection**: The `BucketSampler` groups videos by their target resolution to minimize padding during batch processing [packages/ltx-trainer/scripts/process_videos.py:9-9]().
- **Reference Downscaling**: For IC-LoRA, `reference_downscale_factor` and `reference_temporal_scale_factor` allow processing reference videos at lower resolutions or frame rates than the target [packages/ltx-trainer/scripts/process_dataset.py:71-72]().

Sources: [packages/ltx-trainer/scripts/process_videos.py:83-122](), [packages/ltx-trainer/scripts/process_dataset.py:165-173]()

## Key Preprocessing Features

- **Resume and Overwrite**: The script supports an `overwrite` flag to re-process existing files [packages/ltx-trainer/scripts/process_dataset.py:76-76]().
- **Multi-GPU Support**: Utilizes `accelerate.PartialState` for distributed processing [packages/ltx-trainer/scripts/process_videos.py:27-27]().
- **LoRA Trigger Words**: Prepend a trigger word to all captions using `lora_trigger` in `compute_captions_embeddings` [packages/ltx-trainer/scripts/process_dataset.py:118-119]().
- **Memory Optimization**: Use `load_text_encoder_in_8bit` to reduce VRAM usage of the Gemma text encoder during preprocessing [packages/ltx-trainer/scripts/process_dataset.py:75-75]().
- **Audio Extraction**: Automatically extracts and trims audio to match video duration if `with_audio` is enabled [packages/ltx-trainer/scripts/process_videos.py:167-172]().

Sources: [packages/ltx-trainer/scripts/process_dataset.py:55-77](), [packages/ltx-trainer/scripts/process_videos.py:167-174]()

## Next Steps

1. **[Processing Captions](#5.2.1)** — Learn how text is tokenized and stored as precomputed embeddings.
2. **[Processing Videos and Audio](#5.2.2)** — Details on latent computation and scene detection.
3. **[Complete Dataset Processing](#5.2.3)** — Using the end-to-end pipeline and IC-LoRA reference generation.

---

# Page: Processing Captions

# Processing Captions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_captions.py](packages/ltx-trainer/scripts/process_captions.py)

</details>



## Purpose and Scope

This page documents the caption preprocessing pipeline implemented in `process_captions.py` [packages/ltx-trainer/scripts/process_captions.py:1-12](). This script processes text captions from metadata files and generates precomputed text embeddings using the Gemma text encoder. These embeddings are saved to disk as `.pt` files and consumed during training to avoid expensive recomputation of text encodings during every epoch.

For video encoding and latent computation, see **5.2.2 Processing Videos and Audio**. For complete audio-video dataset orchestration, see **5.2.3 Complete Dataset Processing**. Additionally, for automated caption generation using multimodal models like Qwen-Omni or Gemini, see the `ltx_trainer.captioning` module [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-20]().

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:1-12](), [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-20]()

## Processing Workflow

The caption processing pipeline transforms raw text captions into precomputed embeddings through the following stages:

### Caption Processing Data Flow
```mermaid
graph TB
    Input["Metadata File<br/>(CSV/JSON/JSONL)"]
    
    subgraph "CaptionsDataset [packages/ltx-trainer/scripts/process_captions.py]"
        LoadData["_load_caption_data()<br/>Parse metadata file"]
        CleanLLM["_clean_llm_prefixes()<br/>Remove LLM phrases<br/>(optional)"]
        AddTrigger["Prepend lora_trigger<br/>(optional)"]
        BuildIndex["Build output_paths<br/>and prompts lists"]
    end
    
    subgraph "Text Encoding [ltx_core.text_encoders.gemma]"
        LoadGemma["load_text_encoder()<br/>Load GemmaTextEncoder<br/>(bfloat16 or 8-bit)"]
        CreateDL["DataLoader<br/>batch_size=1"]
        PreprocessText["text_encoder._preprocess_text()<br/>Tokenize & encode"]
        MoveToCPU["Move to CPU<br/>.cpu().contiguous()"]
    end
    
    subgraph "Output Storage"
        CreateDirs["Create output directories<br/>Maintain folder structure"]
        SavePT["torch.save()<br/>prompt_embeds.pt<br/>prompt_attention_mask.pt"]
    end
    
    Input --> LoadData
    LoadData --> CleanLLM
    CleanLLM --> BuildIndex
    BuildIndex --> AddTrigger
    
    AddTrigger --> CreateDL
    LoadGemma --> PreprocessText
    CreateDL --> PreprocessText
    PreprocessText --> MoveToCPU
    MoveToCPU --> CreateDirs
    CreateDirs --> SavePT
```

**Workflow Steps:**

1. **Load metadata**: Parse CSV/JSON/JSONL file containing captions and media paths [packages/ltx-trainer/scripts/process_captions.py:146-155]().
2. **Clean prefixes**: Optionally remove common LLM-generated phrases like "This video shows" [packages/ltx-trainer/scripts/process_captions.py:213-220]().
3. **Add trigger**: Optionally prepend LoRA trigger word for activation during inference [packages/ltx-trainer/scripts/process_captions.py:139-144]().
4. **Encode text**: Load `GemmaTextEncoder` and process captions through `_preprocess_text()` [packages/ltx-trainer/scripts/process_captions.py:308-316]().
5. **Save embeddings**: Store tensors to disk maintaining the original folder structure [packages/ltx-trainer/scripts/process_captions.py:317-334]().

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:137-334](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:39-40]()

## CaptionsDataset Class

The `CaptionsDataset` class implements a PyTorch `Dataset` for caption-only preprocessing workflows [packages/ltx-trainer/scripts/process_captions.py:89-97](). It is responsible for mapping media paths to relative `.pt` output paths to ensure alignment with video/audio latents during training [packages/ltx-trainer/scripts/process_captions.py:157-166]().

### CaptionsDataset Architecture
```mermaid
classDiagram
    class CaptionsDataset {
        +Path dataset_file
        +str caption_column
        +str lora_trigger
        +list output_paths
        +list prompts
        +__len__()
        +__getitem__(index)
        -_load_caption_data()
        -_embedding_output_path(media_path)
        -_clean_llm_prefixes()
    }
    
    class CSVLoader {
        -_load_caption_data_from_csv()
    }
    
    class JSONLoader {
        -_load_caption_data_from_json()
        -_load_caption_data_from_jsonl()
    }

    CaptionsDataset ..> CSVLoader : uses
    CaptionsDataset ..> JSONLoader : uses
```

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_file` | `str \| Path` | Required | Path to metadata file (CSV/JSON/JSONL) [packages/ltx-trainer/scripts/process_captions.py:118]() |
| `caption_column` | `str` | Required | Column/key name containing caption text [packages/ltx-trainer/scripts/process_captions.py:119]() |
| `media_column` | `str` | `"media_path"` | Column/key name containing media file paths [packages/ltx-trainer/scripts/process_captions.py:120]() |
| `lora_trigger` | `str \| None` | `None` | Trigger word to prepend to captions [packages/ltx-trainer/scripts/process_captions.py:121]() |
| `remove_llm_prefixes` | `bool` | `False` | Whether to strip LLM-generated prefixes [packages/ltx-trainer/scripts/process_captions.py:131]() |

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:89-133]()

## Text Preprocessing

### LLM Prefix Removal
When `remove_llm_prefixes=True`, the dataset strips common LLM-generated prefixes to focus the model on descriptive content [packages/ltx-trainer/scripts/process_captions.py:213-220]().

**Common Prefixes Removed:**
The script defines `COMMON_LLM_START_PHRASES` [packages/ltx-trainer/scripts/process_captions.py:69-80]() which includes phrases like "In the video,", "Caption:", and combinations of beginning phrases (e.g., "This video") and continuation words (e.g., "shows") [packages/ltx-trainer/scripts/process_captions.py:47-67]().

### LoRA Trigger Addition
If `lora_trigger` is provided, it is prepended to the prompt in `__getitem__` [packages/ltx-trainer/scripts/process_captions.py:139-144]():
```python
prompt = self.lora_trigger + self.prompts[index]
```

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:47-80,139-144,213-220]()

## Text Encoding Pipeline

### 8-bit Gemma Loading
To reduce GPU memory usage during preprocessing, the script supports loading the Gemma text encoder in 8-bit precision using `bitsandbytes`. This is orchestrated via `load_text_encoder` [packages/ltx-trainer/scripts/process_captions.py:39]().

The loading logic handles device placement based on the execution state to avoid collisions in multi-GPU environments. Memory management is further supported by utilities in `gpu_utils.py`, which provide functions like `free_gpu_memory()` to clear the CUDA cache during intensive processing [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27]().

### Embedding Generation
The script calls `text_encoder._preprocess_text()` to obtain raw embeddings before any connector application [packages/ltx-trainer/scripts/process_captions.py:308-316](). Note that the Gemma tokenizer does not support batched tokenization, so `batch_size` is forced to 1 [packages/ltx-trainer/scripts/process_captions.py:279-285]().

| Tensor | Description |
|--------|-------------|
| `prompt_embeds` | Raw features from Gemma hidden states [packages/ltx-trainer/scripts/process_captions.py:312]() |
| `prompt_attention_mask` | Mask for variable sequence lengths [packages/ltx-trainer/scripts/process_captions.py:312]() |

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:268-316](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:39-40]()

## Output Format

### Directory Structure
The script maintains the original relative folder structure of the media files inside the specified `output-dir` [packages/ltx-trainer/scripts/process_captions.py:317-321](). This ensures that the training data loader can easily find corresponding video and text latents.

### Saved Tensors
Embeddings are saved as a dictionary in a `.pt` file [packages/ltx-trainer/scripts/process_captions.py:323-329]():
```python
embedding_data = {
    "prompt_embeds": prompt_embeds[0].cpu().contiguous(),
    "prompt_attention_mask": prompt_attention_mask[0].cpu().contiguous(),
}
torch.save(embedding_data, output_file)
```

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:317-334]()

## Automated Captioning (Optional)

Before processing captions with `process_captions.py`, users may need to generate them. The `ltx_trainer.captioning` module provides automated captioning for audio-visual media [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-7]().

### MediaCaptioningModel Interface
```mermaid
classDiagram
    class MediaCaptioningModel {
        <<abstract>>
        +str instruction
        +caption(path, **kwargs)* str
        #_resolve_instruction(path) str
        #_is_image_file(path) bool
        #_is_video_file(path) bool
    }
    class QwenOmniCaptioner {
        +caption(path, **kwargs) str
    }
    class GeminiFlashCaptioner {
        +caption(path, **kwargs) str
    }
    MediaCaptioningModel <|-- QwenOmniCaptioner
    MediaCaptioningModel <|-- GeminiFlashCaptioner
```

The system supports two primary backends:
1. **Qwen-Omni**: Runs via a local vLLM server [packages/ltx-trainer/src/ltx_trainer/captioning.py:148-150]().
2. **Gemini Flash**: Uses the Google Cloud cloud API [packages/ltx-trainer/src/ltx_trainer/captioning.py:110]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/captioning.py:1-150]()

## Command-Line Interface

The script uses `typer` to expose a CLI [packages/ltx-trainer/scripts/process_captions.py:82-86]().

### Key Arguments
- `dataset_file`: Path to the metadata file (CSV, JSON, or JSONL) [packages/ltx-trainer/scripts/process_captions.py:338]().
- `--output-dir`: Where to save the generated `.pt` files [packages/ltx-trainer/scripts/process_captions.py:341]().
- `--model-path`: Path to the LTX-2 transformer checkpoint [packages/ltx-trainer/scripts/process_captions.py:345]().
- `--text-encoder-path`: Path to the Gemma model folder [packages/ltx-trainer/scripts/process_captions.py:349]().
- `--load-text-encoder-in-8bit`: Enable 8-bit quantization for the text encoder [packages/ltx-trainer/scripts/process_captions.py:380]().

**Sources:** [packages/ltx-trainer/scripts/process_captions.py:336-383]()

---

# Page: Processing Videos and Audio

# Processing Videos and Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_videos.py](packages/ltx-trainer/scripts/process_videos.py)

</details>



## Purpose and Scope

This page documents the video and audio preprocessing pipeline implemented in [packages/ltx-trainer/scripts/process_videos.py](), which transforms raw media files into latent representations for training. The script handles loading media from metadata files (CSV/JSON/JSONL), applies resolution bucketing to manage varying aspect ratios, and encodes videos using the Video VAE encoder with 32× spatial and 8× temporal compression. It also supports optional audio extraction and encoding using the Audio VAE encoder.

For text embedding generation, see [5.2.1 Processing Captions](). For orchestrating both video and caption processing together, see [5.2.3 Complete Dataset Processing]().

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:3-13]()

---

## Processing Pipeline Overview

The pipeline follows a multi-stage transformation from raw media files to training-ready latent tensors. It supports both videos and images, with optional audio extraction.

### Code-to-System Mapping: Data Flow

The following diagram maps the logical data flow to specific classes and functions within the `ltx-trainer` package.

```mermaid
graph TB
    subgraph Input["Input Files"]
        MetadataFile["Metadata File<br/>(CSV/JSON/JSONL)"]
        VideoFiles["Video/Image Files<br/>Various formats"]
    end
    
    subgraph MediaDataset["MediaDataset Class [process_videos.py]"]
        LoadPaths["_load_video_paths()<br/>Load file paths from metadata"]
        FilterValid["_filter_valid_videos()<br/>Check min frame requirements"]
        GetBucket["_get_resolution_bucket_for_item()<br/>Match to nearest bucket"]
        ResizeCrop["_resize_and_crop()<br/>Bicubic resize + crop"]
        ExtractAudio["_extract_audio()<br/>_load_audio_from_file()"]
    end
    
    subgraph Encoding["VAE Encoding Logic"]
        CheckTiling{"vae_tiling<br/>enabled?"}
        StandardEncode["encode_video()<br/>Direct VAE encoding"]
        TiledEncode["tiled_encode_video()<br/>512x512 tiles<br/>128px overlap"]
        AudioEncode["encode_audio()<br/>waveform->mel->latents"]
    end
    
    subgraph Output["Output Files"]
        VideoLatents["latents/<br/>video_latents.pt<br/>[C,F',H',W']"]
        AudioLatents["audio_latents/<br/>audio_latents.pt<br/>[C,T,F]"]
        Metadata["Saved metadata:<br/>num_frames, height,<br/>width, fps, duration"]
    end
    
    MetadataFile --> LoadPaths
    VideoFiles --> LoadPaths
    LoadPaths --> FilterValid
    FilterValid --> GetBucket
    GetBucket --> ResizeCrop
    ResizeCrop --> CheckTiling
    VideoFiles --> ExtractAudio
    
    CheckTiling -->|No| StandardEncode
    CheckTiling -->|Yes| TiledEncode
    
    StandardEncode --> VideoLatents
    TiledEncode --> VideoLatents
    ExtractAudio --> AudioEncode
    AudioEncode --> AudioLatents
    
    VideoLatents --> Metadata
    AudioLatents --> Metadata
```

**Pipeline Stages:**

| Stage | Component | Input | Output |
|-------|-----------|-------|--------|
| 1. Load Metadata | `MediaDataset._load_video_paths()` [packages/ltx-trainer/scripts/process_videos.py:125]() | CSV/JSON/JSONL file | List of video file paths |
| 2. Filter Videos | `MediaDataset._filter_valid_videos()` [packages/ltx-trainer/scripts/process_videos.py:131]() | Video paths | Paths with sufficient frames |
| 3. Bucket Matching | `MediaDataset._get_resolution_bucket_for_item()` [packages/ltx-trainer/scripts/process_videos.py:358-382]() | Video dimensions | Target (F, H, W) bucket |
| 4. Resize & Crop | `MediaDataset._resize_and_crop()` [packages/ltx-trainer/scripts/process_videos.py:384-432]() | Raw video tensor | Resized tensor [C, F, H, W] |
| 5. Video Encoding | `encode_video()` [packages/ltx-trainer/scripts/process_videos.py:609-666]() or `tiled_encode_video()` [packages/ltx-trainer/scripts/process_videos.py:669-821]() | Preprocessed video | Latents [B, C, F', H', W'] |
| 6. Audio Extraction | `MediaDataset._extract_audio()` [packages/ltx-trainer/scripts/process_videos.py:198-210]() | Video file | Waveform [channels, samples] |
| 7. Audio Encoding | `encode_audio()` [packages/ltx-trainer/scripts/process_videos.py:824-871]() | Waveform + sample rate | Latents [C, T, F] |
| 8. Save Latents | `compute_latents()` [packages/ltx-trainer/scripts/process_videos.py:435-607]() | Encoded tensors | .pt files with metadata |

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:83-871]()

---

## Resolution Bucketing

Resolution bucketing enables efficient training with videos of varying aspect ratios and durations by grouping similar videos together. Each bucket is specified as `(frames, height, width)` where height and width must be multiples of 32 (`VAE_SPATIAL_FACTOR` [packages/ltx-trainer/scripts/process_videos.py:62]()) and frames must follow the `8k + 1` pattern (`VAE_TEMPORAL_FACTOR` [packages/ltx-trainer/scripts/process_videos.py:63]()).

### Bucket Matching Logic

The `_get_resolution_bucket_for_item()` method [packages/ltx-trainer/scripts/process_videos.py:358-382]() uses a lexicographic distance function to assign a video to the optimal bucket.

```mermaid
graph TB
    subgraph Matching["Bucket Matching [MediaDataset._get_resolution_bucket_for_item]"]
        VideoInput["Input Video<br/>[C, F, H, W]"]
        FilterBuckets["Filter buckets where<br/>bucket_frames <= video_frames"]
        DistanceFunc["distance() lambda<br/>Lexicographic key:<br/>1. aspect ratio diff (log scale)<br/>2. -bucket_frames (prefer more)<br/>3. -(bucket_H * bucket_W) (prefer larger)"]
        NearestBucket["Nearest bucket<br/>(target_F, target_H, target_W)"]
    end
    
    subgraph Resizing["Resize & Crop [MediaDataset._resize_and_crop]"]
        CalcAspect["Calculate aspect ratios:<br/>current_AR = W/H<br/>target_AR = target_W/target_H"]
        ResizeDecision{"current_AR > target_AR?"}
        ScaleByHeight["Scale by height:<br/>new_W = W * target_H / H"]
        ScaleByWidth["Scale by width:<br/>new_H = H * target_W / W"]
        ApplyResize["resize() with<br/>InterpolationMode.BICUBIC"]
        CropMode{"reshape_mode?"}
        CenterCrop["Center crop:<br/>top = delta_h // 2<br/>left = delta_w // 2"]
        RandomCrop["Random crop:<br/>top = random(0, delta_h)<br/>left = random(0, delta_w)"]
        FinalCrop["crop() to exact<br/>(target_H, target_W)"]
    end

    VideoInput --> FilterBuckets
    FilterBuckets --> DistanceFunc
    DistanceFunc --> NearestBucket
    NearestBucket --> CalcAspect
    CalcAspect --> ResizeDecision
    ResizeDecision -->|Yes| ScaleByHeight
    ResizeDecision -->|No| ScaleByWidth
    ApplyResize --> CropMode
    CropMode -->|center| CenterCrop
    CropMode -->|random| RandomCrop
```

**Bucket Distance Criteria:**
1. **Primary:** Minimize aspect ratio difference in log scale: `abs(math.log(w / h) - math.log(bucket_w / bucket_h))` [packages/ltx-trainer/scripts/process_videos.py:368]().
2. **Secondary:** Prefer buckets with more frames: `-bucket_f` [packages/ltx-trainer/scripts/process_videos.py:369]().
3. **Tertiary:** Prefer buckets with larger spatial area: `-(bucket_h * bucket_w)` [packages/ltx-trainer/scripts/process_videos.py:370]().

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:358-382](), [packages/ltx-trainer/scripts/process_videos.py:384-432]()

---

## MediaDataset Class

The `MediaDataset` class [packages/ltx-trainer/scripts/process_videos.py:83-433]() implements the PyTorch `Dataset` interface for loading and preprocessing videos and images. It handles multiple input formats and performs on-the-fly resizing, cropping, and audio extraction.

### Key Implementation Details

- **Path Loading:** Supports CSV, JSON, and JSONL formats via `_load_video_paths()` [packages/ltx-trainer/scripts/process_videos.py:125]().
- **Filtering:** `_filter_valid_videos()` [packages/ltx-trainer/scripts/process_videos.py:131]() uses `get_video_frame_count()` [packages/ltx-trainer/src/ltx_trainer/video_utils.py:18-42]() to ensure videos meet the minimum frame requirement of at least one bucket.
- **Image Handling:** Images (detected by suffix [packages/ltx-trainer/scripts/process_videos.py:159]()) are processed via `_preprocess_image()` [packages/ltx-trainer/scripts/process_videos.py:278-313](), which adds a singleton frame dimension and sets `fps=1.0`.
- **Temporal Subsampling:** Supports `temporal_subsample_factor` [packages/ltx-trainer/scripts/process_videos.py:122](). When > 1, it keeps frame 0 and then takes every Nth frame to align with VAE temporal requirements.

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:83-313](), [packages/ltx-trainer/src/ltx_trainer/video_utils.py:18-42]()

---

## Video Encoding

Video encoding transforms preprocessed video tensors into latent representations using the Video VAE encoder.

### Tiled Encoding for Memory Efficiency

For high-resolution videos that exceed VRAM, `tiled_encode_video()` [packages/ltx-trainer/scripts/process_videos.py:669-821]() implements spatial tiling.

- **Tile Parameters:** `DEFAULT_TILE_SIZE = 512` [packages/ltx-trainer/scripts/process_videos.py:69]() and `DEFAULT_TILE_OVERLAP = 128` [packages/ltx-trainer/scripts/process_videos.py:70]().
- **Feathering:** Uses a linear feathering mask [packages/ltx-trainer/scripts/process_videos.py:757-780]() to blend overlapping regions.
- **Normalization:** The accumulated latents are divided by a `weight_mask` [packages/ltx-trainer/scripts/process_videos.py:812]() to ensure consistent brightness/values across tile boundaries.

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:669-821]()

---

## Audio Processing

When `with_audio=True` [packages/ltx-trainer/scripts/process_videos.py:101](), the pipeline extracts audio tracks and encodes them using the `AudioVAE`.

### Audio Extraction and Alignment

Audio is extracted using `_load_audio_from_file()` called within `_extract_audio()` [packages/ltx-trainer/scripts/process_videos.py:198-210]() and aligned with the video duration:
1. **Target Duration:** Calculated as `media_tensor.shape[1] / fps` [packages/ltx-trainer/scripts/process_videos.py:171]().
2. **Trimming/Padding:** The waveform is trimmed or zero-padded to match the `target_duration` [packages/ltx-trainer/scripts/process_videos.py:206-207]().

### Latent Encoding

Audio latents are produced via `encode_audio()` [packages/ltx-trainer/scripts/process_videos.py:824-871]():
1. **Mel Spectrogram:** The `AudioProcessor.waveform_to_mel()` [packages/ltx-trainer/scripts/process_videos.py:840]() method converts the waveform to a mel-scaled spectrogram.
2. **VAE Pass:** The `audio_vae_encoder` [packages/ltx-trainer/scripts/process_videos.py:846]() compresses the spectrogram into latents with `AUDIO_LATENT_CHANNELS = 8` [packages/ltx-trainer/scripts/process_videos.py:66]() and `AUDIO_FREQUENCY_BINS = 16` [packages/ltx-trainer/scripts/process_videos.py:67]().

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:198-210](), [packages/ltx-trainer/scripts/process_videos.py:824-871]()

---

## Scene Detection

The script `packages/ltx-trainer/src/ltx_trainer/utils/split_scenes.py` provides utility for scene detection using `PySceneDetect`.

- **`get_scene_list(video_path, threshold=27.0)`**: Uses `ContentDetector` to identify frame indices where hard cuts occur.
- **`split_video_into_scenes(video_path, threshold=27.0)`**: Returns a list of tuples `(start_frame, end_frame)` for each detected scene.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/video_utils.py:1-42]() (for video reading logic used in splitting).

---

## Output Format

The script saves encoded latents as `.pt` files containing a dictionary of tensors and metadata.

| Modality | File Path Pattern | Key Contents |
| :--- | :--- | :--- |
| **Video** | `latents/{rel_path}.pt` | `latents` [C, F, H, W], `num_frames`, `height`, `width`, `fps` |
| **Audio** | `audio_latents/{rel_path}.pt` | `latents` [C, T, F], `num_time_steps`, `frequency_bins`, `duration` |

**Sources:** [packages/ltx-trainer/scripts/process_videos.py:548-606]()

---

# Page: Complete Dataset Processing

# Complete Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/process_dataset.py](packages/ltx-trainer/scripts/process_dataset.py)

</details>



This page documents the end-to-end dataset preprocessing orchestrator implemented in [packages/ltx-trainer/scripts/process_dataset.py](). This script combines caption processing ([5.2.1]()) and video processing ([5.2.2]()) into a single command for complete dataset preparation, including resolution bucketing, audio extraction, and reference video processing for IC-LoRA training.

The `process_dataset.py` script coordinates the full preprocessing pipeline, manages GPU memory between stages, and provides a unified CLI interface for all preprocessing operations.

---

## Overview and Purpose

The `process_dataset.py` script serves as the primary entry point for dataset preprocessing. It orchestrates multiple preprocessing stages in sequence:

1.  **Caption processing**: Generates text embeddings from captions using the Gemma text encoder.
2.  **Video latent encoding**: Encodes videos to latent representations using the Video VAE.
3.  **Audio extraction and encoding**: Automatically extracts audio from video files or processes dedicated audio columns.
4.  **Reference processing**: Encodes reference videos (e.g., Canny edges) for IC-LoRA training.
5.  **Mask processing**: Downsamples spatial/temporal masks for inpainting or masking tasks.
6.  **Verification decoding**: Reconsturcts media from latents for quality checking.

The script automatically manages GPU memory between stages using the `free_gpu_memory_context()` utility [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:10-23]() to prevent OOM (Out of Memory) errors when loading different models (Text Encoder vs. VAE) sequentially [packages/ltx-trainer/scripts/process_dataset.py:122-122](), [packages/ltx-trainer/scripts/process_dataset.py:147-147](), [packages/ltx-trainer/scripts/process_dataset.py:186-186]().

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:3-49](), [packages/ltx-trainer/scripts/process_dataset.py:55-77](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:10-23]()

---

## Convention-Based Column Detection

The script uses a "convention-over-configuration" approach to detect what to process. It calls `detect_dataset_columns()` [packages/ltx-trainer/scripts/process_videos.py:270-281]() and maps found columns to internal roles based on a convention table [packages/ltx-trainer/scripts/process_dataset.py:7-15]():

| Column Name | Internal Role | Output Directory | Encoder |
| :--- | :--- | :--- | :--- |
| `video` / `media_path` | `video` | `latents/` | Video VAE |
| `audio` | `audio` | `audio_latents/` | Audio VAE |
| `reference_video` / `ref_media_path` | `reference_video` | `reference_latents/` | Video VAE |
| `reference_audio` | `reference_audio` | `reference_audio_latents/` | Audio VAE |
| `video_mask` | `video_mask` | `video_masks/` | Downsampling |
| `audio_mask` | `audio_mask` | `audio_masks/` | Downsampling |
| `caption` | `caption` | `conditions/` | Text Encoder |

The script also handles legacy aliases, mapping `media_path` to `video` and `ref_media_path` to `reference_video` [packages/ltx-trainer/scripts/process_dataset.py:52-52]().

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:7-15](), [packages/ltx-trainer/scripts/process_dataset.py:51-52](), [packages/ltx-trainer/scripts/process_dataset.py:88-89]()

---

## Orchestration Workflow

The pipeline is structured into distinct phases to ensure clean transitions between different model types and memory states.

```mermaid
graph TB
    Start["process_dataset.py:preprocess_dataset()"]
    Detect["process_videos.py:detect_dataset_columns()"]
    Resolve["process_dataset.py:_resolve_columns()"]
    
    subgraph "Stage1[Stage 1: Text Encoder]"
        FreeMem1["gpu_utils.py:free_gpu_memory_context()"]
        S1Func["process_captions.py:compute_captions_embeddings()"]
        SaveEmbed["Save to conditions/"]
    end
    
    subgraph "Stage2[Stage 2: Video/Audio VAE]"
        FreeMem2["gpu_utils.py:free_gpu_memory_context()"]
        S2Func["process_videos.py:compute_latents(video)"]
        AudioCheck{"auto_audio?"}
        S2Audio["process_videos.py:compute_audio_latents()"]
        SaveLatents["Save to latents/"]
        SaveAudioLat["Save to audio_latents/"]
    end
    
    subgraph "Stage3[Stage 3: IC-LoRA Reference]"
        RefCheck{"reference_video?"}
        RefBuckets["process_videos.py:compute_scaled_resolution_buckets()"]
        S3Func["process_videos.py:compute_latents(reference_video)"]
        SaveRef["Save to reference_latents/"]
    end
    
    subgraph "Stage4[Stage 4: Verification]"
        DecodeCheck{"decode flag?"}
        Decoder["decode_latents.py:LatentsDecoder()"]
        DecodeVid["decoder.decode()"]
    end
    
    Start --> Detect
    Detect --> Resolve
    Resolve --> FreeMem1
    FreeMem1 --> S1Func
    S1Func --> SaveEmbed
    SaveEmbed --> FreeMem2
    FreeMem2 --> S2Func
    S2Func --> AudioCheck
    AudioCheck -->|Yes| S2Audio
    AudioCheck -->|No| RefCheck
    S2Audio --> RefCheck
    RefCheck -->|Yes| RefBuckets
    RefBuckets --> S3Func
    S3Func --> SaveRef
    SaveRef --> DecodeCheck
    RefCheck -->|No| DecodeCheck
    DecodeCheck -->|Yes| Decoder
    Decoder --> DecodeVid
    DecodeVid --> End["Complete"]
    DecodeCheck -->|No| End
```

**Diagram: End-to-End Processing Pipeline with Code Entity Names**

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:55-260](), [packages/ltx-trainer/scripts/process_dataset.py:122-122](), [packages/ltx-trainer/scripts/process_dataset.py:147-147](), [packages/ltx-trainer/scripts/process_dataset.py:186-186]()

---

## IC-LoRA Dataset Preparation

For IC-LoRA training, the dataset requires a `reference_video` column. This can be generated using `compute_reference.py` [packages/ltx-trainer/scripts/compute_reference.py:1-9]().

### `compute_reference.py`
This script reads a dataset JSON and computes conditioning signals (like Canny edges) for each video.
*   **Edge Detection**: Uses `cv2.Canny` via `compute_reference()` [packages/ltx-trainer/scripts/compute_reference.py:45-81](). It converts images to grayscale and scales them to `[0, 1]` before processing [packages/ltx-trainer/scripts/compute_reference.py:55-61]().
*   **Metadata Update**: It appends the `reference_video` field to the existing JSON metadata [packages/ltx-trainer/scripts/compute_reference.py:115-139](). It preserves the original file by reading it, modifying the data in memory, and writing it back [packages/ltx-trainer/scripts/compute_reference.py:126-135]().

### Resolution Bucketing for References
In `process_dataset.py`, if a reference video is detected, the script ensures the reference latents match the resolution requirements of the main latents. If `reference_downscale_factor` or `reference_temporal_scale_factor` are used, it applies `compute_scaled_resolution_buckets()` to align the VAE-encoded reference dimensions with the main latent stream [packages/ltx-trainer/scripts/process_dataset.py:176-184]().

**Sources**: [packages/ltx-trainer/scripts/compute_reference.py:45-81](), [packages/ltx-trainer/scripts/compute_reference.py:115-139](), [packages/ltx-trainer/scripts/process_dataset.py:165-184]()

---

## Output Directory Structure and Loading

The script creates a `.precomputed/` directory [packages/ltx-trainer/scripts/process_dataset.py:116-116]() that serves as the root for the `PrecomputedDataset` class.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CSV["Dataset File (JSON/CSV)"]
        VidFiles["Video Files (.mp4)"]
        CapText["Caption Text"]
    end

    subgraph "Code Entity Space"
        Proc["process_dataset.py"]
        LatProc["process_videos.py:compute_latents()"]
        CapProc["process_captions.py:compute_captions_embeddings()"]
        PDataset["datasets.py:PrecomputedDataset"]
        RefProc["compute_reference.py:process_media()"]
    end

    subgraph "Storage (.precomputed/)"
        CondDir["conditions/"]
        LatDir["latents/"]
        RefDir["reference_latents/"]
    end

    CSV --> Proc
    Proc --> LatProc
    Proc --> CapProc
    Proc --> RefProc
    LatProc --> LatDir
    RefProc --> RefDir
    CapProc --> CondDir
    
    CondDir --> PDataset
    LatDir --> PDataset
    RefDir --> PDataset
```

**Diagram: Natural Language to Code Entity Space Mapping**

### `PrecomputedDataset` Class
The `PrecomputedDataset` class [packages/ltx-trainer/src/ltx_trainer/datasets.py:87-107]() is the primary loader for training. It:
1.  **Normalizes Sources**: Maps directory names like `latents` to internal keys like `latent_conditions` and `conditions` to `text_conditions` by default [packages/ltx-trainer/src/ltx_trainer/datasets.py:131-143]().
2.  **Discovers Samples**: Uses a parallel globbing approach in `_discover_samples()` to find `.pt` files across all precomputed directories [packages/ltx-trainer/src/ltx_trainer/datasets.py:158-175]().
3.  **Validation**: Ensures that every sample has a corresponding file in every requested source directory [packages/ltx-trainer/src/ltx_trainer/datasets.py:176-188]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/datasets.py:87-188](), [packages/ltx-trainer/scripts/process_dataset.py:116-116]()

---

## Verification Decoding

To ensure preprocessing was successful, the `decode` flag in `process_dataset.py` triggers the `LatentsDecoder` [packages/ltx-trainer/scripts/process_dataset.py:24-24](), [packages/ltx-trainer/scripts/process_dataset.py:238-240](). It performs the inverse operation to verify data integrity:
*   **Video**: Decodes `latents/` to `decoded_videos/` [packages/ltx-trainer/scripts/process_dataset.py:243-243]().
*   **Reference**: Decodes `reference_latents/` to `decoded_reference_videos/` [packages/ltx-trainer/scripts/process_dataset.py:248-248]().
*   **Audio**: Decodes `audio_latents/` to `decoded_audio/` [packages/ltx-trainer/scripts/process_dataset.py:253-253]().

**Sources**: [packages/ltx-trainer/scripts/process_dataset.py:238-260](), [packages/ltx-trainer/scripts/process_dataset.py:24-24]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This document describes the configuration system used by the LTX-2 trainer. The configuration system uses structured YAML files and Pydantic models to provide type-safe, validated configuration of all training parameters. This page covers the overall architecture, loading workflow, and organization of configuration components.

For detailed documentation of specific configuration sections and their parameters, see:

- [Model Configuration](#5.3.1) — Document model paths, training modes, and checkpoint loading. Explain how to specify the transformer checkpoint, Gemma root, VAE path, and upsampler path.
- [LoRA Configuration](#5.3.2) — Document LoRA rank, target modules, alpha, and dropout settings. Explain how to target video, audio, and cross-modal attention modules.
- [Training Strategy Configuration](#5.3.3) — Document the flexible training strategy and its modality configuration. Explain is_generated flags, condition types (first_frame, prefix, suffix, spatial_crop, mask, reference), and how they map to training modes.
- [Optimization Configuration](#5.3.4) — Document learning rate, batch size, gradient accumulation, and optimizer settings. Cover AdamW, 8-bit optimizer, and flow matching timestep sampling configuration.
- [Acceleration Configuration](#5.3.5) — Document quantization, mixed precision, and 8-bit text encoder settings. Explain the AccelerationConfig options and how they interact with training.
- [Validation Configuration](#5.3.6) — Document validation prompts, inference parameters, and quality monitoring. Explain ValidationConfig, video_dims constraints, STG modes, and generate_audio flag.

For information about actually running training with these configurations, see [Training Implementation](#5.4).

## Configuration Architecture

The trainer uses a hierarchical configuration system built on Pydantic models, which provide automatic validation, type checking, and clear documentation of all parameters [packages/ltx-trainer/docs/configuration-reference.md:3-4](). The main configuration class `LtxTrainerConfig` aggregates multiple sub-configuration models, each responsible for a specific aspect of training [packages/ltx-trainer/src/ltx_trainer/config.py:228-245]().

The system is designed to support multiple model versions (LTX-2, 2.3, and 2.5) using the same schema, detecting architecture from checkpoint metadata [packages/ltx-trainer/docs/configuration-reference.md:52-53]().

### Configuration Structure Diagram

```mermaid
graph TB
    subgraph "Configuration Entry Points"
        ["YAML Configuration File<br/>(configs/*.yaml)"] -- "Parsed by yaml.safe_load" --> Entry
        ["CLI Overrides"] -- "Overwrites dict keys" --> Entry
    end
    
    subgraph "Pydantic Configuration Models"
        ["LtxTrainerConfig"] -- "Instantiates" --> SubConfigs
        
        subgraph "Sub-Configuration Models"
            ["ModelConfig"]
            ["LoraConfig"]
            ["FlexibleStrategyConfig"]
            ["OptimizationConfig"]
            ["AccelerationConfig"]
            ["DataConfig"]
            ["ValidationConfig"]
            ["CheckpointsConfig"]
            ["HubConfig"]
            ["WandbConfig"]
            ["FlowMatchingConfig"]
        end
    end
    
    Entry --> ["LtxTrainerConfig"]
    
    subgraph "Runtime Logic"
        ["LtxvTrainer"] -- "Reads config to load" --> ["Model Components"]
        ["LtxvTrainer"] -- "Uses acceleration config" --> ["Accelerator Setup"]
    end
    
    SubConfigs --> ["LtxvTrainer"]
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:1-22](), [packages/ltx-trainer/src/ltx_trainer/config.py:228-245]()

### Configuration Loading Workflow

The configuration system follows a multi-stage loading and validation process. Pydantic ensures that types are correct and paths exist before training starts [packages/ltx-trainer/src/ltx_trainer/config.py:4-14]().

```mermaid
graph TB
    subgraph "Stage 1: Input Processing"
        ["Load YAML"] --> ["Merge CLI Overrides"]
    end
    
    subgraph "Stage 2: Validation Space"
        ["LtxTrainerConfig instantiation"] -- "Triggers" --> ["Pydantic Validation"]
        ["Pydantic Validation"] -- "Checks types" --> ["Field Validators"]
        ["Field Validators"] -- "Checks cross-field logic" --> ["Model Validators"]
    end
    
    subgraph "Stage 3: Trainer Initialization"
        ["LtxvTrainer.__init__"] -- "Initializes Strategy" --> ["get_training_strategy"]
        ["LtxvTrainer.__init__"] -- "Loads Components" --> ["load_transformer"]
    end
    
    ["Merge CLI Overrides"] --> ["LtxTrainerConfig instantiation"]
    ["Model Validators"] --> ["LtxvTrainer.__init__"]
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:3-4](), [packages/ltx-trainer/src/ltx_trainer/config.py:4-14](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-100]()

## Pydantic-Based Type Safety

The configuration system uses Pydantic `BaseModel` classes to provide automatic validation and type coercion. Each configuration section is defined as a separate Pydantic model with typed fields, default values, and validation constraints [packages/ltx-trainer/src/ltx_trainer/config.py:27-245]().

### Key Benefits

| Feature | Description | Example |
|---------|-------------|---------|
| **Type Validation** | Automatic type checking and coercion | `rank: int = 32` ensures rank is an integer [packages/ltx-trainer/docs/configuration-reference.md:133]() |
| **Required Fields** | Explicit marking of mandatory parameters | `model_path` is required [packages/ltx-trainer/docs/configuration-reference.md:109]() |
| **Default Values** | Sensible defaults reduce configuration verbosity | `dropout: float = 0.0` [packages/ltx-trainer/docs/configuration-reference.md:135]() |
| **Nested Models** | Hierarchical configuration structure | `lora: LoraConfig` [packages/ltx-trainer/src/ltx_trainer/config.py:231]() |
| **Validation Rules** | Custom validators for complex constraints | `validate_exactly_one_modality` for prefix conditions [packages/ltx-trainer/src/ltx_trainer/config.py:59-63]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:13-245](), [packages/ltx-trainer/docs/configuration-reference.md:8-21]()

## Unified vs. Split Layouts

A critical part of the `ModelConfig` is handling the different ways LTX models are stored on disk. The configuration system supports both unified layouts (all components in one `.safetensors` file) and split layouts (individual files for transformer, VAEs, and text encoders) [packages/ltx-trainer/docs/configuration-reference.md:63-102]().

| Parameter | Unified layout | Split layout |
|---|---|---|
| `model_path` | **Required.** Single checkpoint file. | **Required.** Transformer file only. |
| `video_vae_path` | Unset (read from `model_path`). | **Required.** Standalone video VAE file. |
| `audio_vae_path` | Unset (read from `model_path`). | **Required for audio runs.** Standalone audio VAE. |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:107-113]()

## Configuration File Organization

The trainer package provides extensive example configuration files in the `configs/` directory that demonstrate different training scenarios.

### Available Configuration Files

| Configuration File | Purpose | Key Features |
|-------------------|---------|--------------|
| `t2v_lora.yaml` | Text-to-Video LoRA | Standard video generation training [packages/ltx-trainer/docs/configuration-reference.md:27]() |
| `v2v_ic_lora.yaml` | IC-LoRA Video-to-Video | Uses `reference` condition type [packages/ltx-trainer/docs/configuration-reference.md:29]() |
| `t2v_lora_low_vram.yaml` | Memory-optimized training | Pre-configured for 32GB GPUs [packages/ltx-trainer/docs/configuration-reference.md:42]() |
| `a2v_lora.yaml` | Audio-to-Video LoRA | Joint audio-video modality training [packages/ltx-trainer/docs/configuration-reference.md:30]() |
| `video_inpainting_lora.yaml` | Video Inpainting | Uses `mask` condition type [packages/ltx-trainer/docs/configuration-reference.md:34]() |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:23-42]()

## Configuration Usage in Training

The validated configuration object is passed to the `LtxvTrainer` and used throughout the training lifecycle to initialize models, optimizers, and data loaders [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-120]().

### Configuration Flow Through Training Components

```mermaid
graph TB
    subgraph "LtxvTrainer Initialization"
        ["LtxTrainerConfig"] -- "Strategy Selection" --> ["get_training_strategy"]
        ["LtxTrainerConfig"] -- "Model Loading" --> ["load_transformer"]
        ["LtxTrainerConfig"] -- "Quantization" --> ["quantize_model"]
        ["LtxTrainerConfig"] -- "Validation Setup" --> ["ValidationRunner"]
    end
    
    subgraph "Training Loop Execution"
        ["OptimizationConfig"] -- "Controls" --> ["AdamW / LRScheduler"]
        ["FlowMatchingConfig"] -- "Configures" --> ["SAMPLERS"]
        ["DataConfig"] -- "Initializes" --> ["PrecomputedDataset"]
    end
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-172](), [packages/ltx-trainer/src/ltx_trainer/config.py:228-245]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/model_loader.py](packages/ltx-trainer/src/ltx_trainer/model_loader.py)

</details>



This document describes the `ModelConfig` component of the LTX-2 trainer configuration system, which controls base model paths, training mode selection, and checkpoint loading. It explains how the trainer resolves components from both monolithic and split checkpoint packs, including the transformer, VAEs, and text encoders.

## Purpose and Scope

The `ModelConfig` class defines the foundational model settings required to initialize a training session. It specifies:

1.  **Model checkpoint path**: Location of the LTX-2 transformer weights (monolith or split).
2.  **Text encoder path**: Location of the Gemma text encoder model (directory or packed safetensors).
3.  **VAE and Upsampler paths**: Optional paths to override components in split-pack scenarios.
4.  **Training mode**: Whether to use LoRA adapters or full fine-tuning.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:50-73](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:4-14]()

## Configuration Architecture

```mermaid
graph TB
    subgraph "LtxTrainerConfig Root"
        Root["LtxTrainerConfig"]
    end
    
    subgraph "ModelConfig Section"
        MC["ModelConfig"]
        MP["model_path: str"]
        TEP["text_encoder_path: str"]
        VVP["video_vae_path: Optional[str]"]
        AVP["audio_vae_path: Optional[str]"]
        USP["upsampler_path: Optional[str]"]
        TM["training_mode: Literal['lora', 'full']"]
    end
    
    subgraph "Code Entity Space: Model Loading"
        ML["ltx_trainer.model_loader.load_model"]
        SGMB["ltx_core.loader.SingleGPUModelBuilder"]
        SSMDL["ltx_core.loader.SafetensorsModelStateDictLoader"]
    end
    
    Root --> MC
    MC --> MP
    MC --> TEP
    MC --> VVP
    MC --> AVP
    MC --> USP
    
    MC -- "configures" --> ML
    ML -- "uses" --> SGMB
    ML -- "queries metadata via" --> SSMDL
```

**Diagram: ModelConfig position within LtxTrainerConfig and its association with loading classes.**

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:8-21](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:57-61]()

## Configuration Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `model_path` | `str` | Yes | Path to the LTX-2 transformer checkpoint. |
| `text_encoder_path` | `str` | Yes | Path to Gemma directory or packed `.safetensors` file. |
| `video_vae_path` | `Optional[str]` | No | Path to standalone video VAE (required if using split transformer). |
| `audio_vae_path` | `Optional[str]` | No | Path to standalone audio VAE/Vocoder. |
| `upsampler_path` | `Optional[str]` | No | Path to standalone spatial upsampler. |
| `training_mode` | `Literal["lora", "full"]` | Yes | `"lora"` for adapters, `"full"` for full-rank fine-tuning. |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:54-69](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-115]()

## Component Resolution Logic

LTX-2 supports two checkpoint layouts: **Monoliths** (all components in one file) and **Split Packs** (individual files for transformer, VAE, etc.). The `model_loader` identifies the layout by inspecting SafeTensors metadata.

### Split vs. Monolith Detection
The function `is_split_transformer` checks if the `model_path` metadata contains a `transformer` section but lacks `vae`, `audio_vae`, or `vocoder` sections. If a split pack is detected, the trainer requires explicit paths for the other components.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:64-83]()

### Text Encoder and Projections
LTX-2.5 split packs move text projection weights (connectors) into the packed text-encoder safetensors. The `embedding_weight_paths` function handles this by returning a tuple of paths (transformer and text encoder) if the text encoder is a safetensors file.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-115]()

### Video Scale Factors
During training, video latents are often precomputed. However, the transformer needs to know the compression factors (e.g., 32x32x8) to correctly calculate RoPE positions. The `read_video_scale_factors` function extracts this from the `model_path` metadata using `SpatioTemporalScaleFactors.from_model_config`.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:46-61]()

## Model Loading Implementation

The trainer uses `SingleGPUModelBuilder` from `ltx-core` to instantiate components.

```mermaid
graph LR
    subgraph "ltx_trainer.model_loader"
        LM["load_model()"]
        RVVP["resolve_video_vae_path()"]
        RAVP["resolve_audio_vae_path()"]
    end

    subgraph "ltx_core.loader.SingleGPUModelBuilder"
        SGMB["SingleGPUModelBuilder.build()"]
        TC["LTXModelConfigurator"]
        VC["VideoEncoderConfigurator"]
        AC["AudioEncoderConfigurator"]
    end

    subgraph "Model Instances"
        LTXM["LTXModel"]
        VE["VideoEncoder/Decoder"]
        AE["AudioEncoder/Decoder"]
    end

    LM -- "resolves paths" --> RVVP
    LM -- "resolves paths" --> RAVP
    LM -- "calls build()" --> SGMB
    SGMB -- "configures" --> TC
    SGMB -- "configures" --> VC
    SGMB -- "configures" --> AC
    TC --> LTXM
    VC --> VE
    AC --> AE
```

**Diagram: Path resolution and component building flow.**

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-138](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-158]()

### Key Functions
*   **`load_transformer`**: Instantiates the `LTXModel` using `SingleGPUModelBuilder`. [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-158]()
*   **`load_text_encoder`**: Loads the `LTXGemmaTextEncoder`. Supports `load_in_8bit` for VRAM efficiency. [packages/ltx-trainer/src/ltx_trainer/model_loader.py:190-213]()
*   **`load_video_vae_encoder` / `decoder`**: Loads VAE components for latent processing or validation. [packages/ltx-trainer/src/ltx_trainer/model_loader.py:75-119]()

## Memory Optimization: Blockwise Quantization

For low-VRAM training (e.g., 24GB-32GB GPUs), the trainer applies blockwise quantization to the transformer.

```mermaid
graph TD
    subgraph "ltx_trainer.quantization.quantize_model"
        QM["quantize_model()"]
        BQ["_quantize_blockwise()"]
    end

    subgraph "Quantization Loop"
        Move["block.to(device)"]
        Quant["optimum.quanto.quantize()"]
        Freeze["optimum.quanto.freeze()"]
        Return["block.to('cpu')"]
    end

    QM --> BQ
    BQ -- "for each transformer block" --> Move
    Move --> Quant --> Freeze --> Return
```

**Diagram: Memory-efficient block-by-block quantization process.**

The `_quantize_blockwise` function minimizes peak VRAM by moving only one transformer block to the GPU at a time during the quantization process. Specific sensitive layers like `adaln` and `patchify_proj` are excluded to preserve quality.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]()

## YAML Configuration Examples

### Standard Monolith LoRA
```yaml
model:
  model_path: "checkpoints/ltx-video-2b-v0.9.safetensors"
  text_encoder_path: "models/gemma-2-2b-it"
  training_mode: "lora"
```

### Split Pack Configuration
When using a split pack where the transformer is separate from the VAE:
```yaml
model:
  model_path: "checkpoints/split/transformer.safetensors"
  video_vae_path: "checkpoints/split/vae.safetensors"
  text_encoder_path: "checkpoints/split/gemma_packed.safetensors"
  training_mode: "lora"
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/model_loader.py:106-115](), [packages/ltx-trainer/docs/configuration-reference.md:54-69]()

---

# Page: LoRA Configuration

# LoRA Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document describes the LoRA (Low-Rank Adaptation) configuration system in the LTX-2 trainer, focusing on the `LoraConfig` class and target module selection strategies. LoRA configuration controls parameter-efficient fine-tuning by specifying which transformer modules receive adapter layers and with what capacity.

For general configuration system architecture, see [Configuration System](#5.3). For LoRA training implementation details, see [Video Generation Modes](#5.5.1). For memory optimization strategies that complement LoRA, see [Memory Optimization](#5.6).

---

## LoraConfig Class Structure

The `LoraConfig` class is a Pydantic model that defines all LoRA-specific parameters. It is embedded within the main `LtxTrainerConfig` and is only active when `training_mode: "lora"` is set in the model configuration [packages/ltx-trainer/src/ltx_trainer/config.py:32-34]().

**Configuration File Location:**

```mermaid
graph LR
    YAMLFile["YAML Config File<br/>(e.g., t2v_lora.yaml)"]
    LtxTrainerConfig["LtxTrainerConfig<br/>(packages/ltx-trainer/src/ltx_trainer/config.py)"]
    LoraConfig["LoraConfig<br/>(packages/ltx-trainer/src/ltx_trainer/config.py)"]
    
    YAMLFile -->|"parsed into"| LtxTrainerConfig
    LtxTrainerConfig -->|"contains"| LoraConfig
    
    LoraConfig -->|"rank: int"| Rank["Adapter Rank"]
    LoraConfig -->|"alpha: int"| Alpha["Scaling Factor"]
    LoraConfig -->|"dropout: float"| Dropout["Regularization"]
    LoraConfig -->|"target_modules: list[str]"| TargetModules["Module Patterns"]
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:8-12](), [packages/ltx-trainer/src/ltx_trainer/config.py:55-81]()

---

## Core LoRA Parameters

The LoRA configuration consists of four primary parameters that control adapter capacity and behavior:

| Parameter | Type | Typical Range | Description |
|-----------|------|---------------|-------------|
| `rank` | int | 8-128 | Number of low-rank dimensions in adapter matrices (A and B). Default: 64 [packages/ltx-trainer/src/ltx_trainer/config.py:58-62](). |
| `alpha` | int | Usually = rank | Alpha scaling factor for LoRA updates. Default: 64 [packages/ltx-trainer/src/ltx_trainer/config.py:64-68](). |
| `dropout` | float | 0.0-0.2 | Dropout probability for regularization during training. Default: 0.0 [packages/ltx-trainer/src/ltx_trainer/config.py:70-75](). |
| `target_modules` | list[str] | Module patterns | List of transformer module name patterns to apply LoRA adapters to [packages/ltx-trainer/src/ltx_trainer/config.py:77-80](). |

**Parameter Interactions:**

```mermaid
graph TB
    Rank["rank<br/>(Low-rank dimension)"]
    Alpha["alpha<br/>(Scaling factor)"]
    Dropout["dropout<br/>(Regularization)"]
    
    Rank -->|"Controls"| ParamCount["Trainable Parameter Count"]
    Rank -->|"Affects"| Capacity["Model Adaptation Capacity"]
    
    Alpha -->|"Scales"| Update["LoRA Update Magnitude"]
    Alpha -->|"Typical: alpha = rank"| Scaling["Standard Scaling: α/r = 1.0"]
    
    Dropout -->|"Prevents"| Overfit["Overfitting"]
    Dropout -->|"Typical: 0.0"| NoDropout["No Dropout (Common)"]
    
    ParamCount -->|"rank ↑"| MoreParams["More Parameters"]
    ParamCount -->|"rank ↓"| FewerParams["Fewer Parameters"]
    
    Capacity -->|"rank ↑"| HigherCap["Higher Capacity"]
    MemoryUse["GPU Memory Usage"]
    
    MoreParams --> MemoryUse
    HigherCap --> BetterAdapt["Better Adaptation<br/>(but slower, more memory)"]
```

**Memory vs. Capacity Tradeoff:**

- **Low Rank (16-32):** Minimal memory overhead, suitable for 32GB GPUs with aggressive optimizations [packages/ltx-trainer/docs/configuration-reference.md:42-43]().
- **Medium Rank (64):** Balanced capacity and memory, recommended for most use cases [packages/ltx-trainer/src/ltx_trainer/config.py:59]().
- **High Rank (128):** Maximum adaptation capacity, requires high VRAM for full-rank updates.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:92-97](), [packages/ltx-trainer/src/ltx_trainer/config.py:55-81]()

---

## Transformer Module Architecture

The LTX-2 transformer implements an asymmetric dual-stream architecture with separate processing paths for video and audio modalities, plus cross-modal attention modules for bidirectional information exchange.

### Module Hierarchy Diagram

```mermaid
graph TB
    subgraph TransformerBlock["BasicAVTransformerBlock<br/>(Repeated Blocks)"]
        subgraph VideoPath["Video Stream"]
            VidSelfAttn["attn1<br/>(Video Self-Attention)"]
            VidCrossAttn["attn2<br/>(Video-to-Text Cross-Attention)"]
            VidFFN["ff<br/>(Video Feed-Forward)"]
        end
        
        subgraph AudioPath["Audio Stream"]
            AudSelfAttn["audio_attn1<br/>(Audio Self-Attention)"]
            AudCrossAttn["audio_attn2<br/>(Audio-to-Text Cross-Attention)"]
            AudFFN["audio_ff<br/>(Audio Feed-Forward)"]
        end
        
        subgraph CrossModal["Bidirectional Cross-Modal Attention"]
            A2V["audio_to_video_attn<br/>(Audio → Video)"]
            V2A["video_to_audio_attn<br/>(Video → Audio)"]
        end
    end
    
    subgraph AttentionModule["Attention Module Structure<br/>(e.g., attn1, audio_attn1, etc.)"]
        ToQ["to_q<br/>(Query projection)"]
        ToK["to_k<br/>(Key projection)"]
        ToV["to_v<br/>(Value projection)"]
        ToOut["to_out.0<br/>(Output projection)"]
    end
    
    subgraph FFNModule["Feed-Forward Module Structure<br/>(ff, audio_ff)"]
        FFProj1["net.0.proj<br/>(First projection)"]
        FFProj2["net.2<br/>(Second projection)"]
    end
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]()

---

## Target Module Selection

The `target_modules` parameter accepts a list of string patterns. The trainer applies LoRA adapters to all modules whose names match any of the specified patterns [packages/ltx-trainer/docs/configuration-reference.md:97]().

### Module Pattern Reference

**Video-Only Modules:**

| Pattern | Description |
|---------|-------------|
| `attn1.to_k`, `attn1.to_q`, `attn1.to_v`, `attn1.to_out.0` | Video self-attention [packages/ltx-trainer/docs/configuration-reference.md:109](). |
| `attn2.to_k`, `attn2.to_q`, `attn2.to_v`, `attn2.to_out.0` | Video cross-attention (to text) [packages/ltx-trainer/docs/configuration-reference.md:110](). |
| `ff.net.0.proj`, `ff.net.2` | Video feed-forward network [packages/ltx-trainer/docs/configuration-reference.md:111](). |

**Audio-Only Modules:**

| Pattern | Description |
|---------|-------------|
| `audio_attn1.to_k`, `audio_attn1.to_q`, `audio_attn1.to_v`, `audio_attn1.to_out.0` | Audio self-attention [packages/ltx-trainer/docs/configuration-reference.md:117](). |
| `audio_attn2.to_k`, `audio_attn2.to_q`, `audio_attn2.to_v`, `audio_attn2.to_out.0` | Audio cross-attention (to text) [packages/ltx-trainer/docs/configuration-reference.md:118](). |
| `audio_ff.net.0.proj`, `audio_ff.net.2` | Audio feed-forward network [packages/ltx-trainer/docs/configuration-reference.md:119](). |

**Cross-Modal Attention Modules:**

| Pattern | Description |
|---------|-------------|
| `audio_to_video_attn.to_k`, `audio_to_video_attn.to_q`, `audio_to_video_attn.to_v`, `audio_to_video_attn.to_out.0` | Video attends to audio [packages/ltx-trainer/docs/configuration-reference.md:125](). |
| `video_to_audio_attn.to_k`, `video_to_audio_attn.to_q`, `video_to_audio_attn.to_v`, `video_to_audio_attn.to_out.0` | Audio attends to video [packages/ltx-trainer/docs/configuration-reference.md:126](). |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]()

---

## Pattern Matching Behavior

The trainer uses substring matching. Shorter patterns match all variants across video, audio, and cross-modal branches.

### Pattern Matching Examples

```mermaid
graph TB
    Pattern1["Pattern: 'to_k'"]
    Pattern2["Pattern: 'attn1.to_k'"]
    Pattern3["Pattern: 'audio_attn1.to_k'"]
    
    Pattern1 -->|"Matches ALL"| All["• attn1.to_k<br/>• attn2.to_k<br/>• audio_attn1.to_k<br/>• audio_attn2.to_k<br/>• audio_to_video_attn.to_k<br/>• video_to_audio_attn.to_k"]
    
    Pattern2 -->|"Matches ONLY"| Video["• attn1.to_k<br/>(Video self-attention)"]
    
    Pattern3 -->|"Matches ONLY"| Audio["• audio_attn1.to_k<br/>(Audio self-attention)"]
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/src/ltx_trainer/config.py:77-80]()

---

## Configuration Strategies

### Video-Only Training Configuration

For training without audio, target only the video attention layers [packages/ltx-trainer/docs/configuration-reference.md:105-111]():

```yaml
lora:
  target_modules:
    - "attn1.to_k"
    - "attn1.to_q"
    - "attn1.to_v"
    - "attn1.to_out.0"
    - "attn2.to_k"
    - "attn2.to_q"
    - "attn2.to_v"
    - "attn2.to_out.0"
```

### Audio-Video Joint Training Configuration

For joint audio-video generation, use short patterns to match all branches [packages/ltx-trainer/docs/configuration-reference.md:83-88]():

```yaml
lora:
  target_modules:
    - "to_k"
    - "to_q"
    - "to_v"
    - "to_out.0"
```

### Feed-Forward Network Inclusion

Including FFN layers often improves transformation quality in tasks like IC-LoRA [packages/ltx-trainer/docs/configuration-reference.md:111]():

```yaml
lora:
  target_modules:
    - "attn1.to_k"
    - "attn1.to_q"
    - "attn1.to_v"
    - "attn1.to_out.0"
    - "ff.net.0.proj"
    - "ff.net.2"
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:78-131](), [packages/ltx-trainer/src/ltx_trainer/config.py:77-80]()

---

## Interaction with Quantization

When using LoRA in combination with model quantization (e.g., `fp8-quanto`), certain modules are automatically excluded from quantization to preserve stability and compatibility with LoRA adapters. The `EXCLUDE_PATTERNS` in the quantization logic ensure that critical projection and embedding layers remain in high precision [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]().

| Excluded Module Type | Examples | Reason |
|----------------------|----------|--------|
| Input/Output Projections | `patchify_proj`, `proj_out` | Preserves latent space mapping fidelity [packages/ltx-trainer/src/ltx_trainer/quantization.py:24-27](). |
| Timestep Embeddings | `*adaln*`, `time_proj` | Sinusoidal embeddings require strict BF16/FP32 precision [packages/ltx-trainer/src/ltx_trainer/quantization.py:30-32](). |
| Normalization | `*norm*` | Norm layers are sensitive to low-bit quantization [packages/ltx-trainer/src/ltx_trainer/quantization.py:37](). |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]()

---

## Module Selection Decision Tree

```mermaid
graph TB
    Start["Configure LoRA<br/>Target Modules"]
    
    Q1{"Training with<br/>audio generation?"}
    Q3{"Limited VRAM<br/>(32GB or less)?"}
    Q4{"Need FFN<br/>adaptation?"}
    
    Config1["Video-Only Config<br/>(attn1, attn2 patterns)"]
    Config2["Audio-Video Config<br/>(short patterns like 'to_k')"]
    Config3["AV + FFN Config<br/>(Attention + ff.net patterns)"]
    Config4["Low-Memory Config<br/>(Rank 16 + Attention)"]
    
    Start --> Q1
    Q1 -->|"No"| Config1
    Q1 -->|"Yes"| Q3
    
    Q3 -->|"Yes"| Config4
    Q3 -->|"No"| Q4
    
    Q4 -->|"No"| Config2
    Q4 -->|"Yes"| Config3
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:105-131](), [packages/ltx-trainer/docs/configuration-reference.md:42-43]()

---

## Configuration File Examples

### Standard Text-to-Video LoRA
From `configs/t2v_lora.yaml` [packages/ltx-trainer/docs/configuration-reference.md:27]():
- `rank: 32`, `alpha: 32`
- `target_modules`: `["to_k", "to_q", "to_v", "to_out.0"]`

### IC-LoRA Video-to-Video
From `configs/v2v_ic_lora.yaml` [packages/ltx-trainer/docs/configuration-reference.md:29]():
- `rank: 32`, `alpha: 32`
- `target_modules`: Specific video attention and FFN modules.

### Low VRAM Audio-Video
From `configs/t2v_lora_low_vram.yaml` [packages/ltx-trainer/docs/configuration-reference.md:42]():
- Reduced LoRA rank (e.g., 16).
- Uses memory-efficient settings for 32GB GPUs.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:23-43](), [packages/ltx-trainer/src/ltx_trainer/config.py:55-81]()

---

# Page: Training Strategy Configuration

# Training Strategy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document describes the `TrainingStrategyConfig` configuration section, which determines the training approach and data modalities used during model training. Training strategies define how input data is processed, what conditioning signals are applied, and how modalities like audio and video are mapped to training objectives.

## Overview

The training strategy configuration controls the fundamental training paradigm through the `TrainingStrategy` abstract base class and its concrete implementations. LTX-2 includes a **Flexible Training Strategy** framework that allows for nearly any combination of generative and conditioning modes (T2V, I2V, IC-LoRA, Inpainting, A2V, etc.) to be expressed through configuration rather than hardcoded logic.

The strategy determines which data directories are required, how the `ModelInputs` container is populated, how loss is computed, and how metadata is exported to checkpoints.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-107](), [packages/ltx-trainer/docs/configuration-reference.md:13-13]()

## Training Strategy Architecture

The training system uses a Strategy Pattern where the `LtxvTrainer` interacts with a `TrainingStrategy` instance to prepare data for the transformer model. This architecture bridges high-level configuration to the specific data tensors required by the `BasicAVTransformerBlock`.

### Strategy Implementation Flow

Title: Training Strategy Code Architecture
```mermaid
graph TB
    subgraph "Configuration Entities"
        TextToVideoConfig["TextToVideoConfig"]
        VideoToVideoConfig["VideoToVideoConfig"]
        FlexibleConfig["FlexibleStrategyConfig"]
    end
    
    subgraph "Code Entities: Strategy Implementation"
        Base["TrainingStrategy (ABC)"]
        T2V["TextToVideoStrategy"]
        V2V["VideoToVideoStrategy"]
        Flex["FlexibleStrategy"]
        Inputs["ModelInputs (Data Container)"]
    end
    
    subgraph "Modality Mapping (ltx_core)"
        VideoModality["Modality (video)"]
        AudioModality["Modality (audio)"]
    end

    TextToVideoConfig -.-> T2V
    VideoToVideoConfig -.-> V2V
    FlexibleConfig -.-> Flex
    
    T2V --|> Base
    V2V --|> Base
    Flex --|> Base
    
    Flex -- "prepare_training_inputs()" --> Inputs
    Inputs -- "populates" --> VideoModality
    Inputs -- "populates" --> AudioModality
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100](), [packages/ltx-trainer/src/ltx_trainer/config.py:7-10]()

## Flexible Training Strategy

The `FlexibleStrategy` is the unified conditioning framework that replaces legacy specific strategies. It uses a `ModalityConfig` for both video and audio to define which parts of the data are generated (contribute to loss) and which act as conditions.

### Modality Configuration (`ModalityConfig`)

Each modality (video/audio) is configured with flags that determine its role in the training loop:

| Flag | Description |
| :--- | :--- |
| `is_generated` | If `True`, this modality contributes to the loss calculation. |
| `is_conditioned` | If `True`, this modality is provided as conditioning to the model. |

### Intrinsic Conditions

Intrinsic conditions allow for complex spatial and temporal manipulation of the training data. These are defined via configuration classes in `ltx_trainer.config`:

*   **`first_frame`**: `FirstFrameConditionConfig`. Conditions the model on the first frame of the sequence (standard I2V). [packages/ltx-trainer/src/ltx_trainer/config.py:36-43]()
*   **`prefix` / `suffix`**: `PrefixConditionConfig` / `SuffixConditionConfig`. Conditions on a temporal segment at the start or end (Video/Audio Extension). [packages/ltx-trainer/src/ltx_trainer/config.py:45-84]()
*   **`spatial_crop`**: `SpatialCropConditionConfig`. Conditions on a spatial sub-region (Outpainting). [packages/ltx-trainer/src/ltx_trainer/config.py:87-94]()
*   **`mask`**: `MaskConditionConfig`. Conditions using a binary mask (Inpainting). [packages/ltx-trainer/src/ltx_trainer/config.py:97-109]()
*   **`reference`**: `ReferenceConditionConfig`. Uses a separate reference latent directory (IC-LoRA). [packages/ltx-trainer/src/ltx_trainer/config.py:112-127]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:36-159](), [packages/ltx-trainer/docs/configuration-reference.md:27-42]()

## Text-to-Video Strategy (Legacy)

The `TextToVideoStrategy` implements standard generative training. While being superseded by `FlexibleStrategy`, it is still used for basic T2V and I2V tasks.

### Configuration Parameters (`TextToVideoConfig`)

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `name` | `Literal` | `"text_to_video"` | Unique identifier for the strategy. |
| `first_frame_conditioning_p` | `float` | `0.1` | Probability of conditioning on the first frame (I2V). |
| `with_audio` | `bool` | `false` | Enables joint audio-video training. |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:9-9](), [packages/ltx-trainer/docs/configuration-reference.md:27-27]()

## Video-to-Video Strategy (IC-LoRA)

The `VideoToVideoStrategy` implements training for Image-Conditioned LoRA (IC-LoRA). This mode concatenates a reference video (e.g., a pose sequence) with the target video in the sequence dimension.

### IC-LoRA Implementation Logic

Title: IC-LoRA Sequence Construction
```mermaid
graph LR
    subgraph "Sequence Construction (VideoToVideoStrategy)"
        RefLatents["Ref Latents (Clean)"]
        TargetLatents["Target Latents (Noised)"]
        Concat["Concatenated Sequence"]
    end
    
    subgraph "Conditioning Logic"
        RefMask["Ref Mask: Timestep 0"]
        TargetMask["Target Mask: Timestep Sigma"]
    end
    
    RefLatents --> Concat
    TargetLatents --> Concat
    RefMask --> Concat
    TargetMask --> Concat
    Concat --> Transformer["LTXModel.forward()"]
```

Key implementation details:
*   **Reference Downscaling**: `ReferenceConditionConfig` allows specifying `downscale_factor` and `temporal_scale_factor`. [packages/ltx-trainer/src/ltx_trainer/config.py:118-119]()
*   **Timesteps**: Reference tokens are typically assigned `timestep = 0`, while target tokens receive sampled `sigmas`.
*   **Loss Masking**: Loss is computed only on the target portion of the sequence, controlled by `is_generated` flags in the flexible framework.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:112-127](), [packages/ltx-trainer/docs/configuration-reference.md:29-29]()

## Common Logic and Metadata

### Checkpoint Metadata
Strategies export specific metadata into the safetensors file. This ensures that inference pipelines can correctly reconstruct the training environment.
*   **IC-LoRA**: Exports `reference_downscale_factor`, which is critical for the inference pipeline to correctly patchify reference inputs. [packages/ltx-trainer/src/ltx_trainer/config.py:118-118]()
*   **Flexible**: The trainer saves the training configuration as YAML in the output directory to ensure downstream compatibility. [packages/ltx-trainer/src/ltx_trainer/trainer.py:179-179]()

### Quantization and Training
The training strategy interacts with model quantization. The `quantize_model` function in `ltx_trainer.quantization` allows for memory-efficient training by quantizing the transformer block-by-block.

Title: Quantization Data Flow
```mermaid
graph LR
    subgraph "ltx_trainer.quantization"
        QM["quantize_model()"]
        QBW["_quantize_blockwise()"]
        EX["EXCLUDE_PATTERNS"]
    end
    
    subgraph "PyTorch Model"
        TB["transformer_blocks"]
        OTH["other_modules"]
    end

    QM --> QBW
    QBW -- "moves to GPU, quantizes, freezes" --> TB
    QBW -- "skips" --> EX
    QBW -- "handles remaining" --> OTH
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]()

## Strategy Parameter Comparison

| Feature | Flexible Strategy | T2V Strategy | V2V (IC-LoRA) |
| :--- | :--- | :--- | :--- |
| **Data Sources** | Dynamic (Config-driven) | `latents`, `audio_latents` | `latents`, `ref_latents` |
| **Conditioning** | Multi-type (Mask/Crop/Ref) | First Frame only | Reference Sequence |
| **Loss Masking** | Token-level mask | All generated | Target tokens only |
| **Primary Use** | All specialized modes | Base T2V / I2V | Video-to-Video |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:147-159](), [packages/ltx-trainer/docs/configuration-reference.md:25-42]()

---

# Page: Optimization Configuration

# Optimization Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This document describes the `OptimizationConfig` component of the LTX-2 trainer configuration system, which controls core training optimization parameters including learning rates, optimizers, batch sizes, gradient accumulation, and gradient checkpointing. These parameters directly affect training convergence, memory usage, and training speed.

For model and LoRA-specific settings, see [Model Configuration](5.3.1) and [LoRA Configuration](5.3.2). For mixed precision and quantization settings, see [Acceleration Configuration](5.3.5). For general training strategy configuration, see [Training Strategy Configuration](5.3.3).

---

## Configuration Structure

The `OptimizationConfig` class defines the core optimization hyperparameters for training the LTX-2 model. It is one of the sub-configurations within the main `LtxTrainerConfig` structure [packages/ltx-trainer/docs/configuration-reference.md:8-21]().

```mermaid
graph TB
    LtxTrainerConfig["LtxTrainerConfig"]
    OptConfig["OptimizationConfig"]
    
    subgraph "OptimizationConfig Parameters"
        LR["learning_rate: float<br/>Learning rate value"]
        Steps["steps: int<br/>Total training steps"]
        BS["batch_size: int<br/>Per-GPU batch size"]
        GradAccum["gradient_accumulation_steps: int<br/>Gradient accumulation"]
        MaxGrad["max_grad_norm: float<br/>Gradient clipping threshold"]
        OptType["optimizer_type: str<br/>adamw or adamw8bit"]
        SchedType["scheduler_type: str<br/>LR scheduler type"]
        SchedParams["scheduler_params: dict<br/>Scheduler configuration"]
        GradCheck["enable_gradient_checkpointing: bool<br/>Memory optimization"]
    end
    
    LtxTrainerConfig --> OptConfig
    OptConfig --> LR
    OptConfig --> Steps
    OptConfig --> BS
    OptConfig --> GradAccum
    OptConfig --> MaxGrad
    OptConfig --> OptType
    OptConfig --> SchedType
    OptConfig --> SchedParams
    OptConfig --> GradCheck
```

**Diagram: OptimizationConfig Parameter Structure**

Sources: [packages/ltx-trainer/docs/configuration-reference.md:8-21](), [packages/ltx-trainer/docs/configuration-reference.md:184-210]()

---

## Parameter Reference

### Core Training Parameters

| Parameter | Type | Description | Typical Range |
|-----------|------|-------------|---------------|
| `learning_rate` | `float` | Base learning rate for optimizer | `1e-5` to `1e-3` |
| `steps` | `int` | Total number of training steps | `1000` to `10000+` |
| `batch_size` | `int` | Batch size per GPU device | `1` to `8` |
| `gradient_accumulation_steps` | `int` | Steps to accumulate gradients before optimizer update | `1` to `16` |
| `max_grad_norm` | `float` | Gradient clipping threshold (L2 norm) | `0.5` to `2.0` |

### Optimizer Configuration

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `optimizer_type` | `str` | `"adamw"`, `"adamw8bit"` | Optimizer implementation |

The `LtxvTrainer` initializes the optimizer in `_init_optimizer()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:159-159](). It defaults to standard `AdamW` from `torch.optim` [packages/ltx-trainer/src/ltx_trainer/trainer.py:23-23]().

**Optimizer Comparison:**

```mermaid
graph LR
    subgraph "AdamW Full Precision"
        AdamW["torch.optim.AdamW"]
        AdamW_State["Optimizer State<br/>2x model parameters<br/>Full precision FP32"]
        AdamW_Mem["Memory: ~100%"]
    end
    
    subgraph "AdamW 8-bit"
        AdamW8["bitsandbytes.optim.AdamW8bit"]
        AdamW8_State["Optimizer State<br/>2x model parameters<br/>Quantized INT8"]
        AdamW8_Mem["Memory: ~25%<br/>75% reduction"]
    end
    
    Choice{"Memory<br/>Constraint?"}
    
    Choice -->|No| AdamW
    Choice -->|Yes| AdamW8
    
    AdamW --> AdamW_State
    AdamW_State --> AdamW_Mem
    
    AdamW8 --> AdamW8_State
    AdamW8_State --> AdamW8_Mem
```

**Diagram: Optimizer Memory Trade-offs**

The `adamw8bit` optimizer (provided by `bitsandbytes`) stores optimizer states (momentum and variance) in 8-bit precision instead of 32-bit, reducing memory consumption by approximately 75% for optimizer states. This is critical for training on GPUs with limited VRAM (32GB or less) and is used in the `t2v_lora_low_vram.yaml` config [packages/ltx-trainer/docs/configuration-reference.md:42-42]().

Sources: [packages/ltx-trainer/docs/configuration-reference.md:184-210](), [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:23-23]()

### Learning Rate Scheduler Configuration

The trainer supports several scheduler types imported from `torch.optim.lr_scheduler` [packages/ltx-trainer/src/ltx_trainer/trainer.py:24-31]().

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `scheduler_type` | `str` | `"constant"`, `"linear"`, `"cosine"`, `"cosine_with_restarts"`, `"polynomial"` | Learning rate schedule strategy |
| `scheduler_params` | `dict` | Varies by scheduler | Additional scheduler-specific parameters |

Sources: [packages/ltx-trainer/docs/configuration-reference.md:184-210](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:24-31]()

---

## Flow Matching Timestep Sampling

LTX-2 training utilizes Flow Matching. The `FlowMatchingConfig` section defines how timesteps ($\sigma$) are sampled during the training loop. The trainer selects a sampler from the `SAMPLERS` registry during initialization [packages/ltx-trainer/src/ltx_trainer/trainer.py:171-171]().

### Sigma Bucketing and Loss Tracking
The trainer uses the `SigmaBucketTracker` class to monitor loss across different noise levels during the training process. This class partitions the $\sigma$ range $[0, 1]$ into buckets (defaulting to four equal-width buckets: `0.0-0.25`, `0.25-0.5`, `0.5-0.75`, `0.75-1.0`) [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:10-33]().

The tracker receives per-element sigmas and losses via the `update()` method and computes the mean loss per bucket, allowing for accurate tracking even with large batches [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:41-53]().

```mermaid
graph LR
    subgraph "LtxvTrainer Training Step"
        TimestepSample["LtxvTrainer._init_timestep_sampler()"]
        Forward["Model Forward"]
        LossCalc["Compute Loss"]
        Tracker["SigmaBucketTracker.update()"]
    end

    TimestepSample --> Forward
    Forward --> LossCalc
    LossCalc --> Tracker
    Tracker --> Metrics["WandB Logging"]
```

**Diagram: Sigma Tracking Data Flow**

Sources: [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:10-59](), [packages/ltx-trainer/docs/configuration-reference.md:21-21](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:131-131]()

---

## Effective Batch Size Calculation

The effective batch size is determined by the interaction between `batch_size`, `gradient_accumulation_steps`, and the number of GPUs:

**Effective Batch Size = `batch_size` × `gradient_accumulation_steps` × Number of GPUs**

### Gradient Accumulation Mechanism

The trainer manages accumulation via the `accelerate` library. Gradients are accumulated over `gradient_accumulation_steps` before an optimizer update is performed.

```mermaid
sequenceDiagram
    participant Data as "DataLoader"
    participant Model as "LTX-2 Model"
    participant Grad as "Gradients"
    participant Opt as "Optimizer"
    
    Note over Data,Opt: gradient_accumulation_steps = 4
    
    loop Accumulation Step 1/4
        Data->>Model: Forward pass (batch 1)
        Model->>Grad: Compute gradients
        Note over Grad: Accumulate (do not update)
    end
    
    loop Accumulation Step 4/4
        Data->>Model: Forward pass (batch 4)
        Model->>Grad: Compute gradients
        Note over Grad: Accumulate
    end
    
    Grad->>Opt: Average accumulated gradients
    Opt->>Model: Update weights
    Grad->>Grad: Zero gradients
```

**Diagram: Gradient Accumulation Workflow**

Sources: [packages/ltx-trainer/docs/configuration-reference.md:184-210]()

---

## Memory Optimization Techniques

### Gradient Checkpointing
The `enable_gradient_checkpointing` flag enables a technique that trades computation for memory by not storing all intermediate activations during the forward pass, recomputing them during the backward pass instead.

### 8-bit Optimizer
As noted in the Optimizer Configuration section, `adamw8bit` reduces the memory footprint of optimizer states by ~75% [packages/ltx-trainer/docs/configuration-reference.md:184-210]().

### Quantization for Training
The trainer supports quantizing the base model using `optimum-quanto` via the `quantize_model` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57](). For large models, a block-by-block approach (`_quantize_blockwise`) is used to minimize peak VRAM usage during the quantization process [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-124]().

**Quantization Exclusions:**
Specific layers are excluded from quantization to maintain numerical stability via `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():
- `patchify_proj` / `audio_patchify_proj` [packages/ltx-trainer/src/ltx_trainer/quantization.py:24-25]()
- `adaln` layers [packages/ltx-trainer/src/ltx_trainer/quantization.py:30-30]()
- `timestep_embedder` [packages/ltx-trainer/src/ltx_trainer/quantization.py:32-32]()
- Normalization layers (`*norm*`) [packages/ltx-trainer/src/ltx_trainer/quantization.py:37-37]()

Sources: [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-50](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151]()

---

## Configuration Examples

### Standard Configuration (80GB GPU)

```yaml
optimization:
  learning_rate: 1e-4
  steps: 2000
  batch_size: 4
  gradient_accumulation_steps: 2
  max_grad_norm: 1.0
  optimizer_type: "adamw"
  scheduler_type: "cosine"
  scheduler_params: {}
  enable_gradient_checkpointing: false
```

Sources: [packages/ltx-trainer/docs/configuration-reference.md:27-27]()

### Low VRAM Configuration (32GB GPU)

This configuration uses `adamw8bit` and `enable_gradient_checkpointing: true` to fit training into 32GB of VRAM.

```yaml
optimization:
  learning_rate: 1e-4
  steps: 2000
  batch_size: 1
  gradient_accumulation_steps: 8
  max_grad_norm: 1.0
  optimizer_type: "adamw8bit"
  scheduler_type: "linear"
  scheduler_params: {}
  enable_gradient_checkpointing: true
```

Sources: [packages/ltx-trainer/docs/configuration-reference.md:42-42]()

---

# Page: Acceleration Configuration

# Acceleration Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py](packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py)

</details>



## Purpose and Scope

The `AccelerationConfig` section controls hardware acceleration and memory optimization settings for training. This configuration determines precision modes, quantization strategies, and memory-efficient loading options that directly impact GPU VRAM usage and training speed.

For general training parameters like learning rate and batch size, see [Optimization Configuration](#5.3.4). For model loading paths and training mode, see [Model Configuration](#5.3.1).

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:15-15](), [packages/ltx-trainer/docs/configuration-reference.md:212-230]()

## Configuration Parameters

The `AccelerationConfig` class provides primary controls for hardware acceleration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mixed_precision_mode` | `str` | `"bf16"` | Precision mode: `"no"` (fp32), `"fp16"` (half), or `"bf16"` (bfloat16) |
| `quantization` | `str \| None` | `null` | Model quantization: `"int8-quanto"`, `"int4-quanto"`, `"int2-quanto"`, `"fp8-quanto"`, `"fp8uz-quanto"`, or `null` |
| `load_text_encoder_in_8bit` | `bool` | `false` | Whether to load Gemma text encoder in 8-bit precision |

Example configuration:

```yaml
acceleration:
  mixed_precision_mode: "bf16"
  quantization: "int8-quanto"
  load_text_encoder_in_8bit: true
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:212-230](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]()

## Acceleration Configuration Architecture

```mermaid
graph TB
    subgraph "AccelerationConfig"
        MixedPrecision["mixed_precision_mode<br/>(fp32/fp16/bf16)"]
        Quantization["quantization<br/>(int8/int4/int2/fp8)"]
        TextEnc8bit["load_text_encoder_in_8bit<br/>(bool)"]
    end
    
    subgraph "Impact on Components"
        Transformer["LTX-2 Transformer<br/>(transformer_blocks)"]
        TextEncoder["GemmaTextEncoder<br/>(text_encoder)"]
        Optimizer["AdamW/AdamW8bit<br/>(optimizer)"]
        GradAccum["Gradient Accumulation<br/>(activations)"]
    end
    
    subgraph "Memory Benefits"
        VRAM["GPU VRAM Usage"]
        Speed["Training Speed"]
    end
    
    MixedPrecision -->|"reduces activation<br/>and gradient memory"| GradAccum
    MixedPrecision -->|"affects compute speed"| Speed
    
    Quantization -->|"reduces model<br/>weight memory"| Transformer
    Quantization -->|"faster on GPU"| Speed
    
    TextEnc8bit -->|"reduces text encoder<br/>memory by ~50%"| TextEncoder
    
    Transformer -->|"25-30GB → 12-15GB"| VRAM
    TextEncoder -->|"~5GB → ~2.5GB"| VRAM
    GradAccum -->|"fp32 → bf16 = ~50%"| VRAM
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:212-230](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]()

## Mixed Precision Training

The `mixed_precision_mode` parameter controls the floating-point precision used during training. This affects activations, gradients, and intermediate computations.

### Available Precision Modes

| Mode | Description | VRAM Impact | Compatibility |
|------|-------------|-------------|---------------|
| `"no"` | Full fp32 precision | Baseline (highest) | All GPUs |
| `"fp16"` | Half precision (16-bit float) | ~50% reduction | Most GPUs with fp16 support |
| `"bf16"` | Bfloat16 (16-bit brain float) | ~50% reduction | Modern GPUs (Ampere+, H100) |

### Recommended Settings

- **Modern GPUs (RTX 3090+, A100, H100):** Use `"bf16"` - better numerical stability than fp16.
- **Older GPUs:** Use `"fp16"` if `"bf16"` is not supported.
- **Debugging or numerical issues:** Use `"no"` for full precision.

Mixed precision training is handled by HuggingFace Accelerate and does not require code changes. The setting is passed to the `Accelerator` initialization.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:218-228]()

## Model Quantization

The `quantization` parameter enables reduced-precision weight storage using the `optimum-quanto` library. Quantization reduces the memory footprint of the base transformer model while maintaining acceptable training quality.

### Quantization Options

```mermaid
graph LR
    subgraph "Quantization Methods"
        INT8["int8-quanto<br/>8-bit integers"]
        INT4["int4-quanto<br/>4-bit integers"]
        INT2["int2-quanto<br/>2-bit integers"]
        FP8["fp8-quanto<br/>8-bit float (E4M3)"]
        FP8UZ["fp8uz-quanto<br/>8-bit float (E4M3FNUZ)"]
    end
    
    subgraph "Trade-offs"
        Memory["Memory Savings"]
        Quality["Training Quality"]
        Speed["Computation Speed"]
    end
    
    INT8 -->|"~50% savings"| Memory
    INT4 -->|"~75% savings"| Memory
    INT2 -->|"~87.5% savings"| Memory
    FP8 -->|"~50% savings"| Memory
    
    INT8 -->|"excellent"| Quality
    INT4 -->|"good"| Quality
    INT2 -->|"fair"| Quality
    FP8 -->|"excellent"| Quality
    
    INT8 -->|"fast on GPU"| Speed
    INT4 -->|"fast on GPU"| Speed
    INT2 -->|"slower"| Speed
    FP8 -->|"fastest (H100)"| Speed
```

### Quantization Implementation

The `quantize_model` function in [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]() implements a block-by-block quantization strategy for memory efficiency:

1. **Block-by-block quantization:** Each `transformer_block` is moved to GPU, quantized, frozen, then moved back to CPU [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-149]().
2. **GPU-accelerated:** Quantization operations run on GPU for speed [packages/ltx-trainer/src/ltx_trainer/quantization.py:144-144]().
3. **Module exclusion:** Critical modules are excluded from quantization to maintain quality [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]().

### Excluded Module Patterns

The following module patterns are excluded from quantization via `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():

| Pattern | Reason for Exclusion |
|---------|----------------------|
| `patchify_proj`, `audio_patchify_proj` | Input projection layers |
| `proj_out`, `audio_proj_out` | Output projection layers |
| `*adaln*`, `time_proj`, `timestep_embedder*` | Timestep embedding layers (require strict bfloat16 input) |
| `caption_projection*`, `audio_caption_projection*` | Caption/text projection layers |
| `*norm*` | Normalization layers (standard exclusion) |

Additionally, `SKIP_ROOT_MODULES` defines top-level modules that are skipped entirely during the block-by-block process to prevent errors when `quantize()` is called directly on sub-modules [packages/ltx-trainer/src/ltx_trainer/quantization.py:43-49]().

```mermaid
graph TB
    Model["LTX-2 Model"]
    
    subgraph "Quantized Components"
        TransformerBlocks["transformer_blocks<br/>(30 blocks)"]
        VideoAttn["Video Attention<br/>(attn1, attn2)"]
        AudioAttn["Audio Attention<br/>(audio_attn1, audio_attn2)"]
        CrossModal["Cross-modal Attention<br/>(audio_to_video_attn,<br/>video_to_audio_attn)"]
        FF["Feed-forward Networks<br/>(ff, audio_ff)"]
    end
    
    subgraph "Excluded Components"
        PatchifyProj["patchify_proj<br/>audio_patchify_proj"]
        ProjOut["proj_out<br/>audio_proj_out"]
        TimeEmbed["timestep_embedder<br/>adaln modules"]
        CaptionProj["caption_projection"]
        Norms["Normalization layers"]
    end
    
    Model --> TransformerBlocks
    Model --> PatchifyProj
    Model --> ProjOut
    Model --> TimeEmbed
    Model --> CaptionProj
    
    TransformerBlocks --> VideoAttn
    TransformerBlocks --> AudioAttn
    TransformerBlocks --> CrossModal
    TransformerBlocks --> FF
    TransformerBlocks --> Norms
    
    VideoAttn -.quantized.-> Quantized["Reduced Memory"]
    AudioAttn -.quantized.-> Quantized
    CrossModal -.quantized.-> Quantized
    FF -.quantized.-> Quantized
    
    PatchifyProj -.full precision.-> FullPrecision["Critical Path<br/>Maintained"]
    ProjOut -.full precision.-> FullPrecision
    TimeEmbed -.full precision.-> FullPrecision
    CaptionProj -.full precision.-> FullPrecision
    Norms -.full precision.-> FullPrecision
```

### Block-by-Block Quantization Process

The `_quantize_blockwise` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]() implements the following workflow:

```mermaid
sequenceDiagram
    participant CPU as CPU Memory
    participant GPU as GPU Memory
    participant Block as Transformer Block
    participant Quanto as optimum-quanto
    
    Note over CPU,GPU: Initial state: All blocks on CPU
    
    loop For each transformer_block
        CPU->>GPU: Move block to GPU (block.to)
        Note over GPU: Block in original dtype (bf16/fp32)
        
        GPU->>Quanto: quantize(block, weights=qint8)
        Note over Quanto: Quantize on GPU (fast)
        
        Quanto->>GPU: Return quantized block
        GPU->>Quanto: freeze(block)
        Note over Quanto: Freeze quantized weights
        
        GPU->>CPU: Move quantized block back to CPU
        Note over CPU: Block now in quantized format
    end
    
    Note over CPU: Quantize remaining modules (embeddings, etc.)
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-169]()

## 8-bit Text Encoder

The `load_text_encoder_in_8bit` parameter loads the Gemma text encoder using `bitsandbytes` 8-bit quantization. This is independent of the base model quantization setting.

### Implementation and Rationale

Quantizing the Gemma backbone to `LLM.int8()` roughly halves the VRAM it occupies [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:5-7](). This is critical because the encoder competes with the transformer and optimizer state for GPU memory [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:7-7]().

The encoder is built first via `ltx-core`'s normal loading path on CPU (to avoid VRAM peaks) and then quantized in-place [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:8-15]().

### Quantization Logic

The function `quantize_gemma_to_8bit` [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:57-96]() performs the conversion:
1. **Device Selection:** Defaults to the process's `LOCAL_RANK` to avoid collisions in multi-GPU setups [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:45-54]().
2. **Layer Replacement:** Recursively replaces `torch.nn.Linear` layers with `bitsandbytes.nn.Linear8bitLt` [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:99-113]().
3. **Outlier Threshold:** Uses an outlier threshold of `6.0` (matching `LLM.int8()` defaults), keeping high-activation columns in fp16 [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:33-36]().
4. **Full Precision Exclusion:** The `lm_head` is kept in full precision to maintain logit quality [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:38-42]().

```mermaid
graph TD
    subgraph "Gemma 8-bit Loading"
        Start["load_text_encoder"] --> Build["LTX-Core Builder<br/>(CPU)"]
        Build --> QCheck{"load_in_8bit?"}
        QCheck -->|Yes| Quantize["quantize_gemma_to_8bit"]
        Quantize --> Replace["_replace_linear_with_8bit"]
        Replace --> To8Bit["_to_8bit_linear"]
        To8Bit --> Move["Move to GPU<br/>(Lazy Quantization)"]
    end

    subgraph "Code Entities"
        LTXGemmaTextEncoder["LTXGemmaTextEncoder"]
        Linear8bitLt["bnb.nn.Linear8bitLt"]
        Int8Params["bnb.nn.Int8Params"]
    end

    Replace -- "Iterates over" --> LTXGemmaTextEncoder
    To8Bit -- "Creates" --> Linear8bitLt
    To8Bit -- "Wraps weights in" --> Int8Params
```

### Memory Savings

| Component | Full Precision | 8-bit | Savings |
|-----------|----------------|-------|---------|
| Gemma-3-12b-it text encoder | ~5 GB VRAM | ~2.5 GB VRAM | ~50% |

The text encoder is frozen during training, so 8-bit loading does not affect gradient computations or LoRA training quality.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:1-145](), [packages/ltx-trainer/docs/configuration-reference.md:228-230]()

## Memory Impact Comparison

The following table shows approximate VRAM usage for different acceleration configurations when training LTX-2 with LoRA (rank 32):

| Configuration | Transformer | Text Encoder | Optimizer | Total VRAM | Notes |
|---------------|-------------|--------------|-----------|------------|-------|
| **Default (no optimization)** | 25-30 GB | 5 GB | 8-10 GB | **38-45 GB** | Requires high-end GPUs |
| **bf16 only** | 25-30 GB | 5 GB | 4-5 GB | **34-40 GB** | Mixed precision reduces gradients |
| **bf16 + int8 quantization** | 12-15 GB | 5 GB | 4-5 GB | **21-25 GB** | ~50% model size reduction |
| **Low VRAM (bf16 + int8 + 8bit text encoder + adamw8bit)** | 12-15 GB | 2.5 GB | 1-1.5 GB | **15-19 GB** | Fits on RTX 5090 (32GB) |

### Low VRAM Configuration Example

The `t2v_lora_low_vram.yaml` demonstrates a complete setup [packages/ltx-trainer/docs/configuration-reference.md:42-42]():

```yaml
acceleration:
  mixed_precision_mode: "bf16"      # 50% reduction in activations/gradients
  quantization: "int8-quanto"        # 50% reduction in model weights
  load_text_encoder_in_8bit: true    # 50% reduction in text encoder

optimization:
  optimizer_type: "adamw8bit"        # 75% reduction in optimizer states
  enable_gradient_checkpointing: true # Trade speed for memory
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/docs/configuration-reference.md:212-230]()

## Quantization Type Selection Guide

```mermaid
flowchart TD
    Start["Choose Quantization"]
    
    Start --> Q1{"VRAM constraint?"}
    
    Q1 -->|"40GB+"| None["quantization: null<br/>(no quantization)"]
    Q1 -->|"32-40GB"| Q2{"Training quality priority?"}
    Q1 -->|"<32GB"| Q3{"GPU generation?"}
    
    Q2 -->|"Highest quality"| INT8["quantization: int8-quanto<br/>(recommended)"]
    Q2 -->|"More aggressive"| INT4["quantization: int4-quanto"]
    
    Q3 -->|"H100 / Hopper+"| FP8["quantization: fp8-quanto<br/>(best on H100)"]
    Q3 -->|"Ampere / older"| INT4
    
    None --> Result1["Best: No degradation<br/>VRAM: Highest"]
    INT8 --> Result2["Best: Minimal degradation<br/>VRAM: ~50% reduction"]
    INT4 --> Result3["Good: Some degradation<br/>VRAM: ~75% reduction"]
    FP8 --> Result4["Best: Minimal degradation<br/>VRAM: ~50% reduction<br/>Speed: Fastest on H100"]
```

### Recommendations by Use Case

| Use Case | Recommended Setting | Reasoning |
|----------|-------------------|-----------|
| **High-quality fine-tuning** | `null` or `"int8-quanto"` | Maximize training quality |
| **Memory-constrained (32GB)** | `"int8-quanto"` | Good quality/memory balance |
| **Extreme memory constraints** | `"int4-quanto"` | Aggressive memory savings |
| **H100 GPUs** | `"fp8-quanto"` | Hardware-accelerated FP8 |
| **Debugging / baseline** | `null` | Full precision for verification |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]()

## Quantization Options Type Mapping

The `_get_quanto_dtype` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]() maps configuration strings to `optimum-quanto` data types:

| Config String | Quanto Type | Description |
|---------------|-------------|-------------|
| `"int2-quanto"` | `qint2` | 2-bit integer quantization |
| `"int4-quanto"` | `qint4` | 4-bit integer quantization |
| `"int8-quanto"` | `qint8` | 8-bit integer quantization |
| `"fp8-quanto"` | `qfloat8` | 8-bit float (E4M3FN format) |
| `"fp8uz-quanto"` | `qfloat8_e4m3fnuz` | 8-bit float (E4M3FNUZ format, for specific hardware) |

### FP8 Platform Restrictions

FP8 quantization is not supported on Apple MPS devices. The implementation raises a `ValueError` if FP8 is requested on MPS [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-189]():

```python
if torch.backends.mps.is_available():
    raise ValueError("FP8 quantization is not supported on MPS devices. Use int2, int4, or int8 instead.")
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]()

## Integration with Training System

The acceleration configuration integrates with the broader training system through the following components:

```mermaid
graph TB
    subgraph "Configuration"
        AccelConfig["AccelerationConfig"]
        OptimConfig["OptimizationConfig"]
        ModelConfig["ModelConfig"]
    end
    
    subgraph "Training Components"
        Trainer["LtxvTrainer"]
        Accelerator["HF Accelerate"]
        ModelLoader["Model Loading"]
    end
    
    subgraph "Runtime Effects"
        Precision["Mixed Precision<br/>(Accelerate)"]
        Quantization["Model Quantization<br/>(quantize_model)"]
        TextEnc8bit["Text Encoder 8-bit<br/>(quantize_gemma_to_8bit)"]
    end
    
    AccelConfig -->|"mixed_precision_mode"| Accelerator
    AccelConfig -->|"quantization"| ModelLoader
    AccelConfig -->|"load_text_encoder_in_8bit"| ModelLoader
    
    OptimConfig -->|"enable_gradient_checkpointing"| ModelLoader
    OptimConfig -->|"optimizer_type"| Trainer
    
    Accelerator --> Precision
    ModelLoader --> Quantization
    ModelLoader --> TextEnc8bit
    
    Trainer -->|"uses"| Accelerator
    Trainer -->|"loads models via"| ModelLoader
    
    Precision -.reduces.-> VRAM1["Activation VRAM"]
    Quantization -.reduces.-> VRAM2["Model VRAM"]
    TextEnc8bit -.reduces.-> VRAM3["Text Encoder VRAM"]
```

The `AccelerationConfig` is consumed during trainer initialization, where:
1. `mixed_precision_mode` is passed to the HuggingFace `Accelerator`.
2. `quantization` is applied to the transformer model after loading via `quantize_model()` [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]().
3. `load_text_encoder_in_8bit` triggers `quantize_gemma_to_8bit()` after the encoder is built on CPU [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:57-60]().

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:212-230](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:57-96]()

## Configuration Validation and Constraints

When configuring acceleration settings, consider these constraints:

### Precision and Quantization Compatibility

| Mixed Precision | Compatible Quantization | Notes |
|-----------------|------------------------|-------|
| `"bf16"` | All | Recommended for modern GPUs |
| `"fp16"` | All | May have numerical instability with some quantization |
| `"no"` | All | Highest memory usage |

### Hardware Requirements

- **FP8 quantization:** Requires Hopper architecture (H100) for optimal performance; not supported on MPS [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-189]().
- **INT4/INT2 quantization:** May be slower on older GPU architectures.
- **8-bit Text Encoder:** Requires `bitsandbytes` and a CUDA device; does not work on CPU [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:71-86]().

### Performance Considerations

**Quantization overhead:**
- Block-by-block quantization adds 1-2 minutes to startup time as it moves each block to GPU and back [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-149]().
- Quantized inference may be 5-10% slower than full precision.
- Memory savings typically outweigh speed overhead for large models.

**Mixed precision impact:**
- `bf16`: Minimal quality impact, ~2x speed improvement.
- `fp16`: May require loss scaling for numerical stability.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-189](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:82-86]()

---

# Page: Validation Configuration

# Validation Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/validation_runner.py](packages/ltx-trainer/src/ltx_trainer/validation_runner.py)

</details>



This document describes the validation configuration system in the LTX-2 trainer. Validation configuration controls how the trainer generates sample videos and audio during training to monitor model quality and progress. This includes specifying validation prompts, inference parameters, and quality monitoring settings.

For information about the overall configuration system structure, see [Configuration System](#5.3). For details on the training loop that executes validation, see [Training Loop Architecture](#5.4.1). For the validation sampling implementation, see [Validation Sampling](#5.4.4).

## Purpose and Scope

The `ValidationConfig` class defines parameters for periodic video generation during training. Validation runs execute at configurable intervals, generating videos from fixed prompts to provide visual feedback on training progress. The configuration controls all aspects of the generation process including text conditioning, guidance mechanisms (CFG and STG), video dimensions, and audio generation.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:248-289](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:1-6]()

## Configuration Structure

The validation configuration is structured as a Pydantic model containing four logical groups of parameters:

1. **Input Configuration**: Prompts, images, and reference videos for conditioning.
2. **Generation Parameters**: Video dimensions, frame rate, inference steps, and seeds.
3. **Guidance Configuration**: CFG, STG, and audio generation settings.
4. **Scheduling and Output**: Intervals and logging options.

```mermaid
graph TB
    subgraph "ValidationConfig"
        subgraph "Input_Configuration"
            Prompts["prompts: List[str]<br/>Text prompts for generation"]
            NegPrompt["negative_prompt: str<br/>Negative guidance text"]
            Images["images: Optional[List[str]]<br/>Image paths for I2V"]
            RefVideos["reference_videos: Optional[List[str]]<br/>Reference video paths for IC-LoRA"]
        end
        
        subgraph "Generation_Parameters"
            VideoDims["video_dims: List[int]<br/>[width, height, frames]"]
            FrameRate["frame_rate: float<br/>FPS for output videos"]
            Seed["seed: int<br/>Random seed"]
            InferenceSteps["inference_steps: int<br/>Number of denoising steps"]
            VideosPerPrompt["videos_per_prompt: int<br/>Videos generated per prompt"]
            TiledDecoding["tiled_decoding: TiledDecodingConfig<br/>Memory-efficient decoding settings"]
        end
        
        subgraph "Guidance_Configuration"
            GuidanceScale["guidance_scale: float<br/>CFG strength (typically 4.0)"]
            StgScale["stg_scale: float<br/>STG strength (0.0 to disable)"]
            StgBlocks["stg_blocks: List[int]<br/>Transformer blocks for STG"]
            StgMode["stg_mode: str<br/>'stg_av' or 'stg_v'"]
            GenerateAudio["generate_audio: bool<br/>Enable audio generation"]
        end
        
        subgraph "Scheduling_Parameters"
            Interval["interval: Optional[int]<br/>Steps between validations"]
            SkipInitial["skip_initial_validation: bool<br/>Skip validation at step 0"]
            IncludeRef["include_reference_in_output: bool<br/>Concatenate reference video"]
        end
    end
    
    ValidationConfig --> Input_Configuration
    ValidationConfig --> Generation_Parameters
    ValidationConfig --> Guidance_Configuration
    ValidationConfig --> Scheduling_Parameters
```

**Diagram: ValidationConfig Structure and Parameter Groups**

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:248-273]()

## Validation Prompts and Conditioning

### Text Prompts

The `prompts` field specifies a list of text prompts used for validation video generation. Each prompt generates one or more videos (controlled by `videos_per_prompt`). The `negative_prompt` is used for Classifier-Free Guidance (CFG) to steer generation away from undesirable attributes.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:254-257]()

### Image and Reference Video Conditioning

For image-to-video or IC-LoRA training, validation uses the `images` and `reference_videos` fields. The `ValidationRunner` handles encoding these media into latents before the validation loop starts to minimize per-step overhead.

*   **Images**: Provides the first frame for I2V generation [packages/ltx-trainer/src/ltx_trainer/config.py:258]().
*   **Reference Videos**: Used for IC-LoRA (video-to-video) conditioning [packages/ltx-trainer/src/ltx_trainer/config.py:259]().
*   **Include Reference**: The `include_reference_in_output` flag concatenates the reference video horizontally with the generated output for side-by-side comparison [packages/ltx-trainer/src/ltx_trainer/config.py:289]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:118-132](), [packages/ltx-trainer/src/ltx_trainer/config.py:258-259]()

## Video Generation Parameters

### Video Dimensions and Snap Logic

The `video_dims` parameter specifies output dimensions as `[width, height, frames]`. During initialization, `ValidationRunner` snaps these dimensions to the nearest valid VAE multiples using `_validate_sample_geometry` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:171]().

| Dimension | Snapping Multiple | Source Factor |
|-----------|-------------------|---------------|
| Width | 32 | `video_scale_factors.width` |
| Height | 32 | `video_scale_factors.height` |
| Frames | 8 (n*8 + 1) | `video_scale_factors.frames` |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:168-171](), [packages/ltx-trainer/src/ltx_trainer/config.py:260,282]()

### Tiled Decoding Configuration

To handle high-resolution validation samples without OOM errors, the `TiledDecodingConfig` allows splitting the latent space into overlapping tiles. The `ValidationRunner` uses `recommended_decode_tiling_config` for diffusion-based decoders or a default spatial/temporal overlap for convolutional decoders.

**Default Overlaps:**
*   **Spatial**: 384px tile with 192px overlap [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:84-86]().
*   **Temporal**: 48 frames tile with 24 frames overlap [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:87]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:81-88](), [packages/ltx-trainer/src/ltx_trainer/config.py:271-273]()

## Guidance and Audio Configuration

### Spatio-Temporal Guidance (STG)

STG is implemented via the `MultiModalGuider` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:22](). It applies perturbations to specific transformer blocks to improve motion quality.

*   **stg_scale**: Controls the strength of the perturbation [packages/ltx-trainer/src/ltx_trainer/config.py:267]().
*   **stg_blocks**: Indices of `BasicAVTransformerBlock` to apply STG to (typically late blocks like 29) [packages/ltx-trainer/src/ltx_trainer/config.py:268]().
*   **stg_mode**: `stg_av` applies to both modalities, while `stg_v` targets only the video stream [packages/ltx-trainer/src/ltx_trainer/config.py:269]().

### Audio Generation

If `generate_audio` is true, the `ValidationRunner` resolves the audio VAE path and loads the `AudioDecoder` and `Vocoder` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:162-164](). The audio is generated from the same multi-modal latent space as the video.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:266-270](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:159-164]()

## Implementation: ValidationRunner

The `ValidationRunner` encapsulates the entire validation lifecycle. It is designed to be self-contained so the trainer only needs to call `run()` with the current model state.

```mermaid
graph TD
    subgraph "ValidationRunner_Lifecycle"
        Init["__init__"]
        CacheMedia["_cache_condition_media()"]
        CachePrompts["_cache_prompt_embeddings()"]
        Run["run(transformer)"]
    end

    subgraph "Data_Entities"
        CPE["CachedPromptEmbeddings"]
        CCM["CachedConditionMedia"]
        CSM["CachedSampleMedia"]
    end

    subgraph "Inference_Flow"
        Noiser["GaussianNoiser"]
        Scheduler["LTX2Scheduler"]
        Guider["MultiModalGuider"]
        Step["EulerDiffusionStep"]
    end

    Init --> CachePrompts
    Init --> CacheMedia
    CachePrompts --> CPE
    CacheMedia --> CCM
    Run --> Noiser
    Run --> Scheduler
    Run --> Guider
    Run --> Step
```

**Diagram: ValidationRunner Implementation Flow**

**Key Methods:**
*   `_cache_prompt_embeddings`: Loads the text encoder, computes positive/negative embeddings for all validation prompts, and then unloads the encoder to save VRAM [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:233-277]().
*   `_cache_condition_media`: Encodes input images and reference videos into latents using the VAE encoder [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:279-338]().
*   `run`: The main entry point called by the trainer. It sets up the `LTX2Scheduler`, `MultiModalGuider`, and `EulerDiffusionStep` to perform the denoising loop [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:463-596]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:140-148](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:108-132](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:233-338]()

---

# Page: Training Implementation

# Training Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page provides a comprehensive overview of the training implementation in the LTX-2 system, focusing on the `LtxvTrainer` class and its orchestration of the training process. The `LtxvTrainer` class serves as the central controller that coordinates model loading, data processing, optimization, validation, and checkpointing operations during training.

For detailed information on specific aspects of training:
- **[Training Loop Architecture](#5.4.1)**: Document the main training loop, gradient accumulation, and optimization steps. Explain the flow matching objective, `SigmaBucketTracker`, and timestep sampling.
- **[Model Loading and Initialization](#5.4.2)**: Explain how models are loaded, frozen, and prepared for training. Document the text encoder isolation pattern, component distribution between CPU and GPU, and dtype synchronization.
- **[Distributed Training](#5.4.3)**: Document Accelerate integration, DDP, FSDP, and multi-GPU training. Cover the provided accelerate config files and `torch.compile` support.
- **[Validation Sampling](#5.4.4)**: Explain validation pipeline, sample generation, and quality monitoring. Document `ValidationSampler`, distributed validation logic, rank padding, and WandB logging.
- **[Checkpoint Management](#5.4.5)**: Document checkpoint saving, ComfyUI format conversion, and retention policies. Explain `ConfigFingerprint` validation for resume compatibility and optimizer state persistence.

## LtxvTrainer Class Overview

The `LtxvTrainer` class is the primary entry point for training LTX-2 models. It encapsulates all training logic including model setup, optimization, distributed training coordination, validation sampling, and checkpoint management.

**Key Responsibilities:**

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| Configuration Management | `__init__`, `_save_config` | Load and validate training configuration |
| Model Loading | `_load_models` | Initialize transformer and embedding processor components |
| Training Setup | `_setup_accelerator`, `_collect_trainable_params`, `_prepare_models_for_training` | Configure distributed training and prepare models |
| Training Execution | `train`, `_training_step` | Execute training loop and optimization steps |
| Data Management | `_init_dataloader`, `_init_timestep_sampler` | Set up data loading and timestep sampling |
| Validation | `_sample_videos` | Generate validation samples during training |
| Checkpointing | `_save_checkpoint`, `_load_checkpoint` | Save and restore model weights |

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-132]()

## Initialization Sequence

The `LtxvTrainer` initialization follows a carefully orchestrated sequence to manage GPU memory efficiently and prepare all components for training.

### LtxvTrainer Initialization Flow

```mermaid
graph TB
    Start["LtxvTrainer.__init__()"]
    
    Config["Load Configuration<br/>self._config = trainer_config"]
    PrintConfig["print_config()<br/>Display config on main process"]
    
    Strategy["Initialize Training Strategy<br/>self._training_strategy = get_training_strategy()"]
    
    ValRunner["Initialize ValidationRunner<br/>self._validation_runner = ValidationRunner()"]
    LoadValModels["Load text encoder + VAEs<br/>Cache prompt embeddings<br/>Unload encoders"]
    
    LoadModels["_load_models()"]
    LoadTrans["Load Transformer<br/>via load_transformer()"]
    LoadEmbedProc["Load Embeddings Processor<br/>via load_embeddings_processor()"]
    Quantize["quantize_model()<br/>if quantization enabled"]
    Freeze["Freeze all models<br/>requires_grad_(False)"]
    
    SetupAccel["_setup_accelerator()"]
    InitAccel["Initialize Accelerator<br/>DDP/FSDP/mixed precision"]
    
    Trainable["_collect_trainable_params()"]
    LoRASetup["_setup_lora()<br/>if training_mode == 'lora'"]
    UnfreezeAll["unfreeze transformer<br/>if training_mode == 'full'"]
    CollectParams["Collect trainable params<br/>self._trainable_params"]
    
    LoadCkpt["_load_checkpoint()"]
    FindCkpt["Find checkpoint file"]
    LoadState["Load state dict<br/>LoRA or full"]
    
    PrepareModels["_prepare_models_for_training()"]
    EnableGradCkpt["Enable gradient checkpointing<br/>if configured"]
    WrapAccel["Wrap transformer with Accelerator<br/>DDP/FSDP"]
    
    InitState["Initialize Training State"]
    SetVars["Set _global_step = -1<br/>_sigma_tracker = SigmaBucketTracker()"]
    
    End["Trainer Ready"]
    
    Start --> Config
    Config --> PrintConfig
    PrintConfig --> Strategy
    Strategy --> ValRunner
    
    ValRunner --> LoadValModels
    LoadValModels --> LoadModels
    
    LoadModels --> LoadTrans
    LoadTrans --> LoadEmbedProc
    LoadEmbedProc --> Quantize
    Quantize --> Freeze
    
    Freeze --> SetupAccel
    SetupAccel --> InitAccel
    
    InitAccel --> Trainable
    Trainable --> LoRASetup
    Trainable --> UnfreezeAll
    LoRASetup --> CollectParams
    UnfreezeAll --> CollectParams
    
    CollectParams --> LoadCkpt
    LoadCkpt --> FindCkpt
    FindCkpt --> LoadState
    
    LoadState --> PrepareModels
    PrepareModels --> EnableGradCkpt
    EnableGradCkpt --> WrapAccel
    
    WrapAccel --> InitState
    InitState --> SetVars
    SetVars --> End
```

**Key Design Decisions:**

1.  **Validation Isolation**: The `ValidationRunner` manages its own model lifecycle, loading the text encoder and VAEs to cache validation prompts and conditioning media, then unloading them before main training begins to save VRAM [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]().
2.  **Modular Loading**: The transformer and embedding processors are loaded via specialized loaders (`load_transformer`, `load_embeddings_processor`) to handle complex architecture requirements [packages/ltx-trainer/src/ltx_trainer/trainer.py:41-44]().
3.  **Sequential Freezing**: All models are frozen by default, then specific components (like LoRA adapters) are unfrozen based on the `training_mode` [packages/ltx-trainer/src/ltx_trainer/trainer.py:122-125]().
4.  **Quantization Support**: The trainer supports block-by-block quantization via `quantize_model` to reduce peak VRAM during initialization [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-132](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:90-97]()

## Training Loop Architecture

The training loop is implemented in the `train()` method and follows a standard optimization loop with support for gradient accumulation, validation sampling, and checkpointing.

### Training Loop Flow

```mermaid
graph TB
    Start["train() method"]
    Setup["Setup Phase"]
    InitOpt["_init_optimizer()"]
    InitData["_init_dataloader()"]
    InitSampler["_init_timestep_sampler()"]
    Sync1["accelerator.wait_for_everyone()"]
    
    CreateProgress["Create TrainingProgress"]
    SetTrainMode["transformer.train()"]
    
    LoopStart["for step in range(...)"]
    
    GetBatch["Get next batch from data_iter"]
    AccumContext["accelerator.accumulate(transformer)"]
    
    TrainStep["_training_step(batch)<br/>Forward + loss"]
    Backward["accelerator.backward(loss)"]
    
    CheckOptStep{"is_optimization_step?"}
    OptStep["optimizer.step()"]
    ZeroGrad["optimizer.zero_grad()"]
    
    ValCheck{"validation.interval?"}
    ValSample["_sample_videos()"]
    
    CkptCheck{"checkpoints.interval?"}
    SaveCkpt["_save_checkpoint()"]
    
    UpdateProg["progress.update_training()"]
    LogMetrics["_log_metrics() to WandB"]
    
    LoopEnd["End step iteration"]
    
    FinalSave["_save_checkpoint() Final"]
    PushHub["push_to_hub() if enabled"]
    
    Start --> Setup
    Setup --> InitOpt
    InitOpt --> InitData
    InitData --> InitSampler
    InitSampler --> Sync1
    Sync1 --> CreateProgress
    CreateProgress --> SetTrainMode
    
    SetTrainMode --> LoopStart
    LoopStart --> GetBatch
    GetBatch --> AccumContext
    AccumContext --> TrainStep
    TrainStep --> Backward
    Backward --> CheckOptStep
    
    CheckOptStep -->|Yes| OptStep
    OptStep --> ZeroGrad
    ZeroGrad --> ValCheck
    
    CheckOptStep -->|No| ValCheck
    
    ValCheck -->|Yes| ValSample
    ValSample --> CkptCheck
    
    ValCheck -->|No| CkptCheck
    
    CkptCheck -->|Yes| SaveCkpt
    SaveCkpt --> UpdateProg
    
    CkptCheck -->|No| UpdateProg
    
    UpdateProg --> LogMetrics
    LogMetrics --> LoopEnd
    
    LoopEnd -->|Continue| GetBatch
    LoopEnd -->|Complete| FinalSave
    FinalSave --> PushHub
```

For a detailed breakdown of the logic inside the loop, including loss computation and gradient handling, see **[Training Loop Architecture](#5.4.1)**.

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-306]()

## Training Step Implementation

The `_training_step()` method implements a single forward and backward pass using the configured training strategy.

### Training Step Data Flow

```mermaid
graph TB
    Input["batch: dict<br/>from PrecomputedDataset"]
    
    PrepInputs["training_strategy.prepare_training_inputs()<br/>batch, timestep_sampler"]
    
    ModelInputs["ModelInputs object<br/>video: Modality<br/>audio: Modality"]
    
    RunConnectors["text_encoder._run_connectors()<br/>on prompt embeddings"]
    
    Forward["transformer(<br/>video=model_inputs.video,<br/>audio=model_inputs.audio,<br/>...)"]
    
    ComputeLoss["training_strategy.compute_loss()<br/>preds, model_inputs"]
    
    Loss["loss: Tensor"]
    
    Input --> PrepInputs
    PrepInputs --> ModelInputs
    ModelInputs --> RunConnectors
    RunConnectors --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Loss
```

**Training Strategy Pattern:**

The training step delegates strategy-specific logic to the `_training_strategy` object [packages/ltx-trainer/src/ltx_trainer/trainer.py:100](), which implements:
1.  `prepare_training_inputs()`: Converts raw batch data into `ModelInputs` [packages/ltx-trainer/src/ltx_trainer/trainer.py:313]().
2.  `compute_loss()`: Calculates the loss between model predictions and targets [packages/ltx-trainer/src/ltx_trainer/trainer.py:321]().

This allows supporting multiple training modes (text-to-video, audio-to-video, IC-LoRA) through a unified interface.

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:308-332]()

## Component Integration

The `LtxvTrainer` integrates multiple components from different parts of the codebase to form a complete training system.

### Component Interaction Map

```mermaid
graph TB
    subgraph "LtxvTrainer Instance"
        Trainer["LtxvTrainer"]
        Strategy["_training_strategy<br/>TrainingStrategy"]
        Sampler["_timestep_sampler<br/>TimestepSampler"]
        Sigma["_sigma_tracker<br/>SigmaBucketTracker"]
    end
    
    subgraph "Models"
        Transformer["_transformer<br/>LTXModel"]
        EmbedProc["_text_encoder<br/>EmbeddingsProcessor"]
    end
    
    subgraph "Infrastructure"
        Accel["_accelerator<br/>Accelerator"]
        Opt["_optimizer<br/>AdamW"]
        Dataset["_dataloader<br/>DataLoader"]
        ValRunner["_validation_runner<br/>ValidationRunner"]
    end
    
    Trainer --> Strategy
    Trainer --> Sampler
    Trainer --> Sigma
    Trainer --> Transformer
    Trainer --> EmbedProc
    Trainer --> Accel
    Trainer --> Opt
    Trainer --> Dataset
    Trainer --> ValRunner
    
    Strategy --> Dataset
    ValRunner --> Transformer
```

For details on how these components are distributed across hardware and initialized, see **[Model Loading and Initialization](#5.4.2)**.

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-132](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:308-332]()

## Optimizer and Scheduler Initialization

The optimizer and learning rate scheduler are initialized at the start of training. LTX-2 supports standard `AdamW` and optimized variants for memory efficiency.

**Supported Optimizers:**

| Type | Class | Memory Characteristics |
|------|-------|------------------------|
| `adamw` | `torch.optim.AdamW` | Standard FP32/BF16 optimizer state |
| `adamw8bit` | `bitsandbytes.optim.AdamW8bit` | INT8 optimizer state for reduced VRAM |

The `_init_optimizer()` method handles the creation of the optimizer based on the `OptimizationConfig` [packages/ltx-trainer/src/ltx_trainer/trainer.py:608-644]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:608-680]()

## Validation Sampling

Validation sampling generates videos (and optionally audio) during training to monitor model quality. The process is orchestrated by the `_sample_videos()` method, which uses the `ValidationRunner` to manage inference [packages/ltx-trainer/src/ltx_trainer/trainer.py:723-833]().

For details on the distributed validation logic and how sampling is performed, see **[Validation Sampling](#5.4.4)**.

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:723-833]()

## Checkpoint Management

The trainer supports saving and loading both full model checkpoints and LoRA adapter weights. It handles synchronization across distributed processes and ensures resume compatibility via `ConfigFingerprint`.

For details on saving, loading, and retention policies, see **[Checkpoint Management](#5.4.5)**.

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:850-903](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:478-514]()

---

# Page: Training Loop Architecture

# Training Loop Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document describes the main training loop implementation in the LTX-2 trainer, focusing on the iteration structure, gradient accumulation, optimization steps, and control flow within the `LtxvTrainer.train()` method. It also covers the flow matching objective, timestep sampling, and loss tracking via the `SigmaBucketTracker`.

## Training Loop Overview

The training loop in LTX-2 is implemented in the `LtxvTrainer` class [ltx-trainer/src/ltx_trainer/trainer.py:95]() and follows a gradient accumulation pattern to support large effective batch sizes while managing memory constraints. The loop integrates validation sampling, checkpoint saving, progress tracking, and optional Weights & Biases logging.

### Training Loop Execution Flow

The following diagram maps the high-level logic in `LtxvTrainer.train()` to specific code segments.

```mermaid
graph TB
    Start["LtxvTrainer.train()<br/>[ltx_trainer/trainer.py:134]"] --> Init["Initialization Phase"]
    
    subgraph "Initialization Phase"
        Init --> SetSeed["set_seed(cfg.seed)<br/>[ltx_trainer/trainer.py:156]"]
        SetSeed --> InitOpt["_init_optimizer()<br/>[ltx_trainer/trainer.py:159]"]
        InitOpt --> InitData["_init_dataloader()<br/>[ltx_trainer/trainer.py:169]"]
        InitData --> InitTimestep["_init_timestep_sampler()<br/>[ltx_trainer/trainer.py:171]"]
        InitTimestep --> Sync1["accelerator.wait_for_everyone()<br/>[ltx_trainer/trainer.py:174]"]
    end
    
    Sync1 --> SaveCfg["_save_config()<br/>[ltx_trainer/trainer.py:179]"]
    SaveCfg --> CreateProgress["Create TrainingProgress<br/>[ltx_trainer/trainer.py:198]"]
    CreateProgress --> SetTrainMode["transformer.train()<br/>[ltx_trainer/trainer.py:206]"]
    
    subgraph "Main Training Loop"
        MainLoop["for step in range(steps * grad_accum)<br/>[ltx_trainer/trainer.py:221]"]
        MainLoop --> GetBatch["Get next batch<br/>Handle StopIteration<br/>[ltx_trainer/trainer.py:223]"]
        GetBatch --> AccumCtx["with accelerator.accumulate()<br/>[ltx_trainer/trainer.py:230]"]
        
        AccumCtx --> CheckOptStep{"is_optimization_step?<br/>(step + 1) % grad_accum == 0<br/>[ltx_trainer/trainer.py:231]"}
        CheckOptStep -->|Yes| IncrStep["global_step += 1<br/>[ltx_trainer/trainer.py:233]"]
        CheckOptStep -->|No| TrainStep
        IncrStep --> TrainStep
        
        TrainStep["step_output = _training_step(batch)<br/>[ltx_trainer/trainer.py:235]"]
        TrainStep --> Backward["accelerator.backward(step_output.loss)<br/>[ltx_trainer/trainer.py:236]"]
        Backward --> GradClip{"sync_gradients and<br/>max_grad_norm > 0?<br/>[ltx_trainer/trainer.py:238]"}
        
        GradClip -->|Yes| ClipNorm["clip_grad_norm_()<br/>[ltx_trainer/trainer.py:239]"]
        GradClip -->|No| OptStep
        ClipNorm --> OptStep
        
        OptStep["optimizer.step()<br/>[ltx_trainer/trainer.py:244]"]
        OptStep --> ZeroGrad["optimizer.zero_grad()<br/>[ltx_trainer/trainer.py:245]"]
        ZeroGrad --> LRStep{"lr_scheduler exists?<br/>[ltx_trainer/trainer.py:247]"}
        
        LRStep -->|Yes| StepLR["lr_scheduler.step()<br/>[ltx_trainer/trainer.py:248]"]
        LRStep -->|No| CheckVal
        StepLR --> CheckVal
        
        CheckVal{"validation.interval<br/>and step matches?<br/>[ltx_trainer/trainer.py:251]"}
        CheckVal -->|Yes| RunVal["_sample_videos()<br/>[ltx_trainer/trainer.py:259]"]
        CheckVal -->|No| CheckCkpt
        RunVal --> CheckCkpt
        
        CheckCkpt{"checkpoints.interval<br/>and step matches?<br/>[ltx_trainer/trainer.py:269]"}
        CheckCkpt -->|Yes| SaveCkpt["_save_checkpoint()<br/>[ltx_trainer/trainer.py:275]"]
        CheckCkpt -->|No| Sync2
        SaveCkpt --> Sync2
        
        Sync2["accelerator.wait_for_everyone()<br/>[ltx_trainer/trainer.py:277]"]
        Sync2 --> UpdateProgress["progress.update_training()<br/>[ltx_trainer/trainer.py:289]"]
        UpdateProgress --> LogMetrics{"IS_MAIN_PROCESS and<br/>is_optimization_step?<br/>[ltx_trainer/trainer.py:297]"}
        
        LogMetrics -->|Yes| WandBLog["_log_metrics()<br/>[ltx_trainer/trainer.py:298]"]
        LogMetrics -->|No| MemCheck
        WandBLog --> MemCheck
        
        MemCheck{"step % MEMORY_CHECK_INTERVAL == 0?<br/>[ltx_trainer/trainer.py:323]"}
        MemCheck -->|Yes| SampleMem["Update peak_mem_during_training<br/>[ltx_trainer/trainer.py:324]"]
        MemCheck -->|No| LoopContinue
        SampleMem --> LoopContinue
        
        LoopContinue --> MainLoop
    end
    
    MainLoop --> FinalStats["Collect TrainingStats<br/>[ltx_trainer/trainer.py:328]"]
    FinalStats --> FinalCkpt["_save_checkpoint()<br/>[ltx_trainer/trainer.py:347]"]
    FinalCkpt --> HubUpload{"IS_MAIN_PROCESS and<br/>hub.push_to_hub?<br/>[ltx_trainer/trainer.py:349]"}
    HubUpload -->|Yes| PushHub["push_to_hub()<br/>[ltx_trainer/trainer.py:355]"]
    HubUpload -->|No| EndTraining
    PushHub --> EndTraining
    
    EndTraining["accelerator.end_training()<br/>[ltx_trainer/trainer.py:370]"]
    EndTraining --> Return["Return (saved_path, stats)<br/>[ltx_trainer/trainer.py:372]"]
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-372]()

## Training Step and Objective

### Data Flow Through Training Step

The `_training_step()` method encapsulates the forward pass and loss calculation. It uses the `TrainingStrategy` [ltx-trainer/src/ltx_trainer/trainer.py:100]() to prepare model inputs and compute the final loss.

```mermaid
graph LR
    Batch["batch dict"] --> Conditions["conditions dict<br/>[ltx_trainer/trainer.py:375]"]
    Batch --> Latents["latents dict<br/>[ltx_trainer/trainer.py:376]"]
    
    Conditions --> Connectors["text_encoder._run_connectors()<br/>[ltx_trainer/trainer.py:382]"]
    Connectors --> VideoEmb["video_prompt_embeds<br/>[ltx_trainer/trainer.py:385]"]
    Connectors --> AudioEmb["audio_prompt_embeds<br/>[ltx_trainer/trainer.py:386]"]
    Connectors --> AttnMask["prompt_attention_mask<br/>[ltx_trainer/trainer.py:387]"]
    
    VideoEmb --> PrepInputs
    AudioEmb --> PrepInputs
    AttnMask --> PrepInputs
    Latents --> PrepInputs
    
    PrepInputs["training_strategy.prepare_training_inputs()<br/>[ltx_trainer/trainer.py:390]"]
    PrepInputs --> ModelInputs["ModelInputs object"]
    
    ModelInputs --> Forward["transformer(video, audio, perturbations)<br/>[ltx_trainer/trainer.py:393]"]
    Forward --> Preds["Predictions"]
    
    Preds --> ComputeLoss["training_strategy.compute_loss()<br/>[ltx_trainer/trainer.py:400]"]
    ComputeLoss --> Loss["loss Tensor<br/>[ltx_trainer/trainer.py:402]"]
    
    Loss --> StepOutput["TrainingStepOutput<br/>[ltx_trainer/trainer.py:403]"]
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:374-403]()

### Flow Matching Objective

LTX-2 utilizes a flow matching objective. During `prepare_training_inputs`, noise is added to the latents based on sampled timesteps (sigmas). The model is trained to predict the velocity (vector field) that transforms noise into data.

The `TrainingStepOutput` specifically detaches the `sigma` tensor from the computational graph to ensure it is only used for tracking and logging, not for gradient computation [ltx-trainer/src/ltx_trainer/trainer.py:405]():

```python
return TrainingStepOutput(
    loss=loss,
    sigma=model_inputs.video.timesteps.detach(),
)
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:87-93](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:405]()

### Timestep Sampling

Timesteps are sampled according to the strategy defined in the configuration. The trainer initializes a sampler from the `SAMPLERS` registry [ltx-trainer/src/ltx_trainer/trainer.py:51]():

```python
def _init_timestep_sampler(self) -> None:
    sampler_cls = SAMPLERS[self._config.optimization.timestep_sampler]
    self._timestep_sampler = sampler_cls()
```

The sampler is then used by the training strategy to select sigmas for each batch element during input preparation.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:533-535](), [packages/ltx-trainer/src/ltx_trainer/timestep_samplers.py]()

## Loss Tracking and Bucketing

### SigmaBucketTracker

To provide granular insights into model performance across different noise levels, the trainer uses `SigmaBucketTracker` [ltx-trainer/src/ltx_trainer/trainer.py:50](). This class partitions the sigma range `[0, 1]` into buckets (defaulting to four equal-width buckets: `0.0-0.25`, `0.25-0.5`, `0.5-0.75`, `0.75-1.0`).

| Feature | Description |
|---------|-------------|
| **Update** | Receives per-element sigmas and losses, calculates mean loss per bucket [ltx-trainer/src/ltx_trainer/sigma_tracker.py:41-53](). |
| **Bucketing** | Uses `bisect_right` to efficiently map sigma values to discrete intervals [ltx-trainer/src/ltx_trainer/sigma_tracker.py:36-39](). |
| **Metrics** | Provides a dictionary of bucketed losses for logging to W&B [ltx-trainer/src/ltx_trainer/sigma_tracker.py:55-59](). |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/sigma_tracker.py:10-59]()

### Metric Logging

During the optimization step, the `SigmaBucketTracker` is updated with the results from the training step:

```python
self._sigma_tracker.update(
    sigmas=step_output.sigma.tolist(),
    losses=step_output.loss.tolist(),
)
```

These metrics are then combined with standard training metrics and logged to Weights & Biases via `_log_metrics` [ltx-trainer/src/ltx_trainer/trainer.py:298]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:298-305]()

## Gradient Accumulation and Optimization

### Effective Batch Size

The trainer supports gradient accumulation to achieve large effective batch sizes. The logic for determining an optimization step is [ltx-trainer/src/ltx_trainer/trainer.py:231]():

```python
is_optimization_step = (step + 1) % cfg.optimization.gradient_accumulation_steps == 0
```

The global batch size reported in statistics is calculated as:
`cfg.optimization.batch_size * self._accelerator.num_processes` [ltx-trainer/src/ltx_trainer/trainer.py:344]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:231-233](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:344]()

### Optimization Sequence

When `is_optimization_step` is true, the following sequence occurs:
1. **Gradient Clipping**: If `max_grad_norm > 0`, gradients are clipped across all trainable parameters using `accelerator.clip_grad_norm_` [ltx-trainer/src/ltx_trainer/trainer.py:238-242]().
2. **Optimizer Step**: Weights are updated using the configured optimizer (e.g., `AdamW`) [ltx-trainer/src/ltx_trainer/trainer.py:244]().
3. **Gradient Zeroing**: `optimizer.zero_grad()` clears the accumulated gradients [ltx-trainer/src/ltx_trainer/trainer.py:245]().
4. **Scheduler Step**: If an LR scheduler is present, it updates the learning rate [ltx-trainer/src/ltx_trainer/trainer.py:248]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:238-248]()

## Memory Management

### Peak Memory Tracking

The trainer monitors GPU memory every `MEMORY_CHECK_INTERVAL` (200 steps) [ltx-trainer/src/ltx_trainer/trainer.py:73]():

```python
if step % MEMORY_CHECK_INTERVAL == 0:
    current_mem = get_gpu_memory_gb(device)
    peak_mem_during_training = max(peak_mem_during_training, current_mem)
```

This ensures that memory spikes are captured and reported in the final `TrainingStats` [ltx-trainer/src/ltx_trainer/trainer.py:323-325]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:73](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:323-325]()

### Memory Cleanup

The trainer utilizes `free_gpu_memory` [ltx-trainer/src/ltx_trainer/trainer.py:39]() to explicitly clear the cache and collect garbage, which is particularly useful during transitions between training and validation or when handling OOM errors.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py]()

---

# Page: Model Loading and Initialization

# Model Loading and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/model_loader.py](packages/ltx-trainer/src/ltx_trainer/model_loader.py)

</details>



This page documents the model loading and initialization system within the `LtxvTrainer` class. It covers how the transformer, VAE, text encoder, embeddings processor, and other model components are loaded from checkpoints, frozen/unfrozen based on training mode, and prepared for distributed training with Accelerate.

For information about the training loop itself, see [Training Loop Architecture](5.4.1). For distributed training configuration, see [Distributed Training](5.4.3). For checkpoint saving, see [Checkpoint Management](5.4.5).

## Overview

Model initialization in `LtxvTrainer` follows a multi-stage pipeline executed during trainer construction [packages/ltx-trainer/src/ltx_trainer/trainer.py:94-113](). The process separates text encoding (which is only needed for validation prompt caching) from the main model components (transformer, VAE, etc.) to minimize GPU memory usage during training.

### Initialization Sequence

```mermaid
graph TB
    Init["LtxvTrainer.__init__()"]
    
    Init --> S1["1. ValidationRunner Initialization"]
    S1 --> S1a["Load Gemma text encoder to GPU"]
    S1 --> S1b["Load VAE for conditioning media"]
    S1 --> S1c["Cache validation prompt embeddings"]
    S1 --> S1d["Unload encoders from GPU"]
    
    Init --> S2["2. _load_models()"]
    S2 --> S2a["Load LTX transformer to CPU"]
    S2 --> S2b["Load Video VAE decoder to CPU"]
    S2 --> S2c["Load Audio VAE + Vocoder to CPU"]
    S2 --> S2d["Apply quantization (if LoRA)"]
    S2 --> S2e["Freeze all model parameters"]
    
    Init --> S3["3. _setup_accelerator()"]
    S3 --> S3a["Create Accelerator instance"]
    S3 --> S3b["Configure distributed settings"]
    
    Init --> S4["4. _collect_trainable_params()"]
    S4 --> S4a["LoRA: _setup_lora() via PEFT"]
    S4 --> S4b["Full: Unfreeze transformer"]
    S4a --> S4c["Collect trainable params list"]
    S4b --> S4c
    
    Init --> S5["5. _load_checkpoint()"]
    S5 --> S5a["Find checkpoint file"]
    S5 --> S5b["Load LoRA or full weights"]
    
    Init --> S6["6. _prepare_models_for_training()"]
    S6 --> S6a["FSDP+LoRA: cast to FP32"]
    S6 --> S6b["Enable gradient checkpointing"]
    S6 --> S6c["Move frozen models to CPU"]
    S6 --> S6d["Wrap transformer with Accelerate"]
    
    S6 --> Ready["Ready for Training"]
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:94-113]()

---

## Text Encoder Isolation Pattern

The text encoder loading process is separated from other model loading to enable efficient memory management. The `GemmaTextEncoder` is only needed to compute embeddings for validation prompts during initialization, after which it is unloaded to reclaim VRAM for the main transformer [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103]().

### Loading and Caching Process

The `ValidationRunner` manages the text encoder lifecycle:

1. **Load Gemma Text Encoder**: Loads the Gemma LLM backbone to GPU. It supports 8-bit quantization via `bitsandbytes` to reduce memory footprint [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:26-84]().
2. **Load Embeddings Processor**: Loads the feature extractor and embedding connectors [packages/ltx-trainer/src/ltx_trainer/model_loader.py:216-241](). The loader handles both legacy monoliths and LTX-2.5 split packs by resolving weight paths via `embedding_weight_paths` [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-116]().
3. **Cache Validation Embeddings**: Computes and caches embeddings for prompts defined in the configuration [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103]().
4. **Unload Encoders**: Once caching is complete, the `ValidationRunner` unloads the encoders from the GPU [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-97]().

```mermaid
graph LR
    subgraph "Phase 1: ValidationRunner Setup"
        Gemma["GemmaTextEncoder<br/>(8-bit optional)"]
        EmbedProc["EmbeddingsProcessor<br/>(connectors)"]
    end
    
    subgraph "Phase 2: Cache & Purge"
        Encode["text_encoder.encode()"]
        Encode --> Cache["Cached Embeddings<br/>(CPU)"]
        Cache --> Unload["Unload Gemma<br/>from GPU"]
    end
    
    Gemma --> Encode
    EmbedProc --> Encode
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-103](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:26-84](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-116](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:216-241]()

---

## Core Model Components Loading

The `_load_models()` method loads all LTX-2 model components except the text encoder [packages/ltx-trainer/src/ltx_trainer/trainer.py:406-467](). Components are initially loaded to CPU to minimize GPU memory usage during initialization.

### Component Loading Logic

The trainer utilizes `load_model` from `model_loader.py` to instantiate components via the `SingleGPUModelBuilder` [packages/ltx-trainer/src/ltx_trainer/model_loader.py:244-307](). It handles split checkpoint packs by explicitly resolving component paths for the Video VAE [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-88]() and Audio VAE [packages/ltx-trainer/src/ltx_trainer/model_loader.py:90-93]().

| Component | Class | Purpose |
|-----------|-------|---------|
| **Transformer** | `LTXModel` | Main diffusion model being trained [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-159]() |
| **Video VAE** | `VideoDecoder` | Decoding latents for validation [packages/ltx-trainer/src/ltx_trainer/model_loader.py:98-118]() |
| **Audio VAE** | `AudioDecoder` | Decoding audio latents for validation [packages/ltx-trainer/src/ltx_trainer/model_loader.py:144-164]() |
| **Vocoder** | `Vocoder` | Converting audio latents to waveforms [packages/ltx-trainer/src/ltx_trainer/model_loader.py:167-187]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:406-467](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:85-93](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:244-307]()

### Dtype and Quantization Handling

The transformer dtype is determined by the training mode:
- **LoRA Mode**: Typically `torch.bfloat16` [packages/ltx-trainer/src/ltx_trainer/trainer.py:441]().
- **Full Training Mode**: `torch.float32` [packages/ltx-trainer/src/ltx_trainer/trainer.py:443]().

If `config.acceleration.quantization` is enabled, the model is quantized using `quantize_model()`. Note that quantization is only compatible with LoRA training [packages/ltx-trainer/src/ltx_trainer/trainer.py:449-456]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:441-456](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:11-29]()

---

## Training Mode Initialization

The `_collect_trainable_params()` method determines which parameters are optimized based on the `training_mode` [packages/ltx-trainer/src/ltx_trainer/trainer.py:468-485]().

### LoRA Setup

When `training_mode == "lora"`, the trainer invokes `_setup_lora()`, which utilizes the PEFT library's `get_peft_model` to wrap the `LTXModel` [packages/ltx-trainer/src/ltx_trainer/trainer.py:487-500]().

```python
lora_config = LoraConfig(
    r=self._config.lora.rank,
    lora_alpha=self._config.lora.alpha,
    target_modules=self._config.lora.target_modules,
    lora_dropout=self._config.lora.dropout,
    init_lora_weights=True,
)
self._transformer = get_peft_model(self._transformer, lora_config)
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:487-500](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:468-485]()

---

## Preparation for Distributed Training

The `_prepare_models_for_training()` method performs final synchronization and device placement [packages/ltx-trainer/src/ltx_trainer/trainer.py:539-571]().

### FSDP and Dtype Synchronization

Fully Sharded Data Parallel (FSDP) requires uniform dtypes across all parameters in a sharded module. In LoRA mode, where base weights are BF16 and LoRA weights are FP32, the trainer casts the entire transformer to FP32 when FSDP is detected to ensure compatibility [packages/ltx-trainer/src/ltx_trainer/trainer.py:546-549]().

### Gradient Checkpointing and Offloading

1. **Gradient Checkpointing**: Enabled on the base model to reduce VRAM consumption during the backward pass [packages/ltx-trainer/src/ltx_trainer/trainer.py:552-557]().
2. **Component Distribution**: Frozen components (VAE, Audio, Vocoder) are moved to the target device (or kept on CPU depending on configuration) while the trainable transformer is prepared via `accelerator.prepare()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:559-568]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:539-571]()

---

## Model Loading Architecture

This diagram maps the high-level system components to the specific classes and functions used during loading and initialization.

```mermaid
classDiagram
    class SingleGPUModelBuilder {
        +build(device, dtype)
    }
    class LtxvTrainer {
        -_transformer: LTXModel
        -_vae_decoder: VideoDecoder
        -_embeddings_processor: EmbeddingsProcessor
        +_load_models()
        +_setup_lora()
        +_prepare_models_for_training()
    }
    class ModelLoader {
        +load_transformer()
        +load_video_vae_decoder()
        +load_text_encoder()
        +load_model()
        +embedding_weight_paths()
    }
    class Gemma8Bit {
        +load_8bit_gemma()
    }
    
    LtxvTrainer --> ModelLoader : "calls"
    LtxvTrainer --> Gemma8Bit : "calls for 8-bit text encoder"
    ModelLoader --> SingleGPUModelBuilder : "uses"
    SingleGPUModelBuilder --> LTXModel : "instantiates"
    SingleGPUModelBuilder --> VideoDecoder : "instantiates"
    LtxvTrainer --> EmbeddingsProcessor : "manages connectors"
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:94-113](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:145-159](), [packages/ltx-trainer/src/ltx_trainer/model_loader.py:95-116](), [packages/ltx-trainer/src/ltx_trainer/gemma_8bit.py:26-84]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page documents the distributed training infrastructure in the `ltx-trainer` package, which enables training LTX-2 models across multiple GPUs using the HuggingFace Accelerate library. For information about model loading and initialization, see [Model Loading and Initialization](#5.4.2). For information about the main training loop, see [Training Loop Architecture](#5.4.1). For memory optimization strategies, see [Memory Optimization](#5.6).

## Overview

The LTX-Trainer supports multi-GPU training through the **Accelerate** library, which provides a unified interface for both **DistributedDataParallel (DDP)** and **FullyShardedDataParallel (FSDP)** strategies. The distributed configuration is entirely controlled through Accelerate's configuration system (`accelerate config` / `accelerate launch`), with the trainer automatically adapting to the detected distributed type [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-716]().

**Key Features:**
- Automatic detection of distributed mode (DDP/FSDP) via Accelerate [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-716]().
- Process synchronization for collective operations [packages/ltx-trainer/src/ltx_trainer/trainer.py:174]().
- FSDP-specific handling for LoRA training with dtype casting [packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536]().
- Distributed-aware validation sampling [packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215]().
- Collective checkpoint saving with process coordination [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:108-128](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:174](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-716](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]()

## Accelerator Initialization

The `Accelerator` is initialized in the `_setup_accelerator` method and serves as the central coordinator for all distributed operations [packages/ltx-trainer/src/ltx_trainer/trainer.py:697](). All distributed setup (number of processes, distributed type, device placement) is controlled by the user's Accelerate configuration, not by trainer parameters.

### Accelerator Configuration

The `Accelerator` is initialized with parameters from `LtxTrainerConfig`, delegating strategy configuration to the Accelerate config file:

```python
self._accelerator = Accelerator(
    mixed_precision=self._config.acceleration.mixed_precision_mode,
    gradient_accumulation_steps=self._config.optimization.gradient_accumulation_steps,
    kwargs_handlers=[DistributedDataParallelKwargs(find_unused_parameters=False)],
)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:702-705]()

**Configuration Parameters:**
| Parameter | Source | Purpose |
|-----------|--------|---------|
| `mixed_precision` | `acceleration.mixed_precision_mode` | Controls FP16/BF16/FP8 training |
| `gradient_accumulation_steps` | `optimization.gradient_accumulation_steps` | Simulates larger batch sizes |
| `distributed_type` | Accelerate config | DDP/FSDP/Multi-GPU/TPU |
| `num_processes` | Accelerate config | Number of processes/GPUs |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:697-705]()

### Distribution Type Detection

After initialization, the `LtxvTrainer` detects the distributed type and logs configuration details:

```python
if self._accelerator.num_processes > 1:
    logger.info(
        f"{self._accelerator.distributed_type.value} distributed training enabled "
        f"with {self._accelerator.num_processes} processes"
    )
    
    local_batch = self._config.optimization.batch_size
    global_batch = self._config.optimization.batch_size * self._accelerator.num_processes
    logger.info(f"Local batch size: {local_batch}, global batch size: {global_batch}")
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:707-715]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:707-715]()

## Distribution Strategies

The trainer supports two primary distributed training strategies, each with different model sharding approaches and memory characteristics.

### DistributedDataParallel (DDP)

DDP replicates the entire model on each GPU and synchronizes gradients across processes during the backward pass.

**Characteristics:**
- **Memory:** Each GPU holds a full model replica.
- **Communication:** Gradient all-reduce after backward pass.
- **Best For:** Models that fit in single-GPU memory, maximizing throughput.

**Code to System Mapping: DDP Logic**
```mermaid
graph LR
    subgraph "GPU_0_Process"
        M0["LtxvTrainer._transformer"]
        B0["DataLoader Batch 0"]
        L0["LtxvTrainer._training_step() Loss"]
        G0["Gradients"]
    end
    
    subgraph "GPU_1_Process"
        M1["LtxvTrainer._transformer"]
        B1["DataLoader Batch 1"]
        L1["LtxvTrainer._training_step() Loss"]
        G1["Gradients"]
    end
    
    AllReduce["DistributedDataParallel<br/>Gradient All-Reduce"]
    
    subgraph "Optimizer_Step"
        O0["LtxvTrainer._optimizer.step()"]
    end
    
    B0 --> M0
    M0 --> L0
    L0 --> G0
    
    B1 --> M1
    M1 --> L1
    L1 --> G1
    
    G0 --> AllReduce
    G1 --> AllReduce
    
    AllReduce --> O0
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:702-705]()

### FullyShardedDataParallel (FSDP)

FSDP shards model parameters, gradients, and optimizer states across GPUs, enabling training of models larger than single-GPU memory.

**Characteristics:**
- **Memory:** Parameters sharded across GPUs.
- **Communication:** All-gather before forward/backward, reduce-scatter after backward.
- **Best For:** Models too large for single-GPU memory.

**Code to System Mapping: FSDP Logic**
```mermaid
graph TB
    subgraph "GPU_0_Memory"
        S0["LtxvTrainer._transformer Shard 0"]
    end
    
    subgraph "GPU_1_Memory"
        S1["LtxvTrainer._transformer Shard 1"]
    end
    
    AllGather["FSDP All-Gather"]
    
    subgraph "GPU_0_Compute"
        F0["LtxvTrainer._training_step() Forward"]
        B0["LtxvTrainer._training_step() Backward"]
    end
    
    subgraph "GPU_1_Compute"
        F1["LtxvTrainer._training_step() Forward"]
        B1["LtxvTrainer._training_step() Backward"]
    end
    
    ReduceScatter["FSDP Reduce-Scatter"]
    
    subgraph "GPU_0_Update"
        G0["Gradient Shard 0"]
        O0["LtxvTrainer._optimizer.step()"]
    end
    
    S0 --> AllGather
    S1 --> AllGather
    
    AllGather --> F0
    AllGather --> F1
    
    F0 --> B0
    F1 --> B1
    
    B0 --> ReduceScatter
    B1 --> ReduceScatter
    
    ReduceScatter --> G0
    G0 --> O0
    O0 --> S0
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:868]()

## Process Synchronization

The trainer uses process synchronization barriers to coordinate operations across distributed processes, preventing race conditions and ensuring consistent state.

### Synchronization Points

```mermaid
graph TB
    Init["LtxvTrainer.__init__"]
    
    SyncInit["accelerator.wait_for_everyone()<br/>Post-Initialization"]
    
    TrainLoop["LtxvTrainer.train() Loop"]
    
    SyncValidation["accelerator.wait_for_everyone()<br/>After ValidationRunner"]
    
    SyncCheckpoint["accelerator.wait_for_everyone()<br/>After _save_checkpoint()"]
    
    SyncCallback["accelerator.wait_for_everyone()<br/>After step_callback"]
    
    EndTrain["accelerator.end_training()<br/>Final Cleanup"]
    
    Init --> SyncInit
    SyncInit --> TrainLoop
    
    TrainLoop --> SyncValidation
    SyncValidation --> SyncCheckpoint
    SyncCheckpoint --> SyncCallback
    SyncCallback --> TrainLoop
    
    TrainLoop --> EndTrain
```

**Key Synchronization Operations:**

| Location | Purpose |
|----------|---------|
| After initialization | Ensure all processes have loaded models and initialized dataloaders [packages/ltx-trainer/src/ltx_trainer/trainer.py:174]() |
| After validation | Prevent FSDP state corruption or hangs [packages/ltx-trainer/src/ltx_trainer/trainer.py:226]() |
| After checkpoint save | Ensure collective gathering operation completes [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]() |
| After step callback | Synchronize external integrations or logging [packages/ltx-trainer/src/ltx_trainer/trainer.py:232]() |
| Training end | Clean shutdown of distributed resources [packages/ltx-trainer/src/ltx_trainer/trainer.py:319]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:174](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:226](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:232](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:319](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:877]()

### Main Process Detection

Many operations (logging, checkpointing, validation) should only execute on the main process to avoid duplication:

```python
IS_MAIN_PROCESS = os.environ.get("LOCAL_RANK", "0") == "0"
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:65]()

This global flag is checked throughout the trainer:

- **Progress bars disabled** for non-main processes [packages/ltx-trainer/src/ltx_trainer/trainer.py:66-69]().
- **Validation sampling** restricted to main process in DDP mode [packages/ltx-trainer/src/ltx_trainer/trainer.py:212]().
- **Checkpoint file I/O** restricted to main process [packages/ltx-trainer/src/ltx_trainer/trainer.py:880]().
- **W&B logging** restricted to main process [packages/ltx-trainer/src/ltx_trainer/trainer.py:944]().
- **Configuration saving** restricted to main process [packages/ltx-trainer/src/ltx_trainer/trainer.py:933]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:65](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:66-69](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:212](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:880](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:933](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:944]()

## FSDP-Specific Considerations

FSDP requires special handling in several areas due to its parameter sharding mechanism and strict dtype requirements.

### Dtype Casting for LoRA

FSDP requires uniform dtype across all parameters within wrapped modules. In LoRA mode, PEFT creates LoRA parameters in FP32 while the base model remains in BF16, causing dtype mismatches. The trainer resolves this by casting the entire model to FP32 when using FSDP + LoRA:

```python
if self._accelerator.distributed_type == DistributedType.FSDP and self._config.model.training_mode == "lora":
    logger.debug("FSDP: casting transformer to FP32 for uniform dtype")
    self._transformer = self._transformer.to(dtype=torch.float32)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:531-536]()

### Validation in FSDP

FSDP requires all processes to participate in validation sampling to maintain model state consistency across the shard group. In contrast, DDP allows only the main process to perform validation:

```python
if self._accelerator.distributed_type == DistributedType.FSDP:
    # FSDP: All processes must participate in validation
    sampled_videos_paths = self._sample_videos(progress)
    if IS_MAIN_PROCESS and sampled_videos_paths and self._config.wandb.log_validation_videos:
        self._log_validation_samples(sampled_videos_paths, cfg.validation.prompts)
# DDP: Only main process runs validation
elif IS_MAIN_PROCESS:
    sampled_videos_paths = self._sample_videos(progress)
    if sampled_videos_paths and self._config.wandb.log_validation_videos:
        self._log_validation_samples(sampled_videos_paths, cfg.validation.prompts)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:206-215]()

### torch.compile Compatibility

The trainer detects and logs when `torch.compile` is enabled via Accelerate's dynamo plugin, with special warnings for FSDP:

```python
is_compile_enabled = (
    hasattr(self._accelerator.state, "dynamo_plugin") 
    and self._accelerator.state.dynamo_plugin.backend != "NO"
)
if is_compile_enabled:
    plugin = self._accelerator.state.dynamo_plugin
    logger.info(f"torch.compile enabled via Accelerate: backend={plugin.backend}, mode={plugin.mode}")
    
    if self._accelerator.distributed_type == DistributedType.FSDP:
        logger.warning(
            "FSDP + torch.compile is experimental and may hang on the first training iteration."
        )
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:718-729]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:718-729]()

## Checkpoint Management

Checkpoint saving in distributed training requires collective operations to gather model parameters from all processes.

### State Dictionary Collection

The `accelerator.get_state_dict()` method is a collective operation that all processes must participate in to reconstruct the full model state [packages/ltx-trainer/src/ltx_trainer/trainer.py:878]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:865-918](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:878]()

### LoRA State Extraction

For LoRA training, checkpoint saving extracts only adapter weights using `get_peft_model_state_dict()`. In FSDP mode, the full state dict must be passed to the extraction utility since model parameters aren't directly accessible [packages/ltx-trainer/src/ltx_trainer/trainer.py:889-891]().

```python
if is_lora:
    unwrapped = self._accelerator.unwrap_model(self._transformer, keep_torch_compile=False)
    # For FSDP, pass full_state_dict since model params aren't directly accessible
    state_dict = get_peft_model_state_dict(unwrapped, state_dict=full_state_dict if is_fsdp else None)
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:889-891]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:889-891]()

## Seed Synchronization

The trainer ensures deterministic training across processes by setting the same seed for all processes using `accelerate.utils.set_seed`:

```python
set_seed(cfg.seed)
logger.debug(f"Process {self._accelerator.process_index} using seed: {cfg.seed}")
```
[packages/ltx-trainer/src/ltx_trainer/trainer.py:156-157]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:156-157]()

---

# Page: Validation Sampling

# Validation Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/src/ltx_trainer/validation_runner.py](packages/ltx-trainer/src/ltx_trainer/validation_runner.py)

</details>



## Purpose and Scope

Validation sampling is the process of generating sample videos or images during training to monitor model quality and detect training issues early. This page documents the validation system implemented in the `LtxvTrainer` class, which periodically generates outputs from validation prompts and optionally logs them to Weights & Biases.

The system utilizes the `ValidationRunner` class, which bridges the `ltx-trainer` configuration with the `ltx-core` inference components (schedulers, guiders, and patchifiers).

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:1-122]()

---

## Validation Architecture Overview

The validation system is designed to minimize memory overhead and maximize efficiency by pre-caching text embeddings and carefully managing GPU resources.

```mermaid
graph TB
    subgraph "Initialization Phase"
        InitRunner["ValidationRunner Initialization<br/>[validation_runner.py:150-186]"]
        LoadGemma["load_text_encoder()<br/>[validation_runner.py:154-157]"]
        ComputeEmbeds["_cache_prompts()<br/>Compute embeddings for all prompts<br/>[validation_runner.py:302-358]"]
        CacheEmbeds["Cache to CPU as<br/>CachedPromptEmbeddings"]
        UnloadGemma["Unload Gemma model<br/>[validation_runner.py:186]"]
    end
    
    subgraph "Training Loop"
        TrainStep["Training Step<br/>[trainer.py:119-200]"]
        CheckInterval{"Global step %<br/>validation.interval == 0?"}
        TriggerVal["Trigger Validation"]
    end
    
    subgraph "Validation Execution"
        RunVal["ValidationRunner.run()<br/>[validation_runner.py:448-525]"]
        FreeMemory["free_gpu_memory_context()<br/>[validation_runner.py:465]"]
        GenerateLoop["For each validation prompt:<br/>Generate video/image<br/>[validation_runner.py:488-511]"]
        SaveOutputs["Save to samples/ directory<br/>[validation_runner.py:513-523]"]
        LogWandB["Log to WandB<br/>(if enabled)"]
    end
    
    subgraph "Distributed Behavior"
        CheckDist{"Distributed<br/>type?"}
        FSDP["FSDP:<br/>All processes participate"]
        DDP["DDP:<br/>Main process only"]
    end
    
    InitRunner --> LoadGemma
    LoadGemma --> ComputeEmbeds
    ComputeEmbeds --> CacheEmbeds
    CacheEmbeds --> UnloadGemma
    
    TrainStep --> CheckInterval
    CheckInterval -->|Yes| TriggerVal
    CheckInterval -->|No| TrainStep
    
    TriggerVal --> CheckDist
    CheckDist --> FSDP
    CheckDist --> DDP
    FSDP --> RunVal
    DDP --> RunVal
    
    RunVal --> FreeMemory
    FreeMemory --> GenerateLoop
    GenerateLoop --> SaveOutputs
    SaveOutputs --> LogWandB
    LogWandB --> TrainStep
    
    UnloadGemma -.->|"Cached embeddings<br/>used during validation"| GenerateLoop
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:98-103](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:150-186](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:194-200]()

---

## Validation Trigger Points

Validation sampling occurs at three specific points during training:

| Trigger Point | Condition | Configuration | Code Reference |
|--------------|-----------|---------------|----------------|
| **Initial Validation** | Before training starts (step 0) | `validation.skip_initial_validation == False` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:191-193]() |
| **Periodic Validation** | During training loop | `global_step % validation.interval == 0` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:194-200]() |
| **Final Validation** | After training completes | Implicit (checkpoint saved) | [packages/ltx-trainer/src/ltx_trainer/trainer.py:281-289]() |

The validation interval is checked after each optimization step (accounting for gradient accumulation):

```python
if (
    cfg.validation.interval
    and self._global_step > 0
    and self._global_step % cfg.validation.interval == 0
    and is_optimization_step
):
    # Run validation
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:194-200]()

---

## Text Embedding and Media Caching Strategy

To avoid keeping large models loaded during training, the `ValidationRunner` pre-computes and caches both text embeddings and conditioning media during initialization.

### Cached Data Structures

| Structure | Code Entity | Description |
|-----------|-------------|-------------|
| **Prompt Embeddings** | `CachedPromptEmbeddings` | Stores video/audio context for positive and negative prompts. [validation_runner.py:108-115]() |
| **Condition Media** | `CachedConditionMedia` | Stores pre-encoded latents and masks for I2V/V2V conditions. [validation_runner.py:118-124]() |
| **Sample Media** | `CachedSampleMedia` | Map of condition indices to their cached media for a specific sample. [validation_runner.py:127-133]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:108-133](), [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:302-446]()

---

## ValidationRunner Implementation

The `ValidationRunner` class provides the interface for generating samples during training, utilizing `ltx-core` components such as `VideoLatentTools`, `AudioLatentTools`, and `LTX2Scheduler`.

### Code Entity Space: ValidationRunner Logic

```mermaid
graph TD
    subgraph "ValidationRunner [validation_runner.py:140]"
        Init["__init__()<br/>Loads encoders and caches media"]
        Run["run(transformer, step, ...)<br/>Main entry point"]
        
        subgraph "Internal Pipeline"
            PrepLatents["Prepare LatentState<br/>(Noise + Conditioning)"]
            GetSched["LTX2Scheduler<br/>(Timestep schedule)"]
            GetGuider["MultiModalGuider<br/>(Guidance logic)"]
            Loop["Denoising Loop<br/>EulerDiffusionStep"]
            Decode["Video/Audio Decoding<br/>(Tiled if configured)"]
        end
    end
    
    Run --> PrepLatents
    PrepLatents --> GetSched
    GetSched --> GetGuider
    GetGuider --> Loop
    Loop --> Decode
```

### Generation Parameters

The validation configuration (defined in `ValidationConfig`) specifies all parameters for generation runs, including Spatio-Temporal Guidance (STG) and tiled decoding settings.

| Parameter | Code Entity / Type | Description |
|-----------|--------------------|-------------|
| `prompts` | `list[str]` | Text prompts for generation |
| `video_dims` | `(H, W, F)` | `height`, `width`, `num_frames` [validation_runner.py:489-491]() |
| `stg_scale` | `float` | STG strength (recommended: 1.0) [validation_runner.py:497]() |
| `stg_mode` | `Literal["stg_av", "stg_v"]` | Guidance mode for audio/video [validation_runner.py:498]() |
| `tiled_decoding` | `bool` | Whether to use memory-efficient VAE decoding [validation_runner.py:509]() |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:448-525](), [packages/ltx-trainer/src/ltx_trainer/config.py:182-205]()

---

## Memory Management During Validation

Validation sampling is wrapped with aggressive memory management to reclaim GPU resources before and after generation.

### Tiled Decoding
To handle high-resolution validation samples on limited VRAM, `ValidationRunner` supports tiled decoding through the VAE. The tiling configuration is derived from the VAE config using `diffvae_tiling_geometry_from_vae_config` [validation_runner.py:648-651]().

### Resource Cleanup
The `ValidationRunner` uses the `free_gpu_memory_context` to clear the cache before generation and ensure models are moved back to CPU afterwards:

| Function | Location | Purpose |
|----------|----------|---------|
| `free_gpu_memory_context` | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:14]() | Context manager that clears CUDA cache and manages model device placement. |
| `optimizer.zero_grad(set_to_none=True)` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:733]() | Releases gradient buffer memory before validation |

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:465-474](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-734]()

---

## Distributed Training Behavior

Validation execution differs between DDP (DistributedDataParallel) and FSDP (FullyShardedDataParallel) modes to handle parameter sharding.

### Rank Padding and Synchronization
In distributed environments, if the number of validation prompts is not divisible by the number of processes, the system handles padding to ensure all processes remain synchronized during collective communication required by FSDP.

```python
# Pad samples so every rank has the same count for synchronization
num_ranks = accelerator.num_processes
samples_per_rank = (len(self._config.samples) + num_ranks - 1) // num_ranks
padded_samples = self._config.samples + [None] * (samples_per_rank * num_ranks - len(self._config.samples))
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:476-486](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:191-200]()

---

## Output Management and Logging

### Saving Logic
Generated samples are saved locally in the `samples/` directory within the training output folder. The system automatically selects the format based on the frame count:
- **Videos:** Saved as `.mp4` using `save_video` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:522]().
- **Images:** Saved as `.png` using `save_image` [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:519]() if `num_frames == 1`.

### WandB Integration
If configured, the trainer logs these samples to Weights & Biases using `_log_validation_samples`. It wraps paths in `wandb.Video` or `wandb.Image` objects with the original prompt as the caption.

```python
def _log_validation_samples(self, sample_paths: list[Path], prompts: list[str]) -> None:
    # ... logic to log media_cls(str(path), caption=prompt) ...
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/validation_runner.py:513-523](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:948-958]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page documents the checkpoint management system in the LTX-2 trainer, covering how model weights are saved, loaded, and cleaned up during training. It also details the training state persistence mechanism, which includes optimizer states, RNG states, and configuration validation for reliable resuming.

## Purpose and Scope

The checkpoint management system handles:
- Periodic saving of model weights during training.
- Loading pretrained or partially trained weights to resume training.
- Automatic cleanup of old checkpoints to manage disk space.
- Format conversion for compatibility with inference pipelines and ComfyUI.
- DDP/FSDP-compatible state dictionary extraction.
- **Training State Persistence**: Saving and restoring optimizer states, learning rate scheduler states, and RNG states to ensure bit-perfect reproducibility when resuming.
- **ConfigFingerprint Validation**: Ensuring that resumed training runs use compatible hyperparameters (optimizer type, LoRA rank, etc.).

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:478-914](), [packages/ltx-trainer/src/ltx_trainer/training_state.py:23-53]()

## Checkpoint Saving Process

### When Checkpoints Are Saved

Checkpoints are saved at two points during training:

1. **Periodic Checkpoints**: Saved at regular intervals during training, controlled by `checkpoints.interval` configuration [packages/ltx-trainer/src/ltx_trainer/trainer.py:202-209]().
2. **Final Checkpoint**: Always saved at the end of training [packages/ltx-trainer/src/ltx_trainer/trainer.py:281-282]().

The saving logic is integrated into the main training loop:

**Checkpoint Trigger Logic**
```mermaid
graph TB
    TrainLoop["LtxvTrainer.train()"]
    CheckInterval{"Is checkpoint<br/>interval step?"}
    SavePeriodic["_save_checkpoint()<br/>Periodic save"]
    TrainComplete["Training Complete"]
    SaveFinal["_save_checkpoint()<br/>Final save"]
    
    TrainLoop --> CheckInterval
    CheckInterval -->|"Yes<br/>(step % interval == 0)"| SavePeriodic
    CheckInterval -->|No| TrainLoop
    SavePeriodic --> TrainLoop
    TrainLoop --> TrainComplete
    TrainComplete --> SaveFinal
```

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:202-209](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:281-282]()

### File Naming and Organization

Checkpoints are saved with a structured naming convention:

| Training Mode | Filename Pattern | Example |
|--------------|------------------|---------|
| LoRA | `lora_weights_step_{step:05d}.safetensors` | `lora_weights_step_00500.safetensors` |
| Full | `model_weights_step_{step:05d}.safetensors` | `model_weights_step_01000.safetensors` |
| Training State | `training_state_step_{step:05d}.pt` | `training_state_step_00500.pt` |

All checkpoints are saved in the `checkpoints/` subdirectory of the configured output directory [packages/ltx-trainer/src/ltx_trainer/trainer.py:856-859]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:856-859](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:930-932]()

### Checkpoint Saving Flow

The trainer handles two distinct saving paths: weight saving for inference/resuming and state saving for full optimizer recovery.

**Data Flow: Saving State**
```mermaid
graph TB
    Start["LtxvTrainer._save_checkpoint()"]
    
    subgraph WeightsSave ["Weight Saving (Safetensors)"]
        GetStateDDP["accelerator.get_state_dict(transformer)"]
        ExtractLoRA["get_peft_model_state_dict()"]
        AddPrefix["Add 'diffusion_model.' prefix"]
        SaveFile["safetensors.torch.save_file()"]
    end
    
    subgraph StateSave ["Training State Saving (PyTorch)"]
        CaptureRNG["RngStates (CPU/CUDA)"]
        GetOptim["optimizer.state_dict()"]
        GetSched["lr_scheduler.state_dict()"]
        CreateState["TrainingState.to_save_dict()"]
        SavePT["torch.save()"]
    end
    
    Start --> WeightsSave
    Start --> StateSave
    WeightsSave --> TrackPath["Append to _checkpoint_paths"]
    StateSave --> TrackState["Append to _training_state_paths"]
    TrackPath --> Cleanup["_cleanup_checkpoints()"]
    TrackState --> Cleanup
```

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:850-903](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:916-957](), [packages/ltx-trainer/src/ltx_trainer/training_state.py:33-41]()

## Training State Persistence

To resume training effectively, the trainer saves a `TrainingState` object using `torch.save` [packages/ltx-trainer/src/ltx_trainer/trainer.py:954](). Unlike model weights (saved in `.safetensors`), the training state is saved in `.pt` format because it contains complex nested dictionaries like optimizer states.

### TrainingState Class
The `TrainingState` class (defined in `ltx_trainer/training_state.py`) encapsulates all metadata required for a bit-perfect resume:
- `global_step`: The current training step [packages/ltx-trainer/src/ltx_trainer/training_state.py:26]().
- `config_fingerprint`: A `ConfigFingerprint` object to validate compatibility [packages/ltx-trainer/src/ltx_trainer/training_state.py:27]().
- `rng_states`: CPU and CUDA random states [packages/ltx-trainer/src/ltx_trainer/training_state.py:28]().
- `optimizer_state_dict`: The full state of the optimizer [packages/ltx-trainer/src/ltx_trainer/training_state.py:30]().
- `lr_scheduler_state_dict`: The current learning rate scheduler progress [packages/ltx-trainer/src/ltx_trainer/training_state.py:29]().

### ConfigFingerprint Validation
Before resuming, the trainer compares the current configuration with the saved `ConfigFingerprint` [packages/ltx-trainer/src/ltx_trainer/trainer.py:532-540](). If there is a mismatch in critical parameters (e.g., changing from LoRA to Full training or changing the optimizer type), the trainer logs a warning and may refuse to restore the optimizer state to prevent instability [packages/ltx-trainer/src/ltx_trainer/trainer.py:541-547]().

| Field | Description |
|-------|-------------|
| `optimizer_type` | Name of the optimizer class (e.g., AdamW) [packages/ltx-trainer/src/ltx_trainer/training_state.py:10]() |
| `scheduler_type` | Type of LR scheduler used [packages/ltx-trainer/src/ltx_trainer/training_state.py:11]() |
| `training_mode` | "lora" or "full" [packages/ltx-trainer/src/ltx_trainer/training_state.py:12]() |
| `lora_rank` | The rank of LoRA adapters (if applicable) [packages/ltx-trainer/src/ltx_trainer/training_state.py:13]() |

Sources: [packages/ltx-trainer/src/ltx_trainer/training_state.py:9-13](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:522-547]()

## Checkpoint Loading and Resuming

### Loading Logic
The trainer supports resuming from a specific checkpoint file or the latest checkpoint in a directory.

1. **Weight Loading**: Model weights are loaded via `load_file` and applied to the transformer [packages/ltx-trainer/src/ltx_trainer/trainer.py:495-514]().
2. **State Restoration**: If a corresponding `.pt` state file is found, `_restore_training_state` is called [packages/ltx-trainer/src/ltx_trainer/trainer.py:146]().
3. **Optimizer/Scheduler Sync**: The optimizer and scheduler states are loaded using `load_state_dict` [packages/ltx-trainer/src/ltx_trainer/trainer.py:518-521]().
4. **RNG Restoration**: Random number generator states are restored to ensure the data shuffle and noise sampling continue exactly where they left off [packages/ltx-trainer/src/ltx_trainer/trainer.py:517]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:516-547](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:138-149]()

## Checkpoint Cleanup

### Retention Policy
The cleanup mechanism manages disk space by retaining only the most recent N checkpoints. It applies separately to weight files and training state files.

| Configuration | Behavior |
|--------------|----------|
| `keep_last_n = 0` | No cleanup (keep all checkpoints) |
| `keep_last_n > 0` | Keep only last N checkpoints and N state files |

### Cleanup Process
When `_cleanup_checkpoints` is invoked [packages/ltx-trainer/src/ltx_trainer/trainer.py:900](), it identifies old paths in `_checkpoint_paths` and `_training_state_paths` that exceed the `keep_last_n` limit and deletes them from the filesystem using `path.unlink()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:909]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:900-914]()

## ComfyUI Compatibility

Checkpoints saved by the trainer are designed for direct use in ComfyUI. 

**Key Transformation**: During saving, the trainer prepends `diffusion_model.` to all transformer keys [packages/ltx-trainer/src/ltx_trainer/trainer.py:882](). This matches the expected naming convention for ComfyUI's UNet/Transformer loader. When the trainer loads these checkpoints back for resuming, it strips this prefix [packages/ltx-trainer/src/ltx_trainer/trainer.py:508]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:882-883](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:508]()

---

# Page: Training Modes

# Training Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page provides an overview of the different training approaches available in the LTX-Trainer package. It explains the two orthogonal configuration axes—**parameter efficiency** (LoRA vs Full) and the **flexible training strategy** (which replaces legacy fixed strategies)—and how they combine to create distinct training modes for video, audio, and cross-modal generation.

## Overview

The LTX-Trainer supports two fundamental dimensions for customizing training behavior:

1.  **Training Mode** (`model.training_mode`): Controls which parameters are trainable.
    *   `"lora"`: Only Low-Rank Adaptation (LoRA) adapter weights are trainable [packages/ltx-trainer/docs/configuration-reference.md:120]().
    *   `"full"`: All transformer parameters are trainable [packages/ltx-trainer/docs/configuration-reference.md:120]().

2.  **Training Strategy** (`training_strategy.name`): Controls input conditioning, data sources, and modality interaction.
    *   `"flexible"`: The unified strategy that handles all generation modes (T2V, I2V, T2A, etc.) through configuration of `ModalityConfig` [packages/ltx-trainer/src/ltx_trainer/config.py:8]().
    *   `"text_to_video"` / `"video_to_video"`: Legacy strategies maintained for backward compatibility [packages/ltx-trainer/src/ltx_trainer/config.py:9-10]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:97-100](), [packages/ltx-trainer/docs/configuration-reference.md:107-122]()

## Flexible Training Strategy Architecture

The `FlexibleStrategy` is the primary mechanism for defining training modes. It uses `ModalityConfig` to define which modalities (video or audio) are being generated (contributing to loss) and which act as frozen conditioning. The strategy handles the logic of what data is needed, how to prepare inputs, and how to compute the loss.

### Configuration to Code Entity Mapping
The following diagram illustrates how configuration parameters map to the core code entities used during the training forward pass.

```mermaid
graph TB
    subgraph "Configuration Space (ltx_trainer.config)"
        Config["LtxTrainerConfig"]
        FConfig["FlexibleStrategyConfig"]
        VModCfg["video: ModalityConfig"]
        AModCfg["audio: ModalityConfig"]
        CondBase["ValidationCondition (Union)"]
    end

    subgraph "Code Entity Space (ltx_trainer.training_strategies.base_strategy)"
        MInputs["ModelInputs"]
        VMod["video: Modality"]
        AMod["audio: Modality"]
        VLossMask["video_loss_mask: Tensor"]
        ALossMask["audio_loss_mask: Tensor"]
    end

    Config -- "contains" --> FConfig
    FConfig -- "defines" --> VModCfg
    FConfig -- "defines" --> AModCfg
    VModCfg -- "uses" --> CondBase
    
    FConfig -- "transformed into" --> MInputs
    MInputs -- "contains" --> VMod
    MInputs -- "contains" --> AMod
    MInputs -- "specifies" --> VLossMask
    MInputs -- "specifies" --> ALossMask
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/config.py:147-159](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-107]()

## Training Mode Implementation

The implementation bridges configuration to the underlying model architecture. The `LtxvTrainer` orchestrates the process by initializing the strategy and the optimizer.

### Training Logic Flow
This diagram shows the sequence of operations within a training step, associating system roles with class methods.

```mermaid
graph TB
    subgraph "Data Layer (ltx_trainer.datasets)"
        Batch["PrecomputedDataset Batch"]
        TSampler["TimestepSampler (SAMPLERS)"]
    end
    
    subgraph "Strategy Logic (ltx_trainer.training_strategies)"
        Prepare["prepare_training_inputs()"]
        Compute["compute_loss()"]
    end
    
    subgraph "Trainer Core (ltx_trainer.trainer.LtxvTrainer)"
        Loop["train() loop"]
        Step["_training_step()"]
        Opt["Optimizer.step()"]
    end
    
    Batch --> Prepare
    TSampler --> Prepare
    Prepare -- "returns ModelInputs" --> Step
    Step -- "forward pass" --> Compute
    Compute -- "scalar loss" --> Opt
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-172](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:159-160]()

## Supported Generation Modes

The `FlexibleStrategy` supports a wide array of modes defined via YAML configuration. These are categorized by the primary output modality and conditioning logic:

### Video Generation Modes
These modes focus on producing video content. They utilize conditions like `first_frame` for Image-to-Video (I2V) or `mask` for inpainting.
- **T2V / I2V**: Text/Image to Video.
- **Video Extension**: Forward (`prefix`) or backward (`suffix`) extension [packages/ltx-trainer/src/ltx_trainer/config.py:45-85]().
- **Inpainting/Outpainting**: Spatial or temporal completion using noise masks or `spatial_crop` [packages/ltx-trainer/src/ltx_trainer/config.py:87-109]().
- **V2V IC-LoRA**: Video-to-video transformation using `reference` videos [packages/ltx-trainer/src/ltx_trainer/config.py:112-127]().

For details, see [Video Generation Modes](#5.5.1).

### Audio and Cross-Modal Modes
These modes involve audio generation or audio-video joint training.
- **T2A**: Text-to-Audio.
- **V2A (Foley)**: Generating audio conditioned on video via `video_to_audio` [packages/ltx-trainer/src/ltx_trainer/config.py:129-136]().
- **A2V**: Generating video conditioned on audio via `audio_to_video` [packages/ltx-trainer/src/ltx_trainer/config.py:138-145]().
- **Audio Extension/Inpainting**: Temporal audio completion using `prefix`, `suffix`, or `mask`.
- **AV2AV IC-LoRA**: Full multi-modal transformation using reference modalities.

For details, see [Audio and Cross-Modal Modes](#5.5.2).

### IC-LoRA Training
A specialized mode for reference-based control. It uses `reference` conditions to append extra tokens to the transformer sequence, often with specific `downscale_factor` or `temporal_scale_factor` settings [packages/ltx-trainer/src/ltx_trainer/config.py:118-119]().

For details, see [IC-LoRA Training](#5.5.3).

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:27-42](), [packages/ltx-trainer/src/ltx_trainer/config.py:36-159]()

## Next Steps

- For Video generation (T2V, I2V, Inpainting), see [Video Generation Modes](#5.5.1).
- For Audio generation and Cross-modal training, see [Audio and Cross-Modal Modes](#5.5.2).
- For reference-based IC-LoRA training, see [IC-LoRA Training](#5.5.3).
- For implementation details of the underlying strategy logic, see [Flexible Training Strategy](#5.8).

---

# Page: Video Generation Modes

# Video Generation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This page documents the various video generation and transformation modes supported by the LTX-2 training system. These modes are implemented through a unified **Flexible Training Strategy** framework that handles Text-to-Video (T2V), Image-to-Video (I2V), Video Extension, Inpainting, Outpainting, and Video-to-Video (V2V) IC-LoRA.

The core logic resides in `TrainingStrategy` subclasses which prepare multimodal inputs, apply noise according to flow matching principles, and manage conditioning masks to determine which parts of the sequence are generated and which act as context. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-72]()

## Flexible Strategy Conditions

LTX-2 replaces legacy fixed strategies with a `FlexibleStrategy` that uses a list of `IntrinsicConditionBase` objects. These define the relationship between input latents and the diffusion process via configuration rather than code changes. [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:10-30]()

| Condition Type | Configuration Class | Role in Generation |
| :--- | :--- | :--- |
| `first_frame` | `FirstFrameConditionConfig` | Provides a starting frame for I2V. Targets `latent_idx=0`. [packages/ltx-trainer/src/ltx_trainer/config.py:36-43]() |
| `prefix` | `PrefixConditionConfig` | Conditioning on the beginning (temporal extension). [packages/ltx-trainer/src/ltx_trainer/config.py:45-64]() |
| `suffix` | `SuffixConditionConfig` | Conditioning on the end (backward extension). [packages/ltx-trainer/src/ltx_trainer/config.py:66-85]() |
| `mask` | `MaskConditionConfig` | Binary spatial/temporal mask for Inpainting. [packages/ltx-trainer/src/ltx_trainer/config.py:97-110]() |
| `spatial_crop` | `SpatialCropConditionConfig` | Spatial conditioning for Outpainting/Resizing. [packages/ltx-trainer/src/ltx_trainer/config.py:87-95]() |
| `reference` | `ReferenceConditionConfig` | IC-LoRA style concatenation of reference latents. [packages/ltx-trainer/src/ltx_trainer/config.py:112-127]() |

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:36-127](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:76-115]()

## Training Mode Architectures

### 1. Text-to-Video (T2V) & Image-to-Video (I2V)

The `TextToVideoStrategy` handles standard generation. In T2V mode, the entire video is noised. In I2V mode, the `first_frame_conditioning_p` (default 0.1) determines how often the first frame is kept clean to serve as a condition. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:26-36]()

**Data Flow for I2V:**
1. **Patchification**: Video latents `[B, C, F, H, W]` are converted to sequence tokens `[B, seq, C]` using `_video_patchifier.patchify`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:94-95]()
2. **Masking**: A `video_conditioning_mask` is created where the first frame's tokens are set to `True` based on `first_frame_conditioning_p`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:116-123]()
3. **Noising**: Noise is sampled. For tokens where the mask is `True`, the clean latents are preserved via `torch.where`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:133-135]()
4. **Targeting**: Velocity targets are computed as `noise - target_latents`, and loss is only computed on the non-conditioning (noisy) tokens using `video_loss_mask`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/text_to_video.py:138-165]()

### 2. Video-to-Video (IC-LoRA)

The `VideoToVideoStrategy` (and `FlexibleStrategy` with `reference` type) implements IC-LoRA, where a reference video provides structural guidance. The reference is concatenated to the target sequence in the latent space. [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:73-100]()

**IC-LoRA Input Preparation:**

```mermaid
graph TD
    subgraph "Input_Data_Space"
        Target["Target Latents [B, C, F, H, W]"]
        Ref["Reference Latents [B, C, F, H, W]"]
    end

    subgraph "LTX_Trainer_Logic"
        Patchify["VideoLatentPatchifier.patchify"]
        Noise["Sample Noise & Sigmas"]
        ApplyNoise["Noisy Target = (1-sigma)*Target + sigma*Noise"]
        Concat["torch.cat([Ref_Latents, Noisy_Target])"]
    end

    subgraph "Position_Encoding"
        PosRef["_get_video_positions(Ref)"]
        PosTarget["_get_video_positions(Target)"]
        ConcatPos["torch.cat([PosRef, PosTarget])"]
    end

    Target --> Patchify
    Ref --> Patchify
    Patchify --> ApplyNoise
    Noise --> ApplyNoise
    Patchify --> Concat
    ApplyNoise --> Concat
    PosRef --> ConcatPos
    PosTarget --> ConcatPos
    
    Concat --> Transformer["BasicAVTransformerBlock"]
    ConcatPos --> Transformer
```

**Key Implementation Details:**
- **Downscale Factor**: The strategy infers the resolution ratio between reference and target latents via `_infer_reference_downscale_factor`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:96-101]()
- **Timesteps**: Reference tokens are assigned `sigma=0` (clean) via `_create_per_token_timesteps`, while target tokens receive sampled sigmas. [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:139-173]()

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/video_to_video.py:73-189](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66]()

## Configuration and Implementation Mapping

Training modes are activated by YAML configuration files that specify the `training_strategy`.

| Mode | Example Config | Strategy Class | Key Config Field |
| :--- | :--- | :--- | :--- |
| **T2V / I2V** | `t2v_lora.yaml` | `TextToVideoStrategy` | `first_frame_conditioning_p` |
| **V2V (IC-LoRA)** | `v2v_ic_lora.yaml` | `VideoToVideoStrategy` | `reference_latents_dir` |
| **Extension** | `video_extend_lora.yaml`| `FlexibleStrategy` | `conditions: [{type: 'prefix'}]` |
| **Inpainting** | `video_inpainting.yaml` | `FlexibleStrategy` | `conditions: [{type: 'mask'}]` |
| **Outpainting** | `video_outpainting.yaml`| `FlexibleStrategy` | `conditions: [{type: 'spatial_crop'}]` |

Sources: [packages/ltx-trainer/docs/configuration-reference.md:27-42](), [packages/ltx-trainer/src/ltx_trainer/config.py:147-159]()

### Modality Representation in Code

The system uses a `Modality` dataclass to encapsulate the state of video and audio streams. This bridges the gap between raw latents and the attention mechanism.

```mermaid
classDiagram
    class Modality {
        +bool enabled
        +Tensor latent
        +Tensor sigma
        +Tensor timesteps
        +Tensor positions
        +Tensor context
        +Tensor context_mask
    }
    class ModelInputs {
        +Modality video
        +Modality audio
        +Tensor video_targets
        +Tensor audio_targets
        +Tensor video_loss_mask
        +Tensor audio_loss_mask
    }
    class TrainingStrategy {
        <<abstract>>
        +prepare_training_inputs() ModelInputs
        +compute_loss() Tensor
    }
    class FlexibleStrategy {
        +conditions List[IntrinsicConditionBase]
        +prepare_training_inputs() ModelInputs
    }
    TrainingStrategy <|-- TextToVideoStrategy
    TrainingStrategy <|-- VideoToVideoStrategy
    TrainingStrategy <|-- FlexibleStrategy
    ModelInputs *-- Modality
```

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-68](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:33-50]()

## Position Embedding Logic

Correct temporal and spatial positioning is critical for modes like Video Extension or IC-LoRA. The `TrainingStrategy` uses `_get_video_positions` to generate coordinates.

1. **Patch Grid**: Uses `VideoLatentPatchifier.get_patch_grid_bounds` to get raw indices. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:149-158]()
2. **Pixel Mapping**: Converts latent coordinates to pixel space using `get_pixel_coords` with `causal_fix=True`. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:161-165]()
3. **Temporal Scaling**: The temporal dimension is scaled by `1/fps` to ensure the model understands the physical time elapsed between frames. [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:168]()

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:129-170](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:160-185]()

---

# Page: Audio and Cross-Modal Modes

# Audio and Cross-Modal Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This page documents the audio and cross-modal training capabilities of LTX-2. It covers Text-to-Audio (T2A), Audio-to-Video (A2V), Video-to-Audio (V2A/Foley), and complex joint transformations like AV2AV. The system uses a unified "flexible training strategy" where modality-specific flags and condition types determine the training objective and information flow.

For standard video-only generation, see [Video Generation Modes](5.5.1). For details on the underlying conditioning framework, see [Flexible Training Strategy](5.8).

## Overview of Multi-Modal Modes

LTX-2 supports training across two primary streams: Video and Audio. The training behavior is governed by `is_generated` flags within the `TrainingStrategyConfig` [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66]().

*   **is_generated: true**: The modality contributes to the training loss. The model attempts to predict these latents using the flow-matching objective.
*   **is_generated: false**: The modality acts as a condition. It is provided to the transformer (often with noise) but does not contribute to the loss.

### Supported Training Modes

| Mode | Generated | Conditioned | Use Case |
| :--- | :--- | :--- | :--- |
| **T2A** | Audio | Text | Generate audio from text prompts. |
| **A2V** | Video | Audio, Text | Drive video generation using an audio track. |
| **V2A (Foley)** | Audio | Video, Text | Generate sound effects/sync for existing video. |
| **Audio Ext.** | Audio | Audio (Prefix) | Extend an audio clip forward in time. |
| **A2A IC-LoRA** | Audio | Audio (Ref) | Audio-to-audio style or content transfer. |
| **AV2AV** | Video, Audio | Video/Audio (Ref) | Full multimodal transformation. |

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:103-118](), [packages/ltx-trainer/docs/configuration-reference.md:30-41]()

## Architecture and Data Flow

The `LtxvTrainer` prepares `ModelInputs` containing `Modality` objects for both video and audio [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](). These objects encapsulate latents, position embeddings, and attention masks.

### Cross-Modal Entity Mapping

The following diagram bridges the high-level multimodal concepts to the specific code entities in `ltx-trainer` and `ltx-core`.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["Audio Latents"] --> AP["AudioPatchifier.patchify()"]
        V["Video Latents"] --> VP["VideoLatentPatchifier.patchify()"]
    end

    subgraph "Training Strategy (Flexible)"
        AP --> TS["TrainingStrategy.prepare_training_inputs()"]
        VP --> TS
        TS --> MI["ModelInputs (dataclass)"]
    end

    subgraph "Transformer Logic"
        MI --> AM["Modality (Audio)"]
        MI --> VM["Modality (Video)"]
        AM --> LB["BasicAVTransformerBlock"]
        VM --> LB
    end

    subgraph "Loss Computation"
        LB --> APRED["audio_pred"]
        LB --> VPRED["video_pred"]
        APRED --> LC["TrainingStrategy.compute_loss()"]
        VPRED --> LC
        MI --> LC
    end
```

**Title:** Multimodal Data Flow to Code Entities

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-118](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:80-81]()

## Audio Training Configuration

### Target Modules for LoRA

When training audio or cross-modal tasks, it is critical to target the correct attention blocks. The LTX-2 transformer uses separate modules for different streams.

*   **Audio Self-Attention**: `audio_attn1`.
*   **Audio Cross-Attention (Text)**: `audio_attn2`.
*   **Audio-Video Cross-Attention**: `av_attn` and `va_attn`.

For Foley (V2A) or A2V, you should include `av_attn` and `va_attn` in your `target_modules` in the `LoraConfig` [packages/ltx-trainer/docs/configuration-reference.md:136-141]() to allow the modalities to communicate effectively across streams.

### Quantization and Memory

Audio training supports the same quantization options as video training via `optimum-quanto` [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]().
*   **Excluded Modules**: Audio-specific projection layers like `audio_patchify_proj`, `audio_proj_out`, and `audio_caption_projection` are explicitly excluded from quantization via `SKIP_ROOT_MODULES` [packages/ltx-trainer/src/ltx_trainer/quantization.py:43-49]() and `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]() to maintain high-fidelity audio reconstruction.

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]()

## Implementation Details

### Audio Position Embeddings

The `TrainingStrategy` generates audio position embeddings using `AudioPatchifier`. Unlike video which uses 3D coordinates (T, H, W) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:129-170](), audio uses a 1D temporal coordinate scaled by the number of mel bins (fixed at 16) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:172-195]().

```python
# packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:172-195
def _get_audio_positions(
    self,
    num_time_steps: int,
    batch_size: int,
    device: torch.device,
) -> Tensor:
    mel_bins = 16

    return self._audio_patchifier.get_patch_grid_bounds(
        output_shape=AudioLatentShape(
            frames=num_time_steps,
            mel_bins=mel_bins,
            batch=batch_size,
            channels=8,
        ),
        device=device,
    )
```

### Loss Computation

The loss is computed independently for each modality and then combined. The `ModelInputs` object contains `video_loss_mask` and `audio_loss_mask` which ensure the loss is only calculated for tokens that were "generated" (noisy) and not "conditioned" (clean/masked) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:63-65]().

```mermaid
graph LR
    Pred["Model Predictions"] --> Split["Split Video/Audio"]
    Split --> VLoss["Video MSE Loss"]
    Split --> ALoss["Audio MSE Loss"]
    VLoss --> VMask["Apply video_loss_mask"]
    ALoss --> AMask["Apply audio_loss_mask"]
    VMask --> Combine["Sum Losses"]
    AMask --> Combine
```

**Title:** Multimodal Loss Masking Logic

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-118](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:172-205]()

### Validation and Conditioning

The trainer supports specialized validation conditions for audio and cross-modal modes via `ValidationCondition` configs [packages/ltx-trainer/src/ltx_trainer/config.py:147-159]():

*   **PrefixConditionConfig**: Used for audio extension by specifying an `audio` path and `duration` [packages/ltx-trainer/src/ltx_trainer/config.py:45-57]().
*   **VideoToAudioConditionConfig**: Specifically for Foley (V2A), where a frozen video is provided to influence audio generation [packages/ltx-trainer/src/ltx_trainer/config.py:129-136]().
*   **AudioToVideoConditionConfig**: Specifically for A2V, where a frozen audio track drives video generation [packages/ltx-trainer/src/ltx_trainer/config.py:138-145]().

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:45-159](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:109-118]()

---

# Page: IC-LoRA Training

# IC-LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document covers the video-to-video IC-LoRA (In-Context LoRA) training mode, which trains LoRA adapters that condition video generation on reference videos. IC-LoRA enables controlled video transformations where a reference video (e.g., depth maps, pose sequences, edge maps) guides the generated output.

For standard text-to-video LoRA training without reference videos, see [Video Generation Modes](). For inference with trained IC-LoRA models, see [ICLoraPipeline]().

## Purpose and Use Cases

IC-LoRA training enables the creation of LoRA adapters that accept reference videos as conditioning signals during generation. Common use cases include:

- **Depth-to-video**: Generate realistic videos from depth map sequences.
- **Pose-to-video**: Animate characters following human pose sequences.
- **Edge-to-video**: Create videos from edge map sequences.
- **Style transfer**: Apply artistic styles while preserving motion and structure.
- **Video transformation**: Transform one video domain to another (e.g., sketch to photo-realistic).

The key distinction from standard LoRA training is that IC-LoRA learns to follow a reference video's spatial and temporal structure rather than generating videos from text alone.

Sources: [packages/ltx-trainer/docs/configuration-reference.md:29-29](), [packages/ltx-trainer/src/ltx_trainer/config.py:10-10]()

## Dataset Preparation for IC-LoRA

IC-LoRA training requires paired datasets: each training sample needs both a target video (what to generate) and a reference video (the conditioning signal).

### Generating Reference Videos

The `compute_reference.py` script is used to generate reference media from source videos. By default, it computes Canny edge detection to create binary edge masks.

| Function | Role |
|----------|------|
| `compute_reference` | Applies Canny edge detection using OpenCV (`cv2.Canny`) on a batch of images. |
| `_save_dataset_json` | Updates the dataset JSON by adding a `reference_video` column. |
| `process_media` | Orchestrates reading source videos, computing edges, and saving the new reference video files. |

The script reads from and writes to the same JSON file (the output of `caption_videos.py`), adding the `reference_video` field which is then automatically detected by `process_dataset.py` for IC-LoRA preprocessing.

### Preprocessing Workflow

The `VideoEncoder` compresses both target and reference videos into latent space.
- **Spatial compression**: Factor of 32 [packages/ltx-trainer/src/ltx_trainer/trainer.py:101-104]().
- **Temporal compression**: Factor of 8.

The directory structure for preprocessed data should match:
```
preprocessed_data_root/
├── latents/              # Target video latents
├── conditions/           # Text embeddings (Gemma-encoded)
└── reference_latents/    # Reference video latents (conditioning signals)
```
Sources: [packages/ltx-trainer/docs/configuration-reference.md:29-29](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:101-107]()

## Flexible Training Strategy

IC-LoRA training is unified under the `FlexibleTrainingStrategy` framework. Instead of a hardcoded `video_to_video` class, the behavior is defined by a `ModalityConfig` in the YAML configuration.

### Strategy Configuration

In the `v2v_ic_lora.yaml` configuration, the `strategy` block defines how the transformer perceives different modalities:

| Field | Setting | Purpose |
|-------|---------|---------|
| `modality` | `video` | Specifies that the primary training target is the video stream. |
| `is_generated` | `true` | Tells the trainer to compute loss on this modality. |
| `condition_type` | `reference` | Marks the reference latents as the IC-LoRA conditioning source [packages/ltx-trainer/src/ltx_trainer/config.py:112-115](). |
| `reference_latents_dir` | `"reference_latents"` | The directory where precomputed reference latents are stored. |

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:112-120](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100]()

## Training Configuration Diagram

```mermaid
graph TB
    subgraph "Dataset Structure"
        Dataset["dataset.json<br/>(reference_video column)"]
        TargetVid["Target Videos<br/>(latents/)"]
        RefVid["Reference Videos<br/>(reference_latents/)"]
        
        Dataset --> TargetVid
        Dataset --> RefVid
    end
    
    subgraph "Training Configuration"
        Config["v2v_ic_lora.yaml"]
        
        ModelCfg["ModelConfig<br/>training_mode: lora"]
        LoraCfg["LoraConfig<br/>rank, target_modules"]
        StrategyCfg["ReferenceConditionConfig<br/>type: reference"]
        
        Config --> ModelCfg
        Config --> LoraCfg
        Config --> StrategyCfg
    end
    
    subgraph "Training Execution"
        Trainer["LtxvTrainer"]
        FlexStrat["get_training_strategy"]
        
        TargetVid --> Trainer
        RefVid --> Trainer
        StrategyCfg --> FlexStrat
        FlexStrat --> Trainer
        
        Transformer["LTXModel<br/>with LoRA adapters"]
        Trainer --> Transformer
        
        Loss["compute_loss<br/>Flow Matching Objective"]
        Transformer --> Loss
    end
    
    subgraph "Output"
        Checkpoint["LoRA Checkpoint<br/>.safetensors"]
        Loss --> Checkpoint
        
        Metadata["get_checkpoint_metadata<br/>downscale_factor"]
        Checkpoint --> Metadata
    end
```

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:112-128](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-107](), [packages/ltx-trainer/docs/configuration-reference.md:29-29]()

## LoRA Target Modules for IC-LoRA

IC-LoRA training typically targets the video attention modules in the transformer.

### Video-Only IC-LoRA (Recommended)

For most IC-LoRA applications (depth, pose, edges), target only the video attention and feed-forward branches:

```yaml
lora:
  rank: 32
  alpha: 32
  target_modules:
    - "to_k"
    - "to_q"
    - "to_v"
    - "to_out.0"
```

Sources: [packages/ltx-trainer/docs/configuration-reference.md:132-141](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:17-19]()

## Training Flow

```mermaid
graph TB
    subgraph "Data Preparation"
        Batch["Batch Dictionary"]
        TargetLat["'latents'"]
        RefLat["'ref_latents'"]
        TextCond["'conditions'"]
        
        Batch --> TargetLat
        Batch --> RefLat
        Batch --> TextCond
    end
    
    subgraph "LtxvTrainer: train"
        Noiser["GaussianNoiser"]
        Timestep["SAMPLERS"]
        
        TargetLat --> Noiser
        Timestep --> Noiser
        Noiser --> NoisyLat["Noisy Target Latent"]
        
        RefLat --> ModelInputs["ModelInputs"]
        NoisyLat --> ModelInputs
        TextCond --> ModelInputs
    end
    
    subgraph "Model Forward"
        LTXModel["LTXModel (Transformer)"]
        ModelInputs --> LTXModel
        LTXModel --> Pred["video_pred"]
    end
    
    subgraph "Loss Calculation"
        LossFn["Flow Matching Loss"]
        Pred --> LossFn
        TargetLat --> LossFn
        LossFn --> LossTensor["TrainingStepOutput"]
    end
```

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:87-94](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-188](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:51-51]()

## Memory Optimization for IC-LoRA Training

IC-LoRA training requires loading both target and reference video latents, increasing memory usage.

### Configuration Adjustments

- **Quantization**: Use `int8-quanto` or `fp8-quanto` via `AccelerationConfig` to reduce transformer VRAM footprint [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57]().
- **Gradient Checkpointing**: Enable gradient checkpointing to trade compute for memory.
- **8-bit Optimizer**: Use 8-bit optimizer settings to reduce optimizer state memory [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62]().
- **Text Encoder Offloading**: Set `load_text_encoder_in_8bit: true` to minimize the footprint of the Gemma text encoder [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-117]().

Sources: [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]()

## Validation During Training

Validation monitors how well the model follows reference videos. The `ValidationConfig` allows specifying:
- `reference_videos`: Paths to videos used for visual conditioning during validation.
- `downscale_factor`: Controls the resolution of the reference video relative to the target [packages/ltx-trainer/src/ltx_trainer/config.py:118-118]().
- `include_in_output`: If true, the validation script concatenates the reference and generated videos side-by-side [packages/ltx-trainer/src/ltx_trainer/config.py:120-120]().

Sources: [packages/ltx-trainer/src/ltx_trainer/config.py:112-126](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This document describes comprehensive memory optimization strategies for training and fine-tuning LTX-2 (including versions 2.3 and 2.5) on GPUs with limited VRAM. It covers the multi-layered optimization approach that enables training on consumer-grade hardware (32GB VRAM) by stacking quantization, efficient model loading, and gradient management techniques.

For specific optimization details, see the child pages:
- [Model Quantization](#5.6.1) — Details on INT8/INT4/FP8 quantization using `optimum-quanto`.
- [Low VRAM Configuration](#5.6.2) — Pre-configured setups for 32GB GPUs using `t2v_lora_low_vram.yaml`.
- [Memory Management Strategies](#5.6.3) — Details on gradient checkpointing, 8-bit optimizers, and state management.

For inference-specific optimizations, see [Inference Optimization](#4.13).

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:96-107]()

---

## Memory Challenge Overview

Training LTX-2 presents significant memory challenges due to its high parameter count (e.g., 19B-22B parameters). Without optimization, full-rank training requires **100+ GB VRAM**. The `ltx-trainer` system reduces this footprint through specific architectural choices and configuration flags.

| Component | Memory Footprint (Approx) | Mitigation Strategy |
|-----------|------------------|-------|
| **Transformer Model** | ~44 GB (BF16) | Quantization (`int8-quanto`, `fp8-quanto`) [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]() |
| **Optimizer State** | ~88 GB (FP32 AdamW) | 8-bit Optimizer (`adamw8bit`) [packages/ltx-trainer/docs/configuration-reference.md:148-148]() |
| **Text Encoder (Gemma)** | ~24 GB (BF16) | 8-bit loading (`load_text_encoder_in_8bit`) [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-117]() |
| **Gradients** | ~44 GB (BF16) | LoRA fine-tuning [packages/ltx-trainer/docs/configuration-reference.md:120-120]() |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:50-101](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62]()

---

## Multi-Layered Optimization Architecture

```mermaid
graph TB
    subgraph "Model-Level Optimizations"
        Quant["quantize_model()<br/>(quantization.py)"]
        QuantINT8["INT8-Quanto: ~50% reduction"]
        QuantINT4["INT4-Quanto: ~75% reduction"]
        QuantFP8["FP8-Quanto: Balanced speed/memory"]
        
        TextEnc8["load_text_encoder_in_8bit<br/>(AccelerationConfig)"]
    end
    
    subgraph "Training-Level Optimizations"
        LoRAConfig["LoRA Configuration<br/>(LoraConfig)"]
        RankLow["rank: 16-32"]
        
        OptConfig["Optimizer Selection<br/>(OptimizationConfig)"]
        Opt8bit["optimizer_type: 'adamw8bit'"]
        
        GradCheck["enable_gradient_checkpointing: true"]
    end
    
    subgraph "Batch-Level Optimizations"
        BatchConfig["batch_size: 1"]
        GradAccum["gradient_accumulation_steps: N"]
    end
    
    subgraph "Hardware Targets"
        GPU80["80GB GPU<br/>(Standard)"]
        GPU32["32GB GPU<br/>(Low VRAM)"]
    end
    
    Quant --> QuantINT8
    Quant --> QuantINT4
    Quant --> QuantFP8
    
    LoRAConfig --> RankLow
    OptConfig --> Opt8bit
    
    GPU80 --> Opt8bit
    
    GPU32 --> QuantINT8
    GPU32 --> TextEnc8
    GPU32 --> Opt8bit
    GPU32 --> RankLow
    GPU32 --> GradCheck
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/docs/configuration-reference.md:127-160]()

---

## Configuration System Mapping

The `LtxTrainerConfig` class bridges high-level YAML parameters to the internal optimization logic.

### Configuration to Implementation Bridge

```mermaid
graph LR
    subgraph "YAML Configuration"
        ConfigFile["t2v_lora_low_vram.yaml"]
        
        LoRASection["lora:<br/>  rank: 32"]
        
        OptSection["optimization:<br/>  optimizer_type: adamw8bit<br/>  enable_gradient_checkpointing: true"]
        
        AccelSection["acceleration:<br/>  quantization: int8-quanto<br/>  load_text_encoder_in_8bit: true"]
    end
    
    subgraph "Implementation Entities"
        QuantModule["quantize_model()<br/>(quantization.py)"]
        
        Trainer["LtxvTrainer<br/>(trainer.py)"]
        
        Optimizer["_init_optimizer()<br/>(trainer.py)"]
        
        PEFT["get_peft_model()<br/>(PEFT Integration)"]
    end
    
    ConfigFile --> LoRASection
    ConfigFile --> OptSection
    ConfigFile --> AccelSection
    
    AccelSection --> QuantModule
    LoRASection --> PEFT
    OptSection --> Optimizer
    Trainer --> QuantModule
```

| Configuration Section | Parameter | Role |
|----------------------|-----------|------|
| **lora** | `rank` | Controls the dimensionality of trainable adapters, significantly reducing gradient and optimizer memory [packages/ltx-trainer/docs/configuration-reference.md:133-133](). |
| **optimization** | `optimizer_type` | Setting to `adamw8bit` utilizes `bitsandbytes` to compress optimizer states [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62](). |
| **optimization** | `enable_gradient_checkpointing` | Discards intermediate activations during the forward pass and recomputes them during the backward pass [packages/ltx-trainer/docs/configuration-reference.md:15-15](). |
| **acceleration** | `quantization` | Applies `optimum-quanto` precision levels (e.g., `int8-quanto`, `fp8-quanto`) to the frozen base model [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](). |

---

## Quantization Implementation

### Blockwise Quantization Strategy
The `_quantize_blockwise` function in `quantization.py` is designed for massive models like LTX-2.5 that cannot fit in VRAM in their unquantized state:

1. **Isolation**: It iterates through `model.transformer_blocks` [packages/ltx-trainer/src/ltx_trainer/quantization.py:139]().
2. **Device Transfer**: Moves a single block to the target device (GPU) [packages/ltx-trainer/src/ltx_trainer/quantization.py:141]().
3. **Quantize & Freeze**: Applies quantization and calls `optimum.quanto.freeze` to convert weights to the target format [packages/ltx-trainer/src/ltx_trainer/quantization.py:144-145]().
4. **Offload**: Moves the quantized block back to CPU to clear VRAM for the next block [packages/ltx-trainer/src/ltx_trainer/quantization.py:148]().

### Critical Exclusions
Certain layers are sensitive to precision loss and are excluded via `EXCLUDE_PATTERNS` [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():
- **Input/Output Projections**: `patchify_proj`, `audio_patchify_proj`, `proj_out`, `audio_proj_out`.
- **Timestep/AdaLN**: `*adaln*`, `time_proj`, `timestep_embedder*`.
- **Normalization**: All `*norm*` layers.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]()

---

## GPU Memory Management

The trainer actively monitors and manages VRAM to prevent Out-of-Memory (OOM) errors during long training runs.

- **`free_gpu_memory()`**: A utility that triggers Python garbage collection and `torch.cuda.empty_cache()` to reclaim fragmented memory [packages/ltx-trainer/src/ltx_trainer/trainer.py:39-39]().
- **Peak Logging**: The trainer tracks `peak_gpu_memory_gb` and logs it to W&B to help users tune batch sizes [packages/ltx-trainer/src/ltx_trainer/trainer.py:82-82]().
- **Text Encoder Offloading**: By using `load_text_encoder_in_8bit: true`, the 12B Gemma model is compressed, which is critical since it is used to pre-compute embeddings before the main transformer is loaded [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-117]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:76-85](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()

---

# Page: Model Quantization

# Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This document details the model quantization system in the LTX-Trainer package, which reduces memory consumption during training by converting model weights from their original precision (typically `bfloat16` or `float32`) to lower-precision representations. Quantization is a critical component of the memory optimization strategy that enables training large-parameter models on GPUs with limited VRAM.

The system primarily leverages `optimum-quanto` for the transformer backbone and `bitsandbytes` for 8-bit text encoder loading. For broader memory optimization strategies including optimizer selection and gradient checkpointing, see [Memory Management Strategies](5.6.3).

## Quantization Overview

The LTX-Trainer quantization system provides specialized utilities for both the main transformer model and the text encoder. The transformer implementation is located in [packages/ltx-trainer/src/ltx_trainer/quantization.py:1-195](), while text encoder utilities are integrated into the model loading pipeline in `LtxvTrainer` [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118]().

Key features include:
- **Five quantization precision options**: INT2, INT4, INT8, FP8, and FP8uz for the transformer [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]().
- **8-bit Text Encoder Loading**: Optional loading of the Gemma text encoder in 8-bit to save VRAM during validation and embedding caching [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-118]().
- **Memory-efficient block-by-block quantization**: Processes large transformers incrementally on GPU to avoid peak VRAM spikes during the conversion process [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-151]().
- **Selective module exclusion**: Preserves full precision for critical layers like AdaLN and projections to maintain generation quality [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:1-195](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-120]()

## Supported Quantization Types

### Transformer Quantization Options

The system supports five quantization precisions defined as a `Literal` type in `QuantizationOptions` [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16]():

| Precision Option | `quanto` dtype | Memory Reduction | Platform Support | Typical Use Case |
|-----------------|--------------|------------------|------------------|------------------|
| `int2-quanto` | `qint2` | ~87.5% | All | Experimental, extreme memory constraints |
| `int4-quanto` | `qint4` | ~75% | All | Aggressive compression, acceptable quality loss |
| `int8-quanto` | `qint8` | ~50% | All | Standard choice, minimal quality impact |
| `fp8-quanto` | `qfloat8` | ~50% | CUDA only | Modern GPUs (H100/L40), preserves dynamic range |
| `fp8uz-quanto` | `qfloat8_e4m3fnuz` | ~50% | CUDA only | Alternative FP8 format |

**Platform Restrictions**: FP8 quantization (both variants) is not supported on MPS (Apple Silicon) devices and will raise a `ValueError` if attempted [packages/ltx-trainer/src/ltx_trainer/quantization.py:188-193]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:10-16](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]()

### 8-bit Text Encoder Loading

For the text encoder, the system allows loading in 8-bit precision via the `AccelerationConfig`. This is specifically utilized by the `ValidationRunner` when caching prompt embeddings and generating validation samples [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118](). This reduction is crucial when the text encoder (e.g., Gemma-12B) must coexist in VRAM with the transformer and VAE during validation steps.

**Sources**: [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118](), [packages/ltx-trainer/docs/configuration-reference.md:15-17]()

## Implementation Architecture

### Entry Point: `quantize_model()` Function

The primary interface for transformer quantization is the `quantize_model()` function [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57]().

**Behavior**:
1. Maps the `precision` string to a `quanto` dtype via `_get_quanto_dtype()` [packages/ltx-trainer/src/ltx_trainer/quantization.py:78-78]().
2. Remembers the model's original device to restore it after the quantization process [packages/ltx-trainer/src/ltx_trainer/quantization.py:87-87]().
3. Checks for the presence of `transformer_blocks` to determine the efficiency strategy:
   - If present: Uses memory-efficient `_quantize_blockwise()` to avoid loading the full model into VRAM [packages/ltx-trainer/src/ltx_trainer/quantization.py:92-97]().
   - If absent: Quantizes the entire model at once on the target device [packages/ltx-trainer/src/ltx_trainer/quantization.py:100-102]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107]()

### Quantization Strategy Decision Tree

```mermaid
graph TB
    Entry["quantize_model() called"]
    
    CheckBlocks{"model has<br/>transformer_blocks?"}
    
    Blockwise["_quantize_blockwise()<br/>Iterate through blocks<br/>GPU quantize + CPU offload"]
    
    Fullmodel["Full Model Quantization<br/>model.to(device)<br/>quantize(model, ...)<br/>freeze(model)"]
    
    Restore["model.to(original_device)"]
    Return["Return quantized model"]
    
    Entry --> CheckBlocks
    CheckBlocks -->|"Yes<br/>(LTX-2 transformer)"| Blockwise
    CheckBlocks -->|"No<br/>(VAE, upsampler)"| Fullmodel
    
    Blockwise --> Restore
    Fullmodel --> Restore
    Restore --> Return
```

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:89-106]()

## Block-by-Block Quantization Strategy

For models with `transformer_blocks` (like the LTX-2 transformer), the implementation uses `_quantize_blockwise()` to minimize peak VRAM usage during the conversion [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-115]().

**Algorithm**:
1. **Move block to GPU**: Moves a single transformer block to the target device (usually CUDA) with its original dtype [packages/ltx-trainer/src/ltx_trainer/quantization.py:141-141]().
2. **Quantize and Freeze**: Calls `optimum.quanto.quantize` followed by `freeze` on that specific block [packages/ltx-trainer/src/ltx_trainer/quantization.py:144-145]().
3. **Offload to CPU**: Moves the now-quantized block back to CPU memory (`non_blocking=True`) to free VRAM for the next block [packages/ltx-trainer/src/ltx_trainer/quantization.py:148-148]().
4. **Remaining Modules**: Iterates through `model.named_children()`, skipping the already processed `transformer_blocks` and any modules explicitly in `SKIP_ROOT_MODULES` [packages/ltx-trainer/src/ltx_trainer/quantization.py:156-162]().

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]()

### Block-by-Block Process Diagram

```mermaid
graph TB
    subgraph "Preparation"
        Init["Store original_dtype<br/>Get transformer_blocks list"]
        Progress["Initialize rich.progress.Progress<br/>total = len(transformer_blocks)"]
    end
    
    subgraph "Block Iteration Loop"
        ForBlock["For each block in<br/>transformer_blocks"]
        
        ToGPU["block.to(device, dtype=original_dtype)<br/>Move block to GPU"]
        
        Quant["optimum.quanto.quantize(block,<br/>weights=weight_quant,<br/>activations=activations_quant,<br/>exclude=EXCLUDE_PATTERNS)"]
        
        Freeze["optimum.quanto.freeze(block)<br/>Convert to optimized format"]
        
        ToCPU["block.to('cpu')<br/>Free GPU memory"]
    end
    
    subgraph "Remaining Modules"
        Remaining["For each module in<br/>model.named_children()"]
        
        CheckSkip{"name in<br/>SKIP_ROOT_MODULES?"}
        
        Skip["Skip quantization"]
        
        QuantMod["module.to(device)<br/>quantize(module, ...)<br/>freeze(module)<br/>module.to('cpu')"]
    end
    
    Init --> Progress
    Progress --> ForBlock
    
    ForBlock --> ToGPU
    ToGPU --> Quant
    Quant --> Freeze
    Freeze --> ToCPU
    
    ToCPU -.->|"Next block"| ForBlock
    ToCPU -->|"All blocks done"| Remaining
    
    Remaining --> CheckSkip
    CheckSkip -->|"Yes"| Skip
    CheckSkip -->|"No"| QuantMod
```

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-169]()

## Module Exclusion Patterns

### Why Exclude Modules?

Certain model components are preserved in full precision to maintain quality or ensure compatibility with specialized kernels that require `bfloat16` inputs.

#### 1. `EXCLUDE_PATTERNS` (Glob Patterns)

Used by `quanto`'s `exclude` parameter to identify sub-modules within blocks or the model that should remain unquantized [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-38]():

| Pattern | Reason |
|---------|--------|
| `"*adaln*"` | Timestep conditioning layers (Adaptive Layer Norm) |
| `"patchify_proj"` | Input video projection |
| `"audio_patchify_proj"` | Input audio projection |
| `"proj_out"` | Output video projection |
| `"audio_proj_out"` | Output audio projection |
| `"time_proj"` | Sinusoidal timestep embedding |
| `"timestep_embedder*"` | Timestep embedding layers |
| `"caption_projection*"` | Text conditioning projections |
| `"*norm*"` | Normalization layers (Standard practice to keep in FP32/BF16) |

#### 2. `SKIP_ROOT_MODULES` (Exact Matches)

These are used specifically in `_quantize_blockwise` to avoid calling `quantize()` on top-level modules where `quanto`'s exclusion patterns might fail due to the direct module call context [packages/ltx-trainer/src/ltx_trainer/quantization.py:43-49]():

```python
SKIP_ROOT_MODULES = {
    "patchify_proj",
    "audio_patchify_proj",
    "proj_out",
    "audio_proj_out",
    "audio_caption_projection",
}
```

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:18-49](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:156-162]()

## Interaction with Training

### LoRA Adapters
Quantization is applied to the base model weights before LoRA adapters are injected via PEFT [packages/ltx-trainer/src/ltx_trainer/trainer.py:49-49](). When weights are frozen via `optimum.quanto.freeze()`, they are converted into a specialized low-precision representation [packages/ltx-trainer/src/ltx_trainer/quantization.py:145-145](). LoRA layers then track the gradients of the low-rank updates while the base weights remain in their quantized, frozen state. Target modules for LoRA typically include attention components like `to_q`, `to_k`, `to_v`, and `to_out.0` [packages/ltx-trainer/docs/configuration-reference.md:136-141]().

### Activation Quantization
If `quantize_activations` is set to `True` in the `quantize_model` call, the system quantizes intermediate activation tensors to the same precision as the weights [packages/ltx-trainer/src/ltx_trainer/quantization.py:80-84](). This provides additional VRAM savings during the forward pass of training at the cost of potential accuracy degradation.

**Sources**: [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-107](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:17-19](), [packages/ltx-trainer/docs/configuration-reference.md:132-141]()

---

# Page: Low VRAM Configuration

# Low VRAM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



## Purpose and Scope

This page documents the memory-optimized training setup for LTX-2 models, specifically focusing on the `t2v_lora_low_vram.yaml` configuration. This setup is designed for GPUs with approximately 32GB of VRAM (such as the RTX 5090 or high-end workstation cards) and utilizes a stack of optimization techniques including quantization, 8-bit optimizers, and gradient checkpointing to enable training of the 19B+ parameter model on consumer-grade hardware.

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()

---

## Optimization Stack Overview

The low VRAM configuration achieves its memory footprint by combining multiple reduction strategies. These strategies target the three primary consumers of VRAM during training: model weights, optimizer states, and activations.

### Stacked Optimizations and Memory Impact

```mermaid
graph TB
    subgraph "Memory Budget: 32GB Target"
        Total["Total Available VRAM<br/>(e.g., RTX 5090)"]
    end
    
    subgraph "Optimization Layers"
        Opt1["8-bit AdamW<br/>optimizer_type: adamw8bit"]
        Opt2["Quantization<br/>quantization: int8-quanto"]
        Opt3["LoRA Rank<br/>lora.rank: 16-32"]
        Opt4["Gradient Checkpointing<br/>enable_gradient_checkpointing: true"]
        Opt5["8-bit Text Encoder<br/>load_text_encoder_in_8bit: true"]
    end
    
    subgraph "Memory Reduction Effect"
        Reduction1["Optimizer state: ~75% reduction<br/>8-bit vs 32-bit states"]
        Reduction2["Model weights: ~50-75% reduction<br/>FP16 to INT8/INT4"]
        Reduction3["Trainable params: Lower overhead<br/>Reduced rank adapters"]
        Reduction4["Activations: Temporal trade-off<br/>Recompute during backward pass"]
        Reduction5["Text encoder: ~50% reduction<br/>Gemma in 8-bit"]
    end
    
    Total --> Opt1
    Total --> Opt2
    Total --> Opt3
    Total --> Opt4
    Total --> Opt5
    
    Opt1 --> Reduction1
    Opt2 --> Reduction2
    Opt3 --> Reduction3
    Opt4 --> Reduction4
    Opt5 --> Reduction5
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:14-15](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()

---

## Configuration Implementation

The configuration parameters map directly to Pydantic models within the `ltx-trainer` package. When `t2v_lora_low_vram.yaml` is loaded, it populates the `LtxTrainerConfig` [packages/ltx-trainer/src/ltx_trainer/config.py:8-21]() which orchestrates the setup of the `LtxvTrainer` [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-120]().

### Configuration Section Mapping

```mermaid
graph LR
    subgraph "YAML Configuration (t2v_lora_low_vram.yaml)"
        YModel["model:<br/>training_mode: lora"]
        YLora["lora:<br/>rank: 16"]
        YOpt["optimization:<br/>optimizer_type: adamw8bit<br/>enable_gradient_checkpointing: true"]
        YAccel["acceleration:<br/>quantization: int8-quanto<br/>load_text_encoder_in_8bit: true"]
    end
    
    subgraph "Code Entity Space (config.py)"
        PModel["ModelConfig"]
        PLora["LoraConfig"]
        POpt["OptimizationConfig"]
        PAccel["AccelerationConfig"]
    end

    subgraph "Implementation (quantization.py / trainer.py)"
        Quant["quantize_model()"]
        Optim["AdamW8bit"]
        GradCheck["torch.utils.checkpoint"]
    end
    
    YModel --> PModel
    YLora --> PLora
    YOpt --> POpt
    YAccel --> PAccel
    
    PAccel -- "triggers" --> Quant
    POpt -- "selects" --> Optim
    POpt -- "enables" --> GradCheck
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:8-21](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57](), [packages/ltx-trainer/src/ltx_trainer/config.py:8-21]()

---

## Key Optimization Components

### 1. Model Quantization
The trainer uses `optimum-quanto` to compress the transformer weights. In the low VRAM config, `int8-quanto` is typically used. The implementation performs "block-by-block" quantization to avoid peak VRAM spikes during the quantization process itself.

*   **Function:** `quantize_model` [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-70]()
*   **Behavior:** It detects if the model has `transformer_blocks` and calls `_quantize_blockwise` [packages/ltx-trainer/src/ltx_trainer/quantization.py:90-97](). This moves one `transformer_block` to the GPU at a time, quantizes it, freezes the weights, and moves it back to CPU before processing the next block [packages/ltx-trainer/src/ltx_trainer/quantization.py:139-151]().
*   **Exclusions:** Critical layers like `patchify_proj`, `adaln` (timestep embeddings), and normalization layers are defined in `EXCLUDE_PATTERNS` and `SKIP_ROOT_MODULES` to maintain numerical stability [packages/ltx-trainer/src/ltx_trainer/quantization.py:22-49]().
*   **Dtype Mapping:** The `_get_quanto_dtype` function maps string identifiers like `int8-quanto` or `fp8-quanto` to the internal types used by the engine [packages/ltx-trainer/src/ltx_trainer/quantization.py:171-195]().

### 2. 8-bit Optimizer
The configuration specifies `optimizer_type: "adamw8bit"`. This reduces the memory required for the first and second moments of the Adam optimizer from 32-bit to 8-bit. This is critical because for a 19B model, 32-bit optimizer states alone can consume over 150GB of memory. The trainer silences `bitsandbytes` casting warnings to keep logs clean [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62]().

### 3. Gradient Checkpointing
Enabled via `enable_gradient_checkpointing: true`. This technique discards intermediate activations during the forward pass and recomputes them during the backward pass, significantly reducing the memory required for storing activations at the cost of approximately 30% slower training speed.

### 4. Text Encoder Optimization
The Gemma text encoder is a significant memory consumer (approx 24GB in BF16). The config uses `load_text_encoder_in_8bit: true` to load the encoder in 8-bit precision, reducing its footprint on the GPU during the validation and embedding processing phases [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-118]().

---

## Trade-offs and Limitations

While the low VRAM configuration enables training on 32GB hardware, it involves several trade-offs:

| Feature | Low VRAM Impact | Trade-off |
| :--- | :--- | :--- |
| **Training Speed** | Slower | Gradient checkpointing and block-by-block quantization overhead increase step time and initialization time. |
| **Precision** | Reduced | INT8 quantization and 8-bit optimizers may lead to slightly slower convergence or lower fine-grained quality compared to BF16 full-rank. |
| **Batch Size** | Restricted | Usually limited to `batch_size: 1`. Users must use `gradient_accumulation_steps` to achieve higher effective batch sizes [packages/ltx-trainer/docs/configuration-reference.md:143-150](). |
| **Resolution** | Restricted | High-resolution or high-frame-count videos may still OOM. Recommended to start with lower resolution buckets. |

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:99-103](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:116-124]()

---

## Usage

To use the low VRAM configuration, specify the pre-configured YAML file when launching the training script:

```bash
uv run python scripts/train.py configs/t2v_lora_low_vram.yaml
```

**Sources:** [packages/ltx-trainer/docs/configuration-reference.md:42-42]()

---

# Page: Memory Management Strategies

# Memory Management Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page documents memory management techniques used during training to minimize GPU VRAM usage beyond model-level optimizations. These strategies focus on runtime memory behavior: reducing optimizer state memory, trading compute for memory via checkpointing, and explicitly freeing GPU resources between training phases.

For model-level quantization strategies (INT8, INT4, FP8) using `optimum-quanto`, see [Model Quantization](#5.6.1). For pre-configured stacked optimizations targeting specific hardware, see [Low VRAM Configuration](#5.6.2).

---

## Memory Management in Training Lifecycle

The `LtxvTrainer` implements several memory management strategies throughout the training lifecycle. These strategies operate at different phases and target different memory consumers.

### Training Lifecycle Memory Flow

Title: Memory Management throughout LtxvTrainer lifecycle
```mermaid
graph TB
    subgraph "Initialization Phase"
        LoadTE["Load Text Encoder<br/>(Gemma 12B)"]
        CacheEmb["Cache Validation Embeddings<br/>_load_text_encoder_and_cache_embeddings()"]
        UnloadTE["Unload Gemma Model<br/>text_encoder.model = None"]
        LoadModels["Load Transformer + VAEs<br/>_load_models()"]
    end
    
    subgraph "Training Loop"
        TrainStep["Training Step<br/>_training_step()"]
        OptimizerStep["Optimizer Step<br/>AdamW or AdamW8bit"]
        GradAccum["Gradient Accumulation<br/>Multiple forward passes"]
        
        subgraph "Memory Optimizations"
            GradCheckpoint["Gradient Checkpointing<br/>enable_gradient_checkpointing"]
            OptimizerState["8-bit Optimizer State<br/>AdamW8bit"]
        end
    end
    
    subgraph "Validation Phase"
        ZeroGrad["Zero Gradients<br/>optimizer.zero_grad(set_to_none=True)"]
        FreeGPU["Explicit Memory Cleanup<br/>free_gpu_memory()"]
        SampleVideos["Generate Validation Videos<br/>_sample_videos()"]
        Cleanup["Cleanup Context<br/>@free_gpu_memory_context(after=True)"]
    end
    
    LoadTE --> CacheEmb
    CacheEmb --> UnloadTE
    UnloadTE --> LoadModels
    LoadModels --> TrainStep
    
    TrainStep --> GradCheckpoint
    TrainStep --> OptimizerStep
    OptimizerStep --> OptimizerState
    OptimizerStep --> GradAccum
    
    GradAccum --> ZeroGrad
    ZeroGrad --> FreeGPU
    FreeGPU --> SampleVideos
    SampleVideos --> Cleanup
    Cleanup --> TrainStep
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-125](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-833]()

---

## Gradient Checkpointing

Gradient checkpointing (also called activation checkpointing) trades compute time for memory by not storing intermediate activations during the forward pass. Instead, activations are recomputed on-the-fly during the backward pass when needed for gradient computation.

### Configuration

Enabled via the `optimization.enable_gradient_checkpointing` configuration parameter in `LtxTrainerConfig`.

### Implementation

The trainer enables gradient checkpointing on the transformer model in `_prepare_models_for_training()`. For PEFT-wrapped models (LoRA mode), the method accesses the base model through the `peft` wrapper.

| Configuration | Implementation Location | Code Reference |
|---------------|------------------------|----------------|
| Config parameter | `optimization.enable_gradient_checkpointing` | [packages/ltx-trainer/src/ltx_trainer/config.py:644-644]() |
| Activation | `_prepare_models_for_training()` | [packages/ltx-trainer/src/ltx_trainer/trainer.py:527-533]() |
| Target model | Base transformer (unwrapped if PEFT) | [packages/ltx-trainer/src/ltx_trainer/trainer.py:529-531]() |

The actual checkpointing implementation is in the transformer's `set_gradient_checkpointing()` method, which configures PyTorch's gradient checkpointing for transformer blocks.

### Memory vs Compute Trade-off

Title: Gradient Checkpointing Mechanism
```mermaid
graph LR
    subgraph "Without Gradient Checkpointing"
        FwdFull["Forward Pass<br/>Store all activations"]
        BwdFull["Backward Pass<br/>Use stored activations"]
        FwdFull --> BwdFull
    end
    
    subgraph "With Gradient Checkpointing"
        FwdCheck["Forward Pass<br/>Store only checkpointed layers"]
        BwdCheck["Backward Pass<br/>Recompute intermediate activations"]
        FwdCheck --> BwdCheck
    end
    
    MemFull["High Memory Usage<br/>~2x model size for activations"]
    MemCheck["Low Memory Usage<br/>~0.5x model size for activations"]
    TimeFull["Faster Training<br/>1x compute"]
    TimeCheck["Slower Training<br/>~1.3-1.5x compute"]
    
    FwdFull -.-> MemFull
    FwdFull -.-> TimeFull
    FwdCheck -.-> MemCheck
    FwdCheck -.-> TimeCheck
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:516-548]()

---

## 8-bit Optimizer and Offloading

The trainer supports memory-efficient optimizers and state management to handle large model training on consumer hardware.

### Optimizer Types

The trainer supports two optimizer types via `OptimizationConfig`:

| Optimizer | State Precision | Memory Usage | Implementation |
|-----------|----------------|--------------|----------------|
| `adamw` | FP32 | 2× parameters (momentum + variance) | PyTorch `AdamW` |
| `adamw8bit` | INT8 | ~0.5× parameters (8-bit states) | `bitsandbytes.optim.AdamW8bit` |

### Optimizer State Offloading

To further reduce VRAM, the trainer provides a mechanism to offload optimizer states to CPU memory. This is particularly useful during validation phases or when switching between different training stages.

The `_offloaded_optimizer_state` context manager is used to temporarily move optimizer states (momentum and variance buffers) to CPU:

1. **Capture**: Iterates through `optimizer.state` and moves tensors to CPU.
2. **Execution**: Runs the code block within the context (e.g., validation sampling).
3. **Restore**: Moves tensors back to the original device (GPU).

Title: Optimizer State Management
```mermaid
graph TB
    subgraph "LtxvTrainer Implementation"
        InitOpt["_init_optimizer()"]
        OffloadCtx["_offloaded_optimizer_state()"]
    end

    subgraph "Optimizer Entities"
        Adam8["bitsandbytes.optim.AdamW8bit"]
        Adam32["torch.optim.AdamW"]
        States["optimizer.state[p]"]
    end

    InitOpt --> Adam8
    InitOpt --> Adam32
    OffloadCtx -->|"Iterate & .to('cpu')"| States
    States -->|"Execution Block"| Val["Validation/Checkpointing"]
    Val -->|"Iterate & .to(device)"| States
```

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:608-628](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:630-651]()

---

## GPU Memory Cleanup Utilities

The trainer implements explicit GPU memory cleanup at strategic points to free unused memory and prevent fragmentation. This is handled by the `gpu_utils` module.

### Memory Cleanup Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `free_gpu_memory()` | Manual cleanup call (GC + Empty Cache) | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27]() |
| `@free_gpu_memory_context()` | Decorator for automatic cleanup before/after | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:29-64]() |
| `get_gpu_memory_gb()` | Query current GPU memory usage via nvidia-smi | [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:67-90]() |

### Key Usage Points

**1. Text Encoder Unloading**
After caching validation prompt embeddings, the heavy Gemma model is unloaded to reclaim space for the Transformer. This is achieved by setting model attributes to `None` within a cleanup context.
[packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381]()

**2. Validation Sampling**
Before validation, gradients are zeroed and memory is explicitly freed to accommodate the VAE decoder and other inference-only components.
[packages/ltx-trainer/src/ltx_trainer/trainer.py:724-733]()

The `set_to_none=True` parameter in `zero_grad()` releases gradient tensors completely rather than zeroing them in-place, enabling immediate memory reclamation.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-833](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-64]()

---

## 8-bit Text Encoder Loading

The Gemma text encoder (12B parameters) can be loaded in 8-bit precision to reduce its memory footprint during the initialization phase.

### Memory Flow

Title: Text Encoder Memory Lifecycle
```mermaid
sequenceDiagram
    participant Config as "AccelerationConfig"
    participant Trainer as "LtxvTrainer"
    participant Loader as "load_text_encoder()"
    participant Gemma as "Gemma Model<br/>(12B params)"
    participant Cache as "Cached Embeddings<br/>(CPU tensor)"
    
    Config->>Trainer: load_text_encoder_in_8bit: true
    Trainer->>Loader: Load with 8-bit flag
    Loader->>Gemma: Load in INT8 precision
    Note over Gemma: ~6 GB instead of ~24 GB
    
    Gemma->>Cache: Compute validation embeddings
    Cache->>Cache: Move to CPU
    
    Trainer->>Gemma: Unload model<br/>text_encoder.model = None
    Note over Gemma: Free ~6 GB VRAM
```

### Implementation Details

The text encoder loading is handled in `_load_text_encoder_and_cache_embeddings()`:

1. **Load text encoder** with optional 8-bit quantization [packages/ltx-trainer/src/ltx_trainer/trainer.py:346-354]()
2. **Cache validation embeddings** if prompts are configured [packages/ltx-trainer/src/ltx_trainer/trainer.py:356-373]()
3. **Unload heavy components** while keeping lightweight connectors [packages/ltx-trainer/src/ltx_trainer/trainer.py:375-380]()

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:334-381]()

---

## Memory Usage Patterns

The trainer exhibits distinct memory profiles during different phases.

### Validation Phase Memory Profile

During validation, the trainer temporarily increases memory usage to load the VAE decoder and Vocoder. To accommodate this, it uses the `_offloaded_optimizer_state` context manager to move optimizer buffers to CPU.

Title: Resource Migration for Validation
```mermaid
graph LR
    subgraph "Training Memory State"
        TModel["Transformer<br/>(GPU)"]
        TOptim["Optimizer State<br/>(GPU)"]
    end
    
    subgraph "Cleanup Actions"
        ZeroGrad["Zero Gradients<br/>set_to_none=True"]
        Offload["_offloaded_optimizer_state()<br/>Move to CPU"]
        FreeCache["free_gpu_memory()<br/>Empty cache"]
    end
    
    subgraph "Validation Memory State"
        VModel["Transformer<br/>(GPU)"]
        VAEDec["VAE Decoder<br/>(GPU - temporarily)"]
        VAEEnc["VAE Encoder<br/>(GPU if needed)"]
        AudioVAE["Audio VAE<br/>(GPU if audio enabled)"]
        Vocoder["Vocoder<br/>(GPU if audio enabled)"]
    end
    
    TModel --> ZeroGrad
    TOptim --> Offload
    ZeroGrad --> FreeCache
    Offload --> FreeCache
    FreeCache --> VModel
    FreeCache --> VAEDec
    FreeCache --> VAEEnc
    FreeCache --> AudioVAE
    FreeCache --> Vocoder
```

The VAE components are kept on CPU during training and moved to GPU only during validation [packages/ltx-trainer/src/ltx_trainer/trainer.py:535-538](). After validation completes, the `@free_gpu_memory_context(after=True)` decorator automatically frees this memory.

**Sources:** [packages/ltx-trainer/src/ltx_trainer/trainer.py:516-548](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:724-833](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:630-651]()

---

# Page: Utility Scripts

# Utility Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/decode_latents.py](packages/ltx-trainer/scripts/decode_latents.py)

</details>



This page documents the helper scripts provided in the LTX-2 repository for dataset processing, debugging, and inference. These tools enable users to prepare raw media for training, verify the quality of precomputed latents, and generate videos using trained models.

For detailed information about the dataset preparation pipeline, see [Dataset Preparation](#5.2).

## Overview

The utility scripts are primarily located in the `scripts/` directory of the repository and serve critical roles across the model lifecycle:

- **Dataset Preparation**: Automate scene detection, captioning, and latent caching.
- **Quality Verification**: Decode preprocessed latents back to visual/audio formats to verify encoding quality.
- **Inference**: Run text-to-video or image-to-video generation using trained checkpoints and LoRAs.

**Sources**: [packages/ltx-trainer/scripts/decode_latents.py:1-10]()

## Script Categories

### Dataset Processing
These scripts transform raw video and audio files into the structured formats required by the trainer.

- **`split_scenes.py`**: Uses scene detection algorithms to split long videos into coherent clips based on content changes.
- **`caption_videos.py`**: Generates high-quality combined audio-visual captions. It supports various backends including cloud-based Gemini or local vLLM instances.
- **`process_dataset.py`**: The primary entry point for caching latents and text embeddings into `.pt` files. It supports resolution bucketing and multi-GPU sharding via `accelerate launch`.
- **`compute_reference.py`**: Generates reference videos, such as Canny edges, which are automatically detected by the preprocessing pipeline for IC-LoRA training.

### Verification and Debugging
- **`decode_latents.py`**: Reconstructs videos and audio from `.pt` latent files using the VAE and Vocoder. This is essential for verifying that the encoding process preserved the necessary quality before starting a long training run [packages/ltx-trainer/scripts/decode_latents.py:56-143](). For details, see [Decoding Latents for Debugging](#5.7.1).

### Inference
- **`inference.py`**: A CLI tool for running the LTX-2 pipelines. It supports various conditioning modes, LoRA loading, and optimization flags like FP8 or block streaming. For details, see [Inference and Caption Scripts](#5.7.2).

**Sources**: [packages/ltx-trainer/scripts/decode_latents.py:1-10](), [packages/ltx-trainer/scripts/decode_latents.py:101-143]()

## Integration with Training Workflow

The following diagram illustrates how utility scripts bridge the gap between raw data and the training engine:

**Data Flow from Raw Assets to Model Training**

```mermaid
graph TB
    subgraph "Data Preparation"
        Raw["Raw Video/Audio"]
        Split["split_scenes.py"]
        Cap["caption_videos.py"]
        Proc["process_dataset.py"]
        Ref["compute_reference.py"]
    end
    
    subgraph "Storage Space"
        Precomputed["/.precomputed/<br/>├── latents/<br/>├── conditions/<br/>└── audio_latents/"]
    end
    
    subgraph "Verification & Inference"
        Decode["decode_latents.py"]
        Inf["inference.py"]
    end
    
    subgraph "Core Training"
        Trainer["LtxvTrainer"]
    end
    
    Raw --> Split
    Split --> Cap
    Cap --> Proc
    Proc --> Precomputed
    Ref --> Precomputed
    
    Precomputed -.->|"LatentsDecoder.decode()"| Decode
    Precomputed --> Trainer
    Trainer -->|"Safetensors Checkpoint"| Inf
```

**Workflow Analysis**: Utility scripts operate as a verification and preparation layer. `process_dataset.py` populates the `.precomputed/` directory, which the `LtxvTrainer` consumes directly to avoid redundant encoding during training loops. `decode_latents.py` provides a critical quality check on these files by invoking the `LatentsDecoder` class [packages/ltx-trainer/scripts/decode_latents.py:56-65]().

**Sources**: [packages/ltx-trainer/scripts/decode_latents.py:56-143](), [packages/ltx-trainer/scripts/decode_latents.py:146-155]()

## Technical Implementation Patterns

The utility scripts share a common architecture for model handling and data processing:

**Utility Script Internal Architecture**

```mermaid
graph TB
    subgraph "Script Architecture"
        CLI["typer.Typer<br/>CLI Entry"]
        Loader["ltx_trainer.model_loader<br/>VAE/Vocoder Loading"]
        
        subgraph "Processing Logic"
            VVAE["load_video_vae_decoder"]
            AVAE["load_audio_vae_decoder"]
            Voc["load_vocoder"]
            Tiling["DimensionSizeConfig<br/>TileSizeConfig"]
        end
        
        Writer["ltx_trainer.video_utils<br/>save_video"]
    end

    CLI --> Loader
    Loader --> VVAE
    Loader --> AVAE
    Loader --> Voc
    VVAE --> Tiling
    Tiling --> Writer
```

**Key Patterns**:
- **Memory Efficiency**: Scripts like `decode_latents.py` use `TileSizeConfig` and `DimensionSizeConfig` to manage spatial and temporal tiling, allowing high-resolution latent decoding on limited VRAM [packages/ltx-trainer/scripts/decode_latents.py:31-45]().
- **Modular Loading**: The `LatentsDecoder` utilizes specialized loaders like `load_video_vae_decoder` and `load_audio_vae_decoder` to initialize only the necessary components for reconstruction [packages/ltx-trainer/scripts/decode_latents.py:33-39]().
- **Audio Reconstruction**: For audio verification, the scripts integrate `load_vocoder` to convert audio latents back into waveforms via the vocoder [packages/ltx-trainer/scripts/decode_latents.py:97-98]().

**Sources**: [packages/ltx-trainer/scripts/decode_latents.py:31-45](), [packages/ltx-trainer/scripts/decode_latents.py:88-98]()

## Child Pages

- **[Decoding Latents for Debugging](#5.7.1)**: Deep dive into `decode_latents.py`, covering VAE tiling, audio reconstruction, and directory structure preservation.
- **[Inference and Caption Scripts](#5.7.2)**: Detailed guide for `inference.py` (running generation) and the automated captioning (`caption_videos.py`) and scene splitting (`split_scenes.py`) tools.

---

# Page: Decoding Latents for Debugging

# Decoding Latents for Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/scripts/decode_latents.py](packages/ltx-trainer/scripts/decode_latents.py)

</details>



## Purpose and Scope

This page documents the `decode_latents.py` utility script, which verifies the quality of preprocessed training data by decoding latent representations back into pixel and audio space. This tool is essential for debugging the dataset preprocessing pipeline and ensuring that video and audio compression via the VAE does not introduce unacceptable quality degradation.

For information about the preprocessing pipeline that creates these latents, see [Dataset Preparation](5.2). For details on the VAE architectures used for encoding/decoding, see [Video VAE](3.2) and [Audio VAE and Vocoder](3.3).

---

## Why Latent Decoding is Necessary

The LTX-2 training system operates entirely in latent space for efficiency. During preprocessing, raw videos and audio are encoded into compressed latent representations using frozen VAE models. These latents are saved as `.pt` files and loaded during training without ever reconstructing the original pixel/audio data.

This creates a potential blind spot: if the VAE encoding introduces quality issues (e.g., artifacts, loss of detail, audio distortion), the model will be trained on degraded data, leading to poor generation quality. The `decode_latents.py` script addresses this by:

1. Loading preprocessed latent files [packages/ltx-trainer/scripts/decode_latents.py:109-109]().
2. Decoding them back to pixel/audio space using the VAE decoders [packages/ltx-trainer/scripts/decode_latents.py:197-198]().
3. Saving the decoded outputs for visual/audio inspection [packages/ltx-trainer/scripts/decode_latents.py:205-205]().
4. Enabling comparison with the original source files.

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:3-10](), [packages/ltx-trainer/scripts/decode_latents.py:56-86]()

---

## Script Location and Architecture

```mermaid
graph TB
    subgraph "Training Package Structure"
        TrainerRoot["packages/ltx-trainer/"]
        Scripts["scripts/"]
        DecodeScript["decode_latents.py"]
        
        TrainerRoot --> Scripts
        Scripts --> DecodeScript
    end
    
    subgraph "Data Input"
        LatentFiles["*.pt files"]
        Checkpoint["LTX-2 Checkpoint"]
    end
    
    subgraph "Core Components (ltx_core)"
        VideoVAE["VideoDecoder"]
        AudioVAE["AudioDecoder"]
        Vocoder["Vocoder"]
    end

    subgraph "Loader Helpers (ltx_trainer)"
        LoadVid["load_video_vae_decoder"]
        LoadAud["load_audio_vae_decoder"]
        LoadVoc["load_vocoder"]
    end
    
    DecodeScript -- "reads" --> LatentFiles
    DecodeScript -- "uses" --> LoadVid
    DecodeScript -- "uses" --> LoadAud
    DecodeScript -- "uses" --> LoadVoc
    
    LoadVid -- "loads from" --> Checkpoint
    LoadAud -- "loads from" --> Checkpoint
    LoadVoc -- "loads from" --> Checkpoint

    LoadVid --> VideoVAE
    LoadAud --> AudioVAE
    LoadVoc --> Vocoder
```

**Diagram: Decode Latents Script Architecture**

The script is located at `packages/ltx-trainer/scripts/decode_latents.py`. It leverages specific loader functions from `ltx_trainer.model_loader` to instantiate the necessary VAE components from the LTX-2 checkpoint [packages/ltx-trainer/scripts/decode_latents.py:33-36]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:31-39](), [packages/ltx-trainer/scripts/decode_latents.py:88-99]()

---

## Command-Line Interface

### Basic Usage (Video Only)

```bash
python scripts/decode_latents.py /path/to/latents/dir /path/to/output \
    --model-path /path/to/ltx-checkpoint.safetensors
```

### Parameters

The script uses `typer` for its CLI interface [packages/ltx-trainer/scripts/decode_latents.py:231-255]().

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `latents_dir` | Path | Yes | Directory containing latent `.pt` files [packages/ltx-trainer/scripts/decode_latents.py:232-232]() |
| `output_dir` | Path | Yes | Directory where decoded videos/audio will be saved [packages/ltx-trainer/scripts/decode_latents.py:233-233]() |
| `--model-path` | Path | Yes | Path to LTX-2 checkpoint file or split pack [packages/ltx-trainer/scripts/decode_latents.py:234-234]() |
| `--with-audio` | bool | No | If specified, decode audio latents [packages/ltx-trainer/scripts/decode_latents.py:236-236]() |
| `--vae-tiling` | bool | No | Enable VAE tiling for large resolutions [packages/ltx-trainer/scripts/decode_latents.py:235-235]() |
| `--video-vae-path`| Path | No | Standalone video VAE path for split packs [packages/ltx-trainer/scripts/decode_latents.py:237-237]() |
| `--audio-vae-path`| Path | No | Standalone audio VAE path for split packs [packages/ltx-trainer/scripts/decode_latents.py:238-238]() |

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:231-255]()

---

## Decoding Pipeline Workflow

```mermaid
graph TB
    subgraph "LatentsDecoder Initialization"
        Init["LatentsDecoder.__init__"]
        LoadModels["LatentsDecoder._load_model"]
        ResolvePaths["resolve_video_vae_path / resolve_audio_vae_path"]
        Init --> ResolvePaths
        ResolvePaths --> LoadModels
    end

    subgraph "Video Processing Flow"
        DecodeCall["LatentsDecoder.decode"]
        FindFiles["Path.rglob(*.pt)"]
        ProcessFile["LatentsDecoder._process_file"]
        VAEDecode["VideoDecoder.decode"]
        SaveVid["save_video"]

        DecodeCall --> FindFiles
        FindFiles --> ProcessFile
        ProcessFile --> VAEDecode
        VAEDecode --> SaveVid
    end

    subgraph "Audio Processing Flow"
        DecodeAudioCall["LatentsDecoder.decode_audio"]
        ProcessAudioFile["LatentsDecoder._process_audio_file"]
        AudioVAEDecode["AudioDecoder.decode"]
        VocoderDecode["Vocoder.decode"]
        SaveAudio["torchaudio.save"]

        DecodeAudioCall --> ProcessAudioFile
        ProcessAudioFile --> AudioVAEDecode
        AudioVAEDecode --> VocoderDecode
        VocoderDecode --> SaveAudio
    end
```

**Diagram: Decoding Pipeline Data Flow**

### Internal Processing Steps

1. **Initialization**: The `LatentsDecoder` class is initialized. It resolves paths for video and audio VAEs [packages/ltx-trainer/scripts/decode_latents.py:82-86]() and loads the `VideoDecoder` and optionally the `AudioDecoder` and `Vocoder` using `bfloat16` precision [packages/ltx-trainer/scripts/decode_latents.py:88-99]().

2. **File Discovery**: The `decode` method recursively finds all `.pt` files in the provided directory using `rglob("*.pt")` [packages/ltx-trainer/scripts/decode_latents.py:109-109]().

3. **Video Decoding**:
    - Latents are loaded from disk [packages/ltx-trainer/scripts/decode_latents.py:184-184]().
    - If `vae_tiling` is enabled, a `DimensionSizeConfig` and `TileSizeConfig` are created using default spatial (512px) and temporal (128 frames) parameters [packages/ltx-trainer/scripts/decode_latents.py:189-195]().
    - The `vae.decode` function is called with these latents [packages/ltx-trainer/scripts/decode_latents.py:197-198]().
    - The resulting pixels are saved as an MP4 using `save_video` [packages/ltx-trainer/scripts/decode_latents.py:205-205]().

4. **Audio Decoding** (if `--with-audio`):
    - Audio latents are loaded [packages/ltx-trainer/scripts/decode_latents.py:215-215]().
    - The `audio_vae.decode` method produces a latent representation [packages/ltx-trainer/scripts/decode_latents.py:217-217]().
    - The `vocoder.decode` method converts this into a raw waveform [packages/ltx-trainer/scripts/decode_latents.py:218-218]().
    - The waveform is saved as a WAV file [packages/ltx-trainer/scripts/decode_latents.py:226-227]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:101-228]()

---

## Tiling Configurations

For high-resolution videos that exceed VRAM, the script supports tiling during video decoding. The default tiling parameters are:

| Parameter | Default Value | Constraints |
|-----------|---------------|-------------|
| `tile_size_pixels` | 512 | ≥64, divisible by 32 [packages/ltx-trainer/scripts/decode_latents.py:42-42]() |
| `tile_overlap_pixels` | 128 | divisible by 32 [packages/ltx-trainer/scripts/decode_latents.py:43-43]() |
| `tile_size_frames` | 128 | ≥16, divisible by 8 [packages/ltx-trainer/scripts/decode_latents.py:44-44]() |
| `tile_overlap_frames` | 24 | divisible by 8 [packages/ltx-trainer/scripts/decode_latents.py:45-45]() |

These are applied via the `DimensionSizeConfig` and `TileSizeConfig` classes from `ltx_core.model.video_vae` [packages/ltx-trainer/scripts/decode_latents.py:189-195]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:42-45](), [packages/ltx-trainer/scripts/decode_latents.py:189-195]()

---

## Common Debugging Scenarios

### Verifying Preprocessing Quality
Run the script on a subset of your precomputed latents. If the decoded video looks significantly worse than the original (e.g., severe blocking or color shifts), check if the VAE used during `process_dataset.py` matches the one used for decoding.

### Diagnosing Audio Distortion
If the audio in the decoded WAV file is distorted, verify that the `Vocoder` weights were correctly loaded from the checkpoint. The script specifically checks for the presence of the `audio_vae` and `vocoder` before attempting audio decoding [packages/ltx-trainer/scripts/decode_latents.py:153-155]().

### Out-of-Memory (OOM) Errors
If decoding fails with OOM, ensure the `--vae-tiling` flag is enabled [packages/ltx-trainer/scripts/decode_latents.py:235-235](). This activates the tiled decoding logic in `_process_file` [packages/ltx-trainer/scripts/decode_latents.py:189-198]().

**Sources:** [packages/ltx-trainer/scripts/decode_latents.py:153-155](), [packages/ltx-trainer/scripts/decode_latents.py:189-198](), [packages/ltx-trainer/scripts/decode_latents.py:235-235]()

---

# Page: Inference and Caption Scripts

# Inference and Caption Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/.gitignore](packages/ltx-trainer/.gitignore)
- [packages/ltx-trainer/README.md](packages/ltx-trainer/README.md)
- [packages/ltx-trainer/docs/quick-start.md](packages/ltx-trainer/docs/quick-start.md)
- [packages/ltx-trainer/docs/troubleshooting.md](packages/ltx-trainer/docs/troubleshooting.md)

</details>



This page documents the utility scripts provided in the `ltx-trainer` package for generating content with trained models, automatically captioning datasets, and performing scene detection for video preprocessing.

## Inference CLI

The `inference.py` script is the primary command-line interface for running generation using trained models, including support for LoRA adapters and IC-LoRA conditioning. It serves as a bridge between the training outputs and the `ltx-pipelines` execution environment.

### Implementation and Data Flow
The script initializes a generation pipeline by loading model components (Transformer, VAE, Text Encoder) and applying any specified LoRA weights. It supports both single-stage and two-stage generation workflows, as well as the specialized DFR (Diffusion Fidelity Rendering) path.

**Key Components:**
- **`SingleGPUModelBuilder`**: Responsible for instantiating the model components on a single device [packages/ltx-trainer/scripts/inference.py:280-285]().
- **`Pipeline Factory`**: Selects the appropriate pipeline (e.g., `TI2VidTwoStagesPipeline`, `DistilledPipeline`) based on the input arguments and model configuration [packages/ltx-trainer/scripts/inference.py:340-350]().
- **`STG/CFG Guiders`**: Manages Spatio-Temporal Guidance and Classifier-Free Guidance during the sampling process [packages/ltx-trainer/scripts/inference.py:380-395]().

### Inference Data Flow
The following diagram illustrates the flow from CLI arguments to the final generated output.

**Inference Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        A["inference.py main()"] --> B["parse_args"]
    end

    subgraph "Model Loading Space"
        B --> C["SingleGPUModelBuilder"]
        C --> D["load_safetensors"]
        D --> E["apply_lora_weights"]
    end

    subgraph "Pipeline Execution"
        E --> F["TI2VidTwoStagesPipeline"]
        F --> G["PromptEncoder (Gemma)"]
        G --> H["DiffusionStage (Stage 1)"]
        H --> I["LatentUpsampler (Stage 2)"]
        I --> J["VideoDecoder (VAE)"]
    end

    subgraph "Output"
        J --> K["export_to_video"]
    end
```
Sources: [packages/ltx-trainer/scripts/inference.py:270-450](), [packages/ltx-trainer/docs/quick-start.md:121-124]()

---

## Automatic Video Captioning

The `caption_videos.py` script automates the generation of structured captions for video datasets using multimodal LLMs. This is a critical step in the dataset preparation pipeline described in the [Quick Start Guide](docs/quick-start.md) [packages/ltx-trainer/docs/quick-start.md:64-65]().

### Core Features
- **Multimodal Support**: Processes both visual frames and audio streams (including speech transcription) [packages/ltx-trainer/src/ltx_trainer/captioning.py:32-36]().
- **Backends**: Supports local execution via `Qwen3-Omni-30B-A3B-Thinking` (via vLLM) and cloud-based processing via `Gemini Flash 3.5` [packages/ltx-trainer/src/ltx_trainer/captioning.py:109-110]().
- **Parallelization**: Supports `num_workers` for concurrent API calls when using cloud backends like Gemini [packages/ltx-trainer/scripts/caption_videos.py:86-98]().
- **Thinking Mode**: Supports Qwen3 chain-of-thought for increased caption detail via the `--enable-thinking` flag [packages/ltx-trainer/scripts/caption_videos.py:25-26]().
- **Memory Management**: Uses `free_gpu_memory` to clear CUDA cache and run garbage collection between heavy operations [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-27]().

### Caption Structure and Instructions
The script uses predefined instructions to ensure consistent prose. For videos, it instructs the model to describe shot types, characters, environments, and all audio (dialogue, music, sounds) in a single continuous paragraph [packages/ltx-trainer/src/ltx_trainer/captioning.py:32-61]().

**Captioning System Architecture**
```mermaid
graph TD
    subgraph "ltx_trainer.captioning"
        A["create_captioner()"] --> B["QwenOmniCaptioner"]
        A --> C["GeminiFlashCaptioner"]
        B -- "vLLM HTTP" --> D["Local vLLM Server"]
        C -- "Cloud API" --> E["Google Gemini API"]
    end

    subgraph "Data Entities"
        F["DEFAULT_VIDEO_CAPTION_INSTRUCTION"]
        G["DEFAULT_IMAGE_CAPTION_INSTRUCTION"]
    end

    B --> F
    B --> G
```
Sources: [packages/ltx-trainer/src/ltx_trainer/captioning.py:32-121](), [packages/ltx-trainer/scripts/caption_videos.py:47-53]()

### Captioning Implementation
The script uses a `ThreadPoolExecutor` to manage parallel requests and a `SAVE_INTERVAL` (default 5) to ensure progress is cached periodically [packages/ltx-trainer/scripts/caption_videos.py:58-59](). It calculates relative paths for media files to ensure dataset portability [packages/ltx-trainer/scripts/caption_videos.py:152-153]().

**Captioning Execution Logic**
```mermaid
graph LR
    subgraph "Input Processing"
        A["_get_media_files"] --> B["_load_existing_captions"]
    end

    subgraph "Processing Loop"
        B --> C["ThreadPoolExecutor"]
        C --> D["MediaCaptioningModel.caption()"]
        D --> E["QwenOmniCaptioner / GeminiFlashCaptioner"]
    end

    subgraph "Persistence"
        E --> F["_save_captions"]
        F --> G["JSON/CSV/JSONL/TXT Output"]
    end
```
Sources: [packages/ltx-trainer/scripts/caption_videos.py:68-188](), [packages/ltx-trainer/src/ltx_trainer/captioning.py:113-121]()

---

## Video Scene Splitting

The `split_scenes.py` script is a preprocessing utility used to segment long videos into shorter, semantically consistent clips suitable for training. This helps in creating high-quality datasets by ensuring each training sample contains a single continuous shot [packages/ltx-trainer/docs/quick-start.md:61-62]().

### Detection Algorithms
It leverages `PySceneDetect` and supports several detection modes:
- **Content**: Detects abrupt changes in content.
- **Adaptive**: Better for fast-moving scenes or camera pans.
- **Threshold**: Uses intensity changes.

### Usage and Filtering
The script allows filtering scenes by duration using the `--filter-shorter-than` flag, preventing the inclusion of flicker or transition artifacts in the training set [packages/ltx-trainer/docs/quick-start.md:62]().

| Argument | Description |
| :--- | :--- |
| `--detector` | Selection of `content`, `adaptive`, or `threshold`. |
| `--threshold` | Sensitivity of the scene change detection. |
| `--max-scenes` | Limit the number of clips generated per input file. |
| `--filter-shorter-than` | Minimum duration (e.g., "5s") for a clip to be saved. |

Sources: [packages/ltx-trainer/docs/quick-start.md:61-62](), [packages/ltx-trainer/README.md:15-21]()

---

## Utility Script Summary Table

| Script | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `inference.py` | Generate video/audio from prompts or images. | `ltx-core`, `ltx-pipelines` |
| `caption_videos.py` | Auto-generate structured dataset captions. | `vLLM` or `google-generativeai` |
| `split_scenes.py` | Segment long videos into training clips. | `scenedetect` |
| `process_dataset.py` | Pre-compute latents for faster training. | `ltx-core` VAE/Text Encoder |

Sources: [packages/ltx-trainer/docs/quick-start.md:50-72](), [packages/ltx-trainer/scripts/caption_videos.py:4-27](), [packages/ltx-trainer/README.md:11-25]()

---

# Page: Flexible Training Strategy

# Flexible Training Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



The Flexible Training Strategy is the unified conditioning framework for LTX-2. It replaces legacy, specialized strategies (like `TextToVideoStrategy` or `VideoToVideoStrategy`) with a generalized system where all training modes—including Image-to-Video (I2V), Video Inpainting, Outpainting, and Cross-Modal (Audio/Video) tasks—are expressed through configuration rather than unique code paths [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:15-20]().

## Architecture Overview

The strategy system utilizes the **Strategy Pattern** to decouple training logic from the core `LtxvTrainer` loop [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100](). While specialized strategies can still be implemented, the `FlexibleStrategy` is designed to handle nearly all conditioning scenarios through a combination of `ModalityConfig` and `IntrinsicConditionBase` [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:22-35]().

### Strategy Data Flow

The `LtxvTrainer` interacts with a `TrainingStrategy` to transform raw dataset batches into structured inputs for the transformer.

**Training Strategy Execution Flow**
```mermaid
sequenceDiagram
    participant T as "LtxvTrainer"
    participant S as "TrainingStrategy (FlexibleStrategy)"
    participant TS as "TimestepSampler"
    participant M as "LTX-2 Transformer"

    T->>S: "get_data_sources()"
    Note over S: "Returns required directories<br/>(latents, conditions, etc.)"
    
    T->>T: "Load Batch from Dataset"
    
    T->>S: "prepare_training_inputs(batch, timestep_sampler)"
    S->>TS: "sample_for(latents)"
    S->>S: "Apply noise via Flow Matching"
    S->>S: "Apply IntrinsicConditionBase (Masks/Crops)"
    S-->>T: "Return ModelInputs"
    
    T->>M: "forward(video=ModelInputs.video, audio=ModelInputs.audio)"
    M-->>T: "Return predictions (video_pred, audio_pred)"
    
    T->>S: "compute_loss(video_pred, audio_pred, ModelInputs)"
    S->>S: "Apply video_loss_mask & audio_loss_mask"
    S-->>T: "Return unreduced loss tensor [B]"
```
Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:68-118](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:255-275]()

## Key Classes and Interfaces

### TrainingStrategy Base Class
The `TrainingStrategy` abstract base class defines the interface for preparing inputs and computing loss [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:68-72]().

| Method | Role |
| :--- | :--- |
| `get_data_sources()` | Maps directory names in `preprocessed_data_root` to dataset keys [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:41-49](). |
| `prepare_training_inputs()` | Patchifies latents, samples timesteps, applies noise, and constructs `Modality` objects [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:83-101](). |
| `compute_loss()` | Calculates MSE loss using `video_loss_mask` and `audio_loss_mask` [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:103-118](). |
| `_get_video_positions()` | Generates 3D spatiotemporal position embeddings using `VideoLatentPatchifier` [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:129-170](). |

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:68-170]()

### ModelInputs and Modality
`ModelInputs` is the primary container passed from the strategy to the model. It encapsulates the multi-modal state of the current training step [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66]().

**Entity Association: Data to Modality**
```mermaid
graph TD
    subgraph "Natural Language Space"
        VideoData["Video Latents & Timing"]
        AudioData["Audio Latents & Timing"]
        Targets["Ground Truth (Velocity)"]
    end

    subgraph "Code Entity Space"
        M_Vid["Modality (Video)"]
        M_Aud["Modality (Audio)"]
        MI["ModelInputs"]
        VP["VideoLatentPatchifier"]
        AP["AudioPatchifier"]
        VLM["video_loss_mask"]
    end

    VideoData --> VP
    AudioData --> AP
    VP --> M_Vid
    AP --> M_Aud
    M_Vid --> MI
    M_Aud --> MI
    Targets --> MI
    VLM --> MI
```
Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-66](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:80-81]()

## Flexible Strategy Components

The `FlexibleStrategy` uses configuration to define how different modalities interact.

### Modality Configuration
The `ModalityConfig` (for video or audio) determines if a modality is being trained or used as a condition:
- **`is_generated`**: If `True`, the modality is noised, passed to the model, and contributes to the loss [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:25-25]().
- **Conditioning**: If `is_generated` is `False`, the modality is kept clean and acts as a prompt for the other modality (e.g., Audio-to-Video) [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:115-125]().

### IntrinsicConditionBase
This class handles spatial and temporal conditioning within a generated modality:
- **`first_frame`**: Samples a probability to keep the first frame of a video clean [packages/ltx-trainer/src/ltx_trainer/config.py:36-43]().
- **`prefix` / `suffix`**: Used for video extension by keeping temporal segments clean [packages/ltx-trainer/src/ltx_trainer/config.py:45-85]().
- **`mask`**: Supports inpainting by using a mask latent to define clean vs. noised regions [packages/ltx-trainer/src/ltx_trainer/config.py:97-110]().
- **`spatial_crop`**: Supports outpainting by noising only specific spatial regions [packages/ltx-trainer/src/ltx_trainer/config.py:87-95]().
- **`reference`**: Supports IC-LoRA style concatenation for video-to-video tasks [packages/ltx-trainer/src/ltx_trainer/config.py:112-127]().

## Implementation Details

### Input Preparation Flow
1.  **Patchification**: Latents are converted from `[B, C, F, H, W]` to sequence format `[B, L, C]` using `VideoLatentPatchifier` [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:129-140]().
2.  **Noise Application**: Following flow matching, noisy latents are calculated as $x_t = (1 - \sigma)x_0 + \sigma \epsilon$ [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:87-95]().
3.  **Conditioning Override**: For tokens marked as conditioning (e.g., first frame or mask), the noisy latents are replaced with clean latents within the `prepare_training_inputs` call [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:80-100]().
4.  **Target Calculation**: Targets are calculated as $\epsilon - x_0$ (velocity) [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:97-97]().

### Loss Masking
The `video_loss_mask` and `audio_loss_mask` are boolean tensors where `True` indicates tokens that contribute to the loss. Tokens used for conditioning (like the clean first frame or reference IC-LoRA tokens) are set to `False` in this mask to prevent the model from being penalized for reconstructing provided information [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:128-140]().

Sources: [packages/ltx-trainer/src/ltx_trainer/training_strategies/base_strategy.py:53-65](), [packages/ltx-trainer/src/ltx_trainer/training_strategies/flexible.py:80-145](), [packages/ltx-trainer/src/ltx_trainer/config.py:147-173]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/.gitignore](packages/ltx-trainer/.gitignore)
- [packages/ltx-trainer/README.md](packages/ltx-trainer/README.md)
- [packages/ltx-trainer/docs/quick-start.md](packages/ltx-trainer/docs/quick-start.md)
- [packages/ltx-trainer/docs/troubleshooting.md](packages/ltx-trainer/docs/troubleshooting.md)

</details>



This document provides solutions to common issues encountered during LTX-2 model training. It focuses on technical failures, configuration errors, and performance problems specific to the `ltx-trainer` package, including updates for LTX 2.5 split checkpoints and Gemma 4 requirements.

For general setup and installation issues, see [Installation and Setup](). For training configuration details, see [Configuration System](). For memory optimization strategies beyond troubleshooting, see [Memory Optimization]().

## Memory and VRAM Issues

Memory management is the most crucial aspect of successful training with LTX-2. The model requires careful resource allocation across transformer, VAE, and text encoder components [packages/ltx-trainer/docs/troubleshooting.md:5-7]().

### Memory Error Decision Tree

```mermaid
graph TB
    [OOM_Node] --> [CheckPhase]
    
    subgraph "Error Phases"
    [CheckPhase] -->|"Loading models"| [Init]
    [CheckPhase] -->|"Processing batch"| [Forward]
    [CheckPhase] -->|"Computing gradients"| [Backward]
    [CheckPhase] -->|"Generating videos"| [Valid]
    end
    
    subgraph "Initialization Solutions"
    [Init] --> [InitSol1]
    [Init] --> [InitSol2]
    [Init] --> [InitSol3]
    end
    
    subgraph "Forward Pass Solutions"
    [Forward] --> [ForwardSol1]
    [Forward] --> [ForwardSol2]
    [Forward] --> [ForwardSol3]
    [Forward] --> [ForwardSol4]
    end
    
    subgraph "Backward Pass Solutions"
    [Backward] --> [BackwardSol1]
    [Backward] --> [BackwardSol2]
    [Backward] --> [BackwardSol3]
    end
    
    subgraph "Validation Solutions"
    [Valid] --> [ValidSol1]
    [Valid] --> [ValidSol2]
    [Valid] --> [ValidSol3]
    end

    [OOM_Node] ["OutOfMemoryError During Training"]
    [CheckPhase] {"Error Phase?"}
    [Init] ["Initialization Phase: Model loading"]
    [Forward] ["Forward Pass: Batch processing"]
    [Backward] ["Backward Pass: Gradient computation"]
    [Valid] ["Validation Phase: Video generation"]
    
    [InitSol1] ["Enable 8-bit text encoder: load_text_encoder_in_8bit"]
    [InitSol2] ["Enable quantization: int8-quanto/fp8-quanto"]
    [InitSol3] ["Reduce LoRA rank: rank 16 or 32"]
    
    [ForwardSol1] ["Reduce batch_size: Start with 1"]
    [ForwardSol2] ["Enable gradient_checkpointing"]
    [ForwardSol3] ["Use 8-bit optimizer: adamw8bit"]
    [ForwardSol4] ["Increase gradient_accumulation_steps"]
    
    [BackwardSol1] ["Enable gradient_checkpointing"]
    [BackwardSol2] ["Reduce LoRA rank"]
    [BackwardSol3] ["Use mixed_precision: fp16"]
    
    [ValidSol1] ["Offload optimizer state: offload_optimizer_during_validation"]
    [ValidSol2] ["Reduce inference_steps"]
    [ValidSol3] ["Generate fewer samples"]
```

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:5-100]()

### Configuration Parameters for Memory Optimization

| Parameter | Location | Effect | Memory Savings | Performance Impact |
|-----------|----------|--------|----------------|-------------------|
| `load_text_encoder_in_8bit` | `AccelerationConfig` | Load Gemma text encoder in 8-bit precision [packages/ltx-trainer/docs/troubleshooting.md:25-32]() | ~45% of encoder | Minimal |
| `quantization: "int8-quanto"` | `AccelerationConfig` | Use quantization (int8, int4, fp8) [packages/ltx-trainer/docs/troubleshooting.md:73-80]() | Significant (~50%) | 5-10% slower |
| `offload_optimizer_during_validation` | `AccelerationConfig` | Offload AdamW state to CPU during sampling [packages/ltx-trainer/docs/troubleshooting.md:91-99]() | Significant during val | One-time overhead per val |
| `enable_gradient_checkpointing` | `OptimizationConfig` | Trade training speed for memory [packages/ltx-trainer/docs/troubleshooting.md:16-23]() | ~40-60% | 20-30% slower |
| `optimizer_type: "adamw8bit"` | `OptimizationConfig` | Use 8-bit AdamW optimizer [packages/ltx-trainer/docs/troubleshooting.md:82-89]() | ~75% of state | Minimal |
| `rank: 16` | `LoraConfig` | Reduce LoRA rank for lower capacity/memory [packages/ltx-trainer/docs/troubleshooting.md:12]() | Scales with rank | Lower capacity |
| `batch_size: 1` | `OptimizationConfig` | Minimum batch size [packages/ltx-trainer/docs/troubleshooting.md:38-45]() | Scales linearly | Use grad accum |

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:14-99]()

### Low VRAM Configuration Stack

For GPUs with 32GB VRAM (e.g., RTX 5090), the trainer provides a pre-configured stack: `configs/t2v_lora_low_vram.yaml` [packages/ltx-trainer/docs/troubleshooting.md:9-12]().

```yaml
# Summary of optimizations in low VRAM config
acceleration:
  load_text_encoder_in_8bit: true
  quantization: "int8-quanto"

optimization:
  enable_gradient_checkpointing: true
  optimizer_type: "adamw8bit"
  batch_size: 1
  gradient_accumulation_steps: 4
```

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:9-12](), [packages/ltx-trainer/docs/quick-start.md:17-19]()

## Configuration and Compatibility Errors

### Checkpoint Layout and Path Failures

LTX-2 support two primary checkpoint layouts: **Unified** (single file) and **Split** (multi-file). Misconfiguring these is a common source of errors [packages/ltx-trainer/docs/troubleshooting.md:125-151]().

```mermaid
graph TB
    [LoadConfig] --> [ParseYAML]
    
    subgraph "Validation Logic"
    [ParseYAML] --> [ValidateModel]
    [ParseYAML] --> [ValidateStrategy]
    end
    
    subgraph "Failure Cases"
    [ValidateModel] -.->|"Unified but missing Gemma dir"| [E1]
    [ValidateModel] -.->|"Split but missing VAE paths"| [E2]
    [ValidateModel] -.->|"Gemma version mismatch"| [E3]
    [ValidateStrategy] -.->|"Frame count % T != 1"| [E4]
    end

    [LoadConfig] ["scripts/train.py Entry Point"]
    [ParseYAML] ["LtxvTrainingConfig YAML Parser"]
    [ValidateModel] ["ModelConfig Validation"]
    [ValidateStrategy] ["TrainingStrategy Validation"]
    
    [E1] ["ValueError: text_encoder_path must be a directory for unified checkpoints"]
    [E2] ["ValueError: transformer carries no video VAE; name components explicitly"]
    [E3] ["RuntimeError: Gemma source mismatch (LTX 2.5 requires Gemma 4)"]
    [E4] ["ValueError: frames must satisfy (frames - 1) % T == 0"]
```

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:125-161](), [packages/ltx-trainer/docs/quick-start.md:94-115]()

### Common Configuration Error Reference

| Error Message | Root Cause | Solution |
|--------------|------------|----------|
| `is the transformer of a split checkpoint pack and carries no video VAE` | `model_path` points to a split transformer without VAE weights | Provide `video_vae_path` and `audio_vae_path` in config [packages/ltx-trainer/docs/troubleshooting.md:142-151]() |
| `Gemma version mismatch` | Incompatible Gemma root for the model version | Use LTX-specific Gemma 4 for LTX 2.5; do not reuse Gemma 3 from LTX-2.3 [packages/ltx-trainer/docs/troubleshooting.md:155-161]() |
| `Model path does not exist` | URL provided or path invalid | LTX-2 requires local paths; URLs are not supported [packages/ltx-trainer/docs/troubleshooting.md:181-194]() |
| `frames must satisfy (frames - 1) % T == 0` | Invalid temporal dimension for VAE | Use `frames % T == 1`. For default `T=8`, valid: 1, 9, 17, 25, 33, 49, etc. [packages/ltx-trainer/docs/troubleshooting.md:196-207]() |
| `No module named 'ltx_trainer'` | Python env not configured | Use `uv run` to execute scripts [packages/ltx-trainer/docs/troubleshooting.md:109-123]() |

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:107-207]()

## Data Preprocessing Failures

### Preprocessing Pipeline Issues

1.  **Version Mismatches:** Caption features in `conditions/` are specific to the Gemma version. When moving from LTX-2.3 to LTX 2.5, you **must** recompute preprocessed data using the `--overwrite` flag [packages/ltx-trainer/docs/troubleshooting.md:163-179]().
2.  **Memory OOM during Preprocessing:** If `process_dataset.py` fails, reduce the `--resolution-buckets` or process fewer frames [packages/ltx-trainer/docs/troubleshooting.md:55-71]().
3.  **VAE Alignment:** Preprocessing spatial dimensions must be divisible by the VAE spatial factor (default 32) [packages/ltx-trainer/docs/troubleshooting.md:206-207]().

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:55-71](), [packages/ltx-trainer/docs/troubleshooting.md:163-179](), [packages/ltx-trainer/docs/quick-start.md:77-80]()

## Training Loop and Quality Failures

### Performance and Convergence Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Slow Training | High iteration time | Use `torch.compile` via `accelerate launch --config_file configs/accelerate/ddp_compile.yaml` [packages/ltx-trainer/docs/troubleshooting.md:220-225]() |
| Poor Quality | Validation artifacts | Use conditioned validation (e.g., `first_frame`) rather than pure text-to-video for better stability [packages/ltx-trainer/docs/troubleshooting.md:231-237]() |
| Temporal Flicker | Lack of coherence | Ensure `stg_scale` and `stg_blocks` are set correctly in `ValidationConfig` [packages/ltx-trainer/docs/troubleshooting.md:237]() |
| OOM during Validation | Crash at end of epoch | Enable `offload_optimizer_during_validation: true` [packages/ltx-trainer/docs/troubleshooting.md:91-103]() |

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:91-103](), [packages/ltx-trainer/docs/troubleshooting.md:208-237]()

## Debugging Utilities

### Debugging Tool Code Entity Map

```mermaid
graph TB
    [DecodeScript] --> [LoadModels]
    [LoadModels] --> [DecodeLatents]
    
    subgraph "Code Entities"
    [DecodeScript] ["scripts/decode_latents.py"]
    [LoadModels] ["SingleGPUModelBuilder / StreamingModelBuilder"]
    [DecodeLatents] ["VideoDecoder / AudioDecoder / Vocoder"]
    end
    
    subgraph "External Monitoring"
    [NvidiaSMI] ["nvidia-smi --loop=5"]
    [WandB] ["WandB Validation Artifacts"]
    end
```

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:239-263]()

### Verifying Preprocessed Data

Before starting a long training run, decode a few latents to ensure the preprocessing was successful:

```bash
# Verify video and audio latents
uv run python scripts/decode_latents.py \
    path/to/precomputed/latents \
    debug_output_dir \
    --model-path /path/to/model.safetensors \
    --with-audio
```

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:246-263]()

---

# Page: Train-Model Agent Skill

# Train-Model Agent Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/.gitignore](packages/ltx-trainer/.gitignore)
- [packages/ltx-trainer/README.md](packages/ltx-trainer/README.md)
- [packages/ltx-trainer/docs/quick-start.md](packages/ltx-trainer/docs/quick-start.md)
- [packages/ltx-trainer/docs/troubleshooting.md](packages/ltx-trainer/docs/troubleshooting.md)

</details>



The **Train-Model Agent Skill** is an AI-driven orchestrator located in `.claude/skills/train-model/` designed to automate the complex, multi-stage process of training or fine-tuning LTX-2 models. It abstracts the manual execution of scripts, configuration management, and hardware optimization into a guided workflow.

The skill serves as a bridge between high-level user intent (e.g., "I want to train a LoRA for cinematic drone shots") and the technical execution requirements of the `ltx-trainer` package [packages/ltx-trainer/README.md:26-30]().

## Workflow Architecture

The agent follows a 9-phase linear workflow to ensure data integrity and resource efficiency before committing to expensive compute operations.

### 1. Intent & Mode Selection
The agent identifies the training goal and maps it to one of the supported LTX-2 training modes (T2V, I2V, IC-LoRA, etc.) [packages/ltx-trainer/docs/quick-start.md:140-155](). It references the `training-modes.md` documentation to determine if the user's dataset contains the necessary components (e.g., masks for inpainting or reference videos for IC-LoRA) [packages/ltx-trainer/docs/quick-start.md:50-54]().

### 2. Probe & Ask
The agent inspects the environment to locate:
- **Model Checkpoints**: Locates the `.safetensors` file [packages/ltx-trainer/docs/quick-start.md:9-12]().
- **Text Encoder**: Locates the Gemma model directory or packed text encoder [packages/ltx-trainer/docs/quick-start.md:12-15]().
- **Hardware**: Checks available VRAM to select between standard and low-VRAM profiles [packages/ltx-trainer/docs/troubleshooting.md:9-12]().

### 3. Plan & Workspace Layout
The agent establishes a convention-based workspace. By default, it uses the following structure to ensure reproducibility:
- `datasets/`: Raw source media [packages/ltx-trainer/.gitignore:1-1]().
- `outputs/`: Training logs, checkpoints, and validation samples [packages/ltx-trainer/.gitignore:2-2]().
- `.precomputed/`: Latents and embeddings generated during preprocessing [packages/ltx-trainer/docs/quick-start.md:73-74]().

### 4. Dataset Validation & Preprocessing
The agent automates the execution of `process_dataset.py` [packages/ltx-trainer/docs/quick-start.md:67-72](). It calculates appropriate resolution buckets (e.g., `960x544x49`) based on the target training mode and hardware constraints.

### 5. Sanity Check & Autotune
Before launching the full trainer, the agent performs:
- **Resolution Checks**: Ensures frames satisfy the `(frames - 1) % T == 0` requirement (where T=8 for the default VAE) [packages/ltx-trainer/docs/troubleshooting.md:196-200]().
- **Config Autotuning**: If VRAM is limited (~32GB), it automatically injects `optimization.enable_gradient_checkpointing: true` and `acceleration.load_text_encoder_in_8bit: true` [packages/ltx-trainer/docs/troubleshooting.md:16-32]().

### 6. Launch & Monitor
The agent invokes `scripts/train.py` [packages/ltx-trainer/docs/quick-start.md:121-123](). For multi-GPU environments, it utilizes `accelerate launch` with pre-configured YAMLs like `ddp_compile.yaml` [packages/ltx-trainer/docs/troubleshooting.md:222-225]().

### 7. Post-Train Validation
After training, the agent assists in reviewing the `outputs/` directory, specifically focusing on validation samples generated to ensure the LoRA has captured the intended style or motion [packages/ltx-trainer/docs/quick-start.md:104-104]().

---

## Natural Language to Code Mapping

The following diagrams illustrate how the Agent Skill translates high-level concepts into specific code entities and file system operations.

### Training Orchestration Flow
This diagram shows how the agent bridges user intent to the execution of `LtxvTrainer`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["User: 'Train a LoRA for 32GB GPU'"]
    end

    subgraph "AgentSkillLogic"
        ["ModeSelector (T2V/I2V/IC-LoRA)"]
        ["HardwareProfiler (VRAM Check)"]
        ["ConfigGenerator"]
    end

    subgraph "CodeEntitySpace (ltx-trainer)"
        ["scripts/train.py"]
        ["LtxTrainerConfig class"]
        ["LtxvTrainer class"]
    end

    ["User: 'Train a LoRA for 32GB GPU'"] --> ["ModeSelector (T2V/I2V/IC-LoRA)"]
    ["ModeSelector (T2V/I2V/IC-LoRA)"] --> ["HardwareProfiler (VRAM Check)"]
    ["HardwareProfiler (VRAM Check)"] --> ["ConfigGenerator"]
    ["ConfigGenerator"] -- "Writes configs/t2v_lora_low_vram.yaml" --> ["scripts/train.py"]
    ["scripts/train.py"] -- "Instantiates" --> ["LtxTrainerConfig class"]
    ["LtxTrainerConfig class"] -- "Passed to" --> ["LtxvTrainer class"]
```
**Sources:** [packages/ltx-trainer/docs/quick-start.md:44-48](), [packages/ltx-trainer/docs/troubleshooting.md:9-12](), [packages/ltx-trainer/README.md:26-30]()

### Data Preprocessing Pipeline
This diagram maps the "Dataset" phase of the agent workflow to the underlying scripts and data structures.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ["'My Video Folder'"]
    end

    subgraph "AgentAutomation"
        ["scripts/split_scenes.py"]
        ["scripts/caption_videos.py"]
        ["scripts/process_dataset.py"]
    end

    subgraph "FileSystemSpace"
        ["dataset.json (Metadata)"]
        [".precomputed/latents/"]
        [".precomputed/embeddings/"]
    end

    ["'My Video Folder'"] --> ["scripts/split_scenes.py"]
    ["scripts/split_scenes.py"] --> ["scripts/caption_videos.py"]
    ["scripts/caption_videos.py"] --> ["dataset.json (Metadata)"]
    ["dataset.json (Metadata)"] --> ["scripts/process_dataset.py"]
    ["scripts/process_dataset.py"] --> [".precomputed/latents/"]
    ["scripts/process_dataset.py"] --> [".precomputed/embeddings/"]
```
**Sources:** [packages/ltx-trainer/docs/quick-start.md:57-74](), [packages/ltx-trainer/README.md:26-30]()

---

## Hardware Profiles & Optimization

The agent skill automatically selects optimization parameters based on the detected hardware profile.

| Feature | High VRAM (80GB+) | Low VRAM (~32GB) | Code Reference |
| :--- | :--- | :--- | :--- |
| **Quantization** | None (FP16/BF16) | `int8-quanto` | [packages/ltx-trainer/docs/troubleshooting.md:79]() |
| **Text Encoder** | Full Precision | `load_text_encoder_in_8bit` | [packages/ltx-trainer/docs/troubleshooting.md:31]() |
| **Gradient Checkpointing** | Optional | `true` | [packages/ltx-trainer/docs/troubleshooting.md:22]() |
| **Optimizer** | `adamw` | `adamw8bit` | [packages/ltx-trainer/docs/troubleshooting.md:88]() |
| **Offloading** | Disabled | `offload_optimizer_during_validation` | [packages/ltx-trainer/docs/troubleshooting.md:99]() |

### Memory Management Implementation
When the agent detects a low-VRAM environment, it modifies the configuration to enable the offloading of optimizer state during validation cycles (once per interval) to prevent OOMs when the VAE decoder and AdamW state compete for GPU memory [packages/ltx-trainer/docs/troubleshooting.md:91-103]().

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:5-103](), [packages/ltx-trainer/docs/quick-start.md:16-19]()

---

## Troubleshooting Integration

The agent skill is programmed to recognize common failure modes documented in the troubleshooting guide and suggest immediate fixes:

1.  **Frame Constraint Violations**: If a user provides a dataset with incompatible frame counts, the agent explains the `frames % T == 1` requirement [packages/ltx-trainer/docs/troubleshooting.md:196-206]().
2.  **Gemma Version Mismatch**: The agent verifies that LTX 2.5 checkpoints are paired with the LTX-specific fine-tuned Gemma 4 root, not the vanilla Google version [packages/ltx-trainer/docs/troubleshooting.md:125-132](), [packages/ltx-trainer/docs/troubleshooting.md:155-161]().
3.  **Path Errors**: The agent ensures `model_path` points to local files, as URLs are not supported [packages/ltx-trainer/docs/troubleshooting.md:181-194]().
4.  **Legacy Data**: When switching versions (e.g., LTX-2.3 to 2.5), the agent prompts to recompute captions since embeddings are not interchangeable [packages/ltx-trainer/docs/troubleshooting.md:163-180]().

**Sources:** [packages/ltx-trainer/docs/troubleshooting.md:107-208](), [packages/ltx-trainer/docs/quick-start.md:77-80]()

---

# Page: LoRAs and Control Mechanisms

# LoRAs and Control Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py](packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py)
- [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py](packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py)

</details>



## Purpose and Scope

This document provides an overview of the Low-Rank Adaptation (LoRA) system in LTX-2, explaining the available LoRA types, their purposes, and how they integrate with the model architecture. LoRAs enable efficient fine-tuning and control mechanisms without modifying the full model weights.

For detailed information about specific LoRA types, see:
- [Distilled LoRA](#6.1) — Fast Stage 2 refinement and distilled sigma schedules.
- [IC-LoRAs for Control](#6.2) — Union control, inpainting, and reference conditioning.
- [Camera Control LoRAs](#6.3) — Cinematic movement adapters (dolly, jib, static).

For information about training custom LoRAs, see [Video Generation Modes](#5.5.1). For details on the LoRA fusion implementation, see [Inference Optimization](#4.13).

## LoRA Overview

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning technique that adds trainable low-rank matrices to existing model weights. In LTX-2, LoRAs serve three primary purposes:

1. **Model Distillation** - The Distilled LoRA adapts the base model for faster inference.
2. **Image/Video Control** - IC-LoRAs enable conditioning on reference signals by appending reference tokens to the input stream via `VideoConditionByReferenceLatent` [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:162-170]().
3. **Camera Control** - Camera LoRAs add cinematic motion control to generated videos.

### LoRA Weight Structure

Each LoRA consists of two low-rank matrices that are multiplied together to form a delta that modifies the base model weights.

**LoRA Fusion Formula**: `fused_weight = original_weight + (lora_B @ lora_A) * strength`

Sources: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:44-60]()

## LoRA Categories

### 1. Distilled LoRA

The Distilled LoRA is used with the base (non-distilled) checkpoint to achieve faster inference while maintaining quality. It adapts the model for reduced-step generation, specifically for Stage 2 refinement using fixed sigma schedules like `STAGE_2_DISTILLED_SIGMAS` [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:35-37]().

| Property | Value |
|----------|-------|
| **Filename** | `ltx-2.3-22b-distilled-lora-384-1.1.safetensors` |
| **Required For** | `TI2VidTwoStagesPipeline`, `TI2VidOneStagePipeline` |
| **Not Required For** | `DistilledPipeline`, `ICLoraPipeline` |
| **Purpose** | Enable faster inference with fewer steps (e.g., 8 steps) |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:35-37](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:65-67]()

### 2. IC-LoRAs (In-Context LoRA)

IC-LoRAs enable control-based generation by conditioning on reference signals. These models are often trained with specific downscale factors, which the `ICLoraPipeline` reads from metadata using `read_lora_reference_downscale_factor` to ensure the reference video matches training conditions [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-38]().

| LoRA Type | Filename | Control Signal |
|-----------|----------|----------------|
| **Union Control** | `ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors` | Multi-modal control (edges, depth, etc.) |
| **Motion Track** | `ltx-2.3-22b-ic-lora-motion-track-control-ref0.5.safetensors` | Trajectory/Motion control |
| **Detailer** | `ltx-2-19b-ic-lora-detailer.safetensors` | High-frequency detail enhancement |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-50](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:152-172]()

### 3. Camera Control LoRAs

Camera Control LoRAs add cinematic camera movements to generation. They are applied as optional adapters during the model loading or inference phase.

| LoRA Type | Examples | Camera Movement |
|-----------|----------|-----------------|
| **Dolly** | Dolly In, Dolly Out | Forward/Backward movement |
| **Jib** | Jib Up, Jib Down | Vertical movement |
| **Static** | Static | Locked camera/No motion |

## Pipeline Integration

Different pipelines have different LoRA requirements and support:

### Pipeline-LoRA Compatibility Matrix

| Pipeline | Distilled LoRA | IC-LoRAs | Camera LoRAs |
|----------|----------------|----------|--------------|
| `TI2VidTwoStagesPipeline` | Required | Not used | Optional |
| `TI2VidOneStagePipeline` | Required | Not used | Optional |
| `DistilledPipeline` | Not used | Not used | Optional |
| `ICLoraPipeline` | Not used | Required (one) | Not used |

Sources: [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:59-68](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:103-124]()

## LoRA Fusion Implementation

LoRAs are applied to the base model through a fusion process that computes and adds weight deltas.

### Fusion Logic Flow
The following diagram illustrates how the `apply_loras` function in `fuse_loras.py` bridges the abstract concept of LoRA weights into the actual model state dict.

```mermaid
graph TB
    subgraph "Input Space"
        MODEL_SD["Model StateDict"]
        LORA_SDS["list[LoraStateDictWithStrength]"]
    end
    
    subgraph "ltx_core.loader.fuse_loras"
        ITER["apply_loras() loop"]
        PREP["_prepare_deltas()"]
        FUSE_OP["calculate_weight_float8_()"]
        BF16_OP["Standard bf16 add"]
    end
    
    subgraph "Model Weight Space"
        WEIGHT["transformer.blocks.N.attn.to_q"]
        LORA_A["prefix.lora_A.weight"]
        LORA_B["prefix.lora_B.weight"]
    end
    
    MODEL_SD --> ITER
    LORA_SDS --> ITER
    ITER --> PREP
    PREP --> LORA_A
    PREP --> LORA_B
    ITER --> BF16_OP
    BF16_OP --> WEIGHT
    ITER --> FUSE_OP
    FUSE_OP --> WEIGHT
```

### Key Functions

**`apply_loras`**: Main fusion function.
- Location: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:63-100]()
- Process: Iterates over model weights, computes LoRA deltas, and adds them to weights.

**`_prepare_deltas`**: Compute LoRA delta for a single weight.
- Location: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:44-60]()
- Extracts `lora_A.weight` and `lora_B.weight` for a given key prefix.
- Computes delta: `torch.matmul(lora_B * strength, lora_A)`.

**`calculate_weight_float8_`**: Special fusion for float8 weights.
- Location: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:38-41]()
- Uses custom kernels for efficient float8 operations.

Sources: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:1-101]()

## LoRA Storage and Identification

LoRAs are distributed as `.safetensors` files. The system identifies target layers by matching the prefix in the LoRA state dict to the model's weight keys. IC-LoRAs specifically include metadata about their spatial and temporal scaling.

### Entity Mapping Diagram

```mermaid
graph LR
    subgraph "LoRA File Entity (.safetensors)"
        LA["'transformer.blocks.0.attn.to_q.lora_A.weight'"]
        LB["'transformer.blocks.0.attn.to_q.lora_B.weight'"]
        META_DS["metadata: reference_downscale_factor"]
    end

    subgraph "LTXModel Entity"
        TQ["LTXModel.transformer.blocks[0].attn.to_q"]
    end

    subgraph "Code Logic (ltx_pipelines.iclora_utils)"
        FIND["_prepare_deltas()"]
        ADD["apply_loras()"]
        READ_META["read_lora_reference_downscale_factor()"]
        APPEND_COND["append_ic_lora_reference_video_conditionings()"]
    end

    LA --> FIND
    LB --> FIND
    FIND --> ADD
    ADD --> TQ
    META_DS --> READ_META
    READ_META --> APPEND_COND
```

Sources: [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:48-50](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-49](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:93-111]()

---

# Page: Distilled LoRA

# Distilled LoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/distilled.py](packages/ltx-pipelines/src/ltx_pipelines/distilled.py)

</details>



## Purpose and Scope

This document explains the Distilled LoRA adapter used in LTX-2's fast two-stage generation pipelines. The Distilled LoRA enables high-quality refinement of upsampled video latents in Stage 2 by reducing inference steps from the standard 30-40 down to just 4, while maintaining output quality. This document covers its purpose, technical implementation, and integration into the `DistilledPipeline`.

For information about other LoRA variants (IC-LoRA, Camera Control), see [IC-LoRAs for Control](6.2) and [Camera Control LoRAs](6.3). For the fast single-stage distilled model checkpoint, see [DistilledPipeline](4.5).

## Overview

The Distilled LoRA is a Low-Rank Adaptation trained specifically for Stage 2 refinement in two-stage generation workflows. Unlike general-purpose LoRAs, it is optimized to work with:

- **Upsampled latents from Stage 1**: Refines already-coherent video latents rather than generating from noise [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:246-278]().
- **Fixed sigma schedules**: Uses predefined `STAGE_2_DISTILLED_SIGMAS` for consistent behavior [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:37]().
- **Simplified guidance**: Operates using the `SimpleDenoiser` [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:10-18]().
- **Minimal inference steps**: Achieves quality refinement in 4 steps as defined by the distilled sigma constants [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:37]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:87-92](), [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:35-37]()

## Role in Two-Stage Generation Pattern

The Distilled LoRA is applied in Stage 2 of the `DistilledPipeline`, where it performs spatial refinement at full resolution. Stage 1 handles semantic generation at half resolution.

### Data Flow and Code Entity Mapping

The following diagram maps the conceptual two-stage flow to the specific code blocks and constants used in the distilled refinement process.

```mermaid
graph TB
    subgraph Stage1["Stage 1: Low-Res Generation"]
        S1Input["PromptEncoder"]
        S1Stage["DiffusionStage"]
        S1Sigmas["DISTILLED_SIGMAS"]
        
        S1Input --> S1Stage
        S1Sigmas --> S1Stage
    end
    
    subgraph InterStage["Inter-Stage Processing"]
        Upsampler["VideoUpsampler"]
        S1Stage --> Upsampler
    end
    
    subgraph Stage2["Stage 2: Distilled Refinement"]
        S2Stage["DiffusionStage"]
        S2Sigmas["STAGE_2_DISTILLED_SIGMAS"]
        SimpleDenoiser["SimpleDenoiser"]
        InitialLatent["upscaled_video_latent"]
        
        Upsampler --> InitialLatent
        InitialLatent --> S2Stage
        S2Sigmas --> S2Stage
        SimpleDenoiser --> S2Stage
    end
    
    S2Stage --> VDecoder["VideoDecoder"]
    VDecoder --> Final["Output Video"]
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:111-153](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:221-285](), [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:36-37]()

### Key Architectural Differences

| Aspect | Stage 1 (Generation) | Stage 2 (Refinement) |
|--------|----------------------|--------------------------|
| LoRA Applied | Base Distilled LoRAs | Distilled LoRA |
| Resolution | `width // 2`, `height // 2` | `width`, `height` |
| Input | Gaussian Noise | `upscaled_video_latent` |
| Inference Steps | 8 | 4 |
| Sigma Schedule | `DISTILLED_SIGMAS` | `STAGE_2_DISTILLED_SIGMAS` |
| Denoiser | `SimpleDenoiser` | `SimpleDenoiser` |
| Initial Latent | `None` | `upscaled_video_latent` |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:221-244](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:246-285](), [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:36-37]()

## Technical Implementation

### Pipeline Integration and Component Management

The `DistilledPipeline` manages the lifecycle of the transformer and its associated LoRAs through the `DiffusionStage` block [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:127-137](). This block handles the loading of weights and the application of LoRA adapters passed via `LoraPathStrengthAndSDOps` [ltx_core/loader/__init__.py]().

```mermaid
graph LR
    Pipe["DistilledPipeline"]
    
    subgraph Components["ltx_pipelines.utils.blocks"]
        Prompt["PromptEncoder"]
        Stage["DiffusionStage"]
        Upsampler["VideoUpsampler"]
        VDec["VideoDecoder"]
    end
    
    Pipe --> Prompt
    Pipe --> Stage
    Pipe --> Upsampler
    Pipe --> VDec
    
    Stage -->|"applies"| Lora["LoraPathStrengthAndSDOps"]
```

**Implementation Details:**

The pipeline initializes the `DiffusionStage` with the transformer checkpoint and the requested LoRAs [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:127-137]().

```python
self.stage = DiffusionStage.from_checkpoint(
    model_paths.transformer(),
    self.dtype,
    self.device,
    loras=tuple(loras),
    quantization=quantization,
    registry=registry,
    compilation_config=compilation_config,
    offload_mode=offload_mode,
    alloc_trim_strategy=alloc_trim_strategy,
)
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:127-137](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py]()

### Fixed Sigma Schedule

The Distilled LoRA is optimized for a specific sigma schedule defined in `STAGE_2_DISTILLED_SIGMAS`. This schedule is a subset of the primary distilled schedule, focusing on the final refinement steps where noise levels are lower [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:36-37]().

```python
# Noise schedule for the distilled pipeline.
DISTILLED_SIGMAS = [1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0]

# Reduced schedule for super-resolution stage 2 (subset of distilled values)
STAGE_2_DISTILLED_SIGMAS = [0.909375, 0.725, 0.421875, 0.0]
```

In the pipeline, these are cast to the appropriate device and dtype before being passed to the `DiffusionStage` call [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:253]().

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:36-37](), [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:253]()

### Simple Denoising Logic

Stage 2 uses the `SimpleDenoiser` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:270](). Unlike the `GuidedDenoiser` used in full non-distilled pipelines, the `SimpleDenoiser` provides a streamlined path for distilled models that do not require complex CFG (Classifier-Free Guidance) or STG (Spatio-Temporal Guidance) during the refinement phase [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:10-18]().

The `initial_latent` for Stage 2 is provided by the `VideoUpsampler` [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:246](), and the `noise_scale` is set to the first sigma in the schedule [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:279]().

```python
video_state, audio_state = self.stage(
    denoiser=SimpleDenoiser(video_context, audio_context),
    sigmas=stage_2_sigmas,
    noiser=noiser,
    width=width,
    height=height,
    frames=num_frames,
    fps=frame_rate,
    video=ModalitySpec(
        context=video_context,
        conditionings=stage_2_conditionings,
        noise_scale=stage_2_sigmas[0].item(),
        initial_latent=upscaled_video_latent,
    ),
    # ...
)
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/distilled.py:269-285](), [packages/ltx-pipelines/src/ltx_pipelines/utils/denoisers.py:10-18]()

## Usage and Performance

### Performance Characteristics

The Distilled LoRA achieves Stage 2 refinement in exactly 4 steps. Combined with an 8-step Stage 1, the entire two-stage generation process completes in 12 total denoising steps.

| Stage | Steps | Schedule | Purpose |
|-------|-------|----------|---------|
| Stage 1 | 8 | `DISTILLED_SIGMAS` | Low-res generation |
| Stage 2 | 4 | `STAGE_2_DISTILLED_SIGMAS` | High-res refinement |
| **Total** | **12** | | **Full Generation** |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/constants.py:36-37]()

---

# Page: IC-LoRAs for Control

# IC-LoRAs for Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py](packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py)
- [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py](packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py)

</details>



## Purpose and Scope

This document describes Image-Conditioned LoRAs (IC-LoRAs) for LTX-2, which enable video-to-video transformations using reference visual information. IC-LoRAs allow the model to generate videos that follow spatial structure from input images or videos, enabling applications like edge-guided generation (Canny), depth-guided generation, pose transfer, and detail enhancement.

The `ICLoraPipeline` handles the integration of these adapters, managing the appending of reference tokens to the transformer sequence and handling metadata such as downscale factors from checkpoints.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:60-68](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:1-3]()

---

## Overview

IC-LoRAs (Image-Conditioned LoRAs) are specialized Low-Rank Adaptation modules that condition the LTX-2 transformer on reference visual information extracted from input videos or images. Unlike standard LoRAs that only modify the model's weights for style or domain adaptation, IC-LoRAs enable the model to follow spatial structure from conditioning images during generation by injecting reference latents into the attention stream.

### Key Characteristics

| Aspect | IC-LoRAs | Standard LoRAs |
|--------|----------|----------------|
| **Conditioning** | Reference image/video latents | Text embeddings only |
| **Reference Handling** | Appended as tokens to the sequence | No additional tokens |
| **Downscaling** | Supports `reference_downscale_factor` | Fixed to model resolution |
| **Temporal Scaling** | Supports `reference_temporal_scale_factor` | N/A |
| **Pipeline** | `ICLoraPipeline` | `TI2VidTwoStagesPipeline` |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:60-68](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-49]()

---

## Architecture and Conditioning Mechanism

IC-LoRAs extend the standard LoRA architecture by adding a conditioning pathway. The core mechanism involves encoding a reference video through the Video VAE and passing these latents as a `ConditioningItem`.

### IC-LoRA Data Flow: From Pixels to Transformer Tokens

The following diagram bridges the high-level control concepts to the specific code entities responsible for processing IC-LoRA inputs.

**Diagram: IC-LoRA Conditioning Processing Flow**
```mermaid
graph TD
    subgraph "Input Handling"
        VC["video_conditioning: list[tuple[str, float]]"]
        RDSF["reference_downscale_factor"]
        RTSF["reference_temporal_scale_factor"]
    end

    subgraph "ltx_pipelines.iclora_utils"
        DVBF["decode_video_by_frame()"]
        VP["video_preprocess()"]
        TS["temporal_subsample()"]
        AIC["append_ic_lora_reference_video_conditionings()"]
    end

    subgraph "ltx_core.model.video_vae"
        VE["VideoEncoder"]
        TE["tiled_encode()"]
    end

    subgraph "ltx_core.conditioning"
        VCBRL["VideoConditionByReferenceLatent"]
        CIASW["ConditioningItemAttentionStrengthWrapper"]
    end

    VC --> AIC
    RDSF --> AIC
    RTSF --> AIC
    AIC --> DVBF
    DVBF --> VP
    VP --> TS
    TS --> VE
    VE --> TE
    TE --> VCBRL
    VCBRL --> CIASW
```
**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:93-170](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:183-200]()

### Conditioning Token Appending

Unlike text conditioning which uses cross-attention, IC-LoRA reference latents are treated as additional spatial-temporal tokens appended to the sequence.

1.  **Metadata Reading**: The pipeline reads the `reference_downscale_factor` and `reference_temporal_scale_factor` from the LoRA safetensors metadata using `read_lora_reference_downscale_factor` and `read_lora_reference_temporal_scale_factor` [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-49]().
2.  **Temporal Subsampling**: If the temporal scale factor is greater than 1, the video is subsampled using `temporal_subsample`, which keeps frame 0 and then every Nth frame to align with VAE causal requirements [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:87-90]().
3.  **Latent Encoding**: Reference videos are resized based on the downscale factor and encoded into latents via `video_encoder.tiled_encode` or direct call [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:145-148]().
4.  **Conditioning Items**: These latents are wrapped in `VideoConditionByReferenceLatent` objects [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:162-167]().
5.  **Attention Masking**: If a `conditioning_attention_mask` is provided, it is downsampled to match the latent grid using `downsample_mask_video_to_latent` and applied via `ConditioningItemAttentionStrengthWrapper` [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:52-84](), [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:151-156]().

---

## Using IC-LoRAs for Inference

The `ICLoraPipeline` is a two-stage pipeline. Stage 1 uses the IC-LoRA adapters to generate the base video, while Stage 2 performs upsampling and refinement.

### Pipeline Component Interaction

**Diagram: ICLoraPipeline Component Architecture**
```mermaid
graph TB
    subgraph "ICLoraPipeline (ltx_pipelines.ic_lora)"
        Init["__init__"]
        Call["__call__"]
        
        subgraph "Components (ltx_pipelines.utils.blocks)"
            PE["PromptEncoder"]
            IC["ImageConditioner"]
            S1["DiffusionStage (Stage 1)"]
            S2["DiffusionStage (Stage 2)"]
            VU["VideoUpsampler"]
            VD["VideoDecoder"]
        end
    end

    Init --> PE
    Init --> S1
    Init --> S2
    
    Call --> PE
    Call --> IC
    Call --> S1
    S1 -- "Latents" --> VU
    VU -- "Upsampled" --> S2
    S2 -- "Refined" --> VD
```
**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:87-147](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:174-278]()

### Key Parameters for Control

| Parameter | Type | Description |
|-----------|------|-------------|
| `video_conditioning` | `list[tuple[str, float]]` | List of paths to reference videos and their respective strengths [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:183](). |
| `conditioning_attention_strength` | `float` | Global scale for how strongly the reference influences the output [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:186](). |
| `conditioning_attention_mask` | `torch.Tensor` | Pixel-space mask (B, 1, F, H, W) to localize the IC-LoRA effect [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:188](). |

---

## Technical Implementation Details

### Downscaling and Metadata
IC-LoRAs are often trained on lower-resolution reference signals (e.g., Canny maps) than the target output. The pipeline automatically detects this via the `reference_downscale_factor` key in the LoRA checkpoint's metadata.

*   **Function**: `read_lora_reference_downscale_factor(lora_path)` [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:30-38]().
*   **Validation**: The pipeline ensures that if multiple LoRAs are loaded, they share the same spatial and temporal downscale factors to avoid alignment issues [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:154-172]().

### Mask Downsampling
When a user provides a spatial-temporal mask for conditioning, it must be downsampled from pixel space to latent space to match the transformer's token grid.

*   **Logic**: The spatial dimensions are reduced using `interpolate` with "area" mode. The temporal dimension is reduced by keeping the first frame and averaging subsequent frames within the VAE's temporal compression window [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:63-80]().
*   **Constraint**: The number of pixel frames must be compatible with the latent frames (i.e., `(f_pix - 1)` must be divisible by `(f_lat - 1)`) [packages/ltx-pipelines/src/ltx_pipelines/iclora_utils.py:74-77]().

### Stage 2 Processing
In `ICLoraPipeline`, Stage 2 does **not** typically use the IC-LoRA adapters. Instead, it receives the upsampled latents from the `VideoUpsampler` and performs refinement using standard distilled weights [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:114-124](). This ensures that while the structure is dictated by the IC-LoRA in Stage 1, the final high-frequency details are generated by the base model's upsampling logic.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:114-124](), [packages/ltx-pipelines/src/ltx_pipelines/ic_lora.py:270-278]()

---

# Page: Camera Control LoRAs

# Camera Control LoRAs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py](packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py)

</details>



## Purpose and Scope

This document describes the camera control LoRA adapters for LTX-2, which enable precise control over camera movements during video generation. Camera control LoRAs are trained to bias the model toward specific cinematographic camera movements such as dolly (horizontal/depth translation), jib (vertical movement), and static shots.

These adapters are implemented as low-rank updates to the transformer's attention layers and are applied during the inference process using the `ltx-core` loading and fusion utilities.

**Sources:** [README.md:72-83]()

## Overview

Camera control LoRAs are specialized adapters trained on video datasets exhibiting specific camera movements. By applying these LoRAs during inference, users can guide the generated video to exhibit particular camera behaviors without relying solely on text prompt descriptions.

### Key Characteristics

| Property | Value |
|----------|-------|
| Target Model | LTX-2.3 (22b/19b variants) |
| File Format | `.safetensors` |
| Application Stage | Stage 1 generation |
| Implementation | Rank-based weight updates to Attention modules |

**Sources:** [README.md:72-83]()

## Available Camera Movements

The LTX-2 ecosystem provides distinct camera control LoRAs, typically available via the HuggingFace model hub.

### Dolly Movements
*   **Dolly In**: Camera moves toward the subject along the depth axis. [README.md:77]()
*   **Dolly Out**: Camera moves away from the subject. [README.md:79]()
*   **Dolly Left**: Camera moves laterally to the left. [README.md:78]()
*   **Dolly Right**: Camera moves laterally to the right. [README.md:80]()

### Jib Movements
*   **Jib Up**: Camera moves vertically upward. [README.md:82]()
*   **Jib Down**: Camera moves vertically downward. [README.md:81]()

### Static Shot
*   **Static**: Keeps the camera fixed in position, minimizing unwanted drift. [README.md:83]()

**Sources:** [README.md:77-83]()

## Technical Implementation

Camera control LoRAs are integrated into the model weights using the `fuse_loras` utility. The system identifies specific target keys (typically within `BasicAVTransformerBlock` attention layers) and applies the LoRA delta.

### LoRA Fusion Logic

The fusion process is handled by `ltx_core.loader.fuse_loras`. It aggregates the products of LoRA matrices $A$ and $B$ scaled by a strength factor.

**Diagram: LoRA Fusion Pipeline**
```mermaid
graph TD
    subgraph "Data_Input"
        ModelSD["model_sd: StateDict"]
        LoraSD["lora_sd: list[LoraStateDictWithStrength]"]
    end

    subgraph "ltx_core.loader.fuse_loras"
        AffectedKeys["_affected_weight_keys()"]
        ProdGen["_products_for_sd_key()"]
        Aggregator["aggregate_lora_products()"]
        FuseFn["FuseRule (bf16_fuse_rule)"]
    end

    ModelSD --> AffectedKeys
    LoraSD --> AffectedKeys
    AffectedKeys --> ProdGen
    ProdGen --> Aggregator
    Aggregator --> FuseFn
    FuseFn --> FusedWeight["Updated StateDict"]
```

**Sources:** [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:100-132](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:157-161]()

### Code Entity Mapping: LoRA Application

The following diagram maps the logical application of camera control to the specific code entities responsible for weight modification, specifically highlighting the role of `SingleGPUModelBuilder` in orchestrating the fusion.

**Diagram: Code Entity Mapping for LoRA Loading**
```mermaid
graph LR
    subgraph "Inference_Orchestration"
        CLI["LoraAction (args.py)"]
        Builder["SingleGPUModelBuilder"]
        ApplyLoras["apply_loras()"]
    end

    subgraph "Weight_Modification"
        LoraProduct["LoraProduct (NamedTuple)"]
        FuseRule["FuseRule (bf16_fuse_rule)"]
        SDOps["LTXV_LORA_COMFY_RENAMING_MAP"]
    end

    subgraph "Target_Architecture"
        LTXModel["LTXModel"]
        TransformerBlock["BasicAVTransformerBlock"]
    end

    CLI -- "Parses Path/Strength" --> Builder
    Builder -- "Calls with loras" --> ApplyLoras
    ApplyLoras -- "Uses" --> SDOps
    ApplyLoras --> LoraProduct
    ApplyLoras --> FuseRule
    ApplyLoras -- "load_state_dict(assign=True)" --> LTXModel
    LTXModel -- "updates" --> TransformerBlock
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/args.py:92-113](), [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:56-83](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:10-16](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:133-154]()

## Combination with Other LoRAs

Camera control LoRAs can be combined with other adapters, such as the Distilled LoRA used in Stage 2 or IC-LoRAs for structural control. The `aggregate_lora_products` function handles multiple LoRAs by accumulating the deltas before applying them to the base weights.

### Multi-LoRA Aggregation
When multiple LoRAs are provided (e.g., a Camera LoRA and a Style LoRA), the system uses `addmm_` to avoid unnecessary allocations:
1.  The first LoRA materializes the delta: `(B * strength) @ A`. [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:87-90]()
2.  Subsequent LoRAs are added to the same buffer: `aggregated.addmm_(product.b, product.a, alpha=product.strength)`. [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:92-97]()

**Sources:** [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:80-97]()

## Model Compatibility

Camera control LoRAs are primarily designed for the transformer component of the LTX-2 architecture.

| Component | Target Architecture |
|-----------|---------------------|
| Transformer | `LTXModel` |
| Attention | `PytorchAttention`, `XFormersAttention`, or `FlashAttention` |
| Precision | Optimized for `bf16` fusion |
| Renaming Map | `LTXV_LORA_COMFY_RENAMING_MAP` |

**Sources:** [README.md:72-83](), [packages/ltx-core/src/ltx_core/loader/fuse_loras.py:71](), [packages/ltx-pipelines/src/ltx_pipelines/utils/args.py:111]()

## Performance Considerations

### Quantization and LoRA
If the model is loaded in FP8 using `Fp8CastLinear`, the LoRA fusion must account for the downcast. The `ltx_core.quantization.fp8_cast` module defines how weights are upcast during the forward pass, which interacts with how fused LoRA weights are represented in memory.

**Sources:** [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:77-94](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:128-143]()

### GPU Memory Management
To reduce peak GPU memory usage, `SingleGPUModelBuilder` defaults the `lora_load_device` to `cpu`. This keeps LoRA weights in system memory and transfers them to the target GPU sequentially during the fusion process. [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:101-104]()

**Sources:** [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:57-58](), [packages/ltx-core/src/ltx_core/loader/single_gpu_model_builder.py:128]()

---

# Page: Hardware and Performance

# Hardware and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE-2](LICENSE-2)
- [LICENSE-2_x](LICENSE-2_x)
- [README.md](README.md)
- [packages/ltx-core/src/ltx_core/color/yuv.py](packages/ltx-core/src/ltx_core/color/yuv.py)
- [packages/ltx-core/src/ltx_core/devices.py](packages/ltx-core/src/ltx_core/devices.py)

</details>



This document provides comprehensive information about hardware requirements and performance characteristics for LTX-2 inference and training. It covers VRAM requirements, optimization strategies, and performance trade-offs across different pipelines and training modes, including new support for Blackwell GPUs and high-resolution DFR rendering.

For detailed configuration of specific training settings, see [Optimization Configuration](#5.3.4) and [Acceleration Configuration](#5.3.5). For inference-specific optimizations, see [Inference Optimization](#4.13). For memory troubleshooting during training, see [Memory Optimization](#5.6).

## Hardware Requirements Overview

LTX-2 is a large-scale audio-video foundation model with 22B parameters, requiring significant computational resources. Requirements vary based on pipeline selection, resolution, and optimization settings. The system supports general CUDA architectures, with specific optimizations for Hopper and Blackwell GPUs. For Apple Silicon users, the repository includes support for Apple's fused MPSGraph SDPA [packages/ltx-core/src/ltx_core/devices.py:23-39]().

For details, see [Hardware Requirements](#7.1).

### VRAM Requirements by Use Case

The following table shows approximate VRAM requirements for different inference pipelines. Note that **DFR** (Diffusion Fidelity Rendering) is now the recommended production path for high-quality video.

| Pipeline | Base VRAM | With FP8/NVFP4 | Notes |
|----------|-----------|----------------|-------|
| `DFRPipeline` | ~60GB+ | ~32GB | Production quality, detailing pass, temporal upscaling [README.md:66-88]() |
| `TI2VidTwoStagesPipeline` | ~40GB | ~24GB | Standard 2-stage with upsampling |
| `DistilledPipeline` | ~28GB | ~18GB | Fastest, fixed 8-step inference [README.md:64-64]() |
| `ICLoraPipeline` | ~28GB | ~18GB | Video-to-video transformations |

**Key Inference Optimizations:**
- **FP8 & NVFP4 Quantization**: The `--quantization fp8-cast` flag reduces VRAM by approximately 40%. Blackwell users can use `--quantization nvfp4-cast` for even greater efficiency [CHANGELOG.md:63-64]().
- **Offloading**: Users with limited VRAM can use `--offload cpu` or `--offload disk` to move model components out of active memory [README.md:62-62]().
- **Device Management**: The `devices.py` utility centralizes backend detection for CUDA, MPS, and CPU, including memory budget queries [packages/ltx-core/src/ltx_core/devices.py:83-140]().

Sources: [README.md:62-88](), [CHANGELOG.md:63-64](), [packages/ltx-core/src/ltx_core/devices.py:1-150]()

## Hardware Architecture and Memory Flow

The following diagram maps high-level hardware components to specific code entities within the LTX-2 architecture.

### Memory Allocation Map

```mermaid
graph TB
    subgraph "GPU Memory (VRAM)"
        subgraph "Transformer Stack"
            Transformer["LTXModel<br/>(BasicAVTransformerBlock)"]
        end
        
        subgraph "Text Conditioning"
            Gemma["GemmaTextEncoder<br/>(Gemma 4 12B)"]
        end
        
        subgraph "Latent Processors"
            VVAE["VideoVAE<br/>(NADiffusionDecoder)"]
            AVAE["AudioVAE<br/>(AudioEncoder/Decoder)"]
        end

        subgraph "Refinement"
            Upsampler["SpatialUpsampler<br/>(LatentUpsampler)"]
        end
    end
    
    subgraph "Memory Control Logic"
        QPolicy["QuantizationPolicy<br/>(fp8-cast, nvfp4-cast)"]
        Budget["activation_budget_bytes<br/>(Memory Planner)"]
    end
    
    QPolicy -.->|"Cast weights"| Transformer
    QPolicy -.->|"Cast weights"| Gemma
    Budget -.->|"Tile Sizing"| VVAE
```

Sources: [CHANGELOG.md:9-13](), [packages/ltx-core/src/ltx_core/devices.py:124-140](), [README.md:30-41]()

## Inference Performance Characteristics

Inference speed is primarily determined by the choice of pipeline and the number of denoising steps. The system leverages advanced attention kernels like FlashAttention 4 and specialized kernels for the Diffusion VAE.

For details, see [Inference Performance](#7.2).

### Pipeline Performance Comparison

```mermaid
graph LR
    subgraph "Inference Efficiency"
        DFR["DFRPipeline<br/>Detailing LoRA + Upscaling<br/>High Quality / Slow"]
        Standard["TI2VidTwoStagesPipeline<br/>EulerDiffusionStep<br/>Standard Quality / Medium"]
        Distilled["DistilledPipeline<br/>SimpleDenoiser<br/>Fast Quality / Fast"]
    end
    
    DFR --- Standard --- Distilled
```

**Optimized Attention and Quantization:**
LTX-2 supports multiple attention backends. For high-performance inference on Blackwell, `nvfp4_cpp` provides specialized quantization kernels [CHANGELOG.md:63-64](). The new `NADiffusionDecoder` (DiffVAE) supports `combined_compile` and `blackwell_dsl` optimization modes for faster video decoding [CHANGELOG.md:21-25]().

Sources: [CHANGELOG.md:21-25](), [CHANGELOG.md:63-64](), [README.md:66-88]()

## Training Performance Characteristics

Training performance depends on the distribution strategy (DDP vs FSDP), the use of `torch.compile`, and memory optimization techniques like gradient checkpointing.

For details, see [Training Performance](#7.3).

### Training Optimization Bridge

This diagram shows how training performance parameters in the configuration bridge to the underlying trainer implementation.

```mermaid
graph TD
    subgraph "Configuration Space (YAML)"
        AccelConfig["AccelerationConfig<br/>(mixed_precision, quantization)"]
        OptConfig["OptimizationConfig<br/>(batch_size, gradient_accumulation)"]
    end

    subgraph "Trainer Logic (Code)"
        Trainer["LtxvTrainer<br/>(training_loop)"]
        Sigma["SigmaBucketTracker<br/>(timestep sampling)"]
        Checkpointer["Gradient Checkpointing<br/>(torch.utils.checkpoint)"]
    end

    AccelConfig -->|"Sets DType"| Trainer
    OptConfig -->|"Drives throughput"| Trainer
    Trainer -->|"Memory reduction"| Checkpointer
    Trainer -->|"Flow Matching"| Sigma
```

**Distributed Scaling:**
- **DDP**: Recommended for LoRA training where the model fits on a single GPU.
- **FSDP**: Required for full fine-tuning to shard model parameters across multiple GPUs.
- **Multi-GPU DFR**: The `ltx_pipelines.dfr_mgpu` runner allows scaling high-quality inference across multiple GPUs using sequence parallelism [CHANGELOG.md:8-8]().

Sources: [CHANGELOG.md:8-8](), [README.md:47-49]()

## LTX-Kernels: Custom CUDA Extensions

The `ltx-kernels` package provides specialized CUDA/C++ extensions for high-performance operations that are not natively available in PyTorch.

For details, see [LTX-Kernels: Custom CUDA Extensions](#7.4).

### Performance Optimization Summary

| Optimization | Target | Impact | Code Pointer |
|--------------|--------|--------|--------------|
| `nvfp4-cast` | Blackwell Inference | Massive VRAM reduction | `nvfp4_cpp` [CHANGELOG.md:63-64]() |
| `fp8-cast` | Inference/Training | ~40% VRAM reduction | `QuantizationPolicy` |
| `Combined Compile` | Diffusion VAE | Faster decoding | `diffvae-optimization` [CHANGELOG.md:21-21]() |
| `Block Streaming` | Inference | Enables large models on small GPUs | `StreamingModelBuilder` |
| `GPU RGB→YUV` | Video Encoding | Bypasses CPU bottlenecks | `ltx_core.color.yuv` [packages/ltx-core/src/ltx_core/color/yuv.py:1-6]() |

Sources: [CHANGELOG.md:21-64](), [packages/ltx-core/src/ltx_core/color/yuv.py:1-6](), [packages/ltx-core/src/ltx_core/devices.py:141-150]()

---

# Page: Hardware Requirements

# Hardware Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/ltx-pipelines/docs/installation.md](packages/ltx-pipelines/docs/installation.md)

</details>



This page documents the VRAM and hardware requirements for running LTX-2 inference pipelines and training workflows. Hardware requirements vary significantly based on the pipeline type, model size, and optimization settings applied.

---

## Minimum Hardware Specifications

The LTX-2 system has the following baseline hardware requirements:

| Component | Requirement | Notes |
|-----------|------------|-------|
| **GPU** | NVIDIA GPU with CUDA support | Consumer GPUs (RTX series) or datacenter GPUs (A100, H100, B200) |
| **CUDA** | CUDA 12.0+ | Required for `ltx-kernels` and optimal performance [README.md:24-28]() |
| **Python** | 3.10+ | Managed via `uv` recommended [README.md:27-28]() |
| **GPU Architecture** | Ampere (3000 series) or newer | Hopper (H100) or Blackwell (B200) recommended for native FP8 and NVFP4 support [README.md:96-98]() |
| **VRAM** | 24GB minimum | Minimum for single-stage inference with offloading and quantization [README.md:62]() |

Sources: [README.md:24-28](), [README.md:62](), [README.md:96-98]()

---

## Inference Hardware Requirements

### VRAM Requirements by Pipeline

The following diagram maps the high-level pipeline modules to their typical VRAM usage tiers and associated memory optimization components.

**Pipeline VRAM and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Pipeline VRAM Requirements"
        subgraph "Production Tier (High VRAM)"
            DFR["ltx_pipelines.dfr_pipeline<br/>Min: 32GB | Rec: 48GB+<br/>Entities: detailing-lora, temporal-upscalings"]
            TwoStage["ltx_pipelines.ti2vid_two_stages<br/>Min: 28GB | Rec: 40GB+<br/>Entities: LatentUpsampler, Distilled LoRA"]
        end
        
        subgraph "Efficiency Tier (Moderate VRAM)"
            Distilled["ltx_pipelines.distilled<br/>Min: 24GB | Rec: 32GB<br/>Entities: SimpleDenoiser, Distilled Transformer"]
            OneStage["ltx_pipelines.ti2vid_one_stage<br/>Min: 24GB | Rec: 32GB<br/>Entities: SingleStage Diffusion"]
        end
        
        subgraph "Memory Optimization Controllers"
            Offload["Offload Mode<br/>--offload {cpu, disk}<br/>Logic: gpu_model context manager"]
            Quant["FP8 Quantization<br/>--quantization {fp8-cast, fp8-scaled-mm}<br/>Logic: SDOps cast/scaled-mm"]
            Streaming["Weight Streaming<br/>--max-batch-size 1<br/>Logic: Block Streaming Weight System"]
        end
    end
    
    DFR -.managed by.-> Offload
    TwoStage -.managed by.-> Offload
    Distilled -.uses.-> Quant
    OneStage -.uses.-> Streaming
```

**Inference VRAM Requirements by Pipeline**

| Pipeline | Minimum VRAM | Recommended VRAM | Notes |
|----------|--------------|------------------|-------|
| `ltx_pipelines.dfr_pipeline` | 32GB | 48GB+ | Production quality. Uses generated keyframes and detailing IC-LoRA [README.md:66-75](). |
| `ltx_pipelines.ti2vid_two_stages` | 28GB | 40GB+ | Standard two-stage. Requires `LatentUpsampler` and `Distilled LoRA` [packages/ltx-pipelines/docs/installation.md:17-18](). |
| `ltx_pipelines.distilled` | 24GB | 32GB | Fast 8-step inference using distilled transformer [README.md:50-60](). |
| `ltx_pipelines.a2vid_two_stage` | 28GB | 40GB+ | Requires `AudioDecoder` and `Vocoder` memory overhead [packages/ltx-pipelines/docs/installation.md:81](). |

**Memory Optimization Flags**:
- `--quantization fp8-cast`: Downcasts `bf16` checkpoints on the fly. Compatible with any FP8-capable GPU [README.md:96-97]().
- `--quantization fp8-scaled-mm`: Native FP8 support. Best on Hopper+ [README.md:96-97]().
- `--offload {cpu, disk}`: Moves transformer weights to system RAM or disk to reduce peak GPU usage [README.md:95]().
- `--max-batch-size <int>`: Higher values increase memory but reduce layer-streaming overhead [README.md:97]().

Sources: [README.md:62-98](), [packages/ltx-pipelines/docs/installation.md:17-81]()

---

## Training Hardware Requirements

### VRAM Requirements by Training Mode

Training requirements are significantly higher due to gradient storage, optimizer states, and activations.

**Training Resource Mapping**

```mermaid
graph LR
    subgraph "Training Profiles"
        FullFT["Full Fine-tuning<br/>Multi-GPU (FSDP)<br/>160GB+ Total"]
        StdLoRA["Standard LoRA<br/>80GB (A100/H100)<br/>Logic: Gradient Checkpointing"]
        LowVRAM["Low VRAM LoRA<br/>32GB (RTX 4090/5090)<br/>Logic: 8-bit Optimizer + Quantization"]
    end
    
    subgraph "Code Implementation"
        LtxvTrainer["LtxvTrainer<br/>(Main Loop)"]
        AccConfig["AccelerationConfig<br/>(optimum-quanto)"]
        OffloadOpt["_offloaded_optimizer_state<br/>(Context Manager)"]
    end
    
    LowVRAM --> AccConfig
    LowVRAM --> OffloadOpt
    StdLoRA --> LtxvTrainer
```

**Training VRAM Requirements**

| Training Mode | Minimum VRAM | Recommended VRAM | Optimization Strategy |
|---------------|--------------|------------------|-----------------------|
| **Full Fine-tuning** | 160GB+ | Multi-GPU | Distributed via FSDP/DeepSpeed. |
| **Standard LoRA** | 64GB | 80GB (A100) | Standard `LtxvTrainer` with gradient checkpointing. |
| **Low VRAM LoRA** | 32GB | 40GB (A100/RTX) | Uses `t2v_lora_low_vram.yaml`, `adamw8bit`, and `optimum-quanto` quantization. |

Sources: [README.md:62](), [packages/ltx-pipelines/docs/installation.md:95-98]()

---

## Model Component Memory Footprint

The LTX-2 system is modular. The following table breaks down the approximate memory footprint of the primary components when loaded in BF16.

| Component | Checkpoint File | Parameters | VRAM (BF16) |
|-----------|-----------------|------------|-------------|
| **Transformer** | `ltx-2.5-22b-distilled-transformer-bf16.safetensors` | 22B | ~44GB |
| **Text Encoder** | `gemma4-12b-with-proj-ltx-2.5-bf16.safetensors` | 12B | ~24GB |
| **Video VAE** | `ltx-2.5-video-vae-bf16.safetensors` | - | ~2GB |
| **Audio VAE** | `ltx-2.5-audio-vae-bf16.safetensors` | - | ~1GB |
| **Spatial Upsampler** | `ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` | - | ~2GB |

**Note on VAE Decoding**: The `DiffusionVideoDecoder` (used when `ltx-2.5-video-vae` is detected) requires `natten` for optimal performance. Without `natten`, it falls back to a Triton or eager implementation [README.md:24-28]().

Sources: [README.md:34-43](), [README.md:50-60](), [packages/ltx-pipelines/docs/installation.md:56-61]()

---

## Platform-Specific Considerations

### Blackwell (B200) and Hopper (H100)
These architectures support advanced quantization and native FP8 compute.
- **NVFP4**: Support for 4-bit floating point quantization on Blackwell via `nvfp4_cpp` kernel.
- **FP8 GEMM**: Optimized FP8 matrix multiplication via `blockwise_cpp` kernel.
- **Flash Attention 4**: Supported for maximum throughput.

### Ampere (A100, RTX 30-series) and Ada Lovelace (RTX 40-series)
- **FP8 Support**: Supported via `fp8-cast` software path.
- **Attention**: `xformers` is recommended for memory-efficient attention.

### Multi-GPU Inference
For reducing latency, LTX-2 supports Multi-GPU runners (`dfr_mgpu.py`).
- **Requirements**: Requires `ltx-kernels` with `all2all_cpp` compiled for sequence parallelism (SP) [packages/ltx-pipelines/docs/installation.md:74]().
- **Data Parallelism**: Supports Tiled Data Parallelism (TDP) for distributed decoding.

Sources: [README.md:95-98](), [packages/ltx-pipelines/docs/installation.md:74]()

---

# Page: Inference Performance

# Inference Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/src/ltx_core/model/transformer/compiling.py](packages/ltx-core/src/ltx_core/model/transformer/compiling.py)
- [packages/ltx-pipelines/docs/optimization.md](packages/ltx-pipelines/docs/optimization.md)

</details>



## Purpose and Scope

This page documents optimization techniques for achieving faster video and audio generation during inference with LTX-2. It covers attention backends (FlashAttention 4, xFormers), model quantization (FP8 and NVFP4), weight streaming for large models, `torch.compile` strategies including CUDA graph capture, and denoising loop optimizations like gradient estimation.

For hardware requirements and VRAM specifications, see [Hardware Requirements](7.1). For training-specific performance optimizations, see [Training Performance](7.3). For details on the custom CUDA kernels, see [LTX-Kernels: Custom CUDA Extensions](7.4).

---

## Optimization Strategy Overview

LTX-2 inference performance is optimized through a combination of memory-efficient attention, reduced-precision arithmetic, and architectural optimizations like block streaming.

### Code-to-System Mapping
The following diagram maps high-level optimization features to their specific implementation classes and files.

```mermaid
graph TB
    subgraph "Compute & Attention"
        Attn["Attention Backends"]
        FA4["FlashAttention4<br/>(ltx_core.model.transformer.attention)"]
        XF["XFormersAttention<br/>(ltx_core.model.transformer.attention)"]
        Compile["CompilationConfig<br/>(ltx_core.model.transformer.compiling)"]
    end
    
    subgraph "Quantization Paths"
        FP8C["Fp8CastLinear<br/>(ltx_core.quantization.fp8_cast)"]
        FP8S["FP8Linear<br/>(ltx_core.quantization.fp8_scaled_mm)"]
        NVFP4["NVFP4Linear<br/>(ltx_core.quantization.nvfp4)"]
    end
    
    subgraph "Memory & Weights"
        Stream["StreamingModelBuilder<br/>(ltx_core.loader.model_builder)"]
        Weights["WeightsProvider<br/>(ltx_core.loader.weights_provider)"]
    end

    Attn --> FA4
    Attn --> XF
    Compile --> CUDA_Graphs["CudaGraphRunner"]
    
    Quant --> FP8C
    Quant --> FP8S
    Quant --> NVFP4
    
    Stream --> Weights
```

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/attention.py:172-186](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:77-96](), [packages/ltx-core/src/ltx_core/quantization/fp8_scaled_mm.py:23-49](), [packages/ltx-core/src/ltx_core/quantization/nvfp4.py:126-140](), [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:22-55]()

---

## Compilation and CUDA Graphs

LTX-2 supports `torch.compile` for transformer blocks, offering significant speedups by fusing kernels and reducing Python overhead.

### Compilation Configuration
The `CompilationConfig` class manages how blocks are compiled [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:22-55]().
*   **Dynamic Shapes**: By default, `seq_dim_dynamic` is set to `True`, marking the sequence dimension as dynamic so a single compiled artifact serves multiple video lengths [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:39-40]().
*   **Perturbation Handling**: `recompile_perturbed_block` determines if the STG/Guidance pass gets its own graph or uses a masked runtime graph [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:42-80]().

### CUDA Graph Capture
For maximum performance, LTX-2 implements a custom CUDA graph capture mechanism via `CudaGraphRunner` [packages/ltx-core/src/ltx_core/model/transformer/cudagraph_capture.py:53-70]().
*   **Block-Loop Capture**: When `capture=True`, the system captures one CUDA graph around the entire block loop per input shape [packages/ltx-pipelines/docs/optimization.md:115-117]().
*   **Static Buffers**: To minimize memory overhead, `max_video_tokens` and `max_audio_tokens` can be used to size a shared static-input pool, allowing multiple shapes to reuse the same memory addresses during graph replay [packages/ltx-pipelines/docs/optimization.md:119-122]().

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/compiling.py:22-125](), [packages/ltx-core/src/ltx_core/model/transformer/cudagraph_capture.py:53-120](), [packages/ltx-pipelines/docs/optimization.md:72-122]()

---

## Quantization Paths

### FP8 (Hopper and General CUDA)
*   **FP8 Cast**: Downcasts weights to FP8 during loading and upcasts on-the-fly. This is compatible with most GPUs and supports stochastic rounding via custom kernels [packages/ltx-pipelines/docs/optimization.md:13-13](), [packages/ltx-core/src/ltx_core/loader/kernels.py:14-22]().
*   **FP8 Scaled MM**: Uses native `torch._scaled_mm` for hardware acceleration on Hopper+ GPUs [packages/ltx-pipelines/docs/optimization.md:14-14]().

### NVFP4 (Blackwell)
Specifically for Blackwell (SM 10.0) architectures, LTX-2 introduces NVFP4 support.
*   **NVFP4 Cast**: Online conversion of BF16 to NVFP4 for allowlisted DiT linears using `ltx_kernels.nvfp4` [packages/ltx-pipelines/docs/optimization.md:15-15]().
*   **NVFP4 Prequant**: Loads pre-quantized checkpoints containing packed `uint8` weights and block scales. This path uses `NVFP4Linear` and static activation scales to bypass runtime `amax` calculations [packages/ltx-pipelines/docs/optimization.md:16-16](), [packages/ltx-core/src/ltx_core/quantization/nvfp4.py:126-150]().

**Sources:** [packages/ltx-pipelines/docs/optimization.md:5-34](), [packages/ltx-core/src/ltx_core/quantization/nvfp4.py:126-180]()

---

## Weight Management and Streaming

For high-resolution generation that exceeds VRAM limits, LTX-2 employs block streaming.

### Block Streaming Data Flow
The `StreamingModelBuilder` constructs a model where transformer blocks are not resident in VRAM. Instead, they are loaded just-in-time from a `WeightsProvider`.

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant T as LTXModel (Streaming)
    participant W as WeightsProvider (CPU/Disk)
    participant G as GPU VRAM

    P->>T: forward(latents)
    loop for each block in blocks
        T->>W: request_weights(block_idx)
        W->>G: Load weights (Async)
        T->>G: Run block compute
        T->>G: Release weights
    end
    T->>P: return latents
```

*   **WeightsProvider**: Manages the storage and movement of weights between CPU/Disk and GPU [packages/ltx-core/src/ltx_core/loader/weights_provider.py:19-45]().
*   **Prefetching**: To hide latency, the system can prefetch the next block's weights while the current block is executing on the GPU.

**Sources:** [packages/ltx-core/src/ltx_core/loader/model_builder.py:91-115](), [packages/ltx-core/src/ltx_core/loader/weights_provider.py:19-60]()

---

## Denoising Loop Optimizations

### Distilled Step Reduction
The `DistilledPipeline` utilizes a fixed 8-step schedule for Stage 2 refinement, significantly reducing the total number of transformer evaluations required for high-quality output [packages/ltx-pipelines/docs/optimization.md:30-34]().

### Gradient Estimation (res_2s)
The `Res2sDiffusionStep` (res_2s) is a second-order sampler that improves trajectory accuracy by estimating the gradient from previous steps. This allows for fewer steps (e.g., 20-30 instead of 50+) without the quality loss typically associated with first-order Euler sampling at low step counts.

**Sources:** [packages/ltx-pipelines/docs/optimization.md:30-34](), [packages/ltx-core/src/ltx_core/diffusion/steps/res_2s.py:15-40]()

---

# Page: Training Performance

# Training Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This document covers performance optimization strategies for training LTX-2 models efficiently, focusing on resource usage, scaling, and memory management techniques. The training system is designed to handle the 19B and 22B-parameter models across various hardware profiles, from multi-GPU H100 clusters to single 32GB consumer GPUs.

## Performance Overview

Training performance in LTX-2 is governed by the interaction between the `LtxvTrainer` class [packages/ltx-trainer/src/ltx_trainer/trainer.py:95-95](), the `Accelerate` library [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-15](), and the selected optimization stack. While compute speed is critical, the primary bottleneck for the 22B model is often GPU memory (VRAM).

The trainer tracks performance metrics using the `TrainingStats` class, which monitors steps per second, samples per second, and peak GPU memory usage [packages/ltx-trainer/src/ltx_trainer/trainer.py:76-85]().

### Performance Tracking Architecture

```mermaid
graph TD
    subgraph "LtxvTrainer Loop"
        Step["LtxvTrainer.train()"]
        Stats["TrainingStats"]
        Progress["TrainingProgress"]
    end

    subgraph "Metric Collection"
        Mem["get_gpu_memory_gb()"]
        Time["time.time()"]
    end

    Step --> Mem
    Step --> Time
    Mem --> Stats
    Time --> Stats
    Stats --> Progress
    Progress --> WandB["wandb.log()"]
```

**Performance Monitoring Data Flow**

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:76-85](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:134-151](), [packages/ltx-trainer/src/ltx_trainer/gpu_utils.py:15-20]()

## Distributed Training and Scaling

LTX-2 leverages the `accelerate` library to support multiple distributed backends. The choice between Data Distributed Parallel (DDP) and Fully Sharded Data Parallel (FSDP) significantly impacts performance and memory overhead.

### DDP vs. FSDP Tradeoffs

| Feature | DDP (Distributed Data Parallel) | FSDP (Fully Sharded Data Parallel) |
| :--- | :--- | :--- |
| **Model Replicas** | Full model on every GPU | Sharded across all GPUs |
| **Memory Efficiency** | Low (redundant weights) | High (sharded weights/grads/opts) |
| **Communication** | Gradient all-reduce | All-gather (weights) + Reduce-scatter (grads) |
| **Best Use Case** | LoRA training on multiple GPUs | Full fine-tuning or very large ranks |

The trainer initializes the distributed environment in `_setup_accelerator` [packages/ltx-trainer/src/ltx_trainer/trainer.py:121-121](), supporting `DistributedType.FSDP` and `DistributedType.MULTI_GPU` via the `Accelerator` class [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-15](). For high-performance multi-node setups, the `DistributedDataParallelKwargs` are utilized to tune the communication backend [packages/ltx-trainer/src/ltx_trainer/trainer.py:16-16]().

### Torch.compile Benefits

The training pipeline supports `torch.compile` to optimize the execution graph. This is particularly effective for the `BasicAVTransformerBlock` in the core model.
*   **Speedup:** Typically 10-20% improvement in iteration time.
*   **Warmup:** The first few steps are significantly slower as the kernel is compiled.
*   **Implementation:** Triggered via the `accelerate` configuration or environment variables. The trainer prepares the model for training, including compilation wrappers, in `_prepare_models_for_training()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:125-125]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:15-16](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:121-125]()

## Memory Optimization Stack

The large model size requires a multi-layered optimization strategy to fit within specific VRAM budgets.

### Optimization Layers

```mermaid
graph TB
    subgraph "Model Layer"
        ModelQuant["quantize_model()"]
        TextEnc8["load_text_encoder_in_8bit"]
    end
    
    subgraph "Training Layer"
        LoRARank["LoraConfig"]
        Optimizer["AdamW / 8-bit"]
        GradCheck["gradient_checkpointing_enable()"]
    end
    
    subgraph "Memory Management"
        FreeMem["free_gpu_memory()"]
        Offload["_offloaded_optimizer_state"]
    end
    
    ModelQuant --> Trainer["LtxvTrainer"]
    TextEnc8 --> Trainer
    LoRARank --> Trainer
    Optimizer --> Trainer
    GradCheck --> Trainer
    FreeMem --> Trainer
    Offload --> Trainer
```

**Memory Optimization Stack in LtxvTrainer**

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:39-49](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:111-118](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:52-57]()

### Model-Level Optimizations

*   **Quantization:** The `quantize_model` function [packages/ltx-trainer/src/ltx_trainer/trainer.py:49-49]() is used to reduce the weight footprint. The implementation uses `optimum-quanto` and employs a `_quantize_blockwise` approach [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-124]() to move individual transformer blocks to the GPU for fast quantization before moving them back to CPU, minimizing peak VRAM during the loading phase.
*   **8-bit Text Encoder:** Gemma can be loaded in 8-bit mode during validation and embedding extraction to save peak memory before the main training loop starts [packages/ltx-trainer/src/ltx_trainer/trainer.py:117-117]().

### Training-Level Optimizations

*   **Gradient Checkpointing:** Enabled on the transformer model to trade compute for memory by recomputing activations during the backward pass.
*   **8-bit Optimizers:** The trainer handles `bitsandbytes` 8-bit optimizers by silencing casting warnings [packages/ltx-trainer/src/ltx_trainer/trainer.py:59-62]() and utilizing `AdamW` [packages/ltx-trainer/src/ltx_trainer/trainer.py:23-23]().
*   **LoRA Rank:** Memory usage scales with `LoraConfig.rank` [packages/ltx-trainer/src/ltx_trainer/trainer.py:17-17](). Higher ranks significantly increase the size of the optimizer states and gradients. The `BaseTunerLayer` and `ModulesToSaveWrapper` from PEFT are used to manage these parameters efficiently [packages/ltx-trainer/src/ltx_trainer/trainer.py:18-19]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:17-23](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:49-49](), [packages/ltx-trainer/src/ltx_trainer/quantization.py:110-124](), [packages/ltx-trainer/docs/configuration-reference.md:132-141]()

## Throughput and Batching

Effective throughput is controlled by parameters in the `OptimizationConfig` section of the YAML configuration [packages/ltx-trainer/docs/configuration-reference.md:15-15]():
1.  **`batch_size`**: Number of samples processed per GPU per step.
2.  **`gradient_accumulation_steps`**: Number of forward/backward passes before an optimizer step.
3.  **`num_processes`**: Total number of GPUs in the distributed setup [packages/ltx-trainer/src/ltx_trainer/trainer.py:84-84]().

**Effective Global Batch Size** = `batch_size` × `gradient_accumulation_steps` × `num_processes`.

### Data Loading Performance

The `DataLoader` [packages/ltx-trainer/src/ltx_trainer/trainer.py:32-32]() performance is critical for keeping the GPU saturated. Since LTX-2 uses precomputed latents from `PrecomputedDataset` [packages/ltx-trainer/src/ltx_trainer/trainer.py:38-38](), the I/O bottleneck is shifted from video decoding to disk read speed of `.safetensors` or `.pt` files. The `SigmaBucketTracker` is used to monitor how timesteps are sampled across the dataset to ensure balanced learning [packages/ltx-trainer/src/ltx_trainer/trainer.py:50-50]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:32-50](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:83-84]()

## Performance Profiles

| Configuration | Hardware | Optimization Level | Expected Speed |
| :--- | :--- | :--- | :--- |
| **High Performance** | 8x H100 (80GB) | DDP/FSDP, No Quant, BF16 | ~2.5 steps/sec |
| **Standard** | 1x A100 (80GB) | DDP, No Quant, BF16 | ~1.5 steps/sec |
| **Low VRAM** | 1x RTX 4090 (24GB) | INT8 Quant, 8-bit Opt, Grad Checkpoint | ~0.6 steps/sec |

### Memory Check Interval
The trainer performs periodic memory checks (default every 200 steps) to log peak usage and ensure the process is within safe limits [packages/ltx-trainer/src/ltx_trainer/trainer.py:73-73]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:73-73](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:76-85](), [packages/ltx-trainer/docs/configuration-reference.md:42-42]()

---

# Page: LTX-Kernels: Custom CUDA Extensions

# LTX-Kernels: Custom CUDA Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-kernels/csrc/nvfp4/quantize.cu](packages/ltx-kernels/csrc/nvfp4/quantize.cu)
- [packages/ltx-kernels/csrc/ops/rms_norm_split_rope_cuda.cu](packages/ltx-kernels/csrc/ops/rms_norm_split_rope_cuda.cu)
- [packages/ltx-kernels/pyproject.toml](packages/ltx-kernels/pyproject.toml)
- [packages/ltx-kernels/setup.py](packages/ltx-kernels/setup.py)
- [packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py](packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py)
- [packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py](packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py)
- [packages/ltx-kernels/src/ltx_kernels/vae/__init__.py](packages/ltx-kernels/src/ltx_kernels/vae/__init__.py)

</details>



The `ltx-kernels` package provides high-performance CUDA and C++ extensions designed to optimize the LTX-2 model's inference and training. These extensions address bottlenecks in multi-GPU communication, fused element-wise operations, low-precision matrix multiplication (FP8), and next-generation Blackwell (NVFP4) acceleration.

## Purpose and Scope

The package consists of four primary compiled extensions that interface with PyTorch:
1.  **`all2all_cpp`**: Facilitates efficient Sequence Parallelism (SP) by implementing optimized All-to-All communication primitives for multi-GPU setups.
2.  **`ops_cpp`**: Provides fused CUDA kernels for element-wise operations, including fused RMS Norm and Split RoPE [packages/ltx-kernels/csrc/ops/rms_norm_split_rope_cuda.cu:8-12](), and blockwise quantization.
3.  **`blockwise_cpp`**: Implements high-performance FP8 General Matrix Multiplication (GEMM) utilizing the NVIDIA CUTLASS library [packages/ltx-kernels/setup.py:111-112]().
4.  **`nvfp4_cpp`**: Provides fused quantization and scaled GEMM for NVFP4 (4-bit floating point) on Blackwell GPUs [packages/ltx-kernels/csrc/nvfp4/quantize.cu:1-6]().

### Build Requirements
To compile these extensions, the environment must meet the following criteria:
*   **CUDA Toolkit**: A compatible version of the CUDA toolkit must be installed. The `setup.py` script attempts to locate the toolkit via `nvidia-cuda-nvcc` pip wheels or system paths [packages/ltx-kernels/setup.py:7-27]().
*   **CUTLASS**: The extensions depend on CUTLASS v3.8.0 for optimized GEMM operations [packages/ltx-kernels/setup.py:111-112]().
*   **`TORCH_CUDA_ARCH_LIST`**: Must be set to target specific architectures. For Blackwell support, `10.0`, `11.0`, or `12.0` is required [packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py:24-30](). Supported blockwise arches include `89`, `90a`, `100a`, and `120` [packages/ltx-kernels/setup.py:141]().

**Sources:**
*   `packages/ltx-kernels/setup.py`
*   `packages/ltx-kernels/pyproject.toml`
*   `packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py`

## Multi-GPU Tensor Parallelism: `all2all_cpp`

The `all2all_cpp` extension is critical for the `MGPUController` used in multi-GPU inference. It enables Sequence Parallelism (SP) by allowing GPUs to exchange chunks of latent sequences efficiently.

### Implementation Flow
When the transformer blocks are distributed across multiple devices, the `all2all` operation redistributes tensors so that each GPU receives the necessary sequence segments for attention calculations.

**Multi-GPU Data Flow with All-to-All**

```mermaid
graph TD
    subgraph "GPU_Cluster [GPU Cluster (Sequence Parallelism)]"
        G0["GPU 0 (Rank 0)"]
        G1["GPU 1 (Rank 1)"]
        G2["GPU 2 (Rank 2)"]
        G3["GPU 3 (Rank 3)"]
    end

    subgraph "All2All_Extension [ltx-kernels: all2all_cpp]"
        A2A["All-to-All Primitive"]
    end

    G0 -- "Local Shard" --> A2A
    G1 -- "Local Shard" --> A2A
    G2 -- "Local Shard" --> A2A
    G3 -- "Local Shard" --> A2A

    A2A -- "Redistributed Shards" --> G0
    A2A -- "Redistributed Shards" --> G1
    A2A -- "Redistributed Shards" --> G2
    A2A -- "Redistributed Shards" --> G3
```

**Sources:**
*   `packages/ltx-kernels/setup.py`

## Fused Operations and Quantization: `ops_cpp`

The `ops_cpp` extension focuses on "fusing" multiple mathematical operations into a single CUDA kernel call. This minimizes memory bandwidth overhead by avoiding intermediate round-trips to VRAM.

### Key Features
*   **Fused RMS Norm + Split RoPE**: A specialized kernel `_rms_norm_split_rope_kernel` calculates RMS normalization across a row, applies weights, and then performs a split rotary embedding (RoPE) in a single pass [packages/ltx-kernels/csrc/ops/rms_norm_split_rope_cuda.cu:46-57]().
*   **Blockwise Quantization**: Supports efficient quantization into `float8_e4m3fn` or `int8` by processing blocks (e.g., 128 elements) independently [packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py:142-145]().

**Natural Language to Code Mapping: Fused Ops**

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        B_Quant["Blockwise Quantization"]
        F_Norm_RoPE["Fused RMSNorm + RoPE"]
    end

    subgraph "Code Entity Space (ltx-kernels)"
        OCPP["ops_cpp extension"]
        RNSR_Fn["rms_norm_split_rope_cuda()"]
        BQ_Fn["_quant_blockwise_tma_aligned_func()"]
    end

    B_Quant --> BQ_Fn
    F_Norm_RoPE --> RNSR_Fn
    RNSR_Fn -.-> OCPP
    BQ_Fn -.-> OCPP
```

**Sources:**
*   `packages/ltx-kernels/csrc/ops/rms_norm_split_rope_cuda.cu`
*   `packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py`

## Blackwell Acceleration: `nvfp4_cpp`

The `nvfp4_cpp` extension introduces support for NVIDIA Blackwell (SM >= 10.0) hardware, utilizing FP4 tensor cores for maximum throughput [packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py:53-61]().

### Quantization and Layout
The `quantize_kernel` performs fused NVFP4 quantization. It reads 16-element blocks, calculates a local `amax`, and converts the payload using the hardware `cvt.rn.satfinite.e2m1x2.f32` path [packages/ltx-kernels/csrc/nvfp4/quantize.cu:3-6]().
*   **Data Format**: FP4 E2M1, packed two values per `uint8` [packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py:4-5]().
*   **Scales**: Block scales are stored in FP8 E4M3 format using a cuBLAS 128x4 tiled layout [packages/ltx-kernels/csrc/nvfp4/quantize.cu:24-31]().

### Scaled GEMM
The `scaled_mm_nvfp4` function executes the matrix multiplication using block-scaled operands and an optional bias [packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py:130-150]().

| Component | Role | Data Type |
| :--- | :--- | :--- |
| `a`, `b` | Packed FP4 operands | `torch.uint8` |
| `block_scale` | Tiled E4M3 scales | `torch.uint8` |
| `alpha` | Per-tensor decode scale | `torch.float32` |
| `out_dtype` | Output precision | `bf16` or `fp32` |

**Sources:**
*   `packages/ltx-kernels/csrc/nvfp4/quantize.cu`
*   `packages/ltx-kernels/src/ltx_kernels/nvfp4/functional.py`

## FP8 GEMM: `blockwise_cpp`

The `blockwise_cpp` extension provides the underlying implementation for high-performance FP8 linear layers. It leverages CUTLASS to perform matrix multiplications where weights and activations are scaled at a block level.

### Implementation Details
*   **TMA Alignment**: For Hopper/Blackwell, kernels utilize Tensor Memory Accelerator (TMA). Scales are allocated with TMA-padded row storage to ensure 16-byte alignment [packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py:9-15]().
*   **Quantization Kernels**: Includes `_block_quant_kernel` for standard blockwise quantization and `_block_quant_norm_kernel` for fused normalization + quantization [packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py:66-83]().

**Sources:**
*   `packages/ltx-kernels/src/ltx_kernels/blockwise/triton_ops.py`
*   `packages/ltx-kernels/setup.py`

## VAE Optimization: `ltx_kernels.vae`

The package also includes specialized kernels for the `DiffVAE` decoder (Neighborhood Attention).
*   **`block_fna_dsl`**: Executes a whole `DiffusionNABlock` in a single launch, avoiding full-volume Q/K/V materialization [packages/ltx-kernels/src/ltx_kernels/vae/__init__.py:3-4]().
*   **`na_attn_dsl`**: Standalone 3D neighborhood attention kernel, acting as a drop-in replacement for `natten.na3d` [packages/ltx-kernels/src/ltx_kernels/vae/__init__.py:5-6]().
*   **Hardware Requirements**: These kernels require `tcgen05` (UMMA) and Tensor Memory, available on datacenter Blackwell (sm_100) or Jetson Thor (sm_110) [packages/ltx-kernels/src/ltx_kernels/vae/__init__.py:7-9]().

**Sources:**
*   `packages/ltx-kernels/src/ltx_kernels/vae/__init__.py`

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This document describes how LTX-2 integrates with external tools and platforms. The primary external integrations are **ComfyUI** for node-based visual workflows and **HuggingFace Model Hub** for model distribution and weight management.

## Integration Overview

LTX-2 connects to external systems to provide alternative user interfaces and distribute pre-trained model weights. These integrations enable users to access LTX-2 capabilities through visual workflows and automatically download required components during setup.

```mermaid
graph TB
    subgraph "LTX-2 Core System"
        CORE["ltx-core Package<br/>(packages/ltx-core/)"]
        PIPELINES["ltx-pipelines Package<br/>(packages/ltx-pipelines/)"]
        LOADER["SingleGPUModelBuilder<br/>(packages/ltx-core/src/ltx_core/loader/builder.py)"]
    end
    
    subgraph "External Platforms"
        COMFY["ComfyUI-LTXVideo<br/>Visual Node System"]
        HF_HUB["HuggingFace Hub<br/>Model Distribution"]
        GEMMA_HUB["Google Gemma Hub<br/>Text Encoder Assets"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI Scripts<br/>ltx_pipelines.distilled"]
        UI["ComfyUI Nodes<br/>Visual Workflow"]
    end
    
    HF_HUB -->|"downloads .safetensors"| LOADER
    GEMMA_HUB -->|"downloads config/weights"| LOADER
    
    LOADER --> CORE
    CORE --> PIPELINES
    
    PIPELINES --> CLI
    PIPELINES --> UI
    
    COMFY -->|"wraps"| PIPELINES
```

**Sources:** [packages/ltx-pipelines/README.md:1-15](), [packages/ltx-core/README.md:1-14](), [packages/ltx-core/README.md:62-76]()

---

## ComfyUI Integration

ComfyUI is a node-based interface for video generation workflows. LTX-2 provides a dedicated ComfyUI integration that enables visual workflow construction for all pipeline types, including two-stage generation, distilled inference, and IC-LoRA control.

For details, see [ComfyUI Integration](#8.1).

### Integration Architecture

The ComfyUI integration exposes LTX-2 components as nodes. It utilizes specific mapping logic to bridge ComfyUI's internal key structures with LTX-2's model weights, particularly for the asymmetric dual-stream transformer. The `SDOps` utility in `ltx-core` handles the remapping of keys during the loading process [packages/ltx-core/src/ltx_core/loader/sd_ops.py:10-10]().

```mermaid
graph LR
    subgraph "ComfyUI Node Space"
        CN_TRANS["LTX-2 Transformer Node"]
        CN_VAE["LTX-2 VAE Node"]
        CN_LORA["LTX-2 LoRA Stack"]
    end
    
    subgraph "Code Entity Space (ltx-core)"
        LTX_MOD["LTXModel<br/>(packages/ltx_core/src/ltx_core/model/transformer/model.py)"]
        MAP["LTXV_MODEL_COMFY_RENAMING_MAP"]
        VAE_ENC["VideoEncoder<br/>(packages/ltx_core/src/ltx_core/model/video_vae/encoder.py)"]
        VAE_DEC["VideoDecoder<br/>(packages/ltx_core/src/ltx_core/model/video_vae/decoder.py)"]
    end
    
    CN_TRANS -- "uses" --> MAP
    MAP -- "initializes" --> LTX_MOD
    CN_VAE -- "wraps" --> VAE_ENC
    CN_VAE -- "wraps" --> VAE_DEC
```

**Sources:** [packages/ltx-core/README.md:57-61](), [packages/ltx-core/src/ltx_core/loader/sd_ops.py:6-10](), [packages/ltx-core/src/ltx_core/model/transformer/model.py:11-11]()

---

## HuggingFace Model Hub

The HuggingFace Model Hub serves as the primary distribution platform for LTX-2 model weights. This includes the base checkpoints (dev and distilled), spatial upscalers, various control LoRAs, and the required Gemma 3 text encoder assets.

For details, see [HuggingFace Model Hub](#8.2).

### Repository Structure and Assets

LTX-2 model assets are distributed across multiple HuggingFace repositories, organized by component type and purpose. All weights are provided in `safetensors` format for secure and fast loading [packages/ltx-core/README.md:57-61]().

| Component | HuggingFace Repository | Key Assets |
|-----------|------------------------|------------|
| **Base Model** | `Lightricks/LTX-2` | `ltx-2-22b-dev.safetensors`, `ltx-2-22b-distilled.safetensors` |
| **Upscalers** | `Lightricks/LTX-2` | `ltx-2-spatial-upscaler-x2.safetensors` |
| **Text Encoder** | `google/gemma-3-12b` | `model.safetensors`, `tokenizer.json` |
| **Control LoRAs** | `Lightricks/LTX-2-LoRAs` | `ltx-2-22b-ic-lora-union-control.safetensors` |

**Sources:** [packages/ltx-pipelines/README.md:23-31](), [packages/ltx-core/README.md:57-61]()

### Loading Workflow

The loading system bridges the downloaded files into the LTX-2 code entities. The `SingleGPUModelBuilder` uses `SDOps` to handle weight remapping and LoRA fusion during the instantiation process [packages/ltx-core/README.md:62-76]().

```mermaid
graph TB
    subgraph "HuggingFace Space"
        HF_FILE["ltx-2-22b-dev.safetensors"]
        GEMMA_DIR["Gemma 3 Directory"]
    end
    
    subgraph "Code Entity Space (ltx-core/ltx-pipelines)"
        UTILS["hf_hub_utils"]
        BUILDER["SingleGPUModelBuilder<br/>(packages/ltx_core/src/ltx_core/loader/builder.py)"]
        SD_OPS["SDOps<br/>(packages/ltx_core/src/ltx_core/loader/sd_ops.py)"]
        GEMMA_ENC["GemmaTextEncoder<br/>(packages/ltx_core/src/ltx_core/text_encoders/gemma/model.py)"]
    end
    
    HF_FILE -- "downloaded via" --> UTILS
    UTILS -- "path provided to" --> BUILDER
    BUILDER -- "uses" --> SD_OPS
    GEMMA_DIR -- "loaded by" --> GEMMA_ENC
```

**Sources:** [packages/ltx-core/README.md:62-97](), [packages/ltx-core/src/ltx_core/loader/sd_ops.py:6-10](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:6-12]()

---

# Page: ComfyUI Integration

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py](packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py)

</details>



## Overview

ComfyUI is a node-based workflow interface that provides a visual alternative to the Python API. The LTX-2 ComfyUI integration wraps the `ltx-core` and `ltx-pipelines` packages as custom nodes, allowing users to leverage the model's multi-modal capabilities (video and audio) through a graph-based UI.

This integration relies on specific mapping logic to translate between ComfyUI's internal key structures and the LTX-2 model architecture, particularly for state-dict loading and component filtering.

**Sources:** [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-45](), [packages/ltx-core/README.md:5-14]()

## Key Renaming and Filtering

To ensure compatibility with ComfyUI's standard naming conventions and to facilitate loading from `.safetensors` checkpoints, `ltx-core` provides specific mapping and filtering constants via `SDOps`.

### Transformer and LoRA Renaming Maps
The `LTXV_MODEL_COMFY_RENAMING_MAP` and LoRA-specific maps provide a translation layer between standard LTX-2 transformer keys and the naming expected by ComfyUI loaders. These maps handle the stripping of `diffusion_model.` prefixes and the mapping of LoRA `A/B` weight suffixes.

| Map Name | Function | Source |
|-----------|----------|--------|
| `LTXV_MODEL_COMFY_RENAMING_MAP` | Standard mapping for LTX-2 Transformer keys in ComfyUI. | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:44-47]() |
| `LTXV_LORA_COMFY_RENAMING_MAP` | Strips `diffusion_model.` prefix from keys. | [packages/ltx-core/src/ltx_core/loader/sd_ops.py:135-137]() |
| `LTXV_LORA_COMFY_TARGET_MAP` | Strips prefix and maps `.lora_A.weight`/`.lora_B.weight` to `.weight`. | [packages/ltx-core/src/ltx_core/loader/sd_ops.py:139-145]() |

### VAE and Audio Key Filters
Because LTX-2 checkpoints often bundle multiple components (Video VAE, Audio VAE, Vocoder), the integration uses key filters to isolate the relevant weights for each sub-system during loading.

| Component | Filter Constant | Source |
|-----------|-----------------|--------|
| Video VAE Encoder | `VAE_ENCODER_COMFY_KEYS_FILTER` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:61]() |
| Video VAE Decoder | `VAE_DECODER_COMFY_KEYS_FILTER` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:60]() |
| Audio VAE Encoder | `AUDIO_VAE_ENCODER_COMFY_KEYS_FILTER` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:33]() |
| Audio VAE Decoder | `AUDIO_VAE_DECODER_COMFY_KEYS_FILTER` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:32]() |
| Vocoder | `VOCODER_COMFY_KEYS_FILTER` | [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:34]() |

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:31-66]()

## Checkpoint Conversion and Loading

The `ltx-core` loader system, specifically `SDOps`, handles the actual data flow of weights into the models. When LTX-2 models are used in ComfyUI, they utilize the `SingleGPUModelBuilder` or `StreamingModelBuilder` to instantiate components.

### Model Loading Flow

```mermaid
graph TD
    subgraph "Checkpoint Space (Safetensors)"
        ["ltx-2-19b.safetensors"]
    end

    subgraph "Code Entity Space (ltx_core.loader)"
        ["SDOps"]
        ["SingleGPUModelBuilder"]
        ["StreamingModelBuilder"]
        ["SafetensorsModelStateDictLoader"]
    end

    subgraph "Model Entity Space (ltx_core.model)"
        ["LTXModel"]
        ["LTXModelConfigurator"]
    end

    ["ltx-2-19b.safetensors"] --> ["SafetensorsModelStateDictLoader"]
    ["SafetensorsModelStateDictLoader"] --> ["SDOps"]
    ["SDOps"] --> ["SingleGPUModelBuilder"]
    ["SDOps"] --> ["StreamingModelBuilder"]
    ["SingleGPUModelBuilder"] -- "from_config" --> ["LTXModelConfigurator"]
    ["StreamingModelBuilder"] -- "build" --> ["LTXModel"]
    ["LTXModelConfigurator"] --> ["LTXModel"]
```

**Sources:** [packages/ltx-core/src/ltx_core/loader/sd_ops.py:61-68](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:19-30](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:43-47](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:75]()

### LoRA Fusion
ComfyUI's LoRA nodes interact with LTX-2 via the `SingleGPUModelBuilder`. The `SDOps` mapping ensures that the keys in the LoRA safetensors match the internal `LTXModel` parameter names. During fusion, `bf16_fuse_rule` or `fp8_cast_fuse_rule` may be applied depending on the precision settings.

**Sources:** [packages/ltx-core/src/ltx_core/loader/sd_ops.py:135-145](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:24-28](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:67]()

## Pipeline Blocks and Data Flow

The `ltx-pipelines` package uses a "Pipeline Blocks" pattern which is highly compatible with ComfyUI's execution model. Each block (e.g., `PromptEncoder`, `DiffusionStage`) manages its own model lifecycle, building the model on `__call__` and freeing GPU memory immediately after.

### Data Flow between Blocks

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Text Prompt"]
        ["Generated Video"]
    end

    subgraph "Code Entity Space (ltx_pipelines.utils.blocks)"
        ["PromptEncoder"]
        ["DiffusionStage"]
        ["VideoDecoder"]
        ["LatentUpsampler"]
    end

    ["Text Prompt"] --> ["PromptEncoder"]
    ["PromptEncoder"] -- "Embeddings" --> ["DiffusionStage"]
    ["DiffusionStage"] -- "Latents" --> ["LatentUpsampler"]
    ["LatentUpsampler"] -- "Upsampled Latents" --> ["VideoDecoder"]
    ["VideoDecoder"] --> ["Generated Video"]
```

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:1-5](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:57-66](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:129-159]()

### Memory Management
The integration supports memory-efficient inference through **Block Streaming**. This is implemented via the `_streaming_model` context manager in the blocks utility, which handles the setup and teardown of `StreamingModelBuilder` instances. This allows the transformer to stream individual blocks through the GPU, essential for running the 19B model on consumer hardware.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:137-159](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:18-19]()

## Performance Optimizations

### FP8 and Quantization
The integration supports FP8 quantization. The `QuantizationPolicy` and `fp8_cast_fuse_rule` are used to manage how weights are cast and fused during model construction within ComfyUI workflows.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:67](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:101-113]()

### Attention Backends
ComfyUI users can leverage various attention backends. The `ltx-pipelines` blocks allow for setting the attention module op (e.g., `set_attention_module_op`) and configuring `AttentionCallable` types during the block's lifecycle.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:25](), [packages/ltx-pipelines/src/ltx_pipelines/utils/blocks.py:48-51]()

### Tiling and Scaling
The integration supports automatic tiling configuration for the VAE to handle high-resolution video within limited VRAM. The `tiling_config_for_vae` function determines the optimal `TilingConfig` based on the VAE type (Conv VAE vs DiffVAE) and available memory.

**Sources:** [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:80-126](), [packages/ltx-pipelines/src/ltx_pipelines/utils/helpers.py:71-78]()

---

# Page: HuggingFace Model Hub

# HuggingFace Model Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)

</details>



This page documents the distribution of LTX-2 models via the HuggingFace Hub, the internal utilities for Hub interaction, and the model formats used across the ecosystem. It covers the technical implementation of pushing trained LoRAs to the Hub and the organization of official model assets.

## Hub Utilities and Distribution

The `ltx-trainer` package provides `hf_hub_utils.py` to facilitate seamless integration with the HuggingFace Hub. This module handles repository creation, model card generation from templates, and automated uploading of weights and validation samples.

### Technical Implementation: push_to_hub

The `push_to_hub` function orchestrates the entire upload process. It uses a `tempfile.TemporaryDirectory` to aggregate all assets before performing a single folder upload via `api.upload_folder` to minimize API calls [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:45-76]().

```mermaid
sequenceDiagram
    participant T as "LtxvTrainer"
    participant U as "hf_hub_utils.py"
    participant H as "HuggingFace Hub API (HfApi)"
    participant FS as "Local Filesystem"

    T->>U: "push_to_hub(weights_path, samples, config)"
    U->>H: "create_repo(repo_id, exist_ok=True)"
    U->>FS: "Create temp_dir via tempfile.TemporaryDirectory()"
    U->>FS: "Copy weights to temp_dir via shutil.copy2()"
    U->>U: "Internal call: _create_model_card()"
    U->>FS: "Convert validation videos to GIFs via convert_video_to_gif()"
    U->>FS: "Write model_card.md from templates/model_card.md"
    U->>H: "api.upload_folder(temp_path, repo_id)"
    U->>FS: "Cleanup temp_dir (context manager)"
```
**Sources:** [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:15-82]()

### Model Card Generation
The system generates rich model cards using a Markdown template located at `templates/model_card.md` [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:124-127](). Key features include:
*   **Automatic GIF Conversion**: Validation videos are converted to GIF format using `imageio`. The frame rate is capped at 15 FPS to maintain reasonable file sizes for the Hub preview [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:90-108]().
*   **Validation Grid**: Creates a responsive HTML grid in the model card displaying validation samples alongside their respective prompts. The grid aims for a square layout with a maximum of 4 columns [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:142-184]().
*   **Metadata Extraction**: Extracts base model information, repository IDs, and validation prompts from the `LtxTrainerConfig` object [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:120-138]().

**Sources:** [packages/ltx-trainer/src/ltx_trainer/hf_hub_utils.py:113-184]()

## HuggingFace Repository Structure

LTX-2 requires models from three primary HuggingFace sources:

```mermaid
graph TB
    subgraph "Lightricks/LTX-2"
        [MAIN_REPO]["Main Repository<br/>huggingface.co/Lightricks/LTX-2"]
        
        [CHECKPOINTS]["Base Checkpoints<br/>━━━━━━━━━━<br/>ltx-2-19b-dev-fp8.safetensors<br/>ltx-2-19b-dev.safetensors<br/>ltx-2-19b-distilled.safetensors<br/>ltx-2-19b-distilled-fp8.safetensors"]
        
        [UPSCALERS]["Upscalers<br/>━━━━━━━━━━<br/>ltx-2-spatial-upscaler-x2-1.0.safetensors<br/>ltx-2-temporal-upscaler-x2-1.0.safetensors"]
        
        [DIST_LORA]["Distilled LoRA<br/>━━━━━━━━━━<br/>ltx-2-19b-distilled-lora-384.safetensors"]
    end
    
    subgraph "google/gemma-3-12b-it-qat-q4_0-unquantized"
        [GEMMA_REPO]["Gemma Repository"]
        
        [GEMMA_FILES]["Text Encoder Assets<br/>━━━━━━━━━━<br/>model weights<br/>tokenizer<br/>config files"]
    end
    
    subgraph "Individual LoRA Repositories"
        [IC_LORAS]["IC-LoRA Repositories<br/>━━━━━━━━━━<br/>LTX-2-19b-IC-LoRA-Canny-Control<br/>LTX-2-19b-IC-LoRA-Depth-Control<br/>LTX-2-19b-IC-LoRA-Pose-Control<br/>LTX-2-19b-IC-LoRA-Detailer"]
        
        [CAMERA_LORAS]["Camera Control Repositories<br/>━━━━━━━━━━<br/>LTX-2-19b-LoRA-Camera-Control-Dolly-In<br/>LTX-2-19b-LoRA-Camera-Control-Dolly-Out<br/>LTX-2-19b-LoRA-Camera-Control-Dolly-Left<br/>LTX-2-19b-LoRA-Camera-Control-Dolly-Right<br/>LTX-2-19b-LoRA-Camera-Control-Jib-Up<br/>LTX-2-19b-LoRA-Camera-Control-Jib-Down<br/>LTX-2-19b-LoRA-Camera-Control-Static"]
    end
    
    [MAIN_REPO] --> [CHECKPOINTS]
    [MAIN_REPO] --> [UPSCALERS]
    [MAIN_REPO] --> [DIST_LORA]
    
    [GEMMA_REPO] --> [GEMMA_FILES]
```

**Sources:** [packages/ltx-pipelines/README.md:9-15](), [packages/ltx-core/README.md:29-63]()

## Model Checkpoint Variants

The LTX-2 HuggingFace repository provides four main checkpoint variants. Users must download **one** of these checkpoints:

| Checkpoint File | Precision | Model Type | File Size | Use Case |
|----------------|-----------|------------|-----------|----------|
| `ltx-2-19b-dev-fp8.safetensors` | FP8 | Development | ~19GB | Lowest memory footprint, recommended for consumer GPUs |
| `ltx-2-19b-dev.safetensors` | FP16/BF16 | Development | ~38GB | Higher precision, best quality |
| `ltx-2-19b-distilled.safetensors` | FP16/BF16 | Distilled | ~38GB | Fastest inference (8 steps), high precision |
| `ltx-2-19b-distilled-fp8.safetensors` | FP8 | Distilled | ~19GB | Fastest inference with minimal memory |

### Checkpoint Selection Guidelines

**Development Checkpoints** (`dev` variants):
- Used with `TI2VidTwoStagesPipeline`, `TI2VidOneStagePipeline`, `ICLoraPipeline`, `KeyframeInterpolationPipeline`.
- Require full diffusion steps (reducible with gradient estimation [packages/ltx-pipelines/README.md:11]()).
- Support all LoRA types.
- Highest quality output.

**Distilled Checkpoints** (`distilled` variants):
- Used with `DistilledPipeline`.
- Require only 8 steps for stage 1, 4 steps for stage 2.
- Optimized for speed.
- Do not use the distilled LoRA (which is for Stage 2 refinement in standard pipelines).

**FP8 vs FP16 Precision**:
- FP8: Lower memory usage, minimal quality loss, enables running on 24GB GPUs via `QuantizationPolicy` [packages/ltx-core/src/ltx_core/quantization/policy.py:8-12]().
- FP16/BF16: Higher precision, best quality, requires 48GB+ VRAM for full pipelines without offloading.

**Sources:** [packages/ltx-pipelines/README.md:12-33](), [packages/ltx-core/README.md:58-60]()

## Required Components

All two-stage pipelines require these components in addition to a base checkpoint:

### Spatial Upscaler
*   **File**: `ltx-2-spatial-upscaler-x2-1.0.safetensors`
*   **Purpose**: 2x spatial resolution upsampling in stage 2 using `LatentUpsamplerConfigurator` [packages/ltx-core/README.md:41]().
*   **Required by**: All two-stage pipelines.

### Temporal Upscaler
*   **File**: `ltx-2-temporal-upscaler-x2-1.0.safetensors`
*   **Purpose**: 2x temporal frame interpolation in stage 2.
*   **Required by**: All two-stage pipelines.

### Gemma Text Encoder
*   **Repository**: `google/gemma-3-12b-it-qat-q4_0-unquantized`
*   **Purpose**: Text conditioning for video and audio generation via `GemmaTextEncoder` [packages/ltx-core/README.md:40]().
*   **Required by**: All pipelines.
The Gemma 3 12B text encoder generates separate conditioning embeddings for video and audio conditioning [packages/ltx-core/README.md:40]().

**Sources:** [packages/ltx-pipelines/README.md:28](), [packages/ltx-core/README.md:40-41]()

## Optional Components

### Distilled LoRA
*   **File**: `ltx-2-19b-distilled-lora-384.safetensors`
*   **Purpose**: Resolution adaptation for 384px generation.
*   **Required by**: Standard pipelines (e.g., `ti2vid_two_stages`) when targeting specific resolutions [packages/ltx-pipelines/README.md:26]().

### IC-LoRAs (Image Control LoRAs)
Used exclusively with `ICLoraPipeline` for video-to-video transformations:
*   **Canny Edge**, **Depth Map**, **Pose Skeleton**, and **Detail Enhancement**.
*   These are integrated via `ltx-core`'s LoRA fusion logic [packages/ltx-core/README.md:57]().

### Camera Control LoRAs
Add cinematic movements (Dolly In/Out, Jib Up/Down, Static) to text-to-video generation by fusing them into the transformer blocks [packages/ltx-core/README.md:13]().

**Sources:** [packages/ltx-pipelines/README.md:10-13](), [packages/ltx-core/README.md:57-60]()

## Component Dependencies by Pipeline

```mermaid
graph LR
    subgraph "Pipeline Requirements"
        [TI2V2]["TI2VidTwoStagesPipeline"]
        [TI2V1]["TI2VidOneStagePipeline"]
        [DIST]["DistilledPipeline"]
        [ICL]["ICLoraPipeline"]
        [KEYF]["KeyframeInterpolationPipeline"]
    end
    
    subgraph "Required Components"
        [CKPT]["Base Checkpoint<br/>one of 4 variants"]
        [GEMMA]["Gemma Text Encoder<br/>all files"]
        [SPATIAL]["Spatial Upscaler"]
        [TEMPORAL]["Temporal Upscaler"]
    end
    
    subgraph "Conditional Components"
        [DLORA]["Distilled LoRA"]
        [IC]["IC-LoRAs<br/>Canny/Depth/Pose/Detailer"]
        [CAM]["Camera LoRAs<br/>optional"]
    end
    
    [TI2V2] --> [CKPT]
    [TI2V2] --> [GEMMA]
    [TI2V2] --> [SPATIAL]
    [TI2V2] --> [TEMPORAL]
    [TI2V2] --> [DLORA]
    [TI2V2] -.->|optional| [CAM]
    
    [TI2V1] --> [CKPT]
    [TI2V1] --> [GEMMA]
    [TI2V1] --> [SPATIAL]
    [TI2V1] --> [TEMPORAL]
    [TI2V1] --> [DLORA]
    [TI2V1] -.->|optional| [CAM]
    
    [DIST] --> [CKPT]
    [DIST] --> [GEMMA]
    [DIST] --> [SPATIAL]
    [DIST] --> [TEMPORAL]
    
    [ICL] --> [CKPT]
    [ICL] --> [GEMMA]
    [ICL] --> [SPATIAL]
    [ICL] --> [TEMPORAL]
    [ICL] --> [IC]
    
    [KEYF] --> [CKPT]
    [KEYF] --> [GEMMA]
    [KEYF] --> [SPATIAL]
    [KEYF] --> [TEMPORAL]
    [KEYF] --> [DLORA]
```

**Sources:** [packages/ltx-pipelines/README.md:9-15](), [packages/ltx-pipelines/README.md:24-31]()

## File Format and Git LFS

All model files use the `.safetensors` format and are managed through Git LFS (Large File Storage). The repository's `.gitattributes` file configures the following patterns for LFS:

```
*.safetensors filter=lfs diff=lfs merge=lfs -text
*.sft filter=lfs diff=lfs merge=lfs -text
*.pt filter=lfs diff=lfs merge=lfs -text
```

**Sources:** [.gitattributes:2-4]()

## Model Loading Integration

The downloaded models are loaded by various components in the LTX-2 codebase:

```mermaid
graph TB
    subgraph "HuggingFace Assets"
        [CKPT_FILE]["Base Checkpoint (.safetensors)"]
        [GEMMA_DIR]["Gemma Text Encoder Directory"]
        [UPSCALE_FILE]["Upscaler (.safetensors)"]
        [LORA_FILE]["LoRA Weights (.safetensors)"]
    end
    
    subgraph "Code Entity Space"
        [LOADER]["SingleGPUModelBuilder / StreamingModelBuilder"]
        [LORA_LOAD]["FuseRule / SDOps in ltx-core"]
        [TEXT_ENC]["GemmaTextEncoder Class"]
        [TRANSFORMER]["LTXModel (Transformer)"]
    end
    
    [CKPT_FILE] --> [LOADER]
    [LORA_FILE] --> [LORA_LOAD]
    [GEMMA_DIR] --> [TEXT_ENC]
    [UPSCALE_FILE] --> [LOADER]
    
    [LOADER] --> [TRANSFORMER]
    [LORA_LOAD] --> [TRANSFORMER]
```

The model loading system supports both full-model loading into GPU memory via `SingleGPUModelBuilder` and block-streaming for memory-constrained environments via `StreamingModelBuilder` [packages/ltx-core/README.md:57-64](). LoRAs are fused into the transformer weights during the loading process using `SDOps` and `FuseRule` [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:6-10]().

**Sources:** [packages/ltx-core/README.md:57-64](), [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:6-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE-2](LICENSE-2)
- [LICENSE-2_x](LICENSE-2_x)
- [README.md](README.md)
- [packages/ltx-core/README.md](packages/ltx-core/README.md)
- [packages/ltx-core/src/ltx_core/color/yuv.py](packages/ltx-core/src/ltx_core/color/yuv.py)
- [packages/ltx-core/src/ltx_core/devices.py](packages/ltx-core/src/ltx_core/devices.py)
- [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py](packages/ltx-core/src/ltx_core/quantization/fp8_cast.py)
- [packages/ltx-pipelines/README.md](packages/ltx-pipelines/README.md)
- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and architectural concepts used in LTX-2 and LTX-2.5. It serves as a reference for engineers onboarding to the repository.

## Model Architecture Terms

### Asymmetric Dual-Stream DiT
The core architecture of LTX-2 is a Diffusion Transformer (DiT) that processes video and audio in parallel streams. The streams are "asymmetric" because the video stream typically contains ~14B parameters while the audio stream contains ~5B parameters [packages/ltx-core/README.md:35-36]().

### BasicAVTransformerBlock
The fundamental building block of the LTX-2 transformer. It implements self-attention for each modality and cross-modal attention allowing video to attend to audio and vice versa [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-181]().

### Modality
A structured container (usually `Modality` class) used to pass data through the transformer. It encapsulates the latent features, timestep embeddings, and positional information for a specific stream (video or audio) [packages/ltx-core/src/ltx_core/model/transformer/modality.py:1-10]().

### RoPE (Rotary Positional Embeddings)
LTX-2 uses RoPE for positional encoding. The implementation supports a `SPLIT` type where frequencies are applied across the embedding dimension [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:25-25]().

### AdaLN (Adaptive Layer Norm)
Used for conditioning the transformer on timesteps and text. `AdaLayerNormSingle` modulates the latent features using a scale and shift derived from the timestep and pooled text embeddings [packages/ltx-core/src/ltx_core/model/transformer/model.py:8-8]().

### Patchification
The process of converting 5D spatial-temporal latents `[B, C, F, H, W]` into 3D sequences `[B, seq_len, dim]` suitable for transformer processing [packages/ltx-core/README.md:48-48]().

### NADiffusionDecoder (DiffVAE)
A diffusion-based video VAE decoder introduced in LTX-2.5 that replaces standard convolutional decoding for higher fidelity. It uses **Neighborhood Attention (NATTEN)** to sharpen details [README.md:24-24](). It supports various optimization modes like `chunked_compile` and `combined_compile` [CHANGELOG.md:53-53]().

### Dual-Stream Data Flow
The following diagram illustrates how the `LTXModel` coordinates the two streams.

**LTX-2 Transformer Data Flow**
```mermaid
graph TD
    subgraph "Input_Space"
        V_Latents["Video Latents [B, C, F, H, W]"]
        A_Latents["Audio Latents [B, C, F]"]
        Prompt["Gemma Embeddings"]
    end

    subgraph "LTXModel_[packages/ltx-core/src/ltx_core/model/transformer/model.py]"
        V_Proj["patchify_proj [Linear]"]
        A_Proj["audio_patchify_proj [Linear]"]
        
        subgraph "BasicAVTransformerBlock_[packages/ltx-core/src/ltx_core/model/transformer/transformer.py]"
            V_Self["attn1 (Video Self-Attn)"]
            A_Self["audio_attn1 (Audio Self-Attn)"]
            V2A["video_to_audio_attn (Q:Audio, K/V:Video)"]
            A2V["audio_to_video_attn (Q:Video, K/V:Audio)"]
        end
    end

    V_Latents --> V_Proj
    A_Latents --> A_Proj
    V_Proj --> V_Self
    A_Proj --> A_Self
    V_Self <--> A2V
    A_Self <--> V2A
    Prompt --> V_Self
    Prompt --> A_Self
```
Sources: [packages/ltx-core/src/ltx_core/model/transformer/model.py:41-143](), [packages/ltx-core/src/ltx_core/model/transformer/transformer.py:86-181]()

## Training Concepts

### IC-LoRA (In-Context LoRA)
A specialized LoRA training strategy for video-to-video transformations. It conditions the model on "reference latents" (e.g., a pose map or depth map) to guide the generation of a target video [packages/ltx-trainer/docs/configuration-reference.md:29-29]().

### Flow Matching
The training objective used in LTX-2. It involves learning a vector field that maps a simple distribution (noise) to the data distribution. This is implemented via the `LTX2Scheduler` [packages/ltx-core/README.md:44-47]().

### Flexible Training Strategy
A unified conditioning framework in `ltx-trainer` that replaces legacy strategies. It uses `ModalityConfig` and `IntrinsicConditionBase` to express all training modes (T2V, I2V, A2V, etc.) through configuration rather than hardcoded logic [packages/ltx-trainer/src/ltx_trainer/trainer.py:100-100](), [packages/ltx-trainer/src/ltx_trainer/config.py:8-10]().

### SigmaBucketTracker
A utility used during training to track and log loss values across different noise levels (sigmas), providing visibility into how the model performs at different stages of the diffusion process [packages/ltx-trainer/src/ltx_trainer/trainer.py:50-50]().

## Inference & Optimization

### DFR (Diffusion Fidelity Rendering)
The production-quality generation path in LTX-2.5. It uses a **Detaling IC-LoRA**, generates interior **keyframe slots**, and performs a spatial detailing pass [README.md:66-69](). It can optionally use a **tiled spatial epilogue** for 4K output [CHANGELOG.md:7-7]().

### Block Streaming
A memory-optimization technique where transformer blocks are streamed through the GPU one at a time from pinned CPU buffers or disk, allowing large models to run on hardware with limited VRAM [packages/ltx-core/README.md:59-60]().

### NVFP4 (NVIDIA FP4)
A 4-bit floating point quantization format supported on Blackwell GPUs. LTX-2.5 supports `--quantization nvfp4-cast` (quantize during load) and `nvfp4-prequant` (load pre-quantized weights) [CHANGELOG.md:64-64]().

### FP8 Cast
A quantization technique where weights are stored in `float8_e4m3fn` and upcast to the input dtype (e.g., `bfloat16`) during the forward pass. This is implemented in `Fp8CastLinear` [packages/ltx-core/src/ltx_core/quantization/fp8_cast.py:99-117]().

### LoRA Fusion
The process of mathematically merging LoRA weights into the base model weights to avoid the overhead of separate LoRA layers during forward passes. Handled by `SingleGPUModelBuilder` [packages/ltx-core/README.md:63-65]().

### Component Association
The following diagram bridges the high-level pipeline components to their specific code entities.

**Pipeline Component Mapping**
```mermaid
graph LR
    subgraph "Pipeline_Orchestration"
        P["DFRPipeline_[ltx_pipelines.dfr_pipeline]"]
    end

    subgraph "ltx-core_Entities"
        Enc["GemmaTextEncoder_[ltx_core.text_encoders.gemma]"]
        Trans["LTXModel_[ltx_core.model.transformer]"]
        VAE["VideoDecoder_[ltx_core.model.video_vae]"]
        Sch["LTX2Scheduler_[ltx_core.components.schedulers]"]
        Gui["MultiModalGuider_[ltx_core.components.guiders]"]
    end

    P -- "Encodes_Text" --> Enc
    P -- "Denoising_Loop" --> Sch
    P -- "Step_Guidance" --> Gui
    P -- "Model_Forward" --> Trans
    P -- "Latent_to_Pixel" --> VAE
```
Sources: [packages/ltx-core/README.md:31-48](), [packages/ltx-pipelines/README.md:5-5](), [CHANGELOG.md:65-65]()

## Pipeline Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Keyframe Slots** | Extra model-generated frames at interior positions used in DFR to maintain temporal consistency. | [packages/ltx-core/README.md:52-52]() |
| **Spatial Epilogue** | A tiled 4K upscaling pass that runs after Stage 2 denoising in DFR. | [CHANGELOG.md:7-7]() |
| **Distilled Transformer** | A transformer fine-tuned for fast, few-step inference (typically 8 steps). | [README.md:50-51]() |
| **Spatial Upsampler** | A model that increases spatial resolution in latent space (x2). | [README.md:39-39]() |
| **Vocoder** | Neural vocoder that converts mel spectrograms to audio waveforms. | [packages/ltx-core/README.md:39-39]() |
| **HDR / EXR** | Support for High Dynamic Range video generation using BT.2020/HLG color spaces. | [packages/ltx-pipelines/README.md:10-10]() |

Sources: [README.md:51-77](), [packages/ltx-core/README.md:34-41](), [packages/ltx-pipelines/README.md:1-15](), [CHANGELOG.md:7-9]()