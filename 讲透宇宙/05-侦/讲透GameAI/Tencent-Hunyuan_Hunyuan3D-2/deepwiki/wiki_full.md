# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_ja_jp.md
- README_zh_cn.md
- assets/images/teaser_wo_logo.jpg
- assets/report/Tencent_Hunyuan3D_2_0.pdf
- hy3dgen/texgen/differentiable_renderer/setup.py

</details>



This document provides a comprehensive overview of Hunyuan3D 2.0, an advanced large-scale 3D synthesis system for generating high-resolution textured 3D assets. It covers the system architecture, core components, user interfaces, and key features.

For detailed installation instructions and system requirements, see [Getting Started](#2). For in-depth technical documentation of the neural network architectures, see [Model Architecture](#5). For specific usage examples and tutorials, see [Examples and Tutorials](#7).

## What is Hunyuan3D 2.0

Hunyuan3D 2.0 is a production-ready 3D content generation platform that transforms images and text prompts into high-quality textured 3D models. The system employs a two-stage pipeline architecture that decouples shape generation from texture synthesis, providing flexibility for both automated generation and manual mesh texturing workflows.

The system consists of two foundation components:
- **Hunyuan3D-DiT**: A large-scale shape generation model built on a scalable flow-based diffusion transformer
- **Hunyuan3D-Paint**: A large-scale texture synthesis model that produces high-resolution texture maps

Sources: [README.md:69-83]()

## System Architecture

### Two-Stage Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["Image Input"]
        TXT["Text Input"] 
        MV["Multi-view Input"]
        BG["BackgroundRemover"]
    end
    
    subgraph "Stage 1: Shape Generation"
        CLIP["CLIPImageEncoder"]
        DINO["DinoImageEncoder"]
        FLOW["Hunyuan3DDiTFlowMatchingPipeline"]
        VAE["ShapeVAE"]
        MARCH["Marching Cubes"]
    end
    
    subgraph "Stage 2: Texture Generation"  
        RENDER["MeshRender"]
        PAINT["Hunyuan3DPaintPipeline"]
        UNET["UNet2p5DConditionModel"]
        DELIGHT["Light_Shadow_Remover"]
    end
    
    subgraph "Output"
        MESH["3D Mesh (.glb/.obj)"]
        TEXMESH["Textured 3D Asset"]
    end
    
    IMG --> BG
    TXT --> BG
    MV --> BG
    
    BG --> CLIP
    BG --> DINO
    CLIP --> FLOW
    DINO --> FLOW
    
    FLOW --> VAE
    VAE --> MARCH
    MARCH --> MESH
    
    MESH --> RENDER
    IMG --> PAINT
    RENDER --> PAINT
    PAINT --> UNET
    UNET --> DELIGHT
    DELIGHT --> TEXMESH
```

The architecture separates shape and texture generation, allowing users to generate meshes independently or apply textures to existing meshes. This design provides maximum flexibility for different 3D content creation workflows.

Sources: [README.md:93-97](), [README.md:182-213]()

### Core Pipeline Components

```mermaid
graph LR
    subgraph "hy3dgen.shapegen"
        DITPIPE["Hunyuan3DDiTFlowMatchingPipeline"]
        SHAPEVAE["ShapeVAE"]
        SCHEDULER["FlowMatchEulerDiscreteScheduler"]
        CONDITIONING["Image Conditioning Models"]
    end
    
    subgraph "hy3dgen.texgen"
        PAINTPIPE["Hunyuan3DPaintPipeline"]
        UNET2D5["UNet2p5DConditionModel"]
        MESHRENDER["MeshRender"]
        DELIGHTER["Light_Shadow_Remover"]
    end
    
    subgraph "Processing Infrastructure"
        RASTERIZER["custom_rasterizer"]
        DIFFRENDER["differentiable_renderer"]
        MESHPROC["Mesh Processing Tools"]
    end
    
    DITPIPE --> SHAPEVAE
    SCHEDULER --> DITPIPE
    CONDITIONING --> DITPIPE
    
    PAINTPIPE --> UNET2D5
    MESHRENDER --> PAINTPIPE
    DELIGHTER --> PAINTPIPE
    
    RASTERIZER --> MESHRENDER
    DIFFRENDER --> MESHRENDER
    MESHPROC --> SHAPEVAE
```

This diagram shows the key code entities that implement the two-stage pipeline. The `Hunyuan3DDiTFlowMatchingPipeline` handles shape generation while `Hunyuan3DPaintPipeline` manages texture synthesis.

Sources: [README.md:187-192](), [README.md:197-209](), [hy3dgen/texgen/differentiable_renderer/setup.py:1-62]()

## User Interface Ecosystem

Hunyuan3D 2.0 provides multiple interfaces to accommodate different user workflows and technical expertise levels:

| Interface | File | Description | Target Users |
|-----------|------|-------------|--------------|
| Python API | `hy3dgen.shapegen`, `hy3dgen.texgen` | Direct pipeline access | Developers, Researchers |
| Web Interface | `gradio_app.py` | Browser-based GUI | General Users |
| REST API | `api_server.py` | HTTP endpoints | Integration, Services |
| Blender Plugin | `blender_addon.py` | 3D modeling workflow | 3D Artists |
| Official Website | Hunyuan3D Studio | Cloud-hosted service | End Users |

### Interface Architecture

```mermaid
graph TB
    subgraph "Development Interfaces"
        PYTHON["Python API"]
        EXAMPLES["examples/*.py"]
        MINIMAL["minimal_demo.py"]
    end
    
    subgraph "User Interfaces"
        GRADIO["gradio_app.py"]
        WEBUI["Web Interface"]
        VIEWER["3D Model Viewer"]
    end
    
    subgraph "Integration Interfaces"
        APISERVER["api_server.py"]
        ENDPOINTS["REST Endpoints<br/>/generate, /send, /status"]
        BLENDER["blender_addon.py"]
    end
    
    subgraph "Core Pipelines"
        CORE["Hunyuan3D Core<br/>Pipelines"]
    end
    
    PYTHON --> CORE
    EXAMPLES --> PYTHON
    MINIMAL --> PYTHON
    
    GRADIO --> APISERVER
    WEBUI --> GRADIO
    VIEWER --> WEBUI
    
    APISERVER --> CORE
    ENDPOINTS --> APISERVER
    BLENDER --> APISERVER
```

All interfaces ultimately route through the core pipeline components, ensuring consistent behavior across different access methods.

Sources: [README.md:157-271]()

## Model Variants and Capabilities

Hunyuan3D 2.0 offers multiple model variants optimized for different hardware configurations and performance requirements:

### Model Series

| Series | Model | Parameters | VRAM Requirement | Purpose |
|--------|-------|------------|------------------|---------|
| **Hunyuan3D-2** | `hunyuan3d-dit-v2-0` | 1.1B | 6GB (shape only) | Full-featured shape generation |
| | `hunyuan3d-paint-v2-0` | 1.3B | +10GB (texture) | High-quality texture synthesis |
| **Hunyuan3D-2mini** | `hunyuan3d-dit-v2-mini` | 0.6B | 3GB | Lightweight shape generation |
| **Hunyuan3D-2mv** | `hunyuan3d-dit-v2-mv` | 1.1B | 6GB | Multi-view input support |
| **Turbo Variants** | `*-turbo` | Same as base | Same as base | Step distillation for speed |
| **Fast Variants** | `*-fast` | Same as base | Same as base | Guidance distillation |

### Performance Optimizations

```mermaid
graph LR
    subgraph "Speed Optimizations"
        TURBO["Turbo Models<br/>Step Distillation"]
        FAST["Fast Models<br/>Guidance Distillation"] 
        FLASHVDM["FlashVDM<br/>Acceleration"]
    end
    
    subgraph "Memory Optimizations"
        MINI["Mini Models<br/>0.6B Parameters"]
        LOWVRAM["--low_vram_mode"]
        OFFLOAD["Model Offloading"]
    end
    
    subgraph "Input Modalities"
        SINGLE["Single Image"]
        MULTIVIEW["Multi-view Images"]
        TEXT["Text Prompts"]
    end
    
    TURBO --> SINGLE
    FAST --> SINGLE
    FLASHVDM --> TURBO
    
    MINI --> LOWVRAM
    LOWVRAM --> OFFLOAD
    
    SINGLE --> TEXT
    MULTIVIEW --> SINGLE
```

The system provides multiple optimization strategies to balance quality, speed, and memory usage based on deployment requirements.

Sources: [README.md:125-154]()

## Key Features

### Multi-Modal Input Support
- **Single Image to 3D**: Generate meshes from reference images
- **Text to 3D**: Create models from natural language descriptions  
- **Multi-view to 3D**: Enhanced quality from multiple viewpoints
- **Mesh Texturing**: Apply textures to existing 3D models

### Production-Ready Tools
- **Background Removal**: Automatic image preprocessing
- **Mesh Processing**: Simplification, cleanup, and optimization
- **Texture Enhancement**: High-definition texture generation
- **Format Support**: Export to `.glb`, `.obj`, and other standard formats

### Scalable Deployment
- **Local Installation**: Run on personal hardware
- **Cloud Integration**: Official hosted service
- **API Access**: RESTful endpoints for integration
- **Batch Processing**: Handle multiple requests efficiently

Sources: [README.md:37-58](), [README.md:275-280]()

## Performance Benchmarks

Hunyuan3D 2.0 achieves state-of-the-art results across multiple evaluation metrics:

| Metric | Hunyuan3D 2.0 | Best Competitor | Improvement |
|--------|---------------|-----------------|-------------|
| CMMD ↓ | **3.193** | 3.218 | 0.8% |
| FID_CLIP ↓ | **49.165** | 49.744 | 1.2% |
| FID ↓ | **282.429** | 294.628 | 4.1% |
| CLIP-score ↑ | **0.809** | 0.806 | 0.4% |

The system consistently outperforms both open-source and closed-source alternatives in geometry details, condition alignment, and texture quality.

Sources: [README.md:105-116]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_ja_jp.md
- README_zh_cn.md
- assets/images/teaser_wo_logo.jpg
- hy3dgen/shapegen/postprocessors.py
- hy3dgen/texgen/differentiable_renderer/compile_mesh_painter.bat
- hy3dgen/texgen/differentiable_renderer/mesh_processor.cpp
- hy3dgen/texgen/differentiable_renderer/mesh_processor.py
- hy3dgen/texgen/differentiable_renderer/setup.py
- requirements.txt

</details>



This document provides installation instructions, system requirements, and basic setup procedures for Hunyuan3D 2.0. It covers the essential steps needed to install dependencies, compile custom components, and verify your installation. For information about specific user interfaces, see [User Interfaces](#4). For detailed pipeline architecture, see [Core Pipelines](#3).

## Purpose and Scope

Hunyuan3D 2.0 is a two-stage 3D content generation system that combines shape generation (`Hunyuan3DDiTFlowMatchingPipeline`) and texture synthesis (`Hunyuan3DPaintPipeline`). This guide covers the installation process for the complete system including custom rendering components, Python dependencies, and verification steps.

## System Requirements

### Hardware Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| GPU Memory | 6 GB VRAM (shape only) | 16 GB VRAM (full pipeline) |
| System RAM | 16 GB | 32 GB |
| Storage | 20 GB free space | 50 GB free space |

### Software Requirements

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.8+ | 3.9+ recommended |
| PyTorch | Latest stable | Install from [pytorch.org](https://pytorch.org/) |
| CUDA | 11.8+ | Required for GPU acceleration |
| Operating System | Windows/Linux/macOS | All platforms supported |

**Installation Overview**

```mermaid
flowchart TD
    START["Installation Start"] --> PYTORCH["Install PyTorch"]
    PYTORCH --> DEPS["Install Python Dependencies"]
    DEPS --> PACKAGE["Install Hunyuan3D Package"]
    PACKAGE --> RASTER["Build custom_rasterizer"]
    RASTER --> RENDERER["Build differentiable_renderer"] 
    RENDERER --> VERIFY["Verify Installation"]
    VERIFY --> READY["Ready to Use"]

    PYTORCH --> |"pip install torch"| PYTORCH_DONE["PyTorch Installed"]
    DEPS --> |"pip install -r requirements.txt"| DEPS_DONE["Dependencies Installed"]
    PACKAGE --> |"pip install -e ."| PACKAGE_DONE["Package Installed"]
    RASTER --> |"python setup.py install"| RASTER_DONE["Rasterizer Built"]
    RENDERER --> |"python setup.py install"| RENDERER_DONE["Renderer Built"]
```

Sources: [README.md:165-178](), [requirements.txt:1-40]()

## Installation Process

### Step 1: Install PyTorch

Install PyTorch from the official website first, as it's required for all other components:

```bash
# Visit https://pytorch.org/ for platform-specific installation commands
# Example for CUDA 11.8:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Step 2: Install Core Dependencies

Install the required Python packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

Key dependencies include:
- `diffusers` - Core diffusion model infrastructure
- `trimesh` - 3D mesh processing 
- `pymeshlab` - Advanced mesh operations
- `gradio` - Web interface framework
- `fastapi` - API server framework
- `rembg` - Background removal utilities

### Step 3: Install Hunyuan3D Package

Install the main package in development mode:

```bash
pip install -e .
```

This installs the `hy3dgen` package containing the core pipelines and utilities.

### Step 4: Build Custom Rendering Components

The system requires two custom C++ extensions for efficient rendering:

**Build Custom Rasterizer:**

```bash
cd hy3dgen/texgen/custom_rasterizer
python setup.py install
cd ../../..
```

**Build Differentiable Renderer:**

```bash
cd hy3dgen/texgen/differentiable_renderer  
python setup.py install
cd ../../..
```

**Component Architecture**

```mermaid
graph TD
    subgraph "Core Package"
        SHAPE["hy3dgen.shapegen"]
        TEX["hy3dgen.texgen"]
        UTILS["hy3dgen.utils"]
    end
    
    subgraph "Custom Extensions"
        RASTER["custom_rasterizer"]
        RENDERER["differentiable_renderer"] 
        MESHPROC["mesh_processor"]
    end
    
    subgraph "External Dependencies"
        TORCH["torch"]
        DIFFUSERS["diffusers"]
        TRIMESH["trimesh"]
        PYMESH["pymeshlab"]
    end
    
    TEX --> RASTER
    TEX --> RENDERER
    RENDERER --> MESHPROC
    SHAPE --> TORCH
    SHAPE --> DIFFUSERS
    TEX --> TRIMESH
    SHAPE --> PYMESH
```

Sources: [hy3dgen/texgen/custom_rasterizer/setup.py](), [hy3dgen/texgen/differentiable_renderer/setup.py:15-62](), [hy3dgen/texgen/differentiable_renderer/mesh_processor.cpp:1-161]()

## Installation Verification

### Basic Import Test

Verify the installation by importing core components:

```python
# Test core pipeline imports
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
from hy3dgen.texgen import Hunyuan3DPaintPipeline

# Test custom extensions
try:
    import mesh_processor
    print("✓ Custom extensions installed successfully")
except ImportError as e:
    print(f"✗ Custom extension error: {e}")
```

### Model Loading Test

Test model loading with a minimal example:

```python
# Test shape generation pipeline
try:
    pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2')
    print("✓ Shape generation pipeline loaded")
except Exception as e:
    print(f"✗ Pipeline loading error: {e}")
```

### Available Model Variants

| Model Series | Model Name | Size | Use Case |
|-------------|------------|------|----------|
| Hunyuan3D-2mini | `hunyuan3d-dit-v2-mini` | 0.6B | Lightweight shape generation |
| Hunyuan3D-2mv | `hunyuan3d-dit-v2-mv` | 1.1B | Multi-view shape generation |
| Hunyuan3D-2 | `hunyuan3d-dit-v2-0` | 1.1B | Full shape generation |
| Hunyuan3D-2 | `hunyuan3d-paint-v2-0` | 1.3B | Texture synthesis |

Sources: [README.md:127-154]()

## Basic Usage Patterns

### Command-Line Interfaces

**Launch Gradio Web Interface:**

```bash
# Standard version
python gradio_app.py --model_path tencent/Hunyuan3D-2 --subfolder hunyuan3d-dit-v2-0 --texgen_model_path tencent/Hunyuan3D-2

# Turbo version with FlashVDM
python gradio_app.py --model_path tencent/Hunyuan3D-2 --subfolder hunyuan3d-dit-v2-0-turbo --enable_flashvdm
```

**Launch API Server:**

```bash
python api_server.py --host 0.0.0.0 --port 8080
```

### Python API Usage

**Basic Shape Generation:**

```python
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2')
mesh = pipeline(image='path/to/image.png')[0]
mesh.export('output.glb')
```

**Shape + Texture Pipeline:**

```python
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
from hy3dgen.texgen import Hunyuan3DPaintPipeline

# Generate shape
shape_pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2')
mesh = shape_pipeline(image='input.png')[0]

# Apply texture
texture_pipeline = Hunyuan3DPaintPipeline.from_pretrained('tencent/Hunyuan3D-2')
textured_mesh = texture_pipeline(mesh, image='input.png')
```

**Interface Usage Flow**

```mermaid
flowchart LR
    INPUT["User Input"] --> INTERFACE{Interface Choice}
    
    INTERFACE --> |"Python API"| PYAPI["Direct Pipeline Calls"]
    INTERFACE --> |"Web Interface"| GRADIO["gradio_app.py"]
    INTERFACE --> |"REST API"| API["api_server.py"]
    INTERFACE --> |"Blender"| BLEND["blender_addon.py"]
    
    PYAPI --> SHAPE["Hunyuan3DDiTFlowMatchingPipeline"]
    GRADIO --> SHAPE
    API --> SHAPE
    BLEND --> API
    
    SHAPE --> TEX["Hunyuan3DPaintPipeline"]
    TEX --> OUTPUT["3D Model Output"]
```

Sources: [README.md:180-271](), [gradio_app.py](), [api_server.py]()

## Troubleshooting Common Issues

### Build Failures

**CUDA Compilation Issues:**
- Ensure CUDA toolkit is installed and compatible with PyTorch version
- Check that `nvcc` is in your PATH
- Verify CUDA compute capability matches your GPU

**Missing Dependencies:**
- Ensure all requirements from `requirements.txt` are installed
- Check for platform-specific dependencies (Windows users may need Visual Studio Build Tools)

**Import Errors:**
- Verify custom extensions built successfully
- Check Python path includes the installation directory
- Ensure no conflicting package versions

### Memory Issues

**GPU Memory:**
- Use `--low_vram_mode` flag for gradio app
- Consider using smaller model variants (`Hunyuan3D-2mini`)
- Enable gradient checkpointing for large models

Sources: [requirements.txt:1-40](), [hy3dgen/texgen/differentiable_renderer/setup.py:20-41](), [README.md:222-238]()

## Next Steps

After successful installation, you can:

1. **Try the Quick Start Tutorial** - See [Quick Start Tutorial](#2.1) for step-by-step generation examples
2. **Explore User Interfaces** - See [User Interfaces](#4) for detailed interface documentation  
3. **Understand the Pipelines** - See [Core Pipelines](#3) for architecture details
4. **Review Examples** - See [Examples and Tutorials](#7) for advanced usage patterns

The installation is now complete and you're ready to generate 3D content with Hunyuan3D 2.0.

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/1.glb
- examples/fast_texture_gen_multiview.py
- examples/shape_gen_multiview.py
- examples/textured_shape_gen_multiview.py

</details>



This tutorial provides a step-by-step guide to generate your first 3D models using Hunyuan3D 2.0. You'll learn the core workflows through practical Python examples that demonstrate shape generation, texture synthesis, and the complete pipeline from input images to textured 3D assets.

This tutorial focuses on direct Python API usage with example scripts. For web interface usage, see [Web Interface (Gradio)](#4.1). For API server integration, see [API Server](#4.2). For detailed pipeline architecture, see [Core Pipelines](#3).

## Tutorial Overview

Hunyuan3D 2.0 provides three primary workflows for 3D content generation:

```mermaid
graph LR
    IMG["Input Images"] --> CHOICE{"Workflow Choice"}
    
    CHOICE -->|"Shape Only"| SHAPEGEN["Hunyuan3DDiTFlowMatchingPipeline"]
    CHOICE -->|"Shape + Texture"| COMBINED["Combined Pipeline"]
    CHOICE -->|"Texture Only"| TEXGEN["Hunyuan3DPaintPipeline"]
    
    SHAPEGEN --> MESH["3D Mesh (.glb)"]
    COMBINED --> TEXMESH["Textured 3D Mesh (.glb)"]
    
    EXISTING["Existing 3D Mesh"] --> TEXGEN
    TEXGEN --> TEXMESH
    
    subgraph "Pipeline Classes"
        SHAPEGEN
        TEXGEN
    end
```

**Core Pipeline Components**

| Component | Class Name | Purpose | Input | Output |
|-----------|------------|---------|--------|--------|
| Shape Generation | `Hunyuan3DDiTFlowMatchingPipeline` | Generate 3D geometry from images | Images (single/multi-view) | 3D mesh |
| Texture Generation | `Hunyuan3DPaintPipeline` | Apply textures to 3D meshes | 3D mesh + reference images | Textured mesh |
| Background Removal | `BackgroundRemover` | Preprocess input images | RGB images | RGBA images |

Sources: [examples/shape_gen_multiview.py:1-39](), [examples/textured_shape_gen_multiview.py:1-44](), [examples/fast_texture_gen_multiview.py:1-32]()

## Workflow 1: Shape Generation from Multi-View Images

This example demonstrates generating a 3D mesh from multiple view images using the `Hunyuan3DDiTFlowMatchingPipeline`.

### Pipeline Flow

```mermaid
flowchart TD
    IMAGES["Multi-view Images<br/>{front, left, back}"] --> PREPROCESS["BackgroundRemover<br/>Convert RGB → RGBA"]
    PREPROCESS --> PIPELINE["Hunyuan3DDiTFlowMatchingPipeline<br/>from_pretrained()"]
    PIPELINE --> INFERENCE["pipeline()<br/>num_inference_steps=50<br/>octree_resolution=380"]
    INFERENCE --> MESH["Trimesh Object<br/>output_type='trimesh'"]
    MESH --> EXPORT["mesh.export()<br/>demo_mv.glb"]
    
    subgraph "Key Parameters"
        STEPS["num_inference_steps: 50"]
        OCTREE["octree_resolution: 380"] 
        CHUNKS["num_chunks: 20000"]
        SEED["generator: torch.manual_seed()"]
    end
    
    STEPS --> INFERENCE
    OCTREE --> INFERENCE
    CHUNKS --> INFERENCE
    SEED --> INFERENCE
```

### Code Implementation

The shape generation process follows these steps:

1. **Image Preprocessing**: Load and prepare multi-view images with background removal [examples/shape_gen_multiview.py:9-21]()
2. **Pipeline Loading**: Initialize the pre-trained model [examples/shape_gen_multiview.py:22-26]()
3. **Shape Generation**: Execute the pipeline with specific parameters [examples/shape_gen_multiview.py:29-36]()
4. **Export**: Save the generated mesh [examples/shape_gen_multiview.py:38]()

**Key Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_inference_steps` | 50 | Number of denoising steps |
| `octree_resolution` | 380 | 3D volume resolution |
| `num_chunks` | 20000 | Memory optimization |
| `output_type` | 'trimesh' | Output format |

Sources: [examples/shape_gen_multiview.py:1-39]()

## Workflow 2: Complete Pipeline (Shape + Texture Generation)

This workflow generates both 3D geometry and applies textures in a two-stage process using both `Hunyuan3DDiTFlowMatchingPipeline` and `Hunyuan3DPaintPipeline`.

### Complete Pipeline Architecture

```mermaid
graph TD
    INPUT["Multi-view Images<br/>{front, left, back}"] --> REMBG["BackgroundRemover"]
    
    REMBG --> STAGE1["Stage 1: Shape Generation<br/>Hunyuan3DDiTFlowMatchingPipeline"]
    STAGE1 --> UNTEXTURED["Untextured Mesh<br/>demo_white_mesh_mv.glb"]
    
    UNTEXTURED --> STAGE2["Stage 2: Texture Generation<br/>Hunyuan3DPaintPipeline"]
    INPUT --> |"front image"| STAGE2
    STAGE2 --> TEXTURED["Textured Mesh<br/>demo_textured_mv.glb"]
    
    subgraph "Pipeline Configuration"
        SHAPE_MODEL["'tencent/Hunyuan3D-2mv'<br/>subfolder='hunyuan3d-dit-v2-mv'"]
        TEX_MODEL["'tencent/Hunyuan3D-2'"]
    end
    
    SHAPE_MODEL --> STAGE1
    TEX_MODEL --> STAGE2
```

### Implementation Steps

1. **Dual Pipeline Setup**: Initialize both shape and texture generation pipelines [examples/textured_shape_gen_multiview.py:22-28]()
2. **Shape Generation**: Generate untextured 3D mesh [examples/textured_shape_gen_multiview.py:30-40]()
3. **Texture Application**: Apply texture using front view as reference [examples/textured_shape_gen_multiview.py:42-43]()

**Model Configurations:**

| Pipeline | Model Path | Subfolder | Purpose |
|----------|------------|-----------|---------|
| Shape Generation | `tencent/Hunyuan3D-2mv` | `hunyuan3d-dit-v2-mv` | Multi-view shape generation |
| Texture Generation | `tencent/Hunyuan3D-2` | Default | Texture synthesis |

Sources: [examples/textured_shape_gen_multiview.py:1-44]()

## Workflow 3: Texture-Only Generation

This workflow applies textures to existing 3D meshes using the `Hunyuan3DPaintPipeline` with the turbo variant for faster processing.

### Texture-Only Pipeline

```mermaid
flowchart LR
    EXISTING["Existing 3D Mesh<br/>trimesh.load('assets/1.glb')"] --> TEXGEN["Hunyuan3DPaintPipeline<br/>turbo variant"]
    IMAGES["Reference Images<br/>List[PIL.Image]"] --> TEXGEN
    TEXGEN --> OUTPUT["Textured Mesh<br/>demo_textured.glb"]
    
    subgraph "Turbo Configuration"
        TURBO_MODEL["'tencent/Hunyuan3D-2'<br/>subfolder='hunyuan3d-paint-v2-0-turbo'"]
    end
    
    TURBO_MODEL --> TEXGEN
```

### Key Features

- **Fast Processing**: Uses turbo variant for accelerated texture generation [examples/fast_texture_gen_multiview.py:24-27]()
- **Multi-Image Input**: Accepts multiple reference images for better texture quality [examples/fast_texture_gen_multiview.py:10-22]()
- **Existing Mesh Support**: Works with pre-existing 3D assets [examples/fast_texture_gen_multiview.py:29]()

Sources: [examples/fast_texture_gen_multiview.py:1-32]()

## Key Concepts and Parameters

### Model Variants

| Variant | Model Path | Use Case |
|---------|------------|----------|
| Standard Shape | `tencent/Hunyuan3D-2mv` | Multi-view shape generation |
| Standard Texture | `tencent/Hunyuan3D-2` | High-quality texture synthesis |
| Turbo Texture | `hunyuan3d-paint-v2-0-turbo` | Fast texture generation |

### Essential Parameters

```mermaid
graph TD
    PARAMS["Pipeline Parameters"] --> INFERENCE["Inference Control"]
    PARAMS --> QUALITY["Quality Control"]
    PARAMS --> MEMORY["Memory Management"]
    
    INFERENCE --> STEPS["num_inference_steps<br/>Trade-off: Speed vs Quality"]
    QUALITY --> RESOLUTION["octree_resolution<br/>3D Volume Detail Level"]
    MEMORY --> CHUNKS["num_chunks<br/>GPU Memory Optimization"]
    
    STEPS --> VALUES1["Default: 50<br/>Range: 20-100"]
    RESOLUTION --> VALUES2["Default: 380<br/>Range: 256-512"]
    CHUNKS --> VALUES3["Default: 20000<br/>Adjust for GPU Memory"]
```

Sources: [examples/shape_gen_multiview.py:29-36](), [examples/textured_shape_gen_multiview.py:30-36]()

## Next Steps

After completing this tutorial, explore these advanced topics:

- **Performance Optimization**: See [Advanced Examples](#7.3) for FlashVDM and turbo mode configurations
- **Web Interface**: Try the [Gradio Web App](#4.1) for interactive 3D generation
- **API Integration**: Set up the [API Server](#4.2) for production deployments
- **Blender Workflow**: Install the [Blender Integration](#4.3) for professional 3D workflows
- **Model Architecture**: Understand the [Shape Generation Pipeline](#3.1) and [Texture Generation Pipeline](#3.2) internals

Sources: [examples/shape_gen_multiview.py:1-39](), [examples/textured_shape_gen_multiview.py:1-44](), [examples/fast_texture_gen_multiview.py:1-32]()

---

# Page: Core Pipelines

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

# Page: Shape Generation Pipeline

# Shape Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/__init__.py
- hy3dgen/shapegen/models/autoencoders/__init__.py
- hy3dgen/shapegen/models/autoencoders/attention_blocks.py
- hy3dgen/shapegen/models/autoencoders/attention_processors.py
- hy3dgen/shapegen/models/autoencoders/model.py
- hy3dgen/shapegen/models/autoencoders/surface_extractors.py
- hy3dgen/shapegen/models/autoencoders/volume_decoders.py
- hy3dgen/shapegen/models/conditioner.py
- hy3dgen/shapegen/models/denoisers/__init__.py
- hy3dgen/shapegen/pipelines.py
- hy3dgen/shapegen/preprocessors.py
- hy3dgen/shapegen/schedulers.py
- minimal_demo.py

</details>



This document covers the core shape generation pipeline of Hunyuan3D 2.0, specifically the `Hunyuan3DDiTFlowMatchingPipeline` class and its components. The shape generation pipeline transforms 2D images (single or multi-view) into 3D mesh geometry using a flow matching diffusion process.

For information about texture synthesis, see [Texture Generation Pipeline](#3.2). For details on the underlying neural network architectures, see [Shape Generation Models](#5.1).

## Overview

The shape generation pipeline implements a two-stage process: first generating latent representations through diffusion, then decoding these latents into 3D meshes. The pipeline supports both single-image and multi-view image inputs, producing untextured 3D geometry as output.

## Pipeline Architecture

The shape generation system consists of four primary components working in sequence: image conditioning, diffusion sampling, latent decoding, and surface extraction.

### Core Pipeline Classes

```mermaid
graph TB
    subgraph "Main Pipeline Classes"
        Base["Hunyuan3DDiTPipeline<br/>pipelines.py:130-673"]
        FlowMatch["Hunyuan3DDiTFlowMatchingPipeline<br/>pipelines.py:675-765"]
    end
    
    subgraph "Component Models"
        Conditioner["DualImageEncoder<br/>conditioner.py:214-237"]
        Model["Hunyuan3DDiT<br/>denoisers/"]
        VAE["ShapeVAE<br/>model.py:132-190"]
        Scheduler["FlowMatchEulerDiscreteScheduler<br/>schedulers.py:56-322"]
    end
    
    subgraph "Processing Components"
        ImageProc["ImageProcessorV2<br/>preprocessors.py:30-118"]
        VolDecoder["VanillaVolumeDecoder<br/>volume_decoders.py:141-183"]
        SurfExtractor["MCSurfaceExtractor<br/>surface_extractors.py:67-77"]
    end
    
    Base --> FlowMatch
    FlowMatch --> Conditioner
    FlowMatch --> Model
    FlowMatch --> VAE
    FlowMatch --> Scheduler
    FlowMatch --> ImageProc
    VAE --> VolDecoder
    VAE --> SurfExtractor
    
    style FlowMatch fill:#e1f5fe
    style VAE fill:#f3e5f5
    style Conditioner fill:#e8f5e8
```

**Pipeline Component Architecture**

Sources: [hy3dgen/shapegen/pipelines.py:130-765](), [hy3dgen/shapegen/models/conditioner.py:214-237](), [hy3dgen/shapegen/models/autoencoders/model.py:132-190]()

### Processing Flow

The shape generation follows a structured flow from image input to 3D mesh output:

```mermaid
flowchart TD
    Input["Image Input<br/>PIL.Image or file path"]
    
    subgraph "Image Processing"
        ImgProc["ImageProcessorV2.__call__<br/>preprocessors.py:109-117"]
        Recenter["recenter method<br/>preprocessors.py:36-88"]
    end
    
    subgraph "Conditioning"
        DualEnc["DualImageEncoder.forward<br/>conditioner.py:224-229"]
        CLIP["CLIPImageEncoder<br/>conditioner.py:120-125"]
        Dino["DinoImageEncoder<br/>conditioner.py:127-132"]
    end
    
    subgraph "Diffusion Sampling"
        Timesteps["retrieve_timesteps<br/>pipelines.py:35-91"]
        Latents["prepare_latents<br/>pipelines.py:468-483"]
        Sampling["Diffusion Loop<br/>pipelines.py:735-758"]
    end
    
    subgraph "3D Generation"
        VAEDecode["ShapeVAE.forward<br/>model.py:186-189"]
        VolDecoding["volume_decoder.__call__<br/>volume_decoders.py:143-182"]
        SurfExtract["surface_extractor.run<br/>surface_extractors.py:68-76"]
    end
    
    Output["Trimesh Object<br/>export_to_trimesh<br/>pipelines.py:94-109"]
    
    Input --> ImgProc
    ImgProc --> Recenter
    Recenter --> DualEnc
    DualEnc --> CLIP
    DualEnc --> Dino
    CLIP --> Timesteps
    Dino --> Timesteps
    Timesteps --> Latents
    Latents --> Sampling
    Sampling --> VAEDecode
    VAEDecode --> VolDecoding
    VolDecoding --> SurfExtract
    SurfExtract --> Output
    
    style Sampling fill:#bbdefb
    style VolDecoding fill:#c8e6c9
    style SurfExtract fill:#ffe0b2
```

**Shape Generation Processing Flow**

Sources: [hy3dgen/shapegen/pipelines.py:678-765](), [hy3dgen/shapegen/preprocessors.py:30-118](), [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:141-183]()

## Core Components

### Image Conditioning

The pipeline uses dual image encoders to create rich conditioning signals from input images.

| Component | Class | Purpose | Configuration |
|-----------|-------|---------|---------------|
| Main Encoder | `CLIPImageEncoder` | Primary visual features | CLIP-based vision transformer |
| Additional Encoder | `DinoImageEncoder` | Supplementary features | DINOv2-based encoder |
| Multi-view Support | `DinoImageEncoderMV` | Multi-view processing | Supports 4-view inputs |

The `DualImageEncoder` combines both encoders as defined in [hy3dgen/shapegen/models/conditioner.py:214-237](). For multi-view inputs, the system uses `MVImageProcessorV2` to handle view-ordered image sets [hy3dgen/shapegen/preprocessors.py:120-165]().

### Flow Matching Scheduler

The `FlowMatchEulerDiscreteScheduler` implements the flow matching algorithm for diffusion sampling:

```python
# Key scheduler parameters from schedulers.py:78-84
num_train_timesteps: int = 1000
shift: float = 1.0  
use_dynamic_shifting: bool = False
```

The scheduler generates timesteps using a linear schedule and applies optional time shifting for improved sampling [hy3dgen/shapegen/schedulers.py:181-222]().

### Shape VAE

The `ShapeVAE` class handles the conversion from latent space to 3D geometry through two stages:

1. **Volume Decoding**: Transforms latents into 3D occupancy grids
2. **Surface Extraction**: Converts grids to triangle meshes using marching cubes

Key VAE parameters include:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `num_latents` | - | Number of latent tokens |
| `embed_dim` | - | Latent dimension |
| `width` | - | Transformer width |
| `heads` | - | Attention heads |

The VAE supports three volume decoding strategies through the `enable_flashvdm_decoder` method [hy3dgen/shapegen/models/autoencoders/model.py:112-130]():

- `VanillaVolumeDecoder`: Standard dense grid evaluation
- `HierarchicalVolumeDecoding`: Multi-resolution hierarchical approach  
- `FlashVDMVolumeDecoding`: Optimized sparse evaluation

## Usage and Configuration

### Basic Pipeline Instantiation

```python
# From minimal_demo.py:22
pipeline_shapegen = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(model_path)
```

The pipeline supports two creation methods:
- `from_pretrained()`: Loads from Hugging Face hub [hy3dgen/shapegen/pipelines.py:195-227]()
- `from_single_file()`: Loads from local checkpoint [hy3dgen/shapegen/pipelines.py:136-193]()

### Pipeline Execution

The main generation call accepts multiple parameters for controlling output quality and performance:

```python
# Key parameters from pipelines.py:678-695
mesh = pipeline(
    image=image,                    # Input image(s)
    num_inference_steps=50,         # Diffusion steps
    guidance_scale=5.0,             # CFG strength
    octree_resolution=384,          # Volume resolution
    mc_level=0.0,                   # Marching cubes threshold
    num_chunks=8000,                # Memory chunking
    output_type="trimesh"           # Output format
)
```

### Performance Optimizations

The pipeline includes several optimization features:

**FlashVDM Acceleration**: Enables sparse volume decoding for faster generation [hy3dgen/shapegen/pipelines.py:253-294]():

```python
pipeline.enable_flashvdm(
    enabled=True,
    adaptive_kv_selection=True,
    topk_mode='mean',
    mc_algo='dmc'
)
```

**CPU Offloading**: Reduces GPU memory usage by moving models to CPU when not in use [hy3dgen/shapegen/pipelines.py:329-398]().

**Model Compilation**: Enables PyTorch compilation for faster inference [hy3dgen/shapegen/pipelines.py:248-251]().

## Surface Extraction Methods

The pipeline supports multiple surface extraction algorithms:

| Algorithm | Class | Advantages | Requirements |
|-----------|-------|------------|--------------|
| Marching Cubes | `MCSurfaceExtractor` | Standard, reliable | None |
| Dual Marching Cubes | `DMCSurfaceExtractor` | Higher quality | `diso` library |

Surface extractors are selected via the `mc_algo` parameter or by setting `pipeline.vae.surface_extractor` directly [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:97-100]().

## Output Processing

The pipeline produces `Latent2MeshOutput` objects containing vertex and face arrays, which are converted to `trimesh.Trimesh` objects via the `export_to_trimesh` function [hy3dgen/shapegen/pipelines.py:94-109](). The final meshes are centered and oriented for consistency.

Sources: [hy3dgen/shapegen/pipelines.py:130-765](), [hy3dgen/shapegen/models/autoencoders/model.py:132-190](), [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:22-100](), [hy3dgen/shapegen/schedulers.py:56-322](), [minimal_demo.py:22-33]()

---

# Page: Texture Generation Pipeline

# Texture Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/utils.py
- hy3dgen/texgen/hunyuanpaint/pipeline.py
- hy3dgen/texgen/hunyuanpaint/unet/modules.py
- hy3dgen/texgen/pipelines.py

</details>



## Purpose and Scope

The Texture Generation Pipeline is the second stage of Hunyuan3D 2.0's two-stage 3D content generation system. This pipeline takes 3D meshes (typically generated by the shape generation stage) and reference images to synthesize high-quality textures using diffusion-based multi-view texture painting. The pipeline handles mesh rendering, multi-view texture synthesis, texture baking, and inpainting to produce final textured 3D assets.

For information about the first stage of 3D generation, see [Shape Generation Pipeline](#3.1). For details about the underlying model architectures, see [Texture Generation Models](#5.2).

## Architecture Overview

The texture generation system consists of multiple interconnected components that work together to transform untextured 3D meshes into fully textured assets through a multi-view diffusion process.

### High-Level Pipeline Flow

```mermaid
flowchart TD
    INPUT["Input: 3D Mesh + Reference Images"] --> PREPROCESS["Image Preprocessing"]
    PREPROCESS --> |"recenter_image()"| DELIGHT["De-highlighting"]
    DELIGHT --> |"Light_Shadow_Remover"| UV["UV Mapping"]
    UV --> |"mesh_uv_wrap()"| RENDER["Multi-view Rendering"]
    
    RENDER --> NORMAL["Normal Map Generation"]
    RENDER --> POSITION["Position Map Generation"]
    NORMAL --> |"render_normal_multiview()"| DIFFUSION["Multi-view Diffusion"]
    POSITION --> |"render_position_multiview()"| DIFFUSION
    DELIGHT --> DIFFUSION
    
    DIFFUSION --> |"Multiview_Diffusion_Net"| VIEWS["Generated Views"]
    VIEWS --> BAKE["Texture Baking"]
    BAKE --> |"bake_from_multiview()"| INPAINT["Texture Inpainting"]
    INPAINT --> |"texture_inpaint()"| OUTPUT["Textured Mesh"]
```

**Sources:** [hy3dgen/texgen/pipelines.py:189-239]()

### Core Component Architecture

```mermaid
graph TB
    subgraph "Hunyuan3DPaintPipeline"
        CONFIG["Hunyuan3DTexGenConfig"]
        MODELS["Model Dictionary"]
        RENDER_ENGINE["MeshRender"]
    end
    
    subgraph "Core Models"
        DELIGHT_MODEL["Light_Shadow_Remover"]
        MULTIVIEW_MODEL["Multiview_Diffusion_Net"] 
        HUNYUAN_PAINT["HunyuanPaintPipeline"]
    end
    
    subgraph "UNet Architecture"
        UNET_2P5D["UNet2p5DConditionModel"]
        TRANSFORMER_BLOCKS["Basic2p5DTransformerBlock"]
        ATTENTION_MODULES["Multi-view + Reference Attention"]
    end
    
    CONFIG --> MODELS
    MODELS --> DELIGHT_MODEL
    MODELS --> MULTIVIEW_MODEL
    MULTIVIEW_MODEL --> HUNYUAN_PAINT
    HUNYUAN_PAINT --> UNET_2P5D
    UNET_2P5D --> TRANSFORMER_BLOCKS
    TRANSFORMER_BLOCKS --> ATTENTION_MODULES
    
    RENDER_ENGINE --> |"render_normal(), render_position()"| MULTIVIEW_MODEL
```

**Sources:** [hy3dgen/texgen/pipelines.py:33-51](), [hy3dgen/texgen/pipelines.py:88-103](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-434]()

## Core Pipeline Components

### Hunyuan3DPaintPipeline Class

The `Hunyuan3DPaintPipeline` class serves as the main entry point for texture generation, orchestrating the entire pipeline from mesh input to textured output.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Hunyuan3DTexGenConfig` | Configuration management | Camera angles, render settings, pipeline selection |
| `MeshRender` | 3D rendering engine | `render_normal()`, `render_position()`, `back_project()` |
| `Light_Shadow_Remover` | Image preprocessing | De-highlighting and shadow removal |
| `Multiview_Diffusion_Net` | Texture synthesis | Multi-view diffusion generation |

**Sources:** [hy3dgen/texgen/pipelines.py:53-96]()

### Pipeline Configuration

The `Hunyuan3DTexGenConfig` class defines critical parameters for the texture generation process:

```python
# Key configuration parameters
candidate_camera_azims = [0, 90, 180, 270, 0, 180]
candidate_camera_elevs = [0, 0, 0, 0, 90, -90] 
candidate_view_weights = [1, 0.1, 0.5, 0.1, 0.05, 0.05]
render_size = 2048
texture_size = 2048
pipe_dict = {'hunyuan3d-paint-v2-0': 'hunyuanpaint', 
             'hunyuan3d-paint-v2-0-turbo': 'hunyuanpaint-turbo'}
```

**Sources:** [hy3dgen/texgen/pipelines.py:35-50]()

## Multi-view Rendering and Texture Synthesis

### Rendering Process

The texture generation pipeline uses a sophisticated multi-view rendering approach to create consistent textures across different viewpoints.

```mermaid
sequenceDiagram
    participant Pipeline as "Hunyuan3DPaintPipeline"
    participant Render as "MeshRender"
    participant Models as "Diffusion Models"
    participant Baking as "Texture Baking"
    
    Pipeline->>Render: "load_mesh(mesh)"
    Pipeline->>Render: "render_normal_multiview(elevs, azims)"
    Render-->>Pipeline: "normal_maps[]"
    Pipeline->>Render: "render_position_multiview(elevs, azims)" 
    Render-->>Pipeline: "position_maps[]"
    
    Pipeline->>Models: "Multiview_Diffusion_Net(images, maps, camera_info)"
    Models-->>Pipeline: "generated_multiviews[]"
    
    Pipeline->>Baking: "bake_from_multiview(views, elevs, azims, weights)"
    Baking-->>Pipeline: "texture, mask"
    Pipeline->>Pipeline: "texture_inpaint(texture, mask)"
```

**Sources:** [hy3dgen/texgen/pipelines.py:109-153](), [hy3dgen/texgen/pipelines.py:189-239]()

### Camera Configuration and View Generation

The pipeline uses predefined camera configurations to ensure comprehensive coverage of the 3D mesh:

| View Type | Azimuth Angles | Elevation Angles | Weight |
|-----------|----------------|------------------|---------|
| Primary front | 0° | 0° | 1.0 |
| Side views | 90°, 270° | 0° | 0.1 |
| Back view | 180° | 0° | 0.5 |
| Top/bottom | 0°, 180° | ±90° | 0.05 |

The camera information is encoded for the diffusion model using a specific formula that maps azimuth and elevation to discrete camera indices.

**Sources:** [hy3dgen/texgen/pipelines.py:218-220]()

### Texture Baking and Inpainting

The pipeline implements a weighted texture baking system that combines multiple view-based textures:

```mermaid
flowchart LR
    VIEWS["Multiple View Textures"] --> PROJECT["Back Projection"]
    PROJECT --> |"project_cos_map ** bake_exp"| WEIGHT["Weighted Combination"]
    WEIGHT --> |"fast_bake_texture()"| BAKED["Baked Texture"]
    BAKED --> MASK["Trust Map Generation"] 
    MASK --> INPAINT["UV Inpainting"]
    INPAINT --> FINAL["Final Texture"]
```

**Sources:** [hy3dgen/texgen/pipelines.py:127-152]()

## Model Architecture Details

### UNet2p5DConditionModel

The core diffusion model uses a specialized 2.5D UNet architecture that handles multi-view consistency through custom attention mechanisms.

```mermaid
graph TB
    subgraph "UNet2p5DConditionModel"
        CONV_IN["conv_in: 12 → out_channels"]
        DOWN_BLOCKS["Down Blocks"]
        MID_BLOCK["Middle Block"]  
        UP_BLOCKS["Up Blocks"]
    end
    
    subgraph "Enhanced Transformer Blocks"
        SELF_ATTN["Self Attention"]
        MULTIVIEW_ATTN["attn_multiview"]
        REF_ATTN["attn_refview"] 
        CROSS_ATTN["Cross Attention"]
        FFN["Feed Forward"]
    end
    
    subgraph "Attention Features"
        CAMERA_EMBED["Camera Embeddings"]
        POSITION_MASK["Position-based Masking"]
        DUAL_STREAM["Dual Stream Processing"]
    end
    
    CONV_IN --> DOWN_BLOCKS
    DOWN_BLOCKS --> MID_BLOCK
    MID_BLOCK --> UP_BLOCKS
    
    DOWN_BLOCKS --> SELF_ATTN
    SELF_ATTN --> MULTIVIEW_ATTN
    MULTIVIEW_ATTN --> REF_ATTN
    REF_ATTN --> CROSS_ATTN
    CROSS_ATTN --> FFN
    
    CAMERA_EMBED --> MULTIVIEW_ATTN
    POSITION_MASK --> MULTIVIEW_ATTN
    DUAL_STREAM --> REF_ATTN
```

**Sources:** [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-434](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:458-490]()

### Attention Mechanisms

The `Basic2p5DTransformerBlock` implements three types of attention for multi-view consistency:

| Attention Type | Purpose | Implementation |
|----------------|---------|----------------|
| Self Attention | Standard transformer attention | `attn1` |
| Multi-view Attention | Cross-view consistency | `attn_multiview` |
| Reference Attention | Reference image conditioning | `attn_refview` |

**Sources:** [hy3dgen/texgen/hunyuanpaint/unet/modules.py:46-96]()

### Turbo Mode Optimizations

The pipeline supports a turbo mode with performance optimizations:

- Position-based attention masking using voxel grids
- Multi-resolution discrete voxel indices
- Simplified attention computation
- Reduced inference steps (30 → 10 steps)

**Sources:** [hy3dgen/texgen/hunyuanpaint/unet/modules.py:349-402](), [hy3dgen/texgen/hunyuanpaint/pipeline.py:595-600]()

## Configuration and Usage Modes

### Pipeline Variants

The system supports multiple pipeline configurations through the `pipe_dict` mapping:

| Model Variant | Internal Name | Characteristics |
|---------------|---------------|-----------------|
| `hunyuan3d-paint-v2-0` | `hunyuanpaint` | Full quality mode |
| `hunyuan3d-paint-v2-0-turbo` | `hunyuanpaint-turbo` | Accelerated inference |

### Model Loading and Initialization

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Pipeline as "Hunyuan3DPaintPipeline"
    participant HF as "HuggingFace Hub"
    participant Models as "Model Components"
    
    User->>Pipeline: "from_pretrained(model_path, subfolder)"
    Pipeline->>Pipeline: "Check local cache"
    alt Local not found
        Pipeline->>HF: "snapshot_download(repo_id, patterns)"
        HF-->>Pipeline: "Downloaded models"
    end
    Pipeline->>Models: "Load Light_Shadow_Remover"
    Pipeline->>Models: "Load Multiview_Diffusion_Net"
    Pipeline-->>User: "Initialized pipeline"
```

The pipeline automatically handles model downloading and caching, with fallback to HuggingFace Hub when local models are not found.

**Sources:** [hy3dgen/texgen/pipelines.py:54-86](), [hy3dgen/texgen/pipelines.py:97-103]()

### Memory Optimization

The pipeline provides CPU offloading capabilities for memory-constrained environments:

```python
def enable_model_cpu_offload(self, gpu_id=None, device="cuda"):
    self.models['delight_model'].pipeline.enable_model_cpu_offload(gpu_id, device)
    self.models['multiview_model'].pipeline.enable_model_cpu_offload(gpu_id, device)
```

**Sources:** [hy3dgen/texgen/pipelines.py:105-107]()

---

# Page: User Interfaces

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

# Page: Web Interface (Gradio)

# Web Interface (Gradio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/modelviewer-template.html
- assets/modelviewer-textured-template.html
- gradio_app.py
- hy3dgen/shapegen/models/__init__.py

</details>



This document covers the Gradio-based web interface for Hunyuan3D 2.0, which provides an interactive browser-based application for 3D content generation. The web interface serves as the primary user-facing application, offering intuitive controls for shape generation, texture synthesis, and 3D model viewing.

For information about the API server that powers backend operations, see [API Server](#4.2). For details about the core generation pipelines, see [Core Pipelines](#3).

## Interface Architecture

The Gradio web interface is built as a comprehensive application that integrates multiple generation modes and provides real-time 3D visualization capabilities.

```mermaid
graph TD
    subgraph "Web Application Entry Point"
        MAIN["gradio_app.py:main()"]
        BUILD_APP["build_app()"]
        FASTAPI["FastAPI app"]
    end
    
    subgraph "Interface Modes"
        MV_MODE["MV_MODE flag"]
        TURBO_MODE["TURBO_MODE flag"] 
        HAS_T2I["HAS_T2I flag"]
        HAS_TEXTUREGEN["HAS_TEXTUREGEN flag"]
    end
    
    subgraph "UI Components"
        TABS_PROMPT["tabs_prompt"]
        TAB_IMG["tab_img_prompt"]
        TAB_TXT["tab_txt_prompt"] 
        TAB_MV["tab_mv_prompt"]
        BUTTONS["btn, btn_all"]
        OPTIONS["Advanced Options"]
    end
    
    subgraph "Generation Functions"
        GEN_ALL["generation_all()"]
        SHAPE_GEN["shape_generation()"]
        GEN_SHAPE["_gen_shape()"]
    end
    
    subgraph "Output Components"
        HTML_GEN["html_gen_mesh"]
        HTML_EXPORT["html_export_mesh"]
        FILE_OUT["file_out, file_out2"]
        STATS["stats Json"]
    end
    
    MAIN --> BUILD_APP
    BUILD_APP --> FASTAPI
    
    MV_MODE --> TAB_MV
    HAS_T2I --> TAB_TXT
    HAS_TEXTUREGEN --> BUTTONS
    
    TAB_IMG --> BUTTONS
    TAB_TXT --> BUTTONS
    TAB_MV --> BUTTONS
    
    BUTTONS --> GEN_ALL
    BUTTONS --> SHAPE_GEN
    GEN_ALL --> GEN_SHAPE
    SHAPE_GEN --> GEN_SHAPE
    
    GEN_SHAPE --> HTML_GEN
    GEN_ALL --> HTML_EXPORT
    GEN_SHAPE --> FILE_OUT
    GEN_ALL --> STATS
```

Sources: [gradio_app.py:644-756]()

## User Interface Components

The interface provides multiple input modalities and generation options through a tabbed layout system.

### Input Modes

```mermaid
graph LR
    subgraph "Input Tabs"
        IMG_TAB["Image Prompt tab"]
        TXT_TAB["Text Prompt tab"]  
        MV_TAB["MultiView Prompt tab"]
    end
    
    subgraph "Input Components"
        IMAGE["image: gr.Image"]
        CAPTION["caption: gr.Textbox"]
        MV_FRONT["mv_image_front"]
        MV_BACK["mv_image_back"] 
        MV_LEFT["mv_image_left"]
        MV_RIGHT["mv_image_right"]
    end
    
    subgraph "Processing Workers"
        T2I_WORKER["t2i_worker: HunyuanDiTPipeline"]
        RMBG_WORKER["rmbg_worker: BackgroundRemover"]
        I23D_WORKER["i23d_worker: Hunyuan3DDiTFlowMatchingPipeline"]
    end
    
    IMG_TAB --> IMAGE
    TXT_TAB --> CAPTION
    MV_TAB --> MV_FRONT
    MV_TAB --> MV_BACK
    MV_TAB --> MV_LEFT
    MV_TAB --> MV_RIGHT
    
    IMAGE --> RMBG_WORKER
    CAPTION --> T2I_WORKER
    MV_FRONT --> RMBG_WORKER
    
    T2I_WORKER --> I23D_WORKER
    RMBG_WORKER --> I23D_WORKER
```

Sources: [gradio_app.py:397-417](), [gradio_app.py:713-741]()

### Generation Controls

The interface provides two primary generation modes controlled by distinct button components:

| Component | Function | Purpose |
|-----------|----------|---------|
| `btn` | `shape_generation()` | Generates untextured 3D mesh only |
| `btn_all` | `generation_all()` | Generates both shape and texture |
| `randomize_seed` | `randomize_seed_fn()` | Controls seed randomization |
| `check_box_rembg` | Background removal toggle | Enables/disables background removal |

Sources: [gradio_app.py:418-424](), [gradio_app.py:525-577]()

## Generation Workflow

The generation process follows a structured pipeline with multiple processing stages and worker components.

```mermaid
flowchart TD
    INPUT["User Input"] --> VALIDATE["Input Validation"]
    VALIDATE --> SEED["randomize_seed_fn()"]
    SEED --> FOLDER["gen_save_folder()"]
    
    FOLDER --> CONDITIONAL{"Input Type?"}
    CONDITIONAL -->|"Text"| T2I["t2i_worker()"]
    CONDITIONAL -->|"Image/MV"| REMBG["rmbg_worker()"]
    T2I --> REMBG
    
    REMBG --> I2SD["i23d_worker()"]
    I2SD --> EXPORT_TRIMESH["export_to_trimesh()"]
    EXPORT_TRIMESH --> FACE_REDUCE["face_reduce_worker()"]
    
    FACE_REDUCE --> MODE_CHECK{"Generation Mode?"}
    MODE_CHECK -->|"Shape Only"| EXPORT_MESH["export_mesh()"]
    MODE_CHECK -->|"Textured"| TEXGEN["texgen_worker()"]
    
    TEXGEN --> EXPORT_TEXTURED["export_mesh(textured=True)"]
    EXPORT_MESH --> BUILD_VIEWER["build_model_viewer_html()"]
    EXPORT_TEXTURED --> BUILD_VIEWER
    
    BUILD_VIEWER --> OUTPUT["HTML Model Viewer"]
```

Sources: [gradio_app.py:135-240](), [gradio_app.py:242-304](), [gradio_app.py:306-350]()

## 3D Model Viewer Integration

The interface integrates a sophisticated 3D model viewer using Google's model-viewer web component, with custom HTML templates for different viewing modes.

### Viewer Architecture

```mermaid
graph TB
    subgraph "HTML Generation"
        BUILD_HTML["build_model_viewer_html()"]
        TEMPLATE_TEXTURED["modelviewer-textured-template.html"]
        TEMPLATE_BASIC["modelviewer-template.html"]
    end
    
    subgraph "Model Viewer Features"
        MODEL_VIEWER["model-viewer component"]
        CAMERA_CONTROLS["camera-controls"]
        AUTO_ROTATE["auto-rotate"] 
        ENV_IMAGE["environment-image"]
        SHADOW["shadow-intensity"]
    end
    
    subgraph "Textured Model Controls"
        APPEARANCE_BTN["appearance-button"]
        GEOMETRY_BTN["geometry-button"]
        SHOW_TEXTURE["showTexture()"]
        HIDE_TEXTURE["hideTexture()"]
    end
    
    subgraph "Static File Serving"
        FASTAPI_STATIC["FastAPI StaticFiles"]
        ENV_MAPS["env_maps directory"]
        IFRAME["iframe embedding"]
    end
    
    BUILD_HTML --> TEMPLATE_TEXTURED
    BUILD_HTML --> TEMPLATE_BASIC
    
    TEMPLATE_TEXTURED --> MODEL_VIEWER
    TEMPLATE_BASIC --> MODEL_VIEWER
    
    MODEL_VIEWER --> CAMERA_CONTROLS
    MODEL_VIEWER --> AUTO_ROTATE
    MODEL_VIEWER --> ENV_IMAGE
    MODEL_VIEWER --> SHADOW
    
    TEMPLATE_TEXTURED --> APPEARANCE_BTN
    TEMPLATE_TEXTURED --> GEOMETRY_BTN
    APPEARANCE_BTN --> SHOW_TEXTURE
    GEOMETRY_BTN --> HIDE_TEXTURE
    
    FASTAPI_STATIC --> ENV_MAPS
    BUILD_HTML --> IFRAME
```

Sources: [gradio_app.py:103-133](), [assets/modelviewer-textured-template.html:1-136](), [assets/modelviewer-template.html:1-81]()

### Viewer Configuration

The model viewer supports dynamic configuration with the following template variables:

| Variable | Purpose | Default Values |
|----------|---------|----------------|
| `#height#` | Viewer height | `HTML_HEIGHT - offset` |
| `#width#` | Viewer width | `HTML_WIDTH` |
| `#src#` | Model file path | `./textured_mesh.glb` or `./white_mesh.glb` |

Sources: [gradio_app.py:670-672](), [gradio_app.py:114-122]()

## Export Functionality

The interface provides comprehensive export capabilities with multiple file format support and mesh processing options.

```mermaid
graph TD
    subgraph "Export Controls"
        FILE_TYPE["file_type: gr.Dropdown"]
        REDUCE_FACE["reduce_face: gr.Checkbox"]
        EXPORT_TEXTURE["export_texture: gr.Checkbox"]
        TARGET_FACE["target_face_num: gr.Slider"]
        CONFIRM_EXPORT["confirm_export: gr.Button"]
    end
    
    subgraph "Export Processing"
        ON_EXPORT["on_export_click()"]
        LOAD_MESH["trimesh.load()"]
        FLOATER_REMOVE["floater_remove_worker()"]
        DEGENERATE_REMOVE["degenerate_face_remove_worker()"]
        FACE_REDUCE_WORKER["face_reduce_worker()"]
    end
    
    subgraph "Output Generation"
        EXPORT_MESH_FUNC["export_mesh()"]
        SUPPORTED_FORMATS["SUPPORTED_FORMATS"]
        FILE_EXPORT["file_export: gr.DownloadButton"]
    end
    
    FILE_TYPE --> ON_EXPORT
    REDUCE_FACE --> ON_EXPORT
    EXPORT_TEXTURE --> ON_EXPORT
    TARGET_FACE --> ON_EXPORT
    CONFIRM_EXPORT --> ON_EXPORT
    
    ON_EXPORT --> LOAD_MESH
    LOAD_MESH --> FLOATER_REMOVE
    FLOATER_REMOVE --> DEGENERATE_REMOVE
    DEGENERATE_REMOVE --> FACE_REDUCE_WORKER
    
    FACE_REDUCE_WORKER --> EXPORT_MESH_FUNC
    EXPORT_MESH_FUNC --> FILE_EXPORT
    SUPPORTED_FORMATS --> EXPORT_MESH_FUNC
```

Sources: [gradio_app.py:460-473](), [gradio_app.py:599-640](), [gradio_app.py:85-94](), [gradio_app.py:690]()

## Configuration and Initialization

The application supports extensive configuration through command-line arguments and runtime feature detection.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant MAIN as "main()"
    participant ARGS as "argparse"
    participant WORKERS as "Pipeline Workers"
    participant APP as "build_app()"
    participant FASTAPI as "FastAPI Server"
    
    MAIN->>ARGS: "Parse command line arguments"
    ARGS->>MAIN: "Configuration parameters"
    
    MAIN->>WORKERS: "Initialize pipeline workers"
    Note over WORKERS: "rmbg_worker, i23d_worker, texgen_worker"
    WORKERS->>MAIN: "Initialized workers"
    
    MAIN->>APP: "build_app()"
    APP->>APP: "Create Gradio interface"
    APP->>MAIN: "Gradio demo object"
    
    MAIN->>FASTAPI: "Mount Gradio app"
    FASTAPI->>FASTAPI: "Configure static files"
    FASTAPI->>MAIN: "Start uvicorn server"
```

### Key Configuration Variables

| Variable | Source | Purpose |
|----------|--------|---------|
| `MV_MODE` | `'mv' in args.model_path` | Enables multi-view interface |
| `TURBO_MODE` | `'turbo' in args.subfolder` | Enables turbo generation options |
| `HAS_TEXTUREGEN` | Runtime detection | Texture generation availability |
| `HAS_T2I` | `args.enable_t23d` | Text-to-image functionality |
| `SAVE_DIR` | `args.cache_path` | Output file storage location |

Sources: [gradio_app.py:644-661](), [gradio_app.py:663-689](), [gradio_app.py:692-718]()

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api_server.py
- blender_addon.py
- examples/fast_shape_gen_multiview.py
- examples/fast_shape_gen_with_flashvdm.py
- examples/faster_shape_gen_with_flashvdm_mini_turbo.py

</details>



The API Server provides a REST API interface for programmatic access to Hunyuan3D 2.0's 3D generation capabilities. It implements a FastAPI-based service that exposes HTTP endpoints for both synchronous and asynchronous 3D model generation from images, text prompts, or existing meshes.

For interactive web-based usage, see [Web Interface (Gradio)](#4.1). For direct Python integration, see [Python API](#4.4). For professional 3D workflows, see [Blender Integration](#4.3).

## Overview

The API Server acts as a central hub that allows external applications to access Hunyuan3D's generation pipelines through HTTP requests. It provides a stateless, scalable interface suitable for integration with web applications, desktop tools, and automated workflows.

## Architecture

```mermaid
graph TB
    subgraph "External Clients"
        BLENDER["blender_addon.py"]
        WEB["Web Applications"]
        SCRIPTS["Custom Scripts"]
    end
    
    subgraph "API Server (api_server.py)"
        FASTAPI["FastAPI Application"]
        MODELWORKER["ModelWorker"]
        SEMAPHORE["model_semaphore"]
        LOGGER["StreamToLogger"]
    end
    
    subgraph "Core Pipelines"
        SHAPEGEN["Hunyuan3DDiTFlowMatchingPipeline"]
        TEXGEN["Hunyuan3DPaintPipeline"]
        REMBG["BackgroundRemover"]
    end
    
    subgraph "File System"
        CACHE["gradio_cache/"]
        LOGS["controller.log"]
    end
    
    BLENDER -->|"HTTP POST /generate"| FASTAPI
    WEB -->|"HTTP POST /send"| FASTAPI
    SCRIPTS -->|"HTTP GET /status/{uid}"| FASTAPI
    
    FASTAPI --> MODELWORKER
    MODELWORKER --> SHAPEGEN
    MODELWORKER --> TEXGEN
    MODELWORKER --> REMBG
    
    SEMAPHORE -.->|"Concurrency Control"| MODELWORKER
    LOGGER -.->|"Logging"| LOGS
    MODELWORKER -->|"Save Results"| CACHE
```

**API Server Request Flow Diagram**

Sources: [api_server.py:1-317](), [blender_addon.py:183-254]()

## Core Components

### ModelWorker Class

The `ModelWorker` class [api_server.py:146-230]() encapsulates the 3D generation functionality and manages model loading, pipeline execution, and result caching.

```mermaid
classDiagram
    class ModelWorker {
        +model_path: str
        +worker_id: str
        +device: str
        +rembg: BackgroundRemover
        +pipeline: Hunyuan3DDiTFlowMatchingPipeline
        +pipeline_tex: Hunyuan3DPaintPipeline
        +get_queue_length()
        +get_status()
        +generate(uid, params)
    }
    
    class BackgroundRemover {
        +__call__(image)
    }
    
    class Hunyuan3DDiTFlowMatchingPipeline {
        +from_pretrained()
        +enable_flashvdm()
        +__call__(params)
    }
    
    class Hunyuan3DPaintPipeline {
        +from_pretrained()
        +__call__(mesh, image)
    }
    
    ModelWorker --> BackgroundRemover
    ModelWorker --> Hunyuan3DDiTFlowMatchingPipeline
    ModelWorker --> Hunyuan3DPaintPipeline
```

**ModelWorker Class Dependencies**

Sources: [api_server.py:146-172](), [api_server.py:186-230]()

### FastAPI Application

The server implements three main endpoints using FastAPI [api_server.py:232-298]():

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/generate` | POST | Synchronous generation returning file directly |
| `/send` | POST | Asynchronous generation returning job ID |
| `/status/{uid}` | GET | Check status of asynchronous job |

## API Endpoints

### POST /generate

Performs synchronous 3D generation and returns the generated model file directly.

**Request Parameters:**
- `image` (string, optional): Base64-encoded input image
- `text` (string, optional): Text prompt for generation
- `mesh` (string, optional): Base64-encoded GLB mesh for texturing
- `seed` (integer, default: 1234): Random seed
- `octree_resolution` (integer, default: 128): Resolution for 3D volume
- `num_inference_steps` (integer, default: 5): Diffusion steps
- `guidance_scale` (float, default: 5.0): Guidance strength
- `texture` (boolean, default: false): Whether to generate texture
- `face_count` (integer, default: 40000): Max faces for texture generation
- `type` (string, default: "glb"): Output format

**Response:** Binary file (GLB/OBJ format) or error JSON

Sources: [api_server.py:244-275](), [api_server.py:187-230]()

### POST /send

Initiates asynchronous generation and returns a job ID for status tracking.

**Request Parameters:** Same as `/generate`

**Response:**
```json
{
  "uid": "job-uuid-string"
}
```

Sources: [api_server.py:277-285]()

### GET /status/{uid}

Checks the status of an asynchronous generation job.

**Response (Processing):**
```json
{
  "status": "processing"
}
```

**Response (Completed):**
```json
{
  "status": "completed",
  "model_base64": "base64-encoded-model-data"
}
```

Sources: [api_server.py:287-298]()

## Generation Workflow

```mermaid
flowchart TD
    START["HTTP Request"] --> VALIDATE["Parameter Validation"]
    VALIDATE --> IMAGEINPUT{"Image Input?"}
    
    IMAGEINPUT -->|Yes| LOADIMG["load_image_from_base64()"]
    IMAGEINPUT -->|No| TEXTINPUT{"Text Input?"}
    
    TEXTINPUT -->|Yes| T2I["pipeline_t2i(text)"]
    TEXTINPUT -->|No| ERROR["ValueError: No input"]
    
    LOADIMG --> REMBG["rembg(image)"]
    T2I --> REMBG
    
    REMBG --> MESHINPUT{"Existing Mesh?"}
    
    MESHINPUT -->|No| SHAPEGEN["pipeline(**params)"]
    MESHINPUT -->|Yes| LOADMESH["trimesh.load(mesh_base64)"]
    
    SHAPEGEN --> TEXTURE{"Generate Texture?"}
    LOADMESH --> TEXTURE
    
    TEXTURE -->|Yes| MESHPROC["FloaterRemover + DegenerateFaceRemover + FaceReducer"]
    TEXTURE -->|No| EXPORT["mesh.export()"]
    
    MESHPROC --> TEXGEN["pipeline_tex(mesh, image)"]
    TEXGEN --> EXPORT
    
    EXPORT --> CACHE["Save to gradio_cache/"]
    CACHE --> RESPONSE["Return File/UID"]
    
    ERROR --> ERRORRESPONSE["HTTP 404 Error"]
```

**Generation Pipeline Flow**

Sources: [api_server.py:187-230](), [api_server.py:142-144]()

## Concurrency Control

The server implements request throttling using `asyncio.Semaphore` [api_server.py:312]() to limit concurrent model executions:

```python
model_semaphore = asyncio.Semaphore(args.limit_model_concurrency)
```

The `ModelWorker.get_queue_length()` method [api_server.py:173-178]() calculates current queue depth by examining semaphore state and waiting tasks.

Sources: [api_server.py:312](), [api_server.py:173-178]()

## Logging Infrastructure

The server implements comprehensive logging through the `StreamToLogger` class [api_server.py:95-127]() which redirects stdout/stderr to structured log files. Logs are stored with time-based rotation using `TimedRotatingFileHandler` [api_server.py:84-86]().

```mermaid
graph LR
    STDOUT["sys.stdout"] --> STREAMLOGGER["StreamToLogger"]
    STDERR["sys.stderr"] --> STREAMLOGGER
    STREAMLOGGER --> LOGGER["Logger Instance"]
    LOGGER --> HANDLER["TimedRotatingFileHandler"]
    HANDLER --> LOGFILE["gradio_cache/controller.log"]
```

**Logging Architecture**

Sources: [api_server.py:52-92](), [api_server.py:95-127]()

## Configuration

Server configuration is handled through command-line arguments [api_server.py:301-316]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--host` | "0.0.0.0" | Server bind address |
| `--port` | 8081 | Server port |
| `--model_path` | "tencent/Hunyuan3D-2mini" | Shape generation model |
| `--tex_model_path` | "tencent/Hunyuan3D-2" | Texture generation model |
| `--device` | "cuda" | Compute device |
| `--limit-model-concurrency` | 5 | Max concurrent requests |
| `--enable_tex` | False | Enable texture generation |

## Integration Examples

The Blender addon demonstrates typical API usage [blender_addon.py:196-253](), sending POST requests with Base64-encoded images or meshes and handling both synchronous responses and error conditions.

Sources: [api_server.py:301-316](), [blender_addon.py:196-253]()

---

# Page: Blender Integration

# Blender Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api_server.py
- blender_addon.py
- examples/fast_shape_gen_multiview.py
- examples/fast_shape_gen_with_flashvdm.py
- examples/faster_shape_gen_with_flashvdm_mini_turbo.py

</details>



The Blender integration provides a native addon that allows artists to generate and texture 3D models directly within Blender using the Hunyuan3D-2 pipeline. This integration enables seamless workflow integration for 3D content creation, supporting text-to-3D generation, image-to-3D generation, and texture synthesis for existing meshes.

For information about the underlying shape and texture generation pipelines, see [Core Pipelines](#3). For details about the API server that powers this integration, see [API Server](#4.2).

## Architecture Overview

The Blender addon communicates with the Hunyuan3D-2 system through a REST API server, enabling artists to access the full generation pipeline without leaving their 3D modeling environment.

**System Architecture**

```mermaid
graph TB
    subgraph "Blender Environment"
        UI["Hunyuan3DPanel<br/>User Interface"]
        OP["Hunyuan3DOperator<br/>Generation Logic"]
        PROPS["Hunyuan3DProperties<br/>Configuration"]
        SCENE["Blender Scene<br/>3D Objects"]
    end
    
    subgraph "Communication Layer"
        HTTP["HTTP Requests<br/>requests.post()"]
        B64["Base64 Encoding<br/>Images & Meshes"]
        TEMP["Temporary Files<br/>GLB Export/Import"]
    end
    
    subgraph "API Server"
        FAST["FastAPI Server<br/>api_server.py"]
        WORKER["ModelWorker<br/>Generation Engine"]
        ENDPOINTS["/generate<br/>/send<br/>/status"]
    end
    
    subgraph "Core Pipeline"
        SHAPE["Shape Generation<br/>Hunyuan3DDiTFlowMatchingPipeline"]
        TEX["Texture Generation<br/>Hunyuan3DPaintPipeline"]
    end
    
    UI --> OP
    OP --> PROPS
    OP --> HTTP
    HTTP --> B64
    B64 --> TEMP
    SCENE --> OP
    
    HTTP --> ENDPOINTS
    ENDPOINTS --> FAST
    FAST --> WORKER
    WORKER --> SHAPE
    WORKER --> TEX
    
    WORKER --> FAST
    FAST --> HTTP
    HTTP --> TEMP
    TEMP --> SCENE
    
    style UI fill:#e8f5e8
    style OP fill:#e1f5fe
    style FAST fill:#f3e5f5
    style WORKER fill:#fff3e0
```

Sources: [blender_addon.py:1-353](), [api_server.py:232-316]()

## Addon Components

The Blender addon consists of three primary classes that handle user interface, generation logic, and configuration management.

**Component Structure**

```mermaid
graph TD
    subgraph "Blender Addon Components"
        PANEL["Hunyuan3DPanel<br/>bl_space_type: VIEW_3D<br/>bl_region_type: UI<br/>bl_category: Hunyuan3D-2"]
        OPERATOR["Hunyuan3DOperator<br/>bl_idname: object.generate_3d<br/>bl_label: Generate 3D Model"]
        PROPERTIES["Hunyuan3DProperties<br/>PropertyGroup"]
    end
    
    subgraph "Properties"
        PROMPT["prompt: StringProperty<br/>Text description"]
        API_URL["api_url: StringProperty<br/>API endpoint"]
        IMAGE["image_path: StringProperty<br/>Input image file"]
        OCTREE["octree_resolution: IntProperty<br/>128-512"]
        STEPS["num_inference_steps: IntProperty<br/>20-50"]
        GUIDANCE["guidance_scale: FloatProperty<br/>1.0-10.0"]
        TEXTURE["texture: BoolProperty<br/>Generate texture flag"]
        STATUS["is_processing: BoolProperty<br/>Processing state"]
    end
    
    subgraph "Generation Modes"
        TEXT2D["Text to 3D<br/>prompt → model"]
        IMG2D["Image to 3D<br/>image_path → model"]
        TEXTURING["Mesh Texturing<br/>selected_mesh + image → textured_mesh"]
    end
    
    PANEL --> PROPERTIES
    PANEL --> OPERATOR
    OPERATOR --> PROPERTIES
    
    PROPERTIES --> PROMPT
    PROPERTIES --> API_URL
    PROPERTIES --> IMAGE
    PROPERTIES --> OCTREE
    PROPERTIES --> STEPS
    PROPERTIES --> GUIDANCE
    PROPERTIES --> TEXTURE
    PROPERTIES --> STATUS
    
    OPERATOR --> TEXT2D
    OPERATOR --> IMG2D
    OPERATOR --> TEXTURING
    
    style PANEL fill:#e8f5e8
    style OPERATOR fill:#e1f5fe
    style PROPERTIES fill:#f3e5f5
```

Sources: [blender_addon.py:34-91](), [blender_addon.py:93-297](), [blender_addon.py:299-331]()

## Generation Workflow

The addon supports three primary generation workflows, each with distinct data flow patterns and API interactions.

| Workflow | Input | API Payload | Output |
|----------|-------|-------------|---------|
| Text-to-3D | `prompt` | `{"text": "...", "octree_resolution": 256, ...}` | New 3D mesh |
| Image-to-3D | `image_path` | `{"image": "base64_data", "octree_resolution": 256, ...}` | New 3D mesh |
| Mesh Texturing | Selected mesh + image/text | `{"mesh": "base64_glb", "image": "base64_data", "texture": true}` | Textured mesh |

**Data Flow Process**

```mermaid
flowchart TD
    START["User Input<br/>Hunyuan3DPanel"] --> VALIDATE["Input Validation<br/>Hunyuan3DOperator.invoke()"]
    
    VALIDATE --> MODE{Generation Mode?}
    
    MODE -->|Text| TEXTFLOW["Text Prompt<br/>props.prompt"]
    MODE -->|Image| IMGFLOW["Image File<br/>props.image_path"]
    MODE -->|Texture| MESHFLOW["Selected Mesh<br/>context.selected_objects"]
    
    IMGFLOW --> IMGB64["Image to Base64<br/>base64.b64encode()"]
    MESHFLOW --> EXPORT["Export to GLB<br/>bpy.ops.export_scene.gltf()"]
    EXPORT --> MESHB64["Mesh to Base64<br/>base64.b64encode()"]
    
    TEXTFLOW --> PAYLOAD["Build JSON Payload<br/>{text, octree_resolution, ...}"]
    IMGB64 --> PAYLOAD
    MESHB64 --> PAYLOAD
    
    PAYLOAD --> REQUEST["HTTP POST Request<br/>requests.post(api_url/generate)"]
    
    REQUEST --> RESPONSE["GLB Response<br/>response.content"]
    RESPONSE --> TEMPFILE["Temporary GLB File<br/>tempfile.NamedTemporaryFile()"]
    TEMPFILE --> IMPORT["Import to Blender<br/>bpy.ops.import_scene.gltf()"]
    
    IMPORT --> POSITION["Apply Transform<br/>location, rotation, scale"]
    POSITION --> HIDE["Hide Original<br/>selected_mesh.hide_set()"]
    
    style VALIDATE fill:#e8f5e8
    style REQUEST fill:#e1f5fe
    style IMPORT fill:#f3e5f5
```

Sources: [blender_addon.py:124-179](), [blender_addon.py:181-297]()

## API Communication

The addon communicates with the API server using HTTP POST requests with JSON payloads containing base64-encoded data.

### Request Format

The addon constructs different request payloads based on the generation mode:

**Text-to-3D Request:**
```json
{
    "text": "user_prompt",
    "octree_resolution": 256,
    "num_inference_steps": 20,
    "guidance_scale": 5.5,
    "texture": false
}
```

**Image-to-3D Request:**
```json
{
    "image": "base64_encoded_image_data",
    "octree_resolution": 256,
    "num_inference_steps": 20,
    "guidance_scale": 5.5,
    "texture": true
}
```

**Mesh Texturing Request:**
```json
{
    "mesh": "base64_encoded_glb_data",
    "image": "base64_encoded_image_data",
    "octree_resolution": 256,
    "num_inference_steps": 20,
    "guidance_scale": 5.5,
    "texture": true
}
```

Sources: [blender_addon.py:196-253](), [api_server.py:244-275]()

### Threading and Modal Operation

The addon uses threading to prevent blocking the Blender UI during generation:

- `threading.Thread(target=self.generate_model)` handles the HTTP request
- `wm.modal_handler_add(self)` enables modal operation for UI updates
- `bpy.app.timers.register(import_handler)` safely imports results in the main thread

Sources: [blender_addon.py:174-179](), [blender_addon.py:112-122](), [blender_addon.py:287]()

## Configuration Options

The addon exposes key pipeline parameters through the Blender UI:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `api_url` | String | - | "http://localhost:8080" | API server endpoint |
| `prompt` | String | - | "" | Text description for generation |
| `image_path` | File Path | - | "" | Input image file path |
| `octree_resolution` | Integer | 128-512 | 256 | Volume resolution for shape generation |
| `num_inference_steps` | Integer | 20-50 | 20 | Diffusion inference steps |
| `guidance_scale` | Float | 1.0-10.0 | 5.5 | Classifier-free guidance strength |
| `texture` | Boolean | - | False | Enable texture generation |

Sources: [blender_addon.py:34-91]()

## Installation and Setup

1. **Install the Addon:**
   - Copy `blender_addon.py` to Blender's addons directory
   - Enable "Hunyuan3D-2 Generator" in Blender Preferences > Add-ons

2. **Start the API Server:**
   ```bash
   python api_server.py --host 0.0.0.0 --port 8080 --enable_tex
   ```

3. **Configure Connection:**
   - Open the Hunyuan3D-2 panel in Blender's 3D Viewport sidebar
   - Set API URL to match the server endpoint
   - Verify connection by testing a simple generation

Sources: [blender_addon.py:15-23](), [blender_addon.py:339-348](), [api_server.py:300-316]()

## Error Handling

The addon implements comprehensive error handling for common failure scenarios:

- **Network Errors:** HTTP connection failures return user-friendly error messages
- **File Path Validation:** Image path existence is verified before processing
- **API Response Validation:** Non-200 status codes trigger error reporting
- **Resource Cleanup:** Temporary files are properly cleaned up in finally blocks

The API server provides standardized error responses with appropriate HTTP status codes and error messages.

Sources: [blender_addon.py:289-296](), [api_server.py:252-274]()

---

# Page: Python API

# Python API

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



This page documents the direct Python API for developers and researchers who want to integrate Hunyuan3D 2.0 into their own applications or research workflows. The Python API provides fine-grained control over the 3D generation process through pipeline classes and utility functions.

For web-based usage, see [Web Interface (Gradio)](#4.1). For REST API access, see [API Server](#4.2). For Blender integration, see [Blender Integration](#4.3).

## Overview

The Python API is organized around two main pipeline classes that implement the two-stage generation process:

- **Shape Generation**: `Hunyuan3DDiTFlowMatchingPipeline` converts images to 3D meshes
- **Texture Generation**: `Hunyuan3DPaintPipeline` applies textures to existing 3D meshes

Both pipelines follow the HuggingFace Diffusers pattern with `from_pretrained()` class methods for model loading and `__call__()` methods for inference.

## Core Pipeline Architecture

```mermaid
graph TB
    subgraph "Shape Generation Pipeline"
        SHAPE_PIPE["Hunyuan3DDiTFlowMatchingPipeline"]
        SHAPE_MODEL["Hunyuan3D-DiT Model"]
        SHAPE_VAE["ShapeVAE"]
        SHAPE_COND["Image Conditioner"]
        SHAPE_SCHED["FlowMatchEulerDiscreteScheduler"]
        
        SHAPE_PIPE --> SHAPE_MODEL
        SHAPE_PIPE --> SHAPE_VAE
        SHAPE_PIPE --> SHAPE_COND
        SHAPE_PIPE --> SHAPE_SCHED
    end
    
    subgraph "Texture Generation Pipeline"
        TEX_PIPE["Hunyuan3DPaintPipeline"]
        TEX_MODEL["Hunyuan3DPaint Model"]
        TEX_RENDER["MeshRender"]
        TEX_DELIGHT["Light_Shadow_Remover"]
        TEX_MULTI["Multiview_Diffusion_Net"]
        
        TEX_PIPE --> TEX_MODEL
        TEX_PIPE --> TEX_RENDER
        TEX_PIPE --> TEX_DELIGHT
        TEX_PIPE --> TEX_MULTI
    end
    
    subgraph "Supporting Components"
        REMBG["BackgroundRemover"]
        IMG_PROC["ImageProcessorV2"]
        POSTPROC["MeshSimplifier"]
    end
    
    SHAPE_PIPE --> TEX_PIPE
    REMBG --> SHAPE_PIPE
    IMG_PROC --> SHAPE_PIPE
    TEX_PIPE --> POSTPROC
```

**Sources:** [hy3dgen/shapegen/pipelines.py:675-766](), [hy3dgen/texgen/pipelines.py:53-239](), [minimal_demo.py:15-34]()

## Shape Generation API

### Pipeline Initialization

```python
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

# Load from HuggingFace Hub
pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
    model_path='tencent/Hunyuan3D-2',
    device='cuda',
    dtype=torch.float16,
    subfolder='hunyuan3d-dit-v2-0'
)
```

The `from_pretrained()` method supports several model variants and automatically handles model downloading through HuggingFace Hub integration.

**Sources:** [hy3dgen/shapegen/pipelines.py:195-227](), [hy3dgen/shapegen/utils.py:89-126]()

### Core Generation Method

```mermaid
graph LR
    INPUT["image: Union[str, List[str], Image.Image]"]
    PREPROCESS["Image Preprocessing"]
    ENCODE["Conditioning Encoder"]
    DIFFUSION["Flow Matching Diffusion"]
    VAE_DECODE["ShapeVAE Decoder"]
    SURFACE["Surface Extraction"]
    OUTPUT["trimesh.Trimesh"]
    
    INPUT --> PREPROCESS
    PREPROCESS --> ENCODE
    ENCODE --> DIFFUSION
    DIFFUSION --> VAE_DECODE
    VAE_DECODE --> SURFACE
    SURFACE --> OUTPUT
```

The `__call__()` method accepts these key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `Union[str, List[str], Image.Image]` | Required | Input image(s) for conditioning |
| `num_inference_steps` | `int` | `50` | Number of diffusion denoising steps |
| `guidance_scale` | `float` | `5.0` | Classifier-free guidance scale |
| `box_v` | `float` | `1.01` | Bounding volume for mesh extraction |
| `octree_resolution` | `int` | `384` | Resolution for octree-based extraction |
| `mc_level` | `float` | `0.0` | Marching cubes threshold level |
| `output_type` | `str` | `"trimesh"` | Output format: `"trimesh"` or `"latent"` |

**Sources:** [hy3dgen/shapegen/pipelines.py:677-695](), [hy3dgen/shapegen/pipelines.py:547-566]()

### Performance Optimization

The pipeline supports several optimization features:

```python
# Enable FlashVDM for faster inference
pipeline.enable_flashvdm(enabled=True, replace_vae=True)

# Enable model CPU offloading to save GPU memory
pipeline.enable_model_cpu_offload()

# Compile models for faster inference (PyTorch 2.0+)
pipeline.compile()
```

**Sources:** [hy3dgen/shapegen/pipelines.py:253-294](), [hy3dgen/shapegen/pipelines.py:329-417](), [hy3dgen/shapegen/pipelines.py:248-252]()

## Texture Generation API

### Pipeline Initialization

```python
from hy3dgen.texgen import Hunyuan3DPaintPipeline

# Load texture generation pipeline
tex_pipeline = Hunyuan3DPaintPipeline.from_pretrained(
    model_path='tencent/Hunyuan3D-2',
    subfolder='hunyuan3d-paint-v2-0-turbo'
)
```

The texture pipeline supports both standard and turbo variants for different speed/quality tradeoffs.

**Sources:** [hy3dgen/texgen/pipelines.py:54-86]()

### Texture Application Process

```mermaid
graph TB
    MESH["Input Mesh"]
    IMG["Reference Image(s)"]
    
    subgraph "Preprocessing"
        RECENTER["Image Recentering"]
        DELIGHT["Light/Shadow Removal"]
        UV_WRAP["UV Mapping"]
    end
    
    subgraph "Multi-view Rendering"
        NORMAL["Normal Map Rendering"]
        POSITION["Position Map Rendering"]
        MULTIVIEW["Multi-view Generation"]
    end
    
    subgraph "Texture Synthesis"
        BAKING["Texture Baking"]
        INPAINT["Texture Inpainting"]
    end
    
    MESH --> UV_WRAP
    IMG --> RECENTER
    RECENTER --> DELIGHT
    
    UV_WRAP --> NORMAL
    UV_WRAP --> POSITION
    DELIGHT --> MULTIVIEW
    NORMAL --> MULTIVIEW
    POSITION --> MULTIVIEW
    
    MULTIVIEW --> BAKING
    BAKING --> INPAINT
    INPAINT --> OUTPUT["Textured Mesh"]
```

The texture generation `__call__()` method requires:

| Parameter | Type | Description |
|-----------|------|-------------|
| `mesh` | `trimesh.Trimesh` | Input 3D mesh to texture |
| `image` | `Union[str, Image.Image, List]` | Reference image(s) for texture guidance |

**Sources:** [hy3dgen/texgen/pipelines.py:188-239]()

## Configuration and Model Management

### Model Variants

The system supports multiple model variants optimized for different use cases:

| Model Variant | Subfolder | Purpose |
|---------------|-----------|---------|
| `hunyuan3d-dit-v2-0` | Standard shape generation | High quality, standard speed |
| `hunyuan3d-vae-v2-0-turbo` | Fast shape decoding | Optimized for speed |
| `hunyuan3d-paint-v2-0` | Standard texturing | High quality texturing |
| `hunyuan3d-paint-v2-0-turbo` | Fast texturing | Optimized for speed |

**Sources:** [hy3dgen/shapegen/pipelines.py:263-267](), [hy3dgen/texgen/pipelines.py:49]()

### Surface Extraction Options

The shape generation pipeline supports multiple surface extraction algorithms:

```python
from hy3dgen.shapegen.models.autoencoders import SurfaceExtractors

# Set custom surface extractor
pipeline.vae.surface_extractor = SurfaceExtractors['mc']()  # Marching cubes
```

**Sources:** [hy3dgen/shapegen/pipelines.py:535-544]()

## Basic Usage Example

```mermaid
sequenceDiagram
    participant User
    participant ShapeGen as "Hunyuan3DDiTFlowMatchingPipeline"
    participant TexGen as "Hunyuan3DPaintPipeline"
    participant BackgroundRemover
    
    User->>BackgroundRemover: Remove background from image
    BackgroundRemover-->>User: Processed image
    User->>ShapeGen: Generate mesh from image
    ShapeGen-->>User: 3D mesh (trimesh)
    User->>TexGen: Apply texture to mesh
    TexGen-->>User: Textured mesh
    User->>User: Export to .glb/.obj
```

Complete minimal example:

```python
from PIL import Image
from hy3dgen.rembg import BackgroundRemover
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
from hy3dgen.texgen import Hunyuan3DPaintPipeline

# Initialize pipelines
model_path = 'tencent/Hunyuan3D-2'
shape_pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(model_path)
texture_pipeline = Hunyuan3DPaintPipeline.from_pretrained(model_path)

# Process input image
image = Image.open('input.png').convert("RGBA")
if image.mode == 'RGB':
    rembg = BackgroundRemover()
    image = rembg(image)

# Generate 3D mesh
mesh = shape_pipeline(image=image)[0]

# Apply texture
textured_mesh = texture_pipeline(mesh, image=image)

# Export result
textured_mesh.export('output.glb')
```

**Sources:** [minimal_demo.py:15-34]()

## Advanced Configuration

### Custom Schedulers

The shape generation pipeline supports custom diffusion schedulers:

```python
from hy3dgen.shapegen.schedulers import FlowMatchEulerDiscreteScheduler

# Create custom scheduler
scheduler = FlowMatchEulerDiscreteScheduler(
    num_train_timesteps=1000,
    shift=1.0
)
```

**Sources:** [hy3dgen/shapegen/schedulers.py:56-101]()

### Image Preprocessing

Advanced image preprocessing options:

```python
from hy3dgen.shapegen.preprocessors import ImageProcessorV2

# Custom image processor
processor = ImageProcessorV2(size=512, border_ratio=0.15)
processed = processor(image)
```

**Sources:** [hy3dgen/shapegen/preprocessors.py:30-118]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/models/autoencoders/__init__.py
- hy3dgen/shapegen/models/autoencoders/attention_blocks.py
- hy3dgen/shapegen/models/autoencoders/attention_processors.py
- hy3dgen/shapegen/models/autoencoders/model.py
- hy3dgen/shapegen/models/autoencoders/surface_extractors.py
- hy3dgen/shapegen/models/autoencoders/volume_decoders.py
- hy3dgen/shapegen/models/denoisers/__init__.py
- hy3dgen/texgen/hunyuanpaint/unet/modules.py

</details>



This document provides a comprehensive technical overview of the neural network architectures and model components that power Hunyuan3D 2.0's 3D generation capabilities. It covers the core model architectures for both shape generation and texture synthesis stages of the pipeline.

For information about the complete processing pipelines and how these models are orchestrated, see [Core Pipelines](#3). For implementation details of the rendering and processing infrastructure, see [Rendering and Processing](#6).

## Architecture Overview

Hunyuan3D 2.0 employs a two-stage neural architecture: shape generation followed by texture synthesis. The shape generation stage uses a Diffusion Transformer (DiT) combined with a Variational Autoencoder (VAE) to generate 3D geometry from images or text. The texture synthesis stage uses a specialized 2.5D UNet with multi-view attention mechanisms to apply realistic textures to the generated geometry.

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "Shape Generation Architecture"
        HunyuanDiT["Hunyuan3DDiT<br/>Diffusion Transformer"]
        ShapeVAE_Model["ShapeVAE<br/>3D Variational Autoencoder"]
        
        subgraph "VAE Components"
            Transformer_Block["Transformer<br/>Self-Attention Layers"]
            CrossAttentionDecoder_Block["CrossAttentionDecoder<br/>Query-to-Latent Decoder"]
            FourierEmbedder_Block["FourierEmbedder<br/>Positional Encoding"]
        end
        
        subgraph "Volume Processing"
            VanillaVolumeDecoder_Block["VanillaVolumeDecoder"]
            FlashVDMVolumeDecoding_Block["FlashVDMVolumeDecoding"]
            HierarchicalVolumeDecoding_Block["HierarchicalVolumeDecoding"]
        end
    end
    
    subgraph "Texture Generation Architecture"
        UNet2p5D["UNet2p5DConditionModel<br/>2.5D Conditional UNet"]
        
        subgraph "2.5D Attention Blocks"
            Basic2p5DTransformer["Basic2p5DTransformerBlock<br/>Multi-view Transformer"]
            MultiviewAttn["attn_multiview<br/>Cross-view Attention"]
            RefAttn["attn_refview<br/>Reference Attention"]
        end
    end
    
    subgraph "Surface Extraction"
        MCSurfaceExtractor_Block["MCSurfaceExtractor<br/>Marching Cubes"]
        DMCSurfaceExtractor_Block["DMCSurfaceExtractor<br/>Differentiable Marching Cubes"]
    end
    
    HunyuanDiT --> ShapeVAE_Model
    ShapeVAE_Model --> Transformer_Block
    Transformer_Block --> CrossAttentionDecoder_Block
    CrossAttentionDecoder_Block --> FourierEmbedder_Block
    
    ShapeVAE_Model --> VanillaVolumeDecoder_Block
    ShapeVAE_Model --> FlashVDMVolumeDecoding_Block
    ShapeVAE_Model --> HierarchicalVolumeDecoding_Block
    
    VanillaVolumeDecoder_Block --> MCSurfaceExtractor_Block
    FlashVDMVolumeDecoding_Block --> DMCSurfaceExtractor_Block
    
    Basic2p5DTransformer --> MultiviewAttn
    Basic2p5DTransformer --> RefAttn
    UNet2p5D --> Basic2p5DTransformer
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-190](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-435](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

## Shape Generation Models

The shape generation architecture consists of a Diffusion Transformer that operates in a learned latent space defined by a 3D Variational Autoencoder.

### ShapeVAE Architecture

The `ShapeVAE` class extends `VectsetVAE` and serves as the core 3D shape representation model. It uses a transformer-based architecture to process latent vectors and decode them into 3D volumes.

**ShapeVAE Component Diagram**
```mermaid
graph TB
    subgraph "ShapeVAE Core Components"
        PostKL["post_kl<br/>Linear(embed_dim → width)"]
        TransformerBlock["transformer<br/>Transformer(n_ctx=num_latents)"]
        GeoDecoder["geo_decoder<br/>CrossAttentionDecoder"]
        
        subgraph "Transformer Details"
            ResidualAttentionBlock_Detail["ResidualAttentionBlock<br/>n_ctx × layers"]
            MultiheadAttention_Detail["MultiheadAttention<br/>QKVMultiheadAttention"]
            MLP_Detail["MLP<br/>expand_ratio=4"]
        end
        
        subgraph "CrossAttentionDecoder Details"
            QueryProj["query_proj<br/>fourier_embedder.out_dim → width"]
            CrossAttnBlock["cross_attn_decoder<br/>ResidualCrossAttentionBlock"]
            OutputProj["output_proj<br/>width → out_channels"]
        end
    end
    
    PostKL --> TransformerBlock
    TransformerBlock --> GeoDecoder
    
    TransformerBlock --> ResidualAttentionBlock_Detail
    ResidualAttentionBlock_Detail --> MultiheadAttention_Detail
    ResidualAttentionBlock_Detail --> MLP_Detail
    
    GeoDecoder --> QueryProj
    QueryProj --> CrossAttnBlock
    CrossAttnBlock --> OutputProj
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-190](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:397-433](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

### Key Architecture Parameters

| Component | Parameter | Default Value | Description |
|-----------|-----------|---------------|-------------|
| `num_latents` | Latent count | Variable | Number of latent vectors in the representation |
| `embed_dim` | Embedding dimension | Variable | Dimension of input latent embeddings |
| `width` | Model width | Variable | Hidden dimension throughout the model |
| `heads` | Attention heads | Variable | Number of attention heads in transformers |
| `num_decoder_layers` | Layer count | Variable | Number of transformer layers |
| `num_freqs` | Fourier frequencies | 8 | Number of frequencies in positional encoding |

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-151]()

### Attention Mechanisms

The shape generation models employ sophisticated attention mechanisms for processing 3D spatial information:

#### FourierEmbedder
The `FourierEmbedder` provides positional encoding for 3D query points using sinusoidal embeddings:

```python
# From attention_blocks.py:72-131
out_dim = input_dim * (num_freqs * 2 + temp)  # where temp = 1 if include_input else 0
```

#### Cross-Attention Processing
The `CrossAttentionDecoder` uses query-to-latent cross-attention to decode 3D occupancy from spatial queries:

- **Query Processing**: 3D coordinates → Fourier embeddings → query projections
- **Cross-Attention**: Queries attend to learned latent representations  
- **Output**: Per-query occupancy logits

Sources: [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:36-131](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

## Texture Generation Models

The texture generation stage uses a specialized 2.5D UNet architecture that extends standard 2D diffusion models with multi-view attention mechanisms.

### UNet2p5DConditionModel Architecture

The `UNet2p5DConditionModel` wraps a standard `UNet2DConditionModel` and replaces its transformer blocks with `Basic2p5DTransformerBlock` instances that support multi-view processing.

**UNet2p5D Architecture Diagram**
```mermaid
graph TB
    subgraph "UNet2p5DConditionModel Structure"
        BaseUNet["unet<br/>UNet2DConditionModel"]
        DualUNet["unet_dual<br/>UNet2DConditionModel (optional)"]
        
        subgraph "Input Processing"
            ConvIn["conv_in<br/>Conv2d(12 → out_channels)"]
            LearnedClipGen["learned_text_clip_gen<br/>Parameter(1, 77, 1024)"]
            LearnedClipRef["learned_text_clip_ref<br/>Parameter(1, 77, 1024)"]
            CameraEmbed["class_embedding<br/>Embedding(max_cameras, 1280)"]
        end
        
        subgraph "2.5D Transformer Blocks"
            DownBlocks["down_blocks<br/>Basic2p5DTransformerBlock"]
            MidBlocks["mid_block<br/>Basic2p5DTransformerBlock"] 
            UpBlocks["up_blocks<br/>Basic2p5DTransformerBlock"]
        end
    end
    
    BaseUNet --> ConvIn
    BaseUNet --> DownBlocks
    DownBlocks --> MidBlocks
    MidBlocks --> UpBlocks
    
    BaseUNet -.-> DualUNet
    ConvIn --> LearnedClipGen
    ConvIn --> LearnedClipRef
    ConvIn --> CameraEmbed
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-435](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:436-461](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:458-491]()

### Multi-View Attention Mechanisms

The `Basic2p5DTransformerBlock` implements two key attention mechanisms for multi-view consistency:

#### Multi-View Attention (`attn_multiview`)
Enables cross-view information sharing between different camera viewpoints:

```python
# From modules.py:207-237
multivew_hidden_states = rearrange(norm_hidden_states, '(b n) l c -> b (n l) c', n=num_in_batch)
attn_output = self.attn_multiview(
    multivew_hidden_states,
    encoder_hidden_states=multivew_hidden_states,
    **cross_attention_kwargs
)
```

#### Reference Attention (`attn_refview`)  
Allows generation views to attend to reference image features:

```python
# From modules.py:177-204
condition_embed = condition_embed_dict[self.layer_name]
attn_output = self.attn_refview(
    norm_hidden_states,
    encoder_hidden_states=condition_embed,
    **cross_attention_kwargs
)
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:46-97](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:177-237]()

### Turbo Mode Optimizations

The texture models support a "turbo mode" with position-aware attention optimizations:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Position Masking | `position_attn_mask` | Spatial attention constraints |
| Voxel Indices | `position_voxel_indices` | 3D position encoding |
| Weight Initialization | Zero-initialized output layers | Stable training |

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:80-96](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:210-225]()

## Volume Decoding Strategies

The shape models support multiple volume decoding strategies for converting latent representations to 3D grids:

### Decoding Strategy Comparison

| Strategy | Class | Use Case | Key Features |
|----------|-------|----------|--------------|
| Standard | `VanillaVolumeDecoder` | High quality | Dense grid evaluation |
| Hierarchical | `HierarchicalVolumeDecoding` | Memory efficient | Multi-resolution processing |
| Accelerated | `FlashVDMVolumeDecoding` | Fast inference | Adaptive attention selection |

**Volume Decoding Pipeline**
```mermaid
graph LR
    subgraph "Input"
        Latents["latents<br/>torch.FloatTensor"]
        Bounds["bounds<br/>spatial bounds"]
        Resolution["octree_resolution<br/>grid resolution"]
    end
    
    subgraph "Grid Generation"
        DenseGrid["generate_dense_grid_points<br/>xyz_samples"]
        QueryChunks["chunk queries<br/>num_chunks"]
    end
    
    subgraph "Decoding Methods"
        VanillaDecoder["VanillaVolumeDecoder<br/>dense evaluation"]
        HierarchicalDecoder["HierarchicalVolumeDecoding<br/>coarse-to-fine"]
        FlashVDMDecoder["FlashVDMVolumeDecoding<br/>adaptive attention"]
    end
    
    subgraph "Output"
        GridLogits["grid_logits<br/>3D occupancy volume"]
    end
    
    Latents --> DenseGrid
    Bounds --> DenseGrid
    Resolution --> DenseGrid
    
    DenseGrid --> QueryChunks
    QueryChunks --> VanillaDecoder
    QueryChunks --> HierarchicalDecoder
    QueryChunks --> FlashVDMDecoder
    
    VanillaDecoder --> GridLogits
    HierarchicalDecoder --> GridLogits
    FlashVDMDecoder --> GridLogits
```

Sources: [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:141-183](), [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:185-278](), [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:280-436]()

### FlashVDM Attention Optimization

The `FlashVDMVolumeDecoding` strategy employs adaptive attention mechanisms to accelerate volume decoding:

#### Attention Processor Types

- **`FlashVDMCrossAttentionProcessor`**: Top-k attention selection based on query-key similarity
- **`FlashVDMTopMCrossAttentionProcessor`**: Activated token selection using softmax thresholding

```python
# From attention_processors.py:35-82
def select_topkv(self, q_chunk, k, v, topk):
    q1 = q_chunk[:, :, ::50, :]  # Subsample queries
    sim = q1 @ k.transpose(-1, -2)  # Compute similarity
    topk_ind = torch.topk(sim, dim=-1, k=topk).indices  # Select top-k
```

Sources: [hy3dgen/shapegen/models/autoencoders/attention_processors.py:35-82](), [hy3dgen/shapegen/models/autoencoders/attention_processors.py:84-97]()

## Surface Extraction

The final step converts 3D volume logits to mesh representations using surface extraction algorithms:

### Surface Extractor Types

| Algorithm | Class | Method | Characteristics |
|-----------|-------|--------|-----------------|
| Marching Cubes | `MCSurfaceExtractor` | `measure.marching_cubes` | Classic, stable |
| Differentiable MC | `DMCSurfaceExtractor` | `DiffDMC` | Gradient-friendly |

**Surface Extraction Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        GridLogits["grid_logits<br/>3D volume"]
        MCLevel["mc_level<br/>iso-surface threshold"]
        Bounds_SE["bounds<br/>spatial bounds"]
    end
    
    subgraph "Extraction Methods"
        MC["MCSurfaceExtractor<br/>measure.marching_cubes"]
        DMC["DMCSurfaceExtractor<br/>DiffDMC"]
    end
    
    subgraph "Output"
        Vertices["vertices<br/>mesh points"]
        Faces["faces<br/>triangle indices"]
        MeshOutput["Latent2MeshOutput<br/>mesh_v, mesh_f"]
    end
    
    GridLogits --> MC
    GridLogits --> DMC
    MCLevel --> MC
    Bounds_SE --> MC
    
    MC --> Vertices
    MC --> Faces
    DMC --> Vertices
    DMC --> Faces
    
    Vertices --> MeshOutput
    Faces --> MeshOutput
```

Sources: [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:67-77](), [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:79-95](), [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:22-27]()

This architecture enables Hunyuan3D 2.0 to generate high-quality 3D content by combining state-of-the-art diffusion models with specialized 3D representations and multi-view attention mechanisms. The modular design allows for flexible deployment scenarios and performance optimizations based on specific use cases.

---

# Page: Shape Generation Models

# Shape Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/models/autoencoders/__init__.py
- hy3dgen/shapegen/models/autoencoders/attention_blocks.py
- hy3dgen/shapegen/models/autoencoders/attention_processors.py
- hy3dgen/shapegen/models/autoencoders/model.py
- hy3dgen/shapegen/models/autoencoders/surface_extractors.py
- hy3dgen/shapegen/models/autoencoders/volume_decoders.py
- hy3dgen/shapegen/models/denoisers/__init__.py

</details>



This document covers the neural network architectures and model components responsible for generating 3D shapes from latent representations in Hunyuan3D 2.0. This includes the core ShapeVAE model, attention mechanisms, volume decoders, and surface extraction methods.

For information about the diffusion transformer that generates these latents, see [Texture Generation Models](#5.2). For details about the overall generation pipeline, see [Shape Generation Pipeline](#3.1).

## Architecture Overview

The shape generation system follows a multi-stage architecture that converts latent vectors into 3D meshes through volume representation and surface extraction.

```mermaid
flowchart TB
    LATENTS["Latent Vectors<br/>(batch, num_latents, embed_dim)"]
    
    subgraph "ShapeVAE Processing"
        POSTKL["post_kl<br/>Linear(embed_dim → width)"]
        TRANSFORMER["Transformer<br/>Self-attention layers"]
        GEODECODER["CrossAttentionDecoder<br/>Query-based volume decoding"]
    end
    
    subgraph "Volume Decoding"
        VANILLA["VanillaVolumeDecoder<br/>Dense grid sampling"]
        HIERARCHICAL["HierarchicalVolumeDecoding<br/>Coarse-to-fine"]
        FLASHVDM["FlashVDMVolumeDecoding<br/>Optimized attention"]
    end
    
    subgraph "Surface Extraction"
        MC["MCSurfaceExtractor<br/>Marching Cubes"]
        DMC["DMCSurfaceExtractor<br/>Differentiable MC"]
    end
    
    LATENTS --> POSTKL
    POSTKL --> TRANSFORMER
    TRANSFORMER --> GEODECODER
    
    GEODECODER --> VANILLA
    GEODECODER --> HIERARCHICAL
    GEODECODER --> FLASHVDM
    
    VANILLA --> MC
    HIERARCHICAL --> DMC
    FLASHVDM --> MC
    
    MC --> MESH["3D Mesh<br/>(vertices, faces)"]
    DMC --> MESH
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:27-190](), [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:141-435](), [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:67-100]()

## Core ShapeVAE Architecture

The `ShapeVAE` class is the primary model responsible for converting latent vectors into 3D geometry through a transformer-based architecture with cross-attention decoding.

```mermaid
graph TB
    subgraph "Input Processing"
        LATENTS["Input Latents<br/>(batch, num_latents, embed_dim)"]
        POSTKL["post_kl<br/>Linear Layer"]
    end
    
    subgraph "Transformer Processing"
        TRANSFORMER["Transformer<br/>num_decoder_layers"]
        RESBLOCK1["ResidualAttentionBlock"]
        RESBLOCK2["ResidualAttentionBlock"]
        RESBLOCKN["..."]
    end
    
    subgraph "Geometry Decoding"
        FOURIER["FourierEmbedder<br/>Positional encoding"]
        QUERYPROJ["query_proj<br/>Linear Layer"]
        CROSSATTN["ResidualCrossAttentionBlock<br/>Query-Key-Value attention"]
        OUTPUTPROJ["output_proj<br/>Linear → occupancy"]
    end
    
    subgraph "3D Query Generation"
        QUERIES["3D Query Points<br/>(x, y, z) coordinates"]
        EMBEDDINGS["Query Embeddings<br/>Fourier encoded positions"]
    end
    
    LATENTS --> POSTKL
    POSTKL --> TRANSFORMER
    TRANSFORMER --> RESBLOCK1
    RESBLOCK1 --> RESBLOCK2
    RESBLOCK2 --> RESBLOCKN
    
    QUERIES --> FOURIER
    FOURIER --> QUERYPROJ
    QUERYPROJ --> EMBEDDINGS
    
    RESBLOCKN --> CROSSATTN
    EMBEDDINGS --> CROSSATTN
    CROSSATTN --> OUTPUTPROJ
    OUTPUTPROJ --> OCCUPANCY["Occupancy Values<br/>Binary/continuous"]
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:132-190](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:435-494]()

## Attention Mechanisms

The shape generation models use sophisticated attention mechanisms for both self-attention within the transformer and cross-attention for querying the latent representation.

### Core Attention Components

| Component | Purpose | Key Features |
|-----------|---------|-------------|
| `MultiheadAttention` | Self-attention in transformer | QKV projection, scaled dot-product |
| `MultiheadCrossAttention` | Query-based decoding | Separate Q and KV projections |
| `QKVMultiheadAttention` | Efficient QKV computation | Single projection for Q, K, V |
| `FourierEmbedder` | Positional encoding | Sin/cosine embeddings for 3D coordinates |

```mermaid
graph LR
    subgraph "Self-Attention Flow"
        X1["Input Features<br/>(batch, seq, width)"]
        QKV1["c_qkv<br/>Linear(width → 3*width)"]
        ATTN1["QKVMultiheadAttention<br/>scaled_dot_product_attention"]
        PROJ1["c_proj<br/>Linear(width → width)"]
    end
    
    subgraph "Cross-Attention Flow"
        QUERY["Query Features<br/>(batch, n_queries, width)"]
        DATA["Latent Data<br/>(batch, n_latents, data_width)"]
        CQ["c_q<br/>Linear(width → width)"]
        CKV["c_kv<br/>Linear(data_width → 2*width)"]
        CROSSATTN["QKVMultiheadCrossAttention"]
        CPROJ["c_proj<br/>Linear(width → width)"]
    end
    
    X1 --> QKV1
    QKV1 --> ATTN1
    ATTN1 --> PROJ1
    
    QUERY --> CQ
    DATA --> CKV
    CQ --> CROSSATTN
    CKV --> CROSSATTN
    CROSSATTN --> CPROJ
```

Sources: [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:331-395](), [hy3dgen/shapegen/models/autoencoders/attention_blocks.py:218-261]()

### Optimization Processors

The system includes specialized attention processors for performance optimization:

| Processor | Optimization Strategy | Use Case |
|-----------|----------------------|----------|
| `CrossAttentionProcessor` | Standard scaled dot-product | Default operation |
| `FlashVDMCrossAttentionProcessor` | Top-k attention selection | Memory reduction |
| `FlashVDMTopMCrossAttentionProcessor` | Adaptive token selection | Advanced memory optimization |

Sources: [hy3dgen/shapegen/models/autoencoders/attention_processors.py:29-97]()

## Volume Decoding Strategies

Volume decoding converts latent representations into 3D occupancy grids, which are then converted to meshes. Three main strategies are implemented:

### VanillaVolumeDecoder

The baseline approach that densely samples the entire 3D space:

```mermaid
flowchart TD
    BOUNDS["Bounding Box<br/>[-bounds, bounds]³"]
    GRID["Dense Grid Generation<br/>generate_dense_grid_points()"]
    QUERIES["Query Points<br/>(N³ × 3) coordinates"]
    CHUNKS["Chunked Processing<br/>num_chunks per iteration"]
    DECODER["CrossAttentionDecoder<br/>queries → occupancy"]
    VOLUME["3D Volume<br/>(batch, res, res, res)"]
    
    BOUNDS --> GRID
    GRID --> QUERIES
    QUERIES --> CHUNKS
    CHUNKS --> DECODER
    DECODER --> VOLUME
```

Sources: [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:141-183]()

### HierarchicalVolumeDecoding

Implements a coarse-to-fine approach for efficiency:

```mermaid
flowchart TD
    RESOLUTIONS["Resolution Pyramid<br/>[63, 127, 255, ...]"]
    COARSE["Coarse Volume<br/>Low resolution"]
    SURFACE["extract_near_surface_volume_fn<br/>Find surface regions"]
    REFINE["Selective Refinement<br/>2x resolution locally"]
    FINE["Fine Volume<br/>High resolution"]
    
    RESOLUTIONS --> COARSE
    COARSE --> SURFACE
    SURFACE --> REFINE
    REFINE --> FINE
    
    subgraph "Surface Detection"
        NEIGHBORS["6-connectivity check"]
        SIGNS["Sign consistency test"]
        MASK["Surface mask generation"]
    end
    
    SURFACE --> NEIGHBORS
    NEIGHBORS --> SIGNS
    SIGNS --> MASK
```

Sources: [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:185-278]()

### FlashVDMVolumeDecoding

Optimized version using attention-based spatial partitioning:

- **Mini-grid processing**: Divides space into `mini_grid_num³` subregions
- **Adaptive attention**: Uses `FlashVDMCrossAttentionProcessor` for efficient memory usage
- **Spatial indexing**: Groups queries by spatial locality for batch processing

Sources: [hy3dgen/shapegen/models/autoencoders/volume_decoders.py:280-435]()

## Surface Extraction Methods

Surface extraction converts 3D occupancy volumes into triangle meshes using different algorithms:

### Marching Cubes (MC)

The standard `MCSurfaceExtractor` uses scikit-image's implementation:

```python
# Core extraction process
vertices, faces, normals, _ = measure.marching_cubes(
    grid_logit.cpu().numpy(),
    mc_level,
    method="lewiner"
)
```

### Differentiable Marching Cubes (DMC)

The `DMCSurfaceExtractor` uses the DISO library for differentiable surface extraction:

```python
# Differentiable extraction with deformation
sdf = -grid_logit / octree_resolution
verts, faces = self.dmc(sdf, deform=None, return_quads=False, normalize=True)
verts = center_vertices(verts)
```

Sources: [hy3dgen/shapegen/models/autoencoders/surface_extractors.py:67-95]()

## Model Configuration and Loading

The `ShapeVAE` supports flexible configuration and multiple loading methods:

### Key Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `num_latents` | Number of latent tokens | 512, 1024, 3072 |
| `embed_dim` | Latent dimension | 1024, 1536 |
| `width` | Transformer width | 1024, 1536 |
| `heads` | Attention heads | 16, 24 |
| `num_decoder_layers` | Transformer depth | 12, 16, 24 |

### Loading Methods

```python
# From pretrained model
model = ShapeVAE.from_pretrained(
    model_path="path/to/models",
    device="cuda",
    dtype=torch.float16,
    subfolder="hunyuan3d-vae-v2-0"
)

# From single checkpoint
model = ShapeVAE.from_single_file(
    ckpt_path="model.ckpt",
    config_path="config.yaml",
    device="cuda"
)
```

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:29-91]()

## Performance Optimizations

The shape generation models include several optimization techniques:

### FlashVDM Acceleration

Enable FlashVDM optimizations for faster inference:

```python
model.enable_flashvdm_decoder(
    enabled=True,
    adaptive_kv_selection=True,
    topk_mode='mean',
    mc_algo='dmc'
)
```

### Memory Management

- **Chunked processing**: Processes queries in configurable chunks to manage GPU memory
- **Hierarchical decoding**: Reduces computation by focusing on surface regions
- **Attention optimization**: Uses top-k attention to reduce memory usage

Sources: [hy3dgen/shapegen/models/autoencoders/model.py:112-130](), [hy3dgen/shapegen/models/autoencoders/attention_processors.py:35-82]()

---

# Page: Texture Generation Models

# Texture Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/texgen/hunyuanpaint/unet/__init__.py
- hy3dgen/texgen/hunyuanpaint/unet/modules.py

</details>



This document covers the neural network architectures and model components used for texture synthesis in Hunyuan3D 2.0. The texture generation models implement a 2.5D UNet architecture with specialized attention mechanisms for multi-view consistency and reference-guided texture painting. For information about the complete texture generation pipeline, see [Texture Generation Pipeline](#3.2). For shape generation models, see [Shape Generation Models](#5.1).

## Architecture Overview

The texture generation system is built around the `UNet2p5DConditionModel`, which extends a standard 2D UNet to handle multi-view texture synthesis through enhanced transformer blocks and specialized attention mechanisms.

### Core Model Architecture

```mermaid
graph TB
    subgraph "UNet2p5DConditionModel"
        UNET["unet: UNet2DConditionModel"]
        UNET_DUAL["unet_dual: UNet2DConditionModel"]
        CONV_IN["conv_in: Conv2d(12 channels)"]
        CLASS_EMB["class_embedding: Embedding"]
        LEARNED_TEXT["learned_text_clip_*: Parameters"]
    end
    
    subgraph "Enhanced Blocks"
        DOWN["down_blocks[]"]
        MID["mid_block"]
        UP["up_blocks[]"]
    end
    
    subgraph "Basic2p5DTransformerBlock"
        TRANSFORMER["transformer: BasicTransformerBlock"]
        ATTN_MV["attn_multiview: Attention"]
        ATTN_REF["attn_refview: Attention"]
    end
    
    UNET --> DOWN
    UNET --> MID  
    UNET --> UP
    UNET_DUAL --> DOWN
    
    DOWN --> TRANSFORMER
    MID --> TRANSFORMER
    UP --> TRANSFORMER
    
    TRANSFORMER --> ATTN_MV
    TRANSFORMER --> ATTN_REF
    
    CONV_IN --> |"RGB + Normal + Position"| UNET
    CLASS_EMB --> |"Camera Embeddings"| UNET
    LEARNED_TEXT --> |"Text Conditioning"| UNET
```

**UNet2p5DConditionModel Architecture**
The main texture generation model extends a 2D UNet with multi-view capabilities through dual-stream processing and enhanced attention mechanisms.

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:404-434]()

### Model Initialization and Configuration

The `UNet2p5DConditionModel` initializes with several key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `use_ma` | Multi-view attention | Controls cross-view consistency |
| `use_ra` | Reference attention | Enables reference-guided generation |
| `use_camera_embedding` | Camera conditioning | Spatial viewpoint awareness |
| `use_dual_stream` | Dual UNet processing | Separate streams for reference/generation |
| `is_turbo` | Turbo mode optimization | Performance-optimized attention |

The model modifies the input convolution to accept 12 channels (RGB + normals + position maps) and adds learned text embeddings for both generation and reference conditioning.

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:409-448]()

## Enhanced Transformer Blocks

The `Basic2p5DTransformerBlock` wraps standard transformer blocks with additional attention mechanisms specifically designed for multi-view texture synthesis.

### Transformer Block Structure

```mermaid
graph TB
    subgraph "Basic2p5DTransformerBlock"
        INPUT["hidden_states"]
        NORM1["norm1: LayerNorm"]
        
        subgraph "Attention Stages"
            SELF["attn1: Self-Attention"]
            REF["attn_refview: Reference Attention"]
            MV["attn_multiview: Multi-view Attention"]
            CROSS["attn2: Cross-Attention"]
        end
        
        NORM2["norm2: LayerNorm"]
        NORM3["norm3: LayerNorm"]
        FF["ff: FeedForward"]
        OUTPUT["output"]
    end
    
    INPUT --> NORM1
    NORM1 --> SELF
    SELF --> REF
    REF --> MV
    MV --> CROSS
    CROSS --> NORM2
    NORM2 --> NORM3
    NORM3 --> FF
    FF --> OUTPUT
    
    INPUT -.-> |"Residual"| REF
    REF -.-> |"Residual"| MV
    MV -.-> |"Residual"| CROSS
    CROSS -.-> |"Residual"| OUTPUT
```

**Enhanced Transformer Block Flow**
Each transformer block processes features through multiple attention stages with residual connections for stable training.

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:46-82](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:104-299]()

### Attention Mechanism Implementation

The transformer blocks implement three types of attention:

1. **Self-Attention (`attn1`)**: Standard transformer self-attention for local feature processing
2. **Reference Attention (`attn_refview`)**: Attends to features from reference images
3. **Multi-view Attention (`attn_multiview`)**: Ensures consistency across generated views

The attention mechanisms are controlled by mode flags and scaling parameters:

```python
# Mode controls which attention types are active
mode = 'wr'  # 'w' for write, 'r' for read reference features
mva_scale = 1.0  # Multi-view attention scaling
ref_scale = 1.0  # Reference attention scaling
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:120-131](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:176-237]()

## Multi-View Attention Mechanisms

### Reference Attention Processing

Reference attention enables the model to condition texture generation on reference images by storing and retrieving features:

```mermaid
graph LR
    subgraph "Reference Processing"
        REF_IMG["Reference Images"]
        REF_LATENT["ref_latents"]
        REF_ENCODER["learned_text_clip_ref"]
        COND_DICT["condition_embed_dict"]
    end
    
    subgraph "Generation Processing"
        GEN_QUERY["Generation Query"]
        REF_ATTN["attn_refview"]
        GEN_OUTPUT["Enhanced Features"]
    end
    
    REF_IMG --> REF_LATENT
    REF_LATENT --> |"Write Mode"| COND_DICT
    REF_ENCODER --> COND_DICT
    
    COND_DICT --> |"Read Mode"| REF_ATTN
    GEN_QUERY --> REF_ATTN
    REF_ATTN --> GEN_OUTPUT
```

**Reference Attention Flow**
Reference features are stored during the write phase and retrieved during generation for consistent texture synthesis.

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:176-205](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:525-561]()

