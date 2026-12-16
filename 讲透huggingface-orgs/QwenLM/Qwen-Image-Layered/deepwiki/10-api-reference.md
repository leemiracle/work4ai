<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 10 API Reference · fetched 2026-11-18 -->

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

