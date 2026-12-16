<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 2 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an overview of how to begin using the Qwen-Image-Layered system. It covers the prerequisites, installation process, and basic workflow for decomposing images into editable RGBA layers. For detailed installation instructions, see [Installation and Dependencies](#2.1). For a complete code example, see [Quick Start Tutorial](#2.2).

The Qwen-Image-Layered system requires model weights to be downloaded from external repositories, several Python dependencies to be installed, and CUDA-capable hardware for optimal performance. This page outlines the essential steps to get the system operational.

## System Requirements

The following requirements must be met before using the system:

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| **Python Version** | 3.8+ | Required for all dependencies |
| **Hardware** | CUDA-capable GPU | CPU inference possible but significantly slower |
| **VRAM** | 16GB+ recommended | Required for loading models in bfloat16 |
| **Operating System** | Linux, Windows, macOS | Tested primarily on Linux |
| **Disk Space** | ~20GB | For model weights and dependencies |

**Sources:** [README.md:25-31]()

## Installation Overview

The installation process consists of three main steps:

1. **Install Core Dependencies**: Ensure `transformers>=4.51.3` is installed to support the Qwen2.5-VL model architecture used by `QwenImageLayeredPipeline`
2. **Install diffusers from Source**: Install the latest version from GitHub as it contains the custom pipeline implementations
3. **Install Utility Libraries**: Install `python-pptx` for PowerPoint export functionality

For the complete installation procedure including model weight downloads, refer to [Installation and Dependencies](#2.1).

```mermaid
graph TB
    Start[["Start Installation"]]
    
    CheckPython["Verify Python 3.8+<br/>and pip installed"]
    InstallTransformers["Install transformers>=4.51.3<br/>pip install transformers"]
    InstallDiffusers["Install diffusers from GitHub<br/>pip install git+https://github.com/huggingface/diffusers"]
    InstallUtils["Install utilities<br/>pip install python-pptx"]
    DownloadModels["Download Model Weights<br/>from HuggingFace/ModelScope"]
    
    Ready[["System Ready"]]
    
    Start --> CheckPython
    CheckPython --> InstallTransformers
    InstallTransformers --> InstallDiffusers
    InstallDiffusers --> InstallUtils
    InstallUtils --> DownloadModels
    DownloadModels --> Ready
    
    style Start fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Ready fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:25-31]()

## Basic Workflow: From Installation to Image Decomposition

The typical workflow for using the system involves three stages: setup, execution, and output handling. The following diagram maps the conceptual workflow to specific code entities in the repository:

```mermaid
graph LR
    subgraph Setup["Setup Phase"]
        Import["Import QwenImageLayeredPipeline<br/>from diffusers"]
        LoadModel["pipeline = QwenImageLayeredPipeline.from_pretrained()<br/>Model: Qwen/Qwen-Image-Layered"]
        ConfigDevice["pipeline.to('cuda', torch.bfloat16)"]
    end
    
    subgraph Execution["Execution Phase"]
        LoadImage["Load Image<br/>Image.open().convert('RGBA')"]
        SetParams["Configure Parameters<br/>layers, resolution, inference_steps, etc."]
        RunPipeline["output = pipeline(**inputs)<br/>Returns output.images[0]"]
    end
    
    subgraph Output["Output Phase"]
        SaveLayers["Save RGBA Layers<br/>image.save(f'{i}.png')"]
        ExportPPTX["Optional: Export to PowerPoint<br/>via imagelist_to_pptx()"]
        EditLayers["Optional: Edit Layers<br/>via QwenImageEditPlusPipeline"]
    end
    
    Import --> LoadModel
    LoadModel --> ConfigDevice
    ConfigDevice --> LoadImage
    LoadImage --> SetParams
    SetParams --> RunPipeline
    RunPipeline --> SaveLayers
    SaveLayers --> ExportPPTX
    SaveLayers --> EditLayers
    
    style RunPipeline fill:#f0f0f0,stroke:#333,stroke-width:3px
```

**Sources:** [README.md:34-63]()

## Usage Modes

The Qwen-Image-Layered system provides three distinct interfaces for interacting with the decomposition functionality. Each mode serves different use cases:

### Python API Mode (Programmatic)

The direct Python API provides maximum flexibility and control over the decomposition process. Users import `QwenImageLayeredPipeline` from the `diffusers` library and invoke it programmatically with custom parameters.

```mermaid
graph LR
    UserCode["Your Python Script"]
    Pipeline["QwenImageLayeredPipeline"]
    Model["Model Weights<br/>Qwen/Qwen-Image-Layered"]
    Output["List of PIL.Image<br/>RGBA format"]
    
    UserCode -->|"from_pretrained()"| Pipeline
    Pipeline -->|"loads"| Model
    UserCode -->|"pipeline(**inputs)"| Pipeline
    Pipeline -->|"returns"| Output
    
    style Pipeline fill:#f0f0f0,stroke:#333,stroke-width:3px
```

**Key Code Entities:**
- Class: `QwenImageLayeredPipeline`
- Method: `from_pretrained("Qwen/Qwen-Image-Layered")`
- Method: `pipeline(**inputs)` returns list of PIL Images

See [Python API (Programmatic Interface)](#4.1) for detailed API documentation.

**Sources:** [README.md:34-63]()

### Web UI Mode (Decomposition)

The Gradio-based decomposition interface is launched via `src/app.py`. It provides an interactive web application for decomposing images without writing code.

```mermaid
graph LR
    Launch["python src/app.py"]
    GradioServer["Gradio Web Server<br/>Port 7860"]
    UserBrowser["Web Browser Interface"]
    PipelineCall["QwenImageLayeredPipeline.from_pretrained()"]
    Gallery["Image Gallery Display<br/>+ PPTX Export Button"]
    
    Launch --> GradioServer
    GradioServer --> UserBrowser
    UserBrowser -->|"Upload image + params"| PipelineCall
    PipelineCall -->|"Decomposed layers"| Gallery
    
    style GradioServer fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Key Code Entities:**
- File: `src/app.py`
- Function: Initializes `QwenImageLayeredPipeline`
- Function: `imagelist_to_pptx()` for PowerPoint export

See [Decomposition Web Interface (app.py)](#4.2) for interface documentation.

**Sources:** [README.md:65-69]()

### Web UI Mode (Editing)

The editing interface is launched via `src/tool/edit_rgba_image.py`. It enables text-guided editing of individual RGBA layers using `QwenImageEditPlusPipeline`.

```mermaid
graph LR
    Launch["python src/tool/edit_rgba_image.py"]
    GradioServer["Gradio Web Server<br/>Editing Interface"]
    UserBrowser["Web Browser"]
    EditPipeline["QwenImageEditPlusPipeline<br/>Model: Qwen/Qwen-Image-Edit-2509"]
    RMBGPipeline["RMBG Pipeline<br/>Model: briaai/RMBG-2.0"]
    OutputRGBA["Edited RGBA Layer"]
    
    Launch --> GradioServer
    GradioServer --> UserBrowser
    UserBrowser -->|"Upload layer + prompt"| EditPipeline
    EditPipeline -->|"Generated RGB"| RMBGPipeline
    RMBGPipeline -->|"Alpha mask applied"| OutputRGBA
    
    style EditPipeline fill:#f0f0f0,stroke:#333,stroke-width:2px
    style RMBGPipeline fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Key Code Entities:**
- File: `src/tool/edit_rgba_image.py`
- Class: `QwenImageEditPlusPipeline`
- Class: `AutoModelForImageSegmentation` (RMBG-2.0)

See [Editing Web Interface (edit_rgba_image.py)](#4.3) for interface documentation.

**Sources:** [README.md:71-74]()

## Model Repository Mapping

The system requires three distinct models from external repositories. Understanding which models are loaded and where they originate is essential for troubleshooting and offline deployment:

| Pipeline Class | Model Repository Path | Purpose | Loaded In |
|----------------|----------------------|---------|-----------|
| `QwenImageLayeredPipeline` | `Qwen/Qwen-Image-Layered` | Image decomposition into RGBA layers | API + `src/app.py` |
| `QwenImageEditPlusPipeline` | `Qwen/Qwen-Image-Edit-2509` | Text-guided image editing | `src/tool/edit_rgba_image.py` |
| `AutoModelForImageSegmentation` | `briaai/RMBG-2.0` | Background removal for alpha masks | `src/tool/edit_rgba_image.py` |

All models are loaded via `.from_pretrained()` methods, which automatically download weights from HuggingFace or ModelScope on first use.

**Sources:** [README.md:19](), [README.md:39]()

## Quick Reference: Common Parameters

The following parameters are frequently used when invoking `QwenImageLayeredPipeline`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | PIL.Image (RGBA) | Required | Input image to decompose |
| `layers` | int | 4 | Number of layers to generate (2-10) |
| `resolution` | int | 640 | Processing resolution (640 or 1024) |
| `num_inference_steps` | int | 50 | Diffusion sampling steps |
| `true_cfg_scale` | float | 4.0 | Guidance scale for generation |
| `cfg_normalize` | bool | True | Enable CFG normalization |
| `generator` | torch.Generator | None | RNG for reproducibility |

For complete parameter documentation, see [Input Parameters Reference](#5.2).

**Sources:** [README.md:44-55]()

## Minimal Working Example

The following code demonstrates the simplest possible usage of the decomposition pipeline:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)

# Load and decompose image
image = Image.open("input.png").convert("RGBA")
output = pipeline(image=image, layers=4, resolution=640)

# Save output layers
for i, layer in enumerate(output.images[0]):
    layer.save(f"layer_{i}.png")
```

This example corresponds to [README.md:34-63]() with minimal configuration. For a more detailed tutorial with parameter explanations, see [Quick Start Tutorial](#2.2).

**Sources:** [README.md:34-63]()

## Verification Steps

After installation, verify the system is functioning correctly:

1. **Test Model Loading**: Ensure `QwenImageLayeredPipeline.from_pretrained()` successfully downloads and loads weights
2. **Test CUDA Availability**: Verify `torch.cuda.is_available()` returns `True` for GPU acceleration
3. **Test Decomposition**: Run the minimal example above on a test image from `assets/test_images/`
4. **Verify Output**: Confirm generated layers are valid RGBA PNG files with transparency

If any step fails, consult [Installation and Dependencies](#2.1) for troubleshooting guidance.

## Next Steps

Once the system is installed and verified:

- **For detailed installation**: See [Installation and Dependencies](#2.1) for comprehensive setup instructions including offline deployment and model weight management
- **For guided tutorial**: See [Quick Start Tutorial](#2.2) for a complete walkthrough with parameter explanations
- **For understanding concepts**: See [Core Concepts](#3) to learn about RGBA decomposition, inherent editability, and variable-layer decomposition
- **For production use**: See [Python API (Programmatic Interface)](#4.1) for integration into custom workflows
- **For interactive use**: See [Decomposition Web Interface (app.py)](#4.2) to launch the Gradio UI

**Sources:** [README.md:1-129](), [LICENSE:1-202]()

---

