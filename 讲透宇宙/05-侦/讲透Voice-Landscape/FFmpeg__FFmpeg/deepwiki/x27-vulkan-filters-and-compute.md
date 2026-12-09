<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Vulkan Filters and Compute · fetched 2026-12-09 -->

# Vulkan Filters and Compute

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
- [libavfilter/vf_avgblur_vulkan.c](libavfilter/vf_avgblur_vulkan.c)
- [libavfilter/vf_blend_vulkan.c](libavfilter/vf_blend_vulkan.c)
- [libavfilter/vf_bwdif_vulkan.c](libavfilter/vf_bwdif_vulkan.c)
- [libavfilter/vf_chromaber_vulkan.c](libavfilter/vf_chromaber_vulkan.c)
- [libavfilter/vf_flip_vulkan.c](libavfilter/vf_flip_vulkan.c)
- [libavfilter/vf_fruc_vulkan.c](libavfilter/vf_fruc_vulkan.c)
- [libavfilter/vf_gblur_vulkan.c](libavfilter/vf_gblur_vulkan.c)
- [libavfilter/vf_interlace_vulkan.c](libavfilter/vf_interlace_vulkan.c)
- [libavfilter/vf_libplacebo.c](libavfilter/vf_libplacebo.c)
- [libavfilter/vf_overlay_vulkan.c](libavfilter/vf_overlay_vulkan.c)
- [libavfilter/vf_owdenoise.c](libavfilter/vf_owdenoise.c)
- [libavfilter/vf_premultiply.c](libavfilter/vf_premultiply.c)
- [libavfilter/vf_scale_vulkan.c](libavfilter/vf_scale_vulkan.c)
- [libavfilter/vf_transpose_vulkan.c](libavfilter/vf_transpose_vulkan.c)
- [libavfilter/vf_vignette.c](libavfilter/vf_vignette.c)
- [libavfilter/vf_xfade_vulkan.c](libavfilter/vf_xfade_vulkan.c)
- [libavfilter/vsrc_testsrc_vulkan.c](libavfilter/vsrc_testsrc_vulkan.c)
- [libavfilter/vulkan/Makefile](libavfilter/vulkan/Makefile)
- [libavfilter/vulkan/avgblur.comp.glsl](libavfilter/vulkan/avgblur.comp.glsl)
- [libavfilter/vulkan/blackdetect.comp.glsl](libavfilter/vulkan/blackdetect.comp.glsl)
- [libavfilter/vulkan/blend.comp.glsl](libavfilter/vulkan/blend.comp.glsl)
- [libavfilter/vulkan/bwdif.comp.glsl](libavfilter/vulkan/bwdif.comp.glsl)
- [libavfilter/vulkan/debayer.comp.glsl](libavfilter/vulkan/debayer.comp.glsl)
- [libavfilter/vulkan/fruc_grayscale.comp.glsl](libavfilter/vulkan/fruc_grayscale.comp.glsl)
- [libavfilter/vulkan/fruc_interpolate.comp.glsl](libavfilter/vulkan/fruc_interpolate.comp.glsl)
- [libavfilter/vulkan/interlace.comp.glsl](libavfilter/vulkan/interlace.comp.glsl)
- [libavfilter/vulkan/overlay.comp.glsl](libavfilter/vulkan/overlay.comp.glsl)
- [libavfilter/vulkan/scale.comp.glsl](libavfilter/vulkan/scale.comp.glsl)
- [libavfilter/vulkan/xfade.comp.glsl](libavfilter/vulkan/xfade.comp.glsl)
- [libavfilter/vulkan_filter.c](libavfilter/vulkan_filter.c)
- [libavfilter/vulkan_filter.h](libavfilter/vulkan_filter.h)
- [libavfilter/wavelet97.c](libavfilter/wavelet97.c)
- [libavfilter/wavelet97.h](libavfilter/wavelet97.h)

</details>



