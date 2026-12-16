<!-- source: DeepWiki mcp.deepwiki.com · repo UE4SS-RE/RE-UE4SS · page 6 Development and Debugging Tools · fetched 2026-11-16 -->

# Development and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE4SS/include/GUI/GLFW3_OpenGL3.hpp](UE4SS/include/GUI/GLFW3_OpenGL3.hpp)
- [UE4SS/include/GUI/GUI.hpp](UE4SS/include/GUI/GUI.hpp)
- [UE4SS/include/GUI/LuaDebugger.hpp](UE4SS/include/GUI/LuaDebugger.hpp)
- [UE4SS/include/GUI/Windows.hpp](UE4SS/include/GUI/Windows.hpp)
- [UE4SS/src/GUI/GLFW3_OpenGL3.cpp](UE4SS/src/GUI/GLFW3_OpenGL3.cpp)
- [UE4SS/src/GUI/GUI.cpp](UE4SS/src/GUI/GUI.cpp)
- [UE4SS/src/GUI/LuaDebugger.cpp](UE4SS/src/GUI/LuaDebugger.cpp)
- [UE4SS/src/GUI/Windows.cpp](UE4SS/src/GUI/Windows.cpp)

</details>



This section covers the GUI-based development and debugging tools provided by UE4SS for inspecting, modifying, and debugging Unreal Engine games at runtime. These tools provide real-time introspection of game state, Lua script debugging, Blueprint bytecode analysis, and data extraction capabilities built on top of Dear ImGui.