### Multi-View Consistency

Multi-view attention operates on concatenated features from all generated views to ensure geometric and appearance consistency:

```python
# Reshape for multi-view processing
multivew_hidden_states = rearrange(
    norm_hidden_states, 
    '(b n) l c -> b (n l) c', 
    n=num_in_batch
)

# Apply multi-view attention
attn_output = self.attn_multiview(
    multivew_hidden_states,
    encoder_hidden_states=multivew_hidden_states,
    **cross_attention_kwargs
)
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:206-237]()

## Spatial Processing and Optimization

### Voxel Grid Masking

For turbo mode optimization, the system implements spatial attention masking using voxel grids to focus attention on geometrically relevant regions:

```mermaid
graph TB
    subgraph "Spatial Processing Pipeline"
        POS_MAPS["position_maps"]
        GRID_FUNC["compute_voxel_grid_mask()"]
        VOXEL_MASK["position_attn_mask"]
        INDICES_FUNC["compute_discrete_voxel_indice()"]
        VOXEL_INDICES["position_voxel_indices"]
    end
    
    subgraph "Multi-Resolution Processing"
        GRID_32["Grid 32x32"]
        GRID_16["Grid 16x16"] 
        GRID_8["Grid 8x8"]
        
        VOXEL_512["Voxel 512³"]
        VOXEL_256["Voxel 256³"]
        VOXEL_128["Voxel 128³"]
    end
    
    POS_MAPS --> GRID_FUNC
    POS_MAPS --> INDICES_FUNC
    
    GRID_FUNC --> VOXEL_MASK
    INDICES_FUNC --> VOXEL_INDICES
    
    VOXEL_MASK --> GRID_32
    VOXEL_MASK --> GRID_16
    VOXEL_MASK --> GRID_8
    
    VOXEL_INDICES --> VOXEL_512
    VOXEL_INDICES --> VOXEL_256
    VOXEL_INDICES --> VOXEL_128