This document provides a comprehensive technical overview of Vulkan-accelerated filtering and compute operations within FFmpeg. It details the implementation, data flow, and key components of Vulkan-based video filters such as scaling, denoising (`nlmeans`), crossfading, deinterlacing (`bwdif`), and frame rate upconversion (`fruc`). It also covers the integration of GLSL compute shaders compiled to SPIR-V and the relevant build rules for incorporating these shaders.

---

## Overview

FFmpeg leverages Vulkan's low-level GPU compute power to accelerate various video processing filters and codecs. Vulkan filters utilize compute shaders written in GLSL and support complex image operations with efficient GPU resource management via FFmpeg’s Vulkan wrapper infrastructure.

**Primary areas covered:**

- Vulkan filter framework and generic filter abstractions in `libavfilter/vulkan_filter.c`
- Specific Vulkan filters:
  - `scale_vulkan` (scaling and colorspace conversions)
  - `nlmeans_vulkan` (non-local means denoising)
  - `xfade` (video crossfade transitions)
  - `bwdif` (deinterlacing filter)
  - `fruc` (frame rate upconversion using optical flow)
- GLSL-based compute shader integration and compilation
- Vulkan resource, execution, and synchronization abstractions
- Build rules for compiling GLSL shaders into SPIR-V object files

Sources: [libavfilter/vulkan_filter.c:1-120](), [libavfilter/vf_scale_vulkan.c:1-216](), [libavfilter/vf_nlmeans_vulkan.c:1-206](), [libavfilter/vf_xfade_vulkan.c:70-190](), [libavfilter/vf_bwdif_vulkan.c:39-122](), [libavfilter/vf_fruc_vulkan.c:40-117](), [libavfilter/vulkan/Makefile:1-25]()

---

## 1. Vulkan Filter Framework (`vulkan_filter.c`)

At the core of Vulkan-based filters is a shared framework implemented in `libavfilter/vulkan_filter.c`. It provides abstractions for initializing Vulkan contexts, managing execution pools, descriptor sets, and dispatching compute shaders with push constants and resources. The framework supports multiple generic execution patterns like single-pass, two-pass, and multi-input filters through reusable API functions.

### Key Concepts and Data Flow

- **`FFVulkanContext`**: Central Vulkan context holding device handles, queues, and function pointers.
- **`FFVkExecPool` and `FFVkExecContext`**: Manage queues of command buffers and asynchronous dispatch sessions.
- **Descriptor Sets**: Bindings for input/output images and buffers described by `FFVulkanDescriptorSetBinding`.
- **Push Constants and Specialization Constants**: Used to pass uniforms efficiently to shaders.
- **Resource Lifecycle**: Initialization includes checking frame context compatibility, setting up Vulkan samplers, and creating descriptor sets for shader inputs/outputs.

### Typical Initialization Flow

1. Check if an existing Vulkan frames context can be reused based on format, usage, and tiling.
2. If incompatible, create a new `AVHWFramesContext` configured for `VK_IMAGE_TILING_OPTIMAL` and required usages (`SAMPLED_BIT | STORAGE_BIT`).
3. Load Vulkan functions and device properties (e.g., queue families).
4. Initialize descriptor sets according to the filter's input/output characteristics.

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    NaturalInput["Input Video Frame"] -->|av_frame_get_plane_buffer| CodeFrame[AVFrame]
    CodeFrame -->|hw_frames_ctx| CodeHWFrames[AVHWFramesContext]
    CodeHWFrames -->|ff_vk_filter_init_context| CodeVkCtx[FFVulkanContext]
    CodeVkCtx -->|ff_vk_exec_pool_init| CodeExecPool[FFVkExecPool]
    CodeExecPool -->|ff_vk_get_compute_exec| CodeExecCtx[FFVkExecContext]
    CodeExecCtx -->|vkCmdDispatch| ShaderDispatch["GLSL Compute Shader Dispatch"]