For information about the Lua API that mods use to interact with the game, see [Lua Global Functions Reference](#10.1). For information about the mod loading system itself, see [Modding Framework](#5).

Sources: [UE4SS/src/GUI/GUI.cpp:30-175](), [UE4SS/include/GUI/GUI.hpp:1-252]()

## Overview

UE4SS includes a comprehensive suite of development tools integrated into a unified ImGui-based user interface (`RC::GUI::DebuggingGUI`) [UE4SS/src/GUI/GUI.cpp:56-81](). These tools operate within the game process and provide direct access to engine internals through the Unreal object system and registered mod states.

The debugging tools ecosystem consists of major subsystem components managed through tab registrations and render loops:

| Component | Class / Namespace | Purpose |
|-----------|-------------------|---------|
| LiveView | `RC::GUI::LiveView` | Real-time object inspector with property editing and watches [UE4SS/include/GUI/LiveView.hpp:1-263]() |
| Lua Debugger | `RC::GUI::LuaDebugger` | Full-featured Lua script debugger with breakpoints, call stacks, and REPL [UE4SS/include/GUI/LuaDebugger.hpp:133-145]() |
| Kismet Debugger | External Mod / Hook | Blueprint bytecode debugger and script disassembly rendering |
| Console System | `RC::GUI::Console` | Command execution, search box, and debug output [UE4SS/include/GUI/Console.hpp:1-49]() |
| Dumpers | `RC::GUI::Dumpers` | SDK header generation and data extraction utilities [UE4SS/include/GUI/Dumpers.hpp:1-24]() |

Sources: [UE4SS/src/GUI/GUI.cpp:81-175](), [UE4SS/include/GUI/GUI.hpp:198-236](), [UE4SS/include/GUI/LuaDebugger.hpp:133-145]()

## Architecture Overview

The debugging tools integrate with the UE4SS core program through event queues, render loops, and thread synchronization. The core rendering loop is orchestrated by `RC::GUI::DebuggingGUI::on_update()`, which manages window states and tab bars [UE4SS/src/GUI/GUI.cpp:57-81]().

```mermaid
graph TB
    subgraph "Core System"
        UE4SSProgram["RC::UE4SSProgram"]
        EventLoop["Queue Event / Thread Sync"]
    end
    
    subgraph "GUI Framework Namespace RC::GUI"
        DebuggingGUI["RC::GUI::DebuggingGUI"]
        OSBackend["RC::GUI::OSBackendBase<br/>Backend_Windows"]
        GfxBackend["RC::GUI::GfxBackendBase<br/>Backend_DX11 / Backend_GLFW3_OpenGL3"]
    end
    
    subgraph "Debugging Tools Subsystem"
        LiveView["RC::GUI::LiveView"]
        LuaDebugger["RC::GUI::LuaDebugger"]
        Console["RC::GUI::Console"]
        Dumpers["RC::GUI::Dumpers"]
    end
    
    UE4SSProgram --> DebuggingGUI
    DebuggingGUI --> OSBackend
    DebuggingGUI --> GfxBackend
    DebuggingGUI --> LiveView
    DebuggingGUI --> LuaDebugger
    DebuggingGUI --> Console
    DebuggingGUI --> Dumpers
    EventLoop --> UE4SSProgram
```

**Debugging Tools Architecture and Code Entity Mapping**

The architecture separates window management and rendering backends from the concrete tool implementations. Each tool renders its UI within the main tab bar context established by `RC::GUI::DebuggingGUI::on_update()` [UE4SS/src/GUI/GUI.cpp:81-175]().

Sources: [UE4SS/src/GUI/GUI.cpp:56-175](), [UE4SS/include/GUI/GUI.hpp:63-133]()

## GUI Rendering Backend

UE4SS supports abstract rendering and windowing backends to accommodate various Direct3D and OpenGL contexts found across different Unreal Engine versions and platforms.

```mermaid
graph TB
    subgraph "Backend Abstraction"
        GfxBase["RC::GUI::GfxBackendBase"]
        OSBase["RC::GUI::OSBackendBase"]
    end
    
    subgraph "Concrete Implementations"
        WinBackend["RC::GUI::Backend_Windows<br/>Windows.cpp"]
        DX11Backend["RC::GUI::Backend_DX11<br/>DX11.hpp"]
        OpenGLBackend["RC::GUI::Backend_GLFW3_OpenGL3<br/>GLFW3_OpenGL3.cpp"]
    end
    
    OSBase --> WinBackend
    GfxBase --> DX11Backend
    GfxBase --> OpenGLBackend
    WinBackend --> DX11Backend
```

**Rendering Backend Hierarchy and Classes**

- **OS Backend**: `RC::GUI::Backend_Windows` manages the Win32 window creation, message loop processing, and window procedure message handling (`WndProc`) [UE4SS/src/GUI/Windows.cpp:28-84]().
- **Graphics Backends**: `RC::GUI::Backend_DX11` provides DirectX 11 integration, while `RC::GUI::Backend_GLFW3_OpenGL3` implements OpenGL 3.2 rendering via GLFW and Glad [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57]().
- **Render Modes**: Configured via `RenderMode` (`ExternalThread`, `EngineTick`, or `GameViewportClientTick`) in `UE4SS-settings.ini` [UE4SS/include/GUI/GUI.hpp:25-30]().

Sources: [UE4SS/include/GUI/GUI.hpp:19-50](), [UE4SS/src/GUI/Windows.cpp:28-84](), [UE4SS/src/GUI/GLFW3_OpenGL3.cpp:21-57]()

## Shared Infrastructure

The debugging tools rely on shared infrastructure for safe execution, error tracking, and object introspection. For example, `RC::GUI::LuaDebugger` registers global error callbacks via `RC::LuaMadeSimple::register_error_callback()` to capture script execution faults and retain stack frames [UE4SS/src/GUI/LuaDebugger.cpp:146-160](). Thread safety across UI rendering and background engine threads is enforced via dedicated mutexes and event queue dispatching.

Sources: [UE4SS/src/GUI/LuaDebugger.cpp:146-160](), [UE4SS/include/GUI/LuaDebugger.hpp:133-145]()

## Child Pages

- [LiveView Object Inspector](#6.1) — Document the LiveView system for real-time object inspection, including search, filters, property editing, and watches. For details, see [LiveView Object Inspector](#6.1).
- [Lua Debugger](#6.2) — Explain the Lua debugger features including breakpoints, call stack inspection, local variables, REPL, and error history. For details, see [Lua Debugger](#6.2).
- [Kismet/Blueprint Debugger](#6.3) — Document the Kismet bytecode debugger, GNatives_Internal hooking, breakpoint system, and script disassembly rendering. For details, see [Kismet/Blueprint Debugger](#6.3).
- [Console and Debug Output](#6.4) — Explain the console system, debug output mechanisms, and console command registration. For details, see [Console and Debug Output](#6.4).
- [Object and Data Dumpers](#6.5) — Document the various dumper tools: UHT dumper, C++ header dumper, actor dumper, JSON/object dumpers and their outputs. For details, see [Object and Data Dumpers](#6.5).
- [GUI System and ImGui Integration](#6.6) — Explain the GUI rendering system, ImGui integration, GLFW/OpenGL and Windows backends, fonts, tab registration for C++ mods, and render thread options. For details, see [GUI System and ImGui Integration](#6.6).
- [EventViewer Mod - Call Flow Inspector](#6.7) — Document the EventViewerMod C++ mod that captures and visualizes Unreal Engine call flow in real time, including its middleware/client architecture, filtering system, stack and frequency modes, and persistence. For details, see [EventViewer Mod - Call Flow Inspector](#6.7).

Sources: [UE4SS/src/GUI/GUI.cpp:82-175](), [UE4SS/include/GUI/Dumpers.hpp:1-24]()

---

