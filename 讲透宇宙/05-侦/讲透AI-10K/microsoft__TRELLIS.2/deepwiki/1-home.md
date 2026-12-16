<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the TRELLIS.2 codebase, a 4B parameter 3D generative model designed for high-fidelity image-to-3D generation. This document covers the system's purpose, key features, core components, and high-level architecture. For installation instructions, see [Installation](#2.1). For usage guides, see [Image-to-3D Application](#2.3) and [Texturing Application](#2.4). For details on the O-Voxel representation, see [O-Voxel Representation](#3.1).

## What is TRELLIS.2?

TRELLIS.2 is a state-of-the-art large 3D generative model that transforms 2D images into high-fidelity 3D assets with full PBR (Physically Based Rendering) materials. The system is built around a novel **O-Voxel** representation—a field-free sparse voxel structure that enables reconstruction of arbitrary 3D topologies including open surfaces, non-manifold geometry, and internal structures. The model contains 4 billion parameters and can generate assets at resolutions ranging from 512³ to 1536³ voxels.

The system is accessible through two primary interfaces:
- **`app.py`**: Gradio web application for complete image-to-3D generation workflow
- **`app_texturing.py`**: Gradio web application for shape-conditioned PBR texture generation

Sources: [README.md:1-24]()

## Key Features

| Feature | Description | Performance |
|---------|-------------|-------------|
| **High Resolution** | Generates textured assets at 512³, 1024³, or 1536³ resolution using Sparse 3D VAE with 16× spatial downsampling | 512³ in ~3s on H100 GPU |
| **Arbitrary Topology** | Handles open surfaces, non-manifold geometry, and internal structures via O-Voxel representation | No lossy conversion |
| **PBR Materials** | Models base color, roughness, metallic, and opacity channels | Full photorealistic rendering support |
| **Fast Conversion** | Bidirectional mesh ↔ O-Voxel conversion | <10s CPU / <100ms GPU |
| **Compact Latents** | 4B parameter DiT model with compact latent space | Efficient memory usage |

Sources: [README.md:18-44]()

## System Architecture

The following diagram shows the high-level architecture with actual code entities and file paths:

```mermaid
graph TB
    subgraph "User Interfaces"
        APP["app.py<br/>Image-to-3D Web Demo"]
        APP_TEX["app_texturing.py<br/>Texturing Web Demo"]
        EXAMPLE["example.py<br/>Minimal Script"]
    end
    
    subgraph "Core Pipelines"
        IMG2_3D["Trellis2ImageTo3DPipeline<br/>trellis2.pipelines"]
        TEX_PIPE["Trellis2TexturingPipeline<br/>trellis2.pipelines"]
    end
    
    subgraph "Model Components"
        VAE["Sparse 3D VAE<br/>16× downsampling"]
        DIT["DiT Model<br/>4B parameters"]
        LATENT["Compact Latent Space<br/>512³ to 1536³"]
    end
    
    subgraph "O-Voxel System"
        OVOX_REP["O-Voxel Representation<br/>Field-free sparse voxels"]
        OVOX_PKG["o_voxel package<br/>Conversion utilities"]
        TO_GLB["o_voxel.postprocess.to_glb()<br/>Export function"]
    end
    
    subgraph "High-Performance Backends"
        FLEX["FlexGEMM<br/>Sparse convolution<br/>Triton-based"]
        CUMESH["CuMesh<br/>Mesh utilities<br/>CUDA-accelerated"]
        FLASH["flash-attn<br/>Attention backend"]
    end
    
    subgraph "Rendering"
        ENVMAP["EnvMap<br/>trellis2.renderers"]
        RENDER["render_utils<br/>trellis2.utils"]
        NVDIFF["nvdiffrast<br/>3D rendering"]
        NVDIFFREC["nvdiffrec<br/>Split-sum PBR"]
    end
    
    subgraph "Assets"
        HDRI["HDRI Environments<br/>assets/hdri/*.exr"]
        EXAMPLES["Example Images<br/>assets/example_image/*.webp"]
        UI_ASSETS["UI Assets<br/>assets/*.png"]
    end
    
    APP --> IMG2_3D
    APP_TEX --> TEX_PIPE
    EXAMPLE --> IMG2_3D
    
    IMG2_3D --> DIT
    TEX_PIPE --> DIT
    DIT --> VAE
    VAE --> LATENT
    LATENT --> OVOX_REP
    
    OVOX_REP --> OVOX_PKG
    OVOX_PKG --> TO_GLB
    
    DIT --> FLEX
    DIT --> FLASH
    OVOX_PKG --> CUMESH
    
    IMG2_3D --> RENDER
    RENDER --> ENVMAP
    RENDER --> NVDIFF
    NVDIFF --> NVDIFFREC
    
    APP --> HDRI
    APP --> UI_ASSETS
    EXAMPLE --> HDRI
```

**System Architecture with Code Entities**