```

Sources: [libavfilter/vulkan_filter.c:25-115](), [libavfilter/vulkan_filter.h:25-68](), [libavutil/hwcontext_vulkan.c:187-210]()

---

## 2. Specific Vulkan Filters

### 2.1 Scale Vulkan (`vf_scale_vulkan.c`)

This filter performs high-quality scaling and colorspace conversion using Vulkan compute shaders.

- **Supported scaling algorithms**: Bilinear and Nearest neighbor.
- **Output formats**: Copy, NV12, YUV420P, YUV444P.
- **Initialization (`init_filter`)**:
  - Loads shader `scale.comp.spv`.
  - Creates Vulkan sampler according to interpolation mode.
  - Configures push constants with cropping, chroma location, and YUV conversion matrix.
  - Links shader and creates execution pool.

- **Execution**:
  - Bindings include `input_img` (combined image sampler) and `output_img` (storage image).
  - Push constants provide dynamic parameters per dispatch.

The filter also supports a debayer mode with separate shaders for low and high quality interpolation.

Sources: [libavfilter/vf_scale_vulkan.c:89-195](), [libavfilter/vulkan/Makefile:11-12]()

---

### 2.2 Non-Local Means Vulkan (`vf_nlmeans_vulkan.c`)

A denoise filter leveraging multiple compute shader passes optimized with integral images.

- **Shaders**:
  - Horizontal and vertical integral image passes.
  - Weight computation pass.
  - Final denoise pass.

- **Pipeline**:
  - Uses push constants with image size, strength, and patch parameters.
  - Utilizes multiple descriptor sets for input images and offset buffers.
  - Manages intermediate buffers with `AVRefStructPool` for resource reuse.

- **Execution**:
  - Sequential dispatches of each shader step.
  - Uses workgroup size of 32 for efficient GPU utilization.

Sources: [libavfilter/vf_nlmeans_vulkan.c:42-205](), [libavfilter/vulkan/Makefile:22-25]()

---

### 2.3 XFade Vulkan (`vf_xfade_vulkan.c`)

Implements a variety of fade transition effects between two video inputs.

- **Transitions Supported**: Multiple modes like wipe, dissolve, slide, etc.
- **Shader**: `xfade.comp.spv`
- **Descriptor sets**:
  - Two combined image samplers for input images.
  - One storage image for output.
- **Push constant structure**:
  - Contains `progress` parameter driving the interpolation progress.
  - Transition mode constants.

- **Operation**:
  - Blends two inputs based on `progress`.
  - Various transition algorithms implemented inside the GLSL shader.

Sources: [libavfilter/vf_xfade_vulkan.c:70-190](), [libavfilter/vulkan/Makefile:21]()

---

### 2.4 BWDIF Vulkan (`vf_bwdif_vulkan.c`)

Vulkan compute version of BWDIF for deinterlacing.

- **Input**: Three frames (previous, current, next) passed as `VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE`.
- **Shader**: `bwdif.comp.spv`
- **Push Constants**: Parity, top-field-first (TFF), and current field boolean flags.
- **Execution**: Single dispatch to deinterlace based on parameter configuration.

Sources: [libavfilter/vf_bwdif_vulkan.c:39-122](), [libavfilter/vulkan/Makefile:7]()

---

### 2.5 FRUC Vulkan (`vf_fruc_vulkan.c`)

Frame Rate Up-Conversion filter using Vulkan and NVIDIA’s optical flow extension.

- **Key Features**:
  - Uses `VK_NV_optical_flow` for motion estimation.
  - Shaders: grayscale conversion (`fruc_grayscale.comp.spv`), and interpolation (`fruc_interpolate.comp.spv`).
- **Synchronization**:
  - Uses multiple timeline semaphores `sem_gray`, `sem_flow`, and `sem_interp` to coordinate shader stages and queue submissions.
- **Frame Management**:
  - `FRUCFlowSlot` structures manage double-buffered flow slots and their resources.
- **Push Constants**:
  - Grayscale pass and interpolate pass have dedicated push constant structures with frame dimensions and motion parameters.

Sources: [libavfilter/vf_fruc_vulkan.c:40-117](), [libavfilter/vulkan/Makefile:16-17]()

---

### Other Vulkan Filters

FFmpeg implements additional Vulkan-accelerated filters with similar infrastructure:

| Filter Name           | Purpose                          | Shader(s)                     |
|-----------------------|---------------------------------|-------------------------------|
| avgblur_vulkan        | Apply average blur filter        | avgblur.comp.spv              |
| gblur_vulkan          | Gaussian blur                   | gblur.comp.spv                |
| chromaber_vulkan      | Correct chromatic aberration    | chromaber.comp.spv            |
| color_vulkan          | Color adjustments               | color.comp.spv                |
| flip_vulkan           | Flip (horizontal/vertical)      | flip.comp.spv                 |
| interlace_vulkan      | Interlace video frames          | interlace.comp.spv            |
| overlay_vulkan        | Video overlay                   | overlay.comp.spv              |
| transpose_vulkan      | Rotate / transpose frames       | transpose.comp.spv            |
| blend_vulkan          | Blend two frames                | blend.comp.spv                |
| blackdetect_vulkan    | Black frame detection           | blackdetect.comp.spv          |

Sources: [libavfilter/vulkan/Makefile:4-25](), [libavfilter/vf_avgblur_vulkan.c:186-198](), [libavfilter/vf_gblur_vulkan.c:34-51](), [libavfilter/vf_overlay_vulkan.c:186-210](), [libavfilter/vf_transpose_vulkan.c:186-194]()

---

## 3. GLSL Compute Shaders and Build Rules Integration

### 3.1 Compute Shader Compilation

- Shaders are authored in GLSL and compiled offline to SPIR-V binary objects (`*.comp.spv.o`).
- These binary objects are linked into FFmpeg filters as object files.
- Build rules located in `libavfilter/vulkan/Makefile` specify which shaders are compiled and included based on configuration.

**Example Build Entries:**

```make
OBJS-$(CONFIG_SCALE_VULKAN_FILTER) += vulkan/scale.comp.spv.o \
                                      vulkan/debayer.comp.spv.o
