<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 4 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_ja_jp.md
- README_zh_cn.md
- assets/images/teaser_wo_logo.jpg
- gradio_app.py
- hy3dgen/texgen/differentiable_renderer/setup.py

</details>



This document covers the various user interfaces available for interacting with the Hunyuan3D 2.0 system. It describes the different access methods, their capabilities, and how they connect to the underlying 3D generation pipelines.

For information about the core generation pipelines these interfaces utilize, see [Core Pipelines](#3). For details on Python API usage for developers, see [Python API](#4.4).

## Overview

Hunyuan3D 2.0 provides multiple user interfaces to accommodate different user personas and workflows, from casual users to professional 3D artists and developers. The system supports both local deployment and cloud-based access through various interface types.

```mermaid
graph TB
    subgraph "User Interface Layer"
        WEB["Gradio Web App<br/>gradio_app.py"]
        API["API Server<br/>api_server.py"]
        BLENDER["Blender Addon<br/>blender_addon.py"]
        PYTHON["Direct Python API<br/>Pipeline Classes"]
        OFFICIAL["Official Website<br/>Hunyuan3D Studio"]
    end
    
    subgraph "Core Processing Layer"
        SHAPEGEN["Hunyuan3DDiTFlowMatchingPipeline"]
        TEXGEN["Hunyuan3DPaintPipeline"]
        WORKERS["Worker Classes<br/>BackgroundRemover, FaceReducer"]
    end
    
    subgraph "User Types"
        CASUAL["Casual Users"]
        ARTISTS["3D Artists"]
        DEVS["Developers"]
        RESEARCHERS["Researchers"]
    end
    
    CASUAL --> WEB
    CASUAL --> OFFICIAL
    ARTISTS --> BLENDER
    ARTISTS --> WEB
    DEVS --> API
    DEVS --> PYTHON
    RESEARCHERS --> PYTHON
    
    WEB --> SHAPEGEN
    WEB --> TEXGEN
    WEB --> WORKERS
    API --> SHAPEGEN
    API --> TEXGEN
    BLENDER --> API
    PYTHON --> SHAPEGEN
    PYTHON --> TEXGEN
    OFFICIAL --> SHAPEGEN
    OFFICIAL --> TEXGEN
```

**Interface Access Patterns**
Sources: [README.md:155-271](), [gradio_app.py:353-641]()

## Interface Architecture

The user interfaces are designed in a layered architecture where higher-level interfaces delegate to lower-level ones, ultimately calling the core pipeline classes.

```mermaid
graph TD
    subgraph "Interface Layer"
        GRADIO["gradio_app.py<br/>build_app()"]
        APISERVER["api_server.py<br/>FastAPI endpoints"]
        BLENDERADDON["blender_addon.py<br/>Blender integration"]
    end
    
    subgraph "Processing Workers"
        RMBG["rmbg_worker<br/>BackgroundRemover"]
        I23D["i23d_worker<br/>Hunyuan3DDiTFlowMatchingPipeline"]
        TEXGEN["texgen_worker<br/>Hunyuan3DPaintPipeline"]
        T2I["t2i_worker<br/>HunyuanDiTPipeline"]
        REDUCE["face_reduce_worker<br/>FaceReducer"]
    end
    
    subgraph "Core Functions"
        GENERATION["_gen_shape()"]
        ALLGEN["generation_all()"]
        SHAPEONLY["shape_generation()"]
        EXPORT["export_mesh()"]
    end
    
    GRADIO --> GENERATION
    GRADIO --> ALLGEN
    GRADIO --> SHAPEONLY
    GRADIO --> EXPORT
    
    APISERVER --> GENERATION
    BLENDERADDON --> APISERVER
    
    GENERATION --> RMBG
    GENERATION --> I23D
    ALLGEN --> TEXGEN
    ALLGEN --> REDUCE
    
    RMBG --> "BackgroundRemover.process()"
    I23D --> "pipeline.__call__()"
    TEXGEN --> "pipeline.__call__()"
```

**Processing Flow Architecture**
Sources: [gradio_app.py:135-350](), [gradio_app.py:720-741]()

## Input Modalities

The system supports multiple input types across its interfaces, with different interfaces optimizing for different modalities.

| Input Type | Gradio | API | Python | Blender | Official Site |
|------------|--------|-----|--------|---------|---------------|
| Single Image | ✓ | ✓ | ✓ | ✓ | ✓ |
| Text Prompt | ✓* | ✓* | ✓* | ✓* | ✓ |
| Multi-view Images | ✓** | ✓** | ✓ | ✓** | ✓ |
| Existing Meshes | ✓ | ✓ | ✓ | ✓ | ✓ |

*Requires `--enable_t23d` flag  
**Only in MV model variants

Sources: [gradio_app.py:149-164](), [gradio_app.py:667](), [README.md:221-238]()

## Model Variant Support

Different interfaces support various model configurations, controlled by command-line arguments and runtime detection.

```mermaid
graph LR
    subgraph "Model Variants"
        STANDARD["Hunyuan3D-2<br/>Standard Models"]
        MINI["Hunyuan3D-2mini<br/>0.6B Models"]
        MV["Hunyuan3D-2mv<br/>Multi-view Models"]
        TURBO["Turbo Variants<br/>Fast Generation"]
    end
    
    subgraph "Interface Adaptations"
        MVMODE["MV_MODE = 'mv' in args.model_path"]
        TURBOMODE["TURBO_MODE = 'turbo' in args.subfolder"]
        MINIMODE["'mini' in args.subfolder"]
    end
    
    subgraph "UI Changes"
        MVUI["Multi-view Image Inputs"]
        TURBOOPTS["Turbo Options Panel"]
        MINITITLE["Mini Model Title"]
    end
    
    MV --> MVMODE
    TURBO --> TURBOMODE
    MINI --> MINIMODE
    
    MVMODE --> MVUI
    TURBOMODE --> TURBOOPTS
    MINIMODE --> MINITITLE
```

**Model Variant Detection and UI Adaptation**
Sources: [gradio_app.py:667-668](), [gradio_app.py:355-360]()

## Configuration and Parameters

The interfaces expose various configuration options to users, with different levels of granularity depending on the interface type.

### Core Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `steps` | int | 30/5* | Number of inference steps |
| `guidance_scale` | float | 7.5 | CFG guidance strength |
| `seed` | int | 1234 | Random seed |
| `octree_resolution` | int | 256 | Volume resolution |
| `num_chunks` | int | 200000 | Memory chunking |

*5 for turbo models, 30 for standard

### Interface-Specific Options

```mermaid
graph TB
    subgraph "Gradio Options"
        GENMODE["gen_mode: Turbo/Fast/Standard"]
        DECMODE["decode_mode: Low/Standard/High"]
        REMBG["check_box_rembg: Boolean"]
        RANDSEED["randomize_seed: Boolean"]
    end
    
    subgraph "Export Options"
        FILETYPE["file_type: glb/obj/ply/stl"]
        REDUCEFACE["reduce_face: Boolean"]
        TARGETFACES["target_face_num: int"]
        EXPTEX["export_texture: Boolean"]
    end
    
    subgraph "Advanced Options"
        LOWVRAM["--low_vram_mode"]
        FLASHVDM["--enable_flashvdm"]
        COMPILE["--compile"]
        DEVICE["--device"]
    end
    
    GENMODE --> "num_steps adjustment"
    DECMODE --> "octree_resolution adjustment"
    LOWVRAM --> "model.enable_model_cpu_offload()"
    FLASHVDM --> "pipeline.enable_flashvdm()"
```

**Configuration Parameter Flow**
Sources: [gradio_app.py:429-472](), [gradio_app.py:579-597](), [gradio_app.py:647-661]()

## File Export and Download

The system provides comprehensive export capabilities with multiple format support and processing options.

### Export Pipeline

```mermaid
flowchart TD
    MESH["Generated Mesh<br/>trimesh.Trimesh"]
    
    POSTPROC{"Post-processing?"}
    MESH --> POSTPROC
    
    FLOATER["floater_remove_worker<br/>FloaterRemover"]
    DEGEN["degenerate_face_remove_worker<br/>DegenerateFaceRemover"]
    REDUCE["face_reduce_worker<br/>FaceReducer"]
    
    POSTPROC -->|Yes| FLOATER
    FLOATER --> DEGEN
    DEGEN --> REDUCE
    REDUCE --> EXPORT
    POSTPROC -->|No| EXPORT
    
    EXPORT["export_mesh()<br/>mesh.export()"]
    
    subgraph "Output Formats"
        GLB["GLB Files"]
        OBJ["OBJ Files"]
        PLY["PLY Files"]
        STL["STL Files"]
    end
    
    EXPORT --> GLB
    EXPORT --> OBJ
    EXPORT --> PLY
    EXPORT --> STL
    
    VIEWER["build_model_viewer_html()<br/>3D Preview"]
    EXPORT --> VIEWER
```

**Export and Visualization Pipeline**
Sources: [gradio_app.py:85-94](), [gradio_app.py:617-630](), [gradio_app.py:103-132]()

### Model Viewer Integration

The Gradio interface includes a custom 3D model viewer using HTML templates and model-viewer web components.

Sources: [gradio_app.py:103-132](), [gradio_app.py:690]()

## Error Handling and Validation

The interfaces implement comprehensive error handling for common user scenarios.

### Input Validation

```mermaid
graph TD
    INPUTCHECK["Input Validation"]
    
    subgraph "Single Image Mode"
        IMGCHECK["image is None?"]
        CAPCHECK["caption is None?"]
        BOTHNONE["Both None → Error"]
    end
    
    subgraph "Multi-view Mode"
        MVCHECK["All MV images None?"]
        MVERROR["No views → Error"]
    end
    
    subgraph "Model Availability"
        T2ICHECK["HAS_T2I enabled?"]
        T2IERROR["Text2Image disabled"]
        TEXCHECK["HAS_TEXTUREGEN?"]
        TEXERROR["Texture gen unavailable"]
    end
    
    INPUTCHECK --> IMGCHECK
    INPUTCHECK --> MVCHECK
    INPUTCHECK --> T2ICHECK
    INPUTCHECK --> TEXCHECK
    
    IMGCHECK -->|Yes| CAPCHECK
    CAPCHECK -->|Yes| BOTHNONE
    MVCHECK -->|Yes| MVERROR
    T2ICHECK -->|No| T2IERROR
    TEXCHECK -->|No| TEXERROR
```

**Input Validation Flow**
Sources: [gradio_app.py:150-155](), [gradio_app.py:189-193](), [gradio_app.py:692-711]()

## Memory Management

The system implements several memory optimization strategies, particularly important for GPU-constrained environments.

### Low VRAM Mode

When `--low_vram_mode` is enabled, the system automatically manages GPU memory:

- Enables CPU offloading for texture generation models
- Clears CUDA cache between operations
- Optimizes model loading strategies

Sources: [gradio_app.py:296-297](), [gradio_app.py:698-699](), [gradio_app.py:751-752]()

## Static File Serving

The Gradio application integrates with FastAPI to serve static files for 3D model viewing and environment maps.

```mermaid
graph LR
    FASTAPI["FastAPI App"]
    GRADIO["Gradio Interface"]
    STATIC["Static Files<br/>/static/*"]
    
    subgraph "Static Content"
        MODELS["Generated Models<br/>*.glb, *.obj"]
        HTML["Model Viewer HTML"]
        ENVMAPS["Environment Maps<br/>./assets/env_maps"]
    end
    
    FASTAPI --> STATIC
    GRADIO --> FASTAPI
    STATIC --> MODELS
    STATIC --> HTML
    STATIC --> ENVMAPS
```

**Static File Architecture**
Sources: [gradio_app.py:743-749](), [gradio_app.py:123-126]()

---

