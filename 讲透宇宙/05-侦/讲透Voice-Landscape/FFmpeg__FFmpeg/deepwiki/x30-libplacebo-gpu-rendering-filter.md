<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page libplacebo GPU Rendering Filter · fetched 2026-12-09 -->

# libplacebo GPU Rendering Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog](Changelog)
- [configure](configure)
- [doc/filters.texi](doc/filters.texi)
- [doc/general_contents.texi](doc/general_contents.texi)
- [libavcodec/Makefile](libavcodec/Makefile)
- [libavcodec/adpcm.c](libavcodec/adpcm.c)
- [libavcodec/allcodecs.c](libavcodec/allcodecs.c)
- [libavcodec/codec_desc.c](libavcodec/codec_desc.c)
- [libavcodec/codec_id.h](libavcodec/codec_id.h)
- [libavcodec/internal.h](libavcodec/internal.h)
- [libavcodec/utils.c](libavcodec/utils.c)
- [libavcodec/version.h](libavcodec/version.h)
- [libavfilter/Makefile](libavfilter/Makefile)
- [libavfilter/af_whisper.c](libavfilter/af_whisper.c)
- [libavfilter/allfilters.c](libavfilter/allfilters.c)
- [libavfilter/vf_fruc_vulkan.c](libavfilter/vf_fruc_vulkan.c)
- [libavfilter/vf_libplacebo.c](libavfilter/vf_libplacebo.c)
- [libavfilter/vf_owdenoise.c](libavfilter/vf_owdenoise.c)
- [libavfilter/vf_premultiply.c](libavfilter/vf_premultiply.c)
- [libavfilter/vf_vignette.c](libavfilter/vf_vignette.c)
- [libavfilter/vulkan/fruc_grayscale.comp.glsl](libavfilter/vulkan/fruc_grayscale.comp.glsl)
- [libavfilter/vulkan/fruc_interpolate.comp.glsl](libavfilter/vulkan/fruc_interpolate.comp.glsl)
- [libavfilter/wavelet97.c](libavfilter/wavelet97.c)
- [libavfilter/wavelet97.h](libavfilter/wavelet97.h)

</details>



## Purpose and Scope

The libplacebo filter (`libplacebo`) is a GPU-accelerated video processing filter that leverages the `libplacebo` library to perform high-quality video rendering operations [libavfilter/vf_libplacebo.c:1-43](). It provides advanced scaling, color space conversion, tone mapping, HDR processing, deinterlacing, debanding, and custom shader execution using Vulkan compute and graphics capabilities [libavfilter/vf_libplacebo.c:35-43]().

This document covers the filter's architecture, rendering pipeline, option system, and integration with FFmpeg's hardware acceleration framework as implemented in `libavfilter/vf_libplacebo.c`.

Sources: [libavfilter/vf_libplacebo.c:1-43]()

## Architecture Overview

The libplacebo filter is implemented in `libavfilter/vf_libplacebo.c` as a native FFmpeg video filter. It manages Vulkan contexts and uses libplacebo's rendering APIs to process video frames. It supports multiple input streams, temporal processing through frame queues, and dynamic output frame generation [libavfilter/vf_libplacebo.c:126-175]().

### System Components Diagram
This diagram bridges the natural language concepts to the specific code entities used in the implementation.

```mermaid
graph TB
    subgraph "FFmpegFilterSystem"
        FilterGraph["AVFilterGraph"]
        FilterContext["AVFilterContext<br/>(vf_libplacebo)"]
        InputPads["InputPads<br/>(Dynamic)"]
        OutputPad["OutputPad"]
    end
    
    subgraph "LibplaceboFilterState"
        LibplaceboContext["LibplaceboContext<br/>(priv_data)"]
        LibplaceboInputs["LibplaceboInput[]<br/>(inputs)"]
        PlOptions["pl_options<br/>(opts)"]
    end
    
    subgraph "VulkanBackend"
        VkContext["FFVulkanContext<br/>(vkctx)"]
        PlVulkan["pl_vulkan"]
        PlGpu["pl_gpu"]
    end
    
    subgraph "LibplaceboRenderingEngine"
        PlRenderer["pl_renderer"]
        PlQueue["pl_queue"]
        PlFrameMix["pl_frame_mix"]
    end
    
    FilterContext --> LibplaceboContext
    LibplaceboContext --> LibplaceboInputs
    LibplaceboContext --> PlOptions
    LibplaceboContext --> VkContext
    
    LibplaceboInputs --> PlQueue
    LibplaceboInputs --> PlRenderer
    PlQueue --> PlFrameMix
    
    VkContext -.-> PlVulkan
    PlVulkan --> PlGpu
    PlGpu --> PlRenderer
```

