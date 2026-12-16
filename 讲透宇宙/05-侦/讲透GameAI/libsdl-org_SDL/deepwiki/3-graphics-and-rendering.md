<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 3 Graphics and Rendering · fetched 2026-11-12 -->

# Graphics and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build-scripts/SDL_migration.cocci
- docs/README-migration.md
- include/SDL3/SDL_gpu.h
- include/SDL3/SDL_oldnames.h
- include/SDL3/SDL_render.h
- include/SDL3/SDL_video.h
- src/dynapi/SDL_dynapi.c
- src/dynapi/SDL_dynapi.sym
- src/dynapi/SDL_dynapi_overrides.h
- src/dynapi/SDL_dynapi_procs.h
- src/events/SDL_windowevents.c
- src/gpu/SDL_gpu.c
- src/gpu/SDL_sysgpu.h
- src/gpu/d3d12/SDL_gpu_d3d12.c
- src/gpu/metal/SDL_gpu_metal.m
- src/gpu/vulkan/SDL_gpu_vulkan.c
- src/render/SDL_render.c
- src/render/SDL_sysrender.h
- src/render/direct3d/SDL_render_d3d.c
- src/render/direct3d11/SDL_render_d3d11.c
- src/render/direct3d12/SDL_render_d3d12.c
- src/render/gpu/SDL_render_gpu.c
- src/render/metal/SDL_render_metal.m
- src/render/opengl/SDL_render_gl.c
- src/render/opengles2/SDL_render_gles2.c
- src/render/ps2/SDL_render_ps2.c
- src/render/psp/SDL_render_psp.c
- src/render/software/SDL_render_sw.c
- src/render/vitagxm/SDL_render_vita_gxm.c
- src/render/vulkan/SDL_render_vulkan.c
- src/video/SDL_sysvideo.h
- src/video/SDL_video.c
- test/testgpu_simple_clear.c
- test/testgpu_spinning_cube.c

</details>



SDL3 provides three complementary rendering systems for different use cases:

- **SDL_Renderer** ([include/SDL3/SDL_render.h:23-48]()): High-level 2D rendering with automatic batching and multi-backend support.
- **SDL_GPU** ([include/SDL3/SDL_gpu.h:27-153]()): Modern cross-platform graphics API for 3D rendering and compute workloads, styled after Metal, Vulkan, and Direct3D 12.
- **SDL_Surface** ([include/SDL3/SDL_surface.h:22-42]()): CPU-side pixel buffers for image manipulation and software rendering.

