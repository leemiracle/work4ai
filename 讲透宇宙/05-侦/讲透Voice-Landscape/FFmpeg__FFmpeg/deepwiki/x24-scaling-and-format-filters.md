<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Scaling and Format Filters · fetched 2026-12-09 -->

# Scaling and Format Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compat/cuda/cuda_runtime.h](compat/cuda/cuda_runtime.h)
- [libavcodec/fflcms2.c](libavcodec/fflcms2.c)
- [libavfilter/buffersink.c](libavfilter/buffersink.c)
- [libavfilter/buffersink.h](libavfilter/buffersink.h)
- [libavfilter/buffersrc.c](libavfilter/buffersrc.c)
- [libavfilter/buffersrc.h](libavfilter/buffersrc.h)
- [libavfilter/cuda/vector_helpers.cuh](libavfilter/cuda/vector_helpers.cuh)
- [libavfilter/version_major.h](libavfilter/version_major.h)
- [libavfilter/vf_format.c](libavfilter/vf_format.c)
- [libavfilter/vf_hqdn3d.c](libavfilter/vf_hqdn3d.c)
- [libavfilter/vf_hqdn3d.h](libavfilter/vf_hqdn3d.h)
- [libavfilter/vf_lcevc.c](libavfilter/vf_lcevc.c)
- [libavfilter/vf_null.c](libavfilter/vf_null.c)
- [libavfilter/vf_scale.c](libavfilter/vf_scale.c)
- [libavfilter/vf_scale_cuda.c](libavfilter/vf_scale_cuda.c)
- [libavfilter/vf_scale_cuda.cu](libavfilter/vf_scale_cuda.cu)
- [libavfilter/vf_scale_cuda.h](libavfilter/vf_scale_cuda.h)
- [libavfilter/vf_setparams.c](libavfilter/vf_setparams.c)
- [libavfilter/vf_thumbnail_cuda.c](libavfilter/vf_thumbnail_cuda.c)
- [libavfilter/vf_transpose_cuda.c](libavfilter/vf_transpose_cuda.c)
- [libavfilter/vf_transpose_cuda.cu](libavfilter/vf_transpose_cuda.cu)
- [libavutil/csp.c](libavutil/csp.c)
- [libavutil/csp.h](libavutil/csp.h)
- [libavutil/pixdesc.c](libavutil/pixdesc.c)
- [libavutil/pixfmt.h](libavutil/pixfmt.h)
- [libavutil/tests/color_utils.c](libavutil/tests/color_utils.c)
- [libavutil/tests/csp.c](libavutil/tests/csp.c)
- [tests/ref/fate/color_utils](tests/ref/fate/color_utils)
- [tests/ref/fate/csp](tests/ref/fate/csp)
- [tests/ref/fate/filter-scale_cuda-resize-bgra-nv12-down](tests/ref/fate/filter-scale_cuda-resize-bgra-nv12-down)
- [tests/ref/fate/filter-scale_cuda-resize-bgra-p010-up](tests/ref/fate/filter-scale_cuda-resize-bgra-p010-up)
- [tests/ref/fate/filter-scale_cuda-resize-bgra-yuv444p-h](tests/ref/fate/filter-scale_cuda-resize-bgra-yuv444p-h)
- [tests/ref/fate/filter-scale_cuda-resize-crop-nv12-bgra](tests/ref/fate/filter-scale_cuda-resize-crop-nv12-bgra)
- [tests/ref/fate/filter-scale_cuda-resize-nv12-bgra-up](tests/ref/fate/filter-scale_cuda-resize-nv12-bgra-up)
- [tests/ref/fate/filter-scale_cuda-resize-p010-bgra-down](tests/ref/fate/filter-scale_cuda-resize-p010-bgra-down)
- [tests/ref/fate/filter-scale_cuda-resize-step-p010](tests/ref/fate/filter-scale_cuda-resize-step-p010)
- [tests/ref/fate/imgutils](tests/ref/fate/imgutils)
- [tests/ref/fate/sws-pixdesc-query](tests/ref/fate/sws-pixdesc-query)

