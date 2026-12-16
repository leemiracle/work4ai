<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/internals.rst
- src/bgfx.cpp
- src/bgfx_p.h
- src/config.h
- src/glimports.h
- src/renderer.h
- src/renderer_d3d11.cpp
- src/renderer_d3d11.h
- src/renderer_d3d12.cpp
- src/renderer_d3d12.h
- src/renderer_gl.cpp
- src/renderer_gl.h
- src/renderer_vk.cpp
- src/renderer_vk.h

</details>



This document describes the internal design and structure of the bgfx rendering library. It aims to provide a high-level overview of the core architecture components that enable bgfx to deliver a consistent, cross-platform rendering API abstracting different graphics backends. Detailed subsystem descriptions are provided in the linked child pages.

---

## System Overview

bgfx is architected as a layered system to separate the application-facing API from the various backend renderer implementations. This enables applications to use a unified API while bgfx internally manages complexities specific to different graphics APIs and platforms.

```mermaid
flowchart TB
    subgraph "Application Space"
        AppCode["Application Code"]
    end
    
    subgraph "bgfx Core (src/bgfx.cpp / src/bgfx_p.h)"
        API["bgfx Public API"]
        Context["bgfx::Context (Main System)"]
        Encoder["bgfx::EncoderImpl (Command Buffer)"]
    end
    
    subgraph "Renderer Backends (RendererContextI Implementations)"
        GL["renderer_gl.cpp (OpenGL)"]
        D3D11["renderer_d3d11.cpp (Direct3D 11)"]
        D3D12["renderer_d3d12.cpp (Direct3D 12)"]
        VK["renderer_vk.cpp (Vulkan)"]
        MTL["renderer_mtl.cpp (Metal)"]
    end
    
    AppCode --> API
    API --> Context
    Context --> Encoder
    Context -- "dispatches to" --> GL
    Context -- "dispatches to" --> D3D11
    Context -- "dispatches to" --> D3D12
    Context -- "dispatches to" --> VK
    Context -- "dispatches to" --> MTL
```

Sources: [src/bgfx.cpp:32-51](), [src/bgfx_p.h:68-80](), [src/renderer_gl.cpp:15-25](), [src/renderer_d3d11.cpp:13-31](), [src/renderer_d3d12.cpp:24-34](), [src/renderer_vk.cpp:20-30](), [src/renderer_mtl.cpp:25-35]()

---

## Core Architecture Components

### 1. The Context and Threading Model

At the center of bgfx is the `bgfx::Context` class which manages the library’s state and controls rendering operations. It acts as the main system coordinating communication between the application and the backend renderers.

- **Threading Model:** bgfx supports both single-threaded and multi-threaded modes controlled by compile-time `BGFX_CONFIG_MULTITHREADED` flags.  
- **Thread Safety Checks:** The library uses macros like `BGFX_CHECK_API_THREAD()` and `BGFX_CHECK_RENDER_THREAD()` to assert correct usage from the API thread versus the render thread.  
- **Callbacks:** A customizable `CallbackI` interface handles platform-specific tasks such as fatal error handling, debug tracing, profiling events, and screenshot captures.

This design allows bgfx to safely queue commands on one thread (API thread) to be executed asynchronously on the rendering thread, enabling efficient multithreaded rendering.

Sources: [src/bgfx.cpp:32-51](), [src/bgfx.cpp:38-50](), [src/bgfx.cpp:152-214](), [src/bgfx_p.h:48-52]()

---

### 2. Command Buffer Model

bgfx employs a deferred execution approach to rendering commands. Instead of executing draw calls immediately, the application issues commands through an `Encoder` interface (`bgfx::EncoderImpl`). These commands are recorded into a command buffer during the frame.

The recorded commands are later flushed and submitted to the GPU by the render thread during `bgfx::frame()`. This architecture enables efficient batch processing and minimizes API overhead.

