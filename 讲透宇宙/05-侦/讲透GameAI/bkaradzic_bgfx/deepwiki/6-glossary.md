<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bindings/bf/bgfx.bf
- bindings/c3/bgfx.c3
- bindings/cs/bgfx.cs
- bindings/d/package.d
- bindings/zig/bgfx.zig
- examples/common/entry/entry.cpp
- examples/common/entry/entry.h
- examples/common/entry/entry_android.cpp
- examples/common/entry/entry_glfw.cpp
- examples/common/entry/entry_html5.cpp
- examples/common/entry/entry_ios.mm
- examples/common/entry/entry_osx.mm
- examples/common/entry/entry_p.h
- examples/common/entry/entry_sdl.cpp
- examples/common/entry/entry_windows.cpp
- examples/common/entry/entry_x11.cpp
- examples/common/example-glue.cpp
- include/bgfx/bgfx.h
- include/bgfx/c99/bgfx.h
- include/bgfx/defines.h
- scripts/bgfx.idl
- scripts/shaderc.lua
- src/bgfx.cpp
- src/bgfx_p.h
- src/config.h
- src/glcontext_html5.cpp
- src/glcontext_html5.h
- src/glimports.h
- src/renderer_d3d11.cpp
- src/renderer_d3d11.h
- src/renderer_d3d12.cpp
- src/renderer_d3d12.h
- src/renderer_gl.cpp
- src/renderer_gl.h
- src/renderer_vk.cpp
- src/renderer_vk.h
- tools/shaderc/shaderc.cpp
- tools/shaderc/shaderc.h
- tools/shaderc/shaderc_glsl.cpp
- tools/shaderc/shaderc_hlsl.cpp
- tools/shaderc/shaderc_metal.cpp
- tools/shaderc/shaderc_pssl.cpp
- tools/shaderc/shaderc_spirv.cpp

</details>



This glossary defines technical terms, domain-specific jargon, and internal abbreviations used throughout the bgfx codebase. It serves as a reference for onboarding engineers to understand how abstract graphics concepts map to specific code entities.

---

## Core Concepts

### View
A **View** is the fundamental unit used in bgfx to organize rendering operations. It represents a rendering pass or a logical grouping of draw calls and defines how these draw calls are processed.

- **Identifier**: Each view is identified by a `ViewId`, a typedef of `uint16_t`.
- **Functionality**: A view stores state such as viewport rectangle, clear flags, and projection matrix, controlling how the content of the view is rendered.
- **Implementation Details**: The view names are stored internally for debugging and profiling purposes in renderer-specific static arrays (e.g., `s_viewName` in `src/renderer_gl.cpp`, `src/renderer_d3d11.cpp`, `src/renderer_d3d12.cpp`, `src/renderer_vk.cpp`). Views can be named by copying strings into these arrays in the `setViewType` inline helper.
- **Data Flow**: When a draw call is submitted via `bgfx::submit`, it is recorded in a command buffer along with the associated `ViewId`. The render backend later uses the view information to process these commands in the correct order.
- **Key Code Entities**:
  - `ViewId` in API: [include/bgfx/bgfx.h:2145]()
  - `bgfx::setViewMode`: [src/bgfx.cpp:3286-3305]()
  - `bgfx::setViewClear`: [src/bgfx.cpp:3154-3171]()
  - View name management (OpenGL as example): `s_viewName` and `setViewType` in [src/renderer_gl.cpp:15-35]()

---

### Encoder
An **Encoder** is the thread-local interface for recording draw calls and compute dispatches. It allows command submission in a multi-threaded environment.

- **Purpose**: Encoders provide a way to gather rendering commands per thread without immediate execution.
- **Multi-threading**: Commands queued in multiple encoder instances are merged into the main command buffer during `bgfx::frame()`.
- **Usage**: An encoder can be obtained via `bgfx::begin()`, and used to submit calls, set state, and resources.
- **Key Code Entities**:
  - `Encoder` class/interface: [include/bgfx/bgfx.h:1773-2070]()
  - `bgfx::begin()`: [src/bgfx.cpp:2738-2748]()

---

### Handle
The **Handle-based resource system** abstracts GPU resources such as buffers, textures, and shaders behind light-weight identifiers rather than raw pointers.

