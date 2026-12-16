<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image · page 2 Core Usage · fetched 2026-11-18 -->

# Core Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the fundamental usage patterns for Qwen-Image pipelines, including both text-to-image generation and image editing operations. The system provides three primary pipeline classes from the `diffusers` library:

- **`QwenImagePipeline`**: Text-to-image generation (used by Qwen-Image-2512)
- **`QwenImageEditPipeline`**: Single-image editing (Qwen-Image-Edit)
- **`QwenImageEditPlusPipeline`**: Multi-image editing (Qwen-Image-Edit-2509, Qwen-Image-Edit-2511)

For detailed documentation of specific pipelines, see:
- [Text-to-Image Pipeline](#2.1) for `QwenImagePipeline` usage
- [Image Editing Pipelines](#2.2) for `QwenImageEditPipeline` and `QwenImageEditPlusPipeline`
- [Configuration and Parameters](#2.3) for comprehensive parameter reference

For prompt enhancement features, see [Prompt Enhancement](#3). For production deployment patterns, see [Multi-GPU Deployment](#4).

## Pipeline Architecture Overview

All Qwen-Image pipelines follow a standard diffusion workflow: initialize the pipeline with `from_pretrained()`, configure device and dtype, then invoke the pipeline with task-specific parameters.

### Pipeline Class Hierarchy

```mermaid
graph TB
    DiffusionPipeline["diffusers.DiffusionPipeline<br/>(Base Class)"]
    
    QwenImagePipeline["QwenImagePipeline<br/>Text-to-Image"]
    QwenImageEditPipeline["QwenImageEditPipeline<br/>Single Image Edit"]
    QwenImageEditPlusPipeline["QwenImageEditPlusPipeline<br/>Multi-Image Edit"]
    
    DiffusionPipeline --> QwenImagePipeline
    DiffusionPipeline --> QwenImageEditPipeline
    DiffusionPipeline --> QwenImageEditPlusPipeline
    
    T2I_2512["Qwen/Qwen-Image-2512"]
    T2I_BASE["Qwen/Qwen-Image"]
    EDIT_BASE["Qwen/Qwen-Image-Edit"]
    EDIT_2509["Qwen/Qwen-Image-Edit-2509"]
    EDIT_2511["Qwen/Qwen-Image-Edit-2511"]
    
    QwenImagePipeline --> T2I_2512
    QwenImagePipeline --> T2I_BASE
    QwenImageEditPipeline --> EDIT_BASE
    QwenImageEditPlusPipeline --> EDIT_2509
    QwenImageEditPlusPipeline --> EDIT_2511
```

Sources: [README.md:73-156]()

### Core Workflow Pattern

```mermaid
flowchart LR
    A["from_pretrained()"] --> B["Device Setup<br/>torch_dtype<br/>device"]
    B --> C["to(device)"]
    C --> D{"Task Type"}
    D -->|"Text-to-Image"| E["QwenImagePipeline.__call__()<br/>prompt<br/>width, height<br/>num_inference_steps<br/>true_cfg_scale"]
    D -->|"Image Editing"| F["QwenImageEditPlusPipeline.__call__()<br/>image<br/>prompt<br/>guidance_scale<br/>true_cfg_scale"]
    E --> G["images[0]"]
    F --> G
    G --> H["save()"]
```

Sources: [README.md:73-156]()
</thinking>

## Text-to-Image Pipeline (`QwenImagePipeline`)

The `QwenImagePipeline` class handles text-to-image generation for Qwen-Image-2512 and the base Qwen-Image model.

### Text-to-Image Initialization and Generation

```mermaid
flowchart TD
    A["QwenImagePipeline.from_pretrained()<br/>model_id: str<br/>torch_dtype: torch.dtype"] --> B["Device Detection<br/>torch.cuda.is_available()"]
    B --> C{"CUDA Available?"}
    C -->|"Yes"| D["torch_dtype = torch.bfloat16<br/>device = 'cuda'"]
    C -->|"No"| E["torch_dtype = torch.float32<br/>device = 'cpu'"]
    D --> F["pipe.to(device)"]
    E --> F
    F --> G["pipeline.__call__()<br/>prompt: str<br/>negative_prompt: str<br/>width: int<br/>height: int<br/>num_inference_steps: int<br/>true_cfg_scale: float<br/>generator: torch.Generator"]
    G --> H["output.images[0]<br/>PIL.Image"]
```

The basic pattern for text-to-image generation:

| Step | Code Entity | Parameters |
|------|-------------|------------|
| Load | `QwenImagePipeline.from_pretrained()` | `"Qwen/Qwen-Image-2512"`, `torch_dtype` |
| Configure | `pipe.to(device)` | `"cuda"` or `"cpu"` |
| Generate | `pipe(prompt, ...)` | `prompt`, `width`, `height`, `num_inference_steps`, `true_cfg_scale`, `generator` |
| Output | `.images[0]` | `PIL.Image` object |

Sources: [README.md:73-121]()
</thinking>

## Image Editing Pipelines

The image editing workflow uses either `QwenImageEditPipeline` (single image) or `QwenImageEditPlusPipeline` (multi-image support).

### Image Editing Pipeline Architecture

```mermaid
flowchart TB
    A["QwenImageEditPlusPipeline.from_pretrained()<br/>'Qwen/Qwen-Image-Edit-2511'<br/>torch_dtype=torch.bfloat16"] --> B["pipe.to('cuda')"]
    B --> C["pipeline.__call__()"]
    
    D["image: List[PIL.Image]<br/>or PIL.Image"] --> C
    E["prompt: str"] --> C
    F["generator: torch.Generator<br/>torch.manual_seed(seed)"] --> C
    G["true_cfg_scale: float<br/>default: 4.0"] --> C
    H["guidance_scale: float<br/>default: 1.0"] --> C
    I["num_inference_steps: int<br/>default: 40"] --> C
    J["negative_prompt: str"] --> C
    K["num_images_per_prompt: int"] --> C
    
    C --> L["output.images[0]<br/>PIL.Image"]
```

### Pipeline Comparison

| Pipeline Class | Input Type | Model Versions | Key Parameters |
|----------------|------------|----------------|----------------|
| `QwenImageEditPipeline` | Single `PIL.Image` | Qwen-Image-Edit | `image`, `prompt`, `true_cfg_scale`, `num_inference_steps` |
| `QwenImageEditPlusPipeline` | `List[PIL.Image]` | Qwen-Image-Edit-2509, Qwen-Image-Edit-2511 | `image` (list), `prompt`, `true_cfg_scale`, `guidance_scale`, `num_inference_steps` |

Sources: [README.md:124-156](), [README.md:218-296]()

## Common Configuration Pattern

All pipelines share a common initialization pattern for device and dtype configuration.

### Device and Dtype Configuration Flow

```mermaid
flowchart TD
    A["Pipeline Class"] --> B["from_pretrained(model_id, torch_dtype)"]
    B --> C["torch.cuda.is_available()"]
    
    C --> D{"GPU Available?"}
    D -->|"True"| E["torch_dtype = torch.bfloat16<br/>device = 'cuda'"]
    D -->|"False"| F["torch_dtype = torch.float32<br/>device = 'cpu'"]
    
    E --> G["pipe.to(device)"]
    F --> G
    
    G --> H["Configured Pipeline Instance"]
    
    I["Model IDs:<br/>Qwen/Qwen-Image-2512<br/>Qwen/Qwen-Image-Edit-2511<br/>Qwen/Qwen-Image-Edit-2509<br/>Qwen/Qwen-Image<br/>Qwen/Qwen-Image-Edit"] --> B
```

### Standard Configuration Table

| Configuration | Torch Dtype | Device | Memory Usage | Speed |
|---------------|-------------|--------|--------------|-------|
| GPU (Recommended) | `torch.bfloat16` | `"cuda"` | Lower VRAM | Fast |
| CPU (Fallback) | `torch.float32` | `"cpu"` | Higher RAM | Slow |

The configuration pattern is consistent across all pipeline classes:

```python
# Pattern used in README.md:81-88 for T2I
if torch.cuda.is_available():
    torch_dtype = torch.bfloat16
    device = "cuda"
else:
    torch_dtype = torch.float32
    device = "cpu"

pipe = PipelineClass.from_pretrained(model_id, torch_dtype=torch_dtype).to(device)
```

Sources: [README.md:81-88](), [README.md:134-138](), [README.md:230-234]()
</str>

<old_str>
## Image Generation Workflow

The generation process uses the configured pipeline with specific parameters for quality control and output formatting.

### Generation Parameter Flow

```mermaid
flowchart TB
    A["Base Prompt"] --> B["positive_magic Selection"]
    B --> C["Language Detection"]
    C --> D{"Language?"}
    D -->|"English"| E["positive_magic['en']<br/>'Ultra HD, 4K, cinematic composition.'"]
    D -->|"Chinese"| F["positive_magic['zh']<br/>'超清，4K，电影级构图'"]
    
    E --> G["Enhanced Prompt"]
    F --> G
    
    H["aspect_ratios dict"] --> I["Width/Height Selection"]
    I --> J["Generation Parameters"]
    
    G --> J
    K["negative_prompt = ' '"] --> J
    L["num_inference_steps = 50"] --> J
    M["true_cfg_scale = 4.0"] --> J
    N["torch.Generator(device).manual_seed(42)"] --> J
    
    J --> O["pipe() Call"]
    O --> P["Generated Image"]
    P --> Q["image.save()"]
```

### Standard Aspect Ratios

The system provides predefined aspect ratios for common use cases:

| Ratio | Dimensions | Use Case |
|-------|------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional format |
| `"3:4"` | (1104, 1472) | Portrait traditional |
| `"3:2"` | (1584, 1056) | Photography standard |
| `"2:3"` | (1056, 1584) | Portrait photography |

Sources: [README.md:59-94]()
</str>
<new_str>
## Parameter Configuration

Both text-to-image and editing pipelines accept specific parameter sets through their `__call__()` methods.

### Parameter Mapping by Pipeline

```mermaid
flowchart TD
    subgraph "QwenImagePipeline Parameters"
        T2I_PROMPT["prompt: str"]
        T2I_NEG["negative_prompt: str"]
        T2I_WIDTH["width: int"]
        T2I_HEIGHT["height: int"]
        T2I_STEPS["num_inference_steps: int<br/>default: 50"]
        T2I_CFG["true_cfg_scale: float<br/>default: 4.0"]
        T2I_GEN["generator: torch.Generator"]
    end
    
    subgraph "QwenImageEditPlusPipeline Parameters"
        EDIT_IMAGE["image: List[PIL.Image]<br/>or PIL.Image"]
        EDIT_PROMPT["prompt: str"]
        EDIT_NEG["negative_prompt: str"]
        EDIT_STEPS["num_inference_steps: int<br/>default: 40"]
        EDIT_TRUE_CFG["true_cfg_scale: float<br/>default: 4.0"]
        EDIT_GUIDE_CFG["guidance_scale: float<br/>default: 1.0"]
        EDIT_GEN["generator: torch.Generator"]
        EDIT_NUM["num_images_per_prompt: int"]
    end
    
    T2I_PROMPT --> A["pipeline.__call__()"]
    T2I_NEG --> A
    T2I_WIDTH --> A
    T2I_HEIGHT --> A
    T2I_STEPS --> A
    T2I_CFG --> A
    T2I_GEN --> A
    
    EDIT_IMAGE --> B["pipeline.__call__()"]
    EDIT_PROMPT --> B
    EDIT_NEG --> B
    EDIT_STEPS --> B
    EDIT_TRUE_CFG --> B
    EDIT_GUIDE_CFG --> B
    EDIT_GEN --> B
    EDIT_NUM --> B
    
    A --> C["output.images"]
    B --> C
```

### Standard Aspect Ratios for Text-to-Image

The aspect ratio dictionary defines supported width/height combinations:

| Ratio Key | Dimensions (width, height) | Use Case |
|-----------|---------------------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional format |
| `"3:4"` | (1104, 1472) | Portrait traditional |
| `"3:2"` | (1584, 1056) | Photography standard |
| `"2:3"` | (1056, 1584) | Portrait photography |

These dimensions are used in text-to-image generation via the `width` and `height` parameters:

```python
# Pattern from README.md:97-107
aspect_ratios = {
    "1:1": (1328, 1328),
    "16:9": (1664, 928),
    "9:16": (928, 1664),
    # ... more ratios
}

width, height = aspect_ratios["16:9"]
```

Sources: [README.md:97-107](), [README.md:193-201]()

## Image Generation Workflow

The generation process uses the configured pipeline with specific parameters for quality control and output formatting.

### Generation Parameter Flow

```mermaid
flowchart TB
    A["Base Prompt"] --> B["positive_magic Selection"]
    B --> C["Language Detection"]
    C --> D{"Language?"}
    D -->|"English"| E["positive_magic['en']<br/>'Ultra HD, 4K, cinematic composition.'"]
    D -->|"Chinese"| F["positive_magic['zh']<br/>'超清，4K，电影级构图'"]
    
    E --> G["Enhanced Prompt"]
    F --> G
    
    H["aspect_ratios dict"] --> I["Width/Height Selection"]
    I --> J["Generation Parameters"]
    
    G --> J
    K["negative_prompt = ' '"] --> J
    L["num_inference_steps = 50"] --> J
    M["true_cfg_scale = 4.0"] --> J
    N["torch.Generator(device).manual_seed(42)"] --> J
    
    J --> O["pipe() Call"]
    O --> P["Generated Image"]
    P --> Q["image.save()"]
```

### Standard Aspect Ratios

The system provides predefined aspect ratios for common use cases:

| Ratio | Dimensions | Use Case |
|-------|------------|----------|
| `"1:1"` | (1328, 1328) | Square format |
| `"16:9"` | (1664, 928) | Widescreen |
| `"9:16"` | (928, 1664) | Portrait/mobile |
| `"4:3"` | (1472, 1104) | Traditional format |
| `"3:4"` | (1104, 1472) | Portrait traditional |
| `"3:2"` | (1584, 1056) | Photography standard |
| `"2:3"` | (1056, 1584) | Portrait photography |

Sources: [README.md:59-94]()

## Device and Performance Considerations

### Memory and Device Management

The pipeline automatically handles device placement and memory optimization based on available hardware:

```mermaid
flowchart TD
    A["System Check"] --> B{"torch.cuda.is_available()"}
    B -->|"True"| C["CUDA Pipeline"]
    B -->|"False"| D["CPU Pipeline"]
    
    C --> E["torch_dtype = torch.bfloat16"]
    C --> F["device = 'cuda'"]
    C --> G["GPU Memory Optimization"]
    
    D --> H["torch_dtype = torch.float32"]
    D --> I["device = 'cpu'"]
    D --> J["CPU Memory Management"]
    
    E --> K["Pipeline Configuration"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Optimized Generation"]
```

### Performance Characteristics

| Configuration | Memory Usage | Generation Speed | Quality |
|---------------|--------------|------------------|---------|
| CUDA + bfloat16 | Lower GPU memory | Faster | High |
| CPU + float32 | Higher system RAM | Slower | High |

The `torch.Generator` with manual seed ensures reproducible results across runs, essential for consistent output during development and testing.

Sources: [README.md:49-91]()

---