For full details on command submission and the Encoder interface, see [API Reference](#2.1).

Sources: [src/bgfx.cpp:32-51](), [src/bgfx_p.h:68-80]()

---

### 3. Renderer Interface (`RendererContextI`)

Each graphics backend (OpenGL, Direct3D 11/12, Vulkan, Metal, etc.) implements a common interface called `RendererContextI`. This interface defines the functions required to operate the GPU API behind the scenes, such as resource creation, draw submission, and frame presentation.

bgfx maps abstract rendering concepts onto their backend-specific equivalents inside each implementation:

- **Primitive Topologies:** Converts `bgfx::Topology` enums to native backend primitive types (e.g., `GL_TRIANGLES` in OpenGL, `VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST` in Vulkan).  
- **State Conversion:** Translates bgfx blend, depth/stencil, cull, and other render states to API-specific flags and enums.  
- **Resource Management:** Handles GPU buffers, textures, and shaders using backend-specific resource APIs.

This abstraction layer allows bgfx to support multiple rendering APIs transparently.

For more information on each renderer backend, see [Rendering Backends](#2.2).

Sources: [src/renderer.h:18-20](), [src/renderer_gl.cpp:35-43](), [src/renderer_d3d11.cpp:41-49](), [src/renderer_d3d12.cpp:45-54](), [src/renderer_vk.cpp:40-48]()

---

### 4. Resource Management and Handle System

bgfx uses a handle-based system to represent GPU resources like textures, buffers, shaders, and vertex layouts. Handles are lightweight 16-bit indices rather than raw pointers, improving safety and lifetime management.

This layer abstracts resource details from applications, letting bgfx internally track usage, reference counting, and deletion.

| Code Entity                   | Description                                |
|------------------------------|--------------------------------------------|
| `bgfx::UniformHandle`         | Handle to shader uniform variables           |
| `bgfx::VertexLayoutHandle`   | Handle to vertex layout descriptions          |
| `bgfx::TextureFormat::Enum`  | Enum to represent supported texture formats   |

Resources are backed by platform-specific objects internally but manipulated through handles in the public API.

For details on buffer, texture, and shader management, see [Resource Management](#2.3).

Sources: [src/bgfx_p.h:29-46](), [src/bgfx_p.h:78-80](), [src/renderer_gl.cpp:246-255]()

---

## System Bridging: Natural Language to Code Entities

### Rendering State Translation

The following diagram illustrates how high-level state constructs in the bgfx API map to backend-specific data structures utilized internally by each renderer implementation.

```mermaid
graph LR
    subgraph "bgfx Public API"
        State["BGFX_STATE_WRITE_RGB"]
        BlendFunc["BGFX_STATE_BLEND_FUNC"]
    end

    subgraph "OpenGL Backend"
        GL_Blend["bgfx::gl::s_blendFactor[]"]
    end

    subgraph "Vulkan Backend"
        VK_Blend["bgfx::vk::s_blendFactor[]"]
    end

    subgraph "Direct3D Backend"
        D3D_Blend["bgfx::d3d11::s_blendFactor[]"]
    end

    State -- "indexed by" --> GL_Blend
    BlendFunc -- "indexed by" --> VK_Blend
    BlendFunc -- "indexed by" --> D3D_Blend
```

Sources: [src/renderer_gl.cpp:165-181](), [src/renderer_vk.cpp:78-94](), [src/renderer_d3d11.cpp:91-107]()

---

### Platform Abstraction Layers

bgfx also abstracts platform-specific windowing, context creation, and environment interactions through internal data structures:

```mermaid
classDiagram
    class PlatformData {
        +void* ndt "Native Display Type"
        +void* nwh "Native Window Handle"
        +void* context "Native Rendering Context"
    }
    class Caps {
        +uint64_t supported "Feature Flags"
        +uint32_t vendorId "GPU Vendor ID"
    }
    class RendererContextI {
        <<interface>>
        +submit()
        +createTexture()
        +destroyTexture()
    }
    class Context {
        +PlatformData platformData
        +Caps caps
        +RendererContextI renderer
    }

    PlatformData --> Context : "Initialization Input"
    Caps --> Context : "Runtime Capabilities"
    Context --> RendererContextI : "Backend Dispatch"
```

This hides platform-specific details from the API and renderer implementations, allowing clean separation and portability.

Sources: [src/bgfx.cpp:53-56](), [src/bgfx_p.h:68-80](), [src/renderer_gl.cpp:246-255]()

---

## Internal Subsystems and Child Pages

- **[API Reference](#2.1):** Documentation of the public API surface including initialization, resource creation, rendering functions, and the Encoder command recording interface. Covers binding generation and multi-language support.

- **[Rendering Backends](#2.2):** Detailed explanation of each underlying renderer implementation (OpenGL, Direct3D 11/12, Vulkan, Metal, WebGPU, WebGL), their platform-specific handling, and how they fit into the `RendererContextI` abstraction.

- **[Resource Management](#2.3):** In-depth coverage of how bgfx manages GPU resources like vertex/index buffers, textures, shaders, and uniforms across different platforms using the handle system. Includes handling transient buffers and topology utilities.

- **[Debugging and Profiling](#2.4):** Discusses integration with tools like RenderDoc and NVAPI, debug text/statistics systems, screenshot capture, and profiling via the `CallbackI` interface.

---

This core architecture provides the foundation allowing bgfx to transparently support multiple graphics APIs and platforms while presenting a consistent, efficient, and extensible API to applications.

# End of Core Architecture

---