- **Validation**: Robust validation macros like `BGFX_CHECK_HANDLE` ensure that only valid handles are used.
- **Handle Types**: Examples include `VertexBufferHandle`, `IndexBufferHandle`, `TextureHandle`, `ShaderHandle`, and `ProgramHandle`.
- **Implementation**: Handles are structs wrapping a 16-bit index that refers into internal handle allocator tables.
- **Key Code Entities**:
  - `BGFX_HANDLE` macro which defines handles: [include/bgfx/bgfx.h:22-24]()
  - Handle validation macros: [src/bgfx_p.h:29-46]()
  - Examples of handle typedefs: [include/bgfx/bgfx.h:2118-2135]()

---

## Technical Jargon & Abbreviations

| Term                   | Definition                                                                                  | Code Reference                             |
|------------------------|---------------------------------------------------------------------------------------------|--------------------------------------------|
| **IDL**                | Interface Definition Language used by bgfx to define API and generate multi-language bindings.| [include/bgfx/c99/bgfx.h:8-13]()          |
| **Caps**                | Structure describing features and capabilities of the underlying GPU and renderer backend.  | [include/bgfx/bgfx.h:2348-2438]()          |
| **Transient Buffer**    | Frame-lifetime buffers optimized for dynamic geometry updates, automatically recycled.      | [src/bgfx.cpp:2867-2895]()                  |
| **Uniform**             | Shader constant variables such as matrices, light parameters, and samplers.                 | [src/bgfx.cpp:3027-3046]()                  |
| **Vertex Layout**       | Describes vertex memory layout including attributes like position, normals, and texture coordinates.| [src/vertexlayout.h:11-37]()          |
| **MSAA**                | Multi-Sample Anti-Aliasing configuration constants and structures specific to each backend. | [src/renderer_d3d11.cpp:82-89]()           |

---

## System Architecture Diagrams

### From Natural Language to Code: Submission Pipeline

This diagram illustrates how high-level rendering concepts map into internal code during frame submission.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Draw Call Request"]
        B["Pass Configuration"]
        C["Resource Update"]
    end

    subgraph "Code Entity Space"
        A -->|"bgfx::submit()"| D["Encoder::submit()"]
        B -->|"bgfx::setViewRect()"| E["Context::setViewRect()"]
        C -->|"bgfx::updateTexture()"| F["Context::updateTexture()"]
        
        D --> G["CommandBuffer"]
        E --> H["View State"]
        
        G -->|"bgfx::frame()"| I["RenderFrame"]
        H --> I
        I -->|"RendererContextI::submit()"| J["RendererContextD3D11/GL/VK"]
    end
```

**Sources:** [src/bgfx.cpp:2738-2748](), [src/bgfx.cpp:3213-3228](), [src/bgfx.cpp:3714-3740]()

---

### Resource Mapping: API to Backend

This diagram shows how generic bgfx handles are resolved and mapped into backend-specific resources.

```mermaid
graph LR
    subgraph "API Space (bgfx.h)"
        H1["VertexBufferHandle"]
        H2["TextureHandle"]
        H3["ProgramHandle"]
    end

    subgraph "Internal Management (bgfx_p.h)"
        M1["Context::m_vertexBufferRef"]
        M2["Context::m_textureRef"]
    end

    subgraph "Backend Space (renderer_*.cpp)"
        B1["D3D11: ID3D11Buffer"]
        B2["GL: VertexArrayGL"]
        B3["VK: TextureVK"]
    end

    H1 --> M1
    H2 --> M2
    
    M1 --> B1
    M1 --> B2
    M2 --> B3
