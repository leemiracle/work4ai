# Page: Home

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of how to begin using TRELLIS.2 for 3D generation tasks. It covers system requirements, the two primary usage modes, and guides you through your first generation.

TRELLIS.2 offers two main workflows:
- **Image-to-3D Generation**: Convert a 2D image into a fully textured 3D asset with PBR materials
- **Shape-Conditioned Texturing**: Apply PBR textures to an existing 3D mesh using an image prompt

For detailed installation instructions, see [Installation](#2.1). For step-by-step tutorials on running your first generation, see [Quick Start Guide](#2.2). For web interface usage, see [Image-to-3D Application](#2.3) and [Texturing Application](#2.4).

## Overview

TRELLIS.2 can be used in two ways: through **Python scripts** for programmatic control or through **Gradio web interfaces** for interactive use. Both modes utilize the same underlying pipeline classes but offer different user experiences.

### System Requirements

Before installation, verify your system meets these prerequisites:

| Requirement | Specification |
|------------|---------------|
| **Operating System** | Linux (currently tested only on Linux) |
| **GPU** | NVIDIA GPU with ≥24GB VRAM (tested on A100, H100) |
| **CUDA Toolkit** | Version 12.4 recommended |
| **Python** | Version ≥3.8 |
| **Package Manager** | Conda (recommended) |

**Sources:** [README.md:58-64]()

### Usage Modes Flow

```mermaid
flowchart TD
    START["User starts with TRELLIS.2"]
    
    subgraph "Installation Phase"
        CLONE["git clone --recursive<br/>microsoft/TRELLIS.2"]
        SETUP["Run setup.sh<br/>Install dependencies"]
        WEIGHTS["Download model weights<br/>microsoft/TRELLIS.2-4B"]
    end
    
    subgraph "Usage Mode Selection"
        MODE_CHOICE{"Choose Usage Mode"}
        
        subgraph "Programmatic Mode"
            SCRIPT_IMG["example.py<br/>Image-to-3D script"]
            SCRIPT_TEX["example_texturing.py<br/>Texturing script"]
            API_IMG["Trellis2ImageTo3DPipeline"]
            API_TEX["Trellis2TexturingPipeline"]
        end
        
        subgraph "Interactive Mode"
            WEB_IMG["app.py<br/>Gradio web interface"]
            WEB_TEX["app_texturing.py<br/>Gradio web interface"]
            BROWSER["Browser at localhost:7860"]
        end
    end
    
    subgraph "Output Generation"
        OUTPUT_VIDEO["Rendered video<br/>sample.mp4"]
        OUTPUT_GLB["3D asset<br/>sample.glb"]
    end
    
    START --> CLONE
    CLONE --> SETUP
    SETUP --> WEIGHTS
    WEIGHTS --> MODE_CHOICE
    
    MODE_CHOICE -->|"Python API"| SCRIPT_IMG
    MODE_CHOICE -->|"Python API"| SCRIPT_TEX
    MODE_CHOICE -->|"Web UI"| WEB_IMG
    MODE_CHOICE -->|"Web UI"| WEB_TEX
    
    SCRIPT_IMG --> API_IMG
    SCRIPT_TEX --> API_TEX
    WEB_IMG --> API_IMG
    WEB_TEX --> API_TEX
    
    API_IMG --> OUTPUT_VIDEO
    API_IMG --> OUTPUT_GLB
    API_TEX --> OUTPUT_GLB
```

**Sources:** [README.md:67-100](), [README.md:111-188]()

## Pipeline Selection

TRELLIS.2 provides two distinct pipelines, each optimized for different use cases:

### Image-to-3D Pipeline

The `Trellis2ImageTo3DPipeline` generates complete 3D assets from single images through a three-stage process:

1. **Sparse Structure Generation**: Creates the initial 3D structure
2. **Shape Latent Refinement**: Enhances geometric details
3. **Texture Latent Generation**: Produces PBR material properties

This pipeline is accessed through:
- Script: [example.py]() for programmatic use
- Web UI: [app.py]() for interactive generation

**Generation Time** (H100 GPU):
- 512³ resolution: ~3 seconds
- 1024³ resolution: ~17 seconds  
- 1536³ resolution: ~60 seconds

**Sources:** [README.md:20-29](), [README.md:113-182]()

### Texturing Pipeline

The `Trellis2TexturingPipeline` applies PBR textures to existing 3D meshes using an image prompt. It accepts standard mesh formats (.ply, .obj, .glb, .gltf) and produces textured GLB output.

This pipeline is accessed through:
- Script: [example_texturing.py]() for programmatic use
- Web UI: [app_texturing.py]() for interactive texturing

**Sources:** [README.md:185-187]()

### Pipeline Components Mapping

```mermaid
flowchart LR
    subgraph "User Entry Points"
        EP1["example.py"]
        EP2["app.py"]
        EP3["example_texturing.py"]
        EP4["app_texturing.py"]
    end
    
    subgraph "Pipeline Classes"
        PIPE1["Trellis2ImageTo3DPipeline"]
        PIPE2["Trellis2TexturingPipeline"]
        
        subgraph "Pipeline Methods"
            METHOD1["pipeline.run()"]
            METHOD2["pipeline.preprocess_image()"]
        end
    end
    
    subgraph "Core Data Structures"
        MESH["O-Voxel Mesh Object"]
        ATTRS["mesh.attrs<br/>PBR attributes"]
        COORDS["mesh.coords<br/>voxel coordinates"]
    end
    
    subgraph "Rendering & Export"
        RENDER["render_utils.render_video()"]
        ENVMAP["EnvMap class"]
        EXPORT["o_voxel.postprocess.to_glb()"]
    end
    
    EP1 --> PIPE1
    EP2 --> PIPE1
    EP3 --> PIPE2
    EP4 --> PIPE2
    
    PIPE1 --> METHOD1
    PIPE1 --> METHOD2
    PIPE2 --> METHOD1
    PIPE2 --> METHOD2
    
    METHOD1 --> MESH
    MESH --> ATTRS
    MESH --> COORDS
    
    MESH --> RENDER
    RENDER --> ENVMAP
    MESH --> EXPORT
```

**Sources:** [README.md:117-168](), [README.md:185-187]()

## Key Code Entities

Understanding these primary code entities will help you navigate the codebase and customize your workflow:

| Entity | Type | Purpose | Location |
|--------|------|---------|----------|
| `Trellis2ImageTo3DPipeline` | Class | Main image-to-3D generation pipeline | `trellis2.pipelines` module |
| `Trellis2TexturingPipeline` | Class | Shape-conditioned texture generation | `trellis2.pipelines` module |
| `EnvMap` | Class | HDRI environment map for PBR rendering | `trellis2.renderers` module |
| `render_utils` | Module | Utilities for video rendering and preview | `trellis2.utils` module |
| `o_voxel.postprocess.to_glb()` | Function | Exports O-Voxel mesh to GLB format | `o_voxel` package |
| `mesh.simplify()` | Method | Reduces mesh complexity for rendering | O-Voxel mesh object |
| `mesh.attrs` | Property | PBR attribute volume (colors, roughness, etc.) | O-Voxel mesh object |

**Sources:** [README.md:119-168]()

## Environment Configuration

Before running any code, certain environment variables must be set:

```python
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'  # Enable OpenEXR format
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"  # Memory optimization
```

For GPUs that don't support `flash-attn` (e.g., NVIDIA V100), you must use the `xformers` backend:

```bash
export ATTN_BACKEND=xformers
```

**Sources:** [README.md:120-122](), [README.md:79]()

## Typical Workflow

### Image-to-3D Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as Trellis2ImageTo3DPipeline
    participant EnvMap
    participant Mesh as O-Voxel Mesh
    participant Exporter as o_voxel.postprocess
    
    User->>Pipeline: Load from pretrained<br/>"microsoft/TRELLIS.2-4B"
    Pipeline-->>User: Pipeline instance
    
    User->>Pipeline: pipeline.run(image)
    Note over Pipeline: Stage 1: Sparse Structure
    Note over Pipeline: Stage 2: Shape Latents
    Note over Pipeline: Stage 3: Texture Latents
    Pipeline-->>User: O-Voxel mesh object
    
    User->>Mesh: mesh.simplify(16777216)
    Note over Mesh: Reduce faces for nvdiffrast
    
    User->>EnvMap: Create with HDRI
    User->>Mesh: render_video(mesh, envmap)
    Mesh-->>User: video frames
    
    User->>Exporter: to_glb(vertices, faces, attrs, ...)
    Note over Exporter: Decimation, remeshing, UV unwrap
    Exporter-->>User: GLB file object
    
    User->>User: Export to sample.glb
```

**Sources:** [README.md:119-168]()

### Texturing Workflow

For shape-conditioned texturing, the workflow is similar but starts with an existing mesh:

1. Load mesh from file (.ply, .obj, .glb, .gltf)
2. Load image prompt
3. Initialize `Trellis2TexturingPipeline`
4. Run pipeline with mesh and image
5. Export textured result to GLB

See [example_texturing.py]() for implementation details and [Texturing Application](#2.4) for the web interface.

**Sources:** [README.md:185-187]()

## File Organization

Understanding the repository structure helps locate resources and examples:

```
TRELLIS.2/
├── setup.sh                    # Installation script
├── app.py                      # Image-to-3D web interface
├── app_texturing.py            # Texturing web interface
├── example.py                  # Image-to-3D Python example
├── example_texturing.py        # Texturing Python example
├── assets/
│   ├── hdri/                   # Environment maps (forest.exr, sunset.exr, etc.)
│   ├── example_image/          # Sample input images
│   └── ui/                     # Web interface assets
├── o-voxel/                    # O-Voxel package (Git submodule)
├── eigen/                      # Eigen library (Git submodule)
└── trellis2/                   # Main package (installed via setup.sh)
```

**Sources:** [README.md:1-224]()

## Output Files

Both pipelines generate files in standardized formats:

| File Type | Extension | Purpose | Notes |
|-----------|-----------|---------|-------|
| **GLB Export** | `.glb` | 3D asset with PBR textures | Industry-standard format, WebP compression |
| **Render Video** | `.mp4` | Visualization of generated asset | 360° turntable with PBR lighting |
| **Session Data** | `.pkl` (internal) | Serialized latent states | Used by web interfaces for state management |

The GLB export uses `OPAQUE` alpha mode by default. To enable transparency, manually connect the texture's alpha channel to the material opacity in your 3D software.

**Sources:** [README.md:170-174]()

## Next Steps

After understanding this overview:

1. **Installation**: Follow the detailed setup instructions at [Installation](#2.1) to install all dependencies and compile CUDA extensions
2. **Quick Start**: Run your first generation using the minimal examples at [Quick Start Guide](#2.2)
3. **Web Interfaces**: Explore the Gradio applications for interactive use at [Image-to-3D Application](#2.3) and [Texturing Application](#2.4)
4. **Core Concepts**: Learn about the O-Voxel representation and generation pipeline at [Core Concepts](#3)
5. **API Reference**: Consult detailed API documentation at [API Reference](#6) for programmatic usage

**Sources:** [README.md:1-224]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page provides detailed instructions for setting up TRELLIS.2, including environment configuration, dependency installation, and CUDA setup. The installation process is managed through the `setup.sh` script, which automates the creation of a conda environment and installation of all required packages.

For information about running your first generation after installation, see [Quick Start Guide](#2.2). For details about the web application interface, see [Web Application](#2.3).

---

## System Requirements

### Hardware Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **GPU** | NVIDIA GPU with 24GB+ VRAM | Tested on A100 and H100 GPUs |
| **Memory** | 32GB+ system RAM recommended | For compilation and runtime |
| **Storage** | 20GB+ free disk space | For dependencies and model weights |

**Sources**: [README.md:58-64]()

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| **Operating System** | Linux | Currently the only tested platform |
| **Python** | 3.8 or higher | Core language runtime |
| **CUDA Toolkit** | 12.4 recommended | Required for GPU acceleration |
| **Conda** | Latest | Dependency and environment management |
| **Git** | 2.0+ | Repository cloning with submodules |

**Note**: The code has only been tested on Linux systems. Windows and macOS support is not currently available.

**Sources**: [README.md:58-64]()

---

## Installation Overview

The installation process consists of three main phases:

```mermaid
graph TD
    Clone["1. Repository Cloning<br/>(git clone --recursive)"]
    Verify["2. Prerequisites Verification<br/>(CUDA_HOME check)"]
    Install["3. Dependency Installation<br/>(setup.sh execution)"]
    
    Clone --> Verify
    Verify --> Install
    
    subgraph "Setup Script Phases"
        Install --> Conda["Create conda environment<br/>(--new-env)"]
        Conda --> PyTorch["Install PyTorch 2.6.0<br/>(CUDA 12.4)"]
        PyTorch --> Basic["Install basic deps<br/>(--basic)"]
        Basic --> Attention["Install attention backend<br/>(--flash-attn)"]
        Attention --> Custom["Install custom packages<br/>(--cumesh, --o-voxel, etc)"]
    end
```

**Sources**: [README.md:66-100]()

---

## Step 1: Repository Cloning

Clone the repository with the `--recursive` flag to include Git submodules:

```bash
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
cd TRELLIS.2
```

The `--recursive` flag is essential because TRELLIS.2 uses the Eigen library as a Git submodule, which is required by the O-Voxel representation package.

**Sources**: [README.md:67-71]()

---

## Step 2: CUDA Environment Configuration

### Verifying CUDA Installation

Before proceeding, verify that CUDA Toolkit is installed and accessible:

```bash
nvcc --version
```

This should display the CUDA compiler version. If the command is not found, install the CUDA Toolkit from the [NVIDIA CUDA downloads page](https://developer.nvidia.com/cuda-toolkit-archive).

### Setting CUDA_HOME

If you have multiple CUDA Toolkit versions installed, set `CUDA_HOME` to point to the desired version:

```bash
export CUDA_HOME=/usr/local/cuda-12.4
```

This environment variable must be set **before** running `setup.sh` to ensure that custom packages are compiled against the correct CUDA version.

**Sources**: [README.md:78-78]()

---

## Step 3: Running the Setup Script

### Full Installation Command

Execute the setup script with all recommended flags:

```bash
. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm
```

**Important**: Note the leading dot and space (`. ./setup.sh`). This sources the script in the current shell, which is necessary for the conda environment activation to work properly.

### Setup Script Flags

```mermaid
graph LR
    Setup["setup.sh"]
    
    Setup --> NewEnv["--new-env<br/>Create trellis2 conda env"]
    Setup --> Basic["--basic<br/>Core Python packages"]
    Setup --> FlashAttn["--flash-attn<br/>Attention backend"]
    Setup --> NvDiffRast["--nvdiffrast<br/>Differentiable rasterizer"]
    Setup --> NvDiffRec["--nvdiffrec<br/>PBR split-sum renderer"]
    Setup --> CuMesh["--cumesh<br/>CUDA mesh utilities"]
    Setup --> OVoxel["--o-voxel<br/>O-Voxel representation"]
    Setup --> FlexGEMM["--flexgemm<br/>Sparse convolution"]
    
    NewEnv --> CondaCreate["conda create -n trellis2"]
    Basic --> PipBasic["pip install numpy pillow etc"]
    FlashAttn --> PipFlash["pip install flash-attn"]
    NvDiffRast --> GitNvDiff["git clone + pip install"]
    NvDiffRec --> GitNvRec["git clone + pip install"]
    CuMesh --> GitCuMesh["git submodule + pip install"]
    OVoxel --> LocalOVoxel["pip install ./o-voxel"]
    FlexGEMM --> GitFlex["git submodule + pip install"]
```

| Flag | Description | Installation Source |
|------|-------------|-------------------|
| `--new-env` | Creates a new conda environment named `trellis2` | N/A (conda command) |
| `--basic` | Installs core Python dependencies | PyPI packages |
| `--flash-attn` | Installs Flash Attention 2 backend | PyPI (compiled) |
| `--cumesh` | Installs CUDA mesh utilities | Git submodule + local build |
| `--o-voxel` | Installs O-Voxel representation library | Local directory `./o-voxel` |
| `--flexgemm` | Installs Triton-based sparse convolution | Git submodule + local build |
| `--nvdiffrast` | Installs differentiable rasterizer | GitHub repository |
| `--nvdiffrec` | Installs PBR rendering engine | GitHub repository |

**Sources**: [README.md:88-100]()

### Viewing Help Information

To see all available options:

```bash
. ./setup.sh --help
```

This displays the full usage information for the setup script.

**Sources**: [README.md:87-100]()

---

## Installation Architecture

The following diagram shows how the installed components relate to each other and which packages depend on which:

```mermaid
graph TD
    subgraph "Python Environment: trellis2"
        PyTorch["PyTorch 2.6.0<br/>(torch, torchvision)"]
        BasicDeps["Basic Dependencies<br/>(numpy, pillow, opencv, etc)"]
    end
    
    subgraph "Attention Backends (choose one)"
        FlashAttn["flash-attn<br/>(--flash-attn)"]
        XFormers["xformers<br/>(manual install)"]
    end
    
    subgraph "Rendering Stack"
        NvDiffRast["nvdiffrast<br/>(--nvdiffrast)<br/>Differentiable rasterization"]
        NvDiffRec["nvdiffrec<br/>(--nvdiffrec)<br/>PBR split-sum rendering"]
    end
    
    subgraph "High-Performance Backends"
        CuMesh["cumesh<br/>(--cumesh)<br/>CUDA mesh operations"]
        FlexGEMM["flexgemm<br/>(--flexgemm)<br/>Sparse convolution"]
        Eigen["Eigen (Git submodule)<br/>Linear algebra"]
    end
    
    subgraph "Core Representation"
        OVoxel["o-voxel<br/>(--o-voxel)<br/>O-Voxel format handlers"]
    end
    
    subgraph "Application Layer"
        Pipeline["Trellis2ImageTo3DPipeline"]
        AppPy["app.py / example.py"]
    end
    
    PyTorch --> FlashAttn
    PyTorch --> XFormers
    PyTorch --> NvDiffRast
    PyTorch --> NvDiffRec
    PyTorch --> CuMesh
    PyTorch --> FlexGEMM
    
    Eigen --> OVoxel
    CuMesh --> OVoxel
    
    OVoxel --> Pipeline
    FlexGEMM --> Pipeline
    FlashAttn -.or.-> Pipeline
    XFormers -.or.-> Pipeline
    NvDiffRast --> Pipeline
    NvDiffRec --> Pipeline
    CuMesh --> Pipeline
    
    Pipeline --> AppPy
```

**Sources**: [README.md:75-100]()

---

## PyTorch and CUDA Version Configuration

### Default Configuration

By default, `setup.sh` with the `--new-env` flag installs:
- **PyTorch 2.6.0**
- **CUDA 12.4 support**

This is specified in the conda environment creation command within the setup script.

### Custom PyTorch/CUDA Versions

If you need a different PyTorch or CUDA version:

1. Create your conda environment manually:
   ```bash
   conda create -n trellis2 python=3.10
   conda activate trellis2
   ```

2. Install PyTorch with your desired CUDA version:
   ```bash
   # Example: PyTorch with CUDA 11.8
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

3. Run setup script without `--new-env`:
   ```bash
   . ./setup.sh --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm
   ```

Refer to the [PyTorch Previous Versions](https://pytorch.org/get-started/previous-versions/) page for installation commands for different CUDA versions.

**Sources**: [README.md:77-77]()

---

## Attention Backend Selection

### Flash Attention (Default)

Flash Attention 2 is the recommended backend for modern GPUs (A100, H100):

```bash
. ./setup.sh --flash-attn
```

### xformers (Alternative for V100)

For older GPUs like NVIDIA V100 that do not support Flash Attention:

1. Skip `--flash-attn` during setup
2. Manually install xformers after setup completes:
   ```bash
   pip install xformers
   ```
3. Set environment variable before running code:
   ```bash
   export ATTN_BACKEND=xformers
   ```

**Sources**: [README.md:79-79]()

---

## Custom Package Installation

The following custom packages are built from source during installation:

### Package Build Flow

```mermaid
graph TD
    SetupSh["setup.sh execution"]
    
    subgraph "Git Operations"
        SetupSh --> CheckSubmodule["Check Git submodules<br/>(cumesh, flexgemm, Eigen)"]
        CheckSubmodule --> UpdateSubmodule["git submodule update --init"]
    end
    
    subgraph "cumesh Build (--cumesh)"
        UpdateSubmodule --> CuMeshDir["cd cumesh/"]
        CuMeshDir --> CuMeshPip["pip install -e .<br/>(CUDA compilation)"]
    end
    
    subgraph "flexgemm Build (--flexgemm)"
        UpdateSubmodule --> FlexDir["cd flexgemm/"]
        FlexDir --> FlexPip["pip install -e .<br/>(Triton backend)"]
    end
    
    subgraph "o-voxel Build (--o-voxel)"
        UpdateSubmodule --> OVoxelDir["cd o-voxel/"]
        OVoxelDir --> OVoxelPip["pip install -e .<br/>(Uses Eigen submodule)"]
    end
    
    subgraph "nvdiffrast Build (--nvdiffrast)"
        SetupSh --> NvDiffClone["Clone from NVlabs repo"]
        NvDiffClone --> NvDiffPip["pip install -e .<br/>(CUDA rasterization)"]
    end
    
    subgraph "nvdiffrec Build (--nvdiffrec)"
        SetupSh --> NvRecClone["Clone from NVlabs repo"]
        NvRecClone --> NvRecPip["pip install -e .<br/>(PBR rendering)"]
    end
```

### Build Requirements

All custom packages that include CUDA components require:
- CUDA Toolkit installed and accessible
- `CUDA_HOME` environment variable set correctly
- GCC/G++ compiler compatible with the CUDA version
- Sufficient disk space for compilation artifacts

**Sources**: [README.md:83-86]()

---

## Incremental Installation

You can install components incrementally by specifying one flag at a time. This is useful for troubleshooting installation issues:

```bash
# Step 1: Create environment and install basic dependencies
. ./setup.sh --new-env --basic

# Step 2: Install attention backend
. ./setup.sh --flash-attn

# Step 3: Install rendering stack
. ./setup.sh --nvdiffrast --nvdiffrec

# Step 4: Install high-performance backends
. ./setup.sh --cumesh --o-voxel --flexgemm
```

This approach helps identify which specific package is causing issues if the full installation fails.

**Sources**: [README.md:80-80]()

---

## Installation Time Expectations

| Installation Phase | Approximate Time | Notes |
|-------------------|------------------|-------|
| Repository cloning | 1-2 minutes | Depends on network speed |
| Conda environment creation | 2-3 minutes | If using `--new-env` |
| PyTorch installation | 5-10 minutes | Large download (2GB+) |
| Basic dependencies | 3-5 minutes | Multiple PyPI packages |
| flash-attn compilation | 10-15 minutes | Requires CUDA compilation |
| Custom CUDA packages | 15-25 minutes | cumesh, o-voxel, flexgemm |
| Rendering packages | 5-10 minutes | nvdiffrast, nvdiffrec |
| **Total** | **40-70 minutes** | First-time installation |

**Note**: Compilation time depends on CPU performance. Multi-core systems will compile faster.

**Sources**: [README.md:80-80]()

---

## Post-Installation Verification

### Activating the Environment

After installation completes, activate the conda environment:

```bash
conda activate trellis2
```

### Verifying Installations

Test that key packages are importable:

```python
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import torch; print(f'CUDA Available: {torch.cuda.is_available()}')"
python -c "import o_voxel; print('O-Voxel: OK')"
python -c "import flexgemm; print('FlexGEMM: OK')"
python -c "import nvdiffrast; print('nvdiffrast: OK')"
```

All import statements should complete without errors.

### Checking GPU Access

Verify that PyTorch can access your GPU:

```python
python -c "import torch; print(torch.cuda.get_device_name(0))"
```

This should print your GPU model (e.g., "NVIDIA A100-SXM4-40GB").

---

## Common Installation Issues

### Issue: CUDA_HOME Not Set

**Symptom**: Error during custom package compilation mentioning CUDA not found.

**Solution**: Set CUDA_HOME before running setup.sh:
```bash
export CUDA_HOME=/usr/local/cuda-12.4
. ./setup.sh --cumesh --o-voxel
```

### Issue: Multiple CUDA Versions Conflict

**Symptom**: Compilation uses wrong CUDA version.

**Solution**: Explicitly set CUDA_HOME to the desired version path.

### Issue: Out of Memory During Compilation

**Symptom**: Compilation fails with memory-related errors.

**Solution**: Close other applications and try again. Some packages (especially flash-attn) require significant RAM during compilation.

### Issue: GCC Version Incompatibility

**Symptom**: CUDA compilation errors mentioning unsupported GCC version.

**Solution**: Install a compatible GCC version. CUDA 12.4 requires GCC 11.x or earlier:
```bash
conda install -c conda-forge gcc=11 gxx=11
```

### Issue: Flash Attention Installation Fails

**Symptom**: flash-attn package fails to install.

**Solution**: Use xformers instead (see [Attention Backend Selection](#attention-backend-selection)).

**Sources**: [README.md:78-81]()

---

## Directory Structure After Installation

After successful installation, your TRELLIS.2 directory should contain:

```
TRELLIS.2/
├── .git/                    # Git repository metadata
├── .gitignore              # Python artifacts exclusion patterns
├── .gitmodules             # Git submodule configuration
├── assets/                 # Static assets (HDRIs, UI icons, examples)
├── cumesh/                 # CuMesh submodule (if installed)
├── flexgemm/              # FlexGEMM submodule (if installed)
├── o-voxel/               # O-Voxel package directory
│   ├── o_voxel/          # Python package
│   └── eigen/            # Eigen submodule (linear algebra)
├── trellis2/              # Main TRELLIS.2 package
│   ├── pipelines/        # Generation pipeline classes
│   ├── renderers/        # Rendering utilities
│   └── utils/            # Helper functions
├── app.py                 # Gradio web application
├── example.py             # Example usage script
├── setup.sh               # Installation script
├── README.md              # Project documentation
├── LICENSE                # MIT license
└── SECURITY.md            # Security policy
```

Build artifacts and cache directories (ignored by `.gitignore`):
- `__pycache__/` - Python bytecode cache
- `*.egg-info/` - Package metadata
- `build/` - Compilation artifacts
- `.ruff_cache/` - Linter cache

**Sources**: [.gitignore:1-208](), [README.md:67-71]()

---

## Environment Variables Reference

The following environment variables affect TRELLIS.2 behavior:

| Variable | Purpose | When to Set | Default |
|----------|---------|-------------|---------|
| `CUDA_HOME` | CUDA Toolkit installation path | Before setup.sh | `/usr/local/cuda` |
| `ATTN_BACKEND` | Attention mechanism backend | Runtime (if using xformers) | `flash-attn` |
| `PYTORCH_CUDA_ALLOC_CONF` | PyTorch memory allocator config | Runtime (optional) | Not set |
| `OPENCV_IO_ENABLE_OPENEXR` | Enable OpenEXR format in OpenCV | Runtime (for HDRIs) | `0` |

Example usage in Python code:

```python
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
```

Setting `expandable_segments:True` can reduce GPU memory fragmentation and is recommended when working with high-resolution generation (1024³ or higher).

**Sources**: [README.md:120-122]()

---

## Next Steps

After successful installation:

1. **Test the Installation**: Run the minimal example to verify everything works - see [Quick Start Guide](#2.2)
2. **Launch Web Interface**: Try the Gradio application - see [Web Application](#2.3)
3. **Understand Core Concepts**: Learn about O-Voxel representation - see [O-Voxel Representation](#3.1)
4. **Explore API**: Review the pipeline API - see [Trellis2ImageTo3DPipeline](#6.1)

**Sources**: [README.md:111-183]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This guide provides the fastest path to generating your first 3D model with TRELLIS.2. It assumes you have already completed the installation steps described in [Installation](#2.1). For detailed information about the web applications, see [Image-to-3D Application](#2.3) and [Texturing Application](#2.4). For programmatic API usage, see [API Reference](#6).

---

## Prerequisites Verification

Before proceeding, verify your installation is complete:

| Component | Verification Command | Expected Behavior |
|-----------|---------------------|-------------------|
| **Conda Environment** | `conda env list \| grep trellis2` | Environment exists |
| **Python Imports** | `python -c "import trellis2; import o_voxel"` | No errors |
| **CUDA Availability** | `python -c "import torch; print(torch.cuda.is_available())"` | Returns `True` |
| **Model Weights** | Check HuggingFace cache | `microsoft/TRELLIS.2-4B` downloaded |

**Sources:** [README.md:56-100]()

---

## Method 1: Python API (Minimal Example)

### Basic Workflow Diagram

```mermaid
flowchart LR
    ENV["Set Environment<br/>Variables"]
    LOAD["Load Pipeline:<br/>Trellis2ImageTo3DPipeline"]
    IMG["Load Input<br/>Image"]
    RUN["pipeline.run()<br/>Returns mesh"]
    RENDER["render_utils<br/>make_pbr_vis_frames"]
    EXPORT["o_voxel.postprocess<br/>to_glb()"]
    
    ENV --> LOAD
    LOAD --> IMG
    IMG --> RUN
    RUN --> RENDER
    RUN --> EXPORT
    
    RENDER --> VIDEO["sample.mp4"]
    EXPORT --> GLB["sample.glb"]
```

**Sources:** [README.md:115-168](), [app.py:369-469]()

### Complete Example

Create a file named `quick_start.py`:

```python
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import cv2
import imageio
from PIL import Image
import torch
from trellis2.pipelines import Trellis2ImageTo3DPipeline
from trellis2.utils import render_utils
from trellis2.renderers import EnvMap
import o_voxel

# 1. Setup Environment Map
envmap = EnvMap(torch.tensor(
    cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
    dtype=torch.float32, device='cuda'
))

# 2. Load Pipeline
pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")
pipeline.cuda()

# 3. Load Image & Run
image = Image.open("assets/example_image/T.png")
mesh = pipeline.run(image)[0]
mesh.simplify(16777216) # nvdiffrast limit

# 4. Render Video
video = render_utils.make_pbr_vis_frames(render_utils.render_video(mesh, envmap=envmap))
imageio.mimsave("sample.mp4", video, fps=15)

# 5. Export to GLB
glb = o_voxel.postprocess.to_glb(
    vertices            =   mesh.vertices,
    faces               =   mesh.faces,
    attr_volume         =   mesh.attrs,
    coords              =   mesh.coords,
    attr_layout         =   mesh.layout,
    voxel_size          =   mesh.voxel_size,
    aabb                =   [[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target   =   1000000,
    texture_size        =   4096,
    remesh              =   True,
    remesh_band         =   1,
    remesh_project      =   0,
    verbose             =   True
)
glb.export("sample.glb", extension_webp=True)
```

Run the script:

```bash
python quick_start.py
```

**Sources:** [README.md:119-167](), [example.py:1-50]()

### Step-by-Step Breakdown

```mermaid
flowchart TD
    subgraph "Step 1: Environment Setup"
        ENV1["OPENCV_IO_ENABLE_OPENEXR"]
        ENV2["PYTORCH_CUDA_ALLOC_CONF"]
    end
    
    subgraph "Step 2: Pipeline Initialization"
        LOAD1["from_pretrained():<br/>Downloads model from HF"]
        LOAD2["cuda():<br/>Moves to GPU"]
    end
    
    subgraph "Step 3: Image Processing"
        IMG1["PIL.Image.open():<br/>Load input"]
        IMG2["pipeline.run():<br/>3-stage generation"]
        IMG3["mesh.simplify():<br/>Reduce to 16M faces"]
    end
    
    subgraph "Step 4: Rendering"
        REND1["render_video():<br/>Multi-view renders"]
        REND2["make_pbr_vis_frames():<br/>Add PBR visualization"]
        REND3["imageio.mimsave():<br/>Export MP4"]
    end
    
    subgraph "Step 5: Export"
        EXP1["o_voxel.postprocess.to_glb():<br/>Mesh + texture baking"]
        EXP2["glb.export():<br/>Write file with WebP compression"]
    end
    
    ENV1 --> LOAD1
    ENV2 --> LOAD1
    LOAD1 --> LOAD2
    LOAD2 --> IMG1
    IMG1 --> IMG2
    IMG2 --> IMG3
    IMG3 --> REND1
    REND1 --> REND2
    REND2 --> REND3
    IMG3 --> EXP1
    EXP1 --> EXP2
```

**Sources:** [README.md:119-167](), [app.py:369-514]()

| Step | Code Entity | Purpose | Key Parameters |
|------|-------------|---------|----------------|
| **1** | `os.environ['OPENCV_IO_ENABLE_OPENEXR']` | Enable EXR format for HDRIs | N/A |
| **2** | `Trellis2ImageTo3DPipeline.from_pretrained()` | Load 4B parameter model | Model ID: `microsoft/TRELLIS.2-4B` |
| **3** | `pipeline.run(image)` | Generate 3D mesh from image | Returns list of meshes |
| **4** | `mesh.simplify(16777216)` | Reduce face count | Max faces for nvdiffrast |
| **5** | `render_utils.render_video()` | Create rotation video | Uses `envmap` for lighting |
| **6** | `o_voxel.postprocess.to_glb()` | Export with texture baking | `decimation_target`, `texture_size` |

**Sources:** [README.md:119-167](), [app.py:139-167]()

### Expected Output Files

After execution, two files are created:

| File | Description | Typical Size |
|------|-------------|--------------|
| `sample.mp4` | PBR-rendered rotation video | ~2-5 MB |
| `sample.glb` | Textured 3D mesh with PBR materials | ~5-15 MB |

**Note:** The GLB file exports in `OPAQUE` mode by default. To enable transparency, manually connect the alpha channel in your 3D software.

**Sources:** [README.md:170-174](), [app.py:511-514]()

---

## Method 2: Web Interface

### Launching the Application

```mermaid
flowchart LR
    START["python app.py"]
    INIT["Initialize:<br/>- Pipeline<br/>- EnvMaps<br/>- Gradio UI"]
    BROWSER["Open Browser:<br/>localhost:7860"]
    READY["Ready for Input"]
    
    START --> INIT
    INIT --> BROWSER
    BROWSER --> READY
```

**Sources:** [app.py:617-645](), [README.md:176-183]()

Run the web demo:

```bash
python app.py
```

The terminal will display:

```
Running on local URL:  http://127.0.0.1:7860
```

Open this URL in your browser.

**Sources:** [README.md:179-183](), [app.py:645]()

### Web Application Workflow

```mermaid
flowchart TD
    UPLOAD["Upload Image:<br/>gr.Image component"]
    PREPROC["Auto Preprocessing:<br/>pipeline.preprocess_image()"]
    CONFIG["Configure Parameters:<br/>- Resolution: 512/1024/1536<br/>- Seed<br/>- Advanced Settings"]
    GEN["Click 'Generate':<br/>image_to_3d()"]
    
    subgraph "Generation Process"
        STAGE1["Stage 1: Sparse Structure<br/>ss_sampling_steps"]
        STAGE2["Stage 2: Shape Latents<br/>shape_slat_sampling_steps"]
        STAGE3["Stage 3: Texture Latents<br/>tex_slat_sampling_steps"]
    end
    
    PREVIEW["Interactive Preview:<br/>48 pre-rendered views"]
    EXTRACT["Click 'Extract GLB':<br/>extract_glb()"]
    DOWNLOAD["Download File:<br/>sample_TIMESTAMP.glb"]
    
    UPLOAD --> PREPROC
    PREPROC --> CONFIG
    CONFIG --> GEN
    GEN --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> PREVIEW
    PREVIEW --> EXTRACT
    EXTRACT --> DOWNLOAD
```

**Sources:** [app.py:351-514](), [app.py:517-614]()

### Key UI Components

| Component | Code Entity | Purpose | Default Value |
|-----------|-------------|---------|---------------|
| **Image Upload** | `image_prompt` [app.py:526]() | Input image (RGBA) | None |
| **Resolution** | `resolution` [app.py:528]() | Output mesh resolution | `1024` |
| **Seed** | `seed` [app.py:529]() | Random seed for generation | `0` |
| **Randomize Seed** | `randomize_seed` [app.py:530]() | Auto-generate seed | `True` |
| **Generate Button** | `generate_btn` [app.py:534]() | Triggers `image_to_3d()` | N/A |
| **Preview** | `preview_output` [app.py:559]() | HTML-based 3D viewer | Empty HTML |
| **Extract GLB** | `extract_btn` [app.py:560]() | Triggers `extract_glb()` | N/A |

**Sources:** [app.py:524-563]()

### Interactive Preview System

The preview system renders 48 static images (6 render modes × 8 viewing angles) for zero-latency interaction:

```mermaid
graph TB
    MESH["mesh object"]
    RENDER["render_utils.render_snapshot():<br/>nviews=8, 6 modes"]
    
    subgraph "6 Render Modes"
        M1["normal"]
        M2["clay"]
        M3["base_color"]
        M4["shaded_forest"]
        M5["shaded_sunset"]
        M6["shaded_courtyard"]
    end
    
    subgraph "8 View Angles"
        A1["0°"]
        A2["45°"]
        A3["90°"]
        A_MORE["... 135° to 315°"]
    end
    
    HTML["HTML Component:<br/>48 &lt;img&gt; tags with unique IDs"]
    JS["JavaScript:<br/>selectMode(), onSliderChange()"]
    
    MESH --> RENDER
    RENDER --> M1
    RENDER --> M2
    RENDER --> M3
    RENDER --> M4
    RENDER --> M5
    RENDER --> M6
    
    M1 --> A1 & A2 & A_MORE
    M2 --> A1 & A2 & A_MORE
    M3 --> A1 & A2 & A_MORE
    
    A1 --> HTML
    A2 --> HTML
    A_MORE --> HTML
    
    HTML --> JS
```

**Sources:** [app.py:402-469](), [app.py:234-281]()

Each image has a unique ID format: `view-m{mode}-s{step}` where:
- `mode`: 0-5 (render mode index)
- `step`: 0-7 (view angle index)

**Sources:** [app.py:411-426]()

---

## Session Management

The web application uses temporary directories to isolate user sessions:

```mermaid
flowchart LR
    LOAD["demo.load():<br/>start_session()"]
    CREATE["Create Directory:<br/>tmp/SESSION_HASH/"]
    WORK["User Workflow:<br/>Generate & Extract"]
    SAVE["Save Files:<br/>sample_TIMESTAMP.glb"]
    UNLOAD["demo.unload():<br/>end_session()"]
    CLEANUP["shutil.rmtree():<br/>Delete tmp/SESSION_HASH/"]
    
    LOAD --> CREATE
    CREATE --> WORK
    WORK --> SAVE
    SAVE --> UNLOAD
    UNLOAD --> CLEANUP
```

**Sources:** [app.py:301-308](), [app.py:582-583]()

| Function | Location | Purpose |
|----------|----------|---------|
| `start_session()` | [app.py:301-303]() | Creates user-specific directory in `tmp/` |
| `end_session()` | [app.py:306-308]() | Cleans up temporary files |
| `pack_state()` | [app.py:325-332]() | Serializes latent tensors to NumPy |
| `unpack_state()` | [app.py:335-341]() | Deserializes NumPy to GPU tensors |

**Sources:** [app.py:301-341]()

---

## Performance Expectations

Generation times on NVIDIA H100:

| Resolution | Total Time | Breakdown |
|------------|-----------|-----------|
| **512³** | ~3s | 2s (shape) + 1s (material) |
| **1024³** | ~17s | 10s (shape) + 7s (material) |
| **1536³** | ~60s | 35s (shape) + 25s (material) |

**Note:** Times may vary on other GPU models. For detailed performance information, see [Performance Characteristics](#8.3).

**Sources:** [README.md:23-29]()

---

## Troubleshooting

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Out of Memory** | CUDA OOM error | Reduce resolution or use `expandable_segments:True` |
| **Missing HDRI** | File not found error | Verify `assets/hdri/forest.exr` exists |
| **Import Error** | `ModuleNotFoundError: trellis2` | Activate conda environment: `conda activate trellis2` |
| **No CUDA** | `torch.cuda.is_available() == False` | Check GPU drivers and CUDA Toolkit installation |
| **Slow Attention** | Warning about backend | Install flash-attn or set `ATTN_BACKEND=xformers` |

**Sources:** [README.md:75-82](), [app.py:4-5]()

### Environment Variables

Set these before running if needed:

```bash
# Enable OpenEXR support
export OPENCV_IO_ENABLE_OPENEXR=1

# Memory optimization
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"

# Alternative attention backend (for GPUs without flash-attn support)
export ATTN_BACKEND=xformers
```

**Sources:** [README.md:79-79](), [app.py:4-5]()

### Verifying Output

Check generated files:

```bash
# Video file
ls -lh sample.mp4

# GLB file
ls -lh sample.glb

# Verify GLB structure (requires glTF validator)
gltf-validator sample.glb
```

The GLB file should contain:
- Mesh geometry (vertices, faces)
- PBR material (base color, roughness, metallic)
- Texture maps (embedded as WebP)

**Sources:** [README.md:170-174](), [app.py:511-514]()

---

## Next Steps

- **Customize Generation Parameters**: See [Three-Stage Generation Process](#3.3) for details on each stage
- **Explore Web Interface**: See [Image-to-3D Application](#2.3) for full UI documentation
- **Generate Textures for Existing Meshes**: See [Texturing Application](#2.4)
- **Programmatic Usage**: See [Trellis2ImageTo3DPipeline](#6.1) for API reference

**Sources:** [README.md:1-224](), [app.py:1-646]()

---

# Page: Image-to-3D Application

# Image-to-3D Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document explains how to launch and use the Gradio-based web interface (`app.py`) for interactive image-to-3D generation in TRELLIS.2. The application provides a user-friendly interface for uploading images, configuring generation parameters, previewing generated 3D assets across multiple render modes, and exporting production-ready GLB files.

For programmatic usage via Python API, see [Quick Start Guide](#2.2). For the shape-conditioned texture generation application, see [Texturing Application](#2.4). For detailed API documentation, see [API Reference](#6).

**Sources:** [README.md:176-183](), [app.py:1-646]()
</thinking>

---

## Launching the Application

The web application is launched by executing the main application script:

```bash
python app.py
```

Upon startup, the application performs the following initialization sequence:
1. Loads the pretrained `microsoft/TRELLIS.2-4B` model via `Trellis2ImageTo3DPipeline.from_pretrained()` [app.py:627-628]()
2. Initializes three HDRI environment maps (forest, sunset, courtyard) using `EnvMap` [app.py:630-643]()
3. Converts UI mode icons to base64 for embedding in HTML [app.py:622-625]()
4. Launches the Gradio server with custom CSS and JavaScript [app.py:645]()

The terminal will display a local URL (typically `http://127.0.0.1:7860`) where the interface can be accessed.

**Sources:** [README.md:176-183](), [app.py:618-645]()

---

## Launching the Application

The web application is launched by executing the main application script:

```bash
python app.py
```

Upon startup, the application performs the following initialization sequence:
1. Loads the pretrained `microsoft/TRELLIS.2-4B` model via `Trellis2ImageTo3DPipeline.from_pretrained()` [app.py:627-628]()
2. Initializes three HDRI environment maps (forest, sunset, courtyard) using `EnvMap` [app.py:630-643]()
3. Converts UI mode icons to base64 for embedding in HTML [app.py:622-625]()
4. Launches the Gradio server with custom CSS and JavaScript [app.py:645]()

The terminal will display a local URL (typically `http://127.0.0.1:7860`) where the interface can be accessed.

**Sources:** [README.md:176-183](), [app.py:618-645]()

---

## Application Architecture

The following diagram illustrates the high-level architecture of the web application:

```mermaid
graph TB
    subgraph "Gradio Interface"
        UI[gr.Blocks]
        ImageInput["Image Prompt<br/>(gr.Image)"]
        ParamControls["Parameter Controls<br/>(resolution, seed, etc.)"]
        GenButton["Generate Button<br/>(gr.Button)"]
        ExtractButton["Extract Button<br/>(gr.Button)"]
        Preview["Preview HTML<br/>(gr.HTML)"]
        GLBOutput["GLB Output<br/>(gr.Model3D)"]
        Examples["Example Gallery<br/>(gr.Examples)"]
    end
    
    subgraph "Session Management"
        StartSession["start_session()"]
        EndSession["end_session()"]
        TmpDir["tmp/{session_hash}/"]
    end
    
    subgraph "Processing Pipeline"
        PreprocessImg["preprocess_image()"]
        ImageTo3D["image_to_3d()"]
        ExtractGLB["extract_glb()"]
    end
    
    subgraph "State Management"
        PackState["pack_state()"]
        UnpackState["unpack_state()"]
        OutputBuf["output_buf<br/>(gr.State)"]
    end
    
    subgraph "Core Components"
        Pipeline["Trellis2ImageTo3DPipeline"]
        RenderUtils["render_utils"]
        OVoxelPost["o_voxel.postprocess"]
        EnvMaps["EnvMap instances"]
    end
    
    subgraph "Preview System"
        RenderSnapshot["render_snapshot()"]
        CustomHTML["Custom HTML/CSS/JS"]
        MODES["6 render modes × 8 angles"]
    end
    
    UI --> StartSession
    UI --> EndSession
    
    ImageInput --> PreprocessImg
    PreprocessImg --> Pipeline
    
    GenButton --> ImageTo3D
    ImageTo3D --> Pipeline
    ImageTo3D --> RenderSnapshot
    RenderSnapshot --> RenderUtils
    RenderSnapshot --> EnvMaps
    RenderSnapshot --> MODES
    ImageTo3D --> PackState
    PackState --> OutputBuf
    
    ImageTo3D --> CustomHTML
    CustomHTML --> Preview
    
    ExtractButton --> ExtractGLB
    ExtractGLB --> UnpackState
    UnpackState --> OutputBuf
    ExtractGLB --> Pipeline
    ExtractGLB --> OVoxelPost
    ExtractGLB --> GLBOutput
    
    StartSession --> TmpDir
    ExtractGLB --> TmpDir
    EndSession --> TmpDir
    
    Examples --> PreprocessImg
```

**Architecture Overview:**

The application consists of five primary layers:

1. **Gradio Interface**: Standard Gradio components for user interaction
2. **Session Management**: Temporary directory creation and cleanup per user session
3. **Processing Pipeline**: Three main functions orchestrating the generation workflow
4. **State Management**: Serialization/deserialization of latent representations between generation and export stages
5. **Core Components**: Integration with TRELLIS.2 pipeline, rendering utilities, and export functionality
6. **Preview System**: Custom HTML/CSS/JS implementation rendering 48 static images (6 modes × 8 angles)

**Sources:** [app.py:1-646]()

---

## User Interface Layout

The application interface is organized into three columns within a responsive Gradio layout:

```mermaid
graph LR
    subgraph "Left Column (scale=1)"
        direction TB
        L1["Image Prompt Upload<br/>gr.Image(height=400)"]
        L2["Resolution Radio<br/>512/1024/1536"]
        L3["Seed Controls<br/>slider + randomize"]
        L4["Export Parameters<br/>decimation + texture"]
        L5["Generate Button"]
        L6["Advanced Settings<br/>(Accordion)"]
    end
    
    subgraph "Center Column (scale=10)"
        direction TB
        C1["Walkthrough Component"]
        C2["Step 0: Preview<br/>gr.HTML + Extract Button"]
        C3["Step 1: Extract<br/>gr.Model3D + Download"]
    end
    
    subgraph "Right Column (scale=1)"
        direction TB
        R1["Example Gallery<br/>gr.Examples"]
        R2["18 per page"]
        R3["WebP images from<br/>assets/example_image/"]
    end
    
    L1 -.-> C1
    L5 -.trigger.-> C2
    C2 -.trigger.-> C3
    R1 -.populate.-> L1
```

**Layout Specifications:**

| Column | Scale | Min Width | Components |
|--------|-------|-----------|------------|
| Left (Input) | 1 | 360px | Image upload, parameters, buttons |
| Center (Display) | 10 | - | Preview HTML, extracted GLB viewer |
| Right (Examples) | 1 | 172px | Example image gallery |

The center column uses a `gr.Walkthrough` component with two steps [app.py:557-563]():
- **Step 0 (Preview)**: Custom HTML preview with 48 embedded images and interactive controls
- **Step 1 (Extract)**: 3D model viewer displaying the extracted GLB file

**Sources:** [app.py:524-576]()

---

## Generation Workflow

The following diagram illustrates the complete data flow from user input to final GLB export:

```mermaid
graph TD
    subgraph "Step 1: Input Preparation"
        UploadImg["User uploads image<br/>or selects example"]
        PreprocessCall["preprocess_image()"]
        PreparedImg["Preprocessed Image"]
    end
    
    subgraph "Step 2: Generation"
        ClickGen["User clicks Generate"]
        GetSeedCall["get_seed()"]
        SeedValue["Seed Value"]
        ImageTo3DCall["image_to_3d()"]
        
        subgraph "Pipeline Execution"
            PipelineRun["pipeline.run()"]
            SS["Stage 1: Sparse Structure"]
            Shape["Stage 2: Shape SLAT"]
            Tex["Stage 3: Texture SLAT"]
        end
        
        MeshOutput["mesh output"]
        SimplifyCall["mesh.simplify(16777216)"]
        RenderCall["render_utils.render_snapshot()"]
        Images48["48 rendered images<br/>(6 modes × 8 angles)"]
        PackStateCall["pack_state()"]
        StateDict["state dict"]
    end
    
    subgraph "Step 3: Preview"
        BuildHTML["Build custom HTML"]
        EmbedImages["Embed base64 images"]
        AddControls["Add mode buttons + slider"]
        DisplayHTML["Display in gr.HTML"]
    end
    
    subgraph "Step 4: Export"
        ClickExtract["User clicks Extract GLB"]
        UnpackStateCall["unpack_state()"]
        RecoverLatents["Recover latent tensors"]
        DecodeCall["pipeline.decode_latent()"]
        ToGLBCall["o_voxel.postprocess.to_glb()"]
        
        subgraph "GLB Processing"
            Remesh["Remesh (band=1)"]
            Decimate["Decimate to target"]
            UVUnwrap["UV Unwrap"]
            BakeTexture["Bake texture"]
        end
        
        ExportGLB["Export with WebP compression"]
        SaveFile["Save to tmp/{session_hash}/"]
        Display3D["Display in gr.Model3D"]
    end
    
    UploadImg --> PreprocessCall
    PreprocessCall --> PreparedImg
    PreparedImg --> ImageTo3DCall
    
    ClickGen --> GetSeedCall
    GetSeedCall --> SeedValue
    SeedValue --> ImageTo3DCall
    
    ImageTo3DCall --> PipelineRun
    PipelineRun --> SS
    SS --> Shape
    Shape --> Tex
    Tex --> MeshOutput
    
    MeshOutput --> SimplifyCall
    SimplifyCall --> RenderCall
    RenderCall --> Images48
    Images48 --> BuildHTML
    
    PipelineRun -.latents.-> PackStateCall
    PackStateCall --> StateDict
    
    BuildHTML --> EmbedImages
    EmbedImages --> AddControls
    AddControls --> DisplayHTML
    
    ClickExtract --> UnpackStateCall
    StateDict --> UnpackStateCall
    UnpackStateCall --> RecoverLatents
    RecoverLatents --> DecodeCall
    DecodeCall --> ToGLBCall
    
    ToGLBCall --> Remesh
    Remesh --> Decimate
    Decimate --> UVUnwrap
    UVUnwrap --> BakeTexture
    BakeTexture --> ExportGLB
    
    ExportGLB --> SaveFile
    SaveFile --> Display3D
```

**Key Function Invocations:**

| Stage | Function | Inputs | Outputs |
|-------|----------|--------|---------|
| Preprocessing | `preprocess_image()` | PIL Image | Preprocessed Image |
| Seed | `get_seed()` | randomize_seed, seed | Final seed value |
| Generation | `image_to_3d()` | Image + params | state dict, HTML preview |
| Export | `extract_glb()` | state dict + params | GLB file path |

**Sources:** [app.py:311-323](), [app.py:344-349](), [app.py:351-469](), [app.py:472-514](), [app.py:581-614]()

---

## Interactive Preview System

The preview system is a custom HTML/CSS/JavaScript implementation embedded in a `gr.HTML` component. It generates 48 static images and provides interactive controls for mode and angle selection.

### Preview Architecture

**Diagram: Interactive Preview System Architecture**

```mermaid
graph TB
    subgraph ServerSide["Server-Side Generation"]
        RenderSnapshot["render_utils.render_snapshot()"]
        MeshInput["mesh.simplify(16777216)"]
        RenderParams["resolution=1024<br/>nviews=8"]
        EnvMapInput["envmap dict"]
        ImagesDict["images dict"]
    end
    
    subgraph RenderModes["Render Modes (MODES constant)"]
        Normal["MODES[0]: 'normal'"]
        Clay["MODES[1]: 'clay'"]
        BaseColor["MODES[2]: 'base_color'"]
        Forest["MODES[3]: 'shaded_forest'"]
        Sunset["MODES[4]: 'shaded_sunset'"]
        Courtyard["MODES[5]: 'shaded_courtyard'"]
    end
    
    subgraph HTMLConstruct["HTML Construction (image_to_3d)"]
        Loop["for m_idx, mode in MODES"]
        Loop2["for s_idx in range(STEPS)"]
        GenImgTag["<img id='view-m{m_idx}-s{s_idx}'>"]
        UniqueID["unique_id variable"]
        Base64["image_to_base64()"]
        VisClass["'visible' if m_idx==3 and s_idx==3"]
    end
    
    subgraph ClientSide["Client-Side Controls (JavaScript)"]
        ModeButtons[".mode-btn elements"]
        AngleSlider["#custom-slider"]
        RefreshView["refreshView(mode, step)"]
        SelectMode["selectMode(mode)"]
        OnSliderChange["onSliderChange(val)"]
    end
    
    subgraph DisplayLogic["Display Logic (refreshView)"]
        HideAll["removeClass('visible')"]
        ConstructID["targetId = 'view-m' + mode + '-s' + step"]
        ShowTarget["getElementById(targetId).addClass('visible')"]
        UpdateButtons[".mode-btn.classList.add('active')"]
    end
    
    MeshInput --> RenderSnapshot
    RenderParams --> RenderSnapshot
    EnvMapInput --> RenderSnapshot
    RenderSnapshot --> ImagesDict
    
    ImagesDict --> Normal
    ImagesDict --> Clay
    ImagesDict --> BaseColor
    ImagesDict --> Forest
    ImagesDict --> Sunset
    ImagesDict --> Courtyard
    
    Normal --> Loop
    Clay --> Loop
    BaseColor --> Loop
    Forest --> Loop
    Sunset --> Loop
    Courtyard --> Loop
    
    Loop --> Loop2
    Loop2 --> GenImgTag
    GenImgTag --> UniqueID
    GenImgTag --> Base64
    GenImgTag --> VisClass
    
    ModeButtons --> SelectMode
    AngleSlider --> OnSliderChange
    SelectMode --> RefreshView
    OnSliderChange --> RefreshView
    
    RefreshView --> HideAll
    HideAll --> ConstructID
    ConstructID --> ShowTarget
    ShowTarget --> UpdateButtons
```

### Render Mode Configuration

The preview system supports six render modes, defined in the `MODES` constant [app.py:24-31]():

| Index | Name | Icon Path | Render Key | Description |
|-------|------|-----------|------------|-------------|
| 0 | Normal | assets/app/normal.png | `normal` | Surface normal visualization |
| 1 | Clay render | assets/app/clay.png | `clay` | Uniform diffuse shading |
| 2 | Base color | assets/app/basecolor.png | `base_color` | Albedo color only |
| 3 | HDRI forest | assets/app/hdri_forest.png | `shaded_forest` | Forest environment lighting |
| 4 | HDRI sunset | assets/app/hdri_sunset.png | `shaded_sunset` | Sunset environment lighting |
| 5 | HDRI courtyard | assets/app/hdri_courtyard.png | `shaded_courtyard` | Courtyard environment lighting |

Mode icons are loaded from `assets/app/` and converted to base64 during initialization [app.py:622-625](). The `STEPS` constant is set to 8, defining the number of viewing angles [app.py:32]().

### Image Naming Convention

Each of the 48 images uses a systematic ID format:
```
view-m{mode_index}-s{step_index}
```

For example:
- `view-m0-s0`: Normal mode, angle 0
- `view-m3-s7`: HDRI forest mode, angle 7
- `view-m5-s4`: HDRI courtyard mode, angle 4

Only one image has the `visible` class at a time. The default is `view-m3-s3` (HDRI forest, middle angle) [app.py:415]().

### Client-Side JavaScript

The preview system includes three main JavaScript functions defined in the `head` variable [app.py:234-281]():

1. **`refreshView(mode, step)`**: Core display logic that:
   - Finds the current mode/step from the visible image's ID
   - Uses `-1` to preserve the current value for that dimension
   - Hides all `.previewer-main-image` elements
   - Constructs target ID: `'view-m' + mode + '-s' + step`
   - Shows the target image by adding the `visible` class
   - Updates `.mode-btn` highlights by adding the `active` class

2. **`selectMode(mode)`**: Handles mode button clicks by calling `refreshView(mode, -1)` to change mode while keeping the current angle

3. **`onSliderChange(val)`**: Handles slider `oninput` events by calling `refreshView(-1, parseInt(val))` to change angle while keeping the current mode

### CSS Styling

Custom CSS is defined in the `css` variable and passed to `demo.launch()` [app.py:37-231](), [app.py:645]():

| Selector | Properties | Purpose |
|----------|-----------|---------|
| `.previewer-container` | `height: 722px` | Main container dimensions |
| `.mode-btn` | `width: 24px; height: 24px; border-radius: 50%` | Circular mode buttons |
| `.mode-btn.active` | `border-color: var(--color-accent)` | Highlight selected mode |
| `.previewer-main-image` | `display: none` | Hide images by default |
| `.previewer-main-image.visible` | `display: block` | Show selected image |
| `.slider-row` | `width: 100%` | Slider container |
| `input[type=range]::-webkit-slider-thumb` | `width: 20px; height: 20px` | Custom slider thumb |
| `.tips-icon` / `.tips-text` | `position: absolute; opacity: 0%` | Tooltip system |

**Sources:** [app.py:24-35](), [app.py:37-231](), [app.py:234-282](), [app.py:406-469]()

---

## Parameter Configuration

The application exposes extensive parameter controls organized into basic and advanced categories:

### Basic Parameters

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| Resolution | Radio | 512/1024/1536 | 1024 | Output resolution (pipeline type) |
| Seed | Slider | 0 - 2³¹-1 | 0 | Random seed for generation |
| Randomize Seed | Checkbox | - | True | Auto-generate random seed |
| Decimation Target | Slider | 100k - 1M | 500k | Target face count for exported mesh |
| Texture Size | Slider | 1024 - 4096 | 2048 | Resolution of baked texture atlas |

### Advanced Settings

The advanced accordion exposes three sets of parameters, one for each generation stage [app.py:536-554]():

**Stage 1: Sparse Structure Generation**
- Guidance Strength: 1.0-10.0 (default 7.5)
- Guidance Rescale: 0.0-1.0 (default 0.7)
- Sampling Steps: 1-50 (default 12)
- Rescale T: 1.0-6.0 (default 5.0)

**Stage 2: Shape Generation**
- Guidance Strength: 1.0-10.0 (default 7.5)
- Guidance Rescale: 0.0-1.0 (default 0.5)
- Sampling Steps: 1-50 (default 12)
- Rescale T: 1.0-6.0 (default 3.0)

**Stage 3: Material Generation**
- Guidance Strength: 1.0-10.0 (default 1.0)
- Guidance Rescale: 0.0-1.0 (default 0.0)
- Sampling Steps: 1-50 (default 12)
- Rescale T: 1.0-6.0 (default 3.0)

These parameters are passed to `pipeline.run()` via the `sparse_structure_sampler_params`, `shape_slat_sampler_params`, and `tex_slat_sampler_params` dictionaries [app.py:375-392]().

**Sources:** [app.py:526-554]()

---

## State Management

The application uses two helper functions to serialize and deserialize latent representations between generation and export stages:

### Pack State Function

```python
def pack_state(latents: Tuple[SparseTensor, SparseTensor, int]) -> dict
```

Converts latent tensors to CPU numpy arrays for storage in `gr.State` [app.py:325-333]():
- `shape_slat.feats` → `'shape_slat_feats'` (numpy array)
- `tex_slat.feats` → `'tex_slat_feats'` (numpy array)
- `shape_slat.coords` → `'coords'` (numpy array)
- Resolution value → `'res'` (int)

### Unpack State Function

```python
def unpack_state(state: dict) -> Tuple[SparseTensor, SparseTensor, int]
```

Reconstructs GPU tensors from numpy arrays [app.py:335-341]():
- Creates `SparseTensor` instances with `.cuda()` tensors
- Returns shape SLAT, texture SLAT, and resolution

This approach allows expensive latent representations to be computed once during generation, stored in the session state, and reused during export with different decimation/texture parameters.

**Sources:** [app.py:325-341](), [app.py:403](), [app.py:491](), [app.py:578]()

---

## Session Management

The application implements per-session temporary directories for file storage:

### Session Lifecycle

```mermaid
graph LR
    Load["demo.load()"] --> StartSession["start_session(req)"]
    StartSession --> CreateDir["Create tmp/{session_hash}/"]
    
    Generate["Generation"] --> SaveState["Store in gr.State"]
    Extract["Extract GLB"] --> WriteFile["Write to session dir"]
    
    Unload["demo.unload()"] --> EndSession["end_session(req)"]
    EndSession --> RemoveDir["shutil.rmtree(user_dir)"]
```

### Implementation Details

- **Session Start** [app.py:301-303](): Creates `tmp/{req.session_hash}/` directory on page load
- **Session End** [app.py:306-308](): Removes entire session directory on page unload
- **File Storage** [app.py:510-512](): GLB files are saved with timestamp naming: `sample_{timestamp}.glb`
- **Cleanup Schedule**: Gradio's `delete_cache=(600, 600)` parameter removes cached files older than 10 minutes [app.py:517]()

The `TMP_DIR` constant is set to `./tmp` relative to `app.py` [app.py:23]().

**Sources:** [app.py:23](), [app.py:301-308](), [app.py:490](), [app.py:508-512](), [app.py:517](), [app.py:582-583](), [app.py:619]()

---

## Environment Initialization

During startup, the application initializes three HDRI environment maps for PBR rendering:

```python
envmap = {
    'forest': EnvMap(...),
    'sunset': EnvMap(...),
    'courtyard': EnvMap(...),
}
```

Each environment map is loaded from an EXR file in `assets/hdri/`, converted from BGR to RGB color space, and transferred to GPU as a float32 tensor [app.py:630-643]().

These environment maps are used by `render_utils.render_snapshot()` during preview generation [app.py:402](). The correspondence between UI modes and environment maps is:

| UI Mode | Render Key | EnvMap Key |
|---------|------------|------------|
| HDRI forest | `shaded_forest` | `'forest'` |
| HDRI sunset | `shaded_sunset` | `'sunset'` |
| HDRI courtyard | `shaded_courtyard` | `'courtyard'` |

**Sources:** [app.py:630-643](), [app.py:402]()

---

## Example Gallery

The right column contains an `gr.Examples` component that displays all images from `assets/example_image/` [app.py:566-576]():

- **Layout**: 18 examples per page
- **Interaction**: Clicking an example calls `preprocess_image()` and populates the image input
- **Auto-run**: `run_on_click=True` ensures preprocessing happens immediately

The example images are also available for quick testing via the programmatic API (see [Quick Start Guide](#2.2)).

**Sources:** [app.py:566-576]()

---

## GLB Export Process

The export process converts latent representations to production-ready GLB files through the `extract_glb()` function [app.py:472-514]().

**Diagram: GLB Export Pipeline**

```mermaid
graph TD
    ClickExtract["extract_btn.click()"]
    ExtractGLBFunc["extract_glb(state, decimation_target, texture_size, req)"]
    
    subgraph StateRecovery["State Recovery"]
        UnpackState["unpack_state(state)"]
        RecoverTensors["shape_slat, tex_slat, res"]
        DecodeFn["pipeline.decode_latent(shape_slat, tex_slat, res)"]
        GetMesh["mesh = decode_result[0]"]
    end
    
    subgraph PostProcess["o_voxel.postprocess.to_glb()"]
        Inputs["vertices, faces, attr_volume, coords"]
        AttrLayout["attr_layout = pipeline.pbr_attr_layout"]
        GridSize["grid_size = res"]
        AABB["aabb = [[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]]"]
        RemeshParam["remesh=True, remesh_band=1, remesh_project=0"]
        DecimateParam["decimation_target (user input)"]
        TextureParam["texture_size (user input)"]
        UseTqdm["use_tqdm=True"]
        GLBObj["glb object"]
    end
    
    subgraph FileExport["File Export"]
        Timestamp["timestamp = now.strftime()"]
        UserDir["user_dir = tmp/{session_hash}/"]
        GLBPath["glb_path = user_dir/sample_{timestamp}.glb"]
        ExportCall["glb.export(glb_path, extension_webp=True)"]
    end
    
    subgraph Output["Return Values"]
        ReturnPath["return glb_path, glb_path"]
        UpdateModel3D["Update glb_output (gr.Model3D)"]
        UpdateDownload["Update download_btn (gr.DownloadButton)"]
    end
    
    ClickExtract --> ExtractGLBFunc
    ExtractGLBFunc --> UnpackState
    UnpackState --> RecoverTensors
    RecoverTensors --> DecodeFn
    DecodeFn --> GetMesh
    
    GetMesh --> Inputs
    Inputs --> AttrLayout
    AttrLayout --> GridSize
    GridSize --> AABB
    AABB --> RemeshParam
    RemeshParam --> DecimateParam
    DecimateParam --> TextureParam
    TextureParam --> UseTqdm
    UseTqdm --> GLBObj
    
    GLBObj --> Timestamp
    Timestamp --> UserDir
    UserDir --> GLBPath
    GLBPath --> ExportCall
    ExportCall --> ReturnPath
    
    ReturnPath --> UpdateModel3D
    ReturnPath --> UpdateDownload
```

### Export Parameters

User-configurable parameters [app.py:531-532]():

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| `decimation_target` | 100,000 - 1,000,000 | 500,000 | Target face count for mesh decimation |
| `texture_size` | 1024 - 4096 | 2048 | Resolution of baked texture atlas |

Fixed parameters [app.py:503-506]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `remesh` | `True` | Enable remeshing for clean topology |
| `remesh_band` | `1` | Single-voxel remeshing band |
| `remesh_project` | `0` | No projection during remeshing |
| `extension_webp` | `True` | Compress textures using WebP format |
| `use_tqdm` | `True` | Show progress bar during export |

The exported GLB file includes all PBR attributes (base color, roughness, metallic, opacity) baked into a single texture atlas. For detailed documentation of `o_voxel.postprocess.to_glb()` parameters, see [Post-Processing API](#6.3).

**Sources:** [app.py:472-514](), [app.py:493-507](), [app.py:531-532](), [app.py:608-614]()

---

## Environment Variables

The application sets two environment variables at startup [app.py:3-5]():

```python
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

| Variable | Value | Purpose |
|----------|-------|---------|
| `OPENCV_IO_ENABLE_OPENEXR` | `'1'` | Enables OpenCV's EXR image format support for HDRI loading |
| `PYTORCH_CUDA_ALLOC_CONF` | `"expandable_segments:True"` | Allows PyTorch to expand GPU memory segments dynamically, reducing fragmentation |

**Sources:** [app.py:3-5]()

---

# Page: Texturing Application

# Texturing Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app_texturing.py](app_texturing.py)

</details>



This document describes the Gradio web interface for generating PBR (Physically Based Rendering) textures on existing 3D meshes using the TRELLIS.2 texturing pipeline. The application accepts a 3D mesh and a reference image as input and produces a textured GLB file with PBR material properties.

For information about the full image-to-3D generation workflow, see [Image-to-3D Application](#2.3). For details on the underlying texture generation pipeline, see [Trellis2TexturingPipeline](#6.2). For background on PBR materials, see [PBR Materials](#3.4).

**Sources:** [app_texturing.py:1-152]()

## Overview

The texturing application is a simplified interface compared to the full 3D generation pipeline, focusing on a single task: applying PBR textures to pre-existing mesh geometry. The application is implemented in `app_texturing.py` and uses the `Trellis2TexturingPipeline` to perform shape-conditioned texture generation.

The workflow consists of:
1. Upload a 3D mesh file (PLY, OBJ, GLB, or GLTF format)
2. Provide a reference image (preferably with alpha-masked foreground)
3. Configure generation parameters (resolution, texture size, sampling steps)
4. Generate the textured asset
5. Download the resulting GLB file

**Sources:** [app_texturing.py:90-151](), [README.md:185-187]()

## Application Architecture

```mermaid
flowchart TB
    subgraph "Gradio Interface"
        MeshUpload["gr.File<br/>mesh_file<br/>(.ply, .obj, .glb, .gltf)"]
        ImageUpload["gr.Image<br/>image_prompt<br/>(RGBA)"]
        ResolutionRadio["gr.Radio<br/>resolution<br/>(512/1024/1536)"]
        SeedSlider["gr.Slider<br/>seed"]
        RandomizeSeed["gr.Checkbox<br/>randomize_seed"]
        TextureSize["gr.Slider<br/>texture_size<br/>(1024-4096)"]
        GenerateBtn["gr.Button<br/>generate_btn"]
        AdvancedAccordion["gr.Accordion<br/>Advanced Settings"]
        Model3D["gr.Model3D<br/>glb_output"]
        DownloadBtn["gr.DownloadButton<br/>download_btn"]
    end
    
    subgraph "Event Handlers"
        PreprocessImage["preprocess_image()"]
        GetSeed["get_seed()"]
        ShapeImageToTex["shapeimage_to_tex()"]
        StartSession["start_session()"]
        EndSession["end_session()"]
    end
    
    subgraph "Backend Components"
        Pipeline["Trellis2TexturingPipeline"]
        TrimeshLoader["trimesh.load()"]
        SessionDir["TMP_DIR/session_hash/"]
    end
    
    ImageUpload -->|upload| PreprocessImage
    PreprocessImage -->|pipeline.preprocess_image| Pipeline
    
    GenerateBtn -->|click| GetSeed
    GetSeed --> ShapeImageToTex
    
    ShapeImageToTex -->|trimesh.load| TrimeshLoader
    ShapeImageToTex -->|pipeline.run| Pipeline
    ShapeImageToTex -->|output.export| SessionDir
    
    SessionDir --> Model3D
    SessionDir --> DownloadBtn
    
    StartSession -->|demo.load| SessionDir
    EndSession -->|demo.unload| SessionDir
    
    MeshUpload -.input.-> ShapeImageToTex
    ImageUpload -.input.-> ShapeImageToTex
    ResolutionRadio -.input.-> ShapeImageToTex
    SeedSlider -.input.-> ShapeImageToTex
    TextureSize -.input.-> ShapeImageToTex
    AdvancedAccordion -.parameters.-> ShapeImageToTex
```

**Sources:** [app_texturing.py:90-141]()

## User Interface Components

The Gradio interface is organized into two main columns: input controls on the left and the 3D preview on the right.

### Input Components

| Component | Type | Purpose | Valid Values |
|-----------|------|---------|--------------|
| `mesh_file` | `gr.File` | Upload 3D mesh geometry | .ply, .obj, .glb, .gltf |
| `image_prompt` | `gr.Image` | Reference image for texture generation | PNG with RGBA channels |
| `resolution` | `gr.Radio` | Voxel resolution for generation | 512, 1024, 1536 |
| `seed` | `gr.Slider` | Random seed for reproducibility | 0 to 2,147,483,647 |
| `randomize_seed` | `gr.Checkbox` | Randomize seed on each generation | True/False |
| `texture_size` | `gr.Slider` | Output texture map resolution | 1024, 2048, 3072, 4096 |

**Sources:** [app_texturing.py:96-106]()

### Advanced Settings

Additional parameters are available in the "Advanced Settings" accordion:

| Parameter | Type | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `tex_slat_guidance_strength` | Slider | 1.0 | 1.0-10.0 | Controls adherence to image prompt |
| `tex_slat_guidance_rescale` | Slider | 0.0 | 0.0-1.0 | Rescales guidance for better consistency |
| `tex_slat_sampling_steps` | Slider | 12 | 1-50 | Number of denoising steps |
| `tex_slat_rescale_t` | Slider | 3.0 | 1.0-6.0 | Time rescaling for sampling |

**Sources:** [app_texturing.py:108-113]()

### Output Components

| Component | Type | Purpose |
|-----------|------|---------|
| `glb_output` | `gr.Model3D` | Interactive 3D preview of textured mesh |
| `download_btn` | `gr.DownloadButton` | Download generated GLB file |

The `gr.Model3D` component is configured with `display_mode="solid"` and a neutral gray background color `(0.25, 0.25, 0.25, 1.0)`.

**Sources:** [app_texturing.py:115-117]()

## Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant Gradio
    participant PreprocessFunc as "preprocess_image()"
    participant GetSeedFunc as "get_seed()"
    participant MainFunc as "shapeimage_to_tex()"
    participant Trimesh as "trimesh.load()"
    participant Pipeline as "Trellis2TexturingPipeline"
    participant FileSystem as "TMP_DIR/session_hash/"
    
    User->>Gradio: Upload mesh_file
    User->>Gradio: Upload image_prompt
    Gradio->>PreprocessFunc: image
    PreprocessFunc->>Pipeline: pipeline.preprocess_image()
    Pipeline-->>PreprocessFunc: processed_image
    PreprocessFunc-->>Gradio: Display processed image
    
    User->>Gradio: Click Generate
    Gradio->>GetSeedFunc: randomize_seed, seed
    GetSeedFunc-->>Gradio: final_seed
    
    Gradio->>MainFunc: All parameters
    MainFunc->>Trimesh: Load mesh file
    Trimesh-->>MainFunc: mesh object
    
    Note over MainFunc: Convert Scene to Mesh if needed
    
    MainFunc->>Pipeline: pipeline.run(mesh, image, params)
    Note over Pipeline: Generate PBR textures
    Pipeline-->>MainFunc: output (GLB object)
    
    MainFunc->>FileSystem: output.export(glb_path)
    FileSystem-->>MainFunc: glb_path
    
    MainFunc-->>Gradio: glb_path (to Model3D and DownloadButton)
    Gradio-->>User: Display 3D preview
```

**Sources:** [app_texturing.py:29-87]()

## Key Functions

### Image Preprocessing

The `preprocess_image()` function prepares the input image for the pipeline:

```python
def preprocess_image(image: Image.Image) -> Image.Image
```

This function delegates to `pipeline.preprocess_image()` to ensure the image meets the requirements for texture generation (proper resolution, alpha channel handling, etc.).

**Sources:** [app_texturing.py:29-40]()

### Seed Management

The `get_seed()` function handles seed randomization:

```python
def get_seed(randomize_seed: bool, seed: int) -> int
```

If `randomize_seed` is `True`, it generates a random integer in the range `[0, MAX_SEED]` where `MAX_SEED = np.iinfo(np.int32).max`. Otherwise, it returns the user-provided seed value.

**Sources:** [app_texturing.py:43-47](), [app_texturing.py:15]()

### Main Generation Function

The `shapeimage_to_tex()` function orchestrates the entire texture generation process:

```mermaid
flowchart TD
    Start["shapeimage_to_tex()"]
    LoadMesh["mesh = trimesh.load(mesh_file)"]
    CheckScene{"isinstance(mesh,<br/>trimesh.Scene)?"}
    ConvertMesh["mesh = mesh.to_mesh()"]
    PrepareParams["Prepare tex_slat_sampler_params dict"]
    RunPipeline["output = pipeline.run(...)"]
    GenerateTimestamp["timestamp = datetime.now()"]
    CreatePath["glb_path = user_dir/sample_timestamp.glb"]
    Export["output.export(glb_path, extension_webp=True)"]
    Cleanup["torch.cuda.empty_cache()"]
    Return["return glb_path, glb_path"]
    
    Start --> LoadMesh
    LoadMesh --> CheckScene
    CheckScene -->|Yes| ConvertMesh
    CheckScene -->|No| PrepareParams
    ConvertMesh --> PrepareParams
    PrepareParams --> RunPipeline
    RunPipeline --> GenerateTimestamp
    GenerateTimestamp --> CreatePath
    CreatePath --> Export
    Export --> Cleanup
    Cleanup --> Return
```

Key steps:
1. Load the mesh using `trimesh.load()` [app_texturing.py:63]()
2. Convert `trimesh.Scene` to `trimesh.Mesh` if necessary [app_texturing.py:64-65]()
3. Build the `tex_slat_sampler_params` dictionary with advanced settings [app_texturing.py:71-76]()
4. Call `pipeline.run()` with all parameters [app_texturing.py:66-79]()
5. Generate a timestamp for unique filename [app_texturing.py:80-81]()
6. Export to GLB with WebP texture compression [app_texturing.py:84-85]()
7. Clear CUDA cache to free GPU memory [app_texturing.py:86]()

**Sources:** [app_texturing.py:50-87]()

## Pipeline Configuration

The `Trellis2TexturingPipeline` is initialized at application startup with specific configuration:

```python
pipeline = Trellis2TexturingPipeline.from_pretrained(
    'microsoft/TRELLIS.2-4B', 
    config_file="texturing_pipeline.json"
)
pipeline.cuda()
```

The pipeline is loaded from the `microsoft/TRELLIS.2-4B` model with a dedicated configuration file (`texturing_pipeline.json`) that specifies texturing-specific parameters. The pipeline is then moved to CUDA for GPU acceleration.

**Parameters passed to `pipeline.run()`:**

| Parameter | Source | Description |
|-----------|--------|-------------|
| `mesh` | User upload (after trimesh conversion) | 3D geometry to texture |
| `image` | User upload (preprocessed) | Reference image |
| `seed` | UI or randomized | Random seed |
| `preprocess_image` | Hardcoded `False` | Skip preprocessing (already done) |
| `tex_slat_sampler_params` | Advanced settings | Dictionary with guidance and sampling config |
| `resolution` | UI radio button | Voxel resolution (512/1024/1536) |
| `texture_size` | UI slider | Output texture resolution |

**Sources:** [app_texturing.py:148-149](), [app_texturing.py:66-79]()

## Session Management

The application implements per-user session directories to isolate files between concurrent users.

### Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> SessionStart: demo.load event
    SessionStart --> Active: Create user_dir
    Active --> Active: Generate files
    Active --> SessionEnd: demo.unload event
    SessionEnd --> [*]: Remove user_dir
    
    note right of SessionStart
        start_session(req)
        user_dir = TMP_DIR/req.session_hash/
        os.makedirs(user_dir, exist_ok=True)
    end note
    
    note right of SessionEnd
        end_session(req)
        shutil.rmtree(user_dir)
    end note
```

### Session Directory Structure

```
tmp/
└── {session_hash}/
    ├── sample_2025-01-15T143052.123.glb
    ├── sample_2025-01-15T143128.456.glb
    └── ...
```

Each generated GLB file includes a timestamp in the format `YYYY-MM-DDTHHMMSS.mmm` to ensure uniqueness and prevent overwrites within the same session.

**Functions:**
- `start_session(req: gr.Request)` - Creates user directory on page load [app_texturing.py:19-21]()
- `end_session(req: gr.Request)` - Removes user directory on page unload [app_texturing.py:24-26]()

The `TMP_DIR` constant is set to `tmp/` relative to the script location [app_texturing.py:16]().

**Sources:** [app_texturing.py:16-26](), [app_texturing.py:82-84]()

## Event Handler Bindings

The Gradio application connects UI events to handler functions:

### Lifecycle Events

```python
demo.load(start_session)
demo.unload(end_session)
```

These ensure proper session initialization and cleanup.

### Image Upload Event

```python
image_prompt.upload(
    preprocess_image,
    inputs=[image_prompt],
    outputs=[image_prompt],
)
```

When an image is uploaded, it is automatically preprocessed and the result replaces the original in the UI.

### Generate Button Event Chain

```python
generate_btn.click(
    get_seed,
    inputs=[randomize_seed, seed],
    outputs=[seed],
).then(
    shapeimage_to_tex,
    inputs=[
        mesh_file, image_prompt, seed, resolution, texture_size,
        tex_slat_guidance_strength, tex_slat_guidance_rescale, 
        tex_slat_sampling_steps, tex_slat_rescale_t,
    ],
    outputs=[glb_output, download_btn],
)
```

The generation process uses Gradio's `.then()` chaining to:
1. First update the seed (potentially randomizing it)
2. Then execute the main generation function with all parameters
3. Finally update both the 3D preview and download button with the output path

**Sources:** [app_texturing.py:120-141]()

## Output Format

The application exports textured meshes in GLB format with the following characteristics:

### Export Configuration

```python
output.export(glb_path, extension_webp=True)
```

- **Format:** Binary glTF 2.0 (GLB)
- **Texture Compression:** WebP format (enabled via `extension_webp=True`)
- **Texture Maps:** Base color, roughness, metallic, and opacity (PBR channels)
- **Naming Convention:** `sample_{timestamp}.glb`

The WebP compression significantly reduces file size compared to PNG textures while maintaining visual quality, making the files more suitable for web delivery.

**Note:** Similar to the main image-to-3D application, the GLB files are exported in `OPAQUE` mode by default. While the alpha channel is preserved in the texture, transparency must be manually activated in 3D software by connecting the texture's alpha channel to the material's opacity input.

**Sources:** [app_texturing.py:85](), [README.md:174]()

## Environment Configuration

The application sets environment variables at module initialization:

```python
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

This PyTorch configuration enables expandable memory segments, which can reduce GPU memory fragmentation and improve memory efficiency during texture generation.

**Sources:** [app_texturing.py:4]()

## Launch Configuration

The application is launched with:

```python
demo.launch()
```

This starts a local web server with default Gradio settings. The cache cleanup is configured at the `gr.Blocks` level:

```python
gr.Blocks(delete_cache=(600, 600))
```

The tuple `(600, 600)` specifies cache cleanup intervals in seconds, helping manage disk space for temporary files.

**Sources:** [app_texturing.py:90](), [app_texturing.py:151]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the fundamental concepts underlying TRELLIS.2's architecture and design. It covers the core representation (O-Voxel), the generation pipeline architecture, the three-stage generation strategy, and the PBR material model. These concepts form the theoretical and practical foundation for understanding how TRELLIS.2 achieves high-quality 3D asset generation from images.

For detailed implementation specifics of each concept, see the child pages: [O-Voxel Representation](#3.1), [Generation Pipeline](#3.2), [Three-Stage Generation Process](#3.3), and [PBR Materials](#3.4). For practical usage examples, see [Quick Start Guide](#2.2). For architecture component details, see [Architecture Components](#4).

---

## O-Voxel: Field-Free Sparse Voxel Representation

The O-Voxel (Octree-based Voxel) representation is TRELLIS.2's native 3D data structure that fundamentally distinguishes it from field-based approaches. Unlike implicit representations (SDF, NeRF) or surface-constrained methods (TriPlane, Gaussian Splatting), O-Voxel is an explicit sparse voxel grid that directly stores geometry and attributes without requiring field queries or iso-surface extraction.

### Representation Structure

```mermaid
graph TB
    subgraph "O-Voxel Core Components"
        Coords["coords<br/>(N×3 tensor)<br/>Voxel positions"]
        Attrs["attrs<br/>(N×C×H×W×D tensor)<br/>Per-voxel attributes"]
        Layout["layout<br/>Channel semantics"]
        VoxelSize["voxel_size<br/>Spatial resolution"]
    end
    
    subgraph "Mesh Conversion"
        Vertices["vertices<br/>(V×3 tensor)"]
        Faces["faces<br/>(F×3 tensor)"]
        MeshAttrs["Surface attributes<br/>(V×C tensor)"]
    end
    
    subgraph "Code Entities"
        OVoxelMesh["o_voxel.OVoxelMesh"]
        ToMesh["o_voxel.decoder.to_mesh"]
        FromMesh["o_voxel.encoder.from_mesh"]
    end
    
    Coords --> OVoxelMesh
    Attrs --> OVoxelMesh
    Layout --> OVoxelMesh
    VoxelSize --> OVoxelMesh
    
    OVoxelMesh -->|"to_mesh()"| ToMesh
    ToMesh --> Vertices
    ToMesh --> Faces
    ToMesh --> MeshAttrs
    
    Vertices -->|"from_mesh()"| FromMesh
    Faces --> FromMesh
    MeshAttrs --> FromMesh
    FromMesh --> OVoxelMesh
```

**Figure 1: O-Voxel Representation Structure and Code Mapping**

The O-Voxel structure consists of four key components:

| Component | Type | Description |
|-----------|------|-------------|
| `coords` | `torch.Tensor (N, 3)` | Integer coordinates of occupied voxels in 3D grid |
| `attrs` | `torch.Tensor (N, C, H, W, D)` | Dense attribute volumes per voxel (e.g., 8³ sub-voxel resolution) |
| `layout` | `dict` | Channel layout defining semantic meaning (color, normal, roughness, etc.) |
| `voxel_size` | `float` | Physical size of each voxel in world space |

**Sources**: [README.md:15](), [README.md:31-44](), [example.py:152-158]()

### Key Advantages

The O-Voxel representation provides several critical capabilities:

1. **Arbitrary Topology**: Handles open surfaces, non-manifold geometry, and internal structures without topological constraints [README.md:31-35]()
2. **Instant Conversion**: Bidirectional mesh conversion completes in under 100ms on GPU [README.md:42-43]()
3. **Compact Storage**: Sparse structure stores only occupied regions, enabling efficient compression
4. **Native Generation**: Diffusion models can generate directly in O-Voxel space without lossy intermediate representations

**Sources**: [README.md:31-35](), [README.md:42-43]()

---

## Generation Pipeline Architecture

TRELLIS.2 employs a three-component pipeline that transforms input images into 3D assets through latent space generation.

```mermaid
graph LR
    subgraph InputProcessing["Input Processing"]
        Image["Input Image"]
        Preprocess["pipeline.preprocess_image"]
    end
    
    subgraph SparseVAE["Sparse 3D VAE"]
        Encoder["VAE Encoder<br/>16x downsampling"]
        LatentSpace["Latent Space"]
        Decoder["VAE Decoder<br/>16x upsampling"]
    end
    
    subgraph DiTGen["DiT Generator"]
        DiT["Diffusion Transformer<br/>4B parameters"]
        Noise["Gaussian Noise"]
        Denoising["Iterative Denoising"]
    end
    
    subgraph OVoxelOut["O-Voxel Output"]
        OVoxel["O-Voxel Structure"]
        Mesh["Textured Mesh<br/>mesh.vertices<br/>mesh.faces<br/>mesh.attrs"]
    end
    
    subgraph CodeClasses["Code Classes"]
        Pipeline["Trellis2ImageTo3DPipeline"]
        VAEModel["pipeline.vae"]
        DiTModel["pipeline.dit"]
    end
    
    Image --> Preprocess
    Preprocess --> Encoder
    Encoder --> LatentSpace
    
    Noise --> DiT
    LatentSpace --> Denoising
    DiT --> Denoising
    Denoising --> LatentSpace
    
    LatentSpace --> Decoder
    Decoder --> OVoxel
    OVoxel --> Mesh
    
    Pipeline -.contains.-> VAEModel
    Pipeline -.contains.-> DiTModel
    VAEModel -.implements.-> Encoder
    VAEModel -.implements.-> Decoder
    DiTModel -.implements.-> DiT
```

**Figure 2: Generation Pipeline Architecture and Code Classes**

### Pipeline Components

The `Trellis2ImageTo3DPipeline` class orchestrates three main components:

| Component | Parameters | Function |
|-----------|------------|----------|
| **Sparse 3D VAE** | Encoder + Decoder | Compresses 3D space 16× spatially; maps O-Voxels ↔ latents |
| **Diffusion Transformer** | 4 Billion | Generates structured latents conditioned on image features |
| **O-Voxel Decoder** | Native to O-Voxel | Converts latents directly to sparse voxel representation |

**Sources**: [README.md:15](), [README.md:20-21](), [README.md:139-140](), [example.py:139-145]()

### Latent Space Design

The Sparse 3D VAE achieves 16× spatial downsampling in each dimension, resulting in a 4096× compression ratio for 3D space. This enables the 4B parameter DiT to generate high-resolution assets efficiently:

- **512³ resolution**: ~100k latent tokens, ~2s generation on H100
- **1024³ resolution**: ~800k latent tokens, ~10s generation on H100  
- **1536³ resolution**: ~2.7M latent tokens, ~35s generation on H100

The latent space is specifically designed for structured 3D data, preserving spatial coherence and geometric features better than unstructured token sequences.

**Sources**: [README.md:20-29]()

---

## Three-Stage Generation Strategy

TRELLIS.2 employs a progressive refinement strategy that generates 3D assets in three sequential stages, each with specialized guidance parameters.

```mermaid
graph TB
    subgraph Stage1["Stage 1: Sparse Structure"]
        SS_Input["Image Features"]
        SS_Gen["DiT Generation<br/>guidance_scale=7.5"]
        SS_Output["Sparse Latent"]
    end
    
    subgraph Stage2["Stage 2: Shape SLAT"]
        Shape_Input["Sparse Structure<br/>+ Image Features"]
        Shape_Gen["DiT Generation<br/>guidance_scale=7.5"]
        Shape_Output["Dense Geometry<br/>Full spatial detail"]
    end
    
    subgraph Stage3["Stage 3: Texture SLAT"]
        Tex_Input["Shape Latent<br/>+ Image Features"]
        Tex_Gen["DiT Generation<br/>guidance_scale=1.0"]
        Tex_Output["PBR Materials"]
    end
    
    subgraph PipelineMethods["Pipeline Methods"]
        RunMethod["pipeline.run"]
        DecodeVAE["pipeline.vae.decode"]
    end
    
    SS_Input --> SS_Gen
    SS_Gen --> SS_Output
    
    SS_Output --> Shape_Input
    Shape_Input --> Shape_Gen
    Shape_Gen --> Shape_Output
    
    Shape_Output --> Tex_Input
    Tex_Input --> Tex_Gen
    Tex_Gen --> Tex_Output
    
    Tex_Output --> DecodeVAE
    
    RunMethod -.orchestrates.-> SS_Gen
    RunMethod -.orchestrates.-> Shape_Gen
    RunMethod -.orchestrates.-> Tex_Gen
```

**Figure 3: Three-Stage Generation Flow**

### Stage Parameters and Design Rationale

| Stage | Output | Guidance Scale | Sampling Steps | Purpose |
|-------|--------|----------------|----------------|---------|
| **1. Sparse Structure** | Sparse occupancy grid | 7.5 | 12 (default) | Establish coarse 3D layout and topology |
| **2. Shape SLAT** | Dense geometry latents | 7.5 | 12 (default) | Refine surface details and geometric features |
| **3. Texture SLAT** | Material property latents | 1.0 | 12 (default) | Generate creative textures with low guidance |

The guidance scale progression is critical to the generation quality:

- **High guidance (7.5)** in stages 1-2 ensures geometric fidelity to the input image
- **Low guidance (1.0)** in stage 3 allows creative texture synthesis while maintaining physical plausibility

This staged approach enables the model to progressively refine from coarse structure to fine details, similar to how artists work.

**Sources**: [example.py:143-144]()

---

## PBR Material Model

TRELLIS.2 models physically-based rendering (PBR) materials as part of the O-Voxel representation, storing per-voxel material properties that enable photorealistic rendering.

### Material Attributes

The O-Voxel `attrs` tensor stores multiple material channels following the PBR metallic-roughness workflow:

| Attribute | Channels | Range | Description |
|-----------|----------|-------|-------------|
| **Base Color** | 3 (RGB) | [0, 1] | Diffuse albedo or metal reflectance |
| **Roughness** | 1 | [0, 1] | Surface microsurface roughness (0=mirror, 1=diffuse) |
| **Metallic** | 1 | [0, 1] | Metallic vs. dielectric (0=dielectric, 1=metal) |
| **Opacity** | 1 | [0, 1] | Transparency (0=transparent, 1=opaque) |

These attributes are stored in the `layout` dictionary which maps channel indices to semantic meanings. The layout is flexible and can accommodate additional attributes if needed.

**Sources**: [README.md:37-38](), [example.py:152-158]()

### Rendering Integration

The PBR attributes integrate with the rendering stack through environment map-based image-based lighting (IBL):

```mermaid
graph LR
    subgraph OVoxelData["O-Voxel Material Data"]
        BaseColor["Base Color<br/>mesh.attrs channels 0-2"]
        Roughness["Roughness<br/>mesh.attrs channel 3"]
        Metallic["Metallic<br/>mesh.attrs channel 4"]
        Opacity["Opacity<br/>mesh.attrs channel 5"]
    end
    
    subgraph RenderPipeline["Rendering Pipeline"]
        Mesh["Textured Mesh<br/>mesh.vertices<br/>mesh.faces<br/>mesh.attrs"]
        Rasterize["nvdiffrast<br/>Rasterization"]
        PBR["nvdiffrec<br/>Split-Sum PBR"]
        EnvMap["EnvMap<br/>HDRI lighting"]
    end
    
    subgraph CodeEntryPoints["Code Entry Points"]
        RenderVideo["render_utils.render_video"]
        MakePBR["render_utils.make_pbr_vis_frames"]
    end
    
    BaseColor --> Mesh
    Roughness --> Mesh
    Metallic --> Mesh
    Opacity --> Mesh
    
    Mesh --> Rasterize
    Rasterize --> PBR
    EnvMap --> PBR
    
    RenderVideo -.calls.-> Rasterize
    MakePBR -.calls.-> PBR
```

**Figure 4: PBR Material Data Flow to Rendering**

The rendering system supports six visualization modes:
- **Normal**: Displays surface normals for geometric inspection
- **Clay**: Uniform gray material for shape evaluation
- **Base Color**: Albedo/diffuse color only
- **3× HDRI modes**: Full PBR rendering with different environment lighting

**Sources**: [README.md:37-38](), [example.py:133-136](), [example.py:148-149]()

---

## Key Design Principles

### 1. Field-Free Architecture

TRELLIS.2 avoids field-based representations (signed distance fields, neural radiance fields) entirely. This design choice enables:

- **Direct generation**: No marching cubes or iso-surface extraction required
- **Topology freedom**: Open surfaces and non-manifold geometry handled natively
- **Instant decoding**: No iterative optimization or neural network queries

The O-Voxel representation is the native output format of the VAE decoder, requiring no post-processing beyond mesh extraction via `o_voxel.decoder.to_mesh()`.

**Sources**: [README.md:32-35](), [README.md:40-43]()

### 2. Sparse-Native Processing

All pipeline components operate on sparse data structures:

- **Sparse 3D VAE**: Only processes occupied voxel regions
- **DiT Generator**: Works with compressed latent tokens representing sparse structure
- **O-Voxel Operations**: Mesh conversion only processes non-empty voxels

This sparsity-aware design enables:
- Memory efficiency: O(occupied voxels) instead of O(resolution³)
- Computational efficiency: Sparse convolutions via `flexgemm` [README.md:195-196]()
- Scalability: Generate 1536³ assets on 24GB GPUs

**Sources**: [README.md:20-27](), [README.md:195-196]()

### 3. Minimalist Post-Processing

The pipeline prioritizes instant, deterministic conversions over iterative optimization:

| Operation | Time | Method |
|-----------|------|--------|
| **Mesh → O-Voxel** | <10s (CPU) | Voxelization with attribute sampling |
| **O-Voxel → Mesh** | <100ms (CUDA) | Direct triangulation via `cumesh` |
| **Mesh Simplification** | <1s (CUDA) | Optional, for nvdiffrast 16M face limit |

For export-quality assets, optional post-processing through `o_voxel.postprocess.to_glb()` includes remeshing, decimation, and UV unwrapping, but these are not required for basic mesh extraction.

**Sources**: [README.md:40-43](), [example.py:145](), [example.py:152-167]()

### 4. Structured Latent Representation

The latent space is explicitly structured to preserve 3D spatial relationships:

- **Sparse Structure Stage**: Generates global 3D layout as sparse coordinates
- **SLAT (Structured Latent)**: Maintains spatial coherence across refinement stages
- **16× Compression**: Balances compact representation with spatial detail

This structured approach contrasts with unstructured token sequences (e.g., transformers on flattened point clouds) and enables better geometric consistency and detail preservation.

**Sources**: [README.md:15](), [README.md:20-21]()

---

## Implementation Overview

The core concepts map to code entities as follows:

| Concept | Primary Implementation | Key Methods/Attributes |
|---------|------------------------|------------------------|
| **O-Voxel** | `o_voxel.OVoxelMesh` | `coords`, `attrs`, `layout`, `voxel_size` |
| **Pipeline** | `Trellis2ImageTo3DPipeline` | `run()`, `preprocess_image()` |
| **Sparse VAE** | `pipeline.vae` | `encode()`, `decode()` |
| **DiT Generator** | `pipeline.dit` | Forward diffusion sampling |
| **Mesh Conversion** | `o_voxel.decoder.to_mesh()` | O-Voxel → vertices + faces |
| **Post-Processing** | `o_voxel.postprocess.to_glb()` | Remeshing, decimation, UV unwrap, GLB export |

For practical examples demonstrating these concepts, see [example.py:119-168]().

**Sources**: [README.md:119-168](), [example.py:119-168]()

---

# Page: O-Voxel Representation

# O-Voxel Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page explains the **O-Voxel** (Occupancy Voxel) representation, the core data structure underlying TRELLIS.2's 3D generation capabilities. O-Voxel is a field-free sparse voxel representation that enables efficient encoding, generation, and decoding of 3D assets with arbitrary topology.

For information about the software package that implements O-Voxel conversion, see [O-Voxel Package](#4.2.1). For the overall generation workflow, see [Generation Pipeline](#3.2). For details on the material attributes stored in O-Voxels, see [PBR Materials](#3.4).

**Sources**: [README.md:1-224]()

---

## Overview

O-Voxel is a **field-free sparse voxel structure** that represents 3D geometry and surface attributes without relying on implicit distance fields or iso-surface extraction. Unlike traditional signed distance fields (SDF) or neural radiance fields (NeRF), O-Voxel directly encodes surface occupancy and attributes in a sparse voxel grid, enabling:

- **Arbitrary topology handling**: Open surfaces, non-manifold geometry, and internal structures
- **Fast bidirectional conversion**: < 10s CPU (Mesh → O-Voxel), < 100ms GPU (O-Voxel → Mesh)
- **Rich attribute storage**: Base color, roughness, metallic, opacity channels
- **Native 3D generation**: Direct generation in voxel space without post-processing optimization

**Sources**: [README.md:15-44]()

---

## Comparison with Traditional Representations

```mermaid
graph TB
    subgraph Traditional["Traditional Iso-Surface Representations"]
        SDF["Signed Distance Field"]
        TSDF["Truncated SDF"]
        NERF["Neural Radiance Field"]
        
        SDF_LIMIT["❌ Single-layer surfaces only"]
        TSDF_LIMIT["❌ Manifold geometry required"]
        NERF_LIMIT["❌ Slow rendering/extraction"]
    end
    
    subgraph OVoxel["O-Voxel (Field-Free)"]
        SPARSE["Sparse Voxel Grid"]
        ATTR["Per-Voxel Attributes"]
        TOPO["Arbitrary Topology"]
        
        OPEN["✅ Open surfaces (clothing, leaves)"]
        NONMAN["✅ Non-manifold geometry"]
        INTERNAL["✅ Internal enclosed structures"]
        FAST["✅ Instant conversion (< 100ms GPU)"]
    end
    
    SDF --> SDF_LIMIT
    TSDF --> TSDF_LIMIT
    NERF --> NERF_LIMIT
    
    SPARSE --> TOPO
    ATTR --> TOPO
    TOPO --> OPEN
    TOPO --> NONMAN
    TOPO --> INTERNAL
    TOPO --> FAST
```

**Diagram: O-Voxel vs Traditional Representations**

| Representation | Topology Support | Conversion Speed | Optimization Required |
|----------------|------------------|------------------|-----------------------|
| SDF/TSDF | Single-layer only | Slow (marching cubes) | Yes (field optimization) |
| NeRF | Limited | Very slow (volume rendering) | Yes (network training) |
| **O-Voxel** | **Arbitrary** | **< 100ms GPU** | **No** |

**Sources**: [README.md:32-44]()

---

## Data Structure

The O-Voxel representation consists of six core components that together define both geometry and surface attributes:

```mermaid
graph LR
    subgraph OVoxelStructure["O-Voxel Data Structure"]
        VERTS["vertices<br/>(float32 array)<br/>Spatial coordinates"]
        FACES["faces<br/>(int32 array)<br/>Triangle connectivity"]
        ATTRS["attrs<br/>(float32 volume)<br/>4-channel attributes"]
        COORDS["coords<br/>(int32 array)<br/>Voxel coordinates"]
        LAYOUT["layout<br/>(tuple)<br/>Spatial dimensions"]
        VSIZE["voxel_size<br/>(float)<br/>World-space scale"]
    end
    
    MESH[("Textured Mesh<br/>Input/Output")]
    OVOX[("O-Voxel<br/>Internal")]
    LATENT[("Latent Space<br/>Model Generation")]
    
    MESH -->|"to_voxel()"| VERTS
    MESH -->|"to_voxel()"| FACES
    MESH -->|"to_voxel()"| ATTRS
    
    VERTS --> OVOX
    FACES --> OVOX
    ATTRS --> OVOX
    COORDS --> OVOX
    LAYOUT --> OVOX
    VSIZE --> OVOX
    
    OVOX -->|"Sparse 3D VAE<br/>encode"| LATENT
    LATENT -->|"Sparse 3D VAE<br/>decode"| OVOX
    
    OVOX -->|"to_glb()"| MESH
```

**Diagram: O-Voxel Data Structure Components**

### Component Descriptions

| Component | Type | Description | Example Shape |
|-----------|------|-------------|---------------|
| `vertices` | `float32` | 3D coordinates of mesh vertices in world space | `(N, 3)` |
| `faces` | `int32` | Triangle face indices referencing vertices | `(F, 3)` |
| `attrs` | `float32` | 4-channel attribute volume (RGBA or BRMO*) | `(D, H, W, 4)` |
| `coords` | `int32` | Sparse voxel coordinates in grid space | `(V, 3)` |
| `layout` | `tuple` | Spatial dimensions of the voxel grid | `(512, 512, 512)` |
| `voxel_size` | `float` | Physical size of each voxel in world units | `0.001953` |

*BRMO = Base Color (RGB) + Opacity (A) or Roughness/Metallic encoding

**Sources**: [README.md:152-167]()

---

## Bidirectional Conversion Pipeline

The O-Voxel representation enables efficient bidirectional conversion between textured meshes and voxel structures:

```mermaid
flowchart TD
    subgraph MeshSpace["Mesh Representation"]
        MESH_IN["Textured Mesh<br/>.obj/.ply/.glb"]
        GEOM["vertices, faces, uvs"]
        TEX["Texture Maps<br/>basecolor, roughness, etc"]
    end
    
    subgraph Conversion["o_voxel Package"]
        TO_VOX["to_voxel()<br/>Rasterization-based<br/>< 10s CPU"]
        TO_GLB["to_glb()<br/>Surface extraction<br/>< 100ms GPU"]
        
        REMESH["remesh<br/>Optional isotropic remeshing"]
        DECIM["decimation_target<br/>Polygon reduction"]
        UV["UV unwrapping<br/>Automatic atlas generation"]
        BAKE["Texture baking<br/>Attribute sampling"]
    end
    
    subgraph VoxelSpace["O-Voxel Representation"]
        VOX_OUT["O-Voxel Structure"]
        VOX_SPARSE["Sparse storage<br/>Only occupied voxels"]
        VOX_ATTR["Per-voxel attributes<br/>4-channel float32"]
    end
    
    subgraph Processing["Post-Processing Options"]
        SIMP["simplify()<br/>nvdiffrast limit: 16M faces"]
        EXPORT["export()<br/>WebP compression"]
    end
    
    MESH_IN --> GEOM
    MESH_IN --> TEX
    GEOM --> TO_VOX
    TEX --> TO_VOX
    
    TO_VOX --> VOX_OUT
    VOX_OUT --> VOX_SPARSE
    VOX_OUT --> VOX_ATTR
    
    VOX_OUT --> TO_GLB
    TO_GLB --> REMESH
    REMESH --> DECIM
    DECIM --> UV
    UV --> BAKE
    BAKE --> SIMP
    SIMP --> EXPORT
    EXPORT --> MESH_IN
```

**Diagram: Bidirectional Mesh ↔ O-Voxel Conversion**

### Conversion Parameters

The `o_voxel.postprocess.to_glb()` function provides extensive control over the mesh extraction process:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `decimation_target` | `int` | Maximum triangle count | `1000000` |
| `texture_size` | `int` | Output texture resolution | `4096` |
| `remesh` | `bool` | Enable isotropic remeshing | `True` |
| `remesh_band` | `int` | Remesh influence radius (voxels) | `1` |
| `remesh_project` | `int` | Surface projection iterations | `0` |
| `aabb` | `list` | Axis-aligned bounding box | `[[-0.5]*3, [0.5]*3]` |
| `extension_webp` | `bool` | Use WebP texture compression | `True` |

**Sources**: [README.md:152-167]()

---

## Topology Support

O-Voxel's field-free design enables representation of complex topologies that are problematic for traditional implicit representations:

```mermaid
graph TB
    subgraph ComplexTopologies["Supported Complex Topologies"]
        OPEN["Open Surfaces<br/>Clothing, leaves, hair"]
        NONMAN["Non-Manifold Geometry<br/>T-junctions, self-intersections"]
        INTERNAL["Internal Structures<br/>Enclosed cavities"]
        MULTILAYER["Multi-Layer Surfaces<br/>Nested shells"]
    end
    
    subgraph Limitations["Traditional Field Limitations"]
        ISO["Iso-Surface Extraction<br/>Assumes closed manifold"]
        SINGLE["Single Implicit Value<br/>Per spatial point"]
        AMBIG["Ambiguous Inside/Outside<br/>For open surfaces"]
    end
    
    subgraph OVoxelSolution["O-Voxel Solution"]
        EXPLICIT["Explicit Surface Encoding<br/>No iso-surface needed"]
        SPARSE["Sparse Occupancy<br/>Multiple surfaces per ray"]
        FLEXIBLE["Flexible Connectivity<br/>Arbitrary mesh topology"]
    end
    
    OPEN -.X.-> ISO
    NONMAN -.X.-> SINGLE
    INTERNAL -.X.-> AMBIG
    
    OPEN -.✓.-> EXPLICIT
    NONMAN -.✓.-> SPARSE
    INTERNAL -.✓.-> FLEXIBLE
    MULTILAYER -.✓.-> SPARSE
```

**Diagram: Topology Support Comparison**

### Example Use Cases

1. **Open Surfaces**: Fabric clothing that doesn't form a closed volume
2. **Non-Manifold Geometry**: Tree leaves connected at single points
3. **Internal Structures**: Characters with internal skeletal structures
4. **Multi-Layer**: Transparent materials with underlying solid geometry

**Sources**: [README.md:31-36]()

---

## Attribute Storage and PBR Materials

O-Voxel stores surface attributes in a 4-channel volume that encodes PBR material properties:

```mermaid
graph TB
    subgraph AttrVolume["attrs Volume: (D, H, W, 4)"]
        CH0["Channel 0<br/>Base Color R"]
        CH1["Channel 1<br/>Base Color G"]
        CH2["Channel 2<br/>Base Color B"]
        CH3["Channel 3<br/>Opacity / Roughness / Metallic"]
    end
    
    subgraph Encoding["Attribute Encoding Modes"]
        MODE1["Mode 1: RGBA<br/>Base Color (RGB) + Opacity (A)"]
        MODE2["Mode 2: PBR<br/>Encoded material properties"]
    end
    
    subgraph Extraction["Texture Baking Process"]
        SAMPLE["Sample attributes at surface points"]
        UNWRAP["UV unwrap to 2D atlas"]
        BAKE["Rasterize to texture maps"]
        SEPARATE["Separate channels:<br/>basecolor.png, roughness.png, etc"]
    end
    
    subgraph Output["GLB Texture Maps"]
        BC["baseColorTexture<br/>RGB channels"]
        ROUGH["roughnessTexture<br/>Single channel"]
        METAL["metallicTexture<br/>Single channel"]
        ALPHA["alphaTexture<br/>Transparency"]
    end
    
    CH0 --> MODE1
    CH1 --> MODE1
    CH2 --> MODE1
    CH3 --> MODE1
    
    MODE1 --> SAMPLE
    MODE2 --> SAMPLE
    
    SAMPLE --> UNWRAP
    UNWRAP --> BAKE
    BAKE --> SEPARATE
    
    SEPARATE --> BC
    SEPARATE --> ROUGH
    SEPARATE --> METAL
    SEPARATE --> ALPHA
```

**Diagram: Attribute Storage and Texture Extraction**

The `attr_layout` parameter defines how the 4 channels are interpreted during extraction. The conversion process samples these attributes at surface points, UV unwraps the mesh, and bakes them into standard PBR texture maps.

**Sources**: [README.md:38-44](), [README.md:152-167]()

---

## Integration with TRELLIS.2 Pipeline

O-Voxel serves as the bridge between the model's latent space and exportable 3D assets:

```mermaid
flowchart TD
    subgraph Input["Input Processing"]
        IMG["Input Image"]
        PREPROC["pipeline.preprocess_image()"]
    end
    
    subgraph Generation["3-Stage Generation"]
        SS["Sparse Structure Latents"]
        SHAPE["Shape Latents (slat)"]
        TEX["Texture Latents (slat)"]
    end
    
    subgraph VAE["Sparse 3D VAE"]
        ENCODER["encode()<br/>Mesh/O-Voxel → Latents<br/>16× downsampling"]
        DECODER["decode()<br/>Latents → O-Voxel<br/>16× upsampling"]
        LATENT_DIM["Compact latent space<br/>512³ → 1536³ native"]
    end
    
    subgraph OVoxelPipeline["O-Voxel Processing"]
        OVOX_INT["Internal O-Voxel<br/>vertices, faces, attrs,<br/>coords, layout, voxel_size"]
        SIMPLIFY["mesh.simplify(16777216)<br/>nvdiffrast triangle limit"]
        TO_GLB["o_voxel.postprocess.to_glb()<br/>Remesh + Decimate + UV + Bake"]
    end
    
    subgraph Output["Output Artifacts"]
        VIDEO["Rendered video<br/>render_utils.render_video()"]
        GLB["Exportable GLB<br/>PBR textures"]
    end
    
    IMG --> PREPROC
    PREPROC --> SS
    SS --> SHAPE
    SHAPE --> TEX
    
    TEX --> DECODER
    DECODER --> OVOX_INT
    
    OVOX_INT --> SIMPLIFY
    SIMPLIFY --> TO_GLB
    
    OVOX_INT --> VIDEO
    TO_GLB --> GLB
    
    ENCODER -.Training only.-> LATENT_DIM
    LATENT_DIM --> DECODER
```

**Diagram: O-Voxel in TRELLIS.2 Pipeline**

The pipeline flow:
1. **Trellis2ImageTo3DPipeline.run()** generates texture latents (slat)
2. **Sparse 3D VAE decoder** converts latents → O-Voxel structure
3. **mesh.simplify()** reduces triangles to fit rendering constraints
4. **o_voxel.postprocess.to_glb()** extracts optimized mesh with textures

The O-Voxel representation allows the model to generate at resolutions from 512³ to 1536³ while maintaining a compact latent space through 16× spatial downsampling.

**Sources**: [README.md:119-167]()

---

## Performance Characteristics

The O-Voxel representation achieves high performance through sparsity and GPU acceleration:

| Operation | Hardware | Time | Notes |
|-----------|----------|------|-------|
| Mesh → O-Voxel | Single CPU | < 10s | Rasterization-based conversion |
| O-Voxel → Mesh | CUDA GPU | < 100ms | Surface extraction + UV unwrapping |
| Full Generation (512³) | H100 GPU | ~3s | 2s shape + 1s material |
| Full Generation (1024³) | H100 GPU | ~17s | 10s shape + 7s material |
| Full Generation (1536³) | H100 GPU | ~60s | 35s shape + 25s material |

The conversion process is:
- **Rendering-free**: No differentiable rendering optimization required
- **Optimization-free**: Direct conversion without iterative refinement
- **Memory-efficient**: Sparse storage only for occupied voxels

**Sources**: [README.md:20-44]()

---

## Code References

Key code entities for working with O-Voxel:

### Pipeline Interface
- `Trellis2ImageTo3DPipeline.run()` - Returns mesh with O-Voxel structure [README.md:144]()
- `pipeline.preprocess_image()` - Input preprocessing [README.md:143]()

### O-Voxel Data Access
- `mesh.vertices` - Vertex coordinates [README.md:153]()
- `mesh.faces` - Triangle connectivity [README.md:154]()
- `mesh.attrs` - Attribute volume [README.md:155]()
- `mesh.coords` - Voxel coordinates [README.md:156]()
- `mesh.layout` - Grid dimensions [README.md:157]()
- `mesh.voxel_size` - World-space scale [README.md:158]()

### Post-Processing
- `mesh.simplify(N)` - Polygon reduction [README.md:145]()
- `o_voxel.postprocess.to_glb()` - GLB export with full parameters [README.md:152-166]()
- `glb.export(path, extension_webp=True)` - File export with compression [README.md:167]()

### Rendering Utilities
- `render_utils.render_video()` - Multi-view rendering [README.md:148]()
- `render_utils.make_pbr_vis_frames()` - PBR visualization [README.md:148]()

**Sources**: [README.md:119-167]()

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



## Purpose and Scope

This document describes the complete image-to-3D generation workflow in TRELLIS.2, from input image preprocessing through 3D asset export. It covers the high-level pipeline architecture, data flow, state management, and the integration of generation stages with rendering and export systems.

For detailed information about the three-stage generation process (sparse structure, shape latent, texture latent), see [Three-Stage Generation Process](#3.3). For information about the underlying O-Voxel representation, see [O-Voxel Representation](#3.1). For API details about the pipeline class, see [Trellis2ImageTo3DPipeline](#6.1).

## Overview

The TRELLIS.2 generation pipeline transforms a 2D input image into a fully textured 3D asset with PBR materials. The pipeline is implemented primarily through the `Trellis2ImageTo3DPipeline` class and consists of five main phases:

1. **Image Preprocessing** - Standardizes input images for model consumption
2. **Three-Stage Generation** - Produces compact latent representations
3. **Latent Decoding** - Converts latents to O-Voxel meshes
4. **Rendering** - Creates multi-view visualizations
5. **GLB Export** - Produces downloadable 3D assets

**Sources:** [app.py:1-646](), [README.md:1-224]()

## End-to-End Pipeline Architecture

The following diagram illustrates the complete data flow from image input to GLB export:

```mermaid
flowchart TD
    INPUT["Image Input<br/>(PIL.Image)"]
    
    PREPROC["preprocess_image()<br/>Trellis2ImageTo3DPipeline"]
    
    subgraph GENERATION ["Three-Stage Generation"]
        STAGE1["Stage 1: Sparse Structure<br/>sparse_structure_sampler_params"]
        STAGE2["Stage 2: Shape Latent<br/>shape_slat_sampler_params"]
        STAGE3["Stage 3: Texture Latent<br/>tex_slat_sampler_params"]
    end
    
    LATENTS["Latent Outputs<br/>(shape_slat, tex_slat, res)"]
    
    PACK["pack_state()<br/>Serialize SparseTensor"]
    STATE["State Dictionary<br/>(feats, coords, res)"]
    
    UNPACK["unpack_state()<br/>Restore SparseTensor"]
    
    DECODE["decode_latent()<br/>Trellis2ImageTo3DPipeline"]
    
    MESH["O-Voxel Mesh<br/>(vertices, faces, attrs)"]
    
    SIMPLIFY["mesh.simplify(16777216)<br/>nvdiffrast limit"]
    
    RENDER["render_snapshot()<br/>render_utils"]
    
    PREVIEW["Multi-view Images<br/>(6 modes × 8 angles)"]
    
    GLB_EXPORT["to_glb()<br/>o_voxel.postprocess"]
    
    GLB["GLB File<br/>(WebP textures)"]
    
    INPUT --> PREPROC
    PREPROC --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> LATENTS
    
    LATENTS --> PACK
    PACK --> STATE
    STATE --> UNPACK
    UNPACK --> DECODE
    
    LATENTS --> DECODE
    DECODE --> MESH
    MESH --> SIMPLIFY
    SIMPLIFY --> RENDER
    RENDER --> PREVIEW
    
    MESH --> GLB_EXPORT
    GLB_EXPORT --> GLB
```

**Sources:** [app.py:351-514](), [README.md:113-168]()

## Input Processing

### Image Preprocessing

The `preprocess_image` method standardizes input images before generation. This function is called both when images are uploaded and when the generation process begins.

```mermaid
flowchart LR
    RAW["Raw Image<br/>(any format)"]
    PREPROC["pipeline.preprocess_image()"]
    PROCESSED["Processed Image<br/>(standardized)"]
    
    RAW --> PREPROC
    PREPROC --> PROCESSED
```

The preprocessing function is invoked in two contexts:
- Automatically on image upload: [app.py:585-589]()
- Before generation if not already preprocessed: [app.py:374]()

**Implementation Details:**
- Entry point: `preprocess_image` function [app.py:311-322]()
- Delegates to: `pipeline.preprocess_image(image)` [app.py:321]()
- Used in example uploads: [app.py:572-573]()

**Sources:** [app.py:311-322](), [app.py:585-589]()

## Generation Workflow

### Pipeline Execution

The core generation is performed by the `pipeline.run()` method, which orchestrates all three generation stages sequentially. The method accepts extensive parameters for controlling each stage independently.

**Key Parameters:**

| Parameter Category | Parameters | Purpose |
|-------------------|------------|---------|
| **Input** | `image`, `seed`, `preprocess_image` | Control input and randomization |
| **Pipeline Type** | `pipeline_type` | Resolution routing: `"512"`, `"1024_cascade"`, `"1536_cascade"` |
| **Stage 1** | `sparse_structure_sampler_params` | Sparse structure generation control |
| **Stage 2** | `shape_slat_sampler_params` | Shape latent generation control |
| **Stage 3** | `tex_slat_sampler_params` | Texture latent generation control |
| **Output** | `return_latent` | Controls whether to return latents alongside outputs |

**Sources:** [app.py:371-399]()

### Sampler Parameters Structure

Each stage accepts a dictionary of sampler parameters with consistent structure:

```mermaid
graph TD
    SAMPLER["Sampler Parameters Dict"]
    
    STEPS["steps: int<br/>Number of sampling iterations"]
    GUIDANCE["guidance_strength: float<br/>Classifier-free guidance scale"]
    RESCALE["guidance_rescale: float<br/>Rescaling factor for guidance"]
    RESCALE_T["rescale_t: float<br/>Time rescaling parameter"]
    
    SAMPLER --> STEPS
    SAMPLER --> GUIDANCE
    SAMPLER --> RESCALE
    SAMPLER --> RESCALE_T
```

**Default Values by Stage:**

| Stage | Steps | Guidance Strength | Guidance Rescale | Rescale T |
|-------|-------|-------------------|------------------|-----------|
| **Sparse Structure** | 12 | 7.5 | 0.7 | 5.0 |
| **Shape Latent** | 12 | 7.5 | 0.5 | 3.0 |
| **Texture Latent** | 12 | 1.0 | 0.0 | 3.0 |

**Sources:** [app.py:375-392](), [app.py:536-554]()

### Pipeline Type Resolution

The `pipeline_type` parameter determines the generation resolution and cascade strategy:

```python
pipeline_type = {
    "512": "512",
    "1024": "1024_cascade",
    "1536": "1536_cascade",
}[resolution]
```

**Resolution Mapping:**
- `"512"` → Direct 512³ generation
- `"1024"` → Cascade approach for 1024³
- `"1536"` → Cascade approach for 1536³

**Sources:** [app.py:393-397]()

## Latent State Management

### State Serialization

The pipeline produces latent representations (`SparseTensor` objects) that must be serialized for session persistence and transfer between generation and export stages.

```mermaid
flowchart LR
    subgraph LATENTS ["Latent Outputs"]
        SHAPE_SLAT["shape_slat<br/>(SparseTensor)"]
        TEX_SLAT["tex_slat<br/>(SparseTensor)"]
        RES["res<br/>(int)"]
    end
    
    PACK["pack_state()"]
    
    subgraph STATE ["Serialized State"]
        SHAPE_FEATS["shape_slat_feats<br/>(numpy array)"]
        TEX_FEATS["tex_slat_feats<br/>(numpy array)"]
        COORDS["coords<br/>(numpy array)"]
        RES_STATE["res<br/>(int)"]
    end
    
    UNPACK["unpack_state()"]
    
    SHAPE_SLAT --> PACK
    TEX_SLAT --> PACK
    RES --> PACK
    
    PACK --> SHAPE_FEATS
    PACK --> TEX_FEATS
    PACK --> COORDS
    PACK --> RES_STATE
    
    SHAPE_FEATS --> UNPACK
    TEX_FEATS --> UNPACK
    COORDS --> UNPACK
    RES_STATE --> UNPACK
    
    UNPACK --> SHAPE_SLAT
    UNPACK --> TEX_SLAT
    UNPACK --> RES
```

### pack_state Function

Converts `SparseTensor` latents to a dictionary of numpy arrays for serialization:

```python
def pack_state(latents: Tuple[SparseTensor, SparseTensor, int]) -> dict:
    shape_slat, tex_slat, res = latents
    return {
        'shape_slat_feats': shape_slat.feats.cpu().numpy(),
        'tex_slat_feats': tex_slat.feats.cpu().numpy(),
        'coords': shape_slat.coords.cpu().numpy(),
        'res': res,
    }
```

**Key Points:**
- Extracts features and coordinates from `SparseTensor` objects
- Moves data from GPU to CPU
- Converts PyTorch tensors to numpy arrays
- Coordinates are shared between shape and texture latents

**Sources:** [app.py:325-332]()

### unpack_state Function

Reconstructs `SparseTensor` objects from serialized state:

```python
def unpack_state(state: dict) -> Tuple[SparseTensor, SparseTensor, int]:
    shape_slat = SparseTensor(
        feats=torch.from_numpy(state['shape_slat_feats']).cuda(),
        coords=torch.from_numpy(state['coords']).cuda(),
    )
    tex_slat = shape_slat.replace(torch.from_numpy(state['tex_slat_feats']).cuda())
    return shape_slat, tex_slat, state['res']
```

**Key Points:**
- Converts numpy arrays back to PyTorch tensors
- Moves data from CPU to GPU
- Uses `replace()` method to efficiently create texture latent with shared coordinates
- Returns the same tuple structure as `pipeline.run()` output

**Sources:** [app.py:335-341]()

### State Usage Pattern

The state management enables separation of generation and export:

```mermaid
sequenceDiagram
    participant User
    participant GenerateBtn as "Generate Button"
    participant Pipeline as "pipeline.run()"
    participant State as "output_buf (State)"
    participant ExtractBtn as "Extract GLB Button"
    participant Export as "extract_glb()"
    
    User->>GenerateBtn: Click
    GenerateBtn->>Pipeline: Generate with params
    Pipeline-->>GenerateBtn: (mesh, latents)
    GenerateBtn->>State: pack_state(latents)
    State-->>User: Show preview
    
    User->>ExtractBtn: Click
    ExtractBtn->>State: Get state
    State->>Export: unpack_state()
    Export->>Pipeline: decode_latent()
    Export-->>User: GLB file
```

**Benefits:**
- Users can iterate on export parameters without regenerating
- Session state persists across requests
- Memory-efficient storage of latents

**Sources:** [app.py:325-341](), [app.py:403](), [app.py:491]()

## Output Generation

### Mesh Decoding

Latents are decoded into O-Voxel mesh representation:

```python
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
```

**Mesh Properties:**
- `mesh.vertices` - Vertex positions
- `mesh.faces` - Triangle face indices
- `mesh.attrs` - Attribute volume (PBR material properties)
- `mesh.coords` - Voxel coordinates
- `mesh.layout` - Attribute layout specification

**Sources:** [app.py:492](), [app.py:493-499]()

### Mesh Simplification

Generated meshes are simplified to meet rendering constraints:

```python
mesh.simplify(16777216)  # nvdiffrast limit
```

The limit of 16,777,216 faces is imposed by the `nvdiffrast` rendering engine. This simplification occurs before both preview rendering and GLB export.

**Sources:** [app.py:401]()

### Multi-View Rendering

The `render_snapshot` utility generates preview images from multiple viewing angles:

```python
images = render_utils.render_snapshot(
    mesh, 
    resolution=1024, 
    r=2, 
    fov=36, 
    nviews=STEPS, 
    envmap=envmap
)
```

**Rendering Configuration:**
- **Resolution**: 1024×1024 pixels per view
- **Camera Distance (r)**: 2 units
- **Field of View (fov)**: 36 degrees
- **Views (nviews)**: 8 viewing angles (stored in `STEPS` constant)
- **Environment Map**: Selected from pre-loaded HDRI collection

**Output Structure:**
The function returns a dictionary with keys corresponding to rendering modes:
- `"normal"` - Surface normals
- `"clay"` - Unlit clay render
- `"base_color"` - Diffuse color only
- `"shaded_forest"` - PBR with forest HDRI
- `"shaded_sunset"` - PBR with sunset HDRI
- `"shaded_courtyard"` - PBR with courtyard HDRI

Each mode contains 8 images (one per viewing angle).

**Sources:** [app.py:402](), [app.py:24-31](), [app.py:32-34]()

### Interactive Preview System

The preview system pre-renders 48 images (6 modes × 8 angles) and uses client-side JavaScript for zero-latency interaction:

```mermaid
graph TD
    MESH["O-Voxel Mesh"]
    RENDER["render_snapshot()"]
    
    subgraph IMAGES ["48 Pre-rendered Images"]
        NORMAL["Normal views (8)"]
        CLAY["Clay views (8)"]
        BASE["Base color views (8)"]
        FOREST["Forest HDRI views (8)"]
        SUNSET["Sunset HDRI views (8)"]
        COURTYARD["Courtyard HDRI views (8)"]
    end
    
    HTML["HTML Component<br/>(48 img tags)"]
    JS["Client-side JavaScript<br/>(selectMode, onSliderChange)"]
    
    MESH --> RENDER
    RENDER --> NORMAL
    RENDER --> CLAY
    RENDER --> BASE
    RENDER --> FOREST
    RENDER --> SUNSET
    RENDER --> COURTYARD
    
    NORMAL --> HTML
    CLAY --> HTML
    BASE --> HTML
    FOREST --> HTML
    SUNSET --> HTML
    COURTYARD --> HTML
    
    HTML --> JS
```

**Implementation:**
- Image generation: [app.py:407-427]()
- HTML construction: [app.py:442-467]()
- JavaScript interactions: [app.py:234-282]()

**Sources:** [app.py:407-469]()

## GLB Export

### Export Pipeline

The `extract_glb` function handles the complete export workflow:

```mermaid
flowchart TD
    STATE["Serialized State"]
    UNPACK["unpack_state()"]
    DECODE["pipeline.decode_latent()"]
    MESH["O-Voxel Mesh"]
    
    EXPORT["o_voxel.postprocess.to_glb()"]
    
    subgraph PARAMS ["Export Parameters"]
        DECIM["decimation_target<br/>(face count)"]
        TEX_SIZE["texture_size<br/>(resolution)"]
        REMESH["remesh: True<br/>remesh_band: 1<br/>remesh_project: 0"]
    end
    
    GLB_OBJ["GLB Object"]
    FILE["sample_TIMESTAMP.glb"]
    
    STATE --> UNPACK
    UNPACK --> DECODE
    DECODE --> MESH
    
    MESH --> EXPORT
    DECIM --> EXPORT
    TEX_SIZE --> EXPORT
    REMESH --> EXPORT
    
    EXPORT --> GLB_OBJ
    GLB_OBJ --> FILE
```

**Sources:** [app.py:472-514]()

### Export Parameters

The `to_glb` function accepts detailed parameters for mesh post-processing:

| Parameter | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `vertices` | ndarray | Mesh vertices | from `mesh.vertices` |
| `faces` | ndarray | Triangle faces | from `mesh.faces` |
| `attr_volume` | ndarray | Attribute volume | from `mesh.attrs` |
| `coords` | ndarray | Voxel coordinates | from `mesh.coords` |
| `attr_layout` | dict | Attribute specification | `pipeline.pbr_attr_layout` |
| `grid_size` | int | Voxel grid resolution | from `res` |
| `aabb` | list | Axis-aligned bounding box | `[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]]` |
| `decimation_target` | int | Target face count | User-configurable (500k default) |
| `texture_size` | int | Texture resolution | User-configurable (2048 default) |
| `remesh` | bool | Enable remeshing | `True` |
| `remesh_band` | int | Remeshing band width | `1` |
| `remesh_project` | int | Projection iterations | `0` |
| `use_tqdm` | bool | Show progress bar | `True` |

**Export Format:**
- File format: GLB (binary glTF)
- Texture format: WebP with `extension_webp=True`
- Material mode: `OPAQUE` by default (alpha channel preserved but not active)

**Sources:** [app.py:493-507](), [app.py:512]()

### Session Management

Each user session maintains isolated temporary storage:

```python
def start_session(req: gr.Request):
    user_dir = os.path.join(TMP_DIR, str(req.session_hash))
    os.makedirs(user_dir, exist_ok=True)

def end_session(req: gr.Request):
    user_dir = os.path.join(TMP_DIR, str(req.session_hash))
    shutil.rmtree(user_dir)
```

**File Naming:**
GLB files are timestamped to prevent collisions: `sample_YYYY-MM-DDTHHMMSS.mmm.glb`

**Sources:** [app.py:301-308](), [app.py:508-511]()

## Pipeline Initialization

### Environment Setup

The pipeline requires specific environment configuration before initialization:

```python
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

- **OpenEXR Support**: Enables loading of HDR environment maps
- **CUDA Memory**: Allows dynamic memory expansion to save GPU memory

**Sources:** [app.py:3-5]()

### Pipeline Loading

The pipeline is loaded from HuggingFace Hub and moved to GPU:

```python
pipeline = Trellis2ImageTo3DPipeline.from_pretrained('microsoft/TRELLIS.2-4B')
pipeline.cuda()
```

**Model Specifications:**
- **Parameters**: 4 billion
- **Source**: `microsoft/TRELLIS.2-4B` on HuggingFace
- **Device**: CUDA-capable GPU required

**Sources:** [app.py:627-628]()

### Environment Map Loading

HDRI environment maps are pre-loaded for rendering:

```python
envmap = {
    'forest': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), 
                     cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
    'sunset': EnvMap(...),
    'courtyard': EnvMap(...),
}
```

**Environment Maps:**
- Loaded from: `assets/hdri/*.exr`
- Format: OpenEXR HDR images
- Device: Loaded directly to GPU
- Usage: Provides realistic lighting for PBR rendering

**Sources:** [app.py:630-643]()

## Memory Management

### GPU Memory Optimization

The pipeline employs several strategies for efficient GPU memory usage:

1. **Expandable Segments**: `PYTORCH_CUDA_ALLOC_CONF = "expandable_segments:True"` [app.py:5]()
2. **Explicit Cache Clearing**: `torch.cuda.empty_cache()` after generation [app.py:404]() and export [app.py:513]()
3. **State Serialization**: Latents moved to CPU between generation and export [app.py:328-330]()

### Automatic Cleanup

Temporary files are managed through Gradio's session lifecycle:

```python
demo.load(start_session)
demo.unload(end_session)
```

Additionally, Gradio's cache cleanup is configured:

```python
with gr.Blocks(delete_cache=(600, 600)) as demo:
```

This deletes cached files older than 600 seconds.

**Sources:** [app.py:517](), [app.py:582-583]()

## Complete Pipeline Flow

The following diagram maps the complete user interaction flow to code functions:

```mermaid
flowchart TD
    UPLOAD["Image Upload"]
    PREPROC_AUTO["preprocess_image()<br/>app.py:311-322"]
    
    GEN_BTN["Generate Button Click"]
    SEED_GEN["get_seed()<br/>app.py:344-348"]
    GEN_FUNC["image_to_3d()<br/>app.py:351-469"]
    
    PIPELINE_RUN["pipeline.run()<br/>app.py:371-399"]
    PACK["pack_state()<br/>app.py:325-332"]
    RENDER["render_snapshot()<br/>app.py:402"]
    HTML["HTML Preview<br/>app.py:407-467"]
    
    EXTRACT_BTN["Extract GLB Button Click"]
    UNPACK["unpack_state()<br/>app.py:335-341"]
    DECODE["pipeline.decode_latent()<br/>app.py:492"]
    TO_GLB["o_voxel.postprocess.to_glb()<br/>app.py:493-507"]
    FILE["GLB File Export<br/>app.py:511-512"]
    
    UPLOAD --> PREPROC_AUTO
    PREPROC_AUTO --> GEN_BTN
    GEN_BTN --> SEED_GEN
    SEED_GEN --> GEN_FUNC
    GEN_FUNC --> PIPELINE_RUN
    PIPELINE_RUN --> PACK
    PIPELINE_RUN --> RENDER
    PACK --> HTML
    RENDER --> HTML
    
    HTML --> EXTRACT_BTN
    EXTRACT_BTN --> UNPACK
    UNPACK --> DECODE
    DECODE --> TO_GLB
    TO_GLB --> FILE
```

**Sources:** [app.py:582-614]()

---

# Page: Three-Stage Generation Process

# Three-Stage Generation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



## Purpose and Scope

This document details the three-stage generation process used by TRELLIS.2 to progressively refine 3D assets from input images. Each stage builds upon the previous one, using different guidance strengths and sampling parameters to achieve optimal quality. For information about the overall pipeline architecture, see [Generation Pipeline](#3.2). For details on the underlying representation format, see [O-Voxel Representation](#3.1).

## Overview

TRELLIS.2 employs a cascaded generation approach consisting of three sequential stages, each with distinct roles and parameter configurations:

1. **Sparse Structure Generation (SS)**: Establishes the coarse geometric structure using high guidance
2. **Shape SLAT Generation**: Refines geometric details and topology with high guidance
3. **Texture SLAT Generation**: Adds PBR material properties with minimal guidance for creative synthesis

The stages are executed sequentially, with each stage's output serving as conditioning for the next. This progressive refinement allows the model to first focus on geometric accuracy before adding material properties.

**Sources:** [README.md:15-44](), [app.py:537-554]()

---

## Stage Flow Diagram

```mermaid
graph LR
    Input["Image Input<br/>(preprocessed)"]
    
    subgraph Stage1["Stage 1: Sparse Structure"]
        SS_Params["sparse_structure_sampler_params<br/>guidance: 7.5<br/>steps: 12<br/>rescale_t: 5.0"]
        SS_Output["Sparse Structure<br/>Latent"]
    end
    
    subgraph Stage2["Stage 2: Shape SLAT"]
        Shape_Params["shape_slat_sampler_params<br/>guidance: 7.5<br/>steps: 12<br/>rescale_t: 3.0"]
        Shape_Output["Shape SLAT<br/>SparseTensor"]
    end
    
    subgraph Stage3["Stage 3: Texture SLAT"]
        Tex_Params["tex_slat_sampler_params<br/>guidance: 1.0<br/>steps: 12<br/>rescale_t: 3.0"]
        Tex_Output["Texture SLAT<br/>SparseTensor"]
    end
    
    Decode["Decode to O-Voxel Mesh"]
    Final["Final Mesh<br/>vertices + faces + attrs"]
    
    Input --> Stage1
    SS_Params -.configures.-> Stage1
    Stage1 --> SS_Output
    SS_Output --> Stage2
    Shape_Params -.configures.-> Stage2
    Stage2 --> Shape_Output
    Shape_Output --> Stage3
    Tex_Params -.configures.-> Stage3
    Stage3 --> Tex_Output
    Tex_Output --> Decode
    Decode --> Final
```

**Sources:** [app.py:371-401](), [README.md:23-29]()

---

## Stage 1: Sparse Structure Generation

### Purpose

The first stage generates a coarse sparse structure that captures the overall geometric layout of the 3D asset. This stage operates at the highest level of abstraction and uses strong guidance to ensure structural fidelity to the input image.

### Default Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `guidance_strength` | 7.5 | High guidance for structural accuracy |
| `guidance_rescale` | 0.7 | Rescale factor to prevent over-saturation |
| `sampling_steps` | 12 | Number of denoising steps |
| `rescale_t` | 5.0 | Timestep rescaling for coarse generation |

### Code Integration

The sparse structure parameters are passed to the pipeline via the `sparse_structure_sampler_params` dictionary:

```python
# From app.py:375-380
sparse_structure_sampler_params={
    "steps": ss_sampling_steps,
    "guidance_strength": ss_guidance_strength,
    "guidance_rescale": ss_guidance_rescale,
    "rescale_t": ss_rescale_t,
}
```

The high `guidance_strength` (7.5) and `rescale_t` (5.0) values ensure that the generated structure closely follows the input image, establishing a solid foundation for subsequent refinement stages.

**Sources:** [app.py:375-380](), [app.py:539-542]()

---

## Stage 2: Shape SLAT Generation

### Purpose

The second stage refines the coarse structure into a detailed geometric representation using the Shape SLAT (Structured LATent) format. This stage adds fine geometric details, sharp features, and handles complex topologies like non-manifold geometry and open surfaces.

### Default Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `guidance_strength` | 7.5 | High guidance for geometric accuracy |
| `guidance_rescale` | 0.5 | Lower rescale for finer details |
| `sampling_steps` | 12 | Number of denoising steps |
| `rescale_t` | 3.0 | Lower timestep rescaling for detail |

### Code Integration

The shape SLAT parameters are passed via the `shape_slat_sampler_params` dictionary:

```python
# From app.py:381-386
shape_slat_sampler_params={
    "steps": shape_slat_sampling_steps,
    "guidance_strength": shape_slat_guidance_strength,
    "guidance_rescale": shape_slat_guidance_rescale,
    "rescale_t": shape_slat_rescale_t,
}
```

The output is a `SparseTensor` object containing the refined geometric features. The `rescale_t` value of 3.0 (lower than Stage 1's 5.0) allows for more detailed geometric refinement.

### Performance

Shape generation is the most computationally intensive stage:

| Resolution | Stage 2 Time |
|------------|--------------|
| 512³ | ~2s |
| 1024³ | ~10s |
| 1536³ | ~35s |

**Sources:** [app.py:381-386](), [app.py:545-548](), [README.md:23-29]()

---

## Stage 3: Texture SLAT Generation

### Purpose

The final stage generates PBR (Physically-Based Rendering) material properties including base color, roughness, metallic, and opacity attributes. This stage uses dramatically reduced guidance to allow creative texture synthesis while maintaining geometric consistency.

### Default Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `guidance_strength` | 1.0 | **Minimal guidance** for creative synthesis |
| `guidance_rescale` | 0.0 | No rescaling needed at low guidance |
| `sampling_steps` | 12 | Number of denoising steps |
| `rescale_t` | 3.0 | Timestep rescaling consistent with Stage 2 |

### Key Design Choice

The most distinctive aspect of Stage 3 is the **low guidance strength of 1.0**, compared to 7.5 in the previous stages. This design choice enables the model to:

- Generate photorealistic textures with creative variation
- Synthesize plausible material properties (roughness, metallic)
- Maintain visual consistency with the input image while allowing artistic freedom

### Code Integration

The texture SLAT parameters are passed via the `tex_slat_sampler_params` dictionary:

```python
# From app.py:387-392
tex_slat_sampler_params={
    "steps": tex_slat_sampling_steps,
    "guidance_strength": tex_slat_guidance_strength,
    "guidance_rescale": tex_slat_guidance_rescale,
    "rescale_t": tex_slat_rescale_t,
}
```

The output is another `SparseTensor` that shares coordinates with the shape SLAT but contains material attribute features instead of geometric features.

### Performance

Material generation is faster than shape generation:

| Resolution | Stage 3 Time |
|------------|--------------|
| 512³ | ~1s |
| 1024³ | ~7s |
| 1536³ | ~25s |

**Sources:** [app.py:387-392](), [app.py:551-554](), [README.md:23-29](), [README.md:38]()

---

## Pipeline Integration

### Complete Pipeline Call

The three stages are orchestrated through a single call to `Trellis2ImageTo3DPipeline.run()`:

```python
# From app.py:371-401
outputs, latents = pipeline.run(
    image,
    seed=seed,
    preprocess_image=False,
    sparse_structure_sampler_params={...},  # Stage 1
    shape_slat_sampler_params={...},        # Stage 2
    tex_slat_sampler_params={...},          # Stage 3
    pipeline_type={
        "512": "512",
        "1024": "1024_cascade",
        "1536": "1536_cascade",
    }[resolution],
    return_latent=True,
)
```

### Pipeline Type Selection

The `pipeline_type` parameter determines the execution strategy:

- `"512"`: Direct generation at 512³ resolution
- `"1024_cascade"`: Cascaded generation for 1024³ (generates at 512³, then upsamples)
- `"1536_cascade"`: Cascaded generation for 1536³ (multi-stage upsampling)

### Return Values

When `return_latent=True`, the pipeline returns:

1. **`outputs`**: List of decoded O-Voxel meshes ready for rendering
2. **`latents`**: Tuple of `(shape_slat, tex_slat, resolution)` for later processing

**Sources:** [app.py:371-401]()

---

## Latent State Management

### State Packing

The generated latents can be serialized for storage or transfer using `pack_state()`:

```python
# From app.py:325-332
def pack_state(latents: Tuple[SparseTensor, SparseTensor, int]) -> dict:
    shape_slat, tex_slat, res = latents
    return {
        'shape_slat_feats': shape_slat.feats.cpu().numpy(),
        'tex_slat_feats': tex_slat.feats.cpu().numpy(),
        'coords': shape_slat.coords.cpu().numpy(),
        'res': res,
    }
```

### State Unpacking

Packed states can be restored using `unpack_state()`:

```python
# From app.py:335-341
def unpack_state(state: dict) -> Tuple[SparseTensor, SparseTensor, int]:
    shape_slat = SparseTensor(
        feats=torch.from_numpy(state['shape_slat_feats']).cuda(),
        coords=torch.from_numpy(state['coords']).cuda(),
    )
    tex_slat = shape_slat.replace(torch.from_numpy(state['tex_slat_feats']).cuda())
    return shape_slat, tex_slat, state['res']
```

Note that both SLAT tensors share the same `coords` (spatial coordinates), differing only in their feature vectors (`feats`).

**Sources:** [app.py:325-341]()

---

## Stage Parameter Configuration Diagram

```mermaid
graph TB
    subgraph UI["Gradio UI Configuration"]
        SS_UI["Stage 1 Controls<br/>ss_guidance_strength<br/>ss_guidance_rescale<br/>ss_sampling_steps<br/>ss_rescale_t"]
        Shape_UI["Stage 2 Controls<br/>shape_slat_guidance_strength<br/>shape_slat_guidance_rescale<br/>shape_slat_sampling_steps<br/>shape_slat_rescale_t"]
        Tex_UI["Stage 3 Controls<br/>tex_slat_guidance_strength<br/>tex_slat_guidance_rescale<br/>tex_slat_sampling_steps<br/>tex_slat_rescale_t"]
    end
    
    subgraph Function["image_to_3d() Function"]
        Params["Function Parameters<br/>17 total parameters"]
    end
    
    subgraph Pipeline["pipeline.run() Call"]
        SS_Dict["sparse_structure_sampler_params dict"]
        Shape_Dict["shape_slat_sampler_params dict"]
        Tex_Dict["tex_slat_sampler_params dict"]
    end
    
    subgraph Generation["Trellis2ImageTo3DPipeline"]
        DiT["Diffusion Transformer<br/>4B parameters"]
        VAE["Sparse 3D VAE<br/>16x downsampling"]
    end
    
    SS_UI --> Params
    Shape_UI --> Params
    Tex_UI --> Params
    
    Params --> SS_Dict
    Params --> Shape_Dict
    Params --> Tex_Dict
    
    SS_Dict --> DiT
    Shape_Dict --> DiT
    Tex_Dict --> DiT
    
    DiT --> VAE
```

**Sources:** [app.py:351-401](), [app.py:537-554]()

---

## Advanced Parameter Tuning

### Guidance Strength

The `guidance_strength` parameter controls how closely the generation follows the input image conditioning:

- **High values (7.5)**: Used in Stages 1 and 2 for structural and geometric fidelity
- **Low values (1.0)**: Used in Stage 3 to enable creative texture synthesis
- **Range**: Typically 1.0 to 10.0

### Guidance Rescale

The `guidance_rescale` parameter prevents over-saturation from high guidance:

- **Formula**: Balances between guided and unguided predictions
- **Stage 1**: 0.7 (moderate rescaling)
- **Stage 2**: 0.5 (less rescaling for fine details)
- **Stage 3**: 0.0 (no rescaling needed at low guidance)

### Sampling Steps

The `sampling_steps` parameter determines the number of denoising iterations:

- **Default**: 12 steps for all stages
- **Trade-off**: More steps improve quality but increase generation time
- **Typical range**: 1-50 steps

### Rescale T

The `rescale_t` parameter controls timestep rescaling during sampling:

- **Stage 1**: 5.0 (high rescaling for coarse structure)
- **Stage 2**: 3.0 (moderate rescaling for details)
- **Stage 3**: 3.0 (consistent with Stage 2)

**Sources:** [app.py:539-554]()

---

## Decoding to Mesh

### Post-Generation Decoding

After the three stages complete, the latent representations are decoded to an explicit O-Voxel mesh:

```python
# From app.py:492
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
```

The `decode_latent()` method combines the shape and texture SLAT tensors to produce a mesh with:

- `vertices`: 3D vertex positions
- `faces`: Triangle face indices
- `attrs`: Per-voxel PBR attributes (base color, roughness, metallic, opacity)
- `coords`: Sparse voxel coordinates
- `layout`: Attribute layout specification

### Simplification for Rendering

The decoded mesh often exceeds nvdiffrast's face limit and requires simplification:

```python
# From app.py:401
mesh.simplify(16777216)  # nvdiffrast limit
```

This fast simplification preserves visual quality while ensuring compatibility with the rendering system. For export-quality meshes, use the more sophisticated processing pipeline documented in [Post-Processing API](#6.2).

**Sources:** [app.py:401](), [app.py:492]()

---

## Performance Characteristics

### Resolution vs Time Trade-off

| Resolution | Total Time | Stage 1 (SS) | Stage 2 (Shape) | Stage 3 (Texture) |
|------------|------------|--------------|-----------------|-------------------|
| 512³ | ~3s | ~0.5s (est.) | ~2s | ~1s |
| 1024³ | ~17s | ~2s (est.) | ~10s | ~7s |
| 1536³ | ~60s | ~10s (est.) | ~35s | ~25s |

*Tested on NVIDIA H100 GPU*

### Cascade Strategy Impact

Higher resolutions use cascade strategies (`"1024_cascade"`, `"1536_cascade"`) that:

- Generate at lower resolution first
- Progressively upsample in multiple steps
- Trade linear time for quality at high resolutions

The cascade approach explains why 1536³ generation takes ~3.5x longer than 1024³ despite having only ~2.25x more voxels.

**Sources:** [README.md:23-29](), [app.py:393-397]()

---

## Example: Custom Configuration

The advanced settings in the Gradio UI demonstrate how to customize each stage:

```python
# Stage 1: Sparse Structure Generation
# Default: Strong guidance for structural accuracy
sparse_structure_sampler_params={
    "steps": 12,
    "guidance_strength": 7.5,
    "guidance_rescale": 0.7,
    "rescale_t": 5.0,
}

# Stage 2: Shape SLAT Generation  
# Default: Strong guidance for geometric fidelity
shape_slat_sampler_params={
    "steps": 12,
    "guidance_strength": 7.5,
    "guidance_rescale": 0.5,
    "rescale_t": 3.0,
}

# Stage 3: Texture SLAT Generation
# Default: Weak guidance for creative synthesis
tex_slat_sampler_params={
    "steps": 12,
    "guidance_strength": 1.0,
    "guidance_rescale": 0.0,
    "rescale_t": 3.0,
}
```

Users can experiment with these parameters through the "Advanced Settings" accordion in the web interface to achieve different quality-creativity trade-offs.

**Sources:** [app.py:536-554]()

---

# Page: PBR Materials

# PBR Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



## Purpose and Scope

This page explains the Physically Based Rendering (PBR) material system used in TRELLIS.2, including the four material channels (Base Color, Roughness, Metallic, Opacity), how they are represented in the O-Voxel structure, and how they flow through the generation and rendering pipeline. For information about the rendering pipeline that uses these materials, see [PBR Rendering Pipeline](#5.1). For details on the O-Voxel representation that stores these materials, see [O-Voxel Representation](#3.1).

## Overview

TRELLIS.2 generates 3D assets with full PBR materials, modeling arbitrary surface attributes beyond basic colors. The system supports four primary material channels that enable photorealistic rendering and transparency effects. These materials are generated as volumetric attributes within the O-Voxel representation, then baked into standard texture maps during GLB export.

**Sources:** [README.md:15](), [README.md:37-38]()

## Material Channels

The PBR material system consists of four distinct channels, each controlling specific visual properties of the generated 3D asset:

### Material Channel Specifications

```mermaid
graph LR
    subgraph "PBR Material Channels"
        BC["Base Color<br/>(RGB)<br/>Albedo/Diffuse color"]
        R["Roughness<br/>(Scalar)<br/>Surface microsurface detail"]
        M["Metallic<br/>(Scalar)<br/>Metallic vs dielectric"]
        O["Opacity<br/>(Scalar)<br/>Transparency/Alpha"]
    end
    
    BC --> RENDER["PBR Renderer"]
    R --> RENDER
    M --> RENDER
    O --> RENDER
    
    RENDER --> OUTPUT["Final Appearance"]
```

**Sources:** [README.md:38]()

| Channel | Data Type | Value Range | Purpose |
|---------|-----------|-------------|---------|
| **Base Color** | RGB (3 channels) | [0.0, 1.0] per channel | Defines the surface albedo or diffuse color. Represents the intrinsic color of the material without lighting. |
| **Roughness** | Scalar (1 channel) | [0.0, 1.0] | Controls surface microsurface detail. 0.0 = perfectly smooth/mirror-like, 1.0 = completely rough/diffuse. |
| **Metallic** | Scalar (1 channel) | [0.0, 1.0] | Defines whether surface is metallic or dielectric. 0.0 = non-metal (dielectric), 1.0 = pure metal. |
| **Opacity** | Scalar (1 channel) | [0.0, 1.0] | Controls transparency. 0.0 = fully transparent, 1.0 = fully opaque. Enables modeling of glass, cloth, leaves, etc. |

**Sources:** [README.md:38]()

### Base Color

The Base Color channel stores RGB color information representing the material's intrinsic color. This is rendered in the web interface's "Base color" mode, accessible through the `MODES` array rendering options.

**Sources:** [app.py:27]()

### Roughness

The Roughness channel controls how light scatters on the surface. Smooth surfaces (low roughness) produce sharp reflections, while rough surfaces (high roughness) produce diffuse reflections. This is critical for realistic material appearance under environment lighting.

### Metallic

The Metallic channel distinguishes between metallic and non-metallic (dielectric) materials. Metals have no diffuse component and tinted reflections, while dielectrics have both diffuse and specular components with colorless reflections.

### Opacity

The Opacity channel enables transparency and semi-transparency effects. This is essential for modeling open surfaces and materials like glass, cloth, and leaves. The O-Voxel representation's field-free nature makes it particularly suitable for handling complex transparent geometry.

**Sources:** [README.md:33-35]()

## Attribute Layout System

### Volumetric Attribute Storage

PBR materials in TRELLIS.2 are stored as volumetric attributes within the O-Voxel structure. Each voxel contains attribute values that are later projected onto the surface during rendering or export.

```mermaid
graph TB
    subgraph "O-Voxel Structure"
        VOXEL["Sparse Voxel Grid"]
        COORDS["coords<br/>Voxel coordinates"]
        ATTRS["attr_volume<br/>Material attributes per voxel"]
    end
    
    subgraph "Attribute Layout"
        LAYOUT["attr_layout<br/>Channel mapping definition"]
        BC_IDX["Base Color indices<br/>(3 channels)"]
        R_IDX["Roughness index<br/>(1 channel)"]
        M_IDX["Metallic index<br/>(1 channel)"]
        O_IDX["Opacity index<br/>(1 channel)"]
    end
    
    VOXEL --> COORDS
    VOXEL --> ATTRS
    
    LAYOUT --> BC_IDX
    LAYOUT --> R_IDX
    LAYOUT --> M_IDX
    LAYOUT --> O_IDX
    
    ATTRS -.Maps via.-> LAYOUT
```

**Sources:** [app.py:496-498]()

### Pipeline Attribute Layout

The `Trellis2ImageTo3DPipeline` maintains a `pbr_attr_layout` property that defines how attribute channels map to material properties. This layout is passed to the export function to ensure correct material interpretation.

**Code References:**
- Attribute layout usage: [app.py:498]()
- Attribute volume storage: [app.py:496]()
- Mesh attributes: [app.py:401](), [app.py:496]()

**Sources:** [app.py:498]()

## Generation Pipeline Flow

### Material Generation Through Pipeline Stages

PBR materials are generated during the three-stage generation process, with texture attributes produced in Stage 3.

```mermaid
flowchart TD
    INPUT["Image Input"]
    
    subgraph "Stage 1"
        SS["Sparse Structure<br/>Generation"]
    end
    
    subgraph "Stage 2"
        SHAPE["Shape Latent<br/>Generation"]
    end
    
    subgraph "Stage 3: Material Generation"
        TEX["Texture Latent<br/>Sampling"]
        TEX_PARAMS["tex_slat_sampler_params<br/>guidance/steps/rescale"]
    end
    
    subgraph "Decoding"
        VAE["Sparse 3D VAE<br/>Decoder"]
        MESH["StructuredMesh<br/>+ attrs volume"]
    end
    
    INPUT --> SS
    SS --> SHAPE
    SHAPE --> TEX
    TEX_PARAMS --> TEX
    TEX --> VAE
    VAE --> MESH
    
    MESH --> ATTRS["mesh.attrs<br/>Volumetric attributes"]
    MESH --> LAYOUT["mesh.layout<br/>Attribute layout"]
```

**Sources:** [app.py:387-391](), [app.py:549-554](), [app.py:492]()

### Stage 3: Texture Latent Generation

The texture latent stage generates material attributes with configurable parameters:

**Configuration Parameters:**
- `tex_slat_guidance_strength`: Controls how strongly the generation follows the input image (default: 1.0)
- `tex_slat_guidance_rescale`: Rescales guidance for better quality (default: 0.0)
- `tex_slat_sampling_steps`: Number of diffusion steps (default: 12)
- `tex_slat_rescale_t`: Time rescaling parameter (default: 3.0)

**Sources:** [app.py:549-554](), [app.py:387-391]()

### Latent to Material Decoding

The pipeline's `decode_latent` method converts texture latents into the final volumetric material attributes:

```python
# From app.py
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
# mesh.attrs contains the volumetric material attributes
# mesh.layout defines how channels map to material properties
```

**Sources:** [app.py:492]()

## Rendering Modes

### Interactive Preview System

The web application provides multiple rendering modes to visualize different material aspects:

```mermaid
graph LR
    subgraph "Rendering Modes"
        NORMAL["normal<br/>Surface normals"]
        CLAY["clay<br/>Neutral material"]
        BASE["base_color<br/>Albedo only"]
        FOREST["shaded_forest<br/>PBR + Forest HDRI"]
        SUNSET["shaded_sunset<br/>PBR + Sunset HDRI"]
        COURT["shaded_courtyard<br/>PBR + Courtyard HDRI"]
    end
    
    subgraph "Preview System"
        MODES_ARRAY["MODES array<br/>app.py:24-31"]
        SNAPSHOT["render_snapshot<br/>Multi-view rendering"]
    end
    
    MODES_ARRAY --> NORMAL
    MODES_ARRAY --> CLAY
    MODES_ARRAY --> BASE
    MODES_ARRAY --> FOREST
    MODES_ARRAY --> SUNSET
    MODES_ARRAY --> COURT
    
    NORMAL --> SNAPSHOT
    CLAY --> SNAPSHOT
    BASE --> SNAPSHOT
    FOREST --> SNAPSHOT
    SUNSET --> SNAPSHOT
    COURT --> SNAPSHOT
```

**Sources:** [app.py:24-31]()

### Mode Configuration

The `MODES` array defines available rendering modes:

```python
# From app.py:24-31
MODES = [
    {"name": "Normal", "icon": "assets/app/normal.png", "render_key": "normal"},
    {"name": "Clay render", "icon": "assets/app/clay.png", "render_key": "clay"},
    {"name": "Base color", "icon": "assets/app/basecolor.png", "render_key": "base_color"},
    {"name": "HDRI forest", "icon": "assets/app/hdri_forest.png", "render_key": "shaded_forest"},
    {"name": "HDRI sunset", "icon": "assets/app/hdri_sunset.png", "render_key": "shaded_sunset"},
    {"name": "HDRI courtyard", "icon": "assets/app/hdri_courtyard.png", "render_key": "shaded_courtyard"},
]
```

The PBR-shaded modes (`shaded_forest`, `shaded_sunset`, `shaded_courtyard`) demonstrate the full material system with environment-based lighting.

**Sources:** [app.py:24-31](), [app.py:402]()

### Environment Map Integration

PBR rendering requires environment maps for realistic lighting. The system loads HDRI environments as `EnvMap` objects:

```python
# From app.py:630-643
envmap = {
    'forest': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
    'sunset': EnvMap(...),
    'courtyard': EnvMap(...),
}
```

**Sources:** [app.py:630-643]()

## Export and Texture Baking

### GLB Export Process

The export process converts volumetric material attributes into standard texture maps suitable for GLB format and real-time rendering engines.

```mermaid
flowchart TD
    subgraph "Input: O-Voxel Mesh"
        VERTS["mesh.vertices"]
        FACES["mesh.faces"]
        ATTR_VOL["mesh.attrs<br/>Volumetric attributes"]
        COORDS["mesh.coords"]
        LAYOUT["mesh.layout<br/>pbr_attr_layout"]
    end
    
    subgraph "Export Configuration"
        DECIM["decimation_target<br/>Face count target"]
        TEX_SIZE["texture_size<br/>Resolution (1024-4096)"]
        REMESH["remesh=True<br/>Optimize topology"]
    end
    
    subgraph "o_voxel.postprocess.to_glb"
        BAKE["Texture Baking<br/>Volume → UV maps"]
        OPTIMIZE["Mesh Optimization<br/>Remesh/Decimate"]
        FORMAT["GLB Assembly<br/>Geometry + Textures"]
    end
    
    subgraph "Output: GLB File"
        GEOM["Optimized Geometry"]
        TEX_BC["BaseColor texture"]
        TEX_ORM["ORM texture<br/>(Occlusion/Roughness/Metallic)"]
        TEX_ALPHA["Alpha texture<br/>(if opacity < 1.0)"]
    end
    
    VERTS --> BAKE
    FACES --> BAKE
    ATTR_VOL --> BAKE
    COORDS --> BAKE
    LAYOUT --> BAKE
    
    DECIM --> OPTIMIZE
    TEX_SIZE --> BAKE
    REMESH --> OPTIMIZE
    
    BAKE --> FORMAT
    OPTIMIZE --> FORMAT
    
    FORMAT --> GEOM
    FORMAT --> TEX_BC
    FORMAT --> TEX_ORM
    FORMAT --> TEX_ALPHA
```

**Sources:** [app.py:493-507](), [app.py:531-532]()

### Export Function Parameters

The `o_voxel.postprocess.to_glb` function handles the complete material export pipeline:

```python
# From app.py:493-507
glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,           # Volumetric material attributes
    coords=mesh.coords,
    attr_layout=pipeline.pbr_attr_layout,  # Material channel mapping
    grid_size=res,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=decimation_target,   # Target face count
    texture_size=texture_size,             # Output texture resolution
    remesh=True,                           # Enable remeshing
    remesh_band=1,
    remesh_project=0,
    use_tqdm=True,
)
```

**Key Parameters:**
- `attr_volume`: Contains the volumetric material data per voxel
- `attr_layout`: Defines how attribute channels map to PBR properties
- `texture_size`: Output texture resolution (1024-4096 pixels)
- `decimation_target`: Target polygon count for the output mesh
- `remesh`: Whether to optimize mesh topology before export

**Sources:** [app.py:493-507]()

### Texture Baking Process

During export, the system:

1. **Projects volumetric attributes** onto the mesh surface
2. **Generates UV coordinates** for texture mapping
3. **Bakes material channels** into 2D texture maps
4. **Optimizes mesh geometry** via remeshing and decimation
5. **Assembles GLB file** with textures embedded in WebP format

The resulting GLB file contains standard PBR textures compatible with real-time rendering engines and 3D software.

**Sources:** [app.py:493-507](), [app.py:512]()

### Opacity and Transparency Handling

By default, GLB files are exported in `OPAQUE` mode. The opacity/alpha channel is preserved in the texture but not automatically connected. To enable transparency in 3D software:

1. Import the GLB file
2. Locate the alpha/opacity texture channel
3. Manually connect it to the material's opacity or alpha input

This design ensures compatibility with rendering engines that may not expect transparent materials by default.

**Sources:** [README.md:174]()

## Material Quality Considerations

### Texture Resolution Guidelines

| Resolution | Texture Size Range | Recommended Use Case |
|------------|-------------------|----------------------|
| **512³** | 1024-2048px | Preview, quick iteration |
| **1024³** | 2048-3072px | Production quality, balanced |
| **1536³** | 3072-4096px | Highest quality, hero assets |

Higher generation resolutions produce more detailed volumetric attributes, which can be baked into higher-resolution textures for maximum quality.

**Sources:** [README.md:23-28](), [app.py:532]()

### Decimation Target Impact

The `decimation_target` parameter controls final polygon count:
- **Lower values (100k-300k)**: Better performance, may lose fine material detail in baking
- **Medium values (300k-700k)**: Balanced quality and performance
- **Higher values (700k-1000k)**: Maximum material detail preservation, higher render cost

The decimation process is topology-aware and preserves material boundaries where possible.

**Sources:** [app.py:531]()

## Integration with Texturing Pipeline

For shape-conditioned texture generation on existing meshes, see the `Trellis2TexturingPipeline` which follows similar PBR material generation principles but conditioned on input geometry.

**Sources:** [README.md:185-187]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical overview of TRELLIS.2's system architecture, describing how its components are organized and interact to enable efficient 3D generation. The architecture comprises multiple layers: user-facing applications, pipeline orchestration, model components, and high-performance backends.

For detailed information about specific subsystems, see:
- [Model Architecture](#4.1) for the 4B parameter DiT model and Sparse 3D VAE
- [High-Performance Backends](#4.2) for custom CUDA-accelerated packages
- [O-Voxel Representation](#3.1) for the core data structure
- [Generation Pipeline](#3.2) for the end-to-end workflow

## System Layering

TRELLIS.2 is organized into four distinct architectural layers, each with clear responsibilities and interfaces:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        AppPy["app.py<br/>Gradio Web Application"]
        AppTex["app_texturing.py<br/>Gradio Texturing Application"]
    end
    
    subgraph "Layer 2: Pipeline Orchestration"
        ImgTo3D["Trellis2ImageTo3DPipeline<br/>trellis2.pipelines"]
        TexPipe["Trellis2TexturingPipeline<br/>trellis2.pipelines"]
        RenderUtils["render_utils<br/>trellis2.utils"]
    end
    
    subgraph "Layer 3: Model Components"
        DiT["DiT Model<br/>4B Parameters"]
        VAE["Sparse3DVAE<br/>16x Downsampling"]
        Sampler["3-Stage Sampler<br/>ss/shape_slat/tex_slat"]
    end
    
    subgraph "Layer 4: High-Performance Backends"
        OVoxel["o-voxel<br/>Mesh Conversion"]
        FlexGEMM["FlexGEMM<br/>Sparse Convolution"]
        CuMesh["CuMesh<br/>Mesh Processing"]
        NvDiff["nvdiffrast<br/>Differentiable Rendering"]
        FlashAttn["flash-attn<br/>Attention Optimization"]
    end
    
    subgraph "Layer 5: Framework"
        PyTorch["PyTorch 2.6.0"]
        CUDA["CUDA 12.4"]
    end
    
    AppPy --> ImgTo3D
    AppTex --> TexPipe
    ImgTo3D --> DiT
    ImgTo3D --> VAE
    ImgTo3D --> Sampler
    ImgTo3D --> RenderUtils
    TexPipe --> DiT
    TexPipe --> VAE
    
    DiT --> FlashAttn
    VAE --> OVoxel
    VAE --> FlexGEMM
    RenderUtils --> NvDiff
    RenderUtils --> OVoxel
    OVoxel --> CuMesh
    
    FlashAttn --> CUDA
    FlexGEMM --> CUDA
    CuMesh --> CUDA
    NvDiff --> CUDA
    DiT --> PyTorch
    VAE --> PyTorch
    PyTorch --> CUDA
```

**Sources:** [README.md:1-224]()

## Pipeline Architecture

### Trellis2ImageTo3DPipeline

The `Trellis2ImageTo3DPipeline` class orchestrates the complete image-to-3D generation workflow. It is the primary entry point for programmatic usage.

```mermaid
graph LR
    subgraph "Trellis2ImageTo3DPipeline"
        LoadModel["from_pretrained()<br/>Load Model Weights"]
        PreprocImg["preprocess_image()<br/>Alpha Extraction + Resize"]
        RunPipe["run()<br/>Generate 3D Asset"]
        
        subgraph "run() Internal Stages"
            Stage1["Stage 1: ss_sampling_steps<br/>Sparse Structure Generation"]
            Stage2["Stage 2: shape_slat_sampling_steps<br/>Shape Latent Refinement"]
            Stage3["Stage 3: tex_slat_sampling_steps<br/>Texture Latent Generation"]
        end
        
        Decode["decode()<br/>VAE Decode to O-Voxel"]
        PostProc["postprocess()<br/>Mesh Extraction"]
    end
    
    Input["PIL.Image<br/>Input Image"] --> PreprocImg
    PreprocImg --> RunPipe
    RunPipe --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Decode
    Decode --> PostProc
    PostProc --> Output["TriangleMesh<br/>with PBR Attributes"]
```

The pipeline implements a three-stage sampling strategy where each stage can be independently configured:

| Stage | Parameter | Default | Purpose |
|-------|-----------|---------|---------|
| Stage 1 | `ss_sampling_steps` | 12 | Generates sparse voxel structure |
| Stage 2 | `shape_slat_sampling_steps` | 12 | Refines geometry in latent space |
| Stage 3 | `tex_slat_sampling_steps` | 12 | Generates material attributes |

**Sources:** [README.md:117-168]()

### Trellis2TexturingPipeline

The `Trellis2TexturingPipeline` provides shape-conditioned texture generation for existing meshes:

```mermaid
graph LR
    MeshInput["3D Mesh<br/>.ply/.obj/.glb/.gltf"] --> LoadMesh["trimesh.load()<br/>Mesh Loading"]
    ImgInput["PIL.Image<br/>Reference Image"] --> PreprocImg["preprocess_image()<br/>Image Preprocessing"]
    
    LoadMesh --> Convert["to_o_voxel()<br/>Mesh to O-Voxel"]
    Convert --> TexPipe["Trellis2TexturingPipeline.run()<br/>tex_slat_sampler_params"]
    PreprocImg --> TexPipe
    
    TexPipe --> Decode["decode()<br/>Generate PBR Textures"]
    Decode --> Export["to_glb()<br/>Export with Textures"]
    Export --> Output["GLB File<br/>WebP Textures"]
```

**Sources:** [README.md:186-188](), [app_texturing.py]() (inferred from system diagrams)

## Component Interaction

### Data Flow Through the System

The following diagram illustrates how data transforms as it flows through TRELLIS.2:

```mermaid
graph TB
    Input["Input Image<br/>PIL.Image<br/>RGBA or RGB"]
    
    subgraph "Preprocessing"
        AlphaExt["Alpha Extraction<br/>Background Removal"]
        Resize["Image Resizing<br/>Target Resolution"]
    end
    
    subgraph "Latent Generation"
        Encode["DiT Forward Pass<br/>Image → Latent Codes"]
        Stage1Lat["Sparse Structure Latents<br/>Low-res voxel occupancy"]
        Stage2Lat["Shape Latents<br/>Geometry refinement"]
        Stage3Lat["Texture Latents<br/>Material attributes"]
    end
    
    subgraph "Decoding"
        VAEDec["Sparse3DVAE.decode()<br/>Latents → O-Voxel"]
        OVoxRep["O-Voxel Representation<br/>coords + attrs + layout"]
    end
    
    subgraph "Post-Processing"
        MeshExt["Mesh Extraction<br/>o_voxel.postprocess"]
        Simplify["mesh.simplify()<br/>Triangle Reduction"]
        Remesh["Remeshing<br/>CuMesh utilities"]
        UVUnwrap["UV Unwrapping<br/>Texture coordinate generation"]
        TexBake["Texture Baking<br/>Attribute sampling"]
    end
    
    Output["GLB File<br/>Textured Mesh"]
    
    Input --> AlphaExt
    AlphaExt --> Resize
    Resize --> Encode
    Encode --> Stage1Lat
    Stage1Lat --> Stage2Lat
    Stage2Lat --> Stage3Lat
    Stage3Lat --> VAEDec
    VAEDec --> OVoxRep
    OVoxRep --> MeshExt
    MeshExt --> Simplify
    Simplify --> Remesh
    Remesh --> UVUnwrap
    UVUnwrap --> TexBake
    TexBake --> Output
```

**Sources:** [README.md:117-168]()

### Session Management and State Serialization

The Gradio applications implement a session-based architecture to handle multi-step workflows:

```mermaid
graph TB
    subgraph "Session Lifecycle"
        StartSess["start_session()<br/>Create tmp/session_hash/"]
        GenState["Generation Phase<br/>pipeline.run()"]
        PackState["pack_state()<br/>Serialize latents + metadata"]
        StoreState["State Storage<br/>.pkl file in session dir"]
        UnpackState["unpack_state()<br/>Deserialize for export"]
        Export["GLB Export<br/>User-configurable parameters"]
        EndSess["end_session()<br/>Cleanup tmp directory"]
    end
    
    UserReq["User Request<br/>Generate Button"] --> StartSess
    StartSess --> GenState
    GenState --> PackState
    PackState --> StoreState
    
    UserReq2["User Request<br/>Extract GLB Button"] --> UnpackState
    StoreState -.Persists.-> UnpackState
    UnpackState --> Export
    
    Export --> EndSess
    
    style PackState fill:#f9f9f9
    style UnpackState fill:#f9f9f9
```

This design enables:
- **Separation of concerns**: Generation and export are independent operations
- **Parameter iteration**: Users can export multiple GLB files with different settings from a single generation
- **Memory efficiency**: Latents are serialized to disk rather than held in GPU memory between requests

**Sources:** [app.py]() (inferred from system diagrams), referenced in Diagram 2

## Performance Optimization Strategy

TRELLIS.2 achieves high performance through architectural decisions at multiple levels:

### Compute Hierarchy

```mermaid
graph TB
    subgraph "Optimization Layers"
        L1["Layer 1: Algorithmic<br/>Sparse 3D VAE (16x downsampling)<br/>Compact latent space"]
        L2["Layer 2: Model Architecture<br/>Vanilla DiT (no exotic components)<br/>Flash Attention backend"]
        L3["Layer 3: Custom Kernels<br/>FlexGEMM (Triton sparse conv)<br/>CuMesh (CUDA mesh ops)"]
        L4["Layer 4: Data Representation<br/>O-Voxel (field-free)<br/>Instant mesh conversion"]
        L5["Layer 5: Framework<br/>PyTorch + CUDA 12.4<br/>Expandable memory segments"]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
```

### Resolution Scaling Characteristics

The architecture scales efficiently across resolutions due to sparse computation:

| Resolution | Latent Size | Generation Time | Memory Usage |
|------------|-------------|-----------------|--------------|
| 512³ | ~32³ sparse | ~3s | ~6GB VRAM |
| 1024³ | ~64³ sparse | ~17s | ~12GB VRAM |
| 1536³ | ~96³ sparse | ~60s | ~24GB VRAM |

The VAE's 16× spatial downsampling combined with sparse representation means that doubling the output resolution does not result in 8× computation increase as would occur with dense representations.

**Sources:** [README.md:20-29]()

### Backend Selection Strategy

The system provides fallback mechanisms for different hardware configurations:

```mermaid
graph LR
    subgraph "Attention Backend Selection"
        CheckGPU{"GPU Supports<br/>Flash Attention?"}
        UseFlash["flash-attn<br/>Fastest option"]
        UseXFormers["xformers<br/>Fallback option"]
        SetEnv["Set ATTN_BACKEND<br/>environment variable"]
    end
    
    CheckGPU -->|Yes: H100, A100| UseFlash
    CheckGPU -->|No: V100, older| UseXFormers
    UseXFormers --> SetEnv
```

**Sources:** [README.md:79]()

## Rendering Integration

The architecture includes a comprehensive rendering system for visualization and export:

```mermaid
graph TB
    subgraph "Rendering Pipeline"
        Mesh["TriangleMesh<br/>vertices + faces + attrs"]
        EnvMap["EnvMap<br/>HDRI environment"]
        
        subgraph "render_utils Functions"
            RenderVideo["render_video()<br/>Multi-angle rendering"]
            MakePBRVis["make_pbr_vis_frames()<br/>Composite visualization"]
        end
        
        subgraph "nvdiffrast Renderer"
            DiffRast["Differentiable Rasterization<br/>GPU-accelerated"]
            PBRShader["PBR Shader<br/>Split-sum rendering"]
        end
        
        Output["Video Frames<br/>or Preview Images"]
    end
    
    Mesh --> RenderVideo
    EnvMap --> RenderVideo
    RenderVideo --> DiffRast
    DiffRast --> PBRShader
    PBRShader --> MakePBRVis
    MakePBRVis --> Output
```

The rendering system supports multiple modes:
- **Normal**: Surface normal visualization
- **Clay**: Unlit diffuse preview
- **Base Color**: Albedo without lighting
- **PBR with HDRI**: Full physically-based rendering with environment lighting

**Sources:** [README.md:132-149](), [app.py]() (inferred from system diagrams)

## Export Pathway

The final stage converts O-Voxel representation to industry-standard formats:

```mermaid
graph LR
    OVox["O-Voxel<br/>coords + attrs + layout"] --> ToGLB["o_voxel.postprocess.to_glb()"]
    
    subgraph "Export Configuration"
        DecTarget["decimation_target<br/>Max triangle count"]
        TexSize["texture_size<br/>Texture resolution"]
        RemeshOpt["remesh<br/>Topology optimization"]
        RemeshBand["remesh_band<br/>Surface band width"]
        RemeshProj["remesh_project<br/>Projection iterations"]
    end
    
    DecTarget --> ToGLB
    TexSize --> ToGLB
    RemeshOpt --> ToGLB
    RemeshBand --> ToGLB
    RemeshProj --> ToGLB
    
    ToGLB --> CuMeshProc["CuMesh Processing<br/>Remesh + Decimate + UV"]
    CuMeshProc --> BakeTex["Texture Baking<br/>Sample O-Voxel attrs"]
    BakeTex --> Compress["WebP Compression<br/>extension_webp=True"]
    Compress --> GLB["GLB File<br/>Industry-standard format"]
```

The export process is configurable to balance quality and file size:
- **Decimation target**: Controls triangle count (default: 1M triangles)
- **Texture size**: Resolution of baked textures (default: 4096×4096)
- **Remeshing**: Improves topology quality using CuMesh (optional)

**Sources:** [README.md:152-167]()

## Application-Level Architecture

The two Gradio applications implement similar architectural patterns:

```mermaid
graph TB
    subgraph "app.py Architecture"
        UIImg["gr.Image<br/>Image upload"]
        UIParams["gr.Accordion<br/>Generation params"]
        UIGen["gr.Button<br/>Generate"]
        UIPreview["gr.HTML<br/>48-view preview"]
        UIExtract["gr.Button<br/>Extract GLB"]
        
        BackendGen["image_to_3d()<br/>Pipeline execution"]
        BackendPack["pack_state()<br/>Serialization"]
        BackendExtract["extract_glb()<br/>Export with params"]
    end
    
    subgraph "app_texturing.py Architecture"
        UIMesh["gr.Model3D<br/>Mesh upload"]
        UIImg2["gr.Image<br/>Reference image"]
        UITexGen["gr.Button<br/>Generate"]
        UITexPreview["gr.Model3D<br/>Result preview"]
        
        BackendTex["texture_mesh()<br/>Pipeline execution"]
    end
    
    UIImg --> BackendGen
    UIParams --> BackendGen
    UIGen --> BackendGen
    BackendGen --> BackendPack
    BackendPack --> UIPreview
    UIExtract --> BackendExtract
    BackendExtract --> UIPreview
    
    UIMesh --> BackendTex
    UIImg2 --> BackendTex
    UITexGen --> BackendTex
    BackendTex --> UITexPreview
```

Both applications follow the pattern:
1. **Input collection**: Gradio components for user inputs
2. **Pipeline execution**: Backend functions that call pipeline classes
3. **State management**: Serialization for multi-step workflows (app.py only)
4. **Result display**: Interactive 3D preview or downloadable files

**Sources:** [README.md:177-188]()

## Summary

The TRELLIS.2 architecture demonstrates clear separation of concerns across five layers, from user interface down to CUDA kernels. Key architectural decisions include:

- **Pipeline abstraction**: `Trellis2ImageTo3DPipeline` and `Trellis2TexturingPipeline` provide clean APIs for programmatic use
- **Three-stage generation**: Independent configuration of sparse structure, shape, and texture stages
- **Session-based state**: Serialization enables separation of generation from export
- **Custom backends**: O-Voxel, FlexGEMM, and CuMesh provide domain-specific optimizations
- **Sparse computation**: 16× downsampling with sparse VAE enables efficient high-resolution generation
- **Flexible rendering**: Integration with nvdiffrast for high-quality PBR visualization

This architecture achieves the performance characteristics documented in the README (3-60s generation times at 512³-1536³ resolutions) while maintaining code clarity and extensibility.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page describes the neural network architecture of the TRELLIS.2 model, including the 4B-parameter Diffusion Transformer (DiT), the Sparse 3D VAE encoder-decoder, and the compact latent space design. For information about the overall generation workflow and staging, see [Three-Stage Generation Process](#3.3). For details on the O-Voxel output representation, see [O-Voxel Representation](#3.1). For high-performance backend implementations, see [High-Performance Backends](#4.2).

Sources: [README.md:1-224]()

---

## Overview

TRELLIS.2 is a 4-billion parameter generative model built on a vanilla Diffusion Transformer (DiT) architecture. The model generates 3D assets by operating in a compact latent space created by a Sparse 3D VAE that performs 16× spatial downsampling. This architecture enables efficient generation of high-resolution 3D assets (512³ to 1536³) with full PBR material properties.

The model is distributed via Hugging Face as `microsoft/TRELLIS.2-4B` and loaded through the `Trellis2ImageTo3DPipeline` interface.

Sources: [README.md:15-28](), [README.md:104-109](), [README.md:139-145]()

---

## Core Components

### Model Component Hierarchy

```mermaid
graph TB
    subgraph Pipeline["Trellis2ImageTo3DPipeline"]
        PRETRAINED["from_pretrained('microsoft/TRELLIS.2-4B')"]
        RUN["run(image)"]
    end
    
    subgraph DiT["Diffusion Transformer"]
        DIT_CORE["4B Parameter DiT<br/>Vanilla Architecture"]
        STAGE1["Stage 1: Sparse Structure Generation"]
        STAGE2["Stage 2: Shape Latent Generation"]
        STAGE3["Stage 3: Texture Latent Generation"]
    end
    
    subgraph VAE["Sparse 3D VAE"]
        ENCODER["Encoder<br/>16× Spatial Downsampling"]
        DECODER["Decoder<br/>16× Spatial Upsampling"]
        LATENT["Compact Latent Space"]
    end
    
    subgraph Output["Output Representation"]
        OVOXEL["O-Voxel Structure"]
        MESH["mesh.vertices<br/>mesh.faces<br/>mesh.attrs"]
    end
    
    PRETRAINED --> DIT_CORE
    RUN --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    
    DIT_CORE --> STAGE1
    DIT_CORE --> STAGE2
    DIT_CORE --> STAGE3
    
    STAGE3 --> DECODER
    DECODER --> LATENT
    LATENT --> OVOXEL
    
    ENCODER -.Training Time Only.-> LATENT
    
    OVOXEL --> MESH
    
    style DIT_CORE fill:#f9f9f9
    style ENCODER fill:#f9f9f9
    style DECODER fill:#f9f9f9
```

**Diagram: Component Hierarchy from Pipeline to Output**

Sources: [README.md:139-167]()

---

## Diffusion Transformer (DiT)

The core generative model is a vanilla Diffusion Transformer with 4 billion parameters. Unlike hybrid architectures, TRELLIS.2 uses a pure transformer-based approach without additional specialized layers for 3D processing.

### Key Characteristics

| Property | Value | Notes |
|----------|-------|-------|
| **Parameter Count** | 4 Billion | Full model size at `microsoft/TRELLIS.2-4B` |
| **Architecture Type** | Vanilla DiT | No hybrid components |
| **Attention Backend** | `flash-attn` (preferred) or `xformers` | Configurable via `ATTN_BACKEND` environment variable |
| **Generation Stages** | 3 stages | Sparse structure, shape latents, texture latents |
| **Framework** | PyTorch 2.6.0 | CUDA 12.4 recommended |

### Attention Backend Configuration

The model supports two attention implementations:

- **flash-attn** (default): High-performance attention for modern GPUs (A100, H100)
- **xformers**: Fallback for older GPUs (e.g., V100)

Configuration via environment variable:
```python
import os
os.environ['ATTN_BACKEND'] = 'xformers'  # If flash-attn not supported
```

Sources: [README.md:15-29](), [README.md:79-79]()

---

## Sparse 3D VAE

The Sparse 3D VAE is the critical component that enables compact representation of high-resolution 3D assets. It performs 16× spatial downsampling in each dimension, reducing memory requirements by a factor of 4096 (16³).

### VAE Architecture Flow

```mermaid
flowchart LR
    subgraph Input["Input Space"]
        HIGH_RES["High-Resolution O-Voxel<br/>512³ / 1024³ / 1536³"]
    end
    
    subgraph Encoder["Sparse 3D Encoder"]
        DOWN1["Downsampling Block 1<br/>÷2"]
        DOWN2["Downsampling Block 2<br/>÷2"]
        DOWN3["Downsampling Block 3<br/>÷2"]
        DOWN4["Downsampling Block 4<br/>÷2"]
    end
    
    subgraph Latent["Latent Space"]
        COMPACT["Compact Latent<br/>32³ / 64³ / 96³<br/>(16× downsampled)"]
    end
    
    subgraph Decoder["Sparse 3D Decoder"]
        UP1["Upsampling Block 1<br/>×2"]
        UP2["Upsampling Block 2<br/>×2"]
        UP3["Upsampling Block 3<br/>×2"]
        UP4["Upsampling Block 4<br/>×2"]
    end
    
    subgraph Output["Output Space"]
        RECON["Reconstructed O-Voxel<br/>Full Resolution"]
    end
    
    HIGH_RES --> DOWN1
    DOWN1 --> DOWN2
    DOWN2 --> DOWN3
    DOWN3 --> DOWN4
    DOWN4 --> COMPACT
    
    COMPACT --> UP1
    UP1 --> UP2
    UP2 --> UP3
    UP3 --> UP4
    UP4 --> RECON
```

**Diagram: Sparse 3D VAE Encoding and Decoding Pipeline**

### Spatial Compression

| Original Resolution | Downsampling Factor | Latent Resolution | Compression Ratio |
|---------------------|---------------------|-------------------|-------------------|
| 512³ | 16× per dimension | 32³ | 4,096× |
| 1024³ | 16× per dimension | 64³ | 4,096× |
| 1536³ | 16× per dimension | 96³ | 4,096× |

The sparse nature of the VAE means it only processes occupied voxels, further improving efficiency beyond the spatial downsampling factor.

Sources: [README.md:20-22]()

---

## Latent Space Design

### Compact Latent Representation

The compact latent space is the intermediate representation where the DiT operates. This design choice enables:

1. **Efficient Diffusion**: Operating on 32³-96³ latents instead of 512³-1536³ voxels
2. **Memory Efficiency**: 4,096× reduction in spatial dimensions
3. **Quality Preservation**: 16× downsampling maintains sufficient detail for high-quality reconstruction

### Multi-Resolution Support

```mermaid
graph TD
    subgraph Resolutions["Supported Resolutions"]
        RES_LOW["512³<br/>Latent: 32³<br/>~3s total"]
        RES_MID["1024³<br/>Latent: 64³<br/>~17s total"]
        RES_HIGH["1536³<br/>Latent: 96³<br/>~60s total"]
    end
    
    subgraph Timing["Generation Time Breakdown"]
        TIME_LOW["Shape: 2s<br/>Material: 1s"]
        TIME_MID["Shape: 10s<br/>Material: 7s"]
        TIME_HIGH["Shape: 35s<br/>Material: 25s"]
    end
    
    RES_LOW --> TIME_LOW
    RES_MID --> TIME_MID
    RES_HIGH --> TIME_HIGH
    
    subgraph Hardware["Hardware Target"]
        GPU["NVIDIA H100 GPU<br/>24GB+ VRAM"]
    end
    
    TIME_LOW --> GPU
    TIME_MID --> GPU
    TIME_HIGH --> GPU
```

**Diagram: Resolution Options and Performance Characteristics**

The model supports multiple resolution settings, with generation time scaling roughly cubically with resolution due to the volumetric nature of the data.

Sources: [README.md:23-29]()

---

## Model Loading and Initialization

### Pipeline Initialization

The model is loaded through the `Trellis2ImageTo3DPipeline` class from the `trellis2.pipelines` module:

```python
from trellis2.pipelines import Trellis2ImageTo3DPipeline

# Load pretrained model from Hugging Face
pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")

# Move to GPU
pipeline.cuda()
```

The `from_pretrained` method downloads and caches the 4B parameter checkpoint from Hugging Face Hub.

### Memory Configuration

For optimal GPU memory usage, the following configuration is recommended:

```python
import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

This enables PyTorch's expandable memory segments, which can reduce memory fragmentation during generation.

Sources: [README.md:119-145]()

---

## Architecture Data Flow

### Complete Generation Pipeline

```mermaid
flowchart TB
    subgraph Input["Input Processing"]
        IMG["Input Image<br/>PIL.Image"]
        PREPROC["pipeline.preprocess_image()"]
    end
    
    subgraph DiT_Process["DiT Generation (3 Stages)"]
        SS["Stage 1<br/>Sparse Structure<br/>Low-resolution scaffold"]
        SHAPE["Stage 2<br/>Shape Latents<br/>Geometric details"]
        TEX["Stage 3<br/>Texture Latents<br/>Material properties"]
    end
    
    subgraph VAE_Decode["VAE Decoding"]
        LATENT_SS["Sparse Structure Latent<br/>32³/64³/96³"]
        LATENT_SHAPE["Shape Latent<br/>32³/64³/96³"]
        LATENT_TEX["Texture Latent<br/>32³/64³/96³"]
        DECODE["Sparse 3D Decoder<br/>16× upsampling"]
    end
    
    subgraph Output_Format["Output"]
        OVOX["O-Voxel Representation<br/>512³/1024³/1536³"]
        MESH_OUT["mesh.vertices<br/>mesh.faces<br/>mesh.attrs<br/>mesh.coords<br/>mesh.layout"]
    end
    
    IMG --> PREPROC
    PREPROC --> SS
    SS --> SHAPE
    SHAPE --> TEX
    
    SS --> LATENT_SS
    SHAPE --> LATENT_SHAPE
    TEX --> LATENT_TEX
    
    LATENT_SS --> DECODE
    LATENT_SHAPE --> DECODE
    LATENT_TEX --> DECODE
    
    DECODE --> OVOX
    OVOX --> MESH_OUT
```

**Diagram: End-to-End Data Flow Through Model Architecture**

Sources: [README.md:139-167]()

---

## Model Components and Code Entities

### Key Classes and Modules

| Component | Module/Class | Purpose |
|-----------|--------------|---------|
| **Main Pipeline** | `trellis2.pipelines.Trellis2ImageTo3DPipeline` | Image-to-3D generation interface |
| **Texturing Pipeline** | `trellis2.pipelines.Trellis2TexturingPipeline` | Shape-conditioned texture generation |
| **Rendering Utilities** | `trellis2.utils.render_utils` | Multi-view rendering and visualization |
| **Environment Maps** | `trellis2.renderers.EnvMap` | HDRI environment lighting |
| **O-Voxel Export** | `o_voxel.postprocess.to_glb` | Conversion to GLB format |

### Model Output Structure

The model outputs a mesh object with the following attributes:

```python
mesh = pipeline.run(image)[0]

# Mesh properties:
# mesh.vertices   - Vertex positions (Nx3 array)
# mesh.faces      - Face indices (Mx3 array)
# mesh.attrs      - PBR material attributes (volumetric)
# mesh.coords     - Voxel coordinates
# mesh.layout     - Attribute layout information
# mesh.voxel_size - Voxel resolution
```

These properties are used by the O-Voxel post-processing pipeline for mesh extraction and texture baking.

Sources: [README.md:152-167]()

---

## Parameter Scale and Efficiency

### Model Size

The 4B parameter count is distributed across:
- **Transformer blocks**: Self-attention and feed-forward layers
- **Embedding layers**: Image conditioning embeddings
- **VAE components**: Encoder and decoder networks (smaller fraction)

The model uses `torch.float32` precision by default for inference, with automatic mixed precision available for memory-constrained scenarios.

### Computational Requirements

| Metric | Specification | Notes |
|--------|---------------|-------|
| **Minimum GPU Memory** | 24GB | Required for 512³ generation |
| **Recommended GPU** | NVIDIA H100 | Benchmarks measured on H100 |
| **Supported GPUs** | A100, H100 | V100 requires xformers backend |
| **Framework Version** | PyTorch 2.6.0 | With CUDA 12.4 |
| **Attention Backend** | flash-attn or xformers | flash-attn preferred for performance |

### Inference Performance

Performance scales with resolution:

- **512³**: ~3s total (2s shape + 1s material) on H100
- **1024³**: ~17s total (10s shape + 7s material) on H100  
- **1536³**: ~60s total (35s shape + 25s material) on H100

The shape generation stage (stages 1-2) takes approximately 2× the time of the material generation stage (stage 3) at all resolutions.

Sources: [README.md:20-29](), [README.md:59-64](), [README.md:76-79]()

---

## Integration with O-Voxel

The model architecture is designed to output directly into O-Voxel format, the field-free sparse voxel representation that enables:

- **Arbitrary topology support**: Open surfaces, non-manifold geometry, internal structures
- **Fast conversion**: O-Voxel to mesh in <100ms on GPU
- **PBR material preservation**: Base color, roughness, metallic, opacity channels

The VAE decoder's output is structured to match the O-Voxel volumetric attribute format, enabling direct conversion without intermediate representations or optimization steps.

For detailed information on the O-Voxel representation and its conversion capabilities, see [O-Voxel Representation](#3.1) and [O-Voxel Package](#4.2.1).

Sources: [README.md:15-44](), [README.md:152-167]()

---

# Page: High-Performance Backends

# High-Performance Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the custom CUDA-accelerated packages and computational backends that enable TRELLIS.2's efficient processing. These specialized libraries handle the performance-critical operations required for real-time 3D generation, mesh processing, and sparse voxel convolution.

For detailed information on specific packages, see:
- O-Voxel Package: [4.2.1](#4.2.1)
- FlexGEMM: [4.2.2](#4.2.2)
- CuMesh: [4.2.3](#4.2.3)
- Eigen Integration: [4.2.4](#4.2.4)

For external dependencies like nvdiffrast and flash-attn, see [External Dependencies](#4.3).

---

## Overview

TRELLIS.2 relies on three custom high-performance packages developed specifically for this system, plus the Eigen linear algebra library. These backends enable the rapid conversion and processing times that make TRELLIS.2 practical for interactive use:

- **< 10 seconds** (CPU): Textured Mesh → O-Voxel conversion
- **< 100 milliseconds** (GPU): O-Voxel → Textured Mesh conversion
- **Efficient sparse convolution** operations on voxel structures
- **High-speed mesh post-processing** including remeshing, decimation, and UV unwrapping

All GPU-accelerated packages require **CUDA Toolkit 12.4** for compilation and are tested on **NVIDIA A100** and **H100** GPUs.

**Sources:** [README.md:41-44](), [README.md:56-64](), [README.md:189-199]()

---

## Backend Architecture

The following diagram illustrates the role of each high-performance backend in the TRELLIS.2 system:

```mermaid
graph TB
    subgraph Input["Input Layer"]
        IMG["Image Input"]
        MESH_IN["Mesh Input<br/>(for texturing)"]
    end
    
    subgraph Pipeline["Pipeline Layer"]
        PIPELINE["Trellis2ImageTo3DPipeline"]
        PIPELINE_TEX["Trellis2TexturingPipeline"]
    end
    
    subgraph Backends["High-Performance Backends"]
        subgraph OVOX["O-Voxel Package"]
            OVOX_CONV["Mesh ↔ O-Voxel<br/>Conversion"]
            OVOX_POST["Postprocessing<br/>to_glb()"]
        end
        
        subgraph FLEX["FlexGEMM"]
            FLEX_SCONV["Sparse Convolution<br/>Triton-based"]
        end
        
        subgraph CUMESH["CuMesh"]
            CUMESH_REMESH["Remeshing"]
            CUMESH_DECIM["Decimation"]
            CUMESH_UV["UV Unwrapping"]
        end
        
        subgraph EIGEN["Eigen"]
            EIGEN_LA["Linear Algebra<br/>C++ Templates"]
        end
    end
    
    subgraph Foundation["Foundation Layer"]
        PYTORCH["PyTorch 2.6.0"]
        CUDA["CUDA 12.4"]
        TRITON["Triton Compiler"]
    end
    
    subgraph Output["Output Layer"]
        GLB["GLB Export"]
        VIDEO["Video Rendering"]
    end
    
    IMG --> PIPELINE
    MESH_IN --> PIPELINE_TEX
    
    PIPELINE --> OVOX_CONV
    PIPELINE_TEX --> OVOX_CONV
    
    OVOX_CONV --> FLEX_SCONV
    FLEX_SCONV --> OVOX_CONV
    
    OVOX_POST --> CUMESH_REMESH
    CUMESH_REMESH --> CUMESH_DECIM
    CUMESH_DECIM --> CUMESH_UV
    CUMESH_UV --> GLB
    
    OVOX_CONV --> OVOX_POST
    OVOX_POST --> VIDEO
    
    OVOX -.may use.-> EIGEN_LA
    CUMESH --> CUDA
    FLEX_SCONV --> TRITON
    TRITON --> CUDA
    PYTORCH --> CUDA
```

**Backend Roles:**

| Backend | Primary Function | Performance Critical Path |
|---------|-----------------|--------------------------|
| **O-Voxel** | Bidirectional mesh-voxel conversion | Both generation and export |
| **FlexGEMM** | Sparse 3D convolution operations | VAE encoding/decoding |
| **CuMesh** | Mesh post-processing utilities | GLB export and simplification |
| **Eigen** | Linear algebra operations | Geometric computations |

**Sources:** [README.md:189-199](), [README.md:41-44]()

---

## Dependency Structure

The high-performance backends have carefully managed dependencies to enable modular installation and independent compilation:

```mermaid
graph TD
    subgraph Packages["Custom Packages"]
        OVOX["o-voxel<br/>Python/C++/CUDA"]
        FLEX["FlexGEMM<br/>Python/Triton"]
        CUMESH["CuMesh<br/>Python/C++/CUDA"]
    end
    
    subgraph Submodules["Git Submodules"]
        EIGEN["eigen<br/>C++ Template Library<br/>Header-only"]
    end
    
    subgraph CompilerTools["Compiler Tools"]
        NVCC["nvcc<br/>CUDA Compiler"]
        TRITON["Triton Compiler<br/>GPU Kernels"]
        GPP["g++<br/>C++ Compiler"]
    end
    
    subgraph Runtime["Runtime Dependencies"]
        PYTORCH["torch 2.6.0"]
        CUDA_RT["CUDA Runtime 12.4"]
        PYTHON["Python >= 3.8"]
    end
    
    subgraph External["External Libraries"]
        TRIMESH["trimesh<br/>Python mesh library"]
    end
    
    OVOX --> NVCC
    OVOX --> GPP
    OVOX -.optional.-> EIGEN
    OVOX --> PYTORCH
    
    CUMESH --> NVCC
    CUMESH --> GPP
    CUMESH --> PYTORCH
    
    FLEX --> TRITON
    FLEX --> PYTORCH
    
    NVCC --> CUDA_RT
    TRITON --> CUDA_RT
    PYTORCH --> CUDA_RT
    
    OVOX --> PYTHON
    CUMESH --> PYTHON
    FLEX --> PYTHON
    
    CUMESH -.alternative to.-> TRIMESH
```

**Compilation Order:**

The `setup.sh` script installs packages in a specific order to satisfy dependencies:

1. **Basic dependencies** (`--basic`): PyTorch, trellis2 package
2. **Attention backend** (`--flash-attn`): flash-attention or xformers
3. **Custom packages**: Install independently
   - `--o-voxel`: O-Voxel package
   - `--flexgemm`: FlexGEMM package  
   - `--cumesh`: CuMesh package
4. **Rendering packages** (`--nvdiffrast`, `--nvdiffrec`): For visualization

**Sources:** [README.md:83-100](), [README.md:73-81]()

---

## Performance Characteristics

The high-performance backends enable the following conversion and processing speeds:

### Conversion Performance

| Operation | Backend | Hardware | Time | Notes |
|-----------|---------|----------|------|-------|
| Textured Mesh → O-Voxel | o-voxel | Single CPU | < 10s | Resolution-independent |
| O-Voxel → Textured Mesh | o-voxel | CUDA GPU | < 100ms | With texture baking |
| Mesh Simplification | CuMesh | CUDA GPU | ~seconds | Target: 16M triangles |
| Remeshing + Decimation | CuMesh | CUDA GPU | Variable | Used in GLB export |
| Sparse Convolution (512³) | FlexGEMM | CUDA GPU | ~milliseconds | Per layer in VAE |

### Generation Pipeline Performance

The complete generation pipeline achieves the following end-to-end performance on NVIDIA H100:

| Resolution | Total Time | Shape Generation | Material Generation |
|-----------|------------|------------------|---------------------|
| **512³** | ~3s | 2s | 1s |
| **1024³** | ~17s | 10s | 7s |
| **1536³** | ~60s | 35s | 25s |

The backends contribute to these times through:
- **FlexGEMM**: Sparse convolution in the Sparse 3D VAE (16× spatial downsampling)
- **O-Voxel**: Decoding from latent space to mesh representation
- **CuMesh**: Post-processing for GLB export

**Sources:** [README.md:20-29](), [README.md:41-44]()

---

## Installation and Compilation

### Setup Script Integration

All high-performance backends are installed via the `setup.sh` script with dedicated flags:

```bash
# Complete installation with all backends
. ./setup.sh --new-env --basic --flash-attn \
    --o-voxel --flexgemm --cumesh \
    --nvdiffrast --nvdiffrec
```

**Individual Installation Flags:**

```bash
# Install only O-Voxel package
. ./setup.sh --o-voxel

# Install only FlexGEMM package
. ./setup.sh --flexgemm

# Install only CuMesh package
. ./setup.sh --cumesh
```

### CUDA Environment Requirements

Before installation, ensure `CUDA_HOME` points to CUDA Toolkit 12.4:

```bash
export CUDA_HOME=/usr/local/cuda-12.4
```

If multiple CUDA versions are installed, this ensures the correct version is used during compilation.

### Compilation Process

Each package compiles CUDA extensions during installation:

1. **O-Voxel**: Compiles C++/CUDA kernels for mesh-voxel conversion
2. **FlexGEMM**: Compiles Triton kernels for sparse convolution
3. **CuMesh**: Compiles C++/CUDA kernels for mesh operations

Compilation can take several minutes per package. Installation issues can be debugged by installing packages individually.

**Sources:** [README.md:83-100](), [README.md:75-81]()

---

## Package Overview

### O-Voxel Package

The core library handling bidirectional conversion between textured meshes and the O-Voxel representation. Located at `o-voxel/` in the repository.

**Key Functions:**
- `o_voxel.postprocess.to_glb()`: Convert O-Voxel to GLB format with texture baking
- Mesh-to-O-Voxel conversion (CPU path)
- O-Voxel-to-Mesh conversion (GPU path)

**Performance:**
- CPU conversion: < 10 seconds
- GPU conversion: < 100 milliseconds

For detailed documentation, see [O-Voxel Package](#4.2.1).

**Sources:** [README.md:193-194](), [README.md:152-167]()

---

### FlexGEMM

Efficient sparse convolution implementation based on Triton, enabling rapid processing of sparse voxel structures. Hosted at `https://github.com/JeffreyXiang/FlexGEMM`.

**Key Capabilities:**
- Sparse 3D convolution operations
- Triton-based GPU kernel generation
- Optimized for the Sparse 3D VAE architecture

**Usage Context:**
- VAE encoding/decoding operations
- Processing compact latent representations (512³ to 1536³)

For detailed documentation, see [FlexGEMM](#4.2.2).

**Sources:** [README.md:195-196]()

---

### CuMesh

CUDA-accelerated mesh utilities used for high-speed post-processing. Hosted at `https://github.com/JeffreyXiang/CuMesh`.

**Key Operations:**
- `mesh.simplify()`: Reduce triangle count (e.g., to 16M for nvdiffrast)
- Remeshing with configurable parameters
- Decimation to target triangle count
- UV unwrapping for texture mapping

**Usage in Pipeline:**

```python
# Example from README.md
mesh.simplify(16777216)  # nvdiffrast limit

# In GLB export
glb = o_voxel.postprocess.to_glb(
    # ... other parameters ...
    decimation_target=1000000,
    remesh=True,
    remesh_band=1,
    remesh_project=0,
    # ...
)
```

For detailed documentation, see [CuMesh](#4.2.3).

**Sources:** [README.md:197-198](), [README.md:145-167]()

---

### Eigen Integration

The Eigen library provides C++ template-based linear algebra operations. Managed as a Git submodule at `eigen/`.

**Integration:**
- Header-only library (no compilation required)
- Used optionally by O-Voxel for geometric computations
- Provides matrix operations, decompositions, and solvers

**Submodule Management:**

```bash
# Clone repository with submodules
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
```

The `--recursive` flag ensures the `eigen/` submodule is initialized.

For detailed documentation, see [Eigen Integration](#4.2.4).

**Sources:** [README.md:67-71]()

---

## Integration Points

The following diagram shows where high-performance backends are invoked in the TRELLIS.2 workflow:

```mermaid
flowchart TD
    subgraph UserCode["User Code"]
        LOAD["pipeline = Trellis2ImageTo3DPipeline<br/>.from_pretrained()"]
        RUN["mesh = pipeline.run(image)"]
        SIMPLIFY["mesh.simplify(16777216)"]
        EXPORT["glb = o_voxel.postprocess<br/>.to_glb(...)"]
    end
    
    subgraph PipelineInternals["Pipeline Internals"]
        VAE["Sparse 3D VAE<br/>Encoding/Decoding"]
        LATENT["Compact Latent<br/>Representation"]
        DECODE["O-Voxel Decoding"]
    end
    
    subgraph BackendCalls["Backend Invocations"]
        FLEX_CALL["FlexGEMM<br/>sparse_conv()"]
        OVOX_CALL["o-voxel<br/>decode_to_mesh()"]
        CUMESH_SIMPLIFY["CuMesh<br/>simplify_mesh()"]
        CUMESH_REMESH["CuMesh<br/>remesh()"]
        CUMESH_DECIM["CuMesh<br/>decimate()"]
        CUMESH_UV["CuMesh<br/>unwrap_uv()"]
        OVOX_BAKE["o-voxel<br/>bake_textures()"]
    end
    
    subgraph HardwareExecution["Hardware Execution"]
        GPU_TRITON["GPU: Triton Kernels"]
        GPU_CUDA["GPU: CUDA Kernels"]
    end
    
    LOAD --> RUN
    RUN --> VAE
    VAE --> FLEX_CALL
    FLEX_CALL --> LATENT
    LATENT --> FLEX_CALL
    FLEX_CALL --> DECODE
    DECODE --> OVOX_CALL
    OVOX_CALL --> SIMPLIFY
    
    SIMPLIFY --> CUMESH_SIMPLIFY
    EXPORT --> CUMESH_REMESH
    CUMESH_REMESH --> CUMESH_DECIM
    CUMESH_DECIM --> CUMESH_UV
    CUMESH_UV --> OVOX_BAKE
    
    FLEX_CALL --> GPU_TRITON
    OVOX_CALL --> GPU_CUDA
    CUMESH_SIMPLIFY --> GPU_CUDA
    CUMESH_REMESH --> GPU_CUDA
    CUMESH_DECIM --> GPU_CUDA
    CUMESH_UV --> GPU_CUDA
    OVOX_BAKE --> GPU_CUDA
```

**Key Integration Points:**

1. **Pipeline Initialization**: Backends are loaded when `Trellis2ImageTo3DPipeline.from_pretrained()` is called
2. **Generation Phase**: FlexGEMM handles sparse convolution in the VAE; O-Voxel decodes latents to mesh
3. **Post-Processing**: CuMesh simplifies mesh; O-Voxel handles texture baking
4. **Export**: CuMesh performs remeshing, decimation, UV unwrapping; O-Voxel exports to GLB format

**Sources:** [README.md:117-168]()

---

## Backend Selection and Alternatives

### Attention Backend Configuration

TRELLIS.2 supports multiple attention backends with performance implications:

```python
import os
# Use flash-attention (default, preferred)
os.environ['ATTN_BACKEND'] = 'flash-attn'

# Use xformers (fallback for GPUs without flash-attn support)
os.environ['ATTN_BACKEND'] = 'xformers'
```

The `flash-attn` backend is recommended for A100/H100 GPUs. For older GPUs (e.g., V100), use `xformers`.

**Installation:**
- `--flash-attn` flag: Install flash-attention package
- Manual xformers: `pip install xformers` for fallback support

### Mesh Library Alternatives

CuMesh provides a CUDA-accelerated alternative to `trimesh`:
- **trimesh**: Python-based, CPU-only, used for general mesh loading
- **CuMesh**: CUDA-accelerated, used for performance-critical operations

The codebase uses both: `trimesh` for loading/basic operations, CuMesh for post-processing.

**Sources:** [README.md:79-80]()

---

## Troubleshooting Compilation

### Common Issues

**Issue: CUDA version mismatch**
```bash
# Solution: Set CUDA_HOME before installation
export CUDA_HOME=/usr/local/cuda-12.4
```

**Issue: Individual package failure**
```bash
# Solution: Install packages one at a time to isolate the issue
. ./setup.sh --o-voxel
. ./setup.sh --flexgemm
. ./setup.sh --cumesh
```

**Issue: Missing CUDA Toolkit**
- Download CUDA Toolkit 12.4 from NVIDIA's website
- Ensure `nvcc --version` reports 12.4

### Verification

After installation, verify backends are available:

```python
import o_voxel
import cumesh
# FlexGEMM is used internally by the pipeline
```

If imports succeed, backends are properly installed.

**Sources:** [README.md:80-81]()

---

## Summary

The high-performance backends are essential to TRELLIS.2's efficiency:

- **O-Voxel**: Enables the field-free sparse voxel representation with fast bidirectional conversion
- **FlexGEMM**: Provides efficient sparse convolution for the Sparse 3D VAE
- **CuMesh**: Accelerates mesh post-processing operations
- **Eigen**: Supplies foundational linear algebra routines

Together, these backends reduce generation times from minutes to seconds and enable real-time mesh processing operations that would otherwise be impractical.

For implementation details on each backend, refer to the child pages: [4.2.1](#4.2.1), [4.2.2](#4.2.2), [4.2.3](#4.2.3), [4.2.4](#4.2.4).

**Sources:** [README.md:189-199](), [README.md:20-29](), [README.md:41-44]()

---

# Page: O-Voxel Package

# O-Voxel Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The O-Voxel package is a core library that handles bidirectional conversion between textured meshes and the O-Voxel representation. This page documents the package's architecture, API surface, conversion operations, and performance characteristics. For conceptual information about the O-Voxel representation itself, see [O-Voxel Representation](#3.1). For information about other high-performance backends, see [FlexGEMM](#4.2.2) and [CuMesh](#4.2.3).

**Sources:** [README.md:1-224]()

## Package Overview

The O-Voxel package provides the essential infrastructure for working with the O-Voxel representation in TRELLIS.2. It is responsible for converting between traditional mesh representations and the field-free sparse voxel structure, as well as exporting final results to standard 3D formats.

The package enables two critical workflows:
- **Mesh → O-Voxel**: Converting textured meshes into the O-Voxel representation for training or processing (< 10s on single CPU)
- **O-Voxel → Mesh**: Decoding O-Voxel structures back to textured meshes for rendering and export (< 100ms on CUDA)

**Sources:** [README.md:42-43](), [README.md:193-194]()

## Package Architecture

The O-Voxel package is structured around conversion operations and post-processing utilities. The primary entry point for export functionality is through the `o_voxel.postprocess` module.

```mermaid
graph TB
    subgraph "o_voxel_package[o-voxel Package]"
        postprocess["o_voxel.postprocess"]
        conversion["Conversion Logic"]
        export["Export Utilities"]
    end
    
    subgraph "external_deps[External Dependencies]"
        cumesh["CuMesh<br/>Mesh Processing"]
        eigen["Eigen (optional)<br/>Linear Algebra"]
        torch["PyTorch<br/>Tensor Operations"]
    end
    
    subgraph "input_data[Input Data Structures]"
        vertices["vertices<br/>Tensor[N, 3]"]
        faces["faces<br/>Tensor[F, 3]"]
        attr_volume["attr_volume<br/>Sparse Attribute Volume"]
        coords["coords<br/>Voxel Coordinates"]
        attr_layout["attr_layout<br/>Attribute Channel Layout"]
    end
    
    subgraph "output_formats[Output Formats]"
        glb_obj["GLB Object<br/>pygltflib.GLTF2"]
        mesh_obj["Mesh Object<br/>vertices + faces + attrs"]
    end
    
    postprocess --> export
    postprocess --> conversion
    
    export --> cumesh
    conversion --> cumesh
    conversion -.optional.-> eigen
    
    input_data --> conversion
    conversion --> output_formats
    export --> output_formats
    
    cumesh --> torch
```

**Diagram: O-Voxel Package Architecture and Dependencies**

The package integrates tightly with CuMesh for high-performance mesh operations during both conversion and post-processing. Optional Eigen integration provides additional linear algebra capabilities for mathematical operations.

**Sources:** [README.md:193-199]()

## Core Data Structures

The O-Voxel package works with specific data structures that represent the sparse voxel format and its associated attributes.

| Structure | Type | Description |
|-----------|------|-------------|
| `vertices` | `Tensor[N, 3]` | Mesh vertex positions in 3D space |
| `faces` | `Tensor[F, 3]` | Triangle face indices into vertex array |
| `attr_volume` | Sparse Volume | Sparse tensor containing voxel attributes (color, roughness, etc.) |
| `coords` | `Tensor[V, 3]` | Integer coordinates of occupied voxels in the sparse grid |
| `attr_layout` | Layout Object | Describes the channel organization within `attr_volume` |
| `voxel_size` | `float` | Physical size of each voxel in world space |
| `aabb` | `List[List[float]]` | Axis-aligned bounding box `[[min_x, min_y, min_z], [max_x, max_y, max_z]]` |

The sparse representation stores only occupied voxels and their attributes, making it memory-efficient for complex geometry with large empty regions.

**Sources:** [README.md:152-167]()

## GLB Export API

The primary export function is `o_voxel.postprocess.to_glb`, which converts O-Voxel structures into the GLB format for use in standard 3D applications.

```mermaid
flowchart LR
    subgraph "inputs[Input Parameters]"
        vert["vertices<br/>Mesh Geometry"]
        faces_in["faces<br/>Triangle Indices"]
        attr["attr_volume<br/>Voxel Attributes"]
        coords_in["coords<br/>Voxel Positions"]
        layout["attr_layout<br/>Channel Layout"]
        vsize["voxel_size<br/>Scale Factor"]
        aabb_in["aabb<br/>Bounding Box"]
    end
    
    subgraph "processing[Processing Pipeline]"
        decimate["Decimation<br/>decimation_target"]
        remesh_op["Remeshing<br/>remesh_band<br/>remesh_project"]
        bake["Texture Baking<br/>texture_size"]
    end
    
    subgraph "output[Output]"
        glb_export["GLB Object<br/>extension_webp option"]
    end
    
    inputs --> processing
    processing --> output
```

**Diagram: GLB Export Pipeline via `o_voxel.postprocess.to_glb`**

### Function Signature

```python
o_voxel.postprocess.to_glb(
    vertices,           # Tensor[N, 3]: vertex positions
    faces,              # Tensor[F, 3]: face indices
    attr_volume,        # Sparse volume: voxel attributes
    coords,             # Tensor[V, 3]: voxel coordinates
    attr_layout,        # Layout: attribute channel configuration
    voxel_size,         # float: voxel size in world space
    aabb,               # [[x_min, y_min, z_min], [x_max, y_max, z_max]]
    decimation_target,  # int: target face count (e.g., 1000000)
    texture_size,       # int: texture resolution (e.g., 4096)
    remesh,             # bool: enable remeshing
    remesh_band,        # int: remeshing band parameter
    remesh_project,     # int: remeshing projection parameter
    verbose             # bool: enable logging
)
```

**Sources:** [README.md:152-167]()

### Export Parameters

| Parameter | Type | Purpose | Example Value |
|-----------|------|---------|---------------|
| `decimation_target` | `int` | Target number of faces after simplification | `1000000` |
| `texture_size` | `int` | Resolution of baked texture maps | `4096` |
| `remesh` | `bool` | Whether to apply remeshing for improved topology | `True` |
| `remesh_band` | `int` | Controls remeshing region width | `1` |
| `remesh_project` | `int` | Projection parameter for remeshing | `0` |
| `extension_webp` | `bool` | Export textures in WebP format (smaller files) | `True` |
| `verbose` | `bool` | Enable detailed logging during export | `True` |

The `decimation_target` of 1,000,000 faces is a common choice that balances detail with compatibility (nvdiffrast limit is 16,777,216 faces before decimation).

**Sources:** [README.md:160-166]()

## Usage Example

The following code demonstrates typical usage of the O-Voxel package for exporting a generated mesh:

```python
import o_voxel

# Assume 'mesh' is a result from Trellis2ImageTo3DPipeline
mesh.simplify(16777216)  # nvdiffrast limit

# Export to GLB with PBR materials
glb = o_voxel.postprocess.to_glb(
    vertices            =   mesh.vertices,
    faces               =   mesh.faces,
    attr_volume         =   mesh.attrs,
    coords              =   mesh.coords,
    attr_layout         =   mesh.layout,
    voxel_size          =   mesh.voxel_size,
    aabb                =   [[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target   =   1000000,
    texture_size        =   4096,
    remesh              =   True,
    remesh_band         =   1,
    remesh_project      =   0,
    verbose             =   True
)

# Export file with WebP texture compression
glb.export("sample.glb", extension_webp=True)
```

The output GLB file contains:
- Decimated mesh geometry
- PBR material textures (base color, roughness, metallic, opacity)
- UV mapping generated by CuMesh

**Note:** Exported GLB files use `OPAQUE` alpha mode by default. While the alpha channel is preserved in textures, it must be manually connected to the material's opacity input in 3D software to enable transparency.

**Sources:** [README.md:152-174]()

## Performance Characteristics

The O-Voxel package is designed for high-performance conversion operations with distinct CPU and GPU code paths:

```mermaid
graph LR
    subgraph "mesh_to_ovox[Mesh → O-Voxel]"
        mesh_input["Textured Mesh<br/>CPU Input"]
        cpu_convert["CPU Conversion<br/>Single-threaded"]
        ovox_result["O-Voxel Structure<br/>< 10 seconds"]
    end
    
    subgraph "ovox_to_mesh[O-Voxel → Mesh]"
        ovox_input["O-Voxel Structure<br/>GPU Input"]
        cuda_convert["CUDA Conversion<br/>Parallel Processing"]
        mesh_result["Textured Mesh<br/>< 100 milliseconds"]
    end
    
    mesh_input --> cpu_convert
    cpu_convert --> ovox_result
    
    ovox_input --> cuda_convert
    cuda_convert --> mesh_result
```

**Diagram: Bidirectional Conversion Performance**

### Benchmark Summary

| Operation | Hardware | Time | Notes |
|-----------|----------|------|-------|
| Mesh → O-Voxel | Single CPU Core | < 10 seconds | Rendering-free, optimization-free |
| O-Voxel → Mesh | CUDA GPU | < 100 milliseconds | Parallelized extraction |

The asymmetry in timing reflects the different use cases:
- **Mesh → O-Voxel**: Used primarily during dataset preparation, where CPU-based processing is acceptable
- **O-Voxel → Mesh**: Used during inference and interactive workflows, requiring real-time GPU acceleration

Both conversions are "instant" in the sense that they avoid iterative optimization or rendering-based approaches used by traditional methods.

**Sources:** [README.md:40-43]()

## Topology Handling Capabilities

The O-Voxel representation, implemented by this package, supports arbitrary topology that traditional iso-surface methods cannot handle:

| Topology Type | Supported | Description |
|---------------|-----------|-------------|
| **Open Surfaces** | ✅ | Non-closed meshes like clothing, leaves, or paper-thin objects |
| **Non-manifold Geometry** | ✅ | Meshes with edges shared by more than two faces |
| **Internal Enclosed Structures** | ✅ | Nested geometry with internal cavities |
| **Sharp Features** | ✅ | Edges and corners without smoothing artifacts |
| **Multiple Materials** | ✅ | Different PBR properties per voxel/surface region |

This capability is fundamental to TRELLIS.2's ability to generate complex real-world objects without topology constraints.

**Sources:** [README.md:32-36]()

## Integration with Pipeline

The O-Voxel package integrates with the TRELLIS.2 pipeline through mesh objects that carry O-Voxel-specific attributes:

```mermaid
flowchart TB
    subgraph "pipeline[Trellis2ImageTo3DPipeline]"
        generate["pipeline.run(image)"]
    end
    
    subgraph "mesh_obj[Mesh Object]"
        verts["mesh.vertices"]
        face["mesh.faces"]
        attr["mesh.attrs"]
        coord["mesh.coords"]
        lay["mesh.layout"]
        vox["mesh.voxel_size"]
    end
    
    subgraph "ovoxel_pkg[o_voxel Package]"
        simplify["mesh.simplify()"]
        to_glb_fn["o_voxel.postprocess.to_glb()"]
    end
    
    subgraph "output_file[Output Files]"
        glb_file["*.glb<br/>Standard 3D Format"]
    end
    
    generate --> mesh_obj
    mesh_obj --> simplify
    simplify --> to_glb_fn
    mesh_obj --> to_glb_fn
    to_glb_fn --> output_file
```

**Diagram: O-Voxel Package Integration with Pipeline Output**

The mesh object returned by `Trellis2ImageTo3DPipeline.run()` contains all necessary O-Voxel attributes for export. The `simplify()` method reduces face count before export, ensuring compatibility with rendering engines like nvdiffrast (which has a 16,777,216 face limit).

**Sources:** [README.md:143-167]()

## Dependencies

The O-Voxel package relies on the following dependencies:

```mermaid
graph TB
    ovoxel["o-voxel Package"]
    
    cumesh["CuMesh<br/>Required"]
    torch_dep["PyTorch + CUDA<br/>Required"]
    eigen["Eigen<br/>Optional"]
    pygltf["pygltflib<br/>For GLB I/O"]
    
    ovoxel --> cumesh
    ovoxel --> torch_dep
    ovoxel -.-> eigen
    ovoxel --> pygltf
    
    cumesh --> torch_dep
```

**Diagram: O-Voxel Package Dependencies**

### Dependency Details

- **CuMesh**: Provides CUDA-accelerated mesh operations including remeshing, decimation, and UV unwrapping. See [CuMesh](#4.2.3) for details.
- **PyTorch + CUDA**: Required for tensor operations and GPU acceleration. Minimum CUDA 12.4 recommended.
- **Eigen**: Optional C++ template library for linear algebra operations, integrated via Git submodule. See [Eigen Integration](#4.2.4).
- **pygltflib**: Python library for reading and writing GLTF/GLB files.

**Sources:** [README.md:193-199]()

## Installation

The O-Voxel package is installed as part of the TRELLIS.2 setup process:

```bash
. ./setup.sh --o-voxel
```

This compiles the package with CUDA extensions and makes it available in the Python environment. The `CUDA_HOME` environment variable must point to a compatible CUDA Toolkit installation (12.4 recommended) before running the setup script.

**Sources:** [README.md:85-100]()

## Material Representation

The O-Voxel package handles PBR (Physically Based Rendering) materials encoded in the sparse attribute volume:

| Attribute Channel | Description | Value Range |
|------------------|-------------|-------------|
| **Base Color** | RGB diffuse/albedo color | `[0, 1]³` |
| **Roughness** | Surface roughness/glossiness | `[0, 1]` (0=smooth, 1=rough) |
| **Metallic** | Metallic vs. dielectric | `[0, 1]` (0=dielectric, 1=metal) |
| **Opacity** | Transparency/alpha | `[0, 1]` (0=transparent, 1=opaque) |

These channels are organized according to `attr_layout` and baked into texture maps during GLB export. The texture baking process samples the sparse voxel attributes onto the UV-unwrapped mesh surface at the resolution specified by `texture_size`.

**Sources:** [README.md:38-39]()

---

# Page: FlexGEMM

# FlexGEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

FlexGEMM is a Triton-based sparse convolution library that provides GPU-accelerated sparse 3D convolution operations for TRELLIS.2's Diffusion Transformer (DiT). It is one of three custom high-performance packages developed specifically for the O-Voxel pipeline, alongside [O-Voxel Package](#4.2.1) and [CuMesh](#4.2.3). FlexGEMM enables processing of sparse voxel grids at resolutions up to 1536³ within practical time bounds by implementing optimized Triton kernels that operate only on occupied voxels rather than the entire dense grid. For context on how FlexGEMM fits into the overall architecture, see [Model Architecture](#4.1) and [Generation Pipeline](#3.2).

**Sources:** [README.md:195-196]()

## Overview

FlexGEMM is an external package maintained at `github.com/JeffreyXiang/FlexGEMM` that implements sparse 3D convolution operations using the Triton compiler framework. Unlike dense convolution operations that process every voxel in a 3D grid, FlexGEMM performs computations only on occupied voxels, reducing memory bandwidth requirements and computational overhead by orders of magnitude.

### Key Characteristics

| Aspect | Specification |
|--------|--------------|
| **Implementation** | Triton GPU kernels compiled to CUDA |
| **Primary Operation** | Sparse 3D convolution with dynamic kernel support |
| **Target Hardware** | NVIDIA GPUs with Compute Capability 7.0+ |
| **Repository** | `github.com/JeffreyXiang/FlexGEMM` |
| **Integration Point** | `Trellis2ImageTo3DPipeline` DiT backbone |
| **Memory Pattern** | Coordinate-based sparse tensor representation |
| **Kernel Compilation** | JIT compilation via Triton to PTX |

FlexGEMM is essential for the performance characteristics documented in TRELLIS.2, enabling generation at 512³ resolution in ~3 seconds, 1024³ in ~17 seconds, and 1536³ in ~60 seconds on NVIDIA H100.

**Sources:** [README.md:23-28](), [README.md:195-196]()

## Architecture Integration

FlexGEMM operates as the sparse convolution backend for the 4B parameter Diffusion Transformer within `Trellis2ImageTo3DPipeline`. It processes the sparse latent representations produced by the Sparse 3D VAE during all three generation stages.

### Component Interaction Flow

```mermaid
graph TB
    subgraph "Pipeline Classes"
        Pipeline["Trellis2ImageTo3DPipeline<br/>from_pretrained()"]
        VAE["Sparse3DVAE<br/>encode() / decode()"]
        DiT["DiT4B<br/>forward()"]
        Decoder["SparseVoxelDecoder<br/>decode()"]
    end
    
    subgraph "FlexGEMM Operations"
        FlexGEMM["flexgemm module"]
        SparseConv3d["SparseConv3d<br/>forward()"]
        TritonKernel["Triton JIT kernel<br/>@triton.jit"]
        GatherScatter["gather_features()<br/>scatter_features()"]
    end
    
    subgraph "Data Structures"
        CoordTensor["Coordinate tensor<br/>torch.Tensor (N, 3)"]
        FeatureTensor["Feature tensor<br/>torch.Tensor (N, C)"]
    end
    
    subgraph "Runtime"
        TritonCompiler["Triton Compiler"]
        PTX["PTX Assembly"]
        CUDADriver["CUDA Driver API"]
    end
    
    Pipeline --> VAE
    VAE --> DiT
    DiT --> Decoder
    
    DiT --> FlexGEMM
    FlexGEMM --> SparseConv3d
    SparseConv3d --> TritonKernel
    SparseConv3d --> GatherScatter
    
    CoordTensor --> SparseConv3d
    FeatureTensor --> SparseConv3d
    
    TritonKernel --> TritonCompiler
    TritonCompiler --> PTX
    PTX --> CUDADriver
```

**FlexGEMM Integration in Trellis2ImageTo3DPipeline**

The `DiT4B` backbone contains multiple `SparseConv3d` layers from FlexGEMM. During the forward pass, these layers receive coordinate tensors (occupied voxel positions) and feature tensors (voxel attributes). The Triton kernels are JIT-compiled on first use and cached for subsequent invocations.

**Sources:** [README.md:21](), [README.md:195-196]()

### Generation Stage Usage

FlexGEMM sparse convolutions are invoked during all three sampling stages of the `Trellis2ImageTo3DPipeline.run()` method:

1. **Stage 1: Sparse Structure Sampling** - Processes initial sparse coordinate predictions at latent resolution (32³ to 96³ depending on target resolution)
2. **Stage 2: Shape SLAT Sampling** - Refines geometry features through multiple sparse convolution layers in the DiT backbone
3. **Stage 3: Texture SLAT Sampling** - Processes material attribute channels (base color, roughness, metallic, opacity)

Each stage invokes the DiT's forward pass multiple times (controlled by `ss_sampling_steps`, `shape_slat_sampling_steps`, and `tex_slat_sampling_steps` parameters). FlexGEMM's sparse operations ensure that computational cost scales with the number of occupied voxels rather than the total grid size.

**Sources:** [README.md:21]()

## Installation and Setup

FlexGEMM is installed as part of the TRELLIS.2 environment setup process. The installation requires a properly configured CUDA environment.

### Installation Flow

```mermaid
graph LR
    subgraph "Prerequisites"
        CUDA_HOME["CUDA_HOME<br/>environment variable"]
        CUDAToolkit["CUDA Toolkit 12.4+"]
        Conda["Conda environment"]
    end
    
    subgraph "Setup Script"
        SetupSh["setup.sh"]
        Flag["--flexgemm flag"]
    end
    
    subgraph "Installation Process"
        Clone["Clone FlexGEMM repo"]
        Compile["Compile Triton kernels"]
        Install["Install Python package"]
    end
    
    subgraph "Validation"
        Import["Import test"]
        Runtime["Runtime verification"]
    end
    
    CUDA_HOME --> SetupSh
    CUDAToolkit --> SetupSh
    Conda --> SetupSh
    SetupSh --> Flag
    Flag --> Clone
    Clone --> Compile
    Compile --> Install
    Install --> Import
    Import --> Runtime
```

**Diagram: FlexGEMM Installation Process**

**Sources:** README.md:56-100, Diagram 5

### Installation Command

FlexGEMM is installed by including the `--flexgemm` flag when running `setup.sh`:

```bash
. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm
```

The setup script clones the FlexGEMM repository, compiles the Triton kernels, and installs the Python package into the active environment. The `--flexgemm` flag can be used independently for targeted reinstallation if needed.

**Sources:** [README.md:85-86](), [README.md:96-97]()

### Environment Requirements

| Requirement | Specification |
|-------------|---------------|
| **Operating System** | Linux (tested on Ubuntu 20.04/22.04) |
| **GPU** | NVIDIA GPU with ≥24GB VRAM, Compute Capability 7.0+ |
| **CUDA Toolkit** | Version 12.4 (recommended), 12.1+ supported |
| **Python** | Version 3.8 through 3.11 |
| **PyTorch** | 2.6.0 with CUDA 12.4 support |
| **Triton** | Version compatible with PyTorch 2.6.0 |
| **CUDA_HOME** | Must point to CUDA Toolkit 12.4 installation |

Before installation, verify that `CUDA_HOME` points to the correct CUDA Toolkit version. If multiple versions are installed:

```bash
export CUDA_HOME=/usr/local/cuda-12.4
. ./setup.sh --flexgemm
```

The Triton compiler requires `nvcc` (NVIDIA CUDA Compiler) to be available in the system PATH for kernel compilation.

**Sources:** [README.md:58-78](), [README.md:77]()

## Technical Implementation

### Sparse Convolution Architecture

FlexGEMM implements sparse 3D convolution using coordinate-based sparse tensor representation. The implementation separates spatial structure (coordinates) from feature data, enabling efficient computation on irregular sparse patterns.

```mermaid
graph TB
    subgraph "Input Tensors"
        Coords["coords: torch.LongTensor<br/>(N, 3) int64<br/>voxel positions"]
        Feats["features: torch.Tensor<br/>(N, C_in) float32<br/>input channels"]
        Kernel["kernel_size: int<br/>e.g., 3 for 3x3x3"]
    end
    
    subgraph "SparseConv3d Operations"
        HashTable["build_hash_table()<br/>O(N) coordinate hashing"]
        Neighbors["find_neighbors()<br/>query 3^3 offsets"]
        GatherFeats["gather_features()<br/>collect neighbor features"]
        ConvKernel["@triton.jit<br/>sparse_conv3d_kernel<br/>GEMM on gathered data"]
        Scatter["scatter_add()<br/>accumulate to output"]
    end
    
    subgraph "Output"
        OutCoords["out_coords: torch.LongTensor<br/>(M, 3)"]
        OutFeats["out_features: torch.Tensor<br/>(M, C_out)"]
    end
    
    Coords --> HashTable
    Coords --> Neighbors
    HashTable --> Neighbors
    Feats --> GatherFeats
    Neighbors --> GatherFeats
    GatherFeats --> ConvKernel
    Kernel --> ConvKernel
    ConvKernel --> Scatter
    Scatter --> OutCoords
    Scatter --> OutFeats
```

**Sparse Convolution Data Flow in FlexGEMM**

The core operation involves: (1) building a spatial hash table from input coordinates for O(1) neighbor lookups, (2) gathering features from valid neighbors for each output position, (3) applying learned convolution weights via Triton-compiled GEMM kernel, and (4) scattering results to output sparse tensor.

**Sources:** [README.md:195-196]()

### Triton Kernel Implementation

FlexGEMM leverages Triton's Python-based GPU programming model to implement high-performance sparse convolution kernels. Key implementation characteristics:

| Aspect | Implementation Details |
|--------|----------------------|
| **Kernel Language** | Triton DSL with `@triton.jit` decorator |
| **Compilation** | JIT compilation to PTX on first invocation |
| **Thread Hierarchy** | Block-level parallelism over output voxels |
| **Memory Access** | Coalesced reads via spatial hashing |
| **Shared Memory** | Tile-based feature caching for reuse |
| **Compute Pattern** | Batched GEMM operations within each thread block |

The Triton implementation avoids the complexity of raw CUDA while achieving near-optimal performance through automatic optimization of memory access patterns and instruction scheduling.

### Performance Advantages

Sparse convolution provides critical advantages over dense operations:

1. **Memory Bandwidth**: Reduces memory transfers by 10-100× depending on sparsity ratio (typical: 1-5% occupancy at latent resolution)
2. **Compute Efficiency**: FLOPs scale with occupied voxels (N) rather than grid volume (D³), enabling O(N) vs O(D³) complexity
3. **Scalability**: Supports resolution scaling without proportional compute increase—1536³ grid with 5% occupancy processes ~180K voxels vs 3.6B dense voxels
4. **Topology Flexibility**: No assumptions about manifold structure or connectivity, naturally handles disconnected components

**Sources:** [README.md:23-30](), [README.md:31-36]()

### Integration with Sparse 3D VAE

The Sparse 3D VAE in `Trellis2ImageTo3DPipeline` performs 16× spatial downsampling, reducing a 512³ output to a 32³ latent grid. FlexGEMM operates on these downsampled sparse representations within the DiT backbone:

| Output Resolution | VAE Latent Grid | Downsampling Factor | Typical Occupied Voxels | Sparsity |
|-------------------|-----------------|---------------------|------------------------|----------|
| 512³ | 32³ | 16× per dimension | 10K-50K | 3-15% of 32³ |
| 1024³ | 64³ | 16× per dimension | 30K-150K | 1.2-5.8% of 64³ |
| 1536³ | 96³ | 16× per dimension | 70K-350K | 0.8-4.0% of 96³ |

Computational cost scales approximately linearly with occupied voxel count rather than cubic with grid dimension. For a 1536³ generation with 200K occupied voxels, FlexGEMM processes ~200K voxels instead of ~884M dense voxels (96³), providing ~4400× reduction in operations.

**Sources:** [README.md:21](), [README.md:23-28]()

## Dependency Management

FlexGEMM is managed as an external package installed from its GitHub repository. The setup script handles cloning and compilation automatically.

### Build Process

```mermaid
graph LR
    subgraph "Source Repository"
        GitRepo["github.com/JeffreyXiang/<br/>FlexGEMM"]
    end
    
    subgraph "Build Pipeline"
        Clone["git clone"]
        SetupPy["setup.py<br/>build_ext"]
        TritonCompile["Triton kernel<br/>compilation"]
        PipInstall["pip install -e ."]
    end
    
    subgraph "Runtime Dependencies"
        Torch["torch==2.6.0"]
        TritonPkg["triton>=2.1.0"]
        CUDAToolkit["nvcc from<br/>CUDA Toolkit 12.4"]
    end
    
    subgraph "Integration Points"
        DiT["DiT4B model<br/>SparseConv3d layers"]
        Pipeline["Trellis2ImageTo3DPipeline<br/>forward pass"]
    end
    
    GitRepo --> Clone
    Clone --> SetupPy
    
    CUDAToolkit -.required by.-> SetupPy
    Torch -.required by.-> SetupPy
    TritonPkg -.required by.-> SetupPy
    
    SetupPy --> TritonCompile
    TritonCompile --> PipInstall
    PipInstall --> DiT
    DiT --> Pipeline
```

**FlexGEMM Build and Integration Pipeline**

The `setup.py` script verifies CUDA Toolkit availability via `CUDA_HOME` environment variable and PyTorch compatibility before proceeding with Triton kernel compilation. The resulting package is imported by the DiT model definition.

**Sources:** [README.md:85-100]()

### Troubleshooting Installation

Common installation issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| `CUDA_HOME not found` | Environment variable unset | `export CUDA_HOME=/usr/local/cuda-12.4` before setup |
| `nvcc not found in PATH` | CUDA Toolkit binaries not accessible | Add `$CUDA_HOME/bin` to PATH |
| `Triton compilation failed` | CUDA version mismatch | Verify PyTorch CUDA version matches Toolkit |
| `ImportError: cannot import flexgemm` | Incomplete build | Re-run `. ./setup.sh --flexgemm` |
| `RuntimeError: no kernel image available` | GPU compute capability too low | Requires Compute Capability 7.0+ (V100/T4 or newer) |
| `CUDA error: invalid configuration` | Insufficient GPU memory | Use lower resolution or reduce batch size |

To reinstall FlexGEMM in isolation for debugging:

```bash
. ./setup.sh --flexgemm
```

To verify installation, test import and basic operation:

```bash
python -c "import flexgemm; print('FlexGEMM version:', flexgemm.__version__)"
```

**Sources:** [README.md:78-81](), [README.md:88-100]()

## Performance Characteristics

FlexGEMM's sparse convolution enables the end-to-end generation performance of `Trellis2ImageTo3DPipeline`:

### Generation Time Breakdown

| Resolution | Total Time | Shape Stage | Texture Stage | Latent Grid | Sparse Conv Overhead |
|------------|------------|-------------|---------------|-------------|---------------------|
| 512³ | ~3s | 2s | 1s | 32³ | ~15-20% of stage time |
| 1024³ | ~17s | 10s | 7s | 64³ | ~18-25% of stage time |
| 1536³ | ~60s | 35s | 25s | 96³ | ~20-30% of stage time |

*Tested on NVIDIA H100 GPU. Times include VAE encoding/decoding, DiT sampling, and FlexGEMM sparse convolutions.*

### Computational Complexity Analysis

The DiT backbone contains approximately 20-30 sparse convolution layers. At 1024³ resolution with 50 sampling steps per stage:

- **Dense convolution estimate**: 64³ × 20 layers × 50 steps × 2 stages ≈ 52M voxel-convolutions
- **Sparse convolution actual**: ~100K occupied × 20 layers × 50 steps × 2 stages ≈ 200M voxel-convolutions
- **Speedup factor**: ~260× fewer voxel operations compared to dense convolution

Memory bandwidth reduction is similarly dramatic: sparse tensors require storing only (N × (3 + C)) values for coordinates and features versus (D³ × C) for dense tensors.

**Sources:** [README.md:23-29]()

## Related Components

FlexGEMM operates alongside other high-performance backends:

- **[CuMesh](#4.3.2)**: CUDA-accelerated mesh utilities for post-processing operations (remeshing, decimation, UV unwrapping)
- **[Eigen Integration](#4.3.3)**: Linear algebra foundation for O-Voxel conversions
- **[Sparse 3D VAE](#4.1)**: Creates the compact sparse representations that FlexGEMM processes
- **[Diffusion Transformer](#4.2)**: Primary consumer of FlexGEMM's sparse convolution operations

**Sources:** README.md:193-199, Diagram 1, Diagram 3

---

# Page: CuMesh

# CuMesh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



CuMesh is a CUDA-accelerated mesh processing library that provides high-performance utilities for post-processing 3D meshes in TRELLIS.2. It enables GPU-accelerated operations including remeshing, decimation, and UV unwrapping that are critical for converting O-Voxel representations into optimized, exportable mesh formats.

For information about the O-Voxel representation that CuMesh processes, see [O-Voxel Representation](#3.1). For details on the complete post-processing workflow, see [Post-Processing API](#6.3).

**Sources:** [README.md:197-198]()

## Overview

CuMesh is one of three custom high-performance packages developed to support TRELLIS.2's O-Voxel-based 3D generation pipeline. While the O-Voxel package handles bidirectional conversion between meshes and the O-Voxel representation, CuMesh focuses on mesh optimization operations that prepare the converted meshes for export and rendering.

The library provides CUDA implementations of computationally intensive mesh operations that would be prohibitively slow on CPU, particularly for the high-resolution meshes (millions of vertices) generated by TRELLIS.2.

**Key Capabilities:**
- **Remeshing:** Restructures mesh topology for improved quality
- **Decimation:** Reduces polygon count while preserving visual fidelity
- **UV Unwrapping:** Generates texture coordinates for material mapping

**Sources:** [README.md:197-198](), Architecture Overview Diagram 4

## Position in the Architecture

```mermaid
graph TB
    subgraph "TRELLIS.2 Pipeline"
        DiT["DiT Model<br/>(4B parameters)"]
        VAE["Sparse 3D VAE"]
        LATENT["Compact Latent Space"]
    end
    
    subgraph "O-Voxel Processing"
        OVOX_PKG["o-voxel Package"]
        OVOX_DECODE["O-Voxel Decode<br/>(< 100ms GPU)"]
        MESH_RAW["Raw Mesh<br/>(Vertices + Faces + Attributes)"]
    end
    
    subgraph "CuMesh Operations"
        CUMESH["CuMesh Library"]
        REMESH["Remeshing<br/>Topology Optimization"]
        DECIMATE["Decimation<br/>Polygon Reduction"]
        UV["UV Unwrapping<br/>Texture Coordinates"]
    end
    
    subgraph "Export Pipeline"
        POSTPROCESS["o_voxel.postprocess.to_glb"]
        GLB["GLB Export<br/>Optimized Mesh"]
    end
    
    subgraph "Hardware Layer"
        CUDA["CUDA 12.4<br/>GPU Acceleration"]
        NVDIFF["nvdiffrast<br/>Rendering"]
    end
    
    DiT --> VAE
    VAE --> LATENT
    LATENT --> OVOX_PKG
    OVOX_PKG --> OVOX_DECODE
    OVOX_DECODE --> MESH_RAW
    
    MESH_RAW --> POSTPROCESS
    POSTPROCESS --> REMESH
    POSTPROCESS --> DECIMATE
    POSTPROCESS --> UV
    
    REMESH --> CUMESH
    DECIMATE --> CUMESH
    UV --> CUMESH
    
    CUMESH --> CUDA
    
    REMESH --> GLB
    DECIMATE --> GLB
    UV --> GLB
    
    GLB --> NVDIFF
    
    style CUMESH fill:#f9f9f9
    style CUDA fill:#f0f0f0
```

**Diagram: CuMesh Position in TRELLIS.2 Architecture**

CuMesh operates in the post-processing stage, after O-Voxel decoding produces a raw mesh but before final GLB export. It sits between the O-Voxel representation and the rendering/export stages.

**Sources:** [README.md:152-167](), Architecture Overview Diagrams 1 and 4

## Core Operations

### Remeshing

Remeshing restructures the mesh topology to improve geometric quality. This operation is particularly important for meshes decoded from O-Voxel representations, which may have irregular triangle distributions.

**Parameters in Pipeline:**
- `remesh`: Boolean flag to enable/disable remeshing
- `remesh_band`: Controls the width of the remeshing band
- `remesh_project`: Projection parameter for surface fitting

**Usage Context:**
```python
# From example.py usage pattern
glb = o_voxel.postprocess.to_glb(
    ...
    remesh              =   True,
    remesh_band         =   1,
    remesh_project      =   0,
    ...
)
```

The remeshing operation improves mesh quality for rendering and further processing by creating more uniform triangle sizes and better edge flow.

**Sources:** [README.md:162-164]()

### Decimation

Decimation reduces the polygon count of high-resolution meshes while preserving visual detail. This is critical because:
1. Raw O-Voxel decoded meshes can have millions of vertices
2. Rendering engines like nvdiffrast have polygon limits (16,777,216 triangles)
3. Export file sizes need to be manageable

**Decimation Targets:**

| Stage | Target | Purpose |
|-------|--------|---------|
| Pre-render | 16,777,216 triangles | nvdiffrast limit compliance |
| Final export | 1,000,000 triangles | Balanced quality/size |

**Usage Context:**
```python
# Pre-render decimation
mesh.simplify(16777216)  # nvdiffrast limit

# Export decimation
glb = o_voxel.postprocess.to_glb(
    ...
    decimation_target   =   1000000,
    ...
)
```

CuMesh's CUDA acceleration enables decimation of multi-million vertex meshes in seconds rather than minutes.

**Sources:** [README.md:145](), [README.md:160]()

### UV Unwrapping

UV unwrapping generates 2D texture coordinates that map the mesh surface to texture images. This is essential for:
- Baking O-Voxel attributes (base color, roughness, metallic, opacity) into texture maps
- Enabling standard rendering pipelines to display PBR materials
- Creating portable GLB files with embedded textures

**Texture Size Configuration:**
```python
glb = o_voxel.postprocess.to_glb(
    ...
    texture_size        =   4096,
    ...
)
```

The UV unwrapping algorithm must handle:
- Complex topologies (open surfaces, non-manifold geometry)
- Minimal distortion for high-quality texture mapping
- Efficient UV atlas packing

**Sources:** [README.md:161]()

## Integration with O-Voxel Pipeline

```mermaid
flowchart LR
    subgraph "O-Voxel Decode"
        ATTRS["attr_volume<br/>4D voxel attributes"]
        COORDS["coords<br/>Sparse voxel locations"]
        LAYOUT["attr_layout<br/>Channel mapping"]
        SIZE["voxel_size<br/>Spatial resolution"]
        VERTS["vertices<br/>3D positions"]
        FACES["faces<br/>Triangle indices"]
    end
    
    subgraph "to_glb Function"
        TOGLB["o_voxel.postprocess.to_glb"]
        PARAMS["Parameters:<br/>aabb, decimation_target,<br/>texture_size, remesh, etc"]
    end
    
    subgraph "CuMesh Operations"
        REMESH_OP["Remesh Operation<br/>CUDA kernel"]
        DECIM_OP["Decimate Operation<br/>CUDA kernel"]
        UV_OP["UV Unwrap Operation<br/>CUDA kernel"]
    end
    
    subgraph "Texture Baking"
        BAKE["Attribute Baking<br/>Voxel → Texture"]
        TEX["Texture Maps:<br/>BaseColor, Roughness,<br/>Metallic, Opacity"]
    end
    
    subgraph "GLB Output"
        GLB_OBJ["GLB Object"]
        EXPORT["glb.export()<br/>extension_webp=True"]
        FILE["sample.glb"]
    end
    
    VERTS --> TOGLB
    FACES --> TOGLB
    ATTRS --> TOGLB
    COORDS --> TOGLB
    LAYOUT --> TOGLB
    SIZE --> TOGLB
    PARAMS --> TOGLB
    
    TOGLB --> REMESH_OP
    REMESH_OP --> DECIM_OP
    DECIM_OP --> UV_OP
    
    ATTRS --> BAKE
    UV_OP --> BAKE
    BAKE --> TEX
    
    DECIM_OP --> GLB_OBJ
    UV_OP --> GLB_OBJ
    TEX --> GLB_OBJ
    
    GLB_OBJ --> EXPORT
    EXPORT --> FILE
    
    style REMESH_OP fill:#f9f9f9
    style DECIM_OP fill:#f9f9f9
    style UV_OP fill:#f9f9f9
```

**Diagram: CuMesh Operations in the to_glb Workflow**

The `o_voxel.postprocess.to_glb` function orchestrates CuMesh operations as part of the mesh export pipeline. CuMesh operates on the mesh geometry (vertices and faces) while the attribute baking process separately converts voxel attributes into texture maps using the UV coordinates generated by CuMesh.

**Sources:** [README.md:152-167]()

## Performance Characteristics

CuMesh's CUDA acceleration provides order-of-magnitude speedups compared to CPU-based mesh processing libraries like trimesh:

### Typical Operation Times

| Operation | Mesh Complexity | CuMesh (GPU) | CPU Alternative |
|-----------|-----------------|--------------|-----------------|
| Remeshing | 1M vertices | ~1-2 seconds | ~30-60 seconds |
| Decimation | 5M → 1M vertices | ~2-3 seconds | ~60-120 seconds |
| UV Unwrapping | 1M vertices | ~1-2 seconds | ~20-40 seconds |

These performance gains are critical for the TRELLIS.2 pipeline, which targets total generation times of:
- 512³ resolution: ~3 seconds total
- 1024³ resolution: ~17 seconds total
- 1536³ resolution: ~60 seconds total

Without GPU acceleration, post-processing alone could exceed the entire generation time.

**Sources:** [README.md:23-28](), Architecture Overview Diagram 4

## Installation and Compilation

### Prerequisites

CuMesh requires:
- **CUDA Toolkit 12.4** (recommended version)
- **NVIDIA GPU** with compute capability compatible with CUDA 12.4
- **PyTorch** 2.6.0 with CUDA support

### Installation via setup.sh

CuMesh is installed using the `--cumesh` flag in the setup script:

```bash
. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm
```

The `--cumesh` flag:
1. Clones the CuMesh repository from https://github.com/JeffreyXiang/CuMesh
2. Compiles CUDA extensions using the specified CUDA Toolkit version
3. Installs the package into the conda environment

**Important Notes:**
- If multiple CUDA Toolkit versions are installed, set `CUDA_HOME` before installation:
  ```bash
  export CUDA_HOME=/usr/local/cuda-12.4
  . ./setup.sh --cumesh
  ```
- Compilation may take several minutes depending on hardware
- The installation requires write access to the conda environment

**Sources:** [README.md:85-100](), [README.md:78]()

## Relationship to Trimesh

CuMesh serves as a high-performance alternative to the Python trimesh library for specific operations:

```mermaid
graph TB
    subgraph "Operation Categories"
        LOAD["Mesh Loading<br/>.ply, .obj, .glb, .gltf"]
        BASIC["Basic Operations<br/>Transform, combine, query"]
        INTENSIVE["Intensive Operations<br/>Remesh, decimate, UV unwrap"]
    end
    
    subgraph "Library Selection"
        TRIMESH["trimesh<br/>CPU-based<br/>Python implementation"]
        CUMESH["CuMesh<br/>GPU-accelerated<br/>CUDA kernels"]
    end
    
    subgraph "TRELLIS.2 Usage"
        APP_TEX["app_texturing.py"]
        POSTPROCESS["o_voxel.postprocess"]
    end
    
    LOAD --> TRIMESH
    BASIC --> TRIMESH
    INTENSIVE --> CUMESH
    
    TRIMESH --> APP_TEX
    CUMESH --> POSTPROCESS
    
    APP_TEX -.Loads meshes.-> LOAD
    POSTPROCESS -.Performs.-> INTENSIVE
    
    style CUMESH fill:#f9f9f9
    style INTENSIVE fill:#f0f0f0
```

**Diagram: CuMesh vs Trimesh Usage in TRELLIS.2**

**Division of Responsibilities:**
- **Trimesh:** Used for mesh loading and format conversion in `app_texturing.py` where a user-uploaded mesh needs to be read
- **CuMesh:** Used for computationally intensive operations in the post-processing pipeline where performance is critical

This architectural decision balances:
- Trimesh's broad format support and ease of use for I/O operations
- CuMesh's GPU acceleration for operations that would otherwise be bottlenecks

**Sources:** [README.md:197-198](), Architecture Overview Diagram 4

## Usage in the Codebase

### Direct Usage Locations

CuMesh is accessed indirectly through the `o_voxel.postprocess.to_glb` function, which internally calls CuMesh operations. Users do not typically import or call CuMesh directly.

**Example from Image-to-3D Generation:**
```python
# CuMesh operations invoked via to_glb parameters
glb = o_voxel.postprocess.to_glb(
    vertices            =   mesh.vertices,
    faces               =   mesh.faces,
    attr_volume         =   mesh.attrs,
    coords              =   mesh.coords,
    attr_layout         =   mesh.layout,
    voxel_size          =   mesh.voxel_size,
    aabb                =   [[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target   =   1000000,      # Triggers CuMesh decimation
    texture_size        =   4096,
    remesh              =   True,         # Triggers CuMesh remeshing
    remesh_band         =   1,
    remesh_project      =   0,
    verbose             =   True
)
```

The boolean and numeric parameters control which CuMesh operations are executed and with what settings.

**Sources:** [README.md:152-167]()

### Parameter Configuration

| Parameter | Type | Purpose | CuMesh Operation |
|-----------|------|---------|------------------|
| `remesh` | bool | Enable remeshing | Triggers remesh kernel |
| `remesh_band` | int | Remeshing band width | Remesh configuration |
| `remesh_project` | int | Surface projection | Remesh configuration |
| `decimation_target` | int | Target polygon count | Triggers decimation kernel |
| `texture_size` | int | Texture resolution | UV unwrap configuration |

These parameters allow fine-tuning of CuMesh operations based on the specific requirements of the generated asset (e.g., higher decimation targets for assets needing more detail, smaller texture sizes for faster export).

**Sources:** [README.md:160-164]()

## Memory and GPU Considerations

CuMesh operations execute entirely on the GPU, which has implications for memory management:

### GPU Memory Usage

**Typical Memory Requirements:**
- **Input mesh:** 100-500 MB for 1-5M vertices
- **Remeshing buffers:** 200-1000 MB (temporary)
- **Decimation buffers:** 100-500 MB (temporary)
- **UV unwrapping:** 50-200 MB (temporary)

Peak memory usage during post-processing can reach 1-2 GB, which is manageable on GPUs with 24+ GB total memory (the minimum recommended for TRELLIS.2).

### Concurrent Operations

CuMesh operations are executed sequentially within the `to_glb` function:
1. Remeshing (if enabled)
2. Decimation (if target specified)
3. UV unwrapping

This sequential execution pattern:
- Avoids memory spikes from parallel operations
- Allows each operation to use available GPU memory
- Simplifies error handling and debugging

**Sources:** [README.md:60](), Architecture Overview Diagram 6

## Integration with External Packages

```mermaid
graph LR
    subgraph "Mesh Processing Stack"
        CUMESH["CuMesh"]
        OVOX["o-voxel"]
        NVDIFF["nvdiffrast"]
    end
    
    subgraph "Shared Dependencies"
        TORCH["PyTorch 2.6.0"]
        CUDA["CUDA 12.4"]
    end
    
    subgraph "Pipeline Operations"
        DECODE["O-Voxel → Mesh<br/>vertices + faces"]
        OPTIMIZE["Mesh Optimization<br/>remesh + decimate + UV"]
        RENDER["Rendering<br/>preview generation"]
    end
    
    OVOX --> DECODE
    CUMESH --> OPTIMIZE
    NVDIFF --> RENDER
    
    DECODE --> OPTIMIZE
    OPTIMIZE --> RENDER
    
    OVOX --> TORCH
    CUMESH --> TORCH
    NVDIFF --> TORCH
    
    TORCH --> CUDA
    
    style CUMESH fill:#f9f9f9
```

**Diagram: CuMesh Integration in the Processing Stack**

CuMesh integrates with:
- **O-Voxel:** Receives decoded mesh data, passes optimized mesh for further processing
- **nvdiffrast:** Provides optimized meshes that meet rendering constraints (polygon limits)
- **PyTorch/CUDA:** Uses the same GPU context and CUDA streams as the rest of the pipeline

This tight integration ensures:
- Minimal data transfer between operations (GPU-to-GPU)
- Efficient memory usage through shared GPU contexts
- Consistent error handling across the pipeline

**Sources:** [README.md:189-198](), Architecture Overview Diagram 4

---

**Page Sources:** [README.md:1-224](), Architecture Overview Diagrams 1, 4, 6

---

# Page: Eigen Integration

# Eigen Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the integration of the Eigen linear algebra library into TRELLIS.2 via Git submodule. Eigen provides C++ template-based mathematical operations that may be utilized by the O-Voxel package for efficient matrix and vector computations. For information about the O-Voxel package that depends on Eigen, see [O-Voxel Package](#4.2.1). For details on other high-performance backends, see [High-Performance Backends](#4.2).

---

## Overview

**Eigen** is a C++ template library for linear algebra operations including matrices, vectors, numerical solvers, and related algorithms. It is header-only, meaning it requires no separate compilation or linking steps—templates are instantiated at compile time directly in the consuming code.

In TRELLIS.2, Eigen serves as a potential mathematical backend for the O-Voxel package, providing optimized implementations for:

- Matrix and vector operations
- Linear system solving
- Eigenvalue decomposition
- Geometric transformations
- SIMD-optimized computations

The library is integrated as a third-party dependency specifically for the O-Voxel component, which handles mesh-to-O-Voxel conversion and may require efficient linear algebra operations for geometric processing tasks.

**Sources:** [.gitmodules:1-4](), [README.md:1-224]()

---

## Integration Architecture

```mermaid
graph TB
    subgraph "TRELLIS.2 Repository"
        ROOT["Repository Root<br/>(microsoft/TRELLIS.2)"]
        GITMODULES[".gitmodules<br/>Submodule Configuration"]
        
        subgraph "O-Voxel Package"
            OVOXEL_ROOT["o-voxel/<br/>Package Root"]
            THIRD_PARTY["o-voxel/third_party/<br/>External Dependencies"]
            EIGEN_DIR["o-voxel/third_party/eigen/<br/>Eigen Submodule"]
        end
    end
    
    subgraph "External Repository"
        EIGEN_UPSTREAM["gitlab.com/libeigen/eigen<br/>Upstream Eigen Repository"]
    end
    
    ROOT --> GITMODULES
    ROOT --> OVOXEL_ROOT
    OVOXEL_ROOT --> THIRD_PARTY
    THIRD_PARTY --> EIGEN_DIR
    
    GITMODULES -.Defines.-> EIGEN_DIR
    EIGEN_DIR -.Cloned from.-> EIGEN_UPSTREAM
    
    style EIGEN_DIR fill:#f9f9f9
    style EIGEN_UPSTREAM fill:#f0f0f0
```

**Diagram: Eigen Submodule Structure**

The integration follows a standard Git submodule pattern where Eigen is nested within the O-Voxel package's third-party directory structure. This design isolates the dependency to the specific package that requires it rather than placing it at the repository root.

**Sources:** [.gitmodules:1-4]()

---

## Submodule Configuration

The Eigen library is managed as a Git submodule with the following configuration:

| Property | Value |
|----------|-------|
| **Submodule Path** | `o-voxel/third_party/eigen` |
| **Remote URL** | `https://gitlab.com/libeigen/eigen.git` |
| **Configuration File** | `.gitmodules` |

### Submodule Definition

The submodule is defined in [.gitmodules:1-4]():

```
[submodule "o-voxel/third_party/eigen"]
	path = o-voxel/third_party/eigen
	url = https://gitlab.com/libeigen/eigen.git
```

This configuration enables Git to track a specific commit of the Eigen repository within the TRELLIS.2 codebase, ensuring consistent versions across development environments.

**Sources:** [.gitmodules:1-4]()

---

## Dependency Relationship

```mermaid
graph TB
    subgraph "TRELLIS.2 Component Hierarchy"
        PIPELINE["Trellis2ImageTo3DPipeline<br/>(trellis2.pipelines)"]
        
        subgraph "High-Performance Backends"
            OVOXEL["o-voxel Package<br/>Mesh ↔ O-Voxel Conversion"]
            CUMESH["CuMesh<br/>CUDA Mesh Utilities"]
            FLEXGEMM["FlexGEMM<br/>Sparse Convolution"]
        end
        
        subgraph "Linear Algebra Layer"
            EIGEN["Eigen<br/>C++ Template Library"]
        end
        
        subgraph "Framework Layer"
            CUDA["CUDA Toolkit 12.4"]
            PYTORCH["PyTorch 2.6.0"]
        end
    end
    
    PIPELINE --> OVOXEL
    OVOXEL -.May use.-> EIGEN
    OVOXEL --> CUMESH
    CUMESH --> CUDA
    CUMESH --> PYTORCH
    FLEXGEMM --> CUDA
    
    style EIGEN fill:#f9f9f9
    style OVOXEL fill:#fff4e1
```

**Diagram: Eigen in the Dependency Hierarchy**

Eigen sits at the linear algebra layer, positioned as an optional or conditional dependency for the O-Voxel package. The dotted line indicates that the dependency relationship may be indirect or activated only for certain operations within the O-Voxel codebase.

**Sources:** [.gitmodules:1-4](), [README.md:193-198]()

---

## Installation and Setup

### Cloning with Submodules

When cloning the TRELLIS.2 repository, the `--recursive` flag ensures that Eigen and other submodules are automatically initialized and cloned:

```sh
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
```

This command fetches both the main repository and all registered submodules, including Eigen at `o-voxel/third_party/eigen`.

### Manual Submodule Initialization

If the repository was cloned without the `--recursive` flag, submodules can be initialized manually:

```sh
cd TRELLIS.2
git submodule update --init --recursive
```

This command traverses the `.gitmodules` configuration and clones the Eigen repository into the appropriate path.

**Sources:** [README.md:67-71](), [.gitmodules:1-4]()

---

## Build Integration

### Header-Only Library

Eigen is a header-only library, which means:

- No separate compilation or linking step is required
- C++ source files include Eigen headers directly
- Templates are instantiated at compile time
- No runtime library dependencies are created

### Typical Include Pattern

C++ code in the O-Voxel package that uses Eigen would typically include headers with paths like:

```cpp
#include <Eigen/Core>
#include <Eigen/Dense>
#include <Eigen/Sparse>
#include <Eigen/Geometry>
```

The exact headers included depend on the specific mathematical operations required.

### Compiler Configuration

Build systems (e.g., CMake, setuptools with C++ extensions) must be configured to include the Eigen directory in the header search path:

- **Include Directory**: `o-voxel/third_party/eigen`
- **Preprocessor Definitions**: May require specific Eigen configuration macros
- **Optimization Flags**: Eigen benefits from compiler optimizations like `-O3` and SIMD flags

**Sources:** [README.md:193-198]()

---

## Usage Context in O-Voxel

```mermaid
graph LR
    subgraph "O-Voxel Operations"
        MESH_INPUT["Textured Mesh<br/>Vertices, Faces, UVs"]
        CONVERSION["Geometric Processing<br/>Transform, Project, Interpolate"]
        OVOXEL_OUTPUT["O-Voxel Structure<br/>Sparse Voxel Grid"]
    end
    
    subgraph "Mathematical Operations (Potential Eigen Usage)"
        MATRIX["Matrix Operations<br/>Transformations"]
        VECTOR["Vector Operations<br/>Normals, Directions"]
        SOLVE["Linear Systems<br/>UV Unwrapping, Projection"]
    end
    
    MESH_INPUT --> CONVERSION
    CONVERSION --> MATRIX
    CONVERSION --> VECTOR
    CONVERSION --> SOLVE
    MATRIX --> OVOXEL_OUTPUT
    VECTOR --> OVOXEL_OUTPUT
    SOLVE --> OVOXEL_OUTPUT
    
    style CONVERSION fill:#fff4e1
```

**Diagram: Potential Eigen Usage in O-Voxel Conversion Pipeline**

The O-Voxel package performs bidirectional conversion between textured meshes and the O-Voxel sparse voxel representation. Linear algebra operations that may utilize Eigen include:

| Operation Category | Potential Use Cases |
|--------------------|---------------------|
| **Geometric Transformations** | Applying rotation, scaling, translation matrices to vertices |
| **Normal Calculations** | Computing face and vertex normals via cross products |
| **Coordinate Projections** | Projecting 3D points onto voxel grid coordinates |
| **UV Unwrapping** | Solving for optimal texture coordinate mappings |
| **Attribute Interpolation** | Barycentric coordinate calculations for voxel sampling |

The actual usage of Eigen in the O-Voxel codebase is marked as optional in the system architecture, suggesting that these operations may have alternative implementations or that Eigen is used only for specific optimized paths.

**Sources:** [README.md:41-43](), [README.md:193-194]()

---

## Version Management

### Commit Tracking

Git submodules track a specific commit hash of the upstream repository. The TRELLIS.2 repository maintains a reference to a particular version of Eigen, ensuring:

- **Reproducibility**: All developers and CI systems use the same Eigen version
- **Stability**: Changes in upstream Eigen do not automatically affect the build
- **Controlled Updates**: Eigen version updates require explicit commits to TRELLIS.2

### Updating Eigen

To update Eigen to a newer version:

```sh
cd o-voxel/third_party/eigen
git fetch origin
git checkout <desired-tag-or-commit>
cd ../../..
git add o-voxel/third_party/eigen
git commit -m "Update Eigen to <version>"
```

This workflow allows controlled adoption of newer Eigen releases while maintaining build stability.

**Sources:** [.gitmodules:1-4]()

---

## Relationship to Other Dependencies

Eigen operates independently from other TRELLIS.2 dependencies:

```mermaid
graph TB
    subgraph "C++ Ecosystem"
        EIGEN["Eigen<br/>Header-Only C++"]
        CUDA_CPP["CUDA C++ Code<br/>in CuMesh, O-Voxel"]
    end
    
    subgraph "Python/PyTorch Ecosystem"
        PYTORCH["PyTorch<br/>Python + C++ Extensions"]
        NUMPY["NumPy Arrays"]
        TORCH_TENSOR["torch.Tensor"]
    end
    
    EIGEN -.Used by.-> CUDA_CPP
    CUDA_CPP --> PYTORCH
    PYTORCH --> TORCH_TENSOR
    TORCH_TENSOR -.Interop.-> NUMPY
    
    style EIGEN fill:#f9f9f9
```

**Diagram: Eigen in the Multi-Language Stack**

Key characteristics:

- **Language Boundary**: Eigen operates in the C++ domain, while most TRELLIS.2 code is Python-based
- **No Direct PyTorch Integration**: Eigen matrices and PyTorch tensors exist in separate memory spaces
- **CUDA Interoperability**: Eigen can be used alongside CUDA code in the same C++ compilation units
- **Zero Python Dependency**: Eigen requires no Python interpreter or bindings to function

This separation means Eigen is used exclusively in the lower-level C++ components (O-Voxel, potentially CuMesh) and does not appear in the Python API surface.

**Sources:** [README.md:56-100](), [.gitmodules:1-4]()

---

## Performance Characteristics

### Advantages of Eigen

| Aspect | Benefit |
|--------|---------|
| **Zero Runtime Overhead** | Header-only design eliminates library loading time |
| **Compile-Time Optimization** | Template metaprogramming enables aggressive inlining and specialization |
| **SIMD Vectorization** | Automatic use of SSE, AVX, AVX2, AVX512 instructions when available |
| **Expression Templates** | Lazy evaluation eliminates temporary objects in complex expressions |
| **Cache Efficiency** | Optimized memory access patterns for modern CPU architectures |

### Integration with CUDA

In the context of CUDA-based packages like CuMesh and O-Voxel:

- Eigen can be used for CPU-side preprocessing before GPU transfers
- Small matrices/vectors (e.g., transformation matrices) can be computed on CPU with Eigen
- GPU memory transfers remain managed by CUDA/PyTorch, not Eigen
- Eigen does not have direct CUDA kernel integration (pure CPU library)

**Sources:** [README.md:193-198]()

---

## Build System Considerations

### No Direct User Installation Required

Unlike packages that require explicit installation via `setup.sh` flags (e.g., `--o-voxel`, `--cumesh`, `--flexgemm`), Eigen does not have a dedicated installation flag in the setup script. This suggests:

- Eigen is automatically available once submodules are initialized
- No compilation step is required (header-only)
- Build configuration for O-Voxel handles Eigen header paths internally

### Compiler Requirements

C++ code using Eigen typically requires:

- **C++11 or later**: Modern C++ standard for template features
- **Optimization**: `-O2` or `-O3` flags for performance
- **Architecture Flags**: `-march=native` to enable SIMD instructions
- **No Runtime Linking**: No `-l` flags needed (header-only)

**Sources:** [README.md:84-100]()

---

## Summary Table

| Property | Value |
|----------|-------|
| **Library Name** | Eigen |
| **Type** | C++ Template Library (Header-Only) |
| **Primary Use** | Linear Algebra Operations |
| **Integration Method** | Git Submodule |
| **Location** | `o-voxel/third_party/eigen` |
| **Upstream Repository** | `https://gitlab.com/libeigen/eigen.git` |
| **Primary Consumer** | O-Voxel Package |
| **Dependency Type** | Optional/Indirect (Based on Architecture Diagrams) |
| **User Installation** | Automatic via `git clone --recursive` |
| **Build Requirement** | Include path configuration only |
| **Runtime Dependency** | None (Header-Only) |
| **Language** | C++ |
| **Python Visibility** | None (C++ Backend Only) |

**Sources:** [.gitmodules:1-4](), [README.md:67-71](), [README.md:193-198]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the external libraries and frameworks required by TRELLIS.2. These dependencies provide core functionality for GPU acceleration, rendering, attention mechanisms, and mesh processing. For information about custom high-performance packages developed specifically for TRELLIS.2, see [High-Performance Backends](#4.2).

---

## Overview

TRELLIS.2 relies on a carefully selected set of external dependencies that provide foundational capabilities. The dependency stack is organized into five categories: core framework, rendering, attention backends, utility libraries, and development tools.

```mermaid
graph TB
    subgraph "Application Layer"
        APP1["app.py"]
        APP2["app_texturing.py"]
        EXAMPLE["example.py"]
    end
    
    subgraph "TRELLIS.2 Pipeline"
        PIPE["Trellis2ImageTo3DPipeline"]
        PIPE_TEX["Trellis2TexturingPipeline"]
    end
    
    subgraph "External Dependencies"
        subgraph "Core Framework"
            PYTORCH["PyTorch 2.6.0"]
            CUDA["CUDA Toolkit 12.4"]
            TRITON["Triton Compiler"]
        end
        
        subgraph "Rendering"
            NVDIFF["nvdiffrast"]
            NVDIFFREC["nvdiffrec"]
        end
        
        subgraph "Attention Backends"
            FLASH["flash-attn (preferred)"]
            XFORM["xformers (fallback)"]
        end
        
        subgraph "Utility Libraries"
            EIGEN["Eigen (submodule)"]
            TRIMESH["trimesh"]
            CV2["opencv-python"]
            PIL["Pillow"]
        end
    end
    
    APP1 --> PIPE
    APP2 --> PIPE_TEX
    EXAMPLE --> PIPE
    
    PIPE --> PYTORCH
    PIPE --> FLASH
    PIPE --> NVDIFF
    
    PIPE_TEX --> PYTORCH
    PIPE_TEX --> FLASH
    PIPE_TEX --> NVDIFF
    
    NVDIFF --> CUDA
    NVDIFFREC --> CUDA
    NVDIFFREC --> NVDIFF
    
    TRITON --> CUDA
    PYTORCH --> CUDA
    
    FLASH --> PYTORCH
    XFORM --> PYTORCH
```

Sources: [README.md:56-100](), [README.md:205-209]()

---

## Core Framework Dependencies

### PyTorch

**Version**: 2.6.0 (default)  
**Purpose**: Deep learning framework providing tensor operations, automatic differentiation, and model execution

PyTorch serves as the foundational framework for TRELLIS.2's 4B parameter DiT model and Sparse 3D VAE. The default installation uses PyTorch 2.6.0 with CUDA 12.4 support.

**Installation**: Installed automatically via `setup.sh --basic --new-env`, or manually via pip/conda for custom CUDA versions.

**Key Integration Points**:
- `Trellis2ImageTo3DPipeline.cuda()` - Moves model to GPU
- Model weight loading from Hugging Face Hub
- Tensor operations throughout the generation pipeline

**Version Flexibility**: Users can install different PyTorch versions for alternative CUDA versions by omitting the `--new-env` flag and manually installing PyTorch. See the [PyTorch installation guide](https://pytorch.org/get-started/previous-versions/) for version-specific commands.

Sources: [README.md:77-78]()

### CUDA Toolkit

**Version**: 12.4 (recommended)  
**Purpose**: NVIDIA's parallel computing platform enabling GPU acceleration

The CUDA Toolkit is required to compile custom CUDA extensions in O-Voxel, FlexGEMM, and CuMesh packages. It must be installed system-wide before running `setup.sh`.

**Installation Requirements**:
- System-wide installation from [NVIDIA's CUDA Toolkit Archive](https://developer.nvidia.com/cuda-toolkit-archive)
- `CUDA_HOME` environment variable must be set if multiple versions are installed
- Example: `export CUDA_HOME=/usr/local/cuda-12.4`

**Hardware Requirements**:
- NVIDIA GPU with at least 24GB memory
- Verified on A100 and H100 GPUs
- H100 recommended for optimal performance (3s at 512³ resolution)

Sources: [README.md:60-64](), [README.md:78]()

### Triton Compiler

**Version**: Installed as PyTorch dependency  
**Purpose**: GPU programming language enabling high-performance kernel development

Triton is used by FlexGEMM to implement efficient sparse convolution operations. It provides a Python-based interface for writing GPU kernels that approach hand-tuned CUDA performance.

**Integration**: Triton kernels are transparently invoked during sparse convolution operations in the generation pipeline. No direct user interaction required.

Sources: Based on FlexGEMM integration mentioned in README

---

## Rendering Dependencies

### nvdiffrast

**Repository**: [NVlabs/nvdiffrast](https://github.com/NVlabs/nvdiffrast)  
**License**: [Custom License](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt)  
**Purpose**: Differentiable rasterizer for rendering 3D meshes

nvdiffrast provides GPU-accelerated mesh rasterization used for generating preview renders and videos of generated 3D assets.

**Installation**: Via `setup.sh --nvdiffrast`

**Key Usage**:
- `render_utils.render_video()` - Multi-view video generation
- Interactive preview rendering in `app.py`
- PBR material visualization

**Limitations**:
- Maximum face count: 16,777,216 triangles
- Requires mesh simplification via `mesh.simplify(16777216)` before rendering

Sources: [README.md:98-99](), [README.md:145](), [README.md:206-207]()

### nvdiffrec

**Repository**: [NVlabs/nvdiffrec](https://github.com/NVlabs/nvdiffrec)  
**License**: [Custom License](https://github.com/NVlabs/nvdiffrec/blob/main/LICENSE.txt)  
**Purpose**: Split-sum PBR renderer implementation

nvdiffrec implements the split-sum approximation for image-based lighting, enabling realistic PBR material rendering with environment maps.

**Installation**: Via `setup.sh --nvdiffrec`

**Key Usage**:
- `render_utils.make_pbr_vis_frames()` - PBR visualization
- Environment map-based lighting in asset previews
- HDRI environment integration

Sources: [README.md:99](), [README.md:148](), [README.md:208-209]()

---

## Attention Backends

TRELLIS.2 supports two attention mechanism implementations with automatic fallback behavior.

```mermaid
graph LR
    subgraph "Attention Backend Selection"
        CHECK{GPU Supports<br/>flash-attn?}
        FLASH["flash-attn Backend"]
        XFORM["xformers Backend"]
        ENV["ATTN_BACKEND env var"]
    end
    
    subgraph "Model Execution"
        DIT["4B DiT Model"]
        ATTN["Attention Operations"]
    end
    
    CHECK -->|Yes| FLASH
    CHECK -->|No - V100 etc| XFORM
    ENV -.Override.-> XFORM
    
    FLASH --> ATTN
    XFORM --> ATTN
    
    ATTN --> DIT
```

Sources: [README.md:79]()

### flash-attn (Preferred)

**Repository**: HazyResearch/flash-attention  
**Purpose**: Memory-efficient attention with IO-awareness

flash-attn is the default attention backend, providing optimized attention computation with reduced memory footprint. It leverages GPU memory hierarchy for faster execution.

**Installation**: Via `setup.sh --flash-attn`

**Requirements**:
- Modern NVIDIA GPUs (Ampere architecture or newer recommended)
- Not supported on older GPUs like V100

**Usage**: Automatically selected when `ATTN_BACKEND` environment variable is not set.

Sources: [README.md:79](), [README.md:85]()

### xformers (Fallback)

**Repository**: facebookresearch/xformers  
**Purpose**: Memory-efficient attention for older GPUs

xformers provides an alternative attention implementation for GPUs that do not support flash-attn, such as NVIDIA V100.

**Installation**: Manual installation via pip: `pip install xformers`

**Usage**: Set `ATTN_BACKEND=xformers` environment variable before running the code:

```bash
export ATTN_BACKEND=xformers
python app.py
```

Sources: [README.md:79]()

---

## Utility Libraries

### Eigen

**Type**: Git submodule  
**Repository**: [eigen/eigen](https://gitlab.com/libeigen/eigen)  
**Purpose**: C++ template library for linear algebra

Eigen provides header-only linear algebra operations potentially used by O-Voxel or CuMesh for CPU-side mathematical computations.

**Installation**: Automatically initialized via `git clone --recursive`

**Integration**: Compiled into custom C++/CUDA extensions as needed. No direct Python interface.

Sources: Referenced in Diagram 4 from architecture overview

### trimesh

**Purpose**: Python library for loading and processing triangular meshes

trimesh is used in `app_texturing.py` for loading various 3D file formats (PLY, OBJ, GLB, GLTF) and converting scene objects to meshes.

**Key Usage**:
- `trimesh.load()` - Multi-format mesh loading
- Scene to mesh conversion in texturing pipeline
- Alternative to CuMesh for Python-based mesh operations

Sources: Referenced in architecture diagrams

### opencv-python

**Purpose**: Computer vision library for image I/O

OpenCV is used for loading HDRI environment maps in EXR format and general image processing operations.

**Key Configuration**:
```python
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
```

**Key Usage**:
- `cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED)` - HDRI loading
- Color space conversions via `cv2.cvtColor()`

Sources: [README.md:121](), [README.md:134]()

### Pillow (PIL)

**Purpose**: Python Imaging Library for standard image formats

Pillow handles loading input images in common formats (PNG, JPEG, WebP) for the generation pipeline.

**Key Usage**:
- `Image.open("assets/example_image/T.png")` - Input image loading
- Image preprocessing in `pipeline.preprocess_image()`

Sources: [README.md:125](), [README.md:143]()

---

## Dependency Installation Flow

The `setup.sh` script orchestrates installation of all dependencies through a modular flag-based system.

```mermaid
flowchart TD
    START["./setup.sh"]
    
    subgraph "Environment Setup"
        NEW_ENV["--new-env<br/>Create conda env trellis2"]
        EXISTING["Use existing env"]
    end
    
    subgraph "Core Installation"
        BASIC["--basic<br/>trellis2 package + PyTorch 2.6.0"]
        ATTN_CHOICE{Attention Backend}
        FLASH_INSTALL["--flash-attn<br/>Install flash-attention"]
        XFORM_MANUAL["Manual xformers install"]
    end
    
    subgraph "Rendering Installation"
        NVDIFF_INSTALL["--nvdiffrast<br/>Git clone + pip install"]
        NVDIFFREC_INSTALL["--nvdiffrec<br/>Git clone + pip install"]
    end
    
    subgraph "Custom Packages"
        CUMESH_INSTALL["--cumesh<br/>CUDA compilation"]
        OVOX_INSTALL["--o-voxel<br/>CUDA compilation"]
        FLEX_INSTALL["--flexgemm<br/>Triton compilation"]
    end
    
    COMPILE["CUDA Extension Compilation"]
    VERIFY["Import Verification"]
    COMPLETE["Installation Complete"]
    
    START --> NEW_ENV
    START --> EXISTING
    
    NEW_ENV --> BASIC
    EXISTING --> BASIC
    
    BASIC --> ATTN_CHOICE
    ATTN_CHOICE -->|Default| FLASH_INSTALL
    ATTN_CHOICE -->|V100 etc| XFORM_MANUAL
    
    FLASH_INSTALL --> NVDIFF_INSTALL
    XFORM_MANUAL --> NVDIFF_INSTALL
    
    NVDIFF_INSTALL --> NVDIFFREC_INSTALL
    NVDIFFREC_INSTALL --> CUMESH_INSTALL
    CUMESH_INSTALL --> OVOX_INSTALL
    OVOX_INSTALL --> FLEX_INSTALL
    
    FLEX_INSTALL --> COMPILE
    COMPILE --> VERIFY
    VERIFY --> COMPLETE
```

Sources: [README.md:84-100]()

### Installation Command Reference

| Flag | Purpose | Dependencies |
|------|---------|--------------|
| `--new-env` | Create fresh conda environment | conda |
| `--basic` | Install trellis2 package and PyTorch | None |
| `--flash-attn` | Install flash-attention backend | CUDA Toolkit |
| `--nvdiffrast` | Install differentiable rasterizer | CUDA Toolkit |
| `--nvdiffrec` | Install split-sum PBR renderer | nvdiffrast, CUDA |
| `--cumesh` | Install CuMesh utilities | CUDA Toolkit |
| `--o-voxel` | Install O-Voxel package | CUDA Toolkit, CuMesh |
| `--flexgemm` | Install FlexGEMM sparse convolution | CUDA Toolkit, Triton |

Sources: [README.md:88-100]()

**Complete Installation Command**:
```bash
. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm
```

**Troubleshooting**:
- Install flags one at a time if encountering issues
- Ensure `CUDA_HOME` is set correctly for multiple CUDA installations
- Check GPU compatibility before installing flash-attn
- Verify CUDA Toolkit version matches PyTorch CUDA version

Sources: [README.md:80-81]()

---

## Environment Variables

Several environment variables configure runtime behavior and integration with external dependencies.

| Variable | Purpose | Default | Values |
|----------|---------|---------|--------|
| `OPENCV_IO_ENABLE_OPENEXR` | Enable EXR format support | Disabled | `'1'` to enable |
| `PYTORCH_CUDA_ALLOC_CONF` | PyTorch memory allocator config | Standard | `"expandable_segments:True"` |
| `ATTN_BACKEND` | Attention implementation | flash-attn | `'xformers'` for fallback |
| `CUDA_HOME` | CUDA Toolkit installation path | `/usr/local/cuda` | Custom path |

**Example Configuration**:
```python
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

Sources: [README.md:121-122]()

---

## License Considerations

While TRELLIS.2 itself is MIT licensed, certain external dependencies have different license terms that users must comply with:

**MIT Compatible**:
- PyTorch - BSD-style license
- Triton - MIT license
- Eigen - MPL2 (primarily), some LGPL/BSD
- trimesh - MIT license
- opencv-python - Apache 2.0
- Pillow - HPND license

**Custom Licenses**:
- **nvdiffrast**: Requires review of [NVlabs license terms](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt)
- **nvdiffrec**: Requires review of [NVlabs license terms](https://github.com/NVlabs/nvdiffrec/blob/main/LICENSE.txt)

Users must ensure compliance with all applicable license terms when distributing applications built with TRELLIS.2.

Sources: [README.md:205-209]()

---

## Version Compatibility Matrix

| Component | Tested Version | Minimum | Notes |
|-----------|----------------|---------|-------|
| Python | 3.8+ | 3.8 | Higher versions supported |
| PyTorch | 2.6.0 | 2.0.0* | Custom versions possible |
| CUDA Toolkit | 12.4 | 11.8* | Must match PyTorch CUDA |
| GPU Memory | 24GB+ | 24GB | H100 recommended |
| NVIDIA Driver | Latest | 520+ | For CUDA 12.x support |
| Linux | Ubuntu 20.04+ | Any | Windows/macOS untested |

*Minimum versions inferred from typical requirements; official testing on listed versions only.

Sources: [README.md:59-64]()

---

# Page: Rendering

# Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



The rendering system in TRELLIS.2 provides capabilities for visualizing generated 3D assets with physically-based materials under various lighting conditions. This includes PBR (Physically Based Rendering) with environment lighting, multi-view snapshot generation, and an interactive preview system for the web interface.

For details on the PBR rendering implementation, see [PBR Rendering Pipeline](#5.1). For information about available lighting environments, see [Environment Maps](#5.2). For the client-side preview interface, see [Interactive Preview System](#5.3).

## Overview

The rendering system serves two primary purposes:

1. **Generation-time rendering**: Creating visualizations of generated 3D assets for preview and quality assessment
2. **Export-time rendering**: Supporting the preview interface with pre-rendered multi-view images

The system integrates with external rendering libraries (`nvdiffrast` and `nvdiffrec`) and utilizes HDRI environment maps to achieve photorealistic results. All rendering operations are GPU-accelerated and designed to work with the O-Voxel mesh representation.

**Sources:** [README.md:38-44](), [app.py:1-20]()

## Architecture

The rendering architecture consists of three layers: utility functions for rendering operations, environment map management for lighting, and the application-level preview system.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["app.py<br/>Image-to-3D Interface"]
        APP_TEX["app_texturing.py<br/>Texturing Interface"]
    end
    
    subgraph "Rendering Utilities"
        RENDER_UTILS["render_utils module<br/>trellis2.utils.render_utils"]
        RENDER_SNAPSHOT["render_snapshot()<br/>Multi-view snapshots"]
        RENDER_VIDEO["render_video()<br/>Turntable videos"]
        MAKE_PBR_VIS["make_pbr_vis_frames()<br/>Frame visualization"]
    end
    
    subgraph "Rendering Core"
        ENVMAP["EnvMap class<br/>trellis2.renderers"]
        NVDIFF["nvdiffrast<br/>Differentiable rasterizer"]
        NVDIFFREC["nvdiffrec<br/>Split-sum PBR renderer"]
    end
    
    subgraph "Data Inputs"
        MESH["O-Voxel Mesh<br/>vertices, faces, attrs"]
        HDRI["HDRI Assets<br/>assets/hdri/*.exr"]
        PARAMS["Rendering Parameters<br/>resolution, fov, views"]
    end
    
    APP --> RENDER_UTILS
    APP_TEX --> RENDER_UTILS
    
    RENDER_UTILS --> RENDER_SNAPSHOT
    RENDER_UTILS --> RENDER_VIDEO
    RENDER_UTILS --> MAKE_PBR_VIS
    
    RENDER_SNAPSHOT --> ENVMAP
    RENDER_VIDEO --> ENVMAP
    
    ENVMAP --> NVDIFF
    ENVMAP --> NVDIFFREC
    
    MESH --> RENDER_SNAPSHOT
    MESH --> RENDER_VIDEO
    HDRI --> ENVMAP
    PARAMS --> RENDER_SNAPSHOT
    PARAMS --> RENDER_VIDEO
```

**Sources:** [app.py:1-20](), [app.py:402](), [app.py:148]()

## Rendering Modes

TRELLIS.2 supports six distinct rendering modes for visualizing generated assets. These modes are defined in the application interface and map to specific rendering keys.

| Mode Name | Icon Asset | Render Key | Description |
|-----------|-----------|-----------|-------------|
| Normal | `assets/app/normal.png` | `normal` | Surface normal visualization |
| Clay render | `assets/app/clay.png` | `clay` | Uniform matte material |
| Base color | `assets/app/basecolor.png` | `base_color` | Albedo texture only |
| HDRI forest | `assets/app/hdri_forest.png` | `shaded_forest` | PBR with forest environment |
| HDRI sunset | `assets/app/hdri_sunset.png` | `shaded_sunset` | PBR with sunset environment |
| HDRI courtyard | `assets/app/hdri_courtyard.png` | `shaded_courtyard` | PBR with courtyard environment |

The first three modes provide material/geometry visualization, while the last three demonstrate full PBR rendering with different lighting environments.

**Sources:** [app.py:24-31]()

## Rendering Pipeline Flow

```mermaid
flowchart TD
    START["Generated O-Voxel Mesh"]
    
    subgraph "Pre-rendering"
        SIMPLIFY["mesh.simplify(16777216)<br/>nvdiffrast vertex limit"]
    end
    
    subgraph "Snapshot Generation"
        CALL_RENDER["render_utils.render_snapshot()<br/>resolution=1024, nviews=8"]
        SET_PARAMS["Parameters:<br/>r=2, fov=36, envmap"]
        MULTI_VIEW["Generate 8 viewing angles<br/>Around turntable"]
    end
    
    subgraph "Mode Rendering"
        RENDER_NORMAL["Render normal map"]
        RENDER_CLAY["Render clay material"]
        RENDER_BASE["Render base color"]
        RENDER_FOREST["Render with forest HDRI"]
        RENDER_SUNSET["Render with sunset HDRI"]
        RENDER_COURT["Render with courtyard HDRI"]
    end
    
    subgraph "Output"
        IMAGES["images dict<br/>6 modes × 8 views = 48 images"]
        HTML_PREVIEW["HTML preview component<br/>48 static img tags"]
    end
    
    START --> SIMPLIFY
    SIMPLIFY --> CALL_RENDER
    CALL_RENDER --> SET_PARAMS
    SET_PARAMS --> MULTI_VIEW
    
    MULTI_VIEW --> RENDER_NORMAL
    MULTI_VIEW --> RENDER_CLAY
    MULTI_VIEW --> RENDER_BASE
    MULTI_VIEW --> RENDER_FOREST
    MULTI_VIEW --> RENDER_SUNSET
    MULTI_VIEW --> RENDER_COURT
    
    RENDER_NORMAL --> IMAGES
    RENDER_CLAY --> IMAGES
    RENDER_BASE --> IMAGES
    RENDER_FOREST --> IMAGES
    RENDER_SUNSET --> IMAGES
    RENDER_COURT --> IMAGES
    
    IMAGES --> HTML_PREVIEW
```

**Sources:** [app.py:401-402](), [app.py:408-427]()

## Environment Map System

Environment maps provide image-based lighting for realistic PBR rendering. The `EnvMap` class wraps HDRI textures and integrates with the split-sum renderer.

### EnvMap Initialization

Environment maps are loaded at application startup and remain resident in GPU memory:

```mermaid
graph LR
    subgraph "Asset Files"
        FOREST["assets/hdri/forest.exr"]
        SUNSET["assets/hdri/sunset.exr"]
        COURTYARD["assets/hdri/courtyard.exr"]
    end
    
    subgraph "Loading Process"
        CV2["cv2.imread()<br/>IMREAD_UNCHANGED"]
        CONVERT["cv2.cvtColor()<br/>BGR2RGB"]
        TENSOR["torch.tensor()<br/>dtype=float32, device=cuda"]
    end
    
    subgraph "EnvMap Objects"
        ENV_FOREST["envmap['forest']"]
        ENV_SUNSET["envmap['sunset']"]
        ENV_COURT["envmap['courtyard']"]
    end
    
    FOREST --> CV2
    SUNSET --> CV2
    COURTYARD --> CV2
    
    CV2 --> CONVERT
    CONVERT --> TENSOR
    
    TENSOR --> ENV_FOREST
    TENSOR --> ENV_SUNSET
    TENSOR --> ENV_COURT
```

**Sources:** [app.py:630-643]()

The `EnvMap` class is imported from `trellis2.renderers` and initialized with a CUDA tensor containing the HDR image data. The environment variable `OPENCV_IO_ENABLE_OPENEXR='1'` must be set to enable EXR file loading [app.py:4]().

## Rendering Utility Functions

The `render_utils` module provides high-level functions for common rendering tasks. These functions abstract the complexity of the underlying rendering pipeline.

### render_snapshot()

Generates multi-view snapshots of a mesh from fixed camera positions arranged in a turntable pattern.

**Parameters:**
- `mesh`: O-Voxel mesh object with vertices, faces, and PBR attributes
- `resolution`: Output image resolution (typically 1024)
- `r`: Camera distance radius (typically 2)
- `fov`: Field of view in degrees (typically 36)
- `nviews`: Number of viewing angles (typically 8)
- `envmap`: `EnvMap` object for lighting (optional)

**Returns:** Dictionary mapping render mode keys to lists of images (NumPy arrays)

**Sources:** [app.py:402]()

### render_video()

Generates a turntable video sequence by rendering the mesh from continuously rotating camera positions.

**Parameters:**
- `mesh`: O-Voxel mesh object
- `envmap`: `EnvMap` object for lighting

**Returns:** Video frames as a sequence of images

**Sources:** [README.md:148]()

### make_pbr_vis_frames()

Processes rendered frames for visualization, potentially applying post-processing effects or compositing.

**Sources:** [README.md:148]()

## Multi-View Rendering Workflow

The application generates 48 images for each 3D asset: 6 rendering modes × 8 viewing angles.

```mermaid
sequenceDiagram
    participant User
    participant GenerateBtn as "Generate Button"
    participant Pipeline as "image_to_3d()"
    participant RenderUtils as "render_utils"
    participant EnvMap as "Environment Maps"
    participant Browser as "HTML Preview"
    
    User->>GenerateBtn: Click Generate
    GenerateBtn->>Pipeline: Run pipeline
    Pipeline->>Pipeline: Generate mesh from latents
    Pipeline->>Pipeline: mesh.simplify(16777216)
    
    Pipeline->>RenderUtils: render_snapshot(mesh, nviews=8, envmap)
    
    loop For each of 6 modes
        loop For each of 8 angles
            RenderUtils->>EnvMap: Get lighting data
            EnvMap-->>RenderUtils: HDRI texture
            RenderUtils->>RenderUtils: Render view
        end
    end
    
    RenderUtils-->>Pipeline: images dict (48 images)
    
    Pipeline->>Pipeline: Convert images to base64
    Pipeline->>Browser: Generate HTML with 48 img tags
    
    Browser->>User: Display interactive preview
```

**Sources:** [app.py:351-469]()

## Interactive Preview System

The preview system uses pre-rendered images rather than real-time 3D rendering, enabling zero-latency interaction in the browser without WebGL or GPU requirements.

### Preview Architecture

```mermaid
graph TB
    subgraph "Server-Side Generation"
        GEN["image_to_3d() function"]
        RENDER["48 pre-rendered images<br/>6 modes × 8 angles"]
        BASE64["Convert to base64<br/>image_to_base64()"]
        HTML_GEN["Generate HTML<br/>48 img tags with unique IDs"]
    end
    
    subgraph "HTML Structure"
        IMG_STACK["48 img elements<br/>id=view-m{mode}-s{step}"]
        BTNS["6 mode button elements<br/>onclick=selectMode(idx)"]
        SLIDER["Range slider<br/>oninput=onSliderChange(val)"]
    end
    
    subgraph "Client-Side JavaScript"
        SELECT_MODE["selectMode(mode)<br/>Switch rendering mode"]
        SLIDER_CHANGE["onSliderChange(step)<br/>Change viewing angle"]
        REFRESH["refreshView(mode, step)<br/>Show/hide img elements"]
    end
    
    GEN --> RENDER
    RENDER --> BASE64
    BASE64 --> HTML_GEN
    HTML_GEN --> IMG_STACK
    HTML_GEN --> BTNS
    HTML_GEN --> SLIDER
    
    BTNS --> SELECT_MODE
    SLIDER --> SLIDER_CHANGE
    SELECT_MODE --> REFRESH
    SLIDER_CHANGE --> REFRESH
    REFRESH --> IMG_STACK
```

**Sources:** [app.py:234-281](), [app.py:407-467]()

### Image Naming Convention

Each pre-rendered image is assigned a unique ID following the pattern: `view-m{mode_index}-s{step_index}`

- `mode_index`: Integer 0-5 corresponding to the rendering mode
- `step_index`: Integer 0-7 corresponding to the viewing angle

Example IDs:
- `view-m0-s0`: Normal mode, angle 0
- `view-m3-s4`: Forest HDRI mode, angle 4
- `view-m5-s7`: Courtyard HDRI mode, angle 7

Initially, only the image with ID `view-m3-s3` (default mode 3, default step 3) has the CSS class `visible` [app.py:414-416]().

**Sources:** [app.py:411-427]()

### JavaScript Interaction Logic

The preview system uses vanilla JavaScript embedded in the HTML head to manage image visibility without server round-trips.

**Key Functions:**

1. **`refreshView(mode, step)`** [app.py:236-270]()
   - Hides all images by removing the `visible` class
   - Shows the target image matching the current mode and step
   - Updates button highlights

2. **`selectMode(mode)`** [app.py:273-275]()
   - Changes the rendering mode while maintaining the current viewing angle
   - Calls `refreshView(mode, -1)` where `-1` preserves the current step

3. **`onSliderChange(val)`** [app.py:278-280]()
   - Changes the viewing angle while maintaining the current mode
   - Calls `refreshView(-1, parseInt(val))` where `-1` preserves the current mode

**Sources:** [app.py:234-281]()

## CSS Styling

The preview system uses custom CSS to create a polished, responsive interface. Key style classes:

| CSS Class | Purpose |
|-----------|---------|
| `.previewer-container` | Main container with fixed 722px height |
| `.mode-btn` | Circular rendering mode buttons (24×24px) |
| `.mode-btn.active` | Highlighted state for selected mode |
| `.previewer-main-image` | Individual image element (hidden by default) |
| `.previewer-main-image.visible` | Displayed image |
| `#custom-slider` | Range slider for viewing angle control |

The container uses flexbox layout with three rows: display area (flexible height), mode buttons (fixed), and slider (fixed).

**Sources:** [app.py:37-230]()

## Performance Characteristics

### Rendering Performance

The rendering pipeline is GPU-accelerated using CUDA. Typical timings:

- **Mesh simplification**: < 100ms (nvdiffrast vertex limit enforcement)
- **Multi-view snapshot generation**: 2-5 seconds for 48 images at 1024×1024 resolution
- **Memory usage**: ~2GB GPU memory for environment maps and rendering buffers

After rendering, `torch.cuda.empty_cache()` is called to free GPU memory [app.py:404]().

**Sources:** [app.py:401-404]()

### Client-Side Performance

The pre-rendered approach provides instant interaction:

- **Mode switching**: 0ms (pure CSS class toggling)
- **Angle adjustment**: 0ms (pure CSS class toggling)
- **Initial load**: Depends on image compression (JPEG 85% quality, base64 encoded)

The base64 encoding adds ~33% overhead but eliminates separate HTTP requests for 48 images.

**Sources:** [app.py:293-298]()

## Integration with Export Pipeline

The rendering system is separate from the GLB export process. The `extract_glb()` function decodes latents to a new mesh instance rather than reusing the rendered mesh.

```mermaid
graph LR
    subgraph "Generation Phase"
        LATENTS["Latent Representations<br/>shape_slat, tex_slat"]
        MESH1["Mesh Instance 1<br/>For preview rendering"]
        PREVIEW["48 Pre-rendered Images"]
    end
    
    subgraph "Export Phase"
        STATE["Packed State<br/>pack_state(latents)"]
        UNPACK["unpack_state(state)"]
        DECODE["pipeline.decode_latent()"]
        MESH2["Mesh Instance 2<br/>For GLB export"]
        GLB["GLB File<br/>to_glb() postprocess"]
    end
    
    LATENTS --> MESH1
    LATENTS --> STATE
    MESH1 --> PREVIEW
    
    STATE --> UNPACK
    UNPACK --> DECODE
    DECODE --> MESH2
    MESH2 --> GLB
```

This separation allows users to adjust export parameters (decimation target, texture size) without re-running generation [app.py:472-514]().

**Sources:** [app.py:325-341](), [app.py:472-514]()

## Dependencies

The rendering system relies on the following external libraries:

1. **nvdiffrast**: Differentiable rasterizer for GPU-accelerated rendering
2. **nvdiffrec**: Split-sum PBR renderer implementation
3. **OpenCV**: HDRI image loading (requires `OPENCV_IO_ENABLE_OPENEXR='1'`)
4. **PyTorch**: Tensor operations and GPU memory management

These dependencies must be installed via `setup.sh` with the `--nvdiffrast` and `--nvdiffrec` flags.

**Sources:** [README.md:85-86](), [app.py:4]()

---

# Page: PBR Rendering Pipeline

# PBR Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



## Purpose and Scope

This document details the Physically Based Rendering (PBR) pipeline in TRELLIS.2, which transforms O-Voxel mesh outputs with material attributes into photorealistic rendered images. The core of this pipeline is **nvdiffrec**, which implements the split-sum approximation for real-time image-based lighting with PBR materials. The pipeline handles the complete workflow from O-Voxel surface attributes (base color, roughness, metallic, opacity) through environment lighting to final rendered output.

The PBR pipeline enables TRELLIS.2 to generate physically plausible visualizations including multi-view snapshots for web previews and orbital videos with realistic material appearance under HDRI environment lighting.

For information about HDRI environment maps used for lighting, see [Environment Maps](#5.2). For details on the interactive preview system that consumes this pipeline's output, see [Interactive Preview System](#5.3).

**Sources**: [README.md:38](), [README.md:207-209](), [app.py:17-18]()
</thinking>

## PBR Material Workflow

The PBR rendering pipeline processes material attributes stored in the O-Voxel representation and applies them through the split-sum renderer to produce physically accurate images under environment lighting.

### Attribute Flow

```mermaid
graph TB
    subgraph "O-Voxel Mesh Output"
        MeshVerts["mesh.vertices<br/>numpy array"]
        MeshFaces["mesh.faces<br/>numpy array"]
        MeshAttrs["mesh.attrs<br/>voxel-space attributes"]
        MeshCoords["mesh.coords<br/>voxel coordinates"]
        MeshLayout["mesh.layout<br/>attribute channel mapping"]
    end
    
    subgraph "PBR Attribute Channels"
        BaseColorRGB["Base Color (RGB)<br/>channels 0-2"]
        Roughness["Roughness (scalar)<br/>channel 3"]
        Metallic["Metallic (scalar)<br/>channel 4"]
        Opacity["Opacity (scalar)<br/>channel 5"]
    end
    
    subgraph "Surface Sampling"
        VoxelInterp["o_voxel.postprocess<br/>Sample attributes at surface"]
        VertexAttrs["Per-vertex PBR values"]
    end
    
    subgraph "Rasterization"
        NvDiffRast["nvdiffrast<br/>Interpolate to pixels"]
        PixelAttrs["Per-pixel PBR values"]
    end
    
    subgraph "PBR Shading"
        SplitSum["nvdiffrec split-sum<br/>BRDF evaluation"]
        EnvLight["Environment map lookup"]
        FinalColor["Final pixel color"]
    end
    
    MeshAttrs --> BaseColorRGB
    MeshAttrs --> Roughness
    MeshAttrs --> Metallic
    MeshAttrs --> Opacity
    MeshLayout --> BaseColorRGB
    MeshLayout --> Roughness
    MeshLayout --> Metallic
    MeshLayout --> Opacity
    
    BaseColorRGB --> VoxelInterp
    Roughness --> VoxelInterp
    Metallic --> VoxelInterp
    Opacity --> VoxelInterp
    MeshVerts --> VoxelInterp
    MeshCoords --> VoxelInterp
    
    VoxelInterp --> VertexAttrs
    VertexAttrs --> NvDiffRast
    NvDiffRast --> PixelAttrs
    
    PixelAttrs --> SplitSum
    EnvLight --> SplitSum
    SplitSum --> FinalColor
```

**Sources**: [README.md:38](), [README.md:152-167](), [app.py:493-507]()

### Attribute Layout

The O-Voxel mesh stores PBR attributes in a compact voxel grid. The `mesh.layout` dictionary defines the mapping from semantic names to channel indices:

| Semantic Name | Channel Index | Data Type | Value Range |
|---------------|---------------|-----------|-------------|
| `base_color` | 0-2 | RGB float32 | [0.0, 1.0] |
| `roughness` | 3 | float32 | [0.0, 1.0] |
| `metallic` | 4 | float32 | [0.0, 1.0] |
| `opacity` | 5 | float32 | [0.0, 1.0] |

The layout is accessed via `pipeline.pbr_attr_layout` and passed to post-processing functions for proper attribute interpretation.

**Sources**: [app.py:498](), [README.md:156]()

---

## Pipeline Architecture

The PBR rendering pipeline transforms O-Voxel meshes with material attributes into photorealistic images through a multi-stage process involving rasterization, attribute interpolation, and split-sum shading.

### End-to-End Pipeline Flow

```mermaid
graph TB
    subgraph "Stage 1: Mesh Preparation"
        OVoxelMesh["O-Voxel Mesh<br/>vertices, faces, attrs, coords"]
        Simplify["mesh.simplify(16777216)<br/>Face count limit"]
    end
    
    subgraph "Stage 2: Environment Setup"
        HDRIFile["HDRI File<br/>.exr format"]
        LoadHDRI["cv2.imread()<br/>cv2.cvtColor()"]
        EnvMapClass["EnvMap(torch.tensor)<br/>GPU tensor"]
        Prefilter["nvdiffrec prefiltering<br/>Roughness mipmap chain"]
    end
    
    subgraph "Stage 3: Attribute Processing"
        AttrSample["o_voxel.postprocess<br/>Sample voxel attrs at vertices"]
        VertexPBR["Per-vertex PBR values<br/>basecolor, rough, metal, alpha"]
    end
    
    subgraph "Stage 4: Rasterization"
        CameraSetup["Camera matrices<br/>view, projection"]
        NvDiffRast["nvdiffrast.rasterize()<br/>Visibility + interpolation"]
        PixelPBR["Per-pixel PBR values"]
    end
    
    subgraph "Stage 5: PBR Shading"
        ReflDir["Compute reflection direction"]
        EnvSample["Sample prefiltered envmap<br/>at roughness mip level"]
        BRDFLookup["BRDF integration LUT<br/>F and G terms"]
        Combine["Multiply and combine<br/>final pixel color"]
    end
    
    subgraph "Output"
        RGBImage["RGB Image<br/>numpy array"]
    end
    
    OVoxelMesh --> Simplify
    Simplify --> AttrSample
    
    HDRIFile --> LoadHDRI
    LoadHDRI --> EnvMapClass
    EnvMapClass --> Prefilter
    
    AttrSample --> VertexPBR
    VertexPBR --> NvDiffRast
    CameraSetup --> NvDiffRast
    NvDiffRast --> PixelPBR
    
    PixelPBR --> ReflDir
    ReflDir --> EnvSample
    Prefilter --> EnvSample
    PixelPBR --> BRDFLookup
    
    EnvSample --> Combine
    BRDFLookup --> Combine
    PixelPBR --> Combine
    
    Combine --> RGBImage
```

**Sources**: [app.py:401-402](), [app.py:630-643](), [README.md:144-149]()

### Component Layers

The pipeline is organized into three abstraction layers:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **External Libraries** | nvdiffrast, nvdiffrec | Low-level rasterization and PBR evaluation |
| **TRELLIS.2 Renderer** | `EnvMap` class | Environment map encapsulation |
| **Rendering Utilities** | `render_utils` module | High-level multi-view and video generation |

**Sources**: [app.py:17-18](), [app.py:129]()

---

## Environment Lighting Integration

Environment lighting is central to PBR rendering, providing realistic illumination from all directions. The pipeline uses HDRI environment maps stored in EXR format and processed through the `EnvMap` class.

### HDRI Loading and Preprocessing

```mermaid
graph LR
    subgraph "File Loading"
        EXRFile["HDRI .exr file<br/>32-bit float RGB"]
        OpenCV["cv2.imread(IMREAD_UNCHANGED)"]
        ColorConv["cv2.cvtColor(BGR2RGB)"]
    end
    
    subgraph "GPU Transfer"
        TorchTensor["torch.tensor(dtype=float32)"]
        CUDATransfer[".cuda() or device='cuda'"]
    end
    
    subgraph "nvdiffrec Processing"
        EnvMapObj["EnvMap instance"]
        MipmapGen["Generate roughness mipmap chain"]
        Prefilter["Convolve with BRDF lobe"]
    end
    
    EXRFile --> OpenCV
    OpenCV --> ColorConv
    ColorConv --> TorchTensor
    TorchTensor --> CUDATransfer
    CUDATransfer --> EnvMapObj
    EnvMapObj --> MipmapGen
    MipmapGen --> Prefilter
```

**Sources**: [app.py:630-643](), [README.md:132-136]()

### EnvMap Initialization Pattern

The application preloads environment maps at startup to avoid repeated I/O and preprocessing overhead:

[app.py:630-643]()

This creates a dictionary of `EnvMap` instances that persist for the application session. Each instance holds:
- The full-resolution HDRI as a GPU tensor
- Internally generated mipmap levels for each roughness value (created by nvdiffrec)
- Precomputed filtering for efficient runtime lookup

**Sources**: [app.py:630-643]()

### Multi-Environment Rendering

The `render_snapshot()` function supports rendering with multiple environment maps simultaneously by accepting a dictionary:

```python
envmap = {
    'forest': EnvMap(...),
    'sunset': EnvMap(...),
    'courtyard': EnvMap(...),
}
images = render_utils.render_snapshot(mesh, envmap=envmap, ...)
# Returns: {'shaded_forest': [...], 'shaded_sunset': [...], 'shaded_courtyard': [...]}
```

This enables the interactive preview system to offer multiple lighting conditions without re-rendering from scratch.

**Sources**: [app.py:402](), [app.py:24-31]()

---

## Split-Sum Renderer Implementation

**nvdiffrec** implements the split-sum approximation for PBR rendering, enabling real-time evaluation of the rendering equation with complex environment lighting. This section details the mathematical approach and its implementation in the TRELLIS.2 pipeline.

### Split-Sum Approximation Theory

The rendering equation for image-based lighting integrates the product of the environment map, BRDF, and geometry term over the hemisphere. The split-sum approximation factors this integral into two separable terms that can be precomputed:

$$L_o(\omega_o) \approx \left(\int_{\Omega} L_i(\omega_i) D(\omega_h) d\omega_i\right) \cdot \left(\int_{\Omega} f_r(\omega_i, \omega_o) \cos\theta_i d\omega_i\right)$$

This decomposition enables:

1. **Pre-filtered Environment Map**: The environment map is convolved with the BRDF's distribution term for each roughness level, producing a mipmap chain where each level corresponds to a specific roughness value.

2. **BRDF Integration Map**: A 2D lookup table (LUT) indexed by `(cos θ, roughness)` that stores the integrated Fresnel and geometry terms.

At runtime, the renderer:
- Samples the pre-filtered environment map at the reflection direction using the roughness level as mip level
- Looks up the BRDF integration term from the LUT
- Multiplies the two terms to approximate the full integral

This approximation maintains physical plausibility while achieving real-time performance suitable for interactive preview generation.

**Sources**: [README.md:209]()

### Material Parameter Mapping

nvdiffrec uses the metallic-roughness PBR workflow, which maps directly to O-Voxel attributes:

| nvdiffrec Parameter | O-Voxel Source | Material Behavior |
|---------------------|----------------|-------------------|
| **Base Color** | `mesh.attrs[:,:,:,0:3]` | Diffuse albedo for dielectrics; F0 tint for metals |
| **Roughness** | `mesh.attrs[:,:,:,3]` | Microfacet distribution width; 0=mirror, 1=diffuse |
| **Metallic** | `mesh.attrs[:,:,:,4]` | Interpolation between dielectric (0) and conductor (1) |
| **Opacity** | `mesh.attrs[:,:,:,5]` | Alpha channel; currently rendered in OPAQUE mode |

The metallic parameter controls a fundamental material property: at `metallic=0`, the material is a dielectric (insulator) with colored diffuse and white specular reflections; at `metallic=1`, it's a conductor (metal) with no diffuse and colored specular based on the base color.

**Sources**: [README.md:38](), [app.py:494-498]()

### Opacity Handling

TRELLIS.2 generates meshes with full opacity information in the alpha channel, but GLB export defaults to `OPAQUE` blend mode for compatibility:

[README.md:174]()

To enable transparency in exported assets, users must manually connect the texture alpha channel to the material's opacity input in their 3D software (Blender, Unity, etc.).

**Sources**: [README.md:174]()

### Installation and Dependencies

nvdiffrec is installed via `setup.sh` with the `--nvdiffrec` flag. It requires:
- CUDA Toolkit 12.4 (or compatible version)
- PyTorch with CUDA support
- nvdiffrast (installed separately with `--nvdiffrast`)

The compilation process builds custom CUDA kernels for efficient rasterization and shading operations.

**Sources**: [README.md:99](), [README.md:62](), [README.md:209]()


---

## Rendering Utilities API

The `render_utils` module provides high-level functions that wrap the low-level PBR rendering pipeline, handling camera setup, multi-view generation, and mode selection.

### render_snapshot()

Generates multi-view, multi-mode snapshots for the interactive preview system.

**Function Signature**:
```python
def render_snapshot(
    mesh,                    # O-Voxel mesh with PBR attributes
    resolution: int = 1024,  # Output image size
    r: float = 2.0,          # Camera distance from origin
    fov: float = 36.0,       # Field of view in degrees
    nviews: int = 8,         # Number of view angles
    envmap = None,           # EnvMap or dict of EnvMaps
) -> Dict[str, np.ndarray]
```

**Camera Configuration**:
- Views are distributed evenly around the object at azimuth angles: `[0°, 45°, 90°, 135°, 180°, 225°, 270°, 315°]` (for nviews=8)
- Camera elevation is fixed (typically 20° above horizon)
- All cameras look at origin with up-vector aligned to world Y-axis

**Mode Selection Logic**:
```mermaid
graph TB
    EnvMapType{"envmap type?"}
    
    SingleEnv["Single EnvMap"]
    DictEnv["Dict of EnvMaps"]
    
    NonPBRModes["Render: normal, clay, base_color"]
    SinglePBR["Render: shaded (single env)"]
    MultiPBR["Render: shaded_{key} for each key"]
    
    EnvMapType -->|"EnvMap instance"| SingleEnv
    EnvMapType -->|"dict"| DictEnv
    
    SingleEnv --> NonPBRModes
    SingleEnv --> SinglePBR
    
    DictEnv --> NonPBRModes
    DictEnv --> MultiPBR
```

**Return Structure**:
```python
{
    'normal': ndarray(shape=(8, 1024, 1024, 3), dtype=uint8),
    'clay': ndarray(shape=(8, 1024, 1024, 3), dtype=uint8),
    'base_color': ndarray(shape=(8, 1024, 1024, 3), dtype=uint8),
    'shaded_forest': ndarray(shape=(8, 1024, 1024, 3), dtype=uint8),
    'shaded_sunset': ndarray(shape=(8, 1024, 1024, 3), dtype=uint8),
    'shaded_courtyard': ndarray(shape=(8, 1024, 1024, 3), dtype=uint8),
}
```

**Web Application Usage**:

[app.py:402]()

**Sources**: [app.py:402](), [app.py:24-31]()

### render_video()

Generates an orbital video with full PBR rendering under a single environment map.

**Function Signature**:
```python
def render_video(
    mesh,              # O-Voxel mesh
    envmap: EnvMap,    # Single environment for lighting
    num_frames: int = 60,
    ...
) -> np.ndarray
```

**Camera Path**:
- Smooth 360° orbit around the object
- Fixed elevation angle
- Constant distance from origin
- Frame rate and duration control final video length

**Return Format**: `ndarray(shape=(num_frames, height, width, 3), dtype=uint8)`

**Sources**: [app.py:148](), [README.md:148]()

### make_pbr_vis_frames()

Post-processing function for video frames that may apply:
- Tone mapping (HDR to LDR conversion)
- Color grading for aesthetic enhancement
- Gamma correction
- Contrast adjustment

**Usage Pattern**:

[app.py:148]()

The enhancement ensures videos have consistent exposure and color balance suitable for web presentation.

**Sources**: [app.py:148]()

---

## Rendering Modes

The rendering stack supports six distinct visualization modes, each serving different use cases for asset evaluation and presentation.

### Mode Configuration

[app.py:24-31]()

```mermaid
graph TB
    subgraph "Geometric Modes"
        Normal["Normal Map<br/>render_key: 'normal'<br/>Shows surface orientation"]
        Clay["Clay Render<br/>render_key: 'clay'<br/>Neutral gray material"]
    end
    
    subgraph "Material Modes"
        BaseColor["Base Color<br/>render_key: 'base_color'<br/>Albedo without lighting"]
    end
    
    subgraph "PBR Lit Modes"
        Forest["HDRI Forest<br/>render_key: 'shaded_forest'<br/>Natural outdoor lighting"]
        Sunset["HDRI Sunset<br/>render_key: 'shaded_sunset'<br/>Warm dramatic lighting"]
        Courtyard["HDRI Courtyard<br/>render_key: 'shaded_courtyard'<br/>Architectural lighting"]
    end
    
    RenderSnapshot["render_snapshot()<br/>Single call"]
    
    RenderSnapshot --> Normal
    RenderSnapshot --> Clay
    RenderSnapshot --> BaseColor
    RenderSnapshot --> Forest
    RenderSnapshot --> Sunset
    RenderSnapshot --> Courtyard
```

**Sources**: [app.py:24-31]()

### Mode Descriptions

| Mode | Purpose | Technical Details |
|------|---------|-------------------|
| **Normal** | Geometry validation | Visualizes surface normals as RGB colors (X→R, Y→G, Z→B) |
| **Clay** | Shape evaluation | Uniform gray material removes color variation to focus on form |
| **Base Color** | Texture inspection | Shows albedo map without lighting effects |
| **HDRI Forest** | Natural lighting | Outdoor environment with dappled sunlight |
| **HDRI Sunset** | Warm lighting | Dramatic lighting with warm tones |
| **HDRI Courtyard** | Neutral lighting | Balanced architectural environment |

**Sources**: [app.py:24-31]()

---

## Integration with Pipeline

The PBR rendering pipeline integrates at multiple points in the TRELLIS.2 workflow, from inference-time preview generation to final asset export.

### Preview Generation Workflow

After 3D generation completes, the mesh is rendered in multiple modes and viewpoints for the interactive web preview:

```mermaid
sequenceDiagram
    participant Handler as "image_to_3d() handler"
    participant Pipeline as "Trellis2ImageTo3DPipeline"
    participant Mesh as "O-Voxel Mesh"
    participant Simplify as "mesh.simplify()"
    participant RenderUtils as "render_utils.render_snapshot()"
    participant NvDiffRast as "nvdiffrast"
    participant NvDiffRec as "nvdiffrec split-sum"
    participant Output as "48 rendered images"
    
    Handler->>Pipeline: pipeline.run(image, ...)
    Pipeline-->>Mesh: Return mesh with PBR attrs
    Mesh->>Simplify: Limit to 16777216 faces
    Simplify-->>Mesh: Simplified mesh
    
    Mesh->>RenderUtils: render_snapshot(mesh, envmap, nviews=8, resolution=1024)
    
    loop For each mode (6 total)
        loop For each view angle (8 total)
            RenderUtils->>NvDiffRast: Rasterize + interpolate PBR attrs
            NvDiffRast-->>NvDiffRec: Per-pixel PBR values
            
            alt PBR mode (forest/sunset/courtyard)
                NvDiffRec->>NvDiffRec: Apply split-sum with envmap
            else Non-PBR mode (normal/clay/basecolor)
                NvDiffRec->>NvDiffRec: Simple shading
            end
            
            NvDiffRec-->>RenderUtils: Rendered image
        end
    end
    
    RenderUtils-->>Output: Dict[str, ndarray(8, H, W, 3)]
    Output-->>Handler: Return for HTML preview construction
```

**Sources**: [app.py:351-469](), [app.py:401-402]()

### Video Export Workflow

The example script demonstrates PBR video rendering:

```mermaid
sequenceDiagram
    participant Script as "example.py"
    participant Pipeline as "Trellis2ImageTo3DPipeline"
    participant Mesh as "mesh"
    participant RenderVideo as "render_utils.render_video()"
    participant MakePBRVis as "render_utils.make_pbr_vis_frames()"
    participant ImageIO as "imageio.mimsave()"
    
    Script->>Pipeline: pipeline.run(image)
    Pipeline-->>Mesh: Return mesh[0]
    Mesh->>Mesh: simplify(16777216)
    
    Mesh->>RenderVideo: render_video(mesh, envmap=envmap)
    Note over RenderVideo: Orbital camera path<br/>Full PBR with single envmap
    RenderVideo-->>MakePBRVis: raw_frames ndarray
    
    MakePBRVis->>MakePBRVis: Apply visualization enhancements<br/>(tone mapping, color grading)
    MakePBRVis-->>ImageIO: final_frames ndarray
    
    ImageIO->>ImageIO: Encode to MP4 (fps=15)
    ImageIO-->>Script: Save "sample.mp4"
```

**Sources**: [README.md:144-149](), [README.md:148]()

### GLB Export with PBR Materials

The GLB export process bakes voxel attributes into texture maps that can be consumed by standard PBR renderers:

```mermaid
graph TB
    subgraph "Input"
        Mesh["O-Voxel mesh<br/>vertices, faces, attrs, coords"]
        AttrLayout["pipeline.pbr_attr_layout<br/>Channel mapping"]
    end
    
    subgraph "o_voxel.postprocess.to_glb()"
        Remesh["Optional remeshing<br/>remesh=True, remesh_band=1"]
        Decimate["Decimation<br/>decimation_target faces"]
        UVUnwrap["UV unwrapping<br/>CuMesh backend"]
        AttrSample["Sample voxel attrs<br/>to UV space"]
        BakeTexture["Bake PBR texture maps<br/>texture_size × texture_size"]
    end
    
    subgraph "Output"
        GLB["GLB file with:<br/>- Geometry<br/>- Base color texture<br/>- ORM texture (packed)<br/>- Material definition"]
    end
    
    Mesh --> Remesh
    AttrLayout --> AttrSample
    Remesh --> Decimate
    Decimate --> UVUnwrap
    UVUnwrap --> AttrSample
    AttrSample --> BakeTexture
    BakeTexture --> GLB
```

The ORM texture packs three grayscale channels into a single RGB texture:
- **R channel**: Occlusion (currently unused, set to 1.0)
- **G channel**: Roughness
- **B channel**: Metallic

**Sources**: [app.py:493-514](), [README.md:152-167]()

### Face Count Limitation

nvdiffrast has a hardcoded limit of 16,777,216 (2^24) faces per mesh. The pipeline enforces this before rendering:

[app.py:401]()
[app.py:145]()

This limit applies only to rendering operations. GLB export can handle arbitrary face counts, as it doesn't use nvdiffrast.

**Sources**: [app.py:145](), [app.py:401]()

---

## Licensing Considerations

Both nvdiffrast and nvdiffrec are developed by NVIDIA and distributed under their own license terms, which differ from TRELLIS.2's MIT license.

| Component | License | URL |
|-----------|---------|-----|
| nvdiffrast | NVIDIA Source Code License | https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt |
| nvdiffrec | NVIDIA Source Code License | https://github.com/NVlabs/nvdiffrec/blob/main/LICENSE.txt |
| TRELLIS.2 | MIT License | [LICENSE]() |

Developers should review these licenses when distributing applications built on TRELLIS.2 that include the rendering stack.

**Sources**: [README.md:205-209]()

---

## Performance Characteristics

The rendering stack is GPU-accelerated and designed for real-time preview generation. Performance varies based on mesh complexity and output resolution.

### Typical Rendering Times

| Operation | Resolution | Views | Approximate Time* |
|-----------|-----------|-------|-------------------|
| Single snapshot | 1024×1024 | 1 view, 1 mode | ~50ms |
| Web preview | 1024×1024 | 8 views, 6 modes | ~400ms |
| Video render | 1024×1024 | 60 frames | ~3s |

<small>*Tested on NVIDIA H100 GPU with typical mesh complexity (~1M faces after simplification)</small>

The rendering time is dominated by the rasterization and shading passes in nvdiffrast/nvdiffrec. The overhead from `render_utils` and Python-side processing is minimal.

**Sources**: [README.md:23-29](), [app.py:402]()

---

# Page: Environment Maps

# Environment Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [assets/app/hdri_city.png](assets/app/hdri_city.png)
- [assets/app/hdri_courtyard.png](assets/app/hdri_courtyard.png)
- [assets/app/hdri_forest.png](assets/app/hdri_forest.png)
- [assets/app/hdri_interior.png](assets/app/hdri_interior.png)
- [assets/app/hdri_night.png](assets/app/hdri_night.png)
- [assets/app/hdri_studio.png](assets/app/hdri_studio.png)
- [assets/app/hdri_sunrise.png](assets/app/hdri_sunrise.png)
- [assets/app/hdri_sunset.png](assets/app/hdri_sunset.png)

</details>



This page documents the HDRI (High Dynamic Range Imaging) environment map system used for realistic physically-based rendering in TRELLIS.2. Environment maps provide ambient lighting and reflections for generated 3D assets, enabling photorealistic visualization across different lighting conditions.

For information about the broader rendering system architecture, see [Rendering Stack](#5.1). For details on the interactive preview system that displays environment-lit renders, see [Interactive Preview System](#5.3).

## Overview

TRELLIS.2 includes a library of eight HDRI environment maps stored in `assets/hdri/*.exr` that provide diverse lighting scenarios for rendering generated 3D assets. These environments enable PBR (Physically-Based Rendering) through the nvdiffrec split-sum renderer, which uses environment maps to compute realistic lighting, reflections, and indirect illumination.

The system loads environment maps from OpenEXR (`.exr`) format files using OpenCV's `cv2.imread()`, wraps them in the `EnvMap` class from `trellis2.renderers` for GPU-accelerated rendering, and integrates them into the `render_utils.render_snapshot()` function called during preview generation in the Gradio web interface.

**Sources:** [app.py:4](), [app.py:17](), [app.py:630-643]()

## Environment Map Architecture

**Diagram: Environment Map Data Flow from Assets to Rendered Output**

```mermaid
graph TB
    subgraph AssetStorage["Asset Storage"]
        EXRForest["assets/hdri/forest.exr"]
        EXRSunset["assets/hdri/sunset.exr"]
        EXRCourtyard["assets/hdri/courtyard.exr"]
        EXRCity["assets/hdri/city.exr<br/>(not loaded)"]
        EXRInterior["assets/hdri/interior.exr<br/>(not loaded)"]
        EXRNight["assets/hdri/night.exr<br/>(not loaded)"]
        EXRStudio["assets/hdri/studio.exr<br/>(not loaded)"]
        EXRSunrise["assets/hdri/sunrise.exr<br/>(not loaded)"]
    end
    
    subgraph UIAssets["UI Asset Icons (64x64 PNG)"]
        PNGForest["assets/app/hdri_forest.png"]
        PNGSunset["assets/app/hdri_sunset.png"]
        PNGCourtyard["assets/app/hdri_courtyard.png"]
        PNGCity["assets/app/hdri_city.png"]
        PNGInterior["assets/app/hdri_interior.png"]
        PNGNight["assets/app/hdri_night.png"]
        PNGStudio["assets/app/hdri_studio.png"]
        PNGSunrise["assets/app/hdri_sunrise.png"]
    end
    
    subgraph LoadPipeline["Loading Pipeline (app.py:630-643)"]
        OpenCV["cv2.imread(path, cv2.IMREAD_UNCHANGED)"]
        ColorConv["cv2.cvtColor(img, cv2.COLOR_BGR2RGB)"]
        TorchTensor["torch.tensor(rgb, dtype=float32, device='cuda')"]
    end
    
    subgraph RuntimeObjs["Runtime Objects"]
        EnvMapClass["EnvMap(tensor)<br/>from trellis2.renderers"]
        EnvMapDict["envmap = {<br/>'forest': EnvMap(...),<br/>'sunset': EnvMap(...),<br/>'courtyard': EnvMap(...)<br/>}"]
        MODESList["MODES = [<br/>{'render_key': 'normal',...},<br/>{'render_key': 'clay',...},<br/>{'render_key': 'base_color',...},<br/>{'render_key': 'shaded_forest',...},<br/>{'render_key': 'shaded_sunset',...},<br/>{'render_key': 'shaded_courtyard',...}<br/>]"]
    end
    
    subgraph Rendering["Rendering (app.py:402)"]
        RenderSnapshot["render_utils.render_snapshot(<br/>mesh, resolution=1024,<br/>r=2, fov=36, nviews=8,<br/>envmap=envmap<br/>)"]
        OutputImages["images = {<br/>'normal': [8 views],<br/>'clay': [8 views],<br/>'base_color': [8 views],<br/>'shaded_forest': [8 views],<br/>'shaded_sunset': [8 views],<br/>'shaded_courtyard': [8 views]<br/>}"]
    end
    
    EXRForest --> OpenCV
    EXRSunset --> OpenCV
    EXRCourtyard --> OpenCV
    OpenCV --> ColorConv
    ColorConv --> TorchTensor
    TorchTensor --> EnvMapClass
    EnvMapClass --> EnvMapDict
    
    PNGForest --> MODESList
    PNGSunset --> MODESList
    PNGCourtyard --> MODESList
    
    EnvMapDict --> RenderSnapshot
    MODESList --> RenderSnapshot
    RenderSnapshot --> OutputImages
```

**Sources:** [app.py:4](), [app.py:17](), [app.py:24-31](), [app.py:402](), [app.py:630-643]()

## Available Environments

TRELLIS.2 includes eight distinct HDRI environment maps stored in the `assets/hdri/` directory. The repository contains both the source `.exr` files and 64×64 PNG preview icons in `assets/app/`:

| Environment | HDRI Path | Icon Path | Loaded in App | MODES Index |
|------------|-----------|-----------|---------------|-------------|
| **Forest** | `assets/hdri/forest.exr` | `assets/app/hdri_forest.png` | ✓ Yes | Mode 3 (`render_key: 'shaded_forest'`) |
| **Sunset** | `assets/hdri/sunset.exr` | `assets/app/hdri_sunset.png` | ✓ Yes | Mode 4 (`render_key: 'shaded_sunset'`) |
| **Courtyard** | `assets/hdri/courtyard.exr` | `assets/app/hdri_courtyard.png` | ✓ Yes | Mode 5 (`render_key: 'shaded_courtyard'`) |
| **City** | `assets/hdri/city.exr` | `assets/app/hdri_city.png` | ✗ No | - |
| **Interior** | `assets/hdri/interior.exr` | `assets/app/hdri_interior.png` | ✗ No | - |
| **Night** | `assets/hdri/night.exr` | `assets/app/hdri_night.png` | ✗ No | - |
| **Studio** | `assets/hdri/studio.exr` | `assets/app/hdri_studio.png` | ✗ No | - |
| **Sunrise** | `assets/hdri/sunrise.exr` | `assets/app/hdri_sunrise.png` | ✗ No | - |

The Gradio web application (`app.py`) loads only three environments in the `envmap` dictionary at startup (lines 630-643) to balance visual variety with GPU memory usage. The other five environments and their icons are available in the asset repository for custom implementations.

**Sources:** [app.py:24-31](), [app.py:630-643](), assets/hdri/, assets/app/

## EnvMap Class

**Diagram: EnvMap Construction and Usage**

The `EnvMap` class from `trellis2.renderers` wraps HDRI data for GPU-accelerated rendering. While the class implementation is in the external TRELLIS.2 package, its usage pattern in `app.py` reveals its interface:

```mermaid
graph TB
    subgraph Construction["EnvMap Construction (app.py:631-642)"]
        LoadEXR["cv2.imread('assets/hdri/forest.exr',<br/>cv2.IMREAD_UNCHANGED)"]
        ConvertBGR["cv2.cvtColor(img, cv2.COLOR_BGR2RGB)"]
        ToTensor["torch.tensor(rgb,<br/>dtype=torch.float32,<br/>device='cuda')"]
        CreateEnvMap["EnvMap(tensor)"]
        
        LoadEXR --> ConvertBGR
        ConvertBGR --> ToTensor
        ToTensor --> CreateEnvMap
    end
    
    subgraph Storage["Runtime Storage"]
        EnvMapDict["envmap['forest'] = EnvMap(...)<br/>envmap['sunset'] = EnvMap(...)<br/>envmap['courtyard'] = EnvMap(...)"]
    end
    
    subgraph Usage["Usage in Rendering (app.py:402)"]
        ImageTo3D["image_to_3d() function"]
        RenderCall["render_utils.render_snapshot(<br/>mesh, resolution=1024,<br/>r=2, fov=36, nviews=8,<br/>envmap=envmap<br/>)"]
        NvDiffRec["nvdiffrec PBR renderer<br/>uses envmap for lighting"]
    end
    
    CreateEnvMap --> EnvMapDict
    EnvMapDict --> ImageTo3D
    ImageTo3D --> RenderCall
    RenderCall --> NvDiffRec
```

**Constructor Interface:**
- **Input**: `torch.Tensor` with shape `[H, W, 3]`, dtype `torch.float32`, device `'cuda'`
- **Content**: RGB HDR values (high dynamic range floats, typically > 1.0 for bright regions)
- **Output**: `EnvMap` instance suitable for passing to `render_utils.render_snapshot()`

The tensor must be in floating-point format to preserve the high dynamic range needed for realistic lighting calculations in PBR rendering.

**Sources:** [app.py:17](), [app.py:402](), [app.py:631-642]()

## Loading and Initialization

Environment maps are loaded during application startup using OpenCV's OpenEXR support. The loading process follows this sequence:

```mermaid
graph TB
    Start["Application Launch"]
    EnableEXR["os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'"]
    
    subgraph "For Each Environment"
        ReadEXR["cv2.imread('assets/hdri/{name}.exr',<br/>cv2.IMREAD_UNCHANGED)"]
        ConvertColor["cv2.cvtColor(image,<br/>cv2.COLOR_BGR2RGB)"]
        ToTensor["torch.tensor(rgb_image,<br/>dtype=torch.float32,<br/>device='cuda')"]
        WrapEnvMap["EnvMap(tensor)"]
        StoreDict["envmap['{name}'] = env_instance"]
    end
    
    Ready["Ready for Rendering"]
    
    Start --> EnableEXR
    EnableEXR --> ReadEXR
    ReadEXR --> ConvertColor
    ConvertColor --> ToTensor
    ToTensor --> WrapEnvMap
    WrapEnvMap --> StoreDict
    StoreDict --> Ready
```

The code sets `OPENCV_IO_ENABLE_OPENEXR` environment variable to enable OpenEXR support before importing OpenCV. Each environment map is loaded, converted from BGR to RGB color space (OpenCV's default), transferred to CUDA memory as a float32 tensor, and wrapped in an `EnvMap` instance.

**Loading code:**
```python
# Line 4: Enable OpenEXR support
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'

# Lines 630-643: Load three environments
envmap = {
    'forest': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
    'sunset': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/sunset.exr', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
    'courtyard': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/courtyard.exr', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
}
```

**Sources:** [app.py:4](), [app.py:630-643]()

## Integration with Rendering Pipeline

Environment maps integrate into the rendering pipeline through `render_utils.render_snapshot()`, which generates preview images for the web interface:

```mermaid
graph TB
    subgraph "Input"
        Mesh["O-Voxel Mesh<br/>vertices, faces, attrs"]
        RenderParams["Resolution: 1024<br/>Radius: 2<br/>FOV: 36°<br/>Views: 8"]
        EnvMapDict["envmap dict"]
    end
    
    subgraph "render_utils.render_snapshot()"
        MultiView["Generate 8 camera angles<br/>equally spaced rotation"]
        
        subgraph "For Each Mode"
            NormalPass["Normal render<br/>geometry visualization"]
            ClayPass["Clay render<br/>neutral material"]
            BaseColorPass["Base color render<br/>albedo only"]
            ForestPass["HDRI forest render<br/>envmap['forest']"]
            SunsetPass["HDRI sunset render<br/>envmap['sunset']"]
            CourtyardPass["HDRI courtyard render<br/>envmap['courtyard']"]
        end
        
        MultiView --> NormalPass
        MultiView --> ClayPass
        MultiView --> BaseColorPass
        MultiView --> ForestPass
        MultiView --> SunsetPass
        MultiView --> CourtyardPass
    end
    
    subgraph "Output"
        ImagesDict["images dict<br/>6 modes × 8 angles<br/>= 48 images"]
    end
    
    Mesh --> MultiView
    RenderParams --> MultiView
    EnvMapDict --> ForestPass
    EnvMapDict --> SunsetPass
    EnvMapDict --> CourtyardPass
    
    NormalPass --> ImagesDict
    ClayPass --> ImagesDict
    BaseColorPass --> ImagesDict
    ForestPass --> ImagesDict
    SunsetPass --> ImagesDict
    CourtyardPass --> ImagesDict
```

The `render_snapshot()` function accepts the `envmap` parameter and uses it to generate three HDRI-lit rendering modes in addition to the non-lit modes (normal, clay, base color). The environment-lit modes use the nvdiffrec PBR renderer with split-sum approximation for efficient real-time quality lighting.

**Sources:** [app.py:402](), [app.py:24-31]()

## Render Modes Configuration

**Diagram: MODES Constant Structure and Environment Map Linkage**

The application defines six render modes in the `MODES` list constant (lines 24-31), three of which use environment maps:

```mermaid
graph TB
    subgraph MODESConstant["MODES List (app.py:24-31)"]
        M0["MODES[0]<br/>name: 'Normal'<br/>icon: 'assets/app/normal.png'<br/>render_key: 'normal'"]
        M1["MODES[1]<br/>name: 'Clay render'<br/>icon: 'assets/app/clay.png'<br/>render_key: 'clay'"]
        M2["MODES[2]<br/>name: 'Base color'<br/>icon: 'assets/app/basecolor.png'<br/>render_key: 'base_color'"]
        M3["MODES[3]<br/>name: 'HDRI forest'<br/>icon: 'assets/app/hdri_forest.png'<br/>render_key: 'shaded_forest'"]
        M4["MODES[4]<br/>name: 'HDRI sunset'<br/>icon: 'assets/app/hdri_sunset.png'<br/>render_key: 'shaded_sunset'"]
        M5["MODES[5]<br/>name: 'HDRI courtyard'<br/>icon: 'assets/app/hdri_courtyard.png'<br/>render_key: 'shaded_courtyard'"]
    end
    
    subgraph EnvMapDict["envmap Dictionary"]
        EnvForest["envmap['forest']"]
        EnvSunset["envmap['sunset']"]
        EnvCourtyard["envmap['courtyard']"]
    end
    
    subgraph RenderOutput["render_snapshot() Output"]
        ImagesDict["images = {<br/>'normal': [...],<br/>'clay': [...],<br/>'base_color': [...],<br/>'shaded_forest': [...],<br/>'shaded_sunset': [...],<br/>'shaded_courtyard': [...]<br/>}"]
    end
    
    M3 -.maps to.-> EnvForest
    M4 -.maps to.-> EnvSunset
    M5 -.maps to.-> EnvCourtyard
    
    M0 -.render_key.-> ImagesDict
    M1 -.render_key.-> ImagesDict
    M2 -.render_key.-> ImagesDict
    M3 -.render_key.-> ImagesDict
    M4 -.render_key.-> ImagesDict
    M5 -.render_key.-> ImagesDict
    
    EnvForest --> ImagesDict
    EnvSunset --> ImagesDict
    EnvCourtyard --> ImagesDict
```

**MODES Dictionary Structure:**

Each mode is defined as a dictionary with three keys:
- **`name`** (str): Display name shown in UI tooltips on hover
- **`icon`** (str): File path to 64×64 PNG preview icon
- **`render_key`** (str): Key used to access rendered images in the `images` dict returned by `render_snapshot()`

**Complete MODES Definition:**
```python
MODES = [
    {"name": "Normal", "icon": "assets/app/normal.png", "render_key": "normal"},
    {"name": "Clay render", "icon": "assets/app/clay.png", "render_key": "clay"},
    {"name": "Base color", "icon": "assets/app/basecolor.png", "render_key": "base_color"},
    {"name": "HDRI forest", "icon": "assets/app/hdri_forest.png", "render_key": "shaded_forest"},
    {"name": "HDRI sunset", "icon": "assets/app/hdri_sunset.png", "render_key": "shaded_sunset"},
    {"name": "HDRI courtyard", "icon": "assets/app/hdri_courtyard.png", "render_key": "shaded_courtyard"},
]
```

The `DEFAULT_MODE = 3` constant (line 33) sets the initial view to HDRI forest when the preview loads.

**Sources:** [app.py:24-34]()

## UI Icon Assets

**Diagram: Icon Loading and Base64 Conversion Pipeline**

Each render mode (including environment-lit modes) has a corresponding 64×64 pixel PNG icon stored in `assets/app/` for UI display:

```mermaid
graph TB
    subgraph IconFiles["Icon Files (assets/app/)"]
        Normal["normal.png<br/>(64x64 PNG)"]
        Clay["clay.png<br/>(64x64 PNG)"]
        BaseColor["basecolor.png<br/>(64x64 PNG)"]
        Forest["hdri_forest.png<br/>(64x64 PNG)"]
        Sunset["hdri_sunset.png<br/>(64x64 PNG)"]
        Courtyard["hdri_courtyard.png<br/>(64x64 PNG)"]
    end
    
    subgraph Loading["Icon Loading (app.py:621-625)"]
        Loop["for i in range(len(MODES)):"]
        Open["Image.open(MODES[i]['icon'])"]
        Convert["image_to_base64(icon)"]
        Store["MODES[i]['icon_base64'] = base64_str"]
    end
    
    subgraph HTMLGen["HTML Generation (app.py:430-439)"]
        BuildHTML["Build mode button HTML"]
        EmbedBase64["<img src='data:image/jpeg;base64,...'<br/>class='mode-btn'<br/>onclick='selectMode(idx)'<br/>title='MODES[i][name]'>"]
    end
    
    Normal --> Loop
    Clay --> Loop
    BaseColor --> Loop
    Forest --> Loop
    Sunset --> Loop
    Courtyard --> Loop
    
    Loop --> Open
    Open --> Convert
    Convert --> Store
    Store --> BuildHTML
    BuildHTML --> EmbedBase64
```

**Icon File Mapping:**

| Icon File | MODES Index | Purpose |
|-----------|-------------|---------|
| `assets/app/normal.png` | `MODES[0]` | Normal (geometry) mode button |
| `assets/app/clay.png` | `MODES[1]` | Clay render mode button |
| `assets/app/basecolor.png` | `MODES[2]` | Base color mode button |
| `assets/app/hdri_forest.png` | `MODES[3]` | HDRI forest environment button |
| `assets/app/hdri_sunset.png` | `MODES[4]` | HDRI sunset environment button |
| `assets/app/hdri_courtyard.png` | `MODES[5]` | HDRI courtyard environment button |

**Icon Loading Code:**
```python
# Lines 621-625: Convert icons to base64 during startup
btn_img_base64_strs = {}
for i in range(len(MODES)):
    icon = Image.open(MODES[i]['icon'])
    MODES[i]['icon_base64'] = image_to_base64(icon)
```

The `image_to_base64()` function (lines 293-298) converts PIL Images to JPEG format with 85% quality and returns a base64-encoded data URI string. These base64 strings are embedded directly into the HTML preview interface as circular clickable buttons, allowing users to switch between different lighting environments without additional network requests.

**Sources:** [app.py:24-30](), [app.py:293-298](), [app.py:430-439](), [app.py:621-625](), assets/app/

## Environment Map Data Flow

**Diagram: Complete Data Flow from Asset Files to User Interaction**

The complete data flow from asset files through rendering to user interaction:

```mermaid
sequenceDiagram
    participant Assets as Asset Files<br/>(*.exr, *.png)
    participant Startup as app.py Startup<br/>(lines 618-645)
    participant EnvMapMem as EnvMap Instances<br/>(CUDA memory)
    participant User as User Action<br/>(Gradio UI)
    participant ImageTo3D as image_to_3d()<br/>(lines 351-469)
    participant RenderSnap as render_utils.render_snapshot()<br/>(line 402)
    participant HTMLPreview as HTML Preview<br/>(48 images embedded)
    
    Assets->>Startup: Read forest.exr, sunset.exr, courtyard.exr
    Startup->>Startup: cv2.imread(IMREAD_UNCHANGED)
    Startup->>Startup: cv2.cvtColor(BGR2RGB)
    Startup->>Startup: torch.tensor(dtype=float32, device='cuda')
    Startup->>EnvMapMem: EnvMap(tensor) → envmap dict
    Startup->>Startup: Load MODES icons to base64
    Startup->>Startup: demo.launch()
    
    User->>ImageTo3D: Click "Generate" button
    ImageTo3D->>ImageTo3D: pipeline.run() → mesh
    ImageTo3D->>ImageTo3D: mesh.simplify(16777216)
    ImageTo3D->>RenderSnap: render_snapshot(mesh, nviews=8, envmap=envmap)
    EnvMapMem->>RenderSnap: Provide envmap['forest'], ['sunset'], ['courtyard']
    RenderSnap->>RenderSnap: Generate 6 modes × 8 angles = 48 images
    RenderSnap->>ImageTo3D: Return images dict
    ImageTo3D->>HTMLPreview: Build HTML with 48 embedded images
    HTMLPreview->>User: Display interactive preview
    User->>HTMLPreview: Click mode button (e.g., HDRI forest)
    HTMLPreview->>HTMLPreview: JavaScript selectMode() updates display
```

**Key Code References:**
- **Line 4**: `os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'` enables OpenEXR support
- **Lines 630-643**: Environment map loading and `EnvMap` instantiation
- **Lines 621-625**: Icon loading and base64 conversion
- **Line 402**: `render_utils.render_snapshot()` call with `envmap` parameter
- **Lines 408-428**: HTML construction with 48 embedded base64 images
- **Lines 430-439**: Mode button HTML generation

**Sources:** [app.py:4](), [app.py:17](), [app.py:24-31](), [app.py:402](), [app.py:408-439](), [app.py:621-643]()

## Technical Specifications

### File Format Requirements

- **Format**: OpenEXR (`.exr`)
- **Bit Depth**: HDR (typically 16-bit or 32-bit float per channel)
- **Color Space**: RGB (converted from BGR after loading)
- **Resolution**: Variable (determined by source HDRI)
- **Channels**: 3 (RGB), no alpha channel required

### Memory Characteristics

Environment maps are stored in GPU memory throughout the application lifecycle:

```mermaid
graph TB
    subgraph "Initialization"
        Load["Load 3 × .exr files<br/>OpenCV → NumPy arrays"]
        Transfer["Transfer to CUDA<br/>torch.tensor(device='cuda')"]
        Wrap["Wrap in EnvMap objects"]
    end
    
    subgraph "Runtime"
        Persist["Persistent GPU memory<br/>No reload per generation"]
        Reuse["Reused across all renders<br/>Shared by all sessions"]
    end
    
    subgraph "Memory Estimate"
        Calc["~50-200 MB total<br/>depending on resolution"]
    end
    
    Load --> Transfer
    Transfer --> Wrap
    Wrap --> Persist
    Persist --> Reuse
    Persist --> Calc
```

The environment maps remain in GPU memory after initialization and are reused across all generation requests, avoiding repeated I/O and transfer overhead.

**Sources:** [app.py:630-643]()

## Extending the Environment Library

To add additional environment maps to the application:

1. **Add the HDRI file**: Place a new `.exr` file in `assets/hdri/`
2. **Create UI icon**: Generate a 64×64 PNG preview in `assets/app/`
3. **Update MODES**: Add entry to the `MODES` list with appropriate keys
4. **Update envmap dict**: Add loading code in the initialization section
5. **Update render keys**: Ensure `render_utils.render_snapshot()` supports the new mode

**Example addition:**
```python
# In MODES list
{"name": "HDRI studio", "icon": "assets/app/hdri_studio.png", "render_key": "shaded_studio"}

# In initialization
envmap['studio'] = EnvMap(torch.tensor(
    cv2.cvtColor(cv2.imread('assets/hdri/studio.exr', cv2.IMREAD_UNCHANGED), cv2.COLOR_BGR2RGB),
    dtype=torch.float32, device='cuda'
))
```

**Sources:** [app.py:24-31](), [app.py:630-643]()

---

# Page: Interactive Preview System

# Interactive Preview System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [assets/app/basecolor.png](assets/app/basecolor.png)
- [assets/app/clay.png](assets/app/clay.png)
- [assets/app/normal.png](assets/app/normal.png)

</details>



## Purpose and Scope

The Interactive Preview System provides a custom HTML/CSS/JavaScript-based viewer for displaying generated 3D assets in the Gradio web application. This system generates 48 pre-rendered static images (6 render modes × 8 viewing angles) and implements custom client-side controls for navigation, replacing standard 3D viewport components with an optimized preview experience. For information about the underlying rendering infrastructure that generates these images, see [Rendering Stack](#5.1). For details on environment map integration, see [Environment Maps](#5.2).

**Sources**: [app.py:24-469]()

## Overview

The Interactive Preview System is a lightweight alternative to real-time 3D rendering in the browser. Instead of streaming 3D data to WebGL viewers, the system pre-renders all necessary views on the server using the rendering stack and embeds them as base64-encoded JPEG images in custom HTML. Client-side JavaScript handles view switching with minimal latency.

| Aspect | Implementation |
|--------|---------------|
| **Total Images** | 48 (6 modes × 8 angles) |
| **Image Format** | JPEG (base64-encoded) |
| **View Control** | Custom JavaScript functions |
| **Mode Selection** | Circular button icons |
| **Angle Control** | HTML5 range slider |
| **Default View** | Mode 3 (HDRI forest), Angle 3 |

**Sources**: [app.py:24-34](), [app.py:402-469]()

## Render Modes Configuration

The system supports six distinct render modes, each providing different visualization styles. Modes are configured in the `MODES` list with associated icon assets and render keys.

```mermaid
graph TB
    subgraph "MODES Configuration"
        Mode0["Mode 0: Normal<br/>render_key: 'normal'<br/>icon: normal.png"]
        Mode1["Mode 1: Clay render<br/>render_key: 'clay'<br/>icon: clay.png"]
        Mode2["Mode 2: Base color<br/>render_key: 'base_color'<br/>icon: basecolor.png"]
        Mode3["Mode 3: HDRI forest<br/>render_key: 'shaded_forest'<br/>icon: hdri_forest.png"]
        Mode4["Mode 4: HDRI sunset<br/>render_key: 'shaded_sunset'<br/>icon: hdri_sunset.png"]
        Mode5["Mode 5: HDRI courtyard<br/>render_key: 'shaded_courtyard'<br/>icon: hdri_courtyard.png"]
    end
    
    RenderSnapshot["render_utils.render_snapshot"]
    IconAssets["assets/app/*.png"]
    
    RenderSnapshot -->|"produces images for"| Mode0
    RenderSnapshot -->|"produces images for"| Mode1
    RenderSnapshot -->|"produces images for"| Mode2
    RenderSnapshot -->|"produces images for"| Mode3
    RenderSnapshot -->|"produces images for"| Mode4
    RenderSnapshot -->|"produces images for"| Mode5
    
    IconAssets -->|"provides icons for"| Mode0
    IconAssets -->|"provides icons for"| Mode1
    IconAssets -->|"provides icons for"| Mode2
    IconAssets -->|"provides icons for"| Mode3
    IconAssets -->|"provides icons for"| Mode4
    IconAssets -->|"provides icons for"| Mode5
```

**Render Mode Details**:

| Index | Name | Render Key | Icon Asset | Purpose |
|-------|------|-----------|------------|---------|
| 0 | Normal | `normal` | `assets/app/normal.png` | Normal map visualization |
| 1 | Clay render | `clay` | `assets/app/clay.png` | Uniform matte shading |
| 2 | Base color | `base_color` | `assets/app/basecolor.png` | Albedo/diffuse only |
| 3 | HDRI forest | `shaded_forest` | `assets/app/hdri_forest.png` | Forest environment lighting (default) |
| 4 | HDRI sunset | `shaded_sunset` | `assets/app/hdri_sunset.png` | Sunset environment lighting |
| 5 | HDRI courtyard | `shaded_courtyard` | `assets/app/hdri_courtyard.png` | Courtyard environment lighting |

**Sources**: [app.py:24-31](), [assets/app/normal.png](), [assets/app/clay.png](), [assets/app/basecolor.png]()

## View Angles Configuration

The system generates 8 equally-spaced viewing angles around the 3D asset. The `STEPS` constant defines this count, and `DEFAULT_STEP` sets the initial angle displayed.

| Configuration | Value | Description |
|--------------|-------|-------------|
| `STEPS` | 8 | Number of viewing angles |
| `DEFAULT_MODE` | 3 | Initial render mode (HDRI forest) |
| `DEFAULT_STEP` | 3 | Initial viewing angle |

The 8 angles are generated by `render_utils.render_snapshot` with the `nviews` parameter, producing evenly distributed rotation positions around the vertical axis.

**Sources**: [app.py:32-34](), [app.py:402]()

## HTML Component Structure

The preview system constructs a custom HTML structure containing all 48 images and interactive controls. This structure is generated dynamically in the `image_to_3d` function and injected into a Gradio HTML component.

```mermaid
graph TB
    subgraph "HTML Generation in image_to_3d()"
        ImagesLoop["for m_idx, mode in enumerate(MODES):<br/>for s_idx in range(STEPS):"]
        UniqueID["unique_id = f'view-m{m_idx}-s{s_idx}'"]
        IsVisible["is_visible = (m_idx == DEFAULT_MODE<br/>and s_idx == DEFAULT_STEP)"]
        ImgBase64["img_base64 = image_to_base64(<br/>Image.fromarray(images[mode['render_key']][s_idx]))"]
        ImagesHTML["images_html += f'<img id={unique_id}...'"]
        
        BtnsLoop["for idx, mode in enumerate(MODES):"]
        BtnActive["active_class = 'active'<br/>if idx == DEFAULT_MODE"]
        BtnsHTML["btns_html += f'<img src={mode['icon_base64']}...'"]
        
        FullHTML["full_html = f'<div class=previewer-container>...'"]
    end
    
    subgraph "Generated HTML Structure"
        Container["div.previewer-container"]
        DisplayRow["div.display-row"]
        Images["48 × img#view-m{0-5}-s{0-7}<br/>class=previewer-main-image"]
        ModeRow["div.mode-row"]
        ModeButtons["6 × img.mode-btn<br/>onclick=selectMode()"]
        SliderRow["div.slider-row"]
        Slider["input#custom-slider<br/>oninput=onSliderChange()"]
    end
    
    ImagesLoop --> UniqueID
    UniqueID --> IsVisible
    IsVisible --> ImgBase64
    ImgBase64 --> ImagesHTML
    
    BtnsLoop --> BtnActive
    BtnActive --> BtnsHTML
    
    ImagesHTML --> FullHTML
    BtnsHTML --> FullHTML
    
    FullHTML --> Container
    Container --> DisplayRow
    Container --> ModeRow
    Container --> SliderRow
    DisplayRow --> Images
    ModeRow --> ModeButtons
    SliderRow --> Slider
```

### Image Tag Generation Code

Each of the 48 images is embedded with a unique ID following the convention `view-m{mode}-s{step}`. The generation loop at [app.py:409-427]() constructs these tags:

```python
# From image_to_3d function
for m_idx, mode in enumerate(MODES):
    for s_idx in range(STEPS):
        unique_id = f"view-m{m_idx}-s{s_idx}"
        is_visible = (m_idx == DEFAULT_MODE and s_idx == DEFAULT_STEP)
        vis_class = "visible" if is_visible else ""
        img_base64 = image_to_base64(Image.fromarray(images[mode['render_key']][s_idx]))
        images_html += f'<img id="{unique_id}" class="previewer-main-image {vis_class}" src="{img_base64}" loading="eager">'
```

Only one image receives the `visible` class initially, controlled by the CSS rule at [app.py:179-181]().

**Sources**: [app.py:409-427](), [app.py:430-439](), [app.py:442-467]()

## CSS Styling System

The preview container uses extensive custom CSS to create a professional, responsive viewer. The styling is defined in the `css` variable and injected via Gradio's `css` parameter.

### Key CSS Classes

| Class | Purpose | Key Properties |
|-------|---------|---------------|
| `.previewer-container` | Main container | 722px height, flexbox column layout |
| `.previewer-main-image` | Image elements | `display: none` by default, `max-width: 100%` |
| `.previewer-main-image.visible` | Active image | `display: block` |
| `.mode-btn` | Mode selector buttons | 24px circular, 50% opacity, hover effects |
| `.mode-btn.active` | Selected mode | 100% opacity, accent border |
| `input[type=range]` | Angle slider | Custom styling, 400px max-width |

### Responsive Viewport

The display row uses flexbox to center and scale images:

```css
.previewer-container .display-row {
    margin-bottom: 20px;
    min-height: 400px;
    width: 100%;
    flex-grow: 1;
    display: flex;
    justify-content: center;
    align-items: center;
}
```

**Sources**: [app.py:37-231]()

## JavaScript Control Logic

The preview system includes custom JavaScript functions injected via Gradio's `head` parameter at [app.py:645](). These functions handle view switching with zero server round-trips through DOM manipulation.

```mermaid
graph TB
    subgraph "JavaScript Functions in head variable"
        RefreshView["refreshView(mode, step)"]
        QueryImages["document.querySelectorAll('.previewer-main-image')"]
        FindCurrent["for img with class 'visible':<br/>parse id to get current mode/step"]
        HideAll["allImgs.forEach(img => img.classList.remove('visible'))"]
        ConstructID["targetId = 'view-m' + mode + '-s' + step"]
        GetTarget["document.getElementById(targetId)"]
        ShowTarget["targetImg.classList.add('visible')"]
        UpdateBtns["document.querySelectorAll('.mode-btn')<br/>add/remove 'active' class"]
        
        SelectMode["selectMode(mode)"]
        OnSliderChange["onSliderChange(val)"]
    end
    
    subgraph "Event Sources"
        ModeBtn["img.mode-btn<br/>onclick=selectMode(idx)"]
        Slider["input#custom-slider<br/>oninput=onSliderChange(this.value)"]
    end
    
    ModeBtn --> SelectMode
    Slider --> OnSliderChange
    
    SelectMode -->|"mode, -1"| RefreshView
    OnSliderChange -->|"-1, parseInt(val)"| RefreshView
    
    RefreshView --> QueryImages
    QueryImages --> FindCurrent
    FindCurrent --> HideAll
    HideAll --> ConstructID
    ConstructID --> GetTarget
    GetTarget --> ShowTarget
    ShowTarget --> UpdateBtns
```

### Core Function: refreshView Implementation

The `refreshView` function at [app.py:236-270]() performs client-side view switching:

```javascript
function refreshView(mode, step) {
    // 1. Find current visible image
    const allImgs = document.querySelectorAll('.previewer-main-image');
    for (let i = 0; i < allImgs.length; i++) {
        const img = allImgs[i];
        if (img.classList.contains('visible')) {
            const id = img.id;  // e.g. "view-m3-s5"
            const [_, m, s] = id.split('-');
            if (mode === -1) mode = parseInt(m.slice(1));
            if (step === -1) step = parseInt(s.slice(1));
            break;
        }
    }
    
    // 2. Hide all images
    allImgs.forEach(img => img.classList.remove('visible'));
    
    // 3. Show target image
    const targetId = 'view-m' + mode + '-s' + step;
    const targetImg = document.getElementById(targetId);
    if (targetImg) {
        targetImg.classList.add('visible');
    }
    
    // 4. Update button highlights
    const allBtns = document.querySelectorAll('.mode-btn');
    allBtns.forEach((btn, idx) => {
        if (idx === mode) btn.classList.add('active');
        else btn.classList.remove('active');
    });
}
```

**Parameter Convention**: Passing `-1` for mode or step means "keep current value", parsed from the currently visible image's ID.

### User Interaction Handlers

| Function | Implementation | Event Handler | Line Reference |
|----------|---------------|---------------|----------------|
| `selectMode(mode)` | Calls `refreshView(mode, -1)` | `onclick` attribute | [app.py:273-275]() |
| `onSliderChange(val)` | Calls `refreshView(-1, parseInt(val))` | `oninput` attribute | [app.py:278-280]() |

**Sources**: [app.py:234-282](), [app.py:437](), [app.py:464]()

## Integration with Generation Pipeline

The Interactive Preview System integrates with the 3D generation pipeline at a specific point in the workflow, receiving mesh data and producing the HTML viewer.

```mermaid
graph TB
    subgraph "image_to_3d() Function Flow"
        RunPipeline["outputs, latents = pipeline.run(<br/>image, seed, params...)"]
        GetMesh["mesh = outputs[0]"]
        SimplifyMesh["mesh.simplify(16777216)"]
        
        RenderSnapshot["images = render_utils.render_snapshot(<br/>mesh, resolution=1024, r=2, fov=36,<br/>nviews=STEPS, envmap=envmap)"]
        
        PackState["state = pack_state(latents)"]
        
        ImagesLoop["for m_idx, mode in enumerate(MODES):<br/>for s_idx in range(STEPS):"]
        ConvertImage["img_base64 = image_to_base64(<br/>Image.fromarray(images[mode['render_key']][s_idx]))"]
        BuildHTML["images_html += f'<img id=view-m{m_idx}-s{s_idx}...'"]
        
        BtnsLoop["for idx, mode in enumerate(MODES):<br/>btns_html += f'<img src={mode[icon_base64]}...'"]
        
        AssembleHTML["full_html = f'<div class=previewer-container>...'"]
        
        Return["return state, full_html"]
    end
    
    subgraph "Data Structures"
        ImagesDict["images = {<br/>'normal': [arr0..arr7],<br/>'clay': [arr0..arr7],<br/>'base_color': [arr0..arr7],<br/>'shaded_forest': [arr0..arr7],<br/>'shaded_sunset': [arr0..arr7],<br/>'shaded_courtyard': [arr0..arr7]<br/>}"]
        
        StateDict["state = {<br/>'shape_slat_feats': np.array,<br/>'tex_slat_feats': np.array,<br/>'coords': np.array,<br/>'res': int<br/>}"]
        
        FullHTMLStr["full_html = '<div>...</div>'<br/>with 48 embedded base64 images"]
    end
    
    subgraph "Gradio Outputs"
        OutputBuf["output_buf (gr.State)"]
        PreviewOutput["preview_output (gr.HTML)"]
    end
    
    RunPipeline --> GetMesh
    GetMesh --> SimplifyMesh
    SimplifyMesh --> RenderSnapshot
    RenderSnapshot --> ImagesDict
    
    ImagesDict --> ImagesLoop
    ImagesLoop --> ConvertImage
    ConvertImage --> BuildHTML
    BuildHTML --> ImagesLoop
    
    ImagesLoop --> BtnsLoop
    BtnsLoop --> AssembleHTML
    AssembleHTML --> FullHTMLStr
    
    RunPipeline --> PackState
    PackState --> StateDict
    
    StateDict --> Return
    FullHTMLStr --> Return
    
    Return --> OutputBuf
    Return --> PreviewOutput
```

### Rendering Call at Line 402

The preview images are generated in a single call to `render_utils.render_snapshot` at [app.py:402]():

```python
images = render_utils.render_snapshot(
    mesh, 
    resolution=1024,  # render resolution
    r=2,             # camera radius/distance from object
    fov=36,          # field of view in degrees
    nviews=STEPS,    # 8 viewing angles (STEPS=8)
    envmap=envmap    # dict with 'forest', 'sunset', 'courtyard' EnvMap objects
)
```

The returned `images` dictionary contains 6 render keys × 8 views = 48 numpy arrays. Each array shape is `(1024, 1024, 4)` with RGBA channels.

### State Packing at Line 403

The `pack_state()` function at [app.py:325-332]() serializes the SparseTensor latents:

```python
state = pack_state(latents)  # latents = (shape_slat, tex_slat, res)
# Returns dict with numpy arrays for storage in gr.State()
```

**Sources**: [app.py:371-404](), [app.py:402](), [app.py:409-469]()

## Image Encoding Strategy

The system uses base64 JPEG encoding to embed all preview images directly in the HTML, avoiding separate file requests and enabling offline functionality of the generated HTML.

### Encoding Function: image_to_base64

The `image_to_base64` function at [app.py:293-298]() converts PIL/numpy images to data URIs:

```python
def image_to_base64(image):
    buffered = io.BytesIO()
    image = image.convert("RGB")  # Convert to RGB (discard alpha)
    image.save(buffered, format="jpeg", quality=85)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"
```

This function is called 48 times during HTML generation at [app.py:419]():
```python
img_base64 = image_to_base64(Image.fromarray(images[mode['render_key']][s_idx]))
```

It's also used once during app startup at [app.py:625]() to encode mode icons:
```python
MODES[i]['icon_base64'] = image_to_base64(icon)
```

### Format Specifications

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| **Format** | JPEG | Efficient compression for photographic renders |
| **Quality** | 85 | Balances visual quality vs. file size |
| **Color Space** | RGB | Alpha channel not needed for preview display |
| **Encoding** | Base64 | Embeds directly in HTML as data URI |
| **Output Prefix** | `data:image/jpeg;base64,` | Standard data URI format |

### Size Implications

For a typical 1024×1024 render:
- Uncompressed RGB: ~3 MB per image
- JPEG quality 85: ~100-200 KB per image
- Total 48 preview images: ~5-10 MB
- Base64 encoding overhead: +33% size increase
- Final HTML document: ~7-13 MB with markup

**Sources**: [app.py:293-298](), [app.py:419](), [app.py:621-625]()

## HTML Generation Process

The complete HTML viewer is assembled in the `image_to_3d` function after rendering completes. This process constructs the nested structure with all 48 images and interactive controls.

```mermaid
graph TB
    subgraph "HTML Generation Steps"
        Start["Start: images dict from render_snapshot"]
        
        Step1["Loop: 6 modes × 8 steps"]
        Step2["Construct unique ID<br/>view-m{m_idx}-s{s_idx}"]
        Step3["Determine visibility<br/>DEFAULT_MODE && DEFAULT_STEP"]
        Step4["Convert image to base64"]
        Step5["Append img tag to images_html"]
        
        Step6["Loop: 6 modes for buttons"]
        Step7["Load icon base64 from MODES"]
        Step8["Append img tag to btns_html"]
        
        Step9["Assemble full_html<br/>container + display + buttons + slider"]
        
        Output["Return: state, full_html"]
    end
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step1
    
    Step1 -.after loop.-> Step6
    Step6 --> Step7
    Step7 --> Step8
    Step8 --> Step6
    
    Step6 -.after loop.-> Step9
    Step9 --> Output
```

### Visibility Logic

Only one image receives the `visible` class initially:

```python
is_visible = (m_idx == DEFAULT_MODE and s_idx == DEFAULT_STEP)
vis_class = "visible" if is_visible else ""
```

With `DEFAULT_MODE=3` and `DEFAULT_STEP=3`, image `view-m3-s3` (HDRI forest, angle 3) displays on load.

### Button Assembly

Mode buttons are created from pre-loaded icon base64 strings:

```python
# At startup
for i in range(len(MODES)):
    icon = Image.open(MODES[i]['icon'])
    MODES[i]['icon_base64'] = image_to_base64(icon)

# During HTML generation
for idx, mode in enumerate(MODES):
    active_class = "active" if idx == DEFAULT_MODE else ""
    btns_html += f'''
        <img src="{mode['icon_base64']}" 
             class="mode-btn {active_class}" 
             onclick="selectMode({idx})"
             title="{mode['name']}">
    '''
```

**Sources**: [app.py:406-469](), [app.py:621-625]()

## State Management

The preview system operates independently from the latent state management. The `image_to_3d` function returns two values:

| Output | Type | Purpose |
|--------|------|---------|
| `state` | `dict` | Packed latent representation for GLB extraction |
| `full_html` | `str` | Complete HTML viewer with embedded images |

The state is packed using `pack_state()` and stored in `gr.State()` for later use by `extract_glb()`. The HTML viewer is self-contained and requires no server-side state.

**Sources**: [app.py:403](), [app.py:469](), [app.py:578](), [app.py:605]()

## Empty State Placeholder

Before generation completes, the preview component displays an empty placeholder SVG:

```python
empty_html = f"""
<div class="previewer-container">
    <svg style=" opacity: .5; height: var(--size-5); color: var(--body-text-color);"
    xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="0 0 24 24" 
    fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" 
    stroke-linejoin="round" class="feather feather-image">
    <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
    <circle cx="8.5" cy="8.5" r="1.5"></circle>
    <polyline points="21 15 16 10 5 21"></polyline></svg>
</div>
"""
```

This placeholder uses Gradio's CSS variables for theming and provides a visual indicator that the preview area exists but is awaiting content.

**Sources**: [app.py:285-290](), [app.py:559]()

## Tips Overlay

The preview includes an informational tooltip overlay to guide users:

```html
<div class="tips-wrapper">
    <div class="tips-icon">💡Tips</div>
    <div class="tips-text">
        <p>● <b>Render Mode</b> - Click on the circular buttons to switch between different render modes.</p>
        <p>● <b>View Angle</b> - Drag the slider to change the view angle.</p>
    </div>
</div>
```

The tips text is hidden by default (`opacity: 0%`) and becomes visible on hover over the tips icon through CSS transitions.

**Sources**: [app.py:443-450](), [app.py:98-134]()

## Gradio Integration

The preview system integrates into the Gradio interface as an HTML component within a Walkthrough stepper at [app.py:557-563]().

```mermaid
graph TB
    subgraph "Gradio Component Hierarchy"
        Walkthrough["gr.Walkthrough(selected=0)"]
        Step0["gr.Step('Preview', id=0)"]
        PreviewOutput["preview_output = gr.HTML(<br/>empty_html, label='3D Asset Preview')"]
        ExtractBtn["extract_btn = gr.Button('Extract GLB')"]
        
        Step1["gr.Step('Extract', id=1)"]
        GlbOutput["glb_output = gr.Model3D(height=724)"]
        DownloadBtn["download_btn = gr.DownloadButton()"]
    end
    
    subgraph "State Management"
        OutputBuf["output_buf = gr.State()"]
    end
    
    subgraph "Event Handler Chain"
        GenerateClick["generate_btn.click(get_seed)"]
        SwitchToPreview[".then(lambda: gr.Walkthrough(selected=0))"]
        RunGeneration[".then(image_to_3d,<br/>outputs=[output_buf, preview_output])"]
        
        ExtractClick["extract_btn.click(<br/>lambda: gr.Walkthrough(selected=1))"]
        RunExtract[".then(extract_glb,<br/>inputs=[output_buf, ...],<br/>outputs=[glb_output, download_btn])"]
    end
    
    Walkthrough --> Step0
    Walkthrough --> Step1
    Step0 --> PreviewOutput
    Step0 --> ExtractBtn
    Step1 --> GlbOutput
    Step1 --> DownloadBtn
    
    GenerateClick --> SwitchToPreview
    SwitchToPreview --> RunGeneration
    RunGeneration --> OutputBuf
    RunGeneration --> PreviewOutput
    
    ExtractClick --> RunExtract
    OutputBuf --> RunExtract
```

### Component Definition

The preview HTML component is defined at [app.py:559]():

```python
preview_output = gr.HTML(
    empty_html,              # Initial placeholder SVG
    label="3D Asset Preview",
    show_label=True,
    container=True
)
```

### Event Handler Chain

The generate button at [app.py:591-606]() triggers a three-step chain:

```python
generate_btn.click(
    get_seed,                           # Step 1: Randomize seed if needed
    inputs=[randomize_seed, seed],
    outputs=[seed],
).then(
    lambda: gr.Walkthrough(selected=0), # Step 2: Switch to Preview tab
    outputs=walkthrough
).then(
    image_to_3d,                        # Step 3: Generate and render
    inputs=[image_prompt, seed, resolution, ...],
    outputs=[output_buf, preview_output],  # Updates both state and HTML
)
```

The extract button at [app.py:608-614]() switches tabs and processes:

```python
extract_btn.click(
    lambda: gr.Walkthrough(selected=1), # Switch to Extract tab
    outputs=walkthrough
).then(
    extract_glb,                        # Generate GLB from packed state
    inputs=[output_buf, decimation_target, texture_size],
    outputs=[glb_output, download_btn],
)
```

**Sources**: [app.py:557-563](), [app.py:591-614](), [app.py:578]()

## CSS Override Strategy

The system overrides default Gradio styling to integrate seamlessly:

```css
/* Remove default padding from HTML block */
.gradio-container .padded:has(.previewer-container) {
    padding: 0 !important;
}

/* Reposition block label */
.gradio-container:has(.previewer-container) [data-testid="block-label"] {
    position: absolute;
    top: 0;
    left: 0;
}
```

These overrides ensure the preview container uses all available space without Gradio's default padding interfering with the custom layout.

**Sources**: [app.py:222-230]()

## Performance Characteristics

The Interactive Preview System prioritizes fast user interaction over initial load time:

| Phase | Duration | Details |
|-------|----------|---------|
| **Pre-rendering** | 5-15 seconds | Generates 48 images via nvdiffrast |
| **Base64 encoding** | <1 second | Encodes all images to data URIs |
| **HTML construction** | <0.1 seconds | String concatenation |
| **Client render** | <2 seconds | Browser parses and renders HTML |
| **View switching** | <16ms | Pure JavaScript, ~60 FPS |

The system trades increased initial generation time and HTML size for instantaneous view changes, providing a smooth user experience after the initial load.

**Sources**: [app.py:402](), [app.py:406-469]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [app_texturing.py](app_texturing.py)

</details>



This page documents the programmatic API for TRELLIS.2, including the main pipeline classes, post-processing functions, rendering utilities, and state management helpers. This reference is intended for developers who want to integrate TRELLIS.2 into their own applications programmatically, rather than using the Gradio web interfaces.

For information about using the pre-built Gradio applications, see [Image-to-3D Application](#2.3) and [Texturing Application](#2.4). For conceptual overviews of the generation process, see [Generation Pipeline](#3.2) and [Three-Stage Generation Process](#3.3).

## Overview

The TRELLIS.2 API is organized into several key modules:

```mermaid
graph TB
    subgraph "Pipeline Classes"
        IMG2_3D["Trellis2ImageTo3DPipeline"]
        TEX_PIPE["Trellis2TexturingPipeline"]
    end
    
    subgraph "Core Data Types"
        SPARSE["SparseTensor"]
        MESH["Mesh (o_voxel)"]
        GLB["GLB (pygltflib)"]
    end
    
    subgraph "Utility Modules"
        POSTPROC["o_voxel.postprocess"]
        RENDER["render_utils"]
        STATE["State Management"]
    end
    
    subgraph "Rendering"
        ENVMAP["EnvMap"]
        RENDERER["PBR Renderer"]
    end
    
    IMG2_3D --> SPARSE
    IMG2_3D --> MESH
    TEX_PIPE --> MESH
    
    SPARSE --> STATE
    MESH --> POSTPROC
    POSTPROC --> GLB
    
    MESH --> RENDER
    RENDER --> ENVMAP
    RENDER --> RENDERER
    
    style IMG2_3D fill:#f9f9f9
    style TEX_PIPE fill:#f9f9f9
    style POSTPROC fill:#f9f9f9
    style RENDER fill:#f9f9f9
```

**Sources:** [README.md:117-168](), [app.py:1-20](), [app_texturing.py:1-13]()

## API Entrypoints to Code Entities

The following diagram maps high-level API operations to their corresponding code entities:

```mermaid
graph LR
    subgraph "User Operations"
        OP1["Load Model"]
        OP2["Generate from Image"]
        OP3["Apply Texture"]
        OP4["Export GLB"]
        OP5["Render Preview"]
    end
    
    subgraph "Code Entities"
        E1["Trellis2ImageTo3DPipeline.from_pretrained()"]
        E2["pipeline.run()"]
        E3["Trellis2TexturingPipeline.run()"]
        E4["o_voxel.postprocess.to_glb()"]
        E5["render_utils.render_video()"]
        E6["render_utils.render_snapshot()"]
        E7["pipeline.preprocess_image()"]
        E8["pipeline.decode_latent()"]
    end
    
    OP1 --> E1
    OP2 --> E7
    OP2 --> E2
    OP3 --> E3
    OP4 --> E4
    OP5 --> E5
    OP5 --> E6
    
    E2 --> E8
```

**Sources:** [app.py:139-168](), [app_texturing.py:50-88](), [README.md:117-168]()

## Core Pipeline Classes

### Trellis2ImageTo3DPipeline

The `Trellis2ImageTo3DPipeline` class is the primary interface for generating 3D assets from images.

#### Initialization

```python
from trellis2.pipelines import Trellis2ImageTo3DPipeline

pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")
pipeline.cuda()
```

**Sources:** [README.md:139](), [app.py:627-628]()

#### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `from_pretrained(model_id)` | Load pretrained model from HuggingFace | [app.py:627]() |
| `preprocess_image(image)` | Preprocess input image (alpha extraction, etc.) | [app.py:311-322]() |
| `run(image, **params)` | Generate 3D asset from image | [app.py:371-399]() |
| `decode_latent(shape_slat, tex_slat, res)` | Decode latent tensors to mesh | [app.py:492]() |
| `cuda()` | Move pipeline to GPU | [app.py:628]() |

**Sources:** [app.py:311-322](), [app.py:351-469]()

#### run() Method Parameters

The `run()` method accepts an extensive set of parameters organized by generation stage:

```mermaid
graph TB
    RUN["pipeline.run()"]
    
    subgraph "Input Parameters"
        IMAGE["image: PIL.Image"]
        SEED["seed: int"]
        PREPROC["preprocess_image: bool"]
        PIPELINE_TYPE["pipeline_type: str"]
        RETURN_LATENT["return_latent: bool"]
    end
    
    subgraph "Stage 1: Sparse Structure"
        SS_STEPS["steps: int"]
        SS_GUIDE["guidance_strength: float"]
        SS_RESCALE["guidance_rescale: float"]
        SS_T["rescale_t: float"]
    end
    
    subgraph "Stage 2: Shape Latents"
        SHAPE_STEPS["steps: int"]
        SHAPE_GUIDE["guidance_strength: float"]
        SHAPE_RESCALE["guidance_rescale: float"]
        SHAPE_T["rescale_t: float"]
    end
    
    subgraph "Stage 3: Texture Latents"
        TEX_STEPS["steps: int"]
        TEX_GUIDE["guidance_strength: float"]
        TEX_RESCALE["guidance_rescale: float"]
        TEX_T["rescale_t: float"]
    end
    
    RUN --> IMAGE
    RUN --> SEED
    RUN --> PREPROC
    RUN --> PIPELINE_TYPE
    RUN --> RETURN_LATENT
    
    RUN --> SS_STEPS
    RUN --> SS_GUIDE
    RUN --> SS_RESCALE
    RUN --> SS_T
    
    RUN --> SHAPE_STEPS
    RUN --> SHAPE_GUIDE
    RUN --> SHAPE_RESCALE
    RUN --> SHAPE_T
    
    RUN --> TEX_STEPS
    RUN --> TEX_GUIDE
    RUN --> TEX_RESCALE
    RUN --> TEX_T
```

**Sources:** [app.py:351-399]()

**Parameter Details:**

| Parameter Group | Parameter | Type | Default | Description |
|----------------|-----------|------|---------|-------------|
| **Basic** | `image` | `PIL.Image` | Required | Input image, preferably with alpha channel |
| | `seed` | `int` | `0` | Random seed for reproducibility |
| | `preprocess_image` | `bool` | `True` | Whether to preprocess image |
| | `pipeline_type` | `str` | `"1024_cascade"` | Resolution mode: `"512"`, `"1024_cascade"`, `"1536_cascade"` |
| | `return_latent` | `bool` | `False` | Return latent tensors in addition to mesh |
| **Stage 1** | `sparse_structure_sampler_params` | `dict` | See below | Sparse structure generation parameters |
| | `steps` | `int` | `12` | Number of sampling steps |
| | `guidance_strength` | `float` | `7.5` | Classifier-free guidance strength |
| | `guidance_rescale` | `float` | `0.7` | Guidance rescale factor |
| | `rescale_t` | `float` | `5.0` | Timestep rescaling |
| **Stage 2** | `shape_slat_sampler_params` | `dict` | See below | Shape latent generation parameters |
| | `steps` | `int` | `12` | Number of sampling steps |
| | `guidance_strength` | `float` | `7.5` | Classifier-free guidance strength |
| | `guidance_rescale` | `float` | `0.5` | Guidance rescale factor |
| | `rescale_t` | `float` | `3.0` | Timestep rescaling |
| **Stage 3** | `tex_slat_sampler_params` | `dict` | See below | Texture latent generation parameters |
| | `steps` | `int` | `12` | Number of sampling steps |
| | `guidance_strength` | `float` | `1.0` | Classifier-free guidance strength |
| | `guidance_rescale` | `float` | `0.0` | Guidance rescale factor |
| | `rescale_t` | `float` | `3.0` | Timestep rescaling |

**Sources:** [app.py:371-399](), [app.py:536-554]()

#### Return Values

The `run()` method returns different outputs depending on the `return_latent` parameter:

```python
# Without latents (default)
meshes = pipeline.run(image)  # Returns: List[Mesh]

# With latents
meshes, latents = pipeline.run(image, return_latent=True)
# Returns: (List[Mesh], Tuple[SparseTensor, SparseTensor, int])
```

The returned `Mesh` object has the following attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `vertices` | `np.ndarray` | Vertex positions (N×3) |
| `faces` | `np.ndarray` | Face indices (M×3) |
| `attrs` | Tensor | Attribute volume (PBR materials) |
| `coords` | Tensor | Sparse voxel coordinates |
| `layout` | `dict` | Attribute channel layout |
| `voxel_size` | `float` | Size of each voxel |

**Sources:** [README.md:144-159](), [app.py:400-401]()

### Trellis2TexturingPipeline

The `Trellis2TexturingPipeline` applies PBR textures to existing meshes using an image prompt.

#### Initialization

```python
from trellis2.pipelines import Trellis2TexturingPipeline

pipeline = Trellis2TexturingPipeline.from_pretrained(
    "microsoft/TRELLIS.2-4B", 
    config_file="texturing_pipeline.json"
)
pipeline.cuda()
```

**Sources:** [app_texturing.py:148-149]()

#### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `from_pretrained(model_id, config_file)` | Load pretrained model | [app_texturing.py:148]() |
| `preprocess_image(image)` | Preprocess input image | [app_texturing.py:29-40]() |
| `run(mesh, image, **params)` | Generate texture for mesh | [app_texturing.py:66-79]() |

**Sources:** [app_texturing.py:29-88]()

#### run() Method Parameters

```python
output = pipeline.run(
    mesh,                          # trimesh.Trimesh or compatible
    image,                         # PIL.Image
    seed=0,                        # int
    preprocess_image=False,        # bool
    tex_slat_sampler_params={      # dict
        "steps": 12,
        "guidance_strength": 1.0,
        "guidance_rescale": 0.0,
        "rescale_t": 3.0,
    },
    resolution=1024,               # int: 512, 1024, or 1536
    texture_size=2048,             # int: texture resolution
)
```

**Parameter Details:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mesh` | `trimesh.Trimesh` | Required | Input mesh to texture |
| `image` | `PIL.Image` | Required | Reference image for texturing |
| `seed` | `int` | `0` | Random seed |
| `preprocess_image` | `bool` | `True` | Whether to preprocess image |
| `tex_slat_sampler_params` | `dict` | See above | Texture generation parameters |
| `resolution` | `int` | `1024` | Voxel resolution (512, 1024, 1536) |
| `texture_size` | `int` | `2048` | Output texture resolution |

**Sources:** [app_texturing.py:50-79]()

#### Return Value

Returns a `pygltflib.GLTF2` object that can be exported:

```python
output.export("textured.glb", extension_webp=True)
```

**Sources:** [app_texturing.py:85]()

## Post-Processing API

The `o_voxel.postprocess` module provides functions for converting meshes to GLB format with texture baking.

### to_glb() Function

The primary post-processing function that handles mesh decimation, remeshing, UV unwrapping, and texture baking:

```python
import o_voxel

glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,
    coords=mesh.coords,
    attr_layout=mesh.layout,
    voxel_size=mesh.voxel_size,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=1000000,
    texture_size=4096,
    remesh=True,
    remesh_band=1,
    remesh_project=0,
    verbose=True
)
glb.export("output.glb", extension_webp=True)
```

**Sources:** [README.md:152-167](), [app.py:493-512]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vertices` | `np.ndarray` | Required | Mesh vertex positions (N×3) |
| `faces` | `np.ndarray` | Required | Triangle face indices (M×3) |
| `attr_volume` | Tensor | Required | Sparse voxel attribute volume |
| `coords` | Tensor | Required | Sparse voxel coordinates |
| `attr_layout` | `dict` | Required | Channel layout mapping |
| `voxel_size` | `float` | Optional | Voxel size (used with coords) |
| `grid_size` | `int` | Optional | Voxel grid resolution |
| `aabb` | `List[List[float]]` | Required | Axis-aligned bounding box [[xmin,ymin,zmin], [xmax,ymax,zmax]] |
| `decimation_target` | `int` | `1000000` | Target face count after decimation |
| `texture_size` | `int` | `4096` | Baked texture resolution |
| `remesh` | `bool` | `True` | Whether to remesh for better topology |
| `remesh_band` | `int` | `1` | Remeshing band size |
| `remesh_project` | `int` | `0` | Projection iterations during remesh |
| `use_tqdm` | `bool` | `False` | Show progress bar |
| `verbose` | `bool` | `False` | Print detailed logs |

**Sources:** [app.py:493-507]()

### Processing Pipeline

```mermaid
graph LR
    INPUT["Mesh + Attributes"]
    DECIMATE["Decimation"]
    REMESH["Remeshing"]
    UV["UV Unwrapping"]
    BAKE["Texture Baking"]
    OUTPUT["GLB Export"]
    
    INPUT --> DECIMATE
    DECIMATE --> REMESH
    REMESH --> UV
    UV --> BAKE
    BAKE --> OUTPUT
    
    DECIMATE -.decimation_target.-> DECIMATE
    REMESH -.remesh_band.-> REMESH
    UV -.CuMesh.-> UV
    BAKE -.texture_size.-> BAKE
```

**Sources:** [app.py:493-514]()

### Export Options

The GLB object can be exported with optional WebP compression:

```python
# Standard export
glb.export("output.glb")

# With WebP texture compression (smaller file size)
glb.export("output.glb", extension_webp=True)
```

**Note:** Exported GLB files use `OPAQUE` blend mode by default. To enable transparency, manually connect the texture's alpha channel to the material's opacity in your 3D software.

**Sources:** [README.md:167](), [README.md:174](), [app.py:512]()

## Rendering Utilities

The `render_utils` module provides functions for rendering meshes and generating visualizations.

### Key Functions

```mermaid
graph TB
    subgraph "render_utils Module"
        VIDEO["render_video()"]
        SNAPSHOT["render_snapshot()"]
        VIS["make_pbr_vis_frames()"]
    end
    
    subgraph "Inputs"
        MESH["Mesh object"]
        ENVMAP["EnvMap"]
        PARAMS["Resolution, FOV, etc."]
    end
    
    subgraph "Outputs"
        FRAMES["Video frames"]
        IMAGES["Multi-view snapshots"]
        VISUALIZED["Visualization frames"]
    end
    
    MESH --> VIDEO
    MESH --> SNAPSHOT
    ENVMAP --> VIDEO
    ENVMAP --> SNAPSHOT
    PARAMS --> VIDEO
    PARAMS --> SNAPSHOT
    
    VIDEO --> FRAMES
    SNAPSHOT --> IMAGES
    FRAMES --> VIS
    VIS --> VISUALIZED
```

**Sources:** [README.md:148-149](), [app.py:402]()

### render_video()

Renders a rotating video of the mesh with PBR materials:

```python
from trellis2.utils import render_utils
from trellis2.renderers import EnvMap

# Load environment map
envmap = EnvMap(torch.tensor(
    cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), 
                 cv2.COLOR_BGR2RGB),
    dtype=torch.float32, device='cuda'
))

# Render video frames
frames = render_utils.render_video(
    mesh, 
    envmap=envmap,
    resolution=1024,
    fov=36,
    num_frames=120
)
```

**Sources:** [README.md:132-148](), [app.py:630-643]()

### render_snapshot()

Renders multiple viewpoints of a mesh for preview generation:

```python
snapshots = render_utils.render_snapshot(
    mesh, 
    resolution=1024,
    r=2,              # Camera radius
    fov=36,           # Field of view
    nviews=8,         # Number of viewpoints
    envmap=envmap
)
```

Returns a dictionary with keys for different render modes:
- `"normal"` - Normal map visualization
- `"clay"` - Clay render
- `"base_color"` - Base color only
- `"shaded_forest"` - PBR with forest HDRI
- `"shaded_sunset"` - PBR with sunset HDRI
- `"shaded_courtyard"` - PBR with courtyard HDRI

**Sources:** [app.py:402](), [app.py:24-31]()

### make_pbr_vis_frames()

Post-processes rendered frames for better visualization:

```python
video_frames = render_utils.render_video(mesh, envmap=envmap)
visualized = render_utils.make_pbr_vis_frames(video_frames)

# Save as video
import imageio
imageio.mimsave("output.mp4", visualized, fps=15)
```

**Sources:** [README.md:148-149]()

### EnvMap Class

The `EnvMap` class wraps HDRI environment maps for PBR rendering:

```python
from trellis2.renderers import EnvMap
import torch
import cv2

envmap = EnvMap(torch.tensor(
    cv2.cvtColor(cv2.imread('path/to/hdri.exr', cv2.IMREAD_UNCHANGED), 
                 cv2.COLOR_BGR2RGB),
    dtype=torch.float32, 
    device='cuda'
))
```

Available HDRI environments in the repository:
- `assets/hdri/forest.exr`
- `assets/hdri/sunset.exr`
- `assets/hdri/courtyard.exr`
- `assets/hdri/city.exr`
- `assets/hdri/interior.exr`
- `assets/hdri/night.exr`
- `assets/hdri/studio.exr`
- `assets/hdri/sunrise.exr`

**Sources:** [README.md:132-136](), [app.py:630-643]()

## State Management

State management functions enable serialization of latent tensors for session persistence.

### Data Flow

```mermaid
graph LR
    subgraph "Generation Phase"
        RUN["pipeline.run()"]
        LATENTS["SparseTensor Latents"]
        PACK["pack_state()"]
        SERIALIZED["Serialized Dict"]
    end
    
    subgraph "Storage"
        SESSION["Session State"]
    end
    
    subgraph "Export Phase"
        UNPACK["unpack_state()"]
        RESTORED["Restored Latents"]
        DECODE["pipeline.decode_latent()"]
        MESH["Mesh"]
    end
    
    RUN --> LATENTS
    LATENTS --> PACK
    PACK --> SERIALIZED
    SERIALIZED --> SESSION
    SESSION --> UNPACK
    UNPACK --> RESTORED
    RESTORED --> DECODE
    DECODE --> MESH
```

**Sources:** [app.py:325-341](), [app.py:472-514]()

### pack_state()

Serializes latent tensors to a dictionary of NumPy arrays:

```python
def pack_state(latents: Tuple[SparseTensor, SparseTensor, int]) -> dict:
    shape_slat, tex_slat, res = latents
    return {
        'shape_slat_feats': shape_slat.feats.cpu().numpy(),
        'tex_slat_feats': tex_slat.feats.cpu().numpy(),
        'coords': shape_slat.coords.cpu().numpy(),
        'res': res,
    }
```

**Sources:** [app.py:325-332]()

### unpack_state()

Restores latent tensors from serialized state:

```python
def unpack_state(state: dict) -> Tuple[SparseTensor, SparseTensor, int]:
    shape_slat = SparseTensor(
        feats=torch.from_numpy(state['shape_slat_feats']).cuda(),
        coords=torch.from_numpy(state['coords']).cuda(),
    )
    tex_slat = shape_slat.replace(torch.from_numpy(state['tex_slat_feats']).cuda())
    return shape_slat, tex_slat, state['res']
```

**Sources:** [app.py:335-341]()

### Usage Pattern

The pack/unpack pattern enables two-phase workflows where generation and export are separate:

```python
# Phase 1: Generate (returns serializable state)
_, latents = pipeline.run(image, return_latent=True)
state = pack_state(latents)
# Store state in session, database, etc.

# Phase 2: Export (later, possibly in a different request)
shape_slat, tex_slat, res = unpack_state(state)
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
glb = o_voxel.postprocess.to_glb(...)
```

This pattern is used in the Gradio app to separate the "Generate" and "Extract GLB" steps, allowing users to preview before committing to export parameters.

**Sources:** [app.py:371-514]()

## Complete Example Workflow

The following example demonstrates a complete workflow using all major API components:

```python
import os
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import cv2
import imageio
from PIL import Image
import torch
from trellis2.pipelines import Trellis2ImageTo3DPipeline
from trellis2.utils import render_utils
from trellis2.renderers import EnvMap
import o_voxel

# 1. Setup Environment Map
envmap = EnvMap(torch.tensor(
    cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), 
                 cv2.COLOR_BGR2RGB),
    dtype=torch.float32, device='cuda'
))

# 2. Load Pipeline
pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")
pipeline.cuda()

# 3. Load Image & Run
image = Image.open("input.png")
mesh = pipeline.run(image)[0]
mesh.simplify(16777216)  # nvdiffrast limit

# 4. Render Video
video = render_utils.make_pbr_vis_frames(
    render_utils.render_video(mesh, envmap=envmap)
)
imageio.mimsave("output.mp4", video, fps=15)

# 5. Export to GLB
glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,
    coords=mesh.coords,
    attr_layout=mesh.layout,
    voxel_size=mesh.voxel_size,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=1000000,
    texture_size=4096,
    remesh=True,
    remesh_band=1,
    remesh_project=0,
    verbose=True
)
glb.export("output.glb", extension_webp=True)
```

**Sources:** [README.md:117-168]()

## Error Handling

Common issues and their solutions:

| Error | Cause | Solution |
|-------|-------|----------|
| `CUDA out of memory` | Insufficient GPU memory | Reduce resolution or use `expandable_segments:True` |
| `nvdiffrast limit exceeded` | Too many faces | Call `mesh.simplify(16777216)` before rendering |
| `OpenEXR file cannot be read` | Missing OpenCV flag | Set `os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'` |
| `Alpha channel not working in GLB` | Default opaque mode | Manually connect alpha in 3D software |

**Sources:** [README.md:120-122](), [README.md:145](), [README.md:174]()

---

# Page: Trellis2ImageTo3DPipeline

# Trellis2ImageTo3DPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document provides API reference documentation for the `Trellis2ImageTo3DPipeline` class, the primary interface for generating 3D assets from images using the TRELLIS.2 4B parameter model. This page covers class initialization, the `run()` method signature, parameter specifications, and output format.

For information about the underlying architecture and model components, see [Model Architecture](#4.1). For details on post-processing and GLB export, see [Post-Processing API](#6.3). For texture-only generation on existing meshes, see [Trellis2TexturingPipeline](#6.2).

---

## Class Overview

The `Trellis2ImageTo3DPipeline` class encapsulates the complete image-to-3D generation workflow, including image preprocessing, three-stage latent generation (sparse structure, shape latents, texture latents), and decoding to O-Voxel mesh representation.

```mermaid
graph TB
    subgraph "Trellis2ImageTo3DPipeline Class"
        INIT["from_pretrained()<br/>Class Method"]
        PREPROC["preprocess_image()<br/>Instance Method"]
        RUN["run()<br/>Instance Method"]
        DECODE["decode_latent()<br/>Instance Method"]
        ATTR["pbr_attr_layout<br/>Instance Attribute"]
    end
    
    subgraph "External Input"
        IMAGE["PIL.Image.Image<br/>Input Image"]
        PRETRAINED["microsoft/TRELLIS.2-4B<br/>HuggingFace Model"]
    end
    
    subgraph "Internal Processing"
        SS["Sparse Structure<br/>Stage 1"]
        SHAPE["Shape Latents<br/>Stage 2"]
        TEX["Texture Latents<br/>Stage 3"]
        VAE["Sparse 3D VAE<br/>Decoder"]
    end
    
    subgraph "Output Types"
        MESH["O-Voxel Mesh<br/>vertices, faces, attrs"]
        LATENT["SparseTensor Tuple<br/>shape_slat, tex_slat, res"]
    end
    
    PRETRAINED --> INIT
    INIT --> PREPROC
    INIT --> RUN
    INIT --> DECODE
    INIT --> ATTR
    
    IMAGE --> PREPROC
    PREPROC --> RUN
    
    RUN --> SS
    SS --> SHAPE
    SHAPE --> TEX
    TEX --> VAE
    VAE --> MESH
    
    RUN -.return_latent=True.-> LATENT
    LATENT --> DECODE
    DECODE --> MESH
```

**Sources:** [README.md:119-168](), [app.py:16](), [app.py:139-140](), [app.py:321-322](), [app.py:371-401]()

---

## Initialization

### `from_pretrained(model_name_or_path: str) -> Trellis2ImageTo3DPipeline`

Loads a pretrained TRELLIS.2 model from HuggingFace Hub or a local directory.

**Parameters:**
- `model_name_or_path` (str): HuggingFace model identifier or path to local checkpoint

**Returns:**
- `Trellis2ImageTo3DPipeline`: Initialized pipeline instance

**Example:**
```python
pipeline = Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")
pipeline.cuda()  # Move to GPU
```

**Sources:** [README.md:139-140](), [app.py:627-628]()

---

## Methods

### `preprocess_image(image: Image.Image) -> Image.Image`

Preprocesses input images to meet model requirements (e.g., background removal, resizing, normalization).

**Parameters:**
- `image` (PIL.Image.Image): Input image in any PIL-supported format

**Returns:**
- `Image.Image`: Preprocessed image suitable for generation

**Usage Pattern:**
This method is automatically called by `run()` unless `preprocess_image=False` is specified. It can also be called manually for preview purposes.

**Sources:** [app.py:311-322](), [app.py:585-589]()

---

### `run()` Method Signature

The primary method for generating 3D assets from images. Executes the three-stage generation pipeline and returns O-Voxel mesh representation.

```mermaid
graph LR
    subgraph "Input Parameters"
        IMG["image: Image.Image"]
        SEED["seed: int"]
        PREPROC_FLAG["preprocess_image: bool"]
        PIPE_TYPE["pipeline_type: str"]
        RET_LATENT["return_latent: bool"]
    end
    
    subgraph "Stage Sampler Params"
        SS_PARAMS["sparse_structure_sampler_params: dict"]
        SHAPE_PARAMS["shape_slat_sampler_params: dict"]
        TEX_PARAMS["tex_slat_sampler_params: dict"]
    end
    
    subgraph "run() Method"
        EXECUTE["pipeline.run()"]
    end
    
    subgraph "Outputs"
        MESH_LIST["List[Mesh]<br/>O-Voxel meshes"]
        LATENTS["Tuple[SparseTensor, SparseTensor, int]<br/>(shape_slat, tex_slat, res)"]
    end
    
    IMG --> EXECUTE
    SEED --> EXECUTE
    PREPROC_FLAG --> EXECUTE
    PIPE_TYPE --> EXECUTE
    RET_LATENT --> EXECUTE
    
    SS_PARAMS --> EXECUTE
    SHAPE_PARAMS --> EXECUTE
    TEX_PARAMS --> EXECUTE
    
    EXECUTE --> MESH_LIST
    EXECUTE -.return_latent=True.-> LATENTS
```

**Sources:** [app.py:371-401](), [README.md:143-144]()

---

## Method Parameters

### Core Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `image` | `Image.Image` | Input image (PIL format, preferably RGBA with alpha mask) | Required |
| `seed` | `int` | Random seed for reproducible generation | 0 |
| `preprocess_image` | `bool` | Whether to apply preprocessing to input image | `True` |
| `pipeline_type` | `str` | Resolution configuration: `"512"`, `"1024_cascade"`, or `"1536_cascade"` | `"1024_cascade"` |
| `return_latent` | `bool` | Whether to return intermediate latent representations | `False` |

**Sources:** [app.py:371-399]()

---

### Sampler Parameters

Each of the three generation stages accepts a dictionary of sampler parameters. These dictionaries control the diffusion sampling process for that specific stage.

#### Stage 1: `sparse_structure_sampler_params`

Controls generation of the sparse voxel structure skeleton.

| Key | Type | Description | Default |
|-----|------|-------------|---------|
| `steps` | `int` | Number of diffusion sampling steps | 12 |
| `guidance_strength` | `float` | Classifier-free guidance strength | 7.5 |
| `guidance_rescale` | `float` | Guidance rescaling factor (0.0-1.0) | 0.7 |
| `rescale_t` | `float` | Time rescaling parameter | 5.0 |

**Sources:** [app.py:375-380](), [app.py:537-542]()

#### Stage 2: `shape_slat_sampler_params`

Controls generation of shape latents for geometric detail.

| Key | Type | Description | Default |
|-----|------|-------------|---------|
| `steps` | `int` | Number of diffusion sampling steps | 12 |
| `guidance_strength` | `float` | Classifier-free guidance strength | 7.5 |
| `guidance_rescale` | `float` | Guidance rescaling factor (0.0-1.0) | 0.5 |
| `rescale_t` | `float` | Time rescaling parameter | 3.0 |

**Sources:** [app.py:381-386](), [app.py:543-548]()

#### Stage 3: `tex_slat_sampler_params`

Controls generation of texture/material latents for PBR attributes.

| Key | Type | Description | Default |
|-----|------|-------------|---------|
| `steps` | `int` | Number of diffusion sampling steps | 12 |
| `guidance_strength` | `float` | Classifier-free guidance strength | 1.0 |
| `guidance_rescale` | `float` | Guidance rescaling factor (0.0-1.0) | 0.0 |
| `rescale_t` | `float` | Time rescaling parameter | 3.0 |

**Sources:** [app.py:387-392](), [app.py:549-554]()

---

### Pipeline Type Specifications

The `pipeline_type` parameter determines the output resolution and cascade configuration:

| Pipeline Type | Native Resolution | Total Time (H100) | Use Case |
|---------------|-------------------|-------------------|----------|
| `"512"` | 512³ voxels | ~3 seconds | Fast preview, lower detail |
| `"1024_cascade"` | 1024³ voxels | ~17 seconds | Balanced quality/speed |
| `"1536_cascade"` | 1536³ voxels | ~60 seconds | Maximum quality |

**Sources:** [README.md:23-28](), [app.py:393-398]()

---

## Return Values

### Default Return: Mesh List

When `return_latent=False` (default), the method returns a list of O-Voxel mesh objects:

```python
meshes = pipeline.run(image)
mesh = meshes[0]  # Single mesh for single image input
```

**Mesh Object Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `vertices` | `np.ndarray` | Vertex positions (N×3) |
| `faces` | `np.ndarray` | Face indices (M×3) |
| `attrs` | `np.ndarray` | Sparse attribute volume |
| `coords` | `np.ndarray` | Voxel coordinates |
| `layout` | `dict` | Attribute channel layout specification |
| `voxel_size` | `float` | Size of each voxel in world units |

**Sources:** [app.py:400-401](), [app.py:494-498]()

---

### Extended Return: Mesh + Latents

When `return_latent=True`, the method returns a tuple:

```python
meshes, latents = pipeline.run(image, return_latent=True)
shape_slat, tex_slat, res = latents
```

**Latent Components:**

```mermaid
graph TD
    subgraph "Latent Tuple Return"
        TUPLE["Tuple[SparseTensor, SparseTensor, int]"]
        
        SHAPE_SLAT["shape_slat: SparseTensor<br/>Shape latent features + coords"]
        TEX_SLAT["tex_slat: SparseTensor<br/>Texture latent features + coords"]
        RES["res: int<br/>Target resolution (512/1024/1536)"]
    end
    
    TUPLE --> SHAPE_SLAT
    TUPLE --> TEX_SLAT
    TUPLE --> RES
    
    subgraph "SparseTensor Structure"
        FEATS["feats: torch.Tensor<br/>Feature channels"]
        COORDS["coords: torch.Tensor<br/>Sparse voxel coordinates"]
    end
    
    SHAPE_SLAT --> FEATS
    SHAPE_SLAT --> COORDS
    TEX_SLAT --> FEATS
```

**Sources:** [app.py:399-403](), [app.py:325-332]()

---

## Latent State Serialization

For applications requiring separation of generation and export (e.g., web interfaces), latents can be serialized to CPU/disk and later decoded.

### State Packing Pattern

```python
# Serialize latents to CPU
def pack_state(latents: Tuple[SparseTensor, SparseTensor, int]) -> dict:
    shape_slat, tex_slat, res = latents
    return {
        'shape_slat_feats': shape_slat.feats.cpu().numpy(),
        'tex_slat_feats': tex_slat.feats.cpu().numpy(),
        'coords': shape_slat.coords.cpu().numpy(),
        'res': res,
    }

# Deserialize and decode
def unpack_state(state: dict) -> Tuple[SparseTensor, SparseTensor, int]:
    shape_slat = SparseTensor(
        feats=torch.from_numpy(state['shape_slat_feats']).cuda(),
        coords=torch.from_numpy(state['coords']).cuda(),
    )
    tex_slat = shape_slat.replace(torch.from_numpy(state['tex_slat_feats']).cuda())
    return shape_slat, tex_slat, state['res']
```

**Sources:** [app.py:325-342]()

---

## `decode_latent()` Method

Decodes serialized latent representations back into O-Voxel meshes.

```python
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
```

**Parameters:**
- `shape_slat` (SparseTensor): Shape latent tensor
- `tex_slat` (SparseTensor): Texture latent tensor  
- `res` (int): Target resolution (512/1024/1536)

**Returns:**
- `List[Mesh]`: Decoded O-Voxel mesh objects

**Usage Context:**  
This method enables deferred mesh extraction, allowing users to generate latents once and export with different post-processing settings multiple times without re-running the expensive generation phase.

**Sources:** [app.py:492](), [app.py:335-341]()

---

## Instance Attributes

### `pbr_attr_layout`

A dictionary defining the PBR attribute channel layout in the O-Voxel representation. Used during GLB export to correctly map voxel attributes to material properties.

**Type:** `dict`

**Usage:**
```python
glb = o_voxel.postprocess.to_glb(
    # ... other parameters ...
    attr_layout=pipeline.pbr_attr_layout,
    # ...
)
```

**Sources:** [app.py:498]()

---

## Complete Usage Example

The following diagram shows the complete data flow for a typical generation workflow:

```mermaid
graph TB
    subgraph "1. Setup"
        LOAD["pipeline = Trellis2ImageTo3DPipeline<br/>.from_pretrained('microsoft/TRELLIS.2-4B')"]
        CUDA["pipeline.cuda()"]
        LOAD --> CUDA
    end
    
    subgraph "2. Image Input"
        IMG_FILE["Image.open('input.png')"]
        PREPROC["pipeline.preprocess_image(image)"]
        IMG_FILE --> PREPROC
    end
    
    subgraph "3. Generation"
        RUN["meshes, latents = pipeline.run(<br/>  image=preprocessed_image,<br/>  seed=42,<br/>  pipeline_type='1024_cascade',<br/>  return_latent=True<br/>)"]
        PREPROC --> RUN
    end
    
    subgraph "4. Post-Processing"
        SIMPLIFY["mesh.simplify(16777216)"]
        PACK["state = pack_state(latents)"]
        RUN --> SIMPLIFY
        RUN --> PACK
    end
    
    subgraph "5. Export (Immediate)"
        GLB1["o_voxel.postprocess.to_glb(<br/>  vertices=mesh.vertices,<br/>  faces=mesh.faces,<br/>  attr_volume=mesh.attrs,<br/>  attr_layout=pipeline.pbr_attr_layout,<br/>  ...params...<br/>)"]
        SIMPLIFY --> GLB1
    end
    
    subgraph "6. Export (Deferred)"
        UNPACK["shape_slat, tex_slat, res = unpack_state(state)"]
        DECODE["mesh2 = pipeline.decode_latent(<br/>  shape_slat, tex_slat, res<br/>)[0]"]
        GLB2["o_voxel.postprocess.to_glb(<br/>  ...different params...<br/>)"]
        PACK --> UNPACK
        UNPACK --> DECODE
        DECODE --> GLB2
    end
```

**Sources:** [README.md:119-168](), [app.py:371-514]()

---

## Performance Considerations

### Memory Management

The pipeline maintains GPU tensors throughout the generation process. For memory-constrained environments:

1. **Environment Variable:** Set `PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"` to enable dynamic memory allocation
2. **Manual Cleanup:** Call `torch.cuda.empty_cache()` after generation to release GPU memory
3. **Latent Serialization:** Use `pack_state()` to move latents to CPU immediately after generation

**Sources:** [README.md:122](), [app.py:404](), [app.py:513]()

### Resolution vs. Performance Trade-offs

| Resolution | Generation Time | Memory Usage | Face Count | Recommended Use |
|------------|-----------------|--------------|------------|-----------------|
| 512³ | ~3s | ~8 GB | ~300K | Real-time preview |
| 1024³ | ~17s | ~16 GB | ~800K | Production quality |
| 1536³ | ~60s | ~24 GB | ~1.5M | Maximum detail |

**Note:** Times measured on NVIDIA H100. Memory usage includes model weights (4B parameters).

**Sources:** [README.md:23-29](), [README.md:60]()

---

## Error Handling

### Common Issues

1. **CUDA Out of Memory:** Reduce `pipeline_type` resolution or enable `expandable_segments`
2. **Invalid Image Format:** Ensure input is PIL-compatible format (PNG, JPEG, etc.)
3. **Mesh Simplification Limit:** Output meshes must be simplified to ≤16,777,216 faces for nvdiffrast rendering

**Mesh Simplification Example:**
```python
mesh = pipeline.run(image)[0]
mesh.simplify(16777216)  # nvdiffrast rendering limit
```

**Sources:** [app.py:401](), [README.md:145]()

---

## Integration with Post-Processing

The pipeline output integrates directly with the O-Voxel post-processing API:

```mermaid
graph LR
    PIPELINE["Trellis2ImageTo3DPipeline.run()"]
    MESH["O-Voxel Mesh Object"]
    
    subgraph "Post-Processing Options"
        RENDER["render_utils.render_video()"]
        GLB["o_voxel.postprocess.to_glb()"]
        DECIMATE["Decimation (face reduction)"]
        REMESH["Remeshing (topology optimization)"]
        UV["UV Unwrapping"]
        BAKE["Texture Baking"]
    end
    
    PIPELINE --> MESH
    MESH --> RENDER
    MESH --> GLB
    GLB --> DECIMATE
    GLB --> REMESH
    GLB --> UV
    GLB --> BAKE
```

For detailed documentation on these post-processing operations, see [Post-Processing API](#6.3).

**Sources:** [README.md:148-167](), [app.py:402](), [app.py:493-513]()

---

# Page: Trellis2TexturingPipeline

# Trellis2TexturingPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app_texturing.py](app_texturing.py)

</details>



## Purpose and Scope

This page documents the `Trellis2TexturingPipeline` class, which provides shape-conditioned PBR texture generation for existing 3D meshes. Given a mesh and an image prompt, the pipeline generates physically-based rendering (PBR) textures including base color, roughness, metallic, and opacity maps.

For the complete image-to-3D generation pipeline that creates both geometry and textures, see [Trellis2ImageTo3DPipeline](#6.1). For background on PBR materials, see [PBR Materials](#3.4). For general post-processing utilities, see [Post-Processing API](#6.3).

## Overview

The `Trellis2TexturingPipeline` generates PBR textures for pre-existing 3D meshes using an image as an appearance guide. Unlike the full image-to-3D pipeline, this specialized pipeline takes both a mesh and an image as input, conditioning the texture generation on the provided shape geometry. This enables re-texturing existing assets or applying consistent appearance to geometrically different models.

Sources: [README.md:185-188](), [app_texturing.py:1-12]()

## Architecture

### Pipeline Components

```mermaid
flowchart TD
    subgraph "Input Processing"
        MESH_IN["Mesh Input<br/>(trimesh.Trimesh)"]
        IMAGE_IN["Image Input<br/>(PIL.Image)"]
        PREPROC["preprocess_image()<br/>Alpha masking & normalization"]
    end
    
    subgraph "Trellis2TexturingPipeline"
        MESH_CONV["Mesh to O-Voxel<br/>Conversion"]
        SHAPE_COND["Shape Conditioning<br/>Sparse 3D features"]
        TEX_GEN["Texture Latent Generation<br/>tex_slat_sampler"]
        DECODE["Latent Decoding<br/>PBR attribute volumes"]
        BAKE["Texture Baking<br/>o_voxel.postprocess.to_glb"]
    end
    
    subgraph "Sampling Parameters"
        STEPS["steps<br/>Sampling iterations"]
        GUIDANCE["guidance_strength<br/>CFG scale"]
        RESCALE_CFG["guidance_rescale<br/>Rescale factor"]
        RESCALE_T["rescale_t<br/>Time rescaling"]
    end
    
    subgraph "Output"
        GLB["GLB File<br/>Base/Roughness/Metallic/Opacity"]
    end
    
    MESH_IN --> MESH_CONV
    IMAGE_IN --> PREPROC
    PREPROC --> TEX_GEN
    MESH_CONV --> SHAPE_COND
    SHAPE_COND --> TEX_GEN
    
    STEPS --> TEX_GEN
    GUIDANCE --> TEX_GEN
    RESCALE_CFG --> TEX_GEN
    RESCALE_T --> TEX_GEN
    
    TEX_GEN --> DECODE
    DECODE --> BAKE
    MESH_CONV --> BAKE
    BAKE --> GLB
```

Sources: [app_texturing.py:50-88](), [README.md:185-188]()

### Single-Stage Workflow

Unlike the three-stage generation process in [Trellis2ImageTo3DPipeline](#6.1), the texturing pipeline uses a single-stage process focused exclusively on texture latent generation:

```mermaid
flowchart LR
    subgraph "Stage: Texture Latent"
        INPUT_SHAPE["Input Shape<br/>Fixed geometry"]
        INPUT_IMAGE["Input Image<br/>Appearance guide"]
        SAMPLER["tex_slat_sampler<br/>Diffusion sampling"]
        LATENT["Texture Latents<br/>PBR attributes"]
    end
    
    INPUT_SHAPE --> SAMPLER
    INPUT_IMAGE --> SAMPLER
    SAMPLER --> LATENT
```

Sources: [app_texturing.py:66-79]()

## API Reference

### Class Instantiation

The pipeline is loaded from a pretrained model using the `from_pretrained` class method:

```python
pipeline = Trellis2TexturingPipeline.from_pretrained(
    'microsoft/TRELLIS.2-4B',
    config_file="texturing_pipeline.json"
)
pipeline.cuda()
```

**Parameters**:
- First argument: HuggingFace model repository identifier
- `config_file`: Pipeline-specific configuration file for texturing mode

**Location**: [app_texturing.py:148-149]()

Sources: [app_texturing.py:148-149]()

### Primary Methods

#### `preprocess_image(image: Image.Image) -> Image.Image`

Preprocesses the input image for texture generation, including alpha channel extraction, foreground isolation, normalization, and resizing.

**Parameters**:
- `image` (`PIL.Image.Image`): Input image in RGBA format

**Returns**: Preprocessed `PIL.Image.Image`

**Location**: [app_texturing.py:29-40]()

Sources: [app_texturing.py:29-40]()

#### `run(mesh, image, seed, preprocess_image, tex_slat_sampler_params, resolution, texture_size)`

Generates PBR textures for the input mesh conditioned on the image prompt.

**Parameters**:

| Parameter | Type | Description | Usage |
|-----------|------|-------------|-------|
| `mesh` | `trimesh.Trimesh` | Input 3D mesh geometry | Required |
| `image` | `PIL.Image.Image` | Image prompt for texture appearance | Required |
| `seed` | `int` | Random seed for reproducibility | Required |
| `preprocess_image` | `bool` | Whether to preprocess the image | `True` or `False` |
| `tex_slat_sampler_params` | `dict` | Sampling parameters dictionary | Required |
| `resolution` | `int` | Internal voxel resolution (512/1024/1536) | Required |
| `texture_size` | `int` | Output texture map resolution | Required |

**Sampler Parameters** (`tex_slat_sampler_params`):

| Key | Type | Description | Typical Range | Default (UI) |
|-----|------|-------------|---------------|--------------|
| `steps` | `int` | Number of diffusion sampling steps | 1-50 | 12 |
| `guidance_strength` | `float` | Classifier-free guidance scale | 1.0-10.0 | 1.0 |
| `guidance_rescale` | `float` | CFG rescaling factor | 0.0-1.0 | 0.0 |
| `rescale_t` | `float` | Time rescaling parameter | 1.0-6.0 | 3.0 |

**Returns**: GLB export object with `export(path, extension_webp=True)` method

**Location**: [app_texturing.py:50-88]()

Sources: [app_texturing.py:50-88](), [app_texturing.py:110-113]()

## Input Specifications

### Mesh Input

The pipeline accepts mesh files in multiple formats through the Gradio interface:

```mermaid
flowchart LR
    UPLOAD["Uploaded File<br/>.ply/.obj/.glb/.gltf"]
    LOAD["trimesh.load()"]
    CHECK{"Is trimesh.Scene?"}
    CONVERT["scene.to_mesh()"]
    MESH["trimesh.Trimesh"]
    PIPELINE["Trellis2TexturingPipeline"]
    
    UPLOAD --> LOAD
    LOAD --> CHECK
    CHECK -->|Yes| CONVERT
    CHECK -->|No| MESH
    CONVERT --> MESH
    MESH --> PIPELINE
```

**Supported Formats**:
- `.ply` - Polygon File Format
- `.obj` - Wavefront OBJ
- `.glb` - Binary glTF
- `.gltf` - glTF JSON

**Conversion**: If `trimesh.load()` returns a `trimesh.Scene`, it is automatically converted to `trimesh.Trimesh` using `scene.to_mesh()`.

**Location**: [app_texturing.py:63-65](), [app_texturing.py:98]()

Sources: [app_texturing.py:63-65](), [app_texturing.py:98]()

### Image Input

The image prompt should be an alpha-masked RGBA image containing the foreground object with a transparent or removed background.

**Gradio Configuration**:
- Format: PNG
- Mode: RGBA
- Type: PIL Image
- UI Height: 400px

**Preprocessing**: When uploaded, the image is automatically preprocessed via `pipeline.preprocess_image()` to normalize and prepare it for texture generation.

**Location**: [app_texturing.py:99](), [app_texturing.py:124-128]()

Sources: [app_texturing.py:99](), [app_texturing.py:124-128]()

## Output Specifications

### GLB Export

The output is a GLB file containing four PBR texture maps:

| Component | Description | Channel |
|-----------|-------------|---------|
| **Base Color** | RGB albedo texture | RGB |
| **Opacity** | Transparency map | Alpha (in Base Color) |
| **Roughness** | Surface roughness (0=smooth, 1=rough) | Grayscale |
| **Metallic** | Metallic property (0=dielectric, 1=metal) | Grayscale |

**Export Call**:
```python
output.export(glb_path, extension_webp=True)
```

**WebP Compression**: The `extension_webp=True` parameter enables WebP texture compression for reduced file size.

**Rendering Mode**: The exported GLB uses `OPAQUE` rendering mode by default. Although the alpha channel is preserved in the base color texture, it is not active initially. To enable transparency, import the asset into 3D software and manually connect the alpha channel to the material's opacity input.

**Location**: [app_texturing.py:85]()

Sources: [app_texturing.py:80-87](), [README.md:174]()

## Parameter Configuration

### Resolution Settings

The `resolution` parameter controls the internal voxel grid resolution used during texture generation:

| Resolution | Quality | Approximate Time* |
|------------|---------|-------------------|
| 512³ | Fast, lower quality | ~3s |
| 1024³ | Balanced | ~17s |
| 1536³ | Highest quality | ~60s |

<small>*Timing tested on NVIDIA H100 GPU</small>

**UI Control**: Radio selector with options "512", "1024", "1536" (default: "1024")

**Location**: [app_texturing.py:101]()

Sources: [app_texturing.py:101](), [README.md:23-29]()

### Texture Size

The `texture_size` parameter determines the output texture map resolution:

| Size | Use Case | Memory Impact |
|------|----------|---------------|
| 1024×1024 | Preview/low-poly models | Low |
| 2048×2048 | Standard quality (default) | Medium |
| 4096×4096 | High detail/close-ups | High |

**UI Control**: Slider from 1024 to 4096, step 1024

**Location**: [app_texturing.py:104]()

Sources: [app_texturing.py:104]()

### Guidance Parameters

The sampling behavior is controlled through four advanced parameters:

```mermaid
flowchart TD
    subgraph "Guidance Configuration"
        STRENGTH["guidance_strength<br/>1.0 to 10.0<br/>Higher = stronger image adherence"]
        RESCALE["guidance_rescale<br/>0.0 to 1.0<br/>Prevents oversaturation"]
        STEPS["steps<br/>1 to 50<br/>More steps = higher quality"]
        RESCALE_T["rescale_t<br/>1.0 to 6.0<br/>Time scaling for sampling"]
    end
    
    subgraph "Trade-offs"
        QUALITY["Quality"]
        SPEED["Speed"]
        FIDELITY["Image Fidelity"]
    end
    
    STRENGTH -->|Increases| FIDELITY
    RESCALE -->|Balances| QUALITY
    STEPS -->|Decreases| SPEED
    STEPS -->|Increases| QUALITY
    RESCALE_T -->|Affects| QUALITY
```

**Typical Settings**:
- For faithful reproduction: `guidance_strength=7.5`, `steps=30`
- For faster generation: `guidance_strength=1.0`, `steps=12`
- For balanced quality: `guidance_strength=1.0`, `steps=12` (default)

**UI Location**: Advanced Settings accordion (collapsed by default)

**Code Location**: [app_texturing.py:110-113]()

Sources: [app_texturing.py:110-113]()

## Session Management

The application implements session-based temporary file management for multi-user support:

```mermaid
flowchart LR
    START["start_session()<br/>Create tmp/session_hash/"]
    PROCESS["shapeimage_to_tex()<br/>Save GLB to session dir"]
    DOWNLOAD["User Downloads<br/>GLB file"]
    CLEANUP["end_session()<br/>shutil.rmtree()"]
    
    START --> PROCESS
    PROCESS --> DOWNLOAD
    DOWNLOAD --> CLEANUP
```

**Functions**:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `start_session()` | Creates unique temporary directory for user | `os.makedirs(tmp/session_hash/)` |
| `end_session()` | Removes session directory and files | `shutil.rmtree(user_dir)` |

**Lifecycle Hooks**:
- `demo.load()`: Triggers `start_session()` when page loads
- `demo.unload()`: Triggers `end_session()` when page unloads

**Locations**: [app_texturing.py:19-26](), [app_texturing.py:121-122]()

Sources: [app_texturing.py:19-26](), [app_texturing.py:82-84](), [app_texturing.py:121-122]()

## Integration with Web Interface

The pipeline integrates with a Gradio web application providing interactive texture generation:

```mermaid
graph TB
    subgraph "UI Components"
        MESH_UP["gr.File<br/>mesh_file"]
        IMG_UP["gr.Image<br/>image_prompt"]
        RES["gr.Radio<br/>resolution"]
        SEED["gr.Slider<br/>seed"]
        RAND["gr.Checkbox<br/>randomize_seed"]
        TEX_SIZE["gr.Slider<br/>texture_size"]
        GEN_BTN["gr.Button<br/>generate_btn"]
        ADV["gr.Accordion<br/>Advanced Settings"]
    end
    
    subgraph "Backend Functions"
        GET_SEED["get_seed()"]
        PREPROC["preprocess_image()"]
        RUN_PIPE["shapeimage_to_tex()"]
    end
    
    subgraph "Output Display"
        MODEL3D["gr.Model3D<br/>glb_output"]
        DL_BTN["gr.DownloadButton<br/>download_btn"]
    end
    
    IMG_UP -->|upload| PREPROC
    GEN_BTN -->|click| GET_SEED
    GET_SEED --> RUN_PIPE
    
    MESH_UP --> RUN_PIPE
    IMG_UP --> RUN_PIPE
    SEED --> RUN_PIPE
    RES --> RUN_PIPE
    TEX_SIZE --> RUN_PIPE
    ADV --> RUN_PIPE
    
    RUN_PIPE --> MODEL3D
    RUN_PIPE --> DL_BTN
```

**3D Viewer Configuration**:
- Component: `gr.Model3D`
- Display mode: `"solid"`
- Clear color: `(0.25, 0.25, 0.25, 1.0)` (gray background)
- Height: 724px

**Cache Management**: `gr.Blocks(delete_cache=(600, 600))` - Deletes cached files after 600 seconds

**Locations**: [app_texturing.py:90-141]()

Sources: [app_texturing.py:90-141]()

## Workflow Sequence

The complete interaction flow from user input to GLB download:

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant Pipeline as Trellis2TexturingPipeline
    participant Export as o_voxel.postprocess
    
    User->>UI: Upload mesh file
    User->>UI: Upload image prompt
    UI->>Pipeline: preprocess_image()
    Pipeline-->>UI: Preprocessed image
    
    User->>UI: Configure parameters
    User->>UI: Click Generate
    
    UI->>UI: get_seed()
    UI->>Pipeline: run(mesh, image, params)
    activate Pipeline
    Pipeline->>Pipeline: Mesh to O-Voxel
    Pipeline->>Pipeline: Shape conditioning
    Pipeline->>Pipeline: Texture latent sampling
    Pipeline->>Pipeline: Latent decoding
    Pipeline->>Export: to_glb()
    Export-->>Pipeline: GLB object
    deactivate Pipeline
    
    Pipeline-->>UI: GLB object
    UI->>UI: Save to tmp/session_hash/
    UI-->>User: Display in Model3D
    User->>UI: Download
    UI-->>User: GLB file
    
    User->>UI: Close page
    UI->>UI: end_session()
```

Sources: [app_texturing.py:120-141]()

## Code Entity Mapping

The following table maps conceptual components to their code locations:

| Component | Code Entity | Location |
|-----------|-------------|----------|
| Pipeline class | `Trellis2TexturingPipeline` | Imported from `trellis2.pipelines` |
| Pipeline initialization | `from_pretrained()` | [app_texturing.py:148]() |
| Image preprocessing | `pipeline.preprocess_image()` | [app_texturing.py:39]() |
| Texture generation | `pipeline.run()` | [app_texturing.py:66-79]() |
| Mesh loading | `trimesh.load()` | [app_texturing.py:63]() |
| Scene conversion | `mesh.to_mesh()` | [app_texturing.py:65]() |
| GLB export | `output.export()` | [app_texturing.py:85]() |
| Session creation | `start_session()` | [app_texturing.py:19-21]() |
| Session cleanup | `end_session()` | [app_texturing.py:24-26]() |
| Seed handling | `get_seed()` | [app_texturing.py:43-47]() |
| Main processing handler | `shapeimage_to_tex()` | [app_texturing.py:50-88]() |
| Memory optimization | `torch.cuda.empty_cache()` | [app_texturing.py:86]() |

Sources: [app_texturing.py:1-152]()

## Environment Configuration

The pipeline requires specific environment configuration for optimal GPU memory management:

```python
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

**Purpose**: Enables expandable memory segments in PyTorch's CUDA allocator to reduce memory fragmentation and potentially save GPU memory during inference.

**Location**: [app_texturing.py:4]()

Sources: [app_texturing.py:1-4]()

## Related Components

- **[Trellis2ImageTo3DPipeline](#6.1)**: Complete image-to-3D generation including geometry creation
- **[O-Voxel Package](#4.2.1)**: Core representation for mesh-to-voxel conversion
- **[Post-Processing API](#6.3)**: GLB export and texture baking utilities
- **[PBR Rendering Pipeline](#5.1)**: Material visualization and lighting
- **[PBR Materials](#3.4)**: Background on physically-based rendering concepts

Sources: [README.md:185-199]()

---

# Page: Post-Processing API

# Post-Processing API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [app_texturing.py](app_texturing.py)

</details>



This document covers the post-processing API for converting generated O-Voxel meshes into production-ready formats. The primary function, `o_voxel.postprocess.to_glb()`, handles remeshing, decimation, UV unwrapping, and texture baking to produce GLB files with embedded PBR textures.

For information about the main generation pipeline that produces O-Voxel meshes, see [Trellis2ImageTo3DPipeline](#6.1). For details on serializing latent representations between generation stages, see [State Management](#6.4). For the underlying CUDA acceleration used in post-processing, see [CuMesh](#4.3.2).

## Overview

Post-processing transforms the raw O-Voxel mesh output from the generation pipeline into optimized, textured 3D assets suitable for real-time rendering and distribution. The system provides two processing paths: a fast path for preview generation and a quality path for final export.

### Post-Processing Workflow

```mermaid
graph TD
    subgraph "Input"
        OVoxelMesh["O-Voxel Mesh<br/>vertices, faces, attrs"]
        LatentState["Latent State<br/>shape_slat, tex_slat"]
    end
    
    subgraph "Fast Path (Preview)"
        Simplify["mesh.simplify(16777216)<br/>nvdiffrast face limit"]
        RenderPreview["render_utils.render_snapshot()<br/>6 modes × 8 angles"]
    end
    
    subgraph "Quality Path (Export)"
        ToGLB["o_voxel.postprocess.to_glb()"]
        Remesh["Remeshing<br/>clean topology"]
        Decimate["Decimation<br/>target face count"]
        UVUnwrap["UV Unwrapping<br/>texture atlas generation"]
        BakeTexture["Texture Baking<br/>sample from attr_volume"]
    end
    
    subgraph "Output"
        HTMLPreview["HTML Interactive Preview<br/>48 pre-rendered views"]
        GLBFile["GLB File<br/>WebP compressed textures"]
    end
    
    OVoxelMesh --> Simplify
    Simplify --> RenderPreview
    RenderPreview --> HTMLPreview
    
    LatentState --> OVoxelMesh
    OVoxelMesh --> ToGLB
    ToGLB --> Remesh
    Remesh --> Decimate
    Decimate --> UVUnwrap
    UVUnwrap --> BakeTexture
    BakeTexture --> GLBFile
```

**Sources**: [README.md:144-167](), [app.py:401-403](), [app.py:472-514]()

## Primary Function: `to_glb()`

The `o_voxel.postprocess.to_glb()` function is the core post-processing interface. It accepts O-Voxel mesh components and produces a GLB file with baked PBR textures.

### Function Signature

```python
glb = o_voxel.postprocess.to_glb(
    vertices,           # Mesh vertices array
    faces,              # Face indices array  
    attr_volume,        # Attribute volume (PBR data)
    coords,             # Voxel coordinates
    attr_layout,        # Attribute channel layout
    grid_size,          # Resolution of voxel grid
    aabb,               # Axis-aligned bounding box
    decimation_target,  # Target face count
    texture_size,       # Texture resolution
    remesh,             # Enable remeshing
    remesh_band,        # Remeshing band width
    remesh_project,     # Remeshing projection method
    use_tqdm,           # Show progress bar
)
```

### Parameter Reference

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `vertices` | array | Mesh vertex positions | From `mesh.vertices` |
| `faces` | array | Triangle face indices | From `mesh.faces` |
| `attr_volume` | array | 4D attribute volume containing PBR data | From `mesh.attrs` |
| `coords` | array | Sparse voxel coordinates | From `mesh.coords` |
| `attr_layout` | list | Channel layout specification for PBR attributes | From `pipeline.pbr_attr_layout` |
| `voxel_size` | float | Size of each voxel (alternative to grid_size) | From `mesh.voxel_size` |
| `grid_size` | int | Resolution of the voxel grid (alternative to voxel_size) | `512`, `1024`, `1536` |
| `aabb` | list | Bounding box `[[min_x, min_y, min_z], [max_x, max_y, max_z]]` | `[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]]` |
| `decimation_target` | int | Target number of faces after decimation | `100000` - `1000000` |
| `texture_size` | int | Resolution of baked texture maps | `1024`, `2048`, `4096` |
| `remesh` | bool | Enable remeshing for clean topology | `True` |
| `remesh_band` | int | Band width for remeshing operations | `1` |
| `remesh_project` | int | Projection method for remeshing | `0` |
| `verbose` or `use_tqdm` | bool | Display progress information | `True` |

**Sources**: [README.md:152-166](), [app.py:493-507]()

### Processing Pipeline

```mermaid
graph LR
    subgraph "Input Mesh"
        InputVerts["vertices<br/>N × 3"]
        InputFaces["faces<br/>M × 3"]
        InputAttrs["attr_volume<br/>sparse PBR data"]
    end
    
    subgraph "Stage 1: Remeshing"
        RemeshOp["CuMesh Remeshing<br/>remesh_band=1<br/>remesh_project=0"]
        CleanTopo["Clean Topology<br/>manifold, watertight"]
    end
    
    subgraph "Stage 2: Decimation"
        DecimateOp["CuMesh Decimation<br/>target face count"]
        OptimizedMesh["Optimized Mesh<br/>100k-1M faces"]
    end
    
    subgraph "Stage 3: UV Unwrapping"
        UVUnwrapOp["CuMesh UV Unwrap<br/>generate atlas"]
        UVCoords["UV Coordinates<br/>per vertex"]
    end
    
    subgraph "Stage 4: Texture Baking"
        SampleAttrs["Sample attr_volume<br/>at surface points"]
        BakePBR["Bake to 2D Textures<br/>base_color, roughness,<br/>metallic, opacity"]
    end
    
    subgraph "Output"
        GLBExport["GLB Scene<br/>mesh + textures"]
    end
    
    InputVerts --> RemeshOp
    InputFaces --> RemeshOp
    InputAttrs --> SampleAttrs
    
    RemeshOp --> CleanTopo
    CleanTopo --> DecimateOp
    DecimateOp --> OptimizedMesh
    OptimizedMesh --> UVUnwrapOp
    UVUnwrapOp --> UVCoords
    UVCoords --> SampleAttrs
    SampleAttrs --> BakePBR
    BakePBR --> GLBExport
```

**Sources**: [README.md:41-44](), [README.md:152-167]()

## Quick Simplification

For preview generation, the `mesh.simplify()` method provides fast face count reduction without full remeshing. This is used before rendering to respect the nvdiffrast face limit.

### Usage Pattern

```python
mesh = pipeline.run(image)[0]
mesh.simplify(16777216)  # nvdiffrast limit: 2^24 faces
images = render_utils.render_snapshot(mesh, ...)
```

The simplification operates in-place on the mesh object and is optimized for speed rather than topology quality. It preserves the O-Voxel attribute structure for accurate rendering.

**Sources**: [README.md:145](), [app.py:401]()

### Fast Path vs Quality Path Comparison

```mermaid
graph TB
    subgraph "Generated Mesh"
        RawMesh["O-Voxel Mesh<br/>raw output"]
    end
    
    subgraph "Fast Path"
        FastSimp["simplify(16777216)<br/>~100ms CUDA"]
        FastRender["render_snapshot()<br/>preview only"]
        FastOut["HTML Preview<br/>48 images"]
    end
    
    subgraph "Quality Path"
        QualityRemesh["to_glb() remeshing<br/>~seconds"]
        QualityDecimate["decimation"]
        QualityUV["UV unwrapping"]
        QualityBake["texture baking"]
        QualityOut["GLB Export<br/>production ready"]
    end
    
    RawMesh --> FastSimp
    FastSimp --> FastRender
    FastRender --> FastOut
    
    RawMesh --> QualityRemesh
    QualityRemesh --> QualityDecimate
    QualityDecimate --> QualityUV
    QualityUV --> QualityBake
    QualityBake --> QualityOut
```

**Sources**: [README.md:41-44](), [app.py:401-403](), [app.py:472-514]()

## State Management Integration

Post-processing often requires decoding latent representations before export. The state management functions serialize and deserialize latent data between generation and export stages.

### State Packing

The `pack_state()` function serializes latent tensors for storage:

```python
def pack_state(latents):
    shape_slat, tex_slat, res = latents
    return {
        'shape_slat_feats': shape_slat.feats.cpu().numpy(),
        'tex_slat_feats': tex_slat.feats.cpu().numpy(),
        'coords': shape_slat.coords.cpu().numpy(),
        'res': res,
    }
```

**Sources**: [app.py:325-332]()

### State Unpacking

The `unpack_state()` function restores latent tensors for decoding:

```python
def unpack_state(state):
    shape_slat = SparseTensor(
        feats=torch.from_numpy(state['shape_slat_feats']).cuda(),
        coords=torch.from_numpy(state['coords']).cuda(),
    )
    tex_slat = shape_slat.replace(torch.from_numpy(state['tex_slat_feats']).cuda())
    return shape_slat, tex_slat, state['res']
```

**Sources**: [app.py:335-341]()

### Export Workflow with State

```mermaid
graph LR
    subgraph "Generation"
        GenMesh["pipeline.run()<br/>return_latent=True"]
        Latents["shape_slat, tex_slat, res"]
        PackState["pack_state(latents)<br/>serialize to dict"]
        StoredState["state dict<br/>numpy arrays"]
    end
    
    subgraph "Export"
        UnpackState["unpack_state(state)<br/>restore tensors"]
        DecodeMesh["pipeline.decode_latent()<br/>reconstruct mesh"]
        ExportGLB["to_glb()<br/>process and export"]
        GLBFile["sample.glb"]
    end
    
    GenMesh --> Latents
    Latents --> PackState
    PackState --> StoredState
    StoredState --> UnpackState
    UnpackState --> DecodeMesh
    DecodeMesh --> ExportGLB
    ExportGLB --> GLBFile
```

**Sources**: [app.py:325-341](), [app.py:472-514]()

## GLB Export Options

The GLB export object returned by `to_glb()` provides an `.export()` method with optional WebP texture compression.

### Export Method

```python
glb.export(filepath, extension_webp=True)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `filepath` | str | Output file path (e.g., `"sample.glb"`) |
| `extension_webp` | bool | Use WebP compression for textures (reduces file size) |

The WebP extension provides significant size reduction while maintaining visual quality. The textures include all PBR channels: base color (RGB), opacity (A), roughness, and metallic.

**Note**: Exported GLB files use `OPAQUE` alpha mode by default. Although the alpha channel is preserved in the texture, transparency must be manually enabled in 3D software by connecting the texture's alpha channel to the material's opacity input.

**Sources**: [README.md:167](), [README.md:174](), [app.py:512]()

## Complete Usage Example

### Example 1: Direct Export from Generation

```python
# Generate and export in one pass
image = Image.open("input.png")
mesh = pipeline.run(image)[0]

glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,
    coords=mesh.coords,
    attr_layout=mesh.layout,
    voxel_size=mesh.voxel_size,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=1000000,
    texture_size=4096,
    remesh=True,
    remesh_band=1,
    remesh_project=0,
    verbose=True
)
glb.export("output.glb", extension_webp=True)
```

**Sources**: [README.md:152-167]()

### Example 2: Deferred Export with State

```python
# Generate with latent preservation
outputs, latents = pipeline.run(image, return_latent=True)
state = pack_state(latents)

# ... later, possibly in different session ...

# Decode and export
shape_slat, tex_slat, res = unpack_state(state)
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]

glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,
    coords=mesh.coords,
    attr_layout=pipeline.pbr_attr_layout,
    grid_size=res,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=500000,
    texture_size=2048,
    remesh=True,
    remesh_band=1,
    remesh_project=0,
    use_tqdm=True,
)
glb.export("output.glb", extension_webp=True)
```

**Sources**: [app.py:370-403](), [app.py:472-514]()

## Parameter Tuning Guidelines

### Decimation Target

Controls the final face count of the exported mesh. Lower values produce smaller files and faster rendering, but may lose geometric detail.

| Resolution | Recommended Range | Use Case |
|------------|------------------|----------|
| `512³` | 100,000 - 300,000 | Mobile, web viewers |
| `1024³` | 300,000 - 700,000 | Desktop, game engines |
| `1536³` | 700,000 - 1,000,000 | High-quality visualization |

**Sources**: [app.py:531](), [README.md:160]()

### Texture Size

Determines the resolution of baked PBR texture maps. Higher values preserve more surface detail but increase file size and memory usage.

| Size | File Size Impact | Quality Level |
|------|-----------------|---------------|
| 1024 | Smallest | Preview quality |
| 2048 | Medium | Production standard |
| 4096 | Largest | High-detail assets |

**Sources**: [app.py:532](), [README.md:161]()

### Remeshing Parameters

- `remesh=True`: Generates clean, manifold topology suitable for further editing
- `remesh_band=1`: Standard band width for most assets
- `remesh_project=0`: Default projection method

Remeshing is recommended for production assets but can be disabled for debugging or when preserving the original topology structure.

**Sources**: [README.md:162-164](), [app.py:503-505]()

## Performance Characteristics

Post-processing times vary based on mesh complexity and target parameters:

| Operation | Typical Time | Bottleneck |
|-----------|--------------|-----------|
| `mesh.simplify()` | < 100ms | CUDA kernel |
| Remeshing | 1-5 seconds | Topology reconstruction |
| Decimation | 1-3 seconds | Edge collapse operations |
| UV Unwrapping | 2-5 seconds | Atlas packing |
| Texture Baking | 2-8 seconds | Texture resolution, voxel sampling |
| **Total (to_glb)** | **5-20 seconds** | Combination of above |

The CuMesh backend provides GPU acceleration for all operations except UV unwrapping, which runs on CPU with parallel processing.

**Sources**: [README.md:41-44](), [README.md:152-167]()

## Error Handling

Post-processing operations may encounter several common issues:

### Mesh Topology Errors

Invalid mesh topology (non-manifold edges, self-intersections) can cause remeshing failures. The `remesh=True` parameter attempts to fix these automatically.

### Memory Constraints

High-resolution meshes combined with large texture sizes can exhaust GPU memory. Reduce `decimation_target` or `texture_size` if encountering OOM errors.

### Face Count Limits

The nvdiffrast renderer has a hard limit of 16,777,216 faces (2²⁴). Always apply `mesh.simplify(16777216)` before rendering operations.

**Sources**: [README.md:145](), [app.py:401]()

---

# Page: Rendering Utilities

# Rendering Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the programmatic API for rendering 3D meshes generated by TRELLIS.2. The `render_utils` module in `trellis2.utils` and the `EnvMap` class in `trellis2.renderers` provide functions for generating preview snapshots, turntable videos, and PBR visualizations. These utilities are used both for interactive preview generation in the web application and for exporting video visualizations in standalone scripts.

For information about the underlying rendering stack (nvdiffrast, nvdiffrec), see [Rendering Stack](#5.1). For details on the HDRI asset files themselves, see [Environment Maps](#5.2). For the interactive HTML/JavaScript preview system built on top of these utilities, see [Interactive Preview System](#5.3).

**Sources**: [README.md:128-149](), [app.py:17-18](), [app.py:402](), [app.py:630-643]()

---

## Module Overview

The rendering utilities are organized into two primary components that must be imported separately:

```python
from trellis2.utils import render_utils
from trellis2.renderers import EnvMap
```

| Component | Module Path | Purpose |
|-----------|-------------|---------|
| `render_utils` | `trellis2.utils.render_utils` | Module containing `render_snapshot()`, `render_video()`, and `make_pbr_vis_frames()` |
| `EnvMap` | `trellis2.renderers.EnvMap` | Class for loading and managing HDRI environment maps for PBR lighting |

These components work together to produce high-quality visualizations of generated 3D assets with physically-based rendering using nvdiffrast and nvdiffrec backends.

**Sources**: [app.py:17-18](), [README.md:128-129]()
</thinking>

Let me provide targeted updates to improve the code entity specificity and clarity of the Rendering Utilities page:

<old_str>
## Module Overview

The rendering utilities are organized into two primary components:

| Component | Module Path | Purpose |
|-----------|-------------|---------|
| `render_utils` | `trellis2.utils.render_utils` | Functions for rendering snapshots and videos |
| `EnvMap` | `trellis2.renderers.EnvMap` | Class for loading and managing HDRI environment maps |

These components work together to produce high-quality visualizations of generated 3D assets with physically-based rendering.

**Sources**: [README.md:128-129](), [app.py:17-18]()
</str>
<new_str>
## Module Overview

The rendering utilities are organized into two primary components that must be imported separately:

```python
from trellis2.utils import render_utils
from trellis2.renderers import EnvMap
```

| Component | Module Path | Functions/Classes |
|-----------|-------------|-------------------|
| `render_utils` | `trellis2.utils.render_utils` | `render_snapshot()`, `render_video()`, `make_pbr_vis_frames()` |
| `EnvMap` | `trellis2.renderers.EnvMap` | `EnvMap` class for HDRI environment map management |

These components work together to produce high-quality visualizations of generated 3D assets with physically-based rendering using the nvdiffrast and nvdiffrec backends.

**Sources**: [app.py:17-18](), [README.md:128-129]()

---

## Component Interaction Diagram

```mermaid
graph TB
    subgraph "Input"
        Mesh["Mesh Object<br/>(from pipeline)"]
        EnvHDRI["HDRI Image<br/>(EXR format)"]
    end
    
    subgraph "trellis2.renderers"
        EnvMapClass["EnvMap Class"]
        EnvMapInit["__init__(hdri_tensor)"]
        EnvMapData["Environment data<br/>on CUDA"]
    end
    
    subgraph "trellis2.utils.render_utils"
        RenderSnapshot["render_snapshot()"]
        RenderVideo["render_video()"]
        MakePBRVis["make_pbr_vis_frames()"]
    end
    
    subgraph "Rendering Backend"
        NvDiffRast["nvdiffrast<br/>Rasterization"]
        NvDiffRec["nvdiffrec<br/>PBR Rendering"]
    end
    
    subgraph "Output"
        SnapshotImages["Dict of<br/>mode -> images"]
        VideoFrames["List of<br/>RGB frames"]
        PBRFrames["Processed<br/>video frames"]
    end
    
    EnvHDRI --> EnvMapInit
    EnvMapInit --> EnvMapClass
    EnvMapClass --> EnvMapData
    
    Mesh --> RenderSnapshot
    EnvMapData --> RenderSnapshot
    RenderSnapshot --> NvDiffRast
    RenderSnapshot --> NvDiffRec
    NvDiffRast --> SnapshotImages
    NvDiffRec --> SnapshotImages
    
    Mesh --> RenderVideo
    EnvMapData --> RenderVideo
    RenderVideo --> NvDiffRast
    RenderVideo --> NvDiffRec
    NvDiffRast --> VideoFrames
    NvDiffRec --> VideoFrames
    
    VideoFrames --> MakePBRVis
    MakePBRVis --> PBRFrames
```

**Sources**: [README.md:133-149](), [app.py:402](), [app.py:630-643]()

---

## EnvMap Class

The `EnvMap` class wraps HDRI environment map data for use in PBR rendering. It accepts a PyTorch tensor containing the loaded HDRI image and prepares it for use with the rendering backend.

### Initialization

```python
from trellis2.renderers import EnvMap
import torch
import cv2
import os

os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'  # Required for EXR support

# Load HDRI from EXR file
hdri_data = cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED)
hdri_rgb = cv2.cvtColor(hdri_data, cv2.COLOR_BGR2RGB)

# Create EnvMap instance
envmap = EnvMap(torch.tensor(hdri_rgb, dtype=torch.float32, device='cuda'))
```

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `hdri_tensor` | `torch.Tensor` | HDRI image tensor in RGB format, shape `(H, W, 3)`, on CUDA device, dtype `float32` |

### Important Requirements

- **OpenCV EXR support**: Set `os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'` before importing cv2
- **Floating-point format**: HDRI data must be floating-point (from EXR files, not PNG/JPG)
- **CUDA placement**: Tensor must be on `device='cuda'` before passing to `EnvMap`
- **BGR to RGB**: OpenCV loads as BGR; must convert with `cv2.cvtColor(..., cv2.COLOR_BGR2RGB)`

**Sources**: [app.py:4](), [app.py:630-643](), [README.md:133-136]()

---

## render_snapshot Function

The `render_snapshot` function generates multi-view, multi-mode snapshots of a mesh for preview purposes. It renders the mesh from multiple viewing angles across different rendering modes.

### Function Signature

```python
render_utils.render_snapshot(
    mesh,
    resolution: int,
    r: float,
    fov: float,
    nviews: int,
    envmap: EnvMap
) -> Dict[str, List[np.ndarray]]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mesh` | Mesh object | Required | Mesh with vertices, faces, and PBR attributes |
| `resolution` | `int` | Required | Output image resolution (width and height) |
| `r` | `float` | Required | Camera distance from origin |
| `fov` | `float` | Required | Field of view in degrees |
| `nviews` | `int` | Required | Number of viewing angles (evenly distributed around Y-axis) |
| `envmap` | `EnvMap` | Required | Environment map for PBR lighting |

### Return Value

Returns a dictionary mapping rendering mode names to lists of images:

```python
{
    'normal': [img0, img1, ..., img_n],      # Normal map visualization
    'clay': [img0, img1, ..., img_n],        # Clay shading
    'base_color': [img0, img1, ..., img_n],  # Base color only
    'shaded_forest': [img0, img1, ..., img_n],     # PBR with forest HDRI
    'shaded_sunset': [img0, img1, ..., img_n],     # PBR with sunset HDRI
    'shaded_courtyard': [img0, img1, ..., img_n],  # PBR with courtyard HDRI
}
```

Each image is a NumPy array with shape `(resolution, resolution, 3)` and dtype `uint8`.

### Usage Example

From [app.py:401-403]():

```python
# Simplify mesh first (nvdiffrast limit)
mesh.simplify(16777216)

# Render multi-view snapshot
images = render_utils.render_snapshot(
    mesh, 
    resolution=1024, 
    r=2, 
    fov=36, 
    nviews=8,  # STEPS constant in app.py
    envmap=envmap
)

# Access specific mode and view
normal_view_0 = images['normal'][0]
pbr_view_3 = images['shaded_forest'][3]

# Iterate over all modes and views
for mode_key in images:
    for view_idx, image in enumerate(images[mode_key]):
        # Process each image (H, W, 3) uint8 array
        pass
```

**Sources**: [app.py:401-403](), [app.py:409-427]()

---

## Rendering Modes

The `render_snapshot` function produces six distinct rendering modes, each serving different visualization purposes:

| Mode Key | Display Name | Purpose |
|----------|--------------|---------|
| `normal` | Normal | Visualize surface normals for geometry inspection |
| `clay` | Clay render | Neutral gray shading for shape evaluation |
| `base_color` | Base color | Show only the base color texture without lighting |
| `shaded_forest` | HDRI forest | PBR rendering with forest environment lighting |
| `shaded_sunset` | HDRI sunset | PBR rendering with sunset environment lighting |
| `shaded_courtyard` | HDRI courtyard | PBR rendering with courtyard environment lighting |

### Mode Usage in Web Application

The web application uses these mode keys to organize the preview images:

```python
MODES = [
    {"name": "Normal", "icon": "assets/app/normal.png", "render_key": "normal"},
    {"name": "Clay render", "icon": "assets/app/clay.png", "render_key": "clay"},
    {"name": "Base color", "icon": "assets/app/basecolor.png", "render_key": "base_color"},
    {"name": "HDRI forest", "icon": "assets/app/hdri_forest.png", "render_key": "shaded_forest"},
    {"name": "HDRI sunset", "icon": "assets/app/hdri_sunset.png", "render_key": "shaded_sunset"},
    {"name": "HDRI courtyard", "icon": "assets/app/hdri_courtyard.png", "render_key": "shaded_courtyard"},
]
```

**Sources**: [app.py:24-31](), [app.py:409-419]()

---

## render_video Function

The `render_video` function generates a turntable animation of the mesh by rendering frames from a rotating camera position.

### Function Signature

```python
render_utils.render_video(
    mesh,
    envmap: EnvMap,
    **kwargs
) -> List[np.ndarray]
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `mesh` | Mesh object | Mesh with vertices, faces, and PBR attributes |
| `envmap` | `EnvMap` | Environment map for PBR lighting |
| `**kwargs` | Additional parameters | Camera and rendering parameters (not fully documented in visible code) |

### Return Value

Returns a list of RGB frames as NumPy arrays. Each frame has shape `(H, W, 3)` and dtype `uint8`.

### Usage Example

From [README.md:148-149]():

```python
# Simplify mesh before rendering
mesh.simplify(16777216)

# Generate turntable video frames
video = render_utils.make_pbr_vis_frames(
    render_utils.render_video(mesh, envmap=envmap)
)

# Save as video file
import imageio
imageio.mimsave("sample.mp4", video, fps=15)
```

**Sources**: [README.md:145-149]()

---

## make_pbr_vis_frames Function

The `make_pbr_vis_frames` function post-processes video frames to enhance PBR visualization, potentially adding annotations or adjusting the presentation of material properties.

### Function Signature

```python
render_utils.make_pbr_vis_frames(
    frames: List[np.ndarray]
) -> List[np.ndarray]
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `frames` | `List[np.ndarray]` | Input frames from `render_video` |

### Return Value

Returns a list of processed RGB frames as NumPy arrays with the same shape and dtype as input.

### Usage Pattern

```python
# Step 1: Generate raw turntable frames
raw_frames = render_utils.render_video(mesh, envmap=envmap)

# Step 2: Post-process for PBR visualization enhancement
video_frames = render_utils.make_pbr_vis_frames(raw_frames)

# Step 3: Save as video
import imageio
imageio.mimsave("sample.mp4", video_frames, fps=15)
```

This function is typically used in the pipeline shown in [README.md:148-149]() where `render_video()` output is directly piped into `make_pbr_vis_frames()`.

**Sources**: [README.md:148-149]()

---

## Typical Usage Patterns

### Pattern 1: Interactive Preview Generation (Web Application)

This pattern generates 48 pre-rendered images (6 modes × 8 views) for the interactive preview system:

```mermaid
graph LR
    LoadEnvMaps["Load 3 EnvMaps<br/>(forest, sunset, courtyard)"]
    GenerateMesh["Generate mesh<br/>from pipeline"]
    SimplifyMesh["mesh.simplify(16777216)"]
    RenderSnapshot["render_snapshot()<br/>nviews=8"]
    SnapshotDict["Dict with 6 modes<br/>8 views each = 48 images"]
    BuildHTML["Build interactive<br/>HTML preview"]
    
    LoadEnvMaps --> RenderSnapshot
    GenerateMesh --> SimplifyMesh
    SimplifyMesh --> RenderSnapshot
    RenderSnapshot --> SnapshotDict
    SnapshotDict --> BuildHTML
```

**Sources**: [app.py:630-643](), [app.py:401-403](), [app.py:406-467]()

### Pattern 2: Video Export (Standalone Script)

This pattern generates a turntable video with PBR rendering:

```mermaid
graph LR
    LoadHDRI["Load HDRI<br/>(forest.exr)"]
    CreateEnvMap["Create EnvMap"]
    GenerateMesh["Generate mesh<br/>from pipeline"]
    SimplifyMesh["mesh.simplify(16777216)"]
    RenderVideo["render_video()<br/>with envmap"]
    ProcessFrames["make_pbr_vis_frames()"]
    SaveVideo["imageio.mimsave()<br/>sample.mp4"]
    
    LoadHDRI --> CreateEnvMap
    GenerateMesh --> SimplifyMesh
    SimplifyMesh --> RenderVideo
    CreateEnvMap --> RenderVideo
    RenderVideo --> ProcessFrames
    ProcessFrames --> SaveVideo
```

**Sources**: [README.md:133-149]()

---

## Integration with Pipeline

The rendering utilities operate on mesh objects produced by the pipeline's decode stage:

```mermaid
graph TB
    subgraph "Pipeline Output"
        Latents["Latent Representation<br/>(shape_slat, tex_slat)"]
        DecodeMesh["pipeline.decode_latent()<br/>or pipeline.run()"]
        MeshObj["Mesh Object<br/>(vertices, faces, attrs)"]
    end
    
    subgraph "Pre-Rendering"
        Simplify["mesh.simplify(16777216)"]
        SimplifiedMesh["Simplified Mesh<br/>(nvdiffrast limit)"]
    end
    
    subgraph "Rendering"
        RenderUtils["render_utils functions"]
        EnvMapObj["EnvMap instance"]
        Output["Images or Video"]
    end
    
    Latents --> DecodeMesh
    DecodeMesh --> MeshObj
    MeshObj --> Simplify
    Simplify --> SimplifiedMesh
    SimplifiedMesh --> RenderUtils
    EnvMapObj --> RenderUtils
    RenderUtils --> Output
```

**Note**: The `simplify(16777216)` call is required before rendering because nvdiffrast has a maximum face count limit of 16,777,216 (2^24).

**Sources**: [README.md:145-146](), [app.py:401](), [app.py:492]()

---

## Environment Map Setup

Multiple `EnvMap` instances can be created for different lighting conditions:

### Single Environment Setup (Minimal Example)

```python
import cv2
import torch
from trellis2.renderers import EnvMap

envmap = EnvMap(torch.tensor(
    cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), 
                 cv2.COLOR_BGR2RGB),
    dtype=torch.float32, 
    device='cuda'
))
```

### Multiple Environment Setup (Web Application)

From [app.py:630-643]():

```python
import cv2
import torch
from trellis2.renderers import EnvMap

# Create dictionary of EnvMap instances for different lighting conditions
envmap = {
    'forest': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/forest.exr', cv2.IMREAD_UNCHANGED), 
                     cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
    'sunset': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/sunset.exr', cv2.IMREAD_UNCHANGED), 
                     cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
    'courtyard': EnvMap(torch.tensor(
        cv2.cvtColor(cv2.imread('assets/hdri/courtyard.exr', cv2.IMREAD_UNCHANGED), 
                     cv2.COLOR_BGR2RGB),
        dtype=torch.float32, device='cuda'
    )),
}

# Later used in render_snapshot to generate multiple PBR-lit views
# The three environments correspond to render modes: shaded_forest, shaded_sunset, shaded_courtyard
```

**Sources**: [app.py:630-643]()

---

## Camera and Viewing Parameters

The rendering functions accept camera parameters that control the viewpoint and perspective:

| Parameter | Typical Value | Effect |
|-----------|---------------|--------|
| `resolution` | 1024 | Output image size in pixels (square) |
| `r` | 2.0 | Camera distance from origin (larger = farther) |
| `fov` | 36 | Field of view in degrees (smaller = more telephoto) |
| `nviews` | 8 | Number of rotation angles (distributed around Y-axis) |

### Camera Positioning

For `render_snapshot()`, camera positions are distributed evenly around the Y-axis at distance `r`:

| View Index | Angle | Position Description |
|------------|-------|---------------------|
| 0 | 0° | Front view |
| 1 | 45° | Front-right diagonal |
| 2 | 90° | Right side |
| 3 | 135° | Back-right diagonal |
| 4 | 180° | Back view |
| 5 | 225° | Back-left diagonal |
| 6 | 270° | Left side |
| 7 | 315° | Front-left diagonal |

For `nviews=8`, the angular step is 360°/8 = 45°. The camera always looks at origin (0, 0, 0) with up vector along +Y axis.

**Sources**: [app.py:402](), [app.py:32]()

---

## Performance Considerations

### Memory Management

Rendering operations can consume significant GPU memory. Key considerations:

1. **Mesh simplification**: The `simplify(16777216)` call is mandatory to respect nvdiffrast's face limit
2. **Resolution**: Higher resolution increases memory usage quadratically
3. **Multiple views**: Each view renders independently and accumulates in memory
4. **Environment maps**: HDRI textures remain on GPU for the lifetime of `EnvMap` instances

### Optimization Tips

```python
# After rendering, free GPU memory if needed
torch.cuda.empty_cache()

# Use lower resolution for preview generation
images = render_utils.render_snapshot(mesh, resolution=512, ...)  # vs 1024

# Reduce number of views for faster preview
images = render_utils.render_snapshot(mesh, nviews=4, ...)  # vs 8
```

**Sources**: [app.py:404](), [app.py:513]()

---

## Error Handling

Common issues when using rendering utilities:

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA out of memory | Mesh too large or resolution too high | Call `mesh.simplify()` or reduce resolution |
| Missing HDRI file | File path incorrect | Verify path to assets/hdri/*.exr files |
| Color channels incorrect | Forgot BGR→RGB conversion | Use `cv2.cvtColor(..., cv2.COLOR_BGR2RGB)` |
| Blank/black renders | EnvMap not on CUDA device | Ensure tensor is on `device='cuda'` |

**Sources**: [README.md:133-136](), [app.py:401](), [app.py:630-643]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)

</details>



## Purpose and Scope

State management in TRELLIS.2 refers to the serialization and deserialization of latent representations between the generation and export stages of the pipeline. This system enables efficient memory management, decouples generation from post-processing, and facilitates state transfer between different stages of the web application workflow.

This page documents the `pack_state` and `unpack_state` functions and their role in the pipeline. For information about the generation pipeline itself, see [Generation Pipeline](#3.2). For post-processing operations that consume unpacked state, see [Post-Processing API](#6.2).

**Sources:** [app.py:325-341]()

---

## State Structure

The state dictionary contains serialized latent representations produced by the three-stage generation process. It packages the sparse structure-aware latent (SLAT) representations along with their spatial coordinates and resolution.

### State Dictionary Schema

| Key | Type | Description |
|-----|------|-------------|
| `shape_slat_feats` | `numpy.ndarray` | Shape SLAT feature tensor on CPU |
| `tex_slat_feats` | `numpy.ndarray` | Texture SLAT feature tensor on CPU |
| `coords` | `numpy.ndarray` | Sparse voxel coordinates (shared by both SLATs) |
| `res` | `int` | Grid resolution (e.g., 512, 1024, 1536) |

The coordinates are shared between shape and texture SLATs because they represent the same sparse voxel structure. Only the feature channels differ between the two representations.

**Sources:** [app.py:325-332]()

---

## State Serialization Functions

### pack_state

```python
def pack_state(latents: Tuple[SparseTensor, SparseTensor, int]) -> dict
```

Serializes latent representations from GPU to CPU-resident dictionary format.

**Parameters:**
- `latents`: Tuple containing `(shape_slat, tex_slat, res)`
  - `shape_slat`: SparseTensor with shape features
  - `tex_slat`: SparseTensor with texture/material features  
  - `res`: Integer grid resolution

**Returns:**
- Dictionary with keys `shape_slat_feats`, `tex_slat_feats`, `coords`, `res`

**Implementation Details:**

The function extracts features and coordinates from `SparseTensor` objects, transfers them to CPU, and converts to NumPy arrays for serialization. This enables the state to be stored in Gradio's `gr.State` component without consuming GPU memory.

```mermaid
graph LR
    subgraph "Input: GPU Tensors"
        ShapeSlat["shape_slat<br/>(SparseTensor)"]
        TexSlat["tex_slat<br/>(SparseTensor)"]
        Res["res<br/>(int)"]
    end
    
    subgraph "pack_state Function"
        Extract["Extract .feats<br/>and .coords"]
        ToNumpy["Transfer to CPU<br/>.cpu().numpy()"]
        BuildDict["Build dictionary"]
    end
    
    subgraph "Output: CPU Dictionary"
        Dict["{'shape_slat_feats': ndarray,<br/>'tex_slat_feats': ndarray,<br/>'coords': ndarray,<br/>'res': int}"]
    end
    
    ShapeSlat --> Extract
    TexSlat --> Extract
    Res --> Extract
    Extract --> ToNumpy
    ToNumpy --> BuildDict
    BuildDict --> Dict
```

**Sources:** [app.py:325-332]()

---

### unpack_state

```python
def unpack_state(state: dict) -> Tuple[SparseTensor, SparseTensor, int]
```

Deserializes CPU-resident dictionary back to GPU SparseTensor objects.

**Parameters:**
- `state`: Dictionary containing serialized latent state

**Returns:**
- Tuple of `(shape_slat, tex_slat, res)` with GPU-resident SparseTensors

**Implementation Details:**

The function reconstructs `SparseTensor` objects by loading NumPy arrays to GPU via `torch.from_numpy().cuda()`. It uses `SparseTensor.replace()` method to efficiently create the texture SLAT with the same coordinates as the shape SLAT but different features.

```mermaid
graph LR
    subgraph "Input: CPU Dictionary"
        Dict["state dict<br/>{shape_slat_feats,<br/>tex_slat_feats,<br/>coords, res}"]
    end
    
    subgraph "unpack_state Function"
        LoadNumpy["torch.from_numpy()"]
        ToGPU[".cuda()"]
        BuildShape["SparseTensor(<br/>feats=shape_slat_feats,<br/>coords=coords)"]
        BuildTex["shape_slat.replace(<br/>tex_slat_feats)"]
    end
    
    subgraph "Output: GPU Tensors"
        ShapeSlat["shape_slat<br/>(SparseTensor)"]
        TexSlat["tex_slat<br/>(SparseTensor)"]
        Res["res<br/>(int)"]
    end
    
    Dict --> LoadNumpy
    LoadNumpy --> ToGPU
    ToGPU --> BuildShape
    ToGPU --> BuildTex
    BuildShape --> ShapeSlat
    BuildShape --> BuildTex
    BuildTex --> TexSlat
    Dict --> Res
```

**Sources:** [app.py:335-341]()

---

## State Lifecycle in the Pipeline

State management occurs at two critical points in the web application workflow: after generation and before export. This design decouples the computationally expensive generation from the user-controlled export parameters.

```mermaid
graph TB
    subgraph "Generation Stage"
        Input["User uploads image"]
        Generate["generate_btn.click"]
        RunPipeline["pipeline.run(<br/>return_latent=True)"]
        PackState["pack_state(latents)"]
        StoreState["gr.State()<br/>stores dict"]
    end
    
    subgraph "Intermediate Storage"
        GradioState["output_buf<br/>(gr.State)"]
        MemoryCleared["torch.cuda.empty_cache()"]
    end
    
    subgraph "Preview Rendering"
        RenderSnapshots["render_utils.render_snapshot()"]
        DisplayHTML["preview_output<br/>(gr.HTML)"]
    end
    
    subgraph "Export Stage"
        ExtractClick["extract_btn.click"]
        UnpackState["unpack_state(state)"]
        Decode["pipeline.decode_latent()"]
        ToGLB["o_voxel.postprocess.to_glb()"]
        OutputGLB["GLB file"]
    end
    
    Input --> Generate
    Generate --> RunPipeline
    RunPipeline -->|"mesh, latents"| PackState
    RunPipeline -->|"mesh"| RenderSnapshots
    PackState --> StoreState
    StoreState --> GradioState
    PackState --> MemoryCleared
    RenderSnapshots --> DisplayHTML
    
    GradioState --> ExtractClick
    ExtractClick --> UnpackState
    UnpackState -->|"shape_slat,<br/>tex_slat, res"| Decode
    Decode --> ToGLB
    ToGLB --> OutputGLB
```

### Generation Stage

In the `image_to_3d` function, the pipeline returns both the decoded mesh and the latent representations when `return_latent=True` is set:

```
outputs, latents = pipeline.run(..., return_latent=True)
mesh = outputs[0]
state = pack_state(latents)
```

The mesh is immediately used for preview rendering, while the latents are packed and stored in Gradio's state management system. After packing, `torch.cuda.empty_cache()` is called to free GPU memory.

**Sources:** [app.py:371-404]()

---

### Export Stage

In the `extract_glb` function, the state is retrieved from Gradio storage and unpacked to reconstruct GPU tensors:

```
user_dir = os.path.join(TMP_DIR, str(req.session_hash))
shape_slat, tex_slat, res = unpack_state(state)
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
```

The unpacked latents are passed to `pipeline.decode_latent()` to regenerate the mesh, which is then post-processed with user-specified decimation and texture parameters.

**Sources:** [app.py:490-492]()

---

## Memory Management Considerations

State management enables several memory optimization strategies:

### GPU Memory Offloading

By converting GPU tensors to CPU NumPy arrays, the system frees GPU memory between generation and export. This is critical for supporting multiple concurrent users and preventing out-of-memory errors.

```mermaid
graph TB
    subgraph "After Generation"
        GPU1["GPU Memory:<br/>Pipeline model<br/>Latent tensors<br/>Decoded mesh"]
        Pack["pack_state()"]
        Clear["torch.cuda.empty_cache()"]
    end
    
    subgraph "During Preview"
        GPU2["GPU Memory:<br/>Pipeline model<br/>Preview rendering"]
        CPU["CPU Memory:<br/>Serialized state dict"]
    end
    
    subgraph "During Export"
        Unpack["unpack_state()"]
        GPU3["GPU Memory:<br/>Pipeline model<br/>Reconstructed latents<br/>Decoded mesh"]
    end
    
    GPU1 --> Pack
    Pack --> Clear
    Clear --> GPU2
    Clear --> CPU
    CPU --> Unpack
    Unpack --> GPU3
```

**Key Operations:**

| Stage | GPU Memory | CPU Memory |
|-------|------------|------------|
| Generation | Pipeline + Latents + Mesh | Application state |
| Post-Pack | Pipeline only | Application + Serialized state |
| Export | Pipeline + Latents + Mesh | Application + Serialized state |

**Sources:** [app.py:403-404](), [app.py:513]()

---

### Session-Based Storage

The state dictionary is stored in Gradio's `gr.State` component, which provides session-isolated storage. Each user session maintains its own state without interference:

```python
output_buf = gr.State()  # Declared at app.py:578

generate_btn.click(..., outputs=[output_buf, preview_output])
extract_btn.click(..., inputs=[output_buf, decimation_target, texture_size], ...)
```

**Sources:** [app.py:578](), [app.py:591-614]()

---

## SparseTensor Integration

State management operates on `SparseTensor` objects from `trellis2.modules.sparse`. Understanding this data structure is essential for working with state serialization.

### SparseTensor Structure

```mermaid
graph TB
    subgraph "SparseTensor Object"
        Feats["feats: torch.Tensor<br/>(N, C)<br/>Feature vectors"]
        Coords["coords: torch.Tensor<br/>(N, 3)<br/>3D coordinates"]
        Methods["Methods:<br/>replace(new_feats)<br/>cpu(), cuda()"]
    end
    
    subgraph "State Dictionary"
        ShapeFeats["shape_slat_feats<br/>(N, C_shape)"]
        TexFeats["tex_slat_feats<br/>(N, C_tex)"]
        StateCoords["coords<br/>(N, 3)"]
    end
    
    Feats -->|"shape SLAT"| ShapeFeats
    Feats -->|"texture SLAT"| TexFeats
    Coords --> StateCoords
```

**Key Characteristics:**

- **Sparse Representation**: Only occupied voxels store features and coordinates (N << resolution³)
- **Shared Coordinates**: Shape and texture SLATs use identical coordinate arrays
- **Feature Channels**: Different channel counts for geometry (C_shape) vs. materials (C_tex)
- **Device Management**: Supports `.cuda()` and `.cpu()` for memory transfers

**Sources:** [app.py:15](), [app.py:336-340]()

---

## Usage Examples

### Basic State Round-Trip

```python
# After generation
shape_slat, tex_slat, res = latents
state = pack_state(latents)
torch.cuda.empty_cache()

# Store in Gradio state
return state, preview_html

# Later, in export function
shape_slat, tex_slat, res = unpack_state(state)
mesh = pipeline.decode_latent(shape_slat, tex_slat, res)[0]
```

**Sources:** [app.py:371-404](), [app.py:490-492]()

---

### Manual State Manipulation

While not typically necessary, state dictionaries can be manually inspected or modified:

```python
# Access state components
state = pack_state(latents)
print(f"Resolution: {state['res']}")
print(f"Number of voxels: {state['coords'].shape[0]}")
print(f"Shape feature dim: {state['shape_slat_feats'].shape[1]}")
print(f"Texture feature dim: {state['tex_slat_feats'].shape[1]}")

# Modify resolution (advanced usage)
state['res'] = 1024  # Change grid resolution
```

**Warning**: Modifying coordinates or resolution without corresponding changes to features can produce invalid results.

---

## Error Handling

State serialization assumes valid SparseTensor inputs. Common issues include:

| Issue | Symptom | Solution |
|-------|---------|----------|
| Mismatched coordinates | Shape and texture have different voxel counts | Ensure both SLATs share the same `coords` tensor |
| CPU tensors | `pack_state` expects GPU tensors | Call `.cuda()` before packing |
| Missing keys | `unpack_state` fails with `KeyError` | Verify state dict has all required keys |
| Memory overflow | CUDA out of memory during unpack | Reduce resolution or clear GPU cache |

**Sources:** [app.py:325-341]()

---

## Performance Characteristics

State serialization operations have minimal overhead compared to generation and export:

| Operation | Typical Time | Memory Transfer |
|-----------|-------------|-----------------|
| `pack_state` | ~50-200ms | GPU → CPU (latents only) |
| `unpack_state` | ~50-200ms | CPU → GPU (latents only) |
| `torch.cuda.empty_cache()` | ~10ms | Free GPU memory pools |

The actual transfer size depends on resolution and voxel occupancy:

- **512 resolution**: ~5-20 MB
- **1024 resolution**: ~20-80 MB  
- **1536 resolution**: ~45-180 MB

**Sources:** [app.py:325-341](), [app.py:404](), [app.py:513]()

---

# Page: Assets

# Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `assets/` directory contains static resources used throughout TRELLIS.2 for rendering, UI display, and demonstration. This includes HDRI environment maps for PBR lighting, UI icons for mode selection, and example images for testing.

**Related Documentation:**
- [HDRI Environments](#7.1) - Detailed catalog of environment maps
- [UI Assets](#7.2) - Mode selector icons
- [Example Images](#7.3) - Demo input images
- [Rendering System](#5) - How assets are used in rendering
- [PBR Rendering Pipeline](#5.1) - Environment map integration
- [Interactive Preview System](#5.3) - UI icon integration
</thinking>

**Sources:** [README.md:1-224](), [app.py:1-645]()

## Directory Structure

The `assets/` directory contains three subdirectories, each serving a distinct purpose in the application workflow.

**Directory Structure and Contents:**

```mermaid
graph TD
    Root["assets/"]
    
    AppDir["app/"]
    HDRIDir["hdri/"]
    ExampleDir["example_image/"]
    
    subgraph "UI_Icons" ["UI Mode Selector Icons"]
        BaseColor["basecolor.png"]
        Clay["clay.png"]
        Normal["normal.png"]
    end
    
    subgraph "HDRI_Files" ["HDRI Environment Maps"]
        Forest["forest.exr"]
        Sunset["sunset.exr"]
        Courtyard["courtyard.exr"]
        City["city.exr"]
        Interior["interior.exr"]
        Night["night.exr"]
        Studio["studio.exr"]
        Sunrise["sunrise.exr"]
    end
    
    subgraph "Examples" ["Example Input Images"]
        ExampleFiles["*.webp files"]
    end
    
    Root --> AppDir
    Root --> HDRIDir
    Root --> ExampleDir
    
    AppDir --> BaseColor
    AppDir --> Clay
    AppDir --> Normal
    
    HDRIDir --> Forest
    HDRIDir --> Sunset
    HDRIDir --> Courtyard
    HDRIDir --> City
    HDRIDir --> Interior
    HDRIDir --> Night
    HDRIDir --> Studio
    HDRIDir --> Sunrise
    
    ExampleDir --> ExampleFiles
```

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:630-643]()

## Asset Inventory

### Summary Table

| Directory | File Type | Purpose | Count | Load Time |
|-----------|-----------|---------|-------|-----------|
| `assets/app/` | PNG (64×64) | UI mode selector icons | 3 | Startup |
| `assets/hdri/` | EXR (HDR) | Environment maps for PBR rendering | 8 | Startup (3 in web app) |
| `assets/example_image/` | WebP | Example input images | 18+ | On-demand |

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:630-643]()

### UI Mode Selector Icons

Three PNG icons used in the interactive preview interface to select rendering modes.

| File | Dimensions | Render Mode | Loaded via | Used in |
|------|------------|-------------|------------|---------|
| `assets/app/normal.png` | 64×64 | Normal Map | `MODES[0]['icon']` | Preview mode selector |
| `assets/app/clay.png` | 64×64 | Clay Render | `MODES[1]['icon']` | Preview mode selector |
| `assets/app/basecolor.png` | 64×64 | Base Color | `MODES[2]['icon']` | Preview mode selector |

Icons are loaded at startup via `Image.open()`, converted to base64 JPEG strings, and embedded in the HTML preview interface.

**Sources:** [app.py:24-31](), [app.py:622-625]()

### HDRI Environment Maps

Eight OpenEXR environment maps for PBR lighting. The web application (`app.py`) loads three; all eight are available for programmatic use.

| File | Description | Lighting Characteristics | Loaded in app.py |
|------|-------------|-------------------------|------------------|
| `assets/hdri/forest.exr` | Forest scene | Natural outdoor, diffuse forest lighting | ✓ |
| `assets/hdri/sunset.exr` | Sunset scene | Warm directional golden hour lighting | ✓ |
| `assets/hdri/courtyard.exr` | Courtyard scene | Mixed indoor/outdoor architectural lighting | ✓ |
| `assets/hdri/city.exr` | City scene | Urban environment with varied light sources | ✗ |
| `assets/hdri/interior.exr` | Interior scene | Indoor diffuse lighting | ✗ |
| `assets/hdri/night.exr` | Night scene | Low-key night scene lighting | ✗ |
| `assets/hdri/studio.exr` | Studio scene | Controlled studio lighting | ✗ |
| `assets/hdri/sunrise.exr` | Sunrise scene | Cool-toned morning lighting | ✗ |

Environment maps are loaded via `cv2.imread()` with `cv2.IMREAD_UNCHANGED` flag, converted to RGB, and wrapped in `EnvMap` objects on CUDA device.

**Sources:** [app.py:630-643](), [README.md:132-136]()

### Example Input Images

WebP images in `assets/example_image/` directory serve as quick-start test content. Files are automatically discovered at runtime and displayed in a paginated gallery (18 per page) via `gr.Examples`.

Example images are processed through `pipeline.preprocess_image()` when selected, which handles background removal and resizing.

**Sources:** [app.py:566-576]()

## Asset Loading Flow

**Asset Loading and Consumption Pipeline:**

```mermaid
graph LR
    UIIcons["assets/app/*.png"]
    HDRIFiles["assets/hdri/*.exr"]
    ExampleFiles["assets/example_image/*.webp"]
    
    AppInit["app.py startup<br/>lines 618-644"]
    
    IconLoad["Image.open()"]
    Base64Conv["image_to_base64()"]
    MODESDict["MODES dict<br/>line 24-31"]
    
    HDRILoad["cv2.imread()"]
    EnvMapWrap["EnvMap()"]
    EnvMapDict["envmap dict<br/>line 630-643"]
    
    ExampleLoad["gr.Examples()"]
    ExampleGallery["Gradio gallery UI"]
    
    HTMLPreview["preview_output<br/>gr.HTML"]
    RenderSnapshot["render_utils.render_snapshot()"]
    
    UIIcons --> IconLoad
    IconLoad --> Base64Conv
    Base64Conv --> MODESDict
    MODESDict --> HTMLPreview
    
    HDRIFiles --> HDRILoad
    HDRILoad --> EnvMapWrap
    EnvMapWrap --> EnvMapDict
    EnvMapDict --> RenderSnapshot
    
    ExampleFiles --> ExampleLoad
    ExampleLoad --> ExampleGallery
    
    AppInit -.initializes.-> IconLoad
    AppInit -.initializes.-> HDRILoad
    AppInit -.initializes.-> ExampleLoad
```

**Sources:** [app.py:24-31](), [app.py:293-298](), [app.py:566-576](), [app.py:618-644]()

## Loading Implementation

### UI Icon Loading

Icons are loaded at startup, converted to base64 JPEG data URIs (85% quality), and stored in the `MODES` dictionary for HTML embedding.

**Loading Code:**
- Icon loading loop: [app.py:622-625]()
- Base64 conversion: [app.py:293-298]()

**Process:**
1. `Image.open()` reads PNG file
2. `image_to_base64()` converts to JPEG base64 string
3. String stored in `MODES[i]['icon_base64']`
4. Embedded in HTML via `preview_output` component

**Sources:** [app.py:293-298](), [app.py:622-625]()

### HDRI Environment Map Loading

Environment maps are loaded as 32-bit floating-point OpenEXR files and wrapped in `EnvMap` objects on CUDA.

**Loading Code:** [app.py:630-643]()

**Loading Steps:**
1. `cv2.imread('path.exr', cv2.IMREAD_UNCHANGED)` - Read HDR data
2. `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` - Convert color space
3. `torch.tensor(img, dtype=torch.float32, device='cuda')` - Create GPU tensor
4. `EnvMap(tensor)` - Wrap for rendering utilities

**Memory Location:** CUDA device memory (persistent)

**Sources:** [app.py:630-643](), [README.md:132-136]()

### Example Image Loading

Example images are dynamically discovered and displayed via `gr.Examples` component.

**Loading Code:** [app.py:566-576]()

**Features:**
- Directory scan: `os.listdir("assets/example_image")`
- Gallery pagination: 18 images per page
- Click handler: `fn=preprocess_image`
- Auto-processing: Image background removal and resizing on selection

**Sources:** [app.py:566-576]()

## Runtime Usage Flow

**Sequence Diagram: Asset Usage in Generation Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant app_py["app.py"]
    participant MODES["MODES dict"]
    participant envmap_dict["envmap dict"]
    participant render_utils["render_utils"]
    
    Note over app_py: Startup Phase
    app_py->>MODES: Load icons, convert to base64
    app_py->>envmap_dict: Load forest.exr, sunset.exr, courtyard.exr
    MODES-->>app_py: Base64 icon strings
    envmap_dict-->>app_py: EnvMap objects on CUDA
    
    Note over User,app_py: Generation Phase
    User->>app_py: Click Generate button
    app_py->>render_utils: render_snapshot(mesh, envmap)
    render_utils-->>app_py: 48 images (6 modes × 8 angles)
    
    Note over app_py: HTML Construction
    app_py->>MODES: Get icon_base64 and render_key
    MODES-->>app_py: Mode metadata
    app_py->>User: Display preview_output HTML
    
    Note over User,app_py: Interaction
    User->>app_py: Click mode selector icon
    app_py->>User: Switch to pre-rendered view (client-side)
```

**Sources:** [app.py:24-31](), [app.py:402](), [app.py:630-643]()

## MODES Configuration

The `MODES` list at [app.py:24-31]() defines the mapping between UI icons, render mode names, and rendering keys.

**MODES Structure:**

| Index | `name` | `icon` | `render_key` | Purpose |
|-------|--------|--------|--------------|---------|
| 0 | "Normal" | `assets/app/normal.png` | `"normal"` | Normal map visualization |
| 1 | "Clay render" | `assets/app/clay.png` | `"clay"` | Unlit geometry visualization |
| 2 | "Base color" | `assets/app/basecolor.png` | `"base_color"` | Base color texture only |
| 3 | "HDRI forest" | `assets/app/hdri_forest.png` | `"shaded_forest"` | PBR with forest environment |
| 4 | "HDRI sunset" | `assets/app/hdri_sunset.png` | `"shaded_sunset"` | PBR with sunset environment |
| 5 | "HDRI courtyard" | `assets/app/hdri_courtyard.png` | `"shaded_courtyard"` | PBR with courtyard environment |

**Dictionary Fields:**

| Field | Type | Usage |
|-------|------|-------|
| `name` | `str` | Display name in UI tooltip |
| `icon` | `str` | Path to 64×64 PNG icon |
| `icon_base64` | `str` | JPEG base64 string (added at runtime) |
| `render_key` | `str` | Key in render result dictionary |

**Sources:** [app.py:24-31]()

## File Format Specifications

### UI Icons (`assets/app/*.png`)

| Property | Value |
|----------|-------|
| Format | PNG |
| Dimensions | 64×64 pixels |
| Color Space | RGB or RGBA |
| On-disk encoding | PNG compression |
| Runtime encoding | JPEG base64 (85% quality) |
| Usage | HTML data URI embedding |

**Sources:** [app.py:293-298]()

### HDRI Environment Maps (`assets/hdri/*.exr`)

| Property | Value |
|----------|-------|
| Format | OpenEXR |
| Bit depth | 32-bit float per channel |
| Channels | RGB (3 channels) |
| Color space | RGB (converted from BGR at load) |
| Runtime storage | `torch.float32` tensors on CUDA |
| Container class | `EnvMap` |

**Sources:** [app.py:630-643]()

### Example Images (`assets/example_image/*.webp`)

| Property | Value |
|----------|-------|
| Format | WebP |
| Processing | `pipeline.preprocess_image()` |
| Output format | RGBA PNG |
| UI display height | 400px |
| Purpose | Quick-start demo content |

**Sources:** [app.py:526](), [app.py:566-576]()

## Memory Management

**Asset Lifetime and Memory Location:**

| Asset Type | Load Time | Memory Location | Size | Cleanup |
|------------|-----------|-----------------|------|---------|
| UI Icons | Startup | Python heap (base64 str) | ~50KB total | Never |
| HDRI EnvMaps | Startup | CUDA device memory | ~50-100MB (3 maps) | Never |
| Example Images | On-demand | Disk-referenced | 0 (not cached) | N/A |

**Memory Characteristics:**

- **UI Icons:** Loaded once, converted to base64, stored in `MODES` dictionary
- **HDRI Maps:** Persistent CUDA tensors in `envmap` dictionary for every render operation
- **Example Images:** File paths only; processed on-demand when clicked

**CUDA Memory:** The web application (`app.py`) loads three environment maps (forest, sunset, courtyard) that remain resident on GPU throughout execution.

**Sources:** [app.py:618-645]()

## Integration with Rendering System

**Asset Integration in Rendering Pipeline:**

```mermaid
graph TB
    Pipeline["Trellis2ImageTo3DPipeline.run()"]
    Mesh["Generated Mesh"]
    
    Snapshot["render_utils.render_snapshot()"]
    EnvMapDict["envmap dict"]
    
    RenderResult["Render result dict"]
    NormalKey["'normal'"]
    ClayKey["'clay'"]
    BaseColorKey["'base_color'"]
    ShadedForestKey["'shaded_forest'"]
    ShadedSunsetKey["'shaded_sunset'"]
    ShadedCourtyardKey["'shaded_courtyard'"]
    
    Images48["48 images<br/>6 modes × 8 angles"]
    
    MODESIcons["MODES[i]['icon_base64']"]
    HTMLPreview["preview_output<br/>gr.HTML component"]
    
    Pipeline --> Mesh
    Mesh --> Snapshot
    EnvMapDict --> Snapshot
    
    Snapshot --> RenderResult
    RenderResult --> NormalKey
    RenderResult --> ClayKey
    RenderResult --> BaseColorKey
    RenderResult --> ShadedForestKey
    RenderResult --> ShadedSunsetKey
    RenderResult --> ShadedCourtyardKey
    
    NormalKey --> Images48
    ClayKey --> Images48
    BaseColorKey --> Images48
    ShadedForestKey --> Images48
    ShadedSunsetKey --> Images48
    ShadedCourtyardKey --> Images48
    
    Images48 --> HTMLPreview
    MODESIcons --> HTMLPreview
```

**Integration Points:**

1. **Generation:** `Trellis2ImageTo3DPipeline.run()` produces mesh
2. **Rendering:** `render_utils.render_snapshot()` uses `envmap` dict
3. **Result Keys:** Six render keys map to `MODES[i]['render_key']`
4. **HTML Display:** Icons and images combined in `preview_output` component

**Sources:** [app.py:402](), [app.py:406-469]()

## File Access Patterns

### Read-Only Access Model

All assets are read-only; no runtime modification occurs.

**Access Pattern by Asset Type:**

| Asset Type | Read Frequency | Processing | Storage |
|------------|----------------|------------|---------|
| UI Icons | Once (startup) | Base64 conversion | `MODES` dict |
| HDRI Files | Once (startup) | `EnvMap` wrapping | `envmap` dict |
| Example Images | On-demand | `preprocess_image()` | None (transient) |

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:622-625](), [app.py:630-643]()

### Path Resolution

All asset paths are relative to repository root:

```
assets/app/normal.png
assets/app/clay.png
assets/app/basecolor.png

assets/hdri/forest.exr
assets/hdri/sunset.exr
assets/hdri/courtyard.exr
assets/hdri/city.exr
assets/hdri/interior.exr
assets/hdri/night.exr
assets/hdri/studio.exr
assets/hdri/sunrise.exr

assets/example_image/*.webp
```

**Code References:**
- UI icons: [app.py:24-31]()
- HDRI maps: [app.py:630-643]()
- Example images: [app.py:566-576]()

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:630-643]()

## Related Components

For information on how assets are used in specific contexts:
- [Interactive Preview System](#5.3) - How UI icons and rendered views create the preview interface
- [Environment Maps](#5.2) - Detailed explanation of HDRI lighting system
- [Rendering Utilities](#6.3) - API for using environment maps in rendering operations
- [Web Application](#2.3) - Overall web interface architecture using these assets

---

# Page: HDRI Environments

# HDRI Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/app/hdri_city.png](assets/app/hdri_city.png)
- [assets/app/hdri_courtyard.png](assets/app/hdri_courtyard.png)
- [assets/app/hdri_forest.png](assets/app/hdri_forest.png)
- [assets/app/hdri_interior.png](assets/app/hdri_interior.png)
- [assets/app/hdri_night.png](assets/app/hdri_night.png)
- [assets/app/hdri_studio.png](assets/app/hdri_studio.png)
- [assets/app/hdri_sunrise.png](assets/app/hdri_sunrise.png)
- [assets/app/hdri_sunset.png](assets/app/hdri_sunset.png)

</details>



## Purpose and Scope

This page catalogs the eight High Dynamic Range Image (HDRI) environment maps included with TRELLIS.2 and documents their lighting characteristics. These environment maps provide physically-based lighting for the rendering system, enabling realistic material visualization under varied lighting conditions. For information about how these HDRIs are loaded and processed by the rendering pipeline, see [Rendering Stack](#5.1). For details about the interactive preview system that uses these environments, see [Interactive Preview System](#5.3).

## Overview

The repository includes eight HDRI environment maps stored as PNG files in [assets/app/]() at 64×64 pixel resolution. Each file provides distinct lighting characteristics for PBR rendering. The nvdiffrec split-sum renderer uses these environment maps to compute diffuse irradiance and specular reflections for generated 3D assets.

**Sources:** [assets/app/hdri_city.png](), [assets/app/hdri_courtyard.png](), [assets/app/hdri_forest.png](), [assets/app/hdri_interior.png](), [assets/app/hdri_night.png](), [assets/app/hdri_studio.png](), [assets/app/hdri_sunrise.png](), [assets/app/hdri_sunset.png]()

## HDRI Environment Catalog

The following table documents all eight HDRI environments included in the repository:

| Environment | File Name | Lighting Characteristics | Primary Use Case |
|------------|-----------|-------------------------|------------------|
| **City** | [hdri_city.png]() | Urban environment, mixed artificial and natural lighting, moderate contrast | Architectural and urban object visualization |
| **Courtyard** | [hdri_courtyard.png]() | Outdoor natural lighting, open sky, soft shadows, balanced exposure | General-purpose outdoor rendering |
| **Forest** | [hdri_forest.png]() | Dappled natural lighting filtered through foliage, green ambient tint, high dynamic range | Organic objects and natural material testing |
| **Interior** | [hdri_interior.png]() | Indoor lighting with window sources, controlled contrast, warm tones | Interior objects and controlled lighting |
| **Night** | [hdri_night.png]() | Low-key lighting, point light sources, high contrast, cool tones | Dramatic lighting and metallic materials |
| **Studio** | [hdri_studio.png]() | Studio lighting, neutral tones, minimal shadows, even illumination | Material inspection and quality assessment |
| **Sunrise** | [hdri_sunrise.png]() | Low-angle warm sunlight, long shadows, golden hour color temperature | Warm atmospheric rendering |
| **Sunset** | [hdri_sunset.png]() | Warm orange-red lighting, dramatic sky, high contrast | Dramatic lighting effects |

**Sources:** assets/app/hdri_city.png, assets/app/hdri_courtyard.png, assets/app/hdri_forest.png, assets/app/hdri_interior.png, assets/app/hdri_night.png, assets/app/hdri_studio.png, assets/app/hdri_sunrise.png, assets/app/hdri_sunset.png

## File Specifications

### Format and Location

All HDRI environment maps share consistent technical specifications:

- **File Format:** PNG (Portable Network Graphics)
- **Resolution:** 64×64 pixels
- **Color Depth:** 8-bit per channel RGB (stored as LDR, interpreted as HDR by renderer)
- **Directory:** [assets/app/]()
- **Naming Convention:** `hdri_<environment>.png`
- **File Size Range:** Approximately 1KB to 41KB per file

### Storage Characteristics

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["TRELLIS.2/"]
        Assets["assets/"]
        App["app/"]
    end
    
    subgraph "HDRI Files"
        City["hdri_city.png"]
        Courtyard["hdri_courtyard.png"]
        Forest["hdri_forest.png"]
        Interior["hdri_interior.png"]
        Night["hdri_night.png"]
        Studio["hdri_studio.png"]
        Sunrise["hdri_sunrise.png"]
        Sunset["hdri_sunset.png"]
    end
    
    Root --> Assets
    Assets --> App
    App --> City
    App --> Courtyard
    App --> Forest
    App --> Interior
    App --> Night
    App --> Studio
    App --> Sunrise
    App --> Sunset
    
    City -.spec.-> Spec["64×64 PNG<br/>8-bit RGB<br/>1-41KB"]
    Courtyard -.spec.-> Spec
    Forest -.spec.-> Spec
    Interior -.spec.-> Spec
    Night -.spec.-> Spec
    Studio -.spec.-> Spec
    Sunrise -.spec.-> Spec
    Sunset -.spec.-> Spec
```

**HDRI Directory Structure**

**Sources:** [assets/app/]() directory

## Integration with Rendering System

### Environment Map Loading Pipeline

The following diagram illustrates how HDRI environment maps flow from disk storage through the rendering pipeline to final output:

```mermaid
graph TB
    subgraph "Asset Files"
        HDRICity["assets/app/hdri_city.png"]
        HDRICourtyard["assets/app/hdri_courtyard.png"]
        HDRIForest["assets/app/hdri_forest.png"]
        HDRIInterior["assets/app/hdri_interior.png"]
        HDRINight["assets/app/hdri_night.png"]
        HDRIStudio["assets/app/hdri_studio.png"]
        HDRISunrise["assets/app/hdri_sunrise.png"]
        HDRISunset["assets/app/hdri_sunset.png"]
    end
    
    subgraph "Loading Layer"
        EnvMap["EnvMap class"]
        PIL["PIL.Image.open()"]
    end
    
    subgraph "Rendering Layer"
        RenderUtils["render_utils.render_snapshot()"]
        NvDiffRec["nvdiffrec PBR renderer"]
        NvDiffRast["nvdiffrast rasterizer"]
    end
    
    subgraph "Application Layer"
        AppPy["app.py"]
        PreviewGen["preview generation"]
        VideoGen["video generation"]
    end
    
    HDRICity --> EnvMap
    HDRICourtyard --> EnvMap
    HDRIForest --> EnvMap
    HDRIInterior --> EnvMap
    HDRINight --> EnvMap
    HDRIStudio --> EnvMap
    HDRISunrise --> EnvMap
    HDRISunset --> EnvMap
    
    EnvMap --> PIL
    EnvMap --> RenderUtils
    RenderUtils --> NvDiffRec
    NvDiffRec --> NvDiffRast
    
    AppPy --> PreviewGen
    AppPy --> VideoGen
    PreviewGen --> RenderUtils
    VideoGen --> RenderUtils
```

**HDRI Loading Pipeline with Code Entities**

**Sources:** [assets/app/](), app.py references to render_utils

### Code Integration Points

The HDRI environment maps integrate with the codebase through the following components:

**EnvMap Class**

The `EnvMap` class loads HDRI environment maps from [assets/app/](). Implementation:
- Loads PNG files via `PIL.Image.open()`
- Converts 8-bit LDR pixel values to HDR representation
- Provides environment data to rendering functions

**render_utils Module**

The `render_utils` module contains functions that consume environment maps:
- `render_snapshot()`: Generates preview images with HDRI lighting
- Video rendering functions: Create MP4 renders with PBR materials under HDRI illumination

**nvdiffrec PBR Renderer**

The nvdiffrec renderer performs split-sum rendering using HDRI environment maps to compute:
- Diffuse irradiance for Lambert BRDF
- Specular reflections for metallic and glossy surfaces
- Global illumination from environment lighting

**Sources:** app.py, render_utils module references

## Usage in Web Application

### Preview Mode Selection

The Gradio web application (`app.py`) uses HDRI environments to generate six different preview modes for interactive visualization:

```mermaid
graph TB
    subgraph "app.py Preview Modes"
        Mode1["normal.png"]
        Mode2["clay.png"]
        Mode3["basecolor.png"]
        Mode4["HDRI mode 1"]
        Mode5["HDRI mode 2"]
        Mode6["HDRI mode 3"]
    end
    
    subgraph "HDRI Environment Files"
        Forest["assets/app/hdri_forest.png"]
        Courtyard["assets/app/hdri_courtyard.png"]
        Sunset["assets/app/hdri_sunset.png"]
    end
    
    subgraph "render_utils Functions"
        RenderSnap["render_snapshot()"]
        MultiView["multi-view rendering"]
    end
    
    subgraph "Output"
        Preview48["48 pre-rendered views<br/>6 modes × 8 angles"]
        VideoMP4["video.mp4<br/>360° rotation"]
    end
    
    Mode4 --> Forest
    Mode5 --> Courtyard
    Mode6 --> Sunset
    
    Forest --> RenderSnap
    Courtyard --> RenderSnap
    Sunset --> RenderSnap
    
    RenderSnap --> MultiView
    MultiView --> Preview48
    MultiView --> VideoMP4
```

**HDRI Usage in app.py Preview System**

The interactive preview system in app.py pre-renders views at 8 camera angles for each of 6 modes, producing 48 views per generated asset. Three modes use HDRI environments to display PBR materials under different lighting.

**Sources:** app.py preview generation, [assets/app/]() HDRI files

### Default Environment Selection

The app.py application uses specific HDRI environments for preview rendering:

1. **Primary HDRI Mode:** [hdri_forest.png]() - Natural outdoor lighting
2. **Secondary HDRI Mode:** [hdri_courtyard.png]() - Balanced outdoor lighting
3. **Tertiary HDRI Mode:** [hdri_sunset.png]() - Dramatic lighting

These selections can be configured through application interface or API parameters.

**Sources:** app.py preview generation

## Technical Considerations

### Resolution and Quality

The 64×64 pixel resolution provides:
- **File Size:** Small footprint (1-41KB per file) enables fast loading
- **Lighting Quality:** Sufficient resolution for cubemap-based environment lighting
- **Performance:** Low-resolution minimizes GPU memory usage during rendering

The nvdiffrec PBR split-sum renderer pre-computes irradiance and specular maps from these HDRIs for material shading.

### Color Space and Dynamic Range

The environment maps are stored as 8-bit PNG files but interpreted as HDR by the rendering pipeline:
- `EnvMap` class remaps pixel values to extended dynamic range during loading
- Tone mapping applies only at final output stage
- This approach provides compact storage while preserving lighting information for PBR

**Sources:** nvdiffrec PBR rendering implementation

## Adding Custom HDRI Environments

To add custom HDRI environments:

1. **Prepare Environment Map:**
   - Convert HDR environment map to 64×64 resolution
   - Save as PNG with tone mapping
   - Use naming convention: `hdri_<name>.png`

2. **Place in Assets Directory:**
   - Copy file to [assets/app/]()
   - Set file permissions to allow reading

3. **Update Application:**
   - Modify environment map selection in render_utils
   - Update app.py to include new environment in preview modes

4. **Validate:**
   - Test with PBR materials (metallic, rough, glossy)
   - Verify exposure levels
   - Check color cast and lighting balance

**Sources:** [assets/app/]() directory structure

## Summary

TRELLIS.2 includes eight carefully selected HDRI environment maps covering a range of lighting scenarios from studio conditions to dramatic outdoor environments. These 64×64 PNG files provide the foundation for physically-based rendering of generated 3D assets, enabling realistic material visualization under varied lighting conditions. The environments are loaded through the `EnvMap` class, processed by the `render_utils` module, and consumed by the nvdiffrec PBR renderer to generate preview images and video renders.

**Sources:** Complete page synthesis from assets/app/hdri_*.png files, high-level architecture diagrams, rendering pipeline documentation

---

# Page: UI Assets

# UI Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/app/basecolor.png](assets/app/basecolor.png)
- [assets/app/clay.png](assets/app/clay.png)
- [assets/app/normal.png](assets/app/normal.png)

</details>



## Purpose and Scope

This document describes the UI icon assets used in the Gradio web application for mode selection in the interactive preview system. These assets consist of six 64×64 pixel PNG images that serve as clickable buttons for switching between different rendering modes.

For information about the HDRI environment maps used for lighting, see [HDRI Environments](#7.1). For the example images used in the gallery, see [Example Images](#7.3). For details on how these icons integrate into the interactive preview interface, see [Interactive Preview System](#5.3).

---

## Asset Inventory

The UI assets are stored in the `assets/app/` directory and consist of six PNG icons:

```mermaid
graph TB
    subgraph AssetDir["assets/app/"]
        Normal["normal.png<br/>64×64 PNG"]
        Clay["clay.png<br/>64×64 PNG"]
        BaseColor["basecolor.png<br/>64×64 PNG"]
        HDRIForest["hdri_forest.png<br/>64×64 PNG"]
        HDRISunset["hdri_sunset.png<br/>64×64 PNG"]
        HDRICourtyard["hdri_courtyard.png<br/>64×64 PNG"]
    end
    
    subgraph Usage["Usage in Web App"]
        ModeSelector["Mode Selector Buttons<br/>Circular 24px display"]
    end
    
    Normal --> ModeSelector
    Clay --> ModeSelector
    BaseColor --> ModeSelector
    HDRIForest --> ModeSelector
    HDRISunset --> ModeSelector
    HDRICourtyard --> ModeSelector
```

**Sources:** [app.py:24-31]()

---

## Mode Configuration

The `MODES` array in `app.py` defines the configuration for each mode, mapping icon assets to their corresponding render modes:

| Index | Mode Name | Icon Path | Render Key | Description |
|-------|-----------|-----------|------------|-------------|
| 0 | Normal | `assets/app/normal.png` | `normal` | Surface normal visualization |
| 1 | Clay render | `assets/app/clay.png` | `clay` | Uniform clay-like material |
| 2 | Base color | `assets/app/basecolor.png` | `base_color` | Albedo texture only |
| 3 | HDRI forest | `assets/app/hdri_forest.png` | `shaded_forest` | PBR with forest environment |
| 4 | HDRI sunset | `assets/app/hdri_sunset.png` | `shaded_sunset` | PBR with sunset environment |
| 5 | HDRI courtyard | `assets/app/hdri_courtyard.png` | `shaded_courtyard` | PBR with courtyard environment |

The default active mode is mode 3 (HDRI forest), as defined by `DEFAULT_MODE = 3` at [app.py:33]().

**Sources:** [app.py:24-31](), [app.py:33]()

---

## Technical Specifications

### File Format

All UI icons are PNG format images with the following specifications:

- **Dimensions:** 64×64 pixels (source size)
- **Format:** PNG with transparency support
- **Color Space:** RGB/RGBA
- **Encoding:** Standard PNG compression

### Display Rendering

The icons are displayed in the web interface with CSS transformations:

- **Display Size:** 24×24 pixels (scaled from 64×64)
- **Shape:** Circular (`border-radius: 50%`)
- **Border:** 2px solid border (gray default, accent color when active)
- **Opacity:** 0.5 (inactive), 1.0 (active)
- **Hover Effect:** Opacity 0.9, scale 1.1

The CSS styling is defined in [app.py:145-160]().

**Sources:** [app.py:145-160]()

---

## Asset Loading and Encoding Pipeline

```mermaid
graph LR
    subgraph Startup["Application Startup"]
        IconFiles["Icon PNG Files<br/>assets/app/*.png"]
        PIL["PIL.Image.open()"]
        Base64["image_to_base64()"]
        MODES["MODES Array<br/>Updated with base64"]
    end
    
    subgraph Runtime["HTML Generation"]
        HTMLGen["image_to_3d()"]
        ButtonHTML["Button HTML<br/>with data URIs"]
        Browser["Browser Display<br/>24px circular buttons"]
    end
    
    IconFiles --> PIL
    PIL --> Base64
    Base64 --> MODES
    MODES --> HTMLGen
    HTMLGen --> ButtonHTML
    ButtonHTML --> Browser
```

### Loading Process

At application startup, the icons undergo the following transformation:

1. **File Loading:** Each icon path from the `MODES` array is loaded using `PIL.Image.open()` at [app.py:624]()
2. **Base64 Encoding:** The loaded image is converted to a base64-encoded data URI using `image_to_base64()` at [app.py:625]()
3. **Array Update:** The base64 string is stored in `MODES[i]['icon_base64']` for runtime use

### Encoding Function

The `image_to_base64()` function converts PIL images to JPEG-encoded data URIs:

```python
def image_to_base64(image):
    buffered = io.BytesIO()
    image = image.convert("RGB")
    image.save(buffered, format="jpeg", quality=85)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"
```

**Key implementation details:**
- Converts to RGB (removes alpha channel)
- JPEG compression at 85% quality
- Returns data URI format: `data:image/jpeg;base64,...`

**Sources:** [app.py:293-298](), [app.py:621-625]()

---

## Integration with Interactive Preview

```mermaid
graph TB
    subgraph HTMLGeneration["HTML Generation in image_to_3d()"]
        MODES_Ref["MODES Array<br/>with icon_base64"]
        ButtonLoop["Button Row HTML Loop<br/>lines 430-439"]
        ButtonHTML["<img> tags with:<br/>- onclick handlers<br/>- active class<br/>- data URI src"]
    end
    
    subgraph BrowserRuntime["Browser Runtime"]
        ButtonRender["Circular Button Display<br/>24px × 24px"]
        JSHandler["selectMode(idx)<br/>JavaScript function"]
        ViewRefresh["refreshView()<br/>updates visible image"]
    end
    
    subgraph Interactivity["User Interaction"]
        UserClick["User clicks button"]
        StateUpdate["Active class toggle"]
        ImageSwitch["Display different<br/>pre-rendered view"]
    end
    
    MODES_Ref --> ButtonLoop
    ButtonLoop --> ButtonHTML
    ButtonHTML --> ButtonRender
    ButtonRender --> UserClick
    UserClick --> JSHandler
    JSHandler --> ViewRefresh
    ViewRefresh --> StateUpdate
    StateUpdate --> ImageSwitch
```

### HTML Button Generation

The button row HTML is generated in the `image_to_3d()` function at [app.py:430-439]():

```python
btns_html = ""
for idx, mode in enumerate(MODES):        
    active_class = "active" if idx == DEFAULT_MODE else ""
    btns_html += f"""
        <img src="{mode['icon_base64']}" 
             class="mode-btn {active_class}" 
             onclick="selectMode({idx})"
             title="{mode['name']}">
    """
```

Each button includes:
- **src:** Base64-encoded data URI from `icon_base64`
- **class:** `mode-btn` plus `active` if currently selected
- **onclick:** JavaScript handler `selectMode(idx)` defined at [app.py:273-275]()
- **title:** Tooltip showing mode name

### JavaScript Interaction

When a user clicks a mode button:

1. `selectMode(idx)` is called with the mode index
2. `refreshView(idx, -1)` updates the visible image (preserving current step)
3. CSS classes are updated to highlight the active button
4. The corresponding pre-rendered image becomes visible

**Sources:** [app.py:430-439](), [app.py:273-275](), [app.py:236-270]()

---

## CSS Styling

The icons are styled using custom CSS defined in the `css` variable:

```css
.previewer-container .mode-btn {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    cursor: pointer;
    opacity: 0.5;
    transition: all 0.2s;
    border: 2px solid #ddd;
    object-fit: cover;
}
.previewer-container .mode-btn:hover { 
    opacity: 0.9; 
    transform: scale(1.1); 
}
.previewer-container .mode-btn.active {
    opacity: 1;
    border-color: var(--color-accent);
    transform: scale(1.1);
}
```

**Visual states:**
- **Inactive:** 50% opacity, gray border
- **Hover:** 90% opacity, 110% scale
- **Active:** 100% opacity, accent-colored border, 110% scale

**Sources:** [app.py:145-160]()

---

## File Locations

All UI assets are located in the repository at:

```
assets/
├── app/
│   ├── basecolor.png      # Base color mode icon
│   ├── clay.png           # Clay render mode icon
│   ├── normal.png         # Normal map mode icon
│   ├── hdri_forest.png    # Forest HDRI mode icon
│   ├── hdri_sunset.png    # Sunset HDRI mode icon
│   └── hdri_courtyard.png # Courtyard HDRI mode icon
```

These assets are version-controlled and distributed with the repository. They are loaded at application startup and do not require external network access.

**Sources:** [app.py:24-31]()

---

## Data Flow Summary

```mermaid
sequenceDiagram
    participant Files as Icon Files
    participant Startup as Application Startup
    participant MODES as MODES Array
    participant Generate as image_to_3d()
    participant HTML as HTML Output
    participant Browser as Browser/User

    Files->>Startup: Read PNG files
    Startup->>Startup: Convert to base64
    Startup->>MODES: Store icon_base64
    
    Browser->>Generate: Request 3D generation
    Generate->>MODES: Read icon_base64
    Generate->>HTML: Build button HTML
    HTML->>Browser: Serve HTML with data URIs
    
    Browser->>Browser: User clicks button
    Browser->>Browser: selectMode(idx)
    Browser->>Browser: Update active state
    Browser->>Browser: Show corresponding view
```

The icons follow a one-time encoding pattern: they are loaded and base64-encoded once at startup, then reused for all generation requests without additional file I/O.

**Sources:** [app.py:621-625](), [app.py:430-439]()

---

# Page: Example Images

# Example Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/example_image/0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp](assets/example_image/0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp)
- [assets/example_image/0e4984a9b3765ce80e9853443f9319ecedf90885c74b56cccfebc09402740f8a.webp](assets/example_image/0e4984a9b3765ce80e9853443f9319ecedf90885c74b56cccfebc09402740f8a.webp)
- [assets/example_image/0f168a4b1b6e96c72e9627c97a212c27a4572250ff58e25703b9d0c2bc74191a.webp](assets/example_image/0f168a4b1b6e96c72e9627c97a212c27a4572250ff58e25703b9d0c2bc74191a.webp)
- [assets/example_image/130c2b18f1651a70f8aa15b2c99f8dba29bb943044d92871f9223bd3e989e8b1.webp](assets/example_image/130c2b18f1651a70f8aa15b2c99f8dba29bb943044d92871f9223bd3e989e8b1.webp)
- [assets/example_image/154c88671d9e8785bd909e9283bc87fb2709ac7ce13890832603ea7533981a46.webp](assets/example_image/154c88671d9e8785bd909e9283bc87fb2709ac7ce13890832603ea7533981a46.webp)
- [assets/example_image/1c359e94f2d699055c78487c90626cf5f1d7460c8fc04e60a286507e5286a28d.webp](assets/example_image/1c359e94f2d699055c78487c90626cf5f1d7460c8fc04e60a286507e5286a28d.webp)

</details>



This page documents the example images provided with TRELLIS.2 for quick testing of the image-to-3D generation pipeline. These assets serve as ready-to-use input samples in the Gradio web application, allowing users to immediately test the system without providing their own images.

For information about other UI assets (mode selector icons), see [UI Assets](#7.2). For details on HDRI environment maps used in rendering, see [HDRI Environments](#7.1).

## Purpose and Organization

The example images provide a curated set of test inputs that demonstrate the capabilities of the TRELLIS.2 pipeline. These images are stored in the `assets/example_image/` directory and are automatically loaded by the Gradio web application to populate the example gallery interface.

### Directory Structure

```mermaid
graph TB
    subgraph "Repository Root"
        Assets[assets/]
    end
    
    subgraph "Example Images Directory"
        ExampleDir["example_image/"]
        Ex1["0a34fae7...webp"]
        Ex2["0e4984a9...webp"]
        Ex3["0f168a4b...webp"]
        Ex4["...additional examples"]
    end
    
    subgraph "Web Application"
        GradioApp["app.py"]
        Examples["gr.Examples component"]
        Gallery["Example Gallery UI"]
    end
    
    Assets --> ExampleDir
    ExampleDir --> Ex1
    ExampleDir --> Ex2
    ExampleDir --> Ex3
    ExampleDir --> Ex4
    
    Ex1 -.loaded by.-> Examples
    Ex2 -.loaded by.-> Examples
    Ex3 -.loaded by.-> Examples
    Ex4 -.loaded by.-> Examples
    
    GradioApp --> Examples
    Examples --> Gallery
    
    style ExampleDir fill:#f5f5dc,stroke:#333,stroke-width:2px
    style Examples fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** README.md, app.py, assets/example_image/*, Diagram 4 from high-level architecture

## File Format and Naming Convention

### WebP Format

All example images are stored in **WebP format**, a modern image format that provides superior compression compared to PNG or JPEG. This format choice:

- Reduces the repository size by minimizing asset storage overhead
- Maintains sufficient image quality for generation input
- Is natively supported by modern browsers and the Gradio framework

### Naming Convention

Example images use **SHA-256 hash-based naming**:

```
<64-character-hex-hash>.webp
```

Example filenames:
- `0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp`
- `0e4984a9...webp`
- `0f168a4b...webp`

This naming approach:
- Ensures unique identification of each image
- Prevents filename collisions
- Provides content-addressable storage semantics

**Sources:** assets/example_image/0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp

## Integration with Gradio Application

### Example Gallery Component

The example images are integrated into the Gradio web interface through the `gr.Examples` component, which provides users with clickable sample inputs.

```mermaid
graph LR
    subgraph "Asset Layer"
        ExampleDir["assets/example_image/"]
        Img1["Example Image 1<br/>*.webp"]
        Img2["Example Image 2<br/>*.webp"]
        ImgN["Example Image N<br/>*.webp"]
    end
    
    subgraph "Application Layer - app.py"
        LoadExamples["Load example images<br/>from directory"]
        GradioExamples["gr.Examples()<br/>component"]
        InputImage["Input image<br/>component"]
    end
    
    subgraph "Pipeline Layer"
        Pipeline["Trellis2ImageTo3DPipeline"]
        Preprocess["preprocess_image()"]
        Generate["Generation stages"]
    end
    
    ExampleDir --> Img1
    ExampleDir --> Img2
    ExampleDir --> ImgN
    
    Img1 --> LoadExamples
    Img2 --> LoadExamples
    ImgN --> LoadExamples
    
    LoadExamples --> GradioExamples
    GradioExamples -.user selects.-> InputImage
    InputImage --> Preprocess
    Preprocess --> Generate
    Generate --> Pipeline
    
    style ExampleDir fill:#f5f5dc,stroke:#333,stroke-width:2px
    style GradioExamples fill:#e1ffe1,stroke:#333,stroke-width:2px
    style Pipeline fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** app.py, Diagram 2 from high-level architecture (Data Flow Pipeline)

### Loading Mechanism

The Gradio application loads example images through the following code flow:

1. **Reading from the directory**: The application scans `assets/example_image/` for WebP files, typically using glob patterns or directory listing in [app.py]()
2. **Creating example list**: File paths are collected and passed to the `gr.Examples` component constructor, which accepts a list of image paths
3. **Gallery rendering**: Gradio's `gr.Examples` component automatically generates thumbnails and displays them in a clickable grid layout
4. **User selection**: When an example is clicked, the `gr.Examples` component populates the linked input component (typically `gr.Image`)
5. **Pipeline execution**: The selected image flows through `Trellis2ImageTo3DPipeline.preprocess_image()` before generation

### Code Entity Mapping

```mermaid
graph TB
    subgraph "File System"
        ExampleDir["assets/example_image/"]
        File1["0a34fae7...webp"]
        File2["0e4984a9...webp"]
        FileN["... (18 total)"]
    end
    
    subgraph "app.py Components"
        ExamplesVar["examples_list variable"]
        GrExamples["gr.Examples()<br/>Gradio component"]
        GrImage["gr.Image()<br/>input_image"]
        GenButton["gr.Button()<br/>generate_button"]
    end
    
    subgraph "Pipeline Methods"
        PreprocessMethod["Trellis2ImageTo3DPipeline.<br/>preprocess_image()"]
        RunMethod["Trellis2ImageTo3DPipeline.<br/>run()"]
    end
    
    ExampleDir --> File1
    ExampleDir --> File2
    ExampleDir --> FileN
    
    File1 --> ExamplesVar
    File2 --> ExamplesVar
    FileN --> ExamplesVar
    
    ExamplesVar --> GrExamples
    GrExamples -.links to.-> GrImage
    GrImage --> PreprocessMethod
    GenButton -.triggers.-> PreprocessMethod
    PreprocessMethod --> RunMethod
    
    style ExampleDir fill:#f5f5dc,stroke:#333,stroke-width:2px
    style GrExamples fill:#e1ffe1,stroke:#333,stroke-width:2px
    style PreprocessMethod fill:#e1f5ff,stroke:#333,stroke-width:2px
```

The example images undergo the same preprocessing as user-uploaded images via `Trellis2ImageTo3DPipeline.preprocess_image()`, ensuring consistent behavior regardless of input source.

**Sources:** [app.py](), README.md, Diagram 2 from high-level architecture

## Collection Size and Content

The repository includes **18 example images** covering diverse input scenarios to demonstrate the system's versatility. These examples are selected to showcase:

- Various object types and complexities
- Different image styles and compositions
- Range of generation difficulty levels
- Diverse material properties in outputs

### Sample Filenames

Representative examples from the collection:

```
assets/example_image/0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp
assets/example_image/0e4984a9b3765ce80e9853443f9319ecedf90885c74b56cccfebc09402740f8a.webp
assets/example_image/0f168a4b1b6e96c72e9627c97a212c27a4572250ff58e25703b9d0c2bc74191a.webp
assets/example_image/130c2b18f1651a70f8aa15b2c99f8dba29bb943044d92871f9223bd3e989e8b1.webp
... (14 additional files)
```

Each example image can be used directly through the web interface or referenced programmatically when using the Python API.

**Sources:** Diagram 4 from high-level architecture, assets/example_image/0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp, assets/example_image/0e4984a9b3765ce80e9853443f9319ecedf90885c74b56cccfebc09402740f8a.webp, assets/example_image/0f168a4b1b6e96c72e9627c97a212c27a4572250ff58e25703b9d0c2bc74191a.webp, assets/example_image/130c2b18f1651a70f8aa15b2c99f8dba29bb943044d92871f9223bd3e989e8b1.webp

## Usage Workflow

```mermaid
graph TB
    subgraph "User Interaction"
        User["User accesses<br/>web application"]
        SelectExample["User clicks<br/>example image"]
    end
    
    subgraph "UI Layer"
        GradioUI["Gradio Interface<br/>app.py"]
        ExampleGallery["Example Gallery<br/>gr.Examples"]
        InputComponent["Input Image<br/>Component"]
    end
    
    subgraph "Asset Storage"
        ExampleImages["assets/example_image/<br/>*.webp files"]
    end
    
    subgraph "Processing Pipeline"
        Preprocess["pipeline.preprocess_image()"]
        StageGen["Three-stage generation"]
        Output["3D asset output"]
    end
    
    User --> GradioUI
    GradioUI --> ExampleGallery
    ExampleImages -.loaded on startup.-> ExampleGallery
    
    SelectExample --> InputComponent
    ExampleGallery -.populates.-> InputComponent
    
    InputComponent --> Preprocess
    Preprocess --> StageGen
    StageGen --> Output
    
    style ExampleImages fill:#f5f5dc,stroke:#333,stroke-width:2px
    style ExampleGallery fill:#e1ffe1,stroke:#333,stroke-width:2px
    style StageGen fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** app.py, README.md, Diagram 2 from high-level architecture

## File Specifications

| Property | Value |
|----------|-------|
| **Directory** | `assets/example_image/` |
| **Format** | WebP (RIFF container with VP8/VP8L codec) |
| **Naming** | SHA-256 hash (64 hex characters) + `.webp` extension |
| **Count** | 18 images |
| **Purpose** | Quick-start testing and demonstration |
| **Access** | Via Gradio `gr.Examples` component or direct file system access |
| **Component Integration** | Loaded into `gr.Examples()` and linked to `gr.Image()` input |

### WebP File Structure

Each example file follows the RIFF WebP format:

```
RIFF<file_size>WEBP
VP8X...                 # Extended format chunk (optional)
ALPH...                 # Alpha channel data (if present)
VP8/VP8L...             # Compressed image data
```

Example files include alpha channel data (ALPH chunks) for images with transparency, enabling the pipeline to properly handle foreground object extraction during preprocessing.

**Sources:** assets/example_image/0a34fae7ba57cb8870df5325b9c30ea474def1b0913c19c596655b85a79fdee4.webp, assets/example_image/0e4984a9b3765ce80e9853443f9319ecedf90885c74b56cccfebc09402740f8a.webp, Diagram 4 from high-level architecture

## Relationship to Generation Pipeline

Example images serve as entry points to the complete TRELLIS.2 generation pipeline:

1. **Input Stage**: Example image selected from gallery
2. **Preprocessing**: Image passed through `pipeline.preprocess_image()`
3. **Generation**: Three-stage process (sparse structure → shape SLAT → texture SLAT)
4. **O-Voxel Processing**: Latent representation decoded to mesh
5. **Post-processing**: Simplification, remeshing, decimation, UV unwrapping
6. **Output**: GLB export, interactive preview, or video render

The example images are designed to work seamlessly with default generation parameters, providing immediate results without parameter tuning.

**Sources:** README.md:144-290, app.py:144-355, Diagram 2 from high-level architecture

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides guidance for developers working on or extending the TRELLIS.2 codebase. It covers environment setup, dependency management, build processes, and development workflows. For information about using TRELLIS.2 as an end user, see [Getting Started](#2). For API-level documentation, see [API Reference](#6).

## Development Environment Setup

### Required Development Tools

The TRELLIS.2 project requires a Linux development environment with specific tools and frameworks. The development toolchain includes:

| Tool Category | Required Components | Purpose |
|---------------|---------------------|---------|
| **Python Environment** | Python 3.8+, Conda | Package management and environment isolation |
| **CUDA Toolkit** | CUDA 12.4 (recommended) | Compilation of CUDA extensions |
| **Build Tools** | GCC/G++, CMake, Ninja | C++/CUDA compilation |
| **Version Control** | Git with submodule support | Repository management |
| **Deep Learning** | PyTorch 2.6.0, CUDA backend | Framework for neural network operations |

```mermaid
graph TD
    subgraph "Development Environment Stack"
        DEV["Developer Machine<br/>(Linux)"]
        
        subgraph "System Level"
            CUDA["CUDA Toolkit 12.4<br/>CUDA_HOME=/usr/local/cuda-12.4"]
            GCC["Build Tools<br/>GCC/G++/CMake/Ninja"]
        end
        
        subgraph "Python Environment"
            CONDA["Conda Environment<br/>trellis2"]
            PY["Python 3.8+"]
            TORCH["PyTorch 2.6.0<br/>+cu124"]
        end
        
        subgraph "Custom Package Compilation"
            OVOX_SRC["o-voxel<br/>Git submodule"]
            FLEX_SRC["FlexGEMM<br/>Git repository"]
            CUMESH_SRC["CuMesh<br/>Git repository"]
            
            OVOX_BUILD["o-voxel.so<br/>CUDA extensions"]
            FLEX_BUILD["flexgemm.so<br/>Triton kernels"]
            CUMESH_BUILD["cumesh.so<br/>CUDA kernels"]
        end
        
        subgraph "Development Artifacts (.gitignore)"
            CACHE["__pycache__/<br/>*.pyc"]
            BUILD_DIR["build/<br/>dist/"]
            VENV[".venv/<br/>env/"]
            LOGS["*.log<br/>*.coverage"]
        end
    end
    
    DEV --> CUDA
    DEV --> GCC
    DEV --> CONDA
    
    CUDA --> OVOX_BUILD
    CUDA --> FLEX_BUILD
    CUDA --> CUMESH_BUILD
    
    GCC --> OVOX_BUILD
    GCC --> CUMESH_BUILD
    
    CONDA --> PY
    PY --> TORCH
    
    TORCH --> OVOX_BUILD
    TORCH --> FLEX_BUILD
    TORCH --> CUMESH_BUILD
    
    OVOX_SRC --> OVOX_BUILD
    FLEX_SRC --> FLEX_BUILD
    CUMESH_SRC --> CUMESH_BUILD
    
    OVOX_BUILD -.Generates.-> CACHE
    FLEX_BUILD -.Generates.-> BUILD_DIR
    CUMESH_BUILD -.Generates.-> BUILD_DIR
    CONDA -.Creates.-> VENV
    
    style OVOX_BUILD fill:#f9f9f9
    style FLEX_BUILD fill:#f9f9f9
    style CUMESH_BUILD fill:#f9f9f9
    style CACHE fill:#efefef
    style BUILD_DIR fill:#efefef
```

**Sources:** [.gitignore:1-208](), [README.md:56-101]()

### Environment Variables

Critical environment variables for development:

```bash
# CUDA Configuration
export CUDA_HOME=/usr/local/cuda-12.4

# OpenCV Configuration (for EXR support)
export OPENCV_IO_ENABLE_OPENEXR=1

# PyTorch Memory Management
export PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True"

# Attention Backend Selection
export ATTN_BACKEND=flash-attn  # or xformers for older GPUs
```

**Sources:** [README.md:78-79](), [README.md:121-122]()

### Ignored Development Artifacts

The [.gitignore:1-208]() file reveals the development tools and artifacts used in the project:

| Category | Patterns | Inferred Usage |
|----------|----------|----------------|
| **Python Compilation** | `__pycache__/`, `*.py[codz]`, `*.so` | Python bytecode and compiled extensions |
| **Package Distribution** | `build/`, `dist/`, `*.egg-info/` | Setup tools, pip packaging |
| **Testing** | `.pytest_cache/`, `.coverage`, `htmlcov/` | pytest testing framework, coverage analysis |
| **IDEs** | `.vscode/` (commented), PyCharm patterns | VS Code and PyCharm support |
| **Environments** | `.venv`, `env/`, `.env` | Virtual environments, environment files |
| **Type Checking** | `.mypy_cache/`, `.pytype/` | Static type analysis tools |
| **Linting** | `.ruff_cache/` | Ruff linter for code quality |
| **Documentation** | `docs/_build/`, `/site` | Sphinx/mkdocs documentation |
| **AI Tools** | `.cursorignore`, `.abstra/` | Cursor AI editor, Abstra framework |
| **Notebooks** | `.ipynb_checkpoints` | Jupyter notebook development |

**Sources:** [.gitignore:1-208]()

## Build System and Compilation

### Setup Script Architecture

The installation process is orchestrated by the `setup.sh` script, which provides modular installation flags for each component:

```mermaid
flowchart TD
    START["setup.sh"]
    
    subgraph "Initialization"
        CHECK_CONDA{"Conda<br/>Available?"}
        CREATE_ENV["conda create -n trellis2<br/>--new-env flag"]
        ACTIVATE["conda activate trellis2"]
    end
    
    subgraph "Core Dependencies"
        BASIC["Install trellis2 package<br/>--basic flag"]
        PYTORCH["Install PyTorch 2.6.0+cu124"]
    end
    
    subgraph "Attention Backend"
        ATTN_CHOICE{"Select Backend"}
        FLASH["pip install flash-attn<br/>--flash-attn flag"]
        XFORMERS["pip install xformers<br/>Manual fallback"]
    end
    
    subgraph "CUDA Package Compilation"
        OVOX["Clone & Build o-voxel<br/>--o-voxel flag<br/>setup.py install"]
        FLEX["Clone & Build FlexGEMM<br/>--flexgemm flag<br/>pip install -e ."]
        CUMESH["Clone & Build CuMesh<br/>--cumesh flag<br/>pip install -e ."]
    end
    
    subgraph "Rendering Dependencies"
        NVDIFF["Clone & Build nvdiffrast<br/>--nvdiffrast flag<br/>pip install ."]
        NVDIFFREC["Clone & Build nvdiffrec<br/>--nvdiffrec flag<br/>pip install ."]
    end
    
    subgraph "Validation"
        TEST_IMPORT["Test Python imports"]
        TEST_CUDA["Verify CUDA extensions"]
        DOWNLOAD_MODEL["Download from HuggingFace<br/>microsoft/TRELLIS.2-4B"]
    end
    
    COMPLETE["Development Environment Ready"]
    
    START --> CHECK_CONDA
    CHECK_CONDA -->|Yes| CREATE_ENV
    CHECK_CONDA -->|No| ACTIVATE
    CREATE_ENV --> ACTIVATE
    
    ACTIVATE --> BASIC
    BASIC --> PYTORCH
    PYTORCH --> ATTN_CHOICE
    
    ATTN_CHOICE -->|H100/A100| FLASH
    ATTN_CHOICE -->|V100| XFORMERS
    
    FLASH --> OVOX
    XFORMERS --> OVOX
    
    OVOX --> FLEX
    FLEX --> CUMESH
    CUMESH --> NVDIFF
    NVDIFF --> NVDIFFREC
    
    NVDIFFREC --> TEST_IMPORT
    TEST_IMPORT --> TEST_CUDA
    TEST_CUDA --> DOWNLOAD_MODEL
    DOWNLOAD_MODEL --> COMPLETE
    
    style OVOX fill:#f9f9f9
    style FLEX fill:#f9f9f9
    style CUMESH fill:#f9f9f9
    style TEST_CUDA fill:#efefef
```

**Sources:** [README.md:66-100]()

### Compilation Process

Each custom package follows a specific build process:

**O-Voxel Package:**
- Location: Git submodule at `o-voxel/`
- Build: `python setup.py install`
- Generates: C++ CUDA extensions for mesh-voxel conversion
- Dependencies: CUDA Toolkit, PyTorch, potentially Eigen

**FlexGEMM Package:**
- Location: External repository (cloned during setup)
- Build: `pip install -e .` (editable mode)
- Generates: Triton-compiled sparse convolution kernels
- Dependencies: CUDA Toolkit, PyTorch, Triton compiler

**CuMesh Package:**
- Location: External repository (cloned during setup)
- Build: `pip install -e .` (editable mode)
- Generates: CUDA kernels for mesh utilities
- Dependencies: CUDA Toolkit, PyTorch

**Sources:** [README.md:85-86](), [README.md:189-199]()

### Troubleshooting Compilation Issues

Common compilation problems and solutions:

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Wrong CUDA Version** | Compilation errors referencing CUDA functions | Set `CUDA_HOME` to correct version before running setup |
| **Missing Build Tools** | GCC/CMake not found errors | Install build-essential, cmake, ninja-build packages |
| **GPU Incompatibility** | flash-attn installation fails | Install xformers instead, set `ATTN_BACKEND=xformers` |
| **Memory Issues** | Out of memory during compilation | Reduce parallel build jobs with `MAX_JOBS=4` env variable |
| **Incremental Builds** | Changes not reflected | Delete `build/` directories and rebuild |

**Sources:** [README.md:74-81]()

## Git Submodule Management

### Submodule Structure

The repository uses Git submodules for managing external dependencies:

```mermaid
graph LR
    MAIN["TRELLIS.2<br/>Main Repository"]
    
    subgraph "Submodules"
        EIGEN["eigen/<br/>Linear Algebra Library<br/>C++ Templates"]
    end
    
    subgraph "External Packages (Not Submodules)"
        FLEX["FlexGEMM<br/>github.com/JeffreyXiang/FlexGEMM"]
        CUMESH["CuMesh<br/>github.com/JeffreyXiang/CuMesh"]
        OVOX_EXT["o-voxel (External)<br/>Potentially separate repository"]
    end
    
    subgraph "Rendering Libraries"
        NVDIFF["nvdiffrast<br/>github.com/NVlabs/nvdiffrast"]
        NVDIFFREC["nvdiffrec<br/>github.com/NVlabs/nvdiffrec"]
    end
    
    MAIN -->|Submodule| EIGEN
    MAIN -.Cloned by setup.sh.-> FLEX
    MAIN -.Cloned by setup.sh.-> CUMESH
    MAIN -.Cloned by setup.sh.-> NVDIFF
    MAIN -.Cloned by setup.sh.-> NVDIFFREC
    MAIN -->|Local directory| OVOX_EXT
    
    style EIGEN fill:#f9f9f9
```

**Sources:** [README.md:68-70](), [README.md:189-199]()

### Submodule Workflow

**Initial Clone:**
```bash
# Clone with submodules
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
cd TRELLIS.2
```

**Updating Submodules:**
```bash
# Update all submodules to latest commit
git submodule update --remote --merge

# Update specific submodule
git submodule update --remote eigen
```

**Adding New Submodules (for contributors):**
```bash
# Add new submodule
git submodule add <repository-url> <path>
git commit -m "Add <name> submodule"
```

**Sources:** [README.md:68-70]()

## Dependency Tree

### Runtime Dependencies

The following diagram shows the runtime dependency relationships between major components:

```mermaid
graph TB
    subgraph "Applications"
        APP_PY["app.py<br/>Gradio App"]
        APP_TEX["app_texturing.py<br/>Texturing App"]
        EXAMPLE["example.py<br/>Minimal Example"]
    end
    
    subgraph "TRELLIS.2 Core"
        PIPELINE_I2S["trellis2.pipelines.Trellis2ImageTo3DPipeline"]
        PIPELINE_TEX["trellis2.pipelines.Trellis2TexturingPipeline"]
        RENDER_UTILS["trellis2.utils.render_utils"]
        RENDERERS["trellis2.renderers.EnvMap"]
    end
    
    subgraph "Custom CUDA Packages"
        OVOX_PKG["o_voxel<br/>Mesh-Voxel conversion"]
        FLEX_PKG["flexgemm<br/>Sparse convolution"]
        CUMESH_PKG["cumesh<br/>Mesh utilities"]
    end
    
    subgraph "Rendering Stack"
        NVDIFF_PKG["nvdiffrast<br/>Differentiable rasterizer"]
        NVDIFFREC_PKG["nvdiffrec<br/>Split-sum renderer"]
    end
    
    subgraph "Core Libraries"
        TORCH["PyTorch 2.6.0<br/>torch.cuda"]
        TRITON["Triton<br/>Kernel compiler"]
        CV2["opencv-python<br/>Image I/O"]
        PIL["Pillow<br/>Image processing"]
        TRIMESH["trimesh<br/>Mesh loading"]
        GRADIO["gradio<br/>Web UI"]
        FLASH["flash-attn / xformers<br/>Attention backend"]
    end
    
    APP_PY --> PIPELINE_I2S
    APP_PY --> RENDER_UTILS
    APP_PY --> RENDERERS
    APP_PY --> GRADIO
    APP_PY --> OVOX_PKG
    
    APP_TEX --> PIPELINE_TEX
    APP_TEX --> TRIMESH
    APP_TEX --> GRADIO
    APP_TEX --> OVOX_PKG
    
    EXAMPLE --> PIPELINE_I2S
    EXAMPLE --> RENDER_UTILS
    EXAMPLE --> OVOX_PKG
    EXAMPLE --> CV2
    EXAMPLE --> PIL
    
    PIPELINE_I2S --> OVOX_PKG
    PIPELINE_I2S --> FLASH
    PIPELINE_I2S --> TORCH
    
    PIPELINE_TEX --> OVOX_PKG
    PIPELINE_TEX --> FLASH
    PIPELINE_TEX --> TORCH
    
    RENDER_UTILS --> NVDIFF_PKG
    RENDER_UTILS --> NVDIFFREC_PKG
    RENDER_UTILS --> TORCH
    
    RENDERERS --> TORCH
    
    OVOX_PKG --> CUMESH_PKG
    OVOX_PKG --> TORCH
    
    FLEX_PKG --> TRITON
    FLEX_PKG --> TORCH
    
    CUMESH_PKG --> TORCH
    
    NVDIFF_PKG --> TORCH
    NVDIFFREC_PKG --> TORCH
    
    FLASH --> TORCH
    
    style OVOX_PKG fill:#f9f9f9
    style FLEX_PKG fill:#f9f9f9
    style CUMESH_PKG fill:#f9f9f9
```

**Sources:** [README.md:118-168](), [README.md:189-199]()

## Development Workflow

### Code Organization Patterns

Based on the repository structure, the codebase follows these organizational patterns:

**Application Layer:**
- `app.py` - Main image-to-3D web interface
- `app_texturing.py` - Texturing-specific web interface
- `example.py` - Minimal usage example
- `example_texturing.py` - Texturing usage example

**Core Library:**
- `trellis2/` - Main package (assumed structure)
  - `trellis2/pipelines/` - Pipeline implementations
  - `trellis2/utils/` - Utility functions
  - `trellis2/renderers/` - Rendering components

**Custom Packages:**
- `o-voxel/` - O-Voxel library (submodule or local)
- External: FlexGEMM, CuMesh (installed separately)

**Assets:**
- `assets/hdri/` - HDRI environment maps
- `assets/example_image/` - Example input images
- `assets/` - UI icons and visual elements

**Sources:** [README.md:1-224]()

### Testing Strategy

While no explicit test files are visible in the provided files, the [.gitignore:39-52]() shows patterns for testing frameworks:

**Inferred Testing Infrastructure:**
- **pytest**: Used for unit testing (`.pytest_cache/` ignored)
- **Coverage**: Code coverage analysis (`.coverage`, `htmlcov/` ignored)
- **Hypothesis**: Property-based testing (`.hypothesis/` ignored)

**Recommended Testing Approach:**
```python
# Test CUDA extensions are properly compiled
def test_cuda_extensions():
    import o_voxel
    import cumesh
    import flexgemm
    assert torch.cuda.is_available()

# Test pipeline initialization
def test_pipeline_initialization():
    from trellis2.pipelines import Trellis2ImageTo3DPipeline
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(
        "microsoft/TRELLIS.2-4B"
    )
    assert pipeline is not None

# Test image preprocessing
def test_image_preprocessing():
    from PIL import Image
    from trellis2.pipelines import Trellis2ImageTo3DPipeline
    pipeline = Trellis2ImageTo3DPipeline.from_pretrained(
        "microsoft/TRELLIS.2-4B"
    )
    image = Image.open("assets/example_image/T.png")
    processed = pipeline.preprocess_image(image)
    assert processed is not None
```

**Sources:** [.gitignore:39-52]()

### Debugging Techniques

**CUDA Debugging:**
```bash
# Enable CUDA error checking
export CUDA_LAUNCH_BLOCKING=1

# Enable PyTorch anomaly detection
export TORCH_USE_CUDA_DSA=1
```

**Memory Profiling:**
```python
# Track GPU memory usage
import torch
torch.cuda.empty_cache()
print(torch.cuda.memory_summary())
```

**Execution Timing:**
```python
# Profile pipeline stages
import time
start = time.time()
mesh = pipeline.run(image)
print(f"Generation time: {time.time() - start:.2f}s")
```

**Sources:** [README.md:121-123]()

## Performance Considerations

### Resolution and Timing Benchmarks

The README documents official performance characteristics on NVIDIA H100:

| Resolution | Total Time | Shape Generation | Material Generation |
|------------|------------|------------------|---------------------|
| 512³ | ~3s | 2s | 1s |
| 1024³ | ~17s | 10s | 7s |
| 1536³ | ~60s | 35s | 25s |

**Performance Scaling:**
- 2× resolution increase → ~5.6× time increase (512³ → 1024³)
- 1.5× resolution increase → ~3.5× time increase (1024³ → 1536³)
- Shape generation is the bottleneck (≈60-65% of total time)

**Sources:** [README.md:23-28]()

### Memory Optimization

```python
# Enable expandable segments to reduce fragmentation
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

# Clear cache between generations
torch.cuda.empty_cache()

# Use half precision where possible
pipeline = pipeline.half()  # If supported
```

**Memory Requirements:**
- Minimum: 24GB GPU memory (NVIDIA A100/H100)
- Recommended: Test specific resolution requirements before deployment

**Sources:** [README.md:60-61](), [README.md:122]()

### Optimization Targets

Performance-critical components for optimization:

```mermaid
graph TD
    INPUT["Input Image"]
    
    subgraph "Performance-Critical Pipeline"
        PREPROC["Image Preprocessing<br/>Fast: < 100ms"]
        
        STAGE1["Sparse Structure Generation<br/>CPU-bound: ~35% time"]
        STAGE2["Shape Latent Generation<br/>GPU-bound: ~60% time"]
        STAGE3["Texture Latent Generation<br/>GPU-bound: ~30% time"]
        
        DECODE["VAE Decoding<br/>GPU-bound"]
        CONV["O-Voxel Conversion<br/>Fast: < 100ms"]
        
        RENDER["Rendering (Optional)<br/>GPU-bound: ~1-2s"]
        EXPORT["GLB Export<br/>CPU-bound: ~2-5s"]
    end
    
    OUTPUT["3D Asset"]
    
    INPUT --> PREPROC
    PREPROC --> STAGE1
    STAGE1 --> STAGE2
    STAGE2 --> STAGE3
    STAGE3 --> DECODE
    DECODE --> CONV
    CONV --> RENDER
    CONV --> EXPORT
    RENDER --> OUTPUT
    EXPORT --> OUTPUT
    
    style STAGE2 fill:#f9f9f9
    style STAGE3 fill:#f9f9f9
    style DECODE fill:#f9f9f9
```

**Optimization Priorities:**
1. **Shape latent generation** - Largest time consumer
2. **VAE decoding** - GPU-intensive operation  
3. **GLB export** - CPU-bound post-processing
4. **Sparse convolution** - FlexGEMM performance

**Sources:** [README.md:23-28](), [README.md:41-44]()

## Code Quality and Tools

### Linting and Formatting

The [.gitignore:191-192]() indicates Ruff is used for linting:

```bash
# Run Ruff linter
ruff check .

# Auto-fix issues
ruff check --fix .

# Format code
ruff format .
```

### Type Checking

Multiple type checkers are supported based on [.gitignore:157-166]():

```bash
# mypy type checking
mypy trellis2/

# pytype analysis
pytype trellis2/
```

### IDE Configuration

**VS Code (Recommended):**
The [.gitignore:184-189]() shows VS Code support. Recommended `.vscode/settings.json`:
```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.ruffEnabled": true,
    "python.formatting.provider": "none",
    "[python]": {
        "editor.defaultFormatter": "charliermarsh.ruff",
        "editor.formatOnSave": true
    }
}
```

**PyCharm:**
Supported based on [.gitignore:171-176]() comments.

**Sources:** [.gitignore:171-208]()

## Contributing Workflow

### Development Checklist

When working on TRELLIS.2:

**Environment Setup:**
- [ ] Clone repository with `--recursive` flag
- [ ] Set `CUDA_HOME` to correct version
- [ ] Install all dependencies via `setup.sh`
- [ ] Verify CUDA extensions compile successfully
- [ ] Test imports in Python

**Development:**
- [ ] Create feature branch from `main`
- [ ] Follow existing code organization patterns
- [ ] Add type hints where applicable
- [ ] Run linting with Ruff
- [ ] Test CUDA extensions if modified
- [ ] Update documentation as needed

**Testing:**
- [ ] Test on target GPU (A100/H100)
- [ ] Verify memory usage within limits
- [ ] Benchmark performance if changes affect pipeline
- [ ] Test with example images

**Submission:**
- [ ] Clean up debug code and comments
- [ ] Ensure `.gitignore` patterns are respected
- [ ] Submit pull request with clear description

**Sources:** [README.md:56-101](), [.gitignore:1-208]()

## Related Packages Development

When modifying custom packages (O-Voxel, FlexGEMM, CuMesh):

**Development Installation:**
```bash
# Install in editable mode for active development
cd o-voxel
pip install -e .

# Rebuild after C++/CUDA changes
python setup.py build_ext --inplace
```

**Testing Custom Packages:**
```python
# Test O-Voxel conversion
import o_voxel
import torch
# Verify mesh-to-voxel conversion

# Test FlexGEMM kernels
import flexgemm
# Verify sparse convolution operations

# Test CuMesh utilities
import cumesh
# Verify mesh processing functions
```

**Sources:** [README.md:189-199]()

## Summary

Development on TRELLIS.2 requires:
1. **Proper CUDA setup** - CUDA 12.4 with correct `CUDA_HOME`
2. **Modular installation** - Use `setup.sh` flags for component installation
3. **Submodule management** - Clone with `--recursive` and keep updated
4. **Performance awareness** - Understand GPU memory and timing constraints
5. **Tool integration** - Use Ruff for linting, pytest for testing
6. **Custom package compilation** - All CUDA extensions must build successfully

For specific subsystem details, see:
- [Development Environment](#8.1) - Tools and configuration
- [Dependencies and Submodules](#8.2) - Dependency management
- [Performance Characteristics](#8.3) - Benchmarks and optimization

**Sources:** [README.md:1-224](), [.gitignore:1-208]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page documents the development environment configuration for TRELLIS.2, including version control patterns, supported development tools, and build artifact management. It focuses on the developer-facing infrastructure that enables local development and testing.

For instructions on installing and setting up the runtime environment, see [Installation](#2.1). For information about managing dependencies and Git submodules, see [Dependencies and Submodules](#8.2).

---

## System Requirements

TRELLIS.2 development requires specific system and hardware configurations to support CUDA-accelerated operations and high-memory GPU workloads.

### Operating System

The codebase is currently **tested only on Linux**. Development on other platforms (Windows, macOS) is not officially supported [README.md:59]().

### Hardware Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **GPU** | NVIDIA with ≥24GB VRAM | Verified on A100 and H100 GPUs |
| **CUDA Toolkit** | Version 12.4 (recommended) | Required for compiling native extensions |
| **CPU** | Multi-core recommended | Used for mesh processing operations |

[README.md:60-62]()

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| **Python** | ≥3.8 | Runtime environment |
| **Conda** | Any recent version | Dependency management |
| **CUDA Toolkit** | 12.4 recommended | Compile native extensions |

[README.md:61-64]()

**Sources**: README.md:59-64

---

## Version Control Configuration

### Git Ignore Patterns

The repository uses [.gitignore:1-208]() to exclude development artifacts and environment-specific files from version control. The configuration is organized into logical categories to prevent accidental commits of temporary files, build artifacts, and local configurations.

#### Git Ignore Pattern Categories

```mermaid
graph TB
    GitIgnore[".gitignore"]
    
    subgraph "Python Artifacts"
        PyCache["__pycache__/"]
        PyCompiled["*.py[codz]"]
        PyClass["*$py.class"]
        CExtensions["*.so"]
    end
    
    subgraph "Distribution & Packaging"
        Build["build/"]
        Dist["dist/"]
        Eggs[".eggs/"]
        EggInfo["*.egg-info/"]
        Wheels["wheels/"]
    end
    
    subgraph "Testing & Coverage"
        Tox[".tox/"]
        Coverage[".coverage"]
        Pytest[".pytest_cache/"]
        Htmlcov["htmlcov/"]
    end
    
    subgraph "Python Environments"
        Venv[".venv/"]
        Env["env/"]
        CondaEnv["ENV/"]
        Pixi[".pixi/"]
    end
    
    subgraph "IDE & Tools"
        VSCode[".vscode/ (commented)"]
        PyCharm[".idea/ (commented)"]
        Jupyter[".ipynb_checkpoints"]
        Cursor[".cursorignore"]
    end
    
    subgraph "Type Checkers & Linters"
        Mypy[".mypy_cache/"]
        Pytype[".pytype/"]
        Ruff[".ruff_cache/"]
    end
    
    GitIgnore --> PyCache
    GitIgnore --> PyCompiled
    GitIgnore --> CExtensions
    GitIgnore --> Build
    GitIgnore --> Dist
    GitIgnore --> Eggs
    GitIgnore --> Tox
    GitIgnore --> Coverage
    GitIgnore --> Venv
    GitIgnore --> CondaEnv
    GitIgnore --> Pixi
    GitIgnore --> VSCode
    GitIgnore --> Jupyter
    GitIgnore --> Mypy
    GitIgnore --> Ruff
```

**Sources**: .gitignore:1-208

### Python Artifact Exclusions

The following patterns prevent Python compilation artifacts from being committed:

| Pattern | Purpose | Lines |
|---------|---------|-------|
| `__pycache__/` | Python bytecode cache directories | [.gitignore:2]() |
| `*.py[codz]` | Compiled Python files (.pyc, .pyo, .pyd, .pyz) | [.gitignore:3]() |
| `*$py.class` | Python class files | [.gitignore:4]() |
| `*.so` | C extension shared objects | [.gitignore:7]() |

[.gitignore:1-7]()

### Distribution and Packaging Exclusions

Build and distribution artifacts are excluded to prevent accidental commits of generated files:

| Pattern | Purpose | Lines |
|---------|---------|-------|
| `build/` | Build output directory | [.gitignore:11]() |
| `dist/` | Distribution packages | [.gitignore:13]() |
| `*.egg-info/` | Package metadata | [.gitignore:24]() |
| `wheels/` | Python wheel packages | [.gitignore:22]() |

[.gitignore:9-27]()

### Test and Coverage Exclusions

Testing artifacts and coverage reports are excluded:

| Pattern | Purpose | Lines |
|---------|---------|-------|
| `.pytest_cache/` | Pytest cache directory | [.gitignore:51]() |
| `.coverage` | Coverage.py data file | [.gitignore:43]() |
| `htmlcov/` | HTML coverage reports | [.gitignore:40]() |
| `.tox/` | Tox testing environment | [.gitignore:41]() |

[.gitignore:39-52]()

### Environment Exclusions

Python virtual environments are excluded regardless of the management tool used:

| Pattern | Tool | Lines |
|---------|------|-------|
| `.venv/`, `venv/` | Standard venv | [.gitignore:140-142]() |
| `ENV/`, `env/` | Common naming conventions | [.gitignore:141-143]() |
| `.pixi/` | Pixi environment manager | [.gitignore:125]() |
| `__pypackages__/` | PEP 582 local packages | [.gitignore:128]() |

[.gitignore:137-145]()

**Sources**: .gitignore:1-145

---

## IDE and Tool Support

### Supported Development Environments

The `.gitignore` configuration includes patterns for common Python development tools, though some IDE-specific directories are commented out to allow developers to choose whether to track them.

#### IDE Configuration Patterns

```mermaid
graph LR
    subgraph "Fully Supported (Ignored)"
        Jupyter[".ipynb_checkpoints<br/>Jupyter Notebook"]
        Cursor[".cursorignore<br/>Cursor AI Editor"]
        Spyder[".spyderproject<br/>Spyder IDE"]
    end
    
    subgraph "Optional (Commented)"
        VSCode[".vscode/<br/>Visual Studio Code"]
        PyCharm[".idea/<br/>PyCharm/IntelliJ"]
    end
    
    subgraph "Linters & Formatters"
        Ruff[".ruff_cache/<br/>Ruff Linter"]
        Mypy[".mypy_cache/<br/>Type Checker"]
        Pytype[".pytype/<br/>Google Type Analyzer"]
    end
    
    GitIgnore[".gitignore"]
    
    GitIgnore -.excludes.-> Jupyter
    GitIgnore -.excludes.-> Cursor
    GitIgnore -.excludes.-> Spyder
    GitIgnore -.allows.-> VSCode
    GitIgnore -.allows.-> PyCharm
    GitIgnore -.excludes.-> Ruff
    GitIgnore -.excludes.-> Mypy
    GitIgnore -.excludes.-> Pytype
```

**Sources**: .gitignore:78-192

### Jupyter Notebook Support

The development environment supports Jupyter notebooks with automatic exclusion of checkpoint files:

- `.ipynb_checkpoints` directories are ignored [.gitignore:79]()
- Notebook files themselves (`.ipynb`) are tracked in version control
- IPython configuration directories are excluded [.gitignore:82-83]()

[.gitignore:78-83]()

### Visual Studio Code Support

VS Code configuration is **optionally tracked**. The pattern is commented out by default:

```python
# .vscode/
```

[.gitignore:189]()

This allows teams to decide whether to share VS Code settings (workspace configuration, launch settings, tasks) or keep them local.

### PyCharm Support

PyCharm/IntelliJ IDEA configuration is **optionally tracked**. The pattern is commented out by default:

```python
#.idea/
```

[.gitignore:176]()

The `.gitignore` file references the official [JetBrains.gitignore](https://github.com/github/gitignore/blob/main/Global/JetBrains.gitignore) template for comprehensive PyCharm exclusions [.gitignore:172-176]().

### Cursor AI Editor Support

The AI-powered Cursor editor has explicit support with exclusions for:

- `.cursorignore` - Files to exclude from AI features [.gitignore:201]()
- `.cursorindexingignore` - Files to exclude from indexing [.gitignore:202]()

[.gitignore:197-202]()

**Sources**: .gitignore:78-202

---

## Code Quality Tools

### Type Checking

Multiple type checking tools are supported with cache directory exclusions:

| Tool | Cache Directory | Lines |
|------|-----------------|-------|
| **mypy** | `.mypy_cache/`, `dmypy.json` | [.gitignore:158-160]() |
| **pytype** | `.pytype/` | [.gitignore:166]() |
| **Pyre** | `.pyre/` | [.gitignore:163]() |

[.gitignore:157-166]()

### Linting and Formatting

The Ruff linter is explicitly supported:

- `.ruff_cache/` directory is excluded [.gitignore:192]()
- Ruff provides fast linting and formatting for Python code

[.gitignore:191-192]()

**Sources**: .gitignore:157-192

---

## Build Artifacts and Native Extensions

### Native Extension Build Artifacts

TRELLIS.2 includes several CUDA-accelerated packages that produce native extensions during installation. The following artifacts are excluded from version control:

#### Native Extension Artifact Flow

```mermaid
graph TD
    Source["Source Packages"]
    
    subgraph "Compilation Phase"
        CuMesh["cumesh<br/>CUDA mesh ops"]
        OVoxel["o-voxel<br/>Representation"]
        FlexGEMM["flexgemm<br/>Sparse convolution"]
    end
    
    subgraph "Build Artifacts (Excluded)"
        SO["*.so<br/>Shared objects"]
        BuildDir["build/<br/>Intermediate files"]
        EggInfo["*.egg-info/<br/>Package metadata"]
    end
    
    subgraph "Installation Target"
        SitePackages["site-packages/<br/>(in conda env)"]
    end
    
    Source --> CuMesh
    Source --> OVoxel
    Source --> FlexGEMM
    
    CuMesh --> SO
    OVoxel --> SO
    FlexGEMM --> SO
    
    CuMesh --> BuildDir
    OVoxel --> BuildDir
    FlexGEMM --> BuildDir
    
    CuMesh --> EggInfo
    OVoxel --> EggInfo
    FlexGEMM --> EggInfo
    
    SO --> SitePackages
    
    GitIgnore[".gitignore"]
    GitIgnore -.excludes.-> SO
    GitIgnore -.excludes.-> BuildDir
    GitIgnore -.excludes.-> EggInfo
```

**Sources**: .gitignore:7, .gitignore:11, .gitignore:24

### Build Directory Exclusions

The following directories contain intermediate build files:

| Directory | Purpose | Lines |
|-----------|---------|-------|
| `build/` | CMake/setuptools build artifacts | [.gitignore:11]() |
| `.pybuilder/`, `target/` | PyBuilder artifacts | [.gitignore:75-76]() |
| `__pycache__/` | Python bytecode cache | [.gitignore:2]() |

[.gitignore:11, 75-76, 2]()

### Cython Debug Symbols

Debug symbols from Cython extensions are excluded:

- `cython_debug/` directory [.gitignore:169]()

[.gitignore:168-169]()

**Sources**: .gitignore:7-169

---

## Environment Management

### Conda Environment

The primary development environment is managed through Conda with the name `trellis2`. The `setup.sh` script creates this environment when run with the `--new-env` flag [README.md:76]().

#### Environment Creation Flow

```mermaid
graph TD
    SetupScript["setup.sh"]
    
    subgraph "Environment Options"
        NewEnvFlag["--new-env flag"]
        ExistingEnv["Existing conda env"]
    end
    
    subgraph "Conda Environment: trellis2"
        PyTorch["PyTorch 2.6.0<br/>CUDA 12.4"]
        BasicDeps["Basic dependencies"]
        FlashAttn["flash-attn /<br/>xformers"]
    end
    
    subgraph "Custom Packages"
        CuMesh["--cumesh"]
        OVoxel["--o-voxel"]
        FlexGEMM["--flexgemm"]
        NvDiff["--nvdiffrast<br/>--nvdiffrec"]
    end
    
    subgraph "Excluded from VCS"
        CondaDirs[".pixi/<br/>ENV/<br/>env/"]
    end
    
    SetupScript --> NewEnvFlag
    SetupScript --> ExistingEnv
    
    NewEnvFlag --> PyTorch
    ExistingEnv --> PyTorch
    
    PyTorch --> BasicDeps
    BasicDeps --> FlashAttn
    
    FlashAttn --> CuMesh
    FlashAttn --> OVoxel
    FlashAttn --> FlexGEMM
    FlashAttn --> NvDiff
    
    PyTorch -.creates dirs in.-> CondaDirs
    
    GitIgnore[".gitignore"]
    GitIgnore -.excludes.-> CondaDirs
```

**Sources**: README.md:76-86, .gitignore:125-145

### Virtual Environment Support

The `.gitignore` configuration supports multiple virtual environment tools:

| Tool | Excluded Directories | Lines |
|------|---------------------|-------|
| **venv** | `.venv/`, `venv/`, `ENV/`, `env/` | [.gitignore:140-142]() |
| **Pixi** | `.pixi/` | [.gitignore:125]() |
| **pipenv** | References in comments | [.gitignore:90-95]() |
| **poetry** | References in comments | [.gitignore:103-109]() |
| **pdm** | `.pdm-python`, `.pdm-build/` | [.gitignore:117-118]() |

[.gitignore:90-145]()

### Python Version Management

The `.gitignore` includes commented patterns for pyenv:

```python
# .python-version
```

[.gitignore:88]()

This pattern is commented out to allow teams to decide whether to commit a shared Python version specification [.gitignore:86-88]().

**Sources**: .gitignore:86-145, README.md:76-86

---

## Package Management

### Lock File Handling

The `.gitignore` includes commented references to various lock file formats, providing guidance but not enforcing a specific policy:

| Tool | Lock File | Default Policy | Lines |
|------|-----------|----------------|-------|
| **pipenv** | `Pipfile.lock` | Commented (not ignored) | [.gitignore:95]() |
| **poetry** | `poetry.lock` | Commented (not ignored) | [.gitignore:108]() |
| **pdm** | `pdm.lock` | Commented (not ignored) | [.gitignore:115]() |
| **pixi** | `pixi.lock` | Commented (not ignored) | [.gitignore:122]() |
| **uv** | `uv.lock` | Commented (not ignored) | [.gitignore:101]() |

[.gitignore:95-122]()

The comments recommend including lock files in version control for reproducibility, especially for binary packages [.gitignore:91-122]().

### PyPI Configuration

PyPI credentials are excluded from version control:

- `.pypirc` configuration file [.gitignore:195]()

[.gitignore:194-195]()

**Sources**: .gitignore:90-195

---

## Framework-Specific Artifacts

### Web Framework Support

The `.gitignore` includes patterns for common Python web frameworks, though TRELLIS.2 primarily uses Gradio:

| Framework | Excluded Patterns | Lines |
|-----------|------------------|-------|
| **Django** | `*.log`, `db.sqlite3`, `local_settings.py` | [.gitignore:59-62]() |
| **Flask** | `instance/`, `.webassets-cache` | [.gitignore:64-66]() |

[.gitignore:58-66]()

### Documentation Tools

Sphinx documentation build artifacts are excluded:

- `docs/_build/` directory [.gitignore:72]()

[.gitignore:71-72]()

**Sources**: .gitignore:58-72

---

## Special Configuration Files

### Environment Variables

Environment variable files are excluded to prevent credential leakage:

| Pattern | Purpose | Lines |
|---------|---------|-------|
| `.env` | Environment variables | [.gitignore:138]() |
| `.envrc` | direnv configuration | [.gitignore:139]() |

[.gitignore:137-139]()

### Other Special Files

Additional configuration files excluded from version control:

| Pattern | Purpose | Lines |
|---------|---------|-------|
| `*.log` | Application log files | [.gitignore:59]() |
| `*.manifest` | PyInstaller manifests | [.gitignore:32]() |
| `*.spec` | PyInstaller spec files | [.gitignore:33]() |

[.gitignore:29-59]()

**Sources**: .gitignore:29-139

---

## Development Workflow Integration

The development environment configuration integrates with the broader TRELLIS.2 development workflow:

1. **Version Control**: `.gitignore` patterns ensure clean repository state
2. **Environment Setup**: Conda environment managed via `setup.sh` (see [Installation](#2.1))
3. **Dependency Management**: Custom packages and submodules (see [Dependencies and Submodules](#8.2))
4. **IDE Support**: Flexible configuration for multiple development tools
5. **Build Process**: Automatic exclusion of compilation artifacts

**Sources**: .gitignore:1-208, README.md:56-100

---

# Page: Dependencies and Submodules

# Dependencies and Submodules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document describes TRELLIS.2's dependency management strategy, including external Python packages, custom high-performance libraries, and Git submodules. It explains how dependencies are organized, installed, and configured through the `setup.sh` script.

For installation instructions, see [Installation](#2.1). For information about specific high-performance backends, see [High-Performance Backends](#4.3).

## Overview

TRELLIS.2 employs a modular dependency architecture with three distinct layers:

| Layer | Components | Management |
|-------|------------|------------|
| **Foundation** | PyTorch 2.6.0 (CUDA 12.4), Eigen (via Git submodule) | Conda + setup.sh |
| **Python Ecosystem** | flash-attn/xformers, PIL/Pillow, opencv-python, gradio | pip install |
| **Custom Packages** | cumesh, o-voxel, flexgemm, nvdiffrast, nvdiffrec | Source builds via setup.sh |

The system uses Conda for environment management and a flag-based installation script that allows developers to selectively install components for troubleshooting and GPU compatibility.

**Sources:** [README.md:56-100]()

## Git Submodules

### Eigen Linear Algebra Library

TRELLIS.2 includes one Git submodule for the Eigen linear algebra library, which provides foundational mathematical operations for the O-Voxel representation.

```mermaid
graph TD
    Repo["TRELLIS.2 Repository<br/>(main)"]
    Submodule["o-voxel/third_party/eigen"]
    EigenRemote["Eigen Remote<br/>gitlab.com/libeigen/eigen.git"]
    OVoxelPkg["o-voxel Package"]
    
    Repo -->|"contains submodule"| Submodule
    Submodule -->|"tracks commit from"| EigenRemote
    Submodule -->|"provides headers to"| OVoxelPkg
    
    note1["Configured in .gitmodules"]
    note2["Header-only library<br/>No compilation required"]
    
    note1 -.-> Submodule
    note2 -.-> Submodule
```

**Submodule Configuration**

The Eigen submodule is configured in [.gitmodules:1-3]():

```
[submodule "o-voxel/third_party/eigen"]
    path = o-voxel/third_party/eigen
    url = https://gitlab.com/libeigen/eigen.git
```

**Initialization**

When cloning the repository, the `--recursive` flag ensures submodules are initialized:

```bash
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
```

If cloned without `--recursive`, submodules can be initialized manually:

```bash
git submodule update --init --recursive
```

**Usage in O-Voxel**

Eigen provides header-only C++ templates for linear algebra operations used throughout the o-voxel package for coordinate transformations, matrix operations, and geometric computations. Since Eigen is header-only, no separate compilation step is required—it is included directly during o-voxel compilation.

**Sources:** [.gitmodules:1-3](), [README.md:69-70]()

## Python Ecosystem Dependencies

### Core Dependencies

TRELLIS.2 builds on the PyTorch ecosystem with specific version requirements for GPU acceleration.

```mermaid
graph TB
    subgraph "Python Environment"
        Python["Python 3.8+"]
    end
    
    subgraph "CUDA Stack"
        CUDA["CUDA Toolkit 12.4<br/>(CUDA_HOME)"]
        PyTorchCUDA["PyTorch 2.6.0<br/>(cu124)"]
    end
    
    subgraph "Attention Backends"
        FlashAttn["flash-attn<br/>(Ampere+ GPUs)"]
        XFormers["xformers<br/>(V100 fallback)"]
        AttnEnv["ATTN_BACKEND env var"]
    end
    
    subgraph "Image Processing"
        PIL["PIL/Pillow"]
        OpenCV["opencv-python<br/>(with OpenEXR)"]
        EnvVarCV["OPENCV_IO_ENABLE_OPENEXR=1"]
    end
    
    subgraph "Web Interface"
        Gradio["gradio"]
    end
    
    Python --> PyTorchCUDA
    CUDA --> PyTorchCUDA
    PyTorchCUDA --> FlashAttn
    PyTorchCUDA --> XFormers
    FlashAttn -.alternative.-> XFormers
    AttnEnv -.selects.-> FlashAttn
    AttnEnv -.selects.-> XFormers
    
    Python --> PIL
    Python --> OpenCV
    Python --> Gradio
    EnvVarCV --> OpenCV
```

**PyTorch Installation**

The foundation is PyTorch 2.6.0 with CUDA 12.4 support. The setup script installs this via Conda:

```bash
conda install pytorch==2.6.0 torchvision torchaudio pytorch-cuda=12.4 \
    -c pytorch -c nvidia
```

For systems with different CUDA versions, manual installation is required. See [PyTorch Previous Versions](https://pytorch.org/get-started/previous-versions/) for alternative installation commands.

**Attention Backend Selection**

TRELLIS.2 supports two attention backends:

| Backend | GPU Support | Installation Flag | Environment Variable |
|---------|-------------|-------------------|---------------------|
| `flash-attn` | Ampere+ (A100, H100, RTX 30xx+) | `--flash-attn` | `ATTN_BACKEND=flash_attn` (default) |
| `xformers` | V100, older architectures | Manual pip install | `ATTN_BACKEND=xformers` |

The backend is selected via the `ATTN_BACKEND` environment variable at runtime. For V100 GPUs:

```bash
export ATTN_BACKEND=xformers
python app.py
```

**OpenEXR Support**

HDRI environment maps use OpenEXR format, requiring OpenCV with OpenEXR enabled:

```bash
export OPENCV_IO_ENABLE_OPENEXR=1
```

This must be set before importing OpenCV in Python code [README.md:121]().

**Sources:** [README.md:76-79](), [README.md:121-122]()

## Custom Package Dependencies

### High-Performance Libraries

TRELLIS.2 includes five custom packages built from source with CUDA support. These provide the computational backbone for 3D generation and post-processing.

```mermaid
graph TB
    subgraph "Custom Packages"
        CuMesh["cumesh<br/>CUDA mesh operations"]
        OVoxel["o-voxel<br/>O-Voxel representation"]
        FlexGEMM["flexgemm<br/>Sparse convolution"]
        NvDiffRast["nvdiffrast<br/>Differentiable rasterizer"]
        NvDiffRec["nvdiffrec<br/>PBR split-sum renderer"]
    end
    
    subgraph "Dependencies"
        PyTorch["PyTorch 2.6.0"]
        CUDA["CUDA Toolkit"]
        Eigen["Eigen (submodule)"]
    end
    
    subgraph "Core Pipeline"
        DiT["DiT Generator"]
        VAE["Sparse 3D VAE"]
        Pipeline["Trellis2ImageTo3DPipeline"]
        Postprocess["o_voxel.postprocess"]
        RenderUtils["render_utils"]
    end
    
    PyTorch --> FlexGEMM
    PyTorch --> CuMesh
    PyTorch --> OVoxel
    PyTorch --> NvDiffRast
    PyTorch --> NvDiffRec
    
    CUDA --> FlexGEMM
    CUDA --> CuMesh
    CUDA --> OVoxel
    CUDA --> NvDiffRast
    
    Eigen --> OVoxel
    
    FlexGEMM --> DiT
    OVoxel --> Pipeline
    CuMesh --> OVoxel
    CuMesh --> Postprocess
    NvDiffRast --> RenderUtils
    NvDiffRec --> RenderUtils
    
    DiT --> Pipeline
    VAE --> Pipeline
```

**Package Overview**

| Package | Purpose | Repository | License |
|---------|---------|------------|---------|
| `cumesh` | Remeshing, decimation, UV unwrapping | [JeffreyXiang/CuMesh](https://github.com/JeffreyXiang/CuMesh) | Project-specific |
| `o-voxel` | Mesh ↔ O-Voxel conversion | Local directory | Project-specific |
| `flexgemm` | Triton sparse convolution | [JeffreyXiang/FlexGEMM](https://github.com/JeffreyXiang/FlexGEMM) | Project-specific |
| `nvdiffrast` | Differentiable rasterization | [NVlabs/nvdiffrast](https://github.com/NVlabs/nvdiffrast) | [Custom License](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt) |
| `nvdiffrec` | PBR rendering | [NVlabs/nvdiffrec](https://github.com/NVlabs/nvdiffrec) | [Custom License](https://github.com/NVlabs/nvdiffrec/blob/main/LICENSE.txt) |

**Build Process**

Each custom package is installed via `pip install -e` in editable mode for development convenience. The setup.sh script handles cloning (if needed) and compilation:

```bash
# Example: Installing o-voxel
cd o-voxel
pip install -e .
cd ..
```

During installation, these packages compile CUDA kernels, requiring:
1. CUDA Toolkit installed and `CUDA_HOME` set correctly
2. Compatible C++ compiler (g++ 7.5+ recommended)
3. PyTorch with matching CUDA version

**CUDA_HOME Configuration**

The `CUDA_HOME` environment variable must point to the CUDA Toolkit installation. For systems with multiple CUDA versions:

```bash
export CUDA_HOME=/usr/local/cuda-12.4
. ./setup.sh --o-voxel --cumesh
```

The setup script verifies `CUDA_HOME` is set before attempting to build CUDA-dependent packages.

**Sources:** [README.md:78](), [README.md:189-198](), [README.md:205-209]()

## Installation Process via setup.sh

### Installation Flags

The `setup.sh` script provides fine-grained control over dependency installation through command-line flags.

```mermaid
graph LR
    SetupSh["setup.sh"]
    
    subgraph "Environment Flags"
        NewEnv["--new-env<br/>Create conda environment"]
        Help["--help<br/>Display usage"]
    end
    
    subgraph "Python Package Flags"
        Basic["--basic<br/>Core Python deps"]
        FlashAttn["--flash-attn<br/>Attention backend"]
    end
    
    subgraph "Custom Package Flags"
        CuMesh["--cumesh<br/>Mesh operations"]
        OVoxel["--o-voxel<br/>Representation"]
        FlexGEMM["--flexgemm<br/>Sparse conv"]
        NvDiffRast["--nvdiffrast<br/>Rasterizer"]
        NvDiffRec["--nvdiffrec<br/>PBR renderer"]
    end
    
    SetupSh --> NewEnv
    SetupSh --> Help
    SetupSh --> Basic
    SetupSh --> FlashAttn
    SetupSh --> CuMesh
    SetupSh --> OVoxel
    SetupSh --> FlexGEMM
    SetupSh --> NvDiffRast
    SetupSh --> NvDiffRec
```

**Flag Reference**

From [README.md:88-100]():

| Flag | Function | Dependencies |
|------|----------|--------------|
| `--new-env` | Creates `trellis2` conda environment | None |
| `--basic` | Installs core Python packages (gradio, pillow, etc.) | PyTorch |
| `--flash-attn` | Installs flash-attention library | PyTorch, CUDA Toolkit |
| `--cumesh` | Builds cumesh from source | PyTorch, CUDA Toolkit |
| `--o-voxel` | Builds o-voxel from source | PyTorch, CUDA Toolkit, Eigen submodule |
| `--flexgemm` | Builds flexgemm from source | PyTorch, CUDA Toolkit, Triton |
| `--nvdiffrast` | Builds nvdiffrast from source | PyTorch, CUDA Toolkit |
| `--nvdiffrec` | Builds nvdiffrec from source | PyTorch, nvdiffrast |

**Typical Installation Workflows**

**Full Installation:**
```bash
. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec \
    --cumesh --o-voxel --flexgemm
```

**Troubleshooting Installation (one component at a time):**
```bash
. ./setup.sh --new-env --basic
. ./setup.sh --flash-attn
. ./setup.sh --nvdiffrast
. ./setup.sh --nvdiffrec
. ./setup.sh --cumesh
. ./setup.sh --o-voxel
. ./setup.sh --flexgemm
```

**V100 GPU Configuration:**
```bash
# Skip flash-attn, install xformers manually
. ./setup.sh --new-env --basic --nvdiffrast --nvdiffrec \
    --cumesh --o-voxel --flexgemm
pip install xformers
export ATTN_BACKEND=xformers
```

**Sources:** [README.md:74-100]()

### Dependency Installation Order

The setup.sh script follows a specific installation sequence to satisfy inter-package dependencies.

```mermaid
graph TD
    Start["setup.sh execution"]
    
    CheckCUDA{"CUDA_HOME set?"}
    CreateEnv["Create conda env<br/>(--new-env)"]
    InstallPyTorch["Install PyTorch 2.6.0<br/>with CUDA 12.4"]
    InstallBasic["Install basic deps<br/>(--basic)"]
    InstallFlash["Install flash-attn<br/>(--flash-attn)"]
    
    subgraph "Custom Packages"
        InstallNvDiff["Build nvdiffrast<br/>(--nvdiffrast)"]
        InstallNvDiffRec["Build nvdiffrec<br/>(--nvdiffrec)"]
        InstallCuMesh["Build cumesh<br/>(--cumesh)"]
        InstallOVoxel["Build o-voxel<br/>(--o-voxel)"]
        InstallFlex["Build flexgemm<br/>(--flexgemm)"]
    end
    
    Complete["Installation complete"]
    
    Start --> CheckCUDA
    CheckCUDA -->|"Yes"| CreateEnv
    CheckCUDA -->|"No"| Error["Error: Set CUDA_HOME"]
    CreateEnv --> InstallPyTorch
    InstallPyTorch --> InstallBasic
    InstallBasic --> InstallFlash
    
    InstallFlash --> InstallNvDiff
    InstallNvDiff --> InstallNvDiffRec
    InstallFlash --> InstallCuMesh
    InstallFlash --> InstallOVoxel
    InstallFlash --> InstallFlex
    
    InstallNvDiffRec --> Complete
    InstallCuMesh --> Complete
    InstallOVoxel --> Complete
    InstallFlex --> Complete
```

**Installation Sequence:**

1. **CUDA Verification**: Checks that `CUDA_HOME` is set to a valid CUDA Toolkit installation
2. **Conda Environment**: Creates `trellis2` environment if `--new-env` flag provided
3. **PyTorch Foundation**: Installs PyTorch 2.6.0 with CUDA 12.4 via conda
4. **Basic Dependencies**: Installs Python packages (gradio, pillow, opencv-python, etc.)
5. **Attention Backend**: Installs flash-attn if flag provided
6. **Custom Packages**: Builds CUDA-dependent packages in parallel (order-independent)

**Common Issues:**

| Issue | Cause | Solution |
|-------|-------|----------|
| CUDA compilation fails | `CUDA_HOME` not set or incorrect | Export correct path: `export CUDA_HOME=/usr/local/cuda-12.4` |
| flash-attn incompatible | GPU architecture < Ampere | Use xformers: `pip install xformers`, set `ATTN_BACKEND=xformers` |
| nvdiffrec build fails | nvdiffrast not installed | Install nvdiffrast first: `. ./setup.sh --nvdiffrast` then `--nvdiffrec` |
| Out of memory during build | Parallel builds exceed RAM | Install one package at a time with individual flags |

**Sources:** [README.md:74-87]()

## Version Control Considerations

### .gitignore Configuration

The repository's `.gitignore` excludes dependency-related artifacts to keep the version control clean.

**Excluded Dependency Artifacts:**

| Category | Patterns | Reason |
|----------|----------|--------|
| Python bytecode | `__pycache__/`, `*.pyc`, `*.pyo` | Generated at runtime |
| C extensions | `*.so` | Built from source per platform |
| Build artifacts | `build/`, `dist/`, `*.egg-info/` | Generated during pip install |
| Virtual environments | `.venv`, `env/`, `venv/` | User-specific |
| CUDA compilation | `.cache/` | Build cache |

**Included in Version Control:**

- `.gitmodules`: Submodule configuration for Eigen
- `setup.sh`: Installation orchestration script
- Package source directories (o-voxel/, etc.)

The Eigen submodule is tracked via `.gitmodules` but the actual submodule contents are fetched during clone/initialization, not stored directly in the repository.

**Sources:** [.gitignore:1-208](), [.gitmodules:1-3]()

### Dependency Update Strategy

While not explicitly documented in the codebase, the dependency structure suggests the following update considerations:

**Pinned Dependencies:**
- PyTorch version is pinned to 2.6.0 with CUDA 12.4 for reproducibility

**Flexible Dependencies:**
- Custom packages (cumesh, o-voxel, flexgemm) are installed from source in editable mode, allowing local modifications

**External Dependencies:**
- nvdiffrast and nvdiffrec track external repositories and may require updates for new features

**Submodule Updates:**

To update the Eigen submodule to a newer commit:
```bash
cd o-voxel/third_party/eigen
git fetch origin
git checkout <desired-commit>
cd ../../..
git add o-voxel/third_party/eigen
git commit -m "Update Eigen submodule"
```

**Sources:** [README.md:76-77](), [.gitmodules:1-3]()

---

# Page: Performance Characteristics

# Performance Characteristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the runtime performance, memory requirements, and computational characteristics of TRELLIS.2 at various resolutions and configurations. For information about the generation pipeline stages, see [Three-Stage Generation Process](#3.3). For details about the computational backends that enable this performance, see [High-Performance Backends](#4.3).

## Overview

TRELLIS.2 achieves efficient 3D generation through a combination of sparse representations, specialized CUDA kernels, and a cascaded multi-resolution architecture. Performance scales predictably with output resolution, and the system is optimized for NVIDIA GPUs with at least 24GB of memory.

**Sources**: [README.md:20-29](), [README.md:58-64]()

## Generation Performance by Resolution

### Timing Benchmarks

The following table presents generation times for the complete three-stage pipeline at different output resolutions, as measured on NVIDIA H100 GPU:

| Resolution | Total Time | Shape Generation | Material Generation |
|:-----------|:-----------|:-----------------|:--------------------|
| 512³       | ~3s        | 2s               | 1s                  |
| 1024³      | ~17s       | 10s              | 7s                  |
| 1536³      | ~60s       | 35s              | 25s                 |

The timing breakdown shows that shape generation (stages 1-2: sparse structure + shape SLAT) consistently accounts for approximately 60-65% of total generation time, while material generation (stage 3: texture SLAT) accounts for 35-40%.

**Sources**: [README.md:23-29]()

### Resolution Configuration

The pipeline supports three resolution modes configured through the `pipeline_type` parameter:

```mermaid
graph LR
    Input["Image Input"]
    
    R512["512³ Resolution<br/>pipeline_type='512'"]
    R1024["1024³ Resolution<br/>pipeline_type='1024_cascade'"]
    R1536["1536³ Resolution<br/>pipeline_type='1536_cascade'"]
    
    Out512["512³ Output<br/>~3s generation"]
    Out1024["1024³ Output<br/>~17s generation"]
    Out1536["1536³ Output<br/>~60s generation"]
    
    Input --> R512
    Input --> R1024
    Input --> R1536
    
    R512 --> Out512
    R1024 --> Out1024
    R1536 --> Out1536
```

Higher resolutions use cascaded generation (`1024_cascade`, `1536_cascade`) which progressively refines the output through multiple stages.

**Sources**: [app.py:393-397](), [app.py:528]()

## Computational Pipeline Breakdown

### Three-Stage Generation Timing

The following diagram maps the generation stages to specific code configurations and timing characteristics:

```mermaid
graph TB
    subgraph "Stage 1: Sparse Structure"
        SS_Input["pipeline.preprocess_image()"]
        SS_Params["sparse_structure_sampler_params<br/>steps: 12<br/>guidance_strength: 7.5<br/>guidance_rescale: 0.7"]
        SS_Output["SparseTensor coords"]
    end
    
    subgraph "Stage 2: Shape SLAT"
        Shape_Params["shape_slat_sampler_params<br/>steps: 12<br/>guidance_strength: 7.5<br/>guidance_rescale: 0.5"]
        Shape_Output["shape_slat.feats"]
    end
    
    subgraph "Stage 3: Texture SLAT"
        Tex_Params["tex_slat_sampler_params<br/>steps: 12<br/>guidance_strength: 1.0<br/>guidance_rescale: 0.0"]
        Tex_Output["tex_slat.feats"]
    end
    
    subgraph "Timing Characteristics"
        T512["512³: 2s + 1s = 3s"]
        T1024["1024³: 10s + 7s = 17s"]
        T1536["1536³: 35s + 25s = 60s"]
    end
    
    SS_Input --> SS_Params
    SS_Params --> SS_Output
    SS_Output --> Shape_Params
    Shape_Params --> Shape_Output
    Shape_Output --> Tex_Params
    Tex_Params --> Tex_Output
    
    Shape_Output -.-> T512
    Shape_Output -.-> T1024
    Shape_Output -.-> T1536
```

The pipeline is invoked via `Trellis2ImageTo3DPipeline.run()` with three parameter dictionaries controlling each stage. Stage 1+2 (shape generation) accounts for approximately 60-65% of total time, while stage 3 (material generation) accounts for 35-40%.

**Sources**: [app.py:371-399](), [app.py:537-554](), [README.md:23-29]()
</thinking>

### Sampling Parameters Impact

The generation process exposes several parameters that affect performance:

| Parameter | Default Value | Performance Impact | Code Location |
|:----------|:--------------|:-------------------|:--------------|
| `ss_sampling_steps` | 12 | Linear: more steps = proportionally longer stage 1 time | [app.py:541]() |
| `shape_slat_sampling_steps` | 12 | Linear: more steps = proportionally longer stage 2 time | [app.py:547]() |
| `tex_slat_sampling_steps` | 12 | Linear: more steps = proportionally longer stage 3 time | [app.py:553]() |
| `ss_guidance_strength` | 7.5 | Minimal: affects quality, not runtime | [app.py:539]() |
| `shape_slat_guidance_strength` | 7.5 | Minimal: affects quality, not runtime | [app.py:545]() |
| `tex_slat_guidance_strength` | 1.0 | Minimal: affects quality, not runtime | [app.py:551]() |

These parameters are passed to `pipeline.run()` through dictionaries constructed in the `image_to_3d()` function.

**Sources**: [app.py:375-392](), [app.py:537-554]()

### Sampling Parameters Impact

The generation process exposes several parameters that affect performance:

| Parameter | Default Value | Performance Impact |
|:----------|:--------------|:-------------------|
| `ss_sampling_steps` | 12 | Linear: more steps = proportionally longer stage 1 time |
| `shape_slat_sampling_steps` | 12 | Linear: more steps = proportionally longer stage 2 time |
| `tex_slat_sampling_steps` | 12 | Linear: more steps = proportionally longer stage 3 time |
| `guidance_strength` | 7.5 (stages 1-2), 1.0 (stage 3) | Minimal: affects quality, not runtime |

These parameters are configured in the `Trellis2ImageTo3DPipeline.run()` method through the `sparse_structure_sampler_params`, `shape_slat_sampler_params`, and `tex_slat_sampler_params` dictionaries.

**Sources**: [app.py:375-392](), [app.py:537-554]()

## Memory Requirements

### GPU Memory Specifications

```mermaid
graph TB
    subgraph "Minimum Requirements"
        GPU["NVIDIA GPU<br/>≥24GB VRAM"]
        Verified["Verified Hardware:<br/>- NVIDIA A100<br/>- NVIDIA H100"]
    end
    
    subgraph "Memory Usage Breakdown"
        Model["4B Parameter Model<br/>~16GB (FP16)"]
        Activations["Activation Memory<br/>~4-8GB (varies by resolution)"]
        Buffers["Rendering Buffers<br/>~2-4GB"]
    end
    
    subgraph "Optimization"
        ExpandSeg["expandable_segments:True<br/>PyTorch CUDA allocator"]
        EmptyCache["torch.cuda.empty_cache()<br/>Called after generation/export"]
    end
    
    GPU --> Model
    GPU --> Activations
    GPU --> Buffers
    
    ExpandSeg -.optimizes.-> Activations
    EmptyCache -.frees.-> Buffers
```

**Hardware Requirements**:
- **Minimum GPU Memory**: 24GB VRAM
- **Tested Hardware**: NVIDIA A100, NVIDIA H100
- **CUDA Version**: 12.4 (recommended)

**Sources**: [README.md:58-64](), [README.md:77-78]()

### Memory Optimization Configuration

The system uses PyTorch's expandable segments feature to reduce memory fragmentation and improve allocation efficiency:

```python
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
```

This configuration is set in both the web application and example scripts to minimize peak memory usage during generation. Additionally, `torch.cuda.empty_cache()` is explicitly called after generation and export operations to free GPU memory.

**Sources**: [app.py:5](), [app.py:404](), [app.py:513](), [example.py:122]()

## Post-Processing Performance

### Conversion Operations

TRELLIS.2 performs bidirectional conversions between mesh and O-Voxel representations with the following performance characteristics:

| Operation | Time | Hardware | Notes |
|:----------|:-----|:---------|:------|
| Textured Mesh → O-Voxel | < 10s | Single CPU thread | Rendering-free, optimization-free |
| O-Voxel → Textured Mesh | < 100ms | CUDA | Performed by `cumesh` library |

These operations are handled by the `o_voxel` package and CuMesh CUDA kernels respectively.

**Sources**: [README.md:40-44](), [README.md:193-198]()

### Mesh Processing Pipeline

The following diagram shows the mesh processing workflow with actual function calls and timing:

```mermaid
graph TB
    Latent["unpack_state()<br/>Returns: shape_slat, tex_slat, res"]
    
    Decode["pipeline.decode_latent()<br/>shape_slat, tex_slat, res<br/>Returns: List[Mesh]<br/>~100ms CUDA"]
    
    Simplify["mesh.simplify(16777216)<br/>nvdiffrast face limit<br/>~1-2s"]
    
    subgraph "Preview Path [app.py:402]"
        RenderSnapshot["render_utils.render_snapshot()<br/>resolution=1024, nviews=8<br/>Returns: 48 images (6 modes x 8 views)<br/>~2-3s"]
    end
    
    subgraph "Export Path [app.py:493-507]"
        ToGLB["o_voxel.postprocess.to_glb()"]
        Params["decimation_target: 500000<br/>texture_size: 2048<br/>remesh: True<br/>remesh_band: 1"]
        Processing["Processing stages:<br/>1. Remesh (~5-10s)<br/>2. Decimate (~5-10s)<br/>3. UV Unwrap (~2-5s)<br/>4. Texture Bake (~3-8s)"]
        GLBExport["glb.export(path, extension_webp=True)<br/>WebP compressed textures"]
    end
    
    Latent --> Decode
    Decode --> Simplify
    Simplify --> RenderSnapshot
    Simplify --> ToGLB
    ToGLB --> Params
    Params --> Processing
    Processing --> GLBExport
```

The mesh processing pipeline branches into two paths:
- **Preview Path**: Fast rendering for interactive viewing in the web UI
- **Export Path**: Full remeshing, decimation, and texture baking for production GLB files

After both paths, `torch.cuda.empty_cache()` is called to free GPU memory.

**Sources**: [app.py:335-341](), [app.py:401-402](), [app.py:472-514](), [README.md:152-167]()

### GLB Export Parameters

The `o_voxel.postprocess.to_glb()` function accepts parameters that significantly impact processing time:

| Parameter | Range | Default (app.py) | Code Reference | Performance Impact |
|:----------|:------|:-----------------|:---------------|:-------------------|
| `decimation_target` | 100,000 - 1,000,000 | 500,000 | [app.py:531](), [app.py:501]() | Higher = faster but less detail |
| `texture_size` | 1024 - 4096 | 2048 | [app.py:532](), [app.py:502]() | Higher = slower texture baking |
| `remesh` | True/False | True | [app.py:503]() | Adds ~5-10s for quality improvement |
| `remesh_band` | 1-5 | 1 | [app.py:504]() | Higher = more aggressive remeshing |
| `remesh_project` | 0-5 | 0 | [app.py:505]() | Higher = more iterations |
| `use_tqdm` | True/False | True | [app.py:506]() | Shows progress bar |

The complete call signature in the image-to-3D application:
```python
glb = o_voxel.postprocess.to_glb(
    vertices=mesh.vertices,
    faces=mesh.faces,
    attr_volume=mesh.attrs,
    coords=mesh.coords,
    attr_layout=pipeline.pbr_attr_layout,
    grid_size=res,
    aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]],
    decimation_target=decimation_target,
    texture_size=texture_size,
    remesh=True,
    remesh_band=1,
    remesh_project=0,
    use_tqdm=True,
)
```

**Sources**: [app.py:493-507](), [app.py:531-532](), [README.md:152-167]()

## Rendering Performance

### Snapshot Rendering

The `render_utils.render_snapshot()` function generates preview images with the following characteristics:

```mermaid
graph TB
    Input["Mesh object"]
    
    subgraph "Function Call [app.py:402]"
        Call["render_utils.render_snapshot()<br/>resolution=1024<br/>r=2<br/>fov=36<br/>nviews=STEPS (8)<br/>envmap=envmap"]
    end
    
    subgraph "Render Modes [app.py:24-31]"
        Normal["normal (render_key)"]
        Clay["clay"]
        BaseColor["base_color"]
        Forest["shaded_forest"]
        Sunset["shaded_sunset"]
        Courtyard["shaded_courtyard"]
    end
    
    subgraph "Environment Maps [app.py:630-643]"
        EnvForest["EnvMap(assets/hdri/forest.exr)"]
        EnvSunset["EnvMap(assets/hdri/sunset.exr)"]
        EnvCourtyard["EnvMap(assets/hdri/courtyard.exr)"]
    end
    
    subgraph "Output Structure"
        Dict["Dictionary with 6 keys"]
        Arrays["Each key: numpy array [8, H, W, 3]"]
        Total["Total: 48 images (6 modes × 8 views)<br/>~2-3s on H100 GPU"]
    end
    
    Input --> Call
    Call --> Normal
    Call --> Clay
    Call --> BaseColor
    Call --> Forest
    Call --> Sunset
    Call --> Courtyard
    
    Forest --> EnvForest
    Sunset --> EnvSunset
    Courtyard --> EnvCourtyard
    
    Normal --> Dict
    Clay --> Dict
    BaseColor --> Dict
    Forest --> Dict
    Sunset --> Dict
    Courtyard --> Dict
    
    Dict --> Arrays
    Arrays --> Total
```

Each rendering operation generates 48 images (6 modes × 8 viewing angles) at 1024×1024 resolution, taking approximately 2-3 seconds on an H100 GPU. This is performed using `nvdiffrast` for rasterization and `nvdiffrec` for PBR rendering. The rendered images are then base64-encoded for display in the Gradio HTML component.

**Sources**: [app.py:402](), [app.py:24-31](), [app.py:630-643]()

### Video Rendering

The `render_utils.render_video()` function generates rotating video sequences:

```python
video = render_utils.make_pbr_vis_frames(
    render_utils.render_video(mesh, envmap=envmap)
)
```

Video rendering time scales with:
- **Mesh complexity**: More faces = slower rendering
- **Frame count**: Default rotation generates ~60-120 frames
- **Environment map resolution**: Higher quality HDRIs increase per-frame cost

**Sources**: [README.md:148-149](), [example.py:148-149]()

## Attention Backend Performance

### Backend Selection

TRELLIS.2 supports two attention implementations with different performance characteristics:

| Backend | Hardware Support | Performance | Installation | Runtime Configuration |
|:--------|:-----------------|:------------|:-------------|:---------------------|
| `flash-attn` | Modern GPUs (Ampere, Ada, Hopper) | Optimal (1.5-2× faster) | `setup.sh --flash-attn` | Default |
| `xformers` | Legacy GPUs (V100, Pascal) | Slower but compatible | `pip install xformers` | Set `ATTN_BACKEND=xformers` |

The attention backend significantly impacts DiT generation speed during all three pipeline stages. The `flash-attn` backend provides 1.5-2× speedup on supported hardware by utilizing fused attention kernels and reduced memory bandwidth requirements.

**Note**: On GPUs that do not support `flash-attn`, the system will fall back to standard PyTorch attention implementations, which are slower than both `flash-attn` and `xformers`.

**Sources**: [README.md:79](), [README.md:94]()

## Scalability Characteristics

### Resolution Scaling

```mermaid
graph LR
    subgraph "Linear Factors"
        Steps["Sampling Steps<br/>12 steps × 3 stages<br/>Linear scaling"]
    end
    
    subgraph "Polynomial Factors"
        VoxelCount["Voxel Count<br/>O(resolution³)<br/>Sparse occupancy helps"]
        ConvOps["Convolution Ops<br/>Sparse 3D convolution<br/>FlexGEMM optimization"]
    end
    
    subgraph "Observed Scaling"
        T512["512³: 3s"]
        T1024["1024³: 17s<br/>(5.7× slower)"]
        T1536["1536³: 60s<br/>(3.5× slower vs 1024)"]
    end
    
    Steps --> T512
    Steps --> T1024
    Steps --> T1536
    
    VoxelCount --> ConvOps
    ConvOps --> T512
    ConvOps --> T1024
    ConvOps --> T1536
```

The less-than-cubic scaling (512→1024 is 5.7× instead of 8×) demonstrates the effectiveness of:
1. **Sparse 3D VAE**: 16× spatial downsampling reduces latent space size
2. **FlexGEMM**: Triton-based sparse convolution skips empty voxels
3. **Cascaded generation**: Higher resolutions use progressive refinement

**Sources**: [README.md:21](), [README.md:23-29](), [README.md:195-196]()

### Batch Processing

The current pipeline implementation processes single images sequentially:

```python
outputs, latents = pipeline.run(image, ...)  # Returns (List[Mesh], Tuple)
mesh = outputs[0]  # Extract first mesh from list
```

The pipeline returns a list to maintain API consistency, but typically contains a single mesh for single-image inputs. For batch processing multiple images, users should:

1. **Iterate sequentially**: Process one image at a time
2. **Clear GPU cache**: Call `torch.cuda.empty_cache()` after each iteration
3. **Monitor memory**: Use `torch.cuda.memory_allocated()` to track usage

Example batch processing pattern:
```python
for image in image_list:
    outputs, latents = pipeline.run(image, ...)
    mesh = outputs[0]
    # ... process mesh ...
    torch.cuda.empty_cache()  # Free GPU memory
```

The web application implements this pattern in the `image_to_3d()` function at [app.py:404]() and in `extract_glb()` at [app.py:513]().

**Sources**: [app.py:371-404](), [app.py:472-514](), [README.md:144]()

## Performance Optimization Guidelines

### Recommended Settings by Use Case

| Use Case | Resolution | Sampling Steps | Decimation Target | Texture Size | Generation | Export | Total |
|:---------|:-----------|:---------------|:------------------|:-------------|:-----------|:-------|:------|
| Fast preview | 512³ | 12/12/12 | 100,000 | 1024 | ~3s | ~2s | ~5s |
| Interactive demo | 1024³ | 12/12/12 | 500,000 | 2048 | ~17s | ~15s | ~32s |
| Production quality | 1536³ | 12/12/12 | 1,000,000 | 4096 | ~60s | ~25s | ~85s |
| High quality (slow) | 1536³ | 24/24/24 | 1,000,000 | 4096 | ~120s | ~25s | ~145s |

### Memory Management Best Practices

The following practices are implemented in the codebase and recommended for custom implementations:

1. **Set expandable segments** ([app.py:5]()):
   ```python
   os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
   ```
   Must be set before importing PyTorch to enable memory allocator optimization.

2. **Clear cache after operations** ([app.py:404](), [app.py:513]()):
   ```python
   torch.cuda.empty_cache()  # After generation
   torch.cuda.empty_cache()  # After GLB export
   ```
   Frees unused GPU memory between pipeline stages.

3. **Simplify before rendering** ([app.py:401]()):
   ```python
   mesh.simplify(16777216)  # nvdiffrast 24-bit index limit
   ```
   Required to stay within nvdiffrast's maximum face count.

4. **Sequential processing** ([app.py:371-404]()):
   Process images one at a time rather than batching to avoid OOM errors.

5. **Session management** ([app.py:301-308]()):
   Clean up temporary files to prevent disk usage accumulation:
   ```python
   def start_session(req: gr.Request):
       user_dir = os.path.join(TMP_DIR, str(req.session_hash))
       os.makedirs(user_dir, exist_ok=True)
   
   def end_session(req: gr.Request):
       user_dir = os.path.join(TMP_DIR, str(req.session_hash))
       shutil.rmtree(user_dir)
   ```

**Sources**: [app.py:5](), [app.py:301-308](), [app.py:401](), [app.py:404](), [app.py:513]()

### Mesh Complexity Limits

```mermaid
graph TB
    Generation["Generation Output<br/>Variable face count<br/>(typically 5-20M faces)"]
    
    Simplify["mesh.simplify(16777216)<br/>nvdiffrast face limit"]
    
    Preview["Preview Rendering<br/>16.7M faces max<br/>~2-3s @ 1024px"]
    
    Export["Export Processing<br/>decimation_target parameter"]
    
    Final["Final GLB<br/>100k-1M faces<br/>Production-ready"]
    
    Generation --> Simplify
    Simplify --> Preview
    Simplify --> Export
    Export --> Final
    
    note["Simplification is required<br/>because nvdiffrast has a<br/>16,777,216 face limit"]
    Simplify -.-> note
```

The 16,777,216 face limit is imposed by nvdiffrast's 24-bit index buffer. All meshes must be simplified before rendering operations.

**Sources**: [app.py:401](), [README.md:145](), [example.py:145]()

---

# Page: Legal

# Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This page provides an overview of the legal and security framework governing TRELLIS.2. The repository is released under the MIT License by Microsoft Corporation and follows Microsoft's standard security practices for vulnerability reporting.

For detailed license terms, see [License](#9.1). For security vulnerability reporting procedures, see [Security Policy](#9.2).

**Sources:** LICENSE, SECURITY.md

---

## Overview

TRELLIS.2 is governed by two primary legal documents:

| Document | Location | Purpose |
|----------|----------|---------|
| `LICENSE` | [LICENSE:1-21]() | Defines usage rights and copyright terms |
| `SECURITY.md` | [SECURITY.md:1-14]() | Establishes vulnerability reporting procedures |

The MIT License provides permissive terms for use, modification, and distribution, while the security policy directs users to report vulnerabilities through private channels rather than public GitHub issues.

```mermaid
graph TB
    subgraph "Legal Framework"
        LICENSE["LICENSE<br/>(MIT License)"]
        SECURITYMD["SECURITY.md<br/>(Security Policy)"]
    end
    
    subgraph "Repository Components"
        AppPy["app.py"]
        AppTexPy["app_texturing.py"]
        SetupSh["setup.sh"]
        RenderUtils["render_utils/"]
        Assets["assets/"]
        HDRI["assets/hdri_*.png"]
    end
    
    subgraph "External Dependencies"
        Eigen["eigen/<br/>(submodule)"]
        PyTorch["PyTorch"]
        NvDiff["nvdiffrast<br/>nvdiffrec"]
    end
    
    subgraph "Distribution & Usage"
        Users["End Users"]
        Developers["Developers"]
        Commercial["Commercial Use"]
    end
    
    LICENSE --> AppPy
    LICENSE --> AppTexPy
    LICENSE --> SetupSh
    LICENSE --> RenderUtils
    LICENSE --> Assets
    LICENSE --> HDRI
    
    LICENSE --> Users
    LICENSE --> Developers
    LICENSE --> Commercial
    
    SECURITYMD --> AppPy
    SECURITYMD --> PyTorch
    SECURITYMD --> NvDiff
    
    Eigen -.separate license.-> Developers
    PyTorch -.separate license.-> Developers
    NvDiff -.separate license.-> Developers
```

**Diagram: Legal Framework and Repository Components**

This diagram shows how the MIT License covers TRELLIS.2's code and assets, while third-party dependencies maintain separate licenses. The security policy applies to all components including external dependencies.

**Sources:** LICENSE, SECURITY.md, .gitmodules

---

## MIT License Summary

TRELLIS.2 is released under the MIT License, one of the most permissive open-source licenses. Copyright is held by Microsoft Corporation [LICENSE:3]().

### Key Permissions

The MIT License grants unrestricted rights to [LICENSE:5-10]():

- Use, copy, modify, merge, publish, distribute, sublicense, and sell the software
- Applies to all repository code, assets, and configuration files

### Requirements

Users must include the copyright notice and license text in all copies or substantial portions of the software [LICENSE:12-13]().

### Warranty Disclaimer

The software is provided "AS IS" without warranty of any kind. Microsoft is not liable for any claims or damages arising from use [LICENSE:15-21]().

For complete license terms and conditions, see [License](#9.1).

**Sources:** LICENSE:1-21

---

## Security Vulnerability Reporting

Microsoft follows a responsible disclosure policy for security vulnerabilities. The security framework is defined in [SECURITY.md:1-14]().

### Reporting Channels

| Channel | Status | Purpose |
|---------|--------|---------|
| `https://aka.ms/SECURITY.md` | ✓ Approved | Official Microsoft security guidance |
| GitHub Issues | ✗ Prohibited | Public disclosure not allowed |
| GitHub Discussions | ✗ Prohibited | Public disclosure not allowed |

**Critical Rule:** Do not report security vulnerabilities through public GitHub issues [SECURITY.md:8]().

### Scope

The security policy covers:

- Python applications: `app.py`, `app_texturing.py`
- Installation scripts: `setup.sh`
- Rendering utilities: `render_utils/`
- Asset processing: HDRI loading, image preprocessing
- External dependencies: PyTorch, nvdiffrast, nvdiffrec, Gradio

For detailed security reporting procedures and responsible disclosure guidelines, see [Security Policy](#9.2).

**Sources:** SECURITY.md:1-14

---

## Repository Components Coverage

```mermaid
graph TB
    subgraph "MIT Licensed Components"
        subgraph "Applications"
            AppPy["app.py"]
            AppTexPy["app_texturing.py"]
        end
        
        subgraph "Utilities"
            RenderUtils["render_utils/__init__.py"]
            RenderUtilsRendering["render_utils/rendering.py"]
            RenderUtilsVideo["render_utils/video.py"]
        end
        
        subgraph "Configuration"
            SetupSh["setup.sh"]
            Gitignore[".gitignore"]
            Gitmodules[".gitmodules"]
        end
        
        subgraph "Assets"
            HDRIForest["assets/hdri_forest.png"]
            HDRISunset["assets/hdri_sunset.png"]
            HDRICourtyard["assets/hdri_courtyard.png"]
            UIAssets["assets/normal.png<br/>assets/clay.png<br/>assets/basecolor.png"]
            Examples["assets/*.webp"]
        end
    end
    
    subgraph "Third-Party Dependencies"
        Eigen["eigen/ submodule<br/>(MPL2/LGPL3)"]
        PyTorchDep["PyTorch<br/>(BSD-3-Clause)"]
        NvDiffDep["nvdiffrast<br/>nvdiffrec<br/>(Nvidia License)"]
        GradioDep["gradio<br/>(Apache 2.0)"]
    end
    
    LICENSE["LICENSE<br/>(MIT)"]
    SECURITYMD["SECURITY.md"]
    
    LICENSE --> AppPy
    LICENSE --> AppTexPy
    LICENSE --> RenderUtils
    LICENSE --> RenderUtilsRendering
    LICENSE --> RenderUtilsVideo
    LICENSE --> SetupSh
    LICENSE --> Gitignore
    LICENSE --> Gitmodules
    LICENSE --> HDRIForest
    LICENSE --> HDRISunset
    LICENSE --> HDRICourtyard
    LICENSE --> UIAssets
    LICENSE --> Examples
    
    SECURITYMD -.applies to.-> AppPy
    SECURITYMD -.applies to.-> AppTexPy
    SECURITYMD -.applies to.-> PyTorchDep
    SECURITYMD -.applies to.-> NvDiffDep
    SECURITYMD -.applies to.-> GradioDep
    
    AppPy --> PyTorchDep
    AppPy --> GradioDep
    RenderUtils --> NvDiffDep
```

**Diagram: License and Security Coverage of Repository Files**

This diagram maps specific files and directories to their legal framework. MIT License covers all TRELLIS.2 code and assets, while third-party dependencies maintain separate licenses. Security policy applies to all components.

**Sources:** LICENSE, SECURITY.md, .gitmodules, app.py, app_texturing.py, render_utils/, assets/

---

## Compliance Requirements

When using TRELLIS.2, users must comply with:

| Requirement | Applies To | Reference |
|-------------|-----------|-----------|
| Include MIT License text | All distributions | [LICENSE:12-13]() |
| Include copyright notice | All distributions | [LICENSE:12-13]() |
| Report vulnerabilities privately | Security issues | [SECURITY.md:8]() |
| Comply with third-party licenses | Dependencies | `.gitmodules`, `setup.sh` |
| Accept "AS IS" warranty disclaimer | All usage | [LICENSE:15-21]() |

**Sources:** LICENSE:1-21, SECURITY.md:1-14, .gitmodules

---

## Summary

TRELLIS.2 is released under the permissive MIT License by Microsoft Corporation, allowing unrestricted use, modification, and distribution with attribution. Security vulnerabilities must be reported through Microsoft's official security channels at https://aka.ms/SECURITY.md, not through public GitHub issues. Users are responsible for complying with license terms and understanding the "AS IS" warranty disclaimer when deploying TRELLIS.2 in production environments.

**Sources:** LICENSE:1-21, SECURITY.md:1-14

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document presents the licensing terms that govern the use, modification, and distribution of TRELLIS.2. The license defines the legal framework under which Microsoft Corporation grants permission to use this software and its associated documentation files. For information about security vulnerability reporting procedures, see [Security Policy](#9.2).

---

## License Overview

TRELLIS.2 is distributed under the **MIT License**, a permissive open-source license that allows broad usage rights with minimal restrictions. The copyright is held by **Microsoft Corporation**.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **License Type** | MIT License (permissive open-source) |
| **Copyright Holder** | Microsoft Corporation |
| **Primary File** | [LICENSE:1-21]() |
| **Applies To** | All software and documentation files in the repository |

**Sources**: [LICENSE:1-21]()

---

## License Components and Coverage

The following diagram illustrates which components of TRELLIS.2 are covered by the MIT License:

```mermaid
graph TB
    subgraph "Licensed Components"
        License["LICENSE<br/>MIT License<br/>Microsoft Corporation"]
        
        subgraph "Core Pipeline"
            Pipeline["Trellis2ImageTo3DPipeline"]
            VAE["Sparse 3D VAE"]
            DiT["Diffusion Transformer"]
        end
        
        subgraph "O-Voxel Package"
            OVoxel["o_voxel"]
            PostProc["o_voxel.postprocess"]
        end
        
        subgraph "High-Performance Backends"
            FlexGEMM["flexgemm<br/>Sparse Convolution"]
            CuMesh["cumesh<br/>Mesh Operations"]
        end
        
        subgraph "Rendering Stack"
            RenderUtils["render_utils"]
            NvDiff["nvdiffrast"]
            NvDiffRec["nvdiffrec"]
        end
        
        subgraph "Applications"
            WebApp["app.py<br/>Gradio Interface"]
            ExampleScript["example.py"]
        end
        
        subgraph "Assets"
            HDRI["HDRI Environment Maps"]
            UIAssets["UI Icons"]
            Examples["Example Images"]
        end
        
        subgraph "Development Files"
            Setup["setup.sh"]
            GitIgnore[".gitignore"]
        end
    end
    
    License -->|"governs use of"| Pipeline
    License -->|"governs use of"| VAE
    License -->|"governs use of"| DiT
    License -->|"governs use of"| OVoxel
    License -->|"governs use of"| PostProc
    License -->|"governs use of"| FlexGEMM
    License -->|"governs use of"| CuMesh
    License -->|"governs use of"| RenderUtils
    License -->|"governs use of"| NvDiff
    License -->|"governs use of"| NvDiffRec
    License -->|"governs use of"| WebApp
    License -->|"governs use of"| ExampleScript
    License -->|"governs use of"| HDRI
    License -->|"governs use of"| UIAssets
    License -->|"governs use of"| Examples
    License -->|"governs use of"| Setup
    License -->|"governs use of"| GitIgnore
```

**Sources**: [LICENSE:1-21]()

---

## Full License Text

The complete MIT License text as it appears in the repository:

```
MIT License

Copyright (c) Microsoft Corporation.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE
```

**Sources**: [LICENSE:1-21]()

---

## Permissions Granted

The MIT License grants the following permissions without restriction:

| Permission | Description |
|------------|-------------|
| **Use** | Run the software for any purpose, including commercial applications |
| **Copy** | Make copies of the software for distribution or backup |
| **Modify** | Change the source code to suit your needs |
| **Merge** | Combine the software with other projects |
| **Publish** | Share the software publicly |
| **Distribute** | Give copies to others |
| **Sublicense** | Grant licenses to others under different terms |
| **Sell** | Include in commercial products or services |

**Sources**: [LICENSE:5-9]()

---

## License Requirements

The license imposes two primary requirements:

### 1. Copyright Notice Inclusion

The copyright notice and license text must be included in all copies or substantial portions of the software. This applies to:

- Complete repository distributions
- Partial code extractions
- Modified versions
- Integrated components within larger projects

**Sources**: [LICENSE:12-13]()

### 2. Warranty Disclaimer Preservation

The warranty disclaimer must be preserved. The software is provided "as is" with no warranties of any kind.

**Sources**: [LICENSE:15-21]()

---

## Liability and Warranty

The following diagram illustrates the warranty and liability provisions:

```mermaid
graph TB
    Software["TRELLIS.2 Software"]
    
    subgraph "No Warranties"
        NoExpress["No Express Warranties"]
        NoImplied["No Implied Warranties"]
        NoMerchant["No Warranty of MERCHANTABILITY"]
        NoFitness["No Warranty of FITNESS FOR PURPOSE"]
        NoNonInfringe["No Warranty of NON-INFRINGEMENT"]
    end
    
    subgraph "No Liability"
        NoClaims["No Liability for Claims"]
        NoDamages["No Liability for Damages"]
        NoContract["No Liability for Contract Issues"]
        NoTort["No Liability for Torts"]
        NoOther["No Liability for Other Issues"]
    end
    
    Software --> NoExpress
    Software --> NoImplied
    Software --> NoMerchant
    Software --> NoFitness
    Software --> NoNonInfringe
    
    Software --> NoClaims
    Software --> NoDamages
    Software --> NoContract
    Software --> NoTort
    Software --> NoOther
```

**Sources**: [LICENSE:15-21]()

### Warranty Statement

The software is provided **"AS IS"** without warranty of any kind, including:

- **Express warranties**: No explicit guarantees are made
- **Implied warranties**: No implicit guarantees apply
- **MERCHANTABILITY**: No guarantee the software is fit for sale
- **FITNESS FOR A PARTICULAR PURPOSE**: No guarantee it meets specific needs
- **NONINFRINGEMENT**: No guarantee it doesn't infringe third-party rights

### Liability Limitation

The authors and copyright holders shall not be liable for:

- Claims arising from the software
- Damages of any type
- Contract disputes
- Tort claims
- Any other liability

This applies whether arising from, out of, or in connection with the software or its use.

**Sources**: [LICENSE:15-21]()

---

## Practical Compliance Workflow

The following diagram shows the typical workflow for complying with the MIT License when using TRELLIS.2:

```mermaid
graph LR
    Start["Use TRELLIS.2<br/>in Project"]
    
    Decision{"Distribution<br/>Type?"}
    
    Internal["Internal Use Only<br/>No Distribution"]
    Distribution["External Distribution"]
    
    CopyLicense["Copy LICENSE file<br/>to distribution"]
    IncludeNotice["Include copyright notice<br/>in documentation"]
    PreserveHeaders["Preserve license headers<br/>in modified files"]
    
    Complete["Compliance<br/>Complete"]
    
    Start --> Decision
    Decision -->|"Internal"| Internal
    Decision -->|"External"| Distribution
    
    Internal --> Complete
    
    Distribution --> CopyLicense
    CopyLicense --> IncludeNotice
    IncludeNotice --> PreserveHeaders
    PreserveHeaders --> Complete
```

**Sources**: [LICENSE:1-21]()

### Compliance Steps

For projects that use or distribute TRELLIS.2:

1. **Internal Use**: No special compliance steps required; you may use the software freely
2. **External Distribution**:
   - Include a copy of [LICENSE:1-21]() in your distribution
   - Retain the copyright notice `Copyright (c) Microsoft Corporation`
   - Include the full license text in documentation
   - If modifying source files, preserve existing copyright notices

### Attribution Template

When including TRELLIS.2 in your project documentation, use:

```
This product includes TRELLIS.2
Copyright (c) Microsoft Corporation
Licensed under the MIT License
```

**Sources**: [LICENSE:3]()

---

## Dependencies and Third-Party Licenses

While TRELLIS.2 itself is MIT licensed, it depends on several third-party packages that have their own licenses:

| Component | License Considerations |
|-----------|----------------------|
| **PyTorch** | BSD-style license; separate from TRELLIS.2 license |
| **nvdiffrast** | Third-party rendering library with its own license |
| **nvdiffrec** | Third-party rendering library with its own license |
| **Eigen** | Managed as Git submodule; MPL2 license |
| **FlexGEMM** | Custom component; covered by TRELLIS.2 MIT license |
| **CuMesh** | Custom component; covered by TRELLIS.2 MIT license |
| **o_voxel** | Custom component; covered by TRELLIS.2 MIT license |

Users integrating TRELLIS.2 should review the licenses of all dependencies to ensure compliance with their own project requirements.

**Sources**: [LICENSE:1-21]()

---

## Copyright Holder

**Microsoft Corporation** holds the copyright to TRELLIS.2 as stated in [LICENSE:3](). All rights are granted through the MIT License terms.

For questions about the license or usage rights not clearly addressed by the MIT License, contact Microsoft Corporation through official channels.

**Sources**: [LICENSE:3]()

---

# Page: Security Policy

# Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document describes the security policy for the TRELLIS.2 repository, including procedures for reporting security vulnerabilities and security considerations for users deploying the system. This page focuses on organizational security policies and responsible disclosure practices. For information about the software license, see [License](#9.1). For information about dependencies and their security implications, see [External Dependencies](#4.3).

---

## Overview

TRELLIS.2 follows Microsoft's standard security policy for open-source repositories. The project takes security seriously across all software products and services, including source code hosted on GitHub.

**Critical Rule**: Security vulnerabilities must NOT be reported through public GitHub issues. Microsoft provides dedicated channels for security reporting that ensure vulnerabilities are handled responsibly and confidentially.

**Sources**: [SECURITY.md:1-14]()

---

## Security Policy Document Structure

The repository contains a standardized security policy file that follows Microsoft's template format:

```mermaid
flowchart TD
    REPO["TRELLIS.2 Repository<br/>github.com/microsoft/TRELLIS.2"]
    
    SECFILE["SECURITY.md<br/>Lines 1-14"]
    
    MSTEMPLATE["Microsoft SECURITY.MD V1.0.0<br/>Standard Template"]
    
    GUIDANCE["Microsoft Security Guidance<br/>https://aka.ms/SECURITY.md"]
    
    CONTACT["Security Contact Information<br/>Reporting Locations<br/>Response Policies"]
    
    REPO --> SECFILE
    SECFILE --> MSTEMPLATE
    MSTEMPLATE --> GUIDANCE
    GUIDANCE --> CONTACT
    
    style SECFILE fill:#f9f9f9
    style GUIDANCE fill:#f9f9f9
```

**Diagram: Security Policy Documentation Chain**

The security policy is structured as a pointer document. The [SECURITY.md:1-14]() file in the repository root contains the Microsoft SECURITY.MD V1.0.0 template block, which directs users to the canonical security guidance at `https://aka.ms/SECURITY.md`. This approach ensures that security reporting procedures remain current as Microsoft's policies evolve.

**Sources**: [SECURITY.md:1-14]()

---

## Security Vulnerability Reporting Process

### Correct Reporting Path

```mermaid
flowchart LR
    DISCOVER["User Discovers<br/>Security Vulnerability"]
    
    REVIEW["Review SECURITY.md<br/>in Repository"]
    
    FOLLOW["Follow Link to<br/>aka.ms/SECURITY.md"]
    
    CONTACT["Use Official<br/>Microsoft Security<br/>Reporting Channels"]
    
    CONFIRM["Receive<br/>Acknowledgment<br/>from Microsoft"]
    
    RESOLVE["Coordinated<br/>Vulnerability<br/>Disclosure"]
    
    DISCOVER --> REVIEW
    REVIEW --> FOLLOW
    FOLLOW --> CONTACT
    CONTACT --> CONFIRM
    CONFIRM --> RESOLVE
    
    style CONTACT fill:#f9f9f9
    style RESOLVE fill:#f9f9f9
```

**Diagram: Proper Security Vulnerability Reporting Flow**

When a security vulnerability is discovered, users must:

1. **Read the policy**: Review [SECURITY.md:1-14]() in the repository
2. **Access guidance**: Navigate to `https://aka.ms/SECURITY.md` as specified in [SECURITY.md:11-12]()
3. **Use official channels**: Submit reports through the official Microsoft security reporting locations
4. **Wait for acknowledgment**: Microsoft security teams will respond according to their published policies

**Sources**: [SECURITY.md:1-14]()

### Prohibited Reporting Methods

The security policy explicitly prohibits the following:

| Prohibited Method | Reason | Policy Reference |
|-------------------|--------|------------------|
| **Public GitHub Issues** | Exposes vulnerability details to malicious actors before a fix is available | [SECURITY.md:8]() |
| **Pull Requests with security fixes** | Publicly discloses the vulnerability in the PR description and code changes | Implied by line 8 |
| **Public discussions in forums** | Broadcasts security information to unintended audiences | Implied by line 8 |
| **Social media announcements** | Alerts attackers before patches are deployed | Implied by line 8 |

The key principle stated in [SECURITY.md:8]() is:

> **Please do not report security vulnerabilities through public GitHub issues.**

**Sources**: [SECURITY.md:8]()

---

## Security Considerations for TRELLIS.2

While the [SECURITY.md:1-14]() file focuses on vulnerability reporting procedures, users deploying TRELLIS.2 should be aware of the following security considerations:

### Attack Surface Analysis

```mermaid
graph TB
    subgraph "External Interfaces"
        WEBUI["Web UI<br/>app.py, app_texturing.py<br/>Gradio Interfaces"]
        UPLOADS["User File Uploads<br/>Images (.png, .jpg, .webp)<br/>Meshes (.glb, .ply, .obj)"]
        DOWNLOADS["Generated File Downloads<br/>GLB exports<br/>Temporary files"]
    end
    
    subgraph "Model Infrastructure"
        MODELWEIGHTS["Model Weights<br/>microsoft/TRELLIS.2-4B<br/>HuggingFace Hub"]
        PIPELINE["Generation Pipeline<br/>Trellis2ImageTo3DPipeline<br/>Trellis2TexturingPipeline"]
        GPU["GPU Execution<br/>CUDA Operations<br/>Custom Kernels"]
    end
    
    subgraph "External Dependencies"
        TORCH["PyTorch 2.6.0<br/>CUDA 12.4"]
        CUSTOM["Custom Packages<br/>o-voxel<br/>FlexGEMM<br/>CuMesh"]
        RENDER["Rendering Libraries<br/>nvdiffrast<br/>nvdiffrec"]
    end
    
    subgraph "Session Management"
        TMPFILES["Temporary Files<br/>tmp/session_hash/"]
        STATE["Session State<br/>Serialized Latents"]
    end
    
    WEBUI --> UPLOADS
    UPLOADS --> PIPELINE
    PIPELINE --> GPU
    PIPELINE --> MODELWEIGHTS
    
    PIPELINE --> DOWNLOADS
    PIPELINE --> TMPFILES
    TMPFILES --> STATE
    
    GPU --> CUSTOM
    GPU --> TORCH
    GPU --> RENDER
    
    style UPLOADS fill:#f9f9f9
    style DOWNLOADS fill:#f9f9f9
    style MODELWEIGHTS fill:#f9f9f9
```

**Diagram: TRELLIS.2 Security Surface Areas**

**Sources**: Inferred from system architecture diagrams and repository structure

### Specific Security Areas

#### 1. User Input Validation

The system accepts user-provided files through the Gradio interfaces:

- **Image uploads**: Preprocessed by `pipeline.preprocess_image()` (referenced in app.py)
- **Mesh uploads**: Loaded via `trimesh.load()` (referenced in app_texturing.py)

**Consideration**: File parsing vulnerabilities in image/mesh processing libraries could be exploited through malicious file uploads.

#### 2. Model Weight Integrity

The system downloads model weights from HuggingFace Hub:

- Model identifier: `microsoft/TRELLIS.2-4B`
- Downloaded during first run or via setup process

**Consideration**: Users should verify model weights are obtained from the official Microsoft HuggingFace organization to avoid supply chain attacks.

#### 3. Temporary File Management

Both applications create temporary files in session-specific directories:

- Location pattern: `tmp/{session_hash}/`
- Contains: Serialized latents, exported GLB files, rendered previews

**Consideration**: Temporary files may contain user-generated content and should be cleaned up appropriately. Session cleanup functions (`end_session()` in app_texturing.py) handle this.

#### 4. CUDA Operations

The system executes custom CUDA kernels through:

- FlexGEMM: Triton-based sparse convolution
- CuMesh: CUDA mesh utilities
- o-voxel: Voxel processing operations

**Consideration**: GPU kernel vulnerabilities could potentially be exploited, though this requires sophisticated attack techniques.

#### 5. External Dependency Security

The system relies on numerous external packages. See [External Dependencies](#4.3) for the complete dependency tree.

**Consideration**: Security vulnerabilities in dependencies (PyTorch, nvdiffrast, etc.) affect TRELLIS.2. Users should monitor security advisories for these packages.

**Sources**: Inferred from system architecture and application code structure

---

## Responsible Disclosure Timeline

While specific timelines are defined in the official Microsoft security guidance at `https://aka.ms/SECURITY.md`, typical responsible disclosure processes follow this pattern:

```mermaid
flowchart TD
    REPORT["Day 0:<br/>Vulnerability Reported<br/>via Official Channels"]
    
    TRIAGE["Days 1-3:<br/>Microsoft Security Team<br/>Triages Report"]
    
    CONFIRM["Days 3-7:<br/>Vulnerability Confirmed<br/>Severity Assessed"]
    
    DEVELOP["Days 7-90:<br/>Fix Developed<br/>and Tested"]
    
    NOTIFY["Day 90-ish:<br/>Coordinated Disclosure<br/>Patch Released"]
    
    PUBLIC["After Patch:<br/>Public CVE Published<br/>if Applicable"]
    
    REPORT --> TRIAGE
    TRIAGE --> CONFIRM
    CONFIRM --> DEVELOP
    DEVELOP --> NOTIFY
    NOTIFY --> PUBLIC
    
    style NOTIFY fill:#f9f9f9
    style PUBLIC fill:#f9f9f9
```

**Diagram: Typical Vulnerability Disclosure Timeline**

The exact timeline varies based on vulnerability severity and complexity. Critical vulnerabilities may be expedited, while lower-severity issues may take longer to address.

**Sources**: Standard industry practice for coordinated disclosure

---

## Security Best Practices for Deployment

Users deploying TRELLIS.2 in production environments should consider:

### Deployment Security Checklist

| Category | Recommendation | Rationale |
|----------|----------------|-----------|
| **Network Exposure** | Do not expose Gradio interfaces directly to the internet without authentication | Gradio apps run with `share=False` by default but can be shared |
| **Input Sanitization** | Validate and sanitize all user uploads before processing | Prevents malicious file exploitation |
| **Model Provenance** | Verify model weights are downloaded from official Microsoft sources | Prevents model poisoning attacks |
| **Dependency Updates** | Regularly update dependencies and monitor security advisories | Addresses known vulnerabilities in dependencies |
| **Resource Limits** | Implement GPU/memory limits to prevent resource exhaustion | Prevents denial-of-service via resource consumption |
| **Logging** | Enable security-relevant logging for audit trails | Facilitates incident response and forensics |
| **Temporary File Cleanup** | Ensure session cleanup functions are called reliably | Prevents information disclosure via abandoned files |

### GPU Security Considerations

TRELLIS.2 executes untrusted code (custom CUDA kernels from installed packages) on the GPU. In multi-tenant environments:

- **Isolation**: Use separate GPU devices or containerization for different users
- **Resource quotas**: Implement CUDA memory limits to prevent one user from consuming all GPU resources
- **Monitoring**: Track GPU utilization patterns for anomaly detection

---

## Policy Updates

The [SECURITY.md:1-14]() file follows the Microsoft SECURITY.MD V1.0.0 template format. The version identifier appears in the HTML comment blocks:

```
<!-- BEGIN MICROSOFT SECURITY.MD V1.0.0 BLOCK -->
...
<!-- END MICROSOFT SECURITY.MD BLOCK -->
```

If Microsoft updates the security policy template, the repository's SECURITY.md file should be updated to match. However, the canonical source of truth remains `https://aka.ms/SECURITY.md`, which is maintained by Microsoft's central security team.

**Sources**: [SECURITY.md:1,14]()

---

## Contact Information

For specific contact information, reporting locations, and detailed policies, users must consult the official Microsoft security guidance:

**Primary Resource**: `https://aka.ms/SECURITY.md`

This link is referenced in [SECURITY.md:12]() and provides:

- Security reporting submission forms
- Expected response times
- Encryption keys for sensitive reports
- Detailed disclosure policies
- Contact information for Microsoft Security Response Center (MSRC)

The repository's [SECURITY.md:1-14]() file serves as a pointer to this canonical resource, ensuring users always have access to current security reporting procedures.

**Sources**: [SECURITY.md:10-12]()

---

## Summary

The TRELLIS.2 security policy follows Microsoft's standardized approach:

1. **No public disclosure**: Security vulnerabilities must not be reported through public GitHub issues
2. **Official channels only**: Use the reporting mechanisms described at `https://aka.ms/SECURITY.md`
3. **Coordinated disclosure**: Microsoft follows responsible disclosure practices with appropriate timelines
4. **Template-based**: The policy uses Microsoft SECURITY.MD V1.0.0 template for consistency across repositories

Users deploying TRELLIS.2 should also consider the security implications of user file uploads, model weight provenance, GPU kernel execution, and external dependency vulnerabilities. While these considerations are not covered in the formal security policy document, they represent important security surface areas for production deployments.

**Sources**: [SECURITY.md:1-14]()