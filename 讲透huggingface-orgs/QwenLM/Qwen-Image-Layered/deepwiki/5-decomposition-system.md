<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-Layered · page 5 Decomposition System · fetched 2026-11-18 -->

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