</details>



This page documents the video filters responsible for scaling and format conversion within FFmpeg's `libavfilter` library. It covers the general-purpose `vf_scale` filter, its hardware-accelerated variants (`scale_cuda`, `scale_vaapi`, `scale_npp`, `scale_vt`), the advanced `vf_zscale` filter, and the `scale_eval` and `setparams` filters. The page details how these filters leverage `libswscale`'s graph-based architecture and interact with FFmpeg's format negotiation system.

## Overview of Scaling and Format Conversion

Scaling and format conversion are fundamental operations in video processing, involving changes to resolution, pixel format, color space, and other frame properties. FFmpeg provides several filters to handle these tasks, with `vf_scale` being the primary software-based solution. For performance-critical applications, hardware-accelerated variants offload these computations to dedicated hardware. The `libswscale` library is the underlying engine for most of these operations, offering a flexible and optimized framework for image manipulation.

The `libswscale` architecture utilizes a graph of passes (`SwsPass`) to represent a sequence of image processing operations. This allows for modularity, optimization, and the integration of various backends (CPU, CUDA, Vulkan, etc.).

Sources:
* [libswscale/graph.c:1-19]()
* [libswscale/graph.h]()

## `vf_scale` Filter

The `vf_scale` filter (`libavfilter/vf_scale.c`) is the general-purpose software scaling and pixel format conversion filter. It is highly configurable and supports a wide range of scaling algorithms and pixel formats.

### Integration with `libswscale`

`vf_scale` acts as a wrapper around `libswscale`. When `vf_scale` is initialized, it creates an `SwsContext` (`libswscale/swscale.h`) which encapsulates the scaling and conversion parameters. This `SwsContext` then builds an `SwsGraph` (`libswscale/graph.h`) internally, representing the sequence of operations needed to transform the input frame to the desired output format and resolution.

The `SwsGraph` is composed of `SwsPass` objects, each representing a specific processing step (e.g., color space conversion, horizontal scaling, vertical scaling, dithering). These passes are compiled into optimized micro-operations (`SwsUOp`) by `libswscale`'s dispatch system (`libswscale/ops_dispatch.c`).

### Data Flow

1.  **Input Frame:** `vf_scale` receives an `AVFrame` from the upstream filter.
2.  **`SwsContext` Setup:** If not already set up, `vf_scale` configures an `SwsContext` based on the input and output frame properties (width, height, pixel format, color space, etc.) and user-defined options (e.g., scaling algorithm).
3.  **`SwsGraph` Execution:** The `scale_filter_frame` function in `libavfilter/vf_scale.c` calls `ff_sws_graph_run` to execute the `SwsGraph`. This involves:
    *   Allocating intermediate buffers as needed by the `SwsPass` objects (`libswscale/graph.c:57-100]`).
    *   Dispatching processing tasks to worker threads if thread counts exceed 1 (`libswscale/graph.h:134]`).
    *   Each `SwsPass`'s `run` function (`libswscale/graph.h:46]`) is invoked to execute the compiled micro-operations on image data.
4.  **Output Frame:** The processed `AVFrame` is passed downstream.

### Key `vf_scale` Options

*   `width`, `height`: Output resolution.
*   `w`, `h`: Aliases for `width` and `height`.
*   `size`: Shorthand for `width`x`height`.
*   `flags`: Scaling algorithm flags (e.g., `SWS_BICUBIC`, `SWS_LANCZOS`).
*   `in_color_matrix`, `out_color_matrix`: Specify input/output color matrices.
*   `in_range`, `out_range`: Specify input/output color ranges (`tv`, `pc`).
*   `force_original_aspect_ratio`: Control aspect ratio handling.

Sources:
* [libavfilter/vf_scale.c]()
* [libswscale/graph.c:57-100]()
* [libswscale/graph.h:46]()
* [libswscale/graph.h:134]()
* [libswscale/ops_dispatch.c]()
* [libswscale/swscale.h]()

