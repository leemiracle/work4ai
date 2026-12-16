<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- 3rdparty/CMakeLists.txt
- CMakeLists.txt
- README.md
- Utilities/git-version-gen.cmd
- buildfiles/msvc/rpcs3_default.props
- rpcs3.sln
- rpcs3/CMakeLists.txt
- rpcs3/Emu/CMakeLists.txt
- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/Loader/content_validation.cpp
- rpcs3/Loader/content_validation.h
- rpcs3/Loader/iso_cache.cpp
- rpcs3/Loader/iso_cache.h
- rpcs3/emucore.vcxproj
- rpcs3/emucore.vcxproj.filters
- rpcs3/git-version.cmake
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main_application.cpp
- rpcs3/rpcs3.cpp
- rpcs3/rpcs3.metainfo.xml
- rpcs3/rpcs3.vcxproj
- rpcs3/rpcs3.vcxproj.filters
- rpcs3/rpcs3qt/CMakeLists.txt
- rpcs3/rpcs3qt/content_integrity.cpp
- rpcs3/rpcs3qt/game_list_actions.h
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/util/logs.cpp
- rpcs3/util/logs.hpp

</details>



## Purpose and Scope

This document provides a high-level introduction to RPCS3, explaining its purpose as a PlayStation 3 emulator, the organization of its major architectural components, and the design philosophy guiding its implementation. This overview is intended for developers and contributors who want to understand the system's overall structure before diving into specific subsystems.

