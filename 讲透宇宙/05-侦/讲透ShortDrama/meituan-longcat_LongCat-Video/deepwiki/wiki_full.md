# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- assets/LongCat-Video-Avatar-Tech-Report.pdf

</details>



## Purpose and Scope

This page provides a high-level introduction to the LongCat-Video system, a 13.6B parameter unified video generation framework. It covers the system's core capabilities (Text-to-Video, Image-to-Video, Video Continuation), architectural design principles, and the LongCat-Video-Avatar extension for audio-driven character animation.

For installation instructions and running your first inference, see [Getting Started](#2). For detailed architectural documentation, see [Core Architecture](#3). For information about specific generation modes, see [Generation Modes](#4). For the Avatar extension details, see [LongCat-Video-Avatar](#5).

---

## What is LongCat-Video?

LongCat-Video is a foundational video generation model that unifies multiple video synthesis tasks within a single 13.6B parameter framework [README.md:31-32](). The system employs a **dense transformer architecture** (not Mixture-of-Experts) with all 13.6B parameters activated during inference, distinguishing it from comparable systems like Wan 2.1 which uses 14B activated parameters from a 28B total [README.md:204-211]().

The model is built on a **latent diffusion framework** that operates in compressed space via a Variational Autoencoder (VAE), enabling efficient high-resolution video generation. The core computational engine is a 3D Diffusion Transformer (DiT) that processes spatial-temporal features through self-attention and cross-attention mechanisms.

**Sources:** [README.md:30-36](), [README.md:204-211]()

---

## System Capabilities

LongCat-Video provides five primary video generation modes through a unified architecture [README.md:35]():

| Generation Mode | Input | Output | Key Use Case |
|----------------|-------|--------|--------------|
| **Text-to-Video (T2V)** | Text prompt | 480p/720p video, 93 frames @ 30fps | Creating videos from natural language descriptions |
| **Image-to-Video (I2V)** | Image + text prompt | 480p/720p video, 93 frames @ 30fps | Animating static images with motion |
| **Video Continuation (VC)** | Video + text prompt | Extended video with 13-frame overlap | Seamlessly extending existing video content |
| **Long Video Generation** | Text prompt(s) | Multi-minute videos | Producing extended narratives without quality degradation |
| **Interactive Generation** | Sequential text prompts | Multi-segment video | Dynamic content creation with evolving prompts |

### Text-to-Video (T2V)

The `generate_t2v` method in `LongCatVideoPipeline` synthesizes video content directly from natural language descriptions. The system generates 93 frames at 480p resolution initially, which can be refined to 720p through the super-resolution pipeline [README.md:105-125]().

### Image-to-Video (I2V)

The `generate_i2v` method conditions video generation on an initial image frame, animating the static content according to a text prompt. The input image is encoded into latent space and used as a conditioning signal throughout the diffusion process [README.md:127-135]().

### Video Continuation (VC)

The `generate_vc` method extends existing video content by using conditioning frames from the input video. The system is natively pretrained on video continuation tasks, enabling it to produce minutes-long videos without color drifting [README.md:36](). Video segments typically overlap by 13 frames to ensure temporal consistency [README.md:137-144]().

### Long Video Generation

Long video generation chains multiple video continuation calls to produce minutes-long content. The system's native pretraining on continuation tasks prevents quality degradation over time [README.md:36]().

### Interactive Generation

Interactive generation accepts sequential text prompts to create evolving video narratives. Each segment is generated using the previous segment as conditioning, allowing for dynamic storytelling [README.md:146-153]().

**Sources:** [README.md:30-35](), [README.md:105-153]()

---

## LongCat-Video-Avatar Extension

LongCat-Video-Avatar extends the base system with specialized capabilities for **audio-driven character animation** [README.md:49-50]().

### Key Avatar Features

- **Audio-Text-to-Video (AT2V):** Generate character animations from audio and text prompts.
- **Audio-Image-to-Video (AI2V):** Animate a reference image with audio-driven lip sync.
- **Single-stream audio:** Standard single-character animation.
- **Multi-stream audio:** Support for multi-character scenarios using `audio_type='para'` (merge) or `audio_type='add'` (concatenation) [README.md:175-185]().
- **Avatar 1.5 Upgrades:** Replaces Wav2Vec2 with Whisper-Large for more accurate lip synchronization and accelerates inference to 8 steps via step distillation [README.md:49]().

### Avatar-Specific Parameters

The Avatar system introduces specialized control parameters:

- **Audio CFG (3-5 optimal):** Controls lip synchronization strength [README.md:166-168]().
- **Reference image index (0-24 default):** Affects temporal consistency and reduces repetitive actions [README.md:166-168]().

**Sources:** [README.md:49-50](), [README.md:156-185]()

---

## System Architecture Overview

### Layered Architecture

The LongCat-Video system follows a layered architecture with clear separation between user interfaces, pipeline orchestration, model components, and optimization systems.

```mermaid
graph TB
    subgraph UI["User Interface Layer"]
        T2V_DEMO["run_demo_text_to_video.py"]
        I2V_DEMO["run_demo_image_to_video.py"]
        VC_DEMO["run_demo_video_continuation.py"]
        LONG_DEMO["run_demo_long_video.py"]
        INTER_DEMO["run_demo_interactive_video.py"]
        STREAMLIT["run_streamlit.py"]
    end
    
    subgraph PIPELINE["Pipeline Layer"]
        PIPE["LongCatVideoPipeline"]
        PIPE_T2V["generate_t2v()"]
        PIPE_I2V["generate_i2v()"]
        PIPE_VC["generate_vc()"]
        PIPE_REF["generate_refine()"]
        PIPE --> PIPE_T2V
        PIPE --> PIPE_I2V
        PIPE --> PIPE_VC
        PIPE --> PIPE_REF
    end
    
    subgraph MODELS["Model Components"]
        TOK["AutoTokenizer"]
        TE["UMT5EncoderModel"]
        VAE["AutoencoderKLWan"]
        SCHED["FlowMatchEulerDiscreteScheduler"]
        DIT["LongCatVideoTransformer3DModel<br/>13.6B parameters"]
    end
    
    subgraph OPT["Optimization Systems"]
        ATTN["Attention<br/>FlashAttention-2/3"]
        CP["Context Parallelism<br/>split_cp_2d / gather_cp_2d"]
        LORA["LoRA Adapters<br/>cfg_step_lora / refinement_lora"]
    end
    
    T2V_DEMO --> PIPE
    I2V_DEMO --> PIPE
    VC_DEMO --> PIPE
    LONG_DEMO --> PIPE
    INTER_DEMO --> PIPE
    STREAMLIT --> PIPE
    
    PIPE --> TOK
    PIPE --> TE
    PIPE --> VAE
    PIPE --> SCHED
    PIPE --> DIT
    
    DIT --> ATTN
    DIT --> CP
    DIT --> LORA
```

**Diagram: LongCat-Video System Layers**

The architecture consists of four distinct layers:

1. **User Interface Layer:** Entry points providing task-specific interfaces (e.g., `run_demo_text_to_video.py`, `run_streamlit.py`) [README.md:105-192]().
2. **Pipeline Layer:** The `LongCatVideoPipeline` class serves as the central orchestrator [README.md:105-153]().
3. **Model Components:** Core components including `UMT5EncoderModel` (text encoder), `AutoencoderKLWan` (VAE), and `LongCatVideoTransformer3DModel` (3D DiT) [README.md:92-100]().
4. **Optimization Systems:** Performance enhancement systems integrated into the DiT, such as `Attention` module backends and context parallelism [README.md:92]().

**Sources:** [README.md:92-192]()

---

### Core Components

The following table summarizes the five essential components:

| Component | Class Name | Purpose |
|-----------|------------|---------|
| **Tokenizer** | `AutoTokenizer` | Converts text prompts to token IDs |
| **Text Encoder** | `UMT5EncoderModel` | Encodes tokens into embeddings for cross-attention |
| **VAE** | `AutoencoderKLWan` | Encodes/decodes between pixel and latent space |
| **Scheduler** | `FlowMatchEulerDiscreteScheduler` | Manages diffusion timesteps and noise schedules |
| **DiT** | `LongCatVideoTransformer3DModel` | Core 13.6B parameter 3D transformer |

The **LongCatVideoTransformer3DModel** is the computational core. It processes latent tensors and consists of stacked transformer layers utilizing self-attention, cross-attention, and feed-forward networks.

**Sources:** [README.md:92-100]()

---

### Multi-Stage Generation Strategy

LongCat-Video employs a **coarse-to-fine generation strategy** across temporal and spatial axes [README.md:37]():

```mermaid
graph LR
    subgraph STAGE1["Stage 1: Base Generation"]
        S1_INPUT["Text/Image Input"]
        S1_GEN["Base Model<br/>No LoRA adapters"]
        S1_OUTPUT["480p Base Video"]
        S1_INPUT --> S1_GEN
        S1_GEN --> S1_OUTPUT
    end
    
    subgraph STAGE2["Stage 2: Distillation"]
        S2_LORA["Load cfg_step_lora"]
        S2_GEN["Enable LoRA"]
        S2_OUTPUT["Fast Inference<br/>16 steps"]
        S2_LORA --> S2_GEN
        S2_GEN --> S2_OUTPUT
    end
    
    subgraph STAGE3["Stage 3: Refinement"]
        S3_LORA["Load refinement_lora"]
        S3_BSA["Enable BSA"]
        S3_GEN["720p Upscaling"]
        S3_OUTPUT["720p High-Res Video"]
        S3_LORA --> S3_BSA
        S3_BSA --> S3_GEN
        S3_GEN --> S3_OUTPUT
    end
    
    S1_OUTPUT --> S2_LORA
    S2_OUTPUT --> S3_LORA
```

**Diagram: Three-Stage Progressive Refinement Pipeline**

The stages operate as follows:
- **Stage 1:** Generates initial 480p content using the full base model.
- **Stage 2 (Distillation):** Loads `cfg_step_lora` to reduce inference steps (e.g., from 50 to 16) [README.md:49]().
- **Stage 3 (Refinement):** Loads `refinement_lora` and uses Block Sparse Attention (BSA) to upscale to 720p [README.md:37]().

**Sources:** [README.md:35-37](), [README.md:49]()

---

## Model Specifications

### Architecture Characteristics

| Specification | Value |
|--------------|-------|
| **Total Parameters** | 13.6B |
| **Architecture Type** | Dense Transformer [README.md:204-211]() |
| **Model Class** | `LongCatVideoTransformer3DModel` |
| **Attention Backend** | FlashAttention-2/3, xformers [README.md:92]() |

### Output Specifications

| Output Type | Resolution | Frame Rate |
|------------|-----------|-----------|
| **Base Generation** | 480p | 15fps |
| **Refined Output** | 720p | 30fps [README.md:37]() |

### Comparison with Similar Systems

| System | Architecture | Activated Params | T2V MOS |
|--------|-------------|------------------|---------|
| **LongCat-Video** | Dense | 13.6B | 3.38 |
| **Wan 2.1-T2V-A14B** | MoE | 14B | 3.35 |

LongCat-Video achieves performance comparable to leading open-source and commercial solutions [README.md:38]().

**Sources:** [README.md:196-226](), [README.md:37-38]()

---

## Performance Characteristics

### Inference Efficiency

LongCat-Video achieves efficiency through:
1. **FlashAttention:** Enabled by default in the model config [README.md:92]().
2. **Block Sparse Attention (BSA):** Enhances efficiency at high resolutions [README.md:37]().
3. **Context Parallelism:** Distributes processing across multiple GPUs [README.md:105-115]().
4. **Step Distillation:** Reduces inference steps for faster generation [README.md:49]().

### Memory Management

The system implements memory management via:
- **Explicit GC:** `torch_gc()` function calls.
- **Context Parallelism:** Splits spatial dimensions to reduce per-GPU VRAM usage [README.md:115]().

**Sources:** [README.md:37](), [README.md:92](), [README.md:105-115]()

---

## Repository Structure

The codebase is organized into task-specific entry points:

| Script | Purpose |
|--------|---------|
| `run_demo_text_to_video.py` | T2V generation [README.md:105]() |
| `run_demo_image_to_video.py` | I2V animation [README.md:127]() |
| `run_demo_video_continuation.py` | Video extension [README.md:137]() |
| `run_demo_long_video.py` | Minutes-long video generation [README.md:141]() |
| `run_demo_avatar_single_audio_to_video.py` | Avatar animation [README.md:156]() |

**Sources:** [README.md:105-156]()

---

## Model Weights and Checkpoints

Weights are hosted on HuggingFace:

| Model | HuggingFace Repository |
|-------|---------|
| **LongCat-Video** | `meituan-longcat/LongCat-Video` [README.md:98]() |
| **LongCat-Video-Avatar** | `meituan-longcat/LongCat-Video-Avatar` [README.md:99]() |
| **LongCat-Video-Avatar-1.5** | `meituan-longcat/LongCat-Video-Avatar-1.5` [README.md:100]() |

**Sources:** [README.md:98-100]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- requirements.txt

</details>



This page provides a practical guide to installing LongCat-Video and running your first inference. It covers the essential steps to set up your environment, download model weights, and execute basic generation tasks across the supported modes: Text-to-Video, Image-to-Video, Video-Continuation, and the LongCat-Video-Avatar extension.

For detailed information about specific dependencies and version requirements, see [Installation & Dependencies](#2.1). For comprehensive documentation of all inference options and command-line arguments, see [Running Demos](#2.3). For architectural details about how the system works, see [Core Architecture](#3).

---

## Prerequisites

Before installing LongCat-Video, ensure your system meets the following requirements:

| Requirement | Specification |
|------------|---------------|
| **Operating System** | Linux (Ubuntu 20.04+ recommended) |
| **Python Version** | 3.10 [README.md:70]() |
| **CUDA Version** | 12.4 or compatible [README.md:74]() |
| **GPU Memory** | Minimum 24GB VRAM (e.g., NVIDIA RTX 3090, A5000, or better) |
| **Disk Space** | ~30GB for model weights and dependencies |

**Multi-GPU Support**: For distributed inference using context parallelism, you need multiple GPUs with NVLink or similar high-bandwidth interconnects [README.md:118-123]().

Sources: [README.md:54-74]()

---

## Installation Workflow

The following diagram illustrates the installation process and component dependencies:

**Installation Flow with Code Entities**

```mermaid
graph TB
    START["Start Installation"]
    
    subgraph "Environment Setup"
        CLONE["git clone<br/>LongCat-Video repo"]
        CONDA["conda create -n longcat-video<br/>python=3.10"]
        ACTIVATE["conda activate<br/>longcat-video"]
    end
    
    subgraph "Core Dependencies"
        TORCH["pip install torch==2.6.0<br/>torchvision==0.21.0<br/>torchaudio==2.6.0"]
        FLASH_DEPS["pip install ninja<br/>psutil packaging"]
        FLASH["pip install<br/>flash_attn==2.7.4.post1"]
    end
    
    subgraph "Additional Requirements"
        REQ["pip install -r requirements.txt"]
        AVATAR_REQ["pip install -r requirements_avatar.txt<br/>conda install librosa ffmpeg"]
        
        TRANS["transformers==4.41.0"]
        DIFF["diffusers==0.35.1"]
        EINOPS["einops==0.8.0"]
        AV["av==12.0.0"]
        CV["opencv-python==4.9.0.80"]
    end
    
    subgraph "Model Weights"
        HF_CLI["pip install huggingface_hub[cli]"]
        DOWNLOAD["huggingface-cli download<br/>meituan-longcat/LongCat-Video"]
    end
    
    READY["Ready for Inference"]
    
    START --> CLONE
    CLONE --> CONDA
    CONDA --> ACTIVATE
    ACTIVATE --> TORCH
    TORCH --> FLASH_DEPS
    FLASH_DEPS --> FLASH
    FLASH --> REQ
    REQ --> AVATAR_REQ
    
    AVATAR_REQ --> TRANS
    AVATAR_REQ --> DIFF
    AVATAR_REQ --> EINOPS
    AVATAR_REQ --> AV
    AVATAR_REQ --> CV
    
    TRANS --> HF_CLI
    HF_CLI --> DOWNLOAD
    DOWNLOAD --> READY
```

Sources: [README.md:59-108](), [requirements.txt:1-15]()

---

## Step-by-Step Installation

For a detailed breakdown of the installation process, including environment configuration and backend selection, see [Installation & Dependencies](#2.1).

### 1. Repository and Environment
Clone the repository and create a Python 3.10 environment [README.md:59-71]().

### 2. Core Libraries
Install PyTorch 2.6.0 with CUDA 12.4 support [README.md:74](). FlashAttention-2 is required for optimal performance and is enabled by default [README.md:80,92]().

### 3. Dependency Lists
Install standard generation requirements via `requirements.txt` [README.md:83](). If using Avatar features, additional packages like `librosa` and `ffmpeg` are required via `requirements_avatar.txt` [README.md:86-88]().

Sources: [README.md:59-92](), [requirements.txt:1-15]()

---

## Model Download

LongCat-Video requires downloading specific model checkpoints from HuggingFace. For detailed instructions and direct links, see [Model Download](#2.2).

The primary checkpoints available are:
*   **LongCat-Video**: Foundational model for T2V, I2V, and VC [README.md:98]().
*   **LongCat-Video-Avatar-1.5**: Upgraded audio-driven generation model using Whisper-large-v3 [README.md:100]().

Weights should be downloaded using `huggingface-cli` and placed in the `./weights/` directory [README.md:102-108]().

Sources: [README.md:94-108]()

---

## Running Your First Inference

Once installation is complete, you can generate video using single-GPU or multi-GPU configurations. For a full list of demo scripts and commands, see [Running Demos](#2.3).

### Quick Start: Text-to-Video
```bash
torchrun run_demo_text_to_video.py \
    --checkpoint_dir=./weights/LongCat-Video \
    --enable_compile
```
This command initializes the pipeline and generates a 720p video at 30fps [README.md:111-114]().

### Multi-GPU with Context Parallelism
For faster inference on multiple GPUs, use the `--context_parallel_size` flag [README.md:122]():
```bash
torchrun --nproc_per_node=2 run_demo_text_to_video.py \
    --context_parallel_size=2 \
    --checkpoint_dir=./weights/LongCat-Video
```

**Execution Flow with Code Entities**

```mermaid
graph LR
    subgraph "Entry Points"
        T2V["run_demo_text_to_video.py"]
        I2V["run_demo_image_to_video.py"]
        VC["run_demo_video_continuation.py"]
        AVATAR["run_demo_avatar.py"]
        STREAM["run_streamlit.py"]
    end
    
    subgraph "Core Pipeline"
        PIPE["LongCatVideoPipeline"]
        
        T2V_FUNC["generate_t2v()"]
        I2V_FUNC["generate_i2v()"]
        VC_FUNC["generate_vc()"]
    end
    
    subgraph "Core Models"
        DIT["LongCatVideoTransformer3DModel"]
        VAE["AutoencoderKLWan"]
        TEXT["UMT5EncoderModel"]
        SCHED["FlowMatchEulerDiscreteScheduler"]
    end
    
    T2V --> PIPE
    I2V --> PIPE
    VC --> PIPE
    AVATAR --> PIPE
    STREAM --> PIPE
    
    PIPE --> T2V_FUNC
    PIPE --> I2V_FUNC
    PIPE --> VC_FUNC
    
    T2V_FUNC --> DIT
    I2V_FUNC --> DIT
    VC_FUNC --> DIT
    
    PIPE --> TEXT
    PIPE --> VAE
    PIPE --> SCHED
```

Sources: [README.md:111-131]()

---

## Next Steps

Now that you have LongCat-Video installed and running, explore:

- **[Installation & Dependencies](#2.1)**: Detailed breakdown of each dependency and backend configuration.
- **[Model Download](#2.2)**: Specific HuggingFace repository IDs and checkpoint structures.
- **[Running Demos](#2.3)**: Comprehensive guide to all demo scripts including Avatar and long video generation.
- **[Core Architecture](#3)**: Understand the unified framework and the role of the 13.6B parameter DiT.
- **[LongCat-Video-Avatar](#5)**: Learn about expressive audio-driven character animation.

Sources: [README.md:31-51]()

---

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- requirements_avatar.txt

</details>



## Purpose and Scope

This page provides detailed instructions for installing LongCat-Video and its dependencies. It covers environment setup, PyTorch installation with CUDA support, FlashAttention compilation, and package dependencies for both the base system and the Avatar extension. For downloading model checkpoints, see Model Download. For running your first inference, see Running Demos.

---

## System Requirements

LongCat-Video requires the following system configuration:

| Requirement | Specification |
|-------------|---------------|
| **Python Version** | 3.10 |
| **CUDA Version** | 12.4 (recommended) or compatible |
| **PyTorch Version** | 2.6.0 |
| **GPU Memory** | Minimum 24GB VRAM for single-GPU inference |
| **Operating System** | Linux (tested), macOS/Windows may require modifications |

The 13.6B parameter transformer model necessitates substantial GPU memory. Multi-GPU inference via context parallelism is recommended for memory-constrained systems (see Context Parallelism).

---

## Installation Flow

The installation process follows a sequential dependency chain where later components depend on earlier ones being correctly installed.

### Installation Dependency Graph

```mermaid
graph TD
    REPO["Clone Repository<br/>git clone"]
    CONDA["Create Conda Environment<br/>python=3.10"]
    TORCH["Install PyTorch 2.6.0<br/>with CUDA 12.4"]
    NINJA["Install Build Tools<br/>ninja, psutil, packaging"]
    FLASH["Compile FlashAttention<br/>flash_attn==2.7.4.post1"]
    REQUIREMENTS["Install requirements.txt<br/>Core dependencies"]
    LIBROSA["Install Audio Libraries<br/>librosa, ffmpeg"]
    REQ_AVATAR["Install requirements_avatar.txt<br/>Avatar dependencies"]
    
    REPO --> CONDA
    CONDA --> TORCH
    TORCH --> NINJA
    NINJA --> FLASH
    FLASH --> REQUIREMENTS
    REQUIREMENTS --> LIBROSA
    LIBROSA --> REQ_AVATAR
```

---

## Step 1: Repository Clone

Clone the repository with the main branch only to reduce download size:

```bash
git clone --single-branch --branch main https://github.com/meituan-longcat/LongCat-Video
cd LongCat-Video
```

The `--single-branch` flag prevents downloading unnecessary branches, reducing clone time.

---

## Step 2: Conda Environment Setup

Create and activate an isolated Conda environment with Python 3.10:

```bash
conda create -n longcat-video python=3.10
conda activate longcat-video
```

The environment name `longcat-video` is conventional but can be customized. Python 3.10 is required for compatibility with PyTorch 2.6.0 and FlashAttention 2.7.4.

---

## Step 3: PyTorch Installation

Install PyTorch 2.6.0 with CUDA 12.4 support from the official wheel repository:

```bash
pip install torch==2.6.0+cu124 torchvision==0.21.0+cu124 torchaudio==2.6.0 \
    --index-url https://download.pytorch.org/whl/cu124
```

### CUDA Version Compatibility

If your system uses a different CUDA version, modify the installation command accordingly:

| CUDA Version | PyTorch Wheel Suffix | Index URL |
|--------------|---------------------|-----------|
| 12.4 | `+cu124` | `https://download.pytorch.org/whl/cu124` |
| 12.1 | `+cu121` | `https://download.pytorch.org/whl/cu121` |
| 11.8 | `+cu118` | `https://download.pytorch.org/whl/cu118` |

The CUDA version must match your system's installed NVIDIA driver capabilities. Verify your CUDA version with `nvidia-smi`.

**Sources:** [requirements.txt:1-1]()

---

## Step 4: FlashAttention Build Dependencies

FlashAttention 2 requires compilation from source with specific build tools:

```bash
pip install ninja
pip install psutil
pip install packaging
```

### Build Tool Requirements

| Package | Purpose |
|---------|---------|
| `ninja` | Fast build system for C++/CUDA compilation |
| `psutil` | System resource monitoring during compilation |
| `packaging` | Version parsing for dependency resolution |

These packages are prerequisites for the FlashAttention compilation process, which involves CUDA kernel code generation and linking.

**Sources:** [requirements.txt:8-8]()

---

## Step 5: FlashAttention Installation

Compile and install FlashAttention 2.7.4.post1:

```bash
pip install flash-attn==2.7.4.post1
```

### FlashAttention Compilation Notes

- **Compilation Time**: First installation may take 10-30 minutes depending on GPU architecture
- **GPU Requirements**: Requires CUDA compute capability ≥ 8.0 (Ampere or newer)
- **Memory Requirements**: Compilation requires ~8GB system RAM
- **Cache Location**: Compiled kernels are cached in `~/.cache/torch_extensions`

FlashAttention provides optimized attention kernels that reduce memory consumption from O(N²) to O(N) for sequence length N. The system uses FlashAttention as the default attention backend (see Attention Backend Selection).

**Troubleshooting**: If compilation fails, ensure CUDA development tools (`nvcc`) are accessible in your PATH and match the PyTorch CUDA version.

**Sources:** [requirements.txt:11-11]()

---

## Step 6: Core Dependencies

Install the primary package dependencies from `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Core Dependency Breakdown

```mermaid
graph LR
    subgraph "Model Components"
        TORCH["torch==2.6.0"]
        TRANS["transformers==4.41.0<br/>UMT5 text encoder"]
        DIFF["diffusers==0.35.1<br/>Pipeline framework"]
    end
    
    subgraph "Computation"
        NUMPY["numpy==1.26.4<br/>Array operations"]
        EINOPS["einops==0.8.0<br/>Tensor reshaping"]
        FLASH["flash-attn==2.7.4.post1<br/>Attention backend"]
    end
    
    subgraph "Video Processing"
        AV["av==12.0.0<br/>Video encoding/decoding"]
        CV["opencv-python==4.9.0.80<br/>Image preprocessing"]
        IMAGEIO["imageio==2.37.0<br/>Frame I/O"]
        IMAGEIO_FF["imageio-ffmpeg==0.6.0<br/>Video codec support"]
    end
    
    subgraph "Utilities"
        LOGURU["loguru==0.7.2<br/>Logging"]
        FTFY["ftfy==6.2.0<br/>Text sanitization"]
        PSUTIL["psutil==6.0.0<br/>System monitoring"]
        PYARROW["pyarrow==20.0.0<br/>Data serialization"]
    end
    
    subgraph "Web UI"
        STREAMLIT["streamlit==1.50.0<br/>Demo interface"]
    end
```

### Key Dependency Functions

| Package | Usage in LongCat-Video |
|---------|------------------------|
| `transformers` | Loads UMT5 tokenizer and text encoder |
| `diffusers` | Provides base pipeline classes and schedulers |
| `einops` | Tensor rearrangement for spatial/temporal operations |
| `av` | Video decoding for I2V and VC tasks |
| `flash-attn` | Default attention implementation |
| `streamlit` | Web interface for interactive generation |

**Sources:** [requirements.txt:1-15]()

---

## Step 7: Avatar-Specific Dependencies

For LongCat-Video-Avatar functionality, install additional audio processing libraries:

```bash
conda install -c conda-forge librosa
conda install -c conda-forge ffmpeg
pip install -r requirements_avatar.txt
```

### Avatar Dependency Architecture

```mermaid
graph TB
    LIBROSA["librosa<br/>Audio feature extraction"]
    REQ_AVATAR["requirements_avatar.txt<br/>Additional avatar packages"]
    
    subgraph "Audio Processing Entities"
        SND["soundfile==0.13.1"]
        SOXR["soxr==0.5.0.post1"]
        LOUD["pyloudnorm==0.1.1"]
        SEP["audio-separator==0.30.2"]
    end
    
    subgraph "Inference Runtimes"
        ONNX["onnx==1.18.0"]
        ONNXR["onnxruntime==1.16.3"]
        TRITON["tritonserverclient==0.0.6"]
    end
    
    LIBROSA --> SND
    REQ_AVATAR --> SND
    REQ_AVATAR --> ONNX
    REQ_AVATAR --> SEP
```

### Avatar Package Roles

- **librosa / soundfile**: Extracts audio features and handles audio I/O for conditioning the diffusion model. [requirements_avatar.txt:4-7]()
- **audio-separator**: Used for isolating vocal tracks from background noise. [requirements_avatar.txt:9-9]()
- **onnx / onnxruntime**: Required for running optimized audio encoder models or specific avatar sub-modules. [requirements_avatar.txt:13-14]()
- **pyloudnorm**: Normalizes audio loudness to ensure consistent conditioning signals. [requirements_avatar.txt:10-10]()

Avatar generation extends the base pipeline with audio conditioning for lip synchronization (see Audio-Driven Animation).

**Sources:** [requirements_avatar.txt:1-19]()

---

## Step 8: Attention Backend Configuration

The system supports multiple attention implementations configurable via the DIT model configuration file.

### Attention Backend Selection Matrix

```mermaid
graph TB
    CONFIG["dit/config.json<br/>attention_type field"]
    
    FA2["FlashAttention-2<br/>flash_attn_2<br/>DEFAULT"]
    FA3["FlashAttention-3<br/>flash_attn_3"]
    XFORMERS["xFormers<br/>xformers"]
    BSA["Block Sparse Attention<br/>bsa<br/>REFINEMENT ONLY"]
    
    INSTALL_FA2["pip install flash_attn==2.7.4"]
    INSTALL_FA3["pip install flash_attn==3.x"]
    INSTALL_XFORMERS["pip install xformers"]
    INSTALL_BSA["Included in flash_attn"]
    
    CONFIG --> FA2
    CONFIG --> FA3
    CONFIG --> XFORMERS
    CONFIG --> BSA
    
    FA2 -.requires.-> INSTALL_FA2
    FA3 -.requires.-> INSTALL_FA3
    XFORMERS -.requires.-> INSTALL_XFORMERS
    BSA -.requires.-> INSTALL_BSA
```

### Backend Comparison

| Backend | Memory Efficiency | Speed | Precision | Use Case |
|---------|------------------|-------|-----------|----------|
| `flash_attn_2` | High | Fast | FP16/BF16 | Default for all tasks |
| `flash_attn_3` | Very High | Fastest | FP16/BF16 | Hopper GPUs (H100) |
| `xformers` | Medium | Medium | FP32/FP16 | Compatibility fallback |
| `bsa` | Highest | Fast | FP16/BF16 | 720p refinement stage only |

**FlashAttention-2** is enabled by default as it provides the best balance of speed and memory efficiency for Ampere/Ada GPUs. **FlashAttention-3** requires Hopper architecture (H100) and delivers 1.5-2x speedup. **Block Sparse Attention (BSA)** is automatically enabled during the refinement stage for high-resolution processing (see Block Sparse Attention).

**Sources:** [requirements.txt:11-11]()

---

## Installation Verification

After completing all installation steps, verify the setup:

### 1. Import Test

```bash
python -c "
import torch
import transformers
import diffusers
import flash_attn
import einops
import av
print('PyTorch version:', torch.__version__)
print('CUDA available:', torch.cuda.is_available())
print('CUDA version:', torch.version.cuda)
"
```

### 2. Avatar Dependencies (Optional)

```bash
python -c "
import librosa
import soundfile
import audio_separator
print('Librosa version:', librosa.__version__)
print('Soundfile version:', soundfile.__version__)
"
```

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| FlashAttention compilation failure | `nvcc not found` error | Ensure CUDA toolkit is installed and `nvcc` is in PATH |
| CUDA version mismatch | Runtime error during model load | Reinstall PyTorch with matching CUDA version |
| NumPy Version Conflict | `AttributeError: module 'numpy' has no attribute 'float'` | Ensure `numpy==1.26.4` is installed as specified. |

**Sources:** [requirements.txt:1-15](), [requirements_avatar.txt:1-19]()

---

# Page: Model Download

# Model Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf

</details>



**Purpose and Scope**: This page explains how to download the pre-trained model checkpoints required to run LongCat-Video inference. These checkpoints contain the trained weights for all model components including the 13.6B parameter 3D transformer, VAE, text encoder, and specialized LoRA adapters. For installing software dependencies, see Installation & Dependencies. For instructions on running the downloaded models, see Running Demos.

---

## Available Model Repositories

LongCat-Video provides three primary HuggingFace model repositories, catering to foundational generation and specialized avatar animation tasks.

### 1. LongCat-Video (Base Model)

| **Attribute** | **Details** |
|---------------|-------------|
| **HuggingFace Repository** | `meituan-longcat/LongCat-Video` |
| **Model Type** | Foundational video generation model |
| **Parameter Count** | 13.6B parameters |
| **Supported Tasks** | Text-to-Video (T2V), Image-to-Video (I2V), Video-Continuation (VC) |
| **License** | MIT License |

**Sources**: [README.md:31-40](), [README.md:96-98]()

### 2. LongCat-Video-Avatar (Legacy Extension)

| **Attribute** | **Details** |
|---------------|-------------|
| **HuggingFace Repository** | `meituan-longcat/LongCat-Video-Avatar` |
| **Model Type** | Audio-driven character animation (Wav2Vec2-based) |
| **Supported Tasks** | Audio-Text-to-Video (AT2V), Audio-Image-to-Video (AI2V), VC |
| **Audio Engine** | Wav2Vec2 |

**Sources**: [README.md:50-50](), [README.md:99-99]()

### 3. LongCat-Video-Avatar-1.5 (Upgraded Extension)

| **Attribute** | **Details** |
|---------------|-------------|
| **HuggingFace Repository** | `meituan-longcat/LongCat-Video-Avatar-1.5` |
| **Model Type** | Advanced audio-driven animation (Whisper-based) |
| **Audio Engine** | Whisper-Large-v3 |
| **Key Features** | 8-step distillation inference, multi-stream audio support |

**Sources**: [README.md:49-49](), [README.md:100-100]()

---

## Download Methods

### Using HuggingFace CLI (Recommended)

The recommended method is using `huggingface-cli`, which supports resumable downloads and efficient large file handling.

#### Step 1: Install CLI
```bash
pip install "huggingface_hub[cli]"
```
**Sources**: [README.md:102-102]()

#### Step 2: Download Commands
Download models into the `./weights/` directory as expected by the demo scripts.

**Base Model**:
```bash
huggingface-cli download meituan-longcat/LongCat-Video --local-dir ./weights/LongCat-Video
```

**Avatar 1.5 Model**:
```bash
huggingface-cli download meituan-longcat/LongCat-Video-Avatar-1.5 --local-dir ./weights/LongCat-Video-Avatar-1.5
```

**Sources**: [README.md:103-106]()

---

## Checkpoint Directory Structure

The internal structure of the downloaded weights is organized by component. The `LongCatVideoPipeline` expects these specific subdirectories to initialize its internal modules.

### Component Mapping

The following diagram illustrates how the local directory structure maps to the internal Python classes used for inference.

**Data Flow: Directory to Code Entities**

```mermaid
graph TD
    subgraph "Local Storage (./weights/LongCat-Video/)"
        D_DIT["/dit/"]
        D_VAE["/vae/"]
        D_TE["/text_encoder/"]
        D_TOK["/tokenizer/"]
        D_SCHED["/scheduler/"]
    end

    subgraph "Python Classes (Code Entity Space)"
        C_DIT["LongCatVideoTransformer3DModel"]
        C_VAE["AutoencoderKLWan"]
        C_TE["UMT5EncoderModel"]
        C_TOK["AutoTokenizer"]
        C_SCHED["FlowMatchEulerDiscreteScheduler"]
    end

    D_DIT -->|weights/config| C_DIT
    D_VAE -->|weights/config| C_VAE
    D_TE -->|weights/config| C_TE
    D_TOK -->|tokenizer.json| C_TOK
    D_SCHED -->|scheduler_config.json| C_SCHED

    C_DIT & C_VAE & C_TE & C_TOK & C_SCHED --> PIPELINE["LongCatVideoPipeline"]
```

**Sources**: [README.md:92-92](), [README.md:103-106]()

---

## LoRA and Distillation Weights

The LongCat-Video repository includes specialized `.safetensors` files within the `dit/` directory to support multi-stage generation and fast inference.

| **File Name** | **Associated Code Logic** | **Function** |
|---------------|---------------------------|--------------|
| `cfg_step_lora.safetensors` | `load_lora_weights()` | Enables 16-step distilled inference (Stage 2) |
| `refinement_lora.safetensors` | `generate_refine()` | Enables 720p spatial/temporal upscaling (Stage 3) |

### Refinement Workflow

The system uses a coarse-to-fine strategy. The base model generates a 480p preview, which is then refined using the LoRA weights.

**Refinement Process Diagram**

```mermaid
graph LR
    subgraph "Natural Language Prompt"
        PROMPT["'A cat running...'"]
    end

    subgraph "Base Generation (Stage 1)"
        BASE_DIT["LongCatVideoTransformer3DModel"]
        BASE_DIT -->|Output| V1["480p Video"]
    end

    subgraph "Refinement (Stage 3)"
        LORA["refinement_lora.safetensors"]
        BSA["Block Sparse Attention"]
        V1 --> REFINE_PROC["generate_refine()"]
        LORA & BSA --> REFINE_PROC
        REFINE_PROC -->|Output| V2["720p High-Res Video"]
    end

    PROMPT --> BASE_DIT
```

**Sources**: [README.md:37-37](), [README.md:49-49]()

---

## Verification and Configuration

### Configuration Inspection
The `dit/config.json` file dictates the attention backend used during the forward pass. Users can manually adjust this based on their hardware capabilities.

```json
{
  "attention_type": "flash_attn_2",
  "hidden_size": 4096,
  "num_layers": 40
}
```

**Sources**: [README.md:92-92]()

### Required Files Checklist
Ensure the following files exist after download for a successful pipeline initialization:
- `vae/diffusion_pytorch_model.safetensors`
- `dit/diffusion_pytorch_model.safetensors`
- `text_encoder/model.safetensors`
- `scheduler/scheduler_config.json`

For Avatar models, additional audio-specific encoders (e.g., Whisper for v1.5) are required.

**Sources**: [README.md:49-49](), [README.md:103-106]()

---

# Page: Running Demos

# Running Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- run_demo_image_to_video.py
- run_demo_long_video.py
- run_demo_text_to_video.py
- run_demo_video_continuation.py
- run_streamlit.py

</details>



This page provides practical guidance for executing the various demo scripts included with LongCat-Video. It covers command patterns for single-GPU and multi-GPU configurations, available demo scripts, common parameters, and expected outputs.

For information about installing dependencies and preparing the environment, see [Installation & Dependencies](#2.1). For downloading model checkpoints before running demos, see [Model Download](#2.2). For detailed documentation of the generation methods and pipeline API, see [LongCatVideoPipeline](#3.2) and [Generation Modes](#4).

## Demo Scripts Overview

The LongCat-Video repository includes several demo scripts, each demonstrating a specific generation capability. These scripts serve as both working examples and starting points for integration.

```mermaid
graph TB
    subgraph "Core Video Generation Demos"
        T2V["run_demo_text_to_video.py<br/>Text → Video"]
        I2V["run_demo_image_to_video.py<br/>Image + Text → Video"]
        VC["run_demo_video_continuation.py<br/>Video + Text → Extended Video"]
    end
    
    subgraph "Long Form Video Demos"
        LONG["run_demo_long_video.py<br/>Text → Multi-segment Long Video"]
    end
    
    subgraph "Interactive UI"
        STREAMLIT["run_streamlit.py<br/>Web Interface for All Modes"]
    end
    
    T2V --> PIPE["LongCatVideoPipeline.generate_t2v"]
    I2V --> PIPE2["LongCatVideoPipeline.generate_i2v"]
    VC --> PIPE3["LongCatVideoPipeline.generate_vc"]
    LONG --> PIPE4["LongCatVideoPipeline.generate_t2v + generate_vc"]
```

**Sources:** [run_demo_text_to_video.py:13-17](), [run_demo_image_to_video.py:14-17](), [run_demo_video_continuation.py:16-19](), [run_demo_long_video.py:13-16](), [run_streamlit.py:14-17]()

## Common Execution Pattern

All demo scripts follow a standardized execution pattern using PyTorch's distributed launcher `torchrun`, even for single-GPU execution. This provides a consistent interface and enables seamless scaling to multi-GPU configurations.

### Basic Command Structure

```bash
torchrun [DISTRIBUTED_OPTIONS] <script_name.py> [SCRIPT_ARGUMENTS]
```

**Key Components:**
- `torchrun`: PyTorch distributed launcher that manages process initialization.
- `DISTRIBUTED_OPTIONS`: Flags controlling process count (e.g., `--nproc_per_node`).
- `SCRIPT_ARGUMENTS`: Script-specific parameters like `--checkpoint_dir` and `--context_parallel_size`.

### Single-GPU Configuration

For single-GPU execution, `torchrun` creates a single process:

```bash
torchrun run_demo_text_to_video.py --checkpoint_dir=./weights/LongCat-Video --enable_compile
```

In this configuration:
- One process runs on the default GPU.
- `context_parallel_size` defaults to 1 [run_demo_text_to_video.py:156]().
- Full video resolution processed on single device.

### Multi-GPU Configuration

For multi-GPU execution, specify `--nproc_per_node` to launch multiple processes with context parallelism:

```bash
torchrun --nproc_per_node=2 run_demo_text_to_video.py --context_parallel_size=2 --checkpoint_dir=./weights/LongCat-Video --enable_compile
```

In this configuration:
- Two processes launch (ranks 0 and 1).
- `context_parallel_size=2` enables spatial splitting [run_demo_text_to_video.py:47-50]().
- Video height/width divided across GPUs based on optimal split logic [run_demo_text_to_video.py:51-52]().

**Sources:** [run_demo_text_to_video.py:38-52](), [run_demo_text_to_video.py:151-170]()

## Demo Execution Flow

Each demo script follows a multi-phase execution pattern involving base generation, distillation, and refinement.

```mermaid
graph TD
    subgraph "Phase 1: Initialization"
        DIST["dist.init_process_group<br/>(Initialize Distributed)"]
        CP["init_context_parallel<br/>(Setup CP size)"]
        LOAD["Component.from_pretrained<br/>(Load VAE, DiT, etc.)"]
    end
    
    subgraph "Phase 2: Base Generation"
        BASE["pipe.generate_t2v/i2v/vc<br/>(480p, 50 steps)"]
    end
    
    subgraph "Phase 3: Distillation Stage"
        LORA_DIST["pipe.dit.load_lora<br/>(cfg_step_lora)"]
        DISTILL["pipe.generate_t2v/i2v/vc<br/>(use_distill=True, 16 steps)"]
    end
    
    subgraph "Phase 4: Refinement Stage"
        LORA_REF["pipe.dit.load_lora<br/>(refinement_lora)"]
        BSA["pipe.dit.enable_bsa<br/>(Enable Block Sparse)"]
        REFINE["pipe.generate_refine<br/>(720p Upscaling)"]
    end
    
    DIST --> CP --> LOAD --> BASE --> LORA_DIST --> DISTILL --> LORA_REF --> BSA --> REFINE
```

**Sources:** [run_demo_text_to_video.py:45-143](), [run_demo_image_to_video.py:45-156]()

## Text-to-Video Demo

The `run_demo_text_to_video.py` script demonstrates the complete three-stage text-to-video generation workflow.

### Generation Stages

The script performs three sequential generations:

| Stage | Output File | Resolution | Steps | CFG Scale | LoRA |
|-------|-------------|------------|-------|-----------|------|
| Base | `output_t2v.mp4` | 480p | 50 | 4.0 | None |
| Distillation | `output_t2v_distill.mp4` | 480p | 16 | 1.0 | `cfg_step_lora` |
| Refinement | `output_t2v_refine.mp4` | 720p | 50 | N/A | `refinement_lora` |

### Key Implementation Details

- **Seeded Generation:** Uses a global seed combined with rank for reproducibility [run_demo_text_to_video.py:69-73]().
- **LoRA Management:** Adapters are loaded and enabled/disabled explicitly [run_demo_text_to_video.py:95-97](), [run_demo_text_to_video.py:112]().
- **BSA Activation:** Block Sparse Attention is enabled specifically for the refinement stage to handle high-resolution sequences [run_demo_text_to_video.py:123]().
- **Memory Management:** Calls `torch_gc()` between stages to clear cache [run_demo_text_to_video.py:21-23](), [run_demo_text_to_video.py:92]().

**Sources:** [run_demo_text_to_video.py:1-175]()

## Image-to-Video Demo

The `run_demo_image_to_video.py` script generates video from a static image combined with a text prompt.

### Differences from Text-to-Video

- **Input Image:** Loads an image from `assets/girl.png` using `load_image` [run_demo_image_to_video.py:29-30]().
- **I2V Pipeline Call:** Invokes `pipe.generate_i2v()` passing the image object [run_demo_image_to_video.py:81-90]().
- **Resizing:** The final output frames are resized back to the original `target_size` of the input image [run_demo_image_to_video.py:95]().

**Sources:** [run_demo_image_to_video.py:1-175]()

## Video Continuation Demo

The `run_demo_video_continuation.py` script extends an existing video with additional frames.

### Video Continuation Method

- **Input Video:** Loads a video from `assets/motorcycle.mp4` [run_demo_video_continuation.py:39-40]().
- **Conditioning:** Uses `num_cond_frames=13` to provide context from the original video [run_demo_video_continuation.py:43]().
- **KV Caching:** Enables `use_kv_cache=True` to speed up the continuation process [run_demo_video_continuation.py:105]().
- **Concatenation:** The generated output is concatenated with the original video (excluding overlapping conditioning frames) [run_demo_video_continuation.py:114]().

**Sources:** [run_demo_video_continuation.py:94-116]()

## Long Video Generation Demo

The `run_demo_long_video.py` script generates minutes-long videos through iterative segment generation.

### Long Video Strategy

1. **Initial Generation:** Generates the first segment using `generate_t2v` [run_demo_long_video.py:78-87]().
2. **Iterative Extension:** Loops through `num_segments` (default 11 for ~1 minute) calling `generate_vc` [run_demo_long_video.py:104-121]().
3. **KV Caching & Enhancement:** Uses `use_kv_cache=True` and `enhance_hf=True` to maintain quality and coherence across long sequences [run_demo_long_video.py:118-120]().
4. **Iterative Refinement:** After all segments are generated at 480p, the script iterates through them again to apply 720p refinement [run_demo_long_video.py:152-164]().

**Sources:** [run_demo_long_video.py:29-164]()

## Streamlit Web Interface

The `run_streamlit.py` script provides a web-based UI for interactive generation.

### Execution Command

```bash
streamlit run ./run_streamlit.py
```

### Key Features

- **Model Loading:** Caches the model using `@st.cache_resource` to avoid reloading on every UI interaction [run_streamlit.py:38-68]().
- **Mode Selection:** Supports T2V, I2V, and VC modes through a sidebar selector [run_streamlit.py:96-108]().
- **Dynamic Configuration:** Adjusts `num_inference_steps` and `guidance_scale` automatically based on whether "Distill Mode" is checked [run_streamlit.py:126-131]().
- **Refinement Support:** Includes an option to enable super-resolution mode [run_streamlit.py:111]().

**Sources:** [run_streamlit.py:1-175]()

## Common Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--checkpoint_dir` | `str` | `None` | Path to the directory containing model weights. |
| `--context_parallel_size` | `int` | `1` | Number of GPUs for spatial parallelism. |
| `--enable_compile` | `flag` | `False` | Enables `torch.compile` for the DiT model. |

**Sources:** [run_demo_text_to_video.py:151-170]()

## Memory Management

Due to the 13.6B parameter size, memory management is critical. Demos use the following pattern:

1. **Explicit GC:** `torch_gc()` clears CUDA cache and IPC [run_demo_text_to_video.py:21-23]().
2. **Deletion:** Intermediate tensors (like `output` or `output_distill`) are explicitly deleted [run_demo_text_to_video.py:91-92](), [run_demo_text_to_video.py:130-131]().
3. **Precision:** All models are loaded in `torch.bfloat16` to reduce VRAM footprint [run_demo_text_to_video.py:51-55]().

**Sources:** [run_demo_text_to_video.py:21-92]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/modules/longcat_video_dit.py
- longcat_video/pipeline_longcat_video.py

</details>



This document describes the overall system architecture of LongCat-Video, including the central `LongCatVideoPipeline` class, core model components, and their interactions during video generation. For detailed information about specific topics, see: [System Design Overview](#3.1), [LongCatVideoPipeline](#3.2), [Model Components](#3.3), and [Latent Diffusion Process](#3.4).

## System Overview

LongCat-Video implements a unified video generation framework built around a 13.6 billion parameter diffusion transformer architecture. The system operates in latent space using a variational autoencoder (VAE) for compression, enabling efficient generation of high-resolution videos across three primary tasks: Text-to-Video (T2V), Image-to-Video (I2V), and Video Continuation (VC).

The architecture follows a pipeline design pattern where `LongCatVideoPipeline` orchestrates five core components, manages the diffusion sampling process, and coordinates distributed computation across multiple GPUs when needed.

## Component Architecture

The following diagram illustrates the primary classes and their relationships in the codebase:

```mermaid
graph TB
    subgraph "Pipeline Class"
        Pipeline["LongCatVideoPipeline<br/>pipeline_longcat_video.py:59"]
    end
    
    subgraph "Core Model Components"
        Tokenizer["AutoTokenizer<br/>from transformers"]
        TextEncoder["UMT5EncoderModel<br/>from transformers"]
        VAE["AutoencoderKLWan<br/>modules/autoencoder_kl_wan.py"]
        Scheduler["FlowMatchEulerDiscreteScheduler<br/>modules/scheduling_flow_match_euler_discrete.py"]
        DiT["LongCatVideoTransformer3DModel<br/>modules/longcat_video_dit.py"]
    end
    
    subgraph "Generation Methods"
        T2V["generate_t2v()<br/>:402-609"]
        I2V["generate_i2v()<br/>:613-833"]
        VC["generate_vc()<br/>:837-1094"]
        Refine["generate_refine()<br/>:1098-1337"]
    end
    
    subgraph "Supporting Systems"
        VideoProc["VideoProcessor<br/>from diffusers"]
        ContextParallel["context_parallel_util<br/>context_parallel/"]
        KVCache["KV Cache System<br/>:327-350"]
    end
    
    Pipeline --> Tokenizer
    Pipeline --> TextEncoder
    Pipeline --> VAE
    Pipeline --> Scheduler
    Pipeline --> DiT
    Pipeline --> VideoProc
    
    Pipeline --> T2V
    Pipeline --> I2V
    Pipeline --> VC
    Pipeline --> Refine
    
    T2V -.uses.-> ContextParallel
    I2V -.uses.-> ContextParallel
    VC -.uses.-> ContextParallel
    VC -.uses.-> KVCache
    Refine -.uses.-> ContextParallel
    
    DiT -.distributed via.-> ContextParallel
```

**Sources:** [longcat_video/pipeline_longcat_video.py:59-86]()

## Pipeline Initialization

The `LongCatVideoPipeline` class is initialized with five required components, each serving a distinct role in the generation process:

| Component | Type | Purpose | Initialized At |
|-----------|------|---------|----------------|
| `tokenizer` | `AutoTokenizer` | Converts text prompts into token IDs | [longcat_video/pipeline_longcat_video.py:78]() |
| `text_encoder` | `UMT5EncoderModel` | Encodes tokenized text into embedding space | [longcat_video/pipeline_longcat_video.py:77]() |
| `vae` | `AutoencoderKLWan` | Encodes/decodes between pixel and latent space | [longcat_video/pipeline_longcat_video.py:76]() |
| `scheduler` | `FlowMatchEulerDiscreteScheduler` | Manages timestep scheduling for diffusion | [longcat_video/pipeline_longcat_video.py:79]() |
| `dit` | `LongCatVideoTransformer3DModel` | Core 13.6B parameter diffusion transformer | [longcat_video/pipeline_longcat_video.py:80]() |

The pipeline stores key configuration parameters derived from component configs:

- `vae_scale_factor_temporal`: Temporal compression factor (default: 4) from [longcat_video/pipeline_longcat_video.py:83]()
- `vae_scale_factor_spatial`: Spatial compression factor (default: 8) from [longcat_video/pipeline_longcat_video.py:84]()
- `video_processor`: Handles video preprocessing/postprocessing from [longcat_video/pipeline_longcat_video.py:85]()

**Sources:** [longcat_video/pipeline_longcat_video.py:68-86]()

## Core Data Flow

The following diagram shows how data flows through the pipeline during video generation:

```mermaid
graph LR
    subgraph "Input Processing"
        TextIn["Text Prompt<br/>str or List[str]"]
        ImageIn["Image Input<br/>PipelineImageInput"]
        VideoIn["Video Input<br/>List[Image.Image]"]
        
        TextIn --> TokenizeEncode["encode_prompt()<br/>:126-189"]
        TokenizeEncode --> Tokenizer["tokenizer<br/>:104-112"]
        Tokenizer --> TextEnc["text_encoder<br/>:115"]
        
        ImageIn --> PrepLatents["prepare_latents()<br/>:215-283"]
        VideoIn --> PrepLatents
        PrepLatents --> VAEEncode["vae.encode()<br/>:274"]
    end
    
    subgraph "Latent Space Operations"
        TextEnc --> PromptEmbeds["prompt_embeds<br/>torch.Tensor"]
        VAEEncode --> CondLatents["cond_latents<br/>torch.Tensor"]
        
        RandomNoise["Random Noise<br/>torch.randn()<br/>:251"]
        CondLatents --> Latents["latents<br/>B×C×T×H÷8×W÷8"]
        RandomNoise --> Latents
        
        TimestepSched["Scheduler<br/>get_timesteps_sigmas()<br/>:313-325"]
    end
    
    subgraph "Denoising Loop"
        Latents --> DiTForward["dit.forward()<br/>:568-573"]
        PromptEmbeds --> DiTForward
        TimestepSched --> DiTForward
        
        DiTForward --> NoisePred["noise_pred<br/>torch.Tensor"]
        NoisePred --> CFG["Classifier-Free Guidance<br/>optimized_scale()<br/>:368-377"]
        CFG --> SchedStep["scheduler.step()<br/>:593"]
        SchedStep --> Latents
    end
    
    subgraph "Output Decoding"
        SchedStep --> FinalLatents["Final Latents"]
        FinalLatents --> Denorm["denormalize_latents()<br/>:390-399"]
        Denorm --> VAEDecode["vae.decode()<br/>:604"]
        VAEDecode --> PostProc["video_processor<br/>postprocess_video()<br/>:605"]
        PostProc --> Output["Output Video<br/>np.ndarray"]
    end
```

**Sources:** [longcat_video/pipeline_longcat_video.py:90-124](), [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:556-598](), [longcat_video/pipeline_longcat_video.py:601-608]()

## Generation Method Dispatcher

The pipeline provides four primary generation methods, each tailored for specific video generation tasks:

```mermaid
graph TB
    Pipeline["LongCatVideoPipeline"]
    
    Pipeline --> T2V["generate_t2v()<br/>Text-to-Video<br/>:402-609"]
    Pipeline --> I2V["generate_i2v()<br/>Image-to-Video<br/>:613-833"]
    Pipeline --> VC["generate_vc()<br/>Video Continuation<br/>:837-1094"]
    Pipeline --> Refine["generate_refine()<br/>Super-Resolution<br/>:1098-1337"]
    
    T2V --> T2VInput["Inputs:<br/>- prompt<br/>- height, width<br/>- num_frames<br/>- guidance_scale"]
    I2V --> I2VInput["Inputs:<br/>- image<br/>- prompt<br/>- resolution<br/>- num_frames"]
    VC --> VCInput["Inputs:<br/>- video<br/>- prompt<br/>- num_cond_frames<br/>- use_kv_cache"]
    Refine --> RefineInput["Inputs:<br/>- stage1_video<br/>- prompt<br/>- spatial_refine_only<br/>- t_thresh"]
    
    T2VInput --> CommonFlow["Common Flow:<br/>1. encode_prompt()<br/>2. prepare_latents()<br/>3. Denoising Loop<br/>4. VAE Decode"]
    I2VInput --> CommonFlow
    VCInput --> CommonFlow
    RefineInput --> CommonFlow
    
    T2VOutput["Output:<br/>480p @ 15fps<br/>93 frames"]
    I2VOutput["Output:<br/>480p @ 15fps<br/>93 frames"]
    VCOutput["Output:<br/>480p @ 15fps<br/>93 frames"]
    RefineOutput["Output:<br/>720p @ 30fps<br/>Upscaled"]
    
    CommonFlow --> T2VOutput
    CommonFlow --> I2VOutput
    CommonFlow --> VCOutput
    CommonFlow --> RefineOutput
```

**Sources:** [longcat_video/pipeline_longcat_video.py:402-1337]()

### Method-Specific Characteristics

Each generation method implements specialized handling for its task:

**`generate_t2v`** [longcat_video/pipeline_longcat_video.py:402-609]():
- Generates video from pure text prompts without visual conditioning.
- Uses random latent initialization [longcat_video/pipeline_longcat_video.py:538-548]().
- Applies classifier-free guidance with optimized scaling [longcat_video/pipeline_longcat_video.py:575-587]().

**`generate_i2v`** [longcat_video/pipeline_longcat_video.py:613-833]():
- Conditions generation on a single input image.
- Encodes image through VAE into first latent frame [longcat_video/pipeline_longcat_video.py:752-769]().
- Sets first frame timestep to 0 during denoising [longcat_video/pipeline_longcat_video.py:788-789]().
- Only denoises frames after the first [longcat_video/pipeline_longcat_video.py:817]().

**`generate_vc`** [longcat_video/pipeline_longcat_video.py:837-1094]():
- Extends existing video with new frames.
- Uses configurable number of conditioning frames [longcat_video/pipeline_longcat_video.py:844]().
- Supports KV caching for efficiency via `_cache_clean_latents()` [longcat_video/pipeline_longcat_video.py:330-342]().
- Optional `enhance_hf` parameter adjusts timestep schedule [longcat_video/pipeline_longcat_video.py:984-993]().

**`generate_refine`** [longcat_video/pipeline_longcat_video.py:1098-1337]():
- Upscales low-resolution videos to high-resolution.
- Interpolates stage1 video to target resolution [longcat_video/pipeline_longcat_video.py:1230-1234]().
- Uses Block Sparse Attention (BSA) with 4-frame granularity [longcat_video/pipeline_longcat_video.py:1238-1251]().

**Sources:** [longcat_video/pipeline_longcat_video.py:402-1337]()

## Latent Space Operations

The system operates primarily in compressed latent space to reduce computational cost:

```mermaid
graph LR
    subgraph "Pixel Space"
        PixelVideo["Video Tensor<br/>B×C×T×H×W<br/>Range: [-1, 1]"]
    end
    
    subgraph "Latent Space"
        EncodedLatents["Encoded Latents<br/>B×16×T÷4×H÷8×W÷8<br/>Raw Output"]
        NormLatents["Normalized Latents<br/>normalize_latents()<br/>:379-388"]
        DenormLatents["Denormalized Latents<br/>denormalize_latents()<br/>:390-399"]
    end
    
    subgraph "Diffusion Process"
        NoisyLatents["Noisy Latents<br/>Timestep t"]
        DenoisedLatents["Denoised Latents<br/>Timestep t-1"]
    end
    
    PixelVideo -->|"vae.encode()<br/>8x spatial, 4x temporal"| EncodedLatents
    EncodedLatents -->|"Apply mean/std<br/>from config"| NormLatents
    
    NormLatents --> NoisyLatents
    NoisyLatents -->|"DiT + Scheduler"| DenoisedLatents
    DenoisedLatents -->|"Iterate"| NoisyLatents
    
    DenoisedLatents -->|"After all steps"| DenormLatents
    DenormLatents -->|"vae.decode()<br/>Upsample 8x, 4x"| PixelVideo
```

The VAE applies normalization using mean and standard deviation values from its config [longcat_video/pipeline_longcat_video.py:379-399](). The spatial compression factor of 8 and temporal compression factor of 4 reduce a 480×832×93 video to 60×104×24 latents.

**Sources:** [longcat_video/pipeline_longcat_video.py:83-85](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Prompt Encoding Pipeline

Text prompts are processed through multiple stages before reaching the transformer:

```mermaid
graph TD
    RawPrompt["Raw Text Prompt<br/>str or List[str]"]
    
    RawPrompt --> Clean["prompt_clean()<br/>:55-57"]
    Clean --> CleanedPrompt["Cleaned Prompt<br/>whitespace + ftfy"]
    
    CleanedPrompt --> TokenizeStep["tokenizer()<br/>:104-112"]
    TokenizeStep --> TokenIDs["input_ids<br/>torch.LongTensor<br/>Max Length: 512"]
    TokenizeStep --> AttentionMask["attention_mask<br/>torch.LongTensor"]
    
    TokenIDs --> TextEncoderStep["text_encoder()<br/>:115"]
    AttentionMask --> TextEncoderStep
    
    TextEncoderStep --> PromptEmbeds["prompt_embeds<br/>B×1×512×4096<br/>:116"]
    
    subgraph "Classifier-Free Guidance"
        PromptEmbeds --> ConcatCFG["torch.cat()<br/>:527-528"]
        NegativePrompt["negative_prompt<br/>empty string or custom"] --> NegTokenize["Tokenize + Encode<br/>:178-184"]
        NegTokenize --> NegEmbeds["negative_prompt_embeds<br/>B×1×512×4096"]
        NegEmbeds --> ConcatCFG
        ConcatCFG --> FinalEmbeds["Combined Embeds<br/>2B×1×512×4096<br/>[neg, pos]"]
    end
    
    FinalEmbeds --> DiT["DiT Transformer<br/>Cross-Attention"]
```

The `_get_t5_prompt_embeds()` method [longcat_video/pipeline_longcat_video.py:90-124]() handles text encoding, including padding to `max_sequence_length` (default 512 tokens).

**Sources:** [longcat_video/pipeline_longcat_video.py:43-57](), [longcat_video/pipeline_longcat_video.py:90-124](), [longcat_video/pipeline_longcat_video.py:126-189]()

## Diffusion Timestep Scheduling

The scheduler manages the denoising process across multiple timesteps:

```mermaid
graph TB
    subgraph "Scheduler Configuration"
        NumSteps["num_inference_steps<br/>int (e.g., 50)"]
        UseDistill["use_distill<br/>bool"]
        
        NumSteps --> GetTimesteps["get_timesteps_sigmas()<br/>:313-325"]
        UseDistill --> GetTimesteps
    end
    
    subgraph "Standard Schedule"
        GetTimesteps --> StandardPath["use_distill=False<br/>:323"]
        StandardPath --> LinearSigmas["torch.linspace(1, 0.001)<br/>50 steps"]
    end
    
    subgraph "Distillation Schedule"
        GetTimesteps --> DistillPath["use_distill=True<br/>:314-321"]
        DistillPath --> DistillIndices["50 fixed indices<br/>in [0, 1000]"]
        DistillIndices --> SubsampleIndices["Subsample to<br/>num_inference_steps"]
        SubsampleIndices --> DistillSigmas["Reduced sigmas<br/>16 steps typical"]
    end
    
    LinearSigmas --> SetTimesteps["scheduler.set_timesteps()<br/>:532"]
    DistillSigmas --> SetTimesteps
    
    SetTimesteps --> Timesteps["self.scheduler.timesteps<br/>torch.Tensor"]
    
    Timesteps --> Loop["Denoising Loop<br/>:557"]
    Loop --> DiTForward["dit(latents, t)<br/>:568-573"]
    DiTForward --> SchedulerStep["scheduler.step()<br/>:593"]
    SchedulerStep --> UpdatedLatents["Updated Latents<br/>x_t -> x_t-1"]
    UpdatedLatents -->|"Next iteration"| Loop
```

The distillation schedule [longcat_video/pipeline_longcat_video.py:314-321]() enables faster inference with fewer steps. For video continuation with `enhance_hf=True`, a custom schedule is applied [longcat_video/pipeline_longcat_video.py:984-993]().

**Sources:** [longcat_video/pipeline_longcat_video.py:313-325](), [longcat_video/pipeline_longcat_video.py:530-534](), [longcat_video/pipeline_longcat_video.py:984-993]()

## Classifier-Free Guidance Implementation

The pipeline implements an optimized variant of classifier-free guidance:

```mermaid
graph TB
    subgraph "Input Preparation"
        Latents["latents<br/>B×C×T×H×W"]
        PosPrompt["prompt_embeds<br/>B×1×512×4096"]
        NegPrompt["negative_prompt_embeds<br/>B×1×512×4096"]
        
        Latents --> Duplicate["torch.cat([latents] * 2)<br/>:563"]
        PosPrompt --> CombinePrompts["torch.cat([neg, pos])<br/>:527-528"]
        NegPrompt --> CombinePrompts
        
        Duplicate --> LatentInput["latent_model_input<br/>2B×C×T×H×W"]
        CombinePrompts --> PromptInput["Combined Prompts<br/>2B×1×512×4096"]
    end
    
    subgraph "Model Forward Pass"
        LatentInput --> DiT["dit.forward()<br/>:568-573"]
        PromptInput --> DiT
        Timestep["timestep"] --> DiT
        
        DiT --> NoisePred["noise_pred<br/>2B×C×T×H×W"]
    end
    
    subgraph "CFG Computation"
        NoisePred --> Split["chunk(2)<br/>:576"]
        Split --> Uncond["noise_pred_uncond<br/>B×C×T×H×W"]
        Split --> Cond["noise_pred_cond<br/>B×C×T×H×W"]
        
        Uncond --> Flatten1["reshape(B, -1)<br/>:580"]
        Cond --> Flatten2["reshape(B, -1)<br/>:579"]
        
        Flatten1 --> OptScale["optimized_scale()<br/>:368-377"]
        Flatten2 --> OptScale
        
        OptScale --> StStar["st_star<br/>B×1<br/>Optimal rescaling"]
    end
    
    subgraph "Final Prediction"
        StStar --> Formula["noise_pred_uncond * st_star +<br/>guidance_scale *<br/>(noise_pred_cond - noise_pred_uncond * st_star)<br/>:587"]
        Uncond --> Formula
        Cond --> Formula
        GuidanceScale["guidance_scale<br/>(e.g., 4.0)"] --> Formula
        
        Formula --> FinalPred["Final noise_pred<br/>B×C×T×H×W"]
    end
```

The `optimized_scale()` method [longcat_video/pipeline_longcat_video.py:368-377]() implements the CFG-Zero optimization, computing an optimal rescaling factor `st_star`.

**Sources:** [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

## KV Cache System for Video Continuation

Video continuation uses KV caching to avoid recomputing attention for conditioning frames:

```mermaid
graph TB
    subgraph "Cache Creation Phase"
        CondLatents["cond_latents<br/>First num_cond_latents<br/>:1023"]
        ZeroTimestep["timestep = 0<br/>:331"]
        EmptyEmbeds["empty_embeds<br/>Placeholder<br/>:333"]
        
        CondLatents --> CacheForward["dit.forward()<br/>return_kv=True<br/>skip_crs_attn=True<br/>:334-341"]
        ZeroTimestep --> CacheForward
        EmptyEmbeds --> CacheForward
        
        CacheForward --> KVDict["kv_cache_dict<br/>Dict[str, Tuple]<br/>:341"]
    end
    
    subgraph "Denoising with Cache"
        NewLatents["latents<br/>Only new frames<br/>:1026"]
        KVDict --> DenoisingLoop["Denoising Loop<br/>:1030-1079"]
        NewLatents --> DenoisingLoop
        
        DenoisingLoop --> DiTCached["dit.forward()<br/>kv_cache_dict=kv_cache_dict<br/>:1045-1052"]
        DiTCached --> NoisePred["noise_pred<br/>Only for new frames"]
        
        NoisePred --> UpdateNew["Update new latents<br/>:1073"]
    end
    
    subgraph "Final Concatenation"
        CondLatents --> ConcatFinal["torch.cat([cond, new])<br/>:1082"]
        UpdateNew --> FinalLatents["Final latents<br/>All frames"]
        FinalLatents --> ConcatFinal
    end
    
    ConcatFinal --> Decode["VAE Decode<br/>:1089"]
```

The `_cache_clean_latents()` method [longcat_video/pipeline_longcat_video.py:330-342]() computes and caches self-attention key-value pairs for conditioning frames.

**Sources:** [longcat_video/pipeline_longcat_video.py:327-350](), [longcat_video/pipeline_longcat_video.py:1022-1082]()

## Memory Management

The pipeline implements explicit memory management utilities:

```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

The `torch_gc()` function [longcat_video/pipeline_longcat_video.py:26-28]() is called at critical points, such as after VAE decoding of stage1 video in refinement [longcat_video/pipeline_longcat_video.py:1260-1261]().

**Sources:** [longcat_video/pipeline_longcat_video.py:26-28](), [longcat_video/pipeline_longcat_video.py:1260-1261](), [longcat_video/pipeline_longcat_video.py:1340-1361]()

---

# Page: System Design Overview

# System Design Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/utils/bukcet_config.py

</details>



## Purpose and Scope

This document explains the high-level system design of LongCat-Video, focusing on three key architectural decisions:

1.  **13.6B parameter dense architecture** - All parameters active during inference, providing consistent performance across Text-to-Video (T2V), Image-to-Video (I2V), and Video-Continuation (VC) tasks [README.md:31-38]().
2.  **Unified model design** - A single `LongCatVideoTransformer3DModel` handles T2V, I2V, VC, and Super-Resolution (SR) tasks via task-specific conditioning and timestep manipulation [README.md:35]().
3.  **Multi-stage generation strategy** - A coarse-to-fine pipeline (base → distillation → refinement) that utilizes LoRA adapters and Block Sparse Attention (BSA) to achieve 720p, 30fps outputs [README.md:37]().

For detailed documentation of individual components, see [LongCatVideoPipeline](#3.2), [Model Components](#3.3), and [Latent Diffusion Process](#3.4).

---

## 13.6B Parameter Dense Architecture

LongCat-Video is a foundational video generation model with **13.6 billion parameters** in a **dense architecture** (not mixture-of-experts). All parameters are activated during inference, providing consistent performance across different generation tasks without routing complexity [README.md:31-32]().

### Core Components

The system consists of five primary components that work together in the generation pipeline:

| Component | Class Name | Purpose | Parameter Count |
| :--- | :--- | :--- | :--- |
| **Pipeline Orchestrator** | `LongCatVideoPipeline` | Coordinates all components and implements generation modes | N/A (orchestration) |
| **Text Encoder** | `UMT5EncoderModel` | Encodes text prompts into embeddings | ~4.7B parameters (UMT5-XXL) |
| **DiT Transformer** | `LongCatVideoTransformer3DModel` | Core diffusion model that performs denoising in latent space | ~8.9B parameters |
| **VAE** | `AutoencoderKLWan` | Compresses videos to/from latent space | ~100M parameters |
| **Scheduler** | `FlowMatchEulerDiscreteScheduler` | Manages diffusion timestep scheduling | N/A (algorithmic) |

**Sources:** [README.md:31-38](), [longcat_video/pipeline_longcat_video.py:68-85]()

### Component Interaction Flow

The following diagram maps the high-level generation flow to the specific classes and methods implemented in the codebase.

```mermaid
graph TB
    subgraph "Input Layer"
        PROMPT["Text Prompt<br/>(str or List[str])"]
        IMAGE["Image Input<br/>(PipelineImageInput)"]
        VIDEO["Video Input<br/>(List[Image.Image])"]
    end
    
    subgraph "LongCatVideoPipeline"
        TOKENIZER["AutoTokenizer<br/>tokenize()"]
        TEXTENC["UMT5EncoderModel<br/>text_encoder"]
        
        subgraph "Generation Methods"
            T2V["generate_t2v()"]
            I2V["generate_i2v()"]
            VC["generate_vc()"]
            SR["generate_refine()"]
        end
        
        DIT["LongCatVideoTransformer3DModel<br/>dit.forward()"]
        SCHED["FlowMatchEulerDiscreteScheduler<br/>scheduler.step()"]
        VAE["AutoencoderKLWan<br/>vae.encode()/decode()"]
    end
    
    subgraph "Output Layer"
        LATENTS["Latent Tensor<br/>(B, 16, T', H', W')"]
        VIDEO_OUT["Video Output<br/>(B, N, H, W, C)"]
    end
    
    PROMPT --> TOKENIZER
    TOKENIZER --> TEXTENC
    
    PROMPT --> T2V
    IMAGE --> I2V
    VIDEO --> VC
    VIDEO --> SR
    
    T2V --> DIT
    I2V --> DIT
    VC --> DIT
    SR --> DIT
    
    TEXTENC --> DIT
    
    DIT --> SCHED
    SCHED --> DIT
    
    DIT --> LATENTS
    LATENTS --> VAE
    VAE --> VIDEO_OUT
```

**Sources:** [longcat_video/pipeline_longcat_video.py:68-85](), [longcat_video/pipeline_longcat_video.py:402-609]()

---

## Unified Model Design

LongCat-Video uses a **single `LongCatVideoTransformer3DModel`** to handle four distinct generation tasks. The model architecture (`self.dit`) remains identical across tasks; only the **conditioning strategy** and **timestep manipulation** differ.

### Task-Specific Conditioning Strategies

The system distinguishes between tasks by modifying the input latents and the `num_cond_latents` parameter passed to the DiT.

```mermaid
graph TB
    subgraph T2V["Text-to-Video: generate_t2v()"]
        T2V_INPUT["prepare_latents()<br/>Random Noise latents ~ N(0,1)"]
        T2V_COND["encode_prompt()<br/>Text Embedding only"]
        T2V_TIME["timestep = t.expand(batch_size)<br/>Uniform for all frames"]
        T2V_DIT["self.dit(hidden_states, timestep,<br/>encoder_hidden_states)"]
        
        T2V_INPUT --> T2V_DIT
        T2V_COND --> T2V_DIT
        T2V_TIME --> T2V_DIT
    end
    
    subgraph I2V["Image-to-Video: generate_i2v()"]
        I2V_INPUT["prepare_latents(image=image)<br/>First latent from vae.encode(image)<br/>Remaining latents ~ N(0,1)"]
        I2V_COND["encode_prompt() + image"]
        I2V_TIME["timestep[:, :1] = 0<br/>timestep[:, 1:] = t<br/>Fix first frame"]
        I2V_DIT["self.dit(..., num_cond_latents=1)"]
        
        I2V_INPUT --> I2V_DIT
        I2V_COND --> I2V_DIT
        I2V_TIME --> I2V_DIT
    end
    
    subgraph VC["Video-Continuation: generate_vc()"]
        VC_INPUT["prepare_latents(video=video)<br/>First N latents from vae.encode(video)<br/>Remaining latents ~ N(0,1)"]
        VC_COND["encode_prompt() + KV Cache"]
        VC_CACHE["_cache_clean_latents()<br/>Pre-compute KV cache from cond frames"]
        VC_TIME["timestep[:, :num_cond_latents] = 0<br/>if not use_kv_cache"]
        VC_DIT["self.dit(..., kv_cache_dict=kv_cache_dict)"]
        
        VC_INPUT --> VC_DIT
        VC_COND --> VC_DIT
        VC_CACHE --> VC_DIT
        VC_TIME --> VC_DIT
    end
    
    subgraph SR["Super-Resolution: generate_refine()"]
        SR_INPUT["Upsampled video via F.interpolate()<br/>latent_up = (1-t_thresh)*latent_up + t_thresh*noise"]
        SR_COND["encode_prompt() + optional image/video"]
        SR_TIME["Start from t_thresh=0.5<br/>Skip timesteps > t_thresh"]
        SR_DIT["self.dit(..., num_cond_latents)"]
        
        SR_INPUT --> SR_DIT
        SR_COND --> SR_DIT
        SR_TIME --> SR_DIT
    end
```

**Sources:** [longcat_video/pipeline_longcat_video.py:402-609](), [longcat_video/pipeline_longcat_video.py:613-833](), [longcat_video/pipeline_longcat_video.py:836-1094](), [longcat_video/pipeline_longcat_video.py:1097-1337]()

### Conditioning Implementation Details

*   **Text-to-Video (T2V)**: Latents are initialized as pure random noise using `torch.randn()` [longcat_video/pipeline_longcat_video.py:538-548]().
*   **Image-to-Video (I2V)**: The first frame is encoded via `vae.encode()`, while subsequent frames are random noise [longcat_video/pipeline_longcat_video.py:252-282](). `timestep[:, :1] = 0` is used to fix the conditioning frame [longcat_video/pipeline_longcat_video.py:789]().
*   **Video-Continuation (VC)**: The first $N$ frames are encoded to provide context. The model uses KV caching where conditioning frames are pre-computed via `dit(..., return_kv=True)` to prevent color drifting in long videos [longcat_video/pipeline_longcat_video.py:1022-1025](), [README.md:36]().
*   **Super-Resolution (SR)**: Operates by partially noising an upsampled low-res video: `latent_up = (1 - t_thresh) * latent_up + t_thresh * noise` [longcat_video/pipeline_longcat_video.py:1259](). The process starts from a middle timestep (e.g., `t_thresh=0.5`) [longcat_video/pipeline_longcat_video.py:1218-1222]().

---

## Multi-Stage Generation Strategy

LongCat-Video employs a coarse-to-fine generation strategy along both temporal and spatial axes to produce $720p$, $30fps$ videos [README.md:37]().

### Dimension 1: Latent Space Compression

The `AutoencoderKLWan` compresses videos into a latent representation, significantly reducing computational load:

| Dimension | Input (Pixel Space) | Latent Space | Compression Factor |
| :--- | :--- | :--- | :--- |
| **Temporal** | 93 frames | 24 latent frames | 4x (`scale_factor_temporal`) |
| **Spatial (H/W)** | 720 / 832 pixels | 90 / 104 latent units | 8x (`scale_factor_spatial`) |
| **Channels** | 3 (RGB) | 16 channels | - |

**Sources:** [longcat_video/pipeline_longcat_video.py:83-84](), [longcat_video/pipeline_longcat_video.py:236-242]()

### Dimension 2: Three-Stage Pipeline

The system uses a progressive refinement strategy supported by LoRA adapters and optimized scheduling.

| Stage | Resolution | Steps | CFG Scale | LoRA Adapter | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1: Base** | 480p @ 15fps | 50 | 4.0 | None | Initial generation |
| **Stage 2: Distill** | 480p @ 15fps | 16 | 1.0 | `cfg_step_lora` | Fast inference (distilled) |
| **Stage 3: Refine** | 720p @ 30fps | 50 | N/A | `refinement_lora` | Spatial/Temporal upscaling |

```mermaid
graph TB
    START["Input: Text Prompt or Image"]
    
    subgraph STAGE1["Stage 1: Base Generation"]
        S1_LOAD["Load base self.dit weights<br/>No LoRA adapters"]
        S1_GEN["generate_t2v() or generate_i2v()<br/>num_inference_steps=50<br/>guidance_scale=4.0"]
        S1_OUT["480p @ 15fps video<br/>93 frames"]
    end
    
    subgraph STAGE2["Stage 2: Distillation"]
        S2_LOAD["dit.load_lora_weights('cfg_step_lora')<br/>dit.enable_lora()"]
        S2_GEN["generate_t2v() or generate_i2v()<br/>num_inference_steps=16<br/>guidance_scale=1.0<br/>use_distill=True"]
        S2_DISABLE["dit.disable_lora()"]
        S2_OUT["480p @ 15fps video<br/>68% faster generation"]
    end
    
    subgraph STAGE3["Stage 3: Refinement"]
        S3_LOAD["dit.load_lora_weights('refinement_lora')<br/>dit.enable_lora()<br/>dit.enable_bsa()"]
        S3_GEN["generate_refine(stage1_video)<br/>num_inference_steps=50<br/>spatial_refine_only=False"]
        S3_DISABLE["dit.disable_lora()<br/>dit.disable_bsa()"]
        S3_OUT["720p @ 30fps video<br/>2x spatial resolution<br/>2x temporal resolution"]
    end
    
    START --> S1_LOAD
    S1_LOAD --> S1_GEN
    S1_GEN --> S1_OUT
    
    S1_OUT --> S2_LOAD
    S2_LOAD --> S2_GEN
    S2_GEN --> S2_DISABLE
    S2_DISABLE --> S2_OUT
    
    S2_OUT --> S3_LOAD
    S3_LOAD --> S3_GEN
    S3_GEN --> S3_DISABLE
    S3_DISABLE --> S3_OUT
```

**Key Features:**
*   **Block Sparse Attention (BSA)**: Automatically enabled during the refinement stage to handle high-resolution (720p) latents efficiently [README.md:37]().
*   **Distillation**: The `use_distill=True` flag utilizes a custom timestep selection logic in `get_timesteps_sigmas()` to maintain quality with fewer steps [longcat_video/pipeline_longcat_video.py:313-325]().
*   **Bucket Configuration**: Resolution and aspect ratios are managed via `get_bucket_config` to ensure compatibility with the DiT's patch size requirements [longcat_video/utils/bukcet_config.py:91-111]().

**Sources:** [longcat_video/pipeline_longcat_video.py:313-325](), [longcat_video/pipeline_longcat_video.py:1097-1337](), [longcat_video/utils/bukcet_config.py:91-111](), [README.md:37]()

---

# Page: LongCatVideoPipeline

# LongCatVideoPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_demo_interactive_video.py

</details>



## Purpose and Scope

The `LongCatVideoPipeline` class is the main orchestration layer for the LongCat-Video system, coordinating all components required for video generation across four distinct modes: Text-to-Video (T2V), Image-to-Video (I2V), Video-Continuation (VC), and Super-Resolution refinement. This document covers the pipeline's architecture, initialization, component management, and generation methods.

For detailed information about the underlying DiT transformer model, see [3.3 Model Components](). For the VAE architecture, see [3.3 Model Components](). For individual generation mode details, see [4 Generation Modes]().

**Sources:** [longcat_video/pipeline_longcat_video.py:59-86]()

---

## Architecture Overview

The pipeline follows a unified architecture where a single set of core components serves all four generation modes. Each mode uses different conditioning strategies but shares the same denoising loop, DiT model, and VAE.

### Pipeline Component Orchestration
```mermaid
graph TB
    subgraph "LongCatVideoPipeline Class [longcat_video/pipeline_longcat_video.py]"
        INIT["__init__()<br/>Component Initialization"]
        
        subgraph "Core Components"
            TOK["tokenizer<br/>AutoTokenizer"]
            TENC["text_encoder<br/>UMT5EncoderModel"]
            VAE["vae<br/>AutoencoderKLWan"]
            SCHED["scheduler<br/>FlowMatchEulerDiscreteScheduler"]
            DIT["dit<br/>LongCatVideoTransformer3DModel"]
        end
        
        subgraph "Generation Methods"
            T2V["generate_t2v()"]
            I2V["generate_i2v()"]
            VC["generate_vc()"]
            SR["generate_refine()"]
        end
        
        subgraph "Support Methods"
            ENCODE["encode_prompt()"]
            PREP_LAT["prepare_latents()"]
            NORM["normalize_latents()"]
            DENORM["denormalize_latents()"]
            TSIG["get_timesteps_sigmas()"]
        end
    end
    
    INIT --> TOK
    INIT --> TENC
    INIT --> VAE
    INIT --> SCHED
    INIT --> DIT
    
    T2V --> ENCODE
    I2V --> ENCODE
    VC --> ENCODE
    SR --> ENCODE
    
    T2V --> PREP_LAT
    I2V --> PREP_LAT
    VC --> PREP_LAT
    SR --> PREP_LAT
    
    T2V --> TSIG
    I2V --> TSIG
    VC --> TSIG
    SR --> TSIG
    
    ENCODE --> TENC
    PREP_LAT --> VAE
    PREP_LAT --> NORM
    
    T2V --> DIT
    I2V --> DIT
    VC --> DIT
    SR --> DIT
    
    T2V --> VAE
    I2V --> VAE
    VC --> VAE
    SR --> VAE
    
    T2V --> DENORM
    I2V --> DENORM
    VC --> DENORM
    SR --> DENORM
```

**Sources:** [longcat_video/pipeline_longcat_video.py:59-86](), [longcat_video/pipeline_longcat_video.py:401-609](), [longcat_video/pipeline_longcat_video.py:612-833]()

---

## Initialization and Configuration

### Constructor Parameters

The pipeline is initialized with five required components:

| Component | Type | Purpose |
|-----------|------|---------|
| `tokenizer` | `AutoTokenizer` | Tokenizes text prompts into input IDs |
| `text_encoder` | `UMT5EncoderModel` | Encodes tokenized text into embeddings |
| `vae` | `AutoencoderKLWan` | Encodes/decodes between pixel and latent space |
| `scheduler` | `FlowMatchEulerDiscreteScheduler` | Manages diffusion timestep scheduling |
| `dit` | `LongCatVideoTransformer3DModel` | Core transformer model for denoising |

### Pipeline Data Flow Setup
```mermaid
graph LR
    subgraph "Pipeline Initialization [longcat_video/pipeline_longcat_video.py]"
        CONSTRUCT["LongCatVideoPipeline.__init__()"]
        
        subgraph "Component Storage"
            STORE_TOK["self.tokenizer"]
            STORE_ENC["self.text_encoder"]
            STORE_VAE["self.vae"]
            STORE_SCHED["self.scheduler"]
            STORE_DIT["self.dit"]
        end
        
        subgraph "Derived Configuration"
            DEVICE["self.device = 'cuda'"]
            VAE_T["vae_scale_factor_temporal = 4"]
            VAE_S["vae_scale_factor_spatial = 8"]
            PROC["VideoProcessor"]
            STEPS["_num_distill_sample_steps = 50"]
            TS["_num_timesteps = 1000"]
        end
    end
    
    CONSTRUCT --> STORE_TOK
    CONSTRUCT --> STORE_ENC
    CONSTRUCT --> STORE_VAE
    CONSTRUCT --> STORE_SCHED
    CONSTRUCT --> STORE_DIT
    
    CONSTRUCT --> DEVICE
    STORE_VAE --> VAE_T
    STORE_VAE --> VAE_S
    VAE_S --> PROC
    CONSTRUCT --> STEPS
    CONSTRUCT --> TS
```

### Key Configuration Values

The pipeline extracts and stores critical configuration from the VAE:

- **`vae_scale_factor_temporal`**: Temporal compression factor (default: 4). A 93-frame video becomes 24 latent frames [longcat_video/pipeline_longcat_video.py:83]().
- **`vae_scale_factor_spatial`**: Spatial compression factor (default: 8). 720p (1280×720) becomes 160×90 in latent space [longcat_video/pipeline_longcat_video.py:84]().
- **`video_processor`**: Initialized with the spatial scale factor for preprocessing/postprocessing [longcat_video/pipeline_longcat_video.py:85]().

**Sources:** [longcat_video/pipeline_longcat_video.py:68-88]()

---

## Core Components

### Text Encoder Pipeline

The text encoding flow consists of tokenization followed by encoding through the UMT5 model:

```mermaid
graph LR
    INPUT["Text Prompt(s)"]
    CLEAN["prompt_clean()<br/>ftfy + html unescape"]
    TOK["tokenizer<br/>max_length=512"]
    ENC["text_encoder<br/>UMT5EncoderModel"]
    EMB["prompt_embeds<br/>[B, 1, 512, d_model]"]
    MASK["attention_mask<br/>[B, 512]"]
    
    INPUT --> CLEAN
    CLEAN --> TOK
    TOK --> ENC
    ENC --> EMB
    TOK --> MASK
```

The `encode_prompt()` method handles both positive and negative prompts for classifier-free guidance:

1. **Text Cleaning**: Applies `ftfy.fix_text()` and HTML unescaping via `prompt_clean()` [longcat_video/pipeline_longcat_video.py:43-57]().
2. **Tokenization**: Uses `AutoTokenizer` with max length of 512 tokens [longcat_video/pipeline_longcat_video.py:104-113]().
3. **Encoding**: Passes through `UMT5EncoderModel` to get last hidden state [longcat_video/pipeline_longcat_video.py:115-117]().
4. **Broadcasting**: Duplicates embeddings for multi-GPU context parallelism if enabled [longcat_video/pipeline_longcat_video.py:493-524]().

**Sources:** [longcat_video/pipeline_longcat_video.py:90-189](), [longcat_video/pipeline_longcat_video.py:43-57]()

### VAE Configuration

The `AutoencoderKLWan` provides 3D causal video compression:

| Property | Value | Description |
|----------|-------|-------------|
| Input Shape | `[B, 3, T, H, W]` | Batch, RGB channels, temporal, height, width |
| Latent Shape | `[B, 16, T', H', W']` | 16-channel latent representation |
| Temporal Compression | 4× | `T' = (T-1)//4 + 1` |
| Spatial Compression | 8× | `H' = H//8, W' = W//8` |
| Example | 93 frames @ 720p | → 24 latent frames @ 90×160 |

The VAE also stores normalization statistics (`latents_mean`, `latents_std`) used by `normalize_latents()` and `denormalize_latents()` [longcat_video/pipeline_longcat_video.py:379-399]().

**Sources:** [longcat_video/pipeline_longcat_video.py:83-85](), [longcat_video/pipeline_longcat_video.py:379-399]()

### Flow Match Scheduler

The `FlowMatchEulerDiscreteScheduler` manages the diffusion timestep progression:

- **Total Timesteps**: 1000 (stored in `_num_timesteps`) [longcat_video/pipeline_longcat_video.py:87]().
- **Distillation Steps**: 50 (stored in `_num_distill_sample_steps`) [longcat_video/pipeline_longcat_video.py:88]().
- **Sigma Generation**: Linear or distilled schedules via `get_timesteps_sigmas()` [longcat_video/pipeline_longcat_video.py:313-325]().
- **Scheduler Step**: Converts noise prediction to denoised latents [longcat_video/pipeline_longcat_video.py:593]().

**Sources:** [longcat_video/pipeline_longcat_video.py:73](), [longcat_video/pipeline_longcat_video.py:87-88](), [longcat_video/pipeline_longcat_video.py:313-325]()

---

## Generation Methods

### Unified Generation Logic
All four generation methods follow a common pipeline structure:

```mermaid
graph TB
    START["Generation Method Called"]
    
    subgraph "1. Input Validation"
        CHECK["check_inputs()"]
        ADJUST["Adjust num_frames to VAE alignment"]
    end
    
    subgraph "2. Prompt Processing"
        CP_CHECK{"Context Parallel<br/>Rank == 0?"}
        ENCODE_P["encode_prompt()"]
        BC_PROMPT["Broadcast to other ranks"]
        RECV_PROMPT["Receive broadcast"]
        CONCAT["Concatenate positive/negative"]
    end
    
    subgraph "3. Timestep Setup"
        SIG["get_timesteps_sigmas()"]
        SET_TS["scheduler.set_timesteps()"]
    end
    
    subgraph "4. Latent Preparation"
        PREP["prepare_latents()"]
        BC_LAT["Broadcast latents"]
    end
    
    subgraph "5. Denoising Loop"
        LOOP_START["For each timestep t"]
        INPUT_PREP["Prepare latent_model_input"]
        TS_PREP["Prepare timestep tensor"]
        DIT_CALL["dit() forward pass"]
        CFG["Apply CFG with optimized_scale()"]
        STEP["scheduler.step()"]
        LOOP_END{"Last step?"}
    end
    
    subgraph "6. Decoding"
        DENORM["denormalize_latents()"]
        VAE_DEC["vae.decode()"]
        POST["video_processor.postprocess_video()"]
    end
    
    START --> CHECK
    CHECK --> ADJUST
    ADJUST --> CP_CHECK
    CP_CHECK -->|Yes| ENCODE_P
    CP_CHECK -->|No| RECV_PROMPT
    ENCODE_P --> BC_PROMPT
    BC_PROMPT --> CONCAT
    RECV_PROMPT --> CONCAT
    CONCAT --> SIG
    SIG --> SET_TS
    SET_TS --> PREP
    PREP --> BC_LAT
    BC_LAT --> LOOP_START
    LOOP_START --> INPUT_PREP
    INPUT_PREP --> TS_PREP
    TS_PREP --> DIT_CALL
    DIT_CALL --> CFG
    CFG --> STEP
    STEP --> LOOP_END
    LOOP_END -->|No| LOOP_START
    LOOP_END -->|Yes| DENORM
    DENORM --> VAE_DEC
    VAE_DEC --> POST
```

**Sources:** [longcat_video/pipeline_longcat_video.py:401-609](), [longcat_video/pipeline_longcat_video.py:612-833](), [longcat_video/pipeline_longcat_video.py:836-1094]()

### Text-to-Video (generate_t2v)

Pure generation from text with no conditioning frames.

**Key Characteristics:**
- Initializes latents with random noise via `torch.randn()` [longcat_video/pipeline_longcat_video.py:251]().
- Standard classifier-free guidance with `guidance_scale` parameter [longcat_video/pipeline_longcat_video.py:575-587]().

**Sources:** [longcat_video/pipeline_longcat_video.py:401-609]()

### Image-to-Video (generate_i2v)

Animates a static image into video.

**Key Characteristics:**
- First frame is encoded from input image via `prepare_latents(image=...)` [longcat_video/pipeline_longcat_video.py:757-769]().
- **Critical**: Sets `timestep[:, :1] = 0` to fix first frame [longcat_video/pipeline_longcat_video.py:789]().
- Only frames 1+ are updated during denoising: `latents[:, :, 1:] = scheduler.step(...)` [longcat_video/pipeline_longcat_video.py:817]().
- Passes `num_cond_latents=1` to DiT model [longcat_video/pipeline_longcat_video.py:796]().

**Sources:** [longcat_video/pipeline_longcat_video.py:612-833]()

### Video-Continuation (generate_vc)

Extends an existing video with new frames.

**Key Characteristics:**
- Uses `num_cond_frames` (default: 13) from input video [longcat_video/pipeline_longcat_video.py:844]().
- **KV Caching**: Optionally caches conditioning frames via `_cache_clean_latents()` to avoid redundant computation [longcat_video/pipeline_longcat_video.py:1022-1025]().
- **Enhanced HF Mode**: Uses custom timestep schedule for better detail preservation when `enhance_hf=True` [longcat_video/pipeline_longcat_video.py:984-993]().

**Sources:** [longcat_video/pipeline_longcat_video.py:836-1094](), [longcat_video/pipeline_longcat_video.py:327-350]()

### Super-Resolution (generate_refine)

Upsamples low-resolution video to higher quality.

**Key Characteristics:**
- **Two modes**: `spatial_refine_only=True` (resolution only) or `False` (resolution + temporal interpolation) [longcat_video/pipeline_longcat_video.py:1230-1235]().
- **Partial Noising**: Uses `t_thresh` (default: 0.5) to start from partially noised latents [longcat_video/pipeline_longcat_video.py:1259]().
- No classifier-free guidance (`do_classifier_free_guidance=False`) [longcat_video/pipeline_longcat_video.py:1197]().

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1337]()

---

## Latent Space Management

### Latent Preparation Flow

The `prepare_latents()` method handles latent initialization for all generation modes:

```mermaid
graph TB
    START["prepare_latents()"]
    
    CHECK_INPUT{"Input type?"}
    
    subgraph "Random Noise Path"
        CALC_SHAPE["Calculate latent shape<br/>num_latent_frames = (num_frames-1)//4 + 1<br/>H_lat = H//8, W_lat = W//8"]
        RANDN["torch.randn(shape)"]
    end
    
    subgraph "Conditioning Path"
        DETERMINE{"Image or Video?"}
        IMG_PROCESS["Unsqueeze image to video<br/>[B,C,H,W] → [B,C,1,H,W]"]
        VID_SLICE["Slice last num_cond_frames<br/>video[:, -num_cond_frames:]"]
        PAD_CHECK{"Need padding?"}
        PAD_FRONT["Pad front with first frame<br/>for BSA alignment"]
        ENCODE["vae.encode()"]
        RETRIEVE["retrieve_latents()"]
        NORM["normalize_latents()"]
        ASSIGN["Assign to latents[:,:,:num_cond_latents]"]
    end
    
    START --> CHECK_INPUT
    CHECK_INPUT -->|"No input"| CALC_SHAPE
    CHECK_INPUT -->|"image or video"| DETERMINE
    
    CALC_SHAPE --> RANDN
    
    DETERMINE -->|Image| IMG_PROCESS
    DETERMINE -->|Video| VID_SLICE
    IMG_PROCESS --> PAD_CHECK
    VID_SLICE --> PAD_CHECK
    PAD_CHECK -->|Yes| PAD_FRONT
    PAD_CHECK -->|No| ENCODE
    PAD_FRONT --> ENCODE
    ENCODE --> RETRIEVE
    RETRIEVE --> NORM
    NORM --> ASSIGN
    ASSIGN --> RANDN
```

**Key Details:**
- **Shape Calculation**: Latent dimensions derived from VAE scale factors [longcat_video/pipeline_longcat_video.py:236-243]().
- **Padding**: Adds front padding for BSA granularity alignment [longcat_video/pipeline_longcat_video.py:270-272]().
- **Assignment**: Overwrites random noise in conditioning frame positions [longcat_video/pipeline_longcat_video.py:281]().

**Sources:** [longcat_video/pipeline_longcat_video.py:215-283]()

---

## Denoising Loop

### Classifier-Free Guidance with Optimized Scale

The pipeline implements an optimized CFG strategy from the CFG-Zero paper:

**Optimized CFG (used by LongCat):**
```python
# Calculate optimal scale [longcat_video/pipeline_longcat_video.py:368-377]
st_star = (positive · negative) / ||negative||²

# Apply guidance [longcat_video/pipeline_longcat_video.py:587]
noise_pred = uncond * st_star + guidance_scale * (cond - uncond * st_star)
```

The `optimized_scale()` method computes the dot product scaling factor [longcat_video/pipeline_longcat_video.py:368-377]().

**Sources:** [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

---

## Multi-GPU and Context Parallelism

### Text Encoding Distribution

Only rank 0 performs expensive text encoding, then broadcasts to other ranks using `context_parallel_util.cp_broadcast()` [longcat_video/pipeline_longcat_video.py:509-513]().

### Latent Broadcasting

After latent preparation on rank 0, latents are broadcast to all ranks to ensure identical noise initialization [longcat_video/pipeline_longcat_video.py:549-554]().

**Sources:** [longcat_video/pipeline_longcat_video.py:493-524](), [longcat_video/pipeline_longcat_video.py:709-740](), [longcat_video/pipeline_longcat_video.py:942-973]()

---

## KV Cache Management

For video continuation, the pipeline can cache key-value tensors:

- **`_cache_clean_latents()`**: Generates KV cache from conditioning frames by running DiT with `return_kv=True` [longcat_video/pipeline_longcat_video.py:330-342]().
- **`offload_kv_cache`**: Optionally moves cache to CPU to save VRAM [longcat_video/pipeline_longcat_video.py:341]().

**Sources:** [longcat_video/pipeline_longcat_video.py:327-350]()

---

## Input Validation

The `check_inputs()` method validates generation parameters:

- **Divisibility**: Height and width must be divisible by `scale_factor_spatial` (8) [longcat_video/pipeline_longcat_video.py:200-201]().
- **Frame Alignment**: `num_frames` is automatically adjusted to satisfy `(num_frames - 1) % 4 == 0` [longcat_video/pipeline_longcat_video.py:470-474]().

**Sources:** [longcat_video/pipeline_longcat_video.py:191-213](), [longcat_video/pipeline_longcat_video.py:470-475]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/autoencoder_kl_wan.py
- longcat_video/modules/blocks.py
- longcat_video/modules/longcat_video_dit.py
- longcat_video/modules/scheduling_flow_match_euler_discrete.py

</details>



## Purpose and Scope

This document describes the five core model components that constitute the LongCat-Video generation system. Each component serves a distinct role in the video generation pipeline, from text processing to latent space manipulation to final video synthesis.

The five components are:
1. **Tokenizer** - Text input tokenization.
2. **Text Encoder (UMT5)** - Text embedding generation.
3. **VAE (AutoencoderKLWan)** - Latent space encoding/decoding.
4. **Scheduler (FlowMatchEulerDiscreteScheduler)** - Timestep and noise scheduling.
5. **DiT (LongCatVideoTransformer3DModel)** - 13.6B parameter diffusion transformer.

---

## Component Architecture Overview

The model components interact within the `LongCatVideoPipeline` to transform natural language prompts and conditioning frames into video latents and finally into pixel-space video.

### System-to-Code Mapping: Model Components

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["'A cat running'"]
        CONDITION["Input Image/Video"]
    end

    subgraph "Code Entity Space"
        TOK["transformers.AutoTokenizer"]
        TE["transformers.UMT5EncoderModel"]
        VAE["longcat_video.modules.autoencoder_kl_wan.AutoencoderKLWan"]
        SCHED["longcat_video.modules.scheduling_flow_match_euler_discrete.FlowMatchEulerDiscreteScheduler"]
        DIT["longcat_video.modules.longcat_video_dit.LongCatVideoTransformer3DModel"]
    end

    PROMPT --> TOK
    TOK --> TE
    TE --> |"encoder_hidden_states"| DIT
    CONDITION --> VAE
    VAE --> |"latents"| DIT
    SCHED --> |"timesteps"| DIT
    DIT --> |"noise_pred"| SCHED
    SCHED --> |"denoised_latents"| VAE
    VAE --> RESULT["Final Video Tensor"]
```

**Sources:** [longcat_video/modules/longcat_video_dit.py:124-151](), [longcat_video/modules/autoencoder_kl_wan.py:214-230](), [longcat_video/modules/scheduling_flow_match_euler_discrete.py:47-107]()

---

## Tokenizer & Text Encoder (UMT5)

The system uses a standard `AutoTokenizer` and the `UMT5EncoderModel` to process text prompts into the dense embedding space required for cross-attention conditioning in the DiT.

### Specifications
*   **Tokenizer**: Standard HuggingFace `AutoTokenizer`.
*   **Text Encoder**: `UMT5EncoderModel` (Universal Multi-lingual T5).
*   **Embedding Dimension**: Matches the `caption_channels` parameter in the DiT config (typically 4096). [longcat_video/modules/longcat_video_dit.py:137]()

The `CaptionEmbedder` within the DiT further projects these T5 embeddings into the DiT's `hidden_size`. [longcat_video/modules/longcat_video_dit.py:161-164]()

**Sources:** [longcat_video/modules/longcat_video_dit.py:161-164](), [longcat_video/modules/longcat_video_dit.py:137]()

---

## VAE (AutoencoderKLWan)

The `AutoencoderKLWan` is a specialized 3D Variational Autoencoder designed for video. It utilizes causal 3D convolutions and a specific downsampling/upsampling architecture to compress videos into a 16-channel latent space.

### Key Classes and Functions
*   **`WanCausalConv3d`**: A custom convolution that ensures causality in the temporal dimension, supporting feature caching for inference. [longcat_video/modules/autoencoder_kl_wan.py:134-178]()
*   **`AvgDown3D` / `DupUp3D`**: Custom layers for temporal and spatial dimension reduction/expansion. [longcat_video/modules/autoencoder_kl_wan.py:37-87](), [longcat_video/modules/autoencoder_kl_wan.py:90-131]()
*   **`WanRMS_norm`**: Root Mean Square normalization used throughout the VAE architecture. [longcat_video/modules/autoencoder_kl_wan.py:179-202]()

### Compression Ratios
The VAE performs 8x spatial downsampling and ~4x temporal downsampling.
*   **Input Channels**: 3 (RGB).
*   **Latent Channels**: 16. [longcat_video/modules/longcat_video_dit.py:132]()

**Sources:** [longcat_video/modules/autoencoder_kl_wan.py:134-178](), [longcat_video/modules/autoencoder_kl_wan.py:37-131](), [longcat_video/modules/longcat_video_dit.py:132]()

---

## Scheduler (FlowMatchEulerDiscreteScheduler)

This component implements a Flow Matching formulation with an Euler discrete ODE solver. It is responsible for generating the noise schedule and performing the iterative update steps.

### Timestep Shifting
The scheduler supports dynamic resolution-dependent timestep shifting to stabilize generation across different video sizes.
*   **`use_dynamic_shifting`**: When enabled, sigmas are adjusted on-the-fly. [longcat_video/modules/scheduling_flow_match_euler_discrete.py:121-123]()
*   **`shift`**: A hyperparameter (default 1.0) that controls the density of timesteps near the noise or clean image ends. [longcat_video/modules/scheduling_flow_match_euler_discrete.py:123]()

### Update Step
The `step()` function calculates the previous sample $x_{t-1}$ using the predicted velocity (noise) from the DiT:
`prev_sample = sample + (sigma_next - sigma) * model_output` [longcat_video/modules/scheduling_flow_match_euler_discrete.py:380-400]() (approximate logic).

**Sources:** [longcat_video/modules/scheduling_flow_match_euler_discrete.py:47-135](), [longcat_video/modules/scheduling_flow_match_euler_discrete.py:343-410]()

---

## DiT (LongCatVideoTransformer3DModel)

The DiT is a 13.6B parameter transformer. It processes the video latents as a sequence of patches and applies joint spatial-temporal attention.

### Internal Components

| Component | Code Entity | Role |
|:---|:---|:---|
| **Patch Embedding** | `PatchEmbed3D` | Converts `[B, C, T, H, W]` latents into a flattened sequence of patches. [longcat_video/modules/blocks.py:72-123]() |
| **Timestep Embedding** | `TimestepEmbedder` | Embeds scalar diffusion timesteps into vectors. [longcat_video/modules/blocks.py:166-202]() |
| **Transformer Block** | `LongCatSingleStreamBlock` | Core block containing self-attention, cross-attention, and FFN. [longcat_video/modules/longcat_video_dit.py:21-121]() |
| **Final Layer** | `FinalLayer_FP32` | Projects transformer outputs back to patch dimensions for latent reconstruction. [longcat_video/modules/blocks.py:137-163]() |

### Data Flow within the DiT Block

```mermaid
graph TD
    X["Input Latent Sequence (x)"]
    Y["Text Embeddings (y)"]
    T["Timestep Embedding (t)"]

    subgraph "LongCatSingleStreamBlock"
        MOD["adaLN_modulation(t)"]
        NORM1["modulate_fp32(LayerNorm)"]
        ATTN["Self-Attention (attn)"]
        CROSS["Cross-Attention (cross_attn)"]
        NORM2["modulate_fp32(LayerNorm)"]
        FFN["FeedForwardSwiGLU (ffn)"]

        X --> NORM1
        MOD --> |"shift/scale"| NORM1
        NORM1 --> ATTN
        ATTN --> |"gate"| ADD1["Residual Add"]
        X --> ADD1
        
        ADD1 --> CROSS
        Y --> CROSS
        CROSS --> ADD2["Residual Add"]
        ADD1 --> ADD2

        ADD2 --> NORM2
        MOD --> |"shift/scale"| NORM2
        NORM2 --> FFN
        FFN --> |"gate"| ADD3["Residual Add"]
        ADD2 --> ADD3
    end

    ADD3 --> OUT["Output Sequence"]
```

### Key Features
*   **Adaptive Layer Norm (adaLN)**: Uses `adaLN_modulation` to inject timestep information into every block via scale, shift, and gate parameters. [longcat_video/modules/longcat_video_dit.py:40-43]()
*   **Causal/Non-Causal Attention**: The `Attention` module supports multiple backends (FlashAttention, BSA) and handles 3D RoPE (Rotary Positional Embeddings). [longcat_video/modules/longcat_video_dit.py:49-58]()
*   **Single-Stream Architecture**: Unlike some models that separate spatial and temporal attention, LongCat-Video uses a unified attention mechanism for joint modeling. [longcat_video/modules/longcat_video_dit.py:21]()

**Sources:** [longcat_video/modules/longcat_video_dit.py:21-121](), [longcat_video/modules/longcat_video_dit.py:159-189](), [longcat_video/modules/blocks.py:72-163]()

---

# Page: Latent Diffusion Process

# Latent Diffusion Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/scheduling_flow_match_euler_discrete.py
- longcat_video/pipeline_longcat_video.py

</details>



This document explains how LongCat-Video performs diffusion-based video generation in compressed latent space. It covers latent encoding/decoding through the VAE, the iterative denoising loop, timestep scheduling strategies, and classifier-free guidance mechanisms.

For details about the DiT model architecture that performs noise prediction, see Model Components. For information about specific generation workflows (T2V, I2V, VC), see Generation Modes.

## Overview

LongCat-Video uses **latent diffusion** rather than operating directly in pixel space. The system encodes video frames into a compressed latent representation (reducing spatial dimensions by 8× and temporal dimensions by 4×), performs diffusion operations in this compressed space, and decodes back to pixel space only at the end. This approach reduces memory consumption and computational requirements while maintaining generation quality.

The core diffusion process follows these stages:
1. **Encode** input frames to latent space via `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:76]()
2. **Add noise** according to a timestep schedule [longcat_video/pipeline_longcat_video.py:251]()
3. **Iteratively denoise** using the DiT model over multiple inference steps [longcat_video/pipeline_longcat_video.py:556-598]()
4. **Decode** final latents back to pixel space [longcat_video/pipeline_longcat_video.py:602-605]()

Sources: [longcat_video/pipeline_longcat_video.py:1-1362]()

## Latent Space Operations

### VAE Encoding and Decoding

The `AutoencoderKLWan` compresses video data into latent representations. Spatial dimensions are reduced by a factor of 8 (`vae_scale_factor_spatial = 8`), and temporal dimensions by a factor of 4 (`vae_scale_factor_temporal = 4`) [longcat_video/pipeline_longcat_video.py:83-84](). A 480×832 video with 93 frames becomes a 16×24×60×104 latent tensor (with 16 channels).

```mermaid
graph TD
    subgraph "Pixel Space"
        INPUT["Video Input<br/>B×3×93×480×832"]
    end
    
    subgraph "VAE Encoder"
        ENC["vae.encode()"]
        RETRIEVE["retrieve_latents()"]
        NORM["normalize_latents()"]
    end
    
    subgraph "Latent Space"
        LATENTS["Latent Tensor<br/>B×16×24×60×104"]
        NOISE["Add Noise<br/>Based on timestep"]
        DENOISE["Iterative Denoising<br/>DIT predictions"]
        FINAL["Final Latents<br/>After convergence"]
    end
    
    subgraph "VAE Decoder"
        DENORM["denormalize_latents()"]
        DEC["vae.decode()"]
    end
    
    subgraph "Output Space"
        OUTPUT["Video Output<br/>B×3×93×480×832"]
    end
    
    INPUT --> ENC
    ENC --> RETRIEVE
    RETRIEVE --> NORM
    NORM --> LATENTS
    LATENTS --> NOISE
    NOISE --> DENOISE
    DENOISE --> FINAL
    FINAL --> DENORM
    DENORM --> DEC
    DEC --> OUTPUT
```

**Latent Normalization**: The system normalizes latents using channel-wise means and standard deviations stored in the VAE configuration. This standardization improves training stability and inference quality.

```python
# Encoding path: [longcat_video/pipeline_longcat_video.py:274-278]
latent = retrieve_latents(self.vae.encode(encoded_input), gen)
cond_latents = self.normalize_latents(cond_latents)

# Decoding path: [longcat_video/pipeline_longcat_video.py:602-605]
latents = self.denormalize_latents(latents)
output_video = self.vae.decode(latents, return_dict=False)[0]
```

The `normalize_latents()` method [longcat_video/pipeline_longcat_video.py:379-388]() subtracts channel-wise means and divides by standard deviations. The inverse operation `denormalize_latents()` [longcat_video/pipeline_longcat_video.py:390-399]() is applied before VAE decoding.

Sources: [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:379-399](), [longcat_video/pipeline_longcat_video.py:602-605]()

### Latent Preparation

The `prepare_latents()` method [longcat_video/pipeline_longcat_video.py:215-283]() handles three scenarios:

| Scenario | Description | Implementation |
|----------|-------------|----------------|
| **Pure Generation** | Random noise initialization | `torch.randn(shape, generator, device, dtype)` at [longcat_video/pipeline_longcat_video.py:251]() |
| **Image Conditioning** | First latent frame from encoded image | Encode image, pad temporally, set `latents[:, :, :1]` at [longcat_video/pipeline_longcat_video.py:281]() |
| **Video Conditioning** | Multiple latent frames from encoded video | Encode last N frames, set `latents[:, :, :num_cond_latents]` at [longcat_video/pipeline_longcat_video.py:281]() |

For conditioning scenarios, the method encodes input frames and writes them to the beginning of the latent tensor, leaving the remaining latents as random noise to be denoised.

Sources: [longcat_video/pipeline_longcat_video.py:215-283]()

## Timestep Scheduling

### Scheduler Configuration

The diffusion process operates over a schedule of timesteps ranging from high noise (t=1000) to low noise (t≈0). The `FlowMatchEulerDiscreteScheduler` [longcat_video/modules/scheduling_flow_match_euler_discrete.py:47]() controls this progression.

```mermaid
graph LR
    subgraph "Standard Scheduling"
        STD_START["t = 1000<br/>Full noise"]
        STD_MID["t = 500<br/>Partial denoising"]
        STD_END["t = 1<br/>Clean output"]
        
        STD_START -->|"Linear spacing"| STD_MID
        STD_MID -->|"50 inference steps"| STD_END
    end
    
    subgraph "Distillation Scheduling"
        DIST_START["t = 1000<br/>Full noise"]
        DIST_END["t = 1<br/>Clean output"]
        
        DIST_START -->|"Non-uniform spacing<br/>16 inference steps"| DIST_END
    end
    
    subgraph "Enhanced HF Scheduling"
        ENH_START["t = 1000<br/>Full noise"]
        ENH_MID["t = 500<br/>Tail uniform start"]
        ENH_END["t = 0<br/>High-frequency details"]
        
        ENH_START -->|"40 steps"| ENH_MID
        ENH_MID -->|"10 uniform steps"| ENH_END
    end
```

The `get_timesteps_sigmas()` method [longcat_video/pipeline_longcat_video.py:313-325]() implements two scheduling modes:

**Standard Mode** (`use_distill=False`): Linear spacing from t=1.0 to t=0.001 over `num_inference_steps` steps [longcat_video/pipeline_longcat_video.py:323]().

**Distillation Mode** (`use_distill=True`): Non-uniform spacing that samples from a pre-distilled 50-step schedule, enabling quality generation with fewer steps (typically 16) [longcat_video/pipeline_longcat_video.py:314-321]().

```python
# Distillation scheduling logic [longcat_video/pipeline_longcat_video.py:314-321]
distill_indices = torch.arange(1, 51) * (1000 // 50)  # [20, 40, 60, ..., 1000]
inference_indices = np.linspace(0, 50, num=16, endpoint=False)  # [0, 3.125, 6.25, ...]
sigmas = torch.flip(distill_indices, [0])[inference_indices].float() / 1000
```

**Enhanced High-Frequency Mode** (`enhance_hf=True`): Used in video continuation [longcat_video/pipeline_longcat_video.py:984-993](), this mode replaces the tail of the timestep schedule with uniformly-spaced steps from t=500 to t=0, dedicating more iterations to refining high-frequency details.

Sources: [longcat_video/pipeline_longcat_video.py:313-325](), [longcat_video/pipeline_longcat_video.py:984-993](), [longcat_video/modules/scheduling_flow_match_euler_discrete.py:47-136]()

## Denoising Loop Architecture

### Core Iteration

The denoising loop is the computational heart of the generation process. Each iteration predicts and removes noise from the latent representation.

```mermaid
graph TD
    START["Noisy Latents<br/>latents at timestep t"]
    
    subgraph "Model Input Preparation"
        DUP["Duplicate for CFG<br/>torch.cat([latents] * 2)"]
        CAST["Cast to DIT dtype<br/>.to(dit_dtype)"]
        EXPAND["Expand timestep<br/>t.expand(batch_size)"]
        REPEAT["Repeat per frame<br/>.repeat(1, num_frames)"]
    end
    
    subgraph "DIT Forward Pass"
        DIT_CALL["dit(<br/>  hidden_states,<br/>  timestep,<br/>  encoder_hidden_states,<br/>  encoder_attention_mask<br/>)"]
        PRED["Predicted Noise<br/>noise_pred"]
    end
    
    subgraph "Classifier-Free Guidance"
        CHUNK["Split predictions<br/>noise_pred.chunk(2)"]
        OPTIM["optimized_scale()<br/>Compute st_star"]
        COMBINE["noise_pred_uncond * st_star +<br/>guidance_scale * (noise_pred_cond - noise_pred_uncond * st_star)"]
    end
    
    subgraph "Scheduler Step"
        NEG["Negate noise<br/>noise_pred = -noise_pred"]
        STEP["scheduler.step()<br/>Euler discrete update"]
    end
    
    NEXT["Updated Latents<br/>latents at timestep t-1"]
    
    START --> DUP
    DUP --> CAST
    CAST --> EXPAND
    EXPAND --> REPEAT
    REPEAT --> DIT_CALL
    DIT_CALL --> PRED
    PRED --> CHUNK
    CHUNK --> OPTIM
    OPTIM --> COMBINE
    COMBINE --> NEG
    NEG --> STEP
    STEP --> NEXT
```

The loop structure appears in all generation methods (T2V, I2V, VC, refinement):

```python
# From generate_t2v [longcat_video/pipeline_longcat_video.py:556-598]
with tqdm(total=len(timesteps), desc="Denoising") as progress_bar:
    for i, t in enumerate(timesteps):
        # 1. Prepare model input
        latent_model_input = torch.cat([latents] * 2) if self.do_classifier_free_guidance else latents
        latent_model_input = latent_model_input.to(dit_dtype)
        timestep = t.expand(latent_model_input.shape[0]).to(dit_dtype)
        
        # 2. DIT forward pass
        noise_pred = self.dit(
            hidden_states=latent_model_input,
            timestep=timestep,
            encoder_hidden_states=prompt_embeds,
            encoder_attention_mask=prompt_attention_mask,
        )
        
        # 3. Apply classifier-free guidance
        if self.do_classifier_free_guidance:
            noise_pred_uncond, noise_pred_cond = noise_pred.chunk(2)
            # ... CFG computation ...
        
        # 4. Update latents
        noise_pred = -noise_pred  # Negate for scheduler compatibility
        latents = self.scheduler.step(noise_pred, t, latents, return_dict=False)[0]
```

Sources: [longcat_video/pipeline_longcat_video.py:556-598](), [longcat_video/pipeline_longcat_video.py:777-821](), [longcat_video/pipeline_longcat_video.py:1030-1079]()

### Conditional Frame Handling

When generating from image or video inputs, the system preserves conditioning frames by setting their timesteps to zero and only updating non-conditioning latents.

**Image-to-Video** [longcat_video/pipeline_longcat_video.py:788-789](): First temporal frame has timestep 0
```python
timestep[:, :1] = 0  # First latent frame is condition
latents[:, :, 1:] = self.scheduler.step(...)  # Only update generated frames
```

**Video Continuation** [longcat_video/pipeline_longcat_video.py:1042-1043](): First N temporal frames have timestep 0
```python
timestep[:, :num_cond_latents] = 0  # Conditioning frames
latents[:, :, num_cond_latents:] = self.scheduler.step(...)  # Only update generated frames
```

This approach prevents the diffusion process from modifying conditioning frames while allowing them to influence generation through attention mechanisms.

Sources: [longcat_video/pipeline_longcat_video.py:788-817](), [longcat_video/pipeline_longcat_video.py:1040-1075]()

## Classifier-Free Guidance

### CFG Mechanism

Classifier-Free Guidance (CFG) strengthens adherence to text prompts by computing predictions with and without conditioning, then extrapolating in the direction of the conditioned prediction.

```mermaid
graph TB
    subgraph "Dual Forward Pass"
        LATENTS["Latent Input<br/>latents"]
        DUP["Duplicate<br/>torch.cat([latents] * 2)"]
        
        COND["Conditional Input<br/>[negative_prompt_embeds, prompt_embeds]"]
        
        DIT["DIT Forward<br/>Single batched call"]
        
        SPLIT["Split Output<br/>noise_pred.chunk(2)"]
        UNCOND["noise_pred_uncond<br/>From negative prompt"]
        COND_OUT["noise_pred_cond<br/>From positive prompt"]
    end
    
    subgraph "Optimized Scale (CFG-Zero)"
        FLAT_POS["Flatten positive<br/>positive.reshape(B, -1)"]
        FLAT_NEG["Flatten negative<br/>negative.reshape(B, -1)"]
        DOT["Dot Product<br/>sum(positive * negative)"]
        NORM["Squared Norm<br/>sum(negative ** 2)"]
        ST_STAR["st_star = dot / norm"]
    end
    
    subgraph "Guided Prediction"
        FORMULA["noise_pred_uncond * st_star +<br/>guidance_scale * (noise_pred_cond - noise_pred_uncond * st_star)"]
        FINAL["Final noise prediction"]
    end
    
    LATENTS --> DUP
    DUP --> DIT
    COND --> DIT
    DIT --> SPLIT
    SPLIT --> UNCOND
    SPLIT --> COND_OUT
    
    COND_OUT --> FLAT_POS
    UNCOND --> FLAT_NEG
    FLAT_POS --> DOT
    FLAT_NEG --> DOT
    FLAT_NEG --> NORM
    DOT --> ST_STAR
    NORM --> ST_STAR
    
    ST_STAR --> FORMULA
    UNCOND --> FORMULA
    COND_OUT --> FORMULA
    FORMULA --> FINAL
```

The system implements **CFG-Zero optimization** via `optimized_scale()` [longcat_video/pipeline_longcat_video.py:368-377](), which computes a per-sample adaptive scale factor:

```python
def optimized_scale(self, positive_flat, negative_flat):
    # Calculate dot product
    dot_product = torch.sum(positive_flat * negative_flat, dim=1, keepdim=True)
    # Squared norm of uncondition
    squared_norm = torch.sum(negative_flat ** 2, dim=1, keepdim=True) + 1e-8
    # st_star = v_cond^T * v_uncond / ||v_uncond||^2
    st_star = dot_product / squared_norm
    return st_star
```

The final prediction combines unconditioned and conditioned outputs:
```python
# [longcat_video/pipeline_longcat_video.py:587]
noise_pred = noise_pred_uncond * st_star + guidance_scale * (noise_pred_cond - noise_pred_uncond * st_star)
```

Sources: [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

### CFG Parameter Control

The guidance scale is set per-generation via the `guidance_scale` parameter:

| Generation Mode | Default `guidance_scale` | Usage |
|-----------------|-------------------------|-------|
| **T2V/I2V** (standard) | 4.0 | Full CFG with 50 steps |
| **T2V/I2V** (distilled) | 1.0 | Reduced CFG with cfg_step_lora |
| **Video Continuation** | 4.0 | Full CFG for temporal consistency |
| **Refinement** | N/A | No CFG (guidance_scale implicitly 1.0) |

The property `do_classifier_free_guidance` [longcat_video/pipeline_longcat_video.py:290-291]() returns `True` when `guidance_scale > 1.0`, enabling the dual forward pass.

Sources: [longcat_video/pipeline_longcat_video.py:286-291](), [longcat_video/pipeline_longcat_video.py:411](), [longcat_video/pipeline_longcat_video.py:622]()

## Generation-Specific Diffusion Patterns

### Text-to-Video Diffusion Flow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "LongCatVideoPipeline"
    participant Encoder as "Text Encoder"
    participant Latents as "Latent Preparation"
    participant Loop as "Denoising Loop"
    participant Scheduler as "FlowMatchEuler"
    participant DIT as "LongCatVideoTransformer3DModel"
    participant VAE as "AutoencoderKLWan"
    
    User->>Pipeline: "generate_t2v(prompt, ...)"
    Pipeline->>Encoder: "encode_prompt(prompt)"
    Encoder-->>Pipeline: "prompt_embeds, mask"
    Pipeline->>Latents: "prepare_latents(random noise)"
    Latents-->>Pipeline: "latents [B,16,24,60,104]"
    Pipeline->>Scheduler: "set_timesteps(num_inference_steps)"
    Scheduler-->>Pipeline: "timesteps [50 steps]"
    
    loop "For each timestep t"
        Pipeline->>DIT: "dit(latents, timestep=t, encoder_hidden_states)"
        DIT-->>Pipeline: "noise_pred"
        Pipeline->>Pipeline: "optimized_scale() + CFG"
        Pipeline->>Scheduler: "scheduler.step(noise_pred, t, latents)"
        Scheduler-->>Pipeline: "updated latents"
    end
    
    Pipeline->>VAE: "vae.decode(final_latents)"
    VAE-->>Pipeline: "output_video [B,3,93,480,832]"
    Pipeline-->>User: "Generated video"
```

Sources: [longcat_video/pipeline_longcat_video.py:401-609]()

### Video Continuation Diffusion Flow

Video continuation uses KV caching to avoid recomputing attention for conditioning frames:

```mermaid
graph TD
    subgraph "Initialization Phase"
        COND["Conditioning Latents<br/>latents[:, :, :num_cond_latents]"]
        CACHE["_cache_clean_latents()"]
        KV["KV Cache Dict<br/>Stored attention keys/values"]
        REMAINING["Remaining Latents<br/>latents[:, :, num_cond_latents:]"]
    end
    
    subgraph "Denoising Loop"
        ITER_START["Iteration i"]
        DIT_FORWARD["dit(<br/>  hidden_states=latents,<br/>  timestep,<br/>  kv_cache_dict=kv_cache_dict<br/>)"]
        PRED["Noise Prediction<br/>Only for non-cached frames"]
        UPDATE["scheduler.step()"]
        ITER_END["Next iteration"]
    end
    
    subgraph "Finalization"
        CONCAT["torch.cat([cond_latents, latents])"]
        DECODE["vae.decode()"]
    end
    
    COND --> CACHE
    CACHE --> KV
    KV --> DIT_FORWARD
    REMAINING --> ITER_START
    ITER_START --> DIT_FORWARD
    DIT_FORWARD --> PRED
    PRED --> UPDATE
    UPDATE --> ITER_END
    ITER_END -->|"Next timestep"| ITER_START
    ITER_END -->|"Complete"| CONCAT
    COND --> CONCAT
    CONCAT --> DECODE
```

The KV cache is populated via `_cache_clean_latents()` [longcat_video/pipeline_longcat_video.py:330-342]():
```python
def _cache_clean_latents(self, cond_latents, model_max_length, offload_kv_cache, device, dtype):
    timestep = torch.zeros(cond_latents.shape[0], cond_latents.shape[2]).to(device=device, dtype=dtype)
    # ...
    _, kv_cache_dict = self.dit(
        hidden_states=cond_latents, 
        timestep=timestep, 
        encoder_hidden_states=empty_embeds,
        return_kv=True, 
        skip_crs_attn=True,  # Skip cross-attention, cache only self-attention
        offload_kv_cache=offload_kv_cache
    )
    self._update_kv_cache_dict(kv_cache_dict)
```

Sources: [longcat_video/pipeline_longcat_video.py:330-349](), [longcat_video/pipeline_longcat_video.py:1022-1093]()

### Refinement Diffusion Flow

Super-resolution refinement operates by adding partial noise to an upscaled video latent:

```python
# Refinement initialization [longcat_video/pipeline_longcat_video.py:1257-1259]
latent_up = retrieve_latents(self.vae.encode(video_UP))
latent_up = self.normalize_latents(latent_up)
latent_up = (1 - t_thresh) * latent_up + t_thresh * torch.randn_like(latent_up).contiguous()

# Truncated timestep schedule [longcat_video/pipeline_longcat_video.py:1218-1222]
if t_thresh:
    t_thresh_tensor = torch.tensor(t_thresh * 1000, ...)
    timesteps = torch.cat([t_thresh_tensor.unsqueeze(0), timesteps[timesteps < t_thresh_tensor]])
```

Sources: [longcat_video/pipeline_longcat_video.py:1097-1337]()

## Memory Management in Diffusion

The pipeline includes explicit memory management to handle large latent tensors:

```python
# torch_gc function [longcat_video/pipeline_longcat_video.py:26-28]
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()

# Used after encoding [longcat_video/pipeline_longcat_video.py:1261]
del video_DOWN, video_UP, stage1_video
torch_gc()
```

The `_clear_cache()` method [longcat_video/pipeline_longcat_video.py:347-350]() explicitly releases KV cache memory between video continuation segments.

Sources: [longcat_video/pipeline_longcat_video.py:26-28](), [longcat_video/pipeline_longcat_video.py:347-350](), [longcat_video/pipeline_longcat_video.py:1260-1261]()

---

# Page: Generation Modes

# Generation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/pipeline_longcat_video.py

</details>



This page provides an overview of the video generation modes supported by LongCat-Video. The system supports six distinct generation capabilities:

1.  **Text-to-Video (T2V)** - Generate video from text descriptions
2.  **Image-to-Video (I2V)** - Animate static images with text guidance
3.  **Video Continuation (VC)** - Extend existing videos temporally
4.  **Long Video Generation** - Create minutes-long videos through iterative continuation
5.  **Interactive Video Generation** - Sequential generation with multiple prompts
6.  **Super-Resolution Refinement** - Upscale videos to higher resolutions

Each mode uses the same underlying `LongCatVideoTransformer3DModel` but applies different conditioning strategies, timestep manipulation, and workflow patterns. Additionally, the **LongCat-Video-Avatar** extension provides audio-driven character animation capabilities (see [LongCat-Video-Avatar](#5)).

For implementation details of the core pipeline, see [LongCatVideoPipeline](#3.2). For details on each specific generation mode, see the individual sub-pages: [Text-to-Video (T2V)](#4.1), [Image-to-Video (I2V)](#4.2), [Video Continuation (VC)](#4.3), [Long Video Generation](#4.4), [Interactive Video Generation](#4.5), and [Super-Resolution Refinement](#4.6).

## Unified Architecture

LongCat-Video uses a unified 13.6B parameter dense architecture that handles all generation modes through a single `LongCatVideoTransformer3DModel` [longcat_video/pipeline_longcat_video.py:74-80](). Rather than training separate models for each task, the system varies the conditioning approach and timestep manipulation to achieve different generation behaviors [README.md:35-36]().

All modes share the following pipeline:
1.  Text encoding via `UMT5EncoderModel` [longcat_video/pipeline_longcat_video.py:71]()
2.  Latent space preparation via `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:72]()
3.  Iterative denoising via `LongCatVideoTransformer3DModel` [longcat_video/pipeline_longcat_video.py:74]()
4.  Video decoding via `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:76]()

The key differentiators between modes are:
*   **Conditioning strategy**: What information is fixed (text, image, video frames)
*   **Timestep manipulation**: How timesteps are assigned to different frames
*   **KV caching**: Whether attention caches are used for efficiency [longcat_video/pipeline_longcat_video.py:840]()
*   **Noise initialization**: Pure random noise vs. partial noising of existing content

Sources: [longcat_video/pipeline_longcat_video.py:59-86](), [README.md:31-40]()

## Core Pipeline Methods

The `LongCatVideoPipeline` class implements four fundamental generation methods:

| Method | Purpose | Key Parameters | Typical Use | Line Reference |
| :--- | :--- | :--- | :--- | :--- |
| `generate_t2v()` | Text-to-video generation | `prompt`, `num_frames`, `guidance_scale` | Initial video creation | [longcat_video/pipeline_longcat_video.py:402]() |
| `generate_i2v()` | Image-to-video generation | `image`, `prompt`, `resolution` | Animating static images | [longcat_video/pipeline_longcat_video.py:612]() |
| `generate_vc()` | Video continuation | `video`, `prompt`, `num_cond_frames`, `use_kv_cache` | Extending existing videos | [longcat_video/pipeline_longcat_video.py:836]() |
| `generate_refine()` | Super-resolution | `stage1_video`, `t_thresh`, `spatial_refine_only` | 480p→720p upscaling | [longcat_video/pipeline_longcat_video.py:1097]() |

**Higher-Level Workflows**: Long video generation and interactive generation are implemented as workflows that call these core methods iteratively. See the technical report for implementation patterns [README.md:49-51]().

All methods return numpy arrays of shape `(batch_size, num_frames, height, width, channels)` when `output_type="np"`, or latent tensors when `output_type="latent"` [longcat_video/pipeline_longcat_video.py:601-608]().

Sources: [longcat_video/pipeline_longcat_video.py:402-1337](), [README.md:31-40]()

## Generation Mode Relationships

The six generation modes form a hierarchy where higher-level modes build upon lower-level ones:

### Generation Hierarchy
```mermaid
graph TB
    subgraph "Single-Stage Modes"
        T2V["Text-to-Video<br/>generate_t2v()"]
        I2V["Image-to-Video<br/>generate_i2v()"]
    end
    
    subgraph "Extension Modes"
        VC["Video Continuation<br/>generate_vc()"]
    end
    
    subgraph "Enhancement"
        SR["Super-Resolution<br/>generate_refine()"]
    end
    
    subgraph "Multi-Stage Workflows"
        LONG["Long Video<br/>Iterative VC calls"]
        INTER["Interactive Video<br/>T2V + Multiple VC calls"]
    end
    
    T2V --> LONG
    T2V --> INTER
    I2V --> LONG
    VC --> LONG
    VC --> INTER
    
    T2V --> SR
    I2V --> SR
    VC --> SR
```

Sources: [longcat_video/pipeline_longcat_video.py:402-1337](), [README.md:31-40]()

## Pipeline Architecture

Each core generation method follows this unified architecture:

### Code Entity Space Bridge
```mermaid
graph TB
    subgraph "Input Processing"
        TEXT["Text Prompt<br/>prompt: str"]
        IMAGE["Image Input<br/>PipelineImageInput"]
        VIDEO["Video Frames<br/>List[Image.Image]"]
        LOWRES["Low-Res Video<br/>stage1_video"]
    end
    
    subgraph "LongCatVideoPipeline"
        T2V["generate_t2v()"]
        I2V["generate_i2v()"]
        VC["generate_vc()"]
        SR["generate_refine()"]
    end
    
    subgraph "Shared Components"
        ENCODE["encode_prompt()"]
        PREP["prepare_latents()"]
        TIMESTEP["get_timesteps_sigmas()"]
    end
    
    subgraph "Denoising"
        DIT["LongCatVideoTransformer3DModel<br/>self.dit"]
        SCHED["FlowMatchEulerDiscreteScheduler<br/>self.scheduler"]
    end
    
    subgraph "Output"
        VAE_DEC["AutoencoderKLWan.decode()"]
        OUTPUT["Video Output<br/>np.ndarray or latents"]
    end
    
    TEXT --> T2V
    TEXT --> I2V
    TEXT --> VC
    TEXT --> SR
    IMAGE --> I2V
    VIDEO --> VC
    LOWRES --> SR
    
    T2V --> ENCODE
    I2V --> ENCODE
    VC --> ENCODE
    SR --> ENCODE
    
    ENCODE --> PREP
    IMAGE --> PREP
    VIDEO --> PREP
    LOWRES --> PREP
    
    PREP --> TIMESTEP
    TIMESTEP --> DIT
    DIT --> SCHED
    SCHED --> DIT
    
    SCHED --> VAE_DEC
    VAE_DEC --> OUTPUT
```

Sources: [longcat_video/pipeline_longcat_video.py:59-1362]()

## Mode Comparison

Each generation mode uses distinct conditioning and denoising strategies:

### Text-to-Video (T2V)
**Conditioning**: Text prompt only [longcat_video/pipeline_longcat_video.py:402]()
**Latent Initialization**: Pure random noise via `torch.randn()` [longcat_video/pipeline_longcat_video.py:236]()
**Timestep Strategy**: Uniform timesteps across all frames [longcat_video/pipeline_longcat_video.py:566]()
**Use Case**: Creating new video content from text descriptions. See [Text-to-Video (T2V)](#4.1) for details.

### Image-to-Video (I2V)
**Conditioning**: First frame image + text prompt [longcat_video/pipeline_longcat_video.py:612]()
**Latent Initialization**: First frame from image encoding, remaining frames random noise [longcat_video/pipeline_longcat_video.py:734-738]()
**Timestep Strategy**: `timestep[:, :1] = 0` to fix first frame [longcat_video/pipeline_longcat_video.py:787-797]()
**Use Case**: Animating static images. See [Image-to-Video (I2V)](#4.2) for details.

### Video Continuation (VC)
**Conditioning**: Leading video frames + text prompt [longcat_video/pipeline_longcat_video.py:836]()
**Latent Initialization**: Leading frames from video encoding, remaining frames random noise [longcat_video/pipeline_longcat_video.py:962-970]()
**Timestep Strategy**: `timestep[:, :num_cond_latents] = 0` for conditioning frames [longcat_video/pipeline_longcat_video.py:1040-1044]()
**Use Case**: Extending existing video sequences. See [Video Continuation (VC)](#4.3) for details.

### Long Video Generation
**Workflow**: Iterative calls to `generate_vc()` [README.md:36]()
**Segment Strategy**: Overlapping segments (e.g., 13-frame overlap)
**Use Case**: Creating minutes-long videos without color drift. See [Long Video Generation](#4.4) for details.

### Interactive Video Generation
**Workflow**: Initial `generate_t2v()` followed by multiple `generate_vc()` calls [README.md:50]()
**Use Case**: Creating videos with evolving content based on multiple prompts. See [Interactive Video Generation](#4.5) for details.

### Super-Resolution Refinement
**Conditioning**: Text prompt + low-resolution video [longcat_video/pipeline_longcat_video.py:1097]()
**Latent Initialization**: Upsampled low-resolution video with partial noising [longcat_video/pipeline_longcat_video.py:1218-1223]()
**Timestep Strategy**: Partial denoising from `t_thresh` (default 0.5) [longcat_video/pipeline_longcat_video.py:1259]()
**Use Case**: Upscaling low-resolution generated videos. See [Super-Resolution Refinement](#4.6) for details.

## Timestep Manipulation Comparison

### Timestep Logic Flow
```mermaid
graph LR
    subgraph "Text-to-Video"
        T2V_T["All frames:<br/>timestep = t"]
    end
    
    subgraph "Image-to-Video"
        I2V_T0["Frame 0:<br/>timestep = 0"]
        I2V_T["Frames 1+:<br/>timestep = t"]
        I2V_T0 -.fixed.-> I2V_T
    end
    
    subgraph "Video-Continuation (no cache)"
        VC_T0["Frames 0..N:<br/>timestep = 0"]
        VC_T["Frames N+1..end:<br/>timestep = t"]
        VC_T0 -.fixed.-> VC_T
    end
    
    subgraph "Video-Continuation (KV cache)"
        VC_KV["Frames 0..N:<br/>KV cached"]
        VC_T2["Frames N+1..end:<br/>timestep = t"]
        VC_KV -.cached.-> VC_T2
    end
    
    subgraph "Super-Resolution"
        SR_T0["Cond frames:<br/>timestep = 0"]
        SR_TPART["Remaining frames:<br/>timestep from t_thresh"]
        SR_T0 -.fixed.-> SR_TPART
    end
```

Sources: [longcat_video/pipeline_longcat_video.py:566](), [longcat_video/pipeline_longcat_video.py:787-789](), [longcat_video/pipeline_longcat_video.py:1040-1044](), [longcat_video/pipeline_longcat_video.py:1302-1304]()

## Latent Space Operations

All generation modes operate in a compressed latent space provided by `AutoencoderKLWan` [longcat_video/pipeline_longcat_video.py:72]():

*   **Compression Factors**: Temporal 4x, Spatial 8x [longcat_video/pipeline_longcat_video.py:83-84]().
*   **Normalization**: Latents are normalized using per-channel statistics from VAE config [longcat_video/pipeline_longcat_video.py:379-388]().
*   **Decoding**: Output is decoded back to pixel space via VAE decoder [longcat_video/pipeline_longcat_video.py:601-608]().

Sources: [longcat_video/pipeline_longcat_video.py:83-85](), [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Classifier-Free Guidance

All modes except Super-Resolution support classifier-free guidance (CFG) when `guidance_scale > 1.0` [longcat_video/pipeline_longcat_video.py:168]():

**Optimized CFG Formula**:
```python
st_star = optimized_scale(noise_cond, noise_uncond)
noise_pred = noise_uncond * st_star + guidance_scale * (noise_cond - noise_uncond * st_star)
```
The `optimized_scale()` method calculates an adaptive scale based on the dot product between conditional and unconditional predictions [longcat_video/pipeline_longcat_video.py:368-377]().

Sources: [longcat_video/pipeline_longcat_video.py:286-291](), [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

---

# Page: Text-to-Video (T2V)

# Text-to-Video (T2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_demo_text_to_video.py

</details>



## Purpose and Scope

Text-to-Video (T2V) generation is the core capability of LongCat-Video, converting text prompts into video sequences through a latent diffusion process. This page documents the `generate_t2v` method, its parameters, and the three-stage refinement workflow that progressively enhances video quality from base generation to high-resolution output.

For image-conditioned generation, see Image-to-Video (I2V). For extending existing videos, see Video Continuation (VC). For audio-driven character animation, see LongCat-Video-Avatar.

---

## T2V Generation Overview

The T2V pipeline transforms a text prompt into a video through three distinct stages, each optimized for different aspects of quality and efficiency. The system utilizes a 13.6B parameter Diffusion Transformer (DiT) as the backbone.

### System Architecture to Code Mapping

The following diagram maps high-level T2V concepts to specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PROMPT["'A cat running...'"]
        NEG_PROMPT["'blurry, static'"]
    end

    subgraph "Code Entity Space"
        PIPELINE["LongCatVideoPipeline<br/>longcat_video/pipeline_longcat_video.py"]
        DIT["LongCatVideoTransformer3DModel<br/>longcat_video/modules/longcat_video_dit.py"]
        VAE["AutoencoderKLWan<br/>longcat_video/modules/autoencoder_kl_wan.py"]
        SCHEDULER["FlowMatchEulerDiscreteScheduler<br/>longcat_video/modules/scheduling_flow_match_euler_discrete.py"]
        
        PIPELINE -->|calls| ENCODE["encode_prompt()"]
        PIPELINE -->|orchestrates| DENOISE["generate_t2v() loop"]
        DENOISE -->|invokes| DIT_FWD["LongCatVideoTransformer3DModel.forward()"]
        DENOISE -->|steps| SCHED_STEP["FlowMatchEulerDiscreteScheduler.step()"]
        DENOISE -->|decodes| VAE_DEC["AutoencoderKLWan.decode()"]
    end

    PROMPT --> ENCODE
    NEG_PROMPT --> ENCODE
```

**Sources:** [longcat_video/pipeline_longcat_video.py:59-80](), [longcat_video/pipeline_longcat_video.py:402-609]()

---

## The generate_t2v Method

The `generate_t2v` method is the primary interface for text-to-video generation, implemented in the `LongCatVideoPipeline` class. It performs the base generation stage, which subsequent stages build upon.

### Method Signature

```python
def generate_t2v(
    self,
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    height: int = 480,
    width: int = 832,
    num_frames: int = 93,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
)
```

**Sources:** [longcat_video/pipeline_longcat_video.py:402-418]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str` or `List[str]` | Required | Text description of desired video content. |
| `negative_prompt` | `str` or `List[str]` | `None` | Text describing undesired content (used for CFG). |
| `height` | `int` | `480` | Video frame height (must be divisible by `vae_scale_factor_spatial`). |
| `width` | `int` | `832` | Video frame width (must be divisible by `vae_scale_factor_spatial`). |
| `num_frames` | `int` | `93` | Total frames (must satisfy `(num_frames - 1) % 4 == 0`). |
| `num_inference_steps` | `int` | `50` | Number of denoising steps. |
| `use_distill` | `bool` | `False` | Whether to use distillation timestep schedule. |
| `guidance_scale` | `float` | `4.0` | Classifier-free guidance strength. |
| `output_type` | `str` | `"np"` | Output format: `"np"` (numpy) or `"latent"`. |

**Sources:** [longcat_video/pipeline_longcat_video.py:423-450](), [longcat_video/pipeline_longcat_video.py:459-468]()

---

## Three-Stage Refinement Pipeline

The complete T2V workflow consists of three progressive stages, typically executed in sequence to achieve 720p 30fps output.

### Stage 1: Base Generation

The base generation stage uses the full DiT model to produce initial 480p video at 15 fps.

```mermaid
graph TB
    INPUT["prompt<br/>negative_prompt"] --> CHECK["check_inputs()"]
    CHECK --> ENCODE["encode_prompt()"]
    ENCODE --> TEXT_EMB["prompt_embeds<br/>negative_prompt_embeds"]
    
    TEXT_EMB --> TIMESTEPS["get_timesteps_sigmas()<br/>50 steps, linear schedule"]
    TIMESTEPS --> PREPARE["prepare_latents()<br/>Random noise initialization"]
    
    PREPARE --> LOOP_START["Denoising Loop Start"]
    
    LOOP_START --> CONCAT["Concatenate latents<br/>for CFG"]
    CONCAT --> DIT["dit.forward()"]
    DIT --> SPLIT["Split uncond/cond predictions"]
    SPLIT --> OPTIMIZED["optimized_scale()<br/>CFG-zero optimization"]
    OPTIMIZED --> CFG_APPLY["Apply CFG scaling"]
    CFG_APPLY --> SCHEDULER["scheduler.step()<br/>Euler discrete"]
    SCHEDULER --> CHECK_DONE{"More steps?"}
    CHECK_DONE -->|Yes| CONCAT
    CHECK_DONE -->|No| DECODE["vae.decode()"]
    
    DECODE --> OUTPUT["480p @ 15fps<br/>93 frames"]
```

**Implementation Details:**
- **Prompt Encoding:** Text prompts are cleaned and encoded using `UMT5EncoderModel` [longcat_video/pipeline_longcat_video.py:90-124]().
- **Latent Initialization:** Random noise is generated with shape corresponding to spatial and temporal scale factors [longcat_video/pipeline_longcat_video.py:536-548]().
- **Denoising:** The loop uses `FlowMatchEulerDiscreteScheduler` to iteratively solve the ODE [longcat_video/pipeline_longcat_video.py:556-598]().

**Sources:** [longcat_video/pipeline_longcat_video.py:402-609](), [run_demo_text_to_video.py:75-92]()

### Stage 2: Distillation

The distillation stage reduces inference steps from 50 to 16 by loading the `cfg_step_lora` adapter.

```mermaid
graph LR
    BASE_VIDEO["Stage 1 Output"] --> LOAD_LORA["LongCatVideoTransformer3DModel.load_lora()<br/>cfg_step_lora.safetensors"]
    LOAD_LORA --> ENABLE["LongCatVideoTransformer3DModel.enable_loras()"]
    ENABLE --> GENERATE["generate_t2v()<br/>16 steps<br/>use_distill=True<br/>guidance_scale=1.0"]
    GENERATE --> OUTPUT["480p @ 15fps<br/>Fast Generation"]
```

**Key Changes:**
- `num_inference_steps`: 16 [run_demo_text_to_video.py:107]().
- `guidance_scale`: 1.0 [run_demo_text_to_video.py:109]().
- `use_distill`: `True` [run_demo_text_to_video.py:108]().

**Sources:** [run_demo_text_to_video.py:94-117](), [longcat_video/pipeline_longcat_video.py:313-325]()

### Stage 3: Refinement

The refinement stage upscales video to 720p resolution and optionally doubles the frame rate to 30 fps using `refinement_lora` and Block Sparse Attention (BSA).

```mermaid
graph TB
    DISTILL_VIDEO["Stage 2 Output"] --> PREP_REFINE["Convert to PIL Images"]
    PREP_REFINE --> LOAD_REFINE["load_lora('refinement_lora')"]
    LOAD_REFINE --> ENABLE_BSA["enable_bsa()"]
    ENABLE_BSA --> REFINE_METHOD["generate_refine()"]
    
    REFINE_METHOD --> INTERP["Trilinear Interpolation<br/>(Temporal/Spatial Upscale)"]
    INTERP --> NOISE["Add Noise (t_thresh=0.5)"]
    NOISE --> DENOISE_R["Denoising Loop (50 steps)"]
    DENOISE_R --> FINAL_OUT["720p @ 30fps"]
```

**Refinement Capabilities:**
- **Spatial:** 480p → 720p (1.5× resolution).
- **Temporal:** 93 frames → 186 frames (2× frame rate).
- **BSA:** `enable_bsa()` is used to handle the increased memory requirements of 720p [run_demo_text_to_video.py:123]().

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1337](), [run_demo_text_to_video.py:119-148]()

---

## Diffusion Process Details

### Classifier-Free Guidance (CFG)

The implementation employs an optimized scaling strategy (`optimized_scale`) to improve adherence to the prompt while minimizing artifacts [longcat_video/pipeline_longcat_video.py:368-377]().

```python
def optimized_scale(self, positive_flat, negative_flat):
    dot_product = torch.sum(positive_flat * negative_flat, dim=1, keepdim=True)
    squared_norm = torch.sum(negative_flat ** 2, dim=1, keepdim=True) + 1e-8
    st_star = dot_product / squared_norm
    return st_star
```

**Sources:** [longcat_video/pipeline_longcat_video.py:368-377](), [longcat_video/pipeline_longcat_video.py:575-587]()

### Latent Space Operations

The VAE operates at 8× spatial compression and 4× temporal compression. Latents are normalized before the diffusion process using pre-defined dataset statistics [longcat_video/pipeline_longcat_video.py:379-388]().

```python
latents = (latents - latents_mean) * latents_std
```

**Sources:** [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:379-399]()

---

## Context Parallelism in T2V

For multi-GPU inference, `LongCatVideoPipeline` supports context parallelism by splitting the spatial dimensions of the latents across ranks.

```mermaid
graph LR
    subgraph "Distributed Setup"
        INIT["init_context_parallel()"]
        SPLIT_HW["get_optimal_split()"]
    end

    subgraph "Execution Flow"
        RANK0["Rank 0: encode_prompt()"]
        RANK0 -->|cp_broadcast| OTHER_RANKS["All Ranks: receive embeddings"]
        OTHER_RANKS -->|distribute| DIT_PROC["DIT Process spatial chunks"]
        DIT_PROC -->|gather_cp_2d| FINAL_LATENTS["Reconstructed Latents"]
    end
```

**Key Code Entities:**
- `init_context_parallel`: Initializes the process group [run_demo_text_to_video.py:47]().
- `cp_split_hw`: Determines how to split height/width across GPUs [run_demo_text_to_video.py:49]().
- `cp_broadcast`: Synchronizes text embeddings across devices [longcat_video/pipeline_longcat_video.py:508-524]().

**Sources:** [run_demo_text_to_video.py:37-55](), [longcat_video/pipeline_longcat_video.py:493-550]()

---

## Practical Usage Example

The following code demonstrates the standard three-stage generation workflow:

```python
# 1. Base Generation (480p)
output = pipe.generate_t2v(prompt=prompt, height=480, width=832, num_frames=93)[0]

# 2. Distillation (16 steps)
pipe.dit.load_lora(cfg_lora_path, 'cfg_step_lora')
pipe.dit.enable_loras(['cfg_step_lora'])
output_distill = pipe.generate_t2v(prompt=prompt, num_inference_steps=16, use_distill=True, guidance_scale=1.0)[0]

# 3. Refinement (720p)
pipe.dit.load_lora(refine_lora_path, 'refinement_lora')
pipe.dit.enable_bsa()
output_refine = pipe.generate_refine(prompt=prompt, stage1_video=stage1_video)[0]
```

**Sources:** [run_demo_text_to_video.py:75-148]()

---

# Page: Image-to-Video (I2V)

# Image-to-Video (I2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_demo_image_to_video.py

</details>



Image-to-Video (I2V) generation transforms a single input image into a coherent video sequence by conditioning the diffusion process on the first frame. This page documents the I2V conditioning strategy, timestep manipulation technique, and the implementation within the `LongCatVideoPipeline`.

## Overview

The I2V generation mode accepts a static image and optional text prompt as input and generates a video where the first frame exactly matches the input image. Unlike T2V which starts from pure random noise, I2V fixes the first frame by encoding the input image into the latent space and setting its denoising timestep to zero (`timestep[0]=0`). This ensures perfect preservation of the input image while allowing temporal dynamics to unfold in subsequent frames.

**Key characteristics:**
- **Input**: Single image + text prompt (optional).
- **First frame preservation**: Input image encoded to latent space and kept fixed.
- **Timestep manipulation**: `timestep[:, :1] = 0` ensures the first frame is treated as a clean sample. [longcat_video/pipeline_longcat_video.py:789-789]()
- **Temporal consistency**: Natural motion extends from the static first frame.
- **Resolution matching**: Automatically adjusts video resolution to input image aspect ratio. [longcat_video/pipeline_longcat_video.py:669-680]()

Sources: [longcat_video/pipeline_longcat_video.py:612-833]()

## Pipeline Architecture

The following diagram illustrates the flow from input image to final video, highlighting the code entities involved in the I2V process.

**I2V Data Flow and Code Entities**
```mermaid
graph TB
    Input["Input Image + Text Prompt"]
    
    subgraph "1. Input Processing"
        ImgPrep["VideoProcessor.preprocess()<br/>Resize & Normalize"]
        AspectRatio["get_condition_shape()<br/>Determine H×W from aspect ratio"]
        TextEnc["UMT5EncoderModel<br/>Encode text prompt"]
    end
    
    subgraph "2. Latent Preparation"
        VAEEnc["AutoencoderKLWan.encode()<br/>Image → Latent (1×16×1×H'×W')"]
        RandomNoise["torch.randn()<br/>Generate noise for remaining frames"]
        Concatenate["prepare_latents()<br/>latents[:,:,:1] = encoded_image"]
    end
    
    subgraph "3. Denoising Loop"
        TimestepManip["timestep[:, :1] = 0<br/><b>Key: First frame timestep=0</b>"]
        DiTForward["LongCatVideoTransformer3DModel<br/>num_cond_latents=1"]
        CFG["optimized_scale()<br/>Classifier-Free Guidance"]
        SchedulerStep["FlowMatchEulerDiscreteScheduler.step()<br/>Denoise frames [:,:,1:]"]
    end
    
    subgraph "4. Video Decoding"
        VAEDec["AutoencoderKLWan.decode()<br/>Latent → Video frames"]
        PostProc["VideoProcessor.postprocess_video()"]
    end
    
    Output["Output Video<br/>First frame = Input image"]
    
    Input --> ImgPrep
    Input --> AspectRatio
    Input --> TextEnc
    
    ImgPrep --> VAEEnc
    AspectRatio --> VAEEnc
    VAEEnc --> Concatenate
    RandomNoise --> Concatenate
    
    Concatenate --> TimestepManip
    TextEnc --> TimestepManip
    TimestepManip --> DiTForward
    DiTForward --> CFG
    CFG --> SchedulerStep
    SchedulerStep --> TimestepManip
    
    SchedulerStep --> VAEDec
    VAEDec --> PostProc
    PostProc --> Output
```

Sources: [longcat_video/pipeline_longcat_video.py:612-833](), [longcat_video/pipeline_longcat_video.py:215-283](), [longcat_video/pipeline_longcat_video.py:352-366]()

## Timestep Manipulation Strategy

The core of I2V is the timestep manipulation technique that preserves the first frame while allowing the model to generate subsequent frames.

### How It Works

In standard T2V, all frames at a specific denoising step share the same timestep `t`. In I2V, the pipeline modifies the timestep tensor so that the first frame is always at `t=0` (the "clean" or "target" state), while other frames follow the diffusion schedule.

**Timestep assignment code** ([longcat_video/pipeline_longcat_video.py:787-789]()):
```python
timestep = t.expand(latent_model_input.shape[0]).to(dit_dtype)
timestep = timestep.unsqueeze(-1).repeat(1, latent_model_input.shape[2])
timestep[:, :1] = 0  # Set first frame timestep to 0
```

**Frame-specific denoising** ([longcat_video/pipeline_longcat_video.py:817-819]()):
```python
latents[:, :, 1:] = self.scheduler.step(
    noise_pred[:, :, 1:], t, latents[:, :, 1:], return_dict=False
)[0]
```
By excluding `latents[:, :, :1]` from the `scheduler.step`, the input image remains unchanged throughout the loop.

Sources: [longcat_video/pipeline_longcat_video.py:787-819]()

## Implementation Walkthrough

### 1. Resolution Determination
The pipeline determines the target video resolution based on the input image's aspect ratio and the specified resolution preset ("480p" or "720p"). The `get_condition_shape()` method maps the image aspect ratio to the nearest bucket from the bucket configuration. [longcat_video/pipeline_longcat_video.py:352-366]()

### 2. Text Encoding
The text prompt is encoded using the `UMT5EncoderModel`. If `do_classifier_free_guidance` is enabled, both positive and negative prompts are encoded to create `prompt_embeds`. [longcat_video/pipeline_longcat_video.py:126-189]()

### 3. Image Encoding and Latent Preparation
The input image is preprocessed and encoded into the VAE latent space. The `prepare_latents()` method handles the concatenation of the encoded image (as the first frame) and random noise (for the subsequent frames). [longcat_video/pipeline_longcat_video.py:215-283]()

### 4. Denoising with Conditioning
The denoising loop iteratively refines the noisy latent frames. The `LongCatVideoTransformer3DModel` (DiT) receives `num_cond_latents=1`, signaling that the first frame is a condition. [longcat_video/pipeline_longcat_video.py:791-797]()

**I2V Pipeline Internal Logic**
```mermaid
sequenceDiagram
    participant P as LongCatVideoPipeline
    participant V as AutoencoderKLWan
    participant D as LongCatVideoTransformer3DModel
    participant S as FlowMatchEulerDiscreteScheduler

    P->>V: encode(input_image)
    V-->>P: image_latents
    P->>P: prepare_latents (concat image_latents + noise)
    loop Denoising Steps
        P->>P: Set timestep[:, :1] = 0
        P->>D: forward(latents, timestep, prompt_embeds, num_cond_latents=1)
        D-->>P: noise_pred
        P->>S: step(noise_pred[:, :, 1:], t, latents[:, :, 1:])
        S-->>P: updated_latents_frames_1_to_N
    end
    P->>V: decode(latents)
    V-->>P: video_pixels
```

Sources: [longcat_video/pipeline_longcat_video.py:751-831](), [longcat_video/pipeline_longcat_video.py:215-283]()

## Method Signature: `generate_i2v`

The `generate_i2v()` method is the main entry point for Image-to-Video generation. [longcat_video/pipeline_longcat_video.py:612-833]()

```python
@torch.no_grad()
def generate_i2v(
    self,
    image: PipelineImageInput,
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    resolution: Literal["480p", "720p"] = "480p",
    num_frames: int = 93,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
)
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `PipelineImageInput` | Input image(s) for first frame conditioning. |
| `resolution` | `"480p"` or `"720p"` | Target output resolution preset. [longcat_video/pipeline_longcat_video.py:617]() |
| `num_frames` | `int` | Total frames. Must satisfy `(num_frames-1) % 4 == 0`. [longcat_video/pipeline_longcat_video.py:618]() |
| `use_distill` | `bool` | If True, uses the distilled sampling steps (e.g., 16 steps). [longcat_video/pipeline_longcat_video.py:620]() |

Sources: [longcat_video/pipeline_longcat_video.py:612-630]()

## Multi-Stage I2V Workflow

In practice, I2V can be performed in multiple stages as demonstrated in `run_demo_image_to_video.py`:

1.  **Base I2V (480p)**: Standard generation using `generate_i2v` with 50 steps. [run_demo_image_to_video.py:81-90]()
2.  **Distilled I2V**: Using `cfg_step_lora` to generate in fewer steps (e.g., 16 steps). [run_demo_image_to_video.py:102-119]()
3.  **Refinement (720p)**: Using `generate_refine` with `refinement_lora` and `BSA` (Block Sparse Attention) to upscale the 480p output to 720p. [run_demo_image_to_video.py:130-152]()

Sources: [run_demo_image_to_video.py:81-152]()

---

# Page: Video Continuation (VC)

# Video Continuation (VC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_demo_video_continuation.py

</details>



Video Continuation (VC) is a generation mode that extends existing videos by conditioning on a specified number of frames from the input video. This mode enables temporal coherence by using the final frames of an input video as conditioning information to generate new subsequent frames. VC is the foundation for long video generation and is optimized with KV caching for efficient iterative extension.

For generating videos from text prompts only, see [Text-to-Video (T2V)](#4.1). For generating videos from a single image, see [Image-to-Video (I2V)](#4.2). For generating extended videos with multiple segments, see [Long Video Generation](#4.4).

---

## Overview

Video Continuation generates new video frames by conditioning the diffusion process on the last `num_cond_frames` frames from an input video. Unlike I2V which conditions on a single image, VC uses multiple frames to capture motion dynamics and temporal context, producing smooth transitions between the conditioning segment and newly generated content.

```mermaid
graph LR
    INPUT["Input Video<br/>(e.g., 13 frames)"]
    ENCODE["VAE Encode"]
    LATENTS["Condition Latents<br/>(frozen during denoising)"]
    NOISE["Random Noise<br/>(for new frames)"]
    CONCAT["Concatenate<br/>along time axis"]
    DENOISE["Diffusion Denoising<br/>(only new frames)"]
    DECODE["VAE Decode"]
    OUTPUT["Extended Video<br/>(conditioned + new)"]
    
    INPUT --> ENCODE
    ENCODE --> LATENTS
    NOISE --> CONCAT
    LATENTS --> CONCAT
    CONCAT --> DENOISE
    DENOISE --> DECODE
    DECODE --> OUTPUT
```

**Diagram: Video Continuation Flow**

The key difference from I2V is that VC processes a temporal window of conditioning frames, enabling the model to understand motion patterns and dynamics rather than just a static appearance.

Sources: [longcat_video/pipeline_longcat_video.py:836-1094]()

---

## Core Method: generate_vc

The `generate_vc` method in `LongCatVideoPipeline` orchestrates the video continuation process.

### Method Signature

```python
def generate_vc(
    self,
    video: List[Image.Image],           # Input video frames
    prompt: Union[str, List[str]],      # Text prompt
    negative_prompt: Optional[Union[str, List[str]]] = None,
    resolution: Literal["480p", "720p"] = "480p",
    num_frames: int = 93,               # Total frames to generate
    num_cond_frames: int = 13,          # Number of conditioning frames
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    use_kv_cache: bool = True,          # Enable KV caching optimization
    offload_kv_cache: bool = False,     # Offload cache to CPU
    enhance_hf: bool = True,            # Enhanced high-frequency schedule
    ...
)
```

Sources: [longcat_video/pipeline_longcat_video.py:836-903]()

### Processing Flow

```mermaid
graph TB
    START["generate_vc invoked"]
    VALIDATE["Check inputs<br/>validate resolution"]
    SHAPE["Get condition shape<br/>from video bucket config"]
    ENCODE_PROMPT["Encode text prompt<br/>using UMT5"]
    PREPARE_TIMESTEPS["Prepare timesteps<br/>apply enhance_hf if enabled"]
    PREPROCESS["Preprocess video<br/>resize to target resolution"]
    ENCODE_VIDEO["VAE encode<br/>conditioning frames"]
    PREPARE_LATENTS["Prepare latents<br/>concat cond + noise"]
    
    CACHE_DECISION{"use_kv_cache?"}
    CACHE_CLEAN["Cache clean latents<br/>_cache_clean_latents()"]
    EXTRACT_LATENTS["Extract non-cond latents<br/>for denoising"]
    SKIP_CACHE["Use full latents<br/>set timestep=0 for cond"]
    
    DENOISE_LOOP["Denoising loop<br/>with KV cache"]
    DENOISE_LOOP_FULL["Denoising loop<br/>without KV cache"]
    
    CONCAT_BACK["Concatenate cond<br/>latents back"]
    DECODE["VAE decode"]
    RETURN["Return video frames"]
    
    START --> VALIDATE
    VALIDATE --> SHAPE
    SHAPE --> ENCODE_PROMPT
    ENCODE_PROMPT --> PREPARE_TIMESTEPS
    PREPARE_TIMESTEPS --> PREPROCESS
    PREPROCESS --> ENCODE_VIDEO
    ENCODE_VIDEO --> PREPARE_LATENTS
    PREPARE_LATENTS --> CACHE_DECISION
    
    CACHE_DECISION -->|Yes| CACHE_CLEAN
    CACHE_CLEAN --> EXTRACT_LATENTS
    EXTRACT_LATENTS --> DENOISE_LOOP
    DENOISE_LOOP --> CONCAT_BACK
    
    CACHE_DECISION -->|No| SKIP_CACHE
    SKIP_CACHE --> DENOISE_LOOP_FULL
    DENOISE_LOOP_FULL --> DECODE
    
    CONCAT_BACK --> DECODE
    DECODE --> RETURN
```

**Diagram: generate_vc Execution Flow**

Sources: [longcat_video/pipeline_longcat_video.py:836-1094]()

---

## Conditioning Strategy

### Frame Selection and Encoding

Video continuation uses the **last `num_cond_frames`** frames from the input video as conditioning information. The default is 13 frames, which provides sufficient temporal context while maintaining computational efficiency.

```mermaid
graph LR
    subgraph "Input Video"
        F1["Frame 1"]
        F2["Frame 2"]
        DOTS1["..."]
        F11["Frame 11"]
        F12["Frame 12"]
        F13["Frame 13"]
    end
    
    subgraph "Latent Space"
        L1["Latent 1"]
        L2["Latent 2"]
        L3["Latent 3"]
        L4["Latent 4"]
    end
    
    subgraph "Generated (93 total frames)"
        L1_OUT["Latent 1-4<br/>(from cond)"]
        L5["Latent 5"]
        DOTS2["..."]
        L24["Latent 24"]
    end
    
    F1 --> L1
    F2 --> L1
    F11 --> L3
    F12 --> L4
    F13 --> L4
    
    L1 --> L1_OUT
    L2 --> L1_OUT
    L3 --> L1_OUT
    L4 --> L1_OUT
```

**Diagram: Frame to Latent Mapping (VAE temporal compression factor = 4)**

The conditioning frames are:
1. **Preprocessed** to target resolution using `video_processor.preprocess_video` [longcat_video/pipeline_longcat_video.py:996-1002]()
2. **Encoded** to latent space via VAE (with temporal compression factor of 4) [longcat_video/pipeline_longcat_video.py:1004-1009]()
3. **Normalized** using VAE latent statistics [longcat_video/pipeline_longcat_video.py:1010-1011]()
4. **Frozen** during the denoising process (timestep set to 0) [longcat_video/pipeline_longcat_video.py:1043]()

Sources: [longcat_video/pipeline_longcat_video.py:996-1012]()

### Temporal Overlap

When extending videos iteratively (as in long video generation), the system uses overlapping frames between segments:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_cond_frames` | 13 | Frames from previous segment used as conditioning |
| Overlap frames | 13 | Number of frames shared between consecutive segments |
| New frames per iteration | 80 | `num_frames - num_cond_frames = 93 - 13` |

Sources: [run_demo_video_continuation.py:43](), [longcat_video/pipeline_longcat_video.py:1016]()

### Timestep Masking

During denoising, conditioning latents are treated specially:

```python
# Without KV cache
timestep[:, :num_cond_latents] = 0  # Zero out conditioning timesteps
```

This ensures that conditioning latents are not denoised, preserving the input video's appearance and motion exactly.

Sources: [longcat_video/pipeline_longcat_video.py:1042-1043](), [longcat_video/pipeline_longcat_video.py:1074-1075]()

---

## KV Cache Optimization

KV caching is a critical optimization that significantly speeds up video continuation by reusing attention key-value computations for conditioning frames.

### Mechanism

```mermaid
graph TB
    subgraph "Initial Pass"
        COND_LATENTS["Conditioning Latents<br/>(num_cond_latents)"]
        DIT_FORWARD["DIT Forward Pass<br/>timestep=0, skip_crs_attn=True"]
        KV_CACHE["KV Cache Dictionary<br/>(stored for reuse)"]
        
        COND_LATENTS --> DIT_FORWARD
        DIT_FORWARD --> KV_CACHE
    end
    
    subgraph "Denoising Loop"
        NEW_LATENTS["New Latents Only<br/>(num_frames - num_cond_frames)"]
        DIT_CACHED["DIT Forward<br/>with kv_cache_dict"]
        NOISE_PRED["Noise Prediction<br/>(for new latents)"]
        
        NEW_LATENTS --> DIT_CACHED
        KV_CACHE -.reused.-> DIT_CACHED
        DIT_CACHED --> NOISE_PRED
    end
```

**Diagram: KV Cache Workflow**

### Implementation Details

The KV cache mechanism involves three key methods:

1. **`_cache_clean_latents`**: Performs initial forward pass on conditioning latents to populate KV cache [longcat_video/pipeline_longcat_video.py:330-342]()
2. **`_update_kv_cache_dict`**: Stores the KV cache dictionary for later use [longcat_video/pipeline_longcat_video.py:327-328]()
3. **`_get_kv_cache_dict`**: Retrieves stored cache during denoising [longcat_video/pipeline_longcat_video.py:344-345]()

### Usage in Denoising Loop

When KV cache is enabled:

```python
if use_kv_cache:
    # Initial cache population
    cond_latents = latents[:, :, :num_cond_latents]
    self._cache_clean_latents(cond_latents, ...)
    kv_cache_dict = self._get_kv_cache_dict()
    
    # Process only new latents
    latents = latents[:, :, num_cond_latents:]
    
    # During denoising
    noise_pred = self.dit(
        hidden_states=latent_model_input,
        timestep=timestep,
        encoder_hidden_states=prompt_embeds,
        encoder_attention_mask=prompt_attention_mask,
        num_cond_latents=num_cond_latents,
        kv_cache_dict=kv_cache_dict  # Pass cached KV
    )
    
    # After denoising, concatenate back
    latents = torch.cat([cond_latents, latents], dim=2)
```

Sources: [longcat_video/pipeline_longcat_video.py:1022-1082]()

---

## Enhanced High-Frequency Denoising

The `enhance_hf` parameter enables a specialized timestep schedule that improves high-frequency detail preservation in video continuation.

### Modified Timestep Schedule

When `enhance_hf=True`, the pipeline creates a uniform tail schedule for the final denoising steps:

```python
tail_uniform_start = 500
tail_uniform_end = 0
num_tail_uniform_steps = 10

# Create uniform tail schedule
timesteps_uniform_tail = list(np.linspace(
    tail_uniform_start, tail_uniform_end, 
    num_tail_uniform_steps, dtype=np.float32, 
    endpoint=(tail_uniform_end != 0)
))

# Filter original timesteps and append uniform tail
filtered_timesteps = [t for t in timesteps if t > tail_uniform_start]
timesteps = torch.cat(filtered_timesteps + timesteps_uniform_tail)
```

Sources: [longcat_video/pipeline_longcat_video.py:984-993]()

The enhanced schedule dedicates the final denoising steps to uniform intervals in the low-noise regime (timesteps 0-500), which improves detail fidelity in the generated frames. This feature is incompatible with distillation mode [longcat_video/pipeline_longcat_video.py:906]().

---

## Three-Stage Refinement Pipeline

Video continuation typically follows a three-stage coarse-to-fine pipeline:

```mermaid
graph LR
    subgraph "Stage 1: Base Generation"
        S1_INPUT["Input Video"]
        S1_GEN["generate_vc<br/>480p, 50 steps<br/>CFG=4.0"]
        S1_OUT["480p @ 15fps"]
    end
    
    subgraph "Stage 2: Distillation"
        S2_LORA["Load cfg_step_lora"]
        S2_GEN["generate_vc<br/>480p, 16 steps<br/>CFG=1.0, use_distill=True"]
        S2_OUT["480p @ 15fps<br/>(faster)"]
    end
    
    subgraph "Stage 3: Refinement"
        S3_LORA["Load refinement_lora<br/>Enable BSA"]
        S3_GEN["generate_refine<br/>720p, 50 steps"]
        S3_OUT["720p @ 30fps"]
    end
    
    S1_INPUT --> S1_GEN
    S1_GEN --> S1_OUT
    S1_OUT --> S2_LORA
    S2_LORA --> S2_GEN
    S2_GEN --> S2_OUT
    S2_OUT --> S3_LORA
    S3_LORA --> S3_GEN
    S3_GEN --> S3_OUT
```

**Diagram: Three-Stage VC Pipeline**

### Implementation Stages

1.  **Base Generation**: Standard VC at 480p resolution with 50 inference steps [run_demo_video_continuation.py:95-107]().
2.  **Distillation**: Uses the `cfg_step_lora` to generate 480p frames in only 16 steps with `use_distill=True` [run_demo_video_continuation.py:121-142]().
3.  **Refinement**: Uses `refinement_lora` and Block Sparse Attention (`enable_bsa`) to upscale to 720p resolution [run_demo_video_continuation.py:154-182]().

Sources: [run_demo_video_continuation.py:94-192]()

---

## Parameters and Configuration

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video` | `List[Image.Image]` | Required | Input video frames for conditioning |
| `prompt` | `str or List[str]` | Required | Text prompt guiding generation |
| `negative_prompt` | `str or List[str]` | `None` | Content to avoid |
| `resolution` | `"480p" or "720p"` | `"480p"` | Target video resolution |
| `num_frames` | `int` | `93` | Total frames to generate (including conditioning) |
| `num_cond_frames` | `int` | `13` | Number of conditioning frames from input |
| `use_kv_cache` | `bool` | `True` | Enable KV cache for faster inference |
| `enhance_hf` | `bool` | `True` | Use enhanced high-frequency schedule |

Sources: [longcat_video/pipeline_longcat_video.py:839-897]()

### Resolution and Bucket Configuration

The system uses bucket configurations to determine actual dimensions based on the input video and target resolution:

```python
height, width = self.get_condition_shape(
    video, 
    resolution, 
    scale_factor_spatial=scale_factor_spatial
)
```

Sources: [longcat_video/pipeline_longcat_video.py:907-910]()

---

## Integration with Context Parallelism

Video continuation supports context parallelism for multi-GPU inference. The conditioning frames are broadcast across all ranks to ensure consistency:

```python
if context_parallel_util.get_cp_size() > 1:
    context_parallel_util.cp_broadcast(latents)
```

The KV cache is stored locally on each rank and utilized during the denoising loop. For details on context parallel configuration, see [Context Parallelism](#7.1).

Sources: [longcat_video/pipeline_longcat_video.py:1013-1014](), [longcat_video/pipeline_longcat_video.py:1019-1020]()

---

# Page: Long Video Generation

# Long Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- run_demo_interactive_video.py
- run_demo_long_video.py

</details>



## Purpose and Scope

This page documents the long video generation capability of LongCat-Video, which enables the creation of minutes-long videos through iterative video continuation. The system generates extended videos without color drifting or quality degradation by using overlapping frame segments and specialized KV caching optimizations.

For single-segment video continuation, see Video Continuation (VC). For the refinement process details, see Super-Resolution Refinement. For interactive generation with sequential prompts, see Interactive Video Generation.

---

## Overview

Long video generation in LongCat-Video produces videos lasting one minute or longer by chaining multiple video continuation segments. The system achieves temporal coherence across extended durations through:

1.  **Frame overlap strategy**: Each segment shares 13 frames with the previous segment to ensure smooth transitions.
2.  **Native video continuation pretraining**: The model is pretrained on video continuation tasks, enabling consistent generation.
3.  **KV caching**: Reuses key-value computations from overlapping frames to accelerate inference via `use_kv_cache=True`.
4.  **High-frequency enhancement**: The `enhance_hf` parameter maintains detail quality across segments.
5.  **Progressive refinement**: Each segment can be independently refined to higher resolution using `generate_refine`.

The demo implementation typically generates 1-minute videos at 480p/15fps, then refines to 720p/30fps.

---

## Generation Pipeline

### Three-Stage Architecture

```mermaid
graph TB
    subgraph "Stage 1: Initial Generation"
        T2V["LongCatVideoPipeline.generate_t2v()<br/>93 frames @ 480p, 15fps"]
        T2V_OUT["Video: frames 0-92"]
    end
    
    subgraph "Stage 2: Iterative Continuation"
        LOOP_START["Segment Loop<br/>(num_segments iterations)"]
        COND["Condition Video<br/>Last 93 frames"]
        VC["LongCatVideoPipeline.generate_vc()<br/>num_cond_frames=13<br/>use_kv_cache=True<br/>enhance_hf=True"]
        OVERLAP["Overlap: frames 0-12<br/>New: frames 13-92"]
        APPEND["Append frames 13-92<br/>to accumulated video"]
        LOOP_CHECK{More segments?}
    end
    
    subgraph "Stage 3: Segment-wise Refinement"
        REFINE_LOOP["Refinement Loop<br/>(num_segments+1 iterations)"]
        REFINE_COND["Previous refined segment<br/>(13 or 26 frames)"]
        REFINE["LongCatVideoPipeline.generate_refine()<br/>stage1_video input<br/>spatial or temporal"]
        REFINE_APPEND["Append refined frames"]
        REFINE_CHECK{More segments?}
    end
    
    T2V --> T2V_OUT
    T2V_OUT --> LOOP_START
    LOOP_START --> COND
    COND --> VC
    VC --> OVERLAP
    OVERLAP --> APPEND
    APPEND --> LOOP_CHECK
    LOOP_CHECK -->|Yes| COND
    LOOP_CHECK -->|No| REFINE_LOOP
    
    REFINE_LOOP --> REFINE_COND
    REFINE_COND --> REFINE
    REFINE --> REFINE_APPEND
    REFINE_APPEND --> REFINE_CHECK
    REFINE_CHECK -->|Yes| REFINE_COND
    REFINE_CHECK -->|No| OUTPUT["Final Video<br/>~1000 frames @ 720p, 30fps"]
```

**Sources:** [run_demo_long_video.py:78-178](), [run_demo_interactive_video.py:85-174]()

### Temporal Frame Flow Diagram

```mermaid
graph LR
    subgraph "Initial T2V"
        S0["Segment 0<br/>Frames 0-92<br/>(93 frames)"]
    end
    
    subgraph "Continuation Segments"
        S1["Segment 1<br/>Frames 80-172<br/>(overlap 0-12)"]
        S2["Segment 2<br/>Frames 160-252<br/>(overlap 80-92)"]
        S3["Segment 3<br/>Frames 240-332"]
        SDOTS["..."]
        S11["Segment 11<br/>Frames 880-972"]
    end
    
    S0 -->|"Condition:<br/>frames 80-92"| S1
    S1 -->|"Condition:<br/>frames 160-172"| S2
    S2 -->|"Condition:<br/>frames 240-252"| S3
    S3 --> SDOTS
    SDOTS --> S11
    
    subgraph "Accumulated Output"
        ACC["Total Frames:<br/>93 + (80 * 11)<br/>= 973 frames @ 15fps<br/>≈ 65 seconds"]
    end
    
    S11 --> ACC
```

**Sources:** [run_demo_long_video.py:103-135](), [run_demo_interactive_video.py:110-142]()

---

## Implementation Details

### Segment Generation Loop

The core generation loop iteratively extends the video using `LongCatVideoPipeline.generate_vc()`:

```mermaid
flowchart TD
    START["current_video = initial_t2v_output<br/>all_generated_frames = video"]
    
    ITER["For segment_idx in range(num_segments)"]
    
    GENERATE["output = pipe.generate_vc(<br/>  video=current_video,<br/>  prompt=prompt,<br/>  resolution='480p',<br/>  num_frames=93,<br/>  num_cond_frames=13,<br/>  use_kv_cache=True,<br/>  enhance_hf=True<br/>)"]
    
    CONVERT["new_video = convert to PIL.Image list<br/>Resize to target_size"]
    
    APPEND["all_generated_frames.extend(<br/>  new_video[num_cond_frames:]<br/>)"]
    
    UPDATE["current_video = new_video"]
    
    SAVE["Save checkpoint:<br/>output_long_video_{segment_idx+1}.mp4"]
    
    CHECK{segment_idx < num_segments?}
    
    START --> ITER
    ITER --> GENERATE
    GENERATE --> CONVERT
    CONVERT --> APPEND
    APPEND --> UPDATE
    UPDATE --> SAVE
    SAVE --> CHECK
    CHECK -->|Yes| ITER
    CHECK -->|No| END["Base generation complete"]
```

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_segments` | 11 | Number of continuation iterations (1 minute at 15fps) |
| `num_frames` | 93 | Total frames produced in one `generate_vc` call |
| `num_cond_frames` | 13 | Overlapping frames for conditioning the new segment |
| `use_kv_cache` | `True` | Enable KV caching optimization for overlapping frames |
| `enhance_hf` | `True` | High-frequency enhancement to maintain detail across iterations |
| `resolution` | `'480p'` | Base resolution (832×480) |
| `guidance_scale` | 4.0 | Classifier-free guidance strength |

**Sources:** [run_demo_long_video.py:104-135](), [run_demo_interactive_video.py:111-142]()

---

## Frame Overlap Strategy

### Overlap Calculation

The overlapping frame mechanism prevents discontinuities between segments by reusing the tail of the previous segment as the head of the next.

**Segment Alignment (15fps):**
- **Segment 0**: Frames 0-92 (93 total)
- **Segment 1**: Condition on frames 80-92 (13 frames). Generate frames 93-172 (80 new frames).
- **Segment 2**: Condition on frames 160-172 (13 frames). Generate frames 173-252 (80 new frames).
- **Segment N**: Condition on frames (N×80) to (N×80+12).

**Accumulated Frame Count:**
```
Total = Initial T2V frames + (Net new frames per segment × num_segments)
      = 93 + (80 × 11) = 973 frames
```

### Conditioning Mechanism

Each `generate_vc()` call receives the `current_video` (previous segment) as conditioning. The system uses the last `num_cond_frames` to seed the next generation window. The script then appends only the new frames to the global list: `all_generated_frames.extend(new_video[num_cond_frames:])`.

**Sources:** [run_demo_long_video.py:128](), [run_demo_interactive_video.py:135]()

---

## Progressive Refinement

### Refinement Loop Structure

After generating all base segments at 480p/15fps, the system refines each segment sequentially to 720p/30fps. This is performed by loading the `refinement_lora` and enabling **Block Sparse Attention (BSA)**.

```mermaid
graph TB
    subgraph "Refinement Setup"
        LOAD_LORA["pipe.dit.load_lora('refinement_lora')"]
        ENABLE_BSA["pipe.dit.enable_bsa()"]
    end
    
    subgraph "Refinement Iteration"
        REFINE_CALL["pipe.generate_refine(<br/>video=cur_condition_video,<br/>stage1_video=all_generated_frames[start_id:start_id+93],<br/>num_cond_frames=cur_num_cond_frames<br/>)"]
        
        UPDATE_STATE["cur_condition_video = new_video<br/>cur_num_cond_frames = 13 * 2 = 26<br/>start_id += 80"]
    end
    
    LOAD_LORA --> ENABLE_BSA
    ENABLE_BSA --> REFINE_CALL
    REFINE_CALL --> UPDATE_STATE
```

**Refinement Parameters:**
- **LoRA**: `refinement_lora.safetensors` is loaded into the `LongCatVideoTransformer3DModel`.
- **BSA**: `enable_bsa()` is called to handle higher resolutions efficiently.
- **Conditioning**: `cur_num_cond_frames` starts at 0 for the first segment and becomes 26 (13 * 2) for subsequent segments due to temporal interpolation doubling the frame count.

**Sources:** [run_demo_long_video.py:138-164](), [run_demo_interactive_video.py:145-171]()

---

## KV Cache Optimization

The `use_kv_cache=True` parameter enables efficient recomputation of overlapping frames by caching key-value tensors from the transformer attention layers.

1.  **Cache Population**: During the processing of the `num_cond_frames`, the `LongCatVideoTransformer3DModel` populates the KV cache.
2.  **Cache Reuse**: For the remaining frames in the segment, the attention mechanism reuses the cached keys and values for the conditioning prefix, significantly reducing redundant computation.
3.  **Memory Management**: `offload_kv_cache=False` ensures the cache stays in GPU memory for maximum speed, though it increases VRAM consumption.

**Sources:** [run_demo_long_video.py:118-119](), [run_demo_interactive_video.py:125-126]()

---

## High-Frequency Enhancement

The `enhance_hf=True` parameter activates high-frequency enhancement in the `generate_vc()` method. This feature is critical for long videos as it:
- Mitigates the "blurring" effect that can accumulate over multiple iterative generations.
- Preserves fine textures (e.g., skin, fabric, environment details) across minute-long sequences.
- Ensures that the quality of Segment 11 remains comparable to Segment 0.

**Sources:** [run_demo_long_video.py:120](), [run_demo_interactive_video.py:127]()

---

## Memory Management

Long video generation involves processing hundreds of frames, requiring explicit cleanup to avoid OOM (Out of Memory) errors.

### Explicit Cleanup
The system utilizes a `torch_gc()` utility to clear the CUDA cache:
```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```
This is called after the initial T2V stage, before the refinement stage, and after deleting large tensors like `output`.

### Incremental Saving
The scripts save intermediate `.mp4` files after every segment:
- `output_long_video_{segment_idx+1}.mp4` [run_demo_long_video.py:134]()
- `output_interactive_{segment_idx+1}.mp4` [run_demo_interactive_video.py:141]()

**Sources:** [run_demo_long_video.py:21-23](), [run_demo_long_video.py:97](), [run_demo_interactive_video.py:104]()

---

## Configuration Reference

### Execution Configuration
The system uses `torch.distributed` and context parallelism to manage the workload across GPUs.

| Component | Code Entity |
|-----------|-------------|
| **Context Parallel Init** | `init_context_parallel(context_parallel_size, ...)` |
| **Pipeline Class** | `LongCatVideoPipeline` |
| **Model Loader** | `LongCatVideoTransformer3DModel.from_pretrained` |

**Sources:** [run_demo_long_video.py:49-67](), [run_demo_interactive_video.py:56-74]()

### Hardcoded Constants
- `num_frames`: 93 (Standard segment length)
- `num_cond_frames`: 13 (Standard overlap length)
- `fps`: 15 (Base generation) / 30 (Refined temporal)

**Sources:** [run_demo_long_video.py:30-31](), [run_demo_interactive_video.py:37-38]()

---

# Page: Interactive Video Generation

# Interactive Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- run_demo_interactive_video.py

</details>



## Purpose and Scope

This document explains the **interactive video generation** workflow in LongCat-Video, which enables dynamic video creation based on sequential text prompts. Interactive generation allows users to guide video content progression through multiple prompt segments, each describing subsequent actions or scene changes. This mode combines initial Text-to-Video generation with iterative Video Continuation to produce coherent multi-segment videos where each segment responds to a different prompt.

For information about the standalone Text-to-Video generation mode, see [Text-to-Video (T2V)](#4.1). For details about the Video Continuation mechanism used in interactive generation, see [Video Continuation (VC)](#4.3). For long video generation that uses continuation without changing prompts, see [Long Video Generation](#4.4).

---

## Overview

Interactive video generation is a **three-stage workflow** that orchestrates multiple generation methods to create videos with evolving content controlled by sequential prompts. The process differs from standard long video generation by allowing each continuation segment to respond to a new text prompt, enabling dynamic storytelling and scene transitions.

The workflow consists of:

1. **Initial Generation**: Generate the first video segment using Text-to-Video (T2V).
2. **Sequential Continuation**: Iteratively extend the video with Video Continuation (VC), applying a new prompt for each segment.
3. **Segment-wise Refinement**: Upscale and enhance each segment to final resolution and frame rate using specialized refinement modules.

This approach enables creation of minute-long or longer videos where content naturally evolves according to user-specified narrative instructions.

Sources: [run_demo_interactive_video.py:25-211]()

---

## Interactive Generation Workflow

The following diagram illustrates the complete workflow from prompt list to final refined video:

```mermaid
graph TB
    subgraph "Input Preparation"
        PROMPT_LIST["prompt_list[0..N]<br/>Sequential Text Prompts"]
        NEG_PROMPT["negative_prompt<br/>Quality Constraints"]
        NUM_SEG["num_segments = len(prompt_list) - 1"]
    end
    
    subgraph "Stage 1: Initial Generation"
        T2V["LongCatVideoPipeline.generate_t2v()<br/>prompt_list[0]<br/>480p, 93 frames"]
        T2V_OUT["video: List[PIL.Image]<br/>Initial segment"]
        SAVE_0["output_interactive_0.mp4"]
    end
    
    subgraph "Stage 2: Sequential Continuation"
        LOOP_START["for segment_idx in range(num_segments)"]
        VC["LongCatVideoPipeline.generate_vc()<br/>prompt_list[segment_idx+1]<br/>video=current_video<br/>num_cond_frames=13"]
        VC_OUT["new_video: frames"]
        EXTEND["all_generated_frames.extend()<br/>new_video[13:]"]
        UPDATE["current_video = new_video"]
        SAVE_N["output_interactive_{segment_idx+1}.mp4"]
        LOOP_END{{"More segments?"}}
    end
    
    subgraph "Stage 3: Segment-wise Refinement"
        LOAD_LORA["LongCatVideoTransformer3DModel.load_lora()<br/>refinement_lora.safetensors"]
        ENABLE_BSA["LongCatVideoTransformer3DModel.enable_bsa()"]
        REFINE_LOOP["for segment_idx in range(num_segments+1)"]
        REFINE["LongCatVideoPipeline.generate_refine()<br/>stage1_video=all_generated_frames[start:start+93]<br/>spatial_refine_only=False"]
        REFINE_OUT["output_refine: frames"]
        REFINE_EXTEND["all_refine_frames.extend()<br/>output_refine[cur_num_cond_frames:]"]
        REFINE_SAVE["output_interactive_refine_{segment_idx}.mp4<br/>720p @ 30fps"]
        REFINE_END{{"More segments?"}}
    end
    
    PROMPT_LIST --> NUM_SEG
    PROMPT_LIST --> T2V
    NEG_PROMPT --> T2V
    NEG_PROMPT --> VC
    
    T2V --> T2V_OUT
    T2V_OUT --> SAVE_0
    T2V_OUT --> LOOP_START
    
    LOOP_START --> VC
    VC --> VC_OUT
    VC_OUT --> EXTEND
    VC_OUT --> UPDATE
    EXTEND --> SAVE_N
    SAVE_N --> LOOP_END
    LOOP_END -->|Yes| VC
    LOOP_END -->|No| LOAD_LORA
    
    LOAD_LORA --> ENABLE_BSA
    ENABLE_BSA --> REFINE_LOOP
    REFINE_LOOP --> REFINE
    REFINE --> REFINE_OUT
    REFINE_OUT --> REFINE_EXTEND
    REFINE_EXTEND --> REFINE_SAVE
    REFINE_SAVE --> REFINE_END
    REFINE_END -->|Yes| REFINE
    REFINE_END -->|No| FINAL["Final Video<br/>720p @ 30fps"]
```

**Sources**: [run_demo_interactive_video.py:27-186]()

---

## Sequential Prompt Design

Interactive generation requires a **list of text prompts** where each prompt describes the action or content for its corresponding video segment. The first prompt generates the initial scene, while subsequent prompts describe how the scene evolves.

### Prompt List Structure

```python
prompt_list = [
    "Initial scene description",  # Used for generate_t2v()
    "First action or transition",  # Used for first generate_vc()
    "Second action or transition", # Used for second generate_vc()
    ...
]
```

### Example from Demo

The demo script includes a narrative sequence of a woman in a kitchen:

| Index | Prompt | Purpose |
|-------|--------|---------|
| 0 | "The kitchen is bright and airy... A woman... skillfully slicing a golden-brown loaf of bread..." | Initial T2V scene setup |
| 1 | "The woman puts down the knife... reaches for the carton of milk and then pours it into the glass..." | First continuation action |
| 2 | "The woman puts down the milk carton." | Second continuation action |
| 3 | "The woman picks up the glass of milk and takes a sip." | Third continuation action |

The number of continuation segments is calculated as `num_segments = len(prompt_list) - 1`, since the first prompt is used for initial T2V generation.

**Sources**: [run_demo_interactive_video.py:27-36]()

---

## Stage 1: Initial Text-to-Video Generation

The interactive workflow begins with standard Text-to-Video generation using the first prompt from the prompt list:

```mermaid
graph LR
    INPUT["prompt_list[0]<br/>negative_prompt<br/>height=480<br/>width=832<br/>num_frames=93"]
    
    T2V["LongCatVideoPipeline.generate_t2v()"]
    
    OUTPUT["output: np.ndarray<br/>(93, 480, 832, 3)"]
    
    CONVERT["Convert to PIL.Image list"]
    
    VIDEO["video: List[PIL.Image]<br/>93 frames"]
    
    SAVE["write_video()<br/>output_interactive_0.mp4<br/>fps=15"]
    
    INIT["Initialize:<br/>current_video = video<br/>all_generated_frames = video"]
    
    INPUT --> T2V
    T2V --> OUTPUT
    OUTPUT --> CONVERT
    CONVERT --> VIDEO
    VIDEO --> SAVE
    VIDEO --> INIT
```

### Key Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `height` | 480 | Initial resolution (480p) |
| `width` | 832 | Aspect ratio ~16:9 |
| `num_frames` | 93 | Base segment length |
| `num_inference_steps` | 50 | Diffusion denoising steps |
| `guidance_scale` | 4.0 | CFG strength for prompt adherence |

The output is saved as `output_interactive_0.mp4` at 15 fps. The generated frames are stored in two variables:
- `current_video`: Used as conditioning input for the next continuation.
- `all_generated_frames`: Accumulates all frames for final refinement.

**Sources**: [run_demo_interactive_video.py:84-108]()

---

## Stage 2: Multi-Segment Continuation Loop

After initial generation, the system iteratively extends the video using Video Continuation, applying a new prompt for each segment:

```mermaid
graph TB
    START["segment_idx = 0"]
    
    subgraph "Continuation Iteration"
        CHECK{{"segment_idx < num_segments?"}}
        
        PROMPT["Get prompt_list[segment_idx + 1]"]
        
        VC_CALL["LongCatVideoPipeline.generate_vc(<br/>    video=current_video,<br/>    prompt=prompt_list[segment_idx+1],<br/>    num_frames=93,<br/>    num_cond_frames=13,<br/>    use_kv_cache=True,<br/>    enhance_hf=True<br/>)"]
        
        PROCESS["new_video = process(output)<br/>Resize to target_size"]
        
        EXTEND["all_generated_frames.extend(<br/>    new_video[13:]<br/>)<br/>Skip overlapping 13 frames"]
        
        UPDATE["current_video = new_video"]
        
        SAVE["write_video(<br/>    output_interactive_{segment_idx+1}.mp4<br/>)"]
        
        INCREMENT["segment_idx += 1"]
    end
    
    START --> CHECK
    CHECK -->|Yes| PROMPT
    PROMPT --> VC_CALL
    VC_CALL --> PROCESS
    PROCESS --> EXTEND
    EXTEND --> UPDATE
    UPDATE --> SAVE
    SAVE --> INCREMENT
    INCREMENT --> CHECK
    CHECK -->|No| DONE["Continue to Refinement Stage"]
```

### Frame Overlap Handling

Each continuation segment generates 93 frames, but the first 13 frames overlap with the conditioning video. To avoid duplication, only frames 13-92 (80 new frames) are appended to `all_generated_frames`:

```python
all_generated_frames.extend(new_video[num_cond_frames:])  # new_video[13:]
```

### Continuation Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `video` | `current_video` | Previous segment for conditioning |
| `prompt` | `prompt_list[segment_idx + 1]` | Next action description |
| `num_frames` | 93 | Segment length (including 13 overlap) |
| `num_cond_frames` | 13 | Conditioning frames from previous segment |
| `resolution` | `'480p'` | Maintained at base resolution |
| `use_kv_cache` | `True` | Enables KV cache optimization |
| `enhance_hf` | `True` | Applies high-frequency enhancement |

### Progressive Output

After each segment, an intermediate video file is saved showing accumulated progress:
- `output_interactive_1.mp4`: Initial + 1st continuation
- `output_interactive_2.mp4`: Initial + 1st + 2nd continuation
- `output_interactive_3.mp4`: Initial + all continuations

This allows monitoring generation progress and early termination if needed.

**Sources**: [run_demo_interactive_video.py:109-143]()

---

## Stage 3: Segment-wise Refinement

After all base segments are generated at 480p/15fps, the system applies spatial and temporal refinement to each segment individually, upscaling to 720p/30fps:

```mermaid
graph TB
    subgraph "Refinement Preparation"
        LOAD["LongCatVideoTransformer3DModel.load_lora(<br/>    'lora/refinement_lora.safetensors',<br/>    'refinement_lora'<br/>)"]
        
        ENABLE_LORA["LongCatVideoTransformer3DModel.enable_loras(['refinement_lora'])"]
        
        ENABLE_BSA["LongCatVideoTransformer3DModel.enable_bsa()"]
        
        COMPILE["Optional: torch.compile(dit)"]
        
        INIT_VARS["cur_condition_video = None<br/>cur_num_cond_frames = 0<br/>start_id = 0<br/>all_refine_frames = []"]
    end
    
    subgraph "Refinement Loop"
        LOOP_START["for segment_idx in range(num_segments+1)"]
        
        EXTRACT["Extract segment:<br/>all_generated_frames[start_id:start_id+93]"]
        
        REFINE["LongCatVideoPipeline.generate_refine(<br/>    video=cur_condition_video,<br/>    stage1_video=extracted_segment,<br/>    num_cond_frames=cur_num_cond_frames,<br/>    spatial_refine_only=False<br/>)"]
        
        CONVERT["new_video = process(output_refine)"]
        
        APPEND["all_refine_frames.extend(<br/>    new_video[cur_num_cond_frames:]<br/>)"]
        
        UPDATE_COND["cur_condition_video = new_video<br/>cur_num_cond_frames = 26"]
        
        UPDATE_START["start_id += 80<br/>(93 - 13 overlap)"]
        
        SAVE["write_video(<br/>    output_interactive_refine_{segment_idx}.mp4,<br/>    fps=30<br/>)"]
        
        CHECK{{"More segments?"}}
    end
    
    LOAD --> ENABLE_LORA
    ENABLE_LORA --> ENABLE_BSA
    ENABLE_BSA --> COMPILE
    COMPILE --> INIT_VARS
    INIT_VARS --> LOOP_START
    
    LOOP_START --> EXTRACT
    EXTRACT --> REFINE
    REFINE --> CONVERT
    CONVERT --> APPEND
    APPEND --> UPDATE_COND
    UPDATE_COND --> UPDATE_START
    UPDATE_START --> SAVE
    SAVE --> CHECK
    CHECK -->|Yes| EXTRACT
    CHECK -->|No| FINAL["Final refined video<br/>720p @ 30fps"]
```

### Refinement Configuration

The refinement stage loads specialized LoRA weights and enables Block Sparse Attention for efficient high-resolution processing:

1. **LoRA Loading**: The `refinement_lora.safetensors` adapter is loaded and enabled via `pipe.dit.load_lora` and `pipe.dit.enable_loras`. [run_demo_interactive_video.py:145-147]()
2. **BSA Activation**: Block Sparse Attention is enabled via `pipe.dit.enable_bsa()` for memory-efficient processing. [run_demo_interactive_video.py:148]()
3. **Optional Compilation**: `torch.compile()` may be reapplied after LoRA loading. [run_demo_interactive_video.py:150-151]()

### Segment Extraction Logic

The refinement loop processes `num_segments + 1` iterations:

- **Iteration 0**: Refines frames 0-92 (initial T2V segment).
- **Iteration 1**: Refines frames 80-172 (first continuation, accounting for 13-frame overlap).
- **Iteration 2**: Refines frames 160-252 (second continuation).
- **Iteration 3**: Refines frames 240-332 (third continuation).

The `start_id` increments by 80 frames each iteration: `start_id = start_id + num_frames - num_cond_frames` = 93 - 13 = 80. [run_demo_interactive_video.py:159-181]()

### Conditioning Frame Doubling

When `spatial_refine_only=False` (temporal refinement enabled), the conditioning frames double:
- First iteration: `cur_num_cond_frames = 0` (no prior conditioning).
- Subsequent iterations: `cur_num_cond_frames = 13 * 2 = 26` frames.

This doubling accounts for the frame rate increase from 15fps to 30fps during temporal refinement. [run_demo_interactive_video.py:155-181]()

**Sources**: [run_demo_interactive_video.py:144-186]()

---

## Configuration Parameters

### Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_frames` | `int` | 93 | Frames per segment (including overlap) |
| `num_cond_frames` | `int` | 13 | Conditioning frames for continuation |
| `height` | `int` | 480 | Base generation height |
| `width` | `int` | 832 | Base generation width |
| `num_inference_steps` | `int` | 50 | Diffusion denoising steps |
| `guidance_scale` | `float` | 4.0 | Classifier-free guidance scale |

### Optimization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `context_parallel_size` | `int` | 1 | Number of GPUs for spatial parallelism |
| `enable_compile` | `bool` | False | Enable `torch.compile()` optimization |
| `use_kv_cache` | `bool` | True | Enable KV cache for continuation |
| `offload_kv_cache` | `bool` | False | CPU offload for KV cache |
| `enhance_hf` | `bool` | True | Apply high-frequency enhancement in VC |

**Sources**: [run_demo_interactive_video.py:37-44](), [run_demo_interactive_video.py:85-128](), [run_demo_interactive_video.py:163-171]()

---

## Memory Management

Interactive generation processes multiple segments with intermediate storage, requiring explicit memory management via `torch_gc()`:

```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

Memory is cleared at strategic points:
1. **After initial T2V generation**: `del output; torch_gc()` [run_demo_interactive_video.py:103-104]()
2. **After each VC segment**: `del output` [run_demo_interactive_video.py:133]()
3. **Before refinement stage**: `torch_gc()` [run_demo_interactive_video.py:153]()
4. **After each refinement segment**: `del output_refine` [run_demo_interactive_video.py:175]()

**Sources**: [run_demo_interactive_video.py:21-24](), [run_demo_interactive_video.py:103-104](), [run_demo_interactive_video.py:133](), [run_demo_interactive_video.py:153](), [run_demo_interactive_video.py:175]()

---

## Distributed Execution

Interactive generation supports multi-GPU execution using context parallelism initialized via `init_context_parallel`. [run_demo_interactive_video.py:56]()

### Rank-Specific Output

Only `local_rank == 0` (master process) performs video file writing to avoid duplicate outputs. All ranks participate in generation, but only the master aggregates and saves results:

```python
if local_rank == 0:
    output_tensor = torch.from_numpy(np.array(all_generated_frames))
    write_video(f"output_interactive_{segment_idx+1}.mp4", output_tensor, ...)
```

**Sources**: [run_demo_interactive_video.py:47-59](), [run_demo_interactive_video.py:96-100](), [run_demo_interactive_video.py:139-142](), [run_demo_interactive_video.py:182-186]()

---

# Page: Super-Resolution Refinement

# Super-Resolution Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_demo_interactive_video.py

</details>



## Purpose and Scope

The super-resolution refinement system upscales low-resolution videos generated by the base model from 480p to 720p resolution, optionally doubling the frame rate from 15fps to 30fps. This is the final stage in the three-stage progressive refinement pipeline. For information about the earlier stages (base generation and distillation), see [Multi-Stage Refinement Pipeline](#8.2).

The refinement process is implemented by the `generate_refine` method in `LongCatVideoPipeline` and uses a specialized LoRA adapter (`refinement_lora`) combined with Block Sparse Attention (BSA) for efficient high-resolution processing.

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1338]()

---

## Refinement Overview

The refinement system operates as a conditional diffusion process where the low-resolution Stage 1 video serves as the input conditioning signal. The process involves upscaling the input video, encoding it into latent space, adding controlled noise, and then denoising to produce a higher-quality output.

### Refinement Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        STAGE1["Stage 1 Video<br/>(480p @ 15fps)"]
        STAGE1 --> INTERP["Bilinear/Trilinear<br/>Interpolation"]
        INTERP --> RESIZE["Resized Video<br/>(720p)"]
    end
    
    subgraph "Latent Encoding"
        RESIZE --> VAE_ENC["VAE Encode"]
        VAE_ENC --> NORM["Normalize Latents"]
        NORM --> NOISE_ADD["Add Noise<br/>(t_thresh * noise)"]
    end
    
    subgraph "LoRA & Attention Setup"
        LORA["refinement_lora"]
        BSA["Block Sparse Attention"]
        LORA --> DIT_SETUP["DIT Configuration"]
        BSA --> DIT_SETUP
    end
    
    subgraph "Denoising Process"
        NOISE_ADD --> DENOISE["Denoising Loop<br/>(50 steps)"]
        DIT_SETUP --> DENOISE
        PROMPT["Text Prompt"] --> DENOISE
        COND["Conditioning Frames<br/>(Optional)"] --> DENOISE
    end
    
    subgraph "Output Generation"
        DENOISE --> LATENTS["Refined Latents"]
        LATENTS --> VAE_DEC["VAE Decode"]
        VAE_DEC --> OUTPUT["Output Video<br/>(720p @ 30fps)"]
    end
    
    style DENOISE fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1338](), [run_demo_interactive_video.py:145-171]()

---

## Refinement Modes

The refinement system supports two operational modes controlled by the `spatial_refine_only` parameter:

| Mode | `spatial_refine_only` | Spatial Processing | Temporal Processing | Output Frame Count | Output FPS |
|------|----------------------|-------------------|--------------------|--------------------|------------|
| **Spatial + Temporal** | `False` (default) | 480p → 720p | 2× interpolation | 2 × input frames | 30 |
| **Spatial Only** | `True` | 480p → 720p | No change | Same as input | 15 |

### Mode Selection Logic

```mermaid
graph LR
    INPUT["Input Video<br/>N frames @ 480p"]
    
    INPUT --> CHECK{spatial_refine_only?}
    
    CHECK -->|False| BOTH["Spatial + Temporal<br/>Refinement"]
    CHECK -->|True| SPATIAL["Spatial Only<br/>Refinement"]
    
    BOTH --> INTERP_3D["Trilinear Interpolation<br/>to 2N frames"]
    SPATIAL --> INTERP_2D["Keep N frames"]
    
    INTERP_3D --> OUTPUT1["720p @ 30fps<br/>(2N frames)"]
    INTERP_2D --> OUTPUT2["720p @ 15fps<br/>(N frames)"]
```

The mode is determined at [longcat_video/pipeline_longcat_video.py:1226]():

```python
new_frame_size = num_frame if spatial_refine_only else 2 * num_frame
```

**Sources:** [longcat_video/pipeline_longcat_video.py:1226](), [longcat_video/pipeline_longcat_video.py:1148-1150](), [run_demo_interactive_video.py:39](), [run_demo_interactive_video.py:170]()

---

## Input Processing Pipeline

The refinement method processes the Stage 1 video through multiple transformation steps before entering the diffusion process.

### Processing Steps

```mermaid
graph TB
    subgraph "Stage 1 Video Input"
        NUMPY["NumPy Array<br/>(N, H, W, C)"]
        NUMPY --> TENSOR["Torch Tensor<br/>(N, C, H, W)"]
    end
    
    subgraph "Spatial Upscaling"
        TENSOR --> BILINEAR["F.interpolate<br/>bilinear mode"]
        BILINEAR --> VIDEO_DOWN["video_DOWN<br/>(1, C, N, 720, 1280)"]
    end
    
    subgraph "Temporal Processing"
        VIDEO_DOWN --> NORMALIZE["Normalize to [0, 1]"]
        NORMALIZE --> TRILINEAR["F.interpolate<br/>trilinear mode"]
        TRILINEAR --> VIDEO_UP["video_UP<br/>(1, C, N', 720, 1280)"]
    end
    
    subgraph "Padding for BSA"
        VIDEO_UP --> CALC_PAD["Calculate Padding<br/>for BSA Granularity"]
        CALC_PAD --> PAD_FRONT["Pad Front Frames"]
        CALC_PAD --> PAD_BACK["Pad Back Frames"]
        PAD_FRONT --> PADDED["Padded Video"]
        PAD_BACK --> PADDED
    end
    
    subgraph "Latent Encoding"
        PADDED --> VAE_ENCODE["VAE Encode"]
        VAE_ENCODE --> LATENT_NORM["Normalize Latents"]
        LATENT_NORM --> NOISE_MIX["Mix with Noise<br/>(1-t_thresh)*latent + t_thresh*noise"]
    end
    
    style NOISE_MIX fill:#f9f9f9
```

### Implementation Details

The input processing occurs in [longcat_video/pipeline_longcat_video.py:1225-1261]():

1. **Tensor Conversion** [1227-1228](): Convert Stage 1 video from NumPy array to PyTorch tensor and permute dimensions.

2. **Spatial Upscaling** [1230-1232](): Use bilinear interpolation to upscale spatial dimensions to target resolution (typically 720p).

3. **Temporal Interpolation** [1234](): Use trilinear interpolation to adjust frame count (2× for temporal refinement, 1× for spatial-only).

4. **Padding Calculation** [1238-1256](): The system calculates padding to ensure frame counts are compatible with BSA granularity (multiples of 4):

```python
bsa_latent_granularity = 4
num_cond_latents = math.ceil(num_cond_latents / bsa_latent_granularity) * bsa_latent_granularity
```

5. **VAE Encoding** [1257-1259](): Encode the upscaled video into latent space and apply normalization, then mix with noise based on `t_thresh`.

**Sources:** [longcat_video/pipeline_longcat_video.py:1225-1261]()

---

## Timestep Scheduling with t_thresh

The refinement process uses a specialized timestep scheduling strategy controlled by the `t_thresh` parameter, which determines the starting noise level for the denoising process.

### Threshold Mechanism

```mermaid
graph TB
    subgraph "t_thresh Configuration"
        PARAM["t_thresh = 0.5<br/>(default)"]
    end
    
    subgraph "Latent Noise Mixing"
        CLEAN["Clean Latent<br/>from VAE"]
        NOISE["Random Noise"]
        PARAM --> MIX["latent_up = (1-t_thresh)*latent<br/>+ t_thresh*noise"]
        CLEAN --> MIX
        NOISE --> MIX
    end
    
    subgraph "Timestep Schedule Adjustment"
        PARAM --> THRESHOLD["t_thresh_tensor = 0.5 * 1000<br/>= 500"]
        SCHEDULE["Default Timesteps<br/>[1000, 990, ..., 1]"]
        THRESHOLD --> FILTER["Filter timesteps < 500"]
        SCHEDULE --> FILTER
        FILTER --> PREPEND["Prepend t_thresh_tensor"]
        PREPEND --> FINAL["Final Timesteps<br/>[500, 490, ..., 1]"]
    end
    
    subgraph "Denoising Start Point"
        MIX --> START["Start denoising from<br/>50% noise level"]
        FINAL --> START
    end
    
    style START fill:#f9f9f9
```

### Implementation

The threshold adjustment is implemented at [longcat_video/pipeline_longcat_video.py:1218-1222]():

```python
if t_thresh:
    t_thresh_tensor = torch.tensor(t_thresh * 1000, dtype=timesteps.dtype, device=timesteps.device)
    timesteps = torch.cat([t_thresh_tensor.unsqueeze(0), timesteps[timesteps < t_thresh_tensor]])
    self.scheduler.timesteps = timesteps
    self.scheduler.sigmas = torch.cat([timesteps / 1000, torch.zeros(1, device=timesteps.device)])
```

The latent noise mixing occurs at [longcat_video/pipeline_longcat_video.py:1259]():

```python
latent_up = (1 - t_thresh) * latent_up + t_thresh * torch.randn_like(latent_up).contiguous()
```

**Rationale:** Starting from a partial noise level (rather than full noise) preserves the structural information from the upscaled Stage 1 video while allowing the diffusion model to refine details and enhance quality.

**Sources:** [longcat_video/pipeline_longcat_video.py:1146-1147](), [longcat_video/pipeline_longcat_video.py:1218-1222](), [longcat_video/pipeline_longcat_video.py:1259]()

---

## Denoising Loop

The denoising loop in refinement mode operates without classifier-free guidance, using only the conditional path since no negative prompt is employed.

### Denoising Flow

```mermaid
graph TB
    subgraph "Loop Initialization"
        TIMESTEPS["Adjusted Timesteps"]
        LATENTS["Noisy Latents"]
        PROMPT["prompt_embeds"]
        COND["num_cond_latents"]
    end
    
    subgraph "Per-Step Processing"
        TIMESTEPS --> STEP["For each timestep t"]
        STEP --> EXPAND["Expand timestep<br/>to batch size"]
        EXPAND --> REPEAT["Repeat for each frame"]
        REPEAT --> ZERO_COND["Set cond frame<br/>timesteps to 0"]
    end
    
    subgraph "DIT Forward Pass"
        LATENTS --> DIT_INPUT["latent_model_input"]
        DIT_INPUT --> DIT["dit.forward()"]
        ZERO_COND --> DIT
        PROMPT --> DIT
        COND --> DIT
        DIT --> NOISE_PRED["noise_pred_cond"]
    end
    
    subgraph "Scheduler Update"
        NOISE_PRED --> NEGATE["noise_pred = -noise_pred"]
        NEGATE --> SCHED["scheduler.step()"]
        SCHED --> UPDATE["Update non-cond<br/>latents only"]
        UPDATE --> NEXT{More steps?}
        NEXT -->|Yes| STEP
        NEXT -->|No| FINAL["Final Latents"]
    end
    
    style DIT fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

### Key Implementation Details

The denoising loop is at [longcat_video/pipeline_longcat_video.py:1293-1324]():

1. **No CFG Applied** [1306-1314](): Unlike other generation modes, refinement does not use classifier-free guidance. The text prompt conditions the generation, but there is no negative prompt branch.

2. **Timestep Broadcasting** [1302-1304](): The timestep is expanded to match the batch size and repeated for each latent frame, with conditioning frames set to timestep 0:

```python
timestep = t.expand(latent_model_input.shape[0]).to(dit_dtype)
timestep = timestep.unsqueeze(-1).repeat(1, latent_model_input.shape[2])
timestep[:, :num_cond_latents] = 0
```

3. **Selective Latent Update** [1320](): Only non-conditioning latents are updated during denoising:

```python
latents[:, :, num_cond_latents:] = self.scheduler.step(
    noise_pred[:, :, num_cond_latents:], t, latents[:, :, num_cond_latents:], return_dict=False
)[0]
```

**Sources:** [longcat_video/pipeline_longcat_video.py:1293-1324]()

---

## Conditioning Frame Handling

The refinement method supports optional conditioning frames from an input image or video, enabling more controlled refinement.

### Conditioning Logic

```mermaid
graph TB
    subgraph "Input Options"
        IMG["image parameter<br/>(Optional)"]
        VID["video parameter<br/>(Optional)"]
    end
    
    subgraph "Validation"
        IMG --> CHECK{Both provided?}
        VID --> CHECK
        CHECK -->|Yes| ERROR["Raise ValueError"]
        CHECK -->|No| PROCEED["Continue"]
    end
    
    subgraph "Conditioning Frame Processing"
        PROCEED --> HAS_INPUT{Has image or video?}
        HAS_INPUT -->|Yes| PREPROCESS["Preprocess to 720p"]
        HAS_INPUT -->|No| NO_COND["num_cond_frames = 0"]
        
        PREPROCESS --> ENCODE["VAE Encode"]
        ENCODE --> NORMALIZE["Normalize"]
        NORMALIZE --> INJECT["Inject into latents<br/>at [:, :, :num_cond_latents]"]
    end
    
    subgraph "Latent Preparation"
        NO_COND --> LATENT_PREP["prepare_latents()"]
        INJECT --> LATENT_PREP
        LATENT_PREP --> PADDED["Padded Latents"]
    end
    
    style ERROR fill:#ffe6e6
    style PADDED fill:#f9f9f9
```

### Implementation

Conditioning frame validation occurs at [longcat_video/pipeline_longcat_video.py:1159-1160]():

```python
if (image is not None) and (video is not None):
    raise ValueError("Cannot provide both `image and video` at the same time. Please provide only one.")
```

Conditioning frame processing is at [longcat_video/pipeline_longcat_video.py:1265-1285]():

```python
if image is not None:
    image = self.video_processor.preprocess(image, height=height, width=width)
    image = image.to(device=device, dtype=prompt_embeds.dtype)
if video is not None:
    video = self.video_processor.preprocess_video(video, height=height, width=width)
    video = video.to(device=device, dtype=prompt_embeds.dtype)

latents = self.prepare_latents(
    image=image,
    video=video,
    # ... other parameters
)
```

**Sources:** [longcat_video/pipeline_longcat_video.py:1159-1160](), [longcat_video/pipeline_longcat_video.py:1120-1122](), [longcat_video/pipeline_longcat_video.py:1265-1285]()

---

## Output Generation and Postprocessing

After denoising, the refined latents are decoded to pixel space and postprocessed to remove padding added for BSA compatibility.

### Output Pipeline

```mermaid
graph TB
    subgraph "Latent Decoding"
        LATENTS["Final Latents"]
        LATENTS --> DTYPE["Convert to VAE dtype"]
        DTYPE --> DENORM["Denormalize Latents"]
        DENORM --> VAE_DEC["VAE Decode"]
    end
    
    subgraph "Padding Removal"
        VAE_DEC --> VIDEO_RAW["Raw Video Output"]
        VIDEO_RAW --> SLICE["Slice to remove padding<br/>[num_cond_frames_added:new_frame_size+num_cond_frames_added]"]
    end
    
    subgraph "Postprocessing"
        SLICE --> POSTPROC["video_processor.postprocess_video()"]
        POSTPROC --> CLAMP["Clamp to [0, 255]"]
        CLAMP --> UINT8["Convert to uint8"]
    end
    
    subgraph "Output Format"
        UINT8 --> FORMAT{output_type?}
        FORMAT -->|"np"| NUMPY["NumPy Array<br/>(N, H, W, C)"]
        FORMAT -->|"latent"| LATENT_OUT["Latent Tensor"]
    end
    
    style NUMPY fill:#f9f9f9
```

### Padding Removal

The padding removal step is critical to ensure the output has the correct frame count:

```python
output_video = output_video[:, num_cond_frames_added: new_frame_size+num_cond_frames_added]
```

This removes:
- **Front padding** (`num_cond_frames_added`): Added for BSA granularity alignment
- **Back padding** (`num_noise_frames_added`): Added to ensure latent frame count is a multiple of 4

The implementation is at [longcat_video/pipeline_longcat_video.py:1328-1333]().

**Sources:** [longcat_video/pipeline_longcat_video.py:1328-1336]()

---

## Integration with Pipeline

The refinement method integrates with the broader `LongCatVideoPipeline` ecosystem, requiring specific setup before invocation.

### Required Setup Steps

```mermaid
graph LR
    subgraph "1. Load LoRA"
        LOAD["dit.load_lora()<br/>refinement_lora.safetensors"]
    end
    
    subgraph "2. Enable LoRA"
        LOAD --> ENABLE["dit.enable_loras()<br/>['refinement_lora']"]
    end
    
    subgraph "3. Enable BSA"
        ENABLE --> BSA["dit.enable_bsa()"]
    end
    
    subgraph "4. Optional: Compile"
        BSA --> COMPILE["torch.compile(dit)"]
    end
    
    subgraph "5. Generate"
        COMPILE --> GEN["pipe.generate_refine()"]
    end
    
    subgraph "6. Cleanup"
        GEN --> DISABLE1["dit.disable_all_loras()"]
        DISABLE1 --> DISABLE2["dit.disable_bsa()"]
    end
```

### Example Usage

The complete refinement workflow is demonstrated in [run_demo_interactive_video.py:145-171]():

```python
# 1. Load refinement LoRA
refinement_lora_path = os.path.join(checkpoint_dir, 'lora/refinement_lora.safetensors')
pipe.dit.load_lora(refinement_lora_path, 'refinement_lora')

# 2. Enable LoRA and BSA
pipe.dit.enable_loras(['refinement_lora'])
pipe.dit.enable_bsa()

# 3. Optional: Enable torch.compile
if enable_compile:
    dit = torch.compile(dit)

# 4. Generate refined output
output_refine = pipe.generate_refine(
    video=cur_condition_video,
    prompt='',
    stage1_video=all_generated_frames[start_id:start_id+num_frames],
    num_cond_frames=cur_num_cond_frames,
    num_inference_steps=50,
    generator=generator,
    spatial_refine_only=spatial_refine_only
)[0]

# 5. Cleanup (Implicitly handled by subsequent calls or manual reset)
```

**Sources:** [run_demo_interactive_video.py:145-171]()

---

## Method Parameters

The `generate_refine` method signature and parameters are documented below.

### Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `Optional[PipelineImageInput]` | `None` | Input image for conditioning. Mutually exclusive with `video`. |
| `video` | `Optional[List[Image.Image]]` | `None` | Input video frames for conditioning. Mutually exclusive with `image`. |
| `prompt` | `Union[str, List[str]]` | Required | Text prompt for content generation. |
| `stage1_video` | `str` or `np.ndarray` | Required | Low-resolution input video for super-resolution. |
| `num_cond_frames` | `int` | `0` | Number of conditioning frames from input. |
| `num_inference_steps` | `int` | `50` | Number of denoising steps. |
| `num_videos_per_prompt` | `int` | `1` | Number of videos to generate per prompt. |
| `generator` | `Optional[torch.Generator]` | `None` | Random seed generator for reproducibility. |
| `latents` | `Optional[torch.Tensor]` | `None` | Precomputed latent tensor. |
| `output_type` | `str` | `"np"` | Output format: `"np"` for NumPy array, `"latent"` for latent tensor. |
| `return_dict` | `bool` | `True` | Whether to return output as dictionary. |
| `attention_kwargs` | `Optional[Dict[str, Any]]` | `None` | Additional attention parameters. |
| `max_sequence_length` | `int` | `512` | Maximum sequence length for text encoding. |
| `t_thresh` | `float` | `0.5` | Threshold for timestep scheduling (0.0-1.0). |
| `spatial_refine_only` | `bool` | `False` | If `True`, only spatial upscaling; if `False`, spatial + temporal refinement. |

### Return Value

- **Type:** `np.ndarray` or `torch.Tensor`
- **Shape (np.ndarray):** `(N, H, W, C)` where N = frame count, H = 720 (or configured height), W = 1280 (or configured width), C = 3
- **Shape (torch.Tensor):** `(B, C, T, H, W)` in latent space

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1156]()

---

## Resolution and Frame Rate Mapping

The refinement system determines output resolution and frame rate based on input configuration:

### Resolution Scaling

| Input Resolution | Output Resolution | Spatial Scale Factor |
|-----------------|-------------------|---------------------|
| 480p (480×832) | 720p (720×1280) | 1.5× |
| Custom | Calculated via `get_condition_shape()` | Variable |

### Frame Rate Scaling

| Mode | Input Frames | Output Frames | Input FPS | Output FPS |
|------|--------------|---------------|-----------|------------|
| Spatial + Temporal | N | 2N | 15 | 30 |
| Spatial Only | N | N | 15 | 15 |

**Sources:** [longcat_video/pipeline_longcat_video.py:1162-1165](), [run_demo_interactive_video.py:141]()

---

## Memory Management

The refinement process includes explicit memory management to handle the large intermediate tensors required for high-resolution video processing.

### Memory Cleanup Points

```mermaid
graph TB
    subgraph "Interpolation Stage"
        INTERP["Interpolation Complete"]
        INTERP --> DEL1["Delete video_DOWN, video_UP,<br/>stage1_video tensors"]
    end
    
    subgraph "After Deletion"
        DEL1 --> GC1["torch_gc()<br/>- torch.cuda.empty_cache()<br/>- torch.cuda.ipc_collect()"]
    end
    
    subgraph "Post-Processing"
        DECODE["VAE Decode Complete"]
        DECODE --> SLICE["Slice output video"]
    end
    
    subgraph "External Cleanup"
        EXTERNAL["After generate_refine()<br/>returns"]
        EXTERNAL --> DISABLE["Disable LoRA & BSA"]
        DISABLE --> GC2["torch_gc()<br/>(in demo script)"]
    end
    
    style GC1 fill:#f9f9f9
    style GC2 fill:#f9f9f9
```

### Implementation

Explicit tensor deletion at [longcat_video/pipeline_longcat_video.py:1260-1261]():

```python
del video_DOWN, video_UP, stage1_video
torch_gc()
```

The `torch_gc()` function is defined at [longcat_video/pipeline_longcat_video.py:26-28]():

```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

**Sources:** [longcat_video/pipeline_longcat_video.py:26-28](), [longcat_video/pipeline_longcat_video.py:1260-1261](), [run_demo_interactive_video.py:21-23]()

---

## Distributed Processing Considerations

The refinement method supports context parallel processing, enabling high-resolution video generation across multiple GPUs.

### Context Parallel Operations

The refinement method includes several context parallel synchronization points:

1. **Prompt Embedding Broadcasting** [1203-1211](): Rank 0 computes text embeddings and broadcasts to all CP ranks.

2. **Latent Broadcasting** [1286-1287](): Initial latents are synchronized across the CP group.

3. **Denoising Barrier** [1290-1291](): All ranks synchronize before starting the denoising loop.

### CP Group Communication

```mermaid
graph LR
    subgraph "Rank 0"
        R0_ENCODE["Encode Prompt"]
        R0_ENCODE --> R0_BCAST["Broadcast prompt_embeds"]
    end
    
    subgraph "Other Ranks"
        R1_ALLOC["Allocate zero tensors"]
        R1_ALLOC --> R1_RECV["Receive via cp_broadcast"]
    end
    
    subgraph "Synchronization"
        R0_BCAST --> BARRIER["torch.distributed.barrier()"]
        R1_RECV --> BARRIER
        BARRIER --> ALL_RANKS["All ranks have<br/>synchronized embeddings"]
    end
    
    subgraph "Denoising"
        ALL_RANKS --> DIT["DIT forward pass<br/>(spatially partitioned)"]
    end
```

The barrier synchronization is at [longcat_video/pipeline_longcat_video.py:1290-1291]():

```python
if context_parallel_util.get_cp_size() > 1:
    torch.distributed.barrier(group=context_parallel_util.get_cp_group())
```

**Sources:** [longcat_video/pipeline_longcat_video.py:1189-1211](), [longcat_video/pipeline_longcat_video.py:1286-1291]()

---

# Page: LongCat-Video-Avatar

# LongCat-Video-Avatar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- assets/LongCat-Video-Avatar-Tech-Report.pdf

</details>



## Purpose and Scope

This document introduces **LongCat-Video-Avatar**, a specialized extension of the LongCat-Video system designed for expressive, audio-driven character animation. LongCat-Video-Avatar leverages the base video generation pipeline to create highly dynamic lip-synchronized videos conditioned on audio inputs, supporting both single-character and multi-character scenarios.

The system has evolved through two major releases:
*   **LongCat-Video-Avatar (v1.0)**: Uses Wav2Vec2 for audio encoding and supports single/multi-stream inputs [README.md:50-51]().
*   **LongCat-Video-Avatar-1.5**: Upgrades to Whisper-Large-v3 for superior lip sync, incorporates step distillation for 8-step inference, and improves generalization to stylized domains (anime, animals) [README.md:49-50]().

This page provides a high-level overview of the Avatar system architecture, generation modes, and entry points. For detailed coverage of specific topics, see:
- **Avatar System Overview**: [Avatar System Overview](#5.1)
- **Audio-Driven Animation** (AT2V and AI2V modes): [Audio-Driven Animation](#5.2)
- **Single vs Multi-Audio Modes**: [Single vs Multi-Audio Modes](#5.3)
- **Avatar Configuration & Parameters**: [Avatar Configuration & Parameters](#5.4)

For information about the base video generation system that Avatar extends, see [LongCatVideoPipeline](#3.2).

---

## System Architecture

LongCat-Video-Avatar extends the foundational LongCat-Video pipeline by adding audio conditioning capabilities. The system reuses the core model components while introducing audio processing modules and specialized generation methods.

### Architecture Diagram: Avatar Extension

```mermaid
graph TB
    subgraph "Base System [LongCatVideoPipeline]"
        BASE_TOK["AutoTokenizer"]
        BASE_TE["UMT5EncoderModel"]
        BASE_VAE["AutoencoderKLWan"]
        BASE_DIT["LongCatVideoTransformer3DModel<br/>13.6B params"]
        BASE_SCHED["FlowMatchEulerDiscreteScheduler"]
    end
    
    subgraph "Avatar Extension"
        AVATAR_WRAP["Avatar Logic Wrapper"]
        AUDIO_ENC["Audio Encoder<br/>Wav2Vec2 or Whisper-Large-v3"]
        AUDIO_PROC["Audio Processing<br/>Single/Multi-stream logic"]
        AT2V["generate_at2v()"]
        AI2V["generate_ai2v()"]
        DISTILL["Step Distillation<br/>8-step inference (v1.5)"]
    end
    
    subgraph "Demo Entry Points"
        SINGLE_DEMO["run_demo_avatar_single_audio_to_video.py"]
        MULTI_DEMO["run_demo_avatar_multi_audio_to_video.py"]
        INPUT_JSON["Input JSON Config<br/>assets/avatar/*.json"]
    end
    
    AVATAR_WRAP --> AUDIO_ENC
    AVATAR_WRAP --> AUDIO_PROC
    
    AUDIO_PROC --> AT2V
    AUDIO_PROC --> AI2V
    
    AT2V --> BASE_DIT
    AI2V --> BASE_DIT
    DISTILL -.accelerates.-> BASE_DIT
    
    SINGLE_DEMO --> INPUT_JSON
    MULTI_DEMO --> INPUT_JSON
    INPUT_JSON --> AVATAR_WRAP
    
    style AVATAR_WRAP fill:#e1ffe1
    style BASE_DIT fill:#ffe1e1
    style AT2V fill:#fff4e6
    style AI2V fill:#fff4e6
```

**Sources:** [README.md:49-51](), [README.md:95-100](), [README.md:163-185]()

The Avatar system operates at the pipeline layer, introducing audio conditioning without modifying the underlying transformer architecture. The `Audio CFG` parameter provides independent control over audio-visual synchronization strength, operating alongside the standard text CFG parameter [README.md:156-161]().

---

## Generation Modes

LongCat-Video-Avatar supports two primary generation modes, both of which can be combined with video continuation for extended sequences:

| Mode | Description | Stage 1 Flag |
|------|-------------|-------------------|
| **Audio-Text-to-Video (AT2V)** | Generates video from text prompt and audio | `--stage_1=at2v` |
| **Audio-Image-to-Video (AI2V)** | Generates video from reference image, text, and audio | `--stage_1=ai2v` |

Both modes support:
- **Single-audio input**: One audio stream for single-character animation.
- **Multi-audio input**: Two audio streams for multi-character dialogues with merge or concatenation processing [README.md:50-51]().

For detailed explanation of audio processing modes, see [Single vs Multi-Audio Modes](#5.3).

---

## Demo Scripts and Workflow

### Entry Points

LongCat-Video-Avatar provides two demo scripts corresponding to single-stream and multi-stream audio processing:

```mermaid
graph LR
    subgraph "Entry Scripts"
        S_SCRIPT["run_demo_avatar_single_audio_to_video.py"]
        M_SCRIPT["run_demo_avatar_multi_audio_to_video.py"]
    end
    
    subgraph "Data Structures"
        JSON["Input JSON Config"]
        BBOX["Bounding Boxes<br/>(Multi-person)"]
    end
    
    subgraph "Pipeline Execution"
        STAGE1["Stage 1: Base Gen<br/>AT2V / AI2V"]
        VC["Stage 2: Continuation<br/>generate_vc()"]
        REFINE["Stage 3: Refinement<br/>generate_refine()"]
    end
    
    S_SCRIPT --> JSON
    M_SCRIPT --> JSON
    JSON --> BBOX
    
    JSON --> STAGE1
    STAGE1 --> VC
    VC --> REFINE
    
    style STAGE1 fill:#fff4e6
    style VC fill:#e6f3ff
    style REFINE fill:#e1ffe1
```

**Sources:** [README.md:163-185](), [README.md:156-161]()

### Execution Examples

**Single-Audio Generation (v1.5):**
```bash
# Fast 8-step inference with Whisper audio encoder
torchrun --nproc_per_node=2 run_demo_avatar_single_audio_to_video.py \
  --context_parallel_size=2 \
  --checkpoint_dir=./weights/LongCat-Video-Avatar-1.5 \
  --stage_1=ai2v \
  --input_json=assets/avatar/single_example_1.json
```

**Multi-Audio Generation:**
```bash
# Audio-Image-to-Video (Multi-Character)
torchrun --nproc_per_node=2 run_demo_avatar_multi_audio_to_video.py \
  --context_parallel_size=2 \
  --checkpoint_dir=./weights/LongCat-Video-Avatar \
  --input_json=assets/avatar/multi_example_1.json \
  --num_segments=5
```

**Sources:** [README.md:163-185]()

---

## Key Parameters

LongCat-Video-Avatar introduces several specialized parameters for controlling audio-visual synchronization and animation quality:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `--stage_1` | `str` | Required | Generation mode: `at2v` or `ai2v` [README.md:163-185]() |
| `--audio_cfg` | `float` | 3.0-5.0 | Audio CFG scale for lip sync strength [README.md:156-161]() |
| `--ref_img_index` | `int` | 10 | Reference frame index for temporal consistency [README.md:156-161]() |
| `--mask_frame_range` | `int` | 3 | Frame masking range to mitigate repeated actions [README.md:156-161]() |
| `--audio_type` | `str` | `para` | Multi-audio mode: `para` (merge) or `add` (concatenate) [README.md:156-161]() |

For detailed parameter documentation and usage guidelines, see [Avatar Configuration & Parameters](#5.4).

---

## Model Weights and Checkpoints

LongCat-Video-Avatar is distributed as separate model checkpoints:

| Model | Audio Encoder | Features |
|-------|---------------|----------|
| **Avatar v1.0** | Wav2Vec2 | Single/Multi-character support [README.md:99]() |
| **Avatar v1.5** | Whisper-Large-v3 | 8-step distillation, high stability [README.md:100]() |

**Download Command (v1.5):**
```bash
huggingface-cli download meituan-longcat/LongCat-Video-Avatar-1.5 \
  --local-dir ./weights/LongCat-Video-Avatar-1.5
```

**Sources:** [README.md:49-51](), [README.md:93-103]()

---

## Integration with Base Pipeline

LongCat-Video-Avatar seamlessly integrates with the base system's optimization features:

- **Context Parallelism**: Supports `--context_parallel_size` for multi-GPU spatial distribution [README.md:163-185]().
- **Efficiency**: Utilizes **Block Sparse Attention (BSA)** for high-resolution processing [README.md:37-38]().
- **Long Video**: Natively pretrained on **Video-Continuation** tasks to prevent color drifting in long sequences [README.md:35-36]().

For distributed processing details, see [Context Parallelism](#7.1). For optimization techniques, see [Performance & Optimization](#9).

---

# Page: Avatar System Overview

# Avatar System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/avatar/longcat_video_dit_avatar.py
- longcat_video/pipeline_longcat_video_avatar.py

</details>



## Purpose and Scope

This page provides a technical overview of the **LongCat-Video-Avatar** system architecture, explaining how it extends the base LongCat-Video pipeline to support audio-driven character animation. This document covers the system's core design principles, component relationships, and integration points with the base video generation framework.

The Avatar system is implemented primarily through the `LongCatVideoAvatarPipeline` [longcat_video/pipeline_longcat_video_avatar.py:105-112]() and the specialized `LongCatVideoAvatarTransformer3DModel` [longcat_video/modules/avatar/longcat_video_dit_avatar.py:241-255]().

---

## System Architecture

LongCat-Video-Avatar is a **specialized extension** of the base LongCat-Video system. It inherits the same 13.6B parameter 3D Transformer architecture and unified pipeline design, adding audio conditioning capabilities on top of the existing text and visual conditioning mechanisms.

### Extension Strategy

```mermaid
graph TB
    subgraph "Base System - LongCat-Video"
        BASE_PIPE["LongCatVideoPipeline"]
        BASE_T2V["generate_t2v()"]
        BASE_I2V["generate_i2v()"]
        
        BASE_PIPE --> BASE_T2V
        BASE_PIPE --> BASE_I2V
    end
    
    subgraph "Avatar Extension"
        AVATAR_PIPE["LongCatVideoAvatarPipeline"]
        AUDIO_PROJ["AudioProjModel"]
        AVATAR_DIT["LongCatVideoAvatarTransformer3DModel"]
        
        AVATAR_PIPE --> AVATAR_DIT
        AVATAR_PIPE --> AUDIO_PROJ
    end
    
    subgraph "Audio-Conditioned Methods"
        AT2V["generate_at2v()"]
        AI2V["generate_ai2v()"]
    end
    
    AVATAR_PIPE -.inherits_logic.-> BASE_PIPE
    AVATAR_DIT -.replaces.-> BASE_DIT["LongCatVideoTransformer3DModel"]
    
    AVATAR_PIPE --> AT2V
    AVATAR_PIPE --> AI2V
    
    AT2V -.specializes.-> BASE_T2V
    AI2V -.specializes.-> BASE_I2V
```

**Diagram 1: Avatar Extension Architecture**

The Avatar system operates by:
1. Replacing the standard Transformer with `LongCatVideoAvatarTransformer3DModel` [longcat_video/modules/avatar/longcat_video_dit_avatar.py:241-255]().
2. Utilizing a dedicated `AudioProjModel` [longcat_video/modules/avatar/blocks.py:10-12]() to process audio features.
3. Implementing specialized generation methods like `generate_at2v` [longcat_video/pipeline_longcat_video_avatar.py:461-465]() and `generate_ai2v` [longcat_video/pipeline_longcat_video_avatar.py:656-660]().

**Sources:** [longcat_video/pipeline_longcat_video_avatar.py:105-129](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:241-255]()

---

## Core Components and Extensions

### Avatar DiT Architecture

The `LongCatVideoAvatarTransformer3DModel` extends the base DiT by incorporating `LongCatAvatarSingleStreamBlock` [longcat_video/modules/avatar/longcat_video_dit_avatar.py:24-42](). These blocks contain specialized attention mechanisms for audio.

#### Audio-Aware Attention Blocks

Unlike the standard transformer blocks, the Avatar blocks include:
- **Audio Modulation**: `audio_adaLN_modulation` [longcat_video/modules/avatar/longcat_video_dit_avatar.py:52-55]() which computes shift, scale, and gate parameters specifically for audio features.
- **Single Stream Attention**: `audio_cross_attn` [longcat_video/modules/avatar/longcat_video_dit_avatar.py:82-94]() (an instance of `SingleStreamAttention`) which integrates audio hidden states into the video latent representation.

```mermaid
graph LR
    subgraph "LongCatAvatarSingleStreamBlock"
        X["Video Latents (x)"]
        AUDIO["Audio Hidden States"]
        
        ADALN["adaLN_modulation"]
        AUDIO_ADALN["audio_adaLN_modulation"]
        
        SELF_ATTN["Attention (Self)"]
        TEXT_CRS["MultiHeadCrossAttention (Text)"]
        AUDIO_CRS["SingleStreamAttention (Audio)"]
        
        X --> ADALN
        X --> SELF_ATTN
        SELF_ATTN --> TEXT_CRS
        TEXT_CRS --> AUDIO_CRS
        AUDIO --> AUDIO_CRS
        AUDIO_ADALN --> AUDIO_CRS
    end
```

**Diagram 2: Avatar Block Data Flow**

**Sources:** [longcat_video/modules/avatar/longcat_video_dit_avatar.py:24-96](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:161-180]()

### Audio Processing Components

The pipeline handles audio through several steps:
1. **Feature Extraction**: Raw audio is processed into features (e.g., mel-spectrograms).
2. **Encoding**: The `audio_encoder` converts these features into hidden states [longcat_video/pipeline_longcat_video_avatar.py:140-141]().
3. **Projection**: Inside the DiT's forward pass, the `audio_proj` (`AudioProjModel`) maps these features to the model's hidden dimension [longcat_video/modules/avatar/longcat_video_dit_avatar.py:530-531]().

**Sources:** [longcat_video/pipeline_longcat_video_avatar.py:140-142](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:530-531]()

---

## Generation Modes

The Avatar system supports primary generation modes via the `LongCatVideoAvatarPipeline`:

### Mode Implementation

| Mode | Pipeline Method | Implementation Detail |
|------|-------------|-------------------|
| **Audio-Text-to-Video (AT2V)** | `generate_at2v` | Generates video from text prompt and audio file [longcat_video/pipeline_longcat_video_avatar.py:461-465](). |
| **Audio-Image-to-Video (AI2V)** | `generate_ai2v` | Uses a reference image as the starting point for audio-driven animation [longcat_video/pipeline_longcat_video_avatar.py:656-660](). |
| **Video Continuation (VC)** | `generate_vc` | Extends existing avatar videos while maintaining audio sync [longcat_video/pipeline_longcat_video_avatar.py:864-868](). |

### Generation Pipeline Flow

The generation process involves a loop where the DiT predicts noise residuals at each timestep. In the Avatar pipeline, the `audio_hidden_states` are passed into the DiT's forward method [longcat_video/pipeline_longcat_video_avatar.py:380-394]().

```mermaid
graph TD
    START["Start Inference"] --> PREP["Prepare Latents & Audio"]
    PREP --> LOOP["Diffusion Loop (T steps)"]
    
    subgraph "DiT Forward Pass"
        LOOP --> DIT_IN["Input: x_t, t, text_embeds, audio_embeds"]
        DIT_IN --> PROJ["audio_proj(audio_embeds)"]
        PROJ --> BLOCKS["Avatar Transformer Blocks"]
        BLOCKS --> DIT_OUT["Output: noise_pred"]
    end
    
    DIT_OUT --> SCHED["Scheduler Step"]
    SCHED --> LOOP
    LOOP --> VAE_DEC["VAE Decode"]
    VAE_DEC --> END["Final Avatar Video"]
```

**Diagram 3: Avatar Inference Pipeline**

**Sources:** [longcat_video/pipeline_longcat_video_avatar.py:361-405](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:520-560]()

---

## Key Control Parameters

The Avatar system introduces specialized parameters to manage multi-modal synchronization and temporal consistency:

### Specialized Parameters

- **`audio_cfg`**: Used during the sampling loop to control the influence of the audio conditioning [longcat_video/pipeline_longcat_video_avatar.py:383-394]().
- **`ref_img_index`**: Specifies which frame index in the latent sequence should act as the reference for character appearance [longcat_video/modules/avatar/longcat_video_dit_avatar.py:112]().
- **`mask_frame_range`**: Defines a range of frames to be masked during attention to prevent motion artifacts or repetition [longcat_video/modules/avatar/longcat_video_dit_avatar.py:113]().
- **`human_num`**: Used in multi-audio scenarios to identify which character the audio stream belongs to [longcat_video/modules/avatar/longcat_video_dit_avatar.py:115]().

**Sources:** [longcat_video/pipeline_longcat_video_avatar.py:383-394](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:110-116]()

---

## Integration with Base Pipeline

The Avatar extension maintains deep integration with the core LongCat-Video infrastructure:

- **VAE**: Uses the same `AutoencoderKLWan` for encoding images/videos and decoding latents [longcat_video/pipeline_longcat_video_avatar.py:118]().
- **Text Encoder**: Uses `UMT5EncoderModel` for processing text prompts [longcat_video/pipeline_longcat_video_avatar.py:117]().
- **Context Parallelism**: Fully supports distributed inference via `context_parallel_util` [longcat_video/pipeline_longcat_video_avatar.py:20](), allowing the Avatar DiT to split computation across GPUs [longcat_video/modules/avatar/longcat_video_dit_avatar.py:16]().
- **Memory Management**: Includes `torch_gc` for clearing CUDA cache during intensive generation tasks [longcat_video/pipeline_longcat_video_avatar.py:34-36]().

**Sources:** [longcat_video/pipeline_longcat_video_avatar.py:114-129](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:1-22]()

---

# Page: Audio-Driven Animation

# Audio-Driven Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/audio_process/__init__.py
- longcat_video/audio_process/wav2vec2.py
- longcat_video/pipeline_longcat_video_avatar.py
- run_demo_avatar_single_audio_to_video.py

</details>



## Purpose and Scope

This page documents the audio-driven animation capabilities of the LongCat-Video-Avatar extension, specifically focusing on the two core generation modes: **Audio-Text-to-Video (AT2V)** and **Audio-Image-to-Video (AI2V)**. It explains how audio signals condition video generation to produce synchronized lip movements and natural character animations, including the critical **Audio CFG parameter** that controls synchronization strength.

The implementation is centered around the `LongCatVideoAvatarPipeline` [[longcat_video/pipeline_longcat_video_avatar.py:105-112]](), which orchestrates the interaction between the `LongCatVideoAvatarTransformer3DModel` [[longcat_video/modules/avatar/longcat_video_dit_avatar.py:19-19]]() and various audio encoders.

---

## Generation Modes

The Avatar system provides two primary audio-driven generation modes that differ in their visual conditioning approach:

| Mode | Description | Required Inputs | Use Case |
|------|-------------|-----------------|----------|
| **Audio-Text-to-Video (AT2V)** | Generates character video from audio and text prompt | Audio file, text prompt | Creating animated characters from scratch with audio-synchronized speech |
| **Audio-Image-to-Video (AI2V)** | Generates character video from audio, image, and text | Audio file, reference image, text prompt | Animating existing character portraits with audio-synchronized speech |

Both modes leverage the same underlying diffusion architecture but differ in initial conditioning: AT2V relies solely on text descriptions to define character appearance, while AI2V uses a reference image to establish visual identity and appearance consistency.

**Sources:** [[longcat_video/pipeline_longcat_video_avatar.py:105-148]](), [[run_demo_avatar_single_audio_to_video.py:54-95]]()

---

## Audio-Text-to-Video (AT2V) Mode

### Overview

AT2V mode generates character videos conditioned on audio input and text descriptions without requiring a reference image. The system creates both character appearance and lip-synchronized motion from the provided audio and textual description.

### Input Specification

AT2V mode is invoked by setting `--stage_1=at2v` in the demo script [[run_demo_avatar_single_audio_to_video.py:60-60]](). The input JSON structure defines the prompt and audio source:

```json
{
    "prompt": "A western man stands on stage... the singer is speaking...",
    "cond_audio": {
        "person1": "assets/avatar/single/man.mp3"
    }
}
```

The `prompt` field should include clear verbal-action cues (e.g., "speaking", "talking", "singing") to achieve more natural lip movements.

### Execution Command

```bash
torchrun --nproc_per_node=2 run_demo_avatar_single_audio_to_video.py \
    --context_parallel_size=2 \
    --checkpoint_dir=./weights/LongCat-Video-Avatar \
    --stage_1=at2v \
    --input_json=assets/avatar/single_example_1.json
```

**Sources:** [[run_demo_avatar_single_audio_to_video.py:54-137]]()

---

## Audio-Image-to-Video (AI2V) Mode

### Overview

AI2V mode generates character videos conditioned on audio input, a reference image, and text descriptions. This mode ensures visual consistency with the provided character portrait while generating audio-synchronized lip movements and expressions.

### Input Specification

AI2V mode is invoked by setting `--stage_1=ai2v` [[run_demo_avatar_single_audio_to_video.py:60-60]](). The input JSON extends AT2V format with the `cond_image` field. The system preserves facial identity and styling from this reference while animating lip movements to match the audio.

### Execution Command

```bash
torchrun --nproc_per_node=2 run_demo_avatar_single_audio_to_video.py \
    --context_parallel_size=2 \
    --checkpoint_dir=./weights/LongCat-Video-Avatar \
    --stage_1=ai2v \
    --input_json=assets/avatar/single_example_1.json
```

**Sources:** [[run_demo_avatar_single_audio_to_video.py:54-137]]()

---

## AT2V vs AI2V Generation Pipeline

The following diagram illustrates the distinct conditioning pathways for AT2V and AI2V modes as implemented in the pipeline:

```mermaid
graph TB
    subgraph "AT2V Pipeline"
        AT2V_AUDIO["Audio Input<br/>(person1.mp3)"]
        AT2V_PROMPT["Text Prompt<br/>(character description)"]
        AT2V_AUDIO --> AT2V_PROC["Audio Processing<br/>run_demo_avatar_single_audio_to_video.py"]
        AT2V_PROMPT --> AT2V_PROC
        AT2V_PROC --> AT2V_COND["Audio + Text Conditioning"]
        AT2V_COND --> AT2V_GEN["generate_at2v()<br/>LongCatVideoAvatarPipeline"]
        AT2V_GEN --> AT2V_OUT["Video Output<br/>480p, 93 frames"]
    end
    
    subgraph "AI2V Pipeline"
        AI2V_AUDIO["Audio Input<br/>(person1.mp3)"]
        AI2V_IMAGE["Reference Image<br/>(cond_image)"]
        AI2V_PROMPT["Text Prompt<br/>(character description)"]
        AI2V_AUDIO --> AI2V_PROC["Audio Processing<br/>run_demo_avatar_single_audio_to_video.py"]
        AI2V_IMAGE --> AI2V_PROC
        AI2V_PROMPT --> AI2V_PROC
        AI2V_PROC --> AI2V_COND["Audio + Image + Text Conditioning"]
        AI2V_COND --> AI2V_GEN["generate_ai2v()<br/>LongCatVideoAvatarPipeline"]
        AI2V_GEN --> AI2V_OUT["Video Output<br/>480p, 93 frames"]
    end
    
    AT2V_OUT --> CONT{Video Continuation?}
    AI2V_OUT --> CONT
    CONT -->|"--num_segments > 1"| VC["generate_vc()<br/>Extend video"]
    CONT -->|"No"| FINAL["Final Output"]
    VC --> FINAL
```

**Sources:** [[run_demo_avatar_single_audio_to_video.py:54-137]](), [[longcat_video/pipeline_longcat_video_avatar.py:105-148]]()

---

## Audio CFG Parameter

### Purpose

The **Audio CFG (Classifier-Free Guidance)** parameter controls the strength of audio conditioning on video generation, directly affecting lip synchronization accuracy. Higher Audio CFG values increase the model's adherence to audio input, producing more precise mouth movements that match speech phonemes.

### Optimal Range

The parameter is passed as `audio_guidance_scale` [[run_demo_avatar_single_audio_to_video.py:63-63]]().

- **Lower values (< 3)**: Weaker audio conditioning, may result in less accurate lip sync but more natural overall motion.
- **Optimal range (3-5)**: Balanced trade-off between synchronization accuracy and motion naturalness.
- **Higher values (> 5)**: Stronger audio conditioning, improved lip sync precision but potential reduction in motion fluidity.

In `avatar-v1.5`, if using distillation LoRA, the `audio_guidance_scale` is typically set to 1.0 [[run_demo_avatar_single_audio_to_video.py:74-74]]().

---

## Audio Conditioning Flow

The system supports multiple audio backends depending on the `model_type`:
1. **avatar-v1.0**: Uses `chinese-wav2vec2-base` [[run_demo_avatar_single_audio_to_video.py:141-141]]() wrapped in `Wav2Vec2ModelWrapper` [[longcat_video/audio_process/wav2vec2.py:37-37]]().
2. **avatar-v1.5**: Uses `whisper-large-v3` [[run_demo_avatar_single_audio_to_video.py:143-143]]() via `WhisperModel` [[longcat_video/audio_process/__init__.py:10-10]]().

```mermaid
graph TD
    AUDIO_FILE["Audio File<br/>(person1.mp3)"]
    AUDIO_FILE --> LOAD["librosa.load()"]
    LOAD --> FEAT_EXT["Audio Feature Extractor<br/>get_audio_feature_extractor()"]
    FEAT_EXT --> AUDIO_ENC["Audio Encoder<br/>get_audio_encoder()"]
    
    AUDIO_ENC --> AUDIO_EMB["Audio Embeddings<br/>(temporal features)"]
    
    TEXT["Text Prompt"]
    TEXT --> TEXT_ENC["UMT5 Text Encoder"]
    TEXT_ENC --> TEXT_EMB["Text Embeddings"]
    
    AUDIO_EMB --> CROSS_ATTN["Cross-Attention<br/>LongCatVideoAvatarTransformer3DModel"]
    TEXT_EMB --> CROSS_ATTN
    
    subgraph "CFG Application"
        CROSS_ATTN --> CFG_COMBINE["CFG Formula:<br/>uncond + audio_cfg * (cond - uncond)"]
        AUDIO_CFG_PARAM["audio_guidance_scale"] --> CFG_COMBINE
    end
    
    CFG_COMBINE --> DENOISE["Denoising Step"]
```

**Sources:** [[longcat_video/audio_process/__init__.py:4-19]](), [[run_demo_avatar_single_audio_to_video.py:140-145]]()

---

## Integration with Video Continuation

Audio-driven animation can be extended beyond the initial frames using video continuation. This is controlled by the `num_segments` argument [[run_demo_avatar_single_audio_to_video.py:65-65]]().

### Continuation Parameters

- `--num_segments`: Number of continuation segments (default: 1, no continuation) [[run_demo_avatar_single_audio_to_video.py:65-65]]().
- `--ref_img_index`: Reference frame index for temporal consistency [[longcat_video/pipeline_longcat_video_avatar.py:184-184]]().
- `--mask_frame_range`: Range for masking to mitigate repeated actions.

The pipeline uses `vae_scale_factor_temporal` (default 4) and `vae_scale_factor_spatial` (default 8) to handle latent space transitions during continuation [[longcat_video/pipeline_longcat_video_avatar.py:132-133]]().

---

## Demo Script Architecture

The primary entry point for single-audio avatar generation is `run_demo_avatar_single_audio_to_video.py`. It initializes the environment and selects the DiT model based on `use_int8` and `use_distill` flags [[run_demo_avatar_single_audio_to_video.py:126-135]]().

```mermaid
graph TB
    SCRIPT["run_demo_avatar_single_audio_to_video.py"]
    SCRIPT --> ARGS["Parse Arguments"]
    
    ARGS --> INIT_DIST["dist.init_process_group()"]
    INIT_DIST --> INIT_CP["init_context_parallel()"]
    
    INIT_CP --> LOAD_MODELS["Load Components:<br/>Tokenizer, Text Encoder, VAE,<br/>Scheduler, DiT (Avatar)"]
    
    LOAD_MODELS --> AUDIO_INIT["Init Audio Components:<br/>Vocal Separator (Kim_Vocal_2)<br/>Audio Encoder (Wav2Vec2/Whisper)"]
    
    AUDIO_INIT --> PIPELINE["LongCatVideoAvatarPipeline"]
```

**Sources:** [[run_demo_avatar_single_audio_to_video.py:97-154]](), [[longcat_video/audio_process/__init__.py:1-19]]()

---

## Resolution Options

Avatar generation supports two resolution configurations via the `resolution` argument [[run_demo_avatar_single_audio_to_video.py:64-64]]():

### 480p Mode
- **Dimensions**: 480 x 832 [[run_demo_avatar_single_audio_to_video.py:86-86]]().
- **Use case**: Faster generation, lower memory footprint.

### 720p Mode
- **Dimensions**: 768 x 1280 [[run_demo_avatar_single_audio_to_video.py:88-88]]().
- **Use case**: Higher quality output for production use.

The `VideoProcessor` handles scaling and resizing with a `vae_scale_factor` [[longcat_video/pipeline_longcat_video_avatar.py:134-135]]().

**Sources:** [[run_demo_avatar_single_audio_to_video.py:85-89]](), [[longcat_video/pipeline_longcat_video_avatar.py:132-135]]()

---

# Page: Single vs Multi-Audio Modes

# Single vs Multi-Audio Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/avatar/multi_example_1.json
- assets/avatar/multi_example_2.json
- run_demo_avatar_multi_audio_to_video.py
- run_demo_avatar_single_audio_to_video.py

</details>



## Purpose and Scope

This page documents the audio input processing modes in the LongCat-Video-Avatar system. It explains the distinction between single-audio and multi-audio generation, the two multi-audio processing strategies (merge and concatenation), and the technical implementation of audio preparation for multi-character scenarios.

For general Avatar system architecture, see [Avatar System Overview](). For specific parameters like `ref_img_index` and `mask_frame_range`, see [Avatar Configuration & Parameters]().

---

## Overview of Audio Modes

LongCat-Video-Avatar supports two fundamental audio input configurations managed by distinct demo scripts:

| Mode | Audio Streams | Use Case | Demo Script |
|------|---------------|----------|-------------|
| **Single-Audio** | 1 audio file | Single character animation | `run_demo_avatar_single_audio_to_video.py` |
| **Multi-Audio** | 2 audio files | Multi-character scenarios | `run_demo_avatar_multi_audio_to_video.py` |

The multi-audio mode provides two distinct processing strategies controlled by the `audio_type` parameter in the input JSON:
- **Merge mode** (`audio_type='para'`): Simultaneous speech from multiple characters.
- **Concatenation mode** (`audio_type='add'`): Sequential speech where characters take turns.

**Sources:** [run_demo_avatar_single_audio_to_video.py:95](), [run_demo_avatar_multi_audio_to_video.py:76-86](), [run_demo_avatar_multi_audio_to_video.py:152-154]()

---

## Audio Preparation Logic

The core difference in multi-audio modes lies in the `audio_prepare_multi` function. This function handles loading, alignment, and combining of two audio streams (`person1` and `person2`).

### Technical Implementation

```mermaid
graph TD
    subgraph "audio_prepare_multi Function"
        START["Input: left_path, right_path, audio_type"]
        LOAD["librosa.load()<br/>Sample Rate: 16000Hz"]
        EMPTY_CHECK{"Any stream empty?"}
        ZERO_PAD["Fill missing stream with zeros<br/>np.zeros_like()"]
        
        TYPE_SWITCH{"audio_type?"}
        
        subgraph "Concatenation Mode (add)"
            CONCAT_L["left = [left, zeros_right]"]
            CONCAT_R["right = [zeros_left, right]"]
            CONCAT_RAW["raw = [raw_left, zeros] + [zeros, raw_right]"]
        end
        
        subgraph "Merge Mode (para)"
            PARA_L["left = left"]
            PARA_R["right = right"]
            PARA_RAW["raw = raw_left + raw_right"]
        end
        
        DUR_MATCH["Final Padding<br/>np.append(0) to match generate_duration"]
        RETURN["Return left_ext, right_ext, merge_raw"]
    end

    START --> LOAD
    LOAD --> EMPTY_CHECK
    EMPTY_CHECK -->|"Yes"| ZERO_PAD
    EMPTY_CHECK -->|"No"| TYPE_SWITCH
    ZERO_PAD --> TYPE_SWITCH
    
    TYPE_SWITCH -->|"add"| CONCAT_L
    CONCAT_L --> CONCAT_R
    CONCAT_R --> CONCAT_RAW
    CONCAT_RAW --> DUR_MATCH
    
    TYPE_SWITCH -->|"para"| PARA_L
    PARA_L --> PARA_R
    PARA_R --> PARA_RAW
    PARA_RAW --> DUR_MATCH
    
    DUR_MATCH --> RETURN

    style TYPE_SWITCH stroke-width:2px
```

**Implementation Details:**
- **Vocal Extraction:** Both modes utilize `extract_vocal_from_speech` which uses the `audio_separator` (specifically `Kim_Vocal_2.onnx`) to isolate clean vocals before conditioning [run_demo_avatar_multi_audio_to_video.py:43-56](), [run_demo_avatar_multi_audio_to_video.py:171-177]().
- **Sample Rate:** Audio is normalized to 16,000 Hz [run_demo_avatar_multi_audio_to_video.py:58-61]().
- **Duration Alignment:** The system calculates `added_sample_nums` based on the requested `generate_duration` and appends silent samples to ensure the audio matches the video length [run_demo_avatar_multi_audio_to_video.py:91-96]().

**Sources:** [run_demo_avatar_multi_audio_to_video.py:58-97](), [run_demo_avatar_multi_audio_to_video.py:171-177]()

---

## Multi-Audio: Merge Mode (`audio_type='para'`)

### Technical Requirements
In Merge mode, the two audio streams are treated as parallel tracks. The system performs an element-wise addition of the raw speech arrays to create the final audio track for the video [run_demo_avatar_multi_audio_to_video.py:81-84]().

**Critical Constraint:** While the code asserts `len(left_speech_array_ext) == len(right_speech_array_ext)` [run_demo_avatar_multi_audio_to_video.py:88](), the `para` mode is primarily used when both characters speak simultaneously throughout the segment.

### Example Configuration
```json
{
    "prompt": "...two people stand facing each other... speaking clearly into a large condenser microphone...",
    "cond_audio": {
        "person1": "assets/avatar/multi/sing_man.WAV",
        "person2": "assets/avatar/multi/sing_woman.WAV"
    },
    "audio_type": "para"
}
```
**Sources:** [assets/avatar/multi_example_1.json:1-9](), [run_demo_avatar_multi_audio_to_video.py:81-84]()

---

## Multi-Audio: Concatenation Mode (`audio_type='add'`)

### Technical Requirements
Concatenation mode chains the audio sequences. It creates extended arrays where `person1` occupies the first half (with `person2` silent) and `person2` occupies the second half (with `person1` silent) [run_demo_avatar_multi_audio_to_video.py:77-80]().

- **Speaking Order:** `person1` always speaks first, followed by `person2`.
- **Automatic Padding:** The system uses `np.concatenate` with `np.zeros_like` to ensure that while one person is speaking, the other's audio conditioning signal is silent [run_demo_avatar_multi_audio_to_video.py:77-78]().

### Example Configuration with Bounding Boxes
For multi-character sequential speech, it is recommended to provide `bbox` coordinates to help the model spatially localize the audio conditioning.

```json
{
    "audio_type": "add",
    "cond_audio": {
        "person1": "assets/avatar/multi/introduce_woman.mp3",
        "person2": "assets/avatar/multi/introduce_man.mp3"
    },
    "bbox": {
        "person1": [100, 80, 800, 640],
        "person2": [50, 720, 820, 1300]
    }
}
```
**Sources:** [assets/avatar/multi_example_2.json:1-13](), [run_demo_avatar_multi_audio_to_video.py:76-80]()

---

## Data Flow: From Audio to DiT

The following diagram illustrates how processed audio features reach the `LongCatVideoAvatarTransformer3DModel`.

```mermaid
graph LR
    subgraph "Audio Processing Pipeline"
        RAW["Raw Audio Files"]
        PREP["audio_prepare_multi()"]
        ENC["Audio Encoder<br/>(Whisper or Wav2Vec2)"]
    end

    subgraph "Pipeline Orchestration"
        PIPE["LongCatVideoAvatarPipeline"]
        FEAT["Audio Features"]
    end

    subgraph "Model Space"
        DIT["LongCatVideoAvatarTransformer3DModel"]
        CROSS_ATTN["MultiHeadCrossAttention"]
    end

    RAW --> PREP
    PREP --> ENC
    ENC --> PIPE
    PIPE --> FEAT
    FEAT --> DIT
    DIT --> CROSS_ATTN
    
    style ENC fill:#f9f9f9
    style DIT stroke-width:2px
```

**Implementation Details:**
- **Model Versions:** `avatar-v1.0` uses `chinese-wav2vec2-base`, while `avatar-v1.5` uses `whisper-large-v3` [run_demo_avatar_single_audio_to_video.py:140-145]().
- **Quantization:** For `avatar-v1.5`, the DiT can be loaded in INT8 mode using `load_quantized_dit` to save VRAM [run_demo_avatar_single_audio_to_video.py:126-128]().
- **Conditioning:** The pipeline passes the extracted audio features to the DiT, which integrates them via cross-attention layers to drive lip movement and facial expression.

**Sources:** [run_demo_avatar_single_audio_to_video.py:116-137](), [run_demo_avatar_single_audio_to_video.py:140-145](), [run_demo_avatar_multi_audio_to_video.py:21-22]()

---

## Multi-Character Scenarios and Bounding Boxes

In multi-character setups, the `bbox` parameter is critical for spatial grounding.
- **Coordinate System:** Bounding boxes are defined as `[y_min, x_min, y_max, x_max]` [run_demo_avatar_multi_audio_to_video.py:146-147]().
- **Background Characters:** The system can also handle "other" people in the scene using the `others` key in the `bbox` dictionary, which can trigger `use_background_silent_audio` to ensure background characters do not mimic the foreground speech [run_demo_avatar_multi_audio_to_video.py:150-151]().

**Sources:** [run_demo_avatar_multi_audio_to_video.py:143-151](), [assets/avatar/multi_example_2.json:9-12]()

---

# Page: Avatar Configuration & Parameters

# Avatar Configuration & Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/avatar/single_example_1.json
- longcat_video/pipeline_longcat_video_avatar.py
- run_demo_avatar_multi_audio_to_video.py

</details>



**Purpose and Scope**: This page documents the configuration parameters specific to LongCat-Video-Avatar for controlling audio-driven character animation. These parameters control generation modes, audio processing, temporal consistency, spatial regions, and output quality. For the overall Avatar system architecture, see [Avatar System Overview](#5.1). For audio processing strategies, see [Single vs Multi-Audio Modes](#5.3). For generation method details, see [Audio-Driven Animation](#5.2).

---

## Parameter Overview

Avatar generation is controlled through command-line arguments and JSON input files. The system provides fine-grained control over lip synchronization, temporal consistency, spatial regions for multi-person scenarios, and output quality.

### Parameter Categories

```mermaid
graph TB
    subgraph "Input Sources"
        CLI["Command-Line Arguments<br/>--model_type, --num_segments, etc."]
        JSON["JSON Input File<br/>--input_json"]
    end
    
    subgraph "Parameter Categories"
        MODE["Generation Mode<br/>model_type, use_distill"]
        AUDIO["Audio Configuration<br/>audio_guidance_scale, audio_type"]
        TEMPORAL["Temporal Control<br/>ref_img_index, mask_frame_range"]
        SPATIAL["Spatial Control<br/>bbox coordinates"]
        QUALITY["Quality Settings<br/>resolution, save_fps"]
    end
    
    subgraph "Pipeline Processing"
        PARSE["run_demo_avatar_multi_audio_to_video.py<br/>generate(args)"]
        PIPE["LongCatVideoAvatarPipeline<br/>generate_at2v/generate_ai2v"]
    end
    
    CLI --> PARSE
    JSON --> PARSE
    PARSE --> MODE
    PARSE --> AUDIO
    PARSE --> TEMPORAL
    PARSE --> SPATIAL
    PARSE --> QUALITY
    
    MODE --> PIPE
    AUDIO --> PIPE
    TEMPORAL --> PIPE
    SPATIAL --> PIPE
    QUALITY --> PIPE
```

**Sources**: [run_demo_avatar_multi_audio_to_video.py:100-115](), [longcat_video/pipeline_longcat_video_avatar.py:105-148]()

---

## Generation Mode Parameters

These parameters control which model architecture is used and how many segments are produced.

| Parameter | Type | Values | Default | Description |
|-----------|------|--------|---------|-------------|
| `--model_type` | string | `avatar-v1.0`, `avatar-v1.5` | `avatar-v1.0` | Selects model architecture and default sampling steps [longcat_video/pipeline_longcat_video_avatar.py:143-147]() |
| `--use_distill` | bool | `True`, `False` | `False` | Enables distilled sampling (8 steps for v1.5) [run_demo_avatar_multi_audio_to_video.py:116-120]() |
| `--num_segments` | int | ≥1 | 1 | Number of video segments to generate via continuation [run_demo_avatar_multi_audio_to_video.py:110]() |

### Stage 1 Generation Mode

The `LongCatVideoAvatarPipeline` supports two primary entry points for the initial segment:

*   **Audio-Text-to-Video (AT2V)**: Generates video from audio and text prompt without requiring an input image. [longcat_video/pipeline_longcat_video_avatar.py:184-185]()
*   **Audio-Image-to-Video (AI2V)**: Generates video from audio, text prompt, and a conditioning image. [longcat_video/pipeline_longcat_video_avatar.py:284-285]()

### Multi-Segment Generation

When `num_segments > 1`, the system performs video continuation to extend the initial generation. Each segment uses the previous segment's ending frames as conditioning. The pipeline manages this via `generate_vc` or sequential calls to `generate_ai2v` with latents from the previous step.

**Sources**: [run_demo_avatar_multi_audio_to_video.py:110-120](), [longcat_video/pipeline_longcat_video_avatar.py:145-147]()

---

## Audio Configuration Parameters

### Audio Guidance Scale

The `audio_guidance_scale` (often referred to as Audio CFG) controls the strength of audio conditioning, particularly affecting lip synchronization accuracy.

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `audio_guidance_scale` | float | 1.0-10.0 | 3.0 | Audio conditioning strength for lip sync [run_demo_avatar_multi_audio_to_video.py:108]() |

**Usage Guidelines**:
- **1.0**: Standard guidance, used by default in distilled v1.5 models [run_demo_avatar_multi_audio_to_video.py:119]().
- **3.0-5.0**: Optimal range for v1.0 models to ensure natural lip movements with accurate synchronization.
- **> 5.0**: Stronger audio influence, improves synchronization but may reduce naturalness.

### Audio Type for Multi-Audio Scenarios

For multi-person generation with dual audio streams, the `audio_type` parameter in the JSON config controls how audio inputs are combined.

| Value | Mode | Requirements | Behavior |
|-------|------|--------------|----------|
| `para` | Merge (Parallel) | Equal-length audio clips | Element-wise sum of audio streams [run_demo_avatar_multi_audio_to_video.py:81-84]() |
| `add` | Concatenation (Sequential) | Any length audio clips | Sequential concatenation: person1 first, then person2 with silence padding [run_demo_avatar_multi_audio_to_video.py:76-80]() |

**Sources**: [run_demo_avatar_multi_audio_to_video.py:58-86](), [run_demo_avatar_multi_audio_to_video.py:152-155]()

---

## Temporal Control Parameters

These parameters control temporal consistency and help mitigate repeated actions across frames.

### Reference Image Index

The `ref_img_index` specifies which frame's features are used as a global reference during the attention mechanism to maintain character consistency.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ref_img_index` | int | 10 | Frame index used as reference for temporal consistency. |

**Behavior**:
- **Standard (0-24)**: High consistency. The model references stable early frames.
- **Out-of-range (<0 or >24)**: Helps reduce repeated actions by forcing the model to reference less stable frames or "forget" the fixed pose.

### Mask Frame Range

The `mask_frame_range` controls the extent of frame masking to mitigate action repetition during video continuation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mask_frame_range` | int | 3 | Number of frames to mask for reducing repetition. |

**Trade-off Logic**:
- **Small values (1-3)**: Smoother transitions, higher repetition risk.
- **Large values (>5)**: Less repetition, higher risk of visual artifacts or jumps.

---

## Spatial Control Parameters

For multi-person scenarios, bounding boxes define spatial regions for each character to ensure proper audio-visual alignment.

### Bounding Box Configuration

Bounding boxes are specified in the JSON input file using `[y_min, x_min, y_max, x_max]` coordinates.

```mermaid
graph TD
    subgraph "JSON Parsing Logic"
        JSON_IN["input_data['bbox']"]
        P1_B["person1_bbox"]
        P2_B["person2_bbox"]
        OTH_B["other_person_bbox"]
    end
    
    subgraph "Audio Processing (run_demo_avatar_multi_audio_to_video.py)"
        AUDIO_PREP["audio_prepare_multi()"]
        SILENCE["use_background_silent_audio"]
    end
    
    JSON_IN --> P1_B
    JSON_IN --> P2_B
    JSON_IN --> OTH_B
    
    OTH_B --> SILENCE
    P1_B --> AUDIO_PREP
    P2_B --> AUDIO_PREP
```

**JSON Format**:
```json
{
    "bbox": {
        "person1": [100, 80, 800, 640],
        "person2": [50, 720, 820, 1300]
    }
}
```

**Coordinate System**:
- **y_min, x_min**: Top-left corner of bounding box.
- **y_max, x_max**: Bottom-right corner of bounding box.
- **Units**: Pixels relative to the target resolution.

**Sources**: [run_demo_avatar_multi_audio_to_video.py:143-151]()

---

## Quality and Resolution Settings

### Resolution Options

The Avatar system supports preset resolution modes which determine the internal height and width.

| Resolution | Width | Height | Default save_fps |
|------------|-------|--------|------------------|
| `480p` | 832 | 480 | 16 (v1.0) / 25 (v1.5) |
| `720p` | 1280 | 768 | 16 (v1.0) / 25 (v1.5) |

**Sources**: [run_demo_avatar_multi_audio_to_video.py:122-134]()

### Data Flow for Resolution

```mermaid
graph LR
    subgraph "Resolution Config (run_demo_avatar_multi_audio_to_video.py)"
        RES_ARG["--resolution"]
        H_W["height, width"]
    end
    
    subgraph "Pipeline Execution"
        VAE["VAE Encoding/Decoding"]
        DIT["DiT Forward Pass"]
        OUT["save_video_ffmpeg()"]
    end
    
    RES_ARG --> H_W
    H_W --> VAE
    H_W --> DIT
    VAE --> OUT
```

**Sources**: [run_demo_avatar_multi_audio_to_video.py:109-134](), [longcat_video/pipeline_longcat_video_avatar.py:133-135]()

---

## JSON Input File Format

Avatar generation accepts configuration through JSON input files.

### Single-Audio Input Example
```json
{
    "prompt": "A man stands on stage speaking...",
    "cond_image": "assets/avatar/single/man.png",
    "cond_audio": {
        "person1": "assets/avatar/single/man.mp3"
    }
}
```

### Multi-Audio Input Example
```json
{
    "prompt": "Two people are speaking...",
    "cond_image": "assets/avatar/multi/pair.png",
    "cond_audio": {
        "person1": "path/to/p1.mp3",
        "person2": "path/to/p2.mp3"
    },
    "audio_type": "para",
    "bbox": {
        "person1": [100, 80, 800, 640],
        "person2": [50, 720, 820, 1300]
    }
}
```

**Sources**: [assets/avatar/single_example_1.json:1-7](), [run_demo_avatar_multi_audio_to_video.py:136-155]()

---

## Parameter Interaction Summary

| Scenario | `model_type` | `use_distill` | `num_inference_steps` | `text_guidance_scale` |
|----------|--------------|---------------|-----------------------|-----------------------|
| Standard v1.0 | `avatar-v1.0` | `False` | 50 (default) | 5.0 (default) |
| Distilled v1.5 | `avatar-v1.5` | `True` | 8 | 1.0 |

**Sources**: [run_demo_avatar_multi_audio_to_video.py:116-120](), [longcat_video/pipeline_longcat_video_avatar.py:138-147]()

---

# Page: Attention System

# Attention System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/attention.py
- longcat_video/modules/avatar/attention.py

</details>



The attention mechanisms in LongCat-Video enable efficient processing of high-resolution video sequences through optimized self-attention and cross-attention operations. The system supports multiple backend implementations (FlashAttention-2/3, xFormers, Block Sparse Attention) with automatic dispatching, 3D rotary positional encoding for spatial-temporal modeling, and KV caching for efficient video continuation inference.

**Sources:** [longcat_video/modules/attention.py:1-276]()

---

## Attention Module Architecture

The core attention functionality is implemented in the `Attention` class at [longcat_video/modules/attention.py:14-181](). This module provides self-attention operations for the transformer blocks in `LongCatVideoTransformer3DModel`.

### Class Structure

```mermaid
graph TB
    subgraph "Attention Class"
        INIT["__init__<br/>(dim, num_heads, backend flags)"]
        QKV["self.qkv<br/>nn.Linear(dim, dim*3)"]
        QNORM["self.q_norm<br/>RMSNorm_FP32"]
        KNORM["self.k_norm<br/>RMSNorm_FP32"]
        PROJ["self.proj<br/>nn.Linear(dim, dim)"]
        ROPE["self.rope_3d<br/>RotaryPositionalEmbedding"]
    end
    
    subgraph "Forward Pass Methods"
        FWD["forward()<br/>Standard attention"]
        FWD_KV["forward_with_kv_cache()<br/>With cached K/V"]
        PROCESS["_process_attn()<br/>Backend dispatch"]
    end
    
    subgraph "Backend Support"
        BSA["Block Sparse Attention<br/>flash_attn_bsa_3d"]
        FA3["FlashAttention-3<br/>flash_attn_func"]
        FA2["FlashAttention-2<br/>flash_attn_func"]
        XF["xFormers<br/>memory_efficient_attention"]
    end
    
    INIT --> QKV
    INIT --> QNORM
    INIT --> KNORM
    INIT --> PROJ
    INIT --> ROPE
    
    FWD --> PROCESS
    FWD_KV --> PROCESS
    
    PROCESS --> BSA
    PROCESS --> FA3
    PROCESS --> FA2
    PROCESS --> XF
    
    style INIT fill:#f9f9f9
    style PROCESS fill:#f9f9f9
```

**Diagram: Attention Class Components and Methods**

The `Attention` class maintains several key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `qkv` | `nn.Linear` | Projects input to query, key, value tensors (3x expansion) |
| `q_norm` | `RMSNorm_FP32` | Normalizes query vectors after projection |
| `k_norm` | `RMSNorm_FP32` | Normalizes key vectors after projection |
| `proj` | `nn.Linear` | Output projection after attention computation |
| `rope_3d` | `RotaryPositionalEmbedding` | 3D rotary positional encoding for (T, H, W) |

For details on initialization and RoPE integration, see [Attention Module Architecture](#6.1).

**Sources:** [longcat_video/modules/attention.py:14-47]()

---

## Forward Pass Flow

The attention forward pass performs the following sequence of operations:

```mermaid
graph TB
    INPUT["Input Tensor<br/>x: [B, N, C]<br/>shape: (T, H, W)"]
    
    subgraph "QKV Projection & Normalization"
        QKV_PROJ["QKV Projection<br/>qkv = self.qkv(x)"]
        RESHAPE["Reshape<br/>[B, N, 3, H, D] → [3, B, H, N, D]"]
        UNBIND["Unbind<br/>q, k, v = qkv.unbind(0)"]
        NORM["Normalization<br/>q = q_norm(q), k = k_norm(k)"]
    end
    
    subgraph "Positional Encoding"
        ROPE_3D["3D RoPE<br/>q, k = rope_3d(q, k, shape)"]
    end
    
    subgraph "Conditional Processing Check"
        CHECK{"num_cond_latents<br/>> 0?"}
        SPLIT_COND["Split Conditioning<br/>q_cond, k_cond, v_cond"]
        SPLIT_NOISE["Split Noise<br/>q_noise"]
        ATTN_COND["Self-Attention<br/>on condition"]
        ATTN_NOISE["Cross-Attention<br/>q_noise with full k, v"]
        MERGE["Merge<br/>cat([x_cond, x_noise])"]
    end
    
    subgraph "Standard Processing"
        ATTN["Self-Attention<br/>_process_attn(q, k, v)"]
    end
    
    subgraph "Output Projection"
        TRANS["Transpose<br/>[B, H, N, D] → [B, N, H, D]"]
        RESHAPE_OUT["Reshape<br/>[B, N, H, D] → [B, N, C]"]
        PROJ_OUT["Output Projection<br/>x = self.proj(x)"]
    end
    
    OUTPUT["Output Tensor<br/>[B, N, C]"]
    
    INPUT --> QKV_PROJ
    QKV_PROJ --> RESHAPE
    RESHAPE --> UNBIND
    UNBIND --> NORM
    NORM --> ROPE_3D
    
    ROPE_3D --> CHECK
    CHECK -->|"Yes"| SPLIT_COND
    CHECK -->|"No"| ATTN
    
    SPLIT_COND --> ATTN_COND
    SPLIT_NOISE --> ATTN_NOISE
    ATTN_COND --> MERGE
    ATTN_NOISE --> MERGE
    MERGE --> TRANS
    
    ATTN --> TRANS
    
    TRANS --> RESHAPE_OUT
    RESHAPE_OUT --> PROJ_OUT
    PROJ_OUT --> OUTPUT
    
    style CHECK fill:#f9f9f9
    style ROPE_3D fill:#f9f9f9
```

**Diagram: Attention Forward Pass Flow**

The forward pass at [longcat_video/modules/attention.py:107-147]() supports a "cond mode" for video continuation and image-to-video tasks. When `num_cond_latents > 0`, conditioning tokens attend only to themselves, while noise tokens attend to the full sequence.

**Sources:** [longcat_video/modules/attention.py:107-147]()

---

## Attention Backend Selection

The `_process_attn()` method at [longcat_video/modules/attention.py:49-105]() dispatches to different attention backends based on configuration flags. The backends are checked in priority order:

1. **Block Sparse Attention (BSA)**: Priority 1, used for high-resolution video [longcat_video/modules/attention.py:58-67]().
2. **FlashAttention-3**: Priority 2, optimized for H100 GPUs [longcat_video/modules/attention.py:68-79]().
3. **FlashAttention-2**: Priority 3, the default high-performance backend [longcat_video/modules/attention.py:80-92]().
4. **xFormers**: Priority 4, memory-efficient fallback [longcat_video/modules/attention.py:93-101]().

For logic details and selection criteria, see [Attention Backend Selection](#6.2).

**Sources:** [longcat_video/modules/attention.py:49-105]()

---

## Block Sparse Attention (BSA)

Block Sparse Attention (BSA) is an optimization technique for high-resolution video processing that selectively computes attention only on the most important spatial-temporal blocks. BSA is typically enabled during the refinement stage when upscaling to 720p resolution.

The implementation at [longcat_video/modules/attention.py:58-67]() computes `latent_shape_q` and `latent_shape_k` before calling the `flash_attn_bsa_3d` interface.

For details on block selection strategies and parameters, see [Block Sparse Attention (BSA)](#6.3).

**Sources:** [longcat_video/modules/attention.py:58-67](), [longcat_video/block_sparse_attention/bsa_interface.py:10]()

---

## Multi-Head Cross Attention

The `MultiHeadCrossAttention` class at [longcat_video/modules/attention.py:184-276]() handles text and audio conditioning. Unlike self-attention, it uses separate linear layers for queries and key-values and supports variable-length text embeddings through cumulative sequence offsets (`cu_seqlens`).

For documentation on variable-length handling and conditioning, see [Multi-Head Cross Attention](#6.4).

**Sources:** [longcat_video/modules/attention.py:184-276]()

---

## KV Caching for Inference

The `forward_with_kv_cache()` method at [longcat_video/modules/attention.py:149-181]() enables efficient video continuation by reusing key and value tensors from previous frames. This method handles RoPE padding to ensure that new tokens are assigned correct spatial-temporal indices relative to the cached context.

For details on the caching mechanism and RoPE alignment, see [KV Caching for Inference](#6.5).

**Sources:** [longcat_video/modules/attention.py:149-181]()

---

# Page: Attention Module Architecture

# Attention Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/attention.py
- longcat_video/modules/rope_3d.py

</details>



## Purpose and Scope

This document describes the core `Attention` module that powers self-attention operations in the LongCat-Video transformer. The module implements query-key-value (QKV) projection, RMSNorm normalization, 3D rotary positional encoding (RoPE), and dispatches computation to multiple optimized attention backends. It also supports conditional processing for video continuation and KV caching for efficient inference.

For details on Block Sparse Attention (BSA) implementation, see page 6.3. For cross-attention with text conditioning, see page 6.4. For backend configuration and performance trade-offs, see page 6.2.

## Module Overview

The attention system is implemented in the `Attention` class at [longcat_video/modules/attention.py:14-181](). This module serves as the primary self-attention mechanism in each transformer block of the DiT model.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `Attention` | Main self-attention module | [longcat_video/modules/attention.py:14-181]() |
| `MultiHeadCrossAttention` | Text-to-video cross-attention | [longcat_video/modules/attention.py:184-276]() |
| `RotaryPositionalEmbedding` | 3D positional encoding | [longcat_video/modules/rope_3d.py:41-120]() |
| `RMSNorm_FP32` | Query/key normalization | [longcat_video/modules/attention.py:9-9]() |
| `ulysses_wrapper` | Context parallelism decorator | [longcat_video/modules/attention.py:11-11]() |

**Sources:** [longcat_video/modules/attention.py:1-12](), [longcat_video/modules/rope_3d.py:41-120]()

## Architecture Diagram

The following diagram maps the logical flow of the `Attention.forward` method to the specific code entities involved.

```mermaid
graph TB
    Input["Input Tensor [B, N, C]"]
    
    subgraph "Attention Class [longcat_video/modules/attention.py]"
        QKV["self.qkv (nn.Linear)"]
        Reshape["view & permute"]
        
        subgraph "Normalization"
            QNorm["self.q_norm (RMSNorm_FP32)"]
            KNorm["self.k_norm (RMSNorm_FP32)"]
        end
        
        RoPE["self.rope_3d (RotaryPositionalEmbedding)"]
        
        subgraph "Backend Dispatch (_process_attn)"
            CondCheck{{"num_cond_latents > 0?"}}
            BackendSelect{{"Backend Selection Logic"}}
            
            BSA["flash_attn_bsa_3d"]
            FA3["flash_attn_func (FA3)"]
            FA2["flash_attn_func (FA2)"]
            XF["xformers.ops.memory_efficient_attention"]
        end
        
        MergeCond["torch.cat (Cond + Noise)"]
        Proj["self.proj (nn.Linear)"]
    end
    
    Output["Output Tensor [B, N, C]"]
    
    Input --> QKV
    QKV --> Reshape
    Reshape --> QNorm
    Reshape --> KNorm
    QNorm --> RoPE
    KNorm --> RoPE
    RoPE --> CondCheck
    
    CondCheck -->|"Yes"| CondSplit["Split Q/K/V by num_cond_latents_thw"]
    CondCheck -->|"No"| BackendSelect
    
    CondSplit --> BackendSelect
    
    BackendSelect -->|"enable_bsa=True"| BSA
    BackendSelect -->|"enable_flashattn3=True"| FA3
    BackendSelect -->|"enable_flashattn2=True"| FA2
    BackendSelect -->|"enable_xformers=True"| XF
    
    BSA --> MergeCond
    FA3 --> MergeCond
    FA2 --> MergeCond
    XF --> MergeCond
    
    MergeCond --> Proj
    Proj --> Output
```

**Sources:** [longcat_video/modules/attention.py:14-147](), [longcat_video/modules/attention.py:49-105]()

## Initialization and Configuration

The `Attention` module is initialized with parameters that define its architecture and hardware optimization settings [longcat_video/modules/attention.py:15-25]().

```python
Attention(
    dim: int,                          # Model dimension
    num_heads: int,                    # Number of attention heads
    enable_flashattn3: bool = False,   # Use FlashAttention-3
    enable_flashattn2: bool = False,   # Use FlashAttention-2
    enable_xformers: bool = False,     # Use xFormers
    enable_bsa: bool = False,          # Use Block Sparse Attention
    bsa_params: dict = None,           # BSA configuration
    cp_split_hw: Optional[List[int]] = None  # Context parallel splits
)
```

### Internal State

| Attribute | Type | Purpose |
|-----------|------|---------|
| `self.dim` | int | Model embedding dimension |
| `self.num_heads` | int | Number of attention heads |
| `self.head_dim` | int | Dimension per head (`dim // num_heads`) |
| `self.scale` | float | Attention scaling factor (`head_dim ** -0.5`) |
| `self.qkv` | nn.Linear | Joint QKV projection layer [longcat_video/modules/attention.py:39-39]() |
| `self.q_norm` | RMSNorm_FP32 | Query normalization [longcat_video/modules/attention.py:40-40]() |
| `self.k_norm` | RMSNorm_FP32 | Key normalization [longcat_video/modules/attention.py:41-41]() |
| `self.proj` | nn.Linear | Output projection [longcat_video/modules/attention.py:42-42]() |
| `self.rope_3d` | RotaryPositionalEmbedding | 3D positional encoding [longcat_video/modules/attention.py:44-47]() |

The module enforces that `dim` must be divisible by `num_heads` [longcat_video/modules/attention.py:27]().

**Sources:** [longcat_video/modules/attention.py:14-47]()

## QKV Projection and Normalization

### Projection Stage

The input tensor `x` with shape `[B, N, C]` undergoes a joint QKV projection:

1. **Linear transformation**: `qkv = self.qkv(x)` projects the input to 3× the model dimension [longcat_video/modules/attention.py:111]().
2. **Reshape**: The output is reshaped to `[B, N, 3, H, D]` and permuted to `[3, B, H, N, D]` [longcat_video/modules/attention.py:113-114]().
3. **Unbind**: Separate Q, K, V tensors are extracted via `qkv.unbind(0)` [longcat_video/modules/attention.py:115]().

### Normalization

Both Q and K tensors are normalized using RMSNorm before attention computation:

```python
q, k = self.q_norm(q), self.k_norm(k)
```

This normalization operates on the head dimension and uses FP32 precision for numerical stability [longcat_video/modules/attention.py:40-41]().

**Sources:** [longcat_video/modules/attention.py:107-116]()

## 3D Rotary Positional Embedding Integration

After normalization, Q and K tensors receive 3D rotary positional embeddings:

```python
q, k = self.rope_3d(q, k, shape)
```

The `shape` parameter is a tuple `(T, H, W)` representing the temporal, height, and width dimensions of the latent video representation [longcat_video/modules/attention.py:121]().

### RoPE Implementation Details

The `RotaryPositionalEmbedding` class (RoPE 3D) splits the `head_dim` into three segments for Time (T), Height (H), and Width (W) [longcat_video/modules/rope_3d.py:69-72]():
- **dim_t**: Remaining dimensions after H and W segments.
- **dim_h**: $2 \times (\text{head\_dim} // 6)$.
- **dim_w**: $2 \times (\text{head\_dim} // 6)$.

The module precomputes frequency cis values for each dimension and concatenates them using `broadcat` [longcat_video/modules/rope_3d.py:88](). It also supports context parallel splitting of frequencies if `cp_split_hw` is provided [longcat_video/modules/rope_3d.py:91-95]().

**Sources:** [longcat_video/modules/attention.py:44-47](), [longcat_video/modules/attention.py:121](), [longcat_video/modules/rope_3d.py:68-97]()

## Attention Backend Dispatch

The `_process_attn` method dispatches attention computation based on configuration flags [longcat_video/modules/attention.py:49-105]().

### Backend Selection Logic

```mermaid
graph TD
    Start["_process_attn(q, k, v, shape)"]
    
    CheckBSA{{"enable_bsa == True & T > 1?"}}
    CheckFA3{{"enable_flashattn3?"}}
    CheckFA2{{"enable_flashattn2?"}}
    CheckXF{{"enable_xformers?"}}
    
    BSAPath["flash_attn_bsa_3d"]
    FA3Path["FA3 flash_attn_func"]
    FA2Path["FA2 flash_attn_func"]
    XFPath["xformers memory_efficient_attention"]
    Error["RuntimeError"]
    
    Start --> CheckBSA
    CheckBSA -->|"Yes"| BSAPath
    CheckBSA -->|"No"| CheckFA3
    CheckFA3 -->|"Yes"| FA3Path
    CheckFA3 -->|"No"| CheckFA2
    CheckFA2 -->|"Yes"| FA2Path
    CheckFA2 -->|"No"| CheckXF
    CheckXF -->|"Yes"| XFPath
    CheckXF -->|"No"| Error
```

### Backend Implementations

- **BSA**: Activated when `enable_bsa=True` and `T > 1` [longcat_video/modules/attention.py:58](). It calculates latent shapes based on `cp_split_hw` [longcat_video/modules/attention.py:61-66]().
- **FlashAttention-3**: Rearranges tensors to `[B, S, H, D]` and calls `flash_attn_func` from `flash_attn_interface` [longcat_video/modules/attention.py:68-79]().
- **FlashAttention-2**: Uses the standard `flash_attn` package with `dropout_p=0.0` [longcat_video/modules/attention.py:80-92]().
- **xFormers**: Fallback for memory-efficient attention using the `[B, M, H, K]` format [longcat_video/modules/attention.py:93-101]().

**Sources:** [longcat_video/modules/attention.py:49-105]()

## Conditional Mode Processing

Conditional mode is used for tasks like video continuation. It is triggered when `num_cond_latents > 0` [longcat_video/modules/attention.py:124]().

1. **Token Calculation**: `num_cond_latents_thw` is calculated by scaling the number of conditioning latents by the spatial resolution [longcat_video/modules/attention.py:125]().
2. **Conditioning Self-Attention**: The first `num_cond_latents_thw` tokens (conditioning frames) perform self-attention only among themselves [longcat_video/modules/attention.py:127-130]().
3. **Noise Cross-Attention**: The remaining noise tokens (`q_noise`) attend to the entire set of keys and values (`k`, `v`), allowing them to see the conditioning context [longcat_video/modules/attention.py:132-133]().
4. **Merge**: The results are concatenated back together [longcat_video/modules/attention.py:135]().

**Sources:** [longcat_video/modules/attention.py:124-137]()

## KV Cache Support

The `forward_with_kv_cache` method enables efficient inference by reusing keys and values from previous frames [longcat_video/modules/attention.py:149-181]().

- **Cache Handling**: It extracts `k_cache` and `v_cache` and repeats them for the batch if necessary [longcat_video/modules/attention.py:161-165]().
- **Extended RoPE**: If conditioning is used, it concatenates the cache with fresh K/V and applies RoPE over the extended temporal sequence [longcat_video/modules/attention.py:168-171]().
- **Query Extraction**: It extracts the query tokens corresponding to the current generation step [longcat_video/modules/attention.py:172]().

**Sources:** [longcat_video/modules/attention.py:149-181]()

## Multi-Head Cross Attention

The `MultiHeadCrossAttention` class handles conditioning from external sources like text or audio [longcat_video/modules/attention.py:184-276]().

- **Separate Projections**: Uses `q_linear` for the hidden states and `kv_linear` for the encoder states [longcat_video/modules/attention.py:214-215]().
- **Backend Dispatch**: Similar to the `Attention` class, it supports FlashAttention-2/3 and xFormers via a `_process_attn` wrapper [longcat_video/modules/attention.py:221-255]().

**Sources:** [longcat_video/modules/attention.py:184-276]()

---

# Page: Attention Backend Selection

# Attention Backend Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/attention.py
- longcat_video/modules/avatar/attention.py

</details>



This page documents how LongCat-Video selects and configures attention computation backends. The system supports four backend implementations with a priority-based selection mechanism to optimize performance and memory usage across different hardware configurations and generation scenarios, including specialized support for the LongCat-Video-Avatar extension.

## Overview

The LongCat-Video attention system implements a flexible backend selection mechanism that allows users to choose between four different attention implementations:

1.  **Block Sparse Attention (BSA)** - Custom Triton-based implementation optimized for 3D video data [longcat_video/modules/attention.py:10]().
2.  **FlashAttention-3** - Latest FlashAttention version with enhanced optimizations [longcat_video/modules/attention.py:68-79]().
3.  **FlashAttention-2** - Default backend with broad hardware support [longcat_video/modules/attention.py:80-92]().
4.  **xFormers** - Memory-efficient attention from Meta [longcat_video/modules/attention.py:93-101]().

Each backend offers different trade-offs between speed, memory usage, and hardware compatibility. The system selects backends based on a priority order defined in the `Attention` class, with automatic fallback if a preferred backend is unavailable.

**Sources:** [longcat_video/modules/attention.py:14-103](), [longcat_video/modules/avatar/attention.py:25-114]()

## Backend Options

### Available Backends

| Backend | Configuration Flag | Primary Use Case | Hardware Requirements |
| :--- | :--- | :--- | :--- |
| Block Sparse Attention | `enable_bsa=True` | 3D video generation with long sequences | GPU with Triton support |
| FlashAttention-3 | `enable_flashattn3=True` | Latest optimizations, best performance | Hopper+ GPUs (H100, H200) |
| FlashAttention-2 | `enable_flashattn2=True` | Default backend, broad compatibility | Ampere+ GPUs (A100, RTX 30xx+) |
| xFormers | `enable_xformers=True` | Memory-efficient attention | Most modern GPUs |

### Backend Configuration Parameters

The `Attention` class (found in both standard and avatar modules) accepts the following configuration parameters in its constructor:

```python
class Attention(nn.Module):
    def __init__(
        self,
        dim: int,
        num_heads: int,
        enable_flashattn3: bool = False,
        enable_flashattn2: bool = False,
        enable_xformers: bool = False,
        enable_bsa: bool = False,
        bsa_params: dict = None,
        cp_split_hw: Optional[List[int]] = None
    )
```

**Sources:** [longcat_video/modules/attention.py:15-25](), [longcat_video/modules/avatar/attention.py:26-36]()

## Backend Selection Logic

### Priority Order

The system follows a strict priority order when selecting which backend to use for attention computation within the `_process_attn` method.

**Backend Selection Logic Diagram**

```mermaid
graph TD
    START["Attention._process_attn()"] --> CHECK_BSA["self.enable_bsa == True<br/>AND shape[0] > 1?"]
    CHECK_BSA -->|Yes| USE_BSA["Use Block Sparse Attention<br/>flash_attn_bsa_3d()"]
    CHECK_BSA -->|No| CHECK_FA3["self.enable_flashattn3 == True?"]
    
    CHECK_FA3 -->|Yes| USE_FA3["Use FlashAttention-3<br/>flash_attn_func()"]
    CHECK_FA3 -->|No| CHECK_FA2["self.enable_flashattn2 == True?"]
    
    CHECK_FA2 -->|Yes| USE_FA2["Use FlashAttention-2<br/>flash_attn_func()"]
    CHECK_FA2 -->|No| CHECK_XF["self.enable_xformers == True?"]
    
    CHECK_XF -->|Yes| USE_XF["Use xFormers<br/>memory_efficient_attention()"]
    CHECK_XF -->|No| ERROR["Raise RuntimeError:<br/>'Unsupported attention operations'"]
    
    USE_BSA --> RETURN["Return attention output"]
    USE_FA3 --> RETURN
    USE_FA2 --> RETURN
    USE_XF --> RETURN
```

**Sources:** [longcat_video/modules/attention.py:50-105](), [longcat_video/modules/avatar/attention.py:60-116]()

### Selection Logic Details

#### Block Sparse Attention (Priority 1)

BSA is selected when `enable_bsa == True` and `shape[0] > 1` (temporal dimension greater than 1). It is specifically designed for 3D video data and is skipped for single-image processing [longcat_video/modules/attention.py:58]().

**Implementation:**
```python
if self.enable_bsa and shape[0] > 1:
    assert self.bsa_params is not None
    _, H, W = shape
    assert H % self.cp_split_hw[0] == 0, W % self.cp_split_hw[1] == 0
    H, W = H // self.cp_split_hw[0], W // self.cp_split_hw[1]
    Tq = SQ // (H * W)
    Tk = SKV // (H * W)
    latent_shape_q = (Tq, H, W)
    latent_shape_k = (Tk, H, W)
    x = flash_attn_bsa_3d(q, k, v, latent_shape_q, latent_shape_k, **self.bsa_params)
```

**Sources:** [longcat_video/modules/attention.py:58-67](), [longcat_video/modules/avatar/attention.py:69-78]()

#### FlashAttention-3 (Priority 2)

FA3 provides the latest optimizations. It requires a tensor rearrangement from `[B, H, S, D]` to `[B, S, H, D]` and uses the `flash_attn_interface` [longcat_video/modules/attention.py:68-79]().

**Sources:** [longcat_video/modules/attention.py:68-79](), [longcat_video/modules/avatar/attention.py:79-90]()

#### FlashAttention-2 (Priority 3)

FA2 is the standard high-performance backend. It uses the `flash_attn` package and similar tensor rearrangement to FA3 [longcat_video/modules/attention.py:80-92]().

**Sources:** [longcat_video/modules/attention.py:80-92](), [longcat_video/modules/avatar/attention.py:91-103]()

#### xFormers (Priority 4)

xFormers provides memory-efficient attention as a fallback. It expects a different format: `[B, M, H, K]` [longcat_video/modules/attention.py:93-101]().

**Sources:** [longcat_video/modules/attention.py:93-101](), [longcat_video/modules/avatar/attention.py:104-112]()

## Configuration and Data Flow

### Configuration Propagation

Backend flags are passed from the model configuration down to individual attention modules during the initialization of the DiT blocks.

**System Entity Mapping: Configuration to Code**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration"]
        ModelInit["Model Initialization"]
        LayerConfig["Layer Selection Logic"]
    end

    subgraph "Code Entity Space"
        TRANSFORMER["LongCatVideoTransformer3DModel"]
        ATTN_INIT["Attention.__init__"]
        PROCESS_ATTN["Attention._process_attn"]
    end

    UserConfig -.-> TRANSFORMER
    ModelInit -.-> ATTN_INIT
    LayerConfig -.-> PROCESS_ATTN

    TRANSFORMER -- "Passes enable_flashattn2/3, enable_bsa" --> ATTN_INIT
    ATTN_INIT -- "Sets self.enable_bsa, etc." --> PROCESS_ATTN
```

**Sources:** [longcat_video/modules/attention.py:15-47](), [longcat_video/modules/avatar/attention.py:26-58]()

### Cross-Attention Backend Selection

The `MultiHeadCrossAttention` class implements a similar selection logic but excludes BSA, as cross-attention typically involves unstructured text/audio sequences rather than 3D grids. It uses `flash_attn_varlen_func` for FlashAttention backends to handle variable-length sequences efficiently [longcat_video/modules/attention.py:221-248]().

**Sources:** [longcat_video/modules/attention.py:184-253]()

## Performance Considerations

### Implementation Details

*   **Lazy Imports:** Backend-specific modules (like `flash_attn` or `xformers`) are imported only when the specific backend is selected [longcat_video/modules/attention.py:69, 81, 94]().
*   **Context Parallelism:** Both standard and avatar attention modules use the `@ulysses_wrapper` decorator on `_process_attn` to handle sequence-parallel communication across GPUs [longcat_video/modules/attention.py:49](), [longcat_video/modules/avatar/attention.py:60]().
*   **Scaling:** All backends utilize a consistent scaling factor `self.scale = self.head_dim**-0.5` calculated during initialization [longcat_video/modules/attention.py:31]().

**Sources:** [longcat_video/modules/attention.py:31, 49, 69-94](), [longcat_video/modules/avatar/attention.py:42, 60, 80-105]()

---

# Page: Block Sparse Attention (BSA)

# Block Sparse Attention (BSA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/block_sparse_attention/bsa_interface.py
- longcat_video/block_sparse_attention/common.py
- longcat_video/block_sparse_attention/communicate.py
- longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py

</details>



## Purpose and Scope

Block Sparse Attention (BSA) is a specialized attention mechanism designed for efficient processing of high-resolution 3D video data in LongCat-Video. This page documents the BSA system architecture, block selection strategies, Triton kernel implementation, and integration with context parallelism. BSA is primarily utilized during the refinement stage of video generation to handle increased token counts without quadratic memory scaling.

---

## Overview

BSA reduces the quadratic complexity of standard attention by computing attention only on selected blocks of the key-value sequence. For video generation with long sequences (e.g., 24×90×104 = 224,640 tokens in latent space), full attention becomes computationally prohibitive. BSA maintains quality while achieving significant speedup through:

1.  **Block-level sparsity**: Dividing Q and K into blocks and selecting only relevant K blocks for each Q block.
2.  **3D spatial-temporal locality**: Rearranging video tensors to group spatially and temporally adjacent tokens.
3.  **Triton kernel optimization**: Custom GPU kernels for variable-length block selection.
4.  **Multiple selection strategies**: Adaptive sparsity through top-k, CDF threshold, or combined approaches.

Title: Standard vs Block Sparse Attention
```mermaid
graph TB
    subgraph "Standard_Attention"
        Q1["Q: [B, H, Sq, D]"]
        K1["K: [B, H, Sk, D]"]
        FULL["Full QKᵀ<br/>O(Sq × Sk)"]
        Q1 --> FULL
        K1 --> FULL
    end
    
    subgraph "Block_Sparse_Attention"
        Q2["Q: [B, H, Sq, D]"]
        K2["K: [B, H, Sk, D]"]
        
        COMPRESS["mean_pooling_compression<br/>(bsa_interface.py:169)"]
        Q_CMP["Q_compressed<br/>[B, H, Sq/chunk_q, D]"]
        K_CMP["K_compressed<br/>[B, H, Sk/chunk_k, D]"]
        
        SCORE["cal_score / cal_score_triton<br/>(bsa_interface.py:181/187)"]
        SELECT["get_select_indices<br/>(bsa_interface.py:268)"]
        INDICES["block_indices<br/>block_indices_lens"]
        
        BSA_ATTN["Sparse Attention Kernel<br/>_attn_fwd_bsa_varlen<br/>(flash_attn_bsa_varlen_mask.py:37)"]
        
        Q2 --> COMPRESS
        K2 --> COMPRESS
        COMPRESS --> Q_CMP
        COMPRESS --> K_CMP
        Q_CMP --> SCORE
        K_CMP --> SCORE
        SCORE --> SELECT
        SELECT --> INDICES
        
        Q2 --> BSA_ATTN
        K2 --> BSA_ATTN
        INDICES --> BSA_ATTN
    end
```

Sources: [longcat_video/block_sparse_attention/bsa_interface.py:169-178](), [longcat_video/block_sparse_attention/bsa_interface.py:181-224](), [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:37-53]()

---

## Block Selection Strategies

BSA supports three strategies for selecting which key blocks to attend to, controlled by `sparsity` and `cdf_threshold` parameters.

### Top-K Strategy

Selects a fixed number of blocks based on attention scores. The number of selected blocks is `num_selected = int((1 - sparsity) * num_blocks_k)`.

**Implementation:**
*   **Function**: `get_select_indices_topk` [longcat_video/block_sparse_attention/bsa_interface.py:206-210]()
*   Called when `sparsity is not None` and `cdf_threshold is None` [longcat_video/block_sparse_attention/bsa_interface.py:270-272]()
*   Produces fixed-length block indices for each query block.

### CDF Threshold Strategy

Selects blocks adaptively based on the cumulative distribution function (CDF) of attention weights. Blocks are selected until cumulative probability exceeds `cdf_threshold`.

**Implementation:**
*   **Function**: `get_select_indices_cdf` [longcat_video/block_sparse_attention/bsa_interface.py:226-231]()
*   Called when `sparsity is None` and `cdf_threshold is not None` [longcat_video/block_sparse_attention/bsa_interface.py:273-275]()
*   Produces variable-length block indices (different lengths per query block).

### Combined Strategy (CDF + Top-K)

Combines both approaches by using a CDF threshold with a minimum number of blocks guaranteed by top-k.

**Implementation:**
*   **Function**: `get_select_indices_cdf_topk` [longcat_video/block_sparse_attention/bsa_interface.py:245-250]()
*   Ensures minimum coverage while allowing adaptive selection by taking `max(num_selected_cdf, num_selected_topk)` [longcat_video/block_sparse_attention/bsa_interface.py:264]().

Sources: [longcat_video/block_sparse_attention/bsa_interface.py:206-288]()

---

## 3D Block Rearrangement

For 3D video data with shape `(T, H, W)`, BSA rearranges tokens to exploit spatial-temporal locality. Adjacent tokens in 3D space are grouped into contiguous blocks to ensure that the sparsity pattern respects the video structure.

Title: 3D Block Rearrangement Data Flow
```mermaid
graph TB
    subgraph "THW_to_3D_Block"
        INPUT["Tensor: [B, H, T*H*W, D]"]
        VIEW["view(B, H, Nt, t, Nh, h, Nw, w, D)"]
        PERM["permute(0, 1, 2, 4, 6, 3, 5, 7, 8)"]
        RES["Output: [B, H, N_blocks, Block_Size, D]"]
        INPUT --> VIEW --> PERM --> RES
    end
    
    subgraph "3D_Block_to_THW"
        INPUT2["BSA Output: [B, H, N_blocks*Block_Size, D]"]
        VIEW2["view(B, H, Nt, Nh, Nw, t, h, w, D)"]
        PERM2["permute(0, 1, 2, 5, 3, 6, 4, 7, 8)"]
        RES2["Output: [B, H, T*H*W, D]"]
        INPUT2 --> VIEW2 --> PERM2 --> RES2
    end
```

### Rearrangement Functions

*   **Forward rearrangement**: `rearrange_THW_to_3d_block` [longcat_video/block_sparse_attention/bsa_interface.py:600-604]()
*   **Backward rearrangement**: `rearrange_3d_block_to_THW` [longcat_video/block_sparse_attention/bsa_interface.py:606-610]()

For typical LongCat-Video latent dimensions `(24, 90, 104)`, the default 3D chunk shape is `[4, 4, 8]` [longcat_video/block_sparse_attention/bsa_interface.py:619-620]().

---

## Forward Pass Implementation

The forward pass consists of two stages: gating (block selection) and sparse attention computation via Triton kernels.

### Gating Score Computation

Two implementations are available for computing the block-level attention scores:
1.  **PyTorch Implementation**: `cal_score` [longcat_video/block_sparse_attention/bsa_interface.py:181-184]().
2.  **Triton Implementation**: `cal_score_triton` [longcat_video/block_sparse_attention/bsa_interface.py:186-204](), which uses the `_attn_fwd_gating` kernel [longcat_video/block_sparse_attention/common.py:33-42]().

### Sparse Attention Kernels

Two Triton kernels are dispatched based on chunk size:

| Kernel | Condition | Description |
| :--- | :--- | :--- |
| `_attn_fwd_bsa_varlen` | `chunk_size_k > 128` | Generic variable-length block iteration. |
| `_attn_fwd_bsa_varlen_align` | `chunk_size_k <= 128` | Optimized for aligned block sizes. |

**Forward kernel logic (Online Softmax):**
The kernels implement an online softmax algorithm to maintain numerical stability without materializing the full attention matrix [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:106-153]().

Sources: [longcat_video/block_sparse_attention/bsa_interface.py:290-341](), [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:37-154](), [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:174-286]()

---

## Backward Pass Implementation

The backward pass computes gradients for Q, K, and V. It requires transposing the block selection indices to find which query blocks attended to a specific key block.

### Index Transformation for dK/dV

The function `create_indices_k_from_indices_q_varlen` [longcat_video/block_sparse_attention/bsa_interface.py:152-165]() transforms the forward indices into a format suitable for K/V gradient calculation.

### Backward Kernels

*   **dK and dV**: Computed via `_attn_bwd_dkdv_bsa_varlen_wrapper` [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:503-516]().
*   **dQ**: Computed via `_attn_bwd_dq_bsa_varlen_wrapper` [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:663-676]() or `_attn_bwd_dq_bsa_varlen_align_wrapper` [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:814-826]().

Sources: [longcat_video/block_sparse_attention/bsa_interface.py:343-461](), [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:289-482]()

---

## Context Parallelism Integration

BSA supports Context Parallelism (CP) by splitting the sequence across GPUs. When CP is enabled, the block indices must be adjusted to local rank coordinates.

Title: BSA Context Parallel Workflow
```mermaid
graph LR
    subgraph "Rank_Management"
        CP_SPLIT["make_block_indices_varlen_cp_list<br/>(bsa_interface.py:463)"]
        LOCAL_IND["Local block_indices<br/>per Rank"]
    end
    
    subgraph "Execution"
        RANK_EXE["flash_attn_bsa<br/>(bsa_interface.py:535)"]
    end
    
    subgraph "Merging"
        LSE_CORR["flash_attn_fwd_softmax_lse_correction<br/>(bsa_interface.py:490)"]
        OUT_CORR["flash_attn_fwd_out_correction<br/>(bsa_interface.py:511)"]
    end
    
    CP_SPLIT --> LOCAL_IND --> RANK_EXE --> LSE_CORR --> OUT_CORR
```

### Merging Strategy
Because each rank only sees a portion of the KV sequence, the local outputs and Log-Sum-Exp (LSE) values must be corrected globally:
1.  **LSE Correction**: `flash_attn_fwd_softmax_lse_correction` [longcat_video/block_sparse_attention/bsa_interface.py:490-509]() updates the running LSE.
2.  **Output Correction**: `flash_attn_fwd_out_correction` [longcat_video/block_sparse_attention/bsa_interface.py:511-527]() reweights the local outputs based on the corrected LSE.

Sources: [longcat_video/block_sparse_attention/bsa_interface.py:463-527]()

---

## Configuration and Parameters

### Primary APIs

*   **`flash_attn_bsa`**: The core autograd function [longcat_video/block_sparse_attention/bsa_interface.py:535-598]().
*   **`flash_attn_bsa_3d`**: High-level wrapper that handles 3D rearrangement for video latents [longcat_video/block_sparse_attention/bsa_interface.py:612-660]().

### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `sparsity` | `float` | Ratio of blocks to discard (e.g., 0.875). |
| `cdf_threshold` | `float` | Cumulative probability threshold for adaptive selection. |
| `chunk_3d_shape_q` | `list` | 3D block dimensions `[t, h, w]` for Query. |
| `chunk_3d_shape_k` | `list` | 3D block dimensions `[t, h, w]` for Key/Value. |
| `sm_scale` | `float` | Softmax scaling factor. |

### Environment Variables
*   `TRITON_AUTOTUNE_ENBALE`: Set to `'1'` to enable Triton autotuning [longcat_video/block_sparse_attention/common.py:5-11]().
*   `TRITON_REEVALUATE_KEY`: Set to `'1'` to trigger re-tuning when sequence parameters change [longcat_video/block_sparse_attention/flash_attn_bsa_varlen_mask.py:34]().

Sources: [longcat_video/block_sparse_attention/bsa_interface.py:535-660](), [longcat_video/block_sparse_attention/common.py:5-31]()

---

# Page: Multi-Head Cross Attention

# Multi-Head Cross Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/avatar/attention.py
- longcat_video/modules/avatar/blocks.py

</details>



## Purpose and Scope

This page documents the `MultiHeadCrossAttention` class, which implements the cross-attention mechanism for conditioning video generation on text and audio embeddings. Cross-attention enables the diffusion transformer to attend to external conditioning information, allowing text prompts and audio signals to guide the video generation process.

For information about the self-attention mechanism used within the transformer layers, see [Attention Module Architecture](#6.1). For details on attention backend selection and optimization, see [Attention Backend Selection](#6.2).

---

## Class Architecture

The `MultiHeadCrossAttention` class is defined in [longcat_video/modules/attention.py:184-276]() and provides a standard multi-head attention mechanism for cross-modality conditioning.

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `dim` | int | Model dimension (must be divisible by `num_heads`) |
| `num_heads` | int | Number of attention heads |
| `enable_flashattn3` | bool | Enable FlashAttention-3 for variable-length sequences |
| `enable_flashattn2` | bool | Enable FlashAttention-2 for variable-length sequences |
| `enable_xformers` | bool | Enable xFormers memory-efficient attention |

### Internal Components

The class initializes four key linear transformations:

```
q_linear:  dim → dim           # Projects latent tokens to queries
kv_linear: dim → dim * 2       # Projects conditioning to keys and values
proj:      dim → dim           # Output projection
```

Additionally, RMS normalization is applied to queries and keys via `q_norm` and `k_norm` ([longcat_video/modules/attention.py:204-205]()).

**Sources:** [longcat_video/modules/attention.py:184-209]()

---

## Cross-Attention vs Self-Attention Architecture

The following diagram illustrates the structural difference between `MultiHeadCrossAttention` and the self-attention `Attention` class:

```mermaid
graph TB
    subgraph "Self-Attention (Attention class)"
        SA_INPUT["Latent Tokens<br/>[B, N, C]"]
        SA_QKV["qkv = nn.Linear(dim, dim*3)"]
        SA_SPLIT["Split into Q, K, V"]
        SA_ROPE["Apply RoPE 3D"]
        SA_ATTN["Attention(Q, K, V)"]
        SA_OUTPUT["Output [B, N, C]"]
        
        SA_INPUT --> SA_QKV
        SA_QKV --> SA_SPLIT
        SA_SPLIT --> SA_ROPE
        SA_ROPE --> SA_ATTN
        SA_ATTN --> SA_OUTPUT
    end
    
    subgraph "Cross-Attention (MultiHeadCrossAttention class)"
        CA_LATENT["Latent Tokens (x)<br/>[B, N, C]"]
        CA_COND["Conditioning (cond)<br/>[B, M, C]"]
        CA_Q["q_linear(x)"]
        CA_KV["kv_linear(cond)"]
        CA_NORM["q_norm, k_norm"]
        CA_ATTN["Cross-Attention(Q, K, V)"]
        CA_OUTPUT["Output [B, N, C]"]
        
        CA_LATENT --> CA_Q
        CA_COND --> CA_KV
        CA_Q --> CA_NORM
        CA_KV --> CA_NORM
        CA_NORM --> CA_ATTN
        CA_ATTN --> CA_OUTPUT
    end
```

**Key Differences:**

1. **Query Source**: Cross-attention queries come from latent video tokens, while keys/values come from external conditioning (text/audio embeddings) [longcat_video/modules/attention.py:256-258]().
2. **No RoPE**: Cross-attention does not apply rotary positional embeddings, as conditioning embeddings already contain positional information from the text encoder [longcat_video/modules/attention.py:184-276]().
3. **Separate Projections**: Uses `q_linear` and `kv_linear` instead of a unified `qkv` projection [longcat_video/modules/attention.py:201-202]().
4. **Variable Lengths**: Supports variable-length conditioning sequences via `kv_seqlen` parameter [longcat_video/modules/attention.py:221-248]().

**Sources:** [longcat_video/modules/attention.py:184-276](), [longcat_video/modules/attention.py:14-148]()

---

## Forward Pass Data Flow

The `forward` method orchestrates the cross-attention computation, handling both standard and conditional latent processing modes.

```mermaid
graph TB
    INPUT_X["Input Latents (x)<br/>[B, N, C]"]
    INPUT_COND["Conditioning (cond)<br/>[B, M, C]"]
    INPUT_SEQLEN["kv_seqlen<br/>List[int]"]
    
    CHECK{"num_cond_latents > 0?"}
    
    STANDARD["_process_cross_attn(x, cond, kv_seqlen)"]
    
    SPLIT["Split x into<br/>cond_latents + noise_latents"]
    PROCESS_NOISE["_process_cross_attn(x_noise, cond, kv_seqlen)"]
    PAD["Pad with zeros for cond_latents"]
    CONCAT["Concatenate results"]
    
    OUTPUT["Output [B, N, C]"]
    
    INPUT_X --> CHECK
    INPUT_COND --> CHECK
    INPUT_SEQLEN --> CHECK
    
    CHECK -->|"No"| STANDARD
    CHECK -->|"Yes"| SPLIT
    
    STANDARD --> OUTPUT
    
    SPLIT --> PROCESS_NOISE
    PROCESS_NOISE --> PAD
    PAD --> CONCAT
    CONCAT --> OUTPUT
```

The forward pass signature:
```python
forward(x, cond, kv_seqlen, num_cond_latents=None, shape=None)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `x` | Tensor `[B, N, C]` | Latent video tokens to query |
| `cond` | Tensor `[B, M, C]` | Conditioning embeddings (text/audio) |
| `kv_seqlen` | List[int] | Sequence lengths for each batch element |
| `num_cond_latents` | int or None | Number of conditioning frames (for image-to-video) |
| `shape` | Tuple or None | Video shape `(T, H, W)` required when `num_cond_latents > 0` |

**Sources:** [longcat_video/modules/attention.py:255-276]()

---

## Variable-Length Sequence Handling

The `_process_cross_attn` method implements efficient attention for variable-length conditioning sequences using specialized attention kernels.

```mermaid
graph LR
    subgraph "Batch Structure"
        B1["Sample 1<br/>N tokens<br/>M1 conditioning"]
        B2["Sample 2<br/>N tokens<br/>M2 conditioning"]
        B3["Sample 3<br/>N tokens<br/>M3 conditioning"]
    end
    
    subgraph "Varlen Attention"
        CU_Q["cu_seqlens_q<br/>[0, N, 2N, 3N]"]
        CU_K["cu_seqlens_k<br/>[0, M1, M1+M2, M1+M2+M3]"]
        VARLEN["flash_attn_varlen_func<br/>or xFormers BlockDiagonalMask"]
    end
    
    B1 --> VARLEN
    B2 --> VARLEN
    B3 --> VARLEN
    CU_Q --> VARLEN
    CU_K --> VARLEN
```

### Implementation Details

The method constructs cumulative sequence length tensors to enable efficient processing of variable-length conditioning:

```python
cu_seqlens_q = torch.tensor([0] + [N] * B).cumsum(0)  # [0, N, 2N, 3N, ...]
cu_seqlens_k = torch.tensor([0] + kv_seqlen).cumsum(0)  # [0, M1, M1+M2, ...]
```

This allows FlashAttention's `flash_attn_varlen_func` to process multiple sequences with different conditioning lengths in a single batched operation ([longcat_video/modules/attention.py:222-242]()).

For xFormers, a `BlockDiagonalMask` is constructed:
```python
attn_bias = xformers.ops.fmha.attn_bias.BlockDiagonalMask.from_seqlens([N] * B, kv_seqlen)
```

This ensures each sample only attends to its corresponding conditioning sequence, preventing cross-contamination between batch elements with different conditioning lengths.

**Sources:** [longcat_video/modules/attention.py:211-253]()

---

## Conditional Latent Processing

When `num_cond_latents > 0` (e.g., in image-to-video generation), the method applies special handling to preserve conditioning frames while processing noise frames.

### Processing Logic

```mermaid
graph TB
    INPUT["Input Latents [B, N, C]"]
    CALC["Calculate num_cond_latents_thw<br/>= num_cond_latents * (N / T)"]
    
    SPLIT["Split latents"]
    COND_PART["Conditioning Part<br/>[B, num_cond_latents_thw, C]"]
    NOISE_PART["Noise Part<br/>[B, N - num_cond_latents_thw, C]"]
    
    PROCESS["_process_cross_attn<br/>(x_noise, cond, kv_seqlen)"]
    
    ZEROS["Create zeros<br/>[B, num_cond_latents_thw, C]"]
    CONCAT["torch.cat([zeros, output_noise])"]
    
    OUTPUT["Output [B, N, C]"]
    
    INPUT --> CALC
    CALC --> SPLIT
    SPLIT --> COND_PART
    SPLIT --> NOISE_PART
    
    NOISE_PART --> PROCESS
    PROCESS --> CONCAT
    COND_PART --> ZEROS
    ZEROS --> CONCAT
    CONCAT --> OUTPUT
```

The spatial-temporal conversion accounts for the 3D layout of video latents:
```python
num_cond_latents_thw = num_cond_latents * (N // shape[0])
```

This converts frame-based conditioning count to token-based indexing. The conditioning frames are replaced with zeros in the output, while only noise frames undergo cross-attention ([longcat_video/modules/attention.py:269-276]()). This design ensures that reference frames maintain their structure without modification during the attention operation.

**Sources:** [longcat_video/modules/attention.py:260-276]()

---

## Backend Implementation Matrix

The following table summarizes the three supported attention backends and their characteristics:

| Backend | Function | Import Path | Key Feature |
|---------|----------|-------------|-------------|
| FlashAttention-3 | `flash_attn_varlen_func` | `flash_attn_interface` | Optimized for H100/H800 GPUs |
| FlashAttention-2 | `flash_attn_varlen_func` | `flash_attn` | General CUDA optimization |
| xFormers | `memory_efficient_attention` | `xformers.ops` | Broad GPU compatibility |

### Backend Selection Flow

```mermaid
graph TD
    START["_process_cross_attn called"]
    
    CHECK_FA3{"enable_flashattn3?"}
    CHECK_FA2{"enable_flashattn2?"}
    CHECK_XFORM{"enable_xformers?"}
    
    FA3["Use flash_attn_interface<br/>flash_attn_varlen_func"]
    FA2["Use flash_attn<br/>flash_attn_varlen_func"]
    XFORM["Use xformers.ops<br/>memory_efficient_attention<br/>with BlockDiagonalMask"]
    ERROR["RuntimeError:<br/>Unsupported attention operations"]
    
    START --> CHECK_FA3
    CHECK_FA3 -->|"True"| FA3
    CHECK_FA3 -->|"False"| CHECK_FA2
    CHECK_FA2 -->|"True"| FA2
    CHECK_FA2 -->|"False"| CHECK_XFORM
    CHECK_XFORM -->|"True"| XFORM
    CHECK_XFORM -->|"False"| ERROR
```

All three backends support variable-length sequences, but use different APIs:
- **FlashAttention**: Uses `cu_seqlens_q` and `cu_seqlens_k` parameters [longcat_video/modules/attention.py:228-232]().
- **xFormers**: Uses `attn_bias=BlockDiagonalMask` [longcat_video/modules/attention.py:246]().

The backend is selected at model initialization and remains fixed throughout inference.

**Sources:** [longcat_video/modules/attention.py:221-248]()

---

## Integration with the Diffusion Transformer

The `MultiHeadCrossAttention` module is instantiated within each transformer block of the `LongCatVideoTransformer3DModel`. The following diagram shows the typical data flow:

```mermaid
graph TB
    subgraph "Transformer Block"
        LATENT["Latent Tokens<br/>[B, N, C]"]
        NORM1["RMSNorm"]
        SELF_ATTN["Self-Attention<br/>(Attention class)"]
        
        NORM2["RMSNorm"]
        CROSS_ATTN["Cross-Attention<br/>(MultiHeadCrossAttention)"]
        
        NORM3["RMSNorm"]
        FFN["Feed-Forward Network"]
        
        OUTPUT["Output Tokens<br/>[B, N, C]"]
    end
    
    subgraph "External Inputs"
        TEXT_EMB["Text Embeddings<br/>from UMT5"]
        AUDIO_EMB["Audio Embeddings<br/>(Avatar mode)"]
        KV_LEN["Sequence Lengths"]
    end
    
    LATENT --> NORM1
    NORM1 --> SELF_ATTN
    SELF_ATTN --> NORM2
    
    NORM2 --> CROSS_ATTN
    TEXT_EMB --> CROSS_ATTN
    AUDIO_EMB --> CROSS_ATTN
    KV_LEN --> CROSS_ATTN
    
    CROSS_ATTN --> NORM3
    NORM3 --> FFN
    FFN --> OUTPUT
```

### Conditioning Flow

1. **Text Conditioning**: Text prompts are encoded by UMT5 into embeddings that are passed to `MultiHeadCrossAttention` as the `cond` parameter.
2. **Audio Conditioning** (Avatar mode): Audio features are projected via `AudioProjModel` [longcat_video/modules/avatar/blocks.py:8-40]() and concatenated with text embeddings to form the cross-attention conditioning.
3. **Sequence Lengths**: The `kv_seqlen` parameter allows different conditioning lengths per batch element (e.g., variable text prompt lengths) [longcat_video/modules/attention.py:211-213]().

The cross-attention mechanism enables the diffusion model to selectively attend to relevant parts of the conditioning information, allowing fine-grained control over video content based on text descriptions or audio signals.

**Sources:** [longcat_video/modules/attention.py:184-276](), [longcat_video/modules/avatar/blocks.py:8-88]()

---

## Summary

The `MultiHeadCrossAttention` class provides the critical mechanism for conditioning video generation on external modalities:

- **Separate Query/Key-Value Paths**: Queries from latents, keys/values from conditioning.
- **Variable-Length Support**: Efficient batched processing of different conditioning lengths via `cu_seqlens`.
- **Conditional Latent Handling**: Special processing mode for image-to-video tasks to preserve reference frame structure.
- **Multiple Backends**: FlashAttention-2, FlashAttention-3, and xFormers support for hardware optimization.
- **No Positional Encoding**: Relies on pre-encoded positional information from text/audio encoders.

This design enables flexible multi-modal conditioning while maintaining computational efficiency through optimized attention kernels.

**Sources:** [longcat_video/modules/attention.py:184-276]()

---

# Page: KV Caching for Inference

# KV Caching for Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/attention.py
- longcat_video/pipeline_longcat_video_avatar.py

</details>



## Purpose and Scope

This document describes the Key-Value (KV) caching mechanism used in LongCat-Video for efficient video continuation inference. KV caching enables significant performance improvements by reusing self-attention computations for conditioning frames that remain unchanged throughout the denoising process.

For general information about video continuation, see [Video Continuation (VC)](#4.3). For attention mechanism details, see [Attention Module Architecture](#6.1).

---

## Conceptual Overview

KV caching is an optimization technique that exploits the temporal locality of video continuation tasks. During video continuation, the first `num_cond_frames` frames serve as conditioning input and remain constant across all denoising timesteps. In standard self-attention, these conditioning frames would be reprocessed at every timestep, resulting in redundant computation.

### Key Benefits

| Benefit | Description |
|---------|-------------|
| **Computation Reduction** | Eliminates redundant self-attention computation for conditioning frames across all timesteps. |
| **Memory Efficiency** | Stores only key-value pairs instead of recomputing full attention for conditioning frames. |
| **Latency Improvement** | Reduces per-step inference time in video continuation by 15-30% depending on number of conditioning frames. |
| **Seamless Integration** | Works transparently with existing attention backends (FlashAttention, xFormers, BSA). |

### Caching Strategy

The system caches key (K) and value (V) tensors from the self-attention mechanism for conditioning latent frames. These cached tensors are then reused across all denoising steps, while only the query (Q) tensor needs to be recomputed for the evolving noise frames.

**Sources:** [longcat_video/pipeline_longcat_video.py:854-897](), [longcat_video/modules/attention.py:107-181]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Video Continuation Pipeline"
        INPUT["Input Video Frames<br/>(num_cond_frames)"]
        VAE_ENC["VAE Encode"]
        COND_LAT["Conditioning Latents<br/>(num_cond_latents)"]
        CACHE_CREATE["_cache_clean_latents()"]
        KV_DICT["kv_cache_dict<br/>{layer_idx: (k_cache, v_cache)}"]
    end
    
    subgraph "Denoising Loop"
        NOISE_LAT["Noise Latents<br/>(generated frames)"]
        CONCAT["Concatenate"]
        FULL_LAT["Full Latent Input"]
        DIT["LongCatVideoTransformer3DModel<br/>(DiT Forward Pass)"]
        UPDATE["FlowMatchEulerDiscreteScheduler<br/>(Step)"]
    end
    
    subgraph "Attention Layers"
        ATTN_IN["Attention Input"]
        QKV["nn.Linear qkv Projection"]
        Q["Query (Q)"]
        K_NEW["New Keys (K)"]
        V_NEW["New Values (V)"]
        K_CACHE["Cached Keys<br/>(k_cache)"]
        V_CACHE["Cached Values<br/>(v_cache)"]
        K_FULL["K_full = concat(k_cache, k_new)"]
        V_FULL["V_full = concat(v_cache, v_new)"]
        ATTN_COMPUTE["_process_attn<br/>(FlashAttention/xFormers/BSA)"]
        ATTN_OUT["Attention Output"]
    end
    
    INPUT --> VAE_ENC
    VAE_ENC --> COND_LAT
    COND_LAT --> CACHE_CREATE
    CACHE_CREATE --> KV_DICT
    
    NOISE_LAT --> DIT
    KV_DICT --> DIT
    DIT --> ATTN_IN
    
    ATTN_IN --> QKV
    QKV --> Q
    QKV --> K_NEW
    QKV --> V_NEW
    
    KV_DICT -.provides.-> K_CACHE
    KV_DICT -.provides.-> V_CACHE
    
    K_CACHE --> K_FULL
    K_NEW --> K_FULL
    V_CACHE --> V_FULL
    V_NEW --> V_FULL
    
    K_FULL --> ATTN_COMPUTE
    V_FULL --> ATTN_COMPUTE
    Q --> ATTN_COMPUTE
    
    ATTN_COMPUTE --> ATTN_OUT
    ATTN_OUT --> UPDATE
    UPDATE -.next iteration.-> NOISE_LAT
```

**Diagram: KV Cache Flow in Video Continuation**

The diagram shows how conditioning latents are cached once at initialization, then reused across all denoising iterations by concatenating cached KV pairs with newly computed ones for noise frames.

**Sources:** [longcat_video/pipeline_longcat_video.py:1022-1082](), [longcat_video/modules/attention.py:149-181]()

---

## Cache Lifecycle

The KV cache follows a three-phase lifecycle during video continuation inference:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> CacheCreation: use_kv_cache=True
    Initialization --> StandardMode: use_kv_cache=False
    
    CacheCreation --> Encoding: VAE encode cond frames
    Encoding --> CleanPass: _cache_clean_latents()
    CleanPass --> CacheReady: kv_cache_dict populated
    
    CacheReady --> DenoisingLoop: Enter loop
    
    DenoisingLoop --> AttentionForward: Each timestep
    AttentionForward --> KVConcatenation: forward_with_kv_cache()
    KVConcatenation --> AttentionCompute: Concat cached + new KV
    AttentionCompute --> SchedulerStep: Output noise prediction
    SchedulerStep --> DenoisingLoop: Continue if steps remain
    
    DenoisingLoop --> Concatenation: Loop complete
    Concatenation --> Output: Concat cond + noise latents
    Output --> CacheCleanup: _clear_cache()
    CacheCleanup --> [*]
    
    StandardMode --> StandardDenoising: Regular forward()
    StandardDenoising --> Output2: No cache used
    Output2 --> [*]
```

**Diagram: KV Cache Lifecycle State Machine**

### Phase 1: Cache Creation

The cache is initialized before the denoising loop begins, using conditioning latents extracted from input video frames.

| Step | Method | Description |
|------|--------|-------------|
| 1 | `prepare_latents()` | Encode conditioning frames to latent space via VAE. |
| 2 | `_cache_clean_latents()` | Perform single forward pass with `return_kv=True` and `skip_crs_attn=True`. |
| 3 | Store in `kv_cache_dict` | Dictionary mapping layer indices to `(k_cache, v_cache)` tuples. |

**Code Reference:** [longcat_video/pipeline_longcat_video.py:330-342]()

In `_cache_clean_latents`, the model performs a pass over the clean conditioning frames to extract the KV pairs that will be constant throughout the generation process.

### Phase 2: Cache Utilization

During the denoising loop, cached KV pairs are reused at each timestep via the `forward_with_kv_cache` method in `Attention` layers.

**Code Reference:** [longcat_video/modules/attention.py:149-181]()

The `forward_with_kv_cache` implementation handles the integration of cached data:
1. It projects the input `x` (the current noise frames) to get `q`, `k`, and `v`.
2. It retrieves `k_cache` and `v_cache` from the provided `kv_cache` tuple.
3. It concatenates the cached keys/values with the new ones: `k_full = torch.cat([k_cache, k], dim=2)`.
4. It applies `RotaryPositionalEmbedding` (RoPE 3D) to the padded sequence to maintain spatial-temporal alignment.
5. It performs the attention computation using the full sequence for context but only predicting outputs for the current query frames.

### Phase 3: Cache Cleanup

After generation completes, the cache is explicitly cleared to free GPU memory using `_clear_cache()`.

**Code Reference:** [longcat_video/pipeline_longcat_video.py:347-350]()

**Sources:** [longcat_video/pipeline_longcat_video.py:327-350](), [longcat_video/modules/attention.py:149-181]()

---

## Integration with Video Continuation

The KV cache mechanism is tightly integrated with the `generate_vc` method, controlled by the `use_kv_cache` parameter.

### Denoising Loop Comparison

```mermaid
graph TB
    subgraph "Without KV Cache (use_kv_cache=False)"
        INPUT1["Full Latents<br/>[cond + noise]"]
        ATTN1["Attention.forward()"]
        TIMESTEP1["timestep[:, :num_cond_latents] = 0"]
        PRED1["Noise Prediction"]
        STEP1["Scheduler.step()<br/>latents[:, :, num_cond_latents:]"]
    end
    
    subgraph "With KV Cache (use_kv_cache=True)"
        INPUT2["Noise Latents Only<br/>(cond frames cached)"]
        CACHE2["kv_cache_dict"]
        ATTN2["Attention.forward_with_kv_cache()"]
        PRED2["Noise Prediction"]
        STEP2["Scheduler.step()<br/>latents (all frames)"]
        RECON["Concatenate<br/>cond + denoised"]
    end
    
    INPUT1 --> TIMESTEP1
    TIMESTEP1 --> ATTN1
    ATTN1 --> PRED1
    PRED1 --> STEP1
    
    INPUT2 --> ATTN2
    CACHE2 --> ATTN2
    ATTN2 --> PRED2
    PRED2 --> STEP2
    STEP2 --> RECON
```

**Diagram: Denoising Loop with and without KV Cache**

### Implementation in LongCatVideoPipeline

**Parameter Declaration:** [longcat_video/pipeline_longcat_video.py:854]()

**Cache Initialization Block:** [longcat_video/pipeline_longcat_video.py:1022-1028]()
When `use_kv_cache` is enabled, the `latents` tensor is sliced to separate the conditioning frames, which are then processed by `_cache_clean_latents`.

**DiT Forward Pass:** [longcat_video/pipeline_longcat_video.py:1045-1052]()
The `LongCatVideoTransformer3DModel` (DiT) receives the `kv_cache_dict`. Inside the transformer blocks, the `Attention` layers check for this dictionary and call `forward_with_kv_cache`.

**Conditional Scheduler Step:** [longcat_video/pipeline_longcat_video.py:1072-1082]()
The scheduler updates the latents. If caching is used, the conditioning latents (which were removed for the DiT pass) are concatenated back to the denoised latents to maintain the full sequence for the next step or final output.

**Sources:** [longcat_video/pipeline_longcat_video.py:1022-1082]()

---

## Memory Management

### CPU Offloading

The system supports offloading cached KV tensors to CPU memory via the `offload_kv_cache` parameter in `generate_vc`, trading computation time for GPU memory savings.

**Parameter Usage:** [longcat_video/pipeline_longcat_video.py:892-895]()

### Memory Footprint

The memory overhead is proportional to the number of conditioning frames and the model depth. For a 32-layer DiT model at high resolution, the cache can occupy several gigabytes. This is a trade-off for the ~20% speedup in inference time per step.

**Sources:** [longcat_video/pipeline_longcat_video.py:892-895](), [longcat_video/pipeline_longcat_video.py:330-342]()

---

## RoPE 3D Positional Embedding Handling

Correctly handling `RotaryPositionalEmbedding` (RoPE 3D) is critical when using cached KV pairs. The tokens must maintain their absolute spatial-temporal coordinates even when the input sequence is truncated.

[longcat_video/modules/attention.py:167-172]()

```python
if num_cond_latents is not None and num_cond_latents > 0:
    k_full = torch.cat([k_cache, k], dim=2).contiguous()
    v_full = torch.cat([v_cache, v], dim=2).contiguous()
    q_padding = torch.cat([torch.empty_like(k_cache), q], dim=2).contiguous()
    q_padding, k_full = self.rope_3d(q_padding, k_full, (T + num_cond_latents, H, W))
    q = q_padding[:, :, -N:].contiguous()
```

By padding the query `q` with an empty tensor of the same size as the cache, the `rope_3d` module calculates embeddings for the full sequence length `T + num_cond_latents`. The relevant query embeddings are then sliced out, ensuring they correspond to the correct temporal indices.

**Sources:** [longcat_video/modules/attention.py:167-172]()

---

## Performance Characteristics

### Compatibility

KV caching is compatible with all attention backends defined in `Attention._process_attn`:

| Backend | Implementation Source |
|---------|-----------------------|
| **FlashAttention-2** | `from flash_attn import flash_attn_func` [longcat_video/modules/attention.py:81]() |
| **FlashAttention-3** | `from flash_attn_interface import flash_attn_func` [longcat_video/modules/attention.py:68]() |
| **xFormers** | `import xformers.ops` [longcat_video/modules/attention.py:93]() |
| **Block Sparse Attention (BSA)** | `from ..block_sparse_attention.bsa_interface import flash_attn_bsa_3d` [longcat_video/modules/attention.py:10]() |

The `_process_attn` wrapper [longcat_video/modules/attention.py:50-105]() handles the underlying hardware-specific optimizations regardless of whether the KV pairs are cached or freshly computed.

**Sources:** [longcat_video/modules/attention.py:50-105](), [longcat_video/modules/attention.py:149-181]()

---

## API Reference Summary

### Pipeline Methods

| Method | File | Purpose |
|--------|------|---------|
| `_cache_clean_latents` | [longcat_video/pipeline_longcat_video.py:330]() | Initializes the `kv_cache_dict` using a clean pass of conditioning frames. |
| `_get_kv_cache_dict` | [longcat_video/pipeline_longcat_video.py:344]() | Accessor for the internal cache dictionary. |
| `_clear_cache` | [longcat_video/pipeline_longcat_video.py:347]() | Clears the dictionary and empties CUDA cache. |

### Attention Methods

| Method | File | Purpose |
|--------|------|---------|
| `forward` | [longcat_video/modules/attention.py:107]() | Standard forward pass; can return KV if `return_kv=True`. |
| `forward_with_kv_cache` | [longcat_video/modules/attention.py:149]() | Optimized forward pass using external `kv_cache`. |

**Sources:** [longcat_video/pipeline_longcat_video.py:327-350](), [longcat_video/modules/attention.py:107-181]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/context_parallel/ulysses_wrapper.py

</details>



## Purpose and Scope

This document describes LongCat-Video's distributed computing infrastructure, which enables efficient multi-GPU inference through context parallelism (CP). The system partitions the spatial-temporal dimensions of video latents across multiple GPUs, allowing for the generation of high-resolution, long-duration videos that exceed the VRAM capacity of a single device.

This page provides a high-level overview of the distributed architecture and 2D device mesh organization. For deep technical details on specific implementations, see:
- [Context Parallelism](#7.1) — Details on 2D mesh topology, spatial splitting logic, and `GatherFunction2D`/`SplitFunction2D` autograd operations.
- [Multi-GPU Inference Setup](#7.2) — Practical guide to initializing the distributed environment and configuring `context_parallel_size`.

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:1-219](), [README.md:88-123]()

---

## Context Parallelism Overview

Context parallelism is the primary distributed strategy in LongCat-Video. Unlike standard data parallelism, CP splits the input sequence (video tokens) along spatial dimensions while keeping a full copy of the model weights on each GPU.

### System Architecture to Code Mapping

The following diagram bridges the high-level distributed concepts to the specific code entities in the `context_parallel` module.

**Distributed System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Distributed Environment"
        Init["init_context_parallel()"]
        Mesh["Device Mesh (dp x cp)"]
        Util["context_parallel_util.py"]
    end

    subgraph "Communication Logic"
        A2A["all_to_all()"]
        UlyWrap["ulysses_wrapper()"]
        UlyUtil["ulysses_wrapper.py"]
    end

    subgraph "Tensor Operations"
        Split2D["split_tensor_in_cp_2d()"]
        Gather2D["GatherFunction2D"]
        SplitF2D["SplitFunction2D"]
    end

    Init -- "creates" --> Mesh
    Mesh -- "managed by" --> Util
    Util -- "implements" --> Split2D
    Util -- "implements" --> Gather2D
    Util -- "implements" --> SplitF2D

    UlyUtil -- "uses" --> A2A
    UlyWrap -- "calls" --> A2A
    A2A -- "queries" --> Util
```
**Sources:** [longcat_video/context_parallel/context_parallel_util.py:13-38](), [longcat_video/context_parallel/ulysses_wrapper.py:7-116]()

---

## 2D Device Mesh Architecture

LongCat-Video organizes GPUs into a 2D mesh structure defined by `(dp_size, cp_size)`. This allows for a hybrid approach where multiple context-parallel groups can operate as data-parallel replicas.

| Entity | Code Reference | Role |
| :--- | :--- | :--- |
| **DP Group** | `get_dp_group()` | Handles data parallelism (replicated models). |
| **CP Group** | `get_cp_group()` | Handles context parallelism (split spatial dimensions). |
| **Mesh Initialization** | `init_device_mesh` | Creates the 2D topology in `init_context_parallel`. |

The mesh is initialized in `longcat_video/context_parallel/context_parallel_util.py` [26-34](). For details on rank management and topology, see [Context Parallelism](#7.1).

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:26-34](), [longcat_video/context_parallel/context_parallel_util.py:57-74]()

---

## Distributed Communication Primitives

The system provides specialized communication functions to handle the movement of video latents between GPUs during inference.

### Ulysses All-to-All
The system utilizes a "Ulysses" style attention mechanism where sequence dimensions and head dimensions are swapped via all-to-all communication. This is implemented in `ulysses_wrapper.py` and allows the attention mechanism to compute global context while tokens are distributed.

**Ulysses Communication Flow**
```mermaid
graph LR
    subgraph "Input State"
        Q1["Query (Split Seq)"]
        K1["Key (Split Seq)"]
        V1["Value (Split Seq)"]
    end

    subgraph "ulysses_a2a_in"
        A2A_In["all_to_all()"]
    end

    subgraph "Attention Computation"
        Attn["Local Attention<br/>(Full Seq, Split Heads)"]
    end

    subgraph "ulysses_a2a_out"
        A2A_Out["all_to_all()"]
    end

    Q1 & K1 & V1 --> A2A_In
    A2A_In --> Attn
    Attn --> A2A_Out
    A2A_Out --> Final["Output (Split Seq)"]
```
**Sources:** [longcat_video/context_parallel/ulysses_wrapper.py:87-116]()

### Spatial Splitting and Gathering
Tensors are partitioned spatially using `split_tensor_in_cp_2d` [91-121](). This function ensures that the height and width dimensions are divisible by the context parallel factors. Conversely, `GatherFunction2D` [142-173]() reconstructs the full video latent from the distributed chunks before final VAE decoding.

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:91-121](), [longcat_video/context_parallel/context_parallel_util.py:142-173]()

---

## Performance and Constraints

- **Divisibility**: The `world_size` must be a multiple of `context_parallel_size` [19-20]().
- **Spatial Constraints**: Sequence dimensions $H$ and $W$ must be divisible by the respective split factors [103-106]().
- **Communication Stream**: The system uses a dedicated CUDA stream (`cp_stream`) for distributed operations to overlap communication with computation where possible [50-54]().

For instructions on how to launch multi-GPU sessions and configure these parameters, see [Multi-GPU Inference Setup](#7.2).

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:19-20](), [longcat_video/context_parallel/context_parallel_util.py:50-54](), [longcat_video/context_parallel/context_parallel_util.py:103-106]()

---

# Page: Context Parallelism

# Context Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/context_parallel/ulysses_wrapper.py

</details>



## Purpose and Scope

This document describes the Context Parallelism (CP) system in LongCat-Video, which enables distributed inference across multiple GPUs by spatially partitioning video latents. Context Parallelism splits the height and width dimensions of latent tensors across GPU ranks, allowing larger videos to be processed than would fit in a single GPU's memory. The system employs a 2D mesh topology (`dp` × `cp`) and utilizes specialized communication wrappers like DeepSpeed-Ulysses for attention operations.

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:1-219](), [longcat_video/context_parallel/ulysses_wrapper.py:1-117]()

---

## Overview

Context Parallelism addresses the memory bottleneck in video generation by distributing the spatial dimensions of video latents across multiple GPUs. Unlike traditional data parallelism that replicates the entire model on each device, Context Parallelism maintains a single logical video across all ranks, with each rank processing a spatial subset.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Parallelism Type** | Spatial partitioning of latent tensors and sequence-dimension splitting |
| **Split Dimensions** | Height (H) and Width (W) of video latents via `cp_split_hw` |
| **Communication Pattern** | `all_gather` for reconstruction; `all_to_all` for Attention heads |
| **Gradient Handling** | Autograd-aware split/gather with scaling in `backward` passes |
| **Device Mesh** | 2D mesh: `(dp_size, cp_size)` initialized via `init_device_mesh` |

### System Architecture

```mermaid
graph TB
    subgraph "Context Parallel System"
        INIT["init_context_parallel()"]
        MESH["init_device_mesh<br/>(dp_size × cp_size)"]
        
        subgraph "Process Groups"
            DP_GROUP["dp_group<br/>Data Parallel Group"]
            CP_GROUP["cp_group<br/>Context Parallel Group"]
        end
        
        subgraph "Tensor Operations"
            SPLIT["split_tensor_in_cp_2d()<br/>Spatial Partitioning"]
            GATHER["GatherFunction2D<br/>Tensor Reconstruction"]
        end
        
        subgraph "Attention Parallelism"
            ULYSSES["ulysses_wrapper()<br/>DeepSpeed-Ulysses Pattern"]
            A2A["all_to_all()<br/>Head vs Seq redistribution"]
        end
        
        subgraph "Utilities"
            GET_SIZE["get_cp_size()"]
            BROADCAST["cp_broadcast()<br/>Rank 0 → All Ranks"]
        end
    end
    
    INIT --> MESH
    MESH --> DP_GROUP
    MESH --> CP_GROUP
    
    CP_GROUP --> SPLIT
    CP_GROUP --> GATHER
    CP_GROUP --> A2A
    
    ULYSSES --> A2A
    SPLIT --> ULYSSES
```

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:13-38](), [longcat_video/context_parallel/ulysses_wrapper.py:108-116]()

---

## Initialization and Device Mesh

Context Parallelism is initialized before inference begins, creating a 2D device mesh that organizes GPUs into data parallel and context parallel groups.

### Initialization Process

The `init_context_parallel()` function sets up the distributed environment using PyTorch's `DeviceMesh`:

1.  **Validation**: Ensures `world_size` is a multiple of `context_parallel_size` [longcat_video/context_parallel/context_parallel_util.py:19-20]().
2.  **Mesh Creation**: Calls `init_device_mesh("cuda", (dp_size, cp_size), mesh_dim_names=("dp", "cp"))` [longcat_video/context_parallel/context_parallel_util.py:26]().
3.  **Group Extraction**: Retrieves `dp_group` and `cp_group` from the mesh [longcat_video/context_parallel/context_parallel_util.py:29-30]().
4.  **Rank Assignment**: Stores local ranks for both DP and CP dimensions [longcat_video/context_parallel/context_parallel_util.py:33-34]().

### Global State Management

The module `context_parallel_util.py` maintains global state variables to track the distributed configuration:

| Variable | Accessor | Description |
|----------|----------|-------------|
| `cp_size` | `get_cp_size()` | Number of GPUs in the CP group [longcat_video/context_parallel/context_parallel_util.py:40-42]() |
| `cp_rank` | `get_cp_rank()` | Index of current GPU in CP group [longcat_video/context_parallel/context_parallel_util.py:72-74]() |
| `cp_group` | `get_cp_group()` | The `ProcessGroup` used for CP communication [longcat_video/context_parallel/context_parallel_util.py:62-64]() |
| `cp_stream`| `get_cp_stream()`| Dedicated CUDA stream for overlapping communication [longcat_video/context_parallel/context_parallel_util.py:50-54]() |

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:8-89]()

---

## 2D Spatial Tensor Splitting

Context Parallelism splits video latent tensors along the spatial dimensions (height and width) into a 2D grid of chunks.

### Split Strategy

The function `split_tensor_in_cp_2d` implements the partitioning logic:

1.  **Logic**: It splits the tensor first along the height dimension into `split_h` parts, then each part along the width dimension into `split_w` parts [longcat_video/context_parallel/context_parallel_util.py:111-115]().
2.  **Mapping**: Each rank picks the chunk corresponding to its `cp_rank` from the resulting list [longcat_video/context_parallel/context_parallel_util.py:117-119]().
3.  **Constraints**: Both dimensions must be divisible by their respective split factors [longcat_video/context_parallel/context_parallel_util.py:103-106]().

### Autograd Functions

The system provides custom `torch.autograd.Function` classes to handle the distributed operations:

*   **`GatherFunction2D`**: In the `forward` pass, it performs an `all_gather` across the `cp_group` and concatenates chunks to restore the full H and W [longcat_video/context_parallel/context_parallel_util.py:159-169](). In `backward`, it re-splits the gradient [longcat_video/context_parallel/context_parallel_util.py:176-184]().
*   **`SplitFunction2D`**: In the `forward` pass, it splits the tensor for the local rank [longcat_video/context_parallel/context_parallel_util.py:195](). In `backward`, it performs an `all_gather` to reconstruct the full gradient [longcat_video/context_parallel/context_parallel_util.py:204-212]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:91-212]()

---

## Ulysses All-to-All Communication

For the Attention mechanism, LongCat-Video uses a DeepSpeed-Ulysses style approach via the `ulysses_wrapper`. This allows attention to be computed on the full sequence length by redistributing attention heads across GPUs.

### The All-to-All Pattern

The core logic resides in the `all_to_all` function [longcat_video/context_parallel/ulysses_wrapper.py:7-83]():

1.  **Scatter**: Splits the tensor along a specified dimension (usually heads) and scatters to all ranks [longcat_video/context_parallel/ulysses_wrapper.py:30-47]().
2.  **Communication**: Executes `dist.all_to_all_single` [longcat_video/context_parallel/ulysses_wrapper.py:51]().
3.  **Gather**: Reorders and gathers the results along the sequence dimension [longcat_video/context_parallel/ulysses_wrapper.py:54-81]().

### Ulysses Workflow

```mermaid
sequenceDiagram
    participant QKV as "Q, K, V (Local Sequence)"
    participant A2A_IN as "ulysses_a2a_in"
    participant ATTN as "Attention Core"
    participant A2A_OUT as "ulysses_a2a_out"
    
    QKV->>A2A_IN: [B, H, S/N, D]
    Note over A2A_IN: all_to_all(scatter=Heads, gather=Seq)
    A2A_IN->>ATTN: [B, H/N, S, D]
    Note over ATTN: Full sequence attention on subset of heads
    ATTN->>A2A_OUT: [B, H/N, S, D]
    Note over A2A_OUT: all_to_all(scatter=Seq, gather=Heads)
    A2A_OUT-->>QKV: [B, H, S/N, D]
```

The `ulysses_wrapper` decorator automates this flow, ensuring that the attention core function receives tensors that are gathered across the sequence dimension but split across the head dimension [longcat_video/context_parallel/ulysses_wrapper.py:108-116]().

**Sources:** [longcat_video/context_parallel/ulysses_wrapper.py:87-116]()

---

## Communication Utilities

### Broadcasting
`cp_broadcast` is used to synchronize tensors (like text embeddings or scheduler states) from a specific rank (default 0) to all other ranks in the `cp_group` [longcat_video/context_parallel/context_parallel_util.py:84-89]().

### Optimal Splitting
`get_optimal_split` calculates the most balanced `split_h` and `split_w` for a given `cp_size`. It attempts to make the split factors as close as possible (square-like) to minimize communication boundary overhead [longcat_video/context_parallel/context_parallel_util.py:214-219]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:84-219]()

---

# Page: Multi-GPU Inference Setup

# Multi-GPU Inference Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- run_demo_avatar_multi_audio_to_video.py
- run_demo_interactive_video.py

</details>



This document explains how to configure and initialize the distributed computing environment for multi-GPU inference in LongCat-Video. It covers the sequence of initialization steps, rank management, and the configuration of `context_parallel_size` for spatial parallelism.

## Purpose and Scope

Multi-GPU inference setup involves three stages:

1. **Distributed Backend Initialization**: Configuring PyTorch Distributed with NCCL backend.
2. **Rank Assignment**: Establishing global, local, data parallel (DP), and context parallel (CP) ranks.
3. **Context Parallel Topology**: Initializing the 2D mesh (`dp_size` × `cp_size`) for spatial distribution.

This setup is required for the system's spatial splitting mechanism, which allows high-resolution video generation (up to 720p) by distributing latent patches across multiple GPUs.

---

## Distributed Environment Initialization

The initialization process follows a strict ordering to ensure proper communication between GPUs. The system uses PyTorch's Distributed Data Parallel (DDP) infrastructure with the NCCL backend for GPU-to-GPU communication.

### Initialization Flow

```mermaid
graph TB
    START["Launch Script with torchrun/launch"]
    ENV["Environment Variables<br/>RANK, LOCAL_RANK, WORLD_SIZE"]
    
    START --> ENV
    
    ENV --> CUDA["torch.cuda.set_device(local_rank)"]
    CUDA --> INIT["dist.init_process_group(backend='nccl')"]
    
    INIT --> GET_RANK["global_rank = dist.get_rank()"]
    GET_RANK --> GET_WORLD["world_size = dist.get_world_size()"]
    
    GET_WORLD --> INIT_CP["init_context_parallel(<br/>context_parallel_size,<br/>global_rank,<br/>world_size)"]
    
    INIT_CP --> MESH["init_device_mesh('cuda',<br/>(dp_size, cp_size))"]
    
    MESH --> GROUPS["Create Process Groups<br/>dp_group, cp_group"]
    
    GROUPS --> LOAD["Load Model Components<br/>with cp_split_hw"]
    
    LOAD --> READY["Ready for Inference"]
```

**Diagram: Multi-GPU Initialization Sequence**

The initialization must occur before model loading because the `LongCatVideoTransformer3DModel` (and its Avatar variant) requires `cp_split_hw` parameters at construction time to properly shard the model across GPUs [run_demo_interactive_video.py:56-64]().

### NCCL Backend Configuration

The system uses NCCL (NVIDIA Collective Communications Library) as the communication backend. A long timeout is configured to accommodate the large model size (13.6B parameters) and long generation times:

```python
dist.init_process_group(backend="nccl", timeout=datetime.timedelta(seconds=3600*24))
```

**Key Parameters:**
- `backend="nccl"`: GPU-optimized collective operations.
- `timeout`: 24-hour timeout prevents premature termination during model loading or intensive refinement stages [run_demo_interactive_video.py:51]().

Sources: [run_demo_interactive_video.py:47-56](), [run_demo_avatar_multi_audio_to_video.py:157-166]()

---

## Rank Management System

The system maintains four distinct rank concepts to coordinate data parallelism and spatial (context) parallelism.

### Rank Types and Relationships

```mermaid
graph LR
    subgraph "Environment"
        ENV_RANK["RANK (Global)"]
        ENV_LOCAL["LOCAL_RANK (Node)"]
    end
    
    subgraph "init_context_parallel"
        CP_UTIL["context_parallel_util.py"]
        MESH_2D["init_device_mesh"]
    end
    
    subgraph "Coordinates"
        DP_RANK["dp_rank"]
        CP_RANK["cp_rank"]
    end
    
    ENV_RANK --> CP_UTIL
    ENV_LOCAL --> CUDA_DEV["torch.cuda.set_device"]
    CP_UTIL --> MESH_2D
    MESH_2D --> DP_RANK
    MESH_2D --> CP_RANK
```

**Diagram: Rank Hierarchy and Code Entities**

Sources: [run_demo_interactive_video.py:47-53](), [longcat_video/context_parallel/context_parallel_util.py:26-34]()

### Rank Definitions

| Rank Type | Definition | Purpose | Code Reference |
|-----------|-----------|---------|----------------|
| **global_rank** | Unique ID across all processes (0 to world_size-1) | Process identification, seed calculation | `dist.get_rank()` |
| **local_rank** | GPU index on current node (0 to num_gpus-1) | CUDA device assignment | `rank % num_gpus` |
| **dp_rank** | Position in data parallel group | Batch-level parallelism coordination | `dist.get_rank(group=dp_group)` |
| **cp_rank** | Position in context parallel group | Spatial chunk assignment | `dist.get_rank(group=cp_group)` |

Sources: [run_demo_interactive_video.py:47-53](), [longcat_video/context_parallel/context_parallel_util.py:33-34]()

---

## Context Parallel Initialization

The `init_context_parallel` function in `context_parallel_util.py` establishes the 2D mesh topology.

### Initialization Function Signature

```python
def init_context_parallel(context_parallel_size: int = 1,
                          global_rank: int = 0,
                          world_size: int = 1):
```

This function performs the following steps:
1. **Validation**: Ensures `world_size` is a multiple of `context_parallel_size` [longcat_video/context_parallel/context_parallel_util.py:19-20]().
2. **Mesh Creation**: Calls `init_device_mesh` with dimensions `(dp_size, cp_size)` [longcat_video/context_parallel/context_parallel_util.py:26]().
3. **Group Assignment**: Extracts `dp_group` and `cp_group` to manage separate communication streams for batch and spatial data [longcat_video/context_parallel/context_parallel_util.py:29-30]().

### Global State Management

The module maintains global variables to track the distributed topology, accessible via getter functions:

| Getter | Variable | Description |
|--------|----------|-------------|
| `get_cp_size()` | `cp_size` | Number of GPUs in CP group |
| `get_cp_rank()` | `cp_rank` | Current GPU's rank in CP group |
| `get_cp_group()` | `cp_group` | Process group for spatial communication |
| `get_dp_group()` | `dp_group` | Process group for data parallel communication |

Sources: [longcat_video/context_parallel/context_parallel_util.py:8-11](), [longcat_video/context_parallel/context_parallel_util.py:40-75]()

---

## Optimal Spatial Split Configuration

The system calculates how to split the height (H) and width (W) dimensions of the video latent based on the `cp_size`.

### Split Factor Selection

```mermaid
graph TD
    INPUT["cp_size (e.g., 4)"]
    FIND["Find factors h, w such that h * w = cp_size"]
    MINIMIZE["Minimize |h - w| for balanced aspect ratio"]
    OUTPUT["cp_split_hw = (h, w)"]
    
    INPUT --> FIND
    FIND --> MINIMIZE
    MINIMIZE --> OUTPUT
```

**Diagram: Spatial Split Logic**

The `get_optimal_split` function ensures the spatial grid is as square as possible to minimize boundary artifacts and communication imbalance [longcat_video/context_parallel/context_parallel_util.py:238-243]().

**Common Configurations:**
- `cp_size=2`: `cp_split_hw = (1, 2)` (Splits width)
- `cp_size=4`: `cp_split_hw = (2, 2)` (2x2 Grid)
- `cp_size=8`: `cp_split_hw = (2, 4)` (2x4 Grid)

Sources: [run_demo_interactive_video.py:58](), [longcat_video/context_parallel/context_parallel_util.py:238-243]()

---

## Launching Multi-GPU Inference

The recommended way to launch is using `torchrun`, which automatically populates the required environment variables.

### Example Launch Command

```bash
torchrun --nproc_per_node=4 \
    run_demo_interactive_video.py \
    --checkpoint_dir ./models \
    --context_parallel_size 2
```

In this configuration:
- `world_size` = 4
- `cp_size` = 2
- `dp_size` = 2 (Two batches are processed simultaneously, each batch split across 2 GPUs).

Sources: [run_demo_interactive_video.py:47-53](), [longcat_video/context_parallel/context_parallel_util.py:23-24]()

### Model Loading with CP Awareness

When loading the Transformer (DiT), the `cp_split_hw` must be passed to the `from_pretrained` method:

```python
dit = LongCatVideoTransformer3DModel.from_pretrained(
    checkpoint_dir, 
    subfolder="dit", 
    cp_split_hw=cp_split_hw, 
    torch_dtype=torch.bfloat16
)
```

This ensures the internal attention layers are configured for the correct spatial sub-regions assigned to that GPU rank [run_demo_interactive_video.py:64]().

---

## Seed Management and Output Handling

### Rank-Specific Seeding
To ensure diverse generation in data-parallel modes while maintaining consistency in context-parallel modes, seeds are offset by `global_rank`:
```python
global_seed = 42
seed = global_seed + global_rank
generator = torch.Generator(device=local_rank)
generator.manual_seed(seed)
```
Sources: [run_demo_interactive_video.py:78-82]()

### Output Coordination
Only the master rank (`local_rank == 0`) should handle file I/O to prevent race conditions:
```python
if local_rank == 0:
    write_video(f"output.mp4", output_tensor, fps=15)
```
Sources: [run_demo_interactive_video.py:96-99](), [run_demo_interactive_video.py:139-142]()

---

Sources: [run_demo_interactive_video.py:41-75](), [run_demo_avatar_multi_audio_to_video.py:102-134](), [longcat_video/context_parallel/context_parallel_util.py:13-81](), [longcat_video/context_parallel/context_parallel_util.py:238-243]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/lora_utils.py
- longcat_video/modules/quantization.py

</details>



This page documents optional advanced capabilities available in LongCat-Video that enable fine-tuning, performance optimization, and customization of the video generation system. These features are designed for users who need to adapt the model to specific domains, improve inference efficiency, or understand the underlying technical mechanisms that power the generation process.

The main advanced features covered are:
- **LoRA (Low-Rank Adaptation)**: For efficient fine-tuning and task-specific adaptation (e.g., distillation or upscaling).
- **Multi-Stage Refinement**: A strategy for high-quality video generation through sequential distillation and refinement.
- **Coarse-to-Fine Generation**: Temporal and spatial strategies for handling high-resolution video.
- **Weight-Only Quantization**: INT8 optimization for reducing VRAM requirements.

For details on specific features, see the following child pages:
- [LoRA Adapters](#8.1)
- [Multi-Stage Refinement Pipeline](#8.2)
- [Coarse-to-Fine Generation](#8.3)

---

## LoRA Adapters

LoRA (Low-Rank Adaptation) enables efficient adaptation of the LongCat-Video model by training low-rank decomposition matrices that are added to existing linear layers. This approach allows domain adaptation and task-specific behavior with minimal trainable parameters compared to full model fine-tuning.

### LoRA Architecture and Implementation
The system uses `LoRAModule` [longcat_video/modules/lora_utils.py:27-78]() to wrap individual `Linear` or `QuantizedLinear` layers. For multi-head outputs, `LoRAUPParallel` [longcat_video/modules/lora_utils.py:15-24]() is used to split the input and apply separate projections.

The `LoRANetwork` [longcat_video/modules/lora_utils.py:81-181]() manages these modules, providing a unified interface to:
- Load state dicts and map them to model components [longcat_video/modules/lora_utils.py:102-146]().
- Adjust the `multiplier` for effect intensity [longcat_video/modules/lora_utils.py:158-161]().
- Toggle LoRA on or off during inference via `set_use_lora` [longcat_video/modules/lora_utils.py:163-166]().

In the LongCat-Video pipeline, specific LoRAs are used for different stages:
- **`cfg_step_lora`**: Used during the distillation stage (16 steps) to maintain quality at lower step counts.
- **`refinement_lora`**: Applied during the refinement stage for 720p upscaling.

For details, see [LoRA Adapters](#8.1).

Sources: [longcat_video/modules/lora_utils.py:15-181]()

---

## Multi-Stage Refinement Pipeline

LongCat-Video employs a three-stage strategy to achieve high-fidelity video generation while maintaining computational efficiency.

| Stage | Description | Key Mechanism |
|-------|-------------|---------------|
| **Base Generation** | Initial video generation at 480p. | Standard Diffusion/Flow-matching |
| **Distillation** | Fast sampling refinement (16 steps). | `cfg_step_lora` adaptation |
| **Refinement** | Upscaling to 720p with enhanced detail. | `refinement_lora` & `generate_refine` |

The `generate_refine` method orchestrates these transitions, often involving spatial or temporal refinement to boost resolution and smoothness.

For details, see [Multi-Stage Refinement Pipeline](#8.2).

---

## Coarse-to-Fine Generation

To handle the complexity of high-resolution video, the system implements a coarse-to-fine strategy across both temporal and spatial axes. This allows the model to first establish global structure (coarse) before filling in fine-grained textures and motion details (fine).

- **Temporal Coarse-to-Fine**: Managing frame consistency across long durations.
- **Spatial Coarse-to-Fine**: Progressing from base latent resolutions to high-definition outputs.

For details, see [Coarse-to-Fine Generation](#8.3).

---

## INT8 Weight-Only Quantization

To enable inference on consumer hardware, LongCat-Video supports INT8 weight-only quantization via the `QuantizedLinear` layer [longcat_video/modules/quantization.py:12-51]().

### Quantization Logic
The system uses per-channel symmetric quantization. The weights are scaled and rounded to `int8` range [-128, 127] [longcat_video/modules/quantization.py:41-42](). During the forward pass, weights are dequantized back to the input's `compute_dtype` (e.g., `bfloat16`) for the linear operation [longcat_video/modules/quantization.py:27-31]().

```mermaid
graph LR
    subgraph "Quantization Process (quantize_model)"
        LINEAR["nn.Linear<br/>(FP32/BF16)"]
        SKIP_CHECK{"In Skip Patterns?"}
        QL_CREATE["QuantizedLinear.from_linear()"]
        
        LINEAR --> SKIP_CHECK
        SKIP_CHECK -- No --> QL_CREATE
        SKIP_CHECK -- Yes --> LINEAR
    end

    subgraph "QuantizedLinear Forward"
        X["Input x"]
        W_INT8["weight_int8"]
        W_SCALE["weight_scale"]
        DEQUANT["Dequantize:<br/>W_INT8 * W_SCALE"]
        F_LINEAR["F.linear(x, weight, bias)"]
        
        X --> F_LINEAR
        W_INT8 --> DEQUANT
        W_SCALE --> DEQUANT
        DEQUANT --> F_LINEAR
    end
```
**Quantization Lifecycle**

The `quantize_model` function [longcat_video/modules/quantization.py:60-90]() automatically replaces `nn.Linear` layers while skipping precision-sensitive layers like `final_layer.linear` [longcat_video/modules/quantization.py:55-57]().

Sources: [longcat_video/modules/quantization.py:12-90]()

---

## System Integration Diagram

The following diagram illustrates how advanced features like LoRA and Quantization interface with the core `LongCatVideoTransformer3DModel`.

```mermaid
graph TD
    subgraph "Transformer Block"
        subgraph "Attention / MLP"
            direction TB
            BASE_OP["QuantizedLinear<br/>(INT8 Weights)"]
            LORA_MOD["LoRAModule<br/>(Rank Decomposition)"]
            
            INPUT["Input Tensor"] --> BASE_OP
            INPUT --> LORA_MOD
            
            BASE_OP --> ADD["Summation"]
            LORA_MOD --> ADD
            ADD --> OUTPUT["Output Tensor"]
        end
    end

    PIPELINE["LongCatVideoPipeline"] -- "set_use_lora()" --> LORA_MOD
    LOADER["load_quantized_dit()"] -- "Instantiates" --> BASE_OP
```
**Advanced Feature Integration in Code Entity Space**

Sources: [longcat_video/modules/lora_utils.py:27-78](), [longcat_video/modules/quantization.py:12-51](), [longcat_video/modules/quantization.py:158-188]()

---

# Page: LoRA Adapters

# LoRA Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/avatar/longcat_video_dit_avatar.py
- longcat_video/modules/lora_utils.py

</details>



## Purpose and Scope

This document explains the LoRA (Low-Rank Adaptation) system used in LongCat-Video to enable efficient task-specific fine-tuning without duplicating the full 13.6B parameter model. The system provides specialized adapters: `cfg_step_lora` for distillation and `refinement_lora` for super-resolution upscaling. It details the implementation of `LoRAModule` and `LoRANetwork` which inject trainable low-rank matrices into the model's linear layers.

Sources: [longcat_video/modules/lora_utils.py:1-200](), [longcat_video/modules/avatar/longcat_video_dit_avatar.py:15-15]()

---

## LoRA System Architecture

The LoRA implementation follows the principle of replacing the forward method of target linear modules with a modified path that adds a low-rank delta to the original output.

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        ADAPTER["LoRA Adapter"]
        RANK["Rank / Dimension"]
        ALPHA["Scaling Factor"]
    end

    subgraph "Code Entity Space (lora_utils.py)"
        NET["LoRANetwork class"]
        MOD["LoRAModule class"]
        UP["LoRAUPParallel class"]
        CREATE["create_lora_network()"]
    end

    ADAPTER -- "represented by" --> NET
    RANK -- "mapped to" --> lora_dim["lora_dim parameter"]
    ALPHA -- "mapped to" --> alpha_scale["alpha_scale buffer"]
    MOD -- "contains" --> lora_down["lora_down: nn.Linear"]
    MOD -- "contains" --> lora_up["lora_up: nn.Linear / LoRAUPParallel"]

    CREATE -- "instantiates" --> NET
    NET -- "manages many" --> MOD
    MOD -- "uses for split heads" --> UP
```

**Diagram 1: Mapping LoRA Concepts to Code Entities**

Sources: [longcat_video/modules/lora_utils.py:15-197]()

### Core Components

1.  **LoRAModule**: The fundamental unit that wraps an existing `Linear` or `QuantizedLinear` module. It contains `lora_down` (projection to rank $r$) and `lora_up` (projection back to output dimension) [longcat_video/modules/lora_utils.py:27-75]().
2.  **LoRAUPParallel**: A specialized container used when a target linear layer's output is split into multiple parts (e.g., QKV projections). It handles parallel processing of these chunks through separate LoRA up-projections [longcat_video/modules/lora_utils.py:15-24]().
3.  **LoRANetwork**: A manager class that parses a loaded `state_dict`, identifies target modules in the `LongCatVideoTransformer3DModel`, and instantiates the corresponding `LoRAModule` instances [longcat_video/modules/lora_utils.py:81-181]().

---

## LoRA Implementation Details

### Module Injection
The `LoRANetwork` identifies target modules by parsing keys in the provided `state_dict`. It maps names like `lora___lorahyphen___blocks___lorahyphen___0___lorahyphen___attn___lorahyphen___qkv` back to the actual model attributes using `getattr` recursion [longcat_video/modules/lora_utils.py:102-119]().

### Mathematical Operation
For a base layer $y = Wx$, the LoRA modification conceptually performs:
$$y = Wx + \frac{\alpha}{r} \cdot \text{multiplier} \cdot (B \cdot A \cdot x)$$
Where:
*   $A$ is `lora_down` [longcat_video/modules/lora_utils.py:57-57]()
*   $B$ is `lora_up` [longcat_video/modules/lora_utils.py:58-58]()
*   $\alpha/r$ is `alpha_scale` [longcat_video/modules/lora_utils.py:63-64]()

### Parallel Head Support
The implementation supports `n_seperate > 1`, which is used for layers like combined QKV projections. In this mode, `lora_up` uses `LoRAUPParallel` to apply distinct up-projections to chunks of the hidden state [longcat_video/modules/lora_utils.py:49-55]().

Sources: [longcat_video/modules/lora_utils.py:27-75](), [longcat_video/modules/lora_utils.py:123-141]()

---

## LoRA Adapter Loading Workflow

```mermaid
graph TB
    subgraph "Initialization"
        BASE["LongCatVideoTransformer3DModel"]
        CKPT["checkpoint_dir/lora/*.safetensors"]
    end
    
    subgraph "Loading Phase (lora_utils.py)"
        LD["load_file()"]
        CREATE["create_lora_network()"]
        NET["LoRANetwork instance"]
        LD --> CREATE
        CREATE --> NET
    end
    
    subgraph "Activation Phase"
        ENABLE["set_use_lora(True)"]
        MULT["set_multiplier(val)"]
        NET --> ENABLE
        NET --> MULT
    end
    
    subgraph "Inference"
        FWD["Transformer Forward Pass"]
        ENABLE --> FWD
    end
    
    BASE --> CREATE
    CKPT --> LD
```

**Diagram 2: LoRA Lifecycle and Management**

Sources: [longcat_video/modules/lora_utils.py:81-181](), [longcat_video/modules/lora_utils.py:183-197]()

---

## Specialized Adapters

### cfg_step_lora: Distillation Adapter
This adapter enables distilled generation with reduced inference steps (typically 16 steps) while maintaining quality. It allows the model to operate effectively with a `guidance_scale` of 1.0 by internalizing Classifier-Free Guidance during training.

### refinement_lora: Super-Resolution Adapter
Specialized for spatial and temporal refinement, this adapter upscales videos from 480p to 720p. It is typically used in conjunction with Block Sparse Attention (BSA) to manage the increased sequence length of high-resolution frames.

---

## LoRA Management API

The `LoRANetwork` class provides methods to control the behavior of all registered modules simultaneously.

| Method | Purpose | Implementation |
| :--- | :--- | :--- |
| `set_multiplier(multiplier)` | Adjusts the influence of the LoRA weights. | Iterates through `self.loras` and updates `lora.multiplier` [longcat_video/modules/lora_utils.py:158-161](). |
| `set_use_lora(use_lora)` | Enables or disables the LoRA path globally. | Updates the `use_lora` boolean flag in every `LoRAModule` [longcat_video/modules/lora_utils.py:163-166](). |
| `prepare_optimizer_params(lr)` | Collects parameters for fine-tuning. | Filters `lora_down` and `lora_up` parameters for the optimizer [longcat_video/modules/lora_utils.py:168-181](). |

Sources: [longcat_video/modules/lora_utils.py:158-181]()

---

## Avatar Integration

In the `LongCat-Video-Avatar` extension, LoRA utilities are imported to facilitate character-specific or motion-specific adaptations within the `LongCatAvatarSingleStreamBlock` architecture. The `create_lora_network` function is the primary entry point for integrating these adapters into the Avatar DiT.

Sources: [longcat_video/modules/avatar/longcat_video_dit_avatar.py:15-15]()

---

# Page: Multi-Stage Refinement Pipeline

# Multi-Stage Refinement Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_demo_interactive_video.py

</details>



## Purpose and Scope

This document describes the three-stage progressive refinement strategy used by LongCat-Video to generate high-quality 720p video at 30fps from lower-resolution intermediate outputs. The multi-stage approach balances generation quality with computational efficiency by progressively enhancing video through: (1) base generation at 480p, (2) distilled generation with reduced inference steps, and (3) spatial/temporal refinement to 720p.

For information about individual generation modes (T2V, I2V, VC) that utilize this pipeline, see [Generation Modes](#4). For details about the LoRA adapters used in stages 2 and 3, see [LoRA Adapters](#8.1). For the coarse-to-fine strategy along temporal and spatial axes, see [Coarse-to-Fine Generation](#8.3).

---

## Overview

The multi-stage refinement pipeline consists of three distinct stages, each using different model configurations and inference parameters. The stages are executed sequentially, with each stage's output serving as input to the next.

### Three-Stage Architecture

```mermaid
graph TB
    subgraph Stage1["Stage 1: Base Generation"]
        S1_INPUT["Input: prompt + negative_prompt"]
        S1_MODEL["LongCatVideoTransformer3DModel<br/>No adapters loaded"]
        S1_PARAMS["Parameters:<br/>height=480, width=832<br/>num_frames=93<br/>num_inference_steps=50<br/>guidance_scale=4.0"]
        S1_OUTPUT["Output: 480p @ 15fps<br/>93 frames"]
        
        S1_INPUT --> S1_MODEL
        S1_MODEL --> S1_PARAMS
        S1_PARAMS --> S1_OUTPUT
    end
    
    subgraph Stage2["Stage 2: Distillation"]
        S2_LOAD["dit.load_lora('cfg_step_lora')"]
        S2_ENABLE["dit.enable_loras(['cfg_step_lora'])"]
        S2_COMPILE["Optional: torch.compile(dit)"]
        S2_PARAMS["Parameters:<br/>height=480, width=832<br/>num_frames=93<br/>num_inference_steps=16<br/>guidance_scale=1.0<br/>use_distill=True"]
        S2_OUTPUT["Output: 480p @ 15fps<br/>93 frames"]
        S2_DISABLE["dit.disable_all_loras()"]
        
        S2_LOAD --> S2_ENABLE
        S2_ENABLE --> S2_COMPILE
        S2_COMPILE --> S2_PARAMS
        S2_PARAMS --> S2_OUTPUT
        S2_OUTPUT --> S2_DISABLE
    end
    
    subgraph Stage3["Stage 3: Refinement"]
        S3_LOAD["dit.load_lora('refinement_lora')"]
        S3_ENABLE["dit.enable_loras(['refinement_lora'])"]
        S3_BSA["dit.enable_bsa()"]
        S3_COMPILE["Optional: torch.compile(dit)"]
        S3_PARAMS["Parameters:<br/>stage1_video (from Stage 2)<br/>num_inference_steps=50<br/>spatial_refine_only flag"]
        S3_OUTPUT["Output: 720p @ 30fps<br/>or 720p @ 15fps (spatial only)"]
        S3_DISABLE["dit.disable_all_loras()<br/>dit.disable_bsa()"]
        
        S3_LOAD --> S3_ENABLE
        S3_ENABLE --> S3_BSA
        S3_BSA --> S3_COMPILE
        S3_COMPILE --> S3_PARAMS
        S3_PARAMS --> S3_OUTPUT
        S3_OUTPUT --> S3_DISABLE
    end
    
    S1_OUTPUT --> S2_LOAD
    S2_OUTPUT --> S3_LOAD
```

**Sources:** [run_demo_interactive_video.py:84-171](), [longcat_video/pipeline_longcat_video.py:59-80]()

---

## Stage 1: Base Generation

Stage 1 performs the initial video generation using the base 13.6B parameter DiT model without any adapter modifications. This stage operates at 480p resolution with full 50 inference steps to establish the fundamental content and motion.

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `height` | 480 | Base resolution height [run_demo_interactive_video.py:88]() |
| `width` | 832 | Base resolution width (16:9 aspect ratio) [run_demo_interactive_video.py:89]() |
| `num_frames` | 93 | Total frames generated [run_demo_interactive_video.py:90]() |
| `num_inference_steps` | 50 | Full denoising steps for quality [run_demo_interactive_video.py:91]() |
| `guidance_scale` | 4.0 | Classifier-free guidance strength [run_demo_interactive_video.py:92]() |

### Implementation

The base generation stage calls `pipe.generate_t2v()` with the standard parameter set. The method processes the text prompt through the `UMT5EncoderModel`, initializes latent noise, and performs the diffusion denoising loop via the `FlowMatchEulerDiscreteScheduler`.

```mermaid
graph LR
    PROMPT["prompt<br/>negative_prompt"]
    TOKENIZER["AutoTokenizer"]
    TEXT_ENC["UMT5EncoderModel"]
    VAE_ENC["AutoencoderKLWan encode<br/>spatial compression 8x"]
    NOISE["Initialize noise<br/>B x 93 x 60 x 104 x C"]
    SCHEDULER["FlowMatchEulerDiscreteScheduler<br/>50 timesteps"]
    DIT["LongCatVideoTransformer3DModel<br/>13.6B params"]
    VAE_DEC["AutoencoderKLWan decode<br/>to pixel space"]
    OUTPUT["480 x 832 x 93 frames"]
    
    PROMPT --> TOKENIZER
    TOKENIZER --> TEXT_ENC
    TEXT_ENC --> DIT
    NOISE --> SCHEDULER
    SCHEDULER --> DIT
    DIT --> VAE_DEC
    VAE_DEC --> OUTPUT
```

The output is processed into a `PIL.Image` list for subsequent stages or continuation [run_demo_interactive_video.py:101-102]().

**Sources:** [run_demo_interactive_video.py:84-102](), [longcat_video/pipeline_longcat_video.py:70-80]()

---

## Stage 2: Distillation

Stage 2 applies the `cfg_step_lora` adapter to enable distilled generation. This stage dramatically reduces inference steps from 50 to 16 (68% reduction) while maintaining generation quality. The distillation process has internalized guidance information during training, allowing the guidance scale to be lowered to 1.0.

### LoRA Loading and Activation

```mermaid
graph TB
    BASE["LongCatVideoTransformer3DModel weights<br/>13.6B parameters"]
    LORA_FILE["cfg_step_lora.safetensors<br/>Low-rank adaptation matrices"]
    LOAD["dit.load_lora(cfg_step_lora_path, 'cfg_step_lora')"]
    ENABLE["dit.enable_loras(['cfg_step_lora'])"]
    AUGMENTED["Augmented model<br/>Base + LoRA delta"]
    COMPILE["Optional: torch.compile(dit)"]
    
    BASE --> LOAD
    LORA_FILE --> LOAD
    LOAD --> ENABLE
    ENABLE --> AUGMENTED
    AUGMENTED --> COMPILE
```

The LoRA adapter path is typically constructed relative to the checkpoint directory: `{checkpoint_dir}/lora/cfg_step_lora.safetensors`. After loading, the adapter must be explicitly enabled before inference using `enable_loras()` and disabled afterward using `disable_all_loras()` to prevent interference with subsequent stages.

### Distillation Parameters

| Parameter | Stage 1 Value | Stage 2 Value | Change |
|-----------|---------------|---------------|--------|
| `num_inference_steps` | 50 | 16 | -68% |
| `guidance_scale` | 4.0 | 1.0 | -75% |
| `use_distill` | False | True | Enables distillation mode |

The `use_distill=True` flag signals the pipeline to use the distillation-specific inference path, which modifies the denoising schedule to work effectively with fewer steps.

**Sources:** [run_demo_interactive_video.py:145-147](), [longcat_video/pipeline_longcat_video.py:88]()

---

## Stage 3: Refinement and Upscaling

Stage 3 performs spatial and/or temporal refinement to produce the final 720p output. This stage loads the `refinement_lora` adapter and enables Block Sparse Attention (BSA) for efficient high-resolution processing.

### Refinement Configuration

The refinement stage uses the output from previous stages as conditional input (`stage1_video`) and applies a specialized LoRA adapter trained for upscaling tasks.

```mermaid
graph TB
    STAGE2["Stage 2 output<br/>480p @ 15fps"]
    CONVERT["Convert to PIL.Image list<br/>(frame_i * 255).astype(uint8)"]
    LORA["Load refinement_lora.safetensors"]
    ENABLE_LORA["dit.enable_loras(['refinement_lora'])"]
    BSA["dit.enable_bsa()<br/>Block Sparse Attention"]
    COMPILE["Optional: torch.compile(dit)"]
    REFINE["pipe.generate_refine()<br/>num_inference_steps=50<br/>spatial_refine_only flag"]
    OUTPUT_SPATIAL["Output: 720p @ 15fps<br/>(spatial only)"]
    OUTPUT_FULL["Output: 720p @ 30fps<br/>(spatial + temporal)"]
    DISABLE["dit.disable_all_loras()<br/>dit.disable_bsa()"]
    
    STAGE2 --> CONVERT
    CONVERT --> LORA
    LORA --> ENABLE_LORA
    ENABLE_LORA --> BSA
    BSA --> COMPILE
    COMPILE --> REFINE
    REFINE --> OUTPUT_SPATIAL
    REFINE --> OUTPUT_FULL
    OUTPUT_SPATIAL --> DISABLE
    OUTPUT_FULL --> DISABLE
```

### Spatial vs Temporal Refinement

The `spatial_refine_only` parameter in `generate_refine` controls whether refinement operates only on spatial dimensions or includes temporal upsampling:

| Mode | `spatial_refine_only` | Output Resolution | Output Frame Rate | Description |
|------|----------------------|-------------------|------------------|-------------|
| Full Refinement | `False` | 720p | 30fps | Upscales both spatially (480p→720p) and temporally (15fps→30fps) |
| Spatial Only | `True` | 720p | 15fps | Upscales only spatial dimensions, maintains original frame rate |

### Block Sparse Attention Enablement

BSA is specifically enabled for the refinement stage via `pipe.dit.enable_bsa()` [run_demo_interactive_video.py:148]() to handle the increased computational requirements of 720p resolution efficiently. The attention mechanism switches to a sparse pattern that reduces memory consumption while maintaining quality.

```python
# Stage 3 execution sequence [run_demo_interactive_video.py:145-171]
refinement_lora_path = os.path.join(checkpoint_dir, 'lora/refinement_lora.safetensors')
pipe.dit.load_lora(refinement_lora_path, 'refinement_lora')
pipe.dit.enable_loras(['refinement_lora'])
pipe.dit.enable_bsa()

output_refine = pipe.generate_refine(
    video=cur_condition_video,
    prompt='',
    stage1_video=all_generated_frames[start_id:start_id+num_frames],
    num_cond_frames=cur_num_cond_frames,
    num_inference_steps=50,
    generator=generator,
    spatial_refine_only=spatial_refine_only
)[0]
```

**Sources:** [run_demo_interactive_video.py:145-171]()

---

## Stage Transitions and Memory Management

Explicit memory management is performed between stages to prevent GPU memory accumulation from intermediate outputs.

### Memory Cleanup Pattern

```mermaid
graph LR
    STAGE1_OUT["Stage 1 output<br/>numpy array"]
    SAVE["Save to disk<br/>write_video()"]
    DELETE["del output"]
    GC["torch_gc()<br/>torch.cuda.empty_cache()<br/>torch.cuda.ipc_collect()"]
    STAGE2["Stage 2/Continuation begins"]
    
    STAGE1_OUT --> SAVE
    SAVE --> DELETE
    DELETE --> GC
    GC --> STAGE2
```

The `torch_gc()` utility function performs comprehensive GPU memory cleanup [run_demo_interactive_video.py:21-23]():

```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

This function is called after Stage 1 completion [run_demo_interactive_video.py:104]() and before refinement begins [run_demo_interactive_video.py:153]() to release memory from outputs no longer needed.

**Sources:** [run_demo_interactive_video.py:21-23](), [run_demo_interactive_video.py:104](), [run_demo_interactive_video.py:153]()

---

## Complete Pipeline Parameters

### Consolidated Parameter Table

| Parameter | Stage 1 | Stage 2 | Stage 3 |
|-----------|---------|---------|---------|
| **Resolution** | 480×832 | 480×832 | 720×1280 |
| **Frames** | 93 | 93 | 93 or 186 (temporal refine) |
| **FPS** | 15 | 15 | 15 or 30 |
| **Inference Steps** | 50 | 16 | 50 |
| **Guidance Scale** | 4.0 | 1.0 | N/A |
| **LoRA Adapter** | None | `cfg_step_lora` | `refinement_lora` |
| **BSA Enabled** | No | No | Yes |
| **use_distill** | False | True | N/A |
| **Input** | Text prompt | Text prompt | `stage1_video` |

**Sources:** [run_demo_interactive_video.py:84-171](), [longcat_video/pipeline_longcat_video.py:88]()

---

## Integration with Other Generation Modes

The multi-stage refinement pipeline is integrated into complex workflows like interactive video generation, where multiple segments are generated and then refined.

### Multi-Modal Pipeline Support

| Generation Mode | Stage 1 Method | Continuation Method | Refinement Method |
|----------------|----------------|-------------------|------------------|
| Text-to-Video | `generate_t2v()` | N/A | `generate_refine()` |
| Video Continuation | N/A | `generate_vc()` | `generate_refine()` |
| Interactive Video | `generate_t2v()` | `generate_vc()` | `generate_refine()` |

In interactive mode, segments are generated at 480p using `generate_vc` with `use_kv_cache=True` [run_demo_interactive_video.py:115-125](), and the entire concatenated sequence is refined segment-by-segment using `generate_refine` [run_demo_interactive_video.py:163-171]().

**Sources:** [run_demo_interactive_video.py:115-128](), [run_demo_interactive_video.py:163-171]()

---

## Torch Compilation Support

Each stage supports optional `torch.compile()` compilation for performance optimization. However, compilation is often re-applied after loading new LoRA adapters or enabling BSA to ensure the optimized graph includes the new modules.

```python
# Compilation after BSA enablement [run_demo_interactive_video.py:150-151]
if enable_compile:
    dit = torch.compile(dit)
```

**Sources:** [run_demo_interactive_video.py:66-67](), [run_demo_interactive_video.py:150-151]()

---

# Page: Coarse-to-Fine Generation

# Coarse-to-Fine Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/utils/bukcet_config.py

</details>



## Purpose and Scope

This document explains the **coarse-to-fine generation strategy** employed by LongCat-Video to efficiently produce high-quality, high-resolution videos. The strategy operates along two axes: spatial (resolution) and temporal (frame rate/duration). By progressively refining outputs from lower to higher quality, the system achieves efficient generation of 720p, 30fps videos within minutes [README.md:37]().

For implementation details of the three-stage refinement pipeline that realizes this strategy, see **8.2 Multi-Stage Refinement Pipeline**. For specifics on spatial upscaling, see **4.6 Super-Resolution Refinement**. For temporal extension through video continuation, see **4.3 Video Continuation**.

**Sources:** [README.md:31-40]()

---

## Overview of the Strategy

The coarse-to-fine generation strategy progressively builds video output through hierarchical refinement stages, operating along two independent but complementary dimensions [README.md:37]():

| Axis | Coarse Stage | Fine Stage | Purpose |
|------|--------------|------------|---------|
| **Spatial** | 480p resolution | 720p resolution | Reduces computational cost during initial generation; refines detail in final stage |
| **Temporal** | 15 fps, shorter segments | 30 fps, extended duration | Enables efficient temporal modeling; smooth motion in final output |

This approach provides significant computational advantages: the initial 480p generation operates on a lower pixel count, while the refinement stage focuses computational resources on spatial upscaling with pre-existing temporal structure.

```mermaid
graph TB
    subgraph "Coarse-to-Fine Strategy"
        INPUT["Input<br/>(Text/Image/Video)"]
        
        subgraph "Spatial Axis"
            S1["480p Generation<br/>Lower spatial cost"]
            S2["720p Refinement<br/>Enhanced detail"]
        end
        
        subgraph "Temporal Axis"
            T1["15 fps Base<br/>93 frames (6.2s)"]
            T2["30 fps Refined<br/>Double frame rate"]
            T3["Extended Duration<br/>Video Continuation"]
        end
        
        INPUT --> S1
        S1 --> S2
        
        S1 -.operates at.-> T1
        S2 -.operates at.-> T2
        T2 --> T3
    end
    
    S2 --> OUTPUT["Final Output<br/>720p @ 30fps"]
    T3 --> OUTPUT
```

**Diagram: Two-Axis Coarse-to-Fine Strategy**

**Sources:** [README.md:31-40]()

---

## Spatial Coarse-to-Fine

### Resolution Progression

The spatial axis implements a two-stage resolution progression managed by `LongCatVideoPipeline` and bucket configurations in `longcat_video/utils/bukcet_config.py` [longcat_video/utils/bukcet_config.py:91-111]():

1. **Stage 1: Coarse Generation (480p)**
   - Initial generation typically at 480×832 resolution [longcat_video/utils/bukcet_config.py:5]().
   - Processed in VAE latent space using `AutoencoderKLWan`.
   - Uses base `LongCatVideoTransformer3DModel` without refinement LoRA.
   - Standard inference steps (e.g., 50 steps).

2. **Stage 3: Fine Refinement (720p)**
   - Upscaling to 720p resolutions (e.g., 720×1248) [longcat_video/utils/bukcet_config.py:103]().
   - Uses `refinement_lora` adapter specialized for super-resolution.
   - Enables **Block Sparse Attention (BSA)** for efficient high-resolution processing [README.md:37]().
   - Takes Stage 1 output as conditional input for guided refinement via `generate_refine`.

```mermaid
graph LR
    subgraph "Spatial Processing Pipeline"
        INPUT["Text/Image Input"]
        
        VAE_ENC_480["VAE Encode<br/>AutoencoderKLWan"]
        DIT_480["DIT Forward<br/>LongCatVideoTransformer3DModel<br/>Base Mode"]
        VAE_DEC_480["VAE Decode<br/>480p Latents"]
        
        VAE_ENC_720["VAE Encode<br/>Refinement Input"]
        DIT_720["DIT Forward<br/>+ refinement_lora<br/>+ BSA enabled"]
        VAE_DEC_720["VAE Decode<br/>720p Video"]
    end
    
    INPUT --> VAE_ENC_480
    VAE_ENC_480 --> DIT_480
    DIT_480 --> VAE_DEC_480
    
    VAE_DEC_480 --> VAE_ENC_720
    VAE_ENC_720 --> DIT_720
    DIT_720 --> VAE_DEC_720
    
    VAE_DEC_480 --> STAGE1["480p Video"]
    VAE_DEC_720 --> STAGE3["720p Video"]
```

**Diagram: Spatial Resolution Pipeline in Code**

**Sources:** [README.md:37](), [longcat_video/utils/bukcet_config.py:91-111]()

---

## Temporal Coarse-to-Fine

### Frame Rate and Duration Progression

The temporal axis implements progressive refinement of both frame density and total duration:

1. **Coarse Temporal Generation (15 fps)**
   - Base generation produces segments at 15 fps (e.g., 93 frames).
   - Reduces computational cost compared to direct high-fps generation.

2. **Fine Temporal Refinement (30 fps)**
   - Refinement stage enhances output to 30 fps [README.md:37]().
   - Combined with spatial upscaling in unified refinement pass.

### Duration Extension via Video Continuation

Temporal coarse-to-fine extends beyond frame rate to video duration through native pretraining on continuation tasks [README.md:36]():

- **Coarse temporal structure:** Base `generate_t2v` or `generate_i2v` creates the initial segment.
- **Fine temporal extension:** `generate_vc` (Video Continuation) iteratively extends the video without color drifting [README.md:36]().
- **KV caching optimization:** Reuses key-value computations from previous segments to maintain continuity and efficiency.

```mermaid
graph TB
    subgraph "Temporal Processing"
        INIT["Initial Generation<br/>generate_t2v / generate_i2v"]
        
        subgraph "Video Continuation"
            VC1["Segment 1<br/>Base"]
            VC2["Segment 2<br/>generate_vc"]
            VC3["Segment N<br/>generate_vc"]
        end
        
        REFINE["Refinement<br/>generate_refine<br/>15fps -> 30fps"]
    end
    
    INIT --> VC1
    VC1 --> VC2
    VC2 --> VC3
    
    VC1 -.can apply.-> REFINE
    VC2 -.can apply.-> REFINE
    VC3 -.can apply.-> REFINE
```

**Diagram: Temporal Extension and Refinement Flow**

**Sources:** [README.md:32-38]()

---

## Integration with Multi-Stage Pipeline

The coarse-to-fine strategy is realized through the three-stage generation pipeline:

1. **Stage 1: Base Generation** - Establishes coarse spatial (480p) and temporal (15fps) structure.
2. **Stage 2: Distillation** - Optional stage using `cfg_step_lora` for fast 8-16 step inference [README.md:49]().
3. **Stage 3: Refinement** - Final fine-grained pass upscaling to 720p and 30fps [README.md:37]().

### Stage-Specific Configuration

| Stage | Method | Resolution | FPS | LoRA | BSA |
|-------|--------|------------|-----|------|-----|
| 1 | `generate_t2v` / `generate_i2v` | 480p | 15 | None | No |
| 2 | Stage 1 with distillation | 480p | 15 | `cfg_step_lora` | No |
| 3 | `generate_refine` | 720p | 30 | `refinement_lora` | Yes |

**Sources:** [README.md:37-51]()

---

## Implementation in LongCatVideoPipeline

### Pipeline Methods and Parameters

The `LongCatVideoPipeline` orchestrates these stages. It handles resolution-specific logic by looking up aspect ratios from `get_bucket_config` [longcat_video/utils/bukcet_config.py:91]().

```mermaid
graph TB
    subgraph "LongCatVideoPipeline"
        PIPELINE["LongCatVideoPipeline<br/>Core orchestrator"]
        
        subgraph "Coarse Generation Methods"
            T2V["generate_t2v()<br/>480p base"]
            I2V["generate_i2v()<br/>480p base"]
            VC["generate_vc()<br/>Temporal extension"]
        end
        
        subgraph "Fine Refinement Method"
            REFINE["generate_refine()<br/>720p refinement"]
        end
        
        subgraph "Model Components"
            DIT["LongCatVideoTransformer3DModel"]
            VAE["AutoencoderKLWan"]
            SCHED["FlowMatchEulerDiscreteScheduler"]
        end
    end
    
    PIPELINE --> T2V
    PIPELINE --> I2V
    PIPELINE --> VC
    PIPELINE --> REFINE
    
    T2V --> DIT
    REFINE --> DIT
```

**Diagram: Pipeline Methods Implementing Coarse-to-Fine Strategy**

### Efficiency Gains

- **Block Sparse Attention (BSA):** Crucial for the "Fine" stage (720p). It handles the increased token count at high resolutions efficiently [README.md:37]().
- **Latent Space:** All stages operate in the latent space of `AutoencoderKLWan`, providing base compression before the coarse-to-fine logic is applied.

**Sources:** [README.md:37](), [longcat_video/utils/bukcet_config.py:91-111]()

---

## LongCat-Video-Avatar Extensions

The Avatar extension (v1.5) incorporates coarse-to-fine principles specifically for audio-driven tasks:

- **Fast Inference:** Uses distillation-based fast inference (8 steps) to accelerate the coarse generation phase [README.md:49]().
- **Temporal Stability:** Robust long-video generation via continuation ensures that the "Fine" temporal extension remains physically rational over minutes [README.md:49]().
- **Audio-Visual Sync:** Uses Whisper-Large for accurate lip synchronization during the refinement of facial movements [README.md:49]().

**Sources:** [README.md:49-51]()

---

# Page: Performance & Optimization

# Performance & Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/quantization.py
- longcat_video/pipeline_longcat_video.py

</details>



This document covers techniques and configurations for optimizing inference speed and memory usage in LongCat-Video. It focuses on strategies for handling large videos, reducing VRAM footprint via quantization, and accelerating execution through PyTorch compilation and efficient attention kernels.

## Overview

LongCat-Video employs multiple optimization strategies to enable efficient generation of high-resolution, long-duration videos:

| Optimization Category | Key Techniques | Primary Benefit |
|----------------------|----------------|-----------------|
| **Memory Management** | VAE tiling/slicing, KV caching, explicit GC | Reduces VRAM usage for large videos |
| **INT8 Quantization** | Weight-only symmetric quantization | ~50% reduction in DiT VRAM footprint |
| **Compilation** | PyTorch 2.x `torch.compile` | 10-30% speedup in inference |
| **Kernel Optimization** | FlashAttention & BSA backends | Optimized attention computation |
| **Multi-GPU** | Context parallelism | Linear scaling across GPUs |

For details on memory cleanup and caching, see [Memory Management](#9.1). For details on compilation, see [Compilation & JIT](#9.2). For details on VRAM reduction, see [INT8 Quantization](#9.3).

**Sources:** [README.md:29-30](), [README.md:89-123]()

## Memory Optimization Flow

```mermaid
graph TB
    Input["Input Video/Image"] --> Choice["Video Size"]
    
    Choice -->|"Large Video"| VAETile["VAE Tiling<br/>Process in Chunks"]
    Choice -->|"Standard Video"| VAEDirect["Direct VAE<br/>Encoding"]
    
    VAETile --> Latent["Latent Space<br/>(16 channels)"]
    VAEDirect --> Latent
    
    Latent --> Norm["normalize_latents()<br/>longcat_video/pipeline_longcat_video.py"]
    Norm --> Storage["VRAM Storage"]
    
    Storage --> KVCheck{"Video-Continuation?"}
    KVCheck -->|Yes| KVCache["_cache_clean_latents()<br/>Reuse KV for cond frames"]
    KVCheck -->|No| Diffusion["DiT Diffusion Loop"]
    
    KVCache --> Offload{"Offload to CPU?"}
    Offload -->|Yes| CPU["CPU Memory<br/>offload_kv_cache=True"]
    Offload -->|No| GPU["GPU Memory"]
    
    CPU --> Diffusion
    GPU --> Diffusion
    
    Diffusion --> GC["torch_gc()<br/>torch.cuda.empty_cache()"]
    GC --> Decode["VAE Decode"]
    Decode --> Output["Output Video"]
```

**Sources:** [longcat_video/pipeline_longcat_video.py:26-28](), [longcat_video/pipeline_longcat_video.py:330-342](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Memory Management

The pipeline manages VRAM aggressively to support long video generation. Key techniques include:

*   **Latent Normalization:** The `normalize_latents` [longcat_video/pipeline_longcat_video.py:379-388]() and `denormalize_latents` [longcat_video/pipeline_longcat_video.py:390-399]() functions ensure numerical stability in latent space.
*   **Garbage Collection:** The `torch_gc` utility [longcat_video/pipeline_longcat_video.py:26-29]() explicitly empties the CUDA cache and collects IPC.
*   **KV Caching:** Reuses attention keys and values for conditioning frames during video continuation via `_cache_clean_latents` [longcat_video/pipeline_longcat_video.py:330-342]().

For details, see [Memory Management](#9.1).

**Sources:** [longcat_video/pipeline_longcat_video.py:26-29](), [longcat_video/pipeline_longcat_video.py:330-342](), [longcat_video/pipeline_longcat_video.py:379-399]()

## Compilation & JIT

The system leverages PyTorch's `torch.compile` to optimize the `LongCatVideoTransformer3DModel`. This is enabled via the `--enable_compile` flag in demo scripts.

*   **Benefit:** Provides a 10-30% speedup after an initial one-time compilation overhead (typically 30-60 seconds).
*   **Usage:** Recommended for production environments or when generating multiple videos in a single session.

For details, see [Compilation & JIT](#9.2).

**Sources:** [README.md:89-123]()

## INT8 Quantization

To support deployment on consumer hardware with limited VRAM (e.g., 24GB GPUs), LongCat-Video provides an INT8 weight-only quantization scheme.

```mermaid
graph LR
    subgraph "Quantization Space"
        Linear["nn.Linear<br/>(BF16 Weights)"] -- "Quantize" --> QLinear["QuantizedLinear<br/>longcat_video/modules/quantization.py"]
        QLinear -- "Storage" --> Int8W["weight_int8<br/>(torch.int8)"]
        QLinear -- "Storage" --> Scale["weight_scale<br/>(torch.float32)"]
    end
    
    subgraph "Inference Space"
        Input["Input X<br/>(BF16)"] --> Forward["Forward Pass"]
        Int8W --> Dequant["Dequantize to BF16"]
        Scale --> Dequant
        Dequant --> MatMul["F.linear(X, W_bf16)"]
        Input --> MatMul
    end
```

*   **Implementation:** Uses `QuantizedLinear` [longcat_video/modules/quantization.py:12-31]() which implements per-channel symmetric quantization.
*   **Loading:** Quantized models are loaded via `load_quantized_dit` [longcat_video/modules/quantization.py:158-188](), which replaces standard layers while skipping sensitive modules like the `final_layer` [longcat_video/modules/quantization.py:54-57]().

For details, see [INT8 Quantization](#9.3).

**Sources:** [longcat_video/modules/quantization.py:12-57](), [longcat_video/modules/quantization.py:158-188]()

## Multi-GPU Memory Distribution

When using context parallelism, memory is distributed across GPUs to reduce per-device requirements. Rank 0 handles the initial text encoding [longcat_video/pipeline_longcat_video.py:493-507](), and the resulting embeddings are broadcasted to other ranks [longcat_video/pipeline_longcat_video.py:508-524](). Latents are then split across the temporal/spatial dimensions depending on the `context_parallel_size` [longcat_video/pipeline_longcat_video.py:549-550]().

**Sources:** [longcat_video/pipeline_longcat_video.py:493-550]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py
- run_streamlit.py

</details>



This document covers memory management techniques in LongCat-Video for handling large video generation tasks. The system provides multiple strategies to reduce memory usage during inference, including VAE tiling and slicing, latent space compression, feature caching, and explicit garbage collection.

For information about KV caching for transformer inference, see [6.5](). For general performance optimization and compilation, see [9.2]().

## Overview

Video generation is memory-intensive due to the large dimensions involved (batch size, channels, temporal frames, height, width). LongCat-Video implements several memory management strategies:

- **VAE Tiling**: Splits large spatial dimensions into overlapping tiles for encoding/decoding [longcat_video/modules/autoencoder_kl_wan.py:1084-1112]().
- **VAE Slicing**: Processes batch dimension sequentially instead of in parallel [longcat_video/modules/autoencoder_kl_wan.py:1121-1126]().
- **Latent Space Compression**: Reduces video size by 4x temporally and 8x spatially [longcat_video/pipeline_longcat_video.py:83-84]().
- **Feature Caching**: Reuses intermediate activations in causal convolutions [longcat_video/modules/autoencoder_kl_wan.py:1135-1143]().
- **Explicit Garbage Collection**: Forces memory cleanup at strategic points via `torch_gc` [longcat_video/pipeline_longcat_video.py:26-29]().

Sources: [longcat_video/pipeline_longcat_video.py:1-85](), [longcat_video/modules/autoencoder_kl_wan.py:1-1143]()

## Latent Space Compression

The VAE compresses videos into a compact latent representation before diffusion operations, significantly reducing memory requirements.

### Compression Architecture

```mermaid
graph TB
    subgraph "Pixel Space"
        VID["Video Tensor<br/>B×3×93×720×832"]
    end
    
    subgraph "VAE Encoder (AutoencoderKLWan)"
        ENC["WanEncoder3d"]
        QUANT["quant_conv"]
        NORM["normalize_latents"]
    end
    
    subgraph "Latent Space"
        LAT["Latent Tensor<br/>B×16×24×90×104<br/>(4x temporal, 8x spatial)"]
        MEAN["latents_mean<br/>[16 values]"]
        STD["latents_std<br/>[16 values]"]
    end
    
    subgraph "VAE Decoder (AutoencoderKLWan)"
        DENORM["denormalize_latents"]
        POST["post_quant_conv"]
        DEC["WanDecoder3d"]
    end
    
    subgraph "Output Space"
        OUT["Decoded Video<br/>B×3×93×720×832"]
    end
    
    VID --> ENC
    ENC --> QUANT
    QUANT --> NORM
    NORM --> LAT
    
    MEAN -.config.-> NORM
    STD -.config.-> NORM
    
    LAT --> DENORM
    DENORM --> POST
    POST --> DEC
    DEC --> OUT
    
    MEAN -.config.-> DENORM
    STD -.config.-> DENORM
```

**Figure 1: Latent Space Compression Flow**

The compression factors are:
- **Temporal**: `vae_scale_factor_temporal = 4` (93 frames → 24 latent frames) [longcat_video/pipeline_longcat_video.py:83]().
- **Spatial**: `vae_scale_factor_spatial = 8` (720×832 → 90×104 latent resolution) [longcat_video/pipeline_longcat_video.py:84]().
- **Channels**: 3 RGB channels → 16 latent channels [longcat_video/modules/autoencoder_kl_wan.py:975]().

Sources: [longcat_video/pipeline_longcat_video.py:83-85](), [longcat_video/modules/autoencoder_kl_wan.py:966-1018]()

### Latent Normalization

The pipeline normalizes latents using per-channel statistics to stabilize diffusion training.

| Method | Implementation | Line Reference |
|--------|---------------|----------------|
| Normalization | `normalize_latents()` | [longcat_video/pipeline_longcat_video.py:379-388]() |
| Denormalization | `denormalize_latents()` | [longcat_video/pipeline_longcat_video.py:390-399]() |

The statistics are stored in the `AutoencoderKLWan` config as 16-element lists [longcat_video/modules/autoencoder_kl_wan.py:977-1012]().

Sources: [longcat_video/pipeline_longcat_video.py:379-399](), [longcat_video/modules/autoencoder_kl_wan.py:977-1012]()

## VAE Tiling

Tiling enables processing of videos that exceed available VRAM by splitting them spatially into smaller overlapping tiles.

### Tiling Configuration

```mermaid
graph LR
    subgraph "Configuration Methods (AutoencoderKLWan)"
        ENABLE["enable_tiling()"]
        DISABLE["disable_tiling()"]
        FLAG["use_tiling<br/>(bool)"]
    end
    
    subgraph "Tile Dimensions"
        MIN_H["tile_sample_min_height<br/>default: 256"]
        MIN_W["tile_sample_min_width<br/>default: 256"]
        STRIDE_H["tile_sample_stride_height<br/>default: 192"]
        STRIDE_W["tile_sample_stride_width<br/>default: 192"]
    end
    
    subgraph "Processing"
        CHECK{"use_tiling &&<br/>(w > min_w ||<br/>h > min_h)"}
        TILED["tiled_encode()<br/>tiled_decode()"]
        NORMAL["_encode()<br/>_decode()"]
    end
    
    ENABLE --> FLAG
    DISABLE --> FLAG
    
    FLAG --> CHECK
    MIN_H -.affects.-> CHECK
    MIN_W -.affects.-> CHECK
    
    CHECK -->|Yes| TILED
    CHECK -->|No| NORMAL
```

**Figure 2: VAE Tiling Configuration Flow**

The `AutoencoderKLWan` class provides tiling control methods:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `enable_tiling()` | Activate tiling with optional parameters | [longcat_video/modules/autoencoder_kl_wan.py:1084-1112]() |
| `disable_tiling()` | Deactivate tiling | [longcat_video/modules/autoencoder_kl_wan.py:1114-1119]() |

The default stride is 192 pixels with a 256-pixel tile size, resulting in a 64-pixel overlap to prevent visible seams [longcat_video/modules/autoencoder_kl_wan.py:1058-1065]().

Sources: [longcat_video/modules/autoencoder_kl_wan.py:1058-1119]()

### Tiling Algorithm

The encoding process (`tiled_encode`) and decoding process (`tiled_decode`) split spatial dimensions into overlapping regions, process each independently, and then blend them using `blend_v()` and `blend_h()` [longcat_video/modules/autoencoder_kl_wan.py:1255-1269]().

Sources: [longcat_video/modules/autoencoder_kl_wan.py:1271-1398]()

## VAE Slicing

Slicing processes the batch dimension sequentially instead of in parallel, trading compute time for memory.

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `enable_slicing()` | Process batch dimension sequentially | [longcat_video/modules/autoencoder_kl_wan.py:1121-1126]() |
| `disable_slicing()` | Process full batch in parallel | [longcat_video/modules/autoencoder_kl_wan.py:1128-1133]() |

When enabled, the VAE splits the batch into individual samples using `x.split(1)` [longcat_video/modules/autoencoder_kl_wan.py:1189]().

Sources: [longcat_video/modules/autoencoder_kl_wan.py:1121-1133](), [longcat_video/modules/autoencoder_kl_wan.py:1188-1192]()

## Feature Caching

The VAE's causal 3D convolutions use feature caching to reuse intermediate activations across temporal chunks.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Initialization"
        CLEAR["clear_cache()"]
        DEC_CACHE["_feat_map = [None] * _conv_num"]
        ENC_CACHE["_enc_feat_map = [None] * _enc_conv_num"]
    end
    
    subgraph "Cached Layer Types"
        CONV["WanCausalConv3d"]
        RESNET["WanResidualBlock"]
    end
    
    subgraph "Cache Usage"
        CHECK{"feat_cache<br/>is not None"}
        CONCAT["Concatenate with cached frames"]
        STORE["Store last CACHE_T frames"]
    end
    
    CLEAR --> DEC_CACHE
    CLEAR --> ENC_CACHE
    
    DEC_CACHE -.feeds.-> CONV
    ENC_CACHE -.feeds.-> CONV
    
    CONV --> CHECK
    RESNET --> CHECK
    
    CHECK -->|Yes| CONCAT
    CONCAT --> STORE
```

**Figure 3: Feature Cache Mechanism**

The cache stores the last `CACHE_T = 2` frames from each causal convolution layer [longcat_video/modules/autoencoder_kl_wan.py:34](). When processing the next temporal chunk, these cached frames are prepended to maintain temporal causality.

Sources: [longcat_video/modules/autoencoder_kl_wan.py:34](), [longcat_video/modules/autoencoder_kl_wan.py:1135-1143]()

## Garbage Collection

The system provides explicit garbage collection utilities to free GPU memory at strategic points.

### Garbage Collection Functions

**`torch_gc()` function**:
```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```
Defined in [longcat_video/pipeline_longcat_video.py:26-29]() and [run_streamlit.py:20-23]().

**`_clear_cache()` method** (in pipeline):
Clears the `kv_cache_dict`, runs `gc.collect()`, and empties the CUDA cache [longcat_video/pipeline_longcat_video.py:347-350]().

### Strategic Garbage Collection Points

The system calls garbage collection at key points:

| Location | Context | Line Reference |
|----------|---------|----------------|
| `generate_refine()` | After upsampling and VAE encode | [longcat_video/pipeline_longcat_video.py:1261]() |
| `tiled_encode()` | After processing each tile | [longcat_video/modules/autoencoder_kl_wan.py:1319]() |
| `tiled_decode()` | After processing each tile | [longcat_video/modules/autoencoder_kl_wan.py:1379]() |
| `_encode()` | Before and after encoding loop | [longcat_video/modules/autoencoder_kl_wan.py:1148, 1169]() |
| `_decode()` | Before and after decoding loop | [longcat_video/modules/autoencoder_kl_wan.py:1207, 1224]() |

Sources: [longcat_video/pipeline_longcat_video.py:26-29](), [longcat_video/pipeline_longcat_video.py:347-350](), [longcat_video/modules/autoencoder_kl_wan.py:1145-1224]()

## Practical Usage Example

```python
# From run_streamlit.py: load_model function
def load_model(checkpoint_dir):
    # ... loading logic ...
    pipe = LongCatVideoPipeline(...)
    
    # Optional: Clear memory before starting
    torch_gc()
    return pipe
```

Sources: [run_streamlit.py:20-68]()

---

# Page: Compilation & JIT

# Compilation & JIT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- run_demo_text_to_video.py

</details>



## Purpose and Scope
This page documents the PyTorch 2.x compilation features available in LongCat-Video through the `--enable_compile` flag. This optimization significantly reduces inference latency by compiling the model's compute graph ahead of time. It covers the implementation of `torch.compile` within the generation pipeline, its performance benefits, and its interaction with LoRA and distributed environments.

## Overview
LongCat-Video leverages PyTorch 2.6.0's `torch.compile()` infrastructure to optimize inference performance [README.md:74-74](). The compilation process analyzes the model's execution graph and generates optimized kernel code, reducing Python overhead and applying graph-level optimizations.

### Key Benefits
| Benefit | Description |
|---------|-------------|
| **Reduced Latency** | Graph fusion eliminates unnecessary memory transfers between operations. |
| **Kernel Optimization** | Generates specialized CUDA kernels for the specific model architecture. |
| **Operator Fusion** | Combines sequential operations into single kernels where possible. |
| **Memory Access Pattern Optimization** | Improves cache utilization and memory bandwidth efficiency. |

The compilation is particularly effective for the repetitive denoising steps in the diffusion process, where the same operations are executed multiple times (e.g., 50 steps for T2V) [run_demo_text_to_video.py:82-82]().

Sources: [README.md:74-74](), [run_demo_text_to_video.py:82-82]()

## Enabling Compilation

### Command-Line Flag
Compilation is enabled via the `--enable_compile` flag in the demo scripts [run_demo_text_to_video.py:164-166]().

```bash
# Example: Text-to-Video with compilation
python run_demo_text_to_video.py \
    --checkpoint_dir ./weights/LongCat-Video \
    --enable_compile
```

### Code Implementation
In the demo script, the `enable_compile` argument triggers the `torch.compile` wrapper around the DiT (Diffusion Transformer) model [run_demo_text_to_video.py:57-58]().

```python
# run_demo_text_to_video.py
if enable_compile:
    dit = torch.compile(dit)
```

Sources: [run_demo_text_to_video.py:57-58](), [run_demo_text_to_video.py:164-166]()

## Compilation Architecture

### Data Flow and Entity Mapping
The following diagram bridges the natural language concepts of compilation to the specific code entities in `run_demo_text_to_video.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserFlag["Enable Compile Flag"]
        ModelComp["Model Compilation"]
        InfProc["Inference Process"]
    end

    subgraph "Code Entity Space"
        ARGS["args.enable_compile"]
        DIT_OBJ["LongCatVideoTransformer3DModel (dit)"]
        TC_FUNC["torch.compile()"]
        PIPE_OBJ["LongCatVideoPipeline (pipe)"]
        GEN_CALL["pipe.generate_t2v()"]
    end

    UserFlag --> ARGS
    ARGS -->|if True| TC_FUNC
    DIT_OBJ --> TC_FUNC
    TC_FUNC --> PIPE_OBJ
    PIPE_OBJ --> GEN_CALL
    GEN_CALL --> InfProc
```
**Diagram: Entity Mapping for Compilation Flow**
Sources: [run_demo_text_to_video.py:55-66](), [run_demo_text_to_video.py:76-85]()

### Compilation Targets
The primary target for compilation is the `LongCatVideoTransformer3DModel` (DiT) because it handles the bulk of the computation during the denoising loop.

| Component | Compiled | File Reference |
|-----------|----------|----------------|
| **DiT Model** | ✅ Yes | [run_demo_text_to_video.py:58-58]() |
| **VAE** | ❌ No | [run_demo_text_to_video.py:53-53]() |
| **Text Encoder** | ❌ No | [run_demo_text_to_video.py:52-52]() |
| **Scheduler** | ❌ No | [run_demo_text_to_video.py:54-54]() |

Sources: [run_demo_text_to_video.py:51-58]()

## Compilation and LoRA Integration
LongCat-Video uses a multi-stage generation process involving different LoRA adapters (e.g., `cfg_step_lora` for distillation and `refinement_lora` for 720p upscaling) [run_demo_text_to_video.py:95-123](). 

When switching between generation stages that involve loading new LoRAs, the model is re-compiled to ensure the optimized graph accounts for the new weights and logic [run_demo_text_to_video.py:99-100](), [run_demo_text_to_video.py:125-126]().

```mermaid
flowchart TD
    START["Start Generation"] --> BASE["Base T2V (480p)"]
    BASE -->|Compile DiT| COMP1["torch.compile(dit)"]
    COMP1 --> GEN1["pipe.generate_t2v(...)"]
    
    GEN1 --> LORA_DISTILL["Load cfg_step_lora"]
    LORA_DISTILL -->|Re-Compile| COMP2["torch.compile(dit)"]
    COMP2 --> GEN2["pipe.generate_t2v(use_distill=True)"]
    
    GEN2 --> LORA_REFINE["Load refinement_lora"]
    LORA_REFINE -->|Re-Compile| COMP3["torch.compile(dit)"]
    COMP3 --> GEN3["pipe.generate_refine(...)"]
```
**Diagram: Re-compilation during Multi-stage Refinement**
Sources: [run_demo_text_to_video.py:95-139]()

## Performance Characteristics

### First Run vs. Subsequent Runs
The first time `pipe.generate_t2v` is called after `torch.compile(dit)`, PyTorch performs graph capture and kernel generation. This introduces a "cold start" latency.

*   **First Run:** High latency due to JIT compilation overhead.
*   **Subsequent Runs:** Significantly lower latency as optimized kernels are cached and reused.

### Memory and Cleanup
After each generation stage, the script calls `torch_gc()` to clear the CUDA cache and manage memory effectively [run_demo_text_to_video.py:21-24](), [run_demo_text_to_video.py:92-92]().

```python
# run_demo_text_to_video.py:21-24
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

Sources: [run_demo_text_to_video.py:21-24](), [run_demo_text_to_video.py:92-92]()

## Distributed Considerations
In multi-GPU environments using Context Parallelism (CP), compilation happens on the model after it has been initialized with the appropriate `cp_split_hw` configuration [run_demo_text_to_video.py:47-58](). This ensures that the compiled kernels are optimized for the specific spatial/temporal splits used in distributed inference.

Sources: [run_demo_text_to_video.py:47-58]()

---

# Page: INT8 Quantization

# INT8 Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/quantization.py
- run_demo_avatar_multi_audio_to_video.py

</details>



LongCat-Video implements a weight-only INT8 quantization scheme to significantly reduce the VRAM footprint of the 13.6B parameter DiT (Diffusion Transformer) model. This optimization enables high-resolution video generation on consumer-grade hardware by utilizing per-channel symmetric quantization.

## QuantizedLinear Layer

The core of the quantization system is the `QuantizedLinear` class, which replaces standard `torch.nn.Linear` layers. It stores weights as 8-bit integers while maintaining a high-precision scale factor for dequantization during the forward pass.

### Implementation Details
*   **Storage**: Weights are stored in `torch.int8` format [longcat_video/modules/quantization.py:19-19]().
*   **Scaling**: A per-channel scale factor is stored as `torch.float32` [longcat_video/modules/quantization.py:20-20]().
*   **Dequantization**: During the `forward` pass, the weight is dequantized back to the input's computation dtype (typically `bfloat16`) before performing the linear operation [longcat_video/modules/quantization.py:26-31]().

### Data Flow: Quantization Process
The following diagram illustrates how a standard linear layer is converted into a `QuantizedLinear` layer using the `from_linear` class method [longcat_video/modules/quantization.py:34-48]().

**Quantization Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Original Weights (FP32/BF16)"]
        B["Calculate Max Absolute Value"]
        C["Compute Scale Factor"]
        D["Round and Clamp to INT8"]
    end

    subgraph "Code Entity Space"
        E["nn.Linear.weight"]
        F["weight.abs().amax(dim=1)"]
        G["scale = max_abs / 127.0"]
        H["weight_int8 = (weight / scale).round()"]
        I["QuantizedLinear.weight_int8"]
    end

    E --> F
    F --> G
    G --> H
    H --> I
    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [longcat_video/modules/quantization.py:34-48]()

## Quantization Workflow

The system provides utilities to automate the conversion of a full-precision model into a quantized version and save it in a sharded format.

### Layer Selection
Not all layers are suitable for quantization. The system uses `DEFAULT_SKIP_PATTERNS` to exclude precision-sensitive components, specifically the `final_layer.linear` which handles the final output projection [longcat_video/modules/quantization.py:55-57]().

### Key Functions
1.  **`quantize_model`**: Iterates through the model's named modules and replaces `nn.Linear` instances with `QuantizedLinear` if they do not match skip patterns [longcat_video/modules/quantization.py:60-90]().
2.  **`save_quantized_state_dict`**: Saves the model using the `safetensors` format. It automatically shards the weights into ~4GB files for manageable storage [longcat_video/modules/quantization.py:93-134]().
3.  **`load_quantized_dit`**: The primary entry point for inference. It instantiates the model architecture with empty weights, replaces the layers, and then loads the quantized state dict [longcat_video/modules/quantization.py:158-208]().

**Loading Sequence Diagram**
```mermaid
sequenceDiagram
    participant App as Demo Script
    participant Q as quantization.py
    participant M as LongCatVideoAvatarTransformer3DModel
    participant L as QuantizedLinear

    App->>Q: load_quantized_dit(checkpoint_dir)
    Q->>Q: Load config.json
    Q->>M: __init__(**config)
    M-->>Q: model (FP16/BF16)
    Q->>Q: quantize_model(model)
    loop For each nn.Linear
        Q->>L: Replace with empty QuantizedLinear
    end
    Q->>Q: load_file(safetensors)
    Q->>M: load_state_dict(quantized_weights)
    Q-->>App: Quantized Model
```
Sources: [longcat_video/modules/quantization.py:158-208](), [run_demo_avatar_multi_audio_to_video.py:22-22]()

## Usage in Inference

To enable INT8 quantization in inference scripts (e.g., `run_demo_avatar_multi_audio_to_video.py`), the `--use_int8` flag must be set. When active, the script bypasses the standard model loading and uses `load_quantized_dit` [run_demo_avatar_multi_audio_to_video.py:202-205]().

### VRAM Reduction Benefits
By quantizing the weights from 16-bit (`bfloat16`) to 8-bit (`int8`), the memory required for the DiT model weights is halved. This is critical for:
*   Running the 13.6B parameter model on 24GB VRAM GPUs (like NVIDIA RTX 3090/4090).
*   Enabling larger batch sizes or longer video sequences in a single pass.
*   Reducing I/O overhead during model loading through sharded `safetensors`.

| Component | Precision | Memory (approx) |
| :--- | :--- | :--- |
| Standard Weights | BF16 (16-bit) | ~27.2 GB |
| Quantized Weights | INT8 (8-bit) | ~13.6 GB |
| Activation Buffers | BF16 (16-bit) | Variable (Resolution dependent) |

Sources: [run_demo_avatar_multi_audio_to_video.py:114-114](), [longcat_video/modules/quantization.py:12-31]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/modules/attention.py
- longcat_video/pipeline_longcat_video.py

</details>



This page provides detailed API documentation for the LongCat-Video system's public interfaces. It covers method signatures, parameters, return types, and usage patterns for the core pipeline and supporting utilities.

For specific implementation details of the 3D Transformer architecture, see [Model Components](#3.3). For distributed computing APIs, see [Context Parallel API](#10.3). For attention mechanism configuration, see [Attention Module API](#10.2).

---

## API Organization

The LongCat-Video API is organized into three primary categories:

```mermaid
graph TB
    subgraph "Core Pipeline API"
        PIPELINE["LongCatVideoPipeline<br/>longcat_video/pipeline_longcat_video.py"]
        T2V["generate_t2v()<br/>Text-to-Video"]
        I2V["generate_i2v()<br/>Image-to-Video"]
        VC["generate_vc()<br/>Video Continuation"]
        REFINE["generate_refine()<br/>Super-Resolution"]
        ENCODE["encode_prompt()<br/>Text Encoding"]
        PREPARE["prepare_latents()<br/>Latent Initialization"]
    end
    
    subgraph "Attention System API"
        ATTN["Attention<br/>longcat_video/modules/attention.py"]
        CROSS_ATTN["MultiHeadCrossAttention<br/>longcat_video/modules/attention.py"]
        KV_CACHE["forward_with_kv_cache()<br/>KV Cache Inference"]
    end
    
    subgraph "Context Parallel API"
        CP_INIT["init_context_parallel()<br/>Topology Setup"]
        SPLIT["split_tensor_in_cp_2d()<br/>Spatial Distribution"]
        GATHER["GatherFunction2D<br/>Tensor Reconstruction"]
        BROADCAST["cp_broadcast()<br/>Group Communication"]
    end
    
    PIPELINE --> T2V
    PIPELINE --> I2V
    PIPELINE --> VC
    PIPELINE --> REFINE
    PIPELINE --> ENCODE
    PIPELINE --> PREPARE
    
    T2V -.uses.-> ATTN
    I2V -.uses.-> ATTN
    VC -.uses.-> ATTN
    VC -.uses.-> KV_CACHE
    REFINE -.uses.-> CROSS_ATTN
    
    T2V -.distributes via.-> SPLIT
    I2V -.distributes via.-> SPLIT
    VC -.distributes via.-> GATHER
```

**Sources:** [longcat_video/pipeline_longcat_video.py:59-1362](), [longcat_video/modules/attention.py:14-184](), [longcat_video/context_parallel/context_parallel_util.py:13-213]()

---

## LongCatVideoPipeline Class

The `LongCatVideoPipeline` class serves as the unified interface for all video generation tasks. It orchestrates the interaction between the tokenizer, text encoder, VAE, scheduler, and DiT model [longcat_video/pipeline_longcat_video.py:59-80]().

### Constructor

**Signature:**
```python
def __init__(
    self,
    tokenizer: AutoTokenizer,
    text_encoder: UMT5EncoderModel,
    vae: AutoencoderKLWan,
    scheduler: FlowMatchEulerDiscreteScheduler,
    dit: LongCatVideoTransformer3DModel,
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | `AutoTokenizer` | HuggingFace tokenizer for text processing [longcat_video/pipeline_longcat_video.py:70-78]() |
| `text_encoder` | `UMT5EncoderModel` | UMT5 encoder for text embeddings [longcat_video/pipeline_longcat_video.py:71-77]() |
| `vae` | `AutoencoderKLWan` | Variational autoencoder for latent space operations [longcat_video/pipeline_longcat_video.py:72-76]() |
| `scheduler` | `FlowMatchEulerDiscreteScheduler` | Flow matching scheduler for diffusion process [longcat_video/pipeline_longcat_video.py:73-79]() |
| `dit` | `LongCatVideoTransformer3DModel` | 3D transformer model (13.6B parameters) [longcat_video/pipeline_longcat_video.py:74-80]() |

**Internal State:**
- `vae_scale_factor_temporal`: Temporal compression factor (defaults to 4) [longcat_video/pipeline_longcat_video.py:83-83]()
- `vae_scale_factor_spatial`: Spatial compression factor (defaults to 8) [longcat_video/pipeline_longcat_video.py:84-84]()
- `video_processor`: `VideoProcessor` for postprocessing [longcat_video/pipeline_longcat_video.py:85-85]()

**Sources:** [longcat_video/pipeline_longcat_video.py:68-86]()

---

## Generation Methods

### generate_t2v()

Generates video frames from text prompts using the diffusion process [longcat_video/pipeline_longcat_video.py:402-402]().

**Signature:**
```python
@torch.no_grad()
def generate_t2v(
    self,
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    height: int = 480,
    width: int = 832,
    num_frames: int = 93,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
) -> Union[np.ndarray, torch.Tensor]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str \| List[str]` | Required | Text prompt(s) for video content [longcat_video/pipeline_longcat_video.py:405-405]() |
| `negative_prompt` | `str \| List[str]` | `None` | Negative prompt(s) for content exclusion [longcat_video/pipeline_longcat_video.py:406-406]() |
| `height` | `int` | `480` | Frame height (must be divisible by 16) [longcat_video/pipeline_longcat_video.py:407-407]() |
| `width` | `int` | `832` | Frame width (must be divisible by 16) [longcat_video/pipeline_longcat_video.py:408-408]() |
| `num_frames` | `int` | `93` | Number of frames (must satisfy `(num_frames-1) % 4 == 0`) [longcat_video/pipeline_longcat_video.py:409-409]() |
| `num_inference_steps` | `int` | `50` | Number of denoising steps [longcat_video/pipeline_longcat_video.py:410-410]() |
| `use_distill` | `bool` | `False` | Use distillation sampling schedule [longcat_video/pipeline_longcat_video.py:411-411]() |
| `guidance_scale` | `float` | `4.0` | Classifier-free guidance scale [longcat_video/pipeline_longcat_video.py:412-412]() |
| `output_type` | `str` | `"np"` | Output format: `"np"` or `"latent"` [longcat_video/pipeline_longcat_video.py:416-416]() |

**Returns:**
- `np.ndarray` of shape `(B, N, H, W, 3)` if `output_type="np"` [longcat_video/pipeline_longcat_video.py:608-608]()
- `torch.Tensor` of shape `(B, C, T, H/8, W/8)` if `output_type="latent"` [longcat_video/pipeline_longcat_video.py:606-606]()

**Sources:** [longcat_video/pipeline_longcat_video.py:402-609]()

---

### generate_i2v()

Generates video frames from an input image and text prompt [longcat_video/pipeline_longcat_video.py:612-612]().

**Key Differences from T2V:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `image` | `PipelineImageInput` | **Required.** Input image for first frame conditioning [longcat_video/pipeline_longcat_video.py:615-615]() |
| `resolution` | `Literal["480p", "720p"]` | Target resolution (determines H×W via `get_bucket_config`) [longcat_video/pipeline_longcat_video.py:618-618]() |

**Conditioning Mechanism:**
- Input image is encoded via VAE and normalized [longcat_video/pipeline_longcat_video.py:756-764]().
- First latent frame is fixed to the conditioned latent [longcat_video/pipeline_longcat_video.py:788-788]().
- Timestep for first frame is set to 0 to preserve conditioning [longcat_video/pipeline_longcat_video.py:789-789]().

**Sources:** [longcat_video/pipeline_longcat_video.py:612-833]()

---

### generate_vc()

Generates video continuation from a source video with spatio-temporal conditioning and optional KV caching [longcat_video/pipeline_longcat_video.py:836-836]().

**Video Continuation Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `video` | `List[Image.Image]` | Required | Input video frames for conditioning [longcat_video/pipeline_longcat_video.py:839-839]() |
| `num_cond_frames` | `int` | `13` | Number of conditioning frames from input [longcat_video/pipeline_longcat_video.py:843-843]() |
| `use_kv_cache` | `bool` | `True` | Enable KV cache optimization for conditioning frames [longcat_video/pipeline_longcat_video.py:853-853]() |
| `enhance_hf` | `bool` | `True` | Enhanced high-frequency denoising schedule [longcat_video/pipeline_longcat_video.py:855-855]() |

**KV Cache Optimization:**
- If `use_kv_cache` is enabled, the pipeline computes and stores KV caches for conditioning frames [longcat_video/pipeline_longcat_video.py:1024-1025]().
- During denoising, the DiT model reuses these caches via `forward_with_kv_cache` [longcat_video/modules/attention.py:149-181]().

**Sources:** [longcat_video/pipeline_longcat_video.py:836-1094](), [longcat_video/modules/attention.py:149-181]()

---

### generate_refine()

Generates super-resolution video from low-resolution input with optional spatial-only or spatio-temporal refinement [longcat_video/pipeline_longcat_video.py:1097-1097]().

**Refinement Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stage1_video` | `str \| np.ndarray` | Required | Low-resolution input video (480p) [longcat_video/pipeline_longcat_video.py:1101-1101]() |
| `t_thresh` | `float` | `0.5` | Noise injection threshold [longcat_video/pipeline_longcat_video.py:1111-1111]() |
| `spatial_refine_only` | `bool` | `False` | Upscale resolution only vs upscale + double FPS [longcat_video/pipeline_longcat_video.py:1112-1112]() |

**BSA Requirement:**
- Refinement requires Block Sparse Attention (BSA) enabled to handle high resolution [longcat_video/pipeline_longcat_video.py:1240-1250]().

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1337]()

---

## Supporting Methods

### encode_prompt()

Encodes text prompts into text encoder hidden states [longcat_video/pipeline_longcat_video.py:126-126]().

**Context Parallel Coordination:**
- In distributed mode, only rank 0 performs encoding [longcat_video/pipeline_longcat_video.py:493-493]().
- Results are broadcast to all CP ranks via `cp_broadcast()` [longcat_video/pipeline_longcat_video.py:508-524]().

**Sources:** [longcat_video/pipeline_longcat_video.py:126-189](), [longcat_video/context_parallel/context_parallel_util.py:84-89]()

---

### prepare_latents()

Initializes latent tensors for diffusion process with optional image/video conditioning [longcat_video/pipeline_longcat_video.py:215-215]().

**Latent Shape Calculation:**
- Temporal size: `(num_frames - 1) // vae_scale_factor_temporal + 1` [longcat_video/pipeline_longcat_video.py:237-237]().
- Spatial size: `height // 8` and `width // 8` [longcat_video/pipeline_longcat_video.py:239-239]().

**Sources:** [longcat_video/pipeline_longcat_video.py:215-283]()

---

## Utility Functions

### torch_gc()

Explicit CUDA memory management utility [longcat_video/pipeline_longcat_video.py:26-26]().

**Signature:**
```python
def torch_gc():
    torch.cuda.empty_cache()
    torch.cuda.ipc_collect()
```

**Sources:** [longcat_video/pipeline_longcat_video.py:26-29]()

---

### Context Parallel Utilities

The `context_parallel_util.py` module provides functions for distributed tensor processing.

**Key Functions:**
- `init_context_parallel()`: Initializes 2D device mesh (DP x CP) [longcat_video/context_parallel/context_parallel_util.py:13-37]().
- `split_tensor_in_cp_2d()`: Splits a tensor across spatial dimensions for CP ranks [longcat_video/context_parallel/context_parallel_util.py:91-121]().
- `GatherFunction2D`: Autograd function to gather spatially sharded tensors [longcat_video/context_parallel/context_parallel_util.py:142-173]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:1-213]()

---

For detailed subsection documentation, see:
- [LongCatVideoPipeline API](#10.1) - Complete method reference with examples
- [Attention Module API](#10.2) - Attention mechanism configuration
- [Context Parallel API](#10.3) - Multi-GPU tensor distribution utilities
- [Prompt Enhancer & Utilities](#10.4) - LLM-based prompt rewriting and UI details

---

# Page: LongCatVideoPipeline API

# LongCatVideoPipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/pipeline_longcat_video.py

</details>



This page provides a complete API reference for the `LongCatVideoPipeline` class, which is the main interface for generating videos using LongCat-Video. The pipeline orchestrates all components (text encoder, VAE, DiT transformer, scheduler) and provides four generation modes: text-to-video, image-to-video, video-continuation, and super-resolution refinement.

**Sources:** [longcat_video/pipeline_longcat_video.py:59-1362]()

## Pipeline Initialization

### LongCatVideoPipeline.__init__

```python
def __init__(
    self,
    tokenizer: AutoTokenizer,
    text_encoder: UMT5EncoderModel,
    vae: AutoencoderKLWan,
    scheduler: FlowMatchEulerDiscreteScheduler,
    dit: LongCatVideoTransformer3DModel,
)
```

Initializes the pipeline with all required components.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | `AutoTokenizer` | Tokenizer for text prompt encoding |
| `text_encoder` | `UMT5EncoderModel` | UMT5 text encoder model |
| `vae` | `AutoencoderKLWan` | VAE for latent space encoding/decoding |
| `scheduler` | `FlowMatchEulerDiscreteScheduler` | Flow matching scheduler for diffusion sampling |
| `dit` | `LongCatVideoTransformer3DModel` | Main DiT transformer model |

**Internal State:**

The constructor initializes the following internal state:

- Sets `self.device = "cuda"` as the default device [longcat_video/pipeline_longcat_video.py:81-81]()
- Extracts `vae_scale_factor_temporal` and `vae_scale_factor_spatial` from VAE config [longcat_video/pipeline_longcat_video.py:83-84]()
- Creates a `VideoProcessor` for pre/post-processing video data [longcat_video/pipeline_longcat_video.py:85-85]()
- Sets default `_num_timesteps = 1000` and `_num_distill_sample_steps = 50` [longcat_video/pipeline_longcat_video.py:87-88]()

**Sources:** [longcat_video/pipeline_longcat_video.py:68-88]()

---

## Core Generation Methods

### Generation Flow Architecture

```mermaid
graph TB
    subgraph "Pipeline API Entry Points"
        T2V["generate_t2v()"]
        I2V["generate_i2v()"]
        VC["generate_vc()"]
        SR["generate_refine()"]
    end
    
    subgraph "Shared Processing Pipeline"
        EP["encode_prompt()"]
        PL["prepare_latents()"]
        GTS["get_timesteps_sigmas()"]
        DL["Denoising Loop"]
    end
    
    subgraph "Output Processing"
        DENORM["denormalize_latents()"]
        VAE_DEC["vae.decode()"]
        POST["video_processor.postprocess_video()"]
    end
    
    T2V --> EP
    I2V --> EP
    VC --> EP
    SR --> EP
    
    EP --> PL
    PL --> GTS
    GTS --> DL
    
    DL --> DENORM
    DENORM --> VAE_DEC
    VAE_DEC --> POST
```

**Diagram: Pipeline Generation Method Flow**

All four generation methods follow a similar pipeline flow but differ in how they condition the latents and schedule timesteps.

**Sources:** [longcat_video/pipeline_longcat_video.py:401-1337]()

---

### generate_t2v

```python
@torch.no_grad()
def generate_t2v(
    self,
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    height: int = 480,
    width: int = 832,
    num_frames: int = 93,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
)
```

Generates video frames from text prompt using the diffusion process. This is pure text-to-video generation starting from random noise.

**Key Implementation Details:**

1. **Text Encoding**: Only rank 0 encodes text in multi-GPU setups, then broadcasts to other ranks [longcat_video/pipeline_longcat_video.py:493-524]().
2. **Latent Initialization**: Random latents generated from Gaussian noise if not provided [longcat_video/pipeline_longcat_video.py:538-548]().
3. **Classifier-Free Guidance**: Uses optimized CFG scale calculation via `optimized_scale()` method [longcat_video/pipeline_longcat_video.py:575-587]().
4. **Denoising Loop**: Iterates through timesteps, performing forward passes through `LongCatVideoTransformer3DModel` [longcat_video/pipeline_longcat_video.py:556-598]().

**Sources:** [longcat_video/pipeline_longcat_video.py:401-609]()

---

### generate_i2v

```python
@torch.no_grad()
def generate_i2v(
    self,
    image: PipelineImageInput,
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    resolution: Literal["480p", "720p"] = "480p",
    num_frames: int = 93,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
)
```

Generates video frames from an input image and text prompt. The first frame is fixed to the encoded input image.

**Key Implementation Details:**

1. **Resolution Determination**: Uses `get_bucket_config()` to find closest bucket matching image aspect ratio [longcat_video/pipeline_longcat_video.py:673-673]().
2. **Image Conditioning**: Encodes input image through VAE and fixes first latent frame [longcat_video/pipeline_longcat_video.py:752-769]().
3. **Timestep Manipulation**: Sets `timestep[:, :1] = 0` to keep first frame clean [longcat_video/pipeline_longcat_video.py:788-789]().
4. **Partial Latent Update**: Only updates `latents[:, :, 1:]` in scheduler step, preserving first frame [longcat_video/pipeline_longcat_video.py:817-817]().

**Sources:** [longcat_video/pipeline_longcat_video.py:612-833]()

---

### generate_vc

```python
@torch.no_grad()
def generate_vc(
    self,
    video: List[Image.Image],
    prompt: Union[str, List[str]] = None,
    negative_prompt: Union[str, List[str]] = None,
    resolution: Literal["480p", "720p"] = "480p",
    num_frames: int = 93,
    num_cond_frames: int = 13,
    num_inference_steps: int = 50,
    use_distill: bool = False,
    guidance_scale: float = 4.0,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
    use_kv_cache: bool = True,
    offload_kv_cache: bool = False,
    enhance_hf: bool = True,
)
```

Generates video continuation from existing video frames. Uses KV caching and enhanced high-frequency denoising.

**Key Implementation Details:**

1. **KV Cache Creation**: Calls `_cache_clean_latents()` to pre-compute self-attention KV cache for conditioning frames [longcat_video/pipeline_longcat_video.py:1022-1028]().
2. **Enhanced HF Mode**: Modifies timestep schedule to add uniform tail steps for high-frequency detail preservation [longcat_video/pipeline_longcat_video.py:984-993]().
3. **Conditional Denoising**: DiT forward pass with `kv_cache_dict` parameter for efficient computation [longcat_video/pipeline_longcat_video.py:1040-1052]().

```mermaid
graph LR
    subgraph "Video Continuation with KV Cache"
        VID["Input Video<br/>(13 frames)"]
        ENCODE["VAE Encode<br/>Conditioning Frames"]
        CACHE["_cache_clean_latents()<br/>Create KV Cache"]
        DENOISE["Denoising Loop<br/>with kv_cache_dict"]
        CONCAT["Concatenate<br/>cond + generated"]
        DECODE["VAE Decode"]
        OUT["Output Video<br/>(93 frames)"]
    end
    
    VID --> ENCODE
    ENCODE --> CACHE
    CACHE --> DENOISE
    DENOISE --> CONCAT
    CONCAT --> DECODE
    DECODE --> OUT
```

**Diagram: Video Continuation KV Cache Flow**

**Sources:** [longcat_video/pipeline_longcat_video.py:836-1094]()

---

### generate_refine

```python
@torch.no_grad()
def generate_refine(
    self,
    image: Optional[PipelineImageInput] = None,
    video: Optional[List[Image.Image]] = None,
    prompt: Union[str, List[str]] = None,
    stage1_video: Optional[str] = None,
    num_cond_frames: int = 0,
    num_inference_steps: int = 50,
    num_videos_per_prompt: Optional[int] = 1,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.Tensor] = None,
    output_type: Optional[str] = "np",
    return_dict: bool = True,
    attention_kwargs: Optional[Dict[str, Any]] = None,
    max_sequence_length: int = 512,
    t_thresh: float = 0.5,
    spatial_refine_only: bool = False,
)
```

Generates super-resolution video from low-resolution input. Supports both spatial-only and spatio-temporal upsampling.

**Key Implementation Details:**

1. **Upsampling Strategy**: Bilinear interpolation for spatial and trilinear for temporal upsampling [longcat_video/pipeline_longcat_video.py:1226-1235]().
2. **Partial Noising**: `latent = (1 - t_thresh) * latent + t_thresh * noise` [longcat_video/pipeline_longcat_video.py:1259-1259]().
3. **Frame Padding**: Adds padding frames to ensure divisibility by BSA granularity (4) [longcat_video/pipeline_longcat_video.py:1238-1255]().

**Sources:** [longcat_video/pipeline_longcat_video.py:1097-1337]()

---

## Helper Methods

### encode_prompt
Encodes text prompts into embeddings using the UMT5 text encoder [longcat_video/pipeline_longcat_video.py:126-189](). It performs `prompt_clean()` and handles duplication for `num_videos_per_prompt`.

### prepare_latents
Prepares latent tensors, handling random initialization or VAE encoding of input images/videos [longcat_video/pipeline_longcat_video.py:215-283]().

### normalize_latents / denormalize_latents
Normalizes and denormalizes latents using `latents_mean` and `latents_std` from VAE config [longcat_video/pipeline_longcat_video.py:379-399]().

### get_timesteps_sigmas
Computes sigma values for timestep scheduling, supporting both standard and distillation modes [longcat_video/pipeline_longcat_video.py:313-325]().

### KV Cache Management
Methods like `_cache_clean_latents()` and `_get_kv_cache_dict()` manage the self-attention KV cache for efficient video continuation [longcat_video/pipeline_longcat_video.py:327-350]().

---

## Multi-GPU Context Parallelism

```mermaid
graph TB
    subgraph "Rank 0 (Master)"
        R0_ENC["encode_prompt()"]
        R0_BROAD["cp_broadcast()"]
    end
    
    subgraph "Rank N (Workers)"
        RN_ZEROS["Create Zero Tensors"]
        RN_RECV["cp_broadcast() receive"]
    end
    
    subgraph "Shared Processing"
        LATENTS["prepare_latents()<br/>+ cp_broadcast()"]
        DENOISE["Synchronized<br/>Denoising Loop"]
        BARRIER["torch.distributed.barrier()"]
    end
    
    R0_ENC --> R0_BROAD
    R0_BROAD --> RN_RECV
    
    RN_ZEROS --> RN_RECV
    
    R0_BROAD --> LATENTS
    RN_RECV --> LATENTS
    
    LATENTS --> BARRIER
    BARRIER --> DENOISE
```

**Diagram: Multi-GPU Context Parallel Workflow**

The pipeline supports multi-GPU inference via context parallelism:
- **Broadcasting**: Only Rank 0 encodes text and generates latents, then broadcasts to all ranks using `context_parallel_util.cp_broadcast()` [longcat_video/pipeline_longcat_video.py:493-524]().
- **Synchronization**: `torch.distributed.barrier()` ensures all ranks are synchronized before the denoising loop starts [longcat_video/pipeline_longcat_video.py:553-554]().

**Sources:** [longcat_video/pipeline_longcat_video.py:493-524](), [longcat_video/pipeline_longcat_video.py:549-554](), [longcat_video/context_parallel/context_parallel_util.py]()

---

# Page: Attention Module API

# Attention Module API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/modules/attention.py
- longcat_video/modules/avatar/attention.py

</details>



This page provides detailed API documentation for the attention module classes: `Attention` and `MultiHeadCrossAttention`. These classes implement the self-attention and cross-attention mechanisms that form the core computational primitives of the LongCatVideoTransformer3DModel.

The implementation is provided in two variants: the standard module [longcat_video/modules/attention.py:14-276]() and an extended version for avatar tasks [longcat_video/modules/avatar/attention.py:25-414]() which includes advanced masking and multi-reference logic.

---

## Attention Class

The `Attention` class implements multi-head self-attention with pluggable backends (FlashAttention-2, FlashAttention-3, xFormers, Block Sparse Attention) and RoPE 3D positional embeddings.

**Sources:** [longcat_video/modules/attention.py:14-181](), [longcat_video/modules/avatar/attention.py:25-316]()

### Class Definition

```python
class Attention(nn.Module)
```

Located at [longcat_video/modules/attention.py:14]() and [longcat_video/modules/avatar/attention.py:25]()

### Initialization Parameters

The `__init__` method signature:

```python
def __init__(
    self,
    dim: int,
    num_heads: int,
    enable_flashattn3: bool = False,
    enable_flashattn2: bool = False,
    enable_xformers: bool = False,
    enable_bsa: bool = False,
    bsa_params: dict = None,
    cp_split_hw: Optional[List[int]] = None
) -> None
```

[longcat_video/modules/attention.py:15-25](), [longcat_video/modules/avatar/attention.py:26-36]()

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `dim` | `int` | Yes | Model dimension. Must be divisible by `num_heads`. |
| `num_heads` | `int` | Yes | Number of attention heads. |
| `enable_flashattn3` | `bool` | No | Enable FlashAttention-3 backend. Default: `False`. |
| `enable_flashattn2` | `bool` | No | Enable FlashAttention-2 backend. Default: `False`. |
| `enable_xformers` | `bool` | No | Enable xFormers backend. Default: `False`. |
| `enable_bsa` | `bool` | No | Enable Block Sparse Attention. Default: `False`. |
| `bsa_params` | `dict` | No | BSA configuration parameters. Required if `enable_bsa=True`. |
| `cp_split_hw` | `Optional[List[int]]` | No | Context parallel split factors `[H_split, W_split]` for spatial distribution. |

### Component Initialization

The constructor initializes the following submodules:

- **`self.qkv`**: `nn.Linear(dim, dim * 3, bias=True)` - Projects input to query, key, value triplet [longcat_video/modules/attention.py:39]()
- **`self.q_norm`**: `RMSNorm_FP32(head_dim, eps=1e-6)` - Normalizes query vectors [longcat_video/modules/attention.py:40]()
- **`self.k_norm`**: `RMSNorm_FP32(head_dim, eps=1e-6)` - Normalizes key vectors [longcat_video/modules/attention.py:41]()
- **`self.proj`**: `nn.Linear(dim, dim)` - Output projection [longcat_video/modules/attention.py:42]()
- **`self.rope_3d`**: `RotaryPositionalEmbedding(head_dim, cp_split_hw)` - 3D rotary positional embeddings [longcat_video/modules/attention.py:44-47]()

**Sources:** [longcat_video/modules/attention.py:26-47](), [longcat_video/modules/avatar/attention.py:37-58]()

---

### Attention Class Architecture

```mermaid
graph TB
    subgraph "Attention Class (longcat_video/modules/attention.py)"
        INPUT["Input: x<br/>[B, N, dim]"]
        
        subgraph "Linear Projections"
            QKV["self.qkv<br/>nn.Linear(dim, dim*3)"]
            PROJ["self.proj<br/>nn.Linear(dim, dim)"]
        end
        
        subgraph "Normalization"
            QNORM["self.q_norm<br/>RMSNorm_FP32(head_dim)"]
            KNORM["self.k_norm<br/>RMSNorm_FP32(head_dim)"]
        end
        
        subgraph "Positional Encoding"
            ROPE["self.rope_3d<br/>RotaryPositionalEmbedding"]
        end
        
        subgraph "Backend Selection"
            BSA["enable_bsa=True<br/>flash_attn_bsa_3d()"]
            FA3["enable_flashattn3=True<br/>flash_attn_func()"]
            FA2["enable_flashattn2=True<br/>flash_attn_func()"]
            XFORM["enable_xformers=True<br/>memory_efficient_attention()"]
        end
        
        INPUT --> QKV
        QKV --> QNORM
        QKV --> KNORM
        QNORM --> ROPE
        KNORM --> ROPE
        ROPE --> BSA
        ROPE --> FA3
        ROPE --> FA2
        ROPE --> XFORM
        BSA --> PROJ
        FA3 --> PROJ
        FA2 --> PROJ
        XFORM --> PROJ
    end
    
    subgraph "Configuration Parameters"
        DIM["dim: int"]
        HEADS["num_heads: int"]
        CP["cp_split_hw: List[int]"]
        BSA_PARAM["bsa_params: dict"]
    end
    
    DIM --> QKV
    HEADS --> QKV
    CP --> ROPE
    BSA_PARAM --> BSA
```

**Sources:** [longcat_video/modules/attention.py:14-47](), [longcat_video/modules/avatar/attention.py:25-58]()

---

## Forward Method

The primary inference method for standard self-attention.

### Method Signature

```python
# Standard implementation
def forward(
    self, 
    x: torch.Tensor, 
    shape=None, 
    num_cond_latents=None, 
    return_kv=False
) -> torch.Tensor

# Avatar implementation (extended parameters)
def forward(
    self, 
    x: torch.Tensor, 
    shape=None, 
    num_cond_latents=None, 
    return_kv=False, 
    num_ref_latents=None, 
    ref_img_index=None, 
    mask_frame_range=None, 
    ref_target_masks=None
) -> torch.Tensor
```

[longcat_video/modules/attention.py:107](), [longcat_video/modules/avatar/attention.py:118]()

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `x` | `torch.Tensor` | Yes | Input tensor of shape `[B, N, C]`. |
| `shape` | `tuple` | No | Spatial-temporal shape `(T, H, W)` for 3D RoPE and BSA. |
| `num_cond_latents` | `int` | No | Number of conditioning frames (for I2V/VC). |
| `return_kv` | `bool` | No | If `True`, returns cached key/value tensors. |
| `num_ref_latents` | `int` | No | (Avatar) Number of reference latents. |
| `ref_img_index` | `int` | No | (Avatar) Index for reference image insertion. |
| `mask_frame_range` | `list` | No | (Avatar) Range of frames to mask during attention. |

**Sources:** [longcat_video/modules/attention.py:107-147](), [longcat_video/modules/avatar/attention.py:118-283]()

### Forward Pass Data Flow

```mermaid
graph TB
    INPUT["Input x<br/>[B, N, C]"]
    
    subgraph "QKV Projection"
        LINEAR["self.qkv(x)<br/>[B, N, 3*dim]"]
        RESHAPE["reshape to<br/>[B, N, 3, num_heads, head_dim]"]
        SPLIT["unbind to q, k, v<br/>each [B, num_heads, N, head_dim]"]
    end
    
    subgraph "Normalization"
        NORM["self.q_norm(q)<br/>self.k_norm(k)"]
    end
    
    subgraph "Conditional Caching"
        CHECK_CACHE{"return_kv?"}
        CACHE["k_cache = k.clone()<br/>v_cache = v.clone()"]
    end
    
    subgraph "Positional Encoding"
        ROPE_APPLY["self.rope_3d(q, k, shape)"]
    end
    
    subgraph "Conditional Attention Logic"
        CHECK_COND{"num_cond_latents > 0?"}
        SPLIT_COND["Split q, k, v into<br/>cond and noise regions"]
        ATTN_COND["_process_attn(q_cond, k_cond, v_cond)"]
        ATTN_NOISE["_process_attn(q_noise, k, v)"]
        MERGE["torch.cat([x_cond, x_noise])"]
    end
    
    subgraph "Output Projection"
        TRANSPOSE["transpose [B, H, N, D]<br/>to [B, N, H, D]"]
        FLAT["reshape to [B, N, C]"]
        PROJ["self.proj(x)"]
    end
    
    INPUT --> LINEAR
    LINEAR --> RESHAPE
    RESHAPE --> SPLIT
    SPLIT --> NORM
    NORM --> CHECK_CACHE
    CHECK_CACHE -->|Yes| CACHE
    CHECK_CACHE --> ROPE_APPLY
    ROPE_APPLY --> CHECK_COND
    CHECK_COND -->|Yes| SPLIT_COND
    SPLIT_COND --> ATTN_COND
    SPLIT_COND --> ATTN_NOISE
    ATTN_COND --> MERGE
    ATTN_NOISE --> MERGE
    MERGE --> TRANSPOSE
    CHECK_COND -->|No| ATTN_STD["_process_attn(q, k, v, shape)"]
    ATTN_STD --> TRANSPOSE
    TRANSPOSE --> FLAT
    FLAT --> PROJ
    PROJ --> OUTPUT["Output<br/>[B, N, C]"]
```

**Sources:** [longcat_video/modules/attention.py:107-147](), [longcat_video/modules/avatar/attention.py:118-283]()

---

## Forward with KV Cache Method

Optimized inference method that reuses cached key-value pairs from previous frames for efficient video continuation.

### Method Signature

```python
def forward_with_kv_cache(
    self, 
    x: torch.Tensor, 
    shape=None, 
    num_cond_latents=None, 
    kv_cache=None
) -> torch.Tensor
```

[longcat_video/modules/attention.py:149](), [longcat_video/modules/avatar/attention.py:285]()

### KV Cache Mechanism

The method concatenates cached keys/values with newly computed ones:

1. Extract `k_cache`, `v_cache` from the `kv_cache` tuple [longcat_video/modules/attention.py:161]().
2. Concatenate cached and new k/v: `k_full = torch.cat([k_cache, k], dim=2)` [longcat_video/modules/attention.py:168-169]().
3. Apply RoPE with adjusted temporal dimension `(T + num_cond_latents, H, W)` [longcat_video/modules/attention.py:171]().
4. Extract only the new query tokens for attention computation [longcat_video/modules/attention.py:172]().

**Sources:** [longcat_video/modules/attention.py:149-181](), [longcat_video/modules/avatar/attention.py:285-316]()

---

## _process_attn Helper Method

Internal method that dispatches to the appropriate attention backend. The `@ulysses_wrapper` decorator enables Ulysses-style context parallelism [longcat_video/modules/attention.py:49]().

### Backend-Specific Processing

- **BSA**: Enabled when `enable_bsa=True` and `shape[0] > 1`. Calls `flash_attn_bsa_3d` [longcat_video/modules/attention.py:58-67]().
- **FlashAttention-3**: Calls `flash_attn_func` from `flash_attn_interface` [longcat_video/modules/attention.py:68-79]().
- **FlashAttention-2**: Calls `flash_attn_func` from `flash_attn` [longcat_video/modules/attention.py:80-92]().
- **xFormers**: Calls `xformers.ops.memory_efficient_attention` [longcat_video/modules/attention.py:93-101]().

**Sources:** [longcat_video/modules/attention.py:49-105](), [longcat_video/modules/avatar/attention.py:60-116]()

---

## MultiHeadCrossAttention Class

Implements cross-attention between latent representations and text/audio conditioning embeddings. The Avatar variant [longcat_video/modules/avatar/attention.py:319]() includes additional support for audio feature integration.

### Class Definition

```python
class MultiHeadCrossAttention(nn.Module)
```

[longcat_video/modules/attention.py:184](), [longcat_video/modules/avatar/attention.py:319]()

### Component Initialization

- **`self.q_linear`**: `nn.Linear(dim, dim)` [longcat_video/modules/attention.py:200]()
- **`self.kv_linear`**: `nn.Linear(dim, dim * 2)` [longcat_video/modules/attention.py:201]()
- **`self.q_norm` / `self.k_norm`**: `RMSNorm_FP32` [longcat_video/modules/attention.py:204-205]()

**Sources:** [longcat_video/modules/attention.py:185-209](), [longcat_video/modules/avatar/attention.py:320-344]()

---

## MultiHeadCrossAttention Forward Method

### Cross-Attention Architecture

```mermaid
graph TB
    subgraph "Inputs"
        X["x: Latent Tokens<br/>[B, N, dim]"]
        COND["cond: Text/Audio<br/>[B, M, dim]"]
        KV_LEN["kv_seqlen: [len1, len2, ..., lenB]"]
    end
    
    subgraph "MultiHeadCrossAttention (longcat_video/modules/attention.py)"
        Q_LIN["self.q_linear(x)"]
        KV_LIN["self.kv_linear(cond)"]
        Q_NORM["self.q_norm(q)"]
        K_NORM["self.k_norm(k)"]
        
        subgraph "Backend"
            VARLEN["flash_attn_varlen_func<br/>or memory_efficient_attention"]
        end
        
        PROJ["self.proj(x)"]
    end
    
    X --> Q_LIN
    COND --> KV_LIN
    Q_LIN --> Q_NORM
    KV_LIN --> K_NORM
    Q_NORM --> VARLEN
    K_NORM --> VARLEN
    KV_LEN --> VARLEN
    VARLEN --> PROJ
    PROJ --> OUTPUT["Output<br/>[B, N, dim]"]
```

**Sources:** [longcat_video/modules/attention.py:211-276](), [longcat_video/modules/avatar/attention.py:346-414]()

### Variable-Length Sequence Handling

Cross-attention supports variable-length conditioning sequences per batch element using `kv_seqlen`. This is handled via `flash_attn_varlen_func` with cumulative sequence length tensors (`cu_seqlens_q`, `cu_seqlens_k`) [longcat_video/modules/attention.py:227-239]().

### Conditional Noise Masking

When `num_cond_latents > 0`, only the noise tokens (excluding conditioning latents) participate in cross-attention. This ensures conditioning latents do not attend to text/audio embeddings [longcat_video/modules/attention.py:263-275]().

**Sources:** [longcat_video/modules/attention.py:211-276](), [longcat_video/modules/avatar/attention.py:346-414]()

---

# Page: Context Parallel API

# Context Parallel API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/context_parallel/ulysses_wrapper.py

</details>



## Purpose and Scope

This page documents the Context Parallel API, which provides low-level functions for distributing and gathering tensors across GPUs in a 2D mesh topology. These utilities enable spatial partitioning of video latents during inference, allowing the system to process high-resolution videos that exceed single-GPU memory capacity.

For conceptual information about the context parallelism strategy and how spatial splitting works, see [Context Parallelism](). For information about multi-GPU inference setup and distributed environment configuration, see [Multi-GPU Inference Setup]().

This page covers:
- Initialization functions for establishing the distributed topology
- State query functions for accessing rank and group information
- Tensor split and gather operations for 2D spatial partitioning
- DeepSpeed Ulysses style all-to-all communication for attention

---

## Module Overview

The context parallel API is implemented in two primary modules. `context_parallel_util.py` manages global state and provides functions for distributed operations on a 2D process mesh organized into **Data Parallel (DP)** and **Context Parallel (CP)** dimensions. `ulysses_wrapper.py` provides communication primitives for sequence-parallel attention.

### Context Parallel Entity Map

```mermaid
graph TB
    subgraph "Natural Language Space"
        TOPOLOGY["2D Process Mesh"]
        COMM["Communication Primitives"]
        SPLIT["Spatial Partitioning"]
    end

    subgraph "Code Entity Space"
        INIT_CP["init_context_parallel()"]
        A2A["all_to_all()"]
        ULYSSES["ulysses_wrapper()"]
        SPLIT_2D["split_cp_2d()"]
        GATHER_2D["gather_cp_2d()"]
        CP_UTIL["context_parallel_util.py"]
        ULY_WRAP["ulysses_wrapper.py"]
    end

    TOPOLOGY -- "initialized by" --> INIT_CP
    INIT_CP -- "defined in" --> CP_UTIL
    COMM -- "implemented via" --> A2A
    A2A -- "defined in" --> ULY_WRAP
    ULYSSES -- "decorates" --> ULY_WRAP
    SPLIT -- "performed by" --> SPLIT_2D
    SPLIT_2D -- "defined in" --> CP_UTIL
    GATHER_2D -- "defined in" --> CP_UTIL
```

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:1-243](), [longcat_video/context_parallel/ulysses_wrapper.py:1-117]()

---

## Initialization

### init_context_parallel

The `init_context_parallel` function establishes the 2D mesh topology and initializes all global state variables. This must be called before any other context parallel operations.

**Function Signature:**
```python
init_context_parallel(context_parallel_size: int = 1,
                          global_rank: int = 0,
                          world_size: int = 1)
```

**Behavior:**

1. Validates that `world_size` is divisible by `context_parallel_size` [longcat_video/context_parallel/context_parallel_util.py:19-20]().
2. Calculates `dp_size = world_size // context_parallel_size` [longcat_video/context_parallel/context_parallel_util.py:23]().
3. Creates a 2D device mesh with dimensions `(dp_size, cp_size)` using `init_device_mesh` [longcat_video/context_parallel/context_parallel_util.py:26]().
4. Extracts DP and CP process groups and ranks from the mesh [longcat_video/context_parallel/context_parallel_util.py:29-34]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:13-38]()

---

## DeepSpeed Ulysses Communication

The codebase supports DeepSpeed Ulysses style parallelism for attention mechanisms, where the sequence is gathered and the attention heads are split across the CP group.

### all_to_all

The `all_to_all` function performs the core communication required to swap partitioning dimensions (e.g., from sequence-parallel to head-parallel).

**Function Signature:**
```python
all_to_all(tensor, scatter_idx, gather_idx, group=None, gather=True)
```

**Implementation Details:**
- **Chunking:** The tensor is reshaped and permuted to bring the `scatter_idx` dimension to the front for chunking [longcat_video/context_parallel/ulysses_wrapper.py:30-44]().
- **Communication:** Uses `dist.all_to_all_single` to exchange chunks across the process group [longcat_video/context_parallel/ulysses_wrapper.py:51]().
- **Reordering:** The resulting tensor is permuted and reshaped to concatenate chunks along the `gather_idx` [longcat_video/context_parallel/ulysses_wrapper.py:54-81]().

### Ulysses Wrapper

The `ulysses_wrapper` is a decorator designed to wrap attention forward passes.

```mermaid
sequenceDiagram
    participant Attn as Attention Module
    participant Wrap as ulysses_wrapper
    participant In as ulysses_a2a_in
    participant Out as ulysses_a2a_out
    
    Attn->>Wrap: forward(Q, K, V)
    Wrap->>In: [B, H, S/N, D]
    In->>In: all_to_all(scatter=1, gather=2)
    In-->>Wrap: [B, H/N, S, D]
    Wrap->>Attn: local_attention(Q, K, V)
    Attn-->>Wrap: output [B, H/N, S, D]
    Wrap->>Out: [B, H/N, S, D]
    Out->>Out: all_to_all(scatter=2, gather=1)
    Out-->>Wrap: [B, H, S/N, D]
    Wrap-->>Attn: Final Output
```

**Sources:** [longcat_video/context_parallel/ulysses_wrapper.py:7-117]()

---

## Tensor Operations

### 2D Spatial Splitting and Gathering

These operations handle the partitioning of spatial latents across GPUs.

| Function | Description |
|----------|-------------|
| `split_cp_2d` | Uses `SplitFunction2D` to partition a tensor across height and width dimensions [longcat_video/context_parallel/context_parallel_util.py:231-235](). |
| `gather_cp_2d` | Uses `GatherFunction2D` to collect distributed spatial chunks into a single tensor [longcat_video/context_parallel/context_parallel_util.py:224-228](). |
| `split_tensor_in_cp_2d` | Internal utility that performs the actual `split` calls along height and width axes [longcat_video/context_parallel/context_parallel_util.py:91-121](). |

### Custom Autograd Functions

The API uses custom `torch.autograd.Function` classes to ensure gradients are correctly communicated during training:

1.  **GatherFunction2D**:
    - **Forward**: Performs `all_gather` and concatenates chunks along height/width dimensions [longcat_video/context_parallel/context_parallel_util.py:161-169]().
    - **Backward**: Splits the output gradient back into local chunks for the previous layer [longcat_video/context_parallel/context_parallel_util.py:176-184]().

2.  **SplitFunction2D**:
    - **Forward**: Partitions the input tensor [longcat_video/context_parallel/context_parallel_util.py:195]().
    - **Backward**: Performs `all_gather` on gradients and averages them by `cp_size` [longcat_video/context_parallel/context_parallel_util.py:202-212]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:142-215]()

---

## State Query and Utilities

### State Queries
The module maintains global variables `cp_size`, `dp_size`, `cp_group`, and `dp_group` which can be accessed via getter functions:
- `get_cp_size()` [longcat_video/context_parallel/context_parallel_util.py:40-42]()
- `get_cp_group()` [longcat_video/context_parallel/context_parallel_util.py:62-64]()
- `get_cp_rank()` [longcat_video/context_parallel/context_parallel_util.py:72-74]()

### Optimal Split Calculation
The `get_optimal_split` function calculates the most balanced factors for 2D partitioning based on the total `cp_size`. For example, if `cp_size=4`, it returns `[2, 2]`. If `cp_size=6`, it returns `[2, 3]` [longcat_video/context_parallel/context_parallel_util.py:238-243]().

**Sources:** [longcat_video/context_parallel/context_parallel_util.py:40-81](), [longcat_video/context_parallel/context_parallel_util.py:238-243]()

---

# Page: Prompt Enhancer & Utilities

# Prompt Enhancer & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- longcat_video/utils/bukcet_config.py
- longcat_video/utils/prompt_enhancer.py
- run_streamlit.py

</details>



The LongCat-Video system includes a suite of utility modules designed to optimize input quality, manage spatial constraints via bucket configurations, and provide an accessible web interface for end-users. These utilities bridge the gap between raw user input and the precise tensor requirements of the diffusion pipeline.

## Prompt Enhancer

The `prompt_enhancer` utility leverages Large Language Models (LLMs) and Vision-Language Models (VLMs) to rewrite brief or simple user prompts into highly descriptive, high-quality instructions optimized for video generation.

### LLM/VLM Integration
The utility uses the `OpenAI` client interface to communicate with external models [longcat_video/utils/prompt_enhancer.py:7](). It supports multiple prompting strategies based on the input type (Text-only vs. Image-conditioned) and the target language (English vs. Chinese).

Key System Prompts defined in `longcat_video/utils/prompt_enhancer.py`:
*   **`LM_ZH_SYS_PROMPT`**: Instructions for rewriting Chinese text descriptions, focusing on visible details and style consistency [longcat_video/utils/prompt_enhancer.py:34-48]().
*   **`LM_EN_SYS_PROMPT`**: English prompt engineering instructions, aiming for 100-150 words with specific focus on subject features and shot scales [longcat_video/utils/prompt_enhancer.py:50-64]().
*   **`VL_ZH_SYS_PROMPT`**: Vision-Language instructions for Image-to-Video (I2V) tasks, requiring the model to combine image content with text to infer motion [longcat_video/utils/prompt_enhancer.py:66-78]().

### Image Processing for VLM
Before sending images to a VLM for prompt enhancement, the utility performs compression to meet API constraints:
1.  **`compress_image`**: Opens an image using `PIL`, converts RGBA to RGB, and iteratively reduces JPEG quality until the file size is below a `max_size_kb` threshold (default 500KB) [longcat_video/utils/prompt_enhancer.py:10-25]().
2.  **`encode_image`**: Converts the compressed image bytes into a base64-encoded string for API transmission [longcat_video/utils/prompt_enhancer.py:27-28]().

**Prompt Enhancement Data Flow**
The following diagram illustrates how raw inputs are transformed into enhanced prompts.

Title: Prompt Enhancement Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIn["User Raw Prompt"]
        UserImg["User Reference Image"]
    end

    subgraph "prompt_enhancer.py"
        Compress["compress_image()"]
        Encode["encode_image()"]
        LLMClient["OpenAI Client"]
    end

    UserImg --> Compress
    Compress --> Encode
    Encode --> LLMClient
    UserIn --> LLMClient
    
    LLMClient -- "LM_EN_SYS_PROMPT / VL_ZH_SYS_PROMPT" --> EnhancedPrompt["Enhanced Prompt String"]
    
    subgraph "Code Entity Space"
        EnhancedPrompt --> Pipeline["LongCatVideoPipeline"]
    end
```
Sources: [longcat_video/utils/prompt_enhancer.py:1-85](), [longcat_video/pipeline_longcat_video.py:1-50]()

## Bucket Configuration

LongCat-Video utilizes a "bucket" system to handle various aspect ratios efficiently. This ensures that the DiT (Diffusion Transformer) receives tensors with dimensions that are multiples of the required patches while maintaining the desired resolution (e.g., 480p or 720p).

### Aspect Ratio Tables
The `longcat_video/utils/bukcet_config.py` file defines several dictionaries mapping aspect ratio strings to specific `[Height, Width]` pairs. These tables are categorized by the target resolution and the `scale_factor_spatial` (which relates to the VAE downsampling and DiT patch size).

*   **480p Buckets**: Managed via `ASPECT_RATIO_627` variants. For a standard 480p setup, it supports ratios from 0.26 (vertical) to 4.00 (ultrawide) [longcat_video/utils/bukcet_config.py:1-8]().
*   **720p Buckets**: Managed via `ASPECT_RATIO_960` variants [longcat_video/utils/bukcet_config.py:43-52]().

### Configuration Selection
The function `get_bucket_config(resolution, scale_factor_spatial)` acts as the selector [longcat_video/utils/bukcet_config.py:91](). It returns the appropriate dictionary based on the requested generation quality and the model's spatial scaling architecture:
*   If `resolution == '480p'` and `scale_factor_spatial` is 16 or 32, it returns `ASPECT_RATIO_627` [longcat_video/utils/bukcet_config.py:92-94]().
*   If `resolution == '720p'` and `scale_factor_spatial` is 16 or 32, it returns `ASPECT_RATIO_960` [longcat_video/utils/bukcet_config.py:101-103]().

Sources: [longcat_video/utils/bukcet_config.py:1-112]()

## Streamlit Web UI

The `run_streamlit.py` script provides a comprehensive web interface for interacting with the `LongCatVideoPipeline`. It supports T2V, I2V, and VC modes with real-time parameter adjustment.

### Model Initialization
The UI uses the `@st.cache_resource` decorator on `load_model` to ensure the heavy model weights are only loaded into VRAM once [run_streamlit.py:38-40]().
1.  **Device Setup**: Detects CUDA availability and sets `torch_dtype` to `bfloat16` for optimized inference [run_streamlit.py:42-43]().
2.  **Component Loading**: Loads the `tokenizer`, `text_encoder`, `vae`, `scheduler`, and `dit` from the specified checkpoint directory [run_streamlit.py:47-51]().
3.  **LoRA Integration**: Automatically loads `cfg_step_lora` (for distillation) and `refinement_lora` (for upscaling) into the DiT [run_streamlit.py:62-66]().

### Interface Components
The UI is divided into a sidebar for settings and a main area for input/output:
*   **Mode Selection**: A dropdown to switch between `t2v`, `i2v`, and `vc` [run_streamlit.py:104-108]().
*   **Feature Toggles**: Checkboxes for "Distill Mode" (fast 16-step generation) and "Super-Resolution Mode" [run_streamlit.py:110-111]().
*   **Dynamic Inputs**: 
    *   T2V allows custom `Height` and `Width` inputs [run_streamlit.py:119-122]().
    *   I2V provides a file uploader for images [run_streamlit.py:158-162]().
    *   VC provides a file uploader for source videos [run_streamlit.py:168-172]().

**Streamlit UI Architecture**
This diagram maps UI interactions to the underlying pipeline methods.

Title: Streamlit UI to Pipeline Mapping
```mermaid
graph LR
    subgraph "Streamlit UI (run_streamlit.py)"
        ModeSelect["selectbox: Mode"]
        DistillCheck["checkbox: Enable Distill"]
        RefineCheck["checkbox: Enable Refine"]
        GenButton["button: Generate Video"]
    end

    subgraph "Pipeline Logic (pipeline_longcat_video.py)"
        T2V_Call["generate_t2v()"]
        I2V_Call["generate_i2v()"]
        VC_Call["generate_vc()"]
        Refine_Call["generate_refine()"]
    end

    GenButton -->|Mode == 't2v'| T2V_Call
    GenButton -->|Mode == 'i2v'| I2V_Call
    GenButton -->|Mode == 'vc'| VC_Call
    
    RefineCheck -->|True| Refine_Call
    DistillCheck -->|True| Steps["num_inference_steps = 16"]
```
Sources: [run_streamlit.py:1-172](), [longcat_video/pipeline_longcat_video.py:50-100]()

### Performance Utilities
The script includes a `torch_gc()` function that calls `torch.cuda.empty_cache()` and `torch.cuda.ipc_collect()` to mitigate memory fragmentation during long generation sessions [run_streamlit.py:20-22]().

Sources: [run_streamlit.py:1-172]()

---

# Page: Training & RLHF

# Training & RLHF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf

</details>



## Purpose and Scope

This document describes the training methodology for LongCat-Video, specifically the **Multi-reward Group Relative Policy Optimization (GRPO)** approach used to align the model with human preferences. This page covers the training strategy, reward signals, and architectural considerations for RLHF and video-continuation pre-training.

LongCat-Video is a 13.6B parameter unified model. Its training process is designed to support Text-to-Video (T2V), Image-to-Video (I2V), and Video-Continuation (VC) within a single framework [README.md:31-35]().

**Sources**: [README.md:31-35]()

---

## Training Overview

LongCat-Video is trained using a **multi-reward Reinforcement Learning from Human Feedback (RLHF)** approach, specifically implementing **Group Relative Policy Optimization (GRPO)** [README.md:38-40](). This methodology enables the model to optimize for multiple quality dimensions simultaneously, producing videos that align with human preferences across text-alignment, visual quality, and motion quality.

### Key Training Characteristics

| Aspect | Details |
|--------|---------|
| **Training Method** | Multi-reward GRPO (Group Relative Policy Optimization) [README.md:38-40]() |
| **Model Type** | RLHF-aligned Diffusion Transformer |
| **Architecture** | Dense 13.6B parameters [README.md:31-32]() |
| **Native Capabilities** | Pretrained on Video-Continuation for long video generation [README.md:35-36]() |
| **Strategy** | Coarse-to-fine generation along temporal and spatial axes [README.md:37-38]() |

The model demonstrates performance comparable to commercial solutions like Veo3 and PixVerse-V5 while using a dense architecture rather than Mixture-of-Experts (MoE) [README.md:142-164]().

**Sources**: [README.md:31-40](), [README.md:142-164]()

---

## Multi-reward GRPO Architecture

The GRPO framework optimizes the policy model (the DiT) by sampling multiple outputs for each prompt and calculating relative advantages.

```mermaid
graph TB
    subgraph "Training Pipeline"
        DIT["LongCatVideoTransformer3DModel<br/>(longcat_video_dit.py)"]
        
        subgraph "Generation Phase"
            PROMPT["Text Prompts"]
            POLICY["Policy Model<br/>(Current Checkpoint)"]
            VIDEOS["Generated Video Latents"]
        end
        
        subgraph "Reward Computation"
            REW1["Text-Alignment RM"]
            REW2["Visual Quality RM"]
            REW3["Motion Quality RM"]
            REW4["Overall Quality RM"]
            COMBINE["Multi-Reward Aggregator"]
        end
        
        subgraph "GRPO Optimization"
            GROUP["Group Sampling<br/>(K samples per prompt)"]
            RELATIVE["Relative Advantage Estimation"]
            UPDATE["Policy Gradient Update"]
        end
    end
    
    PROMPT --> POLICY
    POLICY --> DIT
    DIT --> VIDEOS
    
    VIDEOS --> REW1
    VIDEOS --> REW2
    VIDEOS --> REW3
    VIDEOS --> REW4
    
    REW1 --> COMBINE
    REW2 --> COMBINE
    REW3 --> COMBINE
    REW4 --> COMBINE
    
    COMBINE --> GROUP
    GROUP --> RELATIVE
    RELATIVE --> UPDATE
    UPDATE --> DIT
    
    style DIT fill:#ffffff,stroke:#000,stroke-width:2px
```

### Reward Signal Design

Based on the Mean Opinion Score (MOS) evaluation metrics, the training process optimizes for primary quality dimensions [README.md:142-164]():

| Reward Type | Evaluation Criteria |
|-------------|---------------------|
| **Text-Alignment** | Semantic consistency between prompt and video content |
| **Visual Quality** | Clarity, resolution, artifacts, and aesthetic appeal |
| **Motion Quality** | Temporal coherence, smoothness, and natural dynamics |
| **Image-Alignment** | Consistency between input image and video (for I2V) |

**Sources**: [README.md:38-40](), [README.md:142-164]()

---

## Video-Continuation Pre-training

A distinguishing feature of LongCat-Video is its native pre-training on **Video-Continuation (VC)** tasks [README.md:35-36](). This enables the model to produce minutes-long videos without color drifting or quality degradation.

### Unified Task Mapping

The training data is formatted to allow the model to learn different tasks within the same latent space:

```mermaid
graph LR
    subgraph "Task Formatting in Training"
        T2V_TASK["Text-to-Video<br/>(Full Latent Denoising)"]
        I2V_TASK["Image-to-Video<br/>(Condition on 1st Frame)"]
        VC_TASK["Video Continuation<br/>(Condition on N Frames)"]
    end

    subgraph "Model Input Space"
        LATENT["Latent Tensor<br/>(AutoencoderKLWan)"]
        TEXT["Text Embedding<br/>(UMT5EncoderModel)"]
    end

    T2V_TASK --> LATENT
    I2V_TASK --> LATENT
    VC_TASK --> LATENT
    
    LATENT --> DIT["LongCatVideoTransformer3DModel"]
    TEXT --> DIT
```

1.  **VC Native Training**: During pre-training, the model is frequently tasked with predicting subsequent frames given a sequence of "conditioning" frames.
2.  **KV Caching**: The architecture supports efficient continuation during inference via `forward_with_kv_cache` in the `LongCatVideoTransformer3DModel` [longcat_video_dit.py:321-325](), which reuses the keys and values of the conditioning frames.

**Sources**: [README.md:31-36](), [longcat_video_dit.py:321-325]()

---

## Avatar Training (v1.5)

The **LongCat-Video-Avatar-1.5** extension introduces specialized training for audio-driven animation [README.md:49-51]().

### Key Avatar Training Enhancements
*   **Whisper-Large-v3**: Replaced Wav2Vec2 with Whisper for more accurate lip synchronization [README.md:49-50]().
*   **Step Distillation**: The model was accelerated to 8-step inference via distillation techniques [README.md:50-51]().
*   **Physical Rationality**: Training data includes complex real-world conditions to ensure temporal stability and physical realism [README.md:49-50]().

**Sources**: [README.md:49-51]()

---

## Training Strategy for Unified Architecture

LongCat-Video employs a **coarse-to-fine generation strategy** along both the temporal and spatial axes [README.md:37-38](). This is reflected in the multi-stage generation pipeline:

1.  **Base Generation**: Generates the initial video at 480p resolution.
2.  **Step Distillation**: Reduces inference steps (e.g., to 16 steps for base, 8 steps for Avatar v1.5) [README.md:50-51]().
3.  **Super-Resolution Refinement**: Upscales to 720p using Block Sparse Attention for efficiency [README.md:37-38]().

### Model Checkpoints

The results of this training are distributed as specialized weights:

| Component | parameters | Source File |
|-----------|------------|-------------|
| DiT Transformer | 13.6B | `longcat_video_dit.py` |
| VAE | ~300M | `vae/` (AutoencoderKLWan) |
| Text Encoder | ~5B | `text_encoder/` (UMT5) |

**Sources**: [README.md:37-51](), [longcat_video_dit.py:1-50]()

---

## Training Code Availability

**Note**: The open-source repository `LongCat-Video` provides the **inference code** and **pre-trained weights**. The internal training scripts, reward model training pipelines, and the raw human preference datasets used for GRPO are not part of the public release.

Developers can use the provided `LongCatVideoTransformer3DModel` class as a base for their own fine-tuning or RLHF pipelines.

**Sources**: [README.md:1-200]()

---

# Page: Evaluation & Benchmarks

# Evaluation & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- assets/LongCat-Video-Avatar-Tech-Report.pdf

</details>



## Purpose and Scope

This document covers the evaluation methodology, benchmark results, and performance comparisons for LongCat-Video. It presents Mean Opinion Score (MOS) evaluations on internal benchmarks, comparing LongCat-Video against leading proprietary and open-source video generation models. For information about the training methodology that achieved these results, see [Training & RLHF](). For details on the generation modes being evaluated, see [Generation Modes]().

---

## Evaluation Methodology

LongCat-Video is evaluated using **Mean Opinion Score (MOS)** methodology on internal benchmarks. MOS is a subjective evaluation method where human raters assess generated videos on multiple quality dimensions using a discrete rating scale.

### Evaluation Framework

```mermaid
graph TB
    subgraph "Generation Modes Under Evaluation"
        T2V["Text-to-Video<br/>LongCatVideoPipeline.generate_t2v"]
        I2V["Image-to-Video<br/>LongCatVideoPipeline.generate_i2v"]
    end
    
    subgraph "Internal Benchmark Dataset"
        T2V_DATA["T2V Test Prompts"]
        I2V_DATA["I2V Test Images + Prompts"]
    end
    
    subgraph "Video Generation"
        T2V_OUT["Generated T2V Videos<br/>720p, 30fps, 93 frames"]
        I2V_OUT["Generated I2V Videos<br/>720p, 30fps, 93 frames"]
    end
    
    subgraph "MOS Evaluation Metrics"
        T2V_METRICS["Text-Alignment<br/>Visual Quality<br/>Motion Quality<br/>Overall Quality"]
        I2V_METRICS["Image-Alignment<br/>Text-Alignment<br/>Visual Quality<br/>Motion Quality<br/>Overall Quality"]
    end
    
    subgraph "Comparison Models"
        PROP["Proprietary Models<br/>Veo3, PixVerse-V5<br/>Seedance 1.0, Hailuo-02"]
        OPEN["Open Source Models<br/>Wan 2.2-T2V-A14B<br/>Wan 2.2-I2V-A14B"]
        LONGCAT["LongCat-Video<br/>13.6B Dense Parameters"]
    end
    
    T2V_DATA --> T2V
    I2V_DATA --> I2V
    
    T2V --> T2V_OUT
    I2V --> I2V_OUT
    
    T2V_OUT --> T2V_METRICS
    I2V_OUT --> I2V_METRICS
    
    T2V_METRICS --> PROP
    T2V_METRICS --> OPEN
    T2V_METRICS --> LONGCAT
    
    I2V_METRICS --> PROP
    I2V_METRICS --> OPEN
    I2V_METRICS --> LONGCAT
```

**Sources:** [README.md:134-164]()

### Evaluation Metrics

The evaluation employs task-specific metrics to assess different aspects of video quality:

| Metric | Task | Description | Scale |
|--------|------|-------------|-------|
| **Text-Alignment** | T2V, I2V | Semantic consistency between prompt and generated video | 1-5 ↑ |
| **Image-Alignment** | I2V | Fidelity to input image (first frame consistency) | 1-5 ↑ |
| **Visual Quality** | T2V, I2V | Overall visual fidelity, resolution, clarity, artifacts | 1-5 ↑ |
| **Motion Quality** | T2V, I2V | Temporal coherence, motion smoothness, physics realism | 1-5 ↑ |
| **Overall Quality** | T2V, I2V | Holistic assessment of video quality | 1-5 ↑ |

All metrics use a 5-point scale where higher scores indicate better performance (↑ denotes "higher is better").

**Sources:** [README.md:145-148](), [README.md:159-163]()

---

## Text-to-Video Evaluation Results

### Benchmark Comparison

The following table presents MOS evaluation results for Text-to-Video generation on the internal benchmark, comparing LongCat-Video against leading commercial and open-source models:

| **Model** | **Veo3** | **PixVerse-V5** | **Wan 2.2-T2V-A14B** | **LongCat-Video** |
|-----------|----------|-----------------|----------------------|-------------------|
| **Accessibility** | Proprietary | Proprietary | Open Source | **Open Source** |
| **Architecture** | - | - | MoE | **Dense** |
| **# Total Params** | - | - | 28B | **13.6B** |
| **# Activated Params** | - | - | 14B | **13.6B** |
| **Text-Alignment** ↑ | **3.99** | 3.81 | 3.70 | 3.76 |
| **Visual Quality** ↑ | 3.23 | 3.13 | **3.26** | **3.25** |
| **Motion Quality** ↑ | **3.86** | 3.81 | 3.78 | 3.74 |
| **Overall Quality** ↑ | **3.48** | 3.36 | 3.35 | 3.38 |

**Sources:** [README.md:134-149]()

### Performance Analysis

```mermaid
graph LR
    subgraph "LongCat-Video T2V Performance"
        DENSE["Dense Architecture<br/>13.6B Parameters"]
        
        TA["Text-Alignment: 3.76<br/>Competitive with proprietary"]
        VQ["Visual Quality: 3.25<br/>Best among open-source<br/>Comparable to Veo3"]
        MQ["Motion Quality: 3.74<br/>Strong temporal coherence"]
        OQ["Overall Quality: 3.38<br/>2nd overall<br/>Best open-source"]
    end
    
    subgraph "Key Advantages"
        OPEN["Open Source Accessibility"]
        EFF["Parameter Efficiency<br/>13.6B vs 28B (Wan)<br/>13.6B vs unknown (Veo3)"]
        UNIFIED["Unified Architecture<br/>Single model for T2V/I2V/VC"]
    end
    
    DENSE --> TA
    DENSE --> VQ
    DENSE --> MQ
    DENSE --> OQ
    
    DENSE --> OPEN
    DENSE --> EFF
    DENSE --> UNIFIED
```

**Key findings:**

1. **Overall Quality**: LongCat-Video achieves **3.38 overall quality**, making it the **best-performing open-source model** and competitive with proprietary solutions (only 0.10 behind Veo3).

2. **Visual Quality Leadership**: With **3.25 visual quality**, LongCat-Video slightly outperforms its open-source competitor Wan 2.2 (3.26) and is nearly equivalent to Veo3 (3.23), demonstrating high-fidelity rendering capabilities.

3. **Parameter Efficiency**: LongCat-Video uses a **dense 13.6B parameter architecture**, compared to Wan 2.2's 28B total parameters (14B activated via MoE). This represents **better parameter efficiency** with comparable or superior results.

4. **Text-Alignment**: The 3.76 score indicates strong semantic consistency, trailing proprietary models but competitive within the open-source category.

**Sources:** [README.md:134-149]()

---

## Image-to-Video Evaluation Results

### Benchmark Comparison

The following table presents MOS evaluation results for Image-to-Video generation on the internal benchmark:

| **Model** | **Seedance 1.0** | **Hailuo-02** | **Wan 2.2-I2V-A14B** | **LongCat-Video** |
|-----------|------------------|---------------|----------------------|-------------------|
| **Accessibility** | Proprietary | Proprietary | Open Source | **Open Source** |
| **Architecture** | - | - | MoE | **Dense** |
| **# Total Params** | - | - | 28B | **13.6B** |
| **# Activated Params** | - | - | 14B | **13.6B** |
| **Image-Alignment** ↑ | 4.12 | **4.18** | **4.18** | 4.04 |
| **Text-Alignment** ↑ | 3.70 | **3.85** | 3.33 | 3.49 |
| **Visual Quality** ↑ | 3.22 | 3.18 | 3.23 | **3.27** |
| **Motion Quality** ↑ | 3.77 | **3.80** | 3.79 | 3.59 |
| **Overall Quality** ↑ | **3.35** | 3.27 | 3.26 | 3.17 |

**Sources:** [README.md:150-164]()

### Performance Analysis

```mermaid
graph LR
    subgraph "LongCat-Video I2V Performance"
        I2V_ARCH["Dense Architecture<br/>13.6B Parameters<br/>generate_i2v method"]
        
        IA["Image-Alignment: 4.04<br/>Strong first-frame fidelity"]
        TA_I2V["Text-Alignment: 3.49<br/>Better than Wan 2.2"]
        VQ_I2V["Visual Quality: 3.27<br/>Best in category"]
        MQ_I2V["Motion Quality: 3.59<br/>Competitive performance"]
        OQ_I2V["Overall Quality: 3.17<br/>Comparable to others"]
    end
    
    subgraph "I2V Conditioning Strategy"
        FIRST_FRAME["First Frame Conditioning<br/>timestep[0]=0<br/>Fixed input image"]
        VAE_ENC["VAE Encoding<br/>AutoencoderKLWan.encode"]
        DIT_COND["DiT with Image Condition<br/>LongCatVideoTransformer3DModel"]
    end
    
    I2V_ARCH --> IA
    I2V_ARCH --> TA_I2V
    I2V_ARCH --> VQ_I2V
    I2V_ARCH --> MQ_I2V
    I2V_ARCH --> OQ_I2V
    
    I2V_ARCH --> FIRST_FRAME
    FIRST_FRAME --> VAE_ENC
    VAE_ENC --> DIT_COND
```

**Key findings:**

1. **Visual Quality Excellence**: LongCat-Video achieves the **highest visual quality (3.27)** among all evaluated models, including proprietary solutions. This demonstrates the effectiveness of the VAE latent space and DiT architecture for high-fidelity rendering.

2. **Image-Alignment**: With a score of 4.04, LongCat-Video maintains strong first-frame consistency. While slightly behind the leaders (Hailuo-02 and Wan 2.2 at 4.18), the score remains competitive, indicating reliable image conditioning implementation via `timestep[0]=0` strategy.

3. **Text-Alignment**: The 3.49 score outperforms Wan 2.2 (3.33), showing better semantic understanding in the I2V context through the UMT5 text encoder integration.

4. **Motion Quality Trade-off**: Motion quality (3.59) is the relative weakness compared to competitors, suggesting room for improvement in temporal dynamics while prioritizing visual fidelity.

5. **Unified Model Advantage**: LongCat-Video uses a **single model** for both T2V and I2V tasks, while maintaining competitive performance across both domains without task-specific architectures.

**Sources:** [README.md:150-164]()

---

## Model Architecture Comparison

### Dense vs. Mixture-of-Experts (MoE)

```mermaid
graph TB
    subgraph "LongCat-Video: Dense Architecture"
        LC_PARAMS["Total Parameters: 13.6B<br/>Activated Parameters: 13.6B<br/>100% parameter utilization"]
        LC_ARCH["LongCatVideoTransformer3DModel<br/>All parameters active per forward pass"]
        LC_PERF["T2V Overall: 3.38<br/>I2V Overall: 3.17<br/>Visual Quality Leader"]
    end
    
    subgraph "Wan 2.2: MoE Architecture"
        WAN_PARAMS["Total Parameters: 28B<br/>Activated Parameters: 14B<br/>50% parameter utilization"]
        WAN_ARCH["Mixture-of-Experts<br/>Sparse activation"]
        WAN_PERF["T2V Overall: 3.35<br/>I2V Overall: 3.26<br/>Comparable performance"]
    end
    
    subgraph "Proprietary Models"
        PROP_PARAMS["Parameters: Unknown<br/>Architecture: Undisclosed"]
        PROP_PERF["Veo3 T2V: 3.48<br/>Hailuo-02 I2V: 3.27<br/>Seedance 1.0 I2V: 3.35"]
    end
    
    LC_PARAMS --> LC_ARCH
    LC_ARCH --> LC_PERF
    
    WAN_PARAMS --> WAN_ARCH
    WAN_ARCH --> WAN_PERF
    
    PROP_PARAMS --> PROP_PERF
```

**Sources:** [README.md:139-164]()

### Efficiency Analysis

| Aspect | LongCat-Video | Wan 2.2 | Advantage |
|--------|---------------|---------|-----------|
| **Parameter Count** | 13.6B (dense) | 28B total, 14B activated (MoE) | **48.5% fewer total parameters** |
| **Activated Parameters** | 13.6B (100%) | 14B (50% of total) | Similar compute per forward pass |
| **T2V Overall Quality** | 3.38 | 3.35 | **+0.03 with fewer parameters** |
| **I2V Visual Quality** | **3.27** | 3.23 | **Best in category** |
| **Accessibility** | Open Source | Open Source | Both accessible |
| **Architecture Complexity** | Simpler (dense) | More complex (MoE routing) | Easier deployment |

**Key advantages of dense architecture:**

1. **Parameter Efficiency**: LongCat-Video achieves comparable or better results with **48.5% fewer total parameters** than Wan 2.2, despite having similar activated parameter counts (13.6B vs 14B).

2. **Deployment Simplicity**: Dense architectures are simpler to deploy and optimize compared to MoE systems, which require specialized routing mechanisms and memory management.

3. **Unified Performance**: A single dense model handles T2V, I2V, and VC tasks without task-specific expert routing, demonstrating architectural versatility.

**Sources:** [README.md:139-164](), [README.md:23-30]()

---

## Multi-Reward RLHF Training Impact

LongCat-Video's competitive performance is achieved through **Multi-reward Group Relative Policy Optimization (GRPO)**, a reinforcement learning from human feedback approach. This training methodology optimizes the model across multiple quality dimensions simultaneously.

```mermaid
graph TB
    subgraph "GRPO Training System"
        REWARDS["Multiple Reward Models<br/>Text-Alignment Reward<br/>Visual Quality Reward<br/>Motion Quality Reward<br/>Overall Quality Reward"]
        
        GRPO["Multi-reward GRPO<br/>Group Relative Policy Optimization"]
        
        DIT["LongCatVideoTransformer3DModel<br/>13.6B Parameters"]
    end
    
    subgraph "Evaluation Impact"
        BALANCED["Balanced Performance<br/>No single metric overfit"]
        
        T2V_RESULTS["T2V: Strong across all metrics<br/>Overall: 3.38, Visual: 3.25"]
        I2V_RESULTS["I2V: Visual quality leader<br/>Visual: 3.27"]
    end
    
    REWARDS --> GRPO
    GRPO --> DIT
    
    DIT --> BALANCED
    BALANCED --> T2V_RESULTS
    BALANCED --> I2V_RESULTS
```

The multi-reward approach prevents overfitting to any single quality dimension, resulting in:
- Consistent performance across Text-Alignment, Visual Quality, Motion Quality metrics
- Strong visual quality leadership (3.25 T2V, 3.27 I2V)
- Competitive overall quality scores

**Sources:** [README.md:38]()

---

## Benchmark Context and Limitations

### Internal Benchmark Characteristics

The evaluation is conducted on **internal benchmarks** designed to assess video generation capabilities:

- **Text-to-Video**: Test set of text prompts covering diverse scenarios, objects, actions, and styles
- **Image-to-Video**: Test set of images paired with continuation prompts

### Evaluation Notes

1. **MOS Methodology**: Mean Opinion Scores reflect subjective human preferences and may vary across different rater pools and evaluation protocols.

2. **Internal Benchmark**: Results are based on internal test sets. Performance on external benchmarks like VBench, EvalCrafter, or other standardized datasets may differ.

3. **Proprietary Models**: Comparison models Veo3, PixVerse-V5, Seedance 1.0, and Hailuo-02 have undisclosed architectures and parameter counts, making direct architectural comparisons limited.

4. **Task Coverage**: Evaluation focuses on T2V and I2V tasks. Video-Continuation performance is not independently benchmarked in the presented results.

5. **Resolution and Length**: All evaluations are conducted at **720p resolution, 30fps, 93 frames** (approximately 3 seconds). Performance at different resolutions or longer durations may vary.

**Sources:** [README.md:134-164]()

---

## Summary

LongCat-Video demonstrates **competitive performance** with leading video generation models across both Text-to-Video and Image-to-Video tasks:

### Key Achievements

| Metric | Achievement | Significance |
|--------|-------------|--------------|
| **Best Open-Source T2V** | Overall Quality: 3.38 | Outperforms Wan 2.2 (3.35), competitive with proprietary |
| **Visual Quality Leader** | I2V: 3.27, T2V: 3.25 | Highest visual quality across all evaluated models in I2V |
| **Parameter Efficiency** | 13.6B dense | 48.5% fewer parameters than Wan 2.2 with comparable results |
| **Architecture Simplicity** | Dense vs MoE | Simpler deployment and optimization |
| **Unified Model** | Single model for T2V/I2V/VC | No task-specific architectures required |

### Technical Foundation

The evaluation results validate the effectiveness of LongCat-Video's technical design:

- **`LongCatVideoTransformer3DModel`**: Dense 13.6B parameter DiT architecture delivers strong visual quality
- **Multi-reward GRPO training**: Balanced performance across multiple quality dimensions
- **`AutoencoderKLWan`**: Efficient latent space compression enables high-fidelity reconstruction
- **Coarse-to-fine generation**: Efficient inference without sacrificing quality
- **Block Sparse Attention**: Performance optimization maintains quality while reducing compute

These results position LongCat-Video as a **leading open-source video generation model**, offering accessibility, parameter efficiency, and competitive quality against both proprietary and open-source alternatives.

**Sources:** [README.md:23-31](), [README.md:134-164]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/LongCat-Video-Avatar-1.5-Tech-Report.pdf
- longcat_video/context_parallel/context_parallel_util.py
- longcat_video/modules/attention.py
- longcat_video/modules/avatar/attention.py
- longcat_video/modules/lora_utils.py
- longcat_video/modules/quantization.py
- longcat_video/pipeline_longcat_video.py

</details>



This glossary defines technical terms, domain-specific jargon, and core architectural concepts used throughout the LongCat-Video codebase. It is intended to help onboarding engineers navigate the system's logic and implementation.

## Domain Concepts & Jargon

| Term | Definition | Code Reference |
|:---|:---|:---|
| **T2V** | Text-to-Video generation. | [longcat_video/pipeline_longcat_video.py:61]() |
| **I2V** | Image-to-Video generation, where an initial frame conditions the video. | [longcat_video/pipeline_longcat_video.py:32]() |
| **VC** | Video Continuation. Generating subsequent frames based on a prompt and a prefix of existing video frames. | [longcat_video/pipeline_longcat_video.py:32]() |
| **DiT** | Diffusion Transformer. The backbone architecture (3D Transformer) used for the denoising process. | [longcat_video/modules/longcat_video_dit.py:17]() |
| **CFG** | Classifier-Free Guidance. A technique to improve prompt adherence by mixing conditional and unconditional outputs. | [longcat_video/pipeline_longcat_video.py:168-181]() |
| **BSA** | Block Sparse Attention. An optimization for high-resolution video that restricts attention to local blocks to save memory/compute. | [longcat_video/modules/attention.py:22]() |
| **CP** | Context Parallelism. A distributed computing strategy to split long sequences (frames/pixels) across multiple GPUs. | [longcat_video/context_parallel/context_parallel_util.py:13]() |
| **RoPE 3D** | 3D Rotary Positional Embedding. Extends 1D/2D RoPE to handle temporal, height, and width dimensions in video latents. | [longcat_video/modules/attention.py:44-47]() |

**Sources:** [README.md:31-40](), [longcat_video/pipeline_longcat_video.py:59-80](), [longcat_video/modules/attention.py:14-48]()

---

## Core System Entities

The following diagram maps high-level system components to their specific implementation classes and files.

### Component Mapping: Natural Language to Code Space

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Text Encoder"]
        B["Video VAE"]
        C["Denoising Backbone"]
        D["Step Scheduler"]
        E["Distributed Logic"]
    end

    subgraph "Code Entity Space"
        A1["UMT5EncoderModel"]
        B1["AutoencoderKLWan"]
        C1["LongCatVideoTransformer3DModel"]
        D1["FlowMatchEulerDiscreteScheduler"]
        E1["init_context_parallel"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
    style E1 stroke-dasharray: 5 5
```
**Sources:** [longcat_video/pipeline_longcat_video.py:13-18](), [longcat_video/context_parallel/context_parallel_util.py:13]()

---

## Technical Definitions

### 1. Attention Backends
The system supports multiple pluggable attention implementations to optimize for different hardware and sequence lengths.
*   **FlashAttention-2/3**: High-speed kernels for standard attention.
*   **xFormers**: Memory-efficient attention backend.
*   **BSA (Block Sparse Attention)**: Enabled via `enable_bsa` [longcat_video/modules/attention.py:35](). It uses `flash_attn_bsa_3d` to process high-resolution latents [longcat_video/modules/attention.py:58-67]().

### 2. Context Parallelism (CP)
A strategy for distributing the spatial or temporal dimensions of a video across GPUs.
*   **`cp_size`**: The number of GPUs participating in context parallelism [longcat_video/context_parallel/context_parallel_util.py:9]().
*   **`cp_split_hw`**: A list (e.g., `[2, 2]`) defining how to split the height and width dimensions across the CP group [longcat_video/modules/attention.py:24]().
*   **`ulysses_wrapper`**: A decorator used to handle the splitting and gathering of sequences during the attention forward pass [longcat_video/modules/attention.py:49]().

### 3. Quantization
To reduce VRAM usage, the system implements weight-only INT8 quantization.
*   **`QuantizedLinear`**: Replaces standard `nn.Linear` layers. It stores weights as `weight_int8` and dequantizes them on-the-fly using `weight_scale` [longcat_video/modules/quantization.py:12-31]().
*   **`load_quantized_dit`**: Orchestrates loading these INT8 weights from sharded safetensors [longcat_video/modules/quantization.py:158-190]().

### 4. LoRA (Low-Rank Adaptation)
The system supports LoRA for fine-tuning or distillation (e.g., 8-step inference).
*   **`LoRAModule`**: Wraps a target layer (Linear or QuantizedLinear) with `lora_down` and `lora_up` paths [longcat_video/modules/lora_utils.py:27-59]().
*   **`n_seperate`**: Allows splitting the LoRA update across multiple parallel blocks, often used for multi-head attention projections [longcat_video/modules/lora_utils.py:53-55]().

---

## Data Flow: Inference Pipeline

This diagram illustrates the flow of data through the primary code entities during a generation task.

### Inference Data Flow: Code Space Entities

```mermaid
sequenceDiagram
    participant P as "LongCatVideoPipeline"
    participant T as "UMT5EncoderModel"
    participant S as "FlowMatchEulerDiscreteScheduler"
    participant D as "LongCatVideoTransformer3DModel"
    participant V as "AutoencoderKLWan"

    P->>T: encode_prompt(prompt)
    T-->>P: prompt_embeds [B, 1, S, D]
    
    loop Denoising Loop
        P->>S: scale_model_input(latents, t)
        P->>D: forward(latents, t, prompt_embeds)
        D->>D: _process_attn (Attention blocks)
        D-->>P: model_output (noise prediction)
        P->>S: step(model_output, t, latents)
        S-->>P: latents (denoised)
    end

    P->>V: decode(latents)
    V-->>P: video_frames (pixel space)
```
**Sources:** [longcat_video/pipeline_longcat_video.py:68-125](), [longcat_video/modules/attention.py:107-147](), [longcat_video/modules/longcat_video_dit.py:17]()

---

## Key Class/Function Reference

| Code Symbol | Role | Location |
|:---|:---|:---|
| `LongCatVideoPipeline` | Main orchestration class for T2V, I2V, and VC. | [longcat_video/pipeline_longcat_video.py:59]() |
| `Attention` | Implements 3D RoPE and various attention backends. | [longcat_video/modules/attention.py:14]() |
| `RotaryPositionalEmbedding` | Calculates 3D RoPE for (T, H, W) latents. | [longcat_video/modules/attention.py:44]() |
| `QuantizedLinear` | Handles INT8 per-channel symmetric quantization. | [longcat_video/modules/quantization.py:12]() |
| `init_context_parallel` | Initializes the 2D device mesh (DP x CP). | [longcat_video/context_parallel/context_parallel_util.py:13]() |
| `ulysses_wrapper` | Manages sequence all-to-all for distributed attention. | [longcat_video/modules/attention.py:49]() |

**Sources:** [longcat_video/pipeline_longcat_video.py](), [longcat_video/modules/attention.py](), [longcat_video/modules/quantization.py](), [longcat_video/context_parallel/context_parallel_util.py]()