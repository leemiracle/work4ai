<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 8 Reference · fetched 2026-11-12 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/modelviewer-template.html
- assets/modelviewer-textured-template.html
- gradio_app.py
- hy3dgen/shapegen/models/__init__.py

</details>



This page provides technical reference documentation for Hunyuan3D 2.0, including configuration parameters, model variants, file formats, and core class hierarchies. This material is intended for developers integrating Hunyuan3D into applications or extending the system.

For step-by-step usage examples, see [Examples and Tutorials](#7). For detailed model architecture information, see [Model Architecture](#5). For user interface documentation, see [User Interfaces](#4).

## Command Line Configuration

The main entry point `gradio_app.py` accepts the following configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model_path` | str | `tencent/Hunyuan3D-2mini` | HuggingFace model path for shape generation |
| `--subfolder` | str | `hunyuan3d-dit-v2-mini-turbo` | Model subfolder variant |
| `--texgen_model_path` | str | `tencent/Hunyuan3D-2` | Model path for texture generation |
| `--port` | int | `8080` | Web server port |
| `--host` | str | `0.0.0.0` | Web server host address |
| `--device` | str | `cuda` | PyTorch device for inference |
| `--mc_algo` | str | `mc` | Marching cubes algorithm variant |
| `--cache-path` | str | `gradio_cache` | Directory for temporary file storage |
| `--enable_t23d` | flag | `False` | Enable text-to-3D generation |
| `--disable_tex` | flag | `False` | Disable texture synthesis |
| `--enable_flashvdm` | flag | `False` | Enable FlashVDM optimization |
| `--compile` | flag | `False` | Enable PyTorch compilation |
| `--low_vram_mode` | flag | `False` | Enable CPU offloading for low VRAM |

**Sources:** [gradio_app.py:647-661]()

## Model Variants and Paths

The system supports multiple model configurations through the `model_path` and `subfolder` parameters:

```mermaid
graph TB
    HF["HuggingFace Model Hub"]
    
    subgraph "Shape Generation Models"
        MINI["tencent/Hunyuan3D-2mini"]
        FULL["tencent/Hunyuan3D-2"] 
        MV["tencent/Hunyuan3D-2mv"]
    end
    
    subgraph "Model Subfolders"
        MINI_TURBO["hunyuan3d-dit-v2-mini-turbo"]
        MINI_STD["hunyuan3d-dit-v2-mini"]
        FULL_STD["hunyuan3d-dit-v2"]
        MV_STD["hunyuan3d-dit-v2-mv"]
    end
    
    subgraph "Texture Generation"
        TEX_MODEL["tencent/Hunyuan3D-2"]
    end
    
    HF --> MINI
    HF --> FULL
    HF --> MV
    
    MINI --> MINI_TURBO
    MINI --> MINI_STD
    FULL --> FULL_STD
    MV --> MV_STD
    
    HF --> TEX_MODEL
```

**Model Detection Logic:**
- `MV_MODE = 'mv' in args.model_path` - Enables multi-view input mode
- `TURBO_MODE = 'turbo' in args.subfolder` - Enables faster inference settings

**Sources:** [gradio_app.py:667-668](), [gradio_app.py:648-650]()

## File Formats and Data Structures

### Supported Export Formats

```python
SUPPORTED_FORMATS = ['glb', 'obj', 'ply', 'stl']
```

### Input/Output Data Flow

```mermaid
flowchart LR
    subgraph "Input Formats"
        PNG["PNG/JPG Images"]
        TXT["Text Prompts"]
        MESH_IN["Existing Meshes<br/>.obj/.glb"]
    end
    
    subgraph "Processing Types"
        PIL["PIL.Image"]
        TORCH["torch.Tensor"]
        TRIMESH["trimesh.Trimesh"]
        NUMPY["numpy.ndarray"]
    end
    
    subgraph "Output Formats"
        GLB[".glb files"]
        OBJ[".obj files"] 
        PLY[".ply files"]
        STL[".stl files"]
        HTML["HTML viewers"]
    end
    
    PNG --> PIL
    TXT --> TORCH
    MESH_IN --> TRIMESH
    
    PIL --> TORCH
    TORCH --> TRIMESH
    TRIMESH --> GLB
    TRIMESH --> OBJ
    TRIMESH --> PLY
    TRIMESH --> STL
    TRIMESH --> HTML
```

### Key Export Functions

- `export_mesh(mesh, save_folder, textured=False, type='glb')` - Main mesh export function
- `export_to_trimesh(outputs)` - Convert pipeline outputs to trimesh objects
- `build_model_viewer_html(save_folder, height, width, textured)` - Generate 3D viewer HTML

**Sources:** [gradio_app.py:85-94](), [gradio_app.py:103-132](), [gradio_app.py:690]()

## Core Class Hierarchy

### Shape Generation Pipeline

```mermaid
graph TB
    subgraph "Main Pipeline"
        FLOW["Hunyuan3DDiTFlowMatchingPipeline"]
        DIT["Hunyuan3DDiT"]
        VAE["ShapeVAE"]
    end
    
    subgraph "Image Encoders"
        DUAL["DualImageEncoder"]
        SINGLE["SingleImageEncoder"] 
        DINO["DinoImageEncoder"]
        CLIP["CLIPImageEncoder"]
    end
    
    subgraph "Processing Workers"
        REMBG["BackgroundRemover"]
        FACE_RED["FaceReducer"]
        FLOAT_REM["FloaterRemover"]
        DEGEN_REM["DegenerateFaceRemover"]
    end
    
    FLOW --> DIT
    FLOW --> VAE
    DUAL --> FLOW
    SINGLE --> FLOW
    DINO --> FLOW
    CLIP --> FLOW
    
    REMBG --> FLOW
    FACE_RED --> FLOW
    FLOAT_REM --> FLOW
    DEGEN_REM --> FLOW
```

### Texture Generation Pipeline

```mermaid
graph TB
    subgraph "Texture Pipeline"
        PAINT["Hunyuan3DPaintPipeline"]
        UNET["UNet2p5DConditionModel"]
        DELIGHT["Light_Shadow_Remover"]
    end
    
    subgraph "Text-to-Image"
        T2I["HunyuanDiTPipeline"]
    end
    
    PAINT --> UNET
    PAINT --> DELIGHT
    T2I --> PAINT
```

**Sources:** [hy3dgen/shapegen/models/__init__.py:26-28](), [gradio_app.py:720-741](), [gradio_app.py:695-711]()

## Configuration Mapping

### Generation Mode Settings

The web interface provides abstracted generation modes that map to specific parameter values:

| Mode | Steps | Use Case |
|------|-------|----------|
| Turbo | 5 | Fast generation for most cases |
| Fast | 10 | Complex geometry with speed priority |
| Standard | 30 | High quality, slower generation |

### Decode Mode Settings

| Mode | Octree Resolution | Memory Usage |
|------|------------------|--------------|
| Low | 196 | Minimal VRAM |
| Standard | 256 | Balanced |
| High | 384 | High quality output |

**Parameter Mapping Functions:**
- `on_gen_mode_change(value)` - Maps generation modes to step counts
- `on_decode_mode_change(value)` - Maps decode modes to octree resolution

**Sources:** [gradio_app.py:579-597](), [gradio_app.py:429-437]()

## Worker Initialization Pattern

The application follows a consistent pattern for initializing processing components:

```python
# Background removal
rmbg_worker = BackgroundRemover()

# Shape generation pipeline
i23d_worker = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
    args.model_path,
    subfolder=args.subfolder,
    use_safetensors=True,
    device=args.device,
)

# Post-processing workers
floater_remove_worker = FloaterRemover()
degenerate_face_remove_worker = DegenerateFaceRemover()
face_reduce_worker = FaceReducer()

# Optional texture generation
if not args.disable_tex:
    texgen_worker = Hunyuan3DPaintPipeline.from_pretrained(args.texgen_model_path)
```

### Conditional Feature Loading

Several features are loaded conditionally based on configuration flags:

- **Texture Generation:** `HAS_TEXTUREGEN` flag controls availability
- **Text-to-Image:** `HAS_T2I` and `args.enable_t23d` control text-to-3D
- **FlashVDM:** `args.enable_flashvdm` enables optimized inference
- **Model Compilation:** `args.compile` enables PyTorch compilation

**Sources:** [gradio_app.py:725-741](), [gradio_app.py:692-719]()

---