## Hardware-Accelerated Scaling Filters

FFmpeg provides several hardware-accelerated variants of the scaling filter, leveraging specific hardware APIs for improved performance. These filters typically offload the entire scaling and format conversion pipeline to the GPU or dedicated hardware blocks.

### `scale_cuda`

The `scale_cuda` filter (`libavfilter/vf_scale_cuda.c`) uses NVIDIA's CUDA platform for GPU-accelerated scaling. It utilizes the NVIDIA Performance Primitives (NPP) library for optimized image processing routines.

*   **Implementation:** `libavfilter/vf_scale_cuda.c` and `libavfilter/vf_scale_cuda.cu` contain the host-side and device-side CUDA code, respectively. The `CUDAScaleContext` struct manages the CUDA context, module, functions, and filter sets (`libavfilter/vf_scale_cuda.c:147-194]`).
*   **Data Transfer:** Input frames are transferred to CUDA device memory, processed by NPP functions, and transferred back to host memory or another hardware context.
*   **Supported Formats:** `scale_cuda` supports a variety of planar and semi-planar YUV formats, as well as RGB/BGR formats (`libavfilter/vf_scale_cuda.c:48-75]`).

Sources:
* [libavfilter/vf_scale_cuda.c]()
* [libavfilter/vf_scale_cuda.cu]()

### `scale_vaapi`

The `scale_vaapi` filter (`libavfilter/vf_scale_vaapi.c`) uses the Video Acceleration API (VAAPI) for hardware-accelerated scaling on Intel GPUs and other VAAPI-compatible hardware. Input and output frames are represented as VAAPI surfaces, and scaling operations are performed directly on these surfaces by the VAAPI driver.

Sources:
* [libavfilter/vf_scale_vaapi.c]()

### `scale_npp`

The `scale_npp` filter (`libavfilter/vf_scale_npp.c`) is another CUDA-based scaling filter leveraging the NVIDIA Performance Primitives (NPP) library.

Sources:
* [libavfilter/vf_scale_npp.c]()

### `scale_vt`

The `scale_vt` filter (`libavfilter/vf_scale_vt.c`) utilizes Apple's VideoToolbox framework for hardware-accelerated scaling on macOS and iOS devices.

Sources:
* [libavfilter/vf_scale_vt.c]()

### `scale_vulkan`

The `scale_vulkan` filter (`libavfilter/vf_scale_vulkan.c`) leverages the Vulkan API for GPU-accelerated scaling using compute shaders.

*   **Implementation:** Manages the Vulkan context (`FFVulkanContext`), execution pool (`FFVkExecPool`), and shaders. The actual scaling logic is implemented in GLSL compute shaders (`libavfilter/vulkan/scale.comp.glsl`).
*   **Shader Compilation:** Loads pre-compiled SPIR-V shaders (`libavfilter/vf_scale_vulkan.c:30-34`) and configures them with specialization constants (`libavfilter/vf_scale_vulkan.c:130-137`).
*   **Color Conversion:** Calculates YUV conversion matrices based on the input color space (`libavfilter/vf_scale_vulkan.c:163-178`).

Sources:
* [libavfilter/vf_scale_vulkan.c]()

## `vf_zscale` Filter

The `vf_zscale` filter (`libavfilter/vf_zscale.c`) is an advanced scaling filter that provides high-quality scaling and color space conversion, tailored for HDR and wide gamut content.

### Key Features

*   **Advanced Color Management:** Offers extensive options for color space conversion, primaries, transfer characteristics, and matrix coefficients.
*   **High-Quality Scaling Algorithms:** Integrates sophisticated scaling algorithms providing high visual quality.

Sources:
* [libavfilter/vf_zscale.c]()

## `scale_eval` Filter

The `scale_eval` filter (`libavfilter/scale_eval.c`) is a utility filter that allows dynamic evaluation of scaling parameters.

