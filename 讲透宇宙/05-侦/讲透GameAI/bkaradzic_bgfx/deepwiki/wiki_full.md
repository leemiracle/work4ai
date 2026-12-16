# Page: Overview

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

# Page: Getting Started

# Getting Started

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
- docs/build.rst
- docs/examples.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/00-helloworld/helloworld.cpp
- examples/01-cubes/cubes.cpp
- examples/02-metaballs/metaballs.cpp
- examples/03-raymarch/raymarch.cpp
- examples/04-mesh/mesh.cpp
- examples/05-instancing/instancing.cpp
- examples/06-bump/bump.cpp
- examples/08-update/update.cpp
- examples/common/args.h
- makefile

</details>



This page provides a detailed technical walkthrough on how to set up the **bgfx** rendering library, including cloning its dependencies, generating project files, running example applications, and a minimal initialization and frame loop explanation. This will help you quickly get a running environment and understand the basic data flow and usage of the bgfx API.

---

## 1. Setup and Cloning Dependencies

**bgfx** depends on two companion libraries that must be cloned alongside it:

- **bx**: A cross-platform C99/C++11 utility library providing low-level utilities such as memory management, threading, and math.
- **bimg**: An image loading and processing library, used for texture image handling in bgfx.

When cloning **bgfx** from GitHub, you should also clone these repositories next to it, so their relative paths can be resolved correctly during building and linking.

```
git clone https://github.com/bkaradzic/bgfx.git
git clone https://github.com/bkaradzic/bx.git
git clone https://github.com/bkaradzic/bimg.git
```

Typically, all three folders (`bgfx`, `bx`, and `bimg`) appear as sibling directories.

---

## 2. Generating Projects with GENie and Makefiles

**bgfx** uses **GENie**, a project generation tool, to produce platform-appropriate build files and IDE solutions. This tool depends on the `bx` directory because it is distributed with `bx/tools/bin`.

You can generate projects by running the following command from the `bgfx` directory:

```sh
make projgen
```

This will invoke GENie with multiple targets supported for your platform such as Visual Studio 2022 projects (`vs2022`), GNU Makefiles (`gmake`), and Xcode projects (`xcode9`). The generated projects and build intermediates will be under `.build/projects`.

The `makefile` supports various named targets and configurations to build for platforms like Windows, Linux, macOS, Android, and more. For example:

- `make vs2022` will generate and build Visual Studio 2022 projects.
- `make linux-gcc` will build the Linux GCC makefile.
- `make android-arm64` builds for Android ARM64.

All build targets also implicitly depend on the `bx` and `bimg` dependencies being checked out and their build binaries available.

---

## 3. Running Example Applications

The repository provides many example applications demonstrating various bgfx features and usage patterns.

The basic flow for running an example:

1. Make sure you have generated and compiled the build files.
2. Run the executable for the example from the output binary directory (`.build/.../bin/<example>`).

For instance, the minimal example is called `00-helloworld`:

- This example initializes bgfx, sets up debug text, clears the view, and enters the frame update loop.
- It shows how to start rendering and display debug information.

Other examples showcase more complex usage such as:

- `01-cubes`: Rendering cubes with different primitive types.
- `02-metaballs`, `03-raymarch`, `04-mesh`, `05-instancing`, `06-bump` illustrating vertex layouts, lighting, instancing, mesh loading, and more.

---

## 4. Minimal Initialization and Frame Loop Walkthrough

Below we describe the essential steps to initialize bgfx, set up a view, and run a render loop as demonstrated in the `00-helloworld` example (`examples/00-helloworld/helloworld.cpp` [11-134]() ).

### Initialization

- Create and configure a `bgfx::Init` structure:
  - Select rendering backend type and vendor ID (optional).
  - Set platform-specific native window handle and display type, retrieved via `entry::getNativeWindowHandle()` and `entry::getNativeDisplayHandle()`.
  - Specify width, height, and reset flags (e.g., vsync).
- Call `bgfx::init(init)` to initialize the renderer.
- Enable debug text mode using `bgfx::setDebug()`.

```cpp
bgfx::Init init;
init.type     = args.m_type;
init.vendorId = args.m_pciId;
init.swapChain.nwh     = entry::getNativeWindowHandle(entry::kDefaultWindowHandle);
init.swapChain.ndt     = entry::getNativeDisplayHandle();
init.platformData.type = entry::getNativeWindowHandleType();
init.swapChain.width  = m_width;
init.swapChain.height = m_height;
init.reset  = BGFX_RESET_VSYNC;

bgfx::init(init);
bgfx::setDebug(BGFX_DEBUG_TEXT);
```

### Setting Clear State

Set the clear state for a rendering view (`view 0` by default), specifying each frame clear flags, clear color, depth, and stencil values.

```cpp
bgfx::setViewClear(0
    , BGFX_CLEAR_COLOR|BGFX_CLEAR_DEPTH
    , 0x303030ff
    , 1.0f
    , 0
    );
```

### Render Loop

Each frame typically follows this pattern:

1. Poll and process OS/window events using `entry::processEvents(...)`.
2. Begin UI frame if using ImGui (`imguiBeginFrame`).
3. Submit debug or custom draw calls.
4. End UI frame (`imguiEndFrame`).
5. Set view viewport (`bgfx::setViewRect`) to define the area of the window to render.
6. Call `bgfx::touch(view)` to ensure the view gets cleared if no other draw calls are submitted.
7. Use `bgfx::frame()` to submit all commands for rendering and advance to the next frame.

```cpp
if (!entry::processEvents(m_width, m_height, m_debug, m_reset, &m_mouseState))
{
    imguiBeginFrame(...);
    // Submit draw calls here
    imguiEndFrame();

    bgfx::setViewRect(0, 0, 0, uint16_t(m_width), uint16_t(m_height) );
    bgfx::touch(0);

    bgfx::frame();
}
```

`bgfx::frame()` triggers the render thread to pick up the buffered commands in a thread-safe manner, abstracting the backend-specific rendering process.

### Shutdown

Cleanup involves:

- Destroying any created GPU resources (`bgfx::destroy` for vertex buffers, programs, textures, uniforms).
- Calling `bgfx::shutdown()` to gracefully terminate the renderer backend.

```cpp
// Destroy vertex/index buffers, programs, textures
bgfx::destroy(...);

// Shutdown bgfx
bgfx::shutdown();
```

---

## 5. Basic Data Flow and Key Classes/Functions

- **entry::AppI**: Application interface class implemented by examples. Defines virtual `init()`, `update()`, and `shutdown()`.
- **bgfx::Init**: Initialization state configuration.
- **bgfx::init()**: Initializes the bgfx rendering context with given parameters.
- **bgfx::setDebug()**: Enables debug visualization features.
- **bgfx::setViewClear()**: Configures view clearing on each frame.
- **bgfx::setViewRect()**: Defines the viewport rectangle.
- **bgfx::touch()**: Ensures a view is cleared if no draw calls are submitted.
- **bgfx::frame()**: Advances rendering commands to the GPU and the next frame.
- **bgfx::createVertexBuffer() / createIndexBuffer()**: Create GPU buffers for mesh data.
- **bgfx::createUniform()**: Create shader uniform handles.
- **bgfx::submit()**: Submit draw calls with programs (shaders).
- **entry::processEvents()**: Processes OS window events input for resizing, closing, etc.

These form the minimal loop of setting up, rendering, and presenting graphics.

---

## 6. Diagrams

### Diagram 1: Repository Setup and Build Process

```mermaid
flowchart TD
    BGFX["bgfx (root repository)"]
    BX["bx (dependency utility lib)"]
    BIMG["bimg (dependency image lib)"]
    MAKEFILE["makefile (bgfx)"]
    GENIE["GENie tool (genie.exe)"]
    BUILD["Build system (Make/Ninja/VS/Xcode)"]
    EXAMPLES["Example apps (e.g. 00-helloworld)"]

    BGFX --- BX
    BGFX --- BIMG
    BGFX --> MAKEFILE
    MAKEFILE --> GENIE
    GENIE --> BUILD
    BUILD --> EXAMPLES
```

### Diagram 2: Minimal Initialization and Frame Loop (Code Entities)

```mermaid
flowchart TD
    USER_INPUT["entry::processEvents()"]
    INIT_STRUCT["bgfx::Init"]
    BGFX_INIT["bgfx::init()"]
    SET_DEBUG["bgfx::setDebug()"]
    SET_VIEW_CLEAR["bgfx::setViewClear(view)"]
    SET_VIEW_RECT["bgfx::setViewRect(view)"]
    TOUCH["bgfx::touch(view)"]
    FRAME["bgfx::frame()"]
    DRAW_CALLS["bgfx::submit()/setState()/setVertexBuffer() etc."]
    IMGUI_BEGIN["imguiBeginFrame()"]
    IMGUI_END["imguiEndFrame()"]

    USER_INPUT -->|Poll events| FRAME
    INIT_STRUCT --> BGFX_INIT
    BGFX_INIT --> SET_DEBUG
    SET_DEBUG --> SET_VIEW_CLEAR
    SET_VIEW_CLEAR --> SET_VIEW_RECT
    SET_VIEW_RECT --> TOUCH
    TOUCH --> DRAW_CALLS
    DRAW_CALLS --> FRAME

    IMGUI_BEGIN --> DRAW_CALLS
    DRAW_CALLS --> IMGUI_END
```

---

## Summary

To get started with **bgfx**:

- Clone the `bgfx`, `bx`, and `bimg` repositories side-by-side.
- Use `make projgen` or run GENie directly to generate platform-specific build projects.
- Compile the library and examples.
- Run examples like `00-helloworld` to verify working setups.
- Follow the minimal init-frame-loop pattern demonstrated in examples giving you a foundation for further custom graphics development.

This modular architecture and build system allow bgfx to target multiple platforms and graphics APIs with a unified API and efficient rendering backend abstraction.

---

### Sources:
- README.md [1-67]()
- makefile [1-132]()
- examples/00-helloworld/helloworld.cpp [6-134]()
- examples/01-cubes/cubes.cpp [6-282]()
- docs/overview.rst [1-167]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bindings/bf/bgfx.bf
- bindings/c3/bgfx.c3
- bindings/cs/bgfx.cs
- bindings/d/package.d
- bindings/py/bgfx.py
- bindings/py/bgfx.pyi
- bindings/zig/bgfx.zig
- include/bgfx/bgfx.h
- include/bgfx/c99/bgfx.h
- include/bgfx/defines.h
- scripts/bgfx-codegen.lua
- scripts/bgfx.idl
- scripts/bindings-bf.lua
- scripts/bindings-cs.lua
- scripts/bindings-d.lua
- scripts/bindings-py.lua
- scripts/bindings-zig.lua
- scripts/codegen.lua
- scripts/doxygen.lua
- scripts/idl.lua
- scripts/temp.bgfx.hpp

</details>



This page documents the non-C++ language bindings available in the bgfx library, including C#, D, Zig, C3, Beef, and Python. It explains how these bindings are generated from the bgfx Interface Definition Language (IDL) file `bgfx.idl` using scripts located under the `scripts/` directory (`scripts/bindings-*.lua`). The focus is on the implementation, data flow, and key mechanisms involved in the generation process, along with the organization of the resulting binding files for the supported languages.


## 1. Overview of Language Bindings in bgfx

Bgfx is a cross-platform rendering library written primarily in C++. To enable usage from multiple programming languages, bgfx exposes bindings that wrap the core API and constants into language-appropriate forms.

- The **ID-driven generation system** lies at the core of this binding infrastructure.
- The **IDL file** (`scripts/bgfx.idl`) defines the API, types, flags, enums, and function signatures in a language-agnostic manner.
- The **binding scripts** (`scripts/bindings-*.lua`) parse this IDL and generate language-specific code.
- The supported generated bindings include:
  - **C#:** Managed bindings suited for .NET platforms.
  - **D:** Bindings for the D programming language.
  - **Zig:** Bindings for the Zig language.
  - **C3:** Bindings for the C3 language.
  - **Beef:** Bindings for the Beef language.
  - **Python:** Python bindings with type hints.
  
This approach affords consistent API exposure across languages while reducing manual maintenance and enabling updates via a single source of truth (`bgfx.idl`).

Sources:  
[scripts/bgfx.idl:1-176](),  
[bindings/cs/bgfx.cs:1-267](),  
[bindings/bf/bgfx.bf:1-268](),  
[bindings/d/package.d:1-171](),  
[bindings/zig/bgfx.zig:1-60](),  
[bindings/c3/bgfx.c3:1-252](),  
[scripts/bindings-cs.lua:1-273](),  
[scripts/bindings-d.lua:1-189]()


---

## 2. The IDL: `bgfx.idl`

The bgfx IDL file (`scripts/bgfx.idl`) defines interface primitives used to generate bindings. It includes:

- **Version number:** e.g., `version(159)` is specified at the top.
- **Type typedefs:** Basic types like `bool`, `char`, `float`, `int8_t`, `uint16_t`, etc.
- **Function pointer typedefs:** e.g., `funcptr.ReleaseFn` defines a callback signature.
- **Flags:** Bitflag types representing e.g. `StateWrite`, `StateDepthTest` with detailed bit definitions.
- **Enums and constants:** Such as `StateBlend`, `StateCull`.
- **Function signatures** (not fully shown here, but part of the IDL) describing the public API.

The IDL has a Lua-like syntax and is designed to be machine-read and parsed by the code generation scripts.

For example, `flag.StateWrite` defines a 64-bit flags type enumerating color/depth write options with comments:

```lua
flag.StateWrite { bits = 64, base = 1, section = "State Flags", label = "Write" }
    .R                        --- Enable R write.
    .G                        --- Enable G write.
    .B                        --- Enable B write.
    .A                        --- Enable alpha write.
    .Z (39)                   --- Enable depth write.
    .Rgb  { "R",   "G", "B" } --- Enable RGB write.
    .Mask { "Rgb", "A", "Z" } --- Write all channels mask.
```

This allows the scripts to generate corresponding enumeration constants usable in multiple languages with consistent naming and values.

Sources:  
[scripts/bgfx.idl:1-176]()


---

## 3. Binding Generation Framework

### 3.1. Workflow

1. The binding scripts load and parse the `bgfx.idl` file using the internal IDL parsing utility provided by `scripts/codegen.lua` and `scripts/idl.lua`.
2. Using Lua coroutines and templating, each script emits binding-specific code structures such as enums, flags, structs, and function declarations.
3. The scripts define language-specific type mappings, naming conventions, and pragmas to ensure idiomatic code in the target language.
4. The generated source files are output to appropriate directories, e.g., `bindings/cs/bgfx.cs` for C#, `bindings/d/package.d` for D, etc.
5. The bindings provide access both to constants (flags/enums) and to the native `bgfx` API functions.

### 3.2. Core Script: `codegen.lua`

- Contains utility functions to support code generation such as:
  - Naming conversions (`camelcase_to_underscorecase`, `underscorecase_to_camelcase`).
  - Parsing and type conversion helpers.
  - Handling argument and return type conversions.
  
- Manages cross-cutting transformations needed for all bindings.

### 3.3. Binding Scripts: `bindings-*.lua`

- Separate scripts per target language, e.g.:
  - `bindings-cs.lua` for C#
  - `bindings-d.lua` for D
  - `bindings-zig.lua` for Zig
  - `bindings-c3.lua` for C3
  - `bindings-bf.lua` for Beef (not fully shown but implied)
  - `bindings-py.lua` for Python.