This diagram maps high-level system concepts to actual code entities in the repository. The architecture is layered:
1. **User Interfaces**: Three entry points ([app.py:1-end](), [app_texturing.py:1-end](), [example.py:1-end]())
2. **Core Pipelines**: `Trellis2ImageTo3DPipeline` and `Trellis2TexturingPipeline` classes
3. **Model Components**: DiT and VAE models that generate latent representations
4. **O-Voxel System**: Core representation with conversion utilities
5. **High-Performance Backends**: Custom CUDA/Triton packages for acceleration
6. **Rendering**: PBR rendering pipeline using NVIDIA libraries

Sources: [README.md:1-199]()

## Core Components

### Pipeline Classes

TRELLIS.2 exposes two primary pipeline classes for end-users:

| Pipeline Class | Purpose | Key Method | Output |
|----------------|---------|------------|--------|
| `Trellis2ImageTo3DPipeline` | Image-to-3D generation | `.run(image)` | O-Voxel mesh with PBR attributes |
| `Trellis2TexturingPipeline` | Shape-conditioned texturing | `.run(mesh, image)` | Textured O-Voxel mesh |

Both pipelines are loaded via `.from_pretrained("microsoft/TRELLIS.2-4B")` and expose their core functionality through a `.run()` method. The output is an O-Voxel mesh object that can be rendered, exported to GLB, or further processed.

Sources: [README.md:119-167](), [README.md:185-187]()

### Custom Packages

```mermaid
graph LR
    subgraph "o-voxel Package"
        OVOX_CONVERT["Mesh ↔ O-Voxel<br/>Bidirectional conversion"]
        OVOX_POST["o_voxel.postprocess<br/>Export utilities"]
        OVOX_TO_GLB["to_glb()<br/>GLB export with<br/>decimation/remesh/UV"]
    end
    
    subgraph "FlexGEMM Package"
        FLEX_CONV["Sparse Convolution<br/>Triton kernels"]
        FLEX_OPS["Voxel Operations<br/>Efficient processing"]
    end
    
    subgraph "CuMesh Package"
        CUMESH_REMESH["Remeshing<br/>CUDA-accelerated"]
        CUMESH_DECIM["Decimation<br/>Polygon reduction"]
        CUMESH_UV["UV Unwrapping<br/>Texture coordinates"]
    end
    
    OVOX_CONVERT --> OVOX_POST
    OVOX_POST --> OVOX_TO_GLB
    OVOX_TO_GLB --> CUMESH_REMESH
    OVOX_TO_GLB --> CUMESH_DECIM
    OVOX_TO_GLB --> CUMESH_UV
    
    FLEX_CONV --> FLEX_OPS
```

**Custom High-Performance Packages**

The three custom packages form the performance foundation of TRELLIS.2:

- **o-voxel**: Handles the core O-Voxel representation and mesh conversion logic. The `o_voxel.postprocess.to_glb()` function ([README.md:152-167]()) is the primary export interface, supporting parameters like `decimation_target`, `texture_size`, `remesh`, and `remesh_band`.

- **FlexGEMM**: Implements sparse convolution operations using Triton for efficient voxel processing. This is critical for the model's inference performance.

- **CuMesh**: Provides CUDA-accelerated mesh utilities used during post-processing. Called by `to_glb()` for remeshing, decimation, and UV unwrapping operations.

Sources: [README.md:189-199](), [README.md:152-167]()

## Three-Stage Generation Process

The `Trellis2ImageTo3DPipeline.run()` method operates in three sequential stages, each generating progressively detailed representations:

```mermaid
flowchart LR
    INPUT["Input Image<br/>PIL.Image"]
    
    STAGE1["Stage 1:<br/>Sparse Structure<br/>ss_sampling_steps"]
    STAGE2["Stage 2:<br/>Shape Latents<br/>shape_slat_sampling_steps"]
    STAGE3["Stage 3:<br/>Texture Latents<br/>tex_slat_sampling_steps"]
    
    OUTPUT["O-Voxel Mesh<br/>mesh.vertices<br/>mesh.faces<br/>mesh.attrs<br/>mesh.coords"]
    
    INPUT --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> OUTPUT
```

**Generation Pipeline Stages**

Each stage is independently configurable with sampling steps and guidance parameters. The output is an O-Voxel mesh object containing:
- `mesh.vertices`: 3D vertex positions
- `mesh.faces`: Triangle face indices
- `mesh.attrs`: PBR attribute volume (base color, roughness, metallic, opacity)
- `mesh.coords`: Voxel coordinates
- `mesh.layout`: Attribute channel layout
- `mesh.voxel_size`: Voxel size in world space

This mesh object can be simplified with `mesh.simplify(max_faces)` before rendering or export.

Sources: [README.md:119-150]()

## Applications

### Image-to-3D Generation (app.py)

The primary application provides a complete workflow from image upload to GLB download:

1. **Image Upload & Preprocessing**: User uploads image, system applies preprocessing via `pipeline.preprocess_image()`
2. **Three-Stage Generation**: Configurable parameters for each generation stage
3. **Interactive Preview**: 48 pre-rendered views (8 angles × 6 rendering modes) for zero-latency interaction
4. **GLB Export**: Calls `o_voxel.postprocess.to_glb()` with user-specified decimation, texture size, and remeshing parameters

