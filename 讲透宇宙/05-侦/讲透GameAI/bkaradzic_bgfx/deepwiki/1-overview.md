<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .gitattributes
- .github/workflows/main.yml
- 3rdparty/native_app_glue/android_native_app_glue.c
- 3rdparty/native_app_glue/android_native_app_glue.h
- 3rdparty/stb/LICENSE
- LICENSE
- README.md
- docs/bgfx.rst
- docs/build.rst
- docs/examples.rst
- docs/internals.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/common/args.h
- makefile

</details>



`bgfx` is a cross-platform, graphics API-agnostic, "Bring Your Own Engine/Framework" style rendering library. It provides a unified C++ API to target multiple modern graphics backends including Direct3D, OpenGL, Vulkan, and Metal.

## Purpose and Scope

The library serves as a thin abstraction layer over hardware-specific rendering APIs. It does not include high-level scene graph or physics engine functionality. Instead, it focuses on delivering a consistent interface for resource management (buffers, textures, shaders) and draw call submission, enabling developers to write rendering code once and deploy it across diverse mobile, desktop, and console platforms.

This page offers a high-level introduction to bgfx, covering its purpose, features, and supported targets. For detailed guides on setup and language bindings, see [Getting Started](#1.1) and [Language Bindings](#1.2).

Sources: [README.md:40-73](), [docs/overview.rst:1-71]()

## Supported Backends and Platforms

bgfx supports a broad set of industry-standard rendering backends, platforms, and compilers:

| Category    | Supported Items                                                                                                           |
|-------------|---------------------------------------------------------------------------------------------------------------------------|
| **Backends**| Direct3D 11, Direct3D 12, Metal, Vulkan, OpenGL 4.3+, OpenGL ES 3.0+, WebGL 2.0, WebGPU (Dawn Native only), GNM (PS4)        |
| **Platforms** | Android (4.0+), iOS/iPadOS/tvOS (16.0+), Linux (X11 & Wayland), macOS (13.0+), PlayStation 4, RaspberryPi, UWP, Wasm/Emscripten, Windows (7+) |
| **Compilers**| Clang 11+, GCC 11+, Visual Studio 2022+, Apple Clang 12+                                                                  |

This broad platform and backend support allows bgfx to be used in embedded systems, consoles, desktops, and web environments seamlessly.

Sources: [README.md:43-73](), [docs/overview.rst:17-41]()

## High-Level Architecture

bgfx's architecture is built around a command-buffer model that separates the API frontend from backend execution. The API frontend is defined through the `bgfx` namespace, while internal commands and resource management are handled by the `bgfx::Context`. 

Rendering backends are implemented behind a common interface (`bgfx::RendererContextI`), allowing seamless switching between backends such as Direct3D 11/12, OpenGL, Vulkan, Metal, etc.

### Architecture Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Application Space"
        App["User Application"]
    end

    subgraph "bgfx Frontend (bgfx.h)"
        API["bgfx::init() / bgfx::submit()"]
        Encoder["bgfx::Encoder (Draw&Resource commands)"]
        HandleSys["Handle-based Resource System"]
    end

    subgraph "Internal Management"
        Context["bgfx::Context (Internal command buffer)"]
        RenderCtx["bgfx::RendererContextI (Abstract renderer interface)"]
    end

    subgraph "Renderer Backends"
        D3D11["RendererContextD3D11"]
        D3D12["RendererContextD3D12"]
        GL43["RendererContextGL"]
        VK["RendererContextVK"]
        MTL["RendererContextMtl"]
        AGC["RendererContextAgc (PS4 GNM)"]
    end

    App --> API
    API --> Encoder
    Encoder --> HandleSys
    HandleSys --> Context
    Context --> RenderCtx
    RenderCtx --> D3D11
    RenderCtx --> D3D12
    RenderCtx --> GL43
    RenderCtx --> VK
    RenderCtx --> MTL
    RenderCtx --> AGC
```

This layered design enables decoupling of application rendering logic from backend-specific implementations, aiding portability and maintainability.

Sources: [include/bgfx/bgfx.h:22-76](), [README.md:40-73]()

## Core Components Overview

### 1. Resource Management

bgfx uses a handle-based resource system to abstract GPU resources. Rather than exposing raw pointers or GPU resource objects, bgfx returns 16-bit handle IDs (defined via the `BGFX_HANDLE` macro) for resources such as vertex buffers, index buffers, shaders, and textures. This system aids thread safety and backend implementation hiding.

**Common Handles:**

| Resource Type        | Handle Type                      | Description                     |
|---------------------|---------------------------------|---------------------------------|
| Vertex Buffer       | `bgfx::VertexBufferHandle`       | Static vertex attribute data    |
| Index Buffer        | `bgfx::IndexBufferHandle`        | Index data for assembly         |
| Shader              | `bgfx::ShaderHandle`             | Compiled shader stage           |
| Program             | `bgfx::ProgramHandle`            | Linked vertex+fragment shader   |
| Uniform             | `bgfx::UniformHandle`            | Shader constant/uniform         |
| Frame Buffer        | `bgfx::FrameBufferHandle`        | Offscreen render target         |

Vertex formats are described using `bgfx::VertexLayout`, which maps C++ data fields to shader attribute semantics like `bgfx::Attrib::Position`, `bgfx::Attrib::Normal`, etc.

This handle and layout system provides a consistent API for resource creation, update, and usage across all supported backends.

Sources: [include/bgfx/bgfx.h:22-26](), [include/bgfx/bgfx.h:99-156]()

### 2. View System

bgfx organizes rendering into **Views**. Each view (referenced by a `bgfx::ViewId`) represents a rendering pass with its own viewport, clear states, transform matrices, and draw call submission order.

Typical uses:

- Shadow map passes
- Main scene rendering passes
- Post-processing passes

Views are configured via calls such as `bgfx::setViewRect()`, `bgfx::setViewClear()`, and `bgfx::setViewTransform()` to define their parameters.

```mermaid
graph LR
    subgraph "View 0 (Shadow Pass)"
        V0_Viewport["bgfx::setViewRect"]
        V0_Clear["bgfx::setViewClear"]
        V0_Xform["bgfx::setViewTransform"]
    end

    subgraph "View 1 (Main Pass)"
        V1_Viewport["bgfx::setViewRect"]
        V1_Clear["bgfx::setViewClear"]
        V1_Xform["bgfx::setViewTransform (optional)"]
    end

    V0_Viewport --> V1_Viewport
```

Sorting and grouping of draw calls by view are key mechanisms for efficient GPU state management and batching.

Sources: [scripts/bgfx.idl:12-22](), [bindings/bf/bgfx.bf:12-18]()

### 3. State Management

Draw call states in bgfx are defined using 64-bit state flags specifying blend modes, depth testing, write masks, culling, and other GPU pipeline states.

For example:

- Depth write/read masks (`BGFX_STATE_WRITE_Z`, `BGFX_STATE_DEPTH_TEST_LESS`)
- Blending configurations (`BGFX_STATE_BLEND_FUNC` variants)
- Rasterizer state like culling (`BGFX_STATE_CULL_CCW`)

The state flags are carefully packed into bitfields and defined in `defines.h` for use when submitting draw calls, controlling precisely how primitives are rendered.

Sources: [include/bgfx/defines.h:24-78]()

## Data Flow: API to GPU

The bgfx data flow follows a command-buffer approach that separates frame submission on the API thread from actual rendering on the render thread.

```mermaid
sequenceDiagram
    participant App as Application
    participant API as bgfx API Thread
    participant Render as bgfx Render Thread
    participant GPU as Graphics Driver/GPU

    App->>API: bgfx::setVertexBuffer / bgfx::setState / bgfx::submit
    Note over API: Commands recorded in internal CommandBuffer

    App->>API: bgfx::frame()
    API->>Render: Swap Command Buffers and Signal Render Thread
    Render->>GPU: Execute Draw Calls (RendererContextI::submit)
    GPU-->>Render: GPU Processing
    Render-->>API: Signal Frame Complete
```

- The API thread records draw calls and resource commands into a submit buffer.
- On `bgfx::frame()`, the command buffers are swapped and the render thread processes commands.
- The render thread sorts commands, submits them to the GPU, and flips buffers.
- This double-buffered, mostly asynchronous design maximizes CPU-GPU parallelism and responsiveness.

Sources: [docs/internals.rst:30-70](), [include/bgfx/bgfx.h:30-33]()

## Build System and Language Bindings

bgfx uses the `GENie` project generator tool to produce platform-specific project files (Visual Studio, Makefiles, Xcode, etc.) from meta-scripts. The provided `makefile` wraps GENie for easy build execution on all supported platforms.

Supported frontend languages and bindings include:

- C99/C++ native API (documented in API Reference)
- Beef
- C#
- D
- Zig
- C3
- Python
- Go
- Haskell
- Lua
- Nim
- Pascal
- Rust
- Swift

Bindings are generated from an IDL file (`bgfx.idl`) with Lua-based scripts (`scripts/bindings-*.lua`).

For details on building and setup, see [Getting Started](#1.1). For language binding generation and documentation, see [Language Bindings](#1.2).

Sources: [makefile:38-55](), [README.md:76-90](), [scripts/bgfx.idl:3-23]()

## Tooling

bgfx accompanies several essential asset processing tools used in its build system and for example creation:

| Tool        | Purpose                                    |
|-------------|--------------------------------------------|
| `shaderc`   | Cross-platform shader compiler supporting GLSL, HLSL, Metal, PSSL, SPIR-V  |
| `texturec`  | Texture processing and conversion          |
| `geometryc` | Mesh processing and optimization            |

These tools compile shaders, preprocess textures, and format geometry into optimized binary blobs suitable for fast runtime usage.

Sources: [README.md:14-18](), [.github/workflows/main.yml:49-51]()

---

For deeper exploration of any topic introduced here, please refer to the following child pages:

- [Getting Started](#1.1) — Setup, cloning, building, running examples, and minimal usage walkthrough.
- [Language Bindings](#1.2) — Details on API bindings in languages beyond C++ and their generation.

---

This page provides a concise but comprehensive introduction to bgfx’s design fabric, targets, and ecosystem, preparing users for more detailed subsystem documents.

Sources:  
[README.md:40-73](), [docs/overview.rst:1-71](), [include/bgfx/bgfx.h:22-76](), [makefile:38-55](), [docs/internals.rst:30-70]()

---

