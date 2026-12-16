<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 5 Integration Examples · fetched 2026-11-12 -->

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- docs/BACKENDS.md
- docs/EXAMPLES.md
- examples/example_allegro5/main.cpp
- examples/example_apple_opengl3/Makefile
- examples/example_apple_opengl3/example_apple_opengl3.xcodeproj/project.pbxproj
- examples/example_glfw_opengl2/main.cpp
- examples/example_glfw_opengl3/main.cpp
- examples/example_win32_directx10/main.cpp
- examples/example_win32_directx11/main.cpp
- examples/example_win32_directx12/main.cpp
- examples/example_win32_directx9/main.cpp

</details>



## Purpose and Scope

This document provides an overview of the example applications in the [examples/](https://github.com/ocornut/imgui/tree/master/examples) folder, which demonstrate Dear ImGui integration with various platform and renderer backend combinations. These examples serve as reference implementations, testing grounds for backend compatibility, and starting points for integrating Dear ImGui into your own applications.

For detailed backend architecture and implementation details, see [Backend System](#3). For specific platform/renderer combination documentation, see child pages: [GLFW Examples](#5.2), [SDL Examples](#5.3), [Win32 Examples](#5.4), [Web and Emscripten](#5.5), [Apple Platform Examples](#5.6), and [Mobile and Other Platforms](#5.7). For quick start instructions, see [Getting Started](#5.1).

## Overview of Example Applications

The examples folder contains standalone, ready-to-build applications demonstrating every supported combination of platform backends and renderer backends. Each example follows a consistent pattern: one platform backend paired with one renderer backend, plus the Dear ImGui core library.

### Example Matrix

The repository provides examples for all major platform and renderer combinations:

| Platform Backend | Renderer Backend | Example Directory |
|-----------------|------------------|-------------------|
| GLFW | OpenGL 2 | [example_glfw_opengl2/]() |
| GLFW | OpenGL 3 | [example_glfw_opengl3/]() |
| GLFW | Vulkan | [example_glfw_vulkan/]() |
| GLFW | Metal | [example_glfw_metal/]() |
| GLFW | WebGPU | [example_glfw_wgpu/]() |
| SDL2 | OpenGL 2 | [example_sdl2_opengl2/]() |
| SDL2 | OpenGL 3 | [example_sdl2_opengl3/]() |
| SDL2 | DirectX 11 | [example_sdl2_directx11/]() |
| SDL2 | Vulkan | [example_sdl2_vulkan/]() |
| SDL2 | Metal | [example_sdl2_metal/]() |
| SDL2 | SDL_Renderer2 | [example_sdl2_sdlrenderer2/]() |
| SDL2 | WebGPU | [example_sdl2_wgpu/]() |
| SDL3 | OpenGL 3 | [example_sdl3_opengl3/]() |
| SDL3 | DirectX 11 | [example_sdl3_directx11/]() |
| SDL3 | Vulkan | [example_sdl3_vulkan/]() |
| SDL3 | Metal | [example_sdl3_metal/]() |
| SDL3 | SDL_Renderer3 | [example_sdl3_sdlrenderer3/]() |
| SDL3 | SDL_GPU | [example_sdl3_sdlgpu3/]() |
| SDL3 | WebGPU | [example_sdl3_wgpu/]() |
| Win32 | DirectX 9 | [example_win32_directx9/]() |
| Win32 | DirectX 10 | [example_win32_directx10/]() |
| Win32 | DirectX 11 | [example_win32_directx11/]() |
| Win32 | DirectX 12 | [example_win32_directx12/]() |
| Win32 | OpenGL 3 | [example_win32_opengl3/]() |
| Win32 | Vulkan | [example_win32_vulkan/]() |
| Apple OSX/iOS | Metal | [example_apple_metal/]() |
| Apple OSX/iOS | Metal 4 | [example_apple_metal4/]() |
| Apple OSX | OpenGL 2 | [example_apple_opengl2/]() |
| Apple OSX | OpenGL 3 | [example_apple_opengl3/]() |
| Android | OpenGL 3 | [example_android_opengl3/]() |
| Allegro5 | Built-in | [example_allegro5/]() |
| GLUT | OpenGL 2 | [example_glut_opengl2/]() |
| QNX Screen | OpenGL ES 3 | [example_qnx_opengl3/]() |
| QNX Screen | Vulkan | [example_qnx_vulkan/]() |
| Null | None | [example_null/]() |

**Sources:** [docs/EXAMPLES.md:51-216]()

### Backend Separation Pattern

The examples consistently demonstrate the separation between platform backends (handling OS/windowing/input) and renderer backends (translating draw data to graphics API). This architectural pattern allows any platform backend to work with any renderer backend, as documented in [Backend Architecture](#3.1).

## Example Directory Structure

Each example directory follows a standard structure:

```
example_<platform>_<renderer>/
├── main.cpp (or main.m/main.mm for Objective-C)
├── README.md (platform-specific notes, if applicable)
├── Makefile (Linux/macOS)
├── build_win32.bat (Windows command-line build)
├── example_<platform>_<renderer>.vcxproj (Visual Studio project)
└── example_<platform>_<renderer>.vcxproj.filters
```

### Complete Example Integration Dependency Graph

```mermaid
graph TB
    subgraph "Example Application Structure"
        MainCpp["main.cpp<br/>(Application entry point)"]
        
        subgraph "Dear ImGui Core"
            ImGuiH["imgui.h"]
            ImGuiCpp["imgui.cpp"]
            ImGuiWidgets["imgui_widgets.cpp"]
            ImGuiTables["imgui_tables.cpp"]
            ImGuiDraw["imgui_draw.cpp"]
            ImGuiDemo["imgui_demo.cpp"]
        end
        
        subgraph "Platform Backend"
            PlatformImpl["imgui_impl_<platform>.cpp/.mm"]
            PlatformH["imgui_impl_<platform>.h"]
        end
        
        subgraph "Renderer Backend"
            RendererImpl["imgui_impl_<renderer>.cpp/.mm"]
            RendererH["imgui_impl_<renderer>.h"]
        end
        
        subgraph "External Dependencies"
            PlatformLib["Platform Library<br/>(GLFW/SDL/Win32)"]
            GraphicsAPI["Graphics API<br/>(OpenGL/Vulkan/DX/Metal)"]
        end
    end
    
    MainCpp --> ImGuiH
    MainCpp --> PlatformH
    MainCpp --> RendererH
    
    PlatformImpl --> ImGuiH
    PlatformImpl --> PlatformLib
    
    RendererImpl --> ImGuiH
    RendererImpl --> GraphicsAPI
    
    ImGuiCpp --> ImGuiWidgets
    ImGuiCpp --> ImGuiTables
    ImGuiCpp --> ImGuiDraw
    
    MainCpp -.->|"Calls ImGui::ShowDemoWindow()"| ImGuiDemo
```

**Sources:** [docs/EXAMPLES.md:5-10](), [docs/BACKENDS.md:66-67]()

## Common Integration Pattern

All examples follow the same lifecycle pattern, as demonstrated across all `main.cpp` files:

### Standard Example Lifecycle Sequence

```mermaid
sequenceDiagram
    participant main.cpp
    participant ImGui["ImGui Core<br/>(imgui.cpp)"]
    participant Platform["Platform Backend<br/>(imgui_impl_*.cpp)"]
    participant Renderer["Renderer Backend<br/>(imgui_impl_*.cpp)"]
    participant OS["OS/Window System"]
    participant GPU["Graphics API"]
    
    rect rgb(250, 250, 250)
        Note over main.cpp,GPU: Initialization Phase
        main.cpp->>OS: Create window/context
        main.cpp->>ImGui: ImGui::CreateContext()
        main.cpp->>Platform: ImGui_Impl<Platform>_InitForXXX(window)
        Platform->>ImGui: Configure io.BackendPlatformName<br/>io.BackendFlags
        main.cpp->>Renderer: ImGui_Impl<Renderer>_Init(device)
        Renderer->>ImGui: Configure io.BackendRendererName<br/>io.BackendFlags
        Renderer->>GPU: Create shaders, pipelines, buffers
    end
    
    rect rgb(250, 250, 250)
        Note over main.cpp,GPU: Frame Loop (while !done)
        main.cpp->>OS: Poll events
        OS-->>Platform: Event callbacks
        Platform->>ImGui: io.AddMousePosEvent()<br/>io.AddKeyEvent()<br/>io.AddMouseButtonEvent()
        
        main.cpp->>Platform: ImGui_Impl<Platform>_NewFrame()
        Platform->>ImGui: Update io.DeltaTime<br/>io.DisplaySize
        main.cpp->>Renderer: ImGui_Impl<Renderer>_NewFrame()
        main.cpp->>ImGui: ImGui::NewFrame()
        
        main.cpp->>ImGui: ImGui::ShowDemoWindow()<br/>ImGui::Button("Hello")<br/>... user widgets ...
        
        main.cpp->>ImGui: ImGui::Render()
        main.cpp->>ImGui: ImGui::GetDrawData()
        main.cpp->>GPU: Begin rendering (clear, set viewport)
        main.cpp->>Renderer: ImGui_Impl<Renderer>_RenderDrawData(draw_data)
        Renderer->>GPU: Upload buffers<br/>Set pipeline<br/>Draw indexed
        main.cpp->>GPU: Present/SwapBuffers
    end
    
    rect rgb(250, 250, 250)
        Note over main.cpp,GPU: Shutdown Phase
        main.cpp->>Renderer: ImGui_Impl<Renderer>_Shutdown()
        Renderer->>GPU: Destroy resources
        main.cpp->>Platform: ImGui_Impl<Platform>_Shutdown()
        main.cpp->>ImGui: ImGui::DestroyContext()
        main.cpp->>OS: Destroy window/context
    end
```

**Sources:** [docs/EXAMPLES.md:20-36](), [docs/BACKENDS.md:172-211]()

### Code Structure in Example main.cpp

Each example's `main.cpp` follows this pattern:

| Section | Typical Lines | Purpose |
|---------|--------------|---------|
| Includes | 10-20 | Include Dear ImGui core, backends, platform/graphics headers |
| Helper Functions | 0-100 | Platform-specific setup (e.g., Vulkan initialization) |
| `main()` Entry | 5-10 | Parse arguments, initialize OS window |
| Context Creation | 3-5 | `ImGui::CreateContext()`, configure `ImGuiIO` |
| Backend Init | 5-15 | Initialize platform and renderer backends |
| State Variables | 3-10 | Demo window state, clear color, etc. |
| Main Loop | 30-60 | Event handling, NewFrame calls, UI code, Render calls |
| Cleanup | 5-10 | Shutdown backends, destroy context |

**Sources:** [docs/EXAMPLES.md:20-36]()

## Backend File Naming and Location

All backend implementation files follow a consistent naming convention and are located in the [backends/]() directory:

### Platform Backend Files Map

```mermaid
graph LR
    subgraph "backends/ Directory"
        subgraph "Platform Backends (.cpp/.mm + .h)"
            GLFW["imgui_impl_glfw.cpp<br/>imgui_impl_glfw.h"]
            SDL2["imgui_impl_sdl2.cpp<br/>imgui_impl_sdl2.h"]
            SDL3["imgui_impl_sdl3.cpp<br/>imgui_impl_sdl3.h"]
            Win32["imgui_impl_win32.cpp<br/>imgui_impl_win32.h"]
            OSX["imgui_impl_osx.mm<br/>imgui_impl_osx.h"]
            Android["imgui_impl_android.cpp<br/>imgui_impl_android.h"]
            GLUT["imgui_impl_glut.cpp<br/>imgui_impl_glut.h"]
            QNX["imgui_impl_qnx.cpp<br/>imgui_impl_qnx.h"]
        end
        
        subgraph "Renderer Backends (.cpp/.mm + .h)"
            GL2["imgui_impl_opengl2.cpp<br/>imgui_impl_opengl2.h"]
            GL3["imgui_impl_opengl3.cpp<br/>imgui_impl_opengl3.h"]
            DX9["imgui_impl_dx9.cpp<br/>imgui_impl_dx9.h"]
            DX10["imgui_impl_dx10.cpp<br/>imgui_impl_dx10.h"]
            DX11["imgui_impl_dx11.cpp<br/>imgui_impl_dx11.h"]
            DX12["imgui_impl_dx12.cpp<br/>imgui_impl_dx12.h"]
            Vulkan["imgui_impl_vulkan.cpp<br/>imgui_impl_vulkan.h"]
            Metal["imgui_impl_metal.mm<br/>imgui_impl_metal.h"]
            Metal4["imgui_impl_metal4.mm<br/>imgui_impl_metal4.h"]
            WebGPU["imgui_impl_wgpu.cpp<br/>imgui_impl_wgpu.h"]
            SDLR2["imgui_impl_sdlrenderer2.cpp<br/>imgui_impl_sdlrenderer2.h"]
            SDLR3["imgui_impl_sdlrenderer3.cpp<br/>imgui_impl_sdlrenderer3.h"]
            SDLGPU["imgui_impl_sdlgpu3.cpp<br/>imgui_impl_sdlgpu3.h"]
        end
        
        subgraph "Combined Backends"
            Allegro["imgui_impl_allegro5.cpp<br/>imgui_impl_allegro5.h"]
            Null["imgui_impl_null.cpp<br/>imgui_impl_null.h"]
        end
    end
    
    subgraph "examples/ Directory"
        ExGLFW["example_glfw_opengl3/"]
        ExSDL2["example_sdl2_vulkan/"]
        ExWin32["example_win32_directx12/"]
        ExApple["example_apple_opengl3/"]
        ExQNX["example_qnx_opengl3/"]
    end
    
    ExGLFW --> GLFW
    ExGLFW --> GL3
    
    ExSDL2 --> SDL2
    ExSDL2 --> Vulkan
    
    ExWin32 --> Win32
    ExWin32 --> DX12
    
    ExApple --> OSX
    ExApple --> GL3
    
    ExQNX --> QNX
    ExQNX --> GL3
```

**Sources:** [docs/BACKENDS.md:73-103](), [docs/EXAMPLES.md:51-216]()

## Visual Studio Solution Structure

The repository provides a comprehensive Visual Studio solution that builds all Windows-compatible examples:

### Visual Studio Project Organization

The [examples/imgui_examples.sln:1-221]() solution file includes the following example projects:

| Example Project | Platform Backend | Renderer Backend | Lines in .sln |
|-----------------|------------------|------------------|---------------|
| `example_win32_directx9` | `imgui_impl_win32` | `imgui_impl_dx9` | [6-61]() |
| `example_win32_directx10` | `imgui_impl_win32` | `imgui_impl_dx10` | [8-69]() |
| `example_win32_directx11` | `imgui_impl_win32` | `imgui_impl_dx11` | [10-77]() |
| `example_win32_directx12` | `imgui_impl_win32` | `imgui_impl_dx12` | [12-85]() |
| `example_glfw_opengl2` | `imgui_impl_glfw` | `imgui_impl_opengl2` | [14-93]() |
| `example_glfw_opengl3` | `imgui_impl_glfw` | `imgui_impl_opengl3` | [16-101]() |
| `example_glfw_vulkan` | `imgui_impl_glfw` | `imgui_impl_vulkan` | [18-109]() |
| `example_sdl2_directx11` | `imgui_impl_sdl2` | `imgui_impl_dx11` | [20-117]() |
| `example_sdl2_opengl2` | `imgui_impl_sdl2` | `imgui_impl_opengl2` | [22-125]() |
| `example_sdl2_opengl3` | `imgui_impl_sdl2` | `imgui_impl_opengl3` | [24-133]() |
| `example_sdl2_vulkan` | `imgui_impl_sdl2` | `imgui_impl_vulkan` | [26-141]() |
| `example_win32_opengl3` | `imgui_impl_win32` | `imgui_impl_opengl3` | [28-149]() |
| `example_sdl2_sdlrenderer2` | `imgui_impl_sdl2` | `imgui_impl_sdlrenderer2` | [30-157]() |
| `example_sdl3_opengl3` | `imgui_impl_sdl3` | `imgui_impl_opengl3` | [32-165]() |
| `example_sdl3_sdlrenderer3` | `imgui_impl_sdl3` | `imgui_impl_sdlrenderer3` | [34-173]() |
| `example_sdl3_vulkan` | `imgui_impl_sdl3` | `imgui_impl_vulkan` | [36-181]() |
| `example_win32_vulkan` | `imgui_impl_win32` | `imgui_impl_vulkan` | [38-189]() |
| `example_sdl3_sdlgpu3` | `imgui_impl_sdl3` | `imgui_impl_sdlgpu3` | [40-197]() |
| `example_sdl3_directx11` | `imgui_impl_sdl3` | `imgui_impl_dx11` | [42-205]() |
| `example_null` | `imgui_impl_null` | None | [44-213]() |

Each project is configured for both Debug and Release builds on Win32 and x64 platforms.

**Sources:** [examples/imgui_examples.sln:1-221]()

## Build System Support

Examples provide multiple build options to accommodate different development environments:

### Build Files by Platform

| Build System | File Pattern | Platforms Supported |
|--------------|-------------|---------------------|
| Makefile | `Makefile` in each example | Linux, macOS, MinGW |
| Visual Studio | `*.vcxproj`, `*.vcxproj.filters` | Windows (MSVC) |
| Batch File | `build_win32.bat` | Windows (MSVC command-line) |
| Xcode | `*.xcodeproj/` | macOS, iOS |
| CMake | Third-party (see links in docs) | Cross-platform |

The [docs/EXAMPLES.md:220-234]() describes the build system philosophy: examples intentionally avoid complex build system dependencies to remain simple and self-contained.

**Sources:** [docs/EXAMPLES.md:220-234]()

## Special Purpose Examples

### example_null

The [example_null/]() directory contains a minimal integration that:
- Creates an `ImGuiContext` with `ImGui::CreateContext()`
- Runs a frame loop without actual rendering
- Uses `imgui_impl_null` backend as a minimal stub

This example serves as:
- A compilation test for core ImGui files
- A template for headless/server-side integration
- A test bed for configuration flags and feature toggles

**Sources:** [docs/EXAMPLES.md:110-116]()

### WebGL/Emscripten Examples

Several examples support building to WebAssembly via Emscripten:
- [example_glfw_opengl3/]() 
- [example_glfw_wgpu/]()
- [example_sdl2_opengl3/]()
- [example_sdl2_wgpu/]()
- [example_sdl3_opengl3/]()
- [example_sdl3_wgpu/]()

These demonstrate web deployment patterns. See [Web and Emscripten](#5.5) for details.

**Sources:** [docs/EXAMPLES.md:74-78](), [docs/EXAMPLES.md:96-97](), [docs/EXAMPLES.md:136-141](), [docs/BACKENDS.md:105-106]()

## Backend Integration Functions

All examples call the same set of backend initialization and frame functions. These are the key API entry points:

### Platform Backend Functions

For any platform backend `imgui_impl_<platform>`:
- `ImGui_Impl<Platform>_Init()` - Initialize platform backend
- `ImGui_Impl<Platform>_Shutdown()` - Clean up platform backend
- `ImGui_Impl<Platform>_NewFrame()` - Start new frame, update input/timing
- `ImGui_Impl<Platform>_ProcessEvent()` - Process individual events (if applicable)

### Renderer Backend Functions

For any renderer backend `imgui_impl_<renderer>`:
- `ImGui_Impl<Renderer>_Init()` - Initialize renderer backend
- `ImGui_Impl<Renderer>_Shutdown()` - Clean up renderer backend  
- `ImGui_Impl<Renderer>_NewFrame()` - Start new frame, update renderer state
- `ImGui_Impl<Renderer>_RenderDrawData()` - Render `ImDrawData` to GPU

These functions follow the lifecycle pattern documented in [Backend Architecture](#3.1).

**Sources:** [docs/BACKENDS.md:176-211]()

## Running the Demo Window

All examples demonstrate `ImGui::ShowDemoWindow()`, which is the primary API reference:

```cpp
// In the main loop of every example's main.cpp
ImGui::ShowDemoWindow(&show_demo_window);
```

The demo window, implemented in [imgui_demo.cpp](), showcases:
- Every widget type (buttons, sliders, inputs, etc.)
- Layout and grouping features
- Advanced features (tables, plots, drag-drop)
- Configuration and style options
- Source code snippets for each feature

Once examples are running, users should refer to the demo window for learning the Dear ImGui API, as noted in [docs/EXAMPLES.md:10-12]() and [docs/BACKENDS.md:69]().

**Sources:** [docs/EXAMPLES.md:10-12](), [docs/BACKENDS.md:69]()

## Platform-Specific Notes

### Windows Direct3D Examples

Win32 + DirectX examples ([example_win32_directx9/](), [example_win32_directx10/](), [example_win32_directx11/](), [example_win32_directx12/]()) demonstrate:
- Native Win32 window creation and message loop [examples/example_win32_directx12/main.cpp:118-120]()
- Direct3D device initialization and resource management [examples/example_win32_directx12/main.cpp:123-128]()
- DPI awareness on Windows [examples/example_win32_directx12/main.cpp:114-115]()
- IME (Input Method Editor) support for Asian languages

DirectX 12 example is noted as "quite long and tedious, because: DirectX12" in [docs/EXAMPLES.md:204-207]().

**Sources:** [examples/example_win32_directx12/main.cpp:114-128](), [docs/EXAMPLES.md:204-207]()

### Vulkan Examples

Vulkan examples ([example_glfw_vulkan/](), [example_sdl2_vulkan/](), [example_sdl3_vulkan/](), [example_win32_vulkan/]()) are described as "quite long and tedious, because: Vulkan" in [docs/EXAMPLES.md:99-104](). They demonstrate:
- Vulkan instance, device, and queue setup
- Command buffer and descriptor management
- Helper functions from `imgui_impl_vulkan.h` for setup

**Sources:** [docs/EXAMPLES.md:99-104]()

### Legacy OpenGL2 Examples

OpenGL 2 examples ([example_glfw_opengl2/](), [example_sdl2_opengl2/](), [example_apple_opengl2/](), [example_glut_opengl2/]()) use the legacy fixed-function pipeline. Documentation explicitly warns: "DO NOT USE THIS IF YOUR CODE/ENGINE IS USING MODERN GL or WEBGL (SHADERS, VBO, VAO, etc.)" in [docs/EXAMPLES.md:86-90]().

These examples exist only as learning references for simpler integration patterns, not for production use with modern graphics code.

**Sources:** [docs/EXAMPLES.md:83-97](), [docs/EXAMPLES.md:192-207]()

## Example Usage Workflow

For developers integrating Dear ImGui:

1.  **Choose Backends**: Select platform and renderer based on target environment
2.  **Review Example**: Find matching example in [examples/]() directory
3.  **Build Example**: Use provided build files to verify setup works
4.  **Copy Pattern**: Use example's `main.cpp` as integration template
5.  **Copy Backend Files**: Add `imgui_impl_*.cpp/.h` to your project
6.  **Integrate Core**: Add Dear ImGui core files from root directory
7.  **Customize**: Replace demo window calls with application UI code

The [docs/EXAMPLES.md:16-49]() provides detailed getting started guidance following this pattern.

**Sources:** [docs/EXAMPLES.md:16-49]()

## Pre-built Binaries

Pre-built Windows binaries for some example applications are available at https://www.dearimgui.com/binaries for users who want to try Dear ImGui without building from source.

**Sources:** [docs/EXAMPLES.md:12-13]()

---

