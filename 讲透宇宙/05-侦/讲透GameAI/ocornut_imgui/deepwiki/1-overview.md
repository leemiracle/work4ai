<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE.txt
- docs/BACKENDS.md
- docs/CHANGELOG.txt
- docs/EXAMPLES.md
- examples/example_apple_opengl3/Makefile
- examples/example_apple_opengl3/example_apple_opengl3.xcodeproj/project.pbxproj
- imconfig.h
- imgui.cpp
- imgui.h
- imgui_internal.h

</details>



## Purpose and Scope

This document provides a high-level introduction to Dear ImGui, explaining what it is, its immediate mode paradigm, and the overall system architecture. For detailed integration steps, see [Getting Started](#5.1). For information about configuring and customizing Dear ImGui, see [Configuration and Customization](#6).

## What is Dear ImGui

Dear ImGui is a bloat-free graphical user interface library for C++ that outputs optimized vertex buffers for rendering in 3D-pipeline-enabled applications. It is designed to enable fast iterations and empower programmers to create content creation tools and visualization/debug tools.

### Key Characteristics

| Characteristic | Description | Primary Files |
|----------------|-------------|---------------|
| **Self-contained** | No external dependencies | [imgui.cpp:1-18683](), [imgui.h:1-4334]() |
| **Renderer agnostic** | Works with any graphics API that can render textured triangles | [imgui_draw.cpp]() |
| **Platform agnostic** | Runs on desktop, mobile, consoles, embedded | [backends/]() folder |
| **Immediate mode** | Minimizes state synchronization and UI-related state storage | [imgui.cpp:111-122]() |
| **Modular** | Core + Widgets + Tables + Draw + Demo components | [imgui_widgets.cpp](), [imgui_tables.cpp](), [imgui_draw.cpp](), [imgui_demo.cpp]() |

### Core Library Files

```mermaid
graph TB
    imgui_h["imgui.h<br/>Public API Headers<br/>~4335 lines"]
    imgui_cpp["imgui.cpp<br/>Core Implementation<br/>~18684 lines"]
    imgui_widgets["imgui_widgets.cpp<br/>Widget Implementation"]
    imgui_tables["imgui_tables.cpp<br/>Table System"]
    imgui_draw["imgui_draw.cpp<br/>Draw Commands & Fonts"]
    imgui_demo["imgui_demo.cpp<br/>Demo & Documentation"]
    imgui_internal["imgui_internal.h<br/>Internal APIs<br/>~4133 lines"]
    
    imgui_cpp --> imgui_h
    imgui_widgets --> imgui_h
    imgui_tables --> imgui_h
    imgui_draw --> imgui_h
    imgui_demo --> imgui_h
    
    imgui_cpp --> imgui_internal
    imgui_widgets --> imgui_internal
    imgui_tables --> imgui_internal
```
Sources: [imgui.cpp:1-18683](), [imgui.h:1-4334](), [imgui_internal.h:1-4132]()

The library favors simplicity and productivity over features like full internationalization or accessibility, making it particularly suited for developer tools rather than end-user applications.
Sources: [imgui.cpp:111-122]()

## Immediate Mode GUI Paradigm

Dear ImGui implements the immediate mode GUI paradigm, which differs fundamentally from traditional retained-mode interfaces. In immediate mode, UI elements are created and rendered every frame based on the current application state, rather than maintaining persistent UI objects.

### Core Principle

```mermaid
graph LR
    AppState["Application State"] --> UICode["UI Code Execution"]
    UICode --> DrawCommands["ImDrawList Commands"]
    DrawCommands --> Render["Render Frame"]
    Render --> Display["Display Output"]
    Display --> AppState
```

### Benefits

- **Minimal state synchronization**: UI reflects current application state automatically
- **Reduced bugs**: No complex UI state management or synchronization issues
- **Dynamic interfaces**: Easy to create UI that changes based on runtime conditions
- **Simple debugging**: UI state problems are immediately visible
Sources: [imgui.cpp:111-122]()

### Example Pattern

The typical Dear ImGui code pattern demonstrates immediate mode principles:

```cpp
// Called every frame
if (ImGui::Button("Save"))
    MySaveFunction();
ImGui::InputText("string", buf, IM_ARRAYSIZE(buf));
```

## High-Level Architecture

Dear ImGui follows a modular architecture with clear separation between core functionality, platform integration, and rendering. The repository contains approximately 16,000 lines of core code organized into distinct subsystems.

### Repository Structure and Importance

**Repository Structure by Component Importance**
```mermaid
graph TB
    subgraph "Core Library"
        Core["imgui.cpp<br/>~18,684 lines<br/>Context, IO, Frame Lifecycle"]
        Widgets["imgui_widgets.cpp<br/>Widget Implementation"]
        Tables["imgui_tables.cpp<br/>Table System"]
        Draw["imgui_draw.cpp<br/>Draw Commands & Fonts"]
        Demo["imgui_demo.cpp<br/>Demo & Documentation"]
    end
    
    subgraph "Backend System"
        PlatBackends["Platform Backends<br/>GLFW, SDL2/3, Win32<br/>OSX, Android"]
        RenderBackends["Renderer Backends<br/>Vulkan, OpenGL, DX11/12<br/>Metal, WebGPU"]
    end
    
    subgraph "Font System"
        FontCore["Font Atlas<br/>imgui_draw.cpp"]
        STB["STB TrueType<br/>imstb_truetype.h"]
        FreeType["FreeType Integration<br/>imgui_freetype.cpp"]
    end
    
    subgraph "Examples & Build"
        Examples["Example Applications<br/>20+ combinations"]
        CI["CI/CD Pipeline<br/>.github/workflows/build.yml"]
    end
    
    Core --> Widgets
    Core --> Tables
    Core --> Draw
    Core --> Demo
    
    Core --> PlatBackends
    Core --> RenderBackends
    
    Draw --> FontCore
    FontCore --> STB
    FontCore --> FreeType
    
    PlatBackends --> Examples
    RenderBackends --> Examples
    Examples --> CI
```
Sources: [imgui.cpp:1-18683](), [imgui_internal.h:1-4132](), [docs/BACKENDS.md:75-105]()

### Overall System Components

**Component Integration and Data Flow**
```mermaid
graph TB
    subgraph "Core Library - imgui/*.cpp"
        Core["imgui.cpp<br/>ImGuiContext, ImGuiIO<br/>CreateContext, NewFrame, Render"]
        Widgets["imgui_widgets.cpp<br/>Button, InputText<br/>TreeNode, Selectable"]
        Tables["imgui_tables.cpp<br/>BeginTable, TableNextRow"]
        Draw["imgui_draw.cpp<br/>ImDrawList, ImDrawData<br/>ImFontAtlas, ImFont"]
        Demo["imgui_demo.cpp<br/>ShowDemoWindow"]
    end
    
    subgraph "Platform Backends - backends/imgui_impl_*.cpp"
        GLFW["imgui_impl_glfw.cpp<br/>ImGui_ImplGlfw_Init<br/>ImGui_ImplGlfw_NewFrame"]
        SDL3["imgui_impl_sdl3.cpp<br/>ImGui_ImplSDL3_Init<br/>ImGui_ImplSDL3_NewFrame"]
        Win32["imgui_impl_win32.cpp<br/>ImGui_ImplWin32_Init<br/>ImGui_ImplWin32_NewFrame"]
    end
    
    subgraph "Renderer Backends - backends/imgui_impl_*.cpp"
        Vulkan["imgui_impl_vulkan.cpp<br/>ImGui_ImplVulkan_Init<br/>ImGui_ImplVulkan_RenderDrawData"]
        OpenGL3["imgui_impl_opengl3.cpp<br/>ImGui_ImplOpenGL3_Init<br/>ImGui_ImplOpenGL3_RenderDrawData"]
        DX12["imgui_impl_dx12.cpp<br/>ImGui_ImplDX12_Init<br/>ImGui_ImplDX12_RenderDrawData"]
    end
    
    subgraph "Font System"
        FontAtlas["ImFontAtlas<br/>AddFontFromFileTTF<br/>AddFontDefaultVector"]
        STB["imstb_truetype.h<br/>Default rasterizer"]
        FreeType["imgui_freetype.cpp<br/>Optional high-quality rasterizer"]
    end
    
    subgraph "Examples - examples/"
        ExampleGLFW["example_glfw_vulkan<br/>example_glfw_opengl3"]
        ExampleWin32["example_win32_directx12<br/>example_win32_directx11"]
        ExampleSDL["example_sdl3_opengl3<br/>example_sdl3_sdlgpu3"]
    end
    
    Core --> Widgets
    Core --> Tables
    Core --> Draw
    
    GLFW -.->|"io.AddKeyEvent<br/>io.AddMousePosEvent"| Core
    SDL3 -.->|"io.DisplaySize<br/>io.DeltaTime"| Core
    Win32 -.->|"io.BackendFlags"| Core
    
    Draw -->|"Generates<br/>ImDrawData"| Vulkan
    Draw -->|"Generates<br/>ImDrawData"| OpenGL3
    Draw -->|"Generates<br/>ImDrawData"| DX12
    
    FontAtlas --> STB
    FontAtlas --> FreeType
    FontAtlas --> Draw
    
    ExampleGLFW --> GLFW
    ExampleGLFW --> Vulkan
    ExampleWin32 --> Win32
    ExampleWin32 --> DX12
    ExampleSDL --> SDL3
    ExampleSDL --> OpenGL3
```
Sources: [imgui.cpp:1-18683](), [imgui.h:1-4334](), [docs/BACKENDS.md:75-105](), [docs/EXAMPLES.md:53-131]()

### Backend Architecture: The "Sandwich" Pattern

Dear ImGui core sits between platform and renderer backends, forming a three-layer architecture where the core layer is independent of both platform and graphics API.

**Backend Integration Pattern and Frame Flow**
```mermaid
sequenceDiagram
    participant App as Application main
    participant Platform as Platform Backend<br/>ImGui_ImplXXX
    participant Core as ImGui Core<br/>ImGuiContext
    participant Renderer as Renderer Backend<br/>ImGui_ImplXXX
    participant GPU as Graphics API
    
    Note over App,GPU: Initialization Phase
    App->>Core: ImGui::CreateContext()
    App->>Platform: ImGui_ImplXXX_Init(window)
    Platform->>Core: Set io.BackendPlatformName<br/>io.BackendFlags
    App->>Renderer: ImGui_ImplXXX_Init(device)
    Renderer->>Core: Set io.BackendRendererName<br/>io.BackendFlags
    Renderer->>GPU: Create shaders, pipelines, buffers
    
    Note over App,GPU: Frame Loop (Repeats)
    App->>Platform: Poll/Process Events
    Platform->>Core: io.AddMousePosEvent<br/>io.AddKeyEvent<br/>io.AddMouseButtonEvent
    
    App->>Platform: ImGui_ImplXXX_NewFrame()
    Platform->>Core: Update io.DeltaTime<br/>io.DisplaySize
    
    App->>Renderer: ImGui_ImplXXX_NewFrame()
    App->>Core: ImGui::NewFrame()
    
    App->>Core: ImGui::Button("Click me")<br/>ImGui::Text("Hello")<br/>...
    Core->>Core: Build draw lists
    
    App->>Core: ImGui::Render()
    Core->>Core: Finalize ImDrawData
    
    App->>Core: GetDrawData()
    App->>Renderer: ImGui_ImplXXX_RenderDrawData(draw_data)
    Renderer->>GPU: Upload vertex/index buffers
    Renderer->>GPU: Set pipeline state
    Renderer->>GPU: Draw indexed primitives
    
    App->>GPU: Present frame
    
    Note over App,GPU: Shutdown Phase
    App->>Renderer: ImGui_ImplXXX_Shutdown()
    Renderer->>GPU: Destroy resources
    App->>Platform: ImGui_ImplXXX_Shutdown()
    App->>Core: ImGui::DestroyContext()
```

This separation allows mixing any platform backend with any renderer backend (e.g., GLFW+Vulkan, Win32+DX12, SDL3+Metal, SDL2+OpenGL).
Sources: [imgui.cpp:280-386](), [docs/BACKENDS.md:1-63]()

## Core Components

### Internal Architecture

Dear ImGui's core architecture centers around the `ImGuiContext` structure, which manages all UI state, windows, and the frame lifecycle.

**Dear ImGui Core Internal Architecture**
```mermaid
graph TB
    subgraph "Frame Lifecycle"
        CreateCtx["ImGui::CreateContext"]
        NewFrame["ImGui::NewFrame"]
        WidgetCalls["Widget API Calls<br/>Button, Text, InputText"]
        Render["ImGui::Render"]
        GetDrawData["ImGui::GetDrawData"]
        
        CreateCtx --> NewFrame
        NewFrame --> WidgetCalls
        WidgetCalls --> Render
        Render --> GetDrawData
    end
    
    subgraph "Core State Management"
        Context["ImGuiContext<br/>Global state container"]
        IO["ImGuiIO<br/>Input/Output interface"]
        Style["ImGuiStyle<br/>Visual styling"]
        WindowStack["Window Stack<br/>ImVector&lt;ImGuiWindow*&gt;"]
        IDStack["ID Stack<br/>ImVector&lt;ImGuiID&gt;"]
        
        Context --> IO
        Context --> Style
        Context --> WindowStack
        Context --> IDStack
    end
    
    subgraph "Widget System"
        ButtonBehavior["ButtonBehavior<br/>Core interaction"]
        InputTextEx["InputTextEx<br/>Text editing state"]
        SliderBehavior["SliderBehavior<br/>Drag interaction"]
        TreeNodeBehavior["TreeNodeBehaviorIsOpen"]
        
        WidgetCalls --> ButtonBehavior
        WidgetCalls --> InputTextEx
        WidgetCalls --> SliderBehavior
        WidgetCalls --> TreeNodeBehavior
    end
    
    subgraph "Table System"
        BeginTable["BeginTable"]
        TableSetupColumn["TableSetupColumn"]
        TableNextRow["TableNextRow"]
        EndTable["EndTable"]
        DrawSplitter["ImDrawListSplitter<br/>Column clipping"]
        
        BeginTable --> TableSetupColumn
        TableSetupColumn --> TableNextRow
        TableNextRow --> EndTable
        BeginTable --> DrawSplitter
    end
    
    subgraph "Drawing System"
        DrawList["ImDrawList<br/>Per-window commands"]
        DrawCmd["ImDrawCmd<br/>GPU draw calls"]
        DrawData["ImDrawData<br/>Final render data"]
        FontAtlas["ImFontAtlas<br/>Texture management"]
        
        DrawList --> DrawCmd
        DrawList --> DrawData
        FontAtlas --> DrawList
    end
    
    NewFrame --> Context
    WidgetCalls --> Context
    Context --> WindowStack
    
    ButtonBehavior --> DrawList
    InputTextEx --> DrawList
    SliderBehavior --> DrawList
    
    BeginTable --> DrawList
    
    Render --> DrawData
```

The `ImGuiContext` ([imgui_internal.h:2050-2400]()) serves as the central state container, managing all windows, input state, and frame lifecycle. The `ImGuiIO` ([imgui.h:2000-2300]()) structure provides the interface between backends and core.
Sources: [imgui_internal.h:2050-2400](), [imgui.h:2000-2300](), [imgui.cpp:280-386]()

### Context and State Management

**ImGuiContext - Central State Container**
```mermaid
graph TB
    subgraph "ImGuiContext - imgui_internal.h"
        Windows["Windows<br/>ImVector&lt;ImGuiWindow*&gt;<br/>All created windows"]
        ActiveID["ActiveId<br/>ImGuiID<br/>Currently active widget"]
        HoveredID["HoveredId<br/>ImGuiID<br/>Currently hovered item"]
        NavID["NavId<br/>ImGuiID<br/>Keyboard/gamepad focus"]
        DrawDataBuilder["DrawDataBuilder<br/>ImDrawDataBuilder"]
        IOPtr["IO<br/>ImGuiIO*<br/>Input/output interface"]
    end
    
    subgraph "ImGuiIO - imgui.h"
        ConfigFlags["ConfigFlags<br/>ImGuiConfigFlags"]
        BackendFlags["BackendFlags<br/>ImGuiBackendFlags"]
        DisplaySize["DisplaySize<br/>ImVec2"]
        DeltaTime["DeltaTime<br/>float"]
        MousePos["MousePos<br/>ImVec2"]
        KeysData["KeysData<br/>ImGuiKeyData array"]
        Fonts["Fonts<br/>ImFontAtlas*"]
    end
    
    subgraph "ImGuiWindow - imgui_internal.h"
        Name["Name<br/>const char*"]
        WindowID["ID<br/>ImGuiID"]
        WindowFlags["Flags<br/>ImGuiWindowFlags"]
        WindowPos["Pos<br/>ImVec2"]
        WindowSize["Size<br/>ImVec2"]
        DC["DC<br/>ImGuiWindowTempData<br/>Per-frame state"]
        WindowDrawList["DrawList<br/>ImDrawList*"]
    end
    
    Windows --> IOPtr
    DrawDataBuilder --> IOPtr
    Windows -.->|"Contains"| WindowDrawList
```
Sources: [imgui_internal.h:2050-2400](), [imgui.h:2000-2300]()

### Rendering Pipeline

```mermaid
graph LR
    subgraph "UI Code Execution"
        Begin["ImGui::Begin()"]
        Button["ImGui::Button()"]
        Text["ImGui::Text()"]
    end
    
    subgraph "ImDrawList - Per-Window Commands"
        AddRect["AddRect()"]
        AddText["AddText()"]
        AddTriangle["AddTriangle()"]
        VtxBuffer["VtxBuffer<br/>ImVector&lt;ImDrawVert&gt;"]
        IdxBuffer["IdxBuffer<br/>ImVector&lt;ImDrawIdx&gt;"]
        CmdBuffer["CmdBuffer<br/>ImVector&lt;ImDrawCmd&gt;"]
    end
    
    subgraph "ImDrawData - All Windows"
        CmdLists["CmdLists<br/>ImDrawList**"]
        TotalVtxCount["TotalVtxCount<br/>int"]
        TotalIdxCount["TotalIdxCount<br/>int"]
        Textures["Textures<br/>ImVector&lt;ImTextureData*&gt;"]
    end
    
    subgraph "Renderer Backend"
        UploadBuffers["Upload VB/IB"]
        SetTexture["Bind Texture"]
        DrawIndexed["DrawIndexed()"]
    end
    
    Begin --> AddRect
    Button --> AddRect
    Button --> AddText
    Text --> AddText
    
    AddRect --> VtxBuffer
    AddRect --> IdxBuffer
    AddRect --> CmdBuffer
    AddText --> VtxBuffer
    AddText --> IdxBuffer
    AddText --> CmdBuffer
    
    VtxBuffer --> CmdLists
    IdxBuffer --> CmdLists
    CmdBuffer --> CmdLists
    
    CmdLists --> UploadBuffers
    CmdLists --> SetTexture
    CmdLists --> DrawIndexed
```

### Widget System

Dear ImGui provides a comprehensive widget system:

| Widget Category | Key Functions | Implementation |
|-----------------|---------------|----------------|
| **Basic** | `Button()`, `Text()`, `Checkbox()` | [imgui_widgets.cpp]() |
| **Input** | `InputText()`, `InputFloat()`, `InputInt()` | [imgui_widgets.cpp]() |
| **Layout** | `BeginChild()`, `Separator()`, `Spacing()` | [imgui_widgets.cpp]() |
| **Trees** | `TreeNode()`, `CollapsingHeader()` | [imgui_widgets.cpp]() |
| **Selectables** | `Selectable()`, `ListBox()` | [imgui_widgets.cpp]() |
| **Menus** | `BeginMenu()`, `MenuItem()` | [imgui_widgets.cpp]() |
| **Colors** | `ColorEdit4()`, `ColorPicker4()` | [imgui_widgets.cpp]() |
| **Tabs** | `BeginTabBar()`, `BeginTabItem()` | [imgui_widgets.cpp]() |

All widgets follow the immediate mode pattern and internally call `ItemAdd()` ([imgui.cpp:9600-9800]()) to register with the layout system.
Sources: [imgui.cpp:9600-9800](), [imgui_internal.h:2050-2400](), [imgui.h:2000-2300]()

## Backend System

Dear ImGui uses a dual backend architecture that separates platform concerns from rendering concerns, enabling flexible integration with different systems. For details, see [Backend Architecture](#3.1).

### Platform Backends - Input & Windowing

Platform backends handle input processing and window management. Each backend implements a standard interface. For details, see [Platform Backends](#3.2).

| Backend | Init Function | NewFrame Function | Key Features |
|---------|---------------|-------------------|--------------|
| **GLFW** | `ImGui_ImplGlfw_Init()` | `ImGui_ImplGlfw_NewFrame()` | Cross-platform, gamepad support |
| **SDL2** | `ImGui_ImplSDL2_Init()` | `ImGui_ImplSDL2_NewFrame()` | Legacy SDL, wide platform support |
| **SDL3** | `ImGui_ImplSDL3_Init()` | `ImGui_ImplSDL3_NewFrame()` | Modern SDL, improved API |
| **Win32** | `ImGui_ImplWin32_Init()` | `ImGui_ImplWin32_NewFrame()` | Native Windows, DPI-aware |
| **OSX** | `ImGui_ImplOSX_Init()` | `ImGui_ImplOSX_NewFrame()` | Native macOS/iOS |
| **Android** | `ImGui_ImplAndroid_Init()` | `ImGui_ImplAndroid_NewFrame()` | Touch input support |

Platform backends update `ImGuiIO` fields ([imgui.h:2000-2300]()):
- `io.DisplaySize` - Current display/window dimensions
- `io.DeltaTime` - Time elapsed since last frame
- `io.AddKeyEvent()` - Keyboard input events
- `io.AddMousePosEvent()` - Mouse position updates
- `io.AddMouseButtonEvent()` - Mouse button state
Sources: [docs/BACKENDS.md:75-85](), [imgui.h:2000-2300]()

### Renderer Backends - Graphics API Integration

Renderer backends implement rendering of `ImDrawData` ([imgui.h:2800-2900]()). For details, see [Renderer Backends](#3.3).

| Backend | Init Function | RenderDrawData Function | Graphics API |
|---------|---------------|-------------------------|--------------|
| **Vulkan** | `ImGui_ImplVulkan_Init()` | `ImGui_ImplVulkan_RenderDrawData()` | Vulkan 1.0+ |
| **OpenGL3** | `ImGui_ImplOpenGL3_Init()` | `ImGui_ImplOpenGL3_RenderDrawData()` | OpenGL 3.0+, ES 2.0+, WebGL |
| **DirectX 11** | `ImGui_ImplDX11_Init()` | `ImGui_ImplDX11_RenderDrawData()` | D3D11 |
| **DirectX 12** | `ImGui_ImplDX12_Init()` | `ImGui_ImplDX12_RenderDrawData()` | D3D12 |
| **Metal** | `ImGui_ImplMetal_Init()` | `ImGui_ImplMetal_RenderDrawData()` | Metal (macOS/iOS) |
| **WebGPU** | `ImGui_ImplWGPU_Init()` | `ImGui_ImplWGPU_RenderDrawData()` | WebGPU/Dawn |

Renderer backends handle:
- Creating and uploading vertex/index buffers from `ImDrawData`
- Managing texture resources through `ImTextureData` (v1.92+)
- Setting up render state (blend mode, scissor rects)
- Executing draw commands from `ImDrawCmd` list
Sources: [docs/BACKENDS.md:87-101](), [imgui.h:2800-2900]()

### Backend Flags and Capabilities

Backends set capability flags in `io.BackendFlags` ([imgui.h:1670-1690]()):

| Flag | Meaning | Set By |
|------|---------|--------|
| `ImGuiBackendFlags_HasGamepad` | Gamepad/controller support | Platform backend |
| `ImGuiBackendFlags_HasMouseCursors` | Custom cursor shapes | Platform backend |
| `ImGuiBackendFlags_HasSetMousePos` | Can reposition mouse cursor | Platform backend |
| `ImGuiBackendFlags_RendererHasTextures` | Dynamic texture support (v1.92+) | Renderer backend |
| `ImGuiBackendFlags_RendererHasVtxOffset` | 32-bit indices supported | Renderer backend |
Sources: [imgui.h:1670-1690]()

### Example Combinations

Examples demonstrate various backend combinations ([examples/]() folder). For details, see [Integration Examples](#5).

```mermaid
graph LR
    subgraph "Desktop Examples"
        E1["example_glfw_vulkan<br/>GLFW + Vulkan"]
        E2["example_glfw_opengl3<br/>GLFW + OpenGL3"]
        E3["example_win32_directx12<br/>Win32 + DirectX12"]
        E4["example_sdl3_opengl3<br/>SDL3 + OpenGL3"]
    end
    
    subgraph "Mobile/Web Examples"
        E5["example_android_opengl3<br/>Android + OpenGL ES"]
        E6["example_apple_metal<br/>iOS/macOS + Metal"]
        E7["example_emscripten_wgpu<br/>Emscripten + WebGPU"]
    end
```
Sources: [docs/EXAMPLES.md:53-131]()

## Font System

Dear ImGui includes a comprehensive font system with significant improvements in v1.92+ (June 2025), introducing dynamic font loading and runtime font scaling. For details, see [Font System](#4).

### Font Architecture (v1.92+)

**Font Rendering Pipeline and Dynamic Scaling**
```mermaid
graph TB
    subgraph "Font Loading (v1.92+)"
        App["Application"]
        AddFont["io.Fonts->AddFontFromFileTTF"]
        FontConfig["ImFontConfig<br/>Size, RasterizerDensity"]
        FontSrc["ImFontSrc<br/>Font source data"]
        
        App --> AddFont
        AddFont --> FontConfig
        FontConfig --> FontSrc
    end
    
    subgraph "Rasterization Backends"
        STB["STB TrueType<br/>imstb_truetype.h<br/>Default"]
        FT["FreeType<br/>imgui_freetype.cpp<br/>High quality, SVG support"]
        
        FontSrc --> STB
        FontSrc --> FT
    end
    
    subgraph "Font Atlas Management"
        FontAtlas["ImFontAtlas<br/>Texture management"]
        ImFont["ImFont<br/>Per-family"]
        FontBaked["ImFontBaked<br/>Per-size instance"]
        GlyphData["Glyph Data<br/>Metrics, UV coords"]
        
        STB --> FontBaked
        FT --> FontBaked
        FontAtlas --> ImFont
        ImFont --> FontBaked
        FontBaked --> GlyphData
    end
    
    subgraph "Texture System (v1.92+)"
        TextureData["ImTextureData<br/>GPU texture wrapper"]
        TextureRef["ImTextureRef<br/>High-level reference"]
        TexStatus["Status: WantCreate<br/>OK, WantUpdate<br/>WantDestroy"]
        
        FontAtlas --> TextureData
        TextureData --> TexStatus
        TextureData --> TextureRef
    end
    
    subgraph "Rendering"
        DrawList["ImDrawList"]
        DrawCmd["ImDrawCmd<br/>References texture"]
        Backend["Renderer Backend<br/>ImGui_ImplXXX_RenderDrawData"]
        
        GlyphData --> DrawList
        TextureRef --> DrawCmd
        DrawList --> DrawCmd
        DrawCmd --> Backend
        Backend --> TextureData
    end
    
    subgraph "Dynamic Scaling"
        PushFont["ImGui::PushFont(font, size)"]
        FontScaleDpi["style.FontScaleDpi"]
        DynamicSize["size = (requested ?: FontSizeBase)<br/>* FontScaleDpi"]
        
        PushFont --> DynamicSize
        FontScaleDpi --> DynamicSize
        DynamicSize --> FontBaked
    end
```
Sources: [imgui.cpp:390-504](), [imgui_internal.h:800-900]()

### Key Features in v1.92+

| Feature | Description | Benefit |
|---------|-------------|---------|
| **Dynamic Font Loading** | Glyphs load on-demand | No need to specify glyph ranges |
| **Multi-Size Fonts** | `PushFont(font, size)` changes size dynamically | Single font file, multiple sizes |
| **Dynamic Texture Atlas** | Atlas grows automatically | No texture size limits |
| **SVG Font Support** | Via FreeType + LunaSVG/PlutoSVG | Colorful emojis/icons |
Sources: [docs/CHANGELOG.txt:74-76]()

### Font Loading API

```cpp
// Basic usage (v1.92+)
ImFontAtlas* atlas = ImGui::GetIO().Fonts;
ImFont* font = atlas->AddFontFromFileTTF("path/to/font.ttf", 0.0f); // 0.0f = auto size

// Using different sizes
ImGui::PushFont(font, 16.0f);  // 16 pixels
ImGui::Text("Small text");
ImGui::PopFont();

ImGui::PushFont(font, 32.0f);  // 32 pixels
ImGui::Text("Large text");
ImGui::PopFont();
```

### Font Loader Interface

The `ImFontLoader` interface ([imgui_internal.h:800-900]()) abstracts font rasterization. For details, see [STB TrueType Backend](#4.2) and [FreeType Integration](#4.3).

| Loader | File | Quality | Performance | Features |
|--------|------|---------|-------------|----------|
| **STB TrueType** | `imstb_truetype.h` | Good | Fast | Default, no dependencies |
| **FreeType** | `imgui_freetype.cpp` | Excellent | Moderate | Hinting, SVG fonts, better glyph quality |

To enable FreeType:
```cpp
#define IMGUI_ENABLE_FREETYPE
```
Sources: [imgui_internal.h:800-900](), [imgui_internal.h:128-131]()

### Glyph Ranges (Legacy, Pre-v1.92)

Before v1.92, glyph ranges had to be specified explicitly:

```cpp
// Pre-v1.92 (no longer needed with updated backends)
ImFontConfig config;
config.GlyphRanges = io.Fonts->GetGlyphRangesJapanese();
io.Fonts->AddFontFromFileTTF("font.ttf", 16.0f, &config);
```

With v1.92+ and `ImGuiBackendFlags_RendererHasTextures`, specifying glyph ranges is unnecessary—glyphs load dynamically as needed.

### Font Exclusion Ranges

To prevent a merged font from providing certain glyphs:

```cpp
// Exclude icon range from primary font
static ImWchar exclude_ranges[] = { ICON_MIN_FA, ICON_MAX_FA, 0 };
ImFontConfig cfg1;
cfg1.GlyphExcludeRanges = exclude_ranges;
io.Fonts->AddFontFromFileTTF("primary.ttf", 0.0f, &cfg1);

// Add icon font
ImFontConfig cfg2;
cfg2.MergeMode = true;
io.Fonts->AddFontFromFileTTF("icons.ttf", 0.0f, &cfg2);
```

## Integration Overview

Integrating Dear ImGui into an application involves three main steps:

1. **Input Integration**: Wire mouse/keyboard/gamepad inputs through platform backend
2. **Texture Management**: Upload font atlas texture to GPU through renderer backend  
3. **Rendering Integration**: Render textured triangles using provided vertex buffers

The [examples/]() folder contains complete integration examples for various platform and renderer combinations, demonstrating the typical setup pattern. For details, see [Getting Started](#5.1).
Sources: [docs/EXAMPLES.md:16-36]()

---

