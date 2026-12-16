<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 3 Backend System · fetched 2026-11-12 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backends/imgui_impl_glfw.cpp
- backends/imgui_impl_glfw.h
- backends/imgui_impl_osx.mm
- backends/imgui_impl_sdl2.cpp
- backends/imgui_impl_sdl3.cpp
- backends/imgui_impl_win32.cpp
- docs/BACKENDS.md
- docs/EXAMPLES.md
- examples/example_apple_opengl3/Makefile
- examples/example_apple_opengl3/example_apple_opengl3.xcodeproj/project.pbxproj

</details>



This document describes Dear ImGui's backend architecture, which provides the abstraction layer between Dear ImGui's core library and specific platform/rendering APIs. Backends handle platform-specific concerns (windowing, input, OS integration) and graphics API concerns (texture management, rendering primitives) separately, allowing any platform backend to work with any renderer backend.

For information about integrating backends into your application, see [Getting Started](#5.1). For details about specific backend implementations, see [Platform Backends](#3.2) and [Renderer Backends](#3.3).

---

## Backend Architecture Overview

Dear ImGui's backend system separates concerns into two distinct layers:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code<br/>ImGui::Button(), ImGui::Text(), etc."]
    end
    
    subgraph "Dear ImGui Core"
        Core["imgui.cpp, imgui_widgets.cpp<br/>imgui_tables.cpp, imgui_draw.cpp"]
        IO["ImGuiIO<br/>Input/Output Interface"]
        DrawData["ImDrawData<br/>Rendering Commands"]
    end
    
    subgraph "Backend Layer"
        PlatformBackend["Platform Backend<br/>imgui_impl_win32.cpp<br/>imgui_impl_glfw.cpp<br/>imgui_impl_sdl3.cpp"]
        RendererBackend["Renderer Backend<br/>imgui_impl_dx11.cpp<br/>imgui_impl_opengl3.cpp<br/>imgui_impl_vulkan.cpp"]
    end
    
    subgraph "System Layer"
        OS["Operating System<br/>Windows, macOS, Linux, etc."]
        GPU["Graphics API<br/>DirectX, OpenGL, Vulkan, Metal"]
    end
    
    App --> Core
    Core --> IO
    Core --> DrawData
    IO <--> PlatformBackend
    DrawData --> RendererBackend
    PlatformBackend <--> OS
    RendererBackend <--> GPU
```

**Sources:** [docs/BACKENDS.md:1-50]()

### Platform and Renderer Separation

| Aspect | Platform Backend | Renderer Backend |
|--------|-----------------|------------------|
| **Responsibility** | Windowing, input, OS integration | Texture management, draw command rendering |
| **Key Structures** | `ImGuiIO`, `ImGuiPlatformIO` | `ImDrawData`, `ImTextureData` |
| **Examples** | `imgui_impl_win32.cpp`, `imgui_impl_glfw.cpp` | `imgui_impl_dx11.cpp`, `imgui_impl_opengl3.cpp` |
| **Input/Output** | Reads OS events → writes to `ImGuiIO` | Reads `ImDrawData` → renders to GPU |
| **Functions** | `ImGui_ImplXXXX_Init()`, `ImGui_ImplXXXX_NewFrame()` | `ImGui_ImplXXXX_Init()`, `ImGui_ImplXXXX_RenderDrawData()` |

This separation allows any platform backend to be combined with any renderer backend. For example, `imgui_impl_glfw.cpp` can work with `imgui_impl_opengl3.cpp`, `imgui_impl_vulkan.cpp`, or `imgui_impl_metal.mm`.

**Sources:** [docs/BACKENDS.md:54-67]()

---

## Standard Backend Implementations

Dear ImGui provides standard backends in the [backends/]() folder that support the most common platforms and graphics APIs.

### Platform Backends

| Backend File | Platform | Notes |
|--------------|----------|-------|
| `imgui_impl_win32.cpp` | Windows (Win32 API) | Native Windows support, DPI awareness, IME |
| `imgui_impl_glfw.cpp` | GLFW (cross-platform) | Windows, macOS, Linux |
| `imgui_impl_sdl2.cpp` | SDL2 (cross-platform) | Windows, macOS, Linux, iOS, Android |
| `imgui_impl_sdl3.cpp` | SDL3 (cross-platform) | Modern SDL API |
| `imgui_impl_osx.mm` | macOS (Cocoa) | Native macOS support |
| `imgui_impl_android.cpp` | Android | Native Android support |
| `imgui_impl_glut.cpp` | GLUT/FreeGLUT | Legacy, not recommended |

**Sources:** [docs/BACKENDS.md:71-84]()

### Renderer Backends

| Backend File | Graphics API | Notes |
|--------------|--------------|-------|
| `imgui_impl_dx9.cpp` | DirectX 9 | Windows |
| `imgui_impl_dx10.cpp` | DirectX 10 | Windows |
| `imgui_impl_dx11.cpp` | DirectX 11 | Windows |
| `imgui_impl_dx12.cpp` | DirectX 12 | Windows |
| `imgui_impl_opengl2.cpp` | OpenGL 2 (legacy) | Fixed pipeline, not for modern GL |
| `imgui_impl_opengl3.cpp` | OpenGL 3/4, OpenGL ES 2/3, WebGL | Programmable pipeline |
| `imgui_impl_vulkan.cpp` | Vulkan | Cross-platform |
| `imgui_impl_metal.mm` | Metal | macOS, iOS |
| `imgui_impl_metal4.mm` | Metal 4 | macOS, iOS (newer version) |
| `imgui_impl_wgpu.cpp` | WebGPU | Web and native (Dawn/WGPU) |
| `imgui_impl_sdlrenderer2.cpp` | SDL_Renderer (SDL 2.0.18+) | Software/hardware rendering |
| `imgui_impl_sdlrenderer3.cpp` | SDL_Renderer (SDL3) | Software/hardware rendering |
| `imgui_impl_sdlgpu3.cpp` | SDL_GPU (SDL3) | Portable 3D graphics API |

**Sources:** [docs/BACKENDS.md:86-101]()

### Framework Backends (Combined Platform + Renderer)

| Backend File | Framework | Notes |
|--------------|-----------|-------|
| `imgui_impl_allegro5.cpp` | Allegro 5 | All-in-one |
| `imgui_impl_null.cpp` | Null (testing) | No rendering, for compilation tests |

**Sources:** [docs/BACKENDS.md:102-106]()

---

## Frame Lifecycle and Integration Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Platform as "Platform Backend<br/>(imgui_impl_xxx)"
    participant Core as "ImGui Core"
    participant Renderer as "Renderer Backend<br/>(imgui_impl_xxx)"
    participant GPU as "Graphics API"
    
    rect rgb(245, 245, 245)
    Note over App,GPU: Initialization Phase
    App->>Core: ImGui::CreateContext()
    App->>Platform: ImGui_ImplXXXX_Init(window)
    Platform->>Core: Set io.BackendPlatformName<br/>Set io.BackendFlags
    App->>Renderer: ImGui_ImplXXXX_Init(device)
    Renderer->>Core: Set io.BackendRendererName<br/>Set io.BackendFlags
    Renderer->>GPU: Create shaders, pipelines, buffers
    end
    
    rect rgb(245, 245, 245)
    Note over App,GPU: Frame Loop (Repeated Each Frame)
    App->>Platform: Poll events
    Platform->>Core: io.AddMousePosEvent()<br/>io.AddKeyEvent()<br/>io.AddMouseButtonEvent()
    App->>Platform: ImGui_ImplXXXX_NewFrame()
    Platform->>Core: Update io.DeltaTime<br/>Update io.DisplaySize
    App->>Renderer: ImGui_ImplXXXX_NewFrame()
    App->>Core: ImGui::NewFrame()
    App->>Core: ImGui::Button("Click")<br/>ImGui::Text("Hello")
    Core->>Core: Build draw lists
    App->>Core: ImGui::Render()
    Core->>Core: Finalize ImDrawData
    App->>Core: ImGui::GetDrawData()
    App->>Renderer: ImGui_ImplXXXX_RenderDrawData(draw_data)
    Renderer->>Renderer: Update textures (ImTextureData)
    Renderer->>GPU: Upload vertex/index buffers
    Renderer->>GPU: Set render state, bind textures
    Renderer->>GPU: Draw indexed primitives
    App->>GPU: Present frame
    end
    
    rect rgb(245, 245, 245)
    Note over App,GPU: Shutdown Phase
    App->>Renderer: ImGui_ImplXXXX_Shutdown()
    Renderer->>GPU: Destroy resources
    App->>Platform: ImGui_ImplXXXX_Shutdown()
    App->>Core: ImGui::DestroyContext()
    end
```

**Sources:** [docs/EXAMPLES.md:16-36]()

### Typical Application Integration Code

The integration pattern is consistent across all backend combinations:

```cpp
// Initialization
ImGui::CreateContext();
ImGui_ImplXXXX_Init(platform_params);  // Platform backend
ImGui_ImplYYYY_Init(renderer_params);   // Renderer backend

// Main loop
while (!done)
{
    // Input
    ImGui_ImplXXXX_NewFrame();          // Platform backend
    ImGui_ImplYYYY_NewFrame();          // Renderer backend
    ImGui::NewFrame();
    
    // UI code
    ImGui::ShowDemoWindow();
    // ... your widgets ...
    
    // Rendering
    ImGui::Render();
    ImGui_ImplYYYY_RenderDrawData(ImGui::GetDrawData());
}

// Shutdown
ImGui_ImplYYYY_Shutdown();
ImGui_ImplXXXX_Shutdown();
ImGui::DestroyContext();
```

**Sources:** [docs/EXAMPLES.md:16-36]()

---

## Backend Capabilities (ImGuiBackendFlags)

Backends signal their capabilities using the `ImGuiBackendFlags` enum, stored in `ImGuiIO::BackendFlags`.

### Platform Backend Flags

```mermaid
graph LR
    subgraph "ImGuiIO::BackendFlags"
        HasGamepad["ImGuiBackendFlags_HasGamepad<br/>Supports gamepad input"]
        HasMouseCursors["ImGuiBackendFlags_HasMouseCursors<br/>Can change OS cursor shape"]
        HasSetMousePos["ImGuiBackendFlags_HasSetMousePos<br/>Can reposition mouse (for navigation)"]
        PlatformHasViewports["ImGuiBackendFlags_PlatformHasViewports<br/>Multi-viewport support"]
        HasMouseHoveredViewport["ImGuiBackendFlags_HasMouseHoveredViewport<br/>Can report viewport under mouse"]
    end
```

| Flag | Meaning | Set By |
|------|---------|--------|
| `ImGuiBackendFlags_HasGamepad` | Backend can provide gamepad input and currently has one connected | Platform backend |
| `ImGuiBackendFlags_HasMouseCursors` | Backend supports changing the OS mouse cursor shape | Platform backend |
| `ImGuiBackendFlags_HasSetMousePos` | Backend supports `io.WantSetMousePos` to reposition the mouse | Platform backend |
| `ImGuiBackendFlags_PlatformHasViewports` | Platform backend supports creating/managing multiple OS windows (multi-viewport, docking branch) | Platform backend |
| `ImGuiBackendFlags_HasMouseHoveredViewport` | Platform backend can report which viewport is currently hovered by mouse | Platform backend |

**Sources:** [backends/imgui_impl_glfw.cpp:10-11](), [backends/imgui_impl_sdl3.cpp:10](), [backends/imgui_impl_win32.cpp:9]()

### Renderer Backend Flags

| Flag | Meaning | Set By |
|------|---------|--------|
| `ImGuiBackendFlags_RendererHasVtxOffset` | Renderer supports `ImDrawCmd::VtxOffset` for rendering with vertex offsets (allows >64K vertices per window) | Renderer backend |
| `ImGuiBackendFlags_RendererHasViewports` | Renderer backend supports multiple viewports (multi-viewport, docking branch) | Renderer backend |
| `ImGuiBackendFlags_RendererHasTextures` | Renderer backend supports `ImTextureData` system for dynamic texture management (1.92+) | Renderer backend |

**Sources:** [docs/BACKENDS.md:295-318]()

---

## Platform Backend Implementation

### Core Responsibilities

```mermaid
graph TB
    subgraph "Platform Backend Functions"
        Init["ImGui_ImplXXXX_Init()<br/>Setup backend, allocate data"]
        NewFrame["ImGui_ImplXXXX_NewFrame()<br/>Update per-frame state"]
        Shutdown["ImGui_ImplXXXX_Shutdown()<br/>Cleanup resources"]
        EventHandler["Event Handlers<br/>Process OS events"]
    end
    
    subgraph "ImGuiIO Updates"
        DeltaTime["io.DeltaTime<br/>Time elapsed since last frame"]
        DisplaySize["io.DisplaySize<br/>Window size"]
        MouseEvents["io.AddMousePosEvent()<br/>io.AddMouseButtonEvent()<br/>io.AddMouseWheelEvent()"]
        KeyEvents["io.AddKeyEvent()<br/>io.AddInputCharacter()"]
        GamepadEvents["io.AddKeyEvent(ImGuiKey_GamepadXXX)<br/>io.AddKeyAnalogEvent()"]
    end
    
    subgraph "ImGuiPlatformIO Handlers"
        Clipboard["Platform_GetClipboardTextFn<br/>Platform_SetClipboardTextFn"]
        IME["Platform_SetImeDataFn"]
        OpenShell["Platform_OpenInShellFn"]
    end
    
    Init --> NewFrame
    NewFrame --> DeltaTime
    NewFrame --> DisplaySize
    EventHandler --> MouseEvents
    EventHandler --> KeyEvents
    EventHandler --> GamepadEvents
    Init --> Clipboard
    Init --> IME
    Init --> OpenShell
```

**Sources:** [docs/BACKENDS.md:172-211]()

### Platform Backend Structure

Platform backends typically follow this structure:

**Initialization** (`ImGui_ImplXXXX_Init`):
- Allocate backend data, store in `io.BackendPlatformUserData`
- Set `io.BackendPlatformName = "imgui_impl_xxxx"`
- Set `io.BackendFlags` with supported features
- Setup platform-specific handlers in `ImGuiPlatformIO`
- Initialize input state

**Per-Frame Update** (`ImGui_ImplXXXX_NewFrame`):
- Update `io.DeltaTime` (time since last frame)
- Update `io.DisplaySize` (window dimensions)
- Update `io.DisplayFramebufferScale` (macOS retina displays)
- Update mouse cursor shape if `ImGuiBackendFlags_HasMouseCursors` is set

**Event Handling** (typically in application's event loop or callbacks):
- Mouse: `io.AddMousePosEvent()`, `io.AddMouseButtonEvent()`, `io.AddMouseWheelEvent()`, `io.AddMouseSourceEvent()`
- Keyboard: `io.AddKeyEvent()`, `io.AddInputCharacter()`
- Gamepad: `io.AddKeyEvent(ImGuiKey_GamepadXXX)`, `io.AddKeyAnalogEvent()`
- Focus: `io.AddFocusEvent()`

**Shutdown** (`ImGui_ImplXXXX_Shutdown`):
- Cleanup backend data
- Clear `io.BackendPlatformUserData`, `io.BackendPlatformName`

**Sources:** [docs/BACKENDS.md:172-211]()

### Key Input Functions

| Function | Purpose |
|----------|---------|
| `io.AddMousePosEvent(x, y)` | Report mouse position |
| `io.AddMouseButtonEvent(button, down)` | Report mouse button press/release |
| `io.AddMouseWheelEvent(wheel_x, wheel_y)` | Report mouse wheel scroll |
| `io.AddMouseSourceEvent(source)` | Distinguish mouse/touchscreen/pen input |
| `io.AddKeyEvent(key, down)` | Report keyboard key press/release |
| `io.AddInputCharacter(c)` | Report text input character (UTF-16) |
| `io.AddKeyAnalogEvent(key, down, value)` | Report analog input (gamepad sticks/triggers) |
| `io.AddFocusEvent(focused)` | Report window focus gained/lost |

**Sources:** [backends/imgui_impl_glfw.cpp:46-62](), [backends/imgui_impl_sdl3.cpp:43-55](), [backends/imgui_impl_win32.cpp:46-50](), [backends/imgui_impl_osx.mm:53-57]()

---

## Renderer Backend Implementation

### Core Responsibilities

```mermaid
graph TB
    subgraph "Renderer Backend Functions"
        RendInit["ImGui_ImplXXXX_Init()<br/>Create GPU resources"]
        RendNewFrame["ImGui_ImplXXXX_NewFrame()<br/>Prepare for rendering (optional)"]
        RenderDrawData["ImGui_ImplXXXX_RenderDrawData()<br/>Render ImDrawData"]
        RendShutdown["ImGui_ImplXXXX_Shutdown()<br/>Destroy GPU resources"]
    end
    
    subgraph "ImDrawData Processing"
        UpdateTextures["Process ImTextureData updates<br/>(create/update/destroy textures)"]
        SetupState["Setup render state<br/>(blending, culling, scissor)"]
        DrawCmds["Process ImDrawCmd list<br/>(bind texture, set scissor, draw)"]
    end
    
    subgraph "GPU Operations"
        CreateTex["Create texture"]
        UploadTex["Upload texture data"]
        CreateBuffers["Create/upload vertex/index buffers"]
        DrawIndexed["Draw indexed triangles"]
        DestroyTex["Destroy texture"]
    end
    
    RendInit --> RendNewFrame
    RendNewFrame --> RenderDrawData
    RenderDrawData --> UpdateTextures
    RenderDrawData --> SetupState
    RenderDrawData --> DrawCmds
    UpdateTextures --> CreateTex
    UpdateTextures --> UploadTex
    UpdateTextures --> DestroyTex
    DrawCmds --> CreateBuffers
    DrawCmds --> DrawIndexed
```

**Sources:** [docs/BACKENDS.md:212-293]()

### Rendering Pipeline

The `ImGui_ImplXXXX_RenderDrawData()` function must:

1. **Update Textures** (if `ImGuiBackendFlags_RendererHasTextures` is set):
   - Iterate `draw_data->Textures` array
   - Process textures with `Status != ImTextureStatus_OK`
   - Handle creation, updates, and destruction

2. **Setup Render State**:
   - Enable alpha blending
   - Disable backface culling
   - Disable depth testing/writing
   - Enable scissor testing
   - Setup bilinear texture sampling
   - Setup viewport covering `draw_data->DisplayPos` to `draw_data->DisplayPos + draw_data->DisplaySize`
   - Setup orthographic projection matrix

3. **Process Draw Commands**:
   ```cpp
   for (const ImDrawList* draw_list : draw_data->CmdLists)
   {
       const ImDrawVert* vtx_buffer = draw_list->VtxBuffer.Data;
       const ImDrawIdx* idx_buffer = draw_list->IdxBuffer.Data;
       
       for (const ImDrawCmd& cmd : draw_list->CmdBuffer)
       {
           if (cmd.UserCallback)
               cmd.UserCallback(draw_list, &cmd);
           else
           {
               // Set scissor rectangle from cmd.ClipRect
               // Bind texture from cmd.GetTexID()
               // Draw cmd.ElemCount/3 triangles starting at idx_buffer[cmd.IdxOffset]
           }
       }
   }
   ```

**Sources:** [docs/BACKENDS.md:218-293]()

### ImDrawCmd Structure

Each `ImDrawCmd` represents a rendering batch:

| Field | Type | Purpose |
|-------|------|---------|
| `ClipRect` | `ImVec4` | Scissor rectangle (x1, y1, x2, y2) in display coordinates |
| `TextureId` | `ImTextureID` | Texture to bind (use `GetTexID()` to retrieve) |
| `VtxOffset` | `unsigned int` | Offset in vertex buffer (if `ImGuiBackendFlags_RendererHasVtxOffset`) |
| `IdxOffset` | `unsigned int` | Offset in index buffer |
| `ElemCount` | `unsigned int` | Number of indices (draw `ElemCount/3` triangles) |
| `UserCallback` | function pointer | Optional custom rendering callback |

**Sources:** [docs/BACKENDS.md:246-290]()

---

## Texture Management System (1.92+)

Version 1.92 introduced `ImTextureData` for dynamic texture management, which is the foundation for dynamic font scaling and other advanced features.

### ImTextureData Lifecycle

```mermaid
stateDiagram-v2
    [*] --> WantCreate: Backend creates ImTextureData
    WantCreate --> OK: Backend uploads texture,<br/>calls SetTexID(), SetStatus(OK)
    OK --> WantUpdate: Core requests pixel update
    WantUpdate --> OK: Backend uploads pixels,<br/>calls SetStatus(OK)
    OK --> WantDestroy: Core requests destruction
    WantDestroy --> Destroyed: Backend destroys texture,<br/>calls SetStatus(Destroyed)
    Destroyed --> [*]
```

### ImTextureStatus Enum

| Status | Meaning | Backend Action |
|--------|---------|----------------|
| `ImTextureStatus_WantCreate` | Texture needs creation | Create GPU texture, upload all pixels, call `SetTexID()` and `SetStatus(OK)` |
| `ImTextureStatus_OK` | Texture is valid | No action needed |
| `ImTextureStatus_WantUpdate` | Texture needs partial update | Upload pixels in `UpdateRect`, call `SetStatus(OK)` |
| `ImTextureStatus_WantDestroy` | Texture should be destroyed | Destroy GPU texture (after in-flight frames), call `SetStatus(Destroyed)` |
| `ImTextureStatus_Destroyed` | Texture destroyed | No action needed |

**Sources:** [docs/BACKENDS.md:295-378]()

### Processing Texture Updates

```mermaid
graph TB
    subgraph "RenderDrawData Function"
        CheckTextures["if (draw_data->Textures != nullptr)"]
        IterateTextures["for (ImTextureData* tex : *draw_data->Textures)"]
        CheckStatus["if (tex->Status != ImTextureStatus_OK)"]
        UpdateTexture["MyBackend_UpdateTexture(tex)"]
    end
    
    subgraph "UpdateTexture Function"
        IsCreate["tex->Status == WantCreate?"]
        IsUpdate["tex->Status == WantUpdate?"]
        IsDestroy["tex->Status == WantDestroy?"]
        CreateGPU["Create GPU texture<br/>Upload tex->GetPixels()"]
        UpdateGPU["Upload pixels in tex->UpdateRect"]
        DestroyGPU["Destroy GPU texture<br/>(check UnusedFrames > 0)"]
        SetOK1["tex->SetTexID(xxx)<br/>tex->SetStatus(OK)"]
        SetOK2["tex->SetStatus(OK)"]
        SetDestroyed["tex->SetTexID(Invalid)<br/>tex->SetStatus(Destroyed)"]
    end
    
    CheckTextures --> IterateTextures
    IterateTextures --> CheckStatus
    CheckStatus --> UpdateTexture
    UpdateTexture --> IsCreate
    UpdateTexture --> IsUpdate
    UpdateTexture --> IsDestroy
    IsCreate --> CreateGPU --> SetOK1
    IsUpdate --> UpdateGPU --> SetOK2
    IsDestroy --> DestroyGPU --> SetDestroyed
```

**Sources:** [docs/BACKENDS.md:333-378]()

### Key ImTextureData Functions

| Function | Purpose |
|----------|---------|
| `tex->GetPixels()` | Get pointer to pixel data (CPU-side copy) |
| `tex->GetPixelsAt(x, y)` | Get pointer to pixel at specific coordinates |
| `tex->GetPitch()` | Get row stride in bytes |
| `tex->SetTexID(id)` | Store backend-specific texture identifier |
| `tex->SetStatus(status)` | Acknowledge texture state transition |
| `tex->Width`, `tex->Height` | Texture dimensions |
| `tex->Format` | Pixel format (`ImTextureFormat_RGBA32` or `ImTextureFormat_Alpha8`) |
| `tex->UpdateRect` | Rectangle to update (for `WantUpdate` status) |
| `tex->UnusedFrames` | Frames since last use (for delayed destruction) |
| `tex->BackendUserData` | Storage for backend-specific data |

**Sources:** [docs/BACKENDS.md:333-378]()

### Backend Migration to ImGuiBackendFlags_RendererHasTextures

Supporting `ImGuiBackendFlags_RendererHasTextures` typically adds 20-90 lines of code to a renderer backend:

**Standard backend migration commits** (for reference):
- DirectX11: [commit 372fd27]() (+40 lines)
- OpenGL3: [commit dbb91a5]() (+47 lines)
- Vulkan: [commit abe294b]() (+33 lines)
- Metal: [commit 26c017d]() (+55 lines)

**Required changes**:
1. Set `ImGuiBackendFlags_RendererHasTextures` flag during initialization
2. In `RenderDrawData()`: Iterate `draw_data->Textures` and process updates
3. In `Shutdown()`: Iterate `ImGui::GetPlatformIO().Textures` and destroy all textures

**Sources:** [docs/BACKENDS.md:295-318]()

---

## Example Backend Combinations

The [examples/]() folder demonstrates various backend combinations:

### Windows Platform

| Example | Platform Backend | Renderer Backend | Notes |
|---------|-----------------|------------------|-------|
| `example_win32_directx9` | `imgui_impl_win32.cpp` | `imgui_impl_dx9.cpp` | DirectX 9 |
| `example_win32_directx11` | `imgui_impl_win32.cpp` | `imgui_impl_dx11.cpp` | DirectX 11 (recommended) |
| `example_win32_directx12` | `imgui_impl_win32.cpp` | `imgui_impl_dx12.cpp` | DirectX 12 |
| `example_win32_opengl3` | `imgui_impl_win32.cpp` | `imgui_impl_opengl3.cpp` | OpenGL 3+ |
| `example_win32_vulkan` | `imgui_impl_win32.cpp` | `imgui_impl_vulkan.cpp` | Vulkan |

### Cross-Platform (GLFW)

| Example | Platform Backend | Renderer Backend | Notes |
|---------|-----------------|------------------|-------|
| `example_glfw_opengl2` | `imgui_impl_glfw.cpp` | `imgui_impl_opengl2.cpp` | Legacy OpenGL |
| `example_glfw_opengl3` | `imgui_impl_glfw.cpp` | `imgui_impl_opengl3.cpp` | Modern OpenGL, WebGL |
| `example_glfw_vulkan` | `imgui_impl_glfw.cpp` | `imgui_impl_vulkan.cpp` | Vulkan |
| `example_glfw_metal` | `imgui_impl_glfw.cpp` | `imgui_impl_metal.mm` | Metal (macOS) |
| `example_glfw_wgpu` | `imgui_impl_glfw.cpp` | `imgui_impl_wgpu.cpp` | WebGPU |

### Cross-Platform (SDL)

| Example | Platform Backend | Renderer Backend | Notes |
|---------|-----------------|------------------|-------|
| `example_sdl2_opengl3` | `imgui_impl_sdl2.cpp` | `imgui_impl_opengl3.cpp` | SDL2 + OpenGL |
| `example_sdl3_opengl3` | `imgui_impl_sdl3.cpp` | `imgui_impl_opengl3.cpp` | SDL3 + OpenGL |
| `example_sdl3_sdlgpu3` | `imgui_impl_sdl3.cpp` | `imgui_impl_sdlgpu3.cpp` | SDL3 + SDL_GPU |
| `example_sdl2_vulkan` | `imgui_impl_sdl2.cpp` | `imgui_impl_vulkan.cpp` | SDL2 + Vulkan |

**Sources:** [docs/EXAMPLES.md:51-131]()

---

## Custom Backend Development

For guidance on writing custom backends, see [Custom Backend Development](#3.4).

**Key considerations**:
- **Use standard backends first**: Standard backends are battle-tested and handle edge cases correctly. Custom backends often have fewer features and more bugs.
- **Platform backends are harder**: Input handling, IME support, multi-viewport, and DPI awareness have many subtleties. Renderer backends are more straightforward.
- **Start with one platform**: Get desktop builds working first (e.g., Win32 + your renderer) before attempting other platforms.
- **Reference existing backends**: Study similar backends in [backends/]() folder as templates.

**Sources:** [docs/BACKENDS.md:126-171]()

---

