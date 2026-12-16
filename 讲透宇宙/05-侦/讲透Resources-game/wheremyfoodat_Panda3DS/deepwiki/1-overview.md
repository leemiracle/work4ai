<!-- source: DeepWiki mcp.deepwiki.com · repo wheremyfoodat/Panda3DS · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/img/KirbyAndroid.png](docs/img/KirbyAndroid.png)
- [docs/img/KirbyRobobot.png](docs/img/KirbyRobobot.png)
- [include/emulator.hpp](include/emulator.hpp)
- [include/loader/3dsx.hpp](include/loader/3dsx.hpp)
- [readme.md](readme.md)
- [src/core/loader/3dsx.cpp](src/core/loader/3dsx.cpp)
- [src/emulator.cpp](src/emulator.cpp)

</details>



Panda3DS is a High-Level Emulation (HLE) Nintendo 3DS emulator written in C++ with a focus on performance, accuracy, and innovative features. This document provides a technical overview of the emulator's architecture, core components, and execution model.

For specific information about building the emulator, see [Building and Configuration](#2).

## Emulator Architecture

Panda3DS follows a modular design with clear separation between core emulation components and frontend interfaces. The `Emulator` class serves as the central orchestrator that coordinates all subsystems.

```mermaid
graph TD
    subgraph "Core Emulation"
        Emulator["Emulator Class"] --> Memory["Memory System"]
        Emulator --> CPU["CPU (Dynarmic ARM11)"]
        Emulator --> GPU["GPU (PICA200)"]
        Emulator --> Kernel["Kernel"]
        Emulator --> Scheduler["Scheduler"]
        Emulator --> AudioDevice["Audio Device"]
        Emulator --> CheatsManager["Cheats Manager"]
        Emulator --> LuaManager["Lua Manager"]
        
        Memory --> FCRAM["FCRAM"]
        Memory --> VRAM["VRAM"]
        
        Kernel --> ThreadMgr["Thread Manager"]
        Kernel --> ServiceMgr["Service Manager"]
        
        ServiceMgr --> FSService["FS Service"]
        ServiceMgr --> GPUService["GPU Service"]
        ServiceMgr --> HIDService["HID Service"]
        ServiceMgr --> DSPService["DSP Service"]
        ServiceMgr --> APTService["APT Service"]
        ServiceMgr --> OtherServices["Other Services"]
        
        GPU --> Renderer["Renderer"]
        Renderer --> RendererTypes["Multiple Backend Types"]
        
        CPU --> DynamicRecompiler["Dynarmic Recompiler"]
    end
    
    subgraph "User Interfaces"
        Emulator --> QtFrontend["Qt GUI Frontend"]
        Emulator --> SDLFrontend["SDL Frontend"]
        Emulator --> LibretroFrontend["Libretro Frontend"]
    end
    
    subgraph "ROM Loading"
        Emulator --> ROMLoaders["ROM Loaders"]
        ROMLoaders --> NCSD_Loader["NCSD Loader (.3ds)"]
        ROMLoaders --> NCCH_Loader["NCCH Loader (.cxi)"]
        ROMLoaders --> ThreeDSX_Loader["3DSX Loader (.3dsx)"]
        ROMLoaders --> ELF_Loader["ELF Loader (.elf)"]
    end
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-48](), [readme.md:1-37]()

## Core Components

### Emulator Class

The `Emulator` class is the central controller that manages the entire emulation process. It:
- Initializes and coordinates all subsystems
- Handles ROM loading
- Manages the emulation lifecycle (pause, resume, reset)
- Facilitates communication between components
- Executes frames and maintains timing

```mermaid
classDiagram
    class Emulator {
        +EmulatorConfig config
        +CPU cpu
        +GPU gpu
        +Memory memory
        +Kernel kernel
        +Scheduler scheduler
        +AudioDevice audioDevice
        +Cheats cheats
        +LuaManager lua
        +ROMType romType
        +bool running
        +runFrame()
        +pollScheduler()
        +loadROM(path)
        +reset(ReloadOption)
        +pause()
        +resume()
    }
```

Sources: [include/emulator.hpp:41-144](), [src/emulator.cpp:21-48]()

### Memory System

The memory system (`Memory` class) emulates the 3DS memory architecture, including:
- FCRAM (Fast Cycle RAM) - main system memory
- VRAM (Video RAM) - graphics memory
- Management of virtual memory mapping
- Loading of ROM formats into appropriate memory regions

Sources: [include/emulator.hpp:44](), [src/emulator.cpp:22]()

### CPU Emulation

Panda3DS uses Dynarmic, a dynamic recompiler (JIT) for ARM11 emulation. The CPU component:
- Translates ARM11 instructions to host machine code on-the-fly
- Manages CPU state and registers
- Handles system calls (SVCs) through the kernel
- Executes code in frame-based timing

Sources: [include/emulator.hpp:43](), [src/emulator.cpp:22](), [CMakeLists.txt:307-315]()

### Graphics System

The GPU component emulates the PICA200 graphics processor of the 3DS:
- Multiple rendering backends (OpenGL, Vulkan, Metal, Software, Null)
- Shader translation and execution
- Texture and framebuffer management
- Display output to frontend

For detailed information about the graphics system, see [Graphics System](#4).

Sources: [include/emulator.hpp:44](), [src/emulator.cpp:22](), [CMakeLists.txt:490-528](), [CMakeLists.txt:530-592]()

### Kernel and Service System

The kernel subsystem implements OS-level functionality:
- Thread management
- Memory management
- Service requests handling
- Events, timers, and synchronization primitives

The Service Manager handles communication between the emulated application and system services:
- File system operations
- Input handling
- Graphics services
- Audio services
- Many other system services

For more information on services, see [Service System](#5).

Sources: [include/emulator.hpp:46](), [src/emulator.cpp:22](), [CMakeLists.txt:334-340](), [CMakeLists.txt:341-353]()

### Audio System

The audio subsystem consists of:
- DSP (Digital Signal Processor) emulation
- Audio device interface
- Audio decoding and mixing

For more details on audio emulation, see [Audio System](#6).

Sources: [include/emulator.hpp:47-48](), [src/emulator.cpp:31-35](), [CMakeLists.txt:371-374]()

## ROM Loading and Execution

Panda3DS supports multiple ROM formats:

| Format | File Extensions | Description |
|--------|----------------|-------------|
| NCSD | .3ds, .cci | Nintendo Content SDcard format - full cartridge dumps |
| NCCH/CXI | .cxi, .app, .ncch | Nintendo Content Container Header - executable containers |
| 3DSX | .3dsx | Homebrew executable format used by homebrew launcher |
| ELF | .elf, .axf | Standard executable format, used for testing and homebrew |

The ROM loading process:
1. Determine the ROM format based on file extension
2. Parse the ROM headers and verify format
3. Load code, data, and resources into memory
4. Set up initial CPU state and memory mappings
5. Begin execution

```mermaid
flowchart TD
    Start["loadROM(path)"] --> CheckFormat{"Determine Format\nby extension"}
    CheckFormat -->|".3ds, .cci"| LoadNCSD["loadNCSD(path, ROMType::NCSD)"]
    CheckFormat -->|".cxi, .app, .ncch"| LoadCXI["loadNCSD(path, ROMType::CXI)"]
    CheckFormat -->|".3dsx"| Load3DSX["load3DSX(path)"]
    CheckFormat -->|".elf, .axf"| LoadELF["loadELF(path)"]
    
    LoadNCSD --> ProcessROM["Process ROM:\n1. Map to memory\n2. Set CPU entrypoint\n3. Initialize kernel"]
    LoadCXI --> ProcessROM
    Load3DSX --> ProcessROM
    LoadELF --> ProcessROM
    
    ProcessROM --> Resume["resume()\nBegin execution"]
```

Sources: [src/emulator.cpp:222-279](), [src/emulator.cpp:288-304](), [src/emulator.cpp:306-316](), [src/emulator.cpp:319-347](), [src/core/loader/3dsx.cpp:234-288]()

## Execution Flow

The emulator operates on a frame-based execution model:

1. **Frame Execution**:
   - `runFrame()` is called to execute one frame of CPU instructions
   - The GPU renders graphics for the frame
   - Cheats (if enabled) are processed

2. **Scheduler Events**:
   - VBlank events trigger frame completion
   - Timer events are processed
   - DSP (audio) processing occurs

```mermaid
sequenceDiagram
    participant Frontend
    participant Emulator
    participant CPU
    participant GPU
    participant Scheduler
    participant ServiceMgr
    
    Frontend->>Emulator: runFrame()
    Emulator->>+CPU: runFrame()
    CPU->>-Emulator: return
    Emulator->>+GPU: display()
    GPU->>-Emulator: return
    Emulator->>Emulator: pollScheduler()
    
    loop Until no pending events
        Emulator->>Scheduler: Check events
        Scheduler-->>Emulator: VBlank event
        Emulator->>ServiceMgr: Send VBlank interrupts
        Scheduler-->>Emulator: UpdateTimers event
        Emulator->>Kernel: pollTimers()
        Scheduler-->>Emulator: RunDSP event
        Emulator->>DSP: runAudioFrame()
    end
```

Sources: [src/emulator.cpp:137-151](), [src/emulator.cpp:153-194]()

## Frontend Interfaces

Panda3DS supports multiple frontend interfaces:

1. **Qt GUI Frontend**: A full-featured graphical user interface with configuration options, debugging tools, and a modern look and feel.

2. **SDL Frontend**: A minimal interface focusing on emulation with basic input handling and display, ideal for performance-focused use.

3. **Libretro Core**: Integration with emulation frontends like RetroArch, allowing use of their features and UI.

For more information on the user interfaces, see [User Interfaces](#7).

Sources: [CMakeLists.txt:713-796](), [readme.md:17-31]()

## Special Features

Panda3DS includes several unique features:

1. **Lua Scripting**: Allows users to write scripts that can interact with the emulator and running games, useful for debugging, automation, and mods.

2. **Cheat System**: Supports Action Replay-style cheats with a built-in manager.

3. **RomFS Extraction**: Ability to extract game files from RomFS partitions.

4. **Amiibo Support**: Implementation of NFC functionality for Amiibo figures.

5. **Multiple Graphics Backends**: Support for OpenGL, Vulkan, Metal, and software rendering.

Sources: [include/emulator.hpp:52-53](), [src/emulator.cpp:22-23](), [src/emulator.cpp:396-433](), [CMakeLists.txt:229-241]()

## Build System and Configuration

Panda3DS uses CMake as its build system with numerous configuration options:

| Option | Description |
|--------|-------------|
| `ENABLE_OPENGL` | Enable OpenGL rendering backend |
| `ENABLE_VULKAN` | Enable Vulkan rendering backend |
| `ENABLE_METAL` | Enable Metal rendering backend (Apple platforms) |
| `ENABLE_QT_GUI` | Build with Qt GUI instead of SDL frontend |
| `ENABLE_LUAJIT` | Enable Lua scripting support |
| `ENABLE_DISCORD_RPC` | Enable Discord integration |
| `ENABLE_USER_BUILD` | Make a user-facing build with optimizations |

For a complete guide on building and configuration options, see [Build System](#2.1) and [Configuration Options](#2.2).

Sources: [CMakeLists.txt:48-68](), [readme.md:50-64]()

## Conclusion

Panda3DS is a modern 3DS emulator with a focus on performance, accuracy, and innovative features. Its modular architecture allows for flexible frontend options and rendering backends, while the core emulation components provide increasingly accurate Nintendo 3DS emulation.

As development continues, compatibility with commercial games and homebrew applications continues to improve, making Panda3DS a valuable addition to the 3DS emulation landscape.

Sources: [readme.md:1-49]()

---

