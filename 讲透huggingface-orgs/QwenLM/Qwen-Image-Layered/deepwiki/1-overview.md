<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 1 Overview · fetched 2026-11-18 -->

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

