<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- imconfig.h
- imgui.cpp
- imgui.h
- imgui_internal.h

</details>



This document provides a comprehensive overview of Dear ImGui's core architecture, including the central context system, frame lifecycle, and how the major subsystems interact. It covers the fundamental design patterns and data structures that make Dear ImGui's immediate mode paradigm work.

For specific details about individual subsystems, see [Context and IO System](#2.1), [Window and Layout System](#2.2), [Widget System](#2.3), [Drawing System](#2.4), [Tables System](#2.5), [Input and Navigation](#2.6), and [Text Input System](#2.7). For backend integration details, see [Backend System](#3).

## Immediate Mode Paradigm

Dear ImGui implements an immediate mode graphical user interface (IMGUI) paradigm where the UI is completely rebuilt every frame through direct function calls. This contrasts with retained mode systems where UI elements are created once and then updated. The immediate mode approach provides several advantages:

- **No state synchronization**: UI code directly reflects application state without manual sync
- **Simple mental model**: UI logic is expressed in straightforward procedural code
- **Dynamic UI**: Easy to show/hide elements or change structure based on runtime conditions
- **No construction/destruction overhead**: No need to manage widget lifecycles

The architecture centers on a global `ImGuiContext` structure accessible via `GImGui` that maintains all persistent state between frames. The system cleanly separates platform concerns (input/windowing), rendering concerns (graphics APIs), and UI logic.
Sources: [imgui.cpp:110-128](), [imgui.cpp:212-214]()

## System Overview

```mermaid
graph TB
    subgraph ApplicationCode["Application Code"]
        UserCode["User Application"]
        DemoWindow["imgui_demo.cpp<br/>ImGui::ShowDemoWindow()"]
    end
    
    subgraph CoreLibrary["Dear ImGui Core Library"]
        subgraph MainFiles["Primary Files"]
            ImGuiCpp["imgui.cpp"]
            ImGuiH["imgui.h"]
            ImGuiInternal["imgui_internal.h"]
        end
        
        subgraph ContextSystem["Context System"]
            GImGui["extern IMGUI_API ImGuiContext* GImGui"]
            ImGuiContext["struct ImGuiContext"]
            CreateContext["ImGui::CreateContext()"]
            DestroyContext["ImGui::DestroyContext()"]
        end
        
        subgraph FrameCycle["Frame Lifecycle"]
            NewFrame["ImGui::NewFrame()"]
            WidgetAPICalls["Widget API Calls<br/>ImGui::Button()<br/>ImGui::Text()<br/>ImGui::InputText()"]
            Render["ImGui::Render()"]
            GetDrawData["ImGui::GetDrawData()"]
        end
        
        subgraph Subsystems["Core Subsystems"]
            ImGuiWidgets["Widget System"]
            ImGuiTables["Tables System"]
            ImGuiDraw["Drawing System"]
            ImGuiInputNav["Input & Navigation"]
            ImGuiTextEdit["Text Input System"]
            ImGuiWindowLayout["Window & Layout System"]
            ImGuiFont["Font System"]
        end
        
        subgraph StateManagement["State Management"]
            ImGuiIO["ImGuiIO<br/>input/output"]
            ImGuiStyle["ImGuiStyle<br/>visual styling"]
            WindowStack["Window Stack<br/>ImVector<ImGuiWindow*>"]
            IDStack["ID Stack<br/>ImVector<ImGuiID>"]
        end
    end
    
    subgraph BackendLayer["Backend Layer"]
        PlatformBackends["Platform Backends<br/>(e.g., imgui_impl_glfw.cpp)"]
        RendererBackends["Renderer Backends<br/>(e.g., imgui_impl_opengl3.cpp)"]
    end
    
    UserCode --> NewFrame
    DemoWindow --> WidgetAPICalls
    
    CreateContext --> ImGuiContext
    ImGuiContext --> GImGui
    
    NewFrame --> WidgetAPICalls
    WidgetAPICalls --> Render
    Render --> GetDrawData
    
    GImGui --> ImGuiIO
    GImGui --> ImGuiStyle
    GImGui --> WindowStack
    GImGui --> IDStack
    
    WidgetAPICalls --> ImGuiWidgets
    WidgetAPICalls --> ImGuiTables
    WidgetAPICalls --> ImGuiDraw
    WidgetAPICalls --> ImGuiInputNav
    WidgetAPICalls --> ImGuiTextEdit
    WidgetAPICalls --> ImGuiWindowLayout
    WidgetAPICalls --> ImGuiFont
    
    ImGuiIO --> PlatformBackends
    GetDrawData --> RendererBackends
    
    style ImGuiContext fill:#f9f,stroke:#333,stroke-width:3px
    style GImGui fill:#fcf,stroke:#333,stroke-width:2px
```

**Dear ImGui Core Architecture and File Organization**
Sources: [imgui.h:1-59](), [imgui.cpp:1-103](), [imgui_internal.h:1-44]()

## ImGuiContext and Global State Management

The entire Dear ImGui system centers on a single `ImGuiContext` structure that holds all persistent state. This context is accessed globally via the `GImGui` pointer (defined in `imgui_internal.h`) and provides the foundation for the immediate mode paradigm by maintaining state consistency across frames. For details, see [Context and IO System](#2.1).

```mermaid
graph TD
    subgraph ContextManagementAPI["Context Management API"]
        CreateContext["ImGui::CreateContext()<br/>imgui.cpp"]
        DestroyContext["ImGui::DestroyContext()<br/>imgui.cpp"]
        GetCurrentContext["ImGui::GetCurrentContext()<br/>imgui.cpp"]
        SetCurrentContext["ImGui::SetCurrentContext()<br/>imgui.cpp"]
    end
    
    subgraph GlobalContextAccess["Global Context Access"]
        GImGui["extern IMGUI_API ImGuiContext* GImGui<br/>imgui_internal.h"]
        GetIO["ImGui::GetIO()"]
        GetStyle["ImGui::GetStyle()"]
        GetDrawData["ImGui::GetDrawData()"]
        GetPlatformIO["ImGui::GetPlatformIO()"]
    end
    
    subgraph ImGuiContextStruct["struct ImGuiContext (imgui_internal.h)"]
        IO["ImGuiIO IO<br/>Input/output state"]
        PlatformIO["ImGuiPlatformIO PlatformIO<br/>Platform hooks"]
        Style["ImGuiStyle Style<br/>Visual parameters"]
        DrawDataBuilder["ImDrawDataBuilder DrawDataBuilder<br/>Builds ImDrawData"]
        Windows["ImVector<ImGuiWindow*> Windows<br/>All windows"]
        CurrentWindow["ImGuiWindow* CurrentWindow<br/>Active window"]
        Font["ImFontAtlas* Font<br/>Font atlas"]
        FontSize["float FontSize<br/>Current font size"]
        ActiveId["ImGuiID ActiveId<br/>Active widget"]
        HoveredId["ImGuiID HoveredId<br/>Hovered widget"]
        NavWindow["ImGuiWindow* NavWindow<br/>Keyboard nav window"]
        FrameCount["int FrameCount<br/>Frame counter"]
        LastItemData["ImGuiLastItemData LastItemData<br/>Last item state"]
    end
    
    CreateContext --> GImGui
    SetCurrentContext --> GImGui
    GImGui --> ImGuiContextStruct
    
    GetIO --> IO
    GetStyle --> Style
    GetDrawData --> DrawDataBuilder
    GetPlatformIO --> PlatformIO
    
    ImGuiContextStruct --> Windows
    ImGuiContextStruct --> CurrentWindow
    ImGuiContextStruct --> Font
    ImGuiContextStruct --> ActiveId
    ImGuiContextStruct --> HoveredId
    ImGuiContextStruct --> NavWindow
    ImGuiContextStruct --> FrameCount
    ImGuiContextStruct --> LastItemData
    
    style ImGuiContextStruct fill:#f9f,stroke:#333,stroke-width:3px
    style GImGui fill:#fcf,stroke:#333,stroke-width:2px
```

**ImGuiContext Architecture and Access Patterns**
Sources: [imgui.h:392-400](), [imgui_internal.h:133-134](), [imgui_internal.h:220-227]()

### Context Lifecycle

The context must be created before any ImGui functions are called and provides consistent state management:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `ImGui::CreateContext()` | Initialize new context | Allocates `ImGuiContext`, initializes default `ImGuiIO` and `ImGuiStyle`, sets up font atlas, sets `GImGui` |
| `ImGui::SetCurrentContext()` | Switch active context | Updates `GImGui` pointer, used for multi-context scenarios (e.g., DLL boundaries) |
| `ImGui::GetCurrentContext()` | Access current context | Returns `GImGui`, used for assertions and debugging |
| `ImGui::DestroyContext()` | Cleanup context | Calls `Shutdown()`, frees windows, clears font atlas, deallocates context memory |

The typical initialization pattern in an application:
```cpp
ImGui::CreateContext();
ImGuiIO& io = ImGui::GetIO();
// Configure io.ConfigFlags, load fonts, etc.
```
Sources: [imgui.cpp:4200-4300]()

## Frame Processing Pipeline

Dear ImGui follows a strict frame-based lifecycle where the UI is completely rebuilt each frame. Each frame progresses through distinct phases that transform input events into rendered output. For details, see [Context and IO System](#2.1).

```mermaid
sequenceDiagram
    participant App as Application
    participant Platform as "Platform Backend<br/>imgui_impl_*.cpp"
    participant Core as "ImGui Core<br/>GImGui"
    participant Renderer as "Renderer Backend<br/>imgui_impl_*.cpp"
    
    Note over App,Renderer: Frame N begins
    
    App->>Platform: Poll OS Events
    Platform->>Core: io.AddMousePosEvent()<br/>io.AddKeyEvent()<br/>io.AddInputCharacter()
    
    App->>Renderer: ImGui_Impl*_NewFrame()
    Renderer->>Core: Update ImTextureData status
    
    App->>Platform: ImGui_Impl*_NewFrame()
    Platform->>Core: io.DisplaySize<br/>io.DeltaTime
    
    App->>Core: ImGui::NewFrame()
    Note over Core: g.FrameCount++<br/>UpdateMouseInputs()<br/>UpdateKeyboardInputs()<br/>g.CurrentWindow = NULL
    
    App->>Core: Begin("Window")<br/>Text("Hello")<br/>Button("Click")
    Note over Core: FindOrCreateWindow()<br/>g.CurrentWindow->DrawList<br/>ItemAdd()/ItemSize()
    
    App->>Core: ImGui::Render()
    Note over Core: EndFrame()<br/>FlattenIntoSingleLayer()<br/>Prepare ImDrawData
    
    App->>Core: ImGui::GetDrawData()
    Core-->>App: Return ImDrawData*
    
    App->>Renderer: ImGui_Impl*_RenderDrawData(draw_data)
    Note over Renderer: for each ImDrawCmd:<br/>bind texture<br/>set scissor rect<br/>draw indexed
    
    Note over App: SwapBuffers()
    Note over App,Renderer: Frame N+1 begins
```

**Frame Processing Pipeline**
Sources: [imgui.cpp:4400-4550](), [imgui.cpp:5000-5200](), [imgui.cpp:5280-5450]()

### Frame State Management

Each frame involves careful state transitions within `ImGuiContext`:

| Phase | Key Functions | State Changes | Critical Operations |
|-------|---------------|---------------|-------------------|
| **Input Collection** | `io.AddMousePosEvent()`, `io.AddKeyEvent()`, `io.AddInputCharacter()` | Update `g.IO` input queues | Platform backends feed input events into `ImGuiIO` queues |
| **Frame Initialization** | `ImGui::NewFrame()` | `g.FrameCount++`, clear `g.DrawDataBuilder`, reset temporary state | Call `UpdateInputEvents()`, `UpdateMouseInputs()`, `UpdateKeyboardInputs()` |
| **UI Construction** | `Begin()`, `End()`, `Text()`, `Button()`, `InputText()` | Build window hierarchy, generate draw commands | `FindOrCreateWindow()`, populate `window->DrawList`, update `g.CurrentWindow` |
| **Frame Finalization** | `ImGui::Render()` | Call `EndFrame()` if needed, flatten draw data | `FlattenIntoSingleLayer()`, build final `ImDrawData` from `DrawDataBuilder` |
| **Rendering** | Backend `ImGui_Impl*_RenderDrawData()` | No ImGui state changes | Iterate `ImDrawCmd` list, bind textures, set scissor rectangles, issue GPU draw calls |
Sources: [imgui.cpp:4400-4550](), [imgui.cpp:5000-5200](), [imgui.cpp:7300-7500]()

## Core Subsystem Architecture

Dear ImGui's functionality is organized into specialized subsystems that communicate through the shared `ImGuiContext`. Each subsystem has distinct responsibilities and well-defined interfaces.

| Subsystem | Primary Files | Key Data Structures | Core Functions | Purpose |
|-----------|---------------|-------------------|----------------|---------|
| **Context & IO** | imgui.cpp, imgui.h | `ImGuiContext`, `ImGuiIO`, `ImGuiPlatformIO` | `ImGui::NewFrame()`, `ImGui::GetIO()`, `ImGui::Render()` | Central state management, input event processing, frame lifecycle. For details, see [Context and IO System](#2.1). |
| **Window System** | imgui.cpp | `ImGuiWindow`, `ImGuiWindowTempData`, `ImGuiWindowSettings` | `ImGui::Begin()`, `ImGui::End()`, `ImGui::SetNextWindowPos()`, `ImGui::SetNextWindowSize()` | Window lifecycle, layout containers, focus management, scrolling. For details, see [Window and Layout System](#2.2). |
| **Widget System** | imgui.cpp | `ImGuiLastItemData`, `ImGuiInputTextState` | `ImGui::Button()`, `ImGui::Text()`, `ImGui::InputText()`, `ImGui::Checkbox()`, `ImGui::SliderFloat()` | Interactive UI controls, item interaction, behavior functions. For details, see [Widget System](#2.3). |
| **Drawing System** | imgui_draw.cpp | `ImDrawList`, `ImDrawData`, `ImDrawCmd`, `ImDrawVert` | `ImDrawList::AddLine()`, `ImDrawList::AddRect()`, `ImDrawList::AddText()`, `ImDrawList::PathLineTo()` | Geometry generation, vertex/index buffer building, draw command lists. For details, see [Drawing System](#2.4). |
| **Table System** | imgui_tables.cpp | `ImGuiTable`, `ImGuiTableColumn`, `ImGuiTableTempData`, `ImGuiTableSettings` | `ImGui::BeginTable()`, `ImGui::EndTable()`, `ImGui::TableNextRow()`, `ImGui::TableSetupColumn()` | Multi-column table layouts, sorting, resizing, column management. For details, see [Tables System](#2.5). |
| **Font System** | imgui_draw.cpp | `ImFontAtlas`, `ImFont`, `ImFontBaked`, `ImTextureData` (v1.92+) | `ImFontAtlas::AddFontFromFileTTF()`, `ImGui::PushFont()`, `ImFont::CalcTextSizeA()` | Dynamic font loading, text rasterization, atlas management, v1.92+ dynamic scaling. For details, see [Font System](#4). |
| **Navigation** | imgui.cpp | `ImGuiNavItemData`, nav state in `ImGuiContext` | `NavMoveRequestTryWrapping()`, keyboard/gamepad input routing | Keyboard/gamepad navigation between widgets, directional movement. For details, see [Input and Navigation](#2.6). |
| **ID Stack** | imgui.cpp | `ImGuiID` (32-bit hash), ID stack in `ImGuiContext` | `ImGui::PushID()`, `ImGui::PopID()`, `ImGui::GetID()` | Unique widget identification across frames via hash-based IDs. For details, see [Input and Navigation](#2.6). |
| **Text Input System** | imgui.cpp | `ImGuiInputTextState` | `ImGui::InputText()`, `ImGui::InputTextMultiline()` | Text editing state, IME support, and STB textedit integration. For details, see [Text Input System](#2.7). |

```mermaid
graph TD
    subgraph FrameDataFlow["Frame Data Flow"]
        InputEvents["ImGuiIO::AddMousePosEvent()<br/>ImGuiIO::AddKeyEvent()<br/>ImGuiIO::AddInputCharacter()"]
        NewFrameCall["ImGui::NewFrame()"]
        WindowCreation["ImGui::Begin() / ImGui::End()"]
        WidgetProcessing["ImGui::Button()<br/>ImGui::Text()<br/>ImGui::InputText()"]
        DrawGeneration["ImGuiWindow->DrawList->AddRect()<br/>ImDrawList::AddText()"]
        RenderFinalization["ImGui::Render()<br/>ImGui::GetDrawData()"]
    end
    
    subgraph StateManagement["State Management (imgui_internal.h)"]
        GImGuiContext["ImGuiContext* GImGui<br/>Global context pointer"]
        IDSystem["ImGui::PushID()<br/>ImGui::PopID()<br/>ImGui::GetID()"]
        ActiveHovered["g.ActiveId ImGuiID<br/>g.HoveredId ImGuiID"]
        WindowStorage["g.Windows ImVector<ImGuiWindow*>"]
        ItemStorage["g.LastItemData ImGuiLastItemData"]
    end
    
    subgraph ResourceSystems["Resource Systems"]
        FontAtlasSystem["ImFontAtlas<br/>AddFontFromFileTTF()<br/>ImFont<br/>ImFontBaked (v1.92+)"]
        StyleSystem["ImGuiStyle g.Style<br/>Colors, Sizes, Padding"]
        SettingsSystem["SaveIniSettingsToDisk()<br/>LoadIniSettingsFromDisk()<br/>ImGuiSettingsHandler"]
        TextureSystem["ImTextureData (v1.92+)<br/>ImTextureRef<br/>ImTextureID"]
    end
    
    InputEvents --> NewFrameCall
    NewFrameCall --> WindowCreation
    WindowCreation --> WidgetProcessing
    WidgetProcessing --> DrawGeneration
    DrawGeneration --> RenderFinalization
    
    GImGuiContext --> IDSystem
    GImGuiContext --> ActiveHovered
    GImGuiContext --> WindowStorage
    GImGuiContext --> ItemStorage
    
    GImGuiContext --> FontAtlasSystem
    GImGuiContext --> StyleSystem
    GImGuiContext --> SettingsSystem
    GImGuiContext --> TextureSystem
    
    WindowCreation --> GImGuiContext
    WidgetProcessing --> GImGuiContext
    DrawGeneration --> GImGuiContext
    
    style GImGuiContext fill:#f9f,stroke:#333,stroke-width:3px
```

**Core Subsystem Integration and Data Flow**
Sources: [imgui.cpp:45-102](), [imgui_internal.h:2100-2550]()

### Subsystem Communication Patterns

The subsystems interact primarily through shared access to `ImGuiContext` members:

- **Window System** → **Widget System**: `g.CurrentWindow` provides layout context via `window->DC` (draw channel state) and `window->WorkRect`. For details, see [Window and Layout System](#2.2).
- **Widget System** → **Drawing System**: Widgets call `window->DrawList->AddRect()`, `AddText()`, etc. to emit geometry. For details, see [Drawing System](#2.4).
- **ID System** → **Widget System**: `g.ActiveId` and `g.HoveredId` determine which widget receives input; widgets call `SetActiveID()` when clicked. For details, see [Input and Navigation](#2.6).
- **Font System** → **Drawing System**: `GetFont()` returns current font; `ImFont::RenderText()` emits text geometry to `ImDrawList`. For details, see [Font System](#4).
- **Style System** → **All Systems**: `g.Style` provides `Colors[]`, `FramePadding`, `ItemSpacing`, etc. for consistent visual appearance. For details, see [Configuration and Customization](#6).
- **Navigation System** → **Widget System**: `g.NavId` tracks keyboard/gamepad focus; widgets use `SetFocusID()` and respond to `g.NavActivateId`. For details, see [Input and Navigation](#2.6).

The interaction pattern typically follows:
1. Widget reads `g.CurrentWindow` for layout positioning
2. Widget computes bounding box via `ItemSize()` and `ItemAdd()`
3. Widget checks `IsItemHovered()` or `IsItemActive()` using `g.HoveredId`/`g.ActiveId`
4. Widget emits draw commands to `window->DrawList`
5. Widget stores state in `g.StateStorage` keyed by ID from `GetID()`
Sources: [imgui_internal.h:2100-2550](), [imgui.cpp:7300-7500](), [imgui.cpp:9800-10000]()

## State Management Patterns

Dear ImGui uses several key patterns for managing state across frames:

### ID Stack System
Every UI element is identified by a unique `ImGuiID` (a 32-bit hash value) computed from a string path. This allows the system to maintain state for widgets across frames even when their memory addresses change. The ID system is fundamental to Dear ImGui's stateless API design. For details, see [Input and Navigation](#2.6).

```mermaid
graph LR
    subgraph IDGeneration["ID Generation (imgui.cpp)"]
        StringPath["String Path<br/>'Window/Child/Button'"]
        HashFunction["ImHashStr()<br/>Hash computation"]
        ImGuiIDValue["typedef unsigned int ImGuiID<br/>32-bit hash value"]
    end
    
    subgraph IDStackAPI["ID Stack API (imgui.h)"]
        PushID["ImGui::PushID(const char*)<br/>ImGui::PushID(const void*)<br/>ImGui::PushID(int)"]
        PopID["ImGui::PopID()"]
        GetID["ImGui::GetID(const char*)<br/>Returns ImGuiID"]
        CurrentStack["g.IDStack ImVector<ImGuiID><br/>in ImGuiContext"]
    end
    
    subgraph StateStorage["State Storage (imgui_internal.h)"]
        ActiveID["g.ActiveId ImGuiID<br/>Currently active widget"]
        HoveredID["g.HoveredId ImGuiID<br/>Currently hovered widget"]
        FocusedWindow["g.NavWindow ImGuiWindow*<br/>Keyboard navigation"]
        StorageMap["ImGuiStorage<br/>Key-value storage<br/>ImVector<ImGuiStoragePair>"]
    end
    
    StringPath --> HashFunction
    HashFunction --> ImGuiIDValue
    
    PushID --> CurrentStack
    GetID --> CurrentStack
    CurrentStack --> ImGuiIDValue
    
    ImGuiIDValue --> ActiveID
    ImGuiIDValue --> HoveredID
    ImGuiIDValue --> StorageMap
    
    style ImGuiIDValue fill:#f9f,stroke:#333,stroke-width:3px
    style CurrentStack fill:#fcf,stroke:#333,stroke-width:2px
```

**ID System Architecture and API**
Sources: [imgui.h:160](), [imgui.cpp:8510-8600](), [imgui_internal.h:1040-1080]()

### Frame State vs Persistent State
The architecture carefully separates temporary frame state from persistent state that needs to survive across frames:

- **Frame State**: Current mouse position, temporary layouts, draw commands
- **Persistent State**: Window positions, column widths, widget values stored in `ImGuiStorage`
Sources: [imgui.cpp:4380-4440](), [imgui_internal.h:3550-3899]()

---

