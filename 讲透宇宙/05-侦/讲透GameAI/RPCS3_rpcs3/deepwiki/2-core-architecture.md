<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · page 2 Core Architecture · fetched 2026-11-12 -->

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

