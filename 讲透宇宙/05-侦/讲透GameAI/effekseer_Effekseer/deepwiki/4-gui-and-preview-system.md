<!-- source: DeepWiki mcp.deepwiki.com · repo effekseer/Effekseer · page 4 GUI and Preview System · fetched 2026-11-12 -->

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dev/Cpp/Viewer/EffekseerTool/EffekseerTool.Base.h
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.cpp
- Dev/Cpp/Viewer/GUI/NodeFrameTimeline.h
- Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp
- Dev/Cpp/Viewer/GUI/efk.GUIManager.h
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.cpp
- Dev/Cpp/Viewer/Graphics/Platform/DX11/efk.GraphicsDX11.h
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.cpp
- Dev/Cpp/Viewer/Graphics/Platform/GL/efk.GraphicsGL.h
- Dev/Cpp/Viewer/Graphics/efk.Graphics.h
- Dev/Cpp/Viewer/dll_cs.cxx
- Dev/Editor/Effekseer/GUI/Dock/EffectViwer.cs
- Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs
- Dev/Editor/Effekseer/GUI/Dock/Recorder.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Icons.cs
- Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs
- Dev/Editor/EffekseerCoreGUI/Images.cs
- Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs
- Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs
- Dev/viewer.i

</details>



The GUI Framework provides an ImGui-based graphical user interface system that bridges C++ native functionality with C# editor applications through SWIG-generated bindings. This framework serves as the foundation for all user interface components in both the Effekseer editor and viewer applications, handling window management, input processing, rendering, and cross-platform compatibility.

For information about the core runtime engine, see [Runtime Engine](#2). For details about editor applications that use this framework, see [Editor Applications](#3).

## Architecture Overview

The GUI Framework follows a layered architecture where ImGui provides the core rendering capabilities, wrapped by a C++ management layer, and exposed to C# applications through SWIG-generated bindings.

```mermaid
graph TB
    subgraph "C# Editor Layer"
        CSEditor["C# Editor Applications"]
        CSGUIManager["GUIManager.cs"]
        CSComponents["GUI Components<br/>(NodeTreeView, Viewer, etc.)"]
    end
    
    subgraph "SWIG Binding Layer"
        SWIGWrapper["EffekseerNativePINVOKE.cs"]
        SWIGBridge["dll_cs.cxx"]
        SWIGCallbacks["Director Callbacks"]
    end
    
    subgraph "C++ Native Layer"
        NativeGUIManager["efk::GUIManager"]
        ImGuiWrapper["ImGui Integration"]
        WindowSystem["efk::Window"]
        GraphicsAbstraction["Graphics Device Abstraction"]
    end
    
    subgraph "Platform Layer"
        ImGui["ImGui Core"]
        GLFW["GLFW Window System"]
        GraphicsAPIs["OpenGL / DirectX"]
    end
    
    CSEditor --> CSGUIManager
    CSEditor --> CSComponents
    CSGUIManager --> SWIGWrapper
    CSComponents --> SWIGWrapper
    SWIGWrapper --> SWIGBridge
    SWIGBridge --> SWIGCallbacks
    SWIGBridge --> NativeGUIManager
    NativeGUIManager --> ImGuiWrapper
    NativeGUIManager --> WindowSystem
    ImGuiWrapper --> ImGui
    WindowSystem --> GLFW
    GraphicsAbstraction --> GraphicsAPIs
    
    style CSEditor fill:#e1f5fe
    style NativeGUIManager fill:#f3e5f5
    style SWIGBridge fill:#e8f5e8
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.h:1-500](), [Dev/Cpp/Viewer/dll_cs.cxx:1-100](), [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:1-50]()

## Core Components

### Native GUI Manager

The `efk::GUIManager` class serves as the central orchestrator for all GUI operations, managing ImGui initialization, window lifecycle, and graphics device integration.

```mermaid
graph LR
    subgraph "efk::GUIManager Core Functions"
        Init["Initialize()"]
        InitGUI["InitializeGUI()"]
        ResetGUI["ResetGUI()"]
        RenderGUI["RenderGUI()"]
        DoEvents["DoEvents()"]
        Terminate["Terminate()"]
    end
    
    subgraph "Window Management"
        Window["efk::Window"]
        WindowCallbacks["Window Callbacks<br/>(Resized, Focused, Droped)"]
        DPIHandling["DPI Scaling"]
    end
    
    subgraph "ImGui Integration"
        ImGuiContext["ImGui Context"]
        ImGuiPlatforms["Platform Implementations<br/>(OpenGL, DirectX)"]
        ImGuiStyle["Style Management"]
    end
    
    Init --> Window
    InitGUI --> ImGuiContext
    ResetGUI --> ImGuiPlatforms
    RenderGUI --> ImGuiPlatforms
    DoEvents --> WindowCallbacks
    Window --> DPIHandling
    ImGuiContext --> ImGuiStyle
    
    style Init fill:#ffeb3b
    style ImGuiContext fill:#4caf50
    style Window fill:#2196f3
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:298-378](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:380-428](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:479-504]()