- Each script:
  - Loads the parsed IDL data (`local idl = codegen.idl "bgfx.idl"`)
  - Defines conversion functions from IDL types to binding language types.
  - Defines templates with embedded code for types and functions.
  - Uses coroutines/iterators to emit all enums, flags, structs and functions.
  - Applies language-specific modifications (e.g., `.NET` attributes for marshalling in C#).

---

## 4. Language Binding Details

### 4.1. C# Binding (`bindings/cs/bgfx.cs`)

- Generated as a single C# partial static class inside the namespace `Bgfx`.
- Bitflags are represented as C# enums with `[Flags]` attribute.
- Types are converted with explicit mappings:
  - `uint64_t` → `ulong`
  - `int32_t` → `int`
  - Strings are marked with `[MarshalAs(UnmanagedType.LPStr)]`
  - Pointers and callbacks as `IntPtr`
- Contains detailed summaries from IDL comments for each flag value.
- Provides constants such as `StateFlags.WriteR = 0x0000000000000001`.
- Functions are wrapped using `DllImport` in partial classes (see `bindings-cs.lua` template line 30-57).
  
Example excerpt from generated `bgfx.cs` enum:

```csharp
[Flags]
public enum StateFlags : ulong
{
    WriteR = 0x0000000000000001,
    WriteG = 0x0000000000000002,
    WriteB = 0x0000000000000004,
    WriteA = 0x0000000000000008,
    WriteZ = 0x0000004000000000,
    ...
}
```

Sources:  
[bindings/cs/bgfx.cs:1-267]()  
[scripts/bindings-cs.lua:1-273]()


### 4.2. D Binding (`bindings/d/package.d`)

- Outputs a D module (`module bgfx;`).
- Uses D types (`ushort`, `ulong`, etc.) mapped from IDL types.
- Defines enums with the `enum` keyword and `alias` for type synonyms.
- Includes utility functions that wrap memory allocation, blending, and conversions.
- Employs `bindbc` conventions for bindings in D.
- Uses constants for flags similarly to C# but in D style.

Example excerpt:

```d
alias ViewID = ushort;

enum StateWrite: ulong {
    r = 0x0000_0000_0000_0001,
    g = 0x0000_0000_0000_0002,
    b = 0x0000_0000_0000_0004,
    a = 0x0000_0000_0000_0008,
    ...
}
```

Sources:  
[bindings/d/package.d:1-171](),  
[scripts/bindings-d.lua:1-189]()


### 4.3. Zig Binding (`bindings/zig/bgfx.zig`)

- Defines constants and aliases in Zig syntax.
- Simple constants with their numeric values corresponding exactly to the IDL flags.
- Uses `pub const` for exported constants.
- The code is generated with comments explaining each constant.

Excerpt:

```zig
pub const ViewId = u16;

pub const StateFlags_WriteR: StateFlags = 0x0000000000000001;
pub const StateFlags_WriteG: StateFlags = 0x0000000000000002;
// ...
```

Sources:  
[bindings/zig/bgfx.zig:1-60]()


### 4.4. C3 Binding (`bindings/c3/bgfx.c3`)

- Generates inline constant definitions using the C3 language `constdef` construct.
- The bitflags and constants are uppercased without underscores to match C3 conventions.
- Comments above each define explain their meaning.
- The binding is a single module exposing constants and types.

Excerpt:

```c3
constdef StateFlags : inline ulong {
    // Enable R write.
    WRITER = 0x0000000000000001,

    // Enable G write.
    WRITEG = 0x0000000000000002,
    // ...
};
```

Sources:  
[bindings/c3/bgfx.c3:1-252]()


### 4.5. Beef Binding (`bindings/bf/bgfx.bf`)

- Generated as a static class with a set of enums and typedefs.
- Follows Beef language enum syntax with base types.
- Flag constants are named similarly to C# but adapted to Beef syntax.
- Provides similar usage semantics and values for flags and other constants.

Excerpt:

```bf
public static class bgfx {
  public enum StateFlags : uint64 {
    WriteR = 0x0000000000000001,
    WriteG = 0x0000000000000002,
    WriteB = 0x0000000000000004,
    // ...
  }
}
```

Sources:  
[bindings/bf/bgfx.bf:1-268]()


### 4.6. Python Binding (`bindings/py/bgfx.py`, `bindings/py/bgfx.pyi`)

- The Python binding provides a Python module exposing bgfx constants and types.
- Supports type hints via the `.pyi` stub file.
- Constants defined with Python's `int` type and docstrings.
- Python binding generation script (`scripts/bindings-py.lua`, not fully shown) likely adapts C style to Python syntax.

Sources:  
[bindings/py/bgfx.py](),  
[bindings/py/bgfx.pyi]()


---

## 5. Data Flow and Implementation Details

### 5.1. Parsing and Loading IDL

- `codegen.idl` loads the `bgfx.idl` file and parses its structure, loading:
  - Typedefs
  - Flags with metadata (bit sizes, shifts, names, descriptions)
  - Enums
  - Function declarations

This produces an AST-like Lua table used downstream by each binding generator.

### 5.2. Type Conversion and Name Mapping

- Each binding script defines helper functions to map IDL types to target language types.
- Examples in `bindings-cs.lua`:
  - `uint64_t` to `ulong`
  - `const char*` to `[MarshalAs(UnmanagedType.LPStr)] string`
  - Handles IDL-driven pointers, arrays, references, and special types like `va_list`.
  
- Names are converted using `camelcase_to_underscorecase` or language-specific conventions for style and identifier compatibility.

### 5.3. Flag Generation

- Flag blocks in the IDL are expanded into language-specific enums with appropriate attributes.
- Flags preserve comments as documentation comments for intellisense.
- Special handling generates shift and mask fields as per the flag definition.
  
### 5.4. Function Bindings

- Although not exhaustively detailed here, functions declared in IDL are similarly parsed and converted into:

  - Method declarations in C#/D with P/Invoke or external function declarations.
  - Wrapper functions for memory management utilities (e.g., `alloc` and `copy` in D binding).
  - Conversion and marshalling code where necessary.

### 5.5. Code Generation Templates and Coroutine Use

- Scripts use Lua coroutines to generate code sections piecewise, gathering and composing the output cleanly.
- Templates embed placeholders (`$types`, `$funcs`, etc.) replaced by generated code.
- This modularity makes extending support to new languages or adding features straightforward.

---

## 6. Summary Diagram: From Natural Language to Code Entities in C# Binding

```mermaid
flowchart TD
    NL[("Natural Language Concepts")]
    IDL["bgfx.idl: API Types & Flags"]
    PARSE["Parse IDL with codegen.idl"]
    CS_SCRIPT["scripts/bindings-cs.lua"]
    CS_CODE["bindings/cs/bgfx.cs: Generated C# Code"]
    NL -->|Defines types/options| IDL
    IDL -->|Parsed to AST| PARSE
    PARSE -->|Transforms/types/names| CS_SCRIPT
    CS_SCRIPT -->|Generates| CS_CODE
    
    subgraph CSharpEntities
        CS_FLAGS["Enum StateFlags (ulong)"]
        CS_FUNCS["P/Invoke functions"]
        CS_DOCS["XML doc comments"]
    end
    
    CS_CODE --> CS_FLAGS
    CS_CODE --> CS_FUNCS
    CS_CODE --> CS_DOCS
```

This diagram illustrates how the natural language-like descriptions in the IDL (comments and flag names) are parsed and converted through scripts into a C# source file with detailed enums, functions, and documentation.

Sources:  
[scripts/bgfx.idl:1-176](),  
[scripts/bindings-cs.lua:1-273](),  
[bindings/cs/bgfx.cs:1-267]()


---

## 7. Summary Diagram: Cross-language Binding Generation Pipeline

```mermaid
flowchart TD

    IDL["scripts/bgfx.idl\n(IDL Interface)"]
    CODEGEN["scripts/codegen.lua\n(Core Parsing/Utils)"]
    
    BINDINGS_CS["scripts/bindings-cs.lua\n(C# Generator)"]
    BINDINGS_D["scripts/bindings-d.lua\n(D Generator)"]
    BINDINGS_ZIG["scripts/bindings-zig.lua\n(Zig Generator)"]
    BINDINGS_C3["scripts/bindings-c3.lua\n(C3 Generator)"]
    BINDINGS_BF["scripts/bindings-bf.lua\n(Beef Generator)"]
    BINDINGS_PY["scripts/bindings-py.lua\n(Python Generator)"]
    
    GEN_CS["bindings/cs/bgfx.cs"]
    GEN_D["bindings/d/package.d"]
    GEN_ZIG["bindings/zig/bgfx.zig"]
    GEN_C3["bindings/c3/bgfx.c3"]
    GEN_BF["bindings/bf/bgfx.bf"]
    GEN_PY["bindings/py/bgfx.py"]

    IDL --> CODEGEN
    
    CODEGEN --> BINDINGS_CS --> GEN_CS
    CODEGEN --> BINDINGS_D  --> GEN_D
    CODEGEN --> BINDINGS_ZIG --> GEN_ZIG
    CODEGEN --> BINDINGS_C3 --> GEN_C3
    CODEGEN --> BINDINGS_BF --> GEN_BF
    CODEGEN --> BINDINGS_PY --> GEN_PY
```

This high-level pipeline graphically shows the IDL-driven approach producing multiple language bindings via separate generator scripts built on a common parsing and utility framework.

Sources:  
[scripts/bgfx.idl:1-176](),  
[scripts/codegen.lua:1-60](),  
[scripts/bindings-cs.lua:1-273](),  
[scripts/bindings-d.lua:1-189](),  
[bindings/cs/bgfx.cs:1-267](),  
[bindings/d/package.d:1-171]()  


---

# References in the Codebase

| Language Binding | Generated Binding Location         | Generator Script                 |
|------------------|----------------------------------|--------------------------------|
| C++/C99          | `include/bgfx/bgfx.h`, `include/bgfx/c99/bgfx.h` | N/A (direct C++ API, auto-generated from IDL)   |
| C#               | `bindings/cs/bgfx.cs`             | `scripts/bindings-cs.lua`       |
| D                | `bindings/d/package.d`            | `scripts/bindings-d.lua`        |
| Zig              | `bindings/zig/bgfx.zig`           | `scripts/bindings-zig.lua`      |
| C3               | `bindings/c3/bgfx.c3`             | N/A (assumed `bindings-c3.lua`) |
| Beef             | `bindings/bf/bgfx.bf`             | N/A (assumed `bindings-bf.lua`) |
| Python           | `bindings/py/bgfx.py`, `bindings/py/bgfx.pyi` | `scripts/bindings-py.lua`       |

---

# Conclusion

Bgfx uses a powerful and maintainable IDL-driven approach to generate robust bindings for a wide variety of programming languages. The `scripts/bgfx.idl` file is the authoritative source describing flags, enums, types, and function signatures. Per-language generation scripts parse and convert these definitions into idiomatic binding code with documentation, allowing bgfx to be used seamlessly across diverse ecosystems.

This system significantly reduces duplication and human error, accelerates updates, and standardizes API exposure across languages.

---

# Appendix: Helpful Links

- [bgfx IDL Syntax and Design](https://gist.github.com/bkaradzic/05a1c86a6dd57bf86e2d828878e88dc2#bgfx-is-switching-to-idl-to-generate-api)
- bindings-cs.lua Template
- bindings-d.lua Template
- bindings-cs/bgfx.cs Generated Binding
- bgfx.idl File

---

Sources:  
All source file references as listed in each section above.

---

# Page: Core Architecture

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

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bindings/bf/bgfx.bf
- bindings/c3/bgfx.c3
- bindings/cs/bgfx.cs
- bindings/d/package.d
- bindings/zig/bgfx.zig
- examples/25-c99/helloworld.c
- include/bgfx/bgfx.h
- include/bgfx/c99/bgfx.h
- include/bgfx/defines.h
- scripts/bgfx-codegen.lua
- scripts/bgfx.idl
- scripts/bindings-bf.lua
- scripts/bindings-cs.lua
- scripts/bindings-zig.lua
- scripts/codegen.lua
- scripts/doxygen.lua
- scripts/idl.lua
- scripts/temp.bgfx.hpp
- src/bgfx.idl.inl

</details>



This document provides a comprehensive reference for the **bgfx** public API, which serves as a platform-agnostic interface for a variety of rendering backends. The API covers initialization, resource creation, rendering commands, the Encoder interface for multi-threaded command submission, and the IDL-driven binding generation system across multiple programming languages: C++, C99, C#, D, Zig, Beef, and C3.

---

## API Design Principles

The bgfx API is designed around a **command-buffered, handle-based**, and **multi-threaded** rendering architecture that abstracts platform-specific graphics APIs while allowing high-performance rendering workflows.

### Command-Based Interaction Model

Rather than submitting draw calls directly to the GPU, all API calls enqueue rendering commands that the selected backend executes asynchronously. This decouples the application thread from GPU rendering threads and enables parallel submission of rendering commands from multiple threads using the **Encoder** interface.

#### Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    subgraph "Application Code"
        AppThread["Application Thread"]
    end

    subgraph "bgfx API Layer"
        bgfx_frame["bgfx::frame()"]
        bgfx_Encoder["bgfx::Encoder"]
        bgfx_VertexLayout["bgfx::VertexLayout"]
    end

    subgraph "Renderer Backend"
        RendererContextI["RendererContextI (Internal Interface)"]
        NativeAPI["Native Graphics API (D3D/Vulkan/Metal)"]
    end

    AppThread -->|"Submit Draw Calls"| bgfx_Encoder
    AppThread -->|"Sync/Advance"| bgfx_frame
    bgfx_Encoder -->|"Process Commands"| RendererContextI
    bgfx_frame -->|"Flip/Swap"| RendererContextI
    RendererContextI -->|"Execute"| NativeAPI
```

### Architectural Highlights

- **Handle-based API**: All GPU resource objects (textures, shaders, buffers, etc.) are referenced by opaque 16-bit handles, ensuring lightweight referencing and abstraction ([include/bgfx/bgfx.h:22-26]()).
- **Command-buffered execution**: Rendering commands are queued and later executed in batch during `bgfx::frame()` calls ([include/bgfx/bgfx.h:2678-2684]()).
- **Multi-threaded encoding**: The `bgfx::Encoder` interface permits parallel command submission by multiple application threads without contention ([include/bgfx/bgfx.h:2092-2097]()).
- **Backend abstraction**: Unified API surface abstracts across multiple rendering backends like Direct3D 11/12, Vulkan, Metal, OpenGL, WebGL, and WebGPU ([include/bgfx/bgfx.h:57-76]()).

---

## Data Types and Handles

### Handle Types

bgfx defines its resource handles as structs holding a 16-bit index to an internal resource table. This pattern enforces type safety and easy validity checking.

```cpp
#define BGFX_HANDLE(_name) \
    struct _name { uint16_t idx; }; \
    inline bool isValid(_name _handle) { return bgfx::kInvalidHandle != _handle.idx; }

BGFX_HANDLE(bgfx_texture_handle_t);
BGFX_HANDLE(bgfx_shader_handle_t);
BGFX_HANDLE(bgfx_program_handle_t);
BGFX_HANDLE(bgfx_frame_buffer_handle_t);
```

The validity of handles can be checked via the inline function `isValid()`.

```mermaid
classDiagram
    class Handle {
        <<struct>>
        +uint16_t idx
    }
    
    class bgfx_texture_handle_t {
        +uint16_t idx
    }
    
    class bgfx_shader_handle_t {
        +uint16_t idx
    }
    
    class bgfx_program_handle_t {
        +uint16_t idx
    }
    
    class bgfx_frame_buffer_handle_t {
        +uint16_t idx
    }
    
    Handle <|-- bgfx_texture_handle_t
    Handle <|-- bgfx_shader_handle_t
    Handle <|-- bgfx_program_handle_t
    Handle <|-- bgfx_frame_buffer_handle_t
```

These handles provide strong encapsulation for resource referencing in the API.

Sources: [include/bgfx/bgfx.h:22-26](), [include/bgfx/c99/bgfx.h:467-474]()

---

### Enumeration Types

bgfx defines a rich set of enums to specify configurations for rendering states, resource types, attributes, and backend selection. These enums are duplicated with equivalent C99 names using the IDL system for language bindings.

| C++ Enum                      | C99 Equivalent           | Description                                         |
|-------------------------------|---------------------------|-----------------------------------------------------|
| `Fatal::Enum`                  | `bgfx_fatal_t`            | Fatal error types such as DebugCheck or DeviceLost |
| `RendererType::Enum`           | `bgfx_renderer_type_t`    | Renderer backends: Vulkan, Direct3D12, Metal, etc. |
| `Attrib::Enum`                 | `bgfx_attrib_t`           | Vertex attributes like Position, Normal, TexCoord  |
| `AttribType::Enum`             | `bgfx_attrib_type_t`      | Data types of vertex attributes (Float, Int8, etc.)|
| `TextureFormat::Enum`          | `bgfx_texture_format_t`   | Supported texture pixel formats                      |
| `Access::Enum`                 | `bgfx_access_t`           | Memory access modes (Read, Write, ReadWrite)        |

```cpp
struct Fatal
{
    enum Enum
    {
        DebugCheck,
        InvalidShader,
        UnableToInitialize,
        UnableToCreateTexture,
        DeviceLost,

        Count
    };
};

struct RendererType
{
    enum Enum
    {
        Noop,
        Agc,
        Direct3D11,
        Direct3D12,
        Gnm,
        Metal,
        Nvn,
        OpenGLES,
        OpenGL,
        Vulkan,
        WebGPU,

        Count
    };
};
```

Sources: [include/bgfx/bgfx.h:41-214](), [include/bgfx/c99/bgfx.h:65-178]()

---

### State Flags

Rendering state is controlled by 64-bit bitflags defined in `defines.h`. These flags configure blend modes, depth tests, color write mask, culling, primitive types, and more.

| Category       | Flag Example                | Description                               |
|----------------|-----------------------------|-------------------------------------------|
| Color Write    | `BGFX_STATE_WRITE_RGB`      | Enable color channel writes (R,G,B)        |
| Depth Test     | `BGFX_STATE_DEPTH_TEST_LESS`| Depth comparison function                    |
| Blending       | `BGFX_STATE_BLEND_SRC_ALPHA`| Blend source/destination factors           |
| Culling        | `BGFX_STATE_CULL_CW`        | Triangle face culling (clockwise)          |
| Primitive Type | `BGFX_STATE_PT_TRISTRIP`    | Draw primitive topology                     |

```cpp
#define BGFX_STATE_WRITE_R  UINT64_C(0x0000000000000001)
#define BGFX_STATE_DEPTH_TEST_LESS  UINT64_C(0x0000000000000010)
#define BGFX_STATE_BLEND_SRC_ALPHA  UINT64_C(0x0000000000005000)
#define BGFX_STATE_CULL_CW  UINT64_C(0x0000001000000000)
#define BGFX_STATE_PT_TRISTRIP  UINT64_C(0x0001000000000000)
```

These flags are combined via bitwise OR and passed to `bgfx::setState()` to configure the rendering pipeline before draw submission.

Sources: [include/bgfx/defines.h:24-115]()

---

## Resource Management

### Vertex Layouts

`bgfx::VertexLayout` defines the structure and format of vertex attributes in memory, describing data interleaving, types, and order.

Example usage in C++:

```cpp
ms_layout
    .begin()
    .add(bgfx::Attrib::Position, 3, bgfx::AttribType::Float)
    .add(bgfx::Attrib::Color0,   4, bgfx::AttribType::Uint8, true)
    .end();
```

This builder pattern defines a vertex with position (3 floats) and color (4 unsigned bytes normalized). The layout is used during buffer creation and rendering pipeline setup.

Sources: [include/bgfx/bgfx.h:1177-1240](), [examples/07-callback/callback.cpp:32-36]()

---

### Callback Interface

The `bgfx::CallbackI` interface allows applications to hook into internal bgfx events such as:

- **Fatal errors**: via `fatal()` callback, allowing recovery or custom handling ([examples/07-callback/callback.cpp:135-144]()).
- **Cache management**: via `cacheRead()` and `cacheWrite()`, enabling persistent storage of compiled shaders for faster load times ([examples/07-callback/callback.cpp:184-220]()).
- **Screen capture**: via `screenShot()` callback to receive raw frame buffer pixel data for saving screenshots ([examples/07-callback/callback.cpp:222-233]()).

This interface is crucial for extending bgfx with custom logging, debugging, and caching features.

Sources: [include/bgfx/bgfx.h:33](), [examples/07-callback/callback.cpp:129-261]()

---

## The Encoder Interface

To enable multi-threaded command submission, bgfx offers the `bgfx::Encoder` interface. Each application thread can create its own Encoder to record and enqueue rendering commands independently.

Example usage pattern:

```cpp
bgfx::Encoder* encoder = bgfx::begin();
encoder->setMarker("MyMarker");
encoder->setVertexBuffer(0, vbh);
encoder->submit(viewId, program);
bgfx::end(encoder);
```

After command submission, `bgfx::frame()` processes and flushes all commands from all active encoders to the rendering backend asynchronously.

Sources: [include/bgfx/bgfx.h:2092-2097]()

---

## Multi-Language Bindings and IDL

bgfx uses a custom **Interface Definition Language (IDL)** for API specification. This approach guarantees consistent bindings across languages (C++, C99, C#, D, Zig, Beef, C3) by generating headers and wrappers automatically.

### IDL Data Flow

```mermaid
flowchart LR
    IDL["scripts/bgfx.idl"] --> Codegen["scripts/codegen.lua"]
    Codegen --> C99["include/bgfx/c99/bgfx.h"]
    Codegen --> CS["bindings/cs/bgfx.cs"]
    Codegen --> Zig["bindings/zig/bgfx.zig"]
    Codegen --> D["bindings/d/package.d"]
    Codegen --> BF["bindings/bf/bgfx.bf"]
    Codegen --> C3["bindings/c3/bgfx.c3"]
```

The single source of truth `bgfx.idl` contains the API definitions, enumerations, flags, structs, and function signatures ([scripts/bgfx.idl:1-100]()). The `codegen.lua` script reads this IDL and emits language-specific bindings to maintain API consistency ([scripts/codegen.lua:1-224]()).

---

### Binding Implementations per Language

| Language | Resource Handle Example          | State Flag Example                         |
|----------|---------------------------------|-------------------------------------------|
| **C99** | `bgfx_texture_handle_t` [include/bgfx/c99/bgfx.h:467]() | `BGFX_STATE_WRITE_R` [include/bgfx/c99/bgfx.h:182]() |
| **C#**  | `TextureHandle` [bindings/cs/bgfx.cs:513]()              | `StateFlags.WriteR` [bindings/cs/bgfx.cs:25]()        |
| **Zig** | `TextureHandle` [bindings/zig/bgfx.zig:510]()            | `StateFlags_WriteR` [bindings/zig/bgfx.zig:16]()      |
| **D**   | `TextureHandle` [bindings/d/package.d:486]()             | `StateWrite.r` [bindings/d/package.d:25]()            |
| **Beef**| `TextureHandle` [bindings/bf/bgfx.bf:512]()              | `StateFlags.WriteR` [bindings/bf/bgfx.bf:26]()        |
| **C3**  | `TextureHandle` [bindings/c3/bgfx.c3:513]()              | `StateFlags.WRITE_R` [bindings/c3/bgfx.c3:16]()       |

This multi-language support allows bgfx to be embedded into many projects and languages, utilizing the same API semantics.

Sources: [include/bgfx/c99/bgfx.h:182-467](), [bindings/cs/bgfx.cs:25-513](), [bindings/zig/bgfx.zig:16-510](), [bindings/d/package.d:25-486](), [bindings/bf/bgfx.bf:26-512]()

---

# Summary Diagram: API Concepts to Code Entities

```mermaid
graph LR
    subgraph "Natural Language Space"
        API["bgfx API"]
        CmdBuf["Command Buffer"]
        Encoder["Multi-threaded Encoder"]
        HandleSys["Handle-based Resources"]
        Bindings["Multi-language Bindings"]
    end

    subgraph "Code Entity Space"
        bgfx_ns["namespace bgfx"]
        FrameFn["bgfx::frame()"]
        EncoderCls["bgfx::Encoder"]
        HandleMacro["BGFX_HANDLE macro"]
        IDLFile["scripts/bgfx.idl"]
        LuaCodegen["scripts/codegen.lua"]
        C99Header["include/bgfx/c99/bgfx.h"]
        CSBinding["bindings/cs/bgfx.cs"]
        ZigBinding["bindings/zig/bgfx.zig"]
        DBinding["bindings/d/package.d"]

    end

    API --> bgfx_ns
    CmdBuf --> FrameFn
    Encoder --> EncoderCls
    HandleSys --> HandleMacro
    Bindings --> IDLFile
    IDLFile --> LuaCodegen
    LuaCodegen --> C99Header
    LuaCodegen --> CSBinding
    LuaCodegen --> ZigBinding
    LuaCodegen --> DBinding
```

---

# References

- `include/bgfx/bgfx.h` — primary C++ API declarations including handles, enums, Encoder, and frame management.
- `include/bgfx/c99/bgfx.h` — C99 API bindings generated from the IDL.
- `include/bgfx/defines.h` — State flags and pipeline configuration constants.
- `scripts/bgfx.idl` — The IDL source defining all API types and symbols.
- `scripts/codegen.lua` — Lua code generation engine for producing language bindings.
- Language bindings source files for C#, D, Zig, Beef, and C3.

---

# Notes for Developers

- The C++ API is preferred for direct engine integration, while C99 is suitable for C environments.
- The Encoder interface enables thread-safe rendering command submission.
- The IDL system ensures modifications in API definitions propagate consistently to all language bindings.
- State flags require careful bitwise combination to correctly configure pipeline states.
- Callbacks provide hooks for error handling, shader cache, and debugging integrations.

Sources summary:  
[include/bgfx/bgfx.h:22-76, 2092-2097, 1177-1240](), [include/bgfx/c99/bgfx.h:65-163, 467-474](), [include/bgfx/defines.h:24-115](), [scripts/bgfx.idl:1-100](), [scripts/codegen.lua:1-224](), [bindings/cs/bgfx.cs:25-513](), [bindings/d/package.d:25-486](), [bindings/zig/bgfx.zig:16-510](), [bindings/bf/bgfx.bf:26-512](), [bindings/c3/bgfx.c3:16-170]()

---

# Page: Rendering Backends

# Rendering Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/dawn/include/webgpu/webgpu.h
- 3rdparty/khronos/vulkan-local/vk_icd.h
- 3rdparty/khronos/vulkan-local/vk_layer.h
- 3rdparty/khronos/vulkan-local/vk_platform.h
- 3rdparty/khronos/vulkan-local/vulkan.h
- 3rdparty/khronos/vulkan-local/vulkan_android.h
- 3rdparty/khronos/vulkan-local/vulkan_beta.h
- 3rdparty/khronos/vulkan-local/vulkan_core.h
- 3rdparty/khronos/vulkan-local/vulkan_directfb.h
- 3rdparty/khronos/vulkan-local/vulkan_fuchsia.h
- 3rdparty/khronos/vulkan-local/vulkan_ggp.h
- 3rdparty/khronos/vulkan-local/vulkan_ios.h
- 3rdparty/khronos/vulkan-local/vulkan_macos.h
- 3rdparty/khronos/vulkan-local/vulkan_metal.h
- 3rdparty/khronos/vulkan-local/vulkan_screen.h
- 3rdparty/khronos/vulkan-local/vulkan_vi.h
- 3rdparty/khronos/vulkan-local/vulkan_wayland.h
- 3rdparty/khronos/vulkan-local/vulkan_win32.h
- include/bgfx/embedded_shader.h
- src/bgfx.cpp
- src/bgfx_p.h
- src/config.h
- src/dxgi.cpp
- src/dxgi.h
- src/glcontext_egl.cpp
- src/glcontext_egl.h
- src/glcontext_wgl.cpp
- src/glcontext_wgl.h
- src/glimports.h
- src/renderer_d3d.h
- src/renderer_d3d11.cpp
- src/renderer_d3d11.h
- src/renderer_d3d12.cpp
- src/renderer_d3d12.h
- src/renderer_gl.cpp
- src/renderer_gl.h
- src/renderer_gnm.cpp
- src/renderer_mtl.cpp
- src/renderer_mtl.h
- src/renderer_noop.cpp
- src/renderer_nvn.cpp
- src/renderer_vk.cpp
- src/renderer_vk.h
- src/renderer_webgpu.cpp
- src/renderer_webgpu.h

</details>



This page documents the rendering backend architecture in bgfx, explaining how the library provides a consistent API while supporting multiple graphics APIs across different platforms. This system allows developers to write code once and run it on any supported platform without worrying about the underlying graphics API details.

## Overview

The bgfx rendering system is designed around a core abstraction layer that maps high-level concepts to multiple low-level graphics APIs. This architecture allows application code to remain platform-agnostic while still leveraging the specific capabilities of each graphics API. The core of this abstraction is the `RendererContextI` interface, which is implemented by each backend to translate bgfx commands into native API calls.

### Architecture Data Flow

```mermaid
flowchart TD
    subgraph "BGFX API Layer"
        API["bgfx::API Functions"]
        Encoder["bgfx::Encoder"]
        Context["bgfx::Context"]
    end
    
    subgraph "Renderer Interface"
        RendererI["bgfx::RendererContextI Interface"]
    end
    
    subgraph "Renderer Implementations"
        D3D11["renderer_d3d11.cpp"]
        D3D12["renderer_d3d12.cpp"]
        GL["renderer_gl.cpp"]
        Metal["renderer_mtl.cpp"]
        Vulkan["renderer_vk.cpp"]
        WebGPU["renderer_webgpu.cpp"]
        Noop["renderer_noop.cpp"]
    end
    
    API --> Encoder
    Encoder --> Context
    Context --> RendererI
    RendererI --> D3D11
    RendererI --> D3D12
    RendererI --> GL
    RendererI --> Metal
    RendererI --> Vulkan
    RendererI --> WebGPU
    RendererI --> Noop
```
Sources: [src/bgfx_p.h:23-25](), [src/bgfx.cpp:32-34](), [src/renderer_gl.h:72-72](), [src/renderer_vk.h:50-50]()

## Backend Selection

bgfx uses a configuration system defined in `config.h` to determine which rendering backends to include at compile-time. Platform detection macros (`bx/platform.h`) combined with predefined macros control the inclusion and default selection of backends. For example, on Windows, Direct3D 11 and 12, OpenGL, Vulkan, and WebGPU may be enabled depending on configuration, while on Apple platforms Metal or Vulkan might be enabled.

```mermaid
flowchart TD
    Config["Build Configuration (config.h)"]
    Platform["Platform Detection (bx/platform.h)"]
    
    Config --> EnabledBackends["Enabled Backends"]
    Platform --> DefaultBackends["Default Backends"]
    DefaultBackends --> EnabledBackends
    
    EnabledBackends --> D3D11{"BGFX_CONFIG_RENDERER_DIRECT3D11"}
    EnabledBackends --> D3D12{"BGFX_CONFIG_RENDERER_DIRECT3D12"}
    EnabledBackends --> GL{"BGFX_CONFIG_RENDERER_OPENGL"}
    EnabledBackends --> GLES{"BGFX_CONFIG_RENDERER_OPENGLES"}
    EnabledBackends --> Vulkan{"BGFX_CONFIG_RENDERER_VULKAN"}
    EnabledBackends --> Metal{"BGFX_CONFIG_RENDERER_METAL"}
    
    D3D11 --> |"Windows, Linux"| D3D11_Impl["RendererContextI_D3D11"]
    D3D12 --> |"Windows, Linux"| D3D12_Impl["RendererContextI_D3D12"]
    GL --> |"Windows, Linux"| GL_Impl["RendererContextI_GL"]
    Vulkan --> |"Windows, Linux, Android"| Vulkan_Impl["RendererContextI_VK"]
    Metal --> |"macOS, iOS"| Metal_Impl["RendererContextI_MTL"]
```
Sources: [src/config.h:22-126](), [src/config.h:129-168](), [src/bgfx_p.h:23-25]()

## Renderer Context Interface

All backends implement the `RendererContextI` interface which defines essential methods for rendering tasks: resource creation (buffers, textures, shaders), state management, command submission, and frame presentation.

Each backend maintains native handles and objects corresponding to its platform-specific graphics API context (e.g., `ID3D11Device` for D3D11, OpenGL contexts, Vulkan device handles, Metal device and command queue).

### Interface to Backend Mapping

```mermaid
classDiagram
    class RendererContextI {
        <<interface>>
        +createIndexBuffer()
        +createVertexLayout()
        +createTexture()
        +submit()
        +flip()
    }
    
    class RendererContextGL {
        -m_queries : GLuint[]
        -m_textures : TextureGL[]
        +submit(Frame* _render, Clear* _clear)
    }
    
    class RendererContextD3D11 {
        -m_device : ID3D11Device*
        -m_deviceCtx : ID3D11DeviceContext*
        +submit(Frame* _render, Clear* _clear)
    }
    
    class RendererContextD3D12 {
        -m_device : ID3D12Device*
        -m_commandQueue : ID3D12CommandQueue*
        +submit(Frame* _render, Clear* _clear)
    }
    
    class RendererContextVK {
        -m_device : VkDevice
        -m_allocator : VkAllocationCallbacks*
        +submit(Frame* _render, Clear* _clear)
    }
    
    class RendererContextMTL {
        -m_device : MTL::Device*
        -m_commandQueue : MTL::CommandQueue*
        +submit(Frame* _render, Clear* _clear)
    }

    class RendererContextWGPU {
        -m_device : WGPUDevice
        -m_queue : WGPUQueue
        +submit(Frame* _render, Clear* _clear)
    }
    
    RendererContextI <|-- RendererContextGL
    RendererContextI <|-- RendererContextD3D11
    RendererContextI <|-- RendererContextD3D12
    RendererContextI <|-- RendererContextVK
    RendererContextI <|-- RendererContextMTL
    RendererContextI <|-- RendererContextWGPU
```
Sources: [src/renderer_gl.cpp:15-16](), [src/renderer_d3d11.cpp:13-14](), [src/renderer_d3d12.cpp:24-25](), [src/renderer_vk.cpp:20-21](), [src/renderer_mtl.cpp:25-26](), [src/renderer_webgpu.cpp:16-17]()

## Backend-Specific Details

### Direct3D 11/12

The D3D backends use Microsoft's DXGI for enumeration and swap chain management.

- **D3D11**: Uses `ID3D11Device` and `ID3D11DeviceContext` to manage rendering resources and commands. It maps generic primitive topologies to `D3D11_PRIMITIVE_TOPOLOGY` enums and manages state objects accordingly [src/renderer_d3d11.cpp:33-49](), [src/renderer_d3d11.cpp:91-120]().

- **D3D12**: Implements a lower-level Vulkan-like interface with `ID3D12Device`, command queues, and command lists. It supports more advanced features like Variable Rate Shading (VRS) with shading rate mappings [src/renderer_d3d12.cpp:38-53](), [src/renderer_d3d12.cpp:133-143]().

Both backends maintain tables to map bgfx blend factors, comparison functions, stencil operations, and texture addressing modes to DXGI and Direct3D equivalents, allowing seamless state translation.

### OpenGL / OpenGL ES

OpenGL renderer abstracts over desktop OpenGL and OpenGL ES differences with a shared interface. Context creation varies by platform:

- **Windows**: WGL context management with optional GL ES profile enabled via extensions [src/glcontext_wgl.cpp]().

- **Linux/Android**: EGL-based context management [src/glcontext_egl.cpp]().

- **Web**: Emscripten uses OpenGL ES or WebGL contexts [src/renderer_gl.cpp:6-16](), [src/renderer_gl.h:9-26]().

Key implementation details:
- Caches uniform variables to reduce redundant data uploads, particularly important on platforms like Emscripten [src/renderer_gl.h:35-35]().
- Uses standardized attribute names (`a_position`, `a_normal`, etc.) and maps bgfx attribute types to GL types for vertex inputs [src/renderer_gl.cpp:46-75]().

### Vulkan

The Vulkan backend is explicit and requires manual function pointer loading, queue and device setup, and extensive resource state management.

- Dynamically loads Vulkan core and extension functions to avoid static linking dependencies [src/renderer_vk.cpp:160-168]().

- Manages various present modes like `VK_PRESENT_MODE_FIFO_KHR` and `VK_PRESENT_MODE_IMMEDIATE_KHR` for swap chain configuration [src/renderer_vk.cpp:145-158]().

- Maps generic bgfx texture formats to `VkFormat` and component swizzles for shader resource and depth stencil views [src/renderer_vk.cpp:170-188]().

- Provides mappings of pipeline states (blend factors, compare op, stencil op, cull mode) to Vulkan enumerations for state translation [src/renderer_vk.cpp:78-116]().

### Metal

The Metal backend leverages the C++ Metal API wrapper (`metal-cpp`) to interact with Apple's Metal framework.

- Manages `MTL::RenderPipelineState` and `MTL::ComputePipelineState` objects for pipeline management [src/renderer_mtl.h:109-162](), [src/renderer_mtl.cpp:10-182]().

- Uses macros like `MTL_RELEASE` for safe release of Metal objects, integrating with Apple's reference counting [src/renderer_mtl.h:33-50]().

- Maintains mappings from bgfx vertex attribute types to Metal vertex formats and defines uniform attribute and instance data naming conventions [src/renderer_mtl.cpp:55-105]().

- Translates generic states such as blend factors and cull modes to Metal variants for rendering consistency.

### WebGPU and WebGL

- **WebGPU**: Supports modern WebGPU APIs on platforms like macOS and Linux. Maps primitive topologies, vertex formats, blend states, and cull modes to WebGPU equivalents [src/renderer_webgpu.cpp:16-160]().

- **WebGL**: Uses OpenGL ES 2.0/3.0 style APIs, abstracted in `renderer_gl.cpp` and contexts created via Emscripten or platform-specific EGL/WGL interfaces.

## Common Abstractions

### Texture Format Mapping

Each backend maintains a static table mapping `TextureFormat::Enum` from bgfx to native platform-specific texture formats. This ensures shaders and resources have proper compatible formats.

| BGFX Format | Direct3D 11 Native | OpenGL Native                     | Vulkan Native                          |
|-------------|--------------------|---------------------------------|--------------------------------------|
| BC1 (DXT1)  | `DXGI_FORMAT_BC1_UNORM` | `GL_COMPRESSED_RGBA_S3TC_DXT1_EXT` | `VK_FORMAT_BC1_RGB_UNORM_BLOCK`       |
| RGBA8       | `DXGI_FORMAT_R8G8B8A8_UNORM` | `GL_RGBA8`                         | `VK_FORMAT_R8G8B8A8_UNORM`             |
| R32F        | `DXGI_FORMAT_R32_FLOAT` | `GL_R32F`                          | `VK_FORMAT_R32_FLOAT`                  |

This consistent format mapping enables seamless resource sharing and shader portability across backends.

Sources: [src/renderer_d3d11.cpp:205-213](), [src/renderer_gl.cpp:246-255](), [src/renderer_vk.cpp:179-188](), [src/renderer_d3d12.cpp:201-209]()

### State Mapping

Generic bgfx state bits (e.g., blend, depth test, stencil) are translated to backend-specific native state objects or API calls.

```mermaid
flowchart LR
    subgraph "BGFX State Bits"
        Bits["uint64_t m_state"]
    end
    
    subgraph "Native State Translation"
        D3D11_BS["ID3D11BlendState (renderer_d3d11.cpp)"]
        GL_Func["glBlendFunc, glBlendEquation (renderer_gl.cpp)"]
        VK_Pipeline["VkPipelineColorBlendStateCreateInfo (renderer_vk.cpp)"]
        MTL_State["MTL Blend State, Cull Mode (renderer_mtl.cpp)"]
    end
    
    Bits -->|maps to| D3D11_BS
    Bits -->|maps to| GL_Func
    Bits -->|maps to| VK_Pipeline
    Bits -->|maps to| MTL_State
```
Sources: [src/renderer_d3d11.cpp:91-107](), [src/renderer_gl.cpp:165-181](), [src/renderer_vk.cpp:78-94](), [src/renderer_mtl.cpp:174-181]()

## Initialization and DXGI (Windows-specific)

On Windows, D3D backends use DXGI (DirectX Graphics Infrastructure) for:

- **Adapter enumeration**: Selecting GPU adapters, optionally filtering based on capability or user preference [src/dxgi.cpp:1-50](), [src/dxgi.h:1-50]().

- **Swapchain creation and management**: Managing backbuffer presentation with DXGI swap chains.

- **Vendor-specific integrations**: Hooking into NVIDIA NVAPI or AMD AGS for extended GPU features [src/nvapi.cpp:1-50]().

This centralized DXGI handling ensures interoperability and smooth integration with Windows's graphics subsystem.

---

This abstraction and backend system allows bgfx to provide a unified rendering API and pipeline across a wide range of modern graphics APIs and platforms, hiding complexity in renderer implementations behind the `RendererContextI` interface.

# Summary Diagram: Backends and Interface Mapping

```mermaid
graph TD
    BGFX_API["bgfx::API"]
    Context["bgfx::Context"]
    RendererInterface["RendererContextI Interface"]
    
    subgraph Backends
        D3D11["RendererContextD3D11\n(ID3D11Device, DXGI)"]
        D3D12["RendererContextD3D12\n(ID3D12Device, DXGI)"]
        GL["RendererContextGL\n(OpenGL/WGL/EGL)"]
        Vulkan["RendererContextVK\n(VkDevice, VkQueue)"]
        Metal["RendererContextMTL\n(MTL::Device, MTL::CommandQueue)"]
        WebGPU["RendererContextWGPU\n(WGPUDevice, WGPUQueue)"]
        Noop["RendererContextNoop"]
    end
    
    BGFX_API --> Context
    Context --> RendererInterface
    RendererInterface --> D3D11
    RendererInterface --> D3D12
    RendererInterface --> GL
    RendererInterface --> Vulkan
    RendererInterface --> Metal
    RendererInterface --> WebGPU
    RendererInterface --> Noop
```

Sources: [src/bgfx.cpp:32-34](), [src/renderer_d3d11.cpp:13-14](), [src/renderer_d3d12.cpp:24-25](), [src/renderer_gl.cpp:15-16](), [src/renderer_vk.cpp:20-21](), [src/renderer_mtl.cpp:25-26](), [src/renderer_webgpu.cpp:16-17]()

# Summary Diagram: Natural Language to Code Entity Connection

```mermaid
flowchart TD
    subgraph Natural Language End
        NL1["OpenGL / OpenGL ES"]
        NL2["Direct3D 11 / 12"]
        NL3["Vulkan"]
        NL4["Metal"]
        NL5["WebGPU / WebGL"]
    end
    
    subgraph Code Entity End
        CE1["RendererContextGL (renderer_gl.cpp)"]
        CE2["RendererContextD3D11 (renderer_d3d11.cpp)"]
        CE3["RendererContextD3D12 (renderer_d3d12.cpp)"]
        CE4["RendererContextVK (renderer_vk.cpp)"]
        CE5["RendererContextMTL (renderer_mtl.cpp)"]
        CE6["RendererContextWGPU (renderer_webgpu.cpp)"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL2 --> CE3
    NL3 --> CE4
    NL4 --> CE5
    NL5 --> CE6
```
Sources: [src/renderer_gl.cpp:1-241](), [src/renderer_d3d11.cpp:1-209](), [src/renderer_d3d12.cpp:1-208](), [src/renderer_vk.cpp:1-192](), [src/renderer_mtl.cpp:1-182](), [src/renderer_webgpu.cpp:1-177]()

---

By abstracting platform details into `RendererContextI` implementations, bgfx achieves cross-platform graphics API interoperability while exposing a lightweight, consistent interface to applications.

# References

- `RendererContextI` interface and backend implementations: [src/renderer_gl.cpp:1-241](), [src/renderer_d3d11.cpp:1-209](), [src/renderer_d3d12.cpp:1-208](), [src/renderer_vk.cpp:1-192](), [src/renderer_mtl.cpp:1-182](), [src/renderer_webgpu.cpp:1-177]()

- Backend selection and configuration: [src/config.h:20-168](), [src/bgfx_p.h:23-25]()

- DXGI and Windows backend utilities: [src/dxgi.cpp:1-50](), [src/dxgi.h:1-50](), [src/nvapi.cpp:1-50]()

- OpenGL platform context management: [src/glcontext_wgl.cpp](), [src/glcontext_egl.cpp](), [src/renderer_gl.h:1-264]()

- Metal framework integration: [src/renderer_mtl.h:1-74](), [src/renderer_mtl.cpp:1-182]()

- Vulkan and WebGPU function loading and state mapping: [src/renderer_vk.cpp:1-192](), [src/renderer_webgpu.cpp:1-177]()

This detailed backend design enables bgfx to serve as a robust, flexible graphics abstraction layer suitable for a wide variety of rendering scenarios across platforms.

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/bgfx.cpp
- src/bgfx_p.h
- src/config.h
- src/fs_clear0.bin.h
- src/fs_clear1.bin.h
- src/fs_clear2.bin.h
- src/fs_clear3.bin.h
- src/fs_clear4.bin.h
- src/fs_clear5.bin.h
- src/fs_clear6.bin.h
- src/fs_clear7.bin.h
- src/fs_debugfont.bin.h
- src/glimports.h
- src/renderer_d3d11.cpp
- src/renderer_d3d11.h
- src/renderer_d3d12.cpp
- src/renderer_d3d12.h
- src/renderer_gl.cpp
- src/renderer_gl.h
- src/renderer_vk.cpp
- src/renderer_vk.h
- src/shader.cpp
- src/shader.h
- src/topology.cpp
- src/topology.h
- src/vertexlayout.cpp
- src/vertexlayout.h
- src/vs_clear.bin.h
- src/vs_debugfont.bin.h

</details>



This page details how bgfx manages graphics resources such as buffers, textures, shaders, and vertex layouts across different platforms and graphics APIs. It explains the handle-based resource system architecture, the creation and destruction workflows, transient buffer management, uniform handling, and topology utilities that provide consistent cross-platform abstractions.

---

## Handle-Based Resource System

Bgfx uses an opaque handle system to abstract all graphics resources from underlying backend (OpenGL, Direct3D11/12, Vulkan, Metal, etc.) native objects. This ensures cross-platform compatibility, encapsulates resource lifetimes, and facilitates multithreaded render command queuing.

### Architecture

At the core, handles are small structs containing an index referencing internal data structures managed by `bx::HandleAlloc`. The application only uses these handles to create, update, or destroy resources, while the library maintains the mapping to native GPU objects.

```mermaid
graph TD
    subgraph "Application Code"
        App["User Code"]
    end

    subgraph "bgfx API Layer"
        API["bgfx::createTexture(), createVertexBuffer(), etc."]
    end

    subgraph "Resource Management"
        HandleAlloc["bx::HandleAlloc (handle allocator)"]
        ResourceCache["bgfx::Context (resource caches)"]
    end

    subgraph "Renderer Backend"
        Renderer["RendererContextI Interface"]
        Native["Native GPU Resources (OpenGL texture IDs, D3D buffers, etc.)"]
    end

    App -->|Calls bgfx API| API
    API -->|Allocates handle| HandleAlloc
    API -->|Uses handle to track resource| ResourceCache
    ResourceCache -->|Creates native resource| Renderer
    Renderer -->|Manages GPU resources| Native

    HandleAlloc -->|Returns handle| API
    API -->|Returns handle| App
```

### Handle Types

Different resource categories have distinct handle types, improving type safety and clarity:

```mermaid
graph TD
    BGFX_HANDLE["BGFX_HANDLE"]

    BGFX_HANDLE --> BufferHandles["Buffer Handles"]
    BGFX_HANDLE --> TextureHandles["Texture Handles"]
    BGFX_HANDLE --> ShaderHandles["Shader Handles"]
    BGFX_HANDLE --> OtherHandles["Other Handles"]

    BufferHandles --> VertexBufferHandle["bgfx::VertexBufferHandle"]
    BufferHandles --> IndexBufferHandle["bgfx::IndexBufferHandle"]
    BufferHandles --> DynamicVertexBufferHandle["bgfx::DynamicVertexBufferHandle"]
    BufferHandles --> DynamicIndexBufferHandle["bgfx::DynamicIndexBufferHandle"]
    BufferHandles --> IndirectBufferHandle["bgfx::IndirectBufferHandle"]

    TextureHandles --> TextureHandle["bgfx::TextureHandle"]

    ShaderHandles --> ShaderHandle["bgfx::ShaderHandle"]
    ShaderHandles --> ProgramHandle["bgfx::ProgramHandle"]

    OtherHandles --> UniformHandle["bgfx::UniformHandle"]
    OtherHandles --> FrameBufferHandle["bgfx::FrameBufferHandle"]
    OtherHandles --> OcclusionQueryHandle["bgfx::OcclusionQueryHandle"]
    OtherHandles --> VertexLayoutHandle["bgfx::VertexLayoutHandle"]
```

Handles hide the actual native resource handles and allow validation via macros like `BGFX_CHECK_HANDLE` which check for validity before operations.

Sources: [src/bgfx_p.h:28-46](), [src/bgfx_p.h:78-79](), [include/bgfx/bgfx.h:19-23]()

---

## Resource Creation and Destruction Workflow

Resource creation in bgfx is performed through API calls that return handles. Internally, these calls allocate a handle from a handle allocator and queue commands in the `bgfx::Context` to create native resources on the render thread.

### Lifecycle Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant API as bgfx API
    participant Context as bgfx::Context
    participant Renderer as RendererContextI

    App->>API: bgfx::createTexture(...)
    API->>Context: Context::createTexture(...)
    Context->>Context: allocates handle via bx::HandleAlloc
    Context->>Renderer: RendererContextI::createTexture(...)
    Renderer->>Renderer: creates backend native resource (e.g. glGenTextures)
    Renderer-->>Context: Creation success
    Context-->>API: TextureHandle
    API-->>App: TextureHandle

    App->>API: bgfx::destroyTexture(handle)
    API->>Context: Context::destroyTexture(handle)
    Context->>Renderer: RendererContextI::destroyTexture(handle)
    Renderer->>Renderer: deletes native resource (e.g. glDeleteTextures)
    Context->>Context: frees handle
```

### Handle Validation

Before executing resource commands, bgfx validates handles via `BGFX_CHECK_HANDLE` macros ensuring handles are:

- Not equal to invalid handle constants.
- Indexed into valid handle allocators.

This reduces errors by catching misuse early.

Sources: [src/bgfx_p.h:29-46]()

---

## Vertex Layouts

Vertex layouts describe the format and stride of vertex data sent to the GPU. Bgfx provides the `VertexLayout` class as a builder interface for defining attributes like position, normal, color, and texture coordinates with their types and counts.

### Interface and Usage

- Begin definition with `begin()`.
- Add attributes via `add()`.
- Skip bytes with `skip()`.
- Finalize layout and calculate hash with `end()`.

```mermaid
graph LR
    VL["VertexLayout"]
    VL --> Begin["begin()"]
    Begin --> AddAttrib["add(Attrib, size, type, normalized, asInt)"]
    AddAttrib --> SkipBytes["skip(bytes)"]
    SkipBytes --> End["end() (calculate hash)"]
```

### Attribute Mapping and Size

- Attributes are identified by enum `Attrib::Enum`.
- Default attribute sizes and types defined in internal tables.
- Layout hash calculated for caching and reuse.

Sources: [src/vertexlayout.cpp:74-106](), [src/vertexlayout.h:12-41](), [src/vertexlayout.cpp:190-222](), [src/vertexlayout.cpp:61-65]()

---

## Shader and Program Resource Management

Shaders are represented as opaque blobs of precompiled code. Bgfx supports multiple shading languages and platforms by abstracting shader details behind handles:

- Shaders are created from shader binary blobs or source.
- Programs encapsulate linked vertex and fragment shaders.
- Resource binding uses uniform handles.

### Shader Compatibility Layer

Bgfx provides macros and structures abstracting HLSL, GLSL, Metal, and other shading languages, such as:

- `BgfxSampler2D` structs containing both texture and sampler for HLSL/Metal.
- Macros like `IMAGE2D_RO` for image load/store abstraction.
- Atomic operation macros for cross-language use.

This layer allows unified handling of shader resources despite backend differences.

Sources: [src/bgfx_shader.sh:1-250](), [src/bgfx_compute.sh:1-150]()

---

## Uniform Management

Uniforms are shader parameters passed from CPU to GPU. Bgfx manages uniforms with:

- Tracking uniform metadata: name, type, element count, stage.
- Handles for referencing uniforms uniformly.
- Automatic binding updates when uniforms change.
- Special types such as samplers, matrices, vectors.

All uniform updates are queued and flushed with render commands.

Sources: [src/shader.h:28-77](), [src/shader.cpp:10-113]()

---

## Transient Buffers

Transient buffers provide efficient per-frame short-lived vertex/index storage:

- `TransientVertexBuffer` and `TransientIndexBuffer` are allocated dynamically per frame.
- No explicit destruction needed; they recycle buffer memory each frame.
- Ideal for dynamic geometry like debug lines, immediate-mode rendering, or UI.
- Allocation happens inside frame submission, backed by ring buffers internally.

This avoids heap allocations and ensures low-latency buffer updates.

Sources: [src/bgfx_p.h:132-132]()

---

## Primitive Topology Utilities

Bgfx provides utility functions and tables to convert and sort primitive topologies for drawing:

- `topologyConvert()` converts between list, strip, and lines topologies.
- `topologySortTriList()` sorts triangles based on distance or direction to assist transparent rendering.
- Internal topology info structures map API-specific constants (OpenGL, D3D11/12, Vulkan) to bgfx enums.

This utility layer abstracts differences in primitive representation across platforms.

Sources: [src/topology.cpp:17-263](), [src/topology.h:13-52]()

---

## Memory Allocation Patterns for Resources

Bgfx efficiently manages graphics memory layers:

```mermaid
graph TD
    subgraph "Memory Subsystem"
        Handles["bx::HandleAlloc - resource handles"]
        StaticBuffers["Static (immutable) Buffers"]
        DynamicBuffers["Dynamic Buffers"]
        TransientBuffers["Transient Buffers (per-frame)"]
    end

    subgraph "Resource Lifecycle"
        CreateOps["bgfx::create*() - allocate handles, buffers"]
        UseOps["bgfx::set*() - bind resources"]
        UpdateOps["bgfx::update*() - update dynamic or transient"]
        DestroyOps["bgfx::destroy*() - free resources"]
    end

    CreateOps --> Handles
    CreateOps --> StaticBuffers
    CreateOps --> DynamicBuffers

    UpdateOps --> TransientBuffers
    UpdateOps --> DynamicBuffers

    UseOps --> StaticBuffers
    UseOps --> DynamicBuffers
    UseOps --> TransientBuffers

    DestroyOps --> Handles
```

- Static buffers are GPU memory regions for long-lived vertex/index data.
- Dynamic buffers support partial updates.
- Transient buffers provide efficient frame-local allocations.

Sources: [src/bgfx_p.h:132-132]()

---

# Summary

Bgfx’s resource management framework provides a portable, robust way to manage graphics resources abstracted away from the underlying platform. Key mechanisms include:

- Strongly typed, validated handles for all resource kinds.
- Command-based, thread-safe resource creation and destruction.
- Builder-based vertex layout definitions.
- Uniform abstraction with type and stage metadata.
- Transient per-frame buffers to minimize CPU-GPU synchronization overhead.
- Primitive topology abstractions for cross-API consistency.

These components form the foundation for bgfx’s flexible and efficient rendering backend toolkit.

---

# References and Sources

- [src/bgfx_p.h:28-46]()
- [src/bgfx_p.h:78-79]()
- [include/bgfx/bgfx.h:19-23]()
- [src/vertexlayout.cpp:61-106]()
- [src/vertexlayout.cpp:190-222]()
- [src/vertexlayout.h:12-41]()
- [src/bgfx_shader.sh:1-250]()
- [src/bgfx_compute.sh:1-150]()
- [src/shader.h:28-77]()
- [src/shader.cpp:10-113]()
- [src/topology.cpp:17-263]()
- [src/topology.h:13-52]()

---

# Page: Debugging and Profiling

# Debugging and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/renderdoc/renderdoc_app.h
- bindings/cs/bgfx_dllname.cs
- examples/07-callback/callback.cpp
- src/debug_renderdoc.cpp
- src/debug_renderdoc.h
- src/nvapi.cpp
- src/nvapi.h
- src/version.h

</details>



This section details the debugging and profiling capabilities integrated into the bgfx rendering library. It covers the integration with RenderDoc for frame capture, NVIDIA's NVAPI for GPU-specific profiling and diagnostics, the provision of debug text/stats overlays, as well as callbacks including screenshot and capture notifications. Central to these features is the `CallbackI` interface, implemented by users to route runtime notifications, profile zones, and errors to custom handlers or tools.

---

## 1. RenderDoc Integration

RenderDoc is a popular graphics debugger and frame capture tool. bgfx provides transparent support for RenderDoc to capture frames, trigger capture, and customize capture behavior on supported platforms.

### Implementation Details

- Loading RenderDoc is done dynamically at runtime by locating the RenderDoc shared library (`renderdoc.dll` on Windows, `librenderdoc.so` on Linux).
- bgfx avoids loading RenderDoc if Intel GPA (Graphics Performance Analyzers) is detected to prevent conflicts.
- Platforms using Wayland currently skip RenderDoc due to known incompatibilities.
- After loading the DLL, bgfx uses `RENDERDOC_GetAPI` function to obtain the RenderDoc API interface (version 1.6.0 used).
- Upon successful setup, various options are configured:
  - Capture file path templates
  - Capture toggle keys and focus toggle keys disabled (to avoid conflicts)
  - Capture options like enabling VSync and disabling API validation
  - Overlay rendering configuration is disabled
- Later, the user can manually trigger a frame capture via the API.

### Key Functions/Classes

| Function                          | Description                              |
|----------------------------------|--------------------------------------|
| `void* loadRenderDoc()`           | Dynamically loads and initializes RenderDoc API, returning DLL handle or NULL if unsupported. |
| `void unloadRenderDoc(void*)`     | Unloads RenderDoc DLL gracefully (currently no unload calls to prevent crashes). |
| `void renderDocTriggerCapture()`  | Requests RenderDoc to capture the next frame. |

### Data Flow

1. On bgfx initialization, `loadRenderDoc()` is called.
2. If loaded, the RenderDoc API pointer is stored in `s_renderDoc`.
3. User or internal logic can call `renderDocTriggerCapture()` to mark a frame for capture.
4. On program exit or shutdown, `unloadRenderDoc()` is called, although RenderDoc unload is currently disabled to avoid instability.

```mermaid
sequenceDiagram
  participant BGFX as bgfx
  participant RD_DLL as RenderDoc DLL
  participant RD_API as RenderDoc API

  BGFX->>BGFX: loadRenderDoc()
  alt RenderDoc available
    BGFX->>RD_DLL: Load RenderDoc DLL
    RD_DLL-->>BGFX: DLL handle
    BGFX->>RD_API: RENDERDOC_GetAPI()
    RD_API-->>BGFX: API instance
    BGFX->>BGFX: Configure capture keys, options
  else RenderDoc not available
    BGFX-->>BGFX: Return NULL
  end

  BGFX->>RD_API: renderDocTriggerCapture()
  RD_API-->>BGFX: Initiate frame capture

  BGFX->>BGFX: unloadRenderDoc()
  Note right of BGFX: Currently no unload to prevent crash
```

### Code Reference

- Implementation is in `src/debug_renderdoc.cpp` lines 8-132.
- API declarations in `src/debug_renderdoc.h` lines 6-17.
- RenderDoc header included from bundled `3rdparty/renderdoc/renderdoc_app.h`.

---

## 2. NVAPI (NVIDIA API) Integration

NVAPI is NVIDIA's proprietary API offering advanced GPU profiling, monitoring, and debugging capabilities tailored for NVIDIA GPUs. bgfx optionally supports NVAPI on Windows platforms to enhance profiling and diagnostics.

### Implementation Details

- NVAPI DLL is loaded dynamically by seeking "nvapi64.dll" or "nvapi.dll" depending on platform bitness.
- Function pointers for core NVAPI functions are resolved using a `QueryInterface` method.
- On successful initialization, physical GPUs are enumerated and the first GPU handle is kept.
- Provides interfaces for querying GPU memory usage and initializing NVIDIA Aftermath (GPU crash dump data collection).
- Supports features such as multi-draw indirect extensions via NVAPI.
- Manages NVIDIA Aftermath integration to obtain device status, capture markers, and crash data which aids profiling.

### Key Classes/Functions

| Class/Function          | Description                                   |
|------------------------|-----------------------------------------------|
| `struct NvApi`          | Main wrapper for NVAPI usage and Aftermath init. |
| `void NvApi::init()`    | Loads DLL, initializes NVAPI, enumerates GPUs. |
| `void NvApi::shutdown()`| Cleans up NVAPI handles and unloads DLL.      |
| `bool NvApi::isInitialized() const` | Queries if NVAPI initialized successfully. |
| `void NvApi::getMemoryInfo(...)` | Retrieves GPU memory info for profiling. |
| `bool NvApi::loadAftermath()` | Loads NVIDIA Aftermath extension for crash tracking. |
| `bool NvApi::initAftermath(...)` | Initializes Aftermath for DX11 or DX12 devices. |
| `NvAftermathDeviceStatus::Enum NvApi::getDeviceStatus() const` | Obtains status on GPU device health. |

### Data Flow

1. On bgfx initialization or profiling setup, `NvApi::init()` is called.
2. NVAPI DLL is dynamically loaded.
3. NVAPI functions are bound via offsets from `QueryInterface`.
4. Physical GPUs are enumerated and GPU handle saved.
5. Aftermath is optionally loaded and initialized if supported.
6. GPU memory info and status can be queried at runtime.
7. Shutdown calls release resources and unload the DLL.

```mermaid
classDiagram
    class NvApi {
        +void init()
        +void shutdown()
        +bool isInitialized() const
        +void getMemoryInfo(int64_t&, int64_t&)
        +bool loadAftermath()
        +bool initAftermath(const ID3D11Device*, const ID3D11DeviceContext*)
        +bool initAftermath(const ID3D12Device*, const ID3D12CommandList*)
        +NvAftermathDeviceStatus::Enum getDeviceStatus() const

        -void* m_nvApiDll
        -NvPhysicalGpuHandle* m_nvGpu
        -void* m_nvAftermathDll
        -NvAftermathContextHandle* m_aftermathHandle
        -PFN_NVAPI_MULTIDRAWINDIRECT nvApiD3D11MultiDrawInstancedIndirect
        -PFN_NVAPI_MULTIDRAWINDIRECT nvApiD3D11MultiDrawIndexedInstancedIndirect
    }
```

### Code Reference

- Definition and implementation in `src/nvapi.cpp` lines 9-191.
- Header declaration in `src/nvapi.h` lines 15-84.

---

## 3. Debug Text and Stats

bgfx provides debug text overlays and runtime statistics rendering on-screen useful for profiling, visualization of draw calls, CPU/GPU timings, and other counters.

- Debug text rendering interfaces allow applications to print readable status information directly using `bgfx::dbgText*` API functions.
- Statistics include frame rate, CPU/GPU timing queries, number of draws submitted, and resource usage counts.
- The debug text layer is rendered late in the frame to overlay on top of the rendered scene.
- This feature is often used in examples and during development to observe internal states without external tools.

---

## 4. Capture and Screenshot Callbacks

bgfx allows users to hook into key rendering events such as frame captures and screenshots via the virtual interface `CallbackI`.

### `CallbackI` Interface

- `CallbackI` is an abstract class implemented by the user to receive notifications and control events from bgfx.
- It includes methods for:
  - Fatal errors (`fatal`)
  - Logging and tracing (`traceVargs`)
  - Profiling zone begins/ends (`profilerBegin`, `profilerEnd`)
  - Cache shader read/write operations (for shader caching)
  - Screenshot saving (`screenShot`)
  - Capture frame begin/end (`captureBegin`, `captureEnd`)
  - Capture frame frames (`captureFrame`)
  - Capture screenshot callbacks to save images on disk.
- The interface enables integration of custom profiling, debug info output, automated capture saving, and error handling.

### Example: Screenshot Saving

- When a screenshot occurs, `screenShot` is called with raw BGFX pixel data.
- The example `07-callback` implements saving screenshot in PNG and TGA formats.
- Uses `bimg` image utilities for format encoding and file writing.
- Screenshot files are named and saved by convention from file path + extension.

### Example: Frame Capture

- Uses AVI writer to save frame captures as videos.
- Allocation and file writing handled inside `captureBegin` and related callbacks.
- Example shows how to hook callbacks for capturing debugging data.

```mermaid
classDiagram
    class CallbackI {
        <<interface>>
        +void fatal(const char* _filePath, uint16_t _line, Fatal::Enum _code, const char* _str)
        +void traceVargs(const char* _filePath, uint16_t _line, const char* _format, va_list _argList)
        +void profilerBegin(const char* _name, uint32_t _abgr, const char* _filePath, uint16_t _line)
        +void profilerEnd()
        +uint32_t cacheReadSize(uint64_t _id)
        +bool cacheRead(uint64_t _id, void* _data, uint32_t _size)
        +void cacheWrite(uint64_t _id, const void* _data, uint32_t _size)
        +void screenShot(const char* _filePath, uint32_t _width, uint32_t _height,
                         uint32_t _pitch, TextureFormat::Enum _format, const void* _data,
                         uint32_t _size, bool _yflip)
        +void captureBegin(uint32_t _width, uint32_t _height, uint32_t _pitch,
                           TextureFormat::Enum _format, bool _yflip)
        +void captureEnd()
        +void captureFrame(const void* _data, uint32_t _size)
    }
```

### Data Flow of Callback Usage

1. User implements `CallbackI` subclass to handle debug/profiling events.
2. On bgfx initialization, the user passes their `CallbackI` instance to bgfx.
3. During rendering:
   - Errors call `fatal` for reporting.
   - Profiling begins and ends trigger `profilerBegin`/`profilerEnd`.
   - Cache requests query `cacheReadSize`, `cacheRead`, and store via `cacheWrite`.
   - Screenshots result in `screenShot` call passing pixel data.
   - Frame captures trigger `captureBegin`, `captureFrame`, and `captureEnd`.
4. User's callback code handles data accordingly (log, persist, upload, etc).

---

## 5. Architectural Overview and Data Flow

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    RenderDoc["RenderDoc Integration"] -->|loads| debug_renderdoc.cpp["debug_renderdoc.cpp"]
    RenderDoc -->|calls| RENDERDOC_GetAPI["RenderDoc API (3rdparty/renderdoc_app.h)"]

    NVAPI["NVAPI Integration"] -->|implemented in| nvapi.cpp["src/nvapi.cpp"]
    NVAPI --> nvapi_h["src/nvapi.h"]

    DebugCallbacks["CallbackI Interface"] --> callback_cpp["examples/07-callback/callback.cpp"]
    DebugCallbacks --> callback_h["bgfx::CallbackI Interface (base, not shown)"]

    screenshot["Screenshot Capture"] --> callback_cpp
    profiler["Profiling Calls"] --> callback_cpp

    RenderDoc -.->|triggered by| DebugCallbacks
    NVAPI -.->|used internally for| Profiling
```

### Summary Table of Key Debug/Profiling Code Components

| Feature                    | Code Entity                   | Description                                            |
|----------------------------|------------------------------|--------------------------------------------------------|
| RenderDoc Integration       | `loadRenderDoc()`, `renderDocTriggerCapture()` in `debug_renderdoc.cpp` | Dynamic load/trigger of RenderDoc captures              |
| NVAPI Profiling Integration | `NvApi` class in `nvapi.cpp` and header `nvapi.h`                      | Initialization, memory info, Aftermath crash tracking   |
| Callbacks Interface         | `CallbackI` class, example `BgfxCallback` in `07-callback/callback.cpp` | Receives runtime errors, profiling zones, cache, screenshots, capture |
| Screenshot Utilities        | `savePng()`, `saveTga()` in example callback                          | Saves screenshot pixel data to disk in PNG/TGA          |
| Profiling Overlays & Text  | `bgfx::dbgText*` API (not detailed here)                             | Onscreen rendering of debug information and stats       |

---

## References

- `src/debug_renderdoc.cpp` lines 8-132 — RenderDoc dynamic loading, setup, and triggering captures.
- `src/nvapi.cpp` lines 9-191 — NVAPI initialization, physical GPU enumeration, Aftermath integration.
- `src/nvapi.h` lines 15-84 — NVAPI data structures, function pointers, and class interface.
- `examples/07-callback/callback.cpp` lines 129-239 — Implementation of `CallbackI`, caching, screenshot saving, capture handling.
- `3rdparty/renderdoc/renderdoc_app.h` lines 1-168 — RenderDoc API defines and option enumerations.

---

This modular integration of external debugging tools alongside an extensible callback system provides bgfx with a robust debug and profiling framework usable in different projects and platforms. It allows seamless interaction with powerful debugging tools without burdening the normal runtime path.

---

# Page: Build System

# Build System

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
- docs/build.rst
- docs/examples.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/common/args.h
- makefile
- scripts/bgfx.lua
- scripts/example-common.lua
- scripts/genie.lua
- scripts/geometryc.lua
- scripts/geometryv.lua
- scripts/texturec.lua
- scripts/texturev.lua
- src/amalgamated.cpp

</details>



This page documents the build system used in the bgfx rendering library. It explains how project files are generated, how to build the library for different platforms, and how to customize the build process according to your needs.

## Overview

bgfx uses [GENie](https://github.com/bkaradzic/genie) as its project generator to create platform-specific project files. GENie can generate project files for a variety of IDEs and build systems including Visual Studio, Xcode, and GNU Makefiles. The build system’s configuration is mainly defined using Lua scripts in the `scripts` directory, with the primary configuration script being `scripts/genie.lua`. This script sets up options and targets for the build process [scripts/genie.lua:1-96](), [makefile:38-51]().

## Architecture

The build system is organized around several Lua scripts that define how the various components of the codebase, tools, and examples are built. These scripts control which files are included, compilation flags, platform-specific dependencies, and linking.

### Build Logic Flow

Below is a high-level flow diagram illustrating how bgfx’s build configuration scripts and project generators interact to create platform-native project files and ultimately produce compiled binaries and tools:

```mermaid
flowchart TD
    subgraph "Configuration Scripts"
        genie["scripts/genie.lua"]
        bgfx_lua["scripts/bgfx.lua"]
        tools_lua["Tools scripts\nshaderc.lua, texturec.lua, etc."]
        examples_lua["scripts/example-common.lua"]
    end

    subgraph "GENie Binary"
        genie_bin["genie.exe / genie (binary)"]
    end

    subgraph "Generated Project Files"
        vs["Visual Studio (.sln)"]
        xcode["Xcode (.xcodeproj)"]
        gmake["GNU Makefiles"]
    end

    subgraph "Build Outputs"
        core_lib["bgfx library (static or shared)"]
        tools_bin["Tools binaries (shaderc, texturec, texturev, geometryc, etc.)"]
        examples_bin["Example executables"]
    end

    genie --> genie_bin
    bgfx_lua --> genie_bin
    tools_lua --> genie_bin
    examples_lua --> genie_bin

    genie_bin --> vs
    genie_bin --> xcode
    genie_bin --> gmake

    vs --> core_lib
    vs --> tools_bin
    vs --> examples_bin

    xcode --> core_lib
    xcode --> tools_bin
    xcode --> examples_bin

    gmake --> core_lib
    gmake --> tools_bin
    gmake --> examples_bin
```

Sources: [makefile:28-51](), [scripts/genie.lua:134-160](), [scripts/bgfx.lua:227-235]()

## Dependencies

The bgfx build system depends on two sibling repositories that must be cloned alongside bgfx for a successful build:

- **`bx`**: The foundational base library providing platform abstractions and containing the GENie tool. The GENie binary used to generate projects is located in `bx/tools/bin/` [scripts/genie.lua:171-174]().
- **`bimg`**: An image processing library used for texture decoding and encoding which bgfx depends on [scripts/bgfx.lua:48-49]().

For details on setting these up and how they relate to the bgfx build, see the child page [GENie Project Configuration](#3.1).

Sources: [scripts/genie.lua:165-191](), [scripts/bgfx.lua:97-98]()

## Configuration Options

bgfx’s build can be configured via command-line options passed to GENie, enabling or disabling components as needed. Some commonly used options include:

| Option                | Description                                                  | Code Reference              |
|-----------------------|--------------------------------------------------------------|-----------------------------|
| `--with-tools`         | Build the toolchain components (shaderc, texturec, etc.)     | [scripts/genie.lua:34-36]() |
| `--with-examples`      | Build example applications individually                      | [scripts/genie.lua:44-46]() |
| `--with-combined-examples` | Build all examples merged into a single executable        | [scripts/genie.lua:39-41]() |
| `--with-shared-lib`    | Build bgfx as a shared/dynamic library                       | [scripts/genie.lua:29-31]() |
| `--with-sdl`           | Enable SDL2 integration for entry/examples                   | [scripts/genie.lua:14-16]() |
| `--with-glfw`          | Enable GLFW integration for entry/examples                   | [scripts/genie.lua:19-21]() |
| `--with-amalgamated`   | Use amalgamated single-source-file build                      | [scripts/genie.lua:9-11]()  |
| `--with-profiler`      | Build with internal intrusive profiler enabled               | [scripts/genie.lua:24-26]() |

These options allow fine-grained control over what gets built and how, facilitating builds optimized for particular platforms or use cases.

Sources: [scripts/genie.lua:8-51](), [scripts/bgfx.lua:191-210]()

## Project Generation

Project file generation is typically done via the `makefile` wrapper which invokes GENie with proper parameters and platform-specific toolchain configuration. Alternatively, GENie can be run directly using the binary present in the `bx` repo.

The steps look like this:

```mermaid
sequenceDiagram
    participant User
    participant Makefile as Makefile
    participant GENie
    participant Toolchain as bx/scripts/toolchain.lua
    
    User->>Makefile: make projgen
    Makefile->>GENie: genie [options] [platform/config]
    GENie->>Toolchain: toolchain config(bgfx build dir, third-party dirs)
    Toolchain-->>GENie: Toolchain setup complete
    GENie->>GENie: run scripts/bgfx.lua (and others)
    GENie-->>User: generate .build/projects/ with native project files
```

Sources: [makefile:38-51](), [scripts/genie.lua:193-196](), [scripts/bgfx.lua:227-235]()

## Build Targets

Several key buildable targets are defined within the build system:

- **bgfx library**: The core rendering library, which can be built as a static or shared library. Shared library builds include extra platform linker requirements and defines (`BGFX_SHARED_LIB_BUILD=1`) [scripts/bgfx.lua:42-45]().
- **texturec**: The texture compiler tool, which depends on `bimg` and includes platform-specific linking options (e.g., linking to Cocoa on macOS or system libraries on Windows) [scripts/texturec.lua:6-40]().
- **example-common**: A static library containing shared common code for examples, including utilities like meshoptimizer, ImGui, and platform entry glue [scripts/example-common.lua:23-43]().
- **Tools**: Other tools such as `shaderc`, `geometryc`, and `texturev` follow similar inclusion patterns for building and linking.

The library and tools rely on the `bx` build toolchain and include platform-specific configurations for Linux, Windows, macOS, iOS, Android, etc.

For details on how shaders and assets are built and embedded during compilation, see the child page [Shader and Asset Build Pipeline](#3.2).

Sources: [scripts/bgfx.lua:227-235](), [scripts/texturec.lua:1-34](), [scripts/example-common.lua:23-43]()

## Amalgamated Build

For easier integration with other build systems or to simplify build complexity, bgfx supports an amalgamated build mode. In this mode, all core source files are merged into a single large `.cpp` file, `src/amalgamated.cpp` (or `.mm` on Apple platforms), which is compiled as one unit.

This is controlled by the `--with-amalgamated` option to GENie. If enabled, individual source files are excluded from the project file, preventing multiple symbol definitions [scripts/bgfx.lua:191-210](), [src/amalgamated.cpp:1-29]().

This build approach is common in embedding scenarios or when integrating bgfx into engines without managing large project structures.

Sources: [scripts/genie.lua:9-11](), [scripts/bgfx.lua:191-210](), [src/amalgamated.cpp:1-29]()

## Continuous Integration / Continuous Deployment (CI/CD)

bgfx employs GitHub Actions to perform cross-platform build and test automation. The CI workflow builds bgfx for multiple configurations, including:

- Windows using MSVC 2022 and MinGW (GCC and Clang)
- Linux using GCC and Clang
- macOS using Apple Clang
- Android using Android NDK toolchain
- WebAssembly (Wasm) using Emscripten

The CI runs the makefile targets, which invoke GENie to generate projects and then build via native tools, verifying build health and executable tool versions as a smoke test [.github/workflows/main.yml:12-214]().

Sources: [.github/workflows/main.yml:1-214]()

## Further Reading

More detailed and platform-specific documentation is available in child pages, which cover the following topics:

- **[GENie Project Configuration](#3.1):** A comprehensive explanation of the GENie build scripts (`scripts/genie.lua`, `scripts/bgfx.lua`), how various platforms and IDEs are supported, build options available, handling dependencies like SDL2 or GLFW, and CI/CD pipeline integration.

- **[Shader and Asset Build Pipeline](#3.2):** Documentation on the makefile-driven shader compilation pipeline that converts `.sc` shader files into embedded binary headers, the mechanisms to build assets like textures and geometry, and how these are included in the bgfx library and examples.

These pages provide deeper insights into configuring, extending, and troubleshooting the bgfx build system.

---

This overview should help orient developers to how bgfx builds are generated and managed using GENie and associated Lua scripts, enabling efficient compilation across diverse platforms and toolchains.

Sources:  
[scripts/genie.lua](), [makefile](), [scripts/bgfx.lua](), [scripts/texturec.lua](), [scripts/example-common.lua](), [src/amalgamated.cpp](), [.github/workflows/main.yml]()

---

# Page: GENie Project Configuration

# GENie Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .gitattributes
- .github/ISSUE_TEMPLATE/bug_report.md
- .github/workflows/main.yml
- 3rdparty/native_app_glue/android_native_app_glue.c
- 3rdparty/native_app_glue/android_native_app_glue.h
- 3rdparty/stb/LICENSE
- LICENSE
- README.md
- docs/build.rst
- docs/examples.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/common/args.h
- makefile
- scripts/bgfx.lua
- scripts/example-common.lua
- scripts/genie.lua
- scripts/geometryc.lua
- scripts/geometryv.lua
- scripts/texturec.lua
- scripts/texturev.lua
- src/amalgamated.cpp

</details>



bgfx employs **GENie**, a cross-platform project generation tool (based on Premake), to configure its build system. GENie scripts enable automatic generation of native project files and build configurations for multiple platforms and IDEs, including Visual Studio, Xcode, GNU Make, and Ninja. This approach centralizes and simplifies management of build options, platform-specific dependencies, and tooling requirements.

---

## Build System Architecture

The build orchestration begins with the repository's root `makefile` which invokes the GENie executable. GENie processes a set of hierarchical Lua scripts, primarily `scripts/genie.lua`, to generate platform and IDE-specific project files inside the `.build` directory [makefile:27-46](), [scripts/genie.lua:138-196]().

### Key Paths and Dependencies

- **BGFX_DIR**: The root directory of the bgfx repository. Typically resolved relative to the script location [scripts/genie.lua:6,165]().

- **BX_DIR**: Points to the sibling `bx` library containing foundational utilities and the GENie executable. The path can be set via environment variable `BX_DIR`, otherwise defaults to `../bx` relative to `BGFX_DIR` [scripts/genie.lua:166-174]().

- **BIMG_DIR**: Points to the sibling `bimg` library for image decoding and manipulation. Set via `BIMG_DIR` environment variable or defaults to `../bimg` [scripts/genie.lua:167-177]().

### GENie Execution Flow

```mermaid
graph TD
  A[makefile] --> |Invokes| B[GENie Executable]
  B --> |Loads| C[scripts/genie.lua]
  C --> |Loads| D[bx/scripts/toolchain.lua]
  C --> |Loads| E[scripts/bgfx.lua]
  C --> |Loads| F[scripts/example-common.lua]

  subgraph "Project Definitions"
    E --> G[bgfxProjectBase()]
    G --> H[kind(), defines(), includedirs(), files()]
    E --> I[bgfxProject()]
  end

  B --> |Generates| J[IDE/Build Projects]
  J --> K[Visual Studio Solution (.sln)]
  J --> L[GNU Makefiles]
  J --> M[Xcode Projects]
```

This pipeline illustrates how the makefile triggers GENie, which loads its configuration scripts. The core functions `bgfxProjectBase()` and `bgfxProject()` define project structure and settings before generating platform-specific project files.

Sources: [makefile:27-46](), [scripts/genie.lua:138-196](), [scripts/bgfx.lua:38-235]()

---

## Build Options and Toggles

`genie.lua` declares multiple `newoption` triggers to customize the build. These options enable or disable features, libraries, and build components. The options are typically passed to GENie as command-line flags.

| Option | Purpose | Effects and Notes |
|--------|---------|-------------------|
| `--with-amalgamated` | Enables amalgamated build to compile bgfx into a single combined source file | Replaces individual `.cpp` files with `src/amalgamated.cpp` in the build, simplifying integration for some platforms or build systems [scripts/genie.lua:9](), [scripts/bgfx.lua:191-210]() |
| `--with-sdl` | Enables SDL2 entry integration | Adds `ENTRY_CONFIG_USE_SDL=1` define, links `SDL2` library, and applies platform-specific SDL2 include/lib paths [scripts/genie.lua:14](), [scripts/bgfx.lua:235]() |
| `--with-glfw` | Enables GLFW entry integration | Adds `ENTRY_CONFIG_USE_GLFW=1` define, links `glfw3` library, and adds macOS-specific CoreVideo framework link options [scripts/genie.lua:19](), [scripts/bgfx.lua:235]() |
| `--with-profiler` | Builds with intrusive profiling enabled | Defines `ENTRY_CONFIG_PROFILER=1` and `BGFX_CONFIG_PROFILER=1` for profiling instrumentation [scripts/genie.lua:24](), [scripts/bgfx.lua:209-214]() |
| `--with-shared-lib` | Build bgfx as a shared library (DLL/so) | Defines `BGFX_SHARED_LIB_BUILD=1` and adjusts linker flags, library dependencies, and build options for shared library targets [scripts/genie.lua:29](), [scripts/bgfx.lua:42-73]() |
| `--with-tools` | Build accompanying tools (shaderc, texturec, geometryc, etc.) | Generates projects for the various tools under `tools/`, using their own Lua scripts [scripts/genie.lua:34](), [scripts/texturec.lua:6-52](), [scripts/texturev.lua:57-177]() |
| `--with-examples` | Build example applications | Generates projects for example executables; control over whether to combine examples into a single executable via `--with-combined-examples` [scripts/genie.lua:44](), [scripts/genie.lua:159-163]() |

These build options let users fine-tune the bgfx build to include only necessary modules, dependencies, and integration points for their application.

Sources: [scripts/genie.lua:8-51](), [scripts/bgfx.lua:191-235](), [scripts/texturec.lua](), [scripts/texturev.lua]()

---

## Platform-Specific Dependency Management

The GENie script `bgfx.lua` encapsulates cross-platform dependency logic, dealing with system libraries, frameworks, include directories, and linker flags. This ensures each platform generates correct projects without manual tweaks.

### Windows (Visual Studio and MinGW)

- Links `gdi32`, `psapi`, and `comdlg32` system libraries required by bgfx [scripts/bgfx.lua:51-55]().
- Includes DirectX headers from bundled `3rdparty/directx-headers` [scripts/bgfx.lua:117-121]().
- For Windows Runtime Store apps (`winstore`), specific linker ignores and metadata handling are applied [scripts/bgfx.lua:128-131]().
- Delay-load flags for `libEGL.dll` and `libGLESv2.dll` for GLES testing on Windows [scripts/bgfx.lua:126-131]().

### Linux

- Links system libraries: `X11`, `GL` (OpenGL), and `pthread` for threading [scripts/bgfx.lua:66-70]().
- Uses `-fPIC` compiler option for shared libraries [scripts/bgfx.lua:62-65]().

### macOS / iOS / tvOS

- Links Core macOS frameworks: `Cocoa`, `IOKit`, `OpenGL`, `QuartzCore`, with weak linking for Metal frameworks (`Metal`, `MetalKit`, etc.) [scripts/bgfx.lua:139-151]().
- Forces compilation as Objective-C++ via `-x objective-c++` build option [scripts/bgfx.lua:140]().
- iOS specific linker frameworks like `UIKit` and `Foundation` are also linked [scripts/bgfx.lua:208-217]().

### Android

- Links `EGL` and `GLESv2` libraries to handle OpenGL ES context creation and rendering [scripts/bgfx.lua:122-126]().

### Raspberry Pi and Others

- Additional system libraries like `bcm_host`, `vcos`, and `vchiq_arm` on Raspberry Pi [scripts/bgfx.lua:185-194]().

### SDL / GLFW Integration

- Based on build options `--with-sdl` or `--with-glfw`, respective defines, include paths, and link libraries are configured to enable compatible entry systems in examples or tools:
  - SDL2: Adds defines and links `SDL2` [scripts/genie.lua:201-207](), [scripts/bgfx.lua:235]().
  - GLFW: Adds defines and links `glfw3` [scripts/genie.lua:251-261]().

### Override File Handling

The build system supports replacing source files with custom platform-specific implementations by overriding files in sibling directories like `bgfx-agc`, `bgfx-gnm`, and `bgfx-nvn` [scripts/bgfx.lua:176-222]().

---

## IDL Interface and Language Binding Generation

bgfx uses an Interface Definition Language (IDL) to specify its public API, from which multiple language bindings and C APIs are autogenerated. GENie provides a special action `idl` to trigger this code generation, handled inside `scripts/genie.lua` [scripts/genie.lua:53-100]().

### IDL Generation Process

- The `idl` newaction executes code that processes `bgfx.idl` with a generator module (`bgfx-codegen`).
- Generates:
  - C99 API headers (`include/bgfx/c99/bgfx.h`)
  - C++ API headers (`include/bgfx/bgfx.h`)
  - Internal inlined implementations (`src/bgfx.idl.inl`)
  - Other supporting headers like defines (`include/bgfx/defines.h`)
- Also generates language bindings for:
  - C# (`bindings/cs/bgfx.cs`)
  - D (`bindings/d/package.d` and `bindings/d/impl.d`)
  - Beef (`bindings/bf/bgfx.bf`)
  - Zig (`bindings/zig/bgfx.zig`)
  - C3 (`bindings/c3/bgfx.c3`)
  - Python (`bindings/py/bgfx.py` and `bindings/py/bgfx.pyi`)
- Generates RST documentation files as well (`docs/bgfx.rst`).

### IDL Dataflow Diagram

```mermaid
graph LR
  A[bgfx.idl] -->|GENie 'idl' action| B[bgfx-codegen module]
  B --> C[include/bgfx/c99/bgfx.h]
  B --> D[include/bgfx/bgfx.h]
  B --> E[src/bgfx.idl.inl]
  B --> F[include/bgfx/defines.h]
  B --> G[bindings/cs/bgfx.cs]
  B --> H[bindings/d/package.d, impl.d]
  B --> I[bindings/bf/bgfx.bf]
  B --> J[bindings/zig/bgfx.zig]
  B --> K[bindings/c3/bgfx.c3]
  B --> L[bindings/py/bgfx.py, pyi]
  B --> M[docs/bgfx.rst]
```

This extensively supports multi-language usage of bgfx through well-maintained autogenerated bindings.

Sources: [scripts/genie.lua:53-100]()

---

## Example and Tool Projects

GENie scripts organize example applications and tools in separate projects.

- Examples depend on common libraries `example-glue` and `example-common` which abstract entry points, utilities, and platform glue [scripts/example-common.lua:6-101]().
- Optionally, examples can be combined into a single executable using the `--with-combined-examples` option [scripts/genie.lua:159-163]().
- Tools like `shaderc`, `texturec`, and `texturev` have dedicated GENie Lua scripts for their project setup, dependencies, includes, and special link flags [scripts/texturec.lua](), [scripts/texturev.lua]().
- The tools often link the `bgfx` library along with `bimg` decoding and other dependencies.

Sources: [scripts/genie.lua:159-163](), [scripts/example-common.lua](), [scripts/texturec.lua](), [scripts/texturev.lua]()

---

## Build Workflow Integration and Continuous Integration (CI)

The project uses GitHub Actions workflows (`.github/workflows/main.yml`) to build and verify the bgfx project across multiple platforms and configurations.

### Typical CI Workflow Steps

1. Checkout `bgfx`, `bx`, and `bimg` source repositories.
2. Prepare environment (e.g., install build tools, setup MSBuild or MSYS2).
3. Run GENie with selected options such as `--with-tools`, `--with-combined-examples`, and `--with-shared-lib` to generate projects.
4. Build the generated projects using native build tools:
   - Visual Studio builds (`vs2022` config) on Windows.
   - Make builds with GCC/Clang on Linux and macOS.
   - Builds for Android ARM/ARM64 using NDK.
5. Run version checks on compiled tools (`geometryc`, `shaderc`, `texturec`) to verify successful build.

### CI Platform and Configuration Matrix Examples

| Platform | Build Tool | Configurations | GENie Options |
|----------|------------|----------------|---------------|
| Windows (MSVC) | MSBuild (Visual Studio 2022) | Debug/Release, x64 | `--with-tools --with-combined-examples --with-shared-lib vs2022` |
| Windows (MinGW) | Make/MSYS2 | Release64 | e.g. `mingw-gcc`, `mingw-clang` |
| Linux | Make (GCC/Clang) | Debug64, Release64 | `--with-tools --with-combined-examples --with-shared-lib linux-gcc` |
| macOS | Make/Xcode | Debug/Release arm64 | `--with-tools --with-combined-examples --with-shared-lib osx-arm64` |
| Android | Make | ARM, ARM64 | `--with-combined-examples` |

This rigorous multi-platform build testing ensures scripts and configurations are always up to date and functional.

Sources: [.github/workflows/main.yml:1-202](), [makefile:38-132]()

---

# Summary Tables: Key GENie Options and Platform Flags

| Option                 | Defines Added                          | Libraries (Example)                  | Notes                      |
|------------------------|--------------------------------------|-----------------------------------|----------------------------|
| `--with-amalgamated`   | None (changes source files included) | None                              | Use `amalgamated.cpp`       |
| `--with-sdl`           | `ENTRY_CONFIG_USE_SDL=1`              | `SDL2`                           | Adds SDL2 includes/libs    |
| `--with-glfw`          | `ENTRY_CONFIG_USE_GLFW=1`             | `glfw3`                          | Adds GLFW includes/libs    |
| `--with-profiler`      | `ENTRY_CONFIG_PROFILER=1`, `BGFX_CONFIG_PROFILER=1` | None                         | Enable profiling instrumentation |
| `--with-shared-lib`    | `BGFX_SHARED_LIB_BUILD=1`              | Varies (e.g. `gdi32`, `psapi`)  | Build as DLL/shared lib    |
| `--with-tools`         | None                                 | `bimg_decode`, `bimg`, `bgfx`   | Build bgfx tool executables |

---

This page provides a comprehensive explanation of bgfx's GENie project configuration system, covering key scripts, build options, platform integration, IDL code generation, and CI workflows. By leveraging GENie's Lua-based configuration, bgfx supports flexible, cross-platform build environments delivering consistent APIs and tools.

---

Sources:  
- [makefile:27-46,38-52,59-132]()  
- [scripts/genie.lua:1-196]()  
- [scripts/bgfx.lua:1-235]()  
- [scripts/example-common.lua:1-101]()  
- [scripts/texturec.lua:1-52]()  
- [scripts/texturev.lua:1-177]()  
- [.github/workflows/main.yml:1-202]()

---

# Page: Shader and Asset Build Pipeline

# Shader and Asset Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/01-cubes/makefile
- examples/02-metaballs/makefile
- examples/03-raymarch/makefile
- examples/04-mesh/makefile
- examples/05-instancing/makefile
- examples/06-bump/makefile
- examples/07-callback/makefile
- examples/08-update/makefile
- examples/09-hdr/makefile
- examples/17-drawstress/makefile
- examples/47-pixelformats/makefile
- examples/47-pixelformats/pixelformats.cpp
- examples/47-pixelformats/screenshot.png
- examples/assets/meshes/meshes.ninja
- examples/assets/textures/texture-alpha-test.png
- examples/assets/textures/texture-compression-test.png
- examples/assets/textures/texture-uv-filtering-test.png
- examples/assets/textures/textures.ninja
- examples/common/debugdraw/makefile
- examples/common/font/makefile
- examples/common/imgui/makefile
- examples/common/nanovg/makefile
- examples/common/ps/makefile
- examples/makefile
- examples/runtime/shaders/metal/fs_callback.bin
- examples/runtime/shaders/metal/fs_wf_mesh.bin
- examples/runtime/shaders/metal/fs_wf_wireframe.bin
- examples/runtime/textures/pf_alpha_test.dds
- examples/runtime/textures/pf_uv_filtering_test.dds
- examples/runtime/textures/texture_compression_rgba8.dds
- scripts/build.ninja
- scripts/shader-embeded.mk
- scripts/shader.mk
- scripts/tools.mk
- src/makefile
- tools/geometryv/fs_mesh.sc
- tools/geometryv/makefile
- tools/geometryv/varying.def.sc
- tools/geometryv/vs_mesh.sc
- tools/shaderc/shaderc_dxil.cpp
- tools/shaderc/shaderc_wgsl.cpp
- tools/texturev/makefile

</details>



The bgfx shader and asset build pipeline is a cross-platform system for compiling hardware-agnostic shader source files (`.sc`) into platform-specific binaries consumable by the library and examples. This pipeline uses a series of `makefile` rules, invoking the `shaderc` compiler tool, to automate multi-API shader generation and embed compiled shader binaries as C++ headers for runtime inclusion.

---

## Shader Compilation Orchestration

The central makefile defining the shader build flow is `scripts/shader.mk`. It abstracts multi-target shader compilation by mapping numeric `TARGET` values to specific rendering backends and configuring compilation flags accordingly.

### Target Selection and Flags

The makefile supports the following targets, each designating a graphics API and shader language:

| TARGET | Platform / API             | Notes                      |
|--------|---------------------------|----------------------------|
| 0      | DXIL (Direct3D 12)        | Shader Model 6_0           |
| 1      | DXBC (Direct3D 11)        | Shader Model 5_0           |
| 3      | ESSL (OpenGL ES for Android)| ES 3.0 / 3.1 Compute       |
| 4      | GLSL (Linux desktop GL)   | OpenGL 4.3                 |
| 5      | Metal (macOS/iOS)         | Metal Shading Language     |
| 6      | PSSL (PlayStation Shader Language) | Orbis platform              |
| 7      | SPIR-V (Vulkan)           | Vulkan intermediate language |
| 8      | WGSL (WebGPU)             | WebGPU shading language    |

Each platform selects shader profiles and optimization levels via `shaderc` flags set in `scripts/shader.mk`. These flags specify platform, profile, and compiler optimization level for vertex (`vs_`), fragment (`fs_`), and compute (`cs_`) shaders [[scripts/shader.mk:14-103]]().

---

### Data Flow and Build Process

1. **Source Shader Files:** The pipeline processes vertex (`vs_*.sc`), fragment (`fs_*.sc`), and compute (`cs_*.sc`) shader source files located typically under `shaders/` directories.

2. **Dependency Generation:** For each source, `shaderc` is invoked with `--depends` to create `.bin.d` (dependency) files. This facilitates incremental builds by tracking included shader header dependencies [[scripts/shader.mk:121-127]]().

3. **Binary Compilation:** The core compilation produces `.bin` binary shader blobs for the selected platform. These binaries are copied into runtime-accessible directories (e.g., `runtime/shaders/dxbc`) [[scripts/shader.mk:141-155]]().

4. **Build Targets:** The main `all` rule triggers building for all shader files per selected target. Cleaning and rebuilding targets is supported to manage incremental updates [[scripts/shader.mk:15-50]]().

---

### Shader Build Pipeline Flow Diagram

This diagram illustrates the key stages from shader source to platform-specific binary artifacts, showing integration between makefiles and the compiler.

```mermaid
graph TD
    subgraph "SourceSpace"
        SC["shader.sc (bgfx Shader Source)"]
        SH["bgfx_shader.sh (Shader Header)"]
        VARY["varying.def.sc (Interface Definitions)"]
    end

    subgraph "BuildSystem (scripts/shader.mk)"
        MK["make TARGET=N"]
        DEP["Dependency Generator (.bin.d)"]
    end

    subgraph "Compiler (shaderc)"
        SC_EXEC["shaderc --type [vs/fs/cs] --platform [N] -p [Profile]"]
    end

    subgraph "OutputSpace"
        DXBC["DXBC (D3D11) .bin"]
        DXIL["DXIL (D3D12) .bin"]
        SPIRV["SPIR-V (Vulkan) .bin"]
        MSL["Metal (macOS/iOS) .bin"]
        GLSL["GLSL/ESSL (OpenGL) .bin"]
    end

    SC --> MK
    SH -.-> SC
    VARY -.-> SC
    MK --> DEP
    MK --> SC_EXEC
    SC_EXEC --> DXBC
    SC_EXEC --> DXIL
    SC_EXEC --> SPIRV
    SC_EXEC --> MSL
    SC_EXEC --> GLSL
```

Sources: [scripts/shader.mk:14-103](), [scripts/shader.mk:141-155](), [scripts/tools.mk:10-31]()

---

## Embedded Shader Headers

In addition to compiling standalone binaries, bgfx supports *embedding* shader binaries as C++ headers containing static byte arrays. This enables runtime shader loading without external files, critical for situations like embedded systems and simplifying distribution.

---

### Implementation Details: `scripts/shader-embeded.mk`

The embedding pipeline is governed by `scripts/shader-embeded.mk`. It iterates over all vertex, fragment, and compute shaders (`vs_*.sc`, `fs_*.sc`, `cs_*.sc`), invoking `shaderc` multiple times per shader to generate platform-specific compiled bytecode. Each compiled binary is transformed into a C header via the `--bin2c` option, which declares a `const uint8_t` array for the binary data [[scripts/shader-embeded.mk:1-92]]().

These header sections for multiple APIs are concatenated into a single `.bin.h` file per shader source. Unique suffixes like `_glsl`, `_dxbc`, `_mtl` are appended to identifier names so that the final header exposes all supported backends side-by-side.

This header can then be included in source code and used at runtime to select the appropriate shader binary for the running platform.

---

### Automation in the bgfx Core: `src/makefile`

Within the core `src/makefile`, embedded shader headers for key library shaders are explicitly enumerated, including `vs_debugfont.sc`, `fs_debugfont.sc`, `cs_mipgen_pow2.sc`, and several others. These are built using reusable macros (`shader-embedded` and `shader-embedded-compute`) that encapsulate the multi-platform compilation and embedding steps [[src/makefile:11-126]]().

---

### Embedded Shader Entity Mapping Diagram

This diagram relates the abstract concept of an "embedded shader" to the concrete code entities and files produced in the build process.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SRC["Shader Source (.sc)"]
        HEADER["C++ Binary Header (.bin.h)"]
        RUNTIME["Runtime Shader Loading"]
    end

    subgraph "CodeEntitySpace"
        SC_FILE["vs_debugfont.sc"]
        BIN_H_FILE["vs_debugfont.bin.h"]
        GLSL_ARR["vs_debugfont_glsl[]"]
        DXBC_ARR["vs_debugfont_dxbc[]"]
        ESSL_ARR["vs_debugfont_essl[]"]
    end

    SRC --> SC_FILE
    SC_FILE -- "shaderc --bin2c" --> BIN_H_FILE
    BIN_H_FILE -- "Contains" --> GLSL_ARR
    BIN_H_FILE -- "Contains" --> DXBC_ARR
    BIN_H_FILE -- "Contains" --> ESSL_ARR
    RUNTIME -- "bgfx::createShader API" --> GLSL_ARR
```

Sources: [scripts/shader-embeded.mk:1-91](), [src/makefile:11-126]()

---

## Shader Library Headers

bgfx shaders rely on several shared include headers to enable cross-platform compatibility and maintainability of shader code.

| Header File       | Purpose                                                   | Notable Macros and Functions                                |
|-------------------|-----------------------------------------------------------|-------------------------------------------------------------|
| `bgfx_shader.sh`  | Core shader abstraction layer across APIs                 | `EARLY_DEPTH_STENCIL`, `ARRAY_BEGIN`, texture functions    |
| `bgfx_compute.sh` | Compute shader utility extensions                          | `NUM_THREADS`, `BUFFER_RW`, `atomicFetchAndAdd`             |
| `shaderlib.sh`    | Common math and encoding utilities                         | `toLinear`, `decodeNormalOctahedron`, `convertRGB2Yuv`      |

These headers define macros and compatibility layers that unify syntax and semantics across GLSL, HLSL, Metal, SPIR-V, and WGSL. For example, `bgfx_shader.sh` provides compatible abstractions for texture sampling and built-in functions like derivatives and `inversesqrt` [[src/bgfx_shader.sh:50-65]](), [[src/bgfx_shader.sh:195-245]]().

---

## Asset Build Integration and Usage

Local example builds integrate shader rules by including `scripts/shader-embeded.mk` in their `makefile`s to generate the embedded shader headers required for runtime. Examples like ImGui and Font demonstrate this usage with such includes [[examples/common/imgui/makefile:6]](), [[examples/common/font/makefile:6]]().

Additionally, texture and geometry assets use their own dedicated build rules via Ninja files and tools like `texturec` and `geometryc`, but are conceptually parallel pipelines to the shader system, dealing with conversion and optimization of assets for runtime consumption [[examples/assets/textures/textures.ninja]](), [[scripts/build.ninja]]().

---

### Build Command Summary

- **Build shaders for a target**:  
  `make TARGET=<target number> all` inside shader directory compiles all shaders for that API [[scripts/shader.mk:14-36]]().
  
- **Clean shader outputs**:  
  `make TARGET=<target number> clean` removes binaries for that target [[scripts/shader.mk:39-47]]().
  
- **Build embedded shader headers**:  
  Run `make` or `make all` in the appropriate shader directories (e.g., `src/`, example subdirectories) to generate `.bin.h` files [[scripts/shader-embeded.mk:15-84]](), [[src/makefile:31-126]]().

---

# Summary Diagram: Pipeline Overview Connecting Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguage"
        USER["Developer"]
        SH_SRC["Shader Source (.sc)"]
        EMBEDDED["Embedded Shaders (.bin.h)"]
        RUN_TIME["Runtime Shader Usage"]
    end

    subgraph "BuildSystem"
        SH_MK["scripts/shader.mk"]
        SE_MK["scripts/shader-embeded.mk"]
        SRC_MK["src/makefile"]
        TOOL["shaderc"]
    end

    subgraph "OutputArtifacts"
        BIN["Platform Binaries (.bin)"]
        BIN_H["Embedded Headers (.bin.h)"]
    end

    USER --> SH_SRC
    SH_SRC --> SH_MK
    SH_MK --> TOOL
    TOOL --> BIN
    BIN --> RUN_TIME
    SH_SRC --> SE_MK
    SE_MK --> TOOL
    TOOL --> BIN_H
    BIN_H --> SRC_MK
    SRC_MK --> RUN_TIME
```

Sources: [scripts/shader.mk](), [scripts/shader-embeded.mk](), [src/makefile](), [scripts/tools.mk]()

---

This layered system abstracts away multi-language shader compilation complexities from developers and embeds runtime-ready shader code within the bgfx library and examples, facilitating cross-platform graphical development.

# Sources

- `scripts/shader.mk:1-185`  
- `scripts/shader-embeded.mk:1-92`  
- `src/makefile:1-126`  
- `scripts/tools.mk:1-34`  
- `examples/common/imgui/makefile:6`  
- `examples/common/font/makefile:6`  
- `examples/assets/textures/textures.ninja:1-35`  
- `scripts/build.ninja:1-101`

---

# Page: Tools

# Tools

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
- docs/build.rst
- docs/examples.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/29-debugdraw/debugdraw.cpp
- examples/32-particles/particles.cpp
- examples/36-sky/sky.cpp
- examples/common/args.h
- examples/common/bgfx_utils.cpp
- examples/common/bgfx_utils.h
- examples/common/debugdraw/debugdraw.cpp
- examples/common/debugdraw/debugdraw.h
- examples/common/ps/particle_system.cpp
- examples/common/ps/particle_system.h
- makefile
- tools/geometryc/geometryc.cpp
- tools/geometryv/geometryv.cpp
- tools/texturev/texturev.cpp

</details>



This page provides an overview of the tools included with the bgfx rendering library. These tools facilitate the compilation, processing, and debugging of shaders, textures, and geometry assets, enabling efficient content preparation tailored to bgfx’s runtime environment.

## Overview

The bgfx toolchain comprises several command-line and GUI utilities designed to convert source assets into optimized, platform-specific binary formats consumable by bgfx applications. The primary tools are:

- **Shader Compiler (`shaderc`)**: Translates high-level shader source code (GLSL, HLSL, Metal) into backend-specific shader binary formats, handling preprocessors, varying definitions, and cross-compilation.

- **Texture Tools (`texturec`, `texturev`)**: `texturec` converts image assets to optimized GPU-ready texture formats, including signed distance fields and special HDR encodings. `texturev` is an interactive viewer for inspecting textures, supporting cube maps, 3D textures, and various pixel formats.

- **Geometry Tools (`geometryc`, `geometryv`)**: `geometryc` imports 3D model formats like OBJ and glTF, applies optimizations like vertex cache reordering, coordinate system conversion, compression, and outputs a custom binary mesh format. `geometryv` serves as a viewer for compiled geometry data.

These tools collectively enable a streamlined content pipeline: source assets → optimized binary blobs → bgfx runtime.

```mermaid
flowchart LR
    subgraph "Source Assets"
        GLSL["GLSL Shaders"]
        HLSL["HLSL Shaders"]
        Metal["Metal Shaders"]
        Images["Image Files"]
        Models["3D Models"]
    end

    subgraph "bgfx Tools"
        ShaderC["shaderc\nShader Compiler"]
        TextureC["texturec\nTexture Compiler"]
        TextureV["texturev\nTexture Viewer"]
        GeometryC["geometryc\nGeometry Compiler"]
        GeometryV["geometryv\nGeometry Viewer"]
    end

    subgraph "Binary Assets"
        BinShaders["Binary Shaders"]
        BinTextures["Binary Textures"]
        BinGeometry["Binary Geometry"]
    end

    subgraph "Application"
        bgfxApp["bgfx Application"]
    end

    GLSL --> ShaderC
    HLSL --> ShaderC
    Metal --> ShaderC
    ShaderC --> BinShaders

    Images --> TextureC
    TextureC --> BinTextures
    BinTextures --> TextureV

    Models --> GeometryC
    GeometryC --> BinGeometry
    BinGeometry --> GeometryV

    BinShaders --> bgfxApp
    BinTextures --> bgfxApp
    BinGeometry --> bgfxApp
```

Sources: [tools/shaderc/shaderc.cpp:17-23](), [tools/texturev/texturev.cpp:53-54](), [tools/geometryc/geometryc.cpp:23-24]()

---

## Shader Compiler (`shaderc`)

The `shaderc` tool compiles shader source files written in GLSL, HLSL, or Metal Shading Language, into platform-specific binary shader programs compatible with bgfx’s runtime. It incorporates unified preprocessing and handles varying configuration, backend-specific compilation paths, and binary output formatting.

### High-Level Architecture

```mermaid
flowchart TD
    InputShaders["Input Shader Files (GLSL/HLSL/Metal)"] --> Preprocessor["Preprocessor (pp.h)"]
    Preprocessor --> ShaderCompiler["Shader Compiler Logic\n(tools/shaderc/shaderc.cpp)"]

    subgraph Backends
        HLSLCompiler["HLSL Backend\n(tools/shaderc/shaderc_hlsl.cpp)"]
        GLSLCompiler["GLSL Backend\n(tools/shaderc/shaderc_glsl.cpp)"]
        SPIRVGenerator["SPIR-V Backend\n(tools/shaderc/shaderc_spirv.cpp)"]
        MetalCompiler["Metal Backend\n(tools/shaderc/shaderc_metal.cpp)"]
    end

    ShaderCompiler --> |"select by target platform"| HLSLCompiler
    ShaderCompiler --> |"select by target platform"| GLSLCompiler
    ShaderCompiler --> |"select by target platform"| SPIRVGenerator
    ShaderCompiler --> |"select by target platform"| MetalCompiler

    HLSLCompiler --> BinaryOutput["Compiled Shader Binary"]
    GLSLCompiler --> BinaryOutput
    SPIRVGenerator --> BinaryOutput
    MetalCompiler --> BinaryOutput

    BinaryOutput --> BgfxShaderHandle["bgfx::ShaderHandle compatible binary"]
```

The shaderc tool supports producing binaries for a variety of profile targets, including Direct3D bytecode (DXBC, DXIL), SPIR-V, Metal Shading Language (MSL), and GLSL/ESSL variants. It acts as a critical part of bgfx’s cross-platform shader abstraction.

For in-depth coverage, see [Shader Compiler (shaderc)](#4.1).

#### Supported Shader Profiles Example

| Language | Profiles & Versions          | Description                   |
|----------|-----------------------------|-------------------------------|
| ESSL     | `300_es`, `310_es`, `320_es` | OpenGL ES Shading Language    |
| HLSL     | `s_4_0`, `s_5_0`            | High-Level Shading Language    |
| DXIL     | `s_6_0` to `s_6_9`          | DirectX Intermediate Language  |
| Metal    | `metal`, `metal20-11`, etc. | Apple Metal Shading Language   |
| SPIR-V   | `spirv`, `spirv15-12`, etc. | SPIR-V Intermediate Representation |

Sources: [tools/shaderc/shaderc.cpp:6-11](), [tools/shaderc/shaderc.cpp:117-159](), [tools/shaderc/shaderc_hlsl.cpp:32-73](), [tools/shaderc/shaderc_glsl.cpp:28-29](), [tools/shaderc/shaderc_spirv.cpp:66-67]()

---

## Texture Tools (`texturec`, `texturev`)

### Texture Compiler (`texturec`)

`texturec` converts image files into optimized texture formats best-suited for GPU usage. It supports:

- Conversion to multiple compressed/uncompressed formats,
- Generation of mipmaps,
- Signed Distance Field (SDF) and Multi-channel SDF (MSDF) rendering,
- HDR formats and exposure control.

The output is a binary representation optimized for fast runtime loading.

### Texture Viewer (`texturev`)

`texturev` is an interactive graphical tool built on bgfx that allows inspection of texture assets. It supports:

- Viewing standard 2D textures, cube maps, 3D textures, and texture arrays,
- HDR exposure adjustment,
- Channel masking (R, G, B, A),
- Different geometry representations (quad, cross, hexagon),
- Embedded viewer shaders specific to texture type.

Keyboard bindings expose user controls to navigate and modify the viewing experience.

#### Key Viewer Commands (from input binding definitions)

| Keys               | Action                            | Code Reference                    |
|--------------------|---------------------------------|---------------------------------|
| `1`                | Zoom fit / reset zoom to 1.0    | `s_bindingApp` [tools/texturev/texturev.cpp:156-179]() |
| `0`                | Reset all view parameters        | `s_resetCmd` [tools/texturev/texturev.cpp:145-152]()   |
| `+`/`-`            | Zoom in/out                     | `s_bindingApp` [tools/texturev/texturev.cpp:177-178]() |
| `R`, `G`, `B`, `A` | Toggle red/green/blue/alpha channels | `s_bindingApp` [tools/texturev/texturev.cpp:186-189]() |
| `Space`            | Toggle geometry shape (Quad/Cross/Hex) | `s_bindingView` [tools/texturev/texturev.cpp:215-216]()|

For complete details, see [Texture Tools](#4.2).

Sources: [tools/texturev/texturev.cpp:53-218]()

---

## Geometry Tools (`geometryc`, `geometryv`)

The geometry toolset provides conversion and inspection for 3D model data.

### Geometry Compiler (`geometryc`)

- Imports 3D model formats such as OBJ and glTF,
- Converts and optimizes geometry for bgfx consumption,
- Implements vertex cache optimization using `meshoptimizer`,
- Supports vertex fetch optimization and vertex/index buffer compression,
- Can convert coordinate system conventions using user-specified mappings (e.g., right-handed/up-y, left-handed/up-z),
- Outputs a chunked binary mesh format for runtime loading.

##### Optimization Functions Excerpts

- Reorder indices for vertex cache saving with `meshopt_optimizeVertexCache`.  
- Optimize vertex fetch order with `meshopt_optimizeVertexFetch`.  
- Compression of vertex and index buffers using `meshopt_encodeVertexBuffer` and `meshopt_encodeIndexBuffer`.

##### Binary Geometry Chunk Types

| Chunk Name         | FourCC Code    | Purpose                     |
|--------------------|---------------|-----------------------------|
| Vertex Buffer      | `'VB  '`      | Raw vertex data             |
| Compressed VB      | `'VBC '`      | Compressed vertex buffer    |
| Index Buffer       | `'IB  '`      | Raw index data              |
| Compressed IB      | `'IBC '`      | Compressed index data       |
| Primitive          | `'PRI '`      | Primitive mesh/group header |

Coordinate system conversion and handedness are handled by mappings like `"lh-up+y"`, `"rh-up+z"`, etc.

### Geometry Viewer (`geometryv`)

Displays compiled binary geometry files interactively, allowing inspection of mesh groups, vertex layouts, and topology.

For full technical coverage, see [Geometry Tools](#4.3).

Sources: [tools/geometryc/geometryc.cpp:133-139](), [tools/geometryc/geometryc.cpp:154-158](), [tools/geometryc/geometryc.cpp:160-232]()

---

## Integration into Build System and Loading Assets

### Building Tools

These tools are built along with the bgfx library when the tools project is enabled during GENie project generation. The build system compiles `shaderc`, `texturec`, and `geometryc` executables for your platform and configuration.

```mermaid
flowchart TD
    GENie["GENie Build System\n(scripts and configuration)"] --> ProjectGen["Project Generation"]
    ProjectGen --> Compile["Compiler / Build System\n(MSVC / Make / Ninja)"]

    Compile --> ShaderCBin["shaderc executable"]
    Compile --> TextureCBin["texturec executable"]
    Compile --> GeometryCBin["geometryc executable"]
```

Sources: [makefile:27-51](), [tools/shaderc/shaderc.cpp:6-11]()

### Loading Compiled Assets at Runtime

Utility functions found in the `examples/common/bgfx_utils.cpp` provide examples of loading compiled binary assets:

- **Shaders**: The utility function `loadShader()` loads binary shader files and creates `bgfx::ShaderHandle`s according to the current renderer backend. It looks in platform-specific subfolders like `shaders/dxbc` or `shaders/spirv`.  
- **Programs**: `loadProgram()` loads paired vertex and fragment shaders to create a `bgfx::ProgramHandle`.  
- **Textures**: `loadTexture()` parses image data and creates the appropriate `bgfx::TextureHandle`, including support for cube maps and 3D textures.

```cpp
// Loads shader from platform-specific folder and creates shader handle.
bgfx::ShaderHandle loadShader(const bx::StringView& _name);

// Loads vertex and fragment shaders and creates program.
bgfx::ProgramHandle loadProgram(const bx::StringView& _vsName, const bx::StringView& _fsName);

// Loads a texture file and creates texture handle.
bgfx::TextureHandle loadTexture(bx::FileReaderI* _reader, const bx::FilePath& _filePath, uint64_t _flags, uint8_t _skip, bgfx::TextureInfo* _info, bimg::Orientation::Enum* _orientation, bx::Error* _err);
```

These helper APIs simplify asset management by abstracting file loading and format detection.

Sources: [examples/common/bgfx_utils.cpp:99-248]()

---

# Summary

The bgfx tools provide a comprehensive pipeline for shader, texture, and geometry processing:

- `shaderc` compiles cross-platform shaders to backend-specific binaries.
- `texturec` compiles images to GPU-ready textures; `texturev` lets you preview these textures.
- `geometryc` compiles and optimizes 3D model data; `geometryv` provides a viewer for compiled meshes.

They are integrated into the build system by GENie and have corresponding utility loading code in examples for runtime use.

You can explore these tools in more depth on their dedicated child pages:

- [Shader Compiler (shaderc)](#4.1)
- [Texture Tools](#4.2)
- [Geometry Tools](#4.3)

Sources:  
[tools/shaderc/shaderc.cpp]()  
[tools/shaderc/shaderc_hlsl.cpp]()  
[tools/shaderc/shaderc_glsl.cpp]()  
[tools/shaderc/shaderc_spirv.cpp]()  
[tools/shaderc/shaderc_metal.cpp]()  
[tools/texturev/texturev.cpp]()  
[tools/geometryc/geometryc.cpp]()  
[examples/common/bgfx_utils.cpp]()  
[makefile]()

---

# Page: Shader Compiler (shaderc)

# Shader Compiler (shaderc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/31-rsm/fs_rsm_combine.sc
- examples/31-rsm/fs_rsm_lbuffer.sc
- examples/31-rsm/vs_rsm_lbuffer.sc
- examples/common/common.sh
- examples/common/shaderlib.sh
- examples/runtime/shaders/essl/fs_rsm_combine.bin
- examples/runtime/shaders/glsl/fs_rsm_combine.bin
- examples/runtime/shaders/metal/fs_callback.bin
- examples/runtime/shaders/metal/fs_wf_mesh.bin
- examples/runtime/shaders/metal/fs_wf_wireframe.bin
- scripts/shader-embeded.mk
- scripts/shader.mk
- scripts/shaderc.lua
- scripts/tools.mk
- src/bgfx_compute.sh
- src/bgfx_shader.sh
- src/makefile
- tools/shaderc/shaderc.cpp
- tools/shaderc/shaderc.h
- tools/shaderc/shaderc_dxil.cpp
- tools/shaderc/shaderc_glsl.cpp
- tools/shaderc/shaderc_hlsl.cpp
- tools/shaderc/shaderc_metal.cpp
- tools/shaderc/shaderc_pssl.cpp
- tools/shaderc/shaderc_spirv.cpp
- tools/shaderc/shaderc_wgsl.cpp

</details>



The BGFX Shader Compiler (`shaderc`) is a command-line tool that compiles shader source code authored in several shading languages—including GLSL, HLSL, and Metal—into optimized, platform-specific binary shader files. These compiled shaders integrate seamlessly with BGFX at runtime. The `shaderc` pipeline encompasses preprocessing, parsing, language-specific compilation, optimization, reflection extraction, and output formatting to accommodate the diverse shader targets BGFX supports.

## Overview of Shader Compilation Pipeline

The `shaderc` pipeline translates source shader code into binary shader blobs compatible with the target platform's rendering backend. It supports vertex, fragment, and compute shader types and handles a wide variety of target profiles.

At a high level, the pipeline consists of:

- **Input Processing**: Raw shader source files (e.g., `.sc`) and varying definitions (`varying.def.sc`) are loaded and processed.
- **Preprocessing**: The `fpp` preprocessor manages macros, file includes, and conditional compilation.
- **Backend-Specific Compilation**: The preprocessed code is passed to one of several backends, each handling compilation to target formats such as SPIR-V, DXBC, DXIL, MSL, WGSL, or PSSL.
- **Reflection**: Metadata about uniforms, samplers, and input semantics is extracted to aid runtime resource binding.
- **Binary Output**: A BGFX-specific binary format encapsulates the compiled shader bytecode along with reflection and shader metadata.

```mermaid
flowchart TD
    subgraph "Input Processing"
        source["Source (.sc)"]
        varying["varying.def.sc"]
        cmd["bx::CommandLine"]
    end

    subgraph "Preprocessing [fpp.h]"
        fpp["fppPreprocess"]
        cmd --> fpp
        source --> fpp
        varying --> fpp
    end

    subgraph "Backends"
        direction TB
        spirv_path["shaderc_spirv.cpp"]
        hlsl_path["shaderc_hlsl.cpp"]
        glsl_path["shaderc_glsl.cpp"]
        metal_path["shaderc_metal.cpp"]
        pssl_path["shaderc_pssl.cpp"]
        wgsl_path["shaderc_wgsl.cpp"]
        dxil_path["shaderc_dxil.cpp"]
    end

    subgraph "Third Party Core"
        glslang["glslang::TShader"]
        spv_cross["spirv_cross::Compiler*"]
        d3d_comp["D3DCompile DLL / d3d4linux"]
        tint["tint::api (WGSL)"]
    end

    fpp --> spirv_path
    fpp --> hlsl_path
    fpp --> glsl_path
    fpp --> metal_path
    fpp --> pssl_path
    fpp --> wgsl_path
    fpp --> dxil_path

    spirv_path --> glslang
    glslang --> spv_cross
    spirv_path --> tint
    hlsl_path --> d3d_comp

    subgraph "Output"
        bin["BGFX Shader Binary"]
        reflect["Uniform/Sampler Reflection"]
    end

    spv_cross --> reflect
    d3d_comp --> reflect
    reflect --> bin
```

Sources:  
[tools/shaderc/shaderc.cpp:1-226](), [tools/shaderc/shaderc_spirv.cpp:1-194](), [tools/shaderc/shaderc_hlsl.cpp:1-230](), [tools/shaderc/shaderc.cpp:1023-1104](), [scripts/shaderc.lua:1-149]()

---

## Key Components and Data Structures

The shader compiler internally represents shaders, languages, and profiles with specific code entities. Below is a diagram relating conceptual constructs to their code implementations.

```mermaid
classDiagram
    class ShadingLang {
        <<enumeration>>
        +ESSL
        +GLSL
        +HLSL
        +Metal
        +PSSL
        +SpirV
        +WGSL
        +Dxil
    }

    class Profile {
        +ShadingLang lang
        +uint32_t id
        +bx::StringLiteral name
    }

    class Uniform {
        +std::string name
        +UniformType type
        +uint8_t num
        +uint16_t regIndex
        +uint16_t regCount
        +uint8_t texComponent
        +uint8_t texDimension
        +uint16_t texFormat
    }

    class Options {
        +char shaderType
        +std::string platform
        +std::string profile
        +std::string inputFilePath
        +std::string outputFilePath
        +std::vector<std::string> includeDirs
        +std::vector<std::string> defines
        +bool disasm
        +bool raw
        +bool preprocessOnly
        +bool depends
        +bool debugInformation
        +bool optimize
        +uint32_t optimizationLevel
    }

    ShadingLang <|-- Profile
    Profile --> Options : selected_by
    Options --> Uniform : collects_reflection
```

Sources:  
[tools/shaderc/shaderc.cpp:28-43](), [tools/shaderc/shaderc.cpp:117-159](), [tools/shaderc/shaderc.h:109-130,150-184]()

---

## Supported Shader Languages and Profiles

`shaderc` supports a diverse set of shading languages mapped to internal enums and profiles for flexible targeting:

| Language | Internal Enum (`ShadingLang`) | Examples of Supported Profiles | Profile ID Range |
|----------|-------------------------------|-------------------------------|------------------|
| ESSL     | `ESSL`                        | `300_es`, `310_es`, `320_es`  | 300–320          |
| GLSL     | `GLSL`                        | `330`, `400`, `410`, `420`, `430`, `440` | 330–440          |
| HLSL     | `HLSL`                        | `s_4_0`, `s_5_0`              | 400, 500         |
| Metal    | `Metal`                       | `metal`, `metal10-10` ... `metal31-14` | 1000–3114        |
| PSSL     | `PSSL`                        | `pssl`                        | 1000             |
| SPIR-V   | `SpirV`                      | `spirv`, `spirv10-10` ... `spirv16-13` | 1010–1613        |
| WGSL     | `WGSL`                        | `wgsl`                        | 1010             |
| DXIL     | `Dxil`                        | `s_6_0` ... `s_6_9`           | 600–690          |

These profiles govern compiler behavior regarding language versions and target capabilities.

Sources:  
[tools/shaderc/shaderc.cpp:28-43](), [tools/shaderc/shaderc.cpp:117-159]()

---

## Shader Compilation Process

### 1. Preprocessing

The shader source goes through the `fpp` preprocessor which handles:

- **Macros and Includes**: Supports `#define`, `#ifdef`, `#include` directives with path resolution relative to include directories.
- **Dependency Output**: Generates `.d` dependency files for build systems, listing included files to support incremental recompilation.

This preprocessing step prepares code for the backend compiler stages while handling references defined in `varying.def.sc`.

Sources:  
[tools/shaderc/shaderc.cpp:700-850](), [tools/shaderc/shaderc.cpp:940-985]()

---

### 2. Language-Specific Compilation Backends

After preprocessing, the shader is dispatched to a backend corresponding to the shader source language and target platform profile.

#### SPIR-V Backend (GLSL/Vulkan/Metal/WGSL)

- Uses the glslang front-end (`glslang::TShader`) to parse the preprocessed GLSL/ESSL into an intermediate AST.
- Converts this AST to SPIR-V binary via `GlslangToSpv`.
- Optionally runs passes to optimize the SPIR-V via `spirv-tools` optimizer.
- Cross-compiles SPIR-V to target shading languages as needed via `spirv-cross`:
  - GLSL, MSL (Metal), HLSL source output for various backends.
- For WGSL (WebGPU Shading Language), `tint` is used to translate SPIR-V to WGSL.
- Extracts reflection data (uniforms, samplers) using SPIR-V reflection interfaces.

Sources:  
[tools/shaderc/shaderc_spirv.cpp:30-194](), [tools/shaderc/shaderc_glsl.cpp:1-242](), [tools/shaderc/shaderc_metal.cpp:1-204](), [scripts/shaderc.lua:6-140]()

#### HLSL Backend (Direct3D 11/12)

- Dynamically loads `D3DCompile` from `D3DCompiler_*.dll` on Windows or uses `d3d4linux` Wine-based DLL shim on Linux/macOS.
- Compiles HLSL source to DXBC bytecode for D3D11 or DXIL bytecode for D3D12.
- Uses reflection APIs to obtain uniform and input layout semantics.
- Applies specific semantic remappings to attributes (e.g., `POSITION`, `TEXCOORD`).
- Can strip debug info or assemble disassembly output if requested.

Sources:  
[tools/shaderc/shaderc_hlsl.cpp:1-230](), [tools/shaderc/shaderc_dxil.cpp](), [tools/shaderc/shaderc_hlsl.cpp:97-188]()

#### Other Backends

- **Metal**: Compiled via SPIR-V cross-compilation with Metal backend, using similar pipeline as SPIR-V.
- **PSSL**: For PlayStation shader language.
- **WGSL**: Uses Tint for WGSL support.
- **DXIL**: Newer DX shader model 6.x targeting.

---

### 3. Reflection and Binary Output

- After compilation, reflection data is extracted and encoded into the BGFX shader binary. This includes:
  - Uniform information (types, register indices, array sizes).
  - Sampler and texture bindings.
  - Input attribute mappings for vertices.
- Binary shader files include a header with magic number and version (e.g., `BGFX_CHUNK_MAGIC_VSH` for vertex shaders).
- The body contains the compiled bytecode or source text (depending on backend) along with embedded reflection metadata.
- This format enables BGFX runtime to bind uniforms and vertex input layouts correctly without additional parsing.

| Shader Binary Header Magic Numbers  | Type            |
|------------------------------------|-----------------|
| `BGFX_CHUNK_MAGIC_VSH`             | Vertex Shader   |
| `BGFX_CHUNK_MAGIC_FSH`             | Fragment Shader |
| `BGFX_CHUNK_MAGIC_CSH`             | Compute Shader  |

Sources:  
[tools/shaderc/shaderc.cpp:16-23](), [tools/shaderc/shaderc.h:109-150]()

---

## Command Line Usage

`shaderc` is used via CLI options to specify input, output, and compilation parameters:

| Option            | Description                                  |
|-------------------|----------------------------------------------|
| `-f <path>`       | Input shader source file path.               |
| `-o <path>`       | Output compiled shader binary file path.    |
| `-i <path>`       | Add directory to include search paths.      |
| `--type <v/f/c>`  | Specify shader type: vertex (v), fragment (f), compute (c). |
| `--platform <str>`| Target platform string (`windows`, `linux`, `osx`, etc.).   |
| `--profile <str>` | Target shader profile/version (e.g., `s_5_0`, `430`, `metal`). |
| `--varyingdef <path>` | Path to `varying.def.sc` file defining input/output varyings. |
| `--optimize`      | Enable shader optimization passes.          |
| `--verbose`       | Print detailed compilation messages.        |
| `--disasm`        | Generate disassembly output alongside binaries. |

This interface enables integration into build systems as part of asset compilation.

Sources:  
[tools/shaderc/shaderc.cpp:1023-1104]()

---

## Varying Interface System

Varyings define the communication interface between shader stages (vertex to fragment). BGFX uses a canonical `varying.def.sc` file format that declares input/output semantics and semantics bindings used across shading languages.

Key points:

- `shaderc` parses `varying.def.sc` to produce backend-specific input/output structures reflecting allowed vertex attribute names (e.g., `a_position`, `a_normal`, `a_texcoord0`) and outputs like `v_color0`.
- This parsing supports attributes with assigned semantics and registers, enabling consistent attribute binding mapping across backends.
- Supported allowed vertex inputs are explicitly listed in the compiler for validation and remapping.
- Varyings enable automatic translation of vertex output to fragment input in compliant shader code.

Sources:  
[tools/shaderc/shaderc.cpp:610-620](), [tools/shaderc/shaderc.cpp:1326-1426]()

---

## Further Details

For a deep dive into the shaderc dependencies, toolchain architecture, and third-party libraries like glslang, spirv-tools, spirv-cross, and tint, see the child page:

- [Shader Toolchain Dependencies](#4.1.1)

This page elaborates on how shaderc integrates and drives the underlying toolchain components during the compilation process.

---

# Summary

The `shaderc` tool in BGFX offers a comprehensive, flexible shader compilation system covering multiple shader languages and platforms. It combines preprocessing, backend compilation with glslang/D3DCompiler/SPIRV-Cross/Tint, reflection extraction, and binary formatting to produce BGFX-ready shader binaries. Its design harmonizes shader authoring with runtime efficiency and cross-platform compatibility.

Sources:  
All citations correspond to the listed source files and line ranges in this document, primarily:  
- tools/shaderc/shaderc.cpp  
- tools/shaderc/shaderc_spirv.cpp  
- tools/shaderc/shaderc_hlsl.cpp  
- tools/shaderc/shaderc_glsl.cpp  
- tools/shaderc/shaderc_metal.cpp  
- tools/shaderc/shaderc.h  
- scripts/shaderc.lua

---

# Page: Shader Toolchain Dependencies

# 4.1.1 Shader Toolchain Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/glslang/SPIRV/GlslangToSpv.cpp
- 3rdparty/glslang/SPIRV/SpvBuilder.cpp
- 3rdparty/glslang/SPIRV/SpvBuilder.h
- 3rdparty/glslang/SPIRV/SpvTools.cpp
- 3rdparty/glslang/SPIRV/doc.cpp
- 3rdparty/glslang/StandAlone/StandAlone.cpp
- 3rdparty/glslang/glslang/CInterface/glslang_c_interface.cpp
- 3rdparty/glslang/glslang/Include/Types.h
- 3rdparty/glslang/glslang/Include/glslang_c_interface.h
- 3rdparty/glslang/glslang/Include/glslang_c_shader_types.h
- 3rdparty/glslang/glslang/Include/intermediate.h
- 3rdparty/glslang/glslang/MachineIndependent/Initialize.cpp
- 3rdparty/glslang/glslang/MachineIndependent/Intermediate.cpp
- 3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp
- 3rdparty/glslang/glslang/MachineIndependent/ShaderLang.cpp
- 3rdparty/glslang/glslang/MachineIndependent/Versions.cpp
- 3rdparty/glslang/glslang/MachineIndependent/Versions.h
- 3rdparty/glslang/glslang/MachineIndependent/iomapper.cpp
- 3rdparty/glslang/glslang/MachineIndependent/linkValidate.cpp
- 3rdparty/glslang/glslang/MachineIndependent/localintermediate.h
- 3rdparty/glslang/glslang/Public/ShaderLang.h
- 3rdparty/spirv-cross/main.cpp
- 3rdparty/spirv-cross/spirv_common.hpp
- 3rdparty/spirv-cross/spirv_cross.cpp
- 3rdparty/spirv-cross/spirv_cross.hpp
- 3rdparty/spirv-cross/spirv_cross_c.cpp
- 3rdparty/spirv-cross/spirv_cross_c.h
- 3rdparty/spirv-cross/spirv_cross_parsed_ir.cpp
- 3rdparty/spirv-cross/spirv_cross_parsed_ir.hpp
- 3rdparty/spirv-cross/spirv_glsl.cpp
- 3rdparty/spirv-cross/spirv_glsl.hpp
- 3rdparty/spirv-cross/spirv_hlsl.cpp
- 3rdparty/spirv-cross/spirv_hlsl.hpp
- 3rdparty/spirv-cross/spirv_msl.cpp
- 3rdparty/spirv-cross/spirv_msl.hpp
- 3rdparty/spirv-cross/spirv_parser.cpp
- 3rdparty/spirv-headers/include/spirv/spir-v.xml
- 3rdparty/spirv-headers/include/spirv/unified1/DebugInfo.h
- 3rdparty/spirv-headers/include/spirv/unified1/NonSemanticShaderDebugInfo.h
- 3rdparty/spirv-headers/include/spirv/unified1/NonSemanticShaderDebugInfo100.h
- 3rdparty/spirv-headers/include/spirv/unified1/OpenCLDebugInfo100.h
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.debuginfo.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.glsl.std.450.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.nonsemantic.shader.debuginfo.100.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.nonsemantic.shader.debuginfo.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.opencl.debuginfo.100.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.opencl.std.100.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.core.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.h
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.hpp11
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.json
- 3rdparty/spirv-tools/include/generated/build-version.inc
- 3rdparty/spirv-tools/include/generated/generators.inc
- 3rdparty/spirv-tools/include/spirv-tools/libspirv.h
- 3rdparty/spirv-tools/include/spirv-tools/optimizer.hpp
- 3rdparty/spirv-tools/source/opt/folding_rules.cpp
- 3rdparty/spirv-tools/source/opt/optimizer.cpp
- 3rdparty/spirv-tools/source/opt/passes.h
- 3rdparty/spirv-tools/source/val/validate_annotation.cpp
- 3rdparty/spirv-tools/source/val/validate_builtins.cpp
- 3rdparty/spirv-tools/source/val/validate_cfg.cpp
- 3rdparty/spirv-tools/source/val/validate_decorations.cpp
- 3rdparty/spirv-tools/source/val/validate_extensions.cpp
- 3rdparty/spirv-tools/source/val/validate_image.cpp
- 3rdparty/spirv-tools/source/val/validate_memory.cpp
- 3rdparty/spirv-tools/source/val/validate_type.cpp
- 3rdparty/spirv-tools/source/val/validation_state.cpp
- 3rdparty/spirv-tools/source/val/validation_state.h

</details>



This page details the vendored third-party shader toolchain integrated into the bgfx library, focusing specifically on the components used by the shader compiler tool `shaderc`. It covers the front-end GLSL/ HLSL parsing and SPIR-V generation by **glslang**, SPIR-V validation and optimization via **SPIRV-Tools**, shader cross-compilation performed by **SPIRV-Cross**, and the use of SPIR-V header definitions from the **SPIR-V Headers**. The goal is to explain the architecture and data flow between these components, the key classes or functions involved, and how `shaderc` drives this entire process.

---

## Introduction

bgfx includes a bespoke shader compilation pipeline powered by several external libraries bundled (vendored) into its `3rdparty` folder. These shader toolchain dependencies allow bgfx to process high-level shader languages (GLSL, HLSL, Metal Shading Language) and produce optimized, platform-specific binary shader blobs. 

The tool `shaderc` acts as a driver that:
- Takes GLSL or HLSL shader source inputs.
- Parses and converts them into SPIR-V intermediate representation using glslang.
- Applies validation and optimization passes to the SPIR-V binary via SPIRV-Tools.
- Uses SPIRV-Cross to cross-compile SPIR-V into various target shading languages, such as GLSL, HLSL, Metal Shading Language (MSL), or others.
- Outputs platform-conforming shader binary artifacts consumable by bgfx renderer backends.

Each tool serves a focused role enabling bgfx to support multiple platforms and shading languages in a unified and efficient way.

---

## Vendor Components Overview

### 1. glslang — Front-End GLSL/HLSL Parser and SPIR-V Generator

- **Purpose**: Converts GLSL or HLSL shader text into an intermediate representation known as SPIR-V.
- **Integration**: bgfx ships with a vendored copy of the official Khronos `glslang` repository.
- **Key Classes/Functions**:
  - The parsing and compilation logic is handled primarily inside `glslang/MachineIndependent/ParseHelper.cpp` and its related headers and implementations.
  - The entry point `shaderc` interfaces with glslang to parse and compile shader sources.
  - Compilation options and SPIR-V code generation are configured and triggered here.

`glslang` handles:
- Lexical analysis and parsing.
- Syntax and semantic checking.
- Resolution of shader language versions and profiles.
- Conversion of the high-level source into `TIntermediate` representation.
- Final emission of SPIR-V binary using `GlslangToSpv.cpp`.

### 2. SPIRV-Tools — SPIR-V Validator and Optimizer

- **Purpose**: Validates and applies optimization transformations on SPIR-V intermediate representation.
- **Integration**: bgfx uses headers and source files from SPIRV-Tools vendored in `3rdparty/spirv-tools`.
- **Key Functions**:
  - Optimizer passes and validation are invoked on the SPIR-V binary generated by glslang before further use.
  - The `source/opt/optimizer.cpp` and `source/val/validation_state.cpp` contain main optimizer and validator logic.
- This ensures SPIR-V complies fully with spec and is efficient, ensuring compatibility with shader cross-compilation.

### 3. SPIRV-Cross — Cross-Compiler from SPIR-V to Target Shading Languages

- **Purpose**: Translates the SPIR-V binary to various target shading languages, including:
  - GLSL (OpenGL / Vulkan GLSL)
  - HLSL (Direct3D)
  - MSL (Metal Shading Language)
  - Others (e.g., WebGPU / Dawn WGSL)
- **Integration**: Vendored under `3rdparty/spirv-cross` with variant backends implemented as subclasses of the core `Compiler` class.
- **Key Classes**:
  - `CompilerGLSL` — Emits GLSL code [3rdparty/spirv-cross/spirv_glsl.hpp](#)
  - `CompilerHLSL` — Emits HLSL code, specialized shader stage and resource binding management [3rdparty/spirv-cross/spirv_hlsl.cpp](#)
  - `CompilerMSL` — Handles Metal Shading Language cross-compilation and resource binding [3rdparty/spirv-cross/spirv_msl.cpp](#)
- This component reads SPIR-V and maps all bindings, variables, and instructions into idiomatic, platform-specific shaders.

### 4. SPIR-V Headers — Shared SPIR-V Specifications and Enumerations

- **Purpose**: Defines SPIR-V opcodes, enumerations, constants, and data structures used by both glslang and SPIRV-Tools/SPIRV-Cross.
- **Integration**: The Khronos SPIR-V headers are vendored under `3rdparty/spirv-headers/include/spirv/unified1`.
- These headers are key in defining the SPIR-V binary format, shader execution models, memory models, decorations, and stage definitions that the compiler and tools rely upon [{3rdparty/spirv-headers/include/spirv/unified1/spirv.core.grammar.json}(), {3rdparty/spirv-headers/include/spirv/unified1/spirv.h}()].

---

## Data Flow and Interaction in Shader Compilation Pipeline

The typical shader compilation pipeline flow driven by `shaderc` can be summarized in the following steps:

```mermaid
flowchart TD
  A[Shader Source: GLSL/HLSL] -->|Parsed| B[glslang Frontend]
  B -->|Generate SPIR-V IR| C[SPIR-V Binary]
  C -->|Validate & Optimize| D[SPIRV-Tools Optimizer/Validator]
  D -->|Produce Optimized SPIR-V| E[Optimized SPIR-V]
  E -->|Cross-Compile to Target| F[SPIRV-Cross Compiler]
  F -->|Generate Target Shader| G[Target Shader Code (GLSL, HLSL, MSL, WGSL)]
  G -->|Use in bgfx Renderer| H[Platform-specific Shader Binary]
```

- **A → B**: High-level text source is parsed by glslang producing an intermediate SPIR-V module.
- **B → C**: SPIR-V binary bytecode is emitted.
- **C → D**: SPIRV-Tools validates correctness and applies optional optimization passes.
- **D → E**: Returns validated and improved SPIR-V binary.
- **E → F**: SPIRV-Cross translates the SPIR-V into shading language syntax for target platform.
- **F → G**: The generated shader code is compiled and linked on the target API by bgfx.
  
Sources:  
- [3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp:42-106]()  
- [3rdparty/glslang/SPIRV/GlslangToSpv.cpp:38-144]()  
- [3rdparty/spirv-tools/source/opt/optimizer.cpp:1-100]()  
- [3rdparty/spirv-tools/source/val/validation_state.cpp:1-100]()  
- [3rdparty/spirv-cross/spirv_glsl.cpp:1-236]()  
- [3rdparty/spirv-cross/spirv_hlsl.cpp:1-230]()  
- [3rdparty/spirv-cross/spirv_msl.cpp:1-203]()  
- [3rdparty/spirv-headers/include/spirv/unified1/spirv.core.grammar.json:1-170]()  


---

## Key Code Entities and their Roles

### glslang Entities

- `TParseContext` : Core class building a parse tree of GLSL/HLSL source. Located in `glslang/MachineIndependent/ParseHelper.cpp`. Responsible for managing version, profile, and parsing state.

- `GlslangToSpv` : Module responsible for transforming the internal intermediate representation (IR) of the shader into SPIR-V binary format.

### SPIRV-Tools Entities

- `optimizer.cpp` : Contains classes and functions for applying optimization passes on SPIR-V modules, e.g., dead code elimination, fold constants.

- `validation_state.cpp` : Maintains state during SPIR-V validation ensuring all instructions and decorations comply with the SPIR-V spec.

### SPIRV-Cross Entities

- Base `Compiler` class: Abstract base defining the interface for all cross-compilers.

- `CompilerGLSL`: Translates SPIR-V into GLSL code, handling GLSL-specific quirks and extensions.

- `CompilerHLSL`: Translates SPIR-V into HLSL code, managing resource bindings and HLSL-specific features.

- `CompilerMSL`: For Metal Shading Language, manages resource mappings, interface variables formatting, and binding translations to Metal.

Example: The `CompilerMSL` class maintains resource binding mappings to translate descriptor sets and binding points to Metal argument buffer indices. It defines structs like `MSLShaderInterfaceVariable` and `MSLResourceBinding` for describing interface variables and resources by location, format, and stage. This logic is found in `spirv_msl.cpp` (lines 39-203) and its header `spirv_msl.hpp` (lines 25-182) and manages alignment and padding peculiarities of MSL [3rdparty/spirv-cross/spirv_msl.cpp:39-203](), [3rdparty/spirv-cross/spirv_msl.hpp:24-182]().

The SPIR-V headers define enums like `SpvSourceLanguage` and `SpvExecutionModel` used consistently by all tools to represent shader kinds and source languages, ensuring compatibility [3rdparty/spirv-headers/include/spirv/unified1/spirv.h:40-175]().

---

## `shaderc` Role in the Toolchain

`shaderc` is the command-line tool in bgfx responsible for driving the entire shader process pipeline:

- Ingests GLSL or HLSL source files.
- Uses glslang facilities to parse and produce initial SPIR-V.
- Hands SPIR-V bytecode to SPIRV-Tools for validation and optimization.
- Invokes SPIRV-Cross with configuration to cross-compile for the target backend (e.g., Vulkan, Metal, D3D).
- Outputs processed shader binaries (.bin or embedded header files) ready to be consumed by bgfx.

Through this chain, `shaderc` ensures that graphics applications using bgfx can target a wide array of platforms and APIs without worrying about shader source incompatibilities.

### Diagram: `shaderc` Driving Third-Party Components

```mermaid
graph LR
  SC[shaderc] -->|Parse| GLSLANG[glslang Parser]
  GLSLANG -->|SPIR-V IR| SPIRV_TOOLS[SPIRV-Tools Validator/Optimizer]
  SPIRV_TOOLS -->|Optimized SPIR-V| SPIRV_CROSS[SPIRV-Cross Cross-Compiler]
  SPIRV_CROSS -->|Target Language Shader| OUTPUT[Compiled Shader Output]

  classDef tool fill:#f9f9f9,stroke:#aaa,stroke-width:1px;
  class GLSLANG,SPIRV_TOOLS,SPIRV_CROSS tool;
```

Sources:  
- [3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp:42-106]()  
- [3rdparty/spirv-tools/source/opt/optimizer.cpp:1-100]()  
- [3rdparty/spirv-cross/spirv_cross.hpp]() (implicit in integration)  


---

## Detailed SPIRV-Cross Backend Example: Metal Shading Language

The Metal backend in SPIRV-Cross (`CompilerMSL`) is intricate due to Metal’s unique concepts such as argument buffers, resource binding remaps, shader variable rates, and padding for alignment.

- The `CompilerMSL` class (defined in `spirv_msl.hpp`) declares structures like:
  - `MSLShaderInterfaceVariable` — stores location, component count, format, builtin flag, and rate (per-vertex etc.)
  - `MSLResourceBinding` — holds stage, descriptor set, binding, base type, and mapped buffer/texture/sampler indices.

- Functions such as `add_msl_resource_binding()` manage mappings of SPIR-V descriptor sets/bindings to Metal argument buffers, coordinating padding to ensure consistent layout across shaders.

- It tracks used inputs/outputs by location to optimize declarations.

- The backend converts SPIR-V instructions and decorations into Metal shader syntax, preparing resource- and stage-specific pipeline configurations.

This backend is critical for supporting Mac/iOS GPU rendering, enabling bgfx to output efficient Metal shaders targeted via cross-compilation.

---

## Summary

bgfx’s shader compilation pipeline relies heavily on a cohesive toolchain:

| Component      | Role                                          | Location (examples)                            |
|----------------|-----------------------------------------------|-----------------------------------------------|
| glslang        | Parse GLSL/HLSL source, generate SPIR-V IR    | 3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp |
| SPIRV-Tools    | Validate and optimize SPIR-V                    | 3rdparty/spirv-tools/source/opt/optimizer.cpp and source/val/* |
| SPIRV-Cross    | Cross-compile SPIR-V to target shading languages | 3rdparty/spirv-cross/spirv_glsl.cpp, spirv_hlsl.cpp, spirv_msl.cpp |
| SPIR-V Headers | Define SPIR-V enums and instructions           | 3rdparty/spirv-headers/include/spirv/unified1/spirv.* |

`shaderc` orchestrates these tools to transform shader source code into platform/ API-compatible binary blobs, empowering bgfx’s multi-backend rendering capabilities.

---

Sources:  
- [3rdparty/spirv-cross/spirv_msl.cpp:1-203]()  
- [3rdparty/spirv-cross/spirv_hlsl.cpp:1-230]()  
- [3rdparty/spirv-cross/spirv_glsl.cpp:1-236]()  
- [3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp:42-106]()  
- [3rdparty/spirv-tools/source/opt/optimizer.cpp:1-100]()  
- [3rdparty/spirv-headers/include/spirv/unified1/spirv.h:40-175]()  

---

# Additional Diagram: Mapping of System Components to Code Entities

```mermaid
graph TB
  bgfx_shader_pipeline["bgfx Shader Pipeline"]
  shaderc["shaderc Tool"]

  glslang["glslang"]
  parseContext["TParseContext (ParseHelper.cpp)"]
  spvGen["SPIR-V Generation (GlslangToSpv.cpp)"]

  spirvTools["SPIRV-Tools"]
  optimizer["Optimizer (optimizer.cpp)"]
  validator["Validator (validation_state.cpp)"]

  spirvCross["SPIRV-Cross"]
  compilerGLSL["CompilerGLSL (spirv_glsl.cpp)"]
  compilerHLSL["CompilerHLSL (spirv_hlsl.cpp)"]
  compilerMSL["CompilerMSL (spirv_msl.cpp)"]

  spirvHeaders["SPIR-V Headers (spirv/unified1)"]

  shaderc --> glslang
  glslang --> parseContext
  glslang --> spvGen
  spvGen --> spirvTools

  spirvTools --> optimizer
  spirvTools --> validator
  optimizer --> spirvCross
  validator --> spirvCross

  spirvCross --> compilerGLSL
  spirvCross --> compilerHLSL
  spirvCross --> compilerMSL

  spirvCross --> spirvHeaders
  glslang --> spirvHeaders
  spirvTools --> spirvHeaders

  bgfx_shader_pipeline --> shaderc
```

This diagram bridges the tools and corresponding main code files representing these components inside the bgfx shader toolchain.

---

# Conclusion

The shader toolchain dependencies within bgfx provide a robust, multi-stage pipeline to compile and optimize shaders from multiple high-level shading languages into platform-specific binaries. 

Understanding this stack—from glslang to SPIRV-Tools to SPIRV-Cross—and their associated code modules is critical for contributing to or maintaining the bgfx shader compilation infrastructure and for extending shader support to new platforms or shader languages.

---

End of wiki page.

---

# Page: Texture Tools

# Texture Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/29-debugdraw/debugdraw.cpp
- examples/32-particles/particles.cpp
- examples/36-sky/sky.cpp
- examples/common/bgfx_utils.cpp
- examples/common/bgfx_utils.h
- examples/common/debugdraw/debugdraw.cpp
- examples/common/debugdraw/debugdraw.h
- examples/common/ps/particle_system.cpp
- examples/common/ps/particle_system.h
- tools/geometryc/geometryc.cpp
- tools/geometryv/geometryv.cpp
- tools/texturev/common.sh
- tools/texturev/fs_texture.bin.h
- tools/texturev/fs_texture_3d.bin.h
- tools/texturev/fs_texture_array.bin.h
- tools/texturev/fs_texture_array.sc
- tools/texturev/fs_texture_cube.bin.h
- tools/texturev/fs_texture_cube2.bin.h
- tools/texturev/fs_texture_msdf.bin.h
- tools/texturev/fs_texture_sdf.bin.h
- tools/texturev/fs_texture_sdf.sc
- tools/texturev/texturev.cpp
- tools/texturev/vs_texture.bin.h
- tools/texturev/vs_texture_cube.bin.h

</details>



## Introduction

The texture tools component of the bgfx library provides utilities for processing, viewing, and managing texture assets. This module consists of two main tools: **texturec** (texture compiler) and **texturev** (texture viewer), along with supporting utilities in `bgfx_utils` for loading and handling textures within applications.

Sources: [tools/texturev/texturev.cpp:1-55](), [examples/common/bgfx_utils.cpp:1-25]()

---

## Texture Compiler (`texturec`)

`texturec` compiles image files from a range of supported formats into optimized GPU-ready texture files that bgfx can load efficiently. Typical outputs include `.dds` or `.ktx` files with multiple mipmap levels and optional compression.

### Supported Input Formats

The compiler leverages the `bimg` library for format decoding and supports a broad set of input formats. The texture viewer initializes the supported extensions list by querying `bimg::getSupportedExt()`. This list is maintained sorted and binary searched for validation.

| Format                   | Extension(s)      | Description                             |
|--------------------------|-------------------|---------------------------------------|
| Windows Bitmap           | bmp               | Standard bitmap image                  |
| DirectDraw Surface       | dds               | Compressed texture format              |
| OpenEXR                  | exr               | High Dynamic Range format              |
| Graphics Interchange     | gif               | Animated images                       |
| GPU Native Format        | gnf               | Vendor specific GPU texture           |
| Radiance RGBE            | hdr               | HDR format                           |
| JPEG                     | jpg, jpeg         | Compressed image format                |
| Khronos Texture Container| ktx               | GPU texture container                 |
| Portable Graymap/Pixmap  | pgm, ppm          | Simple image formats                   |
| Portable Network Graphics| png               | Lossless compression                   |
| Photoshop Document       | psd               | Adobe Photoshop files                 |
| PowerVR Texture Format   | pvr               | Mobile GPU compressed texture         |
| Truevision TGA           | tga               | Simple raster graphics                 |

The supported extensions array is capped at 32 entries and is initially filled by `s_supportedExt[]` through the call to `bimg::getSupportedExt()` [tools/texturev/texturev.cpp:74-104]().

---

## Texture Viewer (`texturev`)

`texturev` is a graphical utility to inspect and visualize textures. It supports a wide array of texture types including 2D textures, cube maps, texture arrays, 3D volumetric textures, and specialized formats like SDF/MSDF. The viewer exposes advanced controls for HDR exposure adjustment and various viewing geometries.

### Architecture and Data Flow

- **Input handling**: Uses `InputBinding` arrays (`s_bindingApp`, `s_bindingView`) to map keypresses and commands to viewer functions.
- **Rendering pipeline**: Uses bgfx for drawing textures and overlays, combined with ImGui for UI.
- **Texture management**: Uses embedded shaders (`bgfx::EmbeddedShader`), loaded texture handles, and texture info for displaying mipmaps, layers, and filtering modes.
- **Shader integration**: Includes embedded vertex and fragment shaders for specialized rendering (e.g., SDF/MSDF, cube map layouts).

### Viewer Commands and Input Bindings

User inputs are mapped to commands that manipulate the viewer state:

- Application commands: exit, toggle fullscreen, pan view, navigate files, display help, zoom, rotate, show RGB channels, change exposure value (EV).
- View commands: cycle mip levels, switch filters, change array layers, toggle cube map display.

These are configured within arrays like `s_bindingApp[]` and `s_bindingView[]` which define keybindings and associated commands [tools/texturev/texturev.cpp:154-218]().

### Code Entity to Natural Language Mapping

```mermaid
graph TB
    subgraph "Input & Command System"
        KB["s_bindingView & s_bindingApp (InputBinding Arrays)"]
        CMD["entry::cmdExec - Executes commands"]
        KB --> CMD["User input triggers commands"]
    end

    subgraph "Texture Rendering"
        EMB["s_embeddedShaders (bgfx::EmbeddedShader[])"]
        PROG["bgfx::ProgramHandle - shader programs"]
        TEX["bgfx::TextureHandle - loaded texture"]
        TINFO["bgfx::TextureInfo - texture metadata"]
    end

    subgraph "Viewer State"
        GEOM["Geometry::Enum - Quad/Cross/Hexagon"]
        OUTP["Output::Enum - sRGB/scRGB/HDR10"]
        EV["Exposure Value (kEvMin to kEvMax)"]
    end

    CMD --> TEX["Updates active texture"]
    TEX --> TINFO["Queries format, size, mips"]
    EMB --> PROG["Creates shader program"]
    PROG --> TEX["Binds texture for rendering"]
    GEOM --> PROG["Controls geometry layout"]
    OUTP --> PROG["Influences output color space"]
    EV --> PROG["Controls HDR exposure uniform"]
```

Sources: [tools/texturev/texturev.cpp:56-72](), [tools/texturev/texturev.cpp:106-142](), [tools/texturev/texturev.cpp:154-218]()

---

### Embedded Shaders

To embed the viewing logic shader code into the binary, `texturev` relies on the `bgfx::EmbeddedShader` interface that compiles `.sc` shader source files into platform-specific binaries included as headers:

- Vertex Shaders:
  - `vs_texture`: standard 2D texture rendering.
  - `vs_texture_cube`: cube map rendering.

- Fragment Shaders:
  - `fs_texture`: standard 2D texture sampling.
  - `fs_texture_array`: texture array support.
  - `fs_texture_cube`, `fs_texture_cube2`: cubemap rendering with different layouts.
  - `fs_texture_sdf`: signed distance field texture rendering.
  - `fs_texture_msdf`: multi-channel signed distance field rendering.
  - `fs_texture_3d`: volumetric 3D texture rendering.

These compiled shader headers (`*.bin.h`) reside alongside the viewer source [tools/texturev/texturev.cpp:39-49](), [tools/texturev/texturev.cpp:59-72]().

---

### Viewer Features

- **HDR Exposure Control:** The exposure value (EV) range from -10.0 to +20.0 allows fine control over brightness when viewing HDR images [tools/texturev/texturev.cpp:56-57]().

- **Mip and Layer Navigation:** Users can cycle through mipmap levels, array layers of textures, useful in texture arrays or cubemaps [tools/texturev/texturev.cpp:202-210]().

- **Geometry modes for Cubemaps:** The viewer supports several display geometries for cubemaps:
  - Quad: simple 2D representation.
  - Cross: unfolded cube faces in a cross layout.
  - Hexagon: hexagonal face layout.

- **Signed Distance Field Rendering:** Support for rendering SDF and MSDF textures with specialized shaders enabling sharp rendering of fonts or shapes stored as distance fields [tools/texturev/fs_texture_sdf.bin.h:1-30](), [tools/texturev/fs_texture_msdf.bin.h:1-33]().

- **3D Texture Inspection:** Volume textures can be viewed slice-by-slice or in specialized 3D rendering mode.

- **Embedded Command Help and UI:** The viewer utilizes ImGui for displaying help, file info, and interactive controls.

---

## Texture Loading in bgfx Applications (`bgfx_utils`)

The `bgfx_utils` helper utilities abstract texture loading and handle resource management in applications.

### Loading Implementation: `loadTexture`

The `loadTexture` function wraps file I/O and image parsing:

1. **File Read:** Uses `bx::FileReaderI` to open and read the raw file into memory [examples/common/bgfx_utils.cpp:183-185]().
2. **Parse:** Calls `bimg::imageParse` to decode the image into a `bimg::ImageContainer`, supporting all `bimg` input formats [examples/common/bgfx_utils.cpp:188-191]().
3. **Create Texture Handle:**
   - If the image is a cubemap (`m_cubeMap`), calls `bgfx::createTextureCube` [examples/common/bgfx_utils.cpp:219-228]().
   - If the image is volumetric (3D), calls `bgfx::createTexture3D` [examples/common/bgfx_utils.cpp:230-241]().
   - Otherwise, calls `bgfx::createTexture2D` for standard 2D textures [examples/common/bgfx_utils.cpp:244-253]().
4. **Memory Management:** Uses a release callback to free the `bimg::ImageContainer` when bgfx no longer needs the memory [examples/common/bgfx_utils.cpp:159-164]().

### Texture Creation Data Flow

```mermaid
graph LR
    FILE["File Path"] --> LOAD["load() - file read"]
    LOAD --> MEM["Memory Block (raw data)"]
    MEM --> PARSE["bimg::imageParse (decode data)"]
    PARSE --> IMGCON["bimg::ImageContainer"]

    IMGCON -- "Cubemap?" -->|true| TCUBE["bgfx::createTextureCube"]
    IMGCON -- "Volume?" -->|true| T3D["bgfx::createTexture3D"]
    IMGCON -- "Default" --> T2D["bgfx::createTexture2D"]

    TCUBE --> HANDLE["bgfx::TextureHandle"]
    T3D --> HANDLE
    T2D --> HANDLE

    HANDLE -- "Release callback" --> RELEASE["imageReleaseCb"]
    RELEASE -- "Frees ImageContainer" --> FREE["bimg::imageFree"]
```

Sources: [examples/common/bgfx_utils.cpp:159-256](), [examples/common/bgfx_utils.h:53-63]()

---

## Supporting Utilities

### Tangent Vector Calculation

Tangent and bitangent vectors essential for normal mapping can be generated using `calcTangents`. The function accesses vertex attributes via `bgfx::vertexUnpack` and computes the tangent space for vertices using the positions and texture coordinates [tools/geometryc/geometryc.cpp:234-263](), [examples/common/bgfx_utils.h:74-82]().

### Texture Compression and Optimization

Within geometry processing (`geometryc` tool), meshes and associated vertex buffers can be optimized with `meshoptimizer` to improve vertex fetch efficiency and compress index and vertex buffers before packaging.

This reduces runtime bandwidth and memory footprint [tools/geometryc/geometryc.cpp:160-232]().

---

# Summary

The texture tools of bgfx provide a streamlined workflow for converting various image formats into GPU-ready textures (`texturec`), and an interactive viewer (`texturev`) supporting advanced features like HDR, distance fields, and cubemap layouts. The library includes embedded shaders for the viewer and comprehensive texture loading helpers to integrate these textures seamlessly into applications. The supporting utilities offer key processing functions such as tangent calculation and vertex optimization integral to asset preparation.

---

# References

- `tools/texturev/texturev.cpp`  
- `tools/texturev/fs_texture_sdf.bin.h`  
- `tools/texturev/fs_texture_msdf.bin.h`  
- `examples/common/bgfx_utils.cpp`  
- `examples/common/bgfx_utils.h`  
- `tools/geometryc/geometryc.cpp`  
- `tools/texturev/fs_texture.bin.h`  
- `tools/texturev/vs_texture.bin.h`  

Sources: [tools/texturev/texturev.cpp:1-218](), [tools/texturev/fs_texture_sdf.bin.h:1-30](), [tools/texturev/fs_texture_msdf.bin.h:1-33](), [examples/common/bgfx_utils.cpp:159-256](), [tools/geometryc/geometryc.cpp:160-263](), [examples/common/bgfx_utils.h:53-82]()

---

# Page: Geometry Tools

# Geometry Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/cgltf/cgltf.h
- 3rdparty/cgltf/cgltf_write.h
- 3rdparty/meshoptimizer/LICENSE.md
- 3rdparty/meshoptimizer/src/allocator.cpp
- 3rdparty/meshoptimizer/src/clusterizer.cpp
- 3rdparty/meshoptimizer/src/indexanalyzer.cpp
- 3rdparty/meshoptimizer/src/indexcodec.cpp
- 3rdparty/meshoptimizer/src/indexgenerator.cpp
- 3rdparty/meshoptimizer/src/meshoptimizer.h
- 3rdparty/meshoptimizer/src/partition.cpp
- 3rdparty/meshoptimizer/src/quantization.cpp
- 3rdparty/meshoptimizer/src/rasterizer.cpp
- 3rdparty/meshoptimizer/src/simplifier.cpp
- 3rdparty/meshoptimizer/src/vertexcodec.cpp
- 3rdparty/meshoptimizer/src/vertexfilter.cpp
- 3rdparty/meshoptimizer/src/vfetchoptimizer.cpp
- examples/29-debugdraw/debugdraw.cpp
- examples/32-particles/particles.cpp
- examples/36-sky/sky.cpp
- examples/assets/textures/uffizi-large.exr
- examples/common/bgfx_utils.cpp
- examples/common/bgfx_utils.h
- examples/common/debugdraw/debugdraw.cpp
- examples/common/debugdraw/debugdraw.h
- examples/common/ps/particle_system.cpp
- examples/common/ps/particle_system.h
- examples/runtime/meshes/bunny.bin
- examples/runtime/meshes/bunny_decimated.bin
- examples/runtime/meshes/bunny_patched.bin
- examples/runtime/meshes/column.bin
- examples/runtime/meshes/cube.bin
- examples/runtime/meshes/hollowcube.bin
- examples/runtime/meshes/orb.bin
- examples/runtime/meshes/platform.bin
- examples/runtime/meshes/test_scene.bin
- examples/runtime/meshes/tree.bin
- examples/runtime/meshes/tree1b_lod0_1.bin
- examples/runtime/meshes/tree1b_lod0_2.bin
- examples/runtime/meshes/tree1b_lod1_1.bin
- examples/runtime/meshes/tree1b_lod1_2.bin
- examples/runtime/meshes/tree1b_lod2_1.bin
- examples/runtime/meshes/tree1b_lod2_2.bin
- examples/runtime/textures/uffizi.ktx
- tools/geometryc/geometryc.cpp
- tools/geometryv/geometryv.cpp
- tools/texturev/texturev.cpp

</details>



The bgfx library provides a suite of tools for processing and visualizing 3D geometry. The primary tool, `geometryc` (Geometry Compiler), converts common mesh interchange formats into a bgfx-optimized binary format designed for efficient runtime loading and rendering. The companion tool, `geometryv` (Geometry Viewer), allows inspection and visualization of these processed mesh assets.

---

## Geometry Compiler (geometryc)

`geometryc` is a command-line utility designed to parse, optimize, and compress 3D mesh data. It uses the `cgltf` library for parsing glTF 2.0 (.gltf/.glb) files and a custom OBJ parser for Wavefront OBJ files. The tool leverages `meshoptimizer` for vertex cache optimization and data compression [tools/geometryc/geometryc.cpp:17-21](). 

### Core Functionality

The compiler pipeline transforms source data as follows:

1. **Parsing**  
   Loads source geometry from either Wavefront OBJ or glTF 2.0 files, extracting vertex positions, normals, texture coordinates, and indices into in-memory structures [tools/geometryc/geometryc.cpp:6-21]().
   
2. **Coordinate System Conversion**  
   Transforms mesh data to a target coordinate system defined by handedness (left or right) and the up/forward axes. This is controlled via the `CoordinateSystem` and `CoordinateSystemMapping` structures mapping named parameters to axis vectors and handedness [tools/geometryc/geometryc.cpp:120-139]().
   
3. **Vertex Cache Optimization**  
   Calls `optimizeVertexCache` which wraps `meshopt_optimizeVertexCache` to reorder index buffers so GPU vertex post-transform cache hits are maximized and thus rendering is more efficient [tools/geometryc/geometryc.cpp:160-166]().
   
4. **Vertex Fetch Optimization**  
   Uses `optimizeVertexFetch` which applies `meshopt_optimizeVertexFetch` to reorder vertex buffers in memory according to their usage order by the index buffer, enhancing memory locality during vertex attribute fetches [tools/geometryc/geometryc.cpp:168-182]().
   
5. **Tangent Space Generation**  
   If normals and texture coordinates are provided, tangents are calculated to facilitate normal mapping. This uses the `calcTangents` function, which accumulates triangle tangent vectors and normalizes the results [tools/geometryc/geometryc.cpp:234-251]().
   
6. **Compression**  
   Mesh index and vertex buffers are optionally compressed using `meshopt_encodeIndexBuffer` and `meshopt_encodeVertexBuffer`, and written into the binary file format. Compression benefits runtime load times and reduces disk space usage [tools/geometryc/geometryc.cpp:184-232]().
   
### Data Structures

- **Mesh**  
  Holds arrays of positions, normals, texture coordinates, and triangles, with groups for mesh subsets and a coordinate system specification [tools/geometryc/geometryc.cpp:141-150]().

- **Index3 & TriIndices**  
  Represent indices for position, texcoord, normal, and barycentric data for each vertex of a triangle [tools/geometryc/geometryc.cpp:61-72]().

- **Group & Primitive**  
  Used for named subsets of the mesh for material or logical grouping and the final output draw groups respectively [tools/geometryc/geometryc.cpp:76-95]().

### Geometry Compilation Pipeline

```mermaid
graph TD
    subgraph "Input Formats"
        OBJ["Wavefront OBJ"]
        GLTF["glTF/GLB"]
    end

    subgraph "geometryc"
        Parser["cgltf / OBJ Parser"]
        MeshStruct["Mesh Data Struct"]
        CoordConv["Coordinate System Conversion (CoordinateSystemMapping)"]
        MeshOpt["meshoptimizer"]
        VCache["optimizeVertexCache()"]
        VFetch["optimizeVertexFetch()"]
        TangentCalc["calcTangents()"]
        Compress["Compression (meshopt_encode*)"]
        BinMesh["bgfx Binary Mesh (.bin)"]
    end

    OBJ --> Parser
    GLTF --> Parser
    Parser --> MeshStruct
    MeshStruct --> CoordConv
    CoordConv --> TangentCalc
    TangentCalc --> MeshOpt
    MeshOpt --> VCache
    VCache --> VFetch
    VFetch --> Compress
    Compress --> BinMesh
```

Sources: tools/geometryc/geometryc.cpp:6-251, tools/geometryc/geometryc.cpp:154-182, tools/geometryc/geometryc.cpp:184-232(), 3rdparty/meshoptimizer/src/meshoptimizer.h:20-50()

---

## Runtime Binary Mesh Format

The output of the `geometryc` tool is a custom binary format designed to be efficient for runtime consumption by bgfx. Data is stored in labeled chunks using FourCC codes.

### Chunk Types and Formats

| FourCC | Description                          | Usage                                                                       |
|--------|------------------------------------|-----------------------------------------------------------------------------|
| `VB  ` | Vertex Buffer (uncompressed)       | Contains vertex data according to vertex layout                             |
| `VBC ` | Vertex Buffer Compressed           | Vertex buffer compressed with meshoptimizer vertex encoding                 |
| `IB  ` | Index Buffer (uncompressed)        | Raw 16-bit or 32-bit index data                                             |
| `IBC ` | Index Buffer Compressed            | Index buffer compressed using meshoptimizer index encoding                  |
| `PRI ` | Primitive Metadata                 | Defines draw call offsets and counts                                        |

This chunk labeling scheme ensures potentially mixed compressed/uncompressed buffers can coexist and be recognized by runtime loader [tools/geometryc/geometryc.cpp:154-158]().

### Optimization Rationale

- **Vertex Cache Optimization** focuses on reordering indices to enhance GPU post-transform cache efficiency.  
- **Vertex Fetch Optimization** reorders vertex data layout to improve vertex attribute locality in memory.  
- **Compression** reduces mesh binary size and runtime disk I/O load.

Together these steps produce compact, GPU-friendly meshes optimized for high-performance rendering in bgfx.

Sources: tools/geometryc/geometryc.cpp:154-158(), 3rdparty/meshoptimizer/src/meshoptimizer.h:50-110()

---

## Geometry Viewer (geometryv)

`geometryv` is a desktop interactive tool that loads bgfx compiled binary meshes and provides visualization and inspection capabilities.

### Features

- Loading of binary mesh chunks (VB, VBC, IB, IBC, PRI)  
- Display of mesh topology and vertex attributes with abbreviated name labels (e.g., "P" for position, "N" for normal) [tools/geometryv/geometryv.cpp:49-77]()  
- A camera system with orbit, dolly, and pan operations encapsulated within the `Camera` struct [tools/geometryv/geometryv.cpp:176-250]()  
- Input mapped through `s_bindingView` array for controls such as orbiting and zooming [tools/geometryv/geometryv.cpp:112-139]()  
- Integration with ImGui for UI overlays and bgfx's rendering for display  

### Camera and Interaction Model

The `Camera` struct stores view rotation angles, radius, and target, providing orbit/dolly/pan transforms with smooth input consumption to facilitate intuitive mesh examination [tools/geometryv/geometryv.cpp:176-250]().

### Integration with bgfx_utils.cpp

The viewer and bgfx examples commonly rely on `bgfx_utils.cpp` mesh loading utilities to interpret the binary mesh format. Loading involves parsing chunk headers, creating `bgfx::VertexBufferHandle` and `bgfx::IndexBufferHandle` using the vertex layout [examples/common/bgfx_utils.cpp:187-250](). This enables code-sharing and runtime mesh manipulation.

---

## Mesh Processing Utilities (`bgfx_utils`)

The `bgfx_utils` modules provide runtime helpers for mesh operations used by tools and examples:

- **load()**: Reads binary mesh files, identifies chunks, and creates corresponding bgfx vertex/index buffers saved in a `Mesh` struct [examples/common/bgfx_utils.cpp:26-51]()  
- **weldVertices()**: Generates vertex remap tables by welding vertices based on position equality, reducing duplicates [examples/common/bgfx_utils.h:91-103]()  
- **calcTangents()**: Calculates tangent spaces for meshes to support normal mapping, given vertex layouts and indices [examples/common/bgfx_utils.cpp:234-315]()  
- **Primitive Bounding Volumes**: The `Primitive` struct stores bounding spheres, axis-aligned bounding boxes (AABB), and oriented bounding boxes (OBB) to aid in culling and debug visualization [examples/common/bgfx_utils.h:153-183]()  

### Code Entity to Runtime Operations

```mermaid
graph LR
    subgraph "Mesh Binary Files"
        MeshBin["*.bin"]
    end

    subgraph "bgfx_utils.cpp"
        LoadFunction["load()"]
        MeshLoad["Mesh::load()"]
        CreateVB["bgfx::createVertexBuffer"]
        CreateIB["bgfx::createIndexBuffer"]
        Layout["bgfx::VertexLayout"]
        MeshSubmit["Mesh::submit()"]
        Optimize["weldVertices(), calcTangents()"]
    end

    subgraph "bgfx Runtime"
        Encoder["bgfx::Encoder Command Buffer"]
        Renderer["bgfx Renderer"]
    end

    MeshBin --> LoadFunction
    LoadFunction --> MeshLoad
    MeshLoad --> Layout
    MeshLoad --> CreateVB
    MeshLoad --> CreateIB
    MeshLoad --> MeshSubmit
    MeshSubmit --> Encoder
    LoadFunction --> Optimize
    Encoder --> Renderer
```

Sources: examples/common/bgfx_utils.cpp:26-51, examples/common/bgfx_utils.cpp:187-250, examples/common/bgfx_utils.h:80-100, examples/common/bgfx_utils.cpp:234-315

---

# Summary

The Geometry Tools in bgfx form an end-to-end pipeline for preparing and inspecting mesh data:

- `geometryc` ingests industry-standard formats, transforming and compressing them into a bgfx runtime optimized binary format.  
- `geometryv` allows visual inspection of these compiled meshes with interactive camera controls.  
- `bgfx_utils` provides core runtime mesh loading and processing utilities integrated into examples and the viewer.

Together, these tools leverage high-performance libraries (`cgltf`, `meshoptimizer`) and bgfx core APIs to enable efficient graphics resource workflows and runtime rendering performance.

---

# References

- `tools/geometryc/geometryc.cpp` lines 6-251, 154-232  
- `tools/geometryv/geometryv.cpp` lines 40-250  
- `examples/common/bgfx_utils.cpp` lines 26-51, 187-250, 234-315  
- `examples/common/bgfx_utils.h` lines 80-100, 150-183  
- `3rdparty/meshoptimizer/src/meshoptimizer.h` lines 10-126  
- `3rdparty/cgltf/cgltf.h` (parser library)  

Sources: See citations inline above.

---

# Page: Examples and Integrations

# Examples and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/00-helloworld/helloworld.cpp
- examples/01-cubes/cubes.cpp
- examples/02-metaballs/metaballs.cpp
- examples/03-raymarch/raymarch.cpp
- examples/04-mesh/mesh.cpp
- examples/05-instancing/instancing.cpp
- examples/06-bump/bump.cpp
- examples/08-update/update.cpp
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
- src/glcontext_html5.cpp
- src/glcontext_html5.h

</details>



The bgfx library provides a rich suite of example applications illustrating diverse rendering features, integration strategies, and performance optimization techniques. These examples act both as practical demonstrations of bgfx's capabilities and as useful starting points for developers to build upon. This page presents a high-level overview of the example infrastructure, including the `entry` application framework, common utilities, and integration points.

## Entry System Architecture

The entry system forms the backbone of example applications by abstracting platform-specific details of window creation, input handling, and application lifecycle. It enables the same example code to run seamlessly on multiple desktop and mobile platforms.

- Examples are implemented as classes inheriting from the interface `entry::AppI` ([examples/common/entry/entry.h:378]()).  
- The platform-specific entry points are unified via a common `_main_` function that delegates to the entry system (example: [examples/common/entry/entry.cpp:22-30]()).  
- Each example implements:
  - `init()` — initializes the bgfx renderer, creates GPU resources, and defines clear states ([examples/01-cubes/cubes.cpp:138-215]()).
  - `update()` — called once per frame to handle input, update scene logic, and submit draw calls ([examples/01-cubes/cubes.cpp:236-300]()).
  - `shutdown()` — cleans up GPU resources and bgfx itself ([examples/01-cubes/cubes.cpp:217-234]()).

**Application Framework Flow**

```mermaid
sequenceDiagram
    participant Platform as "Platform Entry (entry_*.cpp)"
    participant EntrySys as "Entry System (entry.cpp)"
    participant App as "App Instance (AppI subclass)"
    participant bgfxAPI as "bgfx API"
    
    Platform->>EntrySys: _main_()
    EntrySys->>App: init(argc, argv, width, height)
    App->>bgfxAPI: bgfx::init(init)

    loop Per Frame
        EntrySys->>EntrySys: processEvents()
        EntrySys->>App: update()
        App->>bgfxAPI: bgfx::setViewTransform()
        App->>bgfxAPI: bgfx::submit()
        App->>bgfxAPI: bgfx::frame()
    end

    EntrySys->>App: shutdown()
    App->>bgfxAPI: bgfx::shutdown()
```

Sources: [examples/common/entry/entry.cpp:22-30](), [examples/01-cubes/cubes.cpp:125-234](), [examples/common/entry/entry.h:378]()

## Platform Abstraction

The entry system abstracts the operating system and windowing details via multiple platform backends implemented in separate files.

| Platform Backend | File Path | Description / Key Entities |
|------------------|-----------|----------------------------|
| **Windows** | [examples/common/entry/entry_windows.cpp]() | Native Windows API integration with XInput gamepad support, message loop, and UTF-16 conversion. Key types like `XInput` and `MsgWM_CREATE` handle input and window events. |
| **SDL2** | [examples/common/entry/entry_sdl.cpp]() | SDL-based window, input, and controller event handling, including key and gamepad mappings (`translateKey`, `GamepadSDL`). |
| **X11 (Linux / Raspberry Pi)** | [examples/common/entry/entry_x11.cpp]() | X11 windowing, keyboard and joystick input translation, with deadzone filtering and event queue posting. Key entities include `Joystick`, keycode translation arrays, and `EventQueue`. |
| **macOS / iOS / visionOS** | [examples/common/entry/entry_osx.mm](), [examples/common/entry/entry_ios.mm]() | Cocoa-based app lifecycle, NSWindow management, mouse locking, and Metal/OpenGL context integration through Objective-C classes (`AppDelegate`, `Window`) and the event queue. |

**Platform Event to Entry System Mapping**

```mermaid
flowchart LR
  subgraph "Native Event Space"
    WinEvent["WM_KEYDOWN / WM_MOUSEMOVE"]
    SDLEvent["SDL_CONTROLLERAXISMOTION"]
    X11Event["X11 KeyPress / JoystickEvent"]
    OSXEvent["NSEvent (macOS/iOS)"]
  end

  subgraph "Entry Mapping"
    KeyMap["s_translateKey / s_translateGamepad arrays"]
    GamepadMap["GamepadSDL / XInput / Joystick"]
    EventQueue["entry::EventQueue"]
  end

  subgraph "Example Code"
    MouseInput["entry::MouseState"]
    KeyCodes["entry::Key::Enum"]
    ProcessEvents["entry::processEvents()"]
  end

  WinEvent --> KeyMap
  SDLEvent --> GamepadMap
  X11Event --> GamepadMap
  OSXEvent --> KeyMap
  KeyMap --> EventQueue
  GamepadMap --> EventQueue
  EventQueue --> ProcessEvents
  ProcessEvents --> MouseInput
  ProcessEvents --> KeyCodes
```

Sources: [examples/common/entry/entry_windows.cpp:35-233](), [examples/common/entry/entry_sdl.cpp:36-211](), [examples/common/entry/entry_x11.cpp:27-188](), [examples/common/entry/entry_osx.mm:45-147](), [examples/common/entry/entry_ios.mm:24-170]()

## Integration and Tooling

### ImGui Integration

The majority of examples utilize Dear ImGui for on-screen UI to configure settings, display statistics, and manage debugging overlays. A specialized integration bridges ImGui and bgfx rendering, efficiently mapping ImGui draw data to bgfx transient buffers and textures.

- The `OcornutImguiContext` manages the ImGui context and transient buffers.
- Texture handles and samplers are managed and mapped in accordance with bgfx handle semantics.
- The example overlay supports switching demos, renderer debugging info, and profiling displays.

For detailed coverage, see [ImGui Integration](#5.1).

### Common Utilities

Bgfx examples share many utility systems to handle font rendering, vector graphics via NanoVG, particle effects, camera controls, and debug visualizations. These utilities provide reusable capabilities to avoid duplication across samples.

- Debug font and overlay systems enable text and stats display.
- NanoVG integration supports scalable 2D vector graphics.
- Particle system utilities demonstrate GPU-driven effects.
- Camera controllers encapsulate common orbit and flying behaviors.

Detailed documentation resides in the [Common Utilities](#5.2) child page.

### Rendering Techniques

The examples showcase a wide range of advanced rendering techniques, illustrating how to leverage bgfx features:

- Shadow mapping with cascaded shadow maps.
- High Dynamic Range (HDR) rendering and tone mapping.
- Image-Based Lighting (IBL) with environment cubemaps.
- Deferred shading approaches.
- GPU-driven rendering paradigms.
- Various post-processing effects: bloom, denoise, bokeh, FidelityFX Super Resolution (FSR).
- Virtual texturing.
- Tessellation and geometry shaders for complex surfaces.

For in-depth discussions and code references, consult the [Rendering Techniques](#5.3) page.

### Entry Framework and Input Handling

The `entry` framework itself provides a flexible interface for application startup and input processing.

- Platform backends support Windows, X11/Linux, SDL2, GLFW, macOS, iOS, Android, and HTML5.
- Input handling covers keyboard, mouse, touch, and gamepad devices, normalized through `entry::EventQueue`.
- Command console and command line argument parsing enable runtime reconfiguration and debugging (e.g., toggling vsync or debug flags).

The [Entry Framework and Input](#5.4) page covers details, including event queue internals and command parsing.

## Resource Loading and Example Glue

Examples utilize utility functions to streamline loading and updating GPU resources:

- Texture loaders parse image files via `bimg` to create `bgfx::TextureHandle` with flexible formats and mip levels ([examples/08-update/update.cpp:144-232]()).
- Shader programs are loaded from embedded or compiled binaries (`loadProgram()`, `bgfx::EmbeddedShader`) ([examples/02-metaballs/metaballs.cpp:19-25]()).
- Static vertex and index buffers are created with `bgfx::makeRef` to avoid copies ([examples/01-cubes/cubes.cpp:173-177]()).

Additionally, a unified dialog and UI system presents example metadata, controls, and renderer info through ImGui ([examples/common/example-glue.cpp:180-280]()).

## Sub-Topic Overview

This page is a gateway to more detailed documentation organized into child pages, each dedicated to a major category:

- **[ImGui Integration](#5.1)**: How bgfx integrates with Dear ImGui, focusing on the render pipeline, resource management, and example overlays.
- **[Common Utilities](#5.2)**: Cross-cutting utilities shared by examples including debug fonts, cameras, NanoVG, and particles.
- **[Rendering Techniques](#5.3)**: Advanced rendering methods demonstrated by the examples, with code explanations.
- **[Entry Framework and Input](#5.4)**: The platform abstraction layer for windowing and input, covering supported platforms and the event system.

Sources: Aggregated from all cited files above.

---

This architecture allows bgfx to provide portable, reusable, and extensible examples showcasing the graphics library's power across platforms and use cases.

Sources:  
[examples/common/entry/entry.cpp:1-304](),  
[examples/common/entry/entry_windows.cpp:1-233](),  
[examples/common/entry/entry_sdl.cpp:1-256](),  
[examples/common/entry/entry_x11.cpp:1-259](),  
[examples/common/entry/entry_osx.mm:1-230](),  
[examples/common/entry/entry_ios.mm:1-279](),  
[examples/01-cubes/cubes.cpp:125-282](),  
[examples/08-update/update.cpp:144-232](),  
[examples/common/example-glue.cpp:1-264](),  
[examples/02-metaballs/metaballs.cpp:19-25]()

---

# Page: ImGui Integration

# ImGui Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/.editorconfig
- 3rdparty/dear-imgui/imconfig.h
- 3rdparty/dear-imgui/imgui.cpp
- 3rdparty/dear-imgui/imgui.h
- 3rdparty/dear-imgui/imgui_demo.cpp
- 3rdparty/dear-imgui/imgui_draw.cpp
- 3rdparty/dear-imgui/imgui_internal.h
- 3rdparty/dear-imgui/imgui_tables.cpp
- 3rdparty/dear-imgui/imgui_user.h
- 3rdparty/dear-imgui/imgui_user.inl
- 3rdparty/dear-imgui/imgui_widgets.cpp
- 3rdparty/dear-imgui/widgets/gizmo.h
- 3rdparty/dear-imgui/widgets/gizmo.inl
- 3rdparty/dear-imgui/widgets/markdown.h
- 3rdparty/dear-imgui/widgets/markdown.inl
- 3rdparty/dear-imgui/widgets/range_slider.inl
- 3rdparty/stb/stb_rect_pack.h
- 3rdparty/stb/stb_textedit.h
- 3rdparty/stb/stb_truetype.h
- examples/common/entry/dialog.cpp
- examples/common/entry/dialog.h
- examples/common/entry/dialog_darwin.mm
- examples/common/imgui/fs_imgui_image.bin.h
- examples/common/imgui/fs_imgui_image.sc
- examples/common/imgui/fs_ocornut_imgui.bin.h
- examples/common/imgui/imgui.cpp
- examples/common/imgui/imgui.h
- examples/common/imgui/vs_imgui_image.bin.h
- examples/common/imgui/vs_ocornut_imgui.bin.h
- examples/common/nanovg/fs_nanovg_fill.bin.h
- examples/common/nanovg/vs_nanovg_fill.bin.h
- examples/common/ps/fs_particle.bin.h
- examples/common/ps/vs_particle.bin.h

</details>



This document details how **bgfx** integrates with **Dear ImGui** (an immediate-mode GUI library) to provide efficient UI rendering. It explains the architecture, data flow, key classes such as `OcornutImguiContext`, transient buffer usage, texture handle mapping, the render pipeline, and exemplar dialog/profiler overlays provided in the examples.

## Overview

The integration implements a renderer backend bridging Dear ImGui's draw command lists to bgfx draw submissions. The interface handles ImGui input frame setup, texture management, vertex/index data submission to transient buffers, and state setup for correct UI rasterization. This modular approach enables tools, editors, and in-game debug UIs with minimal overhead.

### Data Flow Diagram

```mermaid
graph TD
    A["Application Code"] --> B["imguiBeginFrame()"]
    B --> C["OcornutImguiContext::beginFrame()"]
    C --> D["ImGui::NewFrame()"]
    A --> E["UI Definition (ImGui calls)"]
    A --> F["imguiEndFrame()"]
    F --> G["OcornutImguiContext::render(ImDrawData*)"]
    G --> H["Transient Vertex/Index Buffers"]
    G --> I["bgfx::submit(draw calls)"]
```

This flow illustrates how the app drives the ImGui context per-frame, which generates draw data that `OcornutImguiContext` renders using bgfx primitives.

Sources: [examples/common/imgui/imgui.h:34-35](), [examples/common/imgui/imgui.cpp:66-251]()

## Core Components

### OcornutImguiContext

`OcornutImguiContext` is the central struct implementing the integration. It manages ImGui's rendering lifecycle with these responsibilities:

- Maintaining bgfx state like the vertex layout `m_layout` conforming to `ImDrawVert`.
- Holding shader programs such as `m_program` and `m_imageProgram` for normal UI and image rendering.
- Handling font atlas creation and texture updates through `ImTextureData` interactions.
- Rendering ImGui draw command lists by copying vertex/index data into bgfx transient buffers and submitting draw calls.

#### Key Members

| Member          | Purpose                                                         |
|-----------------|-----------------------------------------------------------------|
| `m_program`     | Primary bgfx shader program for UI rendering                    |
| `m_imageProgram`| Specialized program enabling mipmapping for textured images    |
| `m_layout`      | `bgfx::VertexLayout` describing vertex format matching ImDrawVert |
| `u_imageLodEnabled` | Uniform controlling MIP LOD sampling in `m_imageProgram`        |
| `render(ImDrawData*)` | Main function to draw ImGui content with bgfx                |

### Texture Handle Mapping

The integration uses a custom struct `ImGui::TextureBgfx` to wrap `bgfx::TextureHandle` with additional flags and mipmap level metadata:

```cpp
struct TextureBgfx
{
    bgfx::TextureHandle handle;
    uint8_t  flags;   // Alpha blend etc.
    uint8_t  mip;     // Mip level
    uint32_t unused;
};
```

This struct is type-punned via `bx::bitCast` into `ImTextureID` used by ImGui draw commands. During rendering, the texture handle is extracted from `cmd->GetTexID()` via a `bitCast` back to `TextureBgfx`.

This design enables passing rich texture information (bgfx handles plus sampling flags) seamlessly inside ImGui's draw commands.

```mermaid
classDiagram
    class TextureBgfx {
        +bgfx::TextureHandle handle
        +uint8_t flags
        +uint8_t mip
        +uint32_t unused
    }
    class ImDrawCmd {
        +ImTextureID TextureId
        +GetTexID() ImTextureID
    }
    TextureBgfx <.. "bitCast to" ImDrawCmd : ImTextureID
```

Sources: [examples/common/imgui/imgui.h:45-51](), [examples/common/imgui/imgui.cpp:206-211]()

## Rendering Pipeline

### Transient Buffer Usage

Rendering ImGui draw lists involves streaming vertex and index data each frame. To avoid per-frame buffer creation and expensive GPU resource updates, transient buffers are used:

1. For each command list in `ImDrawData`, the vertex and index count are checked against transient buffer availability via `checkAvailTransientBuffers`.

2. Transient vertex and index buffers are allocated using `bgfx::allocTransientVertexBuffer` and `bgfx::allocTransientIndexBuffer`.

3. ImGui's vertex/index buffers (`drawList->VtxBuffer` and `drawList->IdxBuffer`) are copied into these transient buffers.

4. These buffers are then used to issue draw calls with appropriate scissor rectangles and textures.

This approach allows efficient uploading and rendering without costly buffer recreations.

### Render State and Draw Submission

During rendering for each draw command:

- The render state is set with blending enabled (`BGFX_STATE_BLEND_FUNC(BGFX_STATE_BLEND_SRC_ALPHA, BGFX_STATE_BLEND_INV_SRC_ALPHA)`) for proper alpha composition.

- The texture handle extracted from `ImTextureID` is bound.

- If mipmapping is used (indicated via texture flags), the specialized `m_imageProgram` is used along with the uniform `u_imageLodEnabled` to enable mip LOD sampling.

- Scissor rectangles are transformed from ImGui clip rects (which are in framebuffer coordinates) and applied via `bgfx::setScissor`.

- The command is finally submitted with `encoder->submit(m_viewId, program)`.

The view ID (`m_viewId`) is configured with an orthographic projection matching ImGui's display dimensions for 2D UI rendering.

```mermaid
sequenceDiagram
    participant OC as OcornutImguiContext::render
    participant BGFX as bgfx API

    OC->>OC: Iterate ImDrawData CmdLists
    loop For each ImDrawCmd in list
        OC->>BGFX: checkAvailTransientBuffers for vertex/index
        OC->>BGFX: allocTransientVertexBuffer
        OC->>BGFX: allocTransientIndexBuffer
        OC->>OC: copy ImDrawVert and ImDrawIdx data to transient buffers
        OC->>BGFX: setScissor based on clip rect
        OC->>BGFX: setTexture from ImTextureID (bitCast TextureBgfx)
        OC->>BGFX: setRenderState (blend, msaa, etc.)
        OC->>BGFX: encoder->submit(viewId, program)
    end
```

Sources: [examples/common/imgui/imgui.cpp:162-251]()

## Integration Features

### Built-in Fonts and Icon Merging

The integration loads several fonts at creation:

- **Roboto Regular** and **Roboto Mono**: Primary typefaces used for UI text. Embedded as headers in the examples.

- **Icon Fonts**: Kenney and Font Awesome icon packs are merged into the font atlas alongside text ranges. This allows rendering icons in the UI.

This font merging is done by defining arrays of `FontRangeMerge` struct containing font data and unicode ranges, passed to ImGui font atlas during initialization.

### Texture Handle Utilities

The header `examples/common/imgui/imgui.h` provides helper inline functions to simplify usage of bgfx textures with ImGui widgets:

- `ImGui::toId(bgfx::TextureHandle, flags, mip)` converts a bgfx texture handle into an `ImTextureID` carrying flags like alpha blending and mip level.

- `ImGui::Image()` wraps `ImGui::ImageWithBg()` passing the converted ID with default tint and borders.

- `ImGui::ImageButton()` variants wrap buttons showing bgfx textures with ease.

These utility functions abstract away the bit casting details and present idiomatic ImGui usage.

### Example Dialog and Profiler Overlay

The bgfx examples expose a dialog API (`showExampleDialog()`) that uses ImGui to render a standardized error or about overlay. This dialog can show errors or messages on top of the rendering view with a semi-transparent background.

Such overlays utilize the ImGui integration to synchronize text rendering, input response, and the overall UI lifecycle using the same context.

Sources: [examples/common/imgui/imgui.h:38]()

## Implementation Reference

### Key Files and Locations

| File Path                          | Description                               |
|-----------------------------------|-------------------------------------------|
| `examples/common/imgui/imgui.cpp` | Main bgfx-ImGui integration, renderer, texture, font setup |
| `examples/common/imgui/imgui.h`   | Public API wrappers, texture helpers, font icon ranges  |
| `3rdparty/dear-imgui/imgui.cpp`  | Dear ImGui core (upstream dependency)    |
| `examples/common/imgui/vs_ocornut_imgui.sc` | Vertex shader for UI rendering          |
| `examples/common/imgui/fs_ocornut_imgui.sc` | Fragment shader for UI rendering        |

### Usage: Initialization and Frame Lifecycle

The integration exposes these main API calls:

```cpp
// Initialization
imguiCreate(float fontSize = 18.0f, bx::AllocatorI* allocator = nullptr);

// Per-frame (poll input, start frame)
imguiBeginFrame(int32_t mouseX, int32_t mouseY, uint8_t mouseButtons, int32_t scroll, uint16_t width, uint16_t height, int inputChar = -1, bgfx::ViewId view = 255);

// ImGui UI calls here (e.g. ImGui::Button, ImGui::Text, etc.)

// End frame and render UI
imguiEndFrame();

// Cleanup on shutdown
imguiDestroy();
```

This pattern integrates seamlessly into a typical bgfx application frame update loop.

Sources: [examples/common/imgui/imgui.h:31-35]()

---

# Summary Diagrams Connecting Concepts to Code

### Natural Language to Code Entities - ImGui Render Flow

```mermaid
graph TD
    ImGuiFrame["ImGui Frame Begin"] -->|NewFrame()| OcornutImguiContext_BeginFrame["OcornutImguiContext::beginFrame()"]
    UserUI["User UI Calls (e.g. Button)"] -->|Build DrawLists| ImGuiDrawData["ImDrawData (Draw Lists)"]
    ImGuiDrawData -->|render()| OcornutImguiContext_Render["OcornutImguiContext::render()"]

    OcornutImguiContext_Render -->|Allocate| TransientBuffers["bgfx::TransientVertexBuffer/IndexBuffer"]
    OcornutImguiContext_Render -->|Set State| BgfxSetState["bgfx::setScissor(), setTexture(), setState()"]
    OcornutImguiContext_Render -->|Submit| bgfxSubmit["bgfx::Encoder::submit()"]
```

### Texture Handle Conversion and Use in bgfx ImGui

```mermaid
graph TD
    BgfxTexture["bgfx::TextureHandle"] -->|Wrap with flags & mip| TextureBgfx["ImGui::TextureBgfx (struct)"]
    TextureBgfx -->|bitCast| ImTextureID["ImTextureID (void* opaque)"]

    ImDrawCmd["ImDrawCmd"] -->|GetTexID()| ImTextureID
    ImTextureID -->|bitCast back| TextureBgfxUse["Extract Texture Handle & flags"]

    TextureBgfxUse -->|Set Texture for Draw| bgfxSetTexture["bgfx::setTexture(view, sampler, texture)"]
```

---

Sources:  
- [examples/common/imgui/imgui.cpp:66-251](),  
- [examples/common/imgui/imgui.h:45-51](), [examples/common/imgui/imgui.h:54-65](), [examples/common/imgui/imgui.cpp:68-244](),  
- [3rdparty/dear-imgui/imgui.cpp:1-250](),  
- [examples/common/imgui/imgui.h:31-35]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/sdf/LICENSE.txt
- 3rdparty/sdf/sdf.h
- examples/02-metaballs/fs_metaballs.bin.h
- examples/02-metaballs/vs_metaballs.bin.h
- examples/10-font/font.cpp
- examples/11-fontsdf/fontsdf.cpp
- examples/12-lod/lod.cpp
- examples/17-drawstress/fs_drawstress.bin.h
- examples/17-drawstress/vs_drawstress.bin.h
- examples/20-nanovg/blendish.h
- examples/20-nanovg/nanovg.cpp
- examples/20-nanovg/screenshot.png
- examples/24-nbody/nbody.cpp
- examples/26-occlusion/occlusion.cpp
- examples/common/camera.cpp
- examples/common/camera.h
- examples/common/cube_atlas.cpp
- examples/common/cube_atlas.h
- examples/common/debugdraw/fs_debugdraw_fill.bin.h
- examples/common/debugdraw/fs_debugdraw_fill_lit.bin.h
- examples/common/debugdraw/fs_debugdraw_fill_texture.bin.h
- examples/common/debugdraw/fs_debugdraw_lines.bin.h
- examples/common/debugdraw/fs_debugdraw_lines_stipple.bin.h
- examples/common/debugdraw/vs_debugdraw_fill.bin.h
- examples/common/debugdraw/vs_debugdraw_fill_lit.bin.h
- examples/common/debugdraw/vs_debugdraw_fill_lit_mesh.bin.h
- examples/common/debugdraw/vs_debugdraw_fill_mesh.bin.h
- examples/common/debugdraw/vs_debugdraw_fill_texture.bin.h
- examples/common/debugdraw/vs_debugdraw_lines.bin.h
- examples/common/debugdraw/vs_debugdraw_lines_stipple.bin.h
- examples/common/font/font_manager.cpp
- examples/common/font/font_manager.h
- examples/common/font/fs_font_basic.bin.h
- examples/common/font/fs_font_distance_field.bin.h
- examples/common/font/fs_font_distance_field_subpixel.bin.h
- examples/common/font/text_buffer_manager.cpp
- examples/common/font/text_buffer_manager.h
- examples/common/font/text_metrics.cpp
- examples/common/font/text_metrics.h
- examples/common/font/vs_font_basic.bin.h
- examples/common/font/vs_font_distance_field.bin.h
- examples/common/font/vs_font_distance_field_subpixel.bin.h
- examples/common/nanovg/fontstash.h
- examples/common/nanovg/nanovg.cpp
- examples/common/nanovg/nanovg.h
- examples/common/nanovg/nanovg_bgfx.cpp
- examples/common/nanovg/nanovg_bgfx.h
- examples/runtime/images/blender_icons16.png

</details>



The bgfx Common Utilities provide helper systems and tools that simplify application development for common graphics-related tasks. These utilities are not part of the core bgfx API, but they offer reusable components for common graphics development needs shared across the library's examples.

This page documents key utility systems available under `examples/common`, including debug drawing, font rendering, NanoVG vector graphics integration, particle systems, camera management, and related cross-cutting concerns.

---

## Overview

The Common Utilities act as foundational building blocks for typical bgfx applications by encapsulating complex functionality into reusable components that integrate with bgfx rendering.

### Utility Systems and Code Entities Mapping

```mermaid
graph TD
    classDef code font-family:monospace,stroke-width:2px;

    subgraph Entry_and_Input
        AppI["entry::AppI"]:::code
        InputBinding["entry::InputBinding"]:::code
        CmdContext["entry::CmdContext"]:::code
    end

    subgraph Graphics_Utilities
        DebugDrawEncoder["DebugDrawEncoder"]:::code
        NVGCreate["nvgCreate"]:::code
        FontManager["FontManager"]:::code
        ParticleSystem["ParticleSystem"]:::code
        Camera["cameraCreate / cameraUpdate"]:::code
        Atlas["Atlas"]:::code
    end

    subgraph Resource_Loading
        Utils["bgfx_utils.h"]:::code
        LoadShader["loadShader()"]:::code
        LoadTexture["loadTexture()"]:::code
    end

    AppI --> InputBinding
    AppI --> DebugDrawEncoder
    AppI --> NVGCreate
    AppI --> FontManager
    AppI --> ParticleSystem
    AppI --> Camera
    Utils --> LoadShader
    Utils --> LoadTexture
    Atlas -.-> FontManager
    FontManager -.-> Atlas
```

Sources:  
- [examples/common/debugdraw/debugdraw.h:50-199]()  
- [examples/common/nanovg/nanovg_bgfx.cpp:1-262]()  
- [examples/common/font/font_manager.cpp:1-216]()  
- [examples/common/font/text_buffer_manager.cpp:1-256]()  
- [examples/common/cube_atlas.cpp:1-271]()  
- [examples/24-nbody/nbody.cpp:1-232]()  
- [examples/32-particles/particles.cpp:1-111]()  

---

## Entry and Platform Abstraction

The `entry` namespace abstracts cross-platform window creation, input event handling, and application lifecycle management. This system provides unified access to platform-specific APIs (Windows, X11, Cocoa, SDL, GLFW, etc.), allowing example applications to operate uniformly across platforms.

### Key Components

- **AppI**: The base interface for example applications, facilitating lifecycle hooks such as `init()`, `shutdown()`, and `update()` [examples/11-fontsdf/fontsdf.cpp:37-43]().

- **processEvents**: A helper function that drives event polling and input state updates, including management of debug toggles and resizing [examples/11-fontsdf/fontsdf.cpp:144-156]().

---

## Debug Drawing

The Debug Drawing utility is a minimalistic system for easy rendering of diagnostic graphics primitives, useful for visualizing geometry, bounding volumes, and debug information.

### Architecture and Components

```mermaid
classDiagram
    class DebugDrawEncoder {
        +begin(viewId:uint8_t, depthTestLess:bool, encoder:bgfx::Encoder*)
        +end()
        +setColor(abgr:uint32_t)
        +setTransform(mtx:float[16])
        +drawAxis(x:float, y:float, z:float, len:float)
        +drawGrid(normal:float[3], center:float[3], size:float, step:float)
        +drawSphere(center:float[3], radius:float)
        +drawAABB(min:float[3], max:float[3])
    }
    
    class DebugVertex {
        +m_x:float
        +m_y:float
        +m_z:float
        +m_len:float
        +m_abgr:uint32_t
    }

    DebugDrawEncoder --> DebugVertex : submits vertex data
```

### Features

- **Shape Drawing**: Supports common primitives such as spheres, cubes, cones, cylinders, grids, and axes for comprehensive debug scenarios [examples/common/debugdraw/debugdraw.cpp:150-200]().

- **State Management**: The encoder maintains drawing state such as current color and transformation matrix affecting subsequent draw calls [examples/common/debugdraw/debugdraw.h:82-97]().

- **Vertex Layouts**: Uses specialized vertex layouts like `DebugVertex`, `DebugUvVertex`, and `DebugShapeVertex` optimized for debug rendering [examples/common/debugdraw/debugdraw.cpp:20-90]().

- **Level of Detail (LOD)**: Shapes like circles and spheres support adjustable LOD to control vertex density [examples/common/debugdraw/debugdraw.cpp:140-165]().

Sources:  
- [examples/common/debugdraw/debugdraw.h:50-199]()  
- [examples/common/debugdraw/debugdraw.cpp:20-200]()  

---

## Font and Text Rendering

The font system supports TrueType font loading via `stb_truetype`, glyph rasterization (including Signed Distance Field glyphs), glyph caching in texture atlases, and text buffer management for efficient rendering.

### Architecture and Core Classes

- **TrueTypeFont**: Wraps `stb_truetype` functionality for initializing fonts, obtaining font metrics, and baking glyphs either as alpha bitmaps or SDFs (for high quality scaling) [examples/common/font/font_manager.cpp:28-201]().

- **FontManager**: Manages font faces, glyph caching, and holds shared texture atlas(es). Allows preloading glyphs to improve rendering performance [examples/common/font/font_manager.cpp:205-240]().

- **TextBufferManager**: Manages creation and rendering of text buffers with flexible buffer types (Static, Dynamic, Transient), handling text layout, color, and styled effects like outlines and drop shadows [examples/common/font/text_buffer_manager.cpp:59-256]().

### Font Types and Shaders

| Font Type                | Description                                    | Example Usage                                           |
|--------------------------|------------------------------------------------|---------------------------------------------------------|
| `FONT_TYPE_ALPHA`        | Standard alpha-blended glyphs                   | Used in basic font example and static buffers [10-font/font.cpp:133-156]()     |
| `FONT_TYPE_DISTANCE`     | Signed Distance Field glyphs for scale quality | Used in SDF font example [11-fontsdf/fontsdf.cpp:105]()                         |

The system utilizes diverse shader programs for rendering fonts with effects such as subpixel anti-aliasing, outline, drop shadow, and combinations thereof [examples/common/font/text_buffer_manager.cpp:18-55]().

### Text Styling

The TextBuffer API supports advanced style flags including:
- Overline, underline, strike-through, background color, outline, drop shadows.
- Dynamic control of outline width, shadow color, shadow offset, and softness.

Sources:  
- [examples/common/font/font_manager.cpp:28-201]()  
- [examples/common/font/text_buffer_manager.cpp:59-256]()  
- [examples/10-font/font.cpp:130-180]()  
- [examples/11-fontsdf/fontsdf.cpp:100-120]()  

---

## NanoVG Integration

bgfx integrates the NanoVG vector graphics library by providing a backend implementation (`nanovg_bgfx.cpp`) which translates NanoVG's immediate-mode drawing into bgfx draw calls.

### Implementation Details

- **Shader Management**: The integration embeds vertex and fragment shaders (`vs_nanovg_fill`, `fs_nanovg_fill`) specially crafted for NanoVG's fill operations [examples/common/nanovg/nanovg_bgfx.cpp:38-47]().

- **Uniform Handling**: Manages uniforms like `u_scissorMat`, `u_paintMat`, `u_innerCol`, `u_outerCol` to enable paint transforms, scissor clipping, gradient fills, and other effects [examples/common/nanovg/nanovg_bgfx.cpp:127-141]().

- **Context State**: The internal `GLNVGcontext` structure tracks textures, paths, calls, vertex and uniform buffers per frame, handling batching and draw submission [examples/common/nanovg/nanovg_bgfx.cpp:127-172]().

- **Drawing Utilities**: Example UI drawing functions for windows, labels, search boxes, and dropdowns implemented using NanoVG primitives demonstrate practical usage [examples/20-nanovg/nanovg.cpp:70-175]().

Sources:  
- [examples/common/nanovg/nanovg_bgfx.cpp:1-262]()  
- [examples/20-nanovg/nanovg.cpp:80-175]()  

---

## Particle System

The Particle System example demonstrates a flexible system for CPU-simulated, GPU-rendered particles suitable for fire, smoke, and other effects.

### Components and Data Flow

- **Emitter**: Configures particle spawn shape (e.g., Sphere, Hemisphere, Circle, Disc, Rect), direction (Up, Outward), and lifecycle parameters [examples/32-particles/particles.cpp:86-93]().

- **EmitterUniforms**: Provides buffers describing particle lifespan, scaling, color gradients, and transitions, often using easing functions for smooth changes over particle life [examples/32-particles/particles.cpp:88-101]().

- **Simulation Update**: Emitters update particles per frame, spawning new particles, advancing positions based on parameters, and submitting draw calls with bgfx [examples/32-particles/particles.cpp:104-111]().

Sources:  
- [examples/32-particles/particles.cpp:23-111]()  

---

## Atlas Management

The Atlas utility implements a rectangle packing system to aggregate multiple small images or glyphs efficiently into a large texture atlas.

### Rectangle Packer

- Implements a skyline-based packing heuristic to place rectangles efficiently while minimizing wasted space [examples/common/cube_atlas.cpp:14-67]().

- Maintains data structures for skyline nodes that track the current surface topology to place new rectangles [examples/common/cube_atlas.cpp:50-67]().

### Atlas Layers

- Supports multiple packed layers, including cube map faces, to manage 2D or cubemap texture atlases for glyphs or other sprites [examples/common/cube_atlas.cpp:246-279]().

- Provides API to add new regions (rectangles) and query usage statistics like surface usage ratio [examples/common/cube_atlas.cpp:69-167]().

Sources:  
- [examples/common/cube_atlas.cpp:14-167]()  
- [examples/common/cube_atlas.cpp:246-279]()  

---

## Camera System

The camera utility offers a basic implementation for 3D camera management commonly used across bgfx examples.

### Key Functions

- `cameraCreate()`: Initializes camera state with default parameters [examples/32-particles/particles.cpp:294]().

- `cameraUpdate()`: Integrates input events (mouse, keyboard) to adjust view and projection matrices dynamically [examples/32-particles/particles.cpp:296-298]().

- `cameraSetPosition()`: Sets the world-space position of the camera, supporting first-person shooter (FPS) or orbit style camera modes [examples/32-particles/particles.cpp:296]().

Sources:  
- [examples/32-particles/particles.cpp:294-298]()  

---

# Summary Diagram: Major Common Utility Systems to Code Entities

```mermaid
graph TD
    subgraph Common Utilities
        DD[DebugDrawEncoder]
        FM[FontManager]
        TBM[TextBufferManager]
        NVG[NanoVG integration]
        PS[ParticleSystem]
        CAM[Camera System]
        ATLAS[Atlas]
    end

    DD -->|Primitives & State| debugdraw_h[debugdraw.h + debugdraw.cpp]
    FM -->|Font Loading & Raster| font_manager_cpp[font_manager.cpp]
    TBM -->|Text Buffers & Styling| text_buffer_manager_cpp[text_buffer_manager.cpp]
    NVG -->|VG Drawing & Shaders| nanovg_bgfx_cpp[nanovg_bgfx.cpp]
    PS -->|Particle emitters & simulation| particles_cpp[particles.cpp]
    CAM -->|View & Input| camera_cpp[camera.cpp]
    ATLAS -->|Packing & Texture Atlas| cube_atlas_cpp[cube_atlas.cpp]
```

---

# Summary Diagram: Utilities in Example Application Context

```mermaid
graph TD
    App[entry::AppI derived example] --> DD[DebugDrawEncoder]
    App --> NVG[nvgCreate + NVGcontext]
    App --> FM[FontManager]
    App --> PS[ParticleSystem]
    App --> CAM[Camera System]

    FM --> TBM[TextBufferManager] --> bgfx[bgfx::submit()]
    NVG --> bgfx
    DD --> bgfx
    PS --> bgfx
    CAM ..|matrix update|.. bgfx

    ATLAS -.-> FM
    TBM -.-> FM
```

---

This completes the documentation for the bgfx Common Utilities, providing a foundational overview and technical details of crucial helper systems that support debugging, font rendering, vector graphics, particles, camera control, and texture atlas management in bgfx example applications.

---

Sources:  
- [examples/common/debugdraw/debugdraw.h:50-199]()  
- [examples/common/debugdraw/debugdraw.cpp:20-200]()  
- [examples/common/font/font_manager.cpp:28-201]()  
- [examples/common/font/text_buffer_manager.cpp:59-256]()  
- [examples/common/nanovg/nanovg_bgfx.cpp:1-262]()  
- [examples/20-nanovg/nanovg.cpp:70-175]()  
- [examples/32-particles/particles.cpp:23-111]()  
- [examples/common/cube_atlas.cpp:14-167]()  
- [examples/common/cube_atlas.cpp:246-279]()  
- [examples/32-particles/particles.cpp:294-298]()

---

# Page: Rendering Techniques

# Rendering Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/06-bump/vs_bump.sc
- examples/06-bump/vs_bump_instanced.sc
- examples/09-hdr/hdr.cpp
- examples/13-stencil/stencil.cpp
- examples/14-shadowvolumes/shadowvolumes.cpp
- examples/15-shadowmaps-simple/shadowmaps_simple.cpp
- examples/16-shadowmaps/shadowmaps.cpp
- examples/18-ibl/fs_ibl_mesh.sc
- examples/18-ibl/fs_ibl_skybox.sc
- examples/18-ibl/ibl.cpp
- examples/18-ibl/vs_ibl_skybox.sc
- examples/19-oit/oit.cpp
- examples/21-deferred/common.sh
- examples/21-deferred/deferred.cpp
- examples/21-deferred/fs_deferred_clear_uav.sc
- examples/21-deferred/fs_deferred_combine_ta.sc
- examples/21-deferred/fs_deferred_debug_ta.sc
- examples/21-deferred/fs_deferred_light.sc
- examples/21-deferred/fs_deferred_light_ta.sc
- examples/21-deferred/fs_deferred_light_uav.sc
- examples/27-terrain/terrain.cpp
- examples/28-wireframe/wireframe.cpp
- examples/30-picking/picking.cpp
- examples/31-rsm/reflectiveshadowmap.cpp
- examples/33-pom/pom.cpp
- examples/33-pom/vs_pom.sc
- examples/37-gpudrivenrendering/cs_gdr_downscale_hi_z.sc
- examples/37-gpudrivenrendering/cs_gdr_occlude_props.sc
- examples/37-gpudrivenrendering/cs_gdr_stream_compaction.sc
- examples/37-gpudrivenrendering/fs_gdr_instanced_indirect_rendering.sc
- examples/37-gpudrivenrendering/gpudrivenrendering.cpp
- examples/37-gpudrivenrendering/vs_gdr_instanced_indirect_rendering.sc
- examples/37-gpudrivenrendering/vs_gdr_render_occlusion.sc
- examples/38-bloom/bloom.cpp
- examples/39-assao/assao.cpp
- examples/40-svt/fs_vt_mip.sc
- examples/40-svt/fs_vt_unlit.sc
- examples/40-svt/makefile
- examples/40-svt/screenshot.png
- examples/40-svt/svt.cpp
- examples/40-svt/varying.def.sc
- examples/40-svt/virtualtexture.sh
- examples/40-svt/vs_vt_generic.sc
- examples/40-svt/vt.cpp
- examples/40-svt/vt.h
- examples/41-tess/cs_terrain_init.sc
- examples/41-tess/cs_terrain_lod.sc
- examples/41-tess/cs_terrain_update_draw.sc
- examples/41-tess/cs_terrain_update_indirect.sc
- examples/41-tess/fcull.sh
- examples/41-tess/fs_terrain_render.sc
- examples/41-tess/fs_terrain_render_normal.sc
- examples/41-tess/isubd.sh
- examples/41-tess/terrain_common.sh
- examples/41-tess/tess.cpp
- examples/41-tess/vs_terrain_render.sc
- examples/43-denoise/denoise.cpp
- examples/43-denoise/fs_denoise_gbuffer.sc
- examples/43-denoise/vs_denoise_gbuffer.sc
- examples/44-sss/screen_space_shadows.cpp
- examples/45-bokeh/bokeh.cpp
- examples/46-fsr/app.cpp
- examples/46-fsr/ffx_a.h
- examples/46-fsr/ffx_fsr1.h
- examples/46-fsr/fsr.cpp
- examples/46-fsr/fsr.h
- examples/runtime/shaders/glsl/fs_deferred_clear_uav.bin
- examples/runtime/shaders/glsl/fs_deferred_light_uav.bin
- examples/runtime/shaders/glsl/fs_ibl_skybox.bin

</details>



This page explores advanced rendering techniques demonstrated in the bgfx examples. These techniques range from fundamental lighting and shadow algorithms to modern post-processing and GPU-driven pipelines, all implemented using bgfx's cross-platform abstraction.

## Introduction

The bgfx rendering library includes a comprehensive suite of examples that serve as reference implementations for modern graphics techniques. These are designed to be API-agnostic, leveraging the `bgfx::RendererContextI` abstractions to run on Vulkan, DirectX, Metal, and OpenGL.

Key technique categories covered:

- **Shadows**: Shadow Volumes, Shadow Maps (CSM, VSM, ESM, PCSS).
- **Lighting**: HDR, Image-Based Lighting (IBL), Deferred Shading.
- **Post-Processing**: Bloom, Bokeh, FSR, Denoising.
- **Geometry**: Instancing, Tessellation, Virtual Texturing, GPU-driven rendering.

Sources:  
[examples/14-shadowvolumes/shadowvolumes.cpp:1-40]()  
[examples/09-hdr/hdr.cpp:1-40]()  
[examples/21-deferred/deferred.cpp:1-30]()

---

## Shadow Techniques

### Shadow Volumes

Shadow volumes generate precise hard shadows by extruding the occluding geometry's silhouette away from the light source. The bgfx example implements the "Depth Fail" technique (Carmack's Reverse), ensuring robustness even when the camera is inside shadow volumes.

The implementation involves:

- Extracting silhouette edges from the geometry relative to light position, utilizing `bx::Vec3` for vector math.
- Extruding these silhouette edges along the light vector to create shadow volume geometry.
- Rendering these shadow volumes into the stencil buffer using stencil increment/decrement operations.
- In the final light pass, fragments passing the stencil test (count == 0) receive lighting.

Key data structures:

- `PosNormalTexcoordVertex`: Defines the vertex layout for positions, normals, and texture coordinates.  
- `Uniforms`: Contains shader uniforms to control parameters like ambient, diffuse lighting, and stencil operations.

Important functions like `setViewClearMask` and stencil state manipulation configure stencil buffer operations.

```mermaid
flowchart TD
    subgraph "Shadow Volume Pipeline"
        S1["Silhouette Extraction (bx::Vec3 math)"] --> S2["Extrude Geometry (ShadowVolumeAlgorithm)"]
        S2 --> S3["Fill Stencil Buffer (Stencil Increment/Decrement)"]
        S3 --> S4["Final Lighting Pass (Stencil Test == 0)"]
    end

    subgraph "Code Entities"
        V["PosNormalTexcoordVertex"]
        U["Uniforms"]
        F["setViewClearMask()"]
    end

    S1 --> V
    S2 --> V
    S3 --> F
    S4 --> U
```

Sources:  
[examples/14-shadowvolumes/shadowvolumes.cpp:44-64]()  
[examples/14-shadowvolumes/shadowvolumes.cpp:92-102]()  
[examples/14-shadowvolumes/shadowvolumes.cpp:172-236]()

---

### Shadow Maps

Shadow mapping is realized with multiple techniques to balance quality and performance:

| Technique          | Enum in Code          | Description                                    |
|--------------------|----------------------|------------------------------------------------|
| **PCF**            | `SmImpl::PCF`         | Percentage Closer Filtering for soft shadow edges. |
| **VSM**            | `SmImpl::VSM`         | Variance Shadow Maps using depth variance for filtering. |
| **ESM**            | `SmImpl::ESM`         | Exponential Shadow Maps to reduce light bleeding. |
| **CSM**            | `SmType::Cascade`     | Cascaded Shadow Maps for large directional lights with multiple splits.|

Shadow map rendering views are set up with distinct IDs (`RENDERVIEW_SHADOWMAP_0_ID`, `RENDERVIEW_SHADOWMAP_1_ID`, etc.) corresponding to different shadow map splits or cascades. Light matrices and texture samplers are passed as uniforms (`s_shadowMap`, `u_lightPos`, `u_lightMtx`) for shadow comparison.

The code contains utility functions like `mtxShadow` to compute shadow projection matrices and supports blur passes on shadow maps to simulate softness.

```mermaid
flowchart TD
    SM["Shadow Map Generation"]
    SM --> Blur["Blur Pass (V/H blur)"]
    Blur --> Scene["Scene Draw with Shadow Map Sampling"]
    SM --- Uniforms["Uniforms (u_lightPos, u_lightMtx, s_shadowMap)"]

    subgraph "View IDs"
        SM -.-> SV0["RENDERVIEW_SHADOWMAP_0_ID"]
        SM -.-> SV1["RENDERVIEW_SHADOWMAP_1_ID"]
        SM -.-> SV2["RENDERVIEW_SHADOWMAP_2_ID"]
    end
```

Sources:  
[examples/16-shadowmaps/shadowmaps.cpp:50-61]()  
[examples/16-shadowmaps/shadowmaps.cpp:85-108]()

---

## Lighting and Shading

### High Dynamic Range (HDR)

HDR rendering is implemented by rendering scene lighting to an HDR render target (`RGBA16F`) with brightness values exceeding the conventional [0,1] range, followed by tone mapping.

The HDR pipeline stages:

1. **Scene Rendering**: Geometry rendered to high precision floating-point targets.
2. **Luminance Downsampling**: The HDR target is downsampled repeatedly (using 4x4 or 2x2 kernel offsets) to produce mip-levels of Luminance textures, culminating in a 1x1 luminance texture representing average scene brightness.
3. **Bright Pass & Gaussian Blur**: Extracts bright areas and applies blur to create bloom.
4. **Tone Mapping**: Combines original scene and bloom with exposure control.

Key handle types:

- Frame buffers: for luminance levels (`m_lum[0..4]`), bright areas (`m_bright`), and blur pass (`m_blur`).
- Uniforms and samplers like `s_texCube`, `s_texColor`, `s_texLum`, `u_mtx`, `u_tonemap`.

The uniform setting functions control filter offsets as per texture size for downsampling.

```mermaid
graph LR
    Scene["Scene Pass (HDR, RGBA16F)"] --> Lum["Luminance Downsampling mip chain"]
    Lum --> Avg["1x1 Average Luminance"]
    Scene --> Bright["Bright Pass Extraction"]
    Bright --> Blur["Gaussian Blur Pass"]
    Blur --> Composite["Tone Mapping Pass"]
    Avg --> Composite
```

Sources:  
[examples/09-hdr/hdr.cpp:94-134]()  
[examples/09-hdr/hdr.cpp:177-193]()  
[examples/09-hdr/hdr.cpp:199-216]()

---

### Image-Based Lighting (IBL)

IBL leverages environment maps for ambient lighting and realistic reflections. The example includes:

- Pre-filtered **Diffuse Irradiance Cubemap** (`m_texIrr`).
- Pre-filtered **Specular Radiance Cubemap** (LOD mipmaps represent roughness levels).
- A **BRDF Lookup Texture** used in the shader for Fresnel and energy conservation calculations.

Uniforms are consolidated in a `Uniforms` struct with an array of 12 `Vec4`s for parameters such as glossiness, exposure, reflectivity, and booleans for toggling diffuse/specular IBL.

Key operations occur in shader code but controlled from C++ by updating uniforms and binding cube map textures (`s_texColor`, `s_texLum`, etc.).

```mermaid
graph TD
    EnvMap["Environment Cube Map"] --> DiffuseIrradiance["Diffuse Irradiance Cubemap"]
    EnvMap --> SpecularRadiance["Specular Radiance Cubemap (LOD)"]
    BRDFLUT["BRDF Lookup Texture"]
    DiffuseIrradiance --> Shader["BRDF + IBL Shaders"]
    SpecularRadiance --> Shader
    BRDFLUT --> Shader
```

Sources:  
[examples/18-ibl/ibl.cpp:148-177]()  
[examples/18-ibl/ibl.cpp:22-67]()

---

### Deferred Shading

Deferred shading separates geometry rendering from lighting. The pipeline consists of:

- **G-Buffer Pass**: The scene is rendered into multiple render targets encoding attributes like positions, normals, albedo, and depth.
- **Lighting Pass**: Lighting computations are performed using the G-Buffer textures, evaluating multiple light types efficiently.
- **Combine Pass**: Final composition of lit scene with other effects.

Important view IDs define passes, e.g., `kRenderPassGeometry` (geometry), `kRenderPassLight` (lighting), `kRenderPassCombine` (final blending).

Key data types include:

- `PosNormalTangentTexcoordVertex`: Vertex layout combining position, normal, tangent, and texcoord.
- G-Buffer created using `bgfx::createFrameBuffer` with multiple attachments.
- Light volumes rendered as instanced spheres with directional, point, and spot light data.

```mermaid
flowchart TD
    subgraph "Deferred Pipeline"
        GBufferPass["G-Buffer Pass"]
        LightingPass["Lighting Pass"]
        CombinePass["Final Combine Pass"]
    end

    GBufferPass --> LightingPass
    LightingPass --> CombinePass

    subgraph "Code Entities"
        VB["PosNormalTangentTexcoordVertex"]
        FB["bgfx::FrameBufferHandle (G-Buffer)"]
        kPassG["kRenderPassGeometry"]
        kPassL["kRenderPassLight"]
    end

    GBufferPass --> VB
    GBufferPass --> FB
    GBufferPass -.-> kPassG
    LightingPass -.-> kPassL
```

Sources:  
[examples/21-deferred/deferred.cpp:15-20]()  
[examples/21-deferred/deferred.cpp:22-46]()  
[examples/21-deferred/deferred.cpp:228-242]()

---

## Post-Processing

### FidelityFX Super Resolution (FSR)

The FSR example integrates AMD's FidelityFX Super Resolution for efficient spatio-temporal upscaling. It uses compute shaders to implement:

- **EASU** (Edge-Adaptive Spatial Upsampling): Edge-aware spatial upscaling.
- **RCAS** (Robust Contrast-Adaptive Sharpening): Adaptive sharpening pass.

Implementation involves:

- Compute shader dispatches.
- Uniforms controlling framebuffer sizes and upscaling parameters.
- Target texture bind and resolve to screen.

Due to length, detailed functions are in `examples/46-fsr/fsr.cpp`.

Sources:  
[examples/46-fsr/fsr.cpp:1-100]()

---

### Denoising and Bokeh

- **Denoising**: Implements spatio-temporal filtering to clean noisy images from stochastic effects or ray tracing data. It uses ping-pong framebuffers and temporal blending.  
- **Bokeh**: Depth of Field (DoF) simulation with stylized hexagonal (or circular) blur kernels for out-of-focus regions using post-process passes.  
- **Bloom**: Extract bright highlights, downsample, apply Gaussian blur, then blend back via additive instructions.

All these execute as full-screen passes manipulating framebuffers and textures.

Sources:  
[examples/43-denoise/denoise.cpp]()  
[examples/45-bokeh/bokeh.cpp]()  
[examples/38-bloom/bloom.cpp]()

---

## Advanced Geometry Techniques

### GPU-Driven Rendering

GPU-driven rendering offloads culling and draw command generation from the CPU to the GPU by:

- Rendering a hierarchical Z-buffer (Hi-Z) for occlusion culling (`RENDER_PASS_HIZ_ID`).
- Using compute shaders to compact visible instances and generate indirect draw calls.
- Rendering with `bgfx::submit` using indirect buffers.

The per-instance `InstanceData` includes world transform and bounding boxes. The pipeline is split into passes such as:

- Hi-Z buffer downscale  
- Occlusion query pass  
- Stream compaction pass  
- Main rendering pass

```mermaid
flowchart LR
    HiZ["Hi-Z Buffer"] --> Occlude["Occlusion Query (Compute)"] --> Compact["Stream Compaction (Compute)"] --> Render["Main Draw Pass (Indirect Draw)"]

    subgraph "Data Structures"
        Instance["InstanceData (world, bbox)"]
        Prop["Prop (mesh, material)"]
    end

    Instance --> Occlude
    Prop --> Render
```

Sources:  
[examples/37-gpudrivenrendering/gpudrivenrendering.cpp:21-25]()

---

### Virtual Texturing (Sparse Virtual Texturing - SVT)

Virtual Texturing streams high-resolution textures in tiles on-demand with an indirection system:

- **Page Table**: A large texture representing tile locations.
- **Feedback pass**: Collects visible texture tiles per frame.
- **Tile cache updates**: Loads required tiles into physical memory textures.

`examples/40-svt/vt.cpp` and `svt.cpp` implement this with shaders and multiple render targets.

Key aspects include:

- Handling page requests dynamically.
- Indirection mapping for sampling virtual texture coordinates.
- Tiling schemes managed in shader code and CPU logic.

Sources:  
[examples/40-svt/vt.cpp]()  
[examples/40-svt/svt.cpp]()

---

### Tessellation and Terrain

- **Tessellation**: Utilizes hull and domain shaders to dynamically subdivide and smooth meshes for higher detail on the GPU (`examples/41-tess/tess.cpp`).
- **Terrain**: Large scale terrain rendered either by updating vertex buffers dynamically or using heightmap textures as input. Procedural brush tools manipulate height data in real-time.

The terrain example manages a grid of vertices with `PosTexCoord0Vertex`, updating their `m_y` (height) based on heightmap data and applying transforms.

Sources:  
[examples/41-tess/tess.cpp]()  
[examples/27-terrain/terrain.cpp:231-265]()

---

## Texture Management

Bgfx provides efficient APIs to update, blit, and read back textures, critical for dynamic texture effects such as video textures, metaballs, or render targets used in picking or postprocessing.

- `bgfx::updateTexture2D`: CPU uploads texel data to GPU texture.  
- `bgfx::blit`: GPU-side copy between textures, enabling mipmap generation or copy-back needed for reading data on CPU. Requires the GPU to support `BGFX_CAPS_TEXTURE_BLIT`.
- `bgfx::readTexture`: Reads pixels from GPU textures to CPU memory. Often involves first blitting the render target to a CPU-readable staging texture.

The example `picking.cpp` uses these to implement an offscreen ID buffer selection technique, rendering object IDs to a render target, blitting to a CPU texture, and then reading back pixel data.

Sources:  
[examples/30-picking/picking.cpp:138-158]()  
[examples/27-terrain/terrain.cpp:231-265]()

---

# Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
flowchart TD
    Shadows["Shadow Techniques"]
    Shadows --> SV["Shadow Volumes (examples/14-shadowvolumes)"]
    Shadows --> SM["Shadow Maps (examples/16-shadowmaps)"]

    Lighting["Lighting & Shading"]
    Lighting --> HDR["HDR (examples/09-hdr)"]
    Lighting --> IBL["IBL (examples/18-ibl)"]
    Lighting --> Deferred["Deferred Shading (examples/21-deferred)"]

    Geometry["Advanced Geometry"]
    Geometry --> GPUDriven["GPU-Driven Rendering (examples/37-gpudrivenrendering)"]
    Geometry --> VT["Virtual Texturing (examples/40-svt)"]
    Geometry --> TessTerrain["Tessellation & Terrain (examples/41-tess, examples/27-terrain)"]

    PostProc["Post-Processing"]
    PostProc --> FSR["FSR (examples/46-fsr)"]
    PostProc --> DenoiseBloomBokeh["Denoise, Bloom, Bokeh (examples/43-denoise, 38-bloom, 45-bokeh)"]

    Shadows -.-> |"Vertex Layout & Uniforms"| PosNormalTexcoordVertex["PosNormalTexcoordVertex"]
    SM -.-> |"Uniforms & Framebuffers"| ShadowUniforms["Shadow Uniforms & Framebuffers"]

    HDR -.-> LuminanceFramebuffers["Luminance Framebuffers"]
    IBL -.-> IBLUniforms["IBL Uniforms & Cube Textures"]
    Deferred -.-> GBuffer["G-Buffer (FrameBuffers & Shaders)"]

    GPUDriven -.-> InstanceBuffers["Instance Data Buffers & Compute Shaders"]
    VT -.-> PageTable["Page Table Texture & Feedback Pass"]
    TessTerrain -.-> TerrainBuffers["Heightmap Buffers & Tessellation Shaders"]

    FSR -.-> ComputeShaders["EASU & RCAS Compute Shaders"]

    Picking["Texture Management"]
    Picking --> TextureAPI["bgfx::updateTexture2D, blit, readTexture"]

    Picking -.-> RenderTargets["Render Targets & Framebuffers"]

```

---

This concludes the overview of bgfx rendering techniques demonstrated in its example set. Each technique pairs modern GPU programming concepts with bgfx's platform-agnostic graphics abstraction to provide robust sample implementations.

Sources Summary:  
- Shadow volumes: [examples/14-shadowvolumes/shadowvolumes.cpp:1-236]()  
- Shadow maps: [examples/16-shadowmaps/shadowmaps.cpp:1-343]()  
- HDR: [examples/09-hdr/hdr.cpp:1-238]()  
- IBL: [examples/18-ibl/ibl.cpp:1-267]()  
- Deferred shading: [examples/21-deferred/deferred.cpp:1-961]()  
- GPU-Driven: [examples/37-gpudrivenrendering/gpudrivenrendering.cpp:1-277]()  
- Virtual texturing: [examples/40-svt/vt.cpp](), [examples/40-svt/svt.cpp]()  
- Tessellation & terrain: [examples/41-tess/tess.cpp](), [examples/27-terrain/terrain.cpp:1-265]()  
- Post-processing: [examples/38-bloom/bloom.cpp](), [examples/43-denoise/denoise.cpp](), [examples/45-bokeh/bokeh.cpp](), [examples/46-fsr/fsr.cpp:1-100]()  
- Texture management & picking: [examples/30-picking/picking.cpp:1-235]()

---

# Page: Entry Framework and Input

# Entry Framework and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/17-drawstress/drawstress.cpp
- examples/22-windows/windows.cpp
- examples/common/entry/cmd.cpp
- examples/common/entry/cmd.h
- examples/common/entry/dbg.h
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
- examples/common/entry/input.cpp
- examples/common/entry/input.h
- examples/common/example-glue.cpp
- src/glcontext_html5.cpp
- src/glcontext_html5.h

</details>



This page documents the **entry/AppI** application framework used within the bgfx codebase. It covers platform-specific backends (Windows, X11/Linux, SDL, GLFW, OSX, iOS, Android, HTML5), the event queue mechanism, input handling including key/gamepad mappings, and the integrated command console system. The framework abstracts window creation and input events across multiple platforms, delivering events consistently via an event queue to the user application.

---

## 1. Overview

The **entry framework** is designed to unify application startup, window and input handling for bgfx examples and demos. The framework provides:

- **Platform backends** supporting native windowing and input via OS APIs (Windows, X11/Linux, macOS/OSX, iOS, Android) or SDL/GLFW as cross-platform layers. There is also support for HTML5/WebGL via Emscripten.
- An **event queue** system which posts input, window, gamepad, and other system events asynchronously to the application.
- Input abstraction with **standardized key and mouse button enums**, gamepad button/axis mapping, and modifier masks.
- A lightweight **command console system** to interact with the running application (e.g., toggle settings, reload, quit).
- File system abstraction for **file reading/writing** within the entry context.

User applications instantiate an `AppI` derived class implementing `init()`, `shutdown()`, and `update()` functions, which are invoked by the entry framework. The framework handles the platform-specific event loop and forwards events via the event queue.

---

## 2. Application Framework Architecture

### 2.1. Core `AppI` Interface

At the core is the abstract interface:

```cpp
class AppI
{
public:
    AppI(const char* _name, const char* _description, const char* _url = "...");

    virtual ~AppI() = 0;

    virtual void init(int32_t _argc, const char* const* _argv, uint32_t _width, uint32_t _height) = 0;
    virtual int  shutdown() = 0;
    virtual bool update() = 0;

    // Additional methods for querying app info
};
```

User applications derive from `AppI` and implement their own startup, frame update, and shutdown logic. The framework handles windowing and input integration, calling `update()` every frame.

### 2.2. Platform Backends

Platform-specific implementations are conditionally compiled based on macros like `ENTRY_CONFIG_USE_SDL`, `ENTRY_CONFIG_USE_NATIVE`, and platform defines (`BX_PLATFORM_WINDOWS`, `BX_PLATFORM_LINUX`, `BX_PLATFORM_OSX`, `BX_PLATFORM_ANDROID`, `BX_PLATFORM_IOS`, `BX_PLATFORM_EMSCRIPTEN`). Examples of platform backends:

- **Windows Native Backend** in `entry_windows.cpp`: Implements window management, input handling through Win32 APIs, XInput for gamepads, and message processing via WinProc.
- **SDL Backend** in `entry_sdl.cpp`: Uses SDL2 for window and input event handling supporting Linux, Windows, OSX, Android.
- **X11/Linux Native Backend** in `entry_x11.cpp`: Opens an X11 window and processes input and joystick events directly.
- **OSX Native Backend** in `entry_osx.mm`: Uses Cocoa APIs, Objective-C objects for window and event management.
- **iOS Native Backend** in `entry_ios.mm`: Integrates with UIKit for touch, keyboard, and gamepad input.
- **Android Native Backend** in `entry_android.cpp`: Handles input and lifecycle using Android NDK native APIs.
- **HTML5 via Emscripten** in `entry_html5.cpp` and `glcontext_html5.cpp`: Provides WebGL context and event integration in browsers.

These backends create windows, track their handles (of type `WindowHandle`), and translate platform-specific input events into a unified system.

### 2.3. Event Queue

The core event queue (`EventQueue` class) holds input and system events to be consumed by the app. Events mirror common input forms:

- **KeyEvent**: Keyboard key pressed/released.
- **MouseEvent**: Mouse moved, button pressed/released, or scroll.
- **AxisEvent**: Gamepad axis changes.
- **GamepadEvent**: Gamepad connection/disconnection.
- **CharEvent**: Unicode character input.
- **SizeEvent**: Window resize.
- **WindowEvent**: Window visibility change or other state changes.
- **ExitEvent**: Request to exit application.

Events are allocated and pushed into the thread-safe `EventQueue` by the platform backend code. The application polls events with:

```cpp
const Event* poll();
void release(const Event* _event);
```

The queue buffers events and guarantees event lifetime management.

### 2.4. Input Bindings and Key Mapping

Input bindings unify platform-specific keycodes and gamepad buttons/axes to the framework's enumerations:

- `Key::Enum`: Keyboard and gamepad buttons.
- `GamepadAxis::Enum`: Gamepad axis (e.g., LeftX, RightY).
- `MouseButton::Enum`: Mouse buttons (Left, Middle, Right).
- `Modifier::Enum`: Modifier keys (Shift, Ctrl, Alt, Meta).

Each backend initializes translation tables:

- For SDL (in `entry_sdl.cpp`), translation arrays map `SDL_Scancode` to `Key::Enum`.
- For Windows, XInput gamepad buttons map to `Key::Enum` gamepad buttons.
- For Linux/X11, joystick axis and button values map to `GamepadAxis::Enum` and `Key::Enum`.
- Similar mappings exist for OSX, iOS, Android, and HTML5.

The function `keyToAscii(Key::Enum key, uint8_t modifiers)` converts a key and modifier status to an ASCII character.

---

## 3. Detailed Components

### 3.1. EventQueue Class

Located mainly in `entry_p.h`, `EventQueue` manages event memory and concurrency:

- Uses a single-producer single-consumer queue (`bx::SpscQueue`) internally.
- Events are dynamically allocated using the provided allocator.
- Provides `post*Event()` methods to enqueue events.
- Automatically destroys enqueued events upon exit.

```cpp
class EventQueue
{
public:
    void postKeyEvent(WindowHandle handle, Key::Enum key, uint8_t modifiers, bool down);
    void postMouseEvent(WindowHandle handle, int32_t x, int32_t y, int32_t dz, MouseButton::Enum button = MouseButton::None, bool down = false);
    void postAxisEvent(WindowHandle handle, GamepadHandle gamepad, GamepadAxis::Enum axis, int32_t value);
    void postGamepadEvent(WindowHandle handle, GamepadHandle gamepad, bool connected);
    void postSizeEvent(WindowHandle handle, uint32_t width, uint32_t height);
    void postExitEvent();

    const Event* poll();
    void release(const Event* ev);
};
```

### 3.2. Input Event Posting Flow

Platform backends listen to OS or library events (e.g. Win32 messages, SDL events, X11 events) and translate them into `entry::Event` derived objects.

For example, in the SDL backend (`entry_sdl.cpp`):

- Keyboard key down/up events are translated via `translateKey(SDL_Scancode)` to `Key::Enum`.
- Mouse motion, button, and wheel events post `MouseEvent`.
- Gamepad controller input is translated via SDL gamepad APIs.
- All events are posted to the `EventQueue` for consumption by the main loop.

This general flow is mirrored across other native backends adapted for their platforms.

---

## 4. Platform Backend Summaries

### 4.1. Windows Backend (`entry_windows.cpp`)

- Uses Win32 API for window creation, resizing, and input.
- Maps virtual key codes and XInput gamepad states to `Key::Enum` and `GamepadAxis::Enum`.
- Maintains connected state of up to 4 XInput controllers with polling.
- Filters gamepad thumbstick deadzones before posting axis events.
- Posts events to the `EventQueue` such as key presses, mouse movement, gamepad input, window messages.

### 4.2. SDL Backend (`entry_sdl.cpp`)

- Creates and manages SDL windows.
- Uses SDL events for input: keyboard, mouse, and gamepad.
- Performs translation of SDL scancodes and gamepad input codes to the framework enums.
- Maintains deadzones for gamepad axis filtering.
- Uses SDL_SysWMinfo to obtain native window handles for bgfx context.
- Supports user-defined window events (maximize, toggle fullscreen, mouse lock).
  
### 4.3. X11 Backend (`entry_x11.cpp`)

- Uses Xlib to create windows and process events.
- Reads joystick events from `/dev/input/js0` on Linux for gamepad input.
- Converts X11 KeySym and joystick buttons/axis to framework keys and axes.
- Filters axis values around deadzones.
- Posts events on window resize, key press, mouse actions, and joystick input.

### 4.4. OSX Backend (`entry_osx.mm`)

- Uses Cocoa's NSWindow, NSEvent, and delegates for window and input events.
- Maps NSEvent keycodes and characters to framework keys and chars.
- Handles mouse locking and warping the cursor.
- Translates modifier flags to the framework's modifier mask.
- Posts window, key, mouse, and size events to the queue.

### 4.5. iOS Backend (`entry_ios.mm`)

- Uses UIKit views and gesture/touch events.
- Posts touch began/moved/ended as mouse events.
- Posts window size events on layout changes.
- Prevents parallel render thread creation.
- Minimal window management; mobile platform largely managed by iOS.

### 4.6. Android Backend (`entry_android.cpp`)

- Integrates with Android NDK native app glue.
- Processes `AInputEvents` for keys, motion, and sensors.
- Uses Android `ANativeWindow` for swapchain/native window handle.
- Maps Android keycodes and motion axes to framework enums.
- Maintains gamepad deadzones and posts events via `EventQueue`.

### 4.7. HTML5 Backend (`entry_html5.cpp`, `glcontext_html5.cpp`)

- Uses Emscripten to create WebGL 2 context.
- Swaps buffers on canvas elements and registers event callbacks.
- Provides platform data and native window handles abstracted via emscripten context.
- Posts HTML5 DOM keyboard/mouse/gamepad events into `EventQueue`.

---

## 5. Event and Input Mapping

### 5.1. Key and Modifier Mapping

- Key names (`Key::Enum`) are defined in `entry.h`.
- The `s_keyName` array maps `Key::Enum` values to their ASCII string names.
- The function `keyToAscii(Key::Enum, uint8_t modifiers)` returns ASCII codes taking Shift into account.
- Modifier keys are represented using bit masks (`Modifier::Enum`), for left/right shift, ctrl, alt, and meta keys.

### 5.2. Gamepad Mapping and Deadzone Filtering

- Gamepad buttons are remapped from platform-specific codes to `Key::Enum` gamepad keys.
- Gamepad axes include LeftX, LeftY, LeftZ (triggers), RightX, RightY, RightZ.
- Deadzones defined per-axis (e.g., 7849 for X/Y axes on Linux) filter minor movements to zero.
- Axis values are flipped or normalized as needed in platform backends before posting.

---

## 6. Command Console System

The framework includes a simple command console interface allowing runtime commands such as toggling mouse lock, changing graphics settings, or exiting the app.

- Commands like `mouseLock`, `graphics`, `exit` can be entered via the console.
- Commands are parsed and dispatched to functions like `cmdMouseLock`, `cmdGraphics`, etc, which adjust internal state or interface with the event system.
- Console command parsing and execution are accessible through the shared framework code.

---

## 7. File System Abstraction

The entry framework supplies file reading/writing abstractions with platform-aware relative path support:

- `FileReader` and `FileWriter` classes prepend current directory state to requested file paths.
- Android uses a custom `FileReaderAndroid` to read assets via the asset manager.
- Default allocators and file I/O interfaces are consistently used.

---

## 8. Data Flow Summary

The entry framework abstracts multiple platform event sources into a unified flow:

```mermaid
flowchart TD
    PlatformEvents["Platform OS/Library Events\n(Win32, SDL, X11, Cocoa, Android, Emscripten)"]
    Backend["Entry Platform Backend\n(entry_windows.cpp, entry_sdl.cpp, etc.)"]
    Translators["Key/Gamepad/Mouse Translation\n(s_translateKey[], s_xinputRemap, etc.)"]
    EventQueue["EventQueue (entry_p.h)\npost*Event()"]
    AppLoop["User Application Main Loop\npoll(), update()"]

    PlatformEvents --> Backend
    Backend --> Translators
    Translators --> EventQueue
    EventQueue --> AppLoop
```

- Platform events arrive asynchronously.
- Backend reads events, maps input to common enums.
- Translated events are pushed into `EventQueue`.
- User application polls events and processes input/sizes/render.

Sources:  
- `examples/common/entry/entry.cpp:1-304`  
- `examples/common/entry/entry_p.h:60-275`  
- `examples/common/entry/entry_windows.cpp:5-233`  
- `examples/common/entry/entry_sdl.cpp:6-256`  
- `examples/common/entry/entry_x11.cpp:6-259`  
- `examples/common/entry/entry_osx.mm:1-230`  
- `examples/common/entry/entry_android.cpp:6-240`  
- `examples/common/entry/entry_ios.mm:1-279`  
- `src/glcontext_html5.cpp:1-243`  

---

## 9. Code Entity Mapping: Components to Key Classes and Files

```mermaid
graph LR
    AppI(["AppI (examples/common/entry/entry.h)"])
    EventQueue["EventQueue (entry_p.h)"]
    EventTypes["Event subclasses\n(KeyEvent, MouseEvent, GamepadEvent, etc.)"]
    Platforms["Platform Backends"]
    Windows["Windows Backend\n(entry_windows.cpp)"]
    SDL["SDL Backend\n(entry_sdl.cpp)"]
    X11["X11 Backend\n(entry_x11.cpp)"]
    OSX["OSX Backend\n(entry_osx.mm)"]
    Android["Android Backend\n(entry_android.cpp)"]
    iOS["iOS Backend\n(entry_ios.mm)"]
    HTML5["HTML5 Backend\n(entry_html5.cpp, glcontext_html5.cpp)"]
    InputMapping["Input Mapping Tables\n(s_translateKey, s_xinputRemap, etc.)"]
    Commands["Command Console\n(cmd.cpp, cmd.h)"]
    
    AppI -->|integration| EventQueue
    EventQueue --> EventTypes
    Platforms --> Windows
    Platforms --> SDL
    Platforms --> X11
    Platforms --> OSX
    Platforms --> Android
    Platforms --> iOS
    Platforms --> HTML5
    Windows --> InputMapping
    SDL --> InputMapping
    X11 --> InputMapping
    OSX --> InputMapping
    Android --> InputMapping
    iOS --> InputMapping
    HTML5 --> InputMapping
    EventQueue --> Commands
```

This graph shows the core relationships: The user app via `AppI` polls from `EventQueue`, which contains diverse `Event` objects. Platform backends implement platform-specific event capturing and mapping, feeding into the queue. The input mapping tables mediate translation. The commands system interfaces with the event queue for runtime interaction.

Sources:  
- `examples/common/entry/entry.h:331-345`  
- `examples/common/entry/entry_p.h:186-275`  
- `examples/common/entry/entry_windows.cpp`  
- `examples/common/entry/entry_sdl.cpp`  
- `examples/common/entry/entry_x11.cpp`  
- `examples/common/entry/entry_osx.mm`  
- `examples/common/entry/entry_android.cpp`  
- `examples/common/entry/entry_ios.mm`  
- `examples/common/entry/entry_html5.cpp`  
- `examples/common/entry/cmd.cpp`  

---

## 10. Summary

The entry framework and input system provide a robust, portable, and extensible foundation for bgfx-based applications. By isolating platform specifics in backend implementations, translating all input to common enums, and utilizing a unified event queue, the framework simplifies cross-platform input handling and window management for examples and user applications.

---

# References

- Entry implementation and platform backends: `examples/common/entry/entry.cpp`, `entry_windows.cpp`, `entry_sdl.cpp`, `entry_x11.cpp`, `entry_osx.mm`, `entry_ios.mm`, `entry_android.cpp`, `entry_html5.cpp`.
- Event queue and event classes: `examples/common/entry/entry_p.h`.
- Input mappings and key enums: `examples/common/entry/entry.h`.
- Command console support: `examples/common/entry/cmd.cpp`, `cmd.h`.
- HTML5 WebGL context: `src/glcontext_html5.cpp`.

Sources:  
`examples/common/entry/entry.cpp:1-304`  
`examples/common/entry/entry_p.h:60-275`  
`examples/common/entry/entry_windows.cpp:1-233`  
`examples/common/entry/entry_sdl.cpp:1-256`  
`examples/common/entry/entry_x11.cpp:1-259`  
`examples/common/entry/entry_osx.mm:1-230`  
`examples/common/entry/entry_ios.mm:1-279`  
`examples/common/entry/entry_android.cpp:1-240`  
`src/glcontext_html5.cpp:1-243`  
`examples/common/entry/entry.h:330-345`  
`examples/common/entry/cmd.cpp`

---

# Page: Glossary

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