For detailed information about individual subsystems, see:
- Core emulation lifecycle: [System Initialization and Lifecycle](#2.1)
- CPU emulation details: [CPU Emulation](#2.2)
- GPU emulation details: [GPU Emulation](#2.3)
- System services: [System Services and LV2 Kernel](#2.4)
- User interface components: [User Interface and Application Layer](#3)
- Build and development: [Build System and Development](#4)

---

## What is RPCS3?

RPCS3 is an open-source PlayStation 3 emulator and debugger written in C++ for Windows, Linux, macOS, and BSD operating systems. The project aims to accurately emulate the PlayStation 3's complex Cell Broadband Engine architecture and RSX graphics processor, allowing PlayStation 3 games and software to run on modern PC hardware.

The emulator supports both graphical (Qt-based) and headless (command-line) operation modes, making it suitable for both end-user gameplay and automated testing scenarios.

**Sources:** [rpcs3/Emu/System.h:131-206](), [rpcs3/rpcs3qt/main_window.h:1-200](), [rpcs3/headless_application.cpp:1-50]()

---

## Architectural Overview

RPCS3 is organized into distinct layers, each with well-defined responsibilities. The architecture follows a modular design that separates platform-specific code from emulation logic, allowing the emulator to run on multiple operating systems while maintaining a single emulation core.

### Major System Layers

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        GUI["gui_application<br/>(rpcs3/rpcs3qt/gui_application.cpp)"]
        Headless["headless_application<br/>(rpcs3/headless_application.cpp)"]
        MainWin["main_window<br/>(rpcs3/rpcs3qt/main_window.cpp)"]
    end
    
    subgraph EmulationCore["Emulation Core (rpcs3_emu)"]
        EmuSingleton["Emulator Singleton<br/>(class Emulator in rpcs3/Emu/System.h)"]
        SystemCore["System.cpp<br/>Lifecycle Management"]
        
        subgraph CPULayer["CPU Subsystem"]
            PPU["ppu_thread<br/>(rpcs3/Emu/Cell/PPUThread.cpp)"]
            SPU["spu_thread<br/>(rpcs3/Emu/Cell/SPUThread.cpp)"]
            JIT["JIT Backends<br/>(LLVM / ASMJIT)"]
        end
        
        subgraph GPULayer["GPU Subsystem"]
            RSX["RSXThread<br/>(rpcs3/Emu/RSX/RSXThread.cpp)"]
            Renderers["GSRender Backends<br/>(Vulkan / OpenGL)"]
        end
        
        subgraph ServicesLayer["System Services"]
            LV2["LV2 Kernel<br/>(rpcs3/Emu/Cell/lv2/lv2.cpp)"]
            VFS["VFS Manager<br/>(rpcs3/Emu/VFS.cpp)"]
            Modules["cellModules<br/>(HLE/LLE)"]
        end
    end
    
    subgraph PlatformLayer["Platform Abstraction"]
        VM["vm.cpp<br/>(rpcs3/Emu/Memory/vm.cpp)"]
        Thread["Thread.cpp<br/>(Utilities/Thread.cpp)"]
        FileIO["File.cpp<br/>(Utilities/File.cpp)"]
    end
    
    GUI --> MainWin
    GUI --> EmuSingleton
    Headless --> EmuSingleton
    MainWin --> EmuSingleton
    
    EmuSingleton --> SystemCore
    SystemCore --> CPULayer
    SystemCore --> GPULayer
    SystemCore --> ServicesLayer
    
    CPULayer --> PlatformLayer
    GPULayer --> PlatformLayer
    ServicesLayer --> PlatformLayer
```

**Diagram 1: RPCS3 System Architecture Layers**

**Sources:** [rpcs3/Emu/System.h:131-206](), [rpcs3/rpcs3qt/gui_application.h:1-100](), [rpcs3/Emu/CMakeLists.txt:1-22](), [rpcs3/emucore.vcxproj:14-16]()

The architecture consists of four primary layers:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application Layer** | User interaction and application initialization | `gui_application`, `headless_application`, `main_window`, `game_list_frame` |
| **Emulation Core** | PlayStation 3 hardware emulation | `Emulator` singleton, `System.cpp`, CPU/GPU threads, LV2 kernel |
| **Platform Abstraction** | OS-independent interfaces | Virtual memory (`vm.h`), threading (`Thread.h`), file I/O (`File.h`) |
| **Build System** | Cross-platform compilation | `CMakeLists.txt`, `rpcs3.sln`, `emucore.vcxproj`, `rpcs3.vcxproj` |

**Sources:** [rpcs3/Emu/System.cpp:123-133](), [rpcs3/rpcs3qt/gui_application.cpp:79-92](), [rpcs3/Emu/CMakeLists.txt:64-95](), [rpcs3/rpcs3.vcxproj:14-16]()

---

## Application Layer

RPCS3 supports two application modes, both inheriting from a base application structure:

### GUI Mode (`gui_application`)

The primary user-facing mode built with Qt, providing a complete graphical interface for game management, configuration, and debugging.

**Key Components:**
- `gui_application` [rpcs3/rpcs3qt/gui_application.h:1-100]() - Main Qt application class.
- `main_window` [rpcs3/rpcs3qt/main_window.h:1-100]() - Primary application window.
- `game_list_frame` [rpcs3/rpcs3qt/game_list_frame.h:39-125]() - Game library management.
- `debugger_frame` [rpcs3/rpcs3qt/main_window.cpp:11]() - Debugging tools.

### Headless Mode (`headless_application`)

A minimal mode for automated testing and server environments, using only Qt Core without GUI components.

**Key Components:**
- `headless_application` [rpcs3/headless_application.h:1-50]() - Minimal application class.
- Uses `NullGSRender` for graphics.

### Application Initialization Flow

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as gui_application
    participant MainWin as main_window
    participant Emu as Emulator Singleton
    participant Callbacks as EmuCallbacks
    participant GameList as game_list_frame
    
    Main->>App: gui_application(argc, argv)
    Main->>App: Init()
    
    App->>App: InitializeEmulator()
    Note over Emu: Mount VFS, Load Config
    
    App->>MainWin: main_window(gui_settings, emu_settings, ...)
    App->>App: InitializeCallbacks()
    Note over App: Map Emu events to UI functions
    
    App->>Emu: SetCallbacks(callbacks)
    App->>App: InitializeConnects()
    Note over App: Setup Qt Signal/Slot logic
    
    App->>MainWin: Init()
    MainWin->>GameList: game_list_frame(gui_settings, emu_settings, ...)
    
    MainWin->>GameList: OnRefreshFinished()
    Note over GameList: Scan games asynchronously
    
    MainWin->>MainWin: show()
    Main->>App: exec()
```

**Diagram 2: Application Initialization Sequence**

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:94-208](), [rpcs3/rpcs3qt/main_window.cpp:174-216](), [rpcs3/rpcs3qt/game_list_frame.cpp:39-125]()

---

## Emulation Core

The emulation core is centered around the `Emulator` singleton instance (referred to as `Emu` throughout the codebase), which manages the entire emulation lifecycle.

### The Emulator Singleton

The `Emulator` class [rpcs3/Emu/System.h:131-206]() serves as the central coordination point for all emulation activities.

**Key Responsibilities:**
- System state management (stopped, loading, running, paused, etc.) [rpcs3/Emu/System.h:30-40]().
- Game loading and execution (e.g., `ppu_load_exec`) [rpcs3/Emu/System.cpp:79]().
- Component lifecycle management (CPU, GPU, system services).
- Configuration management through `games_config` [rpcs3/Emu/System.h:143]().
- Callback interface to the application layer via `EmuCallbacks` [rpcs3/Emu/System.h:69-119]().

```mermaid
graph LR
    subgraph EmulatorSingleton["Emulator Singleton (Emu)"]
        State["m_state<br/>(system_state)"]
        Callbacks["m_cb<br/>(EmuCallbacks)"]
        Path["m_path<br/>Boot Path"]
        TitleID["m_title_id<br/>Game ID"]
    end
    
    subgraph StateValues["system_state Enum"]
        Stopped["stopped (32)"]
        Loading["loading (33)"]
        Running["running (35)"]
        Paused["paused (36)"]
        Ready["ready (38)"]
    end
    
    subgraph Methods["Key Methods"]
        IsAvailable["IsAvailable()"]
        CallFromMainThread["CallFromMainThread()"]
    end
    
    State --> StateValues
    EmulatorSingleton --> Methods
```

**Diagram 3: Emulator Singleton Structure**

**Sources:** [rpcs3/Emu/System.h:30-40](), [rpcs3/Emu/System.h:131-206](), [rpcs3/Emu/System.cpp:123-138]()

### System Lifecycle States

The emulator transitions through well-defined states during its lifecycle:

| State | Description | Transitions To |
|-------|-------------|----------------|
| `stopped` | No emulation active, idle state | `loading` |
| `loading` | Parsing executable, initializing systems | `ready` or `stopped` (on error) |
| `ready` | Emulation prepared but not started | `starting` |
| `running` | Emulation actively executing | `paused`, `stopping` |
| `paused` | Execution suspended | `running` (via `Resume`) |

**Sources:** [rpcs3/Emu/System.h:30-40](), [rpcs3/Emu/System.cpp:123-133]()

---

## Key Subsystems

### CPU Emulation

RPCS3 emulates the Cell Broadband Engine's dual processor architecture:

- **PPU (PowerPC Processor Unit)** [rpcs3/Emu/Cell/PPUThread.h]() - Main application processor.
- **SPU (Synergistic Processor Unit)** [rpcs3/Emu/Cell/SPUThread.h]() - SIMD coprocessors.
  - Supports LLVM and ASMJIT recompilers [rpcs3/Emu/Cell/SPURecompiler.h]().

**Sources:** [rpcs3/Emu/System.cpp:16-20](), [rpcs3/Emu/CMakeLists.txt:181-198]()

### GPU Emulation

The RSX (Reality Synthesizer) graphics processor is emulated through a backend abstraction:

- **RSX Thread** [rpcs3/Emu/RSX/RSXThread.h]() - Command processing and state management.
- **GSRender** - Abstract rendering interface [rpcs3/Emu/RSX/GSRender.h]().
  - Vulkan backend (`VKGSRender`) [rpcs3/rpcs3qt/gui_application.cpp:61]().
  - OpenGL backend (`GLGSRender`) [rpcs3/rpcs3qt/gui_application.cpp:58]().

**Sources:** [rpcs3/Emu/System.cpp:21](), [rpcs3/Emu/RSX/GSRender.h:1-50](), [rpcs3/rpcs3qt/gui_application.cpp:57-62]()

### System Services

RPCS3 implements the PlayStation 3's LV2 kernel and system services:

- **LV2 System Calls** - PlayStation 3 OS interface [rpcs3/Emu/Cell/lv2/lv2.cpp]().
- **Virtual File System (VFS)** - Path translation for PS3 filesystem [rpcs3/Emu/VFS.h]().
- **PPU Modules** - High-level emulation (HLE) of system libraries [rpcs3/Emu/Cell/Modules/cellGame.h]().

**Sources:** [rpcs3/Emu/System.cpp:22-28](), [rpcs3/Emu/VFS.h:1-50]()

---

## Callback Architecture

RPCS3 uses a callback interface (`EmuCallbacks`) to decouple the emulation core from the application layer.

The `EmuCallbacks` structure [rpcs3/Emu/System.h:69-119]() contains function pointers for:

| Callback Category | Examples | Purpose |
|-------------------|----------|---------|
| **State Notifications** | `on_run`, `on_pause`, `on_stop` | Notify UI of emulation state changes |
| **UI Factories** | `get_gs_frame`, `get_msg_dialog` | Create platform-specific UI elements |
| **Input Initialization** | `init_pad_handler`, `init_kb_handler` | Initialize peripherals |
| **Thread Coordination** | `call_from_main_thread` | Execute functions on main thread |

**Sources:** [rpcs3/Emu/System.h:69-119](), [rpcs3/rpcs3qt/gui_application.cpp:178-182]()

---

## Configuration and Settings

RPCS3 uses a multi-layered configuration system:

### Configuration Hierarchy

1. **Global Configuration** - Default settings managed via `emu_settings`.
2. **Per-Game Configuration** - Game-specific overrides stored in the config database.
3. **GUI Settings** - UI preferences managed via `gui_settings` [rpcs3/rpcs3qt/gui_settings.h:1-50]().

**Sources:** [rpcs3/Emu/System.h:143-150](), [rpcs3/rpcs3qt/gui_application.cpp:154-156]()

---

## Game Library Management

The game list system scans and displays available PlayStation 3 software:

```mermaid
graph TB
    Start["game_list_frame::Refresh()"]
    ParsingPhase["m_parsing_watcher (QFutureWatcher)"]
    
    subgraph DataStorage["Data Structures"]
        PathEntries["m_path_entries<br/>(File Paths)"]
        GameData["m_game_data<br/>(game_info objects)"]
    end
    
    subgraph DisplayPhase["Qt Display"]
        ListView["game_list_table"]
        GridView["game_list_grid"]
    end
    
    Start --> ParsingPhase
    ParsingPhase --> PathEntries
    PathEntries --> GameData
    GameData --> DisplayPhase
```

**Diagram 4: Game Library Loading Process**

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:129-184](), [rpcs3/rpcs3qt/game_list_frame.h:39-125]()

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `game_list_frame` | [rpcs3/rpcs3qt/game_list_frame.h:39-125]() | Main game list container and controller. |
| `game_list_table` | [rpcs3/rpcs3qt/game_list_table.h]() | List view implementation using `QTableWidget`. |
| `game_list_grid` | [rpcs3/rpcs3qt/game_list_grid.h]() | Grid view implementation. |

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:39-100](), [rpcs3/rpcs3qt/game_list_frame.h:39-125]()

---

## Design Philosophy

RPCS3's architecture reflects several key design principles:

### 1. Separation of Concerns
The emulation core (`rpcs3_emu`) is independent of the presentation layer (`rpcs3qt`). All interaction occurs through the `EmuCallbacks` interface.

### 2. Thread Safety
The emulator uses `CallFromMainThread` [rpcs3/Emu/System.cpp:188-203]() to ensure UI-related operations are dispatched correctly to the main thread, avoiding race conditions with emulation threads.

### 3. Modularity
Major subsystems (CPU, GPU, VFS) are loosely coupled. Rendering backends are interchangeable, and system services are implemented as HLE modules.

**Sources:** [rpcs3/Emu/System.h:69-119](), [rpcs3/Emu/System.cpp:188-203](), [rpcs3/Emu/CMakeLists.txt:1-40]()

---

