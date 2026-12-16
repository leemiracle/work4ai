<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 6 GPU Rendering Pipeline · fetched 2026-11-12 -->

# GPU Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/addons_core/viewport_vr_preview/configs/default.py
- source/blender/blenlib/CMakeLists.txt
- source/blender/editors/sculpt_paint/CMakeLists.txt
- source/blender/gpu/CMakeLists.txt
- source/blender/gpu/GPU_capabilities.hh
- source/blender/gpu/GPU_shader_builtin.hh
- source/blender/gpu/dummy/dummy_backend.hh
- source/blender/gpu/intern/gpu_backend.hh
- source/blender/gpu/intern/gpu_capabilities.cc
- source/blender/gpu/intern/gpu_capabilities_private.hh
- source/blender/gpu/intern/gpu_shader_builtin.cc
- source/blender/gpu/intern/gpu_texture_mipmap.cc
- source/blender/gpu/metal/mtl_backend.hh
- source/blender/gpu/metal/mtl_backend.mm
- source/blender/gpu/opengl/gl_backend.cc
- source/blender/gpu/opengl/gl_backend.hh
- source/blender/gpu/shader_tool/CMakeLists.txt
- source/blender/gpu/shaders/CMakeLists.txt
- source/blender/gpu/shaders/bsl_shader_linting.cc
- source/blender/gpu/shaders/common/gpu_shader_fullscreen_vert.glsl
- source/blender/gpu/shaders/gpu_shader_sequencer_scope.bsl.hh
- source/blender/gpu/vulkan/vk_backend.hh
- source/blender/io/usd/CMakeLists.txt
- source/blender/render/hydra/CMakeLists.txt

</details>



## Purpose and Scope

This document describes Blender's GPU rendering pipeline, which provides an abstract interface for GPU operations and implements backend-specific rendering paths. The pipeline encompasses:

- **GPU Module Abstraction**: Backend-agnostic interfaces for textures, buffers, shaders, and framebuffers.
- **Backend Implementations**: Primary GPU backends for Vulkan, OpenGL, and Metal.
- **Shader Preprocessing System**: BSL (Blender Shading Language) to GLSL/MSL conversion via the `shader_tool`.
- **Resource Management**: Buffer, texture, and descriptor set lifecycle management.
- **Render Graph**: Command recording and submission infrastructure (primarily in Vulkan).
- **Platform Integration**: GHOST layer for windowing and context creation.