OBJS-$(CONFIG_NLMEANS_VULKAN_FILTER) += vulkan/nlmeans_horizontal.comp.spv.o \
                                        vulkan/nlmeans_vertical.comp.spv.o \
                                        vulkan/nlmeans_weights.comp.spv.o \
                                        vulkan/nlmeans_denoise.comp.spv.o
OBJS-$(CONFIG_XFADE_VULKAN_FILTER) += vulkan/xfade.comp.spv.o
```

Sources: [libavfilter/vulkan/Makefile:1-25]()

### 3.2 Shader Integration in Code

- Shaders are loaded via `ff_vk_shader_load()` specifying the stage (compute), specialization constants, and workgroup sizes.
- Descriptor sets and push constants are defined and attached to shaders before linking.
- Dispatch configurations specify the compute grid size (typically based on image dimensions and workgroup size).

Sources: [libavfilter/vulkan_filter.c:40-100]()

### 3.3 Shader Resource Bindings

- `FFVulkanDescriptorSetBinding` defines each resource type in a descriptor set:
  - Types include `VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER`, `VK_DESCRIPTOR_TYPE_STORAGE_IMAGE`, and `VK_DESCRIPTOR_TYPE_STORAGE_BUFFER`.
  - Descriptor sets for each shader handle input images (read-only), intermediate buffers (read/write), and output images (write-only).

Sources: [libavfilter/vulkan_filter.h:20-60]()

---

## 4. Vulkan Filters Architecture Diagram

```mermaid
graph TD
    subgraph VulkanFilters["FFmpeg Vulkan Filters"]
    ScaleVulkan["vf_scale_vulkan.c"]
    NLMeansVulkan["vf_nlmeans_vulkan.c"]
    XFadeVulkan["vf_xfade_vulkan.c"]
    BWDIFVulkan["vf_bwdif_vulkan.c"]
    FRUCVulkan["vf_fruc_vulkan.c"]
    VulkanFilterFramework["vulkan_filter.c"]
    end

    subgraph VulkanCore["Vulkan Core Abstractions"]
    FFVulkanContext["FFVulkanContext"]
    FFVkExecPool["FFVkExecPool"]
    FFVkExecContext["FFVkExecContext"]
    FFVulkanShader["FFVulkanShader"]
    end

    VulkanFilterFramework --> FFVulkanContext
    VulkanFilterFramework --> FFVkExecPool
    VulkanFilterFramework --> FFVulkanShader

    ScaleVulkan --> VulkanFilterFramework
    NLMeansVulkan --> VulkanFilterFramework
    XFadeVulkan --> VulkanFilterFramework
    BWDIFVulkan --> VulkanFilterFramework
    FRUCVulkan --> VulkanFilterFramework

    FFVulkanShader --> SPIRVObj["*.comp.spv.o"]
    FFVkExecContext --> DispatchCmd["vkCmdDispatch"]
