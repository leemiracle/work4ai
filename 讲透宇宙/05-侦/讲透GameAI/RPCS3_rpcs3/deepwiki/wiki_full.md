# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- 3rdparty/CMakeLists.txt
- CMakeLists.txt
- buildfiles/msvc/rpcs3_default.props
- rpcs3.sln
- rpcs3/CMakeLists.txt
- rpcs3/Emu/CMakeLists.txt
- rpcs3/Emu/Cell/lv2/sys_config.cpp
- rpcs3/Emu/Cell/lv2/sys_config.h
- rpcs3/Emu/IdManager.cpp
- rpcs3/Emu/IdManager.h
- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/emucore.vcxproj
- rpcs3/emucore.vcxproj.filters
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main_application.cpp
- rpcs3/rpcs3.vcxproj
- rpcs3/rpcs3.vcxproj.filters
- rpcs3/rpcs3qt/CMakeLists.txt
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/util/auto_typemap.hpp
- rpcs3/util/fixed_typemap.hpp

</details>



This document provides a technical overview of RPCS3's core emulation architecture, focusing on the separation and interaction between CPU emulation, GPU emulation, and operating system services. It covers the layered design that enables accurate PlayStation 3 hardware simulation while maintaining clear boundaries between subsystems.

For information about specific emulation subsystems, see:
- [System Initialization and Lifecycle](#2.1) — Document how RPCS3 initializes, boots games, manages emulation state, and handles shutdown.
- [CPU Emulation](#2.2) — Overview of Cell Broadband Engine CPU emulation, covering PPU and SPU architectures.
- [GPU Emulation](#2.3) — Overview of Reality Synthesizer (RSX) GPU emulation architecture and rendering pipeline.
- [System Services and LV2 Kernel](#2.4) — Overview of PlayStation 3 operating system emulation through the LV2 kernel layer.
- [Memory and Thread Synchronization](#2.5) — Detail threading infrastructure and virtual memory management.

---

## Architectural Layers

RPCS3 is structured in distinct layers to separate concerns and maintain modularity. The architecture consists of three primary layers with well-defined responsibilities.

**Architecture Layer Diagram**

```mermaid
graph TB
    subgraph "Application Layer"
        GUI["gui_application<br/>Qt Application"]
        MAINWIN["main_window<br/>Primary Window"]
        GAMELIST["game_list_frame<br/>Game Browser"]
    end
    
    subgraph "Emulation Core"
        SYSTEM["Emulator class<br/>Core Controller"]
        
        subgraph "CPU Subsystem"
            PPU["PPUThread<br/>PowerPC Threads"]
            SPU["SPUThread<br/>SPU Threads"]
            PPUJIT["PPU JIT<br/>LLVM Recompiler"]
            SPUJIT["SPU JIT<br/>LLVM/ASMJIT"]
        end
        
        subgraph "GPU Subsystem"
            RSX["RSXThread<br/>Graphics Thread"]
            VKRENDER["VKGSRender<br/>Vulkan Backend"]
            GLRENDER["GLGSRender<br/>OpenGL Backend"]
        end
        
        subgraph "OS Subsystem"
            LV2["LV2 Objects<br/>Kernel Primitives"]
            SYSCALL["System Calls<br/>HLE Functions"]
            VFS["VFS class<br/>Virtual Filesystem"]
        end
    end
    
    subgraph "Infrastructure"
        VM["vm namespace<br/>Memory Manager"]
        IDM["IdManager class<br/>Object Manager"]
        FXO["g_fixed_typemap<br/>Fixed Objects"]
        THREADS["thread_base<br/>Thread Base"]
    end
    
    GUI --> SYSTEM
    SYSTEM --> PPU
    SYSTEM --> SPU
    SYSTEM --> RSX
    
    PPU --> PPUJIT
    SPU --> SPUJIT
    
    RSX --> VKRENDER
    RSX --> GLRENDER
    
    PPU -.syscalls.-> SYSCALL
    SPU -.syscalls.-> SYSCALL
    SYSCALL --> LV2
    
    LV2 --> IDM
    LV2 --> VFS
    
    PPU --> THREADS
    SPU --> THREADS
    RSX --> THREADS
    
    THREADS --> VM
    LV2 --> VM
    RSX --> VM
    
    style SYSTEM fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [rpcs3/Emu/System.h:131-206](), [rpcs3/rpcs3qt/gui_application.cpp:79-82](), [rpcs3/Emu/System.cpp:71](), [rpcs3/Emu/System.cpp:16-21]()

### Application Layer

The application layer provides user interaction and manages the emulator lifecycle through Qt-based components. The `gui_application` class ([rpcs3/rpcs3qt/gui_application.cpp:79-82]()) initializes settings managers (`emu_settings`, `gui_settings`, `persistent_settings`) and creates the main window. The `main_window` class ([rpcs3/rpcs3qt/main_window.cpp:174-188]()) handles user commands and game selection through the `game_list_frame` ([rpcs3/rpcs3qt/game_list_frame.cpp:39-44]()).

The application layer communicates with the emulation core exclusively through the `Emulator` singleton ([rpcs3/Emu/System.h:131-206]()), which provides thread-safe methods like `CallFromMainThread()` ([rpcs3/Emu/System.cpp:188-204]()) to coordinate between the UI thread and emulation threads.

### Emulation Core

The emulation core contains three distinct subsystems that simulate PlayStation 3 hardware:

| Subsystem | Primary Entities | Purpose | Communication Method |
|-----------|--------------|---------|---------------------|
| CPU | `PPUThread`, `SPUThread` | Execute PowerPC and SPU code | System calls via LV2 syscall table |
| GPU | `RSXThread` | Process graphics commands | Direct memory access and FIFO commands |
| OS | `lv2` objects | Manage kernel objects and services | `IdManager` based object lookup |

The `Emulator` class ([rpcs3/Emu/System.cpp:123-133]()) orchestrates initialization and manages state transitions through the `system_state` enum ([rpcs3/Emu/System.h:30-40]()). State changes are atomic and thread-safe, coordinated through the `m_state` atomic variable ([rpcs3/Emu/System.h:133]()).

Sources: [rpcs3/Emu/System.cpp:188-205](), [rpcs3/Emu/System.h:131-206](), [rpcs3/rpcs3qt/gui_application.cpp:154-178]()

### Infrastructure Layer

The infrastructure layer provides cross-cutting services that all emulation subsystems depend on:

- **`vm` namespace**: Manages the virtual address space, memory protection, and reservation tracking.
- **`IdManager` class** ([rpcs3/Emu/IdManager.h:1-20]()): ID-based object manager for dynamic kernel objects. All LV2 objects (mutexes, semaphores, etc.) are tracked here.
- **`g_fixed_typemap`** ([rpcs3/Emu/System.cpp:71]()): A manual typemap used for fixed objects and singleton services that exist throughout emulation.
- **`thread_base`**: Abstract base for all emulated CPU threads, providing state management and the notification system.

Sources: [rpcs3/Emu/System.cpp:71](), [rpcs3/Emu/IdManager.cpp:1-10]()

---

## Core Controller: The Emulator Class

The `Emulator` class serves as the central coordinator for the entire emulation system. It manages initialization, boot process, state transitions, and cleanup.

**Emulator State Machine**

```mermaid
stateDiagram-v2
    [*] --> stopped: Initial state
    
    stopped --> loading: Boot sequence
    loading --> ready: Init() complete
    ready --> starting: Run triggered
    starting --> running: Threads started
    
    running --> paused: Pause()
    paused --> running: Resume()
    
    running --> frozen: Savestate operation
    frozen --> running: State restored
    
    running --> stopping: Shutdown requested
    paused --> stopping: Shutdown requested
    frozen --> stopping: Shutdown requested
    
    stopping --> stopped: Cleanup complete
    stopped --> [*]
```
Sources: [rpcs3/Emu/System.h:30-40]()

### Key Responsibilities

**Initialization**: The initialization process sets up the virtual filesystem (VFS), loads configuration files, and prepares the memory system. It initializes the `EmuCallbacks` ([rpcs3/Emu/System.h:69-119]()) to bridge the core with the UI.

**Boot Process**: The boot sequence involves parsing the executable (ELF/SELF), loading segments into memory, creating the initial PPU thread, and initializing LV2 kernel objects. The `game_boot_result` enum ([rpcs3/Emu/System.h:42-62]()) tracks the success or failure of these operations.

**State Management**: The emulator maintains atomic state through `m_state` ([rpcs3/Emu/System.h:133]()). State transitions are guarded to prevent concurrent modifications during critical operations like stopping or pausing.

**Resource Cleanup**: Shutdown involves signaling all threads to stop, waiting for threads to terminate, and cleaning up kernel objects through the `IdManager`.

Sources: [rpcs3/Emu/System.h:30-62](), [rpcs3/Emu/System.cpp:123-138](), [rpcs3/Emu/System.cpp:188-204]()

---

## Subsystem Details

For detailed technical documentation on each subsystem, refer to the child pages:

- **[System Initialization and Lifecycle](#2.1)**: Details the `Emulator` class, boot sequence, and `EmuCallbacks` interface.
- **[CPU Emulation](#2.2)**: Covers `PPUThread` and `SPUThread` management, the base thread classes, and JIT backends.
- **[GPU Emulation](#2.3)**: Details the `RSXThread`, FIFO command processing, and Vulkan/OpenGL backends.
- **[System Services and LV2 Kernel](#2.4)**: Explains HLE module loading, syscall dispatch, and the Virtual File System (VFS).
- **[Memory and Thread Synchronization](#2.5)**: Deep dive into the `vm` namespace, atomic operations, and threading infrastructure.

---

# Page: System Initialization and Lifecycle

# System Initialization and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Crypto/unzip.cpp
- rpcs3/Crypto/unzip.h
- rpcs3/Emu/Cell/Modules/sys_game_.cpp
- rpcs3/Emu/Cell/lv2/sys_game.cpp
- rpcs3/Emu/Cell/lv2/sys_game.h
- rpcs3/Emu/Cell/lv2/sys_process.cpp
- rpcs3/Emu/Cell/lv2/sys_process.h
- rpcs3/Emu/Cell/lv2/sys_sm.cpp
- rpcs3/Emu/Cell/lv2/sys_sm.h
- rpcs3/Emu/Cell/lv2/sys_ss.cpp
- rpcs3/Emu/Cell/lv2/sys_ss.h
- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/Emu/savestate_utils.cpp
- rpcs3/Emu/savestate_utils.hpp
- rpcs3/Emu/scoped_progress_dialog.cpp
- rpcs3/Emu/system_config.cpp
- rpcs3/Emu/system_progress.cpp
- rpcs3/Emu/system_progress.hpp
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main_application.cpp
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/util/serialization.hpp
- rpcs3/util/serialization_ext.cpp
- rpcs3/util/serialization_ext.hpp

</details>



## Purpose and Scope

This page documents the RPCS3 emulator's initialization sequence, game loading process, execution lifecycle, and shutdown procedures. It covers the `Emulator` singleton class, the `EmuCallbacks` interface for GUI integration, and the coordination mechanisms that allow safe communication between the emulation core and the user interface.

For information about specific CPU or GPU thread initialization, see [CPU Emulation](#2.2) and [GPU Emulation](#2.3). For details about system service initialization, see [System Services and LV2 Kernel](#2.4).

---

## System State Machine

The emulator operates as a finite state machine with clearly defined states that govern what operations are permitted. The state is managed atomically to ensure thread-safe transitions.

### State Definitions

| State | Value | Description |
|-------|-------|-------------|
| `stopped` | 0 | No game is loaded; system is idle |
| `loading` | 1 | Game is being loaded and initialized |
| `stopping` | 2 | Emulation is shutting down |
| `running` | 3 | Game is actively executing |
| `paused` | 4 | Execution is paused; can be resumed |
| `frozen` | 5 | Execution is paused and cannot be resumed (error state) |
| `ready` | 6 | Game is loaded but not yet running |
| `starting` | 7 | Game is transitioning from ready to running |

**Sources:** [rpcs3/Emu/System.h:30-40]()

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> stopped: "Application Start"
    stopped --> loading: "BootGame() / Load()"
    loading --> stopped: "Load Failure"
    loading --> ready: "Load Success"
    ready --> starting: "Run()"
    starting --> running: "Thread Creation Complete"
    running --> paused: "Pause()"
    paused --> running: "Resume()"
    running --> stopping: "Stop() / Kill()"
    paused --> stopping: "Stop() / Kill()"
    frozen --> stopping: "Stop() / Kill()"
    stopping --> stopped: "Cleanup Complete"
    stopped --> [*]: "Application Exit"
```

**Sources:** [rpcs3/Emu/System.h:30-40](), [rpcs3/Emu/System.cpp:131-148]()

---

## The Emulator Singleton

The emulator is implemented as a global singleton instance named `Emu` of type `Emulator`. This singleton coordinates all emulation activities and maintains the central state machine.

### Key Responsibilities

```mermaid
graph TB
    EMU["Emulator Singleton (Emu)"]
    
    STATE["System State Management<br/>(m_state: atomic_t&lt;system_state&gt;)"]
    CALLBACKS["Callback Interface<br/>(m_cb: EmuCallbacks)"]
    CONFIG["Configuration Management<br/>(m_config_mode, m_games_config)"]
    PATHS["Game Metadata<br/>(m_title_id, m_path, m_usr)"]
    LIFECYCLE["Lifecycle Control<br/>(Load, Run, Stop, Pause)"]
    
    EMU --> STATE
    EMU --> CALLBACKS
    EMU --> CONFIG
    EMU --> PATHS
    EMU --> LIFECYCLE
```

### Core Member Variables

| Member | Type | Purpose |
|--------|------|---------|
| `m_state` | `atomic_t<system_state>` | Current emulator state [rpcs3/Emu/System.h:133]() |
| `m_cb` | `EmuCallbacks` | Callback functions for GUI/Frontend communication [rpcs3/Emu/System.h:135]() |
| `m_stop_ctr` | `atomic_t<u64>` | Increments on each stop; used to track emulation sessions [rpcs3/Emu/System.h:139]() |
| `m_path` | `std::string` | Path to currently loaded executable [rpcs3/Emu/System.h:152]() |
| `m_title_id` | `std::string` | Game title ID (e.g., "BLUS12345") [rpcs3/Emu/System.h:156]() |
| `m_config_mode` | `cfg_mode` | Configuration mode (custom, database, etc.) [rpcs3/Emu/System.h:149]() |
| `m_ar` | `std::shared_ptr<utils::serial>` | Savestate deserialization manager [rpcs3/Emu/System.h:167]() |

**Sources:** [rpcs3/Emu/System.h:131-206]()

---

## Initialization Flow

### Application Startup Sequence

The `gui_application` class orchestrates the initialization of the emulator core and the UI components.

```mermaid
sequenceDiagram
    participant Main as "main_application"
    participant App as "gui_application"
    participant Emu as "Emulator (Emu)"
    participant Callbacks as "EmuCallbacks"
    participant GUI as "main_window"
    
    Main->>App: "new gui_application(argc, argv)"
    App->>App: "Init()"
    App->>Main: "InitializeEmulator(user, show_gui)"
    Main->>Emu: "Init()"
    
    App->>App: "InitializeCallbacks()"
    Note over App: "Populate EmuCallbacks"
    App->>Emu: "SetCallbacks(callbacks)"
    
    App->>GUI: "new main_window(...)"
    GUI->>GUI: "Init(with_cli_boot)"
    GUI->>GUI: "CreateDockWindows()"
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:94-188](), [rpcs3/rpcs3qt/main_window.cpp:197-216](), [rpcs3/main_application.cpp:95-108]()

### GUI Application Initialization

The `gui_application::Init` method coordinates the setup of settings, the emulator instance, and the main UI window.

```mermaid
graph TB
    GuiApp["gui_application::Init()"]
    
    Settings["Load Settings<br/>m_gui_settings<br/>m_emu_settings<br/>m_persistent_settings"]
    InitEmu["InitializeEmulator(active_user, show_gui)"]
    CreateWindow["Create main_window"]
    InitCb["InitializeCallbacks()"]
    InitConn["InitializeConnects()"]
    WindowInit["main_window->Init()"]
    
    GuiApp --> Settings
    GuiApp --> InitEmu
    GuiApp --> CreateWindow
    GuiApp --> InitCb
    GuiApp --> InitConn
    GuiApp --> WindowInit
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:154-188](), [rpcs3/main_application.cpp:95-108]()

---

## Game Loading Flow

### Boot Methods

RPCS3 provides multiple entry points for booting games, primarily handled through `main_window` slots:

| Method | Purpose | Implementation Pointer |
|--------|---------|----------|
| `Boot()` | Generic boot entry point | [rpcs3/rpcs3qt/main_window.cpp:104]() |
| `BootElf()` | Boot from ELF/SELF file | [rpcs3/rpcs3qt/main_window.cpp:105]() |
| `BootGame()` | Boot from game directory | [rpcs3/rpcs3qt/main_window.cpp:107]() |
| `BootISO()` | Boot from ISO file | [rpcs3/rpcs3qt/main_window.cpp:108]() |
| `BootSavestate()` | Boot from savestate | [rpcs3/rpcs3qt/main_window.cpp:110]() |

**Sources:** [rpcs3/rpcs3qt/main_window.h:103-111]()

### Boot Process Logic

When a game is selected (e.g., via `game_list_frame`), a `RequestBoot` signal is emitted, which triggers the `main_window::Boot` slot.

```mermaid
sequenceDiagram
    participant GameList as "game_list_frame"
    participant MainWin as "main_window"
    participant Emu as "Emulator"
    
    GameList->>MainWin: "RequestBoot(game_info)"
    MainWin->>MainWin: "Boot(path, title_id, ...)"
    Note over MainWin: "Check if already running"
    MainWin->>Emu: "BootGame(path, title_id, ...)"
```

**Sources:** [rpcs3/rpcs3qt/game_list_frame.h:124](), [rpcs3/rpcs3qt/main_window.cpp:104]()

---

## Execution Lifecycle

### Run, Pause, and Resume

The emulator state is controlled via methods that trigger callbacks to the UI.

| Method | Effect | State Transition |
|--------|--------|------------------|
| `Run()` | Starts or resumes execution | `ready` / `paused` → `running` |
| `Pause()` | Suspends execution | `running` → `paused` |
| `Stop()` | Gracefully shuts down | `running` / `paused` → `stopped` |

**Sources:** [rpcs3/Emu/System.h:30-40](), [rpcs3/rpcs3qt/main_window.cpp:90-94]()

### UI Synchronization

The `gui_application` class bridges emulator events to the Qt signal/slot system:

```mermaid
graph LR
    Emu["Emulator Core"] -- "Callback" --> GuiApp["gui_application"]
    GuiApp -- "Qt Signal" --> MainWindow["main_window"]
    
    subgraph EmuCallbacks
        on_run["on_run"]
        on_stop["on_stop"]
        on_pause["on_pause"]
    end
    
    subgraph QtSignals
        RunSig["OnEmulatorRun"]
        StopSig["OnEmulatorStop"]
        PauseSig["OnEmulatorPause"]
    end
    
    on_run --> RunSig
    on_stop --> StopSig
    on_pause --> PauseSig
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:199-203]()

---

## EmuCallbacks Interface

The `EmuCallbacks` structure defines the interface through which the core communicates with the frontend. This allows the core to remain agnostic of the specific UI implementation (Qt, Headless, etc.).

### Key Callbacks

| Member | Purpose |
|--------|---------|
| `call_from_main_thread` | Queues a function for execution on the UI thread [rpcs3/Emu/System.h:71]() |
| `on_run` / `on_stop` | Lifecycle notification events [rpcs3/Emu/System.h:72-75]() |
| `init_gs_render` | Initializes the RSX rendering backend [rpcs3/Emu/System.h:93]() |
| `get_gs_frame` | Retrieves the window/surface for display [rpcs3/Emu/System.h:90]() |
| `init_pad_handler` | Initializes controller input for a specific Title ID [rpcs3/Emu/System.h:86]() |

**Sources:** [rpcs3/Emu/System.h:69-119]()

---

## Savestate Serialization

RPCS3 uses a versioned serialization system for savestates. This ensures that states are only loaded if the current build is compatible with the saved data.

### Versioning Mechanism

The system tracks versions for individual components (PPU, SPU, RSX, etc.) using `SERIALIZATION_VER` macros.

```cpp
SERIALIZATION_VER(ppu, 1, 1, 2, 3)
SERIALIZATION_VER(spu, 2, 1)
SERIALIZATION_VER(rsx, 10, 1, 2, 3)
```

**Sources:** [rpcs3/Emu/savestate_utils.cpp:43-57]()

### Savestate Loading Flow

```mermaid
graph TD
    Start["BootSavestate(path)"]
    Reader["make_savestate_reader(path)"]
    VerCheck["is_savestate_version_compatible()"]
    Load["Emulator::Load()"]
    
    Start --> Reader
    Reader --> VerCheck
    VerCheck -- "Compatible" --> Load
    VerCheck -- "Incompatible" --> Error["game_boot_result::savestate_version_unsupported"]
```

**Sources:** [rpcs3/Emu/savestate_utils.cpp:173-225](), [rpcs3/Emu/savestate_utils.cpp:227-245]()

---

## Thread Coordination

### Main Thread Communication

The `Emulator::CallFromMainThread` function is the primary mechanism for emulation threads to request actions from the UI thread (e.g., showing a message dialog).

```cpp
void Emulator::CallFromMainThread(std::function<void()>&& func, atomic_t<u32>* wake_up, bool track_emu_state, u64 stop_ctr, std::source_location src_loc) const
{
    // ... wrapping and validation ...
    ensure(m_cb.call_from_main_thread)(std::move(final_func), wake_up);
}
```

**Sources:** [rpcs3/Emu/System.cpp:188-206]()

### Blocking Calls

For operations that require a result from the UI before proceeding, `BlockingCallFromMainThread` is used. It utilizes an atomic variable (`wake_up`) to signal completion.

**Sources:** [rpcs3/Emu/System.cpp:208-225]()

---

## System Progress Management

The `progress_dialog_server` manages the display of long-running operations like PPU/SPU compilation or savestate loading.

```mermaid
graph LR
    Core["Emulation Core"] -- "Update State" --> Progress["progress_dialog_server"]
    Progress -- "Update UI" --> Overlay["RSX Overlays"]
    Progress -- "Update GUI" --> MsgDlg["MsgDialogBase"]
```

**Sources:** [rpcs3/Emu/system_progress.cpp:40-100]()

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/Thread.cpp
- Utilities/Thread.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/CPU/CPUTranslator.cpp
- rpcs3/Emu/CPU/CPUTranslator.h
- rpcs3/Emu/Cell/Common.h
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPUFunction.cpp
- rpcs3/Emu/Cell/PPUInterpreter.cpp
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/PPUTranslator.cpp
- rpcs3/Emu/Cell/PPUTranslator.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp
- rpcs3/Emu/Cell/SPUCommonRecompiler.cpp
- rpcs3/Emu/Cell/SPUInterpreter.cpp
- rpcs3/Emu/Cell/SPULLVMRecompiler.cpp
- rpcs3/Emu/Cell/SPURecompiler.h
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/main.cpp
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h
- rpcs3/util/simd.hpp
- rpcs3/util/sysinfo.cpp
- rpcs3/util/sysinfo.hpp

</details>



This page provides an overview of CPU emulation in RPCS3, covering the dual-processor architecture of the PlayStation 3's Cell Broadband Engine. The Cell processor consists of one PowerPC Processing Unit (PPU) and eight Synergistic Processing Units (SPUs), each with distinct threading models and execution characteristics. For detailed information on specific components, see [PPU Thread Emulation](#2.2.1), [SPU Thread Emulation](#2.2.2), and [JIT Compilation and Recompilation](#2.2.3).

## Cell Broadband Engine Architecture

The PlayStation 3 uses the Cell Broadband Engine (Cell BE), a heterogeneous multi-core processor with one general-purpose processor and eight specialized co-processors:

| Component | Type | Count | Memory | Purpose |
|-----------|------|-------|--------|---------|
| PPU | 64-bit PowerPC | 1 | Shared 256MB XDR RAM | General-purpose processing, OS, main game logic |
| SPU | 128-bit SIMD | 8 (6 usable) | 256KB Local Store each | High-performance vector operations |

**Cell Processor Architecture Overview**

```mermaid
graph TB
    subgraph CellProcessor["Cell_Broadband_Engine"]
        PPU["ppu_thread<br/>(PowerPC_64-bit)"]
        
        subgraph SPUArray["SPU_Array"]
            SPU0["spu_thread[0]<br/>SPU_LS_SIZE"]
            SPU1["spu_thread[1]<br/>SPU_LS_SIZE"]
            SPU2["spu_thread[2]<br/>SPU_LS_SIZE"]
            SPU3["spu_thread[3]<br/>SPU_LS_SIZE"]
            SPU4["spu_thread[4]<br/>SPU_LS_SIZE"]
            SPU5["spu_thread[5]<br/>SPU_LS_SIZE"]
        end
    end
    
    PPU --> MainMem["vm::g_base_addr<br/>(Main_Memory)"]
    SPU0 --> LS0["ls[0x40000]"]
    SPU1 --> LS1["ls[0x40000]"]
    SPU2 --> LS2["ls[0x40000]"]
    SPU3 --> LS3["ls[0x40000]"]
    SPU4 --> LS4["ls[0x40000]"]
    SPU5 --> LS5["ls[0x40000]"]
    
    PPU <-->|"Mailboxes_Signals"| SPUArray
    SPUArray <-->|"DMA_via_MFC"| MainMem
```

Sources:
- [rpcs3/Emu/Cell/PPUThread.h:1-100]()
- [rpcs3/Emu/Cell/SPUThread.h:137-140]() (SPU_LS_SIZE definition)
- [rpcs3/Emu/Memory/vm.cpp:44-44]() (vm::g_base_addr definition)

## CPU Thread Hierarchy

All CPU threads in RPCS3 inherit from a common `cpu_thread` base class, which provides state management, synchronization, and lifecycle control. The `ppu_thread` and `spu_thread` classes extend this base with processor-specific functionality.

**CPU Thread Class Hierarchy**

```mermaid
classDiagram
    class cpu_thread {
        +u32 id
        +atomic_bs_t~cpu_flag~ state
        +u64 block_hash
        +check_state() bool
        +test_stopped() bool
    }
    
    class ppu_thread {
        +u64 gpr[32]
        +f64 fpr[32]
        +v128 vr[32]
        +u32 cia
        +u32 lr
        +u32 ctr
    }
    
    class spu_thread {
        +u8 ls[0x40000]
        +v128 gpr[128]
        +u32 pc
        +spu_channel ch_in_mbox
        +spu_channel ch_out_mbox
    }
    
    cpu_thread <|-- ppu_thread
    cpu_thread <|-- spu_thread
```

Sources:
- [rpcs3/Emu/CPU/CPUThread.h:51-182]() (cpu_thread definition)
- [rpcs3/Emu/Cell/PPUThread.h:203-240]() (ppu_thread members)
- [rpcs3/Emu/Cell/SPUThread.h:404-450]() (spu_thread members)

## Thread State Management

CPU threads use a bitset of flags (`cpu_flag`) to represent their execution state [rpcs3/Emu/CPU/CPUThread.cpp:43-73](). The state is checked at regular intervals via `check_state()` [rpcs3/Emu/CPU/CPUThread.cpp:620-830]() to handle pause, suspend, and exit operations.

| Flag | Purpose |
|------|---------|
| `cpu_flag::stop` | Thread not running (initial state) |
| `cpu_flag::exit` | Irreversible exit requested |
| `cpu_flag::wait` | Thread in waiting state |
| `cpu_flag::pause` | Suspended by system |
| `cpu_flag::suspend` | Thread explicitly suspended |
| `cpu_flag::dbg_pause` | Debugger-initiated pause |

**Thread State Checking Flow**

```mermaid
flowchart TD
    Thread["cpu_thread::operator()"] --> CheckState{"state_!=_0?"}
    CheckState -->|No| Execute["Execute_cpu_task()"]
    CheckState -->|Yes| HandleState["check_state()"]
    
    HandleState --> TestExit{"cpu_flag::exit?"}
    TestExit -->|Yes| Exit["Return_true<br/>(terminate)"]
    TestExit -->|No| TestPause{"is_paused()?"}
    
    TestPause -->|Yes| WaitPause["cpu_wait()<br/>Wait_for_resume"]
    TestPause -->|No| Continue["Return_false"]
    
    WaitPause --> TestExit
    Continue --> Execute
```

Sources:
- [rpcs3/Emu/CPU/CPUThread.h:14-43]()
- [rpcs3/Emu/CPU/CPUThread.cpp:43-79]()
- [rpcs3/Emu/CPU/CPUThread.cpp:620-830]()

## PPU Thread Overview

The `ppu_thread` class implements the PowerPC Processing Unit. It maintains architectural state including GPRs, FPRs, and VRs [rpcs3/Emu/Cell/PPUThread.h:203-240](). Execution is often managed via `ppu_gateway` [rpcs3/Emu/Cell/PPUThread.cpp:184-220](), an assembly stub that transitions from native host code to emulated PPU code using the GHC (Glasgow Haskell Compiler) calling convention for efficient register usage.

**PPU Execution Modes**
- **Interpreter**: Decodes instructions one-by-one via `PPUInterpreter` [rpcs3/Emu/Cell/PPUThread.cpp:19]().
- **LLVM Recompiler**: Translates PPU blocks into optimized native code via `PPUTranslator` [rpcs3/Emu/Cell/PPUTranslator.cpp:185-220]().

Sources:
- [rpcs3/Emu/Cell/PPUThread.cpp:184-220]()
- [rpcs3/Emu/Cell/PPUTranslator.cpp:185-220]()

## SPU Thread Overview

The `spu_thread` implements the SIMD co-processor. Each SPU has a 256KB Local Store (`ls`) [rpcs3/Emu/Cell/SPUThread.h:139-140]() and 128-bit vector registers. SPUs communicate with the rest of the system via the Memory Flow Controller (MFC) [rpcs3/Emu/Cell/SPUThread.h:61-78]() and specialized channels [rpcs3/Emu/Cell/SPUThread.h:39-59]().

**SPU Architecture Elements**
- **Local Store**: 256KB private memory space emulated as a raw byte array [rpcs3/Emu/Cell/SPUThread.h:139]().
- **MFC DMA**: Manages data movement between LS and main memory [rpcs3/Emu/Cell/SPUThread.cpp:1285-1350]().
- **Channels**: Atomic mailboxes for PPU/SPU synchronization, using `spu_channel` structure [rpcs3/Emu/Cell/SPUThread.h:190-220]().

Sources:
- [rpcs3/Emu/Cell/SPUThread.h:39-78]()
- [rpcs3/Emu/Cell/SPUThread.h:190-220]()
- [rpcs3/Emu/Cell/SPUThread.cpp:1285-1350]()

## Memory and Synchronization

RPCS3 uses a sophisticated virtual memory system (`vm` namespace). Main memory is mapped at `vm::g_base_addr` [rpcs3/Emu/Memory/vm.cpp:44](). Synchronization between threads is handled via atomic operations and reservation granules, which emulate PowerPC `lwarx`/`stwcx` and SPU `getllar`/`putllc` behavior [rpcs3/Emu/Memory/vm_reservation.h:1-20]().

**Memory Mapping Layout**
| Pointer | Offset | Description |
|---------|--------|-------------|
| `vm::g_base_addr` | `0x00000000` | Main Virtual Memory |
| `vm::g_sudo_addr` | `+0x100000000` | Unprotected Mirror |

Sources:
- [rpcs3/Emu/Memory/vm.cpp:30-65]()
- [rpcs3/Emu/Memory/vm_reservation.h:1-20]()

## Code Generation and JIT

CPU performance is driven by JIT recompilation. 
- **PPU**: Uses LLVM to translate PowerPC instructions [rpcs3/Emu/Cell/PPUTranslator.cpp:1-50]().
- **SPU**: Supports both LLVM [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77-100]() and ASMJIT backends.

The `SPUAnalyser` [rpcs3/Emu/Cell/SPUAnalyser.h:1-50]() performs static analysis on SPU programs to identify function boundaries and optimize register usage before the recompiler backends generate host code. Both PPU and SPU recompiler logic share a base `cpu_translator` [rpcs3/Emu/CPU/CPUTranslator.h:32]().

Sources:
- [rpcs3/Emu/Cell/PPUTranslator.cpp:1-50]()
- [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77-100]()
- [rpcs3/Emu/CPU/CPUTranslator.h:32]()
- [rpcs3/Emu/Cell/SPUAnalyser.h:1-50]()

## System Call Dispatch

When emulated code executes a system call (`sc` on PPU, `stop` with specific codes on SPU), the emulator dispatches to HLE implementations defined in the `g_ppu_syscall_table` [rpcs3/Emu/Cell/lv2/lv2.cpp:141-200](). These functions bridge emulated logic to host OS services like filesystem access or network sockets.

Sources:
- [rpcs3/Emu/Cell/lv2/lv2.cpp:141-200]()
- [rpcs3/Emu/Cell/lv2/sys_spu.cpp:50-67]() (SPU stop codes)

---

# Page: PPU Thread Emulation

# PPU Thread Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/Thread.cpp
- Utilities/Thread.h
- rpcs3/Emu/CPU/CPUDisAsm.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPCDisAsm.h
- rpcs3/Emu/Cell/PPUAnalyser.cpp
- rpcs3/Emu/Cell/PPUAnalyser.h
- rpcs3/Emu/Cell/PPUDisAsm.cpp
- rpcs3/Emu/Cell/PPUDisAsm.h
- rpcs3/Emu/Cell/PPUInterpreter.h
- rpcs3/Emu/Cell/PPUModule.cpp
- rpcs3/Emu/Cell/PPUOpcodes.h
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUAnalyser.cpp
- rpcs3/Emu/Cell/SPUAnalyser.h
- rpcs3/Emu/Cell/SPUDisAsm.cpp
- rpcs3/Emu/Cell/SPUDisAsm.h
- rpcs3/Emu/Cell/SPUOpcodes.h
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h

</details>



## Overview

PPU thread emulation implements the execution environment for PowerPC threads on the PlayStation 3. Each PPU thread represents an execution context with its own registers, stack, and program counter. The `ppu_thread` class ([rpcs3/Emu/Cell/PPUThread.h:10-129]()) serves as the core abstraction, encapsulating all PowerPC architectural state and providing mechanisms for both interpreted and JIT-compiled execution.

This page focuses specifically on thread-level execution mechanics, system call handling, and the low-level assembly stubs that facilitate context switching between the host and guest environments.

## ppu_thread Class Structure

The `ppu_thread` class inherits from `cpu_thread` ([rpcs3/Emu/CPU/CPUThread.h:51-150]()) and implements the complete PowerPC architectural state required for thread execution.

### Class Hierarchy

```mermaid
classDiagram
    class cpu_thread {
        +state: atomic_t~bs_t~cpu_flag~~
        +id: u32
        +block_hash: u64
        +operator()()
        +cpu_task()
    }
    
    class ppu_thread {
        +gpr: u64[32]
        +fpr: f64[32]
        +vr: v128[32]
        +cr: cr_bits
        +lr: u64
        +ctr: u64
        +vrsave: u32
        +cia: u32
        +joiner: atomic_t~ppu_join_status~
        +stack_addr: u32
        +stack_size: u32
        +prio: s32
        +hv_ctx: rpcs3::hypervisor_context_t
        +syscall_history: syscall_history_t
        +fast_call()
        +exec_task()
    }
    
    cpu_thread <|-- ppu_thread
```

### Key Data Members

The `ppu_thread` class maintains the following architectural state:

| Register Set | Members | Description |
|-------------|---------|-------------|
| General Purpose | `gpr[32]` | 64-bit general purpose registers (GPRs) |
| Floating Point | `fpr[32]` | 64-bit floating point registers (FPRs) |
| Vector | `vr[32]` | 128-bit vector registers (VRs) for AltiVec/VMX |
| Condition | `cr` | Condition register (CR) packed/unpacked via `cr_bits` ([rpcs3/Emu/Cell/PPUThread.cpp:156-168]()) |
| Link | `lr` | Link register for function return addresses |
| Count | `ctr` | Count register for loop control |
| Program Counter | `cia` | Current instruction address (CIA) |

Additionally, `ppu_thread` contains:
- `hv_ctx` ([rpcs3/Emu/Cell/PPUThread.h:115]()): Hypervisor context for the gateway mechanism, storing native stack pointers and registers.
- `joiner` ([rpcs3/Emu/Cell/PPUThread.h:42]()): Join state managed by `ppu_join_status` ([rpcs3/Emu/Cell/PPUThread.cpp:87-102]()).
- `syscall_history` ([rpcs3/Emu/Cell/PPUThread.h:76-86]()): Tracks recent system call history for debugging and logging ([rpcs3/Emu/Cell/PPUThread.cpp:141-150]()).

Sources: [rpcs3/Emu/Cell/PPUThread.h:10-129](), [rpcs3/Emu/CPU/CPUThread.h:51-150](), [rpcs3/Emu/Cell/PPUThread.cpp:87-168]()

## Thread Lifecycle

### Thread Creation and Management

PPU threads are managed via the LV2 kernel layer. The `_sys_ppu_thread_create` ([rpcs3/Emu/Cell/lv2/lv2.cpp:186]()) logic initializes the thread's execution state, allocating a stack and setting initial GPRs.

**Thread Creation Sequence**

```mermaid
sequenceDiagram
    participant Game as "PPU Game Code"
    participant Syscall as "_sys_ppu_thread_create"
    participant IDM as "idm (IdManager)"
    participant Thread as "ppu_thread"
    
    Game->>Syscall: "thread_id, entry, arg, prio, stacksize, name"
    Syscall->>IDM: "make<named_thread<ppu_thread>>(params)"
    IDM->>Thread: "Construct and Initialize registers"
    Thread->>Thread: "gpr[1]=stack_addr, gpr[3]=arg, cia=entry"
    IDM->>Syscall: "Return Thread ID"
    Syscall->>Game: "CELL_OK"
```

### Thread States and Joining

PPU threads transition through various states defined in `ppu_thread_status` ([rpcs3/Emu/Cell/PPUThread.cpp:104-123]()):
- `PPU_THREAD_STATUS_RUNNABLE`: Ready to execute.
- `PPU_THREAD_STATUS_ONPROC`: Currently executing on a host thread.
- `PPU_THREAD_STATUS_SLEEP`: Blocked on a synchronization primitive.
- `PPU_THREAD_STATUS_ZOMBIE`: Exited but not yet joined.

Thread joining is handled by `sys_ppu_thread_join` ([rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:182-267]()), which uses `ppu_join_status` to synchronize between the caller and the exiting thread. If a thread exits via `_sys_ppu_thread_exit` ([rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:80-162]()), it sets its state to `zombie` until the parent joins it or it is detached via `sys_ppu_thread_detach` ([rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:269-310]()).

Sources: [rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:80-310](), [rpcs3/Emu/Cell/PPUThread.cpp:104-123]()

## Execution Modes and Gateway

### The ppu_gateway Stub

The `ppu_gateway` ([rpcs3/Emu/Cell/PPUThread.cpp:183-408]()) is a critical assembly stub that transitions from the native C++ environment to the emulated PPU environment (using GHC calling conventions).

**Gateway Context Switch (x64)**
1. **Save Host State**: Pushes native registers (`rbp`, `rbx`, `r12-r15`) and saves the native `RSP` into `ppu_thread::hv_ctx` ([rpcs3/Emu/Cell/PPUThread.cpp:188-220]()).
2. **Load Guest State**: Loads PPU GPRs from the `ppu_thread` object into native registers allocated by the JIT (e.g., `r14`, `rsi`, `rdi` for `gpr[0-2]`) ([rpcs3/Emu/Cell/PPUThread.cpp:225-245]()).
3. **Dispatch**: Computes the target address from `vm::g_exec_addr` based on the current `cia` and jumps to the generated code ([rpcs3/Emu/Cell/PPUThread.cpp:275-283]()).

### The ppu_escape Stub

`ppu_escape` ([rpcs3/Emu/Cell/PPUThread.cpp:410-431]()) provides a "longjmp" mechanism to exit the emulated execution loop immediately. It restores the native stack pointer saved during the gateway entry and returns control to the caller of `ppu_gateway`.

Sources: [rpcs3/Emu/Cell/PPUThread.cpp:183-431]()

## System Call Handling

System calls are triggered by the `sc` instruction, which redirects execution to `ppu_execute_syscall` ([rpcs3/Emu/Cell/PPUThread.cpp:178]()).

### Dispatch Mechanism

```mermaid
flowchart TD
    SC["sc instruction"] --> Dispatch["ppu_execute_syscall(ppu, code)"]
    Dispatch --> Table["g_ppu_syscall_table[code]"]
    Table --> Handler["Invoke HLE Handler"]
    Handler --> Result["Store result in gpr[3]"]
    Result --> History["Record in syscall_history"]
```

The `g_ppu_syscall_table` ([rpcs3/Emu/Cell/lv2/lv2.cpp:141-601]()) maps PPU syscall codes to native C++ functions.
- **Unimplemented Syscalls**: Handled by `null_func_` ([rpcs3/Emu/Cell/lv2/lv2.cpp:112-119]()), which logs a "TODO" message and returns `CELL_OK`.
- **Unused Syscalls**: Handled by `uns_func_` ([rpcs3/Emu/Cell/lv2/lv2.cpp:121-126]()), returning `CELL_ENOSYS`.

Sources: [rpcs3/Emu/Cell/lv2/lv2.cpp:112-601](), [rpcs3/Emu/Cell/PPUThread.cpp:178]()

## Memory Access and MMIO

PPU memory access is MMIO-aware. While standard memory is accessed via `vm::g_base_addr`, specific ranges (like SPU Local Store or registers) require special handling.

### SPU MMIO Access

PPU threads can access SPU resources via MMIO:
- **Raw SPU Base**: `0xE0000000` ([rpcs3/Emu/Cell/SPUThread.h:174]()).
- **Local Store Offset**: `0x00000000` ([rpcs3/Emu/Cell/SPUThread.h:176]()).
- **Problem State Offset**: `0x00040000` ([rpcs3/Emu/Cell/SPUThread.h:177]()).

The PPU can read/write SPU channels like `SPU_RdSigNotify1_offs` ([rpcs3/Emu/Cell/SPUThread.h:168]()) or control SPU execution via `SPU_RunCntl_offs` ([rpcs3/Emu/Cell/SPUThread.h:165]()).

### Atomic Operations

Atomic 128-bit stores are supported via `do_cell_atomic_128_store` ([rpcs3/Emu/Cell/PPUThread.cpp:181]()), which is essential for synchronization primitives like `sys_lwmutex` ([rpcs3/rpcs3qt/kernel_explorer.cpp:13]()).

Sources: [rpcs3/Emu/Cell/SPUThread.h:150-181](), [rpcs3/Emu/Cell/PPUThread.cpp:181](), [rpcs3/rpcs3qt/kernel_explorer.cpp:13-34]()

## PPU Analysis and Module Loading

Before execution, PPU modules (ELFs/PRXs) are analyzed to identify function boundaries and HLE export/import tables.

### PPU Analyser

The `PPUAnalyser` ([rpcs3/Emu/Cell/PPUAnalyser.cpp:1-114]()) scans code segments to detect function patterns (e.g., `STDU r1, r1, -0xc0` for stack frame setup) ([rpcs3/Emu/Cell/PPUAnalyser.cpp:165-175]()). It also validates modules against custom YAML configurations ([rpcs3/Emu/Cell/PPUAnalyser.cpp:45-114]()).

### Module Management

The `ppu_module_manager` ([rpcs3/Emu/Cell/PPUModule.cpp:42-154]()) maintains a registry of static HLE modules (like `cellAudio`, `cellFs`, `cellGcmSys`). It generates unique IDs for symbols using SHA-1 hashes ([rpcs3/Emu/Cell/PPUModule.cpp:55-72]()) to facilitate dynamic linking between PPU modules.

Sources: [rpcs3/Emu/Cell/PPUAnalyser.cpp:1-175](), [rpcs3/Emu/Cell/PPUModule.cpp:42-154]()

---

# Page: SPU Thread Emulation

# SPU Thread Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/Thread.cpp
- Utilities/Thread.h
- Utilities/lockless.h
- Utilities/sync.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/Cell/Modules/cellSpurs.cpp
- rpcs3/Emu/Cell/Modules/cellSpurs.h
- rpcs3/Emu/Cell/Modules/cellSpursSpu.cpp
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/Emu/Memory/vm_reservation.h
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h
- rpcs3/util/atomic.cpp
- rpcs3/util/atomic.hpp
- rpcs3/util/shared_ptr.hpp

</details>



This document describes the Synergistic Processor Unit (SPU) thread emulation system in RPCS3. It covers the architecture, lifecycle, channel operations, DMA transfers, and integration with the LV2 kernel.

For PPU (PowerPC) thread emulation, see PPU Thread Emulation. For JIT compilation of SPU code, see JIT Compilation and Recompilation.

---

## Overview

SPU thread emulation in RPCS3 implements the Cell Broadband Engine's specialized vector processing units. The system supports three SPU types:
- **Threaded SPU**: Managed within SPU thread groups, used by most games. [`spu_type::threaded` in rpcs3/Emu/Cell/SPUThread.h:601]()
- **Raw SPU**: Standalone SPUs accessible via MMIO, typically used for system functions. [`spu_type::raw` in rpcs3/Emu/Cell/SPUThread.h:602]()
- **Isolated SPU**: Secure execution environment (limited implementation). [`SPU_STATUS_IS_ISOLATED` in rpcs3/Emu/Cell/SPUThread.h:134]()

The emulation handles the 256KB Local Store (LS), 128 vector registers, channel-based communication, DMA operations through the Memory Flow Controller (MFC), and interrupt delivery. [rpcs3/Emu/Cell/SPUThread.h:137-140](), [rpcs3/Emu/Cell/SPUThread.h:627-700]()

Sources: [rpcs3/Emu/Cell/SPUThread.h:1-140](), [rpcs3/Emu/Cell/SPUThread.cpp:1-100]()

---

## SPU Thread Architecture

### Core Data Structures

The following diagram shows the primary classes and their relationships in SPU thread emulation:

```mermaid
graph TB
    subgraph "Thread Management"
        spu_thread["spu_thread<br/>(SPUThread.h:627)"]
        lv2_spu_group["lv2_spu_group<br/>(sys_spu.h:204)"]
        lv2_spu_image["lv2_spu_image<br/>(sys_spu.h:108)"]
    end
    
    subgraph "Execution State"
        gpr["gpr[128]<br/>v128 registers"]
        ls["ls[262144]<br/>Local Store"]
        pc["pc<br/>Program Counter"]
        status_npc["status_npc<br/>atomic status"]
    end
    
    subgraph "Channel System"
        spu_channel["spu_channel<br/>(SPUThread.h:190)"]
        spu_channel_4_t["spu_channel_4_t<br/>(SPUThread.h:361)"]
        ch_in_mbox["ch_in_mbox"]
        ch_out_mbox["ch_out_mbox"]
        ch_events["ch_events"]
    end
    
    subgraph "DMA Engine"
        mfc_queue["mfc_queue<br/>(MFC.h)"]
        ch_mfc_cmd["ch_mfc_cmd<br/>spu_mfc_cmd"]
    end
    
    subgraph "Interrupts"
        int_ctrl["int_ctrl[3]<br/>spu_int_ctrl_t"]
        lv2_int_tag["lv2_int_tag<br/>(sys_interrupt.h:9)"]
    end
    
    lv2_spu_group -->|manages| spu_thread
    lv2_spu_image -->|loaded into| ls
    
    spu_thread -->|contains| gpr
    spu_thread -->|contains| ls
    spu_thread -->|contains| pc
    spu_thread -->|contains| status_npc
    
    spu_thread -->|uses| spu_channel
    spu_thread -->|uses| spu_channel_4_t
    ch_in_mbox -.instance of.- spu_channel_4_t
    ch_out_mbox -.instance of.- spu_channel
    ch_events -.instance of.- spu_channel
    
    spu_thread -->|contains| ch_mfc_cmd
    spu_thread -->|contains| mfc_queue
    
    spu_thread -->|contains| int_ctrl
    int_ctrl -->|references| lv2_int_tag
```

Sources: [rpcs3/Emu/Cell/SPUThread.h:627-1245](), [rpcs3/Emu/Cell/lv2/sys_spu.h:108-223](), [rpcs3/Emu/Cell/SPUThread.h:190-451]()

### SPU Thread Types

```mermaid
graph LR
    subgraph "SPU Types"
        threaded["spu_type::threaded<br/>Part of thread group"]
        raw["spu_type::raw<br/>Standalone MMIO access"]
        isolated["spu_type::isolated<br/>Secure execution"]
    end
    
    subgraph "Creation Paths"
        sys_spu_thread_group_create["sys_spu_thread_group_create<br/>(sys_spu.cpp:1366)"]
        sys_raw_spu_create["sys_raw_spu_create<br/>(sys_spu.cpp:2029)"]
    end
    
    subgraph "Access Methods"
        group_api["SPU Group APIs<br/>Thread-based"]
        mmio["MMIO Registers<br/>0xE0000000-0xE4000000"]
    end
    
    sys_spu_thread_group_create -->|creates| threaded
    sys_raw_spu_create -->|creates| raw
    
    threaded -->|accessed via| group_api
    raw -->|accessed via| mmio
    isolated -.limited support.- threaded
```

Sources: [rpcs3/Emu/Cell/SPUThread.h:600-606](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366-1442](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:2029-2098]()

### Memory Layout

| Component | Size | Address Range | Description |
|-----------|------|---------------|-------------|
| Local Store | 256 KB | 0x00000-0x3FFFF | SPU private memory. [`SPU_LS_SIZE` in rpcs3/Emu/Cell/SPUThread.h:139]() |
| Registers | 128 × 16B | - | Vector registers (gpr). [`spu_thread::gpr` in rpcs3/Emu/Cell/SPUThread.h:653]() |
| Channels | ~40 channels | - | I/O communication. [rpcs3/Emu/Cell/SPUThread.h:39-59]() |
| MMIO (Raw SPU) | 1 MB | 0xE0000000 | Problem/privileged state. [`RAW_SPU_BASE_ADDR` in rpcs3/Emu/Cell/SPUThread.h:174]() |

Sources: [rpcs3/Emu/Cell/SPUThread.h:137-180]()

---

## Thread Lifecycle

### Thread Group Creation and Initialization

The following diagram illustrates the complete lifecycle from group creation to thread execution:

```mermaid
sequenceDiagram
    participant PPU as PPU Thread
    participant LV2 as sys_spu syscalls
    participant Group as lv2_spu_group
    participant Image as lv2_spu_image
    participant Thread as spu_thread
    participant JIT as SPU JIT/Interpreter
    
    PPU->>LV2: sys_spu_image_load(path)
    LV2->>Image: Create lv2_spu_image
    Image->>Image: Load ELF segments
    LV2-->>PPU: Return image handle
    
    PPU->>LV2: sys_spu_thread_group_create<br/>(name, num, priority, type)
    LV2->>Group: Create lv2_spu_group
    LV2-->>PPU: Return group ID
    
    PPU->>LV2: sys_spu_thread_initialize<br/>(group, spu_num, image, args)
    LV2->>Thread: Create spu_thread(group, index)
    LV2->>Thread: Deploy image segments to LS
    Group->>Group: threads[spu_num] = thread
    LV2-->>PPU: Return thread ID
    
    PPU->>LV2: sys_spu_thread_group_start(group)
    LV2->>Thread: Start execution loop
    Thread->>JIT: Execute from entry_point
```

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:69-121](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366-1442](), [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1143-1261]()

### SPU Image Loading

The `sys_spu_image::deploy()` function copies SPU program segments into Local Store: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:132-142]()

| Segment Type | Value | Description |
|--------------|-------|-------------|
| SYS_SPU_SEGMENT_TYPE_COPY | 1 | Copy data from main memory to LS. [`SYS_SPU_SEGMENT_TYPE_COPY` in rpcs3/Emu/Cell/lv2/sys_spu.cpp:153]() |
| SYS_SPU_SEGMENT_TYPE_FILL | 2 | Fill LS region with pattern. [`SYS_SPU_SEGMENT_TYPE_FILL` in rpcs3/Emu/Cell/lv2/sys_spu.cpp:177]() |
| SYS_SPU_SEGMENT_TYPE_INFO | 4 | Metadata segment. [`SYS_SPU_SEGMENT_TYPE_INFO` in rpcs3/Emu/Cell/lv2/sys_spu.cpp:194]() |

The deployment process computes a SHA-1 hash of the image and applies SPU patches via the `bin_patch` system. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:201-218]()

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:132-202]()

---

## Channel System

SPU channels provide the primary I/O mechanism. Channels can be blocking (wait for data/space) or non-blocking (return count). [`spu_channel_op_state` in rpcs3/Emu/Cell/SPUThread.h:182-188]()

### Channel Classes

**`spu_channel`** (1-entry channel): [rpcs3/Emu/Cell/SPUThread.h:190-191]()
- Used for: out_mbox, out_intr_mbox, events, tag updates.
- Atomic operations via `data` field (u64: 32-bit value + flags). [rpcs3/Emu/Cell/SPUThread.h:193]()
- Push operations: `try_push()`, `push()`, `push_wait()`. [rpcs3/Emu/Cell/SPUThread.h:207-251]()

**`spu_channel_4_t`** (4-entry queue channel): [rpcs3/Emu/Cell/SPUThread.h:361]()
- Used for: in_mbox (inbound mailbox).
- Stores up to 4 pending values. [`m_data[4]` in rpcs3/Emu/Cell/SPUThread.h:365]()

Sources: [rpcs3/Emu/Cell/SPUThread.h:190-451]()

### Channel Numbers and Operations

| Channel # | Name | Direction | Description |
|-----------|------|-----------|-------------|
| 3 | SPU_RdSigNotify1 | In | Signal notification 1. [`SPU_RdSigNotify1` in rpcs3/Emu/Cell/SPUThread.h:45]() |
| 4 | SPU_RdSigNotify2 | In | Signal notification 2. [`SPU_RdSigNotify2` in rpcs3/Emu/Cell/SPUThread.h:46]() |
| 28 | SPU_WrOutMbox | Out | Outbound mailbox. [`SPU_WrOutMbox` in rpcs3/Emu/Cell/SPUThread.h:53]() |
| 29 | SPU_RdInMbox | In | Inbound mailbox. [`SPU_RdInMbox` in rpcs3/Emu/Cell/SPUThread.h:54]() |
| 30 | SPU_WrOutIntrMbox | Out | Interrupt mailbox (to PPU). [`SPU_WrOutIntrMbox` in rpcs3/Emu/Cell/SPUThread.h:55]() |

Sources: [rpcs3/Emu/Cell/SPUThread.h:39-59]()

---

## Memory Flow Controller (MFC)

The MFC handles all DMA operations between SPU Local Store and main memory. [rpcs3/Emu/Cell/SPUThread.h:61-78]()

### MFC Command Structure

```mermaid
graph LR
    subgraph "Command Registers"
        MFC_LSA["MFC_LSA (ch 16)<br/>Local Store Address"]
        MFC_EAH["MFC_EAH (ch 17)<br/>Effective Address High"]
        MFC_EAL["MFC_EAL (ch 18)<br/>Effective Address Low"]
        MFC_Size["MFC_Size (ch 19)<br/>Transfer Size"]
        MFC_TagID["MFC_TagID (ch 20)<br/>Tag ID (0-31)"]
        MFC_Cmd["MFC_Cmd (ch 21)<br/>Command Opcode"]
    end
    
    subgraph "Command Queue"
        mfc_queue["mfc_queue<br/>(MFC.h)"]
    end
    
    MFC_LSA -->|parameter| mfc_queue
    MFC_EAH -->|parameter| mfc_queue
    MFC_EAL -->|parameter| mfc_queue
    MFC_Size -->|parameter| mfc_queue
    MFC_TagID -->|parameter| mfc_queue
    MFC_Cmd -->|enqueue| mfc_queue
```

Sources: [rpcs3/Emu/Cell/SPUThread.h:61-78](), [rpcs3/Emu/Cell/MFC.h:1-100]()

### DMA Transfer Flow

DMA transfers are implemented in `spu_thread::do_dma_transfer`. [rpcs3/Emu/Cell/SPUThread.cpp:2100]()
1. **GET**: Reads from effective address (EA) in main memory to Local Store (LS). [rpcs3/Emu/Cell/SPUThread.cpp:2250-2300]()
2. **PUT**: Writes from LS to EA in main memory. [rpcs3/Emu/Cell/SPUThread.cpp:2150-2200]()
3. **Atomic**: Implements `GETLLAR` (Get Lock Line and Reserve) and `PUTLLC` (Put Lock Line Conditional) for synchronization. [rpcs3/Emu/Cell/SPUThread.cpp:2350-2433]()

Sources: [rpcs3/Emu/Cell/SPUThread.cpp:2100-2433]()

---

## MMIO Handling (Raw SPU)

Raw SPUs are accessible via memory-mapped I/O in the range `RAW_SPU_BASE_ADDR`. [rpcs3/Emu/Cell/SPUThread.h:174]()

### MMIO Address Map

| Offset | Register | Description |
|--------|----------|-------------|
| 0x0000 | Local Store | Direct LS access. [`RAW_SPU_LS_OFFSET` in rpcs3/Emu/Cell/SPUThread.h:176]() |
| 0x401C | SPU_RunCntl | Run control (start/stop). [`SPU_RunCntl_offs` in rpcs3/Emu/Cell/SPUThread.h:165]() |
| 0x4024 | SPU_Status | SPU status register. [`SPU_Status_offs` in rpcs3/Emu/Cell/SPUThread.h:166]() |
| 0x4034 | SPU_NPC | Next program counter. [`SPU_NPC_offs` in rpcs3/Emu/Cell/SPUThread.h:167]() |

Sources: [rpcs3/Emu/Cell/SPUThread.h:150-180](), [rpcs3/Emu/Cell/RawSPUThread.cpp:38-347]()

---

## Interrupt System

SPU interrupts enable communication between SPUs and PPU threads via interrupt handlers. [rpcs3/Emu/Cell/SPUThread.h:453-473]()

### Interrupt Classes

- **Class 0**: DMA alignment and SPU errors. [`SPU_INT0_STAT_SPU_ERROR_INT` in rpcs3/Emu/Cell/SPUThread.h:106]()
- **Class 2**: Mailbox events and DMA tag group completion. [`SPU_INT2_STAT_DMA_TAG_GROUP_COMPLETION_INT` in rpcs3/Emu/Cell/SPUThread.h:115]()

The `spu_int_ctrl_t` class manages pending interrupts and delivery to `lv2_int_tag` objects. [rpcs3/Emu/Cell/SPUThread.h:453-473]()

Sources: [rpcs3/Emu/Cell/SPUThread.h:101-117](), [rpcs3/Emu/Cell/lv2/sys_interrupt.h:9-32]()

---

## Integration with LV2 Kernel

### Thread Group Syscalls

The LV2 kernel provides syscalls for managing SPU groups:
- `sys_spu_thread_group_create`: Creates `lv2_spu_group`. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366]()
- `sys_spu_thread_group_start`: Transitions group to `RUNNING` state. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1511]()
- `sys_spu_thread_group_join`: Waits for all threads in a group to exit. [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1600]()

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:1366-2229](), [rpcs3/Emu/Cell/lv2/sys_spu.h:204-223]()

---

# Page: JIT Compilation and Recompilation

# JIT Compilation and Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/pine/pine_server.h
- Utilities/JIT.h
- Utilities/JITASM.cpp
- Utilities/JITLLVM.cpp
- rpcs3/Emu/CPU/CPUTranslator.cpp
- rpcs3/Emu/CPU/CPUTranslator.h
- rpcs3/Emu/Cell/Common.h
- rpcs3/Emu/Cell/PPUFunction.cpp
- rpcs3/Emu/Cell/PPUInterpreter.cpp
- rpcs3/Emu/Cell/PPUTranslator.cpp
- rpcs3/Emu/Cell/PPUTranslator.h
- rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp
- rpcs3/Emu/Cell/SPUCommonRecompiler.cpp
- rpcs3/Emu/Cell/SPUInterpreter.cpp
- rpcs3/Emu/Cell/SPULLVMRecompiler.cpp
- rpcs3/Emu/Cell/SPURecompiler.h
- rpcs3/Emu/IPC_config.h
- rpcs3/Emu/Memory/vm.cpp
- rpcs3/Emu/Memory/vm_locking.h
- rpcs3/Emu/RSX/Common/BufferUtils.cpp
- rpcs3/Emu/RSX/Common/BufferUtils.h
- rpcs3/main.cpp
- rpcs3/util/simd.hpp
- rpcs3/util/sysinfo.cpp
- rpcs3/util/sysinfo.hpp
- rpcs3/util/vm.hpp
- rpcs3/util/vm_native.cpp

</details>



## Purpose and Scope

This document describes RPCS3's Just-In-Time (JIT) compilation and recompilation systems for both PowerPC Processor Unit (PPU) and Synergistic Processor Unit (SPU) emulation. It covers the compilation pipelines, optimization strategies, caching mechanisms, and runtime code management using LLVM and ASMJIT.

For general CPU emulation architecture, see [CPU Emulation](). For thread-specific execution details, see [PPU Thread Emulation]() and [SPU Thread Emulation]().

---

## JIT Architecture Overview

RPCS3 employs distinct JIT compilation strategies for PPU and SPU code, reflecting their different architectural characteristics and performance requirements.

### Compilation Strategy Selection

The system supports multiple decoder modes configured via system settings:
- **LLVM**: Full optimization with LLVM backend, translating guest code to LLVM IR.
- **ASMJIT**: Fast compilation using the ASMJIT library for direct machine code emission (primarily SPU).
- **Interpreter**: No compilation; instructions are executed via a software loop [rpcs3/Emu/Cell/PPUInterpreter.cpp:142-155](), [rpcs3/Emu/Cell/SPUInterpreter.cpp:1-20]().

```mermaid
graph TD
    START["Guest Code Entry"]
    
    PPU_CHECK{"PPU or SPU?"}
    
    PPU_MODE{"PPU Decoder Mode"}
    PPU_LLVM["PPUTranslator<br/>(LLVM Backend)"]
    PPU_INTERP["ppu_interpreter<br/>(Software Loop)"]
    
    SPU_MODE{"SPU Decoder Mode"}
    SPU_LLVM["spu_llvm_recompiler<br/>(LLVM Backend)"]
    SPU_ASMJIT["spu_recompiler<br/>(ASMJIT Backend)"]
    SPU_INTERP["spu_interpreter<br/>(Software Loop)"]
    
    EXEC["Native Execution"]
    
    START --> PPU_CHECK
    PPU_CHECK -->|"PPU"| PPU_MODE
    PPU_CHECK -->|"SPU"| SPU_MODE
    
    PPU_MODE -->|"llvm"| PPU_LLVM
    PPU_MODE -->|"interpreter"| PPU_INTERP
    
    SPU_MODE -->|"llvm"| SPU_LLVM
    SPU_MODE -->|"asmjit"| SPU_ASMJIT
    SPU_MODE -->|"interpreter"| SPU_INTERP
    
    PPU_LLVM --> EXEC
    SPU_LLVM --> EXEC
    SPU_ASMJIT --> EXEC
```

**Sources:** [rpcs3/Emu/Cell/PPUTranslator.cpp:31-38](), [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77-80](), [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:27-30](), [rpcs3/Emu/Cell/PPUInterpreter.cpp:142-155]()

---

## PPU JIT Compilation

The PPU JIT uses LLVM to translate PowerPC instructions into optimized native code.

### PPUTranslator Class Structure

The `PPUTranslator` class inherits from `cpu_translator` [rpcs3/Emu/Cell/PPUTranslator.cpp:32]() and manages the mapping between the PS3's PowerPC state and LLVM's Intermediate Representation (IR).

| Component | Description | Implementation Pointer |
|-----------|-------------|------------------------|
| **Context Type** | Defines the `context_t` struct matching `ppu_thread` layout | [rpcs3/Emu/Cell/PPUTranslator.cpp:81-102]() |
| **Relocations** | Handles relocatable PPU modules (PRX) via `m_relocs` | [rpcs3/Emu/Cell/PPUTranslator.cpp:112-162]() |
| **Instruction Decoding** | Uses `ppu_decoder` to dispatch opcode handlers | [rpcs3/Emu/Cell/PPUTranslator.cpp:207-220]() |
| **Register Mapping** | Maps GPRs, FPRs, and VRs to LLVM values | [rpcs3/Emu/Cell/PPUTranslator.cpp:88-91]() |
| **AArch64 Fixups** | Handles GHC frame preservation for ARM64 hosts | [rpcs3/Emu/Cell/PPUTranslator.cpp:42-76]() |

### PPU Translation Pipeline

```mermaid
graph LR
    PPU_OP["PPU Opcode"]
    DEC["ppu_decoder::decode"]
    IRB["llvm::IRBuilder"]
    MOD["llvm::Module"]
    EE["llvm::ExecutionEngine"]
    NAT["Native Code"]

    PPU_OP --> DEC
    DEC -->|"Translate()"| IRB
    IRB -->|"Generate IR"| MOD
    MOD -->|"Compile"| EE
    EE --> NAT
```

**Sources:** [rpcs3/Emu/Cell/PPUTranslator.cpp:185-225](), [rpcs3/Emu/Cell/PPUTranslator.cpp:31-38]()

---

## SPU JIT Compilation

The SPU architecture is highly vectorized and uses two different JIT backends.

### SPU LLVM Recompiler
The `spu_llvm_recompiler` class [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77]() handles complex SPU programs. It utilizes an analyzer to build a Control Flow Graph (CFG) of `block_info` structures.

**Key Optimization Features:**
- **SSA Construction**: Uses `llvm::PHINode` to merge register states across basic block boundaries [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:168]().
- **Store Elimination**: Tracks `store_context_ctr` to eliminate redundant register writebacks to the thread context [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:175-184]().
- **ARM64 Retries**: If LLVM fails to compile with TBL2/TBX2 due to register scavenging errors, the system retries without these features [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:129-170]().

### SPU ASMJIT Recompiler
For faster compilation at the cost of less optimization, the `spu_recompiler` uses the ASMJIT library [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:99-105](). It emits x86 instructions directly using registers like `r13` for the CPU context and `rbp` for the Local Store [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:117-118]().

### SPU Caching Strategy
1. **Deduplication**: Functions are hashed via SHA-1 to identify duplicates before compilation [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:80-90]().
2. **Persistence**: The `spu_cache` class handles saving compiled data to disk [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:74-77]().
3. **Verification**: If `spu_verification` is enabled, the recompiler checks if the guest code has changed before executing the JIT version [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:251-279]().

---

## CPUTranslator Base Class

The `cpu_translator` class [rpcs3/Emu/CPU/CPUTranslator.h:24]() provides the shared infrastructure for LLVM-based translation.

**Core Responsibilities:**
- **Intrinsic Management**: Provides a registry for architecture-specific intrinsics like `x86_pshufb` [rpcs3/Emu/CPU/CPUTranslator.cpp:29-83]().
- **Feature Detection**: Detects host CPU capabilities (AVX-512, FMA, GFNI) to enable specialized code generation paths [rpcs3/Emu/CPU/CPUTranslator.cpp:99-204]().
- **Bitcasting**: Provides safe type conversion utilities for LLVM values with size validation [rpcs3/Emu/CPU/CPUTranslator.cpp:224-260]().

**Sources:** [rpcs3/Emu/CPU/CPUTranslator.h:24-40](), [rpcs3/Emu/CPU/CPUTranslator.cpp:90-222]()

---

## Runtime Dispatch and Trampolines

To move between the C++ environment and the JIT-generated code, RPCS3 uses trampolines that adhere to the **GHC (Glasgow Haskell Compiler) Calling Convention**, which maximizes register usage for arguments [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:173-192]().

### SPU Runtime Entity Space

```mermaid
graph TD
    subgraph "Native Code Space"
        BASE["spu_recompiler_base::dispatch"]
        INT["spu_interpreter::exec"]
    end

    subgraph "JIT Runtime Space (Utilities/JIT.h)"
        TR_DISP["spu_runtime::tr_dispatch"]
        TR_BR["spu_runtime::tr_branch"]
    end

    subgraph "Code Entities"
        TH["spu_thread"]
        LS["Local Store Pointer"]
    end

    TR_DISP -->|"Trampoline"| BASE
    TR_BR -->|"Trampoline"| BASE
    BASE -->|"Access"| TH
    BASE -->|"Access"| LS
```

**Sources:** [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:208-234](), [rpcs3/Emu/Cell/SPUCommonRecompiler.cpp:236-240](), [rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp:117-118]()

### Memory and JIT Integration
JIT code execution requires specific memory protections. RPCS3 uses `utils::memory_reserve` with `can_be_jit` flags to ensure executable regions are correctly mapped [rpcs3/util/vm_native.cpp:225-266](). On macOS, this involves `MAP_JIT` [rpcs3/util/vm_native.cpp:258]().

**Sources:** [rpcs3/util/vm_native.cpp:225-266](), [rpcs3/Emu/Memory/vm.cpp:43-52](), [rpcs3/Utilities/JIT.h:85-105]()

---

# Page: GPU Emulation

# GPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/RSX/Common/expected.hpp
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/RSXDisAsm.cpp
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/gcm_enums.cpp
- rpcs3/Emu/RSX/gcm_enums.h
- rpcs3/Emu/RSX/gcm_printing.cpp
- rpcs3/Emu/RSX/gcm_printing.h
- rpcs3/Emu/RSX/rsx_decode.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_methods.h
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h

</details>



This page documents RPCS3's Reality Synthesizer (RSX) GPU emulation architecture, including command processing, rendering backends, and the graphics pipeline. The RSX is the PS3's graphics processor, based on NVIDIA's G70/G71 (NV47) architecture.

For CPU emulation details, see [CPU Emulation](#2.2). For texture/surface caching specifically, see [Texture and Surface Caching](#2.3.3).

---

## Overview

The GPU emulation system translates PlayStation 3 graphics commands into modern graphics API calls (Vulkan or OpenGL). The architecture consists of a command processing frontend that is API-agnostic and backend-specific renderers that implement the actual graphics operations.

**Key Components:**
- **RSX Thread**: Central GPU emulation thread that processes commands from the FIFO queue.
- **FIFO Controller**: Manages the command buffer and fetches commands from guest memory.
- **Rendering Backends**: Vulkan (`VKGSRender`) and OpenGL (`GLGSRender`) implementations.
- **Texture Cache**: Manages texture uploads and GPU memory synchronization.
- **Surface Cache**: Handles render targets, depth buffers, and surface re-use.
- **Shader Compiler**: Translates PS3 shaders (Vertex/Fragment Programs) to SPIR-V or GLSL.

Sources: [rpcs3/Emu/RSX/RSXThread.h:102-103](), [rpcs3/Emu/RSX/VK/VKGSRender.h:38-39](), [rpcs3/Emu/RSX/GL/GLGSRender.h:41-43]()

---

## Architecture Overview

```mermaid
graph TD
    subgraph "PS3 Application Space"
        APP["Application CPU Thread"]
        FIFO_MEM["FIFO Command Buffer<br/>(Main Memory)"]
        CTRL["RsxDmaControl<br/>(GET/PUT pointers)"]
    end
    
    subgraph "RSX Thread (rsx::thread)"
        FIFO_CTRL["FIFO_control<br/>Command Fetcher"]
        CMD_PROC["Command Processor<br/>cpu_task()"]
        METHODS["Method Handlers<br/>rsx::methods[]"]
        DRAW_PROC["draw_command_processor<br/>m_draw_processor"]
    end
    
    subgraph "Backend Abstraction"
        BACKEND["GRAPH_backend<br/>Virtual Interface"]
        STATE["method_registers<br/>rsx::rsx_state"]
    end
    
    subgraph "Rendering Backends"
        VK["VKGSRender<br/>Vulkan Renderer"]
        GL["GLGSRender<br/>OpenGL Renderer"]
    end
    
    subgraph "Graphics Resources"
        TEX_CACHE["texture_cache<br/>Texture Management"]
        SURF_CACHE["surface_cache<br/>Render Targets"]
        SHADER["Shader Compiler<br/>VP/FP Translation"]
    end
    
    APP -->|"cellGcmSet*<br/>Commands"| FIFO_MEM
    APP -->|"Update PUT"| CTRL
    CTRL -.->|"Read GET/PUT"| FIFO_CTRL
    FIFO_MEM -.->|"Fetch Commands"| FIFO_CTRL
    
    FIFO_CTRL -->|"Decoded Commands"| CMD_PROC
    CMD_PROC -->|"Method Calls"| METHODS
    METHODS -->|"Update State"| STATE
    METHODS -->|"Begin/End Draw"| DRAW_PROC
    
    DRAW_PROC -->|"Virtual Calls"| BACKEND
    BACKEND -.->|"Implemented by"| VK
    BACKEND -.->|"Implemented by"| GL
    
    VK --> TEX_CACHE
    VK --> SURF_CACHE
    VK --> SHADER
    GL --> TEX_CACHE
    GL --> SURF_CACHE
    GL --> SHADER
```

**RSX Thread Execution Flow**

The `rsx::thread` class ([rpcs3/Emu/RSX/RSXThread.h:103]()) serves as the central controller, inheriting from `cpu_thread`, `GCM_context`, and `GRAPH_backend`. It runs in its own thread and continuously processes commands from the FIFO queue via `cpu_task()` ([rpcs3/Emu/RSX/RSXThread.cpp:111]()). The thread maintains GPU state in `method_registers` ([rpcs3/Emu/RSX/rsx_methods.cpp:15]()) and delegates actual rendering to backend implementations.

Sources: [rpcs3/Emu/RSX/RSXThread.h:103-104](), [rpcs3/Emu/RSX/RSXThread.cpp:111-112](), [rpcs3/Emu/RSX/rsx_methods.cpp:15-18]()

---

## FIFO Command Processing

```mermaid
graph LR
    subgraph "Guest Memory Space"
        FIFO["FIFO Buffer<br/>DMA Memory"]
        DMA_CTRL["RsxDmaControl<br/>GET/PUT"]
    end
    
    subgraph "rsx::FIFO::FIFO_control"
        FETCH["fetch_u32()<br/>Read Command"]
        CACHE["m_cache[1024]<br/>Prefetch Buffer"]
        TRANSLATE["get_addr()<br/>IOMAP Lookup"]
    end
    
    subgraph "Command Decode"
        DECODE["Decode Method<br/>(reg, count, inc)"]
        FLATTEN["flattening_helper<br/>Optimize Commands"]
    end
    
    subgraph "Execution"
        METHOD["rsx::methods[reg]<br/>Handler Function"]
        DRAW["begin/end<br/>Draw Calls"]
    end
    
    DMA_CTRL -->|"GET pointer"| FETCH
    FIFO -->|"128-byte cache lines"| CACHE
    CACHE --> TRANSLATE
    TRANSLATE --> FETCH
    
    FETCH -->|"32-bit command"| DECODE
    DECODE --> FLATTEN
    FLATTEN --> METHOD
    METHOD --> DRAW
    
    DRAW -.->|"Update GET"| DMA_CTRL
```

**FIFO Control**

The `FIFO_control` class manages command fetching and execution:

- **Command Fetching**: Commands are fetched from guest memory, often mapped via the `rsx_iomap_table` ([rpcs3/Emu/RSX/RSXThread.cpp:125]()).
- **Address Translation**: The function `rsx::get_address` ([rpcs3/Emu/RSX/RSXThread.cpp:131]()) translates RSX offsets (Local, Main, Report, Semaphore) to host virtual addresses.
- **Command Decoding**: Extracts register index and argument count. The `rsx::methods` table ([rpcs3/Emu/RSX/rsx_methods.cpp:17]()) maps register indices to specific handler functions.
- **Flattening**: The `flattening_helper` ([rpcs3/Emu/RSX/RSXThread.h:129]()) optimizes redundant commands and reduces method call overhead.

Sources: [rpcs3/Emu/RSX/RSXThread.h:123-134](), [rpcs3/Emu/RSX/RSXThread.cpp:131-248](), [rpcs3/Emu/RSX/rsx_methods.cpp:17-26]()

---

## Backend Architecture

### Vulkan Backend (VKGSRender)

The `VKGSRender` class ([rpcs3/Emu/RSX/VK/VKGSRender.h:38]()) implements the Vulkan backend.

**Command Buffers:**
- Primary command buffers (`m_primary_cb_list`) for main rendering operations ([rpcs3/Emu/RSX/VK/VKGSRender.h:112]()).
- Secondary command buffers (`m_secondary_cb_list`) for asynchronous compute and utility tasks ([rpcs3/Emu/RSX/VK/VKGSRender.h:109]()).

**Frame Context:**
- Multiple frame contexts (`m_frame_context_storage`) for asynchronous rendering ([rpcs3/Emu/RSX/VK/VKGSRender.h:168]()).
- Per-frame synchronization primitives including `acquire_signal_semaphore` and `present_wait_semaphore` ([rpcs3/Emu/RSX/VK/VKPresent.cpp:221-222]()).
- Frame pacing managed by `advance_queued_frames()` ([rpcs3/Emu/RSX/VK/VKPresent.cpp:177]()).

**Memory Management:**
- Ring buffer heaps (`vk::data_heap`) for vertex data, fragment constants, and transform constants ([rpcs3/Emu/RSX/VK/VKGSRender.h:125-132]()).
- `m_texture_upload_buffer_ring_info` handles asynchronous texture uploads ([rpcs3/Emu/RSX/VK/VKGSRender.h:133]()).

Sources: [rpcs3/Emu/RSX/VK/VKGSRender.h:38-203](), [rpcs3/Emu/RSX/VK/VKPresent.cpp:143-234]()

---

### OpenGL Backend (GLGSRender)

The `GLGSRender` class ([rpcs3/Emu/RSX/GL/GLGSRender.h:41]()) implements the OpenGL backend.

**Context Management:**
- Primary rendering context (`m_context`) created during `on_init_thread()` ([rpcs3/Emu/RSX/GL/GLGSRender.cpp:101]()).
- Shared contexts for multi-threaded shader compilation via `gl::initialize_pipe_compiler` ([rpcs3/Emu/RSX/GL/GLGSRender.cpp:121]()).

**Buffer Management:**
- Separate ring buffers for attributes, indices, and uniforms.
- Persistent-mapped buffers are used when supported by driver capabilities like `AMD_pinned_memory` ([rpcs3/Emu/RSX/GL/GLGSRender.cpp:211-215]()).

Sources: [rpcs3/Emu/RSX/GL/GLGSRender.cpp:95-148](), [rpcs3/Emu/RSX/GL/GLPresent.cpp:51-160]()

---

## Rendering Pipeline

**Draw Call Processing**

The rendering pipeline follows these stages:

1. **Command Reception**: FIFO controller fetches and decodes draw commands.
2. **State Update**: `rsx_state` updated via method handlers in `rsx_methods.cpp`. This includes registers for shaders, surfaces, and vertex info ([rpcs3/Emu/RSX/rsx_methods.cpp:131-140]()).
3. **Pipeline Analysis**: Backend resolves current shader programs and pipeline state.
4. **State Binding**: Backend-specific state setup in `update_draw_state()` ([rpcs3/Emu/RSX/VK/VKDraw.cpp:158](), [rpcs3/Emu/RSX/GL/GLDraw.cpp:76]()).
5. **Geometry Emission**: submission via `vkCmdDraw` or `glDrawArrays`.

Sources: [rpcs3/Emu/RSX/rsx_methods.cpp:131-218](), [rpcs3/Emu/RSX/VK/VKDraw.cpp:158-187](), [rpcs3/Emu/RSX/GL/GLDraw.cpp:76-124]()

---

## Frame Presentation

The presentation system handles frame output via `flip()`:

**Source Resolution:**
- `get_present_source()` locates the flip buffer in the surface or texture cache ([rpcs3/Emu/RSX/GL/GLPresent.cpp:51]()).
- Checks for matching address, pitch, and format.
- Falls back to CPU memory upload if the surface is not found in the GPU cache ([rpcs3/Emu/RSX/GL/GLPresent.cpp:125-138]()).

**Swapchain Presentation:**
- **Vulkan**: Acquires an image from `m_swapchain`, blits content, and presents via `m_swapchain->present()` ([rpcs3/Emu/RSX/VK/VKPresent.cpp:152]()).
- **OpenGL**: Blits to the window backbuffer and calls `m_frame->flip()` ([rpcs3/Emu/RSX/GL/GLPresent.cpp:166]()).

**Upscaling**:
- Applies FSR, Bilinear, or Nearest Neighbor upscaling based on `m_output_scaling` ([rpcs3/Emu/RSX/VK/VKGSRender.h:70]()).

Sources: [rpcs3/Emu/RSX/VK/VKPresent.cpp:143-175](), [rpcs3/Emu/RSX/GL/GLPresent.cpp:162-210](), [rpcs3/Emu/RSX/VK/VKGSRender.h:70-71]()

---

## Child Pages

For deep technical details on specific subsystems, see the following pages:

- [RSX Thread and Command Processing](#2.3.1) — FIFO management, NV47 method handlers, and draw call execution.
- [Rendering Backends](#2.3.2) — Vulkan and OpenGL implementations, shader compilation, and pipeline management.
- [Texture and Surface Caching](#2.3.3) — GPU memory management, texture invalidation, and render target tracking.

---

# Page: RSX Thread and Command Processing

# RSX Thread and Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/BitField.h
- Utilities/address_range.h
- Utilities/bit_set.h
- Utilities/geometry.h
- rpcs3/Emu/Cell/Modules/cellGcmSys.cpp
- rpcs3/Emu/Cell/lv2/sys_rsx.cpp
- rpcs3/Emu/Cell/lv2/sys_rsx.h
- rpcs3/Emu/Memory/vm.h
- rpcs3/Emu/Memory/vm_ptr.h
- rpcs3/Emu/Memory/vm_var.h
- rpcs3/Emu/RSX/Capture/rsx_replay.cpp
- rpcs3/Emu/RSX/Capture/rsx_replay.h
- rpcs3/Emu/RSX/Common/texture_cache.cpp
- rpcs3/Emu/RSX/Core/RSXDrawCommands.cpp
- rpcs3/Emu/RSX/Core/RSXDrawCommands.h
- rpcs3/Emu/RSX/GCM.h
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/NV47/FW/draw_call.cpp
- rpcs3/Emu/RSX/NV47/FW/draw_call.hpp
- rpcs3/Emu/RSX/NV47/FW/draw_call.inc.h
- rpcs3/Emu/RSX/NV47/FW/reg_context.cpp
- rpcs3/Emu/RSX/NV47/FW/reg_context.h
- rpcs3/Emu/RSX/NV47/HW/common.cpp
- rpcs3/Emu/RSX/NV47/HW/common.h
- rpcs3/Emu/RSX/NV47/HW/context.h
- rpcs3/Emu/RSX/NV47/HW/context_accessors.define.h
- rpcs3/Emu/RSX/NV47/HW/context_accessors.undef.h
- rpcs3/Emu/RSX/NV47/HW/nv4097.cpp
- rpcs3/Emu/RSX/NV47/HW/nv4097.h
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXDefines2.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXFragmentPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXROPEpilogue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXVertexFetch.glsl
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/RSXZCULL.cpp
- rpcs3/Emu/RSX/RSXZCULL.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/VK/VKQueryPool.cpp
- rpcs3/Emu/RSX/VK/VKQueryPool.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h
- rpcs3/stdafx.cpp
- rpcs3/tests/test_address_range.cpp
- rpcs3/util/endian.hpp
- rpcs3/util/typeindices.hpp
- rpcs3/util/v128.hpp

</details>



This document details the RSX (Reality Synthesizer) graphics processor emulation thread and its command processing pipeline. It covers FIFO buffer management, command fetching, method dispatch, GPU state management, and synchronization mechanisms between the PPU/SPU threads and the RSX thread.

For information about rendering backend implementations (Vulkan, OpenGL), see Rendering Backends. For texture and surface cache management, see Texture and Surface Caching.

---

## Purpose and Scope

The RSX thread is the primary graphics emulation thread in RPCS3, responsible for:
- Reading graphics commands from the FIFO buffer in RSX memory.
- Parsing and dispatching commands to NV47 hardware method handlers.
- Managing GPU state through the `rsx::method_registers` structure.
- Coordinating with CPU threads for memory access and synchronization.
- Driving the backend rendering implementation (Vulkan or OpenGL).

This page focuses on the command processing pipeline from FIFO read to method execution, excluding backend-specific rendering details.

---

## RSX Thread Architecture

The RSX thread operates as an independent CPU thread that continuously processes graphics commands written by the PPU. The main components are organized as follows:

**RSX Thread Architecture**

```mermaid
graph TB
    [ppu_thread] -->|"vm::write()"| [vm_memory_FIFO]
    [ppu_thread] -->|"atomic store"| [RsxDmaControl]
    
    subgraph "rsx::thread"
        [cpu_task] --> [run_FIFO]
        [run_FIFO] --> [FIFO_control]
        
        subgraph "FIFO_control"
            [m_internal_get]
            [m_cache_512]
            [fetch_u32]
        end
        
        [fetch_u32] --> [flattening_helper]
        [flattening_helper] --> [Method_Dispatch]
    end
    
    [RsxDmaControl] -->|"atomic load"| [FIFO_control]
    [vm_memory_FIFO] -->|"iomap_table"| [FIFO_control]
    
    [Method_Dispatch] --> [rsx_methods_table]
    [rsx_methods_table] --> [nv4097_handlers]
    [rsx_methods_table] --> [flip_command]
    
    [nv4097_handlers] -->|"registers[offset]"| [rsx_method_registers]
    [nv4097_handlers] -->|"draw_arrays"| [GSRender_Backend]
```

Sources: [rpcs3/Emu/RSX/RSXThread.h:102-122](), [rpcs3/Emu/RSX/RSXFIFO.h:129-175](), [rpcs3/Emu/RSX/rsx_methods.cpp:14-18](), [rpcs3/Emu/RSX/RSXFIFO.cpp:26-31]()

---

## Thread Lifecycle

The RSX thread follows a specific initialization and execution pattern managed by the emulator core. The main execution occurs in the `cpu_task()` method, which sets up the environment and enters the command processing loop.

| Phase | Method | Description |
|-------|--------|-------------|
| Initialization | `thread::cpu_task()` | Initialize method registers, DMA manager, backend resources. [rpcs3/Emu/RSX/RSXThread.cpp:1111-1120]() |
| Startup Wait | Loop until `rsx_thread_running` | Wait for FIFO control address to be set. [rpcs3/Emu/RSX/RSXThread.h:124]() |
| FIFO Setup | `fifo_ctrl = std::make_unique<FIFO_control>()` | Create FIFO controller with GET pointer. [rpcs3/Emu/RSX/RSXFIFO.cpp:26-31]() |
| Main Loop | `run_FIFO()` | Process commands continuously. [rpcs3/Emu/RSX/RSXThread.cpp:1142]() |

Sources: [rpcs3/Emu/RSX/RSXThread.cpp:1111-1142](), [rpcs3/Emu/RSX/RSXThread.h:102-124]()

---

## FIFO Buffer Management

The FIFO (First-In-First-Out) buffer is the primary communication channel between the PPU and RSX. Commands are written to a circular buffer in RSX-accessible memory, and the RSX thread reads them using GET/PUT pointer management.

**FIFO Control Structure**

```mermaid
graph LR
    subgraph "Main Memory"
        [FIFOMEM]
    end
    
    subgraph "RsxDmaControl"
        [PUT_Pointer]
        [GET_Pointer]
    end
    
    subgraph "rsx::FIFO::FIFO_control"
        [m_internal_get]
        [m_cache]
        [m_iotable]
    end
    
    [ppu_thread] -->|"vm::write32"| [FIFOMEM]
    [ppu_thread] -->|"store"| [PUT_Pointer]
    [rsx::FIFO::FIFO_control] -->|"read_put"| [PUT_Pointer]
    [rsx::FIFO::FIFO_control] -->|"sync_get"| [GET_Pointer]
    [FIFOMEM] -->|"fetch_u32"| [m_cache]
```

### GET/PUT Pointer Protocol

The FIFO uses a producer-consumer model with atomic pointer updates:

| Pointer | Owner | Purpose | Behavior |
|---------|-------|---------|----------|
| `ctrl->put` | PPU (Producer) | Write position | `atomic_be_t<u32>`, incremented after writing. [rpcs3/Emu/RSX/RSXFIFO.cpp:72-87]() |
| `ctrl->get` | RSX (Consumer) | Read position | `atomic_be_t<u32>`, incremented after processing via `sync_get()`. [rpcs3/Emu/RSX/RSXFIFO.cpp:38-41]() |
| `m_internal_get` | `FIFO_control` | Working copy | Local `u32`, updated continuously; synced to `ctrl->get` periodically. [rpcs3/Emu/RSX/RSXFIFO.cpp:55-69]() |

Sources: [rpcs3/Emu/RSX/RSXFIFO.h:35-51](), [rpcs3/Emu/RSX/RSXFIFO.cpp:26-87]()

---

## Command Fetching and Caching

The FIFO controller implements a caching mechanism to reduce memory access overhead. It operates on 128-byte line granularity and uses IOMAP translation to convert RSX offsets to effective addresses.

**Command Fetch Pipeline**

```mermaid
graph TB
    [fetch_u32] --> [Cache_Check]
    [Cache_Check] -->|"Hit"| [Read_Cache]
    [Cache_Check] -->|"Miss"| [read_put]
    
    [read_put] --> [IOMAP_Lookup]
    [IOMAP_Lookup] --> [vm_reservation_acquire]
    [vm_reservation_acquire] --> [mov_rdata_to_cache]
    [mov_rdata_to_cache] --> [Read_Cache]
```

### Cache Implementation

The `fetch_u32()` method implements the prefetch logic:

| Step | Code Location | Operation |
|------|---------------|-----------|
| Cache Check | [rpcs3/Emu/RSX/RSXFIFO.cpp:91-92]() | Test if address is within current cached range. |
| PUT Read | [rpcs3/Emu/RSX/RSXFIFO.cpp:93]() | Read `put` to determine available data. |
| IOMAP Lookup | [rpcs3/Emu/RSX/RSXFIFO.cpp:102-108]() | Translate RSX address to host memory address via `m_iotable`. |
| Prefetch | [rpcs3/Emu/RSX/RSXFIFO.cpp:142-203]() | Use `vm::reservation_acquire()` and `mov_rdata()` for atomic fetches into `m_cache`. |

Sources: [rpcs3/Emu/RSX/RSXFIFO.cpp:89-203](), [rpcs3/Emu/RSX/RSXFIFO.h:129-175]()

---

## Method Dispatch System

Commands are dispatched to handler functions through a static method table. The system supports register writes and special control commands like flips.

### Method Table and Signals
The RSX uses a table of `rsx_method_t` functions to handle hardware register writes.

| Entity | Code Symbol | Description |
|--------|-------------|-------------|
| Method Table | `rsx::methods` | Array of function pointers indexed by register offset. [rpcs3/Emu/RSX/rsx_methods.cpp:17]() |
| State Signals | `rsx::state_signals` | Bitmask signals indicating register groups are dirty. [rpcs3/Emu/RSX/rsx_methods.cpp:18]() |
| Invalid Handler | `rsx::invalid_method` | Handles unknown or garbage RSX commands. [rpcs3/Emu/RSX/rsx_methods.cpp:20-32]() |

### Special Command Handlers
- **flip_command**: Handles display buffer flips and PPU notification. [rpcs3/Emu/RSX/rsx_methods.cpp:40-66]()
- **user_command**: Dispatches custom user commands to PPU handlers. [rpcs3/Emu/RSX/rsx_methods.cpp:68-88]()
- **draw_barrier**: Manages primitive barriers during disjoint drawing. [rpcs3/Emu/RSX/rsx_methods.cpp:118-129]()

Sources: [rpcs3/Emu/RSX/rsx_methods.cpp:14-129](), [rpcs3/Emu/RSX/rsx_methods.h:1-20]()

---

## GPU State Management

The `rsx::rsx_state` structure (accessed via `method_registers`) maintains the complete GPU state modified by method handlers.

### Register Organization
Registers are initialized to PS3-compatible defaults in `rsx_state::init()`.

| Register Group | Code Offset Example | Initial Value |
|----------------|---------------------|---------------|
| Shader Program | `NV4097_SET_SHADER_PROGRAM` | `(0 << 2) \| (CELL_GCM_LOCATION_LOCAL + 1)` [rpcs3/Emu/RSX/rsx_methods.cpp:142]() |
| Texture Format | `NV4097_SET_TEXTURE_FORMAT` | `R5G6B5` default [rpcs3/Emu/RSX/rsx_methods.cpp:146]() |
| Semaphores | `NV406E_SET_CONTEXT_DMA_SEMAPHORE` | `CELL_GCM_CONTEXT_DMA_SEMAPHORE_R` [rpcs3/Emu/RSX/rsx_methods.cpp:154]() |
| Surface Format | `NV4097_SET_SURFACE_FORMAT` | `0x121` [rpcs3/Emu/RSX/rsx_methods.cpp:181]() |

Sources: [rpcs3/Emu/RSX/rsx_methods.cpp:131-218](), [rpcs3/Emu/RSX/RSXThread.h:239-255]()

---

## Draw Call Processing and Z-Cull

When a draw command is encountered, the RSX thread coordinates with the backend to execute rendering. It also manages Z-Cull (occlusion) reports via `reports::ZCULL_control`.

### Backend Drawing Interaction
The backends (Vulkan and OpenGL) implement `update_draw_state` to synchronize the RSX `method_registers` with the host GPU API.

**Drawing State Synchronization**
- **Vulkan**: `VKGSRender::update_draw_state()` sets line width, blend constants, and stencil masks. [rpcs3/Emu/RSX/VKDraw.cpp:158-187]()
- **OpenGL**: `GLGSRender::update_draw_state()` configures `gl_state` for depth/stencil tests and color masks. [rpcs3/Emu/RSX/GLDraw.cpp:76-157]()

### Z-Cull and Occlusion
The `ZCULL_control` interface manages occlusion queries and Z-cull surface status.
- **Occlusion Queries**: Managed via `vk::query_pool_manager` in Vulkan. [rpcs3/Emu/RSX/VKGSRender.h:102]()
- **Surface Active**: `zcull_surface_active` flag in the RSX thread. [rpcs3/Emu/RSX/RSXThread.h:136]()

Sources: [rpcs3/Emu/RSX/RSXThread.h:135-137](), [rpcs3/Emu/RSX/VKDraw.cpp:158-187](), [rpcs3/Emu/RSX/GLDraw.cpp:76-157](), [rpcs3/Emu/RSX/VKGSRender.h:102]()

---

## Key Data Structures

### FIFO_control Class
Manages the fetching and translation of RSX commands from main memory.
- **Location**: [rpcs3/Emu/RSX/RSXFIFO.h:129-175]()
- **Key Members**: `m_cache`, `m_iotable`, `m_internal_get`.

### rsx_state (method_registers)
Holds the hardware register state and active draw clause.
- **Location**: [rpcs3/Emu/RSX/rsx_methods.h:15]()
- **Key Members**: `registers`, `transform_program`, `current_draw_clause`.

### thread Class
The main RSX emulation thread, inheriting from `cpu_thread`.
- **Location**: [rpcs3/Emu/RSX/RSXThread.h:103]()
- **Key Members**: `fifo_ctrl`, `m_draw_processor`, `zcull_ctrl`, `m_surface_info`.

Sources: [rpcs3/Emu/RSX/RSXFIFO.h:129-175](), [rpcs3/Emu/RSX/RSXThread.h:103-170](), [rpcs3/Emu/RSX/rsx_methods.h:1-20]()

---

# Page: Rendering Backends

# Rendering Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Cell/Modules/cellMusicExport.cpp
- rpcs3/Emu/Cell/Modules/cellPamf.cpp
- rpcs3/Emu/Cell/Modules/cellPamf.h
- rpcs3/Emu/Cell/Modules/cellPhotoExport.cpp
- rpcs3/Emu/Cell/Modules/cellSsl.cpp
- rpcs3/Emu/Cell/Modules/cellSync.h
- rpcs3/Emu/Cell/Modules/cellVideoExport.cpp
- rpcs3/Emu/RSX/Common/bitfield.hpp
- rpcs3/Emu/RSX/Common/ring_buffer_helper.h
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLFragmentProgram.cpp
- rpcs3/Emu/RSX/GL/GLFragmentProgram.h
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/GL/GLProcTable.h
- rpcs3/Emu/RSX/GL/GLProgramBuffer.h
- rpcs3/Emu/RSX/GL/GLShaderInterpreter.cpp
- rpcs3/Emu/RSX/GL/GLShaderInterpreter.h
- rpcs3/Emu/RSX/GL/GLVertexProgram.cpp
- rpcs3/Emu/RSX/GL/GLVertexProgram.h
- rpcs3/Emu/RSX/GL/glutils/blitter.cpp
- rpcs3/Emu/RSX/GL/glutils/blitter.h
- rpcs3/Emu/RSX/GL/glutils/common.h
- rpcs3/Emu/RSX/GL/glutils/image.cpp
- rpcs3/Emu/RSX/GL/glutils/image.h
- rpcs3/Emu/RSX/Program/Assembler/CFG.h
- rpcs3/Emu/RSX/Program/Assembler/FPASM.cpp
- rpcs3/Emu/RSX/Program/Assembler/FPASM.h
- rpcs3/Emu/RSX/Program/Assembler/FPOpcodes.cpp
- rpcs3/Emu/RSX/Program/Assembler/FPOpcodes.h
- rpcs3/Emu/RSX/Program/Assembler/FPToCFG.cpp
- rpcs3/Emu/RSX/Program/Assembler/IR.h
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterAnnotationPass.cpp
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterAnnotationPass.h
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterDependencyPass.cpp
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterDependencyPass.h
- rpcs3/Emu/RSX/Program/CgBinaryFragmentProgram.cpp
- rpcs3/Emu/RSX/Program/CgBinaryProgram.cpp
- rpcs3/Emu/RSX/Program/CgBinaryProgram.h
- rpcs3/Emu/RSX/Program/CgBinaryVertexProgram.cpp
- rpcs3/Emu/RSX/Program/FragmentProgramDecompiler.cpp
- rpcs3/Emu/RSX/Program/FragmentProgramDecompiler.h
- rpcs3/Emu/RSX/Program/GLSLCommon.cpp
- rpcs3/Emu/RSX/Program/GLSLCommon.h
- rpcs3/Emu/RSX/Program/GLSLInterpreter/FragmentInterpreter.glsl
- rpcs3/Emu/RSX/Program/GLSLInterpreter/VertexInterpreter.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXFragmentTextureOps.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXProgramCommon.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXProgrammableBlendPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXROPPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXVertexPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLTypes.h
- rpcs3/Emu/RSX/Program/ProgramStateCache.cpp
- rpcs3/Emu/RSX/Program/ProgramStateCache.h
- rpcs3/Emu/RSX/Program/RSXFragmentProgram.h
- rpcs3/Emu/RSX/Program/RSXVertexProgram.h
- rpcs3/Emu/RSX/Program/ShaderInterpreter.cpp
- rpcs3/Emu/RSX/Program/ShaderInterpreter.h
- rpcs3/Emu/RSX/Program/ShaderParam.h
- rpcs3/Emu/RSX/Program/VertexProgramDecompiler.cpp
- rpcs3/Emu/RSX/Program/VertexProgramDecompiler.h
- rpcs3/Emu/RSX/Program/program_util.cpp
- rpcs3/Emu/RSX/Program/program_util.h
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/VK/VKAsyncScheduler.cpp
- rpcs3/Emu/RSX/VK/VKAsyncScheduler.h
- rpcs3/Emu/RSX/VK/VKDataHeapManager.cpp
- rpcs3/Emu/RSX/VK/VKDataHeapManager.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKFragmentProgram.cpp
- rpcs3/Emu/RSX/VK/VKFragmentProgram.h
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKMemAlloc.cpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/VK/VKProgramBuffer.h
- rpcs3/Emu/RSX/VK/VKProgramPipeline.cpp
- rpcs3/Emu/RSX/VK/VKProgramPipeline.h
- rpcs3/Emu/RSX/VK/VKResourceManager.cpp
- rpcs3/Emu/RSX/VK/VKResourceManager.h
- rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp
- rpcs3/Emu/RSX/VK/VKShaderInterpreter.h
- rpcs3/Emu/RSX/VK/VKVertexProgram.cpp
- rpcs3/Emu/RSX/VK/VKVertexProgram.h
- rpcs3/Emu/RSX/VK/VulkanAPI.h
- rpcs3/Emu/RSX/VK/vkutils/buffer_object.cpp
- rpcs3/Emu/RSX/VK/vkutils/buffer_object.h
- rpcs3/Emu/RSX/VK/vkutils/data_heap.cpp
- rpcs3/Emu/RSX/VK/vkutils/data_heap.h
- rpcs3/Emu/RSX/VK/vkutils/descriptors.cpp
- rpcs3/Emu/RSX/VK/vkutils/descriptors.h
- rpcs3/Emu/RSX/VK/vkutils/device.cpp
- rpcs3/Emu/RSX/VK/vkutils/device.h
- rpcs3/Emu/RSX/VK/vkutils/ex.cpp
- rpcs3/Emu/RSX/VK/vkutils/ex.h
- rpcs3/Emu/RSX/VK/vkutils/image.cpp
- rpcs3/Emu/RSX/VK/vkutils/image.h
- rpcs3/Emu/RSX/VK/vkutils/instance.cpp
- rpcs3/Emu/RSX/VK/vkutils/memory.cpp
- rpcs3/Emu/RSX/VK/vkutils/memory.h
- rpcs3/Emu/RSX/VK/vkutils/sampler.cpp
- rpcs3/Emu/RSX/VK/vkutils/sampler.h
- rpcs3/Emu/RSX/VK/vkutils/scratch.cpp
- rpcs3/Emu/RSX/VK/vkutils/scratch.h
- rpcs3/Emu/RSX/VK/vkutils/shared.cpp
- rpcs3/Emu/RSX/VK/vkutils/shared.h
- rpcs3/Emu/RSX/VK/vkutils/swapchain.h
- rpcs3/Emu/RSX/VK/vkutils/swapchain_android.hpp
- rpcs3/Emu/RSX/VK/vkutils/swapchain_core.h
- rpcs3/Emu/RSX/VK/vkutils/swapchain_macos.hpp
- rpcs3/Emu/RSX/VK/vkutils/swapchain_unix.hpp
- rpcs3/Emu/RSX/VK/vkutils/swapchain_win32.hpp
- rpcs3/Emu/RSX/VK/vkutils/sync.cpp
- rpcs3/Emu/RSX/VK/vkutils/sync.h
- rpcs3/Emu/RSX/display.h
- rpcs3/Emu/RSX/rsx_cache.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h
- rpcs3/GLGSRender.vcxproj
- rpcs3/GLGSRender.vcxproj.filters
- rpcs3/VKGSRender.vcxproj
- rpcs3/VKGSRender.vcxproj.filters
- rpcs3/XAudio.vcxproj
- rpcs3/tests/test_rsx_cfg.cpp
- rpcs3/tests/test_rsx_fp_asm.cpp
- rpcs3/tests/test_types_util.cpp

</details>



RPCS3 provides two primary rendering backends for emulating the PlayStation 3's Reality Synthesizer (RSX) GPU: Vulkan and OpenGL. Both backends inherit from the abstract `GSRender` class and translate RSX commands into their respective graphics API calls. This document details the implementation of both backends, their shader compilation pipelines, and pipeline state management.

## Backend Selection and Common Architecture

Both rendering backends share a common architecture pattern and are selected at runtime based on user configuration.

**Backend Class Hierarchy**

```mermaid
graph TD
    GSRender["GSRender<br/>(Abstract Base)"]
    VKGSRender["VKGSRender<br/>(Vulkan Backend)"]
    GLGSRender["GLGSRender<br/>(OpenGL Backend)"]
    
    GSRender --> VKGSRender
    GSRender --> GLGSRender
    
    VKGSRender --> vk_texture_cache["vk::texture_cache"]
    VKGSRender --> vk_surface_cache["vk::surface_cache"]
    VKGSRender --> vk_program_cache["vk::program_cache"]
    
    GLGSRender --> gl_texture_cache["gl::texture_cache"]
    GLGSRender --> gl_rtts["gl_render_targets"]
    GLGSRender --> gl_prog_buffer["GLProgramBuffer"]
```

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:38-196]()`, `[rpcs3/Emu/RSX/GL/GLGSRender.h:1-20]()`

## Vulkan Backend

The Vulkan backend (`VKGSRender`) provides a modern, explicit API implementation for RSX emulation. It is implemented by the `VKGSRender` class which manages Vulkan resources, command buffers, and memory allocation.

**Vulkan Backend Architecture**

```mermaid
graph TD
    RSXThread["rsx::thread"]
    
    VKGSRender["VKGSRender"]
    m_device["vk::render_device*<br/>m_device"]
    m_swapchain["vk::swapchain_base*<br/>m_swapchain"]
    
    m_texture_cache["vk::texture_cache<br/>m_texture_cache"]
    m_rtts["vk::surface_cache<br/>m_rtts"]
    m_prog_buffer["vk::program_cache*<br/>m_prog_buffer"]
    m_shaders_cache["vk::shader_cache*<br/>m_shaders_cache"]
    
    m_command_buffer_pool["vk::command_pool<br/>m_command_buffer_pool"]
    m_current_command_buffer["vk::command_buffer_chunk*<br/>m_current_command_buffer"]
    
    memory_heaps["Ring Buffers:<br/>m_attrib_ring_info<br/>m_index_buffer_ring_info<br/>m_transform_constants_ring_info<br/>m_fragment_constants_ring_info"]
    
    RSXThread --> VKGSRender
    VKGSRender --> m_device
    VKGSRender --> m_swapchain
    VKGSRender --> m_texture_cache
    VKGSRender --> m_rtts
    VKGSRender --> m_prog_buffer
    VKGSRender --> m_shaders_cache
    VKGSRender --> m_command_buffer_pool
    m_command_buffer_pool --> m_current_command_buffer
    VKGSRender --> memory_heaps
```

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:38-196]()`, `[rpcs3/Emu/RSX/VK/VKGSRender.cpp:1-29]()`

### Vulkan Initialization

The Vulkan backend initialization process sets up the Vulkan environment and prepares resources for rendering.

The initialization creates:
- **Vulkan instance** via `m_instance` at `[rpcs3/Emu/RSX/VK/VKGSRender.h:98]()`.
- **Physical device selection** via `m_device` at `[rpcs3/Emu/RSX/VK/VKGSRender.h:99]()`.
- **Swapchain** for presentation at `[rpcs3/Emu/RSX/VK/VKGSRender.h:97]()`.
- **Command buffers** with primary and secondary pools at `[rpcs3/Emu/RSX/VK/VKGSRender.h:108-112]()`.
- **Ring buffers** for vertex, index, uniform, and texture data at `[rpcs3/Emu/RSX/VK/VKGSRender.h:125-135]()`.
- **Texture cache** at `[rpcs3/Emu/RSX/VK/VKGSRender.h:63]()`.
- **Shader cache** at `[rpcs3/Emu/RSX/VK/VKGSRender.h:92]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:38-196]()`

### Vulkan Command Buffer Management

The Vulkan backend uses command buffers to record and submit operations to the GPU. It maintains separate command buffer pools for primary and secondary operations.

**Command Buffer Architecture**

```mermaid
graph TD
    m_command_buffer_pool["vk::command_pool<br/>m_command_buffer_pool"]
    m_secondary_command_buffer_pool["vk::command_pool<br/>m_secondary_command_buffer_pool"]
    
    m_primary_cb_list["vk::command_buffer_chain<br/>m_primary_cb_list"]
    m_secondary_cb_list["vk::command_buffer_chain<br/>m_secondary_cb_list"]
    
    m_current_command_buffer["vk::command_buffer_chunk*<br/>m_current_command_buffer"]
    
    m_frame_context_storage["std::vector<vk::frame_context_t><br/>m_frame_context_storage"]
    m_current_frame["vk::frame_context_t*<br/>m_current_frame"]
    
    m_command_buffer_pool --> m_primary_cb_list
    m_secondary_command_buffer_pool --> m_secondary_cb_list
    
    m_primary_cb_list --> m_current_command_buffer
    
    m_current_command_buffer --> RecordCommands["Record Draw Commands"]
    RecordCommands --> SubmitQueue["Submit to Graphics Queue"]
    SubmitQueue --> m_current_frame
```

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:108-113]()`, `[rpcs3/Emu/RSX/VK/VKGSRender.h:168-175]()`

The command buffer system:
- Uses `m_command_buffer_pool` for primary graphics commands at `[rpcs3/Emu/RSX/VK/VKGSRender.h:111]()`.
- Uses `m_secondary_command_buffer_pool` for parallel operations at `[rpcs3/Emu/RSX/VK/VKGSRender.h:108]()`.
- Maintains a chain of command buffers via `m_primary_cb_list` at `[rpcs3/Emu/RSX/VK/VKGSRender.h:112]()`.
- Tracks frame contexts in `m_frame_context_storage` for multi-buffering at `[rpcs3/Emu/RSX/VK/VKGSRender.h:168]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:108-175]()`

### Vulkan Memory Management

The Vulkan backend manages video memory through a system of ring buffers (`vk::data_heap`) for different data types.

**Ring Buffer System**

| Ring Buffer Member | Purpose | Location |
|-------------------|---------|----------|
| `m_attrib_ring_info` | Vertex attribute data | `[rpcs3/Emu/RSX/VK/VKGSRender.h:125]()` |
| `m_index_buffer_ring_info` | Index buffer data | `[rpcs3/Emu/RSX/VK/VKGSRender.h:132]()` |
| `m_transform_constants_ring_info` | Vertex shader constants | `[rpcs3/Emu/RSX/VK/VKGSRender.h:127]()` |
| `m_fragment_constants_ring_info` | Fragment shader constants | `[rpcs3/Emu/RSX/VK/VKGSRender.h:126]()` |
| `m_vertex_env_ring_info` | Vertex environment params | `[rpcs3/Emu/RSX/VK/VKGSRender.h:129]()` |
| `m_fragment_env_ring_info` | Fragment environment params | `[rpcs3/Emu/RSX/VK/VKGSRender.h:128]()` |
| `m_texture_upload_buffer_ring_info` | Texture staging data | `[rpcs3/Emu/RSX/VK/VKGSRender.h:133]()` |

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:125-135]()`

### Vulkan Texture Management

The Vulkan texture cache (`vk::texture_cache`) manages texture uploads, format conversions, and cache invalidation.

**Texture Layout Validation**
The function `validate_image_layout_for_read_access` ensures that textures are in `VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL` before they are sampled by shaders. If a texture was previously used as a transfer destination or a framebuffer attachment, it inserts the necessary memory barriers using `vk::insert_image_memory_barrier`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:47-120]()`

Key operations:
- **Format conversion**: Handles RSX formats like `surface_color_format::a8r8g8b8` to Vulkan formats like `VK_FORMAT_B8G8R8A8_UNORM` at `[rpcs3/Emu/RSX/VK/VKGSRender.cpp:60-61]()`.
- **Layout transitions**: `validate_image_layout_for_read_access()` ensures correct image layouts at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:47-120]()`.
- **Sampler state**: Translates RSX comparison functions (e.g., `comparison_function::greater`) to Vulkan `VkCompareOp` at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:30-45]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:30-120]()`, `[rpcs3/Emu/RSX/VK/VKGSRender.cpp:33-106]()`

### Vulkan Pipeline State Management

The Vulkan backend manages pipeline state through the `vk::pipeline_props` structure at `[rpcs3/Emu/RSX/VK/VKGSRender.h:58]()`.

**Pipeline State Update**
During `update_draw_state`, dynamic states such as line width, blend constants, and stencil masks are updated using `vkCmdSetLineWidth`, `vkCmdSetBlendConstants`, and `vkCmdSetStencilWriteMask`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:158-204]()`

**Render Pass Management**
The Vulkan backend uses render passes to define framebuffer operations:

```mermaid
graph TD
    get_render_pass["get_render_pass()"]
    m_cached_renderpass["m_cached_renderpass<br/>(VkRenderPass)"]
    m_current_renderpass_key["m_current_renderpass_key"]
    
    get_render_pass --> check_cache["Check m_cached_renderpass"]
    check_cache -->|Invalid| create_new["vk::get_renderpass()"]
    check_cache -->|Valid| return_cached["Return cached pass"]
    
    begin_render_pass["begin_render_pass()"] --> m_cached_renderpass
    m_cached_renderpass --> vkCmdBeginRenderPass["vkCmdBeginRenderPass()"]
```

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:123-156]()`

Functions:
- `get_render_pass()` retrieves or creates render pass at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:137-145]()`.
- `begin_render_pass()` starts a render pass at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:123-130]()`.
- `close_render_pass()` ends a render pass at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:132-135]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:123-204]()`

## Shader Compilation Pipeline

Both Vulkan and OpenGL backends share a common shader compilation pipeline that translates RSX shader programs to their respective intermediate representations.

### GLSL Common Utilities
The `glsl` namespace provides utilities for generating GLSL code, including type name helpers (`getFloatTypeNameImpl`) at `[rpcs3/Emu/RSX/Program/GLSLCommon.cpp:42-57]()` and comparison function generators (`compareFunctionImpl`) at `[rpcs3/Emu/RSX/Program/GLSLCommon.cpp:76-116]()`.

Sources: `[rpcs3/Emu/RSX/Program/GLSLCommon.cpp:40-116]()`

### Vulkan Shader Interpreter
The Vulkan backend uses a shader interpreter for fast startup. It initializes binding layouts for vertex and fragment programs:
- `shader_interpreter::init` for vertex programs sets up vertex buffer and context locations at `[rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp:126-153]()`.
- `shader_interpreter::init` for fragment programs sets up texture and stipple parameters at `[rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp:155-165]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp:126-165]()`

## OpenGL Backend

The OpenGL backend (`GLGSRender`) provides a more traditional graphics API implementation.

### OpenGL Initialization
During `on_init_thread`, the OpenGL backend:
1. Creates and binds a `draw_context_t` via `m_frame->make_context()` at `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:99-101]()`.
2. Checks for required extensions like `GL_ARB_texture_buffer_object` at `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:158-161]()`.
3. Sets up a host DMA writer if `GL_AMD_pinned_memory` is supported at `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:211-216]()`.

Sources: `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:95-216]()`

### OpenGL State Management
The OpenGL backend manages render state through direct GL calls:

**OpenGL State Update Flow**
The `update_draw_state()` function translates RSX state into GL state calls:
- **Depth/Stencil**: Sets `gl_state.depth_func` and `gl_state.stencil_op` at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:93-113]()`.
- **Blending**: Translates RSX blend factors (e.g., `blend_factor::one` to `GL_ONE`) at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:46-49]()` and applies them via `glBlendFuncSeparate` at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:182-185]()`.
- **Logic Operations**: Applies logic ops via `gl_state.logic_op` at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:161-163]()`.

Sources: `[rpcs3/Emu/RSX/GL/GLDraw.cpp:76-196]()`

### Presentation and Display

**Vulkan Presentation**
`VKGSRender::present` uses `m_swapchain->present` to display the frame. It handles `VK_SUBOPTIMAL_KHR` by flagging the swapchain for reinitialization at `[rpcs3/Emu/RSX/VK/VKPresent.cpp:156-160]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKPresent.cpp:143-175]()`

**Vulkan Swapchain Reinitialization**
`reinitialize_swapchain` handles window resizing and minimization. It drains GPU queues via `vkDeviceWaitIdle` before rebuilding the swapchain at `[rpcs3/Emu/RSX/VK/VKPresent.cpp:84-102]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKPresent.cpp:37-141]()`

## Vulkan Device and Memory Utilities

The `vk::physical_device` class provides a centralized way to query Vulkan features and extensions.

**Feature Detection**
`get_physical_device_features` queries core and optional features, including:
- **Descriptor Indexing**: `descriptor_indexing_info` at `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:43-47]()`.
- **Barycentric Coordinates**: `VK_KHR_FRAGMENT_SHADER_BARYCENTRIC_EXTENSION_NAME` at `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:56-61]()`.
- **Multi-Draw**: `VK_EXT_MULTI_DRAW_EXTENSION_NAME` at `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:84-89]()`.

Sources: `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:15-145]()`

---

# Page: Texture and Surface Caching

# Texture and Surface Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Audio/Cubeb/cubeb_enumerator.cpp
- rpcs3/Emu/Audio/XAudio2/xaudio2_enumerator.cpp
- rpcs3/Emu/RSX/Common/TextureUtils.cpp
- rpcs3/Emu/RSX/Common/TextureUtils.h
- rpcs3/Emu/RSX/Common/ranged_map.hpp
- rpcs3/Emu/RSX/Common/surface_store.h
- rpcs3/Emu/RSX/Common/surface_utils.h
- rpcs3/Emu/RSX/Common/texture_cache.h
- rpcs3/Emu/RSX/Common/texture_cache_helpers.h
- rpcs3/Emu/RSX/Common/texture_cache_utils.h
- rpcs3/Emu/RSX/GL/GLCompute.cpp
- rpcs3/Emu/RSX/GL/GLCompute.h
- rpcs3/Emu/RSX/GL/GLHelpers.cpp
- rpcs3/Emu/RSX/GL/GLHelpers.h
- rpcs3/Emu/RSX/GL/GLOverlays.cpp
- rpcs3/Emu/RSX/GL/GLOverlays.h
- rpcs3/Emu/RSX/GL/GLRenderTargets.cpp
- rpcs3/Emu/RSX/GL/GLRenderTargets.h
- rpcs3/Emu/RSX/GL/GLTexture.cpp
- rpcs3/Emu/RSX/GL/GLTexture.h
- rpcs3/Emu/RSX/GL/GLTextureCache.cpp
- rpcs3/Emu/RSX/GL/GLTextureCache.h
- rpcs3/Emu/RSX/GL/glutils/sampler.cpp
- rpcs3/Emu/RSX/GL/glutils/sampler.h
- rpcs3/Emu/RSX/RSXTexture.cpp
- rpcs3/Emu/RSX/RSXTexture.h
- rpcs3/Emu/RSX/VK/VKCompute.cpp
- rpcs3/Emu/RSX/VK/VKCompute.h
- rpcs3/Emu/RSX/VK/VKDMA.cpp
- rpcs3/Emu/RSX/VK/VKDMA.h
- rpcs3/Emu/RSX/VK/VKFormats.cpp
- rpcs3/Emu/RSX/VK/VKFormats.h
- rpcs3/Emu/RSX/VK/VKHelpers.cpp
- rpcs3/Emu/RSX/VK/VKHelpers.h
- rpcs3/Emu/RSX/VK/VKOverlays.cpp
- rpcs3/Emu/RSX/VK/VKOverlays.h
- rpcs3/Emu/RSX/VK/VKRenderTargets.cpp
- rpcs3/Emu/RSX/VK/VKRenderTargets.h
- rpcs3/Emu/RSX/VK/VKResolveHelper.h
- rpcs3/Emu/RSX/VK/VKTexture.cpp
- rpcs3/Emu/RSX/VK/VKTextureCache.cpp
- rpcs3/Emu/RSX/VK/VKTextureCache.h
- rpcs3/Emu/RSX/VK/upscalers/fsr1/fsr_pass.cpp
- rpcs3/Emu/RSX/VK/upscalers/fsr_pass.h
- rpcs3/Emu/RSX/VK/vkutils/chip_class.cpp
- rpcs3/Emu/RSX/VK/vkutils/chip_class.h
- rpcs3/Emu/RSX/VK/vkutils/framebuffer_object.hpp
- rpcs3/Emu/RSX/VK/vkutils/query_pool.hpp
- rpcs3/Emu/RSX/color_utils.h

</details>



## Purpose and Scope

The texture and surface caching system manages GPU resources for the RSX graphics emulation layer. It handles caching of textures uploaded from CPU memory and render targets (color and depth surfaces) to minimize redundant GPU operations. The cache uses memory protection mechanisms to detect CPU writes and implements sophisticated invalidation strategies to maintain coherency between CPU and GPU views of memory.

This document covers the common texture cache infrastructure and render target (surface) management. For shader texture sampling mechanics, see [2.3.2](). For RSX command processing, see [2.3.1]().

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:1-20]()

## Architecture Overview

The caching system consists of two primary subsystems: the texture cache for uploaded textures and the surface cache for render targets.

Title: Texture and Surface Cache Architecture
```mermaid
graph TB
    subgraph "RSX Thread Space"
        CMD["RSX Command Processing<br/>RSXThread"]
        UPLOAD["texture_upload_context"]
    end
    
    subgraph "Texture Cache Subsystem"
        TC["rsx::texture_cache&lt;derived, traits&gt;<br/>Common Template"]
        VK_TC["vk::texture_cache<br/>Vulkan Implementation"]
        GL_TC["gl::texture_cache<br/>OpenGL Implementation"]
        
        TC --> VK_TC
        TC --> GL_TC
    end
    
    subgraph "Surface Cache Subsystem"
        SC["rsx::surface_store&lt;Traits&gt;<br/>Common Template"]
        VK_RT["vk::render_target"]
        GL_RT["gl::render_target"]
        
        SC --> VK_RT
        SC --> GL_RT
    end
    
    subgraph "Memory Protection & Invalidation"
        PROT["utils::protection<br/>(ro, no, rw)"]
        FAULT["handle_access_violation<br/>Exception Handler"]
        INVALIDATE["invalidate_range_impl_base"]
    end
    
    subgraph "Data Structures"
        TEX_SECTION["cached_texture_section<br/>Texture Entry"]
        RANGED["rsx::ranged_storage<br/>Address-Based Index"]
        TH_SET["rsx::texture_cache::thrashed_set"]
    end
    
    CMD --> TC
    CMD --> SC
    UPLOAD --> TC
    
    TC --> TEX_SECTION
    SC --> VK_RT
    
    TEX_SECTION --> RANGED
    VK_RT --> RANGED
    
    RANGED --> PROT
    FAULT --> INVALIDATE
    INVALIDATE --> TH_SET
    TH_SET --> TC
```

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:18-35](), [rpcs3/Emu/RSX/Common/surface_store.h:24-60](), [rpcs3/Emu/RSX/Common/texture_cache.h:54-82]()

The texture cache and surface cache are independent but share common patterns:
- Both use memory protection to track modifications via `utils::protection` [rpcs3/Emu/RSX/Common/texture_cache_utils.h:30-40]().
- Both maintain address-based indices using `rsx::ranged_storage` [rpcs3/Emu/RSX/Common/texture_cache.h:33-34]().
- Both handle invalidation through a common fault handler that generates a `thrashed_set` [rpcs3/Emu/RSX/Common/texture_cache.h:54-82]().

## Cache Section Structure

### Texture Cache Sections

Each cached texture is represented by a `cached_texture_section` that tracks its GPU resource and memory state. Backend implementations (Vulkan/OpenGL) extend the base class.

Title: Texture Cache Section Data Flow
```mermaid
graph TD
    SECTION["cached_texture_section"]
    
    subgraph "Memory Tracking"
        ADDR["base_addr<br/>section_range<br/>confirmed_range"]
        PROT_STATE["protection: ro/no/rw<br/>is_locked()<br/>synchronized"]
        TAG["sync_timestamp<br/>cache_tag"]
    end
    
    subgraph "GPU Resource (Vulkan/GL)"
        IMAGE["vram_texture<br/>viewable_image*"]
        MANAGED["managed_texture<br/>unique_ptr"]
        DMA["dma_fence (VK)<br/>pbo (GL)"]
    end
    
    subgraph "Format Metadata"
        GCM["gcm_format<br/>width/height/depth<br/>mipmaps"]
        RSX["rsx_pitch<br/>real_pitch<br/>swizzled"]
        CONTEXT["texture_upload_context"]
    end
    
    SECTION --> ADDR
    SECTION --> PROT_STATE
    SECTION --> TAG
    SECTION --> IMAGE
    SECTION --> MANAGED
    SECTION --> DMA
    SECTION --> GCM
    SECTION --> RSX
    SECTION --> CONTEXT
```

**Sources:** [rpcs3/Emu/RSX/VK/VKTextureCache.h:33-45](), [rpcs3/Emu/RSX/GL/GLTextureCache.h:33-48]()

Key fields and behaviors:
- `vram_texture`: Points to the underlying GPU image resource [rpcs3/Emu/RSX/VK/VKTextureCache.h:43]().
- `managed_texture`: A `unique_ptr` that owns the image if the cache created it [rpcs3/Emu/RSX/VK/VKTextureCache.h:38]().
- `synchronized`: Boolean indicating if a DMA readback is pending or completed [rpcs3/Emu/RSX/VK/VKTextureCache.h:88-96]().
- `context`: Identifies if the texture is for shader reading, blit destination, or framebuffer storage [rpcs3/Emu/RSX/VK/VKTextureCache.h:215-220]().

### Render Target (Surface) Sections

Render targets are managed by `rsx::surface_store` and use `vk::render_target` or `gl::render_target` which inherit from `viewable_image`.

Title: Render Target Management
```mermaid
graph TD
    RT["vk::render_target<br/>viewable_image"]
    
    subgraph "Surface Attributes"
        DIM["width / height<br/>rsx_pitch<br/>raster_type"]
        AA["samples_x / samples_y<br/>surface_antialiasing"]
        FMT["surface_color_format<br/>VkFormat / GLenum"]
    end
    
    subgraph "MSAA & Spilling"
        RESOLVE["resolve_image()<br/>unresolve_image()"]
        SPILL["m_spilled_mem<br/>spill() / unspill()"]
    end
    
    subgraph "Memory Continuity"
        OLD["old_contents<br/>deferred_clipped_region"]
        SPLIT["split_surface_region()"]
    end
    
    RT --> DIM
    RT --> AA
    RT --> FMT
    RT --> RESOLVE
    RT --> SPILL
    RT --> OLD
    RT --> SPLIT
```

**Sources:** [rpcs3/Emu/RSX/VK/VKRenderTargets.h:70-125](), [rpcs3/Emu/RSX/Common/surface_store.h:89-162]()

The `old_contents` vector tracks memory regions rendered to previous surfaces. When a new surface is bound, `inherit_surface_contents` may copy pixel data from overlapping surfaces to maintain continuity [rpcs3/Emu/RSX/Common/surface_store.h:70-74]().

## Memory Protection and Invalidation

### Invalidation Strategy

RPCS3 uses page guards to detect CPU writes to memory currently cached on the GPU. When a fault occurs, `invalidate_range` is called.

Title: Invalidation and Thrashed Set Logic
```mermaid
graph TD
    FAULT["Access Violation<br/>fault_range"]
    GET_SET["get_intersecting_set()<br/>Find Overlapping Sections"]
    
    subgraph "Classification (thrashed_set)"
        FLUSH["sections_to_flush<br/>(GPU -> CPU)"]
        UNPROT["sections_to_unprotect<br/>(Discard GPU data)"]
        EXCLUDE["sections_to_exclude<br/>(Keep RO data)"]
    end
    
    EXEC_FLUSH["flush_set()<br/>DMA wait + Memcpy"]
    EXEC_UNPROT["unprotect_set()<br/>Remove Guards"]
    
    FAULT --> GET_SET
    GET_SET --> FLUSH
    GET_SET --> UNPROT
    GET_SET --> EXCLUDE
    
    FLUSH --> EXEC_FLUSH
    EXEC_FLUSH --> EXEC_UNPROT
    UNPROT --> EXEC_UNPROT
```

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:54-82](), [rpcs3/Emu/RSX/Common/texture_cache.h:90-134]()

The `thrashed_set` classifies sections:
- `sections_to_flush`: Contains sections with valid GPU data (like render targets) that must be read back to CPU memory before the CPU can write [rpcs3/Emu/RSX/Common/texture_cache.h:60]().
- `sections_to_unprotect`: Sections to be discarded because their data is now stale [rpcs3/Emu/RSX/Common/texture_cache.h:61]().
- `sections_to_exclude`: Read-only sections that do not overlap the faulting write and can be kept [rpcs3/Emu/RSX/Common/texture_cache.h:62]().

## Backend Operations

### Vulkan Texture Upload and DMA

Vulkan uses `vk::copy_image_to_buffer` and compute shaders for complex transfers. For depth and stencil formats, RPCS3 performs interleaved transfers using specialized gather kernels.

Title: Vulkan DMA Transfer Implementation
```mermaid
sequenceDiagram
    participant TC as "vk::cached_texture_section"
    participant BUF as "vk::scratch_buffer"
    participant CS as "vk::get_compute_task"
    participant CMD as "vk::command_buffer"
    
    TC->>CMD: push_layout(TRANSFER_SRC)
    TC->>BUF: get_scratch_buffer()
    
    alt Depth/Stencil Format
        TC->>CS: cs_gather_d24x8 / cs_gather_d32x8
        CS->>CMD: run compute conversion
    else Byte Swapping
        TC->>CS: cs_shuffle_16 / cs_shuffle_32
        CS->>CMD: run byte swap
    end
    
    TC->>CMD: vkCmdCopyImageToBuffer()
    TC->>CMD: signal(dma_fence)
```

**Sources:** [rpcs3/Emu/RSX/VK/VKTextureCache.cpp:65-115](), [rpcs3/Emu/RSX/VK/VKTexture.cpp:48-134](), [rpcs3/Emu/RSX/VK/VKTextureCache.cpp:148-185]()

### OpenGL Texture and Blit

The OpenGL backend utilizes PBOs and a dedicated `blitter` class for texture operations.

| Operation | Entity | Function / Resource |
|-----------|--------|---------------------|
| Texture Target | `gl::get_target` | `GL_TEXTURE_2D`, `GL_TEXTURE_CUBE_MAP`, etc. [rpcs3/Emu/RSX/GL/GLTexture.cpp:71-81]() |
| Format Mapping | `gl::get_sized_internal_format` | Maps `CELL_GCM_TEXTURE` to `GL_RGBA8`, `GL_DEPTH24_STENCIL8`, etc. [rpcs3/Emu/RSX/GL/GLTexture.cpp:83-117]() |
| DMA Transfer | `gl::cached_texture_section::dma_transfer` | Uses `GL_PIXEL_PACK_BUFFER` (PBO) for readback [rpcs3/Emu/RSX/GL/GLTextureCache.h:151-180]() |
| Blit Engine | `gl::blitter` | `g_blitter.scale_image()` for hardware scaling [rpcs3/Emu/RSX/GL/GLTexture.cpp:25-30]() |

**Sources:** [rpcs3/Emu/RSX/GL/GLTexture.cpp:1-124](), [rpcs3/Emu/RSX/GL/GLTextureCache.h:151-180]()

## Surface and Texture Composition

### Deferred Subresources and Gathering

When a requested texture is not a simple 1:1 match with a cached section, the cache uses `deferred_subresource` to plan a composition.

Title: Texture Gathering Operations
```mermaid
graph TD
    REQ["Texture Request"]
    TC["texture_cache::upload_texture"]
    
    subgraph "Gathering Logic"
        MIP["mipmap_gather<br/>(Multiple Levels)"]
        CUBE["cubemap_gather<br/>(6 Faces)"]
        ATLAS["atlas_gather<br/>(Multiple Sections)"]
        _3D["_3d_gather<br/>(Slices)"]
    end
    
    DEF["deferred_subresource"]
    CMD["deferred_request_command"]
    
    REQ --> TC
    TC --> MIP
    TC --> CUBE
    TC --> ATLAS
    TC --> _3D
    
    MIP --> DEF
    CUBE --> DEF
    ATLAS --> DEF
    _3D --> DEF
    
    DEF --> CMD
```

**Sources:** [rpcs3/Emu/RSX/Common/texture_cache.h:143-190](), [rpcs3/Emu/RSX/Common/texture_cache_helpers.h:35-47]()

Common deferred commands defined in `deferred_request_command` [rpcs3/Emu/RSX/Common/texture_cache_helpers.h:35-47]():
- `cubemap_gather`: Reassembles 6 separate sections into a single cubemap resource.
- `mipmap_gather`: Reassembles multiple sections into mipmap levels of a single texture.
- `atlas_gather`: Combines multiple small sections into a larger texture atlas.

## Surface Store and RTT Management

The `rsx::surface_store` manages the binding and lifecycle of render targets.

### Binding and Inheritance
When a surface is bound via `m_bound_render_targets` [rpcs3/Emu/RSX/Common/surface_store.h:67](), the store checks for overlapping existing surfaces. If a mismatch occurs, `split_surface_region` is called to preserve memory that isn't being overwritten by splitting the old surface into smaller chunks [rpcs3/Emu/RSX/Common/surface_store.h:89-162]().

### Surface Scaling
RPCS3 supports resolution scaling. The `surface_scaling_config_t` [rpcs3/Emu/RSX/VK/VKRenderTargets.h:203]() determines how the native PS3 resolution is mapped to the host resolution. Vulkan surfaces are created using `get_attachment_create_flags` to handle vendor-specific quirks like feedback loops [rpcs3/Emu/RSX/VK/VKRenderTargets.h:147-196]().

**Sources:** [rpcs3/Emu/RSX/Common/surface_store.h:1-243](), [rpcs3/Emu/RSX/VK/VKRenderTargets.h:198-204]()

---

# Page: System Services and LV2 Kernel

# System Services and LV2 Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/Thread.cpp
- Utilities/Thread.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/Cell/Modules/sys_game_.cpp
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_bdemu.h
- rpcs3/Emu/Cell/lv2/sys_btsetting.h
- rpcs3/Emu/Cell/lv2/sys_cond.cpp
- rpcs3/Emu/Cell/lv2/sys_crypto_engine.h
- rpcs3/Emu/Cell/lv2/sys_event.cpp
- rpcs3/Emu/Cell/lv2/sys_event.h
- rpcs3/Emu/Cell/lv2/sys_event_flag.cpp
- rpcs3/Emu/Cell/lv2/sys_game.cpp
- rpcs3/Emu/Cell/lv2/sys_game.h
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_lwcond.cpp
- rpcs3/Emu/Cell/lv2/sys_lwmutex.cpp
- rpcs3/Emu/Cell/lv2/sys_mutex.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_process.cpp
- rpcs3/Emu/Cell/lv2/sys_process.h
- rpcs3/Emu/Cell/lv2/sys_rwlock.cpp
- rpcs3/Emu/Cell/lv2/sys_semaphore.cpp
- rpcs3/Emu/Cell/lv2/sys_sm.cpp
- rpcs3/Emu/Cell/lv2/sys_sm.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_ss.cpp
- rpcs3/Emu/Cell/lv2/sys_ss.h
- rpcs3/Emu/Cell/lv2/sys_storage.cpp
- rpcs3/Emu/Cell/lv2/sys_storage.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/Emu/Cell/lv2/sys_time.cpp
- rpcs3/Emu/Cell/lv2/sys_time.h
- rpcs3/Emu/Cell/lv2/sys_timer.cpp
- rpcs3/Emu/Cell/lv2/sys_timer.h
- rpcs3/Emu/Cell/timers.hpp
- rpcs3/Emu/system_config.cpp
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h

</details>



## Purpose and Scope

This page documents the LV2 kernel layer and system services in RPCS3, which emulate the PlayStation 3's operating system interface. The LV2 layer provides:

- Virtual File System (VFS) and filesystem operations (`sys_fs`)
- Module loading, linking, and High-Level Emulation (HLE)
- Network socket services (`sys_net`)
- Kernel objects (mutexes, semaphores, events, event flags)
- System call interface between game code and emulator

For CPU thread management and execution details, see [CPU Emulation](#2.2). For specific VFS configuration and mounting, see [Virtual File System](#2.4.1). For network protocol emulation (PSN, RPCN), see [Network and PSN Emulation](#2.4.2).

---

## LV2 Kernel Architecture

The LV2 kernel layer sits between the emulated PS3 game code and RPCS3's host platform abstraction. It translates PS3 system calls to host operations while maintaining PS3-specific behavior and semantics.

### Kernel Service Dispatch

The system uses a centralized syscall table `g_ppu_syscall_table` to route PPU `SC` instructions to their respective HLE implementations. The `ppu_execute_syscall` function acts as the entry point for these operations.

```mermaid
graph TB
    subgraph "Game Code Layer"
        PPU["ppu_thread<br/>(Game Code)"]
        SPU["spu_thread<br/>(Game Code)"]
    end
    
    subgraph "LV2 System Call Interface"
        SYSCALL["g_ppu_syscall_table<br/>ppu_execute_syscall"]
    end
    
    subgraph "LV2 Kernel Services"
        FS["File System<br/>sys_fs.cpp<br/>lv2_file, lv2_dir"]
        NET["Network Sockets<br/>sys_net.cpp<br/>lv2_socket"]
        SYNC["Sync Objects<br/>sys_sync.h<br/>lv2_obj base"]
        MEM["Memory Management<br/>sys_memory.cpp"]
        PRX["Module Loading<br/>sys_prx.cpp<br/>ppu_module"]
    end
    
    subgraph "Object Management"
        IDM["id_manager (IDM)<br/>Handle registry"]
        VFS_MGR["vfs_manager<br/>Path mapping"]
    end
    
    PPU --> SYSCALL
    SPU --> SYSCALL
    
    SYSCALL --> FS
    SYSCALL --> NET
    SYSCALL --> SYNC
    SYSCALL --> MEM
    SYSCALL --> PRX
    
    FS --> VFS_MGR
    SYNC --> IDM
    NET --> IDM
    
    style SYSCALL fill:#f9f9f9
    style IDM fill:#f9f9f9
```

**LV2 Kernel Architecture Overview**

The kernel provides a layered translation from PS3 system calls to host operations. System calls are dispatched through the LV2 interface, which routes them to appropriate kernel service implementations.

Sources: [rpcs3/Emu/Cell/lv2/lv2.cpp:141-1127](), [rpcs3/Emu/Cell/PPUThread.cpp:179-179](), [rpcs3/Emu/IdManager.h:1-50]()

---

## Virtual File System (VFS)

The VFS layer provides a unified view of the PS3's virtual filesystem, translating PS3 paths to host filesystem locations. For details, see [Virtual File System](#2.4.1).

### Mount Point System

The PS3 filesystem uses predefined mount points initialized at startup, such as `/dev_hdd0` for user data and `/dev_bdvd` for the game disc. The `vfs_manager` handles the mapping between these virtual paths and real host paths.

Sources: [rpcs3/Emu/VFS.cpp:1-100](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:1-50]()

---

## Module Loading and HLE

The module system manages loading and linking of PS3 executable modules (PRX files) and implements High-Level Emulation (HLE) for system libraries. For details, see [Module Loading and HLE](#2.4.3).

### HLE vs LLE Execution

RPCS3 supports both High-Level Emulation (HLE) and Low-Level Emulation (LLE). The `ppu_module` class manages the state of loaded modules, whether they are implemented natively in C++ or loaded as original PS3 binaries.

Sources: [rpcs3/Emu/Cell/PPUModule.h:1-100](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:1-100]()

---

## Network Services (sys_net)

The network layer emulates PS3 BSD-style sockets with support for standard networking and P2P communication. For details, see [Network and PSN Emulation](#2.4.2).

### Socket Implementation

Sockets are managed as kernel objects via the `lv2_socket` class and its derivatives. They integrate with the PPU threading model to handle blocking operations correctly.

Sources: [rpcs3/Emu/Cell/lv2/sys_net.cpp:1-200](), [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.h:1-50]()

---

## Kernel Objects and Synchronization

The LV2 kernel provides synchronization primitives for inter-thread communication and mutual exclusion. Most of these inherit from the `lv2_obj` base class.

### Synchronization Object Types

| Object Class | System Module | Purpose |
|--------------|---------------|---------|
| `lv2_mutex` | `sys_mutex.cpp` | Standard mutual exclusion |
| `lv2_cond` | `sys_cond.cpp` | Condition variables for signaling |
| `lv2_sem` | `sys_semaphore.cpp` | Counting semaphores |
| `lv2_event_queue` | `sys_event.cpp` | Asynchronous event delivery |
| `lv2_event_flag` | `sys_event_flag.cpp` | Bitwise event signaling |
| `lv2_rwlock` | `sys_rwlock.cpp` | Reader-writer synchronization |

Sources: [rpcs3/Emu/Cell/lv2/sys_sync.h:68-290](), [rpcs3/Emu/Cell/lv2/sys_mutex.cpp:1-50](), [rpcs3/Emu/Cell/lv2/sys_event.cpp:17-47]()

### Thread Wait/Wake Mechanism

The kernel implements a wait/wake system using `lv2_obj::sleep` and `lv2_obj::awake`. When a PPU thread blocks on a kernel object, its state is updated to `PPU_THREAD_STATUS_SLEEP` or `cpu_flag::wait`.

```mermaid
sequenceDiagram
    participant PPU as "ppu_thread"
    participant Obj as "lv2_obj (e.g. Mutex)"
    participant IDM as "id_manager"
    participant Sch as "lv2_obj::yield"
    
    PPU->>Obj: sys_mutex_lock(id)
    Obj->>IDM: get<lv2_mutex>(id)
    alt Mutex Locked
        Obj->>PPU: lv2_obj::prepare_for_sleep()
        PPU->>Sch: yield()
        Note over PPU: Thread state = cpu_flag::wait
    else Mutex Free
        Obj-->>PPU: CELL_OK
    end
```

**Thread Synchronization Flow**

Sources: [rpcs3/Emu/Cell/lv2/sys_sync.h:252-272](), [rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:164-180](), [rpcs3/Emu/Cell/PPUThread.h:41-51]()

---

## SPU Management (sys_spu)

The LV2 kernel manages SPU threads and thread groups through the `sys_spu` module. This includes loading SPU images and managing MFC (Memory Flow Controller) DMA operations.

### SPU Image Loading

SPU images are loaded via `sys_spu_image::load`, which parses the ELF/SELF and prepares the segments for deployment to the SPU Local Store (LS).

```mermaid
graph LR
    subgraph "SPU Image Loading"
        IMG["sys_spu_image::load"]
        SEG["sys_spu_segment"]
        LS["SPU_LS_SIZE (256KB)"]
    end
    
    subgraph "DMA Operations"
        MFC["MFC Channels"]
        EAH["MFC_EAH (High Addr)"]
        EAL["MFC_EAL (Low Addr)"]
    end
    
    IMG --> SEG
    SEG --> LS
    LS <--> MFC
    MFC --> EAH
    MFC --> EAL
```

**SPU Kernel Management**

Sources: [rpcs3/Emu/Cell/lv2/sys_spu.cpp:69-121](), [rpcs3/Emu/Cell/SPUThread.h:137-170](), [rpcs3/Emu/Cell/lv2/sys_spu.h:1-50]()

---

## Kernel Explorer

RPCS3 provides a `kernel_explorer` UI tool (accessible via the Debug menu) to inspect the current state of kernel objects, including active threads, mutexes, and memory containers. It leverages the `id_manager` to enumerate all live `lv2_obj` instances.

Sources: [rpcs3/rpcs3qt/kernel_explorer.cpp:171-239](), [rpcs3/Emu/IdManager.h:1-100]()

---

## Summary

The LV2 kernel layer provides the critical bridge between PS3 game code and the host system. It manages:

- **Virtual File System**: Standardized path mapping and file access.
- **Synchronization**: A robust set of primitives for multi-threaded execution via `lv2_obj`.
- **Module Management**: HLE and LLE loading and linking of `ppu_module`.
- **SPU Integration**: Lifecycle management of SPU threads and images.

For details on specific subsystems, refer to the child pages:
- [Virtual File System](#2.4.1)
- [Network and PSN Emulation](#2.4.2)
- [Module Loading and HLE](#2.4.3)

Sources: [rpcs3/Emu/Cell/lv2/lv2.cpp](), [rpcs3/Emu/Cell/PPUThread.cpp](), [rpcs3/Emu/Cell/SPUThread.cpp](), [rpcs3/Emu/Cell/lv2/sys_sync.h]()

---

# Page: Virtual File System

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/File.cpp
- Utilities/File.h
- objdump.cpp
- rpcs3/Crypto/ec.cpp
- rpcs3/Crypto/ec.h
- rpcs3/Crypto/key_vault.cpp
- rpcs3/Crypto/key_vault.h
- rpcs3/Crypto/unedat.cpp
- rpcs3/Crypto/unedat.h
- rpcs3/Crypto/unpkg.cpp
- rpcs3/Crypto/unpkg.h
- rpcs3/Crypto/unself.cpp
- rpcs3/Crypto/unself.h
- rpcs3/Crypto/utils.cpp
- rpcs3/Crypto/utils.h
- rpcs3/Emu/Cell/Modules/cellFs.cpp
- rpcs3/Emu/Cell/Modules/cellGame.cpp
- rpcs3/Emu/Cell/Modules/cellGame.h
- rpcs3/Emu/Cell/Modules/cellSaveData.cpp
- rpcs3/Emu/Cell/Modules/cellSysCache.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.h
- rpcs3/Emu/VFS.cpp
- rpcs3/Emu/VFS.h
- rpcs3/Emu/system_utils.cpp
- rpcs3/Emu/system_utils.hpp
- rpcs3/Loader/ELF.h
- rpcs3/Loader/ISO.cpp
- rpcs3/Loader/ISO.h
- rpcs3/Loader/PSF.cpp
- rpcs3/Loader/PSF.h
- rpcs3/Loader/PUP.cpp
- rpcs3/Loader/PUP.h
- rpcs3/Loader/TAR.cpp
- rpcs3/Loader/TAR.h
- rpcs3/Loader/TRP.cpp
- rpcs3/Loader/TRP.h
- rpcs3/rpcs3qt/category.h
- rpcs3/rpcs3qt/localized.cpp
- rpcs3/rpcs3qt/localized.h

</details>



The Virtual File System (VFS) provides path translation between PS3 virtual paths (e.g., `/dev_hdd0/game/...`) and host filesystem paths. It manages mount points for emulated PS3 devices, handles platform-specific filename restrictions, implements the LV2 filesystem interface (`sys_fs`) for guest code, and provides specialized handling for encrypted (EDATA/SDATA) and split files.

---

## Architecture Overview

The VFS operates in three layers: the VFS manager maintains virtual-to-real path mappings, the LV2 filesystem layer implements PS3 system calls, and the host filesystem abstraction provides platform-independent file operations.

**VFS Layer Architecture**

```mermaid
graph TB
    subgraph "Guest Code Layer"
        GAME["PS3 Game Code"]
        SYSCALLS["sys_fs System Calls<br/>sys_fs_open, sys_fs_read, etc."]
    end
    
    subgraph "LV2 Filesystem Layer"
        MOUNT_MAP["lv2_fs_mount_info_map<br/>Mounted Devices Registry"]
        FS_OBJECTS["File System Objects"]
        LV2_FILE["lv2_file<br/>File Descriptors"]
        LV2_DIR["lv2_dir<br/>Directory Handles"]
    end
    
    subgraph "VFS Translation Layer"
        VFS_MGR["vfs_manager<br/>Path Mapping Tree"]
        VFS_DIR["vfs_directory<br/>Tree Nodes"]
        MOUNT_POINTS["Mount Point Definitions<br/>g_mp_sys_dev_hdd0<br/>g_mp_sys_dev_flash<br/>g_mp_sys_dev_bdvd<br/>etc."]
        ESCAPE["Character Escaping<br/>vfs::escape/unescape"]
    end
    
    subgraph "Host FS Abstraction"
        FS_FILE["fs::file<br/>Platform-Independent File"]
        FS_DIR["fs::dir<br/>Directory Enumeration"]
        WINDOWS["windows_file<br/>Windows API"]
        UNIX["unix_file<br/>POSIX API"]
    end
    
    GAME --> SYSCALLS
    SYSCALLS --> MOUNT_MAP
    SYSCALLS --> FS_OBJECTS
    FS_OBJECTS --> LV2_FILE
    FS_OBJECTS --> LV2_DIR
    
    LV2_FILE --> VFS_MGR
    LV2_DIR --> VFS_MGR
    MOUNT_MAP --> MOUNT_POINTS
    
    VFS_MGR --> VFS_DIR
    VFS_MGR --> ESCAPE
    VFS_MGR --> FS_FILE
    VFS_MGR --> FS_DIR
    
    FS_FILE --> WINDOWS
    FS_FILE --> UNIX
    FS_DIR --> WINDOWS
    FS_DIR --> UNIX
```
Sources: [rpcs3/Emu/VFS.cpp:20-35](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:23-34](), [rpcs3/Emu/Cell/lv2/sys_fs.h:148-193](), [Utilities/File.h:102-120]()

---

## VFS Manager and Path Mapping

The `vfs_manager` maintains a tree structure where each node represents a virtual directory. Mount operations traverse this tree to associate virtual paths with real host paths.

**VFS Tree Structure**

```mermaid
graph TB
    subgraph "vfs_manager Structure"
        ROOT["vfs_directory root<br/>path: empty<br/>dirs: map&lt;string, unique_ptr&lt;vfs_directory&gt;&gt;"]
        MUTEX["shared_mutex mutex<br/>Thread-Safe Access"]
    end
    
    subgraph "Virtual Path Tree Example"
        ROOT_NODE["/ (root)<br/>path: /"]
        DEV_HDD0["dev_hdd0<br/>path: /path/to/hdd0"]
        DEV_FLASH["dev_flash<br/>path: /path/to/flash"]
        GAME["game<br/>path: empty (virtual)"]
        TITLE["NPUB12345<br/>path: /path/to/game/dir"]
        HOST_ROOT["host_root<br/>path: / (special)"]
    end
    
    ROOT_NODE --> DEV_HDD0
    ROOT_NODE --> DEV_FLASH
    ROOT_NODE --> HOST_ROOT
    DEV_HDD0 --> GAME
    GAME --> TITLE
    
    ROOT -.contains.-> ROOT_NODE
```
Sources: [rpcs3/Emu/VFS.cpp:20-35]()

### Path Translation Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Mount | `vfs::mount(vpath, path, is_dir)` | Associate virtual path with real path [rpcs3/Emu/VFS.cpp:37-130]() |
| Unmount | `vfs::unmount(vpath)` | Remove virtual path mapping [rpcs3/Emu/VFS.cpp:132-195]() |
| Virtual to Real | `vfs::get(vpath, out_dir, out_path)` | Resolve virtual path to host path [rpcs3/Emu/VFS.cpp:197-280]() |
| Real to Virtual | `vfs::retrieve(path, node, mount_path)` | Convert host path back to virtual path [rpcs3/Emu/VFS.cpp:328-408]() |

Sources: [rpcs3/Emu/VFS.h:12-22](), [rpcs3/Emu/VFS.cpp:37-408]()

---

## Mount Points and Device Emulation

RPCS3 predefines mount points for standard PS3 devices. Each mount point specifies device properties including filesystem type, sector size, and access flags.

**Predefined Mount Points**

```mermaid
graph LR
    subgraph "Linked List of Mount Points"
        ROOT["g_mp_sys_dev_root<br/>/<br/>CELL_FS_ADMINFS"]
        APP_HOME["g_mp_sys_app_home<br/>/app_home<br/>CELL_FS_DUMMYFS"]
        HOST_ROOT["g_mp_sys_host_root<br/>/host_root<br/>CELL_FS_DUMMYFS"]
        FLASH["g_mp_sys_dev_flash<br/>/dev_flash<br/>CELL_FS_FAT"]
        HDD0["g_mp_sys_dev_hdd0<br/>/dev_hdd0<br/>CELL_FS_UFS"]
        HDD1["g_mp_sys_dev_hdd1<br/>/dev_hdd1<br/>CELL_FS_FAT"]
        BDVD["g_mp_sys_dev_bdvd<br/>/dev_bdvd<br/>CELL_FS_ISO9660"]
    end
    
    ROOT -->|next| APP_HOME
    APP_HOME -->|next| HOST_ROOT
    HOST_ROOT -->|next| FLASH
    FLASH -->|next| HDD0
    HDD0 -->|next| HDD1
    HDD1 -->|next| BDVD
```
Sources: [rpcs3/Emu/Cell/lv2/sys_fs.cpp:23-34]()

### Mount Info Map

The `lv2_fs_mount_info_map` tracks active mounts and provides path resolution. It is initialized by scanning the linked list of predefined mount points.

| Method | Purpose |
|--------|---------|
| `lookup` | Finds the `lv2_fs_mount_info` for a given virtual path. [rpcs3/Emu/Cell/lv2/sys_fs.h:216]() |
| `add` | Manually registers a new mount point. [rpcs3/Emu/Cell/lv2/sys_fs.h:211]() |
| `remove` | Unregisters a mount point. [rpcs3/Emu/Cell/lv2/sys_fs.h:215]() |
| `is_device_mounted` | Checks if a specific device name (e.g., `/dev_usb000`) is active. [rpcs3/Emu/Cell/lv2/sys_fs.h:218]() |

Sources: [rpcs3/Emu/Cell/lv2/sys_fs.h:199-224](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:169-215]()

---

## Character Escaping

To ensure compatibility across different host operating systems (Windows vs Unix), the VFS escapes illegal characters in filenames using Unicode full-width equivalents.

**Character Mapping Table**

| PS3 Character | Escaped Form | Reason |
|---------------|--------------|--------|
| `<` | `＜` | Windows Reserved |
| `>` | `＞` | Windows Reserved |
| `:` | `：` | Windows Reserved |
| `"` | `＂` | Windows Reserved |
| `\` | `＼` | Windows Reserved |
| `\|` | `｜` | Windows Reserved |
| `?` | `？` | Windows Reserved |
| `*` | `＊` | Windows Reserved |
| `CON`, `PRN`, `AUX` | `！ON`, `！RN`, `！UX` | Windows Reserved Names |

Sources: [rpcs3/Emu/VFS.cpp:502-561]()

---

## LV2 File System Objects

The LV2 layer manages file and directory handles through `lv2_file` and `lv2_dir` classes, which wrap the lower-level `fs::file` and `fs::dir` abstractions.

```mermaid
classDiagram
    class lv2_fs_object {
        +name: array~char, 0x420~
        +mp: lv2_fs_mount_info&
        +get_path_root_and_trail(path) pair$
    }
    
    class lv2_file {
        +file: fs::file
        +mode: s32
        +flags: s32
        +type: lv2_file_type
        +op_read(buf, size) u64
        +op_write(buf, size) u64
    }
    
    class lv2_dir {
        +entries: vector~dir_entry~
        +pos: u64
        +dir_read() dir_entry*
    }
    
    lv2_fs_object <|-- lv2_file
    lv2_fs_object <|-- lv2_dir
```
Sources: [rpcs3/Emu/Cell/lv2/sys_fs.h:226-300]()

### Encrypted File Handling (EDATA/SDATA)

RPCS3 handles PS3 encrypted files transparently. When a file is opened, the system checks for `EDATA` or `SDATA` headers and applies the appropriate decryption logic via `Crypto/unedat.cpp`.

| Function | Purpose |
|----------|---------|
| `decrypt_block` | Decrypts a specific block of an EDATA/SDATA file using NPD headers. [rpcs3/Crypto/unedat.cpp:161]() |
| `generate_key` | Generates the AES-128-CBC key based on the crypto mode and version. [rpcs3/Crypto/unedat.cpp:17]() |
| `dec_section` | Decrypts metadata sections for compressed or encrypted blocks. [rpcs3/Crypto/unedat.cpp:119]() |

Sources: [rpcs3/Crypto/unedat.cpp:17-161](), [rpcs3/Emu/Cell/lv2/sys_fs.cpp:904-985]()

---

## Game and Save Data Modules

High-level modules like `cellGame` and `cellSaveData` use the VFS to manage game content and user progress.

### Save Data Management

The `cellSaveData` module manages PS3 save games, which include `PARAM.SFO` and `PARAM.PFD` files.

- **Path Resolution**: Saves are typically stored in `/dev_hdd0/home/<userid>/savedata/<titleid>`.
- **Validation**: `check_filename` ensures save filenames comply with PS3 restrictions (8.3 format, no reserved characters). [rpcs3/Emu/Cell/Modules/cellSaveData.cpp:132-215]()
- **Metadata**: `get_save_entries` parses `PARAM.SFO` to retrieve save titles, subtitles, and timestamps. [rpcs3/Emu/Cell/Modules/cellSaveData.cpp:217-263]()

Sources: [rpcs3/Emu/Cell/Modules/cellSaveData.cpp:132-263]()

### Game Data Management

The `cellGame` module handles game installation, patches, and disc-to-HDD caching.

- **Content Permissions**: `content_permission` tracks access rights to game directories. [rpcs3/Emu/Cell/Modules/cellGame.cpp:130-187]()
- **Disc Management**: `disc_change_manager` handles virtual disc ejection and insertion via VFS mount/unmount operations on `/dev_bdvd`. [rpcs3/Emu/Cell/Modules/cellGame.cpp:241-268]()
- **PKG Installation**: `install_pkg` uses `package_reader` to extract and install package data asynchronously. [rpcs3/Emu/system_utils.cpp:71-102]()

Sources: [rpcs3/Emu/Cell/Modules/cellGame.cpp:130-268](), [rpcs3/Emu/system_utils.cpp:71-102]()

---

## Host Filesystem Abstraction

The `fs` namespace provides a platform-independent API for file and directory operations, abstracting Windows `HANDLE` and Unix `int` file descriptors.

| Class | Purpose |
|-------|---------|
| `fs::file` | High-level wrapper for file I/O (read, write, seek, trunc). [Utilities/File.h:102-120]() |
| `fs::dir` | Wrapper for directory enumeration. [Utilities/File.h:138-144]() |
| `fs::device_base` | Interface for virtual devices (e.g., ISO mounters). [Utilities/File.h:156-175]() |
| `fs::file_base` | Virtual base class for platform-specific file implementations. [Utilities/File.h:102]() |

Sources: [Utilities/File.h:13-175](), [Utilities/File.cpp:398-450]()

### File Open Modes

Common open modes used throughout the codebase:
- `fs::read`: Open for reading.
- `fs::write`: Open for writing.
- `fs::create`: Create if not exists.
- `fs::trunc`: Truncate existing file.
- `fs::excl`: Fail if file already exists.

Sources: [Utilities/File.h:26-53]()

---

# Page: Network and PSN Emulation

# Network and PSN Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/OpenAL/CMakeLists.txt
- 3rdparty/curl/CMakeLists.txt
- 3rdparty/curl/libcurl.vcxproj
- 3rdparty/curl/libcurl.vcxproj.filters
- 3rdparty/wolfssl/CMakeLists.txt
- 3rdparty/wolfssl/extra/win32/user_settings.h
- 3rdparty/wolfssl/wolfssl.vcxproj
- CMakePresets.json
- rpcs3/Emu/Cell/Modules/sceNp.cpp
- rpcs3/Emu/Cell/Modules/sceNp.h
- rpcs3/Emu/Cell/Modules/sceNp2.cpp
- rpcs3/Emu/Cell/lv2/sys_net.cpp
- rpcs3/Emu/Cell/lv2/sys_net.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2p.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2p.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2ps.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2ps.h
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_raw.cpp
- rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_raw.h
- rpcs3/Emu/Cell/lv2/sys_net/network_context.cpp
- rpcs3/Emu/Cell/lv2/sys_net/network_context.h
- rpcs3/Emu/Cell/lv2/sys_net/nt_p2p_port.cpp
- rpcs3/Emu/Cell/lv2/sys_net/nt_p2p_port.h
- rpcs3/Emu/Cell/lv2/sys_net/sys_net_helpers.cpp
- rpcs3/Emu/Cell/lv2/sys_net/sys_net_helpers.h
- rpcs3/Emu/NP/ip_address.cpp
- rpcs3/Emu/NP/ip_address.h
- rpcs3/Emu/NP/np_cache.cpp
- rpcs3/Emu/NP/np_cache.h
- rpcs3/Emu/NP/np_handler.cpp
- rpcs3/Emu/NP/np_handler.h
- rpcs3/Emu/NP/np_notifications.cpp
- rpcs3/Emu/NP/np_requests.cpp
- rpcs3/Emu/NP/np_structs_extra.cpp
- rpcs3/Emu/NP/np_structs_extra.h
- rpcs3/Emu/NP/rpcn_client.cpp
- rpcs3/Emu/NP/rpcn_client.h
- rpcs3/Emu/NP/signaling_handler.cpp
- rpcs3/Emu/NP/signaling_handler.h
- rpcs3/Emu/NP/upnp_handler.cpp
- rpcs3/rpcs3qt/rpcn_settings_dialog.cpp
- rpcs3/rpcs3qt/rpcn_settings_dialog.h

</details>



This document describes RPCS3's emulation of PlayStation 3 network features and PlayStation Network (PSN) services. The system provides both simulated offline PSN functionality and online multiplayer through the RPCN (RPCS3 Network) custom server infrastructure, alongside a robust LV2 socket layer for standard networking.

## Purpose and Scope

The network and PSN emulation layer implements:

- **PSN API Modules**: High-level emulation of `sceNp`, `sceNp2`, and related modules that games use for network features. [rpcs3/Emu/Cell/Modules/sceNp.cpp:1-32](), [rpcs3/Emu/Cell/Modules/sceNp2.cpp:1-14]()
- **RPCN Client**: Secure communication with RPCN servers for online services including authentication, matchmaking, leaderboards, and messaging. [rpcs3/Emu/NP/rpcn_client.cpp:1-44]()
- **Signaling Handler**: Peer-to-peer connection establishment for direct gameplay communication via UDP. [rpcs3/Emu/NP/signaling_handler.cpp:1-20]()
- **LV2 Socket Layer**: Implementation of the `sys_net` syscalls supporting native, P2P, and P2PS socket types. [rpcs3/Emu/Cell/lv2/sys_net.cpp:37-43]()
- **Network State Management**: Connection status, user profiles, and session management. [rpcs3/Emu/NP/np_handler.h:96-138]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Game Code"
        GAME["PS3 Game Binary"]
    end
    
    subgraph "PSN API Modules (HLE)"
        SCENP["sceNp.cpp<br/>Basic PSN Functions"]
        SCENP2["sceNp2.cpp<br/>Matching2/Modern APIs"]
        SYSNET["sys_net.cpp<br/>LV2 Socket Layer"]
    end
    
    subgraph "Core Network Handler"
        NPH["np::np_handler<br/>Central Coordinator"]
        NPCACHE["np_cache<br/>Room/Member Cache"]
        NPMEM["np_allocator<br/>Memory Management"]
    end
    
    subgraph "Online Services"
        RPCN["rpcn::rpcn_client<br/>Server Communication"]
        RPCN_READER["rpcn_reader_thread"]
        RPCN_WRITER["rpcn_writer_thread"]
    end
    
    subgraph "Peer-to-Peer"
        SIGH["signaling_handler<br/>P2P Connections"]
        UPNP["upnp_handler<br/>Port Forwarding"]
    end
    
    subgraph "LV2 Sockets"
        SO_NAT["lv2_socket_native"]
        SO_P2P["lv2_socket_p2p"]
        SO_P2PS["lv2_socket_p2ps"]
    end
    
    GAME --> SCENP
    GAME --> SCENP2
    GAME --> SYSNET
    
    SCENP --> NPH
    SCENP2 --> NPH
    SYSNET --> SO_NAT
    SYSNET --> SO_P2P
    SYSNET --> SO_P2PS
    
    NPH --> RPCN
    NPH --> SIGH
    NPH --> NPCACHE
    
    RPCN --> RPCN_READER
    RPCN --> RPCN_WRITER
    
    SIGH --> UPNP
    SO_P2P --> SIGH
```

**Sources:** [rpcs3/Emu/NP/np_handler.h:21-40](), [rpcs3/Emu/NP/rpcn_client.h:234-235](), [rpcs3/Emu/Cell/lv2/sys_net.cpp:37-43](), [rpcs3/Emu/NP/signaling_handler.h:1-15]()

## RPCN Client Architecture

### Connection Management

The `rpcn_client` class maintains a persistent SSL/TLS connection to RPCN servers using WolfSSL. [rpcs3/Emu/NP/rpcn_client.h:35-38](). It manages its lifecycle through dedicated threads:

| Thread | Purpose | Entry Point |
|--------|---------|-------------|
| `thread_rpcn` | Main state machine and UDP signaling | `rpcn_thread()` [rpcs3/Emu/NP/rpcn_client.cpp:520-610]() |
| `thread_rpcn_reader` | Asynchronous packet reception | `rpcn_reader_thread()` [rpcs3/Emu/NP/rpcn_client.cpp:355-435]() |
| `thread_rpcn_writer` | Asynchronous packet transmission | `rpcn_writer_thread()` [rpcs3/Emu/NP/rpcn_client.cpp:437-518]() |

**Sources:** [rpcs3/Emu/NP/rpcn_client.h:234-236](), [rpcs3/Emu/NP/rpcn_client.cpp:322-353]()

### Authentication and Security

Authentication involves a custom PBKDF2 derivation of the user's password. [rpcs3/rpcs3qt/rpcn_settings_dialog.cpp:61-77](). The client sends the NPID and derived hash to the server during the `Login` command phase. [rpcs3/Emu/NP/rpcn_client.cpp:2183-2250]().

- **Protocol Version**: Current RPCN protocol is version 30. [rpcs3/Emu/NP/rpcn_client.h:40]()
- **Encryption**: All communication is wrapped in TLS via WolfSSL. [rpcs3/Emu/NP/rpcn_client.cpp:2110-2181]()

## LV2 Socket Layer

The `sys_net` module provides the kernel-level socket implementation for the PS3's networking stack. It supports several specialized socket types through the `lv2_socket` base class. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket.h:1-20]()

### Socket Types

| Class | Type | Description |
|-------|------|-------------|
| `lv2_socket_native` | `SYS_NET_SOCK_STREAM`/`DGRAM` | Standard TCP/UDP using host OS sockets. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:17-20]() |
| `lv2_socket_p2p` | `SYS_NET_SOCK_DGRAM_P2P` | Peer-to-peer UDP sockets that utilize the signaling handler. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2p.cpp:1-30]() |
| `lv2_socket_p2ps` | `SYS_NET_SOCK_STREAM_P2P` | Peer-to-peer stream sockets (TCP-like over UDP signaling). [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_p2ps.cpp:1-30]() |
| `lv2_socket_raw` | `SYS_NET_SOCK_RAW` | Raw socket access (limited support). [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_raw.cpp:1-20]() |

**Sources:** [rpcs3/Emu/Cell/lv2/sys_net.cpp:104-120](), [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.h:1-30]()

### Native Socket Implementation

`lv2_socket_native` maps PS3 socket calls directly to host OS calls (`::socket`, `::bind`, `::connect`, `::send`, `::recv`). [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:65-88](). It handles address translation between the PS3's `sys_net_sockaddr` and the host's `sockaddr_in`. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:128-130]()

**DNS Hooking**: Native sockets check for connections to port 53 (DNS) and redirect them through the `dnshook` class to allow RPCS3 to intercept and resolve custom RPCN addresses. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:230-236]()

## PSN Module Implementation (sceNp)

### Ticket and DRM Management

The `sceNp` module handles PSN tickets used for authentication and content entitlement. The `np::ticket` class parses the binary ticket data provided by the server or local storage. [rpcs3/Emu/NP/np_handler.cpp:113-117]()

- **Parsing**: Tickets are parsed into a tree of `ticket_data` nodes. [rpcs3/Emu/NP/np_handler.cpp:261-283]()
- **Parameter Extraction**: `ticket::get_value` extracts specific fields like `SCE_NP_TICKET_PARAM_SUBJECT_ACCOUNT_ID`, `SCE_NP_TICKET_PARAM_SERVICE_ID`, and `SCE_NP_TICKET_PARAM_ISSUED_DATE`. [rpcs3/Emu/NP/np_handler.cpp:134-240]()

**Sources:** [rpcs3/Emu/NP/np_handler.h:42-87](), [rpcs3/Emu/Cell/Modules/sceNp.cpp:34-37]()

### Matching2 (sceNp2)

`sceNp2` implements the `Matching2` API, the modern PS3 matchmaking system. It relies on `np_handler` to perform asynchronous requests to RPCN. [rpcs3/Emu/NP/np_requests.cpp:25-41]()

**Key Matching2 Functions:**
- `create_join_room`: Requests the creation of a new room on the RPCN server. [rpcs3/Emu/NP/np_requests.cpp:161-177]()
- `search_room`: Queries the server for rooms matching specific attributes. [rpcs3/Emu/NP/np_requests.cpp:246-313]()
- `get_world_list`: Retrieves available game "worlds" from the server. [rpcs3/Emu/NP/np_requests.cpp:111-122]()

**Sources:** [rpcs3/Emu/Cell/Modules/sceNp2.cpp:17-137](), [rpcs3/Emu/NP/np_handler.h:168-185]()

## Peer-to-Peer Signaling

The `signaling_handler` facilitates direct connections between players, bypassing the main server for gameplay data. [rpcs3/Emu/NP/signaling_handler.cpp:42-44]()

### Signaling Handshake

```mermaid
sequenceDiagram
    participant A as Initiator (np::signaling_handler)
    participant B as Receiver (np::signaling_handler)
    
    Note over A,B: P2P Signaling via RPCN Server
    A->>B: signal_connect [rpcs3/Emu/NP/signaling_handler.cpp:262]
    B-->>A: signal_connect_ack
    A->>B: signal_confirm [rpcs3/Emu/NP/signaling_handler.cpp:234]
    
    Note over A,B: Connection ACTIVE
    loop Maintenance
        A->>B: signal_ping [rpcs3/Emu/NP/signaling_handler.cpp:28]
        B-->>A: signal_pong
    end
```

**Sources:** [rpcs3/Emu/NP/signaling_handler.cpp:21-40](), [rpcs3/Emu/NP/signaling_handler.cpp:234-260]()

### NAT Traversal and UPnP

To improve P2P success rates, RPCS3 uses `upnp_handler` to automatically forward the signaling port (default 3658) on compatible routers. [rpcs3/Emu/Cell/lv2/sys_net/lv2_socket_native.cpp:193-194](). The signaling handler also validates incoming packets against a `SIGNALING_SIGNATURE` to ensure protocol compatibility. [rpcs3/Emu/NP/signaling_handler.cpp:200-206]()

## NP Context and Cache Management

The system maintains local state to minimize latency and provide consistent IDs to the game.

- **np_contexts**: Manages `SceNpMatching2ContextId` and `SceNpSignalingContextId` mapping. [rpcs3/Emu/NP/np_contexts.cpp:1-50]()
- **np_cache**: Stores information about rooms and members discovered during matchmaking. [rpcs3/Emu/NP/np_cache.cpp:1-40]()
- **np_allocator**: A specialized memory manager for NP structures using a pool provided by the game during `sceNpInit`. [rpcs3/Emu/NP/np_handler.cpp:126-127]()

**Sources:** [rpcs3/Emu/NP/np_handler.h:13-18](), [rpcs3/Emu/Cell/Modules/sceNp.cpp:577-630]()

---

# Page: Module Loading and HLE

# Module Loading and HLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Cell/Modules/cellAdec.cpp
- rpcs3/Emu/Cell/Modules/cellAdec.h
- rpcs3/Emu/Cell/Modules/cellAtracXdec.cpp
- rpcs3/Emu/Cell/Modules/cellAtracXdec.h
- rpcs3/Emu/Cell/Modules/cellRec.cpp
- rpcs3/Emu/Cell/Modules/cellRec.h
- rpcs3/Emu/Cell/Modules/cellSysutil.cpp
- rpcs3/Emu/Cell/Modules/cellSysutil.h
- rpcs3/Emu/Cell/Modules/cellSysutilAvc2.cpp
- rpcs3/Emu/Cell/Modules/cellSysutilAvc2.h
- rpcs3/Emu/Cell/Modules/cellSysutilMisc.cpp
- rpcs3/Emu/Cell/Modules/cellVdec.cpp
- rpcs3/Emu/Cell/Modules/cellVdec.h
- rpcs3/Emu/Cell/Modules/sys_lwcond_.cpp
- rpcs3/Emu/Cell/Modules/sys_lwmutex_.cpp
- rpcs3/Emu/Cell/Modules/sys_prx_.cpp
- rpcs3/Emu/Cell/PPUAnalyser.cpp
- rpcs3/Emu/Cell/PPUAnalyser.h
- rpcs3/Emu/Cell/PPUInterpreter.h
- rpcs3/Emu/Cell/PPUModule.cpp
- rpcs3/Emu/Cell/PPUModule.h
- rpcs3/Emu/Cell/PPUOpcodes.h
- rpcs3/Emu/Cell/SPUAnalyser.cpp
- rpcs3/Emu/Cell/SPUAnalyser.h
- rpcs3/Emu/Cell/SPUOpcodes.h
- rpcs3/Emu/Cell/lv2/sys_lwcond.h
- rpcs3/Emu/Cell/lv2/sys_memory.cpp
- rpcs3/Emu/Cell/lv2/sys_memory.h
- rpcs3/Emu/Cell/lv2/sys_mmapper.cpp
- rpcs3/Emu/Cell/lv2/sys_mmapper.h
- rpcs3/Emu/Cell/lv2/sys_overlay.cpp
- rpcs3/Emu/Cell/lv2/sys_prx.cpp
- rpcs3/Emu/Cell/lv2/sys_prx.h
- rpcs3/Emu/Cell/lv2/sys_vm.cpp
- rpcs3/Emu/Io/recording_config.h
- rpcs3/rpcs3qt/gui_game_info.h
- rpcs3/rpcs3qt/recording_settings_dialog.cpp
- rpcs3/util/media_utils.cpp
- rpcs3/util/media_utils.h
- rpcs3/util/video_provider.cpp
- rpcs3/util/video_provider.h
- rpcs3/util/video_sink.h

</details>



This document describes how RPCS3 loads executable modules (PPU and SPU programs) and implements High-Level Emulation (HLE) of PS3 system libraries. Module loading encompasses the parsing and initialization of SELF/ELF executables, PRX dynamic libraries, and SPU images. HLE provides implementations of system modules and libraries that games call, emulating their behavior without executing the original PS3 firmware code.

For information about PPU and SPU thread execution after loading, see [2.2](). For details on the virtual filesystem that modules are loaded from, see [2.4.1]().

---

## Module Types and Formats

RPCS3 handles several types of executable modules for the PS3's Cell architecture:

| Module Type | Target | Format | Description |
|-------------|--------|--------|-------------|
| EBOOT.BIN | PPU | SELF/ELF | Main executable for games and applications |
| PRX | PPU | SELF/ELF | Dynamically loaded libraries (shared objects) |
| Overlay | PPU | SELF/ELF | Memory-mapped code segments loaded on demand |
| SPU Image | SPU | SELF/ELF | SPU local store executable programs |

All formats are based on the ELF (Executable and Linkable Format) structure, potentially wrapped in SELF (Signed ELF) containers that include encryption and signature data. RPCS3 decrypts SELF files before loading them as standard ELF using `unself` utilities.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_prx.cpp:8-10](), [rpcs3/Emu/Cell/PPUModule.cpp:8-10]()

---

## PPU Module Loading Architecture

### Module Loading Pipeline

```mermaid
graph TD
    FILE["File System<br/>(EBOOT.BIN, .sprx, .self)"]
    DECRYPT["unself.h<br/>decrypt_self()"]
    ELF["ELF Parser<br/>ppu_module<lv2_obj>"]
    
    LOAD_EXEC["ppu_load_exec()"]
    LOAD_PRX["ppu_load_prx()"]
    LOAD_OVERLAY["ppu_load_overlay()"]
    
    INIT["ppu_initialize()<br/>Segment Allocation"]
    ANALYSE["PPUAnalyser.cpp<br/>ppu_module::analyse()"]
    
    REGISTER["ppu_register_range()<br/>Mark Executable"]
    REGISTER_FUNC["ppu_register_function_at()"]
    
    IDM["idm<br/>ID Manager"]
    
    FILE --> DECRYPT
    DECRYPT --> ELF
    
    ELF --> LOAD_EXEC
    ELF --> LOAD_PRX
    ELF --> LOAD_OVERLAY
    
    LOAD_EXEC --> INIT
    LOAD_PRX --> INIT
    LOAD_OVERLAY --> INIT
    
    INIT --> ANALYSE
    ANALYSE --> REGISTER
    REGISTER --> REGISTER_FUNC
    
    LOAD_PRX --> IDM
    LOAD_OVERLAY --> IDM
```

PPU modules are represented by the `ppu_module<Type>` template, which tracks segments, relocations, and functions. The `PPUAnalyser` performs static analysis to identify function boundaries and basic blocks.

**Sources:** [rpcs3/Emu/Cell/PPUAnalyser.h:115-150](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:22-25]()

### Module Segment Registration

The `ppu_module` class manages memory segments through `ppu_segment` structures. It provides `get_ptr()` and `get_ref()` methods to access data within these segments while respecting endianness via `to_be_t`.

```mermaid
graph LR
    INPUT["ppu_module::get_ptr(addr)"]
    LOOKUP["addr_to_seg_index.upper_bound()"]
    VALIDATE["Check seg.size & alignment"]
    RESULT["reinterpret_cast<to_be_t<T>*>"]
    
    INPUT --> LOOKUP
    LOOKUP --> VALIDATE
    VALIDATE --> RESULT
```

**Sources:** [rpcs3/Emu/Cell/PPUAnalyser.h:203-252](), [rpcs3/Emu/Cell/PPUModule.cpp:136-143]()

---

## HLE System Module Architecture

### Static Module Management

RPCS3 uses a static registration system for HLE modules. The `ppu_module_manager` maintains a map of `ppu_static_module` instances. Each module (e.g., `cellVdec`, `cellAudio`) registers its functions and variables using unique FNIDs/VNIDs. Symbols are identified using a SHA-1 based ID generation algorithm.

**Sources:** [rpcs3/Emu/Cell/PPUModule.cpp:42-48](), [rpcs3/Emu/Cell/PPUModule.cpp:56-73](), [rpcs3/Emu/Cell/PPUModule.cpp:93-115]()

### Media Codec Modules (HLE)

RPCS3 provides high-level implementations for complex media processing modules using native libraries like FFmpeg (libavcodec).

#### Video Decoding (cellVdec)
The `cellVdec` module emulates the PS3 video decoder. It manages a `vdec_context` which encapsulates an FFmpeg `AVCodecContext`. Decoding follows a sequence state machine: `closed`, `dormant`, `ready`, `ending`, and `resetting`. Commands are sent via an `lf_queue<vdec_cmd>` and decoded frames are stored in an `out_queue`.

**Sources:** [rpcs3/Emu/Cell/Modules/cellVdec.cpp:84-92](), [rpcs3/Emu/Cell/Modules/cellVdec.cpp:181-220](), [rpcs3/Emu/Cell/Modules/cellVdec.cpp:225-280]()

#### Audio Decoding (cellAdec)
The `cellAdec` module provides HLE for various audio codecs (AC3, ATRAC3, MPEG, etc.). It defines `CellAdecCoreOps` structures that map to specific decoder implementations.

**Sources:** [rpcs3/Emu/Cell/Modules/cellAdec.cpp:16-38](), [rpcs3/Emu/Cell/Modules/cellAdec.h]()

#### Media Recording (cellRec)
The `cellRec` module provides functionality for capturing game video and audio. It uses a `rec_video_sink` to pipe emulated frames and samples into an encoder, typically running at a fixed 30 FPS.

**Sources:** [rpcs3/Emu/Cell/Modules/cellRec.cpp:159-168](), [rpcs3/Emu/Cell/Modules/cellRec.cpp:234-250]()

---

## Memory Mapping and Syscalls

### Memory Mapper (sys_mmapper)
The `sys_mmapper` module provides syscalls for managing large memory regions and shared memory. It interacts with the `lv2_memory` object, which tracks allocations against `lv2_memory_container` limits.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_mmapper.cpp:32-41](), [rpcs3/Emu/Cell/lv2/sys_mmapper.cpp:130-174]()

### Memory Allocation (sys_memory)
Standard memory allocation syscalls like `sys_memory_allocate` manage PPU user memory. RPCS3 uses `sys_memory_address_table` to track which memory container owns specific 64KB pages.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_memory.cpp:67-70](), [rpcs3/Emu/Cell/lv2/sys_memory.cpp:111-160]()

---

## Syscall and Callback Dispatch

### Sysutil Callback Manager
The `sysutil_cb_manager` handles system-level callbacks such as those for the XMB/Home Menu (`CELL_SYSUTIL_SYSTEM_MENU_OPEN`).

| Function | Purpose |
|----------|---------|
| `sysutil_register_cb` | Registers a C++ lambda to be executed as a PPU callback |
| `sysutil_send_system_cmd` | Enqueues a system event (e.g., `DRAWING_BEGIN`) to the callback queue |
| `sysutil_register_cb_with_id` | Specialized registration for sub-modules like `cellSysutilAvc2` |

**Sources:** [rpcs3/Emu/Cell/Modules/cellSysutil.cpp:64-122](), [rpcs3/Emu/Cell/Modules/cellSysutil.cpp:160-204](), [rpcs3/Emu/Cell/Modules/cellSysutilAvc2.cpp:119-152]()

### PRX Module Loading Control
RPCS3 allows users to choose between HLE (High-Level Emulation) and LLE (Low-Level Emulation) for specific system PRXs. The `g_prx_list` in `sys_prx.cpp` defines the default behavior for firmware modules.

**Sources:** [rpcs3/Emu/Cell/lv2/sys_prx.cpp:31-176](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:206-223]()

---

## Relationship to Other Systems

- **Memory Management ([2.5]())**: Modules use `vm::ptr` and `vm::gvar` for shared memory access between the emulator and emulated PPU.
- **PPU Threading ([2.2.1]())**: HLE modules often spawn internal PPU threads (e.g., in `cellVdec` or `cellAudio`) to handle asynchronous tasks.
- **VFS ([2.4.1]())**: PRX modules are located and loaded via the `vfs::get()` interface.

**Sources:** [rpcs3/Emu/Cell/Modules/cellVdec.cpp:213](), [rpcs3/Emu/Cell/lv2/sys_prx.cpp:202]()

---

# Page: Memory and Thread Synchronization

# Memory and Thread Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/pine/pine_server.h
- Utilities/BitField.h
- Utilities/Config.cpp
- Utilities/Config.h
- Utilities/JIT.h
- Utilities/JITASM.cpp
- Utilities/JITLLVM.cpp
- Utilities/StrFmt.cpp
- Utilities/StrFmt.h
- Utilities/StrUtil.h
- Utilities/address_range.h
- Utilities/bit_set.h
- Utilities/geometry.h
- Utilities/lockless.h
- Utilities/sync.h
- rpcs3/Emu/Cell/Modules/cellSpurs.cpp
- rpcs3/Emu/Cell/Modules/cellSpurs.h
- rpcs3/Emu/Cell/Modules/cellSpursSpu.cpp
- rpcs3/Emu/IPC_config.h
- rpcs3/Emu/Memory/vm.cpp
- rpcs3/Emu/Memory/vm_locking.h
- rpcs3/Emu/Memory/vm_ptr.h
- rpcs3/Emu/Memory/vm_reservation.h
- rpcs3/Emu/Memory/vm_var.h
- rpcs3/Emu/RSX/Common/BufferUtils.cpp
- rpcs3/Emu/RSX/Common/BufferUtils.h
- rpcs3/Emu/RSX/Common/texture_cache.cpp
- rpcs3/Emu/RSX/NV47/HW/nv308a.cpp
- rpcs3/Emu/RSX/RSXFIFO.cpp
- rpcs3/Emu/RSX/RSXFIFO.h
- rpcs3/Emu/RSX/RSXZCULL.cpp
- rpcs3/Emu/RSX/RSXZCULL.h
- rpcs3/Emu/RSX/VK/VKQueryPool.cpp
- rpcs3/Emu/RSX/VK/VKQueryPool.h
- rpcs3/stdafx.cpp
- rpcs3/tests/packages.config
- rpcs3/tests/test.cpp
- rpcs3/tests/test_address_range.cpp
- rpcs3/tests/test_fmt.cpp
- rpcs3/tests/test_spu_analyser.cpp
- rpcs3/util/atomic.cpp
- rpcs3/util/atomic.hpp
- rpcs3/util/endian.hpp
- rpcs3/util/shared_ptr.hpp
- rpcs3/util/typeindices.hpp
- rpcs3/util/types.hpp
- rpcs3/util/v128.hpp
- rpcs3/util/vm.hpp
- rpcs3/util/vm_native.cpp

</details>



This page documents the foundational threading infrastructure and virtual memory management system in RPCS3. These subsystems are responsible for emulating the PlayStation 3's heterogeneous architecture (Cell Broadband Engine) on modern host operating systems, handling atomic operations, memory protection, and complex thread synchronization.

## Threading Infrastructure

RPCS3 provides a custom threading abstraction layer built upon native OS threads to support the specific requirements of emulating PPU, SPU, and RSX threads.

### Core Thread Classes

The threading model is centered around three primary entities: `thread_base`, `named_thread`, and `thread_ctrl`.

```mermaid
classDiagram
    class thread_base {
        <<Abstract>>
        -atomic_t~u64~ m_thread
        -atomic_ptr~string~ m_tname
        -atomic_ptr~thread_future~ m_taskq
        +join(bool dtor) bool
        +notify() void
        +get_native_id() u64
        #start() void
    }
    class named_thread~Context~ {
        -Context m_ctx
        +operator->() Context*
    }
    class thread_ctrl {
        <<Static>>
        +state() thread_state
        +wait_for(u64 usec) void
        +wait_on_custom(Func setter) void
        +yield() void
    }
    thread_base <|-- named_thread
    thread_ctrl ..> thread_base : Manages TLS context
```
Sources: [rpcs3/Utilities/Thread.h:119-196](), [rpcs3/Utilities/Thread.h:199-310]()

- **`thread_base`**: The low-level wrapper for native thread handles. It manages the thread lifecycle, name registration for debuggers, and a task queue (`m_taskq`) for executing asynchronous work on the thread's context. [rpcs3/Utilities/Thread.h:134-167]()
- **`named_thread<Context>`**: A template that associates a thread with a specific execution context (like `ppu_thread` or `spu_thread`). It handles the trampoline logic required to start the thread and enter the context's entry point. [rpcs3/Utilities/Thread.h:633-650]()
- **`thread_ctrl`**: A static utility class providing control over the *current* thread via Thread Local Storage (TLS). It manages thread states such as `waits`, `pauses`, and `yields`. [rpcs3/Utilities/Thread.h:199-210]()

### Thread States and Synchronization

Threads transition through several states defined in `thread_state`. Synchronization is often handled via `atomic_wait` lists, allowing a thread to sleep until one of multiple atomic variables changes.

| State | Description |
| :--- | :--- |
| `created` | Initial state before execution. |
| `aborting` | Thread has been requested to stop. |
| `finished` | Execution completed successfully. |
| `destroying_context` | Internal state for resource cleanup. |

Sources: [rpcs3/Utilities/Thread.h:27-35](), [rpcs3/util/atomic.hpp:141-160]()

## Virtual Memory Management (`vm` namespace)

RPCS3 emulates the PS3's 32-bit virtual address space by mapping it into the host's 64-bit address space using a base pointer (`g_base_addr`).

### Memory Layout and Mirrors

To support features like fast memory access and executable code generation, RPCS3 maintains several mirrors of the emulated RAM.

```mermaid
graph TD
    subgraph "Host 64-bit Address Space"
        Base["g_base_addr (0x2_0000_0000)"]
        Sudo["g_sudo_addr (+4GiB)"]
        Exec["g_exec_addr (+8GiB)"]
        Hook["g_hook_addr (+20GiB)"]
    end

    Base -->|Mirror| Sudo
    Sudo -->|JIT Code| Exec
    
    linkStyle 0 stroke-dasharray: 5 5
    linkStyle 1 stroke-dasharray: 5 5
```
Sources: [rpcs3/Emu/Memory/vm.cpp:43-55]()

- **`g_base_addr`**: The primary 4GiB range where PS3 virtual addresses are mapped. [rpcs3/Emu/Memory/vm.cpp:43]()
- **`g_sudo_addr`**: An unprotected mirror used by the emulator core to bypass emulated page protections (read/write/execute). [rpcs3/Emu/Memory/vm.cpp:46]()
- **`g_exec_addr`**: A specialized region for JIT-compiled code, allowing for distinct RX (Read-Execute) permissions. [rpcs3/Emu/Memory/vm.cpp:49]()

### Native Memory Reservation

Memory is reserved using `utils::memory_reserve`, which abstracts OS-specific calls like `VirtualAlloc` (Windows) or `mmap` (Linux/macOS).

- **Windows**: Uses `VirtualAlloc2` with `MEM_RESERVE_PLACEHOLDER` if Win10 APIs are available. [rpcs3/util/vm_native.cpp:228-239]()
- **Linux/POSIX**: Uses `mmap` with `MAP_NORESERVE`. [rpcs3/util/vm_native.cpp:265]()

Sources: [rpcs3/util/vm_native.cpp:225-276]()

## Atomic Operations and Reservations

PS3 hardware uses "Load-Link/Store-Conditional" (LL/SC) semantics for atomics. RPCS3 emulates this using a global reservation table.

### The Reservation Table

`g_reservations` is a bitmask/timestamp table used to track memory reservations. When a PPU thread performs a `lwarx` (Load Word and Reserve Indexed), it registers a reservation for that address. [rpcs3/Emu/Memory/vm.cpp:61-62]()

- **`try_reservation_update(addr)`**: Attempts to update the reservation timestamp. It returns false if a unique lock is held. [rpcs3/Emu/Memory/vm.cpp:89-96]()
- **`reservation_update(addr)`**: Invalidates existing reservations for an address, usually called during a store operation. This notifies all threads waiting on that reservation via `reservation_notifier_notify`. [rpcs3/Emu/Memory/vm.cpp:98-128]()

## Memory Locking and Synchronization

RPCS3 implements a multi-tier locking system to handle concurrent memory access from PPU, SPU, and RSX threads.

### Passive and Range Locking

- **Passive Locking**: CPU threads register themselves in `g_locks` using `_register_lock`. This allows the system to track which threads are currently performing memory operations. [rpcs3/Emu/Memory/vm.cpp:130-142]()
- **Range Locking**: Used to protect specific memory ranges during complex operations (e.g., RSX texture uploads). `range_lock_internal` manages `g_range_lock_set`, ensuring no other thread is writing to the region. [rpcs3/Emu/Memory/vm.cpp:169-275]()

### Writer Locks

The `writer_lock` structure is a RAII guard used when the emulator needs to modify memory mappings or protections exclusively.

```mermaid
sequenceDiagram
    participant T as Thread
    participant WL as writer_lock
    participant GL as g_range_lock_bits
    
    T->>WL: Construct(addr, size)
    WL->>GL: Set exclusive bit (MSB)
    Note over GL: Blocks new range_locks
    WL->>T: Lock Acquired
    T->>T: Modify vm::g_pages
    T->>WL: Destruct
    WL->>GL: Clear exclusive bit
```
Sources: [rpcs3/Emu/Memory/vm_locking.h:92-101](), [rpcs3/Emu/Memory/vm.cpp:144-164]()

## Atomic Wait Engine

The `atomic_wait_engine` provides the low-level synchronization primitive used by `atomic_t<T>::wait()`.

- **Futex/Keyed Events**: On Linux, it uses `FUTEX_WAIT_PRIVATE`. On Windows, it uses `NtWaitForAlertByThreadId` or `NtWaitForKeyedEvent`. [rpcs3/util/atomic.cpp:291-310]()
- **`cond_handle`**: A "fat semaphore" structure that wraps platform-specific condition variables and mutexes into a unified interface for the atomic wait list. [rpcs3/util/atomic.cpp:163-212]()

### Synchronization Primitive Mapping

| System Name | Code Entity | File |
| :--- | :--- | :--- |
| Atomic Wait Engine | `atomic_wait_engine` | [rpcs3/util/atomic.hpp:246]() |
| Reservation Notifier | `reservation_notifier_notify` | [rpcs3/Emu/Memory/vm.cpp:117]() |
| Virtual Memory Base | `vm::g_base_addr` | [rpcs3/Emu/Memory/vm.cpp:43]() |
| Range Lock Set | `vm::g_range_lock_set` | [rpcs3/Emu/Memory/vm.cpp:84]() |

Sources: [rpcs3/util/atomic.cpp:163-330](), [rpcs3/util/atomic.hpp:246-260](), [rpcs3/Emu/Memory/vm.cpp:43-128]()

---

# Page: User Interface and Application Layer

# User Interface and Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main_application.cpp
- rpcs3/rpcs3qt/game_list_base.cpp
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/rpcs3qt/movie_item.cpp
- rpcs3/rpcs3qt/movie_item.h
- rpcs3/rpcs3qt/qt_utils.cpp
- rpcs3/rpcs3qt/qt_utils.h
- rpcs3/rpcs3qt/savestate_manager_dialog.cpp
- rpcs3/rpcs3qt/savestate_manager_dialog.h

</details>



This document describes RPCS3's Qt-based graphical user interface architecture, covering the application initialization, main window management, game list display, and user interaction patterns. For details on configuration dialogs and settings persistence, see [Configuration System](#3.2). For input device handling and shortcuts, see [Input Handling](#3.3).

The UI layer is implemented entirely in Qt5/Qt6 and provides both graphical (`gui_application`) and headless (`headless_application`) operation modes. It interfaces with the emulator core through the `EmuCallbacks` system, maintaining separation between UI and emulation logic.

## Application Architecture

RPCS3 provides two application modes that share a common base class but differ in their UI capabilities:

**Application Hierarchy and Ownership**

```mermaid
graph TD
    QApp["QApplication<br/>(Qt Base)"]
    QCoreApp["QCoreApplication<br/>(Qt Base)"]
    
    MainApp["main_application<br/>(Common Base)"]
    
    GuiApp["gui_application<br/>Qt GUI Mode"]
    HeadlessApp["headless_application<br/>Headless Mode"]
    
    QApp --> GuiApp
    QCoreApp --> HeadlessApp
    MainApp --> GuiApp
    MainApp --> HeadlessApp
    
    GuiApp --> |"creates"| MainWin["main_window"]
    GuiApp --> |"manages"| GameWin["gs_frame<br/>(Game Window)"]
    GuiApp --> |"owns"| GuiSettings["gui_settings"]
    GuiApp --> |"owns"| EmuSettings["emu_settings"]
    
    MainWin --> |"contains"| GameList["game_list_frame"]
    MainWin --> |"contains"| LogFrame["log_frame"]
    MainWin --> |"contains"| Debugger["debugger_frame"]
```

**Sources:** [rpcs3/rpcs3qt/gui_application.h:37-155](), [rpcs3/headless_application.cpp:19-201](), [rpcs3/main_application.cpp:1-520]()

### Application Entry Points

The application initialization follows a strict sequence:

| Step | Component | Responsibility |
|------|-----------|---------------|
| 1 | `main()` | Parse command line, create application instance |
| 2 | `gui_application::Init()` | Initialize settings, create main window [rpcs3/rpcs3qt/gui_application.cpp:94-220]() |
| 3 | `InitializeEmulator()` | Set user, mount VFS, initialize emulator [rpcs3/main_application.cpp:95-108]() |
| 4 | `InitializeCallbacks()` | Connect emulator to UI callbacks [rpcs3/main_application.cpp:133-290]() |
| 5 | `main_window::Init()` | Setup UI, create docks, refresh game list [rpcs3/rpcs3qt/main_window.cpp:197-283]() |

**Application Initialization Sequence**

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as gui_application
    participant Emu as Emulator
    participant MainWin as main_window
    participant GameList as game_list_frame
    
    Main->>App: new gui_application(argc, argv)
    Main->>App: Init()
    
    App->>App: Load m_gui_settings
    App->>App: Load m_emu_settings
    App->>App: InitializeEmulator(user, show_gui)
    
    App->>Emu: SetUsr(user)
    App->>Emu: Init()
    Note over Emu: Mount VFS<br/>Create directories
    
    App->>MainWin: new main_window(settings)
    App->>App: InitializeCallbacks()
    Note over App: Setup EmuCallbacks
    
    App->>MainWin: Init()
    MainWin->>MainWin: CreateActions()
    MainWin->>MainWin: CreateDockWindows()
    MainWin->>GameList: Refresh(from_drive=true)
    
    MainWin->>Main: show()
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:94-220](), [rpcs3/main_application.cpp:63-73](), [rpcs3/rpcs3qt/main_window.cpp:193-283]()

### Callback System

The UI communicates with the emulator core through the `EmuCallbacks` structure, which contains function pointers for bidirectional communication:

```mermaid
graph LR
    subgraph "Emulator Core"
        System["Emulator/System"]
    end
    
    subgraph "EmuCallbacks Structure"
        OnRun["on_run()"]
        OnStop["on_stop()"]
        OnPause["on_pause()"]
        CallMain["call_from_main_thread()"]
        GetGsFrame["get_gs_frame()"]
        InitHandlers["init_kb_handler()<br/>init_mouse_handler()<br/>init_pad_handler()"]
        GetDialogs["get_msg_dialog()<br/>get_osk_dialog()<br/>get_save_dialog()"]
    end
    
    subgraph "GUI Application"
        GuiApp["gui_application"]
        MainWin["main_window"]
        Dialogs["Dialog Implementations"]
    end
    
    System -->|calls| OnRun
    System -->|calls| OnStop
    System -->|calls| CallMain
    System -->|calls| GetGsFrame
    
    OnRun -->|emits| GuiApp
    OnStop -->|emits| GuiApp
    CallMain -->|queues| GuiApp
    GetGsFrame -->|returns| GuiApp
    
    GuiApp -->|signals| MainWin
    GuiApp -->|creates| Dialogs
```

**Sources:** [rpcs3/Emu/System.h:68-117](), [rpcs3/rpcs3qt/gui_application.cpp:432-480](), [rpcs3/main_application.cpp:98-290]()

Key callbacks include:

- **State Notifications**: `on_run()`, `on_pause()`, `on_resume()`, `on_stop()`, `on_ready()` notify the UI of emulation state changes [rpcs3/Emu/System.h:71-76]()
- **Thread Marshalling**: `call_from_main_thread()` safely executes UI operations from emulator threads [rpcs3/Emu/System.h:71]()
- **Component Factories**: `get_gs_frame()`, `get_msg_dialog()`, `get_osk_dialog()` create UI components on demand [rpcs3/Emu/System.h:90-97]()
- **Input Initialization**: `init_kb_handler()`, `init_mouse_handler()`, `init_pad_handler()` setup input devices [rpcs3/Emu/System.h:84-86]()
- **Localization**: `get_localized_string()`, `get_localized_u32string()` provide translated text [rpcs3/Emu/System.h:102-103]()

The callback initialization differs between GUI and headless modes:

```cpp
// GUI mode provides full implementations in main_application.cpp
callbacks.get_gs_frame = []() -> std::unique_ptr<GSFrameBase> {
    return get_gs_frame(); // Returns gl_gs_frame or native frame
};

// Headless mode provides stub implementations in headless_application.cpp
callbacks.get_gs_frame = []() -> std::unique_ptr<GSFrameBase> {
    return std::unique_ptr<GSFrameBase>(); // Null frame
};
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:482-664](), [rpcs3/headless_application.cpp:48-186]()

## Main Window Architecture

The `main_window` class serves as the primary application container, managing menus, toolbars, docking widgets, and user interactions.

### Window Component Structure

```mermaid
graph TD
    MainWin["main_window<br/>QMainWindow"]
    
    MenuBar["QMenuBar"]
    ToolBar["QToolBar"]
    Central["Central Widget"]
    
    subgraph "Docking Widgets"
        GameListDock["game_list_frame<br/>(Custom Dock)"]
        LogDock["log_frame<br/>(Custom Dock)"]
        DebugDock["debugger_frame<br/>(Custom Dock)"]
    end
    
    subgraph "Game List Content"
        GameListStack["QStackedWidget"]
        GameListTable["game_list_table<br/>(List Mode)"]
        GameListGrid["game_list_grid<br/>(Grid Mode)"]
    end
    
    subgraph "Central Widget Elements"
        SearchBar["mw_searchbar<br/>QLineEdit"]
        SizeSlider["sizeSlider<br/>QSlider"]
    end
    
    MainWin --> MenuBar
    MainWin --> ToolBar
    MainWin --> Central
    MainWin --> GameListDock
    MainWin --> LogDock
    MainWin --> DebugDock
    
    GameListDock --> GameListStack
    GameListStack --> GameListTable
    GameListStack --> GameListGrid
    
    Central --> SearchBar
    Central --> SizeSlider
```

**Sources:** [rpcs3/rpcs3qt/main_window.h:42-203](), [rpcs3/rpcs3qt/main_window.ui:1-866](), [rpcs3/rpcs3qt/main_window.cpp:170-184]()

### State Management

The main window tracks emulation state and updates UI elements accordingly:

**State Update Flow**

```mermaid
sequenceDiagram
    participant Emu as Emulator
    participant App as gui_application
    participant MainWin as main_window
    participant UI as UI Elements
    
    Emu->>Emu: State change (e.g., Run())
    Emu->>App: callbacks.on_run(start_playtime)
    App->>App: emit OnEmulatorRun(start_playtime)
    App->>MainWin: OnEmuRun(start_playtime)
    
    MainWin->>MainWin: Update m_system_state
    MainWin->>MainWin: EnableMenus(false)
    MainWin->>UI: Update toolbar icons
    MainWin->>UI: sysPauseAct->setIcon(m_icon_pause)
    MainWin->>UI: Update window title
    
    Note over MainWin: Similar flows for<br/>OnEmuPause, OnEmuStop, OnEmuResume
```

**Sources:** [rpcs3/rpcs3qt/main_window.cpp:1788-1945](), [rpcs3/rpcs3qt/gui_application.cpp:448-458]()

## Game List Management

The `game_list_frame` is responsible for discovering, parsing, and displaying games in both list and grid layouts.

### Game Discovery and Parsing

The game list refresh process occurs asynchronously using `QFutureWatcher` to prevent UI freezing during large library scans [rpcs3/rpcs3qt/game_list_frame.cpp:142-170]().

**Game List Refresh Flow**

```mermaid
sequenceDiagram
    participant User as User
    participant GList as game_list_frame
    participant Watcher as m_parsing_watcher
    participant Worker as Worker Thread
    participant FS as Filesystem
    participant Emulator as Emu
    
    User->>GList: Refresh(from_drive=true)
    GList->>GList: Clear m_game_data, m_path_list
    
    GList->>Emulator: AddGamesFromDir(games_dir)
    Note over Emulator: Updates games.yml
    
    GList->>Watcher: setFuture(QtConcurrent::map())
    Watcher->>Worker: Start parsing threads
    
    loop For each directory
        Worker->>FS: Scan /dev_hdd0/game/
        Worker->>FS: Scan games.yml entries
        Worker->>GList: Add to m_path_entries
    end
    
    Worker->>Watcher: finished()
    Watcher->>GList: OnParsingFinished()
    
    GList->>GList: Remove duplicates
    GList->>GList: Start refresh_watcher
    
    loop For each path
        GList->>FS: Load PARAM.SFO
        GList->>FS: Load ICON0.PNG
        GList->>GList: Create gui_game_info
        GList->>GList: Add to m_game_data
    end
    
    GList->>GList: OnRefreshFinished()
    GList->>GList: Populate list/grid
    GList->>GList: RepaintIcons()
```

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:328-504](), [rpcs3/rpcs3qt/game_list_frame.cpp:506-710]()

### List vs Grid Display Modes

The game list supports two display modes managed by a `QStackedWidget`:

| Mode | Widget | Features |
|------|--------|----------|
| **List** | `game_list_table` | Sortable columns, detailed metadata, compact [rpcs3/rpcs3qt/game_list_table.h]() |
| **Grid** | `game_list_grid` | Large icons, visual browsing, hover animations [rpcs3/rpcs3qt/game_list_grid.h]() |

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:828-851](), [rpcs3/rpcs3qt/game_list_frame.h:75-125]()

## Boot and Package Installation

The main window handles game booting and package installation workflows.

### Game Boot Flow

The boot process supports multiple entry points including `BootElf()`, `BootGame()`, `BootISO()`, and `BootSavestate()` [rpcs3/rpcs3qt/main_window.cpp:564-735]().

**Boot Process**

```mermaid
sequenceDiagram
    participant User as User
    participant MainWin as main_window
    participant Emu as Emulator
    participant System as System/Load
    participant Callbacks as Callbacks
    
    User->>MainWin: Boot(path, title_id)
    
    MainWin->>MainWin: GetBootConfirmation()
    MainWin->>Emu: GracefulShutdown(false)
    
    MainWin->>Emu: BootGame(path, title_id, direct, config_mode)
    
    Emu->>System: Load(title_id)
    Emu->>System: Run(start_playtime=true)
    
    System->>Callbacks: on_run(true)
    Callbacks->>MainWin: OnEmuRun(true)
```

**Sources:** [rpcs3/rpcs3qt/main_window.cpp:516-562](), [rpcs3/Emu/System.cpp:915-1450]()

## Child Pages

- [Main Window and Game Management](#3.1) — Detailed documentation of the game list, package installation, and GUI themes.
- [Configuration System](#3.2) — Technical overview of the settings hierarchy and UI-to-YAML binding.
- [Input Handling](#3.3) — Pad thread architecture and controller backend implementations.
- [In-Game Overlays and RSX UI](#3.4) — Documentation of the native RSX-rendered UI widgets and notifications.
- [Developer and Debugging Tools](#3.5) — Overview of the debugger, memory viewer, and RSX capture tools.

**Sources:** [rpcs3/rpcs3qt/gui_application.h:34-155](), [rpcs3/rpcs3qt/main_window.h:42-203](), [rpcs3/rpcs3qt/game_list_frame.h:28-208]()

---

# Page: Main Window and Game Management

# Main Window and Game Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/version.cpp
- Utilities/version.h
- [bin/GuiConfigs/Classic (Bright).qss](bin/GuiConfigs/Classic (Bright).qss)
- [bin/GuiConfigs/Darker Style by TheMitoSan.qss](bin/GuiConfigs/Darker Style by TheMitoSan.qss)
- bin/GuiConfigs/Envy.qss
- [bin/GuiConfigs/Kuroi (Dark) by Ani.qss](bin/GuiConfigs/Kuroi (Dark) by Ani.qss)
- [bin/GuiConfigs/ModernBlue Theme by TheMitoSan.qss](bin/GuiConfigs/ModernBlue Theme by TheMitoSan.qss)
- [bin/GuiConfigs/Nekotekina by GooseWing.qss](bin/GuiConfigs/Nekotekina by GooseWing.qss)
- [bin/GuiConfigs/Skyline (Nightfall).qss](bin/GuiConfigs/Skyline (Nightfall).qss)
- bin/GuiConfigs/Skyline.qss
- [bin/GuiConfigs/YoRHa by Ani.qss](bin/GuiConfigs/YoRHa by Ani.qss)
- bin/GuiConfigs/kot-bg.jpg
- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main_application.cpp
- rpcs3/rpcs3qt/about_dialog.cpp
- rpcs3/rpcs3qt/about_dialog.ui
- rpcs3/rpcs3qt/curl_handle.cpp
- rpcs3/rpcs3qt/curl_handle.h
- rpcs3/rpcs3qt/downloader.cpp
- rpcs3/rpcs3qt/downloader.h
- rpcs3/rpcs3qt/game_compatibility.cpp
- rpcs3/rpcs3qt/game_compatibility.h
- rpcs3/rpcs3qt/game_list.cpp
- rpcs3/rpcs3qt/game_list.h
- rpcs3/rpcs3qt/game_list_actions.cpp
- rpcs3/rpcs3qt/game_list_base.h
- rpcs3/rpcs3qt/game_list_context_menu.cpp
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/game_list_grid.cpp
- rpcs3/rpcs3qt/game_list_grid.h
- rpcs3/rpcs3qt/game_list_table.cpp
- rpcs3/rpcs3qt/game_list_table.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/rpcs3qt/pkg_install_dialog.cpp
- rpcs3/rpcs3qt/pkg_install_dialog.h
- rpcs3/rpcs3qt/qt_video_source.cpp
- rpcs3/rpcs3qt/qt_video_source.h
- rpcs3/rpcs3qt/shortcut_utils.cpp
- rpcs3/rpcs3qt/shortcut_utils.h
- rpcs3/rpcs3qt/steam_utils.cpp
- rpcs3/rpcs3qt/steam_utils.h
- rpcs3/rpcs3qt/stylesheets.h
- rpcs3/rpcs3qt/update_manager.cpp
- rpcs3/rpcs3qt/update_manager.h
- rpcs3/rpcs3qt/welcome_dialog.cpp
- rpcs3/rpcs3qt/welcome_dialog.h
- rpcs3/rpcs3qt/welcome_dialog.ui
- rpcs3/util/video_source.h

</details>



## Purpose and Scope

This document describes the main application window (`main_window`) and the game library management system (`game_list_frame`) in RPCS3's Qt-based GUI. It covers:

- Main window structure, dockable widgets, and UI organization.
- Game library discovery, asynchronous scanning, and metadata parsing.
- Game list/grid presentation and filtering.
- Game boot flow from user interaction to emulator initialization.
- Package installation (PKG, PUP, RAP/EDAT files).
- Update management and compatibility database integration.

For information about the emulator lifecycle and callbacks between GUI and emulation core, see System Initialization and Lifecycle. For configuration management, see [3.2 Configuration System]().

---

## Main Window Architecture

### Component Overview

The `main_window` class ([rpcs3/rpcs3qt/main_window.h:43-204]()) serves as the primary application window. It is instantiated by `gui_application` ([rpcs3/rpcs3qt/gui_application.cpp:186]()) and uses a Qt Designer UI file ([rpcs3/rpcs3qt/main_window.ui:1-228]()).

**Main Window Component Hierarchy**

```mermaid
graph TB
    MW["main_window"]
    UI["ui (Ui::main_window*)"]
    
    subgraph "UI Elements (main_window.ui)"
        CENTRAL["centralWidget"]
        TOOLBAR["toolBar (QToolBar)"]
        MENUBAR["menuBar (QMenuBar)"]
        SLIDER_CONTAINER["sizeSliderContainer"]
        SLIDER["sizeSlider (QSlider)"]
        SEARCHBAR["mw_searchbar (QLineEdit)"]
    end
    
    subgraph "Menu Structure"
        MENU_FILE["menuFile"]
        MENU_EMU["menuEmulation"]
        MENU_CONFIG["menuConfiguration"]
        MENU_MANAGE["menuManage"]
        MENU_UTIL["menuUtilities"]
        MENU_VIEW["menuView"]
    end
    
    subgraph "Dockable Frames"
        GLF["m_game_list_frame (game_list_frame*)"]
        LOG["m_log_frame (log_frame*)"]
        DBG["m_debugger_frame (debugger_frame*)"]
        KERN["m_kernel_explorer (kernel_explorer*)"]
    end
    
    subgraph "Settings Objects"
        GUI_SET["m_gui_settings (shared_ptr)"]
        EMU_SET["m_emu_settings (shared_ptr)"]
        PERSIST["m_persistent_settings (shared_ptr)"]
    end
    
    subgraph "Utility Objects"
        UPDATER["m_updater (update_manager)"]
        SHORTCUT["m_shortcut_handler (shortcut_handler*)"]
        PAD_THREAD["m_gui_pad_thread (unique_ptr)"]
    end
    
    MW --> UI
    UI --> CENTRAL
    UI --> TOOLBAR
    UI --> MENUBAR
    TOOLBAR --> SLIDER_CONTAINER
    SLIDER_CONTAINER --> SLIDER
    TOOLBAR --> SEARCHBAR
    
    MENUBAR --> MENU_FILE
    MENUBAR --> MENU_EMU
    MENUBAR --> MENU_CONFIG
    MENUBAR --> MENU_MANAGE
    MENUBAR --> MENU_UTIL
    MENUBAR --> MENU_VIEW
    
    MW --> GLF
    MW --> LOG
    MW --> DBG
    MW --> KERN
    
    MW --> GUI_SET
    MW --> EMU_SET
    MW --> PERSIST
    MW --> UPDATER
    MW --> SHORTCUT
    MW --> PAD_THREAD
```

**Sources:** [rpcs3/rpcs3qt/main_window.h:43-204](), [rpcs3/rpcs3qt/main_window.ui:1-228](), [rpcs3/rpcs3qt/main_window.cpp:174-189]()

### Initialization Sequence

The main window initialization occurs in `main_window::Init()` ([rpcs3/rpcs3qt/main_window.cpp:197-283]()):

**Main Window Initialization Flow**

```mermaid
sequenceDiagram
    participant App as gui_application
    participant MW as main_window
    participant UI as ui->setupUi()
    participant GLF as game_list_frame
    participant SH as shortcut_handler
    
    App->>MW: new main_window(gui_settings, emu_settings, persistent_settings)
    App->>MW: Init(with_cli_boot)
    
    Note over MW: UI Setup
    MW->>MW: setAcceptDrops(true)
    MW->>UI: Setup toolbar widgets
    Note over UI: sizeSlider, mw_searchbar
    
    Note over MW: Action Creation
    MW->>MW: CreateActions()
    Note over MW: Boot actions, emulation controls, config dialogs
    
    Note over MW: Dock Windows
    MW->>MW: CreateDockWindows()
    MW->>GLF: new game_list_frame(settings...)
    Note over MW: Also creates log_frame, debugger_frame
    
    Note over MW: Signal Connections
    MW->>MW: CreateConnects()
    Note over MW: Connect game list signals, emulator callbacks
    
    Note over MW: Configuration
    MW->>MW: ConfigureGuiFromSettings()
    Note over MW: Restore geometry, dock state, icon sizes
    
    Note over MW: Shortcuts
    MW->>SH: new shortcut_handler(gui::shortcuts::shortcut_handler_id::main_window)
    MW->>SH: connect(shortcut_activated, handle_shortcut)
    
    Note over MW: Update Manager
    MW->>MW: Setup update checking
```

**Sources:** [rpcs3/rpcs3qt/main_window.cpp:197-283](), [rpcs3/rpcs3qt/gui_application.cpp:186-208]()

---

## Game Library Management

### Game Discovery and Storage

RPCS3 discovers games from multiple sources and tracks them using `games_config` ([rpcs3/Emu/System.h:143]()) and asynchronous scanning in `game_list_frame` ([rpcs3/rpcs3qt/game_list_frame.cpp:130-184]()).

**Game Discovery Sources:**
- `dev_hdd0/game/`: Standard installation directory.
- `dev_hdd0/disc/`: Legacy disc installation directory.
- `games.yml`: User-defined external paths.
- `dev_flash/vsh/`: System VSH modules.

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:130-184](), [rpcs3/Emu/System.h:143]()

### Asynchronous Refresh Workflow

The game list refresh is asynchronous to avoid blocking the UI, using `QFutureWatcher` ([rpcs3/rpcs3qt/game_list_frame.h:17-17]()) for two phases:

1.  **Parsing Phase**: `m_parsing_watcher` scans directories for `PARAM.SFO` files and game structures ([rpcs3/rpcs3qt/game_list_frame.cpp:142-153]()).
2.  **Refresh Phase**: `m_refresh_watcher` loads metadata (titles, icons, versions) into `game_info` structures ([rpcs3/rpcs3qt/game_list_frame.cpp:154-184]()).

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:142-184](), [rpcs3/rpcs3qt/game_list_frame.h:16-17]()

### Game List and Grid Views

`game_list_frame` manages two presentation widgets within a `QStackedWidget` ([rpcs3/rpcs3qt/game_list_frame.cpp:87-98]()):
- **Table View**: `game_list_table` ([rpcs3/rpcs3qt/game_list_table.h]()) provides a spreadsheet-like view with sortable columns ([rpcs3/rpcs3qt/game_list_frame.cpp:103-125]()).
- **Grid View**: `game_list_grid` ([rpcs3/rpcs3qt/game_list_grid.h]()) provides a visual layout with large game icons ([rpcs3/rpcs3qt/game_list_frame.cpp:72-74]()).

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:72-125](), [rpcs3/rpcs3qt/gui_settings.h:23-42]()

---

## Game Boot Flow

### Unified Boot Process

All boot methods (ELF, Game folder, ISO, VSH) converge on `main_window::Boot()` ([rpcs3/rpcs3qt/main_window.cpp:104]()).

```mermaid
sequenceDiagram
    participant MW as main_window
    participant Emu as Emulator
    participant Sys as Emu/System.cpp
    
    MW->>MW: Boot(path, title_id, direct, ...)
    MW->>Emu: BootGame(path, title_id, direct, ...)
    Emu->>Sys: Emulator::BootGame implementation
    Sys->>Sys: Emulator::Load(title_id)
    Note over Sys: VFS mounting, config loading,<br/>executable analysis
    Sys-->>MW: game_boot_result
    alt Success
        MW->>MW: OnEmuRun(start_playtime)
    else Failure
        MW->>MW: show_boot_error(status)
    end
```

**Sources:** [rpcs3/rpcs3qt/main_window.h:104](), [rpcs3/Emu/System.cpp:123-128]()

### Boot Result Handling

The `game_boot_result` enum ([rpcs3/Emu/System.h:42-62]()) defines the status of a boot attempt. If an error occurs, `show_boot_error()` displays a localized message box ([rpcs3/rpcs3qt/main_window.h:113]()).

**Sources:** [rpcs3/Emu/System.h:42-62](), [rpcs3/rpcs3qt/main_window.h:113]()

---

## Package and Update Management

### Package Installation

RPCS3 handles PKG, PUP, RAP, and EDAT files. Installation is initiated via `InstallPackages()` ([rpcs3/rpcs3qt/main_window.h:78]()) or `InstallPup()` ([rpcs3/rpcs3qt/main_window.h:79]()).

- **PKG Files**: Extracted using logic in `HandlePackageInstallation` ([rpcs3/rpcs3qt/main_window.h:149]()).
- **RAP/EDAT Files**: Copied to the user's `exdata` directory using `InstallFileInExData` ([rpcs3/rpcs3qt/main_window.h:148]()).
- **PUP Files**: PS3 system firmware updates handled via `HandlePupInstallation` ([rpcs3/rpcs3qt/main_window.h:150]()).

**Sources:** [rpcs3/rpcs3qt/main_window.h:78-150](), [rpcs3/rpcs3qt/main_window.cpp:31-32]()

### Update Manager

The `update_manager` class ([rpcs3/rpcs3qt/update_manager.cpp:55-58]()) handles automatic and manual checks for RPCS3 updates. It communicates with `https://update.rpcs3.net` to retrieve the latest build information ([rpcs3/rpcs3qt/update_manager.cpp:115-119]()).

**Sources:** [rpcs3/rpcs3qt/update_manager.cpp:55-119]()

---

## GUI Themes and Stylesheets

RPCS3 supports highly customizable themes using Qt stylesheets (QSS). The system is managed via `gui_application::OnChangeStyleSheetRequest()` ([rpcs3/rpcs3qt/gui_application.cpp:195]()).

**Available Stylesheets:**
- `default`: Built-in RPCS3 theme ([rpcs3/rpcs3qt/gui_settings.h:119]()).
- `native`: Uses the host OS native styling ([rpcs3/rpcs3qt/gui_settings.h:121]()).
- Custom QSS files located in the `GuiConfigs` directory (e.g., "Darker Style by TheMitoSan" [rpcs3/rpcs3qt/gui_settings.h:122]()).

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:195](), [rpcs3/rpcs3qt/gui_settings.h:118-122]()

---

## Compatibility Database

The `game_compatibility` class ([rpcs3/rpcs3qt/game_compatibility.h]()) integrates with the RPCS3 compatibility database. It provides status data (e.g., "Playable", "Ingame") displayed in the `compat` column of the game list ([rpcs3/rpcs3qt/gui_settings.h:38]()).

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:84](), [rpcs3/rpcs3qt/game_compatibility.h](), [rpcs3/rpcs3qt/gui_settings.h:38]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Cell/Modules/sys_game_.cpp
- rpcs3/Emu/Cell/lv2/sys_game.cpp
- rpcs3/Emu/Cell/lv2/sys_game.h
- rpcs3/Emu/Cell/lv2/sys_process.cpp
- rpcs3/Emu/Cell/lv2/sys_process.h
- rpcs3/Emu/Cell/lv2/sys_sm.cpp
- rpcs3/Emu/Cell/lv2/sys_sm.h
- rpcs3/Emu/Cell/lv2/sys_ss.cpp
- rpcs3/Emu/Cell/lv2/sys_ss.h
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_components.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_components.h
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_main_menu.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_main_menu.h
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_message_box.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_message_box.h
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_page.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_page.h
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_savestate.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_settings.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_settings.h
- rpcs3/Emu/localized_string_id.h
- rpcs3/Emu/system_config.cpp
- rpcs3/Emu/system_config.h
- rpcs3/Emu/system_config_types.cpp
- rpcs3/Emu/system_config_types.h
- rpcs3/rpcs3qt/emu_settings.cpp
- rpcs3/rpcs3qt/emu_settings.h
- rpcs3/rpcs3qt/emu_settings_type.cpp
- rpcs3/rpcs3qt/emu_settings_type.h
- rpcs3/rpcs3qt/localized_emu.h
- rpcs3/rpcs3qt/settings_dialog.cpp
- rpcs3/rpcs3qt/settings_dialog.ui
- rpcs3/rpcs3qt/tooltips.h

</details>



The Configuration System in RPCS3 manages all emulator settings, from CPU decoder selection to audio output devices. The system handles loading/saving configurations to disk (YAML format), provides a Qt-based settings dialog for user interaction, and validates settings to prevent invalid configurations. This page documents the internal architecture, focusing on how settings are structured, persisted, and bound to UI elements.

## Configuration Schema

The configuration schema is defined by the `cfg_root` class, which inherits from `cfg::node`. This class defines a hierarchical tree structure where each node contains related settings. The schema serves as both the data model and the serialization format specification.

### Schema Structure

```mermaid
graph TD
    cfg_root["cfg_root<br/>(system_config.h:11)"] --> node_core["node_core<br/>CPU & Threading"]
    cfg_root --> node_vfs["node_vfs<br/>Virtual Filesystem"]
    cfg_root --> node_video["node_video<br/>GPU & Display"]
    cfg_root --> node_audio["node_audio<br/>Audio Backend"]
    cfg_root --> node_io["node_io<br/>Input/Output"]
    cfg_root --> node_sys["node_sys<br/>System Settings"]
    cfg_root --> node_net["node_net<br/>Network"]
    cfg_root --> node_savestate["node_savestate<br/>Savestate"]
    cfg_root --> node_misc["node_misc<br/>Miscellaneous"]
    cfg_root --> log_entry["cfg::log_entry<br/>Log Channels"]
    
    node_video --> node_vk["node_vk<br/>Vulkan-specific"]
    node_video --> node_perf_overlay["node_perf_overlay<br/>Performance Overlay"]
    node_video --> node_shader_dialog["node_shader_preloading_dialog<br/>Shader Loading Dialog"]
```

Sources: [rpcs3/Emu/system_config.h:11-377]()

### Setting Types

Settings are implemented using templated `cfg` classes from the `Utilities/Config.h` framework. These provide type safety, range constraints, and automatic serialization:

| Template Class | Purpose | Example |
|----------------|---------|---------|
| `cfg::_bool` | Boolean settings | `cfg::_bool ppu_debug{this, "PPU Debug"}` [rpcs3/Emu/system_config.h:19]() |
| `cfg::_int<min, max>` | Integer with range | `cfg::_int<1, 8> ppu_threads{this, "PPU Threads", 2}` [rpcs3/Emu/system_config.h:18]() |
| `cfg::_enum<T>` | Enumerated values | `cfg::_enum<ppu_decoder_type> ppu_decoder{this, "PPU Decoder"}` [rpcs3/Emu/system_config.h:17]() |
| `cfg::uint<min, max>` | Unsigned integer | `cfg::uint<0, 100> spu_reservation_busy_waiting_percentage` [rpcs3/Emu/system_config.h:29]() |
| `cfg::string` | String values | `cfg::string llvm_cpu{this, "Use LLVM CPU"}` [rpcs3/Emu/system_config.h:22]() |
| `cfg::set_entry` | String set | `cfg::set_entry libraries_control{this, "Libraries Control"}` [rpcs3/Emu/system_config.h:78]() |

Sources: [rpcs3/Emu/system_config.h:14-370]()

### Global Configuration Instance

The global configuration is accessed via the `g_cfg` instance. Components throughout the emulator read from `g_cfg` to determine behavior (e.g., `g_cfg.core.ppu_decoder` returns the current PPU decoder type).

Sources: [rpcs3/Emu/system_config.h:375-376]()

## Configuration Persistence

Settings are persisted as YAML files. The system implements a three-tier configuration hierarchy where later tiers override earlier ones.

### Configuration Tiers

| Tier | Source | Location | Purpose |
|------|--------|----------|---------|
| **Default** | Hard-coded | `g_cfg_defaults` string | Factory defaults from schema [rpcs3/rpcs3qt/emu_settings.cpp:21]() |
| **Global** | File | `{config_dir}/config.yml` | User's default settings [rpcs3/rpcs3qt/emu_settings.cpp:125]() |
| **Per-Game** | File | `{custom_config_dir}/config_{title_id}.yml` | Game-specific overrides [rpcs3/rpcs3qt/emu_settings.cpp:168]() |

### YAML Serialization

RPCS3 uses `yaml-cpp` for serialization. The system includes custom logic to ensure YAML maps are emitted in a sorted, deterministic order for better diffing and readability via `emit_data` [rpcs3/rpcs3qt/emu_settings.cpp:26-60](). Merging of different configuration levels is handled by a custom `operator +=` for `YAML::Node` which replaces scalars and sequences while recursively merging maps [rpcs3/rpcs3qt/emu_settings.cpp:63-91]().

### Loading Process

The `emu_settings::LoadSettings()` method loads configurations in sequence:

1. Parse default configuration from `g_cfg_defaults` string [rpcs3/rpcs3qt/emu_settings.cpp:108-120]().
2. If creating from global, load `config.yml` and merge into `m_current_settings` [rpcs3/rpcs3qt/emu_settings.cpp:122-141]().
3. If `title_id` is provided, load the custom game config from the custom config path and merge [rpcs3/rpcs3qt/emu_settings.cpp:160-199]().
4. Validate and remove obsolete settings using `ValidateSettings` [rpcs3/rpcs3qt/emu_settings.cpp:201-296]().

Sources: [rpcs3/rpcs3qt/emu_settings.cpp:21-203]()

## Key Components

### Class Architecture

```mermaid
classDiagram
    class cfg_root {
        +node_core core
        +node_vfs vfs
        +node_video video
        +node_audio audio
        +node_io io
        +node_sys sys
        +node_net net
        +node_savestate savestate
        +cfg::log_entry log
    }
    
    class emu_settings {
        -YAML::Node m_default_settings
        -YAML::Node m_current_settings
        -std::string m_title_id
        +render_creator* m_render_creator
        +LoadSettings(title_id, create_from_global)
        +SaveSettings()
        +EnhanceComboBox(combobox, type)
        +EnhanceCheckBox(checkbox, type)
        +EnhanceSlider(slider, type)
        +ValidateSettings(cleanup)
        +RestoreDefaults()
    }
    
    class settings_dialog {
        -Ui::settings_dialog* ui
        -shared_ptr~gui_settings~ m_gui_settings
        -shared_ptr~emu_settings~ m_emu_settings
        +settings_dialog(gui_settings, emu_settings, game)
    }
    
    class emu_settings_type {
        <<enumeration>>
        PPUDecoder
        SPUDecoder
        Renderer
        Resolution
        AudioRenderer
        ...
    }
    
    settings_dialog --> emu_settings : uses
    emu_settings --> cfg_root : modifies via g_cfg
    emu_settings --> emu_settings_type : uses for lookups
```

Sources: [rpcs3/Emu/system_config.h:11-377](), [rpcs3/rpcs3qt/emu_settings.h:26-135](), [rpcs3/rpcs3qt/settings_dialog.h:35-90](), [rpcs3/rpcs3qt/emu_settings_type.h:10-236]()

## UI Binding Pattern: EnhanceX Methods

The `emu_settings` class provides "EnhanceX" methods to bind Qt widgets to configuration settings. These methods initialize the widget from the current setting value and connect signals to update settings when the widget changes.

### Enhance Method Types

| Method | Widget Type | Purpose |
|--------|------------|---------|
| `EnhanceComboBox()` | `QComboBox` | Enum or ranged integer settings [rpcs3/rpcs3qt/emu_settings.h:41]() |
| `EnhanceCheckBox()` | `QCheckBox` | Boolean settings [rpcs3/rpcs3qt/emu_settings.h:44]() |
| `EnhanceSlider()` | `QSlider` | Integer settings with visual feedback [rpcs3/rpcs3qt/emu_settings.h:50]() |
| `EnhanceSpinBox()` | `QSpinBox` | Integer settings with text input [rpcs3/rpcs3qt/emu_settings.h:53]() |
| `EnhanceRadioButton()` | `QButtonGroup` | Mutually exclusive enum settings [rpcs3/rpcs3qt/emu_settings.h:62]() |

Sources: [rpcs3/rpcs3qt/emu_settings.h:40-63]()

### Description and Tooltip System

The `settings_dialog` implements a hover-based description system. When a user hovers over a UI element, a description label is updated with relevant information.

- **`SubscribeDescription`**: Connects a `QLabel` to receive descriptions when child widgets are hovered [rpcs3/rpcs3qt/settings_dialog.cpp:120-132]().
- **`Tooltips` class**: Contains the localized strings for every setting, such as `lle_list`, `accurate_spu_dma`, and `zcull_operation_mode` [rpcs3/rpcs3qt/tooltips.h:11-54]().

## In-Game Home Menu Settings

RPCS3 provides an in-game overlay (Home Menu) that allows users to adjust common settings without leaving the emulation. This is implemented via the `home_menu_settings` class and its specialized sub-pages.

### Overlay Architecture

```mermaid
graph TD
    HomeMenu["home_menu_settings<br/>(overlay_home_menu_settings.cpp:9)"] --> AudioPage["home_menu_settings_audio"]
    HomeMenu --> VideoPage["home_menu_settings_video"]
    HomeMenu --> InputPage["home_menu_settings_input"]
    HomeMenu --> AdvPage["home_menu_settings_advanced"]
    
    AudioPage --> VolSlider["Volume Slider<br/>(g_cfg.audio.volume)"]
    AudioPage --> AudioBackend["Audio Backend<br/>(g_cfg.audio.renderer)"]
    
    VideoPage --> ResScale["Resolution Scale<br/>(g_cfg.video.resolution_scale_percent)"]
    VideoPage --> VSync["VSync<br/>(g_cfg.video.vsync)"]
```

The Home Menu settings use the same `g_cfg` backend as the main Qt GUI. For example, `home_menu_settings_audio` binds sliders and dropdowns directly to `g_cfg` members like `g_cfg.audio.volume` and `g_cfg.audio.renderer` [rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_settings.cpp:140-141]().

Sources: [rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu_settings.cpp:9-171]()

## Localization

Localization is handled by two main components:
1. **`localized_emu`**: Provides translations for emucore-specific strings, such as button names or system error messages [rpcs3/rpcs3qt/localized_emu.h:13-90]().
2. **`localized_string_id`**: An enumeration used to fetch translated strings from the overlay and core systems, covering everything from trophy notifications to home menu labels [rpcs3/Emu/localized_string_id.h:3-230]().

Sources: [rpcs3/rpcs3qt/localized_emu.h:13-90](), [rpcs3/Emu/localized_string_id.h:3-230]()

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- darwin/util/sysinfo_darwin.mm
- rpcs3/Emu/Cell/Modules/cellGem.cpp
- rpcs3/Emu/Cell/Modules/cellKb.cpp
- rpcs3/Emu/Cell/Modules/cellMouse.cpp
- rpcs3/Emu/Cell/Modules/cellPad.cpp
- rpcs3/Emu/Cell/Modules/sys_io_.cpp
- rpcs3/Emu/Io/Buzz.cpp
- rpcs3/Emu/Io/Buzz.h
- rpcs3/Emu/Io/Dimensions.cpp
- rpcs3/Emu/Io/Dimensions.h
- rpcs3/Emu/Io/GHLtar.cpp
- rpcs3/Emu/Io/GHLtar.h
- rpcs3/Emu/Io/GunCon3.cpp
- rpcs3/Emu/Io/Infinity.cpp
- rpcs3/Emu/Io/Infinity.h
- rpcs3/Emu/Io/KeyboardHandler.cpp
- rpcs3/Emu/Io/KeyboardHandler.h
- rpcs3/Emu/Io/LogitechG27.cpp
- rpcs3/Emu/Io/LogitechG27.h
- rpcs3/Emu/Io/LogitechG27Config.cpp
- rpcs3/Emu/Io/LogitechG27Config.h
- rpcs3/Emu/Io/MouseHandler.cpp
- rpcs3/Emu/Io/MouseHandler.h
- rpcs3/Emu/Io/Null/NullKeyboardHandler.h
- rpcs3/Emu/Io/PadHandler.cpp
- rpcs3/Emu/Io/PadHandler.h
- rpcs3/Emu/Io/RB3MidiDrums.cpp
- rpcs3/Emu/Io/RB3MidiDrums.h
- rpcs3/Emu/Io/RB3MidiGuitar.cpp
- rpcs3/Emu/Io/RB3MidiGuitar.h
- rpcs3/Emu/Io/RB3MidiKeyboard.cpp
- rpcs3/Emu/Io/RB3MidiKeyboard.h
- rpcs3/Emu/Io/Skylander.cpp
- rpcs3/Emu/Io/Skylander.h
- rpcs3/Emu/Io/TopShotElite.cpp
- rpcs3/Emu/Io/TopShotFearmaster.cpp
- rpcs3/Emu/Io/Turntable.cpp
- rpcs3/Emu/Io/Turntable.h
- rpcs3/Emu/Io/buzz_config.h
- rpcs3/Emu/Io/emulated_pad_config.h
- rpcs3/Emu/Io/gem_config.cpp
- rpcs3/Emu/Io/gem_config.h
- rpcs3/Emu/Io/ghltar_config.h
- rpcs3/Emu/Io/interception.cpp
- rpcs3/Emu/Io/interception.h
- rpcs3/Emu/Io/midi_config_types.cpp
- rpcs3/Emu/Io/midi_config_types.h
- rpcs3/Emu/Io/mouse_config.cpp
- rpcs3/Emu/Io/mouse_config.h
- rpcs3/Emu/Io/pad_config.cpp
- rpcs3/Emu/Io/pad_config.h
- rpcs3/Emu/Io/pad_types.cpp
- rpcs3/Emu/Io/pad_types.h
- rpcs3/Emu/Io/rb3drums_config.cpp
- rpcs3/Emu/Io/rb3drums_config.h
- rpcs3/Emu/Io/turntable_config.h
- rpcs3/Emu/Io/usio.cpp
- rpcs3/Emu/Io/usio.h
- rpcs3/Emu/Io/usio_config.h
- rpcs3/Input/basic_keyboard_handler.cpp
- rpcs3/Input/basic_keyboard_handler.h
- rpcs3/Input/basic_mouse_handler.cpp
- rpcs3/Input/basic_mouse_handler.h
- rpcs3/Input/ds3_pad_handler.cpp
- rpcs3/Input/ds3_pad_handler.h
- rpcs3/Input/ds4_pad_handler.cpp
- rpcs3/Input/ds4_pad_handler.h
- rpcs3/Input/dualsense_pad_handler.cpp
- rpcs3/Input/dualsense_pad_handler.h
- rpcs3/Input/evdev_joystick_handler.cpp
- rpcs3/Input/evdev_joystick_handler.h
- rpcs3/Input/gui_pad_thread.cpp
- rpcs3/Input/gui_pad_thread.h
- rpcs3/Input/hid_pad_handler.cpp
- rpcs3/Input/hid_pad_handler.h
- rpcs3/Input/keyboard_pad_handler.cpp
- rpcs3/Input/keyboard_pad_handler.h
- rpcs3/Input/mm_joystick_handler.cpp
- rpcs3/Input/mm_joystick_handler.h
- rpcs3/Input/pad_thread.cpp
- rpcs3/Input/pad_thread.h
- rpcs3/Input/ps_move_config.h
- rpcs3/Input/ps_move_handler.cpp
- rpcs3/Input/ps_move_handler.h
- rpcs3/Input/ps_move_tracker.cpp
- rpcs3/Input/ps_move_tracker.h
- rpcs3/Input/raw_mouse_config.cpp
- rpcs3/Input/raw_mouse_config.h
- rpcs3/Input/raw_mouse_handler.cpp
- rpcs3/Input/raw_mouse_handler.h
- rpcs3/Input/sdl_camera_handler.cpp
- rpcs3/Input/sdl_camera_handler.h
- rpcs3/Input/sdl_camera_video_sink.cpp
- rpcs3/Input/sdl_camera_video_sink.h
- rpcs3/Input/sdl_instance.cpp
- rpcs3/Input/sdl_instance.h
- rpcs3/Input/sdl_pad_handler.cpp
- rpcs3/Input/sdl_pad_handler.h
- rpcs3/Input/skateboard_pad_handler.cpp
- rpcs3/Input/skateboard_pad_handler.h
- rpcs3/Input/xinput_pad_handler.cpp
- rpcs3/Input/xinput_pad_handler.h
- rpcs3/display_sleep_control.cpp
- rpcs3/display_sleep_control.h
- rpcs3/rpcs3qt/basic_mouse_settings_dialog.cpp
- rpcs3/rpcs3qt/basic_mouse_settings_dialog.h
- rpcs3/rpcs3qt/config_checker.cpp
- rpcs3/rpcs3qt/config_checker.h
- rpcs3/rpcs3qt/dimensions_dialog.cpp
- rpcs3/rpcs3qt/dimensions_dialog.h
- rpcs3/rpcs3qt/emulated_logitech_g27_settings_dialog.cpp
- rpcs3/rpcs3qt/emulated_logitech_g27_settings_dialog.h
- rpcs3/rpcs3qt/emulated_pad_settings_dialog.cpp
- rpcs3/rpcs3qt/emulated_pad_settings_dialog.h
- rpcs3/rpcs3qt/infinity_dialog.cpp
- rpcs3/rpcs3qt/infinity_dialog.h
- rpcs3/rpcs3qt/localized_emu.cpp
- rpcs3/rpcs3qt/microphone_creator.cpp
- rpcs3/rpcs3qt/microphone_creator.h
- rpcs3/rpcs3qt/midi_creator.cpp
- rpcs3/rpcs3qt/midi_creator.h
- rpcs3/rpcs3qt/pad_settings_dialog.cpp
- rpcs3/rpcs3qt/pad_settings_dialog.h
- rpcs3/rpcs3qt/pad_settings_dialog.ui
- rpcs3/rpcs3qt/ps_move_tracker_dialog.cpp
- rpcs3/rpcs3qt/raw_mouse_settings_dialog.cpp
- rpcs3/rpcs3qt/raw_mouse_settings_dialog.h
- rpcs3/rpcs3qt/skylander_dialog.cpp
- rpcs3/rpcs3qt/skylander_dialog.h

</details>



RPCS3's input handling system is a multi-layered architecture designed to abstract physical input devices (keyboards, mice, gamepads) into emulated PlayStation 3 peripherals. The system supports a wide array of backends including DualSense, DualShock 4, DualShock 3, XInput, SDL, and evdev, while providing a unified configuration interface through the Pad Settings dialog.

## Input System Architecture

The input system is centered around the `pad_thread`, which manages the lifecycle of various `PadHandlerBase` implementations. Each physical controller is mapped to one of the 7 emulated PS3 ports.

### Core Components

| Class/Entity | Role |
|--------------|------|
| `pad_thread` | Orchestrates input polling, handler initialization, and port assignment [rpcs3/Input/pad_thread.cpp:68-80](). |
| `PadHandlerBase` | Base class for all input backends, providing normalization and calibration utilities [rpcs3/Emu/Io/PadHandler.h:11](). |
| `Pad` | Represents an emulated controller instance with state, capability, and connection info [rpcs3/Input/pad_thread.h:43-120](). |
| `cfg_pad` | Handles per-device button mapping and calibration settings [rpcs3/Emu/Io/pad_config.h:100](). |
| `hid_pad_handler` | Template-based handler for Sony HID devices (DS3, DS4, DualSense) [rpcs3/Input/hid_pad_handler.h:20](). |

**Input Data Flow**

```mermaid
graph TD
    subgraph "Hardware Layer"
        USB["USB/Bluetooth HID"]
        OS_API["OS APIs (XInput, evdev, SDL)"]
    end

    subgraph "Handler Layer (PadHandlerBase)"
        DS_H["dualsense_pad_handler"]
        DS4_H["ds4_pad_handler"]
        KB_H["keyboard_pad_handler"]
        EV_H["evdev_joystick_handler"]
    end

    subgraph "Processing (pad_thread)"
        PT["pad_thread::Init"]
        BUFF["CellPadData Buffer"]
    end

    subgraph "Cell OS Emulation"
        CPAD["cellPad.cpp"]
        CGEM["cellGem.cpp"]
    end

    USB --> DS_H
    USB --> DS4_H
    OS_API --> EV_H
    DS_H --> PT
    DS4_H --> PT
    KB_H --> PT
    EV_H --> PT
    PT --> BUFF
    BUFF --> CPAD
    BUFF --> CGEM
```
Sources: [rpcs3/Input/pad_thread.h:43-120](), [rpcs3/Emu/Io/PadHandler.h:10-50](), [rpcs3/Emu/Cell/Modules/cellPad.cpp:76-170]()

## Pad Thread and Lifecycle

The `pad_thread` is initialized during the emulation boot sequence. It loads the active input configuration and instantiates the required handlers.

- **Initialization**: `pad_thread::Init()` loads `g_cfg_input_configs` and identifies which handlers (e.g., `pad_handler::dualsense`) are needed for the current profile [rpcs3/Input/pad_thread.cpp:80-140]().
- **Binding**: Handlers use `bindPadToDevice(pad)` to associate a physical device with an emulated `Pad` object [rpcs3/Input/pad_thread.cpp:206-211]().
- **Connection Events**: Changes in controller state are notified to the guest OS via `cellPad_NotifyStateChange` [rpcs3/Emu/Cell/Modules/cellPad.cpp:174-180]().

## Controller Backends

### Sony HID Handlers (DualSense, DS4, DS3)
These handlers communicate directly with hardware via HID reports using `hid_pad_handler`.

- **DualSense**: Supports "Simple" and "Enhanced" modes. Enhanced mode enables advanced features like the player LED and motion sensors [rpcs3/Input/dualsense_pad_handler.cpp:142-157](). It identifies devices via Vendor ID `0x054C` and Product IDs `0x0CE6` (DualSense) or `0x0DF2` (Edge) [rpcs3/Input/dualsense_pad_handler.cpp:28-30]().
- **DualShock 4**: Manages rumble and LED state via `send_output_report` [rpcs3/Input/ds4_pad_handler.cpp:132-147]().
- **DualShock 3**: Implements native pressure sensitivity and battery level reporting [rpcs3/Input/ds3_pad_handler.cpp:86-116](). It maps battery levels (0-100) to guest reports [rpcs3/Input/ds3_pad_handler.cpp:9-12]().

### Keyboard and Mouse
- **Keyboard**: `keyboard_pad_handler` maps Qt key codes to PS3 controller buttons. It supports complex combos and "pressure intensity" toggles to simulate analog button behavior [rpcs3/Input/keyboard_pad_handler.cpp:77-135]().
- **Mouse**: Handled via `basic_mouse_handler` or `raw_mouse_handler`. It can emulate the right analog stick or be used for PS Move tracking [rpcs3/Emu/Cell/Modules/cellGem.cpp:158-160]().

### Platform Specifics
- **evdev (Linux)**: `evdev_joystick_handler` uses `libevdev` to handle generic joysticks and specialized hardware [rpcs3/Input/evdev_joystick_handler.cpp:48-69]().
- **XInput (Windows)**: Provides native support for Xbox-compatible controllers through `xinput_pad_handler`.

## Specialized Peripheral Emulation

RPCS3 emulates various PS3-era peripherals by mapping standard controller inputs or specialized hardware events to the respective HLE modules.

| Peripheral | HLE Module / Type | Notes |
|------------|--------------------|-------|
| **PS Move** | `cellGem.cpp` | Supports tracking via `ps_move_tracker` and `gem_config` [rpcs3/Emu/Cell/Modules/cellGem.cpp:18-20](). |
| **Guitar Hero** | `CELL_PAD_PCLASS_TYPE_GUITAR` | Maps fret buttons (1-5), strumming, and whammy bar [rpcs3/Emu/Io/pad_types.h:182-190](). |
| **Buzz!** | `Buzz.cpp` | Emulates the buzzer controllers. |
| **Skylanders** | `skylander_dialog.cpp` | Provides a UI for emulating the "Portal of Power" device. |
| **GunCon 3** | `CELL_PAD_FAKE_TYPE_GUNCON3` | Specialized fake pad type for lightgun games [rpcs3/Emu/Io/pad_types.h:158](). |

Sources: [rpcs3/Emu/Cell/Modules/cellGem.cpp:160-230](), [rpcs3/Emu/Io/pad_types.h:145-172]()

## Pad Settings Dialog

The `pad_settings_dialog` is the primary GUI for managing input. It allows users to configure button mappings, deadzones, and vibration for each player.

**GUI to Code Entity Mapping**

```mermaid
graph LR
    subgraph "UI Components (pad_settings_dialog.cpp)"
        UI_TAB["QTabWidget (Player 1-7)"]
        UI_HANDLER["chooseHandler (ComboBox)"]
        UI_DEVICE["chooseDevice (ComboBox)"]
        UI_MAP["OnPadButtonClicked"]
    end

    subgraph "Data Entities (pad_config.h)"
        CFG_P["cfg_player"]
        CFG_PAD["cfg_pad"]
        BTN_MAP["button_list"]
    end

    UI_TAB -->|Index| CFG_P
    UI_HANDLER -->|pad_handler enum| CFG_P
    UI_DEVICE -->|Device String| CFG_P
    UI_MAP -->|button_id| CFG_PAD
    CFG_PAD -->|Mapping| BTN_MAP
```

### Key Functions
- **`ChangeHandler()`**: Switches the active backend (e.g., from XInput to DualSense) for the selected player [rpcs3/rpcs3qt/pad_settings_dialog.cpp:139]().
- **`OnPadButtonClicked()`**: Initiates the remapping sequence for a specific PS3 button [rpcs3/rpcs3qt/pad_settings_dialog.cpp:116]().
- **`RepaintPreviewLabel()`**: Renders the real-time visualization of analog stick movement and deadzone calibration [rpcs3/rpcs3qt/pad_settings_dialog.cpp:245]().

Sources: [rpcs3/rpcs3qt/pad_settings_dialog.cpp:81-200](), [rpcs3/rpcs3qt/pad_settings_dialog.h:25-79]()

## Input Processing Utilities

`PadHandlerBase` provides standardized mathematical utilities for processing raw hardware input:

- **Deadzone Calibration**: `NormalizeStickDeadzone` applies radial deadzones and anti-deadzones using `std::lerp` [rpcs3/Emu/Io/PadHandler.cpp:136-167]().
- **Squircle Mapping**: `ConvertToSquirclePoint` transforms circular stick input into a square-like coordinate space to ensure full range on all axes [rpcs3/Emu/Io/PadHandler.cpp:184-206]().
- **Scaling**: `ScaledInput` and `ScaledAxisInput` normalize various hardware ranges (e.g., 0-1023 or -32768 to 32767) into the 0-255 range expected by the PS3 [rpcs3/Emu/Io/PadHandler.cpp:57-102]().
- **Trigger Normalization**: `NormalizeTriggerInput` converts raw trigger values into a 0-255 range based on a threshold [rpcs3/Emu/Io/PadHandler.cpp:104-112]().

Sources: [rpcs3/Emu/Io/PadHandler.cpp:52-134]()

---

# Page: In-Game Overlays and RSX UI

# In-Game Overlays and RSX UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Audio/audio_resampler.cpp
- rpcs3/Emu/Audio/audio_utils.cpp
- rpcs3/Emu/Cell/Modules/cellMsgDialog.cpp
- rpcs3/Emu/Cell/Modules/cellMsgDialog.h
- rpcs3/Emu/Cell/Modules/cellOskDialog.cpp
- rpcs3/Emu/Cell/Modules/cellOskDialog.h
- rpcs3/Emu/Io/GameTablet.cpp
- rpcs3/Emu/RSX/GL/glutils/capabilities.cpp
- rpcs3/Emu/RSX/GL/glutils/capabilities.h
- rpcs3/Emu/RSX/GSFrameBase.h
- rpcs3/Emu/RSX/Overlays/FriendsList/overlay_friends_list_dialog.cpp
- rpcs3/Emu/RSX/Overlays/FriendsList/overlay_friends_list_dialog.h
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu.cpp
- rpcs3/Emu/RSX/Overlays/HomeMenu/overlay_home_menu.h
- rpcs3/Emu/RSX/Overlays/Network/overlay_recvmessage_dialog.cpp
- rpcs3/Emu/RSX/Overlays/Network/overlay_recvmessage_dialog.h
- rpcs3/Emu/RSX/Overlays/Network/overlay_sendmessage_dialog.cpp
- rpcs3/Emu/RSX/Overlays/Network/overlay_sendmessage_dialog.h
- rpcs3/Emu/RSX/Overlays/Shaders/shader_loading_dialog.cpp
- rpcs3/Emu/RSX/Overlays/Shaders/shader_loading_dialog.h
- rpcs3/Emu/RSX/Overlays/Shaders/shader_loading_dialog_native.cpp
- rpcs3/Emu/RSX/Overlays/Shaders/shader_loading_dialog_native.h
- rpcs3/Emu/RSX/Overlays/Trophies/overlay_trophy_list_dialog.cpp
- rpcs3/Emu/RSX/Overlays/Trophies/overlay_trophy_list_dialog.h
- rpcs3/Emu/RSX/Overlays/overlay_animated_icon.cpp
- rpcs3/Emu/RSX/Overlays/overlay_animated_icon.h
- rpcs3/Emu/RSX/Overlays/overlay_animation.cpp
- rpcs3/Emu/RSX/Overlays/overlay_animation.h
- rpcs3/Emu/RSX/Overlays/overlay_checkbox.cpp
- rpcs3/Emu/RSX/Overlays/overlay_checkbox.h
- rpcs3/Emu/RSX/Overlays/overlay_compile_notification.cpp
- rpcs3/Emu/RSX/Overlays/overlay_compile_notification.h
- rpcs3/Emu/RSX/Overlays/overlay_controls.cpp
- rpcs3/Emu/RSX/Overlays/overlay_controls.h
- rpcs3/Emu/RSX/Overlays/overlay_edit_text.cpp
- rpcs3/Emu/RSX/Overlays/overlay_edit_text.hpp
- rpcs3/Emu/RSX/Overlays/overlay_fonts.cpp
- rpcs3/Emu/RSX/Overlays/overlay_fonts.h
- rpcs3/Emu/RSX/Overlays/overlay_list_view.cpp
- rpcs3/Emu/RSX/Overlays/overlay_list_view.hpp
- rpcs3/Emu/RSX/Overlays/overlay_loading_icon.hpp
- rpcs3/Emu/RSX/Overlays/overlay_manager.cpp
- rpcs3/Emu/RSX/Overlays/overlay_manager.h
- rpcs3/Emu/RSX/Overlays/overlay_media_list_dialog.cpp
- rpcs3/Emu/RSX/Overlays/overlay_media_list_dialog.h
- rpcs3/Emu/RSX/Overlays/overlay_message.cpp
- rpcs3/Emu/RSX/Overlays/overlay_message.h
- rpcs3/Emu/RSX/Overlays/overlay_message_dialog.cpp
- rpcs3/Emu/RSX/Overlays/overlay_message_dialog.h
- rpcs3/Emu/RSX/Overlays/overlay_osk.cpp
- rpcs3/Emu/RSX/Overlays/overlay_osk.h
- rpcs3/Emu/RSX/Overlays/overlay_osk_panel.cpp
- rpcs3/Emu/RSX/Overlays/overlay_osk_panel.h
- rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.cpp
- rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.h
- rpcs3/Emu/RSX/Overlays/overlay_progress_bar.cpp
- rpcs3/Emu/RSX/Overlays/overlay_progress_bar.hpp
- rpcs3/Emu/RSX/Overlays/overlay_save_dialog.cpp
- rpcs3/Emu/RSX/Overlays/overlay_save_dialog.h
- rpcs3/Emu/RSX/Overlays/overlay_select.cpp
- rpcs3/Emu/RSX/Overlays/overlay_select.h
- rpcs3/Emu/RSX/Overlays/overlay_slider.cpp
- rpcs3/Emu/RSX/Overlays/overlay_slider.h
- rpcs3/Emu/RSX/Overlays/overlay_trophy_notification.cpp
- rpcs3/Emu/RSX/Overlays/overlay_trophy_notification.h
- rpcs3/Emu/RSX/Overlays/overlay_user_list_dialog.cpp
- rpcs3/Emu/RSX/Overlays/overlay_user_list_dialog.h
- rpcs3/Emu/RSX/Overlays/overlays.cpp
- rpcs3/Emu/RSX/Overlays/overlays.h
- rpcs3/rpcs3qt/gl_gs_frame.cpp
- rpcs3/rpcs3qt/gl_gs_frame.h
- rpcs3/rpcs3qt/gs_frame.cpp
- rpcs3/rpcs3qt/gs_frame.h
- rpcs3/rpcs3qt/msg_dialog_frame.cpp
- rpcs3/rpcs3qt/msg_dialog_frame.h
- rpcs3/rpcs3qt/osk_dialog_frame.cpp
- rpcs3/rpcs3qt/osk_dialog_frame.h
- rpcs3/rpcs3qt/progress_dialog.cpp
- rpcs3/rpcs3qt/progress_dialog.h
- rpcs3/rpcs3qt/progress_indicator.cpp
- rpcs3/rpcs3qt/progress_indicator.h
- rpcs3/rpcs3qt/recvmessage_dialog_frame.cpp
- rpcs3/rpcs3qt/sendmessage_dialog_frame.cpp
- rpcs3/rpcs3qt/sendmessage_dialog_frame.h
- rpcs3/rpcs3qt/trophy_notification_helper.cpp

</details>



The RSX Overlay system provides a high-level framework for rendering interactive and non-interactive UI elements directly onto the game's display frame. This system emulates native PlayStation 3 system dialogs (OSK, Message Dialogs) and provides internal emulator utilities like performance metrics and trophy notifications.

## System Architecture

The overlay system is built on a hierarchy of classes that abstract drawing primitives into complex UI widgets. The `overlay_manager` acts as the central coordinator, maintaining a list of active overlays and managing their lifecycle and rendering order.

### Core Class Hierarchy

| Class | Description |
| :--- | :--- |
| `overlay` | Base class for all non-interactable UI elements. Defines `get_compiled()` for rendering [rpcs3/Emu/RSX/Overlays/overlays.h:42-64](). |
| `user_interface` | Extends `overlay` to add interactivity, handling button and keyboard events via an input loop [rpcs3/Emu/RSX/Overlays/overlays.h:67-151](). |
| `overlay_element` | The basic building block for UI widgets, containing position, size, text, and styling properties [rpcs3/Emu/RSX/Overlays/overlay_controls.h:177-256](). |
| `compiled_resource` | A container for processed draw commands (vertices, textures, shaders) ready for the RSX backend [rpcs3/Emu/RSX/Overlays/overlay_controls.h:104-175](). |

### Data Flow: From Logic to Vertices

The following diagram illustrates how high-level UI requests are transformed into renderable commands.

**UI Compilation Flow**
```mermaid
graph TD
    subgraph "Logic Space"
        A["overlay_manager"] -->|"update()"| B["overlay::update()"]
        B --> C["overlay::get_compiled()"]
    end

    subgraph "Entity Space"
        C --> D["overlay_element::get_compiled()"]
        D --> E["compiled_resource"]
        E --> F["compiled_resource::command"]
    end

    subgraph "Backend Space"
        F --> G["RSX Backend (Vulkan/GL)"]
        G --> H["GPU Command Buffer"]
    end

    "overlay_element" -- "Uses" --> "font"
    "overlay_element" -- "Uses" --> "image_info"
```
Sources: [rpcs3/Emu/RSX/Overlays/overlay_manager.cpp:1-50](), [rpcs3/Emu/RSX/Overlays/overlay_controls.cpp:25-175](), [rpcs3/Emu/RSX/Overlays/overlays.h:42-64]()

## Input Handling

Interactive overlays use `user_interface::run_input_loop` to intercept controller and keyboard events.

- **Pad Interception**: When an interactive overlay is active, it calls `input::SetIntercepted(true)` to prevent the game from receiving inputs [rpcs3/Emu/RSX/Overlays/overlays.cpp:101-104]().
- **Auto-Repeat**: Buttons like D-Pad directions support auto-repeat logic configured via `m_auto_repeat_ms_interval` [rpcs3/Emu/RSX/Overlays/overlays.cpp:127-142]().
- **Keyboard Hooking**: The OSK and other text-based dialogs can consume raw keyboard input via `KeyboardHandlerBase` [rpcs3/Emu/RSX/Overlays/overlays.cpp:182-218]().

Sources: [rpcs3/Emu/RSX/Overlays/overlays.cpp:75-223](), [rpcs3/Emu/RSX/Overlays/overlays.h:81-110]()

## System Dialogs

### On-Screen Keyboard (OSK)
The OSK dialog emulates `cellOskDialog`. It supports multiple input panels (Latin, Japanese, Cyrillic), character limits, and separate window modes.
- **Implementation**: `osk_dialog` class in `overlay_osk.cpp`.
- **Panel Management**: Panels are added via `add_panel` [rpcs3/Emu/RSX/Overlays/overlay_osk.cpp:156-167]() and navigated with `step_panel` [rpcs3/Emu/RSX/Overlays/overlay_osk.cpp:169-187]().
- **State Integration**: Managed by `osk_info` which tracks the dialog state from the HLE module [rpcs3/Emu/Cell/Modules/cellOskDialog.cpp:54-86]().
- **Closing Logic**: Supports termination via `Close(status)` which triggers a fade animation [rpcs3/Emu/RSX/Overlays/overlay_osk.cpp:27-75]().

### Message Dialogs
The `message_dialog` emulates `cellMsgDialog`, providing standard PS3-style alerts with "Yes/No" or "OK" buttons.
- **Layout**: Features a background, text display area, and a bottom bar for button prompts [rpcs3/Emu/RSX/Overlays/overlay_message_dialog.cpp:17-66]().
- **Progress Bars**: Supports up to two progress bars for installation or loading tasks [rpcs3/Emu/RSX/Overlays/overlay_message_dialog.cpp:34-38]().
- **Sound Effects**: Plays system sounds (OK/Error) upon display based on `MsgDialogType` [rpcs3/Emu/RSX/Overlays/overlay_message_dialog.cpp:239-242]().

Sources: [rpcs3/Emu/RSX/Overlays/overlay_osk.cpp:16-120](), [rpcs3/Emu/RSX/Overlays/overlay_message_dialog.cpp:17-134](), [rpcs3/Emu/Cell/Modules/cellOskDialog.cpp:220-250]()

## Performance Metrics Overlay

The `perf_metrics_overlay` provides real-time telemetry including FPS, frame times, and CPU/GPU utilization.
- **Detail Levels**: Configurable from `minimal` to `high` detail [rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.cpp:255-265]().
- **Graphs**: Implements `m_fps_graph` and `m_frametime_graph` using vertex arrays to visualize performance over time [rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.cpp:102-112]().
- **Layout**: Uses a quadrant-based system (`screen_quadrant`) to pin the overlay to corners of the screen [rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.cpp:139-157]().
- **Styling**: Colors are converted from hex codes via `convert_color_code` [rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.cpp:18-91]().

Sources: [rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.cpp:93-171](), [rpcs3/Emu/RSX/Overlays/overlay_perf_metrics.h:1-50]()

## Notification System

The system uses `message_item` objects managed within a `message` overlay to display transient notifications (e.g., "Trophy Earned", "Compiling Shaders").
- **Queue Management**: Messages are queued in `ready_set` and moved to `vis_set` when space is available [rpcs3/Emu/RSX/Overlays/overlay_message.cpp:190-212]().
- **Animations**: Items support fade-in and fade-out animations via `m_fade_in_animation` and `m_fade_out_animation` [rpcs3/Emu/RSX/Overlays/overlay_message.cpp:40-49]().
- **Positioning**: Supports pinning to any of the four screen corners via `message_pin_location` [rpcs3/Emu/RSX/Overlays/overlay_message.cpp:227-246]().

Sources: [rpcs3/Emu/RSX/Overlays/overlay_message.cpp:19-63](), [rpcs3/Emu/RSX/Overlays/overlay_message.cpp:190-247]()

## Game Display Frame (gs_frame)

The `gs_frame` is the Qt-based window that hosts the RSX output. It bridges the OS windowing system with the emulator's rendering backends.

**RSX to Window Integration**
```mermaid
classDiagram
    class GSFrameBase {
        <<interface>>
        +present_frame()
        +make_context()
        +flip()
    }
    class gs_frame {
        -m_renderer: video_renderer
        -m_progress_indicator: progress_indicator
        +showEvent()
        +paintEvent()
        +handle_cursor()
    }
    class RSXThread {
        +on_task()
        +flip_screen()
    }
    QWindow <|-- gs_frame
    GSFrameBase <|-- gs_frame
    gs_frame <-- RSXThread : Calls present_frame
```

- **Lifecycle**: Handles window creation, visibility changes, and fullscreen toggling [rpcs3/rpcs3qt/gs_frame.cpp:68-150]().
- **Cursor Management**: Implements logic to hide the mouse cursor during gameplay or when idle via `m_mousehide_timer` [rpcs3/rpcs3qt/gs_frame.cpp:129-148]().
- **Taskbar Integration**: Uses `progress_indicator` to show emulation progress (like shader compilation) on the OS taskbar [rpcs3/rpcs3qt/gs_frame.cpp:149]().
- **Shortcut Handling**: Manages game-window specific shortcuts via `shortcut_handler` [rpcs3/rpcs3qt/gs_frame.cpp:196-199]().

Sources: [rpcs3/rpcs3qt/gs_frame.cpp:68-150](), [rpcs3/rpcs3qt/gs_frame.h:20-53](), [rpcs3/Emu/RSX/GSFrameBase.h:1-40]()

## Resources and Styling

### Fonts
The `font` class handles TrueType font loading and glyph caching.
- **Codepages**: Glyphs are organized into 256-character codepages to support multi-language text [rpcs3/Emu/RSX/Overlays/overlay_fonts.cpp:20-43]().
- **Classification**: Fonts are classified into `language_class` (default, CJK, Hangul) to determine fallback strategies [rpcs3/Emu/RSX/Overlays/overlay_fonts.cpp:65-104]().
- **Fallbacks**: The system searches multiple directories (including `dev_flash`) for suitable fonts like `Arial.ttf` or `SCE-PS3-VR-R-LATIN.TTF` [rpcs3/Emu/RSX/Overlays/overlay_fonts.cpp:106-173]().

### Images and Icons
- **image_info**: Loads PNG/JPG resources using `stbi_load_from_memory` [rpcs3/Emu/RSX/Overlays/overlay_controls.cpp:118-121]().
- **resource_config**: Provides a registry of standard UI textures (button icons like `cross.png`, `circle.png`) and manages their loading from global or local paths [rpcs3/Emu/RSX/Overlays/overlay_controls.cpp:148-230]().
- **SDF Rendering**: Supports Signed Distance Field (SDF) functions for shapes like ellipses and rounded boxes [rpcs3/Emu/RSX/Overlays/overlay_controls.h:34-40]().

Sources: [rpcs3/Emu/RSX/Overlays/overlay_fonts.cpp:55-104](), [rpcs3/Emu/RSX/Overlays/overlay_controls.cpp:148-230](), [rpcs3/Emu/RSX/Overlays/overlay_controls.h:15-71]()

---

# Page: Developer and Debugging Tools

# Developer and Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/bin_patch.cpp
- Utilities/bin_patch.h
- Utilities/cheat_info.cpp
- Utilities/cheat_info.h
- Utilities/rXml.cpp
- Utilities/rXml.h
- rpcs3/Emu/Cell/Modules/cellRtc.cpp
- rpcs3/Emu/Cell/Modules/cellRtc.h
- rpcs3/Emu/Cell/Modules/sceNpTrophy.cpp
- rpcs3/Emu/Cell/Modules/sceNpTrophy.h
- rpcs3/Emu/GDB.cpp
- rpcs3/Emu/GDB.h
- rpcs3/Emu/Io/camera_config.cpp
- rpcs3/Emu/NP/rpcn_config.cpp
- rpcs3/Emu/NP/rpcn_config.h
- rpcs3/Emu/vfs_config.cpp
- rpcs3/Emu/vfs_config.h
- rpcs3/Loader/TROPUSR.cpp
- rpcs3/Loader/TROPUSR.h
- rpcs3/rpcs3qt/auto_pause_settings_dialog.cpp
- rpcs3/rpcs3qt/breakpoint_handler.cpp
- rpcs3/rpcs3qt/breakpoint_handler.h
- rpcs3/rpcs3qt/breakpoint_list.cpp
- rpcs3/rpcs3qt/breakpoint_list.h
- rpcs3/rpcs3qt/call_stack_list.cpp
- rpcs3/rpcs3qt/call_stack_list.h
- rpcs3/rpcs3qt/cheat_manager.cpp
- rpcs3/rpcs3qt/cheat_manager.h
- rpcs3/rpcs3qt/debugger_frame.cpp
- rpcs3/rpcs3qt/debugger_frame.h
- rpcs3/rpcs3qt/debugger_list.cpp
- rpcs3/rpcs3qt/debugger_list.h
- rpcs3/rpcs3qt/instruction_editor_dialog.cpp
- rpcs3/rpcs3qt/instruction_editor_dialog.h
- rpcs3/rpcs3qt/log_frame.cpp
- rpcs3/rpcs3qt/log_frame.h
- rpcs3/rpcs3qt/log_viewer.cpp
- rpcs3/rpcs3qt/log_viewer.h
- rpcs3/rpcs3qt/memory_string_searcher.cpp
- rpcs3/rpcs3qt/memory_viewer_panel.cpp
- rpcs3/rpcs3qt/memory_viewer_panel.h
- rpcs3/rpcs3qt/patch_creator_dialog.cpp
- rpcs3/rpcs3qt/patch_creator_dialog.h
- rpcs3/rpcs3qt/patch_manager_dialog.cpp
- rpcs3/rpcs3qt/patch_manager_dialog.h
- rpcs3/rpcs3qt/patch_manager_dialog.ui
- rpcs3/rpcs3qt/register_editor_dialog.cpp
- rpcs3/rpcs3qt/register_editor_dialog.h
- rpcs3/rpcs3qt/rsx_debugger.cpp
- rpcs3/rpcs3qt/rsx_debugger.h
- rpcs3/rpcs3qt/save_manager_dialog.cpp
- rpcs3/rpcs3qt/save_manager_dialog.h
- rpcs3/rpcs3qt/shortcut_dialog.cpp
- rpcs3/rpcs3qt/shortcut_dialog.h
- rpcs3/rpcs3qt/shortcut_dialog.ui
- rpcs3/rpcs3qt/shortcut_handler.cpp
- rpcs3/rpcs3qt/shortcut_handler.h
- rpcs3/rpcs3qt/shortcut_settings.cpp
- rpcs3/rpcs3qt/shortcut_settings.h
- rpcs3/rpcs3qt/syntax_highlighter.cpp
- rpcs3/rpcs3qt/syntax_highlighter.h
- rpcs3/rpcs3qt/trophy_manager_dialog.cpp
- rpcs3/rpcs3qt/trophy_manager_dialog.h
- rpcs3/rpcs3qt/user_manager_dialog.cpp
- rpcs3/rpcs3qt/user_manager_dialog.h
- rpcs3/rpcs3qt/vfs_dialog.cpp
- rpcs3/util/cpu_stats.cpp
- rpcs3/util/cpu_stats.hpp

</details>



RPCS3 provides a comprehensive suite of developer-facing tools integrated into the Qt-based GUI. These tools allow for real-time inspection of the emulated system state, including CPU registers, memory contents, RSX command streams, and system logs.

## Debugger Frame

The `debugger_frame` is the primary interface for CPU debugging. It consolidates disassembly views, register editors, call stacks, and breakpoint management into a single dockable widget [rpcs3/rpcs3qt/debugger_frame.cpp:57-61]().

### Components and Implementation
*   **Debugger List (`m_debugger_list`)**: Displays the disassembled instructions for the currently selected thread. It uses `CPUDisAsm` subclasses (like `PPUDisAsm` or `SPUDisAsm`) to decode instructions at specific memory addresses [rpcs3/rpcs3qt/debugger_list.cpp:22-26](). It supports specialized RSX command disassembly through `try_get_pc_of_x_cmds_backwards` [rpcs3/rpcs3qt/debugger_list.cpp:83-89]().
*   **Register Editor**: Displays the state of GPRs, FPRs, and special purpose registers. It allows real-time modification of register values through `register_editor_dialog` [rpcs3/rpcs3qt/register_editor_dialog.cpp:15-20]().
*   **Call Stack (`m_call_stack_list`)**: Visualizes the current execution chain by unwinding the stack based on the selected thread's architecture [rpcs3/rpcs3qt/call_stack_list.cpp:15-20]().
*   **Breakpoint List (`m_breakpoint_list`)**: Manages execution and memory breakpoints using the `breakpoint_handler` [rpcs3/rpcs3qt/debugger_frame.cpp:82-84]().

### Data Flow: Execution Control
When a user interacts with the debugger (e.g., clicking "Step"), the frame interacts with the `cpu_thread` flags to control the emulation loop.

| Action | Code Entity | Mechanism |
| :--- | :--- | :--- |
| **Pause** | `s_pause_flags` | Uses `cpu_flag::dbg_pause` and `cpu_flag::dbg_global_pause` [rpcs3/rpcs3qt/debugger_frame.cpp:44-46](). |
| **Step** | `DoStep()` | Triggers single instruction execution on the target `cpu_thread` [rpcs3/rpcs3qt/debugger_frame.cpp:169-170](). |
| **Update UI** | `UpdateUI()` | A `QTimer` periodically polls the `cpu_thread` state to refresh registers and disassembly [rpcs3/rpcs3qt/debugger_frame.cpp:64-66](). |

### Debugger System Architecture
Title: Debugger Component Interaction
```mermaid
graph TD
    subgraph "UI_Layer[rpcs3qt]"
        DF["debugger_frame"]
        DL["debugger_list"]
        RL["breakpoint_list"]
        CSL["call_stack_list"]
    end

    subgraph "Emulation_Core[Emu]"
        CT["cpu_thread"]
        VM["vm::memory"]
        BH["breakpoint_handler"]
    end

    DF --> DL
    DF --> RL
    DF --> CSL
    DL -- "disasm(pc)" --> PPUDA["PPUDisAsm"]
    DL -- "disasm(pc)" --> SPUDA["SPUDisAsm"]
    RL -- "Add/Remove" --> BH
    BH -- "Check" --> CT
    CT -- "Read/Write" --> VM
```
Sources: [rpcs3/rpcs3qt/debugger_frame.cpp:82-92](), [rpcs3/rpcs3qt/debugger_list.cpp:152-169](), [rpcs3/rpcs3qt/debugger_list.cpp:60-69]().

## Memory Viewer

The `memory_viewer_panel` provides a hex-editor style view of the emulated RAM. It supports different views based on the context (Global VM, SPU Local Store, or RSX memory) [rpcs3/rpcs3qt/memory_viewer_panel.cpp:34-56]().

*   **Address Translation**: Uses `vm::get_super_ptr` for PPU memory or direct offsets for SPU Local Store using `m_addr_mask` (e.g., `SPU_LS_SIZE - 1`) [rpcs3/rpcs3qt/memory_viewer_panel.cpp:58-63]().
*   **Image Preview**: Includes a "Raw Image Preview" mode interpreted via `color_format` (RGB, ARGB, RGBA, ABGR, G8, G32MAX) to help identify textures in memory [rpcs3/rpcs3qt/memory_viewer_panel.cpp:190-201]().
*   **Search**: Implements string and hex search patterns across the emulated address space.

Sources: [rpcs3/rpcs3qt/memory_viewer_panel.cpp:1-12](), [rpcs3/rpcs3qt/memory_viewer_panel.cpp:252-260]().

## RSX Debugger

The `rsx_debugger` is a specialized tool for inspecting the Graphics Command Processor. It allows developers to capture and analyze the FIFO command stream sent to the GPU [rpcs3/rpcs3qt/rsx_debugger.cpp:42-46]().

*   **GCM Printing**: Decodes NV47 hardware commands into human-readable strings using `gcm_printing.h` [rpcs3/rpcs3qt/rsx_debugger.cpp:5-8]().
*   **Buffer Inspection**: Displays the contents of Color Buffers (A-D), Depth Buffers, and Stencil Buffers via the `Buffer` class [rpcs3/rpcs3qt/rsx_debugger.cpp:130-136]().
*   **Draw Call Analysis**: Lists captured draw calls in `m_list_captured_draw_calls` to facilitate frame reconstruction analysis [rpcs3/rpcs3qt/rsx_debugger.cpp:113-120]().

Sources: [rpcs3/rpcs3qt/rsx_debugger.cpp:93-110](), [rpcs3/rpcs3qt/rsx_debugger.cpp:178-195]().

## Logging System

RPCS3 uses a high-performance asynchronous logging system. The GUI exposes this through the `log_frame` and `log_viewer`.

### Log Frame (`log_frame`)
The `log_frame` is a dockable widget that displays real-time output. It uses a `gui_listener` (inheriting from `logs::listener`) which pushes log packets into a lock-less queue (`lf_queue`) to avoid blocking emulation threads [rpcs3/rpcs3qt/log_frame.cpp:27-43](). It separates standard system logs from TTY (Teletype) output [rpcs3/rpcs3qt/log_frame.cpp:157-158]().

### Log Viewer (`log_viewer`)
The `log_viewer` is a standalone dialog for analyzing saved `.log` or compressed `.log.gz` files [rpcs3/rpcs3qt/log_viewer.cpp:164-182]().
*   **Syntax Highlighting**: Uses `LogHighlighter` to color-code log levels (Fatal, Error, Warning, etc.) [rpcs3/rpcs3qt/log_viewer.cpp:52-54]().
*   **Filtering**: Supports regex-based filtering (`m_filter_term`) and exclusion (`m_exclude_term`) [rpcs3/rpcs3qt/log_viewer.cpp:208-224]().

Sources: [rpcs3/rpcs3qt/log_frame.cpp:113-115](), [rpcs3/rpcs3qt/log_frame.cpp:55-85](), [rpcs3/rpcs3qt/log_viewer.cpp:28-30]().

## Patch and Cheat Managers

These managers allow for runtime modification of game code and data.

### Patch Manager (`patch_manager_dialog`)
Handles YAML-based patches (`patch.yml`). The `patch_engine` parses these files and applies binary modifications to the PPU executable memory [Utilities/bin_patch.cpp:122-125]().
*   **Patch Types**: Supports `jump`, `load`, `be32`, `alloc`, and `code_alloc` for injecting custom assembly or data [Utilities/bin_patch.h:33-60]().
*   **Configuration**: Supports configurable patches via `patch_config_value`, allowing ranges (`double_range`) or enumerations (`long_enum`) [Utilities/bin_patch.h:67-73]().

### Cheat Manager (`cheat_manager_dialog`)
Manages game cheats, supporting runtime memory modification and script-based address resolution.

### Patch Engine Logic
Title: Patch Engine Data Flow
```mermaid
graph LR
    subgraph "Filesystem"
        PY["patch.yml"]
        PC["patch_config.yml"]
    end

    subgraph "Patch_Engine[Utilities/bin_patch.cpp]"
        PE["patch_engine::load"]
        PM["patch_map"]
        PA["patch_engine::apply"]
    end

    subgraph "Emu_Core"
        VM["vm::memory"]
    end

    PY --> PE
    PC --> PE
    PE --> PM
    PM --> PA
    PA -- "mem_translate()" --> VM
```
Sources: [Utilities/bin_patch.cpp:162-175](), [Utilities/bin_patch.cpp:218-222](), [rpcs3/rpcs3qt/patch_manager_dialog.cpp:209-215]().

## Other Developer Dialogs

| Tool | Class Name | Key Functionality |
| :--- | :--- | :--- |
| **Instruction Editor** | `instruction_editor_dialog` | Re-assembles instructions at a given PC using `util/asm.hpp` [rpcs3/rpcs3qt/debugger_frame.cpp:3](). |
| **Trophy Manager** | `trophy_manager_dialog` | Inspects and manages `sceNpTrophy` data, including `TROPUSR.DAT` [rpcs3/rpcs3qt/trophy_manager_dialog.cpp:48-54](). |
| **Save Manager** | `save_manager_dialog` | Manages `dev_hdd0/home/USR/savedata` contents and `PARAM.SFO` metadata [rpcs3/rpcs3qt/save_manager_dialog.cpp:53-61](). |
| **VFS Dialog** | `vfs_dialog` | Configures virtual file system mount points and path mappings [rpcs3/rpcs3qt/vfs_dialog.cpp:1-5](). |

Sources: [rpcs3/rpcs3qt/debugger_frame.cpp:1-12](), [rpcs3/Emu/Cell/Modules/sceNpTrophy.cpp:108-112](), [rpcs3/rpcs3qt/save_manager_dialog.cpp:35-44]().

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci/build-mac.sh
- .ci/deploy-mac.sh
- .ci/optimize-mac.sh
- .ci/setup-windows.sh
- .github/workflows/rpcs3.yml
- .gitignore
- .gitmodules
- 3rdparty/CMakeLists.txt
- 3rdparty/MoltenVK/CMakeLists.txt
- 3rdparty/llvm/CMakeLists.txt
- BUILDING.md
- CMakeLists.txt
- buildfiles/msvc/rpcs3_default.props
- rpcs3.sln
- rpcs3/CMakeLists.txt
- rpcs3/Emu/CMakeLists.txt
- rpcs3/emucore.vcxproj
- rpcs3/emucore.vcxproj.filters
- rpcs3/rpcs3.plist.in
- rpcs3/rpcs3.vcxproj
- rpcs3/rpcs3.vcxproj.filters
- rpcs3/rpcs3_version.cpp
- rpcs3/rpcs3_version.h
- rpcs3/rpcs3qt/CMakeLists.txt

</details>



The RPCS3 build system is a multi-platform infrastructure designed to manage complex dependencies (like LLVM and Qt) and provide consistent binaries across Windows, Linux, macOS, and FreeBSD. It supports both a cross-platform CMake-based workflow and a native Visual Studio solution for Windows developers.

## Overview

RPCS3 utilizes a hierarchical build configuration where the emulation core, UI components, and third-party dependencies are decoupled into distinct targets.

### Build System Entry Points

```mermaid
graph TD
    Developer["Developer"] --> BuildSystem{"Choose Build System"}
    
    BuildSystem -->|"Cross-platform"| CMake["CMake Build System"]
    BuildSystem -->|"Windows only"| VisualStudio["Visual Studio Solution"]
    
    CMake --> CMakeRoot["CMakeLists.txt"]
    CMakeRoot --> CMakeGenerate["cmake -B build -G <generator>"]
    CMakeGenerate --> Ninja["Ninja"]
    CMakeGenerate --> VSGen["Visual Studio Generator"]
    
    VisualStudio --> VSSolution["rpcs3.sln"]
    VSSolution --> EmuCoreProj["emucore.vcxproj"]
    VSSolution --> RPCS3Proj["rpcs3.vcxproj"]
    
    BuildTargets["Build Targets"]
    Ninja --> BuildTargets
    VSGen --> BuildTargets
    EmuCoreProj --> BuildTargets
    RPCS3Proj --> BuildTargets
    
    BuildTargets --> rpcs3_emu["rpcs3_emu (Static Lib)"]
    BuildTargets --> rpcs3_ui["rpcs3_ui (Static Lib)"]
    BuildTargets --> rpcs3_lib["rpcs3_lib (Static Lib)"]
    BuildTargets --> rpcs3_exe["rpcs3 (Executable)"]
    
    rpcs3_emu --> rpcs3_lib
    rpcs3_ui --> rpcs3_lib
    rpcs3_lib --> rpcs3_exe
```

Sources: [CMakeLists.txt:1-10](), [rpcs3/CMakeLists.txt:44-101](), [rpcs3/emucore.vcxproj:1-24](), [rpcs3/rpcs3.vcxproj:1-17]()

## Build System Architecture

### Cross-Platform CMake
The CMake infrastructure is the primary build system for Linux, macOS, and CI environments. It enforces modern compiler requirements, specifically requiring at least **GCC 13** or **Clang 19.0** [CMakeLists.txt:15-23](). The system manages the complex linking of the `rpcs3_emu` core library [rpcs3/Emu/CMakeLists.txt:1-22]() with the `rpcs3_ui` layer (defined in `rpcs3qt`) [rpcs3/CMakeLists.txt:35-38]().

For more information on CMake targets and compiler flags, see **[Project Structure and Dependencies](#4.1)**.

### Visual Studio (Windows)
For Windows development, RPCS3 maintains a native `rpcs3.sln` solution. This system uses MSBuild property sheets like `common_default.props` and `rpcs3_default.props` [rpcs3/rpcs3.vcxproj:17-43]() to synchronize settings across the `emucore` static library [rpcs3/emucore.vcxproj:24]() and the main `rpcs3` application [rpcs3/rpcs3.vcxproj:27](). It relies on the `QTDIR` environment variable to locate the Qt framework for include paths and library linking [rpcs3/rpcs3.vcxproj:72]().

## Dependency Management

RPCS3 manages a vast array of dependencies through Git submodules and CMake options. The `3rdparty/CMakeLists.txt` file acts as the central hub for integrating external libraries [3rdparty/CMakeLists.txt:1-230]().

| Category | Key Entities | Role |
| :--- | :--- | :--- |
| **JIT/CPU** | `LLVM`, `asmjit` | PowerPC and SPU recompilation backends [3rdparty/CMakeLists.txt:209](). |
| **Graphics** | `Vulkan`, `glslang` | Rendering API and shader compilation [3rdparty/CMakeLists.txt:92-157](). |
| **UI/App** | `Qt6`, `yaml-cpp` | GUI framework and configuration serialization [3rdparty/CMakeLists.txt:95](). |
| **Audio/IO** | `SDL3`, `cubeb`, `libusb` | Cross-platform input, audio, and USB handling [3rdparty/CMakeLists.txt:53-213](). |

Dependencies can be toggled between "Built-in" (submodule) and "System" (OS-provided) via CMake options such as `USE_SYSTEM_ZLIB` or `USE_SYSTEM_CURL` [CMakeLists.txt:42-59]().

For a full list of libraries and their integration points, see **[Project Structure and Dependencies](#4.1)**.

## CI/CD and Automation

The project employs a robust CI/CD pipeline primarily hosted on GitHub Actions [.github/workflows/rpcs3.yml:1-11]().

### Continuous Integration Workflow

```mermaid
graph LR
    subgraph "Natural Language Space"
    BuildProcess["Build Process"]
    TestProcess["Testing"]
    DeployProcess["Deployment"]
    end

    subgraph "Code Entity Space"
    YML[".github/workflows/rpcs3.yml"]
    BuildLinux["/rpcs3/.ci/build-linux.sh"]
    BuildMac[".ci/build-mac.sh"]
    VersionCPP["rpcs3/rpcs3_version.cpp"]
    end

    BuildProcess -.-> YML
    YML --> BuildLinux
    YML --> BuildMac
    TestProcess -.-> BuildLinux
    BuildLinux -- "Extracts Version" --> VersionCPP
    VersionCPP --> DeployProcess
```

Sources: [.github/workflows/rpcs3.yml:25-53](), [.ci/build-mac.sh:1-10](), [rpcs3/rpcs3_version.cpp:1-5]()

The pipeline automates:
*   **Multi-Platform Compilation**: Linux (AppImage), Windows, and macOS (Bundle) [.github/workflows/rpcs3.yml:25-135]().
*   **Architecture Support**: x86_64 and AArch64 (ARM) builds for Linux and macOS [.github/workflows/rpcs3.yml:42-49]().
*   **Automated Releases**: Successful master branch builds trigger `github-upload.sh` to push artifacts to dedicated binary repositories [.github/workflows/rpcs3.yml:96-109]().

For details on the deployment scripts and build environments, see **[CI/CD and Multi-Platform Builds](#4.2)**.

## Child Pages
*   **[Project Structure and Dependencies](#4.1)**: Deep dive into CMake targets, Visual Studio projects, and the 3rdparty library integration.
*   **[CI/CD and Multi-Platform Builds](#4.2)**: Detailed explanation of the GitHub Actions pipeline, platform-specific build scripts, and versioning logic.

Sources: [CMakeLists.txt:1-140](), [rpcs3/CMakeLists.txt:1-172](), [rpcs3/Emu/CMakeLists.txt:1-253](), [3rdparty/CMakeLists.txt:1-230](), [.github/workflows/rpcs3.yml:1-200](), [BUILDING.md:1-150]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- 3rdparty/7zip/CMakeLists.txt
- 3rdparty/CMakeLists.txt
- 3rdparty/OpenAL/openal-soft.vcxproj
- 3rdparty/discord-rpc/CMakeLists.txt
- 3rdparty/feralinteractive/CMakeLists.txt
- 3rdparty/glslang/CMakeLists.txt
- 3rdparty/glslang/glslang.vcxproj
- 3rdparty/hidapi/CMakeLists.txt
- 3rdparty/libpng/CMakeLists.txt
- 3rdparty/libsdl-org/SDL.vcxproj
- 3rdparty/libsdl-org/SDL.vcxproj.filters
- 3rdparty/llvm/llvm_build.vcxproj
- 3rdparty/llvm/llvm_build_clang_cl.vcxproj
- 3rdparty/miniupnp/CMakeLists.txt
- 3rdparty/protobuf/CMakeLists.txt
- 3rdparty/protobuf/protobuf_build.vcxproj
- 3rdparty/qt6.cmake
- 3rdparty/rtmidi/CMakeLists.txt
- 3rdparty/zlib/CMakeLists.txt
- 3rdparty/zstd/CMakeLists.txt
- CMakeLists.txt
- buildfiles/cmake/ConfigureCompiler.cmake
- buildfiles/cmake/FindFFMPEG.cmake
- buildfiles/cmake/FindWayland.cmake
- buildfiles/msvc/common_default.props
- buildfiles/msvc/common_default_clang_cl.props
- buildfiles/msvc/rpcs3_default.props
- rpcs3.sln
- rpcs3/CMakeLists.txt
- rpcs3/Emu/Audio/Cubeb/CubebBackend.cpp
- rpcs3/Emu/Audio/Cubeb/CubebBackend.h
- rpcs3/Emu/Audio/FAudio/FAudioBackend.cpp
- rpcs3/Emu/Audio/FAudio/FAudioBackend.h
- rpcs3/Emu/Audio/Null/NullAudioBackend.h
- rpcs3/Emu/Audio/XAudio2/XAudio2Backend.cpp
- rpcs3/Emu/Audio/XAudio2/XAudio2Backend.h
- rpcs3/Emu/CMakeLists.txt
- rpcs3/Emu/RSX/Program/SPIRVCommon.cpp
- rpcs3/Emu/RSX/Program/SPIRVCommon.h
- rpcs3/emucore.vcxproj
- rpcs3/emucore.vcxproj.filters
- rpcs3/rpcs3.vcxproj
- rpcs3/rpcs3.vcxproj.filters
- rpcs3/rpcs3qt/CMakeLists.txt

</details>



This document describes RPCS3's project organization, build system architecture, and dependency management. It covers the directory structure, CMake configuration, Visual Studio project files, and how third-party libraries are integrated into the build.

---

## Directory Structure

RPCS3's codebase is organized into several top-level directories that separate concerns:

```
rpcs3/
├── 3rdparty/          # Third-party dependencies and submodules
├── bin/               # Runtime resources (icons, configs)
├── buildfiles/        # Build system configuration (CMake modules, MSVC props)
├── rpcs3/             # Main source tree
│   ├── Crypto/        # Encryption/decryption (AES, SHA, Key Vault)
│   ├── Emu/           # Emulation core
│   │   ├── Audio/     # Audio backends (Cubeb, FAudio, XAudio2)
│   │   ├── Cell/      # Cell processor emulation (PPU, SPU, LV2 syscalls)
│   │   ├── CPU/       # CPU infrastructure and JIT backends
│   │   ├── Io/        # Input/output handlers (Pad, Keyboard, Mouse)
│   │   ├── Memory/    # Virtual memory management (VM)
│   │   ├── NP/        # Network/PSN emulation (RPCN)
│   │   └── RSX/       # Graphics emulation (Vulkan, OpenGL backends)
│   ├── Input/         # Input device handlers (DualSense, SDL, XInput)
│   ├── Loader/        # File format loaders (ELF, SELF, PKG, ISO)
│   ├── rpcs3qt/       # Qt-based GUI components
│   ├── tests/         # Unit tests (GTest)
│   └── util/          # Core utility functions
├── Utilities/         # Low-level cross-platform utilities (Thread, File, Mutex)
└── CMakeLists.txt     # Root CMake configuration
```

**Sources:** [CMakeLists.txt:10-137](), [rpcs3/CMakeLists.txt:34-40](), [rpcs3/Emu/CMakeLists.txt:1-224](), [rpcs3/rpcs3qt/CMakeLists.txt:1-181]()

---

## Build Target Architecture

RPCS3 is structured as multiple build targets with a clear dependency hierarchy. The main executable depends on a library layer which in turn bridges the UI and the Emulation core.

### Dependency Graph

```mermaid
graph TB
    rpcs3["rpcs3<br/>(executable)"]
    rpcs3_lib["rpcs3_lib<br/>(static library)"]
    rpcs3_ui["rpcs3_ui<br/>(static library)"]
    rpcs3_emu["rpcs3_emu<br/>(static library)"]
    
    Utilities["Utilities<br/>(source files)"]
    Input["Input handlers<br/>(source files)"]
    
    rpcs3 --> rpcs3_lib
    rpcs3_lib --> rpcs3_ui
    rpcs3_lib --> rpcs3_emu
    rpcs3_ui --> rpcs3_emu
    rpcs3_ui --> Input
    rpcs3_emu --> Utilities
    
    subgraph "Third-Party Dependencies"
        Qt6["Qt6"]
        LLVM["LLVM"]
        Vulkan["Vulkan"]
        SDL3["SDL3"]
        FFmpeg["FFmpeg"]
        Cubeb["Cubeb"]
        Other["Others<br/>(yaml-cpp, zlib, etc)"]
    end
    
    rpcs3_ui --> Qt6
    rpcs3_emu --> LLVM
    rpcs3_emu --> Vulkan
    rpcs3_emu --> SDL3
    rpcs3_emu --> Cubeb
    rpcs3_emu --> Other
    rpcs3_lib --> Other
```

### Build Targets

| Target | Type | Purpose | Key Definition |
|--------|------|---------|-----------|
| `rpcs3` | Executable | Main application entry point (main.cpp) | [rpcs3/CMakeLists.txt:101-116]() |
| `rpcs3_lib` | Static Library | Linker target combining UI and Emu core | [rpcs3/CMakeLists.txt:45-71]() |
| `rpcs3_ui` | Static Library | Qt-based UI and input handling | [rpcs3/rpcs3qt/CMakeLists.txt:1-181]() |
| `rpcs3_emu` | Static Library | Core PS3 emulation logic | [rpcs3/Emu/CMakeLists.txt:1-22]() |

**Sources:** [rpcs3/CMakeLists.txt:45-121](), [rpcs3/rpcs3qt/CMakeLists.txt:1-226](), [rpcs3/Emu/CMakeLists.txt:1-224]()

---

## Build System Overview

### CMake Configuration Hierarchy

The CMake system is modular, with the root file delegating to subdirectories and specialized modules for compiler and dependency setup.

```mermaid
graph TB
    root["CMakeLists.txt"]
    third["3rdparty/CMakeLists.txt"]
    rpcs3_root["rpcs3/CMakeLists.txt"]
    emu["rpcs3/Emu/CMakeLists.txt"]
    ui["rpcs3/rpcs3qt/CMakeLists.txt"]
    
    root --> third
    root --> rpcs3_root
    rpcs3_root --> emu
    rpcs3_root --> ui
    
    subgraph "Configuration Modules"
        compiler["buildfiles/cmake/ConfigureCompiler.cmake"]
        qt["3rdparty/qt6.cmake"]
        gitver["rpcs3/git-version.cmake"]
    end
    
    root --> compiler
    rpcs3_root --> qt
    rpcs3_root --> gitver
```

### Root CMakeLists.txt Configuration

The root [CMakeLists.txt:1-140]() establishes fundamental build requirements and user-configurable options:

- **Compiler Requirements**: Minimum GCC-13 or Clang-19.0 is enforced ([CMakeLists.txt:15-23]()).
- **Platform Check**: Only 64-bit platforms are supported ([CMakeLists.txt:92-94]()).
- **Build Options**: Features like JIT, Vulkan, and system library preferences are toggled here ([CMakeLists.txt:31-65]()).

**Key Build Options:**

| Option | Default | Purpose |
|--------|---------|---------|
| `WITH_LLVM` | ON | Enable usage of LLVM for JIT recompilation |
| `USE_VULKAN` | ON | Enable Vulkan rendering backend |
| `USE_SDL` | ON | Enable SDL3-based input and audio |
| `USE_LTO` | ON | Use Link-Time Optimization |
| `USE_SYSTEM_*` | Varies | Prefer system-installed libraries over 3rdparty submodules |

**Sources:** [CMakeLists.txt:1-140]()

---

## Compiler Configuration

RPCS3's compiler configuration is centralized in `ConfigureCompiler.cmake`, applying platform-specific flags and optimizations.

### MSVC Configuration (Windows)

For MSVC builds, the following compiler options are applied to handle RPCS3's complex template usage and requirements:

- **Optimization**: Uses `/MP` for multi-processor compilation ([CMakeLists.txt:89-91]()).
- **Standards**: Enforces C++23 ([rpcs3/CMakeLists.txt:11]()).
- **Character Set**: Enforces `/utf-8` and Unicode ([CMakeLists.txt:101-103](), [rpcs3/rpcs3.vcxproj:26]()).
- **Constexpr**: Evaluates complex compile-time logic with increased step limits ([rpcs3/rpcs3.vcxproj:73]()).

### GCC/Clang Configuration (Unix-like)

Architecture-specific flags are applied to leverage modern CPU instructions:

- **Optimization**: `-march=native` is used for local builds by default ([CMakeLists.txt:31]()).
- **LTO**: Link-Time Optimization is enabled via `-flto` unless explicitly disabled ([CMakeLists.txt:107-120]()).
- **Warnings**: Strict warning levels are enforced, often treating specific warnings as errors ([buildfiles/cmake/ConfigureCompiler.cmake:47-79]()).

**Sources:** [CMakeLists.txt:1-140](), [rpcs3/CMakeLists.txt:1-24](), [rpcs3/rpcs3.vcxproj:71-80](), [buildfiles/cmake/ConfigureCompiler.cmake:1-108]()

---

## Visual Studio Project Structure

For Windows development, RPCS3 maintains a complex Visual Studio solution ([rpcs3.sln:1-110]()) consisting of the main application, rendering backends, and numerous third-party dependencies.

### Solution Project Mapping

```mermaid
graph TB
    subgraph "Main Executable"
        rpcs3_proj["rpcs3.vcxproj"]
    end

    subgraph "Core Libraries"
        emucore["emucore.vcxproj"]
        gl_render["GLGSRender.vcxproj"]
        vk_render["VKGSRender.vcxproj"]
    end

    subgraph "Build Utilities"
        llvm_build["llvm_build.vcxproj"]
        proto_build["protobuf_build.vcxproj"]
    end

    subgraph "Third-Party"
        asmjit["asmjit.vcxproj"]
        zlib["zlib.vcxproj"]
        libpng["libpng.vcxproj"]
        curl["libcurl.vcxproj"]
    end

    rpcs3_proj --> emucore
    rpcs3_proj --> gl_render
    rpcs3_proj --> vk_render
    emucore --> llvm_build
    emucore --> proto_build
    emucore --> asmjit
```

### Key Visual Studio Projects

| Project | Target Type | Role | File Path |
|---------|-------------|------|-----------|
| `rpcs3` | Application | Application entry and Qt GUI glue | [rpcs3/rpcs3.vcxproj]() |
| `emucore` | Static Library | The heart of the emulator (PPU, SPU, LV2) | [rpcs3/emucore.vcxproj]() |
| `llvm_build` | Utility | Orchestrates the build of LLVM from source | [3rdparty/llvm/llvm_build.vcxproj]() |
| `VKGSRender` | Static Library | Vulkan-specific RSX implementation | [rpcs3/VKGSRender.vcxproj]() |

**Sources:** [rpcs3.sln:1-110](), [rpcs3/rpcs3.vcxproj:1-61](), [rpcs3/emucore.vcxproj:1-60]()

---

## Dependency Management

RPCS3 relies on a vast array of third-party libraries, integrated primarily via Git submodules and CMake's `add_subdirectory` mechanism.

### Dependency Integration Methods

```mermaid
graph LR
    subgraph "3rdparty Submodules"
        LLVM_sub["3rdparty/llvm/llvm"]
        SDL_sub["3rdparty/libsdl-org/SDL"]
        Vulkan_sub["3rdparty/GPUOpen/VMA"]
        Protobuf_sub["3rdparty/protobuf/protobuf"]
    end

    subgraph "Integration Layer"
        C_3rd["3rdparty/CMakeLists.txt"]
    end

    subgraph "Consuming Targets"
        T_Emu["rpcs3_emu"]
        T_UI["rpcs3_ui"]
    end

    LLVM_sub --> C_3rd
    SDL_sub --> C_3rd
    Vulkan_sub --> C_3rd
    Protobuf_sub --> C_3rd

    C_3rd --> T_Emu
    C_3rd --> T_UI
```

### Core Dependencies Table

| Dependency | Purpose | Integration File | Submodule Path |
|------------|---------|------------------|----------------|
| **LLVM** | JIT Recompilation (PPU/SPU) | [CMakeLists.txt:32-34]() | `3rdparty/llvm/llvm` |
| **Vulkan** | Modern Graphics API | [3rdparty/CMakeLists.txt:156-206]() | `3rdparty/GPUOpen/VulkanMemoryAllocator` |
| **SDL3** | Input, Audio, Camera | [3rdparty/CMakeLists.txt:212-242]() | `3rdparty/libsdl-org/SDL` |
| **Protobuf** | Savestate/Config Serialization | [3rdparty/CMakeLists.txt:29-30]() | `3rdparty/protobuf/protobuf` |
| **yaml-cpp** | Configuration (YAML) | [3rdparty/CMakeLists.txt:94-96]() | `3rdparty/yaml-cpp/yaml-cpp` |
| **Cubeb** | Cross-platform Audio | [3rdparty/CMakeLists.txt:127-134]() | `3rdparty/cubeb/cubeb` |
| **wolfSSL** | PSN/Network Security | [3rdparty/CMakeLists.txt:58-59]() | `3rdparty/wolfssl/wolfssl` |
| **libcurl** | HTTP Downloads (Updates/RPCN) | [3rdparty/CMakeLists.txt:42-43]() | `3rdparty/curl/curl` |

### Rendering Backends and Dependencies

RPCS3 supports multiple rendering backends, each with its own dependency chain:

- **Vulkan**: Requires the Vulkan SDK and `glslang` for shader compilation ([3rdparty/CMakeLists.txt:91-92](), [3rdparty/CMakeLists.txt:156-206]()).
- **OpenGL**: Integrated via system libraries and 3rdparty `GL` headers ([3rdparty/CMakeLists.txt:98-118]()).
- **SPIR-V**: Common shader infrastructure used by both Vulkan and modern OpenGL backends ([rpcs3/Emu/RSX/Program/SPIRVCommon.cpp:1-203]()).

**Sources:** [3rdparty/CMakeLists.txt:1-399](), [.gitmodules:1-115](), [rpcs3/Emu/RSX/Program/SPIRVCommon.cpp:1-203]()

---

## Compiler and Build Flags

### Preprocessor Definitions

Key definitions used across the project to control feature availability and platform behavior:

- `HAVE_VULKAN`: Set when Vulkan support is enabled ([rpcs3/rpcs3.vcxproj:80](), [3rdparty/CMakeLists.txt:188]()).
- `HAVE_SDL3`: Set when using the SDL3 input handler ([rpcs3/emucore.vcxproj:45](), [3rdparty/CMakeLists.txt:219]()).
- `CURL_STATICLIB`: Used for static linking of the curl library ([rpcs3/emucore.vcxproj:45]()).
- `WOLFSSL_USER_SETTINGS`: Enables custom configuration for the wolfSSL library ([rpcs3/emucore.vcxproj:45]()).

### Build Time Versioning

RPCS3 uses a custom script to generate version information from the Git repository. This ensures every build has a unique identifier including the branch and commit hash.

- **CMake**: `gen_git_version()` is called during configuration ([rpcs3/CMakeLists.txt:41]()).
- **MSVC**: A `PreBuildEvent` runs `git-version-gen.cmd` ([rpcs3/emucore.vcxproj:51-54]()).

**Sources:** [rpcs3/CMakeLists.txt:41](), [rpcs3/emucore.vcxproj:51-54](), [rpcs3/rpcs3.vcxproj:80](), [3rdparty/CMakeLists.txt:188](), [3rdparty/CMakeLists.txt:219]()

---

# Page: CI/CD and Multi-Platform Builds

# CI/CD and Multi-Platform Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci/build-freebsd.sh
- .ci/build-linux-aarch64.sh
- .ci/build-linux.sh
- .ci/build-mac.sh
- .ci/build-windows-clang.sh
- .ci/deploy-linux.sh
- .ci/deploy-mac.sh
- .ci/deploy-windows-clang.sh
- .ci/deploy-windows.sh
- .ci/docker.env
- .ci/get_keys-windows.sh
- .ci/github-upload.sh
- .ci/install-freebsd.sh
- .ci/optimize-mac.sh
- .ci/setup-windows.sh
- .github/workflows/rpcs3.yml
- 3rdparty/DetectArchitecture.cmake
- 3rdparty/MoltenVK/CMakeLists.txt
- 3rdparty/llvm/CMakeLists.txt
- BUILDING.md
- buildfiles/msvc/rpcs3_debug.props
- buildfiles/msvc/rpcs3_release.props
- rpcs3/rpcs3.plist.in
- rpcs3/rpcs3_version.cpp
- rpcs3/rpcs3_version.h

</details>



## Purpose and Scope

This document describes RPCS3's continuous integration and deployment infrastructure, covering automated build processes for Windows, Linux, macOS, and FreeBSD across multiple architectures (x86_64, ARM64). It details the GitHub Actions workflows, platform-specific build scripts, dependency management, caching strategies, and artifact deployment mechanisms.

For information about project structure and CMake configuration, see [Project Structure and Dependencies](#4.1).

## CI/CD Architecture Overview

RPCS3's CI/CD system is primarily based on GitHub Actions. The system automatically builds RPCS3 for several distinct platform configurations on every pull request and master branch push.

### Build Matrix

The CI pipeline executes the following build configurations:

| Platform | Architecture | Compiler | Runner | Deploy |
|----------|-------------|----------|--------|--------|
| Linux | x86_64 | Clang | ubuntu-24.04 | Yes |
| Linux | x86_64 | GCC | ubuntu-24.04 | No |
| Linux | ARM64 | Clang | ubuntu-24.04-arm | Yes |
| Linux | ARM64 | GCC | ubuntu-24.04-arm | No |
| macOS | x86_64 (Intel) | Clang | macos-15-intel | Yes |
| macOS | ARM64 (Apple Silicon) | Clang | macos-15 | Yes |
| Windows | x86_64 | MSVC | windows-2025 | Yes |
| Windows | x86_64 | Clang | windows-2025 | No |
| Windows | ARM64 | Clang | windows-11-arm | Yes |
| FreeBSD | x86_64 | Clang | FreeBSD VM | No |

Sources: [.github/workflows/rpcs3.yml:25-52](), [.github/workflows/rpcs3.yml:121-134](), [.github/workflows/rpcs3.yml:226-242](), [.github/workflows/rpcs3.yml:345-368](), [.github/workflows/rpcs3.yml:450-464]()

### Workflow Orchestration

Title: CI/CD Workflow Orchestration
```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to master"]
        PR["Pull Request"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "GitHub Actions"
        WORKFLOW["rpcs3.yml Workflow"]
        
        LINUX_JOB["Linux_Build Job"]
        MAC_JOB["Mac_Build Job"]
        WIN_JOB["Windows_Build Job"]
        WIN_CLANG_JOB["Windows_Build_Clang Job"]
        FREEBSD_JOB["FreeBSD_Build Job"]
    end
    
    subgraph "Build Matrix"
        LINUX_X64_CLANG["ubuntu-24.04<br/>x86_64 clang"]
        LINUX_X64_GCC["ubuntu-24.04<br/>x86_64 gcc"]
        LINUX_ARM_CLANG["ubuntu-24.04-arm<br/>ARM64 clang"]
        LINUX_ARM_GCC["ubuntu-24.04-arm<br/>ARM64 gcc"]
        
        MAC_INTEL["macos-15-intel<br/>Intel"]
        MAC_ARM["macos-15<br/>Apple Silicon"]
        
        WIN_MSVC["windows-2025<br/>x86_64 MSVC"]
        WIN_CLANG_X64["windows-2025<br/>x86_64 Clang"]
        WIN_CLANG_ARM["windows-11-arm<br/>ARM64 Clang"]
        
        FREEBSD["FreeBSD VM<br/>clang"]
    end
    
    subgraph "Artifact Repositories"
        LINUX_REPO["rpcs3-binaries-linux"]
        LINUX_ARM_REPO["rpcs3-binaries-linux-arm64"]
        MAC_REPO["rpcs3-binaries-mac"]
        MAC_ARM_REPO["rpcs3-binaries-mac-arm64"]
        WIN_REPO["rpcs3-binaries-win"]
        WIN_ARM_REPO["rpcs3-binaries-win-arm64"]
    end
    
    PUSH --> WORKFLOW
    PR --> WORKFLOW
    MANUAL --> WORKFLOW
    
    WORKFLOW --> LINUX_JOB
    WORKFLOW --> MAC_JOB
    WORKFLOW --> WIN_JOB
    WORKFLOW --> WIN_CLANG_JOB
    WORKFLOW --> FREEBSD_JOB
    
    LINUX_JOB --> LINUX_X64_CLANG
    LINUX_JOB --> LINUX_X64_GCC
    LINUX_JOB --> LINUX_ARM_CLANG
    LINUX_JOB --> LINUX_ARM_GCC
    
    MAC_JOB --> MAC_INTEL
    MAC_JOB --> MAC_ARM
    
    WIN_JOB --> WIN_MSVC
    WIN_CLANG_JOB --> WIN_CLANG_X64
    WIN_CLANG_JOB --> WIN_CLANG_ARM
    
    FREEBSD_JOB --> FREEBSD
    
    LINUX_X64_CLANG -.master only.-> LINUX_REPO
    LINUX_ARM_CLANG -.master only.-> LINUX_ARM_REPO
    MAC_INTEL -.master only.-> MAC_REPO
    MAC_ARM -.master only.-> MAC_ARM_REPO
    WIN_MSVC -.master only.-> WIN_REPO
    WIN_CLANG_ARM -.master only.-> WIN_ARM_REPO
```

Sources: [.github/workflows/rpcs3.yml:1-23](), [.github/workflows/rpcs3.yml:36-47](), [.github/workflows/rpcs3.yml:127-132](), [.github/workflows/rpcs3.yml:240-241](), [.github/workflows/rpcs3.yml:426-427]()

## Build Triggers and Workflow Control

### Event Configuration

The CI workflow triggers on three event types:
- **Push to master**: Full build with artifact deployment to release repositories [.github/workflows/rpcs3.yml:7-9]().
- **Pull requests**: Full build matrix for validation, no deployment [.github/workflows/rpcs3.yml:10]().
- **Manual dispatch**: On-demand builds via GitHub UI [.github/workflows/rpcs3.yml:11]().

The workflow implements concurrency control to cancel in-progress builds when new commits are pushed to the same branch:
```yaml
concurrency:
  group: ${{ github.ref }}-${{ github.event_name }}
  cancel-in-progress: true
```
Sources: [.github/workflows/rpcs3.yml:13-15]()

### Conditional Deployment

All build jobs check repository and branch conditions before executing:
```yaml
if: github.event_name != 'push' || (github.repository == 'RPCS3/rpcs3' && github.ref_name == 'master')
```
Only Clang builds (not GCC) on the master branch deploy to release repositories [.github/workflows/rpcs3.yml:98-101](). This ensures stable, production-ready binaries while still testing GCC compatibility.

Sources: [.github/workflows/rpcs3.yml:27](), [.github/workflows/rpcs3.yml:98-101](), [.github/workflows/rpcs3.yml:120]()

## Linux Build Process

### Docker-Based Build Environment

Linux builds execute inside Docker containers to ensure consistent, reproducible environments. The containers (`rpcs3/rpcs3-ci-jammy:2.0` for x86_64, `rpcs3/rpcs3-ci-jammy-aarch64:2.0` for ARM64) provide pre-configured toolchains and dependencies.

Title: Linux Docker Build Flow
```mermaid
graph LR
    subgraph "Host Runner"
        CHECKOUT["Checkout Repository"]
        RESTORE_CCACHE["Restore Ccache"]
        DOCKER_PULL["Pull Docker Image"]
    end
    
    subgraph "Docker Container"
        MOUNT_SOURCE["Mount Source at /rpcs3"]
        MOUNT_CCACHE["Mount Ccache"]
        MOUNT_ARTIFACTS["Mount Artifacts"]
        BUILD_SCRIPT["Execute build-linux.sh or<br/>build-linux-aarch64.sh"]
        
        subgraph "Build Steps"
            SUBMODULES["Update Git Submodules"]
            CMAKE_CONFIG["cmake .. -G Ninja"]
            NINJA_BUILD["ninja"]
            APPIMAGE["deploy-linux.sh"]
        end
    end
    
    subgraph "Outputs"
        UPLOAD_ARTIFACT["Upload to GitHub Actions"]
        GITHUB_RELEASE["Deploy to rpcs3-binaries-linux"]
        SAVE_CCACHE["Save Ccache"]
    end
    
    CHECKOUT --> RESTORE_CCACHE
    RESTORE_CCACHE --> DOCKER_PULL
    DOCKER_PULL --> MOUNT_SOURCE
    MOUNT_SOURCE --> MOUNT_CCACHE
    MOUNT_CCACHE --> MOUNT_ARTIFACTS
    MOUNT_ARTIFACTS --> BUILD_SCRIPT
    
    BUILD_SCRIPT --> SUBMODULES
    SUBMODULES --> CMAKE_CONFIG
    CMAKE_CONFIG --> NINJA_BUILD
    NINJA_BUILD --> APPIMAGE
    
    APPIMAGE --> UPLOAD_ARTIFACT
    UPLOAD_ARTIFACT --> GITHUB_RELEASE
    GITHUB_RELEASE --> SAVE_CCACHE
```

Sources: [.github/workflows/rpcs3.yml:64-117](), [.ci/build-linux.sh:35-59]()

### Build Script Execution

The Docker container executes platform-specific build scripts with mounted volumes:
```bash
docker run \
  -v $PWD:/rpcs3 \
  --env-file .ci/docker.env \
  -v ${{ env.CCACHE_DIR }}:/root/.ccache  \
  -v ${{ env.BUILD_ARTIFACTSTAGINGDIRECTORY }}:${{ env.ARTDIR }} \
  ${{ matrix.docker_img }} \
  ${{ matrix.build_sh }}
```
Environment variables pass configuration to the container, including `COMPILER` (clang/gcc), `DEPLOY_APPIMAGE`, and test execution flags.

Sources: [.github/workflows/rpcs3.yml:78-87]()

### AppImage Generation

Linux builds produce AppImage portable executables via `.ci/deploy-linux.sh`. The script uses `linuxdeploy` and `linuxdeploy-plugin-qt` to package the binary and its dependencies [.ci/deploy-linux.sh:10-20](). It also downloads translation files from the `rpcs3_translations` repository [.ci/deploy-linux.sh:38-55](). The final AppImage is compressed using `uruntime` with `zstd` compression [.ci/deploy-linux.sh:57-60]().

Sources: [.ci/deploy-linux.sh:7-20](), [.ci/deploy-linux.sh:38-55](), [.ci/deploy-linux.sh:57-60]()

## macOS Build Process

### Homebrew Dependency Management

macOS builds use Homebrew to install dependencies. The build script `build-mac.sh` installs `llvm`, `googletest`, `opencv@4`, `sdl3`, `vulkan-headers`, `vulkan-loader`, and `molten-vk` [.ci/build-mac.sh:16-18]().

Title: macOS Dependency and Build Flow
```mermaid
graph TD
    subgraph "Environment Setup"
        ENV_VARS["Export Environment Variables<br/>QT_VER, LLVM_COMPILER_VER"]
        HOMEBREW_CONFIG["Configure Homebrew<br/>Disable auto-update"]
    end
    
    subgraph "Dependency Installation"
        BREW_INSTALL["Install via Homebrew<br/>ccache, llvm, opencv, sdl3,<br/>vulkan-headers, vulkan-loader,<br/>molten-vk"]
    end
    
    subgraph "Qt Acquisition"
        QT_CACHE_CHECK["Check Qt Cache<br/>/tmp/Qt/$QT_VER"]
        QT_DOWNLOAD["Download Qt via<br/>qt-downloader script"]
        QT_EXTRACT["Extract to workspace"]
    end
    
    subgraph "Build Configuration"
        GIT_SUBMODULES["Update Submodules<br/>exclude llvm, opencv, SDL"]
        CMAKE_CONFIG["cmake .. -G Ninja"]
        NINJA_BUILD["ninja"]
    end
    
    subgraph "Deployment"
        DEPLOY_MAC["deploy-mac.sh<br/>Bundle dependencies<br/>Sign app<br/>Create 7z archive"]
    end
    
    ENV_VARS --> HOMEBREW_CONFIG
    HOMEBREW_CONFIG --> BREW_INSTALL
    
    BREW_INSTALL --> QT_CACHE_CHECK
    QT_CACHE_CHECK --> QT_DOWNLOAD
    QT_DOWNLOAD --> QT_EXTRACT
    
    QT_EXTRACT --> GIT_SUBMODULES
    GIT_SUBMODULES --> CMAKE_CONFIG
    CMAKE_CONFIG --> NINJA_BUILD
    NINJA_BUILD --> DEPLOY_MAC
```

Sources: [.ci/build-mac.sh:12-40](), [.ci/build-mac.sh:51-63]()

### Qt Downloader Script

macOS builds use a Python-based `qt-downloader` tool to fetch Qt from official mirrors [.ci/build-mac.sh:40-50](). The script is patched during the CI run to handle specific directory structures and toolchain paths [.ci/build-mac.sh:43-48]().

Sources: [.ci/build-mac.sh:38-50]()

### CMake Platform Configuration

The build script `build-mac.sh` configures CMake with specific macOS flags, including `DCMAKE_OSX_DEPLOYMENT_TARGET=15.0` and `DUSE_SYSTEM_MVK=ON` [.ci/build-mac.sh:75-92]().

Sources: [.ci/build-mac.sh:75-92]()

### macOS App Bundle Creation

The `deploy-mac.sh` script constructs the final `RPCS3.app` bundle. It downloads MoltenVK and copies it into the bundle frameworks [.ci/deploy-mac.sh:7-12](). It also copies system libraries like `libc++abi` and `libgcc_s` [.ci/deploy-mac.sh:14-15](). The script performs extensive RPath fixing using `install_name_tool` to ensure the bundle is portable [.ci/deploy-mac.sh:55-73]().

Sources: [.ci/deploy-mac.sh:7-24](), [.ci/deploy-mac.sh:55-73]()

## Windows Build Process

### MSVC Build Pipeline

The Windows MSVC build is the primary Windows configuration, using Visual Studio 2025's `msbuild` toolchain.

Title: Windows MSVC Build Pipeline
```mermaid
graph TD
    subgraph "Dependency Setup"
        RESTORE_DEPS["Restore Dependencies Cache"]
        DOWNLOAD_QT["Download Qt 6.11.1<br/>from mirrors"]
        DOWNLOAD_VULKAN["Download Vulkan SDK 1.4.341.1<br/>Run silent installer"]
        DOWNLOAD_LLVM["Download LLVM precompiled libs<br/>llvmlibs_mt.7z"]
        DOWNLOAD_CCACHE["Download ccache 4.12.3<br/>Setup as cl.exe wrapper"]
    end
    
    subgraph "Environment Configuration"
        SET_QTDIR["Set QTDIR<br/>C:\Qt\6.11.1\msvc2022_64"]
        SET_VULKAN["Set VULKAN_SDK<br/>C:\VulkanSDK\1.4.341.1"]
        RESTORE_NUGET["Restore NuGet packages"]
    end
    
    subgraph "Compilation"
        SETUP_MSBUILD["Add msbuild to PATH"]
        COMPILE["msbuild rpcs3.sln<br/>Release x64"]
    end
    
    subgraph "Artifact Creation"
        DEPLOY_WIN["deploy-windows.sh<br/>Copy runtime DLLs<br/>Download translations<br/>Create 7z archive"]
    end
    
    RESTORE_DEPS --> DOWNLOAD_QT
    DOWNLOAD_QT --> DOWNLOAD_VULKAN
    DOWNLOAD_VULKAN --> DOWNLOAD_LLVM
    DOWNLOAD_LLVM --> DOWNLOAD_CCACHE
    
    DOWNLOAD_CCACHE --> SET_QTDIR
    SET_QTDIR --> SET_VULKAN
    SET_VULKAN --> RESTORE_NUGET
    
    RESTORE_NUGET --> SETUP_MSBUILD
    SETUP_MSBUILD --> COMPILE
    COMPILE --> DEPLOY_WIN
```

Sources: [.github/workflows/rpcs3.yml:242-339](), [.ci/setup-windows.sh:5-31]()

### Dependency Download and Verification

The `setup-windows.sh` script implements a robust download system with checksum verification for Qt, LLVM, and Vulkan SDK components. It uses `curl` to fetch SHA1/SHA256 files from mirrors to verify integrity [.ci/setup-windows.sh:81-104]().

Sources: [.ci/setup-windows.sh:50-76](), [.ci/setup-windows.sh:81-104]()

### Ccache Integration

Windows builds use ccache to accelerate compilation. The setup script copies `ccache.exe` to `cl.exe` in the ccache binary directory to intercept compiler calls from MSBuild [.ci/setup-windows.sh:109-110]().

Sources: [.ci/setup-windows.sh:107-110](), [.github/workflows/rpcs3.yml:298]()

## Version Numbering Logic

The versioning logic is centralized in `rpcs3/rpcs3_version.cpp` and calculated during CI runs.

### Version String Components

| Component | Source | Example |
|-----------|--------|---------|
| Semantic Version | `rpcs3/rpcs3_version.cpp` | `0.0.42` |
| Commit Count | `git rev-list --count HEAD` | `17000` |
| Commit Hash | `git rev-parse --short=8 HEAD` | `a1b2c3d4` |

Sources: [.ci/build-mac.sh:3-5](), [rpcs3/rpcs3_version.cpp:27-31]()

### Versioning Functions

- `get_version()`: Returns the static version structure defined in code, currently `0.0.42-alpha` [rpcs3/rpcs3_version.cpp:27-31]().
- `get_version_and_branch()`: Formats the version string for the UI, including the branch name if it's not `master` [rpcs3/rpcs3_version.cpp:33-48]().
- `is_release_build()`: Returns true if the current branch is `RPCS3/rpcs3/master` [rpcs3/rpcs3_version.cpp:60-63]().

## FreeBSD Build Process

FreeBSD builds run in a virtual machine hosted on Ubuntu runners. The `install-freebsd.sh` script switches the package repository to `latest` to get recent Qt and Vulkan headers [.ci/install-freebsd.sh:6](). The build uses Clang and CMake with specific arguments to use system-provided libraries like `ffmpeg`, `curl`, and `opencv` [.ci/build-freebsd.sh:9-26]().

Sources: [.ci/install-freebsd.sh:6-19](), [.ci/build-freebsd.sh:9-26]()

## Caching Strategy

### GitHub Actions Caching

RPCS3 utilizes extensive caching to keep build times manageable:
- **Ccache**: Stores object files across builds for all platforms [.github/workflows/rpcs3.yml:71-76]().
- **Qt Cache**: Specifically for macOS to avoid the long download/extraction process of the Qt SDK [.github/workflows/rpcs3.yml:159-165]().
- **Windows Dependencies**: Caches the pre-downloaded LLVM, Qt, and Vulkan SDK installers [.github/workflows/rpcs3.yml:272-278]().

## Artifact Deployment

Artifacts are deployed to specialized repositories for each platform on every successful master build.

| Platform | Target Repository |
|----------|-------------------|
| Linux x86_64 | `rpcs3/rpcs3-binaries-linux` |
| Linux ARM64 | `rpcs3/rpcs3-binaries-linux-arm64` |
| macOS Intel | `rpcs3/rpcs3-binaries-mac` |
| macOS ARM | `rpcs3/rpcs3-binaries-mac-arm64` |
| Windows x64 | `RPCS3/rpcs3-binaries-win` |

Sources: [.github/workflows/rpcs3.yml:37](), [.github/workflows/rpcs3.yml:47](), [.github/workflows/rpcs3.yml:128](), [.github/workflows/rpcs3.yml:132](), [.github/workflows/rpcs3.yml:241]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/File.cpp
- Utilities/File.h
- Utilities/Thread.cpp
- Utilities/Thread.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/CPU/CPUTranslator.cpp
- rpcs3/Emu/CPU/CPUTranslator.h
- rpcs3/Emu/Cell/Common.h
- rpcs3/Emu/Cell/Modules/cellFs.cpp
- rpcs3/Emu/Cell/Modules/cellGame.cpp
- rpcs3/Emu/Cell/Modules/cellGame.h
- rpcs3/Emu/Cell/Modules/cellSaveData.cpp
- rpcs3/Emu/Cell/Modules/cellSysCache.cpp
- rpcs3/Emu/Cell/Modules/sceNp.cpp
- rpcs3/Emu/Cell/Modules/sceNp.h
- rpcs3/Emu/Cell/Modules/sceNp2.cpp
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPUFunction.cpp
- rpcs3/Emu/Cell/PPUInterpreter.cpp
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/PPUTranslator.cpp
- rpcs3/Emu/Cell/PPUTranslator.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUASMJITRecompiler.cpp
- rpcs3/Emu/Cell/SPUCommonRecompiler.cpp
- rpcs3/Emu/Cell/SPUInterpreter.cpp
- rpcs3/Emu/Cell/SPULLVMRecompiler.cpp
- rpcs3/Emu/Cell/SPURecompiler.h
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.cpp
- rpcs3/Emu/Cell/lv2/sys_fs.h
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_net.cpp
- rpcs3/Emu/Cell/lv2/sys_net.h
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/Emu/NP/np_cache.cpp
- rpcs3/Emu/NP/np_cache.h
- rpcs3/Emu/NP/np_handler.cpp
- rpcs3/Emu/NP/np_handler.h
- rpcs3/Emu/NP/np_notifications.cpp
- rpcs3/Emu/NP/np_requests.cpp
- rpcs3/Emu/NP/np_structs_extra.cpp
- rpcs3/Emu/NP/np_structs_extra.h
- rpcs3/Emu/NP/rpcn_client.cpp
- rpcs3/Emu/NP/rpcn_client.h
- rpcs3/Emu/NP/signaling_handler.cpp
- rpcs3/Emu/NP/signaling_handler.h
- rpcs3/Emu/RSX/Common/ranged_map.hpp
- rpcs3/Emu/RSX/Common/surface_store.h
- rpcs3/Emu/RSX/Common/surface_utils.h
- rpcs3/Emu/RSX/Common/texture_cache.h
- rpcs3/Emu/RSX/Common/texture_cache_helpers.h
- rpcs3/Emu/RSX/Common/texture_cache_utils.h
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/GL/GLRenderTargets.cpp
- rpcs3/Emu/RSX/GL/GLRenderTargets.h
- rpcs3/Emu/RSX/GL/GLTextureCache.cpp
- rpcs3/Emu/RSX/GL/GLTextureCache.h
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/VK/VKRenderTargets.cpp
- rpcs3/Emu/RSX/VK/VKRenderTargets.h
- rpcs3/Emu/RSX/VK/VKTextureCache.cpp
- rpcs3/Emu/RSX/VK/VKTextureCache.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h
- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/Emu/VFS.cpp
- rpcs3/Emu/VFS.h
- rpcs3/Emu/system_config.h
- rpcs3/Emu/system_config_types.cpp
- rpcs3/Emu/system_config_types.h
- rpcs3/Loader/TRP.cpp
- rpcs3/Loader/TRP.h
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main.cpp
- rpcs3/main_application.cpp
- rpcs3/rpcs3qt/emu_settings.cpp
- rpcs3/rpcs3qt/emu_settings.h
- rpcs3/rpcs3qt/emu_settings_type.cpp
- rpcs3/rpcs3qt/emu_settings_type.h
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/rpcs3qt/rpcn_settings_dialog.cpp
- rpcs3/rpcs3qt/rpcn_settings_dialog.h
- rpcs3/rpcs3qt/settings_dialog.cpp
- rpcs3/rpcs3qt/settings_dialog.ui
- rpcs3/rpcs3qt/tooltips.h
- rpcs3/util/simd.hpp
- rpcs3/util/sysinfo.cpp
- rpcs3/util/sysinfo.hpp

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the RPCS3 project. It serves as a technical reference for onboarding engineers to understand the mapping between PlayStation 3 hardware concepts and their emulated software counterparts.

## Core System Terms

### PPU (PowerPC Processor Unit)
The primary processing unit of the Cell Broadband Engine. In RPCS3, PPU execution is managed by the `ppu_thread` class.
*   **Implementation**: PPU threads are represented by `ppu_thread` [rpcs3/Emu/Cell/PPUThread.h:18-18]().
*   **Execution**: Handled via interpreters [rpcs3/Emu/Cell/PPUInterpreter.cpp:1-1]() or JIT translators [rpcs3/Emu/Cell/PPUTranslator.cpp:1-1]().
*   **PPU Gateway**: A native assembly stub (`ppu_gateway`) that transitions execution from the emulator's C++ environment into the JIT-compiled code space, managing calling convention conversions and saving native stack pointers [rpcs3/Emu/Cell/PPUThread.cpp:184-221]().

### SPU (Synergistic Processor Unit)
Small, specialized co-processors intended for high-throughput data processing. The PS3 has 8 SPUs (typically 6 available to games).
*   **Implementation**: Managed by the `spu_thread` class [rpcs3/Emu/Cell/SPUThread.h:22-22]().
*   **Local Store (LS)**: Each SPU has 256KB of private memory. In code, this is managed via the `ls` member of `spu_thread` [rpcs3/Emu/Cell/SPUThread.h:22-22]().
*   **MFC (Memory Flow Controller)**: Handles DMA transfers between Main Memory and SPU Local Store. Implementation details involve `MFC_GET` and `MFC_PUT` commands [rpcs3/Emu/Cell/SPUThread.cpp:1-25]().

### RSX (Reality Synthesizer)
The NVIDIA-based GPU of the PS3.
*   **RSX Thread**: A dedicated thread that processes the GPU command FIFO [rpcs3/Emu/RSX/RSXThread.cpp:2-2]().
*   **FIFO Processing**: The core loop that reads and dispatches commands to the rendering backend, managed by `rsx::thread` [rpcs3/Emu/RSX/RSXThread.h:1-10]().
*   **GSRender**: The base abstraction class for rendering backends like Vulkan (`VKGSRender`) and OpenGL (`GLGSRender`) [rpcs3/Emu/RSX/GSRender.h:62-62]().

### LV2 (Level 2 Kernel)
The PS3 operating system kernel. RPCS3 implements this through High-Level Emulation (HLE).
*   **Syscalls**: System calls are dispatched through `ppu_execute_syscall` [rpcs3/Emu/Cell/PPUThread.cpp:179-179]().
*   **Modules (PRX)**: PS3 dynamic libraries. These are analyzed and loaded via `ppu_load_prx` [rpcs3/Emu/Cell/PPUThread.cpp:178-178]().

---

## Memory & Execution Mapping

The following diagram bridges the "Natural Language" PS3 hardware concepts to the specific "Code Entities" in RPCS3.

### Hardware to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PPU Thread"]
        B["SPU Thread"]
        C["GPU Command FIFO"]
        D["Main Memory"]
        E["VFS / Game Data"]
    end

    subgraph "CodeEntitySpace"
        A1["ppu_thread"]
        B1["spu_thread"]
        C1["rsx::thread"]
        D1["vm::g_sudo_addr"]
        E1["vfs::mount"]
        
        A2["PPUTranslator"]
        B2["spu_llvm_recompiler"]
        C2["VKGSRender"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    
    A1 --> A2
    B1 --> B2
    C1 --> C2
```
**Sources**: [rpcs3/Emu/Cell/PPUThread.h:18-18](), [rpcs3/Emu/Cell/SPUThread.h:22-22](), [rpcs3/Emu/RSX/RSXThread.cpp:1-10](), [rpcs3/Emu/Cell/SPULLVMRecompiler.cpp:77-78](), [rpcs3/Emu/VFS.h:2-2]().

---

## Codebase Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HLE** | High-Level Emulation. Implementing OS functions in C++ instead of emulating the original binary. | `rpcs3/Emu/Cell/lv2/` |
| **LLE** | Low-Level Emulation. Running original system binaries (e.g., `liblv2.sprx`) on the emulated CPU. | [rpcs3/rpcs3qt/settings_dialog.cpp:164-183]() |
| **VFS** | Virtual File System. Maps PS3 paths (e.g., `/dev_hdd0`) to host OS paths. | [rpcs3/Emu/VFS.h:2-2]() |
| **TSX** | Transactional Synchronization Extensions. Used for optimizing atomic operations on supported CPUs. | [rpcs3/Emu/Cell/PPUThread.cpp:84-85]() |
| **GCM** | Graphics Control Management. The low-level graphics API used by PS3 games. | [rpcs3/Emu/RSX/NV47/HW/context.h:10-10]() |
| **IOMAP** | Input/Output Mapping. Used by the RSX to map main memory into GPU-accessible space. | [rpcs3/Emu/RSX/RSXThread.cpp:125-130]() |
| **TTY** | Teletypewriter. Used for logging guest output, often redirected to the emulator log. | [rpcs3/Emu/System.cpp:98-101]() |

---

## Threading & Synchronization

RPCS3 uses a specialized threading model to ensure high performance and accurate emulation.

### Thread Hierarchy and Control Flow
```mermaid
sequenceDiagram
    participant M as "main_window"
    participant E as "Emulator"
    participant P as "ppu_thread"
    participant S as "spu_thread"
    participant R as "rsx::thread"

    M->>E: "Emulator::Start()"
    E->>P: "ppu_thread::run()"
    E->>S: "spu_thread::run()"
    E->>R: "rsx_thread::run()"
    
    Note over P, R: Emulation Loop
    
    P->>E: "CallFromMainThread()"
    E->>M: "Q_EMIT RequestGlobalStylesheetChange()"
```
**Sources**: [rpcs3/Emu/System.cpp:188-204](), [rpcs3/rpcs3qt/main_window.cpp:214-214](), [rpcs3/Emu/Cell/PPUThread.cpp:184-184](), [rpcs3/Emu/RSX/RSXThread.cpp:1-10]().

### Key Threading Classes
*   **`thread_ctrl`**: Provides static methods for thread identification, naming, and basic synchronization [Utilities/Thread.h:1-10]().
*   **`named_thread`**: A wrapper around `std::thread` that sets OS-level thread names for easier debugging [Utilities/Thread.cpp:1-9]().
*   **`Emulator::CallFromMainThread`**: A mechanism for worker threads to queue functions for execution on the UI/Main thread, ensuring thread-safe interaction with Qt widgets [rpcs3/Emu/System.cpp:188-204]().

---

## Domain Concepts

### Game Boot Sequence
The process of initializing the system and starting an executable.
1.  **System Initialization**: `Emulator::Init` is called, setting up core state [rpcs3/Emu/System.cpp:123-138]().
2.  **Mounting**: VFS mounts directories like `/dev_hdd0` and `/dev_bdvd` based on the boot path [rpcs3/Emu/VFS.h:2-10]().
3.  **Loading**: The `ELF` or `SELF` loader parses the executable [rpcs3/Emu/System.cpp:35-39]().
4.  **PPU Initialization**: The primary PPU thread is created and begins execution at the entry point defined in the ELF [rpcs3/Emu/Cell/PPUThread.cpp:170-174]().

### Shader Compilation Pipeline
1.  **Decompilation**: RSX shaders (binary) are translated into an intermediate representation.
2.  **Backend Translation**: IR is converted to GLSL or SPIR-V [rpcs3/Emu/RSX/VK/VKGSRender.cpp:24-25]().
3.  **Caching**: Compiled pipelines are stored in a persistent cache to prevent "stutter" on subsequent runs. This is managed by the `shader_loading_dialog_native` during boot [rpcs3/Emu/RSX/VK/VKGSRender.cpp:3-4]().

### Configuration System
RPCS3 uses a hierarchical configuration system.
*   **`cfg_root`**: The top-level node for all emulator settings [rpcs3/Emu/system_config.h:11-12]().
*   **`node_core`**: Contains CPU-specific settings like PPU/SPU decoders [rpcs3/Emu/system_config.h:13-15]().
*   **`node_video`**: Contains GPU-specific settings like resolution and renderer choice [rpcs3/Emu/system_config.h:113-115]().

**Sources**: [rpcs3/Emu/System.cpp:123-138](), [rpcs3/Emu/RSX/VK/VKGSRender.cpp:1-25](), [rpcs3/Emu/system_config.h:1-115]().