<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 1 Overview · fetched 2026-11-19 -->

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