This page provides an overview of the three systems and how they relate. Detailed implementation documentation is available in sub-pages:
- [2D Rendering System (SDL_Renderer)](#3.1) — Document the SDL_Renderer API, its design philosophy, and command queue architecture for 2D drawing.
- [Modern GPU API (SDL_GPU)](#3.2) — Comprehensive guide to SDL_GPU: command buffers, render passes, pipelines, and explicit GPU control.
- [Surface and Pixel Manipulation](#3.3) — Cover SDL_Surface API, software image manipulation, and CPU-side pixel operations.
- [HDR and Colorspace Management](#3.4) — Cover HDR output properties, colorspace conversion, SDR white level, and HDR headroom.

## Rendering System Architecture

SDL's three rendering systems form a layered architecture. All rendering ultimately presents to an `SDL_Window` managed by the Video subsystem ([include/SDL3/SDL_video.h:25-47]()).

Diagram: SDL3 Rendering System Overview

```mermaid
graph TB
    subgraph Application["Application Layer"]
        App2D["2D Games / UI"]
        App3D["3D Engines / Advanced Graphics"]
        AppImage["Image Processing / Loading"]
    end
    
    subgraph PublicAPIs["SDL Public APIs"]
        RenderAPI["SDL_render.h<br/>SDL_CreateRenderer()<br/>SDL_RenderTexture()<br/>SDL_RenderPresent()"]
        GPUAPI["SDL_gpu.h<br/>SDL_CreateGPUDevice()<br/>SDL_BeginGPURenderPass()<br/>SDL_SubmitGPUCommandBuffer()"]
        SurfaceAPI["SDL_surface.h<br/>SDL_CreateSurface()<br/>SDL_BlitSurface()<br/>SDL_ConvertSurface()"]
    end
    
    subgraph Core["Core Implementation"]
        RenderCore["src/render/SDL_render.c<br/>Command queue system<br/>SDL_renderers list"]
        GPUCore["src/gpu/SDL_gpu.c<br/>Command buffer system"]
        SurfaceCore["src/video/SDL_surface.c<br/>Pixel manipulation<br/>Optimized blitters"]
    end
    
    subgraph VideoSystem["Video Subsystem"]
        Window["SDL_Window<br/>Display target"]
    end
    
    App2D --> RenderAPI
    App3D --> GPUAPI
    AppImage --> SurfaceAPI
    
    RenderAPI --> RenderCore
    GPUAPI --> GPUCore
    SurfaceAPI --> SurfaceCore
    
    RenderCore --> Window
    GPUCore --> Window
    SurfaceCore -.Upload to GPU.-> RenderCore
```

**Sources:**
- [include/SDL3/SDL_render.h:23-48]()
- [include/SDL3/SDL_gpu.h:27-153]()
- [include/SDL3/SDL_video.h:25-47]()
- [src/render/SDL_render.c:110-154]()

## SDL_Renderer Overview

`SDL_Renderer` provides simplified 2D rendering. It is designed to accelerate simple 2D operations like points, lines, rectangles, and textures ([include/SDL3/SDL_render.h:27-35]()). It uses a deferred command queue where draw calls are recorded and then flushed to the GPU backends ([src/render/SDL_render.c:23-30]()).

Diagram: SDL_Renderer Code Entities

```mermaid
graph LR
    subgraph "Public API"
        "SDL_CreateRenderer()"
        "SDL_RenderTexture()"
        "SDL_RenderGeometry()"
        "SDL_RenderPresent()"
    end
    
    subgraph "Internal Logic (src/render/SDL_render.c)"
        "SDL_Renderer"["struct SDL_Renderer"]
        "render_drivers"["static const SDL_RenderDriver* render_drivers[]"]
    end
    
    subgraph "Backends"
        "D3D12_RenderDriver"
        "VULKAN_RenderDriver"
        "METAL_RenderDriver"
        "SW_RenderDriver"
    end
    
    "SDL_CreateRenderer()" --> "SDL_Renderer"
    "SDL_Renderer" --> "render_drivers"
    "render_drivers" --> "D3D12_RenderDriver"
    "render_drivers" --> "VULKAN_RenderDriver"
    "render_drivers" --> "METAL_RenderDriver"
    "render_drivers" --> "SW_RenderDriver"
```

**Renderer Backends:**

| Backend | Driver Symbol | File |
|---------|---------------|------|
| Direct3D 12 | `D3D12_RenderDriver` | [src/render/direct3d12/SDL_render_d3d12.c]() |
| Direct3D 11 | `D3D11_RenderDriver` | [src/render/direct3d11/SDL_render_d3d11.c]() |
| Metal | `METAL_RenderDriver` | [src/render/metal/SDL_render_metal.m]() |
| Vulkan | `VULKAN_RenderDriver` | [src/render/vulkan/SDL_render_vulkan.c]() |
| GPU (API Wrapper) | `GPU_RenderDriver` | [src/render/gpu/SDL_render_gpu.c]() |
| Software | `SW_RenderDriver` | [src/render/software/SDL_render_sw.c]() |

For details, see [2D Rendering System (SDL_Renderer)](#3.1).

**Sources:**
- [include/SDL3/SDL_render.h:27-48]()
- [src/render/SDL_render.c:110-154]()

## SDL_GPU Overview

The `SDL_GPU` API offers a cross-platform way for apps to talk to modern graphics hardware with 3D graphics and compute support ([include/SDL3/SDL_gpu.h:27-29]()). It uses command buffers to collect instructions that are submitted to the GPU in batch ([include/SDL3/SDL_gpu.h:50-55]()).

Diagram: SDL_GPU Code Entities

```mermaid
graph TD
    subgraph "Resource Management"
        "SDL_CreateGPUDevice()"
        "SDL_CreateGPUBuffer()"
        "SDL_CreateGPUTexture()"
        "SDL_CreateGPUGraphicsPipeline()"
    end
    
    subgraph "Execution Flow"
        "SDL_AcquireGPUCommandBuffer()"
        "SDL_BeginGPURenderPass()"
        "SDL_SubmitGPUCommandBuffer()"
    end
    
    subgraph "Backends (src/gpu/)"
        "Vulkan_GPUBootstrap"["src/gpu/vulkan/SDL_gpu_vulkan.c"]
        "D3D12_GPUBootstrap"["src/gpu/d3d12/SDL_gpu_d3d12.c"]
        "Metal_GPUBootstrap"["src/gpu/metal/SDL_gpu_metal.m"]
    end
    
    "SDL_CreateGPUDevice()" --> "Vulkan_GPUBootstrap"
    "SDL_CreateGPUDevice()" --> "D3D12_GPUBootstrap"
    "SDL_CreateGPUDevice()" --> "Metal_GPUBootstrap"
```

**Key Concepts:**
- **Command Buffers**: Acquired via `SDL_AcquireGPUCommandBuffer()` ([include/SDL3/SDL_gpu.h:50]()).
- **Render Passes**: Begun with `SDL_BeginGPURenderPass()` to encode draw commands ([include/SDL3/SDL_gpu.h:62-65]()).
- **Pipelines**: Precalculated state objects created with `SDL_CreateGPUGraphicsPipeline()` ([include/SDL3/SDL_gpu.h:47-49]()).

For details, see [Modern GPU API (SDL_GPU)](#3.2).

**Sources:**
- [include/SDL3/SDL_gpu.h:27-153]()
- [src/gpu/vulkan/SDL_gpu_vulkan.c:1-50]()
- [src/gpu/d3d12/SDL_gpu_d3d12.c:1-123]()

## SDL_Surface Overview

`SDL_Surface` represents pixel data in system RAM ([include/SDL3/SDL_surface.h:138-150]()). It is primarily used for CPU-side manipulation and as a source for GPU textures via `SDL_CreateTextureFromSurface()` ([include/SDL3/SDL_render.h:112]()).

**Common Operations:**
- **Blitting**: Copying pixels between surfaces with `SDL_BlitSurface()` ([src/dynapi/SDL_dynapi_procs.h:85]()).
- **Scaling**: `SDL_BlitSurfaceScaled()` ([src/dynapi/SDL_dynapi_procs.h:87]()).
- **Conversion**: Changing pixel formats with `SDL_ConvertSurface()` ([src/dynapi/SDL_dynapi_procs.h:97]()).

For details, see [Surface and Pixel Manipulation](#3.3).

**Sources:**
- [include/SDL3/SDL_surface.h:138-150]()
- [src/dynapi/SDL_dynapi_procs.h:85-88]()

## System Comparison

| Feature | SDL_Renderer | SDL_GPU | SDL_Surface |
|---------|--------------|---------|-------------|
| **Location** | GPU | GPU | CPU RAM |
| **Complexity** | Low (2D simplified) | High (Explicit control) | Low (Direct access) |
| **3D Support** | No | Yes | No |
| **Compute** | No | Yes | No |
| **Threading** | Main thread only ([include/SDL3/SDL_render.h:46]()) | Parallel recording supported | Thread-safe |

**Sources:**
- [include/SDL3/SDL_render.h:46-47]()
- [include/SDL3/SDL_gpu.h:52-55]()
- [include/SDL3/SDL_surface.h:22-42]()

---