### SWIG Binding System

The SWIG binding system generates comprehensive C++/C# interoperability code, including automatic memory management, exception handling, and callback mechanisms.

```mermaid
graph TB
    subgraph "C# Managed Side"
        CSClass["GUIManager.cs"]
        PInvoke["EffekseerNativePINVOKE.cs"]
        Callbacks["GUIManagerCallback.cs"]
    end
    
    subgraph "SWIG Generated Bridge"
        NativeMethods["Native Method Wrappers"]
        ExceptionHandling["SWIG Exception System"]
        StringMarshaling["String Helper Callbacks"]
        DirectorSystem["SWIG Director Pattern"]
    end
    
    subgraph "C++ Native Side"
        NativeImpl["efk::GUIManager Implementation"]
        CallbackInterface["GUIManagerCallback Interface"]
        NativeTypes["Native Data Types"]
    end
    
    CSClass --> PInvoke
    PInvoke --> NativeMethods
    Callbacks --> DirectorSystem
    NativeMethods --> ExceptionHandling
    NativeMethods --> StringMarshaling
    ExceptionHandling --> NativeImpl
    DirectorSystem --> CallbackInterface
    StringMarshaling --> NativeTypes
    
    style PInvoke fill:#ff9800
    style DirectorSystem fill:#9c27b0
    style ExceptionHandling fill:#f44336
```

Sources: [Dev/Cpp/Viewer/dll_cs.cxx:174-314](), [Dev/Editor/EffekseerCoreGUI/swig/EffekseerNativePINVOKE.cs:17-127](), [Dev/Cpp/Viewer/dll_cs.cxx:644-720]()

## Graphics Device Integration

The GUI Framework abstracts graphics device operations to support multiple rendering APIs while maintaining consistent ImGui functionality.

| Graphics API | Platform Support | Implementation Files |
|--------------|------------------|---------------------|
| OpenGL | Cross-platform | `imgui_impl_opengl3.cpp` |
| DirectX 11 | Windows | `imgui_impl_dx11.cpp` |
| DirectX 9/12 | Windows | Renderer-specific implementations |
| Metal | macOS | Via LLGI abstraction |
| Vulkan | Cross-platform | Via LLGI abstraction |

The initialization logic selects the appropriate ImGui backend based on the device type:

```mermaid
graph TD
    DeviceInit["InitializeGUI(DeviceType)"]
    CheckType{"Device Type?"}
    OpenGLPath["OpenGL Path"]
    DirectXPath["DirectX 11 Path"]
    
    OpenGLInit["ImGui_ImplGlfw_InitForOpenGL()"]
    OpenGLImplInit["ImGui_ImplOpenGL3_Init()"]
    
    DirectXInit["ImGui_ImplGlfw_InitForVulkan()"]
    DirectXImplInit["ImGui_ImplDX11_Init()"]
    
    CommonSetup["Common ImGui Setup<br/>(StyleColorsDark, ConfigFlags)"]
    
    DeviceInit --> CheckType
    CheckType -->|"DeviceType::OpenGL"| OpenGLPath
    CheckType -->|"DeviceType::DirectX11"| DirectXPath
    
    OpenGLPath --> OpenGLInit
    OpenGLInit --> OpenGLImplInit
    DirectXPath --> DirectXInit
    DirectXInit --> DirectXImplInit
    
    OpenGLImplInit --> CommonSetup
    DirectXImplInit --> CommonSetup
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:387-428](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:592-658]()

## Event System and Callbacks

The framework implements a comprehensive callback system for handling window events, user interactions, and application lifecycle management.

### Callback Interface Definition

The `GUIManagerCallback` interface defines virtual methods for various events:

```mermaid
graph LR
    subgraph "GUIManagerCallback Interface"
        Resized["Resized(x, y)"]
        Focused["Focused()"]
        Droped["Droped()"]
        Closing["Closing() → bool"]
        Iconify["Iconify(flag)"]
        DpiChanged["DpiChanged(scale)"]
        ClickLink["ClickLink(path) → bool"]
    end
    
    subgraph "SWIG Director Implementation"
        SwigDirector["SwigDirector_GUIManagerCallback"]
        CallbackPointers["Function Pointers<br/>(swig_callbackResized, etc.)"]
        VirtualDispatch["Virtual Method Dispatch"]
    end
    
    subgraph "C# Implementation"
        CSCallback["C# Callback Class"]
        EventHandlers["Event Handler Methods"]
        AppLogic["Application Logic"]
    end
    
    Resized --> SwigDirector
    Focused --> SwigDirector
    Droped --> SwigDirector
    Closing --> SwigDirector
    SwigDirector --> CallbackPointers
    CallbackPointers --> VirtualDispatch
    VirtualDispatch --> CSCallback
    CSCallback --> EventHandlers
    EventHandlers --> AppLogic
