<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 2 Getting Started · fetched 2026-11-19 -->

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

