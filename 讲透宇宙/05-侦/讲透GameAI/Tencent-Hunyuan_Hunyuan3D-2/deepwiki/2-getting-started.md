<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/Hunyuan3D-2 · page 2 Getting Started · fetched 2026-11-12 -->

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