Sources: [README.md:176-183]()

### Texturing Application (app_texturing.py)

The texturing application generates PBR materials for existing 3D shapes:

1. **Mesh Upload**: Supports `.ply`, `.obj`, `.glb`, `.gltf` formats via `trimesh.load()`
2. **Image Conditioning**: Uses image prompt to guide texture generation
3. **PBR Texture Generation**: `Trellis2TexturingPipeline` generates base color, roughness, metallic, and opacity maps
4. **GLB Export**: Outputs textured mesh in GLB format with WebP-compressed textures

Sources: [README.md:185-187]()

## Model and Weights

The pretrained model weights are hosted on Hugging Face:

| Model | Parameters | Resolution Range | Identifier |
|-------|------------|------------------|------------|
| TRELLIS.2-4B | 4 Billion | 512³ - 1536³ | `microsoft/TRELLIS.2-4B` |

The model is loaded with:
```python
from trellis2.pipelines import Trellis2ImageTo3DPipeline
pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")
pipeline.cuda()
```

Sources: [README.md:102-108](), [README.md:139-140]()

## Performance Characteristics

Generation time scales with output resolution:

| Resolution | Total Time | Breakdown (Shape + Material) | GPU Requirement |
|------------|-----------|------------------------------|-----------------|
| 512³ | ~3s | 2s + 1s | NVIDIA H100 |
| 1024³ | ~17s | 10s + 7s | NVIDIA H100 |
| 1536³ | ~60s | 35s + 25s | NVIDIA H100 |

Conversion operations are significantly faster:
- **Mesh → O-Voxel**: <10s on single CPU core
- **O-Voxel → Mesh**: <100ms on CUDA GPU

Minimum hardware requirements:
- **GPU**: 24GB VRAM (tested on NVIDIA A100, H100)
- **CUDA Toolkit**: 12.4 recommended
- **Operating System**: Linux only (currently tested)

Sources: [README.md:20-44](), [README.md:56-64]()

## Quick Start

To generate a 3D asset from an image, run:

```python
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import cv2
from PIL import Image
import torch
from trellis2.pipelines import Trellis2ImageTo3DPipeline
from trellis2.renderers import EnvMap
import o_voxel

# Load pipeline
pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")
pipeline.cuda()

# Generate 3D mesh
image = Image.open("assets/example_image/T.png")
mesh = pipeline.run(image)[0]

# Export to GLB
glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,
    coords=mesh.coords,
    attr_layout=mesh.layout,
    voxel_size=mesh.voxel_size,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=1000000,
    texture_size=4096
)
glb.export("output.glb")
```

For detailed installation instructions, see [Installation](#2.1). For web interface usage, see [Image-to-3D Application](#2.3).

Sources: [README.md:115-168]()

## Repository Structure

```mermaid
graph TB
    ROOT["TRELLIS.2/<br/>Repository Root"]
    
    APPS["Applications"]
    APP1["app.py"]
    APP2["app_texturing.py"]
    EXAMPLE["example.py"]
    
    ASSETS["Assets"]
    HDRI["assets/hdri/<br/>8 environment maps"]
    EX_IMG["assets/example_image/<br/>18 demo images"]
    UI["assets/<br/>UI elements"]
    
    CONFIG["Configuration"]
    SETUP["setup.sh"]
    GIT["Git Files"]
    
    EXTERNAL["External Dependencies"]
    EIGEN["eigen/<br/>submodule"]
    
    ROOT --> APPS
    ROOT --> ASSETS
    ROOT --> CONFIG
    ROOT --> EXTERNAL
    
    APPS --> APP1
    APPS --> APP2
    APPS --> EXAMPLE
    
    ASSETS --> HDRI
    ASSETS --> EX_IMG
    ASSETS --> UI
    
    CONFIG --> SETUP
    CONFIG --> GIT
    
    EXTERNAL --> EIGEN
```

**Repository Organization**

The repository follows a flat structure with clear separation between applications, assets, and configuration. The `setup.sh` script ([README.md:84-100]()) handles installation of all custom packages and dependencies. The `eigen/` submodule provides linear algebra functionality used by some packages.

Sources: [README.md:67-100]()

## License and Dependencies

TRELLIS.2 is released under the **MIT License**. However, certain dependencies have their own licensing terms:

- **nvdiffrast**: Rendering library with separate license
- **nvdiffrec**: PBR renderer with separate license

Always review dependency licenses when deploying TRELLIS.2 in production environments.

Sources: [README.md:201-210]()

## Next Steps

- **Installation**: See [Installation](#2.1) for detailed setup instructions
- **Usage**: See [Quick Start Guide](#2.2) for your first 3D generation
- **Web Interface**: See [Image-to-3D Application](#2.3) for the Gradio demo
- **O-Voxel Details**: See [O-Voxel Representation](#3.1) for technical details on the core representation
- **API Reference**: See [Trellis2ImageTo3DPipeline](#6.1) for complete API documentation

---

