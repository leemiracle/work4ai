<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)

</details>



`ps3recomp` is an open-source toolkit designed to statically recompile PlayStation 3 (PS3) games into native PC executables. Unlike emulators such as RPCS3, which interpret or dynamically recompile instructions at runtime, `ps3recomp` translates the PS3's PowerPC and SPU assembly code into C/C++ ahead of time. This approach aims to deliver native performance, lower hardware requirements, enhanced moddability, and improved preservation and portability for PS3 titles [README.md:11-34]().

The project addresses the unique challenges posed by the PS3's Cell Broadband Engine, which features a complex architecture including a PowerPC 64-bit PPU, six SPU vector processors, a proprietary LV2 kernel with over 300 system calls, and an intricate module system [README.md:35-46](). By breaking down these challenges, `ps3recomp` provides a comprehensive solution for porting PS3 games to modern platforms.

## How `ps3recomp` Works

The core idea behind `ps3recomp` is to transform PS3 binaries into standard C/C++ code that can be compiled and run natively on various host operating systems. This process involves several key stages:

1.  **Parsing and Analysis**: PS3 ELF binaries are parsed to extract code, data, and import/export information.
2.  **Disassembly**: PowerPC and SPU instructions are disassembled into a structured intermediate representation.
3.  **Lifting**: The disassembled instructions are translated ("lifted") into equivalent C code, mapping PS3 registers to host variables and memory operations to `ps3recomp`'s virtual memory system.
4.  **Linking**: The generated C code is linked against the `ps3recomp` runtime library, which provides implementations for PS3 system services (syscalls) and High-Level Emulation (HLE) modules.
5.  **Compilation**: A standard host compiler (MSVC, GCC, Clang) compiles the combined C/C++ code into a native executable [docs/FAQ.md:48-55]().

This static recompilation approach contrasts with dynamic emulation, where translation happens during execution. For a detailed comparison, see [docs/FAQ.md:13-21]().

## Major Subsystems

The `ps3recomp` codebase is organized into several major subsystems, each handling a specific aspect of the recompilation and runtime process:

### Tools

The `tools/` directory contains Python scripts responsible for the static recompilation pipeline. These tools parse PS3 ELF/SELF/PRX binaries, disassemble PowerPC and SPU instructions, lift them to C code, and perform various analyses such as function boundary detection and NID resolution [README.md:53-66]().