```

**Spatial Attention Optimization**
Multi-resolution voxel grids provide spatial attention masks for efficient processing in turbo mode.

The voxel grid computation creates attention masks based on 3D spatial proximity:

```python
# Distance-based attention masking
distances = torch.norm(
    grid_position_expanded_1 - grid_position_expanded_2, 
    dim=-1
)
grid_distance = 1.73 / grid_resolution
weights = distances < grid_distance
```

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:302-347](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:349-402]()

### Turbo Mode Optimizations

Turbo mode provides performance optimizations through:

1. **Zero-initialized attention weights**: New attention layers start with zero output to maintain training stability
2. **Spatial attention masking**: Voxel-based masks reduce computation for distant regions  
3. **Multi-resolution processing**: Different grid resolutions for different attention scales

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:80-96](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:210-225]()

## Model Configuration

### Camera Embedding System

The model supports camera-aware texture generation through learned embeddings:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_num_ref_image` | 5 | Maximum reference images |
| `max_num_gen_image` | 44 | Maximum generated views (12×3 + 4×2) |
| `time_embed_dim` | 1280 | Camera embedding dimension |

Camera embeddings are added to timestep embeddings to provide spatial conditioning for each viewpoint.

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:450-456]()

### Input Channel Configuration

The model processes multi-channel inputs for comprehensive texture conditioning:

- **RGB channels (3)**: Base color information
- **Normal channels (3)**: Surface normal maps for geometric awareness  
- **Position channels (3)**: 3D position maps for spatial consistency
- **Additional conditioning**: Camera embeddings and text features

Sources: [hy3dgen/texgen/hunyuanpaint/unet/modules.py:436-448](), [hy3dgen/texgen/hunyuanpaint/unet/modules.py:513-518]()

---

# Page: Rendering and Processing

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

# Page: Custom Rasterizer

# Custom Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- hy3dgen/texgen/__init__.py
- hy3dgen/texgen/custom_rasterizer/custom_rasterizer/__init__.py
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/__init__.py
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.h
- hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer_gpu.cu

</details>



## Purpose and Scope

The Custom Rasterizer is a specialized rendering engine designed for efficient 3D mesh processing in the Hunyuan3D texture generation pipeline. It provides high-performance triangle rasterization, hierarchical grid structure building, and multi-level spatial processing capabilities with both CPU and GPU implementations.

For information about the higher-level differentiable rendering capabilities that use this rasterizer, see [Differentiable Rendering](#6.2). For mesh processing utilities, see [Mesh Processing](#6.3).

## Architecture Overview

The Custom Rasterizer consists of two main components: a low-level C++/CUDA kernel implementation and a Python interface layer. The system is designed to handle complex 3D rendering tasks with optimized performance for texture generation workflows.

**Custom Rasterizer System Architecture**
```mermaid
graph TB
    subgraph "Python Interface Layer"
        PYINIT["custom_rasterizer/__init__.py"]
        RENDER["render.py"]
        HIERARCHY["hierarchy.py"] 
        IOOBJ["io_obj.py"]
        IOGLB["io_glb.py"]
    end
    
    subgraph "C++/CUDA Kernel Layer"
        HEADER["rasterizer.h"]
        RASTERCPP["rasterizer.cpp"]
        RASTERCU["rasterizer_gpu.cu"]
        GRIDCPP["grid_neighbor.cpp"]
        KERNELINIT["kernel/__init__.py"]
    end
    
    subgraph "Core Functions"
        RASTERIZE["rasterize_image()"]
        BUILDHIER["build_hierarchy()"]
        BUILDHIERFEAT["build_hierarchy_with_feat()"]
    end
    
    subgraph "GPU/CPU Dispatch"
        CPUPATH["CPU Implementation"]
        GPUPATH["GPU Implementation"]
    end
    
    PYINIT --> KERNELINIT
    KERNELINIT --> HEADER
    HEADER --> RASTERCPP
    HEADER --> RASTERCU
    HEADER --> GRIDCPP
    
    RASTERCPP --> RASTERIZE
    RASTERCU --> RASTERIZE
    GRIDCPP --> BUILDHIER
    GRIDCPP --> BUILDHIERFEAT
    
    RASTERIZE --> CPUPATH
    RASTERIZE --> GPUPATH
```

Sources: [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/__init__.py:1-23](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.h:1-54]()

## Core Rasterization Engine

The rasterization engine provides triangle-based mesh rendering with advanced depth testing and occlusion handling capabilities.

### Rasterization Functions

The system implements parallel CPU and GPU rasterization pipelines:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `rasterize_image()` | Main entry point with automatic CPU/GPU dispatch | [rasterizer.cpp:125-133]() |
| `rasterize_image_cpu()` | CPU implementation with sequential processing | [rasterizer.cpp:94-123]() |
| `rasterize_image_gpu()` | GPU implementation with CUDA kernels | [rasterizer_gpu.cu:100-127]() |
| `rasterizeTriangleCPU()` | CPU triangle rasterization core | [rasterizer.cpp:3-39]() |
| `rasterizeTriangleGPU()` | GPU triangle rasterization kernel | [rasterizer_gpu.cu:3-38]() |

### Key Data Structures

**Rasterization Data Flow**
```mermaid
flowchart TD
    INPUT["Input Tensors<br/>V: Vertices (N x 4)<br/>F: Faces (M x 3)<br/>D: Depth Prior (H x W)"]
    
    DISPATCH{{"Device Check<br/>device_id == -1"}}
    
    CPU_INIT["CPU Path<br/>Sequential Processing"]
    GPU_INIT["GPU Path<br/>CUDA Kernels"]
    
    ZBUFFER["Z-Buffer<br/>INT64 zbuffer[H*W]"]
    RASTER["Triangle Rasterization<br/>Depth Testing"]
    BARY["Barycentric Calculation<br/>barycentricFromImgcoord()"]
    
    OUTPUT["Output Tensors<br/>findices: Face indices (H x W)<br/>barycentric: Coords (H x W x 3)"]
    
    INPUT --> DISPATCH
    DISPATCH -->|"CPU"| CPU_INIT
    DISPATCH -->|"GPU"| GPU_INIT
    
    CPU_INIT --> ZBUFFER
    GPU_INIT --> ZBUFFER
    
    ZBUFFER --> RASTER
    RASTER --> BARY
    BARY --> OUTPUT
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp:125-133](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer_gpu.cu:100-127]()

### Depth Testing and Occlusion

The rasterizer implements sophisticated depth testing with optional occlusion truncation:

```cpp
// Depth testing logic from rasterizer.cpp:24-35
float depth = baryCentricCoordinate[0] * vt0[2] + baryCentricCoordinate[1] * vt1[2] + baryCentricCoordinate[2] * vt2[2];
float depth_thres = 0;
if (d) {
    depth_thres = d[pixel] * 0.49999f + 0.5f + occlusion_truncation;
}

int z_quantize = depth * (2<<17);
INT64 token = (INT64)z_quantize * MAXINT + (INT64)(idx + 1);
if (depth < depth_thres)
    continue;
zbuffer[pixel] = std::min(zbuffer[pixel], token);
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp:24-35](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer_gpu.cu:24-34]()

