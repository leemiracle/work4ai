<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 6 API Reference · fetched 2026-11-19 -->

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

