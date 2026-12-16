<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 9 Resolution and Performance Management · fetched 2026-11-19 -->

# Resolution and Performance Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/image.py](ai_diffusion/image.py)
- [tests/test_image.py](tests/test_image.py)
- [tests/test_resolution.py](tests/test_resolution.py)
- [tests/test_workflow.py](tests/test_workflow.py)

</details>



This document describes the resolution and performance management system that ensures AI diffusion models receive properly scaled input while respecting memory constraints and model architecture requirements. The system handles resolution scaling, multi-pass generation for high-resolution images, and tile-based processing for very large canvases.

For detailed information about the resolution scaling system and `ScaledExtent`, see [Resolution Scaling System](#9.1). For information about tile layout for large images, see [Tile Layout and Large Images](#9.2). For user-facing performance settings configuration, see [Settings and Configuration UI](#5.4).

## Purpose and Challenges

AI diffusion models are trained at specific resolutions and perform best when generating images near those training resolutions. The resolution system addresses several key challenges:

1.  **Architecture-specific requirements**: SD 1.5 models work best around 512px, SDXL around 1024px, Flux around 1024px [ai_diffusion/resolution.py:151-162]().
2.  **Memory constraints**: Users may have limited VRAM or want to generate multiple images in a batch [ai_diffusion/resolution.py:50-53]().
3.  **Quality preservation**: Large images need multi-pass generation to maintain quality [ai_diffusion/resolution.py:114-123]().
4.  **Efficient processing**: Very large images require tile-based processing to fit in memory [ai_diffusion/resolution.py:275-285]().
5.  **Flexible canvas sizes**: Users work with arbitrary canvas sizes that must be converted to model-friendly resolutions [ai_diffusion/resolution.py:181-190]().

The system automatically determines optimal resolution scaling strategies based on checkpoint architecture, canvas size, and user performance settings.

Sources: [ai_diffusion/resolution.py:1-11](), [ai_diffusion/resolution.py:138-162]()

## Resolution Spaces and Transformations

The resolution system uses four distinct resolution spaces to manage transformations from canvas to generation and back:

```mermaid
graph LR
    Input["input<br/>(canvas extent)"]
    Initial["initial<br/>(first generation pass)"]
    Desired["desired<br/>(refinement pass)"]
    Target["target<br/>(final result)"]
    
    Input -->|"downscale for<br/>performance"| Initial
    Initial -->|"upscale for<br/>quality"| Desired
    Desired -->|"final scale<br/>to target"| Target
    
    subgraph ScaledExtent["ScaledExtent"]
        Input
        Initial
        Desired
        Target
    end
```

**ScaledExtent Resolution Spaces**

| Space | Description | Multiple of 8 | Example Use Case |
| :--- | :--- | :--- | :--- |
| `input` | Original canvas extent or downscaled input | Yes | Input image passed to workflow |
| `initial` | Resolution for first generation pass | Yes | SD1.5 at 512×512 for large canvas |
| `desired` | Resolution for refinement/upscale pass | Yes | Full resolution after initial generation |
| `target` | Final result resolution on canvas | No | Canvas may be 513×513 (not multiple of 8) |

The `ScaledExtent` class stores all four spaces and provides conversion methods to transform extents and bounds between any two spaces using the appropriate scaling ratios [ai_diffusion/resolution.py:64-103]().

Sources: [ai_diffusion/resolution.py:64-134](), [tests/test_resolution.py:39-90]()

## Scaling Strategy Decision Flow

The system determines the appropriate scaling strategy based on the relationship between canvas size and checkpoint resolution requirements:

```mermaid
graph TB
    Start["prepare_diffusion_input()"]
    Start --> ApplySettings["apply_resolution_settings()<br/>Apply user multiplier & max pixels"]
    
    ApplySettings --> CheckArch{"Arch type<br/>& inpaint?"}
    CheckArch -->|"edit models"| NoDownscale["downscale=False"]
    CheckArch -->|"other"| GetCheckpointRes["CheckpointResolution.compute()<br/>Get min/max size for arch"]
    
    GetCheckpointRes --> Compare{"Compare desired<br/>vs checkpoint range"}
    
    Compare -->|"much larger<br/>(max_scale < 0.9)"| TwoPass["2-Pass Generation<br/>initial = desired * max_scale<br/>desired = desired"]
    Compare -->|"much smaller<br/>(min_scale > 1)"| Upscale["1-Pass with Upscale<br/>initial = desired * min_scale"]
    Compare -->|"in range"| OnePass["1-Pass Direct<br/>initial = desired"]
    
    TwoPass --> ScaleInput["Scale input image<br/>to initial"]
    Upscale --> NoScaleInput["Keep input extent"]
    OnePass --> CheckPixels{"extent.pixel_count<br/>> desired.pixel_count?"}
    
    CheckPixels -->|"yes"| ScaleInput
    CheckPixels -->|"no"| NoScaleInput
    
    ScaleInput --> ReturnScaled["Return ScaledExtent<br/>+ scaled image"]
    NoScaleInput --> ReturnScaled
    
    NoDownscale --> ForceSinglePass["initial = desired<br/>= extent.multiple_of(8)"]
    ForceSinglePass --> ReturnScaled
```

**Scaling Modes**

The `ScaleMode` enum defines the type of scaling operation needed:

*   `none`: No scaling required [ai_diffusion/resolution.py:57]().
*   `resize`: Simple bilinear scaling (downscale or small upscale) [ai_diffusion/resolution.py:58]().
*   `upscale_small`: Upscale by factor < 1.5 [ai_diffusion/resolution.py:59]().
*   `upscale_fast`: Fast upscale model (for target scaling) [ai_diffusion/resolution.py:60]().
*   `upscale_quality`: Quality upscale model (for refinement) [ai_diffusion/resolution.py:61]().

Sources: [ai_diffusion/resolution.py:56-62](), [ai_diffusion/resolution.py:181-227]()

## Checkpoint Resolution Requirements

Different model architectures have different preferred resolutions. The `CheckpointResolution` class encapsulates these requirements:

```mermaid
graph TB
    subgraph "CheckpointResolution.compute()"
        Input["extent: Extent<br/>arch: Arch<br/>style: Style<br/>inpaint: bool"]
        
        Input --> CheckStyle{"style.preferred_resolution<br/>!= 0?"}
        
        CheckStyle -->|"yes"| UseStyle["Use style preference<br/>±20% range"]
        CheckStyle -->|"no"| UseArch{"Architecture type"}
        
        UseArch -->|"SD 1.5"| SD15["512-768px<br/>512²-393K pixels"]
        UseArch -->|"SDXL"| SDXL["640-1280px<br/>640K-1048K pixels"]
        UseArch -->|"SD3"| SD3["512-1536px<br/>512²-2359K pixels"]
        UseArch -->|"Flux/Z-Image<br/>(inpaint)"| FluxInpaint["640-1280px<br/>512²-1048K pixels"]
        UseArch -->|"other"| Default["256-2048px<br/>512²-4194K pixels"]
        
        UseStyle --> Compute["Compute scale factors:<br/>min_scale = sqrt(min_pixels/extent_pixels)<br/>max_scale = sqrt(max_pixels/extent_pixels)"]
        SD15 --> Compute
        SDXL --> Compute
        SD3 --> Compute
        FluxInpaint --> Compute
        Default --> Compute
        
        Compute --> Return["CheckpointResolution(<br/>min_size, max_size,<br/>min_scale, max_scale)"]
    end
```

The computed scale factors (`min_scale` and `max_scale`) are then used to determine whether 2-pass generation or single-pass with scaling is needed [ai_diffusion/resolution.py:168-170]().

Sources: [ai_diffusion/resolution.py:141-170](), [tests/test_resolution.py:91-102]()

## Integration with Workflow Pipeline

Resolution management is invoked during workflow preparation as part of the generation pipeline. The workflow builder examines `ScaledExtent.refinement_scaling` to determine if a high-resolution refinement pass is needed after initial generation [ai_diffusion/resolution.py:114-123]().

Sources: [ai_diffusion/resolution.py:229-244](), [ai_diffusion/resolution.py:181-227]()

## Performance Settings Integration

The `PerformanceSettings` class provides user-configurable controls that affect resolution:

| Setting | Type | Effect |
| :--- | :--- | :--- |
| `resolution_multiplier` | float | Scales all resolutions by this factor (0.5 = half resolution) [ai_diffusion/settings.py:144]() |
| `max_pixel_count` | float | Maximum megapixels (0 = unlimited) [ai_diffusion/settings.py:145]() |
| `batch_size` | int | Maximum number of images to generate simultaneously [ai_diffusion/settings.py:146]() |

The `apply_resolution_settings()` function applies these constraints [ai_diffusion/resolution.py:173-178](). The batch size is computed based on available pixel budget via `compute_batch_size()` [ai_diffusion/resolution.py:50-53]().

Sources: [ai_diffusion/resolution.py:173-178](), [ai_diffusion/resolution.py:50-53](), [ai_diffusion/settings.py:142-150]()

## Bounds Computation for Context

The `compute_bounds()` function determines the diffusion context area based on the operation type and mask bounds. For inpainting operations, the system includes surrounding image content for context to improve generation quality [ai_diffusion/resolution.py:24-31](). The padding is proportional to image size and ensures the context area is at least 512px and a multiple of 8 [ai_diffusion/resolution.py:28-29]().

Sources: [ai_diffusion/resolution.py:14-47](), [tests/test_resolution.py:104-129]()

## Tile Layout for Large Images

For images that exceed memory limits even after resolution scaling, the `TileLayout` class divides the image into overlapping tiles [ai_diffusion/resolution.py:275-285](). The overlap between tiles ensures seamless blending when tiles are recombined [ai_diffusion/resolution.py:311-323]().

Sources: [ai_diffusion/resolution.py:275-323](), [tests/test_resolution.py:11-12]()

## Inpaint Context and Outpaint Detection

For inpainting operations, the system includes special handling for outpaint scenarios where the mask covers an entire edge [ai_diffusion/resolution.py:254-272](). This allows the workflow to use the unmasked portion as a reference for outpainting, improving edge consistency.

Sources: [ai_diffusion/resolution.py:254-272](), [tests/test_resolution.py:104-129]()

---