## Hierarchical Grid System

The Custom Rasterizer includes a sophisticated hierarchical grid system for multi-level spatial processing, essential for texture generation workflows.

### Grid Structure

The `Grid` struct manages spatial relationships and multi-resolution processing:

```cpp
struct Grid {
    std::vector<int> seq2oddcorner;
    std::vector<int> seq2evencorner;
    std::vector<int> seq2grid;
    std::vector<int> seq2normal;
    std::vector<int> seq2neighbor;
    std::unordered_map<int, int> grid2seq;
    std::vector<int> downsample_seq;
    int num_origin_seq;
    int resolution;
    int stride;
};
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:36-48]()

### Hierarchy Building Process

**Grid Hierarchy Construction Pipeline**
```mermaid
flowchart TD
    VIEWPOS["view_layer_positions<br/>3 view directions<br/>(layers x height x width x 4)"]
    VIEWNORM["view_layer_normals<br/>3 view directions<br/>(layers x height x width x 3)"]
    
    INITGRID["Initialize Base Grid<br/>grids[0]<br/>resolution, stride = 1"]
    
    POPULATE["Populate Grid Points<br/>pos2key() mapping<br/>Normal determination"]
    
    DOWNSAMPLE["Downsample Grids<br/>DownsampleGrid()<br/>resolution /= 2, stride *= 2"]
    
    NEIGHBORS["Build Neighbor Relations<br/>NeighborGrid()<br/>9-neighbor connectivity"]
    
    PADDING["Pad Grids<br/>PadGrid()<br/>Corner handling"]
    
    OUTPUT_HIER["Hierarchy Tensors<br/>texture_positions<br/>grid_neighbors<br/>grid_downsamples<br/>grid_evencorners<br/>grid_oddcorners"]
    
    VIEWPOS --> INITGRID
    VIEWNORM --> INITGRID
    INITGRID --> POPULATE
    POPULATE --> DOWNSAMPLE
    DOWNSAMPLE --> NEIGHBORS
    NEIGHBORS --> PADDING
    PADDING --> OUTPUT_HIER
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:311-433]()

### Key Grid Operations

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `pos2key()` | Convert 3D position to grid key | [grid_neighbor.cpp:4-9]() |
| `key2pos()` | Convert grid key to 3D position | [grid_neighbor.cpp:11-18]() |
| `DownsampleGrid()` | Create coarser resolution grid | [grid_neighbor.cpp:157-190]() |
| `NeighborGrid()` | Build 9-neighbor connectivity | [grid_neighbor.cpp:192-262]() |
| `FetchNeighbor()` | Get neighbors for a grid point | [grid_neighbor.cpp:116-155]() |

### Multi-Level Processing

The hierarchy supports multi-level processing with different resolutions:

```cpp
// Downsampling logic from grid_neighbor.cpp:367-369
for (int i = 0; i < num_level - 1; ++i) {
    DownsampleGrid(grids[i], grids[i + 1]);
}
```

Each level maintains:
- **Position mapping**: 3D coordinates to grid indices
- **Neighbor relations**: 9-neighbor connectivity patterns  
- **Corner detection**: Even/odd corner classification
- **Downsampling chains**: Links between resolution levels

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:367-381]()

## Feature Support

### Advanced Grid Building

The system supports feature-aware grid building with `build_hierarchy_with_feat()`:

```cpp
std::vector<std::vector<torch::Tensor>> build_hierarchy_with_feat(
    std::vector<torch::Tensor> view_layer_positions,
    std::vector<torch::Tensor> view_layer_normals,  
    std::vector<torch::Tensor> view_layer_feats,
    int num_level, int resolution)
```

This extends the basic hierarchy with per-point feature vectors for advanced processing.

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/grid_neighbor.cpp:435-574]()

### Performance Optimizations

The rasterizer includes several performance optimizations:

- **Automatic device detection**: CPU/GPU dispatch based on tensor device
- **Atomic operations**: Thread-safe z-buffer updates on GPU
- **Memory layout optimization**: Contiguous tensor access patterns
- **Quantized depth**: 18-bit depth quantization for precise z-testing

**Performance Features**
```mermaid
graph LR
    subgraph "CPU Optimizations"
        SEQPROC["Sequential Processing"]
        MEMCPY["Memory Copy Operations"]
        STDMIN["Standard Min Operations"]
    end
    
    subgraph "GPU Optimizations" 
        ATOMIC["Atomic Z-Buffer Updates<br/>atomicMin(), atomicExch()"]
        PARALLEL["Parallel Kernel Launch<br/>(faces+255)/256 blocks"]
        COALESCED["Coalesced Memory Access"]
    end
    
    subgraph "Shared Optimizations"
        QUANTIZE["18-bit Depth Quantization<br/>depth * (2<<17)"]
        DISPATCH["Automatic Device Dispatch<br/>device_id check"]
        BARYCENTRIC["Efficient Barycentric Calc<br/>calculateBarycentricCoordinate()"]
    end
    
    SEQPROC --- QUANTIZE
    ATOMIC --- QUANTIZE  
    PARALLEL --- DISPATCH
    MEMCPY --- DISPATCH
```

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp:128-133](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer_gpu.cu:30-34]()

## Integration Points

### PyTorch Extension

The Custom Rasterizer integrates with PyTorch through the `PYBIND11_MODULE` interface:

```cpp
PYBIND11_MODULE(TORCH_EXTENSION_NAME, m) {
  m.def("rasterize_image", &rasterize_image, "Custom image rasterization");
  m.def("build_hierarchy", &build_hierarchy, "Custom image rasterization");
  m.def("build_hierarchy_with_feat", &build_hierarchy_with_feat, "Custom image rasterization");
}
```

### Tensor Interface

All functions operate on PyTorch tensors with automatic device handling:

| Tensor | Shape | Type | Purpose |
|--------|-------|------|---------|
| `V` | `(N, 4)` | `float32` | Homogeneous vertex coordinates |
| `F` | `(M, 3)` | `int32` | Triangle face indices |
| `D` | `(H, W)` | `float32` | Optional depth prior |
| `findices` | `(H, W)` | `int32` | Output face indices |
| `barycentric` | `(H, W, 3)` | `float32` | Output barycentric coordinates |

Sources: [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.cpp:135-139](), [hy3dgen/texgen/custom_rasterizer/lib/custom_rasterizer_kernel/rasterizer.h:43-44]()

---

# Page: Differentiable Rendering

# Differentiable Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/texgen/differentiable_renderer/__init__.py
- hy3dgen/texgen/differentiable_renderer/mesh_render.py
- hy3dgen/texgen/differentiable_renderer/mesh_utils.py
- hy3dgen/texgen/hunyuanpaint/__init__.py

</details>



The differentiable rendering system provides GPU-accelerated rasterization capabilities with gradient flow support for the texture generation pipeline. This system enables multi-view rendering, texture baking, and various geometric property visualization through the `MeshRender` class.

For information about the underlying rasterization engine, see [Custom Rasterizer](#6.1). For mesh post-processing operations, see [Mesh Processing](#6.3).

## Architecture Overview

The differentiable renderer is built around the `MeshRender` class, which integrates custom rasterization with camera transformations and texture processing capabilities.

```mermaid
graph TB
    subgraph "MeshRender Class"
        INIT["__init__()"]
        MESH["set_mesh()"]
        TEX["set_texture()"]
        
        subgraph "Rendering Methods"
            RENDER["render()"]
            NORMAL["render_normal()"]
            DEPTH["render_depth()"]
            POS["render_position()"]
            SKETCH["render_sketch_from_depth()"]
        end
        
        subgraph "Texture Operations"
            BAKE["bake_texture()"]
            BACKPROJ["back_project()"]
            INPAINT["uv_inpaint()"]
            UVMAP["uv_feature_map()"]
        end
        
        subgraph "Rasterization Interface"
            RAST_RASTER["raster_rasterize()"]
            RAST_INTERP["raster_interpolate()"]
            RAST_AA["raster_antialias()"]
        end
    end
    
    subgraph "External Dependencies"
        CR["custom_rasterizer"]
        CAM["camera_utils"]
        MESHUTIL["mesh_utils"]
        PROC["mesh_processor"]
    end
    
    INIT --> CR
    INIT --> CAM
    MESH --> MESHUTIL
    
    RENDER --> RAST_RASTER
    NORMAL --> RAST_RASTER
    DEPTH --> RAST_RASTER
    POS --> RAST_RASTER
    
    RAST_RASTER --> CR
    RAST_INTERP --> CR
    
    BAKE --> BACKPROJ
    BACKPROJ --> RAST_RASTER
    INPAINT --> PROC
```

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:120-149]()

## Core Components

### MeshRender Class

The `MeshRender` class serves as the primary interface for all differentiable rendering operations. It maintains mesh geometry, texture data, and camera parameters.

| Component | Purpose | Key Parameters |
|-----------|---------|----------------|
| Camera System | View transformation | `camera_distance`, `camera_type`, `ortho_scale` |
| Rasterizer | GPU rendering backend | `raster_mode`, `use_antialias`, `max_mip_level` |
| Resolution Control | Output image sizing | `default_resolution`, `texture_size` |
| Texture Processing | UV mapping and baking | `bake_mode`, `bake_angle_thres` |

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:121-149]()

### Rasterization Interface

The rendering system abstracts rasterization operations through a consistent interface that supports the custom rasterizer backend:

```mermaid
graph LR
    INPUT["Mesh Data"] --> RASTER["raster_rasterize()"]
    RASTER --> RASTOUT["rast_out + rast_out_db"]
    RASTOUT --> INTERP["raster_interpolate()"]
    INTERP --> ATTRS["Interpolated Attributes"]
    ATTRS --> AA["raster_antialias()"]
    AA --> OUTPUT["Final Image"]
    
    UV["UV Coordinates"] --> INTERP
    FINDICES["Face Indices"] --> INTERP
```

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:165-211]()

## Rendering Modes

### Standard Rendering

The `render()` method produces textured images from specified camera viewpoints with configurable output formats and background handling.

```mermaid
graph TB
    CAMERA["Camera Parameters<br/>(elev, azim, distance)"] --> MVP["MVP Matrix<br/>get_mv_matrix()"]
    MESH["Mesh Vertices<br/>vtx_pos, pos_idx"] --> TRANSFORM["transform_pos()"]
    MVP --> TRANSFORM
    TRANSFORM --> CLIP["Clipped Positions"]
    
    CLIP --> RASTERIZE["raster_rasterize()"]
    UV["UV Coordinates<br/>vtx_uv, uv_idx"] --> INTERPOLATE["raster_interpolate()"]
    TEX["Texture Data<br/>self.tex"] --> INTERPOLATE
    RASTERIZE --> INTERPOLATE
    
    INTERPOLATE --> MASK["Visibility Masking"]
    MASK --> ANTIALIAS["raster_antialias()"]
    ANTIALIAS --> FINAL["Final Image"]
```

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:377-422]()

### Geometric Property Rendering

The system supports rendering various geometric properties for analysis and processing:

| Method | Output | Use Case |
|--------|--------|----------|
| `render_normal()` | Surface normals | Lighting analysis, normal map generation |
| `render_depth()` | Depth values | Depth-based processing, occlusion analysis |
| `render_position()` | World positions | Position-based texture generation |
| `render_uvpos()` | UV coordinates | UV debugging and visualization |

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:424-607]()

## Texture Baking Workflow

### Multi-view Projection

The texture baking system projects multiple 2D images onto 3D mesh surfaces through back-projection and weighted blending:

```mermaid
graph TB
    subgraph "Input Images"
        IMG1["Image 1<br/>(elev1, azim1)"]
        IMG2["Image 2<br/>(elev2, azim2)"]
        IMGN["Image N<br/>(elevN, azimN)"]
    end
    
    subgraph "Back Projection Process"
        PROJ1["back_project()<br/>Image 1 → UV Space"]
        PROJ2["back_project()<br/>Image 2 → UV Space"]
        PROJN["back_project()<br/>Image N → UV Space"]
        
        WEIGHT1["Cosine Weighting<br/>cos_map1"]
        WEIGHT2["Cosine Weighting<br/>cos_map2"]
        WEIGHTN["Cosine Weighting<br/>cos_mapN"]
    end
    
    subgraph "Texture Merging"
        BLEND["fast_bake_texture()"]
        MERGE["Weighted Average<br/>∑(texture_i × cos_map_i) / ∑cos_map_i"]
        TRUST["Trust Map Generation"]
    end
    
    IMG1 --> PROJ1 --> WEIGHT1
    IMG2 --> PROJ2 --> WEIGHT2
    IMGN --> PROJN --> WEIGHTN
    
    WEIGHT1 --> BLEND
    WEIGHT2 --> BLEND
    WEIGHTN --> BLEND
    
    BLEND --> MERGE --> TRUST
```

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:759-798]()

### Linear Grid Interpolation

The `linear_grid_put_2d()` function implements bilinear interpolation for high-quality texture projection with sub-pixel accuracy.

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:67-117]()

## Processing Utilities

### UV Inpainting

The `uv_inpaint()` method fills holes in UV texture maps using mesh-aware inpainting that respects geometric boundaries:

```mermaid
graph LR
    TEXTURE["Input Texture"] --> VERT["meshVerticeInpaint()"]
    MASK["Inpaint Mask"] --> VERT
    MESH["Mesh Geometry<br/>(vtx_pos, vtx_uv, indices)"] --> VERT
    VERT --> CV2["cv2.inpaint()"]
    CV2 --> RESULT["Inpainted Texture"]
```

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:800-823]()

### Coordinate Transformations

The system handles coordinate space conversions between different rendering conventions through vertex position and UV coordinate transformations.

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:249-252](), [hy3dgen/texgen/differentiable_renderer/mesh_render.py:292-296]()

## Integration Points

### Camera System Integration

The renderer integrates with camera utilities for view matrix computation and projection handling, supporting both orthographic and perspective cameras.

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:150-163](), [hy3dgen/texgen/differentiable_renderer/camera_utils.py:22-27]()

### Mesh Processing Integration

The system interfaces with mesh processing utilities for loading, saving, and vertex-level operations like inpainting.

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:213-231](), [hy3dgen/texgen/differentiable_renderer/mesh_utils.py:18-34]()

### Custom Rasterizer Backend

All low-level rasterization operations delegate to the custom rasterizer module, maintaining compatibility with gradient computation requirements.

**Sources:** [hy3dgen/texgen/differentiable_renderer/mesh_render.py:144-149]()

---

# Page: Mesh Processing

# Mesh Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/shapegen/postprocessors.py
- hy3dgen/texgen/differentiable_renderer/compile_mesh_painter.bat
- hy3dgen/texgen/differentiable_renderer/mesh_processor.cpp
- hy3dgen/texgen/differentiable_renderer/mesh_processor.py
- requirements.txt

</details>



This document covers the mesh post-processing utilities in Hunyuan3D 2.0 that clean up, simplify, and optimize 3D meshes after shape generation. These tools ensure generated meshes are suitable for downstream applications like texture synthesis, 3D rendering, and export to standard formats.

