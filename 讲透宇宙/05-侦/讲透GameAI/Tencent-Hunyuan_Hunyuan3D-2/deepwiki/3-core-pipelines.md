<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 3 Core Pipelines · fetched 2026-11-12 -->

# Core Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/__init__.py
- hy3dgen/shapegen/models/conditioner.py
- hy3dgen/shapegen/pipelines.py
- hy3dgen/shapegen/preprocessors.py
- hy3dgen/shapegen/schedulers.py
- hy3dgen/shapegen/utils.py
- hy3dgen/texgen/hunyuanpaint/pipeline.py
- hy3dgen/texgen/pipelines.py
- minimal_demo.py

</details>



This document provides an overview of Hunyuan3D 2.0's two-stage pipeline architecture for 3D content generation. It covers the shape generation and texture synthesis pipelines that work together to transform 2D images into textured 3D models.

For detailed technical information about the shape generation models and algorithms, see [Shape Generation Pipeline](#3.1). For texture synthesis implementation details, see [Texture Generation Pipeline](#3.2). For user interface documentation, see [User Interfaces](#4).

## Two-Stage Pipeline Architecture

Hunyuan3D 2.0 employs a sequential two-stage approach to 3D content generation. The first stage generates the 3D geometry from input images, while the second stage applies realistic textures to the generated mesh.

**Stage 1: Shape Generation Pipeline**
```mermaid
flowchart LR
    INPUT["Input Image"] --> PREPROC["ImageProcessorV2"]
    PREPROC --> COND["DualImageEncoder"]
    COND --> FLOW["Hunyuan3DDiTFlowMatchingPipeline"]
    FLOW --> VAE["ShapeVAE"]
    VAE --> MESH["3D Mesh"]
    
    FLOW --> |"latents"| VAE
    VAE --> |"volume"| SURFACE["Surface Extraction"]
    SURFACE --> MESH
```

**Stage 2: Texture Generation Pipeline**
```mermaid
flowchart LR
    MESH["3D Mesh"] --> RENDER["MeshRender"]
    IMAGE["Input Image"] --> DELIGHT["Light_Shadow_Remover"]
    RENDER --> |"normal_maps"| MVNET["Multiview_Diffusion_Net"]
    DELIGHT --> |"processed_image"| MVNET
    MVNET --> |"multiviews"| BAKE["Texture Baking"]
    BAKE --> |"texture"| INPAINT["Texture Inpainting"]
    INPAINT --> TEXTURED["Textured Mesh"]
```

Sources: [hy3dgen/shapegen/pipelines.py:675-766](), [hy3dgen/texgen/pipelines.py:53-240](), [minimal_demo.py:21-33]()

## Shape Generation Pipeline

The shape generation pipeline transforms 2D images into 3D geometric representations using a flow matching diffusion process. The `Hunyuan3DDiTFlowMatchingPipeline` class serves as the main orchestrator for this stage.

**Core Pipeline Components:**

| Component | Class | Purpose |
|-----------|-------|---------|
| Image Conditioning | `DualImageEncoder` | Encodes input images using CLIP and DINO encoders |
| Diffusion Model | `Hunyuan3DDiT` | Generates latent 3D representations |
| Scheduler | `FlowMatchEulerDiscreteScheduler` | Controls the denoising process |
| Decoder | `ShapeVAE` | Converts latents to 3D volumes |
| Surface Extraction | `SurfaceExtractors` | Extracts mesh from volume using marching cubes |

**Key Pipeline Methods:**

```mermaid
flowchart TD
    CALL["__call__()"] --> PREP_IMG["prepare_image()"]
    CALL --> PREP_LAT["prepare_latents()"]
    PREP_IMG --> ENC_COND["encode_cond()"]
    ENC_COND --> LOOP["Diffusion Loop"]
    LOOP --> STEP["scheduler.step()"]
    STEP --> LOOP
    LOOP --> EXPORT["_export()"]
    EXPORT --> VAE_DECODE["vae()"]
    VAE_DECODE --> MESH_EXTRACT["vae.latents2mesh()"]
    
    STEP --> |"model prediction"| MODEL["model()"]
    MODEL --> STEP
```

The pipeline supports multiple input modalities through the `prepare_image()` method, which processes single images, multi-view images, or image dictionaries through the configured `ImageProcessorV2` or `MVImageProcessorV2`.

Sources: [hy3dgen/shapegen/pipelines.py:675-766](), [hy3dgen/shapegen/preprocessors.py:30-168](), [hy3dgen/shapegen/models/conditioner.py:214-258]()

## Texture Generation Pipeline

The texture generation pipeline applies realistic textures to 3D meshes using multi-view diffusion and advanced rendering techniques. The `Hunyuan3DPaintPipeline` class manages this process through several specialized components.

**Texture Pipeline Workflow:**

```mermaid
flowchart TD
    MESH_IN["Input Mesh"] --> UV_WRAP["mesh_uv_wrap()"]
    IMG_IN["Input Image"] --> RECENTER["recenter_image()"]
    RECENTER --> DELIGHT["Light_Shadow_Remover"]
    
    UV_WRAP --> RENDER_LOAD["render.load_mesh()"]
    RENDER_LOAD --> NORMAL["render_normal_multiview()"]
    RENDER_LOAD --> POS["render_position_multiview()"]
    
    NORMAL --> MVDIFF["Multiview_Diffusion_Net"]
    POS --> MVDIFF
    DELIGHT --> MVDIFF
    
    MVDIFF --> BAKE["bake_from_multiview()"]
    BAKE --> |"texture, mask"| INPAINT["texture_inpaint()"]
    INPAINT --> SET_TEX["render.set_texture()"]
    SET_TEX --> SAVE["render.save_mesh()"]
    SAVE --> TEXTURED_OUT["Textured Mesh"]
```

**Multi-view Rendering Configuration:**

The pipeline uses predefined camera positions for consistent multi-view rendering:

| View Type | Azimuth | Elevation | Weight |
|-----------|---------|-----------|---------|
| Front | 0° | 0° | 1.0 |
| Right | 90° | 0° | 0.1 |
| Back | 180° | 0° | 0.5 |
| Left | 270° | 0° | 0.1 |
| Top | 0° | 90° | 0.05 |
| Bottom | 180° | -90° | 0.05 |

Sources: [hy3dgen/texgen/pipelines.py:189-240](), [hy3dgen/texgen/pipelines.py:40-42](), [hy3dgen/texgen/utils/uv_warp_utils.py:28]()

## Pipeline Integration and Data Flow

The two pipelines integrate seamlessly through standardized mesh representations and shared preprocessing utilities. The `minimal_demo.py` demonstrates the complete workflow:

**Complete Pipeline Data Flow:**

```mermaid
flowchart TD
    START["Image Input"] --> REMBG["BackgroundRemover"]
    REMBG --> SHAPE_PIPE["Hunyuan3DDiTFlowMatchingPipeline"]
    SHAPE_PIPE --> |"trimesh.Trimesh"| TEX_PIPE["Hunyuan3DPaintPipeline"]
    
    START --> |"reference image"| TEX_PIPE
    TEX_PIPE --> |"textured mesh"| EXPORT["mesh.export('demo.glb')"]
    
    subgraph "Shape Generation"
        SHAPE_PIPE --> IMAGE_PROC["ImageProcessorV2"]
        IMAGE_PROC --> CONDITIONING["Image Conditioning"]
        CONDITIONING --> DIFFUSION["Flow Matching Diffusion"]
        DIFFUSION --> VAE_DEC["ShapeVAE Decoder"]
        VAE_DEC --> MESH_OUT["3D Mesh"]
    end
    
    subgraph "Texture Generation"
        TEX_PIPE --> MESH_RENDER["MeshRender"]
        MESH_RENDER --> MULTI_VIEW["Multi-view Generation"]
        MULTI_VIEW --> TEXTURE_BAKE["Texture Baking"]
        TEXTURE_BAKE --> FINAL_MESH["Textured Mesh"]
    end
```

**Pipeline Configuration and Model Loading:**

Both pipelines support flexible model loading through the `from_pretrained()` class method, which handles local caching and HuggingFace Hub integration:

```mermaid
flowchart LR
    FROM_PRETRAINED["from_pretrained()"] --> SMART_LOAD["smart_load_model()"]
    SMART_LOAD --> LOCAL_CHECK{"Local Cache?"}
    LOCAL_CHECK --> |"Yes"| LOCAL_PATH["~/.cache/hy3dgen/"]
    LOCAL_CHECK --> |"No"| HF_DOWNLOAD["HuggingFace Download"]
    
    LOCAL_PATH --> LOAD_MODELS["Load Components"]
    HF_DOWNLOAD --> LOAD_MODELS
    
    LOAD_MODELS --> VAE_LOAD["ShapeVAE"]
    LOAD_MODELS --> MODEL_LOAD["DiT Model"]
    LOAD_MODELS --> SCHED_LOAD["Scheduler"]
    LOAD_MODELS --> COND_LOAD["Conditioner"]
```

The pipelines share common preprocessing utilities and support CPU offloading through the `enable_model_cpu_offload()` method for memory-efficient inference on limited hardware.

Sources: [minimal_demo.py:15-34](), [hy3dgen/shapegen/pipelines.py:195-227](), [hy3dgen/shapegen/utils.py:89-127](), [hy3dgen/texgen/pipelines.py:54-87]()

## Performance Optimizations

Both pipelines include several performance optimization features:

**FlashVDM Acceleration:**
The shape generation pipeline supports FlashVDM through the `enable_flashvdm()` method, which provides adaptive key-value selection and turbo VAE variants for faster inference.

**CPU Offloading:**
Both pipelines implement `enable_model_cpu_offload()` for managing GPU memory usage by dynamically moving model components between CPU and GPU during inference.

**Turbo Mode:**
The texture generation pipeline includes a turbo mode that optimizes the diffusion process with reduced inference steps and accelerated attention mechanisms.

Sources: [hy3dgen/shapegen/pipelines.py:253-294](), [hy3dgen/shapegen/pipelines.py:329-417](), [hy3dgen/texgen/pipelines.py:105-108]()

---