*   **Dynamic Parameters:** Takes expressions as input for width, height, and aspect ratio. Evaluated per-frame, utilizing variables such as `in_w`, `in_h`, `out_w`, `out_h`, `a`, `sar`, `dar`, `n`, and `t` (`libavfilter/vf_scale.c:46-81`).

Sources:
* [libavfilter/scale_eval.c]()
* [libavfilter/vf_scale.c:46-81]()

## `setparams` Filter

The `setparams` filter is a generic filter that allows setting various frame parameters, including pixel format, width, height, color space, and aspect ratio, ensuring correct format negotiation and metadata propagation.

Sources:
* [libavfilter/vf_format.c]()

## `libswscale` and Format Negotiation

The `libswscale` library is central to how FFmpeg handles image scaling and format conversion via its graph-based architecture.

### `SwsGraph` Architecture

The `SwsGraph` (`libswscale/graph.h`) represents the entire sequence of operations required for a conversion, built by `ff_sws_graph_init` (`libswscale/graph.h:192-193`).

Diagram: SwsGraph Structure
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SwsContext"] --> B["SwsFormat src"]
        A --> C["SwsFormat dst"]
        B --> D["SwsPass passes"]
        C --> D
        D --> E["SwsPass pass1"]
        D --> F["SwsPass pass2"]
        E --> H["SwsPassBuffer output1"]
        H --> F
        A --> J["AVSliceThread slicethread"]
    end
```
Sources:
* [libswscale/graph.h]()
* [libswscale/format.h]()

### `SwsPass` and `SwsOp`

Each `SwsPass` (`libswscale/graph.h:85-122`) represents a processing stage with an input and an output buffer (`SwsPassBuffer`). The core logic of a pass is executed via its `run` function (`libswscale/graph.h:46`), executing a series of `SwsOp` operations (`libswscale/ops.h:36-70`).

Diagram: SwsPass and SwsOp Hierarchy
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SwsPass"] --> B["SwsPassFunc run"]
        B --> C["SwsOpList ops"]
        C --> D["SwsOp op1"]
        C --> E["SwsOp op2"]
        D --> G["SwsPixelType type"]
        D --> H["SwsReadWriteOp rw"]
        D --> I["SwsPackOp pack"]
        D --> O["SwsScaleOp scale"]
        D --> P["SwsDitherOp dither"]
        D --> Q["SwsFilterOp filter"]
    end
```
Sources:
* [libswscale/graph.h:46]()
* [libswscale/graph.h:85-122]()
* [libswscale/ops.h:36-70]()

### `SwsOpBackend` and `SwsCompiledOp`

`libswscale` supports multiple backends (`SwsOpBackend`) for executing `SwsOp`s, including generic C (`backend_c`), AArch64 (`backend_aarch64`), x86 (`backend_x86`), and Vulkan (`backend_spirv`) (`libswscale/ops.c:39-47`). `ff_sws_ops_compile` (`libswscale/ops_dispatch.c:106-126`) compiles the operation list into a `SwsCompiledOp`.

Sources:
* [libswscale/ops.c:39-47]()
* [libswscale/ops_dispatch.c:106-126]()

### Format Negotiation

The filter system participates in format negotiation through `AVFilterFormats` and `ff_set_common_formats2` (`libavfilter/vf_format.c:172-179`). The `libswscale` library checks support via `ff_sws_format_is_supported` (`libswscale/format.c`).

Sources:
* [libavfilter/vf_format.c:142-179]()
* [libswscale/format.c]()

### Optimization and `SwsUOp`

The `libswscale` optimizer (`libswscale/ops_optimizer.c`) combines, reorders, and eliminates redundant operations, translating them into `SwsUOp` micro-operations (`libswscale/uops.h`) mapped to SIMD instructions or GPU kernels.

Sources:
* [libswscale/ops_optimizer.c]()
* [libswscale/uops.h]()
* [tests/checkasm/sw_ops.c]()

---

