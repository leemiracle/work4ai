<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/psxemulator.cc](src/core/psxemulator.cc)
- [src/core/psxemulator.h](src/core/psxemulator.h)
- [src/core/system.h](src/core/system.h)
- [src/gui/gui.cc](src/gui/gui.cc)
- [src/gui/gui.h](src/gui/gui.h)
- [src/main/main.cc](src/main/main.cc)
- [vsprojects/core/core.vcxproj](vsprojects/core/core.vcxproj)
- [vsprojects/core/core.vcxproj.filters](vsprojects/core/core.vcxproj.filters)
- [vsprojects/gui/gui.vcxproj](vsprojects/gui/gui.vcxproj)
- [vsprojects/gui/gui.vcxproj.filters](vsprojects/gui/gui.vcxproj.filters)

</details>



## Purpose and Scope

The User Interface system in PCSX-Redux provides a comprehensive graphical interface for the PlayStation 1 emulator, built on **ImGui**, **SDL3**, and **OpenGL**. This system encompasses the main application window, debugging tools, configuration dialogs, and visualization components for emulation analysis. The GUI serves both casual users running games and developers debugging PlayStation software.

For information about the core emulation systems that the UI controls, see [Core Emulation Systems](#2). For details about the debugging and development tools accessible through the UI, see [Debugging Tools](#4).

## GUI Architecture Overview

The PCSX-Redux user interface is built around a central `PCSX::GUI` class that manages ImGui rendering, the OpenGL context, SDL3 window and event management, and coordinates all UI widgets. The system uses an event-driven architecture with a centralized `EventBus` for communication between UI components and the emulation core.

```mermaid
graph TD
    System["SystemImpl (src/main/main.cc)"] --> GUI["PCSX::GUI (src/gui/gui.h)"]
    GUI --> ImGui["ImGui Context"]
    GUI --> OpenGL["OpenGL Context & gl3w"] 
    GUI --> SDLWindow["SDL3 Window (SDL_Window)"]
    GUI --> EventBus["EventBus (src/support/eventbus.h)"]
    
    GUI --> MainWidgets["Main UI Widgets"]
    GUI --> DebugWidgets["Debug Widgets"]
    GUI --> ViewerWidgets["Viewer Widgets"]
    
    MainWidgets --> FileDialogs["FileDialog (m_openIsoFileDialog)"]
    MainWidgets --> SettingsUI["Settings (pcsx.json)"]
    MainWidgets --> MenuBar["Menu Bar"]
    
    DebugWidgets --> Assembly["Assembly (m_assembly)"]
    DebugWidgets --> MemoryObserver["MemoryObserver (m_memoryObserver)"]
    DebugWidgets --> Breakpoints["Breakpoints (m_breakpoints)"]
    
    ViewerWidgets --> VRAMViewer["VRAMViewer (m_mainVRAMviewer)"]
    ViewerWidgets --> MemoryEditors["MemoryEditorWrapper"]
    ViewerWidgets --> RegistersView["Registers (m_registers)"]
    
    EventBus --> EmulationCore["Emulator (src/core/psxemulator.h)"]
```

**Main GUI System Architecture**

Sources: [src/gui/gui.h:85-166](), [src/gui/gui.cc:166-179](), [src/main/main.cc:57-118](), [src/core/system.h:62-131]()

## Main GUI Components

The `GUI` class serves as the central coordinator for all user interface functionality. It inherits from the `UI` base class and manages the complete lifecycle of the graphical interface, from SDL3 window creation to ImGui frame management, settings persistence via `pcsx.json`, theme/font management, notifications, and splash screen display.

For details on initialization, SDL3 window/event management, OpenGL context setup, ImGui/ImPlot integration, and settings persistence, see [Main GUI Components](#3.1).

Sources: [src/gui/gui.h:101-149](), [src/gui/gui.cc:166-182]()

## VRAM Viewer and Shader Editor

The VRAM (Video RAM) viewer system provides sophisticated visualization and editing capabilities for PlayStation graphics memory, supporting 4-bit, 8-bit, 16-bit, and 24-bit visualization modes. The system also includes a shader editor utilizing the **Zep** text editor for live GLSL shader editing, CRT-Lottes shaders, and a Lua editor widget for scripting.

For a deep dive into VRAM visualization, live shader editing, and the Lua editor widget, see [VRAM Viewer and Shader Editor](#3.2).

Sources: [src/gui/widgets/vram-viewer.h:36-137](), [src/gui/widgets/shader-editor.cc:95-182]()

## Memory Card Manager

The Memory Card Manager is a specialized widget for handling PlayStation save data. It provides a graphical interface for managing block information, file import/export operations, erase/copy/move commands, an undo buffer, and support for VGS and Dexdrive file formats.

For details on block operations, file formats, and buffer management, see [Memory Card Manager](#3.3).

Sources: [src/gui/gui.h:59-59](), [src/gui/gui.cc:169-169]()

## Widget Catalog

Beyond the primary visualization tools, PCSX-Redux embeds a comprehensive suite of debugging and inspection widgets located in `src/gui/widgets`. These include hardware registers, CPU registers, heap viewers, patches and patch managers, network utilities, CD-ROM viewers, the Lua inspector, the memory sanitizer (`msan`) viewer, and zoomable images.

To survey the full catalog of auxiliary ImGui widgets, see [Widget Catalog](#3.4).

Sources: [src/gui/gui.h:40-78](), [vsprojects/gui/gui.vcxproj.filters:31-148]()

## Event Handling and Input Management

The GUI system uses a centralized `EventBus` for communication between components. It handles both ImGui events and SDL3 window events, translating them into emulation-specific actions.

### Key Event Types

| Event Category | Purpose | Code Identifier |
|----------------|---------|-----------------|
| **ExecutionFlow** | Emulation state changes | `Events::ExecutionFlow::Pause`, `Events::ExecutionFlow::Run` [src/core/system.h:78-88]() |
| **GUI Specific** | Navigation and focus | `Events::GUI::JumpToMemory`, `Events::GUI::VRAMFocus` [src/core/system.h:89-124]() |
| **GPU Sync** | Rendering synchronization | `Events::GPU::VSync` [src/core/system.h:75-77]() |
| **Input** | Hardware input capture | `Events::Keyboard` [src/core/system.h:125-131]() |

Sources: [src/core/system.h:62-131](), [src/gui/gui.cc:925-928]()

## Integration with Emulation Core

The GUI system is tightly integrated with the emulation core via the `PCSX::Emulator` and `PCSX::System` classes, providing real-time introspection and control over the PlayStation subsystem.

```mermaid
graph LR
    GUISystem["PCSX::GUI (src/gui/gui.h)"] --> EmulatorAccess["PCSX::Emulator (src/core/psxemulator.h)"]
    EmulatorAccess --> CPU["R3000Acpu (m_cpu)"]
    EmulatorAccess --> GPU["GPU (m_gpu)"]
    EmulatorAccess --> Memory["Memory (m_mem)"]
    
    GUISystem --> SystemAccess["SystemImpl (src/main/main.cc)"]
    SystemAccess --> EventBus["EventBus (src/support/eventbus.h)"]
    SystemAccess --> Logging["System::log()"]
```

**GUI Integration with Emulation Core**

The `GUI::update()` method is invoked periodically by the system loop via `System::update()` to refresh the graphical interface and synchronize states [src/main/main.cc:115-118]().

Sources: [src/core/psxemulator.h:104-106](), [src/core/psxemulator.cc:83-112](), [src/main/main.cc:115-118]()

---

