<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 1 PCSX-Redux Overview · fetched 2026-11-16 -->

# PCSX-Redux Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TODO.md](TODO.md)
- [src/core/psxemulator.cc](src/core/psxemulator.cc)
- [src/core/psxemulator.h](src/core/psxemulator.h)
- [src/core/system.h](src/core/system.h)
- [src/gui/gui.cc](src/gui/gui.cc)
- [src/gui/gui.h](src/gui/gui.h)
- [src/main/main.cc](src/main/main.cc)
- [tools/linux-mips/spawn-compiler.sh](tools/linux-mips/spawn-compiler.sh)
- [tools/win32-gdb/Dockerfile](tools/win32-gdb/Dockerfile)
- [tools/win32-mips/Dockerfile](tools/win32-mips/Dockerfile)

</details>



This page introduces the PCSX-Redux project, its goals, architecture, and high-level structure. PCSX-Redux is a modern PlayStation 1 emulator, debugging suite, and development ecosystem that serves as a comprehensive collection of tools, hardware designs, and research for PlayStation 1 reverse engineering and software development [README.md:21-23]().

For details on project origins and design philosophy, see [Project History and Goals](#1.1). For platform prerequisites, see [System Requirements](#1.2). For hardware development boards, see [Hardware Add-ons and PCB Designs](#1.3). For startup and UI execution modes, see [Application Entrypoint and Frontend Modes](#1.4).

## Project Structure and Architecture

PCSX-Redux unifies all emulation subsystems into a single monolithic codebase built around modern C++ and OpenGL3+/ImGui [README.md:25-27](). The high-level architecture ties together the application entrypoint, the `SystemImpl` singleton [src/main/main.cc:57](), the central emulation hub `PCSX::Emulator` [src/core/psxemulator.h:104](), and various frontend interfaces.

Diagram: Architecture to Code Entities
```mermaid
graph TB
    subgraph "Application Entrypoint Space"
        pcsxMain["pcsxMain() in src/main/main.cc"]
        SystemImpl["SystemImpl in src/main/main.cc"]
    end
    
    subgraph "Core Emulation Space"
        Emulator["PCSX::Emulator in src/core/psxemulator.h"]
        CPU["R3000Acpu in src/core/r3000a.h"]
        GPU["GPU in src/core/gpu.h"]
        SPU["SPU::impl in spu/interface.h"]
        Memory["Memory in src/core/psxmem.h"]
        CDRom["CDRom in src/core/cdrom.h"]
    end
    
    subgraph "Frontend Space"
        GUI["PCSX::GUI in src/gui/gui.h"]
        TerminalUI["TerminalUI in src/main/terminalui.h"]
        TextUI["TextUI in src/main/textui.h"]
    end
    
    pcsxMain --> SystemImpl
    SystemImpl --> Emulator
    SystemImpl --> GUI
    SystemImpl --> TerminalUI
    SystemImpl --> TextUI
    
    Emulator --> CPU
    Emulator --> GPU
    Emulator --> SPU
    Emulator --> Memory
    Emulator --> CDRom
```

Sources: [src/main/main.cc:47-175](), [src/core/psxemulator.h:104-108](), [src/gui/gui.h:101-144]()

The core emulation hub `PCSX::Emulator` instantiates all hardware components and registers services such as the event bus and debugging interfaces [src/core/psxemulator.cc:83-109]().

Diagram: Core Component Relationships
```mermaid
graph TB
    subgraph "Emulation Hub"
        g_emulator["g_emulator<br/>(Emulator)"]
    end
    
    subgraph "Hardware Subsystems"
        m_cpu["m_cpu<br/>(R3000Acpu)"]
        m_gpu["m_gpu<br/>(GPU)"]
        m_spu["m_spu<br/>(SPU::impl)"]
        m_mem["m_mem<br/>(Memory)"]
        m_cdrom["m_cdrom<br/>(CDRom)"]
        m_sio["m_sio<br/>(SIO)"]
    end
    
    subgraph "System Services"
        g_system["g_system<br/>(SystemImpl)"]
        EventBus["m_eventBus<br/>(EventBus)"]
    end
    
    g_emulator --> m_cpu
    g_emulator --> m_gpu
    g_emulator --> m_spu
    g_emulator --> m_mem
    g_emulator --> m_cdrom
    g_emulator --> m_sio
    
    g_system --> EventBus
```

Sources: [src/core/psxemulator.cc:83-109](), [src/core/system.h:133-195]()

## Child Pages Overview

- **[Project History and Goals](#1.1)**: Explains the history of PCSX-Redux, its relationship to the original PCSX fork, and design objectives such as removing the plugin system and modernizing the rendering stack [README.md:23-29]().
- **[System Requirements](#1.2)**: Details platform hardware and software requirements across Windows, Linux, and macOS, including OpenGL 3.0/3.2 core profile prerequisites [README.md:5-10](), [README.md:44]().
- **[Hardware Add-ons and PCB Designs](#1.3)**: Catalogs the physical hardware directory designs, including PIO-Dev, MC-Breakout, PowerReplayUSB, and FT232H-based development boards [README.md:33]().
- **[Application Entrypoint and Frontend Modes](#1.4)**: Describes `pcsxMain`, `SystemImpl` logging and callbacks [src/main/main.cc:57-120](), command-line argument processing (`src/core/arguments.cc`), and the GUI, TUI, and headless execution modes.

Sources: [README.md:23-44](), [src/main/main.cc:57-120](), [src/core/arguments.cc:1-50]()

---

