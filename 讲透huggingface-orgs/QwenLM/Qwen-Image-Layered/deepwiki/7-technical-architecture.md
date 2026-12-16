<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 7 Technical Architecture · fetched 2026-11-18 -->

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

