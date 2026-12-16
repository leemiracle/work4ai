<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 6 Rendering and Processing · fetched 2026-11-12 -->

# Rendering and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/__init__.py
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.h
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer_gpu.cu
- hy3dgen/texgen/differentiable_renderer/mesh_render.py
- hy3dgen/texgen/differentiable_renderer/mesh_utils.py
- hy3dgen/texgen/hunyuanpaint/__init__.py

</details>



This document covers the rendering pipeline and processing infrastructure that supports both shape generation and texture synthesis in Hunyuan3D 2.0. The rendering system provides custom rasterization capabilities, differentiable rendering for texture baking, and various mesh processing utilities.

For detailed technical information about the neural network architectures that use these rendering components, see [Model Architecture](#5). For information about the shape and texture generation pipelines that depend on this infrastructure, see [Core Pipelines](#3).

## System Overview

The rendering and processing infrastructure consists of four main components: a custom rasterizer for high-performance triangle rasterization, a differentiable renderer for texture baking and multi-view rendering, mesh processing utilities for geometric operations, and image processing tools for preprocessing and post-processing.

```mermaid
graph TB
    subgraph "Input Data"
        MESH["3D Mesh Data<br/>(vertices, faces, UVs)"]
        IMAGES["Input Images"]
        CAMERAS["Camera Parameters<br/>(elevation, azimuth)"]
    end
    
    subgraph "Custom Rasterizer"
        RASTH["rasterizer.h<br/>Core Functions"]
        RASTCPU["rasterizer.cpp<br/>CPU Implementation"]
        RASTGPU["rasterizer_gpu.cu<br/>GPU Implementation"]
        GRIDHIER["grid_neighbor.cpp<br/>Grid Hierarchy"]
    end
    
    subgraph "Differentiable Renderer"
        MESHRENDER["MeshRender<br/>Main Rendering Class"]
        MESHUTILS["mesh_utils.py<br/>Mesh I/O Utilities"]
        CAMUTILS["camera_utils.py<br/>Camera Operations"]
    end
    
    subgraph "Processing Outputs"
        RASTEROUT["Rasterized Images<br/>Barycentric Coordinates"]
        TEXTURES["Baked Textures"]
        MULTIVIEW["Multi-view Renders"]
        PROCESSED["Processed Meshes"]
    end
    
    MESH --> MESHRENDER
    IMAGES --> MESHRENDER
    CAMERAS --> MESHRENDER
    
    MESHRENDER --> RASTH
    RASTH --> RASTCPU
    RASTH --> RASTGPU
    RASTH --> GRIDHIER
    
    RASTCPU --> RASTEROUT
    RASTGPU --> RASTEROUT
    GRIDHIER --> RASTEROUT
    
    MESHRENDER --> TEXTURES
    MESHRENDER --> MULTIVIEW
    MESHUTILS --> PROCESSED
    
    RASTEROUT --> TEXTURES
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.h:1-54](), [hy3dgen/texgen/differentiable_renderer/mesh_render.py:120-148]()

## Custom Rasterization Engine

The custom rasterizer provides high-performance triangle rasterization with both CPU and GPU implementations. It supports barycentric coordinate computation, depth testing, and grid-based spatial acceleration structures.

### Core Rasterization Functions

```mermaid
flowchart TD
    RASTERAPI["rasterize_image()<br/>Main API Function"]
    DEVICECHECK{"Device Check<br/>CPU vs GPU"}
    
    subgraph "CPU Path"
        CPUFUNC["rasterize_image_cpu()"]
        CPUKERNEL["rasterizeImagecoordsKernelCPU()"]
        CPUTRI["rasterizeTriangleCPU()"]
        CPUBARY["barycentricFromImgcoordCPU()"]
    end
    
    subgraph "GPU Path" 
        GPUFUNC["rasterize_image_gpu()"]
        GPUKERNEL["rasterizeImagecoordsKernelGPU<<<>>>"]
        GPUTRI["rasterizeTriangleGPU()"]
        GPUBARY["barycentricFromImgcoordGPU<<<>>>"]
    end
    
    subgraph "Shared Operations"
        BARYCOORD["calculateBarycentricCoordinate()"]
        BOUNDSCHECK["isBarycentricCoordInBounds()"]
        ZBUFFER["Z-Buffer Operations<br/>Depth Testing"]
    end
    
    RASTERAPI --> DEVICECHECK
    DEVICECHECK -->|"device_id == -1"| CPUFUNC
    DEVICECHECK -->|"device_id >= 0"| GPUFUNC
    
    CPUFUNC --> CPUKERNEL
    CPUKERNEL --> CPUTRI
    CPUTRI --> BARYCOORD
    CPUTRI --> BOUNDSCHECK
    CPUTRI --> ZBUFFER
    
    GPUFUNC --> GPUKERNEL  
    GPUKERNEL --> GPUTRI
    GPUTRI --> BARYCOORD
    GPUTRI --> BOUNDSCHECK
    GPUTRI --> ZBUFFER
    
    CPUFUNC --> CPUBARY
    GPUFUNC --> GPUBARY
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp:125-133](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer_gpu.cu:100-127](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.h:12-41]()

### Grid Hierarchy System

The custom rasterizer includes a sophisticated grid hierarchy system for efficient spatial processing and neighbor queries during texture generation.