```

**Sources:** [src/bgfx_p.h:28-46](), [src/renderer_d3d11.cpp:53-66](), [src/renderer_gl.cpp:20-120]()

---

## Domain Concepts

### Shader Compilation (`shaderc`)

`shaderc` compiles bgfx shading language files into platform-specific GPU shaders.

- **Shader Languages Supported**:
  - ESSL (OpenGL ES Shading Language)
  - GLSL (desktop OpenGL)
  - HLSL (Direct3D)
  - MSL (Metal)
  - PSSL (PlayStation)
  - SPIR-V (Vulkan and others)
  - WGSL (WebGPU)
  - DXIL (DirectX Intermediate Language)
- **Profiles**: Represent shader versions targeting specific APIs or feature levels.
- **Pipeline**: Shader source code is parsed, preprocessed, cross-compiled, and finally embedded into headers for use by bgfx.
- **Key Code Entities**:
  - `ShadingLang` enum and shader language names: [tools/shaderc/shaderc.cpp:29-60]()
  - Shader magic numbers defining chunk types: [tools/shaderc/shaderc.cpp:18-20]()
  - Profile definitions mapping language and version: [tools/shaderc/shaderc.cpp:110-160]()

---

### Renderer Backends

bgfx supports multiple graphics API backends abstracted by a common `RendererContextI` interface. Each backend implements API-specific details while providing a unified interface to the library core.

- **Supported Renderer Backends**:
  - Direct3D 11: [src/renderer_d3d11.cpp]()
  - Direct3D 12: [src/renderer_d3d12.cpp]()
  - OpenGL and OpenGL ES: [src/renderer_gl.cpp]()
  - Vulkan: [src/renderer_vk.cpp]()
- **Topology and Primitives**: Each backend defines its own primitive type mappings, such as `PrimInfo` structures, mapping bgfx topologies to API-specific enums.
- **State Management**: Includes mappings for blending, depth/stencil, texture addressing, culling, and MSAA configurations.
- **Common Naming Conventions**: Views and other debug strings are managed uniformly with `setViewType` helper functions implemented per renderer.
- **Key Code Entities**:
  - `PrimInfo` structs mapping topologies: [src/renderer_gl.cpp:27-45](), [src/renderer_d3d11.cpp:33-50](), [src/renderer_d3d12.cpp:36-55](), [src/renderer_vk.cpp:32-49]()
  - View name arrays and setter functions (example OpenGL): [src/renderer_gl.cpp:17-31]()
  - State mappings like blend factors, sampler addressing, and stencil operations in each backend.

---

### Memory Management

To efficiently manage host-side memory, bgfx uses custom allocators.

- **TinyStlAllocator**: Used for STL containers internally; wraps `bx::alloc` and `bx::free` with the configured allocator.
- **Allocator Configuration**: Passed to initialization structures (`bgfx::Init`) optionally to override allocation strategies.
- **Thread Safety**: Mutexes and scoped locking macros (`BGFX_MUTEX_SCOPE`) ensure thread safety when multi-threading is enabled.
- **Key Code Entities**:
  - `TinyStlAllocator` struct: [src/bgfx.cpp:58-70]()
  - Allocator pointer in `bgfx::Init`: [include/bgfx/bgfx.h:2255]()
  - Mutex macros: [src/bgfx_p.h:48-52]()

---

## Example Terms from `include/bgfx/bgfx.h`

| Term                 | Description                                                                                     |
|----------------------|-------------------------------------------------------------------------------------------------|
| `BGFX_STATE_WRITE_R` | State bit enabling writing to the red color channel.                                            |
| `BGFX_STATE_DEPTH_TEST_LESS` | Enables depth testing where fragments closer to the camera pass.                        |
| `BGFX_STATE_BLEND_ONE`| Blend state representing the factor of one (full contribution).                                |
| `BGFX_ATTRIB_POSITION`| Vertex attribute for position data (`a_position` in shaders).                                  |
| `BGFX_TEXTURE_FORMAT_BC1` | Compressed texture format BC1 (DXT1).                                                       |

These constants form part of the internal state management and shader attribute conventions.

---

# Summary

This glossary anchors essential bgfx concepts, from how rendering work is stage-managed via views and encoders, to the handle system for resources, backend architecture, and shader compilation tooling. It links natural language terms to their relevant code sections to expedite deep dives into bgfx internals.

---
**Sources**:  
- Views, Encoders, Handles: [include/bgfx/bgfx.h:1773-2070](), [include/bgfx/bgfx.h:2145-2145](), [src/bgfx_p.h:29-46]()  
- Renderer Backends (D3D11, D3D12, GL, VK): [src/renderer_d3d11.cpp:1-100](), [src/renderer_d3d12.cpp:1-100](), [src/renderer_gl.cpp:1-120](), [src/renderer_vk.cpp:1-50]()  
- Shader Compilation: [tools/shaderc/shaderc.cpp:1-160]()  
- Memory Management: [src/bgfx.cpp:58-70](), [include/bgfx/bgfx.h:2255-2255]()  
- API Defines and Bitmasks: [include/bgfx/defines.h:20-126]()