For details on the Vulkan implementation, see [Vulkan Backend](#6.1). For shader processing, see [Shader Preprocessing System](#6.2). For high-level viewport orchestration, see [Draw Engines and Overlays](#6.3).

---

## Architecture Overview

The GPU rendering pipeline is organized into layers that separate high-level drawing logic from platform-specific hardware commands.

### Code-to-System Mapping
The following diagram maps high-level rendering concepts to the specific C++ classes and files that implement them.

```mermaid
graph TB
    subgraph "Application & Draw Management"
        DRW["DRWContext<br/>draw_context.cc"]
        Engines["EEVEE / Workbench<br/>eevee_engine.cc"]
    end
    
    subgraph "GPU Abstraction (source/blender/gpu)"
        GPU_Shader["blender::gpu::Shader Class<br/>gpu_shader.cc"]
        GPU_Context["blender::gpu::Context Singleton<br/>gpu_context.cc"]
        GPU_Backend["blender::gpu::GPUBackend Base<br/>gpu_backend.hh"]
    end
    
    subgraph "Backend Implementation (Vulkan Example)"
        VK_Backend["blender::gpu::VKBackend<br/>vk_backend.cc"]
        VK_Device["blender::gpu::VKDevice<br/>vk_device.cc"]
        VK_Context["blender::gpu::VKContext<br/>vk_context.cc"]
        VK_Graph["blender::gpu::render_graph::VKRenderGraph<br/>vk_render_graph.hh"]
    end
    
    subgraph "Platform Abstraction (GHOST)"
        GHOST_VK["GHOST_ContextVK<br/>GHOST_ContextVK.cc"]
        GHOST_Dev["GHOST_DeviceVK<br/>GHOST_ContextVK.cc"]
    end
    
    Engines --> DRW
    DRW --> GPU_Shader
    DRW --> GPU_Context
    
    GPU_Backend <|-- VK_Backend
    GPU_Context <|-- VK_Context
    
    VK_Backend --> VK_Device
    VK_Context --> VK_Graph
    VK_Device --> GHOST_Dev
    GHOST_Dev --> GHOST_VK
```

Sources:
- [source/blender/gpu/intern/gpu_shader.cc:112-125]()
- [source/blender/gpu/vulkan/vk_backend.cc:39-45]()
- [source/blender/gpu/vulkan/vk_context.cc:28-48]()
- [source/blender/gpu/vulkan/vk_device.cc:138-174]()
- [intern/ghost/intern/GHOST_ContextVK.cc:198-225]()

---

## GPU Module Abstraction

The GPU module provides backend-agnostic interfaces defined in `source/blender/gpu/`. Concrete backends implement these interfaces to allow the rest of Blender to remain agnostic of the underlying graphics API.

### Core Interfaces

| Interface | Purpose | Vulkan Implementation | OpenGL Implementation |
|-----------|---------|----------------------|-----------------------|
| `GPUContext` | Per-thread GPU state | `VKContext` | `GLContext` |
| `GPUBackend` | Backend factory/lifecycle | `VKBackend` | `GLBackend` |
| `GPUShader` | Shader program management | `VKShader` | `GLShader` |
| `GPUTexture` | Image resources | `VKTexture` | `GLTexture` |
| `GPUFrameBuffer` | Render targets | `VKFrameBuffer` | `GLFrameBuffer` |

### Backend Selection and Capability Detection
Blender selects the backend at startup based on user preferences and driver compatibility. For Vulkan, `GPU_vulkan_is_supported_driver` [source/blender/gpu/vulkan/vk_backend.cc:53-140]() performs rigorous checks for known faulty drivers, such as Intel Iris on 10th gen CPUs [source/blender/gpu/vulkan/vk_backend.cc:63-87]() or older NVIDIA drivers on Linux [source/blender/gpu/vulkan/vk_backend.cc:89-118](). 

`GPU_capabilities.hh` defines the `GCaps` structure which tracks hardware features like `hdr_viewport_support` [source/blender/gpu/vulkan/vk_context.cc:107-111]() and various extensions via `VKExtensions` [source/blender/gpu/vulkan/vk_device.hh:34-111]().

Sources:
- [source/blender/gpu/vulkan/vk_backend.cc:53-140]()
- [source/blender/gpu/vulkan/vk_context.cc:67-113]()
- [source/blender/gpu/vulkan/vk_device.cc:34-111]()
- [source/blender/gpu/vulkan/vk_device.hh:34-111]()

---

## Vulkan Backend <a name="6.1"></a>

The Vulkan backend is Blender's modern high-performance path. It uses a **Render Graph** [source/blender/gpu/vulkan/vk_context.cc:126-137]() to defer command recording, allowing for automatic synchronization and optimization of pipeline barriers.

`VKDevice` [source/blender/gpu/vulkan/vk_device.cc:140-177]() manages the logical device (`vk_device_`), queues, and global resource pools. It initializes support for features like `dynamic_rendering_local_read` [source/blender/gpu/vulkan/vk_device.hh:52-54]() to support modern Vulkan rendering paths.

Resource lifecycle is managed via a timeline-based submission system. `VKContext::flush_render_graph` [source/blender/gpu/vulkan/vk_context.cc:169-201]() submits work to the device, ensuring resources are only destroyed after the GPU has finished processing them. Pipelines are managed via `VKPipelinePool` [source/blender/gpu/vulkan/vk_pipeline_pool.cc:1-20]().

For details, see [Vulkan Backend](#6.1).

Sources:
- [source/blender/gpu/vulkan/vk_device.cc:140-177]()
- [source/blender/gpu/vulkan/vk_context.cc:169-201]()
- [source/blender/gpu/vulkan/vk_device.hh:149-223]()
- [source/blender/gpu/vulkan/vk_device.hh:52-54]()

---

## Shader Preprocessing System <a name="6.2"></a>

Blender uses a unified shading approach where source code is defined via `ShaderCreateInfo` [source/blender/gpu/intern/gpu_shader_create_info.hh:99-103]() and then processed for specific backends.

### Shader Compilation Flow
The shader compilation pipeline transitions from high-level metadata to backend-specific code.

```mermaid
graph LR
    subgraph "Input Definitions"
        SCI["blender::gpu::shader::ShaderCreateInfo<br/>gpu_shader_create_info.hh"]
        BSL_Src["BSL Source<br/>eevee_bxdf.bsl.hh"]
    end
    
    subgraph "Preprocessing"
        ST["shader_tool<br/>intern/gpu/shader_tool"]
        Pre["GPU_shader_preprocess_source()<br/>gpu_shader.cc"]
    end
    
    subgraph "Backend Implementation"
        VKC["VKShader<br/>vk_shader.cc"]
        GLC["GLShader<br/>gl_shader.cc"]
        MTLC["MTLShader<br/>mtl_shader.mm"]
    end
    
    SCI --> Pre
    BSL_Src --> Pre
    Pre --> VKC
    Pre --> GLC
    Pre --> MTLC
```

Sources:
- [source/blender/gpu/intern/gpu_shader_create_info.hh:99-103]()
- [source/blender/gpu/intern/gpu_shader.cc:233-236]()
- [source/blender/gpu/vulkan/vk_shader.cc:35-36]()
- [source/blender/gpu/opengl/gl_shader.cc:35-36]()
- [source/blender/gpu/metal/mtl_shader.mm:35-36]()

### Shader Preprocessing Details
The `shader_tool` is a build-time executable [source/blender/gpu/shader_tool/CMakeLists.txt:1-10]() that processes Blender Shading Language (BSL) files. The `SourceProcessor` class [source/blender/gpu/shader_tool/processor.hh:30-32]() handles the conversion of BSL to target languages like GLSL or MSL. For example, `convert_glsl()` [source/blender/gpu/shader_tool/processor.cc:28-51]() and `convert_msl()` [source/blender/gpu/shader_tool/processor.cc:53-83]() perform transformations such as removing comments, handling threadgroup variables, and injecting argument decorators.

Key features:
- **Standard Defines**: `standard_defines` [source/blender/gpu/intern/gpu_shader.cc:134-183]() injects API-specific macros like `GPU_VULKAN`, `GPU_METAL`, or `GPU_OPENGL`.
- **BSL Integration**: Modern EEVEE shaders use `.bsl` headers which are linted as C++ for IDE integration [source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc:1-101]().
- **Named Interfaces**: The system uses macros like `GPU_SHADER_INTERFACE_INFO` to define block structures shared between stages [source/blender/gpu/intern/gpu_shader_create_info.hh:94-98]().

For details, see [Shader Preprocessing System](#6.2).

Sources:
- [source/blender/gpu/intern/gpu_shader.cc:134-183]()
- [source/blender/gpu/intern/gpu_shader_create_info.hh:88-114]()
- [source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc:9-101]()
- [source/blender/gpu/shader_tool/CMakeLists.txt:1-10]()
- [source/blender/gpu/shader_tool/processor.hh:30-32]()
- [source/blender/gpu/shader_tool/processor.cc:28-51]()
- [source/blender/gpu/shader_tool/processor.cc:53-83]()

---

## Draw Engines and Overlays <a name="6.3"></a>

The **Draw Manager (DRW)** orchestrates high-level rendering by grouping geometry into passes. The `DRWContext` tracks the state required for rendering a specific region or viewport.

Engines like **EEVEE** manage their own shader modules [source/blender/draw/engines/eevee/eevee_shader.cc:36-61](). EEVEE performs asynchronous specialization and compilation to prevent UI stalls [source/blender/draw/engines/eevee/eevee_shader.cc:85-110](). Shaders are often created from named `ShaderCreateInfo` blocks using `GPU_shader_create_from_info_name` [source/blender/gpu/intern/gpu_shader.cc:214-224]().

For details, see [Draw Engines and Overlays](#6.3).

Sources:
- [source/blender/draw/engines/eevee/eevee_shader.cc:36-110]()
- [source/blender/gpu/intern/gpu_shader.cc:214-224]()
- [source/blender/draw/CMakeLists.txt:25-152]()

---

## Platform and Context Management

The `GHOST` layer provides the bridge between the OS and the GPU backends. 

### Vulkan Context Lifecycle
For Vulkan, `GHOST_ContextVK` [intern/ghost/intern/GHOST_ContextVK.cc:198-231]() manages the `VkInstance` and `VkPhysicalDevice`.
- **Swapchain**: `GHOST_SwapchainImage` [intern/ghost/intern/GHOST_ContextVK.cc:78-83]() and `GHOST_Frame` [intern/ghost/intern/GHOST_ContextVK.cc:99-106]() manage the synchronization primitives (semaphores/fences) required for presenting images.
- **Syncing**: `VKContext::sync_backbuffer` [source/blender/gpu/vulkan/vk_context.cc:67-113]() detects window resize events from GHOST and recreates the `surface_texture_` and internal framebuffers to match the new window extent.

Sources:
- [intern/ghost/intern/GHOST_ContextVK.cc:78-106]()
- [intern/ghost/intern/GHOST_ContextVK.cc:198-231]()
- [source/blender/gpu/vulkan/vk_context.cc:67-113]()

---

