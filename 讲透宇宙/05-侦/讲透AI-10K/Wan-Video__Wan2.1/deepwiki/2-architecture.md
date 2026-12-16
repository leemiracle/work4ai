<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 2 Architecture · fetched 2026-11-19 -->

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

