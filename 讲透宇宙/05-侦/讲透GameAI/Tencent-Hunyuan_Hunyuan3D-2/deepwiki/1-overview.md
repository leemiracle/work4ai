<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_ja_jp.md
- README_zh_cn.md
- assets/images/teaser_wo_logo.jpg
- assets/report/Tencent_Hunyuan3D_2_0.pdf
- hy3dgen/texgen/differentiable_renderer/setup.py

</details>



This document provides a comprehensive overview of Hunyuan3D 2.0, an advanced large-scale 3D synthesis system for generating high-resolution textured 3D assets. It covers the system architecture, core components, user interfaces, and key features.

For detailed installation instructions and system requirements, see [Getting Started](#2). For in-depth technical documentation of the neural network architectures, see [Model Architecture](#5). For specific usage examples and tutorials, see [Examples and Tutorials](#7).

## What is Hunyuan3D 2.0

Hunyuan3D 2.0 is a production-ready 3D content generation platform that transforms images and text prompts into high-quality textured 3D models. The system employs a two-stage pipeline architecture that decouples shape generation from texture synthesis, providing flexibility for both automated generation and manual mesh texturing workflows.

The system consists of two foundation components:
- **Hunyuan3D-DiT**: A large-scale shape generation model built on a scalable flow-based diffusion transformer
- **Hunyuan3D-Paint**: A large-scale texture synthesis model that produces high-resolution texture maps

Sources: [README.md:69-83]()

## System Architecture

### Two-Stage Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["Image Input"]
        TXT["Text Input"] 
        MV["Multi-view Input"]
        BG["BackgroundRemover"]
    end
    
    subgraph "Stage 1: Shape Generation"
        CLIP["CLIPImageEncoder"]
        DINO["DinoImageEncoder"]
        FLOW["Hunyuan3DDiTFlowMatchingPipeline"]
        VAE["ShapeVAE"]
        MARCH["Marching Cubes"]
    end
    
    subgraph "Stage 2: Texture Generation"  
        RENDER["MeshRender"]
        PAINT["Hunyuan3DPaintPipeline"]
        UNET["UNet2p5DConditionModel"]
        DELIGHT["Light_Shadow_Remover"]
    end
    
    subgraph "Output"
        MESH["3D Mesh (.glb/.obj)"]
        TEXMESH["Textured 3D Asset"]
    end
    
    IMG --> BG
    TXT --> BG
    MV --> BG
    
    BG --> CLIP
    BG --> DINO
    CLIP --> FLOW
    DINO --> FLOW
    
    FLOW --> VAE
    VAE --> MARCH
    MARCH --> MESH
    
    MESH --> RENDER
    IMG --> PAINT
    RENDER --> PAINT
    PAINT --> UNET
    UNET --> DELIGHT
    DELIGHT --> TEXMESH
```

The architecture separates shape and texture generation, allowing users to generate meshes independently or apply textures to existing meshes. This design provides maximum flexibility for different 3D content creation workflows.

Sources: [README.md:93-97](), [README.md:182-213]()

### Core Pipeline Components

```mermaid
graph LR
    subgraph "hy3dgen.shapegen"
        DITPIPE["Hunyuan3DDiTFlowMatchingPipeline"]
        SHAPEVAE["ShapeVAE"]
        SCHEDULER["FlowMatchEulerDiscreteScheduler"]
        CONDITIONING["Image Conditioning Models"]
    end
    
    subgraph "hy3dgen.texgen"
        PAINTPIPE["Hunyuan3DPaintPipeline"]
        UNET2D5["UNet2p5DConditionModel"]
        MESHRENDER["MeshRender"]
        DELIGHTER["Light_Shadow_Remover"]
    end
    
    subgraph "Processing Infrastructure"
        RASTERIZER["custom_rasterizer"]
        DIFFRENDER["differentiable_renderer"]
        MESHPROC["Mesh Processing Tools"]
    end
    
    DITPIPE --> SHAPEVAE
    SCHEDULER --> DITPIPE
    CONDITIONING --> DITPIPE
    
    PAINTPIPE --> UNET2D5
    MESHRENDER --> PAINTPIPE
    DELIGHTER --> PAINTPIPE
    
    RASTERIZER --> MESHRENDER
    DIFFRENDER --> MESHRENDER
    MESHPROC --> SHAPEVAE
```

This diagram shows the key code entities that implement the two-stage pipeline. The `Hunyuan3DDiTFlowMatchingPipeline` handles shape generation while `Hunyuan3DPaintPipeline` manages texture synthesis.

Sources: [README.md:187-192](), [README.md:197-209](), [hy3dgen/texgen/differentiable_renderer/setup.py:1-62]()

## User Interface Ecosystem

Hunyuan3D 2.0 provides multiple interfaces to accommodate different user workflows and technical expertise levels:

| Interface | File | Description | Target Users |
|-----------|------|-------------|--------------|
| Python API | `hy3dgen.shapegen`, `hy3dgen.texgen` | Direct pipeline access | Developers, Researchers |
| Web Interface | `gradio_app.py` | Browser-based GUI | General Users |
| REST API | `api_server.py` | HTTP endpoints | Integration, Services |
| Blender Plugin | `blender_addon.py` | 3D modeling workflow | 3D Artists |
| Official Website | Hunyuan3D Studio | Cloud-hosted service | End Users |

### Interface Architecture

```mermaid
graph TB
    subgraph "Development Interfaces"
        PYTHON["Python API"]
        EXAMPLES["examples/*.py"]
        MINIMAL["minimal_demo.py"]
    end
    
    subgraph "User Interfaces"
        GRADIO["gradio_app.py"]
        WEBUI["Web Interface"]
        VIEWER["3D Model Viewer"]
    end
    
    subgraph "Integration Interfaces"
        APISERVER["api_server.py"]
        ENDPOINTS["REST Endpoints<br/>/generate, /send, /status"]
        BLENDER["blender_addon.py"]
    end
    
    subgraph "Core Pipelines"
        CORE["Hunyuan3D Core<br/>Pipelines"]
    end
    
    PYTHON --> CORE
    EXAMPLES --> PYTHON
    MINIMAL --> PYTHON
    
    GRADIO --> APISERVER
    WEBUI --> GRADIO
    VIEWER --> WEBUI
    
    APISERVER --> CORE
    ENDPOINTS --> APISERVER
    BLENDER --> APISERVER
```

All interfaces ultimately route through the core pipeline components, ensuring consistent behavior across different access methods.

Sources: [README.md:157-271]()

## Model Variants and Capabilities

Hunyuan3D 2.0 offers multiple model variants optimized for different hardware configurations and performance requirements:

### Model Series

| Series | Model | Parameters | VRAM Requirement | Purpose |
|--------|-------|------------|------------------|---------|
| **Hunyuan3D-2** | `hunyuan3d-dit-v2-0` | 1.1B | 6GB (shape only) | Full-featured shape generation |
| | `hunyuan3d-paint-v2-0` | 1.3B | +10GB (texture) | High-quality texture synthesis |
| **Hunyuan3D-2mini** | `hunyuan3d-dit-v2-mini` | 0.6B | 3GB | Lightweight shape generation |
| **Hunyuan3D-2mv** | `hunyuan3d-dit-v2-mv` | 1.1B | 6GB | Multi-view input support |
| **Turbo Variants** | `*-turbo` | Same as base | Same as base | Step distillation for speed |
| **Fast Variants** | `*-fast` | Same as base | Same as base | Guidance distillation |

### Performance Optimizations

```mermaid
graph LR
    subgraph "Speed Optimizations"
        TURBO["Turbo Models<br/>Step Distillation"]
        FAST["Fast Models<br/>Guidance Distillation"] 
        FLASHVDM["FlashVDM<br/>Acceleration"]
    end
    
    subgraph "Memory Optimizations"
        MINI["Mini Models<br/>0.6B Parameters"]
        LOWVRAM["--low_vram_mode"]
        OFFLOAD["Model Offloading"]
    end
    
    subgraph "Input Modalities"
        SINGLE["Single Image"]
        MULTIVIEW["Multi-view Images"]
        TEXT["Text Prompts"]
    end
    
    TURBO --> SINGLE
    FAST --> SINGLE
    FLASHVDM --> TURBO
    
    MINI --> LOWVRAM
    LOWVRAM --> OFFLOAD
    
    SINGLE --> TEXT
    MULTIVIEW --> SINGLE
```

The system provides multiple optimization strategies to balance quality, speed, and memory usage based on deployment requirements.

Sources: [README.md:125-154]()

## Key Features

### Multi-Modal Input Support
- **Single Image to 3D**: Generate meshes from reference images
- **Text to 3D**: Create models from natural language descriptions  
- **Multi-view to 3D**: Enhanced quality from multiple viewpoints
- **Mesh Texturing**: Apply textures to existing 3D models

### Production-Ready Tools
- **Background Removal**: Automatic image preprocessing
- **Mesh Processing**: Simplification, cleanup, and optimization
- **Texture Enhancement**: High-definition texture generation
- **Format Support**: Export to `.glb`, `.obj`, and other standard formats

### Scalable Deployment
- **Local Installation**: Run on personal hardware
- **Cloud Integration**: Official hosted service
- **API Access**: RESTful endpoints for integration
- **Batch Processing**: Handle multiple requests efficiently

Sources: [README.md:37-58](), [README.md:275-280]()

## Performance Benchmarks

Hunyuan3D 2.0 achieves state-of-the-art results across multiple evaluation metrics:

| Metric | Hunyuan3D 2.0 | Best Competitor | Improvement |
|--------|---------------|-----------------|-------------|
| CMMD ↓ | **3.193** | 3.218 | 0.8% |
| FID_CLIP ↓ | **49.165** | 49.744 | 1.2% |
| FID ↓ | **282.429** | 294.628 | 4.1% |
| CLIP-score ↑ | **0.809** | 0.806 | 0.4% |

The system consistently outperforms both open-source and closed-source alternatives in geometry details, condition alignment, and texture quality.

Sources: [README.md:105-116]()

---