For a detailed guide on using these tools, see [Recompilation Pipeline (Tools)](#2).

### Runtime Core

The `runtime/` directory houses the core C library (`libps3recomp_runtime.a` or `ps3recomp_runtime.lib`) that provides the execution environment for recompiled games. This includes the virtual memory manager, PPU and SPU execution contexts, and implementations for PS3 LV2 kernel system calls [README.md:67-87]().

For an in-depth look at the runtime components, see [Runtime Core](#3).

### NID System and Module Framework

The PS3 uses a unique Name ID (NID) system for dynamic linking, where functions are identified by 32-bit hashes rather than names [docs/FAQ.md:69-77](). The `ps3recomp` module framework, defined in `include/ps3emu/nid.h` and `include/ps3emu/module.h`, handles the computation, lookup, and dispatch of these NIDs to the appropriate High-Level Emulation (HLE) functions [docs/ARCHITECTURE.md:125-142]().

For more information on NIDs and module registration, see [NID System and Module Framework](#4).

### HLE Library Modules

The `libs/` directory contains High-Level Emulation (HLE) implementations for various PS3 system libraries. These modules replace original PS3 library calls with native host OS equivalents, covering areas like audio, video, input, networking, filesystem, and system utilities [README.md:89-101](). The goal is to provide functionally equivalent behavior without running the original Sony code [docs/CUSTOM_MODULES.md:7-11]().

For a comprehensive overview of the HLE modules and their status, see [HLE Library Modules](#5).

### Game Porting Guide

The `templates/project/` directory provides a starter template for new game ports, including `CMakeLists.txt`, `main.cpp`, `stubs.cpp`, and `config.toml` [README.md:109-113](). The project includes a detailed guide for porting new PS3 games, covering the entire process from binary acquisition and analysis to code generation, project setup, HLE stubbing, and integration of graphics, audio, and input [docs/GETTING_STARTED.md:58-143]().

For a step-by-step walkthrough, see [Game Porting Guide](#6).

## Getting Started

To begin contributing or porting a game, you'll need to set up your development environment, build the runtime library, and understand the basic recompilation workflow.

For detailed instructions on prerequisites, cloning the repository, building the runtime, and a quick-start recompilation walkthrough, see [Getting Started](#1.1).

## Project Structure and Configuration

The `ps3recomp` repository is organized into logical directories for tools, runtime components, HLE libraries, public API headers, and project templates. Configuration for recompilation and runtime behavior is managed through `config/example.toml` and game-specific `config.toml` files.

For a complete breakdown of the directory layout and configuration options, see [Project Structure and Configuration](#1.2).

## Architecture Diagram

```mermaid
graph TD
    subgraph "PS3 Game Binary"
        A[EBOOT.ELF/SELF/PRX]
    end

    subgraph "Recompilation Pipeline (Python Tools)"
        direction LR
        A -- "Decrypt & Parse" --> B(elf_parser.py)
        B -- "Extract Code/Data" --> C{PPU & SPU Binaries}
        C -- "Disassemble PPU" --> D(ppu_disasm.py)
        C -- "Disassemble SPU" --> E(spu_disasm.py)
        D -- "Lift PPU to C" --> F(ppu_lifter.py)
        E -- "Lift SPU to C" --> G(spu_lifter.py)
        B -- "Analyze Imports/Exports" --> H(prx_analyzer.py)
        H -- "Resolve NIDs" --> I(nid_database.py)
        F & G & I -- "Generate C/C++ Source" --> J[Generated Game Code]
    end

    subgraph "ps3recomp Runtime (C/C++)"
        direction LR
        K[runtime/ Core Library]
        L[libs/ HLE Modules]
        M[include/ps3emu/ Public API]
        K -- "Virtual Memory (vm.h)" --> N(Guest Memory Access)
        K -- "PPU Context (ppu_context.h)" --> O(PPU State)
        K -- "SPU Context (spu_context.h)" --> P(SPU State)
        K -- "LV2 Syscalls (syscalls/)" --> Q(OS Services)
        L -- "cellGcmSys" --> R(Graphics HLE)
        L -- "cellAudio" --> S(Audio HLE)
        L -- "cellPad" --> T(Input HLE)
        L -- "cellFs" --> U(Filesystem HLE)
        M -- "NID System (nid.h)" --> V(Function Dispatch)
        M -- "Module Framework (module.h)" --> W(Module Registration)
    end

    subgraph "Host System"
        X[Standard C/C++ Compiler]
        Y[Native Executable]
    end

    J -- "Compile & Link" --> X
    K -- "Link" --> X
    L -- "Link" --> X
    M -- "Link" --> X
    X -- "Produce" --> Y
    Y -- "Executes On" --> Z[Windows/Linux/macOS]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style T fill:#fff,stroke:#333,stroke-width:2px
    style U fill:#fff,stroke:#333,stroke-width:2px
    style V fill:#fff,stroke:#333,stroke-width:2px
    style W fill:#fff,stroke:#333,stroke-width:2px
    style X fill:#fff,stroke:#333,stroke-width:2px
    style Y fill:#fff,stroke:#333,stroke-width:2px
    style Z fill:#fff,stroke:#333,stroke-width:2px
```
**Title: `ps3recomp` High-Level Architecture**
Sources: [README.md:51-128](), [docs/ARCHITECTURE.md:19-69]()

## Codebase Structure

```mermaid
graph TD
    A[ps3recomp/] --> B(tools/)
    A --> C(runtime/)
    A --> D(libs/)
    A --> E(include/ps3emu/)
    A --> F(templates/project/)
    A --> G(config/)
    A --> H(patches/)
    A --> I(docs/)

    B --> B1(elf_parser.py)
    B --> B2(ppu_lifter.py)
    B --> B3(spu_lifter.py)
    B --> B4(prx_analyzer.py)
    B --> B5(nid_database.py)
    B --> B6(generate_stubs.py)

    C --> C1(ppu/)
    C --> C2(spu/)
    C --> C3(memory/)
    C --> C4(syscalls/)
    C1 --> C1a(ppu_context.h)
    C2 --> C2a(spu_context.h)
    C3 --> C3a(vm.h)
    C4 --> C4a(lv2_syscall_table.h)

    D --> D1(audio/)
    D --> D2(video/)
    D --> D3(input/)
    D --> D4(network/)
    D --> D5(filesystem/)
    D --> D6(system/)
    D --> D7(spurs/)
    D --> D8(sync/)
    D --> D9(codec/)
    D --> D10(font/)
    D --> D11(misc/)

    E --> E1(ps3types.h)
    E --> E2(endian.h)
    E --> E3(nid.h)
    E --> E4(module.h)
    E --> E5(error_codes.h)

    F --> F1(CMakeLists.txt)
    F --> F2(main.cpp)
    F --> F3(stubs.cpp)
    F --> F4(config.toml)

    G --> G1(example.toml)

    I --> I1(ARCHITECTURE.md)
    I --> I2(GETTING_STARTED.md)
    I --> I3(MODULE_STATUS.md)
    I --> I4(NID_SYSTEM.md)
    I --> I5(RUNTIME.md)
    I --> I6(SYSCALLS.md)

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style B1 fill:#fff,stroke:#333,stroke-width:2px
    style B2 fill:#fff,stroke:#333,stroke-width:2px
    style B3 fill:#fff,stroke:#333,stroke-width:2px
    style B4 fill:#fff,stroke:#333,stroke-width:2px
    style B5 fill:#fff,stroke:#333,stroke-width:2px
    style B6 fill:#fff,stroke:#333,stroke-width:2px
    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style C2 fill:#fff,stroke:#333,stroke-width:2px
    style C3 fill:#fff,stroke:#333,stroke-width:2px
    style C4 fill:#fff,stroke:#333,stroke-width:2px
    style C1a fill:#fff,stroke:#333,stroke-width:2px
    style C2a fill:#fff,stroke:#333,stroke-width:2px
    style C3a fill:#fff,stroke:#333,stroke-width:2px
    style C4a fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
    style D3 fill:#fff,stroke:#333,stroke-width:2px
    style D4 fill:#fff,stroke:#333,stroke-width:2px
    style D5 fill:#fff,stroke:#333,stroke-width:2px
    style D6 fill:#fff,stroke:#333,stroke-width:2px
    style D7 fill:#fff,stroke:#333,stroke-width:2px
    style D8 fill:#fff,stroke:#333,stroke-width:2px
    style D9 fill:#fff,stroke:#333,stroke-width:2px
    style D10 fill:#fff,stroke:#333,stroke-width:2px
    style D11 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style E2 fill:#fff,stroke:#333,stroke-width:2px
    style E3 fill:#fff,stroke:#333,stroke-width:2px
    style E4 fill:#fff,stroke:#333,stroke-width:2px
    style E5 fill:#fff,stroke:#333,stroke-width:2px
    style F1 fill:#fff,stroke:#333,stroke-width:2px
    style F2 fill:#fff,stroke:#333,stroke-width:2px
    style F3 fill:#fff,stroke:#333,stroke-width:2px
    style F4 fill:#fff,stroke:#333,stroke-width:2px
    style G1 fill:#fff,stroke:#333,stroke-width:2px
    style I1 fill:#fff,stroke:#333,stroke-width:2px
    style I2 fill:#fff,stroke:#333,stroke-width:2px
    style I3 fill:#fff,stroke:#333,stroke-width:2px
    style I4 fill:#fff,stroke:#333,stroke-width:2px
    style I5 fill:#fff,stroke:#333,stroke-width:2px
    style I6 fill:#fff,stroke:#333,stroke-width:2px
```
**Title: `ps3recomp` Directory Structure**
Sources: [README.md:51-128]()

---