**Key Architectural Components:**

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `LibplaceboContext` | Main filter state containing Vulkan resources, renderers, and configuration. | [libavfilter/vf_libplacebo.c:152-218]() |
| `LibplaceboInput` | Per-input state with dedicated renderer and frame queue. | [libavfilter/vf_libplacebo.c:126-135]() |
| `pl_renderer` | libplacebo's rendering engine that executes the processing pipeline. | [libavfilter/vf_libplacebo.c:128]() |
| `pl_queue` | Frame queue managing temporal processing for algorithms like deinterlacing. | [libavfilter/vf_libplacebo.c:129]() |
| `pl_options` | Consolidated rendering parameters (scaling, color mapping, debanding, etc.). | [libavfilter/vf_libplacebo.c:222]() |
| `FFVulkanContext` | FFmpeg's Vulkan wrapper for device/queue management. | [libavfilter/vf_libplacebo.c:154]() |

Sources: [libavfilter/vf_libplacebo.c:126-247]()

## Core Data Structures

The filter uses a hierarchy of structures to manage the mapping between FFmpeg's filter graph and libplacebo's rendering engine.

```mermaid
classDiagram
    class LibplaceboContext {
        +FFVulkanContext vkctx
        +pl_vulkan vulkan
        +pl_gpu gpu
        +pl_renderer linear_rr
        +LibplaceboInput* inputs
        +pl_options opts
        +AVExpr* crop_x_pexpr
        +AVExpr* pos_w_pexpr
    }
    
    class LibplaceboInput {
        +int idx
        +pl_renderer renderer
        +pl_queue queue
        +pl_frame_mix mix
        +AVFifo* out_pts
    }
    
    LibplaceboContext "1" --> "N" LibplaceboInput
```

**Structure Responsibilities:**
- `LibplaceboContext`: Central state manager maintaining Vulkan resources, parsed expressions for dynamic sizing, and consolidated rendering options [libavfilter/vf_libplacebo.c:152-247]().
- `LibplaceboInput`: Isolated per-input processing state with dedicated renderer, frame queue, and output timestamp tracking [libavfilter/vf_libplacebo.c:126-135]().

Sources: [libavfilter/vf_libplacebo.c:126-247]()

## Rendering Pipeline

The filter implements a multi-stage rendering pipeline that processes input frames through libplacebo's rendering system.

### Data Flow Diagram
This diagram illustrates the transition of video data from FFmpeg's `AVFrame` through mapping layers into libplacebo structures.

```mermaid
graph LR
    subgraph "FFmpegSpace"
        AVFrame["AVFrame<br/>(Hardware/Software)"]
    end
    
    subgraph "MappingLayer"
        MapAV["pl_map_avframe()"]
    end
    
    subgraph "LibplaceboSpace"
        PlFrame["pl_frame"]
        PlQueue["pl_queue_push()"]
        PlRender["pl_render_image()"]
    end
    
    subgraph "OutputLayer"
        DownAV["pl_download_avframe()"]
        OutFrame["AVFrame<br/>(Target)"]
    end
    
    AVFrame --> MapAV
    MapAV --> PlFrame
    PlFrame --> PlQueue
    PlQueue --> PlRender
    PlRender --> DownAV
    DownAV --> OutFrame
```

