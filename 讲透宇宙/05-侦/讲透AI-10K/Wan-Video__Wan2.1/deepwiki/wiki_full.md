# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Wan2.1 video generation system, covering its architecture, model variants, core components, and supported tasks. Wan2.1 is a unified video foundation model that supports Text-to-Video (T2V), Image-to-Video (I2V), First-Last-Frame-to-Video (FLF2V), Video Creation and Editing (VACE), and Text-to-Image (T2I) generation tasks.

For detailed installation instructions, see [Installation](#1.1). For quick start examples, see [Quickstart](#1.2). For specific interface usage, see [User Interfaces](#5). For distributed computing setup, see [Distributed Processing](#8.1).

## System Architecture

Wan2.1 is built on a diffusion transformer architecture with the following key components:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["generate.py"]
        GRADIO["Gradio Web UIs"]
        DIFFUSERS["Diffusers Pipeline"]
        COMFYUI["ComfyUI Integration"]
    end
    
    subgraph "Core Generation Tasks"
        T2V["WanT2V"]
        I2V["WanI2V"] 
        FLF2V["WanFLF2V"]
        VACE["WanVace"]
        T2I["Text-to-Image"]
    end
    
    subgraph "Model Components"
        WANMODEL["WanModel (DiT)"]
        WANVAE["WanVAE"]
        T5["T5EncoderModel"]
        CLIP["CLIPModel"]
    end
    
    subgraph "Distributed Computing"
        FSDP["FSDP Sharding"]
        USP["USP Parallelism"]
        XFUSER["xFuser Integration"]
    end
    
    CLI --> T2V
    CLI --> I2V
    CLI --> FLF2V
    CLI --> VACE
    CLI --> T2I
    
    GRADIO --> T2V
    GRADIO --> I2V
    GRADIO --> FLF2V
    GRADIO --> VACE
    GRADIO --> T2I
    
    T2V --> WANMODEL
    T2V --> WANVAE
    T2V --> T5
    
    I2V --> WANMODEL
    I2V --> WANVAE
    I2V --> T5
    I2V --> CLIP
    
    FLF2V --> WANMODEL
    FLF2V --> WANVAE
    FLF2V --> T5
    FLF2V --> CLIP
    
    VACE --> WANMODEL
    VACE --> WANVAE
    VACE --> T5
    
    T2I --> WANMODEL
    T2I --> WANVAE
    T2I --> T5
    
    WANMODEL --> FSDP
    WANMODEL --> USP
    WANMODEL --> XFUSER
```

**System Architecture Overview**

Sources: [README.md:1-668]()

## Model Variants and Capabilities

Wan2.1 offers multiple model variants optimized for different use cases and hardware requirements:

| Model Variant | Parameters | Supported Resolutions | Tasks | GPU Memory |
|---------------|------------|----------------------|-------|------------|
| Wan2.1-T2V-14B | 14B | 480P, 720P | Text-to-Video | ~40GB |
| Wan2.1-T2V-1.3B | 1.3B | 480P | Text-to-Video | ~8.19GB |
| Wan2.1-I2V-14B-720P | 14B | 720P | Image-to-Video | ~40GB |
| Wan2.1-I2V-14B-480P | 14B | 480P | Image-to-Video | ~40GB |
| Wan2.1-FLF2V-14B-720P | 14B | 720P | First-Last-Frame-to-Video | ~40GB |
| Wan2.1-VACE-14B | 14B | 480P, 720P | Video Creation & Editing | ~40GB |
| Wan2.1-VACE-1.3B | 1.3B | 480P | Video Creation & Editing | ~8.19GB |

```mermaid
graph TB
    subgraph "Model Size Categories"
        SMALLMODELS["1.3B Models<br/>Consumer GPU Compatible"]
        LARGEMODELS["14B Models<br/>High-End GPU Required"]
    end
    
    subgraph "Task Categories"
        T2V_TASK["t2v-14B<br/>t2v-1.3B"]
        I2V_TASK["i2v-14B"]
        FLF2V_TASK["flf2v-14B"]
        VACE_TASK["vace-14B<br/>vace-1.3B"]
        T2I_TASK["t2i-14B"]
    end
    
    subgraph "Resolution Support"
        RES_480P["480P<br/>832x480"]
        RES_720P["720P<br/>1280x720"]
    end
    
    SMALLMODELS --> T2V_TASK
    SMALLMODELS --> VACE_TASK
    LARGEMODELS --> T2V_TASK
    LARGEMODELS --> I2V_TASK
    LARGEMODELS --> FLF2V_TASK
    LARGEMODELS --> VACE_TASK
    LARGEMODELS --> T2I_TASK
    
    T2V_TASK --> RES_480P
    T2V_TASK --> RES_720P
    I2V_TASK --> RES_480P
    I2V_TASK --> RES_720P
    FLF2V_TASK --> RES_720P
    VACE_TASK --> RES_480P
    VACE_TASK --> RES_720P
    T2I_TASK --> RES_480P
    T2I_TASK --> RES_720P
```

**Model Variants and Task Support**

Sources: [README.md:98-107](), [README.md:126-154](), [README.md:272-299](), [README.md:398-419](), [README.md:468-496]()

## Core Components

### WanModel (Diffusion Transformer)
The core diffusion transformer architecture with the following specifications:

| Component | 1.3B Model | 14B Model |
|-----------|------------|-----------|
| Dimension | 1536 | 5120 |
| Input/Output Dimension | 16 | 16 |
| Feedforward Dimension | 8960 | 13824 |
| Frequency Dimension | 256 | 256 |
| Number of Heads | 12 | 40 |
| Number of Layers | 30 | 40 |

### WanVAE (Video Variational Autoencoder)
A 3D causal VAE designed specifically for video generation that can encode and decode unlimited-length 1080P videos while preserving temporal information.

### Text and Vision Encoders
- **T5EncoderModel**: Multilingual text encoding using T5 architecture
- **CLIPModel**: Vision encoding for image-to-video and frame-to-video tasks

```mermaid
graph TB
    subgraph "WanModel Architecture"
        TRANSFORMER["Transformer Blocks<br/>(30 layers for 1.3B, 40 for 14B)"]
        CROSSATTN["Cross-Attention Layers"]
        TIMEEMB["Time Embedding MLP<br/>(Linear + SiLU)"]
        MODULATION["Modulation Parameters<br/>(6 parameters per block)"]
    end
    
    subgraph "Input Processing"
        TEXTINPUT["Text Input"]
        VISUALINPUT["Visual Input"]
        NOISEINPUT["Noise Input"]
        TIMEINPUT["Time Input"]
    end
    
    subgraph "Encoders"
        T5ENC["T5EncoderModel"]
        CLIPENC["CLIPModel"]
        VAEENC["WanVAE Encoder"]
    end
    
    subgraph "Output Processing"
        VAEDEC["WanVAE Decoder"]
        VIDEOOUT["Video Output"]
    end
    
    TEXTINPUT --> T5ENC
    VISUALINPUT --> CLIPENC
    VISUALINPUT --> VAEENC
    TIMEINPUT --> TIMEEMB
    NOISEINPUT --> TRANSFORMER
    
    T5ENC --> CROSSATTN
    CLIPENC --> CROSSATTN
    VAEENC --> TRANSFORMER
    TIMEEMB --> MODULATION
    MODULATION --> TRANSFORMER
    CROSSATTN --> TRANSFORMER
    
    TRANSFORMER --> VAEDEC
    VAEDEC --> VIDEOOUT
```

**Core Model Components and Data Flow**

Sources: [README.md:615-628](), [README.md:606-607]()

## Task-Specific Implementations

### Generate.py Command Line Interface
The primary CLI interface supporting all generation tasks through the `generate.py` script:

```python
# Example task specifications
--task t2v-14B      # Text-to-Video with 14B model
--task i2v-14B      # Image-to-Video with 14B model  
--task flf2v-14B    # First-Last-Frame-to-Video with 14B model
--task vace-14B     # Video Creation & Editing with 14B model
--task t2i-14B      # Text-to-Image with 14B model
```

### Gradio Web Interfaces
Dedicated web interfaces for each task:

- `gradio/t2v_14B_singleGPU.py` - Text-to-Video interface
- `gradio/i2v_14B_singleGPU.py` - Image-to-Video interface  
- `gradio/flf2v_14B_singleGPU.py` - First-Last-Frame-to-Video interface
- `gradio/vace.py` - Video Creation & Editing interface
- `gradio/t2i_14B_singleGPU.py` - Text-to-Image interface

```mermaid
graph TB
    subgraph "CLI Interface"
        GENERATE["generate.py"]
        TASKARGS["--task argument"]
        SIZEARGS["--size argument"]
        CKPTARGS["--ckpt_dir argument"]
    end
    
    subgraph "Task Routing"
        T2V_ROUTE["t2v-14B<br/>t2v-1.3B"]
        I2V_ROUTE["i2v-14B"]
        FLF2V_ROUTE["flf2v-14B"]
        VACE_ROUTE["vace-14B<br/>vace-1.3B"]
        T2I_ROUTE["t2i-14B"]
    end
    
    subgraph "Gradio Interfaces"
        T2V_GRADIO["t2v_14B_singleGPU.py"]
        I2V_GRADIO["i2v_14B_singleGPU.py"]
        FLF2V_GRADIO["flf2v_14B_singleGPU.py"]
        VACE_GRADIO["vace.py"]
        T2I_GRADIO["t2i_14B_singleGPU.py"]
    end
    
    subgraph "External Integrations"
        DIFFUSERS_INT["WanPipeline<br/>WanImageToVideoPipeline"]
        COMFYUI_INT["ComfyUI Nodes"]
    end
    
    GENERATE --> TASKARGS
    TASKARGS --> T2V_ROUTE
    TASKARGS --> I2V_ROUTE
    TASKARGS --> FLF2V_ROUTE
    TASKARGS --> VACE_ROUTE
    TASKARGS --> T2I_ROUTE
    
    T2V_ROUTE --> T2V_GRADIO
    I2V_ROUTE --> I2V_GRADIO
    FLF2V_ROUTE --> FLF2V_GRADIO
    VACE_ROUTE --> VACE_GRADIO
    T2I_ROUTE --> T2I_GRADIO
    
    T2V_ROUTE --> DIFFUSERS_INT
    I2V_ROUTE --> DIFFUSERS_INT
    T2V_ROUTE --> COMFYUI_INT
    I2V_ROUTE --> COMFYUI_INT
```

**Interface Architecture and Task Routing**

Sources: [README.md:124-173](), [README.md:257-266](), [README.md:381-393](), [README.md:455-461](), [README.md:520-529]()

## Distributed Computing Support

Wan2.1 supports distributed inference across multiple GPUs using:

### FSDP (Fully Sharded Data Parallel)
- Parameter sharding for both WanModel and T5EncoderModel
- Enabled with `--dit_fsdp` and `--t5_fsdp` flags

### USP (Unified Sequence Parallelism) via xDiT
- **Ulysses Strategy**: Attention head parallelism with `--ulysses_size`
- **Ring Strategy**: Sequence length parallelism with `--ring_size`

### Memory Optimization
- Model offloading with `--offload_model True`
- T5 CPU offloading with `--t5_cpu`

```mermaid
graph TB
    subgraph "Single GPU Deployment"
        SINGLE_GPU["Single GPU<br/>--offload_model True<br/>--t5_cpu"]
        CONSUMER_GPU["Consumer GPU<br/>RTX 4090<br/>8.19GB VRAM"]
    end
    
    subgraph "Multi-GPU Deployment"
        TORCHRUN["torchrun<br/>--nproc_per_node=8"]
        FSDP_CONFIG["FSDP Configuration<br/>--dit_fsdp<br/>--t5_fsdp"]
        USP_CONFIG["USP Configuration<br/>--ulysses_size<br/>--ring_size"]
    end
    
    subgraph "Parallelism Strategies"
        ULYSSES["Ulysses Strategy<br/>Attention Head Parallelism<br/>num_heads % ulysses_size == 0"]
        RING["Ring Strategy<br/>Sequence Parallelism<br/>seq_length % ring_size == 0"]
        XFUSER["xFuser Integration<br/>pip install xfuser>=0.4.1"]
    end
    
    subgraph "Performance Optimization"
        TEACACHE["TeaCache<br/>2x Speed Acceleration"]
        FLASH_ATTN["Flash Attention<br/>Memory Efficiency"]
    end
    
    SINGLE_GPU --> CONSUMER_GPU
    TORCHRUN --> FSDP_CONFIG
    TORCHRUN --> USP_CONFIG
    USP_CONFIG --> ULYSSES
    USP_CONFIG --> RING
    USP_CONFIG --> XFUSER
    
    ULYSSES --> TEACACHE
    RING --> TEACACHE
    XFUSER --> FLASH_ATTN
```

**Distributed Computing Architecture**

Sources: [README.md:176-194](), [README.md:312-317](), [README.md:432-437](), [README.md:514-518](), [README.md:542-546]()

## Prompt Extension System

Wan2.1 includes a sophisticated prompt extension system to enhance generation quality:

### DashScope API Integration
- Uses `qwen-plus` for text-to-video tasks
- Uses `qwen-vl-max` for image-to-video tasks
- Configured via `DASH_API_KEY` environment variable

### Local Qwen Models
- `Qwen/Qwen2.5-14B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`, `Qwen/Qwen2.5-3B-Instruct` for text tasks
- `Qwen/Qwen2.5-VL-7B-Instruct`, `Qwen/Qwen2.5-VL-3B-Instruct` for vision tasks

```bash
# DashScope API usage
DASH_API_KEY=your_key python generate.py --use_prompt_extend --prompt_extend_method 'dashscope'

# Local Qwen usage  
python generate.py --use_prompt_extend --prompt_extend_method 'local_qwen'
```

Sources: [README.md:197-221](), [README.md:322-333](), [README.md:442-452]()

## Integration Ecosystem

### Diffusers Integration
- `WanPipeline` for Text-to-Video
- `WanImageToVideoPipeline` for Image-to-Video
- `AutoencoderKLWan` for VAE components
- `UniPCMultistepScheduler` for sampling

### ComfyUI Integration
Native support for ComfyUI nodes enabling drag-and-drop video generation workflows.

### Community Extensions
- **AniCrafter**: Human-centric animation with 3DGS Avatars
- **HyperMotion**: Complex human body motion generation
- **MagicTryOn**: Video virtual try-on framework
- **ATI**: Trajectory-based motion control
- **Phantom**: Multi-subject video generation
- **UniAnimate-DiT**: Human image animation
- **CFG-Zero**: CFG enhancement
- **TeaCache**: 2x speed acceleration
- **DiffSynth-Studio**: Video-to-video, quantization, LoRA training

Sources: [README.md:33-47](), [README.md:223-254](), [README.md:335-378]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed instructions for installing Wan2.1 and all its dependencies. It covers different installation methods, system requirements, and solutions for common installation issues. For information on how to use the system after installation, see [Quickstart](#1.2).

## System Requirements

Before installing Wan2.1, ensure your system meets the following requirements:

| Component | Minimum Requirements | Recommended |
|-----------|----------------------|-------------|
| Python    | 3.10 or higher       | 3.10        |
| PyTorch   | 2.4.0 or higher      | 2.4.0+      |
| GPU       | NVIDIA GPU with CUDA | NVIDIA RTX 4090 or A100 |
| RAM       | 16 GB                | 32 GB+      |
| Storage   | 50 GB free space     | 100 GB+     |

### Memory Requirements by Model

| Model      | Resolution | Single GPU Memory | Offloaded Memory | Multi-GPU (8x) |
|------------|------------|-------------------|------------------|----------------|
| T2V-1.3B   | 480P       | 8.19+ GB          | ~6 GB            | ~2 GB per GPU  |
| T2V-14B    | 480P/720P  | 40+ GB            | ~22 GB           | ~6 GB per GPU  |
| I2V-14B    | 480P/720P  | 40+ GB            | ~24 GB           | ~6 GB per GPU  |
| FLF2V-14B  | 720P       | 40+ GB            | ~24 GB           | ~6 GB per GPU  |

Sources: [README.md:15-21]()

## Basic Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Wan-Video/Wan2.1.git
cd Wan2.1
```

### 2. Install Dependencies

```bash
# Ensure torch >= 2.4.0 is installed
pip install -r requirements.txt
```

Sources: [README.md:68-80]()

## Installation Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Model Weights"]
    C --> D["Verify Installation"]
    
    subgraph "Installation Methods"
        B1["Basic Pip Installation"]
        B2["Dev Installation"]
        B3["Poetry Installation"]
    end
    
    B --> B1
    B --> B2
    B --> B3
```

Sources: [README.md:68-80](), [INSTALL.md:3-18]()

## Alternative Installation Methods

### Using pip with Setup Tools

You can install Wan2.1 using the Python package installer:

```bash
# Basic installation
pip install .

# Development installation (includes dev tools)
pip install .[dev]
```

This method uses the configuration in `pyproject.toml` to manage dependencies.

Sources: [INSTALL.md:3-8](), [pyproject.toml:15-42]()

### Using Poetry

For a more controlled environment, you can use Poetry:

1. Ensure [Poetry](https://python-poetry.org/docs/#installation) is installed
2. Run the following command:

```bash
poetry install
```

This will create a virtual environment and install all dependencies specified in the pyproject.toml file.

Sources: [INSTALL.md:10-18]()

## Component Architecture

```mermaid
graph TD
    subgraph "Runtime Dependencies"
        torch["PyTorch >=2.4.0"] --> torchvision["torchvision >=0.19.0"]
        torch --> flash_attn["flash_attn"]
        torch --> accelerate["accelerate >=1.1.1"]
        
        transformers["transformers >=4.49.0"] --> tokenizers["tokenizers >=0.20.3"]
        
        diffusers["diffusers >=0.31.0"] --> transformers
        
        IO["Image/Video Processing"]
        IO --> opencv["opencv-python >=4.9.0.80"]
        IO --> imageio["imageio"]
        IO --> imageio_ffmpeg["imageio-ffmpeg"]
        
        UI["User Interface"]
        UI --> gradio["gradio >=5.0.0"]
        
        Utilities["Utilities"]
        Utilities --> tqdm["tqdm"]
        Utilities --> numpy["numpy >=1.23.5,<2"]
        Utilities --> easydict["easydict"]
        Utilities --> ftfy["ftfy"]
        
        API["External APIs"]
        API --> dashscope["dashscope"]
    end
    
    subgraph "Wan2.1 Components"
        WanLibrary["wan Package"]
        
        Models["Model Variants"]
        Models --> T2V["Text-to-Video (T2V)"]
        Models --> I2V["Image-to-Video (I2V)"]
        Models --> FLF2V["First-Last-Frame-to-Video (FLF2V)"]
        Models --> T2I["Text-to-Image (T2I)"]
        
        WanLibrary --> Models
    end
```

Sources: [pyproject.toml:15-32]()

## Handling Common Installation Issues

### Flash Attention Installation

The `flash-attn` package may encounter build issues during installation. Here are solutions:

#### Using No-Build-Isolation (Recommended)

```bash
# If using pip
pip install --upgrade pip setuptools wheel
pip install flash-attn --no-build-isolation

# If using poetry
poetry run pip install --upgrade pip setuptools wheel
poetry run pip install flash-attn --no-build-isolation
poetry install
```

#### Alternative: Install from Git Repository

```bash
# If using pip
pip install git+https://github.com/Dao-AILab/flash-attention.git

# If using poetry
poetry run pip install git+https://github.com/Dao-AILab/flash-attention.git
```

Sources: [INSTALL.md:20-34]()

## Model Download

After installing the dependencies, you need to download the model weights for the specific tasks you want to run.

| Model       | Download Method | Command |
|-------------|----------------|---------|
| T2V-14B     | Hugging Face   | `huggingface-cli download Wan-AI/Wan2.1-T2V-14B --local-dir ./Wan2.1-T2V-14B` |
| T2V-1.3B    | Hugging Face   | `huggingface-cli download Wan-AI/Wan2.1-T2V-1.3B --local-dir ./Wan2.1-T2V-1.3B` |
| I2V-14B-720P| Hugging Face   | `huggingface-cli download Wan-AI/Wan2.1-I2V-14B-720P --local-dir ./Wan2.1-I2V-14B-720P` |
| I2V-14B-480P| Hugging Face   | `huggingface-cli download Wan-AI/Wan2.1-I2V-14B-480P --local-dir ./Wan2.1-I2V-14B-480P` |
| FLF2V-14B   | Hugging Face   | `huggingface-cli download Wan-AI/Wan2.1-FLF2V-14B-720P --local-dir ./Wan2.1-FLF2V-14B-720P` |

You can also download from ModelScope:

```bash
pip install modelscope
modelscope download Wan-AI/Wan2.1-T2V-14B --local_dir ./Wan2.1-T2V-14B
```

Sources: [README.md:84-108]()

## Model and Task Support Matrix

```mermaid
flowchart LR
    subgraph "Model Variants"
        T2V_14B["T2V-14B"]
        T2V_1_3B["T2V-1.3B"]
        I2V_14B_720P["I2V-14B-720P"]
        I2V_14B_480P["I2V-14B-480P"]
        FLF2V_14B["FLF2V-14B-720P"]
    end
    
    subgraph "Resolution Support"
        R480P["480P"]
        R720P["720P"]
    end
    
    T2V_14B --- R480P
    T2V_14B --- R720P
    T2V_1_3B --- R480P
    I2V_14B_720P --- R720P
    I2V_14B_480P --- R480P
    FLF2V_14B --- R720P
```

Sources: [README.md:110-139]()

## Verification of Installation

To verify that your installation is working properly, run a simple generation task:

### Text-to-Video Generation Test

```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --prompt "A cat walking on the beach"
```

If the command runs successfully and generates a video output, your installation is correct.

### Memory Optimization Options

If you encounter out-of-memory errors, try these options:

```bash
# For single GPU with limited memory
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --offload_model True --t5_cpu --prompt "A cat walking on the beach"
```

### Multi-GPU Distributed Inference

For larger models or faster inference with multiple GPUs:

```bash
pip install "xfuser>=0.4.1"
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --ulysses_size 8 --prompt "A cat walking on the beach"
```

Sources: [README.md:143-179](), [INSTALL.md:38-44]()

## Optional Components

### Installing DashScope for Prompt Extension

If you plan to use the DashScope API for prompt extension:

1. Apply for a `dashscope.api_key` ([EN](https://www.alibabacloud.com/help/en/model-studio/getting-started/first-api-call-to-qwen) | [CN](https://help.aliyun.com/zh/model-studio/getting-started/first-api-call-to-qwen))
2. Set the environment variable:

```bash
# For domestic Chinese users
export DASH_API_KEY=your_key

# For international users
export DASH_API_KEY=your_key
export DASH_API_URL='https://dashscope-intl.aliyuncs.com/api/v1'
```

Sources: [README.md:183-193]()

### Installing Local Prompt Extension Models

For local prompt extension without using the DashScope API:

```bash
# For text-to-video tasks, install a text model:
pip install git+https://huggingface.co/Qwen/Qwen2.5-7B-Instruct

# For image-to-video or first-last-frame-to-video tasks, install a vision-language model:
pip install git+https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct
```

Sources: [README.md:195-205]()

## Installation Dependency Tree

```mermaid
graph TD
    A["Wan2.1 Installation"] --> B["Core Dependencies"]
    A --> C["Model Weights"]
    A --> D["Optional Components"]
    
    B --> B1["PyTorch Ecosystem"]
    B1 --> B11["torch >=2.4.0"]
    B1 --> B12["torchvision >=0.19.0"]
    B1 --> B13["accelerate >=1.1.1"]
    
    B --> B2["Diffusion Model Stack"]
    B2 --> B21["diffusers >=0.31.0"]
    B2 --> B22["transformers >=4.49.0"]
    B2 --> B23["tokenizers >=0.20.3"]
    
    B --> B3["Media Processing"]
    B3 --> B31["opencv-python >=4.9.0.80"]
    B3 --> B32["imageio"]
    B3 --> B33["imageio-ffmpeg"]
    
    B --> B4["Performance Optimizations"]
    B4 --> B41["flash_attn"]
    
    C --> C1["T2V Models"]
    C1 --> C11["T2V-14B"]
    C1 --> C12["T2V-1.3B"]
    
    C --> C2["I2V Models"]
    C2 --> C21["I2V-14B-720P"]
    C2 --> C22["I2V-14B-480P"]
    
    C --> C3["FLF2V Models"]
    C3 --> C31["FLF2V-14B"]
    
    D --> D1["Prompt Extension"]
    D1 --> D11["DashScope API"]
    D1 --> D12["Local Qwen Models"]
    
    D --> D2["User Interfaces"]
    D2 --> D21["gradio >=5.0.0"]
    
    D --> D3["Distributed Training"]
    D3 --> D31["xfuser >=0.4.1"]
```

Sources: [pyproject.toml:15-32](), [README.md:84-108]()

---

# Page: Quickstart

# Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



This page provides a quick introduction to using Wan2.1 for video and image generation. It covers the essential steps to get started with the system after installation, including model downloading, basic CLI usage, and running your first generation tasks.

For detailed installation instructions, see [Installation](#1.1). For comprehensive CLI documentation, see [Command Line Interface](#3). For web interfaces, see [Gradio Web Interfaces](#5.1).

## Quick Start Workflow

The basic workflow for using Wan2.1 involves three main steps: downloading models, choosing a task, and running generation.

```mermaid
graph TB
    subgraph "User Input"
        PROMPT["Text Prompt"]
        IMAGE["Input Image"]
        FRAMES["First/Last Frames"]
        VACE_INPUTS["Video/Mask/Reference Images"]
    end
    
    subgraph "Model Selection"
        T2V_14B["T2V-14B Model"]
        T2V_1_3B["T2V-1.3B Model"]
        I2V_14B["I2V-14B Model"]
        FLF2V_14B["FLF2V-14B Model"]
        VACE_14B["VACE-14B Model"]
        VACE_1_3B["VACE-1.3B Model"]
    end
    
    subgraph "CLI Interface"
        GENERATE_PY["generate.py"]
        TASK_PARAM["--task parameter"]
        SIZE_PARAM["--size parameter"]
        CKPT_DIR["--ckpt_dir parameter"]
    end
    
    subgraph "Generation Pipeline"
        WAN_T2V["WanT2V class"]
        WAN_I2V["WanI2V class"]
        WAN_FLF2V["WanFLF2V class"]
        WAN_VACE["WanVace class"]
    end
    
    subgraph "Output"
        VIDEO_OUTPUT["Generated Video (.mp4)"]
        IMAGE_OUTPUT["Generated Image (.png)"]
    end
    
    PROMPT --> GENERATE_PY
    IMAGE --> GENERATE_PY
    FRAMES --> GENERATE_PY
    VACE_INPUTS --> GENERATE_PY
    
    T2V_14B --> TASK_PARAM
    T2V_1_3B --> TASK_PARAM
    I2V_14B --> TASK_PARAM
    FLF2V_14B --> TASK_PARAM
    VACE_14B --> TASK_PARAM
    VACE_1_3B --> TASK_PARAM
    
    GENERATE_PY --> WAN_T2V
    GENERATE_PY --> WAN_I2V
    GENERATE_PY --> WAN_FLF2V
    GENERATE_PY --> WAN_VACE
    
    WAN_T2V --> VIDEO_OUTPUT
    WAN_T2V --> IMAGE_OUTPUT
    WAN_I2V --> VIDEO_OUTPUT
    WAN_FLF2V --> VIDEO_OUTPUT
    WAN_VACE --> VIDEO_OUTPUT
```

Sources: [generate.py:1-588](), [README.md:80-123]()

## Core Generation Tasks

Wan2.1 supports six main generation tasks, each handled by specific pipeline classes and CLI task identifiers:

| Task | CLI Identifier | Pipeline Class | Input Requirements | Output |
|------|---------------|----------------|-------------------|---------|
| Text-to-Video (14B) | `t2v-14B` | `WanT2V` | Text prompt | Video |
| Text-to-Video (1.3B) | `t2v-1.3B` | `WanT2V` | Text prompt | Video |
| Image-to-Video | `i2v-14B` | `WanI2V` | Text prompt + Image | Video |
| First-Last-Frame-to-Video | `flf2v-14B` | `WanFLF2V` | Text prompt + First/Last frames | Video |
| Video Creation and Editing | `vace-1.3B`, `vace-14B` | `WanVace` | Text prompt + Optional video/mask/references | Video |
| Text-to-Image | `t2i-14B` | `WanT2V` | Text prompt | Image |

Sources: [generate.py:23-61](), [generate.py:333-556]()

## Model Download

Before running any generation task, you must download the appropriate model checkpoints:

```bash
# Download using Hugging Face CLI
pip install "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.1-T2V-14B --local-dir ./Wan2.1-T2V-14B

# Download using ModelScope CLI
pip install modelscope
modelscope download Wan-AI/Wan2.1-T2V-14B --local_dir ./Wan2.1-T2V-14B
```

Sources: [README.md:113-123]()

## Basic CLI Usage

The primary interface for Wan2.1 is the `generate.py` script. The minimal command structure is:

```bash
python generate.py --task <task_name> --size <resolution> --ckpt_dir <model_path> --prompt "<your_prompt>"
```

### Essential Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `--task` | Generation task type | `t2v-14B`, `i2v-14B`, `flf2v-14B`, `vace-14B` |
| `--size` | Output resolution | `1280*720`, `832*480`, `1024*1024` |
| `--ckpt_dir` | Model checkpoint directory | `./Wan2.1-T2V-14B` |
| `--prompt` | Text description for generation | `"A cat playing with a ball"` |

Sources: [generate.py:103-246]()

## Task-Specific Examples

### Text-to-Video Generation

```bash
# 14B model for high quality
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."

# 1.3B model for consumer GPUs
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B \
  --offload_model True --t5_cpu --sample_guide_scale 6 \
  --prompt "A peaceful garden scene with blooming flowers."
```

### Image-to-Video Generation

```bash
python generate.py --task i2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-I2V-14B-720P \
  --image path/to/your/image.jpg \
  --prompt "The scene comes alive with gentle movement and natural lighting."
```

### First-Last-Frame-to-Video Generation

```bash
python generate.py --task flf2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-FLF2V-14B-720P \
  --first_frame path/to/first_frame.png --last_frame path/to/last_frame.png \
  --prompt "Smooth transition between the two frames with natural motion."
```

### Text-to-Image Generation

```bash
python generate.py --task t2i-14B --size 1024*1024 --ckpt_dir ./Wan2.1-T2V-14B \
  --prompt "A beautiful landscape painting in watercolor style."
```

Sources: [README.md:157-558](), [generate.py:23-61]()

## CLI Parameter Processing Flow

The following diagram shows how CLI parameters are processed and validated:

```mermaid
graph TB
    subgraph "Argument Parsing"
        ARGS_PARSER["argparse.ArgumentParser"]
        PARSE_ARGS["_parse_args()"]
        VALIDATE_ARGS["_validate_args()"]
    end
    
    subgraph "Parameter Validation"
        TASK_CHECK["Task in WAN_CONFIGS"]
        SIZE_CHECK["Size in SUPPORTED_SIZES"]
        SAMPLE_DEFAULTS["Set sample_steps defaults"]
        FRAME_DEFAULTS["Set frame_num defaults"]
        SEED_RANDOM["Generate random seed if needed"]
    end
    
    subgraph "Configuration Loading"
        WAN_CONFIGS["WAN_CONFIGS dict"]
        SIZE_CONFIGS["SIZE_CONFIGS dict"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS dict"]
        EXAMPLE_PROMPT["EXAMPLE_PROMPT dict"]
    end
    
    subgraph "Pipeline Creation"
        CREATE_PIPELINE["Create Wan* pipeline"]
        LOAD_MODELS["Load model checkpoints"]
        SETUP_DISTRIBUTED["Setup distributed computing"]
    end
    
    ARGS_PARSER --> PARSE_ARGS
    PARSE_ARGS --> VALIDATE_ARGS
    VALIDATE_ARGS --> TASK_CHECK
    VALIDATE_ARGS --> SIZE_CHECK
    VALIDATE_ARGS --> SAMPLE_DEFAULTS
    VALIDATE_ARGS --> FRAME_DEFAULTS
    VALIDATE_ARGS --> SEED_RANDOM
    
    TASK_CHECK --> WAN_CONFIGS
    SIZE_CHECK --> SIZE_CONFIGS
    SAMPLE_DEFAULTS --> MAX_AREA_CONFIGS
    FRAME_DEFAULTS --> EXAMPLE_PROMPT
    
    WAN_CONFIGS --> CREATE_PIPELINE
    SIZE_CONFIGS --> CREATE_PIPELINE
    CREATE_PIPELINE --> LOAD_MODELS
    CREATE_PIPELINE --> SETUP_DISTRIBUTED
```

Sources: [generate.py:64-96](), [generate.py:99-251]()

## Memory Optimization Options

For systems with limited GPU memory, several optimization flags are available:

| Flag | Purpose | Usage |
|------|---------|-------|
| `--offload_model` | Offload models to CPU between operations | `--offload_model True` |
| `--t5_cpu` | Keep T5 text encoder on CPU | `--t5_cpu` |
| `--t5_fsdp` | Use FSDP for T5 model sharding | `--t5_fsdp` |
| `--dit_fsdp` | Use FSDP for DiT model sharding | `--dit_fsdp` |

Sources: [generate.py:128-157]()

## Multi-GPU Usage

For multi-GPU setups, use `torchrun` with distributed parameters:

```bash
# Using Ulysses parallelism
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 \
  --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --ulysses_size 8 \
  --prompt "Your prompt here"

# Using Ring parallelism
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 \
  --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --ring_size 8 \
  --prompt "Your prompt here"
```

Sources: [generate.py:134-143](), [generate.py:292-306]()

## Output Files

Generated content is automatically saved with descriptive filenames:

- **Videos**: `.mp4` files with FPS determined by model configuration
- **Images**: `.png` files for text-to-image tasks
- **Naming**: `{task}_{size}_{ulysses_size}_{ring_size}_{prompt_snippet}_{timestamp}.{ext}`

Sources: [generate.py:558-582]()

## Next Steps

Once you've successfully run your first generation, you can explore:

- [Prompt Extension](#4) for enhanced prompt quality
- [Gradio Web Interfaces](#5.1) for interactive usage
- [Diffusers Integration](#5.2) for programmatic access
- [Distributed Processing](#8.1) for scaling to multiple GPUs
- [Memory Optimization](#8.2) for resource-constrained environments

Sources: [README.md:196-266]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/__init__.py](wan/__init__.py)

</details>



This document provides a comprehensive overview of the Wan2.1 system architecture, covering the high-level design, core components, data flow, and distributed computing capabilities. It focuses on the structural organization of the codebase and the relationships between major system components.

For installation and setup instructions, see [Installation](#1.1). For specific usage examples and interfaces, see [User Interfaces](#5). For detailed implementation of individual models, see [Core Generation Models](#6).

## System Overview

Wan2.1 is a comprehensive video generation system built around a unified diffusion transformer architecture. The system supports multiple generation tasks through a shared set of core components while providing various user interfaces and distributed computing capabilities.

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Layer"
        CLI["generate.py"]
        GRADIO["Gradio Interfaces"]
        DIFFUSERS["Diffusers Pipeline"]
        COMFYUI["ComfyUI Integration"]
    end
    
    subgraph "Generation Models"
        T2V["WanT2V"]
        I2V["WanI2V"]
        FLF2V["WanFLF2V"]
        VACE["WanVace/WanVaceMP"]
        T2I["Text-to-Image"]
    end
    
    subgraph "Core Components"
        WANMODEL["WanModel (DiT)"]
        WANVAE["WanVAE"]
        T5ENC["T5EncoderModel"]
        CLIPENC["CLIPModel"]
    end
    
    subgraph "Infrastructure"
        CONFIGS["configs module"]
        DISTRIBUTED["distributed module"]
        MODULES["modules"]
        UTILS["Utility Functions"]
    end
    
    CLI --> T2V
    CLI --> I2V
    CLI --> FLF2V
    CLI --> VACE
    
    GRADIO --> T2V
    GRADIO --> I2V
    GRADIO --> FLF2V
    GRADIO --> VACE
    
    T2V --> WANMODEL
    I2V --> WANMODEL
    FLF2V --> WANMODEL
    VACE --> WANMODEL
    
    T2V --> WANVAE
    I2V --> WANVAE
    FLF2V --> WANVAE
    VACE --> WANVAE
    
    T2V --> T5ENC
    I2V --> T5ENC
    FLF2V --> T5ENC
    VACE --> T5ENC
    
    I2V --> CLIPENC
    FLF2V --> CLIPENC
    
    WANMODEL --> DISTRIBUTED
    T5ENC --> DISTRIBUTED
    
    T2V --> CONFIGS
    I2V --> CONFIGS
    FLF2V --> CONFIGS
    VACE --> CONFIGS
```

**Sources:** [wan/__init__.py:1-6](), [README.md:15-21]()

The architecture follows a layered design where user interfaces invoke generation models, which in turn utilize shared core components. The system is designed for both single-GPU and multi-GPU deployments with comprehensive distributed computing support.

## Core Generation Pipeline

The generation pipeline transforms user inputs through multiple stages, from text and visual encoding to diffusion processing and final output generation.

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        PROMPT["Text Prompts"]
        IMAGES["Input Images"]
        VIDEOS["Input Videos"]
        FRAMES["First/Last Frames"]
    end
    
    subgraph "Prompt Enhancement"
        DASHSCOPE["DashScope API"]
        LOCALQWEN["Local Qwen Models"]
    end
    
    subgraph "Encoding Stage"
        T5ENCODER["T5EncoderModel"]
        CLIPENCODER["CLIPModel"]
        VAEENCODER["WanVAE.encode()"]
    end
    
    subgraph "Generation Core"
        WANMODEL_CORE["WanModel"]
        SAMPLING["UniPCMultistepScheduler"]
        NOISE["Noise Initialization"]
    end
    
    subgraph "Output Generation"
        VAEDECODER["WanVAE.decode()"]
        POSTPROCESS["Video Processing"]
        OUTPUT["Generated Content"]
    end
    
    PROMPT --> DASHSCOPE
    PROMPT --> LOCALQWEN
    DASHSCOPE --> T5ENCODER
    LOCALQWEN --> T5ENCODER
    
    IMAGES --> CLIPENCODER
    VIDEOS --> VAEENCODER
    FRAMES --> CLIPENCODER
    
    T5ENCODER --> WANMODEL_CORE
    CLIPENCODER --> WANMODEL_CORE
    VAEENCODER --> WANMODEL_CORE
    NOISE --> WANMODEL_CORE
    
    WANMODEL_CORE --> SAMPLING
    SAMPLING --> VAEDECODER
    VAEDECODER --> POSTPROCESS
    POSTPROCESS --> OUTPUT
```

**Sources:** [README.md:197-221](), [README.md:319-333]()

### Model Variants and Capabilities

The system supports multiple model variants with different parameter counts and capabilities:

| Model Class | Parameter Count | Supported Resolutions | Primary Use Case |
|-------------|----------------|----------------------|------------------|
| `WanT2V` | 1.3B, 14B | 480P, 720P | Text-to-Video Generation |
| `WanI2V` | 14B | 480P, 720P | Image-to-Video Generation |
| `WanFLF2V` | 14B | 720P | First-Last-Frame Interpolation |
| `WanVace` | 1.3B, 14B | 480P, 720P | Video Creation and Editing |
| `WanVaceMP` | 1.3B, 14B | 480P, 720P | Multi-Process Video Editing |

**Sources:** [wan/__init__.py:2-5](), [README.md:96-107]()

## Distributed Computing Architecture

The system implements sophisticated distributed computing capabilities to handle large-scale models and high-resolution video generation across multiple GPUs.

### Distributed Processing Components

```mermaid
graph TD
    subgraph "Execution Framework"
        TORCHRUN["torchrun"]
        SINGLE_GPU["Single GPU Mode"]
        MULTI_GPU["Multi-GPU Mode"]
    end
    
    subgraph "Parameter Distribution"
        FSDP_T5["T5 FSDP Sharding"]
        FSDP_DIT["DiT FSDP Sharding"]
        OFFLOAD["CPU Offloading"]
    end
    
    subgraph "Sequence Parallelism"
        ULYSSES["Ulysses Strategy"]
        RING["Ring Strategy"]
        XFUSER["xFuser Integration"]
    end
    
    subgraph "Memory Optimization"
        FLASH_ATTN["Flash Attention"]
        TEACACHE["TeaCache"]
        MEMORY_EFFICIENT["Memory Efficient Attention"]
    end
    
    TORCHRUN --> MULTI_GPU
    MULTI_GPU --> FSDP_T5
    MULTI_GPU --> FSDP_DIT
    SINGLE_GPU --> OFFLOAD
    
    FSDP_T5 --> ULYSSES
    FSDP_DIT --> ULYSSES
    ULYSSES --> RING
    RING --> XFUSER
    
    XFUSER --> FLASH_ATTN
    FLASH_ATTN --> TEACACHE
    TEACACHE --> MEMORY_EFFICIENT
```

**Sources:** [README.md:176-194](), [README.md:514-518]()

### Distributed Configuration Parameters

The system uses specific command-line parameters to configure distributed execution:

- `--dit_fsdp`: Enable FSDP for DiT model sharding
- `--t5_fsdp`: Enable FSDP for T5 encoder sharding
- `--ulysses_size`: Set Ulysses parallelism size
- `--ring_size`: Set Ring parallelism size
- `--offload_model`: Enable CPU offloading for memory optimization
- `--t5_cpu`: Move T5 model to CPU to reduce GPU memory usage

**Sources:** [README.md:167-171](), [README.md:182-186]()

## User Interface Architecture

The system provides multiple user interfaces, each designed for different use cases and deployment scenarios.

### Interface Components

```mermaid
graph TB
    subgraph "Command Line Interface"
        GENERATE_PY["generate.py"]
        TASK_PARAM["--task parameter"]
        SIZE_PARAM["--size parameter"]
        CKPT_PARAM["--ckpt_dir parameter"]
    end
    
    subgraph "Gradio Web Interfaces"
        T2V_GRADIO["t2v_*_singleGPU.py"]
        I2V_GRADIO["i2v_14B_singleGPU.py"]
        FLF2V_GRADIO["flf2v_14B_singleGPU.py"]
        VACE_GRADIO["vace.py"]
        T2I_GRADIO["t2i_14B_singleGPU.py"]
    end
    
    subgraph "External Integrations"
        DIFFUSERS_PIPELINE["WanPipeline"]
        DIFFUSERS_I2V["WanImageToVideoPipeline"]
        COMFYUI_NODES["ComfyUI Nodes"]
        HUGGINGFACE_MODELS["HuggingFace Models"]
    end
    
    subgraph "Task Mapping"
        T2V_TASK["t2v-14B, t2v-1.3B"]
        I2V_TASK["i2v-14B"]
        FLF2V_TASK["flf2v-14B"]
        VACE_TASK["vace-14B, vace-1.3B"]
        T2I_TASK["t2i-14B"]
    end
    
    GENERATE_PY --> TASK_PARAM
    TASK_PARAM --> T2V_TASK
    TASK_PARAM --> I2V_TASK
    TASK_PARAM --> FLF2V_TASK
    TASK_PARAM --> VACE_TASK
    TASK_PARAM --> T2I_TASK
    
    T2V_GRADIO --> T2V_TASK
    I2V_GRADIO --> I2V_TASK
    FLF2V_GRADIO --> FLF2V_TASK
    VACE_GRADIO --> VACE_TASK
    T2I_GRADIO --> T2I_TASK
    
    DIFFUSERS_PIPELINE --> HUGGINGFACE_MODELS
    DIFFUSERS_I2V --> HUGGINGFACE_MODELS
```

**Sources:** [README.md:124-171](), [README.md:257-266](), [README.md:381-393]()

### Interface-Specific Features

Each interface provides specific capabilities:

- **CLI (`generate.py`)**: Full parameter control, multi-GPU support, batch processing
- **Gradio Interfaces**: Interactive web UI, real-time preview, user-friendly parameter adjustment
- **Diffusers Integration**: Programmatic API, ecosystem compatibility, pipeline flexibility
- **ComfyUI Integration**: Node-based workflow, visual pipeline construction, community extensions

**Sources:** [README.md:33-35](), [README.md:223-254](), [README.md:335-377]()

## Model Architecture Details

The core models are built on a unified diffusion transformer architecture with shared components and task-specific adaptations.

### Core Model Components

```mermaid
graph TB
    subgraph "Diffusion Transformer (WanModel)"
        DIT_LAYERS["Transformer Layers"]
        CROSS_ATTN["Cross Attention"]
        SELF_ATTN["Self Attention"]
        MLP_LAYERS["MLP Layers"]
        MODULATION["Modulation Parameters"]
    end
    
    subgraph "Video VAE (WanVAE)"
        SPATIAL_COMPRESS["Spatial Compression"]
        TEMPORAL_COMPRESS["Temporal Compression"]
        CAUSAL_CONV["Causal 3D Convolution"]
        ENCODER_DECODER["Encoder/Decoder"]
    end
    
    subgraph "Text Encoding"
        T5_ENCODER["T5EncoderModel"]
        MULTILINGUAL["Multilingual Support"]
        CROSS_ATTN_EMBED["Cross Attention Embedding"]
    end
    
    subgraph "Visual Encoding"
        CLIP_ENCODER["CLIPModel"]
        IMAGE_FEATURES["Image Feature Extraction"]
        VISUAL_CONDITIONING["Visual Conditioning"]
    end
    
    T5_ENCODER --> MULTILINGUAL
    MULTILINGUAL --> CROSS_ATTN_EMBED
    CROSS_ATTN_EMBED --> CROSS_ATTN
    
    CLIP_ENCODER --> IMAGE_FEATURES
    IMAGE_FEATURES --> VISUAL_CONDITIONING
    VISUAL_CONDITIONING --> CROSS_ATTN
    
    CROSS_ATTN --> DIT_LAYERS
    SELF_ATTN --> DIT_LAYERS
    MLP_LAYERS --> DIT_LAYERS
    DIT_LAYERS --> MODULATION
    
    SPATIAL_COMPRESS --> TEMPORAL_COMPRESS
    TEMPORAL_COMPRESS --> CAUSAL_CONV
    CAUSAL_CONV --> ENCODER_DECODER
```

**Sources:** [README.md:615-628](), [README.md:606-612]()

### Model Specifications

The system implements two primary model sizes with different architectural parameters:

| Component | 1.3B Model | 14B Model |
|-----------|------------|-----------|
| Dimension | 1536 | 5120 |
| Input/Output Dimension | 16 | 16 |
| Feedforward Dimension | 8960 | 13824 |
| Frequency Dimension | 256 | 256 |
| Number of Heads | 12 | 40 |
| Number of Layers | 30 | 40 |

**Sources:** [README.md:624-628]()

The architecture uses Flow Matching framework within the Diffusion Transformer paradigm, with T5 Encoder for multilingual text processing and cross-attention mechanisms for text embedding. The system employs shared MLP layers across transformer blocks with distinct bias learning for each block.

**Sources:** [README.md:615-621]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/__init__.py](wan/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the Wan2.1 video generation system architecture, focusing on how the core components interact to enable text-to-video, image-to-video, and video editing capabilities. It covers the system's modular design, data flow patterns, and the relationships between user interfaces, model components, and infrastructure layers.

For detailed information about individual model implementations, see [Core Generation Models](#6). For user interface specifics, see [User Interfaces](#5). For distributed processing details, see [Advanced Topics](#7).

## System Architecture Overview

The Wan2.1 system follows a layered architecture with clear separation between user interfaces, core generation models, and underlying infrastructure components.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Interface Layer"
        CLI["generate.py<br/>_parse_args()<br/>generate()"]
        GRADIO_T2V["gradio/t2v_14B_singleGPU.py<br/>gradio/t2v_1.3B_singleGPU.py"]
        GRADIO_I2V["gradio/i2v_14B_singleGPU.py"]
        GRADIO_FLF2V["gradio/flf2v_14B_singleGPU.py"]
        GRADIO_VACE["gradio/vace.py"]
        GRADIO_T2I["gradio/t2i_14B_singleGPU.py"]
        DIFFUSERS["WanPipeline<br/>WanImageToVideoPipeline"]
    end
    
    subgraph "Core Model Layer"
        WANT2V["wan.WanT2V<br/>from .text2video"]
        WANI2V["wan.WanI2V<br/>from .image2video"]
        WANFLF2V["wan.WanFLF2V<br/>from .first_last_frame2video"]
        WANVACE["wan.WanVace<br/>from .vace"]
        WANVACEMP["wan.WanVaceMP<br/>from .vace"]
    end
    
    subgraph "Component Layer"
        T5_ENC["T5EncoderModel<br/>google/umt5-xxl"]
        WAN_VAE["WanVAE<br/>3D Causal VAE"]
        CLIP_VIS["CLIPVisionModel<br/>Visual Features"]
        VIDEO_DIT["WanModel<br/>Video Diffusion Transformer"]
    end
    
    subgraph "Infrastructure Layer"
        DIST_TRAIN["wan.distributed<br/>FSDP + USP + xDiT"]
        PROMPT_EXT["DashScopePromptExpander<br/>QwenPromptExpander"]
        CONFIG_SYS["wan.configs<br/>WAN_CONFIGS"]
        PROCESSORS["wan.utils<br/>cache_video, cache_image"]
    end
    
    CLI --> WANT2V
    CLI --> WANI2V
    CLI --> WANFLF2V
    CLI --> WANVACE
    
    GRADIO_T2V --> WANT2V
    GRADIO_I2V --> WANI2V
    GRADIO_FLF2V --> WANFLF2V
    GRADIO_VACE --> WANVACE
    GRADIO_T2I --> WANT2V
    
    DIFFUSERS --> WANT2V
    DIFFUSERS --> WANI2V
    
    WANT2V --> T5_ENC
    WANT2V --> WAN_VAE
    WANT2V --> VIDEO_DIT
    
    WANI2V --> T5_ENC
    WANI2V --> WAN_VAE
    WANI2V --> CLIP_VIS
    WANI2V --> VIDEO_DIT
    
    WANFLF2V --> T5_ENC
    WANFLF2V --> WAN_VAE
    WANFLF2V --> CLIP_VIS
    WANFLF2V --> VIDEO_DIT
    
    WANVACE --> T5_ENC
    WANVACE --> WAN_VAE
    WANVACE --> VIDEO_DIT
    
    WANT2V -.-> DIST_TRAIN
    WANI2V -.-> DIST_TRAIN
    WANFLF2V -.-> DIST_TRAIN
    WANVACE -.-> DIST_TRAIN
    
    CLI -.-> PROMPT_EXT
    GRADIO_T2V -.-> PROMPT_EXT
    GRADIO_I2V -.-> PROMPT_EXT
    GRADIO_FLF2V -.-> PROMPT_EXT
    GRADIO_VACE -.-> PROMPT_EXT
```

**Sources:** [wan/__init__.py:1-6](), [generate.py:99-251](), [generate.py:266-583]()

## Model Variants and Capabilities Matrix

The system supports multiple model sizes and resolutions with different hardware requirements and capabilities.

| Model Class | Size | Resolution Support | Hardware Requirement | Code Reference | Task ID |
|-------------|------|-------------------|---------------------|----------------|---------|
| `WanT2V` | 1.3B | 480P | Single GPU (8GB+) | `wan.text2video.WanT2V` | `t2v-1.3B` |
| `WanT2V` | 14B | 480P, 720P | Multi-GPU recommended | `wan.text2video.WanT2V` | `t2v-14B` |
| `WanI2V` | 14B | 480P, 720P | Multi-GPU recommended | `wan.image2video.WanI2V` | `i2v-14B` |
| `WanFLF2V` | 14B | 720P | Multi-GPU recommended | `wan.first_last_frame2video.WanFLF2V` | `flf2v-14B` |
| `WanVace` | 1.3B | 480P | Single GPU (8GB+) | `wan.vace.WanVace` | `vace-1.3B` |
| `WanVace` | 14B | 480P, 720P | Multi-GPU recommended | `wan.vace.WanVace` | `vace-14B` |
| `WanVaceMP` | - | 480P, 720P | Multi-GPU only | `wan.vace.WanVaceMP` | `vace-14B` |

**Sources:** [README.md:95-107](), [generate.py:64-68](), [wan/__init__.py:1-6]()

## Core Generation Pipeline

### Video Generation Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        TEXT_IN["args.prompt"]
        IMG_IN["args.image<br/>args.first_frame/last_frame"]
        VIDEO_IN["args.src_video<br/>args.src_mask"]
        REF_IMGS["args.src_ref_images"]
    end
    
    subgraph "Prompt Enhancement"
        PROMPT_EXT_DASH["DashScopePromptExpander<br/>--prompt_extend_method dashscope"]
        PROMPT_EXT_LOCAL["QwenPromptExpander<br/>--prompt_extend_method local_qwen"]
    end
    
    subgraph "Feature Encoding"
        T5_TOKENIZER["T5Tokenizer<br/>google/umt5-xxl"]
        T5_ENCODER["T5EncoderModel<br/>Text Embeddings"]
        CLIP_ENCODER["CLIPVisionModel<br/>Visual Features"]
        VAE_ENCODER["WanVAE.encode<br/>Latent Space"]
    end
    
    subgraph "Generation Core"
        NOISE_INIT["torch.randn<br/>Initial Latent"]
        VIDEO_DIT_CORE["WanModel<br/>Flow Matching Framework"]
        SCHEDULER["UniPC/DPM++ Schedulers<br/>--sample_solver"]
    end
    
    subgraph "Output Generation"
        VAE_DECODER["WanVAE.decode<br/>Latent to Video"]
        VIDEO_OUTPUT["cache_video()<br/>Generated Video"]
    end
    
    TEXT_IN --> PROMPT_EXT_DASH
    TEXT_IN --> PROMPT_EXT_LOCAL
    PROMPT_EXT_DASH --> T5_TOKENIZER
    PROMPT_EXT_LOCAL --> T5_TOKENIZER
    T5_TOKENIZER --> T5_ENCODER
    
    IMG_IN --> CLIP_ENCODER
    IMG_IN --> VAE_ENCODER
    VIDEO_IN --> VAE_ENCODER
    REF_IMGS --> CLIP_ENCODER
    REF_IMGS --> VAE_ENCODER
    
    NOISE_INIT --> VIDEO_DIT_CORE
    T5_ENCODER --> VIDEO_DIT_CORE
    CLIP_ENCODER --> VIDEO_DIT_CORE
    VAE_ENCODER --> VIDEO_DIT_CORE
    
    VIDEO_DIT_CORE --> SCHEDULER
    SCHEDULER --> VIDEO_DIT_CORE
    VIDEO_DIT_CORE --> VAE_DECODER
    VAE_DECODER --> VIDEO_OUTPUT
```

**Sources:** [generate.py:19-20](), [generate.py:229-245](), [generate.py:373-382](), [generate.py:428-439](), [generate.py:566-582]()

## Interface Layer Components

### Command Line Interface Integration

The `generate.py` script serves as the primary orchestrator for all model types, providing a unified interface with task-specific parameter handling through `_parse_args()` and `_validate_args()` functions.

```mermaid
graph LR
    subgraph "generate.py Command Router"
        CLI_PARSER["_parse_args()<br/>ArgumentParser"]
        TASK_VALIDATION["_validate_args()<br/>WAN_CONFIGS check"]
        TASK_T2V["--task t2v-14B<br/>--task t2v-1.3B"]
        TASK_I2V["--task i2v-14B"]
        TASK_FLF2V["--task flf2v-14B"]
        TASK_VACE["--task vace-14B<br/>--task vace-1.3B"]
        TASK_T2I["--task t2i-14B"]
    end
    
    subgraph "Model Instantiation"
        WANT2V_INST["wan.WanT2V(config=cfg)"]
        WANI2V_INST["wan.WanI2V(config=cfg)"]
        WANFLF2V_INST["wan.WanFLF2V(config=cfg)"]
        WANVACE_INST["wan.WanVace(config=cfg)"]
    end
    
    subgraph "Generation Methods"
        T2V_GEN["wan_t2v.generate()"]
        I2V_GEN["wan_i2v.generate()"]
        FLF2V_GEN["wan_flf2v.generate()"]
        VACE_GEN["wan_vace.generate()"]
    end
    
    CLI_PARSER --> TASK_VALIDATION
    TASK_VALIDATION --> TASK_T2V
    TASK_VALIDATION --> TASK_I2V
    TASK_VALIDATION --> TASK_FLF2V
    TASK_VALIDATION --> TASK_VACE
    TASK_VALIDATION --> TASK_T2I
    
    TASK_T2V --> WANT2V_INST
    TASK_I2V --> WANI2V_INST
    TASK_FLF2V --> WANFLF2V_INST
    TASK_VACE --> WANVACE_INST
    TASK_T2I --> WANT2V_INST
    
    WANT2V_INST --> T2V_GEN
    WANI2V_INST --> I2V_GEN
    WANFLF2V_INST --> FLF2V_GEN
    WANVACE_INST --> VACE_GEN
```

**Sources:** [generate.py:99-251](), [generate.py:64-98](), [generate.py:333-383](), [generate.py:384-439](), [generate.py:440-498](), [generate.py:499-553]()

### Gradio Web Interface Architecture

Each model type has dedicated Gradio applications with specialized user interfaces and parameter controls.

| Interface | File Path | Model Target | Key Features |
|-----------|-----------|--------------|--------------|
| T2V 14B | `gradio/t2v_14B_singleGPU.py` | `WanT2V` (14B) | Resolution selection, prompt extension |
| T2V 1.3B | `gradio/t2v_1.3B_singleGPU.py` | `WanT2V` (1.3B) | Consumer GPU optimization |
| I2V | `gradio/i2v_14B_singleGPU.py` | `WanI2V` | Image upload, dual resolution |
| FLF2V | `gradio/flf2v_14B_singleGPU.py` | `WanFLF2V` | Frame pair upload |
| VACE | `gradio/vace.py` | `WanVace/WanVaceMP` | Video editing interface |
| T2I | `gradio/t2i_14B_singleGPU.py` | `WanT2V` (image mode) | Image generation |

**Sources:** [README.md:254-263](), [README.md:378-390](), [README.md:452-458](), [README.md:517-526]()

## Infrastructure Components

### Distributed Processing Architecture

The system leverages multiple distributed processing strategies for efficient multi-GPU inference and training through `torchrun` and `xfuser` integration.

```mermaid
graph TB
    subgraph "Distributed Strategies"
        FSDP["FSDP<br/>--dit_fsdp --t5_fsdp<br/>Fully Sharded Data Parallel"]
        XDIT_USP["xfuser>=0.4.1<br/>init_distributed_environment"]
        ULYSSES["Ulysses Strategy<br/>--ulysses_size N<br/>ulysses_degree"]
        RING["Ring Strategy<br/>--ring_size N<br/>ring_degree"]
    end
    
    subgraph "Memory Optimization"
        MODEL_OFFLOAD["--offload_model True<br/>CPU Offloading"]
        T5_CPU["--t5_cpu<br/>T5 CPU Placement"]
        CPU_OFFLOAD["torch.cuda.set_device<br/>Memory Management"]
    end
    
    subgraph "Target Models"
        DIT_MODEL["WanModel<br/>Video Diffusion Transformer"]
        T5_MODEL["T5EncoderModel<br/>Text Processing"]
        VAE_MODEL["WanVAE<br/>Video Encoding/Decoding"]
    end
    
    subgraph "Initialization"
        TORCHRUN["torchrun --nproc_per_node=8"]
        DIST_INIT["dist.init_process_group<br/>backend='nccl'"]
        MODEL_PARALLEL["initialize_model_parallel<br/>sequence_parallel_degree"]
    end
    
    TORCHRUN --> DIST_INIT
    DIST_INIT --> MODEL_PARALLEL
    MODEL_PARALLEL --> FSDP
    
    FSDP --> DIT_MODEL
    FSDP --> T5_MODEL
    XDIT_USP --> DIT_MODEL
    ULYSSES --> DIT_MODEL
    RING --> DIT_MODEL
    
    MODEL_OFFLOAD --> DIT_MODEL
    MODEL_OFFLOAD --> VAE_MODEL
    T5_CPU --> T5_MODEL
```

**Sources:** [generate.py:134-157](), [generate.py:273-305](), [generate.py:292-305](), [generate.py:322-324]()

### Configuration System Structure

The system uses a hierarchical configuration approach with model-specific and size-specific parameter sets managed through `wan.configs`.

```mermaid
graph TD
    subgraph "wan.configs Module"
        WAN_CONFIGS["WAN_CONFIGS<br/>Task-to-Config Mapping"]
        SIZE_CONFIGS["SIZE_CONFIGS<br/>Resolution Mapping"]
        MAX_AREA["MAX_AREA_CONFIGS<br/>Area Constraints"]
        SUPPORTED_SIZES["SUPPORTED_SIZES<br/>Task-Size Validation"]
    end
    
    subgraph "Model Parameters"
        DIT_CONFIG["DiT Architecture<br/>num_heads, num_layers<br/>dimension, feedforward_dim"]
        VAE_CONFIG["VAE Configuration<br/>Compression Ratios"]
        SCHEDULER_CONFIG["Scheduler Settings<br/>sample_fps, Flow Matching"]
    end
    
    subgraph "Runtime Configuration"
        TASK_SELECTION["cfg = WAN_CONFIGS[args.task]"]
        SIZE_VALIDATION["assert args.size in SUPPORTED_SIZES"]
        PARAM_ASSIGNMENT["model = WanT2V(config=cfg)"]
    end
    
    WAN_CONFIGS --> TASK_SELECTION
    SIZE_CONFIGS --> SIZE_VALIDATION
    TASK_SELECTION --> DIT_CONFIG
    TASK_SELECTION --> VAE_CONFIG
    TASK_SELECTION --> SCHEDULER_CONFIG
    
    TASK_SELECTION --> PARAM_ASSIGNMENT
    SIZE_VALIDATION --> PARAM_ASSIGNMENT
```

**Sources:** [generate.py:18](), [generate.py:64-68](), [generate.py:94-96](), [generate.py:321-326]()

## Component Interaction Patterns

### Model Initialization and Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "generate.py"
    participant Model as "Wan Model Class"
    participant T5 as "T5EncoderModel"
    participant VAE as "Wan-VAE"
    participant DiT as "Video Diffusion DiT"
    
    User->>CLI: Command with task and parameters
    CLI->>Model: Initialize with checkpoint directory
    Model->>T5: Load text encoder weights
    Model->>VAE: Load VAE encoder/decoder
    Model->>DiT: Load DiT transformer weights
    
    CLI->>Model: Generate with prompt/image inputs
    Model->>T5: Encode text prompt
    Model->>VAE: Encode visual inputs (if any)
    Model->>DiT: Iterative denoising process
    DiT->>VAE: Decode final latent to video
    Model->>CLI: Return generated video
    CLI->>User: Save output video file
```

**Sources:** [README.md:160-168](), [README.md:302-315](), [wan/__init__.py:1-6]()

This system overview demonstrates Wan2.1's modular architecture that enables flexible video generation across multiple tasks while maintaining efficient resource utilization through distributed processing and memory optimization strategies. The clear separation between interface, model, component, and infrastructure layers allows for easy extension and maintenance of the codebase.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/modules/__init__.py](wan/modules/__init__.py)
- [wan/modules/model.py](wan/modules/model.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This document covers the fundamental architectural components that form the backbone of the Wan2.1 video generation system. These components include the core neural network models, attention mechanisms, normalization layers, and distributed computing support that enable text-to-video, image-to-video, and video editing capabilities.

For information about specific generation models that utilize these components, see [Core Generation Models](#6). For details about the overall system architecture and data flow, see [System Overview](#2.1).

## Core Model Architecture

The Wan2.1 system is built around a unified transformer-based diffusion model architecture that supports multiple generation tasks through configurable attention mechanisms.

### WanModel - Diffusion Transformer

The `WanModel` class serves as the central diffusion transformer backbone that handles the iterative denoising process for video generation.

```mermaid
graph TB
    subgraph "WanModel Architecture"
        INPUT["Input Latents<br/>[B, L, C]"]
        PATCH_EMB["patch_embedding<br/>Conv3d"]
        TEXT_EMB["text_embedding<br/>Linear + GELU + Linear"]
        TIME_EMB["time_embedding<br/>Linear + SiLU + Linear"]
        TIME_PROJ["time_projection<br/>SiLU + Linear"]
        
        subgraph "Transformer Blocks"
            BLOCKS["blocks<br/>ModuleList[WanAttentionBlock]"]
            SELF_ATTN["self_attn<br/>WanSelfAttention"]
            CROSS_ATTN["cross_attn<br/>WanT2VCrossAttention | WanI2VCrossAttention"]
            FFN["ffn<br/>Linear + GELU + Linear"]
            NORM1["norm1<br/>WanLayerNorm"]
            NORM2["norm2<br/>WanLayerNorm"]
        end
        
        HEAD["head<br/>Head"]
        OUTPUT["Output Latents<br/>[B, L, C_out]"]
    end
    
    INPUT --> PATCH_EMB
    PATCH_EMB --> BLOCKS
    TEXT_EMB --> CROSS_ATTN
    TIME_EMB --> TIME_PROJ
    TIME_PROJ --> BLOCKS
    
    BLOCKS --> SELF_ATTN
    BLOCKS --> CROSS_ATTN
    BLOCKS --> FFN
    BLOCKS --> NORM1
    BLOCKS --> NORM2
    
    BLOCKS --> HEAD
    HEAD --> OUTPUT
```

The `WanModel` supports four operational modes configured through the `model_type` parameter:
- `t2v`: Text-to-video generation
- `i2v`: Image-to-video generation  
- `flf2v`: First-last-frame-to-video generation
- `vace`: Video creation and editing

**Sources:** [wan/modules/model.py:372-491]()

### Attention Mechanisms

The system implements specialized attention mechanisms optimized for video generation tasks.

```mermaid
graph LR
    subgraph "Attention Components"
        SELF_ATTN["WanSelfAttention"]
        T2V_CROSS["WanT2VCrossAttention"]
        I2V_CROSS["WanI2VCrossAttention"]
        
        subgraph "Attention Operations"
            QKV["q, k, v<br/>Linear projections"]
            QK_NORM["norm_q, norm_k<br/>WanRMSNorm"]
            ROPE["rope_apply<br/>Rotary Position Embedding"]
            FLASH_ATTN["flash_attention<br/>Efficient attention computation"]
        end
    end
    
    SELF_ATTN --> QKV
    T2V_CROSS --> QKV
    I2V_CROSS --> QKV
    
    QKV --> QK_NORM
    QK_NORM --> ROPE
    ROPE --> FLASH_ATTN
```

#### WanSelfAttention

Handles spatial-temporal self-attention within video sequences with rotary position embeddings (RoPE) for 3D positional encoding.

Key features:
- Multi-head attention with configurable `num_heads`
- Query-key normalization via `WanRMSNorm`
- 3D rotary position embedding via `rope_apply`
- Windowed attention support through `window_size`

#### Cross-Attention Variants

**WanT2VCrossAttention**: Standard cross-attention for text-to-video tasks, attending to text embeddings from T5 encoder.

**WanI2VCrossAttention**: Enhanced cross-attention for image-to-video tasks with separate image and text processing paths:
- `k_img`, `v_img`: Dedicated projections for image features
- `norm_k_img`: Separate normalization for image keys
- Combines image and text attention: `x = x + img_x`

**Sources:** [wan/modules/model.py:105-235]()

### Normalization Layers

The system employs two normalization strategies optimized for transformer architectures.

| Component | Type | Purpose | Key Features |
|-----------|------|---------|--------------|
| `WanRMSNorm` | Root Mean Square | Query/Key normalization | Efficient, learnable scale parameter |
| `WanLayerNorm` | Layer Normalization | General normalization | Float32 precision, optional affine |

**Sources:** [wan/modules/model.py:73-103]()

## Distributed Computing Support

The system supports distributed training and inference through FSDP (Fully Sharded Data Parallel) and USP (Unified Sequence Parallel) strategies.

### FSDP Integration

```mermaid
graph TB
    subgraph "FSDP Sharding Strategy"
        MODEL["WanModel"]
        SHARD_FN["shard_model"]
        
        subgraph "FSDP Configuration"
            WRAP_POLICY["lambda_auto_wrap_policy<br/>wraps model.blocks"]
            MIXED_PRECISION["MixedPrecision<br/>param_dtype=bfloat16<br/>reduce_dtype=float32"]
            SHARDING_STRATEGY["ShardingStrategy.FULL_SHARD"]
        end
        
        FSDP_MODEL["FSDP Wrapped Model"]
    end
    
    MODEL --> SHARD_FN
    SHARD_FN --> WRAP_POLICY
    SHARD_FN --> MIXED_PRECISION
    SHARD_FN --> SHARDING_STRATEGY
    WRAP_POLICY --> FSDP_MODEL
    MIXED_PRECISION --> FSDP_MODEL
    SHARDING_STRATEGY --> FSDP_MODEL
```

The `shard_model` function enables parameter sharding across multiple GPUs:
- Automatic wrapping of `WanAttentionBlock` modules
- Mixed precision with `bfloat16` parameters and `float32` gradients
- Full parameter sharding across all processes
- Synchronized module states across ranks

**Sources:** [wan/distributed/fsdp.py:12-34]()

### USP (Unified Sequence Parallel) Integration

For handling long sequences, the system supports sequence parallelism through xFuser integration:

```mermaid
graph LR
    subgraph "USP Implementation"
        BLOCKS["model.blocks"]
        SELF_ATTN["self_attn.forward"]
        MODEL_FORWARD["model.forward"]
        
        subgraph "USP Functions"
            USP_ATTN["usp_attn_forward"]
            USP_DIT["usp_dit_forward"]
            SP_SIZE["sp_size<br/>sequence parallel world size"]
        end
    end
    
    BLOCKS --> USP_ATTN
    SELF_ATTN --> USP_ATTN
    MODEL_FORWARD --> USP_DIT
    USP_ATTN --> SP_SIZE
    USP_DIT --> SP_SIZE
```

**Sources:** [wan/text2video.py:90-103]()

## Integration Components

### Model Orchestration

The core components are orchestrated through task-specific classes like `WanT2V`:

```mermaid
graph TB
    subgraph "WanT2V Integration"
        CONFIG["config<br/>EasyDict"]
        CHECKPOINT_DIR["checkpoint_dir<br/>str"]
        
        subgraph "Component Initialization"
            T5_ENCODER["text_encoder<br/>T5EncoderModel"]
            VAE["vae<br/>WanVAE"]
            DIT_MODEL["model<br/>WanModel"]
        end
        
        subgraph "Generation Pipeline"
            ENCODE["Text Encoding"]
            DENOISE["Diffusion Denoising"]
            DECODE["VAE Decoding"]
        end
    end
    
    CONFIG --> T5_ENCODER
    CONFIG --> VAE
    CONFIG --> DIT_MODEL
    
    T5_ENCODER --> ENCODE
    DIT_MODEL --> DENOISE
    VAE --> DECODE
    
    ENCODE --> DENOISE
    DENOISE --> DECODE
```

### Modulation and Conditioning

The system uses adaptive modulation for conditioning the generation process:

- **Time Modulation**: `time_projection` generates 6-dimensional modulation vectors
- **AdaLN**: Adaptive Layer Normalization via `modulation` parameters
- **Context Integration**: Cross-attention mechanisms for text and image conditioning

**Sources:** [wan/text2video.py:29-113](), [wan/modules/model.py:275-277](), [wan/modules/model.py:334-336]()

### Exported Components

The main module exports provide access to core components:

```python
# From wan/modules/__init__.py
from .model import WanModel
from .vae import WanVAE  
from .t5 import T5EncoderModel
from .attention import flash_attention
from .vace_model import VaceWanModel
```

**Sources:** [wan/modules/__init__.py:1-18]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/flf2v_input_first_frame.png](examples/flf2v_input_first_frame.png)
- [examples/flf2v_input_last_frame.png](examples/flf2v_input_last_frame.png)
- [wan/configs/__init__.py](wan/configs/__init__.py)
- [wan/configs/wan_i2v_14B.py](wan/configs/wan_i2v_14B.py)

</details>



This document provides a comprehensive overview of the different model variants available in Wan2.1, their capabilities, hardware requirements, and configuration relationships. It covers the various model sizes, task-specific specializations, and supported resolutions.

For information about using these models through different interfaces, see [User Interfaces](#5). For detailed implementation specifics of individual models, see [Core Generation Models](#6).

## Overview

Wan2.1 provides multiple model variants optimized for different tasks, hardware configurations, and quality requirements. The system supports two main parameter scales (1.3B and 14B) across five primary tasks: text-to-video, image-to-video, first-last-frame-to-video, video creation/editing, and text-to-image generation.

### Model Variant Hierarchy

```mermaid
graph TD
    subgraph "Parameter Scale Classification"
        SMALL["1.3B Parameter Models<br/>Consumer Hardware"]
        LARGE["14B Parameter Models<br/>Professional Hardware"]
    end
    
    subgraph "Task-Specific Variants"
        T2V_13B["t2v-1.3B<br/>Text-to-Video"]
        T2V_14B["t2v-14B<br/>Text-to-Video"]
        I2V_14B["i2v-14B<br/>Image-to-Video"]
        FLF2V_14B["flf2v-14B<br/>First-Last-Frame"]
        VACE_13B["vace-1.3B<br/>Video Editing"]
        VACE_14B["vace-14B<br/>Video Editing"]
        T2I_14B["t2i-14B<br/>Text-to-Image"]
    end
    
    subgraph "Base Configurations"
        BASE_13B["t2v_1_3B Config"]
        BASE_14B["t2v_14B Config"]
        I2V_CONFIG["i2v_14B Config"]
    end
    
    SMALL --> T2V_13B
    SMALL --> VACE_13B
    LARGE --> T2V_14B
    LARGE --> I2V_14B
    LARGE --> FLF2V_14B
    LARGE --> VACE_14B
    LARGE --> T2I_14B
    
    T2V_13B --> BASE_13B
    VACE_13B --> BASE_13B
    T2V_14B --> BASE_14B
    VACE_14B --> BASE_14B
    T2I_14B --> BASE_14B
    I2V_14B --> I2V_CONFIG
    FLF2V_14B --> I2V_CONFIG
```

Sources: [wan/configs/__init__.py:20-28]()

## Parameter Scale Classifications

### 1.3B Parameter Models

The 1.3B parameter models are designed for consumer-grade hardware with limited GPU memory. These models provide good quality output while maintaining reasonable inference times on single GPU setups.

| Model | Task | Supported Resolutions |
|-------|------|----------------------|
| `t2v-1.3B` | Text-to-Video | 480×832, 832×480 |
| `vace-1.3B` | Video Editing | 480×832, 832×480 |

### 14B Parameter Models

The 14B parameter models offer superior quality and capabilities but require more powerful hardware, typically multi-GPU configurations or high-memory single GPUs.

| Model | Task | Supported Resolutions |
|-------|------|----------------------|
| `t2v-14B` | Text-to-Video | 720×1280, 1280×720, 480×832, 832×480 |
| `i2v-14B` | Image-to-Video | 720×1280, 1280×720, 480×832, 832×480 |
| `flf2v-14B` | Frame Interpolation | 720×1280, 1280×720, 480×832, 832×480 |
| `vace-14B` | Video Editing | 720×1280, 1280×720, 480×832, 832×480 |
| `t2i-14B` | Text-to-Image | All sizes including 1024×1024 |

Sources: [wan/configs/__init__.py:45-53]()

## Task-Specific Variants

### Configuration Inheritance Pattern

```mermaid
graph TD
    subgraph "Base Configurations"
        T2V_13B_BASE["t2v_1_3B<br/>Base Config"]
        T2V_14B_BASE["t2v_14B<br/>Base Config"] 
        I2V_14B_BASE["i2v_14B<br/>Specialized Config"]
    end
    
    subgraph "Derived Configurations"
        T2V_13B["t2v-1.3B<br/>Direct Usage"]
        VACE_13B["vace-1.3B<br/>Uses t2v_1_3B"]
        
        T2V_14B["t2v-14B<br/>Direct Usage"]
        VACE_14B["vace-14B<br/>Uses t2v_14B"]
        T2I_14B["t2i-14B<br/>copy.deepcopy(t2v_14B)"]
        
        I2V_14B["i2v-14B<br/>Direct Usage"]
        FLF2V_14B["flf2v-14B<br/>copy.deepcopy(i2v_14B)"]
    end
    
    subgraph "Specialized Modifications"
        FLF2V_MOD["sample_neg_prompt += '镜头切换，'"]
        I2V_MOD["sample_neg_prompt += '镜头晃动，'"]
    end
    
    T2V_13B_BASE --> T2V_13B
    T2V_13B_BASE --> VACE_13B
    
    T2V_14B_BASE --> T2V_14B
    T2V_14B_BASE --> VACE_14B
    T2V_14B_BASE --> T2I_14B
    
    I2V_14B_BASE --> I2V_14B
    I2V_14B_BASE --> FLF2V_14B
    
    I2V_14B --> I2V_MOD
    FLF2V_14B --> FLF2V_MOD
```

Sources: [wan/configs/__init__.py:11-18]()

### Text-to-Video Models

- **`t2v-1.3B`**: Entry-level text-to-video generation for 480p output
- **`t2v-14B`**: High-quality text-to-video generation supporting up to 720p

### Image-to-Video Models

- **`i2v-14B`**: Converts static images into dynamic videos with additional CLIP vision encoding

### Frame Interpolation Models

- **`flf2v-14B`**: Generates intermediate frames between first and last frame inputs, inherits `i2v_14B` configuration with modified negative prompts to prevent camera cuts

### Video Editing Models

- **`vace-1.3B`** and **`vace-14B`**: Video creation and editing capabilities, sharing base configurations with their corresponding T2V models

### Text-to-Image Models

- **`t2i-14B`**: Image generation using the T2V architecture, supports all resolution formats including square 1024×1024

Sources: [wan/configs/__init__.py:20-28]()

## Resolution Support Matrix

The system defines specific resolution configurations through `SIZE_CONFIGS` and maps model support through `SUPPORTED_SIZES`.

### Available Resolutions

| Format | Dimensions | Aspect Ratio | Primary Use |
|--------|------------|--------------|-------------|
| `720*1280` | 720×1280 | 9:16 | Portrait video |
| `1280*720` | 1280×720 | 16:9 | Landscape video |
| `480*832` | 480×832 | 3:5 | Portrait (low-res) |
| `832*480` | 832×480 | 5:3 | Landscape (low-res) |
| `1024*1024` | 1024×1024 | 1:1 | Square images |

### Model-Resolution Compatibility

```mermaid
graph LR
    subgraph "Resolution Tiers"
        LOW_RES["480p Tier<br/>480×832, 832×480"]
        HIGH_RES["720p Tier<br/>720×1280, 1280×720"]
        IMAGE_RES["Image Tier<br/>1024×1024"]
    end
    
    subgraph "1.3B Models"
        T2V_13B["t2v-1.3B"]
        VACE_13B["vace-1.3B"]
    end
    
    subgraph "14B Models"
        T2V_14B["t2v-14B"]
        I2V_14B["i2v-14B"]
        FLF2V_14B["flf2v-14B"]
        VACE_14B["vace-14B"]
        T2I_14B["t2i-14B"]
    end
    
    T2V_13B --> LOW_RES
    VACE_13B --> LOW_RES
    
    T2V_14B --> LOW_RES
    T2V_14B --> HIGH_RES
    I2V_14B --> LOW_RES
    I2V_14B --> HIGH_RES
    FLF2V_14B --> LOW_RES
    FLF2V_14B --> HIGH_RES
    VACE_14B --> LOW_RES
    VACE_14B --> HIGH_RES
    
    T2I_14B --> LOW_RES
    T2I_14B --> HIGH_RES
    T2I_14B --> IMAGE_RES
```

Sources: [wan/configs/__init__.py:30-53]()

## Architecture Configuration Details

### Model Component Specifications

Different model variants utilize varying combinations of core components with specific configurations:

| Component | 1.3B Models | 14B Models | I2V-Specific |
|-----------|-------------|------------|--------------|
| **T5 Encoder** | `google/umt5-xxl` | `google/umt5-xxl` | `google/umt5-xxl` |
| **VAE** | Wan2.1_VAE | Wan2.1_VAE | Wan2.1_VAE |
| **CLIP Vision** | Not used | Not used | `clip_xlm_roberta_vit_h_14` |
| **Transformer Dim** | Smaller | 5120 | 5120 |
| **Layers** | Fewer | 40 | 40 |
| **Attention Heads** | Fewer | 40 | 40 |

### I2V-Specific Architecture

The `i2v_14B` configuration includes additional components for image understanding:

```mermaid
graph TD
    subgraph "I2V Architecture Extensions"
        CLIP_MODEL["clip_xlm_roberta_vit_h_14<br/>Visual Understanding"]
        CLIP_TOK["xlm-roberta-large<br/>Tokenizer"]
        CLIP_DTYPE["torch.float16<br/>Precision"]
    end
    
    subgraph "Transformer Configuration"
        DIM["dim: 5120<br/>Model Width"]
        FFN["ffn_dim: 13824<br/>Feed Forward"]
        HEADS["num_heads: 40<br/>Attention Heads"]
        LAYERS["num_layers: 40<br/>Depth"]
        PATCH["patch_size: (1, 2, 2)<br/>Spatial Tokenization"]
    end
    
    subgraph "Specialized Settings"
        QK_NORM["qk_norm: True<br/>Query-Key Normalization"]
        CROSS_NORM["cross_attn_norm: True<br/>Cross-Attention Norm"]
        WINDOW["window_size: (-1, -1)<br/>Global Attention"]
    end
    
    CLIP_MODEL --> DIM
    CLIP_TOK --> CLIP_MODEL
    CLIP_DTYPE --> CLIP_MODEL
```

Sources: [wan/configs/wan_i2v_14B.py:13-36]()

## Hardware Requirements

### Resource Requirements by Model Scale

| Model Scale | Minimum VRAM | Recommended Setup | Distributed Support |
|-------------|--------------|-------------------|-------------------|
| **1.3B** | 8GB | Single GPU (RTX 3080/4070+) | Optional |
| **14B** | 24GB+ | Multi-GPU or A100/H100 | Required for optimal performance |

### Memory Optimization Options

The system supports various memory optimization strategies:

- **CPU Offloading**: Available for all models through distributed processing
- **FSDP Sharding**: Full Sharded Data Parallel for 14B models
- **USP Strategy**: Unified Sequence Parallelism for memory efficiency
- **Model Partitioning**: Automatic distribution across available GPUs

Sources: [wan/configs/__init__.py:1-54](), [wan/configs/wan_i2v_14B.py:1-37]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [tests/test.sh](tests/test.sh)

</details>



The `generate.py` script provides a comprehensive command line interface for generating images and videos using the Wan2.1 system. This interface supports all core generation tasks including text-to-video, image-to-video, first-last-frame-to-video, text-to-image, and video editing (VACE). The CLI handles both single-GPU and multi-GPU distributed processing scenarios.

For web-based interactive interfaces, see [Gradio Web Interfaces](#5.1). For programmatic usage via Python APIs, see [API Reference](#9.3).

## Overview

The CLI entry point is located at the repository root as `generate.py`. It provides a unified interface for all Wan2.1 generation tasks through the `--task` parameter, with automatic configuration loading and model initialization based on the specified task type.

## CLI Workflow Architecture

```mermaid
graph TD
    CLI["generate.py"] --> PARSE["_parse_args()"]
    PARSE --> VALIDATE["_validate_args()"]
    VALIDATE --> GENERATE["generate()"]
    
    GENERATE --> LOGGING["_init_logging()"]
    GENERATE --> DIST_SETUP["Distributed Setup"]
    GENERATE --> PROMPT_EXT["Prompt Extension"]
    GENERATE --> MODEL_INIT["Model Pipeline Creation"]
    GENERATE --> INFERENCE["Generation Inference"]
    GENERATE --> SAVE["Output Saving"]
    
    DIST_SETUP --> TORCHRUN["torch.distributed"]
    DIST_SETUP --> XFUSER["xfuser.core.distributed"]
    
    PROMPT_EXT --> DASHSCOPE["DashScopePromptExpander"]
    PROMPT_EXT --> QWEN["QwenPromptExpander"]
    
    MODEL_INIT --> WANT2V["wan.WanT2V"]
    MODEL_INIT --> WANI2V["wan.WanI2V"]
    MODEL_INIT --> WANFLF2V["wan.WanFLF2V"]
    MODEL_INIT --> WANVACE["wan.WanVace"]
    
    SAVE --> CACHE_IMAGE["cache_image()"]
    SAVE --> CACHE_VIDEO["cache_video()"]
```

Sources: [generate.py:1-588]()

## Basic Usage

### Single GPU Execution

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir /path/to/checkpoints
```

### Multi-GPU Distributed Execution

```bash
torchrun --nproc_per_node=4 generate.py --task t2v-14B --size 1280*720 --ckpt_dir /path/to/checkpoints --dit_fsdp --t5_fsdp --ulysses_size 4
```

Sources: [generate.py:266-306](), [tests/test.sh:24-28]()

## Command Line Arguments

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--task` | str | `t2v-14B` | Task type: `t2v-1.3B`, `t2v-14B`, `t2i-14B`, `i2v-14B`, `flf2v-14B`, `vace-1.3B`, `vace-14B` |
| `--size` | str | `1280*720` | Output resolution in `width*height` format |
| `--ckpt_dir` | str | None | Path to model checkpoint directory |
| `--frame_num` | int | Auto | Number of frames to generate (4n+1 format) |
| `--save_file` | str | Auto | Output file path |

### Sampling Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--sample_solver` | str | `unipc` | Sampling solver: `unipc`, `dpm++` |
| `--sample_steps` | int | Auto | Number of sampling steps (50 for T2V, 40 for I2V) |
| `--sample_shift` | float | Auto | Sampling shift factor for flow matching |
| `--sample_guide_scale` | float | `5.0` | Classifier-free guidance scale |
| `--base_seed` | int | `-1` | Random seed for generation |

### Input Sources

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--prompt` | str | None | Text prompt for generation |
| `--image` | str | None | Input image path for I2V tasks |
| `--first_frame` | str | None | First frame image for FLF2V tasks |
| `--last_frame` | str | None | Last frame image for FLF2V tasks |
| `--src_video` | str | None | Source video for VACE tasks |
| `--src_mask` | str | None | Source mask for VACE tasks |
| `--src_ref_images` | str | None | Reference images for VACE (comma-separated) |

### Performance Optimization

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--offload_model` | bool | Auto | CPU offloading for memory optimization |
| `--ulysses_size` | int | `1` | Ulysses sequence parallelism degree |
| `--ring_size` | int | `1` | Ring attention parallelism degree |
| `--t5_fsdp` | bool | `False` | Enable FSDP for T5 text encoder |
| `--t5_cpu` | bool | `False` | Place T5 model on CPU |
| `--dit_fsdp` | bool | `False` | Enable FSDP for DiT model |

### Prompt Extension

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use_prompt_extend` | bool | `False` | Enable prompt enhancement |
| `--prompt_extend_method` | str | `local_qwen` | Method: `dashscope`, `local_qwen` |
| `--prompt_extend_model` | str | None | Model name for prompt extension |
| `--prompt_extend_target_lang` | str | `zh` | Target language: `zh`, `en` |

Sources: [generate.py:99-251]()

## Task-Specific Usage

### Task Type to Model Class Mapping

```mermaid
graph LR
    T2V_1_3B["t2v-1.3B"] --> WANT2V_CLASS["wan.WanT2V"]
    T2V_14B["t2v-14B"] --> WANT2V_CLASS
    T2I_14B["t2i-14B"] --> WANT2V_CLASS
    I2V_14B["i2v-14B"] --> WANI2V_CLASS["wan.WanI2V"]
    FLF2V_14B["flf2v-14B"] --> WANFLF2V_CLASS["wan.WanFLF2V"]
    VACE_1_3B["vace-1.3B"] --> WANVACE_CLASS["wan.WanVace"]
    VACE_14B["vace-14B"] --> WANVACE_CLASS
    
    WANT2V_CLASS --> WAN_CONFIGS["WAN_CONFIGS"]
    WANI2V_CLASS --> WAN_CONFIGS
    WANFLF2V_CLASS --> WAN_CONFIGS
    WANVACE_CLASS --> WAN_CONFIGS
```

Sources: [generate.py:321-555]()

### Text-to-Video (T2V)

```bash
# 1.3B model
python generate.py --task t2v-1.3B --size 480*832 --ckpt_dir /path/to/t2v-1.3B

# 14B model with prompt extension
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir /path/to/t2v-14B --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct"
```

Required: `--prompt` or uses default example prompt
Default sampling: 50 steps, shift=5.0

Sources: [generate.py:333-382](), [generate.py:23-31]()

### Text-to-Image (T2I)

```bash
python generate.py --task t2i-14B --size 1024*1024 --ckpt_dir /path/to/t2v-14B --frame_num 1
```

Required: `--prompt` or uses default example prompt
Constraint: `frame_num` must be 1

Sources: [generate.py:88-89](), [generate.py:32-34]()

### Image-to-Video (I2V)

```bash
python generate.py --task i2v-14B --size 832*480 --ckpt_dir /path/to/i2v-14B --image /path/to/input.jpg --prompt "Video description"
```

Required: `--image` and `--prompt`
Default sampling: 40 steps, shift=3.0 for portrait sizes

Sources: [generate.py:384-439](), [generate.py:35-40]()

### First-Last-Frame-to-Video (FLF2V)

```bash
python generate.py --task flf2v-14B --size 1280*720 --ckpt_dir /path/to/flf2v-14B --first_frame /path/to/first.png --last_frame /path/to/last.png --prompt "Animation description"
```

Required: `--first_frame`, `--last_frame`, and `--prompt`
Default sampling: shift=16

Sources: [generate.py:440-498](), [generate.py:41-48]()

### Video Editing (VACE)

```bash
python generate.py --task vace-1.3B --size 480*832 --ckpt_dir /path/to/vace-1.3B --src_ref_images "ref1.png,ref2.png" --prompt "Edit description"
```

Required: `--src_ref_images` and `--prompt`
Optional: `--src_video`, `--src_mask`
Default sampling: shift=16

Sources: [generate.py:499-553](), [generate.py:49-60]()

## Distributed Processing

### Argument Validation Flow

```mermaid
graph TD
    ARGS["Command Arguments"] --> VALIDATE["_validate_args()"]
    VALIDATE --> TASK_CHECK["Task in WAN_CONFIGS"]
    VALIDATE --> SIZE_CHECK["Size in SUPPORTED_SIZES"]
    VALIDATE --> SAMPLING_DEFAULTS["Set Sampling Defaults"]
    VALIDATE --> FRAME_DEFAULTS["Set Frame Defaults"]
    
    SAMPLING_DEFAULTS --> STEPS_DEFAULT["sample_steps: 50 for T2V, 40 for I2V"]
    SAMPLING_DEFAULTS --> SHIFT_DEFAULT["sample_shift: 5.0 base, 3.0 I2V portrait, 16 FLF2V/VACE"]
    
    FRAME_DEFAULTS --> FRAME_CHECK["frame_num: 1 for T2I, 81 for others"]
    FRAME_CHECK --> T2I_CONSTRAINT["T2I must have frame_num=1"]
    
    VALIDATE --> SEED_RANDOM["Generate random seed if base_seed < 0"]
```

Sources: [generate.py:64-97]()

### Single vs Multi-GPU Setup

The CLI automatically detects execution environment through environment variables:

- `RANK`: Process rank in distributed setup
- `WORLD_SIZE`: Total number of processes
- `LOCAL_RANK`: Local GPU device ID

For single GPU (`WORLD_SIZE=1`):
- No distributed initialization
- `offload_model` defaults to `True`
- FSDP and context parallel options disabled

For multi-GPU (`WORLD_SIZE>1`):
- Initializes `torch.distributed` with NCCL backend
- `offload_model` defaults to `False`
- Enables FSDP and context parallel options

Sources: [generate.py:267-294]()

### Context Parallelism Integration

When `ulysses_size > 1` or `ring_size > 1`:

```python
from xfuser.core.distributed import (
    init_distributed_environment,
    initialize_model_parallel,
)
```

Validates: `ulysses_size * ring_size == world_size`

Sources: [generate.py:292-305]()

## Prompt Extension Integration

### Prompt Extension Architecture

```mermaid
graph TD
    PROMPT_EXT["--use_prompt_extend"] --> METHOD_CHOICE["--prompt_extend_method"]
    METHOD_CHOICE --> DASHSCOPE_PATH["dashscope"]
    METHOD_CHOICE --> LOCAL_QWEN_PATH["local_qwen"]
    
    DASHSCOPE_PATH --> DASHSCOPE_EXPANDER["DashScopePromptExpander"]
    LOCAL_QWEN_PATH --> QWEN_EXPANDER["QwenPromptExpander"]
    
    DASHSCOPE_EXPANDER --> VL_DETECTION["is_vl check for i2v/flf2v"]
    QWEN_EXPANDER --> VL_DETECTION
    
    VL_DETECTION --> PROMPT_PROCESSING["Prompt Processing"]
    PROMPT_PROCESSING --> BROADCAST["Distributed Broadcast"]
    BROADCAST --> ENHANCED_PROMPT["Enhanced Prompt Output"]
```

Sources: [generate.py:307-320](), [generate.py:337-357]()

### DashScope Integration

```bash
# Requires DASH_API_KEY environment variable
python generate.py --task t2v-14B --use_prompt_extend --prompt_extend_method dashscope
```

### Local Qwen Integration

```bash
# Uses local Qwen model
python generate.py --task i2v-14B --use_prompt_extend --prompt_extend_method local_qwen --prompt_extend_model "Qwen/Qwen2.5-VL-3B-Instruct"
```

Sources: [generate.py:308-319]()

## Output Management

### Automatic File Naming

When `--save_file` is not specified, the CLI generates filenames using the pattern:
```
{task}_{size}_{ulysses_size}_{ring_size}_{formatted_prompt}_{timestamp}.{ext}
```

Where:
- `task`: Task identifier (e.g., `t2v-14B`)
- `size`: Resolution with `*` replaced by `x` on Windows
- `ulysses_size`, `ring_size`: Parallelism configuration
- `formatted_prompt`: First 50 characters of prompt with spaces/slashes replaced by underscores
- `timestamp`: `YYYYMMDD_HHMMSS` format
- `ext`: `.png` for T2I tasks, `.mp4` for video tasks

### Output Processing

Images are saved using `cache_image()` with tensor normalization from `(-1, 1)` range.
Videos are saved using `cache_video()` with FPS from model configuration.

Sources: [generate.py:557-581]()

## Example Commands

### Basic Generation Examples

```bash
# Text-to-Video 14B single GPU
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir /models/t2v-14B

# Image-to-Video multi-GPU with FSDP
torchrun --nproc_per_node=4 generate.py --task i2v-14B --size 832*480 --ckpt_dir /models/i2v-14B --dit_fsdp --t5_fsdp --ulysses_size 4 --image input.jpg

# First-Last-Frame-to-Video with prompt extension
python generate.py --task flf2v-14B --first_frame first.png --last_frame last.png --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct"

# VACE video editing
python generate.py --task vace-1.3B --src_ref_images "ref1.png,ref2.png" --prompt "Edit description" --ckpt_dir /models/vace-1.3B
```

Sources: [tests/test.sh:24-111]()

---

# Page: Prompt Extension

# Prompt Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/prompt_extend.py](wan/utils/prompt_extend.py)

</details>



The Prompt Extension system in Wan2.1 provides automatic enhancement of user prompts to improve video generation quality. It transforms simple, brief prompts into detailed, expressive descriptions that produce better results from the video generation models. The system supports both cloud-based and local model implementations, with specialized handling for text-only and vision-language scenarios.

For information about the core generation models that use these enhanced prompts, see [Core Generation Models](#6). For details on command-line usage of prompt extension features, see [Command Line Interface](#3).

## System Overview

The prompt extension system consists of two primary implementations that share a common interface but use different underlying technologies for prompt enhancement.

### Architecture Diagram

```mermaid
graph TB
    subgraph "User Input"
        USER_PROMPT["User Prompt"]
        INPUT_IMAGES["Input Images (Optional)"]
        LANG_PREF["Language Preference"]
    end
    
    subgraph "PromptExpander Interface"
        BASE_EXPANDER["PromptExpander"]
        DECIDE_PROMPT["decide_system_prompt()"]
        CALL_METHOD["__call__()"]
    end
    
    subgraph "DashScope Implementation"
        DASHSCOPE_EXPANDER["DashScopePromptExpander"]
        DASHSCOPE_EXTEND["extend()"]
        DASHSCOPE_EXTEND_IMG["extend_with_img()"]
        DASHSCOPE_API["DashScope API"]
    end
    
    subgraph "Local Qwen Implementation"
        QWEN_EXPANDER["QwenPromptExpander"]
        QWEN_EXTEND["extend()"]
        QWEN_EXTEND_IMG["extend_with_img()"]
        QWEN_MODELS["Local Qwen Models"]
    end
    
    subgraph "System Prompts"
        LM_ZH_SYS["LM_ZH_SYS_PROMPT"]
        LM_EN_SYS["LM_EN_SYS_PROMPT"]
        VL_ZH_SYS["VL_ZH_SYS_PROMPT"]
        VL_EN_SYS["VL_EN_SYS_PROMPT"]
        VL_ZH_MULTI["VL_ZH_SYS_PROMPT_FOR_MULTI_IMAGES"]
        VL_EN_MULTI["VL_EN_SYS_PROMPT_FOR_MULTI_IMAGES"]
    end
    
    subgraph "Output"
        PROMPT_OUTPUT["PromptOutput"]
        ENHANCED_PROMPT["Enhanced Prompt"]
        STATUS["Status & Metadata"]
    end
    
    USER_PROMPT --> CALL_METHOD
    INPUT_IMAGES --> CALL_METHOD
    LANG_PREF --> DECIDE_PROMPT
    
    BASE_EXPANDER --> DASHSCOPE_EXPANDER
    BASE_EXPANDER --> QWEN_EXPANDER
    
    CALL_METHOD --> DASHSCOPE_EXTEND
    CALL_METHOD --> DASHSCOPE_EXTEND_IMG
    CALL_METHOD --> QWEN_EXTEND
    CALL_METHOD --> QWEN_EXTEND_IMG
    
    DASHSCOPE_EXTEND --> DASHSCOPE_API
    DASHSCOPE_EXTEND_IMG --> DASHSCOPE_API
    QWEN_EXTEND --> QWEN_MODELS
    QWEN_EXTEND_IMG --> QWEN_MODELS
    
    DECIDE_PROMPT --> LM_ZH_SYS
    DECIDE_PROMPT --> LM_EN_SYS
    DECIDE_PROMPT --> VL_ZH_SYS
    DECIDE_PROMPT --> VL_EN_SYS
    DECIDE_PROMPT --> VL_ZH_MULTI
    DECIDE_PROMPT --> VL_EN_MULTI
    
    DASHSCOPE_EXTEND --> PROMPT_OUTPUT
    DASHSCOPE_EXTEND_IMG --> PROMPT_OUTPUT
    QWEN_EXTEND --> PROMPT_OUTPUT
    QWEN_EXTEND_IMG --> PROMPT_OUTPUT
    
    PROMPT_OUTPUT --> ENHANCED_PROMPT
    PROMPT_OUTPUT --> STATUS
```

Sources: [wan/utils/prompt_extend.py:1-648]()

## Core Components

### Base Classes and Interfaces

The system is built around a common interface that handles different modes of prompt enhancement:

- `PromptExpander` - Base class defining the interface for prompt expansion
- `PromptOutput` - Data class containing enhancement results and metadata
- `decide_system_prompt()` - Method that selects appropriate system prompts based on language and vision requirements

### System Prompt Selection Logic

```mermaid
graph LR
    subgraph "Input Flags"
        ZH_FLAG["Chinese Language (zh)"]
        VL_FLAG["Vision-Language (is_vl)"]
        MULTI_FLAG["Multiple Images"]
    end
    
    subgraph "Binary Encoding"
        TASK_TYPE["task_type = zh + (is_vl << 1) + (multi_images << 2)"]
    end
    
    subgraph "SYSTEM_PROMPT_TYPES Mapping"
        TYPE_000["0 (000): LM_EN_SYS_PROMPT"]
        TYPE_001["1 (001): LM_ZH_SYS_PROMPT"]
        TYPE_010["2 (010): VL_EN_SYS_PROMPT"]
        TYPE_011["3 (011): VL_ZH_SYS_PROMPT"]
        TYPE_110["6 (110): VL_EN_SYS_PROMPT_FOR_MULTI_IMAGES"]
        TYPE_111["7 (111): VL_ZH_SYS_PROMPT_FOR_MULTI_IMAGES"]
    end
    
    ZH_FLAG --> TASK_TYPE
    VL_FLAG --> TASK_TYPE
    MULTI_FLAG --> TASK_TYPE
    
    TASK_TYPE --> TYPE_000
    TASK_TYPE --> TYPE_001
    TASK_TYPE --> TYPE_010
    TASK_TYPE --> TYPE_011
    TASK_TYPE --> TYPE_110
    TASK_TYPE --> TYPE_111
```

Sources: [wan/utils/prompt_extend.py:142-149](), [wan/utils/prompt_extend.py:183-187]()

### DashScope Implementation

The `DashScopePromptExpander` class provides cloud-based prompt enhancement using Alibaba's DashScope API:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `api_key` | Authentication for DashScope API | Set via parameter or `DASH_API_KEY` environment variable |
| `model_name` | Model selection | Default: `qwen-plus` (text), `qwen-vl-max` (vision) |
| `max_image_size` | Image processing limit | Default: 512×512 pixels |
| `retry_times` | Failure recovery | Default: 4 retry attempts |

**Key Methods:**
- `extend()` - Text-only prompt enhancement [wan/utils/prompt_extend.py:252-286]()
- `extend_with_img()` - Vision-language prompt enhancement [wan/utils/prompt_extend.py:288-361]()

### Local Qwen Implementation

The `QwenPromptExpander` class provides local model-based prompt enhancement:

| Model Name | Hugging Face Path | Purpose |
|------------|------------------|---------|
| `QwenVL2.5_3B` | `Qwen/Qwen2.5-VL-3B-Instruct` | Vision-language (lightweight) |
| `QwenVL2.5_7B` | `Qwen/Qwen2.5-VL-7B-Instruct` | Vision-language (balanced) |
| `Qwen2.5_3B` | `Qwen/Qwen2.5-3B-Instruct` | Text-only (lightweight) |
| `Qwen2.5_7B` | `Qwen/Qwen2.5-7B-Instruct` | Text-only (balanced) |
| `Qwen2.5_14B` | `Qwen/Qwen2.5-14B-Instruct` | Text-only (high-quality) |

**Key Methods:**
- `extend()` - Text-only enhancement using local models [wan/utils/prompt_extend.py:433-462]()
- `extend_with_img()` - Vision-language enhancement with image processing [wan/utils/prompt_extend.py:464-523]()

Sources: [wan/utils/prompt_extend.py:365-371](), [wan/utils/prompt_extend.py:373-431]()

## System Prompts

The system uses carefully crafted prompts to guide the enhancement process. Each prompt is designed for specific scenarios:

### Language Model Prompts

**Chinese System Prompt (`LM_ZH_SYS_PROMPT`):**
- Targets 80-100 character enhanced prompts
- Emphasizes natural motion and camera movements
- Preserves original meaning while adding visual details
- Includes style guidance for appropriate visual aesthetics

**English System Prompt (`LM_EN_SYS_PROMPT`):**
- Similar structure to Chinese version
- Adapted for English language output
- Maintains same enhancement principles

### Vision-Language Prompts

**Image-Enhanced Prompts (`VL_ZH_SYS_PROMPT`, `VL_EN_SYS_PROMPT`):**
- Analyzes input images for style and content
- Integrates image details with text prompts
- Emphasizes photo-specific elements (clothing, backgrounds, poses)

**Multi-Image Prompts (`VL_ZH_SYS_PROMPT_FOR_MULTI_IMAGES`, `VL_EN_SYS_PROMPT_FOR_MULTI_IMAGES`):**
- Handles first-frame and last-frame image pairs
- Emphasizes potential transitions and movements
- Includes camera movement descriptions

Sources: [wan/utils/prompt_extend.py:23-40](), [wan/utils/prompt_extend.py:41-56](), [wan/utils/prompt_extend.py:59-77](), [wan/utils/prompt_extend.py:79-97]()

## Usage Patterns

### Basic Text Enhancement

```python
# DashScope API usage
expander = DashScopePromptExpander(model_name="qwen-plus")
result = expander(prompt="A cat sitting", tar_lang="zh")

# Local Qwen model usage
expander = QwenPromptExpander(model_name="Qwen2.5_14B", device=0)
result = expander(prompt="A cat sitting", tar_lang="en")
```

### Vision-Language Enhancement

```python
# Single image enhancement
expander = DashScopePromptExpander(model_name="qwen-vl-max", is_vl=True)
result = expander(prompt="A person walking", image="path/to/image.jpg", tar_lang="zh")

# Multiple image enhancement (for frame interpolation)
images = ["first_frame.jpg", "last_frame.jpg"]
result = expander(prompt="Camera movement", image=images, tar_lang="zh")
```

### Data Flow for Enhancement Process

```mermaid
sequenceDiagram
    participant USER as "User"
    participant EXPANDER as "PromptExpander"
    participant PROCESSOR as "Image Processor"
    participant MODEL as "LLM/VLM"
    participant OUTPUT as "PromptOutput"
    
    USER->>EXPANDER: "prompt, image, tar_lang"
    EXPANDER->>EXPANDER: "decide_system_prompt()"
    
    alt Has Images
        EXPANDER->>PROCESSOR: "process images"
        PROCESSOR->>PROCESSOR: "resize, convert format"
        PROCESSOR-->>EXPANDER: "processed images"
        EXPANDER->>MODEL: "extend_with_img()"
    else Text Only
        EXPANDER->>MODEL: "extend()"
    end
    
    MODEL->>MODEL: "generate enhanced prompt"
    MODEL-->>EXPANDER: "enhanced text"
    EXPANDER->>OUTPUT: "create PromptOutput"
    OUTPUT-->>USER: "enhanced prompt + metadata"
```

Sources: [wan/utils/prompt_extend.py:189-210](), [wan/utils/prompt_extend.py:297-353]()

## Configuration and Environment

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `DASH_API_KEY` | DashScope API authentication | Required for DashScope usage |
| `DASH_API_URL` | DashScope API endpoint | `https://dashscope.aliyuncs.com/api/v1` |

### Model Configuration

**DashScope Models:**
- Text enhancement: `qwen-plus`
- Vision-language: `qwen-vl-max`

**Local Qwen Models:**
- Memory requirements vary by model size
- Support for AWQ quantized versions for reduced memory usage
- Flash Attention 2 support for improved performance

### Hardware Requirements

**Local Qwen Models (VRAM Requirements):**
- `Qwen2.5-3B-Instruct`: ~6GB VRAM
- `Qwen2.5-7B-Instruct`: ~14GB VRAM  
- `Qwen2.5-14B-Instruct`: ~29GB VRAM
- `Qwen2.5-VL-3B-Instruct`: ~9GB VRAM
- `Qwen2.5-VL-7B-Instruct`: ~15GB VRAM
- AWQ quantized versions: ~50% memory reduction

Sources: [wan/utils/prompt_extend.py:234-245](), [wan/utils/prompt_extend.py:534-535](), [wan/utils/prompt_extend.py:569-571]()

## Error Handling and Reliability

The system includes comprehensive error handling:

- **Retry Logic**: DashScope requests retry up to 4 times on failure
- **Fallback Behavior**: Returns original prompt with error status on complete failure
- **Device Management**: Automatic GPU/CPU memory management for local models
- **Image Processing**: Automatic image resizing and format conversion

The `PromptOutput` class provides detailed status information including success/failure status, original and enhanced prompts, seed values, and error messages for debugging.

Sources: [wan/utils/prompt_extend.py:152-162](), [wan/utils/prompt_extend.py:261-286](), [wan/utils/prompt_extend.py:336-361]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)

</details>



This document covers the various user interfaces available in the Wan2.1 video generation system. It describes the command line interface, web-based Gradio interfaces, and external integrations that allow users to interact with the Wan2.1 models for text-to-video, image-to-video, and other generation tasks.

For information about the underlying model architectures and generation algorithms, see [Core Generation Models](#6). For details about the command line interface specifically, see [Command Line Interface](#3). For prompt enhancement features, see [Prompt Extension](#4).

## Interface Architecture Overview

The Wan2.1 system provides multiple user interfaces that all access the same underlying model components but offer different interaction paradigms for various use cases.

### User Interface Ecosystem

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["generate.py CLI"]
        GRADIO_T2V["gradio/t2v_*_singleGPU.py"]
        GRADIO_I2V["gradio/i2v_14B_singleGPU.py"]
        GRADIO_FLF2V["gradio/flf2v_14B_singleGPU.py"]
        GRADIO_VACE["gradio/vace.py"]
        GRADIO_T2I["gradio/t2i_14B_singleGPU.py"]
        DIFFUSERS["WanPipeline / WanImageToVideoPipeline"]
        COMFYUI["ComfyUI Nodes"]
    end
    
    subgraph "Core Model Classes"
        WAN_T2V["wan.WanT2V"]
        WAN_I2V["wan.WanI2V"]
        WAN_FLF2V["wan.WanFLF2V"]
        WAN_VACE["wan.WanVace"]
    end
    
    subgraph "Configuration System"
        WAN_CONFIGS["WAN_CONFIGS"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS"]
    end
    
    subgraph "Prompt Enhancement"
        DASH_EXPANDER["DashScopePromptExpander"]
        QWEN_EXPANDER["QwenPromptExpander"]
    end
    
    CLI --> WAN_T2V
    CLI --> WAN_I2V
    CLI --> WAN_FLF2V
    CLI --> WAN_VACE
    
    GRADIO_T2V --> WAN_T2V
    GRADIO_I2V --> WAN_I2V
    GRADIO_FLF2V --> WAN_FLF2V
    GRADIO_VACE --> WAN_VACE
    GRADIO_T2I --> WAN_T2V
    
    DIFFUSERS --> WAN_T2V
    DIFFUSERS --> WAN_I2V
    
    WAN_T2V --> WAN_CONFIGS
    WAN_I2V --> WAN_CONFIGS
    WAN_FLF2V --> WAN_CONFIGS
    WAN_VACE --> WAN_CONFIGS
    
    GRADIO_I2V --> MAX_AREA_CONFIGS
    GRADIO_T2V --> MAX_AREA_CONFIGS
    
    CLI --> DASH_EXPANDER
    CLI --> QWEN_EXPANDER
    GRADIO_T2V --> DASH_EXPANDER
    GRADIO_I2V --> DASH_EXPANDER
    GRADIO_T2I --> QWEN_EXPANDER
```

Sources: [README.md:1-668](), [gradio/i2v_14B_singleGPU.py:1-289](), [gradio/t2i_14B_singleGPU.py:1-207]()

### Interface Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        USER_INPUT["User Input"]
        PROMPT_ENHANCE["Prompt Enhancement"]
        MEDIA_UPLOAD["Media Upload"]
    end
    
    subgraph "Interface Layer"
        GRADIO_INTERFACE["Gradio Interface Functions"]
        CLI_PARSER["CLI Argument Parser"]
        DIFFUSERS_PIPELINE["Diffusers Pipeline"]
    end
    
    subgraph "Model Execution"
        WAN_MODEL_INSTANCE["wan.WanT2V/WanI2V/WanFLF2V/WanVace"]
        GENERATE_METHOD["model.generate()"]
        CACHE_UTILS["cache_video() / cache_image()"]
    end
    
    subgraph "Output Processing"
        OUTPUT_FILE["Generated Video/Image Files"]
        GRADIO_DISPLAY["Gradio Display Components"]
    end
    
    USER_INPUT --> PROMPT_ENHANCE
    USER_INPUT --> MEDIA_UPLOAD
    PROMPT_ENHANCE --> GRADIO_INTERFACE
    MEDIA_UPLOAD --> GRADIO_INTERFACE
    USER_INPUT --> CLI_PARSER
    USER_INPUT --> DIFFUSERS_PIPELINE
    
    GRADIO_INTERFACE --> WAN_MODEL_INSTANCE
    CLI_PARSER --> WAN_MODEL_INSTANCE
    DIFFUSERS_PIPELINE --> WAN_MODEL_INSTANCE
    
    WAN_MODEL_INSTANCE --> GENERATE_METHOD
    GENERATE_METHOD --> CACHE_UTILS
    CACHE_UTILS --> OUTPUT_FILE
    OUTPUT_FILE --> GRADIO_DISPLAY
```

Sources: [gradio/i2v_14B_singleGPU.py:101-146](), [gradio/t2i_14B_singleGPU.py:35-61]()

## Command Line Interface

The primary command line interface is provided through `generate.py`, which supports all generation tasks with comprehensive parameter control.

### CLI Task Configuration

| Task | Model Class | Supported Resolutions | Configuration Key |
|------|-------------|----------------------|------------------|
| `t2v-14B` | `wan.WanT2V` | 480P, 720P | `WAN_CONFIGS['t2v-14B']` |
| `t2v-1.3B` | `wan.WanT2V` | 480P | `WAN_CONFIGS['t2v-1.3B']` |
| `i2v-14B` | `wan.WanI2V` | 480P, 720P | `WAN_CONFIGS['i2v-14B']` |
| `flf2v-14B` | `wan.WanFLF2V` | 720P | `WAN_CONFIGS['flf2v-14B']` |
| `vace-14B` | `wan.WanVace` | 480P, 720P | `WAN_CONFIGS['vace-14B']` |
| `vace-1.3B` | `wan.WanVace` | 480P | `WAN_CONFIGS['vace-1.3B']` |
| `t2i-14B` | `wan.WanT2V` | Various | `WAN_CONFIGS['t2i-14B']` |

### CLI Usage Examples

Basic text-to-video generation:
```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --prompt "Two anthropomorphic cats in comfy boxing gear"
```

Multi-GPU inference with distributed computing:
```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --ulysses_size 8
```

Sources: [README.md:124-196](), [README.md:304-318]()

## Gradio Web Interfaces

The Gradio interfaces provide user-friendly web applications for interactive video generation. Each interface is specialized for specific generation tasks.

### Gradio Interface Components

```mermaid
graph TD
    subgraph "Gradio Interface Structure"
        GRADIO_APP["gr.Blocks() Application"]
        INPUT_COMPONENTS["Input Components"]
        ADVANCED_OPTIONS["Advanced Options Accordion"]
        GENERATE_BUTTON["Generate Button"]
        OUTPUT_DISPLAY["Output Display"]
    end
    
    subgraph "Input Processing Functions"
        LOAD_MODEL["load_model()"]
        PROMPT_ENC["prompt_enc()"]
        GENERATION_FUNC["*_generation()"]
    end
    
    subgraph "Model Management"
        GLOBAL_MODEL_VAR["Global Model Variables"]
        MODEL_LOADING["Model Loading/Switching"]
        MEMORY_MANAGEMENT["gc.collect()"]
    end
    
    INPUT_COMPONENTS --> LOAD_MODEL
    INPUT_COMPONENTS --> PROMPT_ENC
    GENERATE_BUTTON --> GENERATION_FUNC
    
    LOAD_MODEL --> GLOBAL_MODEL_VAR
    LOAD_MODEL --> MODEL_LOADING
    LOAD_MODEL --> MEMORY_MANAGEMENT
    
    PROMPT_ENC --> GENERATION_FUNC
    GENERATION_FUNC --> OUTPUT_DISPLAY
```

Sources: [gradio/i2v_14B_singleGPU.py:28-84](), [gradio/i2v_14B_singleGPU.py:149-238]()

### Available Gradio Interfaces

| Interface File | Purpose | Model Support | Key Features |
|---------------|---------|---------------|--------------|
| `gradio/t2v_*_singleGPU.py` | Text-to-Video | T2V-14B, T2V-1.3B | Resolution selection, prompt enhancement |
| `gradio/i2v_14B_singleGPU.py` | Image-to-Video | I2V-14B | Multi-resolution support, image upload |
| `gradio/flf2v_14B_singleGPU.py` | First-Last-Frame-to-Video | FLF2V-14B | Dual frame upload, interpolation |
| `gradio/vace.py` | Video Creation and Editing | VACE-14B, VACE-1.3B | Multi-GPU support, video editing |
| `gradio/t2i_14B_singleGPU.py` | Text-to-Image | T2I-14B | Image generation, resolution control |

### Gradio Interface Features

Common features across all Gradio interfaces:

- **Prompt Enhancement**: Integration with `DashScopePromptExpander` and `QwenPromptExpander`
- **Advanced Options**: Configurable sampling steps, guide scale, shift scale, and seed
- **Model Management**: Dynamic model loading with memory management
- **Output Caching**: Automatic video/image caching using `cache_video()` and `cache_image()`

Example prompt enhancement implementation:
```python
def prompt_enc(prompt, img, tar_lang):
    global prompt_expander
    prompt_output = prompt_expander(prompt, image=img, tar_lang=tar_lang.lower())
    return prompt_output.prompt if prompt_output.status else prompt
```

Sources: [gradio/i2v_14B_singleGPU.py:87-99](), [gradio/t2i_14B_singleGPU.py:26-33]()

## Diffusers Integration

Wan2.1 models are integrated with the Hugging Face Diffusers library through specialized pipeline classes.

### Diffusers Pipeline Classes

| Pipeline Class | Purpose | Model Support | Key Parameters |
|---------------|---------|---------------|----------------|
| `WanPipeline` | Text-to-Video | T2V-14B, T2V-1.3B | `flow_shift`, `UniPCMultistepScheduler` |
| `WanImageToVideoPipeline` | Image-to-Video | I2V-14B | `CLIPVisionModel`, `AutoencoderKLWan` |

### Diffusers Usage Pattern

Text-to-Video with Diffusers:
```python
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler

model_id = "Wan-AI/Wan2.1-T2V-14B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae")
scheduler = UniPCMultistepScheduler(prediction_type='flow_prediction', use_flow_sigmas=True)
pipe = WanPipeline.from_pretrained(model_id, vae=vae, scheduler=scheduler)
```

Image-to-Video with Diffusers:
```python
from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
from transformers import CLIPVisionModel

model_id = "Wan-AI/Wan2.1-I2V-14B-720P-Diffusers"
image_encoder = CLIPVisionModel.from_pretrained(model_id, subfolder="image_encoder")
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae")
pipe = WanImageToVideoPipeline.from_pretrained(model_id, vae=vae, image_encoder=image_encoder)
```

Sources: [README.md:225-253](), [README.md:337-377]()

## ComfyUI Integration

Wan2.1 models are integrated with ComfyUI through custom nodes, enabling node-based workflow creation for video generation.

### ComfyUI Node Support

| Task | Node Type | Status | Documentation |
|------|-----------|--------|---------------|
| Text-to-Video | T2V Nodes | ✅ Available | ComfyUI Examples |
| Image-to-Video | I2V Nodes | ✅ Available | ComfyUI Examples |
| Video Editing | VACE Nodes | ✅ Available | ComfyUI Integration |
| First-Last-Frame | FLF2V Nodes | 🔄 In Progress | Planned |

ComfyUI integration allows users to create complex workflows by connecting nodes visually, combining Wan2.1 models with other image and video processing tools.

Sources: [README.md:34](), [README.md:76]()

## Interface Selection Guidelines

### Use Case Recommendations

| Use Case | Recommended Interface | Advantages |
|----------|----------------------|------------|
| Batch Processing | Command Line Interface | Scriptable, multi-GPU support, parameter control |
| Interactive Experimentation | Gradio Web Interfaces | User-friendly, real-time feedback, prompt enhancement |
| Programmatic Integration | Diffusers Pipeline | Pythonic API, HuggingFace ecosystem, customizable |
| Visual Workflow Creation | ComfyUI | Node-based, visual workflow, extensible |
| Production Deployment | Command Line + Diffusers | Scalable, automated, performance optimized |

### Performance Considerations

- **Single GPU**: Gradio interfaces with `offload_model=True` for memory optimization
- **Multi-GPU**: Command line interface with FSDP and USP for distributed processing
- **Consumer Hardware**: T2V-1.3B models with CPU offloading (`--t5_cpu`, `--offload_model True`)
- **High-end Hardware**: T2V-14B and I2V-14B models with full GPU utilization

Sources: [README.md:167-171](), [README.md:583-597]()

## Configuration Management

All interfaces share common configuration systems for model parameters and generation settings.

### Configuration Files and Classes

- `WAN_CONFIGS`: Model architecture configurations for different tasks
- `MAX_AREA_CONFIGS`: Resolution and area limits for different model variants
- Prompt extension configurations for `DashScopePromptExpander` and `QwenPromptExpander`

### Model Loading Pattern

```python
cfg = WAN_CONFIGS['task-model']
model = wan.WanT2V(
    config=cfg,
    checkpoint_dir=checkpoint_path,
    device_id=device_id,
    rank=rank,
    t5_fsdp=use_t5_fsdp,
    dit_fsdp=use_dit_fsdp,
    use_usp=use_usp_parallelism
)
```

This pattern is consistent across all interfaces, ensuring uniform model initialization and configuration management.

Sources: [gradio/i2v_14B_singleGPU.py:47-56](), [gradio/t2i_14B_singleGPU.py:193-202]()

---

# Page: Gradio Web Interfaces

# Gradio Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)
- [gradio/vace.py](gradio/vace.py)

</details>



This document covers the Gradio-based web interfaces provided in the Wan2.1 system for interactive video and image generation. These interfaces provide user-friendly web UIs that wrap the core generation models, allowing users to generate content through browser-based forms rather than command-line interfaces.

For information about command-line usage, see [Command Line Interface](#3). For details about the underlying generation models, see [Core Generation Models](#6). For programmatic integration, see [Diffusers Integration](#5.2).

## Available Interfaces

The Wan2.1 system provides several specialized Gradio interfaces, each targeting different generation tasks:

| Interface | File | Model | Purpose |
|-----------|------|-------|---------|
| VACE | `gradio/vace.py` | `WanVace`/`WanVaceMP` | Video creation and editing |
| I2V | `gradio/i2v_14B_singleGPU.py` | `WanI2V` | Image-to-video generation |
| T2I | `gradio/t2i_14B_singleGPU.py` | `WanT2V` | Text-to-image generation |
| T2V | `gradio/t2v_*_singleGPU.py` | `WanT2V` | Text-to-video generation |
| FLF2V | `gradio/flf2v_14B_singleGPU.py` | `WanFLF2V` | First-last-frame-to-video |

**Interface Architecture Overview**

```mermaid
graph TD
    subgraph "Gradio Web Interfaces"
        VACE_UI["VACEInference"]
        I2V_UI["i2v_14B_singleGPU"]
        T2I_UI["t2i_14B_singleGPU"]
        T2V_UI["t2v_*_singleGPU"]
        FLF2V_UI["flf2v_14B_singleGPU"]
    end
    
    subgraph "Core Models"
        WanVace["WanVace/WanVaceMP"]
        WanI2V["WanI2V"]
        WanT2V["WanT2V"]
        WanFLF2V["WanFLF2V"]
    end
    
    subgraph "Prompt Enhancement"
        DashScope["DashScopePromptExpander"]
        QwenLocal["QwenPromptExpander"]
    end
    
    subgraph "Output Processing"
        CacheVideo["cache_video"]
        CacheImage["cache_image"]
        ImageIO["imageio.get_writer"]
    end
    
    VACE_UI --> WanVace
    I2V_UI --> WanI2V
    T2I_UI --> WanT2V
    T2V_UI --> WanT2V
    FLF2V_UI --> WanFLF2V
    
    I2V_UI --> DashScope
    I2V_UI --> QwenLocal
    T2I_UI --> DashScope
    T2I_UI --> QwenLocal
    
    VACE_UI --> ImageIO
    I2V_UI --> CacheVideo
    T2I_UI --> CacheImage
```

Sources: [gradio/vace.py:1-350](), [gradio/i2v_14B_singleGPU.py:1-289](), [gradio/t2i_14B_singleGPU.py:1-207]()

## Common Architecture Patterns

All Gradio interfaces in the system follow similar architectural patterns:

**Interface Lifecycle Pattern**

```mermaid
graph LR
    subgraph "Initialization"
        ArgParse["argparse.ArgumentParser"]
        ModelLoad["Model Loading"]
        PromptExpander["Prompt Expander Init"]
    end
    
    subgraph "UI Creation"
        GradioBlocks["gr.Blocks"]
        CreateUI["create_ui()"]
        SetCallbacks["set_callbacks()"]
    end
    
    subgraph "Request Processing"
        UserInput["User Input"]
        Generate["generate()"]
        ModelInference["Model Inference"]
        OutputCache["Output Caching"]
    end
    
    ArgParse --> ModelLoad
    ModelLoad --> PromptExpander
    PromptExpander --> GradioBlocks
    GradioBlocks --> CreateUI
    CreateUI --> SetCallbacks
    SetCallbacks --> UserInput
    UserInput --> Generate
    Generate --> ModelInference
    ModelInference --> OutputCache
```

Sources: [gradio/vace.py:289-350](), [gradio/i2v_14B_singleGPU.py:272-289](), [gradio/t2i_14B_singleGPU.py:177-207]()

### Model Loading Strategy

Each interface implements lazy model loading to optimize memory usage:

- **Single GPU interfaces**: Load one model variant at a time, with garbage collection between switches
- **Multi-GPU interfaces**: Support distributed loading with `WanVaceMP` and USP parameters
- **Resolution-specific loading**: I2V interface supports switching between 720P and 480P model variants

[gradio/i2v_14B_singleGPU.py:28-84]() demonstrates the model switching pattern with the `load_model()` function.

### Prompt Enhancement Integration

Most interfaces integrate prompt enhancement capabilities:

```python
prompt_expander = DashScopePromptExpander(model_name=args.prompt_extend_model, is_vl=True)
# or
prompt_expander = QwenPromptExpander(model_name=args.prompt_extend_model, is_vl=True, device=0)
```

The `prompt_enc()` function in [gradio/i2v_14B_singleGPU.py:87-99]() shows the integration pattern.

## VACE Interface

The VACE (Video Creation and Editing) interface provides comprehensive video editing capabilities through the `VACEInference` class.

### Key Components

**UI Elements**
- Source video upload (`src_video`)
- Source mask upload (`src_mask`)  
- Reference image uploads (`src_ref_image_1`, `src_ref_image_2`, `src_ref_image_3`)
- Prompt and negative prompt inputs
- Parameter controls (shift_scale, sample_steps, context_scale, guide_scale)
- Resolution and frame rate controls

**Processing Pipeline**
[gradio/vace.py:211-265]() implements the generation pipeline:

1. Parameter validation and conversion
2. Source preparation via `pipe.prepare_source()`
3. Video generation via `pipe.generate()`
4. Output processing and caching with `imageio`

### Multi-GPU Support

The VACE interface supports both single and multi-GPU configurations:

```python
if not args.mp:
    self.pipe = WanVace(config=WAN_CONFIGS[cfg.model_name], ...)
else:
    self.pipe = WanVaceMP(config=WAN_CONFIGS[cfg.model_name], 
                         use_usp=True, ulysses_size=cfg.ulysses_size, ...)
```

[gradio/vace.py:52-68]() shows the conditional initialization pattern.

Sources: [gradio/vace.py:40-287]()

## Image-to-Video Interface

The I2V interface supports resolution-adaptive video generation with dynamic model loading.

### Resolution Management

**Model Variants**
- 720P model: Uses `MAX_AREA_CONFIGS['720*1280']`
- 480P model: Uses `MAX_AREA_CONFIGS['480*832']`

**Dynamic Loading**
[gradio/i2v_14B_singleGPU.py:28-84]() implements resolution-based model switching:

```python
def load_model(value):
    global wan_i2v_480P, wan_i2v_720P
    if value == '720P':
        # Load 720P model, cleanup 480P
    elif value == '480P':  
        # Load 480P model, cleanup 720P
```

### Generation Pipeline

[gradio/i2v_14B_singleGPU.py:101-146]() shows the generation workflow:

1. Resolution validation
2. Model selection based on resolution
3. Video generation with appropriate `max_area` parameter
4. Output caching via `cache_video()`

Sources: [gradio/i2v_14B_singleGPU.py:1-289]()

## Text-to-Image Interface

The T2I interface provides image generation capabilities using the `WanT2V` model in single-frame mode.

### Resolution Options

Supports multiple aspect ratios:
- `720*1280`, `1280*720` (16:9)
- `960*960` (1:1)
- `1088*832`, `832*1088` (4:3)
- `480*832`, `832*480` (9:16)
- `624*624`, `704*544`, `544*704` (custom)

### Generation Process

[gradio/t2i_14B_singleGPU.py:35-61]() implements single-frame generation:

```python
def t2i_generation(txt2img_prompt, resolution, sd_steps, guide_scale, shift_scale, seed, n_prompt):
    W, H = int(resolution.split("*")[0]), int(resolution.split("*")[1])
    video = wan_t2i.generate(txt2img_prompt, size=(W, H), frame_num=1, ...)
    cache_image(tensor=video.squeeze(1)[None], ...)
```

Sources: [gradio/t2i_14B_singleGPU.py:1-207]()

## Configuration and Deployment

### Command Line Arguments

Common arguments across interfaces:

| Argument | Purpose | Example |
|----------|---------|---------|
| `--server_port` | Gradio server port | `7860` |
| `--server_name` | Server binding address | `0.0.0.0` |
| `--ckpt_dir` | Model checkpoint directory | `models/Wan2.1-I2V-14B/` |
| `--prompt_extend_method` | Prompt enhancement method | `dashscope`/`local_qwen` |
| `--mp` | Enable multi-GPU mode | Flag |
| `--ulysses_size` | Ulysses parallelism size | `1` |
| `--ring_size` | Ring attention parallelism size | `1` |

### Launch Configuration

Standard launch pattern:
```python
demo = gradio_interface()
demo.launch(server_name="0.0.0.0", share=False, server_port=7860)
```

VACE interface includes additional security settings:
```python
demo.queue(status_update_rate=1).launch(
    server_name=args.server_name,
    server_port=args.server_port,
    allowed_paths=[args.save_dir],
    show_error=True,
    debug=True
)
```

[gradio/vace.py:343-349]() shows the advanced launch configuration.

## Usage Patterns

### Shared Gallery System

The VACE interface implements a shared gallery system using `FixedSizeQueue`:

```python
class FixedSizeQueue:
    def __init__(self, max_size):
        self.max_size = max_size
        self.queue = []
    
    def add(self, item):
        self.queue.insert(0, item)
        if len(self.queue) > self.max_size:
            self.queue.pop()
```

[gradio/vace.py:22-37]() defines the queue implementation for managing recent generations.

### Memory Management

Interfaces implement explicit memory management for model switching:

```python
del wan_i2v_480P
gc.collect()
wan_i2v_480P = None
```

[gradio/i2v_14B_singleGPU.py:42-44]() shows the cleanup pattern used during model switching.

Sources: [gradio/vace.py:22-37](), [gradio/i2v_14B_singleGPU.py:42-44](), [gradio/vace.py:343-349]()

---

# Page: Text-to-Video Interface

# Text-to-Video Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/t2v_1.3B_singleGPU.py](gradio/t2v_1.3B_singleGPU.py)
- [gradio/t2v_14B_singleGPU.py](gradio/t2v_14B_singleGPU.py)

</details>



This document covers the Gradio-based web interface for text-to-video generation in Wan2.1. The interface provides an interactive web application for generating videos from text prompts using the WanT2V models.

For information about other video generation interfaces, see [Image-to-Video Interface](#5.1.2), [First-Last-Frame-to-Video Interface](#5.1.3), and [Video Creation and Editing Interface](#5.1.4). For programmatic usage, see [Diffusers Integration](#5.2).

## Interface Overview

The text-to-video interface consists of two main implementations supporting different model sizes: a 1.3B parameter model and a 14B parameter model. Both interfaces share the same layout and functionality but differ in their model configurations and supported resolutions.

### Interface Layout

```mermaid
graph TB
    subgraph "User Input Panel"
        PROMPT[txt2vid_prompt<br/>"Textbox"]
        LANG[tar_lang<br/>"Radio: ZH/EN"]
        ENHANCE[run_p_button<br/>"Prompt Enhance"]
    end
    
    subgraph "Advanced Options"
        RESOLUTION[resolution<br/>"Dropdown"]
        STEPS[sd_steps<br/>"Slider: 1-1000"]
        GUIDE[guide_scale<br/>"Slider: 0-20"]
        SHIFT[shift_scale<br/>"Slider: 0-20"]
        SEED[seed<br/>"Slider: -1-2147483647"]
        NPROMPT[n_prompt<br/>"Textbox"]
    end
    
    subgraph "Generation Control"
        GENERATE[run_t2v_button<br/>"Generate Video"]
        OUTPUT[result_gallery<br/>"Video Display"]
    end
    
    PROMPT --> ENHANCE
    ENHANCE --> PROMPT
    GENERATE --> OUTPUT
    
    PROMPT --> GENERATE
    RESOLUTION --> GENERATE
    STEPS --> GENERATE
    GUIDE --> GENERATE
    SHIFT --> GENERATE
    SEED --> GENERATE
    NPROMPT --> GENERATE
```

Sources: [gradio/t2v_1.3B_singleGPU.py:75-135](), [gradio/t2v_14B_singleGPU.py:75-135]()

## Model Variants

The interface supports two model variants with different capabilities and resource requirements:

| Model | Resolution Options | Default Guide Scale | Default Shift Scale | Configuration |
|-------|-------------------|-------------------|-------------------|---------------|
| T2V-1.3B | 480×832, 832×480, 624×624, 704×544, 544×704 | 6.0 | 8.0 | `WAN_CONFIGS['t2v-1.3B']` |
| T2V-14B | 720×1280, 1280×720, 960×960, 1088×832, 832×1088, 480×832, 832×480, 624×624, 704×544, 544×704 | 5.0 | 5.0 | `WAN_CONFIGS['t2v-14B']` |

Sources: [gradio/t2v_1.3B_singleGPU.py:88-97](), [gradio/t2v_14B_singleGPU.py:88-96](), [gradio/t2v_1.3B_singleGPU.py:195](), [gradio/t2v_14B_singleGPU.py:193]()

## Generation Parameters

### Core Parameters

| Parameter | Type | Range | Default | Description |
|-----------|------|--------|---------|-------------|
| `txt2vid_prompt` | Text | - | - | Primary text prompt for video generation |
| `resolution` | Dropdown | Model-specific | Varies | Output video resolution (Width×Height) |
| `sd_steps` | Slider | 1-1000 | 50 | Number of diffusion sampling steps |
| `guide_scale` | Slider | 0-20 | Model-specific | Classifier-free guidance scale |
| `shift_scale` | Slider | 0-20 | Model-specific | Shift parameter for sampling |
| `seed` | Slider | -1-2147483647 | -1 | Random seed for reproducibility |
| `n_prompt` | Text | - | - | Negative prompt to avoid unwanted content |

### Prompt Enhancement Parameters

| Parameter | Type | Options | Default | Description |
|-----------|------|---------|---------|-------------|
| `tar_lang` | Radio | ZH, EN | ZH | Target language for prompt enhancement |
| `prompt_extend_method` | CLI Arg | dashscope, local_qwen | local_qwen | Method for prompt enhancement |
| `prompt_extend_model` | CLI Arg | String | None | Specific model for prompt enhancement |

Sources: [gradio/t2v_1.3B_singleGPU.py:35-50](), [gradio/t2v_14B_singleGPU.py:35-50](), [gradio/t2v_1.3B_singleGPU.py:162-172]()

## Code Architecture

### Component Interaction Flow

```mermaid
graph TB
    subgraph "Interface Layer"
        GRADIO[gradio_interface<br/>"gr.Blocks"]
        PROMPT_FUNC[prompt_enc<br/>"Function"]
        GEN_FUNC[t2v_generation<br/>"Function"]
    end
    
    subgraph "Model Layer"
        EXPANDER[prompt_expander<br/>"Global Variable"]
        WAN_T2V[wan_t2v<br/>"Global Variable"]
        DASHSCOPE[DashScopePromptExpander]
        QWEN[QwenPromptExpander]
        WANT2V_CLASS[wan.WanT2V]
    end
    
    subgraph "Utilities"
        CACHE[cache_video<br/>"Function"]
        CONFIGS[WAN_CONFIGS<br/>"Dict"]
    end
    
    GRADIO --> PROMPT_FUNC
    GRADIO --> GEN_FUNC
    PROMPT_FUNC --> EXPANDER
    GEN_FUNC --> WAN_T2V
    
    EXPANDER --> DASHSCOPE
    EXPANDER --> QWEN
    WAN_T2V --> WANT2V_CLASS
    
    GEN_FUNC --> CACHE
    WANT2V_CLASS --> CONFIGS
```

Sources: [gradio/t2v_1.3B_singleGPU.py:21-22](), [gradio/t2v_1.3B_singleGPU.py:183-204](), [gradio/t2v_1.3B_singleGPU.py:52-60]()

### Initialization Process

The interface follows a two-step initialization process:

1. **Prompt Expander Initialization** - Sets up either `DashScopePromptExpander` or `QwenPromptExpander` based on command-line arguments
2. **Model Initialization** - Loads the appropriate WanT2V model configuration with single-GPU settings

```mermaid
graph LR
    subgraph "Step 1: Prompt Expander"
        ARGS[Command Args]
        DASHSCOPE_INIT[DashScopePromptExpander]
        QWEN_INIT[QwenPromptExpander]
    end
    
    subgraph "Step 2: Model Loading"
        CONFIG[WAN_CONFIGS]
        WANT2V_INIT[wan.WanT2V]
        DEVICE[device_id=0]
    end
    
    subgraph "Step 3: Interface Launch"
        DEMO[gradio_interface]
        LAUNCH[demo.launch]
    end
    
    ARGS --> DASHSCOPE_INIT
    ARGS --> QWEN_INIT
    CONFIG --> WANT2V_INIT
    DEVICE --> WANT2V_INIT
    DEMO --> LAUNCH
```

Sources: [gradio/t2v_1.3B_singleGPU.py:180-206](), [gradio/t2v_14B_singleGPU.py:180-206]()

## Usage Workflow

### Basic Video Generation

1. **Input Prompt**: Enter text description in the `txt2vid_prompt` textbox
2. **Optional Enhancement**: Select target language and click "Prompt Enhance" to improve the prompt
3. **Configure Parameters**: Adjust resolution, steps, guidance, and other advanced options
4. **Generate**: Click "Generate Video" to start the generation process
5. **View Result**: Generated video appears in the `result_gallery` component

### Function Call Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface
    participant PromptExpander
    participant WanT2V
    participant CacheVideo
    
    User->>Interface: Enter prompt
    User->>Interface: Click "Prompt Enhance"
    Interface->>PromptExpander: prompt_enc(prompt, tar_lang)
    PromptExpander-->>Interface: Enhanced prompt
    Interface-->>User: Updated prompt text
    
    User->>Interface: Click "Generate Video"
    Interface->>WanT2V: t2v_generation(params)
    WanT2V->>WanT2V: generate(prompt, size, shift, etc.)
    WanT2V-->>Interface: Generated video tensor
    Interface->>CacheVideo: cache_video(tensor, "example.mp4")
    CacheVideo-->>Interface: Saved video file
    Interface-->>User: Display video
```

Sources: [gradio/t2v_1.3B_singleGPU.py:26-32](), [gradio/t2v_1.3B_singleGPU.py:35-60](), [gradio/t2v_1.3B_singleGPU.py:134-148]()

## Command-Line Usage

Both interfaces support command-line arguments for configuration:

```bash
# Using 1.3B model
python gradio/t2v_1.3B_singleGPU.py --ckpt_dir /path/to/models --prompt_extend_method local_qwen

# Using 14B model  
python gradio/t2v_14B_singleGPU.py --ckpt_dir /path/to/models --prompt_extend_method dashscope --prompt_extend_model qwen-max
```

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt_dir` | String | "cache" | Path to checkpoint directory |
| `--prompt_extend_method` | Choice | "local_qwen" | Method for prompt enhancement |
| `--prompt_extend_model` | String | None | Specific model for prompt enhancement |

Sources: [gradio/t2v_1.3B_singleGPU.py:154-176](), [gradio/t2v_14B_singleGPU.py:154-176]()

## Technical Implementation Details

### Model Configuration

The interface uses single-GPU configuration with the following parameters:
- `device_id=0` - Uses first GPU
- `rank=0` - Single process rank
- `t5_fsdp=False` - No FSDP for T5 encoder
- `dit_fsdp=False` - No FSDP for diffusion transformer
- `use_usp=False` - No unified sequence parallelism

### Video Output

Generated videos are cached using the `cache_video` utility with these specifications:
- **Format**: MP4
- **FPS**: 16
- **Normalization**: True with value range (-1, 1)
- **File**: "example.mp4"

Sources: [gradio/t2v_1.3B_singleGPU.py:194-204](), [gradio/t2v_1.3B_singleGPU.py:52-60]()

---

# Page: Image-to-Video Interface

# Image-to-Video Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)

</details>



## Purpose and Scope

This document covers the Gradio web interface for image-to-video generation using the Wan2.1 I2V models. The interface provides a user-friendly web-based frontend for converting static images into dynamic videos with text prompts. For information about the underlying I2V model implementation, see [Image-to-Video (WanI2V)](#6.2). For other Gradio interfaces, see [Text-to-Video Interface](#5.1.1), [First-Last-Frame-to-Video Interface](#5.1.3), and [Video Creation and Editing Interface](#5.1.4).

## Interface Overview

The Image-to-Video interface is implemented as a single-GPU Gradio application that supports both 720P and 480P resolution models. The interface allows users to upload an image, provide a text prompt describing the desired video motion, and generate animated videos from the static input.

### System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[gradio_interface]
        UPLOAD["img2vid_image (gr.Image)"]
        PROMPT["img2vid_prompt (gr.Textbox)"]
        ENHANCE["run_p_button (gr.Button)"]
        GENERATE["run_i2v_button (gr.Button)"]
        OUTPUT["result_gallery (gr.Video)"]
    end
    
    subgraph "Model Management"
        LOADER[load_model]
        MODEL_720["wan_i2v_720P (WanI2V)"]
        MODEL_480["wan_i2v_480P (WanI2V)"]
        GC[gc.collect]
    end
    
    subgraph "Processing Pipeline"
        PROMPT_ENC[prompt_enc]
        I2V_GEN[i2v_generation]
        EXPANDER[prompt_expander]
        CACHE[cache_video]
    end
    
    subgraph "Configuration"
        CONFIGS["WAN_CONFIGS['i2v-14B']"]
        MAX_AREA["MAX_AREA_CONFIGS"]
        ARGS[args]
    end
    
    UI --> UPLOAD
    UI --> PROMPT
    UI --> ENHANCE
    UI --> GENERATE
    UI --> OUTPUT
    
    ENHANCE --> PROMPT_ENC
    GENERATE --> I2V_GEN
    PROMPT_ENC --> EXPANDER
    
    LOADER --> MODEL_720
    LOADER --> MODEL_480
    LOADER --> GC
    
    I2V_GEN --> MODEL_720
    I2V_GEN --> MODEL_480
    I2V_GEN --> CACHE
    
    LOADER --> CONFIGS
    I2V_GEN --> MAX_AREA
    LOADER --> ARGS
```

**Sources:** [gradio/i2v_14B_singleGPU.py:1-289]()

## Model Loading System

The interface implements a dynamic model loading system that supports switching between 720P and 480P resolution models. Only one model is loaded in memory at a time to optimize GPU memory usage.

### Model Loading Process

```mermaid
graph TD
    subgraph "Model Selection"
        SELECT["load_model(value)"]
        CHECK_720["value == '720P'"]
        CHECK_480["value == '480P'"]
        CHECK_NONE["value == '------'"]
    end
    
    subgraph "720P Model Path"
        CLEANUP_480["del wan_i2v_480P"]
        GC_720["gc.collect()"]
        LOAD_720["WanI2V(config=cfg, checkpoint_dir=args.ckpt_dir_720p)"]
        ASSIGN_720["wan_i2v_720P = model"]
    end
    
    subgraph "480P Model Path"
        CLEANUP_720["del wan_i2v_720P"]
        GC_480["gc.collect()"]
        LOAD_480["WanI2V(config=cfg, checkpoint_dir=args.ckpt_dir_480p)"]
        ASSIGN_480["wan_i2v_480P = model"]
    end
    
    subgraph "Configuration"
        CFG["WAN_CONFIGS['i2v-14B']"]
        PARAMS["device_id=0, rank=0, t5_fsdp=False, dit_fsdp=False, use_usp=False"]
    end
    
    SELECT --> CHECK_720
    SELECT --> CHECK_480
    SELECT --> CHECK_NONE
    
    CHECK_720 --> CLEANUP_480
    CLEANUP_480 --> GC_720
    GC_720 --> LOAD_720
    LOAD_720 --> ASSIGN_720
    
    CHECK_480 --> CLEANUP_720
    CLEANUP_720 --> GC_480
    GC_480 --> LOAD_480
    LOAD_480 --> ASSIGN_480
    
    LOAD_720 --> CFG
    LOAD_480 --> CFG
    CFG --> PARAMS
```

**Sources:** [gradio/i2v_14B_singleGPU.py:28-84]()

The model loading function performs the following operations:

| Parameter | 720P Model | 480P Model |
|-----------|------------|------------|
| Config | `WAN_CONFIGS['i2v-14B']` | `WAN_CONFIGS['i2v-14B']` |
| Checkpoint Directory | `args.ckpt_dir_720p` | `args.ckpt_dir_480p` |
| Max Area | `MAX_AREA_CONFIGS['720*1280']` | `MAX_AREA_CONFIGS['480*832']` |
| Memory Management | Deletes 480P model | Deletes 720P model |

**Sources:** [gradio/i2v_14B_singleGPU.py:47-56](), [gradio/i2v_14B_singleGPU.py:72-81]()

## User Interface Components

The Gradio interface consists of a left panel for input controls and a right panel for video output. The interface is organized into main controls and advanced options.

### Main Controls

The primary user controls include:

- **Resolution Selector**: Dropdown with options `['------', '720P', '480P']` that triggers model loading
- **Image Upload**: `gr.Image` component for PIL image input
- **Prompt Input**: `gr.Textbox` for describing desired video motion
- **Language Selection**: `gr.Radio` with choices `["ZH", "EN"]` for prompt enhancement
- **Prompt Enhance Button**: Triggers `prompt_enc` function
- **Generate Video Button**: Triggers `i2v_generation` function

**Sources:** [gradio/i2v_14B_singleGPU.py:162-180](), [gradio/i2v_14B_singleGPU.py:214]()

### Advanced Options

The advanced options accordion contains generation parameters:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `sd_steps` | Slider | 1-1000 | 50 | Diffusion sampling steps |
| `guide_scale` | Slider | 0-20 | 5.0 | Guidance scale for prompt adherence |
| `shift_scale` | Slider | 0-10 | 5.0 | Shift scale parameter |
| `seed` | Slider | -1 to 2147483647 | -1 | Random seed for reproducibility |
| `n_prompt` | Textbox | Text | "" | Negative prompt |

**Sources:** [gradio/i2v_14B_singleGPU.py:182-213]()

## Generation Process

The video generation process involves several steps from input processing to output caching.

### Generation Pipeline

```mermaid
graph LR
    subgraph "Input Validation"
        CHECK_RES["Check resolution != '------'"]
        CHECK_IMG["Check img2vid_image is not None"]
    end
    
    subgraph "Model Selection"
        SELECT_720["resolution == '720P'"]
        SELECT_480["resolution == '480P'"]
        USE_720["wan_i2v_720P.generate()"]
        USE_480["wan_i2v_480P.generate()"]
    end
    
    subgraph "Generation Parameters"
        AREA_720["max_area=MAX_AREA_CONFIGS['720*1280']"]
        AREA_480["max_area=MAX_AREA_CONFIGS['480*832']"]
        PARAMS["shift, sampling_steps, guide_scale, n_prompt, seed"]
        OFFLOAD["offload_model=True"]
    end
    
    subgraph "Output Processing"
        CACHE_VID["cache_video(tensor=video[None])"]
        SAVE_FILE["save_file='example.mp4'"]
        VIDEO_PARAMS["fps=16, normalize=True, value_range=(-1, 1)"]
    end
    
    CHECK_RES --> SELECT_720
    CHECK_RES --> SELECT_480
    
    SELECT_720 --> USE_720
    SELECT_480 --> USE_480
    
    USE_720 --> AREA_720
    USE_480 --> AREA_480
    
    AREA_720 --> PARAMS
    AREA_480 --> PARAMS
    PARAMS --> OFFLOAD
    
    USE_720 --> CACHE_VID
    USE_480 --> CACHE_VID
    
    CACHE_VID --> SAVE_FILE
    SAVE_FILE --> VIDEO_PARAMS
```

**Sources:** [gradio/i2v_14B_singleGPU.py:101-146]()

The `i2v_generation` function handles the core generation logic:

1. **Resolution Validation**: Ensures a valid resolution is selected
2. **Model Selection**: Routes to appropriate model based on resolution
3. **Parameter Mapping**: Maps UI parameters to model generation parameters
4. **Generation Call**: Invokes `WanI2V.generate()` with specified parameters
5. **Output Caching**: Saves generated video to `example.mp4` using `cache_video`

**Sources:** [gradio/i2v_14B_singleGPU.py:114-135]()

## Prompt Enhancement

The interface includes prompt enhancement capabilities using either DashScope or local Qwen models for vision-language understanding.

### Prompt Enhancement Flow

```mermaid
graph TD
    subgraph "Enhancement Trigger"
        BUTTON["run_p_button.click()"]
        INPUTS["inputs=[img2vid_prompt, img2vid_image, tar_lang]"]
        OUTPUTS["outputs=[img2vid_prompt]"]
    end
    
    subgraph "Enhancement Function"
        PROMPT_ENC["prompt_enc(prompt, img, tar_lang)"]
        IMG_CHECK["img is None?"]
        GLOBAL_EXP["global prompt_expander"]
        CALL_EXP["prompt_expander(prompt, image=img, tar_lang=tar_lang.lower())"]
        STATUS_CHECK["prompt_output.status == False?"]
    end
    
    subgraph "Expander Types"
        DASH["DashScopePromptExpander(is_vl=True)"]
        QWEN["QwenPromptExpander(is_vl=True, device=0)"]
    end
    
    BUTTON --> INPUTS
    INPUTS --> PROMPT_ENC
    
    PROMPT_ENC --> IMG_CHECK
    IMG_CHECK -->|No| GLOBAL_EXP
    GLOBAL_EXP --> CALL_EXP
    CALL_EXP --> STATUS_CHECK
    
    STATUS_CHECK -->|False| OUTPUTS
    STATUS_CHECK -->|True| OUTPUTS
    
    GLOBAL_EXP --> DASH
    GLOBAL_EXP --> QWEN
```

**Sources:** [gradio/i2v_14B_singleGPU.py:87-98](), [gradio/i2v_14B_singleGPU.py:223-226]()

The prompt enhancement system:

1. **Image Validation**: Requires an uploaded image for vision-language processing
2. **Language Selection**: Supports Chinese (`ZH`) and English (`EN`) enhancement
3. **Expander Integration**: Uses global `prompt_expander` instance
4. **Status Handling**: Returns original prompt if enhancement fails

**Sources:** [gradio/i2v_14B_singleGPU.py:92-98]()

## Configuration and Startup

The interface requires specific command-line arguments and performs initialization in a defined sequence.

### Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt_dir_720p` | str | None | Path to 720P model checkpoint directory |
| `--ckpt_dir_480p` | str | None | Path to 480P model checkpoint directory |
| `--prompt_extend_method` | str | "local_qwen" | Method for prompt enhancement |
| `--prompt_extend_model` | str | None | Model name for prompt enhancement |

**Sources:** [gradio/i2v_14B_singleGPU.py:242-264]()

### Initialization Sequence

```mermaid
graph TD
    subgraph "Startup Process"
        PARSE["_parse_args()"]
        VALIDATE["Assert at least one ckpt_dir specified"]
        INIT_EXP["Initialize prompt_expander"]
        CREATE_DEMO["gradio_interface()"]
        LAUNCH["demo.launch()"]
    end
    
    subgraph "Prompt Expander Setup"
        CHECK_METHOD["args.prompt_extend_method"]
        DASH_INIT["DashScopePromptExpander(model_name, is_vl=True)"]
        QWEN_INIT["QwenPromptExpander(model_name, is_vl=True, device=0)"]
    end
    
    subgraph "Server Configuration"
        SERVER_NAME["server_name='0.0.0.0'"]
        SHARE["share=False"]
        PORT["server_port=7860"]
    end
    
    PARSE --> VALIDATE
    VALIDATE --> INIT_EXP
    INIT_EXP --> CHECK_METHOD
    
    CHECK_METHOD -->|dashscope| DASH_INIT
    CHECK_METHOD -->|local_qwen| QWEN_INIT
    
    INIT_EXP --> CREATE_DEMO
    CREATE_DEMO --> LAUNCH
    
    LAUNCH --> SERVER_NAME
    LAUNCH --> SHARE
    LAUNCH --> PORT
```

**Sources:** [gradio/i2v_14B_singleGPU.py:272-288]()

The initialization process ensures:

1. **Argument Validation**: At least one checkpoint directory must be specified
2. **Prompt Expander Setup**: Configures enhancement method before interface creation
3. **Server Configuration**: Launches on all interfaces (`0.0.0.0`) on port 7860
4. **Model Loading**: Models are loaded dynamically when resolution is selected

**Sources:** [gradio/i2v_14B_singleGPU.py:267](), [gradio/i2v_14B_singleGPU.py:275-284]()

---

# Page: First-Last-Frame-to-Video Interface

# First-Last-Frame-to-Video Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/fl2v_14B_singleGPU.py](gradio/fl2v_14B_singleGPU.py)
- [wan/first_last_frame2video.py](wan/first_last_frame2video.py)

</details>



This document describes the Gradio web interface for first-last-frame-to-video generation, which enables users to create videos by providing first and last frames along with text descriptions. The interface provides an interactive way to use the `WanFLF2V` model through a web browser.

For information about the underlying first-last-frame-to-video model implementation, see [6.3](#6.3). For other Gradio interfaces, see [5.1.1](#5.1.1) for text-to-video and [5.1.2](#5.1.2) for image-to-video.

## Interface Overview

The first-last-frame-to-video interface allows users to generate videos by specifying the first and last frames of a desired video sequence. The system interpolates between these keyframes while following a text prompt to create a coherent video sequence.

```mermaid
graph TD
    subgraph "User Inputs"
        FF["First Frame Image"]
        LF["Last Frame Image"] 
        PROMPT["Text Prompt"]
        PARAMS["Generation Parameters"]
    end
    
    subgraph "Gradio Interface"
        LOAD["load_model()"]
        ENHANCE["prompt_enc()"]
        GENERATE["flf2v_generation()"]
    end
    
    subgraph "Core Model"
        WANFLF2V["WanFLF2V"]
        GENERATE_METHOD["generate()"]
    end
    
    subgraph "Output"
        VIDEO["Generated Video"]
        CACHE["cache_video()"]
    end
    
    FF --> GENERATE
    LF --> GENERATE
    PROMPT --> ENHANCE
    ENHANCE --> GENERATE
    PARAMS --> GENERATE
    
    LOAD --> WANFLF2V
    GENERATE --> WANFLF2V
    WANFLF2V --> GENERATE_METHOD
    GENERATE_METHOD --> VIDEO
    VIDEO --> CACHE
    CACHE --> VIDEO
```

**Interface Workflow Diagram**

Sources: [gradio/fl2v_14B_singleGPU.py:1-255](), [wan/first_last_frame2video.py:32-378]()

## Key Components

### Model Loading System

The interface supports loading different resolution variants of the FLF2V model:

| Resolution | Model Config | Checkpoint Directory |
|------------|--------------|---------------------|
| 720P | `WAN_CONFIGS['flf2v-14B']` | `args.ckpt_dir_720p` |

The `load_model()` function initializes the `WanFLF2V` instance with the following configuration:

```mermaid
graph LR
    subgraph "Model Initialization"
        CONFIG["WAN_CONFIGS['flf2v-14B']"]
        CKPT_DIR["args.ckpt_dir_720p"]
        DEVICE["device_id=0"]
        FSDP_DISABLED["t5_fsdp=False, dit_fsdp=False"]
        USP_DISABLED["use_usp=False"]
    end
    
    subgraph "WanFLF2V Components"
        T5["T5EncoderModel"]
        VAE["WanVAE"] 
        CLIP["CLIPModel"]
        MODEL["WanModel"]
    end
    
    CONFIG --> T5
    CONFIG --> VAE
    CONFIG --> CLIP
    CONFIG --> MODEL
    
    CKPT_DIR --> T5
    CKPT_DIR --> VAE
    CKPT_DIR --> CLIP
    CKPT_DIR --> MODEL
```

**Model Component Initialization**

Sources: [gradio/fl2v_14B_singleGPU.py:27-56](), [wan/first_last_frame2video.py:34-131]()

### Prompt Enhancement System

The interface integrates with prompt enhancement systems to improve text descriptions:

```mermaid
graph TD
    subgraph "Prompt Enhancement Options"
        DASH["DashScopePromptExpander"]
        QWEN["QwenPromptExpander"]
    end
    
    subgraph "Enhancement Input"
        PROMPT_TEXT["Original Prompt"]
        FIRST_IMG["First Frame Image"]
        LAST_IMG["Last Frame Image"] 
        LANG["Target Language (ZH/EN)"]
    end
    
    subgraph "Enhancement Process"
        PROMPT_ENC["prompt_enc()"]
        EXPANDER["prompt_expander()"]
    end
    
    PROMPT_TEXT --> PROMPT_ENC
    FIRST_IMG --> PROMPT_ENC
    LAST_IMG --> PROMPT_ENC
    LANG --> PROMPT_ENC
    
    PROMPT_ENC --> EXPANDER
    DASH --> EXPANDER
    QWEN --> EXPANDER
```

**Prompt Enhancement Architecture**

Sources: [gradio/fl2v_14B_singleGPU.py:59-71](), [gradio/fl2v_14B_singleGPU.py:242-250]()

## Generation Parameters

The interface exposes the following generation parameters:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `sd_steps` | Integer | 1-1000 | 50 | Number of diffusion sampling steps |
| `guide_scale` | Float | 0-20 | 5.0 | Classifier-free guidance scale |
| `shift_scale` | Float | 0-20 | 5.0 | Noise schedule shift parameter |
| `seed` | Integer | -1 to 2147483647 | -1 | Random seed (-1 for random) |
| `n_prompt` | String | - | "" | Negative prompt for content exclusion |

These parameters map directly to the `WanFLF2V.generate()` method arguments:

```mermaid
graph LR
    subgraph "Interface Parameters"
        SD_STEPS["sd_steps"]
        GUIDE_SCALE["guide_scale"]
        SHIFT_SCALE["shift_scale"]
        SEED["seed"]
        N_PROMPT["n_prompt"]
    end
    
    subgraph "WanFLF2V.generate() Arguments"
        SAMPLING_STEPS["sampling_steps"]
        GUIDE_SCALE_ARG["guide_scale"]
        SHIFT_ARG["shift"]
        SEED_ARG["seed"]
        N_PROMPT_ARG["n_prompt"]
    end
    
    SD_STEPS --> SAMPLING_STEPS
    GUIDE_SCALE --> GUIDE_SCALE_ARG
    SHIFT_SCALE --> SHIFT_ARG
    SEED --> SEED_ARG
    N_PROMPT --> N_PROMPT_ARG
```

**Parameter Mapping**

Sources: [gradio/fl2v_14B_singleGPU.py:152-180](), [gradio/fl2v_14B_singleGPU.py:85-95](), [wan/first_last_frame2video.py:133-185]()

## Video Generation Process

The core generation process in `flf2v_generation()` function follows this workflow:

```mermaid
graph TD
    subgraph "Input Processing"
        VALIDATE["Resolution Validation"]
        FRAMES["First/Last Frame Images"]
        PROMPT_FINAL["Enhanced Prompt"]
    end
    
    subgraph "Core Generation"
        WAN_GENERATE["wan_flf2v_720P.generate()"]
        MAX_AREA["MAX_AREA_CONFIGS['720*1280']"]
        OFFLOAD["offload_model=True"]
    end
    
    subgraph "Output Processing"
        VIDEO_TENSOR["Generated Video Tensor"]
        CACHE_VIDEO["cache_video()"]
        MP4_FILE["example.mp4"]
    end
    
    VALIDATE --> WAN_GENERATE
    FRAMES --> WAN_GENERATE
    PROMPT_FINAL --> WAN_GENERATE
    MAX_AREA --> WAN_GENERATE
    OFFLOAD --> WAN_GENERATE
    
    WAN_GENERATE --> VIDEO_TENSOR
    VIDEO_TENSOR --> CACHE_VIDEO
    CACHE_VIDEO --> MP4_FILE
```

**Video Generation Pipeline**

The generation process uses the following key parameters:
- `max_area=MAX_AREA_CONFIGS['720*1280']` for 720p resolution
- `fps=16` for output video framerate
- `normalize=True` with `value_range=(-1, 1)` for tensor normalization

Sources: [gradio/fl2v_14B_singleGPU.py:73-110](), [wan/first_last_frame2video.py:133-378]()

## Interface Layout

The Gradio interface is organized into two main columns:

### Left Column (Controls)
- **Resolution Selector**: Dropdown for model variant selection
- **Image Uploads**: First and last frame upload components
- **Prompt Input**: Text area for video description
- **Prompt Enhancement**: Language selection and enhancement button
- **Advanced Options**: Collapsible section with generation parameters
- **Generate Button**: Triggers video generation

### Right Column (Output)
- **Video Display**: Generated video player with 600px height

```mermaid
graph TD
    subgraph "Left Column Controls"
        RESOLUTION["gr.Dropdown(Resolution)"]
        FIRST_FRAME["gr.Image(First Frame)"]
        LAST_FRAME["gr.Image(Last Frame)"]
        PROMPT_BOX["gr.Textbox(Prompt)"]
        LANG_RADIO["gr.Radio(Language)"]
        ENHANCE_BTN["gr.Button(Prompt Enhance)"]
        ADVANCED["gr.Accordion(Advanced Options)"]
        GENERATE_BTN["gr.Button(Generate Video)"]
    end
    
    subgraph "Right Column Output"
        VIDEO_DISPLAY["gr.Video(Generated Video)"]
    end
    
    subgraph "Event Handlers"
        RESOLUTION_HANDLER["resolution.input -> load_model()"]
        ENHANCE_HANDLER["run_p_button.click -> prompt_enc()"]
        GENERATE_HANDLER["run_flf2v_button.click -> flf2v_generation()"]
    end
    
    RESOLUTION --> RESOLUTION_HANDLER
    ENHANCE_BTN --> ENHANCE_HANDLER
    GENERATE_BTN --> GENERATE_HANDLER
    
    GENERATE_HANDLER --> VIDEO_DISPLAY
```

**Interface Layout Structure**

Sources: [gradio/fl2v_14B_singleGPU.py:113-208]()

## Usage Workflow

1. **Model Loading**: Select resolution from dropdown to load the corresponding model
2. **Image Upload**: Upload first and last frame images
3. **Prompt Creation**: Enter text description and optionally enhance it
4. **Parameter Adjustment**: Configure generation parameters in advanced options
5. **Video Generation**: Click generate button to create video
6. **Result Viewing**: View generated video in the output panel

The interface automatically handles model initialization, memory management through `offload_model=True`, and video caching for efficient playback.

Sources: [gradio/fl2v_14B_singleGPU.py:1-255](), [wan/first_last_frame2video.py:32-378]()

---

# Page: Video Creation and Editing (VACE) Interface

# Video Creation and Editing (VACE) Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/vace.py](gradio/vace.py)

</details>



## Purpose and Scope

This document covers the VACE (Video Creation and Editing) Gradio web interface, which provides a user-friendly web application for video editing and creation tasks using the Wan2.1 VACE models. The interface supports video-to-video editing, mask-based editing, and reference image-guided video generation.

For information about the underlying VACE model implementation and architecture, see [Video Creation and Editing (WanVace)](#6.4). For other Gradio interfaces in the system, see [Gradio Web Interfaces](#5.1).

## Interface Overview

The VACE interface is implemented as a standalone Gradio application in [gradio/vace.py]() that provides comprehensive video editing capabilities. The interface supports both single-GPU (`WanVace`) and multi-GPU (`WanVaceMP`) execution modes, with configurable parallelism strategies.

### VACE Interface Architecture

```mermaid
graph TB
    subgraph "VACEInference Class Structure"
        INIT["VACEInference.__init__()"]
        CREATE_UI["VACEInference.create_ui()"]
        SET_CALLBACKS["VACEInference.set_callbacks()"]
        GENERATE_METHOD["VACEInference.generate()"]
        GALLERY_QUEUE["FixedSizeQueue.add()"]
    end
    
    subgraph "Pipeline Selection Logic"
        ARGS_MP["args.mp flag"]
        WAN_VACE["WanVace pipeline"]
        WAN_VACE_MP["WanVaceMP pipeline"]
        WAN_CONFIGS_KEY["WAN_CONFIGS[cfg.model_name]"]
    end
    
    subgraph "Gradio UI Components"
        SRC_VIDEO_COMP["self.src_video"]
        SRC_MASK_COMP["self.src_mask"]
        REF_IMAGE_COMPS["self.src_ref_image_1/2/3"]
        PROMPT_COMP["self.prompt"]
        GENERATE_BUTTON["self.generate_button"]
        OUTPUT_GALLERY_COMP["self.output_gallery"]
    end
    
    subgraph "Generation Pipeline Methods"
        PREPARE_SOURCE["pipe.prepare_source()"]
        PIPE_GENERATE["pipe.generate()"]
        IMAGEIO_WRITER["imageio.get_writer()"]
        GALLERY_UPDATE["gallery_share_data.add()"]
    end
    
    INIT --> ARGS_MP
    ARGS_MP --> WAN_VACE
    ARGS_MP --> WAN_VACE_MP
    WAN_CONFIGS_KEY --> WAN_VACE
    WAN_CONFIGS_KEY --> WAN_VACE_MP
    
    CREATE_UI --> SRC_VIDEO_COMP
    CREATE_UI --> SRC_MASK_COMP
    CREATE_UI --> REF_IMAGE_COMPS
    CREATE_UI --> PROMPT_COMP
    CREATE_UI --> GENERATE_BUTTON
    CREATE_UI --> OUTPUT_GALLERY_COMP
    
    SET_CALLBACKS --> GENERATE_METHOD
    GENERATE_METHOD --> PREPARE_SOURCE
    PREPARE_SOURCE --> PIPE_GENERATE
    PIPE_GENERATE --> IMAGEIO_WRITER
    IMAGEIO_WRITER --> GALLERY_UPDATE
    GALLERY_UPDATE --> GALLERY_QUEUE
```

Sources: [gradio/vace.py:40-287]()

## Key Components

### VACEInference Class

The `VACEInference` class [gradio/vace.py:40-287]() serves as the main controller for the VACE interface, managing model initialization, UI creation, and generation workflows.

#### VACEInference Class Structure and Methods

```mermaid
graph TB
    subgraph "VACEInference.__init__() Logic"
        INIT_START["VACEInference.__init__()"]
        CFG_PARAM["cfg parameter"]
        SKIP_LOAD_CHECK["skip_load check"]
        ARGS_MP_CHECK["args.mp conditional"]
        WAN_VACE_INIT["WanVace(config=WAN_CONFIGS[cfg.model_name])"]
        WAN_VACE_MP_INIT["WanVaceMP(config=WAN_CONFIGS[cfg.model_name])"]
        GALLERY_QUEUE_INIT["FixedSizeQueue(gallery_share_limit)"]
    end
    
    subgraph "UI Component Creation"
        CREATE_UI_METHOD["create_ui()"]
        GR_VIDEO_SRC["gr.Video(label='src_video')"]
        GR_VIDEO_MASK["gr.Video(label='src_mask')"]
        GR_IMAGE_REF["gr.Image(label='src_ref_image_1/2/3')"]
        GR_TEXTBOX_PROMPT["gr.Textbox(placeholder='positive_prompt_input')"]
        GR_SLIDER_PARAMS["gr.Slider(label='shift_scale/sample_steps/etc')"]
        GR_BUTTON_GENERATE["gr.Button(value='Run')"]
        GR_GALLERY_OUTPUT["gr.Gallery(label='output_gallery')"]
    end
    
    subgraph "Event Handling"
        SET_CALLBACKS_METHOD["set_callbacks()"]
        GENERATE_BUTTON_CLICK["generate_button.click()"]
        REFRESH_BUTTON_CLICK["refresh_button.click()"]
        GEN_INPUTS_LIST["gen_inputs list"]
        GEN_OUTPUTS_LIST["gen_outputs list"]
    end
    
    INIT_START --> CFG_PARAM
    CFG_PARAM --> SKIP_LOAD_CHECK
    SKIP_LOAD_CHECK --> ARGS_MP_CHECK
    ARGS_MP_CHECK --> WAN_VACE_INIT
    ARGS_MP_CHECK --> WAN_VACE_MP_INIT
    INIT_START --> GALLERY_QUEUE_INIT
    
    CREATE_UI_METHOD --> GR_VIDEO_SRC
    CREATE_UI_METHOD --> GR_VIDEO_MASK
    CREATE_UI_METHOD --> GR_IMAGE_REF
    CREATE_UI_METHOD --> GR_TEXTBOX_PROMPT
    CREATE_UI_METHOD --> GR_SLIDER_PARAMS
    CREATE_UI_METHOD --> GR_BUTTON_GENERATE
    CREATE_UI_METHOD --> GR_GALLERY_OUTPUT
    
    SET_CALLBACKS_METHOD --> GENERATE_BUTTON_CLICK
    SET_CALLBACKS_METHOD --> REFRESH_BUTTON_CLICK
    SET_CALLBACKS_METHOD --> GEN_INPUTS_LIST
    SET_CALLBACKS_METHOD --> GEN_OUTPUTS_LIST
```

Sources: [gradio/vace.py:40-69](), [gradio/vace.py:70-209](), [gradio/vace.py:267-286]()

### Gallery Management

The interface uses a `FixedSizeQueue` class [gradio/vace.py:22-37]() to manage the output gallery, maintaining a limited history of generated videos:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add(item)` | Add new video to gallery | [gradio/vace.py:28-31]() |
| `get()` | Retrieve current gallery | [gradio/vace.py:33-34]() |
| `max_size` | Gallery size limit | [gradio/vace.py:24-26]() |

## Input Components

### Video and Mask Inputs

The interface provides primary video editing inputs through Gradio Video components:

- **Source Video** (`src_video`): Main video input for editing [gradio/vace.py:78-82]()
- **Source Mask** (`src_mask`): Mask video defining edit regions [gradio/vace.py:84-88]()

### Reference Images

Up to three reference images can be provided to guide the generation process:

- `src_ref_image_1`, `src_ref_image_2`, `src_ref_image_3` [gradio/vace.py:93-119]()
- Images are filtered to exclude `None` values during processing [gradio/vace.py:218-221]()

### Text Prompts

Text guidance is provided through two prompt inputs:

- **Positive Prompt** (`prompt`): Description of desired video content [gradio/vace.py:122-130]()
- **Negative Prompt** (`negative_prompt`): Content to avoid, with default from model config [gradio/vace.py:131-141]()

## Generation Parameters

The interface exposes key generation parameters through Gradio sliders:

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| `shift_scale` | 0.0-100.0 | 16.0 | Controls generation shift scaling |
| `sample_steps` | 1-100 | 25 | Number of denoising steps |
| `context_scale` | 0.0-2.0 | 1.0 | Context attention scaling |
| `guide_scale` | 1-10 | 5.0 | Classifier-free guidance strength |
| `infer_seed` | -1-10000000 | 2025 | Random seed for reproducibility |

Sources: [gradio/vace.py:146-175]()

### Advanced Parameters

Resolution and timing parameters are configurable in an accordion section [gradio/vace.py:177-192]():

- `output_height`: Video height (default 720)
- `output_width`: Video width (default 1280)  
- `frame_rate`: Output FPS (default 16)
- `num_frames`: Total frame count (default 81)

## Generation Workflow

### VACEInference.generate() Method Implementation

```mermaid
graph TD
    subgraph "Input Parameter Processing"
        GENERATE_METHOD_START["VACEInference.generate()"]
        INT_CONVERSIONS["int(output_height), int(output_width), int(frame_rate), int(num_frames)"]
        SRC_REF_IMAGES_FILTER["[x for x in [src_ref_image_1, src_ref_image_2, src_ref_image_3] if x is not None]"]
    end
    
    subgraph "Source Preparation Pipeline"
        PIPE_PREPARE_SOURCE["self.pipe.prepare_source()"]
        SIZE_CONFIGS_LOOKUP["SIZE_CONFIGS[f'{output_width}*{output_height}']"]
        DEVICE_ASSIGNMENT["device=self.pipe.device"]
    end
    
    subgraph "Generation Process"
        PIPE_GENERATE_CALL["self.pipe.generate()"]
        GENERATION_PARAMS["prompt, src_video, src_mask, src_ref_images, size, context_scale, shift, sampling_steps, guide_scale, n_prompt, seed, offload_model"]
    end
    
    subgraph "Video Output Processing"
        TORCH_CLAMP["torch.clamp(video / 2 + 0.5, min=0.0, max=1.0)"]
        TENSOR_PERMUTE["permute(1, 2, 3, 0)"]
        NUMPY_CONVERSION["cpu().numpy().astype(np.uint8)"]
        IMAGEIO_WRITER["imageio.get_writer()"]
        WRITER_CODEC["fps=frame_rate, codec='libx264', quality=8"]
        GALLERY_SHARE_DATA_ADD["self.gallery_share_data.add(video_path)"]
    end
    
    GENERATE_METHOD_START --> INT_CONVERSIONS
    GENERATE_METHOD_START --> SRC_REF_IMAGES_FILTER
    INT_CONVERSIONS --> PIPE_PREPARE_SOURCE
    SRC_REF_IMAGES_FILTER --> PIPE_PREPARE_SOURCE
    PIPE_PREPARE_SOURCE --> SIZE_CONFIGS_LOOKUP
    SIZE_CONFIGS_LOOKUP --> DEVICE_ASSIGNMENT
    DEVICE_ASSIGNMENT --> PIPE_GENERATE_CALL
    PIPE_GENERATE_CALL --> GENERATION_PARAMS
    GENERATION_PARAMS --> TORCH_CLAMP
    TORCH_CLAMP --> TENSOR_PERMUTE
    TENSOR_PERMUTE --> NUMPY_CONVERSION
    NUMPY_CONVERSION --> IMAGEIO_WRITER
    IMAGEIO_WRITER --> WRITER_CODEC
    WRITER_CODEC --> GALLERY_SHARE_DATA_ADD
```

Sources: [gradio/vace.py:211-265]()

### Video Output Processing

Generated videos undergo post-processing before saving [gradio/vace.py:243-256]():

1. **Tensor Normalization**: Clamp values to [0,1] range and scale to [0,255]
2. **Format Conversion**: Convert from tensor to numpy array with proper dimensions
3. **Video Encoding**: Save using `imageio` with H.264 codec and quality settings
4. **Gallery Update**: Add to shared gallery if enabled

## Model Configuration

The interface supports multiple VACE model variants through command-line arguments:

| Argument | Purpose | Default Value |
|----------|---------|---------------|
| `--model_name` | Model variant selection | `vace-14B` |
| `--mp` | Enable multi-GPU mode | `False` |
| `--ulysses_size` | Ulysses parallelism size | 1 |
| `--ring_size` | Ring attention parallelism | 1 |
| `--ckpt_dir` | Checkpoint directory path | `models/Wan2.1-VACE-14B/` |

Sources: [gradio/vace.py:289-331]()

### Pipeline Selection Logic

The interface chooses between single-GPU and multi-GPU pipelines based on the `--mp` flag [gradio/vace.py:52-68]():

#### Pipeline Initialization Code Flow

```mermaid
graph TD
    subgraph "Pipeline Selection in __init__"
        SKIP_LOAD_CHECK["if not skip_load:"]
        ARGS_MP_CHECK["if not args.mp:"]
        WAN_VACE_CONFIG["WanVace(config=WAN_CONFIGS[cfg.model_name], checkpoint_dir=cfg.ckpt_dir)"]
        WAN_VACE_PARAMS["device_id=0, rank=0, t5_fsdp=False, dit_fsdp=False, use_usp=False"]
        WAN_VACE_MP_CONFIG["WanVaceMP(config=WAN_CONFIGS[cfg.model_name], checkpoint_dir=cfg.ckpt_dir)"]
        WAN_VACE_MP_PARAMS["use_usp=True, ulysses_size=cfg.ulysses_size, ring_size=cfg.ring_size"]
        SELF_PIPE_ASSIGN["self.pipe = "]
    end
    
    SKIP_LOAD_CHECK --> ARGS_MP_CHECK
    ARGS_MP_CHECK -->|"args.mp == False"| WAN_VACE_CONFIG
    ARGS_MP_CHECK -->|"args.mp == True"| WAN_VACE_MP_CONFIG
    WAN_VACE_CONFIG --> WAN_VACE_PARAMS
    WAN_VACE_MP_CONFIG --> WAN_VACE_MP_PARAMS
    WAN_VACE_PARAMS --> SELF_PIPE_ASSIGN
    WAN_VACE_MP_PARAMS --> SELF_PIPE_ASSIGN
```

**Pipeline Configuration Details**:

| Mode | Class | FSDP | USP | Parallelism Parameters |
|------|-------|------|-----|------------------------|
| Single-GPU | `WanVace` | `t5_fsdp=False, dit_fsdp=False` | `use_usp=False` | `device_id=0, rank=0` |
| Multi-GPU | `WanVaceMP` | Enabled | `use_usp=True` | `ulysses_size`, `ring_size` |

Sources: [gradio/vace.py:52-68]()

## Usage Example

To launch the VACE interface:

```bash
python gradio/vace.py \
    --model_name vace-14B \
    --ckpt_dir models/Wan2.1-VACE-14B/ \
    --server_port 7860 \
    --save_dir cache \
    --mp  # Enable multi-GPU if available
```

The interface will be accessible at `http://localhost:7860` with full video editing capabilities.

Sources: [gradio/vace.py:289-349]()

---

# Page: Text-to-Image Interface

# Text-to-Image Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)

</details>



This document covers the Gradio web interface for text-to-image generation using the Wan2.1 system. The interface provides an interactive web-based environment for generating images from text prompts using the 14B parameter model variant.

For information about other generation tasks, see [Text-to-Video Interface](#5.1.1), [Image-to-Video Interface](#5.1.2), and [Video Creation and Editing Interface](#5.1.4). For programmatic access to image generation capabilities, see [Core Generation Models](#6).

## Interface Overview

The text-to-image interface is implemented as a single-GPU Gradio application that leverages the `WanT2V` model configured for image generation. The interface provides prompt enhancement capabilities and comprehensive parameter controls for fine-tuning generation results.

### System Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        UI[gradio_interface]
        PROMPT_INPUT[txt2img_prompt]
        PARAMS[resolution, sd_steps, guide_scale]
        GENERATE_BTN[run_t2i_button]
        ENHANCE_BTN[run_p_button]
        RESULT[result_gallery]
    end
    
    subgraph "Processing Layer"
        PROMPT_ENC[prompt_enc]
        T2I_GEN[t2i_generation]
        EXPANDER[prompt_expander]
    end
    
    subgraph "Model Layer"
        WAN_T2I[wan_t2i]
        T2I_CONFIG[WAN_CONFIGS['t2i-14B']]
        WAN_T2V[wan.WanT2V]
    end
    
    subgraph "Output Layer"
        CACHE_IMAGE[cache_image]
        OUTPUT_FILE["example.png"]
    end
    
    UI --> PROMPT_INPUT
    UI --> PARAMS
    UI --> GENERATE_BTN
    UI --> ENHANCE_BTN
    UI --> RESULT
    
    ENHANCE_BTN --> PROMPT_ENC
    GENERATE_BTN --> T2I_GEN
    PROMPT_ENC --> EXPANDER
    T2I_GEN --> WAN_T2I
    
    WAN_T2I --> WAN_T2V
    WAN_T2V --> T2I_CONFIG
    
    T2I_GEN --> CACHE_IMAGE
    CACHE_IMAGE --> OUTPUT_FILE
    OUTPUT_FILE --> RESULT
```

Sources: [gradio/t2i_14B_singleGPU.py:1-207]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant gradio_interface
    participant prompt_enc
    participant t2i_generation
    participant wan_t2i
    participant cache_image
    
    User->>gradio_interface: "Enter text prompt"
    User->>gradio_interface: "Click Prompt Enhance"
    gradio_interface->>prompt_enc: "prompt, tar_lang"
    prompt_enc->>prompt_expander: "Enhanced prompt request"
    prompt_expander-->>prompt_enc: "Enhanced prompt text"
    prompt_enc-->>gradio_interface: "Updated prompt"
    
    User->>gradio_interface: "Click Generate Image"
    gradio_interface->>t2i_generation: "prompt, resolution, parameters"
    t2i_generation->>wan_t2i: "generate(prompt, size, frame_num=1)"
    wan_t2i-->>t2i_generation: "Generated image tensor"
    t2i_generation->>cache_image: "tensor, save_file='example.png'"
    cache_image-->>t2i_generation: "example.png"
    t2i_generation-->>gradio_interface: "example.png"
    gradio_interface-->>User: "Display generated image"
```

Sources: [gradio/t2i_14B_singleGPU.py:134-146](), [gradio/t2i_14B_singleGPU.py:26-32](), [gradio/t2i_14B_singleGPU.py:35-61]()

## Key Features

### Prompt Enhancement Integration

The interface includes built-in prompt enhancement capabilities through the `prompt_expander` global variable, supporting both DashScope and local Qwen models:

| Enhancement Method | Configuration | Vision Support |
|-------------------|---------------|----------------|
| `dashscope` | `DashScopePromptExpander` | `is_vl=False` |
| `local_qwen` | `QwenPromptExpander` | `is_vl=False` |

The prompt enhancement is triggered via the `run_p_button` and processed by the `prompt_enc` function at [gradio/t2i_14B_singleGPU.py:26-32]().

### Resolution Options

The interface supports multiple preset resolutions configured in the dropdown at [gradio/t2i_14B_singleGPU.py:88-95]():

- `720*1280` (default)
- `1280*720`
- `960*960`
- `1088*832`
- `832*1088`
- `480*832`
- `832*480`
- `624*624`
- `704*544`
- `544*704`

### Generation Parameters

The interface exposes key generation parameters through Gradio sliders:

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| `sd_steps` | 1-1000 | 50 | Diffusion sampling steps |
| `guide_scale` | 0-20 | 5.0 | Guidance scale for prompt adherence |
| `shift_scale` | 0-10 | 5.0 | Shift parameter for generation |
| `seed` | -1 to 2147483647 | -1 | Random seed for reproducibility |

Sources: [gradio/t2i_14B_singleGPU.py:97-122]()

## Implementation Details

### Model Initialization

The interface initializes the `wan_t2i` model using the `WanT2V` class with the `t2i-14B` configuration:

```python
cfg = WAN_CONFIGS['t2i-14B']
wan_t2i = wan.WanT2V(
    config=cfg,
    checkpoint_dir=args.ckpt_dir,
    device_id=0,
    rank=0,
    t5_fsdp=False,
    dit_fsdp=False,
    use_usp=False,
)
```

This configuration is found at [gradio/t2i_14B_singleGPU.py:193-202]().

### Image Generation Process

The core generation logic in `t2i_generation` function processes the input parameters and calls the model:

1. **Resolution Parsing**: Extracts width and height from resolution string at [gradio/t2i_14B_singleGPU.py:40-41]()
2. **Model Generation**: Calls `wan_t2i.generate()` with `frame_num=1` to generate a single image at [gradio/t2i_14B_singleGPU.py:42-51]()
3. **Image Caching**: Uses `cache_image` utility to save the generated tensor as PNG at [gradio/t2i_14B_singleGPU.py:53-58]()

### Model Configuration Mapping

```mermaid
graph LR
    subgraph "Configuration Flow"
        T2I_CONFIG["WAN_CONFIGS['t2i-14B']"]
        WAN_T2V_CLASS[wan.WanT2V]
        MODEL_INSTANCE[wan_t2i]
        GENERATE_METHOD[generate]
    end
    
    subgraph "Generation Parameters"
        PROMPT[txt2img_prompt]
        SIZE["(W, H)"]
        FRAME_NUM["frame_num=1"]
        SHIFT[shift_scale]
        STEPS[sd_steps]
        GUIDE[guide_scale]
        SEED[seed]
        N_PROMPT[n_prompt]
    end
    
    T2I_CONFIG --> WAN_T2V_CLASS
    WAN_T2V_CLASS --> MODEL_INSTANCE
    MODEL_INSTANCE --> GENERATE_METHOD
    
    PROMPT --> GENERATE_METHOD
    SIZE --> GENERATE_METHOD
    FRAME_NUM --> GENERATE_METHOD
    SHIFT --> GENERATE_METHOD
    STEPS --> GENERATE_METHOD
    GUIDE --> GENERATE_METHOD
    SEED --> GENERATE_METHOD
    N_PROMPT --> GENERATE_METHOD
```

Sources: [gradio/t2i_14B_singleGPU.py:193-202](), [gradio/t2i_14B_singleGPU.py:42-51]()

## Command Line Arguments

The interface accepts several command line arguments for configuration:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt_dir` | str | "cache" | Path to model checkpoint directory |
| `--prompt_extend_method` | str | "local_qwen" | Prompt enhancement method |
| `--prompt_extend_model` | str | None | Specific model for prompt enhancement |

The argument parsing is handled by `_parse_args()` at [gradio/t2i_14B_singleGPU.py:152-174]().

## Integration with Core System

The text-to-image interface leverages several core system components:

### Model Integration

The interface uses the `WanT2V` model from the `wan` module, configured specifically for image generation through the `t2i-14B` configuration. This demonstrates the unified architecture where the same underlying model supports both video and image generation tasks.

### Utility Functions

The interface integrates with system utilities:
- `cache_image` from `wan.utils.utils` for output processing
- `DashScopePromptExpander` and `QwenPromptExpander` from `wan.utils.prompt_extend` for prompt enhancement
- `WAN_CONFIGS` from `wan.configs` for model configuration

### Launch Configuration

The interface launches on all network interfaces (`0.0.0.0`) at port 7860, making it accessible for both local and remote usage as configured at [gradio/t2i_14B_singleGPU.py:206]().

Sources: [gradio/t2i_14B_singleGPU.py:13-18](), [gradio/t2i_14B_singleGPU.py:192-206]()

---

# Page: Diffusers Integration

# Diffusers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the integration of Wan2.1 models with the HuggingFace Diffusers library, providing standardized pipeline interfaces for Text-to-Video and Image-to-Video generation. The integration enables users to leverage Wan2.1's capabilities through familiar Diffusers APIs while maintaining compatibility with the broader HuggingFace ecosystem.

For information about the command-line interface, see [Command Line Interface](#3). For web-based interfaces, see [Gradio Web Interfaces](#5.1).

## Integration Architecture

**Diffusers Pipeline Class Hierarchy**

The Diffusers integration provides pipeline wrappers that inherit from the standard `DiffusionPipeline` base class, enabling standardized access through HuggingFace's pipeline framework.

```mermaid
graph TB
    subgraph "diffusers.DiffusionPipeline"
        DiffusionPipeline["DiffusionPipeline<br/>Base Class"]
        WanPipeline["WanPipeline<br/>from_pretrained()"]
        WanImageToVideoPipeline["WanImageToVideoPipeline<br/>from_pretrained()"]
    end
    
    subgraph "Model Components"
        AutoencoderKLWan["AutoencoderKLWan<br/>subfolder='vae'"]
        T5EncoderModel["T5EncoderModel<br/>subfolder='text_encoder'"]
        CLIPVisionModel["CLIPVisionModel<br/>subfolder='image_encoder'"]
        UniPCMultistepScheduler["UniPCMultistepScheduler<br/>prediction_type='flow_prediction'"]
        TransformerModel["Transformer<br/>subfolder='transformer'"]
    end
    
    subgraph "HuggingFace Hub Repositories"
        T2V_14B["Wan-AI/Wan2.1-T2V-14B-Diffusers"]
        T2V_1_3B["Wan-AI/Wan2.1-T2V-1.3B-Diffusers"]
        I2V_14B_720P["Wan-AI/Wan2.1-I2V-14B-720P-Diffusers"]
        I2V_14B_480P["Wan-AI/Wan2.1-I2V-14B-480P-Diffusers"]
    end
    
    DiffusionPipeline --> WanPipeline
    DiffusionPipeline --> WanImageToVideoPipeline
    
    WanPipeline --> AutoencoderKLWan
    WanPipeline --> T5EncoderModel
    WanPipeline --> TransformerModel
    WanPipeline --> UniPCMultistepScheduler
    
    WanImageToVideoPipeline --> AutoencoderKLWan
    WanImageToVideoPipeline --> T5EncoderModel
    WanImageToVideoPipeline --> CLIPVisionModel
    WanImageToVideoPipeline --> TransformerModel
    WanImageToVideoPipeline --> UniPCMultistepScheduler
    
    T2V_14B --> WanPipeline
    T2V_1_3B --> WanPipeline
    I2V_14B_720P --> WanImageToVideoPipeline
    I2V_14B_480P --> WanImageToVideoPipeline
```

**Core Integration Components**

The integration bridges Wan2.1's native implementation with Diffusers' standardized interfaces through specific wrapper classes and configuration adapters.

```mermaid
graph LR
    subgraph "Native Wan2.1 Implementation"
        WanT2V["WanT2V<br/>generate.py --task t2v-14B"]
        WanI2V["WanI2V<br/>generate.py --task i2v-14B"]
        WanVAE["WanVAE<br/>Video Encoder/Decoder"]
        UniPCScheduler["UniPCMultistepScheduler<br/>flow_shift parameter"]
    end
    
    subgraph "Diffusers Wrapper Layer"
        WanPipeline_Class["WanPipeline.__call__()"]
        WanI2VPipeline_Class["WanImageToVideoPipeline.__call__()"]
        AutoencoderKLWan_Class["AutoencoderKLWan<br/>encode/decode methods"]
        DiffusersScheduler["UniPCMultistepScheduler<br/>use_flow_sigmas=True"]
    end
    
    subgraph "HuggingFace Standards"
        from_pretrained["from_pretrained() method"]
        model_index["model_index.json"]
        subfolder_structure["subfolder structure"]
    end
    
    WanT2V --> WanPipeline_Class
    WanI2V --> WanI2VPipeline_Class
    WanVAE --> AutoencoderKLWan_Class
    UniPCScheduler --> DiffusersScheduler
    
    WanPipeline_Class --> from_pretrained
    WanI2VPipeline_Class --> from_pretrained
    AutoencoderKLWan_Class --> model_index
    DiffusersScheduler --> subfolder_structure
```

Sources: [README.md:33](), [README.md:223-253](), [README.md:335-375]()

## Available Pipeline Classes

The Diffusers integration provides two main pipeline classes that wrap Wan2.1's generation capabilities:

| Pipeline Class | Purpose | Supported Models | CLI Equivalent | Status |
|---|---|---|---|---|
| `WanPipeline` | Text-to-Video generation | T2V-14B, T2V-1.3B | `--task t2v-14B`, `--task t2v-1.3B` | ✅ Available |
| `WanImageToVideoPipeline` | Image-to-Video generation | I2V-14B-720P, I2V-14B-480P | `--task i2v-14B` | ✅ Available |
| Future FLF2V Pipeline | First-Last-Frame-to-Video | FLF2V-14B | `--task flf2v-14B` | ❌ Planned |
| Future VACE Pipeline | Video Creation and Editing | VACE-14B, VACE-1.3B | `--task vace-14B`, `--task vace-1.3B` | ❌ Planned |

**Pipeline Method Signatures**

The pipeline classes expose standardized `__call__` methods that accept different parameter combinations based on the generation task.

```mermaid
graph TB
    subgraph "WanPipeline.__call__()"
        T2V_Params["prompt: str<br/>negative_prompt: str<br/>height: int<br/>width: int<br/>num_frames: int<br/>guidance_scale: float"]
        T2V_Output["VideoOutput<br/>.frames[0]"]
    end
    
    subgraph "WanImageToVideoPipeline.__call__()"
        I2V_Params["image: PIL.Image<br/>prompt: str<br/>negative_prompt: str<br/>height: int<br/>width: int<br/>num_frames: int<br/>guidance_scale: float"]
        I2V_Output["VideoOutput<br/>.frames[0]"]
    end
    
    subgraph "Common Processing Pipeline"
        TextEncoding["T5EncoderModel.encode()"]
        ImageEncoding["CLIPVisionModel.encode()"]
        NoiseInit["torch.randn() initialization"]
        Denoising["UniPCMultistepScheduler.step()"]
        VAEDecode["AutoencoderKLWan.decode()"]
    end
    
    T2V_Params --> TextEncoding
    I2V_Params --> TextEncoding
    I2V_Params --> ImageEncoding
    
    TextEncoding --> NoiseInit
    ImageEncoding --> NoiseInit
    NoiseInit --> Denoising
    Denoising --> VAEDecode
    VAEDecode --> T2V_Output
    VAEDecode --> I2V_Output
```

Sources: [README.md:56](), [README.md:63](), [README.md:70](), [README.md:77](), [README.md:232-250](), [README.md:367-374]()

## Text-to-Video Pipeline Usage

The `WanPipeline` class provides standardized text-to-video generation through the Diffusers framework.

### Basic Usage Pattern

The exact implementation follows the pattern shown in the repository documentation:

```python
import torch
from diffusers.utils import export_to_video
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler

# Available models: Wan-AI/Wan2.1-T2V-14B-Diffusers, Wan-AI/Wan2.1-T2V-1.3B-Diffusers
model_id = "Wan-AI/Wan2.1-T2V-14B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
flow_shift = 5.0 # 5.0 for 720P, 3.0 for 480P
scheduler = UniPCMultistepScheduler(prediction_type='flow_prediction', use_flow_sigmas=True, num_train_timesteps=1000, flow_shift=flow_shift)
pipe = WanPipeline.from_pretrained(model_id, vae=vae, torch_dtype=torch.bfloat16)
pipe.scheduler = scheduler
pipe.to("cuda")

prompt = "A cat and a dog baking a cake together in a kitchen. The cat is carefully measuring flour, while the dog is stirring the batter with a wooden spoon. The kitchen is cozy, with sunlight streaming through the window."
negative_prompt = "Bright tones, overexposed, static, blurred details, subtitles, style, works, paintings, images, static, overall gray, worst quality, low quality, JPEG compression residue, ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn faces, deformed, disfigured, misshapen limbs, fused fingers, still picture, messy background, three legs, many people in the background, walking backwards"

output = pipe(
     prompt=prompt,
     negative_prompt=negative_prompt,
     height=720,
     width=1280,
     num_frames=81,
     guidance_scale=5.0,
    ).frames[0]
export_to_video(output, "output.mp4", fps=16)
```

### Model-Specific Parameters

| Model Repository | Resolution Support | flow_shift Value | torch_dtype |
|---|---|---|---|
| `Wan-AI/Wan2.1-T2V-14B-Diffusers` | 720P, 480P | 5.0 (720P), 3.0 (480P) | `torch.bfloat16` |
| `Wan-AI/Wan2.1-T2V-1.3B-Diffusers` | 480P | 3.0 | `torch.bfloat16` |

### Key Parameters

| Parameter | Type | Description | Default | Notes |
|---|---|---|---|---|
| `prompt` | str | Text description of desired video | Required | |
| `negative_prompt` | str | Text describing what to avoid | Optional | Improves quality |
| `height` | int | Video height in pixels | 720 | Must be compatible with model |
| `width` | int | Video width in pixels | 1280 | Must be compatible with model |
| `num_frames` | int | Number of frames to generate | 81 | Fixed for Wan2.1 models |
| `guidance_scale` | float | CFG guidance strength | 5.0 | Higher = more prompt adherence |
| `flow_shift` | float | Flow matching parameter | 5.0 (720P), 3.0 (480P) | Resolution-dependent |

Sources: [README.md:223-253](), [README.md:232-233]()

## Image-to-Video Pipeline Usage

The `WanImageToVideoPipeline` class enables image-to-video generation with text guidance.

### Basic Usage Pattern

The exact implementation follows the pattern shown in the repository documentation:

```python
import torch
import numpy as np
from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
from diffusers.utils import export_to_video, load_image
from transformers import CLIPVisionModel

# Available models: Wan-AI/Wan2.1-I2V-14B-480P-Diffusers, Wan-AI/Wan2.1-I2V-14B-720P-Diffusers
model_id = "Wan-AI/Wan2.1-I2V-14B-720P-Diffusers"
image_encoder = CLIPVisionModel.from_pretrained(model_id, subfolder="image_encoder", torch_dtype=torch.float32)
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(model_id, vae=vae, image_encoder=image_encoder, torch_dtype=torch.bfloat16)
pipe.to("cuda")

image = load_image(
    "https://huggingface.co/datasets/huggingface/documentation-images/resolve/main/diffusers/astronaut.jpg"
)
max_area = 720 * 1280
aspect_ratio = image.height / image.width
mod_value = pipe.vae_scale_factor_spatial * pipe.transformer.config.patch_size[1]
height = round(np.sqrt(max_area * aspect_ratio)) // mod_value * mod_value
width = round(np.sqrt(max_area / aspect_ratio)) // mod_value * mod_value
image = image.resize((width, height))
prompt = (
    "An astronaut hatching from an egg, on the surface of the moon, the darkness and depth of space realised in "
    "the background. High quality, ultrarealistic detail and breath-taking movie-like camera shot."
)
negative_prompt = "Bright tones, overexposed, static, blurred details, subtitles, style, works, paintings, images, static, overall gray, worst quality, low quality, JPEG compression residue, ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn faces, deformed, disfigured, misshapen limbs, fused fingers, still picture, messy background, three legs, many people in the background, walking backwards"

output = pipe(
    image=image,
    prompt=prompt,
    negative_prompt=negative_prompt,
    height=height, width=width,
    num_frames=81,
    guidance_scale=5.0
).frames[0]
export_to_video(output, "output.mp4", fps=16)
```

### Image Processing Requirements

The I2V pipeline requires specific image preprocessing to ensure compatibility with the model's spatial dimensions:

**Dimension Calculation Algorithm**
```python
max_area = 720 * 1280  # For 720P model
aspect_ratio = image.height / image.width
mod_value = pipe.vae_scale_factor_spatial * pipe.transformer.config.patch_size[1]
height = round(np.sqrt(max_area * aspect_ratio)) // mod_value * mod_value
width = round(np.sqrt(max_area / aspect_ratio)) // mod_value * mod_value
```

**Processing Steps**
1. **Aspect Ratio Preservation**: Input images maintain their original aspect ratio
2. **Dimension Alignment**: Dimensions must be divisible by `vae_scale_factor_spatial * patch_size[1]`
3. **Area Constraint**: Total pixel area constrained by model resolution (720P or 480P)

### Model-Specific Configurations

| Model Repository | Max Area | Typical Output Size | Notes |
|---|---|---|---|
| `Wan-AI/Wan2.1-I2V-14B-720P-Diffusers` | 720 × 1280 | 720P videos | High resolution |
| `Wan-AI/Wan2.1-I2V-14B-480P-Diffusers` | 480 × 832 | 480P videos | Standard resolution |

Sources: [README.md:335-375](), [README.md:345-346]()

## Model Repository Structure

Wan2.1 Diffusers models are hosted on HuggingFace Hub with standardized repository structures that follow Diffusers' conventions.

### Available Model Repositories

| Repository | Model Type | Resolution | Size | CLI Equivalent |
|---|---|---|---|---|
| `Wan-AI/Wan2.1-T2V-14B-Diffusers` | Text-to-Video | 720P/480P | 14B parameters | `--ckpt_dir ./Wan2.1-T2V-14B` |
| `Wan-AI/Wan2.1-T2V-1.3B-Diffusers` | Text-to-Video | 480P | 1.3B parameters | `--ckpt_dir ./Wan2.1-T2V-1.3B` |
| `Wan-AI/Wan2.1-I2V-14B-720P-Diffusers` | Image-to-Video | 720P | 14B parameters | `--ckpt_dir ./Wan2.1-I2V-14B-720P` |
| `Wan-AI/Wan2.1-I2V-14B-480P-Diffusers` | Image-to-Video | 480P | 14B parameters | `--ckpt_dir ./Wan2.1-I2V-14B-480P` |

### Repository Structure

**HuggingFace Hub Model Organization**

```mermaid
graph TB
    subgraph "Repository Root"
        Repo["Wan-AI/Wan2.1-T2V-14B-Diffusers"]
        ModelIndex["model_index.json<br/>_class_name: WanPipeline"]
        README["README.md<br/>Usage Examples"]
    end
    
    subgraph "Component Subfolders"
        VAE["vae/<br/>AutoencoderKLWan<br/>config.json<br/>diffusion_pytorch_model.safetensors"]
        Transformer["transformer/<br/>DiT Model<br/>config.json<br/>diffusion_pytorch_model.safetensors"]
        TextEncoder["text_encoder/<br/>T5EncoderModel<br/>config.json<br/>model.safetensors"]
        ImageEncoder["image_encoder/<br/>CLIPVisionModel<br/>config.json<br/>model.safetensors"]
        Scheduler["scheduler/<br/>UniPCMultistepScheduler<br/>scheduler_config.json"]
    end
    
    subgraph "from_pretrained() Loading"
        LoadPipeline["WanPipeline.from_pretrained()"]
        LoadVAE["AutoencoderKLWan.from_pretrained()<br/>subfolder='vae'"]
        LoadTextEncoder["T5EncoderModel.from_pretrained()<br/>subfolder='text_encoder'"]
        LoadImageEncoder["CLIPVisionModel.from_pretrained()<br/>subfolder='image_encoder'"]
    end
    
    Repo --> ModelIndex
    Repo --> README
    Repo --> VAE
    Repo --> Transformer
    Repo --> TextEncoder
    Repo --> ImageEncoder
    Repo --> Scheduler
    
    ModelIndex --> LoadPipeline
    VAE --> LoadVAE
    TextEncoder --> LoadTextEncoder
    ImageEncoder --> LoadImageEncoder
```

### Component Configuration Files

Each subfolder contains standardized configuration files that enable component loading:

| Component | Config File | Key Settings | Purpose |
|---|---|---|---|
| `vae/config.json` | `AutoencoderKLWan` configuration | `latent_channels`, `in_channels`, `out_channels` | VAE architecture |
| `transformer/config.json` | DiT model configuration | `num_layers`, `hidden_size`, `num_heads` | Transformer architecture |
| `text_encoder/config.json` | T5 encoder configuration | `vocab_size`, `d_model`, `num_layers` | Text encoding |
| `image_encoder/config.json` | CLIP vision configuration | `hidden_size`, `num_hidden_layers` | Image encoding |
| `scheduler/scheduler_config.json` | Scheduler configuration | `prediction_type`, `num_train_timesteps` | Sampling schedule |

Sources: [README.md:232-233](), [README.md:347-348]()

## Scheduler Configuration

Wan2.1 uses Flow Matching with the `UniPCMultistepScheduler` for generation. The scheduler configuration varies by resolution and must be set up correctly for proper generation.

### Flow Shift Parameters

| Resolution | Flow Shift Value | Usage | Model Compatibility |
|---|---|---|---|
| 720P | 5.0 | High resolution generation | T2V-14B, I2V-14B-720P |
| 480P | 3.0 | Standard resolution generation | T2V-1.3B, I2V-14B-480P |

### Scheduler Initialization

The scheduler must be configured with Flow Matching-specific parameters:

```python
from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler

scheduler = UniPCMultistepScheduler(
    prediction_type='flow_prediction',
    use_flow_sigmas=True,
    num_train_timesteps=1000,
    flow_shift=flow_shift  # Resolution-dependent
)
pipe.scheduler = scheduler
```

**Critical Configuration Parameters**

| Parameter | Value | Purpose | Notes |
|---|---|---|---|
| `prediction_type` | `'flow_prediction'` | Flow Matching compatibility | Required for Wan2.1 |
| `use_flow_sigmas` | `True` | Flow-based noise schedule | Required for Wan2.1 |
| `num_train_timesteps` | `1000` | Training timesteps | Fixed for Wan2.1 models |
| `flow_shift` | `5.0` or `3.0` | Resolution-dependent shift | Critical for quality |

**Scheduler Integration with Pipeline**

```mermaid
graph LR
    subgraph "Scheduler Configuration"
        FlowShift["flow_shift parameter<br/>5.0 (720P) or 3.0 (480P)"]
        UniPCConfig["UniPCMultistepScheduler<br/>prediction_type='flow_prediction'<br/>use_flow_sigmas=True"]
        TrainingSteps["num_train_timesteps=1000"]
    end
    
    subgraph "Pipeline Integration"
        PipelineInit["pipe = WanPipeline.from_pretrained()"]
        SchedulerAssign["pipe.scheduler = scheduler"]
        GenerationCall["pipe.__call__()"]
    end
    
    subgraph "Generation Process"
        NoiseSchedule["Flow-based noise schedule"]
        IterativeDenoising["Iterative denoising steps"]
        QualityOutput["High-quality video output"]
    end
    
    FlowShift --> UniPCConfig
    UniPCConfig --> TrainingSteps
    TrainingSteps --> PipelineInit
    PipelineInit --> SchedulerAssign
    SchedulerAssign --> GenerationCall
    GenerationCall --> NoiseSchedule
    NoiseSchedule --> IterativeDenoising
    IterativeDenoising --> QualityOutput
```

The scheduler parameters are optimized for Wan2.1's Flow Matching training approach and should not be modified for optimal performance.

Sources: [README.md:235-236]()

## Current Limitations

The Diffusers integration currently has several limitations that are planned for future releases:

### Missing Features

| Feature | Status | Impact |
|---|---|---|
| Prompt Extension | ❌ Not Integrated | Reduced prompt enhancement capabilities |
| Multi-GPU Inference | ❌ Not Integrated | Limited to single-GPU generation |
| FLF2V Pipeline | ❌ Not Available | No First-Last-Frame-to-Video support |
| VACE Pipeline | ❌ Not Available | No video editing capabilities |

### Workarounds

1. **Prompt Extension**: Use the CLI interface with `--use_prompt_extend` for enhanced prompts
2. **Multi-GPU**: Use the CLI interface with `--dit_fsdp --t5_fsdp` for distributed inference
3. **FLF2V/VACE**: Use respective CLI or Gradio interfaces

Future updates will address these limitations to provide complete feature parity with the native CLI interface.

Sources: [README.md:251](), [README.md:375](), [README.md:53-75]()

---

# Page: Core Generation Models

# Core Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/__init__.py](wan/__init__.py)
- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This document provides detailed documentation of the core model implementations that form the foundation of Wan2.1's video generation capabilities. These models represent the primary generation engines that power all video creation tasks in the system.

For detailed usage guides of specific models, see sections [6.1](#6.1) through [6.4](#6.4). For information about user interfaces that utilize these models, see [User Interfaces](#5). For architectural overview of how these models fit into the broader system, see [Architecture](#2).

## Model Class Implementation Overview

The core generation models are implemented as Python classes in the `wan` package, each specializing in different video generation tasks. All models share common architectural components including the diffusion transformer backbone (`WanModel`), 3D causal VAE (`WanVAE`), and text encoding capabilities (`T5EncoderModel`).

## Core Model Classes and Architecture

The core generation models in Wan2.1 are implemented as distinct classes, each specializing in different types of video generation tasks. All models share common architectural components but differ in their input processing and conditioning mechanisms.

```mermaid
graph TD
    subgraph "Core Model Classes"
        WanT2V["WanT2V<br/>wan/text2video.py"]
        WanI2V["WanI2V<br/>wan/image2video.py"]
        WanFLF2V["WanFLF2V<br/>wan/first_last_frame2video.py"]
        WanVace["WanVace<br/>wan/vace.py"]
        WanVaceMP["WanVaceMP<br/>wan/vace.py"]
    end
    
    subgraph "Shared Components"
        T5EncoderModel["T5EncoderModel<br/>wan/modules/t5.py"]
        CLIPModel["CLIPModel<br/>wan/modules/clip.py"]
        WanVAE["WanVAE<br/>wan/modules/vae.py"]
        WanModel["WanModel<br/>wan/modules/model.py"]
    end
    
    subgraph "Input Processing"
        TextPrompt["Text Prompts"]
        ImageInput["Image Files"]
        FramePair["First & Last Frames"]
        VideoInput["Source Videos"]
    end
    
    TextPrompt --> WanT2V
    TextPrompt --> WanI2V
    TextPrompt --> WanFLF2V
    TextPrompt --> WanVace
    TextPrompt --> WanVaceMP
    
    ImageInput --> WanI2V
    FramePair --> WanFLF2V
    VideoInput --> WanVace
    VideoInput --> WanVaceMP
    
    WanT2V --> T5EncoderModel
    WanI2V --> T5EncoderModel
    WanFLF2V --> T5EncoderModel
    WanVace --> T5EncoderModel
    WanVaceMP --> T5EncoderModel
    
    WanI2V --> CLIPModel
    WanFLF2V --> CLIPModel
    
    WanT2V --> WanVAE
    WanI2V --> WanVAE
    WanFLF2V --> WanVAE
    WanVace --> WanVAE
    WanVaceMP --> WanVAE
    
    WanT2V --> WanModel
    WanI2V --> WanModel
    WanFLF2V --> WanModel
    WanVace --> WanModel
    WanVaceMP --> WanModel
```

**Sources:** [wan/__init__.py:1-6](), [wan/text2video.py:18-87]()

## Model Import Structure

The core generation models are exposed through the main `wan` package namespace, providing a clean API for importing and instantiating the different model types.

```mermaid
graph LR
    subgraph "wan Package Structure"
        WanInit["wan/__init__.py"]
        T2VModule["wan/text2video.py"]
        I2VModule["wan/image2video.py"]
        FLF2VModule["wan/first_last_frame2video.py"]
        VaceModule["wan/vace.py"]
    end
    
    subgraph "Exported Classes"
        WanT2VClass["WanT2V"]
        WanI2VClass["WanI2V"]
        WanFLF2VClass["WanFLF2V"]
        WanVaceClass["WanVace"]
        WanVaceMPClass["WanVaceMP"]
    end
    
    subgraph "Supporting Modules"
        ConfigsModule["wan.configs"]
        DistributedModule["wan.distributed"]
        ModulesPackage["wan.modules"]
    end
    
    WanInit --> WanT2VClass
    WanInit --> WanI2VClass
    WanInit --> WanFLF2VClass
    WanInit --> WanVaceClass
    WanInit --> WanVaceMPClass
    
    T2VModule --> WanT2VClass
    I2VModule --> WanI2VClass
    FLF2VModule --> WanFLF2VClass
    VaceModule --> WanVaceClass
    VaceModule --> WanVaceMPClass
    
    WanInit --> ConfigsModule
    WanInit --> DistributedModule
    WanInit --> ModulesPackage
```

**Sources:** [wan/__init__.py:1-6]()

## Model Initialization Architecture

All core models follow a consistent initialization pattern with support for distributed computing features including FSDP sharding and USP (Unified Sequence Parallelism).

```mermaid
graph TD
    subgraph "Model Initialization Process"
        ConfigLoad["config: EasyDict"]
        CheckpointDir["checkpoint_dir: str"]
        DeviceSetup["device_id: int"]
        DistributedFlags["t5_fsdp, dit_fsdp, use_usp: bool"]
    end
    
    subgraph "Component Initialization"
        T5Init["T5EncoderModel.__init__()"]
        VAEInit["WanVAE.__init__()"]
        ModelInit["WanModel.from_pretrained()"]
        ShardInit["shard_model() if FSDP enabled"]
    end
    
    subgraph "Distributed Features"
        FSDPShard["FSDP Parameter Sharding"]
        USPParallel["USP Sequence Parallelism"]
        MultiGPU["Multi-GPU Support"]
    end
    
    ConfigLoad --> T5Init
    CheckpointDir --> T5Init
    CheckpointDir --> VAEInit
    CheckpointDir --> ModelInit
    DeviceSetup --> T5Init
    DeviceSetup --> VAEInit
    DeviceSetup --> ModelInit
    
    DistributedFlags --> FSDPShard
    DistributedFlags --> USPParallel
    FSDPShard --> ShardInit
    USPParallel --> MultiGPU
    
    T5Init --> ShardInit
    ModelInit --> ShardInit
```

**Sources:** [wan/text2video.py:31-111](), [wan/distributed/fsdp.py:12-34]()

## Model Specialization Overview

Each core model class is designed for specific video generation scenarios, with tailored input processing and conditioning mechanisms:

| Model Class | Primary Use Case | Input Requirements | Output Format |
|-------------|------------------|-------------------|---------------|
| `WanT2V` | Text-to-Video Generation | Text prompts only | Video sequences from noise |
| `WanI2V` | Image-to-Video Generation | Text prompts + input images | Video sequences extending from images |
| `WanFLF2V` | Frame Interpolation | Text prompts + first/last frames | Video sequences between keyframes |
| `WanVace` | Video Editing (Single Process) | Text prompts + source videos | Modified video sequences |
| `WanVaceMP` | Video Editing (Multi-Process) | Text prompts + source videos | Modified video sequences (parallel processing) |

**Sources:** [wan/__init__.py:1-6]()

## Generation Pipeline Architecture

The core generation models implement a sophisticated diffusion-based video generation pipeline with distributed computing support and advanced sampling techniques.

```mermaid
graph TD
    subgraph "Generation Pipeline"
        InputPrompt["input_prompt: str"]
        Parameters["size, frame_num, shift, guide_scale"]
        TextEncoding["text_encoder.encode()"]
        NoiseInit["torch.randn() with seed"]
        DiffusionLoop["Diffusion Sampling Loop"]
        VAEDecode["vae.decode()"]
        OutputVideo["Generated Video Tensor"]
    end
    
    subgraph "Sampling Components"
        Schedulers["FlowUniPCMultistepScheduler<br/>FlowDPMSolverMultistepScheduler"]
        NoisePredictor["model.forward()"]
        CFGuidance["Classifier-Free Guidance"]
        StepUpdate["scheduler.step()"]
    end
    
    subgraph "Distributed Features"
        ModelOffload["CPU Offloading"]
        FSDPSync["FSDP Synchronization"]
        USPSplit["USP Sequence Splitting"]
    end
    
    InputPrompt --> TextEncoding
    Parameters --> NoiseInit
    TextEncoding --> DiffusionLoop
    NoiseInit --> DiffusionLoop
    
    DiffusionLoop --> Schedulers
    DiffusionLoop --> NoisePredictor
    NoisePredictor --> CFGuidance
    CFGuidance --> StepUpdate
    StepUpdate --> DiffusionLoop
    
    DiffusionLoop --> VAEDecode
    VAEDecode --> OutputVideo
    
    ModelOffload --> NoisePredictor
    FSDPSync --> NoisePredictor
    USPSplit --> NoisePredictor
```

**Sources:** [wan/text2video.py:114-271](), [wan/text2video.py:21-26]()

## Distributed Computing Integration

The core models support advanced distributed computing features for efficient multi-GPU inference and training.

```mermaid
graph TD
    subgraph "FSDP Sharding"
        FSDPConfig["shard_model()"]
        ParameterSharding["Parameter Sharding"]
        AutoWrapPolicy["lambda_auto_wrap_policy"]
        MixedPrecision["Mixed Precision Support"]
    end
    
    subgraph "USP Sequence Parallelism"
        USPInit["use_usp=True"]
        SequenceParallel["get_sequence_parallel_world_size()"]
        AttentionForward["usp_attn_forward()"]
        DiTForward["usp_dit_forward()"]
    end
    
    subgraph "Memory Management"
        CPUOffload["CPU Offloading"]
        ModelFree["free_model()"]
        CacheEmpty["torch.cuda.empty_cache()"]
        GarbageCollect["gc.collect()"]
    end
    
    FSDPConfig --> ParameterSharding
    FSDPConfig --> AutoWrapPolicy
    FSDPConfig --> MixedPrecision
    
    USPInit --> SequenceParallel
    SequenceParallel --> AttentionForward
    SequenceParallel --> DiTForward
    
    CPUOffload --> ModelFree
    ModelFree --> CacheEmpty
    CacheEmpty --> GarbageCollect
```

**Sources:** [wan/distributed/fsdp.py:12-43](), [wan/text2video.py:90-103](), [wan/text2video.py:257-267]()

## Shared Component Architecture

All core generation models rely on a common set of architectural components that handle different aspects of the video generation pipeline. These shared components ensure consistency across different model types while allowing for specialization.

The primary shared components include:
- **T5EncoderModel**: Handles text encoding for all models that accept text prompts
- **CLIPModel**: Provides visual feature extraction for image-conditioned models
- **Wan-VAE**: Manages the latent space encoding/decoding for all video generation
- **Video Diffusion DiT**: Serves as the transformer backbone for the diffusion process

This shared architecture enables efficient resource utilization and consistent behavior across different generation tasks while maintaining the flexibility for model-specific customizations and optimizations.

**Sources:** [wan/__init__.py:1-6]()

---

# Page: Text-to-Video (WanT2V)

# Text-to-Video (WanT2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/text2video.py](wan/text2video.py)

</details>



## Purpose and Scope

This document covers the `WanT2V` class implementation, which provides the core text-to-video generation functionality in Wan2.1. This page focuses on the model architecture, internal components, and programmatic API for developers integrating WanT2V into applications.

For user-facing interfaces and command-line usage, see [Command Line Interface](#3) and [Gradio Web Interfaces](#5.1). For distributed training strategies, see [Distributed Processing](#8.1).

## Architecture Overview

The `WanT2V` class orchestrates multiple neural network components to transform text prompts into video sequences through a diffusion-based generation process.

### Core Component Architecture

```mermaid
graph TB
    subgraph "WanT2V_Class_Architecture"
        WanT2V_Init["WanT2V.__init__()"]
        WanT2V_Generate["WanT2V.generate()"]
    end
    
    subgraph "Text_Processing_Pipeline"
        T5EncoderModel["T5EncoderModel<br/>text_encoder"]
        T5Tokenizer["T5 Tokenizer<br/>tokenizer_path"]
        TextContext["Text Context<br/>Embeddings"]
    end
    
    subgraph "Diffusion_Generation_Core"
        WanModel_DiT["WanModel<br/>Transformer DiT"]
        FlowScheduler["Flow Schedulers<br/>UniPC/DPM++"]
        NoisePredictor["Noise Prediction<br/>CFG Guidance"]
    end
    
    subgraph "Video_Encoding_Decoding"
        WanVAE_Encoder["WanVAE.encode()<br/>Image→Latent"]
        WanVAE_Decoder["WanVAE.decode()<br/>Latent→Video"]
        LatentSpace["Latent Representations<br/>z_dim channels"]
    end
    
    subgraph "Distributed_Processing"
        FSDP_Sharding["FSDP Sharding<br/>shard_model()"]
        USP_Strategy["USP Strategy<br/>usp_dit_forward()"]
        CPU_Offloading["CPU Offloading<br/>offload_model"]
    end
    
    WanT2V_Init --> T5EncoderModel
    WanT2V_Init --> WanModel_DiT
    WanT2V_Init --> WanVAE_Encoder
    WanT2V_Init --> WanVAE_Decoder
    
    WanT2V_Generate --> T5EncoderModel
    T5EncoderModel --> T5Tokenizer
    T5Tokenizer --> TextContext
    
    TextContext --> WanModel_DiT
    WanModel_DiT --> FlowScheduler
    FlowScheduler --> NoisePredictor
    NoisePredictor --> WanModel_DiT
    
    NoisePredictor --> LatentSpace
    LatentSpace --> WanVAE_Decoder
    
    WanModel_DiT -.-> FSDP_Sharding
    WanModel_DiT -.-> USP_Strategy
    T5EncoderModel -.-> CPU_Offloading
```

Sources: [wan/text2video.py:29-272]()

### Generation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant WanT2V
    participant T5EncoderModel
    participant WanModel
    participant FlowScheduler
    participant WanVAE
    
    User->>WanT2V: "generate(input_prompt, size, frame_num, ...)"
    WanT2V->>T5EncoderModel: "encode text prompts"
    T5EncoderModel->>WanT2V: "context embeddings"
    
    WanT2V->>WanT2V: "initialize noise tensor"
    WanT2V->>FlowScheduler: "set_timesteps(sampling_steps, shift)"
    
    loop "Denoising Steps"
        WanT2V->>WanModel: "forward(latents, timestep, context)"
        WanModel->>WanT2V: "noise_pred_cond"
        WanT2V->>WanModel: "forward(latents, timestep, context_null)"
        WanModel->>WanT2V: "noise_pred_uncond"
        WanT2V->>WanT2V: "apply CFG guidance"
        WanT2V->>FlowScheduler: "step(noise_pred, timestep, latents)"
        FlowScheduler->>WanT2V: "updated latents"
    end
    
    WanT2V->>WanVAE: "decode(final_latents)"
    WanVAE->>WanT2V: "video frames"
    WanT2V->>User: "generated video tensor"
```

Sources: [wan/text2video.py:114-271]()

## Key Components

### WanT2V Class Initialization

The `WanT2V` class requires several key parameters for initialization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config` | EasyDict | Required | Model configuration from config.py |
| `checkpoint_dir` | str | Required | Path to model checkpoints |
| `device_id` | int | 0 | Target GPU device ID |
| `rank` | int | 0 | Process rank for distributed training |
| `t5_fsdp` | bool | False | Enable FSDP sharding for T5 model |
| `dit_fsdp` | bool | False | Enable FSDP sharding for DiT model |
| `use_usp` | bool | False | Enable USP distribution strategy |
| `t5_cpu` | bool | False | Place T5 model on CPU |

Sources: [wan/text2video.py:31-62]()

### Text Encoding Pipeline

The text encoding uses Google's UMT5-XXL model through the `T5EncoderModel` wrapper:

```mermaid
graph LR
    InputPrompt["Input Prompt<br/>String"]
    T5Tokenizer["T5 Tokenizer<br/>tokenizer_path"]
    T5Model["T5 Encoder Model<br/>text_len config"]
    ContextEmbeddings["Context Embeddings<br/>Text Features"]
    
    InputPrompt --> T5Tokenizer
    T5Tokenizer --> T5Model
    T5Model --> ContextEmbeddings
    
    subgraph "Configuration"
        TextLen["config.text_len"]
        T5Dtype["config.t5_dtype"]
        T5Checkpoint["config.t5_checkpoint"]
    end
    
    TextLen --> T5Model
    T5Dtype --> T5Model
    T5Checkpoint --> T5Model
```

The T5 encoder is initialized with specific configuration parameters and can be optionally sharded using FSDP or placed on CPU for memory optimization.

Sources: [wan/text2video.py:72-78](), [wan/text2video.py:174-184]()

### Video Generation Core

The core generation process uses a Diffusion Transformer (DiT) architecture through the `WanModel` class:

```mermaid
graph TB
    subgraph "Latent_Space_Dimensions"
        TargetShape["target_shape<br/>(z_dim, F_latent, H_latent, W_latent)"]
        FrameCalc["F_latent = (F-1)//vae_stride[0] + 1"]
        SpatialCalc["H_latent = size[1]//vae_stride[1]<br/>W_latent = size[0]//vae_stride[2]"]
    end
    
    subgraph "Sequence_Length_Calculation"
        SeqLen["seq_len = ceil((H_latent * W_latent) /<br/>(patch_size[1] * patch_size[2]) *<br/>F_latent / sp_size) * sp_size"]
    end
    
    subgraph "Diffusion_Process"
        NoiseInit["Initial Noise<br/>torch.randn(target_shape)"]
        TimestepLoop["Timestep Loop<br/>tqdm(timesteps)"]
        NoisePredict["Noise Prediction<br/>model(latents, t, context)"]
        CFGGuidance["CFG Guidance<br/>uncond + guide_scale * (cond - uncond)"]
        SchedulerStep["Scheduler Step<br/>sample_scheduler.step()"]
    end
    
    TargetShape --> NoiseInit
    SeqLen --> NoisePredict
    NoiseInit --> TimestepLoop
    TimestepLoop --> NoisePredict
    NoisePredict --> CFGGuidance
    CFGGuidance --> SchedulerStep
    SchedulerStep --> TimestepLoop
```

Sources: [wan/text2video.py:159-255]()

## Flow Matching Schedulers

WanT2V supports two flow matching schedulers for the diffusion process:

### UniPC Scheduler
- **Class**: `FlowUniPCMultistepScheduler`
- **Default**: Used when `sample_solver='unipc'`
- **Parameters**: `num_train_timesteps`, `shift`, `use_dynamic_shifting=False`

### DPM++ Scheduler  
- **Class**: `FlowDPMSolverMultistepScheduler`
- **Usage**: Used when `sample_solver='dpm++'`
- **Sampling**: Uses `get_sampling_sigmas()` and `retrieve_timesteps()`

Sources: [wan/text2video.py:206-225]()

## Distributed Processing Support

### FSDP Integration

WanT2V supports Fully Sharded Data Parallel (FSDP) for both T5 and DiT models:

```mermaid
graph TB
    subgraph "FSDP_Configuration"
        ShardModel["shard_model()<br/>wan/distributed/fsdp.py"]
        ShardingStrategy["ShardingStrategy.FULL_SHARD"]
        MixedPrecision["MixedPrecision<br/>param_dtype=bfloat16"]
        AutoWrapPolicy["lambda_auto_wrap_policy<br/>model.blocks"]
    end
    
    subgraph "Model_Sharding"
        T5_FSDP["T5 Model<br/>t5_fsdp=True"]
        DiT_FSDP["DiT Model<br/>dit_fsdp=True"]
    end
    
    ShardModel --> T5_FSDP
    ShardModel --> DiT_FSDP
    ShardingStrategy --> ShardModel
    MixedPrecision --> ShardModel
    AutoWrapPolicy --> ShardModel
```

Sources: [wan/text2video.py:107-110](), [wan/distributed/fsdp.py:12-34]()

### USP (Unified Sequence Parallelism)

When `use_usp=True`, WanT2V applies sequence parallelism optimizations:

- **Attention Forward**: `usp_attn_forward` method replacement
- **DiT Forward**: `usp_dit_forward` method replacement  
- **Sequence Parallel Size**: Retrieved from `get_sequence_parallel_world_size()`

Sources: [wan/text2video.py:90-103]()

## API Reference

### WanT2V.generate()

The primary method for text-to-video generation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_prompt` | str | Required | Text prompt for content generation |
| `size` | tuple[int] | (1280, 720) | Video resolution (width, height) |
| `frame_num` | int | 81 | Number of frames (must be 4n+1) |
| `shift` | float | 5.0 | Noise schedule shift parameter |
| `sample_solver` | str | 'unipc' | Solver type ('unipc' or 'dpm++') |
| `sampling_steps` | int | 50 | Number of diffusion steps |
| `guide_scale` | float | 5.0 | Classifier-free guidance scale |
| `n_prompt` | str | "" | Negative prompt |
| `seed` | int | -1 | Random seed (-1 for random) |
| `offload_model` | bool | True | Enable model CPU offloading |

**Returns**: `torch.Tensor` with shape `(C, N, H, W)` where C=3 (RGB), N=frame_num, H=height, W=width.

Sources: [wan/text2video.py:114-157]()

### Memory Optimization

WanT2V provides several memory optimization strategies:

1. **Model Offloading**: Automatically moves models to CPU when `offload_model=True`
2. **T5 CPU Placement**: Keeps T5 model on CPU when `t5_cpu=True`
3. **Garbage Collection**: Explicit cleanup of tensors and CUDA cache
4. **FSDP Sharding**: Distributes model parameters across GPUs

Sources: [wan/text2video.py:178-179](), [wan/text2video.py:257-267]()

---

# Page: Image-to-Video (WanI2V)

# Image-to-Video (WanI2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/image2video.py](wan/image2video.py)

</details>



This document covers the WanI2V model implementation, which generates video sequences from static images guided by text prompts. The WanI2V system transforms input images into temporally coherent video frames using a diffusion-based approach.

For text-to-video generation without image input, see [Text-to-Video (WanT2V)](#6.1). For frame interpolation between first and last frames, see [First-Last-Frame-to-Video (WanFLF2V)](#6.3).

## Architecture Overview

The WanI2V model combines multiple neural network components to process image and text inputs and generate video sequences through a diffusion process.

### Core Model Components

```mermaid
graph TD
    subgraph "Input Processing"
        IMG["Input Image<br/>(PIL.Image)"]
        TXT["Text Prompt<br/>(str)"]
        NEG["Negative Prompt<br/>(str)"]
    end
    
    subgraph "WanI2V Class Components"
        T5["T5EncoderModel<br/>self.text_encoder"]
        CLIP["CLIPModel<br/>self.clip"]
        VAE["WanVAE<br/>self.vae"]
        WANMODEL["WanModel<br/>self.model"]
    end
    
    subgraph "Processing Pipeline"
        ENCODE["Encoding Phase"]
        DIFFUSION["Diffusion Process"]
        DECODE["VAE Decoding"]
    end
    
    subgraph "Output"
        VIDEO["Generated Video<br/>torch.Tensor"]
    end
    
    IMG --> CLIP
    TXT --> T5
    NEG --> T5
    
    T5 --> ENCODE
    CLIP --> ENCODE
    VAE --> ENCODE
    
    ENCODE --> DIFFUSION
    WANMODEL --> DIFFUSION
    DIFFUSION --> DECODE
    VAE --> DECODE
    DECODE --> VIDEO
```

**Sources:** [wan/image2video.py:32-351]()

### Model Initialization Architecture

```mermaid
graph TB
    subgraph "WanI2V.__init__"
        CONFIG["config<br/>(EasyDict)"]
        CHECKPOINT["checkpoint_dir<br/>(str)"]
        DEVICE["device_id<br/>(int)"]
    end
    
    subgraph "Component Initialization"
        T5INIT["T5EncoderModel()<br/>lines 79-86"]
        VAEINIT["WanVAE()<br/>lines 90-92"]
        CLIPINIT["CLIPModel()<br/>lines 94-99"]
        MODELINIT["WanModel.from_pretrained()<br/>lines 101-103"]
    end
    
    subgraph "Distribution Setup"
        FSDP["FSDP Sharding<br/>shard_model()"]
        USP["USP Context Parallel<br/>xfuser integration"]
        BARRIERS["Distributed Barriers<br/>dist.barrier()"]
    end
    
    CONFIG --> T5INIT
    CONFIG --> VAEINIT
    CONFIG --> CLIPINIT
    CHECKPOINT --> T5INIT
    CHECKPOINT --> VAEINIT
    CHECKPOINT --> CLIPINIT
    CHECKPOINT --> MODELINIT
    
    T5INIT --> FSDP
    MODELINIT --> FSDP
    MODELINIT --> USP
    FSDP --> BARRIERS
    USP --> BARRIERS
```

**Sources:** [wan/image2video.py:34-132]()

## Model Components

The WanI2V class integrates four main neural network components:

### Text Encoder (T5EncoderModel)

The T5 encoder processes text prompts and negative prompts into contextualized embeddings.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text_len` | int | Maximum text sequence length from config |
| `dtype` | torch.dtype | Data type for T5 model (config.t5_dtype) |
| `checkpoint_path` | str | Path to T5 model weights |
| `tokenizer_path` | str | Path to T5 tokenizer |
| `shard_fn` | callable | FSDP sharding function if enabled |

**Sources:** [wan/image2video.py:79-86]()

### Visual Encoder (CLIPModel)

The CLIP model encodes input images into visual feature representations.

| Parameter | Type | Description |
|-----------|------|-------------|
| `dtype` | torch.dtype | Data type for CLIP model (config.clip_dtype) |
| `checkpoint_path` | str | Path to CLIP model weights |
| `tokenizer_path` | str | Path to CLIP tokenizer |

**Sources:** [wan/image2video.py:94-99]()

### Video Autoencoder (WanVAE)

The VAE handles encoding images to latent space and decoding generated latents back to video frames.

| Parameter | Type | Description |
|-----------|------|-------------|
| `vae_pth` | str | Path to VAE checkpoint |
| `vae_stride` | tuple | Temporal and spatial stride values |

**Sources:** [wan/image2video.py:88-92]()

### Diffusion Model (WanModel)

The core diffusion transformer that generates video latents from noise.

| Method | Description |
|--------|-------------|
| `from_pretrained()` | Load pretrained model weights |
| `forward()` | Denoising forward pass |
| `blocks` | Transformer blocks with attention layers |

**Sources:** [wan/image2video.py:101-103]()

## Generation Process

The `generate` method orchestrates the complete image-to-video generation pipeline:

### Generation Flow

```mermaid
graph TD
    subgraph "Input Processing"
        IMGPREP["Image Preprocessing<br/>TF.to_tensor()"]
        DIMCALC["Dimension Calculation<br/>max_area, aspect_ratio"]
        NOISEGEN["Noise Generation<br/>torch.randn()"]
        MASKGEN["Mask Generation<br/>msk tensor"]
    end
    
    subgraph "Encoding Phase"
        TXTENC["Text Encoding<br/>text_encoder([input_prompt])"]
        NEGENC["Negative Encoding<br/>text_encoder([n_prompt])"]
        CLIPENC["CLIP Encoding<br/>clip.visual([img])"]
        VAEENC["VAE Encoding<br/>vae.encode([img])"]
    end
    
    subgraph "Diffusion Loop"
        SCHEDULER["Sample Scheduler<br/>FlowUniPCMultistepScheduler"]
        TIMESTEPS["Timesteps<br/>sample_scheduler.timesteps"]
        DENOISE["Denoising<br/>model(latent, t, context)"]
        CFG["Classifier-Free Guidance<br/>guide_scale * (cond - uncond)"]
        STEP["Scheduler Step<br/>sample_scheduler.step()"]
    end
    
    subgraph "Output Generation"
        VAEDEC["VAE Decoding<br/>vae.decode(x0)"]
        CLEANUP["Memory Cleanup<br/>del, gc.collect()"]
    end
    
    IMGPREP --> DIMCALC
    DIMCALC --> NOISEGEN
    NOISEGEN --> MASKGEN
    
    MASKGEN --> TXTENC
    TXTENC --> NEGENC
    NEGENC --> CLIPENC
    CLIPENC --> VAEENC
    
    VAEENC --> SCHEDULER
    SCHEDULER --> TIMESTEPS
    TIMESTEPS --> DENOISE
    DENOISE --> CFG
    CFG --> STEP
    STEP --> DENOISE
    
    STEP --> VAEDEC
    VAEDEC --> CLEANUP
```

**Sources:** [wan/image2video.py:133-351]()

### Key Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_area` | int | 720*1280 | Maximum pixel area for resolution scaling |
| `frame_num` | int | 81 | Number of frames to generate (must be 4n+1) |
| `shift` | float | 5.0 | Noise schedule shift parameter |
| `sample_solver` | str | 'unipc' | Sampling solver ('unipc' or 'dpm++') |
| `sampling_steps` | int | 40 | Number of diffusion steps |
| `guide_scale` | float | 5.0 | Classifier-free guidance scale |
| `seed` | int | -1 | Random seed (-1 for random) |
| `offload_model` | bool | True | Enable model CPU offloading |

**Sources:** [wan/image2video.py:133-180]()

## Configuration Options

### Distributed Processing

The WanI2V class supports several distributed processing configurations:

| Option | Type | Description |
|--------|------|-------------|
| `t5_fsdp` | bool | Enable FSDP sharding for T5 encoder |
| `dit_fsdp` | bool | Enable FSDP sharding for WanModel |
| `use_usp` | bool | Enable USP sequence parallelism |
| `t5_cpu` | bool | Keep T5 model on CPU to save GPU memory |
| `init_on_cpu` | bool | Initialize models on CPU before moving to GPU |

**Sources:** [wan/image2video.py:40-68]()

### Memory Optimization

The system includes several memory optimization features:

- **Model Offloading**: Temporarily move models to CPU during generation
- **Gradient Checkpointing**: Reduce memory usage during backward passes
- **Automatic Cleanup**: Explicit memory cleanup with `gc.collect()` and `torch.cuda.empty_cache()`

**Sources:** [wan/image2video.py:298-350]()

## Sampling Schedulers

WanI2V supports two sampling schedulers for the diffusion process:

### UniPC Scheduler
- Class: `FlowUniPCMultistepScheduler`
- Default choice for most use cases
- Configurable shift parameter for temporal dynamics

### DPM++ Scheduler  
- Class: `FlowDPMSolverMultistepScheduler`
- Alternative solver with different sampling characteristics
- Uses sigma-based timestep scheduling

**Sources:** [wan/image2video.py:260-279]()

## Usage Example

```python
from wan.image2video import WanI2V
from PIL import Image

# Initialize model
model = WanI2V(
    config=config,
    checkpoint_dir="path/to/checkpoints",
    device_id=0,
    offload_model=True
)

# Load input image
img = Image.open("input.jpg")

# Generate video
video = model.generate(
    input_prompt="A cat running through a field",
    img=img,
    max_area=720*1280,
    frame_num=81,
    sampling_steps=40,
    guide_scale=5.0,
    seed=42
)
```

**Sources:** [wan/image2video.py:133-351]()

---

# Page: First-Last-Frame-to-Video (WanFLF2V)

# First-Last-Frame-to-Video (WanFLF2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/fl2v_14B_singleGPU.py](gradio/fl2v_14B_singleGPU.py)
- [wan/first_last_frame2video.py](wan/first_last_frame2video.py)

</details>



This document covers the WanFLF2V (First-Last-Frame-to-Video) model implementation, which generates video sequences by interpolating between two provided frames (first and last) guided by a text prompt. For text-to-video generation, see [Text-to-Video (WanT2V)](#6.1). For image-to-video generation, see [Image-to-Video (WanI2V)](#6.2).

## Purpose and Scope

WanFLF2V is a specialized video generation model that creates smooth video transitions between two input frames. The system takes a first frame, a last frame, and a text description, then generates intermediate frames to create a coherent video sequence. This approach enables precise control over video start and end states while maintaining temporal consistency throughout the generated sequence.

## Architecture Overview

The WanFLF2V system follows the standard Wan2.1 diffusion architecture but includes specialized handling for dual-frame conditioning. The model processes both visual frames through CLIP encoding and combines them with text embeddings to guide the diffusion process.

```mermaid
graph TB
    subgraph "Input Processing"
        FirstFrame["first_frame<br/>(PIL.Image)"]
        LastFrame["last_frame<br/>(PIL.Image)"]
        TextPrompt["input_prompt<br/>(str)"]
    end
    
    subgraph "Encoding Components"
        T5Encoder["T5EncoderModel<br/>text_encoder"]
        CLIPModel["CLIPModel<br/>clip"]
        WanVAE["WanVAE<br/>vae"]
    end
    
    subgraph "Generation Core"
        WanModel["WanModel<br/>model"]
        NoiseScheduler["FlowUniPCMultistepScheduler<br/>sample_scheduler"]
        MaskTensor["msk<br/>(frame masking)"]
    end
    
    subgraph "Output"
        GeneratedVideo["videos<br/>(tensor)"]
    end
    
    FirstFrame --> CLIPModel
    LastFrame --> CLIPModel
    TextPrompt --> T5Encoder
    
    FirstFrame --> WanVAE
    LastFrame --> WanVAE
    
    T5Encoder --> WanModel
    CLIPModel --> WanModel
    WanVAE --> WanModel
    MaskTensor --> WanModel
    
    WanModel --> NoiseScheduler
    NoiseScheduler --> WanModel
    
    WanModel --> WanVAE
    WanVAE --> GeneratedVideo
```

Sources: [wan/first_last_frame2video.py:32-378]()

## Core Components

### WanFLF2V Class

The `WanFLF2V` class serves as the main interface for first-last-frame video generation. It initializes and coordinates all necessary model components.

| Component | Type | Purpose |
|-----------|------|---------|
| `text_encoder` | `T5EncoderModel` | Processes text prompts into embeddings |
| `clip` | `CLIPModel` | Encodes visual frames for conditioning |
| `vae` | `WanVAE` | Encodes/decodes between pixel and latent space |
| `model` | `WanModel` | Core diffusion transformer model |

```mermaid
graph LR
    subgraph "WanFLF2V.__init__"
        Config["config<br/>(EasyDict)"]
        CheckpointDir["checkpoint_dir<br/>(str)"]
        DeviceID["device_id<br/>(int)"]
    end
    
    subgraph "Model Components"
        T5Init["T5EncoderModel<br/>config.t5_checkpoint"]
        CLIPInit["CLIPModel<br/>config.clip_checkpoint"]
        VAEInit["WanVAE<br/>config.vae_checkpoint"]
        WanInit["WanModel.from_pretrained<br/>checkpoint_dir"]
    end
    
    subgraph "Distribution Options"
        T5FSDP["t5_fsdp<br/>(bool)"]
        DITFSDP["dit_fsdp<br/>(bool)"]
        USP["use_usp<br/>(bool)"]
    end
    
    Config --> T5Init
    Config --> CLIPInit
    Config --> VAEInit
    CheckpointDir --> WanInit
    
    T5FSDP --> T5Init
    DITFSDP --> WanInit
    USP --> WanInit
```

Sources: [wan/first_last_frame2video.py:34-132]()

### Frame Masking Strategy

WanFLF2V uses a sophisticated masking approach to ensure the generated video maintains the exact first and last frames while interpolating intermediate content.

```mermaid
graph TB
    subgraph "Frame Sequence (F=81)"
        Frame0["Frame 0<br/>(First)"]
        Frame1["Frame 1<br/>(Generated)"]
        FrameN["Frame N<br/>(Generated)"]
        Frame79["Frame 79<br/>(Generated)"]
        Frame80["Frame 80<br/>(Last)"]
    end
    
    subgraph "Mask Generation"
        MaskInit["msk = torch.ones<br/>(1, 81, lat_h, lat_w)"]
        MaskZero["msk[:, 1:-1] = 0"]
        MaskReshape["msk.view(...)<br/>.transpose(1, 2)"]
    end
    
    subgraph "VAE Encoding"
        FirstEncode["first_frame<br/>interpolate + encode"]
        ZeroFill["torch.zeros<br/>(3, F-2, H, W)"]
        LastEncode["last_frame<br/>interpolate + encode"]
        Concat["torch.concat<br/>[first, zeros, last]"]
    end
    
    Frame0 --> MaskInit
    Frame80 --> MaskInit
    MaskInit --> MaskZero
    MaskZero --> MaskReshape
    
    Frame0 --> FirstEncode
    LastEncode --> Concat
    FirstEncode --> Concat
    ZeroFill --> Concat
    
    MaskReshape --> Concat
```

Sources: [wan/first_last_frame2video.py:231-276]()

## Generation Process

The `generate` method implements the complete video generation pipeline, from input preprocessing to final video output.

### Input Processing

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_prompt` | `str` | - | Text description of desired video content |
| `first_frame` | `PIL.Image` | - | Starting frame of the video sequence |
| `last_frame` | `PIL.Image` | - | Ending frame of the video sequence |
| `max_area` | `int` | 720*1280 | Maximum pixel area for resolution calculation |
| `frame_num` | `int` | 81 | Number of frames to generate (must be 4n+1) |
| `shift` | `float` | 16 | Noise schedule shift parameter |
| `sample_solver` | `str` | 'unipc' | Sampling scheduler type |
| `sampling_steps` | `int` | 50 | Number of diffusion steps |
| `guide_scale` | `float` | 5.5 | Classifier-free guidance scale |

### Resolution and Aspect Ratio Handling

The system automatically calculates optimal latent dimensions based on the first frame's aspect ratio and the specified `max_area` parameter:

```mermaid
graph LR
    subgraph "Resolution Calculation"
        FirstFrame["first_frame<br/>shape[1:]"]
        AspectRatio["aspect_ratio =<br/>H / W"]
        MaxArea["max_area<br/>(parameter)"]
    end
    
    subgraph "Latent Dimensions"
        LatH["lat_h = round(<br/>sqrt(max_area * aspect_ratio)<br/>// vae_stride // patch_size<br/>* patch_size)"]
        LatW["lat_w = round(<br/>sqrt(max_area / aspect_ratio)<br/>// vae_stride // patch_size<br/>* patch_size)"]
    end
    
    subgraph "Frame Resizing"
        FinalH["first_frame_h =<br/>lat_h * vae_stride[1]"]
        FinalW["first_frame_w =<br/>lat_w * vae_stride[2]"]
    end
    
    FirstFrame --> AspectRatio
    AspectRatio --> LatH
    AspectRatio --> LatW
    MaxArea --> LatH
    MaxArea --> LatW
    
    LatH --> FinalH
    LatW --> FinalW
```

Sources: [wan/first_last_frame2video.py:194-203]()

### Diffusion Sampling Loop

The core generation process uses classifier-free guidance with separate conditional and unconditional forward passes:

```mermaid
graph TB
    subgraph "Sampling Loop"
        NoiseInit["noise = torch.randn<br/>(16, F//4+1, lat_h, lat_w)"]
        TimestepIter["for t in timesteps"]
        ModelInput["latent_model_input<br/>[latent]"]
    end
    
    subgraph "Dual Forward Pass"
        CondPass["noise_pred_cond =<br/>model(input, t, **arg_c)"]
        UncondPass["noise_pred_uncond =<br/>model(input, t, **arg_null)"]
        CFG["noise_pred = uncond +<br/>guide_scale * (cond - uncond)"]
    end
    
    subgraph "Scheduler Step"
        SchedulerStep["sample_scheduler.step<br/>(noise_pred, t, latent)"]
        LatentUpdate["latent = temp_x0.squeeze(0)"]
    end
    
    NoiseInit --> TimestepIter
    TimestepIter --> ModelInput
    ModelInput --> CondPass
    ModelInput --> UncondPass
    CondPass --> CFG
    UncondPass --> CFG
    CFG --> SchedulerStep
    SchedulerStep --> LatentUpdate
    LatentUpdate --> TimestepIter
```

Sources: [wan/first_last_frame2video.py:308-361]()

## Configuration and Usage

### Model Configuration

The WanFLF2V model uses the `flf2v-14B` configuration from the shared configuration system:

```mermaid
graph TB
    subgraph "Config Parameters"
        NumTrainTimesteps["num_train_timesteps<br/>config.num_train_timesteps"]
        ParamDtype["param_dtype<br/>config.param_dtype"]
        VAEStride["vae_stride<br/>config.vae_stride"]
        PatchSize["patch_size<br/>config.patch_size"]
    end
    
    subgraph "Model Paths"
        T5Path["t5_checkpoint<br/>config.t5_checkpoint"]
        CLIPPath["clip_checkpoint<br/>config.clip_checkpoint"]
        VAEPath["vae_checkpoint<br/>config.vae_checkpoint"]
        T5Tokenizer["t5_tokenizer<br/>config.t5_tokenizer"]
        CLIPTokenizer["clip_tokenizer<br/>config.clip_tokenizer"]
    end
    
    subgraph "Model Initialization"
        WanFLF2V["WanFLF2V<br/>constructor"]
    end
    
    NumTrainTimesteps --> WanFLF2V
    ParamDtype --> WanFLF2V
    VAEStride --> WanFLF2V
    PatchSize --> WanFLF2V
    
    T5Path --> WanFLF2V
    CLIPPath --> WanFLF2V
    VAEPath --> WanFLF2V
    T5Tokenizer --> WanFLF2V
    CLIPTokenizer --> WanFLF2V
```

Sources: [wan/first_last_frame2video.py:70-99]()

### Memory Management

The system includes comprehensive memory management features for efficient GPU utilization:

| Feature | Parameter | Description |
|---------|-----------|-------------|
| Model Offloading | `offload_model=True` | Moves models to CPU between operations |
| CPU Text Encoding | `t5_cpu=True` | Keeps T5 encoder on CPU |
| Garbage Collection | `gc.collect()` | Explicit memory cleanup |
| CUDA Cache Clearing | `torch.cuda.empty_cache()` | Frees GPU memory |

## Interface Options

### Command Line Interface

WanFLF2V can be accessed through the main `generate.py` script with the `flf2v-14B` task:

```bash
python generate.py --task flf2v-14B --ckpt_dir /path/to/checkpoints
```

### Gradio Web Interface

The system provides a dedicated Gradio interface for interactive first-last-frame video generation:

```mermaid
graph TB
    subgraph "Gradio Interface Components"
        Resolution["resolution<br/>Dropdown(['720P'])"]
        FirstImage["flf2vid_image_first<br/>gr.Image(type='pil')"]
        LastImage["flf2vid_image_last<br/>gr.Image(type='pil')"]
        Prompt["flf2vid_prompt<br/>gr.Textbox"]
        PromptEnhance["run_p_button<br/>gr.Button('Prompt Enhance')"]
    end
    
    subgraph "Advanced Options"
        Steps["sd_steps<br/>gr.Slider(1-1000, default=50)"]
        GuideScale["guide_scale<br/>gr.Slider(0-20, default=5.0)"]
        ShiftScale["shift_scale<br/>gr.Slider(0-20, default=5.0)"]
        Seed["seed<br/>gr.Slider(-1-2147483647, default=-1)"]
        NegPrompt["n_prompt<br/>gr.Textbox"]
    end
    
    subgraph "Generation Process"
        LoadModel["load_model<br/>(resolution)"]
        GenerateVideo["flf2v_generation<br/>(all parameters)"]
        ResultVideo["result_gallery<br/>gr.Video"]
    end
    
    Resolution --> LoadModel
    LoadModel --> GenerateVideo
    FirstImage --> GenerateVideo
    LastImage --> GenerateVideo
    Prompt --> GenerateVideo
    Steps --> GenerateVideo
    GuideScale --> GenerateVideo
    ShiftScale --> GenerateVideo
    Seed --> GenerateVideo
    NegPrompt --> GenerateVideo
    GenerateVideo --> ResultVideo
```

Sources: [gradio/fl2v_14B_singleGPU.py:113-208]()

### Distributed Computing Support

WanFLF2V supports various distributed computing strategies for scalable inference:

| Strategy | Parameter | Description |
|----------|-----------|-------------|
| T5 FSDP | `t5_fsdp=True` | Shards T5 encoder across GPUs |
| DiT FSDP | `dit_fsdp=True` | Shards diffusion transformer across GPUs |
| USP | `use_usp=True` | Enables Ulysses sequence parallelism |

Sources: [wan/first_last_frame2video.py:105-132]()

---

# Page: Video Creation and Editing (WanVace)

# Video Creation and Editing (WanVace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/modules/vace_model.py](wan/modules/vace_model.py)
- [wan/vace.py](wan/vace.py)

</details>



This document covers the WanVace system, which provides video creation and editing capabilities within the Wan2.1 framework. WanVace enables users to edit existing videos by applying text-guided modifications while preserving specified regions through masking.

For text-to-video generation without editing capabilities, see [Text-to-Video (WanT2V)](#6.1). For image-to-video generation, see [Image-to-Video (WanI2V)](#6.2).

## System Overview

WanVace (Video Creation and Editing) is a specialized diffusion-based model that enables targeted video editing through text prompts. The system accepts input videos, masks defining editable regions, optional reference images, and text descriptions to generate modified videos while preserving masked areas.

Key capabilities include:
- **Masked Video Editing**: Edit specific regions while preserving others
- **Reference Image Integration**: Incorporate reference images to guide editing
- **Multi-GPU Support**: Distributed processing via `WanVaceMP`
- **Flexible Input Handling**: Support for various video formats and resolutions

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT_VIDEO["Input Video Frames"]
        INPUT_MASK["Input Masks"]
        INPUT_REF["Reference Images"]
        INPUT_TEXT["Text Prompt"]
    end
    
    subgraph "WanVace Core"
        VACE_MODEL["VaceWanModel"]
        VACE_PROC["VaceVideoProcessor"]
        WAN_VAE["WanVAE"]
        T5_ENC["T5EncoderModel"]
    end
    
    subgraph "Generation Pipeline"
        ENCODE_FRAMES["vace_encode_frames()"]
        ENCODE_MASKS["vace_encode_masks()"]
        DIFFUSION["Diffusion Sampling"]
        DECODE_LATENT["decode_latent()"]
    end
    
    subgraph "Output"
        EDITED_VIDEO["Edited Video"]
    end
    
    INPUT_VIDEO --> VACE_PROC
    INPUT_MASK --> VACE_PROC
    INPUT_REF --> ENCODE_FRAMES
    INPUT_TEXT --> T5_ENC
    
    VACE_PROC --> ENCODE_FRAMES
    VACE_PROC --> ENCODE_MASKS
    
    ENCODE_FRAMES --> WAN_VAE
    ENCODE_MASKS --> DIFFUSION
    T5_ENC --> DIFFUSION
    
    WAN_VAE --> DIFFUSION
    DIFFUSION --> VACE_MODEL
    VACE_MODEL --> DECODE_LATENT
    DECODE_LATENT --> EDITED_VIDEO
```

**WanVace System Architecture**

Sources: [wan/vace.py:37-138](), [wan/modules/vace_model.py:65-251]()

## Core Components

The WanVace system consists of several key classes that work together to provide video editing functionality:

| Component | Class | Purpose |
|-----------|-------|---------|
| Main Interface | `WanVace` | Single-GPU video editing pipeline |
| Multi-GPU Interface | `WanVaceMP` | Distributed video editing with multiprocessing |
| Model Architecture | `VaceWanModel` | Specialized diffusion transformer for video editing |
| Video Processing | `VaceVideoProcessor` | Input video and mask preprocessing |
| Attention Blocks | `VaceWanAttentionBlock` | VACE-specific attention mechanisms |
| Base Blocks | `BaseWanAttentionBlock` | Standard attention with hint integration |

```mermaid
graph TB
    subgraph "WanVace Class Hierarchy"
        WAN_T2V["WanT2V"]
        WAN_VACE["WanVace"]
        WAN_VACE_MP["WanVaceMP"]
        
        WAN_T2V --> WAN_VACE
        WAN_VACE --> WAN_VACE_MP
    end
    
    subgraph "Model Components"
        VACE_WAN_MODEL["VaceWanModel"]
        WAN_MODEL["WanModel"]
        VACE_ATTN_BLOCK["VaceWanAttentionBlock"]
        BASE_ATTN_BLOCK["BaseWanAttentionBlock"]
        WAN_ATTN_BLOCK["WanAttentionBlock"]
        
        WAN_MODEL --> VACE_WAN_MODEL
        WAN_ATTN_BLOCK --> VACE_ATTN_BLOCK
        WAN_ATTN_BLOCK --> BASE_ATTN_BLOCK
    end
    
    subgraph "Processing Components"
        VACE_VIDEO_PROC["VaceVideoProcessor"]
        WAN_VAE["WanVAE"]
        T5_ENCODER["T5EncoderModel"]
    end
    
    WAN_VACE --> VACE_WAN_MODEL
    WAN_VACE --> VACE_VIDEO_PROC
    WAN_VACE --> WAN_VAE
    WAN_VACE --> T5_ENCODER
    
    VACE_WAN_MODEL --> VACE_ATTN_BLOCK
    VACE_WAN_MODEL --> BASE_ATTN_BLOCK
```

**WanVace Component Relationships**

Sources: [wan/vace.py:37-49](), [wan/modules/vace_model.py:65-86](), [wan/modules/vace_model.py:10-40]()

## Model Architecture

The `VaceWanModel` extends the base `WanModel` with specialized components for video editing. It maintains two parallel processing paths: standard diffusion blocks and VACE-specific blocks that generate editing hints.

### Key Architectural Features

**Dual Block Structure**: The model contains both regular `blocks` and specialized `vace_blocks` that work in parallel to generate editing hints.

**Hint System**: VACE blocks generate contextual hints that are integrated into the main diffusion process via the `BaseWanAttentionBlock` components.

**Context Integration**: The `vace_context` parameter carries encoded video, mask, and reference information through the generation process.

```mermaid
graph TB
    subgraph "VaceWanModel Architecture"
        VACE_PATCH_EMB["vace_patch_embedding"]
        VACE_BLOCKS["vace_blocks[]"]
        MAIN_BLOCKS["blocks[]"]
        
        subgraph "VACE Block Details"
            VACE_ATTN["VaceWanAttentionBlock"]
            BEFORE_PROJ["before_proj"]
            AFTER_PROJ["after_proj"]
        end
        
        subgraph "Main Block Details"
            BASE_ATTN["BaseWanAttentionBlock"]
            HINT_INTEGRATION["hint integration"]
        end
        
        VACE_PATCH_EMB --> VACE_BLOCKS
        VACE_BLOCKS --> VACE_ATTN
        VACE_ATTN --> BEFORE_PROJ
        VACE_ATTN --> AFTER_PROJ
        
        MAIN_BLOCKS --> BASE_ATTN
        BASE_ATTN --> HINT_INTEGRATION
        
        VACE_BLOCKS -.-> MAIN_BLOCKS
    end
    
    subgraph "Data Flow"
        VACE_CONTEXT["vace_context"]
        HINTS["hints[]"]
        OUTPUT["edited_video"]
        
        VACE_CONTEXT --> VACE_PATCH_EMB
        VACE_BLOCKS --> HINTS
        HINTS --> MAIN_BLOCKS
        MAIN_BLOCKS --> OUTPUT
    end
```

**VaceWanModel Internal Architecture**

Sources: [wan/modules/vace_model.py:65-153](), [wan/modules/vace_model.py:10-40](), [wan/modules/vace_model.py:42-63]()

## Generation Pipeline

The WanVace generation pipeline processes input videos through several stages to produce edited results:

### Pipeline Stages

1. **Source Preparation**: Video and mask preprocessing via `prepare_source()`
2. **Encoding**: Frame and mask encoding through `vace_encode_frames()` and `vace_encode_masks()`
3. **Context Creation**: Combining encoded data with `vace_latent()`
4. **Diffusion Sampling**: Iterative denoising with guidance
5. **Decoding**: Converting latents back to video frames

```mermaid
graph LR
    subgraph "Input Stage"
        SRC_VIDEO["src_video"]
        SRC_MASK["src_mask"]
        SRC_REF["src_ref_images"]
        TEXT_PROMPT["input_prompt"]
    end
    
    subgraph "Preprocessing"
        PREPARE_SOURCE["prepare_source()"]
        VID_PROC["VaceVideoProcessor"]
    end
    
    subgraph "Encoding Stage"
        ENCODE_FRAMES["vace_encode_frames()"]
        ENCODE_MASKS["vace_encode_masks()"]
        VACE_LATENT["vace_latent()"]
        T5_ENCODE["T5EncoderModel"]
    end
    
    subgraph "Generation Stage"
        NOISE_INIT["noise initialization"]
        DIFFUSION_LOOP["diffusion sampling loop"]
        SCHEDULER["sample_scheduler"]
    end
    
    subgraph "Output Stage"
        DECODE_LATENT["decode_latent()"]
        FINAL_VIDEO["generated video"]
    end
    
    SRC_VIDEO --> PREPARE_SOURCE
    SRC_MASK --> PREPARE_SOURCE
    SRC_REF --> PREPARE_SOURCE
    
    PREPARE_SOURCE --> VID_PROC
    VID_PROC --> ENCODE_FRAMES
    VID_PROC --> ENCODE_MASKS
    
    ENCODE_FRAMES --> VACE_LATENT
    ENCODE_MASKS --> VACE_LATENT
    TEXT_PROMPT --> T5_ENCODE
    
    VACE_LATENT --> DIFFUSION_LOOP
    T5_ENCODE --> DIFFUSION_LOOP
    NOISE_INIT --> DIFFUSION_LOOP
    
    DIFFUSION_LOOP --> SCHEDULER
    SCHEDULER --> DECODE_LATENT
    DECODE_LATENT --> FINAL_VIDEO
```

**WanVace Generation Pipeline**

Sources: [wan/vace.py:295-475](), [wan/vace.py:139-172](), [wan/vace.py:174-207]()

## Multi-GPU Support

The `WanVaceMP` class provides distributed video editing capabilities through multiprocessing. It spawns worker processes on multiple GPUs and coordinates generation tasks through message queues.

### WanVaceMP Architecture

**Process Management**: Uses `torch.multiprocessing.spawn()` to create worker processes on each available GPU.

**Communication**: Input queues (`in_q_list`) distribute tasks while output queue (`out_q`) collects results.

**Distributed Training**: Integrates with `xfuser` for sequence parallelism and FSDP for parameter sharding.

| Component | Purpose |
|-----------|---------|
| `in_q_list` | Per-GPU input queues for task distribution |
| `out_q` | Shared output queue for result collection |
| `mp_worker()` | Worker process function running on each GPU |
| `dynamic_load()` | Lazy initialization of worker processes |

```mermaid
graph TB
    subgraph "WanVaceMP Main Process"
        MAIN_PROC["Main Process"]
        IN_Q_LIST["in_q_list[]"]
        OUT_Q["out_q"]
        DYNAMIC_LOAD["dynamic_load()"]
    end
    
    subgraph "GPU Worker Processes"
        GPU0["GPU 0 Worker"]
        GPU1["GPU 1 Worker"]
        GPU2["GPU N Worker"]
        
        subgraph "Worker Components"
            MP_WORKER["mp_worker()"]
            VACE_MODEL["VaceWanModel"]
            T5_ENC["T5EncoderModel"]
            VAE["WanVAE"]
        end
    end
    
    subgraph "Distributed Setup"
        XFUSER["xfuser integration"]
        FSDP["FSDP sharding"]
        USP["USP parallelism"]
    end
    
    MAIN_PROC --> DYNAMIC_LOAD
    DYNAMIC_LOAD --> IN_Q_LIST
    DYNAMIC_LOAD --> OUT_Q
    
    IN_Q_LIST --> GPU0
    IN_Q_LIST --> GPU1
    IN_Q_LIST --> GPU2
    
    GPU0 --> MP_WORKER
    GPU1 --> MP_WORKER
    GPU2 --> MP_WORKER
    
    MP_WORKER --> VACE_MODEL
    MP_WORKER --> T5_ENC
    MP_WORKER --> VAE
    
    VACE_MODEL --> XFUSER
    VACE_MODEL --> FSDP
    VACE_MODEL --> USP
    
    GPU0 --> OUT_Q
    GPU1 --> OUT_Q
    GPU2 --> OUT_Q
```

**WanVaceMP Multi-GPU Architecture**

Sources: [wan/vace.py:478-542](), [wan/vace.py:562-637](), [wan/vace.py:773-797]()

## Usage Interface

The WanVace system provides a unified `generate()` method for video editing operations. This method handles the complete pipeline from input preprocessing to final video generation.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_prompt` | str | Text description of desired edits |
| `input_frames` | List[Tensor] | Input video frames to edit |
| `input_masks` | List[Tensor] | Masks defining editable regions |
| `input_ref_images` | List[List[Tensor]] | Optional reference images |
| `size` | Tuple[int, int] | Output video resolution (width, height) |
| `frame_num` | int | Number of frames (must be 4n+1) |
| `context_scale` | float | Scale factor for VACE context influence |
| `guide_scale` | float | Classifier-free guidance strength |
| `sampling_steps` | int | Number of diffusion steps |
| `sample_solver` | str | Sampling algorithm ('unipc' or 'dpm++') |

### Example Usage Pattern

```python
# Initialize WanVace
vace = WanVace(config, checkpoint_dir)

# Generate edited video
edited_video = vace.generate(
    input_prompt="Add rain to the scene",
    input_frames=[video_tensor],
    input_masks=[mask_tensor],
    input_ref_images=None,
    size=(1280, 720),
    frame_num=81,
    context_scale=1.0,
    guide_scale=5.0,
    sampling_steps=50
)
```

Sources: [wan/vace.py:295-342](), [wan/vace.py:773-797]()

## Video Processing Pipeline

The `VaceVideoProcessor` handles preprocessing of input videos and masks to ensure compatibility with the model's requirements. It manages resolution scaling, temporal sampling, and format standardization.

### Processing Features

**Resolution Management**: Automatically scales videos to supported resolutions (720×1280, 480×832).

**Temporal Sampling**: Ensures consistent frame rates and sequence lengths.

**Mask Processing**: Handles mask-video pairs with proper alignment and preprocessing.

**Memory Management**: Optimizes processing for different video sizes and hardware constraints.

```mermaid
graph LR
    subgraph "Video Input Processing"
        RAW_VIDEO["Raw Video"]
        RAW_MASK["Raw Mask"]
        REF_IMAGES["Reference Images"]
    end
    
    subgraph "VaceVideoProcessor"
        LOAD_VIDEO_PAIR["load_video_pair()"]
        LOAD_VIDEO["load_video()"]
        SET_AREA["set_area()"]
        SET_SEQ_LEN["set_seq_len()"]
    end
    
    subgraph "Processed Output"
        PROC_VIDEO["Processed Video"]
        PROC_MASK["Processed Mask"]
        PROC_REF["Processed References"]
    end
    
    RAW_VIDEO --> LOAD_VIDEO_PAIR
    RAW_MASK --> LOAD_VIDEO_PAIR
    REF_IMAGES --> PROC_REF
    
    LOAD_VIDEO_PAIR --> SET_AREA
    LOAD_VIDEO --> SET_SEQ_LEN
    
    SET_AREA --> PROC_VIDEO
    SET_AREA --> PROC_MASK
    SET_SEQ_LEN --> PROC_VIDEO
```

**VaceVideoProcessor Pipeline**

Sources: [wan/vace.py:128-138](), [wan/vace.py:212-278](), [wan/utils/vace_processor.py]()

---

# Page: Utilities and Processing

# Utilities and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/__init__.py](wan/utils/__init__.py)
- [wan/utils/vace_processor.py](wan/utils/vace_processor.py)

</details>



This section covers the video and image processing utilities and data preparation tools that support the Wan2.1 video generation system. These utilities handle media preprocessing, format conversion, sampling schedulers, and other supporting functions required by the core generation models.

For detailed coverage of the core generation models that use these utilities, see [Core Generation Models](#6). For information about configuration systems, see [Configuration System](#9.1).

## Overview

The utilities system in Wan2.1 provides essential support functions organized into two main categories:

| Category | Purpose | Key Components |
|----------|---------|----------------|
| **Video and Image Processing** | Media preprocessing, resizing, format handling | `VaceVideoProcessor`, `VaceImageProcessor` |
| **Utility Functions** | Sampling schedulers, tokenizers, mathematical operations | `FlowDPMSolverMultistepScheduler`, `FlowUniPCMultistepScheduler` |

## Utilities Architecture

The following diagram shows the core utility components and their relationships within the system:

```mermaid
graph TB
    subgraph "wan/utils"
        INIT["__init__.py"]
        VACE_PROC["vace_processor.py"]
        FM_SOLVERS["fm_solvers.py"]
        FM_UNIPC["fm_solvers_unipc.py"]
    end
    
    subgraph "Processing Classes"
        VACE_VIDEO["VaceVideoProcessor"]
        VACE_IMAGE["VaceImageProcessor"]
        PREP_SOURCE["prepare_source()"]
    end
    
    subgraph "Sampling Schedulers"
        FLOW_DPM["FlowDPMSolverMultistepScheduler"]
        FLOW_UNIPC["FlowUniPCMultistepScheduler"]
        GET_SIGMAS["get_sampling_sigmas()"]
        RETRIEVE_TS["retrieve_timesteps()"]
    end
    
    subgraph "External Dependencies"
        DECORD["decord.VideoReader"]
        PIL["PIL.Image"]
        TORCH["torch.nn.functional"]
    end
    
    INIT --> VACE_PROC
    INIT --> FM_SOLVERS
    INIT --> FM_UNIPC
    
    VACE_PROC --> VACE_VIDEO
    VACE_PROC --> VACE_IMAGE
    VACE_PROC --> PREP_SOURCE
    
    FM_SOLVERS --> FLOW_DPM
    FM_SOLVERS --> GET_SIGMAS
    FM_SOLVERS --> RETRIEVE_TS
    
    FM_UNIPC --> FLOW_UNIPC
    
    VACE_VIDEO --> DECORD
    VACE_IMAGE --> PIL
    VACE_VIDEO --> TORCH
    VACE_IMAGE --> TORCH
```

**Sources:** [wan/utils/__init__.py:1-13](), [wan/utils/vace_processor.py:1-306]()

## Processing Pipeline Flow

This diagram illustrates how data flows through the processing utilities during video generation:

```mermaid
flowchart LR
    subgraph "Input Data"
        IMG_PATH["Image Paths"]
        VID_PATH["Video Paths"]
        RAW_FRAMES["Raw Frames"]
    end
    
    subgraph "VaceImageProcessor"
        LOAD_IMG["_load_image()"]
        RESIZE_CROP_IMG["_resize_crop()"]
        IMG_PREPROC["_image_preprocess()"]
    end
    
    subgraph "VaceVideoProcessor"
        LOAD_VID["load_video_batch()"]
        GET_FRAMEID["_get_frameid_bbox()"]
        RESIZE_CROP_VID["resize_crop()"]
        VID_PREPROC["_video_preprocess()"]
    end
    
    subgraph "Sampling Utilities"
        FLOW_DPM_SCHED["FlowDPMSolverMultistepScheduler"]
        FLOW_UNIPC_SCHED["FlowUniPCMultistepScheduler"]
        SIGMAS["get_sampling_sigmas()"]
    end
    
    subgraph "Output"
        PROC_TENSORS["Processed Tensors"]
        SAMPLE_PARAMS["Sampling Parameters"]
    end
    
    IMG_PATH --> LOAD_IMG
    LOAD_IMG --> RESIZE_CROP_IMG
    RESIZE_CROP_IMG --> IMG_PREPROC
    IMG_PREPROC --> PROC_TENSORS
    
    VID_PATH --> LOAD_VID
    LOAD_VID --> GET_FRAMEID
    GET_FRAMEID --> RESIZE_CROP_VID
    RESIZE_CROP_VID --> VID_PREPROC
    VID_PREPROC --> PROC_TENSORS
    
    RAW_FRAMES --> FLOW_DPM_SCHED
    RAW_FRAMES --> FLOW_UNIPC_SCHED
    FLOW_DPM_SCHED --> SIGMAS
    FLOW_UNIPC_SCHED --> SIGMAS
    SIGMAS --> SAMPLE_PARAMS
```

**Sources:** [wan/utils/vace_processor.py:63-88](), [wan/utils/vace_processor.py:227-271](), [wan/utils/__init__.py:1-6]()

## Video and Image Processing

The video and image processing utilities handle media preprocessing tasks essential for preparing input data for the generation models. The main components include:

### VaceVideoProcessor
The `VaceVideoProcessor` class handles video loading, frame sampling, and preprocessing operations. Key features:

- **Adaptive frame sampling**: Automatically adjusts frame selection based on video duration and target sequence length
- **Dynamic resizing**: Computes optimal output dimensions while respecting sequence length constraints
- **Temporal consistency**: Maintains proper frame timing relationships during processing

**Configuration Parameters:**
- `downsample`: Spatial and temporal downsampling factors
- `min_area`/`max_area`: Constraints on spatial resolution
- `min_fps`/`max_fps`: Frame rate boundaries
- `seq_len`: Maximum sequence length for processing

### VaceImageProcessor
The `VaceImageProcessor` class manages image loading and preprocessing operations:

- **Format conversion**: Handles various image formats with automatic color space conversion
- **Adaptive scaling**: Computes optimal dimensions based on sequence length constraints
- **Batch processing**: Supports processing multiple images simultaneously

For detailed implementation coverage, see [Video and Image Processing](#7.1).

**Sources:** [wan/utils/vace_processor.py:91-272](), [wan/utils/vace_processor.py:9-89]()

## Utility Functions

The utility functions provide mathematical operations and scheduling algorithms required by the generation models:

### Sampling Schedulers
- `FlowDPMSolverMultistepScheduler`: Multi-step DPM solver for diffusion sampling
- `FlowUniPCMultistepScheduler`: UniPC-based multistep scheduler with improved convergence
- `get_sampling_sigmas()`: Computes noise schedules for sampling processes
- `retrieve_timesteps()`: Manages timestep sequences for diffusion processes

### Support Functions
- `prepare_source()`: Prepares source video and mask data for video editing tasks
- Various tensor manipulation and format conversion utilities

For comprehensive coverage of utility functions, see [Utility Functions](#7.2).

**Sources:** [wan/utils/__init__.py:1-13](), [wan/utils/vace_processor.py:274-306]()

## Integration with Core Models

The utilities integrate seamlessly with the core generation models:

| Model | Primary Utilities Used |
|-------|----------------------|
| **WanT2V** | Sampling schedulers, tensor utilities |
| **WanI2V** | `VaceImageProcessor`, sampling schedulers |
| **WanFLF2V** | `VaceImageProcessor`, frame interpolation utilities |
| **WanVace** | `VaceVideoProcessor`, `prepare_source()` |

The utilities are designed to be modular and reusable across different generation tasks, providing consistent preprocessing and mathematical operations throughout the system.

**Sources:** [wan/utils/__init__.py:9-13]()

---

# Page: Video and Image Processing

# Video and Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/vace_processor.py](wan/utils/vace_processor.py)

</details>



This document covers the video and image processing utilities in Wan2.1, which handle media preprocessing, resizing, normalization, and format conversion for input data before it enters the generation models. These utilities are essential for preparing visual content in the correct format and dimensions required by the diffusion models.

For information about the core generation models that consume this processed data, see [Core Generation Models](#6). For details about the utility functions and schedulers, see [Utility Functions](#7.2).

## Overview

The video and image processing system provides standardized preprocessing pipelines that handle:

- **Image Processing**: Loading, resizing, cropping, and normalizing individual images
- **Video Processing**: Frame sampling, temporal downsampling, and batch processing of video sequences
- **Format Conversion**: Converting between different color modes and tensor formats
- **Dimension Management**: Ensuring output dimensions align with model requirements and sequence length constraints

## Image Processing Pipeline

The `VaceImageProcessor` class handles individual image processing tasks, supporting both single images and batches of images with consistent output dimensions.

```mermaid
graph TD
    subgraph "Image Input"
        IMG_PATH["Image Path"]
        PIL_LOAD["PIL.Image.open()"]
        COLOR_CONVERT["_pillow_convert()"]
    end
    
    subgraph "VaceImageProcessor"
        LOAD_IMAGE["_load_image()"]
        RESIZE_CROP["_resize_crop()"]
        NORMALIZE["Normalize [-1, 1]"]
        TENSOR_CONV["TF.to_tensor()"]
    end
    
    subgraph "Output Processing"
        BATCH_PROC["load_image_batch()"]
        DIM_CALC["Dimension Calculation"]
        FINAL_TENSOR["Final Tensor Output"]
    end
    
    IMG_PATH --> PIL_LOAD
    PIL_LOAD --> COLOR_CONVERT
    COLOR_CONVERT --> LOAD_IMAGE
    LOAD_IMAGE --> RESIZE_CROP
    RESIZE_CROP --> NORMALIZE
    NORMALIZE --> TENSOR_CONV
    TENSOR_CONV --> BATCH_PROC
    BATCH_PROC --> DIM_CALC
    DIM_CALC --> FINAL_TENSOR
```

**Sources**: [wan/utils/vace_processor.py:9-89]()

### Key Image Processing Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `_load_image()` | Load and convert image to RGB format | `img_path` |
| `_resize_crop()` | Resize with aspect ratio preservation and center crop | `img`, `oh`, `ow`, `normalize` |
| `load_image_batch()` | Process multiple images with consistent dimensions | `*data_key_batch`, `seq_len` |

The image processor automatically calculates optimal output dimensions based on the sequence length constraint:

```python
# Dimension calculation logic
scale = min(1., np.sqrt(seq_len / ((h / dh) * (w / dw))))
oh = int(h * scale) // dh * dh
ow = int(w * scale) // dw * dw
```

**Sources**: [wan/utils/vace_processor.py:82-86]()

## Video Processing Pipeline

The `VaceVideoProcessor` class handles video file processing with sophisticated frame sampling and temporal downsampling capabilities.

```mermaid
graph TD
    subgraph "Video Input"
        VIDEO_PATH["Video File Path"]
        DECORD_READER["decord.VideoReader()"]
        METADATA["Extract fps, timestamps, dimensions"]
    end
    
    subgraph "VaceVideoProcessor"
        FRAME_SAMPLING["_get_frameid_bbox()"]
        BATCH_EXTRACT["reader.get_batch()"]
        CROP_FRAMES["Spatial Cropping"]
        RESIZE_PROCESS["resize_crop()"]
    end
    
    subgraph "Processing Modes"
        DEFAULT_MODE["Default Sampling"]
        ADJUST_LAST["Keep Last Frame"]
        ZERO_START["Zero Start Option"]
    end
    
    subgraph "Output"
        TENSOR_VIDEO["Normalized Video Tensor"]
        FRAME_IDS["Selected Frame IDs"]
        DIMENSIONS["Output Dimensions"]
        TARGET_FPS["Target FPS"]
    end
    
    VIDEO_PATH --> DECORD_READER
    DECORD_READER --> METADATA
    METADATA --> FRAME_SAMPLING
    FRAME_SAMPLING --> DEFAULT_MODE
    FRAME_SAMPLING --> ADJUST_LAST
    FRAME_SAMPLING --> ZERO_START
    DEFAULT_MODE --> BATCH_EXTRACT
    ADJUST_LAST --> BATCH_EXTRACT
    ZERO_START --> BATCH_EXTRACT
    BATCH_EXTRACT --> CROP_FRAMES
    CROP_FRAMES --> RESIZE_PROCESS
    RESIZE_PROCESS --> TENSOR_VIDEO
    RESIZE_PROCESS --> FRAME_IDS
    RESIZE_PROCESS --> DIMENSIONS
    RESIZE_PROCESS --> TARGET_FPS
```

**Sources**: [wan/utils/vace_processor.py:91-271]()

### Video Processing Configuration

The video processor supports extensive configuration for different processing needs:

| Parameter | Purpose | Default Behavior |
|-----------|---------|------------------|
| `downsample` | Temporal and spatial downsampling factors | Applied to frame and dimension calculations |
| `min_area` / `max_area` | Spatial resolution constraints | Limits output video dimensions |
| `min_fps` / `max_fps` | Frame rate constraints | Controls temporal sampling density |
| `zero_start` | Start sampling from beginning | When False, allows random temporal offset |
| `keep_last` | Preserve video duration | Adjusts FPS to maintain full duration |
| `seq_len` | Maximum sequence length | Constrains total number of latent tokens |

**Sources**: [wan/utils/vace_processor.py:93-103]()

## Frame Sampling Strategies

The video processor implements two distinct frame sampling strategies:

### Default Sampling Strategy

```mermaid
graph LR
    subgraph "Default Strategy"
        DURATION["Video Duration"]
        TARGET_FPS["min(fps, max_fps)"]
        RANDOM_START["Random Start Point"]
        UNIFORM_SAMPLE["Uniform Sampling"]
    end
    
    subgraph "Calculations"
        FRAME_COUNT["of = min(duration * fps, seq_len/area)"]
        TIMESTAMPS["Linear Timestamp Array"]
        FRAME_IDS["Closest Frame Mapping"]
    end
    
    DURATION --> TARGET_FPS
    TARGET_FPS --> RANDOM_START
    RANDOM_START --> UNIFORM_SAMPLE
    UNIFORM_SAMPLE --> FRAME_COUNT
    FRAME_COUNT --> TIMESTAMPS
    TIMESTAMPS --> FRAME_IDS
```

**Sources**: [wan/utils/vace_processor.py:154-185]()

### Adjust Last Frame Strategy

```mermaid
graph LR
    subgraph "Adjust Last Strategy"
        FULL_DURATION["Full Video Duration"]
        FRAME_COUNT["Available Frame Count"]
        DYNAMIC_FPS["fps = frames / duration"]
        PRECISE_SAMPLE["Precise Endpoint Sampling"]
    end
    
    subgraph "Calculations"
        MAX_FRAMES["of = min(frame_count, seq_len/area)"]
        SPAN_DURATION["Span Full Duration"]
        ENDPOINT_MAP["Include Last Frame"]
    end
    
    FULL_DURATION --> FRAME_COUNT
    FRAME_COUNT --> DYNAMIC_FPS
    DYNAMIC_FPS --> PRECISE_SAMPLE
    PRECISE_SAMPLE --> MAX_FRAMES
    MAX_FRAMES --> SPAN_DURATION
    SPAN_DURATION --> ENDPOINT_MAP
```

**Sources**: [wan/utils/vace_processor.py:187-217]()

## Tensor Processing and Normalization

The system applies consistent tensor processing across both image and video data:

### Video Tensor Processing

The `resize_crop` static method handles video tensor transformations:

```mermaid
graph TD
    subgraph "Input Tensor"
        INPUT_SHAPE["[T, H, W, C]"]
        PERMUTE1["Permute to [T, C, H, W]"]
    end
    
    subgraph "Spatial Processing"
        SCALE_CALC["scale = max(ow/iw, oh/ih)"]
        INTERPOLATE["F.interpolate(bicubic)"]
        CENTER_CROP["Center Crop to Target Size"]
    end
    
    subgraph "Output Tensor"
        PERMUTE2["Permute to [C, T, H, W]"]
        NORMALIZE["Normalize to [-1, 1]"]
        FINAL_OUTPUT["Final Video Tensor"]
    end
    
    INPUT_SHAPE --> PERMUTE1
    PERMUTE1 --> SCALE_CALC
    SCALE_CALC --> INTERPOLATE
    INTERPOLATE --> CENTER_CROP
    CENTER_CROP --> PERMUTE2
    PERMUTE2 --> NORMALIZE
    NORMALIZE --> FINAL_OUTPUT
```

**Sources**: [wan/utils/vace_processor.py:112-149]()

### Image Tensor Processing

Image processing follows a similar normalization pipeline:

```python
# Image normalization: [0, 1] -> [-1, 1]
img = TF.to_tensor(img).sub_(0.5).div_(0.5).unsqueeze(1)

# Video normalization: [0, 255] -> [-1, 1]
video = video.transpose(0, 1).float().div_(127.5).sub_(1.)
```

**Sources**: [wan/utils/vace_processor.py:57](), [wan/utils/vace_processor.py:148]()

## Source Data Preparation

The `prepare_source` function handles preprocessing of source videos, masks, and reference images for video editing tasks:

```mermaid
graph TD
    subgraph "Source Inputs"
        SRC_VIDEO["Source Video List"]
        SRC_MASK["Source Mask List"]
        SRC_REF_IMAGES["Reference Images List"]
    end
    
    subgraph "Validation and Defaults"
        CHECK_NONE["Check for None Values"]
        CREATE_ZEROS["Create Zero Video Tensors"]
        CREATE_ONES["Create One Mask Tensors"]
    end
    
    subgraph "Reference Image Processing"
        SIZE_CHECK["Check Image Dimensions"]
        SCALE_CALC["Calculate Scaling Factor"]
        CANVAS_CREATE["Create White Canvas"]
        RESIZE_REF["Resize and Center Reference"]
    end
    
    SRC_VIDEO --> CHECK_NONE
    SRC_MASK --> CHECK_NONE
    SRC_REF_IMAGES --> SIZE_CHECK
    CHECK_NONE --> CREATE_ZEROS
    CHECK_NONE --> CREATE_ONES
    SIZE_CHECK --> SCALE_CALC
    SCALE_CALC --> CANVAS_CREATE
    CANVAS_CREATE --> RESIZE_REF
```

**Sources**: [wan/utils/vace_processor.py:274-305]()

This function ensures that all source data has consistent dimensions and proper default values, creating placeholder tensors when source data is missing and resizing reference images to fit the target canvas size while maintaining aspect ratio.

## Integration with Generation Models

The processed video and image data flows directly into the generation models through standardized tensor formats:

- **Output Format**: All processors output tensors in `[C, T, H, W]` format for videos and `[C, 1, H, W]` for images
- **Normalization**: Consistent `[-1, 1]` range for all visual data
- **Dimension Constraints**: Automatic compliance with model sequence length and resolution requirements
- **Batch Processing**: Support for processing multiple inputs simultaneously

The processing utilities are designed to work seamlessly with the WanVAE encoder, which expects the specific tensor formats and normalization ranges produced by these processors.

**Sources**: [wan/utils/vace_processor.py:1-306]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/__init__.py](wan/utils/__init__.py)

</details>



## Purpose and Scope

This document covers the utility functions and components that provide supporting functionality for the Wan2.1 video generation system. These utilities include sampling schedulers for controlling the diffusion process, tokenization utilities for text processing, and specialized processors for video manipulation tasks.

For information about video and image preprocessing utilities, see [Video and Image Processing](#7.1). For details about the core generation models that use these utilities, see [Core Generation Models](#6).

## Sampling Schedulers

The sampling schedulers control the diffusion process during video generation, managing the noise schedule and sampling steps. Wan2.1 implements specialized flow-based schedulers optimized for video generation tasks.

### Flow-Based Schedulers

The system provides two main flow-based multistep schedulers:

| Scheduler | Purpose | Source Module |
|-----------|---------|---------------|
| `FlowDPMSolverMultistepScheduler` | DPM++ based flow solver | `fm_solvers` |
| `FlowUniPCMultistepScheduler` | UniPC based flow solver | `fm_solvers_unipc` |

Both schedulers implement multistep sampling algorithms specifically adapted for flow-based diffusion models used in video generation.

### Sampling Configuration Functions

The utility functions support configuring sampling parameters:

- `get_sampling_sigmas` - Computes noise schedules for sampling
- `retrieve_timesteps` - Manages timestep scheduling during generation

```mermaid
graph TB
    subgraph "Sampling Scheduler Architecture"
        SIGMAS["get_sampling_sigmas"]
        TIMESTEPS["retrieve_timesteps"]
        DPMSOLVER["FlowDPMSolverMultistepScheduler"]
        UNIPC["FlowUniPCMultistepScheduler"]
    end
    
    subgraph "Generation Models"
        WANT2V["WanT2V"]
        WANI2V["WanI2V"]
        WANFLF2V["WanFLF2V"]
        WANVACE["WanVace"]
    end
    
    subgraph "Diffusion Process"
        NOISE["Noise Initialization"]
        SAMPLING["Sampling Steps"]
        DENOISING["Denoising Process"]
    end
    
    SIGMAS --> DPMSOLVER
    SIGMAS --> UNIPC
    TIMESTEPS --> DPMSOLVER
    TIMESTEPS --> UNIPC
    
    DPMSOLVER --> SAMPLING
    UNIPC --> SAMPLING
    
    WANT2V --> SAMPLING
    WANI2V --> SAMPLING
    WANFLF2V --> SAMPLING
    WANVACE --> SAMPLING
    
    NOISE --> DENOISING
    SAMPLING --> DENOISING
```

Sources: [wan/utils/__init__.py:1-6]()

## Tokenization Utilities

The system includes tokenization utilities for processing text inputs across different generation tasks.

### HuggingFace Tokenizer Integration

The `HuggingfaceTokenizer` provides standardized text tokenization functionality, though it's exported in the module's `__all__` list but not directly imported in the main `__init__.py` file.

This tokenizer integrates with the T5 text encoder used throughout the system for processing text prompts and conditioning information.

## Video Processing Utilities

### VaceVideoProcessor

The `VaceVideoProcessor` provides specialized video processing capabilities for the VACE (Video Creation and Editing) model. This processor handles video-specific operations needed for video editing tasks.

```mermaid
graph LR
    subgraph "Input Processing"
        RAWVIDEO["Raw Video Input"]
        FRAMES["Video Frames"]
        METADATA["Video Metadata"]
    end
    
    subgraph "VaceVideoProcessor"
        PROCESSOR["VaceVideoProcessor"]
        PREPROCESS["Preprocessing"]
        POSTPROCESS["Postprocessing"]
    end
    
    subgraph "VACE Model"
        VACEMODEL["WanVace Model"]
        EDITING["Video Editing"]
        OUTPUT["Edited Video"]
    end
    
    RAWVIDEO --> PROCESSOR
    FRAMES --> PROCESSOR
    METADATA --> PROCESSOR
    
    PROCESSOR --> PREPROCESS
    PREPROCESS --> VACEMODEL
    VACEMODEL --> EDITING
    EDITING --> POSTPROCESS
    POSTPROCESS --> OUTPUT
```

Sources: [wan/utils/__init__.py:7](), [wan/utils/__init__.py:12]()

## Utility Function Architecture

The utility functions are organized in a modular architecture that supports the various generation tasks in Wan2.1.

### Module Organization

The utilities are structured across several specialized modules:

| Module | Components | Purpose |
|--------|------------|---------|
| `fm_solvers` | Flow schedulers and sampling functions | Core diffusion sampling |
| `fm_solvers_unipc` | UniPC scheduler implementation | Alternative sampling algorithm |
| `vace_processor` | Video processing utilities | VACE-specific video operations |

### Integration Pattern

```mermaid
graph TB
    subgraph "Utility Module Structure"
        INIT["wan/utils/__init__.py"]
        FMSOLVERS["fm_solvers.py"]
        FMUNIPC["fm_solvers_unipc.py"]
        VACEPROC["vace_processor.py"]
    end
    
    subgraph "Core Generation System"
        MODELS["Generation Models"]
        PIPELINE["Generation Pipeline"]
        INTERFACES["User Interfaces"]
    end
    
    subgraph "Exported Functions"
        SCHEDULES["Sampling Schedulers"]
        PROCESSORS["Video Processors"]
        TOKENIZERS["Text Tokenizers"]
    end
    
    FMSOLVERS --> INIT
    FMUNIPC --> INIT
    VACEPROC --> INIT
    
    INIT --> SCHEDULES
    INIT --> PROCESSORS
    INIT --> TOKENIZERS
    
    SCHEDULES --> MODELS
    PROCESSORS --> MODELS
    TOKENIZERS --> MODELS
    
    MODELS --> PIPELINE
    PIPELINE --> INTERFACES
```

The utility functions follow a consistent pattern where specialized implementations are developed in dedicated modules and then exposed through the main `__init__.py` file for use by the core generation models.

Sources: [wan/utils/__init__.py:1-13]()

## Usage in Generation Pipeline

These utility functions are integrated throughout the generation pipeline:

1. **Sampling Schedulers** - Used during the diffusion process in all generation models
2. **Tokenization** - Applied to text inputs for T5 encoder processing
3. **Video Processing** - Specialized handling for VACE video editing tasks

The utilities provide the foundational components that enable the core generation models to process inputs, manage the diffusion sampling process, and handle specialized video operations required for different generation tasks.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/distributed/xdit_context_parallel.py](wan/distributed/xdit_context_parallel.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This document covers advanced features and techniques in Wan2.1 for power users and developers who need to optimize performance, distribute workloads across multiple GPUs, or fine-tune generation parameters. For basic usage instructions, see [Overview](#1) and [Quickstart](#1.2). For model architecture details, see [Architecture](#2).

## 6.1 Distributed Processing

Wan2.1 supports sophisticated distributed processing techniques that enable efficient multi-GPU inference, which is particularly valuable for the 14B parameter models.

### FSDP (Fully Sharded Data Parallel)

Fully Sharded Data Parallel is a PyTorch feature that shards model parameters, gradients, and optimizer states across data parallel workers. In Wan2.1, FSDP can be applied to both the T5 encoder and DiT components.

```mermaid
flowchart TD
    subgraph "Single GPU Setup"
        M1["Full Model<br>Parameters"]
    end

    subgraph "FSDP Setup"
        S1["GPU 1<br>Model Shard 1"]
        S2["GPU 2<br>Model Shard 2"]
        S3["GPU 3<br>Model Shard 3"]
        S4["GPU N<br>Model Shard N"]
    end

    M1 --> S1
    M1 --> S2
    M1 --> S3
    M1 --> S4

    S1 <--> S2
    S2 <--> S3
    S3 <--> S4

    style S1 fill:white,stroke:black
    style S2 fill:white,stroke:black
    style S3 fill:white,stroke:black
    style S4 fill:white,stroke:black
    style M1 fill:white,stroke:black
```

To use FSDP in Wan2.1, the following command-line parameters can be used:

- `--t5_fsdp`: Enable FSDP for the T5 encoder model
- `--dit_fsdp`: Enable FSDP for the DiT model

Example usage:

```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --prompt "Your prompt here"
```

Sources: [generate.py:125-138]()

### Ulysses Strategy Parallelism (USP)

Wan2.1 implements [Ulysses Strategy](https://arxiv.org/abs/2309.14509) for parallel processing in DiT. This technique partitions the attention heads across multiple GPUs, enabling efficient scaling.

```mermaid
flowchart TD
    subgraph "Ulysses Strategy"
        Input["Input Tensor"] --> Split["Split Across<br>Attention Dimension"]
        Split --> GP1["GPU 1<br>Heads 1-10"]
        Split --> GP2["GPU 2<br>Heads 11-20"]
        Split --> GP3["GPU 3<br>Heads 21-30"]
        Split --> GP4["GPU 4<br>Heads 31-40"]
        
        GP1 --> Gather["Gather Results"]
        GP2 --> Gather
        GP3 --> Gather
        GP4 --> Gather
        
        Gather --> Output["Output Tensor"]
    end

    style Input fill:white,stroke:black
    style Split fill:white,stroke:black
    style GP1 fill:white,stroke:black
    style GP2 fill:white,stroke:black
    style GP3 fill:white,stroke:black
    style GP4 fill:white,stroke:black
    style Gather fill:white,stroke:black
    style Output fill:white,stroke:black
```

Key considerations for using Ulysses Strategy:

- The number of attention heads must be divisible by the `ulysses_size`
- For the 14B model with 40 heads, valid ulysses_size values are: 1, 2, 4, 5, 8, 10, 20, 40
- For the 1.3B model with 12 heads, valid ulysses_size values are: 1, 2, 3, 4, 6, 12

Example configuration:
```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --ulysses_size 8 --prompt "Your prompt here"
```

Sources: [generate.py:114-118](), [generate.py:254-266](), [generate.py:282-283]()

### Ring Strategy Parallelism

[Ring Strategy](https://arxiv.org/abs/2310.01889) is an alternative to Ulysses that partitions the sequence length dimension across GPUs. This is particularly useful for long sequences.

```mermaid
flowchart TD
    subgraph "Ring Strategy"
        Input1["Input Sequence"] --> Split1["Split Sequence<br>Across GPUs"]
        Split1 --> RS1["GPU 1<br>Tokens 1-20"]
        Split1 --> RS2["GPU 2<br>Tokens 21-40"]
        Split1 --> RS3["GPU 3<br>Tokens 41-60"]
        Split1 --> RS4["GPU 4<br>Tokens 61-80"]
        
        RS1 --> Gather1["Gather Results"]
        RS2 --> Gather1
        RS3 --> Gather1
        RS4 --> Gather1
        
        Gather1 --> Output1["Output Sequence"]
    end

    style Input1 fill:white,stroke:black
    style Split1 fill:white,stroke:black
    style RS1 fill:white,stroke:black
    style RS2 fill:white,stroke:black
    style RS3 fill:white,stroke:black
    style RS4 fill:white,stroke:black
    style Gather1 fill:white,stroke:black
    style Output1 fill:white,stroke:black
```

Key considerations for Ring Strategy:

- The sequence length must be divisible by the `ring_size`
- For a standard 81-frame video (as used in Wan2.1), valid ring_size values include: 1, 3, 9, 27, 81

Example configuration:
```bash
torchrun --nproc_per_node=9 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --ring_size 9 --prompt "Your prompt here"
```

Sources: [generate.py:119-123](), [generate.py:254-266]()

### Combining Strategies

Wan2.1 allows combining both Ulysses and Ring strategies for maximum parallelism. The total number of GPUs used must equal `ulysses_size` × `ring_size`.

```mermaid
flowchart TD
    subgraph "Combined Parallelism (ulysses_size=4, ring_size=2)"
        Inp["Input"] --> Split["Split by Head & Sequence"]
        Split --> G1["GPU 1<br>Heads 1-10<br>Tokens 1-40"]
        Split --> G2["GPU 2<br>Heads 1-10<br>Tokens 41-80"]
        Split --> G3["GPU 3<br>Heads 11-20<br>Tokens 1-40"]
        Split --> G4["GPU 4<br>Heads 11-20<br>Tokens 41-80"]
        Split --> G5["GPU 5<br>Heads 21-30<br>Tokens 1-40"]
        Split --> G6["GPU 6<br>Heads 21-30<br>Tokens 41-80"]
        Split --> G7["GPU 7<br>Heads 31-40<br>Tokens 1-40"]
        Split --> G8["GPU 8<br>Heads 31-40<br>Tokens 41-80"]
        
        G1 --> Gather1["Gather Results"]
        G2 --> Gather1
        G3 --> Gather1
        G4 --> Gather1
        G5 --> Gather1
        G6 --> Gather1
        G7 --> Gather1
        G8 --> Gather1
        
        Gather1 --> Outp["Output"]
    end

    style Inp fill:white,stroke:black
    style Split fill:white,stroke:black
    style G1 fill:white,stroke:black
    style G2 fill:white,stroke:black
    style G3 fill:white,stroke:black
    style G4 fill:white,stroke:black
    style G5 fill:white,stroke:black
    style G6 fill:white,stroke:black
    style G7 fill:white,stroke:black
    style G8 fill:white,stroke:black
    style Gather1 fill:white,stroke:black
    style Outp fill:white,stroke:black
```

Example combined configuration:
```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --ulysses_size 4 --ring_size 2 --prompt "Your prompt here"
```

Sources: [generate.py:255-266]()

## 6.2 Memory Optimization

Wan2.1 provides several approaches to reduce GPU memory usage, allowing inference on consumer-grade hardware.

### Model Offloading

The model offloading feature moves model parameters to CPU after each forward pass, significantly reducing GPU memory requirements at the cost of increased generation time.

```mermaid
sequenceDiagram
    participant GPU
    participant CPU
    participant RAM

    Note over GPU,RAM: Model Offloading Workflow
    
    CPU->>GPU: Load model parameters
    Note over GPU: Execute forward pass
    GPU->>CPU: Offload model parameters
    Note over CPU: Store parameters in RAM
    Note over GPU: Only keep activations in GPU
    Note over GPU: Process next batch
    
    CPU->>GPU: Reload model parameters 
    Note over GPU: Execute forward pass
    GPU->>CPU: Offload model parameters
```

Enable model offloading with the `--offload_model True` parameter:

```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --offload_model True --prompt "Your prompt here"
```

Sources: [generate.py:109-113](), [generate.py:236-239]()

### T5 CPU Offloading

For specialized memory optimization, Wan2.1 allows placing the T5 encoder model entirely on CPU, which is useful since text encoding is only performed once at the beginning of generation.

```mermaid
flowchart TD
    subgraph "Memory Usage With T5 Offloading"
        CPU["CPU Memory Space"] --- T5["T5 Encoder<br>(Text Encoding)"]
        GPU["GPU Memory Space"] --- DiT["DiT Model<br>(Diffusion Process)"]
        GPU --- VAE["WanVAE<br>(Decoding)"]
        T5 -- "encoded_text" --> DiT
        DiT -- "latents" --> VAE
    end

    style CPU fill:white,stroke:black
    style GPU fill:white,stroke:black
    style T5 fill:white,stroke:black
    style DiT fill:white,stroke:black
    style VAE fill:white,stroke:black
```

Enable T5 CPU offloading with the `--t5_cpu` parameter:

```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --t5_cpu --prompt "Your prompt here"
```

Sources: [generate.py:130-133]()

### Memory Optimization Comparison

The following table shows approximate memory usage for different optimization techniques on the T2V-1.3B model (480P resolution):

| Optimization Technique              | Approx. VRAM Usage | Generation Time | Comments |
|-------------------------------------|---------------------|-----------------|----------|
| No optimization                     | 16 GB               | 1x              | Requires high-end GPU |
| With `--t5_cpu`                     | 12 GB               | 1.1x            | Minimal impact on speed |
| With `--offload_model True`         | 8 GB                | 2x              | Significant slowdown |
| With `--t5_cpu --offload_model True`| 8 GB                | 2x              | Most memory-efficient option |
| With 8-GPU FSDP                     | 5-6 GB per GPU      | 0.3x            | Fastest option |

Sources: [README.md:497-512]()

## 6.3 Advanced Sampling Configuration

Wan2.1 provides several parameters to customize the sampling process for different quality and performance trade-offs.

### Sampling Solvers

Wan2.1 supports two different sampling solvers:

1. **UniPC** (default): The Uni Predictor-Corrector method, generally produces higher quality results
2. **DPM++**: An alternative solver that may produce different results for certain prompts

```mermaid
flowchart TD
    subgraph "Sampling Solvers"
        Input["Noise Input"] --> Solver{"--sample_solver"}
        Solver -- "unipc" --> UniPC["UniPC Solver<br>UniPCMultistepScheduler"]
        Solver -- "dpm++" --> DPMpp["DPM++ Solver<br>DPMSolverMultistepScheduler"]
        
        UniPC --> Output["Generated Output"]
        DPMpp --> Output
    end

    style Input fill:white,stroke:black
    style Solver fill:white,stroke:black
    style UniPC fill:white,stroke:black
    style DPMpp fill:white,stroke:black
    style Output fill:white,stroke:black
```

Select a solver using the `--sample_solver` parameter:

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --sample_solver dpm++ --prompt "Your prompt here"
```

Sources: [generate.py:192-196]()

### Sampling Steps and Shift

The number of sampling steps and sampling shift parameters significantly affect the generation quality and speed:

- `--sample_steps`: Controls the number of denoising steps (default: 50 for T2V, 40 for I2V)
- `--sample_shift`: A flow matching scheduler parameter that affects temporal coherence (default: 5.0 for 720P, 3.0 for 480P, 16 for FLF2V)

```mermaid
flowchart LR
    subgraph "Sampling Configuration Impact"
        SampSteps["--sample_steps (40-50)"] --> QualityVsSpeed["Quality vs. Speed"]
        SampShift["--sample_shift (3.0-16.0)"] --> TemporalCoherence["Temporal Coherence"]
    end

    style SampSteps fill:white,stroke:black
    style SampShift fill:white,stroke:black
    style QualityVsSpeed fill:white,stroke:black
    style TemporalCoherence fill:white,stroke:black
```

Customizing sampling parameters:

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --sample_steps 60 --sample_shift 4.5 --prompt "Your prompt here"
```

Sources: [generate.py:197-204](), [generate.py:54-62]()

### Guidance Scale

The classifier-free guidance scale (`--sample_guide_scale`) controls how closely the generation follows the prompt. Higher values adhere more strictly to the prompt but may produce less natural results.

```mermaid
flowchart LR
    subgraph "Guidance Scale Effect"
        Low["Low Scale (1-3)"] --> Creative["More Creative<br>Less Prompt Adherence"]
        Medium["Medium Scale (4-6)"] --> Balance["Balanced Results"]
        High["High Scale (7-10)"] --> Adherence["Strong Prompt Adherence<br>Potential Artifacts"]
    end

    style Low fill:white,stroke:black
    style Medium fill:white,stroke:black
    style High fill:white,stroke:black
    style Creative fill:white,stroke:black
    style Balance fill:white,stroke:black
    style Adherence fill:white,stroke:black
```

Recommended guidance scale settings:
- For T2V-14B: 5.0
- For T2V-1.3B: 6.0
- For I2V models: 5.0

Example usage:
```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --sample_guide_scale 6.0 --prompt "Your prompt here"
```

Sources: [generate.py:204-208](), [README.md:158-159]()

## 6.4 Pipeline Selection and Resolution

Wan2.1 provides multiple pipelines for different tasks, each with specific resolution support.

### Task and Resolution Matrix

The following table shows the supported resolutions for each task:

| Task      | Model              | 480P Support | 720P Support | Notes                                |
|-----------|--------------------|--------------|--------------|------------------------------------- |
| t2v-14B   | Wan2.1-T2V-14B     | ✓            | ✓            | Full resolution support              |
| t2v-1.3B  | Wan2.1-T2V-1.3B    | ✓            | Limited      | 720P less stable, 480P recommended   |
| i2v-14B   | Wan2.1-I2V-14B-720P| ✗            | ✓            | 720P only                            |
| i2v-14B   | Wan2.1-I2V-14B-480P| ✓            | ✗            | 480P only                            |
| flf2v-14B | Wan2.1-FLF2V-14B   | ✗            | ✓            | 720P only                            |

Sources: [README.md:110-139](), [README.md:258-284](), [README.md:383-403]()

### Resolution and Size Selection

For each pipeline, the `--size` parameter determines the output resolution:

```mermaid
flowchart TD
    subgraph "Task Resolution Pipeline"
        Task["Task Selection"] --> ResSupport{"Task-Specific<br>Resolution Support"}
        ResSupport -- "t2v-14B" --> Both14B["832*480 or 1280*720"]
        ResSupport -- "t2v-1.3B" --> T2V13B["832*480 (Recommended)<br>1280*720 (Limited)"]
        ResSupport -- "i2v-14B" --> I2V{"Model Version"}
        I2V -- "I2V-14B-480P" --> I2V480["832*480 Only"]
        I2V -- "I2V-14B-720P" --> I2V720["1280*720 Only"]
        ResSupport -- "flf2v-14B" --> FLF2V["1280*720 Only"]
    end

    style Task fill:white,stroke:black
    style ResSupport fill:white,stroke:black
    style Both14B fill:white,stroke:black
    style T2V13B fill:white,stroke:black
    style I2V fill:white,stroke:black
    style I2V480 fill:white,stroke:black
    style I2V720 fill:white,stroke:black
    style FLF2V fill:white,stroke:black
```

The specific meaning of `--size` varies by task:
- For T2V and T2I: Exact output dimensions 
- For I2V and FLF2V: Total area (maintaining input image aspect ratio)

Sources: [generate.py:85-96](), [README.md:295](), [README.md:413]()

### Custom Frame Count

You can customize the number of frames generated using the `--frame_num` parameter:

- Default for video tasks: 81 frames
- Default for image tasks: 1 frame

For video tasks, the frame count must follow the pattern 4n+1 (e.g., 5, 9, 13, 17, 21, ..., 81, ...)

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --frame_num 41 --prompt "Your prompt here"
```

Sources: [generate.py:97-102](), [generate.py:64-66]()

## 6.5 Prompt Engineering

Wan2.1 provides advanced prompt extension capabilities to enhance generation quality.

### Prompt Extension Methods

Two prompt extension methods are available:

1. **DashScope API** (cloud-based): Uses Alibaba Cloud's DashScope service
2. **Local Qwen** (local processing): Uses the Qwen language model locally

```mermaid
flowchart TD
    subgraph "Prompt Extension Workflow"
        Input["User Prompt"] --> ExtMethod{"--prompt_extend_method"}
        
        ExtMethod -- "dashscope" --> DS["DashScopePromptExpander<br>Remote API"]
        ExtMethod -- "local_qwen" --> LQ["QwenPromptExpander<br>Local Model"]
        
        DS --> DSModel["DashScope Models:<br>qwen-plus (T2V)<br>qwen-vl-max (I2V)"]
        LQ --> LQModel["Local Models:<br>Qwen/Qwen2.5-*-Instruct"]
        
        DSModel --> Enhanced["Enhanced Prompt"]
        LQModel --> Enhanced
        
        Enhanced --> Generator["Wan Generation Pipeline"]
    end

    style Input fill:white,stroke:black
    style ExtMethod fill:white,stroke:black
    style DS fill:white,stroke:black
    style LQ fill:white,stroke:black
    style DSModel fill:white,stroke:black
    style LQModel fill:white,stroke:black
    style Enhanced fill:white,stroke:black
    style Generator fill:white,stroke:black
```

Sources: [generate.py:150-170](), [README.md:183-205]()

### Prompt Extension Model Selection

The prompt extension model can be customized using the `--prompt_extend_model` parameter:

For text-to-video tasks:
- `Qwen/Qwen2.5-14B-Instruct`
- `Qwen/Qwen2.5-7B-Instruct`
- `Qwen/Qwen2.5-3B-Instruct`

For image-to-video or first-last-frame-to-video tasks:
- `Qwen/Qwen2.5-VL-7B-Instruct`
- `Qwen/Qwen2.5-VL-3B-Instruct`

Larger models generally provide better extension results but require more memory.

Example usage:
```bash
python generate.py --task i2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-I2V-14B-720P --image examples/i2v_input.JPG --use_prompt_extend --prompt_extend_model Qwen/Qwen2.5-VL-7B-Instruct --prompt "A white cat on a surfboard"
```

Sources: [README.md:195-200]()

### Prompt Extension Target Language

Prompt extension can target either Chinese or English using the `--prompt_extend_target_lang` parameter:

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --prompt "Two cats boxing" --use_prompt_extend --prompt_extend_method 'local_qwen' --prompt_extend_target_lang 'zh'
```

For the First-Last-Frame-to-Video (FLF2V) task, Chinese prompts are recommended as the model was primarily trained on Chinese text-video pairs.

Sources: [generate.py:165-170](), [README.md:94-95]()

## 6.6 Advanced Command-Line Options

This section summarizes all advanced command-line options available in Wan2.1.

### Distributed Processing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--t5_fsdp` | flag | False | Enable FSDP for T5 encoder |
| `--dit_fsdp` | flag | False | Enable FSDP for DiT model |
| `--ulysses_size` | int | 1 | Size of Ulysses parallelism |
| `--ring_size` | int | 1 | Size of Ring attention parallelism |

### Memory Optimization Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--offload_model` | bool | False/True* | Offload model to CPU after forward pass |
| `--t5_cpu` | flag | False | Place T5 encoder on CPU |

*Default is `False` for multi-GPU and `True` for single-GPU

### Sampling Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--sample_solver` | str | 'unipc' | Sampling solver ('unipc' or 'dpm++') |
| `--sample_steps` | int | 50/40* | Number of sampling steps |
| `--sample_shift` | float | 5.0/3.0/16.0* | Flow matching shift parameter |
| `--sample_guide_scale` | float | 5.0 | Classifier-free guidance scale |

*Depends on task and resolution

### Prompt Extension Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_prompt_extend` | flag | False | Enable prompt extension |
| `--prompt_extend_method` | str | 'local_qwen' | Method for prompt extension |
| `--prompt_extend_model` | str | None | Model to use for prompt extension |
| `--prompt_extend_target_lang` | str | 'zh' | Target language for extension |

Sources: [generate.py:80-214]()

## 6.7 Integration with Diffusers

Wan2.1 models are available in the Hugging Face Diffusers library, providing an alternative API for generation.

### Available Models in Diffusers

| Task | Model Name | Resolution |
|------|------------|------------|
| T2V | Wan-AI/Wan2.1-T2V-14B-Diffusers | 480P/720P |
| T2V | Wan-AI/Wan2.1-T2V-1.3B-Diffusers | 480P |
| I2V | Wan-AI/Wan2.1-I2V-14B-720P-Diffusers | 720P |
| I2V | Wan-AI/Wan2.1-I2V-14B-480P-Diffusers | 480P |

Example of using T2V with Diffusers:

```python
import torch
from diffusers.utils import export_to_video
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler

model_id = "Wan-AI/Wan2.1-T2V-14B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
flow_shift = 5.0  # 5.0 for 720P, 3.0 for 480P
scheduler = UniPCMultistepScheduler(
    prediction_type='flow_prediction', 
    use_flow_sigmas=True, 
    num_train_timesteps=1000, 
    flow_shift=flow_shift
)
pipe = WanPipeline.from_pretrained(model_id, vae=vae, torch_dtype=torch.bfloat16)
pipe.scheduler = scheduler
pipe.to("cuda")

# Generate video
output = pipe(
    prompt="Your prompt here",
    negative_prompt="Negative prompt here",
    height=720,
    width=1280,
    num_frames=81,
    guidance_scale=5.0,
).frames[0]
export_to_video(output, "output.mp4", fps=16)
```

Sources: [README.md:208-240](), [README.md:320-361]()

---

# Page: Distributed Processing

# Distributed Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/distributed/xdit_context_parallel.py](wan/distributed/xdit_context_parallel.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This page covers the distributed processing capabilities in Wan2.1, including FSDP (Fully Sharded Data Parallel), USP (Unified Sequence Parallelism), and xDiT integration. These techniques enable efficient training and inference on multi-GPU systems by distributing model parameters and computation across devices.

For memory optimization techniques like CPU offloading, see [Memory Optimization](#7.2). For the core model architectures that use these distributed strategies, see [Core Generation Models](#6).

## Overview

Wan2.1 implements two primary distributed processing strategies to handle large-scale video generation models:

| Strategy | Purpose | Implementation |
|----------|---------|----------------|
| **FSDP** | Parameter sharding across GPUs | `wan/distributed/fsdp.py` |
| **USP** | Sequence parallelism for long contexts | `wan/distributed/xdit_context_parallel.py` |
| **xDiT Integration** | Accelerated distributed inference | xFuser framework integration |

### Distributed Architecture Overview

```mermaid
graph TB
    subgraph "Model Components"
        T5["T5EncoderModel"]
        DiT["WanModel (DiT)"]
        VAE["WanVAE"]
    end
    
    subgraph "FSDP Sharding"
        FSDP_T5["FSDP(T5)"]
        FSDP_DiT["FSDP(DiT)"]
        shard_model["shard_model()"]
    end
    
    subgraph "USP Sequence Parallelism"
        usp_dit_forward["usp_dit_forward()"]
        usp_attn_forward["usp_attn_forward()"]
        xFuserLongContextAttention["xFuserLongContextAttention"]
    end
    
    subgraph "GPU Devices"
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU_N["GPU N"]
    end
    
    T5 --> shard_model
    DiT --> shard_model
    shard_model --> FSDP_T5
    shard_model --> FSDP_DiT
    
    DiT --> usp_dit_forward
    usp_dit_forward --> usp_attn_forward
    usp_attn_forward --> xFuserLongContextAttention
    
    FSDP_T5 --> GPU0
    FSDP_T5 --> GPU1
    FSDP_DiT --> GPU0
    FSDP_DiT --> GPU1
    
    usp_dit_forward --> GPU0
    usp_dit_forward --> GPU1
    usp_dit_forward --> GPU2
    usp_dit_forward --> GPU_N
```

Sources: [wan/distributed/fsdp.py:12-44](), [wan/distributed/xdit_context_parallel.py:93-181](), [wan/text2video.py:90-111]()

## FSDP Implementation

FSDP enables training and inference of large models by sharding parameters across multiple GPUs. Each GPU holds only a portion of the model parameters and gradients.

### FSDP Configuration

```mermaid
graph LR
    subgraph "FSDP Parameters"
        sharding_strategy["ShardingStrategy.FULL_SHARD"]
        mixed_precision["MixedPrecision"]
        auto_wrap_policy["lambda_auto_wrap_policy"]
    end
    
    subgraph "Precision Settings"
        param_dtype["param_dtype: bfloat16"]
        reduce_dtype["reduce_dtype: float32"] 
        buffer_dtype["buffer_dtype: float32"]
    end
    
    subgraph "Model Wrapping"
        model_blocks["model.blocks"]
        FSDP_wrapper["FSDP()"]
    end
    
    sharding_strategy --> FSDP_wrapper
    mixed_precision --> FSDP_wrapper
    auto_wrap_policy --> FSDP_wrapper
    
    param_dtype --> mixed_precision
    reduce_dtype --> mixed_precision
    buffer_dtype --> mixed_precision
    
    model_blocks --> auto_wrap_policy
    FSDP_wrapper --> model_blocks
```

The `shard_model` function applies FSDP sharding with the following key parameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `sharding_strategy` | `FULL_SHARD` | Complete parameter sharding |
| `param_dtype` | `torch.bfloat16` | Forward pass precision |
| `reduce_dtype` | `torch.float32` | Gradient reduction precision |
| `buffer_dtype` | `torch.float32` | Buffer storage precision |

Sources: [wan/distributed/fsdp.py:12-34]()

### FSDP Memory Management

The system includes memory cleanup utilities for FSDP models:

```mermaid
graph TD
    free_model_call["free_model()"]
    iterate_modules["for m in model.modules()"]
    check_fsdp["isinstance(m, FSDP)"]
    free_storage["_free_storage(m._handle.flat_param.data)"]
    del_model["del model"]
    gc_collect["gc.collect()"]
    empty_cache["torch.cuda.empty_cache()"]
    
    free_model_call --> iterate_modules
    iterate_modules --> check_fsdp
    check_fsdp --> free_storage
    free_storage --> del_model
    del_model --> gc_collect
    gc_collect --> empty_cache
```

Sources: [wan/distributed/fsdp.py:37-43]()

## USP and xDiT Integration

USP (Unified Sequence Parallelism) distributes sequence computation across GPUs, particularly beneficial for long video sequences. This is implemented through xDiT framework integration.

### Sequence Parallelism Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        input_sequence["Input Sequence [B, L, D]"]
        chunk_sequence["torch.chunk(seq, sp_world_size, dim=1)"]
        sp_rank_data["Rank-specific Sequence Chunk"]
    end
    
    subgraph "Attention Computation"
        qkv_computation["Q, K, V Computation"]
        rope_apply["rope_apply(q, grid_sizes, freqs)"]
        xFuserLongContextAttention_call["xFuserLongContextAttention()"]
    end
    
    subgraph "Communication"
        get_sp_group["get_sp_group()"]
        all_gather["all_gather(x, dim=1)"]
        output_sequence["Complete Output Sequence"]
    end
    
    input_sequence --> chunk_sequence
    chunk_sequence --> sp_rank_data
    sp_rank_data --> qkv_computation
    qkv_computation --> rope_apply
    rope_apply --> xFuserLongContextAttention_call
    xFuserLongContextAttention_call --> get_sp_group
    get_sp_group --> all_gather
    all_gather --> output_sequence
```

Sources: [wan/distributed/xdit_context_parallel.py:160-177](), [wan/distributed/xdit_context_parallel.py:183-226]()

### RoPE with Context Parallelism

The system implements RoPE (Rotary Position Embedding) with context parallelism support:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `rope_apply` | Apply rotary embeddings with parallelism | Frequency computation, complex multiplication |
| `pad_freqs` | Pad frequency tensors for parallel processing | Tensor padding to match distributed dimensions |
| `usp_attn_forward` | Attention forward pass with USP | Q/K/V computation, RoPE application, attention |

The RoPE implementation handles 3D frequency splits for temporal, height, and width dimensions:

```mermaid
graph LR
    freqs_input["freqs [M, C//2]"]
    freqs_split["freqs.split([c-2*(c//3), c//3, c//3])"]
    
    subgraph "Frequency Components"
        freq_temporal["Temporal: f frames"]
        freq_height["Height: h dimension"] 
        freq_width["Width: w dimension"]
    end
    
    subgraph "SP Processing"
        sp_size["get_sequence_parallel_world_size()"]
        sp_rank["get_sequence_parallel_rank()"]
        pad_freqs_call["pad_freqs(freqs_i, s * sp_size)"]
        rank_slice["freqs_i_rank = freqs_i[sp_rank*s:(sp_rank+1)*s]"]
    end
    
    freqs_input --> freqs_split
    freqs_split --> freq_temporal
    freqs_split --> freq_height
    freqs_split --> freq_width
    
    freq_temporal --> sp_size
    freq_height --> sp_size
    freq_width --> sp_size
    sp_size --> pad_freqs_call
    pad_freqs_call --> rank_slice
```

Sources: [wan/distributed/xdit_context_parallel.py:27-66](), [wan/distributed/xdit_context_parallel.py:14-24]()

## Model Integration

The distributed strategies are integrated into the main model classes through configuration flags and runtime modifications.

### WanT2V Distributed Configuration

```mermaid
graph TB
    subgraph "Initialization Flags"
        t5_fsdp["t5_fsdp: bool"]
        dit_fsdp["dit_fsdp: bool"] 
        use_usp["use_usp: bool"]
        t5_cpu["t5_cpu: bool"]
    end
    
    subgraph "T5 Model Setup"
        T5EncoderModel_init["T5EncoderModel()"]
        t5_shard_decision{"t5_fsdp?"}
        t5_shard_fn["shard_fn if t5_fsdp else None"]
    end
    
    subgraph "DiT Model Setup"
        WanModel_init["WanModel.from_pretrained()"]
        dit_shard_decision{"dit_fsdp?"}
        dit_shard_model["shard_fn(model)"]
        dit_to_device["model.to(device)"]
    end
    
    subgraph "USP Setup"
        usp_decision{"use_usp?"}
        method_replacement["Replace forward methods"]
        usp_dit_forward_replace["model.forward = usp_dit_forward"]
        usp_attn_forward_replace["block.self_attn.forward = usp_attn_forward"]
    end
    
    t5_fsdp --> t5_shard_decision
    t5_shard_decision --> t5_shard_fn
    t5_shard_fn --> T5EncoderModel_init
    
    dit_fsdp --> dit_shard_decision
    dit_shard_decision --> dit_shard_model
    dit_shard_decision --> dit_to_device
    
    use_usp --> usp_decision
    usp_decision --> method_replacement
    method_replacement --> usp_dit_forward_replace
    method_replacement --> usp_attn_forward_replace
```

Sources: [wan/text2video.py:37-111]()

### Runtime Model Distribution

The system dynamically applies distributed strategies during model initialization:

| Component | FSDP Support | USP Support | CPU Offload |
|-----------|--------------|-------------|-------------|
| **T5EncoderModel** | ✓ | ✗ | ✓ |
| **WanModel (DiT)** | ✓ | ✓ | ✓ |
| **WanVAE** | ✗ | ✗ | ✓ |

### VACE Model USP Integration

For VACE (Video Creation and Editing) models, USP includes specialized forward functions:

```mermaid
graph TD
    vace_context["vace_context input"]
    vace_patch_embedding["vace_patch_embedding()"]
    flatten_transpose["flatten(2).transpose(1, 2)"]
    context_pad["Pad to seq_len"]
    
    subgraph "Context Parallel Processing"
        context_chunk["torch.chunk(c, sp_world_size, dim=1)"]
        sp_rank_select["[sp_rank]"]
        vace_blocks_loop["for block in vace_blocks"]
        collect_hints["hints.append(c_skip)"]
    end
    
    vace_context --> vace_patch_embedding
    vace_patch_embedding --> flatten_transpose
    flatten_transpose --> context_pad
    context_pad --> context_chunk
    context_chunk --> sp_rank_select
    sp_rank_select --> vace_blocks_loop
    vace_blocks_loop --> collect_hints
```

Sources: [wan/distributed/xdit_context_parallel.py:68-91]()

## Performance Considerations

### Memory Efficiency

The distributed processing system optimizes GPU memory usage through several mechanisms:

| Strategy | Implementation | Memory Savings |
|----------|----------------|----------------|
| **Parameter Sharding** | FSDP `FULL_SHARD` | ~N× reduction (N = num_GPUs) |
| **Sequence Parallelism** | USP chunking | Proportional to sequence length |
| **CPU Offloading** | `t5_cpu=True` | T5 model parameters |
| **Model Offloading** | `offload_model=True` | DiT parameters during inference |

### Communication Overhead

USP requires collective communication operations for sequence reassembly:

```mermaid
graph LR
    subgraph "Forward Pass"
        input_chunk["Input Chunks"]
        local_computation["Local Computation"]
        all_gather_forward["all_gather() - Output"]
    end
    
    subgraph "Backward Pass"
        grad_output["Gradient Output"]
        reduce_scatter_backward["reduce_scatter() - Gradients"]
        local_grad_computation["Local Grad Computation"]
    end
    
    input_chunk --> local_computation
    local_computation --> all_gather_forward
    
    grad_output --> reduce_scatter_backward
    reduce_scatter_backward --> local_grad_computation
```

Sources: [wan/distributed/xdit_context_parallel.py:175-177]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This document covers memory optimization techniques and strategies available in the Wan2.1 video generation system. It focuses on reducing GPU memory usage, enabling efficient multi-GPU deployments, and managing memory lifecycle during video generation.

For distributed processing configurations, see [Distributed Processing](#8.1). For general architecture details, see [Architecture](#2).

## Overview of Memory Optimization Strategies

The Wan2.1 system provides multiple complementary approaches to optimize memory usage:

```mermaid
graph TD
    subgraph "Memory Optimization Strategies"
        OFFLOAD["Model Offloading"]
        FSDP["FSDP Parameter Sharding"]
        CPU_PLACEMENT["CPU Model Placement"]
        CLEANUP["Memory Cleanup"]
        MIXED_PRECISION["Mixed Precision"]
        USP["Unified Sequence Parallelism"]
    end
    
    subgraph "Model Components"
        T5["T5EncoderModel"]
        WANMODEL["WanModel"]
        VAE["WanVAE"]
    end
    
    subgraph "Memory Targets"
        GPU_MEM["GPU Memory"]
        CPU_MEM["CPU Memory"]
        SYSTEM_MEM["System Memory"]
    end
    
    OFFLOAD --> T5
    OFFLOAD --> WANMODEL
    FSDP --> WANMODEL
    FSDP --> T5
    CPU_PLACEMENT --> T5
    CLEANUP --> GPU_MEM
    MIXED_PRECISION --> FSDP
    USP --> WANMODEL
    
    T5 --> GPU_MEM
    T5 --> CPU_MEM
    WANMODEL --> GPU_MEM
    VAE --> GPU_MEM
```

*Sources: [generate.py:273-274](), [wan/distributed/fsdp.py:12-34](), [wan/text2video.py:174-184]()*

## Model Offloading

Model offloading automatically moves models between GPU and CPU memory during generation to reduce peak GPU memory usage.

### Offloading Configuration

The `offload_model` parameter controls automatic model offloading behavior:

```mermaid
graph LR
    subgraph "Offloading Decision Logic"
        WORLD_SIZE{"world_size > 1?"}
        AUTO_OFFLOAD["offload_model = False"]
        SINGLE_GPU["offload_model = True"]
    end
    
    subgraph "Offloading Actions"
        T5_OFFLOAD["text_encoder.model.cpu()"]
        MODEL_OFFLOAD["model.cpu()"]
        CACHE_CLEAR["torch.cuda.empty_cache()"]
        GC_COLLECT["gc.collect()"]
    end
    
    WORLD_SIZE -->|"Yes"| AUTO_OFFLOAD
    WORLD_SIZE -->|"No"| SINGLE_GPU
    
    AUTO_OFFLOAD --> T5_OFFLOAD
    SINGLE_GPU --> T5_OFFLOAD
    T5_OFFLOAD --> MODEL_OFFLOAD
    MODEL_OFFLOAD --> CACHE_CLEAR
    CACHE_CLEAR --> GC_COLLECT
```

*Sources: [generate.py:273-276](), [wan/text2video.py:178-179](), [wan/text2video.py:257-267]()*

### Offloading Implementation

The offloading mechanism works by moving models to CPU after each forward pass:

| Component | Offload Location | Trigger |
|-----------|------------------|---------|
| `T5EncoderModel` | [wan/text2video.py:178-179]() | After text encoding |
| `WanModel` | [wan/text2video.py:257-259]() | After diffusion sampling |
| Memory cleanup | [wan/text2video.py:265-267]() | After generation complete |

## FSDP Parameter Sharding

Fully Sharded Data Parallel (FSDP) distributes model parameters across multiple GPUs to reduce per-GPU memory usage.

### FSDP Configuration

```mermaid
graph TB
    subgraph "FSDP Configuration"
        SHARD_MODEL["shard_model()"]
        WRAP_POLICY["lambda_auto_wrap_policy"]
        MIXED_PRECISION["MixedPrecision"]
        SHARDING_STRATEGY["ShardingStrategy.FULL_SHARD"]
    end
    
    subgraph "Model Wrapping"
        MODEL_BLOCKS["model.blocks"]
        FSDP_WRAPPER["FSDP wrapper"]
    end
    
    subgraph "Data Types"
        PARAM_DTYPE["param_dtype: torch.bfloat16"]
        REDUCE_DTYPE["reduce_dtype: torch.float32"]
        BUFFER_DTYPE["buffer_dtype: torch.float32"]
    end
    
    SHARD_MODEL --> WRAP_POLICY
    WRAP_POLICY --> MODEL_BLOCKS
    MODEL_BLOCKS --> FSDP_WRAPPER
    SHARD_MODEL --> MIXED_PRECISION
    MIXED_PRECISION --> PARAM_DTYPE
    MIXED_PRECISION --> REDUCE_DTYPE
    MIXED_PRECISION --> BUFFER_DTYPE
    SHARD_MODEL --> SHARDING_STRATEGY
```

*Sources: [wan/distributed/fsdp.py:12-34](), [wan/text2video.py:71](), [wan/text2video.py:107-108]()*

### FSDP Memory Management

The FSDP system provides specialized memory management functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `shard_model()` | Wrap model with FSDP | [wan/distributed/fsdp.py:12-34]() |
| `free_model()` | Release FSDP parameters | [wan/distributed/fsdp.py:37-43]() |
| `_free_storage()` | Free parameter storage | [wan/distributed/fsdp.py:40]() |

## CPU Model Placement

The system supports placing specific models on CPU to reduce GPU memory usage.

### T5 CPU Placement

```mermaid
graph LR
    subgraph "T5 Placement Options"
        T5_CPU_FLAG["t5_cpu=True"]
        T5_GPU_FLAG["t5_cpu=False"]
    end
    
    subgraph "T5 Initialization"
        CPU_DEVICE["device=torch.device('cpu')"]
        GPU_DEVICE["device=self.device"]
    end
    
    subgraph "Inference Behavior"
        CPU_INFERENCE["context = text_encoder([prompt], cpu)"]
        GPU_INFERENCE["context = text_encoder([prompt], gpu)"]
        GPU_TRANSFER["context.to(self.device)"]
    end
    
    T5_CPU_FLAG --> CPU_DEVICE
    T5_GPU_FLAG --> GPU_DEVICE
    
    CPU_DEVICE --> CPU_INFERENCE
    GPU_DEVICE --> GPU_INFERENCE
    CPU_INFERENCE --> GPU_TRANSFER
```

*Sources: [wan/text2video.py:66](), [wan/text2video.py:75](), [wan/text2video.py:174-184]()*

### CPU Placement Configuration

CPU placement is configured during model initialization:

```python
# T5 CPU placement configuration
t5_cpu = True  # Place T5 on CPU
text_encoder = T5EncoderModel(
    device=torch.device('cpu'),  # CPU device
    checkpoint_path=checkpoint_path,
    tokenizer_path=tokenizer_path
)
```

## Memory Cleanup Operations

The system implements comprehensive memory cleanup to prevent memory leaks and optimize memory usage.

### Cleanup Sequence

```mermaid
graph TD
    subgraph "Memory Cleanup Sequence"
        DEL_VARS["del noise, latents"]
        DEL_SCHEDULER["del sample_scheduler"]
        GC_COLLECT["gc.collect()"]
        CUDA_SYNC["torch.cuda.synchronize()"]
        CUDA_EMPTY["torch.cuda.empty_cache()"]
        DIST_BARRIER["dist.barrier()"]
    end
    
    subgraph "FSDP Cleanup"
        FSDP_FREE["_free_storage()"]
        FSDP_DEL["del model"]
        FSDP_GC["gc.collect()"]
        FSDP_EMPTY["torch.cuda.empty_cache()"]
    end
    
    DEL_VARS --> DEL_SCHEDULER
    DEL_SCHEDULER --> GC_COLLECT
    GC_COLLECT --> CUDA_SYNC
    CUDA_SYNC --> CUDA_EMPTY
    CUDA_EMPTY --> DIST_BARRIER
    
    FSDP_FREE --> FSDP_DEL
    FSDP_DEL --> FSDP_GC
    FSDP_GC --> FSDP_EMPTY
```

*Sources: [wan/text2video.py:263-269](), [wan/distributed/fsdp.py:37-43]()*

## Mixed Precision Configuration

Mixed precision reduces memory usage by using different data types for different operations.

### Precision Settings

| Component | Data Type | Purpose |
|-----------|-----------|---------|
| Parameters | `torch.bfloat16` | Model weights storage |
| Gradients | `torch.float32` | Gradient computation |
| Buffers | `torch.float32` | Temporary storage |
| Inference | `self.param_dtype` | Forward pass computation |

*Sources: [wan/distributed/fsdp.py:15-17](), [wan/text2video.py:204]()*

## Command Line Memory Options

The `generate.py` script provides several command-line options for memory optimization:

| Option | Purpose | Default |
|--------|---------|---------|
| `--offload_model` | Enable model offloading | Auto-detected |
| `--t5_fsdp` | Enable T5 FSDP sharding | `False` |
| `--dit_fsdp` | Enable DiT FSDP sharding | `False` |
| `--t5_cpu` | Place T5 on CPU | `False` |
| `--ulysses_size` | USP parallelism size | `1` |
| `--ring_size` | Ring attention size | `1` |

*Sources: [generate.py:128-157](), [generate.py:144-152]()*

## Memory Usage Patterns

### Single GPU Configuration

```mermaid
graph LR
    subgraph "Single GPU Memory Strategy"
        OFFLOAD_ON["offload_model=True"]
        T5_CPU_OPT["t5_cpu=True (optional)"]
        SEQ_LOADING["Sequential model loading"]
        CLEANUP["Aggressive cleanup"]
    end
    
    subgraph "Memory Timeline"
        T5_LOAD["T5 → GPU"]
        T5_INFERENCE["T5 inference"]
        T5_OFFLOAD["T5 → CPU"]
        MODEL_LOAD["WanModel → GPU"]
        DIFFUSION["Diffusion sampling"]
        MODEL_OFFLOAD["WanModel → CPU"]
    end
    
    OFFLOAD_ON --> SEQ_LOADING
    SEQ_LOADING --> T5_LOAD
    T5_LOAD --> T5_INFERENCE
    T5_INFERENCE --> T5_OFFLOAD
    T5_OFFLOAD --> MODEL_LOAD
    MODEL_LOAD --> DIFFUSION
    DIFFUSION --> MODEL_OFFLOAD
```

*Sources: [generate.py:273-276](), [wan/text2video.py:174-184](), [wan/text2video.py:257-259]()*

### Multi-GPU Configuration

```mermaid
graph LR
    subgraph "Multi-GPU Memory Strategy"
        OFFLOAD_OFF["offload_model=False"]
        FSDP_SHARDING["FSDP parameter sharding"]
        PARALLEL_LOADING["Parallel model loading"]
        DIST_SYNC["Distributed synchronization"]
    end
    
    subgraph "Sharding Distribution"
        T5_SHARDS["T5 parameter shards"]
        MODEL_SHARDS["WanModel parameter shards"]
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GPUN["GPU N"]
    end
    
    FSDP_SHARDING --> T5_SHARDS
    FSDP_SHARDING --> MODEL_SHARDS
    T5_SHARDS --> GPU0
    T5_SHARDS --> GPU1
    T5_SHARDS --> GPUN
    MODEL_SHARDS --> GPU0
    MODEL_SHARDS --> GPU1
    MODEL_SHARDS --> GPUN
```

*Sources: [generate.py:285-290](), [wan/distributed/fsdp.py:19-33]()*

## Best Practices

### Memory Optimization Guidelines

1. **Single GPU Systems**: Enable `offload_model=True` and consider `t5_cpu=True`
2. **Multi-GPU Systems**: Use FSDP sharding with `t5_fsdp=True` and `dit_fsdp=True`
3. **Large Models**: Combine offloading with CPU placement for maximum memory efficiency
4. **Long Sequences**: Use USP parallelism to distribute sequence processing

### Configuration Examples

```bash
# Single GPU with maximum memory optimization
python generate.py --offload_model=True --t5_cpu=True

# Multi-GPU with FSDP sharding
torchrun --nproc_per_node=4 generate.py --t5_fsdp --dit_fsdp

# Multi-GPU with USP parallelism
torchrun --nproc_per_node=4 generate.py --ulysses_size=2 --ring_size=2
```

*Sources: [generate.py:128-157](), [generate.py:292-305]()*

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/configs/__init__.py](wan/configs/__init__.py)
- [wan/modules/model.py](wan/modules/model.py)

</details>



This developer guide provides technical documentation for developers who want to extend, modify, or integrate with the Wan2.1 video generation system. It covers the codebase structure, key interfaces, extension points, and development patterns used throughout the system.

For detailed configuration options, see [Configuration System](#8.1). For in-depth architectural explanations, see [Model Architecture Details](#8.2). For complete API documentation, see [API Reference](#8.3).

## Codebase Structure Overview

The Wan2.1 codebase is organized into several key modules that work together to provide video generation capabilities. The main entry point exports the core model classes through a clean interface.

**Package Architecture**

```mermaid
graph TD
    subgraph "Core Package Structure"
        WAN_INIT["wan/__init__.py<br/>Main Exports"]
        WAN_CONFIGS["wan/configs/<br/>Model Configurations"]
        WAN_MODULES["wan/modules/<br/>Core Components"]
    end
    
    subgraph "Core Model Classes"
        WANT2V["WanT2V<br/>wan/text2video.py"]
        WANI2V["WanI2V<br/>wan/image2video.py"] 
        WANFLF2V["WanFLF2V<br/>wan/first_last_frame2video.py"]
        WANVACE["WanVace/WanVaceMP<br/>wan/vace.py"]
    end
    
    subgraph "Interface Layers"
        GENERATE_CLI["generate.py<br/>CLI Interface"]
        GRADIO_APPS["gradio/*.py<br/>Web Interfaces"]
        DIFFUSERS_PIPE["diffusers/<br/>HF Integration"]
    end
    
    subgraph "Supporting Infrastructure"
        DISTRIBUTED["wan/distributed/<br/>Parallel Processing"]
        UTILS["wan/utils/<br/>Utilities"]
        PROMPT_EXT["prompt_extension/<br/>Prompt Enhancement"]
    end
    
    WAN_INIT --> WANT2V
    WAN_INIT --> WANI2V
    WAN_INIT --> WANFLF2V
    WAN_INIT --> WANVACE
    
    WANT2V --> WAN_MODULES
    WANI2V --> WAN_MODULES
    WANFLF2V --> WAN_MODULES
    WANVACE --> WAN_MODULES
    
    GENERATE_CLI --> WANT2V
    GENERATE_CLI --> WANI2V
    GENERATE_CLI --> WANFLF2V
    GENERATE_CLI --> WANVACE
    
    GRADIO_APPS --> WANT2V
    GRADIO_APPS --> WANI2V
    GRADIO_APPS --> WANFLF2V
    GRADIO_APPS --> WANVACE
    
    DIFFUSERS_PIPE --> WANT2V
    DIFFUSERS_PIPE --> WANI2V
    
    WANT2V --> DISTRIBUTED
    WANI2V --> DISTRIBUTED
    WANFLF2V --> DISTRIBUTED
    WANVACE --> DISTRIBUTED
```

**Main Package Exports**

The `wan` package exports its core functionality through `wan/__init__.py`:

- **Core Models**: `WanT2V`, `WanI2V`, `WanFLF2V`, `WanVace`, `WanVaceMP`
- **Supporting Modules**: `configs`, `distributed`, `modules`

This design allows developers to import core functionality directly:
```python
from wan import WanT2V, WanI2V, configs, distributed
```

Sources: [wan/__init__.py:1-6]()

## Core Model Architecture

The Wan2.1 system is built around the `WanModel` class, which is a diffusion transformer that supports multiple video generation tasks. Understanding the model architecture is crucial for extending the system.

**WanModel Architecture Mapping**

```mermaid
graph TD
    subgraph "WanModel Core Components"
        WANMODEL["WanModel<br/>wan/modules/model.py:372"]
        PATCH_EMB["patch_embedding<br/>Conv3d"]
        TEXT_EMB["text_embedding<br/>Linear + GELU"]
        TIME_EMB["time_embedding<br/>Linear + SiLU"]
        BLOCKS["blocks<br/>WanAttentionBlock[]"]
        HEAD["head<br/>Head"]
    end
    
    subgraph "WanAttentionBlock Structure"
        ATTENTION_BLOCK["WanAttentionBlock<br/>wan/modules/model.py:238"]
        NORM1["norm1<br/>WanLayerNorm"]
        SELF_ATTN["self_attn<br/>WanSelfAttention"]
        NORM3["norm3<br/>WanLayerNorm"]
        CROSS_ATTN["cross_attn<br/>WanT2VCrossAttention|WanI2VCrossAttention"]
        NORM2["norm2<br/>WanLayerNorm"]
        FFN["ffn<br/>Linear + GELU + Linear"]
        MODULATION["modulation<br/>Parameter"]
    end
    
    subgraph "Attention Mechanisms"
        SELF_ATTENTION["WanSelfAttention<br/>wan/modules/model.py:105"]
        T2V_CROSS["WanT2VCrossAttention<br/>wan/modules/model.py:162"]
        I2V_CROSS["WanI2VCrossAttention<br/>wan/modules/model.py:187"]
        FLASH_ATTN["flash_attention<br/>wan/modules/attention.py"]
    end
    
    subgraph "Positional Encodings"
        ROPE_PARAMS["rope_params<br/>wan/modules/model.py:32"]
        ROPE_APPLY["rope_apply<br/>wan/modules/model.py:43"]
        SINUSOIDAL["sinusoidal_embedding_1d<br/>wan/modules/model.py:18"]
    end
    
    WANMODEL --> PATCH_EMB
    WANMODEL --> TEXT_EMB
    WANMODEL --> TIME_EMB
    WANMODEL --> BLOCKS
    WANMODEL --> HEAD
    
    BLOCKS --> ATTENTION_BLOCK
    ATTENTION_BLOCK --> NORM1
    ATTENTION_BLOCK --> SELF_ATTN
    ATTENTION_BLOCK --> NORM3
    ATTENTION_BLOCK --> CROSS_ATTN
    ATTENTION_BLOCK --> NORM2
    ATTENTION_BLOCK --> FFN
    ATTENTION_BLOCK --> MODULATION
    
    SELF_ATTN --> SELF_ATTENTION
    CROSS_ATTN --> T2V_CROSS
    CROSS_ATTN --> I2V_CROSS
    SELF_ATTENTION --> FLASH_ATTN
    T2V_CROSS --> FLASH_ATTN
    I2V_CROSS --> FLASH_ATTN
    
    SELF_ATTENTION --> ROPE_PARAMS
    SELF_ATTENTION --> ROPE_APPLY
    TIME_EMB --> SINUSOIDAL
```

**Model Type Configuration**

The `WanModel` supports different model types through the `model_type` parameter:

| Model Type | Cross Attention Class | Purpose |
|------------|----------------------|---------|
| `'t2v'` | `WanT2VCrossAttention` | Text-to-video generation |
| `'i2v'` | `WanI2VCrossAttention` | Image-to-video generation |
| `'flf2v'` | `WanI2VCrossAttention` | First-last-frame-to-video |
| `'vace'` | `WanT2VCrossAttention` | Video editing |

**Key Model Components**

| Component | Class | Location | Purpose |
|-----------|-------|----------|---------|
| Patch Embedding | `nn.Conv3d` | [wan/modules/model.py:456-457]() | Convert video patches to tokens |
| Text Embedding | `nn.Sequential` | [wan/modules/model.py:458-460]() | Process text embeddings |
| Time Embedding | `nn.Sequential` | [wan/modules/model.py:462-464]() | Encode diffusion timesteps |
| Attention Blocks | `WanAttentionBlock` | [wan/modules/model.py:468-472]() | Core transformer layers |
| Output Head | `Head` | [wan/modules/model.py:475]() | Generate final outputs |

Sources: [wan/modules/model.py:372-632]()

## Attention Mechanism Architecture

The attention system in Wan2.1 is built around specialized attention classes that handle different input modalities. Understanding these mechanisms is crucial for extending the model's capabilities.

**Attention Class Hierarchy**

```mermaid
graph TD
    subgraph "Base Attention Classes"
        WAN_SELF_ATTN["WanSelfAttention<br/>wan/modules/model.py:105"]
        Q_PROJ["q<br/>nn.Linear"]
        K_PROJ["k<br/>nn.Linear"]
        V_PROJ["v<br/>nn.Linear"]
        O_PROJ["o<br/>nn.Linear"]
        NORM_Q["norm_q<br/>WanRMSNorm"]
        NORM_K["norm_k<br/>WanRMSNorm"]
    end
    
    subgraph "Cross-Attention Variants"
        T2V_CROSS_ATTN["WanT2VCrossAttention<br/>wan/modules/model.py:162"]
        I2V_CROSS_ATTN["WanI2VCrossAttention<br/>wan/modules/model.py:187"]
        K_IMG["k_img<br/>nn.Linear"]
        V_IMG["v_img<br/>nn.Linear"]
        NORM_K_IMG["norm_k_img<br/>WanRMSNorm"]
    end
    
    subgraph "Attention Registry"
        CROSS_ATTN_CLASSES["WAN_CROSSATTENTION_CLASSES<br/>wan/modules/model.py:232"]
        T2V_KEY["'t2v_cross_attn'"]
        I2V_KEY["'i2v_cross_attn'"]
    end
    
    subgraph "Flash Attention Integration"
        FLASH_ATTENTION["flash_attention<br/>wan/modules/attention.py"]
        ROPE_APPLY_FUNC["rope_apply<br/>wan/modules/model.py:43"]
    end
    
    WAN_SELF_ATTN --> Q_PROJ
    WAN_SELF_ATTN --> K_PROJ
    WAN_SELF_ATTN --> V_PROJ
    WAN_SELF_ATTN --> O_PROJ
    WAN_SELF_ATTN --> NORM_Q
    WAN_SELF_ATTN --> NORM_K
    
    T2V_CROSS_ATTN --> WAN_SELF_ATTN
    I2V_CROSS_ATTN --> WAN_SELF_ATTN
    I2V_CROSS_ATTN --> K_IMG
    I2V_CROSS_ATTN --> V_IMG
    I2V_CROSS_ATTN --> NORM_K_IMG
    
    CROSS_ATTN_CLASSES --> T2V_KEY
    CROSS_ATTN_CLASSES --> I2V_KEY
    T2V_KEY --> T2V_CROSS_ATTN
    I2V_KEY --> I2V_CROSS_ATTN
    
    WAN_SELF_ATTN --> FLASH_ATTENTION
    T2V_CROSS_ATTN --> FLASH_ATTENTION
    I2V_CROSS_ATTN --> FLASH_ATTENTION
    WAN_SELF_ATTN --> ROPE_APPLY_FUNC
```

**Attention Mechanism Details**

| Attention Class | Inheritance | Specific Features | Context Processing |
|-----------------|-------------|-------------------|-------------------|
| `WanSelfAttention` | Base class | RoPE positional encoding | Video tokens |
| `WanT2VCrossAttention` | Extends `WanSelfAttention` | Standard cross-attention | Text embeddings |
| `WanI2VCrossAttention` | Extends `WanSelfAttention` | Dual image/text attention | Image + text embeddings |

**Key Attention Constants**

```python
T5_CONTEXT_TOKEN_NUMBER = 512                    # Text context length
FIRST_LAST_FRAME_CONTEXT_TOKEN_NUMBER = 257 * 2  # Image context length
```

**Extension Points**

Developers can extend the attention system by:

1. **Adding New Cross-Attention Classes**: Implement custom attention patterns in `WAN_CROSSATTENTION_CLASSES`
2. **Modifying Positional Encoding**: Customize `rope_params` and `rope_apply` functions
3. **Custom Normalization**: Extend `WanRMSNorm` or `WanLayerNorm` classes
4. **Flash Attention Integration**: Customize attention computation in `flash_attention`

Sources: [wan/modules/model.py:14-235]()

## Configuration System Architecture

The Wan2.1 configuration system provides a centralized way to manage model parameters, supported resolutions, and task-specific settings. Understanding this system is essential for adding new models or modifying existing behavior.

**Configuration Registry Structure**

```mermaid
graph TD
    subgraph "Core Configuration Objects"
        WAN_CONFIGS["WAN_CONFIGS<br/>wan/configs/__init__.py:20"]
        SIZE_CONFIGS["SIZE_CONFIGS<br/>wan/configs/__init__.py:30"]
        SUPPORTED_SIZES["SUPPORTED_SIZES<br/>wan/configs/__init__.py:45"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS<br/>wan/configs/__init__.py:38"]
    end
    
    subgraph "Model Configuration Instances"
        T2V_14B["'t2v-14B'<br/>t2v_14B"]
        T2V_1_3B["'t2v-1.3B'<br/>t2v_1_3B"]
        I2V_14B["'i2v-14B'<br/>i2v_14B"]
        T2I_14B["'t2i-14B'<br/>t2i_14B"]
        FLF2V_14B["'flf2v-14B'<br/>flf2v_14B"]
        VACE_1_3B["'vace-1.3B'<br/>t2v_1_3B"]
        VACE_14B["'vace-14B'<br/>t2v_14B"]
    end
    
    subgraph "Size Configuration Options"
        SIZE_720_1280["'720*1280'<br/>(720, 1280)"]
        SIZE_1280_720["'1280*720'<br/>(1280, 720)"]
        SIZE_480_832["'480*832'<br/>(480, 832)"]
        SIZE_832_480["'832*480'<br/>(832, 480)"]
        SIZE_1024_1024["'1024*1024'<br/>(1024, 1024)"]
    end
    
    subgraph "Configuration Inheritance"
        BASE_T2V_14B["t2v_14B<br/>wan/configs/wan_t2v_14B.py"]
        BASE_I2V_14B["i2v_14B<br/>wan/configs/wan_i2v_14B.py"]
        BASE_T2V_1_3B["t2v_1_3B<br/>wan/configs/wan_t2v_1_3B.py"]
        DEEPCOPY["copy.deepcopy<br/>wan/configs/__init__.py:12"]
    end
    
    WAN_CONFIGS --> T2V_14B
    WAN_CONFIGS --> T2V_1_3B
    WAN_CONFIGS --> I2V_14B
    WAN_CONFIGS --> T2I_14B
    WAN_CONFIGS --> FLF2V_14B
    WAN_CONFIGS --> VACE_1_3B
    WAN_CONFIGS --> VACE_14B
    
    SIZE_CONFIGS --> SIZE_720_1280
    SIZE_CONFIGS --> SIZE_1280_720
    SIZE_CONFIGS --> SIZE_480_832
    SIZE_CONFIGS --> SIZE_832_480
    SIZE_CONFIGS --> SIZE_1024_1024
    
    T2I_14B --> DEEPCOPY
    FLF2V_14B --> DEEPCOPY
    DEEPCOPY --> BASE_T2V_14B
    DEEPCOPY --> BASE_I2V_14B
    
    BASE_T2V_14B --> T2V_14B
    BASE_I2V_14B --> I2V_14B
    BASE_T2V_1_3B --> T2V_1_3B
```

**Configuration Mapping Tables**

| Configuration Key | Base Configuration | Model Type | Shared With |
|-------------------|-------------------|------------|-------------|
| `'t2v-14B'` | `t2v_14B` | Text-to-video | - |
| `'t2v-1.3B'` | `t2v_1_3B` | Text-to-video | - |
| `'i2v-14B'` | `i2v_14B` | Image-to-video | - |
| `'t2i-14B'` | `t2v_14B` (copied) | Text-to-image | `'t2v-14B'` |
| `'flf2v-14B'` | `i2v_14B` (copied) | First-last-frame | `'i2v-14B'` |
| `'vace-1.3B'` | `t2v_1_3B` | Video editing | `'t2v-1.3B'` |
| `'vace-14B'` | `t2v_14B` | Video editing | `'t2v-14B'` |

**Supported Resolution Matrix**

| Model | 720×1280 | 1280×720 | 480×832 | 832×480 | 1024×1024 |
|-------|----------|----------|---------|---------|-----------|
| `t2v-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |
| `t2v-1.3B` | ✗ | ✗ | ✓ | ✓ | ✗ |
| `i2v-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |
| `flf2v-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |
| `t2i-14B` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `vace-1.3B` | ✗ | ✗ | ✓ | ✓ | ✗ |
| `vace-14B` | ✓ | ✓ | ✓ | ✓ | ✗ |

**Configuration Extension Pattern**

To add a new model configuration:

1. **Create base configuration**: Define model parameters in `wan/configs/`
2. **Register in WAN_CONFIGS**: Add entry to configuration registry
3. **Define supported sizes**: Add to `SUPPORTED_SIZES` mapping
4. **Handle inheritance**: Use `copy.deepcopy` for shared configurations

Example configuration extension:
```python
# Add to wan/configs/__init__.py
new_model_config = copy.deepcopy(base_config)
new_model_config.sample_neg_prompt = "custom negative prompt"
WAN_CONFIGS['new-model'] = new_model_config
SUPPORTED_SIZES['new-model'] = ('480*832', '832*480')
```

Sources: [wan/configs/__init__.py:1-54]()

## Development Workflow and Best Practices

Understanding the development workflow helps developers contribute effectively to the codebase and maintain consistency with existing patterns.

```mermaid
graph TD
    subgraph "Development Phases"
        SETUP["Environment Setup<br/>Dependencies & Build"]
        CONFIG["Configuration Design<br/>Model Parameters"]
        IMPLEMENT["Model Implementation<br/>Core Logic"]
        INTERFACE["Interface Integration<br/>CLI, Gradio, Diffusers"]
        TEST["Testing & Validation<br/>Unit & Integration Tests"]
        DEPLOY["Deployment<br/>Distribution & Packaging"]
    end
    
    subgraph "Code Quality Gates"
        LINT["Code Linting<br/>Style & Standards"]
        TYPE_CHECK["Type Checking<br/>Static Analysis"]
        UNIT_TESTS["Unit Tests<br/>Component Testing"]
        INTEGRATION_TESTS["Integration Tests<br/>End-to-End Validation"]
    end
    
    subgraph "Extension Points"
        NEW_MODEL["New Model Class<br/>Inherit from Base Pattern"]
        NEW_INTERFACE["New Interface<br/>CLI, Web, or API"]
        NEW_COMPONENT["New Component<br/>Encoder, Decoder, Scheduler"]
        NEW_DISTRIBUTED["New Distributed Strategy<br/>Parallelism & Optimization"]
    end
    
    SETUP --> CONFIG
    CONFIG --> IMPLEMENT
    IMPLEMENT --> INTERFACE
    INTERFACE --> TEST
    TEST --> DEPLOY
    
    IMPLEMENT --> LINT
    IMPLEMENT --> TYPE_CHECK
    INTERFACE --> UNIT_TESTS
    TEST --> INTEGRATION_TESTS
    
    IMPLEMENT --> NEW_MODEL
    INTERFACE --> NEW_INTERFACE
    IMPLEMENT --> NEW_COMPONENT
    IMPLEMENT --> NEW_DISTRIBUTED
```

**Key Development Patterns**

| Pattern | Description | Example Location |
|---------|-------------|------------------|
| Model Factory | Centralized model instantiation | `wan/__init__.py` exports |
| Configuration-Driven | Parameters defined in config files | `wan/configs/` directory |
| Interface Abstraction | Common interfaces across models | Model class `generate()` methods |
| Modular Components | Pluggable architecture pieces | `wan/modules/` subdirectories |
| Distributed-Ready | Built-in parallelism support | `wan/distributed/` strategies |

**Extension Guidelines**

When extending the system, developers should:

1. Follow the established naming conventions (e.g., `Wan*` for model classes)
2. Implement the common interface methods (`generate`, `preprocess`, `postprocess`)
3. Use the configuration system for parameterization
4. Add appropriate distributed processing support
5. Provide both CLI and programmatic interfaces
6. Include comprehensive documentation and examples

Sources: [wan/__init__.py:1-6]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flf2v_input_first_frame.png](examples/flf2v_input_first_frame.png)
- [examples/flf2v_input_last_frame.png](examples/flf2v_input_last_frame.png)
- [wan/configs/__init__.py](wan/configs/__init__.py)
- [wan/configs/wan_i2v_14B.py](wan/configs/wan_i2v_14B.py)

</details>



The configuration system in Wan2.1 provides centralized management of model parameters, component settings, and runtime configurations for all supported video generation tasks. This system handles model-specific configurations, resolution settings, and component initialization parameters across the entire codebase.

For information about using these configurations in actual model implementations, see [Core Generation Models](#6). For details on distributed processing configurations, see [Distributed Processing](#8.1).

## Configuration Architecture

The configuration system is organized around a hierarchical structure that separates shared settings from model-specific parameters. The system supports multiple model variants and provides flexible resolution and size configurations.

```mermaid
graph TD
    subgraph "Configuration Entry Point"
        INIT["wan/configs/__init__.py"]
    end
    
    subgraph "Model-Specific Configs"
        T2V_14B["wan_t2v_14B.py"]
        T2V_1_3B["wan_t2v_1_3B.py"]
        I2V_14B["wan_i2v_14B.py"]
        SHARED["shared_config.py"]
    end
    
    subgraph "Configuration Objects"
        WAN_CONFIGS["WAN_CONFIGS dict"]
        SIZE_CONFIGS["SIZE_CONFIGS dict"]
        SUPPORTED_SIZES["SUPPORTED_SIZES dict"]
    end
    
    subgraph "Derived Configurations"
        T2I_14B["t2i_14B (copy of t2v_14B)"]
        FLF2V_14B["flf2v_14B (copy of i2v_14B)"]
    end
    
    INIT --> T2V_14B
    INIT --> T2V_1_3B
    INIT --> I2V_14B
    T2V_14B --> SHARED
    T2V_1_3B --> SHARED
    I2V_14B --> SHARED
    
    INIT --> WAN_CONFIGS
    INIT --> SIZE_CONFIGS
    INIT --> SUPPORTED_SIZES
    
    INIT --> T2I_14B
    INIT --> FLF2V_14B
    T2V_14B --> T2I_14B
    I2V_14B --> FLF2V_14B
```

Sources: [wan/configs/__init__.py:1-54]()

## Model Configuration Registry

The central configuration registry maps model identifiers to their corresponding configuration objects. This mapping enables dynamic model loading and parameter management across the system.

| Model Identifier | Configuration Object | Purpose |
|------------------|---------------------|---------|
| `t2v-14B` | `t2v_14B` | Text-to-Video 14B parameter model |
| `t2v-1.3B` | `t2v_1_3B` | Text-to-Video 1.3B parameter model |
| `i2v-14B` | `i2v_14B` | Image-to-Video 14B parameter model |
| `t2i-14B` | `t2i_14B` | Text-to-Image 14B parameter model |
| `flf2v-14B` | `flf2v_14B` | First-Last-Frame-to-Video 14B parameter model |
| `vace-1.3B` | `t2v_1_3B` | Video editing 1.3B parameter model |
| `vace-14B` | `t2v_14B` | Video editing 14B parameter model |

The configuration system implements inheritance through `copy.deepcopy()` to create derived configurations:

```python
# t2i_14B inherits from t2v_14B
t2i_14B = copy.deepcopy(t2v_14B)
t2i_14B.__name__ = 'Config: Wan T2I 14B'

# flf2v_14B inherits from i2v_14B with modified negative prompt
flf2v_14B = copy.deepcopy(i2v_14B)
flf2v_14B.__name__ = 'Config: Wan FLF2V 14B'
flf2v_14B.sample_neg_prompt = "镜头切换，" + flf2v_14B.sample_neg_prompt
```

Sources: [wan/configs/__init__.py:11-28]()

## Size and Resolution Configuration

The system provides standardized resolution configurations and model-specific size support mappings.

### Resolution Configurations

```mermaid
graph LR
    subgraph "Standard Resolutions"
        R1["720x1280 (Portrait)"]
        R2["1280x720 (Landscape)"]
        R3["480x832 (Small Portrait)"]
        R4["832x480 (Small Landscape)"]
        R5["1024x1024 (Square)"]
    end
    
    subgraph "Size Configuration Maps"
        SIZE_CONFIGS["SIZE_CONFIGS"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS"]
    end
    
    subgraph "Model Support Matrix"
        T2V_14B_SIZES["t2v-14B: 4 sizes"]
        T2V_1_3B_SIZES["t2v-1.3B: 2 sizes"]
        I2V_14B_SIZES["i2v-14B: 4 sizes"]
        T2I_14B_SIZES["t2i-14B: 5 sizes"]
    end
    
    R1 --> SIZE_CONFIGS
    R2 --> SIZE_CONFIGS
    R3 --> SIZE_CONFIGS
    R4 --> SIZE_CONFIGS
    R5 --> SIZE_CONFIGS
    
    SIZE_CONFIGS --> MAX_AREA_CONFIGS
    SIZE_CONFIGS --> T2V_14B_SIZES
    SIZE_CONFIGS --> T2V_1_3B_SIZES
    SIZE_CONFIGS --> I2V_14B_SIZES
    SIZE_CONFIGS --> T2I_14B_SIZES
```

### Model-Specific Size Support

| Model | Supported Resolutions |
|-------|----------------------|
| `t2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2v-1.3B` | `480*832`, `832*480` |
| `i2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `flf2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2i-14B` | All 5 resolutions including `1024*1024` |
| `vace-1.3B` | `480*832`, `832*480` |
| `vace-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |

Sources: [wan/configs/__init__.py:30-53]()

## Component Configuration Structure

Individual model configurations follow a consistent structure that defines parameters for all major components: text encoders, vision encoders, VAE, and the transformer architecture.

```mermaid
graph TD
    subgraph "Configuration Object Structure"
        CONFIG["EasyDict Configuration"]
    end
    
    subgraph "Text Encoding Components"
        T5_CHECKPOINT["t5_checkpoint"]
        T5_TOKENIZER["t5_tokenizer"]
        T5_DTYPE["t5_dtype"]
    end
    
    subgraph "Vision Encoding Components"
        CLIP_MODEL["clip_model"]
        CLIP_CHECKPOINT["clip_checkpoint"]
        CLIP_TOKENIZER["clip_tokenizer"]
        CLIP_DTYPE["clip_dtype"]
    end
    
    subgraph "VAE Components"
        VAE_CHECKPOINT["vae_checkpoint"]
        VAE_STRIDE["vae_stride"]
    end
    
    subgraph "Transformer Architecture"
        PATCH_SIZE["patch_size"]
        DIM["dim"]
        FFN_DIM["ffn_dim"]
        NUM_HEADS["num_heads"]
        NUM_LAYERS["num_layers"]
        WINDOW_SIZE["window_size"]
        QK_NORM["qk_norm"]
        CROSS_ATTN_NORM["cross_attn_norm"]
    end
    
    CONFIG --> T5_CHECKPOINT
    CONFIG --> T5_TOKENIZER
    CONFIG --> T5_DTYPE
    CONFIG --> CLIP_MODEL
    CONFIG --> CLIP_CHECKPOINT
    CONFIG --> CLIP_TOKENIZER
    CONFIG --> CLIP_DTYPE
    CONFIG --> VAE_CHECKPOINT
    CONFIG --> VAE_STRIDE
    CONFIG --> PATCH_SIZE
    CONFIG --> DIM
    CONFIG --> FFN_DIM
    CONFIG --> NUM_HEADS
    CONFIG --> NUM_LAYERS
    CONFIG --> WINDOW_SIZE
    CONFIG --> QK_NORM
    CONFIG --> CROSS_ATTN_NORM
```

### I2V 14B Configuration Example

The I2V 14B configuration demonstrates the complete parameter structure:

| Component | Parameter | Value |
|-----------|-----------|-------|
| **T5 Text Encoder** | `t5_checkpoint` | `models_t5_umt5-xxl-enc-bf16.pth` |
| | `t5_tokenizer` | `google/umt5-xxl` |
| **CLIP Vision Encoder** | `clip_model` | `clip_xlm_roberta_vit_h_14` |
| | `clip_checkpoint` | `models_clip_open-clip-xlm-roberta-large-vit-huge-14.pth` |
| | `clip_tokenizer` | `xlm-roberta-large` |
| | `clip_dtype` | `torch.float16` |
| **VAE** | `vae_checkpoint` | `Wan2.1_VAE.pth` |
| | `vae_stride` | `(4, 8, 8)` |
| **Transformer** | `patch_size` | `(1, 2, 2)` |
| | `dim` | `5120` |
| | `ffn_dim` | `13824` |
| | `num_heads` | `40` |
| | `num_layers` | `40` |
| | `window_size` | `(-1, -1)` |

Sources: [wan/configs/wan_i2v_14B.py:1-37]()

## Configuration Loading and Usage

The configuration system provides a standardized interface for accessing model configurations throughout the codebase. Components can retrieve configurations by model identifier and access specific parameters through the `EasyDict` interface.

### Configuration Access Pattern

```python
from wan.configs import WAN_CONFIGS

# Get configuration for specific model
config = WAN_CONFIGS['i2v-14B']

# Access component parameters
t5_checkpoint = config.t5_checkpoint
vae_stride = config.vae_stride
transformer_dim = config.dim
```

### Environment Configuration

The configuration system also handles environment-specific settings:

```python
# Disable tokenizer parallelism for compatibility
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
```

Sources: [wan/configs/__init__.py:1-6]()

## Shared Configuration Inheritance

All model configurations inherit from a shared base configuration (`wan_shared_cfg`) that provides common parameters across all models. This inheritance pattern ensures consistency while allowing model-specific customizations.

### Configuration Inheritance Flow

```mermaid
graph TD
    subgraph "Base Configuration"
        SHARED_CFG["wan_shared_cfg"]
    end
    
    subgraph "Model-Specific Configurations"
        T2V_14B_CFG["t2v_14B"]
        T2V_1_3B_CFG["t2v_1_3B"]
        I2V_14B_CFG["i2v_14B"]
    end
    
    subgraph "Derived Configurations"
        T2I_14B_CFG["t2i_14B"]
        FLF2V_14B_CFG["flf2v_14B"]
    end
    
    SHARED_CFG --> T2V_14B_CFG
    SHARED_CFG --> T2V_1_3B_CFG
    SHARED_CFG --> I2V_14B_CFG
    
    T2V_14B_CFG --> T2I_14B_CFG
    I2V_14B_CFG --> FLF2V_14B_CFG
```

The inheritance pattern allows for:
- **Base Parameters**: Common settings shared across all models
- **Model-Specific Overrides**: Parameters specific to individual model variants
- **Task-Specific Modifications**: Customizations for specific tasks (e.g., modified negative prompts for FLF2V)

Sources: [wan/configs/wan_i2v_14B.py:5-11](), [wan/configs/__init__.py:11-18]()

---

# Page: Model Architecture Details

# Model Architecture Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/modules/__init__.py](wan/modules/__init__.py)
- [wan/modules/model.py](wan/modules/model.py)

</details>



This document provides a comprehensive technical overview of the WanModel architecture, the core diffusion transformer backbone that powers all generation tasks in Wan2.1. It covers the internal structure, attention mechanisms, embedding layers, and architectural variants that enable text-to-video, image-to-video, first-last-frame-to-video, and video editing capabilities.

For information about model configurations and parameter management, see [Configuration System](#9.1). For API documentation of the model classes, see [API Reference](#9.3).

## WanModel Architecture Overview

The `WanModel` class serves as the unified diffusion transformer backbone supporting multiple generation modes through architectural variants. The model follows a standard transformer architecture with specialized attention mechanisms and embedding layers tailored for video generation tasks.

**WanModel Core Architecture**

```mermaid
graph TB
    subgraph "Input Processing"
        VIDEO["Video Input<br/>[C_in, F, H, W]"]
        TEXT["Text Context<br/>[L, text_dim]"]
        CLIP["CLIP Features<br/>[257, 1280]"]
        TIME["Timestep t"]
    end
    
    subgraph "Embedding Layers"
        PATCH["patch_embedding<br/>Conv3d"]
        TEXT_EMB["text_embedding<br/>Linear + GELU + Linear"]
        TIME_EMB["time_embedding<br/>Linear + SiLU + Linear"]
        IMG_EMB["img_emb<br/>MLPProj"]
    end
    
    subgraph "Core Transformer"
        BLOCK1["WanAttentionBlock[0]"]
        BLOCK2["WanAttentionBlock[1]"]
        BLOCKN["WanAttentionBlock[N-1]"]
        
        BLOCK1 --> BLOCK2
        BLOCK2 --> BLOCKN
    end
    
    subgraph "Output"
        HEAD["Head<br/>LayerNorm + Linear"]
        UNPATCH["unpatchify<br/>Reshape to [C_out, F, H, W]"]
    end
    
    VIDEO --> PATCH
    TEXT --> TEXT_EMB
    TIME --> TIME_EMB
    CLIP --> IMG_EMB
    
    PATCH --> BLOCK1
    TEXT_EMB --> BLOCK1
    TIME_EMB --> BLOCK1
    IMG_EMB --> BLOCK1
    
    BLOCKN --> HEAD
    HEAD --> UNPATCH
```

Sources: [wan/modules/model.py:372-632]()

## WanAttentionBlock Structure

Each `WanAttentionBlock` contains self-attention, cross-attention, and feed-forward components with adaptive layer normalization controlled by time embeddings.

**WanAttentionBlock Internal Structure**

```mermaid
graph TB
    subgraph "Input"
        X["x<br/>[B, L, C]"]
        E["e<br/>[B, 6, C]"]
        CONTEXT["context<br/>[B, L2, C]"]
    end
    
    subgraph "Self-Attention Path"
        NORM1["norm1<br/>WanLayerNorm"]
        SELF_ATTN["self_attn<br/>WanSelfAttention"]
        MOD1["Modulation<br/>* (1 + e[1]) + e[0]"]
        SCALE1["Scale<br/>* e[2]"]
    end
    
    subgraph "Cross-Attention Path"
        NORM3["norm3<br/>WanLayerNorm"]
        CROSS_ATTN["cross_attn<br/>WanT2VCrossAttention<br/>or WanI2VCrossAttention"]
    end
    
    subgraph "Feed-Forward Path"
        NORM2["norm2<br/>WanLayerNorm"]
        FFN["ffn<br/>Linear + GELU + Linear"]
        MOD2["Modulation<br/>* (1 + e[4]) + e[3]"]
        SCALE2["Scale<br/>* e[5]"]
    end
    
    X --> MOD1
    NORM1 --> MOD1
    MOD1 --> SELF_ATTN
    SELF_ATTN --> SCALE1
    SCALE1 --> NORM3
    
    NORM3 --> CROSS_ATTN
    CONTEXT --> CROSS_ATTN
    CROSS_ATTN --> NORM2
    
    NORM2 --> MOD2
    MOD2 --> FFN
    FFN --> SCALE2
    
    E --> MOD1
    E --> MOD2
    E --> SCALE1
    E --> SCALE2
```

Sources: [wan/modules/model.py:238-318]()

## Attention Mechanisms

The model implements three distinct attention mechanisms with rotary position embeddings (RoPE) for spatial-temporal understanding.

### Self-Attention with RoPE

The `WanSelfAttention` class implements multi-head self-attention with 3D rotary position embeddings for video data.

**Self-Attention Data Flow**

```mermaid
graph LR
    subgraph "Query/Key/Value Projection"
        X["x<br/>[B, L, C]"]
        Q_PROJ["q<br/>Linear"]
        K_PROJ["k<br/>Linear"]
        V_PROJ["v<br/>Linear"]
        
        X --> Q_PROJ
        X --> K_PROJ
        X --> V_PROJ
    end
    
    subgraph "RoPE Application"
        Q["Q<br/>[B, L, num_heads, head_dim]"]
        K["K<br/>[B, L, num_heads, head_dim]"]
        V["V<br/>[B, L, num_heads, head_dim]"]
        
        ROPE_Q["rope_apply(Q, grid_sizes, freqs)"]
        ROPE_K["rope_apply(K, grid_sizes, freqs)"]
        
        Q_PROJ --> Q
        K_PROJ --> K
        V_PROJ --> V
        
        Q --> ROPE_Q
        K --> ROPE_K
    end
    
    subgraph "Attention Computation"
        FLASH_ATTN["flash_attention<br/>(q, k, v, seq_lens, window_size)"]
        O_PROJ["o<br/>Linear"]
        
        ROPE_Q --> FLASH_ATTN
        ROPE_K --> FLASH_ATTN
        V --> FLASH_ATTN
        
        FLASH_ATTN --> O_PROJ
    end
```

Sources: [wan/modules/model.py:105-160]()

### Cross-Attention Variants

The model supports two cross-attention variants depending on the task:

| Class | Task | Context Processing |
|-------|------|-------------------|
| `WanT2VCrossAttention` | Text-to-Video | Text embeddings only |
| `WanI2VCrossAttention` | Image-to-Video, FLF2V | Text + Image embeddings |

**WanI2VCrossAttention Architecture**

```mermaid
graph TB
    subgraph "Context Splitting"
        CONTEXT["context<br/>[B, L2, C]"]
        IMG_CONTEXT["image_context<br/>[B, 257, C]"]
        TEXT_CONTEXT["text_context<br/>[B, 512, C]"]
        
        CONTEXT --> IMG_CONTEXT
        CONTEXT --> TEXT_CONTEXT
    end
    
    subgraph "Dual Cross-Attention"
        Q["Query<br/>[B, L1, num_heads, head_dim]"]
        
        K_TEXT["k(text_context)"]
        V_TEXT["v(text_context)"]
        K_IMG["k_img(image_context)"]
        V_IMG["v_img(image_context)"]
        
        ATTN_TEXT["flash_attention(q, k_text, v_text)"]
        ATTN_IMG["flash_attention(q, k_img, v_img)"]
        
        Q --> ATTN_TEXT
        Q --> ATTN_IMG
        
        K_TEXT --> ATTN_TEXT
        V_TEXT --> ATTN_TEXT
        K_IMG --> ATTN_IMG
        V_IMG --> ATTN_IMG
    end
    
    subgraph "Output Combination"
        ADD["x + img_x"]
        O_PROJ["o<br/>Linear"]
        
        ATTN_TEXT --> ADD
        ATTN_IMG --> ADD
        ADD --> O_PROJ
    end
```

Sources: [wan/modules/model.py:187-230]()

## Embedding and Projection Components

### Patch Embedding

Video inputs are converted to patches using 3D convolution with configurable patch sizes.

```mermaid
graph LR
    VIDEO["Video<br/>[C_in, F, H, W]"] --> CONV3D["patch_embedding<br/>Conv3d(kernel=patch_size, stride=patch_size)"]
    CONV3D --> PATCHES["Patches<br/>[dim, F/t_patch, H/h_patch, W/w_patch]"]
    PATCHES --> FLATTEN["Flatten & Transpose<br/>[F*H*W/(t_patch*h_patch*w_patch), dim]"]
```

Sources: [wan/modules/model.py:456-457](), [wan/modules/model.py:534-543]()

### Text Embedding

Text features from T5 encoder are projected to the model's hidden dimension.

```mermaid
graph LR
    TEXT["T5 Features<br/>[L, text_dim]"] --> LINEAR1["Linear(text_dim, dim)"]
    LINEAR1 --> GELU["GELU(tanh)"]
    GELU --> LINEAR2["Linear(dim, dim)"]
    LINEAR2 --> TEXT_EMB["Text Embeddings<br/>[L, dim]"]
```

Sources: [wan/modules/model.py:458-460]()

### Time Embedding with Modulation

Timestep embeddings control adaptive layer normalization throughout the model.

```mermaid
graph TB
    subgraph "Time Embedding"
        T["Timestep t"]
        SIN_EMB["sinusoidal_embedding_1d<br/>(freq_dim, t)"]
        TIME_EMB["time_embedding<br/>Linear + SiLU + Linear"]
        TIME_PROJ["time_projection<br/>SiLU + Linear(dim, dim*6)"]
        
        T --> SIN_EMB
        SIN_EMB --> TIME_EMB
        TIME_EMB --> TIME_PROJ
    end
    
    subgraph "Modulation Parameters"
        E0["e0<br/>[B, 6, dim]"]
        MODULATION["modulation<br/>[1, 6, dim]"]
        E_FINAL["e<br/>[B, 6, dim]"]
        
        TIME_PROJ --> E0
        MODULATION --> E_FINAL
        E0 --> E_FINAL
    end
    
    subgraph "Usage in Blocks"
        E_CHUNKS["e.chunk(6, dim=1)"]
        E1["e[0]: shift_1"]
        E2["e[1]: scale_1"]
        E3["e[2]: gate_1"]
        E4["e[3]: shift_2"]
        E5["e[4]: scale_2"]
        E6["e[5]: gate_2"]
        
        E_FINAL --> E_CHUNKS
        E_CHUNKS --> E1
        E_CHUNKS --> E2
        E_CHUNKS --> E3
        E_CHUNKS --> E4
        E_CHUNKS --> E5
        E_CHUNKS --> E6
    end
```

Sources: [wan/modules/model.py:462-464](), [wan/modules/model.py:546-550](), [wan/modules/model.py:275-277]()

## Model Variants and Cross-Attention Types

The `WanModel` supports four distinct generation modes through architectural variants:

| Model Type | Cross-Attention Class | Additional Components |
|------------|----------------------|----------------------|
| `t2v` | `WanT2VCrossAttention` | Text embeddings only |
| `i2v` | `WanI2VCrossAttention` | + `MLPProj` for image features |
| `flf2v` | `WanI2VCrossAttention` | + `MLPProj` with positional embedding |
| `vace` | `WanI2VCrossAttention` | Video editing variant |

**Model Variant Selection**

```mermaid
graph TB
    subgraph "Model Type Selection"
        INIT["WanModel.__init__(model_type)"]
        T2V["model_type == 't2v'"]
        I2V["model_type == 'i2v'"]
        FLF2V["model_type == 'flf2v'"]
        VACE["model_type == 'vace'"]
        
        INIT --> T2V
        INIT --> I2V
        INIT --> FLF2V
        INIT --> VACE
    end
    
    subgraph "Cross-Attention Assignment"
        T2V_CROSS["cross_attn_type = 't2v_cross_attn'"]
        I2V_CROSS["cross_attn_type = 'i2v_cross_attn'"]
        
        T2V --> T2V_CROSS
        I2V --> I2V_CROSS
        FLF2V --> I2V_CROSS
        VACE --> I2V_CROSS
    end
    
    subgraph "Component Creation"
        WAN_T2V["WanT2VCrossAttention"]
        WAN_I2V["WanI2VCrossAttention"]
        MLP_IMG["MLPProj(flf_pos_emb=False)"]
        MLP_FLF["MLPProj(flf_pos_emb=True)"]
        
        T2V_CROSS --> WAN_T2V
        I2V_CROSS --> WAN_I2V
        
        I2V --> MLP_IMG
        FLF2V --> MLP_FLF
        VACE --> MLP_IMG
    end
```

Sources: [wan/modules/model.py:437-438](), [wan/modules/model.py:467-472](), [wan/modules/model.py:487-488]()

## Forward Pass Data Flow

The complete forward pass processes multiple input modalities through the transformer stack.

**Complete Forward Pass**

```mermaid
graph TB
    subgraph "Input Preparation"
        X_LIST["x: List[Tensor]<br/>[C_in, F, H, W]"]
        Y_LIST["y: List[Tensor]<br/>[C_in, F, H, W]"]
        T_BATCH["t: Tensor<br/>[B]"]
        CONTEXT_LIST["context: List[Tensor]<br/>[L, text_dim]"]
        CLIP_FEA["clip_fea: Tensor<br/>[B, 257, 1280]"]
        
        CONCAT["torch.cat([x, y], dim=0)"]
        X_LIST --> CONCAT
        Y_LIST --> CONCAT
    end
    
    subgraph "Embedding Stage"
        PATCH_EMB["patch_embedding<br/>Conv3d"]
        TEXT_EMB["text_embedding<br/>Linear layers"]
        TIME_EMB["time_embedding<br/>Sinusoidal + Linear"]
        IMG_EMB["img_emb<br/>MLPProj"]
        
        CONCAT --> PATCH_EMB
        CONTEXT_LIST --> TEXT_EMB
        T_BATCH --> TIME_EMB
        CLIP_FEA --> IMG_EMB
    end
    
    subgraph "Context Concatenation"
        CONTEXT_CONCAT["torch.concat([context_clip, context], dim=1)"]
        IMG_EMB --> CONTEXT_CONCAT
        TEXT_EMB --> CONTEXT_CONCAT
    end
    
    subgraph "Transformer Blocks"
        BLOCK_0["blocks[0]<br/>WanAttentionBlock"]
        BLOCK_1["blocks[1]<br/>WanAttentionBlock"]
        BLOCK_N["blocks[N-1]<br/>WanAttentionBlock"]
        
        BLOCK_0 --> BLOCK_1
        BLOCK_1 --> BLOCK_N
    end
    
    subgraph "Output Processing"
        HEAD["head<br/>Head layer"]
        UNPATCH["unpatchify<br/>Reshape to videos"]
        
        BLOCK_N --> HEAD
        HEAD --> UNPATCH
    end
    
    PATCH_EMB --> BLOCK_0
    TIME_EMB --> BLOCK_0
    CONTEXT_CONCAT --> BLOCK_0
```

Sources: [wan/modules/model.py:493-582]()

## Architectural Components Summary

### Core Classes and Their Roles

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `WanModel` | Main diffusion transformer | `forward()`, `unpatchify()`, `init_weights()` |
| `WanAttentionBlock` | Transformer block | `forward()` with modulation |
| `WanSelfAttention` | Self-attention with RoPE | `forward()` with 3D positioning |
| `WanT2VCrossAttention` | Text cross-attention | `forward()` with text context |
| `WanI2VCrossAttention` | Image+text cross-attention | `forward()` with dual context |
| `WanRMSNorm` | RMS normalization | `forward()` with efficient norm |
| `WanLayerNorm` | Layer normalization | `forward()` with float32 precision |
| `Head` | Output projection | `forward()` with modulation |
| `MLPProj` | Image feature projection | `forward()` with optional pos embed |

### Key Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `sinusoidal_embedding_1d` | Time embedding generation | [wan/modules/model.py:18-28]() |
| `rope_params` | RoPE frequency computation | [wan/modules/model.py:32-39]() |
| `rope_apply` | 3D RoPE application | [wan/modules/model.py:43-70]() |

Sources: [wan/modules/model.py:1-632]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/__init__.py](wan/__init__.py)
- [wan/modules/__init__.py](wan/modules/__init__.py)

</details>



This document provides a comprehensive reference for all public APIs, classes, and utilities in the Wan2.1 video generation system. It covers the programmatic interfaces for integrating Wan2.1 models into applications, including core model classes, utility functions, schedulers, and configuration systems.

For usage examples and getting started guides, see [Quickstart](#1.2). For detailed model architecture information, see [Model Architecture Details](#8.2). For configuration options, see [Configuration System](#8.1).

## API Structure Overview

The Wan2.1 API is organized into several key modules that provide different levels of abstraction for video generation tasks.

### Primary API Module Structure

```mermaid
graph TD
    subgraph "wan Module (Primary API)"
        WanT2V["WanT2V"]
        WanI2V["WanI2V"] 
        WanFLF2V["WanFLF2V"]
        WanVace["WanVace"]
        WanVaceMP["WanVaceMP"]
    end
    
    subgraph "wan.configs Module"
        configs["configs"]
    end
    
    subgraph "wan.distributed Module"
        distributed["distributed"]
    end
    
    subgraph "wan.modules Module"
        WanVAE["WanVAE"]
        WanModel["WanModel"]
        VaceWanModel["VaceWanModel"]
        T5Model["T5Model"]
        T5Encoder["T5Encoder"]
        T5Decoder["T5Decoder"]
        T5EncoderModel["T5EncoderModel"]
        HuggingfaceTokenizer["HuggingfaceTokenizer"]
        flash_attention["flash_attention"]
    end
    
    WanT2V --> WanModel
    WanI2V --> WanModel
    WanFLF2V --> WanModel
    WanVace --> VaceWanModel
    WanVaceMP --> VaceWanModel
    
    WanT2V --> WanVAE
    WanI2V --> WanVAE
    WanFLF2V --> WanVAE
    WanVace --> WanVAE
    WanVaceMP --> WanVAE
    
    WanT2V --> T5EncoderModel
    WanI2V --> T5EncoderModel
    WanFLF2V --> T5EncoderModel
    WanVace --> T5EncoderModel
    WanVaceMP --> T5EncoderModel
    
    WanT2V --> configs
    WanI2V --> configs
    WanFLF2V --> configs
    WanVace --> configs
    WanVaceMP --> configs
    
    WanModel --> flash_attention
    VaceWanModel --> flash_attention
```

### Module Import Structure

```mermaid
graph LR
    subgraph "wan Package Root"
        wan_init["wan/__init__.py"]
    end
    
    subgraph "Core Modules"
        modules_init["wan/modules/__init__.py"]
        configs_module["wan.configs"]
        distributed_module["wan.distributed"]
    end
    
    subgraph "Model Classes"
        text2video["wan.text2video.WanT2V"]
        image2video["wan.image2video.WanI2V"]
        flf2v["wan.first_last_frame2video.WanFLF2V"]
        vace["wan.vace.WanVace"]
        vace_mp["wan.vace.WanVaceMP"]
    end
    
    wan_init --> configs_module
    wan_init --> distributed_module
    wan_init --> modules_init
    wan_init --> text2video
    wan_init --> image2video
    wan_init --> flf2v
    wan_init --> vace
    wan_init --> vace_mp
```

Sources: [wan/__init__.py:1-6](), [wan/modules/__init__.py:1-19]()

## Core Model Classes

The primary API consists of five main model classes that implement different video generation modalities.

### Video Generation Models

| Class | Import Path | Purpose | Key Features |
|-------|-------------|---------|--------------|
| `WanT2V` | `wan.text2video.WanT2V` | Text-to-video generation | DiT-based architecture |
| `WanI2V` | `wan.image2video.WanI2V` | Image-to-video generation | Conditional generation |
| `WanFLF2V` | `wan.first_last_frame2video.WanFLF2V` | First-last frame to video | Frame interpolation |
| `WanVace` | `wan.vace.WanVace` | Video creation and editing | Single model inference |
| `WanVaceMP` | `wan.vace.WanVaceMP` | Video creation and editing | Multi-part processing |

### Core Model Components

The video generation models are built on top of shared architectural components:

| Component | Class | Purpose | Usage Context |
|-----------|-------|---------|---------------|
| Diffusion Transformer | `WanModel` | Main generation model | T2V, I2V, FLF2V |
| Video Editing Model | `VaceWanModel` | Specialized for editing | VACE models |
| Video Autoencoder | `WanVAE` | Encode/decode video latents | All models |
| Text Encoder | `T5EncoderModel` | Encode text prompts | Text-conditioned models |

### Basic Usage Pattern

```python
# Import from wan package
from wan import WanT2V, WanI2V, WanFLF2V, WanVace, WanVaceMP

# Text-to-video generation
t2v_model = WanT2V.from_pretrained(model_path)
video = t2v_model.generate(
    prompt="A cat playing in the garden",
    num_frames=16,
    height=480,
    width=832
)

# Image-to-video generation
i2v_model = WanI2V.from_pretrained(model_path)
video = i2v_model.generate(
    image=input_image,
    prompt="Wind blowing through the scene",
    num_frames=16
)
```

Sources: [wan/__init__.py:2-5](), [wan/modules/__init__.py:8-18]()

## Core Module Components

The `wan.modules` package provides the fundamental building blocks for all video generation models.

### Module Architecture

```mermaid
graph TD
    subgraph "wan.modules Package"
        WanModel["WanModel"]
        VaceWanModel["VaceWanModel"]
        WanVAE["WanVAE"]
        T5Model["T5Model"]
        T5Encoder["T5Encoder"]
        T5Decoder["T5Decoder"]
        T5EncoderModel["T5EncoderModel"]
        HuggingfaceTokenizer["HuggingfaceTokenizer"]
        flash_attention["flash_attention"]
    end
    
    subgraph "Model Hierarchies"
        T5Model --> T5Encoder
        T5Model --> T5Decoder
        T5EncoderModel --> T5Encoder
        WanModel --> flash_attention
        VaceWanModel --> flash_attention
    end
    
    subgraph "Video Generation Pipeline"
        text_input["Text Input"]
        image_input["Image Input"]
        video_output["Video Output"]
    end
    
    text_input --> HuggingfaceTokenizer
    HuggingfaceTokenizer --> T5EncoderModel
    T5EncoderModel --> WanModel
    image_input --> WanModel
    WanModel --> WanVAE
    WanVAE --> video_output
```

### Core Model Components

| Component | Class | Import Path | Purpose |
|-----------|-------|-------------|---------|
| Diffusion Transformer | `WanModel` | `wan.modules.model.WanModel` | Main generation backbone |
| Video Editing Model | `VaceWanModel` | `wan.modules.vace_model.VaceWanModel` | VACE-specific architecture |
| Video Autoencoder | `WanVAE` | `wan.modules.vae.WanVAE` | Video encoding/decoding |
| Text Encoder | `T5EncoderModel` | `wan.modules.t5.T5EncoderModel` | Text feature extraction |
| Tokenizer | `HuggingfaceTokenizer` | `wan.modules.tokenizers.HuggingfaceTokenizer` | Text tokenization |

### Text Processing Components

| Component | Class | Purpose | Dependencies |
|-----------|-------|---------|--------------|
| Full T5 Model | `T5Model` | Complete T5 architecture | `T5Encoder`, `T5Decoder` |
| T5 Encoder | `T5Encoder` | Encode text sequences | Transformer layers |
| T5 Decoder | `T5Decoder` | Decode text sequences | Transformer layers |
| T5 Encoder Model | `T5EncoderModel` | Encoder-only T5 variant | `T5Encoder` |

### Attention Mechanisms

| Function | Import Path | Purpose | Usage Context |
|----------|-------------|---------|---------------|
| `flash_attention` | `wan.modules.attention.flash_attention` | Memory-efficient attention | `WanModel`, `VaceWanModel` |

Sources: [wan/modules/__init__.py:1-19]()

## Configuration and Distributed Systems

The `wan.configs` and `wan.distributed` modules provide configuration management and distributed computing capabilities.

### Configuration System

```mermaid
graph TD
    subgraph "wan.configs Module"
        configs["Configuration System"]
    end
    
    subgraph "Model Configurations"
        model_configs["Model Configs"]
        size_configs["Size Configs"]
        training_configs["Training Configs"]
    end
    
    subgraph "Configuration Usage"
        WanT2V_config["WanT2V Configuration"]
        WanI2V_config["WanI2V Configuration"]
        WanFLF2V_config["WanFLF2V Configuration"]
        WanVace_config["WanVace Configuration"]
    end
    
    configs --> model_configs
    configs --> size_configs
    configs --> training_configs
    
    model_configs --> WanT2V_config
    model_configs --> WanI2V_config
    model_configs --> WanFLF2V_config
    model_configs --> WanVace_config
    
    size_configs --> WanT2V_config
    size_configs --> WanI2V_config
    size_configs --> WanFLF2V_config
    size_configs --> WanVace_config
```

### Distributed Computing

```mermaid
graph TD
    subgraph "wan.distributed Module"
        distributed["Distributed System"]
    end
    
    subgraph "Distributed Strategies"
        fsdp["FSDP Support"]
        usp["USP (Sequence Parallelism)"]
        multi_gpu["Multi-GPU Training"]
    end
    
    subgraph "Model Distribution"
        model_sharding["Model Sharding"]
        gradient_sync["Gradient Synchronization"]
        memory_optimization["Memory Optimization"]
    end
    
    distributed --> fsdp
    distributed --> usp
    distributed --> multi_gpu
    
    fsdp --> model_sharding
    usp --> gradient_sync
    multi_gpu --> memory_optimization
    
    model_sharding --> WanModel
    gradient_sync --> WanModel
    memory_optimization --> WanVAE
```

### Configuration API Usage

```python
# Configuration system usage
from wan import configs, distributed

# Access model configurations
model_config = configs.get_model_config("t2v", "14B")
size_config = configs.get_size_config("720p")

# Distributed computing setup
distributed.setup_fsdp(model)
distributed.enable_usp(model, sequence_parallel=True)
```

Sources: [wan/__init__.py:1]()

## Integration APIs

Wan2.1 provides integration with popular frameworks and interfaces for different use cases.

### Framework Integration

```mermaid
graph TD
    subgraph "External Integrations"
        diffusers["HuggingFace Diffusers"]
        comfyui["ComfyUI Nodes"]
        gradio["Gradio Web Apps"]
    end
    
    subgraph "Core Models"
        WanT2V["WanT2V"]
        WanI2V["WanI2V"]
        WanFLF2V["WanFLF2V"]
        WanVace["WanVace"]
    end
    
    subgraph "Integration Layers"
        wan_pipeline["WanPipeline"]
        wan_i2v_pipeline["WanImageToVideoPipeline"]
        comfy_nodes["ComfyUI Custom Nodes"]
        gradio_interfaces["Gradio Interfaces"]
    end
    
    diffusers --> wan_pipeline
    diffusers --> wan_i2v_pipeline
    comfyui --> comfy_nodes
    gradio --> gradio_interfaces
    
    wan_pipeline --> WanT2V
    wan_i2v_pipeline --> WanI2V
    comfy_nodes --> WanT2V
    comfy_nodes --> WanI2V
    comfy_nodes --> WanFLF2V
    gradio_interfaces --> WanT2V
    gradio_interfaces --> WanI2V
    gradio_interfaces --> WanFLF2V
    gradio_interfaces --> WanVace
```

### Integration Usage Patterns

```python
# HuggingFace Diffusers integration
from diffusers import WanPipeline

pipe = WanPipeline.from_pretrained("path/to/model")
video = pipe(
    prompt="A beautiful sunset over mountains",
    num_frames=16,
    guidance_scale=7.5
)

# Direct model usage
from wan import WanT2V

model = WanT2V.from_pretrained("path/to/model")
video = model.generate(
    prompt="A beautiful sunset over mountains",
    num_frames=16,
    guidance_scale=7.5
)
```

### Integration Features

| Integration | Components | Key Features |
|-------------|------------|--------------|
| Diffusers | `WanPipeline`, `WanImageToVideoPipeline` | Standard pipeline interface |
| ComfyUI | Custom nodes | Visual workflow integration |
| Gradio | Web interfaces | Interactive generation |

## Command Line Interface API

The CLI provides programmatic access through the `generate.py` entry point and model-specific implementations.

### CLI Model Dispatch

```mermaid
graph TD
    subgraph "generate.py Entry Point"
        generate_py["generate.py"]
        arg_parser["ArgumentParser"]
        model_dispatcher["Model Dispatcher"]
    end
    
    subgraph "Model Classes"
        WanT2V_class["WanT2V"]
        WanI2V_class["WanI2V"]
        WanFLF2V_class["WanFLF2V"]
        WanVace_class["WanVace"]
        WanVaceMP_class["WanVaceMP"]
    end
    
    subgraph "Model Methods"
        t2v_generate["WanT2V.generate()"]
        i2v_generate["WanI2V.generate()"]
        flf2v_generate["WanFLF2V.generate()"]
        vace_generate["WanVace.generate()"]
        vacemp_generate["WanVaceMP.generate()"]
    end
    
    generate_py --> arg_parser
    arg_parser --> model_dispatcher
    
    model_dispatcher --> WanT2V_class
    model_dispatcher --> WanI2V_class
    model_dispatcher --> WanFLF2V_class
    model_dispatcher --> WanVace_class
    model_dispatcher --> WanVaceMP_class
    
    WanT2V_class --> t2v_generate
    WanI2V_class --> i2v_generate
    WanFLF2V_class --> flf2v_generate
    WanVace_class --> vace_generate
    WanVaceMP_class --> vacemp_generate
```

### CLI Task Types

| Task Type | Class | CLI Command | Description |
|-----------|-------|-------------|-------------|
| `t2v` | `WanT2V` | `--task t2v` | Text-to-video generation |
| `i2v` | `WanI2V` | `--task i2v` | Image-to-video generation |
| `flf2v` | `WanFLF2V` | `--task flf2v` | First-last frame to video |
| `vace` | `WanVace` | `--task vace` | Video creation and editing |
| `vace_mp` | `WanVaceMP` | `--task vace_mp` | Multi-part video editing |

### CLI Usage Examples

```bash
# Text-to-video generation
python generate.py --task t2v --prompt "A cat playing in the garden"

# Image-to-video generation
python generate.py --task i2v --image_path input.jpg --prompt "Wind blowing"

# First-last frame to video
python generate.py --task flf2v --first_frame first.jpg --last_frame last.jpg

# Video editing with VACE
python generate.py --task vace --video_path input.mp4 --prompt "Add snow effect"

# Multi-part video editing
python generate.py --task vace_mp --video_path input.mp4 --prompt "Edit in segments"
```

Sources: Based on model class structure from [wan/__init__.py:2-5]()

## Error Handling and Exceptions

The API uses standard Python exception patterns with custom exception classes for model-specific errors.

### Common Exception Types

| Exception | When Raised | Typical Cause |
|-----------|-------------|---------------|
| `ModelNotFoundError` | Model loading fails | Invalid model path |
| `InsufficientMemoryError` | GPU memory exceeded | Model too large for hardware |
| `InvalidConfigurationError` | Configuration mismatch | Incompatible size/model combo |
| `GenerationTimeoutError` | Generation takes too long | Resource constraints |

### Error Handling Patterns

```python
try:
    model = WanT2V.from_pretrained(model_path)
    video = model.generate(prompt="Example")
except ModelNotFoundError:
    # Handle missing model
    pass
except InsufficientMemoryError:
    # Enable CPU offloading
    model.enable_cpu_offload()
    video = model.generate(prompt="Example")
```

This API reference provides the foundation for programmatic interaction with Wan2.1. For implementation examples, see the respective model documentation pages ([Text-to-Video](#6.1), [Image-to-Video](#6.2), etc.).

---

# Page: Examples and Assets

# Examples and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/girl.png](examples/girl.png)
- [examples/snake.png](examples/snake.png)
- [tests/test.sh](tests/test.sh)

</details>



This document provides comprehensive examples of using the Wan2.1 video generation system and describes the organization of test assets, sample data, and validation resources. It covers test scenarios, example configurations, and asset management patterns used throughout the system.

For detailed usage instructions, see [Command Line Interface](#3). For web interface examples, see [Gradio Web Interfaces](#5.1). For model-specific configuration details, see [Configuration System](#9.1).

## Test Scenarios and Usage Examples

The system includes comprehensive test scenarios that demonstrate various model configurations and usage patterns. These examples serve as both validation tools and practical usage references.

### Test Execution Framework

The primary test framework is organized around the `test.sh` script, which provides systematic testing of all model variants and deployment configurations.

```mermaid
graph TD
    TEST_SCRIPT["test.sh"] --> MODEL_DIR["Model Directory Parameter"]
    TEST_SCRIPT --> GPUS["GPU Count Parameter"]
    
    TEST_SCRIPT --> T2V_1_3B["t2v_1_3B()"]
    TEST_SCRIPT --> T2V_14B["t2v_14B()"]
    TEST_SCRIPT --> T2I_14B["t2i_14B()"]
    TEST_SCRIPT --> I2V_14B_480P["i2v_14B_480p()"]
    TEST_SCRIPT --> I2V_14B_720P["i2v_14B_720p()"]
    TEST_SCRIPT --> VACE_1_3B["vace_1_3B()"]
    
    T2V_1_3B --> GENERATE_PY["generate.py"]
    T2V_14B --> GENERATE_PY
    T2I_14B --> GENERATE_PY
    I2V_14B_480P --> GENERATE_PY
    I2V_14B_720P --> GENERATE_PY
    VACE_1_3B --> GENERATE_PY
    
    GENERATE_PY --> SINGLE_GPU["Single GPU Mode"]
    GENERATE_PY --> MULTI_GPU["Multi GPU Mode (torchrun)"]
    
    MULTI_GPU --> FSDP_CONFIG["--dit_fsdp --t5_fsdp"]
    MULTI_GPU --> ULYSSES_CONFIG["--ulysses_size"]
    
    T2V_1_3B --> PROMPT_EXTEND["Prompt Extension Tests"]
    I2V_14B_480P --> PROMPT_EXTEND
    
    PROMPT_EXTEND --> LOCAL_QWEN["Local Qwen Models"]
    PROMPT_EXTEND --> DASHSCOPE["DashScope API"]
```

**Sources:** [tests/test.sh:1-121]()

### Model Configuration Examples

The test suite demonstrates various model configurations and their corresponding asset requirements.

| Model Task | Checkpoint Directory | Resolution | GPU Requirements | Special Features |
|------------|---------------------|------------|------------------|------------------|
| `t2v-1.3B` | `Wan2.1-T2V-1.3B` | 480×832, 832×480 | 1+ GPUs | Prompt extension support |
| `t2v-14B` | `Wan2.1-T2V-14B` | 480×832, 832×480 | 1+ GPUs | Large model variant |
| `t2i-14B` | `Wan2.1-T2V-14B` | 480×832, 832×480 | 1+ GPUs | Uses T2V checkpoint |
| `i2v-14B` | `Wan2.1-I2V-14B-480P` | 832×480 | 1+ GPUs | 480p video generation |
| `i2v-14B` | `Wan2.1-I2V-14B-720P` | 720×1280 | 1+ GPUs | 720p video generation |
| `vace-1.3B` | `VACE-Wan2.1-1.3B-Preview` | 480×832 | Multi-GPU only | Video editing model |

**Sources:** [tests/test.sh:19-121]()

## Asset Organization Structure

The system follows a structured approach to organizing model assets, test data, and configuration files.

```mermaid
graph TB
    subgraph "Model Assets"
        MODEL_DIR["Model Directory Root"]
        MODEL_DIR --> T2V_1_3B_DIR["Wan2.1-T2V-1.3B/"]
        MODEL_DIR --> T2V_14B_DIR["Wan2.1-T2V-14B/"]
        MODEL_DIR --> I2V_14B_480P_DIR["Wan2.1-I2V-14B-480P/"]
        MODEL_DIR --> I2V_14B_720P_DIR["Wan2.1-I2V-14B-720P/"]
        MODEL_DIR --> VACE_1_3B_DIR["VACE-Wan2.1-1.3B-Preview/"]
    end
    
    subgraph "Test Framework"
        TEST_SH["test.sh"]
        GENERATE_PY["generate.py"]
        REPO_ROOT["Repository Root"]
        SCRIPT_DIR["tests/ Directory"]
    end
    
    subgraph "Configuration Parameters"
        CKPT_DIR["--ckpt_dir"]
        TASK_TYPE["--task"]
        SIZE_PARAM["--size"]
        FSDP_FLAGS["--dit_fsdp --t5_fsdp"]
        ULYSSES_PARAM["--ulysses_size"]
    end
    
    TEST_SH --> REPO_ROOT
    SCRIPT_DIR --> REPO_ROOT
    GENERATE_PY --> CKPT_DIR
    GENERATE_PY --> TASK_TYPE
    GENERATE_PY --> SIZE_PARAM
    
    CKPT_DIR --> T2V_1_3B_DIR
    CKPT_DIR --> T2V_14B_DIR
    CKPT_DIR --> I2V_14B_480P_DIR
    CKPT_DIR --> I2V_14B_720P_DIR
    CKPT_DIR --> VACE_1_3B_DIR
```

**Sources:** [tests/test.sh:12-14](), [tests/test.sh:20-110]()

## Example Usage Patterns

### Single GPU Configuration Examples

The system provides standard single GPU usage patterns for each model variant:

```bash
# Text-to-Video 1.3B model
python generate.py --task t2v-1.3B --size 480*832 --ckpt_dir $T2V_1_3B_CKPT_DIR

# Text-to-Video 14B model  
python generate.py --task t2v-14B --size 480*832 --ckpt_dir $T2V_14B_CKPT_DIR

# Text-to-Image 14B model
python generate.py --task t2i-14B --size 480*832 --ckpt_dir $T2V_14B_CKPT_DIR

# Image-to-Video 14B 480p model
python generate.py --task i2v-14B --size 832*480 --ckpt_dir $I2V_14B_CKPT_DIR
```

**Sources:** [tests/test.sh:24](), [tests/test.sh:46](), [tests/test.sh:63](), [tests/test.sh:78]()

### Multi-GPU Configuration Examples

Multi-GPU deployments use `torchrun` with FSDP and Ulysses parallelism:

```bash
# Multi-GPU Text-to-Video with FSDP
torchrun --nproc_per_node=$GPUS generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS

# Multi-GPU Image-to-Video with distributed processing
torchrun --nproc_per_node=$GPUS generate.py --task i2v-14B --ckpt_dir $I2V_14B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS

# VACE model (multi-GPU only)
torchrun --nproc_per_node=$GPUS generate.py --ulysses_size $GPUS --task vace-1.3B --size 480*832 --ckpt_dir $VACE_1_3B_CKPT_DIR
```

**Sources:** [tests/test.sh:28](), [tests/test.sh:82](), [tests/test.sh:110]()

### Prompt Extension Examples

The system supports prompt enhancement through local Qwen models and DashScope API:

```bash
# Local Qwen model prompt extension
torchrun --nproc_per_node=$GPUS generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct" --prompt_extend_target_lang "en"

# DashScope API prompt extension (requires DASH_API_KEY)
torchrun --nproc_per_node=$GPUS generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_method "dashscope"

# Vision-language model for I2V prompt extension
torchrun --nproc_per_node=$GPUS generate.py --task i2v-14B --ckpt_dir $I2V_14B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-VL-3B-Instruct" --prompt_extend_target_lang "en"
```

**Sources:** [tests/test.sh:31](), [tests/test.sh:35](), [tests/test.sh:85]()

## Environment and Asset Requirements

### Environment Variable Configuration

The test framework checks for specific environment variables and adapts behavior accordingly:

| Environment Variable | Purpose | Usage |
|---------------------|---------|-------|
| `DASH_API_KEY` | DashScope API authentication | Required for DashScope prompt extension |
| `MODEL_DIR` | Base directory for model checkpoints | Passed as script parameter |
| `GPUS` | Number of GPUs for distributed processing | Passed as script parameter |

**Sources:** [tests/test.sh:4-10](), [tests/test.sh:33-38]()

### Test Execution Flow

```mermaid
graph LR
    START["test.sh execution"] --> PARAM_CHECK["Parameter validation"]
    PARAM_CHECK --> ENV_SETUP["Environment setup"]
    ENV_SETUP --> REPO_ROOT_CD["Change to repo root"]
    
    REPO_ROOT_CD --> T2I_TEST["t2i_14B()"]
    T2I_TEST --> T2V_1_3B_TEST["t2v_1_3B()"]
    T2V_1_3B_TEST --> T2V_14B_TEST["t2v_14B()"]
    T2V_14B_TEST --> I2V_480P_TEST["i2v_14B_480p()"]
    I2V_480P_TEST --> I2V_720P_TEST["i2v_14B_720p()"]
    I2V_720P_TEST --> VACE_TEST["vace_1_3B()"]
    
    T2V_1_3B_TEST --> DASH_CHECK["DASH_API_KEY check"]
    I2V_480P_TEST --> DASH_CHECK
    DASH_CHECK --> DASHSCOPE_TEST["DashScope tests"]
    DASH_CHECK --> SKIP_DASHSCOPE["Skip DashScope tests"]
    
    subgraph "Test Types"
        SINGLE_GPU_TEST["Single GPU tests"]
        MULTI_GPU_TEST["Multi GPU tests"]
        PROMPT_EXTEND_TEST["Prompt extension tests"]
    end
    
    T2I_TEST --> SINGLE_GPU_TEST
    T2I_TEST --> MULTI_GPU_TEST
    T2V_1_3B_TEST --> PROMPT_EXTEND_TEST
```

**Sources:** [tests/test.sh:115-121](), [tests/test.sh:33-38](), [tests/test.sh:87-92]()

## Validation and Testing Assets

### Model Checkpoint Requirements

Each model variant requires specific checkpoint directories with consistent naming conventions:

- **T2V Models**: Use `Wan2.1-T2V-{size}` naming pattern
- **I2V Models**: Include resolution specification (`480P`, `720P`)  
- **VACE Models**: Use preview designation (`VACE-Wan2.1-1.3B-Preview`)

### Resolution and Size Specifications

The system supports various resolution configurations optimized for different use cases:

| Resolution | Aspect Ratio | Use Case | Supported Models |
|------------|-------------|----------|------------------|
| 480×832 | 9:16 Portrait | Mobile/vertical video | T2V-1.3B, T2V-14B, T2I-14B, VACE-1.3B |
| 832×480 | 16:9 Landscape | Standard video | T2V-1.3B, T2V-14B, T2I-14B, I2V-14B-480P |
| 720×1280 | 9:16 HD Portrait | High-definition mobile | I2V-14B-720P |

**Sources:** [tests/test.sh:24](), [tests/test.sh:28](), [tests/test.sh:101](), [tests/test.sh:105]()

### Distributed Processing Configuration

The test framework validates distributed processing capabilities across different GPU configurations:

- **FSDP Configuration**: `--dit_fsdp --t5_fsdp` for parameter sharding
- **Ulysses Parallelism**: `--ulysses_size` matching GPU count
- **Torchrun Integration**: Automatic process distribution management

**Sources:** [tests/test.sh:28](), [tests/test.sh:50](), [tests/test.sh:67](), [tests/test.sh:82]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.style.yapf](.style.yapf)
- [Makefile](Makefile)
- [tests/test.sh](tests/test.sh)

</details>



This page documents the development tools, testing framework, and code formatting utilities available in the Wan2.1 codebase. These tools support code quality assurance, automated testing across different model configurations, and consistent code formatting standards.

For information about the main CLI interface that these tools test, see [Command Line Interface](#3). For configuration details of the models being tested, see [Configuration System](#9.1).

## Code Formatting Tools

The codebase uses automated code formatting tools to maintain consistent code style across the project. The formatting configuration is managed through `yapf` (Yet Another Python Formatter) and `isort` for import organization.

### YAPF Configuration

The primary code formatter is configured via [.style.yapf:1-393](), which defines comprehensive formatting rules including:

- **Column limit**: 80 characters [.style.yapf:81]()
- **Indentation**: 4 spaces [.style.yapf:173]()
- **Dictionary formatting**: Each entry on separate line [.style.yapf:120]()
- **Bracket alignment**: Specific rules for closing brackets [.style.yapf:97-113]()
- **Continuation alignment**: Space-based alignment [.style.yapf:92]()

### Make-based Formatting

The formatting workflow is automated through a `Makefile` target:

```bash
make format
```

This command executes [Makefile:4-5]():
- `isort` for import sorting on `generate.py`, `gradio/`, and `wan/` directories
- `yapf` for code formatting with recursive application

**Sources**: [Makefile:1-6](), [.style.yapf:1-393]()

## Testing Framework

The testing framework provides comprehensive validation of all model variants across different GPU configurations and feature combinations.

### Test Script Architecture

```mermaid
graph TD
    subgraph "Test Script Entry"
        TESTSH["test.sh"]
        ARGS["Command Args<br/>(model_dir, gpu_count)"]
    end
    
    subgraph "Test Functions"
        T2V1_3B["t2v_1_3B()"]
        T2V14B["t2v_14B()"]
        T2I14B["t2i_14B()"]
        I2V480P["i2v_14B_480p()"]
        I2V720P["i2v_14B_720p()"]
        VACE1_3B["vace_1_3B()"]
    end
    
    subgraph "Test Scenarios"
        SINGLE_GPU["Single GPU Tests"]
        MULTI_GPU["Multi-GPU Tests"]
        PROMPT_LOCAL["Local Qwen Prompt Extension"]
        PROMPT_DASH["DashScope Prompt Extension"]
    end
    
    subgraph "Target CLI"
        GENERATE["generate.py"]
        TORCHRUN["torchrun launcher"]
    end
    
    TESTSH --> ARGS
    ARGS --> T2V1_3B
    ARGS --> T2V14B
    ARGS --> T2I14B
    ARGS --> I2V480P
    ARGS --> I2V720P
    ARGS --> VACE1_3B
    
    T2V1_3B --> SINGLE_GPU
    T2V1_3B --> MULTI_GPU
    T2V1_3B --> PROMPT_LOCAL
    T2V1_3B --> PROMPT_DASH
    
    T2V14B --> SINGLE_GPU
    T2V14B --> MULTI_GPU
    T2V14B --> PROMPT_LOCAL
    
    T2I14B --> SINGLE_GPU
    T2I14B --> MULTI_GPU
    T2I14B --> PROMPT_LOCAL
    
    I2V480P --> SINGLE_GPU
    I2V480P --> MULTI_GPU
    I2V480P --> PROMPT_LOCAL
    I2V480P --> PROMPT_DASH
    
    I2V720P --> SINGLE_GPU
    I2V720P --> MULTI_GPU
    
    VACE1_3B --> MULTI_GPU
    
    SINGLE_GPU --> GENERATE
    MULTI_GPU --> TORCHRUN
    PROMPT_LOCAL --> TORCHRUN
    PROMPT_DASH --> TORCHRUN
```

**Sources**: [tests/test.sh:1-121]()

### Model Test Configuration

The test framework validates the following model configurations:

| Model Type | Function | Checkpoint Directory | Test Scenarios |
|------------|----------|---------------------|-----------------|
| T2V 1.3B | `t2v_1_3B()` | `Wan2.1-T2V-1.3B` | Single GPU, Multi-GPU, Local Qwen, DashScope |
| T2V 14B | `t2v_14B()` | `Wan2.1-T2V-14B` | Single GPU, Multi-GPU, Local Qwen |
| T2I 14B | `t2i_14B()` | `Wan2.1-T2V-14B` | Single GPU, Multi-GPU, Local Qwen |
| I2V 14B 480P | `i2v_14B_480p()` | `Wan2.1-I2V-14B-480P` | Single GPU, Multi-GPU, Local Qwen, DashScope |
| I2V 14B 720P | `i2v_14B_720p()` | `Wan2.1-I2V-14B-720P` | Single GPU, Multi-GPU |
| VACE 1.3B | `vace_1_3B()` | `VACE-Wan2.1-1.3B-Preview` | Multi-GPU only |

### Test Execution Patterns

#### Single GPU Tests
Single GPU tests use direct Python execution [tests/test.sh:24]():
```bash
python ./generate.py --task t2v-1.3B --size 480*832 --ckpt_dir $T2V_1_3B_CKPT_DIR
```

#### Multi-GPU Tests
Multi-GPU tests use `torchrun` with distributed configuration [tests/test.sh:28]():
```bash
torchrun --nproc_per_node=$GPUS ./generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS
```

#### Prompt Extension Tests
Tests validate both local Qwen models and DashScope API integration [tests/test.sh:31]():
```bash
torchrun --nproc_per_node=$GPUS ./generate.py --task t2v-1.3B --ckpt_dir $T2V_1_3B_CKPT_DIR --size 832*480 --dit_fsdp --t5_fsdp --ulysses_size $GPUS --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct" --prompt_extend_target_lang "en"
```

**Sources**: [tests/test.sh:19-121]()

## Development Workflow

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Initialization"
        SCRIPT_START["test.sh execution"]
        ARGS_VALIDATE["Validate arguments<br/>(model_dir, gpu_count)"]
        REPO_SETUP["Set REPO_ROOT<br/>cd to repository"]
    end
    
    subgraph "Environment Setup"
        MODEL_DIR["MODEL_DIR resolution"]
        PY_FILE["PY_FILE=./generate.py"]
        GPU_COUNT["GPUS parameter"]
    end
    
    subgraph "Test Execution Sequence"
        T2I_EXEC["t2i_14B execution"]
        T2V1_3B_EXEC["t2v_1_3B execution"]
        T2V14B_EXEC["t2v_14B execution"]
        I2V480P_EXEC["i2v_14B_480p execution"]
        I2V720P_EXEC["i2v_14B_720p execution"]
        VACE_EXEC["vace_1_3B execution"]
    end
    
    subgraph "Test Scenarios per Model"
        SINGLE_TEST["Single GPU test"]
        MULTI_TEST["Multi-GPU test"]
        LOCAL_QWEN["Local Qwen test"]
        DASH_TEST["DashScope test<br/>(if DASH_API_KEY set)"]
    end
    
    SCRIPT_START --> ARGS_VALIDATE
    ARGS_VALIDATE --> REPO_SETUP
    REPO_SETUP --> MODEL_DIR
    MODEL_DIR --> PY_FILE
    PY_FILE --> GPU_COUNT
    
    GPU_COUNT --> T2I_EXEC
    T2I_EXEC --> T2V1_3B_EXEC
    T2V1_3B_EXEC --> T2V14B_EXEC
    T2V14B_EXEC --> I2V480P_EXEC
    I2V480P_EXEC --> I2V720P_EXEC
    I2V720P_EXEC --> VACE_EXEC
    
    T2V1_3B_EXEC --> SINGLE_TEST
    T2V1_3B_EXEC --> MULTI_TEST
    T2V1_3B_EXEC --> LOCAL_QWEN
    T2V1_3B_EXEC --> DASH_TEST
```

### Test Parameter Configuration

The test framework uses consistent parameter patterns across models:

- **Size configurations**: `480*832`, `832*480`, `720*1280` [tests/test.sh:24,28,101]()
- **Distributed flags**: `--dit_fsdp`, `--t5_fsdp`, `--ulysses_size` [tests/test.sh:28]()
- **Prompt extension models**: `Qwen/Qwen2.5-3B-Instruct`, `Qwen/Qwen2.5-VL-3B-Instruct` [tests/test.sh:31,85]()
- **Environment variables**: `DASH_API_KEY` for DashScope tests [tests/test.sh:33]()

### Checkpoint Directory Structure

The test framework expects model checkpoints in a standardized directory structure:

```
$MODEL_DIR/
├── Wan2.1-T2V-1.3B/
├── Wan2.1-T2V-14B/
├── Wan2.1-I2V-14B-480P/
├── Wan2.1-I2V-14B-720P/
└── VACE-Wan2.1-1.3B-Preview/
```

**Sources**: [tests/test.sh:4-121]()

## Usage Instructions

### Running Tests

Execute the test suite with:
```bash
./tests/test.sh <model_directory> <gpu_count>
```

Where:
- `<model_directory>`: Path to directory containing model checkpoints
- `<gpu_count>`: Number of GPUs to use for multi-GPU tests

### Running Code Formatting

Format the codebase with:
```bash
make format
```

This applies consistent formatting to all Python files in the project using the configured YAPF and isort settings.

**Sources**: [tests/test.sh:8-9](), [Makefile:3-5]()