| Component | Function | Input | Output |
|-----------|----------|-------|--------|
| `build_hierarchy()` | Constructs multi-level grid hierarchy | View layer positions, normals | Grid neighbors, downsamples, corner flags |
| `Grid::seq2grid` | Maps sequence indices to grid keys | Sequence index | 3D grid position key |
| `Grid::grid2seq` | Maps grid keys to sequence indices | Grid position key | Sequence index |
| `FetchNeighbor()` | Finds spatial neighbors in grid | Grid position, dimension | 9-element neighbor array |
| `DownsampleGrid()` | Creates coarser grid level | Fine grid | Coarse grid with mappings |

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:311-433](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:36-48]()

## Differentiable Rendering Pipeline

The `MeshRender` class provides differentiable rendering capabilities for texture baking, multi-view image generation, and various geometric computations.

```mermaid
graph TB
    subgraph "MeshRender Initialization"
        INIT["MeshRender.__init__()"]
        CAMTYPE["Camera Type<br/>orth/perspective"]
        RASTERMODE["Raster Mode<br/>cr (custom_rasterizer)"]
        RESOLUTION["Default Resolution<br/>Texture Size"]
    end
    
    subgraph "Mesh Operations"
        LOADMESH["load_mesh()<br/>Set mesh data"]
        SETMESH["set_mesh()<br/>Coordinate transforms"]
        SETTEX["set_texture()<br/>Load/resize texture"]
    end
    
    subgraph "Rendering Methods"
        RENDER["render()<br/>Standard RGB rendering"]
        RENDERNORM["render_normal()<br/>Normal map rendering"]
        RENDERDEPTH["render_depth()<br/>Depth map rendering"]
        RENDERPOS["render_position()<br/>Position map rendering"]
    end
    
    subgraph "Texture Processing"
        BACKPROJ["back_project()<br/>Project image to UV space"]
        BAKETEX["bake_texture()<br/>Multi-view texture baking"]
        UVINPAINT["uv_inpaint()<br/>Texture inpainting"]
        UVFEATMAP["uv_feature_map()<br/>Feature mapping to UV"]
    end
    
    INIT --> CAMTYPE
    INIT --> RASTERMODE  
    INIT --> RESOLUTION
    
    LOADMESH --> SETMESH
    SETMESH --> SETTEX
    
    SETMESH --> RENDER
    SETMESH --> RENDERNORM
    SETMESH --> RENDERDEPTH
    SETMESH --> RENDERPOS
    
    RENDER --> BACKPROJ
    BACKPROJ --> BAKETEX
    BAKETEX --> UVINPAINT
    SETTEX --> UVFEATMAP
```

Sources: [hy3dgen/texgen/differentiable_renderer/mesh_render.py:120-148](), [hy3dgen/texgen/differentiable_renderer/mesh_render.py:377-422](), [hy3dgen/texgen/differentiable_renderer/mesh_render.py:759-798]()

## Integration with Core Pipelines

The rendering and processing components integrate tightly with both the shape generation and texture synthesis pipelines.

### Texture Generation Integration

```mermaid
sequenceDiagram
    participant TG as "Texture Generation<br/>Pipeline"
    participant MR as "MeshRender"
    participant CR as "Custom Rasterizer"
    participant GH as "Grid Hierarchy"
    
    TG->>MR: load_mesh(trimesh_object)
    MR->>MR: set_mesh() coordinate transforms
    
    TG->>MR: render() multi-view images
    MR->>CR: raster_rasterize() 
    CR->>CR: rasterize_image() GPU/CPU
    CR-->>MR: barycentric coordinates
    
    TG->>MR: back_project() input images
    MR->>MR: Project pixels to UV space
    MR->>CR: linear_grid_put_2d()
    
    TG->>MR: bake_texture() multi-view fusion  
    MR->>MR: fast_bake_texture() weighted blend
    
    TG->>GH: build_hierarchy() for grid processing
    GH->>GH: Grid neighbor computation
    GH-->>TG: Spatial acceleration structure
```

Sources: [hy3dgen/texgen/differentiable_renderer/mesh_render.py:213-231](), [hy3dgen/texgen/differentiable_renderer/mesh_render.py:653-757](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:311-433]()

### Key Processing Operations

| Operation | Purpose | Input Format | Output Format |
|-----------|---------|--------------|---------------|
| **Coordinate Transforms** | Convert between world/camera/clip spaces | 3D vertices | Transformed coordinates |
| **Rasterization** | Project triangles to image pixels | Mesh + camera matrix | Pixel face indices + barycentric |
| **Texture Baking** | Fuse multi-view images into UV texture | Images + camera poses | UV texture map |
| **Grid Hierarchy** | Spatial acceleration for texture processing | 3D point cloud | Multi-level neighbor structure |
| **UV Mapping** | Project 3D features to texture space | Vertex features | UV texture coordinates |

The rendering pipeline supports occlusion handling through depth testing, anti-aliasing for high-quality output, and various filtering modes for texture sampling. The custom rasterizer provides efficient barycentric coordinate computation essential for texture synthesis workflows.

Sources: [hy3dgen/texgen/differentiable_renderer/mesh_render.py:338-375](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp:3-38](), [hy3dgen/texgen/differentiable_renderer/mesh_render.py:782-798]()

---

