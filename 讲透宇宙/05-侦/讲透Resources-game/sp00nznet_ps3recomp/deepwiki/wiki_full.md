# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/BUILDING.md](docs/BUILDING.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)

</details>



This page provides a step-by-step guide for new contributors and porters to get started with `ps3recomp`. It covers the necessary prerequisites, how to clone the repository, build the core runtime library, and perform a quick-start recompilation walkthrough using a template project. The goal is to enable users to recompile their first PS3 game executable into a native host application.

## Prerequisites

Before you begin, ensure your system meets the following requirements:

### Required Software

*   **CMake**: Version 3.20 or later [https://cmake.org/download/]() [docs/GETTING_STARTED.md:9-9]
*   **C/C++ compiler**: Must support C17 and C++20 standards. [docs/GETTING_STARTED.md:10-11]
    *   **Windows**: Visual Studio 2022 (MSVC 17+) or Clang 14+ [docs/GETTING_STARTED.md:12-12]
    *   **Linux**: GCC 12+ or Clang 14+ [docs/GETTING_STARTED.md:13-13]
    *   **macOS**: Xcode 14+ (Apple Clang) [docs/GETTING_STARTED.md:14-14]
*   **Python**: Version 3.9+ is required for the recompiler tools. [docs/GETTING_STARTED.md:15-15]
*   **Ninja** (recommended): A build system that is faster than Make/MSBuild. Install via `pip install ninja`. [docs/GETTING_STARTED.md:16-16]

### Required Game Files

You will need a decrypted PS3 `EBOOT.BIN` in ELF format. [docs/GETTING_STARTED.md:19-19]
*   Obtain a legally owned copy of the game. [docs/GETTING_STARTED.md:20-20]
*   Acquire the decryption keys from your own console or PS3 firmware. [docs/GETTING_STARTED.md:21-21]
*   Use `tools/decrypt_self.py` to decrypt SELF files to ELF format. [docs/GETTING_STARTED.md:22-22]

### Python Dependencies

Install the necessary Python packages by running:
```bash
pip install -r tools/requirements.txt
```
[docs/GETTING_STARTED.md:27-28]()

Sources:
*   [docs/GETTING_STARTED.md:7-28]()
*   [docs/BUILDING.md:21-54]()

## Installation

### 1. Clone the Repository

First, clone the `ps3recomp` repository from GitHub:
```bash
git clone https://github.com/sp00nznet/ps3recomp.git
cd ps3recomp
```
[docs/GETTING_STARTED.md:34-37]()

### 2. Build the Runtime Library

The `ps3recomp_runtime` library contains the memory manager, thread manager, and all High-Level Emulation (HLE) library stubs. [docs/GETTING_STARTED.md:43-44]()

```bash
mkdir build && cd build
cmake .. -G Ninja
ninja
```
[docs/GETTING_STARTED.md:40-42]()

This command sequence will:
1.  Create a `build` directory.
2.  Configure the project using CMake, generating Ninja build files.
3.  Compile the project using Ninja.

For different build generators or build types, you can use the following CMake commands:
*   **Make**: `cmake -B build -G "Unix Makefiles"` [docs/BUILDING.md:79-79]()
*   **Visual Studio**: `cmake -B build -G "Visual Studio 17 2022" -A x64` [docs/BUILDING.md:82-82]()
*   **Xcode**: `cmake -B build -G Xcode` [docs/BUILDING.md:85-85]()
*   **Build Types**: `cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release` (or `Debug`, `RelWithDebInfo`) [docs/BUILDING.md:88-90]()

### 3. Verify the Build

After building, verify that the `libps3recomp_runtime.a` (or `ps3recomp_runtime.lib` on Windows) library exists in the `build` directory. [docs/GETTING_STARTED.md:52-54]()

```bash
# For Linux/macOS
ls build/libps3recomp_runtime.a

# For Windows
dir build\ps3recomp_runtime.lib
```
[docs/GETTING_STARTED.md:53-54]()

Sources:
*   [docs/GETTING_STARTED.md:31-54]()
*   [docs/BUILDING.md:59-113]()

## First Recompilation Walkthrough

This section guides you through the process of recompiling a PS3 game executable.

### Step 1: Decrypt the Game Executable

If your `EBOOT.BIN` is encrypted (SELF format), you need to decrypt it to an ELF.
```bash
python tools/elf_parser.py /path/to/EBOOT.BIN --decrypt --output game/
```
[docs/GETTING_STARTED.md:62-63]()
If you already have a decrypted ELF, you can skip this step. [docs/GETTING_STARTED.md:65-65]()

### Step 2: Analyze the ELF

Use `elf_parser.py` and `prx_analyzer.py` to inspect the ELF structure and assess HLE coverage.

```bash
# Dump ELF structure and identify imported modules/NIDs
python tools/elf_parser.py game/EBOOT.ELF --info

# Check module coverage against ps3recomp's HLE library
python tools/prx_analyzer.py game/EBOOT.ELF --coverage
```
[docs/GETTING_STARTED.md:70-75]()

This analysis provides:
*   ELF type, entry point, and segment layout. [docs/GETTING_STARTED.md:77-77]()
*   Imported modules and their NIDs (Name Identifiers). [docs/GETTING_STARTED.md:78-78]()
*   The percentage of module coverage against `ps3recomp`'s existing HLE library. [docs/GETTING_STARTED.md:79-79]()

### Step 3: Find Function Boundaries

The `find_functions.py` tool identifies the start and end of functions within the PPU code.
```bash
python tools/find_functions.py game/EBOOT.ELF --output functions.json
```
[docs/GETTING_STARTED.md:84-85]()

The function finder operates in three passes: [docs/GETTING_STARTED.md:87-87]()
1.  **Prologue detection**: Identifies standard function prologues like `mflr r0; std r0; stdu r1`. [docs/GETTING_STARTED.md:88-88]()
2.  **Leaf function detection**: Finds `bl` targets that do not have a prologue. [docs/GETTING_STARTED.md:89-89]()
3.  **Branch target detection**: Locates addresses targeted by branches outside of already identified functions. [docs/GETTING_STARTED.md:90-90]()

### Step 4: Create a Project

Copy the template project and configure it for your game.
```bash
# Copy the project template
cp -r templates/project/ my_game/
cd my_game/

# Edit config.toml -- set the elf_path
# Edit CMakeLists.txt -- set the project name
```
[docs/GETTING_STARTED.md:96-102]()

### Step 5: Lift PPU Code to C

The `ppu_lifter.py` tool translates the PPU assembly code into C source code.
```bash
python ../tools/ppu_lifter.py game/EBOOT.ELF \
    --functions functions.json \
    --output src/recomp/
```
[docs/GETTING_STARTED.鳴:107-110]()

This process generates:
*   `ppu_recomp.c`: A large C file containing all lifted PPU functions. [docs/GETTING_STARTED.md:113-113]()
*   `ppu_recomp.h`: Header file with function declarations and helpers. [docs/GETTING_STARTED.md:114-114]()
*   Integration files generated by the game's `recompile.py` pipeline. [docs/GETTING_STARTED.md:115-115]()

**Post-processing**: If your game project includes a `post_lift.py` script, run it to perform additional steps like renaming `.c` to `.cpp`, patching headers, and applying function split fallthrough fixes. [docs/GETTING_STARTED.md:117-121]()
```bash
python tools/post_lift.py --recomp-dir src/recomp/
```
[docs/GETTING_STARTED.md:119-120]()

### Step 6: Build the Recompiled Game

Build your game project using CMake.
```bash
cmake -B build -G Ninja -DPS3RECOMP_DIR=/path/to/ps3recomp
cmake --build build
```
[docs/GETTING_STARTED.md:125-127]()

On MSVC, the template `CMakeLists.txt` automatically handles the `/bigobj` flag, which is necessary for compiling large generated source files. [docs/GETTING_STARTED.md:129-129]()

### Step 7: Run

Execute your recompiled game:
```bash
./build/my_game
```
[docs/GETTING_STARTED.md:134-135]()

You should observe:
*   `[init]` messages indicating runtime initialization (VM, syscalls, HLE modules). [docs/GETTING_STARTED.md:138-138]()
*   `[HLE]` messages when PS3 API functions are called. [docs/GETTING_STARTED.md:139-139]()
*   `[LV2]` messages for unimplemented system calls. [docs/GETTING_STARTED.md:140-140]()
*   A window opening for RSX graphics output (using either a null or D3D12 backend). [docs/GETTING_STARTED.md:141-141]()

**Expected first-run behavior**: The CRT startup executes, the game loads libraries via `cellSysmoduleLoadModule`, and then begins its initialization sequence. Unimplemented HLE functions will appear as `[HLE] UNIMPLEMENTED`. You can add bridges for these in your game's `hle_modules.cpp`. [docs/GETTING_STARTED.md:144-145]()

Sources:
*   [docs/GETTING_STARTED.md:59-145]()

## Project Structure

After setting up your project, its directory structure will resemble the following:

```
my_game/
  CMakeLists.txt          # Build configuration
  config.toml             # Recompiler settings
  main.cpp                # Entry point (from template)
  stubs.cpp               # Game-specific overrides
  recompiled/             # Generated by the recompiler
    functions_0001.c
    functions_0002.c
    ...
    func_table.cpp
    data_segments.c
  build/                  # CMake build directory
```
[docs/GETTING_STARTED.md:151-163]()

Sources:
*   [docs/GETTING_STARTED.md:147-163]()

## Troubleshooting

### "Unimplemented NID 0xXXXXXXXX in module YYY"

This message indicates that the game is attempting to call a PS3 API function for which no HLE stub exists in `ps3recomp`. [docs/GETTING_STARTED.md:169-169]()
1.  **Stub it**: If the function is trivial (e.g., always returns `CELL_OK`), add a basic stub in `stubs.cpp`. [docs/GETTING_STARTED.md:170-170]()
2.  **Identify**: Look up the NID in `tools/nid_db.json` to find the human-readable function name. [docs/GETTING_STARTED.md:171-171]()
3.  **Reference**: Consult RPCS3's source code for reference implementations of the function. [docs/GETTING_STARTED.md:172-172]()

### Crash on startup / segfault

*   **Debug**: Enable `break_on_unimplemented = true` in `config.toml` and run the application under a debugger to pinpoint the crash. [docs/GETTING_STARTED.md:176-176]()
*   **Decryption**: Ensure the ELF was decrypted correctly; incorrect keys can lead to garbage code and crashes. [docs/GETTING_STARTED.md:177-177]()
*   **Memory Layout**: Verify that the game's required memory layout is correctly configured, as some games depend on specific address ranges. [docs/GETTING_STARTED.md:178-178]()

### Graphics not rendering

*   **Backend**: The RSX command processor tracks GPU state, but requires a rendering backend to display anything. [docs/GETTING_STARTED.md:182-182]()
*   **Null Backend**: Start with `rsx_null_backend_init()` to confirm command flow without actual rendering. [docs/GETTING_STARTED.md:183-183]()
*   **D3D12 Backend**: Switch to `rsx_d3d12_backend_init()` for real GPU rendering. [docs/GETTING_STARTED.md:184-184]()
*   **Documentation**: Refer to `RSX_GRAPHICS.md` for detailed information on the graphics architecture. [docs/GETTING_STARTED.md:185-185]()

### Audio crackling or silence

*   **Module Configuration**: Ensure `cellAudio` is set to `"hle"` in your `config.toml` modules configuration. [docs/GETTING_STARTED.md:189-189]()
*   **Backend Match**: Verify that the audio backend configured matches your operating system (e.g., `wasapi` for Windows, `pulseaudio` for Linux). [docs/GETTING_STARTED.md:190-190]()
*   **Buffer Size**: Increase `buffer_size` to reduce crackling, though this may increase latency. [docs/GETTING_STARTED.md:191-191]()

### Recompiler fails on indirect branches

*   **Static Resolution**: Some indirect branches (function pointers, virtual calls, switch tables) cannot be resolved statically during recompilation. [docs/GETTING_STARTED.md:195-195]()
*   **Runtime Dispatch**: The recompiler generates a runtime dispatch table to handle these cases. [docs/GETTING_STARTED.md:196-196]()
*   **Manual Fix**: If a jump target is missing, you may need to add it manually to the function table. [docs/GETTING_STARTED.md:197-197]()

### Build errors in generated code

*   **Compiler Standards**: Confirm that your compiler fully supports C17 and C++20. [docs/GETTING_STARTED.md:201-201]()
*   **MSVC**: For MSVC, add `/Zc:__cplusplus` to ensure the correct C++ standard version is reported. [docs/GETTING_STARTED.md:202-202]()
*   **Manual Fixup**: Complex instruction patterns in generated code might occasionally require manual adjustments. [docs/GETTING_STARTED.md:203-203]()

Sources:
*   [docs/GETTING_STARTED.md:167-203]()

## Next Steps

Once you have successfully built and run a basic recompiled project, consider exploring these resources:

*   **Game Porting Guide**: A comprehensive 12-phase walkthrough for porting new PS3 games, including a case study on `flOw`. [docs/GETTING_STARTED.md:211-211]()
*   **Custom Modules**: Learn how to write new HLE modules to extend `ps3recomp`'s functionality. [docs/GETTING_STARTED.md:212-212]()
*   **RSX Graphics**: Detailed information on the RSX command processor, D3D12/Vulkan backends, and shader translation. [docs/GETTING_STARTED.md:213-213]()
*   **FAQ & Troubleshooting**: A collection of common issues and their solutions. [docs/GETTING_STARTED.md:214-214]()
*   **Contributing**: Guidelines on how to contribute code and documentation to the project. [docs/GETTING_STARTED.md:215-215]()

For reference, consult the following documentation:
*   **Runtime**: Covers the Virtual Memory Manager, PPU/SPU contexts, types, and syscalls. [docs/GETTING_STARTED.md:218-218]()
*   **Syscalls**: Details the LV2 kernel syscall implementation. [docs/GETTING_STARTED.md:219-219]()

Sources:
*   [docs/GETTING_STARTED.md:207-219]()

## Diagram: ps3recomp Build Process
```mermaid
graph TD
    subgraph "User Actions"
        A[Clone Repository] --> B{Install Python Deps};
        B --> C[Create Build Directory];
        C --> D[Configure CMake];
        D --> E[Build Runtime Library];
        E --> F[Verify Runtime Library];
    end

    subgraph "ps3recomp Repository"
        G[ps3recomp/]
        G -- "tools/requirements.txt" --> B;
        G -- "CMakeLists.txt" --> D;
        G -- "libs/" --> E;
        G -- "runtime/" --> E;
        G -- "include/" --> E;
    end

    subgraph "Build System"
        H[CMake]
        I[Ninja/Make/MSVC]
    end

    subgraph "Output"
        J[build/libps3recomp_runtime.a]
        K[build/ps3recomp_runtime.lib]
    end

    D -- "Generates build files" --> I;
    I -- "Compiles C/C++ sources" --> J;
    I -- "Compiles C/C++ sources" --> K;

    F -- "Checks for" --> J;
    F -- "Checks for" --> K;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
*   [docs/GETTING_STARTED.md:34-54]()
*   [docs/BUILDING.md:63-113]()
*   [CMakeLists.txt:1-115]()

## Diagram: Recompilation Pipeline Overview
```mermaid
graph TD
    subgraph "Input"
        A[Encrypted EBOOT.BIN (SELF)]
        B[Decrypted EBOOT.ELF]
        C[Game-specific config.toml]
        D[Game-specific stubs.cpp]
    end

    subgraph "Tools (Python)"
        E[tools/decrypt_self.py]
        F[tools/elf_parser.py --info]
        G[tools/prx_analyzer.py --coverage]
        H[tools/find_functions.py]
        I[tools/ppu_lifter.py]
        J[tools/post_lift.py (Optional)]
    end

    subgraph "Generated Code & Project"
        K[functions.json]
        L[my_game/ (Template Project)]
        M[src/recomp/ppu_recomp.c]
        N[src/recomp/ppu_recomp.h]
        O[src/recomp/func_table.cpp]
        P[src/recomp/data_segments.c]
    end

    subgraph "Build & Run"
        Q[CMake Build System]
        R[Host Compiler (GCC/Clang/MSVC)]
        S[ps3recomp_runtime Library]
        T[Native Executable (my_game)]
    end

    A -- "Decrypts" --> E;
    E -- "Outputs" --> B;
    B -- "Analyzes structure" --> F;
    B -- "Analyzes HLE coverage" --> G;
    B -- "Finds PPU function boundaries" --> H;
    H -- "Outputs" --> K;
    B -- "Lifts PPU code" --> I;
    K -- "Used by" --> I;
    I -- "Generates" --> M;
    I -- "Generates" --> N;
    I -- "Generates" --> O;
    I -- "Generates" --> P;
    M,N,O,P -- "Processed by" --> J;

    L -- "Includes" --> C;
    L -- "Includes" --> D;
    L -- "Uses" --> M,N,O,P;
    L -- "Configures" --> Q;
    Q -- "Compiles with" --> R;
    Q -- "Links with" --> S;
    R -- "Produces" --> T;
    S -- "Provides VM, HLE, Syscalls" --> T;
    T -- "Executes" --> "Game Logic";

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
    style Q fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
    style T fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
*   [docs/GETTING_STARTED.md:59-145]()
*   [docs/ARCHITECTURE.md:20-62]()

---

# Page: Project Structure and Configuration

# Project Structure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config/example.toml](config/example.toml)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)
- [include/ps3emu/endian.h](include/ps3emu/endian.h)

</details>



This page details the top-level directory structure of the `ps3recomp` project, explains the purpose of each major component, and describes the configuration options available through the `config/example.toml` file and the `templates/project/` game project template.

## Top-Level Directory Layout

The `ps3recomp` codebase is organized into several key directories, each serving a distinct purpose in the static recompilation pipeline and runtime execution.

```mermaid
graph TD
    A[ps3recomp/] --> B[tools/]
    A --> C[runtime/]
    A --> D[libs/]
    A --> E[include/ps3emu/]
    A --> F[templates/project/]
    A --> G[config/]
    A --> H[docs/]
    A --> I[patches/]

    B -- "Binary analysis & recompilation pipeline" --> B1[elf_parser.py]
    B -- " " --> B2[ppu_lifter.py]
    B -- " " --> B3[spu_lifter.py]
    B -- " " --> B4[prx_analyzer.py]
    B -- " " --> B5[nid_database.py]
    B -- " " --> B6[generate_stubs.py]

    C -- "Core runtime for recompiled executables" --> C1[ppu/]
    C -- " " --> C2[spu/]
    C -- " " --> C3[memory/]
    C -- " " --> C4[syscalls/]

    D -- "High-Level Emulation (HLE) library implementations" --> D1[audio/]
    D -- " " --> D2[video/]
    D -- " " --> D3[input/]
    D -- " " --> D4[network/]
    D -- " " --> D5[filesystem/]
    D -- " " --> D6[system/]
    D -- " " --> D7[spurs/]
    D -- " " --> D8[sync/]
    D -- " " --> D9[codec/]
    D -- " " --> D10[font/]
    D -- " " --> D11[misc/]

    E -- "Public API headers" --> E1[ps3types.h]
    E -- " " --> E2[endian.h]
    E -- " " --> E3[nid.h]
    E -- " " --> E4[module.h]

    F -- "Starter template for new game ports" --> F1[CMakeLists.txt]
    F -- " " --> F2[main.cpp]
    F -- " " --> F3[stubs.cpp]
    F -- " " --> F4[config.toml]

    G -- "Reference configurations" --> G1[example.toml]

    H -- "Documentation" --> H1[ARCHITECTURE.md]
    H -- " " --> H2[GETTING_STARTED.md]

    I -- "Patches for upstream tools" --> I1[xenonrecomp-ppu.patch]
```
**Diagram 1: Top-Level Project Structure**

### `tools/`
This directory contains Python scripts responsible for the static recompilation pipeline. These tools analyze PS3 binaries (ELF, SELF, PRX), disassemble PowerPC (PPU) and SPU instructions, lift them into C source code, and perform various analyses like NID resolution and stub generation.
*   `elf_parser.py`: Parses PS3 ELF/SELF/PRX binaries, extracts segments, and analyzes import/export tables [README.md:54]().
*   `ppu_disasm.py`: Disassembles PowerPC 64-bit instructions, including PS3-specific extensions [README.md:55]().
*   `ppu_lifter.py`: Translates PPU assembly into C code [README.md:56]().
*   `spu_disasm.py`: Disassembles SPU instruction set [README.md:57]().
*   `spu_lifter.py`: Translates SPU assembly into C code [README.md:58]().
*   `prx_analyzer.py`: Analyzes PRX imports/exports and NIDs to assess HLE coverage [README.md:62]().
*   `nid_database.py`: Resolves Function Name IDs (NIDs) to human-readable names [README.md:63]().
*   `generate_stubs.py`: Automatically generates HLE stubs based on RPCS3 modules [README.md:65]().

### `runtime/`
This directory houses the core C/C++ runtime library (`libps3recomp_runtime.a` or `ps3recomp_runtime.lib`) that recompiled executables link against [docs/GETTING_STARTED.md:43](). It provides the necessary environment for the recompiled PS3 code to execute on a host system.
*   `ppu/`: Contains the PPU execution context, including register definitions (`ppu_context.h`), memory access macros (`ppu_memory.h`), and instruction operation macros (`ppu_ops.h`) [README.md:68-71]().
*   `spu/`: Manages the SPU execution context, local store, channel operations, DMA engine, and includes self-contained SPU runtime tests [README.md:73-78]().
*   `memory/`: Implements the virtual memory manager (`vm.h`) for the 4 GB guest address space and PS3 atomic operations (`atomic.h`) [README.md:80-81]().
*   `syscalls/`: Provides implementations for LV2 kernel system calls, such as thread management (`sys_ppu_thread.h`), synchronization primitives (`sys_mutex.h`), memory allocation (`sys_memory.h`), and filesystem operations (`sys_fs.h`) [README.md:83-87](). The `lv2_syscall_table.h` defines the full syscall dispatch table [README.md:87]().

### `libs/`
This directory contains High-Level Emulation (HLE) implementations for various PS3 system modules. These modules replace native PS3 library calls with host-native equivalents, improving performance and simplifying porting.
*   `audio/`: HLE for `cellAudio`, `cellAdec`, etc. [README.md:90]().
*   `video/`: HLE for `cellGcmSys`, `cellResc`, `cellVideoOut`, etc. [README.md:91]().
*   `input/`: HLE for `cellPad`, `cellKb`, `cellMouse`, etc. [README.md:92]().
*   `network/`: HLE for `cellNetCtl`, `cellHttp`, `cellHttps`, etc. [README.md:93]().
*   `filesystem/`: HLE for `cellFs`, `cellGame`, `cellSaveData`, etc. [README.md:94]().
*   `system/`: HLE for `cellSysutil`, `cellSysmodule`, `sysPrxForUser`, etc. [README.md:95]().
*   `spurs/`: HLE for `cellSpurs`, `cellFiber`, `cellSpursJq`, `cellDaisy` (SPU task management) [README.md:96]().
*   `sync/`: HLE for `cellSync`, `cellSync2` (cross-PPU/SPU synchronization) [README.md:97]().
*   `codec/`: HLE for `cellJpgDec`, `cellPngDec`, `cellGifDec`, `cellPamf`, `cellDmux`, etc. [README.md:98]().
*   `font/`: HLE for `cellFont`, `cellFontFT`, `cellFreeType`, `cellL10n` [README.md:99]().
*   `misc/`: Various other HLE stubs for peripheral modules [README.md:100]().

### `include/ps3emu/`
This directory holds public API headers that define fundamental PS3 types, endian conversion utilities, the NID system, and the module registration framework.
*   `ps3types.h`: Defines fundamental PS3 types like `u8`-`u128` and `s8`-`s64` [README.md:103]().
*   `endian.h`: Provides platform-aware byte swap intrinsics and templated conversion functions for big-endian to host-endian translation [include/ps3emu/endian.h:1-118](). This is crucial because PS3 is big-endian, while most host systems are little-endian [docs/ARCHITECTURE.md:81-82]().
*   `nid.h`: Defines NID hashing and lookup mechanisms [README.md:105]().
*   `module.h`: Implements the module registration framework [README.md:106]().
*   `error_codes.h`: Lists PS3 system error codes (e.g., `CELL_OK`, `CELL_E*`) [README.md:107]().

### `templates/project/`
This directory provides a starter template for new game ports, offering a basic project structure and essential files to begin recompilation.
*   `CMakeLists.txt`: The build system configuration for the game project [README.md:110]().
*   `main.cpp`: The application entry point for the recompiled game [README.md:111]().
*   `stubs.cpp`: A file for game-specific function overrides and custom HLE implementations [README.md:112]().
*   `config.toml`: The recompiler configuration file, which is copied and customized for each game project [README.md:113]().

### `config/`
This directory contains reference configurations, primarily `example.toml`.
*   `example.toml`: A comprehensive example configuration file demonstrating all available options for the recompiler [README.md:116]().

Sources: [README.md:52-117](), [include/ps3emu/endian.h:1-118](), [docs/ARCHITECTURE.md:81-82](), [docs/GETTING_STARTED.md:43]()

## Configuration File (`config/example.toml`)

The `config/example.toml` file serves as a template for configuring the recompilation process and the runtime behavior of a recompiled game. It is designed to be copied to a game's project directory (e.g., `my_game/config.toml`) and customized [docs/GETTING_STARTED.md:100]().

```mermaid
graph TD
    A[config/example.toml] --> B[input]
    A --> C[output]
    A --> D[recompiler]
    A --> E[modules]
    A --> F[memory]
    A --> G[threading]
    A --> H[graphics]
    A --> I[audio]
    A --> J[input_mapping]
    A --> K[debug]

    B -- "Path to decrypted ELF, SFO, PRX modules" --> B1[elf_path]
    B -- " " --> B2[sfo_path]
    B -- " " --> B3[prx_paths]

    C -- "Generated C source directory, function prefix, splitting options" --> C1[output_dir]
    C -- " " --> C2[func_prefix]
    C -- " " --> C3[generate_func_table]
    C -- " " --> C4[split_functions]
    C -- " " --> C5[functions_per_file]

    D -- "Optimization level, paired-single handling, inlining, bounds checking" --> D1[optimization_level]
    D -- " " --> D2[handle_paired_singles]
    D -- " " --> D3[inline_leaf_functions]
    D -- " " --> D4[max_inline_depth]
    D -- " " --> D5[bounds_checking]
    D -- " " --> D6[emit_comments]
    D -- " " --> D7[detect_jump_tables]

    E -- "Per-module strategy: hle, lle, auto" --> E1[cellSysutil = "hle"]
    E -- " " --> E2[cellSpurs = "auto"]

    F -- "Main RAM, VRAM, thread stack sizes" --> F1[main_ram_mb]
    F -- " " --> F2[vram_mb]
    F -- " " --> F3[thread_stack_kb]

    G -- "Max PPU/SPU threads, host threads, SPU backend" --> G1[max_ppu_threads]
    G -- " " --> G2[max_spu_threads]
    G -- " " --> G3[use_host_threads]
    G -- " " --> G4[spu_backend]

    H -- "Rendering backend, window dimensions, VSync, scaling" --> H1[backend]
    H -- " " --> H2[width]
    H -- " " --> H3[height]
    H -- " " --> H4[vsync]
    H -- " " --> H5[scale_factor]
    H -- " " --> H6[aniso_filter]
    H -- " " --> H7[force_widescreen]

    I -- "Audio backend, sample rate, buffer size, volume" --> I1[backend]
    I -- " " --> I2[sample_rate]
    I -- " " --> I3[buffer_size]
    I -- " " --> I4[volume]

    J -- "Controller backend, keyboard mapping" --> J1[backend]
    J -- " " --> J2[input_mapping.keyboard]

    K -- "Logging, unimplemented syscall breaks, disassembly dumps, breakpoints" --> K1[log_hle_calls]
    K2[log_missing_nids]
    K3[break_on_unimplemented]
    K4[dump_disassembly]
    K5[breakpoint_address]
    K6[trace_file]
    K7[perf_sample_interval_ms]
```
**Diagram 2: `config.toml` Configuration Sections**

### `[input]`
This section defines the input files for the recompiler.
*   `elf_path`: Specifies the path to the decrypted PS3 ELF binary (e.g., `game/EBOOT.ELF`) [config/example.toml:13]().
*   `sfo_path`: Optional path to `PARAM.SFO` for game metadata [config/example.toml:16]().
*   `prx_paths`: Optional list of additional PRX modules to include in recompilation [config/example.toml:19]().

### `[output]`
Controls how the generated C source files are organized.
*   `output_dir`: The directory where generated C source files will be placed (default: `recompiled/`) [config/example.toml:26]().
*   `func_prefix`: A prefix added to generated function names (default: `recomp_`) [config/example.toml:29]().
*   `generate_func_table`: If `true`, a combined function table source file is generated [config/example.toml:32]().
*   `split_functions`: If `true`, output is split into multiple files, one per function [config/example.toml:35]().
*   `functions_per_file`: Maximum functions per output file when `split_functions` is `false` [config/example.toml:38]().

### `[recompiler]`
Configures the behavior of the PPU and SPU lifters.
*   `optimization_level`: Controls the level of optimization applied during lifting (0 = none, 1 = basic, 2 = full) [config/example.toml:45]().
*   `handle_paired_singles`: Enables handling of paired-single (PS) floating-point instructions [config/example.toml:48]().
*   `inline_leaf_functions`: If `true`, small leaf functions are inlined [config/example.toml:51]().
*   `max_inline_depth`: Maximum depth for function inlining [config/example.toml:54]().
*   `bounds_checking`: If `true`, emits boundary checks on memory accesses (slower but helps debug) [config/example.toml:57]().
*   `emit_comments`: If `true`, generated C code includes comments with original disassembly [config/example.toml:60]().
*   `detect_jump_tables`: If `true`, the recompiler attempts to detect and recompile switch/jump tables [config/example.toml:63]().

### `[modules]`
Defines the strategy for resolving PS3 modules. Each module can be set to `"hle"`, `"lle"`, or `"auto"` [config/example.toml:70-72]().
*   `"hle"`: Uses `ps3recomp`'s built-in High-Level Emulation stubs [config/example.toml:73]().
*   `"lle"`: Recompiles the PRX and uses native code [config/example.toml:74]().
*   `"auto"`: Prefers HLE if available, otherwise falls back to LLE [config/example.toml:75]().
Examples include `cellSysutil = "hle"`, `cellSpurs = "auto"`, etc. [config/example.toml:77-94]().

### `[memory]`
Configures the guest memory layout.
*   `main_ram_mb`: Size of main RAM in MB (PS3: 256 MB) [config/example.toml:100]().
*   `vram_mb`: Size of video RAM in MB (PS3: 256 MB) [config/example.toml:103]().
*   `thread_stack_kb`: Per-thread stack size in KB [config/example.toml:106]().
*   `base_address`: Base address for guest memory in host address space (0 for auto) [config/example.toml:109]().

### `[threading]`
Settings related to PPU and SPU thread management.
*   `max_ppu_threads`: Maximum simultaneous PPU threads [config/example.toml:116]().
*   `max_spu_threads`: Maximum simultaneous SPU threads (0 disables SPU support) [config/example.toml:119]().
*   `use_host_threads`: If `true`, maps each PPU thread to a host OS thread [config/example.toml:122]().
*   `spu_backend`: SPU emulation strategy: `"interpreter"`, `"recompiler"`, or `"disabled"` [config/example.toml:125]().

### `[graphics]`
Configures the graphics rendering backend and display settings.
*   `backend`: Rendering backend to use (e.g., `"vulkan"`, `"d3d12"`, `"opengl"`, `"null"`) [config/example.toml:132]().
*   `width`, `height`: Window dimensions (0 uses game's native resolution) [config/example.toml:135-136]().
*   `vsync`: VSync mode: `"on"`, `"off"`, `"adaptive"` [config/example.toml:139]().
*   `scale_factor`: Resolution scale multiplier [config/example.toml:142]().
*   `aniso_filter`: Anisotropic filtering override (0 for game default) [config/example.toml:145]().
*   `force_widescreen`: If `true`, forces a 16:9 aspect ratio [config/example.toml:148]().

### `[audio]`
Configures the audio output.
*   `backend`: Audio backend (e.g., `"wasapi"`, `"pulseaudio"`, `"coreaudio"`, `"sdl"`, `"null"`) [config/example.toml:156-158]().
*   `sample_rate`: Output sample rate in Hz [config/example.toml:161]().
*   `buffer_size`: Audio buffer size in samples (lower = less latency, higher = less stutter) [config/example.toml:164]().
*   `volume`: Master volume (0.0 - 1.0) [config/example.toml:167]().

### `[input_mapping]`
Configures controller and keyboard input.
*   `backend`: Controller backend (e.g., `"sdl"`, `"xinput"`, `"dinput"`, `"null"`) [config/example.toml:174]().
*   `[input_mapping.keyboard]`: Maps keyboard scancodes to PS3 buttons (e.g., `up = "W"`, `cross = "Space"`) [config/example.toml:179-193]().

### `[debug]`
Provides various debugging and development options.
*   `log_hle_calls`: If `true`, logs every HLE function call to stdout [config/example.toml:200]().
*   `log_missing_nids`: If `true`, warns on unresolved NID imports [config/example.toml:203]().
*   `break_on_unimplemented`: If `true`, traps into the debugger on unimplemented syscalls [config/example.toml:206]().
*   `dump_disassembly`: If `true`, dumps generated assembly for each recompiled function [config/example.toml:209]().
*   `breakpoint_address`: Sets a breakpoint at a specific guest address (0 for none) [config/example.toml:212]().
*   `trace_file`: Path to a file for function call recording (empty disables) [config/example.toml:215]().
*   `perf_sample_interval_ms`: Performance counter sampling interval in milliseconds (0 disables) [config/example.toml:218]().

Sources: [config/example.toml:1-219](), [docs/GETTING_STARTED.md:100]()

## Game Project Template (`templates/project/`)

The `templates/project/` directory provides a minimal, ready-to-use project structure for porting a new PS3 game. It is designed to be copied and customized for each specific game [docs/GETTING_STARTED.md:97]().

```mermaid
graph TD
    A[templates/project/] --> B[CMakeLists.txt]
    A --> C[main.cpp]
    A --> D[stubs.cpp]
    A --> E[config.toml]

    B -- "Build system configuration" --> B1["project(MyGame)"]
    B -- " " --> B2["add_executable(MyGame main.cpp stubs.cpp)"]
    B -- " " --> B3["target_link_libraries(MyGame ps3recomp_runtime)"]

    C -- "Application entry point" --> C1["int main(int argc, char* argv[])"]
    C -- " " --> C2["ps3emu::init()"]
    C -- " " --> C3["ps3emu::run_game()"]

    D -- "Game-specific function overrides" --> D1["void register_game_stubs()"]
    D -- " " --> D2["ps3emu::register_hle_function(...)"]

    E -- "Recompiler configuration" --> E1["elf_path = \"game/EBOOT.ELF\""]
    E -- " " --> E2["output_dir = \"recompiled/\""]
    E -- " " --> E3["modules.cellSysutil = \"hle\""]
```
**Diagram 3: Game Project Template Structure**

### `CMakeLists.txt`
This file defines the build system for the recompiled game. It typically includes:
*   Setting the project name.
*   Adding the main executable, linking against the `ps3recomp_runtime` library.
*   Including generated source files from the recompilation process.
*   Configuring compiler flags, especially for large generated files (e.g., `/bigobj` for MSVC) [docs/GETTING_STARTED.md:129]().

### `main.cpp`
This is the primary entry point for the recompiled application. It handles the initialization of the `ps3recomp` runtime and starts the game execution.
*   `ps3emu::init()`: Initializes the core `ps3recomp` runtime components, such as the virtual memory manager, syscall dispatch, and HLE modules [docs/GETTING_STARTED.md:139]().
*   `ps3emu::run_game()`: Transfers control to the recompiled game's entry point.

### `stubs.cpp`
This file is intended for game-specific function overrides and custom High-Level Emulation (HLE) implementations.
*   `register_game_stubs()`: A function where game-specific NID overrides and custom HLE functions are registered using `ps3emu::register_hle_function()` [docs/GETTING_STARTED.md:155](). This is crucial for handling PS3 API calls that are not yet fully implemented in the generic `libs/` modules or require game-specific behavior.

### `config.toml`
A copy of `config/example.toml` that is customized for the specific game being ported. This file dictates the recompiler's behavior and runtime settings for the game [docs/GETTING_STARTED.md:100]().

Sources: [README.md:109-113](), [docs/GETTING_STARTED.md:97-102](), [docs/GETTING_STARTED.md:129](), [docs/GETTING_STARTED.md:139](), [docs/GETTING_STARTED.md:155]()

---

# Page: Recompilation Pipeline (Tools)

# Recompilation Pipeline (Tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)
- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)

</details>



The `ps3recomp` project includes a Python-based toolchain located in the `tools/` directory [README.md:53-66]() that transforms PlayStation 3 ELF, SELF, and PRX binaries into C source code. This process, known as static recompilation, allows PS3 games to run natively on modern platforms without the overhead of dynamic recompilation or interpretation. This page provides a high-level overview of the tools involved and their roles in the recompilation pipeline. Detailed explanations for each tool and its specific functionalities are provided in dedicated child pages.

The overall pipeline involves several stages, starting from binary analysis and progressing through disassembly, lifting to C code, and finally compilation into a native executable. Each stage is designed to be modular, allowing for independent execution and easier debugging.

## Pipeline Overview

The recompilation process can be visualized as a series of transformations:

```mermaid
graph TD
    A[EBOOT.BIN (encrypted SELF)] --> B{elf_parser.py};
    B -- "ELF structure, imports, exports, segments" --> C{ppu_disasm.py};
    C -- "Assembly listing with control flow info" --> D{ppu_lifter.py};
    D -- "C source files with function pointer table" --> E[CMake + Compiler + ps3recomp_runtime];
    E -- "Native executable" --> F[🎮 Run!];

    subgraph Stage 1: Parse and analyze
        B
    end

    subgraph Stage 2: Disassemble
        C
    end

    subgraph Stage 3: Lift to C
        D
    end

    subgraph Stage 4: Compile
        E
    end
```
Sources: [docs/TOOLS.md:22-52]()

## ELF Parsing and Binary Analysis

The initial step in the recompilation pipeline involves thoroughly analyzing the PS3 binary. This stage is primarily handled by `elf_parser.py`, which can decrypt SELF containers, parse ELF headers, extract segments like `.text`, `.data`, `.rodata`, and `.bss`, and process import/export tables [docs/TOOLS.md:60-71](). It also handles relocation entries and symbol table extraction, producing a structured JSON report of the binary's metadata [docs/TOOLS.md:72-99]().

Additionally, `prx_analyzer.py` is used to analyze PRX (PlayStation Executable) module dependencies and assess High-Level Emulation (HLE) coverage, while `nid_database.py` assists in resolving Function Name IDs (NIDs) [README.md:63-64]().

For details, see [ELF Parsing and Binary Analysis](#2.1).

Sources: [README.md:63-64](), [docs/TOOLS.md:60-99]()

## PPU Disassembly and Lifting

After binary analysis, the PowerPC Unified Processor (PPU) code is disassembled and "lifted" into C source code. `ppu_disasm.py` is responsible for disassembling PowerPC 64-bit machine code, including PS3-specific extensions like VMX/AltiVec SIMD instructions [docs/TOOLS.md:119-140](). It performs control flow analysis to identify function boundaries, branch targets, and jump table patterns [docs/TOOLS.md:170-176]().

The disassembled instructions are then processed by `ppu_lifter.py`, which translates them into equivalent C code [docs/TOOLS.md:179-182](). This tool generates C source files that can be compiled by a standard C/C++ compiler, effectively transforming the low-level assembly into a more portable and readable format.

For details, see [PPU Disassembly and Lifting](#2.2).

Sources: [docs/TOOLS.md:119-140](), [docs/TOOLS.md:170-176](), [docs/TOOLS.md:179-182]()

## SPU Disassembly and Lifting

The Synergistic Processor Units (SPUs) are specialized vector processors within the Cell Broadband Engine. The recompilation pipeline also supports disassembling and lifting SPU code. `spu_disasm.py` handles the decoding of SPU Instruction Set Architecture (ISA) instructions, while `spu_lifter.py` generates C code for SPU functions [README.md:57-58]().

Auxiliary tools like `find_spu_functions.py` help in identifying SPU function boundaries, `extract_spu_images.py` extracts embedded SPU images from PRX/ELF files, and `wrap_spu_elf.py` wraps raw SPU blobs as loadable ELFs [README.md:59-61](). The generated SPU C code often follows a specific trampoline pattern and interacts with the `spu_recomp_register` mechanism for runtime dispatch.

For details, see [SPU Disassembly and Lifting](#2.3).

Sources: [README.md:57-61]()

## Ghidra Integration and Stub Generation

For more advanced analysis, `ps3recomp` can integrate with Ghidra, a software reverse engineering suite. This optional pipeline leverages Ghidra's powerful analysis capabilities to enhance the recompilation process. `ghidra_analyze.py` orchestrates headless Ghidra analysis, while `ExportAnalysisJson.java` is a Ghidra script that exports functions, symbols, and strings into a JSON format.

The exported data is then used by `ghidra_names.py` to generate meaningful names for recompiled code. Finally, `generate_stubs.py` automates the creation of High-Level Emulation (HLE) stubs based on RPCS3 modules, which are crucial for bridging the recompiled game code with the host system's functionalities [README.md:65]().

For details, see [Ghidra Integration and Stub Generation](#2.4).

Sources: [README.md:65]()

---

# Page: ELF Parsing and Binary Analysis

# ELF Parsing and Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)
- [tools/nid_database.py](tools/nid_database.py)

</details>



This page details the tools responsible for the initial analysis of PS3 executable binaries (ELF, SELF, PRX formats). It covers `elf_parser.py` for extracting structural information, `prx_analyzer.py` for understanding module dependencies and High-Level Emulation (HLE) coverage, and `nid_database.py` for NID (Name ID) lookup and computation. These tools form the foundational first stage of the recompilation pipeline, providing critical metadata for subsequent disassembly and lifting processes.

## ELF Parsing with `elf_parser.py`

`elf_parser.py` is a Python script designed to parse and extract information from PS3 ELF, SELF, and PRX binary files [docs/TOOLS.md:58-60](). It handles various aspects of the ELF format, including decryption of SELF containers, header parsing, segment extraction, and analysis of import/export tables.

### Capabilities

The script performs the following key functions:
1.  **SELF decryption**: Decrypts Sony SELF container format if decryption keys are provided [docs/TOOLS.md:64]().
2.  **ELF header parsing**: Reads the ELF64 header, program headers, and section headers [docs/TOOLS.md:65]().
3.  **Segment extraction**: Identifies and extracts `.text` (code), `.data`, `.rodata`, and `.bss` segments [docs/TOOLS.md:66]().
4.  **Import/export table parsing**: Extracts NID tables from PRX-style import/export stubs [docs/TOOLS.md:67]().
5.  **Relocation processing**: Reads relocation entries for position-dependent code [docs/TOOLS.md:68]().
6.  **Symbol table extraction**: Extracts symbol names and addresses if present [docs/TOOLS.md:69]().
7.  **Metadata output**: Produces a structured JSON report of the binary's contents [docs/TOOLS.md:70]().

### Usage

`elf_parser.py` can be used from the command line to perform various analysis tasks:
*   Basic analysis: `python tools/elf_parser.py path/to/EBOOT.ELF --info` [docs/TOOLS.md:76]()
*   Full analysis with output to a directory: `python tools/elf_parser.py path/to/EBOOT.ELF --output analysis/` [docs/TOOLS.md:79]()
*   Decrypting SELF to ELF: `python tools/elf_parser.py path/to/EBOOT.BIN --decrypt --output analysis/` [docs/TOOLS.md:82]()
*   Extracting specific segments: `python tools/elf_parser.py path/to/EBOOT.ELF --extract-segments --output segments/` [docs/TOOLS.md:85]()

### Output Files

When run with the `--output` flag, `elf_parser.py` generates several JSON files containing detailed information about the ELF:

| File             | Contents                                      |
| :--------------- | :-------------------------------------------- |
| `elf_info.json`  | Header fields, entry point, architecture flags |
| `segments.json`  | All program header entries with addresses and sizes |
| `sections.json`  | All section header entries                    |
| `imports.json`   | `[{module, nid, name (if known)}, ...]`       |
| `exports.json`   | `[{nid, name, address}, ...]`                 |
| `relocations.json` | `[{offset, type, symbol, addend}, ...]`       |
| `symbols.json`   | `[{name, address, size, type}, ...]`          |

Sources: [docs/TOOLS.md:91-100]()

### Key Data Structures and PS3-Specific Extensions

The parser handles standard ELF header fields such as `e_type` (Executable or PRX), `e_machine` (PowerPC64 or SPU), `e_entry` (entry point address), `e_phnum` (number of program headers), and `e_shnum` (number of section headers) [docs/TOOLS.md:103-108]().

It also accounts for PS3-specific extensions:
*   PRX-style import/export stubs use a custom ELF note format [docs/TOOLS.md:111]().
*   SELF containers add encryption and signature layers around the ELF [docs/TOOLS.md:112]().
*   The SCE header contains metadata about required firmware version, flags, etc. [docs/TOOLS.md:113]().

Sources: [docs/TOOLS.md:58-114]()

## PRX Dependency Analysis with `prx_analyzer.py`

`prx_analyzer.py` is a tool used to analyze the dependencies between PRX modules and assess the High-Level Emulation (HLE) coverage of imported functions. It helps in understanding which system calls and library functions a game binary relies on.

### Purpose

This tool is crucial for:
*   **Dependency Graph Generation**: Visualizing the call relationships between the main executable and various PRX modules.
*   **HLE Coverage Assessment**: Identifying which imported NIDs (Name IDs) have corresponding HLE implementations in `ps3recomp` and which are currently unresolved. This helps prioritize HLE stub development.

### Workflow

1.  **Input**: Takes the `imports.json` file generated by `elf_parser.py` as input.
2.  **NID Resolution**: Uses `nid_database.py` to resolve NIDs to human-readable function names.
3.  **Dependency Mapping**: Maps imported functions to their respective modules.
4.  **HLE Status Check**: Compares resolved NIDs against the known HLE functions within `ps3recomp`'s runtime and library modules.
5.  **Output**: Generates reports, potentially including dependency graphs and lists of resolved/unresolved NIDs.

### Example Diagram: PRX Dependency Graph

```mermaid
graph TD
    A[EBOOT.ELF] --> B(cellGcmSys.prx)
    A --> C(cellFs.prx)
    A --> D(cellPad.prx)
    B --> E(sys_memory.prx)
    C --> E
    D --> F(sys_ppu_thread.prx)
    subgraph HLE Modules
        B
        C
        D
        E
        F
    end
```
Title: "Example PRX Dependency Graph"

Sources: [docs/TOOLS.md:15-16]()

## NID Database and Resolution with `nid_database.py`

`nid_database.py` is a utility for computing, storing, and looking up PS3 NIDs (Name IDs). NIDs are 32-bit identifiers used by the PS3 LV2 kernel for referencing exported and imported functions/variables in PRX modules [tools/nid_database.py:5-7]().

### NID Computation

A NID is computed as the first 4 bytes (big-endian) of the SHA-1 hash of the function name concatenated with a specific suffix [tools/nid_database.py:7]().

#### Algorithm
The `compute_nid` function [tools/nid_database.py:42-51]() implements this algorithm:
1.  Concatenate the function `name` (UTF-8 encoded) with `NID_SUFFIX` [tools/nid_database.py:47]().
2.  Compute the SHA-1 hash of the concatenated bytes [tools/nid_database.py:47]().
3.  Extract the first 4 bytes of the 20-byte digest [tools/nid_database.py:48]().
4.  Unpack these 4 bytes as a big-endian 32-bit unsigned integer [tools/nid_database.py:50]().

The standard `NID_SUFFIX` is a specific 12-byte sequence [tools/nid_database.py:36-39]().

#### Example
Computing the NID for `cellSysutilGetSystemParamInt`:
1.  **Concatenate**: `"cellSysutilGetSystemParamInt"` + `NID_SUFFIX`
2.  **SHA-1 hash** the result.
3.  **Extract** the first 4 bytes of the hash.
4.  **Interpret** as a big-endian 32-bit unsigned integer.

Sources: [docs/NID_SYSTEM.md:39-66]()

### Built-in Database

`nid_database.py` includes a built-in database of common function NIDs from major PS3 modules [tools/nid_database.py:53-57](). This database is a list of `(module_name, function_name)` tuples, and NIDs are computed at import time for readability [tools/nid_database.py:57](). Examples include functions from `cellSysutil`, `cellGcmSys`, `cellFs`, `cellPad`, `cellKb`, `cellMouse`, and `cellAudio` [tools/nid_database.py:59-200]().

### NID Resolution in `ps3recomp`

In `ps3recomp`, NID resolution happens during the recompilation phase [docs/NID_SYSTEM.md:118]():
1.  The ELF is parsed to extract all `(module, NID)` import pairs [docs/NID_SYSTEM.md:120]().
2.  Each NID is looked up in the precomputed database to get the function name [docs/NID_SYSTEM.md:121]().
3.  The import call site in the recompiled code is replaced with a direct call to the HLE implementation [docs/NID_SYSTEM.md:122]().
4.  Unresolved NIDs result in calls to a fallback function that logs a warning and returns `CELL_ENOSYS` [docs/NID_SYSTEM.md:123-124]().

#### Architecture of NID Resolution

```mermaid
graph TD
    A["Recompiled Code"] --> B["call_import(NID)"]
    B --> C["ps3_resolve_func_nid()"]
    C --> D["Module Registry"]
    D --> E["cellFs Module (func_table: NID -> handler)"]
    D --> F["cellPad Module (func_table: NID -> handler)"]
    D --> G["..."]
    E --> H["HLE function pointer"]
    F --> H
    G --> H
```
Title: "NID Resolution Architecture"

The `ps3_resolve_func_nid` function [docs/NID_SYSTEM.md:164-176]() iterates through all loaded modules in the `g_ps3_module_registry` [docs/NID_SYSTEM.md:167]() and attempts to find the NID in each module's function table (`m->func_table`) [docs/NID_SYSTEM.md:169](). If found, it returns the HLE function pointer (`e->handler`) [docs/NID_SYSTEM.md:170](). A similar mechanism exists for variable NIDs (`ps3_resolve_var_nid()`) [docs/NID_SYSTEM.md:178]().

Sources: [docs/NID_SYSTEM.md:127-178]()

### NID Lookup Table Implementation

The NID lookup tables are implemented using `ps3_nid_entry` and `ps3_nid_table` structures [docs/NID_SYSTEM.md:187-199]().

#### Data Structures

*   `ps3_nid_entry`: Stores the 32-bit NID, its human-readable name, and a pointer to the HLE handler function [docs/NID_SYSTEM.md:188-192]().
*   `ps3_nid_table`: Contains an array of `ps3_nid_entry` objects, along with the current count and maximum capacity [docs/NID_SYSTEM.md:194-198]().

```c
typedef struct ps3_nid_entry {
    uint32_t    nid;        // The 32-bit NID
    const char* name;       // Human-readable name (e.g., "cellFsOpen")
    void*       handler;    // HLE function pointer
} ps3_nid_entry;

typedef struct ps3_nid_table {
    ps3_nid_entry*  entries;    // Array of entries
    uint32_t        count;      // Current number of entries
    uint32_t        capacity;   // Maximum entries
} ps3_nid_table;
```

Sources: [docs/NID_SYSTEM.md:187-199]()

#### Operations

*   `ps3_nid_table_init(&table, storage_array, capacity)`: Initializes a table with pre-allocated storage [docs/NID_SYSTEM.md:204]().
*   `ps3_nid_table_add(&table, nid, "funcName", (void*)handler_fn)`: Adds an entry to the table [docs/NID_SYSTEM.md:207]().
*   `ps3_nid_table_find(&table, nid)`: Performs a linear scan to find an entry by NID [docs/NID_SYSTEM.md:210-215]().

Each module is statically allocated with `PS3_MODULE_MAX_FUNCS` (default 512) function slots and `PS3_MODULE_MAX_VARS` (default 64) variable slots [docs/NID_SYSTEM.md:220-222](). The global registry can hold up to `PS3_MAX_MODULES` (default 128) modules [docs/NID_SYSTEM.md:224]().

Sources: [docs/NID_SYSTEM.md:201-224]()

### CLI Usage for `nid_database.py`

The `nid_database.py` script can be used via the command line for various NID-related tasks:
*   `--lookup 0xAB8B4DA4`: Look up a NID by its hexadecimal value [tools/nid_database.py:16]().
*   `--name cellGcmInit`: Compute the NID for a given function name [tools/nid_database.py:17]().
*   `--batch nids.txt`: Resolve NIDs from a batch file [tools/nid_database.py:18]().
*   `--dump`: Dump the entire built-in NID database [tools/nid_database.py:19]().
*   `--load external_db.json --lookup 0x12345678`: Load an external JSON NID database and perform a lookup [tools/nid_database.py:20]().

Sources: [tools/nid_database.py:15-20]()

---

# Page: PPU Disassembly and Lifting

# 2.2 PPU Disassembly and Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/sync/cellSync2.c](libs/sync/cellSync2.c)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)
- [runtime/syscalls/sys_ppu_thread.c](runtime/syscalls/sys_ppu_thread.c)
- [tools/find_functions.py](tools/find_functions.py)
- [tools/ppu_disasm.py](tools/ppu_disasm.py)
- [tools/ppu_lifter.py](tools/ppu_lifter.py)
- [tools/spu_disasm.py](tools/spu_disasm.py)

</details>



This section provides a comprehensive technical overview of the PS3 PowerPC 64-bit (PPU) disassembly and lifting subsystem within the `ps3recomp` project. It covers the implementation of two core tools: `ppu_disasm.py` for decoding PPU instructions and identifying function boundaries, and `ppu_lifter.py` which translates disassembled PPU code into equivalent C source code suitable for recompilation. The discussion also details the `ppu_context` struct interface used to model the PPU machine state in generated C code, as well as patterns related to jump table discovery and header/source file emission.

---

## Purpose and Scope

`ps3recomp` recompiles PS3 game binaries by translating PPU machine code into readable and maintainable C code for a host compilation environment. The transformation proceeds via a multistage pipeline:

1. **Disassembly** using `ppu_disasm.py` — parsing raw machine instructions into decoded forms annotated with control flow metadata.
2. **Lifting** using `ppu_lifter.py` — converting decoded instructions into C code that emulates their semantics via a `ppu_context` interface.
3. **Integration** with runtime libraries for memory, threading, and syscall simulation.

This page delves into the first two steps as implemented in these Python tools, explaining their design, data flow, and core functions, to provide deep technical insight for contributors and porters working on recompilation of PS3 PPU code.

---

## 1. PPU Disassembly (`ppu_disasm.py`)

The `ppu_disasm.py` script embodies the PowerPC 64-bit disassembler for PS3 binaries, decoding 32-bit fixed-width, big-endian instructions into human-readable assembly with rich metadata. It supports the diverse PPC instruction subsets utilized by the PS3, including integer, floating-point, branch, condition register (CR), system, and VMX/AltiVec SIMD instructions.

### Key Features

- **Instruction Decoding:** Parses raw 32-bit big-endian PPC words into fully decoded instructions with mnemonic and operands (e.g. `add`, `b`, `blr`, `lvx`).
- **Control Flow Analysis:**
  - Identifies branch and call instructions (`bl`, `b`, `bc`, `bctr`, `bctrl`).
  - Computes branch targets and absolute addresses accounting for PC-relative offsets.
  - Detects function boundaries by analyzing common prologues and epilogues.
  - Recognizes jump table idioms involving `mtctr`+`bctr` for indirect branch dispatch.
- **Instruction Representation:**
  - Instructions are represented by the `Instruction` class encapsulating address, raw bytes, mnemonic, operands, and optional comment.
- **Output Formats:**
  - Produces annotated assembly listings, JSON-encoded instruction streams, and supports base address remapping.

### Implementation Highlights

- Uses bit extraction helpers `bits` and `bit` to parse instruction fields encoded in PowerPC bit numbering (0=MSB).
- The `decode()` function performs a top-level opcode switch using the six high bits (`opcd = bits(insn, 0, 5)`) and nested decoding for extended opcodes.
- Special handling for branch instructions (e.g. `b`, `bl`, `bc`, `bclr`, `bcctr`) computes targets with sign-extended offsets relative to the current PC (`addr`).
- Condition register bit naming and branch condition suffixes are generated for mnemonic clarity.
- The class interface and utility functions enable further static analysis, facilitating function detection and control flow graph assembly.

### Typical Disassembly Output Snippet

```
0x00010000: 7C0802A6   mflr      r0             ; save link register
0x00010004: F8010010   std       r0, 0x10(r1)   ; store to stack
0x00010008: FBE1FFF8   std       r31, -8(r1)    ; save r31
0x0001000C: F821FF71   stdu      r1, -0x90(r1)  ; allocate stack frame
0x00010010: 7C3F0B78   mr        r31, r1        ; frame pointer
0x00010014: 4BFFFFE5   bl        0x0000FFF8     ; call sub_FFF8
```

---

## 2. Function Boundary Detection

Within the disassembly step (and related tools like `find_functions.py`), identifying function start and end addresses is critical to modularizing code for lifting and subsequent compilation.

### Detection Heuristics

- Recognizes function prologues typical on PPC64 ELF v1 ABI:
  - `mflr r0` (move from link register)
  - Store of `r0` to stack frame (`stw r0, offset(r1)` or `std r0, offset(r1)`)
  - Stack frame allocation via `stwu r1, -frame_size(r1)` or `stdu r1, -frame_size(r1)`
- Identifies epilogues including:
  - Stack restoration with `lwz r0, offset(r1)` or `ld r0, offset(r1)`
  - Restore link register `mtlr r0`
  - Return `blr`
- Follows `bl` branch-and-link instructions to recursively discover additional functions.
- Builds call graphs by tracking calls and callers per function.

### Data Structures

- The `Function` class captures start and end addresses, stack frame size, call targets, prologue/epilogue presence, and whether it is a leaf function (no calls or LR saves).
- The `FunctionFinder` class processes a list of decoded `Instruction` objects to detect these boundaries using the heuristics above.

---

## 3. PPU Lifting (`ppu_lifter.py`)

The `ppu_lifter.py` tool translates disassembled PPU instructions into C source code that emulates the original binary's behavior on a host platform. This C code manipulates a `ppu_context` struct representing the PPU's state.

### Core Concepts

- **`ppu_context` Struct Interface:**

  The generated C functions accept a pointer to the following struct, modeling all essential CPU registers and state:

  ```c
  typedef union {
      uint8_t  b[16];
      uint16_t h[8];
      uint32_t w[4];
      uint64_t d[2];
      float    f[4];
  } ppu_vr;  // 128-bit SIMD vector register

  typedef struct ppu_context {
      uint64_t gpr[32];        // General-purpose registers
      double   fpr[32];        // Floating-point registers
      ppu_vr   vr[32];         // VMX/AltiVec vector registers
      uint32_t cr;             // Condition register
      uint64_t lr;             // Link register
      uint64_t ctr;            // Count register
      uint64_t xer;            // Fixed-point exception register
      uint32_t vscr;           // Vector status/control register
      uint32_t fpscr;          // Floating-point status/control register
      uint64_t pc;             // Program counter
      uint64_t cia;            // Current instruction address
      uint64_t reserve_addr;   // Reservation address for atomic operations
      uint32_t reserve_value;  // Reservation value for atomic operations
      uint32_t thread_id;      // PPU thread ID
  } ppu_context;
  ```

  This struct models the complete CPU context and is manipulated directly by the lifted C code.

- **Memory Access Helpers:**

  The generated code uses runtime-provided functions for virtual memory access, e.g. `vm_read8(uint64_t addr)`, `vm_write64(uint64_t addr, uint64_t val)`.

- **Function Structure:**

  Each original PPU function is emitted as a C function named by address (e.g., `func_00100000`) receiving a `ppu_context* ctx`. The function body consists of translated C statements that emulate each PPC instruction.

### Instruction Translation

- Individual PPC instructions are translated to equivalent C code using register array accesses and helper functions.
- Registers are accessed as `ctx->gpr[n]`, floating-point as `ctx->fpr[n]`, vectors as `ctx->vr[n]`.
- Condition register bits and flags are manipulated using bit masking and shifting.
- Branch instructions generate C `goto` labels and control flow matching the original binary.
- Calls and indirect branches are handled by runtime trampolines and dispatch functions (`ps3_indirect_call(ctx)`) ensuring proper control flow between recompiled functions.

### Jump Table Discovery

- Recognizes common PPC idioms for jump tables, typically involving loading of an index, multiplying by entry size, adding a base address, and then indirect branching via `mtctr` + `bctr`.
- Jump tables are emitted as C arrays of function pointers or calculated with switch-case constructs.
- The lifter ensures all target addresses in jump tables correspond to known functions or labels in emitted C code.

### Emitted Code Patterns

Typical generated C function structure:

```c
void func_00100000(ppu_context* ctx) {
    // Prologue: stack/frame and LR save happens via context manipulations
    // Emulated instructions as C statements

    ctx->gpr[3] = ctx->gpr[4] + 42;  // Example of arithmetic

    // Conditional branch
    if ((ctx->cr & (1 << 0)) != 0) {
        goto label_10020;
    }

    // Indirect call dispatch
    if (call_target_condition) {
        ps3_indirect_call(ctx);
    }

    label_10020:
    // More instructions...

    // Return at function end
}
```

### Header and Source Emission

- The lifter emits header files with the `ppu_context` struct and prototypes for all lifted functions.
- Source files implement the functions, include runtime headers, and define trampolines for indirect calls.
- A global function pointer dispatch table is generated for efficient function calls from indirect branch sites.
- Entry points and function names are recovered from analysis or external symbol information.

---

## 4. Data Flow and Tool Interaction

```mermaid
flowchart TD
    A[Input PS3 ELF/SELF binary]
    B[ppu_disasm.py: Disassemble instructions]
    C[Analyze branches, detect functions, mark jump tables]
    D[ppu_lifter.py: Lift instructions to C code]
    E[Generate ppu_context.h (header)]
    F[Generate *.c source files with lifted functions]
    G[Compile with ps3recomp_runtime]
    H[Run native executable]

    A --> B
    B --> C
    C --> D
    D --> E & F
    E & F --> G
    G --> H
```

This pipeline models the flow from raw binary input through disassembly, analysis, lifting, and then compilation and runtime execution.

---

## 5. Key Classes and Functions

### In `ppu_disasm.py`

- `Instruction(addr, raw, mnemonic, operands, comment)`: Encapsulates a single PPC instruction.
- `decode(insn, addr)`: Decodes a raw 32-bit instruction word at `addr` into an `Instruction`.
- Helpers:
  - `sign_extend(value, bits)`: Sign-extends immediate fields.
  - `bits(insn, start, end)`: Extracts bits based on PPC numbering.
- Branch decoding functions to produce branch mnemonics and targets.

### In `ppu_lifter.py`

- `LiftedFunction`: Data class representing one lifted function with start/end address, name, and body lines.
- `PPULifter`:
  - `.disassemble_and_lift()`: Performs complete pipeline on input binary.
  - `.lift_instruction(insn)`: Translates one `Instruction` object into C source lines.
  - `.emit_header(output_dir)`: Writes `ppu_recomp.h` header file with `ppu_context` definition.
  - `.emit_source(output_dir)`: Writes lifted C source files.
- Operand parsing utilities for registers, immediates, and memory addressing.
- Jump table detection and handling embedded in lifting logic.

---

## 6. `ppu_context` Interface Details

The `ppu_context` struct abstracts all CPU architectural state needed to emulate PPU instructions:

| Field             | Description                                 |
|-------------------|---------------------------------------------|
| `gpr[32]`         | 64-bit General-purpose integer registers    |
| `fpr[32]`         | 64-bit Floating-point registers (double)    |
| `vr[32]`          | 128-bit VMX/AltiVec vector registers         |
| `cr`              | 32-bit Condition Register (8 fields, 4 bits each) |
| `lr`              | Link Register                               |
| `ctr`             | Count Register                              |
| `xer`             | Fixed-point exception register              |
| `vscr`            | VMX Vector status/control register          |
| `fpscr`           | Floating-point status/control register      |
| `pc`              | Program counter                             |
| `cia`             | Current instruction address                  |
| `reserve_addr`     | Reservation address for atomic instructions |
| `reserve_value`    | Reservation value                            |
| `thread_id`       | Identifier for the executing thread          |

The C code generated by the lifter reads/modifies these fields directly to simulate instruction effects.

---

## 7. Lifting Patterns and Runtime Integration

The code emitted by `ppu_lifter.py` is designed to compile against the `ps3recomp_runtime` library, which provides:

- **Memory Access:** Helper functions `vm_read8/16/32/64` and corresponding write functions to safely access guest memory from PPU code.
- **Indirect Calls:** The runtime implements `ps3_indirect_call(ppu_context* ctx)` to redirect indirect branches through a dispatch system using a hash table and function pointer table.
- **Trampoline Handling:** Cross-fragment branches use trampolines stored in thread-local pointers to convert recursive jumps into iterative loops, improving performance and simplifying control flow generation.
- **Syscall Dispatch:** Calls to system calls (`sc` instructions) invoke `lv2_syscall(ppu_context* ctx)` in the runtime for host-side handling.

---

## 8. Diagram: Natural Language to Code Entities Mapping

```mermaid
graph TD
    NL["Natural Language Concepts"]
    Code["Codebase Components"]

    NL -->|Disassembly| Code_ppu_disasm[ppu_disasm.py]
    NL -->|Lifting PPU Binary to C| Code_ppu_lifter[ppu_lifter.py]
    NL -->|Function Boundary Detection| Code_find_functions[find_functions.py] 

    Code_ppu_disasm --> InstructionClass[Instruction class]
    Code_ppu_disasm --> DecodeFunction[decode()]
    Code_ppu_disasm --> ControlFlowAnalysis[Function prologue/epilogue detection]

    Code_ppu_lifter --> PPULifterClass[PPULifter class]
    Code_ppu_lifter --> LiftedFunctionClass[LiftedFunction]
    Code_ppu_lifter --> EmitHeader[emit_header()]
    Code_ppu_lifter --> EmitSource[emit_source()]

    Code_find_functions --> FunctionFinder[FunctionFinder class]
    Code_find_functions --> FunctionClass[Function dataclass]

    NL -->|PPU Context Model| Code_ppu_context[ppu_context struct in ppu_lifter.py]
```

---

## 9. Diagram: Code Entity Space to Runtime Components Mapping

```mermaid
graph TD
    Disasm[ppu_disasm.py]
    Lifter[ppu_lifter.py]
    Runtime[ps3recomp_runtime]

    Disasm --> Lifter
    Lifter --> Runtime

    Lifter -.->|Generated C uses| PPUContext[ppu_context struct]
    Lifter -.->|Calls helper| VMReadWrite[vm_read8/16/32/64 and vm_write8/16/32/64]
    Lifter -.->|Indirect branching| IndirectCall[ps3_indirect_call]

    Runtime -->|Provides| VMReadWrite
    Runtime -->|Provides| IndirectCall
    Runtime -->|Implements| ThreadMgmt[PPU thread management]
    Runtime -->|Implements| SyscallDispatch[lv2_syscall dispatcher]
```

---

## 10. Summary

- `ppu_disasm.py` decodes raw PowerPC 64-bit instructions into human-readable assembly with branch resolution and function boundary detection.
- Function prologues and epilogues are heuristically identified to segment instruction streams into functions.
- `ppu_lifter.py` converts these decoded instructions into C code manipulating a `ppu_context` struct, modeling registers and CPU state.
- The lifter emits headers and source files compatible with a runtime library implementing memory access, syscalls, indirect dispatch, and threading.
- Jump tables and indirect branches are handled via dedicated detection and trampoline mechanisms.
- The overall pipeline supports incremental recompilation of PS3 PPU code into high-level C, enabling new porting and debugging workflows.

---

## Sources

- `tools/ppu_disasm.py:1-34289`()
- `tools/ppu_lifter.py:1-30190`()
- `tools/find_functions.py:1-12630`()
- `docs/TOOLS.md:6-58`

---

# Page: SPU Disassembly and Lifting

# SPU Disassembly and Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/syscalls/sys_ppu_thread.c](runtime/syscalls/sys_ppu_thread.c)
- [tools/extract_spu_images.py](tools/extract_spu_images.py)
- [tools/find_functions.py](tools/find_functions.py)
- [tools/find_spu_functions.py](tools/find_spu_functions.py)
- [tools/spu_disasm.py](tools/spu_disasm.py)
- [tools/spu_lifter.py](tools/spu_lifter.py)
- [tools/wrap_spu_elf.py](tools/wrap_spu_elf.py)

</details>



This page details the tools and processes involved in disassembling and lifting SPU (Synergistic Processing Unit) code from PS3 binaries into C source code. It covers the SPU instruction set architecture (ISA) decoding, C code generation for SPU functions, the trampoline pattern used for control flow, and the registration of recompiled SPU functions within the runtime. Key scripts discussed include `spu_disasm.py`, `spu_lifter.py`, `find_spu_functions.py`, `extract_spu_images.py`, and `wrap_spu_elf.py`.

## SPU Disassembly (`spu_disasm.py`)

The `spu_disasm.py` script is responsible for decoding raw SPU instruction bytes into a human-readable assembly format. It handles the 32-bit fixed-width SPU instruction set, covering various instruction categories such as memory, integer, logical, shift/rotate, branch, compare, channel, and hint-for-branch operations.

### Implementation Details

The core of the disassembler is the `spu_decode` function [tools/spu_disasm.py:200-1000](), which takes a 32-bit instruction word and its address, then returns an `SPUInstruction` object. This object encapsulates the instruction's address, raw bytes, mnemonic, operands, and an optional comment [tools/spu_disasm.py:44-63]().

SPU instructions are categorized by the width of their opcode field, which determines the decoding logic:
*   **4-bit opcodes**: Handled by `RRR_TABLE` [tools/spu_disasm.py:75-83]().
*   **7-bit opcodes**: Handled by `RI18_TABLE` [tools/spu_disasm.py:86-97]().
*   **8-bit opcodes**: Handled by `RI10_TABLE` [tools/spu_disasm.py:131-159]().
*   **9-bit opcodes**: Handled by `RI16_TABLE` [tools/spu_disasm.py:99-128]().
*   **11-bit opcodes**: Handled by `RR_TABLE` [tools/spu_disasm.py:163-164]() and other specialized tables.

The `spu_decode` function prioritizes decoding based on opcode length, with longer opcodes (e.g., RI16) checked before shorter ones (e.g., RI10) to avoid misinterpretations [tools/spu_disasm.py:100-103]().

Helper functions like `sign_extend` [tools/spu_disasm.py:23-28]() and `bits` [tools/spu_disasm.py:31-39]() are used to extract and interpret specific bitfields from the instruction word.

### Data Flow

```mermaid
graph TD
    A[Raw SPU Binary Data] --> B{disassemble_spu(bytes, base_addr)};
    B --> C{Loop: Read 4 bytes};
    C --> D{spu_decode(instruction_word, current_addr)};
    D --> E{Determine Opcode Type};
    E --> F{Lookup in RRR_TABLE, RI18_TABLE, RI16_TABLE, RI10_TABLE, RR_TABLE, etc.};
    F --> G{Extract Registers and Immediate Values};
    G --> H[Construct SPUInstruction Object];
    H --> I[List of SPUInstruction Objects];
    I --> J[Formatted Assembly Output];
```
**Diagram: SPU Disassembly Data Flow**

Sources:
*   [tools/spu_disasm.py:23-28]()
*   [tools/spu_disasm.py:31-39]()
*   [tools/spu_disasm.py:44-63]()
*   [tools/spu_disasm.py:75-83]()
*   [tools/spu_disasm.py:86-97]()
*   [tools/spu_disasm.py:99-128]()
*   [tools/spu_disasm.py:100-103]()
*   [tools/spu_disasm.py:131-159]()
*   [tools/spu_disasm.py:163-164]()
*   [tools/spu_disasm.py:200-1000]()

## SPU ELF Extraction (`extract_spu_images.py`)

The `extract_spu_images.py` script scans a PPU ELF or EBOOT.elf for embedded SPU ELF images and extracts them. SPU programs are often embedded as blobs within the PPU binary's data sections.

### Identification Criteria

An SPU ELF is identified by specific magic bytes and header fields [tools/extract_spu_images.py:29-45]():
*   Bytes 0..3: `0x7F454C46` (ELF magic)
*   Byte 5: `0x02` (EI_DATA = big-endian)
*   Bytes 18-19: `0x0017` (e_machine = EM_SPU, which is 23)

The size of each SPU ELF image is determined by the maximum file offset referenced by its ELF header tables, including program headers (PT_LOAD segments) and section headers [tools/extract_spu_images.py:62-81]().

### Data Flow

```mermaid
graph TD
    A[PPU ELF / EBOOT.elf] --> B{Read File into Buffer};
    B --> C{find_spu_images(buffer)};
    C --> D{Loop: Search for ELF_MAGIC};
    D --> E{parse_spu_elf_size(buffer, offset)};
    E{Is valid SPU ELF?} -- Yes --> F[Yield (offset, size)];
    E{Is valid SPU ELF?} -- No --> G[Continue Search];
    F --> H{Write SPU ELF to output file};
    H --> I[Extracted SPU ELF Files];
```
**Diagram: SPU ELF Extraction Process**

Sources:
*   [tools/extract_spu_images.py:29-45]()
*   [tools/extract_spu_images.py:62-81]()

## SPU Function Boundary Detection (`find_spu_functions.py`)

The `find_spu_functions.py` script analyzes an SPU ELF to identify function boundaries. It outputs a JSON list of `{"start": addr, "end": addr}` pairs, which are then used by `spu_lifter.py`.

### Function Discovery Sources

The script seeds its set of potential function entry points from several sources:
1.  **ELF Entry Point**: The `e_entry` field from the ELF header [tools/find_spu_functions.py:107]().
2.  **Symbol Table**: `STT_FUNC` entries in the ELF symbol table, using their `st_value` and `st_size` for precise boundaries when available [tools/find_spu_functions.py:110-129]().
3.  **Branch Targets**: All `brsl`/`brasl` (branch-and-link) targets resolved by the disassembler [tools/find_spu_functions.py:168-173](). It also collects targets of unconditional and conditional branches (`br`, `bra`, `brz`, `brnz`, etc.) to ensure all reachable code is considered [tools/find_spu_functions.py:140-165]().

### Function End Detection

For each detected function start without a symbol-provided size, the script scans forward to determine its end [tools/find_spu_functions.py:191-210](). A function's fall-through region is considered to end when one of the following is encountered:
*   `stop` / `stopd` instructions [tools/find_spu_functions.py:176-177]().
*   `bi $r0`, which is the standard SPU ABI return instruction [tools/find_spu_functions.py:184-188]().
*   The start address of the next function in the ordered set of detected functions.
*   The end of the executable section.

The script also reports a "data tail" if the executable `PT_LOAD` segment extends past the last detected function, indicating potential `.rodata` linked into `.text` [tools/find_spu_functions.py:25-29]().

### Data Flow

```mermaid
graph TD
    A[SPU ELF File] --> B{parse_elf(buffer)};
    B --> C{Extract e_entry, Program Headers, Section Headers};
    C --> D{read_symbols(buffer, shs)};
    D --> E[Initial Function Starts (from symbols)];
    C --> F{pick_text(phs)};
    F --> G[Executable Code Segment (file_off, vaddr, size)];
    G --> H{disassemble_spu(code_bytes, vaddr)};
    H --> I[SPUInstruction List];
    I --> J{collect_branch_targets(insns)};
    J --> K[Branch Targets];
    E & K & C.entry --> L{Combine and Sort Unique Function Starts};
    L --> M{For each function start: find_end(start, ...)};
    M --> N[Detected Function Boundaries (start, end)];
    N --> O[JSON Output];
```
**Diagram: SPU Function Discovery Data Flow**

Sources:
*   [tools/find_spu_functions.py:25-29]()
*   [tools/find_spu_functions.py:107]()
*   [tools/find_spu_functions.py:110-129]()
*   [tools/find_spu_functions.py:140-165]()
*   [tools/find_spu_functions.py:168-173]()
*   [tools/find_spu_functions.py:176-177]()
*   [tools/find_spu_functions.py:184-188]()
*   [tools/find_spu_functions.py:191-210]()

## SPU Lifting (`spu_lifter.py`)

The `spu_lifter.py` script translates SPU disassembly into C code, designed to integrate with the `ps3recomp` static-recompilation runtime. It follows a similar design to `ppu_lifter.py`.

### Generated Code Structure

Each original SPU function is emitted as a C function that takes a `spu_context*` parameter [tools/spu_lifter.py:30-31](). The `spu_context` struct (defined in `runtime/spu/spu_context.h`) manages the SPU's 128 registers, local store, and other state.

Instruction semantics are implemented as small `static inline u128 spu_*` helper functions, which are emitted into the source preamble [tools/spu_lifter.py:32-35](). The generated C code for each instruction then calls these helpers, wiring guest registers to them. This approach keeps the generated function bodies clean and makes the instruction semantics unit-testable.

### SPU Register Model

The SPU has 128 registers, each 128-bit, represented by a `u128` union in the runtime. This union allows access to the register's contents as different lane widths (e.g., `_u32[4]`, `_u16[8]`, `_u8[16]`) [tools/spu_lifter.py:20-23](). Most SPU arithmetic operations are SIMD across these natural lane widths. Scalar and addressing instructions typically use the *preferred slot*, which is word lane 0 (`reg._u32[0]`), matching `spu_preferred_u32()` in `spu_context.h` [tools/spu_lifter.py:24-26]().

### Control Flow and Trampoline Pattern

Control flow in the lifted code uses a trampoline pattern to prevent unbounded host-stack growth, especially for backward branches. This involves setting the `ctx->cia` (Current Instruction Address) and returning from the current C function, allowing the runtime's main loop to dispatch to the next target.

For indirect branches (`bi`, `bisl`, `bid`), the `spu_indirect_branch` function is called. This function is declared in the generated header [tools/spu_lifter.py:78-80]() and implemented by the SPU program glue in the runtime. It resolves the `ctx->cia` to the matching lifted function and continues execution.

### Channel Operations

SPU channel operations (e.g., `rdch`, `wrch`, `rchcnt`) are emitted as calls to runtime functions. These functions are declared as `extern` in the generated header [tools/spu_lifter.py:82-87]() and implemented by the runtime to interact with the MFC DMA engine, mailboxes, and signals. The `_CHANNEL_MACROS` set [tools/spu_lifter.py:61-62]() ensures that known channel names are emitted as macros.

### Unsupported Instructions

Instructions not yet fully implemented are emitted as `/* TODO spu: ... */` comments, making it easy to identify and track remaining work [tools/spu_lifter.py:40-41](). The lifter also tracks and reports these unsupported instructions.

### `spu_recomp_register`

The generated C source file includes a function, typically named `spu_recomp_register`, which registers all lifted SPU functions with the runtime. This function is called during the initialization of the SPU runtime to make the recompiled functions discoverable by the SPU dispatcher.

### Data Flow

```mermaid
graph TD
    A[SPU Binary Data] --> B{disassemble_spu};
    B --> C[List of SPUInstruction Objects];
    D[Function Boundaries (from find_spu_functions.py)] --> E{SPULifter.lift_function(insns, start, end)};
    E --> F{For each instruction: Translate to C};
    F --> G{Use spu_* helper functions for semantics};
    G --> H{Handle control flow (trampoline pattern)};
    H --> I{Handle channel ops (runtime calls)};
    I --> J[LiftedFunction Object (name, start, end, body_lines)];
    J --> K[Generated C Header (spu_recomp.h)];
    J --> L[Generated C Source (spu_recomp.c)];
    L --> M{spu_recomp_register() function};
    M --> N[Runtime SPU Dispatcher];
```
**Diagram: SPU Lifting Data Flow**

Sources:
*   [tools/spu_lifter.py:20-26]()
*   [tools/spu_lifter.py:30-35]()
*   [tools/spu_lifter.py:40-41]()
*   [tools/spu_lifter.py:61-62]()
*   [tools/spu_lifter.py:78-80]()
*   [tools/spu_lifter.py:82-87]()
*   [runtime/spu/spu_context.h]()

## SPU ELF Wrapping (`wrap_spu_elf.py`)

The `wrap_spu_elf.py` script takes raw SPU instruction bytes and wraps them into a minimal, valid SPU ELF file. This is useful for testing the `find_spu_functions.py` script or for creating SPU ELFs that can be loaded by tools like RPCS3.

### ELF Structure Generated

The script produces a 32-bit, big-endian ELF (EM_SPU=23) with the following components [tools/wrap_spu_elf.py:29-30]():
*   **ELF Header (`EHDR`)**: Contains metadata about the ELF file [tools/wrap_spu_elf.py:48-58]().
*   **Program Header (`PHDR`)**: A single `PT_LOAD` executable segment that points to the raw SPU code [tools/wrap_spu_elf.py:61-64]().
*   **`.text` section**: Contains the raw SPU instruction bytes.
*   **Section Table (`SHDRs`)**: Includes entries for `.text`, `.shstrtab`, and optionally `.symtab` and `.strtab` [tools/wrap_spu_elf.py:144-171]().
*   **`.shstrtab`**: String table for section names [tools/wrap_spu_elf.py:132-136]().
*   **`.symtab` and `.strtab` (optional)**: If a list of symbols is provided, a symbol table with `STT_FUNC` entries and its corresponding string table are emitted [tools/wrap_spu_elf.py:115-129](). These symbols include their name, address, and size.

### Usage

The script can be used as a library via the `wrap` function [tools/wrap_spu_elf.py:91-187]() or as a command-line tool. The `_parse_symbols_arg` helper [tools/wrap_spu_elf.py:190-204]() facilitates parsing symbol information from the command line.

Sources:
*   [tools/wrap_spu_elf.py:29-30]()
*   [tools/wrap_spu_elf.py:48-58]()
*   [tools/wrap_spu_elf.py:61-64]()
*   [tools/wrap_spu_elf.py:91-187]()
*   [tools/wrap_spu_elf.py:115-129]()
*   [tools/wrap_spu_elf.py:132-136]()
*   [tools/wrap_spu_elf.py:144-171]()
*   [tools/wrap_spu_elf.py:190-204]()

---

# Page: Ghidra Integration and Stub Generation

# Ghidra Integration and Stub Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)
- [tools/ghidra/ExportAnalysisJson.java](tools/ghidra/ExportAnalysisJson.java)
- [tools/ghidra_analyze.py](tools/ghidra_analyze.py)
- [tools/ghidra_names.py](tools/ghidra_names.py)

</details>



This page details the optional Ghidra-assisted analysis pipeline within `ps3recomp`. This pipeline leverages Ghidra's powerful static analysis capabilities to extract richer information from PS3 PPU ELF binaries, which can then be used to improve the quality of recompiled code and automate the generation of High-Level Emulation (HLE) stubs. The core components include `ghidra_analyze.py` for orchestrating headless Ghidra analysis, `ExportAnalysisJson.java` for exporting analysis results, `ghidra_names.py` for generating meaningful function names, and `generate_stubs.py` for auto-generating HLE stubs.

## Ghidra Headless Analysis Orchestration (`ghidra_analyze.py`)

The `ghidra_analyze.py` script automates the process of importing a PS3 PPU ELF into a Ghidra project, running auto-analysis, and then executing a custom Ghidra script to export the analysis results into JSON files. This allows `ps3recomp` to consume Ghidra's understanding of the binary without manual interaction.

### Purpose and Usage

The primary purpose of `ghidra_analyze.py` is to streamline the extraction of function boundaries, symbols, and string references from a PPU ELF. This information is crucial for generating more readable and accurate recompiled C code, as well as for identifying potential HLE candidates.

To use it, you provide the path to a decrypted PPU ELF (e.g., `EBOOT.elf`) and an output directory for the JSON files. An optional `--decompile` flag can be used to also export decompiled C code, though this is significantly slower.

```bash
python tools/ghidra_analyze.py game/EBOOT.elf -o ghidra_out
python tools/ghidra_analyze.py game/EBOOT.elf -o ghidra_out --decompile
```
[tools/ghidra_analyze.py:19-22]()

### Implementation Details

The script first locates the Ghidra installation directory by checking environment variables (`GHIDRA_INSTALL_DIR`, `GHIDRA_HOME`) and common installation paths [tools/ghidra_analyze.py:40-55](). It then constructs and executes a command-line call to Ghidra's `analyzeHeadless` utility [tools/ghidra_analyze.py:102-111]().

Key arguments passed to `analyzeHeadless` include:
*   The temporary Ghidra project directory and name [tools/ghidra_analyze.py:103]().
*   `-import <ELF_PATH>`: Specifies the ELF binary to import [tools/ghidra_analyze.py:104]().
*   `-processor PowerPC:BE:64:64-32addr`: Sets the correct processor architecture for PS3 PPU binaries [tools/ghidra_analyze.py:29]().
*   `-scriptPath <GHIDRA_SCRIPT_DIR>`: Points to the directory containing `ExportAnalysisJson.java` [tools/ghidra_analyze.py:106]().
*   `-postScript ExportAnalysisJson.java <OUTPUT_DIR> [decompile]`: Executes the custom Java script after auto-analysis, passing the output directory and an optional "decompile" argument [tools/ghidra_analyze.py:107-108]().
*   `-deleteProject`: Ensures the temporary Ghidra project is cleaned up unless `--keep-project` is specified [tools/ghidra_analyze.py:114]().

#### Ghidra Headless Analysis Workflow
```mermaid
graph TD
    A[Start] --> B{Find Ghidra Installation};
    B -- Success --> C[Create Output Directory];
    C --> D[Prepare analyzeHeadless Command];
    D -- Arguments --> E[Execute analyzeHeadless];
    E -- Imports ELF --> F[Ghidra Auto-Analysis];
    F -- Runs after analysis --> G[ExportAnalysisJson.java Script];
    G -- Exports JSONs --> H{Output Files: functions.json, symbols.json, strings.json, [decompiled.json]};
    H --> I[Clean Up Temporary Ghidra Project];
    I --> J[End];

    subgraph ghidra_analyze.py
        B; C; D; E; I;
    end

    subgraph Ghidra
        F; G;
    end

    subgraph Output
        H;
    end
```
Sources:
* [tools/ghidra_analyze.py:1-139]()

## Ghidra Analysis JSON Export (`ExportAnalysisJson.java`)

This custom Ghidra script is executed by `analyzeHeadless` after the auto-analysis completes. Its role is to iterate through Ghidra's analysis results and export them into a set of JSON files that `ps3recomp` can easily parse.

### Exported Data

The script exports the following JSON files into the specified output directory:
*   `functions.json`: Contains a list of detected functions, including their entry point address, size, name, whether they are thunks, and their calling convention [tools/ghidra/ExportAnalysisJson.java:77-95]().
*   `symbols.json`: Lists all symbols found by Ghidra, with their address, name, type, source (e.g., `IMPORTED`, `USER_DEFINED`), and namespace [tools/ghidra/ExportAnalysisJson.java:101-120]().
*   `strings.json`: Identifies defined strings in the binary and lists the functions that reference them. This is particularly useful for inferring function names [tools/ghidra/ExportAnalysisJson.java:127-161]().
*   `decompiled.json` (optional): If the "decompile" argument is passed, this file contains the decompiled C code for each function [tools/ghidra/ExportAnalysisJson.java:168-177]().

### Key Functions and Classes

*   `run()`: The entry point for the Ghidra script [tools/ghidra/ExportAnalysisJson.java:66](). It orchestrates the export of functions, symbols, and strings.
*   `esc(String s)`: A utility function to escape JSON special characters in strings [tools/ghidra/ExportAnalysisJson.java:42-59]().
*   `open(String dir, String name)`: Helper to open a `BufferedWriter` for a file in the output directory [tools/ghidra/ExportAnalysisJson.java:61-64]().
*   `Listing`: Ghidra's API for accessing program listings, including functions and defined data [tools/ghidra/ExportAnalysisJson.java:73]().
*   `SymbolTable`: Ghidra's API for accessing program symbols [tools/ghidra/ExportAnalysisJson.java:74]().
*   `DecompInterface`: Used to access Ghidra's decompiler for generating C code [tools/ghidra/ExportAnalysisJson.java:169]().

#### ExportAnalysisJson Data Flow
```mermaid
graph TD
    A[Ghidra Program] --> B(Listing);
    A --> C(SymbolTable);
    A --> D(ReferenceManager);
    A --> E(DecompInterface);

    B -- getFunctions(true) --> F[FunctionIterator];
    F -- next() --> G[Function Object];
    G -- getEntryPoint(), getName(), isThunk(), getCallingConventionName() --> H{functions.json};

    C -- getAllSymbols(true) --> I[SymbolIterator];
    I -- next() --> J[Symbol Object];
    J -- getAddress(), getName(), getSymbolType(), getSource(), getParentNamespace() --> K{symbols.json};

    B -- getDefinedData(true) --> L[DataIterator];
    L -- next() --> M[Data Object];
    M -- getStringDataInstance(), getAddress() --> N[StringDataInstance];
    N -- getStringValue() --> O[String Value];
    M -- getReferencesTo() --> P[ReferenceIterator];
    P -- getFromAddress() --> Q[Function Containing Reference];
    O & Q --> R{strings.json};

    E -- decompileFunction() --> S[DecompileResults];
    S -- getDecompiledFunction() --> T{decompiled.json};

    subgraph ExportAnalysisJson.java
        B; C; D; E; F; G; H; I; J; K; L; M; N; O; P; Q; R; S; T;
    end
```
Sources:
* [tools/ghidra/ExportAnalysisJson.java:1-177]()

## Ghidra Name Generation (`ghidra_names.py`)

The `ghidra_names.py` script processes the JSON output from `ExportAnalysisJson.java` to generate a mapping of addresses to meaningful C identifiers and human-readable labels. This significantly improves the readability of the recompiled C code by replacing generic `func_0xADDR` names with more descriptive ones.

### Naming Priority

The script employs a heuristic-based approach to assign names, prioritizing them as follows [tools/ghidra_names.py:15-21]():
1.  **Real Symbols/Ghidra Names**: Names derived from Ghidra's analysis that are not generic (e.g., not `FUN_`, `LAB_`, `SUB_`, or auto-generated hex names). This includes demangled C++ names, FID library matches, or imported/exported symbols.
2.  **Distinctive Referenced Strings**: Many game engines embed `__FILE__`, assert messages, or function names as strings. If a function references a unique, identifier-like string (e.g., containing `::`, `.cpp`, or mixed-case words), that string is a strong candidate for naming the function.

### Implementation Details

The script loads `functions.json`, `symbols.json`, and `strings.json` [tools/ghidra_names.py:129-143]().

1.  **Symbol Name Processing**: It iterates through `symbols.json` to identify meaningful symbol names for function addresses. It ranks symbols based on their source (e.g., `IMPORTED`, `USER_DEFINED` are preferred) and whether they are primary symbols [tools/ghidra_names.py:145-159]().
2.  **String Hint Processing**: It processes `strings.json` to find "hinty" strings (e.g., C++ qualified names, source file paths, multi-part identifiers) [tools/ghidra_names.py:161-177](). The `string_hint()` function [tools/ghidra_names.py:87-117]() assigns a confidence score and extracts a name fragment. Strings referenced by too many functions are discarded as they are likely generic messages.
3.  **Name Selection and Sanitization**: For each function address, the script attempts to pick the best name based on the established priority.
    *   `is_meaningful_name(name)`: Filters out generic Ghidra-generated names [tools/ghidra_names.py:62-74]().
    *   `sanitize_ident(s)`: Converts arbitrary strings into valid C identifiers by replacing invalid characters with underscores and handling C++ scope operators [tools/ghidra_names.py:46-60]().
    *   `uniq(cident, addr)`: Ensures generated C identifiers are unique by appending the address if necessary [tools/ghidra_names.py:186-191]().

The final output is a `names.json` file, mapping addresses to a dictionary containing a `label` (human-readable comment), `cident` (unique C identifier), and `src` (source of the name) [tools/ghidra_names.py:6-11]().

#### Ghidra Name Generation Workflow
```mermaid
graph TD
    A[functions.json] --> B{Load Function Addresses};
    B --> F[ghidra_name (from functions.json)];

    C[symbols.json] --> D{Load Symbols};
    D -- Filter & Rank --> E[sym_name (best symbol per addr)];

    G[strings.json] --> H{Load Strings};
    H -- string_hint() --> I[str_hint (candidate string hints per addr)];

    B & E & F & I --> J[Iterate Function Addresses];
    J -- For each address --> K{Select Best Name};
    K -- Priority: sym_name > ghidra_name > str_hint --> L[Sanitize & Uniquify Name];
    L --> M[Add to names.json];

    M --> N[Output names.json];

    subgraph ghidra_names.py
        B; D; E; F; H; I; J; K; L; M; N;
    end
```
Sources:
* [tools/ghidra_names.py:1-209]()

## HLE Stub Generation (`generate_stubs.py`)

The `generate_stubs.py` script automates the creation of High-Level Emulation (HLE) stubs for PS3 modules. It analyzes the imports of a given ELF binary and compares them against a database of known NIDs (Name IDentifiers) from RPCS3's HLE modules. For any imported function that has a corresponding HLE implementation in RPCS3, it generates a C++ stub function.

### Purpose

The goal of `generate_stubs.py` is to accelerate the porting process by automatically generating boilerplate code for HLE functions. Instead of manually writing stubs for every imported function, this tool provides a starting point, reducing the initial effort and potential for typos.

### How it Works

1.  **ELF Import Analysis**: The script takes an ELF file (e.g., `EBOOT.ELF`) and uses `elf_parser.py` to extract its import table [docs/TOOLS.md:68](). This table lists the modules and NIDs of functions the ELF expects to import.
2.  **RPCS3 NID Database**: It loads a database of NIDs and their corresponding function names from RPCS3's HLE modules. This database is typically generated from RPCS3's source code.
3.  **Matching and Stub Generation**: For each import in the ELF, the script attempts to find a match in the RPCS3 NID database. If a match is found, it generates a C++ stub function with the correct signature (based on common PS3 ABI conventions) and a placeholder implementation.

### Generated Stub Structure

A generated stub typically looks like this:

```cpp
// Example generated stub
int32_t sys_ppu_thread_create(uint64_t thread_id_ptr, uint64_t entry, uint64_t arg, int32_t prio, uint64_t stack_size, uint64_t flags, const char* thread_name) {
    // TODO: Implement HLE for sys_ppu_thread_create
    // Log parameters, return a dummy value, or call a host OS equivalent.
    printf("HLE: sys_ppu_thread_create(entry=0x%llX, name=%s)\n", entry, thread_name);
    return 0; // SYS_OK
}
```

These stubs are then placed in a `stubs.cpp` file within the game project, where they can be filled out with actual HLE logic.

#### HLE Stub Generation Workflow
```mermaid
graph TD
    A[EBOOT.ELF] --> B(elf_parser.py);
    B -- imports.json --> C[ELF Import Table];

    D[RPCS3 HLE Source Code] --> E(NID Database Generator);
    E -- nid_db.json --> F[Known NID Database];

    C & F --> G[generate_stubs.py];
    G -- For each ELF Import --> H{Lookup NID in DB};
    H -- Match Found --> I[Generate C++ Stub Function];
    I -- No Match --> J[Log Unhandled Import];

    I --> K[stubs.cpp (Output File)];
    J --> L[Console Output];

    subgraph generate_stubs.py
        G; H; I; J;
    end
```
Sources:
* [docs/TOOLS.md:17]()

---

# Page: Runtime Core

# Runtime Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/error_codes.h](include/ps3emu/error_codes.h)
- [include/ps3emu/ps3types.h](include/ps3emu/ps3types.h)
- [runtime/ppu/ppu_context.h](runtime/ppu/ppu_context.h)

</details>



The `ps3recomp_runtime` static library forms the core execution environment for recompiled PS3 code. It provides the fundamental services necessary to run PowerPC (PPU) and Synergistic Processor Unit (SPU) code on a host system, including memory management, CPU context emulation, and a dispatch mechanism for PS3 kernel system calls. This page offers a high-level overview of these components and their interrelationships, with links to dedicated child pages for in-depth documentation.

The runtime library acts as the bridge between the recompiled guest code and the host operating system, translating PS3-specific behaviors and APIs into native host equivalents. This includes managing the guest's 4 GB virtual address space, maintaining the state of PPU and SPU registers, and handling system calls for threading, synchronization, memory, and I/O.

## Virtual Memory Manager

The Virtual Memory Manager (VMM) is responsible for providing the recompiled guest code with a contiguous 4 GB virtual address space, mirroring the PS3's 32-bit effective addressing. This space is reserved on the host system and mapped to host memory, allowing guest addresses to be translated to host pointers via a simple offset: `host_ptr = vm_base + guest_addr` [docs/RUNTIME.md:55-56](). The VMM handles the initial reservation of this large address range and commits physical memory pages on demand, as needed by the guest application. It also manages stack allocation for PPU threads and provides mechanisms for setting memory protection.

For details, see [Virtual Memory Manager](#3.1).

Sources:
- docs/RUNTIME.md

## PPU Execution Context

The PPU Execution Context defines the architectural state of a PowerPC Processing Unit thread. This includes all general-purpose registers (GPRs), floating-point registers (FPRs), and VMX/AltiVec vector registers (VRs), along with special-purpose registers like the Condition Register (CR), Link Register (LR), Count Register (CTR), Fixed-Point Exception Register (XER), Floating-Point Status and Control Register (FPSCR), Vector Status and Control Register (VSCR), and the Current Instruction Address (CIA) [runtime/ppu/ppu_context.h:40-76](). The `ppu_context` structure encapsulates this state, enabling the recompiled code to operate on a consistent and complete representation of the PPU's registers. Helper functions are provided for manipulating these registers, such as `ppu_cr_set_s64` for setting condition register fields based on comparison results [runtime/ppu/ppu_context.h:116-124]().

For details, see [PPU Execution Context](#3.2).

Sources:
- runtime/ppu/ppu_context.h

## SPU Execution Context and Runtime Glue

The SPU Execution Context models the state of a Synergistic Processor Unit. Each SPU has its own set of 128 x 128-bit general-purpose registers and a 256 KB local store [docs/RUNTIME.md:26-27](). The runtime provides mechanisms for managing these contexts, handling SPU-specific operations like MFC DMA transfers, and facilitating communication between the PPU and SPUs via channels and mailboxes. A key aspect is the SPU function registry, which allows recompiled SPU functions to be called from the PPU.

For details, see [SPU Execution Context and Runtime Glue](#3.3).

Sources:
- docs/RUNTIME.md

## LV2 Syscall Dispatch and Thread Management

The LV2 Syscall Dispatch system is responsible for intercepting PS3 kernel system calls (`sc` instruction) made by the recompiled PPU code and translating them into equivalent host operating system calls. When the recompiler encounters an `sc` instruction, it emits a call to `lv2_syscall(ctx)` [docs/SYSCALLS.md:65-72](). This function uses a dispatch table (`g_lv2_syscalls.handlers`) to invoke the appropriate host-side handler based on the syscall number [docs/SYSCALLS.md:69-70]().

The syscall handlers, implemented in `runtime/syscalls/sys_*.c` files, manage various PS3 kernel services, including:
- **PPU Thread Management**: `sys_ppu_thread_create`, `sys_ppu_thread_exit`, `sys_ppu_thread_join`, etc., which map directly to host OS threading primitives like `CreateThread` (Windows) or `pthread_create` (POSIX) [docs/SYSCALLS.md:93-162]().
- **Synchronization Primitives**: Mutexes (`sys_mutex`), condition variables (`sys_cond`), semaphores (`sys_semaphore`), and read-write locks (`sys_rwlock`) are implemented using host OS equivalents such as `CRITICAL_SECTION`/`pthread_mutex_t` [docs/SYSCALLS.md:166-208]().
- **Memory Management**: `sys_memory` calls interact with the Virtual Memory Manager to allocate and manage guest memory.
- **Filesystem Operations**: `sys_fs` calls translate PS3 filesystem requests into host file I/O operations.
- **Event Management**: `sys_event` handles event queues, ports, and flags for inter-thread communication.

The platform abstraction layer uses `#ifdef _WIN32` directives to select between Windows-specific (e.g., Win32 API) and POSIX-specific (e.g., pthreads, mmap) implementations for these syscalls [docs/PLATFORM_ABSTRACTION.md:29-42]().

### Syscall Dispatch Flow
```mermaid
graph TD
    A[Recompiled PPU Code] --> B{sc instruction};
    B --> C[lv2_syscall(ppu_context* ctx)];
    C --> D{Lookup handler in g_lv2_syscalls.handlers};
    D --> E[Call specific syscall_handler(ppu_context* ctx)];
    E --> F{Extract args from ctx->gpr[3-10]};
    F --> G{Host OS API Call};
    G --> H[Return value to ctx->gpr[3]];
    H --> C;
```
Sources:
- docs/SYSCALLS.md
- docs/PLATFORM_ABSTRACTION.md

### Syscall Implementation Mapping
```mermaid
graph TD
    subgraph "PS3 LV2 Syscalls"
        sys_ppu_thread_create["sys_ppu_thread_create (41)"]
        sys_mutex_create["sys_mutex_create (100)"]
        sys_cond_wait["sys_cond_wait (107)"]
        sys_memory_allocate["sys_memory_allocate (200)"]
        sys_fs_open["sys_fs_open (300)"]
    end

    subgraph "ps3recomp Runtime"
        lv2_syscall_table_h["lv2_syscall_table.h"]
        sys_ppu_thread_c["sys_ppu_thread.c"]
        sys_mutex_c["sys_mutex.c"]
        sys_cond_c["sys_cond.c"]
        sys_memory_c["sys_memory.c"]
        sys_fs_c["sys_fs.c"]
    end

    subgraph "Host OS APIs"
        WindowsAPI["Windows (Win32 API)"]
        PosixAPI["POSIX (pthread, mmap)"]
    end

    sys_ppu_thread_create --> sys_ppu_thread_c;
    sys_mutex_create --> sys_mutex_c;
    sys_cond_wait --> sys_cond_c;
    sys_memory_allocate --> sys_memory_c;
    sys_fs_open --> sys_fs_c;

    sys_ppu_thread_c --> WindowsAPI;
    sys_ppu_thread_c --> PosixAPI;
    sys_mutex_c --> WindowsAPI;
    sys_mutex_c --> PosixAPI;
    sys_cond_c --> WindowsAPI;
    sys_cond_c --> PosixAPI;
    sys_memory_c --> WindowsAPI;
    sys_memory_c --> PosixAPI;
    sys_fs_c --> WindowsAPI;
    sys_fs_c --> PosixAPI;

    lv2_syscall_table_h -- "Dispatches to" --> sys_ppu_thread_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_mutex_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_cond_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_memory_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_fs_c;
```
Sources:
- docs/SYSCALLS.md
- docs/PLATFORM_ABSTRACTION.md

For details, see [LV2 Syscall Dispatch and Thread Management](#3.4).

Sources:
- docs/SYSCALLS.md
- docs/PLATFORM_ABSTRACTION.md

## SPU Fallback Mechanism

The SPU fallback mechanism provides a way to execute SPU workloads on the PPU (host CPU) when native SPU execution is not feasible or desired. This involves defining a `spu_ppu_fallback_fn` type and registering fallback functions using `spu_register_ppu_fallback`. When an SPU workload is initiated, the system can look up and execute a corresponding PPU-side implementation. This system integrates with the SPU group state machine, managing the lifecycle of SPU groups from initialization to running and stopping, and often involves spawning host threads to handle the fallback execution.

For details, see [SPU Fallback Mechanism](#3.5).

## SPU Runtime Tests

The SPU runtime includes a comprehensive suite of unit tests designed to validate the correctness of recompiled SPU instruction semantics. These tests are generated by Python scripts (`gen_test_*.py`), compiled with specific test harnesses (`test_*_main.c`), and then executed. The output of the recompiler for these tests is often pre-generated (`out_*/spu_recomp.c`) to ensure consistency. The `run_tests.sh` script orchestrates the execution of these tests, providing a critical validation step for the SPU runtime.

For details, see [SPU Runtime Tests](#3.6).

---

# Page: Virtual Memory Manager

# 3.1. Virtual Memory Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/error_codes.h](include/ps3emu/error_codes.h)
- [include/ps3emu/ps3types.h](include/ps3emu/ps3types.h)
- [runtime/ppu/ppu_context.h](runtime/ppu/ppu_context.h)
- [runtime/syscalls/sys_memory.c](runtime/syscalls/sys_memory.c)

</details>



The Virtual Memory Manager (VMM) is a core component of the `ps3recomp` runtime, responsible for emulating the PS3's 4 GB guest address space on the host system. It provides mechanisms for reserving, committing, and protecting memory regions, translating guest addresses to host pointers, and managing stack allocations for PPU threads. The VMM is implemented in `runtime/memory/vm.h` and `runtime/memory/vm.c`.

## Guest Address Space Layout

The PS3's 32-bit effective addressing means games operate within a 4 GB virtual address space. `ps3recomp` mirrors this by reserving a contiguous 4 GB region in the host's virtual memory. This allows for direct translation between guest and host addresses using a simple base pointer offset.

The 4 GB guest address space is structured into several key regions:

| Guest Address Range | Size | Region | Committed At |
|---|---|---|---|
| `0x00010000 – 0x0FFFFFFF` | 256 MB | User ELF text + data (main memory) | `vm_init()` [runtime/memory/vm.h:160-160]() |
| `0x10000000 – 0x1FFFFFFF` | 256 MB | RSX mapped memory / PRX module space | On demand via `vm_commit()` [runtime/memory/vm.h:161-161]() |
| `0x30000000 – 0x3001FFFF` | 8 × 256 KB | SPU local store windows (raw SPU) | `vm_spu_ls_map()` [runtime/memory/vm.h:162-162]() |
| `0xD0000000 – 0xDFFFFFFF` | 256 MB | Stack region | `vm_init()` [runtime/memory/vm.h:163-163]() |

Sources: [docs/RUNTIME.md:62-69]()

### Key Constants

The VMM defines several constants to delineate these regions and other memory parameters:
- `VM_TOTAL_SIZE`: The total 4 GB size of the virtual address space [runtime/memory/vm.h:167-167]().
- `VM_MAIN_MEM_BASE`: The starting address of the main memory region [runtime/memory/vm.h:168-168]().
- `VM_MAIN_MEM_SIZE`: The size of the main memory region (256 MB) [runtime/memory/vm.h:169-169]().
- `VM_RSX_BASE`: The starting address of the RSX mapped memory region [runtime/memory/vm.h:170-170]().
- `VM_RSX_SIZE`: The size of the RSX region (256 MB) [runtime/memory/vm.h:171-171]().
- `VM_SPU_BASE`: The starting address for SPU local store windows [runtime/memory/vm.h:172-172]().
- `VM_SPU_WINDOW_SIZE`: The size of each SPU's local store window (256 KB) [runtime/memory/vm.h:173-173]().
- `VM_STACK_BASE`: The starting address of the stack region [runtime/memory/vm.h:174-174]().
- `VM_STACK_REGION`: The total size reserved for stacks (256 MB) [runtime/memory/vm.h:175-175]().
- `VM_PPU_STACK_SIZE`: The default size for a PPU thread's stack (1 MB) [runtime/memory/vm.h:176-176]().
- `VM_PAGE_SIZE`: The system page size (4 KB) [runtime/memory/vm.h:177-177]().

Sources: [runtime/memory/vm.h:167-177]()

## Initialization and Shutdown

### `vm_init()`

The `vm_init()` function is responsible for setting up the 4 GB virtual address space. It first reserves the entire range and then commits the initial main memory and stack regions. Main memory is zeroed out after commitment.

**Platform-specific implementation:**
- **Windows**: Uses `VirtualAlloc(NULL, 4GB, MEM_RESERVE, PAGE_NOACCESS)` to reserve the address space, followed by `VirtualAlloc(region, size, MEM_COMMIT, PAGE_READWRITE)` for each active region (main memory, stack). [docs/RUNTIME.md:92-94]()
- **POSIX**: Uses `mmap(NULL, 4GB, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE, -1, 0)` to reserve, then `mprotect(region, size, PROT_READ|PROT_WRITE)` to commit and set permissions. [docs/RUNTIME.md:94-96]()

`vm_init()` returns `CELL_OK` on success or `CELL_ENOMEM` if memory allocation fails. [runtime/memory/vm.h:180-180]()

Sources: [docs/RUNTIME.md:89-96](), [runtime/memory/vm.h:180-180]()

### `vm_shutdown()`

The `vm_shutdown()` function releases the entire 4 GB virtual memory mapping, invalidating all guest pointers.

Sources: [docs/RUNTIME.md:98-99]()

## Memory Management Operations

### `vm_commit(addr, size)`

This function commits pages within the previously reserved 4 GB range, making them readable and writable. It's used to bring regions like RSX memory, SPU local store windows, or dynamically allocated memory online. The `size` argument is rounded up to `VM_PAGE_SIZE` (4 KB).

Sources: [docs/RUNTIME.md:101-103]()

### `vm_protect(addr, size, read, write, exec)`

`vm_protect()` changes the page protection for a committed region. This is used for implementing guard pages, setting read-only data segments, and marking code regions as executable.

Sources: [docs/RUNTIME.md:105-106]()

## Guest-to-Host Address Translation

The core of the VMM is the translation between 32-bit guest virtual addresses and 64-bit host pointers. This is achieved through a global base pointer, `vm::g_base`.

### `vm::g_base`

`vm::g_base` is a `uint8_t*` that points to the start of the 4 GB reserved region in host memory. It is set during `vm_init()`. [include/ps3emu/ps3types.h:163-163]()

### `vm_to_host(addr)` / `vm::host_addr(ps3_addr_t addr)`

These functions convert a 32-bit PS3 guest address (`ps3_addr_t`) to a host pointer (`void*`). The translation is a simple offset: `host_ptr = vm::g_base + guest_addr`. [include/ps3emu/ps3types.h:165-168]()

### `vm_to_guest(host_ptr)`

This function performs the reverse translation, converting a host pointer back to a 32-bit guest address.

Sources: [docs/RUNTIME.md:108-110]()

### `vm::ptr<T>`

The `vm::ptr<T>` C++ template class provides a type-safe way to work with guest addresses. It wraps a 32-bit guest address and overloads dereference (`*`, `->`) and array access (`[]`) operators to automatically perform the guest-to-host translation. It also supports pointer arithmetic, advancing by `sizeof(T)` on the guest side. [include/ps3emu/ps3types.h:175-218]()

#### Diagram: Guest-to-Host Address Translation
```mermaid
graph TD
    subgraph "PS3 Guest Address Space (32-bit)"
        GuestAddr[("ps3_addr_t (e.g., 0x00010000)")]
    end

    subgraph "Host Process Memory (64-bit)"
        HostBase[("vm::g_base (e.g., 0x7FF800000000)")]
        HostPtr[("void* (e.g., 0x7FF800010000)")]
    end

    GuestAddr -- "+" --> HostBase
    HostBase -- "Result" --> HostPtr

    style GuestAddr fill:#fff,stroke:#333,stroke-width:2px
    style HostBase fill:#fff,stroke:#333,stroke-width:2px
    style HostPtr fill:#fff,stroke:#333,stroke-width:2px

    classDef code_entity fill:#f9f,stroke:#333,stroke-width:2px;
    class GuestAddr,HostBase,HostPtr code_entity;

    linkStyle 0 stroke-width:2px,stroke:blue,fill:none;
    linkStyle 1 stroke-width:2px,stroke:blue,fill:none;

    subgraph "Code Entities"
        vm_host_addr_func("vm::host_addr(ps3_addr_t addr)")
        vm_g_base_var("vm::g_base")
        vm_ptr_class("vm::ptr<T>")
    end

    GuestAddr --> vm_host_addr_func
    vm_g_base_var --> vm_host_addr_func
    vm_host_addr_func --> HostPtr
    vm_ptr_class -- "Uses" --> vm_host_addr_func
```
Sources: [include/ps3emu/ps3types.h:163-168](), [include/ps3emu/ps3types.h:175-218]()

## Stack Allocation

The VMM provides a dedicated stack allocator for PPU threads within the `0xD0000000` region.

### `vm_stack_alloc`

The `vm_stack_alloc` structure manages the allocation of stacks. It is initialized with `vm_stack_alloc_init()`. [runtime/memory/vm.h:240-240]()

### `vm_stack_allocate(sa, size)`

This function allocates a stack of a given `size` for a PPU thread. Each allocation includes a 4 KB guard page at the bottom of the stack, set to `PAGE_NOACCESS`, to detect stack overflow. The function returns the guest address *above* the guard page, meaning the usable stack top is `stack_base + size`. The default PPU stack size is 1 MB (`VM_PPU_STACK_SIZE`). [docs/RUNTIME.md:124-130]()

Sources: [docs/RUNTIME.md:117-130]()

## SPU Local Store Mapping

For PPU access to SPU local store (LS) memory, the VMM maps each SPU's 256 KB LS into the guest address space.

### `vm_spu_ls_map(spu_id)`

This function commits the memory region corresponding to a specific SPU's local store. For example, `vm_spu_ls_map(2)` would commit the region for SPU 2. [docs/RUNTIME.md:136-136]()

### `vm_spu_ls_host_ptr(spu_id)`

After an SPU's LS is mapped, this function returns a host pointer to its local store memory. The address for SPU `N` is `VM_SPU_BASE + N * VM_SPU_WINDOW_SIZE`. [docs/RUNTIME.md:138-140]()

Sources: [docs/RUNTIME.md:133-140]()

## Dynamic Memory Allocation (Syscalls)

While the VMM handles the underlying virtual memory, guest applications typically use LV2 syscalls for dynamic memory allocation. The `sys_memory_allocate` syscall is implemented in `runtime/syscalls/sys_memory.c`.

### `sys_memory_allocate(ctx)`

This syscall allocates a block of memory from the guest's main memory pool.
- `r3`: `size` of allocation [runtime/syscalls/sys_memory.c:42-42]()
- `r4`: `flags` (page size, e.g., `SYS_MEMORY_PAGE_SIZE_1M` for 1 MB alignment) [runtime/syscalls/sys_memory.c:43-43]()
- `r5`: pointer to receive allocated address (`u32*`) [runtime/syscalls/sys_memory.c:44-44]()

The implementation uses a simple bump allocator (`g_sys_mem_bump_ptr`) starting at `0x20000000` to avoid conflicts with ELF segments, CRT malloc heap, and RSX/rodata regions. The allocated memory is zeroed out. [runtime/syscalls/sys_memory.c:61-66](), [runtime/syscalls/sys_memory.c:89-89]()

### `sys_memory_free(ctx)`

This syscall marks a previously allocated block as inactive. The current implementation does not deallocate memory from the bump allocator, only marks the slot as free. [runtime/syscalls/sys_memory.c:104-122]()

### `sys_memory_get_user_memory_size(ctx)`

Returns the total and available user memory size. The total user memory is defined as `SYS_MEM_USER_TOTAL` (213 MB). [runtime/syscalls/sys_memory.c:129-141]()

#### Diagram: `sys_memory_allocate` Flow
```mermaid
graph TD
    A[("Guest PPU Thread calls sys_memory_allocate")] --> B{{"lv2_syscall(ctx)"}};
    B --> C{{"sys_memory_allocate(ppu_context* ctx)"}};
    C --> D{{"Get size, flags, addr_out from ctx->gpr[]"}};
    D --> E{{"Determine alignment (64KB or 1MB)"}};
    E --> F{{"Align g_sys_mem_bump_ptr"}};
    F --> G{{"Check for memory bounds (VM_MAIN_MEM_BASE + VM_MAIN_MEM_SIZE)"}};
    G -- "No room" --> H[("Return CELL_ENOMEM")];
    G -- "Room" --> I{{"Find free slot in g_sys_mem_allocs"}};
    I -- "No slot" --> H;
    I -- "Slot found" --> J{{"Allocate address = g_sys_mem_bump_ptr"}};
    J --> K{{"Increment g_sys_mem_bump_ptr by size"}};
    K --> L{{"Zero allocated memory (memset(vm_to_host(alloc_addr), 0, size))"}};
    L --> M{{"Store allocation info in g_sys_mem_allocs[slot]"}};
    M --> N{{"Write alloc_addr to guest addr_out"}};
    N --> O[("Return CELL_OK")];

    classDef code_entity fill:#f9f,stroke:#333,stroke-width:2px;
    class B,C,D,E,F,G,H,I,J,K,L,M,N,O code_entity;
```
Sources: [runtime/syscalls/sys_memory.c:41-102]()

## Platform Differences

The VMM leverages platform-specific APIs for memory management:
- **Windows**: Uses `VirtualAlloc` for reserving and committing memory. [docs/RUNTIME.md:92-94](), [docs/PLATFORM_ABSTRACTION.md:14-14]()
- **POSIX (Linux/macOS)**: Uses `mmap` for reserving and `mprotect` for committing and changing protections. [docs/RUNTIME.md:94-96](), [docs/PLATFORM_ABSTRACTION.md:14-14]()

This approach, using `#ifdef _WIN32` directives, is consistent across the `ps3recomp` runtime to maintain cross-platform compatibility without a separate abstraction layer. [docs/PLATFORM_ABSTRACTION.md:24-43]()

Sources: [docs/RUNTIME.md:92-96](), [docs/PLATFORM_ABSTRACTION.md:14-14](), [docs/PLATFORM_ABSTRACTION.md:24-43]()

---

# Page: PPU Execution Context

# PPU Execution Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ps3emu/error_codes.h](include/ps3emu/error_codes.h)
- [include/ps3emu/ps3types.h](include/ps3emu/ps3types.h)
- [libs/sync/cellSync2.c](libs/sync/cellSync2.c)
- [runtime/ppu/ppu_context.h](runtime/ppu/ppu_context.h)
- [tools/ppu_disasm.py](tools/ppu_disasm.py)
- [tools/ppu_lifter.py](tools/ppu_lifter.py)

</details>



This page details the PowerPC Processing Unit (PPU) execution context within the `ps3recomp` runtime. It covers the `ppu_context` structure, which encapsulates the architectural state of a PPU thread, as well as memory access macros and instruction operation macros used by recompiled PPU code. It also outlines the PPU's Application Binary Interface (ABI) register conventions.

## PPU Context Structure (`ppu_context`)

The `ppu_context` structure, defined in [runtime/ppu/ppu_context.h:40-84](), models the complete architectural state of a PPU thread. This structure is passed as a pointer to every recompiled PPU function, allowing the generated C code to manipulate the PPU's registers and other state elements.

```c
typedef struct ppu_context {
    /* General-purpose registers (r0-r31) */
    uint64_t gpr[32];

    /* Floating-point registers (f0-f31) */
    double   fpr[32];

    /* Vector registers (vr0-vr31) for VMX/AltiVec */
    u128     vr[32] __attribute__((aligned(16)));

    /* Condition register -- 8 x 4-bit fields packed into 32 bits. */
    uint32_t cr;

    /* Link register -- return address */
    uint64_t lr;

    /* Count register -- used by bdnz-style branches */
    uint64_t ctr;

    /* Fixed-point exception register */
    uint32_t xer;

    /* Floating-point status and control register */
    uint32_t fpscr;

    /* Vector status and control register */
    uint32_t vscr;

    /* Current instruction address (program counter) */
    uint64_t cia;

    /* Thread identification */
    uint64_t thread_id;

    /* Reserve address for lwarx/stwcx (load-linked / store-conditional) */
    uint64_t reserve_addr;
    uint64_t reserve_value;
    int      reserve_valid;

} ppu_context;
```
Sources: [runtime/ppu/ppu_context.h:40-84]()

### Register Fields

*   **`gpr[32]`**: An array of 32 64-bit unsigned integers representing the General-Purpose Registers (GPRs) `r0` through `r31`. [runtime/ppu/ppu_context.h:42]()
*   **`fpr[32]`**: An array of 32 `double` precision floating-point numbers representing the Floating-Point Registers (FPRs) `f0` through `f31`. [runtime/ppu/ppu_context.h:45]()
*   **`vr[32]`**: An array of 32 `u128` union types, each representing a 128-bit Vector Register (VR) for VMX/AltiVec operations. These are 16-byte aligned. [runtime/ppu/ppu_context.h:48-53]() The `u128` type is defined in [include/ps3emu/ps3types.h:32-48]() and allows accessing the 128-bit value as various integer and floating-point lane widths.
*   **`cr`**: A 32-bit unsigned integer representing the Condition Register. It is composed of 8 four-bit fields (`CR0` to `CR7`), where each field contains `LT`, `GT`, `EQ`, and `SO` bits. [runtime/ppu/ppu_context.h:55-57]()
    *   Helper functions `ppu_cr_get`, `ppu_cr_set`, `ppu_cr_set_s64`, `ppu_cr_set_u64`, `ppu_cr_set_s32`, and `ppu_cr_set_u32` are provided for manipulating CR fields. [runtime/ppu/ppu_context.h:102-146]()
*   **`lr`**: A 64-bit unsigned integer for the Link Register, storing the return address for `bl` and `bcl` instructions. [runtime/ppu/ppu_context.h:59]()
*   **`ctr`**: A 64-bit unsigned integer for the Count Register, used by `bdnz`-style branches. [runtime/ppu/ppu_context.h:62]()
*   **`xer`**: A 32-bit unsigned integer for the Fixed-Point Exception Register. It contains bits for Summary Overflow (`SO`), Overflow (`OV`), and Carry (`CA`). [runtime/ppu/ppu_context.h:65]()
    *   Helper functions `ppu_xer_get_so`, `ppu_xer_get_ov`, `ppu_xer_get_ca`, `ppu_xer_set_ca`, `ppu_xer_set_ov`, and `ppu_xer_get_byte_count` are available. [runtime/ppu/ppu_context.h:151-170]()
*   **`fpscr`**: A 32-bit unsigned integer for the Floating-Point Status and Control Register. [runtime/ppu/ppu_context.h:68]()
*   **`vscr`**: A 32-bit unsigned integer for the Vector Status and Control Register. [runtime/ppu/ppu_context.h:71]()
*   **`cia`**: A 64-bit unsigned integer representing the Current Instruction Address (Program Counter). [runtime/ppu/ppu_context.h:74]()
*   **`thread_id`**: A 64-bit unsigned integer identifying the PPU thread. [runtime/ppu/ppu_context.h:77]()
*   **`reserve_addr`, `reserve_value`, `reserve_valid`**: Fields used to implement the `lwarx` (load-linked) and `stwcx` (store-conditional) instructions for atomic operations. [runtime/ppu/ppu_context.h:80-82]()

### Initialization

The `ppu_context_init` function initializes all fields of the `ppu_context` to zero. [runtime/ppu/ppu_context.h:90-96]() Specific registers like `r1` (stack pointer), `r2` (TOC), and `r13` (SDA base) are set during thread creation or module loading.

### Stack Pointer Management

The PPU ABI specifies that `r1` is the stack pointer, and the stack grows downwards. It must be 16-byte aligned, with a back-chain word at `r1+0`.
The `ppu_set_stack` function is used to initialize the stack pointer (`gpr[1]`) for a given stack region. [runtime/ppu/ppu_context.h:179-185]()
The `ppu_get_sp` function retrieves the current stack pointer. [runtime/ppu/ppu_context.h:188-191]()

Sources: [runtime/ppu/ppu_context.h:40-84](), [runtime/ppu/ppu_context.h:102-146](), [runtime/ppu/ppu_context.h:151-170](), [runtime/ppu/ppu_context.h:179-185](), [runtime/ppu/ppu_context.h:188-191](), [include/ps3emu/ps3types.h:32-48]()

## ABI Register Conventions

The PowerPC 64-bit ABI defines specific roles for GPRs, particularly for function calls. The `ppu_context.h` file provides convenience macros for accessing these registers by their ABI-defined roles. [runtime/ppu/ppu_context.h:196-206]()

| Macro         | Register | Description                                   |
| :------------ | :------- | :-------------------------------------------- |
| `PPU_SP(ctx)` | `gpr[1]` | Stack Pointer                                 |
| `PPU_TOC(ctx)`| `gpr[2]` | Table of Contents pointer                     |
| `PPU_ARG0(ctx)`| `gpr[3]` | First argument to a function                  |
| `PPU_ARG1(ctx)`| `gpr[4]` | Second argument to a function                 |
| `PPU_ARG2(ctx)`| `gpr[5]` | Third argument to a function                  |
| `PPU_ARG3(ctx)`| `gpr[6]` | Fourth argument to a function                 |
| `PPU_ARG4(ctx)`| `gpr[7]` | Fifth argument to a function                  |
| `PPU_ARG5(ctx)`| `gpr[8]` | Sixth argument to a function                  |
| `PPU_ARG6(ctx)`| `gpr[9]` | Seventh argument to a function                |
| `PPU_ARG7(ctx)`| `gpr[10]`| Eighth argument to a function                 |
| `PPU_RET(ctx)` | `gpr[3]` | Return value from a function (same as `ARG0`) |

These macros simplify the generated C code by allowing it to refer to arguments and return values using their conventional names rather than raw register indices.

Sources: [runtime/ppu/ppu_context.h:196-206]()

## Memory Access Macros

The recompiled PPU code interacts with guest memory through a set of memory access helper functions. These functions are declared in the `ppu_recomp.h` header (generated by `ppu_lifter.py`) and implemented by the runtime's virtual memory manager.

```c
/* Memory access helpers (provided by runtime) */
#ifdef __cplusplus
extern "C" {
#endif
uint8_t  vm_read8 (uint64_t addr);
uint16_t vm_read16(uint64_t addr);
uint32_t vm_read32(uint64_t addr);
uint64_t vm_read64(uint64_t addr);
void     vm_write8 (uint64_t addr, uint8_t  val);
void     vm_write16(uint64_t addr, uint16_t val);
void     vm_write32(uint64_t addr, uint32_t val);
void     vm_write64(uint64_t addr, uint64_t val);
#ifdef __cplusplus
}
#endif
```
Sources: [tools/ppu_lifter.py:72-82]()

These functions perform byte-level, word-level (16-bit), double-word-level (32-bit), and quad-word-level (64-bit) reads and writes to the guest's virtual memory space. They handle the translation from guest virtual addresses to host physical addresses and ensure proper endianness conversion if necessary. The `vm_base` pointer, defined by the game project, is crucial for this translation. [tools/ppu_lifter.py:132]()

## Instruction Operation Macros

The `ppu_lifter.py` tool translates PowerPC instructions into C code that manipulates the `ppu_context` structure. This translation often involves using helper macros or inline functions to emulate complex instruction behavior or to provide platform-specific optimizations.

For example, the lifter includes MSVC compatibility helpers for `__builtin_clz` (count leading zeros) and `ppc_mulhd`/`ppc_mulhdu` (multiply high doubleword) to ensure correct behavior across different compilers. [tools/ppu_lifter.py:100-128]()

```c
#ifdef _MSC_VER
#include <intrin.h>
static inline int __builtin_clz(unsigned int x) {
    unsigned long idx;
    _BitScanReverse(&idx, x);
    return 31 - (int)idx;
}
static inline int __builtin_clzll(unsigned long long x) {
    unsigned long idx;
    _BitScanReverse64(&idx, x);
    return 63 - (int)idx;
}
static inline int64_t ppc_mulhd(int64_t a, int64_t b) {
    int64_t hi;
    _mul128(a, b, &hi);
    return hi;
}
static inline uint64_t ppc_mulhdu(uint64_t a, uint64_t b) {
    uint64_t hi;
    _umul128(a, b, &hi);
    return hi;
}
#else
static inline int64_t ppc_mulhd(int64_t a, int64_t b) {
    return (int64_t)((__int128)(int64_t)a * (__int128)(int64_t)b >> 64);
}
static inline uint64_t ppc_mulhdu(uint64_t a, uint64_t b) {
    return (uint64_t)((unsigned __int128)a * (unsigned __int128)b >> 64);
}
#endif
```
Sources: [tools/ppu_lifter.py:100-128]()

### Indirect Call Dispatch

The runtime handles indirect calls (e.g., `bctrl`, `bctr`) via a dispatch mechanism. The `ps3_indirect_call` function is declared as an external C function that looks up the guest address in `CTR` and calls the corresponding host function. This mechanism also handles Operand Descriptors (OPDs) resolution. [tools/ppu_lifter.py:136-138]()

### Trampoline Mechanism

For cross-fragment branches (branches between different recompiled code blocks), a trampoline mechanism is used. The `g_trampoline_fn` thread-local variable stores a pointer to the next function to execute. The `DRAIN_TRAMPOLINE` macro ensures that all pending trampolines are executed iteratively, converting potential deep call chains into loops. [tools/ppu_lifter.py:141-151]()

```c
extern "C" __declspec(thread) void (*g_trampoline_fn)(void*);

#define DRAIN_TRAMPOLINE(ctx) do { \
    while (g_trampoline_fn) { \
        void(*_tf)(void*) = g_trampoline_fn; \
        g_trampoline_fn = 0; \
        _tf((void*)(ctx)); \
    } \
} while(0)
```
Sources: [tools/ppu_lifter.py:141-151]()

## PPU Execution Flow

The following diagram illustrates the interaction between the recompiled PPU code, the `ppu_context`, and the runtime services.

```mermaid
graph TD
    subgraph "Host Environment"
        A[Recompiled PPU Function (C)] --> B{ppu_context*}
        B --> C[GPRs, FPRs, VRs]
        B --> D[CR, LR, CTR, XER, FPSCR, VSCR, CIA]
        B --> E[Memory Access (vm_read/write)]
        B --> F[Syscall Dispatch (lv2_syscall)]
        B --> G[Indirect Call Dispatch (ps3_indirect_call)]
        B --> H[Trampoline Mechanism (g_trampoline_fn)]
    end

    subgraph "PPU Context (runtime/ppu/ppu_context.h)"
        C -- "gpr[], fpr[], vr[]" --> PPUContextStruct["ppu_context"]
        D -- "cr, lr, ctr, xer, fpscr, vscr, cia" --> PPUContextStruct
        PPUContextStruct -- "State Manipulation" --> A
    end

    subgraph "Runtime Services"
        E -- "Guest Address Translation" --> VMManager["Virtual Memory Manager (runtime/memory/vm.h)"]
        F -- "LV2 Syscall Handling" --> SyscallHandler["LV2 Syscall Dispatch (lv2_syscall_table.h)"]
        G -- "Function Lookup" --> IndirectCallResolver["Indirect Call Resolver"]
        H -- "Cross-Fragment Branching" --> TrampolineExecutor["Trampoline Executor"]
    end

    VMManager -- "Host Memory Access" --> HostMemory["Host Memory"]
    SyscallHandler -- "Host OS APIs" --> HostOS["Host OS"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style PPUContextStruct fill:#bbf,stroke:#333,stroke-width:2px
    style VMManager fill:#bfb,stroke:#333,stroke-width:2px
    style SyscallHandler fill:#bfb,stroke:#333,stroke-width:2px
    style IndirectCallResolver fill:#bfb,stroke:#333,stroke-width:2px
    style TrampolineExecutor fill:#bfb,stroke:#333,stroke-width:2px
```
**Diagram: PPU Execution Context and Runtime Interaction**
Sources: [runtime/ppu/ppu_context.h](), [tools/ppu_lifter.py:72-82](), [tools/ppu_lifter.py:132](), [tools/ppu_lifter.py:136-138](), [tools/ppu_lifter.py:141-151]()

---

# Page: SPU Execution Context and Runtime Glue

# SPU Execution Context and Runtime Glue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SPU_LIFTER.md](docs/SPU_LIFTER.md)
- [runtime/spu/spu_channels.c](runtime/spu/spu_channels.c)
- [runtime/spu/spu_context.h](runtime/spu/spu_context.h)
- [runtime/spu/spu_dma.h](runtime/spu/spu_dma.h)
- [runtime/spu/spu_helpers.h](runtime/spu/spu_helpers.h)

</details>



This page documents the architectural state, memory flow control (MFC), and runtime infrastructure required to execute recompiled SPU (Synergistic Processing Unit) code. It covers the data structures representing the SPU state, the implementation of SPU channels, the DMA engine, and the SIMD instruction helpers.

## SPU Execution Context

The `spu_context` structure is the central entity representing a single SPU's architectural state. It encapsulates the register file, local store, and various control registers required for execution.

### Architectural State
*   **GPRs**: 128 general-purpose 128-bit registers, stored as a `u128` array [runtime/spu/spu_context.h:106-106]().
*   **Local Store**: 256 KB of private memory [runtime/spu/spu_context.h:29-30](), accessed via a 16-byte aligned `ls` buffer [runtime/spu/spu_context.h:109-109]().
*   **Program Counter**: A 32-bit address (`pc`) within the local store range [runtime/spu/spu_context.h:112-112]().
*   **Control Registers**: Includes the Decrementer [runtime/spu/spu_context.h:134-134](), SRR0 (Save/Restore Register) [runtime/spu/spu_context.h:137-137](), and event status/mask registers [runtime/spu/spu_context.h:140-141]().

### Context and Image Management
The recompiler supports multiple SPU images (e.g., SPURS kernel, policy, and jobs) that may overlap in the local store. The `image_id` field in `spu_context` allows `spu_indirect_branch` to resolve the correct recompiled function based on the currently active image [runtime/spu/spu_context.h:131-131]().

### SPU Context Data Flow
The following diagram illustrates how the `spu_context` interacts with the local store and the host's virtual memory via the DMA engine.

**Title: SPU Context and Memory Interaction**
```mermaid
graph LR
    subgraph "spu_context [runtime/spu/spu_context.h]"
        GPR["gpr[128] (u128)"]
        LS["ls[256KB] (Local Store)"]
        PC["pc (uint32_t)"]
        CH["Channels (Mailboxes/Signals)"]
    end

    subgraph "MFC Engine [runtime/spu/spu_dma.h]"
        CMD_Q["MFC Command Queue"]
        TAG_ST["Tag Status"]
    end

    subgraph "Host Memory"
        VM["vm_base (Main Memory)"]
    end

    GPR <--> LS
    LS <--> CMD_Q
    CMD_Q <--> VM
    CH <--> GPR
```
Sources: [runtime/spu/spu_context.h:104-160](), [runtime/spu/spu_dma.h:61-67](), [runtime/spu/spu_dma.h:118-145]()

## SPU Channels and Runtime Glue

SPU communication with the PPU and other SPUs occurs through "channels." The runtime implements these via `spu_rdch`, `spu_wrch`, and `spu_rchcnt` [runtime/spu/spu_channels.c:5-9]().

### Channel Routing
Channels are categorized and routed as follows:
*   **MFC Channels**: (e.g., `MFC_LSA`, `MFC_Cmd`, `MFC_TagID`) are routed to the DMA engine [runtime/spu/spu_channels.c:77-80]().
*   **Mailboxes**: `SPU_WrOutMbox`, `SPU_RdInMbox`, and `SPU_WrOutIntrMbox` handle PPU-SPU synchronization [runtime/spu/spu_channels.c:83-84]().
*   **Signals**: `SPU_RdSigNotify1` and `SPU_RdSigNotify2` [runtime/spu/spu_channels.c:109-110]().
*   **System**: Decrementer, SRR0, and Machine Status [runtime/spu/spu_channels.c:111-115]().

### Indirect Branching and Function Registry
The SPU recompiler uses a registry to handle indirect branches (`bi`, `bisl`, etc.). Recompiled SPU functions register themselves using `spu_register_function` [runtime/spu/spu_channels.c:161-169](). At runtime, `spu_indirect_branch` performs a lookup in this registry based on the current `pc` and `image_id` to find the host function pointer [runtime/spu/spu_channels.c:171-185]().

**Title: SPU Function Registry and Dispatch**
```mermaid
graph TD
    RECOMP["Recompiled Code"] -->|spu_recomp_register| REG["s_registry [runtime/spu/spu_channels.c]"]
    
    subgraph "Indirect Branch Dispatch"
        BRANCH["bi / bisl / biz"] -->|calls| IND["spu_indirect_branch"]
        IND -->|lookup addr + image_id| REG
        REG -->|returns spu_fn| FN["spu_func_XXXXXXXX"]
        FN -->|executes| RECOMP
    end
```
Sources: [runtime/spu/spu_channels.c:141-185](), [docs/SPU_LIFTER.md:77-84]()

## MFC DMA Engine

The Memory Flow Controller (MFC) manages DMA transfers between the SPU Local Store and the PPU Main Memory.

### DMA Operations
The engine supports `GET` (Main Memory -> LS) and `PUT` (LS -> Main Memory) commands [runtime/spu/spu_dma.h:8-13](). While hardware SPU DMA is asynchronous, the recompiler implementation performs transfers **synchronously** within the `mfc_do_transfer` function for simplicity [runtime/spu/spu_dma.h:83-87]().

### List Transfers
The MFC supports scatter/gather operations via `GETL` and `PUTL` commands. These read a list of DMA elements from the Local Store, where each element specifies a size and an effective address (EA) [runtime/spu/spu_dma.h:47-56](). The implementation iterates through these elements in `mfc_do_list_transfer` [runtime/spu/spu_dma.h:152-186]().

### Key MFC Structures
| Structure | Description |
| :--- | :--- |
| `mfc_cmd` | Represents a single DMA command (LSA, EA, size, tag, opcode) [runtime/spu/spu_dma.h:35-44](). |
| `mfc_engine` | Per-SPU state including the command queue and tag completion bitmask [runtime/spu/spu_dma.h:61-67](). |
| `mfc_list_element` | Format of a single entry in a DMA list transfer [runtime/spu/spu_dma.h:47-56](). |

Sources: [runtime/spu/spu_dma.h:26-67](), [runtime/spu/spu_dma.h:118-186]()

## SIMD Instruction Helpers

The `spu_helpers.h` file provides C implementations for SPU instructions. These are used by the `spu_lifter.py` to generate the semantics of recompiled functions [runtime/spu/spu_helpers.h:4-7]().

### Implementation Patterns
*   **Integer SIMD**: Operations like `spu_a` (add) and `spu_sf` (subtract from) iterate over the lanes of the `u128` union [runtime/spu/spu_helpers.h:49-52]().
*   **Shuffles**: `spu_shufb` implements the complex Cell BE shuffle patterns, including special selectors for 0x80, 0xC0, and 0xE0 [runtime/spu/spu_helpers.h:109-113]().
*   **Endianness**: The recompiler models registers in host-native order (typically little-endian). Local store accesses perform byte-swapping to maintain SPU big-endian semantics [runtime/spu/spu_context.h:199-208]().
*   **Floating Point**: Instructions like `spu_fi` (floating interpolate) provide Newton-step approximations for reciprocals [runtime/spu/spu_helpers.h:67-68]().

Sources: [runtime/spu/spu_helpers.h:37-113](), [runtime/spu/spu_context.h:199-208](), [docs/SPU_LIFTER.md:12-15]()

---

# Page: LV2 Syscall Dispatch and Thread Management

# LV2 Syscall Dispatch and Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [include/ps3emu/spu_fallback.h](include/ps3emu/spu_fallback.h)
- [libs/audio/cellAudio.h](libs/audio/cellAudio.h)
- [libs/filesystem/cellFs.c](libs/filesystem/cellFs.c)
- [libs/filesystem/cellFs.h](libs/filesystem/cellFs.h)
- [libs/input/cellPad.c](libs/input/cellPad.c)
- [libs/input/cellPad.h](libs/input/cellPad.h)
- [runtime/syscalls/lv2_register.c](runtime/syscalls/lv2_register.c)
- [runtime/syscalls/lv2_syscall_table.h](runtime/syscalls/lv2_syscall_table.h)
- [runtime/syscalls/spu_fallback.c](runtime/syscalls/spu_fallback.c)
- [runtime/syscalls/sys_event.c](runtime/syscalls/sys_event.c)
- [runtime/syscalls/sys_event.h](runtime/syscalls/sys_event.h)
- [runtime/syscalls/sys_fs.c](runtime/syscalls/sys_fs.c)
- [runtime/syscalls/sys_memory.c](runtime/syscalls/sys_memory.c)
- [runtime/syscalls/sys_ppu_thread.c](runtime/syscalls/sys_ppu_thread.c)
- [tools/find_functions.py](tools/find_functions.py)
- [tools/spu_disasm.py](tools/spu_disasm.py)

</details>



This page documents the implementation of the LV2 (PS3 Kernel) High-Level Emulation (HLE) layer within the `ps3recomp` runtime. It covers the mechanism by which recompiled PPU code invokes system services, the management of guest PPU and SPU threads, and the emulation of synchronization primitives and filesystem I/O.

## Syscall Dispatch Mechanism

The runtime uses a centralized dispatch table to map PS3 syscall numbers to C-based HLE handlers.

### The Syscall Table
The `lv2_syscall_table` structure holds function pointers for every possible syscall. handlers follow a standard signature: `int64_t (*handler)(ppu_context* ctx)`.
- **Registration**: Syscalls are registered during runtime initialization via `lv2_register_all_syscalls` [runtime/syscalls/lv2_register.c:260-290]().
- **Dispatch**: When recompiled code executes a `sc` (syscall) instruction, the generated code calls into the dispatch table using the value in `r11` (the syscall number) or a fixed immediate.
- **Argument Extraction**: Handlers use helper macros like `LV2_ARG_U32(ctx, N)` and `LV2_ARG_PTR(ctx, N)` to extract arguments from the `ppu_context` GPRs (r3-r10) [runtime/syscalls/sys_fs.c:95-98]().

### TTY and Debug Output
Basic I/O for the PS3 C Runtime (CRT) is handled via `sys_tty_write` (403) and `sys_tty_read` (402).
- `sys_tty_write` redirects guest strings to the host `stderr` [runtime/syscalls/lv2_register.c:40-64]().
- `sys_tty_read` is currently a stub returning 0 bytes [runtime/syscalls/lv2_register.c:66-76]().

**Data Flow: Syscall Dispatch**
```mermaid
graph TD
    subgraph "Guest Space (Recompiled C)"
        A["Generated PPU Code"] -- "li r11, 403; sc" --> B["Syscall Bridge"]
    end

    subgraph "Runtime Core"
        B -- "Lookup r11" --> C["lv2_syscall_table"]
        C -- "Invoke" --> D["sys_tty_write(ppu_context*)"]
    end

    subgraph "Host Environment"
        D -- "vm_to_host(r4)" --> E["Guest Buffer"]
        E -- "fwrite" --> F["Host stderr"]
    end
```
Sources: [runtime/syscalls/lv2_register.c:1-110](), [runtime/syscalls/lv2_syscall_table.h:1-50]()

---

## PPU Thread Management

PPU threads are mapped 1:1 to host OS threads (Win32 Threads or pthreads).

### Thread Lifecycle
1.  **Creation**: `sys_ppu_thread_create` allocates a guest stack via `vm_stack_allocate`, initializes a new `ppu_context`, and spawns a host thread using `ppu_host_thread_proc` [runtime/syscalls/sys_ppu_thread.c:124-212]().
2.  **Execution**: The host thread invokes the `g_ppu_thread_entry_trampoline`, which enters the recompiled code at the specified `entry_addr` [runtime/syscalls/sys_ppu_thread.c:81-86]().
3.  **Exit/Join**: Upon completion, the thread updates its `exit_status` and signals a host event/condition variable. `sys_ppu_thread_join` blocks the caller until this signal is received [runtime/syscalls/sys_ppu_thread.c:89-111]().

### Global Thread State
The runtime maintains a global array `g_ppu_threads[PPU_THREAD_MAX]` to track active threads and their associated contexts [runtime/syscalls/sys_ppu_thread.c:12-14]().

| Entity | Role |
| :--- | :--- |
| `ppu_thread_info` | Stores `ppu_context`, host thread handle, stack info, and state [runtime/syscalls/sys_ppu_thread.c:12](). |
| `ppu_host_thread_proc` | The entry point for the host OS thread; manages trampoline invocation and cleanup [runtime/syscalls/sys_ppu_thread.c:69-111](). |
| `g_vm_stack_alloc` | Manages the memory region reserved for guest PPU stacks [runtime/syscalls/sys_ppu_thread.c:13](). |

Sources: [runtime/syscalls/sys_ppu_thread.c:1-230]()

---

## SPU Thread Groups and Fallbacks

Since `ps3recomp` does not emulate the SPU ISA directly, SPU management focuses on satisfying the PPU-side state machine and providing "PPU Fallbacks" for critical SPU tasks.

### SPU State Machine
The runtime tracks SPU groups (`spu_group_t`) and threads (`spu_thread_t`). Even if no fallback is registered, the runtime transitions groups through `INITIALIZED` -> `RUNNING` -> `STOPPED` to satisfy PPU checks [runtime/syscalls/lv2_register.c:106-110]().

### PPU Fallback Mechanism
If a game requires SPU results (e.g., decompression), a host-side C function can be registered using `spu_register_ppu_fallback` [runtime/syscalls/spu_fallback.c:26-50]().
- **Lookup**: When `sys_spu_thread_group_start` is called, the runtime checks the fallback registry for the SPU image's entry point [runtime/syscalls/spu_fallback.c:65-76]().
- **Execution**: If found, the handler runs on a host thread, simulating the SPU's work by reading/writing guest memory via `vm_to_host` [include/ps3emu/spu_fallback.h:57-58]().

**Code Entity Mapping: SPU Fallback**
```mermaid
graph LR
    subgraph "Syscall Logic (lv2_register.c)"
        START["sys_spu_thread_group_start"]
        JOIN["sys_spu_thread_group_join"]
    end

    subgraph "Fallback Registry (spu_fallback.c)"
        REG["s_table [SPU_FALLBACK_MAX]"]
        LOOKUP["spu_lookup_ppu_fallback"]
    end

    subgraph "Execution"
        HT["Host Thread"]
        CB["spu_ppu_fallback_fn"]
    end

    START --> LOOKUP
    LOOKUP -- "Find Handler" --> REG
    LOOKUP -- "Spawn" --> HT
    HT -- "Execute" --> CB
    CB -- "Signal" --> JOIN
```
Sources: [runtime/syscalls/lv2_register.c:86-185](), [runtime/syscalls/spu_fallback.c:1-77](), [include/ps3emu/spu_fallback.h:1-94]()

---

## Memory and Filesystem Syscalls

### Guest Memory Allocation (`sys_memory.c`)
The runtime implements a guest-side bump allocator for the main memory pool.
- **Pool Management**: `sys_memory_allocate` serves requests starting at `0x20000000` to avoid conflicts with recompiled code segments [runtime/syscalls/sys_memory.c:61-67]().
- **Alignment**: Supports 64 KB and 1 MB page alignments as requested by the guest [runtime/syscalls/sys_memory.c:48-53]().
- **Containers**: Implements `sys_memory_container` syscalls for games that manage memory via isolated quotas [runtime/syscalls/sys_memory.c:149-172]().

### Filesystem Emulation (`sys_fs.c` / `cellFs.c`)
The filesystem layer translates PS3 virtual paths to host paths.
- **Path Translation**: `sys_fs_translate_path` maps prefixes like `/dev_hdd0/` to a configurable host root directory [runtime/syscalls/sys_fs.c:68-82]().
- **Descriptor Mapping**: Guest FDs are mapped to host `FILE*` pointers stored in `g_sys_fs_fds` [runtime/syscalls/sys_fs.c:27, 168-176]().
- **HLE Implementation**: Functions in `libs/filesystem/cellFs.c` provide the high-level implementation for standard operations like `cellFsOpen`, `cellFsRead`, and `cellFsStat` [libs/filesystem/cellFs.c:107-130]().

Sources: [runtime/syscalls/sys_memory.c:1-220](), [runtime/syscalls/sys_fs.c:1-214](), [libs/filesystem/cellFs.c:1-220]()

---

## Synchronization and Events

The runtime emulates PS3 synchronization primitives using host OS capabilities.

### Event Queues and Ports
`sys_event.c` implements the PS3 event notification system.
- **Queues**: `sys_event_queue_create` initializes a circular buffer protected by a host mutex and condition variable [runtime/syscalls/sys_event.c:84-151]().
- **Ports**: Ports act as endpoints that can be connected to queues. `sys_event_port_send` pushes a `sys_event_t` structure into the connected queue [runtime/syscalls/sys_event.c:130-134]().
- **Wait/Receive**: `sys_event_queue_receive` blocks the PPU thread on the host condition variable until an event is available [runtime/syscalls/sys_event.c:187-229]().

### Mutexes and Condition Variables
Handlers for `sys_mutex_create`, `sys_cond_wait`, etc., are thin wrappers around Win32 Critical Sections/Condition Variables or POSIX Mutexes/Condvars, ensuring that guest-side synchronization remains performant and correct on the host.

Sources: [runtime/syscalls/sys_event.c:1-230](), [runtime/syscalls/sys_event.h:1-160]()

---

# Page: SPU Fallback Mechanism

# SPU Fallback Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SPU_FALLBACK.md](docs/SPU_FALLBACK.md)
- [include/ps3emu/spu_fallback.h](include/ps3emu/spu_fallback.h)
- [runtime/syscalls/lv2_register.c](runtime/syscalls/lv2_register.c)
- [runtime/syscalls/spu_fallback.c](runtime/syscalls/spu_fallback.c)
- [runtime/syscalls/sys_event.c](runtime/syscalls/sys_event.c)
- [runtime/syscalls/sys_event.h](runtime/syscalls/sys_event.h)

</details>



The **SPU Fallback Mechanism** provides a framework for executing SPU (Synergistic Processing Unit) workloads on the host PPU (PowerPC Processing Unit) side. Since `ps3recomp` does not currently implement an SPU ISA JIT or a full SPU hardware model, it defaults to treating SPU threads as no-ops that complete instantly `[docs/SPU_FALLBACK.md:3-7]()`. For games that rely on SPU side-effects (e.g., decompression, physics, or audio mixing), this mechanism allows developers to register C/C++ handlers that simulate the SPU work by reading and writing guest memory directly `[include/ps3emu/spu_fallback.h:8-16]()`.

## Architecture Overview

The fallback system integrates deeply with the LV2 syscall layer, specifically the SPU thread group management functions. It bridges the gap between the guest's SPU execution model and host-side C functions.

### Core Components and Data Flow

The following diagram illustrates how a guest SPU thread group is transformed into host-side execution.

**SPU Fallback Execution Flow**
```mermaid
graph TD
    subgraph "Guest Space (PPU)"
        A["sys_spu_thread_group_start"] -- "Triggers" --> B["LV2 Syscall Handler"]
    end

    subgraph "Runtime Core (Host)"
        B -- "Lookup entry_point" --> C["spu_lookup_ppu_fallback"]
        C -- "If Match" --> D["Spawn Host Thread"]
        C -- "If No Match" --> E["Instant Success (No-op)"]
        
        D -- "Execute" --> F["spu_ppu_fallback_fn"]
        F -- "Read/Write" --> G["Virtual Memory (vm_base)"]
        F -- "Read/Write" --> H["SPU Local Store (256KB)"]
        
        F -- "Signal" --> I["finish_event"]
    end

    subgraph "Synchronization"
        J["sys_spu_thread_group_join"] -- "Wait" --> I
        I -- "Notify" --> K["Push Event to sys_event_queue"]
    end
```
**Sources:** `[runtime/syscalls/lv2_register.c:147-156]()`, `[include/ps3emu/spu_fallback.h:52-58]()`, `[docs/SPU_FALLBACK.md:83-95]()`

## SPU State Machine

The runtime tracks SPU thread groups through a state machine to ensure correct behavior during initialization, execution, and joining.

| State | Description |
| :--- | :--- |
| `SPU_GROUP_STATE_INITIALIZED` | Group structure allocated, but threads not yet added `[runtime/syscalls/lv2_register.c:106]()`. |
| `SPU_GROUP_STATE_READY` | Threads initialized and added to the group `[runtime/syscalls/lv2_register.c:107]()`. |
| `SPU_GROUP_STATE_RUNNING` | `sys_spu_thread_group_start` called; host threads spawned for fallbacks `[runtime/syscalls/lv2_register.c:108]()`. |
| `SPU_GROUP_STATE_STOPPED` | All threads finished or group terminated; joinable state `[runtime/syscalls/lv2_register.c:109]()`. |

**Sources:** `[runtime/syscalls/lv2_register.c:106-110]()`

## Fallback Registry Implementation

The registry is a simple fixed-size table (default 64 entries) that maps an SPU image entry point to a host-side handler `[runtime/syscalls/spu_fallback.c:15-24]()`.

### Key Functions
*   `spu_register_ppu_fallback`: Associates an `entry_point` with a `spu_ppu_fallback_fn`. If a handler already exists for that entry point, it is replaced `[runtime/syscalls/spu_fallback.c:26-50]()`.
*   `spu_lookup_ppu_fallback`: Internal function used by the LV2 layer to retrieve the handler and user data during thread startup `[runtime/syscalls/spu_fallback.c:65-76]()`.
*   `spu_thread_get_local_store`: Provides the fallback handler access to the 256 KB virtual Local Store associated with the specific `tid` (Thread ID) `[include/ps3emu/spu_fallback.h:82-90]()`.

**Data Structure Association**
```mermaid
classDiagram
    class spu_fallback_entry_t {
        +int in_use
        +uint32_t entry_point
        +spu_ppu_fallback_fn handler
        +void* user
    }
    class spu_thread_t {
        +uint32_t tid
        +uint32_t entry_point
        +spu_ppu_fallback_fn fb_handler
        +spu_thread_handle_t host_thread
        +spu_thread_event_t finish_event
        +uint8_t* local_store
    }
    spu_fallback_entry_t --|> spu_thread_t : "Registered handler copied to thread context"
```
**Sources:** `[runtime/syscalls/spu_fallback.c:17-22]()`, `[runtime/syscalls/lv2_register.c:133-163]()`

## Execution and Synchronization

### Host Thread Spawning
When `sys_spu_thread_group_start` is invoked, the runtime iterates through all threads in the group. For each thread, it performs a lookup in the fallback registry using the `entry_point` found in the SPU image header (offset +4) `[include/ps3emu/spu_fallback.h:28-29]()`. If a match is found, a host thread is spawned (using `CreateThread` on Windows or `pthread_create` on POSIX) `[docs/SPU_FALLBACK.md:87-90]()`.

### Handler Signature
The fallback handler follows the `spu_ppu_fallback_fn` type:
```c
typedef int32_t (*spu_ppu_fallback_fn)(uint32_t tid, uint32_t args_ea, 
                                       uint32_t args_size, void* user);
```
*   `tid`: The unique SPU thread ID assigned by the runtime `[include/ps3emu/spu_fallback.h:47]()`.
*   `args_ea`: The Effective Address in guest memory of the argument block `[include/ps3emu/spu_fallback.h:48]()`.
*   `user`: Opaque pointer provided at registration `[include/ps3emu/spu_fallback.h:50]()`.

### Event Notification Integration
The fallback mechanism integrates with the `sys_event` framework to notify PPU code of completion.
1.  **Connection**: PPU code connects an event queue to a group via `sys_spu_thread_group_connect_event` `[runtime/syscalls/lv2_register.c:174-175]()`.
2.  **Completion**: When a fallback thread finishes, or during `sys_spu_thread_group_join`, the group state transitions to `STOPPED` `[runtime/syscalls/lv2_register.c:176]()`.
3.  **Notification**: The runtime calls `sys_event_queue_push_by_id` to push a completion event into the registered queue, waking any PPU threads blocked on `sys_event_queue_receive` `[runtime/syscalls/lv2_register.c:176-178]()`, `[runtime/syscalls/sys_event.c:152-154]()`.

**Sources:** `[include/ps3emu/spu_fallback.h:57-58]()`, `[runtime/syscalls/lv2_register.c:174-179]()`, `[runtime/syscalls/sys_event.c:187-230]()`

## Local Store Emulation
Real SPUs have 256 KB of Local Store (LS). The fallback mechanism simulates this by lazily allocating a 256 KB buffer for each `spu_thread_t` upon the first call to `sys_spu_thread_write_ls`, `sys_spu_thread_read_ls`, or `spu_thread_get_local_store` `[runtime/syscalls/lv2_register.c:157-162]()`. 

This allows a common SPU usage pattern:
1.  **PPU** writes parameters into the SPU's LS using `sys_spu_thread_write_ls` `[docs/SPU_FALLBACK.md:106-108]()`.
2.  **Fallback Handler** reads these parameters via the pointer returned by `spu_thread_get_local_store(tid)` `[docs/SPU_FALLBACK.md:113-116]()`.
3.  **Fallback Handler** writes results back to the LS buffer `[docs/SPU_FALLBACK.md:120]()`.
4.  **PPU** reads results from LS after the group has joined `[docs/SPU_FALLBACK.md:124-127]()`.

**Sources:** `[runtime/syscalls/lv2_register.c:157-163]()`, `[docs/SPU_FALLBACK.md:98-129]()`

---

# Page: SPU Runtime Tests

# SPU Runtime Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/spu/tests/gen_test_brsl_return.py](runtime/spu/tests/gen_test_brsl_return.py)
- [runtime/spu/tests/gen_test_dma.py](runtime/spu/tests/gen_test_dma.py)
- [runtime/spu/tests/gen_test_shufb.py](runtime/spu/tests/gen_test_shufb.py)
- [runtime/spu/tests/gen_test_sum.py](runtime/spu/tests/gen_test_sum.py)
- [runtime/spu/tests/out_brsl_return/spu_recomp.c](runtime/spu/tests/out_brsl_return/spu_recomp.c)
- [runtime/spu/tests/out_brsl_return/spu_recomp.h](runtime/spu/tests/out_brsl_return/spu_recomp.h)
- [runtime/spu/tests/run_tests.sh](runtime/spu/tests/run_tests.sh)

</details>



The SPU unit test suite, located in `runtime/spu/tests/`, provides a rigorous validation framework for the SPU lifter and runtime glue. It ensures that the recompiled C code correctly implements SPU ISA semantics, including complex SIMD instructions, branch-and-link patterns, and MFC (Memory Flow Controller) channel interactions.

### Overview of Test Architecture

The test suite utilizes a "round-trip" verification process. Each test consists of a Python-based instruction generator, a generated SPU ELF, and a C-based host harness that simulates the SPU environment and asserts the correctness of the results.

#### Component Interaction Diagram
The following diagram illustrates the flow from instruction generation to execution and validation.

**SPU Test Data Flow**
```mermaid
graph TD
    subgraph "Generation Phase"
        A["gen_test_*.py"] -- "encodes binary" --> B["test_*.elf"]
        C["spu_lifter.py"] -- "lifts ELF" --> D["out_*/spu_recomp.c"]
    end

    subgraph "Compilation Phase"
        E["test_*_main.c (Harness)"] -- "includes" --> F["spu_recomp.h"]
        D -- "compiled with" --> G["GCC / Clang"]
        E -- "compiled with" --> G
        G -- "links" --> H["test_*.exe"]
    end

    subgraph "Execution Phase"
        H -- "calls" --> I["spu_recomp_register()"]
        I -- "populates" --> J["Function Registry"]
        H -- "invokes" --> K["spu_func_00000000"]
        K -- "interacts" --> L["Channel Stubs (Harness)"]
        L -- "asserts" --> M["Final Result"]
    end
```
**Sources:** [runtime/spu/tests/run_tests.sh:24-44](), [runtime/spu/tests/out_brsl_return/spu_recomp.c:27-30]()

---

### Test Components

#### 1. Test Generators (`gen_test_*.py`)
These scripts manually encode SPU instructions into raw binary buffers and wrap them into a valid ELF format using the `wrap_spu_elf.py` utility. This allows for testing specific instruction sequences without requiring an SPU toolchain (like `spu-gcc`).

*   **Instruction Encoding:** Helpers like `ri16` (Immediate), `rr` (Register-Register), and `ch` (Channel) are used to build the instruction stream [runtime/spu/tests/gen_test_sum.py:9-13]().
*   **Symbol Mapping:** The scripts define symbol names (e.g., `main`, `add100`) and their corresponding addresses/sizes, which the lifter uses to generate C function boundaries [runtime/spu/tests/gen_test_brsl_return.py:22-24]().

#### 2. Test Harnesses (`test_*_main.c`)
The harness provides the `spu_context` and implements the runtime glue required by the recompiled code. It typically overrides channel access functions to simulate I/O.

*   **Initialization:** Calls `spu_recomp_register()` to register the lifted functions in the runtime's internal table [runtime/spu/tests/out_brsl_return/spu_recomp.h:37]().
*   **Execution:** Directly invokes the entry point function (e.g., `spu_func_00000000`) [runtime/spu/tests/out_brsl_return/spu_recomp.c:6]().
*   **Verification:** Checks the state of the `spu_context` or the values written to mailboxes/memory against expected results.

#### 3. Recompiled Output (`out_*/spu_recomp.c`)
This is the code generated by `spu_lifter.py`. It translates SPU instructions into calls to SIMD helpers defined in `spu_helpers.h`.

*   **Function Table:** Every recompiled image includes a `spu_function_table` mapping SPU local store addresses to C function pointers [runtime/spu/tests/out_brsl_return/spu_recomp.c:21-25]().
*   **Registration:** The `spu_recomp_register` function iterates through this table to populate the runtime's global function registry [runtime/spu/tests/out_brsl_return/spu_recomp.c:27-30]().

**Sources:** [runtime/spu/tests/out_brsl_return/spu_recomp.c:1-30](), [runtime/spu/tests/out_brsl_return/spu_recomp.h:1-38]()

---

### Key Test Scenarios

The suite covers critical edge cases in SPU execution:

| Test Name | Focus Area | Description |
| :--- | :--- | :--- |
| `sum` | Loops & Mailboxes | Reads $N$ values from `SPU_RdInMbox`, sums them, and writes to `SPU_WrOutMbox` [runtime/spu/tests/gen_test_sum.py:2-3](). |
| `shufb` | SIMD Permutation | Validates the `shufb` instruction with special selector patterns (magic bytes `0xC0`, `0xE0`, `0x80`) [runtime/spu/tests/gen_test_shufb.py:2](). |
| `brsl_return` | ABI & Branches | Tests function calls via `brsl` and returns via `bi $r0` (indirect branch) [runtime/spu/tests/gen_test_brsl_return.py:2](). |
| `dma` | MFC DMA | Validates the MFC DMA GET command, moving data from `vm_base` to Local Store and then into registers [runtime/spu/tests/gen_test_dma.py:2](). |

---

### Implementation Details: Instruction to C Mapping

The test suite validates how the lifter transforms specific SPU patterns into C code.

**Instruction Translation Mapping**
```mermaid
classDiagram
    class SPU_Instruction {
        +il r3, 42
        +brsl r0, 0x10
        +wrch 28, r3
        +stop
    }

    class C_Recompiled_Logic {
        +ctx->gpr[3] = spu_il(42)
        +ctx->gpr[0] = spu_splat_u32(0x8)
        +spu_func_00000010(ctx)
        +spu_wrch(ctx, 28, ctx->gpr[3])
        +ctx->status = STOPPED
    }

    SPU_Instruction --|> C_Recompiled_Logic : "Lifting Process"
```
**Sources:** [runtime/spu/tests/out_brsl_return/spu_recomp.c:6-11](), [runtime/spu/tests/gen_test_brsl_return.py:14-20]()

#### SPU ABI and Indirect Branches
In the `brsl_return` test, the `brsl` (Branch Relative and Set Link) instruction is lifted into a direct C function call when the target is known [runtime/spu/tests/out_brsl_return/spu_recomp.c:8](). However, the return instruction `bi $r0` (Branch Indirect) relies on the runtime to resolve the address in `$r0` back to a C function. This is handled by `spu_indirect_branch` in the runtime glue [runtime/spu/tests/out_brsl_return/spu_recomp.h:12]().

---

### Running the Suite

The `run_tests.sh` script automates the entire pipeline. It iterates through all `gen_test_*.py` files, generates the ELFs, invokes the lifter, compiles the resulting C code with the harness, and executes the final binary.

**Execution Logic:**
1.  **Clean:** Removes previous output directories (`out_*`) [runtime/spu/tests/run_tests.sh:36]().
2.  **Generate:** Runs the Python generator to create `test_*.elf` [runtime/spu/tests/run_tests.sh:37]().
3.  **Lift:** Invokes `spu_lifter.py` with the `--auto-functions` flag [runtime/spu/tests/run_tests.sh:38-39]().
4.  **Compile:** Uses `gcc` to link the recompiled code, the harness, and the runtime headers [runtime/spu/tests/run_tests.sh:41-43]().
5.  **Verify:** Executes the binary and checks the return code [runtime/spu/tests/run_tests.sh:44-45]().

**Sources:** [runtime/spu/tests/run_tests.sh:1-65]()

---

# Page: NID System and Module Framework

# NID System and Module Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/nid.h](include/ps3emu/nid.h)

</details>



The PS3 uses a compact symbolic linking system based on **NIDs (Name IDentifiers)**. Instead of linking by string names, the PS3 OS and recompiled binaries resolve imports by matching a 32-bit hash (the NID) against a registry of exported functions provided by HLE modules.

### High-Level Resolution Flow

In `ps3recomp`, the recompiler replaces PPU import stubs with calls to a dispatcher. At runtime, this dispatcher uses the global module registry to find the corresponding C function implementation.

```mermaid
graph TD
    subgraph "Recompiled Code Space"
        A["Recompiled Function"] -- "Call Import Stub" --> B["nid_dispatch(NID)"]
    end

    subgraph "Module Framework (Code Entity Space)"
        B -- "Lookup" --> C["ps3_resolve_func_nid(nid)"]
        C -- "Iterate" --> D["g_ps3_module_registry"]
        D -- "Search" --> E["ps3_module: cellFs"]
        D -- "Search" --> F["ps3_module: cellPad"]
        E -- "Find NID" --> G["ps3_nid_table"]
        G -- "Match" --> H["ps3_nid_entry"]
    end

    subgraph "HLE Implementation Space"
        H -- "Function Pointer" --> I["cellFsOpen (HLE)"]
    end

    I -- "Return" --> A
```
**Sources:** [docs/NID_SYSTEM.md:130-160](), [include/ps3emu/nid.h:171-207]()

---

### NID Computation and Lookup
A **NID** is a 32-bit value derived from the first 4 bytes of a SHA-1 hash of a function name concatenated with a specific salt/suffix [docs/NID_SYSTEM.md:21-35](). 

*   **Algorithm**: `NID = SHA-1(name + suffix)[0..3]` interpreted as a little-endian `uint32_t` [include/ps3emu/nid.h:123-145]().
*   **Default Suffix**: `\x67\x59\x65\x99\x04\x25\x04\x90\x56\x64\x27\x49\x94\x89\x74\x1A` [include/ps3emu/nid.h:120-121]().
*   **Data Structures**: The `ps3_nid_table` holds `ps3_nid_entry` structures, which map a `uint32_t nid` to a human-readable `name` and a `void* handler` (the C function) [include/ps3emu/nid.h:171-181]().

For implementation details on the SHA-1 algorithm used and table search logic, see **[NID Computation and Lookup (#4.1)]**.

**Sources:** [docs/NID_SYSTEM.md:39-85](), [include/ps3emu/nid.h:114-207]()

---

### Module Registration Framework
The framework organizes HLE functions into logical units called `ps3_module`. These modules are registered in a global `g_ps3_module_registry` during runtime initialization [docs/NID_SYSTEM.md:162-181]().

*   **`ps3_module`**: Contains the module name, its loaded status, and tables for both exported functions and variables [docs/NID_SYSTEM.md:183-199]().
*   **Registration Macros**: Developers use macros like `DECLARE_PS3_MODULE` and `REGISTER_FUNC` to populate the NID tables without manual table management [docs/NID_SYSTEM.md:14-15]().
*   **Lifecycle**: Modules support `on_load` and `on_unload` callbacks to manage internal HLE state (e.g., initializing filesystem handles or graphics buffers) [docs/NID_SYSTEM.md:14-15]().

For details on the macro-based registration patterns and the module lifecycle, see **[Module Registration Framework (#4.2)]**.

```mermaid
classDiagram
    class g_ps3_module_registry {
        +ps3_module* modules[128]
        +uint32_t count
    }
    class ps3_module {
        +const char* name
        +bool loaded
        +ps3_nid_table func_table
        +ps3_nid_table var_table
        +on_load_fn on_load
    }
    class ps3_nid_table {
        +ps3_nid_entry* entries
        +uint32_t count
    }
    class ps3_nid_entry {
        +uint32_t nid
        +const char* name
        +void* handler
    }

    g_ps3_module_registry "1" *-- "many" ps3_module : contains
    ps3_module "1" *-- "2" ps3_nid_table : exports
    ps3_nid_table "1" *-- "many" ps3_nid_entry : contains
```
**Sources:** [docs/NID_SYSTEM.md:162-224](), [include/ps3emu/nid.h:171-199]()

---

### Integration with Recompiled Code
During the static recompilation phase, `tools/elf_parser.py` extracts the `(module, NID)` pairs from the original PS3 ELF import tables [docs/NID_SYSTEM.md:101-115](). 

When the recompiled application runs:
1.  The recompiled code calls `ps3_resolve_func_nid(nid)` [docs/NID_SYSTEM.md:165-175]().
2.  The runtime performs a linear scan across all `loaded` modules in the registry [docs/NID_SYSTEM.md:177-178]().
3.  If a match is found, the HLE function is executed.
4.  If no match is found, the system typically logs a warning and returns `CELL_ENOSYS` to the guest code [docs/NID_SYSTEM.md:124-125]().

**Sources:** [docs/NID_SYSTEM.md:117-126](), [docs/NID_SYSTEM.md:162-178]()

---

# Page: NID Computation and Lookup

# NID Computation and Lookup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/nid.h](include/ps3emu/nid.h)

</details>



A **NID (Name IDentifier)** is a 32-bit value used by the PlayStation 3 operating system (Cell OS Lv-2) to uniquely identify functions and variables exported by PRX modules. Instead of symbolic linking via strings, the PS3 uses these hashes to facilitate compact, fast, and obfuscated linking between binaries [docs/NID_SYSTEM.md:21-28]().

## NID Computation Algorithm

The NID is derived from a SHA-1 hash of the symbol name concatenated with a specific salt (suffix). While the standard suffix is used by most firmware libraries, some specific modules may use custom salts [include/ps3emu/nid.h:7-11]().

### Algorithm Steps
1. **Concatenate**: The function name string is concatenated with a 16-byte suffix [include/ps3emu/nid.h:130-137]().
2. **Hash**: The resulting buffer is hashed using SHA-1 [include/ps3emu/nid.h:138-138]().
3. **Truncate**: The first 4 bytes of the 20-byte SHA-1 digest are extracted [include/ps3emu/nid.h:141-144]().
4. **Interpret**: The 4 bytes are interpreted as a **little-endian** 32-bit unsigned integer [include/ps3emu/nid.h:141-144]().

### Standard Suffix
The default suffix used for most system libraries is:
`\x67\x59\x65\x99\x04\x25\x04\x90\x56\x64\x27\x49\x94\x89\x74\x1A` [include/ps3emu/nid.h:120-121]().

### Implementation Functions
The `nid.h` header provides a minimal, self-contained SHA-1 implementation (RFC 3174) to perform these computations without external dependencies [include/ps3emu/nid.h:21-111]().

| Function | Description |
| :--- | :--- |
| `ps3_compute_nid` | Computes a NID using the default system suffix [include/ps3emu/nid.h:130-145](). |
| `ps3_compute_nid_ex` | Computes a NID using a provided custom suffix and length [include/ps3emu/nid.h:150-165](). |

**Sources:** [include/ps3emu/nid.h:114-165](), [docs/NID_SYSTEM.md:39-87]()

---

## NID Lookup Structures

To resolve NIDs to High-Level Emulation (HLE) implementations at runtime, `ps3recomp` utilizes a structured lookup table system.

### Data Entities

#### `ps3_nid_entry`
Represents a single mapping between a NID and its implementation [include/ps3emu/nid.h:171-175]().
*   `nid`: The 32-bit identifier.
*   `name`: The human-readable string (e.g., "cellFsOpen").
*   `handler`: A `void*` pointer to the host-side HLE function or variable.

#### `ps3_nid_table`
A container for an array of entries belonging to a specific module [include/ps3emu/nid.h:177-181]().
*   `entries`: Pointer to a pre-allocated array of `ps3_nid_entry`.
*   `count`: Number of currently registered NIDs.
*   `capacity`: Maximum size of the table.

### Table Operations

| Function | Purpose |
| :--- | :--- |
| `ps3_nid_table_init` | Initializes a table structure with a provided storage buffer [include/ps3emu/nid.h:183-188](). |
| `ps3_nid_table_add` | Appends a new NID mapping to the table [include/ps3emu/nid.h:190-198](). |
| `ps3_nid_table_find` | Performs a linear scan to find an entry matching a specific NID [include/ps3emu/nid.h:200-207](). |

**Sources:** [include/ps3emu/nid.h:171-207](), [docs/NID_SYSTEM.md:183-216]()

---

## Runtime Resolution Flow

In recompiled code, imports are resolved by searching through the NID tables of all registered and loaded modules.

### NID Resolution Logic
The function `ps3_resolve_func_nid` iterates through the global module registry. For each module marked as `loaded`, it calls `ps3_nid_table_find`. If a match is found, the HLE function pointer is returned [docs/NID_SYSTEM.md:165-174]().

### Code Entity Space Bridge: NID Resolution
This diagram illustrates how a NID from recompiled code is resolved to a native C function pointer via the module registry.

```mermaid
graph TD
    subgraph "Recompiled Code Space"
        [Call_Site] --> |"NID (0x718BF5F8)"| [nid_dispatch]
    end

    subgraph "NID Resolution Logic"
        [nid_dispatch] --> [ps3_resolve_func_nid]
        [ps3_resolve_func_nid] --> [g_ps3_module_registry]
        [g_ps3_module_registry] --> |"Iterate"| [ps3_module]
        [ps3_module] --> [ps3_nid_table_find]
    end

    subgraph "Data Structures (include/ps3emu/nid.h)"
        [ps3_nid_table_find] --> [ps3_nid_table]
        [ps3_nid_table] --> [ps3_nid_entry]
        [ps3_nid_entry] --> |"Return handler"| [HLE_Implementation]
    end

    subgraph "HLE Space (libs/)"
        [HLE_Implementation] --> [cellFsOpen_native]
    end
```
**Sources:** [include/ps3emu/nid.h:200-207](), [docs/NID_SYSTEM.md:130-174]()

---

## Import Handling and Dispatch

When the recompiler encounters a call to an external library function, it generates a bridge. While many calls are resolved statically during recompilation, the runtime supports dynamic dispatch via `nid_dispatch`.

### System Logic Bridge: Import Linking
This diagram maps the natural language concept of "Linking" to the specific code entities involved in the process.

```mermaid
graph LR
    subgraph "Natural Language: Linking"
        [Import_Stub] -- "Look up by" --> [ID_Value]
        [ID_Value] -- "Match to" --> [Export_Table]
        [Export_Table] -- "Execute" --> [Native_Code]
    end

    subgraph "Code Entity Space"
        [Import_Stub] <--> [ppu_context]
        [ID_Value] <--> [NID_uint32]
        [Export_Table] <--> [ps3_nid_table]
        [Native_Code] <--> [HLE_handler]
    end

    [ppu_context] -.-> |"arg in r11"| [NID_uint32]
    [NID_uint32] -.-> |"ps3_nid_table_find"| [ps3_nid_table]
    [ps3_nid_table] -.-> |"entry->handler"| [HLE_handler]
```

### Static vs. Dynamic Resolution
1.  **Static Resolution**: During the `ppu_lifter.py` phase, the `elf_parser.py` provides a mapping of NIDs to function names. The lifter replaces the NID call with a direct call to the HLE function name [docs/NID_SYSTEM.md:119-125]().
2.  **Dynamic Resolution**: If a call is made to a NID that wasn't resolved at compile-time, the `nid_dispatch` bridge is used. This bridge logs a warning and returns `CELL_ENOSYS` (Function not implemented) if the NID cannot be found in the runtime module registry [docs/NID_SYSTEM.md:124-125]().

**Sources:** [docs/NID_SYSTEM.md:91-125](), [docs/SYSCALLS.md:62-73]()

---

# Page: Module Registration Framework

# Module Registration Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/guest_call.h](include/ps3emu/guest_call.h)
- [libs/system/cellSysmodule.c](libs/system/cellSysmodule.c)
- [libs/system/cellSysutil.c](libs/system/cellSysutil.c)
- [libs/system/cellSysutil.h](libs/system/cellSysutil.h)

</details>



The **Module Registration Framework** is the system responsible for resolving PS3 function imports at runtime. It bridges the gap between recompiled PowerPC code, which identifies external functions via **NIDs (Name IDentifiers)**, and the High-Level Emulation (HLE) implementations provided by the host runtime.

## Overview

In the PS3 OS, modules (PRX files) export functions identified by a 32-bit NID rather than a string name [docs/NID_SYSTEM.md:21-24](). The framework maintains a global registry of these modules and their exported functions, allowing the recompiled game to resolve a NID into a host function pointer [docs/NID_SYSTEM.md:132-159]().

### Key Components

*   **`ps3_module`**: A structure representing a single HLE library (e.g., `cellFs`, `cellPad`) [docs/NID_SYSTEM.md:231-236]().
*   **`ps3_module_registry`**: A global collection of all available HLE modules [docs/NID_SYSTEM.md:167-172]().
*   **`ps3_nid_table`**: A lookup table within each module mapping NIDs to human-readable names and HLE handler functions [docs/NID_SYSTEM.md:194-198]().
*   **`g_ps3_guest_caller`**: A function pointer hook used by HLE modules to invoke callbacks back into the recompiled guest code [include/ps3emu/guest_call.h:39-46]().

## Data Structures and Implementation

### Module and NID Table
The core of the framework relies on static allocation for performance and simplicity. Each module is initialized with a fixed capacity for functions and variables.

| Structure | Purpose | Source |
| :--- | :--- | :--- |
| `ps3_nid_entry` | Maps a `uint32_t` NID to a `void*` handler and a string `name`. | [docs/NID_SYSTEM.md:188-192]() |
| `ps3_nid_table` | An array of `ps3_nid_entry` with `count` and `capacity`. | [docs/NID_SYSTEM.md:194-198]() |
| `ps3_module` | Contains the module name, NID tables, and a `loaded` state flag. | [docs/NID_SYSTEM.md:231-236]() |

### Resolution Logic
When recompiled code needs to call an external function, it invokes `ps3_resolve_func_nid`. This function performs a linear scan across all **loaded** modules to find the corresponding handler [docs/NID_SYSTEM.md:165-175]().

**NID Resolution Data Flow**
```mermaid
graph TD
    subgraph "Recompiled Code Space"
        A["Call Import (NID)"]
    end

    subgraph "Module Framework"
        B["ps3_resolve_func_nid(nid)"]
        C["g_ps3_module_registry"]
        D["ps3_module (cellFs)"]
        E["ps3_module (cellPad)"]
        F["ps3_nid_table_find()"]
    end

    subgraph "HLE Implementation"
        G["HLE Handler Function"]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
```
Sources: [docs/NID_SYSTEM.md:132-175]()

## Module Lifecycle and Registration

Modules are typically defined using macros that automate the population of the NID tables. A module is considered "available" once registered, but its functions are only resolvable if the module's `loaded` flag is set [docs/NID_SYSTEM.md:169-170]().

### cellSysmodule Integration
The `cellSysmodule` HLE implementation tracks the loading state of system libraries. When a game calls `cellSysmoduleLoadModule(id)`, the runtime updates its internal state to reflect that the module is now active [libs/system/cellSysmodule.c:63-76]().

### Registration Macros
*   **`DECLARE_PS3_MODULE(name)`**: Defines the static storage for a module's metadata and NID tables.
*   **`REGISTER_FUNC(module, name, handler)`**: Computes the NID for `name` using the SHA-1 algorithm and adds the `handler` to the module's function table [docs/NID_SYSTEM.md:69-84]().
*   **`REGISTER_FNID(module, nid, name, handler)`**: Directly registers a function with a pre-computed NID.

## Guest Callback Dispatch

HLE modules often need to trigger events in the guest (e.g., `cellSysutil` notifying the game that the XMB menu opened). Since HLE code is host-native and guest code is recompiled PowerPC, a specialized bridge is required.

### The Guest Caller Hook
The `g_ps3_guest_caller` is a global function pointer [include/ps3emu/guest_call.h:46](). At startup, the recompiled game project installs its dispatcher into this hook.

**Guest Callback Flow (cellSysutil)**
1.  **Registration**: The game calls `cellSysutilRegisterCallback`, passing a guest address (OPD) [libs/system/cellSysutil.c:80-107]().
2.  **Event Queueing**: The host side calls `cellSysutilQueueEvent` [libs/system/cellSysutil.c:55-66]().
3.  **Polling**: The game calls `cellSysutilCheckCallback` [libs/system/cellSysutil.c:123-151]().
4.  **Dispatch**: The HLE implementation invokes `g_ps3_guest_caller`, which sets up the PPU context and executes the recompiled guest function [libs/system/cellSysutil.c:142-149]().

**Guest Call Entity Mapping**
```mermaid
graph LR
    subgraph "libs/system/cellSysutil.c"
        CB_SLOT["SysutilCallbackSlot"]
        CHECK_CB["cellSysutilCheckCallback"]
    end

    subgraph "include/ps3emu/guest_call.h"
        HOOK["g_ps3_guest_caller"]
        INVOKE["ps3_invoke_guest"]
    end

    subgraph "Recompiled Project"
        DISPATCH["Guest Dispatcher (Host C)"]
        GUEST_FN["Recompiled PPC Function"]
    end

    CB_SLOT -- "stores guest_opd" --> CHECK_CB
    CHECK_CB -- "calls" --> HOOK
    HOOK -- "points to" --> DISPATCH
    DISPATCH -- "executes" --> GUEST_FN
    INVOKE -- "wrapper for" --> HOOK
```
Sources: [libs/system/cellSysutil.c:22-33](), [libs/system/cellSysutil.c:123-151](), [include/ps3emu/guest_call.h:39-54]()

## NID Computation Algorithm
The framework computes NIDs by taking the first 4 bytes of a SHA-1 hash of the function name concatenated with a specific salt/suffix [docs/NID_SYSTEM.md:41-44]().

*   **Suffix**: `\x67\x59\x65\x99` [docs/NID_SYSTEM.md:52]()
*   **Logic**:
    1.  `SHA1_Init`
    2.  `SHA1_Update(name)`
    3.  `SHA1_Update(suffix)`
    4.  `SHA1_Final` -> Extract first 32 bits [docs/NID_SYSTEM.md:70-84]().

Sources: [docs/NID_SYSTEM.md:41-84](), [include/ps3emu/guest_call.h:1-61](), [libs/system/cellSysmodule.c:1-105](), [libs/system/cellSysutil.c:1-151]()

---

# Page: HLE Library Modules

# HLE Library Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/MODULES_REFERENCE.md](docs/MODULES_REFERENCE.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)

</details>



The `libs/` directory contains the High-Level Emulation (HLE) implementations of PlayStation 3 system modules. Instead of executing original Sony binary code, **ps3recomp** replaces these libraries with native C implementations that map guest requests to host OS services (e.g., mapping `cellAudio` to WASAPI/SDL2 or `cellFs` to the local filesystem) [README.md:12-14]().

This architecture allows recompiled games to achieve native performance by eliminating the overhead of emulating complex system hardware and proprietary OS layers [README.md:29-32]().

### HLE Philosophy and Design

Every HLE module in `libs/` follows a consistent structural pattern to ensure compatibility with the recompiled PowerPC code [docs/MODULES_REFERENCE.md:28-36]():

1.  **Static Allocation**: Internal tables and state tracking use fixed-size arrays rather than dynamic allocation to match PS3 hardware constraints [docs/MODULES_REFERENCE.md:87-87]().
2.  **Big-Endian Awareness**: Since the PS3 is a big-endian system, HLE modules must manually swap bytes when reading from or writing to guest memory structures [docs/FAQ.md:140-142]().
3.  **Platform Abstraction**: Modules use `#ifdef` blocks to provide native backends for Windows (Win32/MSVC) and Linux/macOS (POSIX/SDL2) [docs/MODULES_REFERENCE.md:88-89]().
4.  **NID Registration**: Functions are registered using their **Name ID (NID)**, a 32-bit SHA-1 hash that the PS3 uses for dynamic linking [docs/FAQ.md:69-77]().

### Module Organization

The library is organized into functional categories, each residing in its own subdirectory within `libs/` [README.md:89-100]().

#### System and Process Modules
These modules provide the foundational "standard library" for the PS3 environment, including thread management, memory allocation, and system utility callbacks.
*   **Key Files**: `libs/system/sysPrxForUser.c`, `libs/system/cellSysutil.c`, `libs/system/cellSysmodule.c`.
*   For details, see [System and Process Modules](#5.1).

#### Graphics: RSX and cellGcm
Implements the GCM (Graphics Command Management) layer and the RSX command processor. This handles the interface between the game's command buffers and the host rendering backend.
*   **Key Files**: `libs/video/cellGcmSys.c`, `libs/video/rsx_commands.c`, `libs/video/rsx_d3d12_backend.c`.
*   For details, see [Graphics: RSX and cellGcm](#5.2).

#### Audio and Input Modules
Handles gamepad, keyboard, and mouse input mapping, along with the multi-port audio mixing system.
*   **Key Files**: `libs/audio/cellAudio.c`, `libs/input/cellPad.c`.
*   For details, see [Audio and Input Modules](#5.3).

#### Filesystem and Network Modules
Provides PS3-to-host path translation for file I/O and a socket-based networking stack for HTTP/HTTPS and BSD socket operations.
*   **Key Files**: `libs/filesystem/cellFs.c`, `libs/network/sysNet.c`, `libs/network/cellHttp.c`.
*   For details, see [Filesystem and Network Modules](#5.4).

#### SPURS and Synchronization Modules
Manages the **SPU Runtime System (SPURS)**, which coordinates workloads across the Cell's SPU cores, and provides synchronization primitives (mutexes, semaphores) mapped to host equivalents.
*   **Key Files**: `libs/spurs/cellSpurs.c`, `libs/sync/cellSync2.c`.
*   For details, see [SPURS and Synchronization Modules](#5.5).

#### Codec, Font, and Miscellaneous Modules
Includes image decoders (JPEG/PNG/GIF), media demuxers, font rendering via FreeType, and various peripheral stubs.
*   **Key Files**: `libs/codec/cellPngDec.c`, `libs/font/cellFontFT.c`, `libs/misc/cellImeJp.c`.
*   For details, see [Codec, Font, and Miscellaneous Modules](#5.6).

### HLE Bridge Architecture

The following diagram illustrates how a recompiled function call travels from the guest PowerPC context into a native HLE module implementation.

**Guest-to-Host Call Flow**
```mermaid
graph TD
    subgraph "Guest Space (PowerPC)"
        A["Recompiled Function"] -- "Branch to NID Stub" --> B["nid_dispatch()"]
    end

    subgraph "Module Registry"
        B -- "Lookup NID" --> C["ps3_module_registry"]
        C -- "Invoke Bridge" --> D["Bridge Function (bridge_cellFoo)"]
    end

    subgraph "HLE Library (libs/)"
        D -- "Extract GPRs" --> E["cellFooImplementation()"]
        E -- "vm_write" --> F["Guest Memory"]
        E -- "Return CELL_OK" --> D
    end

    D -- "Set GPR3 (Return Code)" --> A
```
Sources: [include/ps3emu/module.h:1-20](), [docs/CUSTOM_MODULES.md:170-182](), [docs/FAQ.md:47-54]()

### Library Categories to Code Entities

This table maps the conceptual HLE categories to their primary implementation files and the core data structures used to maintain state.

| Category | Primary File | Core State / Structs |
| :--- | :--- | :--- |
| **Core System** | `sysPrxForUser.c` | `sys_lwmutex_t`, `sys_lwcond_t` [docs/MODULES_REFERENCE.md:104-112]() |
| **Graphics** | `cellGcmSys.c` | `CellGcmConfig`, `CellGcmContextData` [docs/MODULE_STATUS.md:48-48]() |
| **Filesystem** | `cellFs.c` | `CellFsStat`, `CellFsDirent` [docs/MODULES_REFERENCE.md:184-191]() |
| **Audio** | `cellAudio.c` | `CellAudioPortConfig` [docs/MODULE_STATUS.md:57-57]() |
| **SPURS** | `cellSpurs.c` | `CellSpurs`, `CellSpursWorkArea` [README.md:96-96]() |

**Module Entity Mapping**
```mermaid
graph LR
    subgraph "libs/system/"
        SYS["sysPrxForUser.c"] --> LWM["lwmutex_pool"]
        SYS --> THR["sys_ppu_thread_manager"]
    end

    subgraph "libs/video/"
        GCM["cellGcmSys.c"] --> CMD["rsx_commands.c"]
        CMD --> BKD["rsx_d3d12_backend.c"]
    end

    subgraph "libs/filesystem/"
        FS["cellFs.c"] --> PTH["path_mapping_table"]
    end

    subgraph "libs/audio/"
        AUD["cellAudio.c"] --> MIX["audio_mixing_thread"]
    end
```
Sources: [docs/MODULE_STATUS.md:11-60](), [docs/MODULES_REFERENCE.md:95-200](), [README.md:89-100]()

---

# Page: System and Process Modules

# System and Process Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ps3emu/guest_call.h](include/ps3emu/guest_call.h)
- [libs/network/cellNet.c](libs/network/cellNet.c)
- [libs/system/cellGame.c](libs/system/cellGame.c)
- [libs/system/cellGame.h](libs/system/cellGame.h)
- [libs/system/cellSaveData.c](libs/system/cellSaveData.c)
- [libs/system/cellSaveData.h](libs/system/cellSaveData.h)
- [libs/system/cellSysmodule.c](libs/system/cellSysmodule.c)
- [libs/system/cellSysutil.c](libs/system/cellSysutil.c)
- [libs/system/cellSysutil.h](libs/system/cellSysutil.h)
- [libs/system/sysPrxForUser.c](libs/system/sysPrxForUser.c)
- [libs/system/sysPrxForUser.h](libs/system/sysPrxForUser.h)

</details>



The System and Process Modules provide the foundational High-Level Emulation (HLE) for the PS3's core runtime environment. These modules bridge the recompiled guest code to host OS primitives for threading, synchronization, memory management, and system-level utilities like save data and module tracking.

## Core Runtime: sysPrxForUser

`sysPrxForUser.c` implements the primary PRX (PlayStation Relocatable Executable) runtime. It provides lightweight synchronization primitives and thread management backed by host-native implementations.

### Threading and Synchronization
*   **Lightweight Mutexes (lwmutex):** Implemented using `CRITICAL_SECTION` on Windows and `pthread_mutex_t` on Posix [libs/system/sysPrxForUser.c:30-41](). The implementation supports recursive locking via the `SYS_SYNC_RECURSIVE` attribute [libs/system/sysPrxForUser.c:261-262]().
*   **Lightweight Condition Variables (lwcond):** Built upon host condition variables (`CONDITION_VARIABLE` or `pthread_cond_t`) and associated with an `lwmutex` [libs/system/sysPrxForUser.c:65-76]().
*   **Thread Management:** While `sys_ppu_thread_create` and related functions are declared here [libs/system/sysPrxForUser.h:74-85](), the core logic is shared with the LV2 syscall layer in `runtime/syscalls/sys_ppu_thread.c` [libs/system/sysPrxForUser.c:133-137]().

### Process and Memory
*   **Process Control:** Provides `sys_process_exit` which terminates the host process [libs/system/sysPrxForUser.c:143-147]().
*   **Heap Management:** Implements a tracked heap system via `sys_heap_create_heap`, allowing guest code to allocate memory through standard `malloc` with a guest-side handle [libs/system/sysPrxForUser.c:120-129]().
*   **Standard Library Overrides:** Includes HLE versions of `printf`, `memcpy`, `strlen`, and other string/memory functions to ensure guest calls are handled safely within the recompiled environment [libs/system/sysPrxForUser.c:171-242]().

**Sources:** [libs/system/sysPrxForUser.c:1-242](), [libs/system/sysPrxForUser.h:1-181]()

## System Utilities: cellSysutil

`cellSysutil.c` manages system-level parameters and asynchronous event notifications.

### Callback Mechanism
The PS3 OS delivers events (e.g., XMB menu opening, exit requests) via a callback system.
1.  **Registration:** The game registers a guest function pointer (OPD address) via `cellSysutilRegisterCallback` [libs/system/cellSysutil.c:80-107]().
2.  **Queueing:** The host side can inject events into the `s_event_queue` using `cellSysutilQueueEvent` [libs/system/cellSysutil.c:55-66]().
3.  **Polling:** The game calls `cellSysutilCheckCallback` periodically [libs/system/cellSysutil.c:123-151](). This function drains the queue and uses the `g_ps3_guest_caller` hook to invoke the guest callback [libs/system/cellSysutil.c:142-148]().

### System Parameters
`cellSysutilGetSystemParamInt` returns hardcoded or configured values for system state, such as language (`CELL_SYSUTIL_LANG_ENGLISH_US`), button assignments, and parental levels [libs/system/cellSysutil.c:153-198]().

### Entity Mapping: System Utilities
The following diagram illustrates how the `cellSysutil` HLE bridges host events to the guest recompiled code.

Title: cellSysutil Callback Data Flow
```mermaid
graph TD
    subgraph "Host Space"
        A["cellSysutilQueueEvent()"] -- "status/param" --> B["s_event_queue"]
    end

    subgraph "Code Entity Space (libs/system/cellSysutil.c)"
        B -- "poll" --> C["cellSysutilCheckCallback()"]
        D["s_callbacks[slot]"] -- "guest_opd" --> C
        C -- "invoke" --> E["g_ps3_guest_caller"]
    end

    subgraph "Guest Space (Recompiled)"
        E -- "R3=status, R4=param" --> F["Guest Callback Function"]
    end
```
**Sources:** [libs/system/cellSysutil.c:22-151](), [libs/system/cellSysutil.h:70-112](), [include/ps3emu/guest_call.h:39-46]()

## Save Data Management: cellSaveData

`cellSaveData.c` implements a complex, callback-driven flow for managing game saves. It uses a dedicated guest memory scratch region at `SAVEDATA_SCRATCH_BASE` (0x024E0000) to marshal data between the host and guest [libs/system/cellSaveData.c:101-104]().

### Marshaling and Dispatch
Because save data functions like `cellSaveDataListLoad2` rely on guest-provided callbacks, the HLE implementation must:
1.  **Allocate Scratch:** Use `scratch_alloc` to create guest-visible structures like `CellSaveDataCBResult` [libs/system/cellSaveData.c:108-119]().
2.  **Marshal Data:** Write host state into guest memory using big-endian writers like `marshal_statget_init` [libs/system/cellSaveData.c:152-172]().
3.  **Invoke Guest:** Use `dispatch_func_stat` (calling `g_ps3_guest_caller`) to execute the game's logic [libs/system/cellSaveData.c:177-203]().

### Implementation Logic: Save Data Flow
Title: cellSaveData Callback Marshalling
```mermaid
graph TD
    subgraph "Host implementation (cellSaveData.c)"
        A["cellSaveDataListLoad2"] --> B["scratch_alloc()"]
        B --> C["marshal_statget_init()"]
        C --> D["dispatch_func_stat()"]
        D --> E["marshal_cbresult_read_result()"]
    end

    subgraph "Guest Memory (VM)"
        F["SAVEDATA_SCRATCH_BASE"]
        C -- "write BE" --> F
        E -- "read BE" --> F
    end

    subgraph "Guest Execution"
        D -- "g_ps3_guest_caller" --> G["Game funcStat Callback"]
        G -- "update result" --> F
    end
```
**Sources:** [libs/system/cellSaveData.c:82-120](), [libs/system/cellSaveData.c:177-203](), [libs/system/cellSaveData.h:101-185]()

## Module and Game Management

### cellSysmodule
`cellSysmodule.c` tracks the loading and unloading of system modules. It maintains an internal array `s_module_loaded` [libs/system/cellSysmodule.c:13]().
*   **cellSysmoduleLoadModule:** Marks a module ID as loaded. Many games treat a "duplicated" load as a success, so the HLE returns `CELL_OK` if already loaded [libs/system/cellSysmodule.c:63-76]().
*   **cellSysmoduleIsLoaded:** Checks the `s_module_loaded` state for a specific ID [libs/system/cellSysmodule.c:95-104]().

### cellGame
`cellGame.c` provides access to `PARAM.SFO` metadata and content paths.
*   **Boot Check:** `cellGameBootCheck` initializes paths for `USRDIR` and content based on the Title ID [libs/system/cellGame.c:103-142]().
*   **Parameter Access:** `cellGameGetParamInt` and `cellGameGetParamString` return metadata like the App Version and Title Name [libs/system/cellGame.c:188-246]().
*   **Path Mapping:** `cellGameContentPermit` translates host paths into guest-visible PS3 paths (e.g., `/dev_hdd0/game/{TITLE_ID}`) [libs/system/cellGame.c:144-164]().

**Sources:** [libs/system/cellSysmodule.c:12-104](), [libs/system/cellGame.c:31-246](), [libs/system/cellGame.h:37-52]()

---

# Page: Graphics: RSX and cellGcm

# Graphics: RSX and cellGcm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/video/cellGcmSys.c](libs/video/cellGcmSys.c)
- [libs/video/cellGcmSys.h](libs/video/cellGcmSys.h)
- [libs/video/cellResc.c](libs/video/cellResc.c)
- [libs/video/rsx_commands.c](libs/video/rsx_commands.c)
- [libs/video/rsx_commands.h](libs/video/rsx_commands.h)
- [libs/video/rsx_d3d12_backend.c](libs/video/rsx_d3d12_backend.c)
- [libs/video/rsx_d3d12_backend.h](libs/video/rsx_d3d12_backend.h)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)
- [libs/video/rsx_null_backend.c](libs/video/rsx_null_backend.c)
- [libs/video/rsx_null_backend.h](libs/video/rsx_null_backend.h)
- [libs/video/rsx_primitives.h](libs/video/rsx_primitives.h)
- [libs/video/rsx_texture_formats.h](libs/video/rsx_texture_formats.h)
- [libs/video/rsx_vertex_formats.h](libs/video/rsx_vertex_formats.h)

</details>



The PS3 graphics stack in `ps3recomp` is a multi-layered translation system that converts Sony's **cellGcm** (Graphics Command Management) API and the **RSX** (Reality Synthesizer) hardware methods into modern host graphics APIs. The implementation bridges the gap between the guest's NV47-class GPU state and the host's D3D12 or Null backends.

## Architecture Overview

The graphics pipeline is divided into three distinct layers to separate SDK-level HLE, hardware-level command parsing, and platform-specific rendering.

### Graphics System Layers
1.  **cellGcmSys HLE (`cellGcmSys.c`)**: Implements the PS3 SDK interface. It manages high-level resources like display buffers, IO memory mapping (GART), and synchronization primitives (labels/reports).
2.  **RSX Command Processor (`rsx_commands.c`)**: A hardware-level parser that intercepts the NV47xx FIFO command buffer. It maintains a shadow `rsx_state` and tracks "dirty" state changes.
3.  **Graphics Backend (`rsx_d3d12_backend.c`)**: Translates the shadow `rsx_state` into native API calls. It handles vertex/index buffer uploads, pipeline state creation, and frame presentation.

### Data Flow and Entity Mapping
The following diagram illustrates how guest commands flow through the recompiled system into the host GPU.

**Title: RSX Command Flow and Code Entities**
```mermaid
graph TD
    subgraph "Guest Space (Recompiled PPU)"
        A["Game Code"] -- "Writes NV47xx Methods" --> B["Command Buffer (Guest RAM)"]
        A -- "Calls HLE" --> C["cellGcmSys.c"]
    end

    subgraph "HLE Layer"
        C -- "Updates" --> D["CellGcmControl (put/get/ref)"]
        C -- "Manages" --> E["IoMapping Table"]
    end

    subgraph "RSX Processor (libs/video/)"
        F["rsx_process_command_buffer"] -- "Parses" --> B
        F -- "Updates" --> G["rsx_state struct"]
        G -- "Sets" --> H["Dirty Flags (surface_dirty, etc)"]
    end

    subgraph "Backend Layer"
        I["rsx_d3d12_backend.c"] -- "Reads" --> G
        I -- "Dispatches" --> J["D3D12 Graphics Command List"]
        K["rsx_null_backend.c"] -- "Stubs" --> G
    end

    B -.-> F
    H -.-> I
```
Sources: [libs/video/rsx_commands.h:12-16](), [docs/RSX_GRAPHICS.md:9-41](), [libs/video/cellGcmSys.c:59-145]()

---

## 1. cellGcmSys: SDK Interface and State Management

`cellGcmSys.c` provides the High-Level Emulation (HLE) of the `cellGcm` library. It does not perform rendering but tracks the environment the RSX operates in.

### Key Responsibilities
*   **Memory Mapping**: RSX uses "offsets" rather than effective addresses. `cellGcmMapMainMemory` [libs/video/cellGcmSys.c:265-285]() and `cellGcmAddressToOffset` [libs/video/cellGcmSys.c:338-358]() manage the translation between Guest EA and RSX IO offsets using `s_io_address_table` and `s_ea_address_table`.
*   **Display Management**: Tracks registered framebuffers via `CellGcmDisplayInfo` [libs/video/cellGcmSys.h:105-110]().
*   **Synchronization**: Manages "Labels" (4-byte values in guest RAM) and "Reports" (16-byte timestamp/value pairs). These must be stored in guest-accessible memory so the recompiled PPU can poll them [docs/RSX_GRAPHICS.md:75-79]().
*   **Control Registers**: Provides the `CellGcmControl` structure containing `put`, `get`, and `ref` registers [libs/video/cellGcmSys.h:87-91](). The game writes to `put` to signal new commands are ready.

### Memory Layout Entity Mapping
**Title: GCM Memory and Address Translation**
```mermaid
classDiagram
    class CellGcmConfig {
        +u32 localAddress
        +u32 ioAddress
        +u32 localSize
        +u32 ioSize
    }
    class CellGcmOffsetTable {
        +u16* ioAddress
        +u16* eaAddress
    }
    class IoMapping {
        +u32 ea
        +u32 io
        +u32 size
        +int active
    }
    CellGcmOffsetTable --|> IoMapping : "populated by populate_offset_table"
    CellGcmConfig --* CellGcmOffsetTable : "defines ranges"
```
Sources: [libs/video/cellGcmSys.h:112-126](), [libs/video/cellGcmSys.c:152-167]()

---

## 2. RSX Command Processor

The processor [libs/video/rsx_commands.c]() implements a software version of the NV47xx FIFO.

### Command Parsing
Commands are 32-bit headers [libs/video/rsx_commands.c:7-15]():
*   **Type 0 (Increasing)**: Sets a range of methods (e.g., `method`, `method+4`).
*   **Type 2 (Non-increasing)**: Sets the same method multiple times.
*   **Type 1/3**: Handle jumps and subroutine calls within the command buffer.

### The `rsx_state` Structure
This structure [libs/video/rsx_commands.h:175-225]() is the "Source of Truth" for the GPU. It caches every register value, including:
*   **Render Targets**: `surface_color_offset`, `surface_zeta_offset`, and `surface_format` [libs/video/rsx_commands.h:177-182]().
*   **Textures**: An array of 16 `rsx_texture_state` objects [libs/video/rsx_commands.h:154-164]().
*   **Vertex Attributes**: 16 `rsx_vertex_attrib` definitions (stride, offset, format) [libs/video/rsx_commands.h:166-173]().

When a method like `NV4097_SET_SURFACE_FORMAT` is processed, the processor updates `state->surface_format` and sets `state->surface_dirty = 1` [libs/video/rsx_commands.c:98-101]().

Sources: [libs/video/rsx_commands.c:7-15](), [libs/video/rsx_commands.h:175-225](), [docs/RSX_GRAPHICS.md:111-130]()

---

## 3. D3D12 Rendering Backend

The D3D12 backend [libs/video/rsx_d3d12_backend.c]() translates the abstract `rsx_state` into Windows-native rendering commands.

### Resource Management
*   **Vertex Buffers**: Uses a persistently mapped upload heap `vb_mapped` [libs/video/rsx_d3d12_backend.c:95-99]().
*   **Pipeline States (PSO)**: Maintains multiple PSOs for different topologies (triangles, lines, points) [libs/video/rsx_d3d12_backend.c:85-89]().
*   **Shaders**: Uses built-in HLSL shaders defined in `rsx_d3d12_shaders.h` for basic rendering [libs/video/rsx_d3d12_shaders.h:25-103]().

### Format and Primitive Mapping
Because RSX and D3D12 have different hardware definitions, the system uses static mapping helpers:
*   **Texture Formats**: `rsx_to_dxgi_texture_format` maps `RSX_TEXTURE_A8R8G8B8` to `DXGI_FORMAT_B8G8R8A8_UNORM` [libs/video/rsx_texture_formats.h:104-128]().
*   **Vertex Formats**: `rsx_to_dxgi_format` handles conversion of RSX types (Float, Half-Float, Unsigned Byte) to DXGI equivalents [libs/video/rsx_vertex_formats.h:69-110]().
*   **Primitives**: RSX supports "Triangle Fans" and "Quads," which D3D12 does not. `rsx_primitives.h` provides conversion functions like `rsx_convert_triangle_fan` to expand these into triangle lists [libs/video/rsx_primitives.h:58-72]().

Sources: [libs/video/rsx_d3d12_backend.c:62-120](), [libs/video/rsx_texture_formats.h:104-128](), [libs/video/rsx_primitives.h:28-53]()

---

## 4. Resolution Scaling (cellResc)

The `cellResc.c` module [libs/video/cellResc.c]() stubs the PS3's resolution scaling hardware. 
*   **Buffer Tracking**: It tracks internal color buffers via `cellRescSetSrc` [libs/video/cellResc.c:126-138]().
*   **Aspect Ratio**: `cellRescAdjustAspectRatio` [libs/video/cellResc.c:254-263]() allows games to request 4:3 or 16:9 adjustments, though the actual scaling is deferred to the host backend.
*   **Flip Simulation**: `cellRescGetFlipStatus` [libs/video/cellResc.c:214-227]() automatically completes pending flips to prevent games from stalling when using the `null` backend.

Sources: [libs/video/cellResc.c:34-55](), [libs/video/cellResc.c:214-227](), [docs/RSX_GRAPHICS.md:39]()

---

# Page: Audio and Input Modules

# Audio and Input Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [docs/GAME_PORTING_GUIDE.md](docs/GAME_PORTING_GUIDE.md)
- [libs/audio/cellAudio.c](libs/audio/cellAudio.c)
- [libs/audio/cellAudio.h](libs/audio/cellAudio.h)
- [libs/audio/cellMic.c](libs/audio/cellMic.c)
- [libs/audio/cellMic.h](libs/audio/cellMic.h)
- [libs/audio/cellVoice.c](libs/audio/cellVoice.c)
- [libs/audio/cellVoice.h](libs/audio/cellVoice.h)
- [libs/filesystem/cellFs.c](libs/filesystem/cellFs.c)
- [libs/filesystem/cellFs.h](libs/filesystem/cellFs.h)
- [libs/filesystem/cellFsUtility.c](libs/filesystem/cellFsUtility.c)
- [libs/filesystem/cellFsUtility.h](libs/filesystem/cellFsUtility.h)
- [libs/input/cellPad.c](libs/input/cellPad.c)
- [libs/input/cellPad.h](libs/input/cellPad.h)
- [runtime/syscalls/lv2_syscall_table.h](runtime/syscalls/lv2_syscall_table.h)

</details>



The Audio and Input modules in `ps3recomp` provide High-Level Emulation (HLE) of the PlayStation 3's multimedia and peripheral subsystems. These modules bridge the guest application's requests for audio playback and controller input to host-side APIs like **WASAPI**, **XInput**, and **SDL2**.

## 1. Audio Module (`cellAudio`)

The `cellAudio` module implements the PS3's multi-port audio system. It manages audio port allocation, mixing, and real-time output via a dedicated background thread.

### Implementation Details
The system uses a producer-consumer model where the recompiled game (the producer) writes PCM data into a guest-visible buffer, and the `ps3recomp` mixing thread (the consumer) reads, mixes, and submits this data to the host hardware.

*   **Port Management**: Supports up to `CELL_AUDIO_PORT_MAX` (8) concurrent ports [libs/audio/cellAudio.h:22-22](). Each port can be configured for 2 or 8 channels [libs/audio/cellAudio.h:29-30]().
*   **Mixing Thread**: A background thread (`s_mix_thread`) runs at a period of ~5.333ms (`CELL_AUDIO_PERIOD_US`) [libs/audio/cellAudio.h:44-44](). It iterates through all active `AudioPortSlot` entries, converts the data to floating-point stereo, and mixes them into `s_mix_buffer` [libs/audio/cellAudio.c:128-134]().
*   **Backends**:
    *   **WASAPI**: Default on Windows. Uses `IAudioClient` and `IAudioRenderClient` for low-latency output [libs/audio/cellAudio.c:199-203]().
    *   **SDL2**: Used on non-Windows platforms or when `PS3RECOMP_AUDIO_USE_SDL2` is defined [libs/audio/cellAudio.c:25-34]().

### Audio Data Flow Diagram

```mermaid
graph TD
    subgraph "Guest Memory Space"
        G_BUF["Port Buffer (PCM)"]
        G_IDX["Read Index Address"]
    end

    subgraph "cellAudio.c (Host Context)"
        MIX_THREAD["Mixing Thread (s_mix_thread)"]
        SLOTS["AudioPortSlot[8]"]
        MIX_BUF["s_mix_buffer (Stereo Float)"]
    end

    subgraph "Host Audio API"
        BACKEND["WASAPI / SDL2 Backend"]
        HW["Hardware Output"]
    end

    G_BUF -.->|Read Samples| MIX_THREAD
    SLOTS -->|Track Indices| MIX_THREAD
    MIX_THREAD -->|Update| G_IDX
    MIX_THREAD -->|Mix| MIX_BUF
    MIX_BUF -->|Submit| BACKEND
    BACKEND --> HW
```
Sources: [libs/audio/cellAudio.c:105-134](), [libs/audio/cellAudio.h:51-66]()

### Key Functions
| Function | NID | Description |
| :--- | :--- | :--- |
| `cellAudioInit` | `0x0B168F92` | Initializes mutexes and starts the mixing thread [libs/audio/cellAudio.c:386-412](). |
| `cellAudioPortOpen` | `0xCD7BC431` | Allocates a port slot and configures guest-visible addresses [libs/audio/cellAudio.c:431-479](). |
| `cellAudioPortStart` | `0x04AF134E` | Marks a port as `CELL_AUDIO_STATUS_RUN` to begin mixing [libs/audio/cellAudio.c:514-526](). |
| `cellAudioSetNotifyEventQueue` | `0x74A66AF0` | Registers an event queue for audio timing notifications [libs/audio/cellAudio.c:560-575](). |

Sources: [libs/audio/cellAudio.h:72-107]()

## 2. Input Module (`cellPad`)

The `cellPad` module handles gamepad input. It translates host controller states (XInput or SDL2) into the `CellPadData` structure expected by PS3 applications.

### Data Mapping
Because the PS3 DualShock 3 controller supports pressure-sensitive buttons which modern controllers (like Xbox) lack, the implementation maps digital button states to either `0` or `255` for pressure values [libs/input/cellPad.c:157-167]().

*   **XInput Backend**: Standard on Windows. Maps `XINPUT_GAMEPAD` fields to `CELL_PAD_CTRL_*` bitmasks [libs/input/cellPad.c:127-143]().
*   **SDL2 Backend**: Used for cross-platform support. Uses `SDL_GameController` for standardized mapping [libs/input/cellPad.c:187-194]().
*   **Polling**: The `cellPad_poll` function must be called by the runtime (typically once per frame) to update the internal `s_host_state` [libs/input/cellPad.c:111-169]().

### Input Mapping Logic

```mermaid
classDiagram
    class PadHostState {
        +u16 buttons
        +u8 analog_lx
        +u8 analog_ly
        +u8 trigger_l2
        +u8 press_cross
    }
    class CellPadData {
        +s32 len
        +u16 button[64]
    }
    class Backend_XInput {
        +pad_poll_xinput()
        +pad_xinput_stick_to_u8()
    }

    Backend_XInput ..> PadHostState : Updates
    PadHostState --|> CellPadData : Translated via cellPadGetData
```
Sources: [libs/input/cellPad.c:52-72](), [libs/input/cellPad.h:124-127]()

### Key Functions
| Function | NID | Description |
| :--- | :--- | :--- |
| `cellPadInit` | `0x1CF98800` | Initializes the backend and sets maximum allowed connections [libs/input/cellPad.c:266-282](). |
| `cellPadGetData` | `0x8B72CBA1` | Copies the current `PadHostState` into the guest's `CellPadData` array [libs/input/cellPad.c:303-345](). |
| `cellPadGetInfo2` | `0x8B8013DA` | Reports connection status and capabilities for all ports [libs/input/cellPad.c:347-371](). |
| `cellPadSetActDirect` | `0xBE5C3E81` | Handles rumble (actuator) commands from the guest [libs/input/cellPad.c:395-414](). |

Sources: [libs/input/cellPad.h:154-179]()

## 3. Auxiliary Audio Modules

### cellMic and cellVoice
These modules are currently implemented as High-Level stubs to allow games to boot without crashing.

*   **cellMic**: Implements initialization and device queries but always reports that no microphone is attached (`CELL_MIC_ERROR_DEVICE_NOT_FOUND`) [libs/audio/cellMic.c:33-38]().
*   **cellVoice**: Handles the voice chat system. It allows port creation and deletion but does not process any actual voice data [libs/audio/cellVoice.h:62-82]().

Sources: [libs/audio/cellMic.c:17-31](), [libs/audio/cellVoice.h:19-25]()

---

# Page: Filesystem and Network Modules

# Filesystem and Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.local.json](.claude/settings.local.json)
- [libs/audio/cellAudio.h](libs/audio/cellAudio.h)
- [libs/filesystem/cellFs.c](libs/filesystem/cellFs.c)
- [libs/filesystem/cellFs.h](libs/filesystem/cellFs.h)
- [libs/input/cellPad.c](libs/input/cellPad.c)
- [libs/input/cellPad.h](libs/input/cellPad.h)
- [libs/network/cellNet.c](libs/network/cellNet.c)
- [libs/network/sceNpCommerce2.c](libs/network/sceNpCommerce2.c)
- [libs/network/sceNpCommerce2.h](libs/network/sceNpCommerce2.h)
- [libs/network/sysNet.c](libs/network/sysNet.c)
- [libs/network/sysNet.h](libs/network/sysNet.h)
- [libs/system/cellGame.c](libs/system/cellGame.c)
- [libs/system/cellGame.h](libs/system/cellGame.h)
- [libs/system/cellSysutilNpEula.c](libs/system/cellSysutilNpEula.c)
- [libs/system/cellSysutilNpEula.h](libs/system/cellSysutilNpEula.h)
- [runtime/syscalls/lv2_syscall_table.h](runtime/syscalls/lv2_syscall_table.h)
- [runtime/syscalls/sys_fs.c](runtime/syscalls/sys_fs.c)

</details>



This page covers the implementation of the PS3 virtual filesystem (VFS) and network stack within `ps3recomp`. These modules provide High-Level Emulation (HLE) of the `cellFs` and `sys_net` libraries by translating guest requests into host OS filesystem and socket operations.

## Filesystem Implementation

The filesystem subsystem is split into two layers: the low-level LV2 syscalls (`sys_fs`) and the higher-level `cellFs` library. Both layers utilize a path translation mechanism to map PS3-specific virtual paths (e.g., `/dev_hdd0/`) to local directories on the host machine.

### Path Translation
Path translation is managed by `sys_fs_translate_path` and `cellfs_translate_path`. It identifies PS3 prefixes and prepends a host root path (defaulting to `.`).

| PS3 Virtual Path | Host Mapping (Default) |
| :--- | :--- |
| `/dev_hdd0/` | `<root>/gamedata/dev_hdd0/` |
| `/dev_bdvd/` | `<root>/gamedata/dev_bdvd/` |
| `/dev_flash/` | `<root>/gamedata/dev_flash/` |
| `/app_home/` | `<root>/gamedata/app_home/` |
| `/dev_usb000/` | `<root>/gamedata/dev_usb/` |

**Sources:** [runtime/syscalls/sys_fs.c:60-82](), [libs/filesystem/cellFs.c:37-60](), [libs/filesystem/cellFs.c:98-135]()

### CellFs Architecture
The `cellFs` module maintains internal slot tables to track open file and directory handles, mapping guest `CellFsFd` and `CellFsDir` descriptors to host `FILE*` and `DIR*` (or `HANDLE` on Windows) objects.

**Filesystem Data Flow**
```mermaid
graph TD
    subgraph "Guest Space"
        A["cellFsOpen()"] -- "PS3 Path" --> B["cellFs.c"]
        C["cellFsRead()"] -- "CellFsFd" --> B
    end

    subgraph "HLE Layer"
        B -- "translate_path()" --> D["Host Path"]
        B -- "s_files[slot]" --> E["Host FILE*"]
    end

    subgraph "Host OS"
        D --> F["fopen() / _stat64()"]
        E --> G["fread() / fwrite()"]
    end
```
**Sources:** [libs/filesystem/cellFs.c:194-218](), [libs/filesystem/cellFs.c:107-116]()

### Key Functions
*   `cellFsOpen`: Maps PS3 flags (e.g., `CELL_FS_O_CREAT`, `CELL_FS_O_RDWR`) to host-specific `fopen` modes [libs/filesystem/cellFs.c:230-280]().
*   `cellFsStat` / `cellFsFstat`: Populates the `CellFsStat` structure by converting host `stat` results, including mode bit translation for permissions and file types [libs/filesystem/cellFs.c:146-188]().
*   `cellFsReaddir`: Provides directory enumeration. On Windows, this is implemented using `FindFirstFileA`/`FindNextFileA` [libs/filesystem/cellFs.c:548-580]().

## Network Stack

The network stack provides a BSD-compatible socket API (`sys_net`) and management utilities (`cellNet`).

### Socket Abstraction (`sysNet.c`)
The `sys_net` implementation wraps host OS sockets (Winsock2 on Windows, POSIX sockets on Linux). PS3 socket descriptors are stored in `s_sockets`, a global array of `net_socket_slot` structures [libs/network/sysNet.c:53-59]().

**Socket Entity Mapping**
```mermaid
graph LR
    subgraph "PS3 Guest API"
        S1["sys_net_bnet_socket"]
        S2["sys_net_bnet_connect"]
        S3["sys_net_bnet_send"]
    end

    subgraph "Internal State (sysNet.c)"
        SLOT["net_socket_slot"]
        FD["host_fd (SOCKET / int)"]
    end

    subgraph "Host OS API"
        H1["socket()"]
        H2["connect()"]
        H3["send()"]
    end

    S1 --> SLOT
    SLOT --> FD
    FD --> H1
    S2 --> H2
    S3 --> H3
```
**Sources:** [libs/network/sysNet.c:53-59](), [libs/network/sysNet.c:213-240]()

### Key Network Components
*   **Error Translation**: `translate_host_error` maps host-specific errors (like `WSAEWOULDBLOCK` or `EAGAIN`) to PS3-specific `SYS_NET_E*` codes [libs/network/sysNet.c:99-131]().
*   **DNS Resolver**: `cellNetResolverStartAsynDNS` implements asynchronous DNS lookups. In the current implementation, this performs a synchronous `getaddrinfo` on the host and marks the resolver slot as "done" immediately [libs/network/cellNet.c:107-142]().
*   **NP Commerce**: `sceNpCommerce2.c` provides stubs for the PlayStation Store API. Since the recompiler does not connect to PSN, functions like `sceNpCommerce2CreateSessionStart` return `SCE_NP_COMMERCE2_ERROR_SERVER_ERROR` [libs/network/sceNpCommerce2.c:54-59]().

## Game Utility and System Modules

These modules handle game-specific metadata and system-level utility checks.

### cellGame
The `cellGame` module manages `PARAM.SFO` metadata and content paths.
*   **Boot Check**: `cellGameBootCheck` initializes paths for the game's `USRDIR` and `TROPDIR` based on the Title ID [libs/system/cellGame.c:103-142]().
*   **Parameter Access**: `cellGameGetParamString` and `cellGameGetParamInt` return hardcoded or configured values for `TITLE_ID`, `VERSION`, and `PARENTAL_LEVEL` [libs/system/cellGame.c:188-246]().

### cellSysutilNpEula
This module handles the End User License Agreement check. `cellSysutilNpEulaCheck` always returns `1`, signaling to the game that the EULA has already been accepted [libs/system/cellSysutilNpEula.c:10-16]().

## Syscall Integration

The LV2 filesystem syscalls are registered in the `lv2_syscall_table.h` and dispatched via `sys_fs.c`.

| Syscall Number | Constant | Implementation |
| :--- | :--- | :--- |
| 801 | `SYS_FS_OPEN` | `sys_fs_open` |
| 802 | `SYS_FS_READ` | `sys_fs_read` |
| 803 | `SYS_FS_WRITE` | `sys_fs_write` |
| 804 | `SYS_FS_CLOSE` | `sys_fs_close` |
| 808 | `SYS_FS_STAT` | `sys_fs_stat` |

**Sources:** [runtime/syscalls/lv2_syscall_table.h:193-197](), [runtime/syscalls/sys_fs.c:93-180]()

---

# Page: SPURS and Synchronization Modules

# SPURS and Synchronization Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SPU_FALLBACK.md](docs/SPU_FALLBACK.md)
- [libs/codec/cellAdec.c](libs/codec/cellAdec.c)
- [libs/codec/cellDmux.c](libs/codec/cellDmux.c)
- [libs/codec/cellPamf.c](libs/codec/cellPamf.c)
- [libs/codec/cellVdec.c](libs/codec/cellVdec.c)
- [libs/network/cellHttp.c](libs/network/cellHttp.c)
- [libs/network/cellHttp.h](libs/network/cellHttp.h)
- [libs/spurs/cellSpurs.c](libs/spurs/cellSpurs.c)
- [libs/spurs/cellSpursJq.c](libs/spurs/cellSpursJq.c)
- [libs/sync/cellSync2.c](libs/sync/cellSync2.c)
- [tools/ppu_disasm.py](tools/ppu_disasm.py)
- [tools/ppu_lifter.py](tools/ppu_lifter.py)

</details>



This page documents the High-Level Emulation (HLE) of the Sony Processing Unit Resource Manager (SPURS) and the associated synchronization primitives. These modules bridge the PS3's SPU-centric task scheduling and multi-threaded synchronization to the host operating system's execution model.

## SPURS Core and Job Queue

The SPURS (Sony Processing Unit Resource Manager) HLE implementation provides the management API for SPU workloads. Since `ps3recomp` focuses on PPU recompilation and uses a fallback mechanism for SPU code, the SPURS layer primarily manages the lifecycle, priorities, and completion tracking of SPU tasks to satisfy PPU-side dependencies.

### Implementation Details
*   **Instance Management**: `cellSpursInitialize` and `cellSpursInitializeWithAttribute` set up the `CellSpurs` structure, defining the number of SPUs available for the instance [libs/spurs/cellSpurs.c:158-194]().
*   **Workload Tracking**: Internal structures `SpursWorkload` and `SpursTask` track the state of active jobs. The system supports up to `CELL_SPURS_MAX_WORKLOAD` (16) and `CELL_SPURS_MAX_TASK` (128) [libs/spurs/cellSpurs.c:27-51]().
*   **Job Queue (JQ)**: `cellSpursJq.c` manages asynchronous job submission. Jobs are pushed via `cellSpursJobQueuePush` [libs/spurs/cellSpursJq.c:125-154](). Because `ps3recomp` does not execute SPU ISA, jobs are often immediately marked as completed in a ring buffer (`completedIds`) to allow PPU threads waiting via `cellSpursJobQueueWait` to proceed [libs/spurs/cellSpursJq.c:47-54, 191-212]().

### SPURS Entity Mapping
The following diagram maps SPURS concepts to their internal HLE implementations.

**Diagram: SPURS Code Entity Mapping**
```mermaid
graph TD
    subgraph "Guest Space"
        G_JQ["CellSpursJobQueue"]
        G_ATTR["CellSpursAttribute"]
        G_EF["CellSpursEventFlag"]
    end

    subgraph "Code Entity Space (libs/spurs/)"
        S_CORE["cellSpurs.c"]
        S_JQ["cellSpursJq.c"]
        S_ST["JqState (struct)"]
        S_SYNC["EventFlagSync (struct)"]
    end

    G_JQ -->|"Managed by"| S_JQ
    G_ATTR -->|"Processed by"| S_CORE
    G_EF -->|"Mapped via"| S_SYNC
    S_JQ -->|"State tracked in"| S_ST
```
Sources: [libs/spurs/cellSpurs.c:27-72](), [libs/spurs/cellSpursJq.c:16-31]()

## SPU Fallback Mechanism

For games requiring actual SPU output (e.g., audio mixing, physics), `ps3recomp` uses a PPU-fallback system. This allows a host-side C function to stand in for an SPU program.

### Data Flow and Lifecycle
1.  **Registration**: Fallbacks are registered using `spu_register_ppu_fallback`, keyed by the SPU ELF entry point [docs/SPU_FALLBACK.md:26-27]().
2.  **Execution**: When the guest calls `sys_spu_thread_group_start`, the runtime checks the registry. If a fallback exists, it spawns a host thread (using `CreateThread` or `pthread_create`) [docs/SPU_FALLBACK.md:87-90]().
3.  **Local Store**: Fallbacks access a 256 KB virtual Local Store (LS) via `spu_thread_get_local_store(tid)` [docs/SPU_FALLBACK.md:33, 98-102]().
4.  **Completion**: The fallback return value is used as the SPU thread exit status, which is collected by `sys_spu_thread_group_join` [docs/SPU_FALLBACK.md:44-46]().

### SPU Fallback Data Flow
**Diagram: SPU Fallback Execution Flow**
```mermaid
sequenceDiagram
    participant PPU as Guest PPU Thread
    participant RT as Runtime (sys_spu.c)
    participant FB as Host Fallback Function
    participant LS as SPU Local Store

    PPU->>RT: sys_spu_thread_write_ls(offset, val)
    RT->>LS: Write to 256KB buffer
    PPU->>RT: sys_spu_thread_group_start()
    RT->>FB: Spawn Host Thread (spu_ppu_fallback_fn)
    activate FB
    FB->>LS: spu_thread_get_local_store()
    FB->>LS: Read/Write results
    FB-->>RT: return exit_code
    deactivate FB
    RT->>PPU: sys_spu_thread_group_join()
```
Sources: [docs/SPU_FALLBACK.md:22-46, 98-129]()

## Synchronization Primitives (cellSync2)

The `cellSync2.c` module maps PS3-specific synchronization primitives to host OS primitives. This is critical for maintaining thread safety when recompiled PPU code interacts with HLE modules.

### Primitive Mapping Table

| PS3 Primitive | Internal Structure | Host OS (Windows) | Host OS (POSIX) |
| :--- | :--- | :--- | :--- |
| `CellSync2Mutex` | `Sync2MutexInternal` | `CRITICAL_SECTION` | `pthread_mutex_t` |
| `CellSync2Cond` | `Sync2CondInternal` | `CONDITION_VARIABLE` | `pthread_cond_t` |
| `CellSync2Semaphore` | `Sync2SemInternal` | `HANDLE` (Semaphore) | `sem_t` |
| `CellSync2Queue` | `Sync2QueueInternal` | `CRITICAL_SECTION` + `CONDITION_VARIABLE` | `pthread_mutex_t` + `pthread_cond_t` |

Sources: [libs/sync/cellSync2.c:27-77]()

### Implementation Notes
*   **Opaque Buffers**: The guest provides opaque buffers for these structures. The HLE implementation uses `_Static_assert` to ensure the internal C structures do not exceed the size allocated by the PS3 SDK [libs/sync/cellSync2.c:80-87]().
*   **Timed Waits**: PS3 microsecond timeouts are converted to host-specific units (milliseconds for Windows `SleepConditionVariableCS`, `timespec` for POSIX `pthread_mutex_timedlock`) [libs/sync/cellSync2.c:146-167, 243-255]().
*   **Recursive Mutexes**: Supported via `pthread_mutexattr_settype` on POSIX or native `CRITICAL_SECTION` behavior on Windows [libs/sync/cellSync2.c:110-119]().

## Related Modules

*   **cellDaisy**: Provides HLE for the Daisy library, which is a higher-level abstraction built on top of SPURS for data flow management [libs/spurs/cellDaisy.c]().
*   **Event Flags**: SPURS event flags are managed via a side-table `s_ef_sync` that maps guest `CellSpursEventFlag` pointers to host synchronization objects, as guest memory cannot directly store host handles [libs/spurs/cellSpurs.c:54-102]().

Sources: [libs/spurs/cellSpurs.c:54-102](), [libs/sync/cellSync2.c:9-21]()

---

# Page: Codec, Font, and Miscellaneous Modules

# Codec, Font, and Miscellaneous Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/codec/cellAdec.h](libs/codec/cellAdec.h)
- [libs/codec/cellAdecAtrac3p.c](libs/codec/cellAdecAtrac3p.c)
- [libs/codec/cellAdecAtrac3p.h](libs/codec/cellAdecAtrac3p.h)
- [libs/codec/cellAdecCelp8.c](libs/codec/cellAdecCelp8.c)
- [libs/codec/cellAdecCelp8.h](libs/codec/cellAdecCelp8.h)
- [libs/codec/cellDmux.h](libs/codec/cellDmux.h)
- [libs/codec/cellGifDec.c](libs/codec/cellGifDec.c)
- [libs/codec/cellJpgDec.c](libs/codec/cellJpgDec.c)
- [libs/codec/cellJpgEnc.c](libs/codec/cellJpgEnc.c)
- [libs/codec/cellJpgEnc.h](libs/codec/cellJpgEnc.h)
- [libs/codec/cellPamf.h](libs/codec/cellPamf.h)
- [libs/codec/cellPngDec.c](libs/codec/cellPngDec.c)
- [libs/codec/cellPngEnc.c](libs/codec/cellPngEnc.c)
- [libs/codec/cellPngEnc.h](libs/codec/cellPngEnc.h)
- [libs/codec/cellSail.c](libs/codec/cellSail.c)
- [libs/codec/cellSail.h](libs/codec/cellSail.h)
- [libs/codec/cellVdec.h](libs/codec/cellVdec.h)
- [libs/codec/cellVdecDivx.c](libs/codec/cellVdecDivx.c)
- [libs/codec/cellVdecDivx.h](libs/codec/cellVdecDivx.h)
- [libs/codec/cellVpost.c](libs/codec/cellVpost.c)
- [libs/codec/cellVpost.h](libs/codec/cellVpost.h)
- [libs/codec/stb_image.h](libs/codec/stb_image.h)
- [libs/codec/stb_image_write.h](libs/codec/stb_image_write.h)
- [libs/font/cellFontFT.c](libs/font/cellFontFT.c)
- [libs/font/stb_truetype.h](libs/font/stb_truetype.h)
- [libs/hardware/cellCamera.c](libs/hardware/cellCamera.c)
- [libs/hardware/cellCamera.h](libs/hardware/cellCamera.h)
- [libs/misc/cellGameRecording.c](libs/misc/cellGameRecording.c)

</details>



This section covers the High-Level Emulation (HLE) of the PS3's media processing, typography, and peripheral hardware libraries. These modules facilitate image encoding/decoding, font rasterization, and support for specialized hardware like the PlayStation Eye.

## Image and Video Codecs

The `libs/codec/` directory provides implementations for standard image formats and stubs for complex video decoding pipelines.

### Image Decoding (PNG, JPG, GIF)
The decoding modules `cellPngDec`, `cellJpgDec`, and `cellGifDec` utilize the `stb_image` library to provide real decoding capabilities. The implementation supports loading data from both guest memory buffers and the host filesystem (translated via `cellFs`).

*   **Implementation Pattern**: `cellPngDec.c` serves as the primary translation unit, defining `STB_IMAGE_IMPLEMENTATION` [libs/codec/cellPngDec.c:24-33](). Other decoders include the header for declarations [libs/codec/cellJpgDec.c:25-34]().
*   **Memory Management**: Guest addresses provided in `CellPngDecSrc` are translated using `vm_base` to host pointers [libs/codec/cellPngDec.c:82-92]().
*   **File Access**: PS3-style paths are converted to host paths using `cellfs_translate_path` before being opened via standard C I/O [libs/codec/cellPngDec.c:98-109]().

### Image Encoding (PNG, JPG)
Encoding is handled via `stb_image_write`. These modules convert raw pixel data (often in ARGB format used by the RSX) into compressed formats.

*   **Color Space Conversion**: Since `stb_image_write` expects RGBA, the encoders perform manual swizzling if the input is `CELL_PNGENC_COLOR_SPACE_ARGB` [libs/codec/cellPngEnc.c:123-133]().
*   **Callback Mechanism**: A `PngWriteContext` and `png_write_callback` are used to capture the encoded stream into a dynamically growing memory buffer [libs/codec/cellPngEnc.c:28-48]().

### Media Container and Streaming (PAMF, SAIL)
The `cellPamf` and `cellSail` modules handle the PlayStation AV Media File format and high-level playback lifecycle.

*   **cellPamf**: Parses the multiplexed H.264/MPEG2 and AAC/ATRAC3+ streams. It manages the `CellPamfReader` structure, which tracks stream descriptors and entry points (EP) for seeking [libs/codec/cellPamf.h:55-65]().
*   **cellSail**: A high-level wrapper for the media pipeline. The current implementation is a functional stub that tracks `SailPlayer` states (`INITIALIZED`, `RUNNING`, `FINISHED`) to allow game logic to proceed even without visual video output [libs/codec/cellSail.c:18-25]().

**Image Decoding Data Flow**

Title: Image Decoding Data Flow
```mermaid
graph TD
    subgraph "Guest Space"
        G_SRC["CellPngDecSrc"]
        G_BUF["Guest Buffer (streamPtr)"]
    end

    subgraph "HLE Layer (cellPngDec.c)"
        FN_OPEN["cellPngDecOpen"]
        FN_LOAD["pngdec_load_source"]
        FN_DEC["cellPngDecDecodeData"]
        STB["stb_image.h"]
    end

    subgraph "Host Environment"
        VM["vm_base (Memory Translation)"]
        FS["Host Filesystem"]
    end

    G_SRC --> FN_OPEN
    FN_OPEN --> FN_LOAD
    FN_LOAD -- "If CELL_PNGDEC_BUFFER" --> VM
    VM --> G_BUF
    FN_LOAD -- "If CELL_PNGDEC_FILE" --> FS
    FN_LOAD --> FN_DEC
    FN_DEC --> STB
    STB -->|"Raw Pixels"| G_BUF
```
Sources: [libs/codec/cellPngDec.c:78-145](), [libs/codec/cellPngDec.c:201-217](), [libs/codec/cellJpgDec.c:67-129]().

## Font Rendering

The `libs/font/` modules provide typography services using `stb_truetype`.

*   **cellFontFT / cellFreeType**: These modules map PS3 font requests to a TrueType rasterizer.
*   **Rasterization**: The system uses `stbtt_InitFont` to parse font data and `stbtt_GetCodepointBitmap` to generate alpha masks for specific Unicode codepoints [libs/font/stb_truetype.h:115-122]().
*   **Metrics**: Horizontal and vertical metrics (advance, ascent, descent) are retrieved to allow the game to position text correctly [libs/font/stb_truetype.h:125-130]().

Sources: [libs/font/stb_truetype.h:1-140](), [libs/font/cellFontFT.c:1-50]().

## Hardware and Miscellaneous Modules

### Hardware Peripherals
*   **cellCamera**: Supports the PlayStation Eye. It manages camera lifecycle (Init, Open, Read) and frame buffer delivery. Currently implemented as a stub that returns `CELL_OK` to satisfy initialization checks [libs/hardware/cellCamera.c:1-40]().

### Miscellaneous Services
*   **cellGameRecording**: Stubs for the system-level video recording API.
*   **cellImeJp**: Handles Japanese Input Method Editor (IME) logic, typically stubbed to return default strings or empty results.
*   **cellBGDL**: Background Download utility stubs for managing content downloads while the game is running.

**Codec and Misc Module Map**

Title: Codec and Miscellaneous Module Mapping
```mermaid
graph LR
    subgraph "libs/codec/"
        PNG["cellPngDec.c"]
        JPG["cellJpgDec.c"]
        GIF["cellGifDec.c"]
        PAMF["cellPamf.h"]
        SAIL["cellSail.c"]
    end

    subgraph "External Libraries (Vendored)"
        STB_I["stb_image.h"]
        STB_W["stb_image_write.h"]
        STB_T["stb_truetype.h"]
    end

    subgraph "libs/font/"
        FT["cellFontFT.c"]
    end

    PNG --> STB_I
    JPG --> STB_I
    GIF --> STB_I
    PNG --> STB_W
    FT --> STB_T
    SAIL -->|"Uses"| PAMF
```
Sources: [libs/codec/cellPngDec.c:24-33](), [libs/codec/cellPngEnc.c:14-16](), [libs/codec/cellSail.h:4-6](), [libs/font/stb_truetype.h:94-98]().

### Audio and Voice Codecs
*   **cellAdecAtrac3p**: Decoder for ATRAC3plus, the primary compressed audio format for PS3 games.
*   **cellAdecCelp8**: Decoder for the 8kHz CELP voice codec [libs/codec/cellAdecCelp8.h:26-30](). It handles 20ms frames (160 samples) at 8000Hz [libs/codec/cellAdecCelp8.h:29]().

| Module | Purpose | Implementation Status |
| :--- | :--- | :--- |
| `cellPngDec` | PNG Decoding | Full (via `stb_image`) |
| `cellPngEnc` | PNG Encoding | Full (via `stb_image_write`) |
| `cellJpgDec` | JPEG Decoding | Full (via `stb_image`) |
| `cellPamf` | Media Container | Header Parsing / Navigation |
| `cellSail` | Media Player | State Machine Stub |
| `cellFontFT` | Font Rendering | Functional (via `stb_truetype`) |
| `cellCamera` | PS Eye Support | Stub |

Sources: [libs/codec/cellPngDec.c:1-40](), [libs/codec/cellPngEnc.c:1-60](), [libs/codec/cellSail.c:1-40](), [libs/codec/cellAdecCelp8.h:1-52](), [libs/hardware/cellCamera.c:1-30]().

---

# Page: Game Porting Guide

# Game Porting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/GAME_PORTING_GUIDE.md](docs/GAME_PORTING_GUIDE.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [libs/audio/cellAudio.c](libs/audio/cellAudio.c)

</details>



Porting a PlayStation 3 game using `ps3recomp` is a **per-game project** [docs/GAME_PORTING_GUIDE.md:27-29](). Unlike traditional emulation, which uses a single binary to run many games via dynamic translation, static recompilation transforms a specific game's PowerPC assembly into native C code ahead of time [docs/FAQ.md:11-20](). This results in a native executable with high performance and full modding potential [docs/FAQ.md:17-19]().

The porting process is divided into a 12-phase pipeline that covers everything from initial binary decryption to final graphics and audio integration.

### The Porting Workflow

The following diagram illustrates the transformation from the original PS3 game files into a native PC executable.

**PS3 to Native PC Pipeline**
```mermaid
graph TD
    subgraph "Phase 1-3: Analysis"
        A["EBOOT.BIN (SELF)"] -->|"decrypt_self.py"| B["EBOOT.ELF"]
        B -->|"elf_parser.py"| C["imports.json"]
        B -->|"find_functions.py"| D["functions.json"]
        C -->|"nid_database.py"| E["Resolved NIDs"]
    end

    subgraph "Phase 4-5: Code Generation"
        B -->|"ppu_lifter.py"| F["ppu_recomp.c"]
        B -->|"spu_lifter.py"| G["spu_recomp.c"]
    end

    subgraph "Phase 6-12: Integration"
        F & G -->|"CMake"| H["Native Executable"]
        I["runtime/libps3recomp_runtime"] --> H
        J["libs/HLE Modules"] --> H
        K["templates/project/main.cpp"] --> H
    end
```
Sources: [docs/GAME_PORTING_GUIDE.md:9-21](), [docs/ARCHITECTURE.md:19-67](), [docs/GETTING_STARTED.md:57-135]()

---

## Phase 1: Game Selection and Assessment
Choosing a target requires evaluating its complexity. Ideal candidates are games that work well in RPCS3, use common engines (like PhyreEngine), and have high HLE module coverage [docs/GAME_PORTING_GUIDE.md:55-64](). 

Use `prx_analyzer.py` to check how many of the game's imported PS3 system functions are already implemented in the `ps3recomp` library [docs/GAME_PORTING_GUIDE.md:83-88]().
*   **Low Complexity:** Simple PSN titles (e.g., *flOw*) — Days to weeks [docs/GAME_PORTING_GUIDE.md:44]().
*   **High Complexity:** AAA retail titles (e.g., *The Last of Us*) — Months to years [docs/GAME_PORTING_GUIDE.md:47]().

## Phase 2: Binary Acquisition and Decryption
PS3 binaries are typically encrypted in the SELF (Signed ELF) format [docs/GAME_PORTING_GUIDE.md:96](). You must obtain a decrypted ELF using `tools/elf_parser.py` with the `--decrypt` flag or by dumping the executable from RPCS3 [docs/GAME_PORTING_GUIDE.md:102-111]().

For details, see [Binary Acquisition and Analysis Phase](#6.1).

## Phase 3: Analysis
Once you have an ELF, you must analyze its segments, imports, and exports [docs/ARCHITECTURE.md:23-29](). This phase identifies the "Table of Contents" (TOC) register (`r2`) value, the entry point, and the specific NIDs (Name IDs) the game requires [docs/GAME_PORTING_GUIDE.md:138-147]().

## Phase 4 & 5: Disassembly and Code Generation
The recompiler tools translate PowerPC (PPU) and SPU instructions into C code [docs/ARCHITECTURE.md:51-62]().
1.  **Function Detection:** `find_functions.py` identifies boundaries using prologues and branch targets [docs/GETTING_STARTED.md:88-92]().
2.  **Lifting:** `ppu_lifter.py` and `spu_lifter.py` emit C source where each PPU register maps to a local variable (e.g., `uint64_t r0`) and memory accesses are wrapped in `vm_read`/`vm_write` calls [docs/ARCHITECTURE.md:53-57]().

For details, see [Code Generation and Project Setup](#6.2).

## Phase 6: Project Setup
New ports start from the `templates/project/` directory [docs/GETTING_STARTED.md:95-98](). This provides a pre-configured `CMakeLists.txt` and a `main.cpp` that initializes the runtime [docs/GETTING_STARTED.md:146-163]().

### Configuration (`config.toml`)
The `config.toml` file controls the recompilation and runtime behavior, including:
*   **Paths:** Location of the source ELF and output directories [docs/GETTING_STARTED.md:100]().
*   **Backends:** Selection of graphics (D3D12/Null) and audio (WASAPI/SDL2) backends [docs/GETTING_STARTED.md:180-191]().
*   **HLE Settings:** Which modules to treat as "HLE" vs "Compiled" [docs/GETTING_STARTED.md:189]().

## Phase 7 - 12: Implementation and Testing
The final stages involve bridging the gap between the recompiled game code and the host OS.

**HLE Bridge Mapping**
| PS3 System | Code Entity | Role |
| :--- | :--- | :--- |
| **Memory** | `runtime/memory/vm.h` | Maps 4GB guest space to host [docs/ARCHITECTURE.md:73-77]() |
| **Syscalls** | `runtime/ppu/lv2_syscall_table.h` | Dispatches LV2 kernel calls [docs/GETTING_STARTED.md:139-141]() |
| **Graphics** | `libs/video/rsx_commands.c` | Parses NV47 FIFO commands [docs/ARCHITECTURE.md:157]() |
| **Audio** | `libs/audio/cellAudio.c` | Mixes guest buffers for host output [libs/audio/cellAudio.c:4-6]() |
| **Input** | `libs/input/cellPad.c` | Maps XInput/SDL2 to PS3 controller state |

Sources: [docs/ARCHITECTURE.md:144-158](), [docs/GETTING_STARTED.md:138-142](), [libs/audio/cellAudio.c:1-13]()

### SPU Handling
Games using SPUs require special care. You can either use the `spu_lifter.py` to generate C code for SPU programs or High-Level Emulate (HLE) specific SPU tasks like audio mixing or decompression [docs/ARCHITECTURE.md:106-121]().

### Testing
Testing is performed by comparing the recompiled game's logs and behavior against RPCS3 [docs/GAME_PORTING_GUIDE.md:65-77](). Missing system functions will appear as `[HLE] UNIMPLEMENTED` in the console, requiring new bridges in the game's `stubs.cpp` [docs/GETTING_STARTED.md:144]().

**Core Runtime Entities**
```mermaid
classDiagram
    class "ppu_context" {
        +uint64_t gpr[32]
        +uint64_t cia
        +uint64_t lr
        +vm_read32(addr)
    }
    class "spu_context" {
        +uint128_t gpr[128]
        +uint8_t local_store[262144]
        +spu_dma_get(dst, src, size)
    }
    class "VirtualMemory" {
        +uint8_t* vm_base
        +vm_init()
        +vm_translate(guest_addr)
    }
    "ppu_context" --> "VirtualMemory" : uses
    "spu_context" --> "VirtualMemory" : uses
```
Sources: [docs/ARCHITECTURE.md:54-57](), [docs/ARCHITECTURE.md:73-79](), [docs/FAQ.md:57-60]()

---

# Page: Binary Acquisition and Analysis Phase

# Binary Acquisition and Analysis Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/GAME_PORTING_GUIDE.md](docs/GAME_PORTING_GUIDE.md)
- [docs/RSX_GRAPHICS.md](docs/RSX_GRAPHICS.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [libs/audio/cellAudio.c](libs/audio/cellAudio.c)
- [libs/video/rsx_d3d12_shaders.h](libs/video/rsx_d3d12_shaders.h)
- [tools/nid_database.py](tools/nid_database.py)

</details>



The **Binary Acquisition and Analysis Phase** is the foundational stage of the ps3recomp pipeline. It involves extracting the raw PlayStation 3 executable from its encrypted container, parsing its internal structure (segments, imports, and exports), and assessing the feasibility of the port by analyzing module dependencies and resolving function identifiers (NIDs).

## Phase Overview and Data Flow

The analysis phase transitions the project from a raw PS3 binary to a structured set of metadata files that drive the subsequent disassembly and lifting stages [docs/TOOLS.md:22-52]().

### Analysis Pipeline Diagram
"Binary Analysis Data Flow"
```mermaid
graph TD
    subgraph "Input Space"
        BIN["EBOOT.BIN (SELF/ESELF)"]
        SPRX["*.sprx (PRX Modules)"]
    end

    subgraph "Code Entity Space: tools/"
        EP["elf_parser.py"]
        ND["nid_database.py"]
        PA["prx_analyzer.py"]
    end

    subgraph "Metadata Output (JSON)"
        EI["elf_info.json"]
        IM["imports.json"]
        SEG["segments.json"]
        COV["Coverage Report"]
    end

    BIN --> EP
    SPRX --> EP
    EP -- "Decrypt/Parse" --> EI
    EP -- "Extract" --> SEG
    EP -- "Identify NIDs" --> IM
    IM --> ND
    IM --> PA
    ND -- "Resolve Names" --> IM
    PA -- "Analyze HLE" --> COV
```
Sources: [docs/TOOLS.md:22-52](), [docs/GAME_PORTING_GUIDE.md:124-159]()

## 1. Binary Decryption and Parsing (`elf_parser.py`)

The `elf_parser.py` tool is responsible for handling the Sony SELF (Signed ELF) container format. It strips the encryption and signature layers to reveal the underlying ELF64 binary [docs/TOOLS.md:58-63]().

### Key Capabilities
*   **SELF Decryption**: Handles standard SELF and fSELF (fake SELF) formats [docs/TOOLS.md:65](), [docs/GAME_PORTING_GUIDE.md:98-101]().
*   **Header Analysis**: Extracts `e_type` (Executable vs PRX), `e_machine` (PPU vs SPU), and the `e_entry` point [docs/TOOLS.md:103-108]().
*   **Segment Extraction**: Identifies and extracts `.text` (code), `.data`, `.rodata`, and `.bss` segments for the recompiler [docs/TOOLS.md:67]().
*   **Import/Export Tables**: Parses PRX-style import/export stubs which use a custom ELF note format to store NIDs [docs/TOOLS.md:68](), [docs/TOOLS.md:111]().

### Primary Data Structures
| Field | Source | Description |
|-------|--------|-------------|
| `e_entry` | ELF Header | Virtual address where PPU execution begins [docs/TOOLS.md:107](). |
| `p_vaddr` | Program Header | The guest virtual address for a segment [docs/TOOLS.md:94](). |
| `NID` | Import Stub | 32-bit identifier for a function or variable [tools/nid_database.py:5-7](). |

Sources: [docs/TOOLS.md:58-115](), [docs/GAME_PORTING_GUIDE.md:126-136]()

## 2. NID Resolution (`nid_database.py`)

PS3 binaries do not typically import functions by name. Instead, they use **NIDs (Name IDs)**, which are 32-bit identifiers computed as the first 4 bytes of `SHA-1(function_name + salt)` [tools/nid_database.py:5-7]().

### Implementation Details
The `nid_database.py` utility provides the logic for both computing NIDs and looking up known names from a built-in database.

*   **NID Computation**: The function `compute_nid(name, suffix)` implements the hashing logic [tools/nid_database.py:42-50]().
*   **Salt Value**: The constant `NID_SUFFIX` contains the specific 12-byte salt used by Sony [tools/nid_database.py:36-39]().
*   **Built-in Database**: The `_BUILTIN_FUNCTIONS` list contains mappings for major modules like `cellSysutil`, `cellGcmSys`, `cellFs`, `cellPad`, and `cellAudio` [tools/nid_database.py:59-188]().

### NID Resolution Process
"NID Resolution Logic"
```mermaid
graph LR
    A["Function Name (e.g. 'cellGcmInit')"] --> B["Append NID_SUFFIX"]
    B --> C["SHA-1 Hash"]
    C --> D["Extract First 4 Bytes"]
    D --> E["NID (0xAB8B4DA4)"]
    
    subgraph "tools/nid_database.py"
        direction TB
        F["compute_nid()"]
        G["_BUILTIN_FUNCTIONS"]
    end
    
    E -- "Lookup" --> G
```
Sources: [tools/nid_database.py:1-50](), [docs/TOOLS.md:15-15]()

## 3. HLE Coverage Assessment (`prx_analyzer.py`)

Before proceeding to code generation, the `prx_analyzer.py` tool evaluates the "portability" of the binary by checking its imports against the existing High-Level Emulation (HLE) modules in `libs/` [docs/GAME_PORTING_GUIDE.md:80-88]().

### Analysis Metrics
*   **Module Dependency Graph**: Identifies which `.sprx` modules the game requires [docs/TOOLS.md:16-16]().
*   **HLE Coverage**: Compares the list of imported NIDs against the `ps3recomp` runtime library. A coverage of 95%+ is considered a good candidate for a successful port [docs/GAME_PORTING_GUIDE.md:81-88]().
*   **Unresolved NIDs**: Identifies functions that require new HLE implementations or stubs in the game's `stubs.cpp` [docs/GAME_PORTING_GUIDE.md:148-158]().

Sources: [docs/GAME_PORTING_GUIDE.md:53-88](), [docs/TOOLS.md:16-16]()

## 4. Summary of Analysis Outputs

The analysis phase concludes when the following JSON metadata is generated in the project's `analysis/` directory [docs/TOOLS.md:91-100]():

| Output File | Content | Use Case |
|-------------|---------|----------|
| `elf_info.json` | Architecture flags, entry point | Initializing the `ppu_context` [docs/TOOLS.md:93](). |
| `segments.json` | Address ranges for all segments | Memory mapping in the `Virtual Memory Manager` [docs/TOOLS.md:94](). |
| `imports.json` | List of `{module, nid, name}` | Generating the `nid_dispatch` table [docs/TOOLS.md:96](). |
| `exports.json` | List of `{nid, name, address}` | Resolving internal function calls [docs/TOOLS.md:97](). |

Sources: [docs/TOOLS.md:91-100](), [docs/GAME_PORTING_GUIDE.md:126-136]()

---

# Page: Code Generation and Project Setup

# Code Generation and Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BUILDING.md](docs/BUILDING.md)
- [docs/GAME_PORTING_GUIDE.md](docs/GAME_PORTING_GUIDE.md)
- [libs/audio/cellAudio.c](libs/audio/cellAudio.c)
- [libs/sync/cellSync2.c](libs/sync/cellSync2.c)
- [tools/ppu_disasm.py](tools/ppu_disasm.py)
- [tools/ppu_lifter.py](tools/ppu_lifter.py)
- [tools/spu_lifter.py](tools/spu_lifter.py)

</details>



This page covers the core code generation pipeline and the subsequent project configuration required to transform a PS3 binary into a functional, recompiled native application. The process transitions from raw binary analysis to a structured C++ project using the `ps3recomp` runtime.

## Recompilation Pipeline Overview

The code generation pipeline consists of several Python-based stages that perform disassembly, function boundary detection, and lifting of PowerPC (PPU) and Synergistic Processor Unit (SPU) instructions into C source code.

### 1. Function Discovery and Disassembly
Before lifting, the toolchain must identify code boundaries. `find_functions.py` scans the ELF segments to locate function entry points, which are then passed to the disassemblers.
*   **PPU Disassembly**: `ppu_disasm.py` decodes 32-bit fixed-width PowerPC instructions into a structured `Instruction` class [tools/ppu_disasm.py:69-80](). It handles complex branch mnemonics (e.g., `bdnz`, `beqlr`) and extracts condition register (CR) fields [tools/ppu_disasm.py:90-140]().
*   **SPU Disassembly**: `spu_disasm.py` performs a similar role for SPU binaries, identifying SIMD operations and channel accesses [tools/spu_lifter.py:55-57]().

### 2. PPU Lifting (`ppu_lifter.py`)
The `PPULifter` class translates PPU instructions into C statements that manipulate a `ppu_context` structure [tools/ppu_lifter.py:51-66](). 

**Key Implementation Details:**
*   **Context Mapping**: Every recompiled function takes a `ppu_context* ctx` parameter. PPU registers (GPRs, FPRs, VRs) are accessed via `ctx->gpr[n]`, `ctx->fpr[n]`, etc. [tools/ppu_lifter.py:52-54]().
*   **Memory Access**: Guest memory operations are wrapped in `vm_read` and `vm_write` helpers (e.g., `vm_read32`) to handle address translation and endianness [tools/ppu_lifter.py:72-79]().
*   **Control Flow**: The lifter uses a **Trampoline Pattern** to prevent host stack overflow. Cross-fragment branches set a thread-local `g_trampoline_fn` pointer, which is then executed by a `DRAIN_TRAMPOLINE` loop [tools/ppu_lifter.py:141-151]().

### 3. SPU Lifting (`spu_lifter.py`)
The `SPULifter` translates SPU instructions into C, utilizing `u128` SIMD types for the SPU's 128-bit register file [tools/spu_lifter.py:16-23]().
*   **SIMD Helpers**: Most arithmetic is implemented via `static inline` helpers in `spu_helpers.h` to ensure bit-exact behavior [tools/spu_lifter.py:9-12]().
*   **Channel Operations**: SPU-specific channel instructions (`rdch`, `wrch`) are lifted to runtime calls that interface with the MFC (Memory Flow Controller) DMA engine [tools/spu_lifter.py:84-88]().

### Data Flow: From Binary to Source
The following diagram illustrates the transformation of a PS3 ELF into a C++ project.

**Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Analysis Space"
        ELF["EBOOT.ELF"] --> FF["find_functions.py"]
        FF --> FUNC_JSON["functions.json"]
        ELF --> DIS["ppu_disasm.py"]
        FUNC_JSON --> DIS
    end

    subgraph "Lifting Space"
        DIS --> LIFT["ppu_lifter.py"]
        LIFT --> C_SRC["functions_NNNN.c"]
        LIFT --> TABLE["func_table.cpp"]
    end

    subgraph "Project Space"
        C_SRC --> CMake["CMakeLists.txt"]
        TABLE --> CMake
        STUBS["stubs.cpp"] --> CMake
        CONFIG["config.toml"] --> RUNTIME["ps3recomp_runtime"]
    end
```
Sources: [tools/ppu_lifter.py:10-12](), [tools/ppu_disasm.py:1-11](), [docs/GAME_PORTING_GUIDE.md:196-208]()

## Project Setup and Configuration

Once the code is generated, it must be integrated into the `templates/project/` structure.

### 1. CMake Project Integration
The recompiled `.c` files and the generated `func_table.cpp` (which maps guest addresses to host function pointers) are added to a CMake project. The project links against the `ps3recomp_runtime` static library [docs/BUILDING.md:102-104]().

### 2. NID Overrides and `stubs.cpp`
PS3 binaries import functions via 32-bit identifiers called NIDs. While the runtime provides many HLE (High-Level Emulation) modules, games often require specific overrides or stubs for unimplemented APIs.
*   **Stubs**: If `prx_analyzer.py` identifies missing coverage, developers populate `stubs.cpp` with `REGISTER_FUNC` or `REGISTER_FNID` macros [docs/GAME_PORTING_GUIDE.md:151-158]().
*   **Custom HLE**: Complex modules like `cellAudio` or `cellSync2` are provided by the runtime but can be configured per-project [libs/audio/cellAudio.c:1-13](), [libs/sync/cellSync2.c:1-7]().

### 3. `config.toml` Configuration
The `config.toml` file defines the runtime environment for the recompiled game.

| Category | Key Parameters | Purpose |
| :--- | :--- | :--- |
| **Memory** | `vm_size`, `stack_size` | Configures the 4GB virtual address space [docs/GAME_PORTING_GUIDE.md:146](). |
| **Graphics** | `backend`, `width`, `height` | Selects between D3D12, Vulkan, or Null backends. |
| **Audio** | `backend`, `buffer_size` | Selects WASAPI (Windows) or SDL2 [libs/audio/cellAudio.c:25-34](). |
| **Modules** | `load_list` | Specifies which HLE modules to initialize at startup. |

## Implementation Details: PPU and SPU Glue

The "Glue" code bridges the recompiled instructions with the host system's hardware and OS.

**System Bridge: Recompiled Code to Runtime**
```mermaid
graph LR
    subgraph "Recompiled Code"
        INST["LIFTED_INST_ADDI"] -- "modifies" --> P_CTX["ppu_context"]
        INST -- "calls" --> VM_R["vm_read32"]
        INST -- "calls" --> IND_C["ps3_indirect_call"]
    end

    subgraph "Runtime Core"
        VM_R -- "accesses" --> G_MEM["Guest Memory (vm_base)"]
        IND_C -- "looks up" --> F_TAB["func_table.cpp"]
        F_TAB -- "dispatches" --> INST
    end

    subgraph "HLE Layer"
        INST -- "sc (syscall)" --> LV2["lv2_syscall"]
        LV2 -- "dispatches" --> SYS_TH["sys_ppu_thread"]
    end
```

### Key Components in Glue Code
*   **`vm_base`**: A global pointer to the start of the 4GB guest address space [tools/ppu_lifter.py:132]().
*   **`ps3_indirect_call`**: Handles `bctrl` and `bctr` instructions by resolving the guest address in the `CTR` register to a host function pointer via a hash table [tools/ppu_lifter.py:134-137]().
*   **`lv2_syscall`**: The entry point for system calls (`sc` instruction), which routes execution to the HLE module implementations [tools/ppu_lifter.py:84-88]().
*   **SIMD Backends**: SPU lifting relies on `spu_helpers.h` to map SPU instructions to host SIMD (e.g., SSE/AVX or Neon) [tools/spu_lifter.py:105-108]().

Sources: [tools/ppu_lifter.py:132-151](), [tools/spu_lifter.py:69-97](), [libs/sync/cellSync2.c:27-58](), [docs/BUILDING.md:221-243]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)
- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/error_codes.h](include/ps3emu/error_codes.h)
- [include/ps3emu/ps3types.h](include/ps3emu/ps3types.h)
- [include/ps3emu/spu_fallback.h](include/ps3emu/spu_fallback.h)
- [libs/sync/cellSync2.c](libs/sync/cellSync2.c)
- [libs/video/rsx_commands.c](libs/video/rsx_commands.c)
- [libs/video/rsx_commands.h](libs/video/rsx_commands.h)
- [libs/video/rsx_d3d12_backend.c](libs/video/rsx_d3d12_backend.c)
- [libs/video/rsx_d3d12_backend.h](libs/video/rsx_d3d12_backend.h)
- [runtime/ppu/ppu_context.h](runtime/ppu/ppu_context.h)
- [runtime/spu/spu_context.h](runtime/spu/spu_context.h)
- [runtime/syscalls/lv2_register.c](runtime/syscalls/lv2_register.c)
- [runtime/syscalls/spu_fallback.c](runtime/syscalls/spu_fallback.c)
- [runtime/syscalls/sys_event.c](runtime/syscalls/sys_event.c)
- [runtime/syscalls/sys_event.h](runtime/syscalls/sys_event.h)
- [tools/ppu_disasm.py](tools/ppu_disasm.py)
- [tools/ppu_lifter.py](tools/ppu_lifter.py)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the `ps3recomp` project. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology, linking concepts to their implementation in the codebase.

## Core Concepts

### Static Recompilation
The process of translating a program written for one CPU architecture (e.g., PS3's PowerPC) into an equivalent program for another CPU architecture (e.g., x86-64) *ahead of time*, before execution. This differs from dynamic recompilation (JIT) used by emulators, which translates code at runtime. `ps3recomp` translates PS3 binaries into C/C++ source code, which is then compiled by a standard host compiler. [README.md:10-15]()

### PPU (PowerPC Processor Unit)
The main CPU of the PlayStation 3, a 64-bit PowerPC processor. It handles the operating system, game logic, and coordinates with the SPUs. `ps3recomp` includes tools to disassemble and lift PPU instructions into C code. [README.md:40-41]()

### SPU (Synergistic Processor Unit)
Specialized 128-bit SIMD vector processors within the Cell Broadband Engine. The PS3 has six usable SPUs, each with its own 256KB local store and explicit DMA engine. Handling SPUs is a significant challenge due to their proprietary ISA and unique memory model. `ps3recomp` provides an SPU lifter and a PPU-fallback mechanism for SPU workloads. [README.md:42-43]()

### HLE (High-Level Emulation)
The technique of replacing low-level, hardware-specific functions (like PS3 system calls or GPU commands) with equivalent, higher-level implementations on the host system. This avoids direct emulation of hardware and improves performance. `ps3recomp` extensively uses HLE for PS3 system modules (e.g., `cellAudio`, `cellPad`). [README.md:89-90]()

### NID (Name ID)
A 32-bit hash used by the PS3 for dynamic linking, replacing traditional symbol names. When a PS3 binary imports a function, it refers to it by its NID, not its string name. `ps3recomp` includes a NID system for resolving these IDs to host function pointers. [docs/FAQ.md:70-77](), [include/ps3emu/nid.h]()

### LV2 Kernel
The proprietary operating system layer of the PS3, providing system services through a set of ~300+ system calls. `ps3recomp` implements HLE for many LV2 syscalls to provide essential OS functionality to recompiled games. [README.md:44-45]()

### RSX (Reality Synthesizer)
The GPU of the PlayStation 3, an NV47-class NVIDIA GPU. Games interact with the RSX by writing commands to a command buffer via `cellGcmSys`. `ps3recomp` aims to translate these commands into host graphics API calls (e.g., D3D12, Vulkan). [README.md:91-92]()

## Tools and Pipeline

### `ppu_disasm.py`
A Python script that disassembles PowerPC 64-bit instructions from PS3 binaries. It decodes fixed-width, big-endian instructions, including integer, floating-point, VMX/AltiVec, and branch operations. It also includes logic for detecting function boundaries. [tools/ppu_disasm.py:1-11]()

### `ppu_lifter.py`
A Python script that translates (lifts) PowerPC 64-bit disassembly into C code. Each original PPU function is emitted as a C function taking a `ppu_context*` parameter, manipulating the context struct (GPRs, FPRs, CR, LR, CTR, etc.) and using memory helper functions. [tools/ppu_lifter.py:1-8]()

### `spu_lifter.py`
A Python script responsible for translating SPU assembly into C code. It handles the unique SPU ISA, local store memory model, and MFC DMA operations. [README.md:58]()

### `elf_parser.py`
A Python script that parses PS3 ELF, SELF, and PRX binaries. It extracts segments, import/export tables, and other metadata crucial for the recompilation process. [README.md:54]()

### `prx_analyzer.py`
Analyzes PRX (PS3 executable/library) binaries to understand their import/export dependencies and assess HLE coverage. [README.md:62]()

### `nid_database.py`
A tool for resolving and computing NIDs (Name IDs) from function names. [README.md:63]()

### `generate_stubs.py`
Automatically generates HLE stubs for PS3 system modules based on information from RPCS3's module system. [README.md:65]()

## Runtime Components

### `ppu_context`
A C struct defined in `runtime/ppu/ppu_context.h` that represents the entire PPU register file and execution state. This includes general-purpose registers (`gpr`), floating-point registers (`fpr`), VMX/AltiVec vector registers (`vr`), condition register (`cr`), link register (`lr`), count register (`ctr`), fixed-point exception register (`xer`), vector status/control register (`vscr`), FP status/control register (`fpscr`), program counter (`pc`), current instruction address (`cia`), and atomic reservation state. Lifted PPU code operates directly on this struct. [tools/ppu_lifter.py:51-66]()

```mermaid
graph TD
    subgraph "PPU Context (ppu_context)"
        direction LR
        GPRs["gpr[32] (uint64_t)"]
        FPRs["fpr[32] (double)"]
        VRs["vr[32] (ppu_vr)"]
        CR["cr (uint32_t)"]
        LR["lr (uint64_t)"]
        CTR["ctr (uint64_t)"]
        XER["xer (uint64_t)"]
        VSCR["vscr (uint32_t)"]
        FPSCR["fpscr (uint32_t)"]
        PC["pc (uint64_t)"]
        CIA["cia (uint64_t)"]
        ReserveAddr["reserve_addr (uint64_t)"]
        ReserveValue["reserve_value (uint32_t)"]
        ThreadID["thread_id (uint32_t)"]
    end

    subgraph "Memory Access Helpers"
        vm_read8["vm_read8(addr)"]
        vm_read16["vm_read16(addr)"]
        vm_read32["vm_read32(addr)"]
        vm_read64["vm_read64(addr)"]
        vm_write8["vm_write8(addr, val)"]
        vm_write16["vm_write16(addr, val)"]
        vm_write32["vm_write32(addr, val)"]
        vm_write64["vm_write64(addr, val)"]
    end

    subgraph "Syscall Handler"
        lv2_syscall["lv2_syscall(ctx)"]
    end

    LiftedCode["Lifted PPU C Code"] --> GPRs
    LiftedCode --> FPRs
    LiftedCode --> VRs
    LiftedCode --> CR
    LiftedCode --> LR
    LiftedCode --> CTR
    LiftedCode --> XER
    LiftedCode --> VSCR
    LiftedCode --> FPSCR
    LiftedCode --> PC
    LiftedCode --> CIA
    LiftedCode --> ReserveAddr
    LiftedCode --> ReserveValue
    LiftedCode --> ThreadID
    LiftedCode --> vm_read8
    LiftedCode --> vm_read16
    LiftedCode --> vm_read32
    LiftedCode --> vm_read64
    LiftedCode --> vm_write8
    LiftedCode --> vm_write16
    LiftedCode --> vm_write32
    LiftedCode --> vm_write64
    LiftedCode --> lv2_syscall
    lv2_syscall --> GPRs
    lv2_syscall --> ThreadID
```
**Diagram 1: PPU Execution Context and Interactions**
Sources: [tools/ppu_lifter.py:51-66](), [tools/ppu_lifter.py:72-79](), [tools/ppu_lifter.py:87-88]()

### `spu_context`
A C struct defined in `runtime/spu/spu_context.h` that holds the execution state for an SPU thread. This includes its 128 general-purpose registers (each 128-bit), a pointer to its 256KB local store, and state related to MFC channels and mailboxes. [README.md:73]()

### `vm_base`
A global `uint8_t*` pointer that points to the base address of the emulated 4GB PS3 virtual memory space on the host. All guest memory accesses are translated relative to `vm_base`. It is declared `extern` in the runtime and must be defined by the game project. [tools/ppu_lifter.py:132](), [docs/FAQ.md:98-101]()

### `lv2_syscall_table`
A dispatch table that maps PS3 LV2 syscall numbers to their corresponding HLE handler functions implemented in C. When recompiled PPU code executes a `sc` (syscall) instruction, the `lv2_syscall` function uses this table to call the appropriate host handler. [README.md:87](), [runtime/syscalls/lv2_register.c:13]()

### `ps3_indirect_call`
A function implemented by the game project that handles indirect calls (e.g., `bctrl`, `bctr`) in recompiled PPU code. It looks up the guest address in the `CTR` register via a hash table and calls the corresponding host function, also handling OPD (Out-of-line Procedure Descriptor) resolution. [tools/ppu_lifter.py:137-140]()

### `g_trampoline_fn`
A thread-local function pointer (`__declspec(thread) void (*g_trampoline_fn)(void*)`) used for handling cross-fragment branches in recompiled PPU code. When a branch targets a different "fragment" (a generated C function representing a portion of the original PPU function), this pointer is set, and the `DRAIN_TRAMPOLINE` macro ensures the target function is called iteratively. [tools/ppu_lifter.py:143-151]()

### `spu_ppu_fallback_fn`
A function pointer type (`typedef int32_t (*spu_ppu_fallback_fn)(uint32_t tid, uint32_t args_ea, uint32_t args_size, void* user);`) used to register PPU-side fallback handlers for SPU jobs. Since `ps3recomp` does not execute SPU code directly, this mechanism allows games to provide host-side implementations for critical SPU tasks (e.g., decompression, audio mixing) that produce results the PPU expects. [include/ps3emu/spu_fallback.h:57-58]()

### `sys_event_queue_info`
A struct (`sys_event_queue_info`) that represents an emulated PS3 event queue. It contains a circular buffer (`buffer`), capacity, head/tail pointers, and synchronization primitives (e.g., `CRITICAL_SECTION`/`pthread_mutex_t`, `CONDITION_VARIABLE`/`pthread_cond_t`) for thread-safe access. [runtime/syscalls/sys_event.h:48-70]()

### `sys_event_port_info`
A struct (`sys_event_port_info`) representing an emulated PS3 event port, which can be connected to an event queue to send events. [runtime/syscalls/sys_event.h:82-87]()

### `sys_event_flag_info`
A struct (`sys_event_flag_info`) representing an emulated PS3 event flag, used for 64-bit flag-based synchronization between threads. It includes a `pattern` field for the flag word and synchronization primitives. [runtime/syscalls/sys_event.h:101-116]()

## Graphics (RSX)

### `rsx_state`
A C struct (`rsx_state`) defined in `libs/video/rsx_commands.h` that tracks the current state of the RSX GPU. This includes surface configurations (render targets, depth buffer), viewport, scissor, blend, depth/stencil, cull, color mask, alpha test, texture units, vertex attributes, and shader programs. As NV47xx methods are processed, this state is updated. [libs/video/rsx_commands.h:176-200]()

### NV47xx Methods
Specific GPU commands (e.g., `NV4097_SET_SURFACE_FORMAT`, `NV4097_DRAW_ARRAYS`) that games write to the RSX command buffer. These methods control various aspects of the GPU pipeline. `ps3recomp` intercepts and processes these methods to update the `rsx_state` and dispatch to the host graphics backend. [libs/video/rsx_commands.h:40-144]()

```mermaid
graph TD
    GameCode["PS3 Game Code (PPU)"] --> cellGcmSys["cellGcmSys (HLE)"]
    cellGcmSys --> RSXCommandBuffer["RSX Command Buffer (Guest Memory)"]

    subgraph "RSX Command Processor (rsx_process_commands)"
        direction LR
        RSXCommandBuffer --> ParseHeader["Parse Command Header"]
        ParseHeader --> DispatchMethod["Dispatch to Method Handler"]
        DispatchMethod --> UpdateRSXState["Update rsx_state struct"]
        UpdateRSXState --> CallBackend["Call Host Graphics Backend (e.g., D3D12)"]
    end

    UpdateRSXState -- "rsx_state (libs/video/rsx_commands.h)" --> HostGraphicsBackend["Host Graphics Backend (e.g., rsx_d3d12_backend.c)"]
    HostGraphicsBackend --> HostGPU["Host GPU (D3D12, Vulkan)"]

    classDef structStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class rsx_state structStyle;
```
**Diagram 2: RSX Command Processing Pipeline**
Sources: [libs/video/rsx_commands.h:14-19](), [libs/video/rsx_commands.h:176-200](), [libs/video/rsx_commands.c:95-154](), [libs/video/rsx_d3d12_backend.c]()

### `rsx_backend`
An interface (`rsx_backend` struct) that defines functions for a host graphics API (e.g., D3D12, Vulkan) to implement. The RSX command processor (`rsx_commands.c`) calls these functions to perform actual rendering operations on the host GPU. [libs/video/rsx_commands.c:25-30]()

### `D3D12State`
A struct (`D3D12State`) in `libs/video/rsx_d3d12_backend.c` that encapsulates all internal state for the D3D12 rendering backend. This includes the D3D12 device, command queue, swap chain, descriptor heaps, render targets, command allocators, pipeline states, and synchronization objects. [libs/video/rsx_d3d12_backend.c:61-120]()

## Other Terms

### `CELL_OK`
A common return value (typically 0) from PS3 system calls, indicating successful execution. HLE stubs often return `CELL_OK` for unimplemented or non-critical functions. [include/ps3emu/error_codes.h](), [docs/FAQ.md:126]()

### `_bigobj`
A compiler flag (specific to MSVC) required when compiling very large C/C++ source files that exceed the default limit of 65,536 sections. This is often necessary for generated C code from the PPU lifter. [docs/FAQ.md:103-106]()

### `extern "C"`
A C++ linkage specification used to ensure that C++ code can correctly link with C functions. It prevents name mangling, which is crucial for `ps3recomp`'s public API headers when included in C++ game projects. [docs/FAQ.md:111-115]()

Sources: [tools/ppu_lifter.py:1-8](), [tools/ppu_lifter.py:51-66](), [tools/ppu_lifter.py:72-79](), [tools/ppu_lifter.py:87-88](), [tools/ppu_lifter.py:132](), [tools/ppu_lifter.py:137-140](), [tools/ppu_lifter.py:143-151](), [README.md:10-15](), [README.md:40-45](), [README.md:54](), [README.md:58](), [README.md:62-63](), [README.md:65](), [README.md:73](), [README.md:87](), [README.md:89-92](), [include/ps3emu/error_codes.h](), [include/ps3emu/nid.h](), [include/ps3emu/spu_fallback.h:57-58](), [libs/video/rsx_commands.h:14-19](), [libs/video/rsx_commands.h:40-144](), [libs/video/rsx_commands.h:176-200](), [libs/video/rsx_commands.c:25-30](), [libs/video/rsx_commands.c:95-154](), [libs/video/rsx_d3d12_backend.c](), [libs/video/rsx_d3d12_backend.c:61-120](), [runtime/syscalls/lv2_register.c:13](), [runtime/syscalls/sys_event.h:48-70](), [runtime/syscalls/sys_event.h:82-87](), [runtime/syscalls/sys_event.h:101-116](), [docs/FAQ.md:70-77](), [docs/FAQ.md:98-101](), [docs/FAQ.md:103-106](), [docs/FAQ.md:111-115](), [docs/FAQ.md:126]()