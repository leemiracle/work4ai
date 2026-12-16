<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 7 Examples and Tutorials · fetched 2026-11-12 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/1.glb
- examples/fast_texture_gen_multiview.py
- examples/shape_gen_multiview.py
- examples/textured_shape_gen_multiview.py

</details>



This page provides a comprehensive collection of example scripts and usage patterns for Hunyuan3D 2.0. The examples demonstrate practical implementations of the core pipelines, from basic shape generation to advanced texture synthesis workflows.

This section covers practical usage examples and code patterns. For detailed technical documentation of the underlying models and architectures, see [Model Architecture](#5). For information about direct Python API usage in development environments, see [Python API](#4.4).

## Overview

The Hunyuan3D 2.0 system provides examples organized into three main categories:

| Category | Purpose | Key Pipeline Classes |
|----------|---------|---------------------|
| **Shape Generation** | Create 3D meshes from images or multi-view inputs | `Hunyuan3DDiTFlowMatchingPipeline` |
| **Texture Generation** | Apply textures to existing or newly generated meshes | `Hunyuan3DPaintPipeline` |
| **Advanced Workflows** | Performance optimizations and specialized configurations | Turbo variants, FlashVDM modes |

## Basic Example Workflow

The following diagram illustrates the typical workflow pattern used across all example scripts:

```mermaid
flowchart TD
    START["Example Script Start"] --> IMPORT["Import Required Modules"]
    IMPORT --> LOAD_INPUT["Load Input Assets"]
    
    LOAD_INPUT --> INPUT_TYPE{Input Type?}
    
    INPUT_TYPE -->|"Single Image"| SINGLE["Single Image Processing"]
    INPUT_TYPE -->|"Multi-view Images"| MULTI["Multi-view Image Processing"]
    INPUT_TYPE -->|"Existing Mesh"| MESH_LOAD["Load Existing Mesh"]
    
    SINGLE --> PREPROCESS["BackgroundRemover.process()"]
    MULTI --> PREPROCESS
    MESH_LOAD --> PIPELINE_INIT
    
    PREPROCESS --> PIPELINE_INIT["Initialize Pipeline"]
    
    PIPELINE_INIT --> PIPELINE_TYPE{Pipeline Type?}
    
    PIPELINE_TYPE -->|"Shape Generation"| SHAPE_PIPE["Hunyuan3DDiTFlowMatchingPipeline.from_pretrained()"]
    PIPELINE_TYPE -->|"Texture Generation"| TEX_PIPE["Hunyuan3DPaintPipeline.from_pretrained()"]
    PIPELINE_TYPE -->|"Both"| BOTH_PIPE["Initialize Both Pipelines"]
    
    SHAPE_PIPE --> GENERATE["pipeline(image=..., num_inference_steps=...)"]
    TEX_PIPE --> GENERATE
    BOTH_PIPE --> GENERATE
    
    GENERATE --> EXPORT["mesh.export('output.glb')"]
    EXPORT --> END["Example Complete"]
```

## Code Entity Reference

This diagram maps the natural language concepts to specific code entities used in the examples:

```mermaid
graph TB
    subgraph "User Concepts"
        SHAPE_GEN["Shape Generation"]
        TEX_GEN["Texture Generation"]
        IMG_INPUT["Image Input"]
        MESH_OUTPUT["3D Mesh Output"]
        BG_REMOVAL["Background Removal"]
    end
    
    subgraph "Core Pipeline Classes"
        DIT_PIPELINE["Hunyuan3DDiTFlowMatchingPipeline"]
        PAINT_PIPELINE["Hunyuan3DPaintPipeline"]
        BG_REMOVER["BackgroundRemover"]
    end
    
    subgraph "Key Methods"
        FROM_PRETRAINED["from_pretrained()"]
        PIPELINE_CALL["pipeline()"]
        MESH_EXPORT["mesh.export()"]
    end
    
    subgraph "Configuration Parameters"
        MODEL_VARIANTS["'tencent/Hunyuan3D-2mv'<br/>'tencent/Hunyuan3D-2'"]
        INFERENCE_STEPS["num_inference_steps"]
        OCTREE_RES["octree_resolution"]
        OUTPUT_TYPE["output_type='trimesh'"]
    end
    
    subgraph "File Handling"
        PIL_IMAGE["PIL.Image.open()"]
        TRIMESH_LOAD["trimesh.load()"]
        GLB_EXPORT["'.glb' export"]
    end
    
    SHAPE_GEN --> DIT_PIPELINE
    TEX_GEN --> PAINT_PIPELINE
    BG_REMOVAL --> BG_REMOVER
    
    DIT_PIPELINE --> FROM_PRETRAINED
    PAINT_PIPELINE --> FROM_PRETRAINED
    
    DIT_PIPELINE --> PIPELINE_CALL
    PAINT_PIPELINE --> PIPELINE_CALL
    
    PIPELINE_CALL --> INFERENCE_STEPS
    PIPELINE_CALL --> OCTREE_RES
    PIPELINE_CALL --> OUTPUT_TYPE
    
    FROM_PRETRAINED --> MODEL_VARIANTS
    
    IMG_INPUT --> PIL_IMAGE
    MESH_OUTPUT --> TRIMESH_LOAD
    MESH_OUTPUT --> GLB_EXPORT
    MESH_OUTPUT --> MESH_EXPORT
```

## Example Script Categories

### Shape Generation Examples

Basic 3D mesh generation from image inputs using the DiT (Diffusion Transformer) pipeline. These examples demonstrate single-image and multi-view shape generation workflows.

**Key Example**: [examples/shape_gen_multiview.py:22-38]()
- Pipeline initialization with multi-view model variant
- Multi-view image processing and background removal
- Mesh generation with configurable resolution and chunking

For detailed shape generation examples, see [Shape Generation Examples](#7.1).

### Texture Generation Examples

Texture synthesis workflows that apply realistic textures to 3D meshes using the Paint pipeline. Includes both standalone texture generation and combined shape+texture workflows.

**Key Example**: [examples/textured_shape_gen_multiview.py:28-43]()
- Two-stage pipeline combining shape and texture generation
- Texture application using reference image conditioning

For detailed texture generation examples, see [Texture Generation Examples](#7.2).

### Advanced Performance Examples

Optimized workflows using turbo modes and performance enhancements for production environments.

**Key Example**: [examples/fast_texture_gen_multiview.py:24-32]()
- Turbo variant usage for faster texture generation
- Direct mesh loading and texture application

For advanced examples including FlashVDM and performance optimizations, see [Advanced Examples](#7.3).

## Common Usage Patterns

### Pipeline Initialization Pattern

All examples follow a consistent pattern for pipeline initialization:

```python
# Shape generation pipeline
pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
    'tencent/Hunyuan3D-2mv',
    subfolder='hunyuan3d-dit-v2-mv',
    variant='fp16'
)

# Texture generation pipeline  
pipeline_texgen = Hunyuan3DPaintPipeline.from_pretrained('tencent/Hunyuan3D-2')
```

### Image Preprocessing Pattern

Background removal and image conditioning is standardized across examples:

```python
for key in images:
    image = Image.open(images[key]).convert("RGBA")
    if image.mode == 'RGB':
        rembg = BackgroundRemover()
        image = rembg(image)
    images[key] = image
```

### Mesh Export Pattern

All examples conclude with mesh export to standard 3D formats:

```python
mesh = pipeline(...)
mesh.export('output.glb')
```

## Quick Reference Table

| Example File | Pipeline Used | Input Type | Output | Performance Notes |
|-------------|---------------|------------|---------|-------------------|
| `shape_gen_multiview.py` | `Hunyuan3DDiTFlowMatchingPipeline` | Multi-view images | Untextured mesh | Standard quality |
| `textured_shape_gen_multiview.py` | Both DiT + Paint | Multi-view images | Textured mesh | Two-stage process |
| `fast_texture_gen_multiview.py` | `Hunyuan3DPaintPipeline` | Existing mesh + images | Textured mesh | Turbo mode |

Sources: [examples/shape_gen_multiview.py:1-39](), [examples/textured_shape_gen_multiview.py:1-44](), [examples/fast_texture_gen_multiview.py:1-32]()

---