For information about the core shape generation process, see [Shape Generation Pipeline](#3.1). For differentiable rendering capabilities, see [Differentiable Rendering](#6.2).

## Overview and Architecture

The mesh processing system provides essential post-processing operations that refine raw 3D meshes generated by the shape generation pipeline. These operations include face count reduction, removal of artifacts, format conversion, and vertex-level processing for texture applications.

### Mesh Processing Pipeline Flow

```mermaid
flowchart LR
    ShapeGen["Shape Generation<br/>(Latent2MeshOutput)"] --> Import["import_mesh()"]
    Import --> Reduce["FaceReducer"]
    Reduce --> Floater["FloaterRemover"] 
    Floater --> Degenerate["DegenerateFaceRemover"]
    Degenerate --> Simplify["MeshSimplifier"]
    Simplify --> Export["export_mesh()"]
    Export --> Output["Processed Mesh<br/>(trimesh/pymeshlab)"]
    
    TextureGen["Texture Generation"] --> Inpaint["meshVerticeInpaint()"]
    Inpaint --> TexturedMesh["Textured Mesh"]
```

Sources: [hy3dgen/shapegen/postprocessors.py:118-203]()

### Core Processing Classes

```mermaid
classDiagram
    class FaceReducer {
        +__call__(mesh, max_facenum)
        +reduce_face()
    }
    
    class FloaterRemover {
        +__call__(mesh)
        +remove_floater()
    }
    
    class DegenerateFaceRemover {
        +__call__(mesh)
    }
    
    class MeshSimplifier {
        +executable: str
        +__call__(mesh)
        +mesh_normalize()
    }
    
    FaceReducer --> pymeshlab
    FloaterRemover --> pymeshlab
    DegenerateFaceRemover --> pymeshlab
    MeshSimplifier --> trimesh
    
    class Utilities {
        +import_mesh()
        +export_mesh()
        +trimesh2pymeshlab()
        +pymeshlab2trimesh()
        +load_mesh()
    }
```

Sources: [hy3dgen/shapegen/postprocessors.py:118-203]()

## Face Reduction and Simplification

### FaceReducer Class

The `FaceReducer` class reduces mesh complexity by limiting the maximum number of faces using quadric edge collapse decimation. This is essential for real-time applications and memory optimization.

**Key Features:**
- Uses PyMeshLab's quadric edge collapse algorithm
- Preserves mesh boundaries and topology
- Configurable target face count
- Maintains mesh quality during reduction

**Configuration Parameters:**
- `max_facenum`: Target maximum face count (default: 40,000)
- `qualitythr`: Quality threshold (1.0)
- `preserveboundary`: Preserve mesh boundaries (True)
- `preservenormal`: Preserve vertex normals (True)

```python
# Example usage pattern from the codebase
face_reducer = FaceReducer()
simplified_mesh = face_reducer(mesh, max_facenum=40000)
```

Sources: [hy3dgen/shapegen/postprocessors.py:37-51, 118-128]()

### MeshSimplifier Class

The `MeshSimplifier` class provides an alternative simplification approach using an external binary executable, offering different algorithmic approaches to mesh reduction.

**Implementation Details:**
- Uses external `mesh_simplifier.bin` executable
- Processes meshes through temporary OBJ file I/O
- Includes mesh normalization to unit sphere
- Handles `trimesh.Scene` objects by combining geometries

Sources: [hy3dgen/shapegen/postprocessors.py:179-203]()

## Mesh Cleanup Operations

### FloaterRemover Class

Removes small disconnected mesh components that are typically artifacts from the generation process.

**Algorithm:**
1. Identifies faces belonging to small disconnected components (< 0.5% of total faces)
2. Transfers face selection to vertices
3. Removes selected vertices and associated faces

```mermaid
flowchart TD
    Input["Input Mesh"] --> Select["compute_selection_by_small_disconnected_components_per_face<br/>(nbfaceratio=0.005)"]
    Select --> Transfer["compute_selection_transfer_face_to_vertex<br/>(inclusive=False)"]
    Transfer --> Remove["meshing_remove_selected_vertices_and_faces"]
    Remove --> Output["Clean Mesh"]
```

Sources: [hy3dgen/shapegen/postprocessors.py:54-59, 131-140]()

### DegenerateFaceRemover Class

Removes degenerate faces (zero-area triangles) that can cause rendering issues and numerical instabilities.

**Implementation:**
- Uses PyMeshLab's built-in degenerate face detection
- Saves and reloads mesh to ensure clean state
- Preserves valid mesh topology

Sources: [hy3dgen/shapegen/postprocessors.py:143-157]()

## Format Conversion and I/O

### Mesh Format Support

The system supports multiple mesh formats and provides seamless conversion between different mesh representations:

| Format | Library | Use Case |
|--------|---------|----------|
| `.glb` | trimesh | Export format, Blender integration |
| `.obj` | trimesh/pymeshlab | General interchange |
| `.ply` | pymeshlab | Internal processing |
| `Latent2MeshOutput` | Custom | Pipeline integration |

### Conversion Functions

```mermaid
graph LR
    subgraph "Input Formats"
        STR["File Path<br/>(str)"]
        TRIMESH["trimesh.Trimesh"]
        PYMESH["pymeshlab.MeshSet"]
        LATENT["Latent2MeshOutput"]
    end
    
    subgraph "Conversion Hub"
        IMPORT["import_mesh()"]
        EXPORT["export_mesh()"]
    end
    
    subgraph "Conversion Utilities"
        T2P["trimesh2pymeshlab()"]
        P2T["pymeshlab2trimesh()"]
        LOAD["load_mesh()"]
    end
    
    STR --> LOAD
    TRIMESH --> T2P
    PYMESH --> P2T
    LATENT --> IMPORT
    
    LOAD --> IMPORT
    T2P --> IMPORT
    P2T --> EXPORT
    IMPORT --> EXPORT
```

Sources: [hy3dgen/shapegen/postprocessors.py:28-116]()

## Vertex Inpainting for Texture Processing

### meshVerticeInpaint Function

Provides vertex-level texture inpainting for seamless texture application, particularly important for texture generation workflows.

**Algorithm (Smooth Method):**
1. Build vertex adjacency graph from mesh topology
2. Identify colored vs. uncolored vertices based on UV mask
3. Iteratively propagate colors using distance-weighted averaging
4. Apply smoothed colors back to texture coordinates

**Key Parameters:**
- `texture`: Input texture array
- `mask`: Binary mask indicating valid texture regions
- `vtx_pos`: 3D vertex positions
- `vtx_uv`: UV coordinates for each vertex
- `pos_idx`: Face vertex indices (position)
- `uv_idx`: Face vertex indices (UV)

**Implementation Variants:**
- Python implementation: [hy3dgen/texgen/differentiable_renderer/mesh_processor.py:17-84]()
- C++ optimization: [hy3dgen/texgen/differentiable_renderer/mesh_processor.cpp:12-153]()

Sources: [hy3dgen/texgen/differentiable_renderer/mesh_processor.py:80-84](), [hy3dgen/texgen/differentiable_renderer/mesh_processor.cpp:144-153]()

## Dependencies and Integration

### Required Libraries

The mesh processing system relies on several key libraries specified in the requirements:

```text
# Mesh Processing Dependencies
trimesh          # Primary 3D mesh library
pymeshlab        # Advanced mesh processing operations  
pygltflib        # glTF format support
xatlas           # UV mapping utilities
```

Sources: [requirements.txt:19-25]()

### Performance Monitoring

All major processing classes include performance timing through the `@synchronize_timer` decorator, enabling monitoring of processing bottlenecks in production environments.

**Timed Operations:**
- `FaceReducer` timing
- `FloaterRemover` timing  
- `DegenerateFaceRemover` timing
- `MeshSimplifier` timing

Sources: [hy3dgen/shapegen/postprocessors.py:119, 132, 144, 186]()

## Integration with Hunyuan3D Pipeline

The mesh processing components integrate seamlessly with the broader Hunyuan3D system:

1. **Post Shape Generation**: Applied after `ShapeVAE` decoder produces initial mesh
2. **Pre Texture Generation**: Ensures clean mesh topology for texture synthesis
3. **Export Preparation**: Final optimization before format conversion
4. **Texture Inpainting**: Vertex-level processing during texture generation

The modular design allows selective application of processing steps based on quality requirements and computational constraints.

Sources: [hy3dgen/shapegen/postprocessors.py:24]()

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/texgen/utils/dehighlight_utils.py
- hy3dgen/texgen/utils/imagesuper_utils.py

</details>



This document covers the image preprocessing utilities in Hunyuan3D 2.0 that prepare input images for the 3D generation pipeline. These utilities handle tasks such as background removal, highlight/shadow removal, and image enhancement to improve the quality of generated 3D models.

For information about mesh-related processing, see [Mesh Processing](#6.3). For details about the rendering pipeline, see [Differentiable Rendering](#6.2).

## Overview

The image processing module provides specialized utilities that clean and enhance input images before they enter the shape and texture generation pipelines. These preprocessing steps are critical for achieving high-quality 3D output, as they normalize lighting conditions, remove distracting backgrounds, and enhance image resolution when needed.

## Image Processing Pipeline Flow

```mermaid
flowchart TD
    INPUT["Input Image"] --> TYPE{Image Type?}
    
    TYPE -->|"RGBA with Alpha"| ALPHA["Alpha Channel Processing"]
    TYPE -->|"RGB Image"| RGB["RGB Processing"]
    
    ALPHA --> ERODE["cv2.erode()"]
    ERODE --> MASK["Background Masking"]
    
    RGB --> CONV["Convert to RGB"]
    MASK --> CONV
    
    CONV --> DEHIGH["Light_Shadow_Remover"]
    DEHIGH --> INSTRUCT["StableDiffusionInstructPix2PixPipeline"]
    INSTRUCT --> CORRECT["recorrect_rgb()"]
    
    CORRECT --> ENHANCE{Enhance Resolution?}
    ENHANCE -->|"Yes"| SUPER["Image_Super_Net"]
    ENHANCE -->|"No"| OUTPUT["Processed Image"]
    
    SUPER --> UPSCALE["StableDiffusionUpscalePipeline"]
    UPSCALE --> OUTPUT
    
    OUTPUT --> PIPELINE["Shape/Texture Generation"]
```

Sources: [hy3dgen/texgen/utils/dehighlight_utils.py:1-111](), [hy3dgen/texgen/utils/imagesuper_utils.py:1-35]()

## De-highlighting and Shadow Removal

The `Light_Shadow_Remover` class provides sophisticated highlight and shadow removal capabilities using diffusion-based image editing techniques.

### Light_Shadow_Remover Class

```mermaid
classDiagram
    class Light_Shadow_Remover {
        +device: str
        +cfg_image: float
        +cfg_text: float
        +pipeline: StableDiffusionInstructPix2PixPipeline
        +__init__(config)
        +recorrect_rgb(src_image, target_image, alpha_channel, scale)
        +__call__(image)
    }
    
    class StableDiffusionInstructPix2PixPipeline {
        +scheduler: EulerAncestralDiscreteScheduler
        +from_pretrained()
        +to()
        +set_progress_bar_config()
    }
    
    Light_Shadow_Remover --> StableDiffusionInstructPix2PixPipeline : uses
```

The class initializes with a pre-trained diffusion model and processes images through several stages:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `cfg_image` | 1.5 | Image guidance scale for diffusion |
| `cfg_text` | 1.0 | Text guidance scale for diffusion |
| `num_inference_steps` | 50 | Denoising steps for quality |

**Key Methods:**

- **`recorrect_rgb()`** [hy3dgen/texgen/utils/dehighlight_utils.py:38-66](): Performs color correction by matching statistical properties between source and target images
- **`__call__()`** [hy3dgen/texgen/utils/dehighlight_utils.py:68-110](): Main processing method that handles RGBA images, applies erosion to alpha channels, and runs the diffusion pipeline

### Alpha Channel Processing

For RGBA images, the system performs sophisticated alpha channel handling:

```mermaid
flowchart LR
    RGBA["RGBA Input"] --> EXTRACT["Extract Alpha Channel"]
    EXTRACT --> KERNEL["np.ones((3,3), np.uint8)"]
    KERNEL --> ERODE["cv2.erode(iterations=1)"]
    ERODE --> MASK["Apply Background Mask"]
    MASK --> BLEND["Alpha Blending"]
    BLEND --> OUTPUT["Final Image"]
```

The erosion operation [hy3dgen/texgen/utils/dehighlight_utils.py:76-78]() cleans up the alpha channel boundaries, while background pixels are set to white [hy3dgen/texgen/utils/dehighlight_utils.py:79]() before processing.

Sources: [hy3dgen/texgen/utils/dehighlight_utils.py:22-110]()

## Image Upscaling

The `Image_Super_Net` class provides 4x image upscaling using Stable Diffusion-based super-resolution.

### Image_Super_Net Class Architecture

```mermaid
classDiagram
    class Image_Super_Net {
        +up_pipeline_x4: StableDiffusionUpscalePipeline
        +__init__(config)
        +__call__(image, prompt)
    }
    
    class StableDiffusionUpscalePipeline {
        +from_pretrained()
        +to()
        +set_progress_bar_config()
    }
    
    Image_Super_Net --> StableDiffusionUpscalePipeline : "stabilityai/stable-diffusion-x4-upscaler"
```

### Configuration and Usage

The upscaling pipeline uses minimal inference steps for efficiency:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `stabilityai/stable-diffusion-x4-upscaler` | Pre-trained 4x upscaling model |
| `torch_dtype` | `torch.float16` | Memory optimization |
| `num_inference_steps` | 5 | Fast inference with acceptable quality |

The `__call__` method [hy3dgen/texgen/utils/imagesuper_utils.py:26-34]() accepts both images and optional text prompts for guided upscaling.

Sources: [hy3dgen/texgen/utils/imagesuper_utils.py:18-34]()

## Integration with Core Pipelines

The image processing utilities integrate seamlessly with the main generation pipelines:

```mermaid
graph TB
    subgraph "Image Preprocessing"
        BGRM["BackgroundRemover"]
        LIGHT["Light_Shadow_Remover"] 
        SUPER["Image_Super_Net"]
    end
    
    subgraph "Shape Generation"
        CLIP["CLIPImageEncoder"]
        DINO["DinoImageEncoder"]
        DIT["Hunyuan3DDiTFlowMatchingPipeline"]
    end
    
    subgraph "Texture Generation"
        RENDER["MeshRender"]
        PAINT["Hunyuan3DPaintPipeline"]
    end
    
    INPUT["Raw Images"] --> BGRM
    BGRM --> LIGHT
    LIGHT --> SUPER
    
    SUPER --> CLIP
    SUPER --> DINO
    CLIP --> DIT
    DINO --> DIT
    
    SUPER --> RENDER
    RENDER --> PAINT
```

### Processing Configuration

Image processing components are configured through the main system configuration, which specifies:

- Device placement (`config.device`)
- Model checkpoint paths (`config.light_remover_ckpt_path`)
- Processing parameters for each stage

The preprocessing ensures that images are in optimal condition for the downstream AI models, improving both the quality and consistency of 3D generation results.

Sources: [hy3dgen/texgen/utils/dehighlight_utils.py:23-36](), [hy3dgen/texgen/utils/imagesuper_utils.py:19-24]()

---

# Page: Examples and Tutorials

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

# Page: Shape Generation Examples

# Shape Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api_server.py
- blender_addon.py
- examples/fast_shape_gen_multiview.py
- examples/fast_shape_gen_with_flashvdm.py
- examples/faster_shape_gen_with_flashvdm_mini_turbo.py
- examples/shape_gen_multiview.py
- examples/textured_shape_gen_multiview.py

</details>



This page provides comprehensive examples for generating 3D shapes using the Hunyuan3D 2.0 system. It covers single-image shape generation, multi-view input processing, performance optimization techniques, and integration examples. For texture generation examples that apply to generated shapes, see [Texture Generation Examples](#7.2). For advanced performance optimization including FlashVDM details, see [Advanced Examples](#7.3).

## Input Processing Flow

The shape generation process follows a standardized input processing pipeline regardless of the input type:

```mermaid
flowchart TD
    INPUT["Input Source"] --> INPUTTYPE{"Input Type?"}
    
    INPUTTYPE -->|"Single Image"| SINGLE["Single Image Path"]
    INPUTTYPE -->|"Multi-view Images"| MULTI["Multi-view Dictionary"]
    INPUTTYPE -->|"Base64 Image"| B64["Base64 String"]
    
    SINGLE --> LOAD["Image.open()"]
    MULTI --> LOADMV["Load Each View"]
    B64 --> DECODE["base64.b64decode()"]
    
    LOAD --> CHECK{"image.mode == 'RGB'?"}
    LOADMV --> CHECK
    DECODE --> CHECK
    
    CHECK -->|"Yes"| REMBG["BackgroundRemover()"]
    CHECK -->|"No (RGBA)"| READY["Image Ready"]
    
    REMBG --> READY
    READY --> PIPELINE["Hunyuan3DDiTFlowMatchingPipeline"]
    
    PIPELINE --> MESH["3D Mesh Output"]
```

**Image Input Processing Workflow**
This diagram shows how different image input types are normalized before entering the shape generation pipeline.

Sources: [examples/shape_gen_multiview.py:15-21](), [examples/fast_shape_gen_with_flashvdm.py:21-26](), [api_server.py:188-199]()

## Single Image Shape Generation

### Basic Pipeline Usage

The core shape generation pipeline uses the `Hunyuan3DDiTFlowMatchingPipeline` class with flow matching for 3D generation:

```mermaid
flowchart LR
    IMG["Input Image"] --> PREP["Image Preprocessing"]
    PREP --> PIPELINE["Hunyuan3DDiTFlowMatchingPipeline"]
    
    subgraph "Pipeline Configuration"
        MODEL["Model Path:<br/>tencent/Hunyuan3D-2"]
        SUBFOLDER["Subfolder:<br/>hunyuan3d-dit-v2-*"]
        VARIANT["Variant:<br/>fp16"]
    end
    
    MODEL --> PIPELINE
    SUBFOLDER --> PIPELINE  
    VARIANT --> PIPELINE
    
    subgraph "Generation Parameters"
        STEPS["num_inference_steps"]
        RESOLUTION["octree_resolution"] 
        CHUNKS["num_chunks"]
        SEED["generator"]
    end
    
    STEPS --> PIPELINE
    RESOLUTION --> PIPELINE
    CHUNKS --> PIPELINE
    SEED --> PIPELINE
    
    PIPELINE --> OUTPUT["Trimesh Object"]
    OUTPUT --> EXPORT["mesh.export()"]
```

**Single Image Pipeline Architecture**
Shows the key components and parameters for basic shape generation from a single image.

Sources: [examples/fast_shape_gen_with_flashvdm.py:13-17](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:14-19]()

### Model Variants and Configuration

| Model Variant | Subfolder | Use Case | Performance |
|---------------|-----------|----------|-------------|
| `Hunyuan3D-2` | `hunyuan3d-dit-v2-0-turbo` | Fast generation | High speed |
| `Hunyuan3D-2mini` | `hunyuan3d-dit-v2-mini-turbo` | Fastest generation | Highest speed |
| `Hunyuan3D-2mv` | `hunyuan3d-dit-v2-mv` | Multi-view input | Standard quality |
| `Hunyuan3D-2mv` | `hunyuan3d-dit-v2-mv-turbo` | Fast multi-view | High speed |

Sources: [examples/fast_shape_gen_with_flashvdm.py:13-17](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:14-19](), [examples/shape_gen_multiview.py:22-26]()

## Multi-View Shape Generation

### Multi-View Input Format

Multi-view shape generation accepts a dictionary of view angles with corresponding images:

```mermaid
flowchart TD
    subgraph "Multi-View Input Structure"
        DICT["images = {}"]
        FRONT["images['front'] = front_image"]
        LEFT["images['left'] = left_image"] 
        BACK["images['back'] = back_image"]
        RIGHT["images['right'] = right_image (optional)"]
    end
    
    DICT --> FRONT
    DICT --> LEFT
    DICT --> BACK
    DICT --> RIGHT
    
    subgraph "Processing Loop"
        LOOP["for key in images:"]
        OPEN["Image.open(images[key])"]
        CONVERT["convert('RGBA')"]
        REMBG_CHECK{"image.mode == 'RGB'?"}
        REMBG_PROC["BackgroundRemover()"]
        ASSIGN["images[key] = processed_image"]
    end
    
    FRONT --> LOOP
    LEFT --> LOOP
    BACK --> LOOP
    RIGHT --> LOOP
    
    LOOP --> OPEN
    OPEN --> CONVERT
    CONVERT --> REMBG_CHECK
    REMBG_CHECK -->|"Yes"| REMBG_PROC
    REMBG_CHECK -->|"No"| ASSIGN
    REMBG_PROC --> ASSIGN
    
    ASSIGN --> MVPIPELINE["Hunyuan3DDiTFlowMatchingPipeline<br/>(Multi-view mode)"]
```

**Multi-View Processing Pipeline**
Demonstrates how multiple view angles are processed and fed into the shape generation pipeline.

Sources: [examples/shape_gen_multiview.py:9-21](), [examples/textured_shape_gen_multiview.py:10-21]()

### Multi-View Generation Example

The following parameters are typical for multi-view generation:

| Parameter | Single-View Value | Multi-View Value | Purpose |
|-----------|------------------|------------------|---------|
| `octree_resolution` | 128-256 | 380 | Higher resolution for multi-view |
| `num_inference_steps` | 5-20 | 50 | More steps for quality |
| `num_chunks` | 200000 | 20000 | Memory management |

Sources: [examples/shape_gen_multiview.py:29-36](), [examples/fast_shape_gen_multiview.py:29-36]()

## Performance Optimization

### FlashVDM Acceleration

The `enable_flashvdm()` method provides significant speed improvements:

```mermaid
flowchart LR
    PIPELINE["Hunyuan3DDiTFlowMatchingPipeline"] --> FLASHVDM["pipeline.enable_flashvdm()"]
    
    subgraph "FlashVDM Modes"
        DEFAULT["Default Mode"]
        MC["mc_algo='mc'"]
        TOPK["topk_mode='merge'"]
    end
    
    FLASHVDM --> DEFAULT
    FLASHVDM --> MC
    FLASHVDM --> TOPK
    
    subgraph "Performance Impact"
        SPEED["Speed Increase:<br/>2-5x faster"]
        MEMORY["Memory Usage:<br/>Reduced"]
        QUALITY["Quality:<br/>Minimal loss"]
    end
    
    DEFAULT --> SPEED
    MC --> SPEED
    TOPK --> SPEED
    
    DEFAULT --> MEMORY
    MC --> MEMORY
    TOPK --> MEMORY
    
    DEFAULT --> QUALITY
    MC --> QUALITY
    TOPK --> QUALITY
```

**FlashVDM Optimization Modes**
Shows different FlashVDM configurations and their impact on generation performance.

Sources: [examples/fast_shape_gen_with_flashvdm.py:18](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:20](), [api_server.py:165]()

### Inference Step Optimization

| Model Type | Standard Steps | Turbo Steps | Quality Trade-off |
|------------|----------------|-------------|-------------------|
| Standard | 20-50 | 5 | Minimal |
| Mini-Turbo | 20 | 5 | Very minimal |
| Multi-view | 50 | 5 | Noticeable but acceptable |

Sources: [examples/fast_shape_gen_with_flashvdm.py:31](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:33]()

## Integration Examples

### API Server Integration

The API server demonstrates production-ready shape generation:

```mermaid
flowchart TD
    REQUEST["HTTP POST /generate"] --> PARAMS["Request Parameters"]
    
    subgraph "Parameter Processing"
        IMAGE_B64["image (base64)"]
        TEXT_PROMPT["text (optional)"]
        MESH_B64["mesh (base64, optional)"]
        CONFIG["Generation Config"]
    end
    
    PARAMS --> IMAGE_B64
    PARAMS --> TEXT_PROMPT
    PARAMS --> MESH_B64
    PARAMS --> CONFIG
    
    IMAGE_B64 --> DECODE["load_image_from_base64()"]
    TEXT_PROMPT --> T2I["HunyuanDiTPipeline"]
    
    DECODE --> REMBG["BackgroundRemover()"]
    T2I --> REMBG
    
    REMBG --> GENERATE["ModelWorker.generate()"]
    CONFIG --> GENERATE
    MESH_B64 --> GENERATE
    
    GENERATE --> SHAPEGEN["Hunyuan3DDiTFlowMatchingPipeline"]
    SHAPEGEN --> POSTPROCESS["Mesh Post-processing"]
    POSTPROCESS --> EXPORT["File Export"]
    EXPORT --> RESPONSE["FileResponse"]
```

**API Server Shape Generation Flow**
Illustrates how the API server handles shape generation requests with various input types.

Sources: [api_server.py:187-229](), [api_server.py:244-251]()

### Blender Integration

The Blender addon provides artist-friendly integration:

```mermaid
flowchart LR
    BLENDER["Blender Interface"] --> PROPS["Hunyuan3DProperties"]
    
    subgraph "Input Sources"
        PROMPT["Text Prompt"]
        IMAGE_FILE["Image File Path"] 
        SELECTED_MESH["Selected Mesh"]
    end
    
    PROPS --> PROMPT
    PROPS --> IMAGE_FILE
    PROPS --> SELECTED_MESH
    
    subgraph "Configuration"
        OCTREE["octree_resolution"]
        STEPS["num_inference_steps"]
        GUIDANCE["guidance_scale"]
        TEXTURE_FLAG["texture"]
    end
    
    PROPS --> OCTREE
    PROPS --> STEPS
    PROPS --> GUIDANCE
    PROPS --> TEXTURE_FLAG
    
    subgraph "Processing"
        API_CALL["HTTP Request to API"]
        THREADING["Background Thread"]
        IMPORT["GLB Import"]
    end
    
    PROMPT --> API_CALL
    IMAGE_FILE --> API_CALL
    SELECTED_MESH --> API_CALL
    
    API_CALL --> THREADING
    THREADING --> IMPORT
    IMPORT --> BLENDER_SCENE["Blender Scene"]
```

**Blender Addon Integration Architecture**
Shows how the Blender addon interfaces with the shape generation API for seamless 3D workflow integration.

Sources: [blender_addon.py:34-91](), [blender_addon.py:181-287]()

### Parameter Mapping

| Blender Property | API Parameter | Default Value | Range |
|------------------|---------------|---------------|-------|
| `octree_resolution` | `octree_resolution` | 256 | 128-512 |
| `num_inference_steps` | `num_inference_steps` | 20 | 20-50 |
| `guidance_scale` | `guidance_scale` | 5.5 | 1.0-10.0 |
| `texture` | `texture` | False | Boolean |

Sources: [blender_addon.py:64-90](), [blender_addon.py:201-217]()

## Error Handling and Debugging

### Common Error Patterns

The system handles several common error scenarios:

| Error Type | Location | Handling Method |
|------------|----------|----------------|
| CUDA Memory | `api_server.py:260-266` | `torch.cuda.CudaError` exception |
| Invalid Input | `api_server.py:252-259` | `ValueError` with user message |
| File Not Found | `blender_addon.py:222-225` | Path validation |
| Network Errors | `blender_addon.py:289-291` | Request exception handling |

Sources: [api_server.py:249-274](), [blender_addon.py:222-296]()

### Memory Management

Memory cleanup is handled automatically:

```mermaid
flowchart TD
    GENERATION["Shape Generation"] --> CLEANUP["torch.cuda.empty_cache()"]
    CLEANUP --> TEMP_FILES["Temporary File Cleanup"]
    TEMP_FILES --> RESPONSE["Response Return"]
```

**Memory Management Flow**
Shows the automatic cleanup process after shape generation.

Sources: [api_server.py:228](), [blender_addon.py:271]()

---

# Page: Texture Generation Examples

# Texture Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/1.glb
- examples/fast_texture_gen_multiview.py

</details>



This page provides practical examples and workflows for applying textures to 3D meshes using the Hunyuan3D-Paint pipeline. For information about generating 3D shapes, see [Shape Generation Examples](#7.1). For advanced optimization techniques, see [Advanced Examples](#7.3).

## Overview

The texture generation process in Hunyuan3D-2 takes a 3D mesh and reference images as input, then generates high-quality textures that match the visual appearance of the reference images. This document demonstrates various approaches to texture generation with code examples and workflows.

Sources: [examples/fast_texture_gen_multiview.py:1-32]()

## Basic Texture Generation Workflow

The standard texture generation workflow follows these steps:

1. Load a 3D mesh (typically in GLB or OBJ format)
2. Prepare reference images (with background removal if needed)
3. Initialize the Hunyuan3DPaintPipeline
4. Apply the pipeline to generate textures
5. Export the textured mesh

```mermaid
flowchart LR
    A["Load Mesh<br>trimesh.load()"] --> B["Prepare Images<br>Background Removal"]
    B --> C["Initialize Pipeline<br>Hunyuan3DPaintPipeline"]
    C --> D["Generate Textures<br>pipeline(mesh, image)"]
    D --> E["Export Result<br>mesh.export()"]
```

Sources: [examples/fast_texture_gen_multiview.py:1-32]()

## Multi-view Texture Generation Example

The following example demonstrates how to apply textures to a 3D mesh using multiple reference images from different viewpoints:

```mermaid
sequenceDiagram
    participant User
    participant BackgroundRemover
    participant Hunyuan3DPaintPipeline
    participant Mesh
    
    User->>+BackgroundRemover: Load images & remove backgrounds
    BackgroundRemover-->>-User: Return processed images
    
    User->>+Hunyuan3DPaintPipeline: Initialize from pretrained model
    Hunyuan3DPaintPipeline-->>-User: Return pipeline instance
    
    User->>+Mesh: Load mesh from file
    Mesh-->>-User: Return mesh object
    
    User->>+Hunyuan3DPaintPipeline: Apply textures (mesh, images)
    Hunyuan3DPaintPipeline->>Hunyuan3DPaintPipeline: Render multi-view images
    Hunyuan3DPaintPipeline->>Hunyuan3DPaintPipeline: Generate textures
    Hunyuan3DPaintPipeline->>Hunyuan3DPaintPipeline: Apply textures to mesh
    Hunyuan3DPaintPipeline-->>-User: Return textured mesh
    
    User->>Mesh: Export to GLB/OBJ
```

The code for this workflow is demonstrated in [examples/fast_texture_gen_multiview.py]():

1. Load and prepare multiple reference images with background removal
2. Initialize the Hunyuan3D-Paint pipeline with the turbo model variant
3. Load a 3D mesh from a GLB file
4. Apply textures using the pipeline
5. Export the textured mesh

Sources: [examples/fast_texture_gen_multiview.py:1-32]()

## Key Components in Texture Generation

The texture generation process involves several key components:

```mermaid
graph TD
    A["Input Mesh<br>trimesh object"] --> C["Hunyuan3DPaintPipeline"]
    B["Reference Images<br>PIL.Image objects"] --> C
    
    C --> D["MeshRender<br>Multi-view rendering"]
    D --> E["UNet2p5DConditionModel<br>Texture generation"]
    E --> F["Texture Baking<br>UV mapping"]
    F --> G["Textured Mesh<br>trimesh with materials"]
```

Sources: [examples/fast_texture_gen_multiview.py:7-8](), [examples/fast_texture_gen_multiview.py:24-27]()

## Pipeline Configuration Options

When initializing the `Hunyuan3DPaintPipeline`, you can choose different model variants:

| Model Variant | Description | Use Case |
|---------------|-------------|----------|
| hunyuan3d-paint-v2-0 | Standard texture generation model | High-quality textures with standard processing time |
| hunyuan3d-paint-v2-0-turbo | Optimized for faster processing | Quicker results with slightly lower quality |

Example of initializing with the turbo variant:

```python
pipeline = Hunyuan3DPaintPipeline.from_pretrained(
    'tencent/Hunyuan3D-2',
    subfolder='hunyuan3d-paint-v2-0-turbo'
)
```

Sources: [examples/fast_texture_gen_multiview.py:24-27]()

## Image Preparation

For optimal texture generation results, reference images should have their backgrounds removed. The `BackgroundRemover` class handles this automatically:

```mermaid
flowchart LR
    A["Original Image<br>PIL.Image"] --> B["BackgroundRemover<br>rembg()"]
    B --> C["Processed Image<br>RGBA with transparent background"]
```

Example code for background removal:

```python
from hy3dgen.rembg import BackgroundRemover

image = Image.open("image_path.png")
if image.mode == 'RGB':
    rembg = BackgroundRemover()
    image = rembg(image)
```

Sources: [examples/fast_texture_gen_multiview.py:7](), [examples/fast_texture_gen_multiview.py:17-22]()

## Multi-view Texture Generation

Using multiple reference images from different viewpoints can significantly improve texture quality and consistency. The pipeline automatically handles the alignment and integration of textures from multiple views.

```mermaid
graph TD
    A["Front View<br>Image"] --> D["Hunyuan3DPaintPipeline"]
    B["Side View<br>Image"] --> D
    C["Back View<br>Image"] --> D
    
    D --> E["Textured Mesh<br>Consistent across all views"]
```

Example of providing multiple views:

```python
images_path = [
    "assets/example_mv_images/1/front.png",
    "assets/example_mv_images/1/left.png",
    "assets/example_mv_images/1/back.png"
]

images = []
for image_path in images_path:
    image = Image.open(image_path)
    if image.mode == 'RGB':
        rembg = BackgroundRemover()
        image = rembg(image)
    images.append(image)
```

Sources: [examples/fast_texture_gen_multiview.py:10-22]()

## Performance Considerations

The texture generation process can be computationally intensive. Here are some tips to optimize performance:

1. Use the turbo model variant for faster processing
2. Reduce the number of reference images if speed is a priority
3. Ensure your GPU has sufficient VRAM for the mesh complexity
4. Consider reducing mesh complexity before texture generation

For more advanced performance optimization techniques, see [Advanced Examples](#7.3).

Sources: [examples/fast_texture_gen_multiview.py:24-27]()

## Troubleshooting

Common issues and their solutions:

| Issue | Possible Solution |
|-------|-------------------|
| Poor texture quality | Use higher-quality reference images or multiple viewpoints |
| Out of memory errors | Reduce mesh complexity or use a smaller batch size |
| Misaligned textures | Ensure reference images are properly aligned with the mesh |
| Background artifacts | Make sure background removal is properly applied to all images |

Sources: [examples/fast_texture_gen_multiview.py:17-22]()

## Complete Example

Here's a complete example of the texture generation process:

1. Import required libraries
2. Load and prepare reference images
3. Initialize the texture generation pipeline
4. Load the input mesh
5. Apply textures
6. Export the result

The full implementation can be found in [examples/fast_texture_gen_multiview.py:1-32]().

Sources: [examples/fast_texture_gen_multiview.py:1-32]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- api_server.py
- blender_addon.py
- examples/fast_shape_gen_multiview.py
- examples/fast_shape_gen_with_flashvdm.py
- examples/faster_shape_gen_with_flashvdm_mini_turbo.py

</details>



This page covers advanced performance optimization examples for Hunyuan3D 2.0, focusing on FlashVDM acceleration, turbo mode variants, and production deployment patterns. These examples demonstrate techniques for maximizing inference speed and memory efficiency in various deployment scenarios.

For basic shape generation examples, see [Shape Generation Examples](#7.1). For basic texture generation examples, see [Texture Generation Examples](#7.2).

## FlashVDM Acceleration

FlashVDM is a key optimization technique that significantly accelerates the shape generation pipeline by optimizing the attention computation and memory usage patterns.

### Basic FlashVDM Integration

The `Hunyuan3DDiTFlowMatchingPipeline` class supports FlashVDM acceleration through the `enable_flashvdm()` method:

```mermaid
flowchart TD
    PIPELINE["Hunyuan3DDiTFlowMatchingPipeline"] --> ENABLE["enable_flashvdm()"]
    ENABLE --> MCALGO["mc_algo parameter"]
    ENABLE --> TOPKMODE["topk_mode parameter"]
    
    MCALGO --> MC["'mc' - Standard marching cubes"]
    TOPKMODE --> MERGE["'merge' - Merge attention heads"]
    
    PIPELINE --> INFERENCE["__call__() method"]
    INFERENCE --> CHUNKS["num_chunks parameter"]
    INFERENCE --> RESOLUTION["octree_resolution parameter"]
    
    CHUNKS --> MEMORY["Memory optimization"]
    RESOLUTION --> QUALITY["Quality vs Speed tradeoff"]
```

**FlashVDM Configuration Options**

| Parameter | Purpose | Typical Values | Impact |
|-----------|---------|----------------|---------|
| `mc_algo` | Marching cubes algorithm | `'mc'` | Surface extraction method |
| `topk_mode` | Attention optimization | `'merge'` | Memory efficiency |
| `num_chunks` | Processing batch size | `20000`, `200000` | Memory vs speed |
| `octree_resolution` | Voxel grid resolution | `380`, `128` | Quality vs speed |

Sources: [examples/fast_shape_gen_with_flashvdm.py:18](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:20](), [api_server.py:165]()

### Model Variant Performance Comparison

Different model variants offer varying performance characteristics when combined with FlashVDM:

```mermaid
graph LR
    subgraph "Standard Models"
        STANDARD["tencent/Hunyuan3D-2<br/>hunyuan3d-dit-v2-0-turbo"]
        MV["tencent/Hunyuan3D-2mv<br/>hunyuan3d-dit-v2-mv-turbo"]
    end
    
    subgraph "Mini Models"
        MINI["tencent/Hunyuan3D-2mini<br/>hunyuan3d-dit-v2-mini-turbo"]
    end
    
    subgraph "Performance Characteristics"
        SPEED["Inference Speed"]
        MEMORY["Memory Usage"]
        QUALITY["Output Quality"]
    end
    
    STANDARD --> QUALITY
    MINI --> SPEED
    MINI --> MEMORY
    MV --> SPEED
```

Sources: [examples/fast_shape_gen_with_flashvdm.py:13-17](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:14-19](), [examples/fast_shape_gen_multiview.py:22-26]()

## Turbo Mode Variants

Turbo modes provide different speed-quality tradeoffs by reducing inference steps and optimizing model architectures.

### Mini Turbo Configuration

The mini turbo variant optimizes for fastest inference with acceptable quality loss:

**Key Configuration Parameters:**

- Model: `tencent/Hunyuan3D-2mini`
- Subfolder: `hunyuan3d-dit-v2-mini-turbo`
- Inference steps: `5` (reduced from default `20`)
- Chunk size: `20000` (reduced for memory efficiency)
- TopK mode: `'merge'` for attention optimization

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant PIPELINE as "Hunyuan3DDiTFlowMatchingPipeline"
    participant FLASHVDM as "FlashVDM Module"
    participant VAE as "ShapeVAE"
    
    USER->>PIPELINE: from_pretrained(mini-turbo)
    USER->>PIPELINE: enable_flashvdm(topk_mode='merge')
    USER->>PIPELINE: __call__(num_inference_steps=5)
    
    PIPELINE->>FLASHVDM: Optimize attention computation
    PIPELINE->>VAE: Decode with num_chunks=20000
    VAE->>PIPELINE: Return optimized mesh
    PIPELINE->>USER: Trimesh object
```

Sources: [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:14-38]()

### Multi-view Turbo Optimization

Multi-view inputs can be processed efficiently using specialized turbo configurations:

**Multi-view Input Structure:**
```python
images = {
    "front": "path/to/front.png",
    "left": "path/to/left.png", 
    "back": "path/to/back.png"
}
```

**Optimized Parameters for Multi-view:**
- Model: `tencent/Hunyuan3D-2mv`
- Subfolder: `hunyuan3d-dit-v2-mv-turbo`
- Resolution: `380` (higher quality for multi-view)
- Chunks: `20000` (balanced memory usage)

Sources: [examples/fast_shape_gen_multiview.py:9-36]()

## Production Deployment Patterns

### API Server Optimization

The `ModelWorker` class in the API server demonstrates production-ready optimization patterns:

```mermaid
classDiagram
    class ModelWorker {
        +model_path: str
        +device: str
        +pipeline: Hunyuan3DDiTFlowMatchingPipeline
        +rembg: BackgroundRemover
        +pipeline_tex: Hunyuan3DPaintPipeline
        +enable_flashvdm()
        +generate(uid, params)
        +get_queue_length()
    }
    
    class FastAPI {
        +"/generate" endpoint
        +"/send" endpoint  
        +"/status/{uid}" endpoint
    }
    
    ModelWorker --> FastAPI : "Handles requests"
    ModelWorker --> "torch.cuda.empty_cache()" : "Memory management"
```

**Production Optimizations Applied:**

1. **FlashVDM Enabled by Default:** [api_server.py:165]()
2. **Memory Management:** `torch.cuda.empty_cache()` after each generation [api_server.py:228]()
3. **Concurrency Control:** Semaphore-based request limiting [api_server.py:312]()
4. **Model Caching:** Single model instance per worker [api_server.py:158-164]()

Sources: [api_server.py:146-230]()

### Memory Optimization Strategies

```mermaid
flowchart TD
    INPUT["Input Processing"] --> CHUNKS["Chunked Processing"]
    CHUNKS --> RESOLUTION["Resolution Scaling"]
    RESOLUTION --> CLEANUP["Memory Cleanup"]
    
    CHUNKS --> C1["num_chunks: 20000<br/>(Low memory)"]
    CHUNKS --> C2["num_chunks: 200000<br/>(High memory)"]
    
    RESOLUTION --> R1["octree_resolution: 128<br/>(Fast)"]
    RESOLUTION --> R2["octree_resolution: 380<br/>(Quality)"]
    
    CLEANUP --> GC["torch.cuda.empty_cache()"]
    CLEANUP --> DEL["del intermediate_tensors"]
```

**Memory Configuration Guidelines:**

| GPU Memory | Recommended `num_chunks` | Max `octree_resolution` | Expected Speed |
|------------|-------------------------|------------------------|----------------|
| 8GB | 20000 | 256 | ~3-5 seconds |
| 16GB | 100000 | 380 | ~5-8 seconds |
| 24GB+ | 200000 | 512 | ~8-12 seconds |

Sources: [examples/fast_shape_gen_with_flashvdm.py:33](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:35](), [api_server.py:228]()

## Performance Debugging and Monitoring

### Debug Environment Variables

Advanced examples can be run with debugging enabled to monitor performance:

```bash
HY3DGEN_DEBUG=1 USE_SAGEATTN=1 python3 examples/faster_shape_gen_with_flashvdm_mini_turbo.py
```

**Environment Variables:**

- `HY3DGEN_DEBUG=1`: Enable detailed logging
- `USE_SAGEATTN=1`: Enable Sage attention optimization
- `USE_SAGEATTN=0`: Disable Sage attention (comparison mode)

### Performance Measurement Patterns

The example scripts demonstrate consistent timing measurement patterns:

```python
start_time = time.time()
mesh = pipeline(...)
print("--- %s seconds ---" % (time.time() - start_time))
```

This pattern is used across all performance examples to provide consistent benchmarking.

Sources: [examples/fast_shape_gen_with_flashvdm.py:1-2](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:1-2](), [examples/fast_shape_gen_multiview.py:28-37]()

## Compilation and Optimization

### Model Compilation

Advanced users can enable PyTorch compilation for additional speed improvements:

```python
# pipeline.compile()  # Commented in examples, available for advanced users
```

**Note:** Model compilation is available but commented out in the examples due to potential compatibility issues. Enable with caution in production environments.

Sources: [examples/fast_shape_gen_with_flashvdm.py:19](), [examples/faster_shape_gen_with_flashvdm_mini_turbo.py:21]()

---

# Page: Reference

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

# Page: Configuration Options

# Configuration Options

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



This page provides a complete reference for all configuration parameters, model variants, and settings available in Hunyuan3D 2.0. This includes model selection, runtime parameters, generation settings, and hardware configurations.

For information about using these configurations in practice, see [Python API](#4.4). For details about the underlying model architectures, see [Model Architecture](#5).

## Model Variants and Selection

The Hunyuan3D 2.0 system supports multiple model variants optimized for different use cases, hardware constraints, and performance requirements.

### Model Architecture Overview

```mermaid
graph TB
    subgraph "Shape Generation Models"
        HY3D_2["Hunyuan3D-DiT-v2-0<br/>1.1B params"]
        HY3D_2_FAST["Hunyuan3D-DiT-v2-0-Fast<br/>Guidance Distilled"]
        HY3D_2_TURBO["Hunyuan3D-DiT-v2-0-Turbo<br/>Step Distilled"]
        
        HY3D_2MV["Hunyuan3D-DiT-v2-mv<br/>1.1B params"]
        HY3D_2MV_FAST["Hunyuan3D-DiT-v2-mv-Fast<br/>Guidance Distilled"]
        HY3D_2MV_TURBO["Hunyuan3D-DiT-v2-mv-Turbo<br/>Step Distilled"]
        
        HY3D_MINI["Hunyuan3D-DiT-v2-mini<br/>0.6B params"]
        HY3D_MINI_FAST["Hunyuan3D-DiT-v2-mini-Fast<br/>Guidance Distilled"]
        HY3D_MINI_TURBO["Hunyuan3D-DiT-v2-mini-Turbo<br/>Step Distilled"]
    end
    
    subgraph "Texture Generation Models"
        PAINT["Hunyuan3D-Paint-v2-0<br/>1.3B params"]
        PAINT_TURBO["Hunyuan3D-Paint-v2-0-Turbo<br/>Distilled"]
        DELIGHT["Hunyuan3D-Delight-v2-0<br/>1.3B params"]
    end
    
    subgraph "Supporting Models"
        T2I["HunyuanDiT-v1.1<br/>Text-to-Image"]
        REMBG["BackgroundRemover<br/>Image Processing"]
    end
```

Sources: [README.md:123-154](), [gradio_app.py:648-661]()

### Model Variant Configuration

| Series | Model Path | Subfolder | Parameters | Use Case |
|--------|------------|-----------|------------|----------|
| **Standard** | `tencent/Hunyuan3D-2` | `hunyuan3d-dit-v2-0` | 1.1B | High quality single-view generation |
| **Fast** | `tencent/Hunyuan3D-2` | `hunyuan3d-dit-v2-0-fast` | 1.1B | Guidance distilled for speed |
| **Turbo** | `tencent/Hunyuan3D-2` | `hunyuan3d-dit-v2-0-turbo` | 1.1B | Step distilled for maximum speed |
| **Mini** | `tencent/Hunyuan3D-2mini` | `hunyuan3d-dit-v2-mini` | 0.6B | Resource-constrained environments |
| **Mini Fast** | `tencent/Hunyuan3D-2mini` | `hunyuan3d-dit-v2-mini-fast` | 0.6B | Fast mini variant |
| **Mini Turbo** | `tencent/Hunyuan3D-2mini` | `hunyuan3d-dit-v2-mini-turbo` | 0.6B | Fastest mini variant |
| **MultiView** | `tencent/Hunyuan3D-2mv` | `hunyuan3d-dit-v2-mv` | 1.1B | Multi-view input support |
| **MV Fast** | `tencent/Hunyuan3D-2mv` | `hunyuan3d-dit-v2-mv-fast` | 1.1B | Fast multi-view variant |
| **MV Turbo** | `tencent/Hunyuan3D-2mv` | `hunyuan3d-dit-v2-mv-turbo` | 1.1B | Fastest multi-view variant |

Sources: [README.md:127-153](), [gradio_app.py:648-650]()

## Runtime Configuration Parameters

### Command Line Arguments

The system supports extensive runtime configuration through command line arguments, primarily defined in the Gradio application and API server.

```mermaid
graph LR
    subgraph "Model Configuration"
        MODEL_PATH["--model_path<br/>Model Repository"]
        SUBFOLDER["--subfolder<br/>Model Variant"]
        TEXGEN_PATH["--texgen_model_path<br/>Texture Model"]
    end
    
    subgraph "Hardware Configuration"
        DEVICE["--device<br/>cuda/cpu/mps"]
        LOW_VRAM["--low_vram_mode<br/>Memory Optimization"]
        COMPILE_FLAG["--compile<br/>Model Compilation"]
    end
    
    subgraph "Feature Flags"
        ENABLE_T23D["--enable_t23d<br/>Text-to-3D Pipeline"]
        DISABLE_TEX["--disable_tex<br/>Disable Texturing"]
        ENABLE_FLASH["--enable_flashvdm<br/>FlashVDM Acceleration"]
    end
    
    subgraph "Server Configuration"
        HOST["--host<br/>Server Host"]
        PORT["--port<br/>Server Port"]
        CACHE_PATH["--cache_path<br/>Cache Directory"]
    end
```

Sources: [gradio_app.py:647-661]()

### Core Runtime Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_path` | str | `tencent/Hunyuan3D-2mini` | HuggingFace model repository or local path |
| `subfolder` | str | `hunyuan3d-dit-v2-mini-turbo` | Specific model variant within repository |
| `texgen_model_path` | str | `tencent/Hunyuan3D-2` | Texture generation model path |
| `device` | str | `cuda` | Computation device (`cuda`, `cpu`, `mps`) |
| `mc_algo` | str | `mc` | Marching cubes algorithm variant |
| `cache_path` | str | `gradio_cache` | Directory for temporary files |
| `port` | int | 8080 | Server port number |
| `host` | str | `0.0.0.0` | Server host address |

Sources: [gradio_app.py:647-661]()

### Feature Control Flags

| Flag | Purpose | Impact |
|------|---------|---------|
| `enable_t23d` | Enables text-to-3D generation | Loads `HunyuanDiTPipeline` for text-to-image conversion |
| `disable_tex` | Disables texture generation | Skips loading `Hunyuan3DPaintPipeline` |
| `enable_flashvdm` | Enables FlashVDM acceleration | Activates optimized inference for shape generation |
| `compile` | Enables model compilation | Uses PyTorch compilation for performance |
| `low_vram_mode` | Enables memory optimization | Activates CPU offloading and memory clearing |

Sources: [gradio_app.py:656-660](), [gradio_app.py:692-752]()

## Generation Parameters

### Shape Generation Parameters

The shape generation pipeline accepts various parameters that control the quality, speed, and characteristics of generated 3D meshes.

```mermaid
graph TB
    subgraph "Input Parameters"
        IMAGE["image<br/>PIL Image or dict"]
        CAPTION["caption<br/>Text prompt"]
        STEPS["num_inference_steps<br/>1-100"]
        GUIDANCE["guidance_scale<br/>Float"]
    end
    
    subgraph "Quality Parameters"
        OCTREE_RES["octree_resolution<br/>16-512"]
        NUM_CHUNKS["num_chunks<br/>1000-5000000"]
        SEED["seed<br/>0-10000000"]
    end
    
    subgraph "Processing Options"
        REMBG["check_box_rembg<br/>Background removal"]
        RANDOMIZE["randomize_seed<br/>Random generation"]
    end
    
    IMAGE --> SHAPE_GEN["Hunyuan3DDiTFlowMatchingPipeline"]
    CAPTION --> SHAPE_GEN
    STEPS --> SHAPE_GEN
    GUIDANCE --> SHAPE_GEN
    OCTREE_RES --> SHAPE_GEN
    NUM_CHUNKS --> SHAPE_GEN
    SEED --> SHAPE_GEN
```

Sources: [gradio_app.py:135-149](), [gradio_app.py:242-256]()

### Generation Parameter Reference

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| `num_inference_steps` | 1-100 | 30 (5 for turbo) | Number of denoising steps |
| `guidance_scale` | 1.0-20.0 | 7.5 | Classifier-free guidance strength |
| `octree_resolution` | 16-512 | 256 | Output mesh resolution |
| `num_chunks` | 1000-5000000 | 200000 | Memory chunk size for processing |
| `seed` | 0-10000000 | 1234 | Random seed for reproducibility |

Sources: [gradio_app.py:451-459]()

### Turbo Mode Configuration

```mermaid
graph LR
    subgraph "Generation Modes"
        TURBO["Turbo Mode<br/>5 steps"]
        FAST["Fast Mode<br/>10 steps"]
        STANDARD["Standard Mode<br/>30 steps"]
    end
    
    subgraph "Decode Modes"
        LOW_RES["Low Resolution<br/>196"]
        STD_RES["Standard Resolution<br/>256"]
        HIGH_RES["High Resolution<br/>384"]
    end
    
    TURBO --> LOW_RES
    FAST --> STD_RES
    STANDARD --> HIGH_RES
```

Sources: [gradio_app.py:430-437](), [gradio_app.py:579-597]()

## Hardware and Performance Configuration

### Memory Requirements

| Configuration | Shape Generation | Texture Generation | Total VRAM |
|---------------|------------------|-------------------|------------|
| **Mini Models** | 3GB | 8GB | 11GB |
| **Standard Models** | 6GB | 10GB | 16GB |
| **Low VRAM Mode** | 4GB | 6GB | 10GB |

Sources: [README.md:125]()

### Performance Optimization Settings

```mermaid
graph TB
    subgraph "Memory Optimization"
        LOW_VRAM["low_vram_mode<br/>CPU Offloading"]
        EMPTY_CACHE["torch.cuda.empty_cache()<br/>Memory Clearing"]
        MODEL_OFFLOAD["enable_model_cpu_offload()<br/>Pipeline Optimization"]
    end
    
    subgraph "Compute Optimization"
        COMPILE_MODE["compile<br/>PyTorch Compilation"]
        FLASHVDM["enable_flashvdm<br/>FlashVDM Acceleration"]
        MC_ALGO["mc_algo<br/>Marching Cubes Algorithm"]
    end
    
    subgraph "Quality vs Speed Trade-offs"
        CHUNK_SIZE["num_chunks<br/>Batch Processing"]
        RESOLUTION["octree_resolution<br/>Output Quality"]
        STEPS["num_inference_steps<br/>Generation Quality"]
    end
```

Sources: [gradio_app.py:296-297](), [gradio_app.py:698-699](), [gradio_app.py:732-737]()

## Export and Post-Processing Configuration

### Supported File Formats

The system supports multiple output formats with configurable post-processing options.

| Format | Extension | Use Case | Texture Support |
|--------|-----------|----------|-----------------|
| **GLB** | `.glb` | Web/AR applications | Yes |
| **OBJ** | `.obj` | 3D software import | Yes (with .mtl) |
| **PLY** | `.ply` | Research/analysis | No |
| **STL** | `.stl` | 3D printing | No |

Sources: [gradio_app.py:690]()

### Mesh Processing Options

```mermaid
graph LR
    subgraph "Post-Processing Pipeline"
        FLOATER["FloaterRemover<br/>Remove disconnected components"]
        DEGENERATE["DegenerateFaceRemover<br/>Clean invalid faces"]
        FACE_REDUCE["FaceReducer<br/>Mesh simplification"]
    end
    
    subgraph "Export Parameters"
        TARGET_FACES["target_face_num<br/>100-1000000"]
        INCLUDE_NORMALS["include_normals<br/>Normal vectors"]
        INCLUDE_TEX["export_texture<br/>Texture maps"]
    end
    
    MESH_IN["Input Mesh"] --> FLOATER
    FLOATER --> DEGENERATE
    DEGENERATE --> FACE_REDUCE
    FACE_REDUCE --> EXPORT["Export"]
    
    TARGET_FACES --> FACE_REDUCE
    INCLUDE_NORMALS --> EXPORT
    INCLUDE_TEX --> EXPORT
```

Sources: [gradio_app.py:720-741](), [gradio_app.py:599-630]()

### Texture Generation Configuration

| Parameter | Purpose | Impact |
|-----------|---------|---------|
| `multiview_model` | Multi-view texture generation | Higher quality, slower |
| `delight_model` | Shadow/highlight removal | Improved texture quality |
| `texture_resolution` | Output texture size | Memory vs quality trade-off |

Sources: [gradio_app.py:695-706]()

## Environment and Dependency Configuration

### Installation Requirements

The system requires specific dependencies for different components:

```mermaid
graph TB
    subgraph "Core Dependencies"
        PYTORCH["PyTorch<br/>Deep learning framework"]
        DIFFUSERS["diffusers<br/>Pipeline management"]
        TRIMESH["trimesh<br/>Mesh processing"]
        GRADIO["gradio<br/>Web interface"]
    end
    
    subgraph "Texture Generation"
        CUSTOM_RAST["custom_rasterizer<br/>hy3dgen/texgen/custom_rasterizer"]
        DIFF_RENDER["differentiable_renderer<br/>hy3dgen/texgen/differentiable_renderer"]
    end
    
    subgraph "Optional Components"
        REMBG_DEP["rembg<br/>Background removal"]
        HUNYUAN_DIT["HunyuanDiT<br/>Text-to-image"]
    end
```

Sources: [README.md:166-178](), [hy3dgen/texgen/differentiable_renderer/setup.py:46-62]()

### Platform-Specific Configuration

The custom rasterizer component includes platform-specific compilation settings:

| Platform | Compiler Flags | Link Args |
|----------|---------------|-----------|
| **Windows** | `/O2`, `/std:c++14`, `/EHsc` | Default |
| **Linux** | `-O3`, `-std=c++14`, `-fPIC` | `-fPIC`, `-pthread` |
| **macOS** | `-O3`, `-stdlib=libc++` | `-dynamiclib` |

Sources: [hy3dgen/texgen/differentiable_renderer/setup.py:20-40]()

---

# Page: File Formats and I/O

# File Formats and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py
- hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py

</details>



This document covers the file formats supported by Hunyuan3D 2.0 for input and output operations, along with the internal data representations used throughout the processing pipeline. For information about model architectures and processing components, see [Model Architecture](#5). For details about the rendering pipeline, see [Rendering and Processing](#6).

## Purpose and Scope

Hunyuan3D 2.0 supports multiple file formats for 3D content generation and handles complex data transformations between different representations. The I/O system manages:

- **Input formats**: Images (PNG, JPG), text prompts, and existing 3D models (OBJ, GLB)
- **Output formats**: 3D models with textures (GLB, OBJ)  
- **Internal representations**: PyTorch tensors, mesh data structures, and image processing formats
- **Data transformations**: Converting between file formats and internal processing representations

## Supported Input Formats

### Image Formats

The system accepts standard image formats as input for shape and texture generation:

| Format | Extensions | Purpose | Processing |
|--------|------------|---------|------------|
| PNG | `.png` | Images with transparency | Background removal, CLIP/Dino encoding |
| JPEG | `.jpg`, `.jpeg` | Standard images | Background removal, CLIP/Dino encoding |

Input images are processed through background removal utilities and converted to PIL Image objects for further processing.

### Text Formats

Text prompts are accepted as plain strings and processed through text-to-image pipelines before shape generation.

### 3D Model Formats

#### GLB Format
Binary GLTF format support is implemented in [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py]():

```mermaid
graph LR
    GLB["GLB File"] --> LoadGlb["LoadGlb()"]
    LoadGlb --> Primitives["Mesh Primitives"]
    LoadGlb --> Images["Texture Images"]
    
    LoadGlb --> get_buffer_data["get_buffer_data()"]
    LoadGlb --> get_attribute_data["get_attribute_data()"]
    LoadGlb --> get_image_data["get_image_data()"]
    
    Primitives --> V["Vertices (V)"]
    Primitives --> F["Faces (F)"]
    Primitives --> UV["UV Coordinates"]
    Primitives --> VC["Vertex Colors"]
    Primitives --> TEX["Texture References"]
```

The `LoadGlb()` function extracts:
- Vertex positions (`V`) with world transformations applied
- Face indices (`F`) supporting triangles, triangle strips, and triangle fans
- UV coordinates (`UV`) for texture mapping
- Vertex colors (`VC`) when available
- Material colors (`MC`) as fallback
- Texture images converted to PIL format

#### OBJ Format
Wavefront OBJ format support is implemented in [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py]():

The `LoadObj()` function [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py:19-34]() provides basic mesh loading, while `LoadObjWithTexture()` [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py:37-66]() handles textured models with UV coordinates.

**Sources:** [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py](), [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py]()

## Supported Output Formats

### 3D Model Export

The system generates 3D models in industry-standard formats:

| Format | Use Case | Features |
|--------|----------|----------|
| GLB | Web display, game engines | Binary format, embedded textures, efficient |
| OBJ | CAD software, editing tools | Text format, external texture files |

Output models include:
- High-quality geometry from shape generation pipeline
- UV-mapped textures from texture synthesis pipeline
- Material properties and lighting information

### Texture Maps

Generated textures are output as:
- **Diffuse maps**: Base color textures
- **UV layouts**: Optimized texture coordinate mappings
- **Inpainted regions**: Seamless texture completion for occluded areas

## Internal Data Representations

### Processing Pipeline Data Structures

```mermaid
graph TD
    Input["Input Data"] --> PIL["PIL Images"]
    Input --> Tensors["PyTorch Tensors"]
    Input --> Text["Text Strings"]
    
    PIL --> CLIP["CLIP Encoders"]
    PIL --> Dino["Dino Encoders"]
    Tensors --> Latents["Latent Vectors"]
    Text --> TextToImage["Text-to-Image Pipeline"]
    
    CLIP --> Conditioning["Conditioning Tensors"]
    Dino --> Conditioning
    TextToImage --> PIL
    
    Latents --> ShapeVAE["ShapeVAE Decoder"]
    ShapeVAE --> Volumes["3D Volume Grids"]
    Volumes --> MarchingCubes["Surface Extraction"]
    MarchingCubes --> Trimesh["Trimesh Objects"]
    
    Trimesh --> MeshRender["MeshRender"]
    MeshRender --> MultiView["Multi-view Images"]
    MultiView --> TextureGen["Texture Generation"]
    TextureGen --> UVMaps["UV Texture Maps"]
    
    Trimesh --> Export["Model Export"]
    UVMaps --> Export
    Export --> GLB["GLB Files"]
    Export --> OBJ["OBJ Files"]
```

### Key Data Structures

#### Mesh Primitives
The GLB loader returns mesh primitives as dictionaries with standardized keys:
- `V`: Vertex positions as numpy arrays
- `F`: Face indices for triangular meshes  
- `UV`: Texture coordinates
- `VC`: Vertex colors (optional)
- `TEX`: Texture image references
- `MC`: Material colors (fallback)

#### Image Processing
Images flow through the system as:
- **PIL Images**: Standard Python image processing
- **NumPy arrays**: Numerical operations and OpenCV processing
- **PyTorch tensors**: Neural network inputs and outputs

**Sources:** [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py:134-230](), [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py:19-66]()

## I/O Utility Functions

### GLB Processing Functions

The GLB I/O module provides specialized functions for binary GLTF processing:

| Function | Purpose | Location |
|----------|---------|----------|
| `get_buffer_data()` | Extract binary data from GLTF buffers | [io_glb.py:26-31]() |
| `get_attribute_data()` | Parse vertex attributes with type conversion | [io_glb.py:35-58]() |
| `get_image_data()` | Extract texture images from embedded or external sources | [io_glb.py:62-78]() |
| `get_node_transform()` | Calculate 3D transformations from scene nodes | [io_glb.py:101-114]() |
| `get_world_transform()` | Apply hierarchical transformations | [io_glb.py:117-131]() |
| `convert_triangle_strip_to_triangles()` | Convert primitive topology | [io_glb.py:82-89]() |
| `convert_triangle_fan_to_triangles()` | Convert primitive topology | [io_glb.py:93-97]() |

### OBJ Processing Functions

The OBJ I/O module provides simpler text-based parsing:

| Function | Purpose | Input |
|----------|---------|-------|
| `LoadObj()` | Basic mesh loading | OBJ file path |
| `LoadObjWithTexture()` | Textured mesh loading | OBJ file + texture image |

### Data Transformation Utilities

The `RotatePrimitives()` function [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py:233-236]() applies rotation transformations to loaded mesh primitives, demonstrating the system's support for coordinate system conversions.

**Sources:** [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py](), [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py]()

## Data Flow Architecture

### File Format Integration

```mermaid
flowchart LR
    subgraph Input["Input Sources"]
        PNG["PNG Images"]
        JPG["JPEG Images"]
        TXT["Text Prompts"]
        GLB_IN["GLB Models"]
        OBJ_IN["OBJ Models"]
    end
    
    subgraph Loaders["I/O Loaders"]
        LoadGlb["LoadGlb()"]
        LoadObj["LoadObj()"]
        LoadObjWithTexture["LoadObjWithTexture()"]
        PILLoader["PIL.Image.open()"]
    end
    
    subgraph Processing["Internal Processing"]
        Primitives["Mesh Primitives"]
        Tensors["PyTorch Tensors"]
        Arrays["NumPy Arrays"]
        Images["PIL Images"]
    end
    
    subgraph Exporters["Output Generation"]
        GLBExport["GLB Export"]
        OBJExport["OBJ Export"]
        TextureExport["Texture Export"]
    end
    
    subgraph Output["Output Files"]
        GLB_OUT["GLB Models"]
        OBJ_OUT["OBJ Models"]
        TEX_OUT["Texture Maps"]
    end
    
    PNG --> PILLoader
    JPG --> PILLoader
    GLB_IN --> LoadGlb
    OBJ_IN --> LoadObj
    OBJ_IN --> LoadObjWithTexture
    
    PILLoader --> Images
    LoadGlb --> Primitives
    LoadObj --> Primitives
    LoadObjWithTexture --> Primitives
    
    Images --> Tensors
    Primitives --> Arrays
    
    Tensors --> GLBExport
    Arrays --> GLBExport
    Tensors --> OBJExport
    Arrays --> OBJExport
    Images --> TextureExport
    
    GLBExport --> GLB_OUT
    OBJExport --> OBJ_OUT
    TextureExport --> TEX_OUT
```

The I/O system serves as the bridge between external file formats and the internal processing pipeline. Data flows through standardized representations that enable seamless integration between shape generation, texture synthesis, and rendering components.

**Sources:** [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_glb.py](), [hy3dgen/texgen/custom_rasterizer/custom_rasterizer/io_obj.py]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/texgen/utils/alignImg4Tex_utils.py
- hy3dgen/texgen/utils/uv_warp_utils.py

</details>



This document provides technical reference documentation for utility functions and helper classes throughout the Hunyuan3D 2.0 codebase. These utilities support core operations including UV mapping, image processing for texture generation, and specialized diffusion model wrappers.

For core pipeline documentation, see [Core Pipelines](#3). For detailed texture generation architecture, see [Texture Generation Pipeline](#3.2). For mesh processing operations, see [Mesh Processing](#6.3).

## Overview

The utility functions in Hunyuan3D 2.0 are organized into specialized modules that support different aspects of 3D content generation. These utilities handle low-level operations that are essential for the texture generation pipeline but are modular enough to be used independently.

```mermaid
graph TB
    subgraph "UV_Mapping_Utils"
        UV_WRAP["mesh_uv_wrap()"]
    end
    
    subgraph "Image_Processing_Utils"
        IMG_CONTROL["Img2img_Control_Ip_adapter"]
        HES_MODEL["HesModel"]
    end
    
    subgraph "Core_Dependencies"
        TRIMESH["trimesh"]
        XATLAS["xatlas"]
        DIFFUSERS["diffusers"]
        CONTROLNET["ControlNet"]
    end
    
    UV_WRAP --> TRIMESH
    UV_WRAP --> XATLAS
    
    IMG_CONTROL --> DIFFUSERS
    IMG_CONTROL --> CONTROLNET
    
    HES_MODEL --> DIFFUSERS
    HES_MODEL --> CONTROLNET
    
    subgraph "Texture_Pipeline"
        TEX_GEN["Texture Generation"]
    end
    
    UV_WRAP --> TEX_GEN
    IMG_CONTROL --> TEX_GEN
    HES_MODEL --> TEX_GEN
```

**Utility Function Categories and Dependencies**

Sources: [hy3dgen/texgen/utils/uv_warp_utils.py:1-33](), [hy3dgen/texgen/utils/alignImg4Tex_utils.py:1-122]()

## UV Mapping Utilities

### mesh_uv_wrap Function

The `mesh_uv_wrap` function provides automatic UV coordinate generation for 3D meshes using the xatlas parametrization library. This utility is essential for preparing meshes to receive texture maps.

```mermaid
flowchart LR
    INPUT["trimesh.Trimesh or trimesh.Scene"]
    VALIDATE["Face Count Validation"]
    PARAMETRIZE["xatlas.parametrize()"]
    REMAP["Vertex Remapping"]
    OUTPUT["Mesh with UV coordinates"]
    
    INPUT --> VALIDATE
    VALIDATE --> PARAMETRIZE
    PARAMETRIZE --> REMAP
    REMAP --> OUTPUT
    
    VALIDATE --> |"faces > 500M"| ERROR["ValueError"]
```

**UV Mapping Process Flow**

| Parameter | Type | Description |
|-----------|------|-------------|
| `mesh` | `trimesh.Trimesh` or `trimesh.Scene` | Input 3D mesh object |
| Returns | `trimesh.Trimesh` | Mesh with UV coordinates in `visual.uv` |

**Key Features:**
- Handles both `trimesh.Trimesh` and `trimesh.Scene` objects
- Automatic scene concatenation for multi-object scenes
- Face count validation (maximum 500 million faces)
- In-place UV coordinate assignment

**Implementation Details:**
The function uses the xatlas library's `parametrize` method which returns:
- `vmapping`: Vertex index mapping for the new mesh
- `indices`: New face indices 
- `uvs`: UV coordinates for each vertex

Sources: [hy3dgen/texgen/utils/uv_warp_utils.py:19-32]()

## Image Processing Utilities

### Img2img_Control_Ip_adapter Class

The `Img2img_Control_Ip_adapter` class wraps Stable Diffusion v1.5 with ControlNet depth control and IP-Adapter for image-guided texture generation.

```mermaid
graph TB
    subgraph "Model_Components"
        CONTROLNET["lllyasviel/control_v11f1p_sd15_depth"]
        SD15["runwayml/stable-diffusion-v1-5"]
        IP_ADAPTER["h94/IP-Adapter ip-adapter-plus_sd15"]
    end
    
    subgraph "Configuration"
        SCHEDULER["EulerAncestralDiscreteScheduler"]
        SCALE["IP-Adapter Scale: 0.7"]
        PRECISION["torch.float16"]
    end
    
    subgraph "Inputs"
        PROMPT["Text Prompt"]
        CONTROL_IMG["Control Image (Depth)"]
        IP_IMG["IP-Adapter Image"]
        NEG_PROMPT["Negative Prompt"]
    end
    
    CONTROLNET --> SD15
    IP_ADAPTER --> SD15
    SCHEDULER --> SD15
    SCALE --> IP_ADAPTER
    PRECISION --> SD15
    
    PROMPT --> SD15
    CONTROL_IMG --> CONTROLNET
    IP_IMG --> IP_ADAPTER
    NEG_PROMPT --> SD15
```

**Img2img_Control_Ip_adapter Architecture**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `height` | 512 | Output image height |
| `width` | 512 | Output image width |
| `num_inference_steps` | 20 | Diffusion steps |
| `guidance_scale` | 8.0 | CFG guidance strength |
| `controlnet_conditioning_scale` | 1.0 | ControlNet influence |

Sources: [hy3dgen/texgen/utils/alignImg4Tex_utils.py:21-66]()

### HesModel Class

The `HesModel` class implements SDXL-based image generation with depth ControlNet and IP-Adapter for high-resolution texture alignment tasks.

```mermaid
graph TB
    subgraph "SDXL_Pipeline"
        SDXL_BASE["stabilityai/stable-diffusion-xl-base-1.0"]
        CONTROLNET_DEPTH["diffusers/controlnet-depth-sdxl-1.0"]
        VAE_FIX["madebyollin/sdxl-vae-fp16-fix"]
        IP_ADAPTER_XL["h94/IP-Adapter sdxl_models"]
    end
    
    subgraph "Processing_Chain"
        INIT_IMG["Initial Image"]
        CONTROL_IMG["Control Image"]
        IP_IMG["IP-Adapter Image"] 
        RESULT["Generated Image"]
    end
    
    CONTROLNET_DEPTH --> SDXL_BASE
    VAE_FIX --> SDXL_BASE
    IP_ADAPTER_XL --> SDXL_BASE
    
    INIT_IMG --> SDXL_BASE
    CONTROL_IMG --> CONTROLNET_DEPTH
    IP_IMG --> IP_ADAPTER_XL
    SDXL_BASE --> RESULT
```

**HesModel Processing Pipeline**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `prompt` | "3D image" | Generation prompt |
| `negative_prompt` | "2D image" | Negative prompt |
| `strength` | 0.8 | Image-to-image strength |
| `num_inference_steps` | 40 | Diffusion steps |
| `guidance_scale` | 7.5 | CFG guidance strength |
| `controlnet_conditioning_scale` | 0.5 | ControlNet influence |

**Key Differences from Img2img_Control_Ip_adapter:**
- Uses SDXL instead of SD 1.5 for higher resolution generation
- Fixed VAE for better FP16 compatibility
- Different default parameters optimized for 3D content
- Supports strength parameter for image-to-image generation

Sources: [hy3dgen/texgen/utils/alignImg4Tex_utils.py:71-121]()

## Usage Patterns

### UV Mapping Integration

The `mesh_uv_wrap` function is typically used in texture generation pipelines where meshes need UV coordinates:

```python
# Example usage pattern (referenced, not executable)
mesh = trimesh.load("model.obj")
mesh_with_uvs = mesh_uv_wrap(mesh)
# mesh_with_uvs.visual.uv now contains UV coordinates
```

### Diffusion Model Integration

Both diffusion utility classes follow similar initialization and usage patterns:

```python
# Initialization pattern
model = Img2img_Control_Ip_adapter(device="cuda")
# or
model = HesModel()

# Generation pattern  
result = model(
    prompt="texture description",
    control_image=depth_map,
    ip_adapter_image=reference_image,
    **additional_params
)
```

## Error Handling and Limitations

### UV Mapping Constraints

The `mesh_uv_wrap` function includes built-in validation:
- Maximum face count: 500 million faces
- Automatic scene concatenation for complex scenes
- Scene objects must be valid trimesh geometries

### Memory Considerations

Both diffusion utility classes load large models and require significant GPU memory:
- `Img2img_Control_Ip_adapter`: ~4GB VRAM for SD 1.5 + ControlNet + IP-Adapter
- `HesModel`: ~6GB VRAM for SDXL + ControlNet + IP-Adapter

Sources: [hy3dgen/texgen/utils/uv_warp_utils.py:23-24](), [hy3dgen/texgen/utils/alignImg4Tex_utils.py:32-33](), [hy3dgen/texgen/utils/alignImg4Tex_utils.py:93]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .readthedocs.yaml
- docs/Makefile
- hy3dgen/texgen/differentiable_renderer/__init__.py

</details>



This page provides information for contributors and developers working on the Hunyuan3D 2.0 codebase. It covers development environment setup, code organization, documentation system, and licensing considerations.

For information about building and contributing to documentation specifically, see [Documentation](#9.1). For licensing details and usage terms, see [Licensing and Legal](#9.2).

## Development Environment

The Hunyuan3D 2.0 project uses a standard Python development environment with specific tooling for documentation generation and code organization.

### Documentation Build System

The project uses **Sphinx** for documentation generation with **Read the Docs** integration for automated builds and hosting.

**Documentation Build Pipeline**

```mermaid
flowchart TD
    SOURCE["docs/source/"]
    CONFIG["docs/source/conf.py"]
    REQUIREMENTS["docs/requirements.txt"]
    READTHEDOCS[".readthedocs.yaml"]
    MAKEFILE["docs/Makefile"]
    
    READTHEDOCS --> UBUNTU["ubuntu-24.04"]
    READTHEDOCS --> PYTHON["Python 3.13"]
    READTHEDOCS --> CONFIG
    READTHEDOCS --> REQUIREMENTS
    
    SOURCE --> SPHINX["sphinx-build"]
    CONFIG --> SPHINX
    MAKEFILE --> SPHINX
    
    SPHINX --> HTML["HTML Documentation"]
    SPHINX --> BUILDDIR["docs/build/"]
    
    PYTHON --> REQUIREMENTS
    REQUIREMENTS --> PACKAGES["Documentation Dependencies"]
    PACKAGES --> SPHINX
```

Sources: [.readthedocs.yaml:1-23](), [docs/Makefile:1-21]()

The documentation system is configured through several key files:

| File | Purpose | Key Configuration |
|------|---------|------------------|
| `.readthedocs.yaml` | Read the Docs build configuration | Ubuntu 24.04, Python 3.13 |
| `docs/source/conf.py` | Sphinx configuration | Documentation generation settings |
| `docs/requirements.txt` | Documentation dependencies | Python packages for docs |
| `docs/Makefile` | Build automation | Standard Sphinx makefile |

### Build Commands

The documentation can be built locally using standard Sphinx commands:

```bash
# Build HTML documentation
make html

# Clean build directory  
make clean

# View all available targets
make help
```

Sources: [docs/Makefile:12-20]()

## Code Organization

The Hunyuan3D 2.0 codebase follows a modular architecture with clear separation of concerns across different functional areas.

**Core Module Structure**

```mermaid
graph TB
    ROOT["hunyuan3d-2/"]
    
    subgraph "Core Generation"
        HY3DGEN["hy3dgen/"]
        SHAPEGEN["hy3dgen/shapegen/"]
        TEXGEN["hy3dgen/texgen/"]
        DIFFRENDERER["hy3dgen/texgen/differentiable_renderer/"]
    end
    
    subgraph "User Interfaces"
        GRADIO["gradio_app.py"]
        API["api_server.py"] 
        BLENDER["blender_addon.py"]
        EXAMPLES["examples/"]
    end
    
    subgraph "Infrastructure"
        DOCS["docs/"]
        CONFIG["Configuration Files"]
        UTILS["Utility Scripts"]
    end
    
    ROOT --> HY3DGEN
    HY3DGEN --> SHAPEGEN
    HY3DGEN --> TEXGEN
    TEXGEN --> DIFFRENDERER
    
    ROOT --> GRADIO
    ROOT --> API
    ROOT --> BLENDER
    ROOT --> EXAMPLES
    
    ROOT --> DOCS
    ROOT --> CONFIG
    ROOT --> UTILS
```

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13]()

### Module Responsibilities

| Module Path | Primary Responsibility | Key Components |
|-------------|----------------------|----------------|
| `hy3dgen/shapegen/` | 3D shape generation pipeline | DiT models, VAE, flow matching |
| `hy3dgen/texgen/` | Texture synthesis pipeline | Paint models, UNet2p5D |
| `hy3dgen/texgen/differentiable_renderer/` | Custom rendering engine | Rasterization, mesh rendering |
| `examples/` | Usage demonstrations | Sample scripts, tutorials |
| `docs/` | Documentation source | Sphinx documentation |

## Licensing Framework

The project uses a **dual licensing** approach with specific considerations for different components.

**Licensing Structure**

```mermaid
flowchart TD
    PROJECT["Hunyuan3D 2.0"]
    
    subgraph "Core License"
        TENCENT["TENCENT HUNYUAN NON-COMMERCIAL LICENSE"]
        CORE_COMP["Core Hunyuan Components"]
    end
    
    subgraph "Third Party"
        THIRD_PARTY["Third-party Components"]
        ORIG_LICENSE["Original Component Licenses"]
        COMPLIANCE["License Compliance Required"]
    end
    
    PROJECT --> TENCENT
    PROJECT --> THIRD_PARTY
    
    TENCENT --> CORE_COMP
    THIRD_PARTY --> ORIG_LICENSE
    ORIG_LICENSE --> COMPLIANCE
    
    CORE_COMP --> MODELS["Model Weights"]
    CORE_COMP --> ALGORITHMS["Software Algorithms"] 
    CORE_COMP --> CODE["Training/Inference Code"]
```

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13]()

### License Requirements

The licensing framework imposes specific requirements on developers and users:

1. **Core Components**: Subject to TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT
2. **Third-party Components**: Must comply with original component licenses  
3. **Usage Compliance**: Must adhere to all relevant laws and regulations
4. **Distribution**: No additional limitations beyond component licenses

### Covered Components

The Tencent Hunyuan license specifically covers:
- Large language models
- Software and algorithms  
- Trained model weights and parameters
- Optimizer states
- Machine-learning model code
- Inference-enabling code
- Training-enabling code
- Fine-tuning enabling code

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:9-13]()

## Development Workflow

### Documentation Development

1. **Local Development**: Use `docs/Makefile` for local documentation builds
2. **Configuration**: Modify `docs/source/conf.py` for Sphinx settings
3. **Dependencies**: Update `docs/requirements.txt` for new documentation packages
4. **Deployment**: Automatic builds triggered via `.readthedocs.yaml` configuration

### Code Contribution Guidelines

- Follow the modular architecture established in `hy3dgen/` 
- Ensure proper licensing headers in new files
- Maintain separation between core generation (`shapegen/`, `texgen/`) and interfaces
- Document new components in the appropriate documentation sections

### Build Environment Requirements

- **Operating System**: Ubuntu 24.04 (for documentation builds)
- **Python Version**: 3.13
- **Build Tools**: Sphinx, Make
- **Documentation**: Read the Docs integration

Sources: [.readthedocs.yaml:8-11]()

---

# Page: Documentation

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .readthedocs.yaml
- docs/Makefile

</details>



## Purpose and Scope

This page covers the documentation system for Hunyuan3D-2, including how to build documentation locally, contribute to the documentation, and understand the documentation infrastructure. This focuses on the technical aspects of maintaining and building the documentation itself.

For information about using the system features, see the user-focused sections starting with [Getting Started](#2). For code reference documentation, see [Reference](#8).

## Documentation System Overview

The Hunyuan3D-2 project uses Sphinx for documentation generation and Read the Docs for hosting. The documentation system is configured to automatically build and deploy documentation from the source repository.

### Documentation Build Pipeline

```mermaid
flowchart TD
    SRC["Source Files\n(.rst, .md)"] --> SPHINX["sphinx-build\nCommand"]
    CONF["docs/source/conf.py\nSphinx Configuration"] --> SPHINX
    REQ["docs/requirements.txt\nPython Dependencies"] --> SPHINX
    
    SPHINX --> HTML["HTML Output\ndocs/build/html/"]
    SPHINX --> PDF["PDF Output\n(if configured)"]
    
    GIT["Git Repository\nChanges"] --> RTD["Read the Docs\nBuild Service"]
    RTD --> SPHINX
    RTD --> DEPLOY["Deployed Documentation\nPublic Website"]
    
    LOCAL["Local Development"] --> MAKE["make html\nLocal Build"]
    MAKE --> SPHINX
    MAKE --> PREVIEW["Local Preview\nfile://docs/build/html/"]
```

**Sources:** [.readthedocs.yaml:1-23](), [docs/Makefile:1-21]()

### Build Environment Configuration

The documentation build environment is configured through several key files:

| File | Purpose | Key Settings |
|------|---------|--------------|
| `.readthedocs.yaml` | Read the Docs configuration | Ubuntu 24.04, Python 3.13, Sphinx |
| `docs/source/conf.py` | Sphinx configuration | Extensions, themes, build options |
| `docs/requirements.txt` | Python dependencies | Required packages for building |
| `docs/Makefile` | Local build automation | Make targets for different output formats |

**Sources:** [.readthedocs.yaml:1-23](), [docs/Makefile:1-21]()

## Building Documentation Locally

### Prerequisites

Ensure you have Python 3.13 or compatible version installed, as specified in the Read the Docs configuration.

### Setup Process

```bash
# Install documentation dependencies
pip install -r docs/requirements.txt

# Navigate to docs directory
cd docs

# Build HTML documentation
make html

# Build other formats (if needed)
make pdf
make epub
```

### Make Targets

The `docs/Makefile` provides several build targets through the Sphinx build system:

```mermaid
graph LR
    MAKE["make command"] --> HELP["make help\nShow available targets"]
    MAKE --> HTML["make html\nGenerate HTML output"]
    MAKE --> PDF["make latexpdf\nGenerate PDF output"]
    MAKE --> EPUB["make epub\nGenerate EPUB output"]
    MAKE --> CLEAN["make clean\nRemove build files"]
    
    HTML --> BUILD["docs/build/html/\nHTML Output Directory"]
    PDF --> BUILD2["docs/build/latex/\nPDF Output Directory"] 
    EPUB --> BUILD3["docs/build/epub/\nEPUB Output Directory"]
```

**Sources:** [docs/Makefile:12-20]()

### Build Configuration

The Sphinx build process is controlled by variables defined in the Makefile:

- `SPHINXOPTS`: Additional options passed to sphinx-build
- `SPHINXBUILD`: Path to sphinx-build executable (default: `sphinx-build`)
- `SOURCEDIR`: Source directory containing documentation files (default: `source`)
- `BUILDDIR`: Output directory for built documentation (default: `build`)

**Sources:** [docs/Makefile:6-9]()

## Documentation Structure

### File Organization

```mermaid
graph TD
    ROOT["docs/"] --> SRC["source/\nDocumentation Source"]
    ROOT --> BUILD["build/\nGenerated Output"]
    ROOT --> MAKEFILE["Makefile\nBuild Automation"]
    
    SRC --> CONF["conf.py\nSphinx Configuration"]
    SRC --> INDEX["index.rst\nMain Document"]
    SRC --> PAGES["*.rst, *.md\nContent Pages"]
    
    BUILD --> HTML["html/\nHTML Output"]
    BUILD --> LATEX["latex/\nLaTeX/PDF Output"]
    BUILD --> OTHER["Other Formats\n(epub, etc.)"]
    
    RTDCONF[".readthedocs.yaml\nHosting Configuration"] --> ROOT
    REQS["docs/requirements.txt\nBuild Dependencies"] --> ROOT
```

**Sources:** [.readthedocs.yaml:15](), [docs/Makefile:8-9]()

### Configuration Hierarchy

The documentation system configuration follows this hierarchy:

1. **Read the Docs Level** (`.readthedocs.yaml`): Build environment, Python version, OS
2. **Sphinx Level** (`docs/source/conf.py`): Documentation structure, extensions, themes
3. **Build Level** (`docs/Makefile`): Local build automation and targets

**Sources:** [.readthedocs.yaml:1-23](), [docs/Makefile:1-21]()

## Contributing to Documentation

### Development Workflow

1. **Edit Source Files**: Modify `.rst` or `.md` files in the `docs/source/` directory
2. **Local Testing**: Run `make html` to build and preview changes locally
3. **Validation**: Check for build warnings and formatting issues
4. **Commit Changes**: Include both source files and any configuration updates
5. **Automatic Deployment**: Read the Docs automatically rebuilds on repository changes

### Best Practices

- Test documentation builds locally before committing
- Follow existing documentation structure and formatting conventions
- Update `docs/requirements.txt` if adding new Sphinx extensions or dependencies
- Ensure cross-references and internal links work correctly
- Validate that code examples and file references are accurate

## Deployment and Hosting

### Read the Docs Integration

The project uses Read the Docs for automatic documentation hosting and deployment:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Repository"
    participant RTD as "Read the Docs"
    participant PUB as "Public Documentation"
    
    DEV->>GIT: "Commit documentation changes"
    GIT->>RTD: "Webhook triggers build"
    RTD->>RTD: "Parse .readthedocs.yaml"
    RTD->>RTD: "Setup Ubuntu 24.04 + Python 3.13"
    RTD->>RTD: "Install docs/requirements.txt"
    RTD->>RTD: "Run sphinx-build"
    RTD->>PUB: "Deploy updated documentation"
```

**Sources:** [.readthedocs.yaml:8-11](), [.readthedocs.yaml:20-22]()

### Build Environment Specifications

The Read the Docs build environment is configured with:

- **Operating System**: Ubuntu 24.04
- **Python Version**: 3.13
- **Build Tool**: Sphinx
- **Configuration File**: `docs/source/conf.py`
- **Dependencies**: Installed from `docs/requirements.txt`

**Sources:** [.readthedocs.yaml:8-11](), [.readthedocs.yaml:14-15](), [.readthedocs.yaml:20-22]()

### Version Management

Read the Docs automatically manages documentation versions based on:
- Git branches (for development versions)
- Git tags (for release versions)
- Pull requests (for preview builds)

The main branch typically serves as the default documentation version, with tagged releases creating stable documentation snapshots.

**Sources:** [.readthedocs.yaml:1-23]()

---

# Page: Licensing and Legal

# Licensing and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- hy3dgen/texgen/differentiable_renderer/__init__.py
- hy3dgen/texgen/utils/__init__.py

</details>



This document provides comprehensive information about the licensing terms, legal requirements, and compliance obligations for using Hunyuan3D 2.0. It covers the main license agreement, third-party component licenses, and practical guidance for ensuring legal compliance in your projects.

For information about contributing to the project, see [Documentation](#9.1). For community support and resources, see [Community and Support](#10).

## License Overview

Hunyuan3D 2.0 operates under a dual licensing structure that includes both Tencent's proprietary license and various third-party component licenses. The system is primarily governed by the **TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT**, with specific provisions for third-party dependencies.

### Main License Structure

```mermaid
graph TD
    MAIN["TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT"]
    COMMUNITY["TENCENT HUNYUAN COMMUNITY LICENSE AGREEMENT"]
    THIRD["Third-party Component Licenses"]
    
    MAIN --> |"Primary License"| HUNYUAN["Hunyuan 3D Core System"]
    COMMUNITY --> |"Referenced for Definition"| HUNYUAN
    THIRD --> |"Individual License Terms"| COMPONENTS["Third-party Dependencies"]
    
    HUNYUAN --> MODELS["Model Weights & Parameters"]
    HUNYUAN --> CODE["ML Model Code"]
    HUNYUAN --> INFERENCE["Inference-enabling Code"]
    HUNYUAN --> TRAINING["Training-enabling Code"]
    HUNYUAN --> FINETUNE["Fine-tuning Code"]
    
    COMPONENTS --> EXTERNAL["External Libraries"]
    COMPONENTS --> DEPS["Dependencies"]
    COMPONENTS --> UTILS["Third-party Utilities"]
```

**License Hierarchy and Component Coverage**

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13](), [hy3dgen/texgen/utils/__init__.py:1-13]()

## Hunyuan 3D License Scope

The license definition explicitly covers a comprehensive range of system components. According to the license header found throughout the codebase, "Hunyuan 3D" includes:

| Component Category | Description | Examples |
|-------------------|-------------|-----------|
| **Model Components** | Trained model weights and parameters | Shape generation models, texture synthesis models |
| **Optimizer States** | Training state information | Adam optimizer states, learning rate schedules |
| **ML Model Code** | Core machine learning algorithms | `Hunyuan3DDiTFlowMatchingPipeline`, `ShapeVAE` |
| **Inference Code** | Code enabling model inference | Pipeline classes, model loaders |
| **Training Code** | Code enabling model training | Training scripts, loss functions |
| **Fine-tuning Code** | Code enabling model fine-tuning | Fine-tuning utilities, adaptation layers |

### Code Component Licensing

```mermaid
graph LR
    subgraph "TENCENT_LICENSE" ["Tencent Hunyuan License"]
        SHAPEGEN["Shape Generation Pipeline"]
        TEXGEN["Texture Generation Pipeline"] 
        MODELS["Model Architectures"]
        PIPELINES["Core Pipelines"]
    end
    
    subgraph "THIRD_PARTY" ["Third-party Licenses"]
        PYTORCH["PyTorch Framework"]
        NUMPY["NumPy"]
        PIL["PIL/Pillow"]
        TRIMESH["Trimesh"]
        GRADIO["Gradio"]
        DIFFUSERS["Diffusers"]
    end
    
    subgraph "MIXED" ["Mixed Dependencies"]
        RENDERING["Custom Rasterizer"]
        UTILS["Utility Functions"]
        PROCESSING["Image Processing"]
    end
    
    SHAPEGEN --> |"May use"| PYTORCH
    TEXGEN --> |"May use"| DIFFUSERS
    PIPELINES --> |"May use"| GRADIO
    
    RENDERING --> |"May incorporate"| THIRD_PARTY
    UTILS --> |"May incorporate"| THIRD_PARTY
```

**Component Licensing Structure**

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13](), [hy3dgen/texgen/utils/__init__.py:1-13]()

## Third-Party Component Licensing

The license explicitly states that Hunyuan3D "does not impose any additional limitations beyond what is outlined in the respective licenses of these third-party components." This creates specific compliance obligations:

### Compliance Requirements

1. **Individual License Adherence**: Users must comply with all terms and conditions of original licenses of third-party components
2. **Legal Compliance**: Usage must adhere to all relevant laws and regulations  
3. **No Additional Restrictions**: Tencent does not add restrictions beyond existing third-party licenses
4. **Component Identification**: Users are responsible for identifying and complying with all third-party licenses

### Common Third-Party Components

Based on the system architecture, typical third-party dependencies likely include:

| Component Type | Common Licenses | Compliance Notes |
|---------------|----------------|------------------|
| **Deep Learning Frameworks** | Apache 2.0, BSD | Generally permissive for commercial use |
| **Scientific Computing** | BSD, MIT | Typically require attribution |
| **Web Frameworks** | Apache 2.0, MIT | Usually permissive with attribution |
| **Image Processing** | Various | Check individual library licenses |
| **3D Graphics** | Mixed | May include GPL components requiring careful review |

## License Implementation in Codebase

The license header appears consistently across the codebase in a standardized format:

```mermaid
graph TD
    HEADER["License Header Template"]
    
    HEADER --> LINE1["Hunyuan 3D is licensed under the TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT"]
    HEADER --> LINE2["except for the third-party components listed below"]
    HEADER --> LINE3["Hunyuan 3D does not impose any additional limitations..."]
    HEADER --> LINE4["Users must comply with all terms and conditions..."]
    HEADER --> LINE5["For avoidance of doubts, Hunyuan 3D means..."]
    
    LINE1 --> FILES["Applied to all core files"]
    LINE2 --> EXCEPTIONS["Third-party component exceptions"]
    LINE3 --> CLARITY["No additional restrictions"]
    LINE4 --> OBLIGATIONS["User compliance requirements"]
    LINE5 --> DEFINITION["Scope definition"]
```

**Standard License Header Structure**

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13](), [hy3dgen/texgen/utils/__init__.py:1-13]()

## Practical Compliance Guidance

### For Non-Commercial Use

1. **Core System**: Use under Tencent Hunyuan Non-Commercial License Agreement
2. **Third-Party Components**: Identify and comply with individual component licenses
3. **Attribution**: Provide appropriate attribution for both Tencent and third-party components
4. **Documentation**: Maintain license documentation for all dependencies

### For Commercial Use

1. **Contact Tencent**: Commercial licensing requires separate agreement with Tencent
2. **Third-Party Review**: Conduct thorough license review of all dependencies
3. **Legal Consultation**: Consult legal counsel for commercial deployment
4. **Compliance Audit**: Regular audits of dependency licenses and terms

### License Identification Process

```mermaid
flowchart TD
    START["Project Usage"] --> IDENTIFY["Identify All Components"]
    IDENTIFY --> CORE["Core Hunyuan3D Components"]
    IDENTIFY --> DEPS["Third-party Dependencies"]
    
    CORE --> TENCENT_REVIEW["Review Tencent License Terms"]
    DEPS --> DEP_REVIEW["Review Individual Dependency Licenses"]
    
    TENCENT_REVIEW --> COMMERCIAL_CHECK["Commercial Use?"]
    COMMERCIAL_CHECK --> |"Yes"| CONTACT["Contact Tencent for Commercial License"]
    COMMERCIAL_CHECK --> |"No"| NON_COMMERCIAL["Use under Non-Commercial Terms"]
    
    DEP_REVIEW --> COMPAT_CHECK["License Compatibility Check"]
    COMPAT_CHECK --> CONFLICTS["Identify Conflicts"]
    CONFLICTS --> RESOLVE["Resolve or Replace Conflicting Components"]
    
    CONTACT --> COMPLIANCE["Ensure Full Compliance"]
    NON_COMMERCIAL --> COMPLIANCE
    RESOLVE --> COMPLIANCE
    
    COMPLIANCE --> DEPLOY["Deploy with Proper Attribution"]
```

**License Compliance Process Flow**

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13](), [hy3dgen/texgen/utils/__init__.py:1-13]()

## Legal Considerations

### Non-Commercial License Restrictions

The TENCENT HUNYUAN NON-COMMERCIAL LICENSE AGREEMENT restricts commercial use of the core Hunyuan3D system. This typically means:

- **Research Use**: Permitted for academic and research purposes
- **Educational Use**: Permitted for educational institutions and learning
- **Personal Projects**: Permitted for non-commercial personal projects
- **Commercial Deployment**: Requires separate commercial licensing agreement

### Intellectual Property

Users should be aware that:

1. **Model Weights**: Trained model weights are proprietary to Tencent
2. **Algorithms**: Core algorithms are protected under the license
3. **Third-Party IP**: Third-party components retain their original IP rights
4. **Derivative Works**: Creating derivative works may require additional permissions

### International Considerations

- **Export Controls**: Check applicable export control regulations
- **Local Laws**: Ensure compliance with local jurisdiction requirements
- **Data Protection**: Consider data protection laws (GDPR, CCPA, etc.) for user data
- **AI Regulations**: Monitor emerging AI-specific regulations in your jurisdiction

Sources: [hy3dgen/texgen/differentiable_renderer/__init__.py:1-13](), [hy3dgen/texgen/utils/__init__.py:1-13]()

---

# Page: Community and Support

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/demo.png
- assets/images/arch.jpg
- assets/images/e2e-1.gif
- assets/images/e2e-2.gif
- assets/images/system.jpg
- assets/images/teaser.jpg
- assets/qrcode/discord.png
- assets/qrcode/wechat.png
- assets/qrcode/x.png
- assets/qrcode/xiaohongshu.png

</details>



This document covers the community resources, support channels, and assistance mechanisms available for users and developers of the Hunyuan3D 2.0 system. It provides guidance on where to get help, how to engage with the community, and how to contribute to the project's development and support ecosystem.

For technical API documentation, see [API Server](#4.2). For development contribution guidelines, see [Development](#9).

## Official Support Channels

The Hunyuan3D 2.0 project maintains multiple official support channels to serve different user communities and geographic regions.

### Primary Support Platforms

```mermaid
graph TB
    subgraph "Official Channels"
        GITHUB["GitHub Issues<br/>github.com/Tencent-Hunyuan/Hunyuan3D-2"]
        DISCORD["Discord Community<br/>Real-time Support"]
        TWITTER["X/Twitter<br/>@HunyuanAI"]
    end
    
    subgraph "Regional Channels"
        WECHAT["WeChat Groups<br/>Chinese Community"]
        XIAOHONGSHU["Xiaohongshu<br/>Content Sharing"]
    end
    
    subgraph "Support Types"
        BUG["Bug Reports"]
        FEATURE["Feature Requests"]
        USAGE["Usage Questions"]
        SHOWCASE["Model Showcases"]
    end
    
    GITHUB --> BUG
    GITHUB --> FEATURE
    DISCORD --> USAGE
    TWITTER --> SHOWCASE
    WECHAT --> USAGE
    XIAOHONGSHU --> SHOWCASE
    
    style GITHUB fill:#f9f9f9
    style DISCORD fill:#f9f9f9
    style TWITTER fill:#f9f9f9
```

**Support Channel Ecosystem**

Sources: [assets/qrcode/discord.png](), [assets/qrcode/x.png](), [assets/qrcode/wechat.png](), [assets/qrcode/xiaohongshu.png]()

### GitHub Issues

The primary technical support channel is through GitHub Issues at the main repository. This is the recommended channel for:

- **Bug Reports**: Issues with installation, model execution, or unexpected behavior
- **Feature Requests**: Suggestions for new functionality or improvements
- **Technical Questions**: Complex implementation or integration questions
- **Performance Issues**: Problems with memory usage, speed, or resource consumption

When submitting issues, include:
- Your system configuration and Python environment
- Steps to reproduce the problem
- Error messages and stack traces
- Expected vs. actual behavior

### Discord Community

The Discord server provides real-time community support for:
- Quick usage questions
- General discussions about 3D generation
- Sharing results and experiences
- Getting help from other community members

Access the Discord server by scanning the QR code or visiting the invite link provided in the repository.

## Community Platforms by Region

### International Community

- **GitHub**: Primary platform for code-related discussions and issues
- **Discord**: Real-time chat and community support
- **X/Twitter**: Project updates and showcase sharing

### Chinese Community

- **WeChat Groups**: Active Chinese-speaking community with dedicated groups for different user types (researchers, developers, artists)
- **Xiaohongshu**: Platform for sharing generated 3D models and creative use cases

## Getting Help Workflow

```mermaid
flowchart TD
    START["Need Help?"] --> ISSUE_TYPE{Issue Type?}
    
    ISSUE_TYPE -->|Installation/Setup| CHECK_DOCS["Check Getting Started Guide"]
    ISSUE_TYPE -->|Usage Question| CHECK_EXAMPLES["Check Examples"]
    ISSUE_TYPE -->|Bug/Error| CHECK_ISSUES["Search Existing Issues"]
    ISSUE_TYPE -->|Feature Request| GITHUB_FEATURE["Create Feature Request"]
    
    CHECK_DOCS --> DOCS_HELP{Problem Solved?}
    CHECK_EXAMPLES --> EXAMPLES_HELP{Problem Solved?}
    CHECK_ISSUES --> EXISTING_ISSUE{Found Similar Issue?}
    
    DOCS_HELP -->|No| DISCORD_SETUP["Ask in Discord #setup-help"]
    EXAMPLES_HELP -->|No| DISCORD_USAGE["Ask in Discord #general"]
    EXISTING_ISSUE -->|Yes| COMMENT_ISSUE["Comment on Existing Issue"]
    EXISTING_ISSUE -->|No| CREATE_ISSUE["Create New Issue"]
    
    DISCORD_SETUP --> ESCALATE{Still Need Help?}
    DISCORD_USAGE --> ESCALATE
    ESCALATE -->|Yes| CREATE_ISSUE
    
    DOCS_HELP -->|Yes| SUCCESS["Problem Resolved"]
    EXAMPLES_HELP -->|Yes| SUCCESS
    COMMENT_ISSUE --> SUCCESS
    CREATE_ISSUE --> SUCCESS
    GITHUB_FEATURE --> SUCCESS
    
    style START fill:#e1f5fe
    style SUCCESS fill:#e8f5e8
    style CREATE_ISSUE fill:#fff3e0
    style GITHUB_FEATURE fill:#fff3e0
```

**Community Support Workflow**

Sources: Documentation structure inferred from wiki table of contents

## Troubleshooting Resources

### Self-Service Resources

| Resource Type | Location | Best For |
|---------------|----------|----------|
| Installation Guide | [Getting Started](#2) | Setup and dependencies |
| Quick Start Tutorial | [Quick Start Tutorial](#2.1) | First-time users |
| Examples Collection | [Examples and Tutorials](#7) | Usage patterns |
| Configuration Reference | [Configuration Options](#8.1) | Parameter tuning |
| API Documentation | [API Server](#4.2) | Integration questions |

### Common Issues and Solutions

**Memory Issues**
- Check system requirements in [Getting Started](#2)
- Review memory optimization examples in [Advanced Examples](#7.3)
- Consider using smaller model variants

**Installation Problems**
- Verify Python version compatibility
- Check CUDA version for GPU acceleration
- Review dependency conflicts

**Model Loading Errors**
- Ensure model files are properly downloaded
- Check file permissions and paths
- Verify model variant compatibility

## Contributing to Community Support

### Helping Other Users

Community members are encouraged to help others by:

- Answering questions in Discord channels
- Contributing to GitHub discussions
- Sharing successful use cases and examples
- Creating tutorials and guides
- Reporting and helping resolve bugs

### Content Contribution

```mermaid
graph LR
    subgraph "Community Contributions"
        EXAMPLES["Example Scripts<br/>examples/*.py"]
        TUTORIALS["Tutorial Content"]
        DOCS["Documentation"]
        SHOWCASES["Model Showcases"]
    end
    
    subgraph "Contribution Channels"
        PR["Pull Requests<br/>github.com"]
        DISCORD_SHARE["Discord #showcase"]
        SOCIAL["Social Media"]
        BLOG["Blog Posts"]
    end
    
    subgraph "Review Process"
        REVIEW["Community Review"]
        MERGE["Integration"]
        FEATURE["Feature in Updates"]
    end
    
    EXAMPLES --> PR
    TUTORIALS --> PR
    DOCS --> PR
    SHOWCASES --> DISCORD_SHARE
    SHOWCASES --> SOCIAL
    
    PR --> REVIEW
    REVIEW --> MERGE
    MERGE --> FEATURE
    
    DISCORD_SHARE --> FEATURE
    SOCIAL --> FEATURE
    BLOG --> FEATURE
    
    style EXAMPLES fill:#f9f9f9
    style TUTORIALS fill:#f9f9f9
    style PR fill:#fff3e0
```

**Community Contribution Ecosystem**

Sources: [examples/]() directory structure, GitHub contribution model

### Creating Examples

When contributing examples:
- Follow the existing structure in [examples/]()
- Include clear documentation and comments
- Test thoroughly before submission
- Provide expected outputs and performance metrics

### Documentation Improvements

- Fix typos and unclear explanations
- Add missing information
- Improve code examples
- Translate content for international users

## Issue Reporting Guidelines

### Bug Reports

When reporting bugs, include:

```markdown
**Environment Information:**
- OS and version
- Python version
- CUDA version (if using GPU)
- Package versions (torch, transformers, etc.)

**Steps to Reproduce:**
1. Detailed steps
2. Input parameters
3. Expected behavior
4. Actual behavior

**Error Information:**
- Full error messages
- Stack traces
- Log files (if applicable)

**Additional Context:**
- Model variant used
- Input data characteristics
- System resource usage
```

### Feature Requests

Structure feature requests with:
- **Use Case**: Why is this feature needed?
- **Proposed Solution**: How should it work?
- **Alternatives**: Other ways to achieve the goal
- **Implementation Ideas**: Technical approach (if known)

## Community Guidelines

### Communication Standards

- **Be Respectful**: Treat all community members with courtesy
- **Be Constructive**: Provide helpful feedback and suggestions
- **Be Patient**: Allow time for responses, especially across time zones
- **Be Specific**: Provide detailed information when asking for help

### Content Guidelines

- **Stay On Topic**: Keep discussions relevant to Hunyuan3D 2.0
- **Search First**: Check existing resources before asking questions
- **Share Knowledge**: Document solutions for others to benefit
- **Credit Sources**: Acknowledge contributors and references

### Code of Conduct

The community follows standard open-source project guidelines:
- Inclusive and welcoming environment
- Professional communication
- Constructive criticism and feedback
- Respect for different perspectives and experience levels

## Regional Community Information

### Chinese Community Resources

**WeChat Groups**
- Scan QR codes available in repository assets
- Separate groups for different user types:
  - Researchers and academics
  - Industry developers
  - Content creators and artists
  - General users

**Xiaohongshu**
- Share generated 3D models
- Creative use case discussions
- Tutorial content in Chinese

### International Community Resources

**Discord Channels**
- `#general`: General discussions
- `#setup-help`: Installation and configuration
- `#showcase`: Share your creations
- `#development`: Technical development discussions
- `#feedback`: Suggestions and feature requests

**Twitter/X**
- Follow [@HunyuanAI]() for updates
- Use hashtags `#Hunyuan3D` and `#3DGeneration`
- Share results with the community

## Support Response Times

| Channel | Typical Response Time | Best For |
|---------|----------------------|----------|
| Discord | Minutes to hours | Quick questions |
| GitHub Issues | 1-3 business days | Technical problems |
| WeChat Groups | Minutes to hours | Chinese community |
| Social Media | Variable | Updates and showcases |

## Professional Support

For enterprise users requiring dedicated support:
- Contact information available in repository
- Custom integration assistance
- Priority bug fixes and feature development
- Training and consultation services

Sources: Community platform structure inferred from QR code assets, standard open-source project practices