```

Sources: [Dev/Cpp/Viewer/dll_cs.cxx:644-720](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:315-366]()

## Widget System and Controls

The framework provides extensive widget functionality through ImGui wrappers that handle UTF-16 string conversion and cross-platform compatibility.

### Core Widget Categories

| Widget Category | Key Functions | Usage Examples |
|-----------------|---------------|-----------------|
| Layout | `Begin()`, `End()`, `BeginChild()`, `Columns()` | Window management, panels |
| Input | `InputText()`, `DragFloat()`, `Checkbox()` | Parameter editing |
| Display | `Text()`, `Image()`, `Button()` | Information display |
| Navigation | `TreeNode()`, `Selectable()`, `TabBar()` | Node trees, selection |
| Styling | `PushStyleColor()`, `PushStyleVar()` | Theme customization |

### String Handling and Localization

The framework implements comprehensive UTF-16 string handling for international character support:

```mermaid
graph LR
    subgraph "C# String Input"
        CSString["C# string (UTF-16)"]
        CSToUTF16["C# → char16_t*"]
    end
    
    subgraph "Native String Processing"
        UTF16Input["char16_t* input"]
        UTF8Convert["utf8str<SIZE> conversion"]
        ImGuiCall["ImGui API call"]
    end
    
    subgraph "String Utilities"
        StringHelper["StringHelper::ConvertUtf16ToUtf8()"]
        EscapeHandling["Percent Escape Processing"]
        BufferManagement["Static Buffer Management"]
    end
    
    CSString --> CSToUTF16
    CSToUTF16 --> UTF16Input
    UTF16Input --> UTF8Convert
    UTF8Convert --> StringHelper
    StringHelper --> EscapeHandling
    EscapeHandling --> BufferManagement
    BufferManagement --> ImGuiCall
```

Sources: [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:148-168](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1067-1125](), [Dev/Cpp/Viewer/GUI/efk.GUIManager.cpp:1127-1144]()

## Usage Patterns

### Typical C# Application Flow

C# applications using the GUI framework follow a consistent pattern of initialization, event loop, and cleanup:

```mermaid
graph TD
    AppStart["Application Start"]
    InitGUI["Initialize GUIManager"]
    CreateGraphics["Create Graphics Device"]
    SetupCallbacks["Setup Event Callbacks"]
    
    MainLoop{"Main Event Loop"}
    DoEvents["DoEvents()"]
    ResetGUI["ResetGUI()"]
    RenderApp["Render Application UI"]
    RenderGUI["RenderGUI()"]
    Present["Present()"]
    
    Cleanup["Cleanup"]
    Terminate["Terminate()"]
    AppEnd["Application End"]
    
    AppStart --> InitGUI
    InitGUI --> CreateGraphics
    CreateGraphics --> SetupCallbacks
    SetupCallbacks --> MainLoop
    
    MainLoop --> DoEvents
    DoEvents --> ResetGUI
    ResetGUI --> RenderApp
    RenderApp --> RenderGUI
    RenderGUI --> Present
    Present --> MainLoop
    
    MainLoop -->|"Exit Requested"| Cleanup
    Cleanup --> Terminate
    Terminate --> AppEnd
    
    style MainLoop fill:#2196f3
    style RenderApp fill:#4caf50
```

Sources: [Dev/Editor/EffekseerCoreGUI/swig/GUIManager.cs:50-153](), [Dev/Editor/EffekseerCoreGUI/GUI/Viewer.cs:252-292]()

### Custom Component Development

The framework supports custom GUI components through inheritance and composition patterns, as demonstrated by the `NodeTreeView` implementation:

Sources: [Dev/Editor/Effekseer/GUI/Dock/NodeTreeView.cs:9-287](), [Dev/Editor/EffekseerCoreGUI/GUI/Icons.cs:8-73](), [Dev/Editor/EffekseerCoreGUI/Images.cs:19-48]()

---

