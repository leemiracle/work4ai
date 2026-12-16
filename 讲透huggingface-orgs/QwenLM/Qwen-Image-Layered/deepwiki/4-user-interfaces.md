<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 4 User Interfaces · fetched 2026-11-18 -->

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

