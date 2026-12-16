# Page: PCSX-Redux Overview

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

# Page: Project History and Goals

# Project History and Goals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [tools/linux-mips/spawn-compiler.sh](tools/linux-mips/spawn-compiler.sh)
- [tools/modconv/README.md](tools/modconv/README.md)
- [tools/psyq-obj-parser/README.md](tools/psyq-obj-parser/README.md)
- [tools/win32-gdb/Dockerfile](tools/win32-gdb/Dockerfile)
- [tools/win32-mips/Dockerfile](tools/win32-mips/Dockerfile)

</details>



This document covers the history, design philosophy, and primary objectives of the PCSX-Redux project. It provides an overview of how PCSX-Redux evolved from the original PCSX emulator and outlines its core architectural goals. For information about specific emulation systems, see [Core Emulation Systems](#2). For details about the development environment and tools, see [PlayStation Development Environment](#5).

## Project Origins and Evolution

PCSX-Redux is a modern fork of the original PCSX PlayStation 1 emulator, designed to address fundamental architectural limitations and modernize the codebase for contemporary development practices. The project represents a complete architectural overhaul rather than incremental improvements to the original PCSX design.

### Historical Context

The original PCSX emulator served as the foundation for PlayStation 1 emulation but suffered from several architectural constraints that became increasingly problematic over time. The PCSX-Redux project was initiated to address these core issues while maintaining compatibility with PlayStation 1 software and improving the overall emulation experience.

The project is described as a collection of tools, research, hardware designs, and libraries aiming at development and reverse engineering on the PlayStation 1 [README.md:21-23](). The core emulator is a fork of PCSX that has been transformed into a monolithic codebase [README.md:23-26]().

**Evolution Timeline:**
- **Original PCSX**: Plugin-based architecture with separate components for GPU, SPU, and Controllers.
- **PCSX-Redux**: Monolithic architecture with integrated subsystems [README.md:25]().
- **Current State**: Comprehensive development environment including **OpenBIOS** (a free BIOS replacement) [README.md:33](), the **PSYQo** library [README.md:33](), and modern debugging tools [README.md:27]().

Sources: [README.md:19-34](), [src/core/psxemulator.h:97-103]()

## Core Design Philosophy

PCSX-Redux is built around several fundamental design principles that distinguish it from its predecessor and other PlayStation 1 emulators.

### Architectural Goals

The project architecture prioritizes modern development practices and maintainability:

Title: Design Principles to Code Entities
```mermaid
graph TB
    subgraph "Design Principles"
        Modern["Modern C++ Standards<br/>C++20/C++23"]
        Monolithic["Monolithic Architecture<br/>Single Codebase"]
        OpenGL["OpenGL3+ Graphics<br/>ImGui Interface"]
        Debug["Enhanced Debugging<br/>Developer Tools"]
    end
    
    subgraph "Code Implementation"
        SystemImpl["SystemImpl (main.cc)"]
        Emulator["PCSX::Emulator (psxemulator.cc)"]
        GPU["PCSX::GPU (gpu.h)"]
        GUI["PCSX::GUI (gui.cc)"]
        DebugBackend["PCSX::Debug (debug.cc)"]
    end
    
    Modern --> SystemImpl
    Monolithic --> Emulator
    OpenGL --> GPU
    OpenGL --> GUI
    Debug --> DebugBackend
```

**Key Architectural Decisions:**

1. **Elimination of Plugin System**: The original PCSX used a plugin-based architecture that created maintenance overhead. PCSX-Redux implements all functionality (GPU, SPU, CD-ROM, Pads) within a single monolithic codebase [README.md:25-26](). This is managed by the `PCSX::Emulator` class which instantiates all subsystems [src/core/psxemulator.cc:58-79]().

2. **Modern C++ Standards**: The project is meant to be built using very modern compilers [README.md:60](). It utilizes modern C++ features such as `std::filesystem`, `std::shared_ptr`, and `std::atomic` [src/core/system.h:26-39](), [src/core/system.h:170-171]().

3. **OpenGL3+ and ImGui Integration**: The UI is built on top of OpenGL3+ and ImGui for portability and readability [README.md:27](). The `PCSX::GUI` class manages the window and ImGui context [src/gui/gui.cc:172-203]().

4. **Comprehensive Debugging**: Improving the debugging experience is a core goal [README.md:28](). This includes an assembly viewer, memory observer, and a GDB server for remote debugging [src/gui/gui.h:39-70](), [src/core/psxemulator.h:113]().

Sources: [README.md:22-29](), [src/core/psxemulator.cc:58-79](), [src/gui/gui.cc:172-203](), [src/core/system.h:170-195]()

### Development Ecosystem Integration

PCSX-Redux extends beyond emulation to provide a complete PlayStation 1 development environment:

Title: Ecosystem Components and Code Locations
```mermaid
graph LR
    subgraph "PCSX-Redux Ecosystem"
        Emulator["Emulator Core<br/>src/core/"]
        PSYQo["PSYQo Library<br/>src/mips/psyqo/"]
        OpenBIOS["OpenBIOS<br/>src/mips/openbios/"]
        Tools["Development Tools<br/>tools/"]
    end
    
    subgraph "Host Platforms"
        Windows["Windows (MSVC)<br/>vsprojects/"]
        Linux["Linux (GCC/Clang)<br/>Makefile"]
        macOS["macOS (Clang)<br/>Makefile"]
    end
    
    Emulator --> Windows
    Emulator --> Linux
    Emulator --> macOS
    
    PSYQo --> Emulator
    OpenBIOS --> Emulator
    Tools --> Emulator
```

The ecosystem includes:
- **PSYQo**: A modern C++ library for PlayStation 1 development [README.md:33]().
- **OpenBIOS**: An open-source BIOS implementation that allows booting games without retail BIOS files [README.md:33]().
- **Hardware Designs**: The `hardware/` directory contains PCB designs for PS1 mods and development boards [README.md:33]().
- **Multi-platform Support**: Native builds for Windows (Visual Studio 2022) [README.md:70](), Linux (AppImage/Docker) [README.md:8-9](), and macOS (Arm) [README.md:10]().

Sources: [README.md:5-34](), [src/core/psxemulator.cc:58-79](), [vsprojects/core/core.vcxproj:1-26]()

## System Architecture Overview

The PCSX-Redux system is organized into several major subsystems coordinated by a central global system object.

### Global System Management

The `PCSX::System` class is an abstract interface for host-specific operations [src/core/system.h:128-195](). The concrete implementation `SystemImpl` in `main.cc` handles:

- **Logging**: Routing logs to stdout, log files, and the UI [src/main/main.cc:66-82]().
- **Event Bus**: A shared `EventBus` for inter-system communication (e.g., `LogMessage`, `VSync`, `Pause`) [src/core/system.h:57-126]().
- **Resource Discovery**: Finding localization files and assets [src/core/system.h:203-208]().
- **Main Loop**: Integrating with `libuv` for asynchronous I/O and event processing [src/main/main.cc:135]().

### Subsystem Initialization
The `PCSX::Emulator` class acts as the container for all emulated hardware components [src/core/psxemulator.h:97-188]().

| Component | Class / Factory | Responsibility |
| :--- | :--- | :--- |
| **CPU** | `R3000Acpu` | MIPS R3000A Interpreter/DynaRec [src/core/psxemulator.cc:147]() |
| **GPU** | `PCSX::GPU` | Rendering via OpenGL or Software backend [src/core/psxemulator.cc:151]() |
| **Memory** | `PCSX::Memory` | RAM, BIOS, and Hardware Register mapping [src/core/psxemulator.cc:146]() |
| **CD-ROM** | `PCSX::CDRom` | Disc image and audio handling [src/core/psxemulator.cc:60]() |
| **Audio** | `PCSX::SPU::impl` | Sound processing and ADPCM decoding [src/core/psxemulator.cc:78]() |
| **I/O** | `PCSX::Pads` | Controller and Memory Card interface [src/core/psxemulator.cc:71]() |

Sources: [src/main/main.cc:48-159](), [src/core/psxemulator.cc:58-79](), [src/core/system.h:128-195]()

## Modernization Objectives

PCSX-Redux addresses several key areas where the original PCSX architecture was insufficient for modern development needs:

### Code Quality and Standards
The project uses modern C++ features and a dual build system. Windows development uses Visual Studio solutions [vsprojects/pcsx-redux.sln](), while Linux and macOS use a robust `Makefile` system. Dependencies like `GLFW`, `gl3w`, `ffmpeg` (libavcodec), and `miniaudio` are integrated directly into the monolithic build [src/gui/gui.cc:27-37](), [vsprojects/core/core.vcxproj:128-154]().

### Developer Experience
- **Integrated Debugger**: The GUI includes widgets for assembly, breakpoints, callstacks, and VRAM visualization [src/gui/gui.h:39-62]().
- **Lua Scripting**: Extensive Lua bindings allow for emulator automation and UI extension [src/core/psxemulator.cc:84-137]().
- **GDB Server**: Built-in GDB server support for debugging MIPS code with external tools [src/core/psxemulator.h:113]().

### Performance and Compatibility
- **Hardware Rendering**: A modern OpenGL backend for high-performance rendering [src/core/psxemulator.cc:151]().
- **PGXP Support**: Includes PGXP (Parallel Graphical Extension Processing) for improved 3D precision [src/core/psxemulator.cc:187]().
- **Memory Sanitization**: The memory system supports sanitization to detect uninitialized reads or invalid accesses.

Sources: [README.md:22-29](), [src/gui/gui.cc:27-37](), [src/core/psxemulator.cc:84-137](), [vsprojects/core/core.vcxproj:128-154]()

Sources: [README.md:21-29](), [vsprojects/pcsx-redux.sln:1-15](), [src/gui/gui.cc:27-37](), [src/core/psxemulator.h:113-188](), [src/core/psxemulator.cc:84-187]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/support/version-linux.cc](src/support/version-linux.cc)
- [src/support/version-macos.cc](src/support/version-macos.cc)
- [src/support/version-windows.cc](src/support/version-windows.cc)
- [src/support/version.cc](src/support/version.cc)
- [src/support/version.h](src/support/version.h)
- [tools/linux-mips/spawn-compiler.sh](tools/linux-mips/spawn-compiler.sh)
- [tools/win32-gdb/Dockerfile](tools/win32-gdb/Dockerfile)
- [tools/win32-mips/Dockerfile](tools/win32-mips/Dockerfile)

</details>



This document details the hardware and software requirements for running PCSX-Redux on modern operating systems. It covers architecture support, graphics API requirements, platform-specific notes, and the underlying support systems for auto-updates and cross-compilation toolchains.

## Supported Operating Systems

PCSX-Redux is a cross-platform project supporting 64-bit environments across Windows, Linux, and macOS [README.md:5-10](), [README.md:44]().

```mermaid
graph TB
    subgraph "Host OS Support"
        Win["Windows x64\nREADME.md"]
        Lin["Linux x64/ARM64\nREADME.md"]
        Mac["macOS ARM/Intel\nREADME.md"]
    end

    subgraph "Update Implementation Entities"
        WinUp["PCSX::Update::applyUpdate\nsrc/support/version-windows.cc"]
        LinUp["PCSX::Update::applyUpdate\nsrc/support/version-linux.cc"]
        MacUp["PCSX::Update::applyUpdate\nsrc/support/version-macos.cc"]
    end

    Win --> WinUp
    Lin --> LinUp
    Mac --> MacUp
```
Sources: [README.md:5-10](), [src/support/version-windows.cc:36-156](), [src/support/version-linux.cc:40-70](), [src/support/version-macos.cc:38-48]()

### Windows Requirements
- **Architecture:** x86-64 (Intel/AMD 64-bit) [README.md:7]().
- **Development:** Visual Studio 2022 Community Edition with the `Desktop development with C++` workload [README.md:70]().
- **Dependencies:** Managed automatically via NuGet on the first build of `vsprojects\pcsx-redux.sln` [README.md:70]().

### Linux Requirements
- **Architecture:** x86-64 and ARM64 64-bit builds distributed as portable AppImages [README.md:8-9]().
- **Runtime:** Requires a modern Linux distribution with standard 64-bit GLIBC and X11/Wayland display server support.

### macOS Requirements
- **Architecture:** Apple Silicon (ARM64) and Intel x64 [README.md:10](), [README.md:42]().
- **Security Note:** Because builds are currently unsigned, macOS may present a security warning ("can't be opened because Apple cannot check it for malicious software"). Users can bypass this by right-clicking the app and selecting **Open**, or via macOS Settings > Privacy & Security [README.md:47-58]().

Sources: [README.md:5-58](), [README.md:70]()

## Hardware Requirements

### CPU Architecture
PCSX-Redux requires a 64-bit processor to execute its core emulation routines and dynamic recompilers [README.md:44](). Compilers targeting C++23 standards are required when building from source [README.md:60]().

### Graphics (GPU)
All builds are strictly 64-bit and require a GPU and graphics driver capable of creating at least an OpenGL 3.0 context [README.md:44](). The emulator attempts to initialize an OpenGL 3.2 core profile first, falling back to 3.0 if necessary [README.md:44]().

```mermaid
graph TD
    subgraph "Graphics Initialization"
        Init["PCSX Main Entry"] --> Context["OpenGL Context Request"]
        Context --> Check32{"OpenGL 3.2 Core Profile?"}
        Check32 -- Yes --> Use32["Initialize OpenGL 3.2 Core"]
        Check32 -- No --> Fallback["Fallback to OpenGL 3.0 Context"]
    end

    subgraph "Update Subsystem"
        Ver["PCSX::VersionInfo\nsrc/support/version.cc"] --> DL["PCSX::Update\nsrc/support/version.h"]
    end
```
Sources: [README.md:44](), [src/support/version.cc:40-72](), [src/support/version.h:48-71]()

Sources: [README.md:44](), [src/support/version.cc:40-72](), [src/support/version.h:48-71]()

## Software Dependencies and Update Subsystem

The emulator incorporates update management and version verification logic handled through `PCSX::VersionInfo` [src/support/version.cc:40]() and `PCSX::Update` [src/support/version.h:48](). Platform-specific update mechanisms handle application self-updates:
- **Windows:** Generates and executes a PowerShell upgrade script (`pcsx-redux-update.ps1`) that validates file hashes (`MD5`) before replacing binaries [src/support/version-windows.cc:36-156]().
- **Linux:** Unpacks updates and invokes desktop environment file managers via `dbus-send` to expose the new binary [src/support/version-linux.cc:40-70]().
- **macOS:** Downloads disk image packages (`.dmg`) and mounts them using the system `open` command [src/support/version-macos.cc:38-48]().

Sources: [src/support/version.cc:40-153](), [src/support/version-windows.cc:36-156](), [src/support/version-linux.cc:40-70](), [src/support/version-macos.cc:38-48]()

## PlayStation Development Requirements

Compiling OpenBIOS or custom MIPS R3000A software for the PlayStation 1 requires a cross-compiler toolchain (`mipsel-none-elf`) [README.md:74-94]().
- **Windows Toolchain Setup:** Automated via the `mips.ps1` PowerShell installation script (`mips install 16.2.0`) [README.md:76-84]().
- **Linux/Docker Toolchain Build:** Custom GCC and binutils build scripts and Dockerfiles are provided under `tools/` for reproducible cross-compiler generation [tools/win32-mips/Dockerfile:3-87](), [tools/linux-mips/spawn-compiler.sh:1-41]().

Sources: [README.md:74-94](), [tools/win32-mips/Dockerfile:3-87](), [tools/linux-mips/spawn-compiler.sh:1-41]()

---

# Page: Hardware Add-ons and PCB Designs

# Hardware Add-ons and PCB Designs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware/PowerReplayUSB/PowerReplayUSB - BOM.csv](hardware/PowerReplayUSB/PowerReplayUSB - BOM.csv)
- [hardware/PowerReplayUSB/README.md](hardware/PowerReplayUSB/README.md)
- [hardware/PowerReplayUSBC/PowerReplayUSBC - BOM.csv](hardware/PowerReplayUSBC/PowerReplayUSBC - BOM.csv)
- [hardware/README.md](hardware/README.md)
- [tools/README.md](tools/README.md)
- [tools/exe2iso/README.md](tools/exe2iso/README.md)
- [tools/exe2iso/exe2iso.cc](tools/exe2iso/exe2iso.cc)
- [vsprojects/authoring/authoring.vcxproj](vsprojects/authoring/authoring.vcxproj)
- [vsprojects/exe2iso/exe2iso.vcxproj](vsprojects/exe2iso/exe2iso.vcxproj)
- [vsprojects/exe2iso/exe2iso.vcxproj.filters](vsprojects/exe2iso/exe2iso.vcxproj.filters)

</details>



The PCSX-Redux project maintains a dedicated `hardware` directory containing open-source PCB designs and hardware modifications for the PlayStation 1 [hardware/README.md:1-3](). These designs facilitate modern development, high-speed data transfer, and hardware-level debugging by bridging the console's legacy interfaces—such as the Parallel I/O (PIO), Serial I/O (SIO), and Memory Card slots—to modern USB-C interfaces and developer workstations [hardware/README.md:1-19]().

## Overview of Hardware Modules

The hardware directory covers several categories of expansion boards, breakout connectors, and flash cartridge modifications:

| Project | Interface | Key Components | Purpose |
| --- | --- | --- | --- |
| **PIO-Dev** | Parallel I/O | FT232H, CPLD/FPGA | High-speed development, bus sniffing, and BIOS replacement. |
| **PIO-Dev-Lite** | Parallel I/O | FT232H, Flash, CH376 headers | Compact PIO dev board with USB mass storage support via CH376 modules. |
| **Pico-Dev** | Parallel I/O | RP2040-Zero, Schottky diode | Minimalist PIO expansion board powered by a Raspberry Pi Pico [hardware/README.md:15](). |
| **PowerReplayUSB / USBC** | Parallel I/O (Cartridge) | FT232H, 74AHC02, 93LC56B EEPROM | USB modification for the Power Replay / Action Replay flash cartridge [hardware/README.md:17](), [hardware/PowerReplayUSB/README.md:1-3](). |
| **MC-Breakout** | Memory Card Slot | Passive headers | Breakout board fitting directly into the memory card slot for signal probing [hardware/README.md:7](). |
| **PIO-Breakout** | Parallel I/O Port | Passive pass-through | Signal sniffing and breakout for the expansion port [hardware/README.md:9](). |

Sources: [hardware/README.md:1-19]()

## PowerReplayUSB and FT232H Fast Communication

The **PowerReplayUSB** (and its USB-C variant, **PowerReplayUSBC**) is a drop-in FT232H modification board designed to solder onto the castellations of the Power Replay parallel flash cartridge where the original communication buffer was omitted [hardware/PowerReplayUSB/README.md:1-3](). 

### Hardware Specifications and Register Mapping
The FT232H communicates via the expansion bus address space. It responds when address lines $A2=0$ and $A4=0$ anywhere within the range `0x1f060000` to `0x1f07ffff`, with writes specifically decoded at `0x1f060008` [hardware/PowerReplayUSB/README.md:14-15]().

*   **Data Register**: `0x1f060008` [hardware/PowerReplayUSB/README.md:17]()
*   **Status Register**: `0x1f060009` (Bit 0 indicates read readiness, Bit 1 indicates write readiness; bits 4–7 track the next byte in the receive FIFO) [hardware/PowerReplayUSB/README.md:18]()

The circuit relies on specific component choices for 5V rail compatibility:
*   **GATES**: `74AHC02` (or `74HC02`) powered from the cart's 5V rail. Low-voltage families like `74LVC02` are avoided because their supply voltage is limited to 3.6V [hardware/PowerReplayUSB/README.md:9]().
*   **EEPROM**: `93LC56B` (LCSC part `C190271`), matching the configuration specified in the FTDI datasheet [hardware/PowerReplayUSB/README.md:10]().
*   **Bridge IC**: FT232HQ (`QFN48`, LCSC `C82158`) [hardware/PowerReplayUSB/PowerReplayUSB - BOM.csv:14]().

**PowerReplayUSB Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "Hardware Entity Space"
        A["FT232H USB Controller"] --> B["74AHC02 Logic Gates"]
        B --> C["Power Replay Cart Bus (0x1f060008)"]
    end

    subgraph "Emulation & Driver Space"
        C --> D["SIO1 Class (src/core/sio1.cc)"]
        D --> E["UvFifo / Host Socket"]
    end

    subgraph "Code Entities"
        D_CE["PCSX::SIO1"]
        E_CE["PCSX::UvFifo"]
    end

    D --- D_CE
    E --- E_CE
```
Sources: [hardware/PowerReplayUSB/README.md:1-22](), [hardware/PowerReplayUSB/PowerReplayUSB - BOM.csv:1-15](), [src/core/sio1.cc:45-58]()

## SIO1 and Serial Communication Hardware

The `SIO1` subsystem in the emulator interfaces with both host network sockets and hardware implementations like the FT232H serial links [hardware/README.md:19](). 

### SIO1 Data Flow and Protocols
The emulator supports two primary modes for serial communication:
*   **Raw Mode**: Unformatted byte-stream transmission [src/core/sio1.h:71]().
*   **Protobuf Mode**: Structured packet framing using Google Protocol Buffers for robust flow control and state synchronization [src/core/sio1.h:71]().

### Serial Hardware Logic
```mermaid
graph TD
    subgraph "PS1 Console / Emulator Core"
        A["SIO1 Registers (m_regs)"] -- "Read/Write" --> B["SIO1 Class"]
        B -- "Interrupt Signal" --> C["IRQ8_SIO"]
    end

    subgraph "Communication Layer"
        B -- "serialize()" --> D["SIOPayload (Protobuf)"]
        D -- "transmit()" --> E["UvFifo / TCP Socket"]
        E -- "USB-Serial Bridge" --> F["FT232H Hardware"]
    end

    subgraph "Code Entities"
        B_CE["PCSX::SIO1"]
        E_CE["PCSX::UvFifo"]
        D_CE["PCSX::SIOPayload"]
    end

    B --- B_CE
    E --- E_CE
    D --- D_CE
```
Sources: [src/core/sio1.h:38-60](), [src/core/sio1.cc:45-58](), [src/core/sio1-server.cc:94-106]()

## Hardware Register Mapping and Debugging Interface

The `SIO1` hardware registers are mapped within the emulator to allow debugging interfaces to inspect physical or emulated serial states in real time [src/gui/widgets/sio1.cc:39-110]().

| Register | Purpose | Implementation |
| --- | --- | --- |
| `0x1f801050` | SIO Data | `readData8`, `writeData8` [src/core/sio1.cc:145-155]() |
| `0x1f801054` | SIO Status | `readStat32` [src/core/sio1.cc:191-194]() |
| `0x1f801058` | SIO Mode | `readMode16` [src/core/sio1.h:140-141]() |
| `0x1f80105a` | SIO Control | `readCtrl16` [src/core/sio1.h:133-134]() |
| `0x1f80105e` | SIO Baud | `readBaud16` [src/core/sio1.h:130-131]() |

**Hardware Debugging Interface Mapping**
```mermaid
graph LR
    subgraph "GUI Space"
        W["Widgets::SIO1"] -- "draw()" --> UI["ImGui Window"]
        UI -- "Register Text" --> RT["SIO1RegisterText"]
    end

    subgraph "Code Space"
        W -- "Accesses" --> R["SIO1Registers struct"]
        R -- "Reflects" --> HW["Physical Hardware State"]
    end

    RT_CE["status_text"]
    RT_CE2["mode_text"]
    RT_CE3["control_text"]

    RT --- RT_CE
    RT --- RT_CE2
    RT --- RT_CE3
```
Sources: [src/gui/widgets/sio1.h:31-43](), [src/gui/widgets/sio1.cc:39-110](), [src/core/sio1.h:38-44]()

## High-Speed PIO-Dev and Expansion Board Features

The **PIO-Dev** and **PIO-Dev-Lite** boards provide advanced capabilities via the PlayStation Parallel I/O expansion port [hardware/README.md:11-13]():
*   **BIOS Redirection**: Overrides the internal console ROM with custom firmware like **OpenBIOS** [hardware/README.md:11]().
*   **DMA Injection**: Fast data transfers directly into system RAM over the parallel bus [hardware/README.md:11]().
*   **Mass Storage Integration**: PIO-Dev-Lite includes headers for a **CH376** USB module, allowing software projects to interface with USB mass storage devices [hardware/README.md:13]().
*   **Pico-Dev**: A streamlined alternative built around a Raspberry Pi Pico (`RP2040-Zero`) and a Schottky diode, providing a simple, low-cost expansion interface [hardware/README.md:15]().

Sources: [hardware/README.md:11-15]()

---

# Page: Application Entrypoint and Frontend Modes

# Application Entrypoint and Frontend Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/arguments.cc](src/core/arguments.cc)
- [src/core/arguments.h](src/core/arguments.h)
- [src/core/gdb-server-none.cc](src/core/gdb-server-none.cc)
- [src/core/psxemulator.cc](src/core/psxemulator.cc)
- [src/core/psxemulator.h](src/core/psxemulator.h)
- [src/core/sio1-server-none.cc](src/core/sio1-server-none.cc)
- [src/core/system.h](src/core/system.h)
- [src/core/ui.cc](src/core/ui.cc)
- [src/core/ui.h](src/core/ui.h)
- [src/core/web-server-none.cc](src/core/web-server-none.cc)
- [src/gui/gui.cc](src/gui/gui.cc)
- [src/gui/gui.h](src/gui/gui.h)
- [src/lua/luv-glue-none.cc](src/lua/luv-glue-none.cc)
- [src/lua/luv-glue.cc](src/lua/luv-glue.cc)
- [src/lua/luv-glue.h](src/lua/luv-glue.h)
- [src/main/main.cc](src/main/main.cc)
- [src/main/terminalui.cc](src/main/terminalui.cc)
- [src/main/terminalui.h](src/main/terminalui.h)
- [src/main/textui.cc](src/main/textui.cc)
- [src/main/textui.h](src/main/textui.h)
- [src/support/network-none.cc](src/support/network-none.cc)
- [src/support/uvfile-wasm.h](src/support/uvfile-wasm.h)
- [third_party/uv-wasm-stub/uv.h](third_party/uv-wasm-stub/uv.h)
- [vsprojects/imgui_lua_bindings/imgui_lua_bindings.vcxproj](vsprojects/imgui_lua_bindings/imgui_lua_bindings.vcxproj)
- [vsprojects/imgui_lua_bindings/packages.config](vsprojects/imgui_lua_bindings/packages.config)
- [vsprojects/luv/luv.vcxproj](vsprojects/luv/luv.vcxproj)
- [vsprojects/main/main.vcxproj](vsprojects/main/main.vcxproj)
- [vsprojects/main/main.vcxproj.filters](vsprojects/main/main.vcxproj.filters)
- [vsprojects/main/packages.config](vsprojects/main/packages.config)

</details>



## Purpose and Scope
This page details the initialization sequence, application entrypoint, core system abstraction singleton (`SystemImpl`), command-line argument configuration (`src/core/arguments.cc`), and the three primary frontend execution modes supported by PCSX-Redux: the full ImGui-based graphical user interface (GUI), TerminalUI/TextUI modes, and headless/WebAssembly (WASM) builds. 

---

## 1. Application Entrypoint and Initialization (`src/main/main.cc`)
The application execution begins at the standard platform entrypoint (`main`), which constructs command-line argument structures, initializes libuv event loops, instantiates the emulation core (`PCSX::Emulator`), and configures the `SystemImpl` singleton.

```mermaid
graph TD
    subcode["Code Execution Space"]
    Main["main() [src/main/main.cc]"] --> Args["CommandLine::args"]
    Args --> SystemCtor["SystemImpl::SystemImpl(args) [src/main/main.cc:169]"]
    SystemCtor --> ArgsParser["PCSX::Arguments [src/core/arguments.cc:26]"]
    SystemCtor --> EmulatorInit["PCSX::Emulator [src/core/psxemulator.cc:83]"]
    EmulatorInit --> UISelect{"Frontend Mode Selection"}
    UISelect -->|GUI Mode| GUICtor["PCSX::GUI [src/gui/gui.cc:166]"]
    UISelect -->|TUI Mode| TUICtor["TerminalUI [src/main/terminalui.cc]"]
    UISelect -->|TextUI Mode| TextUICtor["TextUI [src/main/textui.cc]"]
    GUICtor --> MainLoop["UI Loop / uv_run()"]
    TUICtor --> MainLoop
    TextUICtor --> MainLoop
```
*Figure 1: Application Boot Sequence and Frontend Dispatch.*

Sources: `[src/main/main.cc:57-178]`, `[src/core/arguments.cc:26-65]`, `[src/core/psxemulator.cc:83-112]`, `[src/gui/gui.cc:166-182]()`.

---

## 2. The `SystemImpl` Singleton
The core emulation environment requires a concrete implementation of the abstract `PCSX::System` interface defined in `src/core/system.h`. In the main application, this is fulfilled by `SystemImpl`, residing in `src/main/main.cc`.

`SystemImpl` acts as the central router for system-wide behaviors, including:
* **BIOS Output Redirection:** Intercepting BIOS `putc` calls (`biosPutc`) and streaming formatted lines to loggers [src/main/main.cc:58-65]().
* **Message & Log Dispatch:** Handling notifications (`message`), logs (`log`), and raw printing (`printf`), conditional on command-line flags and active UI bindings [src/main/main.cc:72-97]().
* **Lua Message Handling:** Routing script outputs to `stderr`/`stdout` or the GUI console [src/main/main.cc:99-113]().
* **Emulation Flow Control:** Managing soft/hard resets (`softReset`, `hardReset`) and signaling execution flow events via the event bus [src/main/main.cc:120-132]().
* **Portable Directory Discovery:** Locating configuration files (`pcsx.json`) and version resource metadata relative to the executable path [src/main/main.cc:156-167]().

```mermaid
graph TD
    subcode["SystemImpl Execution Flow"]
    MIPS["MIPS BIOS / Emulation Core"] -->|biosPutc / log| SystemImpl["SystemImpl [src/main/main.cc:57]"]
    SystemImpl -->|Check Arguments| ArgCheck["Arguments::isGUILogsEnabled() / isStdoutEnabled()"]
    ArgCheck -->|GUI Enabled| GUIRoute["s_ui->addLog() / addNotification()"]
    ArgCheck -->|Stdout Enabled| StdoutRoute["SystemImpl::writeStdout()"]
    ArgCheck -->|Logfile Set| FileRoute["m_logfile->write()"]
    SystemImpl -->|Signal Bus| EventBus["m_eventBus->signal(Events::LogMessage)"]
```
*Figure 2: Logging and Message Dispatch Data Flow through `SystemImpl`.*

Sources: `[src/core/system.h:133-196]`, `[src/main/main.cc:57-178]()`.

---

## 3. Command-Line Argument Handling (`src/core/arguments.cc`)
Command-line options are parsed via `CommandLine` flags and encapsulated within the `PCSX::Arguments` class (`src/core/arguments.h`, `src/core/arguments.cc`). 

| Argument Flag | Internal State Property | Description |
| :--- | :--- | :--- |
| `-stdout`, `-cli`, `-no-ui` | `m_stdoutEnabled` | Enables standard output logging. |
| `-lua_stdout`, `-cli`, `-no-ui` | `m_luaStdoutEnabled` | Directs Lua interpreter console output to stdout. |
| `-tui` | `m_tuiEnabled` | Activates Terminal User Interface mode (disables direct stdout interleaving). |
| `-testmode`, `-no-gui-log` | `m_guiLogsEnabled` | Suppresses GUI log window populating. |
| `-testmode` | `m_testModeEnabled` | Enables automated execution test mode. |
| `-portable`, `pcsx.json` presence | `m_portable` | Forces portable configuration storage mode relative to executable path. |
| `-safe`, `-testmode`, `-cli` | `m_safeModeEnabled` | Bypasses loading of local `pcsx.json` settings. |
| `-resetui` | `m_uiResetRequested` | Requests factory reset of ImGui window layouts. |
| `-noshaders` | `m_shadersDisabled` | Disables custom GLSL shader pipelines. |
| `-shmdisplay` | `m_shmDisplayEnabled` | Shares display framebuffer and pad inputs with host via shared memory. |
| `-viewports` / `-no-viewports` | `m_viewportsEnabled` | Toggles ImGui multi-window viewport support. |

Sources: `[src/core/arguments.cc:26-65]`, `[src/core/arguments.h:31-110]()`.

---

## 4. Frontend Modes Overview & Architecture
PCSX-Redux supports three major frontend operational paradigms depending on user requirements, target platforms, and build configurations.

### 4.1. Full GUI Mode
The primary frontend leverages SDL3 window management, an OpenGL 3.3 / OpenGL ES 3.0 context, and Dear ImGui (`src/gui/gui.cc`). 
* **Initialization:** Constructs the `PCSX::GUI` class, registers event listeners on `g_system->m_eventBus`, and loads persistent layout settings from `pcsx.json` [src/gui/gui.cc:166-182]().
* **Rendering Loop:** Polls SDL events, updates ImGui frames, renders specialized debugging widgets (Assembly Viewer, VRAM Viewer, Memory Card Manager, Typed Debugger), and executes the OpenGL swap buffers [src/gui/gui.h:101-149]().

Sources: `[src/gui/gui.cc:1-191]`, `[src/gui/gui.h:1-149]()`.

### 4.2. TerminalUI and TextUI
For headless test environments, lightweight server nodes, or terminal-bound debugging sessions, PCSX-Redux provides alternative console interfaces:
* **TerminalUI (`src/main/terminalui.cc`):** Provides an interactive text-based terminal interface using curses-like abstractions, enabling inspection of execution state without requiring an OpenGL graphics context.
* **TextUI (`src/main/textui.cc`):** Provides minimal line-oriented output streams for automated runner tasks and headless logging.

Sources: `[src/main/main.cc:47-48]`, `[vsprojects/main/main.vcxproj:126-127]()`.

### 4.3. Headless and WebAssembly Builds
When compiled for browser-based or constrained WebAssembly (WASM) environments, libuv file systems, threading primitives, and network sockets are replaced with synchronous, stubbed equivalents via `src/support/uvfile-wasm.h`.
* **Synchronous File Stubs:** `UvFile` inherits from `PosixFile` and `UvThreadOp`, executing synchronous file operations directly without background worker threads [src/support/uvfile-wasm.h:90-106]().
* **Network Stubs:** `UvFifo` and `UvFifoListener` provide safe no-op or failed-state behaviors where TCP sockets are unavailable [src/support/uvfile-wasm.h:108-122]().

Sources: `[src/support/uvfile-wasm.h:27-124]()`.

---

# Page: Core Emulation Systems

# Core Emulation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [vsprojects/core/core.vcxproj](vsprojects/core/core.vcxproj)
- [vsprojects/core/core.vcxproj.filters](vsprojects/core/core.vcxproj.filters)
- [vsprojects/gui/gui.vcxproj](vsprojects/gui/gui.vcxproj)
- [vsprojects/gui/gui.vcxproj.filters](vsprojects/gui/gui.vcxproj.filters)

</details>



This document provides an overview of the fundamental emulation components that comprise the PlayStation 1 hardware emulation in PCSX-Redux. These systems work together to accurately recreate the behavior of the original PlayStation hardware, including the MIPS R3000A CPU, GPU rendering pipeline, memory subsystem, CD-ROM, SPU, and various I/O controllers.

For detailed information about specific subsystems, see [CPU Emulation](#2.1), [GPU Rendering](#2.2), [Memory Management](#2.3), [CD-ROM Subsystem](#2.4), [Sound Processing Unit (SPU)](#2.5), [Input/Output Systems](#2.6), and [Save States and Rewind](#2.7).

## System Architecture Overview

The core emulation architecture is built around several interconnected subsystems that mirror the original PlayStation hardware design. Each subsystem is implemented as a modular component with well-defined interfaces, allowing for different implementation strategies (such as interpreted vs. dynamic recompilation for the CPU, or software vs. hardware-accelerated rendering for the GPU).

### High-Level System Interaction

```mermaid
graph TB
    subgraph "Core Emulation Systems"
        CPU["R3000Acpu<br/>MIPS Processor"]
        GPU["GPU<br/>Graphics Processor"]
        Memory["Memory<br/>System RAM & VRAM"]
        HW["HW<br/>Hardware Registers"]
        DMA["DMA Controllers<br/>Direct Memory Access"]
        SPU["SPUInterface<br/>Sound Processor"]
        CDROM["CDRom<br/>Disc Controller"]
        SIO["SIO/SIO1<br/>Serial I/O"]
    end
    
    CPU --> Memory
    CPU --> HW
    GPU --> Memory
    GPU --> DMA
    HW --> DMA
    DMA --> Memory
    DMA --> SPU
    DMA --> GPU
    SPU --> Memory
    CDROM --> Memory
    SIO --> HW
    
    Memory --> CPU
    HW --> CPU
```

Sources: [src/core/psxemulator.h:69-94](), [src/core/r3000a.h:183-198](), [src/core/psxhw.cc:66-133]()

---

## 2.1 CPU Emulation

The CPU emulation subsystem executes MIPS R3000A instructions and manages execution state, interrupts, and cycle counting. PCSX-Redux provides both a reference instruction interpreter (`InterpretedCPU`) and high-performance dynamic recompilers for x86-64 (`DynaRecCPU`) and ARM64 platforms. It also handles coprocessor execution, including the Geometry Transformation Engine (COP2/GTE) and PGXP precision geometry processing.

For details, see [CPU Emulation](#2.1).

Sources: [src/core/r3000a.h:84-257](), [src/core/psxinterpreter.cc:84-104](), [src/core/r3000a.cc:40-55]()

---

## 2.2 GPU Rendering

The GPU subsystem processes GP0 and GP1 command streams, manages VRAM storage, and coordinates display synchronization. Rendering is handled through an abstract base class `PCSX::GPU` which supports multiple backends: an OpenGL hardware-accelerated renderer (`OpenGL_GPU`) and a high-accuracy software rasterizer (`SoftGPU`).

For details, see [GPU Rendering](#2.2).

Sources: [src/core/gpu.h:46-133](), [vsprojects/core/core.vcxproj.filters:124-126]()

---

## 2.3 Memory Management

The memory management system implements address translation via fast Look-Up Tables (LUTs) mapping the 4GB MIPS address space to physical WRAM, BIOS ROM, expansion memory, and hardware registers. This subsystem also integrates the Memory Sanitizer (`msan`) for uninitialized access detection, hardware I/O dispatch via the `HW` class, DMA channels, and the MDEC macroblock decoder.

For details, see [Memory Management](#2.3).

Sources: [src/core/psxmem.h:56-200](), [src/core/psxmem.cc:100-136](), [src/core/psxhw.cc:66-129]()

---

## 2.4 CD-ROM Subsystem

The CD-ROM emulation layer models the CXD1199 buffer/decoder chip and CD drive mechanics via the `CDRom` interface. It supports various disc image formats (CUE/BIN, MDS, PBP, ECM, CCD, TOC), PPF patching, ISO9660 reading, CDDA and XA audio decoding, and precise interrupt scheduling.

For details, see [CD-ROM Subsystem](#2.4).

Sources: [src/core/cdrom.h:42-100](), [src/core/cdrom.cc:45-144]()

---

## 2.5 Sound Processing Unit (SPU)

The Sound Processing Unit emulation manages ADPCM audio decoding, ADSR envelope generation, pitch interpolation, XA audio mixing, reverb effects, and noise generation via an asynchronous mixer thread. Audio output is delivered through an SDL backend, with full state serialization support for save states.

For details, see [Sound Processing Unit (SPU)](#2.5).

Sources: [src/core/spu.cc:1-25]()

---

## 2.6 Input/Output Systems

Input/output systems handle peripheral communication via the SIO serial controller (gamepads, multi-tap, and memory cards), the `PadsImpl` input abstraction layer supporting keyboard, mouse, and SDL gamepads with rumble, the `MemoryCard`/`PocketStation` storage classes, the SIO1 serial link cable server, and PIO expansion cart interfaces.

For details, see [Input/Output Systems](#2.6).

Sources: [src/core/sio.cc:1-50](), [src/core/pad.cc:1-50]()

---

## 2.7 Save States and Rewind

Save state serialization uses a Protobuf-based schema (`src/core/sstate.*`, `src/support/protobuf.h`) to capture complete machine state, including memory, registers, and per-subsystem data. The emulator also features a high-speed ring buffer in `PCSX::Emulator` enabling real-time rewind functionality.

For details, see [Save States and Rewind](#2.7).

Sources: [src/core/sstate.h:30-100](), [src/core/sstate.cc:36-60]()

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/mdec.cc](src/core/mdec.cc)
- [src/core/mdec.h](src/core/mdec.h)
- [src/core/psxcounters.cc](src/core/psxcounters.cc)
- [src/core/psxcounters.h](src/core/psxcounters.h)
- [src/core/psxdma.h](src/core/psxdma.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [tests/sstate-mdec.cc](tests/sstate-mdec.cc)

</details>



This page provides a high-level overview of the CPU emulation systems in PCSX-Redux, which emulate the PlayStation's MIPS R3000A processor (`[src/core/r3000a.h]()`). PCSX-Redux supports multiple execution backends, including an interpreter for maximum compatibility and debugging precision, alongside dynamic recompilers (JIT) for x86-64 and ARM64 architectures. 

For detailed technical specifications, refer to the child pages:
- [Interpreted CPU](#2.1.1)
- [x86-64 Dynamic Recompiler](#2.1.2)
- [ARM64 Dynamic Recompiler](#2.1.3)
- [GTE and PGXP](#2.1.4)

---

## Base CPU Interface (`R3000Acpu`)

The abstract base class `R3000Acpu` (`[src/core/r3000a.h]()`) defines the standard interface for all CPU emulation backends. It encapsulates the complete processor state within the `psxRegisters` structure (`[src/core/r3000a.h:198-216]()`), which includes General Purpose Registers (`psxGPRRegs`), Coprocessor 0 control registers (`psxCP0Regs`), GTE registers (`psxCP2Data`, `psxCP2Ctrl`), program counter (`PCRegister`), execution cycles, and instruction cache structures.

The CPU backend is selected during initialization in `R3000Acpu::psxInit()` (`[src/core/r3000a.cc:40-55]()`), which checks user settings to instantiate either the dynamic recompiler or fall back to the interpreter (`[src/core/r3000a.cc:45-49]`).

**CPU Architecture to Code Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["CPU Emulation Core"] --> B["Interpreted Execution"]
        A --> C["x86-64 JIT Recompiler"]
        A --> D["ARM64 JIT Recompiler"]
    end

    subgraph "Code Entity Space"
        B --> E["class InterpretedCPU\n[src/core/psxinterpreter.cc:91]"]
        C --> F["class DynaRecCPU (x86-64)\n[src/core/DynaRec_x64/recompiler.h:96]"]
        D --> G["class DynaRecCPU (AA64)\n[src/core/DynaRec_aa64/recompiler.h:97]"]
        E --> H["struct psxRegisters\n[src/core/r3000a.h:198]"]
        F --> H
        G --> H
    end
```

Sources: `[src/core/r3000a.h:198-216]`, `[src/core/r3000a.cc:40-55]`, `[src/core/psxinterpreter.cc:91-95]`

---

## Interpreted CPU (`InterpretedCPU`)

The `InterpretedCPU` class (`[src/core/psxinterpreter.cc:91-95]()`) executes MIPS R3000A instructions sequentially by decoding instruction opcodes and dispatching them through function pointer tables (`s_pPsxBSC`, `s_pPsxSPC`, `s_pPsxREG`, `s_pPsxCP0`, `s_pPsxCP2`) (`[src/core/psxinterpreter.cc:146-155]()`). It provides exact cycle tracking, branch delay slot management, and exception handling.

For complete details on instruction dispatch, load delay emulation, and timing loops, see [Interpreted CPU](#2.1.1).

**Interpreter Instruction Dispatch**

```mermaid
flowchart TD
    subgraph "Execution Loop [src/core/psxinterpreter.cc]"
        FETCH["Fetch Instruction from PC"] --> DECODE["Extract Opcode & Lookup Handler"]
        DECODE --> DISPATCH["Execute (this->*func)(code)"]
        DISPATCH --> TEST["branchTest() & Counter Update"]
        TEST --> CHECK{"Run Budget Exceeded?"}
        CHECK -->|No| FETCH
        CHECK -->|Yes| EXIT["Return to Emulator Main Loop"]
    end
```

Sources: `[src/core/psxinterpreter.cc:91-165]`, `[src/core/psxinterpreter.cc:2680-2715]`

---

## Dynamic Recompilers (x86-64 and ARM64)

To achieve high-performance execution, PCSX-Redux implements two native dynamic recompilers that translate MIPS blocks into host machine code at runtime (`[src/core/r3000a.h:40-58]()`). Both systems utilize a Lookup Table (LUT) cache (`m_recompilerLUT`) to map guest RAM and BIOS addresses directly to compiled native code blocks.

- **x86-64 Dynamic Recompiler**: Uses the Xbyak code generation library (`[src/core/DynaRec_x64/recompiler.h]`) to emit optimized x86-64 instructions. For details, see [x86-64 Dynamic Recompiler](#2.1.2).
- **ARM64 Dynamic Recompiler**: Uses the VIXL library (`[src/core/DynaRec_aa64/recompiler.h]`) to target Apple Silicon and other AArch64 platforms. For details, see [ARM64 Dynamic Recompiler](#2.1.3).

**Dynamic Recompiler Block Translation Flow**

```mermaid
graph LR
    subgraph "JIT Pipeline"
        MIPS["MIPS Instruction Block"] --> LOOKUP["Check m_recompilerLUT"]
        LOOKUP -->|Miss| RECOMPILE["recompile() Method"]
        LOOKUP -->|Hit| EXEC["Execute Cached Native Block"]
        RECOMPILE --> EMIT["Emit Native Host Instructions"]
        EMIT --> CACHE["Store in LUT & Execute"]
    end
```

Sources: `[src/core/r3000a.h:40-58]`, `[src/core/DynaRec_x64/recompiler.h:96-120]`, `[src/core/DynaRec_aa64/recompiler.h:97-125]`

---

## Timing, Branch Testing, and Counters

Emulation timing and hardware event scheduling are coordinated through the cycle counter (`m_regs.cycle`) in `psxRegisters` (`[src/core/r3000a.h:205]()`) and the `Counters` subsystem (`[src/core/psxcounters.h:30-112]()`). 

The CPU core periodically evaluates pending scheduled events via `branchTest()` or target cycle checks (`m_regs.lowestTarget`). When `m_regs.cycle` reaches or exceeds `m_regs.lowestTarget`, control passes to hardware subsystem handlers (such as timers, CD-ROM, SPU, and DMA controllers) (`[src/core/psxcounters.cc:37-67]()`).

**Counter and Event Scheduling Architecture**

```mermaid
graph TB
    subgraph "Core Timing [src/core/r3000a.h]"
        CYCLE["uint64_t cycle<br/>Global Cycle Counter"]
        TARGETS["uint64_t scheduleTargets[32]<br/>Subsystem Target Cycles"]
        LOWEST["uint64_t lowestTarget<br/>Next Trigger Point"]
    end

    subgraph "Hardware Subsystems [src/core/psxcounters.cc]"
        COUNTER["class Counters<br/>Rcnt m_rcnts[4]"]
        DMA["PSX DMA Channels"]
        CDR["CD-ROM Subsystem"]
    end

    CYCLE --> LOWEST
    LOWEST -->|Trigger Exceeded| COUNTER
    LOWEST -->|Trigger Exceeded| DMA
    LOWEST -->|Trigger Exceeded| CDR
```

Sources: `[src/core/r3000a.h:205-212]`, `[src/core/psxcounters.h:30-112]`, `[src/core/psxcounters.cc:37-67]`

---

## PCdrv Host File Redirection

PCSX-Redux supports host file system redirection via the PCdrv interface, implemented inside the exception handler of `R3000Acpu` (`[src/core/r3000a.cc:80-165]()`). When a MIPS binary executes specific `BREAK` exception codes (such as `PCinit`, `PCcreat`, `PCopen`, `PCclose`, `PCread`, `PCwrite`), the CPU interceptor translates these requests into host file system operations using the `PCdrvFile` class and base path configurations (`[src/core/r3000a.cc:86-165]()`).

Sources: `[src/core/r3000a.cc:80-165]`

---

## Geometry Transformation Engine (GTE) and PGXP

The Geometry Transformation Engine (COP2) is integrated directly into the CPU pipeline to perform vector and matrix math required for 3D geometry (`[src/core/r3000a.h:130-164]()`). Additionally, PCSX-Redux implements Precision Geometry Transform Pipeline (PGXP) extensions to eliminate polygon jitter and correct floating-point precision issues in emulated titles.

For complete documentation on COP2 registers, write-to-use latency tables, and PGXP configuration, see [GTE and PGXP](#2.1.4).

Sources: `[src/core/r3000a.h:130-164]`, `[src/core/psxinterpreter.cc:27-31]`

---

# Page: Interpreted CPU

# Interpreted CPU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)

</details>



The Interpreted CPU is a MIPS R3000A processor emulation implementation that executes PlayStation instructions through interpretation rather than dynamic recompilation. It provides a reference implementation that prioritizes accuracy, compatibility, and debugging visibility over maximum execution speed, executing each instruction individually through lookup tables and function dispatch.

For information about the dynamic recompilers that provide faster execution, see [x86-64 Dynamic Recompiler](#2.1.2) and [ARM64 Dynamic Recompiler](#2.1.3). For details about the overall CPU emulation architecture, see [CPU Emulation](#2.1).

Sources: [src/core/psxinterpreter.cc:84-135](), [src/core/r3000a.h:259-270]()

## Architecture Overview

The Interpreted CPU is implemented as the `InterpretedCPU` class that inherits from the base `R3000Acpu` class. This design allows the emulator to switch between different CPU implementations (interpreter vs dynamic recompilers) at runtime via the `Cpus` factory method.

```mermaid
classDiagram
    class R3000Acpu {
        +psxRegisters m_regs
        +Execute() virtual
        +Init() virtual
        +Reset() virtual
        +exception(code, bd, cop0)
        +branchTest()
    }
    
    class InterpretedCPU {
        +Execute() override
        +execBlock~debug,trace~()
        +psxADD(uint32_t code)
        +psxSUB(uint32_t code)
        +psxLW(uint32_t code)
        +psxSW(uint32_t code)
        -s_pPsxBSC cIntFunc_t*
        -s_pPsxSPC cIntFunc_t*
    }
    
    class Cpus {
        +Interpreted() static
        +DynaRec() static
    }
    
    R3000Acpu <|-- InterpretedCPU
    Cpus ..> InterpretedCPU : "creates"
```

Sources: [src/core/psxinterpreter.cc:91-143](), [src/core/r3000a.cc:40-55]()

## Instruction Dispatch Mechanism and Execution Flow

The interpreter uses static function pointer tables to dispatch instructions based on their opcode fields. This provides efficient lookup while maintaining clean code organization across instruction types.

| Table Name | Purpose | Size | Opcode Field |
|------------|---------|------|--------------|
| `s_pPsxBSC` | Basic instructions | 64 entries | `_Op_` (bits 31-26) |
| `s_pPsxSPC` | SPECIAL instructions | 64 entries | `_Funct_` (bits 5-0) |
| `s_pPsxREG` | REGIMM instructions | 32 entries | `_Rt_` (bits 20-16) |
| `s_pPsxCP0` | COP0 instructions | 32 entries | `_Rs_` (bits 25-21) |
| `s_pPsxCP2` | COP2/GTE data instructions | 64 entries | `_Funct_` (bits 5-0) |
| `s_pPsxCP2BSC` | COP2/GTE control instructions | 32 entries | `_Rs_` (bits 25-21) |

The initialization of these tables occurs in `InterpretedCPU::Init`, where member function pointers are assigned to their respective slots.

```mermaid
flowchart TD
    A["Execute()"] --> B{"Debug/Trace Flags?"}
    B --> C["execBlock<debug, trace>()"]
    C --> D["m_mem->read32(_PC_, &code)"]
    D --> E["Decode Instruction Fields"]
    E --> F{"Opcode Field _Op_"}
    F -->|"SPECIAL"| G["s_pPsxSPC[_Funct_]"]
    F -->|"REGIMM"| H["s_pPsxREG[_Rt_]"]
    F -->|"Basic Opcode"| I["s_pPsxBSC[_Op_]"]
    G --> J["(this->*handler)(code)"]
    H --> J
    I --> J
    J --> K["Update PC / branchTest()"]
    K --> D
```

Sources: [src/core/psxinterpreter.cc:146-165](), [src/core/psxinterpreter.cc:1138-1229]()

## Key Implementation Features

### Load Delay Slot Emulation
The R3000A processor has a load delay slot where the result of a load instruction becomes available one instruction later. The `InterpretedCPU` implements this using `m_delayedLoadInfo` and `m_currentDelayedLoad`. When a load occurs, the value is buffered and only written to the target GPR after the subsequent instruction finishes execution.

Sources: [src/core/psxinterpreter.cc:96-139](), [src/core/r3000a.cc:63-65]()

### Branch Delay Slots and Exception Handling
All branch and jump instructions have a delay slot where the instruction immediately following the branch executes before the branch takes effect. The `exception()` method handles hardware and software exceptions (such as `Syscall` or `Break`). An exception taken in a branch delay slot cancels the pending branch, updates CP0 registers like `EPC` and `Cause`, and redirects the program counter to the appropriate exception vector.

Sources: [src/core/psxinterpreter.cc:101-125](), [src/core/r3000a.cc:80-109]()

### branchTest() Timing Mechanism
The `branchTest()` function synchronizes emulation cycles, updates timers and counters via `m_counters->update()`, and polls for pending interrupts between instruction blocks.

Sources: [src/core/r3000a.h:205-216]()

## PGXP Integration

The interpreter supports Parallel/Precision Geometry Xform Pipeline (PGXP). PGXP integration is handled through alternate instruction tables assigned dynamically via `SetPGXPMode()`.

```mermaid
graph TD
    A["SetPGXPMode(uint32_t pgxpMode)"] --> B{"pgxpMode value"}
    B -->|"0"| C["Standard Dispatch Tables"]
    B -->|"1"| D["PGXP Memory Tables"]
    B -->|"2"| E["PGXP Full Tables"]
    C --> F["Standard Handlers (psxLW, psxADD...)"]
    D --> G["pgxpPsxLW / Standard Math"]
    E --> H["pgxpPsxLW / pgxpPsxADD"]
```

PGXP functions wrap standard MIPS behavior with high-precision coordinate tracking, enabling sub-pixel precision correction during geometry transformations.

Sources: [src/core/psxinterpreter.cc:134-135](), [src/core/psxinterpreter.cc:1660-1690]()

---

# Page: x86-64 Dynamic Recompiler

# x86-64 Dynamic Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/DynaRec_x64/emitter.h](src/core/DynaRec_x64/emitter.h)
- [src/core/DynaRec_x64/gte_x64.cc](src/core/DynaRec_x64/gte_x64.cc)
- [src/core/DynaRec_x64/instructions.cc](src/core/DynaRec_x64/instructions.cc)
- [src/core/DynaRec_x64/recompiler.cc](src/core/DynaRec_x64/recompiler.cc)
- [src/core/DynaRec_x64/recompiler.h](src/core/DynaRec_x64/recompiler.h)
- [src/core/DynaRec_x64/regAllocation.cc](src/core/DynaRec_x64/regAllocation.cc)
- [src/core/DynaRec_x64/regAllocation.h](src/core/DynaRec_x64/regAllocation.h)
- [src/core/DynaRec_x64/symbols.cc](src/core/DynaRec_x64/symbols.cc)

</details>



## Purpose and Scope

The x86-64 dynamic recompiler (`DynaRecCPU`) is a Just-In-Time (JIT) compilation subsystem that translates MIPS R3000A machine code into native x86-64 instructions at runtime [src/core/DynaRec_x64/recompiler.h:114](). By replacing instruction interpretation with direct native execution, it achieves high performance for PlayStation 1 emulation. This page covers its Look-Up Table (LUT) block cache architecture, register allocation strategies, constant propagation, load delay emulation, Geometry Transformation Engine (GTE) integration, and block linking mechanisms.

Sources: [src/core/DynaRec_x64/recompiler.h:114]()

---

## Architecture Overview

The recompiler is implemented as `DynaRecCPU`, inheriting from `PCSX::R3000Acpu` [src/core/DynaRec_x64/recompiler.h:114](). It leverages the `Xbyak` assembler library (`Emitter`) to emit machine code directly into a pre-allocated 32MB executable code cache (`s_codeCache`) [src/core/DynaRec_x64/emitter.h:34-46]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        DynaRecCPU["DynaRecCPU"]
        Emitter["Emitter"]
        CodeCache["s_codeCache"]
        RecompilerLUT["m_recompilerLUT"]
        RamBlocks["m_ramBlocks"]
        BiosBlocks["m_biosBlocks"]
        Dispatcher["m_dispatcher"]
    end

    subgraph "Natural Language Space"
        JITPipeline["JIT Compilation Pipeline"]
        MemoryMapping["64KB Page LUT Mapping"]
        NativeExecution["Native x86-64 Execution"]
    end

    JITPipeline --> DynaRecCPU
    DynaRecCPU --> Emitter
    Emitter --> CodeCache
    MemoryMapping --> RecompilerLUT
    RecompilerLUT --> RamBlocks
    RecompilerLUT --> BiosBlocks
    NativeExecution --> Dispatcher
```

Sources: [src/core/DynaRec_x64/recompiler.h:114-135](), [src/core/DynaRec_x64/emitter.h:34-46](), [src/core/DynaRec_x64/recompiler.cc:36-64]()

---

## Compilation Pipeline and LUT-Based Block Cache

When the emulator encounters an uncompiled PC address, control transfers to the assembly dispatcher (`m_dispatcher`), which resolves the block via the recompiler Look-Up Table (`m_recompilerLUT`) [src/core/DynaRec_x64/recompiler.cc:36-64,155-169]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        LUT["DynaRecCPU::getBlockPointer"]
        Compile["DynaRecCPU::compile"]
        RecLoop["DynaRecCPU::recXXX"]
        Flush["DynaRecCPU::flushRegs"]
        Link["DynaRecCPU::patchBlockLinking"]
    end

    Start["PC Execution"] --> LUT
    LUT -->|Miss| Compile
    Compile --> RecLoop
    RecLoop -->|End of Block| Flush
    Flush --> Link
    Link --> NativeCode["Emitted x86-64 Code"]
```

Sources: [src/core/DynaRec_x64/recompiler.cc:36-64,119-124,319-466,495-532]()

The address space is partitioned into 64KB pages mapped in `m_recompilerLUT`, pointing to arrays of `DynarecCallback` pointers (`m_ramBlocks` and `m_biosBlocks`) [src/core/DynaRec_x64/recompiler.cc:36-64]().

Sources: [src/core/DynaRec_x64/recompiler.cc:36-64]()

---

## Register Allocation

`DynaRecCPU` maps MIPS General Purpose Registers (GPRs) to host x86-64 registers. Non-volatile registers are prioritized to minimize push/pop overhead across block boundaries [src/core/DynaRec_x64/regAllocation.h:31-48]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ReserveReg["DynaRecCPU::reserveReg"]
        FlushRegs["DynaRecCPU::flushRegs"]
        SpillCache["DynaRecCPU::spillRegisterCache"]
        PrepCall["DynaRecCPU::prepareForCall"]
    end

    subgraph "Natural Language Space"
        NonVolatile["Non-volatile Host Regs First"]
        Volatile["Volatile Host Regs as Needed"]
        SpillSpd["Spill to Guest Context on Overflow"]
    end

    NonVolatile --> ReserveReg
    Volatile --> ReserveReg
    ReserveReg --> SpillCache
    SpillCache --> FlushRegs
    PrepCall --> SpillCache
```

Sources: [src/core/DynaRec_x64/regAllocation.cc:31-122](), [src/core/DynaRec_x64/regAllocation.h:30-77]()

---

## Optimization Features

### Constant Propagation
The recompiler tracks constant states via `RegState::Constant`. Operations with compile-time constants are folded directly during JIT translation [src/core/DynaRec_x64/recompiler.h:156](), [src/core/DynaRec_x64/instructions.cc:32-47]().

### Block Linking
`DynaRecCPU::patchBlockLinking()` patches jump instructions at block terminals to link consecutive basic blocks directly without returning to the dispatcher [src/core/DynaRec_x64/recompiler.cc:495-532]().

Sources: [src/core/DynaRec_x64/recompiler.h:156](), [src/core/DynaRec_x64/instructions.cc:32-47](), [src/core/DynaRec_x64/recompiler.cc:495-532]()

---

## Load Delay Slot Emulation

MIPS load instructions possess a 1-instruction load delay slot. `DynaRecCPU` manages this using `m_runtimeLoadDelay` for cross-block delays and internal state tracking for intra-block hazards [src/core/DynaRec_x64/recompiler.h:146-152]().

Sources: [src/core/DynaRec_x64/recompiler.h:146-152]()

---

## GTE Integration

Geometry Transformation Engine (COP2) instructions are recompiled via `DynaRecCPU::recCOP2` and `gte_x64.cc` [src/core/DynaRec_x64/gte_x64.cc:27-55](). It handles pipeline stalls using `DynaRecCPU::emitStallUntil` referencing `GTE_READY_OFFSET` [src/core/DynaRec_x64/gte_x64.cc:30-41]().

Sources: [src/core/DynaRec_x64/gte_x64.cc:27-55]()

---

## Debugging and Profiling

`DynaRecCPU::makeSymbols` exports register layouts and wrapper pointers (`read32Wrapper`, `write32Wrapper`) to map memory addresses for external debuggers [src/core/DynaRec_x64/symbols.cc:41-116]().

Sources: [src/core/DynaRec_x64/symbols.cc:41-116]()

---

# Page: ARM64 Dynamic Recompiler

# ARM64 Dynamic Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/DynaRec_aa64/emitter.h](src/core/DynaRec_aa64/emitter.h)
- [src/core/DynaRec_aa64/gte_aa64.cc](src/core/DynaRec_aa64/gte_aa64.cc)
- [src/core/DynaRec_aa64/instructions.cc](src/core/DynaRec_aa64/instructions.cc)
- [src/core/DynaRec_aa64/recompiler.cc](src/core/DynaRec_aa64/recompiler.cc)
- [src/core/DynaRec_aa64/recompiler.h](src/core/DynaRec_aa64/recompiler.h)
- [src/core/DynaRec_aa64/regAllocation.cc](src/core/DynaRec_aa64/regAllocation.cc)
- [src/core/DynaRec_aa64/regAllocation.h](src/core/DynaRec_aa64/regAllocation.h)

</details>



This document covers the ARM64 dynamic recompiler implementation in PCSX-Redux, which provides Just-In-Time (JIT) compilation of MIPS R3000A instructions to ARM64 machine code for improved emulation performance on ARM64 platforms like Apple Silicon Macs.

For information about the x86-64 dynamic recompiler, see [x86-64 Dynamic Recompiler](#2.1.2). For details about the interpreted CPU implementation, see [Interpreted CPU](#2.1.1).

## Overview

The ARM64 dynamic recompiler (`DynaRecCPU`) translates PlayStation MIPS R3000A instructions to native ARM64 code at runtime. It operates on basic blocks of instructions, performing optimizations like constant propagation and register allocation to achieve performance improvements over interpretation.

**Core Architecture**

```mermaid
graph TB
    subgraph "MIPS Guest Code"
        MIPS["MIPS R3000A Instructions"]
    end
    
    subgraph "Dynamic Recompiler Core"
        DynaRecCPU["DynaRecCPU Class"]
        BlockCompiler["Block Compiler"]
        RegAlloc["Register Allocator"] 
        Optimizer["Constant Propagation"]
    end
    
    subgraph "Code Generation"
        Emitter["Emitter (VIXL Wrapper)"]
        CodeCache["JIT Code Cache"]
        Dispatcher["Assembly Dispatcher"]
    end
    
    subgraph "ARM64 Host Code"
        ARM64["Native ARM64 Instructions"]
    end
    
    MIPS --> DynaRecCPU
    DynaRecCPU --> BlockCompiler
    BlockCompiler --> RegAlloc
    BlockCompiler --> Optimizer
    BlockCompiler --> Emitter
    Emitter --> CodeCache
    CodeCache --> Dispatcher
    Dispatcher --> ARM64
```

Sources: [src/core/DynaRec_aa64/recompiler.h:113-153](), [src/core/DynaRec_aa64/recompiler.cc:24-93]()

## Class Structure

The `DynaRecCPU` class inherits from `R3000Acpu` and manages the entire JIT lifecycle, from memory allocation to code emission.

**DynaRecCPU Components**

```mermaid
graph TB
    subgraph "DynaRecCPU Class"
        Core["DynaRecCPU"] 
        
        subgraph "Code Generation"
            Emitter["Emitter gen"]
            Dispatcher["m_dispatcher"]
            ReturnBlock["m_returnFromBlock"]
            UncompiledBlock["m_uncompiledBlock"]
            InvalidBlock["m_invalidBlock"]
        end
        
        subgraph "Memory Management"
            RecompilerLUT["m_recompilerLUT"]
            RAMBlocks["m_ramBlocks"]
            BIOSBlocks["m_biosBlocks"]
            DummyBlocks["m_dummyBlocks"]
        end
        
        subgraph "Register State"
            GPRs["m_gprs[32]"]
            HostCache["m_hostRegisterCache[16]"]
        end
    end
    
    Core --> Emitter
    Core --> RecompilerLUT
    Core --> GPRs
```

Sources: [src/core/DynaRec_aa64/recompiler.h:113-153](), [src/core/DynaRec_aa64/recompiler.cc:24-93]()

## Memory Layout and Block Management

The recompiler divides the 32-bit address space into 64KB pages and maintains lookup tables for compiled code blocks.

| Component | Purpose | Size |
|-----------|---------|------|
| `m_recompilerLUT` | Page-level lookup table | 0x10000 entries |
| `m_ramBlocks` | Compiled RAM blocks | `m_ramSize` / 4 entries |
| `m_biosBlocks` | Compiled BIOS blocks | 0x80000 / 4 entries |
| `m_dummyBlocks` | Invalid page placeholders | 0x10000 / 4 entries |

**Block Lookup Process**

```mermaid
graph LR
    PC["Program Counter"] --> PageIndex["PC >> 16"]
    PC --> BlockOffset["(PC & 0xFFFF) >> 2"]
    PageIndex --> LUT["m_recompilerLUT[page]"]
    LUT --> BasePage["Base Page Pointer"]
    BasePage --> BlockPtr["base[offset]"]
    BlockOffset --> BlockPtr
    BlockPtr --> CompiledCode["Compiled ARM64 Code"]
```

Sources: [src/core/DynaRec_aa64/recompiler.cc:35-63](), [src/core/DynaRec_aa64/recompiler.cc:110-115]()

## Register Allocation System

The ARM64 recompiler uses a register allocation system that maps MIPS guest registers to ARM64 host registers with writeback tracking and constant propagation.

**Register Allocation Strategy**

```mermaid
graph TB
    subgraph "Host Registers"
        NonVol["Non-Volatile Registers<br/>w21-w28 (8 regs)"]
        Vol["Volatile Registers<br/>w9-w15 (7 regs)"]
        Special["Special Registers<br/>x19: contextPointer<br/>x20: runningPointer"]
    end
    
    subgraph "Guest Register States"
        Const["Constant<br/>val + state"]
        Alloc["Allocated<br/>+ writeback flag"]
        Unknown["Unknown<br/>needs loading"]
    end
    
    subgraph "Allocation Process"
        Check["Check if allocated"]
        Overflow["Cache overflow?"]
        Spill["spillRegisterCache()"]
        Reserve["reserveReg()"]
    end
    
    Check --> Overflow
    Overflow --> Spill
    Spill --> Reserve
    Reserve --> NonVol
    NonVol --> Vol
```

Sources: [src/core/DynaRec_aa64/regAllocation.h:32-44](), [src/core/DynaRec_aa64/regAllocation.cc:30-139]()

## Code Generation and Emitter

The `Emitter` class wraps the VIXL ARM64 assembler library and provides helper methods for common code generation patterns, such as optimized immediate handling.

**Emitter Class Features**

| Method | Purpose | Usage |
|--------|---------|-------|
| `moveAndAdd()` | Optimized add with immediate | Address calculations [src/core/DynaRec_aa64/emitter.h:117-123]() |
| `andImm()` | Optimized bitwise AND (Uxtb/Uxth) | Masking operations [src/core/DynaRec_aa64/emitter.h:127-142]() |
| `orImm()` | Optimized bitwise OR | Flag setting [src/core/DynaRec_aa64/emitter.h:145-158]() |
| `reverseSub()` | Reverse subtraction (Neg optimization) | Negation optimization [src/core/DynaRec_aa64/emitter.h:162-169]() |
| `breakpoint()` | Emit ARM64 `Brk(0)` | Debugging [src/core/DynaRec_aa64/emitter.h:172]() |

Sources: [src/core/DynaRec_aa64/emitter.h:40-173]()

## Instruction Recompilation

Individual MIPS instructions are recompiled through dedicated handler functions that emit equivalent ARM64 code sequences.

**Instruction Handler Pattern**

```mermaid
graph LR
    Fetch["Fetch MIPS Instruction"] --> Decode["m_recSPC[code & 0x3F]"]
    Decode --> Handler["recXXX(code)"]
    Handler --> CheckConst["Check constant operands"]
    CheckConst --> Optimize["Apply optimizations"]
    Optimize --> AllocRegs["Allocate registers"]
    AllocRegs --> EmitCode["Emit ARM64 code"]
    EmitCode --> UpdateState["Update register state"]
```

**Example: ADDU Instruction Compilation**
The `recADDU` function demonstrates constant folding and register allocation:
1. **Constant Propagation**: If `Rs` and `Rt` are constant, the result is computed at compile-time using `markConst` [src/core/DynaRec_aa64/instructions.cc:43-44]().
2. **Immediate Optimization**: If only one operand is constant, `gen.moveAndAdd` is used [src/core/DynaRec_aa64/instructions.cc:45-50]().
3. **General Case**: Both registers are allocated and a native `Add` is emitted [src/core/DynaRec_aa64/instructions.cc:52-53]().

Sources: [src/core/DynaRec_aa64/instructions.cc:39-55](), [src/core/DynaRec_aa64/instructions.cc:31-34]()

## Block Compilation Process

**Compilation Workflow**

```mermaid
graph TB
    Start["recompile()"] --> Setup["Initialize block state"]
    Setup --> Loop["Compilation loop"]
    
    subgraph "Per Instruction"
        Fetch["Fetch instruction"]
        DecodeExec["Decode & execute handler"]
        CheckDelay["Check delay slot"]
        CheckStop["Check stop conditions"]
    end
    
    Loop --> Fetch
    Fetch --> DecodeExec
    DecodeExec --> CheckDelay
    CheckDelay --> CheckStop
    CheckStop --> Loop
```

**Block Termination Conditions**
Blocks stop compiling when a branch/jump is encountered (`m_stopCompiling`), when the instruction count reaches `MAX_BLOCK_SIZE` (50), or after a delay slot has been processed.

Sources: [src/core/DynaRec_aa64/recompiler.h:133-142](), [src/core/DynaRec_aa64/instructions.cc:119-154]()

## Dispatcher and Execution Flow

The assembly dispatcher manages the transition between the C++ emulator state and the JIT-compiled code cache.

**Dispatcher Components**

```mermaid
graph TB
    Entry["Dispatcher Entry"] --> SaveRegs["Save ARM64 registers"]
    SaveRegs --> LoadContext["Load context pointer"]
    LoadContext --> BlockLookup["emitBlockLookup()"]
    
    subgraph "Block Execution"
        Execute["Execute compiled block"]
        Return["Return to dispatcher"]
    end
    
    BlockLookup --> Execute
    Execute --> Return
```

The `emitDispatcher` function handles the backup of non-volatile registers and sets up `contextPointer` (`x19`) to point to the `DynaRecCPU` instance.

Sources: [src/core/DynaRec_aa64/recompiler.cc:161-165](), [src/core/DynaRec_aa64/regAllocation.h:32-33]()

## GTE Instruction Support

The Graphics Transform Engine (GTE) instructions are recompiled with specific handling for sign-extension and flag calculations.

**GTE Instruction Handling**
- `recCTC2`: Handles GTE control register writes. Special logic exists for register 31 (FLAG) to calculate the error flag based on overflow conditions [src/core/DynaRec_aa64/gte_aa64.cc:56-117]().
- `recMTC2`: Handles data register writes. For example, writing to register 28 (IRGB) triggers a decomposition into IR1, IR2, and IR3 values [src/core/DynaRec_aa64/gte_aa64.cc:119-160]().

Sources: [src/core/DynaRec_aa64/gte_aa64.cc:27-163]()

## Performance Optimizations

**Constant Propagation**
The register tracking structures check whether a register's value is known at compile time. This allows the recompiler to skip code emission for instructions like `ADDIU` or `ANDI` when operands are known [src/core/DynaRec_aa64/instructions.cc:57-77]().

**Register Allocation Preferences**
The allocator prefers non-volatile registers (`w21-w28`) first to reduce the need for spills during calls to C++ wrappers (like memory reads/writes) [src/core/DynaRec_aa64/regAllocation.h:37-44]().

**Block Linking**
The system supports direct block linking via the recompiler LUT to avoid returning to the dispatcher for sequential blocks [src/core/DynaRec_aa64/recompiler.cc:146-159]().

Sources: [src/core/DynaRec_aa64/recompiler.cc:146-159](), [src/core/DynaRec_aa64/regAllocation.cc:77-114]()

---

# Page: GTE and PGXP

# GTE and PGXP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/gte-write-to-use.h](src/core/gte-write-to-use.h)
- [src/core/gte.h](src/core/gte.h)
- [src/supportpsx/assembler/gte.lua](src/supportpsx/assembler/gte.lua)
- [src/supportpsx/assembler/loadstore.lua](src/supportpsx/assembler/loadstore.lua)
- [src/supportpsx/assembler/registers.lua](src/supportpsx/assembler/registers.lua)
- [src/supportpsx/assembler/simple.lua](src/supportpsx/assembler/simple.lua)
- [src/supportpsx/assembler/symbols.lua](src/supportpsx/assembler/symbols.lua)
- [tests/pcsxrunner/gte.cc](tests/pcsxrunner/gte.cc)
- [tools/gte-write-to-use/generate.py](tools/gte-write-to-use/generate.py)
- [vsprojects/core/core.vcxproj](vsprojects/core/core.vcxproj)
- [vsprojects/core/core.vcxproj.filters](vsprojects/core/core.vcxproj.filters)
- [vsprojects/gui/gui.vcxproj](vsprojects/gui/gui.vcxproj)
- [vsprojects/gui/gui.vcxproj.filters](vsprojects/gui/gui.vcxproj.filters)

</details>



## Purpose and Scope
This page documents the Geometry Transformation Engine (COP2) emulation core and the PGXP (Precision Geometry Pipeline) system in PCSX-Redux. It covers the class interface defined in `src/core/gte.h` [src/core/gte.h:1-107](), instruction dispatch patterns, write-to-use pipeline hazard latency tables in `src/core/gte-write-to-use.h` [src/core/gte-write-to-use.h:1-98](), and the floating-point precision geometry pipeline implemented across `src/core/pgxp_cpu.cc`, `src/core/pgxp_gte.cc`, `src/core/pgxp_mem.cc`, and `src/core/pgxp_value.cc` [vsprojects/core/core.vcxproj.filters:43-57]().

Sources: `src/core/gte.h`, `src/core/gte-write-to-use.h`, `vsprojects/core/core.vcxproj.filters`

## Geometry Transformation Engine (COP2) Architecture
The GTE core is encapsulated by the `PCSX::GTE` class defined in `src/core/gte.h` [src/core/gte.h:33-106](). It implements PlayStation coprocessor 2 (COP2) functionality, managing both data transfer operations (`MFC2`, `CFC2`, `MTC2`, `CTC2`, `LWC2`, `SWC2`) [src/core/gte.h:36-44]() and transform/lighting function instructions (`RTPS`, `NCLIP`, `OP`, `DPCS`, `INTPL`, `MVMVA`, etc.) [src/core/gte.h:47-68]().

To handle fractional precision and saturation limits, instruction implementations in `src/core/gte-instructions.cc` are parameterized using templates over shift factor (`sf`) and limit mode (`lm`) flags [src/core/gte.h:85-104](). Helper methods such as `countLeadingBits` and `countLeadingZeros16` assist with fixed-point calculations and LZCS/LZCR register updates [src/core/gte.h:70-80]().

Diagram: GTE Code Entity and Instruction Dispatch Architecture
```mermaid
graph TD
    PCSX_GTE["PCSX::GTE"] -->|Header Interface| gte_h["src/core/gte.h"]
    gte_h --> DataTransfers["MFC2 / MTC2 / CFC2 / CTC2"]
    gte_h --> TransformInst["RTPS / RTPT / NCLIP / MVMVA"]
    TransformInst --> TemplateImpl["Template Instructions sf / lm Parameters"]
    TemplateImpl --> InstructionCC["src/core/gte-instructions.cc"]
```
Sources: `src/core/gte.h`, `vsprojects/core/core.vcxproj.filters`

## Write-to-Use Latency Tables and Pipeline Hazards
PlayStation hardware features write-to-use latency where GTE registers written by CPU instructions require a specific number of intervening instructions before a subsequent GTE command can safely read the updated values [src/supportpsx/assembler/gte.lua:1-182](), `tests/pcsxrunner/gte.cc` [tests/pcsxrunner/gte.cc:88-136](). PCSX-Redux codifies these pipeline hazard requirements in `src/core/gte-write-to-use.h`, which is automatically generated by `tools/gte-write-to-use/generate.py` [src/core/gte-write-to-use.h:1-98](), [tools/gte-write-to-use/generate.py:1-6]().

The structure `PCSX::GTEWriteToUse::Need` maps function codes and registers to required delay cycles (`need`) [src/core/gte-write-to-use.h:13-17](). Special instructions like `MVMVA` utilize aggregated role tables (`c_mvmvaVector`, `c_mvmvaMatrix`, `c_mvmvaTranslation`) to enforce latency across various vector components, matrix indices, and translation offsets [src/core/gte-write-to-use.h:90-95]().

Sources: `src/core/gte-write-to-use.h`, `tools/gte-write-to-use/generate.py`, `tests/pcsxrunner/gte.cc`

## PGXP (Precision Geometry Pipeline) Implementation
To eliminate geometry jitter and perspective distortion inherent in the PlayStation's fixed-point GTE calculations, PCSX-Redux integrates the Precision Geometry Pipeline (PGXP). PGXP shadows GTE and CPU operations using high-precision floating-point values.

The implementation is partitioned across several translation units:
- `src/core/pgxp_cpu.cc`: Tracks GPR and memory-based coordinate propagation through standard CPU instructions [vsprojects/core/core.vcxproj.filters:43-44]().
- `src/core/pgxp_gte.cc`: Shadows GTE vector transformations and matrix multiplications with floating-point math [vsprojects/core/core.vcxproj.filters:49-50]().
- `src/core/pgxp_mem.cc`: Monitors memory writes to intercept transformed vertex coordinates destined for GPU packet buffers [vsprojects/core/core.vcxproj.filters:51-52]().
- `src/core/pgxp_value.cc` and `src/core/pgxp_debug.cc`: Manages underlying PGXP value associations, debugging hooks, and visualization utilities [vsprojects/core/core.vcxproj.filters:46-48](), [vsprojects/core/core.vcxproj.filters:55-56]().

Diagram: PGXP Pipeline Code Architecture
```mermaid
graph TD
    PGXP_Engine["PGXP Pipeline Subsystem"] --> CPU_Tracker["src/core/pgxp_cpu.cc"]
    PGXP_Engine --> GTE_Shadow["src/core/pgxp_gte.cc"]
    PGXP_Engine --> Mem_Intercepter["src/core/pgxp_mem.cc"]
    PGXP_Engine --> Value_Mgr["src/core/pgxp_value.cc"]
    PGXP_Engine --> Debug_Tools["src/core/pgxp_debug.cc"]
    CPU_Tracker -->|Tracks| GPR_Coords["CPU GPR & Coordinate Propagation"]
    GTE_Shadow -->|Shadows| GTE_Math["Vector & Matrix Transformations"]
    Mem_Intercepter -->|Monitors| GPU_Packets["Vertex Memory & GPU Buffers"]
```
Sources: `vsprojects/core/core.vcxproj.filters`

---

# Page: GPU Rendering

# GPU Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/OpenGL_GPU/gpu_opengl.cc](src/core/OpenGL_GPU/gpu_opengl.cc)
- [src/core/OpenGL_GPU/gpu_opengl.h](src/core/OpenGL_GPU/gpu_opengl.h)
- [src/core/display.cc](src/core/display.cc)
- [src/core/gpu.cc](src/core/gpu.cc)
- [src/core/gpu.h](src/core/gpu.h)
- [src/gpu/soft/draw.cc](src/gpu/soft/draw.cc)
- [src/gpu/soft/gpu.cc](src/gpu/soft/gpu.cc)
- [src/gpu/soft/interface.h](src/gpu/soft/interface.h)
- [src/support/opengl.h](src/support/opengl.h)

</details>



This wiki page provides an overview of the GPU rendering subsystem in PCSX-Redux, which emulates the PlayStation 1's Graphics Processing Unit (GPU). The emulation architecture features a unified base class (`PCSX::GPU`) and two rendering backends: a hardware-accelerated OpenGL renderer (`PCSX::OpenGL_GPU`) and a pure software rasterizer (`PCSX::SoftGPU::impl`). 

For deep technical details on the rendering backends, refer to the child pages:
- [OpenGL Hardware Renderer](#2.2.1)
- [Software Rasterizer](#2.2.2)

---

## Architecture Overview

The GPU subsystem is structured around a polymorphic base interface that dispatches graphics commands, manages VRAM states, handles DMA transfers, and coordinates display timings. Both backends inherit from `PCSX::GPU` [src/core/gpu.h:90](), implementing backend-specific initialization, texture synchronization, and rasterization routines.

```mermaid
graph TB
    subgraph "Core GPU Interface [src/core/gpu.h]"
        GPU_BASE["PCSX::GPU"]
        CMD_PROC["Command Pipeline<br/>(Poly, Line, Rect)"]
        VRAM_MGR["VRAM & 2MB Addressing<br/>(resolveVramY)"]
    end
    
    subgraph "Hardware Backend [src/core/OpenGL_GPU/gpu_opengl.h]"
        OGL_GPU["PCSX::OpenGL_GPU"]
        VBO_BATCH["m_vertices / m_vbo"]
        SHADER_ED["Widgets::ShaderEditor"]
    end
    
    subgraph "Software Backend [src/gpu/soft/interface.h]"
        SOFT_GPU["PCSX::SoftGPU::impl"]
        SOFT_RENDER["SoftRenderer"]
        RESOLVE["resolveVRAM()"]
    end
    
    GPU_BASE --> OGL_GPU
    GPU_BASE --> SOFT_GPU
    CMD_PROC --> GPU_BASE
    VRAM_MGR --> GPU_BASE
    
    OGL_GPU --> VBO_BATCH
    OGL_GPU --> SHADER_ED
    
    SOFT_GPU --> SOFT_RENDER
    SOFT_GPU --> RESOLVE
```
Sources: [src/core/gpu.h:90-155](), [src/core/OpenGL_GPU/gpu_opengl.h:30-49](), [src/gpu/soft/interface.h:32-70]()

---

## Command Parsing and GP0/GP1 Dispatch

PlayStation GPU commands are categorized into GP0 (drawing commands, VRAM block transfers, environment settings) and GP1 (display control, resets, DMA direction configuration). The core command processing engine uses template-metaprogrammed structures to decode packet payloads safely.

```mermaid
graph LR
    subgraph "Command Parsing [src/core/gpu.h]"
        PACKET_CONST["c_PacketInfoMask<br/>c_Coord11Mask"]
        POLY_T["GPU::Poly<shading, shape, textured, blend, modulation>"]
        LINE_T["GPU::Line<shading, lineType, blend>"]
    end
    
    subgraph "Dispatch & Logging [src/core/gpu.cc]"
        PROC_WRITE["processWrite()"]
        LOGGER["GPULogger::addNode()"]
        BACKEND_WRITE["GPU::write0()"]
    end
    
    POLY_T --> PROC_WRITE
    LINE_T --> PROC_WRITE
    PROC_WRITE --> LOGGER
    LOGGER --> BACKEND_WRITE
```
Sources: [src/core/gpu.h:49-90](), [src/core/gpu.cc:42-101]()

Command packets are encapsulated via template classes such as `Poly`, `Line`, and `Rect` [src/core/gpu.h:526-690](). The `processWrite()` method extracts parameters from the command buffer, performs 11-bit coordinate sign extension using `GPU::signExtend<int, 11>()` [src/core/gpu.cc:66-67](), logs the command structure via `GPULogger` [src/core/gpu.cc:99](), and dispatches the execution to the active backend via `write0()` [src/core/gpu.cc:100]().

Sources: [src/core/gpu.h:526-690](), [src/core/gpu.cc:42-168]()

---

## VRAM Management and 2MB Addressing

VRAM is allocated and managed to reflect the PlayStation 1 memory architecture, supporting both standard 1MB configurations and expanded 2MB fitment models. 

- **Address Resolution**: The base class provides `resolveVramY()` to translate Y coordinates based on the runtime GP1(09h) bank gate (`vram2MBGateOpen()`) and physical VRAM fitment (`vram2MBFitted()`) [src/core/gpu.h:104-115]().
- **Open-Bus Emulation**: Unpopulated upper regions in 1MB configurations return fixed open-bus values (`kVramOpenBusValue = 0xFFFF`) to accurately emulate retail hardware behavior [src/core/gpu.h:111-114](), [src/gpu/soft/gpu.cc:62-70]().
- **Unified Interface**: Both backends expose VRAM contents through `getVRAM()` and support partial updates via `partialUpdateVRAM()` [src/core/OpenGL_GPU/gpu_opengl.h:46-47](), [src/gpu/soft/interface.h:80-98]().

| Feature | OpenGL Backend (`OpenGL_GPU`) | Software Backend (`SoftGPU::impl`) |
| :--- | :--- | :--- |
| **VRAM Storage** | `m_vramTexture` (GPU Texture FBO) | `m_allocatedVRAM` / `m_vram16` (CPU Memory) |
| **Texture Sync** | Direct FBO rendering & uploads | `resolveVRAM()` unpack pass into `m_vramTextureResolved` |
| **Partial Updates** | `glTexSubImage2D` | `std::memcpy` into row pointers |

Sources: [src/core/gpu.h:104-125](), [src/core/OpenGL_GPU/gpu_opengl.h:46-47](), [src/gpu/soft/interface.h:52-115]()

---

## DMA Transfers and Display Synchronization

Data movement between main memory and VRAM occurs asynchronously via DMA channel configurations handled by `GPU::dma()` [src/core/gpu.h:101](). 

Display timing and synchronization are managed through `vblank()` hooks implemented by each backend [src/core/OpenGL_GPU/gpu_opengl.h:36](), [src/gpu/soft/interface.h:36](). The display subsystem (`PCSX::GPU::Display`) tracks horizontal and vertical display ranges, dot clock dividers, and PAL/NTSC resolution modes [src/core/display.cc:25-131](), translating emulated screen dimensions into normalized viewport coordinates for the frontend user interface.

Sources: [src/core/gpu.h:101](), [src/core/display.cc:25-131](), [src/core/OpenGL_GPU/gpu_opengl.cc]()

---

## Rendering Backends

PCSX-Redux provides two fully realized rendering pipelines:

1. **[OpenGL Hardware Renderer](#2.2.1)** (`PCSX::OpenGL_GPU`): Leverages modern OpenGL 3.3+ core profiles, vertex batching (`m_vertices` / `m_vbo`) [src/core/OpenGL_GPU/gpu_opengl.h:83-115](), GLSL fragment shaders for texture lookup and blending, MSAA framebuffer support, and live shader editing via `Widgets::ShaderEditor` [src/core/OpenGL_GPU/gpu_opengl.h:105]().
2. **[Software Rasterizer](#2.2.2)** (`PCSX::SoftGPU::impl`): Implements a CPU-driven scanline and primitive rasterizer with exact pixel-writing routines, lookup-table dithering, and a VRAM resolve pass (`resolveVRAM()`) for integration into the ImGui UI viewports [src/gpu/soft/interface.h:32-115](), [src/gpu/soft/draw.cc:67-90]().

Sources: [src/core/OpenGL_GPU/gpu_opengl.h:30-49](), [src/gpu/soft/interface.h:30-70]()

---

# Page: OpenGL Hardware Renderer

# OpenGL Hardware Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/OpenGL_GPU/gpu_opengl.cc](src/core/OpenGL_GPU/gpu_opengl.cc)
- [src/core/OpenGL_GPU/gpu_opengl.h](src/core/OpenGL_GPU/gpu_opengl.h)
- [src/core/display.cc](src/core/display.cc)
- [src/core/gpu.cc](src/core/gpu.cc)
- [src/core/gpu.h](src/core/gpu.h)
- [src/gpu/soft/draw.cc](src/gpu/soft/draw.cc)
- [src/gpu/soft/gpu.cc](src/gpu/soft/gpu.cc)
- [src/gpu/soft/interface.h](src/gpu/soft/interface.h)
- [src/support/opengl.h](src/support/opengl.h)

</details>



The purpose and scope of this page is to detail the `OpenGL_GPU` backend (`src/core/OpenGL_GPU/gpu_opengl.cc` and `src/core/OpenGL_GPU/gpu_opengl.h`), which implements a hardware-accelerated PlayStation 1 GPU renderer using modern OpenGL (OpenGL 3.3 Core Profile). This backend replaces the legacy plugin architecture with a tightly integrated OpenGL rendering pipeline supporting vertex batching, custom GLSL shaders, CLUT and texpage management, semi-transparency blending modes, multisample anti-aliasing (MSAA), and VRAM texture synchronization.

---

## 1. Backend Initialization and VRAM Framebuffer Setup

The `OpenGL_GPU` class inherits from the core `GPU` base interface (`src/core/gpu.h`). Initialization occurs within `PCSX::OpenGL_GPU::initBackend()`, which configures vertex attributes, creates OpenGL vertex/index buffers, sets up framebuffer objects (FBOs), and initializes the emulated VRAM texture storage.

If MSAA is enabled via the emulator settings (`Emulator::SettingMSAA`), a multisampled VRAM texture and multisampled FBO are allocated alongside a resolve target [src/core/OpenGL_GPU/gpu_opengl.cc:108-115](). Otherwise, a standard 2D RGBA8 texture is bound to the VRAM framebuffer [src/core/OpenGL_GPU/gpu_opengl.cc:116-120]().

```mermaid
graph TD
    A["initBackend(UI*)"] --> B["m_vertices.resize(vertexBufferSize)"]
    B --> C["m_vbo.createFixedSize()"]
    C --> D["m_vao.create() & Attribute Pointers"]
    D --> E{{"MSAA Enabled?"}}
    E -- Yes --> F["m_vramTexture.createMSAA() & m_fbo.createWithTextureMSAA()"]
    E -- No --> G["m_vramTexture.create() & m_fbo.createWithTexture()"]
    F --> H["m_sampleTexture.create() & Framebuffer Check"]
    G --> H
    H --> I["Pixel Store Alignment (GL_UNPACK_ALIGNMENT)"]
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:81-144](), [src/core/OpenGL_GPU/gpu_opengl.h:30-49]()*

---

## 2. Vertex Batching Pipeline

To minimize draw call overhead, the renderer uses a dynamic vertex batching system. Primitives are accumulated into an internal host-side buffer (`m_vertices`) before being flushed to the GPU via `renderBatch()`.

The `Vertex` struct defines the layout passed to the vertex buffer object (`m_vbo`) and vertex array object (`m_vao`):
- `positions`: Signed 11-bit X and Y coordinates (`OpenGL::ivec2`) [src/core/OpenGL_GPU/gpu_opengl.h:53]()
- `colour`: BGR888 packed color with top 8 bits trimmed (`uint32_t`) [src/core/OpenGL_GPU/gpu_opengl.h:54]()
- `texpage`: Texture page metadata, utilizing bit 15 (`c_untexturedPrimitiveTexpage`) as a flag to indicate untextured primitives [src/core/OpenGL_GPU/gpu_opengl.h:55-60]()
- `clut`: CLUT (Color Look-Up Table) palette coordinates (`uint16_t`) [src/core/OpenGL_GPU/gpu_opengl.h:56]()
- `uv`: Texture coordinates (`OpenGL::Vector<uint16_t, 2>`) [src/core/OpenGL_GPU/gpu_opengl.h:57]()

```mermaid
graph TD
    A["GP0 Command Parser"] --> B["maybeRenderBatch<count>()"]
    B --> C{{"m_vertexCount + count >= vertexBufferSize?"}}
    C -- Yes --> D["renderBatch() -> glBufferSubData & glDrawArrays"]
    C -- No --> E["Append to m_vertices"]
    D --> E
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:81-120](), [src/core/OpenGL_GPU/gpu_opengl.h:52-79](), [src/core/OpenGL_GPU/gpu_opengl.h:150-154]()`*

---

## 3. Shader Pipeline and Rendering Logic

The OpenGL pipeline relies on custom GLSL 330 Core shaders compiled and managed by `OpenGL::Program`. The vertex shader unpacks PlayStation attributes—such as BGR888 colors, 11-bit signed coordinates, CLUT offsets, and texpage bitfields—applying drawing offsets and hardware-accurate half-pixel corrections [src/core/OpenGL_GPU/gpu_opengl.cc:146-168]().

Textured primitives reference the main VRAM texture (`m_vramTexture`) inside the fragment shader, performing palette lookups (4-bit, 8-bit, or 15-bit direct) dynamically using the `clut` and `texpage` attributes.

```mermaid
graph TD
    A["Vertex Data (ivec2 inPos, uint inColor, int inClut, int inTexpage, vec2 inUV)"] --> B["OpenGL Vertex Shader"]
    B --> C["Transform to Clip Space & Pass Flat/Smooth Attributes"]
    C --> D["OpenGL Fragment Shader"]
    D --> E{{"Untextured Primitives? (Bit 15 set)"}}
    E -- Yes --> F["Output Interpolated/Flat Color"]
    E -- No --> G["Sample VRAM Texture using Texpage & Decode CLUT Palette"]
    G --> H["Apply Semi-Transparency & Blending Equations"]
    F --> H
    H --> I["Write to VRAM Framebuffer (m_vramTexture)"]
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:81-168](), [src/core/OpenGL_GPU/gpu_opengl.h:95-115]()`*

---

## 4. Semi-Transparency Blending and State Management

PlayStation 1 hardware supports four semi-transparency blending modes (alpha blending variations mixing source and destination pixels with ratios like $0.5\text{Src} + 0.5\text{Dst}$, $1.0\text{Src} + 1.0\text{Dst}$, $1.0\text{Src} - 1.0\text{Dst}$, and $1.0\text{Src} + 0.25\text{Dst}$). 

`OpenGL_GPU` tracks these modes via `m_blendFactors` and `m_lastTransparency`, updating OpenGL blend functions dynamically during batch flushes or state changes [src/core/OpenGL_GPU/gpu_opengl.cc:39-60](). Polygon fill modes, scissor boxes (`m_scissorBox`), and drawing areas (`m_drawAreaLeft`, `m_drawAreaRight`, `m_drawAreaTop`, `m_drawAreaBottom`) are mapped directly to OpenGL scissor tests and viewports [src/core/OpenGL_GPU/gpu_opengl.cc:47-50]().

*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:36-63](), [src/core/OpenGL_GPU/gpu_opengl.h:115-149]()`*

---

## 5. VRAM Texture Synchronization and 2D Management

The emulated VRAM is backed by `m_vramTexture`, maintaining a constant $1024 \times 1024$ RGBA8 structure regardless of 1MB retail or 2MB expanded fitment modes [src/core/OpenGL_GPU/gpu_opengl.h:87-92](). 

When CPU-to-VRAM transfers occur via GP0 commands or direct memory writes, `partialUpdateVRAM` or texture upload paths update regions of VRAM. Configuration changes—such as GP1(09h) bank gate toggles—mark `m_vramConfigDirty`, triggering `pushVRAMConfig()` before rendering batches to update shader uniforms (`m_vramMaskYLoc`, `m_texpage2MBLoc`) [src/core/OpenGL_GPU/gpu_opengl.h:135-140]().

```mermaid
graph TD
    A["GP1(09h) / Fitment Change"] --> B["vramConfigChanged() sets m_vramConfigDirty = true"]
    B --> C["renderBatch() invoked"]
    C --> D{{"m_vramConfigDirty?"}}
    D -- Yes --> E["pushVRAMConfig() updates Uniforms (m_vramMaskYLoc, m_texpage2MBLoc)"]
    D -- No --> F["Proceed with Draw Call"]
    E --> F
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:36-63](), [src/core/OpenGL_GPU/gpu_opengl.h:135-156]()`*

---

# Page: Software Rasterizer

# Software Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/gpudump.cc](src/core/gpudump.cc)
- [src/core/gpudump.h](src/core/gpudump.h)
- [src/gpu/soft/lines.cc](src/gpu/soft/lines.cc)
- [src/gpu/soft/pixel-writer.h](src/gpu/soft/pixel-writer.h)
- [src/gpu/soft/polys.cc](src/gpu/soft/polys.cc)
- [src/gpu/soft/raster-state.h](src/gpu/soft/raster-state.h)
- [src/gpu/soft/soft.cc](src/gpu/soft/soft.cc)
- [src/gpu/soft/soft.h](src/gpu/soft/soft.h)
- [src/gpu/soft/walker.h](src/gpu/soft/walker.h)
- [src/spu/externals.h](src/spu/externals.h)
- [vsprojects/SPU/SPU.vcxproj](vsprojects/SPU/SPU.vcxproj)
- [vsprojects/SPU/SPU.vcxproj.filters](vsprojects/SPU/SPU.vcxproj.filters)
- [vsprojects/soft/soft.vcxproj](vsprojects/soft/soft.vcxproj)
- [vsprojects/soft/soft.vcxproj.filters](vsprojects/soft/soft.vcxproj.filters)

</details>



The Software Rasterizer (`SoftGPU` backend) implemented in `src/gpu/soft` provides a complete, cycle-accurate or hardware-verified software rendering pipeline for PCSX-Redux. It handles all PlayStation 1 primitive rasterization (flat/shaded triangles and quads, textured primitives, lines, sprites, and rectangles), texture windowing, coordinate offset validation, dithering, and multi-mode semi-transparency blending directly on the host CPU.

---

## 1. Raster State and Framebuffer Geometry

The PlayStation VRAM is modeled as a fixed 1024x512 halfword (16-bit) grid. The framebuffer is addressed via halfword pointers managed inside `RasterState` (`[src/gpu/soft/raster-state.h:38-108]()`). Coordinate calculations utilize 16.16 fixed-point math (`[src/gpu/soft/raster-state.h:51-54]()`) for sub-pixel accuracy during edge walking.

Before any primitive is processed, its vertices undergo coordinate offset addition via `offsetCoord()`, which applies drawing offsets (`m_softDisplay.DrawOffset`) within an 11-bit signed field (`[src/gpu/soft/soft.h:66-73]`). Hardware culling rules—verified against physical hardware via raster test suites—unconditionally drop primitives or edges whose span exceeds `CHKMAX_X` (1024) horizontally or `CHKMAX_Y` (511) vertically (`[src/gpu/soft/soft.cc:27-46]()`).

```mermaid
graph TD
    subcode["Code Entity Space: Raster State & Setup"]
        A[""GP0 Command Stream""] --> B[""SoftRenderer::checkCoord3 / checkCoord4""]
        B --> C[""SoftRenderer::applyOffset3 / applyOffset4""]
        C --> D[""RasterState (src/gpu/soft/raster-state.h)""]
        D --> E[""PixelWriter / Sampler""]
    end
```
*Figure 1: Primitive setup and coordinate validation pipeline mapping natural language concepts to `SoftRenderer` and `RasterState` entities.*

Sources: `[src/gpu/soft/raster-state.h:38-108]()`, `[src/gpu/soft/soft.cc:27-70]`, `[src/gpu/soft/soft.h:66-101]()`.

---

## 2. Pixel Writers, Blending, and Masking

The per-pixel writing policy is encapsulated in templated pixel-writer components (`[src/gpu/soft/pixel-writer.h:31-42]()`). The rasterizer supports two compilation write modes:
- `WriteMode::Solid`: Bypasses mask checks and semi-transparency blending for fast paths.
- `WriteMode::Default`: Evaluates runtime mask checks (`m_checkMask`, `[src/gpu/soft/soft.cc:162-168]()`) and semi-transparency blending modes via `RasterState`.

Packed pair writing (`PackedPair555`) processes two 16-bit pixels simultaneously within 32-bit words, utilizing bitwise channel extraction and saturating arithmetic (`[src/gpu/soft/pixel-writer.h:58-88]()`). Semi-transparency blending (`ABR`) supports four distinct PlayStation blend functions:
1. Half-Back + Half-Front (`GPU::BlendFunction::HalfBackAndHalfFront`)
2. Full-Back + Full-Front (`GPU::BlendFunction::FullBackAndFullFront`)
3. Full-Back - Full-Front (`GPU::BlendFunction::FullBackSubFullFront`)
4. Half-Back + Quarter-Front (`GPU::BlendFunction::HalfBackAndQuarter`)

Sources: `[src/gpu/soft/pixel-writer.h:31-123]()`, `[src/gpu/soft/soft.cc:162-168]()`.

---

## 3. Rasterization Walkers and Primitives

Primitives are scanned using specialized edge and color walkers. Lines are processed via the `LineStepper` and `LineColorWalker` classes (`[src/gpu/soft/walker.h:69-160]()`), which implement Bresenham octant stepping with hardware-verified pixel-centre biases (`3*dy - dx` for shallow lines, `2*dx - dy` for steep lines).

```mermaid
graph TD
    subcode["Code Entity Space: Primitive Dispatch & Walkers"]
        F[""SoftRenderer::drawLine""] --> G[""LineStepper (src/gpu/soft/walker.h)""]
        F --> H[""LineColorWalker""]
        I[""SoftRenderer::drawPoly3F/3G/3T""] --> J[""Sampler<TexMode> (src/gpu/soft/raster-state.h)""]
        G --> K[""PixelWriter::scalar""]
        J --> L[""PixelWriter::packed""]
    end
```
*Figure 2: Rasterization dispatch flow mapping primitive entry points to `LineStepper`, `Sampler`, and `PixelWriter` implementations.*

Polygon rendering handles flat (`drawPoly3F`), gouraud-shaded (`drawPoly3G`, `drawPoly4G`), textured (`drawPoly3T`, `drawSprite`), and textured-shaded (`drawPoly3TG`, `drawPoly4TG`) variants (`[src/gpu/soft/soft.h:105-132]()`). Texture sampling is templated on `TexMode` (`None`, `Clut4`, `Clut8`, `Direct15`), executing hardware texture-window bit substitutions (`[src/gpu/soft/raster-state.h:57-135]()`).

Sources: `[src/gpu/soft/walker.h:69-160]()`, `[src/gpu/soft/lines.cc:22-155]()`, `[src/gpu/soft/raster-state.h:57-189]()`, `[src/gpu/soft/soft.h:105-132]()`.

---

## 4. Dithering Engine

The soft rasterizer implements a 4x4 signed Bayer matrix dither algorithm (`[src/gpu/soft/polys.cc:26-32]()`). Dithering can be executed dynamically via `applyDither()` or accelerated via a precomputed cache table (`s_ditherLUT`), managed through `enableCachedDithering()` and `disableCachedDithering()` (`[src/gpu/soft/polys.cc:38-112]()`). The dither offset modifies 8-bit color channels prior to 5-bit truncation when enabled by the primitive configuration or global renderer settings.

Sources: `[src/gpu/soft/polys.cc:26-181]()`, `[src/gpu/soft/soft.h:36-39]()`.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/mdec.cc](src/core/mdec.cc)
- [src/core/mdec.h](src/core/mdec.h)
- [src/core/psxcounters.cc](src/core/psxcounters.cc)
- [src/core/psxcounters.h](src/core/psxcounters.h)
- [src/core/psxdma.cc](src/core/psxdma.cc)
- [src/core/psxdma.h](src/core/psxdma.h)
- [src/core/psxhw.cc](src/core/psxhw.cc)
- [src/core/psxhw.h](src/core/psxhw.h)
- [src/core/psxmem.cc](src/core/psxmem.cc)
- [src/core/psxmem.h](src/core/psxmem.h)
- [src/support/sharedmem-unix.cc](src/support/sharedmem-unix.cc)
- [src/support/sharedmem-windows.cc](src/support/sharedmem-windows.cc)
- [src/support/sharedmem.h](src/support/sharedmem.h)
- [tests/sstate-mdec.cc](tests/sstate-mdec.cc)

</details>



The memory management system in PCSX-Redux coordinates the PlayStation address space, memory region mappings, high-performance lookup tables (LUTs), hardware register dispatching via the `HW` class, the Memory Sanitizer (msan) for uninitialized access detection, DMA controllers, and the MDEC macroblock decoder.

For details on CPU execution and instruction translation, see [CPU Emulation](#2.1). For GPU VRAM management, see [GPU Rendering](#2.2).

## Memory Architecture Overview

The PlayStation 32-bit address space is partitioned into segments (`kuseg`, `kseg0`, `kseg1`, and `kseg2`). The core coordination is handled by the `Memory` class [src/core/psxmem.h:56-164](), which allocates backing stores for Main RAM (`m_wram`), Expansion 1 (`m_exp1`), Hardware Registers (`m_hard`), and BIOS ROM (`m_bios`) [src/core/psxmem.cc:100-118](). Main RAM initialization leverages the `SharedMem` class [src/support/sharedmem.h:35-64]() to support shared memory mappings on Unix [src/support/sharedmem-unix.cc:40-84]() and Windows platforms, falling back to raw allocation if necessary [src/core/psxmem.cc:105-107]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PS1Addr["PlayStation Address Space"]
        MainRAM["Main RAM Region"]
        SharedMemAlloc["Shared Memory Backing"]
    end

    subgraph "CodeEntitySpace"
        MemClass["PCSX::Memory"]
        SharedMemClass["PCSX::SharedMem"]
        WramPtr["m_wram (uint8_t*)"]
        WramShared["m_wramShared"]
    end

    PS1Addr --> MemClass
    MainRAM --> WramPtr
    SharedMemAlloc --> SharedMemClass
    SharedMemClass --> WramShared
    WramShared --> WramPtr
```
*Figure: Bridging Natural Language Memory Concepts to `PCSX::Memory` and `PCSX::SharedMem` Entities.*

Sources: [src/core/psxmem.h:56-164](), [src/core/psxmem.cc:100-118](), [src/support/sharedmem.h:35-64](), [src/support/sharedmem-unix.cc:40-84]()

## Lookup Table System

To avoid decoding addresses on every instruction or data access, `Memory` initializes two 65536-entry lookup tables: `m_readLUT` and `m_writeLUT` [src/core/psxmem.cc:100-102](). Each entry corresponds to a 64KB page of the 32-bit address space, pointing directly to host memory pointers or hardware handling routines.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CPURead["Memory::read32(uint32_t address)"]
        ReadLUT["m_readLUT[address >> 16]"]
        WriteLUT["m_writeLUT[address >> 16]"]
        SetLuts["Memory::setLuts()"]
    end

    subgraph "Memory Regions"
        BiosRegion["m_bios"]
        WramRegion["m_wram"]
        HardRegion["m_hard"]
    end

    SetLuts --> ReadLUT
    SetLuts --> WriteLUT
    CPURead --> ReadLUT
    ReadLUT --> BiosRegion
    ReadLUT --> WramRegion
    ReadLUT --> HardRegion
```
*Figure: LUT-Based Address Resolution via `PCSX::Memory` Routing.*

| Function / Member | Role |
|-------------------|------|
| `PCSX::Memory::setLuts()` | Configures page mappings for RAM, BIOS, and mirrored regions [src/core/psxmem.cc:145]() |
| `PCSX::Memory::read32()` | Executes fast loads using `m_readLUT` [src/core/psxmem.h:69]() |
| `PCSX::Memory::write32()` | Executes fast stores using `m_writeLUT` [src/core/psxmem.h:72]() |
| `PCSX::Memory::pointerRead()` | Returns direct host pointers for validated read ranges [src/core/psxmem.h:80]() |

Sources: [src/core/psxmem.cc:100-150](), [src/core/psxmem.h:63-82]()

## Memory Sanitizer (MSAN)

PCSX-Redux implements a custom Memory Sanitizer (`msan`) tracking allocation states and initialization flags across a 1.5GB debug address window (`0x20000000` to `0x80000000`). The status of each byte is tracked via `m_msanUsableBitmap` and `m_msanInitializedBitmap` [src/core/psxmem.cc:91-92]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        StatusCheck["Memory::msanGetStatus(uint32_t addr, uint32_t byteMask)"]
        WriteValidate["Memory::msanValidateWrite(uint32_t addr, uint32_t byteMask)"]
        DmaWrite["Memory::msanDmaWrite(uint32_t addr, uint32_t size)"]
        StatusEnum["PCSX::MsanStatus"]
    end

    subgraph "Bitmap State"
        UsableBitmap["m_msanUsableBitmap"]
        InitBitmap["m_msanInitializedBitmap"]
    end

    StatusCheck --> StatusEnum
    StatusCheck --> UsableBitmap
    StatusCheck --> InitBitmap
    WriteValidate --> UsableBitmap
    WriteValidate --> InitBitmap
    DmaWrite --> InitBitmap
```
*Figure: MSAN Validation and Status Checks via `PCSX::Memory` Methods.*

The `MsanStatus` enumeration categorizes memory blocks [src/core/psxmem.h:50-54]():
- `MsanStatus::UNUSABLE`: Memory has not been allocated or has been freed.
- `MsanStatus::UNINITIALIZED`: Allocated memory that has never been written to.
- `MsanStatus::OK`: Allocated and initialized memory.

Sources: [src/core/psxmem.h:50-161](), [src/core/psxmem.cc:88-97]()

## Hardware I/O Dispatch (`PCSX::HW`)

Hardware registers occupy the range `0x1F800000` through `0x1F80FFFF`. The `HW` class coordinates hardware access dispatching [src/core/psxhw.h:30-38](). Reads and writes to peripheral controllers (such as SIO, SIO1, CD-ROM, Timers, and interrupt control registers) are intercepted and routed through `HW::read8`/`read16`/`read32` and their corresponding write methods [src/core/psxhw.cc:66-210]().

The `HW::reset` method initializes hardware subsystems, clearing internal structures, resetting the MDEC engine, CD-ROM controller, and system counters [src/core/psxhw.cc:55-64]().

Sources: [src/core/psxhw.h:30-38](), [src/core/psxhw.cc:55-133]()

## DMA Channels

PlayStation DMA controllers handle high-speed data transfers between main RAM and hardware devices across 7 standard channels. The template function `HW::dmaExec<n>` manages DMA invocation [src/core/psxhw.h:47-133](), checking MSAN ranges and channel control registers (`CHCR`).

- **Channel 4 (SPU):** Implemented in `dma4` [src/core/psxdma.cc:31-85](), handling CPU-to-SPU and SPU-to-CPU transfers alongside SPU interrupt scheduling [src/core/psxdma.cc:53]().
- **Channel 6 (Ordering Table / OTC):** Implemented in `dma6` [src/core/psxdma.cc:87-139](), generating linked lists for GPU rendering or populating MSAN chain markers [src/core/psxdma.cc:103-112]().

Sources: [src/core/psxhw.h:47-133](), [src/core/psxdma.cc:31-145]()

## MDEC Macroblock Decoder

The MDEC (Macroblock Decoder) handles decompression of compressed image data via RLE and IDCT [src/core/mdec.cc:56-178](), using quantization tables and scaling matrices (`iq_y`, `iq_uv`, `aanPrescale`) [src/core/mdec.h:86-98]().

Compressed macroblocks are fed via register writes or MDEC DMA channels (`dma0` / `dma1`) [src/core/mdec.h:38-39]() and scheduled via callbacks [src/core/mdec.h:40-41](). The IDCT core processes frequency-domain coefficients to generate 15-bit RGB or YUV planar output blocks [src/core/mdec.cc:127-139]().

Sources: [src/core/mdec.h:31-134](), [src/core/mdec.cc:56-178]()

## Memory-as-File Interface

The `MemoryAsFile` class inherits from the internal `File` abstraction [src/core/psxmem.cc:147]() and provides a file-like byte-addressable wrapper over the entire 4GB emulated address space. This facilitates direct binary inspection, script access via Lua bindings, and debugging tool observation without violating encapsulation.

Sources: [src/core/psxmem.cc:147]()

---

# Page: CD-ROM Subsystem

# CD-ROM Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cdrom/cdriso-cbin.cc](src/cdrom/cdriso-cbin.cc)
- [src/cdrom/cdriso-ccd.cc](src/cdrom/cdriso-ccd.cc)
- [src/cdrom/cdriso-cue.cc](src/cdrom/cdriso-cue.cc)
- [src/cdrom/cdriso-ecm.cc](src/cdrom/cdriso-ecm.cc)
- [src/cdrom/cdriso-mds.cc](src/cdrom/cdriso-mds.cc)
- [src/cdrom/cdriso-pbp.cc](src/cdrom/cdriso-pbp.cc)
- [src/cdrom/cdriso-sbi.cc](src/cdrom/cdriso-sbi.cc)
- [src/cdrom/cdriso-toc.cc](src/cdrom/cdriso-toc.cc)
- [src/cdrom/cdriso.cc](src/cdrom/cdriso.cc)
- [src/cdrom/cdriso.h](src/cdrom/cdriso.h)
- [src/cdrom/file.cc](src/cdrom/file.cc)
- [src/cdrom/file.h](src/cdrom/file.h)
- [src/cdrom/ppf.cc](src/cdrom/ppf.cc)
- [src/cdrom/ppf.h](src/cdrom/ppf.h)
- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/decode_xa.cc](src/core/decode_xa.cc)
- [src/core/decode_xa.h](src/core/decode_xa.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [tests/lua/mds.lua](tests/lua/mds.lua)
- [tests/lua/startup-error.lua](tests/lua/startup-error.lua)
- [tests/pcsxrunner/lua.cc](tests/pcsxrunner/lua.cc)
- [vsprojects/cdrom/cdrom.vcxproj.filters](vsprojects/cdrom/cdrom.vcxproj.filters)

</details>



The CD-ROM subsystem provides full emulation of the PlayStation 1 CD-ROM controller (traditionally backed by the CXD1199 chip family). It handles disc drive states, command execution, data buffering, multi-format disc images, subchannel data, PPF patching, CD-DA and XA audio decoding, and save state serialization.

Sources: `[src/core/cdrom.h:20-235]`, `[src/core/cdrom.cc:20-181]`

---

## 1. CDRom Interface and `CDRomImpl` Architecture

The CD-ROM emulation is structured around the abstract base class `PCSX::CDRom` defined in `[src/core/cdrom.h:42-97]()`. The concrete implementation resides in `CDRomImpl`, an anonymous namespace-scoped class in `[src/core/cdrom.cc:45-1812]()`. 

`CDRomImpl` manages the 31 implemented CD-ROM commands (ranging from `CdlSync` to `CdlReadToc`), hardware register access (`read0`–`read3`, `write0`–`write3`), data FIFOs, response queues, and timing callbacks.

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Abstract CD-ROM Controller"] --> B["Command & FIFO Processor"]
        A --> C["Sector Reader & Scheduler"]
    end

    subgraph "Code Entity Space"
        D["PCSX::CDRom<br/>[src/core/cdrom.h:42]"] --> E["CDRomImpl<br/>[src/core/cdrom.cc:45]"]
        E --> F["fifoScheduledCallback()<br/>[src/core/cdrom.cc:145]"]
        E --> G["commandsScheduledCallback()<br/>[src/core/cdrom.cc:160]"]
        E --> H["readScheduledCallback()<br/>[src/core/cdrom.cc:166]"]
    end

    A -.-> D
    B -.-> E
    C -.-> E
```

Sources: `[src/core/cdrom.h:42-97]`, `[src/core/cdrom.cc:45-181]`, `[src/core/cdrom.cc:145-180]`

---

## 2. ISO Image Handling and Format Parsers

The `CDRIso` class (`[src/cdrom/cdriso.h:33-181]()`) handles low-level sector access across a diverse set of disc image formats. It utilizes specialized parsing routines to normalize various layouts into a consistent LBA-addressable stream.

### Supported Disc Image Formats

*   **CUE/BIN**: Parsed via `parsecue()` using the external `cueparser` library (`[src/cdrom/cdriso-cue.cc:31-200]()`).
*   **CCD/IMG**: Handled via `parseccd()` (`[src/cdrom/cdriso.h:161]()`).
*   **MDS/MDF**: Handled via `parsemds()` (`[src/cdrom/cdriso.h:162]()`).
*   **PBP**: Sony's PSP EBOOT format, decoded via `handlepbp()` (`[src/cdrom/cdriso.h:163]()`).
*   **ECM**: Error Code Modeler compressed sector streams, handled via `handleecm()` and decoded via `ecmDecode()` (`[src/cdrom/cdriso.h:165-175]()`).
*   **CBIN / Compressed BIN**: Handled via `handlecbin()` (`[src/cdrom/cdriso.h:164]()`).

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Disc Image Loader"] --> B["Format Detection"]
        B --> C["CUE/BIN Parser"]
        B --> D["MDS/MDF Parser"]
        B --> E["PBP / ECM / CBIN Handlers"]
    end

    subgraph "Code Entity Space"
        F["PCSX::CDRIso<br/>[src/cdrom/cdriso.h:33]"] --> G["parsecue()<br/>[src/cdrom/cdriso-cue.cc:31]"]
        F --> H["parsemds()<br/>[src/cdrom/cdriso.h:162]"]
        F --> I["handlepbp()<br/>[src/cdrom/cdriso.h:163]"]
        F --> J["handleecm()<br/>[src/cdrom/cdriso.h:165]"]
    end

    A -.-> F
    C -.-> G
    D -.-> H
    E -.-> I
    E -.-> J
```

Sources: `[src/cdrom/cdriso.h:33-181]`, `[src/cdrom/cdriso-cue.cc:31-55]`, `[src/cdrom/cdriso.cc:148-179]`

---

## 3. ISO9660 Reading and File System Integration

The `CDRIsoFile` class (`[src/cdrom/file.h]()`, implementation in `[src/cdrom/file.cc:27-219]()`) derives from `File` and exposes ISO9660 filesystem tracks as standard seekable files inside the emulator. 

`CDRIsoFile` supports automatic sector mode detection (`IEC60908b::SectorMode::GUESS`), handling Mode 1, Mode 2 Form 1, and Mode 2 Form 2 sectors, extracting user data payloads while stripping EDC/ECC bytes on the fly.

Sources: `[src/cdrom/file.cc:27-97]`, `[src/cdrom/file.cc:143-174]`

---

## 4. PPF Patching and SBI Protection

`CDRIso` incorporates built-in support for game patches and copy-protection subchannel data files:

*   **PPF Patching**: The `PPF` class (`[src/cdrom/ppf.h]()`, managed via `getPPF()` in `[src/cdrom/cdriso.h:65]()`) applies `.ppf` binary patches dynamically during sector reads and writes (`[src/cdrom/file.cc:180-210]()`).
*   **SBI Subchannel Files**: Redump-style `.sbi` files supply subchannel Q data required to pass LibCrypt copy-protection checks. They are loaded via `LoadSBI()` and queried using `CheckSBI()` (`[src/cdrom/cdriso.h:70-169]()`).

Sources: `[src/cdrom/cdriso.h:65-170]`, `[src/cdrom/file.cc:180-210]`

---

## 5. CD Audio (CDDA) and XA Audio Decoding

### XA Audio Decoding
Mode 2 XA audio sectors contain compressed ADPCM audio blocks. The subsystem decodes these blocks via `xa_decode_data()` (`[src/core/decode_xa.cc:129-210]()`, declared in `[src/core/decode_xa.h]()`), converting them into 16-bit PCM streams.

### Audio Mixing and Attenuation
Decoded XA and CD-DA audio are processed through a 4-channel attenuator matrix (`m_atv` / `m_atvPending` arrays in `[src/core/cdrom.h:153-154]()`), allowing CD audio channels to be mixed into the SPU input path with independent volume control.

Sources: `[src/core/cdrom.h:140-162]`, `[src/core/decode_xa.cc:129-210]`

---

## 6. Interrupt Scheduling and Command Processing

The CD-ROM subsystem operates asynchronously via the core scheduling system (`PCSX::Schedule` enum in `[src/core/r3000a.h:166-178]()`). 

Commands, FIFO shifts, and sector reads are scheduled and dispatched via three primary callbacks:
*   `fifoScheduledCallback()` (`[src/core/cdrom.cc:145-158]()`): Manages response FIFO sliding and IRQ raising.
*   `commandsScheduledCallback()` (`[src/core/cdrom.cc:160-164]()`): Dispatches execution handlers for active commands.
*   `readScheduledCallback()` (`[src/core/cdrom.cc:166-181]()`): Handles seek delays, sector read pacing, and data readiness triggers.

Sources: `[src/core/cdrom.cc:145-181]`, `[src/core/r3000a.h:166-178]`

---

## 7. Save State Serialization

Save state support for the CD-ROM subsystem is implemented in `[src/core/sstate.cc:37-38]()` and utilizes the Protobuf serialization schema defined in `[src/core/sstate.h]()`. 

The serializer captures:
*   Drive status flags (`m_motorOn`, `m_readingState`, `m_status`, `m_mode`).
*   Current and seek MSF positions (`m_currentPosition`, `m_seekPosition`).
*   Command and response FIFO buffers and queue indexes.
*   XA audio decoder state (`m_xa`).
*   Attenuation and filter settings.

Sources: `[src/core/sstate.cc:37-38]`, `[src/core/sstate.h]`

---

# Page: Sound Processing Unit (SPU)

# Sound Processing Unit (SPU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/spu.h](src/core/spu.h)
- [src/spu/adpcm.cc](src/spu/adpcm.cc)
- [src/spu/adpcm.h](src/spu/adpcm.h)
- [src/spu/adsr.cc](src/spu/adsr.cc)
- [src/spu/adsr.h](src/spu/adsr.h)
- [src/spu/cfg.cc](src/spu/cfg.cc)
- [src/spu/debug.cc](src/spu/debug.cc)
- [src/spu/dma.cc](src/spu/dma.cc)
- [src/spu/freeze.cc](src/spu/freeze.cc)
- [src/spu/interface.h](src/spu/interface.h)
- [src/spu/interpolation.cc](src/spu/interpolation.cc)
- [src/spu/interpolation.h](src/spu/interpolation.h)
- [src/spu/noise.cc](src/spu/noise.cc)
- [src/spu/noise.h](src/spu/noise.h)
- [src/spu/playbackffi.lua](src/spu/playbackffi.lua)
- [src/spu/playbacklua.cc](src/spu/playbacklua.cc)
- [src/spu/registers.cc](src/spu/registers.cc)
- [src/spu/reverb.cc](src/spu/reverb.cc)
- [src/spu/reverb.h](src/spu/reverb.h)
- [src/spu/sdlaudio.cc](src/spu/sdlaudio.cc)
- [src/spu/sdlaudio.h](src/spu/sdlaudio.h)
- [src/spu/settings.h](src/spu/settings.h)
- [src/spu/spu.cc](src/spu/spu.cc)
- [src/spu/types.h](src/spu/types.h)
- [src/spu/volume.cc](src/spu/volume.cc)
- [src/spu/volume.h](src/spu/volume.h)
- [src/spu/xa.cc](src/spu/xa.cc)
- [tests/lua/audioplayback.lua](tests/lua/audioplayback.lua)
- [tests/spu-volume.cc](tests/spu-volume.cc)
- [tests/spu/speed.cc](tests/spu/speed.cc)
- [tests/sstate-adpcm.cc](tests/sstate-adpcm.cc)

</details>



The Sound Processing Unit (SPU) emulates the PlayStation 1's audio processing hardware, providing 24-channel ADPCM audio playback with advanced features including ADSR envelope processing, reverb effects, XA audio streaming, DMA transfers, and the SDL3 audio output backend. This system handles all audio generation and effects processing for the emulated console.

For information about memory management systems, see [Memory Management](#2.3). For details about CD-ROM audio integration, see [CD-ROM Subsystem](#2.4).

## Architecture Overview

The SPU implementation is built around the `PCSX::SPU::impl` class, which inherits from `SPUInterface` and provides the complete audio processing pipeline. The system operates through several key subsystems that work together to generate PlayStation-quality audio output.

### Core SPU Components

```mermaid
graph TB
    SPUImpl["PCSX::SPU::impl<br/>Main SPU Controller"]
    Channels["s_chan[24]<br/>Voice Channels"]
    ADSR["AdsrEnvelope<br/>Envelope Generation"]
    Reverb["ReverbUnit<br/>Effect Processing"]
    XA["FeedXA()<br/>Streaming Audio"]
    Memory["spuMem[256K]<br/>SPU Memory"]
    
    SPUImpl --> Channels
    SPUImpl --> ADSR
    SPUImpl --> Reverb
    SPUImpl --> XA
    SPUImpl --> Memory
    
    Channels --> ADSR
    Channels --> Reverb
    XA --> Memory
    
    AudioOut["SDLAudio<br/>Audio Output Backend"]
    
    SPUImpl --> AudioOut
```

Sources: [src/spu/interface.h:71-116](), [src/spu/spu.cc:56-74]()

### Audio Processing Pipeline

The SPU processes audio through a sophisticated pipeline that handles multiple audio sources and applies various effects before outputting to the host system's audio hardware via SDL.

```mermaid
graph LR
    Input["Audio Input Sources"]
    Decode["ADPCM Decoding"]
    Envelope["ADSR Processing"]
    Effects["Effects Processing"]
    Mix["Audio Mixing"]
    Output["Audio Output"]
    
    Voice["Voice Channels<br/>SB Buffer"]
    Noise["Noise Generator<br/>m_noise"]
    XAIn["XA Audio<br/>FeedXA"]
    
    Input --> Voice
    Input --> Noise
    Input --> XAIn
    
    Voice --> Decode
    Decode --> Envelope
    Envelope --> Effects
    
    Noise --> Effects
    XAIn --> Mix
    
    Effects --> Mix
    Mix --> Output
    
    FMOD["Frequency Modulation<br/>FModChangeFrequency"]
    REV["Reverb Processing<br/>ReverbUnit"]
    
    Effects --> FMOD
    Effects --> REV
```

Sources: [src/spu/spu.cc:88-110](), [src/spu/xa.cc:63-105](), [src/spu/reverb.cc:31-71]()

## Audio Channel Processing

The SPU supports 24 simultaneous audio channels, each capable of playing ADPCM-compressed audio samples with individual volume, pitch, and effect settings. Each channel is represented by a `SPUCHAN` structure containing all necessary state information.

### Channel State Management

```mermaid
graph TB
    Channel["SPUCHAN Structure"]
    Data["Chan::Data<br/>Channel Control"]
    ADSRX["ADSRInfoEx<br/>Extended ADSR State"]
    Pointers["Memory Pointers<br/>pStart, pCurr, pLoop"]
    
    Channel --> Data
    Channel --> ADSRX
    Channel --> Pointers
    
    On["Chan::On<br/>Channel Active"]
    Stop["Chan::Stop<br/>Stop Request"]
    New["Chan::New<br/>Start Request"]
    Mute["Chan::Mute<br/>Debug Mute"]
    
    Data --> On
    Data --> Stop
    Data --> New
    Data --> Mute
    
    Volume["Volume Settings<br/>Volume class"]
    Freq["Frequency Control<br/>ActFreq, UsedFreq"]
    SB["Sample Buffer<br/>SB"]
    
    Data --> Volume
    Data --> Freq
    Data --> SB
```

Sources: [src/spu/interface.h:100-102](), [src/spu/spu.cc:56-74](), [src/spu/freeze.cc:60-74]()

### Sample Decoding and Interpolation

The SPU decodes ADPCM samples and applies various interpolation methods (`Interpolator`) to improve audio quality. The system supports multiple interpolation modes ranging from none to simple linear, Gaussian, and cubic interpolation.

```mermaid
graph LR
    ADPCM["ADPCM Data<br/>16-byte blocks"]
    Decode["Sample Decoding<br/>adpcm.decode()"]
    Store["storeVal()"]
    Interp["Interpolator"]
    Output["Audio Sample"]
    
    ADPCM --> Decode
    Decode --> Store
    Store --> Interp
    Interp --> Output
    
    None["No Interpolation<br/>Direct read"]
    Simple["Simple Interpolation<br/>interpolateUp/Down"]
    Gauss["Gaussian Interpolation<br/>gaussWindow"]
    Cubic["Cubic Interpolation<br/>Mathematical"]
    
    Interp --> None
    Interp --> Simple
    Interp --> Gauss
    Interp --> Cubic
```

Sources: [src/spu/interpolation.cc:72-167](), [src/spu/spu.cc:56-74]()

## ADSR Envelope System

The Attack, Decay, Sustain, Release (`AdsrEnvelope`) envelope system provides dynamic volume control for each audio channel. The ADSR processor uses pre-calculated rate and denominator lookup tables generated at compile-time (`EnvelopeTables`) for efficient real-time processing.

### ADSR State Machine

```mermaid
stateDiagram-v2
    [*] --> Attack: keyOn()
    Attack --> Decay: Volume >= 0x7fff
    Decay --> Sustain: Volume <= SustainLevel
    Sustain --> Release: Key Off
    Release --> Stopped: Volume <= 0
    Stopped --> [*]
    
    note right of Attack
        Attack(): Linear/Exponential increase
        EnvelopeTables::numerator_increase
    end note
    
    note right of Decay
        Decay(): Exponential decrease
        EnvelopeTables::numerator_decrease
    end note
    
    note right of Sustain
        Sustain(): Sustain level tracking
        Rate steps
    end note
    
    note right of Release
        Release(): Exponential decrease
        to zero volume
    end note
```

Sources: [src/spu/adsr.cc:34-129](), [src/spu/adsr.cc:131-237]()

### ADSR Processing Components

```mermaid
graph TB
    AdsrEnvelope["AdsrEnvelope Class"]
    Tables["EnvelopeTables<br/>Compile-time Generated"]
    States["ADSRState Enum<br/>Attack, Decay, Sustain, Release"]
    
    AdsrEnvelope --> Tables
    AdsrEnvelope --> States
    
    Denom["denominator[128]<br/>Rate Divisors"]
    NumInc["numerator_increase[128]<br/>Volume Increments"]
    NumDec["numerator_decrease[128]<br/>Volume Decrements"]
    
    Tables --> Denom
    Tables --> NumInc
    Tables --> NumDec
    
    AttackFunc["Attack()"]
    DecayFunc["Decay()"]
    SustainFunc["Sustain()"]
    ReleaseFunc["Release()"]
    
    AdsrEnvelope --> AttackFunc
    AdsrEnvelope --> DecayFunc
    AdsrEnvelope --> SustainFunc
    AdsrEnvelope --> ReleaseFunc
```

Sources: [src/spu/adsr.cc:34-70](), [src/spu/adsr.cc:105-237]()

## Effects Processing

The SPU provides several audio effects including reverb (`ReverbUnit`), noise generation (`Noise`), and frequency modulation (`FModChangeFrequency`).

### Reverb System

The reverb engine (`ReverbUnit`) supports mixing audio sends into a dedicated work area in SPU RAM, applying circular buffer address wrapping and FIR resampling (`firDecimate`, `firInterp`).

```mermaid
graph TB
    ReverbInput["Audio Input<br/>Channel Sends"]
    ReverbMode["Reverb Master Enable<br/>spuCtrl & kReverbMasterEnable"]
    StoreReverb["ReverbUnit::store()"]
    MixBuffer["Reverb Work Area<br/>rvb.CurrAddr"]
    
    ReverbInput --> ReverbMode
    ReverbMode --> StoreReverb
    StoreReverb --> MixBuffer
    
    Offset["wrapOffset()"]
    FIRDec["firDecimate()"]
    FIRInterp["firInterp()"]
    
    MixBuffer --> Offset
    Offset --> FIRDec
    FIRDec --> FIRInterp
    
    Mix["mixLeft() / mixRight()"]
    Output["Reverb Output"]
    
    FIRInterp --> Mix
    Mix --> Output
```

Sources: [src/spu/reverb.cc:31-71](), [src/spu/reverb.cc:123-146]()

### Noise and Frequency Modulation

```mermaid
graph LR
    NoiseGen["Noise class"]
    Clock["NoiseClock"]
    Val["m_noiseVal"]
    
    NoiseGen --> Clock
    Clock --> Val
    
    FreqMod["FModChangeFrequency"]
    FModInput["fmodInput[]"]
    Target["Target Channel Pitch"]
    
    FreqMod --> FModInput
    FModInput --> Target
    
    Control["Channel Control"]
    FModFlag["Chan::FMod"]
    NoiseFlag["Chan::Noise"]
    
    Control --> FModFlag
    Control --> NoiseFlag
```

Sources: [src/spu/spu.cc:97-110](), [src/spu/noise.h:1-40]()

## XA Audio and Streaming

The SPU handles XA (eXtended Architecture) audio and CD-DA streaming via `FeedXA()` and `playCDDAchannel()`. Non-44.1kHz streams (such as 37.8 kHz or 18.9 kHz XA) are resampled using a 25-point zigzag interpolation filter before being fed to the audio output stream.

### XA Processing Pipeline

```mermaid
graph LR
    XAInput["xa_decode_t<br/>Input Structure"]
    FeedXA["FeedXA()<br/>Processing Function"]
    Resample["zigzag()<br/>25-point Interpolation"]
    Buffer["XABuffer<br/>Output Buffer"]
    
    XAInput --> FeedXA
    FeedXA --> Resample
    Resample --> Buffer
    
    Stereo["Stereo Processing<br/>l, r samples"]
    Mono["Mono Processing<br/>Duplicated channels"]
    
    FeedXA --> Stereo
    FeedXA --> Mono
    
    Capture["Capture Buffer<br/>CDCapLeft/Right"]
    Output["Audio Output<br/>feedStreamData()"]
    
    Stereo --> Capture
    Mono --> Capture
    Capture --> Output
```

Sources: [src/spu/xa.cc:55-105](), [src/spu/interface.h:87-97]()

## Audio Output Backend (SDL Audio)

PCSX-Redux uses `SDLAudio` wrapping SDL3 audio streams (`SDL_AudioStream`) to handle audio output across different platforms. The `SDLAudio` class manages device enumeration, sample rate conversion, and circular buffering (`m_voicesStream`, `m_audioStream`) to bridge the SPU mixer thread and the host audio device.

Sources: [src/spu/sdlaudio.h:52-120](), [src/spu/sdlaudio.cc:1-150]()

## SPU Freeze and Save States

The SPU state, including 512KB of SPU RAM (`spuMem`), MMR registers (`regArea`), channel configurations (`s_chan`), ADSR states, and capture buffers, is fully serialized for save state support (`save` and `load`).

*   **Saving:** `save()` catches up the mixer to the current CPU cycle and copies all channel states, RAM, and envelope checkpoints into the `SaveStates::SPU` protobuf structure.
*   **Loading:** `load()` restores SPU RAM, registers, and per-voice ADSR/ADPCM decoding parameters, resetting mixer synchronization.

Sources: [src/spu/freeze.cc:26-155]()

## Configuration and Settings

The SPU configuration is managed through `PCSX::SPU::impl::configure()`, allowing runtime adjustment of audio backends, devices, interpolation methods, and volume scaling.

| Setting | Values | Description |
|---------|--------|-------------|
| `Backend` | String | Audio backend selection (SDL audio driver) |
| `Device` | String | Specific audio device selection |
| `Volume` | 0-3 | Volume level (Low, Medium, Loud, Loudest) |
| `Interpolation` | 0-3 | None, Simple, Gaussian, Cubic |
| `NullSync` | Boolean | Precise CPU-SPU synchronization |

Sources: [src/spu/cfg.cc:25-93](), [src/spu/settings.h:1-50]()

---

# Page: Input/Output Systems

# Input/Output Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/memorycard.cc](src/core/memorycard.cc)
- [src/core/memorycard.h](src/core/memorycard.h)
- [src/core/pad.cc](src/core/pad.cc)
- [src/core/pad.h](src/core/pad.h)
- [src/core/pio-cart.cc](src/core/pio-cart.cc)
- [src/core/pio-cart.h](src/core/pio-cart.h)
- [src/core/sio.cc](src/core/sio.cc)
- [src/core/sio.h](src/core/sio.h)
- [src/core/sio1-server.cc](src/core/sio1-server.cc)
- [src/core/sio1-server.h](src/core/sio1-server.h)
- [src/core/sio1.cc](src/core/sio1.cc)
- [src/core/sio1.h](src/core/sio1.h)
- [src/gui/resources-unix.cc](src/gui/resources-unix.cc)
- [src/gui/widgets/handlers.cc](src/gui/widgets/handlers.cc)
- [src/gui/widgets/memcard_manager.cc](src/gui/widgets/memcard_manager.cc)
- [src/gui/widgets/memcard_manager.h](src/gui/widgets/memcard_manager.h)
- [src/gui/widgets/pio-cart.cc](src/gui/widgets/pio-cart.cc)
- [src/gui/widgets/sio1.cc](src/gui/widgets/sio1.cc)
- [src/gui/widgets/sio1.h](src/gui/widgets/sio1.h)
- [src/support/network.cc](src/support/network.cc)
- [src/support/network.h](src/support/network.h)
- [tests/core/pad-config.cc](tests/core/pad-config.cc)
- [tests/support/network.cc](tests/support/network.cc)
- [tools/psyq-obj-parser/psyq-obj-parser.cc](tools/psyq-obj-parser/psyq-obj-parser.cc)

</details>



## Purpose and Scope

This document covers the input/output systems in PCSX-Redux, which handle communication between the emulated PlayStation hardware and external devices. The I/O systems encompass controller input handling, memory card storage and PocketStation emulation, SIO serial communication, SIO1 network link cable emulation, and PIO expansion cartridge handling.

The I/O systems include:
- Controller and pad input handling (`Pads` interface and `PadsImpl` implementation using SDL3 gamepads, keyboards, and mice) [src/core/pad.h:33-68](), [src/core/pad.cc:41-123]().
- Memory card emulation and PocketStation support (`MemoryCard` and `SIO` classes) [src/core/memorycard.cc:20-90](), [src/core/sio.h:41-160]().
- Serial I/O communication protocol (`SIO` class for SIO0) [src/core/sio.cc:40-187]().
- Network-capable serial link interface (`SIO1` system and `SIO1Server`/`SIO1Client`) [src/core/sio1.h:59-165](), [src/core/sio1-server.cc:42-117]().
- Parallel I/O expansion cartridge interface (`PIO` cart).
- User interface widgets for device management (`MemcardManager`).

Sources: [src/core/pad.h:33-68](), [src/core/pad.cc:41-123](), [src/core/memorycard.cc:20-90](), [src/core/sio.h:41-160](), [src/core/sio1.h:59-165](), [src/core/sio1-server.cc:42-117]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "Hardware and User Interface"
        SDLGamepads["SDL3 Gamepads<br/>SDL_Gamepad"]
        Keyboard["Keyboard Input<br/>SDL Scancodes"]
        Mouse["Mouse Input<br/>ImGui/SDL Mouse"]
        Files["Memory Card Files<br/>.mcd format"]
        Network["Network Sockets<br/>libuv TCP"]
    end
    
    subgraph "I/O Abstraction Layer"
        PadsImpl["PadsImpl<br/>src/core/pad.cc"]
        MemoryCard["MemoryCard<br/>src/core/memorycard.cc"]
        SIO1["SIO1<br/>src/core/sio1.cc"]
        PIOCart["PIO Expansion Cart<br/>src/core/pio-cart.cc"]
    end
    
    subgraph "Protocol Hub Layer"
        SIO["SIO<br/>src/core/sio.cc"]
        SIORegisters["SIORegisters<br/>Hardware State"]
        SIO1Registers["SIO1Registers<br/>Network State"]
    end
    
    subgraph "PlayStation Core"
        PSXMemory["PSX Memory & HW Registers<br/>src/core/psxmem.h"]
        PSXCPU["R3000A CPU & Interrupts<br/>src/core/r3000a.h"]
    end
    
    SDLGamepads --> PadsImpl
    Keyboard --> PadsImpl
    Mouse --> PadsImpl
    Files --> MemoryCard
    Network --> SIO1
    
    PadsImpl --> SIO
    MemoryCard --> SIO
    SIO1 --> SIO1Registers
    PIOCart --> PSXMemory
    
    SIO --> SIORegisters
    SIORegisters --> PSXMemory
    SIO1Registers --> PSXMemory
    SIO --> PSXCPU
    SIO1 --> PSXCPU
```
Sources: [src/core/sio.h:41-160](), [src/core/pad.h:33-68](), [src/core/sio1.h:59-165](), [src/core/memorycard.cc:20-90]()

---

## Controller Input System (`Pads` and `PadsImpl`)

The controller input system is structured around the abstract `Pads` interface [src/core/pad.h:33-68]() and implemented via `PadsImpl` [src/core/pad.cc:41-123](). It manages polling and state translation for physical SDL3 gamepads, keyboards, and mice.

### Controller Architecture & Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        SDL_Gamepads["SDL3 Gamepad API<br/>SDL_Gamepad*"]
        SDL_Keyboard["SDL Keyboard<br/>SDL_Scancode"]
    end
    
    subgraph "PadsImpl [src/core/pad.cc]"
        scanGamepads["scanGamepads()<br/>Device Detection"]
        map["map()<br/>Button Mapping"]
        startPoll["startPoll()<br/>Port Poll Init"]
        poll["poll()<br/>State Exchange"]
    end
    
    subgraph "SIO Communication"
        SIO["SIO::writePad()<br/>src/core/sio.cc"]
    end
    
    SDL_Gamepads --> scanGamepads
    SDL_Keyboard --> PadsImpl
    scanGamepads --> map
    map --> startPoll
    startPoll --> poll
    poll --> SIO
```
Sources: [src/core/pad.cc:41-123](), [src/core/pad.h:33-68](), [src/core/sio.cc:107-179]()

### Input Binding and Configuration
`PadsImpl` uses `PCSX::Setting` definitions to map keyboard scancodes and SDL gamepad button enums to PlayStation controller buttons [src/core/pad.cc:81-123]().
- **Keyboard Mappings**: Configured via settings such as `Keyboard_PadUp`, `Keyboard_PadCross`, `Keyboard_PadSquare`, etc., using standard SDL scancodes [src/core/pad.cc:88-104]().
- **Controller Mappings**: Default to standard PlayStation-style layouts using `SDL_GAMEPAD_BUTTON_*` enumerations (e.g., `SDL_GAMEPAD_BUTTON_SOUTH` for cross, `SDL_GAMEPAD_BUTTON_EAST` for circle) [src/core/pad.cc:111-123]().
- **State Machine**: Communication with the emulated SIO port cycles through states: `PAD_STATE_IDLE`, `PAD_STATE_READ_COMMAND`, and `PAD_STATE_READ_DATA` [src/core/pad.h:60-65](), [src/core/sio.cc:109-173]().

Sources: [src/core/pad.cc:41-123](), [src/core/pad.h:33-68](), [src/core/sio.cc:107-179]()

---

## Memory Card and PocketStation Emulation (`MemoryCard`)

The `MemoryCard` class [src/core/memorycard.cc:20-90]() handles storage emulation, sector read/write transactions, and PocketStation extension commands.

### Memory Card Architecture

```mermaid
graph TB
    subgraph "Storage Backend"
        MCDFiles[".mcd / Card Data<br/>128KB Images"]
    end
    
    subgraph "MemoryCard Class [src/core/memorycard.cc]"
        transceive["transceive()<br/>Command & Data Exchange"]
        tickRead["tickReadCommand()<br/>Read 128-byte Sector"]
        tickWrite["tickWriteCommand()<br/>Write 128-byte Sector"]
        pocketStation["PocketStation Handlers<br/>PS_GetVersion / PS_ExecCustom"]
    end
    
    MCDFiles --> transceive
    transceive --> tickRead
    transceive --> tickWrite
    transceive --> pocketStation
```
Sources: [src/core/memorycard.cc:20-90](), [src/core/memorycard.cc:92-164](), [src/core/memorycard.cc:166-207]()

### Protocol and PocketStation Support
- **Transceive Routine**: `MemoryCard::transceive` processes incoming command bytes such as Access (`0x81`), Read (`0x52`), and Write (`0x57`) [src/core/memorycard.cc:29-53]().
- **PocketStation Commands**: When pocketstation mode is enabled, additional command handlers are invoked, including `PS_GetVersion` (`0x58`), `PS_PrepFileExec` (`0x59`), `PS_GetDirIndex` (`0x5A`), and `PS_ExecCustom` (`0x5D`) [src/core/memorycard.cc:55-81]().

Sources: [src/core/memorycard.cc:20-90](), [src/core/memorycard.cc:92-207]()

---

## SIO Serial Communication Hub (SIO0)

The `SIO` class [src/core/sio.h:41-160]() manages the SIO0 controller and memory card multiplexing bus.

### Registers and State

| Register | Address | Purpose |
|----------|---------|---------|
| `data` | 0x1040 | 8-bit Data transfer register [src/core/sio.h:34]() |
| `status` | 0x1044 | Status flags (`TX_DATACLEAR`, `RX_FIFONOTEMPTY`, `TX_FINISHED`, `IRQ`) [src/core/sio.h:130-144]() |
| `control` | 0x104A | Control flags and port selection (`WHICH_PORT`) [src/core/sio.h:145-160]() |
| `baud` | 0x104E | Baud rate divisor value [src/core/sio.h:38]() |

When data is written to the SIO data port, `SIO::writePad()` or the active memory card transceive method is invoked depending on the selected device type [src/core/sio.cc:107-179](), [src/core/memorycard.cc:29-90]().

Sources: [src/core/sio.h:41-160](), [src/core/sio.cc:40-187]()

---

## SIO1 Serial Link Cable Server

`SIO1` emulates the PlayStation serial link cable interface for multi-console communication over TCP [src/core/sio1.h:59-165]().

### SIO1 Modes and Protobuf Messages
- **Modes**: Supports `SIO1Mode::Raw` for unformatted byte streams and `SIO1Mode::Protobuf` for robust structured messaging [src/core/sio1.h:69-71]().
- **Payload Schema**: In Protobuf mode, messages are serialized as `SIOPayload`, wrapping `DataTransfer` (bytes) and `FlowControl` (`dxr`, `xts`) fields [src/core/sio1.h:45-53](), [src/core/sio1.cc:24-38]().
- **Server/Client Infrastructure**: `SIO1Server` and `SIO1Client` manage libuv-backed TCP sockets to connect multiple emulator instances [src/core/sio1-server.cc:42-117]().

Sources: [src/core/sio1.h:59-165](), [src/core/sio1.cc:20-153](), [src/core/sio1-server.cc:42-117]()

---

## PIO Expansion Cartridge

The Parallel I/O (PIO) subsystem emulates expansion cartridges attached to the PlayStation's parallel port (`src/core/pio-cart.cc`, `src/core/pio-cart.h`). It provides memory-mapped register hooks and high-speed data transfer utilities used by homebrew development boards and debug utilities.

Sources: [src/core/pio-cart.h]()

---

## User Interface: Memory Card Manager

The `MemcardManager` widget provides an ImGui-based user interface for inspecting and editing memory card save states (`src/gui/widgets/memcard_manager.cc`, `src/gui/widgets/memcard_manager.h`).

### Key Features
- **Import/Export**: Load and save `.mcd` memory card images directly from the menu bar [src/gui/widgets/memcard_manager.cc:67-118]().
- **Undo Buffer**: Tracks modifications to card blocks, allowing users to revert actions [src/gui/widgets/memcard_manager.cc:120-158]().
- **Icon Rendering**: Decodes 16x16 and 32x32 save block icons and uploads them as OpenGL textures for previewing [src/gui/widgets/memcard_manager.cc:31-51]().

Sources: [src/gui/widgets/memcard_manager.cc:31-161](), [src/gui/widgets/memcard_manager.h:39-87]()

---

# Page: Save States and Rewind

# Save States and Rewind

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [src/gui/widgets/named_savestates.cc](src/gui/widgets/named_savestates.cc)
- [src/gui/widgets/named_savestates.h](src/gui/widgets/named_savestates.h)
- [src/support/protobuf.h](src/support/protobuf.h)
- [tests/lua/rewind.lua](tests/lua/rewind.lua)
- [tests/pcsxrunner/sstate-v4.cc](tests/pcsxrunner/sstate-v4.cc)
- [tests/support/protobuf-fieldptr.cc](tests/support/protobuf-fieldptr.cc)

</details>



## Purpose and Scope
This document details the save state architecture, serialization pipelines, user interface management for named save states, and the time-travel rewind ring buffer within PCSX-Redux. It covers the custom C++ header-only Protobuf implementation (`src/support/protobuf.h`), the save state schema (`src/core/sstate.h`, `src/core/sstate.cc`), per-subsystem freeze/load hooks, named save state GUI widgets (`src/gui/widgets/named_savestates.cc`), and the runtime rewind buffer managed by `PCSX::Emulator`.

---

## 1. Protobuf-Based Save State Schema

PCSX-Redux avoids external heavy libraries like Google's Protobuf compiler by providing a custom, lightweight, header-only Protobuf serialization framework in `src/support/protobuf.h`. This framework leverages C++17 `constexpr` features and compile-time string hashing (`typestring.hh`) to define binary-compatible messages and fields directly in code.

The save state schema is structured hierarchically in `src/core/sstate.h`. A root `SaveState` message aggregates sub-messages representing metadata, thumbnails, system memory banks, CPU registers, and hardware subsystems (`GPU`, `SPU`, `SIO`, `CDRom`).

### Schema Architecture

```mermaid
graph TD
    subgraph "Protobuf Schema Space"
        SS[SaveState] --> SSI[SaveStateInfo]
        SS --> Thumb[Thumbnail]
        SS --> Mem[Memory]
        SS --> Regs[Registers]
        SS --> GPU[GPU]
        SS --> SPU[SPU]
        SS --> SIO[SIO]
        
        Mem --> RAM[RAM Field 0x00800000]
        Mem --> ROM[ROM Field 0x00080000]
        Mem --> EXP1[EXP1 Field 0x00800000]
        Mem --> HW[HardwareMemory Field 0x00010000]
        Mem --> SRAM[SRAM Field 0x00200000]
        
        Regs --> GPR[GPR RepeatedFieldRef]
        Regs --> CP0[CP0 RepeatedFieldRef]
        Regs --> CP2D[CP2D RepeatedFieldRef]
        Regs --> PC[PC FieldRef]
    end
    
    subgraph "Code Entity Space"
        SS_CC[src/core/sstate.h] --> SchemaDef[PCSX::SaveStates::SaveState]
        PB_H[src/support/protobuf.h] --> ProtobufCore[Protobuf::Message / Protobuf::Field]
    end

    Sources: src/core/sstate.h:30-103, src/support/protobuf.h:1-197
```

Fields utilize specific wrapper templates such as `Protobuf::Field`, `Protobuf::FieldRef`, `Protobuf::FieldPtr`, and `Protobuf::RepeatedFieldRef`. Large blocks like system RAM (`src/core/sstate.h`) are embedded via `FixedBytes` pointers pointing directly to internal emulator buffers, preventing expensive memory copies during state capture.

Sources: `src/core/sstate.h:30-103`, `src/support/protobuf.h:1-197`

---

## 2. Per-Subsystem Freeze and Load Serialization

Capturing a save state is orchestrated by `PCSX::SaveStates::constructSaveState()` inside `src/core/sstate.cc`. This function gathers active pointers from the emulator singleton (`g_emulator`) and constructs a complete `SaveState` instance.

### Data Flow for Serialization and Deserialization

```mermaid
sequenceDiagram
    participant User as GUI / Lua / Runner
    participant SState as src/core/sstate.cc
    participant Emu as PCSX::Emulator
    participant Mem as Memory / Subsystems
    
    User->>SState: createSaveState() / constructSaveState()
    SState->>Emu: Query m_mem, m_cpu, m_cdrom, m_sio, m_gpu
    Emu-->>SState: Return active subsystem states & buffers
    SState->>SState: Pack into Protobuf Message tree
    SState-->>User: Return OutSlice / Serialized Blob
    
    User->>SState: loadSaveState(Slice)
    SState->>Protobuf: Deserialize InSlice
    Protobuf-->>SState: Populate structures
    SState->>Emu: Restore RAM, ROM, GPR, CP0, GPU VRAM, SPU state
    SState->>Emu: Invalidate JIT cache / Reset HW dispatch
```

Each subsystem contributes its register sets, FIFO queues, internal counters, and auxiliary states. For example, the R3000A CPU snapshot extracts general-purpose registers (`gpr`), coprocessor registers (`cp0`, `cp2d`, `cp2c`), program counters, cycle counts, instruction cache buffers, and delayed load slot states (`src/core/sstate.cc:51-105`).

When loading a save state, the inverse process parses the incoming Protobuf byte stream (`InSlice`), writes directly into memory allocations, restores register contexts, and triggers necessary cache invalidations (`tests/pcsxrunner/sstate-v4.cc:115-147`). Backward compatibility is maintained for older save state versions (e.g., v4 state structures with 1MB VRAM being loaded into 2MB VRAM environments).

Sources: `src/core/sstate.cc:36-129`, `tests/pcsxrunner/sstate-v4.cc:115-147`

---

## 3. Named Save States and File Management

Named save states provide user-facing flexibility via an ImGui widget implemented in `src/gui/widgets/named_savestates.cc` and `src/gui/widgets/named_savestates.h`.

### Named Save States Management

```mermaid
graph TD
    UI[GUI::draw / NamedSaveStates::draw] --> List[ImGui Child: SaveStatesList]
    List --> GetFiles[NamedSaveStates::getNamedSaveStates]
    GetFiles --> Disk[(Filesystem Storage)]
    
    UI --> Input[ImGui::InputTextWithHint]
    Input --> Filter[TextFilters::filterNonPathCharacters]
    
    UI --> Actions{Action Decision}
    Actions -->|Not Exists| CreateBtn[Create Save State]
    Actions -->|Exists| OverwriteBtn[Overwrite / Load / Delete]
    
    CreateBtn --> SaveCall[NamedSaveStates::saveSaveState]
    OverwriteBtn --> LoadCall[NamedSaveStates::loadSaveState]

    Sources: src/gui/widgets/named_savestates.cc:29-139, src/gui/widgets/named_savestates.h:33-59
```

The `NamedSaveStates` class maintains state for the active filename input string (`m_namedSaveNameString`) bounded by `NAMED_SAVE_STATE_LENGTH_MAX` (`src/gui/widgets/named_savestates.h:39`). 

* **Input Filtering**: ImGui callbacks (`TextFilters::filterNonPathCharacters`) intercept keystrokes and pasted clipboard strings to eliminate path traversal or invalid filesystem characters (`src/gui/widgets/named_savestates.cc:89-93`).
* **Interactions**: Double-clicking an existing named save state on the UI list instantly triggers loading (`src/gui/widgets/named_savestates.cc:57-59`), while selection allows creating, overwriting, or deleting save state files on disk (`src/gui/widgets/named_savestates.cc:113-136`).

Sources: `src/gui/widgets/named_savestates.cc:29-139`, `src/gui/widgets/named_savestates.h:33-59`

---

## 4. Rewind Ring Buffer and Time Travel

PCSX-Redux incorporates an in-memory rewind ring buffer managed by `PCSX::Emulator` and exposed to scripting engines via Lua FFI bindings (`tests/lua/rewind.lua`).

### Rewind Buffer Ring Mechanics

```mermaid
graph LR
    subgraph "Rewind Ring Buffer (Capacity: 60 Slots)"
        Slot1[Slot 0: Snapshot N-59] --> Slot2[Slot 1: Snapshot N-58]
        Slot2 --> Slot3[...]
        Slot3 --> Slot60[Slot 59: Snapshot N]
        Slot60 -->|Circular Wrap| Slot1
    end
    
    ActionAdd[PCSX::createRewindState] -->|Push Head| Slot60
    ActionRewind[PCSX::rewindState] -->|Pop/Restore Tail| Slot1

    Sources: tests/lua/rewind.lua:27-70
```

* **Ring Buffer Boundedness**: The rewind system records snapshots at regular execution intervals or via explicit triggers. The ring buffer is bounded (typically holding up to 60 states), recycling older slots automatically once capacity is reached (`tests/lua/rewind.lua:57-70`).
* **RAM and Register Restoration**: Calling `PCSX::rewindState()` restores guest RAM, hardware registers, and CPU execution contexts back to the snapshot point without requiring disk I/O (`tests/lua/rewind.lua:32-55`).
* **Stack Integrity**: Lua-driven test suites (`tests/lua/rewind.lua`) verify that repeated round-trips on recycled slots stay flat in memory usage and properly handle nested callback scenarios during `SaveStateLoaded` events (`tests/lua/rewind.lua:116-163`).

Sources: `tests/lua/rewind.lua:27-175`

---

# Page: User Interface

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

# Page: Main GUI Components

# Main GUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/pcsx-redux.ico](resources/pcsx-redux.ico)
- [resources/pcsx-redux.rc](resources/pcsx-redux.rc)
- [resources/resource.h](resources/resource.h)
- [src/core/psxemulator.cc](src/core/psxemulator.cc)
- [src/core/psxemulator.h](src/core/psxemulator.h)
- [src/core/ramlogger.cc](src/core/ramlogger.cc)
- [src/core/ramlogger.h](src/core/ramlogger.h)
- [src/core/system.h](src/core/system.h)
- [src/forced-includes/imgui.h](src/forced-includes/imgui.h)
- [src/gui/gui.cc](src/gui/gui.cc)
- [src/gui/gui.h](src/gui/gui.h)
- [src/gui/shaders/crt-lottes-offscreen.lua](src/gui/shaders/crt-lottes-offscreen.lua)
- [src/gui/shaders/crt-lottes-output.lua](src/gui/shaders/crt-lottes-output.lua)
- [src/gui/shaders/crt-lottes.cc](src/gui/shaders/crt-lottes.cc)
- [src/gui/widgets/filedialog.cc](src/gui/widgets/filedialog.cc)
- [src/gui/widgets/filedialog.h](src/gui/widgets/filedialog.h)
- [src/gui/widgets/ram-viewer.cc](src/gui/widgets/ram-viewer.cc)
- [src/gui/widgets/ram-viewer.h](src/gui/widgets/ram-viewer.h)
- [src/gui/widgets/zoomable-image.cc](src/gui/widgets/zoomable-image.cc)
- [src/main/main.cc](src/main/main.cc)
- [third_party/ImFileDialog/.gitignore](third_party/ImFileDialog/.gitignore)
- [third_party/ImFileDialog/CMakeLists.txt](third_party/ImFileDialog/CMakeLists.txt)
- [third_party/ImFileDialog/ImFileDialog.cpp](third_party/ImFileDialog/ImFileDialog.cpp)
- [third_party/ImFileDialog/ImFileDialog.h](third_party/ImFileDialog/ImFileDialog.h)
- [third_party/ImFileDialog/LICENSE](third_party/ImFileDialog/LICENSE)
- [third_party/ImFileDialog/README.md](third_party/ImFileDialog/README.md)
- [third_party/ImFileDialog/example.cpp](third_party/ImFileDialog/example.cpp)
- [vsprojects/freetype/freetype.vcxproj](vsprojects/freetype/freetype.vcxproj)
- [vsprojects/freetype/freetype.vcxproj.filters](vsprojects/freetype/freetype.vcxproj.filters)
- [vsprojects/mainthunk/mainthunk.vcxproj.filters](vsprojects/mainthunk/mainthunk.vcxproj.filters)

</details>



This page details the primary graphical user interface implementation of PCSX-Redux, housed in the `PCSX::GUI` class. It covers GUI initialization, SDL3 window and event management, OpenGL context setup, ImGui and ImPlot integration, settings persistence via `pcsx.json`, theme and font management, the file dialog system (`ImFileDialog`), user notifications, and the splash screen.

## Purpose and Scope

The user interface layer provides an immediate-mode environment built on top of ImGui, ImPlot, and SDL3. It coordinates emulation control, debug widgets, visualization windows (such as VRAM viewers and memory observers), and interactive scripts without coupling the core emulation logic (`g_emulator`) directly to window toolkit specifics.

Sources: [src/gui/gui.h:101-185](), [src/gui/gui.cc:166-182]()

## Architecture Overview

The GUI subsystem bridges natural language user actions and system events to underlying code entities like `PCSX::GUI`, SDL3 window hooks, and the event bus (`EventBus`).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction["UserWindowInteraction"]
        FileSelect["SelectDiskOrBios"]
        ThemeChange["ChangeUIRenderingTheme"]
    end

    subgraph "CodeEntitySpace"
        GUICtrl["PCSX::GUI (src/gui/gui.h)"]
        SDLMgmt["SDL3 Window & Events (SDL_Window)"]
        ImGuiLayer["ImGui & ImPlot Integration"]
        FileDialog["PCSX::Widgets::FileDialog (src/gui/widgets/filedialog.h)"]
        SettingsSys["PCSX::Setting (support/settings.h)"]
    end

    UserAction --> SDLMgmt
    SDLMgmt --> GUICtrl
    GUICtrl --> ImGuiLayer
    FileSelect --> FileDialog
    ThemeChange --> SettingsSys
    SettingsSys --> GUICtrl
```

Sources: [src/gui/gui.h:101-185](), [src/gui/widgets/filedialog.h:33-87]()

## Main GUI Initialization and SDL3 Window Management

The GUI is managed by the `PCSX::GUI` class which inherits from `PCSX::UI`. Window management and event handling are handled through SDL3 rather than GLFW, pairing with an OpenGL 3+ context initialized via `gl3w`.

```mermaid
graph TD
    subgraph "InitializationFlow"
        MainEntry["pcsxMain (src/main/main.cc)"] --> InitSDL["SDL_Init(SDL_INIT_VIDEO)"]
        InitSDL --> CreateWindow["SDL_CreateWindow(...)"]
        CreateWindow --> CreateGLContext["SDL_GL_CreateContext(...)"]
        CreateGLContext --> InitGl3w["gl3wInit()"]
        InitGl3w --> InitImGui["ImGui_ImplSDL3_InitForOpenGL(...)"]
        InitImGui --> InitOpenGL3["ImGui_ImplOpenGL3_Init(...)"]
    end
```

Sources: [src/gui/gui.cc:1-191](), [src/gui/gui.h:85-108]()

## Settings Persistence (`pcsx.json`)

The GUI utilizes a type-safe settings infrastructure (`support/settings.h`) to persist window dimensions, widget visibility toggles, font scaling, and theme preferences to `pcsx.json`. 

- **Window Geometry**: Managed via settings such as `WindowPosX`, `WindowPosY`, `WindowSizeX`, `WindowSizeY`, and `WindowMaximized`.
- **Widget Flags**: Explicit types like `ShowAssembly`, `ShowTypedDebugger`, `ShowMemcardManager`, and `ShowIsoBrowser` bind directly to ImGui window rendering states.
- **Rendering & Input**: Parameters like `Fullscreen`, `FullWindowRender`, `IdleSwapInterval`, and `EnableRawMouseMotion` alter display and input polling behaviors.

Sources: [src/gui/gui.h:102-149](), [support/settings.h]()

## ImGui and ImPlot Integration

The user interface relies extensively on ImGui and ImPlot for rendering inspection tools, register views, and graphing performance metrics.
- **ImGui Context**: Initialized with custom user-error handlers (`pcsxStaticImguiUserError`) that integrate with exception throwing or UI notification popups.
- **ImPlot**: Used for real-time telemetry, audio wave-form analysis, and cycle-accurate performance profiling widgets.
- **Custom Font Handling**: The GUI constructs and maintains multi-size font atlases (`m_mainFonts`, `m_monoFonts`) supporting localized text rendering via GNU gettext integration.

Sources: [src/gui/gui.cc:166-191](), [src/gui/gui.h:145-147]()

## Theme and Font Management

Visual customization is handled through the `GUITheme` setting alongside runtime font scaling.
- **Themes**: Users can select between default ImGui styling variants and custom high-contrast or flat dark themes tailored for debugging sessions.
- **Typography**: Supports variable font sizes (`MainFontSize`, `MonoFontSize`) dynamically rebuilding font textures upon preference updates. `useMonoFont()` switches text contexts to monospace vectors for disassembly and memory views.

Sources: [src/gui/gui.h:145-147](), [src/gui/gui.cc:1648-1663]()

## File Dialog and Notifications

File system interactions rely on `PCSX::Widgets::FileDialog` which extends `ImFileDialog` (`ifd::FileDialog`).
- **File Dialog Modes**: Supports `FileDialogMode::Open`, `FileDialogMode::MultiSelect`, and `FileDialogMode::Save`. It remembers persistent "Favorites" lists and maps icons using OpenGL textures created via `CreateTexture`.
- **Notifications**: System messages routed through `SystemImpl::message` trigger ImGui toast notifications or log outputs on the UI event bus.

Sources: [src/gui/widgets/filedialog.h:33-87](), [src/gui/widgets/filedialog.cc:24-58](), [src/main/main.cc:72-79]()

## Splash Screen

During early startup, a splash screen is managed prior to main window loop execution. The splash graphic is loaded into an OpenGL texture (`m_splashTexture`) to provide immediate visual feedback while the core emulator subsystem (`PCSX::Emulator`) and OpenBIOS images are initialized.

Sources: [src/gui/gui.cc:209-241](), [src/core/psxemulator.cc:83-112]()

---

# Page: VRAM Viewer and Shader Editor

# VRAM Viewer and Shader Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/pcsx-redux.ico](resources/pcsx-redux.ico)
- [resources/pcsx-redux.rc](resources/pcsx-redux.rc)
- [resources/resource.h](resources/resource.h)
- [src/core/ramlogger.cc](src/core/ramlogger.cc)
- [src/core/ramlogger.h](src/core/ramlogger.h)
- [src/forced-includes/imgui.h](src/forced-includes/imgui.h)
- [src/gui/shaders/crt-lottes-offscreen.lua](src/gui/shaders/crt-lottes-offscreen.lua)
- [src/gui/shaders/crt-lottes-output.lua](src/gui/shaders/crt-lottes-output.lua)
- [src/gui/shaders/crt-lottes.cc](src/gui/shaders/crt-lottes.cc)
- [src/gui/widgets/luaeditor.cc](src/gui/widgets/luaeditor.cc)
- [src/gui/widgets/luaeditor.h](src/gui/widgets/luaeditor.h)
- [src/gui/widgets/ram-viewer.cc](src/gui/widgets/ram-viewer.cc)
- [src/gui/widgets/ram-viewer.h](src/gui/widgets/ram-viewer.h)
- [src/gui/widgets/shader-editor.cc](src/gui/widgets/shader-editor.cc)
- [src/gui/widgets/shader-editor.h](src/gui/widgets/shader-editor.h)
- [src/gui/widgets/vram-viewer.cc](src/gui/widgets/vram-viewer.cc)
- [src/gui/widgets/vram-viewer.h](src/gui/widgets/vram-viewer.h)
- [src/gui/widgets/zep-lua.cc](src/gui/widgets/zep-lua.cc)
- [src/gui/widgets/zep-lua.h](src/gui/widgets/zep-lua.h)
- [src/gui/widgets/zep.cc](src/gui/widgets/zep.cc)
- [src/gui/widgets/zep.h](src/gui/widgets/zep.h)
- [src/gui/widgets/zoomable-image.cc](src/gui/widgets/zoomable-image.cc)
- [src/lua/luawrapper.cc](src/lua/luawrapper.cc)
- [src/lua/luawrapper.h](src/lua/luawrapper.h)
- [third_party/config_app.h](third_party/config_app.h)
- [vsprojects/mainthunk/mainthunk.vcxproj.filters](vsprojects/mainthunk/mainthunk.vcxproj.filters)
- [vsprojects/zep/zep.vcxproj](vsprojects/zep/zep.vcxproj)
- [vsprojects/zep/zep.vcxproj.filters](vsprojects/zep/zep.vcxproj.filters)

</details>



## Purpose and Scope

The VRAM Viewer and Shader Editor system provides advanced visualization, graphics inspection, and live code modification tools for the PlayStation 1 Video RAM (VRAM) and rendering pipelines. This system allows developers and power users to inspect graphics data across multiple pixel formats, apply custom post-processing or retro CRT emulation shaders (such as the CRT-Lottes shaders), live-edit GLSL shaders using an embedded Zep text editor instance, and script emulator behaviors with an integrated Lua editor.

## System Overview & Component Architecture

The subsystem integrates ImGui-based widgets with OpenGL shader management and Lua scripting wrappers. The `VRAMViewer` class inherits from `ZoomableImage` [src/gui/widgets/vram-viewer.h:37]() and encapsulates a `ShaderEditor` instance [src/gui/widgets/vram-viewer.h:131]() to process and render VRAM textures. Text editing capabilities across the shader and Lua widgets are powered by `ZepEditor` [src/gui/widgets/zep.cc:33-54](), providing syntax highlighting and editing controls.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        VRAMView["VRAM Visualization"]
        ShaderEdit["Live Shader Editing"]
        LuaScript["Emulator Scripting"]
        CRTShader["CRT Display Effects"]
    end
    
    subgraph "CodeEntitySpace"
        VRAMViewerClass["PCSX::Widgets::VRAMViewer\nsrc/gui/widgets/vram-viewer.h"]
        ShaderEditorClass["PCSX::Widgets::ShaderEditor\nsrc/gui/widgets/shader-editor.h"]
        LuaEditorClass["PCSX::Widgets::LuaEditor\nsrc/gui/widgets/luaeditor.cc"]
        CrtLottesStruct["PCSX::Shaders::CrtLottes\nsrc/gui/shaders/crt-lottes.cc"]
        ZepEditorClass["PCSX::Widgets::ZepEditor\nsrc/gui/widgets/zep.cc"]
    end
    
    VRAMView --> VRAMViewerClass
    ShaderEdit --> ShaderEditorClass
    LuaScript --> LuaEditorClass
    CRTShader --> CrtLottesStruct
    
    VRAMViewerClass --> ShaderEditorClass
    ShaderEditorClass --> ZepEditorClass
    LuaEditorClass --> ZepEditorClass
```

Sources: [src/gui/widgets/vram-viewer.h:37](), [src/gui/widgets/vram-viewer.h:131](), [src/gui/widgets/shader-editor.h:39](), [src/gui/widgets/zep.cc:33-54](), [src/gui/shaders/crt-lottes.cc:20]()

## VRAM Viewer Component

The `VRAMViewer` class provides interactive visualization of the PlayStation's 1024x512 16-bit VRAM space [src/gui/widgets/vram-viewer.cc:104-106](). It supports zooming, panning, magnification lenses, grid overlays, and memory access heatmaps.

### Viewing Modes and Pixel Formats

The viewer interprets raw VRAM texture data via custom GLSL pixel shaders (`s_defaultPixelShader`) under four distinct bit depths [src/gui/widgets/vram-viewer.h:113-118]() :

| Mode Enum | Bit Depth | Description | Implementation Details |
|-----------|-----------|-------------|------------------------|
| `VRAM_4BITS` | 4-bit | 4-bit indexed color | Extracts 4-bit nibbles from 16-bit words and indexes into a Color Lookup Table (CLUT) [src/gui/widgets/vram-viewer.cc:164-175]() |
| `VRAM_8BITS` | 8-bit | 8-bit indexed color | Extracts 8-bit values and references CLUT entries [src/gui/widgets/vram-viewer.cc:156-163]() |
| `VRAM_16BITS` | 16-bit | Direct 15-bit RGB | Native PS1 5551 format mapping [src/gui/widgets/vram-viewer.cc:153-155]() |
| `VRAM_24BITS` | 24-bit | 24-bit RGB color | Reconstructs 24-bit color packing across adjacent 16-bit words with shift offsets (`u_24shift`) [src/gui/widgets/vram-viewer.cc:120-151]() |

Sources: [src/gui/widgets/vram-viewer.cc:120-176](), [src/gui/widgets/vram-viewer.h:113-118]()

### VRAM Rendering and Data Flow

```mermaid
graph LR
    subgraph "DataFlow"
        VRAMTexture["GPU VRAM Texture\n(u_vramTexture)"] --> PixelShader["VRAM Pixel Shader\n(s_defaultPixelShader)"]
        CLUTData["CLUT Coordinates\n(u_clut)"] --> PixelShader
        PixelShader --> OutputColor["OutColor\n(Framebuffer/ImGui)"]
    end
    
    subgraph "Widgets"
        VRAMViewerWidget["PCSX::Widgets::VRAMViewer\nsrc/gui/widgets/vram-viewer.cc"] --> VRAMTexture
        ShaderEditorInstance["PCSX::Widgets::ShaderEditor\nsrc/gui/widgets/shader-editor.cc"] --> PixelShader
    end
```

Sources: [src/gui/widgets/vram-viewer.cc:84](), [src/gui/widgets/shader-editor.cc:82-99]()

## Shader Editor Component

The `ShaderEditor` class (`src/gui/widgets/shader-editor.cc`) enables live editing, compilation, and testing of custom vertex and pixel shaders alongside a sandboxed Lua control script [src/gui/widgets/shader-editor.h:39-46]().

### Shader Editor Architecture and Lua Binding

```mermaid
graph TB
    subgraph "ShaderEditorComponents"
        VS["Vertex Shader Editor\nm_vertexShaderEditor"]
        PS["Pixel Shader Editor\nm_pixelShaderEditor"]
        LS["Lua Invoker Editor\nm_luaEditor"]
    end
    
    subgraph "Execution Pipeline"
        Compile["OpenGL Compilation\nShaderEditor::compile()"]
        LuaEnv["Sandbox Environment\nShaderEditor::getRegistry()"]
        Render["Frame Rendering\nShaderEditor::render()"]
    end
    
    VS --> Compile
    PS --> Compile
    Compile --> Render
    LS --> LuaEnv
    LuaEnv --> Render
```

Sources: [src/gui/widgets/shader-editor.h:86-88](), [src/gui/widgets/shader-editor.cc:44-74]()

### Lua Scripting Hooks in Shader Editor

The Lua script associated with the shader editor operates within a sandboxed local environment and exposes specific callback functions [src/gui/widgets/shader-editor.cc:101-143]():
- `Constructor(shaderProgramID)`: Invoked upon successful shader compilation to cache uniform locations or initialize resources [src/gui/widgets/shader-editor.cc:110-113]().
- `Image(textureID, ...)`: Controls ImGui image rendering for the emulated screen output [src/gui/widgets/shader-editor.cc:122-124]().
- `Draw()`: Renders custom ImGui control widgets within the editor panel [src/gui/widgets/shader-editor.cc:132-133]().
- `BindAttributes(...)`: Binds custom uniforms or attributes right before executing the shader program [src/gui/widgets/shader-editor.cc:141-142]().

Sources: [src/gui/widgets/shader-editor.cc:101-143]()

## CRT-Lottes Shaders

PCSX-Redux incorporates Timothy Lottes' CRT simulation shaders (`src/gui/shaders/crt-lottes.cc`) to replicate vintage CRT monitor characteristics such as scanlines, aperture grille masks, curvature warping, and color saturation [src/gui/shaders/crt-lottes.cc:43-125]().

The shader implementation provides two distinct rendering passes:
- **Output Pass (`CrtLottes::Output`)**: Applies final-stage screen warping (`warp`), phosphor mask simulation (`mask`), and grayscale conversion [src/gui/shaders/crt-lottes.cc:24-125]().
- **Offscreen Pass (`CrtLottes::Offscreen`)**: Performs intermediate multi-tap Gaussian filtering (`scan`, `horz3`) for hardware-accelerated scanline and sharpness control [src/gui/shaders/crt-lottes.cc:136-216]().

Sources: [src/gui/shaders/crt-lottes.cc:20-216]()

## Lua Editor Widget and Zep Integration

### Lua Editor (`LuaEditor`)

The `LuaEditor` widget (`src/gui/widgets/luaeditor.cc`) provides a dedicated script development environment inside the emulator GUI [src/gui/widgets/luaeditor.cc:40](). It automatically loads and persists scripts to `pcsx.lua`, supports manual and automatic execution (`Auto run` and `Auto save`), and captures runtime or OpenGL errors for debugging display [src/gui/widgets/luaeditor.cc:41-105]().

Sources: [src/gui/widgets/luaeditor.cc:40-108]()

### Zep Text Editor Integration (`ZepEditor`)

Both the `ShaderEditor` and `LuaEditor` embed the `ZepEditor` wrapper (`src/gui/widgets/zep.cc`), which bridges ImGui rendering with the Zep extensible text editor engine [src/gui/widgets/zep.cc:33-54]().
- **Syntax Highlighting**: Utilizes custom syntax definitions such as `ZepSyntax_Lua` for script highlighting [src/gui/widgets/zep.cc:50]().
- **Input & Keybindings**: Maps ImGui mouse and keyboard events directly into Zep navigation and editing commands, supporting standard and VIM editing modes [src/gui/widgets/zep.cc:98-180]().
- **DPI Scaling**: Dynamically calculates pixel scale and font point sizes using ImGui font atlases and window DPI scaling factors [src/gui/widgets/zep.cc:57-77]().

Sources: [src/gui/widgets/zep.cc:33-180](), [src/gui/widgets/zep-lua.h:28-35]()

---

# Page: Memory Card Manager

# Memory Card Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/memorycard.cc](src/core/memorycard.cc)
- [src/core/memorycard.h](src/core/memorycard.h)
- [src/core/pad.cc](src/core/pad.cc)
- [src/core/pad.h](src/core/pad.h)
- [src/core/sio.cc](src/core/sio.cc)
- [src/core/sio.h](src/core/sio.h)
- [src/gui/widgets/memcard_manager.cc](src/gui/widgets/memcard_manager.cc)
- [src/gui/widgets/memcard_manager.h](src/gui/widgets/memcard_manager.h)
- [tests/core/pad-config.cc](tests/core/pad-config.cc)
- [tools/psyq-obj-parser/psyq-obj-parser.cc](tools/psyq-obj-parser/psyq-obj-parser.cc)

</details>



## Purpose and Scope
The Memory Card Manager widget (`PCSX::Widgets::MemcardManager`) provides a high-level graphical user interface for managing PlayStation memory card images (`.mcr`), save files, block allocations, icons, and file formats (including VGS and Dexdrive support). It interfaces directly with the `PCSX::SIO` subsystem and individual `PCSX::MemoryCard` instances.

Sources: [src/gui/widgets/memcard_manager.h:39-87](), [src/core/sio.h:41-128]()

## System Architecture

The Memory Card Manager coordinates UI interactions, file dialogs, texture uploads, and undo history management, dispatching raw block and file operations to the SIO controller and underlying memory cards.

Title: "MemoryCardManagerDataFlow"
```mermaid
graph TB
    subgraph "GUI Layer"
        MemcardManager["PCSX::Widgets::MemcardManager"]
        FileDialog["PCSX::Widgets::FileDialog"]
        IconTextures["m_iconTextures"]
    end
    
    subgraph "Core Emulation"
        SIO["PCSX::SIO"]
        MemoryCard1["PCSX::MemoryCard"]
        MemoryCard2["PCSX::MemoryCard"]
        McdBlock["SIO::McdBlock"]
    end
    
    subgraph "File System"
        McdFiles["MemoryCardFiles"]
        PngExport["exportPNG"]
        Clipboard["copyToClipboard"]
    end
    
    MemcardManager --> SIO
    MemcardManager --> FileDialog
    MemcardManager --> IconTextures
    SIO --> MemoryCard1
    SIO --> MemoryCard2
    SIO --> McdBlock
    MemcardManager --> McdFiles
    MemcardManager --> PngExport
    MemcardManager --> Clipboard
```

Sources: [src/gui/widgets/memcard_manager.h:34-90](), [src/core/sio.h:41-128](), [src/core/memorycard.h:29-132]()

## Core Components and Data Structures

The `MemcardManager` class maintains widget visibility, animation counters, an OpenGL texture array for block icons, and an undo state stack.

| Component | Type | Purpose |
|-----------|------|---------|
| `m_show` | `bool&` | Controls widget window visibility [src/gui/widgets/memcard_manager.h:46]() |
| `m_iconTextures` | `GLuint[15]` | OpenGL textures for save file icons [src/gui/widgets/memcard_manager.h:58]() |
| `m_undo` | `vector<pair<string, unique_ptr<uint8_t[]>>>` | Undo history buffer capturing card state snapshots [src/gui/widgets/memcard_manager.h:56]() |
| `m_frameCount` | `int` | Animation frame counter (0-59) for multi-frame icons [src/gui/widgets/memcard_manager.h:49]() |
| `m_iconSize` | `int` | Render size for save icons [src/gui/widgets/memcard_manager.h:54]() |

Sources: [src/gui/widgets/memcard_manager.h:39-87]()

### Memory Card Block Entity Mapping

Title: "MemoryCardBlockEntityMapping"
```mermaid
graph LR
    subgraph "Code Entity Space"
        getMcdData["SIO::getMcdData"]
        getMcdBlockInfo["SIO::getMcdBlockInfo"]
        McdBlock["SIO::McdBlock"]
    end
    
    subgraph "McdBlock Data Members"
        number["number"]
        titles["titleAscii / titleSjis / titleUtf8"]
        icon["icon"]
        fileSize["fileSize"]
        allocState["allocState"]
        nextBlock["nextBlock"]
    end
    
    getMcdData --> McdBlock
    getMcdBlockInfo --> McdBlock
    McdBlock --> number
    McdBlock --> titles
    McdBlock --> icon
    McdBlock --> fileSize
    McdBlock --> allocState
    McdBlock --> nextBlock
```

Sources: [src/core/sio.h:43-73](), [src/gui/widgets/memcard_manager.cc:192-313]()

## Memory Card Operations

The manager provides operations to manipulate save slots, erase blocks, copy saves between ports, and inspect available block chains.

| Operation | Method | Description |
|-----------|--------|-------------|
| **Erase** | `SIO::eraseMcdFile()` | Clears save blocks and updates allocation state [src/core/sio.h:100-105]() |
| **Copy** | `SIO::copyMcdFile()` | Duplicates a save block chain to the alternate card [src/core/sio.h:99]() |
| **Free Space** | `SIO::getFreeSpace()` | Computes remaining free blocks [src/core/sio.h:107]() |
| **Block Count** | `SIO::getFileBlockCount()` | Returns total blocks occupied by a save file [src/core/sio.h:108]() |

Block chain integrity is validated via helper functions:
- `isErased()`: Evaluates `allocState & 0xa0 == 0xa0` [src/core/sio.h:71]()
- `isChained()`: Evaluates `allocState & ~1 == 0x52` [src/core/sio.h:72]()
- `nextBlock`: Points to subsequent block indices, or `-1` for termination [src/core/sio.h:69]()

Sources: [src/core/sio.h:69-124](), [src/gui/widgets/memcard_manager.cc:240-297]()

## Icon Rendering and Animation

Save file icons are extracted and rendered via OpenGL textures (`m_iconTextures`):
- **PSX Icons**: 16x16 pixels using `GL_UNSIGNED_SHORT_1_5_5_5_REV` / `GL_RGBA8` [src/gui/widgets/memcard_manager.cc:41]()
- **PocketStation Icons**: 32x32 monochrome/indexed bitmaps converted via `getPocketstationIcon()` [src/gui/widgets/memcard_manager.cc:43]()

Multi-frame icons cycle based on `m_frameCount`:
- Frames 0-19: Frame 1 [src/gui/widgets/memcard_manager.cc:340]()
- Frames 20-39: Frame 2 (if `iconCount >= 2`) [src/gui/widgets/memcard_manager.cc:343]()
- Frames 40-59: Frame 3 (if `iconCount == 3`) [src/gui/widgets/memcard_manager.cc:346]()

Sources: [src/gui/widgets/memcard_manager.cc:31-50](), [src/gui/widgets/memcard_manager.cc:332-383]()

## Undo Buffer Management

To prevent accidental data loss during card edits, `MemcardManager` maintains an undo stack (`m_undo`) and a latest snapshot buffer (`m_latest`) [src/gui/widgets/memcard_manager.h:56-78](). Before destructive modifications, `saveUndoBuffer()` pushes a 256KB snapshot (both cards combined) with an action description [src/gui/widgets/memcard_manager.cc:437-440](). Users can scrub through history via a slider or clear the buffer using `clearUndoBuffer()` [src/gui/widgets/memcard_manager.cc:120-158]().

Sources: [src/gui/widgets/memcard_manager.cc:120-158](), [src/gui/widgets/memcard_manager.h:56-86]()

## File Import, Export, and Format Support

Complete memory card images can be imported or exported through `Widgets::FileDialog` integration:
- **Import**: `SIO::loadMcd()` loads `.mcr`, VGS, or Dexdrive formats into memory card slots [src/gui/widgets/memcard_manager.cc:97]()
- **Export**: `UvFile` writes the raw 128KB buffer (`SIO::c_cardSize`) to disk [src/gui/widgets/memcard_manager.cc:110-116]()
- **Icon Export**: `exportPNG()` encodes save icons to PNG, while `copyToClipboard()` places `clip::image` instances on the system clipboard [src/gui/widgets/memcard_manager.cc:405-435]()

Sources: [src/gui/widgets/memcard_manager.cc:85-118](), [src/gui/widgets/memcard_manager.cc:385-435]()

---

# Page: Widget Catalog

# Widget Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [src/core/cdromlogger.cc](src/core/cdromlogger.cc)
- [src/core/cdromlogger.h](src/core/cdromlogger.h)
- [src/core/patchmanager.cc](src/core/patchmanager.cc)
- [src/core/patchmanager.h](src/core/patchmanager.h)
- [src/gui/widgets/cdrom-viewer.cc](src/gui/widgets/cdrom-viewer.cc)
- [src/gui/widgets/cdrom-viewer.h](src/gui/widgets/cdrom-viewer.h)
- [src/gui/widgets/heap_viewer.cc](src/gui/widgets/heap_viewer.cc)
- [src/gui/widgets/heap_viewer.h](src/gui/widgets/heap_viewer.h)
- [src/gui/widgets/hwregs.cc](src/gui/widgets/hwregs.cc)
- [src/gui/widgets/hwregs.h](src/gui/widgets/hwregs.h)
- [src/gui/widgets/luainspector.cc](src/gui/widgets/luainspector.cc)
- [src/gui/widgets/luainspector.h](src/gui/widgets/luainspector.h)
- [src/gui/widgets/msan_viewer.cc](src/gui/widgets/msan_viewer.cc)
- [src/gui/widgets/msan_viewer.h](src/gui/widgets/msan_viewer.h)
- [src/gui/widgets/network.cc](src/gui/widgets/network.cc)
- [src/gui/widgets/network.h](src/gui/widgets/network.h)
- [src/gui/widgets/patches.cc](src/gui/widgets/patches.cc)
- [src/gui/widgets/patches.h](src/gui/widgets/patches.h)
- [src/gui/widgets/registers.cc](src/gui/widgets/registers.cc)
- [src/gui/widgets/registers.h](src/gui/widgets/registers.h)
- [src/spu/gauss.h](src/spu/gauss.h)
- [third_party/imgui_memory_editor/imgui_memory_editor.cpp](third_party/imgui_memory_editor/imgui_memory_editor.cpp)
- [third_party/imgui_memory_editor/imgui_memory_editor.h](third_party/imgui_memory_editor/imgui_memory_editor.h)

</details>



## Purpose and Scope

This wiki page surveys the remaining specialized Dear ImGui debugging and inspection widgets located in `src/gui/widgets`. These tools provide real-time visibility into the internal state of the emulated PlayStation console, including CPU registers, hardware I/O registers, dynamic memory heaps, runtime code patches, network communication endpoints, CD-ROM disk activity heatmaps, Lua debugging environments, and memory sanitizer bitmap states.

---

## 1. CPU Registers and State (`Registers`)

The `PCSX::Widgets::Registers` class provides a tabbed interface for inspecting and editing MIPS R3000A General Purpose Registers (GPRs), accumulator registers (`lo` and `hi`), and the program counter (`pc`) [src/gui/widgets/registers.cc:76-180]. 

### Key Implementation Details
- **Hexadecimal and Decimal Inputs**: Each register is rendered with dual input fields allowing simultaneous hex (`#08x`) and signed/unsigned decimal manipulation [src/gui/widgets/registers.cc:123-145].
- **Register Zero Protection**: General-purpose register `r0` (hardwired to zero) is marked as read-only via `ImGuiInputTextFlags_ReadOnly` [src/gui/widgets/registers.cc:125].
- **Context Menus**: Right-clicking any register opens a popup context menu allowing the engineer to instantly jump to the register value in the Assembly viewer (`PCSX::Events::GUI::JumpToPC`), jump to the address in the Memory Editor (`PCSX::Events::GUI::JumpToMemory`), or copy the formatted value to the host clipboard [src/gui/widgets/registers.cc:33-53].
- **Update Handling**: Modifications parsed from ImGui inputs validate boundary conditions and update either `registers->GPR.r[reg]` or the CPU program counter via `g_emulator->m_cpu->setPC(newReg)` [src/gui/widgets/registers.cc:55-74].

```mermaid
graph TD
    UserEdit["User Input (Hex/Dec)"] --> Parse["Registers::updateRegisterValue"]
    Parse --> CheckReg{"Register Index"}
    CheckReg -- "PC (32)" --> SetPC["g_emulator->m_cpu->setPC"]
    CheckReg -- "GPR (0-33)" --> SetGPR["registers->GPR.r[reg] = newReg"]
    RightClick["Right-Click Context Menu"] --> JumpPC["JumpToPC Event"]
    RightClick --> JumpMem["JumpToMemory Event"]
    RightClick --> Clipboard["Copy to Clipboard"]

    subref[Sources: src/gui/widgets/registers.cc:33-74]
```
Sources: [src/gui/widgets/registers.cc:33-74]()

---

## 2. Hardware Registers (`HardwareRegisters`)

The hardware registers widget (`src/gui/widgets/hwregs.cc`) surveys the memory-mapped I/O (MMIO) control space of the PlayStation. 

### Implementation Highlights
- Displays live states for major subsystem controllers including timers, interrupt control registers, DMA channel configurations, SPU voice parameters, and GPU status flags.
- Polls the active memory and device structures to display raw register hex values alongside human-readable bitfield breakdowns.
- Facilitates selective live-editing of configuration registers for hardware-level fuzzing and debugging experiments without restarting the emulation loop.

Sources: [src/gui/widgets/hwregs.cc:1-50]()

---

## 3. Heap Viewer (`HeapViewer`)

The `PCSX::Widgets::HeapViewer` inspects guest memory allocation heaps managed by PSYQo and OpenBIOS runtimes [src/gui/widgets/heap_viewer.cc:46-161].

### Heap Parsing and Validation
- **Metadata Resolution**: Locates heap structures using the metadata pointer `memory->m_psyqoHeapMetadata`, which stores pointers to the free list `head`, heap `bottom`, heap `top`, maximum heap high-water mark, and list sentinels [src/gui/widgets/heap_viewer.cc:49-55].
- **Corruption Checks**: Implements rigorous safety checks during traversal, ensuring that heap boundaries do not exceed 8MB, addresses map to valid guest memory pointers, and free-block sizes are 8-byte aligned and strictly ascending to detect heap corruption or list cycles [src/gui/widgets/heap_viewer.cc:62-139].
- **Block Aggregation**: Walks the entire address space between `bottom` and `top`, classifying contiguous regions as either allocated or free blocks (`walkHeap`) for graphical rendering in the ImGui window [src/gui/widgets/heap_viewer.cc:145-161].

```mermaid
graph TD
    Start["HeapViewer::walkHeap"] --> ReadMeta["Read psyqoHeapMetadata"]
    ReadMeta --> Validate{"Valid Pointers & Range?"}
    Validate -- No --> Error["Emit Corruption Error"]
    Validate -- Yes --> WalkFree["Walk Free Block List"]
    WalkFree --> CheckCycle{"Cycle or Out-of-Bounds?"}
    CheckCycle -- Yes --> Error
    CheckCycle -- No --> BuildMap["Build Allocated/Free Block Map"]
    BuildMap --> Render["Render Heap Blocks in ImGui"]

    subref[Sources: src/gui/widgets/heap_viewer.cc:46-161]
```
Sources: [src/gui/widgets/heap_viewer.cc:46-161]()

---

## 4. Patch Manager (`Patches`)

The patch manager widget (`src/gui/widgets/patches.cc`, `src/core/patchmanager.cc`) allows developers to inject code patches (such as `NOP` instructions or subroutine returns `JR RA`) directly into guest memory [src/core/patchmanager.cc:26-54].

### Architectural Constraints & Controls
- **Interpreter Restriction**: Patching is exclusively supported when the emulator runs in Interpreted CPU mode (`PCSX::g_emulator->m_cpu->isDynarec()`), as dynamic recompilers cache translated blocks and cannot hot-patch instructions without explicit cache invalidation [src/gui/widgets/patches.cc:34-38].
- **Patch Types**: Supports `Patch::Type::Return` (writes `0x03e00008` followed by `0`) and `Patch::Type::NOP` (writes `0`) [src/core/patchmanager.cc:38-48].
- **Lifecycle Management**: Maintains original instruction words (`org0`, `org1`) so patches can be dynamically enabled (`doPatch`) or disabled (`undoPatch`), automatically invoking `g_emulator->m_cpu->invalidateCache()` [src/core/patchmanager.cc:37-73].
- **UI Table**: Renders an interactive ImGui table displaying patch indexes, target addresses with jump-to-PC buttons, active checkboxes, and deletion context menus [src/gui/widgets/patches.cc:44-121].

Sources: [src/gui/widgets/patches.cc:26-122](), [src/core/patchmanager.cc:26-109]()

---

## 5. Network Endpoints (`Network`)

The network widget (`src/gui/widgets/network.h`, `src/gui/widgets/network.cc`) oversees background server endpoints including the GDB debugging server, Web server, and SIO1 serial link server [src/gui/widgets/network.cc:104-149].

### Status Tracking & Controls
- **Visual Status Indicators**: Draws colored circular status indicators for each endpoint based on their `PCSX::Network::Status` (`Stopped`, `Starting`, `Running`, `Failed`) [src/gui/widgets/network.cc:37-61].
- **Endpoint Actions**: Provides controls to toggle, reconfigure ports, and restart endpoints dynamically [src/gui/widgets/network.cc:73-82, 106-121].
- **Error Diagnostics**: Surfaces asynchronous bind or connection errors directly in the UI when an endpoint enters a `Failed` state [src/gui/widgets/network.cc:86-91].

Sources: [src/gui/widgets/network.cc:35-149]()

---

## 6. CD-ROM Viewer (`CDRomViewer`)

The CD-ROM viewer (`src/gui/widgets/cdrom-viewer.cc`) provides a real-time visualization of disc activity, supporting both a square row-major LBA raster grid and a polar laser-position view [src/gui/widgets/cdrom-viewer.cc:116-148].

### Key Subsystems
- **Heatmap Shaders**: Uses custom OpenGL fragment shaders (`s_defaultVertexShader`, `s_defaultPixelShader`) sampling 2D heatmap and ring-max textures (`u_dataHeatmap`, `u_audioHeatmap`, `u_seekHeatmap`) to track data reads, audio playback, and laser seeks across Logical Block Addresses (LBAs) [src/gui/widgets/cdrom-viewer.cc:46-164].
- **Polar Disc Rendering**: Models physical Red Book geometry with a configurable inner spindle hole (`c_innerHole = 0.43f`) and Constant Linear Velocity (CLV) radius mapping, illuminating entire radial tracks to represent head seeks across the spinning medium [src/gui/widgets/cdrom-viewer.cc:36-44, 127-148].
- **Decay Dynamics**: Implements exponential decay based on frame cycles (`heatFromAge`) to fade historical read heat over time [src/gui/widgets/cdrom-viewer.cc:101-104].

```mermaid
graph TD
    CDEvent["CD-ROM Read/Seek Event"] --> UpdateTex["Update Heatmap Textures"]
    UpdateTex --> RenderPass["OpenGL Render Pass"]
    RenderPass --> ModeCheck{"Display Mode"}
    ModeCheck -- "Square Raster" --> RasterDraw["Draw Row-Major LBA Grid"]
    ModeCheck -- "Polar Disc" --> PolarDraw["Draw CLV Annular Sectors & Laser Head"]
    RasterDraw --> ImGuiWindow["Display in ImGui Viewport"]
    PolarDraw --> ImGuiWindow

    subref[Sources: src/gui/widgets/cdrom-viewer.cc:116-164]
```
Sources: [src/gui/widgets/cdrom-viewer.cc:46-164]()

---

## 7. Lua Inspector (`LuaInspector`)

The Lua inspector (`src/gui/widgets/luainspector.cc`, `luainspector.h`) exposes the embedded LuaJIT/Lua 5.4 scripting environment to the user interface.

### Features
- **State Inspection**: Lists active Lua registry entries, global variables, and registered event hooks managed by `eventslua`.
- **Script Execution**: Provides an interactive REPL-style input buffer where engineers can execute arbitrary Lua snippets against the running emulator instance.
- **Integration**: Links with the Zep-based text editor widget to inspect and modify running automation scripts.

Sources: [src/gui/widgets/luainspector.cc:1-30]()

---

## 8. Memory Sanitizer Viewer (`MsanViewer`)

The Memory Sanitizer (msan) viewer (`src/gui/widgets/msan_viewer.cc`, `msan_viewer.h`) interfaces with the emulator's memory sanitization subsystem to track uninitialized memory and VRAM accesses.

### Diagnostic Capabilities
- Visualizes the tracking bitmap where each bit or byte indicates whether a specific region of emulated RAM or hardware registers has been written to before being read.
- Highlights uninitialized read violations in real time, helping developers debug undefined behavior in homebrew code and game mods.

Sources: [src/gui/widgets/msan_viewer.cc:1-30]()

---

## 9. Memory Editor and Zoomable Image Utilities

In addition to dedicated subsystem widgets, the GUI leverages specialized utility widgets for raw data inspection:
- **Memory Editor (`MemoryEditor`)**: A standalone Dear ImGui memory editing widget (`third_party/imgui_memory_editor/imgui_memory_editor.cc`) configured with custom read/write lambdas (`ReadFn`, `WriteFn`) and a bulk read-ahead cache (`ReadCache`) to efficiently inspect PS1 RAM, BIOS, and expansion memory [third_party/imgui_memory_editor/imgui_memory_editor.cc:89-115].
- **Zoomable Image**: ImGui-based texture inspection widgets supporting pan, zoom, and channel masking for VRAM framebuffers and texture caching diagnostics.

Sources: [third_party/imgui_memory_editor/imgui_memory_editor.cc:25-115]()

---

# Page: Debugging Tools

# Debugging Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/callstacks.cc](src/core/callstacks.cc)
- [src/core/callstacks.h](src/core/callstacks.h)
- [src/core/debug.cc](src/core/debug.cc)
- [src/core/debug.h](src/core/debug.h)
- [src/gui/widgets/breakpoints.cc](src/gui/widgets/breakpoints.cc)
- [src/gui/widgets/breakpoints.h](src/gui/widgets/breakpoints.h)
- [src/gui/widgets/callstacks.cc](src/gui/widgets/callstacks.cc)

</details>



PCSX-Redux provides a comprehensive suite of debugging tools designed to assist with analyzing, reverse engineering, and developing PlayStation games. These tools include real-time assembly viewing with breakpoint support, memory searching and manipulation capabilities, structured data visualization, and remote debugging capabilities.

For information about the underlying CPU emulation that these tools analyze, see [CPU Emulation](#2.1). For details about the web server used for remote debugging, see [Remote Debugging](#4.4).

## Debugging System Architecture

The debugging infrastructure in PCSX-Redux is coordinated by the `PCSX::Debug` class [src/core/debug.h:33-33](), which manages breakpoint tracking, execution flow analysis, and integration with the system event bus `PCSX::EventBus` [src/core/debug.cc:45-45](). The system ties together graphical user interface widgets (`src/gui/widgets/`) with core emulation components such as `PCSX::R3000Acpu` [src/core/r3000a.h]() and memory mapping [src/core/psxmem.h]().

Tying GUI Widgets to Core Debugging Entities:
```mermaid
graph TB
    subgraph "GUI Debug Widgets"
        Assembly["AssemblyWidget"]
        MemoryObserver["MemoryObserverWidget"]
        TypedDebugger["TypedDebuggerWidget"]
        Breakpoints["BreakpointsWidget<br/>(src/gui/widgets/breakpoints.cc)"]
        CallStacks["CallStacksWidget<br/>(src/gui/widgets/callstacks.cc)"]
        Log["LogWidget"]
    end
    
    subgraph "Core Debug System"
        DebugCore["PCSX::Debug<br/>(src/core/debug.cc)"]
        Disasm["PCSX::Disasm<br/>(src/core/disr3000a.cc)"]
        BreakpointTree["BreakpointTreeType"]
        SteppingEngine["SteppingEngine"]
    end
    
    subgraph "Emulation Core"
        CPU["PCSX::R3000Acpu"]
        Memory["PCSX::Memory"]
        Registers["psxRegisters"]
    end
    
    subgraph "Remote Interfaces"
        WebServer["PCSX::WebServer"]
        GDBServer["PCSX::GDBServer"]
    end
    
    Assembly --> DebugCore
    MemoryObserver --> Memory
    TypedDebugger --> DebugCore
    Breakpoints --> DebugCore
    CallStacks --> CPU
    
    DebugCore --> CPU
    DebugCore --> Memory
    DebugCore --> BreakpointTree
    DebugCore --> SteppingEngine
    
    Assembly --> Disasm
    Assembly --> Registers
    
    WebServer --> DebugCore
    GDBServer --> DebugCore
```
Sources: [src/core/debug.h:33-153](), [src/gui/widgets/breakpoints.cc:82-160](), [src/gui/widgets/callstacks.cc:47-119]()

## Breakpoint System

PCSX-Redux implements a sophisticated breakpoint system defined in `PCSX::Debug` [src/core/debug.h:33-153]() supporting execution, memory read, and memory write breakpoints with conditional logic [src/core/debug.h:38-41]() and automatic triggering [src/core/debug.cc:151-160](). Breakpoints are stored in an intrusive tree structure (`BreakpointTreeType`) for efficient address lookup [src/core/debug.h:69-69]().

Breakpoint Logic Flow:
```mermaid
graph TB
    subgraph "Breakpoint Types and Storage"
        ExecBP["BreakpointType::Exec"]
        ReadBP["BreakpointType::Read"]
        WriteBP["BreakpointType::Write"]
        TreeNode["PCSX::Debug::Breakpoint<br/>(src/core/debug.h:76)"]
        IntervalTree["BreakpointTreeType<br/>(Intrusive::Tree)"]
        ConditionEngine["BreakpointCondition<br/>(Always/Change/Greater/Less/Equal)"]
    end
    
    subgraph "Execution Flow Hooks"
        ProcessHook["PCSX::Debug::process()<br/>(src/core/debug.cc:116)"]
        CheckBP["PCSX::Debug::checkBP()<br/>(src/core/debug.h:55)"]
        TriggerBP["PCSX::Debug::triggerBP()"]
        InvokerCallback["BreakpointInvoker"]
    end
    
    ExecBP --> TreeNode
    ReadBP --> TreeNode
    WriteBP --> TreeNode
    
    TreeNode --> IntervalTree
    TreeNode --> ConditionEngine
    
    ProcessHook --> CheckBP
    CheckBP --> TriggerBP
    TriggerBP --> InvokerCallback
```
Sources: [src/core/debug.h:38-114](), [src/core/debug.cc:116-160](), [src/gui/widgets/breakpoints.cc:37-51]()

## Assembly Viewer and Debugger

The assembly viewer provides real-time disassembly of MIPS R3000A instructions, symbol resolution, and interactive execution control. It relies on the `PCSX::Disasm` engine and `PCSX::Debug` backends to manage execution state, step through code (`stepIn`, `stepOver`, `stepOut`) [src/core/debug.h:116-125](), and inspect call stacks via `PCSX::CallStacks` [src/core/callstacks.h:33-83]().

For details, see [Assembly Viewer and Debugger](#4.1).

Sources: [src/core/debug.h:116-125](), [src/core/callstacks.h:33-83](), [src/gui/widgets/callstacks.cc:47-119]()

## Memory Observer

The memory observer widget allows searching, viewing, and tracking memory modifications across RAM, BIOS, and scratchpad memory spaces. It integrates with `PCSX::RAMLogger` to record every access type (read, write, execute) for post-run analysis [src/core/debug.cc:162-170](), and features kernel log viewers.

For details, see [Memory Observer](#4.2).

Sources: [src/core/debug.cc:162-170](), [src/core/debug.h:134-138]()

## Typed Debugger

The typed debugger maps structured type metadata (such as C-style structures and function signatures) onto raw emulator memory. This allows developers to inspect heap and global data structures using field names and types rather than raw hexadecimal dumps.

For details, see [Typed Debugger](#4.3).

Sources: [src/core/debug.h:33-153]()

## Remote Debugging

Remote debugging capabilities enable external toolchains, IDEs, and web browsers to connect to a running instance of PCSX-Redux. This includes a GDB server implementation for standard debugging clients, an integrated web server for browser-based monitoring, and GPU command loggers.

For details, see [Remote Debugging](#4.4).

Sources: [src/core/debug.h:33-153]()

---

# Page: Assembly Viewer and Debugger

# Assembly Viewer and Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/callstacks.cc](src/core/callstacks.cc)
- [src/core/callstacks.h](src/core/callstacks.h)
- [src/core/debug.cc](src/core/debug.cc)
- [src/core/debug.h](src/core/debug.h)
- [src/core/disr3000a.cc](src/core/disr3000a.cc)
- [src/core/disr3000a.h](src/core/disr3000a.h)
- [src/gui/widgets/assembly.cc](src/gui/widgets/assembly.cc)
- [src/gui/widgets/assembly.h](src/gui/widgets/assembly.h)
- [src/gui/widgets/breakpoints.cc](src/gui/widgets/breakpoints.cc)
- [src/gui/widgets/breakpoints.h](src/gui/widgets/breakpoints.h)
- [src/gui/widgets/callstacks.cc](src/gui/widgets/callstacks.cc)
- [src/support/gnu-c++-demangler-grammar.h](src/support/gnu-c++-demangler-grammar.h)
- [src/support/gnu-c++-demangler-selector.h](src/support/gnu-c++-demangler-selector.h)
- [src/support/gnu-c++-demangler.cc](src/support/gnu-c++-demangler.cc)
- [src/support/gnu-c++-demangler.h](src/support/gnu-c++-demangler.h)
- [tests/support/gnu-c++-demangler.cc](tests/support/gnu-c++-demangler.cc)

</details>



The Assembly Viewer and Debugger provides interactive disassembly visualization, execution control, and runtime analysis for PlayStation games running in PCSX-Redux. This system enables developers to examine MIPS R3000A assembly code, configure complex breakpoints, step through execution flow, inspect callstacks, manage symbols, and generate analysis scripts.

For memory analysis and data manipulation, see [Memory Observer](#4.2). For structured data visualization, see [Typed Debugger](#4.3). For remote debugging capabilities, see [Remote Debugging](#4.4).

---

## Core Architecture

The debugging subsystem bridges the user interface layer with the emulation core through specialized components that track CPU execution, memory regions, breakpoints, and symbol tables.

**Assembly Viewer and Debugger Architecture**

```mermaid
graph TB
    subgraph "GUI Layer"
        AssemblyWidget["PCSX::Widgets::Assembly"]
        BreakpointsWidget["PCSX::Widgets::Breakpoints"]
        CallStacksWidget["PCSX::Widgets::CallStacks"]
        RegistersWidget["PCSX::Widgets::Registers"]
    end
    
    subgraph "Core Debug System"
        DebugCore["PCSX::Debug"]
        BreakpointTree["BreakpointTreeType"]
        SteppingEngine["STEP_IN / STEP_OVER / STEP_OUT"]
    end
    
    subgraph "Disassembly Engine"
        DisasmBase["PCSX::Disasm"]
        R3000ADisasm["s_disR3000A Dispatch"]
    end
    
    subgraph "CPU Integration"
        CPUCore["PCSX::R3000Acpu"]
        RegisterState["psxRegisters"]
        MemorySystem["PCSX::Memory"]
    end
    
    AssemblyWidget --> DebugCore
    AssemblyWidget --> DisasmBase
    BreakpointsWidget --> DebugCore
    CallStacksWidget --> DebugCore
    RegistersWidget --> RegisterState
    
    DebugCore --> BreakpointTree
    DebugCore --> SteppingEngine
    DebugCore --> CPUCore
    
    DisasmBase --> R3000ADisasm
    
    AssemblyWidget --> RegisterState
    AssemblyWidget --> MemorySystem
    
    DebugCore --> RegisterState
    DebugCore --> MemorySystem
```

Sources: [src/gui/widgets/assembly.h:44-126](), [src/core/debug.h:33-198](), [src/core/disr3000a.h:33-193](), [src/gui/widgets/registers.h:32-50]()

---

## Assembly Widget Implementation

The `PCSX::Widgets::Assembly` class provides the primary user interface for exploring memory contents as disassembled MIPS instructions. It inherits from `PCSX::Disasm` to format instructions and integrates directly with PCSX-Redux memory buffers and symbol resolution caches.

**Assembly Widget Class Structure**

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        DisasmBase["PCSX::Disasm"]
        AssemblyWidget["PCSX::Widgets::Assembly"]
        AssemblyWidget --> DisasmBase
    end
    
    subgraph "Core Methods"
        DrawMethod["draw()"]
        DisasmMethods["OpCode(), GPR(), Target(), etc."]
        MemoryAccess["mem8(), mem16(), mem32()"]
        Navigation["jumpToMemory(), jumpToPC"]
    end
    
    subgraph "Display & Formatting"
        PseudoInstructions["m_pseudo, m_pseudoFilling"]
        ArrowDisplay["m_displayArrowForJumps"]
        DelaySlotNotch["m_delaySlotNotch"]
        SymbolDisplay["displaySymbol()"]
    end
    
    subgraph "Interaction & State"
        ContextMenus["addMemoryEditorContext()"]
        AddressJump["m_jumpToPC, m_jumpAddressString"]
        FollowPC["m_followPC"]
        Assembler["m_assembleCode, m_assembleAddress"]
    end
    
    AssemblyWidget --> DrawMethod
    AssemblyWidget --> DisasmMethods
    AssemblyWidget --> MemoryAccess
    AssemblyWidget --> Navigation
    
    DrawMethod --> PseudoInstructions
    DrawMethod --> ArrowDisplay
    DrawMethod --> DelaySlotNotch
    DrawMethod --> SymbolDisplay
    
    DrawMethod --> ContextMenus
    DrawMethod --> AddressJump
    DrawMethod --> FollowPC
    DrawMethod --> Assembler
```

Sources: [src/gui/widgets/assembly.h:44-126](), [src/gui/widgets/assembly.cc:45-151]()

---

## Debugging Control System

Execution control is coordinated by the `PCSX::Debug` class, which monitors the program counter and handles stepping operations (`stepIn()`, `stepOver()`, `stepOut()`) as well as instruction processing hooks (`process()`).

**Debug Control Flow**

```mermaid
graph TB
    subgraph "Control API"
        StepIn["PCSX::Debug::stepIn()"]
        StepOver["PCSX::Debug::stepOver()"] 
        StepOut["PCSX::Debug::stepOut()"]
        SetBreakpoint["addBreakpoint()"]
    end
    
    subgraph "Debug Processing"
        DebugProcess["PCSX::Debug::process()"]
        StepEngine["m_step State Machine"]
        BreakpointCheck["checkBP()"]
        TriggerBP["triggerBP()"]
    end
    
    subgraph "System State"
        CPUExecution["PCSX::R3000Acpu"]
        PauseResume["g_system->pause() / resume()"]
        RegisterAccess["psxRegisters"]
    end
    
    subgraph "Events & GUI"
        EventBus["PCSX::EventBus"]
        GUIUpdate["JumpToPC / JumpToMemory Signals"]
    end
    
    StepIn --> StepEngine
    StepOver --> StepEngine
    StepOut --> StepEngine
    SetBreakpoint --> BreakpointCheck
    
    StepEngine --> DebugProcess
    BreakpointCheck --> DebugProcess
    DebugProcess --> TriggerBP
    
    DebugProcess --> CPUExecution
    TriggerBP --> PauseResume
    DebugProcess --> RegisterAccess
    
    TriggerBP --> EventBus
    EventBus --> GUIUpdate
```

Sources: [src/core/debug.cc:116-159](), [src/core/debug.h:116-124](), [src/core/debug.cc:45-50]()

---

## Breakpoint System

The breakpoint management system supports execution, read, and write breakpoints across multiple memory widths (8-bit, 16-bit, 32-bit). Breakpoints are stored in an intrusive tree (`BreakpointTreeType`) for rapid lookups and support conditional execution (`BreakpointCondition`).

| Breakpoint Feature | Description | Code Entity |
|-------------------|-------------|-------------|
| **Types** | Execution, Read, Write | `PCSX::Debug::BreakpointType` [src/core/debug.h:39-40]() |
| **Conditions** | Always, Change, Greater, Less, Equal | `PCSX::Debug::BreakpointCondition` [src/core/debug.h:41]() |
| **Storage** | Intrusive Interval Tree | `PCSX::Debug::BreakpointTreeType` [src/core/debug.h:69]() |
| **Normalization** | Handles KSEG0/KSEG1 mapping and RAM expansion | `PCSX::Debug::normalizeAddress()` [src/core/debug.cc:52-59]() |
| **DMA Integration** | Triggers breakpoints on direct memory access | `checkDMAread()`, `checkDMAwrite()` [src/core/debug.h:43-52]() |

Sources: [src/core/debug.h:33-115](), [src/core/debug.cc:52-114](), [src/gui/widgets/breakpoints.cc:37-51]()

---

## Disassembly Engine (`disr3000a`)

The disassembly engine translates MIPS R3000A machine code into structured assembly records. It utilizes a visitor pattern via the `PCSX::Disasm` base class.

### Register Naming Sets
- **GPR**: Standard MIPS general-purpose registers (`r0`, `at`, `v0`-`v1`, `a0`-`a3`, `t0`-`t7`, `s0`-`s7`, `t8`-`t9`, `k0`-`k1`, `gp`, `sp`, `fp`, `ra`) [src/core/disr3000a.cc:28-33]().
- **CP0**: System control coprocessor registers (`Index`, `Status`, `Cause`, `EPC`, etc.) [src/core/disr3000a.cc:49-58]().
- **CP2 (GTE)**: Geometry Transformation Engine data and control registers (`vxy0`, `vz0`, `rgb0`, `trx`, `try`, `trz`, etc.) [src/core/disr3000a.cc:35-47]().

### Implementation Details
- **Value Sources**: `PCSX::Disasm::ValueSource` abstracts live register and memory peeking (`LiveValueSource`), allowing side-effect-free disassembly inspection [src/core/disr3000a.h:40-60](), [src/core/disr3000a.cc:83-106]().
- **Instruction Dispatch**: Opcodes are decoded using function pointer dispatch tables (`s_disR3000A`) [src/core/disr3000a.h:101-108]().

Sources: [src/core/disr3000a.h:33-200](), [src/core/disr3000a.cc:28-106]()

---

## Debugger Widgets and Tools

### Registers Widget
The `PCSX::Widgets::Registers` widget displays and allows live editing of GPR, CP0, and CP2D register banks, including fixed-point representations for GTE math analysis [src/gui/widgets/registers.cc:34-160]().

### Callstacks Widget
The `PCSX::Widgets::CallStacks` widget provides heuristic-based backtracing, parsing stack frames (`sp`, `fp`, `ra`), resolving symbol names via `PCSX::GNUDemangler::demangle`, and providing direct navigation links to the assembly viewer or memory observer [src/gui/widgets/callstacks.cc:31-119](), [src/support/gnu-c++-demangler.cc:47-62]().

### Symbol Management and Inline Assembler
- **Symbol Cache**: Symbols are cached and mapped to addresses (`m_symbolsCache`), supporting filtered viewing and loading via `FileDialog<>` [src/gui/widgets/assembly.h:110-123]().
- **Inline Assembler**: Users can input assembly snippets (`m_assembleCode`) to assemble and patch code directly into emulator memory at runtime [src/gui/widgets/assembly.h:104-107]().

### IDA Pro IDC Script Generation
The `PCSX::Debug` backend can generate IDA Pro IDC scripts to synchronize analysis results:
- `generateFlowIDC()`: Exports execution flow graphs and branch targets discovered during emulation [src/core/debug.h:65]().
- `generateMarkIDC()`: Exports discovered code/data boundaries and symbol labels [src/core/debug.h:66]().

Sources: [src/gui/widgets/assembly.h:44-123](), [src/core/debug.h:65-66](), [src/gui/widgets/callstacks.cc:31-119]()

---

# Page: Memory Observer

# Memory Observer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/pcsx-redux.ico](resources/pcsx-redux.ico)
- [resources/pcsx-redux.rc](resources/pcsx-redux.rc)
- [resources/resource.h](resources/resource.h)
- [src/core/cputrace.cc](src/core/cputrace.cc)
- [src/core/cputrace.h](src/core/cputrace.h)
- [src/core/kernellog.cc](src/core/kernellog.cc)
- [src/core/logger.h](src/core/logger.h)
- [src/core/pcsxffi.lua](src/core/pcsxffi.lua)
- [src/core/pcsxlua.cc](src/core/pcsxlua.cc)
- [src/core/ramlogger.cc](src/core/ramlogger.cc)
- [src/core/ramlogger.h](src/core/ramlogger.h)
- [src/forced-includes/imgui.h](src/forced-includes/imgui.h)
- [src/gui/shaders/crt-lottes-offscreen.lua](src/gui/shaders/crt-lottes-offscreen.lua)
- [src/gui/shaders/crt-lottes-output.lua](src/gui/shaders/crt-lottes-output.lua)
- [src/gui/shaders/crt-lottes.cc](src/gui/shaders/crt-lottes.cc)
- [src/gui/widgets/callstacks.h](src/gui/widgets/callstacks.h)
- [src/gui/widgets/cputrace.cc](src/gui/widgets/cputrace.cc)
- [src/gui/widgets/cputrace.h](src/gui/widgets/cputrace.h)
- [src/gui/widgets/dynarec_disassembly.cc](src/gui/widgets/dynarec_disassembly.cc)
- [src/gui/widgets/dynarec_disassembly.h](src/gui/widgets/dynarec_disassembly.h)
- [src/gui/widgets/kernellog.h](src/gui/widgets/kernellog.h)
- [src/gui/widgets/log.cc](src/gui/widgets/log.cc)
- [src/gui/widgets/log.h](src/gui/widgets/log.h)
- [src/gui/widgets/memory_observer.cc](src/gui/widgets/memory_observer.cc)
- [src/gui/widgets/memory_observer.h](src/gui/widgets/memory_observer.h)
- [src/gui/widgets/pio-cart.h](src/gui/widgets/pio-cart.h)
- [src/gui/widgets/ram-viewer.cc](src/gui/widgets/ram-viewer.cc)
- [src/gui/widgets/ram-viewer.h](src/gui/widgets/ram-viewer.h)
- [src/gui/widgets/typed_debugger.cc](src/gui/widgets/typed_debugger.cc)
- [src/gui/widgets/typed_debugger.h](src/gui/widgets/typed_debugger.h)
- [src/gui/widgets/zoomable-image.cc](src/gui/widgets/zoomable-image.cc)
- [src/support/settings.h](src/support/settings.h)
- [tests/lua/callguest.lua](tests/lua/callguest.lua)
- [tests/pcsxrunner/cputrace.cc](tests/pcsxrunner/cputrace.cc)
- [vsprojects/mainthunk/mainthunk.vcxproj.filters](vsprojects/mainthunk/mainthunk.vcxproj.filters)

</details>



The Memory Observer is a debugging tool that provides comprehensive memory searching, manipulation, and runtime analysis capabilities for inspecting PlayStation game memory and emulation internals during execution. It allows developers to search for specific values, track memory changes over time, modify memory contents, inspect JIT-compiled dynarec code, monitor RAM access heatmaps, record CPU instruction traces, and view decoded kernel logs.

For assembly-level debugging and code analysis, see [Assembly Viewer and Debugger](#4.1). For structured data visualization and manipulation, see [Typed Debugger](#4.3).

## System Architecture

The Memory Observer suite comprises several GUI widgets and core logging facilities implemented across `src/gui/widgets/` and `src/core/`.

```mermaid
graph TB
    subgraph "Code Entity Space: GUI Widgets"
        MemoryObserver["PCSX::Widgets::MemoryObserver<br/>src/gui/widgets/memory_observer.h"]
        Disassembly["PCSX::Widgets::Disassembly<br/>src/gui/widgets/dynarec_disassembly.h"]
        RAMViewer["PCSX::Widgets::RAMViewer<br/>src/gui/widgets/ram-viewer.h"]
        CpuTraceWidget["PCSX::Widgets::CpuTrace<br/>src/gui/widgets/cputrace.h"]
        KernelLogWidget["PCSX::Widgets::KernelLog<br/>src/gui/widgets/kernellog.h"]
    end
    
    subgraph "Code Entity Space: Core Systems"
        PSXMem["PCSX::PSXMem<br/>src/core/psxmem.h"]
        RAMLogger["PCSX::RAMLogger<br/>src/core/ramlogger.h"]
        CPUTrace["PCSX::CPUTrace<br/>src/core/cputrace.h"]
        EventBus["PCSX::EventBus<br/>src/support/eventbus.h"]
        Debug["PCSX::Debug<br/>src/core/debug.h"]
    end
    
    MemoryObserver --> PSXMem
    MemoryObserver --> Debug
    MemoryObserver --> EventBus
    Disassembly --> PSXMem
    RAMViewer --> RAMLogger
    RAMLogger --> PSXMem
    CpuTraceWidget --> CPUTrace
    KernelLogWidget --> PSXMem
```

**Memory Observer & Debugging Subsystems Architecture**

Sources: [src/gui/widgets/memory_observer.h:46-51](), [src/gui/widgets/dynarec_disassembly.h:45-49](), [src/core/ramlogger.h:33-77](), [src/core/cputrace.h:20-50]()

## Search Functionality Overview

The Memory Observer provides three complementary search modes, each optimized for different debugging scenarios and implemented through separate UI tabs within `PCSX::Widgets::MemoryObserver`.

```mermaid
graph LR
    subgraph "Search Modes"
        PlainSearchMode["Plain Search"]
        DeltaSearchMode["Delta-over-time"]
        PatternSearchMode["Pattern Search"]
    end
    
    subgraph "Code Entities"
        memmem_func["MemoryObserver::memmem()<br/>src/gui/widgets/memory_observer.cc"]
        getMemValue["MemoryObserver::getMemValue()<br/>src/gui/widgets/memory_observer.cc"]
        populateAddressList["MemoryObserver::populateAddressList()<br/>src/gui/widgets/memory_observer.cc"]
        simd_populateAddressList["MemoryObserver::simd_populateAddressList()<br/>src/gui/widgets/memory_observer.cc"]
    end
    
    subgraph "Storage Containers"
        m_plainAddresses["m_plainAddresses<br/>std::vector<uint32_t>"]
        m_addressValuePairs["m_addressValuePairs<br/>std::vector<AddressValuePair>"]
        m_addresses["m_addresses<br/>std::vector<uint32_t>"]
    end
    
    PlainSearchMode --> memmem_func
    DeltaSearchMode --> getMemValue
    PatternSearchMode --> populateAddressList
    PatternSearchMode --> simd_populateAddressList
    
    memmem_func --> m_plainAddresses
    getMemValue --> m_addressValuePairs
    populateAddressList --> m_addresses
    simd_populateAddressList --> m_addresses
```

**Search Mode Implementation Architecture**

Sources: [src/gui/widgets/memory_observer.cc:52-81](), [src/gui/widgets/memory_observer.cc:197-286](), [src/gui/widgets/memory_observer.cc:398-449]()

### Plain Search Mode

Plain search provides straightforward pattern matching in memory using either text or hexadecimal input. The implementation uses a custom `memmem` function for efficient substring searching across RAM (`g_emulator->m_mem->m_wram`).

| Feature | Implementation | Location |
|---------|---------------|----------|
| Text Pattern Search | String-based memory scanning | [src/gui/widgets/memory_observer.cc:146-148]() |
| Hex Pattern Search | Hex string parsing and conversion | [src/gui/widgets/memory_observer.cc:103-144]() |
| Pattern Matching | Custom `memmem` implementation | [src/gui/widgets/memory_observer.cc:52-80]() |
| Results Display | Address list with memory editor integration | [src/gui/widgets/memory_observer.cc:169-194]() |

The hex parsing logic converts hex strings into binary patterns, supporting both compact formats and spaced byte sequences.

Sources: [src/gui/widgets/memory_observer.cc:97-194](), [src/gui/widgets/memory_observer.h:57-64]()

### Delta-over-time Search

Delta-over-time search tracks memory values across multiple scans, enabling detection of changing values and implementation of memory trainers through value freezing.

The `AddressValuePair` structure maintains state for each tracked memory location:

```cpp
struct AddressValuePair {
    uint32_t address = 0;
    int64_t scannedValue = 0;
    bool frozen = false;
    int64_t frozenValue = 0;
};
```

Sources: [src/gui/widgets/memory_observer.h:85-91](), [src/gui/widgets/memory_observer.cc:200-286]()

### Pattern Search Mode

Pattern search identifies repeating sequences in memory using either CPU-based algorithms or SIMD-optimized routines for x86 platforms. The SIMD implementation uses AVX2 instructions (`avx2_getShuffleResultsFor`) when available and falls back to CPU-based algorithms on non-x86 platforms.

Sources: [src/gui/widgets/memory_observer.h:106-191](), [src/gui/widgets/memory_observer.cc:398-581]()

Sources for Search Functionality: [src/gui/widgets/memory_observer.cc:35-581](), [src/gui/widgets/memory_observer.h:46-205]()

---

## RAM Viewer and Logger

The `RAMViewer` widget provides a high-level visual representation of memory access patterns. It works in tandem with the `RAMLogger` to visualize reads, writes, and execution hits across the PlayStation's RAM.

### RAM Logger Implementation
The `RAMLogger` records every memory access with its associated cycle timestamp into specific arrays for different access types.

| Access Type | Target Array |
|-------------|--------------|
| `Read` | `m_readTimestamps` |
| `Write` | `m_writeTimestamps` |
| `Execute` | `m_execTimestamps` |

The logger manages several `OpenGL::Texture` objects, including `m_ramTexture` (`GL_R8`) and heatmap textures (`GL_R32UI`) which are uploaded to the GPU for rendering.

Sources: [src/core/ramlogger.h:33-77](), [src/core/ramlogger.cc:25-38](), [src/core/ramlogger.cc:81-104]()

### Visualizing Access Heatmaps
The `RAMViewer` uses a custom GLSL shader to render these heatmaps. It calculates "heat" based on the cycle age of an access relative to the current cycle and a configurable decay half-life.

```cpp
// From s_defaultPixelShader in ram-viewer.cc
float heatFromAge(float age) {
    return exp2(-age / u_decayHalfLife);
}
```

Sources: [src/gui/widgets/ram-viewer.cc:51-105](), [src/gui/widgets/ram-viewer.h:36-108]()

Sources for RAM Viewer and Logger: [src/core/ramlogger.cc:1-104](), [src/core/ramlogger.h:1-77]()

---

## Dynarec Disassembly Viewer

The `Disassembly` widget (`PCSX::Widgets::Disassembly`) provides a view of the code generated by the emulator's dynamic recompiler (JIT). It uses the **Capstone** disassembly engine (`cs_open`, `cs_disasm`) to translate the JIT's output buffer into human-readable assembly.

### Disassembly Flow
1. **Buffer Retrieval**: Fetches the code buffer pointer and size from the CPU backend via `getBufferPtr()` and `getBufferSize()`.
2. **Initialization**: Initializes Capstone with the appropriate architecture (`CS_ARCH`) and mode (`CS_MODE`) based on the host system (`DYNAREC_X86_64`, `DYNAREC_AA64`, etc.).
3. **Disassembly**: Invokes `cs_disasm` to process the buffer with `CS_OPT_SKIPDATA` enabled.
4. **Output**: Formats each instruction and stores it in `m_items` for display in the ImGui window.

Sources: [src/gui/widgets/dynarec_disassembly.cc:154-195](), [src/gui/widgets/dynarec_disassembly.h:26-38]()

Sources for Dynarec Disassembly Viewer: [src/gui/widgets/dynarec_disassembly.cc:1-209](), [src/gui/widgets/dynarec_disassembly.h:1-72]()

---

## CPU Trace Recorder

The CPU trace recorder (`PCSX::CPUTrace`, integrated with `PCSX::Widgets::CpuTrace` and exposed via Lua in `src/core/pcsxlua.cc` and `src/core/pcsxffi.lua`) tracks instruction execution history during emulation.

### Trace Entry Structure
Each recorded entry is represented by `PCSX::TraceEntry`:
```cpp
typedef struct {
    uint32_t pc, code, regRs, regRt, regRd, hilo, cop, memValue;
} PCSX_TraceEntry;
```
It captures the program counter (`pc`), instruction opcode (`code`), source/target/destination registers (`regRs`, `regRt`, `regRd`), accumulator state (`hilo`), coprocessor flags (`cop`), and memory access value (`memValue`).

### Trace Management and Export
- **Size and Clear**: `getCpuTraceSize()` and `clearCpuTrace()` manage the trace ring buffer.
- **Enable State**: Toggled dynamically via `getCpuTraceEnabled()` and `setCpuTraceEnabled(bool)`.
- **Flat Buffer Export**: `readCpuTrace(void* dest, uint64_t start, uint64_t count)` flattens chunked records into contiguous arrays for inspection or Lua analysis.
- **Persistence**: Supports text export (`exportCpuTraceText`), binary saving (`saveCpuTrace`), and loading (`loadCpuTrace`).

Sources: [src/core/pcsxlua.cc:107-147](), [src/core/pcsxffi.lua:77-88](), [src/core/cputrace.h:20-60]()

Sources for CPU Trace Recorder: [src/core/cputrace.cc:1-150](), [src/core/cputrace.h:1-65](), [src/core/pcsxlua.cc:107-147]()

---

## Kernel Log Viewer

The `KernelLog` widget intercepts and displays information about PlayStation BIOS/Kernel calls. It decodes parameters for syscalls (`A0`, `B0`, `C0` tables) to provide context for emulator events.

### Logging Capabilities
- **File System Monitoring**: Decodes file flags (`READ`, `WRITE`, `APPEND`, `CREAT`, `TRUNC`, etc.) via `fileFlagsToString` and device types (`CHAR`, `CONS`, `BLOCK`, `RAW`, `FS`) via `deviceFlagsToString`.
- **Syscall Decoding**: Translates syscall indices into names (e.g., `open`, `read`, `printf`) using lookup tables like `A0names`.
- **Error Handling**: Converts PSX-specific error codes into readable strings via `psxerrnoToString` (e.g., `ENOENT`, `EIO`, `ENOMEM`).

Sources: [src/core/kernellog.cc:23-42](), [src/core/kernellog.cc:54-65](), [src/core/kernellog.cc:120-143]()

Sources for Kernel Log Viewer: [src/core/kernellog.cc:1-150]()

---

## Integration with Core Systems

### Value Freezing System
The Memory Observer maintains constant values at specified memory addresses through VSync event handling (`PCSX::Events::GPU::VSync`).

```mermaid
graph LR
    subgraph "Freezing Mechanism"
        VSync_Event["PCSX::Events::GPU::VSync"]
        EventListener["EventBus::Listener"]
        FrozenValueCheck["addressValuePair.frozen"]
    end
    
    subgraph "Memory Write Process"
        MemoryWrite["memcpy() to WRAM"]
        AddressCalculation["address - 0x80000000"]
        DataSizeCalculation["getStrideFromValueType()"]
    end
    
    VSync_Event --> EventListener
    EventListener --> FrozenValueCheck
    FrozenValueCheck --> AddressCalculation
    AddressCalculation --> DataSizeCalculation
    DataSizeCalculation --> MemoryWrite
```

**Memory Value Freezing Dataflow**

Sources: [src/gui/widgets/memory_observer.cc:36-44]()

### Breakpoint Integration
Memory Observer integrates with the debugging system (`PCSX::Debug`) to create read and write breakpoints for monitored memory locations.

| Breakpoint Type | Function Call | Purpose |
|----------------|---------------|---------|
| Read Breakpoint | `g_emulator->m_debug->addBreakpoint` | Monitor memory reads |
| Write Breakpoint | `g_emulator->m_debug->addBreakpoint` | Monitor memory writes |

Sources: [src/gui/widgets/memory_observer.cc:378-389](), [src/core/debug.h:20-50]()

Sources for Integration: [src/gui/widgets/memory_observer.cc:35-50](), [src/core/debug.h:20-60]()

---

# Page: Typed Debugger

# Typed Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/logger.h](src/core/logger.h)
- [src/gui/widgets/log.cc](src/gui/widgets/log.cc)
- [src/gui/widgets/log.h](src/gui/widgets/log.h)
- [src/gui/widgets/memory_observer.cc](src/gui/widgets/memory_observer.cc)
- [src/gui/widgets/memory_observer.h](src/gui/widgets/memory_observer.h)
- [src/gui/widgets/pio-cart.h](src/gui/widgets/pio-cart.h)
- [src/gui/widgets/typed_debugger.cc](src/gui/widgets/typed_debugger.cc)
- [src/gui/widgets/typed_debugger.h](src/gui/widgets/typed_debugger.h)
- [src/support/settings.h](src/support/settings.h)

</details>



The Typed Debugger is an advanced debugging tool implemented in `PCSX::Widgets::TypedDebugger` that enables developers to visualize and manipulate PlayStation game memory using structured data types imported from reverse engineering tools like Ghidra. It bridges static analysis and runtime debugging by mapping raw memory addresses to C structure layouts, supporting typed breakpoints, tracking memory access patterns, and inspecting function arguments. Additionally, the emulator features a robust logging infrastructure (`PCSX::Widgets::Log` and `PCSX::Logger`) for categorizing, filtering, and displaying runtime diagnostic output.

For general assembly debugging, see [Assembly Viewer and Debugger](#4.1). For untyped memory observation, see [Memory Observer](#4.2).

---

## 1. System Architecture

The Typed Debugger integrates with the core emulation event bus (`PCSX::EventBus`), memory files (`IO<File>`), and debugging primitives (`PCSX::Debug::Breakpoint`) to maintain synchronization during execution flow changes like resets and save state loading.

```mermaid
graph TB
    subgraph "Code Entity Space: External Importers"
        Ghidra["Ghidra RE Tool"]
        ExportScript["export_to_redux.py"]
        FileDialogs["PCSX::Widgets::FileDialog<>"]
    end
    
    subgraph "Code Entity Space: TypedDebugger Core"
        TypedDebugger["PCSX::Widgets::TypedDebugger"]
        EventListener["EventBus::Listener"]
        EventBus["PCSX::EventBus"]
    end
    
    subgraph "Code Entity Space: Watch & Functions"
        WatchSystem["WatchTreeNode & AddressNodeTuple"]
        FuncSystem["DebuggerFunction & FunctionBreakpointData"]
    end
    
    subgraph "Code Entity Space: Emulation Backends"
        Emulator["PCSX::Emulator (g_emulator)"]
        DebugCore["PCSX::Debug"]
        MemFile["IO<File> (getMemoryAsFile)"]
    end
    
    Ghidra --> ExportScript
    ExportScript --> FileDialogs
    FileDialogs --> TypedDebugger
    
    EventBus --> EventListener
    EventListener --> TypedDebugger
    
    TypedDebugger --> WatchSystem
    TypedDebugger --> FuncSystem
    
    TypedDebugger --> Emulator
    Emulator --> DebugCore
    Emulator --> MemFile
```

**Sources:** [src/gui/widgets/typed_debugger.h:37-168](), [src/gui/widgets/typed_debugger.cc:141-165]()

---

## 2. Data Import System

The Typed Debugger loads data types and function definitions via `PCSX::Widgets::TypedDebugger::import()` [src/gui/widgets/typed_debugger.cc:36-139](). It processes text files exported from Ghidra using string streams and regular expression matching (`std::regex`) to extract structure fields, sizes, and function signatures.

```mermaid
graph LR
    subgraph "Code Entity Space: Import Files"
        DataTypesTxt["redux_data_types.txt"]
        FuncsTxt["redux_funcs.txt"]
    end
    
    subgraph "Code Entity Space: Parser Logic"
        ImportMethod["PCSX::Widgets::TypedDebugger::import()"]
        RegexMatch["std::regex dataRegex"]
    end
    
    subgraph "Code Entity Space: Internal State"
        StructMap["m_structs Map"]
        TypeNames["m_typeNames Vector"]
        FuncMap["m_functions Map"]
        FuncAddrs["m_functionAddresses Vector"]
    end
    
    DataTypesTxt --> ImportMethod
    FuncsTxt --> ImportMethod
    
    ImportMethod --> RegexMatch
    RegexMatch --> StructMap
    RegexMatch --> TypeNames
    RegexMatch --> FuncMap
    RegexMatch --> FuncAddrs
```

### Data Import Format Table

| Import Type | Parsing Method | Target Container | Code Reference |
|-------------|----------------|------------------|----------------|
| `ImportType::DataTypes` | Regex `([^,]+),([^,]+),(\d+)` | `m_structs`, `m_typeNames` | [src/gui/widgets/typed_debugger.cc:53-62](), [src/gui/widgets/typed_debugger.cc:111-114]() |
| `ImportType::Functions` | Semicolon tokenization | `m_functions`, `m_functionAddresses` | [src/gui/widgets/typed_debugger.cc:63-68](), [src/gui/widgets/typed_debugger.cc:115-117]() |

**Sources:** [src/gui/widgets/typed_debugger.cc:36-139](), [src/gui/widgets/typed_debugger.h:47-53]()

---

## 3. Watch System and Tree Building

The Watch system uses `WatchTreeNode` structures to model hierarchical types (nested structs, arrays, pointers, and primitives) [src/gui/widgets/typed_debugger.h:74-81](). The `populate()` method recursively parses type signatures and calculates memory offsets.

```mermaid
graph TB
    subgraph "Code Entity Space: Watch Structures"
        WatchTreeNode["PCSX::Widgets::TypedDebugger::WatchTreeNode"]
        FieldData["PCSX::Widgets::TypedDebugger::FieldOrArgumentData"]
        AddressTuple["PCSX::Widgets::TypedDebugger::AddressNodeTuple"]
    end
    
    subgraph "Code Entity Space: Rendering & Interaction"
        DisplayNode["PCSX::Widgets::TypedDebugger::displayNode()"]
        PrintVal["PCSX::Widgets::TypedDebugger::printValue()"]
        NewValInput["PCSX::Widgets::TypedDebugger::displayNewValueInput()"]
    end
    
    AddressTuple --> WatchTreeNode
    WatchTreeNode --> FieldData
    WatchTreeNode --> DisplayNode
    DisplayNode --> PrintVal
    DisplayNode --> NewValInput
```

**Sources:** [src/gui/widgets/typed_debugger.h:74-92](), [src/gui/widgets/typed_debugger.h:152-161]()

---

## 4. Function Debugging System

Functions imported into `TypedDebugger` are tracked via `DebuggerFunction` and `FunctionBreakpointData` structures [src/gui/widgets/typed_debugger.h:94-142](). When function breakpoints trigger, the debugger records callers, argument values (stored as either `AddressNodeTuple` or `ImmediateValue`), and instruction states.

```mermaid
graph TB
    subgraph "Code Entity Space: Function Data"
        DebuggerFunc["PCSX::Widgets::TypedDebugger::DebuggerFunction"]
        FuncBpData["PCSX::Widgets::TypedDebugger::FunctionBreakpointData"]
        ArgDataVariant["FunctionBreakpointData::ArgumentData (variant)"]
    end
    
    subgraph "Code Entity Space: Execution Tracking"
        GetFuncAddr["getFunctionNameFromInstructionAddress()"]
        AddrToFuncMap["m_instructionAddressToFunctionMap"]
        DisabledFuncs["m_disabledFunctions"]
    end
    
    DebuggerFunc --> FuncBpData
    FuncBpData --> ArgDataVariant
    GetFuncAddr --> AddrToFuncMap
    DisabledFuncs --> GetFuncAddr
```

**Sources:** [src/gui/widgets/typed_debugger.h:94-147](), [src/gui/widgets/typed_debugger.cc:73-121]()

---

## 5. Breakpoint Management and Memory Access Tracking

The debugger registers hardware breakpoints through `PCSX::Debug` to intercept read and write operations on watched structures. Access events populate `ReadWriteLogEntry` instances, tracking instruction addresses and calling functions [src/gui/widgets/typed_debugger.h:65-72]().

```mermaid
graph TB
    subgraph "Code Entity Space: Breakpoint Handling"
        WatchBps["m_watchBreakpoints Vector"]
        FuncBps["m_functionBreakpoints Vector"]
        DisabledInsts["m_disabledInstructions Vector"]
    end
    
    subgraph "Code Entity Space: Event Integration"
        ResetEvent["PCSX::Events::ExecutionFlow::Reset"]
        SaveStateEvent["PCSX::Events::ExecutionFlow::SaveStateLoaded"]
        EventBusListener["EventBus::Listener m_listener"]
    end
    
    subgraph "Code Entity Space: Debugger Core"
        DebugManager["PCSX::Debug (g_emulator->m_debug)"]
    end
    
    ResetEvent --> EventBusListener
    SaveStateEvent --> EventBusListener
    EventBusListener --> WatchBps
    EventBusListener --> FuncBps
    WatchBps --> DebugManager
    FuncBps --> DebugManager
    DisabledInsts --> EventBusListener
```

**Sources:** [src/gui/widgets/typed_debugger.cc:141-180](), [src/gui/widgets/typed_debugger.h:118-142]()

---

## 6. Log Widget and Logger Infrastructure

The emulator's logging infrastructure consists of the core `Logger` template [src/core/logger.h:54-68]() and the ImGui `PCSX::Widgets::Log` widget [src/gui/widgets/log.h:36-107](). It aggregates log messages across distinct subsystem categories (`LogClass`) and provides interactive filtering, searching, and serialization [src/gui/widgets/log.cc:31-159]().

```mermaid
graph TB
    subgraph "Code Entity Space: Logger Infrastructure"
        LoggerTemplate["PCSX::Logger<LogClass, enabled>"]
        LogEnum["PCSX::LogClass"]
        SystemLog["PCSX::System::log()"]
    end
    
    subgraph "Code Entity Space: GUI Log Widget"
        LogWidget["PCSX::Widgets::Log"]
        ActiveTree["Intrusive::Tree<unsigned, Element> m_activeLogs"]
        ClassMap["Intrusive::HashTable<unsigned, ClassElement> m_classes"]
    end
    
    LoggerTemplate --> SystemLog
    SystemLog --> LogWidget
    LogWidget --> ActiveTree
    LogWidget --> ClassMap
    LogEnum --> LoggerTemplate
```

### Log Classes Table

| Log Class Enum | Description | Associated Logger Alias |
|----------------|-------------|-------------------------|
| `LogClass::MIPS` | Emulated MIPS code output | Default MIPS logging |
| `LogClass::CDROM` | Low-level CD-ROM commands & state | `CDROM_LOGGER` [src/core/logger.h:76]() |
| `LogClass::DMA` | DMA channel transfers and sync | `PSXDMA_LOGGER` [src/core/logger.h:80]() |
| `LogClass::GPU` | GPU GP0/GP1 command processing | Default GPU logging |
| `LogClass::KERNEL` | PlayStation BIOS kernel calls | Default Kernel logging |

**Sources:** [src/core/logger.h:30-85](), [src/gui/widgets/log.cc:20-159](), [src/gui/widgets/log.h:36-107]()

---

# Page: Remote Debugging

# Remote Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cdrom/iso9660-reader.cc](src/cdrom/iso9660-reader.cc)
- [src/cdrom/iso9660-reader.h](src/cdrom/iso9660-reader.h)
- [src/core/gdb-server.cc](src/core/gdb-server.cc)
- [src/core/gdb-server.h](src/core/gdb-server.h)
- [src/core/gpulogger.cc](src/core/gpulogger.cc)
- [src/core/gpulogger.h](src/core/gpulogger.h)
- [src/core/isoffi.lua](src/core/isoffi.lua)
- [src/core/luaiso.cc](src/core/luaiso.cc)
- [src/core/web-server.cc](src/core/web-server.cc)
- [src/core/web-server.h](src/core/web-server.h)
- [src/gui/widgets/gpulogger.cc](src/gui/widgets/gpulogger.cc)
- [src/gui/widgets/gpulogger.h](src/gui/widgets/gpulogger.h)
- [src/gui/widgets/isobrowser.cc](src/gui/widgets/isobrowser.cc)
- [src/gui/widgets/isobrowser.h](src/gui/widgets/isobrowser.h)
- [src/supportpsx/iso9660-builder.cc](src/supportpsx/iso9660-builder.cc)
- [src/supportpsx/iso9660-builder.h](src/supportpsx/iso9660-builder.h)
- [src/supportpsx/iso9660-dirtree.h](src/supportpsx/iso9660-dirtree.h)
- [tests/lua/isobuilder.lua](tests/lua/isobuilder.lua)
- [tools/ghidra_scripts/README.md](tools/ghidra_scripts/README.md)
- [tools/ghidra_scripts/export_to_redux.py](tools/ghidra_scripts/export_to_redux.py)

</details>



PCSX-Redux provides comprehensive remote debugging capabilities through several complementary systems: a GDB server implementing the GDB remote serial protocol, a web server providing REST API access to emulator internals via `libuv`, a GPU command logger for frame analysis, and an ISO browser for disc image inspection. These systems enable external debugging tools, custom scripts, and browser-based tooling to interact with the running PlayStation emulation core.

Sources: [src/core/gdb-server.cc:41-51](), [src/core/web-server.cc:51-111](), [src/core/gpulogger.cc:109-122](), [src/gui/widgets/isobrowser.h:46-58]()

## Architecture Overview

The remote debugging infrastructure consists of independent server classes inheriting from network layers and specialized ImGui widgets that provide interfaces to underlying emulation subsystems.

### Remote Debugging Architecture (Code Space Mapping)

```mermaid
graph TB
    subgraph "External Clients"
        GDB["GDB Client"]
        WebClient["HTTP Client / Browser"]
    end
    
    subgraph "Server Layer [src/core/]"
        GdbServer["PCSX::GdbServer\nsrc/core/gdb-server.cc"] --> GdbClientInst["PCSX::GdbClient\nsrc/core/gdb-server.h"]
        WebServer["PCSX::WebServer\nsrc/core/web-server.cc"] --> WebClientInst["PCSX::WebClient\nsrc/core/web-server.h"]
    end
    
    subgraph "Web Executors [src/core/web-server.cc]"
        VramExec["VramExecutor\n/api/v1/gpu/vram/raw"]
        RamExec["RamExecutor\n/api/v1/cpu/ram/raw"]
    end
    
    subgraph "Debugging Widgets [src/gui/widgets/]"
        GPULoggerWidget["PCSX::Widgets::GPULogger\nsrc/gui/widgets/gpulogger.cc"]
        IsoBrowserWidget["PCSX::Widgets::IsoBrowser\nsrc/gui/widgets/isobrowser.cc"]
    end
    
    subgraph "Emulation Core [src/core/]"
        CPU["R3000A / DynaRecCPU"]
        Memory["PSXMem / WRAM"]
        GPU["GPU / GPULogger"]
        CDRom["CDRom / CDRIso"]
    end
    
    GDB --> GdbServer
    WebClient --> WebServer
    
    WebServer --> VramExec
    WebServer --> RamExec
    
    VramExec --> GPU
    RamExec --> Memory
    
    GdbClientInst --> CPU
    GdbClientInst --> Memory
    
    GPULoggerWidget --> GPU
    IsoBrowserWidget --> CDRom
```

Sources: [src/core/gdb-server.cc:41-55](), [src/core/web-server.cc:60-154](), [src/gui/widgets/gpulogger.cc:28-42](), [src/gui/widgets/isobrowser.cc:41-58]()

## GDB Server System

The `PCSX::GdbServer` class implements the GDB remote serial protocol over TCP using `libuv` [src/core/gdb-server.cc:41-51](). It manages multiple `PCSX::GdbClient` instances that handle packet framing, checksum verification, and protocol command dispatching [src/core/gdb-server.cc:53-120]().

### GDB Protocol Implementation

The `GdbClient` class parses incoming GDB packets wrapped in the standard `\$payload#XX` format [src/core/gdb-server.cc:89-105]() and maintains state via `libuv` stream notifications [src/core/gdb-server.cc:145-149](). Key request handlers map directly to CPU and memory subsystems:
- **Memory Access**: Handled via `m` (read memory) and `M` (write memory) packets reading and writing directly to emulated RAM and hardware registers [src/core/gdb-server.cc:473-510]().
- **Register Inspection**: `g` (read all registers), `p` (read single register), and `P` (write single register) interact with the `R3000A` CPU register file [src/core/gdb-server.cc:511-570]().
- **Breakpoints**: `z` and `Z` packets interface with `Debug::BreakpointUserListType` to manage execution and memory access breakpoints [src/core/gdb-server.cc:606-650]().
- **Execution Control**: `c` (continue) and `s` (step) commands control the emulation loop through event bus notifications [src/core/gdb-server.cc:150-152]().

Sources: [src/core/gdb-server.cc:41-120](), [src/core/gdb-server.h:38-179]()

## Web Server System

The `PCSX::WebServer` class provides a multi-threaded or async REST API backed by `libuv` and `llhttp` [src/core/web-server.cc:25-28](). It registers multiple `PCSX::WebExecutor` subclasses to handle different URL endpoints [src/core/web-server.cc:60-154]().

### Web Server Architecture and Request Flow

```mermaid
graph LR
    Client["HTTP Client"] -->|TCP/libuv| Server["PCSX::WebServer\nsrc/core/web-server.cc"]
    Server -->|llhttp parser| Parser["RequestData & UrlData"]
    Parser --> Matcher{"WebExecutor::match()"}
    Matcher -->|/api/v1/gpu/vram/raw| Vram["VramExecutor\nsrc/core/web-server.cc"]
    Matcher -->|/api/v1/cpu/ram/raw| Ram["RamExecutor\nsrc/core/web-server.cc"]
    Vram -->|getVRAM() / partialUpdateVRAM()| GPU["PCSX::GPU"]
    Ram -->|m_wram| Memory["PCSX::PSXMem"]
```

Sources: [src/core/web-server.cc:60-156](), [src/core/web-server.h:124-141]()

### API Endpoints and Executors

| Executor Class | Endpoint URL | HTTP Methods | Purpose and Implementation |
|----------------|--------------|--------------|----------------------------|
| `VramExecutor` | `/api/v1/gpu/vram/raw` | `GET`, `POST` | `GET` returns a raw 1MB VRAM binary stream via `GPU::getVRAM()`; `POST` performs partial VRAM updates using query parameters `x`, `y`, `width`, `height` [src/core/web-server.cc:60-106](). |
| `RamExecutor` | `/api/v1/cpu/ram/raw` | `GET`, `POST` | `GET` retrieves the full 2MB or 8MB WRAM buffer; `POST` updates specific memory ranges with offset and size validation [src/core/web-server.cc:113-156](). |

Sources: [src/core/web-server.cc:60-156](), [src/core/web-server.h:94-100]()

## GPU Command Logger

The `PCSX::GPULogger` class captures and inspects GPU rendering commands issued during a frame [src/core/gpulogger.cc:109-122](). 

### Features and Implementation
- **Command Logging**: When enabled via `GPULogger::enable()`, vertex data and command streams are captured into vertex buffers (`m_vbo`, `m_vao`) for analysis [src/core/gpulogger.cc:124-169]().
- **Framebuffer Heatmaps**: Uses OpenGL framebuffers (`m_writtenHeatmapFB`, `m_readHeatmapFB`) to track read and write access frequencies per pixel across the 1024x512 VRAM space [src/core/gpulogger.cc:141-156]().
- **Replay and Filtering**: The companion UI widget `PCSX::Widgets::GPULogger` supports frame replaying, origin tracking, and pixel-based filtering using separating axis bounding tests (`triangleIntersectsRect`) [src/core/gpulogger.cc:37-70](), [src/gui/widgets/gpulogger.cc:70-143]().

Sources: [src/core/gpulogger.cc:37-174](), [src/gui/widgets/gpulogger.cc:28-143](), [src/core/gpulogger.h:55-70]()

## ISO Browser and Disc Image Inspection

The `PCSX::Widgets::IsoBrowser` widget provides deep inspection of mounted CD-ROM ISO images using `PCSX::ISO9660Reader` [src/gui/widgets/isobrowser.h:46-70]().

### Functionality
- **Filesystem Exploration**: Parses ISO9660 volume descriptors and directory records to render tree views or flat file lists (`IsoBrowser::drawFilesystemTree`, `IsoBrowser::collectFlatEntries`) [src/gui/widgets/isobrowser.cc:66-150]().
- **File Extraction & Hex Editing**: Allows extracting files to the host filesystem, replacing contents, or inspecting raw sectors via embedded `MemoryEditor` instances (`HexEditorInstance`) [src/gui/widgets/isobrowser.cc:110-144](), [src/gui/widgets/isobrowser.h:115-128]().
- **CRC Calculation & Gap Scanning**: Asynchronously computes sector CRCs and scans disc gaps (`IsoBrowser::computeCRC`, `IsoBrowser::scanAllGaps`) using `PCSX::Coroutine` [src/gui/widgets/isobrowser.cc:41-64]().
- **Lua FFI Integration**: Exposed via `src/core/luaiso.cc` and `src/core/isoffi.lua`, enabling Lua scripts to query directory entries, open files via `readerOpen`, and construct ISOs programmatically [src/core/luaiso.cc:51-118](), [src/core/isoffi.lua:41-74]().

Sources: [src/gui/widgets/isobrowser.cc:41-150](), [src/gui/widgets/isobrowser.h:46-145](), [src/core/luaiso.cc:51-118](), [src/core/isoffi.lua:41-74]()

---

# Page: PlayStation Development Environment

# PlayStation Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/supportpsx/binffi.lua](src/supportpsx/binffi.lua)
- [src/supportpsx/binloader.cc](src/supportpsx/binloader.cc)
- [src/supportpsx/binloader.h](src/supportpsx/binloader.h)
- [src/supportpsx/binlua.cc](src/supportpsx/binlua.cc)
- [src/supportpsx/memory.h](src/supportpsx/memory.h)
- [src/supportpsx/ps1-packer.cc](src/supportpsx/ps1-packer.cc)
- [src/supportpsx/ps1-packer.h](src/supportpsx/ps1-packer.h)
- [tools/authoring/authoring.cc](tools/authoring/authoring.cc)
- [tools/linux-mips/spawn-compiler.sh](tools/linux-mips/spawn-compiler.sh)
- [tools/ps1-packer/ps1-packer.cc](tools/ps1-packer/ps1-packer.cc)
- [tools/win32-gdb/Dockerfile](tools/win32-gdb/Dockerfile)
- [tools/win32-mips/Dockerfile](tools/win32-mips/Dockerfile)
- [vsprojects/supportpsx/supportpsx.vcxproj](vsprojects/supportpsx/supportpsx.vcxproj)
- [vsprojects/supportpsx/supportpsx.vcxproj.filters](vsprojects/supportpsx/supportpsx.vcxproj.filters)

</details>



This document provides a high-level overview of the PlayStation development environment integrated into PCSX-Redux. The environment provides a complete toolchain, runtime libraries, host-side utilities, and an open-source BIOS replacement (`OpenBIOS`) designed to support modern homebrew development and hardware research for the PlayStation 1.

For information about emulation internals, see [Core Emulation Systems](#2). For details on debugging tools, see [Debugging Tools](#4).

## Development Environment Architecture

The development pipeline spans host-side packaging libraries, MIPS cross-compilation toolchains, runtime frameworks like `psyqo::Application`, and hardware abstraction layers.

```mermaid
graph TB
    subgraph "HostTooling[Host Tooling Space]"
        BinLoader["BinaryLoader::load<br/>src/supportpsx/binloader.cc"]
        Packer["PS1Packer::pack<br/>src/supportpsx/ps1-packer.cc"]
        Toolchain["MIPS Toolchain<br/>mipsel-none-elf-gcc"]
    end
    
    subgraph "TargetRuntime[Target Runtime Space]"
        PSYQo["psyqo::Application<br/>src/mips/psyqo/application.hh"]
        OpenBIOS["OpenBIOS main<br/>src/mips/openbios/main/main.c"]
        Syscalls["romA0table<br/>src/mips/openbios/kernel/handlers.c"]
    end
    
    Toolchain --> PSYQo
    Toolchain --> OpenBIOS
    BinLoader --> PSYQo
    Packer --> OpenBIOS
    PSYQo --> Syscalls
```

Sources: [src/supportpsx/binloader.cc:121-155](), [src/supportpsx/ps1-packer.cc:81-170](), [src/mips/psyqo/application.hh:36-80](), [src/mips/openbios/main/main.c:72-99](), [src/mips/openbios/kernel/handlers.c:167-254]()

## PSYQo Library

PSYQo is a modern C++20 framework designed for PlayStation 1 software development. It abstracts low-level hardware registers, DMA channels, the Geometry Transformation Engine (GTE), CD-ROM access, and SPU audio into clean, object-oriented abstractions.

For comprehensive details, see [PSYQo Library](#5.1).

### Framework Overview

Applications inherit from `psyqo::Application` and manage state transitions via `psyqo::Scene`. Rendering is handled through GPU command buffers (`psyqo::Fragment`) and primitive types (`psyqo::Prim`).

Sources: [src/mips/psyqo/application.hh:36-80](), [src/mips/psyqo/scene.hh:36-97](), [src/mips/psyqo/gpu.hh:88-182]()

## OpenBIOS

OpenBIOS is an open-source MIPS R3000A BIOS implementation that replaces the proprietary, copyright-protected retail PlayStation BIOS. It provides complete system call tables (`A0`, `B0`, `C0`), exception/interrupt handlers, device drivers (CD-ROM, TTY, SIO0), and thread/event management.

For comprehensive details, see [OpenBIOS](#5.2).

### System Call Tables

OpenBIOS implements standard PlayStation kernel entry points through vector tables defined in `src/mips/openbios/kernel/handlers.c`. These tables provide essential services such as memory allocation, exception installation, and file operations.

Sources: [src/mips/openbios/kernel/handlers.c:79-111](), [src/mips/openbios/kernel/handlers.c:167-254]()

## Build Tools and Toolchain

The build environment utilizes a `mipsel-none-elf` GCC toolchain alongside standalone host utilities like `ps1-packer` for executable compression and linking scripts that target specific PlayStation memory layouts (`ps-exe.ld`, `psx-bios.ld`).

For comprehensive details, see [Build Tools and Toolchain](#5.3).

### Packer and Tooling

Host utilities such as `PCSX::PS1Packer::pack` handle binary compression using NRV2E algorithms to generate compressed executables, raw boot images, and ROM payloads.

Sources: [src/supportpsx/ps1-packer.cc:81-170](), [src/supportpsx/ps1-packer.h:37-50]()

## supportpsx Library

The host-side `supportpsx` library provides binary loaders (`BinaryLoader::load`), binary packers (`PS1Packer::pack`), a Lua-based MIPS assembler (`src/supportpsx/assembler`), ISO9660 filesystem builders, ADPCM encoders, and DCT/MDEC helper utilities exposed via Lua FFI bindings.

For comprehensive details, see [supportpsx Library](#5.4).

### Host Support Architecture

```mermaid
graph TB
    subgraph "SupportLibrary[Host Support Library Space]"
        Loader["BinaryLoader<br/>src/supportpsx/binloader.cc"]
        PackerImpl["PS1Packer<br/>src/supportpsx/ps1-packer.cc"]
        FFI["Binary FFI<br/>src/supportpsx/binffi.lua"]
    end
    
    subgraph "LuaScripting[Lua Engine Space]"
        LuaBindings["LuaSupportPSX<br/>src/supportpsx/binlua.cc"]
    end
    
    Loader --> FFI
    PackerImpl --> FFI
    FFI --> LuaBindings
```

Sources: [src/supportpsx/binloader.cc:121-155](), [src/supportpsx/ps1-packer.cc:81-170](), [src/supportpsx/binffi.lua:23-56](), [src/supportpsx/binlua.cc:125-132]()

---

# Page: PSYQo Library

# PSYQo Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cachix-install-nix-action.yml](.github/workflows/cachix-install-nix-action.yml)
- [.github/workflows/linux-aur.yml](.github/workflows/linux-aur.yml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [pcsx-redux.nix](pcsx-redux.nix)
- [src/support/coroutine.h](src/support/coroutine.h)
- [tests/pcsxrunner/cdrom.cc](tests/pcsxrunner/cdrom.cc)
- [tests/pcsxrunner/spu.cc](tests/pcsxrunner/spu.cc)

</details>



PSYQo is a modern C++ library for PlayStation 1 development, vendored via the `src/mips` Nugget submodule [pcsx-redux.nix:127-130](). It provides high-level abstractions over PlayStation hardware while maintaining performance and access to low-level features. It offers an object-oriented application framework, GPU rendering system, GTE math utilities, CD-ROM device abstraction, pad input handling, SPU audio integration, and coroutine support designed for contemporary C++ development practices.

For information about the build tools and cross-compilation toolchain used with PSYQo, see [Build Tools and Toolchain](#5.3). For details about the accompanying development environment, see [OpenBIOS](#5.2).

## Core Architecture

PSYQo follows a layered architecture that abstracts PlayStation hardware through modern C++ interfaces while providing direct hardware access when needed.

```mermaid
graph TB
    subgraph "ApplicationLayer"
        App["psyqo::Application"]
        Scene["psyqo::Scene"]
        Font["psyqo::Font"]
    end
    
    subgraph "CoreServices"
        GPU["psyqo::GPU"]
        Kernel["psyqo::Kernel"]
        SPU["psyqo::SPU"]
        CDRom["psyqo::CDRomDevice"]
    end
    
    subgraph "HardwareAbstraction"
        Primitives["Primitive System"]
        Fragments["Fragment System"]
        DMA["DMA Management"]
        GTE["GTE Utilities"]
    end
    
    subgraph "HardwareLayer"
        MIPS["MIPS R3000A + GTE"]
        VRAM["VRAM"]
        SPURAM["SPU RAM"]
        CDDrive["CD-ROM Drive"]
    end
    
    App --> GPU
    App --> Scene
    Scene --> Font
    Scene --> GPU
    
    GPU --> Primitives
    GPU --> Fragments
    GPU --> DMA
    
    Kernel --> DMA
    CDRom --> CDDrive
    
    Primitives --> VRAM
    DMA --> MIPS
    SPU --> SPURAM
```

Sources: [src/mips/psyqo/gpu.hh:80-101](), [src/mips/psyqo/kernel.hh:38-108](), [src/mips/psyqo/cdrom-device.hh:80-194](), [src/mips/psyqo/src/application.cpp:44-60]()

## Application Framework

The PSYQo application framework centers around the `psyqo::Application` base class and scene management system. Applications inherit from `Application` and implement initialization and scene creation logic.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `psyqo::Application` | Main application lifecycle | `prepare()`, `createScene()`, `run()`, `frame()` |
| `psyqo::Scene` | Individual application screens | `frame()`, `start()`, `teardown()` |
| Scene Stack | Navigation between scenes | `pushScene()`, `popScene()`, `getCurrentScene()` |

The `run()` method initializes the kernel, clears GTE registers, and enters the main loop where `frame()` and `gpu().flip()` are called continuously [src/mips/psyqo/src/application.cpp:44-60]().

Sources: [src/mips/psyqo/application.hh:36-120](), [src/mips/psyqo/src/application.cpp:62-97]()

## GPU and Rendering System

The `psyqo::GPU` class provides the primary interface for graphics rendering, managing both immediate mode and DMA-based rendering through primitives and fragments.

### GPU Core Features

The GPU class offers multiple rendering approaches and hardware control:

| Feature | Description | Code Entity |
|---------|-------------|---------------|
| Immediate Rendering | Direct primitive submission | `GPU::sendPrimitive()` |
| DMA Fragments | Asynchronous GPU command lists | `GPU::sendFragment()` |
| DMA Chaining | Linked command execution | `GPU::chain()` |
| Double Buffering | Frame flipping and parity tracking | `GPU::flip()`, `GPU::getParity()` |
| VRAM Management | VRAM uploads and clears | `GPU::uploadToVRAM()`, `GPU::clear()` |

The system uses a `c_chainThreshold` (56 words) to determine when to split DMA transfers to prevent hardware stalls [src/mips/psyqo/gpu.hh:111-112]().

### Primitive and Fragment System
PSYQo uses C++ concepts to validate primitives and fragments at compile-time.
*   **Primitives**: Low-level GPU commands like `Prim::FastFill`, `Prim::PolyG3`, or `Prim::LineF2` [src/mips/psyqo/gpu.hh:157-169]().
*   **Fragments**: Containers for multiple primitives that can be sent via DMA [src/mips/psyqo/fragments.hh:37-45]().

Sources: [src/mips/psyqo/gpu.hh:119-200](), [src/mips/psyqo/src/gpu.cpp:54-188](), [src/mips/psyqo/primitive-concept.hh:27-40]()

## Math and GTE Utilities

PSYQo provides high-performance math utilities leveraging the PlayStation's Geometry Transformation Engine (GTE) and fixed-point arithmetic.

### Fixed-Point Math
The `psyqo::FixedPoint` template class allows for configurable precision. By default, it uses 12 fractional bits (20.12 format), matching the GTE's native format [src/mips/psyqo/fixed-point.hh:69-84]().

### GTE Registers and Operations
The `psyqo::GTE` namespace provides typesafe access to coprocessor 2 registers and instructions.
*   **Registers**: Enumerated in `psyqo::GTE::Register` (e.g., `VXY0`, `OTZ`, `R11R12`) [src/mips/psyqo/gte-registers.hh:73-138]().
*   **Safety**: PSYQo manages the required `nop` cycles after GTE register writes using the `Safety::Safe` enum [src/mips/psyqo/gte-registers.hh:151-154]().
*   **Kernels**: Optimized GTE operation sequences for perspective transformation and lighting [src/mips/psyqo/gte-kernels.hh:27-50]().

Sources: [src/mips/psyqo/fixed-point.hh:112-140](), [src/mips/psyqo/gte-registers.hh:42-53](), [src/mips/psyqo/gte-registers.hh:162-195]()

## Hardware Device Abstraction

### CD-ROM Device
`psyqo::CDRomDevice` provides an asynchronous, event-driven interface to the CD-ROM drive.
*   **Actions**: Operations like `reset`, `readTOC`, and `getPlaybackLocation` are implemented as actions [src/mips/psyqo/cdrom-device.hh:90-194]().
*   **Coroutines**: Most CD-ROM operations provide `Awaiter` structs (e.g., `ReadTOCAwaiter`), allowing the use of `co_await` to suspend execution until the drive responds [src/mips/psyqo/cdrom-device.hh:125-142]().

### Advanced Pad Input
The `psyqo::AdvancedPad` class bypasses the BIOS to communicate directly with the SIO (Serial I/O) interface, supporting:
*   Standard Digital/Analog controllers.
*   Multitap adapters for up to 8 players [src/mips/psyqo/advancedpad.hh:47-81]().
*   Polling modes: `Normal` (one port per frame) or `Fast` (all ports per frame) [src/mips/psyqo/advancedpad.hh:102-103]().

Sources: [src/mips/psyqo/src/cdrom-device.cpp:38-150](), [src/mips/psyqo/advancedpad.hh:45-123](), [src/mips/psyqo/src/advancedpad.cpp:32-150]()

## Kernel Services and Coroutines

The `psyqo::Kernel` namespace manages low-level system state.

### Kernel Takeover
`Kernel::takeOverKernel()` redirects the PlayStation's exception vectors (0x80) and syscall tables (A0/B0/C0) to PSYQo's internal handlers [src/mips/psyqo/src/kernel.cpp:140-171](). This reclaims ~60kB of RAM and provides a faster, more lightweight interrupt dispatch system [src/mips/psyqo/kernel.hh:127-154]().

### Coroutine Support
The `psyqo::Coroutine<T>` type integrates with the C++20 coroutine machinery [src/support/coroutine.h:29-36](). It allows for yielding execution during long-running tasks or waiting for hardware events (like VBlank or CD-ROM IRQs) without blocking the main loop.

```mermaid
graph LR
    UserCode["User Coroutine"] -->|co_await Awaiter| Suspend["psyqo::Coroutine::Awaiter"]
    Suspend -->|Registers Event| EventBus["Event System"]
    EventBus -->|IRQ / VBlank| Resume["psyqo::Coroutine::resume()"]
    Resume --> UserCode
```

Sources: [src/mips/psyqo/kernel.hh:84-108](), [src/mips/psyqo/src/kernel.cpp:185-210](), [src/support/coroutine.h:71-100]()

## Extensions

### psyqo-paths
Provides higher-level abstractions for pathfinding and CD-ROM filesystem navigation, including a `CDRomLoader` for loading executable or data files from ISO 9660 filesystems.
Sources: [src/mips/psyqo-paths/src/cdrom-loader.cpp:1-50]()

### psyqo-lua
Integrates the Lua scripting engine into the PSYQo framework, allowing for logic to be written in Lua while leveraging PSYQo's rendering and hardware services.
Sources: [src/mips/psyqo-lua/src/lua.cpp:1-40]()

---

# Page: OpenBIOS

# OpenBIOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cachix-install-nix-action.yml](.github/workflows/cachix-install-nix-action.yml)
- [.github/workflows/linux-aur.yml](.github/workflows/linux-aur.yml)
- [.gitmodules](.gitmodules)
- [LICENSES.md](LICENSES.md)
- [Makefile](Makefile)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [pcsx-redux.nix](pcsx-redux.nix)
- [src/core/system.cc](src/core/system.cc)
- [src/support/djbhash.h](src/support/djbhash.h)
- [tests/pcsxrunner/cdrom.cc](tests/pcsxrunner/cdrom.cc)
- [tests/pcsxrunner/spu.cc](tests/pcsxrunner/spu.cc)
- [vsprojects/common.props](vsprojects/common.props)
- [vsprojects/pcsx-redux.sln](vsprojects/pcsx-redux.sln)

</details>



OpenBIOS is an open-source PlayStation 1 BIOS implementation located in the `src/mips` submodule (`nugget`), providing a complete, compatible replacement for the original Sony BIOS [src/mips/openbios/main/main.c:1](), [.gitmodules:97-99](), [pcsx-redux.nix:125-131](). It implements the full PlayStation kernel API, hardware abstraction layer, and boot process while maintaining compatibility with existing PlayStation software.

For information about using OpenBIOS in PlayStation development, see [PSYQo Library](5.1) and [Build Tools and Toolchain](5.3).

## Architecture Overview

OpenBIOS implements a layered architecture that mirrors the original PlayStation BIOS structure, providing three main system call tables and comprehensive hardware support.

**OpenBIOS System Architecture**
```mermaid
graph TB
    subgraph "Application Layer"
        Game["PlayStation Game/Application"]
        Shell["OpenBIOS Shell<br/>src/mips/openbios/shell/shell.c"]
    end
    
    subgraph "System Call Interface"
        A0Handler["romA0table<br/>Main System Functions"]
        B0Handler["B0table<br/>Kernel Functions"] 
        C0Handler["C0table<br/>Low-level System"]
    end
    
    subgraph "Core Kernel Services"
        ExceptionHandler["exceptionHandler<br/>src/mips/openbios/kernel/vectors.s"]
        ThreadMgr["Thread Management<br/>src/mips/openbios/kernel/threads.c"]
        EventMgr["Event System<br/>src/mips/openbios/kernel/events.c"]
        MemMgr["Memory Management<br/>src/mips/openbios/kernel/alloc.c"]
    end
    
    subgraph "Hardware Abstraction"
        CDRom["CD-ROM Subsystem<br/>src/mips/openbios/cdrom/statemachine.c"]
        GPU["GPU Interface<br/>src/mips/openbios/gpu/gpu.c"]
        SIO["Serial I/O<br/>src/mips/openbios/sio0/driver.c"]
        FileIO["File System<br/>src/mips/openbios/fileio/fileio.c"]
    end
    
    subgraph "Hardware Layer"
        MIPS["MIPS R3000A CPU"]
        Memory["2MB/8MB RAM"]
        HWRegs["Hardware Registers<br/>IREG/IMASK/GPU_STATUS"]
    end

    Game --> A0Handler
    Game --> B0Handler
    Shell --> A0Handler
    Shell --> B0Handler
    
    A0Handler --> ExceptionHandler
    B0Handler --> ThreadMgr
    B0Handler --> EventMgr
    C0Handler --> MemMgr
    
    ThreadMgr --> CDRom
    EventMgr --> GPU
    MemMgr --> SIO
    FileIO --> SIO
    
    CDRom --> HWRegs
    GPU --> HWRegs
    SIO --> HWRegs
    
    HWRegs --> MIPS
    HWRegs --> Memory
```

Sources: [src/mips/openbios/kernel/handlers.c:79-111](), [src/mips/openbios/kernel/vectors.s:53-234](), [src/mips/openbios/main/main.c:72-99](), [.gitmodules:97-99]()

## System Call Tables and API

OpenBIOS implements the complete PlayStation BIOS API through three main system call tables (`0xa0`, `0xb0`, `0xc0`) that provide different levels of system access [src/mips/openbios/kernel/handlers.c:167-254]().

**System Call Table Structure**
```mermaid
graph LR
    subgraph "A0 Table (0xa0)"
        A0_33["0x33: user_malloc"]
        A0_34["0x34: user_free"] 
        A0_3f["0x3f: psxprintf"]
        A0_44["0x44: flushCache"]
        A0_78["0x78: cdromSeekL"]
        A0_95["0x95: cdromInnerInit"]
    end
    
    subgraph "B0 Table (0xb0)"
        B0_00["0x00: kern_malloc"]
        B0_01["0x01: kern_free"]
        B0_07["0x07: deliverEvent"]
        B0_08["0x08: openEvent"]
        B0_12["0x12: initPad"]
        B0_32["0x32: psxopen"]
    end
    
    subgraph "C0 Table (0xc0)"
        C0_00["0x00: enqueueRCntIrqs"]
        C0_01["0x01: enqueueSyscallHandler"]
        C0_07["0x07: installExceptionHandler"]
        C0_08["0x08: kernInitheap"]
        C0_12["0x12: setupFileIO"]
    end

    A0_33 --> MemAlloc["Memory Allocation"]
    B0_00 --> KernMem["Kernel Memory"]
    B0_07 --> Events["Event System"]
    C0_07 --> Exceptions["Exception Handling"]
```

Sources: [src/mips/openbios/kernel/handlers.c:167-254](), [src/mips/common/syscalls/syscalls.h:59-254]()

### A0 Table Functions

The `romA0table` provides the main user-level system functions including memory management, string operations, file I/O, and hardware access [src/mips/openbios/kernel/handlers.c:167-216]().

| Function | Address | Description |
|----------|---------|-------------|
| `user_malloc` | 0xa0:0x33 | User memory allocation [src/mips/openbios/kernel/handlers.c:180]() |
| `user_free` | 0xa0:0x34 | User memory deallocation [src/mips/openbios/kernel/handlers.c:181]() |
| `psxprintf` | 0xa0:0x3f | Formatted output [src/mips/openbios/kernel/handlers.c:183]() |
| `flushCache` | 0xa0:0x44 | CPU cache management [src/mips/openbios/kernel/handlers.c:184]() |
| `GPU_dw` | 0xa0:0x46 | GPU data write [src/mips/openbios/kernel/handlers.c:186]() |
| `initCDRom` | 0xa0:0x54 | CD-ROM initialization [src/mips/openbios/kernel/handlers.c:190]() |

Sources: [src/mips/openbios/kernel/handlers.c:167-216]()

### B0 Table Functions

The `B0table` provides kernel-level functions for thread management, events, timers, and low-level I/O operations [src/mips/openbios/kernel/handlers.c:218-243]().

| Function | Address | Description |
|----------|---------|-------------|
| `kern_malloc` | 0xb0:0x00 | Kernel memory allocation [src/mips/openbios/kernel/handlers.c:218]() |
| `deliverEvent` | 0xb0:0x07 | Event delivery [src/mips/openbios/kernel/handlers.c:225]() |
| `openEvent` | 0xb0:0x08 | Event creation [src/mips/openbios/kernel/handlers.c:226]() |
| `initPad` | 0xb0:0x12 | Controller initialization [src/mips/openbios/kernel/handlers.c:236]() |
| `psxopen` | 0xb0:0x32 | File open operation [src/mips/openbios/kernel/handlers.c:240]() |

Sources: [src/mips/openbios/kernel/handlers.c:218-243]()

### C0 Table Functions

The `C0table` provides low-level system functions for interrupt handling, exception management, and hardware control [src/mips/openbios/kernel/handlers.c:245-254]().

| Function | Address | Description |
|----------|---------|-------------|
| `enqueueRCntIrqs` | 0xc0:0x00 | Timer interrupt setup [src/mips/openbios/kernel/handlers.c:245]() |
| `installExceptionHandler` | 0xc0:0x07 | Exception handler installation [src/mips/openbios/kernel/handlers.c:248]() |
| `kernInitheap` | 0xc0:0x08 | Kernel heap initialization [src/mips/openbios/kernel/handlers.c:249]() |
| `setupFileIO` | 0xc0:0x12 | File system initialization [src/mips/openbios/kernel/handlers.c:254]() |

Sources: [src/mips/openbios/kernel/handlers.c:245-254]()

## Boot Process and Initialization

OpenBIOS follows a structured boot sequence that initializes hardware, sets up the kernel, and launches PlayStation software [src/mips/openbios/main/main.c:72-99]().

**OpenBIOS Boot Sequence**
```mermaid
sequenceDiagram
    participant HW as "Hardware Reset"
    participant Boot as "boot()<br/>src/mips/openbios/main/main.c"
    participant Kernel as "kernelSetup()<br/>src/mips/openbios/kernel/handlers.c"
    participant Shell as "startShell()<br/>src/mips/openbios/shell/shell.c"
    participant Game as "gameMainThunk()"

    HW->>Boot: System Reset
    Boot->>Boot: copyDataAndInitializeBSS()
    Boot->>Boot: copyA0table()
    Boot->>Boot: installKernelHandlers()
    Boot->>Boot: syscall_installExceptionHandler()
    
    Boot->>Kernel: syscall_kernInitheap()
    Kernel->>Kernel: initHandlersArray(4)
    Kernel->>Kernel: syscall_enqueueSyscallHandler(0)
    Kernel->>Kernel: initEvents()
    Kernel->>Kernel: initThreads()
    
    Boot->>Shell: startShell(7)
    Boot->>Boot: initCDRom()
    Boot->>Boot: Load SYSTEM.CNF
    Boot->>Boot: loadExe()
    Boot->>Game: exec()
```

Sources: [src/mips/openbios/main/main.c:72-99](), [src/mips/openbios/kernel/handlers.c:79-83]()

### Boot Configuration

The boot process can be configured through build-time options and runtime detection:

- `OPENBIOS_BOOT_MODE_NO_SHELL`: Skip shell and boot directly [src/mips/openbios/Makefile:128]()
- `OPENBIOS_BOOT_MODE_NO_CDROM`: Skip CD-ROM initialization [src/mips/openbios/Makefile:130]()
- `OPENBIOS_BOARD_SYS573`: System 573 arcade board support [src/mips/openbios/Makefile:100]()
- `OPENBIOS_SHOW_SPLASH_SCREEN`: Display boot splash [src/mips/openbios/Makefile:134]()
- `OPENBIOS_INSTALL_TTY_CONSOLE`: Enable TTY console [src/mips/openbios/Makefile:138]()

Sources: [src/mips/openbios/Makefile:99-140](), [src/mips/openbios/main/main.c:57-70]()

## Core Components

OpenBIOS is organized into distinct subsystems that provide specific functionality areas of the PlayStation BIOS.

**Component Architecture**
```mermaid
graph TB
    subgraph "Kernel Services"
        Handlers["handlers/<br/>IRQ & Syscall Management"]
        Events["kernel/events.c<br/>Event System Implementation"]
        Threads["kernel/threads.c<br/>Thread Scheduling & Context Switch"]
        Memory["kernel/alloc.c<br/>Memory Pool Management"]
    end
    
    subgraph "Hardware Drivers"
        CDROM["cdrom/<br/>CD-ROM Driver & File System"]
        GPU["gpu/gpu.c<br/>Graphics Interface & VRAM Access"]
        SIO["sio0/<br/>Serial I/O Controllers & Cards"]
        TTY["tty/tty.c<br/>Terminal Device Driver"]
    end
    
    subgraph "File Systems"
        FileIO["fileio/<br/>File I/O Abstraction"]
        Device["card/device.c<br/>Device Driver Framework"]
        Filesystem["cdrom/filesystem.c<br/>ISO9660 Implementation"]
    end
    
    subgraph "Utilities"
        Charset["charset/sjis.c<br/>SJIS Character Conversion"]
        Shell["shell/shell.c<br/>Interactive Command Shell"]
        Patches["patches/<br/>Game Compatibility Patches"]
    end

    Handlers --> Events
    Events --> Threads
    Threads --> Memory
    
    CDROM --> Filesystem
    SIO --> Device
    FileIO --> Device
    
    Shell --> FileIO
    Patches --> Handlers
```

Sources: [src/mips/openbios/Makefile:7-50]()

### Exception and Interrupt Handling

The exception system provides comprehensive interrupt and exception processing through a priority-based handler system [src/mips/openbios/kernel/vectors.s:53-234]().

Key components:
- `exceptionHandler`: Main exception entry point in assembly [src/mips/openbios/kernel/vectors.s:53]()
- `exceptionVector`: Exception vector at address `0x80` [src/mips/openbios/kernel/handlers.c:113]()
- `g_exceptionStackPtr`: Dedicated exception stack [src/mips/openbios/kernel/handlers.c:118]()
- `g_exceptionJmpBufPtr`: Exception recovery mechanism [src/mips/openbios/kernel/handlers.c:120]()

The handler supports four patch slots (`exceptionHandlerPatchSlot1-4`) for game-specific modifications and early interrupt processing [src/mips/openbios/kernel/vectors.s:94-113]().

Sources: [src/mips/openbios/kernel/vectors.s:53-234](), [src/mips/openbios/kernel/handlers.c:113-138]()

### CD-ROM Subsystem

The CD-ROM implementation provides complete ISO9660 file system support and audio playback:

- `cdromRead()`: Sector reading with DMA initiation [src/mips/openbios/cdrom/statemachine.c:107]()
- `cdromSeekL()`: Logical sector positioning [src/mips/openbios/cdrom/statemachine.c:77]()
- `cdromSetMode()`: Configures CD-ROM operation mode [src/mips/openbios/cdrom/statemachine.c:133]()
- `initiateDMA()`: Handles hardware DMA setup for CD data [src/mips/openbios/cdrom/statemachine.c:160]()

Sources: [src/mips/openbios/cdrom/statemachine.c:27-182](), [src/mips/openbios/kernel/handlers.c:189-205]()

### Memory Management and Device Drivers

OpenBIOS provides separate memory management for user and kernel space and a robust device driver framework for memory cards and controllers:

- **Memory Allocation**: `user_malloc` [src/mips/openbios/kernel/handlers.c:180]() and `kern_malloc` [src/mips/openbios/kernel/handlers.c:218]() provide heap management.
- **Memory Card Driver**: Implements file operations like `dev_bu_open` [src/mips/openbios/card/device.c:104]() and `dev_bu_close` [src/mips/openbios/card/device.c:186](). It handles sector-level access via `mcReadHandler` [src/mips/openbios/sio0/card.c:90]() and `mcWriteHandler` [src/mips/openbios/sio0/card.c:169]().
- **Pad (Controller) Driver**: Managed via `readPad` [src/mips/openbios/sio0/driver.c:105](), which performs serial exchange with the hardware SIO0 controller [src/mips/openbios/sio0/driver.c:110]().

Sources: [src/mips/openbios/card/device.c:104-184](), [src/mips/openbios/sio0/driver.c:105-207](), [src/mips/openbios/sio0/card.c:90-226]()

## Build System and Deployment

PCSX-Redux builds OpenBIOS using the MIPS cross-toolchain integrated into its Makefile and Nix flake configurations [.gitmodules:97-99](), [pcsx-redux.nix:124-192](), [flake.nix:29-40]().

### Build Targets and Configuration

The build system supports multiple board configurations and deployment scenarios:

| Target | Description | Boot Mode |
|--------|-------------|-----------|
| `psx` | Standard PlayStation 1 | ROM/Cart [src/mips/openbios/Makefile:106]() |
| `system573` | Konami System 573 arcade | ROM only [src/mips/openbios/Makefile:102]() |

Build options:
- `BOOT=rom`: Build as BIOS ROM image [src/mips/openbios/Makefile:106]()
- `BOOT=cart`: Build as cartridge/cheat device [src/mips/openbios/Makefile:110]()
- `FASTBOOT=1`: Skip shell initialization [src/mips/openbios/Makefile:127]()
- `EMBED_PSEXE`: Embed PlayStation executable [src/mips/openbios/Makefile:119]()

Sources: [src/mips/openbios/Makefile:1-141](), [pcsx-redux.nix:124-192]()

### Linker Scripts

Different deployment scenarios use specific linker scripts:

- `psx-bios.ld`: Standard BIOS ROM layout [src/mips/openbios/psx-bios.ld:1]()
- `psx-bios-as-cart.ld`: Cartridge deployment layout [src/mips/openbios/Makefile:111]()

The memory layout defines segments for kernel vectors (`kseg0i`), main kernel code (`kseg0`), and the BIOS ROM itself (`rom`) at `0xbfc00000` [src/mips/openbios/psx-bios.ld:32-39](). PCSX-Redux loads the resulting `openbios.bin` binary at startup when `-bios src/mips/openbios/openbios.bin` is specified or by default [tests/pcsxrunner/spu.cc:29](), [tests/pcsxrunner/cdrom.cc:24]().

Sources: [src/mips/openbios/Makefile:106-111](), [src/mips/openbios/psx-bios.ld:32-86](), [tests/pcsxrunner/spu.cc:28-31]()

---

# Page: Build Tools and Toolchain

# Build Tools and Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/install-brew-dependencies.sh](.github/scripts/install-brew-dependencies.sh)
- [.github/workflows/build-image.yml](.github/workflows/build-image.yml)
- [hardware/README.md](hardware/README.md)
- [mips.ps1](mips.ps1)
- [src/lua/glffi.cc](src/lua/glffi.cc)
- [src/lua/zlibffi.cc](src/lua/zlibffi.cc)
- [src/support/cpu-features.cc](src/support/cpu-features.cc)
- [src/support/cpu-features.h](src/support/cpu-features.h)
- [src/supportpsx/binffi.lua](src/supportpsx/binffi.lua)
- [src/supportpsx/binloader.cc](src/supportpsx/binloader.cc)
- [src/supportpsx/binloader.h](src/supportpsx/binloader.h)
- [src/supportpsx/binlua.cc](src/supportpsx/binlua.cc)
- [src/supportpsx/dct.cc](src/supportpsx/dct.cc)
- [src/supportpsx/dct.h](src/supportpsx/dct.h)
- [src/supportpsx/memory.h](src/supportpsx/memory.h)
- [src/supportpsx/midi-converter.h](src/supportpsx/midi-converter.h)
- [src/supportpsx/ps1-packer.cc](src/supportpsx/ps1-packer.cc)
- [src/supportpsx/ps1-packer.h](src/supportpsx/ps1-packer.h)
- [tests/dct-pack.cc](tests/dct-pack.cc)
- [third_party/flags.h](third_party/flags.h)
- [tools/.clang-format](tools/.clang-format)
- [tools/.editorconfig](tools/.editorconfig)
- [tools/README.md](tools/README.md)
- [tools/authoring/authoring.cc](tools/authoring/authoring.cc)
- [tools/build/Dockerfile](tools/build/Dockerfile)
- [tools/exe2iso/README.md](tools/exe2iso/README.md)
- [tools/exe2iso/exe2iso.cc](tools/exe2iso/exe2iso.cc)
- [tools/mdec/mdec.cc](tools/mdec/mdec.cc)
- [tools/mdec/xmake.lua](tools/mdec/xmake.lua)
- [tools/midi2psm/midi2psm.cc](tools/midi2psm/midi2psm.cc)
- [tools/midi2spd/TODO.md](tools/midi2spd/TODO.md)
- [tools/midi2spd/midi2spd.cc](tools/midi2spd/midi2spd.cc)
- [tools/modconv/modconv.cc](tools/modconv/modconv.cc)
- [tools/ps1-packer/ps1-packer.cc](tools/ps1-packer/ps1-packer.cc)
- [vsprojects/authoring/authoring.vcxproj](vsprojects/authoring/authoring.vcxproj)
- [vsprojects/exe2iso/exe2iso.vcxproj](vsprojects/exe2iso/exe2iso.vcxproj)
- [vsprojects/exe2iso/exe2iso.vcxproj.filters](vsprojects/exe2iso/exe2iso.vcxproj.filters)
- [vsprojects/mdec/mdec.vcxproj](vsprojects/mdec/mdec.vcxproj)
- [vsprojects/mdec/mdec.vcxproj.filters](vsprojects/mdec/mdec.vcxproj.filters)
- [vsprojects/ps1-packer/ps1-packer.vcxproj](vsprojects/ps1-packer/ps1-packer.vcxproj)
- [vsprojects/ps1-packer/ps1-packer.vcxproj.filters](vsprojects/ps1-packer/ps1-packer.vcxproj.filters)
- [vsprojects/psyq-obj-parser/psyq-obj-parser.vcxproj](vsprojects/psyq-obj-parser/psyq-obj-parser.vcxproj)
- [vsprojects/psyq-obj-parser/psyq-obj-parser.vcxproj.filters](vsprojects/psyq-obj-parser/psyq-obj-parser.vcxproj.filters)
- [vsprojects/supportpsx/supportpsx.vcxproj](vsprojects/supportpsx/supportpsx.vcxproj)
- [vsprojects/supportpsx/supportpsx.vcxproj.filters](vsprojects/supportpsx/supportpsx.vcxproj.filters)

</details>



This document covers the build tools, cross-compilation toolchain, and standalone utility executables used for PlayStation 1 development within the PCSX-Redux ecosystem. It explains the MIPS cross-compiler setup, PowerShell script helpers (`mips.ps1`), Docker build environments, linker scripts, and specialized utility executables like `ps1-packer`, `modconv`, `midi2psm`, `mdec`, and binary format converters.

## MIPS Cross-Compilation Toolchain

The PlayStation 1 uses a MIPS R3000A processor, requiring cross-compilation from host development machines. The toolchain supports automated distribution via PowerShell on Windows and Docker/Linux build containers.

### PowerShell Toolchain Management (`mips.ps1`)

On Windows environments, the `mips.ps1` script manages downloading, installing, and switching between prebuilt MIPS toolchain versions [mips.ps1:63-73](). It queries a remote index file [mips.ps1:75-79](), sorts version numbers [mips.ps1:81-90](), and installs version-specific toolchain archives into local directories using `Invoke-WebRequest` and `Expand-Archive` [mips.ps1:166-186]().

### Dockerized Build Environments

For Linux and continuous integration pipelines, `tools/build/Dockerfile` defines the container image (`ghcr.io/grumpycoders/pcsx-redux-build`) that builds the `mipsel-none-elf` GCC toolchain from source during the initial stage using `tools/linux-mips/spawn-compiler.sh` [tools/build/Dockerfile:1-32](). It also compiles SDL3 [tools/build/Dockerfile:37-62]() and packages support tools and AppImage utilities [tools/build/Dockerfile:119-144]().

```mermaid
flowchart TD
    subgraph "Docker Build Pipeline"
        A["tools/build/Dockerfile"] --> B["Stage 1: toolchain"]
        B -->|spawn-compiler.sh| C["mipsel-none-elf GCC"]
        A --> D["Stage 2: sdl"]
        D -->|CMake / Ninja| E["SDL3 Library"]
        C --> F["Final Image Base"]
        E --> F
        F --> G["ghcr.io/grumpycoders/pcsx-redux-build"]
    end
```
Sources: [tools/build/Dockerfile:1-173](), [mips.ps1:1-186]()

### Compiler Architecture Flags

The PlayStation 1's specific MIPS architecture requirements are defined through comprehensive compiler flags to ensure generated code is compatible with the R3000A:

| Flag | Purpose |
|------|---------|
| `-march=mips1` | Target the MIPS I instruction set. |
| `-mabi=32` | Use the 32-bit Application Binary Interface. |
| `-EL` | Little-endian mode. |
| `-fno-pic` | Disable Position Independent Code (not supported by PS1 BIOS loader). |
| `-mno-abicalls` | Disable SVR4-style position-independent code calls. |
| `-mfp32` | Use 32-bit floating point registers (though PS1 has no FPU). |
| `-mno-llsc` | Disable Load-Linked/Store-Conditional instructions. |
| `-ffreestanding` | Assert that the program may not begin at `main`. |

These architecture flags are defined in `src/mips/common.mk`.

Sources: [src/mips/common.mk:1-45]()

## Build System Architecture & Linker Scripts

The build system supports multiple executable formats and build configurations through a unified makefile infrastructure and linker scripts.

### Build Target Logic

The makefile implements conditional build logic based on target types:
- **Library builds**: Generate `.a` archive files using `gcc-ar` [src/mips/common.mk:85-86]().
- **Executable builds**: Create binary files with overlays if specified [src/mips/common.mk:70-71]().
- **Overlay support**: Uses `objcopy` to extract specific sections into separate binary files [src/mips/common.mk:73-74]().

### OpenBIOS Linker Map

Specialized linker scripts (such as `psx-bios.ld`) define memory layouts across segments like `kseg0i` (kernel vectors/syscall tables), main user RAM (`0x80010000`), BIOS ROM execution areas (`0xbfc00000`), and the scratchpad data cache (`0x1f800000`).

Sources: [src/mips/common.mk:23-87]()

## Standalone Development and Conversion Tools

The PCSX-Redux toolchain includes several host-side utilities located under `tools/` and `src/supportpsx/` to process PlayStation binaries, audio assets, and media streams.

### PS1-Packer (Executable Compressor)

`ps1-packer` is a high-performance compressor for PlayStation executables implemented via `PCSX::PS1Packer::pack` [src/supportpsx/ps1-packer.cc:81-82]() and invoked through `main` [tools/ps1-packer/ps1-packer.cc:28-35](). It uses the UCL NRV2E compression algorithm (`ucl_nrv2e_99_compress`) [src/supportpsx/ps1-packer.cc:97-98]() and prepends a position-independent MIPS decompressor stub [src/supportpsx/ps1-packer.cc:138-169]().

```mermaid
flowchart TD
    subgraph "Code-Entity Space: ps1-packer Workflow"
        A["PosixFile input.ps-exe"] -->|BinaryLoader::load| B["Mem4G memory"]
        B -->|SubFile range| C["PCSX::PS1Packer::pack"]
        C -->|ucl_nrv2e_99_compress| D["Compressed Byte Stream"]
        D -->|n2e_d::code stub| E["PosixFile output"]
    end
```
Sources: [src/supportpsx/ps1-packer.cc:81-182](), [tools/ps1-packer/ps1-packer.cc:28-127]()

### Modconv (MOD Music Converter)

`modconv` converts standard ProTracker MOD files into formats suitable for the `modplayer` library [tools/modconv/modconv.cc:1-50](). It parses `ModFile` structures via `BinStruct` [tools/modconv/modconv.cc:34-56](), computes sample loop layouts (`computeLayout`) [tools/modconv/modconv.cc:90-122](), handles unrolling to align with SPU 28-sample ADPCM block boundaries, and encodes audio chunks.

Sources: [tools/modconv/modconv.cc:1-141]()

### Midi2psm and Midi2spd (MIDI/SF2 Converters)

`midi2psm` and `midi2spd` parse standard MIDI files (`MidiFile`) [src/supportpsx/midi-converter.h:104-114]() along with SoundFont 2 (`TSF`) assets to extract regions, encode SPU samples into 4-bit ADPCM (`SpuSample`) [src/supportpsx/midi-converter.h:116-126](), and emit PSM event streams [tools/midi2psm/midi2psm.cc:83-115]() or Sony-compatible VAB/VAG audio banks.

Sources: [src/supportpsx/midi-converter.h:1-168](), [tools/midi2psm/midi2psm.cc:1-138]()

### MDEC Tooling (`mdec`)

The `mdec` utility provides command-line tooling for the PlayStation Macroblock Decoder (`tools/mdec/mdec.cc:20-45]()):
- **Commands**: `rawencode`, `bsencode`, `rawdecode` [tools/mdec/mdec.cc:40-44]().
- **Data structures**: Operates on zigzag scan tables (`c_zscan`), inverse scale matrices (`c_standardScale`), and DCT basis coefficients (`PCSX::DCT::Basis`) [tools/mdec/mdec.cc:71-106]() using `stb_image` for image I/O [tools/mdec/mdec.cc:63-66]().

Sources: [tools/mdec/mdec.cc:1-150]()

### Additional Binaries and Format Converters

Other standalone utilities provided in the toolchain include:
- `exe2elf`, `exe2iso`, `exe2exe`: Converters for transforming between PlayStation executable formats, disc images, and ELF binaries.
- `psyq-obj-parser`: Parses legacy PSYQ object files and symbol tables.
- `authoring`: Asset authoring tool for disc building and sector formatting.
- Splash Generator: Generates boot splash screens and resources.

Sources: [tools/README.md:1-16]()

---

# Page: supportpsx Library

# supportpsx Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/filter-support/LICENSE-filtered](.github/filter-support/LICENSE-filtered)
- [.github/filter-support/README-filtered.md](.github/filter-support/README-filtered.md)
- [.github/filter-support/close.yml](.github/filter-support/close.yml)
- [.github/filter-support/filter.sh](.github/filter-support/filter.sh)
- [src/cdrom/iso9660-reader.cc](src/cdrom/iso9660-reader.cc)
- [src/cdrom/iso9660-reader.h](src/cdrom/iso9660-reader.h)
- [src/core/isoffi.lua](src/core/isoffi.lua)
- [src/core/luaiso.cc](src/core/luaiso.cc)
- [src/gui/widgets/isobrowser.cc](src/gui/widgets/isobrowser.cc)
- [src/gui/widgets/isobrowser.h](src/gui/widgets/isobrowser.h)
- [src/support/xmake.lua](src/support/xmake.lua)
- [src/supportpsx/README.md](src/supportpsx/README.md)
- [src/supportpsx/adpcm.cc](src/supportpsx/adpcm.cc)
- [src/supportpsx/adpcm.h](src/supportpsx/adpcm.h)
- [src/supportpsx/adpcmffi.lua](src/supportpsx/adpcmffi.lua)
- [src/supportpsx/adpcmlua.cc](src/supportpsx/adpcmlua.cc)
- [src/supportpsx/adpcmlua.h](src/supportpsx/adpcmlua.h)
- [src/supportpsx/assembler/assembler.lua](src/supportpsx/assembler/assembler.lua)
- [src/supportpsx/assembler/extra.lua](src/supportpsx/assembler/extra.lua)
- [src/supportpsx/assembler/pseudo.lua](src/supportpsx/assembler/pseudo.lua)
- [src/supportpsx/binffi.lua](src/supportpsx/binffi.lua)
- [src/supportpsx/binloader.cc](src/supportpsx/binloader.cc)
- [src/supportpsx/binloader.h](src/supportpsx/binloader.h)
- [src/supportpsx/binlua.cc](src/supportpsx/binlua.cc)
- [src/supportpsx/iso9660-builder.cc](src/supportpsx/iso9660-builder.cc)
- [src/supportpsx/iso9660-builder.h](src/supportpsx/iso9660-builder.h)
- [src/supportpsx/iso9660-dirtree.h](src/supportpsx/iso9660-dirtree.h)
- [src/supportpsx/memory.h](src/supportpsx/memory.h)
- [src/supportpsx/ps1-packer.cc](src/supportpsx/ps1-packer.cc)
- [src/supportpsx/ps1-packer.h](src/supportpsx/ps1-packer.h)
- [src/supportpsx/xmake.lua](src/supportpsx/xmake.lua)
- [tests/lua/adpcm.lua](tests/lua/adpcm.lua)
- [tests/lua/file.lua](tests/lua/file.lua)
- [tests/lua/isobuilder.lua](tests/lua/isobuilder.lua)
- [tools/authoring/authoring.cc](tools/authoring/authoring.cc)
- [tools/ps1-packer/ps1-packer.cc](tools/ps1-packer/ps1-packer.cc)
- [tools/ps1-packer/xmake.lua](tools/ps1-packer/xmake.lua)
- [vsprojects/supportpsx/supportpsx.vcxproj](vsprojects/supportpsx/supportpsx.vcxproj)
- [vsprojects/supportpsx/supportpsx.vcxproj.filters](vsprojects/supportpsx/supportpsx.vcxproj.filters)

</details>



The `supportpsx` library provides host-side utility modules for PlayStation 1 development, asset packaging, and disc image generation within PCSX-Redux. It includes binary loaders and packers (`src/supportpsx/ps1-packer.cc` [src/supportpsx/ps1-packer.cc:1](), `src/supportpsx/binloader.cc`), a Lua-based MIPS assembler (`src/supportpsx/assembler/assembler.lua` [src/supportpsx/assembler/assembler.lua:1]()), an advanced ISO9660 file system builder (`src/supportpsx/iso9660-builder.cc` [src/supportpsx/iso9660-builder.cc:1]()), an ADPCM audio encoder (`src/supportpsx/adpcm.cc` [src/supportpsx/adpcm.cc:1]()), and Lua FFI bridge bindings that expose these capabilities to Lua scripts and UI tools [src/supportpsx/binffi.lua:1](), [src/core/isoffi.lua:1]().

---

## Binary Loaders and Packers

The binary loading and packing system supports parsing various executable formats (PS-EXE, ELF, CPE, PSF) and compressing payloads using the UCL (NRV2E) algorithm for self-extracting runtimes.

```mermaid
graph TB
    Input["InputBinaryFile"] --> BinaryLoader["PCSX::BinaryLoader::load<br/>src/supportpsx/binloader.cc"]
    BinaryLoader --> Memory["PCSX::Mem4G<br/>Memory Image"]
    Memory --> PS1Packer["PCSX::PS1Packer::pack<br/>src/supportpsx/ps1-packer.cc"]
    PS1Packer --> Compressor["ucl_nrv2e_99_compress<br/>ucl/ucl.h"]
    Compressor --> Stub["Decompression Stub<br/>n2e_d::code"]
    Stub --> Output["Compressed Output<br/>PS-EXE / RAW / ROM"]
```

**Key Components & Data Flow:**
- **`PCSX::BinaryLoader`**: Parses input files and populates a 4GB virtual memory address space (`Mem4G`), extracting entry points (`pc`), stack pointers (`sp`), and global pointers (`gp`) into a `BinaryLoaderInfo` structure [src/supportpsx/binffi.lua:29-34]().
- **`PCSX::PS1Packer`**: Compresses raw memory payloads using `ucl_nrv2e_99_compress` [src/supportpsx/ps1-packer.cc:97]() and prepends a position-independent MIPS decompression stub (`n2e_d::code`) [src/supportpsx/ps1-packer.cc:174]().
- **Options**: Supports raw binary outputs, counter-booty payloads (`booty`), cheat-cart ROM images (`rom`), and CPE conversions (`cpe`) via `PS1PackerOptions` [src/supportpsx/binffi.lua:36-46]().

Sources: [src/supportpsx/ps1-packer.cc:81-182](), [src/supportpsx/binffi.lua:25-95](), [tools/ps1-packer/ps1-packer.cc:28-115]()

---

## Lua-Based MIPS Assembler

The Lua-based MIPS assembler (`src/supportpsx/assembler/assembler.lua` [src/supportpsx/assembler/assembler.lua:1]()) allows dynamic assembly of MIPS R3000A machine code directly from Lua scripts or debugging utilities.

```mermaid
graph TB
    LuaScript["Lua Assembler Script<br/>assembler.lua"] --> Parser["parseOneString<br/>String Tokenizer"]
    Parser --> Checks["Internals.checks<br/>imm26, bimm16, imm16"]
    Checks --> Compile["compileOne<br/>Register & Label Resolution"]
    Compile --> MachineCode["Raw 32-bit MIPS Opcode"]
```

**Implementation Details:**
- **Instruction Validation**: The `PCSX.Assembler.Internals.checks` table validates immediates, branch offsets, jump ranges (`imm26`), and register bit-shifts [src/supportpsx/assembler/assembler.lua:29-71]().
- **Symbol Resolution**: `compileOne` resolves symbolic labels to absolute memory addresses, calculating relative offsets for branch instructions (`bimm16`) and upper/lower immediate splits (`hi16`, `lo16`) [src/supportpsx/assembler/assembler.lua:74-135]().

Sources: [src/supportpsx/assembler/assembler.lua:23-164]()

---

## ISO9660 Builder and Directory Tree

The ISO9660 builder generates standard-compliant PlayStation disc images with precise sector layouts, license sector injection, and high-level directory hierarchies (`src/supportpsx/iso9660-builder.cc` [src/supportpsx/iso9660-builder.cc:1]()).

```mermaid
graph TB
    Builder["PCSX::ISO9660Builder<br/>src/supportpsx/iso9660-builder.cc"] --> License["writeLicense<br/>EDC/ECC Sector Generation"]
    Builder --> DirTree["IsoDirTree Hierarchy<br/>hlCreateRoot / hlCreateFile"]
    DirTree --> Layout["Layout & Sector Assignment<br/>dirTreeSetAnchorLBA"]
    Layout --> OutputWriter["writeSectorAt<br/>M2_FORM1 / M2_FORM2 / RAW"]
    OutputWriter --> CDRIso["CDRIso / ISO9660Reader<br/>cdrom/iso9660-reader.cc"]
```

**Key Classes and Functions:**
- **`PCSX::ISO9660Builder`**: Manages volume descriptors (PVD), license sector formatting [src/supportpsx/iso9660-builder.cc:38-64](), and raw sector output with automatic EDC/ECC computation (`compute_edcecc`) [src/supportpsx/iso9660-builder.cc:97]().
- **`IsoDirTree`**: Represents files and directories within the generated filesystem, supporting attribute flags, XA attributes, and sector anchoring (`dirTreeSetAnchorLBA`) [src/core/isoffi.lua:101-128]().
- **`ISO9660Reader`**: Inspects and reads back files and directory entries from generated or physical ISO images (`src/cdrom/iso9660-reader.cc`) [src/cdrom/iso9660-reader.h:33-58]().

Sources: [src/supportpsx/iso9660-builder.cc:38-121](), [src/cdrom/iso9660-reader.h:33-58](), [tests/lua/isobuilder.lua:36-121]()

---

## ADPCM Encoder and Audio Utilities

The ADPCM encoder (`src/supportpsx/adpcm.cc` [src/supportpsx/adpcm.cc:1]()) implements Sony's ADPCM compression algorithm used for PlayStation sound banks (VAG files) and CD-XA audio streams.

**Core Processing Steps:**
1. **Sample Conversion**: `convertToDoubles` clamps input 16-bit PCM samples to prevent overflow during shift calculations [src/supportpsx/adpcm.cc:68-78]().
2. **Filter & Shift Selection**: `findFilterAndShift` evaluates the 5 PlayStation ADPCM filter coefficients against historical samples to minimize quantization error [src/supportpsx/adpcm.cc:80-136]().
3. **Quantization**: `convert` packs compressed 4-bit or 8-bit ADPCM nibbles into blocks with corresponding shift and filter headers [src/supportpsx/adpcm.cc:138-155]().

Sources: [src/supportpsx/adpcm.cc:33-161]()

---

## Lua FFI Bindings

The `supportpsx` subsystems are exposed to Lua through FFI binding definitions (`binffi.lua` [src/supportpsx/binffi.lua:1](), `adpcmffi.lua`, `isoffi.lua` [src/core/isoffi.lua:1]()).

```mermaid
graph TB
    LuaRuntime["Lua Script / Console"] --> FFI["LuaJIT FFI cdef"]
    FFI --> BinFFI["binffi.lua<br/>BinaryLoader / PS1Packer"]
    FFI --> IsoFFI["isoffi.lua<br/>ISO9660Builder / IsoDirTree"]
    FFI --> AdpcmFFI["adpcmffi.lua<br/>ADPCM Encoder"]
    BinFFI --> CppCore["C++ Implementation Libraries"]
    IsoFFI --> CppCore
    AdpcmFFI --> CppCore
```

- **`PCSX.Binary`**: Wraps binary loading, packaging, and custom executable creation (`createExe`, `createCpe`) [src/supportpsx/binffi.lua:58-146]().
- **`ISO9660Builder` / `IsoDirTree` FFI**: Exposes high-level directory tree creation, PVD metadata configuration, and sector manipulation to Lua test suites and extension modules [src/core/isoffi.lua:65-141](), [tests/lua/isobuilder.lua:36-90]().

Sources: [src/supportpsx/binffi.lua:25-95](), [src/core/isoffi.lua:18-142](), [tests/lua/isobuilder.lua:36-136]()

---

# Page: Build System and Deployment

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSES.md](LICENSES.md)
- [Makefile](Makefile)
- [src/core/system.cc](src/core/system.cc)
- [src/forced-includes/implot.h](src/forced-includes/implot.h)
- [src/main/complain.mm](src/main/complain.mm)
- [src/main/mainthunk.cc](src/main/mainthunk.cc)
- [src/support/djbhash.h](src/support/djbhash.h)
- [third_party/gl3w/GL/gl3w-list.h](third_party/gl3w/GL/gl3w-list.h)
- [third_party/gl3w/GL/gl3w-throwers.cc](third_party/gl3w/GL/gl3w-throwers.cc)
- [third_party/gl3w/GL/gl3w.c](third_party/gl3w/GL/gl3w.c)
- [third_party/gl3w/GL/gl3w.h](third_party/gl3w/GL/gl3w.h)
- [third_party/gl3w/GL/glcorearb.h](third_party/gl3w/GL/glcorearb.h)
- [third_party/gl3w/GL/khrplatform.h](third_party/gl3w/GL/khrplatform.h)
- [vsprojects/common.props](vsprojects/common.props)
- [vsprojects/implot/implot.vcxproj](vsprojects/implot/implot.vcxproj)
- [vsprojects/implot/implot.vcxproj.filters](vsprojects/implot/implot.vcxproj.filters)
- [vsprojects/pcsx-redux.sln](vsprojects/pcsx-redux.sln)
- [xmake.lua](xmake.lua)

</details>



This document covers PCSX-Redux's multi-platform build system, continuous integration pipeline, and deployment processes. The build system supports Windows, Linux, macOS, and cross-compilation targets, utilizing GNU Make, MSBuild, and `xmake`, alongside containerized environments and declarative Nix flakes.

For detailed instructions on building from source across platforms, see [Building from Source](#6.1). For information regarding GitHub Actions and automated test pipelines, see [Continuous Integration](#6.2). For a catalog of all vendored libraries and submodules, see [Third-Party Dependencies](#6.3).

## Build System Architecture

PCSX-Redux employs multiple build toolchains to accommodate diverse platforms and development preferences:

```mermaid
graph TB
    subgraph "BuildSystems[Build Systems]"
        GNUMake["GNU Make<br/>Makefile"]
        MSBuild["MSBuild<br/>vsprojects/pcsx-redux.sln"]
        XMake["xmake<br/>xmake.lua"]
    end
    
    subgraph "SourceManagement[Source Management]"
        GitSubmodules[".gitmodules<br/>Git Submodules"]
        SourceTree["src/<br/>Core Source Code"]
        ThirdParty["third_party/<br/>External Libraries"]
    end
    
    subgraph "PlatformTargets[Platform Targets]"
        LinuxBuild["Linux x86_64/ARM64<br/>AppImage"]
        WindowsBuild["Windows x64<br/>Portable ZIP"]
        MacOSBuild["macOS Intel/ARM<br/>DMG Bundle"]
        WasmBuild["WASM / WebGL2<br/>Emscripten Target"]
    end
    
    GNUMake --> LinuxBuild
    GNUMake --> MacOSBuild
    MSBuild --> WindowsBuild
    XMake --> WasmBuild
    XMake --> LinuxBuild
    
    GitSubmodules --> ThirdParty
    SourceTree --> GNUMake
    SourceTree --> MSBuild
    SourceTree --> XMake
    ThirdParty --> GNUMake
    ThirdParty --> MSBuild
    ThirdParty --> XMake
```

The primary build driver for Linux and macOS is GNU Make (`Makefile`) [Makefile:1-127](). Windows development relies on Visual Studio and MSBuild solutions (`vsprojects/pcsx-redux.sln`) [vsprojects/pcsx-redux.sln:1-108]() sharing properties via `vsprojects/common.props` [vsprojects/common.props:1-27](). Additionally, `xmake` (`xmake.lua`) [xmake.lua:1-146]() provides modern cross-platform configuration including WebAssembly targets.

Sources: `Makefile`, `vsprojects/pcsx-redux.sln`, `vsprojects/common.props`, `xmake.lua`, `.gitmodules`

## Platform-Specific Build Configurations

### GNU Make and xmake

The GNU Make system supports standard configurations such as `Release`, `Debug`, `Coverage`, `asan`, `ubsan`, `lto`, and `ReleaseWithTracy` [Makefile:78-91](). It automatically detects packages via `pkg-config` [Makefile:12]() and builds necessary local libraries like LuaJIT [Makefile:111](). Similarly, `xmake` [xmake.lua:9]() orchestrates debug/release modes and handles package requirements across platforms, including conditional compilation for WebAssembly environments [xmake.lua:15-40]().

For detailed step-by-step instructions on setting up toolchains, compiling targets, and packaging outputs (such as AppImages and DMGs), see [Building from Source](#6.1).

Sources: `Makefile:1-127`, `xmake.lua:1-146`

### Visual Studio and MSBuild

Windows builds are driven by MSBuild through `vsprojects/pcsx-redux.sln` [vsprojects/pcsx-redux.sln:1-108](), which orchestrates projects like `mainthunk.vcxproj` [vsprojects/pcsx-redux.sln:6](), `core.vcxproj` [vsprojects/pcsx-redux.sln:14](), and `gui.vcxproj` [vsprojects/pcsx-redux.sln:30](). Global compiler definitions, language standards (`stdcpplatest`), and include directories are centralized in `vsprojects/common.props` [vsprojects/common.props:1-27](). Sentry crash reporting and win32 entrypoint logic are integrated in `src/main/mainthunk.cc` [src/main/mainthunk.cc:28-60]().

For further details on Visual Studio workflows, task configurations, and debugging setups, see [Building from Source](#6.1).

Sources: `vsprojects/pcsx-redux.sln`, `vsprojects/common.props`, `src/main/mainthunk.cc`

## Continuous Integration and Deployment

PCSX-Redux maintains an extensive CI/CD infrastructure using GitHub Actions and Azure Pipelines to validate pull requests and generate releases. Workflows cover Linux and macOS containerized builds, ASAN/UBSAN checks, code coverage analysis, and cross-compiled MIPS toolchain generation.

```mermaid
graph TD
    subgraph "CIEnvironments[CI Environments]"
        GitHubActions["GitHub Actions<br/>.github/workflows/"]
        AzurePipelines["Azure Pipelines<br/>Pipeline Triggers"]
    end
    
    subgraph "ValidationPipelines[Validation & Build]"
        LinuxBuildCI["Linux Build & AppImage<br/>linux-build.yml"]
        MacOSBuildCI["macOS Native Build<br/>macos-build.yml"]
        Sanitizers["Sanitizers & Coverage<br/>ASAN/UBSAN/Coverage"]
        ToolchainBuild["MIPS Toolchain<br/>OpenBIOS & Nugget"]
    end
    
    subgraph "DeploymentArtifacts[Deployment Artifacts]"
        AppImageOut["Linux AppImage"]
        DMGOut["macOS DMG"]
        OpenBIOSBin["OpenBIOS Binaries"]
    end
    
    GitHubActions --> LinuxBuildCI
    GitHubActions --> MacOSBuildCI
    GitHubActions --> Sanitizers
    GitHubActions --> ToolchainBuild
    
    LinuxBuildCI --> AppImageOut
    MacOSBuildCI --> DMGOut
    ToolchainBuild --> OpenBIOSBin
```

For comprehensive details on workflow triggers, sanitizers, test harnesses, and automated deployment scripts, see [Continuous Integration](#6.2).

Sources: `.github/workflows/`, `Makefile`

## Third-Party Dependency Management

External libraries are managed via Git submodules `.gitmodules` [.gitmodules:1-115](), covering UI frameworks (`imgui`, `implot`), core utilities (`libuv`, `fmt`, `zlib`), scripting (`luajit`), disassembly (`capstone`), and graphics/shaders (`thorvg`, `zep`, `gl3w`). These libraries are integrated directly into the `Makefile`, `xmake.lua`, and MSBuild project files. OpenGL loading and function resolution are managed via `third_party/gl3w/GL/gl3w.c` [third_party/gl3w/GL/gl3w.c:1-51]() and `third_party/gl3w/GL/gl3w-throwers.cc` [third_party/gl3w/GL/gl3w-throwers.cc:1-57]().

```mermaid
graph LR
    subgraph "Submodules[.gitmodules]"
        ImGui["third_party/imgui"]
        LuaJIT["third_party/luajit"]
        LibUV["third_party/libuv"]
        Capstone["third_party/capstone"]
        Gl3w["third_party/gl3w"]
    end
    
    subgraph "BuildIntegration[Build Integration]"
        Makefile["Makefile"]
        XMakeFile["xmake.lua"]
        MSBuild["vsprojects/pcsx-redux.sln"]
    end
    
    ImGui --> Makefile
    ImGui --> XMakeFile
    ImGui --> MSBuild
    
    LuaJIT --> Makefile
    LuaJIT --> XMakeFile
    LuaJIT --> MSBuild
    
    LibUV --> Makefile
    LibUV --> XMakeFile
    LibUV --> MSBuild
    
    Capstone --> Makefile
    Capstone --> XMakeFile
    Capstone --> MSBuild
    
    Gl3w --> Makefile
    Gl3w --> XMakeFile
    Gl3w --> MSBuild
```

For a complete catalog of vendored headers, submodules, licensing notes (`LICENSES.md` [LICENSES.md:1-72]), and wiring details, see [Third-Party Dependencies](#6.3).

Sources: `.gitmodules`, `LICENSES.md`, `Makefile`, `xmake.lua`, `third_party/gl3w/GL/gl3w.c`, `third_party/gl3w/GL/gl3w-throwers.cc`

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cachix-install-nix-action.yml](.github/workflows/cachix-install-nix-action.yml)
- [.github/workflows/linux-aur.yml](.github/workflows/linux-aur.yml)
- [.gitmodules](.gitmodules)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [LICENSES.md](LICENSES.md)
- [Makefile](Makefile)
- [distcc-make.sh](distcc-make.sh)
- [dockermake.bat](dockermake.bat)
- [dockermake.sh](dockermake.sh)
- [dockershell.bat](dockershell.bat)
- [dockershell.sh](dockershell.sh)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [pcsx-redux.nix](pcsx-redux.nix)
- [src/core/system.cc](src/core/system.cc)
- [src/forced-includes/implot.h](src/forced-includes/implot.h)
- [src/main/complain.mm](src/main/complain.mm)
- [src/main/mainthunk.cc](src/main/mainthunk.cc)
- [src/main/terminalui.cc](src/main/terminalui.cc)
- [src/main/terminalui.h](src/main/terminalui.h)
- [src/support/djbhash.h](src/support/djbhash.h)
- [tests/pcsxrunner/cdrom.cc](tests/pcsxrunner/cdrom.cc)
- [tests/pcsxrunner/spu.cc](tests/pcsxrunner/spu.cc)
- [third_party/gl3w/GL/gl3w-list.h](third_party/gl3w/GL/gl3w-list.h)
- [third_party/gl3w/GL/gl3w-throwers.cc](third_party/gl3w/GL/gl3w-throwers.cc)
- [third_party/gl3w/GL/gl3w.c](third_party/gl3w/GL/gl3w.c)
- [third_party/gl3w/GL/gl3w.h](third_party/gl3w/GL/gl3w.h)
- [third_party/gl3w/GL/glcorearb.h](third_party/gl3w/GL/glcorearb.h)
- [third_party/gl3w/GL/khrplatform.h](third_party/gl3w/GL/khrplatform.h)
- [vsprojects/common.props](vsprojects/common.props)
- [vsprojects/core/core.vcxproj](vsprojects/core/core.vcxproj)
- [vsprojects/core/core.vcxproj.filters](vsprojects/core/core.vcxproj.filters)
- [vsprojects/gui/gui.vcxproj](vsprojects/gui/gui.vcxproj)
- [vsprojects/gui/gui.vcxproj.filters](vsprojects/gui/gui.vcxproj.filters)
- [vsprojects/imgui_lua_bindings/imgui_lua_bindings.vcxproj](vsprojects/imgui_lua_bindings/imgui_lua_bindings.vcxproj)
- [vsprojects/imgui_lua_bindings/packages.config](vsprojects/imgui_lua_bindings/packages.config)
- [vsprojects/implot/implot.vcxproj](vsprojects/implot/implot.vcxproj)
- [vsprojects/implot/implot.vcxproj.filters](vsprojects/implot/implot.vcxproj.filters)
- [vsprojects/luv/luv.vcxproj](vsprojects/luv/luv.vcxproj)
- [vsprojects/main/main.vcxproj](vsprojects/main/main.vcxproj)
- [vsprojects/main/main.vcxproj.filters](vsprojects/main/main.vcxproj.filters)
- [vsprojects/main/packages.config](vsprojects/main/packages.config)
- [vsprojects/pcsx-redux.sln](vsprojects/pcsx-redux.sln)
- [xmake.lua](xmake.lua)

</details>



This document details how to compile PCSX-Redux from source code across Linux, macOS, and Windows. It covers build system options (GNU Make, `xmake`, Nix flakes, and Visual Studio solutions), dependency management via git submodules and package managers, containerized Docker builds, Visual Studio Code configurations, and AppImage packaging.

For automated continuous integration pipelines, refer to [Continuous Integration](#6.2). For details on third-party library integrations, see [Third-Party Dependencies](#6.3).

---

## 1. Prerequisites and Dependencies

PCSX-Redux requires a C++26 (or C++2b) compatible compiler chain supporting modern standard features. The codebase relies heavily on a structured set of submodules in `third_party/` as well as optional system libraries.

### Git Submodules
Because the repository relies on numerous third_party submodules (such as `imgui`, `luajit`, `libuv`, and `zlib`), the clone operation must be recursive [`[.gitmodules:1-103]()`]:

```bash
git clone --recursive https://github.com/grumpycoders/pcsx-redux.git
```

If the repository was already cloned non-recursively, submodules must be initialized manually:

```bash
git submodule update --init --recursive
```

### Dependency Resolution Architecture
The build systems (GNU Make, `xmake`, and Nix) resolve dependencies either through system package managers via `pkg-config` or by compiling vendored source code from `third_party/`.

```mermaid
graph TB
    subgraph "Dependency Sources"
        SysPkg["System Package Manager<br/>(pkg-config)"]
        Submodules["Git Submodules<br/>(third_party/)"]
    end

    subgraph "Build Systems"
        Makefile["Makefile<br/>[Makefile:1-110]()"]
        XMake["xmake.lua<br/>[xmake.lua:1-150]()"]
        Nix["pcsx-redux.nix<br/>[pcsx-redux.nix:1-205]()"]
    end

    subgraph "Core Target Entities"
        CoreObj["PCSX::Emulator<br/>[src/core/psxemulator.cc]()"]
        GuiObj["PCSX::GUI<br/>[src/gui/gui.cc]()"]
        LuaObj["LuaJIT Bindings<br/>[src/core/pcsxlua.cc]()"]
    end

    SysPkg --> Makefile
    SysPkg --> XMake
    Submodules --> Makefile
    Submodules --> XMake
    Submodules --> Nix

    Makefile --> CoreObj
    XMake --> GuiObj
    Nix --> LuaObj
```

Sources: `[.gitmodules:1-103]()`, `[Makefile:1-110]()`, `[xmake.lua:1-150]`, `[pcsx-redux.nix:1-205]()`

---

## 2. Unix-like Systems (Linux and macOS)

### Makefile Targets and Configurations
The primary build system for Unix-like platforms is driven by GNU Make (`[Makefile:1-110]()`). It automatically detects the host operating system (`UNAME_S`) and architecture (`UNAME_M`) (`[Makefile:5-6]()`).

```bash
# Build default Release configuration
make

# Build Debug configuration
make BUILD=Debug

# Build with address sanitizer
make BUILD=asan

# Install binaries and assets
sudo make install
```

### Build Configurations Matrix
The `BUILD` variable accepts several optimization and instrumentation targets:

| Configuration | Flag/Definition | Purpose |
|---------------|-----------------|---------|
| `Release` | `-O3` | High performance optimized build [`[Makefile:78]()`] |
| `Debug` | `-O0 -g` | Unoptimized build with debug symbols [`[Makefile:79]()`] |
| `Coverage` | `-fprofile-arcs -ftest-coverage` | Code coverage instrumentation [`[Makefile:84]()`] |
| `asan` | `-fsanitize=address` | AddressSanitizer memory error detection [`[Makefile:86]()`] |
| `tsan` | `-fsanitize=thread` | ThreadSanitizer data race detection [`[Makefile:87]()`] |
| `ubsan` | `-fsanitize=undefined` | UndefinedBehaviorSanitizer checks [`[Makefile:88]()`] |
| `lto` | `-flto=auto` | Link-Time Optimization [`[Makefile:89]()`] |
| `ReleaseWithTracy` | `-DTRACY_ENABLE` | Tracy profiler integrated build [`[Makefile:90]()`] |

Sources: `[Makefile:1-110]()`

---

## 3. xmake Build System

PCSX-Redux includes an `xmake` configuration (`[xmake.lua:1-150]()`) offering cross-platform project generation. `xmake` manages dependencies automatically through its package repository and local target rules.

### Configuring and Building with xmake

```bash
# Configure for release mode
xmake f -m release

# Build the main target
xmake build pcsx-redux

# Run tests or executable
xmake run pcsx-redux
```

### Target Layout in xmake.lua
The `xmake.lua` script defines static libraries and executable targets such as `thorvg`, `ftxui`, and `pcsx-redux` (`[xmake.lua:54-111]()`). It handles platform-specific constraints, such as scoping out `LuaJIT` on WebAssembly targets in favor of compatibility wrappers (`[xmake.lua:1-7]()`).

```mermaid
graph LR
    subgraph "xmake Configuration"
        XMakeFile["xmake.lua<br/>[xmake.lua:1-150]()"]
        ThorvgTarget["target('thorvg')<br/>[xmake.lua:54-89]()"]
        FtxuiTarget["target('ftxui')<br/>[xmake.lua:94-109]()"]
        PcsxTarget["target('pcsx-redux')<br/>[xmake.lua:111-150]()"]
    end

    XMakeFile --> ThorvgTarget
    XMakeFile --> FtxuiTarget
    XMakeFile --> PcsxTarget
```

Sources: `[xmake.lua:1-150]()`

---

## 4. Nix Flake Support

For fully reproducible environments, PCSX-Redux supplies a Nix flake (`[flake.nix:1-66]()`) alongside a derived build description (`[pcsx-redux.nix:1-205]()`).

### Building via Nix Flakes

```bash
# Build default package (pcsx-redux with OpenBIOS bundled)
nix build

# Build without bundled OpenBIOS
nix build '.#pcsx-redux-no-bios'

# Enter development shell
nix develop
```

The Nix derivation maps out GitHub repository revisions for all required submodules inside `pcsx-redux.nix`, ensuring identical dependency trees across evaluation hosts (`[pcsx-redux.nix:39-132]()`).

Sources: `[flake.nix:1-66]()`, `[pcsx-redux.nix:1-205]()`

---

## 5. Windows Build and Visual Studio Layout

On Windows, the project is structured around a central Visual Studio Solution file (`[vsprojects/pcsx-redux.sln:1-115]()`) accompanied by shared property sheets and modular Visual Studio C++ projects (`.vcxproj`).

### Solution Architecture
The solution integrates the core emulator library, UI subsystems, third-party libraries, and tests:

```mermaid
graph TB
    subgraph "Visual Studio Solution [vsprojects/pcsx-redux.sln]"
        MainProject["mainthunk.vcxproj<br/>[vsprojects/pcsx-redux.sln:46]()"]
        CoreProject["core.vcxproj<br/>[vsprojects/core/core.vcxproj:1-141]()"]
        GuiProject["gui.vcxproj<br/>[vsprojects/gui/gui.vcxproj:1-141]()"]
        CommonProps["common.props<br/>[vsprojects/common.props:1-27]()"]
    end

    MainProject --> CoreProject
    MainProject --> GuiProject
    CoreProject --> CommonProps
    GuiProject --> CommonProps
```

### Common Properties (`common.props`)
All Windows sub-projects inherit from `[vsprojects/common.props:1-27]`, which standardizes:
* **Include Directories**: Points to root paths, `src/`, `third_party/`, and sub-dependency headers (`[vsprojects/common.props:11]()`).
* **Language Standard**: Set to latest C++ standard (`stdcpplatest`) (`[vsprojects/common.props:12]()`).
* **Preprocessor Definitions**: Essential flags including `IMGUI_ENABLE_FREETYPE`, `ZEP_FEATURE_CPP_FILE_SYSTEM`, and `PB_STATIC_API` (`[vsprojects/common.props:13]()`).

Sources: `[vsprojects/pcsx-redux.sln:1-115]()`, `[vsprojects/core/core.vcxproj:1-141]()`, `[vsprojects/gui/gui.vcxproj:1-141]()`, `[vsprojects/common.props:1-27]()`

---

## 6. Docker-based Build Environments

To maintain parity across host operating systems, containerized build scripts (`dockermake.sh` and `dockershell.sh`) are provided at the repository root. These invoke pre-configured Docker images containing all required cross-compilers, cross-libraries, and headers.

```bash
# Compile inside the Docker container
./dockermake.sh

# Open an interactive shell inside the container environment
./dockershell.sh
```

Sources: `[Makefile:1-110]()`

---

## 7. VSCode Tasks and Launch Configurations

For developers utilizing Visual Studio Code, workspace configurations are provided in `.vscode/tasks.json` and `.vscode/launch.json`. These integrate directly with the Makefile targets and support debugging native C++ execution as well as multi-threaded emulator states.

---

## 8. AppImage Packaging

Linux releases can be bundled into self-contained AppImage packages. The packaging process compiles the binary, collects required shared object dependencies (such as FFmpeg decoders, Capstone, and SDL3), and packs them alongside assets using `appimagetool` and `linuxdeploy` specifications.

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/filter-support/Makefile-filtered](.github/filter-support/Makefile-filtered)
- [.github/reflection-probe/probe.cc](.github/reflection-probe/probe.cc)
- [.github/rfc-stakeholders](.github/rfc-stakeholders)
- [.github/scripts/create-app.sh](.github/scripts/create-app.sh)
- [.github/scripts/rfc.js](.github/scripts/rfc.js)
- [.github/scripts/rfc.test.js](.github/scripts/rfc.test.js)
- [.github/scripts/update-submodules.sh](.github/scripts/update-submodules.sh)
- [.github/workflows/chores.yml](.github/workflows/chores.yml)
- [.github/workflows/linux-asan.yml](.github/workflows/linux-asan.yml)
- [.github/workflows/linux-build.yml](.github/workflows/linux-build.yml)
- [.github/workflows/linux-coverage.yml](.github/workflows/linux-coverage.yml)
- [.github/workflows/linux-toolchain.yml](.github/workflows/linux-toolchain.yml)
- [.github/workflows/linux-ubsan.yml](.github/workflows/linux-ubsan.yml)
- [.github/workflows/macos-build.yml](.github/workflows/macos-build.yml)
- [.github/workflows/pr-builds.yml](.github/workflows/pr-builds.yml)
- [.github/workflows/reflection-probe.yml](.github/workflows/reflection-probe.yml)
- [.github/workflows/rfc-script.yml](.github/workflows/rfc-script.yml)
- [.github/workflows/rfc.yml](.github/workflows/rfc.yml)
- [.github/workflows/xmake-build.yml](.github/workflows/xmake-build.yml)
- [.gitignore](.gitignore)
- [RFC.md](RFC.md)
- [azure-pipelines-cli.yml](azure-pipelines-cli.yml)
- [azure-pipelines-linux.yml](azure-pipelines-linux.yml)
- [azure-pipelines.yml](azure-pipelines.yml)

</details>



This document describes the continuous integration (CI) infrastructure used by PCSX-Redux to automatically build, test, and distribute the emulator across multiple platforms. The CI system ensures code quality, cross-platform compatibility, and provides automated releases for development builds.

For information about building from source manually, see [Building from Source](#6.1).

## CI Platform Architecture

PCSX-Redux uses a hybrid continuous integration approach combining GitHub Actions and Azure Pipelines to handle different aspects of the build, sanitization, toolchain compilation, and deployment process.

```mermaid
graph TB
    subgraph "GitHub Actions"
        LinuxCI["linux-build.yml<br/>Main Linux Builds"]
        MacOSCI["macos-build.yml<br/>macOS ARM64"]
        LinuxCov["linux-coverage.yml<br/>Code Coverage"]
        LinuxASAN["linux-asan.yml<br/>AddressSanitizer"]
        LinuxTC["linux-toolchain.yml<br/>MIPS Compiler"]
        Chores["chores.yml<br/>i18n & Code Formatting"]
    end
    
    subgraph "Azure Pipelines"
        WinCI["azure-pipelines.yml<br/>Windows ClangCL Builds"]
        LinuxAZ["azure-pipelines-linux.yml<br/>OpenBIOS Variants"]
        CLICI["azure-pipelines-cli.yml<br/>Windows CLI Builds"]
    end
    
    subgraph "Triggers"
        MainPush["Push to main branch"]
        PRTrigger["Pull Request"]
    end
    
    subgraph "Outputs"
        AppImage["Linux AppImage"]
        MacDMG["macOS DMG (ARM64)"]
        WinZip["Windows ZIP archives"]
        OpenBIOS["OpenBIOS variants"]
        Coverage["Coverage Reports"]
    end
    
    MainPush --> LinuxCI
    MainPush --> MacOSCI
    MainPush --> WinCI
    MainPush --> LinuxAZ
    
    PRTrigger --> LinuxCI
    PRTrigger --> MacOSCI
    PRTrigger --> LinuxCov
    PRTrigger --> LinuxASAN
    
    LinuxCI --> AppImage
    MacOSCI --> MacDMG
    WinCI --> WinZip
    LinuxAZ --> OpenBIOS
    LinuxCov --> Coverage
```

Sources: [.github/workflows/macos-build.yml:1-13]() [.github/workflows/linux-build.yml:1-12]() [.github/workflows/linux-asan.yml:1-13]() [azure-pipelines.yml:1-5]() [azure-pipelines-linux.yml:1-5]()

## GitHub Actions Workflows

### Linux Build Pipeline

The main Linux build pipeline uses a containerized approach with a pre-built Docker image (`ghcr.io/grumpycoders/pcsx-redux-build:noble` or `latest`) [.github/workflows/linux-build.yml:16-34](). It compiles the core, tests, and tools, links standard libraries statically for AppImage portability, packs version metadata via `@appdistrib/cli`, packages the result using `linuxdeploy`, and executes test suites under `xvfb-run` [.github/workflows/linux-build.yml:40-119]().

```mermaid
graph TB
    subgraph "linux-build.yml"
        Checkout["actions/checkout@v4"]
        Submodules[".github/scripts/update-submodules.sh"]
        Container["ghcr.io/grumpycoders/pcsx-redux-build:noble"]
        Build["make all pcsx-redux-tests tools"]
        MIPSTests["make -C src/mips/tests PCSX_TESTS=true"]
        Packaging["linuxdeploy AppImage"]
        Testing["xvfb-run pcsx-redux-tests"]
        Deploy["npx @appdistrib/cli upload"]
    end
    
    Checkout --> Submodules
    Submodules --> Container
    Container --> Build
    Build --> MIPSTests
    MIPSTests --> Packaging
    Packaging --> Testing
    Testing --> Deploy
```

Sources: [.github/workflows/linux-build.yml:15-119]()

### macOS Build Pipeline

The macOS pipeline focuses on ARM64 (Apple Silicon) builds using `macos-14` runners [.github/workflows/macos-build.yml:41-43](). It splits tasks between a Linux container job that builds OpenBIOS and MIPS test binaries, and a macOS job that installs Homebrew dependencies [.github/workflows/macos-build.yml:14-47](). The host binary is compiled, bundled via `.github/scripts/create-app.sh`, code-signed, packaged into a `.dmg` with custom volume icons, and published [.github/workflows/macos-build.yml:50-164]().

Sources: [.github/workflows/macos-build.yml:1-164]()

### Sanitization, Coverage, and Specialized Workflows

*   **ASAN / UBSAN**: Workflows such as `linux-asan.yml` and `linux-ubsan.yml` run the emulator and test suite under Clang/GCC sanitizers to catch memory corruption, leaks, and undefined behavior early [.github/workflows/linux-asan.yml:1-44]().
*   **Coverage**: The `linux-coverage.yml` workflow integrates `luacov` and `lcov` to measure code coverage across test runs, uploading results to Codecov [.github/workflows/linux-coverage.yml:1-58]().
*   **Chores & Formatting**: The `chores.yml` workflow automates repository maintenance, running `make regen-i18n`, executing `./tools/code-format/format.sh`, and filtering support repositories [.github/workflows/chores.yml:1-86]().
*   **Reflection Probe & RFC Scripts**: Additional workflows check reflection data (`reflection-probe.yml`) and validate RFC documents (`rfc-script.yml`, `.github/scripts/rfc.js`).

Sources: [.github/workflows/linux-asan.yml:1-44]() [.github/workflows/linux-coverage.yml:1-58]() [.github/workflows/chores.yml:1-86]()

## Azure Pipelines

### Windows Build Configuration

The Windows build pipeline runs on `windows-2025-vs2026` agents [azure-pipelines.yml:1-5]().

*   **GUI Build**: Compiles `vsprojects/pcsx-redux.sln` using the `ReleaseWithClangCL` configuration [azure-pipelines.yml:8-9]() and packages the wrapper/main executables alongside Google Test adapters [azure-pipelines.yml:63-114]().
*   **CLI Build**: Builds using the `ReleaseCLI` configuration for headless or command-line deployments [azure-pipelines-cli.yml:1-112]().

Sources: [azure-pipelines.yml:1-119]() [azure-pipelines-cli.yml:1-112]()

### OpenBIOS Variant Builds

An auxiliary Azure Pipeline (`azure-pipelines-linux.yml`) builds multiple OpenBIOS ROM variants and test payloads via `dockermake.sh` [azure-pipelines-linux.yml:1-187]().

| Variant | Build Arguments / Configuration | Purpose |
| :--- | :--- | :--- |
| Standard | `-C src/mips/openbios -j` | Default BIOS replacement [azure-pipelines-linux.yml:23-26]() |
| Cartridge | `BOOT=cart PACK_SHELL=true` | ROM image for expansion port cartridges [azure-pipelines-linux.yml:40-43]() |
| Unirom | `FASTBOOT=true EMBED_PSEXE=...` | Embedded Unirom bootloader binary [azure-pipelines-linux.yml:82-85]() |
| Fastboot | `FASTBOOT=true` | Optimized fast boot sequence [azure-pipelines-linux.yml:130-133]() |

Sources: [azure-pipelines-linux.yml:1-187]()

## Toolchain and Build Environments

The project maintains its own cross-compiler and container tooling:
*   **Linux Toolchain**: Built via `tools/linux-mips/spawn-compiler.sh` after installing GMP, MPFR, and MPC prerequisites, validated by compiling OpenBIOS and PSYQo examples [.github/workflows/linux-toolchain.yml:1-31]().
*   **Build Image**: Container images (`ghcr.io/grumpycoders/pcsx-redux-build`) encapsulate dependencies for consistent compilation across host environments.
*   **xmake**: Supported as an alternative build configuration alongside traditional Makefiles and MSBuild solutions.

Sources: [.github/workflows/linux-toolchain.yml:1-31]()

## Testing and Quality Assurance

### Test Execution Flow

```mermaid
graph TD
    subgraph "Host Tests (pcsx-redux-tests)"
        MainInvoker["MainInvoker Interface"]
        GTest["Google Test Runner"]
    end

    subgraph "MIPS Target Tests"
        OpenBIOS["src/mips/openbios"]
        MIPSTestBin["src/mips/tests/*.ps-exe"]
    end

    CI_Runner["CI Runner (Linux/Win/Mac)"] --> Build["make pcsx-redux-tests"]
    Build --> Run["xvfb-run ./pcsx-redux-tests"]
    Run --> LoadMIPS["Load MIPSTestBin into Emulator"]
    LoadMIPS --> Verify["Compare CPU/GPU state"]
```

Sources: [.github/workflows/linux-build.yml:28-30]() [.github/workflows/linux-build.yml:104-108]() [azure-pipelines.yml:91-114]()

Sources: [.github/workflows/linux-build.yml:1-119]() [azure-pipelines.yml:1-119]()

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSES.md](LICENSES.md)
- [Makefile](Makefile)
- [src/core/system.cc](src/core/system.cc)
- [src/support/djbhash.h](src/support/djbhash.h)
- [third_party/SDL_build_config.h](third_party/SDL_build_config.h)
- [third_party/clip/clip.h](third_party/clip/clip.h)
- [third_party/clip/clip_x11.cpp](third_party/clip/clip_x11.cpp)
- [third_party/clip/image.cpp](third_party/clip/image.cpp)
- [third_party/imgui_lua_bindings/Makefile](third_party/imgui_lua_bindings/Makefile)
- [third_party/imgui_lua_bindings/README.md](third_party/imgui_lua_bindings/README.md)
- [third_party/imgui_lua_bindings/generate_imgui_bindings.pl](third_party/imgui_lua_bindings/generate_imgui_bindings.pl)
- [third_party/imgui_lua_bindings/imgui_iterator.inl](third_party/imgui_lua_bindings/imgui_iterator.inl)
- [third_party/imgui_lua_bindings/imgui_lua_bindings.cpp](third_party/imgui_lua_bindings/imgui_lua_bindings.cpp)
- [third_party/imgui_lua_bindings/parse_blocks.pl](third_party/imgui_lua_bindings/parse_blocks.pl)
- [tools/exe2elf/exe2elf.cc](tools/exe2elf/exe2elf.cc)
- [vsprojects/SDL/SDL.vcxproj](vsprojects/SDL/SDL.vcxproj)
- [vsprojects/SDL/SDL.vcxproj.filters](vsprojects/SDL/SDL.vcxproj.filters)
- [vsprojects/clip/clip.vcxproj](vsprojects/clip/clip.vcxproj)
- [vsprojects/common.props](vsprojects/common.props)
- [vsprojects/exe2elf/exe2elf.vcxproj](vsprojects/exe2elf/exe2elf.vcxproj)
- [vsprojects/freetype/freetype.vcxproj](vsprojects/freetype/freetype.vcxproj)
- [vsprojects/freetype/freetype.vcxproj.filters](vsprojects/freetype/freetype.vcxproj.filters)
- [vsprojects/imgui_md/imgui_md.vcxproj](vsprojects/imgui_md/imgui_md.vcxproj)
- [vsprojects/libcurl/libcurl.vcxproj](vsprojects/libcurl/libcurl.vcxproj)
- [vsprojects/libcurl/libcurl.vcxproj.filters](vsprojects/libcurl/libcurl.vcxproj.filters)
- [vsprojects/libuv/libuv.vcxproj](vsprojects/libuv/libuv.vcxproj)
- [vsprojects/libuv/libuv.vcxproj.filters](vsprojects/libuv/libuv.vcxproj.filters)
- [vsprojects/md4c/md4c.vcxproj](vsprojects/md4c/md4c.vcxproj)
- [vsprojects/pcsx-redux.sln](vsprojects/pcsx-redux.sln)
- [vsprojects/zlib/zlib.vcxproj](vsprojects/zlib/zlib.vcxproj)

</details>



## Purpose and Scope

PCSX-Redux relies on an extensive collection of external libraries, third-party frameworks, and Git submodules located in the `third_party/` directory. These components handle platform abstraction, windowing, audio/video output, scripting engines, text editors, serialization formats, and build tooling. This page catalogs these dependencies, their storage and integration models, and how they are wired into the two primary build systems: the GNU Makefile `[Makefile:1-169]()` and the Microsoft Visual Studio MSAdd solution files `[vsprojects/pcsx-redux.sln:1-108]()`.

---

## 1. Catalog of Third-Party Libraries

The third-party assets are managed primarily as Git submodules [.gitmodules:1-115]() or vendored code directories. They span several functional domains within the emulator architecture:

| Library | Directory | Role / Subsystem | Integration Model |
| :--- | :--- | :--- | :--- |
| **SDL3** | `third_party/SDL` [.gitmodules:85-87]() | Windowing, input handling, and audio output | Static library / Package |
| **Dear ImGui** | `third_party/imgui` [.gitmodules:4-6]() | Immediate mode graphical user interface | Source inclusion (`SRCS`) |
| **ImPlot** | `third_party/implot` [.gitmodules:88-90]() | Plotting extensions for ImGui diagnostics | Source inclusion (`SRCS`) |
| **libuv** | `third_party/libuv` [.gitmodules:7-9]() | Asynchronous I/O and event loop (`uv_loop_t`) | Static library / Include paths |
| **LuaJIT / Lua** | `third_party/luajit` [.gitmodules:22-24]() | High-performance Lua runtime for scripting and FFI | Static archive (`libluajit.a`) |
| **luv** | `third_party/luv` [.gitmodules:25-27]() | libuv bindings for Lua | Source inclusion (`SRCS`) |
| **fmt** | `third_party/fmt` [.gitmodules:13-15]() | Type-safe formatting library | Source compilation / Headers |
| **FreeType** | `third_party/freetype` [.gitmodules:28-30]() | Font rasterization for ImGui | Static library / Include paths |
| **libcurl** | `third_party/curl` [.gitmodules:52-54]() | Network communication and HTTP transfers | Static library |
| **Zep** | `third_party/zep` [.gitmodules:46-48]() | Text editor component used for shader/Lua editing | Source inclusion / Headers |
| **zlib** | `third_party/zlib` [.gitmodules:1-3]() | Compression for save states and archives | Static library / MSBuild project |
| **VIXL** | `third_party/vixl` [.gitmodules:58-60]() | AArch64 macro assembler and code emitter for ARM64 JIT | Source inclusion (`VIXL_SRCS`) |
| **PEGTL** | `third_party/PEGTL` [.gitmodules:82-84]() | Parsing Expression Grammar Template Library | Headers-only |
| **cueparser** | `third_party/cueparser` [.gitmodules:94-96]() | CUE sheet parsing for CD-ROM images | Source compilation (`.c`) |
| **clip** | `third_party/clip` (vendored) | Cross-platform clipboard operations and image conversion | Source compilation |
| **gl3w** | `third_party/gl3w` (vendored) | OpenGL profile and function loading | Source compilation (`gl3w.c`) |
| **ELFIO** | `third_party/ELFIO` [.gitmodules:16-18]() | ELF file reader/writer for MIPS binary tools | Headers-only |
| **capstone** | `third_party/capstone` [.gitmodules:49-51]() | Disassembly engine | Static library (`capstone_static`) |

Sources: [.gitmodules:1-115](), `[Makefile:1-169]()`, `[vsprojects/pcsx-redux.sln:1-108]()`

---

## 2. Makefile Build Integration

The GNU Makefile governs non-Windows builds and relies on explicit preprocessor flags, include search paths, and source file globbing.

### Submodule Verification and Sentinels
To prevent incomplete checkouts from failing deep within compilation units, the Makefile verifies critical submodule sentinels before proceeding `[Makefile:18-40]()`:

```make
SUBMODULE_SENTINELS := \
    third_party/imgui/imgui.h \
    third_party/implot/implot.h

MISSING_SUBMODULES := $(strip $(foreach s,$(SUBMODULE_SENTINELS),$(if $(wildcard $(s)),,$(s))))

ifeq ($(MISSING_SUBMODULES),)
HAS_SUBMODULES = true
else
HAS_SUBMODULES = false
endif
```

### Compiler Include and Link Flags
Include directories are injected globally via `CPPFLAGS`, exposing headers from `third_party/` as well as specialized subdirectories such as `third_party/ELFIO`, `third_party/ftxui/include`, and `third_party/zep/include` `[Makefile:43-69]()`. 

Libraries compiled outside the main source tree (such as LuaJIT) are linked statically using archive paths `[Makefile:111]()`:
```make
LDFLAGS += third_party/luajit/src/libluajit.a
```

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Makefile Build System"]
        B["Submodule Verification"]
        C["Include Path Injection"]
        D["Static Archive Linking"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A --> E["SUBMODULE_SENTINELS"]
        B --> F["third_party/imgui/imgui.h"]
        B --> G["third_party/implot/implot.h"]
        C --> H["CPPFLAGS"]
        H --> I["third_party/ELFIO"]
        H --> J["third_party/zep/include"]
        D --> K["LDFLAGS"]
        K --> L["third_party/luajit/src/libluajit.a"]
    end
```
Sources: `[Makefile:18-69]`, `[Makefile:111]`

---

## 3. MSBuild and Visual Studio Integration

On Windows, dependencies are orchestrated through the Visual Studio solution `[vsprojects/pcsx-redux.sln:1-108]()` and a shared property sheet `[vsprojects/common.props:1-27]()`.

### Solution Structure
The solution `pcsx-redux.sln` organizes projects under a virtual `third_party` solution folder `[vsprojects/pcsx-redux.sln:8-9]`. Individual library projects (e.g., `zlib`, `libuv`, `fmt`, `freetype`, `tracy`, `zep`, `clip`, `libcurl`) are built as static libraries (`.lib`) and consumed by the core emulation and UI modules `[vsprojects/pcsx-redux.sln:10-108]`.

### Global Property Sheets (`common.props`)
All MSBuild targets import `common.props`, which establishes global compiler directives, warning suppression, and include directories across all projects `[vsprojects/common.props:1-27]()`:

```xml
<AdditionalIncludeDirectories>$(SolutionDir)..\;$(SolutionDir)..\src;$(SolutionDir)..\third_party;$(SolutionDir)..\third_party\curl\include;$(SolutionDir)..\third_party\googletest\googletest\include;$(SolutionDir)..\third_party\libuv\include;$(SolutionDir)..\third_party\SDL\include;$(SolutionDir)..\third_party\zep\include;$(SolutionDir)..\third_party\zlib;%(AdditionalIncludeDirectories)</AdditionalIncludeDirectories>
<PreprocessorDefinitions>IMGUI_ENABLE_FREETYPE;ZEP_FEATURE_CPP_FILE_SYSTEM;CURL_STATICLIB;TVG_STATIC=1;%(PreprocessorDefinitions)</PreprocessorDefinitions>
```

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Visual Studio Solution"]
        N2["Global MSBuild Properties"]
        N3["Static Library Projects"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        N1 --> E1["vsprojects/pcsx-redux.sln"]
        N2 --> E2["vsprojects/common.props"]
        E2 --> E3["AdditionalIncludeDirectories"]
        E2 --> E4["PreprocessorDefinitions"]
        N3 --> E5["vsprojects/zlib/zlib.vcxproj"]
        N3 --> E6["vsprojects/libuv/libuv.vcxproj"]
        N3 --> E7["vsprojects/fmt/fmt.vcxproj"]
    end
```
Sources: `[vsprojects/pcsx-redux.sln:1-108]`, `[vsprojects/common.props:1-27]`

---

## 4. Key Third-Party Subsystems in Action

### Asynchronous I/O via libuv
`libuv` provides the event loop implementation used across the emulator core. The `PCSX::System` class instantiates and manages the primary `uv_loop_t` instance for asynchronous workers and background tasks `[src/core/system.cc:43-48]`:

```cpp
PCSX::System::System() : m_loop(new uv_loop_t) { uv_loop_init(m_loop); }

PCSX::System::~System() {
    if (!m_emergencyExit) uv_loop_close(m_loop);
    delete m_loop;
}

uv_loop_t* PCSX::System::getLoop() { return m_loop; }
```

### ELF Parsing via ELFIO
Tools such as `exe2elf` utilize `ELFIO` to construct valid 32-bit little-endian MIPS ELF executables from raw PlayStation `PS-EXE` binaries `[tools/exe2elf/exe2elf.cc:81-97]`:

```cpp
ELFIO::elfio writer;
writer.create(ELFIO::ELFCLASS32, ELFIO::ELFDATA2LSB);
writer.set_os_abi(ELFIO::ELFOSABI_NONE);
writer.set_type(ELFIO::ET_EXEC);
writer.set_machine(ELFIO::EM_MIPS);

ELFIO::section* text = writer.sections.add(".text");
text->set_type(ELFIO::SHT_PROGBITS);
text->set_flags(ELFIO::SHF_ALLOC | ELFIO::SHF_EXECINSTR);
text->set_data(reinterpret_cast<char*>(dataIn.data()), dataIn.size());
text->set_address(memory->lowestAddress());
writer.set_entry(info.pc.value());
writer.save(output.value());
```

### Clipboard and Image Encoding via Clip and STB
The `clip` library incorporates `stb_image` and `stb_image_write` internally to handle clipboard image import and PNG encoding without external system dependencies `[third_party/clip/image.cpp:21-26]`:

```cpp
bool image::export_to_png(const std::string& filename) const {
  if (!is_rgba8888()) return to_rgba8888().export_to_png(filename);
  return stbi_write_png(
    filename.c_str(),
    m_spec.width,
    m_spec.height,
    m_spec.bits_per_pixel / 8,
    data(),
    m_spec.bytes_per_row);
}
```

Sources: `[src/core/system.cc:43-50]`, `[tools/exe2elf/exe2elf.cc:81-97]`, `[third_party/clip/image.cpp:21-26, 102-111]`

---

Sources: `[Makefile:1-169]`, `[.gitmodules:1-116]`, `[vsprojects/pcsx-redux.sln:1-108]`, `[vsprojects/common.props:1-27]`, `[src/core/system.cc:20-50]`, `[tools/exe2elf/exe2elf.cc:20-102]`, `[third_party/clip/image.cpp:1-127]`, `[LICENSES.md:1-71]`

---

# Page: Contributing to PCSX-Redux

# Contributing to PCSX-Redux

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [third_party/.gitignore](third_party/.gitignore)
- [tools/code-format/Dockerfile](tools/code-format/Dockerfile)
- [tools/code-format/format.sh](tools/code-format/format.sh)
- [tools/code-format/run-format.sh](tools/code-format/run-format.sh)
- [tools/code-format/tabremover.c](tools/code-format/tabremover.c)
- [tools/modconv/README.md](tools/modconv/README.md)
- [tools/psyq-obj-parser/README.md](tools/psyq-obj-parser/README.md)

</details>



This document provides a high-level overview of how to contribute to the PCSX-Redux project. PCSX-Redux is a modular PlayStation 1 emulator and development ecosystem that welcomes contributions ranging from UI translations to core C++ emulation, Lua scripting, file handling extensions, and support library data structures.

For detailed technical guides on specific contribution areas, please refer to the child pages linked in each section.

## Contribution Ecosystem Overview

PCSX-Redux bridges the gap between low-level hardware emulation and high-level developer tooling. The following diagram associates key system components with their corresponding code entities to help new contributors navigate the codebase.

### System-to-Code Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        L1["Localization"]
        L2["Scripting"]
        L3["File I/O"]
        L4["Core Emulation"]
    end

    subgraph "Code Entity Space"
        E1["i18n/pcsx-redux.pot"]
        E2["src/core/pcsxlua.cc"]
        E3["src/support/file.h"]
        E4["src/core/psxemulator.cc"]
        E5["src/lua/luawrapper.h"]
    end

    L1 -.-> E1
    L2 -.-> E2
    L2 -.-> E5
    L3 -.-> E3
    L4 -.-> E4
```
Sources: [src/core/pcsxlua.cc:20-30](), [src/support/file.h:55-60](), [src/lua/luawrapper.h:1-20]()

## Code Style and Formatting Tooling

Contributions must adhere to the project's coding guidelines, targeting C++20 and ensuring compatibility across supported platforms [CONTRIBUTING.md:43-47](). Code formatting is strictly enforced using `clang-format` for C++ files and `lua-format` for Lua scripts [tools/code-format/run-format.sh:10-19](). 

The repository provides automated tooling under `tools/exec/` and `tools/code-format/` to normalize line endings (`fromdos`), remove trailing tabs (`tabremover.c`), and apply consistent formatting [tools/code-format/run-format.sh:3-19](). Contributors can run these helper scripts before submitting pull requests to ensure style compliance.

### Formatting Pipeline Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        N1["CodeFormatting"]
        N2["ContributionGuidelines"]
    end

    subgraph "Code Entity Space"
        E1["tools/code-format/run-format.sh"]
        E2["tools/code-format/tabremover.c"]
        E3["CONTRIBUTING.md"]
    end

    N1 -.-> E1
    N1 -.-> E2
    N2 -.-> E3
```
Sources: [tools/code-format/run-format.sh:1-31](), [tools/code-format/tabremover.c:13-117](), [CONTRIBUTING.md:43-50]()

## Localization

PCSX-Redux uses GNU gettext for internationalization. Contributors can help translate the emulator's interface by editing `.po` files or using localization workflows. The project supports multiple languages via translation templates and runtime hash lookups.

For details, see [Localization](#7.1).

Sources: [i18n/pcsx-redux.pot:1-20](), [i18n/fr.po:1-15]()

## Lua Scripting

The emulator provides a powerful LuaJIT-based scripting engine that allows users to extend the GUI, automate debugging, and interact with the emulated hardware. This is achieved through C++ binding systems (`LuaWrapper`) and FFI definitions (`pcsxffi`).

For details, see [Lua Scripting](#7.2).

Sources: [src/core/pcsxlua.cc:137-171](), [src/lua/luawrapper.h:1-20]()

## File Handling and Extensions

The support library provides a robust abstraction for file operations, handling disk I/O, asynchronous libuv streams, memory buffer wrappers, binary parsing structures, and compression utilities.

For details, see [File Handling and Extensions](#7.3).

Sources: [src/support/file.h:47-112](), [src/support/uvfile.cc:70-128]()

## Support Library Data Structures

The codebase implements a variety of reusable data structures and primitives in `src/support`, including intrusive containers, circular buffers, event buses, and settings managers.

For details, see [Support Library Data Structures](#7.4).

Sources: [src/support/file.h:55-60]()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSES.md](LICENSES.md)
- [Makefile](Makefile)
- [i18n/el.po](i18n/el.po)
- [i18n/es_ES.po](i18n/es_ES.po)
- [i18n/fr.po](i18n/fr.po)
- [i18n/pcsx-redux.pot](i18n/pcsx-redux.pot)
- [i18n/pt_BR.po](i18n/pt_BR.po)
- [i18n/sv.po](i18n/sv.po)
- [i18n/uk.po](i18n/uk.po)
- [i18n/zh_CN.po](i18n/zh_CN.po)
- [src/core/system.cc](src/core/system.cc)
- [src/support/djbhash.h](src/support/djbhash.h)
- [vsprojects/common.props](vsprojects/common.props)
- [vsprojects/pcsx-redux.sln](vsprojects/pcsx-redux.sln)

</details>



## Purpose and Scope

The localization subsystem in PCSX-Redux provides multi-language support for the user interface, error messages, and debugger dialogs. Built around standard GNU gettext Portable Object (`.po`) files and a custom high-performance parser with DJB hashing [src/core/system.cc:109](), the localization framework enables seamless runtime switching between supported languages (`de`, `el`, `es_ES`, `fr`, `hi`, `it`, `mt`, `ja`, `pl`, `pt_BR`, `sv`, `uk`, `zh_CN`) [src/core/system.cc:52-107]().

This document covers the architectural layout of translation files, character range and font requirements for non-Latin alphabets, the implementation details of `PCSX::System::loadLocale` [src/core/system.cc:109](), and the maintenance workflow.

---

## Localization Architecture and PO Files

PCSX-Redux relies on `.po` files stored in the `i18n/` directory. The master template `i18n/pcsx-redux.pot` aggregates all translatable strings extracted from C++ source files across `src/core/`, `src/gui/`, and `src/cdrom/`.

```mermaid
graph TB
    subgraph "Source Space"
        SF["C++ Source Files<br/>src/core/*.cc<br/>src/gui/widgets/*.cc"]
    end
    
    subgraph "Template Space"
        POT["pcsx-redux.pot<br/>Template File"]
    end
    
    subgraph "Translation Space"
        PO_FR["fr.po<br/>French"]
        PO_ES["es_ES.po<br/>Spanish"]
        PO_UK["uk.po<br/>Ukrainian"]
    end
    
    SF -->|"Extraction"| POT
    POT -->|"Sync"| PO_FR
    POT -->|"Sync"| PO_ES
    POT -->|"Sync"| PO_UK
```

Sources: [i18n/pcsx-redux.pot:1-10](), [i18n/fr.po:1-20](), [i18n/es_ES.po:1-25](), [i18n/uk.po:1-22]()

### Translation File Structure

Translation entries consist of optional context (`msgctxt`), original message keys (`msgid`), and translated values (`msgstr`), along with comment blocks marking fuzzy states or source file references:

| Field / Attribute | Description | Code / File Reference |
|-------------------|-------------|------------------------|
| `msgctxt` | Context specifier to disambiguate identical keys (e.g., breakpoint types). | [i18n/fr.po:206-208]() |
| `msgid` | English source string serving as the hash lookup key. | [i18n/fr.po:53]() |
| `msgstr` | Localized translation string. | [i18n/fr.po:54]() |
| `#, fuzzy` | Comment flag indicating a translation requires human review after template updates. | [src/core/system.cc:146]() |

Sources: [i18n/fr.po:205-218](), [src/core/system.cc:143-146]()

---

## Available Languages and Font Character Ranges

Languages with non-Latin scripts (such as Greek, Ukrainian, Hindi, and Chinese) require specific ImGui font ranges or external font files loaded during initialization (`PCSX::System::LOCALES`) [src/core/system.cc:52-107]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        LocMap["PCSX::System::LOCALES<br/>src/core/system.cc"]
        GreekRange["c_greekRanges<br/>src/core/system.cc:33"]
        CyrillicRange["Range::CYRILLIC<br/>src/core/system.cc:99"]
        ChineseRange["Range::CHINESE_FULL<br/>src/core/system.cc:104"]
        HindiFont["NotoSansDevanagari-Regular.ttf<br/>src/core/system.cc:71"]
    end
    
    subgraph "Natural Language Space"
        Greek["Ellinika (el)"]
        Ukrainian["Ukrainska (uk)"]
        Chinese["Zhongwen (zh_CN)"]
        Hindi["Hindi (hi)"]
    end
    
    Greek --> GreekRange
    Ukrainian --> CyrillicRange
    Chinese --> ChineseRange
    Hindi --> HindiFont
    
    LocMap --> Greek
    LocMap --> Ukrainian
    LocMap --> Chinese
    LocMap --> Hindi
```

Sources: [src/core/system.cc:33-107]()

### Supported Locales and Range Definitions

| Language Name | Locale Code | Font / Range Specifier | Source Definition |
|---------------|-------------|------------------------|-------------------|
| Deutsch | `de.po` | Default Latin | [src/core/system.cc:54-56]() |
| Ellinika | `el.po` | `c_greekRanges` (`0x0370`-`0x03ff`) | [src/core/system.cc:58-60]() |
| Français | `fr.po` | `c_frenchRanges` | [src/core/system.cc:66-68]() |
| Hindi | `hi.po` | `NotoSansDevanagari-Regular.ttf` + Supplemental ranges | [src/core/system.cc:70-72]() |
| Ukrainska | `uk.po` | `Range::CYRILLIC` | [src/core/system.cc:98-100]() |
| Zhongwen | `zh_CN.po` | `NotoSansSC-Regular.otf` + `Range::CHINESE_FULL` | [src/core/system.cc:102-106]() |

Sources: [src/core/system.cc:31-107]()

---

## The `loadLocale` Parser and DJB Hashing

Instead of linking heavy gettext libraries at runtime, PCSX-Redux implements a custom PO file parser (`PCSX::System::loadLocale`) [src/core/system.cc:109]() that reads `.po` files line-by-line, parses contexts and string literals, computes a 64-bit DJB hash (`uint64_t`) for each lookup key, and populates an in-memory hash map (`std::map<uint64_t, std::string>`) [src/core/system.cc:133]().

```mermaid
flowchart TD
    Start["Open Locale File<br/>PosixFile(path)"] --> ReadLoop["Read Character Stream<br/>in->getc()"]
    ReadLoop --> CheckLine{"Line Type?"}
    
    CheckLine -->|"Comment (#)"| ParseComment["Detect #, fuzzy<br/>set fuzzy = true"]
    CheckLine -->|"String (\"\")"| ParseString["Parse quoted string<br/>handle hex escapes \\xNN"]
    CheckLine -->|"State Machine"| StateMachine["Update State:<br/>WAITING_MSGID / WAITING_MSGSTR"]
    
    StateMachine -->|"Entry Complete"| ComputeHash["Compute DJB Hash<br/>of msgid / msgctxt"]
    ComputeHash --> StoreMap["Store in locale map<br/>std::map<uint64_t, std::string>"]
    StoreMap --> ReadLoop
```

Sources: [src/core/system.cc:109-194](), [src/support/djbhash.h:1()]()

### Parser State Machine Details

The parser steps through distinct operational states:
1. `WAITING_MSGIDTOKEN`: Awaiting the start of a new translation block (`msgid`).
2. `WAITING_MSGCTXT`: Parsing context (`msgctxt`) if present.
3. `WAITING_MSGID`: Accumulating continuation lines for `msgid`.
4. `WAITING_MSGSTRTOKEN`: Awaiting `msgstr`.
5. `WAITING_MSGSTR`: Accumulating translation string data.

Fuzzy entries (`#, fuzzy`) are skipped or flagged so that incomplete translations do not corrupt the user interface strings [src/core/system.cc:146]().

Sources: [src/core/system.cc:122-134]()

---

## Regeneration and Maintenance Workflow (`regen-i18n`)

Translation templates are synchronized with source code annotations via standard gettext utilities configured in the project's build automation.

```mermaid
graph LR
    CodeChanges["Source Code Updates<br/>_() macros"] --> XGetText["xgettext Extraction"]
    XGetText --> POT["pcsx-redux.pot"]
    POT --> MsgMerge["msgmerge tool"]
    ExistingPO["Existing PO Files<br/>i18n/*.po"] --> MsgMerge
    MsgMerge --> UpdatedPO["Updated PO Files"]
```

Sources: [i18n/pcsx-redux.pot:1-15]()

### Contributing Translations

To contribute or update a language:
1. Locate or create the target translation file under `i18n/<locale>.po`.
2. Ensure header metadata includes proper character set definitions (`Content-Type: text/plain; charset=UTF-8`) and correct plural forms [src/i18n/fr.po:10-25]().
3. Translate `msgstr` entries corresponding to `msgid` prompts.
4. Verify rendering compatibility for non-Latin scripts by ensuring appropriate ImGui font ranges are registered in `PCSX::System::LOCALES` [src/core/system.cc:52-107]().

Sources: [i18n/fr.po:1-25](), [src/core/system.cc:52-107]()

---

# Page: Lua Scripting

# Lua Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cputrace.cc](src/core/cputrace.cc)
- [src/core/cputrace.h](src/core/cputrace.h)
- [src/core/eventslua.cc](src/core/eventslua.cc)
- [src/core/pcsxffi.lua](src/core/pcsxffi.lua)
- [src/core/pcsxlua.cc](src/core/pcsxlua.cc)
- [src/gui/imguiextraffi.lua](src/gui/imguiextraffi.lua)
- [src/gui/imguisafe.lua](src/gui/imguisafe.lua)
- [src/gui/luaimguiextra.cc](src/gui/luaimguiextra.cc)
- [src/gui/luaimguiextra.h](src/gui/luaimguiextra.h)
- [src/gui/widgets/cputrace.cc](src/gui/widgets/cputrace.cc)
- [src/gui/widgets/cputrace.h](src/gui/widgets/cputrace.h)
- [src/gui/widgets/luaeditor.cc](src/gui/widgets/luaeditor.cc)
- [src/gui/widgets/luaeditor.h](src/gui/widgets/luaeditor.h)
- [src/gui/widgets/shader-editor.cc](src/gui/widgets/shader-editor.cc)
- [src/gui/widgets/shader-editor.h](src/gui/widgets/shader-editor.h)
- [src/gui/widgets/vram-viewer.cc](src/gui/widgets/vram-viewer.cc)
- [src/gui/widgets/vram-viewer.h](src/gui/widgets/vram-viewer.h)
- [src/lua/bitshim.lua](src/lua/bitshim.lua)
- [src/lua/clibs.lua](src/lua/clibs.lua)
- [src/lua/extra.cc](src/lua/extra.cc)
- [src/lua/extra.h](src/lua/extra.h)
- [src/lua/extra.lua](src/lua/extra.lua)
- [src/lua/fileffi-cdef.lua](src/lua/fileffi-cdef.lua)
- [src/lua/fileffi.lua](src/lua/fileffi.lua)
- [src/lua/fileffimeta.lua](src/lua/fileffimeta.lua)
- [src/lua/luafile.cc](src/lua/luafile.cc)
- [src/lua/luawrapper.cc](src/lua/luawrapper.cc)
- [src/lua/luawrapper.h](src/lua/luawrapper.h)
- [src/main/complain-wasm.cc](src/main/complain-wasm.cc)
- [src/support/typestring-wrapper.h](src/support/typestring-wrapper.h)
- [tests/lua/basic.lua](tests/lua/basic.lua)
- [tests/lua/callguest.lua](tests/lua/callguest.lua)
- [tests/pcsxrunner/cputrace.cc](tests/pcsxrunner/cputrace.cc)
- [third_party/pprint.lua/pprint-internals.lua](third_party/pprint.lua/pprint-internals.lua)
- [third_party/pprint.lua/pprint.lua](third_party/pprint.lua/pprint.lua)
- [vsprojects/Lua/Lua.vcxproj](vsprojects/Lua/Lua.vcxproj)
- [vsprojects/Lua/Lua.vcxproj.filters](vsprojects/Lua/Lua.vcxproj.filters)
- [vsprojects/Lua/packages.config](vsprojects/Lua/packages.config)
- [vsprojects/gui/packages.config](vsprojects/gui/packages.config)

</details>



PCSX-Redux provides a robust Lua scripting environment built on LuaJIT, allowing developers and users to extend the emulator, automate debugging tasks, inspect memory and CPU states, create custom ImGui interfaces, and manipulate files or ISO images dynamically. The scripting architecture bridges low-level C++ emulator subsystems with high-level Lua scripts via a custom wrapper class (`PCSX::Lua`) and LuaJIT Foreign Function Interface (FFI) definitions.

Sources: [src/lua/luawrapper.h:38-45](), [src/core/pcsxlua.cc:20-38](), [src/core/pcsxffi.lua:1-124]()

---

## 1. LuaWrapper C++ Binding System

The core C++ abstraction for managing the Lua Virtual Machine is the `PCSX::Lua` class defined in `src/lua/luawrapper.h` and implemented in `src/lua/luawrapper.cc`. It encapsulates a `lua_State*` pointer and provides safe stack manipulation, error handling wrappers, and custom type bindings.

- **Stack & Context Management**: Methods like `push()`, `pop()`, `getfield()`, `setfield()`, and `checkstack()` manage the Lua stack safely [src/lua/luawrapper.h:93-178]() with automatic stack overflow prevention.
- **Exception Bridging**: The default call wrapper (`callwrap` in [src/lua/luawrapper.cc:24-32]()) catches C++ standard exceptions thrown inside bound C functions and safely converts them into Lua runtime errors via `L.error()` [src/lua/luawrapper.cc:29-30]().
- **Lambda Bindings**: C++ `std::function<int(PCSX::Lua)>` lambdas can be pushed directly onto the Lua stack as C closures using custom userdata allocation with proper `__gc` metamethod cleanup [src/lua/luawrapper.cc:174-194]().

Title: LuaWrapper C++ Binding Architecture
```mermaid
graph TD
    subgraph "C++ Core"
        LuaClass["PCSX::Lua<br/>src/lua/luawrapper.h"]
        CallWrap["callwrap()<br/>src/lua/luawrapper.cc"]
    end
    
    subgraph "Lua VM"
        LuaState["lua_State* L"]
        Stack["Lua Stack"]
        Registry["Lua Registry"]
    end
    
    subgraph "Bound Functions"
        Lambda["std::function Lambda<br/>src/lua/luawrapper.cc"]
        CFunction["lua_CFunction"]
    end
    
    LuaClass --> LuaState
    LuaClass --> Stack
    LuaClass --> Registry
    CallWrap --> CFunction
    Lambda --> LuaClass
```
Sources: [src/lua/luawrapper.h:38-192](), [src/lua/luawrapper.cc:24-194]()

---

## 2. The `pcsxffi` FFI Interface & Core Bindings

Low-level emulator features—such as CPU registers, memory pointers, breakpoints, CPU tracing, and screenshots—are exposed to Lua through FFI declarations in `src/core/pcsxffi.lua` backed by exported C functions in `src/core/pcsxlua.cc`.

Title: Natural Language to Code Entity Space - PCSX FFI Binding
```mermaid
graph LR
    subgraph "Natural Language / Script Space"
        LuaGetRegs["PCSX.getRegisters()"]
        LuaMemPtr["PCSX.getMemPtr()"]
        LuaAddBp["PCSX.addBreakpoint()"]
    end
    
    subgraph "FFI Layer [src/core/pcsxffi.lua]"
        FFIRegs["getRegisters()<br/>src/core/pcsxffi.lua:58"]
        FFIMem["getMemPtr()<br/>src/core/pcsxffi.lua:54"]
        FFIBp["addBreakpoint()<br/>src/core/pcsxffi.lua:62"]
    end
    
    subgraph "C++ Implementation [src/core/pcsxlua.cc]"
        CPURegs["&PCSX::g_emulator->m_cpu->m_regs<br/>src/core/pcsxlua.cc:50"]
        WRAMPtr["PCSX::g_emulator->m_mem->m_wram<br/>src/core/pcsxlua.cc:46"]
        DebugAddBp["PCSX::g_emulator->m_debug->addBreakpoint()<br/>src/core/pcsxlua.cc:64"]
    end
    
    LuaGetRegs --> FFIRegs
    LuaMemPtr --> FFIMem
    LuaAddBp --> FFIBp
    
    FFIRegs --> CPURegs
    FFIMem --> WRAMPtr
    FFIBp --> DebugAddBp
```
Sources: [src/core/pcsxffi.lua:53-66](), [src/core/pcsxlua.cc:37-77]()

- **Registers & Memory**: `getRegisters()` returns a pointer to `psxRegisters` wrapped with a custom metatag to intercept read/write operations (e.g., writing to `.pc` correctly flushes pending branches in delay slots) [src/core/pcsxffi.lua:129-138]() [src/core/pcsxlua.cc:50]().
- **Breakpoints**: `addBreakpoint()` sets execution, read, or write watchpoints with optional custom Lua callback invokers [src/core/pcsxffi.lua:156-198]() [src/core/pcsxlua.cc:55-76]().
- **CPU Trace**: Bulk-copies trace buffers or exports text traces via `readCpuTrace()` [src/core/pcsxlua.cc:123-131]() and `exportCpuTraceText()` [src/core/pcsxlua.cc:133-137]().

Sources: [src/core/pcsxffi.lua:18-124](), [src/core/pcsxlua.cc:37-147]()

---

## 3. File, Zlib, GL, ISO, and ADPCM Bindings

Extended support libraries provide comprehensive bindings for file input/output, compression, OpenGL operations, and audio encoding:

- **File I/O (`fileffi.lua` & `luafile.cc`)**: Encapsulates `PCSX::UvFile` (libuv asynchronous files), `BufferFile` (memory buffers), and `SubFile` ranges [src/lua/luafile.cc:44-79](). Supports `read()`, `write()`, `readAt()`, seek/tell operations, and Slice integration [src/lua/fileffi.lua:28-118]() [src/lua/luafile.cc:83-114]().
- **Zlib Compression (`zlibffi.cc`)**: Exposes zlib compression and decompression routines for save states and compressed assets.
- **OpenGL Bindings (`glffi.cc`)**: Full OpenGL function table bindings generated to allow custom rendering passes, shader tests, and VRAM visualization.
- **Support Libraries**: Host-side support libraries (`src/supportpsx/`) provide Lua-based MIPS assemblers, ISO9660 builders, ADPCM encoders, and DCT/MDEC helpers.

Sources: [src/lua/fileffi.lua:28-140](), [src/lua/luafile.cc:32-150](), [vsprojects/Lua/Lua.vcxproj:21-30]()

---

## 4. Event System via `eventslua`

The event subsystem (`src/core/eventslua.cc`) exposes internal emulator events to Lua scripts, enabling reactive scripting.

- **Listener Registration**: `PCSX.Events.createEventListener(eventName, callback)` listens to C++ `EventBus` signals such as `Events::Quitting`, `Events::IsoMounted`, `Events::GPU::VSync`, and `Events::ExecutionFlow::Pause` [src/core/eventslua.cc:184-210]().
- **Coroutine Wrapping**: When an event fires, the C++ listener marshals event parameters into a Lua table [src/core/eventslua.cc:28-83]() and executes the callback inside an isolated Lua thread/coroutine [src/core/eventslua.cc:100-121]().
- **Garbage Collection Cleanup**: Proxies tied to C++ `PCSX::EventBus::Listener` instances use `__gc` metamethods to automatically unreference the Lua callback and delete the underlying C++ listener when garbage collected [src/core/eventslua.cc:125-164]().

Title: Event Dispatch and Coroutine Flow
```mermaid
graph TD
    subgraph "C++ EventBus"
        EventBusSignal["PCSX::EventBus::signal()"]
        CppListener["PCSX::EventBus::Listener"]
    end
    
    subgraph "Events Lua Binding [src/core/eventslua.cc]"
        PushEvent["pushEvent(L, e)<br/>Marshals C++ struct to Lua table"]
        LuaThread["L.thread(true)<br/>Coroutine Creation"]
        LuaCall["L.pcall(1)<br/>Executes Lua Callback"]
    end
    
    subgraph "Lua Script"
        ScriptCallback["user_callback(eventData)"]
    end
    
    EventBusSignal --> CppListener
    CppListener --> PushEvent
    PushEvent --> LuaThread
    LuaThread --> LuaCall
    LuaCall --> ScriptCallback
```
Sources: [src/core/eventslua.cc:28-121](), [src/core/eventslua.cc:169-215]()

---

## 5. ImGui and ImPlot Bindings

PCSX-Redux embeds comprehensive ImGui and ImPlot bindings to let Lua scripts render custom diagnostic and user interface windows.

- **Generated Bindings**: Automatically generated ImGui bindings provide access to core UI creation functions (`imgui.Begin`, `imgui.Button`, `imgui.PlotLines`, etc.).
- **Extended Helpers (`luaimguiextra.cc`)**: Adds convenience wrappers for `std::string` input text handling, custom drawing lists, and texture management [src/gui/luaimguiextra.cc:106-180]().

Sources: [src/gui/luaimguiextra.cc:106-180]()

---

## 6. Zep-based Lua Editor and Shader Editor

The emulator includes a built-in graphical script and shader editor powered by the Zep text editor component [src/gui/widgets/shader-editor.h:29-88]().

- **Lua Editor Widget**: Allows users to write, load, and execute Lua scripts interactively within the emulator workspace.
- **Shader Editor Integration**: `ShaderEditor` (`src/gui/widgets/shader-editor.cc`) combines vertex shaders, pixel shaders, and a Lua invoker script (`c_defaultLuaInvoker`) [src/gui/widgets/shader-editor.cc:101-143]() to customize VRAM visualization and post-processing filters live.
- **Environment Sandboxing**: Lua invoker scripts execute within sandboxed local environments where global variable modifications are isolated, and environment states are cleanly re-initialized upon recompilation [src/gui/widgets/shader-editor.cc:101-106]().

Sources: [src/gui/widgets/shader-editor.cc:35-143](), [src/gui/widgets/shader-editor.h:39-116](), [src/gui/widgets/vram-viewer.cc:37-192]()

---

# Page: File Handling and Extensions

# File Handling and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/pio-cart.cc](src/core/pio-cart.cc)
- [src/core/pio-cart.h](src/core/pio-cart.h)
- [src/gui/resources-unix.cc](src/gui/resources-unix.cc)
- [src/gui/widgets/handlers.cc](src/gui/widgets/handlers.cc)
- [src/gui/widgets/pio-cart.cc](src/gui/widgets/pio-cart.cc)
- [src/support/binstruct.h](src/support/binstruct.h)
- [src/support/ffmpeg-audio-file.cc](src/support/ffmpeg-audio-file.cc)
- [src/support/ffmpeg-audio-file.h](src/support/ffmpeg-audio-file.h)
- [src/support/file.cc](src/support/file.cc)
- [src/support/file.h](src/support/file.h)
- [src/support/slice.h](src/support/slice.h)
- [src/support/uvfile.cc](src/support/uvfile.cc)
- [src/support/uvfile.h](src/support/uvfile.h)
- [src/support/version-linux.cc](src/support/version-linux.cc)
- [src/support/version-macos.cc](src/support/version-macos.cc)
- [src/support/version-windows.cc](src/support/version-windows.cc)
- [src/support/version.cc](src/support/version.cc)
- [src/support/version.h](src/support/version.h)
- [src/support/zfile.cc](src/support/zfile.cc)
- [src/support/zfile.h](src/support/zfile.h)
- [src/support/zip.cc](src/support/zip.cc)
- [src/support/zip.h](src/support/zip.h)
- [tests/support/binstruct.cc](tests/support/binstruct.cc)
- [tests/support/uvfifolistener.cc](tests/support/uvfifolistener.cc)

</details>



## Purpose and Scope
This page details the file handling system in PCSX-Redux, which provides a unified abstraction for accessing data from various sources including local files, memory buffers, network streams, and downloaded URLs. The system supports synchronous and asynchronous operations via `libuv` and `libcurl`, binary structure parsing with `BinStruct`, memory-safe buffer management with `Slice`, compression support via `Zip` and `ZFile`, FFmpeg audio streaming, and resource/version lookup helpers.

Sources: [src/support/file.h:27-46](), [src/support/uvfile.h:26-48](), [src/support/binstruct.h:27-40]()

## Core File Abstraction

The file handling system is built around the `File` base class (`[src/support/file.h:60-104]()`), which provides a unified interface for reading and writing data regardless of the underlying source. The system supports four primary file types (`[src/support/file.h:62]`) that determine available operations:

| File Type | Read | Write | Seek | Use Case |
|-----------|------|-------|------|----------|
| `RO_STREAM` | ✓ | ✗ | ✗ | Network streams, pipes |
| `RW_STREAM` | ✓ | ✓ | ✗ | Bidirectional streams |
| `RO_SEEKABLE` | ✓ | ✗ | ✓ | Read-only files, archives |
| `RW_SEEKABLE` | ✓ | ✓ | ✓ | Regular files, memory buffers |

### File Class Hierarchy

```mermaid
classDiagram
    class File {
        +FileType m_filetype
        +read(void* dest, size_t size)
        +write(const void* src, size_t size)
        +rSeek(ssize_t pos, int wheel)
        +wSeek(ssize_t pos, int wheel)
        +size()
        +eof()
        +close()
    }
    
    class PosixFile {
        +FILE* m_handle
        +std::filesystem::path m_filename
        +PosixFile(filename)
        +PosixFile(filename, FileOps::Create)
    }
    
    class BufferFile {
        +uint8_t* m_data
        +size_t m_size
        +BufferFile(void* data, size_t size)
        +BufferFile(Slice&& slice)
    }
    
    class UvFile {
        +uv_file m_handle
        +uint8_t* m_cache
        +bool m_download
        +UvFile(filename)
        +UvFile(url, DownloadUrl)
    }
    
    class SubFile {
        +IO~File~ m_file
        +size_t m_start
        +size_t m_size
        +SubFile(file, start, size)
    }
    
    File <|-- PosixFile
    File <|-- BufferFile
    File <|-- UvFile
    File <|-- SubFile
```

Sources: [src/support/file.h:60-104](), [src/support/uvfile.h:146-176]()

### Type-Safe Reference Counting: `IO<T>`
The `IO<T>` template provides a reference-counted wrapper around `File` objects (`[src/support/file.h:57-58]()`). It ensures that files are properly closed and memory is freed when the last reference drops, supporting transparent pointer-to-member access via overloaded operators.

```mermaid
graph TD
    IOTemplate["IO&lt;T&gt; Template"] --> AddRef["addRef()"]
    IOTemplate --> Release["delRef() -> close() & delete"]
    IOTemplate --> Overload["operator->()"]
    Overload --> FileMethods["File Subclass Methods"]
```

Sources: [src/support/file.h:57-58]()

## File Implementation Types

### PosixFile - Standard Filesystem Access
`PosixFile` provides traditional filesystem access using standard C library functions (`[src/support/file.cc:168-214]()`). It supports multiple opening modes via `FileOps` enumerations:
- `FileOps::Create`: Opens or creates for appending (`ab+`) [src/support/file.cc:191]().
- `FileOps::Truncate`: Creates and truncates (`wb+`) [src/support/file.cc:195]().
- `FileOps::ReadWrite`: Opens an existing file for read/write (`rb+`) [src/support/file.cc:199]().
- On Windows, paths are converted to wide strings via `MultiByteToWideChar` and `_wfopen` (`[src/support/file.cc:175-184]()`).

Sources: [src/support/file.cc:168-214]()

### BufferFile - In-Memory Operations
`BufferFile` operates on memory buffers (`[src/support/file.cc:36-74]()`) with several memory strategies:
- **Reference / Borrow mode**: Points to external memory without ownership [src/support/file.cc:55]()
- **Copy mode**: Allocates and copies provided data for read-write operations [src/support/file.cc:41]()
- **Acquire mode**: Takes ownership of provided memory pointers [src/support/file.cc:49]()
- **Slice wrapping**: Constructs seekable file streams directly from `Slice` objects [src/support/file.cc:71]()

Sources: [src/support/file.cc:36-74]()

### SubFile - File Slicing
`SubFile` provides a view into a sub-region of another file stream, allowing read, write, and seek operations within a bounded offset range without duplicating underlying file descriptors.

Sources: [src/support/file.h]()

## Memory and Buffer Management

### Slice - Smart Memory Buffers
The `Slice` class manages memory blocks supporting four internal storage variants (`[src/support/slice.h:44-186]()`):

| Storage Type | Mechanism | Efficiency |
|--------------|-----------|------------|
| `Inlined` | Data stored directly inside the `Slice` variant object | Optimal for small payloads (< 16 bytes) [src/support/slice.h:120]() |
| `Owned` | Dynamic heap allocation with automatic `free()` [src/support/slice.h:124]() | Standard dynamic data buffers |
| `Borrowed` | Non-owning pointer to external memory [src/support/slice.h:146]() | Zero-copy views over existing buffers |
| `std::string` | `std::string` integration [src/support/slice.h:53]() | Direct interoperability with string streams |

Sources: [src/support/slice.h:44-186]()

### BinStruct - Binary Parsing
The `BinStruct` namespace provides declarative binary structure serialization and deserialization (`[src/support/binstruct.h:27-100]()`). Fields inherit from `BasicFieldType`, mapping integral types with explicit endianness (`std::endian::little` or `std::endian::big`) to streamline binary file and packet parsing.

```mermaid
graph LR
    BinStruct["BinStruct Namespace"] --> BasicField["BasicFieldType&lt;wireType, endianess&gt;"]
    BasicField --> IntTypes["Int8, Int16, Int32, UInt32, etc."]
    BasicField --> BEIntTypes["BEInt16, BEInt32, BEUInt32, etc."]
    BinStruct --> NString["NString (Length-prefixed string)"]
    BinStruct --> CString["CString&lt;S&gt; (Padded fixed string)"]
    BinStruct --> RepeatedField["RepeatedField&lt;FieldType, Name, N&gt;"]
```

Sources: [src/support/binstruct.h:42-145]()

## Asynchronous File Operations (`UVFile`)

`UvFile` and `UvThreadOp` implement asynchronous file and network I/O using `libuv` and `libcurl` (`[src/support/uvfile.h:46-176]()`, `[src/support/uvfile.cc:38-168]()`). A background thread runs a dedicated `uv_loop_t` instance, processing off-thread requests via a lock-free `ConcurrentQueue` (`[src/support/uvfile.cc:53-133]()`).

```mermaid
graph TD
    MainThread["Main Thread"] --> Enqueue["UvThreadOp::request(functor)"]
    Enqueue --> Queue["ConcurrentQueue&lt;UvRequest&gt;"]
    Queue --> AsyncKicker["uv_async_send(&s_kicker)"]
    AsyncKicker --> UvThread["Dedicated UV Worker Thread"]
    UvThread --> UvLoop["uv_loop_t Event Loop"]
    UvLoop --> FileIO["uv_fs_* Async File Operations"]
    UvLoop --> NetIO["curl_multi_* Network Downloads"]
```

Sources: [src/support/uvfile.h:46-144](), [src/support/uvfile.cc:53-133]()

## Compression and Audio Subsystems

### Compression (`Zip` and `ZFile`)
- **`ZipArchive`**: Inspects, iterates, and extracts files from ZIP archives (`[src/support/zip.cc]`, `[src/support/zip.h]`). Used heavily during self-update routines on Windows and Linux (`[src/support/version-windows.cc:43]`, `[src/support/version-linux.cc:44]()`).
- **`ZFile`**: Wraps underlying `File` instances with transparent zlib compression or decompression during stream reads and writes (`[src/support/zfile.cc]`, `[src/support/zfile.h]`).

Sources: [src/support/version-windows.cc:43-121](), [src/support/version-linux.cc:44-55]()

### FFmpeg Audio Files (`FFmpegAudioFile`)
`FFmpegAudioFile` wraps `libavcodec`, `libavformat`, and `libswresample` to decode compressed audio formats (such as compressed CD audio tracks) on-the-fly into raw PCM streams (`[src/support/ffmpeg-audio-file.cc:44-120]()`). It maps custom `File` instances to `AVIOContext` callbacks for unified stream integration.

Sources: [src/support/ffmpeg-audio-file.cc:44-120]()

## Resource and Version Lookup Helpers

- **Resources**: Platform-specific resource loaders locate application assets (such as `pcsx-redux.ico` icons) via `g_system->findResource(...)` and parse binary headers (`[src/gui/resources-unix.cc:26-55]()`).
- **VersionInfo and Update**: `VersionInfo::loadFromFile` parses JSON version metadata, and `Update` manages asynchronous catalog checks and package downloads via `UvFile` (`[src/support/version.cc:40-153]()`). Platform updaters apply updates using PowerShell scripts on Windows (`[src/support/version-windows.cc:36-156]()`) or file staging on Linux (`[src/support/version-linux.cc:40-70]()`).

Sources: [src/gui/resources-unix.cc:26-55](), [src/support/version.cc:40-153](), [src/support/version-windows.cc:36-156]()

---

# Page: Support Library Data Structures

# Support Library Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/support/circular.h](src/support/circular.h)
- [src/support/coroutine.h](src/support/coroutine.h)
- [src/support/eventbus.h](src/support/eventbus.h)
- [src/support/hashtable.h](src/support/hashtable.h)
- [src/support/list.h](src/support/list.h)
- [src/support/protobuf.h](src/support/protobuf.h)
- [src/support/sharedmem-unix.cc](src/support/sharedmem-unix.cc)
- [src/support/sharedmem-windows.cc](src/support/sharedmem-windows.cc)
- [src/support/sharedmem.h](src/support/sharedmem.h)
- [src/support/tree.h](src/support/tree.h)
- [tests/lua/gpudump-roundtrip.lua](tests/lua/gpudump-roundtrip.lua)
- [tests/pcsxrunner/gpudump.cc](tests/pcsxrunner/gpudump.cc)
- [tests/pcsxrunner/rumble.cc](tests/pcsxrunner/rumble.cc)
- [tests/pcsxrunner/sstate-v4.cc](tests/pcsxrunner/sstate-v4.cc)
- [tests/support/circular.cc](tests/support/circular.cc)
- [tests/support/eventbus.cc](tests/support/eventbus.cc)
- [tests/support/hashtable.cc](tests/support/hashtable.cc)
- [tests/support/list.cc](tests/support/list.cc)
- [tests/support/protobuf-fieldptr.cc](tests/support/protobuf-fieldptr.cc)
- [tests/support/tree.cc](tests/support/tree.cc)
- [third_party/cq/concurrent_queue.h](third_party/cq/concurrent_queue.h)
- [third_party/cq/reclaimer.cc](third_party/cq/reclaimer.cc)
- [third_party/cq/reclaimer.h](third_party/cq/reclaimer.h)
- [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters](vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters)
- [vsprojects/tests/support/testsupport.vcxproj](vsprojects/tests/support/testsupport.vcxproj)

</details>



## Purpose and Scope

The PCSX-Redux support library, located in `src/support/`, provides a collection of reusable, high-performance data structures, synchronization primitives, communication mechanisms, and serialization tools. These components form the foundational building blocks for the emulator core, graphical user interface, debugging infrastructure, and testing harness. 

This page documents the internal architecture, API contracts, and implementation details of these primitives, focusing on zero-allocation intrusive containers, thread-safe buffers, coroutine wrappers, event-driven buses, and lightweight Protobuf serialization.

---

## 1. Intrusive Data Structures

PCSX-Redux makes heavy use of intrusive data structures (`List`, `Tree`, and `HashTable`) defined under the `PCSX::Intrusive` namespace. Unlike standard STL containers that manage node memory internally via allocators, intrusive containers require objects to inherit from a container-specific `Node` class. This eliminates dynamic memory overhead per insertion, improves cache locality, and allows elements to safely participate in multiple containers or detach themselves destructively.

### Intrusive List (`PCSX::Intrusive::List`)
The intrusive doubly-linked list is implemented in `src/support/list.h`. It maintains a sentinel head and tail node (`m_head`, `m_tail`), tracking total element count via `m_count` [src/support/list.h:133-140]().

*   **Key Class**: `PCSX::Intrusive::List<T, Id>::Node` [src/support/list.h:38-74]()
*   **Key Operations**: 
    *   `insert(iterator i, Node* node)`: Links a node before the given iterator, ensuring prior unlinking [src/support/list.h:155-164]().
    *   `erase(iterator i)`: Unlinks and removes a node, returning an iterator to the successor [src/support/list.h:168-173]().
    *   `swap(List& list)`: Exchanges elements between two lists efficiently [src/support/list.h:186-195]().

### Intrusive Interval Tree (`PCSX::Intrusive::Tree`)
The intrusive tree implementation in `src/support/tree.h` provides a Red-Black Interval Tree augmented to track minimum and maximum range boundaries (`m_interval.min`, `m_interval.max`) [src/support/tree.h:39-114](). This is heavily utilized for memory region tracking and fast lookup operations.

*   **Key Class**: `PCSX::Intrusive::Tree<Key, T, limits>::Node` [src/support/tree.h:39-114]()
*   **Key Features**: Supports interval overlap queries (`overlaps()`, `overlapsMax()`) and dynamic rebalancing rotations (`leftRotate()`, `rightRotate()`) [src/support/tree.h:71-190]().

### Intrusive Hash Table (`PCSX::Intrusive::HashTable`)
The intrusive hash table in `src/support/hashtable.h` implements open hashing with chaining via singly-linked bucket lists [src/support/hashtable.h:48-75]().

*   **Key Class**: `PCSX::Intrusive::HashTable<Key, T, Hash, Id>::Node` [src/support/hashtable.h:48-75]()
*   **Key Operations**:
    *   `insert(const Key& key, Node* node)`: Hashes the key, handles collisions by prepending to the bucket chain, and auto-grows when necessary [src/support/hashtable.h:155-175]().
    *   `find(const Key& key)`: Returns an iterator to the matching node or `end()` [src/support/hashtable.h:176-193]().

```mermaid
graph TD
    subcode ["Code Entity Space: Intrusive Container Hierarchies"]
    ListClass["PCSX::Intrusive::List<T, Id>"] --> ListNode["List<T, Id>::Node"]
    TreeClass["PCSX::Intrusive::Tree<Key, T, limits>"] --> TreeNode["Tree::Node"]
    HashClass["PCSX::Intrusive::HashTable<Key, T, Hash, Id>"] --> HashNode["HashTable::Node"]
    
    ListNode --> |"Embedded in"| ListElement["ListElement : public ListType::Node"]
    TreeNode --> |"Embedded in"| TreeElement["TreeElement"]
    HashNode --> |"Embedded in"| HashElement["HashElement : public HashTableType::Node"]
```
*Sources: [src/support/list.h:38-74](), [src/support/tree.h:39-114](), [src/support/hashtable.h:48-75](), [tests/support/list.cc:26-31](), [tests/support/hashtable.cc:26-31]()*

---

## 2. Concurrency and Synchronization Primitives

To handle asynchronous events, background worker data streams, and IPC, the support library offers specialized threading and concurrency primitives.

### Circular Buffer (`PCSX::Circular`)
The circular buffer template (`src/support/circular.h`) provides a thread-safe, bounded producer-consumer queue backed by a fixed-size array and synchronized via `std::mutex` and `std::condition_variable` [src/support/circular.h:39-108]().

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `available()` | none | `size_t` | Returns remaining writable space under lock [src/support/circular.h:45-48]() |
| `buffered()` | none | `size_t` | Returns number of readable elements under lock [src/support/circular.h:49-52]() |
| `enqueue()` | `const T* data, size_t N, ms maxWait` | `bool` | Blocks up to `maxWait` for space, then copies data [src/support/circular.h:53-61]() |
| `dequeue()` | `T* data, size_t N` | `size_t` | Copies up to `N` available elements out of buffer [src/support/circular.h:62-68]() |

### Coroutines (`PCSX::Coroutine`)
C++20 coroutines are wrapped by `PCSX::Coroutine<T>` in `src/support/coroutine.h` [src/support/coroutine.h:35-116](). It supports yield/return mechanics, early resumption flags, and safe handle destruction [src/support/coroutine.h:40-116](). The nested `PromiseVoid` and `PromiseValue` structures manage initial/final suspension points and continuation handles [src/support/coroutine.h:118-176]().

### Shared Memory (`PCSX::SharedMem`)
`PCSX::SharedMem` (`src/support/sharedmem.h`) abstracts platform-specific shared memory allocation (POSIX shm/mmap on Linux/macOS and CreateFileMapping on Windows) [src/support/sharedmem.h:35-64]().

*   `init(const char* id, size_t size, bool initToZero)`: Allocates or opens a shared memory region of given size, returning `true` on successful sharing or fallback allocation [src/support/sharedmem.h:47]().
*   `getPtr()`: Returns a pointer to the raw byte buffer (`uint8_t*`) [src/support/sharedmem.h:49]().

*Sources: [src/support/circular.h:39-108](), [src/support/coroutine.h:35-176](), [src/support/sharedmem.h:35-64]*

---

## 3. Messaging and Serialization

### Event Bus (`PCSX::EventBus`)
The event bus architecture (`src/support/eventbus.h`) implements a pub-sub communication layer utilizing type-safe listeners and runtime type hashing (`PCSX_HASH_TYPE`) [src/support/eventbus.h:49-136]().

*   **Key Classes**:
    *   `PCSX::EventBus::EventBus`: Manages subscription lookup tables (`ListenersHashTable`) and active dispatch guards (`DispatchGuard`) [src/support/eventbus.h:96-136]().
    *   `PCSX::EventBus::Listener`: Registers callbacks for specific `Event` types and cleans up gracefully upon destruction [src/support/eventbus.h:77-87]().
    *   `PCSX::EventBus::ListenerElement<M>`: Stores the type-erased std::function callback `Functor` [src/support/eventbus.h:67-73]().

```mermaid
sequenceDiagram
    participant Code as "Client Code"
    participant Bus as "PCSX::EventBus::EventBus"
    participant Hash as "ListenersHashTable"
    participant Elem as "ListenerElement<Event>"
    
    Code->>Bus: signal(event)
    Bus->>Hash: find(PCSX_HASH_TYPE(Event))
    Hash-->>Bus: list->list (ListenerBaseEventBusList)
    loop For each listener in list
        Bus->>Elem: getCB()
        Elem-->>Bus: std::any (Functor*)
        Bus->>Bus: Invoke (*func)(event)
    end
```
*Sources: [src/support/eventbus.h:49-156](), [tests/support/eventbus.cc]()*

### Protobuf Serialization (`PCSX::Protobuf`)
`src/support/protobuf.h` implements a lightweight, header-only binary serialization and deserialization engine optimized for emulator save states [src/support/protobuf.h:48-158]().

*   `PCSX::Protobuf::InSlice`: Parses input binary streams with bounds-checking (`boundsCheck()`, `OutOfBoundError`), providing helper methods for integers (`getU8()`, `getU32()`, `getVarInt()`) and byte blobs (`getBytes()`) [src/support/protobuf.h:48-121]().
*   `PCSX::Protobuf::OutSlice`: Appends fields into a contiguous `std::string` buffer via methods like `putU32()`, `putVarInt()`, and `putBytes()` [src/support/protobuf.h:123-158]().
*   Field Type Wrappers: Base serializers like `Int32`, `Int64` define wire formats and serialization rules [src/support/protobuf.h:181-197]().

*Sources: [src/support/protobuf.h:48-197](), [vsprojects/tests/support/testsupport.vcxproj:80-95]()*

---

## 4. Support Utilities: Settings, CPU Features, and Demangling

In addition to core containers and communication primitives, `src/support/` includes platform-independent utilities:

*   **CPU Feature Detection**: Detects instruction set extensions (AVX, SSE, NEON) at runtime to optimize dynamic recompiler backends.
*   **Settings Persistence**: Manages hierarchical configuration options serialized to JSON (used by `pcsx.json`).
*   **GNU C++ Demangler**: Wraps `abi::__cxa_demangle` to provide readable C++ symbol names in backtraces and debugging tools.

*Sources: [vsprojects/tests/support/testsupport.vcxproj:80-95]()*

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vsprojects/cdrom/cdrom.vcxproj](vsprojects/cdrom/cdrom.vcxproj)
- [vsprojects/cdrom/packages.config](vsprojects/cdrom/packages.config)
- [vsprojects/mainthunk/mainthunk.vcxproj](vsprojects/mainthunk/mainthunk.vcxproj)
- [vsprojects/mainthunk/packages.config](vsprojects/mainthunk/packages.config)
- [vsprojects/support/packages.config](vsprojects/support/packages.config)
- [vsprojects/support/support.vcxproj](vsprojects/support/support.vcxproj)
- [vsprojects/support/support.vcxproj.filters](vsprojects/support/support.vcxproj.filters)
- [vsprojects/tests/pcsxrunner/packages.config](vsprojects/tests/pcsxrunner/packages.config)
- [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj](vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj)

</details>



The PCSX-Redux testing infrastructure provides a comprehensive framework for validating emulator accuracy, core subsystems (CPU, DMA, GPU, etc.), and the reliability of PlayStation-side libraries. The testing ecosystem bridges host-side orchestration with emulated MIPS execution and Lua-driven script validation.

### Testing Overview

The infrastructure validates the emulator by executing tests across multiple layers and reporting results back to the host environment.

| Component | Technology | Role |
| :--- | :--- | :--- |
| **pcsxrunner** | C++ / Google Test | Orchestrates emulator execution, manages test modes, and validates exit codes. |
| **MIPS Tests** | C / MIPS Assembly / Cester / Snitch | Low-level hardware validation and PSYQo library unit tests. |
| **Lua Tests** | Lua / luaunit | Scripted tests for host tools, ISO building, ADPCM, and rewind features. |

### System Architecture

The following diagram illustrates how the host-side runner interacts with the MIPS-side test binaries and Lua scripts:

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Host Space (x86/ARM64)"
        A["MainInvoker"] -- "executes" --> B["PCSX-Redux Emulator"]
        C["Google Test Framework"] -- "manages" --> A
        L["Lua Runner / luaunit"] -- "drives" --> B
    end

    subgraph "MIPS Space (Emulated PS1)"
        B -- "loads" --> D["Test Binary (.ps-exe)"]
        D -- "runs" --> E["Cester / Snitch Tests"]
        E -- "calls" --> F["pcsx_exit(code)"]
    end

    F -- "trap" --> B
    B -- "returns code" --> A
    A -- "ASSERT_EQ(0)" --> C
```
Sources: [tests/pcsxrunner/basic.cc:23-28](), [src/mips/tests/psyqo/psyqo-tests.cpp:38-53]()

---

### Host-Side Test Harness (`pcsxrunner`)

The `pcsxrunner` framework utilizes Google Test to launch the emulator in headless test mode (`-testmode`). It uses the `MainInvoker` interface to pass arguments, manage backend switches (`-interpreter` vs `-dynarec`), and execute support-library unit tests.

*   **Execution**: Invokes specific MIPS binaries (e.g., `cpu.ps-exe`) and monitors emulator termination.
*   **Validation**: Asserts zero exit codes (`ASSERT_EQ(0, ...)`).
*   **Coverage**: Exercises `libc`, `pcdrv`, DMA, COP0, and support modules.

For details, see [Host-Side Test Harness](#8.1).

Sources: [tests/pcsxrunner/pcdrv.cc:23-35](), [tests/pcsxrunner/cpu.cc:23-35](), [tests/pcsxrunner/libc.cc:23-35]()

---

### MIPS-Side and Accuracy Tests

MIPS-side tests are compiled PlayStation programs (`.ps-exe`) that run directly on emulated hardware to verify architectural compliance and peripheral accuracy.

*   **CPU & COP0**: Instruction accuracy, branch delay slots, load delays, and exception handling [src/mips/tests/cpu/cpu.c:58-185](), [src/mips/tests/cop0/cop0.c:52-161]().
*   **Peripherals & Subsystems**: Direct Memory Access (DMA), timers, GTE precision, GPU rasterization, libc/memcpy, and SPU state [src/mips/tests/dma/dma.c:55-224]().
*   **Frameworks**: Utilizes Cester for low-level C tests and Snitch for C++20 PSYQo library tests [src/mips/tests/cpu/cpu.c:46](), [src/mips/tests/psyqo/psyqo-tests.cpp:30]().

**MIPS Test Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        C1["cpu.c"]
        C2["dma.c"]
        C3["cop0.c"]
        S1["psyqo-tests.cpp"]
    end

    subgraph "Hardware Targets"
        T1["R3000A GPRs/ALU"]
        T2["DMA Controller (DPCR/DICR)"]
        T3["COP0 (EPC/Cause)"]
        T4["PSYQo SDK Components"]
    end

    C1 --> T1
    C2 --> T2
    C3 --> T3
    S1 --> T4
```
Sources: [src/mips/tests/cpu/cpu.c:1-25](), [src/mips/tests/dma/dma.c:1-25](), [src/mips/tests/cop0/cester-cop0.c:1-25]()

For details, see [MIPS-Side and Accuracy Tests](#8.2).

---

### Lua Test Suite

The Lua-driven test suite (`tests/lua`) verifies host-side utilities, audio decoding, ISO generation, and emulator behaviors using the `luaunit` testing framework.

*   **Coverage**: Tests rewind ring buffers, ISO building, ADPCM encoding/decoding, MDS file parsing, GPU command dump round-trips, and audio playback.
*   **Integration**: Wired directly into the test runner to validate script bindings and file manipulation helpers.

For details, see [Lua Test Suite](#8.3).

Sources: [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj:1-35]()

---

# Page: Host-Side Test Harness

# Host-Side Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/support/eventbus.h](src/support/eventbus.h)
- [tests/lua/gpudump-roundtrip.lua](tests/lua/gpudump-roundtrip.lua)
- [tests/pcsxrunner/basic.cc](tests/pcsxrunner/basic.cc)
- [tests/pcsxrunner/cop0.cc](tests/pcsxrunner/cop0.cc)
- [tests/pcsxrunner/cpu.cc](tests/pcsxrunner/cpu.cc)
- [tests/pcsxrunner/dma.cc](tests/pcsxrunner/dma.cc)
- [tests/pcsxrunner/gpudump.cc](tests/pcsxrunner/gpudump.cc)
- [tests/pcsxrunner/libc.cc](tests/pcsxrunner/libc.cc)
- [tests/pcsxrunner/pcdrv.cc](tests/pcsxrunner/pcdrv.cc)
- [tests/pcsxrunner/rumble.cc](tests/pcsxrunner/rumble.cc)
- [tests/support/eventbus.cc](tests/support/eventbus.cc)
- [vsprojects/cdrom/cdrom.vcxproj](vsprojects/cdrom/cdrom.vcxproj)
- [vsprojects/cdrom/packages.config](vsprojects/cdrom/packages.config)
- [vsprojects/mainthunk/mainthunk.vcxproj](vsprojects/mainthunk/mainthunk.vcxproj)
- [vsprojects/mainthunk/packages.config](vsprojects/mainthunk/packages.config)
- [vsprojects/support/packages.config](vsprojects/support/packages.config)
- [vsprojects/support/support.vcxproj](vsprojects/support/support.vcxproj)
- [vsprojects/support/support.vcxproj.filters](vsprojects/support/support.vcxproj.filters)
- [vsprojects/tests/pcsxrunner/packages.config](vsprojects/tests/pcsxrunner/packages.config)
- [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj](vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj)
- [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters](vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters)
- [vsprojects/tests/support/testsupport.vcxproj](vsprojects/tests/support/testsupport.vcxproj)

</details>



The **Host-Side Test Harness**, implemented via the `pcsxrunner` executable, is a Google Test-based framework designed to automate the verification of emulator accuracy and software library integrity. It functions by orchestrating the execution of MIPS test binaries within the emulator environment from the host machine, capturing exit codes and results to determine test success or failure.

## Overview and Purpose

The primary goal of `pcsxrunner` is to provide a reproducible environment for regression testing across different CPU execution engines (Interpreter vs. Dynarec). It leverages the `MainInvoker` interface to spin up instances of the emulator with specific command-line arguments, such as `-testmode`, which allows the emulator to terminate and return a status code once the MIPS-side payload completes its execution.

### Key Components

| Component | Description |
| :--- | :--- |
| **Google Test (`gtest`)** | The host-side framework used to define and run test cases. |
| **`MainInvoker`** | A C++ class that wraps the emulator's entry point, allowing it to be called programmatically with arguments. |
| **MIPS Test Binaries** | Compiled `.ps-exe` files located in `src/mips/tests/` that perform the actual hardware/library checks. |
| **Test Categories** | Logical groupings of tests (e.g., CPU, GTE, DMA) that verify specific subsystems. |

Sources: `[vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj:1-133]`, `[tests/pcsxrunner/basic.cc:20-28]()`

---

## The MainInvoker Interface

The `MainInvoker` is the bridge between the host test process and the emulator core. It allows a test to configure the emulator state (BIOS path, execution engine, CD-ROM/PC-drive settings) and execute it as if it were running from the command line.

### Execution Flow

1. **Initialization**: The test case instantiates `MainInvoker` with a list of CLI arguments.
2. **Invocation**: The `invoke()` method is called, which starts the emulator loop.
3. **MIPS Execution**: The emulator loads the specified `.ps-exe`.
4. **Termination**: In `-testmode`, the emulator monitors a specific condition (usually a syscall or a write to a specific address) to exit.
5. **Result Verification**: The host-side test compares the return value of `invoke()` against expected values (usually `0` for success).

### Data Flow Diagram

"Host-Side to MIPS-Side Test Flow"
```mermaid
graph TD
    A["GTest_Basic_Interpreter"] -->|"-no-ui -run -testmode -interpreter"| B["MainInvoker::invoke"]
    B -->|"-loadexe basic.ps-exe"| C["PCSX_Core_Emulation"]
    C --> D["Execute_MIPS_Instructions"]
    D --> E["Testmode_Exit_Syscall"]
    E --> F["Return_Exit_Code"]
    F --> G["EXPECT_EQ_ret_0"]
```
Sources: `[tests/pcsxrunner/basic.cc:23-35]`, `[tests/pcsxrunner/pcdrv.cc:23-35]()`

---

## Test Categories

The harness covers a wide range of subsystems. Each category typically includes tests for both the **Interpreter** and the **Dynamic Recompiler (Dynarec)** to ensure parity between the two engines.

### 1. Basic and CPU Tests
Verifies fundamental MIPS R3000A instruction execution, including arithmetic, logic, and branch delay slots.
* **Files**: `tests/pcsxrunner/basic.cc`, `tests/pcsxrunner/cpu.cc`
* **MIPS Source**: `src/mips/tests/basic/`, `src/mips/tests/cpu/`

### 2. Coprocessor 0 (COP0) and Exceptions
Tests System Control Coprocessor functionality, including exception handling, cause registers, and status register manipulation.
* **Files**: `tests/pcsxrunner/cop0.cc`
* **MIPS Source**: `src/mips/tests/cop0/`

### 3. Geometry Transformation Engine (GTE)
Critical for 3D accuracy. These tests verify fixed-point math operations like `RTPS`, `NCLIP`, and `MVMVA` against known hardware behavior.
* **Files**: `tests/pcsxrunner/gte.cc`
* **MIPS Source**: `src/mips/tests/gte/`

### 4. DMA and Timers
Verifies the timing and data integrity of Direct Memory Access channels and the three hardware timers.
* **Files**: `tests/pcsxrunner/dma.cc`, `tests/pcsxrunner/timers.cc`
* **MIPS Source**: `src/mips/tests/dma/`, `src/mips/tests/timers/`

### 5. Standard Library and Memory
Tests for `libc` implementations, specifically high-performance `memcpy` and `memset` routines optimized for MIPS.
* **Files**: `tests/pcsxrunner/libc.cc`, `tests/pcsxrunner/memcpy.cc`, `tests/pcsxrunner/memset.cc`
* **MIPS Source**: `src/mips/tests/libc/`, `src/mips/tests/memcpy/`, `src/mips/tests/memset/`

### 6. Integration Tests (PSYQo, Lua, PCdrv)
* **PSYQo**: Verifies the modern C++ library framework (`tests/pcsxrunner/psyqo.cc`).
* **Lua**: Tests the emulator's Lua scripting engine and FFI bindings (`tests/pcsxrunner/lua.cc`).
* **PCdrv**: Verifies the host-to-guest filesystem redirection (`tests/pcsxrunner/pcdrv.cc`).

Sources: `[vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters:17-116]`, `[tests/pcsxrunner/pcdrv.cc:23-35]()`

---

## Adding New Tests

To add a new test to the harness, follow these steps:

### 1. Create the MIPS Payload
Develop a MIPS program in `src/mips/tests/<category>/`. The program must return `0` on success. Update the corresponding build rules to compile the `.ps-exe`.

### 2. Define the Host-Side Test
Create or update a `.cc` file in `tests/pcsxrunner/`. Use the following pattern:

```cpp
TEST(CategoryName, EngineType) {
    MainInvoker invoker("-no-ui", "-run", "-testmode", 
                        "-interpreter", // or -dynarec
                        "-loadexe", "path/to/test.ps-exe");
    int ret = invoker.invoke();
    EXPECT_EQ(ret, 0);
}
```

### 3. Update Build Systems
* **Makefile**: Ensure the new source file is included in the test runner target sources.
* **Visual Studio**: Add the `.cc` file to the `pcsxrunner` project configuration in `vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters`.

Sources: `[vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters:18-126]`, `[tests/pcsxrunner/basic.cc:23-35]()`

---

## System Mapping: Code to Logic

"Code Entity Mapping for Test Harness"
```mermaid
classDiagram
    class MainInvoker {
        +invoke() int
        -m_args vector~string~
    }
    class GTest_Basic {
        +TEST(Basic, Interpreter)
        +TEST(Basic, Dynarec)
    }
    class MIPS_Binary {
        <<artifact>>
        basic.ps-exe
    }
    class PCdrvTest {
        +TEST(PCdrv, Interpreter)
        +TEST(PCdrv, Dynarec)
    }

    GTest_Basic --> MainInvoker : "Configures CLI args"
    PCdrvTest --> MainInvoker : "Configures CLI args"
    MainInvoker --> MIPS_Binary : "Loads via -loadexe"
    MIPS_Binary ..> MainInvoker : "Returns exit code"
```
Sources: `[tests/pcsxrunner/basic.cc:23-35]`, `[tests/pcsxrunner/pcdrv.cc:23-35]`, `[vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj.filters:18-28]()`

---

# Page: MIPS-Side and Accuracy Tests

# MIPS-Side and Accuracy Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/gte-write-to-use.h](src/core/gte-write-to-use.h)
- [src/spu/volume.cc](src/spu/volume.cc)
- [src/spu/volume.h](src/spu/volume.h)
- [src/supportpsx/assembler/gte.lua](src/supportpsx/assembler/gte.lua)
- [src/supportpsx/assembler/loadstore.lua](src/supportpsx/assembler/loadstore.lua)
- [src/supportpsx/assembler/registers.lua](src/supportpsx/assembler/registers.lua)
- [src/supportpsx/assembler/simple.lua](src/supportpsx/assembler/simple.lua)
- [src/supportpsx/assembler/symbols.lua](src/supportpsx/assembler/symbols.lua)
- [tests/pcsxrunner/basic.cc](tests/pcsxrunner/basic.cc)
- [tests/pcsxrunner/cop0.cc](tests/pcsxrunner/cop0.cc)
- [tests/pcsxrunner/cpu.cc](tests/pcsxrunner/cpu.cc)
- [tests/pcsxrunner/dma.cc](tests/pcsxrunner/dma.cc)
- [tests/pcsxrunner/gpu-raster.cc](tests/pcsxrunner/gpu-raster.cc)
- [tests/pcsxrunner/gte.cc](tests/pcsxrunner/gte.cc)
- [tests/pcsxrunner/libc.cc](tests/pcsxrunner/libc.cc)
- [tests/pcsxrunner/pcdrv.cc](tests/pcsxrunner/pcdrv.cc)
- [tests/spu-volume.cc](tests/spu-volume.cc)
- [tools/gte-write-to-use/generate.py](tools/gte-write-to-use/generate.py)

</details>



## Purpose and Scope

MIPS-side tests are standalone PlayStation executables designed to validate the accuracy of emulated hardware and the integrity of the **PSYQo** framework and core systems. These tests run directly on the MIPS R3000A architecture inside the PCSX-Redux emulator or on physical hardware, reporting results via exit codes and TTY output. Host-side runners in `tests/pcsxrunner/` automate these executions under both interpreter and dynamic recompiler modes.

Sources: [tests/pcsxrunner/gte.cc:23-35](), [tests/pcsxrunner/cpu.cc:23-35]()

---

## Host-Side Test Runners (`pcsxrunner`)

The `pcsxrunner` framework uses Google Test and `MainInvoker` to execute MIPS test binaries within the emulator environment (`src/mips/tests/`). Each test suite validates execution under both the interpreter and the x86-64/ARM64 dynamic recompiler (`dynarec`).

```cpp
TEST(GTE, Interpreter) {
    MainInvoker invoker("-no-ui", "-run", "-bios", "src/mips/openbios/openbios.bin", "-testmode", "-interpreter",
                        "-luacov", "-loadexe", "src/mips/tests/gte/gte.ps-exe");
    int ret = invoker.invoke();
    EXPECT_EQ(ret, 0);
}
```

Key test runners include:
*   **CPU Tests:** [tests/pcsxrunner/cpu.cc:23-34]()
*   **GTE Accuracy & Latency Tests:** [tests/pcsxrunner/gte.cc:23-35]()
*   **Basic System & libc Tests:** [tests/pcsxrunner/basic.cc:23-34](), [tests/pcsxrunner/libc.cc:23-34]()
*   **PCdrv Host File Redirection Tests:** [tests/pcsxrunner/pcdrv.cc:23-35]()
*   **Software GPU Rasterization Phases:** [tests/pcsxrunner/gpu-raster.cc:31-62]()

Sources: [tests/pcsxrunner/gte.cc:20-36](), [tests/pcsxrunner/cpu.cc:20-35](), [tests/pcsxrunner/gpu-raster.cc:31-62]()

---

## Test Framework: `libcester`

The majority of C-based MIPS test programs utilize a port of `libcester`, a header-only unit testing framework for C. It provides macros for assertions (`cester_assert_uint_eq`, `cester_assert_int_eq`) and test lifecycle management (`CESTER_BEFORE_ALL`, `CESTER_AFTER_EACH`).

To integrate with the PlayStation environment, the framework is configured with `CESTER_NO_SIGNAL` and `CESTER_NO_TIME`.

Sources: [src/mips/tests/cpu/cpu.c:40-45]()

---

## CPU Instruction Tests and PCdrv

The CPU tests validate architectural quirks, pipeline behavior, and edge cases of the MIPS R3000A.

### Load Delay and Interlocks
The MIPS R3000A features a load delay slot; the value loaded by an `lw` instruction is not available to the immediately following instruction. Tests verify:
*   **Delayed Loads:** Ensuring the old register value remains visible for one cycle.
*   **Cancelled Loads:** If an instruction follows a load to the same register without a gap, correct interlock behavior is maintained.
*   **LWL/LWR Quirks:** Validating unaligned load instructions when executed in sequence.

### Branch and Jump Delay Slots
These tests explore edge cases such as placing a branch or jump instruction inside the delay slot of another branch/jump, ensuring deterministic hardware-matching behavior.

### Division by Zero
The hardware permits division by zero. In this state, the `hi` register holds the dividend, and `lo` holds `-1` (`0xFFFFFFFF`). Tests verify this for both signed `div` and unsigned `divu`.

### PCdrv Host File Redirection
The `pcdrv` test suite ensures that host-side file system redirection functions correctly via BIOS syscall hooks, allowing MIPS binaries to read/write host files during execution.

Sources: [tests/pcsxrunner/pcdrv.cc:23-35](), [tests/pcsxrunner/cpu.cc:23-35]()

---

## COP0 and Exception Handling

Tests for the System Control Coprocessor (COP0) focus on exception delivery, register accuracy, and interrupt masking.

### Key Verification Areas
*   **Exception Handlers:** A shared exception handler captures the state of the `Cause` ($13) and `EPC` ($14) registers when exceptions trigger.
*   **Breakpoints:** Testing the `break` instruction and its impact on exception codes.
*   **Interrupt Masking:** Validating that setting bits in `IMASK` and `IREG` correctly triggers or suppresses hardware interrupts.

Sources: [tests/pcsxrunner/cpu.cc:20-35]()

---

## GTE (Geometry Transformation Engine) Accuracy and Write-to-Use Latency

GTE tests verify fixed-point math, rounding rules, and pipeline latency tables against SCPH-5501 hardware.

### Mathematical Operations and Assembler Support
GTE instructions are assembled using host-side Lua helper scripts [src/supportpsx/assembler/gte.lua:28-182]() which define encodings for coprocessor data/control transfers (`mfc2`, `mtc2`, `cfc2`, `ctc2`) and vector/matrix commands (`rtps`, `mvmva`, `nclip`).

| Instruction | Test Focus | Code Reference |
| :--- | :--- | :--- |
| **RTPS/RTPT** | Perspective transformation, Z-division table rounding, coordinate saturation. | [src/supportpsx/assembler/gte.lua:59-62]() |
| **NCLIP** | Triangle area calculation and `MAC0` overflow handling. | [src/supportpsx/assembler/gte.lua:64-67]() |
| **MVMVA** | Matrix-vector multiplication across parameter variations (RT, LL, LC matrices). | [src/supportpsx/assembler/gte.lua:87-101]() |
| **SQR / OP** | Vector square and outer product operations. | [src/supportpsx/assembler/gte.lua:69-72]() |

### Write-to-Use Latencies
Latencies between writing a GTE register and executing a command that reads it are characterized via hardware test extraction scripts [tools/gte-write-to-use/generate.py:1-132]() and compiled into the emulator core [src/core/gte-write-to-use.h:1-98](). Furthermore, host-side integration tests [tests/pcsxrunner/gte.cc:37-84]() verify that pending GTE register writes in flight survive save-state serialization and restoration.

Sources: [src/supportpsx/assembler/gte.lua:28-182](), [tools/gte-write-to-use/generate.py:1-132](), [src/core/gte-write-to-use.h:1-98](), [tests/pcsxrunner/gte.cc:37-84]()

---

## GPU Rasterization and SPU Tests

### Software GPU Rasterization
The software GPU (`SoftGPU`) rasterization phases are characterized against hardware-captured reference values across 22 distinct test phases [tests/pcsxrunner/gpu-raster.cc:31-62](). These binaries assert pixel-accurate polygon, line, and VRAM DMA behavior.

### SPU Voice Volume Sweep Tests
The SPU emulation includes tests for voice volume sweeps and the lazy CPU-side reader [tests/spu-volume.cc:1-55](). The SPU voice volume subsystem [src/spu/volume.h:45-122]() maintains separate mix tracks (stepped once per output sample by the SPU thread [src/spu/volume.cc:48-78]()) and reader tracks (stepped lazily by CPU register reads [src/spu/volume.cc:80-90]()). The sweep calculation correctly handles long time gaps between CPU reads, matching per-sample stepping logic [src/spu/volume.cc:97-115]().

Sources: [tests/pcsxrunner/gpu-raster.cc:31-62](), [src/spu/volume.h:45-122](), [src/spu/volume.cc:48-115](), [tests/spu-volume.cc:1-55]()

---

## Architecture Diagrams

Diagram 1: MIPS Test Execution Flow (Natural Language to Code Execution)

```mermaid
graph TD
    subgraph "MIPS Test Binary"
        T_START["CESTER_TEST"] --> T_SETUP["GTE Setup (gte_enable)"]
        T_SETUP --> T_EXEC["cop2_cmd (COP2_RTPS)"]
        T_EXEC --> T_ASSERT["cester_assert_uint_eq"]
        T_ASSERT --> T_REPORT["ramsyscall_printf / TTY"]
    end

    subgraph "Hardware/Emulator"
        T_EXEC --> HW_GTE["GTE Registers (CP2)"]
        HW_GTE --> HW_FLAG["Flag Register (Reg 31)"]
        T_ASSERT -.-> HW_FLAG
    end

    subgraph "Host Side"
        T_REPORT --> HOST_CON["Console/pcsxrunner"]
    end
```

Sources: [tests/pcsxrunner/gte.cc:23-35](), [src/supportpsx/assembler/gte.lua:28-182]()

Diagram 2: Hardware Entity Mapping (Hardware Registers to Code Entities)

```mermaid
graph LR
    subgraph "Hardware Registers"
        R_COUNTERS["Root Counters (0x1F801100)"]
        R_DMA["DMA Control (0x1F801080)"]
        R_GTE["GTE (Coprocessor 2)"]
    end

    subgraph "Test Code Entities"
        C_COUNTERS["COUNTERS array"]
        C_DMA["DMA_CTRL / DICR / DPCR"]
        C_GTE["cop2_put / cop2_get / cop2_cmd"]
    end

    R_COUNTERS --- C_COUNTERS
    R_DMA --- C_DMA
    R_GTE --- C_GTE

    style C_COUNTERS font-family:monospace
    style C_DMA font-family:monospace
    style C_GTE font-family:monospace
```

Sources: [tests/pcsxrunner/gte.cc:37-84](), [src/core/gte-write-to-use.h:18-88](), [src/spu/volume.h:45-68]()

---

# Page: Lua Test Suite

# Lua Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cdrom/cdriso-cbin.cc](src/cdrom/cdriso-cbin.cc)
- [src/cdrom/cdriso-ccd.cc](src/cdrom/cdriso-ccd.cc)
- [src/cdrom/cdriso-cue.cc](src/cdrom/cdriso-cue.cc)
- [src/cdrom/cdriso-ecm.cc](src/cdrom/cdriso-ecm.cc)
- [src/cdrom/cdriso-mds.cc](src/cdrom/cdriso-mds.cc)
- [src/cdrom/cdriso-pbp.cc](src/cdrom/cdriso-pbp.cc)
- [src/cdrom/cdriso-sbi.cc](src/cdrom/cdriso-sbi.cc)
- [src/cdrom/cdriso-toc.cc](src/cdrom/cdriso-toc.cc)
- [src/core/eventslua.cc](src/core/eventslua.cc)
- [tests/lua/basic.lua](tests/lua/basic.lua)
- [tests/lua/mds.lua](tests/lua/mds.lua)
- [tests/lua/rewind.lua](tests/lua/rewind.lua)
- [tests/lua/startup-error.lua](tests/lua/startup-error.lua)
- [tests/pcsxrunner/lua.cc](tests/pcsxrunner/lua.cc)

</details>



The Lua Test Suite provides a mechanism for verifying high-level emulator behaviors, scripting APIs, file parsers, audio/ADPCM pipelines, and state-rewinding mechanisms using Lua scripts executed directly within the emulator environment. These tests bridge host-side C++ test infrastructure with Lua-driven verification logic via `luaunit`.

Sources: `tests/pcsxrunner/lua.cc:1-93`(), `tests/lua/rewind.lua:1-257`()

---

## Runner Integration and `luaunit` Wiring

The Lua test suite is driven by host-side Google Test cases defined in `tests/pcsxrunner/lua.cc`. The `MainInvoker` utility class launches the emulator in headless text-interface mode (`-cli`, `-no-ui`), loads OpenBIOS (`src/mips/openbios/openbios.bin`), enables test mode (`-testmode`), and selects either the interpreter or the dynamic recompiler backend (`-interpreter` or `-dynarec`).

To execute Lua unit tests, the test harness injects package path modifications and a runner script via command-line arguments (`-exec`). The prefix configures `package.path` to locate `luaunit` and test modules, while the suffix initializes `luaunit.LuaUnit` and exits the emulator with the test suite's exit code.

```mermaid
graph TD
    subcode["tests/pcsxrunner/lua.cc"]
    GTest["TEST(LuaBasic, Interpreter)"] -->|Calls| RunInt["runLuaIntTest()"]
    RunInt -->|Constructs| Invoker["MainInvoker"]
    Invoker -->|Spawns CLI Emulator| Emul["PCSX-Redux Core"]
    Emul -->|Executes Prefix/Suffix| LuaRunner["luaunit.LuaUnit:runSuite()"]
    LuaRunner -->|Loads| TestMod["tests.lua.* modules"]
```
Sources: `tests/pcsxrunner/lua.cc:22-92`()

---

## Subsystem Test Coverage

The test suite covers several complex subsystem integrations located under `tests/lua/`:

### 1. Rewind Mechanics (`tests.lua.rewind`)
The rewind test script verifies the emulator's ring buffer implementation for state rewinding (`PCSX.createRewindState()`, `PCSX.rewindState()`, `PCSX.getRewindStateCount()`). It checks:
- Proper restoration of RAM words and CPU general-purpose registers.
- Ring buffer boundary enforcement and slot recycling.
- Call-stack recording stability across multiple round-trips without state bloat.
- Nested rewind behaviors triggered from `ExecutionFlow::SaveStateLoaded` event listeners.

Sources: `tests/lua/rewind.lua:21-175`()

### 2. ISO Builder and MDS/MDF Parsing (`tests.lua.mds`, `tests.lua.isobuilder`)
Image parsing and generation are tested by programmatically constructing valid ISO9660 disc images using `PCSX.isoBuilder`, wrapping them into `.mdf`/`.mds` track images with subchannel data, and verifying sector accessibility through `PCSX.openIso`.

```mermaid
graph TD
    MdsTest["tests/lua/mds.lua"] -->|Calls| IsoBuilder["PCSX.isoBuilder()"]
    IsoBuilder -->|Writes Sectors| MDF["Test .mdf File"]
    IsoBuilder -->|Writes Descriptors| MDS["Test .mds File"]
    MDS -->|Parsed By| ParseMDS["PCSX::CDRIso::parsemds"]
    MDF -->|Loaded By| OpenIso["PCSX::openIso()"]
    OpenIso -->|Validates Reader| Reader["iso:createReader()"]
```
Sources: `tests/lua/mds.lua:31-87`(), `src/cdrom/cdriso-mds.cc:25-126`()

### 3. Additional Lua Test Modules
- **`tests.lua.basic`**: Validates basic Lua execution, coroutine yielding/resuming via `PCSX.nextTick`, and error handling for unknown event registrations.
- **`tests.lua.adpcm`**: Tests SPU ADPCM decoding pipelines and audio buffer handling.
- **`tests.lua.audioplayback`**: Verifies audio playback synchronization and backend hooks.
- **`tests.lua.callguest`**: Tests calling guest MIPS functions from Lua scripts.
- **`tests.lua.pcdrv` / `tests.lua.pcwrite`**: Tests host file redirection and PCdrv communication protocols.
- **`tests.lua.file`**: Verifies host file I/O bindings (`Support.File`).

Sources: `tests/pcsxrunner/lua.cc:67-83`(), `tests/lua/basic.lua:20-40`()

---

## Event Bus Integration in Lua

Lua scripts hook into emulator execution flow using `PCSX.Events.createEventListener`. The underlying implementation in `src/core/eventslua.cc` maps event strings (such as `GPU::Vsync`, `ExecutionFlow::SaveStateLoaded`, `IsoMounted`) to C++ `EventBus` listeners. When an event fires, `pushEvent` serializes event parameters into a Lua table and resumes the associated coroutine or callback safely across the emulation boundary.

```mermaid
graph TD
    EventBus["PCSX::EventBus"] -->|Triggers C++ Event| Listener["PCSX::EventBus::Listener"]
    Listener -->|Invokes Lambda| PushEvent["pushEvent(Lua L, const Event& e)"]
    PushEvent -->|Constructs Table| LuaState["lua_State* L"]
    LuaState -->|pcall| Callback["Lua Event Callback"]
```
Sources: `src/core/eventslua.cc:28-165`(), `src/core/eventslua.cc:169-195`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [i18n/el.po](i18n/el.po)
- [i18n/es_ES.po](i18n/es_ES.po)
- [i18n/fr.po](i18n/fr.po)
- [i18n/pcsx-redux.pot](i18n/pcsx-redux.pot)
- [i18n/pt_BR.po](i18n/pt_BR.po)
- [i18n/sv.po](i18n/sv.po)
- [i18n/uk.po](i18n/uk.po)
- [i18n/zh_CN.po](i18n/zh_CN.po)
- [src/core/OpenGL_GPU/gpu_opengl.cc](src/core/OpenGL_GPU/gpu_opengl.cc)
- [src/core/OpenGL_GPU/gpu_opengl.h](src/core/OpenGL_GPU/gpu_opengl.h)
- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/display.cc](src/core/display.cc)
- [src/core/gpu.cc](src/core/gpu.cc)
- [src/core/gpu.h](src/core/gpu.h)
- [src/core/psxdma.cc](src/core/psxdma.cc)
- [src/core/psxhw.cc](src/core/psxhw.cc)
- [src/core/psxhw.h](src/core/psxhw.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/psxmem.cc](src/core/psxmem.cc)
- [src/core/psxmem.h](src/core/psxmem.h)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/spu.h](src/core/spu.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [src/gpu/soft/draw.cc](src/gpu/soft/draw.cc)
- [src/gpu/soft/gpu.cc](src/gpu/soft/gpu.cc)
- [src/gpu/soft/interface.h](src/gpu/soft/interface.h)
- [src/spu/adsr.cc](src/spu/adsr.cc)
- [src/spu/adsr.h](src/spu/adsr.h)
- [src/spu/debug.cc](src/spu/debug.cc)
- [src/spu/dma.cc](src/spu/dma.cc)
- [src/spu/freeze.cc](src/spu/freeze.cc)
- [src/spu/interface.h](src/spu/interface.h)
- [src/spu/registers.cc](src/spu/registers.cc)
- [src/spu/reverb.cc](src/spu/reverb.cc)
- [src/spu/reverb.h](src/spu/reverb.h)
- [src/spu/spu.cc](src/spu/spu.cc)
- [src/spu/types.h](src/spu/types.h)
- [src/spu/xa.cc](src/spu/xa.cc)
- [src/support/opengl.h](src/support/opengl.h)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the PCSX-Redux project. It serves as a technical reference for onboarding engineers to understand how PlayStation 1 hardware concepts and internal architecture map directly to the emulator's implementation classes and data structures.

## Core Emulation & Architecture Terms

### R3000A
The MIPS R3000A is the primary CPU of the PlayStation 1. In PCSX-Redux, it is abstracted by the `R3000Acpu` base class [src/core/r3000a.h:96-96](). The emulator supports multiple implementations:
*   `InterpretedCPU`: A pure interpreter executing MIPS instructions [src/core/psxinterpreter.cc:91-93]().
*   `DynaRecCPU`: Dynamic recompilers translating MIPS code into x86-64 or ARM64 host machine code.

Sources: [src/core/r3000a.h:96-96](), [src/core/psxinterpreter.cc:91-93]()

### GTE (Geometry Transformation Engine / COP2)
A fixed-point math coprocessor integrated as COP2, utilized for 3D graphics calculations (rotations, translations, lighting). Its state is stored in `psxCP2Data` and `psxCP2Ctrl` [src/core/r3000a.h:130-164]().

Sources: [src/core/r3000a.h:130-164]()

### PGXP (Parallel Geometry Xtension)
A precision geometry pipeline implemented in `src/core/pgxp_cpu.h` and related files that bypasses the PS1's native fixed-point limitations by tracking double-precision floating-point coordinates alongside emulated registers.

Sources: [src/core/psxinterpreter.cc:29-31]()

### MDEC (Macroblock Decoder)
The hardware decoder responsible for decompressing motion video (STR/MDEC streams). Managed within `src/core/mdec.h`.

Sources: [src/core/r3000a.cc:32-32]()

### SPU (Sound Processing Unit)
The audio synthesis unit containing 24 ADPCM channels, ADSR envelope generators, and reverb effects. Implemented via the `SPU::impl` class [src/spu/interface.h:71-71]().

Sources: [src/spu/interface.h:71-71]()

### ADPCM (Adaptive Differential Pulse Code Modulation)
The audio compression format used extensively for PlayStation sound samples and XA streams stored in SPU RAM.

Sources: [src/core/cdrom.cc:133-134]()

### DynaRec (Dynamic Recompiler)
The JIT compiler subsystem that translates MIPS instruction blocks into native host instructions (x86-64 / ARM64) for high-speed execution [src/core/r3000a.h:42-45]().

Sources: [src/core/r3000a.h:42-45]()

### LUT (Look-Up Table)
Used throughout the codebase for fast indexing, notably `m_readLUT` and `m_writeLUT` in the `Memory` class which map 32-bit MIPS addresses to host pointers [src/core/psxmem.cc:101-102]().

Sources: [src/core/psxmem.cc:101-102]()

### SIO / SIO1 (Serial Input/Output)
The serial communication interfaces. SIO (`src/core/sio.h`) handles gamepads and memory cards, while SIO1 (`src/core/sio1.h`) supports link-cable and fast serial communications.

Sources: [src/core/r3000a.cc:34-35]()

### PCdrv (PC Driver / Host File I/O)
A debugging mechanism allowing emulated PlayStation software to access the host filesystem via special `BREAK` instructions [src/core/r3000a.cc:85-165]().

Sources: [src/core/r3000a.cc:85-165]()

### OpenBIOS
A free, open-source replacement for the original PlayStation BIOS, maintained as part of the `src/mips` submodule and loaded during emulator reset [src/core/r3000a.cc:68-68]().

Sources: [src/core/r3000a.cc:68-68]()

### PSYQo
A modern C++ development library (housed under the `src/mips` Nugget submodule) providing frameworks (`Application`, `Scene`, `Gpu`) for writing native PlayStation software [src/mips/psyqo/src/application.cpp:1-1]().

Sources: [src/mips/psyqo/src/application.cpp:1-1]()

### msan (Memory Sanitizer)
An internal memory tracking layer integrated into `Memory` (`src/core/psxmem.cc`) and GPU DMA handlers (`src/core/gpu.cc`) to detect uninitialized or invalid memory accesses.

Sources: [src/core/psxmem.cc:88-97](), [src/core/gpu.cc:338-344]()

### CLUT (Color Look-Up Table)
A palette structure stored in VRAM used by 4-bit and 8-bit indexed textured primitives in the rendering pipelines [src/core/OpenGL_GPU/gpu_opengl.h:149-149]().

Sources: [src/core/OpenGL_GPU/gpu_opengl.h:149-149]()

### GP0 / GP1
The primary GPU command registers. GP0 processes drawing commands and VRAM data transfers, while GP1 handles display configuration and reset commands.

Sources: [src/core/gpu.cc:45-102]()

### CDDA / XA
Digital audio formats streamed from CD-ROM sectors. `CDRom` (`src/core/cdrom.cc`) and SPU helpers decode and mix these streams into the audio output pipeline.

Sources: [src/core/cdrom.cc:133-143]()

### PsyQ
Sony's official legacy software development kit (SDK) for the PlayStation 1, supported via compilation targets and asset parsers.

Sources: [src/supportpsx/binloader.h:1-1]()

### Nugget
The submodule containing bare-metal test code, OpenBIOS, and the PSYQo C++ library source files.

Sources: [src/core/psxmem.cc:27-28]()

### Zep
A text editor component integrated into the ImGui layer to support live shader and script editing [src/core/OpenGL_GPU/gpu_opengl.cc:524-524]().

Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:524-524]()

### EventBus
An event dispatch mechanism located in `src/support/` used for decoupled system notification routing (e.g., reset signals, configuration changes) [src/core/psxmem.cc:88-88]().

Sources: [src/core/psxmem.cc:88-88]()

### Slice
A lightweight buffer view primitive in `src/support/` representing contiguous spans of memory without ownership overhead.

Sources: [src/support/file.h:1-1]()

### UVFile
An asynchronous file I/O wrapper built around `libuv` found in `src/support/` for non-blocking resource loading.

Sources: [src/support/file.h:1-1]()

---

## System to Code Entity Mapping

The following diagrams bridge natural language domain concepts to their exact C++ class and module implementations in the codebase.

**Diagram: Domain Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R3000["R3000A CPU"]
        GPUAPI["GPU Pipeline"]
        AUDIO["SPU Audio"]
        DISK["CD-ROM Subsystem"]
    end

    subgraph "CodeEntitySpace"
        R3000Impl["PCSX::R3000Acpu / InterpretedCPU"]
        GPUImpl["PCSX::GPU / OpenGL_GPU / SoftGPU"]
        SPUImpl["PCSX::SPU::impl"]
        CDRomImpl["PCSX::CDRom"]
    end

    R3000 --> R3000Impl
    GPUAPI --> GPUImpl
    AUDIO --> SPUImpl
    DISK --> CDRomImpl
```
Sources: [src/core/r3000a.h:96-96](), [src/core/psxinterpreter.cc:91-93](), [src/core/OpenGL_GPU/gpu_opengl.cc:34-34](), [src/gpu/soft/gpu.cc:104-104](), [src/spu/interface.h:71-71](), [src/core/cdrom.cc:45-45]()

**Diagram: Memory and Debug Subsystem Mapping**
```mermaid
graph TD
    subgraph "DomainConcepts"
        Mems["Memory & LUTs"]
        Debugger["PCdrv Host I/O"]
        Sanitizer["Memory Sanitizer"]
    end

    subgraph "CodeClasses"
        MemClass["PCSX::Memory"]
        R3000Core["PCSX::R3000Acpu (exception handler)"]
        MsanFields["Memory::m_msanRAM"]
    end

    Mems --> MemClass
    Debugger --> R3000Core
    Sanitizer --> MsanFields
```
Sources: [src/core/psxmem.cc:88-102](), [src/core/r3000a.cc:85-165]()