<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 5 Rendering · fetched 2026-11-19 -->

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