**Pipeline Stages:**
1. **Input Mapping**: `AVFrame` objects are mapped to `pl_frame` using `pl_map_avframe()` (provided by libplacebo's `utils/libav.h`) [libavfilter/vf_libplacebo.c:40]().
2. **Temporal Management**: Frames are pushed to `pl_queue` to provide context for temporal algorithms like deinterlacing or frame mixing [libavfilter/vf_libplacebo.c:129-131]().
3. **Dynamic Evaluation**: Expressions like `crop_w` and `pos_x` are evaluated per-frame using the variable set defined in the filter [libavfilter/vf_libplacebo.c:79-123]().
4. **Rendering**: The `pl_renderer` executes scaling, tone mapping, and shader hooks [libavfilter/vf_libplacebo.c:128]().
5. **Output**: The rendered result is processed and sent to the filter's output pad.

Sources: [libavfilter/vf_libplacebo.c:38-135]()

## Configuration and Options

The filter exposes extensive configuration through `AVOption` that maps to libplacebo's rendering parameters.

### Tone Mapping and Gamut Mapping
The filter supports various tone mapping algorithms through internal enums [libavfilter/vf_libplacebo.c:50-64]().

| Enum Value | Algorithm Description |
|------------|-----------------------|
| `TONE_MAP_CLIP` | Clipping [libavfilter/vf_libplacebo.c:52]() |
| `TONE_MAP_BT2390` | BT.2390 EETF [libavfilter/vf_libplacebo.c:55]() |
| `TONE_MAP_REINHARD` | Reinhard [libavfilter/vf_libplacebo.c:58]() |
| `TONE_MAP_MOBIUS` | Mobius [libavfilter/vf_libplacebo.c:59]() |
| `TONE_MAP_HABLE` | Hable (Filmic) [libavfilter/vf_libplacebo.c:60]() |
| `TONE_MAP_SPLINE` | Spline interpolation [libavfilter/vf_libplacebo.c:57]() |

Gamut mapping modes are similarly defined via `GAMUT_MAP_*` enums [libavfilter/vf_libplacebo.c:66-77]().

### Debanding
The filter provides debanding capabilities through `pl_deband_params`. Key options include:
- `deband`: Enable/disable debanding [libavfilter/vf_libplacebo.c:240]().
- `deband_iterations`: Number of debanding iterations [libavfilter/vf_libplacebo.c:241]().
- `deband_threshold`: Debanding threshold [libavfilter/vf_libplacebo.c:242]().
- `deband_radius`: Debanding radius [libavfilter/vf_libplacebo.c:243]().
- `deband_grain`: Amount of grain to add after debanding [libavfilter/vf_libplacebo.c:244]().

### Dynamic Expressions
The filter uses FFmpeg's expression evaluator with variable names defined in `var_names` [libavfilter/vf_libplacebo.c:79-100]().

| Variable | Description |
|----------|-------------|
| `iw`, `in_w` | Width of the input video frame [libavfilter/vf_libplacebo.c:81]() |
| `ih`, `in_h` | Height of the input video frame [libavfilter/vf_libplacebo.c:82]() |
| `ow`, `out_w` | Width of the output video frame [libavfilter/vf_libplacebo.c:83]() |
| `oh`, `out_h` | Height of the output video frame [libavfilter/vf_libplacebo.c:84]() |
| `t`, `in_t` | Input frame pts [libavfilter/vf_libplacebo.c:96]() |
| `n` | Number of frame [libavfilter/vf_libplacebo.c:98]() |

Sources: [libavfilter/vf_libplacebo.c:50-100](), [libavfilter/vf_libplacebo.c:240-244]()

## Hardware Acceleration Integration

The filter integrates with FFmpeg's Vulkan hardware acceleration system (`FFVulkanContext`) [libavfilter/vf_libplacebo.c:154]().

**Vulkan Setup Flow:**
1. **Device Initialization**: The filter can either create its own Vulkan device or import one from a hardware device context via `inherit_device` [libavfilter/vf_libplacebo.c:217]().
2. **Resource Management**: Textures (`pl_tex`) are managed for various processing stages, including linear output composition [libavfilter/vf_libplacebo.c:160-165]().
3. **Shader Cache**: It supports persistent shader caching to speed up initialization and runtime shader compilation [libavfilter/vf_libplacebo.c:215-216]().

Sources: [libavfilter/vf_libplacebo.c:152-218]()

## Implementation Details

### Frame Queue Status
The filter tracks the status of the libplacebo frame queue using `pl_queue_status` to determine if more frames are needed for temporal processing [libavfilter/vf_libplacebo.c:130]().

### AVFrame to pl_frame Mapping
The `pl_map_avframe` utility function from `libplacebo/utils/libav.h` converts an FFmpeg `AVFrame` into a `pl_frame` suitable for libplacebo processing [libavfilter/vf_libplacebo.c:40](). This maps the frame's pixel format, data planes, and metadata (color primaries, transfer characteristics, and color range) to libplacebo's internal representation.

### Scaling Evaluation
The filter utilizes logic from `scale_eval.h` to handle dimension calculations and aspect ratio adjustments [libavfilter/vf_libplacebo.c:36]().

Sources: [libavfilter/vf_libplacebo.c:36-43](), [libavfilter/vf_libplacebo.c:126-135]()

---

