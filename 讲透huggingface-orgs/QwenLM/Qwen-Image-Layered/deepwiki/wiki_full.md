# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the Qwen-Image-Layered repository, explaining its purpose, core components, and capabilities. For installation instructions, see [Getting Started](#2). For detailed API documentation, see [API Reference](#10).

## Purpose and Scope

Qwen-Image-Layered is an image decomposition system that transforms a single input image into multiple RGBA layers. Each layer isolates distinct semantic or structural components, enabling independent manipulation without affecting other content. The system provides both programmatic APIs and web interfaces for decomposition and layer editing.

The system consists of three primary components:
1. **Decomposition Pipeline** - Converts images into RGBA layers using `QwenImageLayeredPipeline`
2. **Editing Pipeline** - Modifies individual layers using `QwenImageEditPlusPipeline` and `RMBG-2.0`
3. **User Interfaces** - Gradio-based web applications and Python API

Sources: [README.md:11-12]()

## What is Image Layer Decomposition

Image layer decomposition is the process of separating a single composite image into multiple RGBA (Red, Green, Blue, Alpha) layers, where each layer contains isolated visual content with transparency information. This physical isolation enables **inherent editability** - the ability to modify, reposition, resize, or delete individual layers without affecting other content.

The system supports:
- **Variable-layer decomposition**: Decompose images into 2-10 layers as needed
- **Recursive decomposition**: Further decompose individual layers into sub-layers
- **High-fidelity operations**: Resize, reposition, recolor, and delete operations with no quality loss

Sources: [README.md:11-12](), [README.md:101-107]()

## Core System Components

The repository implements three independent subsystems that work together to provide comprehensive layer manipulation capabilities:

```mermaid
graph TB
    subgraph Decomposition["Decomposition System"]
        Pipeline1["QwenImageLayeredPipeline<br/>(diffusers)"]
        UI1["src/app.py<br/>Gradio Interface"]
        API1["Python API<br/>from_pretrained()"]
    end
    
    subgraph Editing["Editing System"]
        Pipeline2["QwenImageEditPlusPipeline<br/>(diffusers)"]
        Pipeline3["RMBG-2.0<br/>Background Removal"]
        UI2["src/tool/edit_rgba_image.py<br/>Gradio Interface"]
    end
    
    subgraph Models["Model Repositories"]
        HF1["Qwen/Qwen-Image-Layered<br/>HuggingFace/ModelScope"]
        HF2["Qwen/Qwen-Image-Edit-2509<br/>HuggingFace/ModelScope"]
        HF3["briaai/RMBG-2.0<br/>HuggingFace"]
    end
    
    subgraph Output["Output Formats"]
        RGBA["RGBA PNG Layers"]
        PPTX["PowerPoint Files"]
    end
    
    HF1 --> Pipeline1
    HF2 --> Pipeline2
    HF3 --> Pipeline3
    
    Pipeline1 --> UI1
    Pipeline1 --> API1
    Pipeline2 --> UI2
    Pipeline3 --> UI2
    
    UI1 --> RGBA
    UI1 --> PPTX
    API1 --> RGBA
    UI2 --> RGBA
```

**Diagram: Core System Components and Their Relationships**

| Component | Type | Purpose | Access Method |
|-----------|------|---------|---------------|
| `QwenImageLayeredPipeline` | ML Pipeline | Decomposes images into layers | Python API, Web UI |
| `QwenImageEditPlusPipeline` | ML Pipeline | Edits layers with text prompts | Web UI only |
| `RMBG-2.0` | ML Model | Removes backgrounds from edited layers | Web UI only |
| [src/app.py]() | Gradio Application | Interactive decomposition interface | `python src/app.py` |
| [src/tool/edit_rgba_image.py]() | Gradio Application | Interactive layer editing interface | `python src/tool/edit_rgba_image.py` |

Sources: [README.md:23-63](), [README.md:65-74]()

## Primary Use Cases

The system enables several categories of image manipulation operations:

### 1. Layer-Based Editing
Physical isolation allows modifications to specific layers without affecting others. Examples include:
- **Recoloring**: Change color of isolated objects
- **Content replacement**: Swap layer content while preserving spatial relationships
- **Text revision**: Modify text layers independently

### 2. Elementary Operations
The layered structure naturally supports high-fidelity operations:
- **Deletion**: Remove unwanted objects cleanly by discarding layers
- **Resizing**: Scale objects without distortion
- **Repositioning**: Move objects freely within the canvas
- **Recoloring**: Change object colors without affecting surroundings

### 3. Flexible Decomposition
The system provides decomposition flexibility:
- **Variable layers**: Specify 2-10 layers based on content complexity
- **Recursive decomposition**: Further decompose any layer into sub-layers for infinite granularity

Sources: [README.md:76-108]()

## System Architecture Overview

The following diagram maps the complete system workflow from user interaction to file output:

```mermaid
graph LR
    subgraph Input["Input Sources"]
        UserImage["User Input<br/>RGBA Image"]
        TestImages["assets/test_images/<br/>13 sample PNG files"]
    end
    
    subgraph Interfaces["User Interfaces"]
        WebDecomp["src/app.py<br/>decompose_image()"]
        WebEdit["src/tool/edit_rgba_image.py<br/>edit_image()"]
        PythonAPI["Direct Pipeline Usage<br/>pipeline(**inputs)"]
    end
    
    subgraph Processing["Processing Pipelines"]
        DecompPipe["QwenImageLayeredPipeline<br/>from_pretrained()<br/>to() bfloat16"]
        EditPipe["QwenImageEditPlusPipeline<br/>from_pretrained()"]
        RMBGModel["RMBG-2.0<br/>torch.load()"]
    end
    
    subgraph Outputs["Output Files"]
        LayerPNG["Layer PNG Files<br/>RGBA Format"]
        PPTXFile["PowerPoint File<br/>imagelist_to_pptx()"]
        EditedLayer["Edited RGBA Layer"]
    end
    
    UserImage --> WebDecomp
    UserImage --> PythonAPI
    TestImages --> WebDecomp
    
    WebDecomp --> DecompPipe
    PythonAPI --> DecompPipe
    WebEdit --> EditPipe
    WebEdit --> RMBGModel
    
    DecompPipe --> LayerPNG
    LayerPNG --> PPTXFile
    EditPipe --> EditedLayer
    RMBGModel --> EditedLayer
```

**Diagram: System Architecture with Code Entities**

### Component Initialization

The system uses standard HuggingFace/diffusers patterns for model loading:

```python
# Decomposition pipeline initialization
from diffusers import QwenImageLayeredPipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
```

Sources: [README.md:35-41]()

### Processing Parameters

| Parameter | Type | Range | Purpose |
|-----------|------|-------|---------|
| `image` | PIL.Image | RGBA format | Input image to decompose |
| `layers` | int | 2-10 | Number of output layers |
| `resolution` | int | 640, 1024 | Processing resolution bucket |
| `num_inference_steps` | int | 50 (default) | Diffusion sampling steps |
| `true_cfg_scale` | float | 1.0-10.0 | Guidance scale for generation |
| `cfg_normalize` | bool | True/False | Enable CFG normalization |
| `generator` | torch.Generator | - | Random seed for reproducibility |

Sources: [README.md:44-55]()

### Output Structure

The decomposition pipeline returns a list of PIL Image objects in RGBA format:

```python
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]  # List of PIL.Image objects

# Save individual layers
for i, image in enumerate(output_image):
    image.save(f"{i}.png")  # Each saved as RGBA PNG
```

Sources: [README.md:57-62]()

## Data Flow Through the System

```mermaid
flowchart TD
    Start(["Input: RGBA Image"])
    
    subgraph Decomp["Decomposition Phase"]
        Load1["QwenImageLayeredPipeline.from_pretrained()"]
        Config1["Configure Parameters<br/>layers, resolution, steps"]
        Infer1["pipeline.__call__()<br/>Diffusion Inference"]
        Output1["output.images[0]<br/>List[PIL.Image]"]
    end
    
    subgraph Export["Export Phase"]
        SavePNG["image.save()<br/>PNG Files"]
        SavePPT["imagelist_to_pptx()<br/>PowerPoint Export"]
    end
    
    subgraph Edit["Editing Phase (Optional)"]
        LoadEdit["QwenImageEditPlusPipeline.from_pretrained()"]
        LoadRMBG["RMBG-2.0<br/>torch.load()"]
        Blend["Composite on Green Background"]
        Generate["EditPipeline.__call__()<br/>Generate RGB"]
        RemoveBG["RMBG-2.0 Inference<br/>Generate Alpha Mask"]
        Combine["Apply Alpha to RGB<br/>Create RGBA"]
        OutputEdit["Edited RGBA Layer"]
    end
    
    Start --> Load1
    Load1 --> Config1
    Config1 --> Infer1
    Infer1 --> Output1
    
    Output1 --> SavePNG
    Output1 --> SavePPT
    
    Output1 -.->|"Select Layer"| LoadEdit
    LoadEdit --> Blend
    Blend --> Generate
    Generate --> RemoveBG
    LoadRMBG --> RemoveBG
    Generate --> Combine
    RemoveBG --> Combine
    Combine --> OutputEdit
```

**Diagram: Complete Data Flow with Function/Method Names**

The system follows a three-phase workflow:

1. **Decomposition Phase**: Input image → `QwenImageLayeredPipeline` → RGBA layers
2. **Export Phase**: RGBA layers → PNG files or PowerPoint presentation
3. **Editing Phase**: Individual layer → text-guided editing → background removal → edited RGBA layer

Sources: [README.md:34-63](), [README.md:71-74]()

## Model Resources and Locations

All models are hosted on HuggingFace and ModelScope repositories:

| Model | HuggingFace ID | Purpose | Size |
|-------|----------------|---------|------|
| Qwen-Image-Layered | `Qwen/Qwen-Image-Layered` | Image decomposition | Large diffusion model |
| Qwen-Image-Edit | `Qwen/Qwen-Image-Edit-2509` | Layer editing | Large diffusion model |
| RMBG-2.0 | `briaai/RMBG-2.0` | Background removal | Segmentation model |

Models are loaded using `from_pretrained()` and deployed to CUDA with `bfloat16` precision for optimal performance.

Sources: [README.md:19-20](), [README.md:39]()

## Key Technical Requirements

The system requires:
- **transformers ≥ 4.51.3** - For Qwen2.5-VL support
- **diffusers** (latest from GitHub) - Core pipeline implementation
- **python-pptx** - PowerPoint export functionality
- **PyTorch with CUDA** - GPU acceleration (bfloat16 support)
- **Gradio** - Web interface framework

For detailed installation instructions, see [Installation and Dependencies](#2.1).

Sources: [README.md:25-31]()

## Repository Structure

```
Qwen-Image-Layered/
├── src/
│   ├── app.py                      # Main decomposition web interface
│   └── tool/
│       └── edit_rgba_image.py      # Layer editing web interface
├── assets/
│   └── test_images/                # 13 sample PNG test images
├── README.md                       # Main documentation
└── LICENSE                         # Apache 2.0 license
```

The repository uses a minimal structure with two primary entry points: [src/app.py]() for decomposition and [src/tool/edit_rgba_image.py]() for editing.

Sources: [README.md:65-74]()

## Licensing

Qwen-Image-Layered is licensed under the Apache License 2.0, permitting commercial and private use with minimal restrictions.

Sources: [README.md:110-112](), [LICENSE:1-201]()

---

# Page: Getting Started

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides detailed instructions for installing the Qwen-Image-Layered system and its dependencies. It covers the required Python packages, hardware requirements, model weight downloads, and verification procedures. For instructions on using the system after installation, see [Quick Start Tutorial](#2.2).

## System Requirements

The Qwen-Image-Layered system requires specific hardware and software configurations to function properly.

### Hardware Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| GPU | NVIDIA GPU with CUDA support | Required for inference |
| VRAM | ≥8GB recommended | Depends on resolution and batch size |
| System RAM | ≥16GB recommended | For model loading and processing |
| Storage | ≥20GB free space | For model weights and dependencies |

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.8+ | Runtime environment |
| CUDA | 11.0+ | GPU acceleration |
| pip | Latest | Package management |

Sources: [README.md:23-31]()

## Dependency Hierarchy

The system is built on a layered dependency structure, with PyTorch forming the foundation and specialized ML frameworks on top.

```mermaid
graph TB
    subgraph Foundation["Foundation Layer"]
        Python["Python 3.8+"]
        CUDA["CUDA 11.0+"]
    end
    
    subgraph Core["Core ML Framework"]
        PyTorch["torch<br/>(PyTorch with CUDA)"]
    end
    
    subgraph MLFrameworks["ML Frameworks"]
        Transformers["transformers ≥4.51.3<br/>(Qwen2.5-VL support required)"]
        Diffusers["diffusers<br/>(from GitHub main branch)"]
    end
    
    subgraph Utilities["Utility Libraries"]
        PIL["Pillow<br/>(PIL image processing)"]
        PPTX["python-pptx<br/>(PowerPoint export)"]
        Gradio["gradio<br/>(web interfaces)"]
        NumPy["numpy<br/>(array operations)"]
        Torchvision["torchvision<br/>(image transforms)"]
    end
    
    subgraph ApplicationLayer["Application Components"]
        DecompPipe["QwenImageLayeredPipeline"]
        EditPipe["QwenImageEditPlusPipeline"]
        RMBG["RMBG-2.0"]
        AppPy["src/app.py"]
        EditTool["src/tool/edit_rgba_image.py"]
    end
    
    Python --> PyTorch
    CUDA --> PyTorch
    PyTorch --> Transformers
    PyTorch --> Diffusers
    PyTorch --> Torchvision
    
    Transformers --> DecompPipe
    Diffusers --> DecompPipe
    Transformers --> EditPipe
    Diffusers --> EditPipe
    Torchvision --> RMBG
    
    PIL --> AppPy
    PPTX --> AppPy
    Gradio --> AppPy
    DecompPipe --> AppPy
    
    EditPipe --> EditTool
    RMBG --> EditTool
    PIL --> EditTool
    Gradio --> EditTool
    NumPy --> EditTool
```

Sources: [README.md:23-31](), Architecture Diagram 4

## Core Dependencies

### Critical Version Requirements

#### transformers ≥4.51.3

The `transformers` library must be version 4.51.3 or higher to support the Qwen2.5-VL vision-language model architecture used by the decomposition pipeline.

**Installation:**
```bash
pip install transformers>=4.51.3
```

**Purpose:** Provides the Qwen2.5-VL model implementation required by `QwenImageLayeredPipeline`.

#### diffusers (from GitHub)

The `diffusers` library must be installed from the GitHub main branch to access the latest pipeline implementations, including `QwenImageLayeredPipeline` and `QwenImageEditPlusPipeline`.

**Installation:**
```bash
pip install git+https://github.com/huggingface/diffusers
```

**Purpose:** Contains the pipeline classes `QwenImageLayeredPipeline` and `QwenImageEditPlusPipeline` for image decomposition and editing.

#### python-pptx

Required for PowerPoint export functionality in the decomposition interface.

**Installation:**
```bash
pip install python-pptx
```

**Purpose:** Enables `imagelist_to_pptx()` function in [src/app.py]() for exporting layers as PowerPoint slides.

Sources: [README.md:25-31]()

### Supporting Dependencies

The following packages are typically installed automatically as dependencies but may need manual installation in some environments:

| Package | Purpose | Used By |
|---------|---------|---------|
| `torch` | Deep learning framework with CUDA support | All pipelines |
| `Pillow` | Image loading, saving, and format conversion | [src/app.py](), [src/tool/edit_rgba_image.py]() |
| `gradio` | Web interface framework | [src/app.py](), [src/tool/edit_rgba_image.py]() |
| `numpy` | Numerical array operations | [src/tool/edit_rgba_image.py]() |
| `torchvision` | Image preprocessing transforms | [src/tool/edit_rgba_image.py]() (RMBG-2.0) |

Sources: [README.md:34-63](), Architecture Diagram 4

## Installation Steps

### Complete Installation Procedure

```mermaid
flowchart TD
    Start["Start Installation"]
    
    CheckPython["Verify Python 3.8+<br/>python --version"]
    CheckCUDA["Verify CUDA availability<br/>nvidia-smi"]
    
    InstallPyTorch["Install PyTorch with CUDA<br/>pip install torch torchvision"]
    
    InstallTransformers["Install transformers ≥4.51.3<br/>pip install transformers>=4.51.3"]
    
    InstallDiffusers["Install diffusers from GitHub<br/>pip install git+https://github.com/huggingface/diffusers"]
    
    InstallPPTX["Install python-pptx<br/>pip install python-pptx"]
    
    InstallGradio["Install Gradio (optional)<br/>pip install gradio"]
    
    DownloadModels["Download model weights<br/>from HuggingFace/ModelScope"]
    
    Verify["Verify installation<br/>import diffusers"]
    
    Complete["Installation Complete"]
    
    Start --> CheckPython
    CheckPython --> CheckCUDA
    CheckCUDA --> InstallPyTorch
    InstallPyTorch --> InstallTransformers
    InstallTransformers --> InstallDiffusers
    InstallDiffusers --> InstallPPTX
    InstallPPTX --> InstallGradio
    InstallGradio --> DownloadModels
    DownloadModels --> Verify
    Verify --> Complete
```

### Step-by-Step Instructions

**Step 1: Verify Python Installation**
```bash
python --version
# Should output Python 3.8 or higher
```

**Step 2: Verify CUDA Availability**
```bash
nvidia-smi
# Should display GPU information
```

**Step 3: Install PyTorch with CUDA Support**
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
# Adjust cu118 to your CUDA version (cu118, cu121, etc.)
```

**Step 4: Install transformers**
```bash
pip install transformers>=4.51.3
```

**Step 5: Install diffusers from GitHub**
```bash
pip install git+https://github.com/huggingface/diffusers
```

**Step 6: Install python-pptx**
```bash
pip install python-pptx
```

**Step 7: Install Gradio (for web interfaces)**
```bash
pip install gradio
```

**Step 8: Verify Installation**
```python
from diffusers import QwenImageLayeredPipeline
import torch
print("Installation successful!")
```

Sources: [README.md:23-31]()

## Model Weight Downloads

The system requires downloading pre-trained model weights from external repositories. Model weights are automatically downloaded on first use via the `from_pretrained()` method.

### Model Repositories

```mermaid
graph LR
    subgraph Sources["Model Weight Sources"]
        HF["HuggingFace Hub<br/>huggingface.co"]
        MS["ModelScope<br/>modelscope.cn"]
    end
    
    subgraph Models["Required Models"]
        Decomp["Qwen/Qwen-Image-Layered<br/>(~5GB)"]
        Edit["Qwen/Qwen-Image-Edit-2509<br/>(~5GB)"]
        RMBG["briaai/RMBG-2.0<br/>(~1GB)"]
    end
    
    subgraph LocalCache["Local Cache"]
        HFCache["~/.cache/huggingface/hub/<br/>Downloaded model files"]
    end
    
    HF -.->|download| Decomp
    HF -.->|download| Edit
    HF -.->|download| RMBG
    MS -.->|alternative source| Decomp
    MS -.->|alternative source| Edit
    
    Decomp --> HFCache
    Edit --> HFCache
    RMBG --> HFCache
```

### Model Download Details

| Model | Repository | Size | Purpose |
|-------|------------|------|---------|
| Qwen-Image-Layered | `Qwen/Qwen-Image-Layered` | ~5GB | Image decomposition into RGBA layers |
| Qwen-Image-Edit-2509 | `Qwen/Qwen-Image-Edit-2509` | ~5GB | Text-guided layer editing |
| RMBG-2.0 | `briaai/RMBG-2.0` | ~1GB | Background removal for edited layers |

### Automatic Download via from_pretrained()

The `QwenImageLayeredPipeline.from_pretrained()` method automatically downloads model weights from HuggingFace on first use:

```python
from diffusers import QwenImageLayeredPipeline
import torch

# Automatic download from HuggingFace
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
```

**Download Location:** Model weights are cached in `~/.cache/huggingface/hub/` by default.

Sources: [README.md:39-40]()

### Alternative: ModelScope Download

For users in regions with limited HuggingFace access, models can be downloaded from ModelScope:

```python
from modelscope import snapshot_download

model_dir = snapshot_download('Qwen/Qwen-Image-Layered')
pipeline = QwenImageLayeredPipeline.from_pretrained(model_dir)
```

Sources: [README.md:4](), [README.md:19]()

### Manual Model Download

For offline installations or restricted environments:

1. Visit model repository URLs:
   - HuggingFace: https://huggingface.co/Qwen/Qwen-Image-Layered
   - ModelScope: https://modelscope.cn/models/Qwen/Qwen-Image-Layered

2. Download all model files to a local directory

3. Load from local path:
```python
pipeline = QwenImageLayeredPipeline.from_pretrained("/path/to/local/model")
```

Sources: [README.md:4](), [README.md:19]()

## Dependency Resolution Table

This table shows which components require which dependencies:

| Component | transformers | diffusers | python-pptx | gradio | torchvision | numpy |
|-----------|-------------|-----------|-------------|--------|-------------|-------|
| `QwenImageLayeredPipeline` | ✓ | ✓ | | | | |
| `QwenImageEditPlusPipeline` | ✓ | ✓ | | | | |
| RMBG-2.0 | | | | | ✓ | |
| [src/app.py]() | | | ✓ | ✓ | | |
| [src/tool/edit_rgba_image.py]() | | | | ✓ | ✓ | ✓ |

Sources: Architecture Diagram 4

## Verification and Troubleshooting

### Verify Complete Installation

Run this verification script to confirm all components are properly installed:

```python
# verify_installation.py
import sys

def verify():
    checks = []
    
    # Check Python version
    try:
        assert sys.version_info >= (3, 8)
        checks.append(("Python ≥3.8", True))
    except:
        checks.append(("Python ≥3.8", False))
    
    # Check CUDA
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        checks.append(("CUDA available", cuda_available))
    except:
        checks.append(("CUDA available", False))
    
    # Check transformers
    try:
        import transformers
        from packaging import version
        assert version.parse(transformers.__version__) >= version.parse("4.51.3")
        checks.append(("transformers ≥4.51.3", True))
    except:
        checks.append(("transformers ≥4.51.3", False))
    
    # Check diffusers
    try:
        from diffusers import QwenImageLayeredPipeline
        checks.append(("diffusers (QwenImageLayeredPipeline)", True))
    except:
        checks.append(("diffusers (QwenImageLayeredPipeline)", False))
    
    # Check python-pptx
    try:
        import pptx
        checks.append(("python-pptx", True))
    except:
        checks.append(("python-pptx", False))
    
    # Print results
    print("Installation Verification:")
    print("-" * 50)
    for check, status in checks:
        symbol = "✓" if status else "✗"
        print(f"{symbol} {check}")
    
    all_passed = all(status for _, status in checks)
    print("-" * 50)
    print("Overall:", "PASS" if all_passed else "FAIL")
    
    return all_passed

if __name__ == "__main__":
    verify()
```

### Common Installation Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| transformers version too old | `ImportError` or unsupported model errors | Upgrade: `pip install --upgrade transformers>=4.51.3` |
| Missing QwenImageLayeredPipeline | `ImportError: cannot import name 'QwenImageLayeredPipeline'` | Install diffusers from GitHub: `pip install git+https://github.com/huggingface/diffusers` |
| CUDA not available | `RuntimeError: CUDA out of memory` or no GPU detected | Verify CUDA installation with `nvidia-smi` |
| Model download fails | Connection timeout or 403 errors | Use ModelScope alternative or manual download |
| python-pptx missing | Error in PPTX export functionality | Install: `pip install python-pptx` |

Sources: [README.md:23-63]()

## Optional Dependencies

### For Web Interface Usage

If you plan to use the Gradio web interfaces in [src/app.py]() or [src/tool/edit_rgba_image.py]():

```bash
pip install gradio
```

### For Editing Functionality

If you plan to use the layer editing tool in [src/tool/edit_rgba_image.py]():

```bash
pip install torchvision numpy
```

These packages are required for the RMBG-2.0 background removal preprocessing pipeline.

Sources: [README.md:66-74](), Architecture Diagram 1

## Next Steps

After completing the installation:

1. **Verify Installation:** Run the verification script above to confirm all components are working
2. **Quick Start:** See [Quick Start Tutorial](#2.2) for your first decomposition
3. **Model Configuration:** See [Model Initialization and Configuration](#7.2) for advanced setup options
4. **Web Interface Setup:** See [Decomposition Web Interface](#4.2) for launching the Gradio interface

Sources: [README.md:23-74]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a hands-on tutorial for using the Qwen-Image-Layered system through its Python API. You will learn how to decompose a single image into multiple editable RGBA layers using the `QwenImageLayeredPipeline` class. This tutorial assumes you have already completed installation (see [Installation and Dependencies](#2.1)).

For detailed Python API documentation, see [Python API (Programmatic Interface)](#4.1). For comprehensive parameter documentation, see [Input Parameters Reference](#5.2). For web-based interfaces, see [Decomposition Web Interface](#4.2).

---

## Basic Workflow Overview

The following diagram illustrates the complete workflow for decomposing an image using the Python API:

```mermaid
flowchart TB
    Start["Start: User has image file"]
    
    subgraph Setup["Setup Phase"]
        Import["Import libraries:<br/>diffusers, torch, PIL"]
        LoadPipeline["Load QwenImageLayeredPipeline<br/>from_pretrained()"]
        ConfigDevice["Configure device & dtype:<br/>to('cuda', torch.bfloat16)"]
    end
    
    subgraph Preparation["Input Preparation"]
        LoadImage["Load image:<br/>Image.open().convert('RGBA')"]
        ConfigParams["Configure parameters dict:<br/>• image<br/>• generator<br/>• true_cfg_scale<br/>• num_inference_steps<br/>• layers<br/>• resolution<br/>• cfg_normalize<br/>• use_en_prompt"]
    end
    
    subgraph Inference["Inference Phase"]
        RunPipeline["Execute pipeline(**inputs)<br/>with torch.inference_mode()"]
        GetOutput["Extract output.images[0]<br/>Returns: List[PIL.Image]"]
    end
    
    subgraph Output["Output Handling"]
        Iterate["Iterate through layer list"]
        SavePNG["Save each layer:<br/>image.save(f'{i}.png')"]
        Display["Optional: Display layers"]
    end
    
    Start --> Import
    Import --> LoadPipeline
    LoadPipeline --> ConfigDevice
    ConfigDevice --> LoadImage
    LoadImage --> ConfigParams
    ConfigParams --> RunPipeline
    RunPipeline --> GetOutput
    GetOutput --> Iterate
    Iterate --> SavePNG
    SavePNG --> Display
```

**Sources**: [README.md:34-63]()

---

## Step 1: Import Required Libraries

Begin by importing the necessary libraries. The system requires `diffusers` for the pipeline, `torch` for tensor operations, and `PIL` for image handling:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image
```

| Library | Purpose | Key Classes Used |
|---------|---------|-----------------|
| `diffusers` | Core decomposition pipeline | `QwenImageLayeredPipeline` |
| `torch` | Device configuration, random seed control | `torch.Generator`, `torch.bfloat16` |
| `PIL` | Image loading and saving | `Image` |

**Sources**: [README.md:35-37]()

---

## Step 2: Initialize the Pipeline

Load the pre-trained model and configure it for GPU execution with bfloat16 precision:

```python
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)
```

### Pipeline Initialization Diagram

```mermaid
flowchart LR
    HF["HuggingFace Hub<br/>Qwen/Qwen-Image-Layered"]
    
    subgraph PipelineInit["Pipeline Initialization"]
        FromPretrained["QwenImageLayeredPipeline<br/>.from_pretrained()"]
        DeviceConfig["to('cuda', torch.bfloat16)"]
        ProgressBar["set_progress_bar_config()"]
    end
    
    Pipeline["Initialized Pipeline<br/>Ready for inference"]
    
    HF -->|"Download weights"| FromPretrained
    FromPretrained --> DeviceConfig
    DeviceConfig --> ProgressBar
    ProgressBar --> Pipeline
```

### Configuration Details

| Method | Parameter | Purpose |
|--------|-----------|---------|
| `from_pretrained()` | `"Qwen/Qwen-Image-Layered"` | Downloads model weights from HuggingFace |
| `to()` | `"cuda"` | Moves model to GPU |
| `to()` | `torch.bfloat16` | Sets computation precision for efficiency |
| `set_progress_bar_config()` | `disable=None` | Enables progress bar during inference |

**Sources**: [README.md:39-41]()

---

## Step 3: Load and Prepare Input Image

Load your input image and ensure it is in RGBA format (required by the pipeline):

```python
image = Image.open("asserts/test_images/1.png").convert("RGBA")
```

### Important Notes on Input Format

- **Required format**: RGBA (4 channels: Red, Green, Blue, Alpha)
- **Conversion**: Always use `.convert("RGBA")` even if the source image is RGB or other formats
- **Transparency**: Input images without transparency will have a fully opaque alpha channel automatically

**Sources**: [README.md:43]()

---

## Step 4: Configure Decomposition Parameters

Create a parameter dictionary specifying how the decomposition should be performed:

```python
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}
```

### Parameter Reference Table

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `PIL.Image` | **Required** | Input RGBA image to decompose |
| `generator` | `torch.Generator` | None | Random seed for reproducible results |
| `true_cfg_scale` | `float` | 4.0 | Classifier-free guidance scale (controls adherence to structure) |
| `negative_prompt` | `str` | `" "` | Negative prompt (typically a single space) |
| `num_inference_steps` | `int` | 50 | Number of denoising steps (more steps = higher quality) |
| `num_images_per_prompt` | `int` | 1 | Number of decomposition variants to generate |
| `layers` | `int` | 4 | Target number of layers to decompose into (2-10 supported) |
| `resolution` | `int` | 640 | Processing resolution bucket (640 or 1024; 640 recommended) |
| `cfg_normalize` | `bool` | True | Enable classifier-free guidance normalization |
| `use_en_prompt` | `bool` | True | Use English for automatic captioning if no prompt provided |

### Key Parameter: Layer Count

The `layers` parameter controls decomposition granularity:
- **Fewer layers (2-3)**: Broad separation (e.g., foreground vs background)
- **More layers (6-10)**: Fine-grained separation (e.g., individual objects and components)
- **Recommended starting point**: 4 layers

**Sources**: [README.md:44-55]()

---

## Step 5: Run Decomposition Inference

Execute the pipeline with inference mode enabled for efficiency:

```python
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]
```

### Inference Flow Diagram

```mermaid
flowchart TB
    InputDict["inputs dictionary<br/>(image + parameters)"]
    
    subgraph InferenceContext["torch.inference_mode() context"]
        Pipeline["pipeline(**inputs)"]
        
        subgraph InternalProcess["Internal Pipeline Processing"]
            Encode["Image encoding"]
            Diffusion["Diffusion denoising<br/>(50 steps)"]
            LayerGen["Layer generation"]
            Decode["Decode to RGBA"]
        end
        
        OutputObj["output object"]
        Extract["output.images[0]"]
    end
    
    LayerList["List of PIL.Image objects<br/>(one per layer)"]
    
    InputDict --> Pipeline
    Pipeline --> Encode
    Encode --> Diffusion
    Diffusion --> LayerGen
    LayerGen --> Decode
    Decode --> OutputObj
    OutputObj --> Extract
    Extract --> LayerList
```

### Understanding the Output Structure

- **`output`**: Pipeline output object containing metadata and results
- **`output.images`**: List containing decomposition result sets
- **`output.images[0]`**: First (and typically only) decomposition result, which is a list of PIL Images
- **Each element**: A PIL Image in RGBA format representing one layer

**Sources**: [README.md:57-59]()

---

## Step 6: Save Output Layers

Iterate through the decomposed layers and save each as a separate PNG file:

```python
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

### Output File Structure

After execution, you will have files named according to layer index:
- `0.png` - Layer 0 (typically bottom-most/background layer)
- `1.png` - Layer 1
- `2.png` - Layer 2
- `3.png` - Layer 3 (typically top-most/foreground layer)

### Layer Ordering Convention

Layers are indexed from **bottom to top**:
- **Lower indices (0, 1)**: Background elements, base components
- **Higher indices (2, 3, ...)**: Foreground elements, overlaid components

When composited together (bottom to top), the layers reconstruct the original image.

**Sources**: [README.md:61-62]()

---

## Complete Example Code

Here is the complete working example combining all steps:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Step 1 & 2: Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)

# Step 3: Load input image
image = Image.open("asserts/test_images/1.png").convert("RGBA")

# Step 4: Configure parameters
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}

# Step 5: Run inference
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]

# Step 6: Save layers
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

**Sources**: [README.md:34-63]()

---

## Understanding Layer Decomposition Results

The following diagram illustrates how a single input image is decomposed into multiple RGBA layers:

```mermaid
flowchart LR
    Input["Input Image<br/>Single RGBA image"]
    
    Pipeline["QwenImageLayeredPipeline<br/>layers=4"]
    
    subgraph Layers["Output: List of RGBA Layers"]
        Layer0["Layer 0<br/>(Background)<br/>RGBA PNG"]
        Layer1["Layer 1<br/>RGBA PNG"]
        Layer2["Layer 2<br/>RGBA PNG"]
        Layer3["Layer 3<br/>(Foreground)<br/>RGBA PNG"]
    end
    
    Composite["Composite Result<br/>Layers 0→1→2→3<br/>Reconstructs input"]
    
    Input --> Pipeline
    Pipeline --> Layer0
    Pipeline --> Layer1
    Pipeline --> Layer2
    Pipeline --> Layer3
    
    Layer0 --> Composite
    Layer1 --> Composite
    Layer2 --> Composite
    Layer3 --> Composite
```

### Layer Properties

Each output layer has these properties:
- **Format**: RGBA (4 channels)
- **Transparency**: Alpha channel defines visible regions
- **Content isolation**: Each layer contains distinct semantic or structural components
- **Editability**: Layers can be independently modified, deleted, or reordered

**Sources**: [README.md:11-12](), [README.md:77-98]()

---

## Execution Time and Resource Requirements

### Expected Performance

| Configuration | GPU | Processing Time (typical) |
|--------------|-----|--------------------------|
| 4 layers, 640 resolution, 50 steps | NVIDIA A100 | ~15-20 seconds |
| 8 layers, 640 resolution, 50 steps | NVIDIA A100 | ~25-30 seconds |
| 4 layers, 1024 resolution, 50 steps | NVIDIA A100 | ~20-25 seconds |

### Memory Requirements

- **Minimum GPU VRAM**: 16 GB recommended
- **Model size**: ~10 GB for model weights
- **Peak memory**: ~18-20 GB during inference

**Note**: Times are approximate and vary based on input image dimensions and hardware.

---

## Troubleshooting Common Issues

### Issue: "CUDA out of memory" Error

**Solution**: Reduce `resolution` parameter from 1024 to 640, or reduce `layers` count.

### Issue: Output layers appear blank or corrupted

**Solution**: Ensure input image was properly converted to RGBA format using `.convert("RGBA")`.

### Issue: Results are not reproducible

**Solution**: Set a fixed seed in the `generator` parameter:
```python
"generator": torch.Generator(device='cuda').manual_seed(777)
```

### Issue: transformers version error

**Solution**: Ensure transformers >= 4.51.3 is installed (required for Qwen2.5-VL support). See [Installation and Dependencies](#2.1).

**Sources**: [README.md:25]()

---

## Next Steps

After completing this tutorial, you can:

1. **Explore the Web Interface**: Launch the Gradio-based interface for interactive decomposition (see [Decomposition Web Interface](#4.2))
2. **Export to PowerPoint**: Learn to export layers to PPTX for manual editing (see [PowerPoint Export Workflow](#8.1))
3. **Edit Individual Layers**: Use the editing interface to modify specific layers with AI assistance (see [Editing Web Interface](#4.3))
4. **Adjust Parameters**: Experiment with different layer counts and settings (see [Input Parameters Reference](#5.2))
5. **Recursive Decomposition**: Decompose individual layers further for finer granularity (see [Recursive Decomposition Techniques](#8.3))

### Quick Access to Related Pages

| Topic | Page Reference |
|-------|----------------|
| Detailed API documentation | [Python API](#4.1) |
| All available parameters | [Input Parameters Reference](#5.2) |
| Web-based interface usage | [Decomposition Web Interface](#4.2) |
| Layer editing workflows | [Layer Editing System](#6) |
| Test images for experimentation | [Test Image Gallery](#9.1) |

**Sources**: [README.md:23-108]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page explains the fundamental concepts underlying the Qwen-Image-Layered system: RGBA layer decomposition, inherent editability through physical isolation, and flexible decomposition strategies. These concepts form the theoretical and practical foundation for all decomposition and editing operations in the system.

For specific parameter configurations and usage examples, see [Quick Start Tutorial](#2.2). For implementation details of the decomposition pipeline, see [Decomposition System](#5).

---

## RGBA Layer Decomposition

### What Are RGBA Layers?

RGBA layers are image representations that contain four channels per pixel:
- **R (Red)**: Red color intensity (0-255)
- **G (Green)**: Green color intensity (0-255)  
- **B (Blue)**: Blue color intensity (0-255)
- **A (Alpha)**: Transparency/opacity (0-255, where 0 is fully transparent)

The alpha channel is critical for layer decomposition because it enables pixels to be **transparent**, allowing layers to be stacked without occluding content beneath them. This transparency makes it possible to physically isolate semantic or structural components into distinct visual planes.

### Decomposition as Physical Isolation

The `QwenImageLayeredPipeline` decomposes a single input image into multiple RGBA layers by:

1. **Semantic Separation**: Identifying distinct visual elements (objects, backgrounds, text, etc.)
2. **Spatial Distribution**: Assigning each element to a separate layer in the z-order
3. **Transparency Assignment**: Setting alpha=0 for regions that belong to other layers
4. **Preservation**: Maintaining the visual fidelity of each isolated element

```mermaid
graph TB
    Input["Input Image<br/>(RGBA Format)"]
    Pipeline["QwenImageLayeredPipeline<br/>from_pretrained()"]
    
    subgraph "Decomposition Process"
        Semantic["Semantic Analysis<br/>(Identify Components)"]
        Separation["Physical Isolation<br/>(Assign to Layers)"]
        Alpha["Transparency Generation<br/>(Alpha Channel)"]
    end
    
    subgraph "Output: N RGBA Layers"
        L1["Layer 1<br/>(Background Elements)"]
        L2["Layer 2<br/>(Mid-ground Objects)"]
        L3["Layer 3<br/>(Foreground Elements)"]
        LN["Layer N<br/>(Additional Components)"]
    end
    
    Input --> Pipeline
    Pipeline --> Semantic
    Semantic --> Separation
    Separation --> Alpha
    Alpha --> L1
    Alpha --> L2
    Alpha --> L3
    Alpha --> LN
    
    L1 -.->|"Stack Order (Back to Front)"| L2
    L2 -.-> L3
    L3 -.-> LN
```

**Diagram: RGBA Layer Decomposition Process**

The decomposition process produces a list of PIL Image objects, each in RGBA format, as returned by the pipeline's `.images[0]` attribute [README.md:59]().

| Layer Property | Description | Technical Significance |
|---------------|-------------|----------------------|
| **Independence** | Each layer contains only its assigned visual elements | Enables isolated manipulation without affecting other content |
| **Transparency** | Non-element regions have alpha=0 | Allows layers to stack without occlusion conflicts |
| **Completeness** | All input pixels are represented across layers | Ensures reconstruction fidelity when layers are composited |
| **Ordering** | Layers have implicit z-order (bottom to top) | Maintains spatial relationships and depth information |

**Sources**: [README.md:11-12](), [README.md:34-62]()

---

## Inherent Editability

### The Concept of Physical Isolation

**Inherent editability** refers to the property that once an image is decomposed into separate RGBA layers, each layer can be manipulated independently without requiring complex segmentation, masking, or inpainting operations. The decomposition has already performed the difficult task of **physically isolating** semantic components.

This contrasts with traditional image editing approaches that require:
- Manual selection/masking of regions
- Inpainting to fill removed areas
- Complex alpha blending calculations
- Risk of artifacts when modifying tightly coupled content

### High-Fidelity Elementary Operations

The layered representation naturally supports four fundamental operations with guaranteed consistency:

```mermaid
graph TB
    Layer["Individual RGBA Layer<br/>(Physically Isolated)"]
    
    subgraph "Elementary Operations"
        Resize["Resize Operation<br/>(Scale Transform)"]
        Reposition["Reposition Operation<br/>(Translate Transform)"]
        Recolor["Recolor Operation<br/>(RGB Modification)"]
        Delete["Delete Operation<br/>(Remove Layer)"]
    end
    
    subgraph "Characteristics"
        NoArtifacts["No Artifacts<br/>(Clean Boundaries)"]
        NoInpainting["No Inpainting<br/>(No Background Fill)"]
        Consistent["Consistent Results<br/>(Deterministic)"]
        HighFidelity["High Fidelity<br/>(No Quality Loss)"]
    end
    
    Layer --> Resize
    Layer --> Reposition
    Layer --> Recolor
    Layer --> Delete
    
    Resize --> NoArtifacts
    Reposition --> NoInpainting
    Recolor --> Consistent
    Delete --> HighFidelity
```

**Diagram: Elementary Operations Enabled by Layer Decomposition**

| Operation | Description | Technical Implementation | Example Use Case |
|-----------|-------------|-------------------------|------------------|
| **Resize** | Scale a layer up or down | Apply geometric transform to RGBA pixels without affecting alpha boundaries | Enlarging an object without distortion [README.md:94-95]() |
| **Reposition** | Move a layer to a different location | Translate pixel coordinates while preserving alpha mask | Moving objects within canvas [README.md:97-98]() |
| **Recolor** | Change RGB values while preserving alpha | Modify RGB channels independently of alpha channel | Changing object colors [README.md:82-83]() |
| **Delete** | Remove an entire layer | Exclude layer from final composition | Removing unwanted objects cleanly [README.md:91-92]() |

These operations are **inherently high-fidelity** because:
- **No masking required**: Alpha channel is already computed
- **No inpainting needed**: Background is separate layer(s)
- **No blending artifacts**: Each layer is independent
- **Deterministic results**: Operations are simple transformations

**Sources**: [README.md:11-12](), [README.md:80-98]()

### Cross-Layer Consistency

When multiple layers are edited independently and then composited, **consistency is guaranteed** because:

1. **Physical separation**: Edits to one layer cannot affect pixels in other layers
2. **Alpha preservation**: Transparency boundaries remain intact across operations
3. **No coupling**: Layers have no implicit dependencies requiring synchronization

This enables complex multi-object editing workflows where different elements are modified simultaneously without coordination.

**Sources**: [README.md:80-81]()

---

## Variable and Recursive Decomposition

### Variable-Layer Decomposition

The `QwenImageLayeredPipeline` supports **flexible layer counts** through the `layers` parameter, allowing decomposition into 2-10 layers depending on the complexity and granularity requirements.

```mermaid
graph LR
    Input["Input Image"]
    
    subgraph "Variable Layer Configurations"
        Config2["layers=2<br/>(Coarse)"]
        Config3["layers=3<br/>(Basic)"]
        Config4["layers=4<br/>(Standard)"]
        Config8["layers=8<br/>(Fine)"]
    end
    
    subgraph "Output Granularity"
        Output2["2 RGBA Layers<br/>(Broad Separation)"]
        Output3["3 RGBA Layers<br/>(Moderate Detail)"]
        Output4["4 RGBA Layers<br/>(Typical Usage)"]
        Output8["8 RGBA Layers<br/>(High Granularity)"]
    end
    
    Input --> Config2
    Input --> Config3
    Input --> Config4
    Input --> Config8
    
    Config2 --> Output2
    Config3 --> Output3
    Config4 --> Output4
    Config8 --> Output8
```

**Diagram: Variable Layer Count Configuration**

The layer count affects decomposition granularity:
- **Fewer layers (2-3)**: Broader semantic grouping, simpler structure
- **Standard layers (4-5)**: Balanced detail for typical editing needs [README.md:51]()
- **More layers (6-10)**: Finer granularity, more editing control [README.md:101-103]()

| Layer Count | Typical Use Case | Computational Cost | Editing Flexibility |
|-------------|------------------|-------------------|-------------------|
| 2-3 | Simple background/foreground separation | Low | Basic |
| 4-5 | Standard multi-object scenes | Moderate | Standard |
| 6-10 | Complex scenes requiring fine control | Higher | Maximum |

**Sources**: [README.md:51](), [README.md:101-103]()

### Recursive Decomposition

**Recursive decomposition** enables **infinite granularity** by treating any layer output as a new input for further decomposition:

```mermaid
graph TB
    Original["Original Image"]
    
    subgraph "First Decomposition"
        Pass1["QwenImageLayeredPipeline<br/>layers=4"]
        L1_1["Layer 1"]
        L1_2["Layer 2"]
        L1_3["Layer 3"]
        L1_4["Layer 4"]
    end
    
    subgraph "Second Decomposition (Layer 2)"
        Pass2["QwenImageLayeredPipeline<br/>layers=3<br/>(Input: Layer 2)"]
        L2_1["Sub-Layer 2.1"]
        L2_2["Sub-Layer 2.2"]
        L2_3["Sub-Layer 2.3"]
    end
    
    subgraph "Third Decomposition (Sub-Layer 2.2)"
        Pass3["QwenImageLayeredPipeline<br/>layers=2<br/>(Input: Sub-Layer 2.2)"]
        L3_1["Sub-Sub-Layer 2.2.1"]
        L3_2["Sub-Sub-Layer 2.2.2"]
    end
    
    Original --> Pass1
    Pass1 --> L1_1
    Pass1 --> L1_2
    Pass1 --> L1_3
    Pass1 --> L1_4
    
    L1_2 --> Pass2
    Pass2 --> L2_1
    Pass2 --> L2_2
    Pass2 --> L2_3
    
    L2_2 --> Pass3
    Pass3 --> L3_1
    Pass3 --> L3_2
```

**Diagram: Recursive Decomposition Workflow**

The recursive approach enables:

1. **Hierarchical Refinement**: Start with coarse decomposition, then refine specific regions
2. **Targeted Granularity**: Apply fine decomposition only where needed, saving computation
3. **Iterative Exploration**: Explore different decomposition strategies at different levels
4. **Infinite Depth**: No theoretical limit on decomposition depth [README.md:105]()

**Typical Workflow**:
```python
# Initial decomposition (example, not actual code)
# Step 1: Decompose original image into 4 layers
layers = pipeline(image=original, layers=4).images[0]

# Step 2: Select layer 2 for further decomposition
layer_2 = layers[1]  # Second layer (0-indexed)

# Step 3: Recursively decompose layer 2 into 3 sub-layers
sub_layers = pipeline(image=layer_2, layers=3).images[0]
```

This recursive capability is particularly valuable for:
- **Complex objects**: Decomposing a person into body, clothing, accessories
- **Nested structures**: Separating furniture into base, cushions, decorations
- **Text refinement**: Isolating individual characters or words from a text layer

**Sources**: [README.md:105-107]()

### Technical Considerations

The `resolution` parameter [README.md:52]() affects both variable and recursive decomposition:
- **640 (recommended)**: Standard resolution for typical images
- **1024**: Higher resolution for detailed decomposition

The `cfg_normalize` flag [README.md:53]() should be enabled for consistent behavior across different layer counts and recursive passes.

**Sources**: [README.md:52-54]()

---

## Summary

The core concepts of Qwen-Image-Layered establish a foundation for inherently editable image manipulation:

| Concept | Key Insight | Technical Realization |
|---------|-------------|---------------------|
| **RGBA Layers** | Transparency enables physical isolation | Alpha channel separates semantic components into independent planes |
| **Inherent Editability** | Pre-isolated layers eliminate complex editing operations | Elementary operations (resize, reposition, recolor, delete) work with guaranteed consistency |
| **Variable Decomposition** | Flexible granularity matches use case requirements | `layers` parameter (2-10) controls semantic grouping |
| **Recursive Decomposition** | Infinite refinement through iterative application | Any layer can be further decomposed, enabling hierarchical editing |

These concepts are implemented through the `QwenImageLayeredPipeline` class and enable the high-fidelity editing workflows described in [Layer Editing System](#6) and [Advanced Usage](#8).

**Sources**: [README.md:11-12](), [README.md:80-107]()

---

# Page: RGBA Layer Decomposition

# RGBA Layer Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page explains the fundamental concept of RGBA layer decomposition: what RGBA layers are, why the alpha channel is essential for layering, and how the decomposition process physically isolates image components into independent layers. This page focuses on the conceptual framework of layered representation.

For details on the specific editing operations enabled by layers, see [Inherent Editability](#3.2). For information on variable layer counts and recursive decomposition, see [Variable and Recursive Decomposition](#3.3). For implementation details of the decomposition pipeline, see [QwenImageLayeredPipeline Architecture](#5.1).

---

## RGBA Color Model

RGBA is a four-channel color representation that extends the standard RGB model with an additional alpha channel:

| Channel | Purpose | Value Range | Description |
|---------|---------|-------------|-------------|
| **R** (Red) | Color component | 0-255 | Red intensity |
| **G** (Green) | Color component | 0-255 | Green intensity |
| **B** (Blue) | Color component | 0-255 | Blue intensity |
| **A** (Alpha) | Transparency | 0-255 | 0=fully transparent, 255=fully opaque |

The alpha channel is critical for layered representations because it defines which pixels are transparent, partially transparent, or opaque. This enables multiple layers to be stacked without completely obscuring underlying content.

### RGBA Channel Structure

```mermaid
graph LR
    subgraph "Single RGBA Pixel"
        R["R: 0-255<br/>Red Intensity"]
        G["G: 0-255<br/>Green Intensity"]
        B["B: 0-255<br/>Blue Intensity"]
        A["A: 0-255<br/>Transparency"]
    end
    
    R --> Pixel["Complete Pixel<br/>RGBA Tuple"]
    G --> Pixel
    B --> Pixel
    A --> Pixel
    
    Pixel --> Transparent["A=0: Fully Transparent<br/>Pixel is invisible"]
    Pixel --> Opaque["A=255: Fully Opaque<br/>Pixel blocks background"]
    Pixel --> SemiTransparent["0<A<255: Semi-transparent<br/>Blends with background"]
```

**Sources:** [README.md:11-12]()

---

## Layer Decomposition Concept

Layer decomposition is the process of separating a single composite image into multiple RGBA images, where each layer contains distinct semantic or structural components of the original image. The key principle is **physical isolation**: each component is placed on its own layer with transparent regions where other components would appear.

### What Is a Layer?

A layer is an independent RGBA image that contains:
- **Opaque regions**: The actual content (an object, background element, text, etc.)
- **Transparent regions**: Empty space where other layers' content will appear
- **Semi-transparent regions**: Edges, shadows, or translucent effects

When layers are stacked in sequence, they reconstruct the original image through alpha compositing.

### Physical Isolation Principle

The decomposition process physically separates image components by:

1. **Identifying distinct components**: Semantic objects, background elements, foreground details
2. **Extracting each component**: Isolating the pixels belonging to that component
3. **Preserving spatial relationships**: Maintaining original positions and sizes
4. **Creating transparency**: Setting alpha=0 for all pixels not belonging to the component

This physical separation is what enables **independent manipulation**: editing one layer cannot affect pixels on another layer because they occupy different alpha-masked regions.

### Decomposition Process Flow

```mermaid
flowchart TB
    Input["Input: Single RGBA Image<br/>Composite with all content"]
    
    subgraph DecompositionProcess["QwenImageLayeredPipeline Processing"]
        Analysis["Semantic & Structural<br/>Analysis"]
        Separation["Component Separation<br/>into N groups"]
        AlphaMask["Alpha Mask Generation<br/>for each component"]
    end
    
    subgraph OutputLayers["Output: Multiple RGBA Layers"]
        L1["Layer 1<br/>Background/Base"]
        L2["Layer 2<br/>Object A"]
        L3["Layer 3<br/>Object B"]
        Ln["Layer N<br/>Foreground details"]
    end
    
    Reconstruct["Layer Stacking<br/>Reconstructs Original"]
    
    Input --> DecompositionProcess
    DecompositionProcess --> L1
    DecompositionProcess --> L2
    DecompositionProcess --> L3
    DecompositionProcess --> Ln
    
    L1 --> Reconstruct
    L2 --> Reconstruct
    L3 --> Reconstruct
    Ln --> Reconstruct
```

**Sources:** [README.md:11-13](), [README.md:34-63]()

---

## Decomposition in Practice

The Qwen-Image-Layered system implements decomposition through the `QwenImageLayeredPipeline` class, which processes RGBA input images and produces a list of RGBA layer images.

### Input and Output Format

#### Input Requirements
- **Format**: RGBA PIL Image
- **Conversion**: Input images are converted to RGBA using `.convert("RGBA")`
- **Purpose**: Ensures consistent four-channel representation

From [README.md:43]():
```python
image = Image.open("asserts/test_images/1.png").convert("RGBA")
```

#### Output Structure
- **Format**: List of PIL Images, each in RGBA format
- **Layer count**: Configurable from 2 to 10 layers (parameter: `layers`)
- **Resolution**: Each layer maintains the same dimensions
- **File format**: Saved as PNG files to preserve alpha channel

From [README.md:57-62]():
```python
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]  # List of RGBA layers

for i, image in enumerate(output_image):
    image.save(f"{i}.png")  # PNG format preserves transparency
```

### Layer Composition and Stacking

```mermaid
graph TB
    subgraph "Decomposed Layers"
        Layer0["Layer 0: Background<br/>Most pixels opaque<br/>Base of scene"]
        Layer1["Layer 1: Mid-ground<br/>Object with transparent<br/>regions around it"]
        Layer2["Layer 2: Foreground<br/>Object with transparent<br/>regions around it"]
        Layer3["Layer 3: Details<br/>Small elements with<br/>mostly transparent regions"]
    end
    
    subgraph "Alpha Compositing Stack"
        Stack["Bottom to Top:<br/>Layer 0<br/>Layer 1 over Layer 0<br/>Layer 2 over Layer 1<br/>Layer 3 over Layer 2"]
    end
    
    subgraph "Result"
        Final["Reconstructed Image<br/>Visually identical<br/>to original"]
    end
    
    Layer0 --> Stack
    Layer1 --> Stack
    Layer2 --> Stack
    Layer3 --> Stack
    Stack --> Final
```

**Sources:** [README.md:51](), [README.md:61-62]()

---

## Why RGBA Format Enables Layering

The RGBA format is essential for layered decomposition for three primary reasons:

### 1. Transparency Preservation

The alpha channel allows each layer to specify exactly which pixels contain content and which are empty space. Without the alpha channel, layers would be opaque rectangles that completely obscure underlying content.

**Example:**
- RGB format: A layer containing a person would be a rectangular image with a solid background color
- RGBA format: The same layer has the person with alpha=255, and transparent space (alpha=0) around them

### 2. Clean Component Boundaries

Alpha channel values between 0-255 enable:
- **Sharp edges**: Alpha=0 or 255 for crisp boundaries
- **Smooth edges**: Anti-aliasing through partial transparency (e.g., alpha=128 for semi-transparent edge pixels)
- **Soft effects**: Gradual transparency for shadows, reflections, or translucent objects

### 3. Non-Destructive Composition

Layers can be:
- **Reordered**: Change layer stacking order without modifying content
- **Toggled**: Show/hide individual layers by adjusting their alpha values
- **Overlapped**: Multiple layers with partial transparency create natural blending
- **Edited independently**: Modify one layer without affecting pixels on other layers

### PNG Format for Layer Storage

PNG (Portable Network Graphics) is the standard output format because:

| Feature | Support | Importance for Layers |
|---------|---------|----------------------|
| **Alpha channel** | Full support | Essential for transparency |
| **Lossless compression** | Yes | Preserves exact pixel values |
| **Bit depth** | Up to 16-bit per channel | High-quality representation |
| **Wide compatibility** | Universal | Can be opened in any image editor |

**Sources:** [README.md:43](), [README.md:62]()

---

## Code Entity Mapping

```mermaid
graph TB
    subgraph "User Code"
        ImageLoad["Image.open().convert('RGBA')<br/>Input preparation"]
        PipelineCall["pipeline(image=image, layers=N)<br/>Decomposition invocation"]
        SaveLayers["image.save(f'{i}.png')<br/>Layer persistence"]
    end
    
    subgraph "Pipeline System"
        Pipeline["QwenImageLayeredPipeline<br/>from diffusers"]
        InputParam["Input parameters:<br/>• image: RGBA PIL Image<br/>• layers: 2-10<br/>• resolution: 640"]
        OutputStruct["output.images[0]<br/>List of PIL Images"]
    end
    
    subgraph "Data Formats"
        RGBAInput["RGBA Format<br/>4 channels: R,G,B,A"]
        RGBALayers["Multiple RGBA Images<br/>Each layer physically isolated"]
        PNGFiles["PNG Files<br/>Preserve alpha channel"]
    end
    
    ImageLoad --> RGBAInput
    RGBAInput --> PipelineCall
    PipelineCall --> Pipeline
    InputParam --> Pipeline
    Pipeline --> OutputStruct
    OutputStruct --> RGBALayers
    RGBALayers --> SaveLayers
    SaveLayers --> PNGFiles
```

**Sources:** [README.md:34-63]()

---

## Summary

RGBA layer decomposition is the foundational technique that enables inherent editability in the Qwen-Image-Layered system:

1. **RGBA format** provides four channels (Red, Green, Blue, Alpha) where the alpha channel encodes transparency
2. **Decomposition** physically separates a composite image into multiple RGBA layers, each containing isolated components
3. **Physical isolation** ensures each layer occupies distinct alpha-masked regions, enabling independent manipulation
4. **PNG format** preserves the alpha channel, allowing layers to be saved, edited, and recomposed without loss
5. **Alpha compositing** reconstructs the original image by stacking layers from bottom to top

This physical separation is the key differentiator from traditional image editing approaches that operate on flattened pixel data. By isolating components into independent RGBA layers, the system enables high-fidelity operations like resizing, repositioning, and recoloring without affecting other content.

**Sources:** [README.md:11-13](), [README.md:34-63]()

---

# Page: Inherent Editability

# Inherent Editability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page explains the concept of **inherent editability** in the Qwen-Image-Layered system: the principle that physical separation of image components into independent RGBA layers enables high-fidelity manipulation operations without affecting other content. This document covers the fundamental editing capabilities enabled by layer decomposition, including the four elementary operations (resize, reposition, recolor, delete) and the consistency guarantees they provide.

For details on the RGBA layer structure itself, see [RGBA Layer Decomposition](#3.1). For information on how to programmatically perform these operations in PowerPoint or other editing tools, see [Elementary Layer Operations](#8.2). For the actual editing pipeline using AI models, see [Layer Editing System](#6).

---

## Concept Overview

**Inherent editability** refers to the property that each decomposed layer can be independently manipulated without requiring complex algorithms or AI models for basic operations. Unlike traditional image editing approaches that operate on merged pixel data, the layered representation physically isolates semantic or structural components, making edits **intrinsic** to the layer structure rather than requiring computational inference.

### Key Principle: Physical Isolation

The core principle is that by decomposing an image into separate RGBA layers (as performed by `QwenImageLayeredPipeline`), each layer becomes an **independent editing unit**. Because layers are stored as separate image files with alpha channels, elementary operations can be performed using simple geometric transformations or pixel-level operations without affecting other layers.

```mermaid
graph TB
    subgraph Traditional["Traditional Merged Image Editing"]
        MergedImg["Merged RGB Image"]
        ComplexEdit["Complex Editing Algorithms<br/>Object Detection + Inpainting"]
        Artifacts["Potential Artifacts<br/>Consistency Issues"]
        
        MergedImg --> ComplexEdit
        ComplexEdit --> Artifacts
    end
    
    subgraph Layered["Layered Image Editing"]
        DecomposedLayers["Decomposed RGBA Layers<br/>QwenImageLayeredPipeline output"]
        SimpleOps["Elementary Operations<br/>Direct Geometric/Pixel Transforms"]
        HighFidelity["High-Fidelity Results<br/>Perfect Consistency"]
        
        DecomposedLayers --> SimpleOps
        SimpleOps --> HighFidelity
    end
    
    MergedImg -.->|"QwenImageLayeredPipeline<br/>decomposition"| DecomposedLayers
    
    style DecomposedLayers fill:#f0f0f0,stroke:#333,stroke-width:2px
    style SimpleOps fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Comparison: Traditional vs. Layered Editing Approaches**

Sources: [README.md:12-12](), [README.md:80-80]()

---

## The Four Elementary Operations

The layered structure naturally supports four high-fidelity elementary operations that require no AI inference once decomposition is complete. These operations are demonstrated in the README showcase and can be performed in any layer-aware editing environment.

### Operation Matrix

| Operation | Description | Layer Independence | Typical Use Case |
|-----------|-------------|-------------------|------------------|
| **Resize** | Scale layer dimensions without distortion | Complete | Adjusting object sizes |
| **Reposition** | Translate layer to new canvas coordinates | Complete | Rearranging composition |
| **Recolor** | Modify pixel RGB values while preserving alpha | Complete | Changing colors/appearance |
| **Delete** | Remove layer entirely | Complete | Removing unwanted objects |

### Detailed Operation Descriptions

#### 1. Resize Operation

Resizing a layer involves scaling its dimensions independently while preserving the alpha channel boundaries. Because each layer is isolated, resizing does not cause distortion or affect adjacent content.

```mermaid
flowchart LR
    OrigLayer["Original Layer<br/>(RGBA PNG)<br/>Size: 640x640"]
    ResizeOp["Resize Transform<br/>PIL.Image.resize()<br/>or PowerPoint scale"]
    ResizedLayer["Resized Layer<br/>(RGBA PNG)<br/>Size: 320x320"]
    OtherLayers["Other Layers<br/>Unchanged"]
    
    OrigLayer --> ResizeOp
    ResizeOp --> ResizedLayer
    OtherLayers -.->|"Not affected"| ResizedLayer
    
    style ResizeOp fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Example from README**: "We can also resize an object without distortion" [README.md:94-95]()

The resize operation maintains aspect ratio and transparency information. Since layers are separate files, standard image transformation libraries can be used without complex masking or inpainting.

#### 2. Reposition Operation

Repositioning moves a layer to different coordinates within the canvas while maintaining all other properties. This is equivalent to translating the layer's position in a composition.

```mermaid
flowchart TB
    Layer["RGBA Layer<br/>Position: (x1, y1)"]
    TranslateOp["Translation Operation<br/>New coordinates: (x2, y2)<br/>PowerPoint: drag-and-drop<br/>API: composite at new position"]
    NewPos["Layer at New Position<br/>(x2, y2)"]
    Background["Background/Other Layers<br/>Remain at original positions"]
    
    Layer --> TranslateOp
    TranslateOp --> NewPos
    Background -.->|"Unaffected"| NewPos
    
    style TranslateOp fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Example from README**: "After layer decomposition, we can move objects freely within the canvas" [README.md:97-98]()

The reposition operation is particularly powerful in the PowerPoint export workflow (see [PowerPoint Export Workflow](#8.1)), where layers can be dragged to new positions using standard presentation software tools.

#### 3. Recolor Operation

Recoloring modifies the RGB channels of a layer while preserving the alpha channel, enabling color changes without affecting transparency or other layers.

```mermaid
flowchart LR
    OrigColor["Original Layer<br/>RGB: (R1, G1, B1)<br/>Alpha: preserved"]
    ColorTransform["Color Transform<br/>RGB modification<br/>Alpha unchanged"]
    NewColor["Recolored Layer<br/>RGB: (R2, G2, B2)<br/>Alpha: preserved"]
    
    OrigColor --> ColorTransform
    ColorTransform --> NewColor
    
    note1["Other layers see<br/>no changes"]
    NewColor -.-> note1
    
    style ColorTransform fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Example from README**: "For example, we can recolor the first layer and keep all other content untouched" [README.md:82-83]()

Recoloring can be performed using:
- Direct pixel manipulation (RGB channel modification)
- Color adjustment tools in image editors
- Programmatic color transforms using PIL or similar libraries

The key advantage is that the alpha channel (transparency mask) remains unchanged, ensuring the recolored object maintains its original boundaries and doesn't bleed into other layers.

#### 4. Delete Operation

Deleting a layer completely removes it from the composition, cleanly eliminating unwanted objects without leaving artifacts or requiring inpainting.

```mermaid
flowchart TB
    MultiLayer["Composition with N Layers<br/>Layer 1, Layer 2, ..., Layer N"]
    DeleteOp["Delete Operation<br/>Remove Layer i<br/>Delete file or hide layer"]
    ReducedComp["Composition with N-1 Layers<br/>Layer i removed"]
    NoArtifacts["No Artifacts<br/>No inpainting needed<br/>Other layers untouched"]
    
    MultiLayer --> DeleteOp
    DeleteOp --> ReducedComp
    ReducedComp --> NoArtifacts
    
    style DeleteOp fill:#f0f0f0,stroke:#333,stroke-width:2px
    style NoArtifacts fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Example from README**: "Furthermore, the layered structure naturally supports elemetary operations. For example, we can delete unwanted objects cleanly" [README.md:91-92]()

Deletion is achieved by:
- Removing the layer file entirely
- Setting layer visibility to hidden in compositing tools
- Excluding the layer from the final merge operation

This is fundamentally different from traditional object removal, which requires:
1. Object segmentation
2. Background inpainting
3. Potential artifact cleanup

Sources: [README.md:82-98]()

---

## Consistency Guarantees

The physical isolation of layers provides **fundamental consistency guarantees** that are difficult to achieve with traditional editing approaches.

### Isolation Properties

```mermaid
graph TB
    subgraph LayerStructure["Layer-Based Isolation"]
        L1["Layer 1<br/>(RGBA PNG)"]
        L2["Layer 2<br/>(RGBA PNG)"]
        L3["Layer 3<br/>(RGBA PNG)"]
    end
    
    subgraph Properties["Guaranteed Properties"]
        P1["Edit operations on Layer i<br/>affect only Layer i pixels"]
        P2["Alpha channels prevent<br/>pixel bleeding between layers"]
        P3["Other layers remain<br/>bit-identical"]
        P4["Composition order preserved<br/>across edits"]
    end
    
    L1 --> P1
    L2 --> P2
    L3 --> P3
    LayerStructure --> P4
    
    style P1 fill:#f0f0f0,stroke:#333,stroke-width:2px
    style P2 fill:#f0f0f0,stroke:#333,stroke-width:2px
    style P3 fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Consistency Statement from README**: "After decomposition, edits are applied exclusively to the target layer, physically isolating it from the rest of the content, and thereby fundamentally ensuring consistency across edits." [README.md:80-80]()

### Why Consistency is Guaranteed

The consistency guarantees stem from the file system and data structure level:

1. **Separate Files**: Each layer is stored as an independent PNG file with RGBA channels
2. **Alpha Channel Boundaries**: The alpha channel defines exact pixel ownership - no ambiguity
3. **No Shared State**: Layers have no computational dependencies on each other
4. **Compositing Order**: Final image reconstruction is a simple alpha-blending operation

This contrasts with AI-based editing approaches that may:
- Generate inconsistent results across iterations
- Introduce artifacts at object boundaries
- Affect unintended regions due to model uncertainty
- Require multiple attempts to achieve desired results

Sources: [README.md:80-80]()

---

## Implementation in the Codebase

While inherent editability is conceptual, it is realized through the output format and export mechanisms in the codebase.

### Output Format Enabling Editability

The `QwenImageLayeredPipeline` outputs layers as PIL Image objects in RGBA format, which are then saved as PNG files:

```mermaid
flowchart LR
    Pipeline["QwenImageLayeredPipeline"]
    Output["output.images[0]<br/>List of PIL.Image.Image<br/>RGBA mode"]
    Files["Saved PNG Files<br/>0.png, 1.png, ...<br/>Each with alpha channel"]
    EditEnv["Editing Environment<br/>PowerPoint, GIMP, Photoshop<br/>or programmatic tools"]
    
    Pipeline --> Output
    Output --> Files
    Files --> EditEnv
    
    note1["RGBA format ensures<br/>transparency preservation"]
    Files -.-> note1
    
    style Output fill:#f0f0f0,stroke:#333,stroke-width:2px
    style Files fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Code Reference**: The pipeline returns images which are saved in the example code [README.md:61-62]():
```python
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

### PowerPoint Export for Manual Editing

The `imagelist_to_pptx` utility function (referenced in the README and implemented in `src/app.py`) exports layers to PowerPoint format, where users can perform all four elementary operations using standard presentation software tools:

| Operation | PowerPoint Implementation |
|-----------|--------------------------|
| Resize | Corner drag handles or size controls |
| Reposition | Drag-and-drop or arrow keys |
| Recolor | Format > Color adjustments |
| Delete | Select layer and press Delete key |

**Code References**:
- PowerPoint export mentioned: [README.md:66-66]()
- Decomposition web UI that provides PPTX export: [README.md:67-69]()

Sources: [README.md:61-69]()

---

## Relationship to AI-Based Editing

While inherent editability covers geometric and color operations, the system also supports **AI-powered content editing** through the `QwenImageEditPlusPipeline` for more complex transformations like object replacement.

### Editing Capability Hierarchy

```mermaid
graph TB
    subgraph Elementary["Elementary Operations<br/>(Inherent Editability)"]
        E1["Resize"]
        E2["Reposition"]
        E3["Recolor"]
        E4["Delete"]
    end
    
    subgraph AIBased["AI-Based Operations<br/>(QwenImageEditPlusPipeline)"]
        A1["Object Replacement<br/>'girl to boy'"]
        A2["Content Generation<br/>'revise text to Qwen-Image'"]
        A3["Style Transfer"]
        A4["Semantic Modifications"]
    end
    
    Elementary -.->|"No AI required<br/>Direct manipulation"| note1["Simple & Fast<br/>Perfect Fidelity"]
    AIBased -.->|"AI inference required<br/>Generative models"| note2["Complex & Slower<br/>High Quality"]
    
    Both["Combined Workflow"]
    Elementary --> Both
    AIBased --> Both
    
    style Elementary fill:#f0f0f0,stroke:#333,stroke-width:2px
    style AIBased fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Examples from README**:
- AI-based layer replacement: "We can also replace the second layer from a girl to a boy (The target layer is edited using Qwen-Image-Edit)" [README.md:85-86]()
- AI-based text revision: "Here, we revise the text to 'Qwen-Image' (The target layer is edited using Qwen-Image-Edit)" [README.md:88-89]()

The layer-based architecture enables both types of operations:
1. **Elementary operations** work directly on the RGBA files with no inference
2. **AI operations** take a layer as input, generate modified content, and output a new RGBA layer that replaces the original

For details on the AI-based editing pipeline, see [Layer Editing System](#6).

Sources: [README.md:85-89]()

---

## Summary

Inherent editability is the core value proposition of the Qwen-Image-Layered system. By physically decomposing images into independent RGBA layers, the system enables:

1. **Four elementary operations** (resize, reposition, recolor, delete) that require no AI inference
2. **Perfect consistency** through physical isolation - edits to one layer never affect others
3. **High fidelity** - operations are lossless geometric/pixel transforms
4. **Compatibility** with standard editing tools (PowerPoint, Photoshop, GIMP, etc.)
5. **Composability** with AI-based editing for complex content modifications

The combination of physical layer separation and optional AI-powered editing provides a flexible framework for image manipulation that balances simplicity (for basic operations) with power (for complex transformations).

Sources: [README.md:12-12](), [README.md:80-98]()

---

# Page: Variable and Recursive Decomposition

# Variable and Recursive Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents two advanced decomposition capabilities of the Qwen-Image-Layered system: **variable-layer decomposition** (flexible control over the number of output layers) and **recursive decomposition** (decomposing individual layers into sub-layers). These features provide granular control over image decomposition granularity and enable hierarchical layer structures.

For information about the basic decomposition process, see [RGBA Layer Decomposition](#3.1). For information about decomposition pipeline initialization and parameters, see [QwenImageLayeredPipeline Architecture](#5.1) and [Input Parameters Reference](#5.2).

---

## Variable-Layer Decomposition

### Concept

Variable-layer decomposition allows the system to produce a **user-specified number of output layers** ranging from 2 to 10 layers per decomposition operation. Unlike fixed-layer systems, Qwen-Image-Layered dynamically adjusts the decomposition granularity based on the `layers` parameter, enabling users to choose the appropriate level of detail for their use case.

The same input image can be decomposed into different numbers of layers depending on requirements:
- **Fewer layers** (2-3): Coarse decomposition for simple images or when broad component separation is sufficient
- **More layers** (8-10): Fine-grained decomposition for complex images requiring detailed element isolation

### Configuration

The number of output layers is controlled via the `layers` parameter in the `QwenImageLayeredPipeline` inference call:

**Parameter Specification:**
| Parameter | Type | Valid Range | Default | Description |
|-----------|------|-------------|---------|-------------|
| `layers` | `int` | 2-10 | 4 | Number of RGBA layers to generate |

**Example Usage:**

```python
# Coarse decomposition (3 layers)
inputs = {
    "image": image,
    "layers": 3,
    "resolution": 640,
    "num_inference_steps": 50,
    # ... other parameters
}
output_3_layers = pipeline(**inputs)

# Fine-grained decomposition (8 layers)
inputs["layers"] = 8
output_8_layers = pipeline(**inputs)
```

The pipeline automatically adjusts its internal generation strategy based on the requested layer count, ensuring semantic coherence across all output layers regardless of the specified number.

Sources: [README.md:100-103](), [README.md:44-55]()

---

### Variable-Layer Decomposition Flow

```mermaid
flowchart TB
    Input["Input Image<br/>(RGBA)"]
    
    subgraph Pipeline["QwenImageLayeredPipeline"]
        direction TB
        Init["Initialize Pipeline<br/>from_pretrained()"]
        Config["Configure Parameters<br/>layers: 2-10"]
        Inference["Run Inference<br/>pipeline(**inputs)"]
    end
    
    subgraph Outputs["Variable Layer Outputs"]
        direction LR
        Coarse["Coarse Mode<br/>layers=3<br/>Output: 3 RGBA layers"]
        Medium["Medium Mode<br/>layers=5<br/>Output: 5 RGBA layers"]
        Fine["Fine Mode<br/>layers=8<br/>Output: 8 RGBA layers"]
    end
    
    Input --> Init
    Init --> Config
    Config --> Inference
    
    Inference -->|layers=3| Coarse
    Inference -->|layers=5| Medium
    Inference -->|layers=8| Fine
```

**Diagram: Variable-layer decomposition configuration flow**

Sources: [README.md:100-103](), [README.md:34-63]()

---

### Use Cases

| Use Case | Recommended Layer Count | Rationale |
|----------|------------------------|-----------|
| Simple compositions (logo, icon) | 2-3 layers | Minimize complexity, fast processing |
| Standard images (product photos) | 4-5 layers | Balance between detail and manageability |
| Complex scenes (multi-object compositions) | 6-8 layers | Fine-grained element isolation |
| Highly detailed images (artistic works) | 8-10 layers | Maximum granularity for precise editing |

Sources: [README.md:100-103]()

---

## Recursive Decomposition

### Concept

Recursive decomposition enables **hierarchical layer decomposition** by treating any individual layer from a previous decomposition as input for a new decomposition operation. This creates a tree-like structure where layers can be subdivided into sub-layers, enabling theoretically infinite decomposition depth.

**Key Characteristics:**
- Any output layer can become input for further decomposition
- Maintains RGBA format throughout recursive operations
- Enables multi-level hierarchical editing capabilities
- Allows progressive refinement of decomposition granularity

This approach is particularly valuable when:
1. Initial decomposition produces layers that contain multiple distinct elements
2. Fine-grained control over specific layer components is required
3. Hierarchical organization of image elements is desired

Sources: [README.md:105-107]()

---

### Recursive Decomposition Workflow

```mermaid
flowchart TB
    Original["Original Input Image<br/>(RGBA)"]
    
    subgraph FirstPass["First Decomposition Pass"]
        direction TB
        Pipeline1["QwenImageLayeredPipeline<br/>layers=4"]
        Output1["Output: 4 RGBA Layers<br/>Layer 0, Layer 1, Layer 2, Layer 3"]
    end
    
    subgraph Inspection["Layer Inspection"]
        Select["Select Target Layer<br/>e.g., Layer 1<br/>(contains multiple elements)"]
    end
    
    subgraph SecondPass["Recursive Decomposition Pass"]
        direction TB
        Pipeline2["QwenImageLayeredPipeline<br/>layers=3<br/>input=Layer 1"]
        Output2["Output: 3 Sub-Layers<br/>Layer 1.0, Layer 1.1, Layer 1.2"]
    end
    
    subgraph FinalStructure["Hierarchical Layer Structure"]
        direction TB
        Root["Original Image"]
        L0["Layer 0"]
        L1["Layer 1<br/>(decomposed)"]
        L2["Layer 2"]
        L3["Layer 3"]
        L1_0["Layer 1.0"]
        L1_1["Layer 1.1"]
        L1_2["Layer 1.2"]
        
        Root --> L0
        Root --> L1
        Root --> L2
        Root --> L3
        L1 --> L1_0
        L1 --> L1_1
        L1 --> L1_2
    end
    
    Original --> Pipeline1
    Pipeline1 --> Output1
    Output1 --> Select
    Select --> Pipeline2
    Pipeline2 --> Output2
    Output2 --> FinalStructure
```

**Diagram: Recursive decomposition workflow showing hierarchical layer structure**

Sources: [README.md:105-107]()

---

### Implementation Pattern

The recursive decomposition pattern follows this general structure:

**Step 1: Initial Decomposition**
```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline once
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)

# First pass decomposition
original_image = Image.open("input.png").convert("RGBA")
first_pass_inputs = {
    "image": original_image,
    "layers": 4,
    "resolution": 640,
    "num_inference_steps": 50,
    # ... other parameters
}

with torch.inference_mode():
    first_pass_output = pipeline(**first_pass_inputs)
    first_layers = first_pass_output.images[0]  # List of 4 RGBA layers
```

**Step 2: Select Target Layer**
```python
# Identify layer requiring further decomposition
target_layer = first_layers[1]  # Select Layer 1 for recursive decomposition
target_layer.save("layer_1_original.png")
```

**Step 3: Recursive Decomposition**
```python
# Second pass: decompose the selected layer
second_pass_inputs = {
    "image": target_layer,  # Use layer as input
    "layers": 3,  # Decompose into 3 sub-layers
    "resolution": 640,
    "num_inference_steps": 50,
    # ... other parameters (use same seed for consistency or different for variation)
}

with torch.inference_mode():
    second_pass_output = pipeline(**second_pass_inputs)
    sub_layers = second_pass_output.images[0]  # List of 3 sub-layers

# Save sub-layers
for i, sub_layer in enumerate(sub_layers):
    sub_layer.save(f"layer_1_sublayer_{i}.png")
```

**Step 4: Reconstruct Hierarchy**
The final image can be reconstructed by compositing the hierarchy:
- Layers 0, 2, 3 from first pass remain unchanged
- Layer 1 is replaced by the composition of sub-layers 1.0, 1.1, 1.2

Sources: [README.md:105-107](), [README.md:34-63]()

---

### Code Entity Mapping

```mermaid
graph TB
    subgraph API["Python API Interface"]
        FromPretrained["QwenImageLayeredPipeline.from_pretrained()"]
        PipelineCall["pipeline(**inputs)"]
    end
    
    subgraph InputDict["inputs Dictionary"]
        ImageParam["'image': PIL.Image<br/>(RGBA format)"]
        LayersParam["'layers': int<br/>(2-10 range)"]
        OtherParams["'resolution': int<br/>'num_inference_steps': int<br/>'generator': torch.Generator<br/>etc."]
    end
    
    subgraph Output["Output Structure"]
        OutputImages["output.images[0]<br/>(List[PIL.Image])"]
        IndividualLayer["Each element:<br/>RGBA PIL.Image<br/>(can be input for recursion)"]
    end
    
    subgraph RecursiveFlow["Recursive Pattern"]
        OriginalInput["original_image<br/>(RGBA PIL.Image)"]
        FirstDecomp["first_pass_output.images[0]<br/>(List of N layers)"]
        SelectLayer["selected_layer = first_layers[i]<br/>(Single RGBA PIL.Image)"]
        SecondDecomp["second_pass_output.images[0]<br/>(List of M sub-layers)"]
    end
    
    FromPretrained --> PipelineCall
    ImageParam --> PipelineCall
    LayersParam --> PipelineCall
    OtherParams --> PipelineCall
    
    PipelineCall --> OutputImages
    OutputImages --> IndividualLayer
    
    OriginalInput -->|first pass| FirstDecomp
    FirstDecomp -->|select one| SelectLayer
    SelectLayer -->|second pass| SecondDecomp
    
    IndividualLayer -.->|"can become input<br/>for recursive pass"| ImageParam
```

**Diagram: Code entity mapping for variable and recursive decomposition**

Sources: [README.md:34-63](), [README.md:105-107]()

---

## Practical Considerations

### Variable-Layer Decomposition Best Practices

| Consideration | Recommendation |
|---------------|----------------|
| **Layer count selection** | Start with 4-5 layers for most images; adjust based on results |
| **Computational cost** | Higher layer counts increase inference time linearly |
| **Semantic coherence** | Model maintains semantic consistency across all layer counts |
| **Resolution impact** | Higher resolutions (640 vs 1024) may benefit from more layers |

### Recursive Decomposition Best Practices

| Consideration | Recommendation |
|---------------|----------------|
| **Maximum depth** | Limit to 2-3 levels of recursion for practical use |
| **Layer selection** | Target layers that contain multiple distinct visual elements |
| **Parameter consistency** | Use same resolution and inference steps across recursive passes |
| **Memory management** | Each recursive pass generates new layers; monitor storage |
| **Seed control** | Use different seeds for variation, same seed for deterministic results |

### Parameter Interaction Table

| First Pass Layers | Recursive Target | Second Pass Layers | Total Layer Count | Use Case |
|-------------------|------------------|-------------------|-------------------|----------|
| 3 | Layer 1 | 2 | 4 (1 replaced by 2) | Simple refinement |
| 4 | Layer 2 | 3 | 6 (1 replaced by 3) | Standard recursion |
| 5 | Layers 1, 3 | 2 each | 9 (2 replaced by 4) | Multi-target recursion |
| 8 | Layer 5 | 4 | 11 (1 replaced by 4) | Deep decomposition |

Sources: [README.md:44-55](), [README.md:100-107]()

---

## Hierarchical Decomposition Strategy

```mermaid
flowchart TB
    Start["Input Image Analysis"]
    
    Decision1{"Image Complexity?"}
    
    Simple["Simple Image<br/>(2-3 elements)"]
    Medium["Medium Complexity<br/>(4-6 elements)"]
    Complex["High Complexity<br/>(7+ elements)"]
    
    SimpleDecomp["First Pass:<br/>layers=2-3"]
    MediumDecomp["First Pass:<br/>layers=4-5"]
    ComplexDecomp["First Pass:<br/>layers=6-8"]
    
    Evaluate["Evaluate Layer Quality"]
    
    Decision2{"Layers Need<br/>Refinement?"}
    
    Recursive["Apply Recursive<br/>Decomposition:<br/>Select target layer(s)<br/>Second pass: layers=2-4"]
    
    Done["Final Layer Structure<br/>Ready for Editing"]
    
    Start --> Decision1
    Decision1 -->|Simple| Simple
    Decision1 -->|Medium| Medium
    Decision1 -->|Complex| Complex
    
    Simple --> SimpleDecomp
    Medium --> MediumDecomp
    Complex --> ComplexDecomp
    
    SimpleDecomp --> Evaluate
    MediumDecomp --> Evaluate
    ComplexDecomp --> Evaluate
    
    Evaluate --> Decision2
    Decision2 -->|Yes| Recursive
    Decision2 -->|No| Done
    Recursive --> Done
```

**Diagram: Decision strategy for applying variable and recursive decomposition**

Sources: [README.md:100-107]()

---

## Combination with Other Features

Both variable and recursive decomposition can be combined with other system features:

### Integration with Elementary Operations

After decomposition (variable or recursive), all output layers support elementary operations:
- **Resize**: Scale individual layers without distortion
- **Reposition**: Move layers independently within the canvas
- **Recolor**: Modify layer colors while preserving structure
- **Delete**: Remove unwanted layers cleanly

See [Elementary Layer Operations](#8.2) for detailed operation documentation.

### Integration with Layer Editing

Output layers from variable or recursive decomposition can be edited using the Qwen-Image-Edit system:
- Edit individual layers with text prompts
- Maintain transparency through RMBG-2.0 processing
- Replace layer content while preserving layer structure

See [Layer Editing System](#6) for editing workflow documentation.

### Integration with PPTX Export

All decomposition outputs (regardless of layer count or recursion depth) can be exported to PowerPoint format:
- Each layer becomes an independent slide
- Hierarchical structures require manual organization in PowerPoint
- Enables manual editing and layer rearrangement

See [PowerPoint Export Workflow](#8.1) for export documentation.

Sources: [README.md:12](), [README.md:66-69](), [README.md:71-74]()

---

## Summary

The Qwen-Image-Layered system provides two complementary advanced decomposition capabilities:

1. **Variable-Layer Decomposition**: Flexible control over output layer count (2-10 layers) via the `layers` parameter in `QwenImageLayeredPipeline`, enabling users to adjust decomposition granularity based on image complexity and editing requirements.

2. **Recursive Decomposition**: Hierarchical decomposition where any output layer can be used as input for further decomposition, creating tree-like layer structures with theoretically infinite depth for fine-grained element isolation.

These features are controlled through standard pipeline parameters and require no specialized configuration beyond standard `QwenImageLayeredPipeline` initialization. Both capabilities integrate seamlessly with the system's elementary operations, editing tools, and export functionality.

Sources: [README.md:100-107](), [README.md:34-63]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This document provides an overview of the three user interfaces available for interacting with the Qwen-Image-Layered system. Each interface serves different use cases and audiences, from programmatic automation to interactive visual editing.

**Scope**: This page covers the high-level architecture and comparison of all three interfaces. For detailed documentation on each interface's specific functionality, see:
- Python API: [4.1](#4.1)
- Decomposition Web UI: [4.2](#4.2) 
- Editing Web UI: [4.3](#4.3)

For information about the underlying decomposition pipeline, see [5](#5). For editing system details, see [6](#6).

## Interface Architecture Overview

The system provides three distinct entry points, each designed for specific workflows:

```mermaid
graph TB
    subgraph "Interface Layer"
        API["Python API<br/>(Direct Pipeline Usage)"]
        DecompUI["Decomposition Web UI<br/>(src/app.py)"]
        EditUI["Editing Web UI<br/>(src/tool/edit_rgba_image.py)"]
    end
    
    subgraph "Core ML Pipelines"
        DecompPipe["QwenImageLayeredPipeline"]
        EditPipe["QwenImageEditPlusPipeline"]
        RMBG["AutoModelForImageSegmentation<br/>(briaai/RMBG-2.0)"]
    end
    
    subgraph "User Types"
        Developer["Developers<br/>Automation Scripts"]
        Interactive["Interactive Users<br/>Visual Feedback"]
        Editor["Layer Editors<br/>Refinement Tasks"]
    end
    
    Developer --> API
    Interactive --> DecompUI
    Editor --> EditUI
    
    API --> DecompPipe
    DecompUI --> DecompPipe
    EditUI --> EditPipe
    EditUI --> RMBG
    
    DecompPipe --> OutputLayers["RGBA Layer Files"]
    OutputLayers -.->|"can be edited"| EditUI
```

**Diagram: Three Interface Pathways to Core Functionality**

Sources: [README.md:23-74](), [src/app.py:1-16](), [src/tool/edit_rgba_image.py:1-22]()

## Interface Comparison

| Feature | Python API | Decomposition Web UI | Editing Web UI |
|---------|-----------|---------------------|----------------|
| **Primary File** | Direct import | `src/app.py` | `src/tool/edit_rgba_image.py` |
| **Launch Method** | `from diffusers import QwenImageLayeredPipeline` | `python src/app.py` | `python src/tool/edit_rgba_image.py` |
| **Core Pipeline** | `QwenImageLayeredPipeline` | `QwenImageLayeredPipeline` | `QwenImageEditPlusPipeline` + `RMBG-2.0` |
| **Input Format** | PIL Image (RGBA) | Image upload (RGBA) | Image upload (RGBA) + text prompt |
| **Output Format** | `List[PIL.Image]` | Gallery display + PNG files | Single edited RGBA image |
| **Key Functionality** | Decomposition | Decomposition + PPTX export | Layer editing + background removal |
| **Interactive Preview** | No | Yes (Gradio gallery) | Yes (side-by-side) |
| **Batch Processing** | Yes | No | No |
| **Server Port** | N/A | 7869 | Default (7860) |
| **Use Case** | Automation, scripts | Interactive decomposition | Layer refinement |

Sources: [README.md:34-74](), [src/app.py:14-16,47-91,210-213](), [src/tool/edit_rgba_image.py:16-17,34-81,159]()

## Interface Integration Workflow

The three interfaces are designed to work together in a complete workflow:

```mermaid
sequenceDiagram
    participant User
    participant API as "Python API<br/>QwenImageLayeredPipeline"
    participant DecompUI as "Decomposition UI<br/>src/app.py"
    participant Files as "File System<br/>RGBA Layers"
    participant EditUI as "Editing UI<br/>edit_rgba_image.py"
    participant PPTX as "PowerPoint<br/>Manual Editing"
    
    alt Programmatic Workflow
        User->>API: "from diffusers import QwenImageLayeredPipeline"
        User->>API: "pipeline.from_pretrained()"
        User->>API: "pipeline(image, layers=4)"
        API-->>User: "List[PIL.Image]"
        User->>Files: "image.save(f'{i}.png')"
    end
    
    alt Interactive Decomposition
        User->>DecompUI: "Upload image + configure parameters"
        DecompUI->>DecompUI: "infer() function"
        DecompUI-->>User: "Display in gr.Gallery"
        
        opt Export to PowerPoint
            User->>DecompUI: "Click 'Export as PPTX'"
            DecompUI->>DecompUI: "export_gallery()"
            DecompUI->>DecompUI: "imagelist_to_pptx()"
            DecompUI-->>User: "Download .pptx file"
            User->>PPTX: "Manual editing in PowerPoint"
        end
        
        opt Save Layers
            DecompUI->>Files: "Save PNG files"
        end
    end
    
    alt Layer Editing
        User->>EditUI: "Upload RGBA layer + edit prompt"
        EditUI->>EditUI: "blend_with_green_bg()"
        EditUI->>EditUI: "pipe() - QwenImageEditPlusPipeline"
        EditUI->>EditUI: "rmbg_model() - background removal"
        EditUI-->>User: "Display edited RGBA layer"
        User->>Files: "Save edited layer"
    end
```

**Diagram: Complete Workflow Across All Three Interfaces**

Sources: [README.md:34-74](), [src/app.py:41-91](), [src/tool/edit_rgba_image.py:27-81]()

## Launching the Interfaces

### Python API Launch

The Python API requires direct import and initialization:

```python
from diffusers import QwenImageLayeredPipeline
import torch

pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
```

No server launch required. See [4.1](#4.1) for detailed API usage.

Sources: [README.md:34-42]()

### Decomposition Web UI Launch

Launch the Gradio-based decomposition interface:

```bash
python src/app.py
```

This starts a web server on `0.0.0.0:7869` as configured in [src/app.py:210-213](). The interface loads `QwenImageLayeredPipeline` on initialization at [src/app.py:14-16]().

Sources: [README.md:66-69](), [src/app.py:14-16,210-213]()

### Editing Web UI Launch

Launch the Gradio-based editing interface:

```bash
python src/tool/edit_rgba_image.py
```

This starts a web server on the default Gradio port (7860) as specified in [src/tool/edit_rgba_image.py:159](). The interface loads both `QwenImageEditPlusPipeline` and `RMBG-2.0` on initialization at [src/tool/edit_rgba_image.py:16-17]().

Sources: [README.md:71-74](), [src/tool/edit_rgba_image.py:16-17,159]()

## Code Entity Mapping

This diagram maps high-level interface concepts to specific code entities:

```mermaid
graph LR
    subgraph "Decomposition Interface"
        DecompUI["src/app.py<br/>Gradio Application"]
        InferFunc["infer()<br/>Main processing function"]
        ExportFunc["export_gallery()<br/>PPTX export"]
        PPTXFunc["imagelist_to_pptx()<br/>File generation"]
        GalleryComp["gr.Gallery<br/>Layer display"]
    end
    
    subgraph "Editing Interface"
        EditUI["src/tool/edit_rgba_image.py<br/>Gradio Application"]
        EditInfer["infer()<br/>Edit + background removal"]
        BlendFunc["blend_with_green_bg()<br/>Preprocessing"]
        PipeVar["pipe<br/>QwenImageEditPlusPipeline"]
        RMBGVar["rmbg_model<br/>AutoModelForImageSegmentation"]
    end
    
    subgraph "Python API"
        ImportStmt["from diffusers import<br/>QwenImageLayeredPipeline"]
        PipelineClass["QwenImageLayeredPipeline"]
        FromPretrained["from_pretrained()<br/>Model loading"]
        CallMethod["__call__()<br/>Inference execution"]
    end
    
    DecompUI --> InferFunc
    InferFunc --> GalleryComp
    DecompUI --> ExportFunc
    ExportFunc --> PPTXFunc
    
    EditUI --> EditInfer
    EditInfer --> BlendFunc
    EditInfer --> PipeVar
    EditInfer --> RMBGVar
    
    ImportStmt --> PipelineClass
    PipelineClass --> FromPretrained
    PipelineClass --> CallMethod
```

**Diagram: Interface Components Mapped to Code Entities**

Sources: [src/app.py:41-91,111-213](), [src/tool/edit_rgba_image.py:27-159](), [README.md:34-63]()

## Interface Selection Guide

### When to Use the Python API

Use the Python API ([4.1](#4.1)) when:
- Integrating decomposition into automated pipelines
- Processing multiple images in batch mode
- Fine-grained control over parameters programmatically
- Building custom applications on top of decomposition
- No interactive feedback needed

The API provides direct access to `QwenImageLayeredPipeline` without web overhead.

### When to Use the Decomposition Web UI

Use the Decomposition Web UI ([4.2](#4.2)) when:
- Interactive exploration of decomposition parameters
- Visual feedback needed during layer generation
- Quick prototyping and parameter tuning
- Exporting to PowerPoint for manual editing (via `imagelist_to_pptx()`)
- Testing with the 13 provided example images at [src/app.py:94-108]()

The UI provides a `gr.Gallery` component for immediate visual feedback.

### When to Use the Editing Web UI

Use the Editing Web UI ([4.3](#4.3)) when:
- Refining individual RGBA layers with text prompts
- AI-powered editing of decomposed layers
- Maintaining transparency during edits (via `RMBG-2.0`)
- Interactive before/after comparison
- No coding required for layer modifications

The UI combines `QwenImageEditPlusPipeline` generation with `AutoModelForImageSegmentation` background removal.

Sources: [README.md:66-74](), [src/app.py:94-108,175-177](), [src/tool/edit_rgba_image.py:16-17,34-81]()

## Interface Data Flow

```mermaid
flowchart TB
    Input["User Input Image<br/>(RGBA Format)"]
    
    subgraph PythonAPI["Python API Path"]
        APICall["pipeline(**inputs)"]
        APIOutput["output.images[0]<br/>List[PIL.Image]"]
    end
    
    subgraph DecompUIPath["Decomposition UI Path"]
        UIUpload["gr.Image upload"]
        UIInfer["infer() function<br/>[src/app.py:47-91]"]
        UIGallery["gr.Gallery display<br/>[src/app.py:175]"]
        UIExport["export_gallery()<br/>[src/app.py:41-45]"]
        UIPPTXFunc["imagelist_to_pptx()<br/>[src/app.py:18-39]"]
        UIPPTXFile["gr.File download<br/>.pptx output"]
    end
    
    subgraph EditUIPath["Editing UI Path"]
        EditUpload["gr.Image upload<br/>RGBA + prompt"]
        EditInfer["infer() function<br/>[src/tool/edit_rgba_image.py:34-81]"]
        EditBlend["blend_with_green_bg()<br/>[line 27-31]"]
        EditPipe["QwenImageEditPlusPipeline<br/>[line 62-70]"]
        EditRMBG["RMBG-2.0 inference<br/>[line 73-76]"]
        EditAlpha["putalpha() mask application<br/>[line 79]"]
        EditResult["gr.Image output<br/>Edited RGBA"]
    end
    
    Input --> APICall
    Input --> UIUpload
    
    APICall --> APIOutput
    
    UIUpload --> UIInfer
    UIInfer --> UIGallery
    UIGallery --> UIExport
    UIExport --> UIPPTXFunc
    UIPPTXFunc --> UIPPTXFile
    
    UIGallery -.->|"Select layer"| EditUpload
    APIOutput -.->|"Save & load"| EditUpload
    
    EditUpload --> EditInfer
    EditInfer --> EditBlend
    EditBlend --> EditPipe
    EditPipe --> EditRMBG
    EditPipe --> EditAlpha
    EditRMBG --> EditAlpha
    EditAlpha --> EditResult
```

**Diagram: Data Flow Through Each Interface Type**

Sources: [README.md:34-63](), [src/app.py:18-91,175](), [src/tool/edit_rgba_image.py:27-81]()

## Key Implementation Details

### Decomposition UI Components

The decomposition interface [src/app.py:111-213]() implements:
- `gr.Image` input with `image_mode="RGBA"` at [src/app.py:116]()
- Parameter controls: seed, prompt, guidance scale, inference steps, layer count at [src/app.py:119-170]()
- `gr.Gallery` for multi-layer display at [src/app.py:175]()
- Export button connected to `export_gallery()` at [src/app.py:176-182]()
- 13 test images loaded as examples at [src/app.py:94-108]()

### Editing UI Components

The editing interface [src/tool/edit_rgba_image.py:94-159]() implements:
- Side-by-side `gr.Image` layout at [src/tool/edit_rgba_image.py:99-102]()
- Text prompt input for edit instructions at [src/tool/edit_rgba_image.py:104-109]()
- Advanced settings accordion with guidance scale and steps at [src/tool/edit_rgba_image.py:112-139]()
- Two-stage processing: generation then background removal at [src/tool/edit_rgba_image.py:62-79]()

### Python API Entry Point

The programmatic interface uses standard diffusers patterns:
- Import: `from diffusers import QwenImageLayeredPipeline` at [README.md:35]()
- Loading: `from_pretrained("Qwen/Qwen-Image-Layered")` at [README.md:39]()
- Device setup: `.to("cuda", torch.bfloat16)` at [README.md:40]()
- Inference: `pipeline(**inputs)` at [README.md:58]()
- Output access: `output.images[0]` at [README.md:59]()

Sources: [README.md:34-63](), [src/app.py:94-213](), [src/tool/edit_rgba_image.py:94-159]()

---

# Page: Python API (Programmatic Interface)

# Python API (Programmatic Interface)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the direct Python API for the Qwen-Image-Layered decomposition system, specifically the `QwenImageLayeredPipeline` class. This API provides programmatic access to the image decomposition functionality, enabling developers to integrate layer decomposition into their own applications and workflows.

This page covers pipeline instantiation, parameter configuration, and basic usage patterns. For detailed parameter descriptions, see [Input Parameters Reference](#5.2). For internal architecture details, see [QwenImageLayeredPipeline Architecture](#5.1). For web-based interfaces, see [Decomposition Web Interface](#4.2).

**Sources:** [README.md:1-129]()

---

## Pipeline Import and Instantiation

### Importing the Pipeline

The `QwenImageLayeredPipeline` class is part of the `diffusers` library and is imported directly from the top-level package:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image
```

**Required imports:**
- `QwenImageLayeredPipeline`: The main decomposition pipeline class
- `torch`: PyTorch library for device configuration and random seed management
- `PIL.Image`: Image loading and manipulation

### Loading Model Weights

The pipeline is initialized using the `from_pretrained()` class method, which downloads and loads model weights from HuggingFace or ModelScope:

```python
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
```

**Model repository locations:**
- HuggingFace: `Qwen/Qwen-Image-Layered`
- ModelScope: `Qwen/Qwen-Image-Layered`

### Device and Precision Configuration

After instantiation, the pipeline must be moved to the appropriate device and precision:

```python
pipeline = pipeline.to("cuda", torch.bfloat16)
```

**Configuration options:**
- **Device**: `"cuda"` for GPU acceleration, `"cpu"` for CPU-only execution
- **Precision**: `torch.bfloat16` (recommended), `torch.float32`, or `torch.float16`

### Progress Bar Configuration

Optionally disable the progress bar for cleaner output:

```python
pipeline.set_progress_bar_config(disable=None)
```

**Sources:** [README.md:34-42]()

---

## Pipeline Initialization Flow

```mermaid
graph TB
    subgraph "Initialization Sequence"
        Import["Import QwenImageLayeredPipeline<br/>from diffusers"]
        Pretrained["Call from_pretrained()<br/>model_id: 'Qwen/Qwen-Image-Layered'"]
        Download["Download model weights<br/>from HuggingFace/ModelScope"]
        Device["Call .to(device, dtype)<br/>device: 'cuda'<br/>dtype: torch.bfloat16"]
        ProgressBar["Call set_progress_bar_config()<br/>disable: None"]
        Ready["Pipeline ready for inference"]
    end
    
    Import --> Pretrained
    Pretrained --> Download
    Download --> Device
    Device --> ProgressBar
    ProgressBar --> Ready
    
    style Pretrained fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Device fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:39-41]()

---

## Basic Usage Pattern

### Input Image Preparation

Input images must be loaded as PIL Image objects in RGBA format:

```python
image = Image.open("asserts/test_images/1.png").convert("RGBA")
```

**Image requirements:**
- Format: RGBA (4 channels: Red, Green, Blue, Alpha)
- Type: `PIL.Image.Image` object
- Conversion: Use `.convert("RGBA")` to ensure correct format

### Parameter Dictionary Structure

All pipeline inputs are passed as a dictionary to the pipeline call:

```python
inputs = {
    "image": image,                           # PIL Image in RGBA format
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,                   # Guidance scale for decomposition
    "negative_prompt": " ",                   # Negative prompt (empty or space)
    "num_inference_steps": 50,               # Number of denoising steps
    "num_images_per_prompt": 1,              # Number of results per input
    "layers": 4,                             # Number of output layers (2-10)
    "resolution": 640,                       # Processing resolution (640 or 1024)
    "cfg_normalize": True,                   # Enable CFG normalization
    "use_en_prompt": True,                   # Use English for auto-captioning
}
```

### Inference Execution

Execute the pipeline within an inference context:

```python
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]
```

**Inference context:**
- `torch.inference_mode()`: Disables gradient computation for faster inference and lower memory usage
- Pipeline returns an output object with `images` attribute

### Output Processing

The output contains a list of RGBA layers as PIL Images:

```python
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

**Output structure:**
- `output.images[0]`: List of PIL Image objects (RGBA format)
- Length: Equal to the `layers` parameter value
- Each image: Transparent RGBA layer containing isolated image components

**Sources:** [README.md:43-63]()

---

## Input-Output Data Flow

```mermaid
graph LR
    subgraph "Input Preparation"
        InputFile["Input Image File<br/>.png, .jpg, etc."]
        PILLoad["PIL.Image.open()"]
        RGBAConvert["convert('RGBA')"]
    end
    
    subgraph "Configuration"
        ParamDict["inputs = {<br/>'image': image,<br/>'generator': torch.Generator(),<br/>'layers': 4,<br/>'resolution': 640,<br/>...}"]
    end
    
    subgraph "Pipeline Execution"
        InferenceMode["torch.inference_mode()"]
        PipelineCall["pipeline(**inputs)"]
    end
    
    subgraph "Output Structure"
        OutputObj["output object"]
        ImagesList["output.images[0]<br/>List[PIL.Image]"]
        Layer0["Layer 0: PIL Image (RGBA)"]
        Layer1["Layer 1: PIL Image (RGBA)"]
        LayerN["Layer N: PIL Image (RGBA)"]
    end
    
    subgraph "Saving"
        Save0["0.png"]
        Save1["1.png"]
        SaveN["N.png"]
    end
    
    InputFile --> PILLoad
    PILLoad --> RGBAConvert
    RGBAConvert --> ParamDict
    ParamDict --> InferenceMode
    InferenceMode --> PipelineCall
    PipelineCall --> OutputObj
    OutputObj --> ImagesList
    ImagesList --> Layer0
    ImagesList --> Layer1
    ImagesList --> LayerN
    Layer0 --> Save0
    Layer1 --> Save1
    LayerN --> SaveN
    
    style PipelineCall fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ImagesList fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:43-63]()

---

## Parameter Configuration

### Essential Parameters

| Parameter | Type | Purpose | Default/Recommended |
|-----------|------|---------|---------------------|
| `image` | `PIL.Image.Image` | Input image in RGBA format | Required |
| `layers` | `int` | Number of output layers to generate | 4 (range: 2-10) |
| `resolution` | `int` | Processing resolution bucket | 640 (recommended) |
| `num_inference_steps` | `int` | Number of denoising iterations | 50 |

### Quality and Control Parameters

| Parameter | Type | Purpose | Default/Recommended |
|-----------|------|---------|---------------------|
| `true_cfg_scale` | `float` | Classifier-free guidance scale | 4.0 |
| `cfg_normalize` | `bool` | Enable CFG normalization | `True` |
| `negative_prompt` | `str` | Negative prompt text | `" "` (space) |
| `use_en_prompt` | `bool` | Use English for auto-captioning | `True` |

### Reproducibility Parameters

| Parameter | Type | Purpose | Default/Recommended |
|-----------|------|---------|---------------------|
| `generator` | `torch.Generator` | Random seed for reproducibility | `torch.Generator(device='cuda').manual_seed(777)` |
| `num_images_per_prompt` | `int` | Number of results per input | 1 |

**Note:** For comprehensive parameter documentation, see [Input Parameters Reference](#5.2).

**Sources:** [README.md:44-55]()

---

## Complete Usage Example

### Minimal Example

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)

# Load and prepare image
image = Image.open("input.png").convert("RGBA")

# Configure and execute
inputs = {
    "image": image,
    "layers": 4,
}

with torch.inference_mode():
    output = pipeline(**inputs)
    
# Save layers
for i, layer in enumerate(output.images[0]):
    layer.save(f"layer_{i}.png")
```

### Full Configuration Example

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline with progress bar disabled
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)

# Load input image
image = Image.open("asserts/test_images/1.png").convert("RGBA")

# Configure all parameters
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}

# Execute decomposition
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]

# Save all layers
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
    print(f"Saved layer {i}: {image.size}, mode: {image.mode}")
```

**Sources:** [README.md:34-63]()

---

## Parameter Dictionary Structure

```mermaid
graph TB
    subgraph "inputs Dictionary"
        Dict["inputs = {}"]
        
        subgraph "Required"
            Image["'image': PIL.Image.Image<br/>RGBA format"]
        end
        
        subgraph "Layer Configuration"
            Layers["'layers': int<br/>Range: 2-10<br/>Default: 4"]
            Resolution["'resolution': int<br/>Options: 640, 1024<br/>Recommended: 640"]
        end
        
        subgraph "Generation Control"
            Steps["'num_inference_steps': int<br/>Default: 50"]
            CFGScale["'true_cfg_scale': float<br/>Default: 4.0"]
            CFGNorm["'cfg_normalize': bool<br/>Default: True"]
        end
        
        subgraph "Prompts"
            NegPrompt["'negative_prompt': str<br/>Default: ' '"]
            UseEN["'use_en_prompt': bool<br/>Default: True"]
        end
        
        subgraph "Reproducibility"
            Generator["'generator': torch.Generator<br/>manual_seed()"]
            NumImages["'num_images_per_prompt': int<br/>Default: 1"]
        end
    end
    
    Dict --> Image
    Dict --> Layers
    Dict --> Resolution
    Dict --> Steps
    Dict --> CFGScale
    Dict --> CFGNorm
    Dict --> NegPrompt
    Dict --> UseEN
    Dict --> Generator
    Dict --> NumImages
    
    style Dict fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Image fill:#fff9e6,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:44-55]()

---

## Output Object Structure

### Accessing Decomposed Layers

The pipeline returns an output object with the following structure:

```python
output = pipeline(**inputs)
```

**Output attributes:**
- `output.images`: List containing result lists
- `output.images[0]`: List of PIL Image objects (one per layer)

### Layer Properties

Each layer in the output is a PIL Image with these characteristics:

| Property | Value | Description |
|----------|-------|-------------|
| Format | RGBA | 4-channel image with alpha transparency |
| Type | `PIL.Image.Image` | Standard PIL Image object |
| Size | Variable | Original input size (unmodified) |
| Content | Isolated component | Single semantic/structural element from input |

### Saving Layers

Layers can be saved individually using PIL's save method:

```python
for i, image in enumerate(output.images[0]):
    image.save(f"layer_{i}.png")
```

**File format recommendations:**
- `.png`: Preserves alpha transparency (recommended)
- `.tiff`: Alternative lossless format with alpha support
- Avoid `.jpg`: Does not support alpha channel

**Sources:** [README.md:57-63]()

---

## Device and Memory Management

### GPU Configuration

For CUDA-enabled systems:

```python
pipeline = pipeline.to("cuda", torch.bfloat16)
```

**Benefits:**
- Faster inference (10-100x compared to CPU)
- Lower memory usage with bfloat16 precision
- Required for real-time applications

### CPU Fallback

For systems without GPU:

```python
pipeline = pipeline.to("cpu", torch.float32)
```

**Considerations:**
- Slower inference time (minutes per image)
- Higher precision options available (float32)
- Suitable for batch processing

### Memory Optimization

To reduce memory usage:

1. Use `torch.bfloat16` precision instead of `torch.float32`
2. Process images at lower resolution (640 instead of 1024)
3. Execute inference within `torch.inference_mode()` context
4. Clear CUDA cache between batches: `torch.cuda.empty_cache()`

**Sources:** [README.md:40-41]()

---

## Integration Patterns

### Batch Processing

Process multiple images sequentially:

```python
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)

image_paths = ["img1.png", "img2.png", "img3.png"]

for idx, path in enumerate(image_paths):
    image = Image.open(path).convert("RGBA")
    
    inputs = {
        "image": image,
        "layers": 4,
        "generator": torch.Generator(device='cuda').manual_seed(777 + idx),
    }
    
    with torch.inference_mode():
        output = pipeline(**inputs)
        
    for layer_idx, layer in enumerate(output.images[0]):
        layer.save(f"output_{idx}_layer_{layer_idx}.png")
```

### Reproducible Results

Ensure consistent outputs across runs using fixed seeds:

```python
seed = 777
generator = torch.Generator(device='cuda').manual_seed(seed)

inputs = {
    "image": image,
    "generator": generator,
    "layers": 4,
}

# This will produce identical results each time
with torch.inference_mode():
    output = pipeline(**inputs)
```

### Progressive Layer Counts

Experiment with different layer counts for the same image:

```python
for num_layers in [2, 4, 6, 8]:
    inputs = {
        "image": image,
        "layers": num_layers,
        "generator": torch.Generator(device='cuda').manual_seed(777),
    }
    
    with torch.inference_mode():
        output = pipeline(**inputs)
        
    # Save with layer count in filename
    for i, layer in enumerate(output.images[0]):
        layer.save(f"{num_layers}_layers_{i}.png")
```

**Sources:** [README.md:34-63]()

---

## Error Handling and Validation

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| `RuntimeError: CUDA out of memory` | Insufficient GPU memory | Reduce resolution or use CPU |
| `TypeError: 'NoneType' object is not subscriptable` | Missing required parameters | Ensure `image` parameter is provided |
| `ValueError: layers must be between 2 and 10` | Invalid layer count | Use value in range [2, 10] |
| `PIL.UnidentifiedImageError` | Invalid image file | Check file format and integrity |

### Input Validation Pattern

```python
def validate_and_decompose(image_path, layers=4):
    """Decompose image with error handling."""
    try:
        # Validate image file
        image = Image.open(image_path).convert("RGBA")
        
        # Validate layer count
        if not (2 <= layers <= 10):
            raise ValueError("Layer count must be between 2 and 10")
        
        # Execute decomposition
        inputs = {"image": image, "layers": layers}
        with torch.inference_mode():
            output = pipeline(**inputs)
            
        return output.images[0]
        
    except FileNotFoundError:
        print(f"Error: Image file not found: {image_path}")
        return None
    except Exception as e:
        print(f"Error during decomposition: {str(e)}")
        return None
```

**Sources:** [README.md:34-63]()

---

## Summary

The Python API provides direct programmatic access to the `QwenImageLayeredPipeline` for image decomposition. Key workflow steps:

1. **Import** the pipeline from `diffusers`
2. **Initialize** using `from_pretrained()` with model ID
3. **Configure** device and precision with `.to()`
4. **Prepare** input image in RGBA format
5. **Execute** decomposition with parameter dictionary
6. **Access** output layers via `output.images[0]`
7. **Save** layers as PNG files

The API supports flexible configuration through a parameter dictionary, enabling control over layer count, resolution, inference quality, and reproducibility. All operations execute efficiently on GPU with bfloat16 precision for production use cases.

For web-based interfaces, see [Decomposition Web Interface](#4.2). For detailed parameter documentation, see [Input Parameters Reference](#5.2). For architectural details, see [QwenImageLayeredPipeline Architecture](#5.1).

**Sources:** [README.md:1-129]()

---

# Page: Decomposition Web Interface (app.py)

# Decomposition Web Interface (app.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



## Purpose and Scope

The Decomposition Web Interface is a Gradio-based application that provides an interactive browser-based interface for decomposing images into RGBA layers using the QwenImageLayeredPipeline. This interface allows users to upload images, configure decomposition parameters through intuitive UI controls, view the resulting layers in a gallery, and export them to PowerPoint format for external editing.

For information about the underlying decomposition pipeline, see [QwenImageLayeredPipeline Architecture](#5.1). For programmatic usage without a web interface, see [Python API](#4.1). For editing individual layers after decomposition, see [Editing Web Interface](#4.3).

---

## System Overview

The web interface serves as the primary user-facing component of the Qwen-Image-Layered system, providing a simplified workflow from image upload to layer visualization and export.

### Application Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        GradioUI["Gradio Web Application<br/>src/app.py:111-213"]
        InputControls["Input Controls<br/>Image, Parameters, Buttons"]
        OutputGallery["Output Gallery<br/>Layer Display"]
        ExportButton["Export Button<br/>PPTX Generation"]
    end
    
    subgraph "Processing Functions"
        InferFunc["infer()<br/>src/app.py:47-91"]
        ExportFunc["export_gallery()<br/>src/app.py:41-45"]
        PPTXFunc["imagelist_to_pptx()<br/>src/app.py:18-39"]
    end
    
    subgraph "Core Pipeline"
        Pipeline["QwenImageLayeredPipeline<br/>src/app.py:14-16"]
    end
    
    subgraph "External Libraries"
        GradioLib["Gradio Framework"]
        PPTXLib["python-pptx Library"]
        TorchLib["PyTorch + CUDA"]
    end
    
    InputControls --> InferFunc
    InferFunc --> Pipeline
    Pipeline --> OutputGallery
    OutputGallery --> ExportFunc
    ExportFunc --> PPTXFunc
    
    GradioUI --> GradioLib
    PPTXFunc --> PPTXLib
    Pipeline --> TorchLib
```

**Sources:** [src/app.py:1-213]()

---

## Pipeline Initialization

The application initializes the QwenImageLayeredPipeline at module load time, configuring it for GPU execution with bfloat16 precision.

### Initialization Code Structure

```mermaid
graph LR
    Import["Import QwenImageLayeredPipeline<br/>src/app.py:1"]
    LoadModel["from_pretrained()<br/>Model: Qwen/Qwen-Image-Layered<br/>src/app.py:14"]
    ConfigDevice["to('cuda', torch.bfloat16)<br/>src/app.py:15"]
    ConfigProgress["set_progress_bar_config()<br/>src/app.py:16"]
    Ready["Pipeline Ready<br/>Global Variable"]
    
    Import --> LoadModel
    LoadModel --> ConfigDevice
    ConfigDevice --> ConfigProgress
    ConfigProgress --> Ready
```

The pipeline is instantiated as a global variable and configured once at startup:

- **Model Loading**: Downloads from HuggingFace (`Qwen/Qwen-Image-Layered`)
- **Device Configuration**: Moves to CUDA device with bfloat16 dtype
- **Progress Bar**: Disabled to prevent console clutter during batch operations

**Sources:** [src/app.py:14-16]()

---

## User Interface Components

The Gradio interface consists of input controls, display areas, and action buttons organized in a responsive layout.

### UI Component Structure

```mermaid
graph TB
    subgraph "Main Container"
        Logo["Logo Display<br/>assets/logo.png<br/>src/app.py:113"]
        
        subgraph "Input Column"
            ImageInput["Image Input<br/>gr.Image<br/>RGBA mode<br/>src/app.py:116"]
        end
        
        subgraph "Controls Column"
            SeedSlider["Seed Slider<br/>Range: 0 to MAX_SEED<br/>src/app.py:119-125"]
            RandomSeed["Randomize Seed<br/>gr.Checkbox<br/>src/app.py:127"]
            PromptBox["Prompt Textbox<br/>Optional<br/>src/app.py:130-135"]
            NegPromptBox["Negative Prompt<br/>Textbox<br/>src/app.py:136-141"]
            GuidanceScale["True Guidance Scale<br/>Range: 1.0-10.0<br/>src/app.py:144-150"]
            InferSteps["Inference Steps<br/>Range: 1-50<br/>src/app.py:152-158"]
            LayerSlider["Layer Count<br/>Range: 2-10<br/>src/app.py:160-166"]
            CFGNorm["CFG Normalization<br/>gr.Checkbox<br/>src/app.py:169"]
            LangSelect["Language Selection<br/>gr.Checkbox<br/>src/app.py:170"]
            RunButton["Decompose Button<br/>src/app.py:173"]
        end
        
        subgraph "Output Area"
            Gallery["Layer Gallery<br/>4 columns<br/>PNG format<br/>src/app.py:175"]
            ExportBtn["Export as PPTX<br/>Button<br/>src/app.py:176"]
            FileOutput["File Download<br/>gr.File<br/>src/app.py:177"]
        end
        
        Examples["Example Images<br/>13 test images<br/>src/app.py:184-191"]
    end
    
    ImageInput --> RunButton
    SeedSlider --> RunButton
    RandomSeed --> RunButton
    PromptBox --> RunButton
    NegPromptBox --> RunButton
    GuidanceScale --> RunButton
    InferSteps --> RunButton
    LayerSlider --> RunButton
    CFGNorm --> RunButton
    LangSelect --> RunButton
    RunButton --> Gallery
    Gallery --> ExportBtn
    ExportBtn --> FileOutput
```

**Sources:** [src/app.py:111-213]()

### Input Parameters

The interface exposes all key decomposition parameters through interactive controls:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `input_image` | Image | N/A | None | Input image in any format, converted to RGBA |
| `seed` | Slider | 0 to 2³¹-1 | 0 | Random seed for reproducibility |
| `randomize_seed` | Checkbox | Boolean | True | Randomize seed on each run |
| `prompt` | Textbox | String | "" | Optional text prompt to guide decomposition |
| `neg_prompt` | Textbox | String | " " | Negative prompt for guidance |
| `true_guidance_scale` | Slider | 1.0 to 10.0 | 4.0 | Controls strength of guidance |
| `num_inference_steps` | Slider | 1 to 50 | 50 | Number of denoising steps |
| `layer` | Slider | 2 to 10 | 4 | Target number of output layers |
| `cfg_norm` | Checkbox | Boolean | True | Enable CFG normalization |
| `use_en_prompt` | Checkbox | Boolean | True | Language for automatic captions (EN/ZH) |

**Sources:** [src/app.py:119-170]()

---

## Image Processing Workflow

The `infer()` function handles the complete processing pipeline from user input to decomposed layers.

### Data Flow Through infer()

```mermaid
sequenceDiagram
    participant UI as "Gradio UI"
    participant InferFunc as "infer()<br/>src/app.py:47-91"
    participant ImageProc as "Image Processing<br/>src/app.py:58-71"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Gallery as "Output Gallery"
    
    UI->>InferFunc: "User clicks Decompose"
    
    alt Randomize Seed
        InferFunc->>InferFunc: "Generate random seed<br/>src/app.py:58-59"
    end
    
    InferFunc->>ImageProc: "input_image"
    
    alt Input is list
        ImageProc->>ImageProc: "Extract first element<br/>src/app.py:61-62"
    end
    
    alt Input is string path
        ImageProc->>ImageProc: "Open and convert to RGBA<br/>src/app.py:64-65"
    end
    
    alt Input is PIL Image
        ImageProc->>ImageProc: "Convert to RGBA<br/>src/app.py:66-67"
    end
    
    alt Input is numpy array
        ImageProc->>ImageProc: "fromarray + convert to RGBA<br/>src/app.py:68-69"
    end
    
    ImageProc->>InferFunc: "pil_image (RGBA)"
    
    InferFunc->>InferFunc: "Build inputs dict<br/>src/app.py:73-85"
    
    InferFunc->>Pipeline: "pipeline(**inputs)<br/>src/app.py:88"
    
    Pipeline-->>InferFunc: "output.images[0]<br/>List of RGBA layers"
    
    InferFunc-->>Gallery: "output_images"
    Gallery-->>UI: "Display layers"
```

**Sources:** [src/app.py:47-91]()

### Input Type Handling

The `infer()` function accepts multiple input types and normalizes them to RGBA format:

1. **List Input**: Extracts the first element [src/app.py:61-62]()
2. **String Path**: Opens image file and converts to RGBA [src/app.py:64-65]()
3. **PIL Image**: Converts directly to RGBA [src/app.py:66-67]()
4. **NumPy Array**: Creates PIL Image from array and converts to RGBA [src/app.py:68-69]()

All inputs undergo RGB→RGBA conversion to ensure transparency channel presence [src/app.py:65-69]().

### Pipeline Invocation

The function constructs an inputs dictionary with all user-specified parameters [src/app.py:73-85]():

```python
inputs = {
    "image": pil_image,
    "generator": torch.Generator(device='cuda').manual_seed(seed),
    "true_cfg_scale": true_guidance_scale,
    "prompt": prompt,
    "negative_prompt": neg_prompt,
    "num_inference_steps": num_inference_steps,
    "num_images_per_prompt": 1,
    "layers": layer,
    "resolution": 640,      # Fixed to 640 for this version
    "cfg_normalize": cfg_norm,
    "use_en_prompt": use_en_prompt, 
}
```

The pipeline is invoked within an inference mode context [src/app.py:87-89](), returning a list of PIL Image objects representing the decomposed layers.

**Sources:** [src/app.py:73-89]()

---

## PowerPoint Export Functionality

The interface provides PPTX export to enable layer editing in presentation software like PowerPoint or Keynote.

### Export Workflow

```mermaid
graph TB
    GalleryData["Gallery Data<br/>List of image file paths"]
    ExtractPaths["Extract paths<br/>export_gallery()<br/>src/app.py:41-45"]
    CreatePPTX["Create PPTX<br/>imagelist_to_pptx()<br/>src/app.py:18-39"]
    
    subgraph "PPTX Creation Process"
        ReadFirst["Read first image<br/>Get dimensions<br/>src/app.py:19-20"]
        ConvertEMU["Convert pixels to EMU<br/>px_to_emu()<br/>src/app.py:22-25"]
        CreatePres["Create Presentation<br/>Set dimensions<br/>src/app.py:27-29"]
        AddSlide["Add single slide<br/>Blank layout<br/>src/app.py:31"]
        AddLayers["Add each layer as picture<br/>Same position/size<br/>src/app.py:33-35"]
        SaveTemp["Save to temp file<br/>src/app.py:37-39"]
    end
    
    TempFile["Temporary PPTX file<br/>Available for download"]
    
    GalleryData --> ExtractPaths
    ExtractPaths --> CreatePPTX
    CreatePPTX --> ReadFirst
    ReadFirst --> ConvertEMU
    ConvertEMU --> CreatePres
    CreatePres --> AddSlide
    AddSlide --> AddLayers
    AddLayers --> SaveTemp
    SaveTemp --> TempFile
```

**Sources:** [src/app.py:18-45]()

### PPTX Structure

The `imagelist_to_pptx()` function creates a PowerPoint file with the following structure:

1. **Dimension Calculation**: Reads the first layer to determine image dimensions [src/app.py:19-20]()
2. **Unit Conversion**: Converts pixels to EMU (English Metric Units) using 96 DPI [src/app.py:22-25]()
3. **Presentation Setup**: Creates presentation with slide dimensions matching the image [src/app.py:27-29]()
4. **Single Slide**: Uses blank layout (index 6) with no placeholders [src/app.py:31]()
5. **Layer Stacking**: Adds each layer as a picture at position (0, 0) with full dimensions [src/app.py:33-35]()
6. **File Output**: Saves to a temporary file and returns the path [src/app.py:37-39]()

#### Coordinate System

```mermaid
graph LR
    Pixels["Pixel Dimensions<br/>From input image"]
    DPI["DPI Setting<br/>Fixed at 96"]
    Inches["Inches<br/>px / dpi"]
    EMU["EMU Units<br/>inches * 914400"]
    PPTXDims["PPTX Dimensions<br/>slide_width, slide_height"]
    
    Pixels --> Inches
    DPI --> Inches
    Inches --> EMU
    EMU --> PPTXDims
```

The conversion formula: `EMU = (pixels / 96) * 914400` [src/app.py:22-25]()

**Sources:** [src/app.py:18-39]()

### Export Button Interaction

The export button is wired to the gallery component [src/app.py:178-182]():

- **Input**: Gallery data (list of image file paths with metadata)
- **Processing**: Extracts first element of each tuple (the file path) [src/app.py:43]()
- **Output**: Downloadable PPTX file through `gr.File` component

**Sources:** [src/app.py:176-182]()

---

## Example Images

The interface includes 13 pre-loaded example images for quick testing and demonstration.

### Example Configuration

```mermaid
graph LR
    ExampleList["examples list<br/>src/app.py:94-108"]
    TestImages["assets/test_images/<br/>1.png through 13.png"]
    GradioExamples["gr.Examples component<br/>src/app.py:184-191"]
    
    TestImages --> ExampleList
    ExampleList --> GradioExamples
    GradioExamples --> InferFunc["Calls infer() on click"]
```

Example images are located in the `assets/test_images/` directory and numbered sequentially [src/app.py:94-108](). The examples component is configured with:

| Property | Value | Description |
|----------|-------|-------------|
| `examples` | List of 13 paths | Image file paths |
| `inputs` | `[input_image]` | Populates image input |
| `outputs` | `[gallery]` | Displays results in gallery |
| `fn` | `infer` | Function to execute |
| `examples_per_page` | 14 | Pagination setting |
| `cache_examples` | False | No pre-computation |
| `run_on_click` | True | Auto-run on selection |

**Sources:** [src/app.py:94-108](), [src/app.py:184-191]()

---

## Launch Configuration

The application launches a web server accessible on the local network.

### Server Configuration

```mermaid
graph TB
    LaunchCall["demo.launch()<br/>src/app.py:210-213"]
    ServerName["server_name: 0.0.0.0<br/>Bind to all interfaces"]
    ServerPort["server_port: 7869<br/>HTTP port"]
    WebServer["Gradio Web Server<br/>Accessible at http://host:7869"]
    
    LaunchCall --> ServerName
    LaunchCall --> ServerPort
    ServerName --> WebServer
    ServerPort --> WebServer
```

The application is launched with the following configuration [src/app.py:210-213]():

- **Server Name**: `0.0.0.0` - Binds to all network interfaces, making the app accessible from other machines
- **Server Port**: `7869` - HTTP port for web access
- **Access URL**: `http://localhost:7869` (local) or `http://<server-ip>:7869` (remote)

To start the interface, execute from the repository root:

```bash
python src/app.py
```

**Sources:** [src/app.py:210-213]()

---

## Component Interactions

The following diagram illustrates how all components interact during a complete decomposition workflow:

```mermaid
graph TB
    User["User Browser"]
    
    subgraph "Gradio Interface"
        Upload["Upload Image"]
        SetParams["Configure Parameters"]
        DecomposeBtn["Click Decompose Button"]
        Gallery["View Layer Gallery"]
        ExportBtn["Click Export PPTX"]
        Download["Download PPTX File"]
    end
    
    subgraph "Processing Layer"
        InferFunc["infer() function<br/>Image normalization<br/>Parameter preparation"]
        Pipeline["QwenImageLayeredPipeline<br/>GPU inference"]
        ExportFunc["export_gallery()<br/>Path extraction"]
        PPTXFunc["imagelist_to_pptx()<br/>EMU conversion<br/>Slide creation"]
    end
    
    subgraph "Storage"
        TempImages["Temporary image files<br/>PNG format"]
        TempPPTX["Temporary PPTX file"]
    end
    
    User --> Upload
    Upload --> SetParams
    SetParams --> DecomposeBtn
    DecomposeBtn --> InferFunc
    InferFunc --> Pipeline
    Pipeline --> TempImages
    TempImages --> Gallery
    Gallery --> User
    
    User --> ExportBtn
    ExportBtn --> ExportFunc
    ExportFunc --> PPTXFunc
    PPTXFunc --> TempPPTX
    TempPPTX --> Download
    Download --> User
```

**Sources:** [src/app.py:1-213]()

---

## Summary

The Decomposition Web Interface (`src/app.py`) provides a user-friendly Gradio-based application for image layer decomposition with the following key features:

- **Interactive Controls**: Sliders, checkboxes, and text inputs for all decomposition parameters
- **Flexible Input**: Supports multiple image formats with automatic RGBA conversion
- **Gallery Display**: Visual presentation of all decomposed layers in a 4-column grid
- **PPTX Export**: One-click export to PowerPoint format for external editing
- **Example Images**: 13 pre-loaded test images for quick experimentation
- **Network Access**: Configurable web server accessible from local network

The interface serves as the primary entry point for non-technical users and provides seamless integration with the underlying QwenImageLayeredPipeline for GPU-accelerated decomposition.

**Sources:** [src/app.py:1-213](), [README.md:65-69]()

---

# Page: Editing Web Interface (edit_rgba_image.py)

# Editing Web Interface (edit_rgba_image.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

The Editing Web Interface provides a Gradio-based application for modifying individual RGBA layers produced by the decomposition system. Located at [src/tool/edit_rgba_image.py](), this interface enables text-guided editing of transparent images while preserving their alpha channels. It combines two ML models in sequence: `QwenImageEditPlusPipeline` for content generation and RMBG-2.0 for background removal.

This interface is distinct from the primary Decomposition Web Interface (see [4.2](#4.2)). While the decomposition interface breaks images into layers, this editing interface modifies those layers. For details on the underlying pipelines, see [6.1](#6.1) (QwenImageEditPlusPipeline) and [6.2](#6.2) (RMBG-2.0).

**Sources**: [README.md:71-74](), [src/tool/edit_rgba_image.py:1-160]()

---

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Model Loading (Lines 11-22)"
        LoadEdit["QwenImageEditPlusPipeline.from_pretrained()<br/>Model: Qwen/Qwen-Image-Edit-2509"]
        LoadRMBG["AutoModelForImageSegmentation.from_pretrained()<br/>Model: briaai/RMBG-2.0"]
        Transforms["rmbg_transforms<br/>Resize, ToTensor, Normalize"]
    end
    
    subgraph "Processing Functions"
        BlendFunc["blend_with_green_bg()<br/>Lines 27-31"]
        InferFunc["infer()<br/>Lines 34-81"]
    end
    
    subgraph "Gradio UI (Lines 94-159)"
        InputImage["gr.Image<br/>image_mode='RGBA'"]
        Prompt["gr.Text<br/>Edit instruction"]
        AdvSettings["gr.Accordion<br/>seed, guidance, steps"]
        RunButton["gr.Button<br/>'Edit!'"]
        Result["gr.Image<br/>Output display"]
    end
    
    LoadEdit --> InferFunc
    LoadRMBG --> InferFunc
    Transforms --> InferFunc
    BlendFunc --> InferFunc
    
    InputImage --> InferFunc
    Prompt --> InferFunc
    AdvSettings --> InferFunc
    RunButton --> InferFunc
    InferFunc --> Result
```

**Diagram: System Architecture of edit_rgba_image.py**

The interface consists of three main sections: model initialization, processing logic, and UI definition. Models are loaded once at startup with explicit device and dtype configuration. The `infer()` function orchestrates the two-stage editing workflow, while Gradio components handle user interaction.

**Sources**: [src/tool/edit_rgba_image.py:11-22](), [src/tool/edit_rgba_image.py:34-81](), [src/tool/edit_rgba_image.py:94-159]()

---

## Model Components

### Pipeline Initialization

The interface initializes two models at application startup:

| Model | Source | Purpose | Configuration |
|-------|--------|---------|---------------|
| `pipe` | `Qwen/Qwen-Image-Edit-2509` | Text-guided image editing | `torch.bfloat16`, CUDA/CPU |
| `rmbg_model` | `briaai/RMBG-2.0` | Background removal | `eval()` mode, CUDA/CPU |

**Sources**: [src/tool/edit_rgba_image.py:12-17]()

### Device and Dtype Configuration

```python
dtype = torch.bfloat16
device = "cuda" if torch.cuda.is_available() else "cpu"
```

Device selection automatically uses CUDA when available, falling back to CPU. Both models use `bfloat16` precision for memory efficiency. The RMBG model is placed in evaluation mode (`eval()`) to disable training-specific operations.

**Sources**: [src/tool/edit_rgba_image.py:12-17]()

### RMBG Transform Pipeline

The RMBG model requires specific preprocessing defined in `rmbg_transforms` [src/tool/edit_rgba_image.py:18-22]():

```python
rmbg_transforms = transforms.Compose([
    transforms.Resize((1024, 1024)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])
```

This transformation chain resizes images to 1024×1024, converts to tensors, and applies ImageNet normalization statistics.

**Sources**: [src/tool/edit_rgba_image.py:18-22]()

---

## Editing Workflow

### Complete Processing Pipeline

```mermaid
flowchart TD
    Start["User Input:<br/>RGBA image + text prompt"]
    
    BlendBg["blend_with_green_bg()<br/>Composite on RGB(30, 215, 96)"]
    
    EditPipe["QwenImageEditPlusPipeline<br/>Generate edited RGB image"]
    
    Transform["rmbg_transforms<br/>Resize to 1024×1024<br/>Normalize"]
    
    RMBGInfer["rmbg_model(input_images)<br/>Generate segmentation mask"]
    
    Sigmoid["preds[-1].sigmoid().cpu()<br/>Convert to probabilities"]
    
    ResizeMask["pred_pil.resize(edited_image.size)<br/>Match original dimensions"]
    
    ApplyAlpha["edited_image.putalpha(mask)<br/>Apply alpha channel"]
    
    Output["Return: Edited RGBA image + seed"]
    
    Start --> BlendBg
    BlendBg --> EditPipe
    EditPipe --> Transform
    Transform --> RMBGInfer
    RMBGInfer --> Sigmoid
    Sigmoid --> ResizeMask
    ResizeMask --> ApplyAlpha
    EditPipe --> ApplyAlpha
    ApplyAlpha --> Output
```

**Diagram: Two-Stage Editing Process in infer() Function**

The workflow executes in two distinct stages:

1. **Generation Stage**: The input RGBA image is first composited onto a green background, then processed by `QwenImageEditPlusPipeline` to generate an edited RGB image according to the text prompt.

2. **Background Removal Stage**: The edited RGB image is transformed and fed to RMBG-2.0, which generates a binary mask identifying foreground pixels. This mask becomes the alpha channel of the final output.

**Sources**: [src/tool/edit_rgba_image.py:34-81]()

### Green Background Blending

The `blend_with_green_bg()` helper function [src/tool/edit_rgba_image.py:27-31]() prepares transparent images for editing:

```python
def blend_with_green_bg(input_img):
    bg = Image.new("RGB", input_img.size, (30, 215, 96)).convert("RGBA")
    input_rgba = input_img.convert("RGBA")
    blended = Image.alpha_composite(bg, input_rgba).convert("RGB")
    return blended
```

This function:
- Creates a green background (RGB: 30, 215, 96)
- Alpha-composites the input image over the background
- Converts to RGB format (discarding original alpha)

The green background provides context for the edit model, which expects fully opaque RGB inputs.

**Sources**: [src/tool/edit_rgba_image.py:27-31]()

### Inference Parameters

The `infer()` function [src/tool/edit_rgba_image.py:34-81]() accepts the following parameters:

| Parameter | Type | Default | Range | Purpose |
|-----------|------|---------|-------|---------|
| `image` | PIL.Image | Required | RGBA | Input layer to edit |
| `prompt` | str | Required | Text | Edit instruction |
| `seed` | int | 42 | 0 to 2³¹-1 | Random seed for reproducibility |
| `randomize_seed` | bool | False | Boolean | Generate random seed each run |
| `true_guidance_scale` | float | 1.0 | 1.0-10.0 | Classifier-free guidance strength |
| `num_inference_steps` | int | 50 | 1-50 | Diffusion denoising steps |

The function hardcodes `negative_prompt = " "` [src/tool/edit_rgba_image.py:47]() for all generations.

**Sources**: [src/tool/edit_rgba_image.py:34-81]()

### Background Removal Process

After generation, the edited image undergoes background removal [src/tool/edit_rgba_image.py:72-79]():

1. **Preprocessing**: Apply `rmbg_transforms` to normalize and resize to 1024×1024
2. **Inference**: Pass through RMBG model to get segmentation logits
3. **Post-processing**: 
   - Extract final layer with `preds[-1]`
   - Apply sigmoid activation to convert to probabilities
   - Convert to PIL Image
   - Resize mask to match edited image dimensions
4. **Alpha Application**: Use `putalpha()` to set the alpha channel

The mask effectively removes the background, restoring transparency while preserving the edited content.

**Sources**: [src/tool/edit_rgba_image.py:72-79]()

---

## User Interface Components

### Gradio Layout Structure

```mermaid
graph TB
    Blocks["gr.Blocks (Lines 94-159)"]
    
    subgraph "Main Column"
        Logo["gr.HTML<br/>Qwen-Image-Edit logo"]
        Description["gr.Markdown<br/>Interface description"]
        
        subgraph "Row: Image Display"
            InputImg["gr.Image<br/>label='Input Image'<br/>type='pil'<br/>image_mode='RGBA'"]
            ResultImg["gr.Image<br/>label='Result'<br/>type='pil'"]
        end
        
        subgraph "Row: Controls"
            PromptText["gr.Text<br/>placeholder='describe the edit instruction'"]
            EditBtn["gr.Button<br/>'Edit!'<br/>variant='primary'"]
        end
        
        subgraph "Accordion: Advanced Settings"
            SeedSlider["gr.Slider<br/>0 to MAX_SEED"]
            RandomSeed["gr.Checkbox<br/>label='Randomize seed'<br/>value=True"]
            GuidanceSlider["gr.Slider<br/>1.0 to 10.0<br/>value=4.0"]
            StepsSlider["gr.Slider<br/>1 to 50<br/>value=50"]
        end
    end
    
    Blocks --> Logo
    Logo --> Description
    Description --> InputImg
    InputImg --> ResultImg
    ResultImg --> PromptText
    PromptText --> EditBtn
    EditBtn --> SeedSlider
    SeedSlider --> RandomSeed
    RandomSeed --> GuidanceSlider
    GuidanceSlider --> StepsSlider
```

**Diagram: Gradio UI Component Hierarchy**

The interface uses a single-column layout with nested rows and an accordion for advanced parameters.

**Sources**: [src/tool/edit_rgba_image.py:94-159]()

### Input Components

**Image Upload** [src/tool/edit_rgba_image.py:100]():
```python
input_image = gr.Image(label="Input Image", show_label=False, type="pil", image_mode="RGBA")
```
Configured specifically for RGBA images to accept transparent layers from the decomposition system.

**Prompt Field** [src/tool/edit_rgba_image.py:104-109]():
```python
prompt = gr.Text(
    label="Prompt",
    show_label=False,
    placeholder="describe the edit instruction",
    container=False,
)
```
Accepts natural language editing instructions (e.g., "change the person to a boy", "make the text say 'Qwen-Image'").

**Sources**: [src/tool/edit_rgba_image.py:100-110]()

### Control Parameters (Advanced Settings)

Advanced parameters are hidden by default in a collapsed accordion [src/tool/edit_rgba_image.py:112]():

**Seed Controls**:
- `seed`: Slider from 0 to `MAX_SEED` (2³¹-1), default 0
- `randomize_seed`: Checkbox, enabled by default

**Generation Parameters**:
- `true_guidance_scale`: Slider 1.0-10.0, default 4.0, step 0.1
- `num_inference_steps`: Slider 1-50, default 50, step 1

These match the parameters expected by `QwenImageEditPlusPipeline` (see [6.1](#6.1)).

**Sources**: [src/tool/edit_rgba_image.py:112-140]()

### Event Handlers

The interface connects UI components to the inference function via `gr.on()` [src/tool/edit_rgba_image.py:144-156]():

```python
gr.on(
    triggers=[run_button.click, prompt.submit],
    fn=infer,
    inputs=[
        input_image,
        prompt,
        seed,
        randomize_seed,
        true_guidance_scale,
        num_inference_steps,
    ],
    outputs=[result, seed],
)
```

Triggering events:
- Clicking the "Edit!" button
- Pressing Enter in the prompt field

Outputs are displayed in the result image component, and the seed value is updated if randomized.

**Sources**: [src/tool/edit_rgba_image.py:144-156]()

---

## Launch and Usage

### Starting the Interface

Launch the Gradio application:

```bash
python src/tool/edit_rgba_image.py
```

The `demo.launch()` call [src/tool/edit_rgba_image.py:159]() starts a local web server, typically accessible at `http://localhost:7860`.

**Sources**: [src/tool/edit_rgba_image.py:158-159](), [README.md:71-74]()

### Typical Workflow

1. **Decompose Image**: First use the decomposition interface (see [4.2](#4.2)) to generate RGBA layers
2. **Upload Layer**: Load a specific RGBA layer into this editing interface
3. **Specify Edit**: Enter a text prompt describing the desired modification
4. **Adjust Parameters**: Optionally tune guidance scale and inference steps
5. **Generate**: Click "Edit!" to produce the modified layer
6. **Iterate**: Refine the prompt or parameters as needed

The edited layer maintains transparency and can be recombined with other layers in presentation software (PPTX) or image editors.

**Sources**: [README.md:71-74](), [README.md:85-89]()

### CSS Customization

The interface applies custom CSS styling [src/tool/edit_rgba_image.py:86-92]():

```css
#col-container {
    margin: 0 auto;
    max-width: 1024px;
}
#edit_text{margin-top: -62px !important}
```

This centers the layout and constrains maximum width to 1024 pixels for optimal readability.

**Sources**: [src/tool/edit_rgba_image.py:86-92]()

---

## Integration with Decomposition System

```mermaid
sequenceDiagram
    participant User
    participant DecompUI as "Decomposition UI<br/>(app.py)"
    participant EditUI as "Editing UI<br/>(edit_rgba_image.py)"
    participant EditPipe as "QwenImageEditPlusPipeline"
    participant RMBG as "RMBG-2.0"
    
    User->>DecompUI: Upload image, decompose
    DecompUI-->>User: N RGBA layers (PNG files)
    
    User->>EditUI: Upload layer_2.png
    User->>EditUI: Enter prompt "change girl to boy"
    User->>EditUI: Click "Edit!"
    
    EditUI->>EditUI: blend_with_green_bg()
    EditUI->>EditPipe: Generate edited RGB
    EditPipe-->>EditUI: Edited image (opaque)
    
    EditUI->>RMBG: Remove background
    RMBG-->>EditUI: Alpha mask
    
    EditUI->>EditUI: Apply mask to image
    EditUI-->>User: Display edited RGBA layer
    
    User->>User: Download edited_layer_2.png
```

**Diagram: Integration Between Decomposition and Editing Interfaces**

The editing interface operates on layers produced by the decomposition system, forming a sequential workflow where images are first decomposed, then individual layers are refined through text-guided editing.

**Sources**: [README.md:71-89]()

---

# Page: Decomposition System

# Decomposition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the **Decomposition System**, the primary component of Qwen-Image-Layered that transforms a single input image into multiple RGBA layers. The system is built around the `QwenImageLayeredPipeline` class from the diffusers library and can be accessed through both a Python API and a Gradio web interface.

This page covers the architecture, configuration parameters, and output formats of the decomposition system. For details on using the Python API directly, see [Python API (Programmatic Interface)](#4.1). For the web interface implementation, see [Decomposition Web Interface](#4.2). For information on editing the generated layers, see [Layer Editing System](#6).

**Sources:** [README.md:11-63](), [src/app.py:1-214]()

---

## System Architecture Overview

The decomposition system consists of three primary components: the pipeline itself, interface layers, and output handlers. The following diagram illustrates the complete architecture:

```mermaid
graph TB
    subgraph "Interface Layer"
        PythonAPI["Python API<br/>Direct Pipeline Usage"]
        GradioUI["Gradio Web UI<br/>src/app.py"]
    end
    
    subgraph "Core Pipeline"
        Pipeline["QwenImageLayeredPipeline<br/>from_pretrained()"]
        Device["Device Configuration<br/>.to('cuda', torch.bfloat16)"]
        ProgressBar["Progress Bar Config<br/>.set_progress_bar_config()"]
    end
    
    subgraph "Inference Components"
        InputDict["Input Dictionary<br/>{image, generator, layers,<br/>resolution, num_inference_steps}"]
        InferenceMode["torch.inference_mode()<br/>Context Manager"]
        PipelineCall["pipeline(**inputs)<br/>Forward Pass"]
        OutputObj["Output Object<br/>output.images[0]"]
    end
    
    subgraph "Output Handling"
        ImageList["List of PIL Images<br/>RGBA Format"]
        SavePNG["Save as PNG<br/>image.save(f'{i}.png')"]
        ExportPPTX["Export to PPTX<br/>imagelist_to_pptx()"]
    end
    
    PythonAPI --> Pipeline
    GradioUI --> Pipeline
    
    Pipeline --> Device
    Device --> ProgressBar
    
    ProgressBar --> InputDict
    InputDict --> InferenceMode
    InferenceMode --> PipelineCall
    PipelineCall --> OutputObj
    
    OutputObj --> ImageList
    ImageList --> SavePNG
    ImageList --> ExportPPTX
```

**Sources:** [README.md:34-63](), [src/app.py:14-16](), [src/app.py:47-91]()

---

## Pipeline Initialization

The `QwenImageLayeredPipeline` must be initialized with pre-trained weights before use. The initialization process involves three critical steps:

### Model Loading

The pipeline is loaded from HuggingFace using the `from_pretrained()` method:

```python
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
```

This downloads and initializes the model weights from the specified repository.

**Sources:** [README.md:39](), [src/app.py:14]()

### Device and Precision Configuration

After loading, the pipeline is moved to the appropriate compute device with specified precision:

```python
pipeline = pipeline.to("cuda", torch.bfloat16)
```

| Configuration | Value | Purpose |
|--------------|--------|---------|
| Device | `"cuda"` | GPU acceleration for inference |
| Data Type | `torch.bfloat16` | Memory-efficient 16-bit floating point |

The use of `bfloat16` reduces memory consumption while maintaining numerical stability for the inference process.

**Sources:** [README.md:40](), [src/app.py:15]()

### Progress Bar Configuration

The progress bar behavior can be configured to control output verbosity:

```python
pipeline.set_progress_bar_config(disable=None)
```

Setting `disable=None` enables the default progress bar display during inference.

**Sources:** [README.md:41](), [src/app.py:16]()

---

## Inference Process Flow

The inference process transforms an input image into multiple RGBA layers through a sequence of operations:

```mermaid
sequenceDiagram
    participant User
    participant infer as "infer() Function"
    participant ImageProc as "Image Processing"
    participant InputDict as "Input Dictionary"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Output as "Output Handler"
    
    User->>infer: "input_image, seed, parameters"
    
    infer->>infer: "Handle seed randomization"
    Note over infer: "if randomize_seed:<br/>seed = random.randint(0, MAX_SEED)"
    
    infer->>ImageProc: "Convert to PIL.Image"
    Note over ImageProc: "Handle str/Image/ndarray types<br/>.convert('RGB').convert('RGBA')"
    ImageProc-->>infer: "pil_image (RGBA)"
    
    infer->>InputDict: "Build inputs dict"
    Note over InputDict: "{'image': pil_image,<br/>'generator': torch.Generator(),<br/>'layers': layer,<br/>'resolution': 640,<br/>...}"
    
    infer->>Pipeline: "pipeline(**inputs)"
    Note over Pipeline: "torch.inference_mode() context"
    Pipeline-->>infer: "output.images[0]"
    
    infer->>Output: "output_images (list)"
    Output-->>User: "List of RGBA PIL Images"
```

**Sources:** [src/app.py:47-91]()

### Image Type Conversion

The `infer()` function handles multiple input image formats, converting them all to RGBA PIL Images:

| Input Type | Conversion Process |
|-----------|-------------------|
| `str` (file path) | `Image.open(input_image).convert("RGB").convert("RGBA")` |
| `PIL.Image` | `input_image.convert("RGB").convert("RGBA")` |
| `np.ndarray` | `Image.fromarray(input_image).convert("RGB").convert("RGBA")` |

The double conversion (`.convert("RGB").convert("RGBA")`) ensures consistent 4-channel output regardless of input format.

**Sources:** [src/app.py:64-71]()

### Input Dictionary Construction

The inference parameters are assembled into a dictionary that maps to the pipeline's expected inputs:

```mermaid
graph LR
    subgraph "Required Inputs"
        Image["image<br/>(PIL.Image RGBA)"]
        Generator["generator<br/>(torch.Generator)"]
    end
    
    subgraph "Configuration Inputs"
        Layers["layers: int<br/>(2-10)"]
        Resolution["resolution: int<br/>(640 or 1024)"]
        Steps["num_inference_steps: int<br/>(default: 50)"]
        Scale["true_cfg_scale: float<br/>(default: 4.0)"]
    end
    
    subgraph "Optional Inputs"
        Prompt["prompt: str<br/>(optional)"]
        NegPrompt["negative_prompt: str<br/>(default: ' ')"]
        CFGNorm["cfg_normalize: bool<br/>(default: True)"]
        UseEN["use_en_prompt: bool<br/>(default: True)"]
    end
    
    subgraph "Output Control"
        NumImages["num_images_per_prompt: int<br/>(always 1)"]
    end
    
    Image --> InputDict["inputs dictionary"]
    Generator --> InputDict
    Layers --> InputDict
    Resolution --> InputDict
    Steps --> InputDict
    Scale --> InputDict
    Prompt --> InputDict
    NegPrompt --> InputDict
    CFGNorm --> InputDict
    UseEN --> InputDict
    NumImages --> InputDict
```

**Sources:** [src/app.py:73-85](), [README.md:44-55]()

### Seed Management

The system supports both fixed and randomized seeds for reproducibility control:

```python
if randomize_seed:
    seed = random.randint(0, MAX_SEED)

generator = torch.Generator(device='cuda').manual_seed(seed)
```

Where `MAX_SEED = np.iinfo(np.int32).max` defines the maximum allowed seed value.

**Sources:** [src/app.py:12](), [src/app.py:58-59](), [src/app.py:75]()

---

## Core Parameters Reference

### Layer Configuration

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `layers` | `int` | 2-10 | 4 | Number of RGBA layers to decompose the image into |
| `resolution` | `int` | 640, 1024 | 640 | Resolution bucket for processing (640 recommended) |

The `layers` parameter enables **variable-layer decomposition**, allowing the same image to be decomposed into different numbers of semantic layers based on user needs.

**Sources:** [README.md:51-52](), [src/app.py:81-82](), [src/app.py:160-166]()

### Inference Quality Parameters

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `num_inference_steps` | `int` | 1-50 | 50 | Number of denoising steps in the diffusion process |
| `true_cfg_scale` | `float` | 1.0-10.0 | 4.0 | Guidance scale controlling adherence to prompts |
| `cfg_normalize` | `bool` | True/False | True | Whether to enable CFG normalization during inference |

Higher `num_inference_steps` values generally produce higher quality decompositions at the cost of increased computation time.

**Sources:** [README.md:49](), [README.md:47](), [README.md:53](), [src/app.py:76-83]()

### Prompt Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str` or `None` | `None` | Optional text prompt to guide decomposition |
| `negative_prompt` | `str` | `" "` | Text describing what to avoid in decomposition |
| `use_en_prompt` | `bool` | `True` | Automatic caption language (True=English, False=Chinese) |

When `prompt` is not provided, the system can automatically generate captions in the language specified by `use_en_prompt`.

**Sources:** [README.md:54](), [src/app.py:78](), [src/app.py:84](), [src/app.py:130-141]()

---

## Output Structure and Processing

### Output Object Structure

The pipeline returns an output object with the following structure:

```python
output = pipeline(**inputs)
output_images = output.images[0]  # List of PIL.Image objects in RGBA format
```

The `output.images[0]` attribute contains a list where each element is a PIL Image representing one decomposed layer.

**Sources:** [src/app.py:87-89](), [README.md:58-59]()

### Layer Ordering

Layers are returned in **front-to-back** order, where:
- Layer 0 is the frontmost layer
- Layer N-1 is the backmost layer

This ordering is consistent with typical image compositing workflows.

### Saving Individual Layers

Individual layers can be saved as PNG files to preserve the alpha channel:

```python
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

PNG format is used because it supports transparency (alpha channel), which is essential for layer-based editing.

**Sources:** [README.md:61-62]()

---

## PowerPoint Export System

The decomposition system includes a specialized export function that converts the layer list into an editable PowerPoint presentation:

```mermaid
graph TB
    LayerList["List of RGBA Images"]
    GetSize["Get Image Dimensions<br/>img.size"]
    CreatePres["Create Presentation<br/>Presentation()"]
    SetDims["Set Slide Dimensions<br/>prs.slide_width/height"]
    CreateSlide["Add Slide<br/>prs.slides.add_slide()"]
    
    subgraph "Layer Processing Loop"
        AddPicture["Add Picture to Slide<br/>slide.shapes.add_picture()"]
        Position["Position: left=0, top=0"]
    end
    
    SavePPTX["Save to Temp File<br/>prs.save(tmp.name)"]
    Return["Return PPTX Path"]
    
    LayerList --> GetSize
    GetSize --> CreatePres
    CreatePres --> SetDims
    SetDims --> CreateSlide
    CreateSlide --> AddPicture
    AddPicture --> Position
    Position --> AddPicture
    AddPicture --> SavePPTX
    SavePPTX --> Return
```

**Sources:** [src/app.py:18-45]()

### imagelist_to_pptx Function

The `imagelist_to_pptx()` function implements the PowerPoint export logic:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Read first image dimensions | Determine slide size |
| 2 | Convert pixels to EMU units | PowerPoint uses EMU (914,400 per inch) |
| 3 | Create presentation with custom dimensions | Match image aspect ratio |
| 4 | Add single slide with blank layout | Layout index 6 is blank |
| 5 | Add all layers as overlapping pictures | Each layer at position (0, 0) |
| 6 | Save to temporary file | Returns file path for download |

The conversion formula: `emu = (px / dpi) * 914400` where default `dpi=96`.

**Sources:** [src/app.py:18-39]()

### Export Workflow in Web UI

The Gradio interface provides a one-click export button:

```python
export_btn.click(
    fn=export_gallery,
    inputs=gallery,
    outputs=export_file
)
```

The `export_gallery()` function extracts image paths from the gallery component and passes them to `imagelist_to_pptx()`.

**Sources:** [src/app.py:41-45](), [src/app.py:178-182]()

---

## Web Interface Integration

The `src/app.py` file provides a Gradio-based web interface that wraps the decomposition pipeline:

### Interface Components

| Component | Type | Purpose |
|-----------|------|---------|
| `input_image` | `gr.Image` | Upload RGBA images for decomposition |
| `seed` | `gr.Slider` | Control random seed (0 to MAX_SEED) |
| `randomize_seed` | `gr.Checkbox` | Enable automatic seed randomization |
| `prompt` | `gr.Textbox` | Optional guidance prompt |
| `neg_prompt` | `gr.Textbox` | Negative prompt specification |
| `true_guidance_scale` | `gr.Slider` | CFG scale (1.0-10.0) |
| `num_inference_steps` | `gr.Slider` | Inference steps (1-50) |
| `layer` | `gr.Slider` | Number of layers (2-10) |
| `cfg_norm` | `gr.Checkbox` | Enable CFG normalization |
| `use_en_prompt` | `gr.Checkbox` | Caption language selection |
| `gallery` | `gr.Gallery` | Display decomposed layers |
| `export_btn` | `gr.Button` | Trigger PPTX export |

**Sources:** [src/app.py:112-182]()

### Example Images

The interface includes 13 pre-loaded test images for demonstration:

```python
examples = [
    "assets/test_images/1.png",
    "assets/test_images/2.png",
    # ... through 13.png
]
```

These examples are displayed with a `gr.Examples` component that allows users to quickly test the system.

**Sources:** [src/app.py:94-108](), [src/app.py:184-191]()

---

## Summary

The Decomposition System centers on the `QwenImageLayeredPipeline` class, which provides the core functionality for transforming images into editable RGBA layers. The system supports:

- **Variable decomposition**: 2-10 layers per image
- **Flexible interfaces**: Python API and Gradio web UI
- **Reproducible results**: Seed-based generation control
- **Multiple output formats**: PNG files and PowerPoint presentations
- **Optional guidance**: Text prompts for controlled decomposition

The pipeline follows a standard initialization → configuration → inference → output pattern, with comprehensive parameter control for quality and behavior tuning.

For detailed information on pipeline architecture internals, see [QwenImageLayeredPipeline Architecture](#5.1). For parameter specifications, see [Input Parameters Reference](#5.2). For output handling details, see [Output Formats and Export](#5.3).

**Sources:** [README.md:11-63](), [src/app.py:1-214]()

---

# Page: QwenImageLayeredPipeline Architecture

# QwenImageLayeredPipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



## Purpose and Scope

This document explains the internal architecture of the `QwenImageLayeredPipeline` class, which is the core component responsible for decomposing images into multiple RGBA layers. It covers the pipeline's initialization process, device configuration, runtime setup, and the inference execution flow.

For information about input parameters and their effects, see [Input Parameters Reference](#5.2). For details on output formats and exporting capabilities, see [Output Formats and Export](#5.3). For programmatic usage examples, see [Python API](#4.1). For model loading and configuration details, see [Model Initialization and Configuration](#7.2).

## Pipeline Overview

The `QwenImageLayeredPipeline` is a diffusion-based pipeline that extends the HuggingFace `diffusers` library. It processes input images through a multi-stage inference process to generate decomposed RGBA layers.

### System Architecture

```mermaid
graph TB
    subgraph External["External Dependencies"]
        HF["HuggingFace Hub<br/>Qwen/Qwen-Image-Layered"]
        Diffusers["diffusers library"]
        Transformers["transformers ≥4.51.3<br/>Qwen2.5-VL support"]
    end
    
    subgraph Initialization["Pipeline Initialization"]
        FromPretrained["QwenImageLayeredPipeline.from_pretrained()"]
        LoadWeights["Load model weights<br/>from pretrained"]
        DeviceTransfer["Transfer to device<br/>.to(device, dtype)"]
        ProgressConfig["Configure progress bar<br/>.set_progress_bar_config()"]
    end
    
    subgraph Runtime["Runtime Inference"]
        InputPrep["Input preparation<br/>RGBA conversion"]
        CallPipeline["__call__() method<br/>with parameters"]
        InferenceLoop["Denoising inference loop<br/>num_inference_steps"]
        OutputGen["Generate N RGBA layers<br/>output.images[0]"]
    end
    
    HF --> FromPretrained
    Diffusers --> FromPretrained
    Transformers --> FromPretrained
    
    FromPretrained --> LoadWeights
    LoadWeights --> DeviceTransfer
    DeviceTransfer --> ProgressConfig
    
    ProgressConfig --> InputPrep
    InputPrep --> CallPipeline
    CallPipeline --> InferenceLoop
    InferenceLoop --> OutputGen
    
    style FromPretrained fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CallPipeline fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:34-63](), [src/app.py:14-16]()

## Pipeline Initialization

### Model Loading Process

The `QwenImageLayeredPipeline` uses the standard HuggingFace `from_pretrained()` method to load model weights and configuration from a pretrained checkpoint.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "QwenImageLayeredPipeline"
    participant HFHub as "HuggingFace Hub"
    participant Device as "CUDA/CPU Device"
    
    User->>Pipeline: from_pretrained("Qwen/Qwen-Image-Layered")
    Pipeline->>HFHub: Download model weights
    HFHub-->>Pipeline: Return checkpoint files
    Pipeline->>Pipeline: Initialize model components
    Pipeline-->>User: Return pipeline instance
    
    User->>Pipeline: .to("cuda", torch.bfloat16)
    Pipeline->>Device: Transfer all model components
    Device-->>Pipeline: Confirm transfer
    Pipeline-->>User: Return configured pipeline
    
    User->>Pipeline: .set_progress_bar_config(disable=None)
    Pipeline->>Pipeline: Configure tqdm settings
    Pipeline-->>User: Ready for inference
```

**Sources:** [README.md:39-41](), [src/app.py:14-16]()

### Initialization Code Pattern

The standard initialization pattern consists of three steps:

| Step | Method | Purpose |
|------|--------|---------|
| 1. Load | `from_pretrained()` | Download and load model weights from HuggingFace/ModelScope |
| 2. Configure Device | `.to(device, dtype)` | Transfer model to GPU/CPU and set precision (bfloat16) |
| 3. Configure Progress | `.set_progress_bar_config()` | Set up progress bar display during inference |

**Initialization Example:**

```python
# Step 1: Load pretrained weights
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")

# Step 2: Configure device and dtype
pipeline = pipeline.to("cuda", torch.bfloat16)

# Step 3: Configure progress bar
pipeline.set_progress_bar_config(disable=None)
```

**Sources:** [README.md:39-41](), [src/app.py:14-16]()

### Device and Dtype Configuration

The pipeline supports flexible device placement and precision settings:

| Configuration | Method | Options |
|---------------|--------|---------|
| Device | `.to(device)` | `"cuda"`, `"cpu"`, `torch.device("cuda:0")` |
| Dtype | `.to(dtype)` | `torch.bfloat16`, `torch.float32`, `torch.float16` |
| Combined | `.to(device, dtype)` | Both simultaneously |

The recommended configuration is `"cuda"` with `torch.bfloat16` for optimal performance and memory efficiency on modern GPUs.

**Sources:** [README.md:40](), [src/app.py:15]()

## Runtime Configuration

### Progress Bar Configuration

The `set_progress_bar_config()` method configures the `tqdm` progress bar behavior during inference:

- `disable=None`: Shows progress bar (default)
- `disable=True`: Hides progress bar
- Additional `tqdm` parameters can be passed as keyword arguments

**Sources:** [README.md:41](), [src/app.py:16]()

## Inference Architecture

### Pipeline Invocation Flow

```mermaid
graph TB
    subgraph Input["Input Preparation"]
        ImageInput["image: PIL.Image (RGBA)"]
        Generator["generator: torch.Generator<br/>with manual_seed"]
        Params["Configuration parameters<br/>layers, resolution, steps, etc."]
    end
    
    subgraph Pipeline["QwenImageLayeredPipeline.__call__()"]
        InputDict["inputs dictionary<br/>with all parameters"]
        InferenceMode["torch.inference_mode()<br/>context manager"]
        CoreInference["Pipeline execution<br/>denoising process"]
    end
    
    subgraph Output["Output Structure"]
        OutputObj["output object"]
        ImagesList["output.images[0]<br/>List of PIL.Image"]
        RGBALayers["N RGBA layer images<br/>each with transparency"]
    end
    
    ImageInput --> InputDict
    Generator --> InputDict
    Params --> InputDict
    
    InputDict --> InferenceMode
    InferenceMode --> CoreInference
    
    CoreInference --> OutputObj
    OutputObj --> ImagesList
    ImagesList --> RGBALayers
    
    style CoreInference fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:44-59](), [src/app.py:73-91]()

### Inference Mode Context

All pipeline calls should be wrapped in `torch.inference_mode()` to:
- Disable gradient computation
- Reduce memory consumption
- Improve inference speed

**Pattern:**
```python
with torch.inference_mode():
    output = pipeline(**inputs)
    output_images = output.images[0]
```

**Sources:** [README.md:57-59](), [src/app.py:87-89]()

### Input Dictionary Structure

The pipeline accepts a dictionary of parameters passed as keyword arguments:

| Parameter Category | Keys | Purpose |
|-------------------|------|---------|
| Input Image | `image` | Source RGBA PIL Image |
| Randomness | `generator` | Torch Generator with seed |
| Guidance | `true_cfg_scale`, `negative_prompt` | Control generation strength |
| Inference Control | `num_inference_steps`, `num_images_per_prompt` | Denoising iterations |
| Decomposition | `layers` | Number of output layers (2-10) |
| Resolution | `resolution` | Processing resolution bucket |
| Flags | `cfg_normalize`, `use_en_prompt` | Additional controls |
| Optional | `prompt` | Custom guidance text |

**Complete Input Structure:**
```python
inputs = {
    "image": pil_image,                    # RGBA PIL.Image
    "generator": torch.Generator(device='cuda').manual_seed(seed),
    "true_cfg_scale": 4.0,                 # Guidance strength
    "prompt": None,                        # Optional prompt
    "negative_prompt": " ",                # Negative guidance
    "num_inference_steps": 50,             # Denoising steps
    "num_images_per_prompt": 1,            # Always 1 for this pipeline
    "layers": 4,                           # 2-10 layers
    "resolution": 640,                     # 640 or 1024
    "cfg_normalize": True,                 # CFG normalization flag
    "use_en_prompt": True,                 # Auto-caption language
}
```

**Sources:** [README.md:44-55](), [src/app.py:73-85]()

## Internal Processing Flow

### End-to-End Inference Process

```mermaid
flowchart TB
    Start([Pipeline Invocation])
    
    subgraph InputPhase["Input Processing Phase"]
        ValidateInput["Validate input image<br/>type and format"]
        ConvertRGBA["Convert to RGBA<br/>if needed"]
        PrepareGen["Prepare generator<br/>with seed"]
    end
    
    subgraph ConfigPhase["Configuration Phase"]
        ParseParams["Parse all parameters<br/>from inputs dict"]
        SetLayers["Set target layer count<br/>layers: 2-10"]
        SetResolution["Set resolution bucket<br/>640 or 1024"]
        SetSteps["Set inference steps<br/>num_inference_steps"]
    end
    
    subgraph InferencePhase["Denoising Inference Phase"]
        InitNoise["Initialize noise latents"]
        DenoiseLoop["Denoising loop<br/>num_inference_steps iterations"]
        ApplyCFG["Apply classifier-free guidance<br/>true_cfg_scale"]
        GenerateLayers["Generate N RGBA layers<br/>with transparency"]
    end
    
    subgraph OutputPhase["Output Phase"]
        CollectLayers["Collect all layers<br/>as list"]
        WrapOutput["Wrap in output object<br/>output.images[0]"]
        ReturnLayers["Return list of PIL Images"]
    end
    
    Start --> ValidateInput
    ValidateInput --> ConvertRGBA
    ConvertRGBA --> PrepareGen
    
    PrepareGen --> ParseParams
    ParseParams --> SetLayers
    SetLayers --> SetResolution
    SetResolution --> SetSteps
    
    SetSteps --> InitNoise
    InitNoise --> DenoiseLoop
    DenoiseLoop --> ApplyCFG
    ApplyCFG --> GenerateLayers
    
    GenerateLayers --> CollectLayers
    CollectLayers --> WrapOutput
    WrapOutput --> ReturnLayers
    
    ReturnLayers --> End([Return to Caller])
    
    style DenoiseLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GenerateLayers fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:44-62](), [src/app.py:47-91]()

### Image Type Handling

The pipeline's input preparation handles multiple image formats:

| Input Type | Conversion Path | Code Location |
|-----------|----------------|---------------|
| File path (str) | Load → RGB → RGBA | [src/app.py:64-65]() |
| PIL.Image | RGB → RGBA | [src/app.py:66-67]() |
| NumPy array | Array → PIL → RGB → RGBA | [src/app.py:68-69]() |
| Unsupported | Raise ValueError | [src/app.py:70-71]() |

The final format is always a PIL Image in RGBA mode before passing to the pipeline.

**Sources:** [src/app.py:61-71]()

### Output Structure

The pipeline returns an output object with the following structure:

```mermaid
graph LR
    Output["Pipeline output object"]
    Images["output.images"]
    FirstBatch["output.images[0]"]
    Layer0["Layer 0: PIL.Image (RGBA)"]
    Layer1["Layer 1: PIL.Image (RGBA)"]
    LayerN["Layer N-1: PIL.Image (RGBA)"]
    
    Output --> Images
    Images --> FirstBatch
    FirstBatch --> Layer0
    FirstBatch --> Layer1
    FirstBatch --> LayerN
    
    style FirstBatch fill:#f9f9f9,stroke:#333,stroke-width:2px
```

- `output.images` is a list of batches
- `output.images[0]` is the first (and only) batch, containing N layers
- Each layer is a PIL Image in RGBA format with transparency
- The number of layers N is determined by the `layers` parameter (2-10)

**Sources:** [README.md:58-62](), [src/app.py:87-91]()

## Integration with Application Layer

### Usage in Web Interface

The web application [src/app.py]() demonstrates the complete initialization and usage pattern:

```mermaid
graph TB
    subgraph AppStartup["Application Startup"]
        LoadPipeline["Load pipeline at module level<br/>QwenImageLayeredPipeline.from_pretrained()"]
        ConfigDevice["Configure for CUDA + bfloat16<br/>pipeline.to('cuda', torch.bfloat16)"]
        ConfigProgress["Set progress bar<br/>set_progress_bar_config(disable=None)"]
    end
    
    subgraph RequestHandling["Request Handling"]
        UserInput["User submits image + parameters<br/>via Gradio interface"]
        InferFunc["infer() function called<br/>with all parameters"]
        PrepareInputs["Prepare inputs dictionary<br/>convert image, set generator"]
        CallPipeline["Call pipeline(**inputs)<br/>within inference_mode()"]
        ReturnGallery["Return list of RGBA layers<br/>to Gradio gallery"]
    end
    
    LoadPipeline --> ConfigDevice
    ConfigDevice --> ConfigProgress
    
    ConfigProgress -.-> UserInput
    UserInput --> InferFunc
    InferFunc --> PrepareInputs
    PrepareInputs --> CallPipeline
    CallPipeline --> ReturnGallery
    
    style LoadPipeline fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CallPipeline fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/app.py:14-16](), [src/app.py:47-91]()

### Global Pipeline Instance

The web application maintains a single global pipeline instance that is initialized once at startup:

- **Initialization:** Lines [src/app.py:14-16]() load and configure the pipeline
- **Reuse:** The same instance is called for each inference request in the `infer()` function
- **Thread Safety:** Gradio handles request serialization automatically

This pattern avoids repeated model loading and reduces memory overhead.

**Sources:** [src/app.py:14-16](), [src/app.py:88]()

## Performance Considerations

### Memory Management

| Configuration | Memory Impact | Performance Impact |
|--------------|---------------|-------------------|
| `torch.bfloat16` | ~50% reduction vs float32 | Minimal quality loss |
| CUDA device | GPU VRAM usage | Significant speedup vs CPU |
| `torch.inference_mode()` | Reduced memory | Faster inference |
| Resolution: 640 | Lower VRAM usage | Recommended default |
| Resolution: 1024 | Higher VRAM usage | Alternative bucket |

### Recommended Settings

For optimal performance on modern GPUs:
- Device: `"cuda"`
- Dtype: `torch.bfloat16`
- Resolution: `640` (recommended for this version)
- Inference steps: `50` (default)
- CFG normalize: `True`

**Sources:** [README.md:40](), [README.md:52-53](), [src/app.py:15]()

## Summary

The `QwenImageLayeredPipeline` follows a standard diffusion pipeline architecture:

1. **Initialization**: Load weights via `from_pretrained()`, configure device/dtype
2. **Configuration**: Set progress bar and prepare for inference
3. **Invocation**: Call pipeline with input dictionary within `inference_mode()`
4. **Processing**: Execute denoising loop with CFG guidance
5. **Output**: Return list of N RGBA layers as PIL Images

The pipeline integrates seamlessly with the HuggingFace `diffusers` ecosystem while providing specialized functionality for multi-layer RGBA decomposition.

**Sources:** [README.md:34-63](), [src/app.py:14-91]()

---

# Page: Input Parameters Reference

# Input Parameters Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all input parameters accepted by the `QwenImageLayeredPipeline`. These parameters control the decomposition process, including the number of layers, image quality, guidance behavior, and language settings. 

For information about the pipeline architecture and initialization, see [QwenImageLayeredPipeline Architecture](#5.1). For output formats and saving results, see [Output Formats and Export](#5.3). For programmatic usage examples, see [Python API](#4.1).

**Sources:** [README.md:34-63](), [src/app.py:47-91]()

---

## Parameter Flow Architecture

The following diagram illustrates how parameters flow through the `QwenImageLayeredPipeline` and the two main interfaces that accept them:

```mermaid
graph TB
    subgraph UserInput["User Input Sources"]
        DirectAPI["Python API Call<br/>pipeline(**inputs)"]
        WebUI["Gradio Web Interface<br/>src/app.py"]
    end
    
    subgraph ParamCategories["Parameter Categories"]
        RequiredParams["Required Parameters<br/>• image (PIL.Image)"]
        GenControl["Generation Control<br/>• generator<br/>• num_inference_steps<br/>• true_cfg_scale<br/>• cfg_normalize"]
        DecompParams["Decomposition Config<br/>• layers<br/>• resolution"]
        PromptParams["Prompt Settings<br/>• prompt<br/>• negative_prompt<br/>• use_en_prompt"]
        OutputParams["Output Control<br/>• num_images_per_prompt"]
    end
    
    subgraph Pipeline["QwenImageLayeredPipeline"]
        CallMethod["__call__() method<br/>accepts all parameters"]
        Inference["Inference Process<br/>generates N layers"]
    end
    
    DirectAPI --> RequiredParams
    DirectAPI --> GenControl
    DirectAPI --> DecompParams
    DirectAPI --> PromptParams
    DirectAPI --> OutputParams
    
    WebUI --> RequiredParams
    WebUI --> GenControl
    WebUI --> DecompParams
    WebUI --> PromptParams
    WebUI --> OutputParams
    
    RequiredParams --> CallMethod
    GenControl --> CallMethod
    DecompParams --> CallMethod
    PromptParams --> CallMethod
    OutputParams --> CallMethod
    
    CallMethod --> Inference
    Inference --> OutputLayers["List of PIL.Image objects<br/>N RGBA layers"]
```

**Sources:** [README.md:44-55](), [src/app.py:73-85]()

---

## Complete Parameter Reference Table

The following table lists all parameters accepted by `QwenImageLayeredPipeline.__call__()`:

| Parameter | Type | Default | Valid Range | Description |
|-----------|------|---------|-------------|-------------|
| `image` | `PIL.Image.Image` | **Required** | RGBA format | Input image to decompose into layers |
| `generator` | `torch.Generator` | `None` | Any valid generator | PyTorch Generator for reproducible random sampling |
| `true_cfg_scale` | `float` | `4.0` | `1.0` - `10.0` | Classifier-free guidance scale for generation quality |
| `prompt` | `str` | `None` | Any text | Optional text prompt to guide decomposition |
| `negative_prompt` | `str` | `" "` | Any text | Negative prompt to avoid certain features |
| `num_inference_steps` | `int` | `50` | `1` - `50` | Number of denoising steps in diffusion process |
| `num_images_per_prompt` | `int` | `1` | `≥ 1` | Number of output sets to generate (typically 1) |
| `layers` | `int` | `4` | `2` - `10` | Number of RGBA layers to decompose the image into |
| `resolution` | `int` | `640` | `640` or `1024` | Resolution bucket for processing (640 recommended) |
| `cfg_normalize` | `bool` | `True` | `True`/`False` | Whether to enable CFG normalization |
| `use_en_prompt` | `bool` | `True` | `True`/`False` | Language for automatic caption: True=English, False=Chinese |

**Sources:** [README.md:44-55](), [src/app.py:73-85](), [src/app.py:119-170]()

---

## Required Parameters

### `image` Parameter

```mermaid
graph LR
    subgraph InputFormats["Supported Input Formats"]
        FilePath["File Path String"]
        PILImage["PIL.Image.Image object"]
        NumpyArray["numpy.ndarray"]
    end
    
    subgraph Conversion["Conversion in infer()"]
        LoadPIL["Image.open().convert('RGBA')"]
        ConvertPIL["input.convert('RGBA')"]
        FromArray["Image.fromarray().convert('RGBA')"]
    end
    
    subgraph PipelineInput["Pipeline Input"]
        RGBAImage["RGBA PIL.Image<br/>4 channels"]
    end
    
    FilePath --> LoadPIL
    PILImage --> ConvertPIL
    NumpyArray --> FromArray
    
    LoadPIL --> RGBAImage
    ConvertPIL --> RGBAImage
    FromArray --> RGBAImage
    
    RGBAImage --> PipelineCall["pipeline(image=rgba_img, ...)"]
```

**Format:** Must be a PIL Image in RGBA format (4 channels: Red, Green, Blue, Alpha).

**Conversion:** The web interface automatically converts inputs to RGBA:
- String paths: loaded via `Image.open()` then converted
- PIL Images: converted to RGB then RGBA
- NumPy arrays: converted to PIL then to RGBA

**Example:**
```python
from PIL import Image

# Load and convert to RGBA
image = Image.open("input.png").convert("RGBA")

# Pass to pipeline
output = pipeline(image=image, ...)
```

**Sources:** [src/app.py:64-71](), [README.md:43]()

---

## Generation Control Parameters

### `generator` and Seed Management

```mermaid
graph TB
    subgraph SeedInput["Seed Input Options"]
        ManualSeed["Manual Seed Value<br/>0 to 2,147,483,647"]
        RandomSeed["Randomize Seed<br/>random.randint(0, MAX_SEED)"]
    end
    
    subgraph GeneratorCreation["Generator Creation"]
        CreateGen["torch.Generator(device='cuda')"]
        SetSeed[".manual_seed(seed)"]
    end
    
    subgraph PipelineUse["Pipeline Usage"]
        PassGen["generator parameter"]
        Reproducible["Reproducible Results<br/>Same seed = Same output"]
    end
    
    ManualSeed --> CreateGen
    RandomSeed --> CreateGen
    CreateGen --> SetSeed
    SetSeed --> PassGen
    PassGen --> Reproducible
```

**Type:** `torch.Generator` object

**Purpose:** Controls randomness in the diffusion process for reproducible results.

**Creation:**
```python
import torch

# For reproducible results
generator = torch.Generator(device='cuda').manual_seed(777)

# Or use randomized seed
import random
seed = random.randint(0, 2**31 - 1)
generator = torch.Generator(device='cuda').manual_seed(seed)
```

**Note:** The seed must be set on a Generator object, not passed directly. The web interface converts a seed integer to a Generator automatically.

**Sources:** [README.md:46](), [src/app.py:58-59, 75](), [src/app.py:12]()

### `num_inference_steps` Parameter

**Type:** `int`

**Default:** `50`

**Valid Range:** `1` to `50`

**Purpose:** Controls the number of denoising steps in the diffusion process. More steps generally produce higher quality results but take longer to compute.

**Trade-offs:**
- **Fewer steps (1-20):** Faster inference, lower quality, may have artifacts
- **Moderate steps (30-40):** Balanced quality and speed
- **More steps (40-50):** Highest quality, slower inference

**Sources:** [README.md:49](), [src/app.py:79](), [src/app.py:152-158]()

### `true_cfg_scale` Parameter

**Type:** `float`

**Default:** `4.0`

**Valid Range:** `1.0` to `10.0`

**Purpose:** Classifier-Free Guidance (CFG) scale that controls how strongly the model follows prompts and maintains image structure.

**Effect:**
- **Lower values (1.0-3.0):** More creative/diverse outputs, may deviate from structure
- **Moderate values (3.0-5.0):** Balanced between structure preservation and quality
- **Higher values (5.0-10.0):** Stronger adherence to structure, may reduce diversity

**Sources:** [README.md:48](), [src/app.py:76](), [src/app.py:144-150]()

### `cfg_normalize` Parameter

**Type:** `bool`

**Default:** `True`

**Purpose:** Enables CFG normalization during the diffusion process. This helps stabilize the guidance and improve output quality.

**Recommendation:** Keep enabled (`True`) for best results. Disabling may cause artifacts or unstable generation.

**Sources:** [README.md:53](), [src/app.py:83](), [src/app.py:169]()

---

## Decomposition Parameters

### `layers` Parameter

```mermaid
graph TB
    subgraph LayerRange["Layer Count Options"]
        Min["Minimum: 2 layers"]
        Default["Default: 4 layers"]
        Max["Maximum: 10 layers"]
    end
    
    subgraph OutputStructure["Output Structure"]
        FewLayers["Few Layers (2-3)<br/>Coarse separation<br/>Background + foreground"]
        ModLayers["Moderate Layers (4-6)<br/>Balanced decomposition<br/>Multiple objects separated"]
        ManyLayers["Many Layers (7-10)<br/>Fine-grained separation<br/>Individual components isolated"]
    end
    
    subgraph Flexibility["Variable Decomposition"]
        SameImage["Same Input Image"]
        DiffLayerCount["Different layer parameter"]
        DiffResults["Different decompositions<br/>See README showcase"]
    end
    
    Min --> FewLayers
    Default --> ModLayers
    Max --> ManyLayers
    
    SameImage --> DiffLayerCount
    DiffLayerCount --> DiffResults
```

**Type:** `int`

**Default:** `4`

**Valid Range:** `2` to `10`

**Purpose:** Specifies the number of RGBA layers to decompose the image into. This is a key parameter that determines the granularity of decomposition.

**Guidelines:**
- **2-3 layers:** Suitable for simple images with clear foreground/background separation
- **4-6 layers:** General-purpose range for most images with multiple objects
- **7-10 layers:** For complex scenes requiring fine-grained component isolation

**Variable Decomposition:** The same image can be decomposed into different layer counts, providing flexibility based on editing needs.

**Sources:** [README.md:51](), [src/app.py:81](), [src/app.py:160-166](), [README.md:101-103]()

### `resolution` Parameter

**Type:** `int`

**Default:** `640`

**Valid Values:** `640` or `1024`

**Purpose:** Determines the resolution bucket for internal processing. This affects the processing dimensions and computational requirements.

**Recommendation:** Use `640` for this version of the model, as noted in the code comments.

**Note:** This parameter controls the internal processing resolution, not the output resolution. The output layers maintain the aspect ratio and relative scale of the input image.

**Sources:** [README.md:52](), [src/app.py:82]()

---

## Prompt Parameters

### `prompt` Parameter

**Type:** `str` or `None`

**Default:** `None` (optional)

**Purpose:** Optional text prompt to guide the decomposition process. When provided, it helps the model understand the desired layer separation.

**Usage:**
```python
# Without prompt - automatic decomposition
output = pipeline(image=img, prompt=None, ...)

# With prompt - guided decomposition
output = pipeline(
    image=img, 
    prompt="Separate the person, background, and text elements",
    ...
)
```

**Behavior:** When `prompt` is `None`, the model uses automatic captioning in the language specified by `use_en_prompt`.

**Sources:** [README.md:50](), [src/app.py:77](), [src/app.py:130-135]()

### `negative_prompt` Parameter

**Type:** `str`

**Default:** `" "` (single space)

**Purpose:** Specifies features or characteristics to avoid in the decomposition. This is a standard diffusion model parameter.

**Usage:**
```python
# Avoid certain artifacts
output = pipeline(
    image=img,
    negative_prompt="blurry, distorted, low quality",
    ...
)
```

**Sources:** [README.md:48](), [src/app.py:78](), [src/app.py:136-141]()

### `use_en_prompt` Parameter

```mermaid
graph LR
    subgraph UserProvision["User Prompt Provision"]
        WithPrompt["prompt provided<br/>Use as-is"]
        NoPrompt["prompt = None<br/>Auto-generate caption"]
    end
    
    subgraph AutoCaption["Automatic Captioning"]
        ENFlag["use_en_prompt = True"]
        ZHFlag["use_en_prompt = False"]
        ENCaption["English caption"]
        ZHCaption["Chinese caption"]
    end
    
    WithPrompt --> PipelineProc["Pipeline Processing"]
    
    NoPrompt --> ENFlag
    NoPrompt --> ZHFlag
    
    ENFlag --> ENCaption
    ZHFlag --> ZHCaption
    
    ENCaption --> PipelineProc
    ZHCaption --> PipelineProc
```

**Type:** `bool`

**Default:** `True`

**Purpose:** Controls the language for automatic caption generation when no prompt is provided.

**Values:**
- `True`: Generate English captions automatically
- `False`: Generate Chinese (ZH) captions automatically

**Note:** This parameter only affects behavior when `prompt` is `None`. If a prompt is explicitly provided, this setting is ignored.

**Sources:** [README.md:54](), [src/app.py:84](), [src/app.py:170]()

---

## Output Parameters

### `num_images_per_prompt` Parameter

**Type:** `int`

**Default:** `1`

**Purpose:** Specifies how many independent decomposition results to generate for the same input and parameters.

**Typical Usage:** Set to `1` for standard operation. Can be increased to generate multiple variations with different random sampling.

**Output Structure:** When set to `n`, the output contains `n` lists, each containing `layers` RGBA images.

**Sources:** [README.md:50](), [src/app.py:80]()

---

## Parameter Validation and Constraints

```mermaid
graph TB
    subgraph Validation["Parameter Validation Rules"]
        ImageCheck["image must be PIL.Image<br/>Converted to RGBA"]
        LayerRange["layers: 2 ≤ value ≤ 10"]
        StepRange["num_inference_steps: 1 ≤ value ≤ 50"]
        CFGRange["true_cfg_scale: 1.0 ≤ value ≤ 10.0"]
        ResolutionCheck["resolution: 640 or 1024<br/>640 recommended"]
    end
    
    subgraph Relationships["Parameter Relationships"]
        LayerQuality["More layers<br/>→ finer decomposition<br/>→ longer processing"]
        StepQuality["More inference steps<br/>→ higher quality<br/>→ longer processing"]
        CFGBalance["Higher CFG scale<br/>→ stronger guidance<br/>→ less diversity"]
    end
    
    subgraph Recommendations["Usage Recommendations"]
        Standard["Standard Use:<br/>layers=4, steps=50,<br/>cfg_scale=4.0, resolution=640"]
        Fast["Fast Mode:<br/>layers=3, steps=30,<br/>cfg_scale=3.0, resolution=640"]
        HighQuality["High Quality:<br/>layers=6, steps=50,<br/>cfg_scale=4.5, resolution=640"]
    end
    
    ImageCheck --> Relationships
    LayerRange --> LayerQuality
    StepRange --> StepQuality
    CFGRange --> CFGBalance
    
    LayerQuality --> Standard
    StepQuality --> Standard
    CFGBalance --> Standard
    
    Standard --> Fast
    Standard --> HighQuality
```

**Sources:** [src/app.py:119-170](), [README.md:44-55]()

---

## Common Parameter Configurations

The following table shows recommended parameter configurations for different use cases:

| Use Case | layers | num_inference_steps | true_cfg_scale | resolution | cfg_normalize |
|----------|--------|---------------------|----------------|------------|---------------|
| **Quick Preview** | 3 | 30 | 3.0 | 640 | True |
| **Standard Decomposition** | 4 | 50 | 4.0 | 640 | True |
| **Fine-Grained Editing** | 6-8 | 50 | 4.0 | 640 | True |
| **Complex Scenes** | 8-10 | 50 | 4.5 | 640 | True |
| **Experimentation** | Variable | 40-50 | 3.0-5.0 | 640 | True |

**Complete Example:**
```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)

# Load input image
image = Image.open("input.png").convert("RGBA")

# Standard configuration
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "prompt": None,  # Optional: add description here
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}

# Execute decomposition
with torch.inference_mode():
    output = pipeline(**inputs)
    layers = output.images[0]  # List of PIL Images

# Save results
for i, layer in enumerate(layers):
    layer.save(f"layer_{i}.png")
```

**Sources:** [README.md:34-63](), [src/app.py:73-90]()

---

## Parameter-to-UI Component Mapping

For users of the Gradio web interface, the following diagram maps parameters to UI components:

```mermaid
graph LR
    subgraph UIComponents["Gradio UI Components in src/app.py"]
        ImageInput["gr.Image<br/>input_image"]
        SeedSlider["gr.Slider<br/>seed (0 to MAX_SEED)"]
        RandomCheck["gr.Checkbox<br/>randomize_seed"]
        PromptBox["gr.Textbox<br/>prompt"]
        NegPromptBox["gr.Textbox<br/>neg_prompt"]
        CFGSlider["gr.Slider<br/>true_guidance_scale"]
        StepsSlider["gr.Slider<br/>num_inference_steps"]
        LayerSlider["gr.Slider<br/>layer"]
        CFGNormCheck["gr.Checkbox<br/>cfg_norm"]
        ENPromptCheck["gr.Checkbox<br/>use_en_prompt"]
    end
    
    subgraph PipelineParams["Pipeline Parameters"]
        ParamImage["image"]
        ParamGen["generator"]
        ParamCFG["true_cfg_scale"]
        ParamPrompt["prompt"]
        ParamNeg["negative_prompt"]
        ParamSteps["num_inference_steps"]
        ParamLayers["layers"]
        ParamCFGNorm["cfg_normalize"]
        ParamUseEN["use_en_prompt"]
    end
    
    ImageInput --> ParamImage
    SeedSlider --> ParamGen
    RandomCheck --> ParamGen
    PromptBox --> ParamPrompt
    NegPromptBox --> ParamNeg
    CFGSlider --> ParamCFG
    StepsSlider --> ParamSteps
    LayerSlider --> ParamLayers
    CFGNormCheck --> ParamCFGNorm
    ENPromptCheck --> ParamUseEN
```

**Sources:** [src/app.py:116-206]()

---

## Summary

The `QwenImageLayeredPipeline` accepts 11 parameters organized into five categories:
1. **Required:** `image` (RGBA input)
2. **Generation Control:** `generator`, `num_inference_steps`, `true_cfg_scale`, `cfg_normalize`
3. **Decomposition:** `layers`, `resolution`
4. **Prompts:** `prompt`, `negative_prompt`, `use_en_prompt`
5. **Output:** `num_images_per_prompt`

The most impactful parameters for controlling decomposition results are `layers` (2-10) and `num_inference_steps` (1-50). For this model version, use `resolution=640` and `cfg_normalize=True` for optimal results.

**Sources:** [README.md:44-55](), [src/app.py:47-91]()

---

# Page: Output Formats and Export

# Output Formats and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



## Purpose and Scope

This document describes the output structure returned by `QwenImageLayeredPipeline` and the available export formats. It covers accessing decomposed layers programmatically, saving them as PNG files, and exporting to PowerPoint (PPTX) format for external editing. For information about the pipeline architecture and processing, see [QwenImageLayeredPipeline Architecture](#5.1). For configuration of the decomposition process, see [Input Parameters Reference](#5.2).

---

## Output Structure

### Pipeline Return Value

The `QwenImageLayeredPipeline` returns an output object containing the decomposed layers:

| Property | Type | Description |
|----------|------|-------------|
| `output.images` | List[List[PIL.Image.Image]] | Nested list structure containing generated images |
| `output.images[0]` | List[PIL.Image.Image] | The list of RGBA layer images for the first (and only) generation |

**Structure Overview:**

```mermaid
graph TB
    Pipeline["QwenImageLayeredPipeline.__call__()"]
    Output["Pipeline Output Object"]
    ImagesList["output.images<br/>[List of generations]"]
    LayersList["output.images[0]<br/>[List of PIL Images]"]
    Layer0["Layer 0<br/>PIL.Image (RGBA)"]
    Layer1["Layer 1<br/>PIL.Image (RGBA)"]
    LayerN["Layer N<br/>PIL.Image (RGBA)"]
    
    Pipeline --> Output
    Output --> ImagesList
    ImagesList --> LayersList
    LayersList --> Layer0
    LayersList --> Layer1
    LayersList --> LayerN
    
    Note1["Each layer is a PIL Image<br/>in RGBA mode with<br/>transparency channel"]
    LayersList -.-> Note1
```

**Sources:** [README.md:34-63](), [src/app.py:87-91]()

### Accessing Layers

The output is accessed through a two-level indexing structure:

```python
# Execute pipeline
output = pipeline(**inputs)

# Access the layer list (first index always 0 for single generation)
output_layers = output.images[0]

# output_layers is a list of N PIL.Image.Image objects
# where N is the number specified by the "layers" parameter
```

Each element in `output_layers` is a `PIL.Image.Image` object in RGBA mode, where:
- **RGB channels** contain the visual content of the layer
- **Alpha channel** contains the transparency mask

**Sources:** [README.md:57-62](), [src/app.py:87-89]()

---

## PNG File Export

### Saving Individual Layers

The standard approach to persist layers is saving them as PNG files, which natively supports transparency:

```python
# Iterate through layers and save
for i, layer_image in enumerate(output_layers):
    layer_image.save(f"{i}.png")
```

This creates sequentially numbered PNG files (0.png, 1.png, 2.png, etc.), each preserving the RGBA data.

**Format Characteristics:**

| Aspect | Details |
|--------|---------|
| File Format | PNG (Portable Network Graphics) |
| Color Mode | RGBA (Red, Green, Blue, Alpha) |
| Transparency | Full alpha channel preserved |
| Compression | Lossless |
| Use Case | Programmatic manipulation, archival storage, input to editing tools |

**Sources:** [README.md:61-62]()

### Layer Ordering

Layers are ordered from background to foreground:
- **Layer 0**: Typically the background or base layer
- **Layer N-1**: Typically the foreground or top-most elements

When composited in order, the layers reconstruct the original image.

**Sources:** [README.md:77-99]()

---

## PowerPoint (PPTX) Export

### Overview

The system provides PowerPoint export functionality to enable manual layer editing using standard presentation software. This workflow is particularly useful for non-technical users who want to manipulate layers using familiar tools.

```mermaid
flowchart LR
    LayerFiles["Layer PNG Files<br/>[List of file paths]"]
    Function["imagelist_to_pptx()"]
    
    subgraph Processing["Conversion Process"]
        GetDims["Read first image<br/>dimensions"]
        CreatePres["Create Presentation<br/>object"]
        Convert["Convert pixels to EMU<br/>px_to_emu()"]
        SetSize["Set slide<br/>width & height"]
        CreateSlide["Add slide with<br/>blank layout"]
        AddPics["Add each image<br/>as layer on slide"]
    end
    
    Output["Temporary PPTX file"]
    Download["User downloads<br/>.pptx file"]
    
    LayerFiles --> Function
    Function --> GetDims
    GetDims --> CreatePres
    CreatePres --> Convert
    Convert --> SetSize
    SetSize --> CreateSlide
    CreateSlide --> AddPics
    AddPics --> Output
    Output --> Download
```

**Sources:** [src/app.py:18-45](), [src/app.py:176-182]()

### Implementation Details

#### The `imagelist_to_pptx()` Function

Located at [src/app.py:18-39](), this function performs the conversion:

| Step | Code Reference | Description |
|------|----------------|-------------|
| 1. Read Dimensions | [src/app.py:19-20]() | Opens first image to get pixel dimensions |
| 2. EMU Conversion | [src/app.py:22-25]() | Defines `px_to_emu()` helper function |
| 3. Create Presentation | [src/app.py:27]() | Instantiates `Presentation()` object |
| 4. Set Slide Size | [src/app.py:28-29]() | Sets presentation dimensions to match image |
| 5. Create Slide | [src/app.py:31]() | Adds slide with blank layout (index 6) |
| 6. Add Layers | [src/app.py:33-35]() | Iterates through images, adds each as picture shape |
| 7. Save File | [src/app.py:37-39]() | Saves to temporary file and returns path |

**Sources:** [src/app.py:18-39]()

#### EMU Conversion

PowerPoint uses **EMU (English Metric Units)** for measurements:

```python
def px_to_emu(px, dpi=96):
    inch = px / dpi           # Convert pixels to inches
    emu = inch * 914400       # Convert inches to EMU (914400 EMU per inch)
    return int(emu)
```

**Conversion Formula:**
- 1 inch = 96 pixels (default DPI)
- 1 inch = 914,400 EMU
- Therefore: EMU = (pixels / 96) × 914,400

**Sources:** [src/app.py:22-25]()

#### Layer Stacking in PowerPoint

```mermaid
graph TB
    Slide["PowerPoint Slide<br/>Size: W×H in EMU"]
    
    subgraph Layers["Stacked Image Shapes"]
        Shape0["Picture Shape 0<br/>Position: (0, 0)<br/>Size: W×H<br/>Z-order: Back"]
        Shape1["Picture Shape 1<br/>Position: (0, 0)<br/>Size: W×H<br/>Z-order: Middle"]
        ShapeN["Picture Shape N<br/>Position: (0, 0)<br/>Size: W×H<br/>Z-order: Front"]
    end
    
    Slide --> Shape0
    Slide --> Shape1
    Slide --> ShapeN
    
    Note1["All shapes positioned at<br/>top-left corner (0, 0)<br/>with identical dimensions"]
    Layers -.-> Note1
```

**Key Implementation Details:**
- All images are added at position `(left=0, top=0)` [src/app.py:33]()
- All images have identical width and height matching the slide [src/app.py:35]()
- Z-order is determined by insertion order (first added = bottom layer)
- Layout 6 is used (blank slide) [src/app.py:31]()

**Sources:** [src/app.py:31-35]()

### Web Interface Export Workflow

The Gradio web interface ([src/app.py]()) implements export through the following components:

```mermaid
sequenceDiagram
    participant User
    participant Gallery as "gr.Gallery<br/>(Layers Display)"
    participant ExportBtn as "export_btn<br/>(Button)"
    participant ExportFn as "export_gallery()"
    participant Convert as "imagelist_to_pptx()"
    participant FileOut as "gr.File<br/>(Download)"
    
    User->>Gallery: "Views decomposed layers"
    User->>ExportBtn: "Clicks 'Export as PPTX'"
    ExportBtn->>ExportFn: "gallery data"
    ExportFn->>ExportFn: "Extract file paths<br/>from gallery tuples"
    ExportFn->>Convert: "image_files list"
    Convert->>Convert: "Create presentation<br/>Add all layers"
    Convert-->>ExportFn: "temp_file.pptx path"
    ExportFn-->>FileOut: "PPTX file path"
    FileOut-->>User: "Download .pptx file"
```

**Component Definitions:**

| Component | Code Reference | Purpose |
|-----------|----------------|---------|
| `gallery` | [src/app.py:175]() | `gr.Gallery` displaying layer thumbnails |
| `export_btn` | [src/app.py:176]() | `gr.Button` triggering export |
| `export_file` | [src/app.py:177]() | `gr.File` providing download link |
| `export_gallery()` | [src/app.py:41-45]() | Extracts paths from gallery data |
| `imagelist_to_pptx()` | [src/app.py:18-39]() | Converts images to PPTX |

**Sources:** [src/app.py:175-182](), [src/app.py:41-45]()

#### Gallery Data Structure

The Gradio gallery returns data as a list of tuples where each tuple contains the image file path:

```python
def export_gallery(images):
    # images: list of tuples from gr.Gallery
    # Extract first element (file path) from each tuple
    images = [e[0] for e in images]
    pptx_path = imagelist_to_pptx(images)
    return pptx_path
```

**Sources:** [src/app.py:41-45]()

---

## Export Format Comparison

| Format | Pros | Cons | Use Case |
|--------|------|------|----------|
| **PNG Files** | • Programmatic access<br/>• Lossless transparency<br/>• Standard format<br/>• Easy to load in Python | • Requires manual compositing<br/>• No built-in layer management | • API usage<br/>• Automated workflows<br/>• Input to editing tools |
| **PPTX** | • Visual layer manipulation<br/>• Familiar interface<br/>• Built-in layer management<br/>• Easy repositioning/resizing | • Not programmatic<br/>• Requires PowerPoint/compatible software<br/>• Manual workflow | • Non-technical users<br/>• Quick visual edits<br/>• Presentation creation |

**Sources:** [README.md:66-69](), [src/app.py:18-45]()

---

## Complete Export Data Flow

```mermaid
flowchart TB
    Pipeline["QwenImageLayeredPipeline<br/>execution completes"]
    Output["output.images[0]<br/>[List of PIL Images]"]
    
    subgraph SavePNG["PNG Export Path"]
        Iterate["Iterate through<br/>layer list"]
        SaveFile["image.save(f'{i}.png')"]
        PNGFiles["Individual PNG files<br/>0.png, 1.png, ..."]
    end
    
    subgraph SavePPTX["PPTX Export Path"]
        Display["Display in<br/>gr.Gallery"]
        ClickExport["User clicks<br/>'Export as PPTX'"]
        ExtractPaths["export_gallery()<br/>Extract file paths"]
        ConvertPPTX["imagelist_to_pptx()<br/>Create presentation"]
        TempFile["Temporary .pptx file"]
        Download["User downloads<br/>via gr.File"]
    end
    
    Pipeline --> Output
    Output --> Iterate
    Iterate --> SaveFile
    SaveFile --> PNGFiles
    
    Output --> Display
    Display --> ClickExport
    ClickExport --> ExtractPaths
    ExtractPaths --> ConvertPPTX
    ConvertPPTX --> TempFile
    TempFile --> Download
    
    PNGFiles -.->|"files referenced"| ExtractPaths
```

**Sources:** [README.md:34-69](), [src/app.py:18-45](), [src/app.py:87-91](), [src/app.py:175-182]()

---

## Practical Considerations

### File Naming Conventions

For programmatic workflows, use descriptive naming:

```python
# Sequential numbering (as shown in README)
for i, layer in enumerate(output_layers):
    layer.save(f"{i}.png")

# Descriptive naming (recommended for clarity)
layer_names = ["background", "subject", "foreground"]
for name, layer in zip(layer_names, output_layers):
    layer.save(f"layer_{name}.png")
```

### Temporary File Handling

The PPTX export uses `tempfile.NamedTemporaryFile` with `delete=False` [src/app.py:37](), meaning:
- Files are created in the system's temporary directory
- Files are **not** automatically deleted after download
- Applications should implement cleanup if needed

### PowerPoint Editing Workflow

After exporting to PPTX:

1. **Open in PowerPoint**: Use Microsoft PowerPoint or compatible software (LibreOffice Impress, Google Slides)
2. **Layer Manipulation**: Each layer is a separate picture shape that can be:
   - Moved (repositioned on canvas)
   - Resized (scaled up/down)
   - Deleted (removed entirely)
   - Reordered (change z-order via "Send to Back"/"Bring to Front")
3. **Export Result**: Save modified slide as image to create edited composite

**Sources:** [README.md:66-69](), [README.md:77-99]()

---

## Integration with Editing Tools

The PNG output format enables integration with the editing interface:

| Workflow Step | Tool | Input | Output |
|---------------|------|-------|--------|
| 1. Decompose | `src/app.py` | Original image | RGBA layer PNGs |
| 2. Select Layer | User action | Choose layer to edit | Single layer file |
| 3. Edit Layer | `src/tool/edit_rgba_image.py` | Layer + text prompt | Edited RGBA layer |
| 4. Reassemble | Manual/PowerPoint | All layers | Final composite |

For details on layer editing, see [Editing Web Interface](#4.3) and [Layer Editing System](#6).

**Sources:** [README.md:70-74]()

---

# Page: Layer Editing System

# Layer Editing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

The Layer Editing System provides AI-powered modification capabilities for individual RGBA layers produced by the decomposition system. This system enables text-guided edits while preserving layer transparency, allowing users to modify specific layers without affecting other content in the image.

This page provides an overview of the editing architecture and how its components work together. For detailed information about specific components, see:
- [QwenImageEditPlusPipeline](#6.1) - The text-guided image generation model
- [RMBG-2.0 Background Removal](#6.2) - The alpha mask generation model
- [Complete Editing Workflow](#6.3) - Step-by-step editing process

For information about creating the initial RGBA layers, see [Decomposition System](#5).

## System Architecture

The Layer Editing System uses a two-stage pipeline to modify RGBA layers while preserving transparency:

1. **Generation Stage**: `QwenImageEditPlusPipeline` generates an edited RGB image based on text prompts
2. **Background Removal Stage**: `RMBG-2.0` model generates an alpha mask to restore transparency

This separation ensures that edited content maintains the same RGBA format as the original decomposed layers, enabling seamless reintegration into the layered image structure.

```mermaid
graph TB
    subgraph "Input"
        InputLayer["RGBA Layer<br/>(PIL Image)"]
        Prompt["Edit Prompt<br/>(text instruction)"]
    end
    
    subgraph "Stage 1: Generation"
        BlendFunc["blend_with_green_bg()<br/>Composite on green"]
        EditPipe["QwenImageEditPlusPipeline<br/>Generate edited RGB"]
    end
    
    subgraph "Stage 2: Background Removal"
        RMBGTransform["rmbg_transforms<br/>Resize + Normalize"]
        RMBGModel["rmbg_model<br/>Generate alpha mask"]
        ApplyMask["putalpha()<br/>Combine RGB + mask"]
    end
    
    subgraph "Output"
        OutputLayer["Edited RGBA Layer<br/>(PIL Image)"]
    end
    
    InputLayer --> BlendFunc
    BlendFunc --> EditPipe
    Prompt --> EditPipe
    
    EditPipe --> RMBGTransform
    RMBGTransform --> RMBGModel
    RMBGModel --> ApplyMask
    EditPipe --> ApplyMask
    
    ApplyMask --> OutputLayer
```

**Sources:** [src/tool/edit_rgba_image.py:1-160](), [README.md:70-74]()

## Core Components

### QwenImageEditPlusPipeline

The `QwenImageEditPlusPipeline` is a diffusion-based image editing model from the `diffusers` library, loaded from the `Qwen/Qwen-Image-Edit-2509` HuggingFace repository. It accepts an RGB image and text prompt, generating a modified version based on the instructions.

**Key Characteristics:**
- Model source: `Qwen/Qwen-Image-Edit-2509`
- Dtype: `torch.bfloat16`
- Device: CUDA (if available) or CPU
- Output: RGB PIL Image (no transparency)

The pipeline is initialized at module load time and used in the `infer()` function.

**Sources:** [src/tool/edit_rgba_image.py:16](), [src/tool/edit_rgba_image.py:62-70]()

### RMBG-2.0 Model

The RMBG-2.0 (Remove Background 2.0) model is a background segmentation model from `briaai/RMBG-2.0` that generates alpha masks. It operates on 1024×1024 normalized images and outputs a single-channel mask indicating foreground regions.

**Key Characteristics:**
- Model source: `briaai/RMBG-2.0` 
- Preprocessing: Resize to 1024×1024, normalize with ImageNet statistics
- Output: Single-channel mask (0-1 range after sigmoid)

The model is initialized with `AutoModelForImageSegmentation` and set to evaluation mode.

**Sources:** [src/tool/edit_rgba_image.py:17](), [src/tool/edit_rgba_image.py:18-22](), [src/tool/edit_rgba_image.py:73-79]()

### Helper Functions

#### blend_with_green_bg()

This function composites an RGBA layer onto a green background (`RGB(30, 215, 96)`) to prepare it for the editing pipeline, which expects RGB input.

```python
def blend_with_green_bg(input_img):
    bg = Image.new("RGB", input_img.size, (30, 215, 96)).convert("RGBA")
    input_rgba = input_img.convert("RGBA")
    blended = Image.alpha_composite(bg, input_rgba).convert("RGB")
    return blended
```

**Rationale:** The green background provides contrast for the RMBG-2.0 model to accurately detect foreground content after editing.

**Sources:** [src/tool/edit_rgba_image.py:27-31](), [src/tool/edit_rgba_image.py:59]()

## Data Flow Architecture

The following diagram maps the complete data transformation pipeline through specific code entities:

```mermaid
flowchart LR
    subgraph "Input Processing"
        RGBA["RGBA PIL Image<br/>input_image parameter"]
        Text["Text Prompt<br/>prompt parameter"]
    end
    
    subgraph "infer() Function"
        direction TB
        Blend["blend_with_green_bg(image)<br/>Returns RGB Image"]
        
        subgraph "pipe() Call"
            Gen["QwenImageEditPlusPipeline<br/>true_cfg_scale<br/>num_inference_steps<br/>generator"]
            GenOut["edited_image<br/>(RGB PIL)"]
        end
        
        subgraph "RMBG Processing"
            Trans["rmbg_transforms(edited_image)<br/>Tensor: [1,3,1024,1024]"]
            Model["rmbg_model(input_images)<br/>Returns predictions"]
            Sigmoid["preds[-1].sigmoid().cpu()<br/>Mask tensor"]
            ToPIL["ToPILImage()(pred)<br/>mask PIL Image"]
            Resize["mask.resize(edited_image.size)"]
        end
        
        Alpha["edited_image.putalpha(mask)<br/>Apply transparency"]
    end
    
    subgraph "Output"
        Result["Edited RGBA Image<br/>result display"]
        Seed["seed value<br/>(for reproducibility)"]
    end
    
    RGBA --> Blend
    Text --> Gen
    Blend --> Gen
    Gen --> GenOut
    GenOut --> Trans
    Trans --> Model
    Model --> Sigmoid
    Sigmoid --> ToPIL
    ToPIL --> Resize
    Resize --> Alpha
    GenOut --> Alpha
    Alpha --> Result
```

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Implementation: edit_rgba_image.py

The Layer Editing System is implemented as a Gradio web application in [src/tool/edit_rgba_image.py:1-160](). The file structure is organized as follows:

| Section | Lines | Purpose |
|---------|-------|---------|
| Model Loading | 11-22 | Initialize `pipe`, `rmbg_model`, and `rmbg_transforms` |
| Helper Functions | 24-31 | `blend_with_green_bg()` for background compositing |
| Inference Function | 34-81 | `infer()` orchestrates the complete editing workflow |
| Gradio UI | 86-159 | Web interface definition with input controls |

### Key Functions

#### infer()

The `infer()` function at [src/tool/edit_rgba_image.py:34-81]() is the main entry point for the editing pipeline. It accepts the following parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `image` | PIL Image | Required | Input RGBA layer |
| `prompt` | str | Required | Edit instruction |
| `seed` | int | 42 | Random seed for reproducibility |
| `randomize_seed` | bool | False | Whether to use random seed |
| `true_guidance_scale` | float | 1.0 | Guidance strength for generation |
| `num_inference_steps` | int | 50 | Number of diffusion steps |

The function returns a tuple: `(edited_image, seed)`.

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Integration with Decomposition System

The Layer Editing System operates on outputs from the Decomposition System (see [Decomposition System](#5)). The typical workflow is:

```mermaid
sequenceDiagram
    participant User
    participant DecompUI as "src/app.py<br/>Decomposition UI"
    participant DecompPipe as "QwenImageLayeredPipeline"
    participant Files as "Saved PNG Files"
    participant EditUI as "src/tool/edit_rgba_image.py<br/>Editing UI"
    participant EditSys as "Layer Editing System"
    
    User->>DecompUI: "Upload image"
    DecompUI->>DecompPipe: "Decompose into layers"
    DecompPipe-->>DecompUI: "Return RGBA layers"
    DecompUI->>Files: "Save as .png files"
    DecompUI-->>User: "Display layer gallery"
    
    Note over User,Files: User identifies layer to edit
    
    User->>EditUI: "Upload specific RGBA layer"
    User->>EditUI: "Enter edit prompt"
    EditUI->>EditSys: "infer(image, prompt, ...)"
    EditSys-->>EditUI: "Return edited RGBA layer"
    EditUI-->>User: "Display result"
    
    opt Save Edited Layer
        User->>Files: "Save edited layer"
        Note over Files: Replace original layer<br/>or save as new variant
    end
```

**Key Integration Points:**

1. **Format Compatibility**: Both systems use RGBA PIL Images, ensuring seamless data exchange
2. **File-Based Workflow**: Decomposed layers are saved as PNG files, which can be uploaded to the editing interface
3. **Transparency Preservation**: The two-stage editing pipeline maintains transparency, ensuring edited layers remain compatible with the layered structure

**Sources:** [README.md:70-90](), [src/tool/edit_rgba_image.py:1-160]()

## Web Interface

The editing system is launched via:

```bash
python src/tool/edit_rgba_image.py
```

This starts a Gradio interface at [src/tool/edit_rgba_image.py:94-159]() with the following components:

### UI Components

| Component | Type | Purpose |
|-----------|------|---------|
| `input_image` | `gr.Image` | RGBA layer upload (type="pil", image_mode="RGBA") |
| `prompt` | `gr.Text` | Edit instruction input |
| `run_button` | `gr.Button` | Trigger editing process |
| `result` | `gr.Image` | Display edited RGBA layer |
| Advanced Settings | Accordion | Seed, guidance scale, inference steps controls |

### Default Parameter Values

The Gradio interface provides default values for inference parameters:

- `seed`: 0 (range: 0 to 2,147,483,647)
- `randomize_seed`: True
- `true_guidance_scale`: 4.0 (range: 1.0 to 10.0)
- `num_inference_steps`: 50 (range: 1 to 50)

**Sources:** [src/tool/edit_rgba_image.py:94-159]()

## Model Configuration

Both models are configured at module initialization time:

```mermaid
graph TB
    subgraph "Device Configuration"
        DeviceCheck["torch.cuda.is_available()"]
        Device["device = 'cuda' or 'cpu'"]
        Dtype["dtype = torch.bfloat16"]
    end
    
    subgraph "Pipeline Loading"
        PipeLoad["QwenImageEditPlusPipeline.from_pretrained()<br/>model: Qwen/Qwen-Image-Edit-2509"]
        PipeConfig["pipe.to(device, dtype)"]
    end
    
    subgraph "RMBG Loading"
        RMBGLoad["AutoModelForImageSegmentation.from_pretrained()<br/>model: briaai/RMBG-2.0"]
        RMBGConfig["rmbg_model.eval().to(device)"]
        RMBGTransforms["transforms.Compose([<br/>Resize(1024,1024),<br/>ToTensor(),<br/>Normalize(...)<br/>])"]
    end
    
    DeviceCheck --> Device
    Device --> PipeConfig
    Dtype --> PipeConfig
    PipeLoad --> PipeConfig
    
    Device --> RMBGConfig
    RMBGLoad --> RMBGConfig
    RMBGConfig --> RMBGTransforms
```

**Note:** The `torch.bfloat16` dtype is used for both models, requiring compatible hardware (modern NVIDIA GPUs or other accelerators with bfloat16 support).

**Sources:** [src/tool/edit_rgba_image.py:11-22]()

## Usage Example

A typical editing workflow in code:

```python
# Assume infer() function and models are loaded from edit_rgba_image.py

# Load a decomposed RGBA layer
layer = Image.open("layer_2.png").convert("RGBA")

# Define edit instruction
prompt = "change the shirt color to blue"

# Generate edited version
edited_layer, seed = infer(
    image=layer,
    prompt=prompt,
    seed=42,
    randomize_seed=False,
    true_guidance_scale=4.0,
    num_inference_steps=50
)

# Save result
edited_layer.save("layer_2_edited.png")
```

The function handles the complete pipeline: background blending, generation, background removal, and alpha mask application.

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Technical Requirements

The Layer Editing System requires the following dependencies:

- **PyTorch** with CUDA support (for GPU acceleration)
- **transformers** library (for `AutoModelForImageSegmentation`)
- **diffusers** library (for `QwenImageEditPlusPipeline`)
- **torchvision** (for image transforms)
- **Gradio** (for web interface)
- **PIL/Pillow** (for image handling)
- **numpy** (for array operations)

Model weights are automatically downloaded from HuggingFace on first run:
- `Qwen/Qwen-Image-Edit-2509` (~several GB)
- `briaai/RMBG-2.0` (~hundreds of MB)

**Sources:** [src/tool/edit_rgba_image.py:1-22](), [README.md:23-31]()

---

# Page: QwenImageEditPlusPipeline

# QwenImageEditPlusPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

This document explains the **QwenImageEditPlusPipeline**, a text-guided image editing model that modifies RGBA layers based on natural language prompts. This pipeline is the generation component of the layer editing system, accepting an input image and edit instruction to produce a modified RGB image.

For information about background removal (which restores transparency after editing), see [RMBG-2.0 Background Removal](#6.2). For the complete end-to-end editing workflow, see [Complete Editing Workflow](#6.3). For the web interface that uses this pipeline, see [Editing Web Interface](#4.3).

---

## Overview

The `QwenImageEditPlusPipeline` is a diffusion-based image editing model from the `diffusers` library, trained to understand and execute image editing instructions expressed in natural language. The pipeline modifies input images according to text prompts while preserving overall structure and composition.

**Key characteristics:**
- **Model source**: HuggingFace repository `Qwen/Qwen-Image-Edit-2509`
- **Framework**: PyTorch diffusers
- **Primary use case**: Editing individual RGBA layers extracted from decomposed images
- **Input format**: RGB or RGBA PIL Images (alpha channel stripped during preprocessing)
- **Output format**: RGB PIL Image (transparency restored separately via RMBG-2.0)

The pipeline operates as a **stateless transformation**: each invocation processes a single image independently, with no persistent state between calls.

**Sources:** [src/tool/edit_rgba_image.py:9-16]()

---

## Architecture and Model Loading

### Model Initialization

The pipeline is initialized using the standard diffusers pattern with specific configuration for optimal performance:

```mermaid
graph TB
    subgraph "Model Loading Process"
        HF["HuggingFace Hub<br/>Qwen/Qwen-Image-Edit-2509"]
        Load["QwenImageEditPlusPipeline.from_pretrained()"]
        Config["Configuration<br/>torch_dtype=bfloat16"]
        Device["Device Transfer<br/>.to(device)"]
        Pipeline["Loaded Pipeline Instance<br/>(pipe)"]
    end
    
    HF --> Load
    Config --> Load
    Load --> Device
    Device --> Pipeline
```
**Diagram: QwenImageEditPlusPipeline initialization sequence**

**Sources:** [src/tool/edit_rgba_image.py:12-16]()

### Initialization Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Model ID | `"Qwen/Qwen-Image-Edit-2509"` | HuggingFace repository identifier |
| `torch_dtype` | `torch.bfloat16` | Memory-efficient 16-bit floating point |
| Device | `"cuda"` or `"cpu"` | Automatic GPU detection with CPU fallback |

**Code reference:**
- Line 12: `dtype = torch.bfloat16`
- Line 13: `device = "cuda" if torch.cuda.is_available() else "cpu"`
- Line 16: `pipe = QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2509", torch_dtype=dtype).to(device)`

**Sources:** [src/tool/edit_rgba_image.py:12-16]()

---

## Pipeline Parameters Reference

### Core Invocation Signature

The pipeline is invoked through its `__call__` method with the following parameters:

```mermaid
graph LR
    subgraph "Pipeline Call Signature"
        Input["Input Parameters"]
        Pipe["pipe()"]
        Output["Output"]
    end
    
    subgraph "Required Parameters"
        Image["image<br/>(PIL.Image)"]
        Prompt["prompt<br/>(str)"]
    end
    
    subgraph "Control Parameters"
        NegPrompt["negative_prompt<br/>(str)"]
        Steps["num_inference_steps<br/>(int)"]
        CFG["true_cfg_scale<br/>(float)"]
        Gen["generator<br/>(torch.Generator)"]
        NumImg["num_images_per_prompt<br/>(int)"]
    end
    
    Image --> Pipe
    Prompt --> Pipe
    NegPrompt --> Pipe
    Steps --> Pipe
    CFG --> Pipe
    Gen --> Pipe
    NumImg --> Pipe
    Pipe --> Output
```
**Diagram: QwenImageEditPlusPipeline parameter structure**

**Sources:** [src/tool/edit_rgba_image.py:62-70]()

### Parameter Specifications

| Parameter | Type | Default | Range | Description |
|-----------|------|---------|-------|-------------|
| `image` | `PIL.Image` | Required | N/A | Input image to edit (RGB format after green background blend) |
| `prompt` | `str` | Required | N/A | Natural language editing instruction |
| `negative_prompt` | `str` | `" "` | N/A | Negative guidance prompt (hardcoded to single space) |
| `num_inference_steps` | `int` | 50 | 1-50 | Number of denoising steps (higher = better quality, slower) |
| `generator` | `torch.Generator` | None | N/A | Random number generator for reproducibility via seed |
| `true_cfg_scale` | `float` | 4.0 | 1.0-10.0 | True classifier-free guidance scale (controls prompt adherence) |
| `num_images_per_prompt` | `int` | 1 | N/A | Number of output images to generate per prompt |

**Key parameter details:**

**`true_cfg_scale` (True Guidance Scale):**
- Controls how strongly the model follows the editing prompt
- Lower values (1.0-3.0): More creative interpretations, less strict adherence
- Medium values (3.0-5.0): Balanced between creativity and accuracy
- Higher values (5.0-10.0): Stricter prompt following, may reduce image quality
- UI default: 4.0 [src/tool/edit_rgba_image.py:130]()

**`num_inference_steps`:**
- Number of diffusion denoising iterations
- More steps generally improve quality but increase processing time
- UI range: 1-50 steps
- UI default: 50 steps [src/tool/edit_rgba_image.py:138]()

**`negative_prompt`:**
- Fixed to `" "` (single space) in the implementation
- Cannot be customized through the web interface
- Located at [src/tool/edit_rgba_image.py:47]()

**Sources:** [src/tool/edit_rgba_image.py:34-70](), [src/tool/edit_rgba_image.py:113-139]()

---

## Pipeline Invocation Workflow

### Pre-processing: Green Background Blending

Before invoking the pipeline, RGBA input images undergo a critical preprocessing step:

```mermaid
flowchart LR
    Input["Input RGBA Layer<br/>(transparent background)"]
    GreenBG["Create Green Background<br/>RGB(30, 215, 96)"]
    Composite["Image.alpha_composite()"]
    RGB["RGB Image<br/>(no transparency)"]
    Pipeline["QwenImageEditPlusPipeline"]
    
    Input --> Composite
    GreenBG --> Composite
    Composite --> RGB
    RGB --> Pipeline
```
**Diagram: Pre-processing flow before pipeline invocation**

The `blend_with_green_bg()` function [src/tool/edit_rgba_image.py:27-31]() composites the RGBA layer onto a green background. This is necessary because:
1. The editing pipeline expects RGB input (3 channels)
2. Green is easily removable by RMBG-2.0 in post-processing
3. Compositing prevents black backgrounds from appearing in transparent regions

**Sources:** [src/tool/edit_rgba_image.py:27-31](), [src/tool/edit_rgba_image.py:59]()

### Main Invocation

```mermaid
sequenceDiagram
    participant Func as infer()
    participant Gen as torch.Generator
    participant Blend as blend_with_green_bg()
    participant Pipe as pipe (QwenImageEditPlusPipeline)
    participant Output as edited_image
    
    Func->>Gen: manual_seed(seed)
    Func->>Blend: blend_with_green_bg(image)
    Blend-->>Func: RGB image with green bg
    Func->>Pipe: __call__(image, prompt, params)
    Note over Pipe: num_inference_steps iterations
    Note over Pipe: CFG with true_cfg_scale
    Pipe-->>Output: .images[0]
    Output-->>Func: PIL.Image (RGB)
```
**Diagram: Pipeline invocation sequence within infer() function**

The invocation occurs at [src/tool/edit_rgba_image.py:62-70]():

```python
edited_image = pipe(
    image,                              # Green-blended RGB image
    prompt=prompt,                      # Edit instruction
    negative_prompt=negative_prompt,    # " " (single space)
    num_inference_steps=num_inference_steps,
    generator=generator,
    true_cfg_scale=true_guidance_scale,
    num_images_per_prompt=1
).images[0]
```

**Sources:** [src/tool/edit_rgba_image.py:52-70]()

---

## Output Format and Post-Processing

### Pipeline Output

The pipeline returns a `DiffusionPipelineOutput` object containing:
- `.images`: List of PIL Images (even when `num_images_per_prompt=1`)
- First image accessed via `.images[0]` [src/tool/edit_rgba_image.py:70]()
- Output format: **RGB** (3 channels, no alpha)

### Integration with Background Removal

The RGB output must undergo background removal to restore transparency:

```mermaid
graph TB
    subgraph "Post-Processing Pipeline"
        PipeOut["Pipeline Output<br/>RGB Image<br/>(green background)"]
        Transform["rmbg_transforms<br/>Resize + Normalize"]
        RMBG["rmbg_model<br/>RMBG-2.0"]
        Mask["Alpha Mask<br/>(grayscale)"]
        Resize["Resize to Original Size"]
        Apply["edited_image.putalpha(mask)"]
        Final["Final RGBA Layer"]
    end
    
    PipeOut --> Transform
    Transform --> RMBG
    RMBG --> Mask
    Mask --> Resize
    Resize --> Apply
    PipeOut --> Apply
    Apply --> Final
```
**Diagram: Post-processing flow to restore transparency**

This process is detailed in [RMBG-2.0 Background Removal](#6.2) and occurs at [src/tool/edit_rgba_image.py:72-79]().

**Sources:** [src/tool/edit_rgba_image.py:70-81]()

---

## Code Entity Mapping

### Key Code References

| Code Entity | Location | Role |
|-------------|----------|------|
| `QwenImageEditPlusPipeline` | `diffusers` library | Pipeline class |
| `pipe` | [src/tool/edit_rgba_image.py:16]() | Global pipeline instance |
| `infer()` | [src/tool/edit_rgba_image.py:34-81]() | Main inference wrapper function |
| `blend_with_green_bg()` | [src/tool/edit_rgba_image.py:27-31]() | Preprocessing function |
| `true_cfg_scale` | Parameter | Controls guidance strength |
| `num_inference_steps` | Parameter | Controls quality/speed tradeoff |
| `generator` | `torch.Generator` | Provides reproducibility via seed |

```mermaid
graph TB
    subgraph "Code Entity Relationships"
        DiffusersLib["diffusers Library"]
        PipeClass["QwenImageEditPlusPipeline<br/>(class)"]
        PipeInst["pipe<br/>(global instance)"]
        InferFunc["infer()<br/>(function)"]
        BlendFunc["blend_with_green_bg()<br/>(function)"]
        Generator["torch.Generator<br/>(for seeding)"]
    end
    
    DiffusersLib --> PipeClass
    PipeClass --> PipeInst
    PipeInst --> InferFunc
    BlendFunc --> InferFunc
    Generator --> InferFunc
```
**Diagram: Code entity hierarchy and relationships**

**Sources:** [src/tool/edit_rgba_image.py:9](), [src/tool/edit_rgba_image.py:16](), [src/tool/edit_rgba_image.py:27-81]()

---

## Parameter Configuration in Web Interface

The Gradio interface exposes pipeline parameters through UI components:

| UI Component | Parameter | Code Reference |
|--------------|-----------|----------------|
| Text input | `prompt` | [src/tool/edit_rgba_image.py:104-109]() |
| Slider (0-MAX_SEED) | `seed` | [src/tool/edit_rgba_image.py:113-119]() |
| Checkbox | `randomize_seed` | [src/tool/edit_rgba_image.py:121]() |
| Slider (1.0-10.0) | `true_guidance_scale` | [src/tool/edit_rgba_image.py:125-131]() |
| Slider (1-50) | `num_inference_steps` | [src/tool/edit_rgba_image.py:133-139]() |

**Advanced Settings Accordion:**
All sliders are contained within a collapsible "Advanced Settings" section [src/tool/edit_rgba_image.py:112](), with the prompt and run button visible by default.

**Sources:** [src/tool/edit_rgba_image.py:94-156]()

---

## Usage Pattern

### Typical Invocation Flow

1. **Initialization** (once at startup):
   - Load pipeline from HuggingFace
   - Transfer to GPU with bfloat16 precision
   
2. **Per-request processing** (via `infer()` function):
   - Seed randomization (if enabled)
   - Green background blending
   - Pipeline invocation with parameters
   - Background removal (see [#6.2](#6.2))
   - Return edited RGBA layer

3. **Parameter tuning**:
   - Adjust `true_cfg_scale` if edits are too literal or too loose
   - Increase `num_inference_steps` for higher quality
   - Randomize seed for variation exploration

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

---

## Performance Considerations

| Aspect | Configuration | Impact |
|--------|---------------|--------|
| Precision | `bfloat16` | ~50% memory reduction vs float32 |
| Device | CUDA (GPU) | 10-50x faster than CPU |
| Inference steps | 50 (default) | ~2-5 seconds per image on modern GPU |
| Batch size | 1 (`num_images_per_prompt=1`) | Single image generation per call |

**Memory requirements:**
- Model weights: ~2-4 GB (with bfloat16)
- Working memory: Additional 2-4 GB during inference
- Total: ~6-8 GB VRAM recommended

**Sources:** [src/tool/edit_rgba_image.py:12-16]()

---

# Page: RMBG-2.0 Background Removal

# RMBG-2.0 Background Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

This document describes the RMBG-2.0 background removal model and its role in the layer editing system. RMBG-2.0 is a specialized image segmentation model used to generate alpha masks that preserve transparency after image editing operations. The model accepts RGB images and produces alpha channel masks that determine pixel opacity.

This page focuses specifically on the RMBG-2.0 model's initialization, preprocessing pipeline, and inference process. For information about the image generation model that precedes background removal, see [QwenImageEditPlusPipeline](#6.1). For the complete end-to-end editing workflow that combines both models, see [Complete Editing Workflow](#6.3).

---

## Model Overview

RMBG-2.0 (Remove Background 2.0) is a pre-trained image segmentation model from briaai that specializes in foreground/background separation. In the Qwen-Image-Layered system, it serves as the final stage of the editing pipeline, restoring transparency to edited layers after the QwenImageEditPlusPipeline generates RGB output.

### Model Initialization

The model is loaded as an `AutoModelForImageSegmentation` instance and configured for inference:

```mermaid
graph LR
    HF["HuggingFace Model Hub<br/>briaai/RMBG-2.0"]
    Load["AutoModelForImageSegmentation.from_pretrained()"]
    Config["Configuration:<br/>• trust_remote_code=True<br/>• eval() mode<br/>• device: cuda/cpu<br/>• dtype: bfloat16"]
    Model["rmbg_model"]
    
    HF --> Load
    Load --> Config
    Config --> Model
```
**Diagram: RMBG-2.0 Model Loading Pipeline**

**Sources:** [src/tool/edit_rgba_image.py:17]()

| Component | Value | Purpose |
|-----------|-------|---------|
| Model Source | `briaai/RMBG-2.0` | HuggingFace model identifier |
| Model Class | `AutoModelForImageSegmentation` | Transformer segmentation architecture |
| Trust Remote Code | `True` | Allows custom model code execution |
| Mode | `.eval()` | Disables dropout and batch normalization training behavior |
| Device | `cuda` if available, else `cpu` | Computation device |
| Dtype | `torch.bfloat16` | 16-bit brain floating point for memory efficiency |

**Sources:** [src/tool/edit_rgba_image.py:12-17]()

---

## Preprocessing Pipeline

RMBG-2.0 requires specific image preprocessing before inference. The preprocessing pipeline is implemented as a `torchvision.transforms.Compose` object that applies three sequential transformations:

```mermaid
graph TB
    Input["Input: PIL Image<br/>RGB format<br/>Variable size"]
    
    Resize["transforms.Resize()<br/>Target: 1024x1024"]
    ToTensor["transforms.ToTensor()<br/>Convert to tensor<br/>Range: [0, 1]<br/>Shape: [3, 1024, 1024]"]
    Normalize["transforms.Normalize()<br/>mean: [0.485, 0.456, 0.406]<br/>std: [0.229, 0.224, 0.225]"]
    
    Output["Output: Tensor<br/>Shape: [3, 1024, 1024]<br/>Normalized values"]
    
    Input --> Resize
    Resize --> ToTensor
    ToTensor --> Normalize
    Normalize --> Output
```
**Diagram: RMBG-2.0 Preprocessing Transform Pipeline**

**Sources:** [src/tool/edit_rgba_image.py:18-22]()

### Transform Specifications

| Transform | Parameters | Effect |
|-----------|-----------|--------|
| `Resize` | `(1024, 1024)` | Resizes image to fixed 1024×1024 resolution required by model |
| `ToTensor` | None | Converts PIL Image to PyTorch tensor, scales pixel values from [0, 255] to [0.0, 1.0] |
| `Normalize` | mean: `[0.485, 0.456, 0.406]`<br/>std: `[0.229, 0.224, 0.225]` | Normalizes RGB channels using ImageNet statistics for improved model performance |

The normalization statistics (`[0.485, 0.456, 0.406]` and `[0.229, 0.224, 0.225]`) are standard ImageNet normalization values, indicating the model was trained on ImageNet-normalized data.

**Sources:** [src/tool/edit_rgba_image.py:18-22]()

---

## Inference Process

The RMBG-2.0 inference process transforms preprocessed image tensors into alpha masks through a multi-stage pipeline:

```mermaid
sequenceDiagram
    participant Input as edited_image<br/>(PIL Image)
    participant Transform as rmbg_transforms
    participant Tensor as input_images<br/>(Tensor)
    participant Model as rmbg_model
    participant Preds as preds[-1]<br/>(Logits)
    participant Sigmoid as sigmoid()<br/>(Probabilities)
    participant CPU as .cpu()
    participant Squeeze as pred[0].squeeze()
    participant ToPIL as ToPILImage()
    participant Resize as mask.resize()
    participant Output as mask<br/>(PIL Image)
    
    Input->>Transform: Apply preprocessing
    Transform->>Tensor: Add batch dimension<br/>.unsqueeze(0).to(device)
    Tensor->>Model: Forward pass (no_grad)
    Model->>Preds: Select final output [-1]
    Preds->>Sigmoid: Apply sigmoid activation
    Sigmoid->>CPU: Move to CPU
    CPU->>Squeeze: Remove batch dimension
    Squeeze->>ToPIL: Convert to PIL Image
    ToPIL->>Resize: Resize to original dimensions
    Resize->>Output: Return alpha mask
```
**Diagram: RMBG-2.0 Inference Sequence**

**Sources:** [src/tool/edit_rgba_image.py:73-79]()

### Inference Steps

#### 1. Transform and Batch Preparation
```python
input_images = rmbg_transforms(edited_image).unsqueeze(0).to(device)
```
The edited RGB image is preprocessed using the transform pipeline, then a batch dimension is added via `.unsqueeze(0)` to create shape `[1, 3, 1024, 1024]`, and the tensor is moved to the appropriate device.

**Sources:** [src/tool/edit_rgba_image.py:73]()

#### 2. Model Forward Pass
```python
with torch.no_grad():
    preds = rmbg_model(input_images)[-1].sigmoid().cpu()
```
The model performs inference within a `torch.no_grad()` context to disable gradient computation. The output is a list of predictions, where `[-1]` selects the final output. A sigmoid activation converts logits to probabilities in the range [0, 1], then the result is moved to CPU.

**Sources:** [src/tool/edit_rgba_image.py:74-75]()

#### 3. Post-processing
```python
pred = preds[0].squeeze()
pred_pil = transforms.ToPILImage()(pred)
mask = pred_pil.resize(edited_image.size)
```
The batch dimension is removed with `[0].squeeze()`, the tensor is converted to a PIL Image, and the mask is resized to match the original edited image dimensions.

**Sources:** [src/tool/edit_rgba_image.py:76-78]()

---

## Alpha Mask Application

After generating the alpha mask, it is applied to the edited RGB image to create an RGBA image with transparency:

```mermaid
graph LR
    EditedRGB["edited_image<br/>RGB Image<br/>From QwenImageEditPlusPipeline"]
    AlphaMask["mask<br/>Grayscale PIL Image<br/>Values: 0-255"]
    PutAlpha["edited_image.putalpha(mask)"]
    OutputRGBA["edited_image<br/>RGBA Image<br/>With transparency"]
    
    EditedRGB --> PutAlpha
    AlphaMask --> PutAlpha
    PutAlpha --> OutputRGBA
```
**Diagram: Alpha Mask Application Process**

The `.putalpha()` method replaces or adds an alpha channel to the RGB image. The mask values determine pixel opacity:
- **255 (white)**: Fully opaque - pixel is part of foreground
- **0 (black)**: Fully transparent - pixel is background
- **1-254 (gray)**: Partially transparent - anti-aliasing and smooth edges

**Sources:** [src/tool/edit_rgba_image.py:79]()

---

## Integration in Editing Workflow

RMBG-2.0 is integrated into the `infer()` function as the final processing stage:

```mermaid
flowchart TB
    Start["infer() Function Entry"]
    Blend["blend_with_green_bg()<br/>Composite RGBA on green"]
    EditPipe["QwenImageEditPlusPipeline<br/>Generate edited RGB"]
    
    subgraph RMBG["RMBG-2.0 Processing"]
        Transform["Apply rmbg_transforms<br/>Resize + ToTensor + Normalize"]
        Inference["Model forward pass<br/>with torch.no_grad()"]
        Extract["Extract and process mask<br/>sigmoid() + squeeze() + resize()"]
    end
    
    Apply["edited_image.putalpha(mask)<br/>Apply alpha channel"]
    Return["Return (edited_image, seed)"]
    
    Start --> Blend
    Blend --> EditPipe
    EditPipe --> Transform
    Transform --> Inference
    Inference --> Extract
    Extract --> Apply
    Apply --> Return
```
**Diagram: RMBG-2.0 Integration in infer() Function**

The RMBG-2.0 processing occurs in lines 73-79 of the `infer()` function, immediately after the `QwenImageEditPlusPipeline` generates the edited RGB image (line 62-70) and before the final return statement (line 81).

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

---

## Technical Specifications

### Model Characteristics

| Property | Value | Notes |
|----------|-------|-------|
| Model Type | Image Segmentation | Binary foreground/background classification |
| Architecture | `AutoModelForImageSegmentation` | Transformer-based segmentation model |
| Input Resolution | 1024×1024 | Fixed resolution requirement |
| Input Format | RGB tensor, normalized | ImageNet normalization statistics |
| Output Format | Single-channel probability map | Values in [0, 1] after sigmoid |
| Inference Context | `torch.no_grad()` | Disables gradient computation for efficiency |

**Sources:** [src/tool/edit_rgba_image.py:17-22, 73-75]()

### Variable Names and Code References

| Variable | Type | Purpose | Location |
|----------|------|---------|----------|
| `rmbg_model` | `AutoModelForImageSegmentation` | Loaded RMBG-2.0 model instance | [src/tool/edit_rgba_image.py:17]() |
| `rmbg_transforms` | `transforms.Compose` | Preprocessing pipeline | [src/tool/edit_rgba_image.py:18-22]() |
| `input_images` | `torch.Tensor` | Preprocessed input batch `[1, 3, 1024, 1024]` | [src/tool/edit_rgba_image.py:73]() |
| `preds` | `torch.Tensor` | Raw model output probabilities | [src/tool/edit_rgba_image.py:75]() |
| `pred` | `torch.Tensor` | Single prediction `[1024, 1024]` | [src/tool/edit_rgba_image.py:76]() |
| `pred_pil` | `PIL.Image` | Mask as PIL Image | [src/tool/edit_rgba_image.py:77]() |
| `mask` | `PIL.Image` | Resized alpha mask | [src/tool/edit_rgba_image.py:78]() |

**Sources:** [src/tool/edit_rgba_image.py:17-79]()

---

## Performance Considerations

### Memory Usage
- The model operates on fixed 1024×1024 resolution, regardless of input size
- Using `bfloat16` reduces memory consumption compared to `float32`
- The `.cpu()` call (line 75) moves predictions to CPU immediately to free GPU memory

### Inference Speed
- `torch.no_grad()` context disables autograd engine, reducing memory and computation
- Model runs in `.eval()` mode, disabling dropout and batch normalization updates
- Single forward pass per image with no iterative refinement

### Device Configuration
The model automatically selects the appropriate device:
```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```
This ensures the model can run on systems without GPU acceleration, albeit more slowly.

**Sources:** [src/tool/edit_rgba_image.py:13, 17, 74-75]()

---

## Summary

RMBG-2.0 serves as the transparency restoration mechanism in the layer editing pipeline. After the QwenImageEditPlusPipeline generates an edited RGB image, RMBG-2.0 analyzes the image to determine which pixels belong to the foreground subject and generates an alpha mask accordingly. This two-stage approach (generation + background removal) ensures edited layers maintain the RGBA format required for the layered decomposition system.

The model's preprocessing requirements (1024×1024 resolution, ImageNet normalization) and inference pipeline (sigmoid activation, CPU transfer, resizing) are fully integrated into the `infer()` function, making background removal automatic and transparent to users of the editing interface.

**Sources:** [src/tool/edit_rgba_image.py:17-22, 73-79]()

---

# Page: Complete Editing Workflow

# Complete Editing Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

This document describes the end-to-end workflow for editing individual RGBA layers produced by the decomposition system. The workflow combines two distinct AI models—`QwenImageEditPlusPipeline` for text-guided image generation and `RMBG-2.0` for background removal—to enable semantic layer modifications while preserving transparency.

For details on the individual models, see [QwenImageEditPlusPipeline](#6.1) and [RMBG-2.0 Background Removal](#6.2). For the web interface that implements this workflow, see [Editing Web Interface](#4.3).

**Sources:** [src/tool/edit_rgba_image.py:1-160]()

## Workflow Overview

The complete editing workflow consists of four sequential stages:

| Stage | Operation | Purpose | Code Location |
|-------|-----------|---------|---------------|
| 1 | Green Background Blending | Composite RGBA layer onto solid green background for model compatibility | [src/tool/edit_rgba_image.py:27-31]() |
| 2 | Image Generation | Apply text-guided edits using `QwenImageEditPlusPipeline` | [src/tool/edit_rgba_image.py:62-70]() |
| 3 | Background Removal | Generate alpha mask using `RMBG-2.0` model | [src/tool/edit_rgba_image.py:73-79]() |
| 4 | Alpha Mask Application | Apply mask to restore transparency in edited image | [src/tool/edit_rgba_image.py:79]() |

The workflow is orchestrated by the `infer()` function which accepts an RGBA image and text prompt, then outputs a new RGBA image with the requested edits applied.

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Workflow Architecture Diagram

```mermaid
graph TB
    Input["User Input<br/>RGBA Layer Image<br/>+ Text Prompt"]
    
    Stage1["Stage 1:<br/>blend_with_green_bg()"]
    GreenBG["RGB Image<br/>(green background)"]
    
    Stage2["Stage 2:<br/>QwenImageEditPlusPipeline"]
    EditedRGB["Edited RGB Image"]
    
    Stage3["Stage 3:<br/>RMBG-2.0 Model<br/>rmbg_transforms + forward()"]
    AlphaMask["Alpha Mask<br/>(grayscale)"]
    
    Stage4["Stage 4:<br/>putalpha()"]
    Output["Output:<br/>Edited RGBA Layer"]
    
    Input --> Stage1
    Stage1 --> GreenBG
    GreenBG --> Stage2
    Stage2 --> EditedRGB
    EditedRGB --> Stage3
    EditedRGB --> Stage4
    Stage3 --> AlphaMask
    AlphaMask --> Stage4
    Stage4 --> Output
```

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Stage 1: Green Background Blending

The first stage composites the input RGBA layer onto a solid green background using `blend_with_green_bg()`. This is necessary because `QwenImageEditPlusPipeline` expects RGB images without transparency.

### Implementation

The function creates a green RGB canvas `(30, 215, 96)` and uses PIL's `Image.alpha_composite()` to blend the RGBA layer, respecting the alpha channel:

```python
def blend_with_green_bg(input_img):
    bg = Image.new("RGB", input_img.size, (30, 215, 96)).convert("RGBA")
    input_rgba = input_img.convert("RGBA")
    blended = Image.alpha_composite(bg, input_rgba).convert("RGB")
    return blended
```

**Key Operations:**
- Creates solid green background at original image dimensions
- Performs alpha-aware compositing
- Converts final result to RGB (no alpha channel)

The green color `(30, 215, 96)` is chosen to be visually distinct, making it easier for the background removal model to separate the foreground object from the background in the next stages.

**Sources:** [src/tool/edit_rgba_image.py:27-31](), [src/tool/edit_rgba_image.py:59]()

## Stage 2: Image Generation

The blended RGB image is passed to `QwenImageEditPlusPipeline` along with the user's text prompt to generate the edited version.

### Pipeline Invocation

```python
edited_image = pipe(
    image,
    prompt=prompt,
    negative_prompt=negative_prompt,
    num_inference_steps=num_inference_steps,
    generator=generator,
    true_cfg_scale=true_guidance_scale,
    num_images_per_prompt=1
).images[0]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | PIL.Image | - | Green-blended RGB image from Stage 1 |
| `prompt` | str | - | Text description of desired edit |
| `negative_prompt` | str | `" "` | Hardcoded to single space |
| `num_inference_steps` | int | `50` | Number of denoising steps |
| `true_cfg_scale` | float | `4.0` | Guidance scale for edit strength |
| `generator` | torch.Generator | - | Seeded RNG for reproducibility |

The pipeline outputs an RGB image with the requested edits applied, but the green background is still present and must be removed.

**Sources:** [src/tool/edit_rgba_image.py:62-70](), [src/tool/edit_rgba_image.py:39-40](), [src/tool/edit_rgba_image.py:125-139]()

## Stage 3: Background Removal

The edited RGB image is processed through `RMBG-2.0` to generate an alpha mask that isolates the foreground object from the background.

### Preprocessing Transform

The image undergoes a series of transformations defined at model initialization:

```python
rmbg_transforms = transforms.Compose([
    transforms.Resize((1024, 1024)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])
```

**Transform Stages:**
1. Resize to `1024x1024` (required input size for RMBG-2.0)
2. Convert to torch tensor `[C, H, W]`
3. Normalize using ImageNet statistics

### Model Inference

```python
input_images = rmbg_transforms(edited_image).unsqueeze(0).to(device)
with torch.no_grad():
    preds = rmbg_model(input_images)[-1].sigmoid().cpu()
pred = preds[0].squeeze()
pred_pil = transforms.ToPILImage()(pred)
mask = pred_pil.resize(edited_image.size)
```

**Key Steps:**
- Add batch dimension with `unsqueeze(0)`
- Run inference in `no_grad()` context for efficiency
- Take final output `[-1]` from model's multi-scale predictions
- Apply sigmoid activation to get probability map `[0, 1]`
- Convert tensor back to PIL Image
- Resize mask to match original edited image dimensions

The resulting `mask` is a grayscale image where white pixels indicate foreground and black pixels indicate background.

**Sources:** [src/tool/edit_rgba_image.py:73-78](), [src/tool/edit_rgba_image.py:18-22](), [src/tool/edit_rgba_image.py:17]()

## Stage 4: Alpha Mask Application

The final stage applies the generated mask as the alpha channel of the edited RGB image, restoring transparency:

```python
edited_image.putalpha(mask)
```

The `putalpha()` method replaces or adds an alpha channel to the RGB image, where the mask's grayscale values directly determine opacity (255 = fully opaque, 0 = fully transparent).

The resulting RGBA image can now be used in the layered composition system, compatible with the original decomposed layers.

**Sources:** [src/tool/edit_rgba_image.py:79]()

## Complete Data Flow Through `infer()` Function

```mermaid
sequenceDiagram
    participant User
    participant infer as "infer()"
    participant blend as "blend_with_green_bg()"
    participant pipe as "QwenImageEditPlusPipeline"
    participant rmbg_trans as "rmbg_transforms"
    participant rmbg as "rmbg_model"
    participant pil as "PIL.Image"
    
    User->>infer: RGBA image + prompt + params
    
    Note over infer: Stage 1: Background Blending
    infer->>blend: input RGBA image
    blend->>pil: Create green RGB background
    blend->>pil: alpha_composite()
    pil-->>blend: RGB image
    blend-->>infer: Green-blended RGB
    
    Note over infer: Stage 2: Generation
    infer->>pipe: RGB image + prompt + config
    pipe-->>infer: Edited RGB image
    
    Note over infer: Stage 3: Background Removal
    infer->>rmbg_trans: Edited RGB image
    rmbg_trans-->>infer: Normalized tensor [1, 3, 1024, 1024]
    infer->>rmbg: Transformed tensor
    rmbg-->>infer: Alpha predictions (sigmoid)
    infer->>pil: Convert tensor to PIL
    pil-->>infer: Grayscale mask
    infer->>pil: Resize mask to original size
    
    Note over infer: Stage 4: Alpha Application
    infer->>pil: edited_image.putalpha(mask)
    
    infer-->>User: Edited RGBA layer + seed
```

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

## Implementation Details

### Device and Dtype Configuration

The workflow uses consistent device and dtype settings across all models:

```python
dtype = torch.bfloat16
device = "cuda" if torch.cuda.is_available() else "cpu"
```

Both `QwenImageEditPlusPipeline` and `RMBG-2.0` are loaded with:
- `torch_dtype=dtype` for memory efficiency
- `.to(device)` for GPU acceleration when available
- `.eval()` mode for inference (RMBG-2.0 only)

**Sources:** [src/tool/edit_rgba_image.py:12-17]()

### Seed Management

The workflow supports reproducible generation through seed control:

```python
if randomize_seed:
    seed = random.randint(0, MAX_SEED)

generator = torch.Generator(device=device).manual_seed(seed)
```

The `generator` is passed to `QwenImageEditPlusPipeline` to ensure identical outputs for the same seed, input, and parameters. The seed is returned to the user alongside the edited image.

**Sources:** [src/tool/edit_rgba_image.py:49-53](), [src/tool/edit_rgba_image.py:25]()

### Negative Prompt Handling

The workflow uses a hardcoded negative prompt of a single space:

```python
negative_prompt = " "
```

This minimal negative prompt allows the model to focus on the positive prompt without restricting specific attributes or styles.

**Sources:** [src/tool/edit_rgba_image.py:47]()

## Code Entity Mapping

The following table maps conceptual workflow stages to concrete code entities:

| Concept | Code Entity | File Location |
|---------|-------------|---------------|
| Main Orchestrator | `infer()` function | [src/tool/edit_rgba_image.py:34-81]() |
| Background Blending | `blend_with_green_bg()` function | [src/tool/edit_rgba_image.py:27-31]() |
| Image Generation | `pipe` (QwenImageEditPlusPipeline instance) | [src/tool/edit_rgba_image.py:16]() |
| Background Removal Preprocessing | `rmbg_transforms` (torchvision.transforms.Compose) | [src/tool/edit_rgba_image.py:18-22]() |
| Background Removal Model | `rmbg_model` (AutoModelForImageSegmentation) | [src/tool/edit_rgba_image.py:17]() |
| Alpha Application | `PIL.Image.putalpha()` method | [src/tool/edit_rgba_image.py:79]() |
| Seed Constant | `MAX_SEED` | [src/tool/edit_rgba_image.py:25]() |

**Sources:** [src/tool/edit_rgba_image.py:1-160]()

## Performance Considerations

### Memory Usage

The workflow maintains multiple full-resolution images in memory simultaneously:
- Original RGBA input
- Green-blended RGB
- Edited RGB output
- Normalized tensor `[1, 3, 1024, 1024]` for RMBG-2.0
- Alpha mask at multiple resolutions

Peak memory occurs during RMBG-2.0 inference when both the edited image and its 1024x1024 tensor representation exist.

### Computational Cost

| Operation | Relative Cost | Parallelizable |
|-----------|---------------|----------------|
| Green Background Blending | Low (CPU) | No |
| QwenImageEditPlusPipeline | High (GPU) | Batch |
| RMBG-2.0 Transform | Low (CPU) | No |
| RMBG-2.0 Inference | Medium (GPU) | Batch |
| Alpha Application | Low (CPU) | No |

The inference steps parameter (`num_inference_steps`) for `QwenImageEditPlusPipeline` has the largest impact on total execution time, typically ranging from 20-50 steps.

**Sources:** [src/tool/edit_rgba_image.py:12-22](), [src/tool/edit_rgba_image.py:66]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This document provides comprehensive technical documentation of the Qwen-Image-Layered system architecture, including dependency relationships, model initialization patterns, device configurations, and data processing pipelines. It describes the low-level technical implementation details required for understanding, extending, or debugging the system.

For high-level system concepts and decomposition strategies, see [Core Concepts](#3). For model parameter tuning and configuration, see [Input Parameters Reference](#5.2). For data transformation specifics in the context of user workflows, see [Data Processing Pipelines](#7.3).

## System Component Architecture

The system consists of three primary applications built on shared infrastructure. Each application loads specialized machine learning models and provides distinct functionality through a common Gradio-based interface pattern.

```mermaid
graph TB
    subgraph "Foundation Libraries"
        torch["torch<br/>(PyTorch)"]
        transformers["transformers ≥4.51.3<br/>(Qwen2.5-VL support)"]
        diffusers["diffusers<br/>(from GitHub)"]
    end
    
    subgraph "Utility Libraries"
        PIL["PIL (Pillow)"]
        gradio["gradio"]
        pptx["python-pptx"]
        numpy["numpy"]
        torchvision["torchvision.transforms"]
    end
    
    subgraph "Core ML Models"
        QwenLayered["QwenImageLayeredPipeline<br/>from diffusers"]
        QwenEdit["QwenImageEditPlusPipeline<br/>from diffusers"]
        RMBG["AutoModelForImageSegmentation<br/>from transformers"]
    end
    
    subgraph "Application Layer"
        AppPy["src/app.py<br/>Decomposition Interface"]
        EditPy["src/tool/edit_rgba_image.py<br/>Editing Interface"]
        DirectAPI["Direct Python API<br/>QwenImageLayeredPipeline"]
    end
    
    subgraph "Model Repositories"
        HF1["Qwen/Qwen-Image-Layered"]
        HF2["Qwen/Qwen-Image-Edit-2509"]
        HF3["briaai/RMBG-2.0"]
    end
    
    torch --> QwenLayered
    torch --> QwenEdit
    torch --> RMBG
    transformers --> QwenLayered
    transformers --> QwenEdit
    transformers --> RMBG
    diffusers --> QwenLayered
    diffusers --> QwenEdit
    
    QwenLayered --> AppPy
    QwenLayered --> DirectAPI
    QwenEdit --> EditPy
    RMBG --> EditPy
    
    PIL --> AppPy
    PIL --> EditPy
    gradio --> AppPy
    gradio --> EditPy
    pptx --> AppPy
    numpy --> EditPy
    torchvision --> EditPy
    
    HF1 -.->|"from_pretrained()"| QwenLayered
    HF2 -.->|"from_pretrained()"| QwenEdit
    HF3 -.->|"from_pretrained()"| RMBG
```

**System Architecture**: The system is built on a three-tier architecture. The foundation layer consists of PyTorch, transformers (version 4.51.3 or higher for Qwen2.5-VL support), and diffusers (installed from GitHub). The model layer instantiates three specialized pipelines from HuggingFace repositories. The application layer provides three access patterns: a decomposition web UI, an editing web UI, and direct programmatic API access.

**Sources**: [README.md:25-31](), [src/app.py:1-16](), [src/tool/edit_rgba_image.py:1-22]()

## Model Loading and Initialization

The system follows a consistent pattern for loading and configuring machine learning models. All models are loaded using the `from_pretrained()` method and configured for GPU execution with bfloat16 precision.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Factory as "from_pretrained()"
    participant HF as "HuggingFace Hub"
    participant Model as "Model Instance"
    participant Device as "CUDA Device"
    
    App->>Factory: "QwenImageLayeredPipeline.from_pretrained('Qwen/Qwen-Image-Layered')"
    Factory->>HF: "Download model weights"
    HF-->>Factory: "Model checkpoint"
    Factory-->>Model: "Instantiate pipeline"
    App->>Model: ".to('cuda', torch.bfloat16)"
    Model->>Device: "Transfer weights"
    Device-->>Model: "Ready"
    App->>Model: ".set_progress_bar_config(disable=None)"
    Model-->>App: "Pipeline ready for inference"
```

**Model Initialization Flow**: Models are loaded from HuggingFace Hub repositories using the factory pattern. After instantiation, models are transferred to CUDA devices and configured for bfloat16 precision to balance memory efficiency and numerical stability.

**Sources**: [src/app.py:14-16](), [README.md:39-41]()

### QwenImageLayeredPipeline Initialization

The decomposition pipeline is initialized in both the web interface and direct API usage scenarios:

```mermaid
graph LR
    Start["Application Start"]
    Load["QwenImageLayeredPipeline.from_pretrained()"]
    Repo["'Qwen/Qwen-Image-Layered'"]
    Device["pipeline.to('cuda', torch.bfloat16)"]
    Config["pipeline.set_progress_bar_config(disable=None)"]
    Ready["Ready for Inference"]
    
    Start --> Load
    Load --> Repo
    Repo --> Device
    Device --> Config
    Config --> Ready
```

The pipeline is loaded once at module initialization and reused across multiple inference requests:

| Step | Code Location | Configuration |
|------|---------------|---------------|
| Pipeline Creation | [src/app.py:14]() | `QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")` |
| Device Assignment | [src/app.py:15]() | `.to("cuda", torch.bfloat16)` |
| Progress Bar Config | [src/app.py:16]() | `.set_progress_bar_config(disable=None)` |

**Sources**: [src/app.py:14-16](), [README.md:34-62]()

### QwenImageEditPlusPipeline and RMBG-2.0 Initialization

The editing application loads two models: the editing pipeline and the background removal model:

```mermaid
graph TB
    Start["src/tool/edit_rgba_image.py Start"]
    
    subgraph "Device Configuration"
        DType["dtype = torch.bfloat16"]
        DeviceCheck["device = 'cuda' if torch.cuda.is_available() else 'cpu'"]
    end
    
    subgraph "Edit Pipeline"
        LoadEdit["QwenImageEditPlusPipeline.from_pretrained()"]
        RepoEdit["'Qwen/Qwen-Image-Edit-2509'"]
        ConfigEdit["torch_dtype=dtype"]
        DeviceEdit[".to(device)"]
    end
    
    subgraph "Background Removal"
        LoadRMBG["AutoModelForImageSegmentation.from_pretrained()"]
        RepoRMBG["'briaai/RMBG-2.0'"]
        EvalRMBG[".eval()"]
        DeviceRMBG[".to(device)"]
    end
    
    subgraph "RMBG Transforms"
        Transform["torchvision.transforms.Compose()"]
        Resize["Resize((1024, 1024))"]
        ToTensor["ToTensor()"]
        Normalize["Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])"]
    end
    
    Start --> DType
    Start --> DeviceCheck
    
    DType --> LoadEdit
    DeviceCheck --> LoadEdit
    LoadEdit --> RepoEdit
    RepoEdit --> ConfigEdit
    ConfigEdit --> DeviceEdit
    
    DeviceCheck --> LoadRMBG
    LoadRMBG --> RepoRMBG
    RepoRMBG --> EvalRMBG
    EvalRMBG --> DeviceRMBG
    
    Start --> Transform
    Transform --> Resize
    Resize --> ToTensor
    ToTensor --> Normalize
```

**Dual Model Configuration**: The editing system loads two models at initialization. The `QwenImageEditPlusPipeline` handles image generation, while `AutoModelForImageSegmentation` (RMBG-2.0) generates alpha masks. The RMBG model is placed in evaluation mode and requires preprocessing transforms.

| Component | Code Location | Configuration Details |
|-----------|---------------|----------------------|
| Dtype Configuration | [src/tool/edit_rgba_image.py:12]() | `torch.bfloat16` |
| Device Selection | [src/tool/edit_rgba_image.py:13]() | `"cuda" if torch.cuda.is_available() else "cpu"` |
| Edit Pipeline | [src/tool/edit_rgba_image.py:16]() | `QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2509", torch_dtype=dtype).to(device)` |
| RMBG Model | [src/tool/edit_rgba_image.py:17]() | `AutoModelForImageSegmentation.from_pretrained('briaai/RMBG-2.0', trust_remote_code=True).eval().to(device)` |
| RMBG Transforms | [src/tool/edit_rgba_image.py:18-22]() | Resize to 1024x1024, ToTensor, ImageNet normalization |

**Sources**: [src/tool/edit_rgba_image.py:12-22]()

## Processing Pipeline Architecture

The system implements two distinct processing pipelines with different data flow patterns and transformation sequences.

### Decomposition Pipeline Data Flow

```mermaid
flowchart TD
    Input["Input: PIL.Image or numpy.ndarray or str path"]
    
    subgraph "infer() Function (src/app.py:47-91)"
        TypeCheck["Type checking and conversion"]
        Convert["Convert to RGBA<br/>image.convert('RGB').convert('RGBA')"]
        BuildInputs["Build inputs dict:<br/>- image: pil_image<br/>- generator: torch.Generator<br/>- true_cfg_scale<br/>- prompt<br/>- negative_prompt<br/>- num_inference_steps<br/>- layers<br/>- resolution: 640<br/>- cfg_normalize<br/>- use_en_prompt"]
    end
    
    subgraph "QwenImageLayeredPipeline.__call__()"
        InferenceMode["torch.inference_mode()"]
        Pipeline["pipeline(**inputs)"]
        OutputImages["output.images[0]"]
    end
    
    Output["Output: List[PIL.Image] (N RGBA layers)"]
    
    Input --> TypeCheck
    TypeCheck --> Convert
    Convert --> BuildInputs
    BuildInputs --> InferenceMode
    InferenceMode --> Pipeline
    Pipeline --> OutputImages
    OutputImages --> Output
```

**Decomposition Data Flow**: The `infer()` function in `src/app.py` handles input normalization, converting various input types (file paths, PIL Images, numpy arrays) to RGBA PIL Images. The pipeline is invoked within a `torch.inference_mode()` context for memory efficiency. The output is a list of RGBA PIL Images representing decomposed layers.

| Stage | Function/Method | Input Type | Output Type |
|-------|----------------|------------|-------------|
| Input Handling | [src/app.py:61-71]() | str, PIL.Image, or np.ndarray | PIL.Image (RGBA) |
| Parameter Packaging | [src/app.py:73-85]() | PIL.Image + config dict | Dict of pipeline inputs |
| Inference | [src/app.py:87-89]() | Pipeline inputs | List[PIL.Image] (N layers) |

**Sources**: [src/app.py:47-91]()

### Editing Pipeline Data Flow

The editing pipeline implements a more complex multi-stage process combining image generation and background removal:

```mermaid
flowchart TB
    Input["Input: PIL.Image (RGBA) + prompt"]
    
    subgraph "infer() Function (src/tool/edit_rgba_image.py:34-81)"
        SeedHandle["Handle seed randomization"]
        Generator["torch.Generator(device).manual_seed(seed)"]
        
        subgraph "Stage 1: Blending"
            BlendFunc["blend_with_green_bg(image)"]
            CreateBG["Image.new('RGB', size, (30, 215, 96))"]
            AlphaComp["Image.alpha_composite(bg, input_rgba)"]
            ToRGB["Convert('RGB')"]
        end
        
        subgraph "Stage 2: Edit Generation"
            CallPipe["pipe(image, prompt, negative_prompt, num_inference_steps, generator, true_cfg_scale, num_images_per_prompt)"]
            EditedRGB["edited_image = .images[0]"]
        end
        
        subgraph "Stage 3: Background Removal"
            Transform["rmbg_transforms(edited_image)"]
            Unsqueeze[".unsqueeze(0).to(device)"]
            RMBGInfer["rmbg_model(input_images)"]
            Sigmoid["[-1].sigmoid().cpu()"]
            ToMask["transforms.ToPILImage()(pred)"]
            ResizeMask["mask.resize(edited_image.size)"]
        end
        
        subgraph "Stage 4: Alpha Application"
            PutAlpha["edited_image.putalpha(mask)"]
        end
    end
    
    Output["Output: PIL.Image (RGBA edited layer)"]
    
    Input --> SeedHandle
    SeedHandle --> Generator
    Generator --> BlendFunc
    BlendFunc --> CreateBG
    CreateBG --> AlphaComp
    AlphaComp --> ToRGB
    ToRGB --> CallPipe
    CallPipe --> EditedRGB
    EditedRGB --> Transform
    Transform --> Unsqueeze
    Unsqueeze --> RMBGInfer
    RMBGInfer --> Sigmoid
    Sigmoid --> ToMask
    ToMask --> ResizeMask
    ResizeMask --> PutAlpha
    PutAlpha --> Output
```

**Multi-Stage Editing Pipeline**: The editing workflow consists of four sequential stages. First, the input RGBA layer is composited onto a green background (RGB 30, 215, 96) to provide visual context. Second, the `QwenImageEditPlusPipeline` generates an edited RGB image. Third, the RMBG-2.0 model processes the edited image through preprocessing transforms (resize to 1024x1024, normalize with ImageNet statistics) and generates an alpha mask. Fourth, the mask is applied to the edited RGB image to produce the final RGBA output.

| Stage | Code Location | Transforms |
|-------|---------------|------------|
| Green Background Blending | [src/tool/edit_rgba_image.py:27-31](), [src/tool/edit_rgba_image.py:59]() | RGBA → composite on RGB(30,215,96) → RGB |
| Image Generation | [src/tool/edit_rgba_image.py:62-70]() | RGB + prompt → RGB (edited) |
| RMBG Preprocessing | [src/tool/edit_rgba_image.py:73]() | Resize(1024,1024), ToTensor, Normalize([0.485,0.456,0.406], [0.229,0.224,0.225]) |
| Alpha Mask Generation | [src/tool/edit_rgba_image.py:74-76]() | Normalized tensor → sigmoid prediction → PIL mask |
| Mask Resizing | [src/tool/edit_rgba_image.py:78]() | Mask resized to edited_image.size |
| Alpha Application | [src/tool/edit_rgba_image.py:79]() | RGB.putalpha(mask) → RGBA |

**Sources**: [src/tool/edit_rgba_image.py:27-81]()

## Device and Dtype Configuration

The system uses consistent hardware acceleration and precision configurations across all components:

```mermaid
graph TB
    subgraph "Configuration Pattern"
        DtypeChoice["dtype = torch.bfloat16"]
        DeviceChoice["device = 'cuda' (app.py)<br/>device = 'cuda' if available else 'cpu' (edit_rgba_image.py)"]
    end
    
    subgraph "Model Assignment"
        PipelineLoad["pipeline.from_pretrained(model_id)"]
        ToDevice[".to(device, dtype)"]
        ModelReady["Model on GPU with bfloat16"]
    end
    
    subgraph "Runtime Configuration"
        Generator["torch.Generator(device=device).manual_seed(seed)"]
        InferMode["torch.inference_mode()"]
        NoGrad["torch.no_grad() (RMBG)"]
    end
    
    DtypeChoice --> ToDevice
    DeviceChoice --> ToDevice
    PipelineLoad --> ToDevice
    ToDevice --> ModelReady
    
    ModelReady --> Generator
    ModelReady --> InferMode
    ModelReady --> NoGrad
```

**Hardware Configuration**: All models use `torch.bfloat16` dtype for reduced memory footprint while maintaining numerical stability. The decomposition application assumes CUDA availability, while the editing application includes a fallback to CPU. Random number generators are device-aware. Inference operations are executed within `torch.inference_mode()` or `torch.no_grad()` contexts to disable gradient computation.

| Configuration | Decomposition (app.py) | Editing (edit_rgba_image.py) |
|---------------|------------------------|------------------------------|
| Dtype | `torch.bfloat16` [src/app.py:15]() | `torch.bfloat16` [src/tool/edit_rgba_image.py:12]() |
| Device | `"cuda"` [src/app.py:15]() | `"cuda" if torch.cuda.is_available() else "cpu"` [src/tool/edit_rgba_image.py:13]() |
| Generator Device | `torch.Generator(device='cuda')` [src/app.py:75]() | `torch.Generator(device=device)` [src/tool/edit_rgba_image.py:53]() |
| Inference Context | `torch.inference_mode()` [src/app.py:87]() | `torch.no_grad()` [src/tool/edit_rgba_image.py:74]() |

**Sources**: [src/app.py:15](), [src/app.py:75](), [src/app.py:87](), [src/tool/edit_rgba_image.py:12-13](), [src/tool/edit_rgba_image.py:53](), [src/tool/edit_rgba_image.py:74]()

## Export and Utility Infrastructure

The system includes utility functions for exporting and manipulating layer data:

### PowerPoint Export Pipeline

```mermaid
flowchart LR
    GalleryData["Gallery: List of (image_path, caption) tuples"]
    
    subgraph "export_gallery() (src/app.py:41-45)"
        Extract["Extract paths: [e[0] for e in images]"]
    end
    
    subgraph "imagelist_to_pptx() (src/app.py:18-39)"
        GetSize["Read first image size<br/>img_width_px, img_height_px"]
        PxToEmu["px_to_emu() conversion<br/>px/96*914400"]
        CreatePres["pptx.Presentation()"]
        SetDims["prs.slide_width, prs.slide_height"]
        AddSlide["prs.slides.add_slide(layout[6])"]
        AddPics["slide.shapes.add_picture() for each layer"]
        SaveTemp["Save to tempfile.NamedTemporaryFile()"]
    end
    
    Output["Download: .pptx file"]
    
    GalleryData --> Extract
    Extract --> GetSize
    GetSize --> PxToEmu
    PxToEmu --> CreatePres
    CreatePres --> SetDims
    SetDims --> AddSlide
    AddSlide --> AddPics
    AddPics --> SaveTemp
    SaveTemp --> Output
```

**PPTX Export Architecture**: The `export_gallery()` function extracts image paths from Gradio gallery data and passes them to `imagelist_to_pptx()`. This function reads the first image dimensions, converts pixels to EMUs (English Metric Units) using the formula `(px / 96) * 914400`, creates a presentation with matching slide dimensions, and adds all layers as stacked images on a single slide. The result is saved to a temporary file for download.

**Sources**: [src/app.py:18-45]()

### Image Type Conversion

The decomposition `infer()` function handles multiple input types through a normalization process:

| Input Type | Handling Code | Conversion Steps |
|------------|---------------|------------------|
| `list` | [src/app.py:61-62]() | Extract first element: `input_image[0]` |
| `str` (file path) | [src/app.py:64-65]() | `Image.open(input_image).convert("RGB").convert("RGBA")` |
| `PIL.Image` | [src/app.py:66-67]() | `input_image.convert("RGB").convert("RGBA")` |
| `np.ndarray` | [src/app.py:68-69]() | `Image.fromarray(input_image).convert("RGB").convert("RGBA")` |

The double conversion (`.convert("RGB").convert("RGBA")`) ensures consistent RGBA format by first removing any existing alpha channel, then adding a new opaque alpha channel.

**Sources**: [src/app.py:61-71]()

## Dependency Version Requirements

The system has specific version requirements for compatibility:

| Package | Version Requirement | Reason |
|---------|---------------------|--------|
| `transformers` | ≥ 4.51.3 | Qwen2.5-VL model support |
| `diffusers` | GitHub HEAD | Custom pipeline classes (`QwenImageLayeredPipeline`, `QwenImageEditPlusPipeline`) |
| `python-pptx` | Any | PowerPoint export functionality |
| `torch` | CUDA-enabled | GPU acceleration required |
| `torchvision` | Compatible with torch | Image transforms for RMBG preprocessing |
| `gradio` | Any | Web interface framework |

**Critical Dependencies**: The transformers version requirement (4.51.3+) is essential for Qwen2.5-VL model compatibility. The diffusers library must be installed from GitHub source as it contains custom pipeline implementations not yet released to PyPI.

**Sources**: [README.md:25-31]()

---

# Page: Dependencies and Tech Stack

# Dependencies and Tech Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This document provides a comprehensive reference for all technical dependencies required by the Qwen-Image-Layered system. It details the specific libraries, their versions, relationships, and how they are utilized by different system components. For information on how to install these dependencies, see [Installation and Dependencies](#2.1). For details on how models are initialized using these libraries, see [Model Initialization and Configuration](#7.2).

## Foundation Runtime and ML Frameworks

The system is built on PyTorch with GPU acceleration as the primary computational foundation. All model inference operations require CUDA-capable hardware with `torch.bfloat16` precision support.

### Python Runtime
- **Requirement**: Python 3.x (implied by library compatibility)
- **Role**: Base interpreter for all system components
- **Used by**: All modules

### PyTorch
- **Requirement**: PyTorch with CUDA support
- **Precision**: `torch.bfloat16` dtype required [src/app.py:15](), [src/tool/edit_rgba_image.py:12]()
- **Device**: CUDA device with fallback to CPU [src/tool/edit_rgba_image.py:13]()
- **Core components**:
  - `torch.Generator`: Reproducible random seed management [src/app.py:75](), [src/tool/edit_rgba_image.py:53]()
  - `torch.inference_mode()`: Context manager for inference optimization [src/app.py:87]()
  - `torch.no_grad()`: Gradient-free computation [src/tool/edit_rgba_image.py:74]()

Sources: [README.md:25-30](), [src/app.py:2,15](), [src/tool/edit_rgba_image.py:4,12-13]()

## Specialized ML Libraries

### Transformers Library
- **Requirement**: `transformers >= 4.51.3`
- **Critical Version Note**: Minimum version 4.51.3 required for Qwen2.5-VL model support [README.md:25]()
- **Purpose**: Foundation for vision-language model components
- **Key API Usage**:
  - `AutoModelForImageSegmentation`: RMBG-2.0 background removal model [src/tool/edit_rgba_image.py:8,17]()
  - Used internally by `QwenImageLayeredPipeline` and `QwenImageEditPlusPipeline`

### Diffusers Library
- **Requirement**: Latest version from GitHub repository
- **Installation**: `pip install git+https://github.com/huggingface/diffusers` [README.md:29]()
- **Purpose**: Core diffusion pipeline infrastructure
- **Key API Usage**:
  - `QwenImageLayeredPipeline`: Primary decomposition pipeline [src/app.py:1,14]()
  - `QwenImageEditPlusPipeline`: Layer editing pipeline [src/tool/edit_rgba_image.py:9,16]()
  - Both classes use `.from_pretrained()` method for model loading
  - `.to(device, dtype)` method for device placement [src/app.py:15](), [src/tool/edit_rgba_image.py:16]()

Sources: [README.md:28-29](), [src/app.py:1,14](), [src/tool/edit_rgba_image.py:9,16]()

## Image Processing and Computer Vision Libraries

### PIL (Pillow)
- **Purpose**: Core image I/O and manipulation
- **Key API Usage**:
  - `Image.open()`: Loading input images [src/app.py:65]()
  - `.convert("RGBA")`: Color space conversion [src/app.py:65,67,69]()
  - `Image.new()`: Background creation [src/tool/edit_rgba_image.py:28]()
  - `Image.alpha_composite()`: Alpha blending [src/tool/edit_rgba_image.py:30]()
  - `.putalpha()`: Alpha channel assignment [src/tool/edit_rgba_image.py:79]()
  - Handles all RGBA layer storage as PNG format

### Torchvision
- **Purpose**: Image preprocessing transforms for RMBG-2.0
- **Key API Usage**:
  - `transforms.Compose`: Transform pipeline builder [src/tool/edit_rgba_image.py:18]()
  - `transforms.Resize((1024, 1024))`: Fixed-size normalization [src/tool/edit_rgba_image.py:19]()
  - `transforms.ToTensor()`: Array to tensor conversion [src/tool/edit_rgba_image.py:20]()
  - `transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])`: ImageNet normalization [src/tool/edit_rgba_image.py:21]()
  - `transforms.ToPILImage()`: Tensor to PIL conversion [src/tool/edit_rgba_image.py:77]()

### NumPy
- **Purpose**: Numerical array operations and constants
- **Key API Usage**:
  - `np.iinfo(np.int32).max`: Maximum seed value constant [src/app.py:12](), [src/tool/edit_rgba_image.py:25]()
  - Array conversion for image data [src/app.py:69]()

Sources: [src/app.py:3,8](), [src/tool/edit_rgba_image.py:2,6-8,18-22]()

## UI Framework

### Gradio
- **Purpose**: Web-based user interface construction
- **Used by**: Both decomposition and editing interfaces
- **Key API Usage in Decomposition Interface** [src/app.py:6,111-213]():
  - `gr.Blocks()`: Main application container
  - `gr.Image(image_mode="RGBA")`: RGBA image upload widget
  - `gr.Gallery()`: Multi-image layer display
  - `gr.Slider()`: Numeric parameter inputs
  - `gr.Checkbox()`: Boolean parameter toggles
  - `gr.Button()`: Action triggers
  - `gr.File()`: PPTX download interface
  - `gr.Examples()`: Pre-loaded test image gallery

- **Key API Usage in Editing Interface** [src/tool/edit_rgba_image.py:1,94-159]():
  - `gr.Image(type="pil", image_mode="RGBA")`: RGBA layer input
  - `gr.Text()`: Edit prompt input
  - `gr.Progress(track_tqdm=True)`: Inference progress tracking
  - `gr.on()`: Event handler registration for multiple triggers

Sources: [src/app.py:6,111-213](), [src/tool/edit_rgba_image.py:1,94-159]()

## Utility Libraries

### python-pptx
- **Purpose**: PowerPoint file generation for layer export
- **Installation**: `pip install python-pptx` [README.md:30]()
- **Key API Usage** [src/app.py:4,18-39]():
  - `Presentation()`: Create new PPTX document
  - `.slide_width`, `.slide_height`: Canvas dimension configuration in EMU units
  - `.slides.add_slide()`: Slide creation with blank layout `[6]`
  - `.shapes.add_picture()`: Layer image insertion with precise positioning
  - `.save()`: File output

Sources: [README.md:30](), [src/app.py:4,18-39]()

## Dependency Hierarchy

The following diagram shows the technical dependency structure, mapping library relationships to specific code entities:

```mermaid
graph TB
    subgraph Foundation["Foundation Layer"]
        Python["Python Runtime"]
        PyTorch["torch<br/>torch.cuda<br/>torch.bfloat16<br/>torch.Generator<br/>torch.inference_mode"]
    end
    
    subgraph MLFrameworks["ML Framework Layer"]
        Transformers["transformers >= 4.51.3<br/>AutoModelForImageSegmentation"]
        Diffusers["diffusers (GitHub)<br/>QwenImageLayeredPipeline<br/>QwenImageEditPlusPipeline"]
    end
    
    subgraph ImageLib["Image Processing Layer"]
        PIL["PIL/Pillow<br/>Image.open<br/>Image.convert<br/>Image.alpha_composite"]
        Torchvision["torchvision<br/>transforms.Compose<br/>transforms.Resize<br/>transforms.Normalize"]
        NumPy["numpy<br/>np.iinfo<br/>array operations"]
    end
    
    subgraph UtilLayer["Utility Layer"]
        Gradio["gradio<br/>gr.Blocks<br/>gr.Image<br/>gr.Gallery<br/>gr.Examples"]
        PPTX["python-pptx<br/>Presentation<br/>add_picture"]
    end
    
    Python --> PyTorch
    Python --> Transformers
    Python --> Diffusers
    Python --> PIL
    Python --> Torchvision
    Python --> NumPy
    Python --> Gradio
    Python --> PPTX
    
    PyTorch --> Transformers
    PyTorch --> Diffusers
    PyTorch --> Torchvision
    
    Transformers -.->|"model support"| Diffusers
    
    style PyTorch fill:#f0f0f0,stroke:#333,stroke-width:3px
    style Transformers fill:#f0f0f0,stroke:#333,stroke-width:2px
    style Diffusers fill:#f0f0f0,stroke:#333,stroke-width:2px
```

Sources: [README.md:25-30](), [src/app.py:1-11](), [src/tool/edit_rgba_image.py:1-22]()

## Component-to-Dependency Mapping

This diagram maps system components to their specific dependency requirements, using actual code entity names:

```mermaid
graph LR
    subgraph DecompApp["src/app.py<br/>Decomposition Application"]
        AppMain["infer() function<br/>lines 47-91"]
        AppUI["Gradio UI<br/>lines 111-213"]
        AppExport["imagelist_to_pptx()<br/>lines 18-39"]
    end
    
    subgraph EditApp["src/tool/edit_rgba_image.py<br/>Editing Application"]
        EditMain["infer() function<br/>lines 34-81"]
        EditUI["Gradio UI<br/>lines 94-159"]
        EditBlend["blend_with_green_bg()<br/>lines 27-31"]
    end
    
    subgraph Deps["Dependencies"]
        DiffusersLib["diffusers<br/>QwenImageLayeredPipeline<br/>QwenImageEditPlusPipeline"]
        TransformersLib["transformers<br/>AutoModelForImageSegmentation"]
        TorchLib["torch + torch.cuda<br/>bfloat16 + Generator"]
        PILLib["PIL<br/>Image operations"]
        GradioLib["gradio<br/>UI components"]
        PPTXLib["python-pptx<br/>Presentation"]
        TorchvisionLib["torchvision<br/>transforms"]
        NumpyLib["numpy<br/>arrays"]
    end
    
    AppMain --> DiffusersLib
    AppMain --> TorchLib
    AppMain --> PILLib
    
    AppUI --> GradioLib
    AppUI --> NumpyLib
    
    AppExport --> PPTXLib
    AppExport --> PILLib
    
    EditMain --> DiffusersLib
    EditMain --> TransformersLib
    EditMain --> TorchLib
    EditMain --> PILLib
    EditMain --> TorchvisionLib
    
    EditUI --> GradioLib
    EditUI --> NumpyLib
    
    EditBlend --> PILLib
    
    DiffusersLib -.->|"requires"| TorchLib
    DiffusersLib -.->|"requires"| TransformersLib
    TransformersLib -.->|"requires"| TorchLib
    TorchvisionLib -.->|"requires"| TorchLib
```

Sources: [src/app.py:1-16,18-92,111-213](), [src/tool/edit_rgba_image.py:1-23,27-81,94-159]()

## Dependency Requirements Table

| Library | Version Constraint | Installation Method | Critical Version? | Purpose |
|---------|-------------------|---------------------|-------------------|---------|
| `transformers` | `>= 4.51.3` | `pip install transformers` | Yes - Qwen2.5-VL support | Vision-language model foundation, RMBG-2.0 loading |
| `diffusers` | Latest from GitHub | `pip install git+https://github.com/huggingface/diffusers` | Yes - Latest API | Core pipelines: QwenImageLayeredPipeline, QwenImageEditPlusPipeline |
| `torch` | With CUDA support | `pip install torch` | Yes - CUDA + bfloat16 | ML computation backend, GPU acceleration |
| `python-pptx` | Latest stable | `pip install python-pptx` | No | PowerPoint export functionality |
| `gradio` | Latest stable | `pip install gradio` | No | Web UI framework |
| `pillow` | Latest stable | `pip install pillow` | No | RGBA image I/O and manipulation |
| `torchvision` | Latest stable | `pip install torchvision` | No | Image preprocessing transforms for RMBG-2.0 |
| `numpy` | Latest stable | `pip install numpy` | No | Array operations, seed constants |

Sources: [README.md:25-30]()

## Model Weight Dependencies

The system requires downloading pre-trained model weights from external repositories:

| Model | Source | Access Pattern | Used By |
|-------|--------|----------------|---------|
| `Qwen/Qwen-Image-Layered` | HuggingFace / ModelScope | `QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")` | Decomposition system [src/app.py:14]() |
| `Qwen/Qwen-Image-Edit-2509` | HuggingFace | `QwenImageEditPlusPipeline.from_pretrained("Qwen/Qwen-Image-Edit-2509", torch_dtype=dtype)` | Editing system [src/tool/edit_rgba_image.py:16]() |
| `briaai/RMBG-2.0` | HuggingFace | `AutoModelForImageSegmentation.from_pretrained('briaai/RMBG-2.0', trust_remote_code=True)` | Background removal [src/tool/edit_rgba_image.py:17]() |

Sources: [README.md:19,39](), [src/app.py:14](), [src/tool/edit_rgba_image.py:16-17]()

## Critical Version Requirements

### Transformers >= 4.51.3
The minimum version 4.51.3 is strictly required because earlier versions lack support for the Qwen2.5-VL model architecture used internally by the decomposition and editing pipelines. Using older versions will result in model loading failures.

**Documentation Reference**: [README.md:25]() explicitly states "Make sure your transformers>=4.51.3 (Supporting Qwen2.5-VL)"

### Diffusers from GitHub
The system requires the latest development version of `diffusers` from GitHub rather than the stable PyPI release. This is necessary because `QwenImageLayeredPipeline` and `QwenImageEditPlusPipeline` are custom pipeline classes that may not be present in stable releases.

**Installation Command**: [README.md:29]() specifies `pip install git+https://github.com/huggingface/diffusers`

### CUDA and bfloat16 Support
Both applications configure models with `torch.bfloat16` precision [src/app.py:15](), [src/tool/edit_rgba_image.py:12](), which requires:
- CUDA-capable GPU
- PyTorch compiled with CUDA support
- GPU with bfloat16 compute capability (Ampere architecture or newer recommended)

CPU fallback is available [src/tool/edit_rgba_image.py:13]() but significantly impacts performance.

Sources: [README.md:25,29](), [src/app.py:15](), [src/tool/edit_rgba_image.py:12-13]()

## Dependency Usage Patterns

### Device Configuration Pattern
Both applications follow a consistent device configuration pattern:

```python
dtype = torch.bfloat16
device = "cuda" if torch.cuda.is_available() else "cpu"
model = Model.from_pretrained(..., torch_dtype=dtype).to(device)
```

**Implementations**:
- Decomposition: [src/app.py:14-15]()
- Editing: [src/tool/edit_rgba_image.py:12-17]()

### Seed Management Pattern
Both applications use `torch.Generator` with `MAX_SEED = np.iinfo(np.int32).max` for reproducible randomness:

```python
MAX_SEED = np.iinfo(np.int32).max
generator = torch.Generator(device=device).manual_seed(seed)
```

**Implementations**:
- Decomposition: [src/app.py:12,75]()
- Editing: [src/tool/edit_rgba_image.py:25,53]()

### Inference Mode Pattern
GPU-optimized inference uses `torch.inference_mode()` context manager:

```python
with torch.inference_mode():
    output = pipeline(**inputs)
```

**Implementation**: [src/app.py:87-89]()

Sources: [src/app.py:12,15,75,87](), [src/tool/edit_rgba_image.py:12-13,25,53]()

---

# Page: Model Initialization and Configuration

# Model Initialization and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This page documents the model loading and initialization procedures for all three machine learning models used in the Qwen-Image-Layered system. It covers model instantiation via HuggingFace's `from_pretrained()` method, device allocation strategies, dtype configuration, and model-specific setup requirements. For information about the dependencies required before initialization, see [Dependencies and Tech Stack](#7.1). For details on pipeline architecture and inference operations, see [QwenImageLayeredPipeline Architecture](#5.1), [QwenImageEditPlusPipeline](#6.1), and [RMBG-2.0 Background Removal](#6.2).

## Overview of Model Initialization

The system initializes three distinct models, each with specific configuration requirements:

1. **QwenImageLayeredPipeline** - Primary decomposition model
2. **QwenImageEditPlusPipeline** - Layer editing model
3. **AutoModelForImageSegmentation (RMBG-2.0)** - Background removal model

All models follow the HuggingFace conventions for loading pretrained weights but differ in their initialization parameters, device allocation timing, and post-initialization configuration steps.

## Model Loading Architecture

```mermaid
flowchart TB
    subgraph ModelSources["HuggingFace Model Repositories"]
        Repo1["Qwen/Qwen-Image-Layered"]
        Repo2["Qwen/Qwen-Image-Edit-2509"]
        Repo3["briaai/RMBG-2.0"]
    end
    
    subgraph InitializationMethods["Initialization Methods"]
        Method1["QwenImageLayeredPipeline.from_pretrained()"]
        Method2["QwenImageEditPlusPipeline.from_pretrained()"]
        Method3["AutoModelForImageSegmentation.from_pretrained()"]
    end
    
    subgraph Configuration["Configuration Steps"]
        Device["Device Allocation<br/>.to(device, dtype)"]
        Eval["Evaluation Mode<br/>.eval()"]
        ProgressBar["Progress Bar Config<br/>.set_progress_bar_config()"]
        Transforms["Preprocessing Transforms<br/>transforms.Compose()"]
    end
    
    subgraph LoadedModels["Loaded Model Instances"]
        Pipeline1["pipeline<br/>(QwenImageLayeredPipeline)"]
        Pipeline2["pipe<br/>(QwenImageEditPlusPipeline)"]
        Pipeline3["rmbg_model<br/>(AutoModelForImageSegmentation)"]
    end
    
    Repo1 --> Method1
    Repo2 --> Method2
    Repo3 --> Method3
    
    Method1 --> Device
    Method2 --> Device
    Method3 --> Device
    
    Device --> Pipeline1
    Device --> Pipeline2
    Device --> Eval
    
    Eval --> Pipeline3
    
    Pipeline1 --> ProgressBar
    Pipeline3 --> Transforms
```

**Sources:** [README.md:39-41](), [src/app.py:14-16](), [src/tool/edit_rgba_image.py:12-22]()

## QwenImageLayeredPipeline Initialization

The decomposition pipeline is initialized in both the programmatic API and the web interface with identical configuration patterns.

### Initialization Pattern

```mermaid
graph LR
    A["from_pretrained<br/>(model_id)"] --> B["to<br/>(device, dtype)"]
    B --> C["set_progress_bar_config<br/>(disable=None)"]
    C --> D["Ready for Inference"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#e8e8e8
```

**Initialization Code Locations:**
- Python API: [README.md:39-41]()
- Web Interface: [src/app.py:14-16]()

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `"Qwen/Qwen-Image-Layered"` | HuggingFace repository identifier |
| `device` | `"cuda"` | GPU device allocation |
| `dtype` | `torch.bfloat16` | Half-precision floating point for memory efficiency |
| `disable` | `None` | Progress bar configuration for inference tracking |

### Implementation Details

**Step 1: Model Loading**
```
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
```
- Downloads model weights from HuggingFace hub if not cached locally
- Initializes model architecture from configuration files
- Loads pretrained weights into model layers

**Step 2: Device and Dtype Configuration**
```
pipeline = pipeline.to("cuda", torch.bfloat16)
```
- Moves all model parameters to CUDA device
- Converts model weights to bfloat16 precision
- Reduces memory footprint from float32 (4 bytes) to bfloat16 (2 bytes)

**Step 3: Progress Bar Configuration**
```
pipeline.set_progress_bar_config(disable=None)
```
- Enables progress bar display during inference
- Provides visual feedback for multi-step diffusion process
- `disable=None` maintains default tqdm behavior

**Sources:** [README.md:39-41](), [src/app.py:14-16]()

## QwenImageEditPlusPipeline Initialization

The editing pipeline uses a conditional device allocation strategy to support both GPU and CPU execution environments.

### Conditional Device Strategy

```mermaid
flowchart TD
    Start["Initialization Start"] --> CheckCUDA{"torch.cuda.is_available()"}
    CheckCUDA -->|True| SetCUDA["device = 'cuda'"]
    CheckCUDA -->|False| SetCPU["device = 'cpu'"]
    
    SetCUDA --> SetDtype["dtype = torch.bfloat16"]
    SetCPU --> SetDtype
    
    SetDtype --> LoadPipe["pipe = QwenImageEditPlusPipeline.from_pretrained<br/>(model_id, torch_dtype=dtype)"]
    LoadPipe --> ToDevice["pipe.to(device)"]
    ToDevice --> Ready["Ready for Inference"]
```

**Sources:** [src/tool/edit_rgba_image.py:12-16]()

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `"Qwen/Qwen-Image-Edit-2509"` | HuggingFace repository for editing model |
| `torch_dtype` | `torch.bfloat16` | Specified during `from_pretrained()` call |
| `device` | `"cuda"` or `"cpu"` | Dynamically determined based on hardware availability |

### Implementation Details

**Device Detection:**
```
device = "cuda" if torch.cuda.is_available() else "cpu"
```
- Checks CUDA availability at runtime
- Falls back to CPU if GPU is unavailable
- Ensures compatibility across different deployment environments

**Dtype-Aware Loading:**
```
pipe = QwenImageEditPlusPipeline.from_pretrained(
    "Qwen/Qwen-Image-Edit-2509", 
    torch_dtype=dtype
).to(device)
```
- `torch_dtype` parameter specified during loading (not after)
- Loads weights directly in bfloat16 format
- Chained `.to(device)` moves model to target device

**Sources:** [src/tool/edit_rgba_image.py:12-16]()

## RMBG-2.0 Model Initialization

The background removal model requires additional configuration steps including evaluation mode activation and preprocessing transform setup.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Code as Initialization Code
    participant Hub as HuggingFace Hub
    participant Model as rmbg_model
    participant Transforms as rmbg_transforms
    
    Code->>Hub: AutoModelForImageSegmentation.from_pretrained<br/>("briaai/RMBG-2.0", trust_remote_code=True)
    Hub-->>Model: Return model instance
    Code->>Model: .eval()
    Code->>Model: .to(device)
    Model-->>Code: Model ready
    
    Code->>Transforms: transforms.Compose([<br/>Resize, ToTensor, Normalize])
    Transforms-->>Code: Transform pipeline ready
```

**Sources:** [src/tool/edit_rgba_image.py:17-22]()

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_id` | `"briaai/RMBG-2.0"` | Background removal model repository |
| `trust_remote_code` | `True` | Required for custom model implementation |
| `eval_mode` | Enabled via `.eval()` | Disables dropout and batch normalization training behavior |
| `device` | Dynamic (`cuda`/`cpu`) | Same device as editing pipeline |

### Preprocessing Transforms Configuration

```mermaid
graph TB
    Input["Input Image"] --> Resize["transforms.Resize<br/>(1024, 1024)"]
    Resize --> ToTensor["transforms.ToTensor<br/>(converts to tensor, [0,1] range)"]
    ToTensor --> Normalize["transforms.Normalize<br/>(mean=[0.485, 0.456, 0.406]<br/>std=[0.229, 0.224, 0.225])"]
    Normalize --> Output["Normalized Tensor<br/>Ready for Model Input"]
    
    style Input fill:#f9f9f9
    style Output fill:#e8e8e8
```

**Sources:** [src/tool/edit_rgba_image.py:18-22]()

### Implementation Details

**Model Loading with Custom Code:**
```
rmbg_model = AutoModelForImageSegmentation.from_pretrained(
    'briaai/RMBG-2.0', 
    trust_remote_code=True
).eval().to(device)
```
- `trust_remote_code=True`: Allows execution of custom modeling code from repository
- Chained `.eval()`: Sets model to evaluation mode immediately after loading
- Chained `.to(device)`: Moves to appropriate device (CUDA/CPU)

**Transform Pipeline Setup:**
```
rmbg_transforms = transforms.Compose([
    transforms.Resize((1024, 1024)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])
```
- **Resize**: Standardizes input to 1024×1024 pixels (model's expected input size)
- **ToTensor**: Converts PIL Image to PyTorch tensor, scales [0,255] to [0,1]
- **Normalize**: ImageNet normalization statistics for transfer learning compatibility

**Sources:** [src/tool/edit_rgba_image.py:18-22]()

## Device and Dtype Configuration Comparison

### Initialization Method Comparison

| Model | Device Config Method | Dtype Config Method | Additional Config |
|-------|---------------------|---------------------|-------------------|
| **QwenImageLayeredPipeline** | `.to("cuda", dtype)` | In `.to()` call | `.set_progress_bar_config()` |
| **QwenImageEditPlusPipeline** | `.to(device)` | `torch_dtype` parameter | None |
| **RMBG-2.0** | `.to(device)` | N/A (default dtype) | `.eval()`, transforms |

### Device Allocation Pattern

```mermaid
graph TB
    subgraph Decomposition["Decomposition Pipeline"]
        D1["Hardcoded<br/>device='cuda'"]
    end
    
    subgraph Editing["Editing Pipeline"]
        E1["Conditional<br/>torch.cuda.is_available()"]
        E2["device='cuda' or 'cpu'"]
        E1 --> E2
    end
    
    subgraph Background["Background Removal"]
        B1["Inherits from<br/>Editing Pipeline"]
        B2["device='cuda' or 'cpu'"]
        B1 --> B2
    end
    
    D1 --> Model1["pipeline<br/>(GPU only)"]
    E2 --> Model2["pipe<br/>(GPU/CPU)"]
    B2 --> Model3["rmbg_model<br/>(GPU/CPU)"]
```

**Sources:** [src/app.py:15](), [src/tool/edit_rgba_image.py:12-17]()

### Dtype Considerations

**bfloat16 Benefits:**
- **Memory Efficiency**: 50% reduction vs float32
- **Speed**: Hardware-accelerated on modern GPUs (Ampere/Ada architectures)
- **Stability**: Better dynamic range than float16 for training and inference
- **Compatibility**: Supported by transformers ≥4.51.3 with Qwen2.5-VL

**Configuration Approaches:**
1. **Decomposition**: Dtype specified in `.to()` call [src/app.py:15]()
2. **Editing**: Dtype specified as `torch_dtype` parameter during loading [src/tool/edit_rgba_image.py:16]()
3. **Background Removal**: Uses default dtype (typically float32)

**Sources:** [src/app.py:15](), [src/tool/edit_rgba_image.py:12-16]()

## Model-Specific Configuration Details

### Progress Bar Configuration (QwenImageLayeredPipeline)

The decomposition pipeline includes progress bar configuration for monitoring multi-step inference:

```
pipeline.set_progress_bar_config(disable=None)
```

**Purpose:**
- Provides visual feedback during 50-step diffusion process (default)
- Essential for user experience in both CLI and web interfaces
- `disable=None` preserves default tqdm behavior

**Location:** [src/app.py:16](), [README.md:41]()

### Evaluation Mode (RMBG-2.0)

The background removal model explicitly enables evaluation mode:

```
.eval()
```

**Effects:**
- Disables dropout layers (no random neuron dropping)
- Sets batch normalization to inference mode (uses running statistics)
- Ensures deterministic behavior for consistent alpha mask generation

**Why Required:**
- RMBG-2.0 contains dropout/batch normalization layers
- Other pipelines (QwenImageLayeredPipeline, QwenImageEditPlusPipeline) handle this internally
- Must be explicitly called for AutoModelForImageSegmentation

**Location:** [src/tool/edit_rgba_image.py:17]()

### Trust Remote Code Flag (RMBG-2.0)

```
trust_remote_code=True
```

**Purpose:**
- Allows execution of custom modeling code from `briaai/RMBG-2.0` repository
- Required for models with non-standard architectures not in transformers library
- Security consideration: Only use with trusted model sources

**Location:** [src/tool/edit_rgba_image.py:17]()

**Sources:** [src/tool/edit_rgba_image.py:17]()

## Initialization Code Entity Mapping

### Decomposition Application Initialization

```mermaid
graph LR
    File["src/app.py<br/>Lines 14-16"] --> Var1["pipeline<br/>(global variable)"]
    Var1 --> Method1["from_pretrained<br/>('Qwen/Qwen-Image-Layered')"]
    Var1 --> Method2["to<br/>('cuda', torch.bfloat16)"]
    Var1 --> Method3["set_progress_bar_config<br/>(disable=None)"]
    
    Var1 --> Usage["Used in infer() function<br/>Lines 87-89"]
```

**Sources:** [src/app.py:14-16]()

### Editing Application Initialization

```mermaid
graph TB
    File["src/tool/edit_rgba_image.py<br/>Lines 12-22"] --> Var1["dtype<br/>(torch.bfloat16)"]
    File --> Var2["device<br/>('cuda' or 'cpu')"]
    File --> Var3["pipe<br/>(QwenImageEditPlusPipeline)"]
    File --> Var4["rmbg_model<br/>(AutoModelForImageSegmentation)"]
    File --> Var5["rmbg_transforms<br/>(transforms.Compose)"]
    
    Var1 --> Var3
    Var2 --> Var3
    Var2 --> Var4
    
    Var3 --> UsageEdit["Used in infer() function<br/>Lines 62-70"]
    Var4 --> UsageRMBG["Used in infer() function<br/>Lines 73-79"]
    Var5 --> UsageRMBG
```

**Sources:** [src/tool/edit_rgba_image.py:12-22]()

## Memory and Performance Implications

### Memory Footprint

| Model | Dtype | Approximate VRAM |
|-------|-------|------------------|
| QwenImageLayeredPipeline | bfloat16 | ~8-12 GB |
| QwenImageEditPlusPipeline | bfloat16 | ~8-12 GB |
| RMBG-2.0 | float32 | ~1-2 GB |

**Notes:**
- Values are approximate and depend on specific model architectures
- bfloat16 provides 50% memory reduction vs float32
- Multiple models can be loaded simultaneously if VRAM permits
- Decomposition and editing applications load models separately (not simultaneously by default)

### Initialization Time

**First Run (Download Required):**
- QwenImageLayeredPipeline: ~5-15 minutes (model weights download)
- QwenImageEditPlusPipeline: ~5-15 minutes (model weights download)
- RMBG-2.0: ~1-3 minutes (smaller model)

**Subsequent Runs (Cached):**
- All models: ~10-30 seconds (loading from disk to GPU)

**Location of Cached Models:**
- Default: `~/.cache/huggingface/hub/`
- Can be configured via `HF_HOME` environment variable

**Sources:** [README.md:25-31](), [src/app.py:14-16](), [src/tool/edit_rgba_image.py:12-22]()

## Common Initialization Patterns

### Pattern 1: Inline Device Configuration

Used by QwenImageLayeredPipeline:
```
pipeline = QwenImageLayeredPipeline.from_pretrained(model_id)
pipeline = pipeline.to("cuda", torch.bfloat16)
```

**Advantages:**
- Explicit and readable
- Clear separation of loading and device configuration
- Allows inspection of model before moving to GPU

### Pattern 2: Chained Configuration

Used by QwenImageEditPlusPipeline and RMBG-2.0:
```
pipe = QwenImageEditPlusPipeline.from_pretrained(model_id, torch_dtype=dtype).to(device)
rmbg_model = AutoModelForImageSegmentation.from_pretrained(model_id, trust_remote_code=True).eval().to(device)
```

**Advantages:**
- Concise single-line initialization
- Ensures all configuration happens before use
- Reduces risk of forgetting configuration steps

### Pattern 3: Variable Device Assignment

Used by editing tools:
```
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)
```

**Advantages:**
- Portable across different hardware environments
- Automatic fallback to CPU when GPU unavailable
- Essential for deployment flexibility

**Sources:** [src/app.py:14-16](), [src/tool/edit_rgba_image.py:12-22]()

---

# Page: Data Processing Pipelines

# Data Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

This page documents the data transformation workflows that convert raw inputs into processed outputs in both the decomposition and editing systems. It covers image type conversion, RGBA channel handling, preprocessing transforms, and post-processing operations. For information about model initialization and configuration, see [Model Initialization and Configuration](#7.2). For details about the pipeline APIs themselves, see [QwenImageLayeredPipeline Architecture](#5.1) and [QwenImageEditPlusPipeline](#6.1).

The system implements two distinct data processing pipelines with different transformation requirements:
- **Decomposition Pipeline**: Converts various input formats to RGBA and decomposes into multiple layers
- **Editing Pipeline**: Processes RGBA layers through generation and background removal to maintain transparency

---

## Pipeline Architecture Overview

```mermaid
graph TB
    subgraph DecompositionFlow["Decomposition Data Flow"]
        D_Input["Input<br/>(str/PIL/ndarray)"]
        D_Convert["Type Conversion<br/>infer()"]
        D_RGBA["RGBA Standardization<br/>.convert('RGB').convert('RGBA')"]
        D_Pipeline["QwenImageLayeredPipeline<br/>resolution=640"]
        D_Output["List[PIL.Image]<br/>RGBA Layers"]
        
        D_Input --> D_Convert
        D_Convert --> D_RGBA
        D_RGBA --> D_Pipeline
        D_Pipeline --> D_Output
    end
    
    subgraph EditingFlow["Editing Data Flow"]
        E_Input["RGBA Layer<br/>(PIL.Image)"]
        E_Blend["Green Background<br/>blend_with_green_bg()"]
        E_Generate["QwenImageEditPlusPipeline<br/>RGB Generation"]
        E_Transform["RMBG Transforms<br/>Resize(1024,1024) + Normalize"]
        E_RMBG["RMBG-2.0 Model<br/>Alpha Mask Inference"]
        E_Apply["Apply Alpha Mask<br/>.putalpha()"]
        E_Output["Edited RGBA<br/>(PIL.Image)"]
        
        E_Input --> E_Blend
        E_Blend --> E_Generate
        E_Generate --> E_Transform
        E_Transform --> E_RMBG
        E_RMBG --> E_Apply
        E_Generate --> E_Apply
        E_Apply --> E_Output
    end
```

**Sources:** [src/app.py:47-91](), [src/tool/edit_rgba_image.py:27-81]()

---

## Decomposition Data Processing Pipeline

The decomposition pipeline standardizes diverse input types into a consistent RGBA format before processing through the ML model.

### Input Type Conversion

The `infer()` function in the decomposition application handles three distinct input types through conditional type checking:

```mermaid
flowchart LR
    Input["input_image"]
    CheckStr{"isinstance(str)?"}
    CheckPIL{"isinstance(PIL.Image)?"}
    CheckArray{"isinstance(np.ndarray)?"}
    
    LoadPath["Image.open(path)"]
    UsePIL["Use directly"]
    FromArray["Image.fromarray()"]
    
    ToRGB["convert('RGB')"]
    ToRGBA["convert('RGBA')"]
    Error["ValueError"]
    
    Input --> CheckStr
    CheckStr -->|Yes| LoadPath
    CheckStr -->|No| CheckPIL
    CheckPIL -->|Yes| UsePIL
    CheckPIL -->|No| CheckArray
    CheckArray -->|Yes| FromArray
    CheckArray -->|No| Error
    
    LoadPath --> ToRGB
    UsePIL --> ToRGB
    FromArray --> ToRGB
    ToRGB --> ToRGBA
```

The conversion logic is implemented in [src/app.py:61-71]():

| Input Type | Conversion Process | Code Reference |
|------------|-------------------|----------------|
| `str` (file path) | `Image.open(input_image).convert("RGB").convert("RGBA")` | [src/app.py:65]() |
| `PIL.Image` | `input_image.convert("RGB").convert("RGBA")` | [src/app.py:67]() |
| `np.ndarray` | `Image.fromarray(input_image).convert("RGB").convert("RGBA")` | [src/app.py:69]() |
| Other | `ValueError` raised | [src/app.py:71]() |

**Sources:** [src/app.py:61-71]()

### RGBA Standardization Process

The two-step conversion `convert("RGB").convert("RGBA")` serves a specific purpose:

1. **First conversion to RGB**: Normalizes any input (grayscale, palette, etc.) to 3-channel RGB
2. **Second conversion to RGBA**: Adds an alpha channel, initializing it to fully opaque (255)

This ensures all images entering the pipeline have exactly 4 channels (R, G, B, A) regardless of source format.

**Sources:** [src/app.py:65-69]()

### Pipeline Input Dictionary

The standardized RGBA image is passed to `QwenImageLayeredPipeline` as part of a structured input dictionary [src/app.py:73-85]():

```mermaid
graph LR
    RGBA["RGBA PIL.Image"]
    InputDict["Pipeline Input Dict"]
    
    RGBA --> InputDict
    
    InputDict --> Image["'image': pil_image"]
    InputDict --> Generator["'generator': torch.Generator"]
    InputDict --> Scale["'true_cfg_scale': float"]
    InputDict --> Prompt["'prompt': str or None"]
    InputDict --> NegPrompt["'negative_prompt': str"]
    InputDict --> Steps["'num_inference_steps': int"]
    InputDict --> NumImages["'num_images_per_prompt': 1"]
    InputDict --> Layers["'layers': int (2-10)"]
    InputDict --> Resolution["'resolution': 640"]
    InputDict --> CFGNorm["'cfg_normalize': bool"]
    InputDict --> EnPrompt["'use_en_prompt': bool"]
```

The `resolution` parameter is hardcoded to 640, which determines the processing resolution bucket [src/app.py:82](). This is the recommended value for the current model version.

**Sources:** [src/app.py:73-85]()

### Output Format

The pipeline returns a structured output where `output.images[0]` contains a list of PIL Images in RGBA format [src/app.py:88-89]():

```python
# Pipeline output structure
output = pipeline(**inputs)
output_images = output.images[0]  # List[PIL.Image] in RGBA format
```

Each image in the list represents a decomposed layer with preserved alpha channel for transparency.

**Sources:** [src/app.py:87-90]()

---

## Editing Data Processing Pipeline

The editing pipeline implements a more complex multi-stage transformation to maintain transparency while enabling AI-powered editing.

### Complete Editing Data Flow

```mermaid
flowchart TB
    Input["RGBA Layer Input<br/>(PIL.Image, RGBA mode)"]
    
    subgraph Stage1["Stage 1: Preparation"]
        Blend["blend_with_green_bg()<br/>Composite on RGB(30,215,96)"]
        BlendResult["RGB Image<br/>(green background)"]
    end
    
    subgraph Stage2["Stage 2: Generation"]
        EditPipe["QwenImageEditPlusPipeline<br/>prompt + parameters"]
        EditResult["Edited RGB Image<br/>(no alpha)"]
    end
    
    subgraph Stage3["Stage 3: Background Removal"]
        Transform["rmbg_transforms<br/>Resize + Normalize"]
        TensorInput["Tensor (1,3,1024,1024)<br/>Normalized"]
        RMBG["rmbg_model(input)<br/>Segmentation"]
        AlphaPred["Prediction Tensor<br/>.sigmoid().cpu()"]
        ToPIL["transforms.ToPILImage()"]
        Resize["mask.resize(edited_size)"]
        Mask["Alpha Mask<br/>(PIL.Image)"]
    end
    
    subgraph Stage4["Stage 4: Composition"]
        PutAlpha["edited_image.putalpha(mask)"]
        FinalOutput["Final RGBA Image<br/>(edited with transparency)"]
    end
    
    Input --> Blend
    Blend --> BlendResult
    BlendResult --> EditPipe
    EditPipe --> EditResult
    
    EditResult --> Transform
    Transform --> TensorInput
    TensorInput --> RMBG
    RMBG --> AlphaPred
    AlphaPred --> ToPIL
    ToPIL --> Resize
    Resize --> Mask
    
    EditResult --> PutAlpha
    Mask --> PutAlpha
    PutAlpha --> FinalOutput
```

**Sources:** [src/tool/edit_rgba_image.py:27-81]()

### Green Background Blending

The `blend_with_green_bg()` function composites the transparent RGBA input onto a solid green background [src/tool/edit_rgba_image.py:27-31]():

| Step | Operation | Code |
|------|-----------|------|
| 1 | Create green RGB canvas | `Image.new("RGB", size, (30, 215, 96))` |
| 2 | Convert to RGBA | `.convert("RGBA")` |
| 3 | Convert input to RGBA | `input_img.convert("RGBA")` |
| 4 | Alpha composite | `Image.alpha_composite(bg, input_rgba)` |
| 5 | Convert to RGB | `.convert("RGB")` |

This green background serves as a neutral base that the editing model can work with, replacing the transparent regions with visible color.

**Sources:** [src/tool/edit_rgba_image.py:27-31]()

### Image Generation Stage

The composited RGB image is passed to `QwenImageEditPlusPipeline` [src/tool/edit_rgba_image.py:62-70]():

```python
edited_image = pipe(
    image,                           # RGB image with green background
    prompt=prompt,                   # User edit instruction
    negative_prompt=negative_prompt, # Hardcoded to " " (single space)
    num_inference_steps=num_inference_steps,
    generator=generator,             # For reproducibility
    true_cfg_scale=true_guidance_scale,
    num_images_per_prompt=1
).images[0]
```

The output is an RGB image (3 channels) without alpha channel.

**Sources:** [src/tool/edit_rgba_image.py:62-70]()

### Background Removal and Alpha Restoration

To restore transparency to the edited image, the system uses the RMBG-2.0 segmentation model.

#### RMBG-2.0 Preprocessing Transforms

The `rmbg_transforms` pipeline is defined globally [src/tool/edit_rgba_image.py:18-22]():

```mermaid
flowchart LR
    Input["RGB PIL Image"]
    
    Resize["transforms.Resize<br/>(1024, 1024)"]
    ToTensor["transforms.ToTensor<br/>→ Float Tensor [0,1]"]
    Normalize["transforms.Normalize<br/>mean=[0.485,0.456,0.406]<br/>std=[0.229,0.224,0.225]"]
    
    Output["Normalized Tensor<br/>(C, H, W)"]
    
    Input --> Resize
    Resize --> ToTensor
    ToTensor --> Normalize
    Normalize --> Output
```

These are standard ImageNet normalization parameters used by the RMBG-2.0 model for segmentation tasks.

**Sources:** [src/tool/edit_rgba_image.py:18-22]()

#### Alpha Mask Generation Process

The background removal process [src/tool/edit_rgba_image.py:72-79]() involves several steps:

1. **Apply transforms**: Convert edited RGB image to normalized tensor
2. **Add batch dimension**: `.unsqueeze(0)` creates shape `(1, 3, 1024, 1024)`
3. **Move to device**: `.to(device)` (CUDA or CPU)
4. **Run inference**: `rmbg_model(input_images)[-1]` returns segmentation logits
5. **Sigmoid activation**: `.sigmoid()` converts logits to probabilities `[0, 1]`
6. **Move to CPU**: `.cpu()` for PIL conversion
7. **Extract single prediction**: `preds[0].squeeze()` removes batch and channel dims
8. **Convert to PIL**: `transforms.ToPILImage()(pred)` creates grayscale image
9. **Resize to original**: `pred_pil.resize(edited_image.size)` matches edited dimensions

**Sources:** [src/tool/edit_rgba_image.py:72-79]()

#### Alpha Channel Application

The final step applies the generated mask as the alpha channel [src/tool/edit_rgba_image.py:79]():

```python
edited_image.putalpha(mask)
```

This method replaces or adds the alpha channel to the RGB image, creating a final RGBA image where:
- RGB channels contain the edited content
- Alpha channel contains the mask (0 = transparent, 255 = opaque)

**Sources:** [src/tool/edit_rgba_image.py:79-81]()

---

## Data Format Standards

### Input Format Requirements

| Pipeline | Accepted Formats | Alpha Channel | Notes |
|----------|-----------------|---------------|-------|
| Decomposition | str (path), PIL.Image, np.ndarray | Optional | Automatically converted to RGBA |
| Editing | PIL.Image (RGBA mode) | Required | Must have alpha channel |

**Sources:** [src/app.py:61-71](), [src/tool/edit_rgba_image.py:27-31]()

### Intermediate Format Specifications

| Stage | Format | Dimensions | Purpose |
|-------|--------|------------|---------|
| Decomposition Input | PIL RGBA | Variable | Standardized input |
| Decomposition Processing | Internal | 640 bucket | Model inference |
| Decomposition Output | PIL RGBA | Variable | Layered output |
| Editing Green BG | PIL RGB | Original size | Generation input |
| Editing Generated | PIL RGB | Original size | Pre-mask output |
| RMBG Transform Input | Tensor (1,3,1024,1024) | 1024×1024 | Normalized for segmentation |
| RMBG Output | Tensor (1,1,1024,1024) | 1024×1024 | Alpha mask predictions |
| Editing Final | PIL RGBA | Original size | Masked output |

**Sources:** [src/app.py:82](), [src/tool/edit_rgba_image.py:18-22](), [src/tool/edit_rgba_image.py:72-79]()

### Output Format Specifications

Both pipelines produce PIL Image objects in RGBA mode:

- **Decomposition**: Returns `List[PIL.Image]` where each image is an RGBA layer [src/app.py:89]()
- **Editing**: Returns single `PIL.Image` in RGBA mode [src/tool/edit_rgba_image.py:81]()

The RGBA format ensures:
- **R, G, B channels**: Color information (0-255 per channel)
- **A channel**: Transparency/opacity (0 = fully transparent, 255 = fully opaque)
- **File format compatibility**: Can be saved as PNG to preserve transparency

**Sources:** [src/app.py:87-90](), [src/tool/edit_rgba_image.py:81]()

---

## Transform Pipeline Comparison

The two systems use different transform strategies based on their requirements:

```mermaid
graph TB
    subgraph Decomposition["Decomposition: Minimal Transforms"]
        D1["Input: Any type"]
        D2["→ PIL conversion"]
        D3["→ RGB mode"]
        D4["→ RGBA mode"]
        D5["→ Pipeline (internal transforms)"]
        D6["→ RGBA output"]
        
        D1 --> D2 --> D3 --> D4 --> D5 --> D6
    end
    
    subgraph Editing["Editing: Multi-Stage Transforms"]
        E1["Input: RGBA"]
        E2["→ Green BG blend → RGB"]
        E3["→ Generation → RGB"]
        E4["→ Resize(1024,1024)"]
        E5["→ ToTensor"]
        E6["→ Normalize(ImageNet)"]
        E7["→ RMBG-2.0 → Mask"]
        E8["→ Apply alpha → RGBA"]
        
        E1 --> E2 --> E3 --> E4 --> E5 --> E6 --> E7 --> E8
    end
```

**Key Differences:**

| Aspect | Decomposition | Editing |
|--------|--------------|---------|
| Transform complexity | Simple (mode conversions) | Complex (multi-stage pipeline) |
| Resize operations | Internal to pipeline | Explicit to 1024×1024 |
| Normalization | Model-specific (internal) | ImageNet standard |
| Alpha handling | Preserved throughout | Lost then regenerated |
| Number of models | 1 (QwenImageLayeredPipeline) | 2 (EditPlus + RMBG-2.0) |

**Sources:** [src/app.py:61-89](), [src/tool/edit_rgba_image.py:18-81]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)

</details>



This document covers advanced features and workflows for power users of the Qwen-Image-Layered system. These capabilities extend beyond basic decomposition to include PowerPoint export for external editing, elementary layer manipulation operations, recursive decomposition strategies, and advanced parameter optimization techniques.

For basic decomposition usage, see [Quick Start Tutorial](#2.2). For core concepts underlying these advanced features, see [Core Concepts](#3). For detailed parameter reference, consult [Input Parameters Reference](#5.2).

---

## PowerPoint Export for External Editing

The system provides a PowerPoint export feature that converts decomposed RGBA layers into editable presentation slides. This enables manual layer manipulation using familiar office software tools.

### Export Workflow Architecture

```mermaid
flowchart LR
    Input["Decomposed Layers<br/>(List of PIL Images)"]
    Gallery["Gradio Gallery<br/>file paths"]
    ExportFunc["export_gallery()"]
    PPTXFunc["imagelist_to_pptx()"]
    
    subgraph "Conversion Process"
        LoadImg["Load First Image<br/>Get Dimensions"]
        CalcEMU["px_to_emu()<br/>Convert pixels to EMU"]
        CreatePres["Create Presentation<br/>pptx.Presentation()"]
        SetDims["Set Slide Dimensions<br/>width/height in EMU"]
        AddSlide["Add Single Slide<br/>blank layout [6]"]
        StackLayers["Add Pictures<br/>overlay at (0,0)"]
    end
    
    Output["PPTX File<br/>tempfile.NamedTemporaryFile"]
    
    Input --> Gallery
    Gallery --> ExportFunc
    ExportFunc --> PPTXFunc
    PPTXFunc --> LoadImg
    LoadImg --> CalcEMU
    CalcEMU --> CreatePres
    CreatePres --> SetDims
    SetDims --> AddSlide
    AddSlide --> StackLayers
    StackLayers --> Output
```

**Sources:** [src/app.py:18-45]()

### EMU Conversion and Slide Setup

PowerPoint uses **EMU (English Metric Units)** for measurements, where 1 inch = 914,400 EMU. The conversion assumes 96 DPI:

```
EMU = (pixels / 96 DPI) × 914,400
```

The `px_to_emu()` function [src/app.py:22-25]() performs this conversion. The presentation slide dimensions are set to match the image dimensions exactly, ensuring no scaling artifacts.

| Component | Implementation | Location |
|-----------|---------------|----------|
| Pixel to EMU conversion | `px_to_emu(px, dpi=96)` | [src/app.py:22-25]() |
| Presentation creation | `pptx.Presentation()` | [src/app.py:27]() |
| Slide dimension setup | `prs.slide_width`, `prs.slide_height` | [src/app.py:28-29]() |
| Blank slide layout | `prs.slide_layouts[6]` | [src/app.py:31]() |
| Layer stacking | `slide.shapes.add_picture()` | [src/app.py:34-35]() |

### Layer Stacking in PowerPoint

All layers are added to a **single slide** at position `(0, 0)` with identical dimensions [src/app.py:33-35](). This creates a stacked layer structure where:

1. Earlier layers appear **on top** in the PowerPoint z-order
2. Each layer is a separate shape object that can be selected individually
3. Transparency (alpha channel) is preserved in the RGBA PNG format
4. Layers can be reordered, moved, resized, or deleted independently in PowerPoint

### Using the Export Feature

```mermaid
sequenceDiagram
    participant User
    participant DecompUI as "Decomposition UI<br/>(src/app.py)"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Gallery as "gr.Gallery"
    participant ExportBtn as "Export Button"
    participant PPT as "PowerPoint File"
    
    User->>DecompUI: "Upload image + configure"
    DecompUI->>Pipeline: "Decompose image"
    Pipeline-->>Gallery: "Display N layers"
    User->>ExportBtn: "Click 'Export as PPTX'"
    ExportBtn->>Gallery: "Get layer file paths"
    Gallery-->>ExportBtn: "List of image paths"
    ExportBtn->>PPT: "imagelist_to_pptx()"
    PPT-->>User: "Download .pptx file"
    
    Note over User,PPT: "Open in PowerPoint/Keynote<br/>Edit layers manually<br/>Export back to images"
```

**Sources:** [src/app.py:175-182](), [README.md:66-69]()

The export button is connected via `export_btn.click()` [src/app.py:178-182](), which calls `export_gallery()` [src/app.py:41-45]() to extract file paths from the gallery and pass them to `imagelist_to_pptx()` [src/app.py:18-39]().

---

## Elementary Layer Operations

Once layers are decomposed, they support **high-fidelity elementary operations** that maintain consistency by operating on physically isolated components. These operations do not require AI generation and can be performed manually or programmatically.

### Supported Operations

| Operation | Description | Implementation Method |
|-----------|-------------|----------------------|
| **Resize** | Scale individual layers without distortion | PowerPoint shape resize or PIL `Image.resize()` |
| **Reposition** | Move layers freely within canvas | PowerPoint drag-and-drop or coordinate adjustment |
| **Recolor** | Change layer colors while preserving structure | PowerPoint color filters or PIL pixel manipulation |
| **Delete** | Remove unwanted layers cleanly | PowerPoint delete shape or exclude from composition |

**Sources:** [README.md:12-13](), [README.md:91-98]()

### Operation Workflow Patterns

```mermaid
flowchart TB
    Layers["Decomposed RGBA Layers<br/>(Physically Isolated)"]
    
    subgraph "Manual Operations (PowerPoint)"
        PP["Open PPTX File"]
        SelectLayer["Select Target Layer<br/>(Single Shape)"]
        
        Op1["Resize:<br/>Drag corners/edges"]
        Op2["Reposition:<br/>Drag to new location"]
        Op3["Recolor:<br/>Apply color filters"]
        Op4["Delete:<br/>Press Delete key"]
    end
    
    subgraph "Programmatic Operations (PIL)"
        LoadPNG["Load PNG Files"]
        
        OpA["Resize:<br/>img.resize(new_size)"]
        OpB["Reposition:<br/>Paste on larger canvas"]
        OpC["Recolor:<br/>Adjust RGB channels"]
        OpD["Delete:<br/>Exclude from list"]
    end
    
    Composite["Composite Layers<br/>for Final Output"]
    
    Layers --> PP
    Layers --> LoadPNG
    
    PP --> SelectLayer
    SelectLayer --> Op1
    SelectLayer --> Op2
    SelectLayer --> Op3
    SelectLayer --> Op4
    
    LoadPNG --> OpA
    LoadPNG --> OpB
    LoadPNG --> OpC
    LoadPNG --> OpD
    
    Op1 --> Composite
    Op2 --> Composite
    Op3 --> Composite
    Op4 --> Composite
    OpA --> Composite
    OpB --> Composite
    OpC --> Composite
    OpD --> Composite
```

**Sources:** [README.md:82-98]()

### Consistency Guarantees

Elementary operations maintain consistency because:

1. **Physical Isolation**: Each layer is a separate file/object with its own alpha channel
2. **No Inter-layer Dependencies**: Operating on one layer cannot affect others
3. **Preserved Transparency**: RGBA format maintains alpha channel during transformations
4. **Deterministic Results**: No AI generation involved; operations are pixel-perfect

### Example: Object Resizing

The README demonstrates resizing an object without distortion [README.md:94-95](). The workflow:

1. Decompose image into layers using `QwenImageLayeredPipeline`
2. Identify the layer containing the target object
3. In PowerPoint: select the layer shape and drag corner handles
4. The object scales proportionally while other layers remain unchanged
5. Export slide as images or use in presentation

**Sources:** [README.md:94-95]()

### Example: Object Deletion

Clean object removal [README.md:91-92]() is achieved by:

1. Identifying the layer containing the unwanted object
2. Simply deleting that layer (PowerPoint) or excluding it from composition (programmatic)
3. The background and other objects remain perfectly intact
4. No inpainting or generative filling required

**Sources:** [README.md:91-92]()

---

## Recursive and Variable-Layer Decomposition

The system supports **variable-layer decomposition** (flexible layer counts) and **recursive decomposition** (decomposing layers into sub-layers) for infinite granularity.

### Variable-Layer Decomposition

```mermaid
graph TB
    Input["Input Image"]
    Pipeline["QwenImageLayeredPipeline"]
    
    Config2["layers=2"]
    Config3["layers=3"]
    Config8["layers=8"]
    Config10["layers=10"]
    
    Output2["2 Layers<br/>(Coarse separation)"]
    Output3["3 Layers<br/>(Basic decomposition)"]
    Output8["8 Layers<br/>(Fine-grained)"]
    Output10["10 Layers<br/>(Maximum detail)"]
    
    Input --> Pipeline
    Pipeline --> Config2
    Pipeline --> Config3
    Pipeline --> Config8
    Pipeline --> Config10
    
    Config2 --> Output2
    Config3 --> Output3
    Config8 --> Output8
    Config10 --> Output10
    
    Note1["Same input image<br/>Different layer counts<br/>Model adapts decomposition"]
```

**Sources:** [README.md:101-103](), [src/app.py:160-166]()

The `layers` parameter [src/app.py:160-166]() accepts values from 2 to 10, allowing users to control decomposition granularity:

- **2-3 layers**: Coarse separation (e.g., foreground/background)
- **4-6 layers**: Standard decomposition (default: 4)
- **7-10 layers**: Fine-grained separation for complex images

### Recursive Decomposition Architecture

```mermaid
flowchart TB
    Original["Original Image"]
    
    FirstDecomp["First Decomposition<br/>QwenImageLayeredPipeline<br/>layers=4"]
    
    Layer1["Layer 1"]
    Layer2["Layer 2"]
    Layer3["Layer 3"]
    Layer4["Layer 4"]
    
    SelectLayer["Select Layer 2<br/>for Further Decomposition"]
    
    SecondDecomp["Second Decomposition<br/>QwenImageLayeredPipeline<br/>layers=3"]
    
    SubLayer1["Sub-layer 2.1"]
    SubLayer2["Sub-layer 2.2"]
    SubLayer3["Sub-layer 2.3"]
    
    FinalComposite["Final Composition:<br/>Layer 1 + (2.1, 2.2, 2.3) + Layer 3 + Layer 4"]
    
    Original --> FirstDecomp
    FirstDecomp --> Layer1
    FirstDecomp --> Layer2
    FirstDecomp --> Layer3
    FirstDecomp --> Layer4
    
    Layer2 --> SelectLayer
    SelectLayer --> SecondDecomp
    
    SecondDecomp --> SubLayer1
    SecondDecomp --> SubLayer2
    SecondDecomp --> SubLayer3
    
    Layer1 --> FinalComposite
    SubLayer1 --> FinalComposite
    SubLayer2 --> FinalComposite
    SubLayer3 --> FinalComposite
    Layer3 --> FinalComposite
    Layer4 --> FinalComposite
```

**Sources:** [README.md:105-107]()

### Recursive Decomposition Implementation

```python
# Pseudocode for recursive decomposition workflow
from diffusers import QwenImageLayeredPipeline

pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")

# Step 1: Initial decomposition
first_pass_layers = pipeline(image=original_image, layers=4).images[0]

# Step 2: Select a layer for further decomposition
complex_layer = first_pass_layers[1]  # Select layer 2

# Step 3: Recursive decomposition
sub_layers = pipeline(image=complex_layer, layers=3).images[0]

# Step 4: Combine layers (replacing layer 2 with its sub-layers)
final_layers = [first_pass_layers[0]] + list(sub_layers) + first_pass_layers[2:]
```

**Sources:** [README.md:105-107](), [src/app.py:47-91]()

### Use Cases for Recursive Decomposition

| Scenario | Strategy | Layer Configuration |
|----------|----------|-------------------|
| Complex foreground object | Decompose foreground layer into sub-components | Initial: 3 layers, Recursive: 4 sub-layers |
| Detailed background | Decompose background layer into elements | Initial: 2 layers, Recursive: 5 sub-layers |
| Multiple object types | Decompose mixed layers by object type | Initial: 4 layers, Recursive: 2-3 sub-layers each |
| Fine-grained control | Iteratively decompose until desired granularity | Progressive: layers=10, then layers=5 on each |

**Sources:** [README.md:105-107]()

---

## Advanced Parameter Configuration

Optimizing decomposition quality requires understanding the interaction between parameters.

### Parameter Interaction Matrix

```mermaid
graph LR
    subgraph "Input Parameters"
        Layers["layers<br/>(2-10)"]
        Resolution["resolution<br/>(640 or 1024)"]
        Steps["num_inference_steps<br/>(1-50)"]
        CFGScale["true_cfg_scale<br/>(1.0-10.0)"]
        CFGNorm["cfg_normalize<br/>(True/False)"]
        Prompt["prompt<br/>(Optional)"]
    end
    
    subgraph "Quality Factors"
        Separation["Layer Separation<br/>Quality"]
        Detail["Detail Preservation"]
        Speed["Processing Speed"]
        Coherence["Semantic Coherence"]
    end
    
    Layers -->|"Higher = more detail"| Separation
    Resolution -->|"640 recommended"| Detail
    Steps -->|"50 = best quality"| Detail
    CFGScale -->|"4.0 default"| Coherence
    CFGNorm -->|"True recommended"| Coherence
    Prompt -->|"Optional guidance"| Coherence
    
    Steps -->|"Lower = faster"| Speed
    Layers -->|"Higher = slower"| Speed
```

**Sources:** [src/app.py:47-91](), [README.md:44-55]()

### Resolution Settings

The `resolution` parameter [src/app.py:82]() supports two bucket sizes:

- **640** (recommended): Balance between quality and compatibility
- **1024**: Higher resolution but may require more memory

The resolution determines the internal processing size, not the output size. Output dimensions match input dimensions.

### CFG Normalization Impact

The `cfg_normalize` parameter [src/app.py:83]() affects classifier-free guidance:

- **True** (recommended): Normalizes CFG for more stable decomposition
- **False**: Raw CFG scaling, may produce more variation

When enabled [src/app.py:169](), normalization helps maintain consistent layer separation across different `true_cfg_scale` values.

### Prompt Strategy

The `prompt` parameter [src/app.py:130-135]() is **optional** and supports guidance:

- **Empty/None**: Automatic captioning based on `use_en_prompt` flag
- **Descriptive text**: Guides decomposition to emphasize specific aspects
- **Language control**: `use_en_prompt` [src/app.py:170]() selects English (True) or Chinese (False) for automatic captions

**Sources:** [src/app.py:73-85](), [README.md:44-55]()

### Parameter Optimization Guidelines

| Goal | Recommended Settings | Rationale |
|------|---------------------|-----------|
| Fast preview | `layers=3`, `steps=20`, `resolution=640` | Minimal computation while maintaining structure |
| High quality | `layers=4-6`, `steps=50`, `cfg_normalize=True` | Balanced separation with stable guidance |
| Maximum detail | `layers=8-10`, `steps=50`, `resolution=640` | Fine-grained decomposition at recommended resolution |
| Specific decomposition | Provide descriptive `prompt` | Guides model to emphasize desired separation strategy |

**Sources:** [src/app.py:47-91](), [README.md:44-55]()

---

## Integration Workflows

### End-to-End Advanced Workflow

```mermaid
sequenceDiagram
    participant User
    participant API as "Python API"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Files as "Layer Files"
    participant PowerPoint as "PowerPoint"
    participant EditUI as "Edit UI"
    
    User->>API: "Load image"
    API->>Pipeline: "Decompose: layers=8, steps=50"
    Pipeline-->>API: "8 RGBA layers"
    API->>Files: "Save as PNG files"
    
    User->>Files: "Identify complex layer"
    Files->>Pipeline: "Recursive decomposition: layers=4"
    Pipeline-->>Files: "4 sub-layers"
    
    User->>Files: "Export all layers"
    Files->>PowerPoint: "imagelist_to_pptx()"
    PowerPoint-->>User: "Download PPTX"
    
    User->>PowerPoint: "Manual operations:<br/>resize, recolor, reposition"
    PowerPoint->>Files: "Export edited layers"
    
    opt "AI-guided editing"
        User->>EditUI: "Upload layer + prompt"
        EditUI-->>User: "Edited layer with transparency"
    end
    
    User->>Files: "Composite final layers"
    Files-->>User: "Final edited image"
```

**Sources:** [README.md:76-107](), [src/app.py:1-213]()

---

This document has covered the advanced capabilities of the Qwen-Image-Layered system. For detailed subsystem documentation, see:
- [PowerPoint Export Workflow](#8.1) - Deep dive into PPTX conversion
- [Elementary Layer Operations](#8.2) - Examples of manual editing operations  
- [Recursive Decomposition Techniques](#8.3) - Best practices for multi-level decomposition

---

# Page: PowerPoint Export Workflow

# PowerPoint Export Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.py](src/app.py)

</details>



## Purpose and Scope

This document explains the PowerPoint (PPTX) export functionality that allows users to export decomposed RGBA layers as an editable PowerPoint presentation. This feature enables manual layer manipulation using standard presentation software like Microsoft PowerPoint or LibreOffice Impress, providing an alternative to programmatic editing.

For information about the decomposition process that generates the layers, see [Decomposition System](#5). For AI-powered layer editing, see [Layer Editing System](#6). For programmatic layer operations, see [Elementary Layer Operations](#8.2).

---

## System Overview

The PowerPoint export feature converts a list of RGBA layer images into a single-slide PPTX file where each layer is stacked as a separate shape object. This arrangement preserves layer independence, allowing users to manipulate individual layers (move, resize, delete, reorder) using familiar presentation software tools.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Format** | Microsoft PowerPoint (.pptx) |
| **Structure** | Single slide with stacked layers |
| **Layer Representation** | Each layer as a separate `Picture` shape |
| **Positioning** | All layers at (0, 0) coordinate, overlapping |
| **Dimensions** | Slide size matches original image dimensions |
| **Transparency** | RGBA alpha channels preserved |

**Sources:** [src/app.py:18-45]()

---

## Technical Implementation

### Core Functions

The export system consists of two primary functions:

```
export_gallery(images) -> str
    └─> imagelist_to_pptx(img_files) -> str
            ├─> px_to_emu(px, dpi=96) -> int
            ├─> Presentation()
            └─> tempfile.NamedTemporaryFile()
```

**Sources:** [src/app.py:18-45]()

### Data Flow Architecture

```mermaid
flowchart TB
    Gallery["gr.Gallery\n(Gradio Component)\nList of tuples"]
    ExportBtn["Export Button Click\nexport_btn"]
    ExportGallery["export_gallery()\nFunction"]
    ExtractPaths["Extract Image Paths\nimages = [e[0] for e in images]"]
    ImageListToPPTX["imagelist_to_pptx()\nFunction"]
    OpenFirst["Open First Image\nGet dimensions"]
    CreatePres["Create Presentation()\npython-pptx"]
    SetDims["Set Slide Dimensions\nprs.slide_width/height"]
    AddSlide["Add Blank Slide\nslide_layouts[6]"]
    LoopLayers["Loop Through Layers\nfor img_path in img_files"]
    AddPicture["Add Picture Shape\nslide.shapes.add_picture()"]
    SaveTemp["Save to Temporary File\ntempfile.NamedTemporaryFile"]
    Return["Return PPTX Path\nstr"]
    Download["gr.File\nUser Download"]
    
    Gallery --> ExportBtn
    ExportBtn --> ExportGallery
    ExportGallery --> ExtractPaths
    ExtractPaths --> ImageListToPPTX
    ImageListToPPTX --> OpenFirst
    OpenFirst --> CreatePres
    CreatePres --> SetDims
    SetDims --> AddSlide
    AddSlide --> LoopLayers
    LoopLayers --> AddPicture
    AddPicture --> LoopLayers
    LoopLayers --> SaveTemp
    SaveTemp --> Return
    Return --> Download
```

**Sources:** [src/app.py:18-45](), [src/app.py:175-182]()

---

## EMU Unit Conversion

PowerPoint uses English Metric Units (EMU) for positioning and sizing, not pixels. The conversion is essential for accurate layer placement.

### Conversion Formula

The `px_to_emu` function performs the conversion:

```
pixels → inches → EMU
```

**Calculation:**
1. Convert pixels to inches: `inches = pixels / DPI`
2. Convert inches to EMU: `emu = inches × 914400`

**Default DPI:** 96 (standard screen resolution)

**Sources:** [src/app.py:22-25]()

### Conversion Table

| Pixels (96 DPI) | Inches | EMU |
|-----------------|--------|-----|
| 96 | 1.0 | 914,400 |
| 640 | 6.67 | 6,096,000 |
| 1024 | 10.67 | 9,753,600 |
| 1920 | 20.0 | 18,288,000 |

**Sources:** [src/app.py:22-25]()

---

## Slide Creation Process

### Step-by-Step Workflow

```mermaid
sequenceDiagram
    participant F as imagelist_to_pptx
    participant PIL as PIL.Image
    participant PPTX as python-pptx
    participant FS as File System
    
    F->>PIL: Open first image (img_files[0])
    PIL-->>F: Return img_width_px, img_height_px
    
    F->>F: Convert dimensions to EMU
    Note over F: px_to_emu(img_width_px)<br/>px_to_emu(img_height_px)
    
    F->>PPTX: Create Presentation()
    F->>PPTX: Set slide_width = width_emu
    F->>PPTX: Set slide_height = height_emu
    
    F->>PPTX: Add slide with layout[6] (blank)
    
    loop For each layer in img_files
        F->>PPTX: add_picture(img_path, left=0, top=0, width, height)
        Note over F,PPTX: All layers positioned at (0,0)<br/>causing perfect stacking
    end
    
    F->>FS: Create temporary file (.pptx)
    F->>PPTX: Save presentation to temp file
    PPTX-->>FS: Write PPTX binary data
    FS-->>F: Return temp file path
```

**Sources:** [src/app.py:18-39]()

### Key Implementation Details

#### Dimension Extraction
The first image determines slide dimensions for all layers:
[src/app.py:19-20]()

#### Presentation Initialization
Uses `python-pptx` library to create a new presentation:
[src/app.py:27-29]()

#### Blank Layout Selection
Layout index `6` corresponds to a completely blank slide layout:
[src/app.py:31]()

#### Layer Stacking
All layers are added at `left=0, top=0` with identical dimensions, creating a perfect overlay:
[src/app.py:33-35]()

#### Temporary File Handling
Uses `tempfile.NamedTemporaryFile` with `delete=False` to persist the file for download:
[src/app.py:37-39]()

**Sources:** [src/app.py:18-39]()

---

## Gradio Integration

### UI Component Mapping

```mermaid
graph TB
    subgraph "Gradio UI Components"
        Input["input_image\ngr.Image"]
        RunBtn["run_button\ngr.Button('Decompose!')"]
        Gallery["gallery\ngr.Gallery(format='png')"]
        ExportBtn["export_btn\ngr.Button('Export as PPTX')"]
        ExportFile["export_file\ngr.File"]
    end
    
    subgraph "Backend Functions"
        Infer["infer()\nDecomposition Function"]
        ExportGal["export_gallery()\nPath Extraction"]
        ImgToPPTX["imagelist_to_pptx()\nPPTX Creation"]
    end
    
    Input --> RunBtn
    RunBtn --> Infer
    Infer --> Gallery
    Gallery --> ExportBtn
    ExportBtn --> ExportGal
    ExportGal --> ImgToPPTX
    ImgToPPTX --> ExportFile
```

**Sources:** [src/app.py:175-182]()

### Gallery Data Format

The Gradio Gallery component stores images as a list of tuples:
```
[
    ("path/to/layer1.png",),
    ("path/to/layer2.png",),
    ("path/to/layer3.png",),
    ...
]
```

The `export_gallery` function extracts just the file paths:
[src/app.py:42-43]()

**Sources:** [src/app.py:41-45]()

---

## Manual Editing in PowerPoint

### Layer Manipulation Capabilities

Once exported to PowerPoint, users can perform the following operations on individual layers:

| Operation | PowerPoint Action | Effect |
|-----------|-------------------|--------|
| **Reposition** | Click and drag layer | Move layer to new coordinates |
| **Resize** | Drag corner handles | Scale layer up or down |
| **Rotate** | Use rotation handle | Rotate layer around center |
| **Delete** | Select and press Delete | Remove layer from composition |
| **Reorder** | Right-click → Bring to Front/Send to Back | Change layer stacking order |
| **Duplicate** | Copy and paste layer | Create multiple instances |
| **Hide/Show** | Right-click → Hide Shape | Toggle layer visibility |

### Typical Workflow

1. **Open PPTX**: Download and open the exported `.pptx` file in PowerPoint or compatible software
2. **Select Layer**: Click on a layer to select it (selection handles appear)
3. **Identify Layer**: Use PowerPoint's Selection Pane (View → Selection Pane) to see all layers
4. **Modify Layer**: Apply desired transformations (move, resize, delete, etc.)
5. **Export Result**: Save as image or PDF to preserve the edited composition

### Advantages of PowerPoint Editing

- **Visual Interface**: Direct manipulation with immediate visual feedback
- **Familiarity**: Uses standard office software most users already know
- **Precision**: Grid snapping and alignment guides for exact positioning
- **Collaboration**: Easy to share and collaborate using standard formats
- **No Coding**: Accessible to non-technical users

**Sources:** [src/app.py:18-45]()

---

## Use Cases

### Common Scenarios

#### 1. Manual Fine-Tuning
After AI decomposition, manually adjust layer positions for perfect alignment:
- Move misaligned objects slightly
- Resize layers to better proportions
- Delete unwanted decomposition artifacts

#### 2. Creative Recombination
Rearrange layers to create new compositions:
- Change stacking order for different visual effects
- Duplicate layers for patterns or emphasis
- Hide layers to explore different combinations

#### 3. Non-Technical Editing
Enable team members without programming skills to:
- Review and adjust decompositions
- Prepare presentations using layered graphics
- Create marketing materials with editable components

#### 4. Export to Other Tools
PowerPoint serves as an intermediate format:
- Open in LibreOffice Impress (cross-platform)
- Export individual shapes as images
- Convert to PDF while preserving layers

**Sources:** [src/app.py:18-45]()

---

## Technical Specifications

### PowerPoint Format Details

| Specification | Value |
|---------------|-------|
| **File Extension** | `.pptx` |
| **MIME Type** | `application/vnd.openxmlformats-officedocument.presentationml.presentation` |
| **Library** | `python-pptx` |
| **Layout Type** | Blank layout (index 6) |
| **Slide Count** | 1 |
| **Shapes per Slide** | N (number of decomposed layers) |

### Shape Properties

Each layer is added as a `Picture` shape with the following properties:

| Property | Value | Unit |
|----------|-------|------|
| **left** | 0 | EMU |
| **top** | 0 | EMU |
| **width** | Image width converted to EMU | EMU |
| **height** | Image height converted to EMU | EMU |
| **image_path** | Path to RGBA PNG file | String |

**Sources:** [src/app.py:33-35]()

---

## Error Handling and Edge Cases

### Input Validation

The system assumes:
1. All images in `img_files` exist and are readable
2. All images have the same dimensions
3. At least one image is provided

### Temporary File Management

The function creates a temporary file with `delete=False` to ensure it persists for user download. The file is not automatically cleaned up; the operating system's temporary directory cleanup handles removal.

[src/app.py:37-39]()

### Compatibility Considerations

- **Image Format**: PNG format preserves RGBA transparency
- **PowerPoint Versions**: Compatible with PowerPoint 2007+ (Office Open XML format)
- **Cross-Platform**: Works with LibreOffice Impress, Google Slides (with limitations)

**Sources:** [src/app.py:18-45]()

---

## Related Functions

### Complete Function Reference

```mermaid
classDiagram
    class export_gallery {
        +List~Tuple~ images
        +str pptx_path
        +export_gallery(images) str
    }
    
    class imagelist_to_pptx {
        +List~str~ img_files
        +str temp_path
        +imagelist_to_pptx(img_files) str
    }
    
    class px_to_emu {
        +int px
        +int dpi
        +int emu
        +px_to_emu(px, dpi=96) int
    }
    
    class Presentation {
        +int slide_width
        +int slide_height
        +SlideLayouts slide_layouts
        +Slides slides
    }
    
    class Slide {
        +Shapes shapes
    }
    
    export_gallery --> imagelist_to_pptx : calls
    imagelist_to_pptx --> px_to_emu : uses
    imagelist_to_pptx --> Presentation : creates
    Presentation --> Slide : contains
```

**Sources:** [src/app.py:18-45]()

---

## Summary

The PowerPoint export workflow provides a bridge between AI-powered decomposition and manual editing by:

1. Converting pixel dimensions to EMU units for PowerPoint compatibility
2. Creating a single-slide presentation with layers as stacked Picture shapes
3. Preserving RGBA transparency for editable compositions
4. Returning a temporary file path for user download

This functionality enables both technical and non-technical users to manipulate decomposed layers using familiar office software, extending the system's accessibility beyond programmatic interfaces.

**Sources:** [src/app.py:18-45](), [src/app.py:175-182]()

---

# Page: Elementary Layer Operations

# Elementary Layer Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **elementary layer operations** enabled by RGBA layer decomposition. These operations—resize, reposition, recolor, and delete—are high-fidelity transformations that can be applied to individual layers without affecting other content. The physical isolation of semantic components into distinct RGBA layers ensures consistency across edits and enables precise, distortion-free manipulation.

For information about the decomposition process that produces these layers, see [RGBA Layer Decomposition](#3.1). For AI-powered layer editing capabilities, see [Complete Editing Workflow](#6.3). For exporting layers to external editing tools, see [PowerPoint Export Workflow](#8.1).

**Sources:** [README.md:12-13](), [README.md:91-98]()

---

## RGBA Layer Format Foundations

Elementary operations are enabled by the RGBA (Red, Green, Blue, Alpha) image format, where each layer contains:

| Channel | Function | Range | Purpose |
|---------|----------|-------|---------|
| R, G, B | Color information | 0-255 | Defines pixel appearance |
| Alpha | Transparency | 0-255 | 0 = fully transparent, 255 = fully opaque |

The alpha channel physically isolates layer content from the background and other layers. When layers are stacked, only opaque pixels (alpha > 0) are visible, creating the composite image. This isolation is what enables independent manipulation of each layer.

```mermaid
graph LR
    subgraph "Composite Image Formation"
        L1["Layer 1 (Background)<br/>RGBA"]
        L2["Layer 2 (Subject)<br/>RGBA"]
        L3["Layer 3 (Foreground)<br/>RGBA"]
        Composite["Final Composite<br/>Image"]
    end
    
    L1 -->|"Alpha blending"| Composite
    L2 -->|"Alpha blending"| Composite
    L3 -->|"Alpha blending"| Composite
    
    Note1["Alpha channel isolates<br/>each layer's content"]
    Note2["Operations on one layer<br/>don't affect others"]
```

**Diagram: RGBA Layer Composition Structure**

**Sources:** [README.md:11-13]()

---

## Core Elementary Operations

### Operation Overview

The Qwen-Image-Layered system naturally supports four fundamental elementary operations:

```mermaid
graph TB
    DecomposedLayers["Decomposed RGBA Layers<br/>from QwenImageLayeredPipeline"]
    
    subgraph "Elementary Operations"
        Resize["<b>Resize Operation</b><br/>Scale layer dimensions<br/>Maintain aspect ratio"]
        Reposition["<b>Reposition Operation</b><br/>Translate layer coordinates<br/>Within canvas bounds"]
        Recolor["<b>Recolor Operation</b><br/>Modify RGB channels<br/>Preserve alpha channel"]
        Delete["<b>Delete Operation</b><br/>Remove entire layer<br/>Clean removal"]
    end
    
    FinalComposite["Modified Composite<br/>Image"]
    
    DecomposedLayers --> Resize
    DecomposedLayers --> Reposition
    DecomposedLayers --> Recolor
    DecomposedLayers --> Delete
    
    Resize --> FinalComposite
    Reposition --> FinalComposite
    Recolor --> FinalComposite
    Delete --> FinalComposite
```

**Diagram: Elementary Operation Types**

**Sources:** [README.md:12-13](), [README.md:91-98]()

---

### Resize Operations

**Definition:** Scaling a layer's dimensions while maintaining aspect ratio and preventing distortion of the content.

**Key Characteristics:**
- Operates on layer dimensions independently
- Preserves alpha channel transparency boundaries
- No artifacts introduced to other layers
- Maintains visual fidelity through proper interpolation

**Implementation Approaches:**

1. **PowerPoint Method:** After exporting layers via `imagelist_to_pptx()`, resize layer objects using PowerPoint's built-in scaling tools
2. **Programmatic Method:** Use PIL/Pillow `Image.resize()` on individual layer PNG files
3. **Canvas-based Method:** Adjust layer dimensions when compositing for final output

```mermaid
flowchart LR
    subgraph "Resize Workflow"
        OrigLayer["Original Layer<br/>640x640 px<br/>RGBA"]
        ResizeOp["Resize Operation<br/>scale=0.5"]
        ResizedLayer["Resized Layer<br/>320x320 px<br/>RGBA preserved"]
        Composite["Composite with<br/>Other Layers"]
    end
    
    OrigLayer --> ResizeOp
    ResizeOp --> ResizedLayer
    ResizedLayer --> Composite
    
    Note["Alpha channel integrity<br/>maintained throughout"]
```

**Diagram: Resize Operation Workflow**

**Example Use Case:** Scaling down a subject layer to adjust visual hierarchy without affecting background elements.

**Sources:** [README.md:94-95]()

---

### Reposition Operations

**Definition:** Translating a layer's coordinates within the canvas without modifying its content or dimensions.

**Key Characteristics:**
- Changes layer (x, y) offset relative to canvas origin
- No modification to layer pixel data
- Alpha transparency enables clean overlap handling
- Full freedom of movement within canvas boundaries

**Implementation Approaches:**

1. **PowerPoint Method:** Drag-and-drop layers after `imagelist_to_pptx()` export using PowerPoint's positioning tools
2. **Programmatic Method:** Create new canvas with PIL `Image.new()` and paste layer at desired coordinates using `Image.paste(layer, (x, y), mask=layer)`
3. **Transformation Matrix Method:** Apply translation matrix to layer coordinates

```mermaid
flowchart TB
    subgraph "Reposition Workflow"
        Canvas["Canvas<br/>Fixed dimensions"]
        Layer["Layer RGBA<br/>Original position (x1, y1)"]
        Transform["Translation<br/>offset: (dx, dy)"]
        NewPos["Layer at<br/>New position (x2, y2)"]
    end
    
    Canvas --> Layer
    Layer --> Transform
    Transform --> NewPos
    NewPos --> Canvas
    
    Calc["x2 = x1 + dx<br/>y2 = y1 + dy"]
    Transform -.-> Calc
```

**Diagram: Reposition Operation Coordinates**

**Example Use Case:** Moving a foreground object to the left side of the image while keeping background and other layers fixed.

**Sources:** [README.md:97-98]()

---

### Recolor Operations

**Definition:** Modifying the RGB color channels of a layer while preserving its alpha channel and structural boundaries.

**Key Characteristics:**
- Changes RGB values only (R, G, B channels)
- Alpha channel remains unchanged (transparency preserved)
- No bleed or artifacts to adjacent layers
- Can apply color adjustments, filters, or complete color replacement

**Implementation Approaches:**

1. **PowerPoint Method:** Use PowerPoint's color adjustment tools after layer export via `imagelist_to_pptx()`
2. **Programmatic Method:** Apply color transformations using PIL `ImageOps.colorize()`, `ImageEnhance.Color()`, or direct pixel manipulation
3. **Mask-based Method:** Extract alpha as mask, apply color operations to RGB channels, then reapply alpha

```mermaid
flowchart LR
    subgraph "Recolor Workflow"
        Original["Original Layer<br/>R, G, B, A"]
        Split["Split Channels"]
        RGB["RGB Channels"]
        Alpha["Alpha Channel<br/>(preserved)"]
        ColorOp["Color Transform<br/>R' = f(R)<br/>G' = g(G)<br/>B' = h(B)"]
        NewRGB["Modified RGB<br/>R', G', B'"]
        Merge["Merge Channels"]
        Result["Recolored Layer<br/>R', G', B', A"]
    end
    
    Original --> Split
    Split --> RGB
    Split --> Alpha
    RGB --> ColorOp
    ColorOp --> NewRGB
    NewRGB --> Merge
    Alpha --> Merge
    Merge --> Result
```

**Diagram: Recolor Operation Channel Processing**

**Example Use Case:** Changing a red shirt to blue in one layer without affecting skin tones in another layer or background colors.

**Sources:** [README.md:82-83]()

---

### Delete Operations

**Definition:** Complete removal of a layer from the composition, cleanly eliminating unwanted objects.

**Key Characteristics:**
- Removes entire layer from layer stack
- No residual artifacts or blending issues
- Reveals layers below in the stacking order
- Immediate, non-destructive operation (original layers preserved)

**Implementation Approaches:**

1. **PowerPoint Method:** Delete layer slide after export via `imagelist_to_pptx()`
2. **Programmatic Method:** Exclude layer when compositing or saving final output
3. **File-based Method:** Simply omit the layer PNG file from the composition pipeline

```mermaid
flowchart TB
    subgraph "Before Deletion"
        B1["Layer 1: Background"]
        B2["Layer 2: Subject"]
        B3["Layer 3: Unwanted Object"]
        B4["Layer 4: Foreground"]
        BC["Composite with<br/>All Layers"]
    end
    
    subgraph "After Deletion"
        A1["Layer 1: Background"]
        A2["Layer 2: Subject"]
        A3["Layer 3: Deleted"]
        A4["Layer 4: Foreground"]
        AC["Composite without<br/>Layer 3"]
    end
    
    B1 --> BC
    B2 --> BC
    B3 --> BC
    B4 --> BC
    
    BC --> A1
    BC --> A2
    A3
    BC --> A4
    
    A1 --> AC
    A2 --> AC
    A4 --> AC
    
    style A3 fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

**Diagram: Delete Operation Effect on Layer Stack**

**Example Use Case:** Removing an unwanted person from a photo by deleting their layer, revealing the clean background beneath.

**Sources:** [README.md:91-92]()

---

## Implementation Pathways

### PowerPoint-Based Editing

After decomposition, the `imagelist_to_pptx()` function exports layers to PowerPoint format, enabling manual elementary operations:

**File Reference:** [src/app.py]() contains the PowerPoint export functionality.

**Workflow:**
1. Decompose image using `QwenImageLayeredPipeline`
2. Export layers via `imagelist_to_pptx()` - see [PowerPoint Export Workflow](#8.1)
3. Open .pptx file in Microsoft PowerPoint or compatible software
4. Perform operations:
   - **Resize:** Select layer object, drag corner handles or use Format > Size controls
   - **Reposition:** Drag layer to new location or use alignment tools
   - **Recolor:** Use Format > Color tools or Picture Tools > Corrections
   - **Delete:** Select layer slide and press Delete key

**Advantages:**
- No programming required
- Intuitive visual interface
- Immediate preview of results
- Industry-standard tool familiarity

**Sources:** [README.md:66-67](), [src/app.py]()

---

### Programmatic Manipulation

For automated or batch processing, users can manipulate RGBA layer PNG files directly using Python:

```mermaid
flowchart TB
    subgraph "Programmatic Pipeline"
        Load["Load Layer PNG<br/>PIL.Image.open()"]
        Operation["Apply Operation<br/>resize() / paste()<br/>point() / None"]
        Save["Save Modified Layer<br/>Image.save()"]
        Composite["Composite All Layers<br/>Image.alpha_composite()"]
    end
    
    LayerFile["Layer PNG File<br/>e.g., 0.png"]
    Modified["Modified Layer<br/>In Memory"]
    Output["Final Composite<br/>Image"]
    
    LayerFile --> Load
    Load --> Operation
    Operation --> Modified
    Modified --> Save
    Modified --> Composite
    Composite --> Output
```

**Diagram: Programmatic Operation Flow**

**Common PIL/Pillow Methods:**

| Operation | PIL Method | Key Parameters |
|-----------|-----------|----------------|
| Resize | `Image.resize()` | `size=(width, height)`, `resample=Image.LANCZOS` |
| Reposition | `Image.paste()` | `box=(x, y)`, `mask=alpha_channel` |
| Recolor | `ImageOps.colorize()` or pixel manipulation | `black`, `white`, or direct pixel access |
| Delete | Skip in composition | Simply don't include layer in final composite |

**Example Code Pattern:**

```python
# Resize operation
from PIL import Image
layer = Image.open("layer_2.png").convert("RGBA")
resized_layer = layer.resize((320, 320), Image.LANCZOS)
resized_layer.save("layer_2_resized.png")

# Reposition operation
canvas = Image.new("RGBA", (640, 640), (255, 255, 255, 0))
canvas.paste(layer, (100, 100), mask=layer)  # Move to (100, 100)

# Delete operation
# Simply exclude from composition list
layers_to_composite = [layer_0, layer_1, layer_3]  # Skip layer_2
```

**Sources:** Pipeline output structure documented throughout codebase

---

### Third-Party Tool Integration

RGBA PNG layers are compatible with standard image editing software:

| Tool | Capabilities | Use Case |
|------|--------------|----------|
| Adobe Photoshop | All operations with advanced features | Professional editing workflows |
| GIMP | All operations, open-source | Free alternative to Photoshop |
| PowerPoint/Keynote | Basic operations, layout control | Quick adjustments, presentations |
| Python PIL/Pillow | All operations, scriptable | Automation, batch processing |
| Canvas-based editors (Canva, Figma) | Basic operations, design tools | Design and layout work |

**Sources:** Standard RGBA format compatibility

---

## Operation Characteristics Comparison

| Operation | Modifies Pixels | Modifies Position | Modifies Dimensions | Preserves Alpha | Difficulty |
|-----------|----------------|-------------------|---------------------|-----------------|------------|
| **Resize** | No (resamples) | No | Yes | Yes | Low |
| **Reposition** | No | Yes | No | Yes | Very Low |
| **Recolor** | Yes (RGB only) | No | No | Yes | Low-Medium |
| **Delete** | N/A (removes layer) | N/A | N/A | N/A | Very Low |

**Key Advantages:**

1. **Consistency Guarantee:** Physical layer isolation ensures edits to one layer cannot affect others
2. **High Fidelity:** RGBA format preserves exact transparency boundaries without artifacts
3. **Non-Destructive:** Original decomposed layers remain unchanged; operations are applied to copies
4. **Composability:** Multiple operations can be chained sequentially or applied to different layers simultaneously

**Sources:** [README.md:12-13]()

---

## Advanced Considerations

### Alpha Channel Preservation

All elementary operations must preserve alpha channel integrity to maintain layer isolation:

```mermaid
flowchart LR
    subgraph "Operation Requirements"
        Input["Input Layer<br/>Valid alpha channel"]
        Check["Verify Alpha<br/>Preservation"]
        Output["Output Layer<br/>Valid alpha channel"]
        Error["Invalid Operation<br/>Alpha corrupted"]
    end
    
    Input --> Check
    Check -->|"Alpha preserved"| Output
    Check -->|"Alpha lost"| Error
    
    Note["Alpha channel defines<br/>layer boundaries"]
```

**Diagram: Alpha Channel Integrity Validation**

**Best Practices:**
- Always work with RGBA mode, not RGB
- Use `convert("RGBA")` to ensure mode consistency
- When compositing, use alpha-aware methods like `Image.alpha_composite()`
- Verify alpha channel exists before operations: `image.mode == "RGBA"`

**Sources:** Standard RGBA image processing requirements

---

### Layer Order Management

When performing operations across multiple layers, stacking order affects final output:

**Bottom-to-Top Compositing Order:**
1. Background layers (typically opaque or semi-transparent bases)
2. Mid-ground layers (main subjects)
3. Foreground layers (overlays, text, decorative elements)

Operations like reposition must consider overlap with other layers based on z-order.

**Sources:** Standard layer compositing principles

---

## Practical Application Examples

### Example 1: Object Size Adjustment

**Scenario:** Resize a person in Layer 2 to be smaller while keeping background (Layer 1) and foreground elements (Layer 3) unchanged.

**Steps:**
1. Load Layer 2: `layer_2 = Image.open("2.png")`
2. Calculate new dimensions: `new_size = (int(layer_2.width * 0.7), int(layer_2.height * 0.7))`
3. Resize: `resized = layer_2.resize(new_size, Image.LANCZOS)`
4. Center in canvas: Create new canvas, paste at calculated offset
5. Composite with other layers

**Result:** Person appears smaller without any distortion or artifacts affecting other layers.

**Sources:** [README.md:94-95]()

---

### Example 2: Object Repositioning

**Scenario:** Move a decorative element from the right side to the left side of the image.

**Steps:**
1. Load target layer
2. Create canvas matching original dimensions
3. Calculate new position: `new_x = original_x - horizontal_offset`
4. Paste layer at new coordinates using alpha mask
5. Composite all layers in order

**Result:** Element moved cleanly without leaving remnants or affecting other content.

**Sources:** [README.md:97-98]()

---

### Example 3: Clean Object Removal

**Scenario:** Delete an unwanted person (Layer 3) from a group photo.

**Steps:**
1. Identify layer containing unwanted person
2. Exclude layer from composition list
3. Composite remaining layers: `[Layer 1, Layer 2, Layer 4]`
4. Export final result

**Result:** Person completely removed with no traces, revealing clean background.

**Sources:** [README.md:91-92]()

---

## System Integration

```mermaid
flowchart TB
    subgraph "Decomposition Phase"
        Input["Input Image"]
        Pipeline["QwenImageLayeredPipeline"]
        Layers["RGBA Layers<br/>0.png, 1.png, ..."]
    end
    
    subgraph "Elementary Operations Phase"
        LoadLayers["Load Individual<br/>Layer Files"]
        SelectOp["Select Operation<br/>Type"]
        ApplyOp["Apply Operation"]
        ModifiedLayers["Modified Layer<br/>Set"]
    end
    
    subgraph "Composition Phase"
        Composite["Composite Layers<br/>alpha_composite()"]
        Final["Final Edited<br/>Image"]
    end
    
    Input --> Pipeline
    Pipeline --> Layers
    Layers --> LoadLayers
    LoadLayers --> SelectOp
    SelectOp --> ApplyOp
    ApplyOp --> ModifiedLayers
    ModifiedLayers --> Composite
    Composite --> Final
    
    Export["Export to PPTX<br/>imagelist_to_pptx()"]
    Layers -.->|"Optional"| Export
```

**Diagram: Elementary Operations in Overall System Workflow**

Elementary operations integrate into the complete Qwen-Image-Layered workflow as the manipulation phase between decomposition and final composition. Users can apply these operations through various interfaces (PowerPoint, Python, third-party tools) depending on their needs.

**Sources:** [README.md:11-13](), [src/app.py]()

---

## Summary

Elementary layer operations form the foundation of the Qwen-Image-Layered system's editing capabilities. By physically isolating image components into RGBA layers, the system enables four core operations:

1. **Resize:** Scale layers without distortion
2. **Reposition:** Move layers within the canvas
3. **Recolor:** Adjust colors while preserving structure
4. **Delete:** Remove layers cleanly

These operations are high-fidelity, consistent, and non-destructive due to the alpha channel's physical isolation of layer content. Users can perform operations through PowerPoint export, programmatic manipulation with PIL/Pillow, or standard image editing software.

**Sources:** [README.md:11-13](), [README.md:82-98]()

---

# Page: Recursive Decomposition Techniques

# Recursive Decomposition Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the recursive decomposition capability of the Qwen-Image-Layered system, which enables infinite granularity in layer separation by repeatedly decomposing individual layers into sub-layers. This advanced technique allows users to achieve progressively finer-grained control over image components by applying the decomposition process hierarchically.

For information about the basic decomposition process and layer count configuration, see [Variable and Recursive Decomposition](#3.3). For details on the underlying decomposition pipeline, see [QwenImageLayeredPipeline Architecture](#5.1).

**Sources:** [README.md:100-108]()

---

## Conceptual Overview

Recursive decomposition extends the standard single-pass decomposition by treating any output layer as a potential input for further decomposition. While standard decomposition divides an image into N layers in one operation, recursive decomposition enables hierarchical separation where layers can be progressively refined into sub-components.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Hierarchical Structure** | Layers can be decomposed into sub-layers, forming a tree structure of semantic components |
| **Infinite Granularity** | Decomposition can be repeated indefinitely on any layer, limited only by meaningful content |
| **Independent Processing** | Each layer is treated as a standalone RGBA image during recursive decomposition |
| **Preserved Transparency** | Alpha channels from parent layers are maintained and inherited by sub-layers |

### Recursive vs. Single-Pass Decomposition

```mermaid
graph TB
    subgraph SinglePass["Single-Pass Decomposition"]
        Input1["Input Image"]
        Pipeline1["QwenImageLayeredPipeline<br/>layers=4"]
        L1["Layer 1"]
        L2["Layer 2"]
        L3["Layer 3"]
        L4["Layer 4"]
        
        Input1 --> Pipeline1
        Pipeline1 --> L1
        Pipeline1 --> L2
        Pipeline1 --> L3
        Pipeline1 --> L4
    end
    
    subgraph Recursive["Recursive Decomposition"]
        Input2["Input Image"]
        Pipeline2["QwenImageLayeredPipeline<br/>layers=3"]
        L2_1["Layer 1"]
        L2_2["Layer 2"]
        L2_3["Layer 3"]
        
        Pipeline3["QwenImageLayeredPipeline<br/>layers=2<br/>(on Layer 2)"]
        L2_2_1["Layer 2.1"]
        L2_2_2["Layer 2.2"]
        
        Input2 --> Pipeline2
        Pipeline2 --> L2_1
        Pipeline2 --> L2_2
        Pipeline2 --> L2_3
        
        L2_2 --> Pipeline3
        Pipeline3 --> L2_2_1
        Pipeline3 --> L2_2_2
    end
```

**Sources:** [README.md:100-108]()

---

## Technical Workflow

Recursive decomposition leverages the same `QwenImageLayeredPipeline` used for standard decomposition but applies it iteratively to selected layers. The process maintains consistency by treating each layer as a valid RGBA input.

### Step-by-Step Recursive Process

```mermaid
flowchart TD
    Start["Input: Original Image"]
    
    FirstDecomp["First Decomposition<br/>QwenImageLayeredPipeline<br/>layers=N"]
    
    Evaluate["Evaluate Layers<br/>Identify Complex Layers"]
    
    SelectLayer["Select Target Layer<br/>for Further Decomposition"]
    
    CheckContent{"Does Layer<br/>Have Sufficient<br/>Content?"}
    
    SecondDecomp["Recursive Decomposition<br/>QwenImageLayeredPipeline<br/>layers=M"]
    
    SubLayers["Sub-Layer Set<br/>(M sub-components)"]
    
    MoreLayers{"More Layers<br/>to Decompose?"}
    
    Reassemble["Optional: Reassemble<br/>All Layers & Sub-Layers"]
    
    Output["Output: Hierarchical<br/>Layer Structure"]
    
    Start --> FirstDecomp
    FirstDecomp --> Evaluate
    Evaluate --> SelectLayer
    SelectLayer --> CheckContent
    
    CheckContent -->|Yes| SecondDecomp
    CheckContent -->|No| MoreLayers
    
    SecondDecomp --> SubLayers
    SubLayers --> MoreLayers
    
    MoreLayers -->|Yes| SelectLayer
    MoreLayers -->|No| Reassemble
    
    Reassemble --> Output
```

**Sources:** [README.md:105-108]()

---

## Implementation Approach

Recursive decomposition is implemented by calling `QwenImageLayeredPipeline` multiple times, using output layers as inputs for subsequent decomposition operations. The pipeline does not have explicit recursive support built-in; instead, users orchestrate the recursion manually.

### Pipeline Initialization

The same pipeline instance used for initial decomposition can be reused for recursive operations:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline once
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)
```

### Recursive Decomposition Pattern

The following pseudocode demonstrates the recursive decomposition pattern:

```python
# Step 1: Perform initial decomposition
first_pass_inputs = {
    "image": original_image,  # RGBA format
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,  # Initial layer count
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}

with torch.inference_mode():
    first_output = pipeline(**first_pass_inputs)
    first_level_layers = first_output.images[0]

# Step 2: Select a layer for recursive decomposition
# For example, decompose layer at index 1
target_layer = first_level_layers[1]

# Step 3: Apply recursive decomposition
second_pass_inputs = {
    "image": target_layer,  # Use layer as input
    "generator": torch.Generator(device='cuda').manual_seed(888),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 3,  # Sub-layer count
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}

with torch.inference_mode():
    second_output = pipeline(**second_pass_inputs)
    sub_layers = second_output.images[0]
```

**Sources:** [README.md:34-63]()

### Code-Level Integration

```mermaid
graph LR
    UserCode["User Code<br/>(Orchestration)"]
    
    Pipeline["QwenImageLayeredPipeline<br/>from diffusers"]
    
    FirstCall["pipeline(**inputs)<br/>First Decomposition"]
    
    LayerStorage["first_level_layers<br/>(List of PIL Images)"]
    
    SecondCall["pipeline(**inputs)<br/>Recursive Decomposition"]
    
    SubLayerStorage["sub_layers<br/>(List of PIL Images)"]
    
    UserCode --> FirstCall
    FirstCall --> Pipeline
    Pipeline --> LayerStorage
    
    LayerStorage --> SecondCall
    SecondCall --> Pipeline
    Pipeline --> SubLayerStorage
    
    SubLayerStorage --> UserCode
```

The key architectural point is that `QwenImageLayeredPipeline` treats each input identically, regardless of whether it originates from the original image or a previously decomposed layer. The RGBA format ensures transparency information is preserved across recursive operations.

**Sources:** [README.md:35-63]()

---

## Hierarchical Layer Management

Managing the resulting hierarchical structure requires careful organization of layers and their parent-child relationships.

### Layer Hierarchy Data Structure

While the codebase does not provide explicit data structures for hierarchical layers, users typically organize results using nested lists or dictionaries:

```python
# Example structure for tracking hierarchy
hierarchy = {
    'root': {
        'image': original_image,
        'layers': [
            {'index': 0, 'image': layer_0, 'sub_layers': None},
            {'index': 1, 'image': layer_1, 'sub_layers': [
                {'index': 0, 'image': layer_1_0},
                {'index': 1, 'image': layer_1_1},
                {'index': 2, 'image': layer_1_2},
            ]},
            {'index': 2, 'image': layer_2, 'sub_layers': None},
            {'index': 3, 'image': layer_3, 'sub_layers': None},
        ]
    }
}
```

### File Naming Convention

When saving recursively decomposed layers, a hierarchical naming scheme helps maintain organization:

```python
# First-level layers
layer_0.png
layer_1.png
layer_2.png
layer_3.png

# Sub-layers of layer_1
layer_1_0.png
layer_1_1.png
layer_1_2.png

# Sub-sub-layers of layer_1_1
layer_1_1_0.png
layer_1_1_1.png
```

**Sources:** [README.md:61-62]()

---

## Use Cases and Applications

Recursive decomposition is particularly valuable in scenarios requiring fine-grained control over complex image regions.

### Common Use Cases

| Use Case | Description | Decomposition Strategy |
|----------|-------------|----------------------|
| **Complex Object Refinement** | Separate intricate objects (e.g., person with accessories) into individual components | Initial decomposition isolates object; recursive pass separates accessories |
| **Text Layer Isolation** | Isolate individual text elements from a layer containing multiple text objects | First pass separates text from non-text; second pass separates individual text elements |
| **Layered Backgrounds** | Decompose background into foreground/midground/background components | Initial pass separates subject from background; recursive pass decomposes background depth |
| **Composite Object Editing** | Enable granular editing of objects with multiple semantic parts | Recursive decomposition down to atomic editable components |
| **Progressive Simplification** | Create multiple levels of detail for different editing workflows | Each recursion level provides different granularity options |

### Example: Person with Accessories

```mermaid
graph TB
    Original["Original Image:<br/>Person with Hat, Glasses, Jacket"]
    
    L1["Layer 1: Background"]
    L2["Layer 2: Person with Accessories"]
    L3["Layer 3: Text/Logo"]
    
    L2_1["Layer 2.1: Base Person"]
    L2_2["Layer 2.2: Hat"]
    L2_3["Layer 2.3: Glasses"]
    L2_4["Layer 2.4: Jacket Details"]
    
    Original --> L1
    Original --> L2
    Original --> L3
    
    L2 --> L2_1
    L2 --> L2_2
    L2 --> L2_3
    L2 --> L2_4
    
    Note1["First Decomposition:<br/>layers=3"]
    Note2["Recursive Decomposition on Layer 2:<br/>layers=4"]
    
    style L2 stroke-width:3px
```

**Sources:** [README.md:100-108]()

---

## Best Practices and Considerations

Successful recursive decomposition requires understanding the model's capabilities and limitations.

### Layer Selection Criteria

Not all layers benefit from recursive decomposition. Consider the following criteria when selecting layers for further decomposition:

| Criterion | Evaluation | Action |
|-----------|------------|--------|
| **Visual Complexity** | Layer contains multiple distinct semantic components | Good candidate for recursion |
| **Content Sufficiency** | Layer has minimal or simple content | Skip recursion; already sufficiently decomposed |
| **Semantic Cohesion** | Components in layer are tightly coupled conceptually | May require higher layer count in recursion |
| **Transparency Coverage** | Layer has significant transparent areas | Ensure resolution is sufficient to capture remaining content |

### Parameter Recommendations

Different parameters may be optimal for recursive versus initial decomposition:

```python
# Initial decomposition: broader semantic separation
initial_params = {
    "layers": 3-5,           # Moderate layer count
    "resolution": 640,        # Standard resolution
    "num_inference_steps": 50,
    "true_cfg_scale": 4.0,
}

# Recursive decomposition: finer-grained separation
recursive_params = {
    "layers": 2-4,           # Fewer layers per recursion
    "resolution": 640,        # Maintain resolution
    "num_inference_steps": 50,
    "true_cfg_scale": 4.0,    # May experiment with higher values
}
```

### Computational Considerations

Each recursive decomposition operation is a full inference pass through the model:

- **Memory**: Each recursion maintains previous layers in memory while generating new ones
- **Time**: Inference time scales linearly with the number of recursive operations
- **Storage**: Total layers grow exponentially with recursion depth (N layers × M sub-layers = N*M total)

```mermaid
graph LR
    Depth0["Depth 0:<br/>1 image"]
    Depth1["Depth 1:<br/>4 layers"]
    Depth2["Depth 2:<br/>4 + (1×3) = 7 total"]
    Depth3["Depth 3:<br/>7 + (1×2) = 9 total"]
    
    Depth0 -->|"decompose<br/>layers=4"| Depth1
    Depth1 -->|"decompose layer 1<br/>layers=3"| Depth2
    Depth2 -->|"decompose layer 1.1<br/>layers=2"| Depth3
```

**Sources:** [README.md:44-55]()

### Seed Management

Using different random seeds for recursive operations can provide variation in decomposition strategies:

```python
# Maintain consistency across hierarchy
generator_initial = torch.Generator(device='cuda').manual_seed(777)

# Use derived seeds for sub-layers to maintain reproducibility
generator_layer_0 = torch.Generator(device='cuda').manual_seed(777_0)
generator_layer_1 = torch.Generator(device='cuda').manual_seed(777_1)
```

**Sources:** [README.md:46]()

---

## Integration with Editing Workflow

Recursively decomposed layers integrate seamlessly with the layer editing system, enabling precise control over specific sub-components.

### Recursive Decomposition + Editing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant DecompPipe as QwenImageLayeredPipeline
    participant Storage as Layer Storage
    participant EditUI as Edit Interface
    participant EditPipe as QwenImageEditPlusPipeline
    
    User->>DecompPipe: Initial decomposition (4 layers)
    DecompPipe-->>Storage: Store layers [0-3]
    
    User->>Storage: Select layer 1 for recursion
    Storage->>DecompPipe: Recursive decomposition (3 layers)
    DecompPipe-->>Storage: Store sub-layers [1.0, 1.1, 1.2]
    
    User->>Storage: Select layer 1.1 for editing
    Storage->>EditUI: Upload sub-layer 1.1 + prompt
    EditUI->>EditPipe: Generate edited version
    EditPipe-->>Storage: Store edited sub-layer 1.1
    
    Note over User,Storage: Final composition uses:<br/>layers [0, 1.0, 1.1_edited, 1.2, 2, 3]
```

By combining recursive decomposition with the editing capabilities described in [Complete Editing Workflow](#6.3), users can achieve highly targeted modifications while maintaining consistency across the entire image.

**Sources:** [README.md:71-74](), [README.md:100-108]()

---

## Limitations and Edge Cases

### Content Limitations

- **Minimal Content**: Layers with insufficient content may not decompose meaningfully
- **Transparency Dominance**: Layers that are mostly transparent may not provide enough visual information for effective recursive decomposition
- **Semantic Boundaries**: The model may struggle to further separate layers that are already semantically atomic

### Technical Limitations

- **Resolution Constraints**: The `resolution` parameter (640 or 1024) affects the detail level available for recursive decomposition
- **Recursion Depth**: Practical recursion depth is typically limited to 2-3 levels before layers become too simple to decompose further
- **RGBA Preservation**: Each recursion level must maintain proper RGBA format; incorrect handling breaks the chain

**Sources:** [README.md:52]()

---

## Summary

Recursive decomposition extends the standard layer decomposition capability by enabling hierarchical separation of image components. Key takeaways:

- **Implementation**: Achieved by repeatedly calling `QwenImageLayeredPipeline` with previous layer outputs as inputs
- **Flexibility**: Provides infinite granularity limited only by content complexity
- **Organization**: Requires manual management of layer hierarchy through naming conventions or data structures
- **Use Cases**: Most valuable for complex objects requiring fine-grained component isolation
- **Integration**: Seamlessly combines with elementary operations ([Elementary Layer Operations](#8.2)) and editing workflows ([Layer Editing System](#6))

**Sources:** [README.md:100-108]()

---

# Page: Examples and Test Assets

# Examples and Test Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/test_images/1.png](assets/test_images/1.png)
- [assets/test_images/2.png](assets/test_images/2.png)

</details>



This page documents the test images and example assets included with the Qwen-Image-Layered repository, and demonstrates how to use them for decomposition and editing workflows. These assets serve as sample data for testing the system's capabilities and as reference examples for users getting started with the pipelines.

For information about the decomposition pipeline parameters and configuration, see [Input Parameters Reference](#5.2). For details on the complete editing workflow, see [Complete Editing Workflow](#6.3).

---

## Test Asset Organization

The repository includes test images organized in the file system to support both decomposition and editing workflows. These assets demonstrate the system's capability to handle various image types and compositions.

```mermaid
graph TB
    subgraph "Test Asset Structure"
        AssetsDir["assets/ or asserts/"]
        TestImagesDir["test_images/"]
        ImageFiles["*.png files<br/>(13 test images)"]
    end
    
    subgraph "Usage in Code"
        READMEExample["README.md:43<br/>Quick Start Example"]
        AppPy["src/app.py<br/>Decomposition Interface"]
        Examples["Example Workflows"]
    end
    
    subgraph "Pipelines"
        DecompPipeline["QwenImageLayeredPipeline"]
        EditPipeline["QwenImageEditPlusPipeline"]
    end
    
    AssetsDir --> TestImagesDir
    TestImagesDir --> ImageFiles
    
    ImageFiles -.->|"loaded by"| READMEExample
    ImageFiles -.->|"processed by"| DecompPipeline
    ImageFiles -.->|"uploaded to"| AppPy
    
    DecompPipeline --> Examples
    EditPipeline --> Examples
    
    READMEExample -.->|"demonstrates"| DecompPipeline
```

**Sources:** [README.md:43]()

### File System Location

The test images are located in the `assets/test_images/` directory (note: the README.md example at line 43 references `asserts/test_images/`, which may be a path variation). The repository contains 13 sample PNG images that demonstrate various scenarios the decomposition system can handle.

**Sources:** [README.md:43](), Diagram 1 from system architecture

---

## Test Image Gallery

The repository includes 13 test images in `assets/test_images/*.png` format. These images represent diverse compositions suitable for layer decomposition:

| Image File | Description | Use Case |
|------------|-------------|----------|
| `1.png` | Reference image used in README quick start | Basic decomposition example |
| `2.png` through `13.png` | Various test images | Testing different image compositions |

All test images are in PNG format and should be converted to RGBA format before processing, as demonstrated in the quick start example:

```python
from PIL import Image
image = Image.open("asserts/test_images/1.png").convert("RGBA")
```

**Sources:** [README.md:43](), [README.md:66-74]()

### Image Format Requirements

| Property | Requirement | Notes |
|----------|-------------|-------|
| Format | PNG | Loaded via PIL.Image |
| Color Mode | RGBA | Use `.convert("RGBA")` |
| Resolution | Variable | System supports 640 or 1024 buckets |
| Content | Various | Real-world images with decomposable elements |

**Sources:** [README.md:43-44](), [README.md:52]()

---

## Usage Examples and Demos

This section provides concrete examples of how to use the test images with the decomposition and editing pipelines. Each example includes code snippets and describes the expected workflow.

```mermaid
flowchart TB
    subgraph "Example Workflow Pipeline"
        LoadImage["Load Test Image<br/>Image.open('assets/test_images/1.png')"]
        ConvertRGBA["Convert to RGBA<br/>image.convert('RGBA')"]
        SetupPipeline["Initialize Pipeline<br/>QwenImageLayeredPipeline.from_pretrained()"]
        ConfigParams["Configure Parameters<br/>layers, resolution, steps"]
        RunDecomp["Run Decomposition<br/>pipeline(**inputs)"]
        SaveLayers["Save Layers<br/>image.save(f'{i}.png')"]
    end
    
    subgraph "Optional Editing"
        EditLayer["Edit Individual Layer<br/>edit_rgba_image.py"]
        Composite["View Composite Result"]
    end
    
    LoadImage --> ConvertRGBA
    ConvertRGBA --> SetupPipeline
    SetupPipeline --> ConfigParams
    ConfigParams --> RunDecomp
    RunDecomp --> SaveLayers
    SaveLayers -.->|"optional"| EditLayer
    EditLayer --> Composite
```

**Sources:** [README.md:34-63](), [README.md:66-74]()

### Basic Decomposition Example

The primary example demonstrates decomposing a test image into 4 RGBA layers:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)

# Load test image
image = Image.open("asserts/test_images/1.png").convert("RGBA")

# Configure decomposition parameters
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,      # Using different bucket (640, 1024)
    "cfg_normalize": True,  # Whether enable cfg normalization
    "use_en_prompt": True,  # Automatic caption language
}

# Run decomposition
with torch.inference_mode():
    output = pipeline(**inputs)
    output_image = output.images[0]

# Save individual layers
for i, image in enumerate(output_image):
    image.save(f"{i}.png")
```

**Sources:** [README.md:34-63]()

### Parameter Configuration for Test Images

The example above uses recommended parameter values for test images:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `layers` | `4` | Number of RGBA layers to generate |
| `resolution` | `640` | Recommended bucket size for this version |
| `num_inference_steps` | `50` | Inference steps for quality |
| `true_cfg_scale` | `4.0` | Guidance scale |
| `cfg_normalize` | `True` | Enable CFG normalization |
| `generator` | `manual_seed(777)` | Reproducible results |

**Sources:** [README.md:44-55]()

---

## Showcase Examples

The README demonstrates several real-world applications using test images. While the specific test images used are not explicitly identified, the showcase illustrates the system's capabilities.

### Decomposition and Editing Scenarios

```mermaid
graph LR
    subgraph "Showcase Applications"
        Original["Original Image<br/>(from test assets)"]
        Decomposed["Decomposed Layers<br/>(N RGBA layers)"]
        
        Recolor["Recolor Operation<br/>Modify layer color"]
        Replace["Replace Operation<br/>Change subject"]
        TextEdit["Text Revision<br/>Edit text content"]
        Delete["Delete Operation<br/>Remove object"]
        Resize["Resize Operation<br/>Scale object"]
        Move["Reposition Operation<br/>Move object"]
    end
    
    Original --> Decomposed
    Decomposed --> Recolor
    Decomposed --> Replace
    Decomposed --> TextEdit
    Decomposed --> Delete
    Decomposed --> Resize
    Decomposed --> Move
```

**Sources:** [README.md:76-99]()

### Example 1: Layer Recoloring

The showcase demonstrates recoloring a specific layer while keeping all other content untouched. This exemplifies the inherent editability enabled by layer separation.

**Process:**
1. Decompose image into layers
2. Select target layer (e.g., first layer)
3. Apply recolor operation to isolated layer
4. Composite layers to view result

**Sources:** [README.md:82-83]()

### Example 2: Subject Replacement

Replacing a subject (e.g., "girl to boy") using the editing pipeline:

**Process:**
1. Decompose image into layers
2. Isolate layer containing subject
3. Use `QwenImageEditPlusPipeline` with text prompt
4. Apply RMBG-2.0 for background removal
5. Replace original layer with edited version

**Relevant Code Reference:**
- Editing interface: [src/tool/edit_rgba_image.py]()
- Edit pipeline: `QwenImageEditPlusPipeline`
- Background removal: RMBG-2.0

**Sources:** [README.md:85-86](), [README.md:71-74]()

### Example 3: Text Content Revision

Revising text within an image (e.g., changing to "Qwen-Image"):

**Process:**
1. Decompose to isolate text layer
2. Edit text layer using `QwenImageEditPlusPipeline`
3. Maintain transparency with RMBG-2.0
4. Composite updated layers

**Sources:** [README.md:88-89]()

### Example 4: Elementary Operations

The layer structure naturally supports high-fidelity elementary operations:

| Operation | Description | Benefit |
|-----------|-------------|---------|
| **Delete** | Remove unwanted objects cleanly | Physical isolation prevents artifacts |
| **Resize** | Scale objects without distortion | Independent layer transformation |
| **Reposition** | Move objects freely within canvas | No impact on other layers |
| **Recolor** | Change colors of specific elements | Isolated color modification |

**Sources:** [README.md:91-98]()

---

## Variable Layer Decomposition Examples

The system supports flexible layer counts, demonstrated through variable-layer decomposition examples.

```mermaid
graph TB
    subgraph "Variable Layer Example"
        TestImage["Same Test Image"]
        Config3["layers=3"]
        Config8["layers=8"]
        
        Result3["3-Layer Decomposition<br/>(coarser separation)"]
        Result8["8-Layer Decomposition<br/>(finer separation)"]
    end
    
    TestImage --> Config3
    TestImage --> Config8
    Config3 --> Result3
    Config8 --> Result8
```

### Example: 3 vs 8 Layer Decomposition

Using the same test image with different `layers` parameter values:

**3-Layer Configuration:**
```python
inputs = {
    "image": image,
    "layers": 3,
    # ... other parameters
}
```

**8-Layer Configuration:**
```python
inputs = {
    "image": image,
    "layers": 8,
    # ... other parameters
}
```

The variable layer capability allows users to adjust granularity based on image complexity and editing needs.

**Sources:** [README.md:101-103]()

---

## Recursive Decomposition Example

Individual layers can themselves be further decomposed, enabling infinite granularity.

```mermaid
flowchart TB
    Original["Original Test Image"]
    FirstDecomp["First Decomposition<br/>(e.g., 4 layers)"]
    Layer1["Layer 1"]
    Layer2["Layer 2"]
    Layer3["Layer 3"]
    Layer4["Layer 4"]
    
    SecondDecomp["Second Decomposition<br/>(decompose Layer 2)"]
    SubLayer1["Sub-layer 2.1"]
    SubLayer2["Sub-layer 2.2"]
    SubLayer3["Sub-layer 2.3"]
    
    Original --> FirstDecomp
    FirstDecomp --> Layer1
    FirstDecomp --> Layer2
    FirstDecomp --> Layer3
    FirstDecomp --> Layer4
    
    Layer2 --> SecondDecomp
    SecondDecomp --> SubLayer1
    SecondDecomp --> SubLayer2
    SecondDecomp --> SubLayer3
```

### Recursive Workflow

**Step 1: Initial Decomposition**
```python
# Decompose original test image
output = pipeline(image=test_image, layers=4, **params)
initial_layers = output.images[0]
```

**Step 2: Select and Re-decompose Layer**
```python
# Select specific layer for further decomposition
target_layer = initial_layers[1]  # e.g., Layer 2

# Decompose the selected layer
sub_output = pipeline(image=target_layer, layers=3, **params)
sub_layers = sub_output.images[0]
```

This recursive capability enables users to achieve infinite decomposition granularity for complex editing scenarios.

**Sources:** [README.md:105-107]()

---

## Web Interface Testing

The Gradio-based web interfaces provide interactive ways to test with the example images.

### Decomposition Interface

Launch the decomposition web UI to interactively test with any image:

```bash
python src/app.py
```

**Features:**
- Upload test images or use custom images
- Adjust decomposition parameters (layers, resolution, steps)
- View decomposed layers in gallery
- Export to PPTX for manual editing

**Sources:** [README.md:66-69]()

### Editing Interface

Launch the editing web UI to modify individual RGBA layers:

```bash
python src/tool/edit_rgba_image.py
```

**Features:**
- Upload RGBA layer (e.g., decomposed layer)
- Enter text prompt for editing
- Uses `QwenImageEditPlusPipeline` for generation
- Applies RMBG-2.0 for background removal
- Download edited RGBA layer

**Sources:** [README.md:71-74]()

---

## Code Entity Reference

The following table maps example workflows to specific code entities:

| Workflow Component | Code Entity | Location |
|--------------------|-------------|----------|
| Pipeline initialization | `QwenImageLayeredPipeline.from_pretrained()` | diffusers library |
| Image loading | `Image.open()`, `.convert("RGBA")` | PIL |
| Decomposition execution | `pipeline(**inputs)` | QwenImageLayeredPipeline |
| Layer saving | `image.save(f"{i}.png")` | PIL.Image |
| Web interface (decomp) | Gradio application | [src/app.py]() |
| Web interface (edit) | Gradio application | [src/tool/edit_rgba_image.py]() |
| Editing pipeline | `QwenImageEditPlusPipeline` | diffusers library |
| Background removal | RMBG-2.0 model | [src/tool/edit_rgba_image.py]() |

**Sources:** [README.md:34-74]()

---

# Page: Test Image Gallery

# Test Image Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/test_images/1.png](assets/test_images/1.png)
- [assets/test_images/10.png](assets/test_images/10.png)
- [assets/test_images/11.png](assets/test_images/11.png)
- [assets/test_images/12.png](assets/test_images/12.png)
- [assets/test_images/13.png](assets/test_images/13.png)
- [assets/test_images/2.png](assets/test_images/2.png)
- [assets/test_images/3.png](assets/test_images/3.png)
- [assets/test_images/4.png](assets/test_images/4.png)
- [assets/test_images/5.png](assets/test_images/5.png)
- [assets/test_images/6.png](assets/test_images/6.png)
- [assets/test_images/7.png](assets/test_images/7.png)
- [assets/test_images/8.png](assets/test_images/8.png)
- [assets/test_images/9.png](assets/test_images/9.png)

</details>



This page documents the collection of test images included in the repository under [assets/test_images/](), which provide sample inputs for demonstrating and testing the image decomposition system. For information about using the decomposition pipeline itself, see [Decomposition Web Interface](#4.2). For API usage examples with these images, see [Usage Examples and Demos](#9.2).

## Overview

The `assets/test_images/` directory contains 13 PNG sample images that showcase the variety of input types the Qwen-Image-Layered system can process. These images serve as quick-start examples in the web interface and demonstrate the system's capabilities across different image compositions, complexities, and styles.

**Sources:** System architecture diagrams (Diagram 1, Diagram 2), [assets/test_images/]()

## Test Image Collection

### Image Inventory

The test image collection consists of 13 sample files with consistent naming:

| File Name | Path | Format |
|-----------|------|--------|
| `1.png` | `assets/test_images/1.png` | PNG (RGBA-compatible) |
| `2.png` | `assets/test_images/2.png` | PNG (RGBA-compatible) |
| `3.png` | `assets/test_images/3.png` | PNG (RGBA-compatible) |
| `4.png` | `assets/test_images/4.png` | PNG (RGBA-compatible) |
| `5.png` | `assets/test_images/5.png` | PNG (RGBA-compatible) |
| `6.png` | `assets/test_images/6.png` | PNG (RGBA-compatible) |
| `7.png` | `assets/test_images/7.png` | PNG (RGBA-compatible) |
| `8.png` | `assets/test_images/8.png` | PNG (RGBA-compatible) |
| `9.png` | `assets/test_images/9.png` | PNG (RGBA-compatible) |
| `10.png` | `assets/test_images/10.png` | PNG (RGBA-compatible) |
| `11.png` | `assets/test_images/11.png` | PNG (RGBA-compatible) |
| `12.png` | `assets/test_images/12.png` | PNG (RGBA-compatible) |
| `13.png` | `assets/test_images/13.png` | PNG (RGBA-compatible) |

### File Specifications

All test images follow these technical specifications:

- **Format:** PNG (Portable Network Graphics)
- **Color Mode:** RGB or RGBA (alpha channel supported)
- **Bit Depth:** Variable, typical 8-bit per channel
- **Compression:** PNG lossless compression
- **Resolution:** Variable dimensions (system supports up to processing resolution of 640)

**Sources:** [assets/test_images/1.png:1-69](), [assets/test_images/2.png:1-4](), [assets/test_images/3.png:1-4]()

## Integration with System Components

### Test Images in Decomposition Workflow

```mermaid
graph TB
    TestDir["assets/test_images/<br/>13 PNG files"]
    AppPy["src/app.py<br/>Gradio Interface"]
    Pipeline["QwenImageLayeredPipeline"]
    Gallery["Gradio Gallery Output"]
    
    TestDir -->|"Sample input<br/>selection"| AppPy
    AppPy -->|"Load image"| Pipeline
    Pipeline -->|"Decomposed layers"| Gallery
    
    subgraph "User Workflow"
        TestDir
        AppPy
    end
    
    subgraph "Processing"
        Pipeline
    end
    
    subgraph "Output"
        Gallery
    end
```

**Diagram: Test Image Integration Flow**

The test images are accessible through the web UI as pre-loaded examples, allowing users to quickly test the decomposition system without uploading their own images.

**Sources:** System architecture Diagram 2, Diagram 3

### File System Structure

```mermaid
graph LR
    Root["Repository Root"]
    Assets["assets/"]
    TestImages["test_images/"]
    Img1["1.png"]
    Img2["2.png"]
    ImgEtc["..."]
    Img13["13.png"]
    
    Root --> Assets
    Assets --> TestImages
    TestImages --> Img1
    TestImages --> Img2
    TestImages --> ImgEtc
    TestImages --> Img13
```

**Diagram: Test Images Directory Structure**

**Sources:** [assets/test_images/]()

## Usage in Web Interface

### Loading Test Images in Gradio

The Gradio-based decomposition interface in `src/app.py` provides direct access to test images through the image input component. Users can:

1. **Browse test images** from the examples gallery
2. **Select a test image** with one click
3. **Process immediately** without manual file upload
4. **Compare results** across different test images

The interface automatically handles:
- Image loading from `assets/test_images/*.png`
- Format validation (PNG)
- Passing to `QwenImageLayeredPipeline`
- Display in output gallery

**Sources:** [src/app.py](), System architecture Diagram 2

## Image Access Patterns

### Programmatic Access

Test images can be loaded programmatically for batch processing or testing:

```python
from pathlib import Path
from PIL import Image

# Load a test image
test_image_path = Path("assets/test_images/1.png")
image = Image.open(test_image_path)

# Process with pipeline
from src.qwen_image_layered_pipeline import QwenImageLayeredPipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
layers = pipeline(image)
```

### Batch Processing

To process all test images:

```python
from pathlib import Path

test_dir = Path("assets/test_images")
test_images = sorted(test_dir.glob("*.png"))

for img_path in test_images:
    image = Image.open(img_path)
    layers = pipeline(image)
    # Save or process layers
```

**Sources:** [assets/test_images/](), Python API usage patterns from architecture

## Test Image Characteristics

### Image Diversity

The 13 test images are selected to represent diverse scenarios:

- **Simple compositions:** Few distinct objects
- **Complex scenes:** Multiple overlapping elements
- **Varying detail levels:** From minimalist to intricate
- **Different subjects:** People, objects, scenes, graphics
- **Color variety:** Monochrome, limited palettes, full color

This diversity ensures the system can be tested across a wide range of real-world use cases.

### Recommended Test Patterns

| Use Case | Recommended Images | Purpose |
|----------|-------------------|---------|
| Quick demo | `1.png`, `2.png`, `3.png` | Fast processing, clear results |
| Complex scene testing | Middle range images | Multi-object decomposition |
| Edge cases | Higher numbered images | Challenging compositions |
| Presentation examples | All images | Showcase variety |

**Sources:** System architecture overview, test asset descriptions

## File Naming Convention

### Numeric Sequential Naming

Test images follow a simple sequential naming pattern:

```
[number].png
```

Where `[number]` ranges from 1 to 13. This convention:

- **Simplifies iteration:** Easy to loop through in code
- **Maintains order:** Numeric sorting works intuitively
- **Enables expansion:** Additional images can be added as `14.png`, `15.png`, etc.
- **Avoids collisions:** No descriptive names that might conflict

### Adding New Test Images

To add new test images to the collection:

1. **Save as PNG** format with appropriate compression
2. **Name sequentially:** Use next available number (e.g., `14.png`)
3. **Place in directory:** Add to `assets/test_images/`
4. **Verify format:** Ensure RGBA compatibility
5. **Test loading:** Confirm image loads in web interface

**Sources:** [assets/test_images/]()

## Technical Specifications

### PNG Format Requirements

Test images must adhere to these specifications:

**Mandatory:**
- File extension: `.png`
- Format: PNG (Portable Network Graphics)
- Valid PNG header and structure

**Recommended:**
- Color mode: RGB or RGBA
- Bit depth: 8-bit per channel
- Compression: Standard PNG compression
- Resolution: Suitable for target decomposition resolution (default 640)

### Size Considerations

While the system accepts various image sizes, test images should:

- **Not be excessively large:** Keep file sizes reasonable for repository distribution
- **Represent typical inputs:** Match common user image dimensions
- **Support processing resolution:** System processes at 640px resolution by default

**Sources:** [assets/test_images/1.png:1-3](), decomposition pipeline parameters

## Relationship to System Features

### Connection to Decomposition Pipeline

```mermaid
graph LR
    TestImg["assets/test_images/*.png"]
    UserUpload["User Upload"]
    Pipeline["QwenImageLayeredPipeline"]
    
    TestImg -->|"Example input"| Pipeline
    UserUpload -->|"Custom input"| Pipeline
    
    Pipeline -->|"Layer 1"| L1["RGBA Layer"]
    Pipeline -->|"Layer 2"| L2["RGBA Layer"]
    Pipeline -->|"Layer N"| LN["RGBA Layer"]
```

**Diagram: Test Images as Pipeline Inputs**

Test images serve as reference inputs demonstrating the expected input format for the decomposition pipeline. They are functionally equivalent to user-uploaded images.

**Sources:** System architecture Diagram 2, Diagram 5

### Integration Points

| System Component | Test Image Role |
|-----------------|------------------|
| `src/app.py` | Example images in Gradio interface |
| `QwenImageLayeredPipeline` | Reference inputs for testing |
| Gallery output | Demonstrate expected results |
| Documentation | Visual examples in guides |

**Sources:** [src/app.py](), system architecture

## Best Practices

### For Developers

When working with test images:

1. **Use absolute paths** when referencing from different directories
2. **Handle missing files gracefully** in case images are not present
3. **Cache loaded images** if processing multiple times
4. **Validate PNG format** before passing to pipeline
5. **Consider file size** when adding new test images

### For Users

When selecting test images:

1. **Start with simple images** (`1.png`, `2.png`) to verify system functionality
2. **Progress to complex scenes** for advanced testing
3. **Compare results** across different test images
4. **Use as baseline** for evaluating custom image results
5. **Reference in bug reports** when reporting issues

**Sources:** Best practices derived from system architecture and usage patterns

---

# Page: Usage Examples and Demos

# Usage Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This page provides concrete examples demonstrating the decomposition and editing capabilities of the Qwen-Image-Layered system. Each example includes code snippets, parameter configurations, and expected results. For installation and setup instructions, see [Installation and Dependencies](#2.1). For detailed parameter descriptions, see [Input Parameters Reference](#5.2).

---

## Basic Decomposition Examples

### Simple Python API Usage

The most straightforward way to decompose an image into layers using the `QwenImageLayeredPipeline` class:

```python
from diffusers import QwenImageLayeredPipeline
import torch
from PIL import Image

# Initialize pipeline
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
pipeline.set_progress_bar_config(disable=None)

# Load input image
image = Image.open("assets/test_images/1.png").convert("RGBA")

# Configure decomposition parameters
inputs = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "true_cfg_scale": 4.0,
    "negative_prompt": " ",
    "num_inference_steps": 50,
    "num_images_per_prompt": 1,
    "layers": 4,
    "resolution": 640,
    "cfg_normalize": True,
    "use_en_prompt": True,
}

# Execute decomposition
with torch.inference_mode():
    output = pipeline(**inputs)
    output_images = output.images[0]

# Save individual layers
for i, layer in enumerate(output_images):
    layer.save(f"layer_{i}.png")
```

This example uses the default recommended settings: 4 layers, 640 resolution, 50 inference steps, and CFG scale of 4.0. The output is a list of PIL Images in RGBA format, each representing a distinct layer.

**Sources:** [README.md:34-63](), [src/app.py:47-91]()

---

### Variable Layer Count Decomposition

The system supports flexible layer counts from 2 to 10 layers:

| Parameter | 2 Layers | 4 Layers | 8 Layers |
|-----------|----------|----------|----------|
| `layers` | 2 | 4 | 8 |
| `num_inference_steps` | 50 | 50 | 50 |
| `true_cfg_scale` | 4.0 | 4.0 | 4.0 |
| Use Case | Simple foreground/background | Balanced decomposition | Fine-grained separation |

Example comparing 3 vs 8 layer decomposition:

```python
# Coarse decomposition (3 layers)
inputs_coarse = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "layers": 3,
    # ... other parameters
}

# Fine decomposition (8 layers)
inputs_fine = {
    "image": image,
    "generator": torch.Generator(device='cuda').manual_seed(777),
    "layers": 8,
    # ... other parameters
}
```

The variable-layer feature enables adaptive decomposition granularity based on image complexity and editing requirements.

**Sources:** [README.md:101-103](), [src/app.py:160-166]()

---

### Parameter Variation Effects

```mermaid
graph TB
    Input["Input Image<br/>assets/test_images/1.png"]
    
    subgraph Decomposition["QwenImageLayeredPipeline"]
        Params["Configuration Parameters"]
    end
    
    subgraph Variations["Parameter Variations"]
        Layer2["layers: 2<br/>Simple separation"]
        Layer4["layers: 4<br/>Default balanced"]
        Layer8["layers: 8<br/>Fine granularity"]
        
        Steps20["num_inference_steps: 20<br/>Faster, lower quality"]
        Steps50["num_inference_steps: 50<br/>Recommended"]
        
        CFG2["true_cfg_scale: 2.0<br/>Subtle guidance"]
        CFG4["true_cfg_scale: 4.0<br/>Default"]
        CFG8["true_cfg_scale: 8.0<br/>Strong guidance"]
        
        Norm["cfg_normalize: True<br/>Normalized CFG"]
        NoNorm["cfg_normalize: False<br/>Standard CFG"]
    end
    
    Output["Output: List of RGBA Layers"]
    
    Input --> Decomposition
    Params --> Layer2
    Params --> Layer4
    Params --> Layer8
    Params --> Steps20
    Params --> Steps50
    Params --> CFG2
    Params --> CFG4
    Params --> CFG8
    Params --> Norm
    Params --> NoNorm
    Decomposition --> Output
```

**Sources:** [src/app.py:73-85](), [README.md:44-55]()

---

## Web Interface Examples

### Decomposition UI Workflow

The Gradio interface in `src/app.py` provides an interactive way to decompose images:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio Interface<br/>(src/app.py)"
    participant Infer as "infer() function"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Gallery as "gr.Gallery output"
    participant Export as "export_gallery() function"
    
    User->>UI: Upload image to input_image
    User->>UI: Configure parameters<br/>(seed, layers, steps, etc.)
    User->>UI: Click "Decompose!" button
    
    UI->>Infer: Call infer() with parameters
    Infer->>Infer: Convert input to RGBA
    Infer->>Pipeline: Execute pipeline(**inputs)
    Pipeline-->>Infer: Return output.images[0]
    Infer-->>Gallery: Display layer images
    Gallery-->>User: Show decomposed layers
    
    opt Export to PowerPoint
        User->>UI: Click "Export as PPTX"
        UI->>Export: Call export_gallery(images)
        Export->>Export: imagelist_to_pptx()
        Export-->>User: Download .pptx file
    end
```

**Example Parameters Available in UI:**
- **Seed**: 0 to MAX_SEED (randomizable)
- **Prompt**: Optional text guidance
- **Negative Prompt**: Default " " (empty space)
- **True Guidance Scale**: 1.0 to 10.0, default 4.0
- **Number of Inference Steps**: 1 to 50, default 50
- **Layers**: 2 to 10, default 4
- **CFG Normalization**: Boolean checkbox
- **Caption Language**: English (True) or Chinese (False)

**Sources:** [src/app.py:111-213](), [src/app.py:47-91]()

---

### Editing UI Workflow

The editing interface in `src/tool/edit_rgba_image.py` enables text-guided layer modification:

```mermaid
flowchart LR
    Input["RGBA Layer<br/>(gr.Image)"]
    Prompt["Edit Prompt<br/>(gr.Text)"]
    
    subgraph Inference["infer() function"]
        Blend["blend_with_green_bg()<br/>Composite on green"]
        Pipeline["QwenImageEditPlusPipeline<br/>Generate edited RGB"]
        Transform["rmbg_transforms<br/>Resize to 1024x1024"]
        RMBG["RMBG-2.0 Model<br/>Generate alpha mask"]
        Apply["Apply mask to image<br/>putalpha()"]
    end
    
    Result["Edited RGBA Layer<br/>(gr.Image output)"]
    
    Input --> Blend
    Prompt --> Pipeline
    Blend --> Pipeline
    Pipeline --> Transform
    Pipeline --> Apply
    Transform --> RMBG
    RMBG --> Apply
    Apply --> Result
```

**Editing Parameters:**
- **True Guidance Scale**: 1.0 to 10.0, default 4.0
- **Number of Inference Steps**: 1 to 50, default 50
- **Seed**: Configurable with randomization option
- **Prompt**: Required edit instruction

**Sources:** [src/tool/edit_rgba_image.py:34-81](), [src/tool/edit_rgba_image.py:94-159]()

---

## Complete Editing Workflows

### Recoloring a Layer Example

After decomposition, individual layers can be recolored using elementary operations or AI-guided editing:

```python
# Step 1: Decompose image
output_layers = pipeline(**decomposition_inputs).images[0]

# Step 2: Select target layer (e.g., first layer)
target_layer = output_layers[0]

# Step 3: Manually recolor using PIL (elementary operation)
from PIL import ImageEnhance, ImageOps

# Adjust color saturation
enhancer = ImageEnhance.Color(target_layer)
recolored_layer = enhancer.enhance(1.5)

# Or use AI-guided editing via editing UI
# Upload target_layer to edit_rgba_image.py interface
# Prompt: "change the color to blue"
```

This demonstrates the inherent editability concept where edits affect only the target layer without impacting other content.

**Sources:** [README.md:82-83]()

---

### Layer Replacement Workflow

Complete workflow for replacing content in a specific layer:

```mermaid
graph TB
    Original["Original Image"]
    
    subgraph Decompose["Step 1: Decomposition"]
        DecompPipe["QwenImageLayeredPipeline<br/>layers: 4"]
        Layers["4 RGBA Layers"]
    end
    
    subgraph Select["Step 2: Layer Selection"]
        Layer0["Layer 0: Background"]
        Layer1["Layer 1: Girl (to replace)"]
        Layer2["Layer 2: Foreground"]
        Layer3["Layer 3: Effects"]
    end
    
    subgraph Edit["Step 3: Layer Editing"]
        LoadEdit["Load Layer 1 in<br/>edit_rgba_image.py"]
        EditPipe["QwenImageEditPlusPipeline<br/>Prompt: 'change girl to boy'"]
        BGRemove["RMBG-2.0<br/>Restore transparency"]
        NewLayer["Edited Layer 1"]
    end
    
    subgraph Composite["Step 4: Recomposition"]
        Combine["Composite all layers<br/>in PowerPoint or PIL"]
        Final["Final Edited Image"]
    end
    
    Original --> DecompPipe
    DecompPipe --> Layers
    Layers --> Layer0
    Layers --> Layer1
    Layers --> Layer2
    Layers --> Layer3
    
    Layer1 --> LoadEdit
    LoadEdit --> EditPipe
    EditPipe --> BGRemove
    BGRemove --> NewLayer
    
    Layer0 --> Combine
    NewLayer --> Combine
    Layer2 --> Combine
    Layer3 --> Combine
    
    Combine --> Final
```

**Code Implementation:**

```python
# Step 1: Decompose
layers = pipeline(image=image, layers=4, **other_params).images[0]

# Step 2: Save layer for editing
layer_to_edit = layers[1]
layer_to_edit.save("layer_1_original.png")

# Step 3: Edit using editing pipeline (in edit_rgba_image.py UI)
# - Upload layer_1_original.png
# - Enter prompt: "change the girl to a boy"
# - Download edited result as layer_1_edited.png

# Step 4: Recompose
from PIL import Image

# Load all layers
layer_0 = layers[0]
layer_1 = Image.open("layer_1_edited.png")
layer_2 = layers[2]
layer_3 = layers[3]

# Composite (alpha blend from bottom to top)
result = Image.new("RGBA", layer_0.size)
result = Image.alpha_composite(result, layer_0)
result = Image.alpha_composite(result, layer_1)
result = Image.alpha_composite(result, layer_2)
result = Image.alpha_composite(result, layer_3)

result.save("final_edited.png")
```

**Sources:** [README.md:85-86](), [src/tool/edit_rgba_image.py:62-81]()

---

### Text Editing Example

Editing text content within a specific layer:

```python
# After decomposition, identify layer containing text
text_layer_index = 2  # Assume text is in layer 2
text_layer = layers[text_layer_index]

# Use editing UI with prompt:
# "change the text to 'Qwen-Image'"
# This generates new text while preserving transparency
```

**Sources:** [README.md:88-89]()

---

## Elementary Layer Operations

These high-fidelity operations are enabled by the physical isolation of content into separate RGBA layers:

### Object Deletion

```python
# Simply exclude the unwanted layer from final composition
layers_without_target = [layers[i] for i in range(len(layers)) if i != target_index]

# Composite remaining layers
result = Image.new("RGBA", layers[0].size)
for layer in layers_without_target:
    result = Image.alpha_composite(result, layer)
```

### Object Resizing

```python
# Resize specific layer without affecting others
from PIL import Image

target_layer = layers[1]
original_size = target_layer.size

# Resize to 150% of original size
new_size = (int(original_size[0] * 1.5), int(original_size[1] * 1.5))
resized_layer = target_layer.resize(new_size, Image.LANCZOS)

# Paste back into original canvas
canvas = Image.new("RGBA", original_size)
paste_position = (
    (original_size[0] - new_size[0]) // 2,
    (original_size[1] - new_size[1]) // 2
)
canvas.paste(resized_layer, paste_position, resized_layer)
```

### Object Repositioning

```python
# Move layer to different position
from PIL import Image

target_layer = layers[2]
canvas = Image.new("RGBA", target_layer.size)

# Offset position (shift right 50px, down 30px)
offset = (50, 30)
canvas.paste(target_layer, offset, target_layer)
```

**Sources:** [README.md:91-98]()

---

## Advanced Examples

### Recursive Decomposition

Decomposing a layer into sub-layers for infinite granularity:

```mermaid
graph TB
    Original["Original Image"]
    
    subgraph FirstDecomp["First Decomposition"]
        D1["QwenImageLayeredPipeline<br/>layers: 4"]
        L0["Layer 0"]
        L1["Layer 1 (Complex)"]
        L2["Layer 2"]
        L3["Layer 3"]
    end
    
    subgraph SecondDecomp["Recursive Decomposition of Layer 1"]
        D2["QwenImageLayeredPipeline<br/>input: Layer 1<br/>layers: 3"]
        L1_0["Layer 1.0"]
        L1_1["Layer 1.1"]
        L1_2["Layer 1.2"]
    end
    
    subgraph Final["Final Layer Structure"]
        F0["Layer 0"]
        F1_0["Layer 1.0"]
        F1_1["Layer 1.1"]
        F1_2["Layer 1.2"]
        F2["Layer 2"]
        F3["Layer 3"]
    end
    
    Original --> D1
    D1 --> L0
    D1 --> L1
    D1 --> L2
    D1 --> L3
    
    L1 --> D2
    D2 --> L1_0
    D2 --> L1_1
    D2 --> L1_2
    
    L0 --> F0
    L1_0 --> F1_0
    L1_1 --> F1_1
    L1_2 --> F1_2
    L2 --> F2
    L3 --> F3
```

**Code Implementation:**

```python
# Step 1: Initial decomposition
first_level_layers = pipeline(
    image=original_image,
    layers=4,
    generator=torch.Generator(device='cuda').manual_seed(777),
    **other_params
).images[0]

# Step 2: Identify complex layer for further decomposition
complex_layer = first_level_layers[1]

# Step 3: Recursively decompose the complex layer
second_level_layers = pipeline(
    image=complex_layer,
    layers=3,
    generator=torch.Generator(device='cuda').manual_seed(888),
    **other_params
).images[0]

# Step 4: Organize final layer hierarchy
final_layers = {
    "0": first_level_layers[0],
    "1.0": second_level_layers[0],
    "1.1": second_level_layers[1],
    "1.2": second_level_layers[2],
    "2": first_level_layers[2],
    "3": first_level_layers[3],
}
```

**Sources:** [README.md:105-107]()

---

## PowerPoint Export Workflow

### Converting Layers to PPTX

The `imagelist_to_pptx()` function enables exporting decomposed layers for manual editing:

```python
from pptx import Presentation
from PIL import Image
import tempfile

def imagelist_to_pptx(img_files):
    # Get dimensions from first image
    with Image.open(img_files[0]) as img:
        img_width_px, img_height_px = img.size

    # Convert pixels to EMU (English Metric Units)
    def px_to_emu(px, dpi=96):
        inch = px / dpi
        emu = inch * 914400
        return int(emu)

    # Create presentation with matching dimensions
    prs = Presentation()
    prs.slide_width = px_to_emu(img_width_px)
    prs.slide_height = px_to_emu(img_height_px)

    # Add all layers to single slide
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    left = top = 0
    
    for img_path in img_files:
        slide.shapes.add_picture(
            img_path, 
            left, 
            top, 
            width=px_to_emu(img_width_px), 
            height=px_to_emu(img_height_px)
        )

    # Save to temporary file
    with tempfile.NamedTemporaryFile(suffix=".pptx", delete=False) as tmp:
        prs.save(tmp.name)
        return tmp.name
```

**Usage in Web Interface:**

```python
# In Gradio interface
export_btn.click(
    fn=export_gallery,      # Wrapper function
    inputs=gallery,         # List of layer images
    outputs=export_file     # Download link
)

def export_gallery(images):
    images = [e[0] for e in images]  # Extract file paths
    pptx_path = imagelist_to_pptx(images)
    return pptx_path
```

**PowerPoint Layer Structure:**
- Each layer is positioned at (0, 0) with full canvas dimensions
- Layers are stacked in order (bottom to top)
- Users can select, move, resize, or delete individual layers
- Changes can be exported back as images

**Sources:** [src/app.py:18-45](), [src/app.py:178-182]()

---

## End-to-End Workflow Example

Complete workflow from decomposition to edited output:

```mermaid
sequenceDiagram
    participant User
    participant DecompUI as "app.py<br/>Decomposition UI"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Files as "Layer PNG Files"
    participant EditUI as "edit_rgba_image.py<br/>Editing UI"
    participant EditPipe as "QwenImageEditPlusPipeline"
    participant RMBG as "RMBG-2.0"
    participant PPTX as "PowerPoint"
    
    User->>DecompUI: Upload test_images/5.png
    User->>DecompUI: Set layers=5, steps=50
    DecompUI->>Pipeline: Execute decomposition
    Pipeline-->>DecompUI: Return 5 RGBA layers
    DecompUI->>Files: Save layer_0.png to layer_4.png
    DecompUI-->>User: Display in gallery
    
    opt Export for Manual Editing
        User->>DecompUI: Click "Export as PPTX"
        DecompUI->>PPTX: imagelist_to_pptx()
        PPTX-->>User: Download layers.pptx
        User->>PPTX: Manual edits (resize, move)
        PPTX-->>User: Export edited layers
    end
    
    opt AI-Guided Layer Editing
        User->>EditUI: Upload layer_2.png
        User->>EditUI: Prompt: "change color to red"
        EditUI->>EditUI: blend_with_green_bg()
        EditUI->>EditPipe: Generate edited image
        EditPipe-->>EditUI: Return RGB result
        EditUI->>RMBG: Remove background
        RMBG-->>EditUI: Return alpha mask
        EditUI->>EditUI: Apply mask (putalpha)
        EditUI-->>Files: Save layer_2_edited.png
    end
    
    User->>User: Composite all layers<br/>using PIL or PPTX
    User->>User: Export final result
```

**Complete Code Example:**

```python
from diffusers import QwenImageLayeredPipeline
from PIL import Image
import torch

# === Step 1: Decomposition ===
pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)

image = Image.open("assets/test_images/5.png").convert("RGBA")

decomp_result = pipeline(
    image=image,
    generator=torch.Generator(device='cuda').manual_seed(777),
    true_cfg_scale=4.0,
    negative_prompt=" ",
    num_inference_steps=50,
    layers=5,
    resolution=640,
    cfg_normalize=True,
    use_en_prompt=True,
).images[0]

# Save layers
for i, layer in enumerate(decomp_result):
    layer.save(f"layer_{i}.png")

# === Step 2: Edit specific layer (using editing UI) ===
# Launch: python src/tool/edit_rgba_image.py
# - Upload layer_2.png
# - Prompt: "change the object color to blue"
# - Download result as layer_2_edited.png

# === Step 3: Recompose ===
layer_0 = Image.open("layer_0.png")
layer_1 = Image.open("layer_1.png")
layer_2 = Image.open("layer_2_edited.png")  # Edited version
layer_3 = Image.open("layer_3.png")
layer_4 = Image.open("layer_4.png")

# Composite from bottom to top
result = Image.new("RGBA", layer_0.size)
for layer in [layer_0, layer_1, layer_2, layer_3, layer_4]:
    result = Image.alpha_composite(result, layer)

result.save("final_edited_result.png")
```

**Sources:** [README.md:23-74](), [src/app.py:1-213](), [src/tool/edit_rgba_image.py:1-159]()

---

## Test Image Examples

The repository includes 13 test images demonstrating various decomposition scenarios:

| Image | Path | Characteristics |
|-------|------|-----------------|
| 1.png | `assets/test_images/1.png` | Standard test case |
| 2.png | `assets/test_images/2.png` | Alternative composition |
| 3.png | `assets/test_images/3.png` | Complex layering |
| 4.png | `assets/test_images/4.png` | Multi-object scene |
| 5.png | `assets/test_images/5.png` | High detail |
| 6-13.png | `assets/test_images/6-13.png` | Various scenarios |

All test images can be accessed through the Gradio UI examples gallery, which provides one-click decomposition for quick testing.

**Sources:** [src/app.py:94-108]()

---

## Parameter Combinations and Use Cases

| Use Case | Layers | Steps | CFG Scale | Resolution | Notes |
|----------|--------|-------|-----------|------------|-------|
| Quick Preview | 3 | 20 | 3.0 | 640 | Fast results, lower quality |
| Balanced Quality | 4 | 50 | 4.0 | 640 | Recommended default |
| Fine Granularity | 8 | 50 | 4.0 | 640 | More layers for complex images |
| High Quality | 4 | 50 | 5.0 | 640 | Stronger guidance |
| Simple Separation | 2 | 50 | 4.0 | 640 | Foreground/background only |
| Maximum Detail | 10 | 50 | 4.0 | 640 | Extreme granularity |

**Sources:** [src/app.py:73-85](), [README.md:44-55]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This page provides a comprehensive reference for all public APIs, functions, classes, and parameters available in the Qwen-Image-Layered system. It serves as the entry point for programmatic usage of the decomposition and editing pipelines.

For detailed method signatures and parameters, see:
- [Pipeline Methods and Functions](#10.1) - Detailed documentation of pipeline classes and their methods
- [Utility Functions Reference](#10.2) - Helper functions for image processing and export
- [Configuration Parameters Glossary](#10.3) - Complete parameter reference with valid ranges and defaults

For conceptual understanding of how to use these APIs, see [Getting Started](#2) and [Core Concepts](#3).

## API Components Overview

The Qwen-Image-Layered system exposes three primary categories of APIs:

| Category | Primary Classes/Functions | Source Files | Purpose |
|----------|--------------------------|--------------|---------|
| **Decomposition Pipeline** | `QwenImageLayeredPipeline` | External (diffusers library) | Decomposes images into RGBA layers |
| **Editing Pipeline** | `QwenImageEditPlusPipeline`, `AutoModelForImageSegmentation` | External (diffusers, transformers) | Edits RGBA layers with text prompts |
| **Utility Functions** | `infer()`, `imagelist_to_pptx()`, `export_gallery()`, `blend_with_green_bg()` | [src/app.py](), [src/tool/edit_rgba_image.py]() | Helper functions for processing and export |
| **Web Interfaces** | Gradio-based UIs | [src/app.py](), [src/tool/edit_rgba_image.py]() | Interactive web interfaces wrapping the pipelines |

**Sources:** [README.md:1-129](), [src/app.py:1-214](), [src/tool/edit_rgba_image.py:1-160]()

## API Architecture

The following diagram shows the relationships between API components and how they interact with each other:

```mermaid
graph TB
    subgraph External["External Libraries (HuggingFace)"]
        QIL["QwenImageLayeredPipeline<br/>from diffusers"]
        QIE["QwenImageEditPlusPipeline<br/>from diffusers"]
        RMBG["AutoModelForImageSegmentation<br/>from transformers"]
    end
    
    subgraph DecompApp["Decomposition API (src/app.py)"]
        InferDecomp["infer()<br/>lines 47-91"]
        ImageToPPTX["imagelist_to_pptx()<br/>lines 18-39"]
        ExportGallery["export_gallery()<br/>lines 41-45"]
        GradioDecomp["Gradio Interface<br/>lines 111-213"]
    end
    
    subgraph EditApp["Editing API (src/tool/edit_rgba_image.py)"]
        InferEdit["infer()<br/>lines 34-81"]
        BlendBG["blend_with_green_bg()<br/>lines 27-31"]
        GradioEdit["Gradio Interface<br/>lines 94-159"]
    end
    
    subgraph UserCode["User Application Code"]
        DirectAPI["Direct Pipeline Usage<br/>(Python API)"]
        WebAPI["Web Interface Usage<br/>(Gradio UI)"]
    end
    
    QIL --> InferDecomp
    QIL --> DirectAPI
    
    QIE --> InferEdit
    RMBG --> InferEdit
    
    InferDecomp --> GradioDecomp
    ImageToPPTX --> GradioDecomp
    ExportGallery --> GradioDecomp
    
    InferEdit --> GradioEdit
    BlendBG --> InferEdit
    
    GradioDecomp --> WebAPI
    GradioEdit --> WebAPI
    
    DirectAPI -.->|optional export| ImageToPPTX
    
    style QIL fill:#e1f5ff,stroke:#333,stroke-width:3px
    style QIE fill:#ffe1e1,stroke:#333,stroke-width:2px
    style RMBG fill:#f5e1e1,stroke:#333,stroke-width:2px
```

**Description:** This diagram illustrates the API architecture, showing how external pipeline classes are wrapped by utility functions in the application files, which are then exposed through both direct Python API access and Gradio web interfaces.

**Sources:** [src/app.py:1-214](), [src/tool/edit_rgba_image.py:1-160]()

## Primary Pipeline APIs

### QwenImageLayeredPipeline

The main decomposition pipeline from the `diffusers` library. This class is instantiated and called to decompose images into RGBA layers.

**Initialization:**
```python
from diffusers import QwenImageLayeredPipeline
import torch

pipeline = QwenImageLayeredPipeline.from_pretrained("Qwen/Qwen-Image-Layered")
pipeline = pipeline.to("cuda", torch.bfloat16)
```

**Key Methods:**
| Method | Description | Reference |
|--------|-------------|-----------|
| `from_pretrained(model_id)` | Load model weights from HuggingFace/ModelScope | [README.md:39]() |
| `to(device, dtype)` | Move model to device with specified dtype | [README.md:40]() |
| `set_progress_bar_config(**kwargs)` | Configure inference progress bar | [README.md:41]() |
| `__call__(**inputs)` | Execute decomposition inference | [README.md:58]() |

**Sources:** [README.md:34-63](), [src/app.py:14-16]()

### QwenImageEditPlusPipeline

The editing pipeline from the `diffusers` library for text-guided modification of RGBA layers.

**Initialization:**
```python
from diffusers import QwenImageEditPlusPipeline

pipe = QwenImageEditPlusPipeline.from_pretrained(
    "Qwen/Qwen-Image-Edit-2509", 
    torch_dtype=torch.bfloat16
).to("cuda")
```

**Key Methods:**
| Method | Description | Reference |
|--------|-------------|-----------|
| `from_pretrained(model_id, **kwargs)` | Load editing model weights | [src/tool/edit_rgba_image.py:16]() |
| `__call__(image, prompt, **kwargs)` | Execute editing inference | [src/tool/edit_rgba_image.py:62-70]() |

**Sources:** [src/tool/edit_rgba_image.py:16](), [src/tool/edit_rgba_image.py:62-70]()

### AutoModelForImageSegmentation (RMBG-2.0)

Background removal model from `transformers` library, used to generate alpha masks for edited images.

**Initialization:**
```python
from transformers import AutoModelForImageSegmentation

rmbg_model = AutoModelForImageSegmentation.from_pretrained(
    'briaai/RMBG-2.0', 
    trust_remote_code=True
).eval().to("cuda")
```

**Usage Pattern:**
```python
# Preprocessing transforms
from torchvision import transforms
rmbg_transforms = transforms.Compose([
    transforms.Resize((1024, 1024)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# Inference
input_images = rmbg_transforms(image).unsqueeze(0).to(device)
with torch.no_grad():
    preds = rmbg_model(input_images)[-1].sigmoid().cpu()
```

**Sources:** [src/tool/edit_rgba_image.py:17-22](), [src/tool/edit_rgba_image.py:73-79]()

## Utility Functions API

### Decomposition Utilities

The following diagram maps utility functions to their purpose in the decomposition workflow:

```mermaid
graph LR
    Image["PIL.Image<br/>(Input)"]
    InferFunc["infer()<br/>src/app.py:47-91"]
    Layers["List[PIL.Image]<br/>(RGBA Layers)"]
    Gallery["Gradio Gallery<br/>(UI Display)"]
    ExportFunc["export_gallery()<br/>src/app.py:41-45"]
    PPTXFunc["imagelist_to_pptx()<br/>src/app.py:18-39"]
    PPTXFile[".pptx File<br/>(Output)"]
    
    Image --> InferFunc
    InferFunc --> Layers
    Layers --> Gallery
    Gallery --> ExportFunc
    ExportFunc --> PPTXFunc
    PPTXFunc --> PPTXFile
    
    style InferFunc fill:#e1f5ff,stroke:#333,stroke-width:2px
    style PPTXFunc fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Function Reference:**

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `infer()` | `(input_image, seed, randomize_seed, prompt, neg_prompt, true_guidance_scale, num_inference_steps, layer, cfg_norm, use_en_prompt)` → `List[PIL.Image]` | Wraps `QwenImageLayeredPipeline` call with parameter handling | [src/app.py:47-91]() |
| `imagelist_to_pptx()` | `(img_files: List[str])` → `str` | Converts list of image paths to PowerPoint file | [src/app.py:18-39]() |
| `export_gallery()` | `(images: List[Tuple])` → `str` | Extracts image paths from Gradio gallery and exports to PPTX | [src/app.py:41-45]() |

**Sources:** [src/app.py:18-91]()

### Editing Utilities

| Function | Signature | Purpose | Location |
|----------|-----------|---------|----------|
| `infer()` | `(image, prompt, seed, randomize_seed, true_guidance_scale, num_inference_steps)` → `Tuple[PIL.Image, int]` | Wraps editing pipeline with background removal workflow | [src/tool/edit_rgba_image.py:34-81]() |
| `blend_with_green_bg()` | `(input_img: PIL.Image)` → `PIL.Image` | Composites RGBA image on green background for editing | [src/tool/edit_rgba_image.py:27-31]() |

**Sources:** [src/tool/edit_rgba_image.py:27-81]()

## API Usage Patterns

### Pattern 1: Direct Pipeline Usage (Decomposition)

This pattern shows minimal code needed to decompose an image programmatically:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Pipeline as "QwenImageLayeredPipeline"
    participant Model as "Model Weights<br/>(HuggingFace)"
    
    User->>Pipeline: from_pretrained("Qwen/Qwen-Image-Layered")
    Pipeline->>Model: Download weights
    Model-->>Pipeline: Model loaded
    Pipeline-->>User: Pipeline instance
    
    User->>Pipeline: to("cuda", torch.bfloat16)
    Pipeline-->>User: Pipeline on GPU
    
    User->>Pipeline: __call__(image, layers=4, ...)
    Pipeline-->>User: List[List[PIL.Image]]
    
    User->>User: Save layers as PNG files
```

**Code Example from README:**
[README.md:34-63]()

**Sources:** [README.md:34-63]()

### Pattern 2: Web Interface Usage (via infer() function)

This pattern shows how the web interface wraps the pipeline with additional validation and preprocessing:

```mermaid
graph TB
    UserInput["User Input<br/>(Gradio UI)"]
    InferFunc["infer() function<br/>src/app.py:47-91"]
    ImageConvert["Image Type Conversion<br/>lines 61-71"]
    ParamDict["Parameters Dictionary<br/>lines 73-85"]
    PipelineCall["Pipeline __call__<br/>line 88"]
    OutputImages["Output Images<br/>lines 89-90"]
    GalleryDisplay["Gradio Gallery Display"]
    
    UserInput --> InferFunc
    InferFunc --> ImageConvert
    ImageConvert --> ParamDict
    ParamDict --> PipelineCall
    PipelineCall --> OutputImages
    OutputImages --> GalleryDisplay
    
    style InferFunc fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Key Features:**
- Handles multiple input image formats (str, PIL.Image, np.ndarray)
- Converts to RGBA format automatically
- Supports random seed generation
- Wraps pipeline call in `torch.inference_mode()` context

**Sources:** [src/app.py:47-91]()

### Pattern 3: Layer Editing with Background Removal

This pattern shows the two-stage editing process used by the editing interface:

```mermaid
graph TB
    RGBAInput["RGBA Layer Input"]
    BlendFunc["blend_with_green_bg()<br/>line 59"]
    RGBImage["RGB Image<br/>(Green Background)"]
    EditPipe["QwenImageEditPlusPipeline<br/>lines 62-70"]
    EditedRGB["Edited RGB Image"]
    Transform["rmbg_transforms<br/>line 73"]
    RMBGModel["RMBG-2.0 Model<br/>lines 75-76"]
    AlphaMask["Alpha Mask"]
    Composite["Apply Alpha<br/>line 79"]
    RGBAOutput["Edited RGBA Layer"]
    
    RGBAInput --> BlendFunc
    BlendFunc --> RGBImage
    RGBImage --> EditPipe
    EditPipe --> EditedRGB
    EditedRGB --> Transform
    Transform --> RMBGModel
    RMBGModel --> AlphaMask
    EditedRGB --> Composite
    AlphaMask --> Composite
    Composite --> RGBAOutput
    
    style EditPipe fill:#ffe1e1,stroke:#333,stroke-width:2px
    style RMBGModel fill:#f5e1e1,stroke:#333,stroke-width:2px
```

**Process Steps:**
1. **Blend:** Composite RGBA on green background ([src/tool/edit_rgba_image.py:27-31]())
2. **Edit:** Generate edited version using text prompt ([src/tool/edit_rgba_image.py:62-70]())
3. **Transform:** Resize and normalize to 1024x1024 ([src/tool/edit_rgba_image.py:73]())
4. **Segment:** Generate alpha mask via RMBG-2.0 ([src/tool/edit_rgba_image.py:75-76]())
5. **Composite:** Apply mask to edited image ([src/tool/edit_rgba_image.py:79]())

**Sources:** [src/tool/edit_rgba_image.py:27-81]()

## Input/Output Specifications

### Decomposition Pipeline I/O

| Parameter Type | Format | Location |
|----------------|--------|----------|
| **Input Image** | `PIL.Image` in RGBA format | [README.md:43](), [src/app.py:74]() |
| **Output** | `List[List[PIL.Image]]` where inner list contains N RGBA layers | [README.md:59]() |
| **Generator** | `torch.Generator(device='cuda')` with manual seed | [README.md:46](), [src/app.py:75]() |

### Editing Pipeline I/O

| Parameter Type | Format | Location |
|----------------|--------|----------|
| **Input Image** | `PIL.Image` in RGB format (after green background blend) | [src/tool/edit_rgba_image.py:59]() |
| **Prompt** | `str` describing desired edit | [src/tool/edit_rgba_image.py:64]() |
| **Output** | `PIL.Image` in RGB format (before alpha restoration) | [src/tool/edit_rgba_image.py:62-70]() |
| **Final Output** | `PIL.Image` in RGBA format (after alpha mask application) | [src/tool/edit_rgba_image.py:79]() |

**Sources:** [README.md:43-63](), [src/tool/edit_rgba_image.py:34-81]()

## Configuration Constants

The following table lists important constants used throughout the API:

| Constant | Value | Purpose | Location |
|----------|-------|---------|----------|
| `MAX_SEED` | `np.iinfo(np.int32).max` | Maximum value for random seed | [src/app.py:12](), [src/tool/edit_rgba_image.py:25]() |
| Default device | `"cuda"` if available else `"cpu"` | Device for model inference | [src/tool/edit_rgba_image.py:13]() |
| Default dtype | `torch.bfloat16` | Precision for model weights | [README.md:40](), [src/tool/edit_rgba_image.py:12]() |
| Default resolution | `640` | Recommended resolution bucket for decomposition | [README.md:52](), [src/app.py:82]() |
| RMBG input size | `(1024, 1024)` | Required input size for background removal model | [src/tool/edit_rgba_image.py:19]() |

**Sources:** [src/app.py:12](), [src/tool/edit_rgba_image.py:12-25](), [README.md:40-52]()

## Advanced API Features

### PowerPoint Export API

The PPTX export functionality uses the `python-pptx` library to create editable presentations:

```mermaid
graph LR
    ImageList["List[str]<br/>(PNG file paths)"]
    ReadFirst["Read first image<br/>for dimensions<br/>line 19"]
    Dimensions["Width × Height<br/>(pixels)"]
    EMUConvert["px_to_emu()<br/>lines 22-25"]
    EMUDims["EMU dimensions"]
    CreatePres["Create Presentation<br/>lines 27-29"]
    AddSlide["Add slide<br/>line 31"]
    AddPictures["Add pictures<br/>loop lines 34-35"]
    SavePPTX["Save .pptx file<br/>lines 37-39"]
    
    ImageList --> ReadFirst
    ReadFirst --> Dimensions
    Dimensions --> EMUConvert
    EMUConvert --> EMUDims
    EMUDims --> CreatePres
    CreatePres --> AddSlide
    AddSlide --> AddPictures
    ImageList --> AddPictures
    AddPictures --> SavePPTX
```

**Function:** `imagelist_to_pptx(img_files: List[str]) -> str`

**Key Operations:**
- **Dimension extraction:** [src/app.py:19-20]()
- **Unit conversion:** Pixels to EMU (English Metric Units) [src/app.py:22-25]()
- **Slide setup:** Uses blank layout (index 6) [src/app.py:31]()
- **Layer stacking:** Each layer added as overlapping picture [src/app.py:34-35]()

**Sources:** [src/app.py:18-39]()

### Device and Dtype Configuration

Models can be configured for different hardware and precision requirements:

| Configuration | Code Pattern | Use Case |
|---------------|--------------|----------|
| **CUDA + bfloat16** | `.to("cuda", torch.bfloat16)` | Default for GPU inference (recommended) |
| **CUDA + float16** | `.to("cuda", torch.float16)` | Alternative precision for GPU |
| **CPU** | `.to("cpu")` | Fallback when GPU unavailable |

**Sources:** [README.md:40](), [src/app.py:15](), [src/tool/edit_rgba_image.py:12-13]()

## Error Handling

The `infer()` function in [src/app.py]() includes input validation for image types:

```python
# Handles: str (file path), PIL.Image, np.ndarray
if isinstance(input_image, str):
    pil_image = Image.open(input_image).convert("RGB").convert("RGBA")
elif isinstance(input_image, Image.Image):
    pil_image = input_image.convert("RGB").convert("RGBA")
elif isinstance(input_image, np.ndarray):
    pil_image = Image.fromarray(input_image).convert("RGB").convert("RGBA")
else:
    raise ValueError("Unsupported input_image type: %s" % type(input_image))
```

This pattern ensures robust handling of different input sources from Gradio UI, file uploads, or programmatic usage.

**Sources:** [src/app.py:61-71]()

## Next Steps

For detailed information about specific APIs:
- **Method signatures and parameters:** See [Pipeline Methods and Functions](#10.1)
- **Helper function details:** See [Utility Functions Reference](#10.2)
- **Parameter value ranges and effects:** See [Configuration Parameters Glossary](#10.3)

For practical usage examples:
- **Basic usage:** See [Quick Start Tutorial](#2.2)
- **Web interface usage:** See [Decomposition Web Interface](#4.2) and [Editing Web Interface](#4.3)
- **Advanced workflows:** See [Advanced Usage](#8)

---

# Page: Pipeline Methods and Functions

# Pipeline Methods and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This page provides comprehensive API documentation for the core pipeline classes and their methods in the Qwen-Image-Layered system. It covers the method signatures, parameters, and return types for `QwenImageLayeredPipeline` (decomposition), `QwenImageEditPlusPipeline` (editing), and the RMBG-2.0 background removal model.

For higher-level usage examples and tutorials, see [Quick Start Tutorial](#2.2). For detailed parameter descriptions and valid ranges, see [Configuration Parameters Glossary](#10.3). For utility functions like `infer()` and `imagelist_to_pptx()`, see [Utility Functions Reference](#10.2).

---

## QwenImageLayeredPipeline Class

The `QwenImageLayeredPipeline` class is the primary interface for image decomposition. It is imported from the `diffusers` library and provides methods for model loading, device configuration, and layer generation.

### Pipeline Initialization and Configuration Methods

```mermaid
graph LR
    subgraph "Initialization Flow"
        A["from_pretrained()"] --> B["QwenImageLayeredPipeline instance"]
        B --> C["to()"]
        C --> D["set_progress_bar_config()"]
        D --> E["Ready for inference"]
    end
    
    subgraph "Configuration Details"
        F["Model: Qwen/Qwen-Image-Layered"] -.-> A
        G["Device: cuda/cpu<br/>Dtype: bfloat16"] -.-> C
        H["disable=None for visible progress"] -.-> D
    end
```

**Diagram: QwenImageLayeredPipeline initialization sequence**

Sources: [README.md:39-41](), [src/app.py:14-16]()

#### `from_pretrained()`

**Signature:**
```python
@classmethod
def from_pretrained(
    pretrained_model_name_or_path: str,
    **kwargs
) -> QwenImageLayeredPipeline
```

**Purpose:** Class method to load a pretrained model from HuggingFace or ModelScope.

**Parameters:**
- `pretrained_model_name_or_path`: Model identifier or local path
  - Typical value: `"Qwen/Qwen-Image-Layered"`
  - Can also use ModelScope path

**Returns:** Instance of `QwenImageLayeredPipeline` with loaded weights

**Usage Example from Codebase:**
[README.md:39]() and [src/app.py:14]()

Sources: [README.md:39](), [src/app.py:14]()

---

#### `to()`

**Signature:**
```python
def to(
    device: Union[str, torch.device],
    dtype: Optional[torch.dtype] = None
) -> QwenImageLayeredPipeline
```

**Purpose:** Move the pipeline to a specific device and set the computation dtype.

**Parameters:**
- `device`: Target device (`"cuda"` or `"cpu"`)
- `dtype`: Data type for computation
  - Recommended: `torch.bfloat16` for GPU inference

**Returns:** Self (for method chaining)

**Usage Example from Codebase:**
[README.md:40]() shows: `pipeline.to("cuda", torch.bfloat16)`

Sources: [README.md:40](), [src/app.py:15]()

---

#### `set_progress_bar_config()`

**Signature:**
```python
def set_progress_bar_config(
    disable: Optional[bool] = None,
    **kwargs
) -> None
```

**Purpose:** Configure the progress bar display during inference.

**Parameters:**
- `disable`: Whether to disable the progress bar
  - `None`: Show progress bar (default behavior shown in code)
  - `True`: Hide progress bar
  - `False`: Explicitly show progress bar

**Returns:** None (modifies pipeline in-place)

**Usage Example from Codebase:**
[README.md:41]() and [src/app.py:16]() show: `pipeline.set_progress_bar_config(disable=None)`

Sources: [README.md:41](), [src/app.py:16]()

---

### Inference Method

#### `__call__()` (Main Inference)

**Signature:**
```python
def __call__(
    image: Image.Image,
    generator: Optional[torch.Generator] = None,
    true_cfg_scale: float = 4.0,
    prompt: Optional[str] = None,
    negative_prompt: str = " ",
    num_inference_steps: int = 50,
    num_images_per_prompt: int = 1,
    layers: int = 4,
    resolution: int = 640,
    cfg_normalize: bool = True,
    use_en_prompt: bool = True,
    **kwargs
) -> PipelineOutput
```

**Purpose:** Decompose an input image into multiple RGBA layers.

**Parameters:**

| Parameter | Type | Description | Default | Valid Range |
|-----------|------|-------------|---------|-------------|
| `image` | `Image.Image` | Input image in RGBA format | Required | RGBA PIL Image |
| `generator` | `torch.Generator` | Random seed generator for reproducibility | `None` | PyTorch Generator |
| `true_cfg_scale` | `float` | Guidance scale for classifier-free guidance | `4.0` | 1.0-10.0 |
| `prompt` | `str` or `None` | Optional text prompt to guide decomposition | `None` | Any string |
| `negative_prompt` | `str` | Negative prompt for guidance | `" "` | Any string |
| `num_inference_steps` | `int` | Number of denoising steps | `50` | 1-50 |
| `num_images_per_prompt` | `int` | Number of decomposition attempts per prompt | `1` | Typically 1 |
| `layers` | `int` | Number of layers to decompose into | `4` | 2-10 |
| `resolution` | `int` | Resolution bucket for inference | `640` | 640 or 1024 (640 recommended) |
| `cfg_normalize` | `bool` | Enable CFG normalization | `True` | True/False |
| `use_en_prompt` | `bool` | Automatic caption language (True=EN, False=ZH) | `True` | True/False |

**Returns:** `PipelineOutput` object with:
- `.images`: List containing a single list of PIL Images (one per layer)
  - Access pattern: `output.images[0]` returns list of layer images
  - Each layer image is in RGBA format

**Usage Pattern from Codebase:**

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "QwenImageLayeredPipeline"
    participant GPU
    
    User->>Pipeline: __call__(**inputs)
    activate Pipeline
    Note over Pipeline: Validate RGBA image
    Pipeline->>GPU: Run inference (50 steps)
    Note over GPU: Generate N layers
    GPU-->>Pipeline: Return layer predictions
    Pipeline-->>User: PipelineOutput.images[0]
    deactivate Pipeline
    Note over User: List of N PIL Images (RGBA)
```

**Diagram: Inference method call flow**

**Example from Codebase:**

[src/app.py:73-89]() demonstrates the full call:

```python
inputs = {
    "image": pil_image,
    "generator": torch.Generator(device='cuda').manual_seed(seed),
    "true_cfg_scale": true_guidance_scale,
    "prompt": prompt,
    "negative_prompt": neg_prompt,
    "num_inference_steps": num_inference_steps,
    "num_images_per_prompt": 1,
    "layers": layer,
    "resolution": 640,
    "cfg_normalize": cfg_norm,
    "use_en_prompt": use_en_prompt,
}

with torch.inference_mode():
    output = pipeline(**inputs)
    output_images = output.images[0]  # List of layer images
```

Sources: [README.md:44-59](), [src/app.py:73-89]()

---

## QwenImageEditPlusPipeline Class

The `QwenImageEditPlusPipeline` class provides text-guided image editing capabilities for modifying individual RGBA layers. It is used in the editing workflow to generate modified layer content.

### Pipeline Initialization

```mermaid
graph TB
    A["from_pretrained()"] --> B["QwenImageEditPlusPipeline"]
    B --> C["to(device, dtype)"]
    C --> D["Ready for editing"]
    
    E["Model: Qwen/Qwen-Image-Edit-2509"] -.-> A
    F["torch_dtype=bfloat16"] -.-> A
    G["device: cuda/cpu"] -.-> C
```

**Diagram: QwenImageEditPlusPipeline initialization**

Sources: [src/tool/edit_rgba_image.py:16]()

#### `from_pretrained()`

**Signature:**
```python
@classmethod
def from_pretrained(
    pretrained_model_name_or_path: str,
    torch_dtype: Optional[torch.dtype] = None,
    **kwargs
) -> QwenImageEditPlusPipeline
```

**Purpose:** Load the pretrained editing model.

**Parameters:**
- `pretrained_model_name_or_path`: Model identifier
  - Value in codebase: `"Qwen/Qwen-Image-Edit-2509"`
- `torch_dtype`: Computation dtype
  - Value in codebase: `torch.bfloat16`

**Returns:** Instance of `QwenImageEditPlusPipeline`

**Usage Example from Codebase:**
[src/tool/edit_rgba_image.py:16]() shows:
```python
pipe = QwenImageEditPlusPipeline.from_pretrained(
    "Qwen/Qwen-Image-Edit-2509", 
    torch_dtype=dtype
).to(device)
```

Sources: [src/tool/edit_rgba_image.py:16]()

---

#### `to()`

**Signature:**
```python
def to(device: Union[str, torch.device]) -> QwenImageEditPlusPipeline
```

**Purpose:** Move pipeline to specified device.

**Parameters:**
- `device`: Target device (`"cuda"` or `"cpu"`)

**Returns:** Self (for method chaining)

Sources: [src/tool/edit_rgba_image.py:16]()

---

### Editing Inference Method

#### `__call__()` (Editing Inference)

**Signature:**
```python
def __call__(
    image: Image.Image,
    prompt: str,
    negative_prompt: str = " ",
    num_inference_steps: int = 50,
    generator: Optional[torch.Generator] = None,
    true_cfg_scale: float = 4.0,
    num_images_per_prompt: int = 1,
    **kwargs
) -> PipelineOutput
```

**Purpose:** Generate an edited version of an input image based on a text prompt.

**Parameters:**

| Parameter | Type | Description | Default | Valid Range |
|-----------|------|-------------|---------|-------------|
| `image` | `Image.Image` | Input RGB image (typically composited with green background) | Required | RGB PIL Image |
| `prompt` | `str` | Text instruction describing the desired edit | Required | Any string |
| `negative_prompt` | `str` | Negative prompt for guidance | `" "` | Any string |
| `num_inference_steps` | `int` | Number of denoising steps | `50` | 1-50 |
| `generator` | `torch.Generator` | Random seed generator | `None` | PyTorch Generator |
| `true_cfg_scale` | `float` | Guidance scale | `4.0` | 1.0-10.0 |
| `num_images_per_prompt` | `int` | Number of images to generate | `1` | Typically 1 |

**Returns:** `PipelineOutput` object with:
- `.images`: List of edited PIL Images in RGB format
- `.images[0]`: The first (and typically only) generated image

**Usage Pattern from Codebase:**

```mermaid
graph LR
    A["RGBA Layer"] --> B["blend_with_green_bg()"]
    B --> C["RGB Image"]
    C --> D["QwenImageEditPlusPipeline"]
    D --> E["Edited RGB Image"]
    E --> F["RMBG Background Removal"]
    F --> G["Edited RGBA Layer"]
    
    style D fill:#f9f9f9
```

**Diagram: Complete editing pipeline with QwenImageEditPlusPipeline**

**Example from Codebase:**

[src/tool/edit_rgba_image.py:59-70]() demonstrates the call:

```python
image = blend_with_green_bg(image)  # Composite RGBA on green

edited_image = pipe(
    image,
    prompt=prompt,
    negative_prompt=negative_prompt,
    num_inference_steps=num_inference_steps,
    generator=generator,
    true_cfg_scale=true_guidance_scale,
    num_images_per_prompt=1
).images[0]  # Returns RGB edited image
```

Sources: [src/tool/edit_rgba_image.py:34-81]()

---

## RMBG-2.0 Background Removal Model

The RMBG-2.0 model (`AutoModelForImageSegmentation`) is used to generate alpha masks for background removal, ensuring that edited layers maintain transparency.

### Model Initialization and Configuration

```mermaid
graph TB
    A["AutoModelForImageSegmentation"] --> B["from_pretrained()"]
    B --> C["Model instance"]
    C --> D["eval()"]
    D --> E["to(device)"]
    E --> F["Ready for inference"]
    
    G["briaai/RMBG-2.0"] -.-> B
    H["trust_remote_code=True"] -.-> B
    I["Set to evaluation mode"] -.-> D
```

**Diagram: RMBG-2.0 model initialization**

Sources: [src/tool/edit_rgba_image.py:17-22]()

#### `from_pretrained()`

**Signature:**
```python
@classmethod
def from_pretrained(
    pretrained_model_name_or_path: str,
    trust_remote_code: bool = False,
    **kwargs
) -> AutoModelForImageSegmentation
```

**Purpose:** Load the RMBG-2.0 background removal model.

**Parameters:**
- `pretrained_model_name_or_path`: Model identifier
  - Value in codebase: `'briaai/RMBG-2.0'`
- `trust_remote_code`: Allow execution of custom code from the model repository
  - Required value: `True` (RMBG-2.0 uses custom code)

**Returns:** Instance of `AutoModelForImageSegmentation`

**Usage Example from Codebase:**
[src/tool/edit_rgba_image.py:17]():
```python
rmbg_model = AutoModelForImageSegmentation.from_pretrained(
    'briaai/RMBG-2.0', 
    trust_remote_code=True
)
```

Sources: [src/tool/edit_rgba_image.py:17]()

---

#### `eval()`

**Signature:**
```python
def eval() -> AutoModelForImageSegmentation
```

**Purpose:** Set the model to evaluation mode (disables dropout, batch normalization training behavior).

**Parameters:** None

**Returns:** Self (for method chaining)

**Usage Example from Codebase:**
[src/tool/edit_rgba_image.py:17]() shows method chaining: `.from_pretrained(...).eval().to(device)`

Sources: [src/tool/edit_rgba_image.py:17]()

---

#### `to()`

**Signature:**
```python
def to(device: Union[str, torch.device]) -> AutoModelForImageSegmentation
```

**Purpose:** Move model to specified device.

**Parameters:**
- `device`: Target device (`"cuda"` or `"cpu"`)

**Returns:** Self

Sources: [src/tool/edit_rgba_image.py:17]()

---

### Background Removal Inference

#### `__call__()` (Forward Pass)

**Signature:**
```python
def __call__(
    input_tensor: torch.Tensor
) -> List[torch.Tensor]
```

**Purpose:** Generate alpha mask predictions for background removal.

**Parameters:**
- `input_tensor`: Preprocessed image tensor
  - Shape: `(batch_size, 3, 1024, 1024)`
  - Normalized with ImageNet statistics

**Returns:** List of prediction tensors at different scales
- Access last element `[-1]` for final prediction
- Apply `.sigmoid()` to get probability mask
- Mask values in range [0, 1]

**Preprocessing Requirements:**

The model requires specific preprocessing via `torchvision.transforms`:

[src/tool/edit_rgba_image.py:18-22]() defines the required transforms:
```python
rmbg_transforms = transforms.Compose([
    transforms.Resize((1024, 1024)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])
```

**Complete Inference Workflow:**

```mermaid
sequenceDiagram
    participant Input as "Edited RGB Image"
    participant Trans as "rmbg_transforms"
    participant Model as "rmbg_model"
    participant Post as "Post-processing"
    participant Output as "Alpha Mask"
    
    Input->>Trans: Apply transforms
    Note over Trans: Resize to 1024x1024<br/>Normalize with ImageNet stats
    Trans->>Model: Forward pass
    Model-->>Post: List[Tensor], take [-1]
    Post->>Post: Apply sigmoid()
    Post->>Post: Convert to PIL, resize
    Post->>Output: Alpha mask (0-255)
```

**Diagram: RMBG-2.0 inference pipeline**

**Usage Example from Codebase:**

[src/tool/edit_rgba_image.py:73-79]() demonstrates the complete workflow:

```python
# 1. Preprocess
input_images = rmbg_transforms(edited_image).unsqueeze(0).to(device)

# 2. Inference
with torch.no_grad():
    preds = rmbg_model(input_images)[-1].sigmoid().cpu()

# 3. Post-process
pred = preds[0].squeeze()
pred_pil = transforms.ToPILImage()(pred)
mask = pred_pil.resize(edited_image.size)

# 4. Apply mask to image
edited_image.putalpha(mask)
```

Sources: [src/tool/edit_rgba_image.py:18-22](), [src/tool/edit_rgba_image.py:73-79]()

---

## Pipeline Method Comparison

The following table summarizes the key differences between the three pipeline classes:

| Feature | QwenImageLayeredPipeline | QwenImageEditPlusPipeline | RMBG-2.0 |
|---------|--------------------------|---------------------------|----------|
| **Primary Purpose** | Image decomposition | Text-guided editing | Background removal |
| **Input Format** | RGBA PIL Image | RGB PIL Image | Tensor (3, 1024, 1024) |
| **Output Format** | List of RGBA layers | RGB edited image | Alpha mask predictions |
| **Key Parameters** | `layers`, `resolution`, `cfg_normalize` | `prompt`, `true_cfg_scale` | N/A (preprocessing only) |
| **HuggingFace Model** | `Qwen/Qwen-Image-Layered` | `Qwen/Qwen-Image-Edit-2509` | `briaai/RMBG-2.0` |
| **Typical Steps** | 50 | 50 | Single forward pass |
| **Guidance Scale** | 4.0 | 4.0 | N/A |
| **Device/Dtype** | cuda, bfloat16 | cuda, bfloat16 | cuda |

Sources: [README.md:39-63](), [src/app.py:14-89](), [src/tool/edit_rgba_image.py:16-79]()

---

## Method Call Flow Diagram

The following diagram illustrates how the pipeline methods are typically called in the complete workflow:

```mermaid
graph TB
    subgraph "Decomposition Workflow"
        A["User Input Image"] --> B["QwenImageLayeredPipeline.__call__()"]
        B --> C["output.images[0]"]
        C --> D["List of RGBA Layers"]
    end
    
    subgraph "Editing Workflow (Optional)"
        E["Select Layer"] --> F["blend_with_green_bg()"]
        F --> G["QwenImageEditPlusPipeline.__call__()"]
        G --> H["edited.images[0]"]
        H --> I["rmbg_transforms"]
        I --> J["rmbg_model.__call__()"]
        J --> K["Apply mask with putalpha()"]
        K --> L["Edited RGBA Layer"]
    end
    
    D -.-> E
    
    M["from_pretrained()"] -.-> B
    N["to()"] -.-> B
    O["set_progress_bar_config()"] -.-> B
    
    P["from_pretrained()"] -.-> G
    Q["to()"] -.-> G
    
    R["from_pretrained()"] -.-> J
    S["eval()"] -.-> J
    T["to()"] -.-> J
```

**Diagram: Complete method call flow across both workflows**

Sources: [src/app.py:14-89](), [src/tool/edit_rgba_image.py:16-81]()

---

## Common Patterns and Best Practices

### Context Manager Usage

Both pipelines benefit from using `torch.inference_mode()` for reduced memory usage:

```python
with torch.inference_mode():
    output = pipeline(**inputs)
```

[src/app.py:87-89]() and [src/tool/edit_rgba_image.py:74-75]() demonstrate this pattern.

### Generator Configuration for Reproducibility

To ensure reproducible results, create a generator with a manual seed:

```python
generator = torch.Generator(device='cuda').manual_seed(seed)
```

[README.md:46]() and [src/app.py:75]() show this pattern.

### Device and Dtype Configuration

All pipelines should be moved to GPU with bfloat16 dtype for optimal performance:

```python
pipeline = pipeline.to("cuda", torch.bfloat16)
```

[README.md:40]() and [src/app.py:15]() demonstrate this.

### Output Access Patterns

- **QwenImageLayeredPipeline**: `output.images[0]` returns the list of layer images
- **QwenImageEditPlusPipeline**: `output.images[0]` returns the single edited image
- **RMBG-2.0**: `predictions[-1].sigmoid()` returns the final mask prediction

Sources: [README.md:34-63](), [src/app.py:47-91](), [src/tool/edit_rgba_image.py:34-81]()

---

# Page: Utility Functions Reference

# Utility Functions Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



This page documents standalone utility functions used throughout the Qwen-Image-Layered codebase. These helper functions support core operations such as image processing, format conversion, and PowerPoint export. For pipeline-specific methods and class interfaces, see [Pipeline Methods and Functions](#10.1). For detailed parameter specifications, see [Configuration Parameters Glossary](#10.3).

## Scope

The utility functions covered in this reference fall into three categories:
1. **Decomposition utilities** - functions in `src/app.py` that support the main decomposition workflow
2. **Editing utilities** - functions in `src/tool/edit_rgba_image.py` that support layer editing
3. **Format conversion helpers** - low-level functions for unit conversion and file format handling

---

## Decomposition Utility Functions

### infer() - Decomposition

The main inference function for image decomposition, wrapping the `QwenImageLayeredPipeline` with input validation and type conversion.

**Location:** [src/app.py:47-91]()

**Function Signature:**
```python
def infer(
    input_image,
    seed=777,
    randomize_seed=False,
    prompt=None,
    neg_prompt=" ",
    true_guidance_scale=4.0,
    num_inference_steps=50,
    layer=4,
    cfg_norm=True,
    use_en_prompt=True
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_image` | str \| PIL.Image \| np.ndarray \| list | required | Input image in various formats |
| `seed` | int | 777 | Random seed for reproducibility |
| `randomize_seed` | bool | False | If True, generates random seed (0 to MAX_SEED) |
| `prompt` | str \| None | None | Optional text prompt to guide decomposition |
| `neg_prompt` | str | " " | Negative prompt (single space default) |
| `true_guidance_scale` | float | 4.0 | CFG scale for guidance strength (1.0-10.0) |
| `num_inference_steps` | int | 50 | Number of denoising steps (1-50) |
| `layer` | int | 4 | Number of output layers (2-10) |
| `cfg_norm` | bool | True | Enable CFG normalization |
| `use_en_prompt` | bool | True | Use English for automatic captioning (False for Chinese) |

**Return Value:**
- `list[PIL.Image]` - List of RGBA layer images

**Input Type Handling:**

The function accepts multiple input formats and normalizes them to PIL RGBA images [src/app.py:61-71]():

```mermaid
graph LR
    subgraph InputTypes["Input Type Handling"]
        StrPath["str<br/>(file path)"]
        PILImg["PIL.Image"]
        NumpyArr["np.ndarray"]
        ListInput["list"]
    end
    
    subgraph Conversion["Conversion Logic"]
        OpenFile["Image.open()"]
        Convert1["convert('RGB')"]
        Convert2["convert('RGBA')"]
        FromArray["Image.fromarray()"]
        ExtractFirst["extract first element"]
    end
    
    subgraph Output["Normalized Output"]
        RGBA["PIL.Image (RGBA)"]
    end
    
    StrPath --> OpenFile
    PILImg --> Convert1
    NumpyArr --> FromArray
    ListInput --> ExtractFirst
    
    OpenFile --> Convert1
    FromArray --> Convert1
    ExtractFirst --> OpenFile
    
    Convert1 --> Convert2
    Convert2 --> RGBA
```

**Sources:** [src/app.py:47-91]()

---

### imagelist_to_pptx()

Converts a list of image files to a PowerPoint presentation with one slide containing all images as stacked shapes.

**Location:** [src/app.py:18-39]()

**Function Signature:**
```python
def imagelist_to_pptx(img_files)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `img_files` | list[str] | List of file paths to PNG images |

**Return Value:**
- `str` - Path to temporary `.pptx` file

**Implementation Details:**

The function performs the following operations [src/app.py:18-39]():

1. **Dimension Detection** - Opens first image to determine width and height in pixels [src/app.py:19-20]()
2. **Unit Conversion** - Converts pixels to EMUs (English Metric Units) using DPI=96 [src/app.py:22-25]()
3. **Presentation Setup** - Creates presentation with slide dimensions matching image size [src/app.py:27-29]()
4. **Layer Stacking** - Adds each image as a picture shape at position (0,0), stacking in order [src/app.py:31-35]()
5. **File Export** - Saves to temporary file and returns path [src/app.py:37-39]()

**Unit Conversion Formula:**

```mermaid
graph LR
    PX["Pixels"]
    Inch["Inches"]
    EMU["EMUs<br/>(English Metric Units)"]
    
    PX -->|"÷ DPI (96)"| Inch
    Inch -->|"× 914400"| EMU
    
    Note["Example:<br/>640 px = 6.67 inches<br/>= 6,096,000 EMUs"]
```

**Sources:** [src/app.py:18-39]()

---

### export_gallery()

Wrapper function that extracts image paths from Gradio gallery format and invokes `imagelist_to_pptx()`.

**Location:** [src/app.py:41-45]()

**Function Signature:**
```python
def export_gallery(images)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `images` | list[tuple] | Gradio gallery format: list of tuples where first element is image path |

**Return Value:**
- `str` - Path to generated `.pptx` file

**Usage Pattern:**

This function is designed as a Gradio callback [src/app.py:178-182]():

```mermaid
sequenceDiagram
    participant User
    participant ExportBtn as "Export Button"
    participant ExportGallery as "export_gallery()"
    participant ImageListToPPTX as "imagelist_to_pptx()"
    participant TempFile as "Temp .pptx File"
    
    User->>ExportBtn: Click "Export as PPTX"
    ExportBtn->>ExportGallery: Pass gallery data
    Note over ExportGallery: Extract paths:<br/>[('path1.png',), ('path2.png',)]<br/>→ ['path1.png', 'path2.png']
    ExportGallery->>ImageListToPPTX: Call with path list
    ImageListToPPTX->>TempFile: Create PPTX
    TempFile-->>ExportGallery: Return temp path
    ExportGallery-->>ExportBtn: Return path
    ExportBtn-->>User: Download file
```

**Sources:** [src/app.py:41-45](), [src/app.py:178-182]()

---

## Editing Utility Functions

### infer() - Layer Editing

The main inference function for editing RGBA layers using text prompts, combining image generation with background removal.

**Location:** [src/tool/edit_rgba_image.py:34-81]()

**Function Signature:**
```python
def infer(
    image,
    prompt,
    seed=42,
    randomize_seed=False,
    true_guidance_scale=1.0,
    num_inference_steps=50,
    progress=gr.Progress(track_tqdm=True)
)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | PIL.Image | required | Input RGBA layer image |
| `prompt` | str | required | Edit instruction text |
| `seed` | int | 42 | Random seed for reproducibility |
| `randomize_seed` | bool | False | If True, generates random seed |
| `true_guidance_scale` | float | 1.0 | CFG scale for edit strength (1.0-10.0) |
| `num_inference_steps` | int | 50 | Number of denoising steps (1-50) |
| `progress` | gr.Progress | track_tqdm=True | Gradio progress tracking |

**Return Value:**
- `tuple[PIL.Image, int]` - Edited RGBA image and final seed used

**Processing Pipeline:**

```mermaid
graph TB
    Input["Input RGBA Layer"]
    
    subgraph Preprocessing["Preprocessing Stage"]
        BlendBG["blend_with_green_bg()<br/>Composite on green (30,215,96)"]
    end
    
    subgraph Generation["Generation Stage"]
        EditPipe["QwenImageEditPlusPipeline<br/>Generate edited RGB"]
    end
    
    subgraph BackgroundRemoval["Background Removal Stage"]
        Transform["Transforms:<br/>• Resize to 1024×1024<br/>• ToTensor()<br/>• Normalize"]
        RMBG["RMBG-2.0 Model<br/>Generate alpha mask"]
        ApplyMask["Apply mask to edited image<br/>putalpha()"]
    end
    
    Output["Output RGBA Layer"]
    
    Input --> BlendBG
    BlendBG --> EditPipe
    EditPipe --> Transform
    Transform --> RMBG
    RMBG --> ApplyMask
    EditPipe --> ApplyMask
    ApplyMask --> Output
```

**Implementation Steps:**

1. **Seed Handling** - Randomizes seed if requested [src/tool/edit_rgba_image.py:49-50]()
2. **Green Background Blending** - Composites RGBA on green background [src/tool/edit_rgba_image.py:59]()
3. **Image Generation** - Calls `QwenImageEditPlusPipeline` with hardcoded negative prompt `" "` [src/tool/edit_rgba_image.py:62-70]()
4. **Transform Application** - Resizes to 1024×1024 and normalizes [src/tool/edit_rgba_image.py:73]()
5. **Mask Generation** - Runs RMBG-2.0 to generate alpha mask [src/tool/edit_rgba_image.py:74-78]()
6. **Alpha Application** - Applies mask to restore transparency [src/tool/edit_rgba_image.py:79]()

**Sources:** [src/tool/edit_rgba_image.py:34-81]()

---

### blend_with_green_bg()

Composites an RGBA image onto a green background, preparing it for the editing pipeline which expects RGB input.

**Location:** [src/tool/edit_rgba_image.py:27-31]()

**Function Signature:**
```python
def blend_with_green_bg(input_img)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_img` | PIL.Image | Input RGBA image |

**Return Value:**
- `PIL.Image` - RGB image with green background (mode="RGB")

**Color Specification:**
- Green background RGB: `(30, 215, 96)`

**Compositing Process:**

```mermaid
graph LR
    subgraph Input["Input"]
        RGBA["RGBA Layer<br/>(with transparency)"]
    end
    
    subgraph Processing["Compositing Steps"]
        CreateBG["Create RGB(30,215,96)<br/>background"]
        ConvertBG["Convert to RGBA"]
        ConvertInput["Convert input to RGBA"]
        Composite["Image.alpha_composite()"]
        ConvertRGB["Convert to RGB"]
    end
    
    subgraph Output["Output"]
        RGB["RGB Image<br/>(green where transparent)"]
    end
    
    RGBA --> ConvertInput
    CreateBG --> ConvertBG
    ConvertInput --> Composite
    ConvertBG --> Composite
    Composite --> ConvertRGB
    ConvertRGB --> RGB
```

**Usage Rationale:**

The green background serves two purposes:
1. **Model Compatibility** - `QwenImageEditPlusPipeline` expects RGB input, not RGBA
2. **Chroma Key Effect** - The distinctive green color (#1ed760) facilitates background removal by RMBG-2.0

**Sources:** [src/tool/edit_rgba_image.py:27-31]()

---

## Helper Functions

### px_to_emu()

Converts pixel dimensions to EMUs (English Metric Units) used by PowerPoint's coordinate system.

**Location:** [src/app.py:22-25]() (defined as nested function within `imagelist_to_pptx()`)

**Function Signature:**
```python
def px_to_emu(px, dpi=96)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `px` | int | required | Pixel measurement |
| `dpi` | int | 96 | Dots per inch (screen DPI) |

**Return Value:**
- `int` - Measurement in EMUs

**Conversion Formula:**

$$\text{EMUs} = \frac{\text{pixels}}{\text{DPI}} \times 914400$$

**Example Calculations:**

| Pixels | DPI | Inches | EMUs |
|--------|-----|--------|------|
| 640 | 96 | 6.67 | 6,096,000 |
| 1024 | 96 | 10.67 | 9,753,600 |
| 1920 | 96 | 20.00 | 18,288,000 |

**PowerPoint Context:**

EMUs are the native unit in Office Open XML. The conversion ensures that layer images maintain their exact pixel dimensions when imported into PowerPoint slides [src/app.py:28-29]().

**Sources:** [src/app.py:22-25]()

---

## Constants

### MAX_SEED

Maximum random seed value based on 32-bit integer limit.

**Locations:** [src/app.py:12](), [src/tool/edit_rgba_image.py:25]()

**Definition:**
```python
MAX_SEED = np.iinfo(np.int32).max  # 2,147,483,647
```

**Usage:**
Used as the maximum value for seed sliders in Gradio interfaces [src/app.py:122](), [src/tool/edit_rgba_image.py:116]().

**Sources:** [src/app.py:12](), [src/tool/edit_rgba_image.py:25]()

---

## Data Flow Summary

The following diagram shows how utility functions interact within the complete system workflow:

```mermaid
graph TB
    subgraph DecompositionFlow["Decomposition Workflow"]
        InputDecomp["User uploads image"]
        InferDecomp["infer()<br/>(decomposition)"]
        Layers["List of RGBA layers"]
        ExportGallery["export_gallery()"]
        ImageListPPTX["imagelist_to_pptx()"]
        PxToEmu["px_to_emu()"]
        PPTXFile["PowerPoint file"]
    end
    
    subgraph EditingFlow["Editing Workflow"]
        InputEdit["User selects layer"]
        BlendGreen["blend_with_green_bg()"]
        InferEdit["infer()<br/>(editing)"]
        EditedLayer["Edited RGBA layer"]
    end
    
    InputDecomp --> InferDecomp
    InferDecomp --> Layers
    Layers --> ExportGallery
    ExportGallery --> ImageListPPTX
    ImageListPPTX --> PxToEmu
    PxToEmu --> PPTXFile
    
    Layers -.->|"optional"| InputEdit
    InputEdit --> BlendGreen
    BlendGreen --> InferEdit
    InferEdit --> EditedLayer
    
    style InferDecomp fill:#e1f5ff
    style InferEdit fill:#ffe1e1
    style ImageListPPTX fill:#fff4e1
```

**Sources:** [src/app.py:1-214](), [src/tool/edit_rgba_image.py:1-160]()

---

## Function Cross-Reference

| Function | File | Primary Use Case | Related Functions |
|----------|------|------------------|-------------------|
| `infer()` (decomp) | src/app.py | Main decomposition | `QwenImageLayeredPipeline()` |
| `infer()` (edit) | src/tool/edit_rgba_image.py | Layer editing | `blend_with_green_bg()`, RMBG-2.0 |
| `imagelist_to_pptx()` | src/app.py | PPTX export | `px_to_emu()` |
| `export_gallery()` | src/app.py | Gradio callback | `imagelist_to_pptx()` |
| `blend_with_green_bg()` | src/tool/edit_rgba_image.py | Pre-editing prep | `infer()` (edit) |
| `px_to_emu()` | src/app.py | Unit conversion | `imagelist_to_pptx()` |

**Sources:** [src/app.py:1-214](), [src/tool/edit_rgba_image.py:1-160]()

---

# Page: Configuration Parameters Glossary

# Configuration Parameters Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/app.py](src/app.py)
- [src/tool/edit_rgba_image.py](src/tool/edit_rgba_image.py)

</details>



## Purpose and Scope

This page provides a comprehensive alphabetical reference for all configuration parameters used in the Qwen-Image-Layered system. Each parameter is documented with its description, valid value ranges, default values, applicable pipelines, and effects on output quality and behavior.

For detailed information about using these parameters within specific pipeline methods, see [Pipeline Methods and Functions](#10.1). For practical parameter configuration examples, see [Input Parameters Reference](#5.2).

---

## Parameter Organization

The system uses parameters across three primary contexts:

```mermaid
graph TB
    subgraph DecompContext["Decomposition Context"]
        DecompParams["QwenImageLayeredPipeline Parameters:<br/>• image<br/>• layers<br/>• resolution<br/>• cfg_normalize<br/>• use_en_prompt<br/>• prompt (optional)<br/>• negative_prompt<br/>• true_cfg_scale<br/>• num_inference_steps<br/>• generator<br/>• num_images_per_prompt"]
    end
    
    subgraph EditContext["Editing Context"]
        EditParams["QwenImageEditPlusPipeline Parameters:<br/>• image<br/>• prompt (required)<br/>• negative_prompt<br/>• true_cfg_scale<br/>• num_inference_steps<br/>• generator<br/>• num_images_per_prompt"]
    end
    
    subgraph RMBGContext["Background Removal Context"]
        RMBGParams["RMBG-2.0 Parameters:<br/>• Resize: (1024, 1024)<br/>• Normalize: [0.485, 0.456, 0.406],<br/>  [0.229, 0.224, 0.225]"]
    end
    
    UIParams["UI-Layer Parameters:<br/>• seed / randomize_seed"]
    
    UIParams --> DecompParams
    UIParams --> EditParams
    
    style DecompParams fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EditParams fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RMBGParams fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/app.py:47-91](), [src/tool/edit_rgba_image.py:34-82](), [README.md:44-56]()

---

## Parameter Flow Through System

```mermaid
flowchart LR
    UserInput["User Input<br/>Parameters"]
    
    subgraph UILayer["UI Layer Parameters"]
        Seed["seed<br/>randomize_seed"]
        ImageInput["input_image"]
        TextInput["prompt<br/>neg_prompt"]
        QualityParams["true_guidance_scale<br/>num_inference_steps"]
        DecompSpecific["layers<br/>cfg_norm<br/>use_en_prompt"]
    end
    
    subgraph InferFunc["infer() Function"]
        SeedGen["Generate seed<br/>if randomize_seed"]
        ImageConvert["Convert image<br/>to RGBA"]
        GeneratorCreate["Create torch.Generator<br/>with seed"]
    end
    
    subgraph PipelineParams["Pipeline Call Parameters"]
        CoreParams["image<br/>generator<br/>true_cfg_scale<br/>num_inference_steps"]
        DecompParams["layers<br/>resolution<br/>cfg_normalize<br/>use_en_prompt"]
        TextParams["prompt<br/>negative_prompt"]
        OutputParam["num_images_per_prompt"]
    end
    
    UserInput --> UILayer
    UILayer --> InferFunc
    InferFunc --> PipelineParams
    
    style CoreParams fill:#e8f4f8,stroke:#333,stroke-width:2px
    style DecompParams fill:#fff4e8,stroke:#333,stroke-width:2px
```

**Sources:** [src/app.py:47-91](), [src/tool/edit_rgba_image.py:34-82]()

---

## Complete Parameter Reference

### Core Inference Parameters

| Parameter | Type | Valid Range | Default | Pipeline | Description |
|-----------|------|-------------|---------|----------|-------------|
| `image` | PIL.Image.Image | RGBA format | Required | Both | Input image for decomposition or editing. Must be RGBA format for decomposition; can be composited for editing. |
| `generator` | torch.Generator | Any | Required | Both | Random number generator for reproducibility. Created with `torch.Generator(device='cuda').manual_seed(seed)`. |
| `num_inference_steps` | int | 1-50 | 50 | Both | Number of denoising steps. Higher values produce better quality but take longer. |
| `num_images_per_prompt` | int | ≥1 | 1 | Both | Number of output variations to generate per prompt. Typically set to 1. |
| `true_cfg_scale` / `true_guidance_scale` | float | 1.0-10.0 | 4.0 | Both | Classifier-free guidance scale. Controls adherence to prompts vs. image fidelity. Higher values increase prompt influence. |

**Sources:** [README.md:44-56](), [src/app.py:73-85](), [src/tool/edit_rgba_image.py:62-70]()

---

### Decomposition-Specific Parameters

| Parameter | Type | Valid Range | Default | Description |
|-----------|------|-------------|---------|-------------|
| `layers` / `layer` | int | 2-10 | 4 | Number of RGBA layers to decompose the image into. More layers enable finer-grained editing but increase processing time. |
| `resolution` | int | 640, 1024 | 640 | Resolution bucket for processing. **640 is recommended** for the current version. Affects output quality and memory usage. |
| `cfg_normalize` / `cfg_norm` | bool | True/False | True | Whether to enable CFG normalization during inference. Improves output stability and consistency. |
| `use_en_prompt` | bool | True/False | True | Automatic caption language when no user prompt is provided. True = English, False = Chinese. Only applies when `prompt` is None or empty. |

**Sources:** [src/app.py:73-85](), [README.md:52-54]()

---

### Text Guidance Parameters

| Parameter | Type | Valid Range | Default | Pipeline | Description |
|-----------|------|-------------|---------|----------|-------------|
| `prompt` | str | Any text | None (decomposition), Required (editing) | Both | Text prompt to guide decomposition or describe editing instruction. Optional for decomposition, required for editing. |
| `negative_prompt` / `neg_prompt` | str | Any text | " " (single space) | Both | Negative prompt to avoid certain features. Hardcoded to single space `" "` in editing pipeline. |

**Sources:** [src/app.py:130-141](), [src/tool/edit_rgba_image.py:46-47]()

---

### UI-Layer Parameters

| Parameter | Type | Valid Range | Default | Context | Description |
|-----------|------|-------------|---------|---------|-------------|
| `seed` | int | 0 to 2³¹-1 | 0 | UI | Random seed for reproducibility. Ignored if `randomize_seed` is True. Maximum value: `np.iinfo(np.int32).max`. |
| `randomize_seed` | bool | True/False | True | UI | Whether to generate a random seed for each inference. When True, `seed` parameter is ignored. |

**Sources:** [src/app.py:12, 48-59](), [src/tool/edit_rgba_image.py:25, 49-50]()

---

## Parameter Interactions and Dependencies

```mermaid
graph TB
    subgraph SeedControl["Seed Control Flow"]
        RandomizeSeed{"randomize_seed<br/>== True?"}
        GenerateRandom["Generate random seed:<br/>random.randint(0, MAX_SEED)"]
        UseSeed["Use provided seed value"]
        CreateGenerator["Create torch.Generator:<br/>torch.Generator(device).manual_seed(seed)"]
    end
    
    subgraph PromptControl["Prompt Control Flow"]
        PromptProvided{"prompt provided<br/>by user?"}
        UseUserPrompt["Use user prompt"]
        UseEnPrompt{"use_en_prompt<br/>== True?"}
        AutoCaptionEN["Auto-caption in English"]
        AutoCaptionZH["Auto-caption in Chinese"]
    end
    
    subgraph QualityControl["Quality Control Interaction"]
        InferenceSteps["num_inference_steps:<br/>Higher = Better quality<br/>Lower = Faster"]
        GuidanceScale["true_cfg_scale:<br/>Higher = More prompt influence<br/>Lower = More image fidelity"]
        CFGNorm{"cfg_normalize<br/>== True?"}
        ApplyCFGNorm["Apply CFG normalization:<br/>Stabilize output"]
        SkipCFGNorm["Standard CFG"]
    end
    
    RandomizeSeed -->|Yes| GenerateRandom
    RandomizeSeed -->|No| UseSeed
    GenerateRandom --> CreateGenerator
    UseSeed --> CreateGenerator
    
    PromptProvided -->|Yes| UseUserPrompt
    PromptProvided -->|No| UseEnPrompt
    UseEnPrompt -->|Yes| AutoCaptionEN
    UseEnPrompt -->|No| AutoCaptionZH
    
    GuidanceScale --> CFGNorm
    CFGNorm -->|Yes| ApplyCFGNorm
    CFGNorm -->|No| SkipCFGNorm
```

**Sources:** [src/app.py:47-91](), [src/tool/edit_rgba_image.py:34-82]()

---

## Detailed Parameter Descriptions

### `cfg_normalize` / `cfg_norm`

**Type:** `bool`  
**Valid Values:** `True`, `False`  
**Default:** `True`  
**Pipeline:** QwenImageLayeredPipeline only

**Description:**  
Controls whether to apply CFG (Classifier-Free Guidance) normalization during the inference process. CFG normalization helps stabilize the output and maintain consistency across different guidance scale values.

**Effect on Output:**
- `True`: Normalizes CFG to reduce artifacts and improve stability. Recommended for most use cases.
- `False`: Uses standard CFG without normalization. May produce slightly different stylistic results.

**Code Reference:** [src/app.py:83](), [src/app.py:169]()

---

### `generator`

**Type:** `torch.Generator`  
**Valid Values:** PyTorch Generator object with manual seed  
**Default:** N/A (must be provided)  
**Pipeline:** Both decomposition and editing

**Description:**  
A PyTorch random number generator used to ensure reproducible results. Created using `torch.Generator(device='cuda').manual_seed(seed)` where `seed` is an integer value.

**Usage Pattern:**
```python
generator = torch.Generator(device='cuda').manual_seed(777)
```

**Effect on Output:**  
Using the same seed value produces identical outputs for the same input image and parameters, enabling reproducible experimentation.

**Code Reference:** [src/app.py:75](), [src/tool/edit_rgba_image.py:53](), [README.md:46]()

---

### `image`

**Type:** `PIL.Image.Image`  
**Valid Values:** PIL Image object  
**Default:** N/A (must be provided)  
**Pipeline:** Both decomposition and editing

**Description:**  
The input image to be processed. 

**Format Requirements:**
- **Decomposition Pipeline:** Must be in RGBA format with 4 channels (RGB + Alpha)
- **Editing Pipeline:** Composited on green background before processing

**Image Conversion:** The UI layer automatically converts various input types to RGBA:
```python
# Conversion logic in app.py
if isinstance(input_image, str):
    pil_image = Image.open(input_image).convert("RGB").convert("RGBA")
elif isinstance(input_image, Image.Image):
    pil_image = input_image.convert("RGB").convert("RGBA")
elif isinstance(input_image, np.ndarray):
    pil_image = Image.fromarray(input_image).convert("RGB").convert("RGBA")
```

**Code Reference:** [src/app.py:64-72](), [src/tool/edit_rgba_image.py:59](), [README.md:43]()

---

### `layers` / `layer`

**Type:** `int`  
**Valid Values:** 2-10  
**Default:** 4  
**Pipeline:** QwenImageLayeredPipeline only

**Description:**  
Specifies the number of RGBA layers to decompose the input image into. This is a key parameter for variable-layer decomposition.

**Effect on Output:**
- **2-3 layers:** Coarse decomposition, separates major components (foreground, background)
- **4-6 layers:** Balanced decomposition, good for most use cases
- **7-10 layers:** Fine-grained decomposition, isolates smaller details

**Trade-offs:**
- More layers = finer editing control but longer processing time
- Fewer layers = faster processing but less granular control

**Code Reference:** [src/app.py:81](), [src/app.py:160-166](), [README.md:51]()

---

### `negative_prompt` / `neg_prompt`

**Type:** `str`  
**Valid Values:** Any text string  
**Default:** `" "` (single space)  
**Pipeline:** Both decomposition and editing

**Description:**  
Negative text prompt specifying features or characteristics to avoid in the output. 

**Special Behavior:**
- In the editing pipeline, this is **hardcoded to a single space `" "`** and cannot be modified via the UI
- In the decomposition pipeline, users can provide custom negative prompts through the UI

**Effect on Output:**  
Helps guide the model away from unwanted features. However, the default single-space value indicates the model primarily relies on positive guidance.

**Code Reference:** [src/app.py:78, 136-140](), [src/tool/edit_rgba_image.py:47](), [README.md:48]()

---

### `num_images_per_prompt`

**Type:** `int`  
**Valid Values:** ≥1  
**Default:** 1  
**Pipeline:** Both decomposition and editing

**Description:**  
Number of output variations to generate for each prompt. 

**Typical Usage:**  
Almost always set to `1` in both pipelines. The system is designed to produce a single high-quality decomposition or edit per inference call.

**Effect on Output:**  
Values >1 would generate multiple variations with the same parameters, useful for exploring different outputs, but increases memory usage and processing time proportionally.

**Code Reference:** [src/app.py:80](), [src/tool/edit_rgba_image.py:69](), [README.md:50]()

---

### `num_inference_steps`

**Type:** `int`  
**Valid Values:** 1-50  
**Default:** 50  
**Pipeline:** Both decomposition and editing

**Description:**  
Number of denoising steps in the diffusion process. This is one of the most important quality-control parameters.

**Effect on Output:**
- **1-20 steps:** Fast but lower quality, may have artifacts
- **30-40 steps:** Balanced quality and speed
- **50 steps:** Maximum quality, recommended default

**Trade-off:**  
Each additional step improves output quality but increases inference time approximately linearly.

**Code Reference:** [src/app.py:79, 152-158](), [src/tool/edit_rgba_image.py:66, 133-139](), [README.md:49]()

---

### `prompt`

**Type:** `str`  
**Valid Values:** Any text string  
**Default:** None (decomposition), Required (editing)  
**Pipeline:** Both decomposition and editing

**Description:**  
Text prompt to guide the model's behavior.

**Usage Context:**

**Decomposition Pipeline:**
- **Optional:** If not provided, the model auto-captions the image based on `use_en_prompt`
- **When Provided:** Guides the decomposition strategy (e.g., "separate the person from the background")

**Editing Pipeline:**
- **Required:** Must describe the desired edit (e.g., "change the shirt color to red")

**Code Reference:** [src/app.py:77, 130-135](), [src/tool/edit_rgba_image.py:64, 104-109](), [README.md:54]()

---

### `randomize_seed`

**Type:** `bool`  
**Valid Values:** `True`, `False`  
**Default:** `True`  
**Pipeline:** UI-layer parameter (both interfaces)

**Description:**  
Determines whether to generate a new random seed for each inference call.

**Behavior:**
- `True`: Generates `seed = random.randint(0, MAX_SEED)`, producing different results each time
- `False`: Uses the provided `seed` value, enabling reproducible results

**Typical Usage:**
- Set to `True` during exploration to see variations
- Set to `False` with a fixed seed for reproducible experiments

**Code Reference:** [src/app.py:58-59, 127](), [src/tool/edit_rgba_image.py:49-50, 121]()

---

### `resolution`

**Type:** `int`  
**Valid Values:** `640`, `1024`  
**Default:** `640`  
**Pipeline:** QwenImageLayeredPipeline only

**Description:**  
Resolution bucket for processing the input image. The model is trained with specific resolution buckets.

**Recommended Value:**  
**640 is strongly recommended** for the current model version, as stated in the documentation.

**Effect on Output:**
- `640`: Recommended resolution, optimal quality-performance balance
- `1024`: Higher resolution but may not be fully optimized in current version

**Memory Impact:**  
Higher resolutions require significantly more GPU memory (quadratic scaling with resolution).

**Code Reference:** [src/app.py:82](), [README.md:52]()

---

### `seed`

**Type:** `int`  
**Valid Values:** 0 to 2,147,483,647 (2³¹-1)  
**Default:** 0  
**Pipeline:** UI-layer parameter (both interfaces)

**Description:**  
Random seed value for reproducibility. The maximum value is defined as `MAX_SEED = np.iinfo(np.int32).max`.

**Behavior:**
- Ignored when `randomize_seed` is `True`
- Used to create the `generator` when `randomize_seed` is `False`

**Usage for Reproducibility:**
```python
seed = 777
generator = torch.Generator(device='cuda').manual_seed(seed)
```

**Code Reference:** [src/app.py:12, 48, 119-125](), [src/tool/edit_rgba_image.py:25, 37, 113-119](), [README.md:46]()

---

### `true_cfg_scale` / `true_guidance_scale`

**Type:** `float`  
**Valid Values:** 1.0-10.0  
**Default:** 4.0  
**Pipeline:** Both decomposition and editing

**Description:**  
Classifier-Free Guidance (CFG) scale controlling the balance between prompt adherence and image fidelity.

**Effect on Output:**
- **1.0-2.0:** Low guidance, more image-driven, less prompt influence
- **3.0-5.0:** Balanced guidance, recommended range (default: 4.0)
- **6.0-10.0:** High guidance, strong prompt adherence, may reduce image fidelity

**Interaction with `cfg_normalize`:**  
When `cfg_normalize=True`, the guidance scale is normalized to reduce artifacts at extreme values.

**Trade-off:**  
Higher values make outputs more responsive to text prompts but may introduce artifacts or reduce naturalness.

**Code Reference:** [src/app.py:76, 144-150](), [src/tool/edit_rgba_image.py:68, 125-131](), [README.md:47]()

---

### `use_en_prompt`

**Type:** `bool`  
**Valid Values:** `True`, `False`  
**Default:** `True`  
**Pipeline:** QwenImageLayeredPipeline only

**Description:**  
Controls the automatic captioning language when the user does not provide a prompt.

**Behavior:**
- `True`: Auto-generate English captions for the image
- `False`: Auto-generate Chinese captions for the image

**When It Applies:**  
Only used when `prompt` parameter is `None` or empty string. If the user provides a custom prompt, this parameter has no effect.

**Code Reference:** [src/app.py:84, 170](), [README.md:54]()

---

## Parameter Validation and Constraints

```mermaid
graph TB
    subgraph ValidationFlow["Parameter Validation Flow"]
        InputParams["Input Parameters"]
        
        ValidateLayers{"layers in<br/>range [2,10]?"}
        ValidateResolution{"resolution in<br/>{640, 1024}?"}
        ValidateSteps{"num_inference_steps<br/>in [1,50]?"}
        ValidateCFG{"true_cfg_scale<br/>in [1.0,10.0]?"}
        ValidateSeed{"seed in<br/>[0, MAX_SEED]?"}
        
        ErrorInvalid["Raise ValueError or<br/>Use default"]
        ProceedPipeline["Proceed to Pipeline"]
    end
    
    InputParams --> ValidateLayers
    InputParams --> ValidateResolution
    InputParams --> ValidateSteps
    InputParams --> ValidateCFG
    InputParams --> ValidateSeed
    
    ValidateLayers -->|No| ErrorInvalid
    ValidateLayers -->|Yes| ProceedPipeline
    
    ValidateResolution -->|No| ErrorInvalid
    ValidateResolution -->|Yes| ProceedPipeline
    
    ValidateSteps -->|No| ErrorInvalid
    ValidateSteps -->|Yes| ProceedPipeline
    
    ValidateCFG -->|No| ErrorInvalid
    ValidateCFG -->|Yes| ProceedPipeline
    
    ValidateSeed -->|No| ErrorInvalid
    ValidateSeed -->|Yes| ProceedPipeline
```

**Sources:** [src/app.py:119-166](), [src/tool/edit_rgba_image.py:113-139]()

---

## Common Parameter Combinations

### High-Quality Decomposition
```python
{
    "layers": 4,
    "resolution": 640,
    "num_inference_steps": 50,
    "true_cfg_scale": 4.0,
    "cfg_normalize": True,
    "use_en_prompt": True
}
```

### Fast Decomposition (Lower Quality)
```python
{
    "layers": 3,
    "resolution": 640,
    "num_inference_steps": 30,
    "true_cfg_scale": 3.5,
    "cfg_normalize": True,
    "use_en_prompt": True
}
```

### Fine-Grained Decomposition
```python
{
    "layers": 8,
    "resolution": 640,
    "num_inference_steps": 50,
    "true_cfg_scale": 4.5,
    "cfg_normalize": True,
    "use_en_prompt": True
}
```

### High-Quality Editing
```python
{
    "num_inference_steps": 50,
    "true_cfg_scale": 4.0,
    "randomize_seed": False,
    "seed": 777
}
```

**Sources:** [README.md:44-56](), [src/app.py:73-85]()

---

## Summary Table: All Parameters

| Parameter | Decomposition | Editing | Type | Range | Default |
|-----------|--------------|---------|------|-------|---------|
| `cfg_normalize` | ✓ | ✗ | bool | True/False | True |
| `generator` | ✓ | ✓ | torch.Generator | N/A | Required |
| `image` | ✓ | ✓ | PIL.Image | RGBA | Required |
| `layers` | ✓ | ✗ | int | 2-10 | 4 |
| `negative_prompt` | ✓ | ✓ | str | Any | " " |
| `num_images_per_prompt` | ✓ | ✓ | int | ≥1 | 1 |
| `num_inference_steps` | ✓ | ✓ | int | 1-50 | 50 |
| `prompt` | ✓ (optional) | ✓ (required) | str | Any | None |
| `randomize_seed` | ✓ | ✓ | bool | True/False | True |
| `resolution` | ✓ | ✗ | int | 640/1024 | 640 |
| `seed` | ✓ | ✓ | int | 0-2³¹-1 | 0 |
| `true_cfg_scale` | ✓ | ✓ | float | 1.0-10.0 | 4.0 |
| `use_en_prompt` | ✓ | ✗ | bool | True/False | True |

**Sources:** [src/app.py:47-91](), [src/tool/edit_rgba_image.py:34-82](), [README.md:44-56]()