```

Sources: [libavfilter/vulkan_filter.c:1-120](), [libavfilter/vulkan/Makefile:1-25]()

---

## 5. Summary Table of Key Files and Responsibilities

| File                         | Description                                                        |
|------------------------------|--------------------------------------------------------------------|
| `libavfilter/vulkan_filter.c` | Core Vulkan filter framework, context and execution management.    |
| `libavfilter/vf_scale_vulkan.c` | Scaling and colorspace conversion filter with Vulkan.             |
| `libavfilter/vf_nlmeans_vulkan.c` | Multi-pass denoising filter utilizing integral images.            |
| `libavfilter/vf_xfade_vulkan.c` | Video crossfade transitions between two frames.                   |
| `libavfilter/vf_bwdif_vulkan.c` | Vulkan-based deinterlacing filter.                                |
| `libavfilter/vf_fruc_vulkan.c` | Frame rate upconversion using NVIDIA optical flow extension.      |
| `libavfilter/vulkan/Makefile` | Build rules compiling GLSL shaders to SPIR-V binaries.             |
| `libavutil/vulkan.h`          | Core Vulkan context, execution, buffer, shader type definitions.   |
| `libavutil/vulkan.c`           | Vulkan function loading, property queries, and helper utilities.  |

Sources: [libavfilter/vulkan_filter.c:1-120](), [libavfilter/vulkan/Makefile:1-25](), [libavutil/vulkan.h:1-100]()

---

# References

- `libavfilter/vulkan_filter.c`, `libavfilter/vulkan_filter.h` [libavfilter/vulkan_filter.c:1-120](), [libavfilter/vulkan_filter.h:1-68]()
- `libavfilter/vf_scale_vulkan.c` [libavfilter/vf_scale_vulkan.c:1-216]()
- `libavfilter/vf_nlmeans_vulkan.c` [libavfilter/vf_nlmeans_vulkan.c:1-206]()
- `libavfilter/vf_xfade_vulkan.c` [libavfilter/vf_xfade_vulkan.c:70-190]()
- `libavfilter/vf_bwdif_vulkan.c` [libavfilter/vf_bwdif_vulkan.c:39-122]()
- `libavfilter/vf_fruc_vulkan.c` [libavfilter/vf_fruc_vulkan.c:40-117]()
- `libavfilter/vulkan/Makefile` [libavfilter/vulkan/Makefile:1-25]()
- `libavutil/vulkan.h` [libavutil/vulkan.h:1-210]()
- `libavutil/vulkan.c` [libavutil/vulkan.c:1-170]()

---

