# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/technical/d3d8ltcg-device-context.md](docs/technical/d3d8ltcg-device-context.md)
- [docs/technical/gap-analysis.md](docs/technical/gap-analysis.md)
- [include/xbox/xboxrecomp.h](include/xbox/xboxrecomp.h)
- [src/README.md](src/README.md)
- [src/apu/README.md](src/apu/README.md)
- [src/apu/apu.h](src/apu/apu.h)
- [src/apu/apu_debug.h](src/apu/apu_debug.h)
- [src/apu/apu_dsp.c](src/apu/apu_dsp.c)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)

</details>



`xboxrecomp` is a comprehensive toolkit for the **static recompilation** of original Xbox (2001–2005) games. Unlike traditional emulation which interprets or JIT-compiles machine code at runtime, `xboxrecomp` translates Xbox x86 machine code into native C source code. This C code is then compiled into a standard Windows executable that runs directly on modern CPUs with native performance.

The project achieves this through a two-halves architecture: a **Python-based toolchain** that handles the heavy lifting of binary analysis and translation, and a **C-based runtime** consisting of six static libraries that provide high-level emulation (HLE) of the Xbox kernel and hardware.

### High-Level Architecture

The system bridges the gap between the original Xbox environment and modern Windows through a multi-stage pipeline and a robust runtime layer.

```mermaid
graph TD
    subgraph "Python Toolchain (Off-line)"
        A["XBE Binary"] --> B["xbe_parser"]
        B --> C["disasm Engine"]
        C --> D["func_id (Library Identification)"]
        D --> E["recomp (x86-to-C Lifter)"]
    end

    subgraph "C Runtime & Game (Build-time)"
        E --> F["Generated C Code"]
        G["recomp_manual.c (Overrides)"] --> H["MSVC Compiler"]
        F --> H
        I["Runtime Libraries (src/)"] --> H
    end

    subgraph "Runtime Environment"
        H --> J["Native Windows .exe"]
        J --> K["xbox_kernel (HLE)"]
        J --> L["xbox_d3d8 (D3D11 Bridge)"]
        J --> M["xbox_apu/nv2a (HW Emulation)"]
    end

    style I stroke-dasharray: 5 5
```
**Sources:** [README.md:54-93](), [README.md:95-106](), [CONTRIBUTING.md:26-33]()

---

### The Two Halves of xboxrecomp

#### 1. Python Toolchain
The toolchain converts a retail `default.xbe` into compilable C. It manages the complexity of x86 variable-length instructions, control flow graph (CFG) reconstruction, and the identification of statically linked XDK (Xbox Development Kit) libraries to reduce the amount of code that needs manual reverse engineering.

*   **XBE Parsing:** Extracts headers, sections, and kernel imports [tools/xbe_parser]().
*   **Disassembly:** Orchestrates recursive descent to find functions and cross-references [tools/disasm]().
*   **Function ID:** Uses signatures to classify CRT, RenderWare, and XDK functions [tools/func_id]().
*   **Lifting:** Translates x86 instructions into C statements, handling the x87 FPU stack and register states [tools/recomp/lifter.py]().

For details on the pipeline, see [Python Toolchain](#2).

#### 2. C Runtime Libraries
The runtime provides the "glue" that allows recompiled code to interact with modern hardware. Instead of emulating the entire guest OS, `xboxrecomp` uses High-Level Emulation (HLE) to map Xbox kernel calls directly to Win32 APIs.

| Library | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **xbox_kernel** | `src/kernel/` | Maps 147+ kernel ordinals (Memory, I/O, Threads) to Win32. |
| **xbox_d3d8** | `src/d3d/` | Translates NV2A microcode and D3D8 calls to D3D11 HLSL. |
| **xbox_nv2a** | `src/nv2a/` | Hardware-level register simulation and MMIO interception. |
| **xbox_apu** | `src/apu/` | MCPX Audio Processing Unit emulation (256-voice VP). |
| **xbox_dsound** | `src/dsound/` | DirectSound compatibility layer for the software mixer. |
| **xbox_input** | `src/input/` | Maps Xbox controller state to XInput/SDL2. |

For details on the runtime, see [Runtime Architecture](#3).

**Sources:** [README.md:99-106](), [include/xbox/xboxrecomp.h:14-20](), [docs/technical/gap-analysis.md:58-76]()

---

### Code Entity Mapping

The following diagram associates high-level system components with the specific code entities and files that implement them within the repository.

```mermaid
graph LR
    subgraph "Core Execution Model"
        REG["Register State"] --- GREG["g_eax, g_ecx, g_esp"]
        MEM["Memory Layout"] --- MLAY["xbox_MemoryLayoutInit"]
        ICALL["Indirect Calls"] --- RDIS["recomp_dispatch.c"]
    end

    subgraph "Hardware Interception"
        MMIO["MMIO Hooking"] --- VEH["veh_handler"]
        GPU["GPU Methods"] --- PGRAPH["PGRAPH-to-D3D11"]
        AUDIO["Audio Mixer"] --- VP["apu_vp.c"]
    end

    GREG --> [templates/new-game/src/main.c:53-59]()
    MLAY --> [include/xbox/xbox_memory_layout.h]()
    RDIS --> [templates/new-game/CMakeLists.txt:56-61]()
    VEH --> [templates/new-game/src/main.c:91-144]()
    PGRAPH --> [docs/technical/gap-analysis.md:20-21]()
    VP --> [src/apu/README.md:19-19]()
```
**Sources:** [templates/new-game/src/main.c:53-144](), [src/apu/README.md:12-25](), [docs/technical/gap-analysis.md:13-34]()

---

### Target Games and Progress

The toolkit has been successfully used to bring several high-profile titles to a playable or booting state:

*   **Burnout 3:** Playable (menus, physics, audio, tracks). Uses specialized `D3D8LTCG` device context handling [docs/technical/d3d8ltcg-device-context.md:1-13]().
*   **Xbox Dashboard:** Scene-engine bring-up (VRML+JS).
*   **Blood Wake:** Scaffolding phase; utilizes specific `WMADEC` sections for audio [docs/technical/gap-analysis.md:119-119]().
*   **Wreckless:** Active debugging phase.

**Sources:** [README.md:30-30](), [docs/technical/gap-analysis.md:1-5]()

---

### Child Pages

*   **[Getting Started](#1.1)**: Step-by-step guide for onboarding engineers, from environment setup to the iterative debug cycle.
*   **[Project Structure and Build System](#1.2)**: Detailed explanation of the repository layout, CMake targets, and how a game project links against the six runtime libraries.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [include/xbox/xboxrecomp.h](include/xbox/xboxrecomp.h)
- [src/README.md](src/README.md)
- [src/apu/CMakeLists.txt](src/apu/CMakeLists.txt)
- [src/apu/README.md](src/apu/README.md)
- [src/apu/apu.h](src/apu/apu.h)
- [src/apu/apu_debug.h](src/apu/apu_debug.h)
- [src/apu/apu_dsp.c](src/apu/apu_dsp.c)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)
- [templates/runtime/recomp_types.h](templates/runtime/recomp_types.h)
- [tools/linux/install_deps.sh](tools/linux/install_deps.sh)

</details>



This page provides a step-by-step technical guide for engineers to onboard onto the `xboxrecomp` project. It covers the environment setup, the execution of the Python toolchain pipeline, and the iterative development cycle required to bring a recompiled Xbox game to a playable state on Windows.

## 1. Environment Setup

The development environment requires a hybrid setup: Python for the transformation pipeline and a Windows-centric C environment for the runtime and game build.

### Prerequisites
*   **Operating System**: Windows 10/11 (required for Win32 API targets and D3D11) [CONTRIBUTING.md:9-9]().
*   **Compiler**: Visual Studio 2022 with C/C++ workload (MSVC is required for the runtime) [CONTRIBUTING.md:10-10]().
*   **Build System**: CMake 3.20+ [CONTRIBUTING.md:11-11]().
*   **Scripting**: Python 3.10+ with `capstone` disassembly engine (`pip install capstone`) [CONTRIBUTING.md:12-12]().

### Initial Build
Clone the repository and build the six core static runtime libraries (`xbox_kernel`, `xbox_d3d8`, `xbox_dsound`, `xbox_input`, `xbox_apu`, `xbox_nv2a`) [CMakeLists.txt:8-14]().

```bash
git clone https://github.com/sp00nznet/xboxrecomp.git
cd xboxrecomp
cmake -S . -B build
cmake --build build --config Release
```
*Sources: [CONTRIBUTING.md:15-22](), [CMakeLists.txt:1-64]()*

---

## 2. The Transformation Pipeline

The process of converting an Xbox executable (`.xbe`) into compilable C code follows a linear five-stage pipeline.

### Step 1: XBE Extraction and Parsing
Extract the `default.xbe` and assets from a legally owned ISO using tools like `extract-xiso` [docs/GETTING_STARTED.md:39-47](). Then, use the parser to extract metadata:

```bash
py -3 -m tools.xbe_parser game/default.xbe
```
The parser identifies the **Entry Point**, **Section Layout** (VA and sizes for `.text`, `.data`, etc.), and **Kernel Imports** [docs/GETTING_STARTED.md:61-70](). These values are critical for configuring the memory map in the runtime.

### Step 2: Disassembly and Identification
Run the disassembler to generate a function database:
```bash
py -3 -m tools.disasm game/default.xbe --text-only -v
```
This produces `functions.json` and `xrefs.json` [docs/GETTING_STARTED.md:75-81](). Follow this with `tools.func_id` to categorize code into **CRT**, **XDK**, or **GAME** logic [docs/GETTING_STARTED.md:88-96]().

### Step 3: Recompilation (Lifting)
The lifter converts x86 machine code into C source.
```bash
py -3 -m tools.recomp game/default.xbe --all --split 1000
```
The `--split` flag prevents the generation of multi-million line C files that would crash the MSVC compiler [templates/new-game/CMakeLists.txt:43-45]().

### Pipeline Data Flow
The following diagram illustrates how the Python toolchain transforms binary data into C entities.

**Diagram: Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Binary Space"
        XBE["default.xbe"]
        EP["Entry Point VA"]
        KTHUNK["Kernel Thunk Table"]
    end

    subgraph "Python Toolchain (Code Entities)"
        P[".xbe_parser"]
        D[".disasm"]
        ID[".func_id"]
        L[".recomp"]
    end

    subgraph "C Source Space"
        GEN["gen_NNNN.c"]
        DISP["recomp_dispatch.h"]
        TYPES["recomp_types.h"]
    end

    XBE --> P
    P -->|"VA Layout"| D
    D -->|"functions.json"| ID
    ID -->|"labeled_funcs.json"| L
    L -->|"void sub_VA(void)"| GEN
    L -->|"Binary Search Table"| DISP
    L -->|"MEM32 / g_eax"| TYPES
```
*Sources: [docs/GETTING_STARTED.md:58-114](), [templates/new-game/CMakeLists.txt:42-60]()*

---

## 3. Project Structure and Initialization

When starting a new game, use the `templates/new-game/` directory as a base.

### The Entry Point (`main.c`)
The recompiled game is hosted within a native Win32 wrapper. The initialization sequence is as follows:
1. **Memory Mapping**: `xbox_MemoryLayoutInit` maps the Xbox data sections to their original Virtual Addresses (VAs) using `CreateFileMapping` [templates/new-game/src/main.c:179-186]().
2. **Kernel HLE**: `xbox_kernel_init` and `xbox_kernel_bridge_init` set up the thunk table for kernel calls [templates/new-game/src/main.c:192-195]().
3. **Register Setup**: Global variables `g_esp`, `g_eax`, etc., are initialized to simulate the x86 CPU state [templates/runtime/recomp_types.h:91-92]().
4. **Execution**: The recompiled entry point is called [templates/new-game/src/main.c:215-215]().

### Memory and Register Model
Recompiled code does not use standard C variables for CPU state. Instead, it uses a global register model defined in `recomp_types.h`.

| Code Entity | Purpose | Implementation |
| :--- | :--- | :--- |
| `g_eax`, `g_ecx`, etc. | CPU Registers | `extern uint32_t` globals [templates/runtime/recomp_types.h:91-92]() |
| `XBOX_PTR(addr)` | VA Translation | `(uintptr_t)(uint32_t)(addr) + g_xbox_mem_offset` [templates/runtime/recomp_types.h:138-138]() |
| `MEM32(addr)` | Memory Access | Dereferencing a translated Xbox pointer [templates/runtime/recomp_types.h:143-143]() |
| `RECOMP_ICALL(va)` | Indirect Calls | Resolves `va` via `recomp_lookup` and calls the C function [templates/runtime/recomp_types.h:34-38]() |

*Sources: [templates/runtime/recomp_types.h:11-38](), [templates/new-game/src/main.c:1-31]()*

---

## 4. Iterative Debug Cycle

Static recompilation is rarely successful on the first attempt. Engineers must follow an iterative "Build and Crash" cycle.

### Diagnostic Tools
*   **VEH Handler**: A Vectored Exception Handler in `main.c` catches Access Violations (e.g., to GPU MMIO at `0xFD000000`) and prints the Xbox register state [templates/new-game/src/main.c:91-144]().
*   **ICALL Trace**: A ring buffer `g_icall_trace` stores the last 16 indirect call targets to help trace crashes in vtable dispatches [templates/runtime/recomp_types.h:109-118]().
*   **Manual Overrides**: `recomp_lookup_manual` in `recomp_manual.c` allows you to intercept specific VAs to fix lifter errors or stub unimplemented hardware calls [templates/new-game/src/recomp_manual.c:48-94]().

**Diagram: Debug and Dispatch Flow**
```mermaid
graph TD
    subgraph "Execution Loop"
        RECOMP["Recompiled Function"]
        ICALL["RECOMP_ICALL(target_va)"]
        FAIL["recomp_icall_fail_log"]
    end

    subgraph "Dispatch Logic (recomp_manual.c)"
        MANUAL["recomp_lookup_manual"]
        AUTO["recomp_lookup (Generated)"]
    end

    subgraph "Diagnostics"
        VEH["veh_handler (main.c)"]
        TRACE["g_icall_trace[16]"]
    end

    RECOMP --> ICALL
    ICALL -->|1. Check| MANUAL
    MANUAL -->|NULL| AUTO
    AUTO -->|NULL| FAIL
    FAIL --> TRACE
    RECOMP -->|Access Violation| VEH
    VEH -->|Print| TRACE
```

### Common Failure Patterns
1.  **Missing Kernel Ordinals**: If the game logs `[KERNEL] Unimplemented ordinal`, you must implement the function in `src/kernel/` and register it in `kernel_thunks.c` [CONTRIBUTING.md:45-59]().
2.  **MMIO Faults**: Access to `0xFD000000` (GPU) or `0xFE800000` (APU) must be routed through the `xbox_nv2a` or `xbox_apu` libraries via MMIO hooks [templates/new-game/src/main.c:103-105](), [src/apu/README.md:126-141]().
3.  **Indirect Call Failures**: If `recomp_icall_fail_log` triggers, a function pointer was not identified during the `disasm` phase. Add it to `recomp_manual.c` [templates/new-game/src/recomp_manual.c:109-122]().

*Sources: [templates/new-game/src/recomp_manual.c:1-123](), [docs/GETTING_STARTED.md:201-224](), [src/apu/README.md:94-107]()*

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/apu/CMakeLists.txt](src/apu/CMakeLists.txt)
- [src/apu/apu_mmio_hook.c](src/apu/apu_mmio_hook.c)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/audio/dsound_xbox.h](src/audio/dsound_xbox.h)
- [src/d3d/CMakeLists.txt](src/d3d/CMakeLists.txt)
- [src/d3d/d3d8_gl.c](src/d3d/d3d8_gl.c)
- [src/d3d/d3d8_vsh.c](src/d3d/d3d8_vsh.c)
- [src/d3d/d3d8_vsh.h](src/d3d/d3d8_vsh.h)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/input/xinput_device.c](src/input/xinput_device.c)
- [src/kernel/CMakeLists.txt](src/kernel/CMakeLists.txt)
- [src/platform/CMakeLists.txt](src/platform/CMakeLists.txt)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)

</details>



The `xboxrecomp` repository is divided into two primary architectural halves: a **Python toolchain** for static analysis and C code generation, and a **C runtime** comprising six static libraries that emulate the Xbox hardware and kernel environment on a host system [CONTRIBUTING.md:28-31]().

## Repository Layout

The repository is organized to separate the build-time transformation tools from the link-time runtime support.

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `tools/` | **Python Toolchain** | XBE parser, x86-to-C lifter, disassembly engine, and Ghidra integration scripts [CONTRIBUTING.md:30-30](). |
| `src/` | **C Runtime Libraries** | Source code for the six static libraries: `kernel`, `d3d`, `apu`, `dsound`, `input`, and `nv2a` [CONTRIBUTING.md:31-31](). |
| `templates/` | **Project Scaffolding** | A `new-game` template containing `main.c`, `recomp_manual.c`, and `CMakeLists.txt` for starting new ports [templates/new-game/src/main.c:1-31](). |
| `docs/` | **Documentation** | Technical specifications and architecture overviews. |
| `include/` | **Public Headers** | Umbrella headers like `xboxrecomp.h` for use by game projects [templates/new-game/src/main.c:40-40](). |

### Data Flow: XBE to Executable

The following diagram illustrates how the different components interact to produce a functional recompiled game.

**System Data Flow and Component Mapping**
```mermaid
graph TD
    subgraph "Python Toolchain (tools/)"
        A["XBE Binary"] --> B["xbe_parser.py"]
        B --> C["disasm/ (Capstone)"]
        C --> D["recomp/ (Lifter)"]
        D --> E["Generated C Code (src/recomp/gen/)"]
    end

    subgraph "C Runtime (src/)"
        F["xbox_kernel"]
        G["xbox_d3d8"]
        H["xbox_apu/dsound"]
        I["xbox_input"]
        J["xbox_nv2a"]
        K["platform (Win32/POSIX)"]
    end

    subgraph "Game Project (templates/new-game/)"
        E --> L["CMake Linker"]
        F & G & H & I & J & K --> L
        M["main.c (Entry Point)"] --> L
        N["recomp_manual.c (Overrides)"] --> L
        L --> O["Host Executable (.exe)"]
    end
    
    style E stroke-dasharray: 5 5
```
**Sources:** [CONTRIBUTING.md:26-33](), [templates/new-game/CMakeLists.txt:42-68]()

---

## Build System (CMake)

The project uses CMake 3.20+ to manage the build process [CONTRIBUTING.md:11-11](). The build system is designed to be cross-platform, supporting **Windows (Direct3D 11)** and **Linux (OpenGL 3.3 via SDL2)** [src/d3d/CMakeLists.txt:1-24]().

### Core Build Targets

The root `CMakeLists.txt` defines an umbrella target `xboxrecomp` that links all six runtime libraries, simplifying the configuration for game projects [templates/new-game/CMakeLists.txt:36-38]().

| Target | Library | Description |
| :--- | :--- | :--- |
| `xbox_kernel` | `src/kernel/` | High-Level Emulation (HLE) of the Xbox Kernel (NT-based) [CONTRIBUTING.md:43-59](). |
| `xbox_d3d8` | `src/d3d/` | Translates Xbox D3D8 commands to D3D11 (Win) or GL 3.3 (Linux) [src/d3d/CMakeLists.txt:5-24](). |
| `xbox_apu` | `src/apu/` | Emulates the MCPX Audio Processing Unit hardware [src/apu/apu_mmio_hook.c:1-15](). |
| `xbox_dsound` | `src/audio/` | Xbox-specific DirectSound implementation, linking to `xbox_apu` [src/audio/CMakeLists.txt:4-11](). |
| `xbox_input` | `src/input/` | Maps Xbox controllers to XInput (Win) or SDL2 (Linux) [templates/new-game/CMakeLists.txt:82-82](). |
| `xbox_nv2a` | `src/nv2a/` | Register-level simulation of the NV2A GPU [CONTRIBUTING.md:85-85](). |
| `platform` | `src/platform/` | Abstraction layer for Win32/POSIX primitives (threads, mutexes) [src/platform/CMakeLists.txt:4-10](). |

### Platform Abstraction

The `platform` target acts as an `INTERFACE` library on Windows, using the native `<windows.h>`. On Linux, it becomes a `STATIC` library implementing Win32 primitives via POSIX threads (`win32_compat.c`) [src/platform/CMakeLists.txt:8-27]().

---

## Game Project Structure

A game project links against the toolkit and provides the specific logic for the target title.

### Entry Point (`main.c`)
The `main.c` file orchestrates the initialization sequence:
1. **Memory Mapping:** `xbox_MemoryLayoutInit` maps the original XBE sections into the host's 32-bit address space [templates/new-game/src/main.c:178-186]().
2. **Kernel Bridge:** `xbox_kernel_init` sets up the HLE thunk table [templates/new-game/src/main.c:191-193]().
3. **VEH Handler:** Installs a Vectored Exception Handler (`veh_handler`) to catch access violations and dump the register state (`g_eax`, `g_esp`, etc.) [templates/new-game/src/main.c:91-144]().
4. **Execution:** Calls the recompiled `xbe_entry_point` [templates/new-game/src/main.c:75-75]().

### Manual Overrides (`recomp_manual.c`)
This file allows developers to intercept Xbox virtual addresses (VAs) before they hit the auto-generated dispatch table.
*   **`recomp_lookup_manual(uint32_t va)`**: Checked on every indirect call (`RECOMP_ICALL`). Returning a function pointer here overrides the lifted code [templates/new-game/src/recomp_manual.c:82-94]().
*   **ICALL Trace:** Maintains a ring buffer `g_icall_trace[16]` to assist in debugging "unknown target" crashes [templates/new-game/src/recomp_manual.c:24-37]().

### Generated Code Structure
The Python lifter outputs C files into `src/recomp/gen/`. These are compiled with specific MSVC flags like `/bigobj` due to their extreme size [templates/new-game/CMakeLists.txt:45-93]().

**Code Entity Relationship Diagram**
```mermaid
classDiagram
    class GameExecutable {
        +WinMain()
        +veh_handler()
    }
    class Runtime_Static_Libs {
        <<Library>>
        +xbox_kernel
        +xbox_d3d8
        +xbox_nv2a
    }
    class Recompiled_Code {
        <<Generated>>
        +xbe_entry_point()
        +sub_XXXXXXXX()
    }
    class Manual_Overrides {
        +recomp_lookup_manual()
        +recomp_icall_fail_log()
    }

    GameExecutable ..> Runtime_Static_Libs : links
    GameExecutable ..> Recompiled_Code : calls entry
    Recompiled_Code ..> Manual_Overrides : RECOMP_ICALL lookup
    Manual_Overrides ..> Recompiled_Code : can wrap/stub
    Recompiled_Code ..> Runtime_Static_Libs : calls HLE/HW
```
**Sources:** [templates/new-game/CMakeLists.txt:62-68](), [templates/new-game/src/recomp_manual.c:9-19](), [templates/new-game/src/main.c:148-193]()

**Sources:**
- `src/d3d/CMakeLists.txt:1-32`
- `src/platform/CMakeLists.txt:1-27`
- `src/audio/CMakeLists.txt:1-22`
- `src/apu/apu_mmio_hook.c:1-33`
- `templates/new-game/CMakeLists.txt:1-111`
- `templates/new-game/src/main.c:1-193`
- `templates/new-game/src/recomp_manual.c:1-123`
- `CONTRIBUTING.md:1-123`

---

# Page: Python Toolchain

# Python Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/01-xbe-parsing.md](docs/pipeline/01-xbe-parsing.md)
- [tools/README.md](tools/README.md)
- [tools/__init__.py](tools/__init__.py)

</details>



The **Python Toolchain** is a multi-stage pipeline designed to transform an opaque Xbox Executable (XBE) into human-readable, compilable C source code. This pipeline performs the heavy lifting of static analysis, function boundary detection, library identification, and instruction-level translation.

The toolchain is implemented as a series of Python modules located in the `tools/` directory [tools/__init__.py:1-7](). Each stage consumes the output of the previous stage, refining the metadata until the final C code is generated.

### Pipeline Architecture

The following diagram illustrates the data flow from the raw `default.xbe` through the five primary stages of the toolchain.

**Toolchain Pipeline Flow**
```mermaid
graph TD
    XBE["default.xbe"] --> P["1. xbe_parser"]
    P -- "Section Map & Kernel Thunks" --> D["2. disasm"]
    D -- "functions.json & xrefs.json" --> F["3. func_id"]
    F -- "Classified Function DB" --> R["4. recomp"]
    R -- "gen/*.c & gen/*.h" --> C["Compilable C Source"]
    
    G["5. Ghidra Integration"] -. "Symbol Names" .-> F
    G -. "Symbol Names" .-> R
```
*Sources: [tools/README.md:13-53]()*

---

### 1. XBE Parsing
The first stage, `tools.xbe_parser`, extracts structural metadata from the XBE file. It handles the decryption of header fields and maps the internal sections (e.g., `.text`, `.data`, `.rdata`) to their intended virtual addresses (VA) in the Xbox memory map [tools/README.md:57-73]().

*   **Key Responsibilities:**
    *   Decoding the entry point and kernel thunk table using XOR keys (`0xA8FC57AB` for retail) [docs/pipeline/01-xbe-parsing.md:75-94]().
    *   Extracting the XDK version and statically linked library stamps [tools/README.md:68-73]().
    *   Identifying the BSS region by comparing Raw Size vs. Virtual Size in the section table [docs/pipeline/01-xbe-parsing.md:135-136]().

For details, see [XBE Parsing](#2.1).

---

### 2. Disassembly Engine
The `tools.disasm` module performs static analysis on the executable sections identified by the parser. It uses the Capstone engine to convert raw bytes into x86 instructions and attempts to reconstruct the program's control flow [tools/README.md:92-106]().

*   **Key Responsibilities:**
    *   **Linear Sweep:** Identifying function prologues (e.g., `push ebp; mov ebp, esp`) [tools/README.md:108-108]().
    *   **Recursive Descent:** Following `call` and `jmp` targets to discover code unreachable by linear sweep [tools/README.md:109-109]().
    *   **Cross-Reference Tracking:** Building a comprehensive call graph (`xrefs.json`) [tools/README.md:110-117]().

For details, see [Disassembly Engine](#2.2).

---

### 3. Function Identification
The `tools.func_id` stage classifies the thousands of detected functions into logical categories. This is critical for the recompilation process, as library functions (like CRT or RenderWare) can often be handled differently than core game logic [tools/README.md:128-134]().

*   **Key Strategies:**
    *   **Signature Matching:** Identifying C Runtime (CRT) and XDK library functions [tools/README.md:146-147]().
    *   **Vtable Scanning:** Associating functions with C++ classes by analyzing virtual method tables [tools/README.md:149-149]().
    *   **Label Propagation:** Using known entry points to infer the names of child functions [tools/README.md:142-152]().

For details, see [Function Identification](#2.3).

---

### 4. x86-to-C Lifting
The core of the toolchain is `tools.recomp`. This module translates x86 machine code into equivalent C statements that operate on a virtual register state (e.g., `g_eax`, `g_esp`) [tools/README.md:167-174]().

*   **Key Responsibilities:**
    *   **Basic Block Construction:** Breaking functions into blocks terminated by control flow instructions.
    *   **Instruction Translation:** Mapping x86 opcodes to C macros (e.g., `push ebp` becomes `PUSH32(esp, g_seh_ebp)`) [tools/README.md:194-201]().
    *   **ICALL Emission:** Generating indirect call dispatchers for targets that cannot be determined statically [tools/README.md:123-125]().

For details, see [x86-to-C Lifting](#2.4).

---

### 5. Ghidra Integration
While the pipeline is automated, complex games require manual reverse engineering. The `tools/ghidra_naming` workflow allows developers to export symbol names and function boundaries from Ghidra and re-inject them into the Python toolchain [tools/README.md:213-218]().

*   **Key Responsibilities:**
    *   Exporting `.json` symbol maps from Ghidra projects.
    *   Overriding automated names in `functions.json` with descriptive, manually-vetted names.
    *   Seeding the disassembler with known function starts that automated analysis missed.

For details, see [Ghidra Integration and Naming Tools](#2.5).

---

### 6. XMV Video Demuxer
The `tools.xmv` module is a specialized utility for handling Xbox Media Video files. These are often stored in dedicated sections of the XBE or as external assets [tools/README.md:219-222]().

*   **Key Responsibilities:**
    *   Parsing XMV container headers.
    *   Demuxing video and audio streams for playback in the recompiled engine.

For details, see [XMV Video Demuxer](#2.6).

---

### Toolchain Data Entities

The following diagram maps the logical stages of the toolchain to the specific Python modules and data structures used in the codebase.

**Toolchain Code Association**
```mermaid
graph LR
    subgraph "Logic (Python Modules)"
        XBEP["tools.xbe_parser"]
        DIS["tools.disasm"]
        FID["tools.func_id"]
        REC["tools.recomp"]
    end

    subgraph "Data Entities (Code Objects)"
        HDR["XbeHeader"]
        SEC["XbeSection"]
        FNC["FunctionDatabase"]
        INST["InstructionTranslator"]
    end

    XBEP --> HDR
    XBEP --> SEC
    DIS --> FNC
    FID --> FNC
    REC --> INST
```
*Sources: [tools/__init__.py:1-7](), [tools/README.md:57-190]()*

### Summary of Output Artifacts

| Artifact | Generated By | Description |
| :--- | :--- | :--- |
| `functions.json` | `tools.disasm` | List of all detected function boundaries and metadata [tools/README.md:116-116](). |
| `xrefs.json` | `tools.disasm` | Global cross-reference map for calls and data access [tools/README.md:117-117](). |
| `recomp_*.c` | `tools.recomp` | The actual lifted C source code [tools/README.md:187-187](). |
| `recomp_dispatch.c`| `tools.recomp` | Binary-search table for resolving runtime indirect calls [tools/README.md:188-188](). |

*Sources: [tools/README.md:113-120](), [tools/README.md:184-191]()*

---

# Page: XBE Parsing

# XBE Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/formats/xbe.md](docs/formats/xbe.md)
- [docs/pipeline/01-xbe-parsing.md](docs/pipeline/01-xbe-parsing.md)
- [tools/disasm/__main__.py](tools/disasm/__main__.py)
- [tools/disasm/disasm.py](tools/disasm/disasm.py)
- [tools/recomp/config.py](tools/recomp/config.py)

</details>



The XBE (Xbox Executable) format is the native binary format for the original Microsoft Xbox. It serves as the primary input for the `xboxrecomp` pipeline. Parsing this format is the first stage of the Python toolchain, providing the necessary metadata (memory layout, entry points, and kernel dependencies) required for subsequent disassembly and lifting.

## XBE File Format Overview

An XBE file is structurally similar to the Windows Portable Executable (PE) format but tailored for the Xbox hardware and kernel environment. It uses a fixed base address, XOR-encoded sensitive fields, and statically linked library sections.

### Magic and Identification
Every valid XBE begins with the magic bytes `XBEH` (`0x48454258` in little-endian) at file offset `0x00` [[docs/formats/xbe.md:9-10]](). The primary executable for a game is typically found as `default.xbe` at the root of the Xbox disc image [[docs/formats/xbe.md:11-11]]().

### Header Layout
The XBE header contains critical offsets for locating sections and metadata. All multi-byte values are little-endian [[docs/pipeline/01-xbe-parsing.md:41-41]]().

| Offset | Size | Field | Description |
| :--- | :--- | :--- | :--- |
| `0x0000` | 4 | Magic | `XBEH` (`0x48454258`) [[docs/formats/xbe.md:19-19]]() |
| `0x0104` | 4 | BaseAddress | Virtual base address (always `0x00010000`) [[docs/formats/xbe.md:21-21]]() |
| `0x011C` | 4 | NumberOfSections | Count of section headers [[docs/formats/xbe.md:27-27]]() |
| `0x0120` | 4 | SectionHeadersAddress | VA of the section header array [[docs/formats/xbe.md:28-28]]() |
| `0x0128` | 4 | EntryPoint | Encoded entry point address [[docs/formats/xbe.md:30-30]]() |
| `0x0154` | 4 | KernelThunkAddress | Encoded kernel thunk table address [[docs/formats/xbe.md:41-41]]() |

Sources: [[docs/formats/xbe.md:17-49]](), [[docs/pipeline/01-xbe-parsing.md:49-66]]()

### Address Encoding
To prevent trivial tampering, the Entry Point and Kernel Thunk Table addresses are XOR-encoded using different keys for Retail and Debug builds.

| Field | Retail XOR Key | Debug XOR Key |
| :--- | :--- | :--- |
| **Entry Point** | `0xA8FC57AB` | `0x94859D4B` |
| **Kernel Thunk** | `0x5B6D40B6` | `0xEFB1F152` |

Sources: [[docs/formats/xbe.md:58-81]](), [[docs/pipeline/01-xbe-parsing.md:77-94]]()

## The Parsing Module (`tools.disasm.loader`)

The `tools.disasm.loader` module (often referred to as the XBE parser) is responsible for reading the raw binary and populating a `BinaryImage` object. This object acts as the single source of truth for the rest of the toolchain.

### Data Flow: XBE to BinaryImage

The following diagram illustrates how the `load_image` function transforms raw XBE data into structured objects used by the `Disassembler`.

**XBE Loading Sequence**
```mermaid
sequenceDiagram
    participant CLI as tools.disasm.__main__
    participant DIS as Disassembler
    participant LDR as tools.disasm.loader.load_image
    participant XBE as default.xbe

    CLI->>DIS: __init__(xbe_path)
    DIS->>LDR: load_image(xbe_path)
    LDR->>XBE: Read Magic (0x00)
    LDR->>XBE: Read Header (0x100-0x170)
    LDR->>LDR: Decode EntryPoint & KernelThunk
    LDR->>XBE: Read Section Headers
    LDR->>LDR: Create SectionInfo objects
    LDR->>LDR: Extract Kernel Imports (Ordinals)
    LDR-->>DIS: return BinaryImage
```
Sources: [[tools/disasm/disasm.py:84-90]](), [[tools/disasm/__main__.py:82-93]]()

### Section Management
XBE sections are defined by a 56-byte header containing the Virtual Address (VA), Virtual Size, Raw Address (file offset), and Raw Size [[docs/formats/xbe.md:88-96]](). 

*   **Code Sections**: Typically `.text`, but also named XDK libraries like `D3D`, `DSOUND`, and `XPP` [[docs/formats/xbe.md:131-137]]().
*   **Data Sections**: `.rdata` (read-only) and `.data` (initialized).
*   **BSS**: Represented by a `VirtualSize` larger than the `RawSize` in the `.data` section [[docs/pipeline/01-xbe-parsing.md:135-135]]().

The parser identifies these via `SectionInfo` objects, which the `Disassembler` uses to determine target ranges for linear sweep and recursive descent [[tools/disasm/disasm.py:119-131]]().

## Kernel Thunk Table

The Kernel Thunk Table is an array of 32-bit values. Each non-zero entry represents a kernel function imported by the game, encoded as `0x80000000 | ordinal` [[docs/pipeline/01-xbe-parsing.md:96-96]]().

During parsing, these ordinals are extracted and mapped to names (e.g., `NtCreateFile`, `Direct3DCreate8`). These names are then used by the `LabelManager` to seed the disassembly with known symbols [[tools/disasm/disasm.py:100-104]]().

**Entity Association: XBE Structures to Code**
```mermaid
graph TD
    subgraph "XBE Binary Space"
        HDR["XBE Header"]
        SEC_TBL["Section Table"]
        THUNK["Thunk Table"]
    end

    subgraph "Code Entity Space (tools.disasm)"
        BI["BinaryImage Class"]
        SI["SectionInfo Class"]
        LM["LabelManager"]
    end

    HDR -->|decoded EntryPoint| BI
    SEC_TBL --> SI
    SI -->|added to| BI
    THUNK -->|ordinals| LM
    LM -->|populate_kernel_labels| BI
```
Sources: [[tools/disasm/disasm.py:100-104]](), [[tools/disasm/loader.py:12-12]]()

## Configuration and Overrides

While the parser extracts most information automatically, certain behaviors are controlled via `tools/recomp/config.py`. This file defines the expected memory layout and provides helpers for address translation.

### Key Configuration Elements
*   **`SECTIONS`**: A hardcoded list of section mappings (name, VA, size, raw offset) used for validation or when headers are non-standard [[tools/recomp/config.py:10-31]]().
*   **`va_to_file_offset(va)`**: A utility function that iterates through known sections to map a virtual address back to the physical XBE file offset [[tools/recomp/config.py:43-48]]().
*   **`is_code_address(va)`**: Determines if a given address resides in an executable section. It explicitly includes library sections like `XIPS` even if they are marked non-executable in the XBE header [[tools/recomp/config.py:51-63]]().

Sources: [[tools/recomp/config.py:1-69]]()

---

# Page: Disassembly Engine

# Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/02-disassembly.md](docs/pipeline/02-disassembly.md)
- [tools/disasm/__init__.py](tools/disasm/__init__.py)
- [tools/disasm/__main__.py](tools/disasm/__main__.py)
- [tools/disasm/cache.py](tools/disasm/cache.py)
- [tools/disasm/disasm.py](tools/disasm/disasm.py)
- [tools/recomp/config.py](tools/recomp/config.py)

</details>



The Disassembly Engine is the core static analysis component of the `xboxrecomp` pipeline. It is responsible for transforming a raw Xbox Executable (XBE) into a structured, machine-readable representation of the code's control flow, data references, and functional boundaries. Unlike interactive tools like IDA Pro or Ghidra, the `tools.disasm` pipeline is designed for full automation, producing JSON artifacts that drive the subsequent lifting and recompilation stages [docs/pipeline/02-disassembly.md:3-5]().

## Pipeline Orchestration

The disassembly process is managed by the `Disassembler` class, which coordinates six distinct phases of analysis to ensure maximum code coverage and metadata accuracy.

### Disassembly Flow
The following diagram illustrates the data flow and phase transitions within the `Disassembler.run()` method.

**Disassembler Pipeline Flow**
```mermaid
graph TD
    subgraph "Phase 1: Initialization"
        A["Disassembler.run()"] --> B["load_image()"]
        B --> C["AnalysisCache.is_valid()"]
    end

    subgraph "Phase 2: Metadata"
        C -- "Miss" --> D["LabelManager"]
        D --> E["populate_kernel_labels()"]
        E --> F["extract_strings()"]
    end

    subgraph "Phase 3-4: Instruction Analysis"
        F --> G["DisasmEngine.linear_sweep()"]
        G --> H["build_xrefs()"]
    end

    subgraph "Phase 5-6: Structure Discovery"
        H --> I["FunctionDetector.detect_all()"]
        I --> J["DisasmEngine.recursive_descent()"]
        J --> K["OutputWriter.write_all()"]
    end

    C -- "Hit" --> K
```
Sources: [tools/disasm/disasm.py:60-185](), [tools/disasm/disasm.py:24-31]()

## Disassembly Strategies

The engine employs a hybrid approach to instruction discovery, combining the breadth of linear sweep with the precision of recursive descent [docs/pipeline/02-disassembly.md:92-100]().

### 1. Linear Sweep
The `DisasmEngine.linear_sweep()` method iterates through executable sections (e.g., `.text`, `XIPS`) and decodes every byte sequentially using the Capstone engine [tools/disasm/disasm.py:116-131](). While efficient for MSVC-compiled code, which typically lacks gaps between functions, this method is susceptible to misinterpreting embedded data as instructions [docs/pipeline/02-disassembly.md:31-51]().

### 2. Recursive Descent
To validate the linear sweep, `DisasmEngine.recursive_descent()` follows the Control Flow Graph (CFG) starting from known entry points, such as the XBE entry point and detected function starts [tools/disasm/disasm.py:172-179](). This phase ensures that the instructions are reachable and helps resolve ambiguities caused by variable-length x86 instructions [docs/pipeline/02-disassembly.md:53-86]().

Sources: [tools/disasm/disasm.py:116-138](), [tools/disasm/disasm.py:170-184](), [docs/pipeline/02-disassembly.md:31-100]()

## Core Components

### DisasmEngine
The low-level interface to the [Capstone disassembly framework](https://www.capstone-engine.org/). It is configured for `CS_ARCH_X86` and `CS_MODE_32` with detailed operand information enabled [docs/pipeline/02-disassembly.md:11-21](). It provides the primary methods for instruction decoding and reachability analysis [tools/disasm/disasm.py:116]().

### LabelManager
Maintains a database of symbolic names. It is pre-populated with:
* **Kernel Imports:** Labels derived from the XBE's kernel thunk table [tools/disasm/disasm.py:102]().
* **Entry Point:** The primary execution start address [tools/disasm/disasm.py:101]().
* **Strings:** Locations of ASCII/Unicode strings extracted from data sections [tools/disasm/disasm.py:107-108]().

### XRefTracker
Built via `build_xrefs()`, this component tracks relationships between code and data [tools/disasm/disasm.py:142](). It categorizes references into types such as `Code->Code` (calls/jumps), `Code->Data` (reads/writes), and `Data->Code` (function pointers/vtables) [docs/pipeline/02-disassembly.md:166-174]().

### FunctionDetector
Identifies function boundaries using multiple heuristics:
* **Call Target Analysis:** Addresses targeted by `0xE8` (near call) instructions [docs/pipeline/02-disassembly.md:106-114]().
* **Prologue Pattern Matching:** Scans for standard MSVC prologues (e.g., `push ebp; mov ebp, esp`) or FPO (Frame Pointer Omission) patterns [docs/pipeline/02-disassembly.md:116-146]().
* **Seed Functions:** Allows external entry points (like vtable thunks identified in `func_id`) to be fed back into the detector [tools/disasm/disasm.py:156-158]().

Sources: [tools/disasm/disasm.py:100-112](), [tools/disasm/disasm.py:141-169](), [docs/pipeline/02-disassembly.md:102-175]()

## Data Modeling and Persistence

The disassembly results are persisted as JSON artifacts to allow the `recomp` lifter to operate without re-running the heavy analysis.

### Output Artifacts
| File | Content Description |
| :--- | :--- |
| `functions.json` | List of detected functions, their start/end addresses, and detection metadata. |
| `xrefs.json` | Comprehensive map of all cross-references by address and type. |
| `labels.json` | Mapping of virtual addresses to symbolic names (Kernel, Strings, etc.). |
| `strings.json` | Catalog of all strings found in the binary. |
| `summary.json` | Statistics regarding instruction coverage and function counts. |

Sources: [tools/disasm/cache.py:87-90](), [docs/pipeline/02-disassembly.md:3-5]()

### AnalysisCache
To speed up the iterative development cycle, `AnalysisCache` uses SHA-256 hashing of the input XBE and any auxiliary analysis JSONs [tools/disasm/cache.py:50-59](). If the hashes and configuration flags (like `--text-only`) match a previous run, the engine skips analysis and loads cached results [tools/disasm/cache.py:61-95]().

**Cache Validation Logic**
```mermaid
graph TD
    node_start["Check Cache"] --> node_hash_xbe["_hash_file(xbe_path)"]
    node_hash_xbe --> node_cmp_xbe{"XBE Hash Match?"}
    node_cmp_xbe -- "Yes" --> node_hash_json["_hash_file(analysis_json)"]
    node_hash_json --> node_cmp_json{"JSON Hash Match?"}
    node_cmp_json -- "Yes" --> node_check_files{"Required Files Exist?"}
    node_check_files -- "Yes" --> node_valid["is_valid = True"]
    node_cmp_xbe -- "No" --> node_invalid["is_valid = False"]
    node_cmp_json -- "No" --> node_invalid
    node_check_files -- "No" --> node_invalid
```
Sources: [tools/disasm/cache.py:18-25](), [tools/disasm/cache.py:61-95]()

## Configuration and Constraints

The engine relies on `tools.recomp.config` for XBE-specific memory layouts.
* **`SECTIONS`**: Defines the virtual address to file offset mapping for the target XBE (e.g., Xbox Dashboard 3944) [tools/recomp/config.py:10-31]().
* **`is_code_address(va)`**: Determines if a virtual address resides within an executable section, including XDK library sections like `XIPS` which may be marked non-executable in the XBE header but contain code [tools/recomp/config.py:51-63]().

Sources: [tools/recomp/config.py:1-69]()

---

# Page: Function Identification

# Function Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/03-function-id.md](docs/pipeline/03-function-id.md)
- [tools/func_id/identify.py](tools/func_id/identify.py)
- [tools/func_id/vtable_scanner.py](tools/func_id/vtable_scanner.py)

</details>



The Function Identification pipeline (`tools.func_id`) is a multi-stage analysis system designed to classify and name the tens of thousands of subroutines found in an Xbox executable. A typical game like *Burnout 3* contains over 22,000 functions, comprising a mixture of game-specific logic, the C Runtime (CRT), RenderWare engine components, and the Xbox Development Kit (XDK) library code [docs/pipeline/03-function-id.md:5-7]().

The pipeline transforms a flat list of anonymous `sub_XXXXXXXX` addresses into a structured database of named functions, categorized by library and confidence score. This allows the recompiler to prioritize game code, replace CRT math with native host calls, and provide meaningful diagnostics during crashes [docs/pipeline/03-function-id.md:9-12]().

## Pipeline Orchestration

The identification process is managed by `tools.func_id.identify.run`, which executes six distinct phases to incrementally build the function database [tools/func_id/identify.py:23-44]().

### Identification Data Flow

```mermaid
graph TD
    subgraph "Input Space"
        A["functions.json"]
        B["strings.json"]
        C["xrefs.json"]
        D["XBE Binary"]
    end

    subgraph "tools.func_id.identify"
        E["Phase 1: imm_scanner"]
        F["Phase 2: rw_identifier"]
        G["Phase 3: crt_identifier"]
        H["Phase 3b: stub_classifier"]
        I["Phase 4: clustering.propagate_labels"]
        J["Phase 5: vtable_scanner"]
    end

    subgraph "Output Space"
        K["identified_functions.json"]
        L["vtable_map.json"]
    end

    A & B & C & D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K & L
```
**Sources:** [tools/func_id/identify.py:46-176]()

## Core Identification Strategies

### 1. CRT Signature Matching
The Xbox XDK links a static C Runtime (MSVC-based). These functions exhibit stable byte patterns across different games using the same XDK version [docs/pipeline/03-function-id.md:14-18](). The `crt_identifier` reads the first 32 bytes of a function and compares them against a database of known signatures using prefix matching [docs/pipeline/03-function-id.md:43-47]().

**Sources:** [tools/func_id/crt_identifier.py](), [docs/pipeline/03-function-id.md:22-33]()

### 2. RenderWare String Association
RenderWare (RW) engine functions are identified by scanning for references to debug strings or API names. If a function references a string like `"RwEngineInit"`, it is classified as that specific RW function [docs/pipeline/03-function-id.md:55-66]().
*   **Prefixes:** `Rw` (Core), `Rp` (Plugins), `Rt` (Toolkits), `Rs` (Schemes) [docs/pipeline/03-function-id.md:68-72]().

**Sources:** [tools/func_id/rw_identifier.py](), [tools/func_id/identify.py:79-81]()

### 3. Vtable Scanning and Constructor Detection
The `vtable_scanner` searches data sections (`.rdata`, `.data`) for arrays of consecutive code pointers [tools/func_id/vtable_scanner.py:4-6](). 

*   **Vtable Discovery:** Identifies sequences of at least 3 pointers targeting the `.text` section [tools/func_id/vtable_scanner.py:29-30]().
*   **Thunk Detection:** Discovers valid code entry points that are only referenced by vtables (and thus missed by standard disassembly) [tools/func_id/vtable_scanner.py:8-10]().
*   **Constructor Identification:** Searches for functions that write a discovered vtable address to an offset (usually `[ecx]`), identifying the class constructor [tools/func_id/vtable_scanner.py:101-102](), [docs/pipeline/03-function-id.md:118-124]().

**Sources:** [tools/func_id/vtable_scanner.py:33-140](), [docs/pipeline/03-function-id.md:90-114]()

### 4. Stub and Thunk Classification
`stub_classifier` detects trivial functions to reduce call-graph complexity:
*   **Direct Thunks:** Single `jmp` instructions (tail calls) [docs/pipeline/03-function-id.md:132-135]().
*   **Getter Stubs:** Simple `mov eax, [ecx+N]` patterns [docs/pipeline/03-function-id.md:137-141]().
*   **Trivial Returns:** `xor eax, eax; ret` [docs/pipeline/03-function-id.md:143-147]().

**Sources:** [tools/func_id/stub_classifier.py](), [tools/func_id/identify.py:102]()

## Label Propagation
Once high-confidence "seeds" are identified (CRT, RW, Vtables), the `clustering.propagate_labels` module spreads these labels through the call graph.

### Propagation Logic
1.  **Caller/Callee Proximity:** If a function's neighbors in the call graph belong to a specific library (e.g., RenderWare), the function is likely part of that library [docs/pipeline/03-function-id.md:155-157]().
2.  **Cluster Proximity:** MSVC tends to place functions from the same source file contiguously. Labels are propagated to adjacent unidentified functions in the binary [docs/pipeline/03-function-id.md:74-78]().

**Sources:** [tools/func_id/clustering.py](), [tools/func_id/identify.py:115-118]()

## Implementation Details

### Mapping Binary to Logic
The following diagram illustrates how raw XBE data and disassembly artifacts are mapped to high-level identification entities.

```mermaid
classDiagram
    class XbeBinary {
        +bytes data
        +Section[] sections
    }
    class FunctionEntry {
        +string start_va
        +string name
        +string category
    }
    class VTable {
        +uint32 address
        +uint32[] entries
        +string class_id
    }
    class ImmScanner {
        +scan_immediate_refs()
    }
    class VTableScanner {
        +scan_vtables()
        +_find_constructors()
    }

    XbeBinary --> VTableScanner : "Scanned by"
    VTableScanner --> VTable : "Produces"
    VTable --> FunctionEntry : "Classifies via index"
    ImmScanner --> FunctionEntry : "Enriches with Xrefs"
```
**Sources:** [tools/func_id/vtable_scanner.py:33-50](), [tools/func_id/identify.py:50-72]()

### Key Data Structures

| Structure | File | Description |
| :--- | :--- | :--- |
| `imm_refs` | `imm_scanner.py` | Map of immediate values found in instructions to the functions that use them. |
| `vtable_results` | `vtable_scanner.py` | Dictionary mapping function addresses to vtable indices and class IDs [tools/func_id/vtable_scanner.py:108-124](). |
| `rw_results` | `rw_identifier.py` | Map of addresses to RenderWare function names derived from strings. |
| `stub_results` | `stub_classifier.py` | Map of addresses to stub types (thunk, getter, etc.). |

**Sources:** [tools/func_id/identify.py:65-102](), [tools/func_id/vtable_scanner.py:108-140]()

---

# Page: x86-to-C Lifting

# x86-to-C Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/formats/kernel-exports.md](docs/formats/kernel-exports.md)
- [docs/pipeline/04-lifting.md](docs/pipeline/04-lifting.md)
- [docs/technical/indirect-calls.md](docs/technical/indirect-calls.md)
- [docs/technical/register-model.md](docs/technical/register-model.md)
- [docs/technical/seh-handling.md](docs/technical/seh-handling.md)
- [templates/runtime/kernel_stubs.h](templates/runtime/kernel_stubs.h)
- [tools/recomp/lifter.py](tools/recomp/lifter.py)
- [tools/recomp/translator.py](tools/recomp/translator.py)

</details>



The core of the `xboxrecomp` pipeline is the static translation of x86 machine code into equivalent C source code. This process, performed by the `tools.recomp` module, converts an XBE's executable sections into a compilable C project that reproduces the original game's logic on a modern host.

## Overview

The lifter operates at the function level, transforming disassembled x86 instructions into C statements that manipulate a simulated CPU state. For complex binaries like *Burnout 3*, this results in millions of lines of C code across hundreds of files [docs/pipeline/04-lifting.md:7-8](). The translation is mechanical, ensuring exact semantics are preserved so the native host compiler (MSVC/GCC) can perform final optimizations [docs/pipeline/04-lifting.md:9-10]().

### Data Flow and Architecture

The lifting process is orchestrated by the `FunctionTranslator` and `Lifter` classes.

| Component | Role |
| :--- | :--- |
| `FunctionTranslator` | Manages function-level disassembly, basic block discovery, and file emission [tools/recomp/translator.py:93-94](). |
| `Lifter` | Translates individual instructions and multi-instruction patterns (like `cmp`+`jcc`) into C [tools/recomp/lifter.py:2-5](). |
| `recomp_types.h` | Provides macros (`MEM32`, `PUSH32`, `SET_LO8`) that define the runtime's memory and register model [tools/recomp/translator.py:11](). |

**Sources:** [tools/recomp/translator.py:1-12](), [tools/recomp/lifter.py:1-15](), [docs/pipeline/04-lifting.md:1-10]()

## The Register and Memory Model

To ensure correctness, the lifter maps the x86 architecture to C variables and macros.

### Register Mapping
The x86 general-purpose registers are mapped to C globals to allow cross-function parameter passing and implicit state sharing common in optimized Xbox code [docs/pipeline/04-lifting.md:39-44]().

*   **Global Registers:** `eax`, `ecx`, `edx`, `ebx`, `esi`, `edi`, and `esp` are defined as `extern uint32_t` globals [docs/technical/register-model.md:17-33]().
*   **Local Register:** `ebp` is the only register treated as a local variable within each C function to support Frame Pointer Omission (FPO) without state corruption [docs/technical/register-model.md:59-63]().
*   **Sub-register Access:** Macros like `LO8`, `HI8`, and `SET_LO16` are used to access 8-bit and 16-bit portions of the 32-bit registers [tools/recomp/lifter.py:35-42]().

### Memory Access
All memory operations use the `XBOX_PTR` macro, which adds a runtime offset (`g_xbox_mem_offset`) to the 32-bit Xbox virtual address [docs/pipeline/04-lifting.md:63-71]().
*   `MEM8(addr)`, `MEM16(addr)`, `MEM32(addr)`: Read/write access to the simulated Xbox address space [tools/recomp/lifter.py:13-14]().
*   **Stack Simulation:** `PUSH32` and `POP32` macros manipulate `g_esp` and perform memory writes/reads to the stack region in Xbox RAM [docs/technical/register-model.md:137-147]().

**Sources:** [docs/pipeline/04-lifting.md:12-98](), [docs/technical/register-model.md:1-120](), [tools/recomp/lifter.py:25-161]()

## Lifting Implementation

The `Lifter` class implements the translation logic. It converts x86 operands (registers, immediates, memory displacements) into C expressions.

### Basic Block Construction
The `FunctionTranslator` uses the disassembler to partition a function into basic blocks. It identifies "leaders" (targets of jumps or instructions following branches) to define block boundaries [tools/recomp/translator.py:178-181]().

### Instruction Translation Patterns
The lifter identifies common x86 patterns and emits optimized C:

| x86 Instruction | C Translation |
| :--- | :--- |
| `mov eax, [ecx+0x10]` | `eax = MEM32(ecx + 0x10);` |
| `lea eax, [ecx+edx*4]` | `eax = ecx + edx * 4;` |
| `push ebx` | `PUSH32(esp, ebx);` |
| `cmp eax, 0` / `jz loc` | `if (CMP_EQ(eax, 0)) goto loc_...;` |
| `imul eax, edx` | `eax = (int32_t)eax * (int32_t)edx;` |

**Sources:** [tools/recomp/lifter.py:166-190](), [docs/pipeline/04-lifting.md:100-185]()

### Flag-State Tracking and Optimization
The lifter tracks which instructions modify CPU flags (EFLAGS) [tools/recomp/lifter.py:193-197](). Rather than simulating the entire EFLAGS register, it uses a pattern-matching system to combine `cmp`/`test` instructions with their subsequent `jcc` (conditional jump) [docs/pipeline/04-lifting.md:185-198]().
*   **`COND_MAP`**: A dictionary mapping x86 condition codes (e.g., `je`, `jb`, `jl`) to C macros like `CMP_EQ`, `CMP_B`, or `TEST_Z` [tools/recomp/lifter.py:166-190]().

## Indirect Call (ICALL) Dispatch

Indirect calls (vtable methods, function pointers) are the most complex aspect of lifting. These are emitted as `RECOMP_ICALL(target_va)` [docs/technical/indirect-calls.md:29-31]().

### The 3-Tier Lookup System
The `RECOMP_ICALL` macro executes a prioritized search to find the native C function corresponding to an Xbox virtual address:
1.  **Tier 1: Manual Overrides:** Hand-written C functions (e.g., for GPU-related code) [docs/technical/indirect-calls.md:62-75]().
2.  **Tier 2: Auto-Dispatch Table:** A binary search over the `g_dispatch_table`, which contains entries for all 22k+ recompiled functions [docs/technical/indirect-calls.md:78-112]().
3.  **Tier 3: Kernel Bridge:** Maps synthetic VAs (0xFE000000+) to HLE kernel implementations [docs/technical/indirect-calls.md:114-129]().

### Stack Safety (`RECOMP_ICALL_SAFE`)
If an ICALL lookup fails, the stack pointer (`g_esp`) could leak if arguments were pushed but the callee never ran. The `_fixup_icall_esp_save` function in the translator inserts logic to save `g_esp` before argument pushes and restore it if the lookup fails [tools/recomp/translator.py:22-44](), [docs/technical/indirect-calls.md:152-161]().

**Sources:** [docs/technical/indirect-calls.md:1-185](), [tools/recomp/translator.py:22-90]()

## Special Handling: SEH and FPU

### SEH Bridge
Xbox uses Structured Exception Handling (SEH) via `__SEH_prolog`. Since `ebp` is local to each C function, a global bridge `g_seh_ebp` is used to transfer the frame pointer from the prolog helper to the caller [docs/technical/seh-handling.md:28-64]().

### FPU and SSE
Floating-point operations are lifted using a simulated stack for x87 FPU instructions or direct C floating-point types for SSE (`comiss`, `ucomiss`) [tools/recomp/lifter.py:10-11](), [tools/recomp/lifter.py:196-197]().

**Sources:** [docs/technical/seh-handling.md:1-96](), [tools/recomp/lifter.py:1-15]()

## Translation Pipeline Diagram

The following diagram illustrates the relationship between the `FunctionTranslator`, `Lifter`, and the resulting C code artifacts.

### Lifting Process Overview
```mermaid
graph TD
    subgraph "tools.recomp.translator"
        FT["FunctionTranslator"]
        BB["Basic Block Builder"]
    end

    subgraph "tools.recomp.lifter"
        L["Lifter"]
        PM["Pattern Matcher (cmp+jcc)"]
    end

    XBE["XBE Raw Bytes"] --> FT
    FT --> BB
    BB -->|"Instructions"| L
    L --> PM
    PM -->|"C Statements"| FT
    FT -->|"recomp_*.c"| Out["Generated C Files"]
    
    subgraph "Code Entities"
        FT_Code["FunctionTranslator Class"]
        L_Code["Lifter Class"]
        RE["recomp_types.h Macros"]
    end

    FT -.-> FT_Code
    L -.-> L_Code
    Out -.-> RE
```
**Sources:** [tools/recomp/translator.py:93-111](), [tools/recomp/lifter.py:1-20](), [docs/pipeline/04-lifting.md:1-12]()

### Indirect Call Flow
```mermaid
graph TD
    subgraph "Runtime Dispatch (ICALL)"
        M["RECOMP_ICALL Macro"]
        T1["recomp_lookup_manual"]
        T2["recomp_lookup (Binary Search)"]
        T3["recomp_lookup_kernel"]
    end

    M --> T1
    T1 -->|"Found"| Exec["Execute C Function"]
    T1 -->|"Not Found"| T2
    T2 -->|"Found"| Exec
    T2 -->|"Not Found"| T3
    T3 -->|"Found"| Exec
    T3 -->|"Not Found"| Fail["Pop Stack & Return 0"]

    subgraph "Code Entities"
        DispatchTable["g_dispatch_table"]
        KB["kernel_bridge.c"]
    end

    T2 --> DispatchTable
    T3 --> KB
```
**Sources:** [docs/technical/indirect-calls.md:29-129](), [tools/recomp/translator.py:22-44]()

## Output Generation
The `FunctionTranslator` generates split output files to manage the massive amount of C code. It uses classification data to group functions by their original module or source file if known [tools/recomp/translator.py:186-189](). Each generated file includes `recomp_types.h` and defines `RECOMP_GENERATED_CODE` to enable register aliases [docs/technical/register-model.md:90-103]().

**Sources:** [tools/recomp/translator.py:185-200](), [docs/technical/register-model.md:88-103]()

---

# Page: Ghidra Integration and Naming Tools

# Ghidra Integration and Naming Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/ghidra_naming/README.md](tools/ghidra_naming/README.md)
- [tools/ghidra_naming/extract_for_ghidra.py](tools/ghidra_naming/extract_for_ghidra.py)
- [tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py](tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py)
- [tools/ghidra_naming/ghidra_scripts/SeedFunctions.py](tools/ghidra_naming/ghidra_scripts/SeedFunctions.py)
- [tools/ghidra_naming/ghidra_scripts/SetAnalysisOptions.java](tools/ghidra_naming/ghidra_scripts/SetAnalysisOptions.java)
- [tools/ghidra_naming/merge_names.py](tools/ghidra_naming/merge_names.py)
- [tools/ghidra_naming/run_ghidra.sh](tools/ghidra_naming/run_ghidra.sh)

</details>



The `xboxrecomp` pipeline includes a dedicated workflow for integrating Ghidra to recover meaningful function names and symbols from Xbox XBE binaries. Because retail Xbox binaries are typically stripped of symbols, this integration leverages Ghidra's **Function ID (FidDb)** to identify statically linked library code (such as the Microsoft Visual C++ CRT and XDK helpers) and propagates those names back into the recompiler's database.

## Overview and Data Flow

The integration operates as a "headless" pipeline that converts an XBE into a format Ghidra can ingest, runs automated analysis, and exports the results into JSON maps compatible with the `tools/disasm` and `tools/recomp` stages.

### System Data Flow: Binary to Meaningful Names

This diagram illustrates how code entities move from the raw XBE through Ghidra and back into the `LabelManager` space of the recompiler.

**Naming Toolchain Flow**
```mermaid
graph TD
    XBE["default.xbe"] --> EFG["extract_for_ghidra.py"]
    EFG --> FLAT["xbe_flat.bin (Raw Binary)"]
    
    subgraph "Ghidra Headless Environment"
        GH["analyzeHeadless.bat"]
        SAO["SetAnalysisOptions.java"]
        SF["SeedFunctions.py (Optional)"]
        EXN["ExportXbeNames.py"]
        
        FLAT --> GH
        GH --> SAO
        SAO --> SF
        SF --> EXN
    end
    
    EXN --> EX_FUN["export/functions.json"]
    EXN --> EX_SYM["export/symbols.json"]
    
    EX_FUN --> MN["merge_names.py"]
    EX_SYM --> MN
    
    MN --> GN["ghidra_names.json"]
    MN -- "--apply" --> FN["tools/disasm/output/functions.json"]
```
Sources: [tools/ghidra_naming/README.md:1-26](), [tools/ghidra_naming/run_ghidra.sh:1-125]()

## Image Preparation

Ghidra 12.0.3 does not include a native XBE loader. To ensure address parity between Ghidra and the recompiler, the `extract_for_ghidra.py` script creates a **flat raw image** of the executable.

### `extract_for_ghidra.py`
This script uses the project's `XBEParser` [tools/ghidra_naming/extract_for_ghidra.py:32-43]() to:
1.  Read the XBE section table.
2.  Calculate the span from the `base_address` (typically `0x00010000`) to the end of the highest loadable section [tools/ghidra_naming/extract_for_ghidra.py:47-62]().
3.  Place raw bytes from each section at their respective offsets `(VA - base_address)` [tools/ghidra_naming/extract_for_ghidra.py:66-76]().
4.  Zero-fill gaps between sections to maintain relative addressing.

By importing this as a raw binary at `0x00010000`, Ghidra VAs match the recompiler's `functions.json` start addresses exactly [tools/ghidra_naming/extract_for_ghidra.py:11-13]().

Sources: [tools/ghidra_naming/extract_for_ghidra.py:5-18](), [tools/ghidra_naming/extract_for_ghidra.py:40-117]()

## Ghidra Automation Scripts

The integration relies on three primary scripts located in `tools/ghidra_naming/ghidra_scripts/`.

### 1. Analysis Configuration (`SetAnalysisOptions.java`)
This pre-analysis script forces specific analyzers ON to maximize symbol recovery from stripped binaries. Key analyzers include:
*   **Function ID**: Matches code against Ghidra's bundled `vsOlder_x86` and `vs20xx` databases to identify CRT functions like `malloc`, `sprintf`, and `_alldiv` [tools/ghidra_naming/ghidra_scripts/SetAnalysisOptions.java:6-7]().
*   **Windows x86 PE RTTI Analyzer**: Recovers class names and vtable structures [tools/ghidra_naming/ghidra_scripts/SetAnalysisOptions.java:10]().
*   **Decompiler Parameter ID**: Refines function signatures based on data flow analysis [tools/ghidra_naming/ghidra_scripts/SetAnalysisOptions.java:11]().

### 2. Function Seeding (`SeedFunctions.py`)
This optional script pre-creates Ghidra functions at all entry points previously identified by the `tools/disasm` pipeline [tools/ghidra_naming/ghidra_scripts/SeedFunctions.py:5-8](). While it increases coverage, it is disabled by default as it can occasionally perturb FidDb hashing [tools/ghidra_naming/README.md:78-84]().

### 3. Data Export (`ExportXbeNames.py`)
A Jython script that iterates over the analyzed program to produce three JSON artifacts:
*   **`functions.json`**: Contains `address`, `name`, `signature`, and `calling_convention` [tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py:4-5]().
*   **`symbols.json`**: Exports the full symbol table including namespaces and source types [tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py:6]().
*   **`decompiled.json`**: (Optional) Contains the decompiled C source for each function, used for manual reference [tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py:7]().

Sources: [tools/ghidra_naming/ghidra_scripts/SetAnalysisOptions.java:1-69](), [tools/ghidra_naming/ghidra_scripts/SeedFunctions.py:1-99](), [tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py:1-200]()

## Name Merging and Sanitization

The `merge_names.py` script processes the raw Ghidra exports into a clean mapping for the recompiler.

### Filtering and Sanitization Logic
Ghidra generates many placeholder names (e.g., `FUN_`, `LAB_`, `DAT_`) that are not useful for the final C source. The script applies the following rules:
*   **Placeholder Exclusion**: Drops any name starting with prefixes defined in `PLACEHOLDER_PREFIXES` [tools/ghidra_naming/merge_names.py:50-67]().
*   **C Identifier Compliance**: Sanitizes names by replacing non-alphanumeric characters with underscores and ensuring no leading digits [tools/ghidra_naming/merge_names.py:136-157]().
*   **Keyword Protection**: Appends the address to any name that conflicts with a C/C++ keyword (e.g., `default` becomes `default_00012345`) [tools/ghidra_naming/merge_names.py:87-93]().

### Source Classification
Recovered names are classified into buckets to help developers understand the source of the metadata:

| Bucket | Source Description |
| :--- | :--- |
| `fidb/library` | Named via Function ID or Library Identification [tools/ghidra_naming/merge_names.py:171-173]() |
| `rtti` | Class/vftable names derived from RTTI analysis [tools/ghidra_naming/merge_names.py:164-168]() |
| `demangled` | Names recovered from MSVC mangled symbols [tools/ghidra_naming/merge_names.py:167]() |
| `symbol` | Other user-defined or imported symbols [tools/ghidra_naming/merge_names.py:174]() |

Sources: [tools/ghidra_naming/merge_names.py:12-25](), [tools/ghidra_naming/merge_names.py:113-175]()

## Implementation Mapping

The following diagram maps the Python classes and scripts to their roles in the "Code Entity Space."

**Ghidra Integration Entity Map**
```mermaid
classDiagram
    class XBEParser {
        +parse()
        +data: bytes
    }
    class extract_for_ghidra {
        +build(xbe_path, out_dir)
        +image: bytearray
    }
    class ExportXbeNames {
        +export_functions(program, out_dir)
        +export_symbols(program, out_dir)
        +export_decompiled(program, out_dir)
    }
    class merge_names {
        +is_placeholder(name)
        +sanitize(name)
        +build_map(export_dir)
    }

    extract_for_ghidra ..> XBEParser : uses to find sections
    ExportXbeNames ..> GhidraAPI : interacts with ProgramDB
    merge_names ..> ExportXbeNames : consumes JSON outputs
```

Sources: [tools/ghidra_naming/extract_for_ghidra.py:32-43](), [tools/ghidra_naming/ghidra_scripts/ExportXbeNames.py:55-191](), [tools/ghidra_naming/merge_names.py:113-184]()

---

# Page: XMV Video Demuxer

# XMV Video Demuxer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/xmv/__init__.py](tools/xmv/__init__.py)
- [tools/xmv/__main__.py](tools/xmv/__main__.py)
- [tools/xmv/xmv_demux.py](tools/xmv/xmv_demux.py)

</details>



The `tools.xmv` module provides a specialized parser and demuxer for Xbox Media Video (XMV) files, the standard Full Motion Video (FMV) container format used by original Xbox games. These files typically contain WMV2 video streams and audio encoded with Xbox ADPCM or WMA [tools/xmv/xmv_demux.py:4-6]().

## Overview

The XMV format is a packet-based container. A unique characteristic of XMV is that while it uses WMV2 video, the bitstream is stored in little-endian format, unlike standard WMV2 which is big-endian [tools/xmv/xmv_demux.py:5-6](). The `tools.xmv` module handles the extraction of these streams and provides utilities to convert them into modern formats like MP4 via FFmpeg [tools/xmv/__main__.py:9-11]().

### Supported Codecs
The demuxer recognizes several Xbox-specific audio compression tags:
| Tag | Codec Name |
| :--- | :--- |
| `0x0069` | Xbox ADPCM |
| `0x0161` | WMAv2 |
| `0x0162` | WMA Pro |
| `0x0011` | IMA ADPCM |

Sources: `[tools/xmv/xmv_demux.py:56-63]()`

## System Architecture

The demuxer is structured into three primary layers: the file parser, the packet/frame extractor, and the CLI frontend.

### Data Flow: XMV Parsing to Conversion
The following diagram illustrates how the `XMVFile` class orchestrates the parsing of the binary data into high-level Python objects.

**XMV Demuxing Logic Flow**
```mermaid
graph TD
    subgraph "File Level"
        A["XMVFile(path)"] --> B["_parse_header()"]
        B --> C["_parse_packets()"]
    end

    subgraph "Container Entities"
        C --> D["XMVPacket"]
        D --> E["XMVVideoFrame"]
        D --> F["XMVAudioTrack"]
    end

    subgraph "Output Operations"
        G["xmv_info()"]
        H["xmv_extract()"]
        I["xmv_convert()"]
    end

    D -.-> G
    E -.-> H
    E -.-> I
```
Sources: `[tools/xmv/xmv_demux.py:123-176]()`, `[tools/xmv/__main__.py:53-60]()`

## Implementation Details

### XMV File Header
The file begins with a header identified by the magic string `xobX` (Xbox backwards) [tools/xmv/xmv_demux.py:132](). This header defines the video dimensions, duration, and the properties of all audio tracks present in the file.

| Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `+0x0C` | `char[4]` | `magic` | Must be `xobX` |
| `+0x10` | `uint32` | `version` | Version (usually 2 or 4) |
| `+0x14` | `uint32` | `width` | Video width in pixels |
| `+0x18` | `uint32` | `height` | Video height in pixels |
| `+0x20` | `uint16` | `audio_track_count` | Number of audio streams |

Sources: `[tools/xmv/xmv_demux.py:12-21]()`, `[tools/xmv/xmv_demux.py:138-160]()`

### Packet Structure
XMV files are composed of repeated `XMVPacket` structures. Each packet contains a header followed by interleaved video and audio data [tools/xmv/xmv_demux.py:30-41]().

*   **Video Header**: A 32-bit word where the lower 23 bits represent the `video_data_size`, and the upper bits contain the `frame_count` and an `has_extradata` flag [tools/xmv/xmv_demux.py:191-194]().
*   **Audio Headers**: 4-byte entries for each track specifying the size of the audio data in the current packet [tools/xmv/xmv_demux.py:205-207]().

### Video Frame Extraction
Within a packet's video data section, individual frames are prefixed with a 4-byte header.
*   **Size Calculation**: The frame size is derived from `bits[0:16]` of the header using the formula `(val * 4) + 4` [tools/xmv/xmv_demux.py:45]().
*   **Timestamping**: The header also contains a `frame_timestamp_delta` used to reconstruct the playback timing [tools/xmv/xmv_demux.py:46]().

Sources: `[tools/xmv/xmv_demux.py:30-48]()`, `[tools/xmv/xmv_demux.py:184-210]()`

## Code Entity Mapping

The following diagram maps the logical components of the XMV format to the specific Python classes and methods in the codebase.

**Code Entity Mapping**
```mermaid
classDiagram
    class XMVFile {
        +data: bytes
        +packets: List[XMVPacket]
        +_parse_header()
        +_parse_packets()
    }
    class XMVPacket {
        +video_data_size: int
        +frame_count: int
        +audio_data_sizes: List[int]
        +frames: List[XMVVideoFrame]
    }
    class XMVVideoFrame {
        +offset: int
        +size: int
        +timestamp: int
        +is_keyframe: bool
    }
    class XMVAudioTrack {
        +compression: int
        +channels: int
        +sample_rate: int
        +codec_name: str
    }

    XMVFile *-- XMVPacket : parses
    XMVFile *-- XMVAudioTrack : defines
    XMVPacket *-- XMVVideoFrame : contains
```
Sources: `[tools/xmv/xmv_demux.py:66]()`, `[tools/xmv/xmv_demux.py:92]()`, `[tools/xmv/xmv_demux.py:103]()`, `[tools/xmv/xmv_demux.py:123]()`

## Command Line Interface

The `tools.xmv` module can be executed directly to perform various operations on XMV files.

| Command | Function | Description |
| :--- | :--- | :--- |
| `info` | `xmv_info` | Prints metadata, including resolution, duration, and audio track details [tools/xmv/__main__.py:53-54](). |
| `extract` | `xmv_extract` | Dumps raw video and audio streams to disk [tools/xmv/__main__.py:55-56](). |
| `convert` | `xmv_convert` | Uses FFmpeg to transcode the XMV container into a standard MP4 file [tools/xmv/__main__.py:57-58](). |
| `batch` | `xmv_batch` | Processes an entire directory of XMV files [tools/xmv/__main__.py:59-60](). |

Sources: `[tools/xmv/__main__.py:20-64]()`

---

# Page: Runtime Architecture

# Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/pipeline/05-runtime.md](docs/pipeline/05-runtime.md)
- [docs/runtime/README.md](docs/runtime/README.md)
- [docs/technical/d3d8ltcg-device-context.md](docs/technical/d3d8ltcg-device-context.md)
- [templates/runtime/recomp_types.h](templates/runtime/recomp_types.h)
- [tools/linux/install_deps.sh](tools/linux/install_deps.sh)

</details>



The **xboxrecomp** runtime environment consists of six C static libraries that replace the original Xbox hardware and kernel at link time. When the recompiled game logic (lifted from x86 to C) executes, it does not run inside an emulator; instead, it calls into these libraries to perform I/O, allocate memory, and render graphics using modern host APIs.

### The Six Core Libraries

| Library | Role | Primary Responsibility |
|---------|------|------------------------|
| `xbox_kernel` | **Kernel HLE** | Maps 147+ Xbox kernel ordinals to Win32 equivalents (File I/O, Threads, Sync). |
| `xbox_d3d8` | **Graphics** | Translates NV2A/D3D8 calls to D3D11 (Windows) or OpenGL (Linux). |
| `xbox_nv2a` | **GPU Emulation** | Simulates hardware registers and handles push buffer parsing via MMIO interception. |
| `xbox_apu` | **Audio HW** | Emulates the MCPX Audio Processing Unit (ADPCM decoding, envelopes). |
| `xbox_dsound` | **Audio API** | Implements the Xbox-specific DirectSound COM interfaces. |
| `xbox_input` | **Input** | Maps Xbox controller states to XInput (Windows) or SDL2 (Linux). |

Sources: [README.md:99-106](), [docs/runtime/README.md:5-32]()

---

### Register Model

The runtime simulates the x86 register state using global variables. This model allows recompiled functions to maintain state across calls, facilitating `stdcall`, `thiscall`, and `fastcall` conventions without needing to modify the function signatures of the lifted C code.

*   **Volatile Registers**: `g_eax`, `g_ecx`, `g_edx`, and `g_esp` are global to reflect their caller-saved nature and their use in passing arguments or return values [templates/runtime/recomp_types.h:91-91]().
*   **Callee-Saved Registers**: `g_ebx`, `g_esi`, and `g_edi` are also global because Xbox code often passes implicit parameters (like `this` in `esi`) through them [templates/runtime/recomp_types.h:92-92]().
*   **Stack Pointer**: `g_esp` tracks the simulated Xbox stack, which is initialized to a valid region within the 64 MB mapped RAM [templates/runtime/recomp_types.h:81-81]().
*   **Frame Pointer**: `ebp` is kept **local** to each C function to support Frame Pointer Omission (FPO) optimizations, with `g_seh_ebp` used as a bridge for Structured Exception Handling [templates/runtime/recomp_types.h:88-102]().

#### Register State Mapping
```mermaid
graph TD
    subgraph "Global State (recomp_types.h)"
        EAX["g_eax (Return / Accumulator)"]
        ECX["g_ecx (thisptr / Counter)"]
        EDX["g_edx (High Dword / General)"]
        ESP["g_esp (Stack Pointer)"]
        EBX["g_ebx (Callee-saved)"]
        ESI["g_esi (Callee-saved)"]
        EDI["g_edi (Callee-saved)"]
    end

    subgraph "Function Local"
        EBP["ebp (Local Scratch / Frame)"]
    end

    EBP -.->|SEH Bridge| SEH_EBP["g_seh_ebp"]
```
Sources: [templates/runtime/recomp_types.h:17-38](), [templates/runtime/recomp_types.h:73-102]()

---

### Memory Layout and Macros

The runtime reproduces the Xbox's 64 MB physical RAM using `CreateFileMapping` and `MapViewOfFileEx`. This allows the recompiled code to use original Xbox Virtual Addresses (VAs) through a translation layer.

*   **Mirror Aliasing**: The Xbox hardware maps the same 64 MB of RAM to multiple 512 MB ranges. The runtime uses `MapViewOfFileEx` to create multiple views of the same shared memory object, ensuring that a write to one mirror is visible in all others [docs/pipeline/05-runtime.md:43-69]().
*   **Address Translation**: The `XBOX_PTR(addr)` macro converts a 32-bit Xbox VA into a host pointer by adding `g_xbox_mem_offset` [templates/runtime/recomp_types.h:138-138]().
*   **Memory Access**: Macros like `MEM32(addr)` and `MEMF(addr)` provide volatile access to the mapped space, ensuring the compiler does not optimize away hardware-like memory reads/writes [templates/runtime/recomp_types.h:140-153]().

For details, see [Register Model and Memory Layout](#3.1).

Sources: [docs/pipeline/05-runtime.md:13-71](), [templates/runtime/recomp_types.h:58-70](), [templates/runtime/recomp_types.h:128-153]()

---

### ICALL Dispatch System

Indirect calls (e.g., `call eax` or vtable lookups) are handled by the `RECOMP_ICALL` system. Since the recompiled code consists of native C functions, an absolute Xbox VA must be resolved to a C function pointer at runtime.

1.  **Manual Overrides**: Checks `recomp_lookup_manual` for hand-written high-level replacements.
2.  **Auto-Dispatch**: Uses a generated lookup table to map original VAs to recompiled C functions.
3.  **Kernel Bridge**: If the VA falls in the `0xFE000000` range, it is routed to the Kernel HLE shim [docs/pipeline/05-runtime.md:162-172]().
4.  **Trace Buffer**: A 16-entry ring buffer (`g_icall_trace`) stores recent targets to assist in debugging unresolved calls [templates/runtime/recomp_types.h:105-118]().

For details, see [ICALL Dispatch and Manual Overrides](#3.2).

#### ICALL Resolution Flow
```mermaid
flowchart TD
    START["RECOMP_ICALL(target_va)"] --> MANUAL{"In recomp_lookup_manual?"}
    MANUAL -- "Yes" --> EXEC_MANUAL["Execute Manual C Function"]
    MANUAL -- "No" --> KERNEL{"VA >= 0xFE000000?"}
    KERNEL -- "Yes" --> KERN_DISPATCH["kernel_thunk_dispatch(ordinal)"]
    KERNEL -- "No" --> AUTO{"In Generated Lookup Table?"}
    AUTO -- "Yes" --> EXEC_GEN["Execute Recompiled C Function"]
    AUTO -- "No" --> FAIL["recomp_icall_fail_log(target_va)"]

    subgraph "Debug Tracking"
        LOG["g_icall_trace[idx] = target_va"]
    end
    START --> LOG
```
Sources: [templates/runtime/recomp_types.h:105-125](), [docs/pipeline/05-runtime.md:162-172](), [docs/technical/d3d8ltcg-device-context.md:133-149]()

---

### Exception Handling (SEH)

Recompiled code must respect the original game's Structured Exception Handling (SEH) logic, especially for RenderWare-based games that use SEH for internal state management.

*   **Prolog/Epilog**: The lifter translates `__SEH_prolog` and `__SEH_epilog` calls. These functions use `g_seh_ebp` to pass the frame pointer between the caller's stack frame and the SEH management logic [templates/runtime/recomp_types.h:95-102]().
*   **VEH Handler**: A Vectored Exception Handler is used to intercept access violations. This is specifically used to "fake" MMIO registers by mapping zero-pages on demand when the game attempts to read NV2A hardware at `0xFD000000` [docs/pipeline/05-runtime.md:107-125]().

For details, see [SEH and Exception Handling](#3.3).

Sources: [templates/runtime/recomp_types.h:95-102](), [docs/pipeline/05-runtime.md:96-125]()

---

# Page: Register Model and Memory Layout

# Register Model and Memory Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/memory-layout.md](docs/technical/memory-layout.md)
- [docs/technical/register-model.md](docs/technical/register-model.md)
- [src/kernel/xbox_memory_layout.c](src/kernel/xbox_memory_layout.c)
- [src/kernel/xbox_memory_layout.h](src/kernel/xbox_memory_layout.h)
- [templates/runtime/recomp_types.h](templates/runtime/recomp_types.h)
- [templates/runtime/xbox_memory.h](templates/runtime/xbox_memory.h)
- [tools/linux/install_deps.sh](tools/linux/install_deps.sh)

</details>



The recompiled Xbox code relies on a strict reproduction of the original x86 register state and memory environment. Because the original game binary contains thousands of instructions with hardcoded absolute memory addresses and depends on specific calling conventions, the runtime must simulate these conditions exactly to ensure correctness.

## Register Model

The register model maps x86 registers to C global variables. This enables shared state across functions, allowing recompiled code to pass arguments via registers and the stack just as the original hardware would [templates/runtime/recomp_types.h:17-21]().

### Volatile and Callee-Saved Registers
Registers are categorized into globals and locals based on their usage in the original binary and the requirements of the x86 ABI.

| Register | Variable | Category | Role |
| :--- | :--- | :--- | :--- |
| `eax` | `g_eax` | Volatile | Return values, accumulator [templates/runtime/recomp_types.h:78](). |
| `ecx` | `g_ecx` | Volatile | `this` pointer (thiscall), loop counter [templates/runtime/recomp_types.h:79](). |
| `edx` | `g_edx` | Volatile | High dword of mult/div, general scratch [templates/runtime/recomp_types.h:80](). |
| `esp` | `g_esp` | Volatile | Stack pointer (points to Xbox RAM) [templates/runtime/recomp_types.h:81](). |
| `ebx` | `g_ebx` | Callee-Saved | Global to support implicit parameter passing [templates/runtime/recomp_types.h:84](). |
| `esi` | `g_esi` | Callee-Saved | Often used as `this` in Burnout 3 [docs/technical/register-model.md:36](). |
| `edi` | `g_edi` | Callee-Saved | Global; callee-save enforced by `PUSH`/`POP` [templates/runtime/recomp_types.h:85](). |
| `ebp` | `ebp` | **Local** | Local to avoid corruption in FPO functions [templates/runtime/recomp_types.h:88-90](). |

### The SEH Bridge (`g_seh_ebp`)
While `ebp` is local to each function to support Frame Pointer Omission (FPO), Structured Exception Handling (SEH) requires the `__SEH_prolog` function to modify the caller's frame pointer. Since a C function cannot modify its caller's local variables, `g_seh_ebp` acts as a bridge [templates/runtime/recomp_types.h:95-102]().

1.  `__SEH_prolog` writes the new frame pointer to `g_seh_ebp`.
2.  The caller reads `g_seh_ebp` into its local `ebp` immediately after the call [docs/technical/register-model.md:79-80]().

### Register Mapping Logic
The following diagram illustrates how the `RECOMP_GENERATED_CODE` macro environment bridges the gap between natural x86 assembly names and the C runtime variables.

**Title: Register Alias and State Flow**
```mermaid
graph TD
    subgraph "Natural Language / ASM Space"
        A["mov eax, [addr]"]
        B["push esi"]
        C["call sub_X"]
    end

    subgraph "Code Entity Space (recomp_types.h / generated C)"
        D["g_eax (uint32_t)"]
        E["g_esi (uint32_t)"]
        F["g_esp (uint32_t)"]
        G["MEM32(addr)"]
        H["PUSH32(g_esp, g_esi)"]
    end

    A --> G
    G --> D
    B --> H
    H --> F
    C --> D
    
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```
Sources: [templates/runtime/recomp_types.h:91-92](), [docs/technical/register-model.md:93-102](), [src/kernel/xbox_memory_layout.c:58-59]()

---

## Memory Layout

The Xbox features 64 MB of unified RAM. In `xboxrecomp`, this is reproduced using a file-mapping strategy to support "mirroring" (RAM aliasing) [src/kernel/xbox_memory_layout.h:4-8]().

### The Mirroring Problem
The Xbox memory controller uses a 26-bit address bus, causing all physical memory to wrap modulo 64 MB. Game engines (notably RenderWare) utilize this by walking memory pointers past the 64 MB boundary [docs/technical/memory-layout.md:50-54](). 

Standard `VirtualAlloc` cannot replicate this behavior because it maps distinct physical pages to each virtual address. Instead, `xboxrecomp` uses `CreateFileMapping` and `MapViewOfFileEx` to map the same 64 MB page-file-backed region multiple times [src/kernel/xbox_memory_layout.c:89-98]().

### Memory Map Configuration

| Region | Address Range | Size | Description |
| :--- | :--- | :--- | :--- |
| **TIB / KPCR** | `0x00000000` | 256 B | Thread Info Block (mapped at VA 0) [docs/technical/memory-layout.md:31](). |
| **XBE Header** | `0x00010000` | 4 KB | Entry point and section metadata [src/kernel/xbox_memory_layout.h:37](). |
| **Data Sections**| Variable | ~7 MB | `.rdata`, `.data`, and BSS from XBE [docs/technical/memory-layout.md:35-36](). |
| **Stack** | `0x00780000` | 8 MB | Simulated Xbox stack (grows down) [src/kernel/xbox_memory_layout.h:131-134](). |
| **Heap** | `0x00880000` | ~55 MB | Bump allocator for kernel memory [src/kernel/xbox_memory_layout.h:144-151](). |
| **Mirrors** | `+64MB * N` | 1.75 GB | 28 aliased views of the 64 MB RAM [src/kernel/xbox_memory_layout.h:158-160](). |

### Address Translation Macros
All memory access in recompiled code must use the `MEM` macros to handle the translation between Xbox Virtual Addresses (VA) and the host process's memory space [templates/runtime/recomp_types.h:141-144]().

*   **`XBOX_PTR(addr)`**: The core translation macro. It first casts the address to `uint32_t` to ensure 32-bit wrap-around behavior (matching x86 hardware) before adding `g_xbox_mem_offset` [templates/runtime/recomp_types.h:138]().
*   **`g_xbox_mem_offset`**: The difference between the actual host base address and the intended Xbox VA (0x0). If the runtime successfully maps at `0x00000000`, this offset is 0 [src/kernel/xbox_memory_layout.c:158-160]().

**Title: Memory Mapping and Aliasing Implementation**
```mermaid
graph LR
    subgraph "Host Virtual Address Space"
        Base["Base View (64MB) @ g_memory_base"]
        M1["Mirror View 1 (64MB)"]
        M2["Mirror View 2 (64MB)"]
    end

    subgraph "Windows Kernel Object"
        FM["CreateFileMapping (Pagefile Backed)"]
    end

    subgraph "Xbox Logic"
        VA["Xbox VA (e.g., 0x004D532C)"]
        WRAP["Wrapped VA (e.g., 0x044D532C)"]
    end

    VA -->|XBOX_PTR| Base
    WRAP -->|XBOX_PTR| M1
    Base -.-> FM
    M1 -.-> FM
    M2 -.-> FM
    
    FM ---|"Physical Pages (64MB RAM)"| RAM["Actual Data"]
```
Sources: [src/kernel/xbox_memory_layout.c:99-106](), [src/kernel/xbox_memory_layout.c:131-137](), [docs/technical/memory-layout.md:80-91]()

---

## Initialization Sequence

The memory layout is initialized in `xbox_MemoryLayoutInit` [src/kernel/xbox_memory_layout.c:69]().

1.  **Create Mapping**: A 64 MB file mapping is created using `CreateFileMappingA` with `INVALID_HANDLE_VALUE` [src/kernel/xbox_memory_layout.c:99-106]().
2.  **Base Mapping**: The runtime attempts to map the base view at `XBOX_BASE_ADDRESS` (0x00010000). If Windows rejects this (common on Win11), it tries higher addresses (0x00800000, 0x01000000, etc.) until successful [src/kernel/xbox_memory_layout.c:120-148]().
3.  **Calculate Offset**: `g_xbox_mem_offset` is set based on the resulting pointer [src/kernel/xbox_memory_layout.c:158]().
4.  **Section Loading**: The XBE header and sections (.text, .rdata, .data) are copied from the XBE file into the mapped region using the `XBOX_VA` helper [src/kernel/xbox_memory_layout.c:180-210]().
5.  **Mirroring**: 28 additional views are mapped at 64 MB intervals to ensure that hardware-level address wrapping is transparently handled by the MMU [src/kernel/xbox_memory_layout.c:250-265]().

Sources: [src/kernel/xbox_memory_layout.c:69-265](), [templates/runtime/recomp_types.h:138](), [src/kernel/xbox_memory_layout.h:158-160]()

---

# Page: ICALL Dispatch and Manual Overrides

# ICALL Dispatch and Manual Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/technical/indirect-calls.md](docs/technical/indirect-calls.md)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)
- [templates/runtime/recomp_types.h](templates/runtime/recomp_types.h)
- [tools/linux/install_deps.sh](tools/linux/install_deps.sh)

</details>



In a static recompiler, direct calls (e.g., `call 0x000636D0`) are easily translated to direct C function calls. However, indirect calls—where the target address is computed at runtime via registers or memory—require a dynamic dispatch mechanism [docs/technical/indirect-calls.md:7-17]().

This page documents the `RECOMP_ICALL` system, which uses a three-tier lookup strategy to resolve Xbox Virtual Addresses (VAs) to recompiled C functions at runtime, and the mechanisms provided for developers to manually override or debug these calls.

## The Three-Tier Lookup Logic

Every indirect call in the recompiled code is emitted as a `RECOMP_ICALL(xbox_va)` macro [docs/technical/indirect-calls.md:29-31](). This macro executes a prioritized search to find the correct executable code.

### Tier 1: Manual Overrides
The system first calls `recomp_lookup_manual(xbox_va)`. This allows developers to intercept specific VAs and redirect them to hand-written C functions [docs/technical/indirect-calls.md:48-49](). This is primarily used for:
*   Stubbing out problematic functions [templates/new-game/src/recomp_manual.c:16-16]().
*   Providing native implementations for hardware-abstracted code (e.g., D3D8/Audio) [templates/new-game/src/recomp_manual.c:18-18]().
*   Fixing functions that the lifter translated incorrectly [templates/new-game/src/recomp_manual.c:15-15]().

### Tier 2: Auto-Dispatch Table
If Tier 1 returns `NULL`, the system calls `recomp_lookup(xbox_va)`. This function performs a binary search against a massive, auto-generated table containing every function identified and translated by the toolchain [docs/technical/indirect-calls.md:51-52](), [docs/technical/indirect-calls.md:78-80]().

### Tier 3: Kernel Bridge
If the VA is not found in the game code, the system checks if it falls within the synthetic VA range (starting at `0xFE000000`) assigned to the Xbox Kernel [docs/technical/indirect-calls.md:54-55](). If so, it dispatches to the HLE (High-Level Emulation) implementation of the requested kernel ordinal [docs/technical/indirect-calls.md:114-117]().

### ICALL Dispatch Flow
The following diagram illustrates the data flow from an x86 indirect call instruction to the final C execution.

**ICALL Dispatch Architecture**
```mermaid
graph TD
    subgraph "Recompiled Code Space"
        Instruction["x86: call [eax]"] -- "Lifts to" --> Macro["RECOMP_ICALL(g_eax)"]
    end

    subgraph "Dispatch Logic (recomp_types.h)"
        Macro --> RangeCheck{"Is VA Garbage?"}
        RangeCheck -- "Yes (0x00400000 < VA < 0xFE000000)" --> Cleanup["Pop Dummy Ret & Return"]
        RangeCheck -- "No" --> T1["Tier 1: recomp_lookup_manual"]
    end

    subgraph "Lookup Implementation"
        T1 -- "NULL" --> T2["Tier 2: recomp_lookup (Binary Search)"]
        T2 -- "NULL" --> T3["Tier 3: recomp_lookup_kernel"]
        
        T1 -- "Function Pointer" --> Exec["Execute C Function"]
        T2 -- "Function Pointer" --> Exec
        T3 -- "Function Pointer" --> Exec
        
        T3 -- "NULL" --> Fail["recomp_icall_fail_log"]
    end

    subgraph "Code Entity Space"
        T1_Code["recomp_manual.c"] -.-> T1
        T2_Table["recomp_dispatch.h / g_dispatch_table"] -.-> T2
        T3_Bridge["kernel_bridge.c"] -.-> T3
    end
```
Sources: [docs/technical/indirect-calls.md:31-60](), [templates/new-game/src/recomp_manual.c:82-94](), [docs/technical/indirect-calls.md:119-127]()

---

## Macro Variants and Stack Safety

Indirect calls present a risk of "stack leaking." Because recompiled functions follow the Xbox `stdcall` or `cdecl` conventions using a simulated stack (`g_esp`), a failed lookup can leave arguments and dummy return addresses on the stack, eventually causing an overflow [docs/technical/indirect-calls.md:131-144]().

| Macro | Usage | Stack Behavior on Failure |
| :--- | :--- | :--- |
| `RECOMP_ICALL(va)` | Standard indirect call. | Pops the 4-byte dummy return address only [docs/technical/indirect-calls.md:146-150](). |
| `RECOMP_ICALL_SAFE(va, saved_esp)` | Used when stack integrity is critical. | Restores `g_esp` to the `saved_esp` value, cleaning all arguments [docs/technical/indirect-calls.md:152-159](). |
| `RECOMP_ITAIL(va)` | Indirect tail call (`jmp [eax]`). | No dummy return address is pushed; stack is not modified on failure [docs/technical/indirect-calls.md:27-29](). |

Sources: [docs/technical/indirect-calls.md:131-170](), [templates/runtime/recomp_types.h:105-125]()

---

## Writing Manual Overrides

Manual overrides are implemented in `recomp_manual.c`. The function `recomp_lookup_manual` receives the Xbox VA and returns a function pointer of type `recomp_func_t` (defined as `void (*)(void)`) [templates/new-game/src/recomp_manual.c:39-40](), [templates/new-game/src/recomp_manual.c:82-83]().

### Common Patterns
1.  **Stubbing**: Setting `g_eax = 0` and returning early to bypass hardware checks or unimplemented logic [templates/new-game/src/recomp_manual.c:68-71]().
2.  **Tracing**: Wrapping a generated function (e.g., `sub_00012345`) with `printf` calls to monitor arguments in registers like `g_ecx` or on the stack via `MEM32(g_esp)` [templates/new-game/src/recomp_manual.c:60-66]().
3.  **HLE Implementation**: Replacing a complex x86 function with a native C implementation that calls Win32 or toolkit APIs [templates/new-game/src/recomp_manual.c:73-80]().

Sources: [templates/new-game/src/recomp_manual.c:48-81]()

---

## Debugging: The ICALL Trace Ring Buffer

To diagnose crashes resulting from invalid function pointers or uninitialized vtables, the runtime maintains a circular buffer of the most recent indirect call targets [templates/runtime/recomp_types.h:105-115]().

*   **`g_icall_trace`**: An array of the last 16 `uint32_t` VAs attempted [templates/runtime/recomp_types.h:112-112]().
*   **`g_icall_count`**: A global counter of all indirect calls executed since boot [templates/runtime/recomp_types.h:118-118]().
*   **`recomp_icall_fail_log`**: A diagnostic function called when all three lookup tiers fail. It dumps the ring buffer to `stderr` [templates/new-game/src/recomp_manual.c:109-122]().

### Debugging Entity Mapping
This diagram maps the debugging variables to their roles in the failure reporting flow.

**Failure Diagnostic Flow**
```mermaid
graph LR
    subgraph "Runtime Monitoring"
        Counter["g_icall_count (uint64_t)"]
        Buffer["g_icall_trace[16] (uint32_t)"]
        Index["g_icall_trace_idx"]
    end

    subgraph "Failure Event"
        Lookup["RECOMP_ICALL Lookup"] -- "All Tiers Return NULL" --> LogFunc["recomp_icall_fail_log(va)"]
    end

    subgraph "Output (stderr)"
        LogFunc -- "Reads" --> Buffer
        LogFunc -- "Reads" --> Counter
        LogFunc -- "Prints" --> Console["[ICALL] Failed to resolve VA..."]
    end
```
Sources: [templates/runtime/recomp_types.h:105-125](), [templates/new-game/src/recomp_manual.c:35-37](), [templates/new-game/src/recomp_manual.c:109-122]()

---

# Page: SEH and Exception Handling

# SEH and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/technical/seh-handling.md](docs/technical/seh-handling.md)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)

</details>



Structured Exception Handling (SEH) in recompiled Xbox code requires bridging the gap between the original x86 register-based frame management and the recompiled C function model. This page documents how the toolkit handles SEH prolog/epilog sequences, the global `ebp` bridge, and the use of Vectored Exception Handling (VEH) for hardware emulation and diagnostics.

## Background: SEH on Xbox

Xbox games utilize MSVC's Structured Exception Handling for `__try`/`__except` blocks. The compiler emits calls to specific CRT helper functions to manage the exception chain:

*   **`__SEH_prolog`**: Sets up an exception frame on the stack, installs it into the Thread Information Block (TIB) exception chain at `fs:[0x00]`, and initializes `ebp` for the calling function [docs/technical/seh-handling.md:7-9]().
*   **`__SEH_epilog`**: Tears down the exception frame, restores the previous handler from the chain, and cleans up `ebp` [docs/technical/seh-handling.md:10-11]().

In the original binary, these functions directly manipulate the x86 `ebp` and `esp` registers to establish stack frames.

## The ebp Bridge Problem

In the recompiled environment, `ebp` is a local variable within each generated C function to prevent register corruption by Frame Pointer Omission (FPO) leaf functions [docs/technical/seh-handling.md:19-27](). Because `ebp` is local, a call to a recompiled `__SEH_prolog` cannot directly modify the caller's `ebp` variable.

### Solution: g_seh_ebp

To solve this, the runtime introduces a global bridge variable: `g_seh_ebp`.

| Entity | Role |
| :--- | :--- |
| `g_seh_ebp` | A global `uint32_t` used to pass the computed frame pointer from a prolog/epilog helper back to the caller [docs/technical/seh-handling.md:28-34](). |
| `__SEH_prolog` | Writes the newly computed frame pointer to `g_seh_ebp` [docs/technical/seh-handling.md:40-45](). |
| Generated Caller | Reads `g_seh_ebp` immediately after the prolog call and updates its local `ebp` variable [docs/technical/seh-handling.md:47-61](). |

### SEH Data Flow
The following diagram illustrates how the `ebp` value is synchronized between the generated function and the SEH helpers.

**Diagram: SEH Frame Pointer Synchronization**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Caller["Generated Function (e.g., sub_001234AB)"]
        Prolog["__SEH_prolog (sub_00244784)"]
        Epilog["__SEH_epilog (sub_00244797)"]
        Bridge["g_seh_ebp (Global Variable)"]
    end

    Caller -- "1. PUSH setup data to Xbox Stack" --> Prolog
    Prolog -- "2. Calculate Frame Pointer" --> Prolog
    Prolog -- "3. Store result" --> Bridge
    Bridge -- "4. Read back to local ebp" --> Caller
    
    Caller -- "5. Store local ebp" --> Bridge
    Bridge -- "6. Read for cleanup" --> Epilog
    Epilog -- "7. Restore previous handler" --> Caller
```
Sources: [docs/technical/seh-handling.md:39-62](), [templates/new-game/src/main.c:53-58]()

## Exception Frame Layout

The exception frame is maintained on the Xbox stack for binary compatibility, even though Windows does not use this stack for native exception dispatch [docs/technical/seh-handling.md:95-96]().

*   **`[esp+0]`**: Pointer to the previous exception handler (from `fs:[0]`).
*   **`[esp+4]`**: Pointer to the exception handler function.
*   **`[esp+8]`**: Try level (used by the CRT to track nested blocks).

The recompiled `__SEH_prolog` simulates the TIB by mapping `fs:[0]` to `MEM32(0x00)` within the Xbox memory layout [docs/technical/seh-handling.md:72-93]().

## VEH: Diagnostics and MMIO Interception

The recompiled executable installs a **Vectored Exception Handler (VEH)** during initialization [templates/new-game/src/main.c:166-167](). This serves two primary purposes:

### 1. NV2A/APU MMIO Hooking
Xbox games often probe hardware registers directly at `0xFD000000` (NV2A) and `0xFE800000` (APU). Since these ranges are not mapped to physical RAM, they trigger an `EXCEPTION_ACCESS_VIOLATION` [docs/technical/seh-handling.md:101-104]().

The VEH intercepts these faults and can either:
*   Allocate a dummy page to allow the instruction to continue [docs/technical/seh-handling.md:113-119]().
*   Route the access to the `xbox_nv2a` or `xbox_apu` emulation libraries [templates/new-game/src/main.c:97-105]().

### 2. Crash Diagnostics
When an unhandled access violation occurs, the VEH prints a diagnostic dump to `stderr`.

| Diagnostic Data | Source |
| :--- | :--- |
| **Faulting Address** | `ExceptionInformation[1]` from `EXCEPTION_RECORD` [templates/new-game/src/main.c:93-94](). |
| **Xbox Registers** | Global variables `g_eax`, `g_ecx`, `g_esp`, etc. [templates/new-game/src/main.c:111-114](). |
| **ICALL Trace** | The last 16 targets from the `g_icall_trace` ring buffer [templates/new-game/src/recomp_manual.c:114-120](). |
| **Native Stack** | The first 64 return addresses from the native `Rsp` [templates/new-game/src/main.c:131-139](). |

**Diagram: VEH Crash Diagnostic Flow**
```mermaid
graph TD
    subgraph "Native Space"
        VEH["veh_handler (main.c)"]
        OS["Windows Exception Dispatcher"]
    end

    subgraph "Recomp Space"
        Regs["g_eax, g_ecx, g_esp, ..."]
        Trace["g_icall_trace[16]"]
        Mem["g_xbox_mem_offset"]
    end

    OS -- "EXCEPTION_ACCESS_VIOLATION" --> VEH
    VEH -- "Read Register State" --> Regs
    VEH -- "Read Last 16 Calls" --> Trace
    VEH -- "Calculate Xbox VA" --> Mem
    VEH -- "Output to stderr" --> Log["Console/Log File"]
```
Sources: [templates/new-game/src/main.c:91-144](), [templates/new-game/src/recomp_manual.c:24-37]()

## Critical Implementation Rules

### Division by Zero
**Rule**: The VEH must **not** handle `EXCEPTION_INT_DIVIDE_BY_ZERO` [docs/technical/seh-handling.md:128-132]().
Some Xbox games intentionally trigger division by zero and rely on their internal SEH `__except` blocks to catch the fault and execute recovery logic. Intercepting this in the VEH prevents the game's own handler from firing, leading to logic errors [docs/technical/seh-handling.md:141-145]().

### Vtable Guarding
Corrupted vtables can cause native crashes during the `RECOMP_ICALL` dispatch if the toolkit attempts to dereference a pointer in an unmapped range.
*   **Centralized Guard**: Check if the target VA is within the valid Xbox code/data range (`0x00010000` to `0xFE000000`) before dereferencing [docs/technical/seh-handling.md:159-166]().
*   **Manual Overrides**: Use `recomp_lookup_manual` to intercept known problematic call sites and provide safe defaults [templates/new-game/src/recomp_manual.c:48-57]().

Sources:
* `docs/technical/seh-handling.md:1-180`
* `templates/new-game/src/main.c:53-144`
* `templates/new-game/src/recomp_manual.c:24-122`

---

# Page: Xbox Kernel HLE

# Xbox Kernel HLE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/kernel-replacement.md](docs/technical/kernel-replacement.md)
- [src/kernel/kernel.h](src/kernel/kernel.h)
- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)

</details>



The `xbox_kernel` library provides a High-Level Emulation (HLE) layer that replaces the original Xbox kernel. It maps over 147 kernel ordinals to equivalent Win32 or POSIX functionality, allowing recompiled game code to interact with system services (memory, files, threads) without requiring the original kernel binary.

## Kernel Bridge Architecture

The bridge acts as the interface between the translated x86 code and the native host environment. Because the Xbox kernel uses ordinal-based imports rather than named exports, the bridge must resolve these ordinals at runtime.

### Synthetic VA Scheme
To intercept kernel calls, the library uses a synthetic Virtual Address (VA) scheme. During initialization, the kernel thunk table (typically at `0x0036B7C0`) is patched. Each function ordinal is replaced with a synthetic address in the `0xFE000000` range [src/kernel/kernel_bridge.c:18-22]().

When the recompiled code performs an indirect call through this table, the `RECOMP_ICALL` dispatcher identifies the `0xFE000000` range and routes the execution to `kernel_thunk_dispatch` [src/kernel/kernel_bridge.c:510-525]().

### Data vs Function Exports
While most ordinals are functions, some are **Data Exports** (e.g., `KeTickCount`, `XboxHardwareInfo`). These cannot use synthetic VAs because the game dereferences them directly. The bridge allocates a "Kernel Data Area" at `XBOX_KERNEL_DATA_BASE` to house these structures [src/kernel/kernel_bridge.c:62-64]().

**Kernel Bridge Initialization Sequence**
1.  **Memory Mapping**: Xbox RAM is initialized.
2.  **Data Initialization**: `kernel_data_init` populates hardware info and version structs [src/kernel/kernel_bridge.c:100-155]().
3.  **Thunk Patching**: `xbox_kernel_bridge_init` iterates through the XBE thunk table, replacing ordinals with either synthetic function VAs or real data VAs [src/kernel/kernel_bridge.c:531-560]().

**Entity Mapping: Bridge Components**
```mermaid
graph TD
    subgraph "Code Entity Space"
        K_INIT["xbox_kernel_bridge_init()"]
        K_DISP["kernel_thunk_dispatch()"]
        K_DATA["kernel_data_init()"]
        S_VA["KERNEL_VA_BASE (0xFE000000)"]
        D_VA["XBOX_KERNEL_DATA_BASE"]
    end

    subgraph "Logical Concept"
        INIT["Bridge Initialization"]
        DISP["Ordinal Dispatcher"]
        DATA["Kernel Data Exports"]
    end

    K_INIT --> INIT
    K_DISP --> DISP
    K_DATA --> DATA
    S_VA --> DISP
    D_VA --> DATA
```
Sources: [src/kernel/kernel_bridge.c:18-26](), [src/kernel/kernel_bridge.c:52-64](), [src/kernel/kernel_bridge.c:531-560]()

For details on argument marshaling and stack cleanup, see [Kernel Bridge and Thunk Dispatch](#4.1).

---

## Functional Areas

### Memory Management
The Xbox kernel uses a flat memory model. To ensure compatibility with recompiled `MEM32` macros, all HLE allocations (e.g., `MmAllocateContiguousMemory`, `ExAllocatePool`) use a custom bump allocator that operates within the 64MB/128MB Xbox VA space [src/kernel/kernel_memory.c](). This prevents the host OS from returning 64-bit pointers that the recompiled 32-bit code cannot handle.

For details, see [Memory Management](#4.2).

### File I/O and Path Translation
Xbox games use device-specific paths (e.g., `D:\game.xwb`, `\Device\CdRom0\`). The HLE layer provides `xbox_translate_path` to map these to host filesystem paths based on `path_rule` definitions [src/kernel/kernel_path.c:37-60](). It handles translation for game data (`D:\`), save data (`T:\`, `U:\`), and cache (`Z:\`).

For details, see [File I/O and Path Translation](#4.3).

### Threading and Synchronization
The kernel implements NT primitives like `KeWaitForSingleObject`, `KeSetEvent`, and `PsCreateSystemThreadEx`. While the Xbox is multi-threaded, the recompiler often targets a cooperative single-thread model or maps these to native `pthreads`/`Win32` threads depending on the platform abstraction layer [src/kernel/kernel_thread.c]().

For details, see [Threading, Synchronization, and Other Kernel Services](#4.4).

### Platform Abstraction Layer (PAL)
To support both Windows and Linux, the kernel HLE relies on `xbox_winnt.h` and `win32_compat.c`. This layer defines the NT vocabulary (`NTSTATUS`, `HANDLE`, `LARGE_INTEGER`) and provides POSIX implementations of Windows-specific primitives [src/platform/xbox_winnt.h]().

For details, see [Platform Abstraction Layer](#4.5).

---

## Summary of Kernel Mapping

| Functional Area | Primary File | Key Code Entities |
| :--- | :--- | :--- |
| **Bridge** | `kernel_bridge.c` | `kernel_thunk_dispatch`, `STACK_ARG` |
| **Memory** | `kernel_memory.c` | `MmAllocateContiguousMemory`, `xbox_HeapAlloc` |
| **I/O** | `kernel_path.c` | `xbox_translate_path`, `s_rules` |
| **Sync** | `kernel_sync.c` | `KeWaitForSingleObject`, `NtCreateEvent` |
| **Types** | `kernel.h` | `XBOX_ANSI_STRING`, `XBOX_IO_STATUS_BLOCK` |

**System Flow: Kernel Call Interception**
```mermaid
sequenceDiagram
    participant G as Game Code (Recompiled)
    participant I as ICALL Dispatcher
    participant B as Kernel Bridge
    participant H as Host OS (Win32/POSIX)

    G->>I: call [ThunkTable + offset] (Synthetic VA)
    I->>B: kernel_thunk_dispatch(ordinal)
    Note over B: Read args using STACK_ARG(n)<br/>Translate VA to Native
    B->>H: Native System Call (e.g., CreateFile)
    H-->>B: Return Status/Handle
    Note over B: Write result to g_eax<br/>Update XBOX_IO_STATUS_BLOCK
    B-->>G: Return to Recompiled Code
```
Sources: [src/kernel/kernel_bridge.c:510-525](), [docs/technical/kernel-replacement.md:116-152]()

## Child Pages
*   [Kernel Bridge and Thunk Dispatch](#4.1)
*   [Memory Management](#4.2)
*   [File I/O and Path Translation](#4.3)
*   [Threading, Synchronization, and Other Kernel Services](#4.4)
*   [Platform Abstraction Layer](#4.5)

---

# Page: Kernel Bridge and Thunk Dispatch

# Kernel Bridge and Thunk Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/kernel-replacement.md](docs/technical/kernel-replacement.md)
- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)
- [src/kernel/kernel_thunks.c](src/kernel/kernel_thunks.c)

</details>



The Kernel Bridge serves as the interoperability layer between the recompiled x86 code and the high-level emulation (HLE) of the Xbox kernel. It solves the problem of the Xbox kernel's ordinal-based import system by providing a synthetic virtual address (VA) space that routes guest function calls to native bridge implementations.

## Synthetic VA Scheme and Initialization

In an original XBE, the kernel thunk table (typically at VA `0x0036B7C0`) contains unresolved ordinals encoded as `0x80000000 | ordinal` [src/kernel/kernel_bridge.c:4-9](). The `xbox_kernel_bridge_init` function processes this table, replacing these markers with either direct pointers to data or synthetic VAs for functions [src/kernel/kernel_bridge.c:12-16]().

*   **Synthetic VA Range:** Functions are assigned addresses in the `0xFE000000` range [src/kernel/kernel_bridge.c:52-53]().
*   **Slot Mapping:** Each thunk slot `i` is mapped to `KERNEL_VA_BASE + i * 4` [src/kernel/kernel_bridge.c:18-20]().

When the recompiled code executes an indirect call through the thunk table, the `RECOMP_ICALL` mechanism detects the `0xFE000000` prefix and dispatches the call to `kernel_thunk_dispatch` [docs/technical/kernel-replacement.md:58-59]().

### Thunk Initialization Logic
| Entity | Logic |
| :--- | :--- |
| **Function Export** | Thunk entry is overwritten with `0xFE000000 + (slot * 4)` [docs/technical/kernel-replacement.md:52](). |
| **Data Export** | Thunk entry is overwritten with a real Xbox VA pointing to the Kernel Data Area [docs/technical/kernel-replacement.md:46-49](). |

**Sources:** [src/kernel/kernel_bridge.c:1-53](), [docs/technical/kernel-replacement.md:20-60]()

## Kernel Thunk Dispatch

The `kernel_thunk_dispatch` function acts as the central router. It calculates the slot index from the synthetic VA, retrieves the associated ordinal, and executes the corresponding bridge function [src/kernel/kernel_bridge.c:19-25]().

### Argument Marshaling
Because the recompiled code operates on a simulated x86 stack, bridge functions must manually extract arguments using the `STACK_ARG(n)` macro, which accesses the stack relative to the current `g_esp` [docs/technical/kernel-replacement.md:100-106]().

*   **Pointer Translation:** Xbox 32-bit VAs are converted to native host pointers using `XBOX_TO_NATIVE(va)`, which adds the `g_xbox_mem_offset` to the guest address [src/kernel/kernel_bridge.c:47-48]().
*   **Stack Cleanup:** Since the Xbox kernel uses the `stdcall` convention, the bridge functions are responsible for adjusting `g_esp` to pop arguments before returning to the guest code [docs/technical/kernel-replacement.md:96-98]().

### Dispatch Flow Diagram
"Kernel Bridge Dispatch Workflow"
```mermaid
graph TD
    subgraph "Guest Space (x86 Recompiled)"
        A["Call [0x0036B7C0]"] --> B["RECOMP_ICALL(0xFE000000)"]
    end

    subgraph "Bridge Space (kernel_bridge.c)"
        B --> C["kernel_thunk_dispatch"]
        C --> D{"Check Ordinal"}
        D -- "Ordinal 67" --> E["bridge_NtCreateFile"]
        D -- "Ordinal 159" --> F["bridge_KeWaitForSingleObject"]
    end

    subgraph "Native Execution"
        E --> G["xbox_IoCreateFile"]
        G --> H["CreateFileA (Win32)"]
    end

    H --> I["Update g_eax (Return Value)"]
    I --> J["Adjust g_esp (Stack Cleanup)"]
    J --> K["Return to Guest"]
```
**Sources:** [src/kernel/kernel_bridge.c:33-48](), [docs/technical/kernel-replacement.md:96-115](), [src/kernel/kernel_thunks.c:92-174]()

## Kernel Data Exports

Not all kernel imports are functions; some are variables or structures (Data Exports). The bridge handles these by allocating a "Kernel Data Area" at `XBOX_KERNEL_DATA_BASE` [src/kernel/kernel_bridge.c:61-64]().

### Key Data Exports
| Ordinal | Name | Description | Implementation |
| :--- | :--- | :--- | :--- |
| 156 | `KeTickCount` | System uptime in ms | Updated by background thread via `GetTickCount()` [src/kernel/kernel_bridge.c:79, 124](). |
| 322 | `XboxHardwareInfo` | GPU/MCP revisions | Hardcoded to Retail, NV2A A1, MCPX B1 [src/kernel/kernel_bridge.c:82, 107-109](). |
| 324 | `XboxKrnlVersion` | Kernel build version | Set to 1.0.5849.0 [src/kernel/kernel_bridge.c:84, 117-120](). |
| 17 | `ExEventObjectType` | Object Type Handle | Bridge handle with `BRIDGE_HANDLE_TAG` [src/kernel/kernel_bridge.c:76, 133](). |

**Sources:** [src/kernel/kernel_bridge.c:70-155](), [docs/technical/kernel-replacement.md:61-94]()

## Handle Table and Tags

The Xbox kernel uses handles for objects like files, events, and threads. The bridge distinguishes between native Win32 handles and internal Xbox handles using a tagging scheme.

*   **`BRIDGE_HANDLE_TAG`:** A bitmask or specific range used to identify handles managed by the bridge.
*   **Marshaling:** When a kernel function like `NtCreateFile` returns a handle, the bridge stores the native `HANDLE` into the guest's memory address provided in the arguments [docs/technical/kernel-replacement.md:141-143]().

### Code Entity Mapping
"Bridge Entity Mapping"
```mermaid
classDiagram
    class "Guest Memory" {
        +g_esp: uint32_t
        +g_eax: uint32_t
        +g_xbox_mem_offset: ptrdiff_t
    }
    class "kernel_bridge.c" {
        +xbox_kernel_bridge_init()
        +kernel_thunk_dispatch(uint32_t va)
        +kernel_data_init()
    }
    class "Macros" {
        +STACK_ARG(n)
        +XBOX_TO_NATIVE(va)
        +BRIDGE_MEM32(addr)
    }
    "kernel_bridge.c" ..> "Guest Memory" : Manipulates Registers
    "kernel_bridge.c" ..> "Macros" : Uses for Marshaling
```
**Sources:** [src/kernel/kernel_bridge.c:33-48](), [docs/technical/kernel-replacement.md:100-115]()

## Implementation Example: NtCreateFile

The bridge for `NtCreateFile` (Ordinal 67) demonstrates the complexity of the translation layer:

1.  **Extract Arguments:** Uses `STACK_ARG(0)` through `STACK_ARG(8)` to get the `PHANDLE`, `ACCESS_MASK`, and `POBJECT_ATTRIBUTES` [docs/technical/kernel-replacement.md:119-128]().
2.  **Path Translation:** Converts the Xbox device path (e.g., `D:\game.xbe`) to a host path using `xbox_translate_path` [src/kernel/kernel_path.c:107-108]().
3.  **Call Host:** Invokes native `CreateFileA` (or `open` on Linux) [docs/technical/kernel-replacement.md:137-139]().
4.  **Status Reporting:** Writes the resulting handle back to the guest's `PHANDLE` address and sets `g_eax` to the appropriate `NTSTATUS` code [docs/technical/kernel-replacement.md:141-151]().

**Sources:** [src/kernel/kernel_bridge.c:23-26](), [src/kernel/kernel_path.c:1-13](), [docs/technical/kernel-replacement.md:116-153]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_memory.c](src/kernel/kernel_memory.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)
- [src/kernel/kernel_pool.c](src/kernel/kernel_pool.c)
- [src/kernel/xbox_memory_layout.c](src/kernel/xbox_memory_layout.c)
- [src/kernel/xbox_memory_layout.h](src/kernel/xbox_memory_layout.h)

</details>



Memory management in `xboxrecomp` is designed to provide a high-fidelity reproduction of the Xbox 64 MB unified memory architecture while running as a native 64-bit user-mode application. It ensures that recompiled game code, which often uses absolute 32-bit virtual addresses, can access its data and globals correctly via a specialized address translation and mirroring system.

## Xbox Memory Layout

The Xbox has 64 MB of RAM shared between the CPU and GPU [src/kernel/xbox_memory_layout.h:4-5](). In `xboxrecomp`, this is simulated using a 64 MB file mapping backed by the system page file [src/kernel/xbox_memory_layout.c:89-106]().

### Address Translation and Mirroring
The Xbox memory controller uses a 26-bit address bus, causing memory to wrap modulo 64 MB [src/kernel/xbox_memory_layout.h:16-18](). To support this behavior, the runtime maps the base 64 MB region and then creates 28 "mirror" views at 64 MB intervals using `MapViewOfFileEx` [src/kernel/xbox_memory_layout.h:158-160](), [src/kernel/xbox_memory_layout.c:91-97](). These views all alias the same physical pages, so a write to a mirror address correctly modifies the base memory [src/kernel/xbox_memory_layout.c:94-97]().

Because the 32-bit Xbox virtual address (VA) space might be unavailable on the host (especially on Windows 11), the runtime calculates a `g_xbox_mem_offset` [src/kernel/xbox_memory_layout.c:55]().
*   **Actual Native Address** = `Xbox VA` + `g_xbox_mem_offset` [src/kernel/xbox_memory_layout.h:91-92]().

### Memory Map Entity Relationship
The following diagram illustrates how Xbox-specific memory regions are mapped into the host process's virtual address space.

**Diagram: Xbox VA to Host Native Mapping**
```mermaid
graph TD
    subgraph "Xbox Virtual Address Space"
        KPCR["KPCR (0x00000000)"]
        XBE_HDR["XBE Header (0x00010000)"]
        XBE_SECT["XBE Sections (.data, .rdata)"]
        X_STACK["Xbox Stack (0x00780000)"]
        X_HEAP["Xbox Heap (0x00880000)"]
    end

    subgraph "Host Native Memory (Mapped via FileMapping)"
        BASE_VIEW["Base View (64MB)"]
        MIRROR_1["Mirror View 1 (+64MB)"]
        MIRROR_N["Mirror View 28 (+1.75GB)"]
    end

    KPCR -->|"+ g_xbox_mem_offset"| BASE_VIEW
    XBE_HDR -->|"+ g_xbox_mem_offset"| BASE_VIEW
    XBE_SECT -->|"+ g_xbox_mem_offset"| BASE_VIEW
    X_STACK -->|"+ g_xbox_mem_offset"| BASE_VIEW
    X_HEAP -->|"+ g_xbox_mem_offset"| BASE_VIEW
    
    MIRROR_1 -.->|"Aliases"| BASE_VIEW
    MIRROR_N -.->|"Aliases"| BASE_VIEW

    style BASE_VIEW stroke-width:4px
```
Sources: [src/kernel/xbox_memory_layout.h:37-160](), [src/kernel/xbox_memory_layout.c:89-166]()

## Allocation Mechanisms

The runtime provides several allocation layers to satisfy different kernel requirements.

### Xbox Bump Allocator (`xbox_HeapAlloc`)
The `xbox_HeapAlloc` function manages the `XBOX_HEAP_BASE` (0x00880000) region [src/kernel/xbox_memory_layout.h:144-166](). It is a simple bump allocator used for internal kernel structures and allocations that *must* reside within the 32-bit Xbox VA range to ensure compatibility with game logic that expects 32-bit pointers [src/kernel/xbox_memory_layout.h:162-166]().

### Contiguous Memory (`MmAllocateContiguousMemory`)
On real hardware, `MmAllocateContiguousMemory` provides physically contiguous RAM for the GPU. In `xboxrecomp`, physical contiguity is not required because the D3D11 layer manages actual GPU resources [src/kernel/kernel_memory.c:7-9]().
*   **Implementation**: It attempts to use `_aligned_malloc` for power-of-two alignment requests or falls back to `VirtualAlloc` [src/kernel/kernel_memory.c:62-73]().
*   **Freeing**: `xbox_MmFreeContiguousMemory` uses `VirtualQuery` to detect if the block was allocated via `VirtualAlloc` (to call `VirtualFree`) or `_aligned_malloc` (to call `_aligned_free`) [src/kernel/kernel_memory.c:91-98]().

### Pool Allocator (`ExAllocatePool`)
The Xbox kernel pool (Paged/Nonpaged) is mapped to the standard Win32 process heap [src/kernel/kernel_pool.c:7-9]().
*   **`xbox_ExAllocatePool`**: Calls `HeapAlloc(GetProcessHeap(), ...)` [src/kernel/kernel_pool.c:13-18]().
*   **`xbox_ExAllocatePoolWithTag`**: Same as above, but logs the 4-byte Tag for debugging [src/kernel/kernel_pool.c:20-29]().

### Virtual Memory (`NtAllocateVirtualMemory`)
This provides the low-level primitive for `MEM_RESERVE` and `MEM_COMMIT` operations. It is a direct bridge to the Win32 `VirtualAlloc` API [src/kernel/kernel_memory.c:4-5]().

## Kernel Data Area
Certain kernel ordinals are data exports (structs/variables) rather than functions. These are placed at `XBOX_KERNEL_DATA_BASE` (0x00740000) [src/kernel/xbox_memory_layout.h:108]().

| Data Export | Offset | Description |
| :--- | :--- | :--- |
| `XboxHardwareInfo` | 0x000 | Retail/Devkit flags, GPU/MCP revisions [src/kernel/kernel_bridge.c:102-109]() |
| `XboxKrnlVersion` | 0x010 | Kernel Major/Minor/Build (5849) [src/kernel/kernel_bridge.c:111-120]() |
| `KeTickCount` | 0x020 | Updated every ~1ms by a background thread [src/kernel/kernel_bridge.c:122-125]() |

## Code Entity Map: Memory Subsystem
The following diagram maps the logical memory concepts to the C implementation functions and global variables.

**Diagram: Memory Management Implementation**
```mermaid
graph LR
    subgraph "Kernel API (kernel_memory.c / kernel_pool.c)"
        MM_CONTIG["xbox_MmAllocateContiguousMemory"]
        MM_SYS["xbox_MmAllocateSystemMemory"]
        EX_POOL["xbox_ExAllocatePool"]
    end

    subgraph "VA Management (xbox_memory_layout.c)"
        G_MEM_OFF["g_xbox_mem_offset"]
        G_MEM_BASE["g_memory_base"]
        HEAP_ALLOC["xbox_HeapAlloc"]
    end

    subgraph "Win32 Backends"
        V_ALLOC["VirtualAlloc"]
        H_ALLOC["HeapAlloc"]
        FILE_MAP["CreateFileMapping"]
    end

    MM_CONTIG --> V_ALLOC
    MM_SYS --> V_ALLOC
    EX_POOL --> H_ALLOC
    
    HEAP_ALLOC -->|"Uses"| G_MEM_BASE
    G_MEM_BASE -->|"Initialized via"| FILE_MAP
```
Sources: [src/kernel/kernel_memory.c:38-43](), [src/kernel/kernel_pool.c:13-18](), [src/kernel/xbox_memory_layout.c:55-106]()

### Memory Initialization Flow
1.  **`xbox_MemoryLayoutInit`** is called with the XBE data [src/kernel/xbox_memory_layout.c:69]().
2.  It creates a 64 MB file mapping [src/kernel/xbox_memory_layout.c:99]().
3.  It attempts to map the base view at `XBOX_BASE_ADDRESS` (0x00010000). If occupied, it probes higher addresses until a range is found [src/kernel/xbox_memory_layout.c:120-148]().
4.  It calculates `g_xbox_mem_offset` [src/kernel/xbox_memory_layout.c:158]().
5.  It copies XBE sections (`.rdata`, `.data`) to the mapped region and zeroes the BSS [src/kernel/xbox_memory_layout.c:180-220]().
6.  It maps the 28 mirror views [src/kernel/xbox_memory_layout.c:265-285]().

Sources: [src/kernel/kernel_bridge.c:1-150](), [src/kernel/kernel_memory.c:1-110](), [src/kernel/kernel_pool.c:1-50](), [src/kernel/xbox_memory_layout.h:1-170](), [src/kernel/xbox_memory_layout.c:1-300]()

---

# Page: File I/O and Path Translation

# File I/O and Path Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_file.c](src/kernel/kernel_file.c)
- [src/kernel/kernel_io.c](src/kernel/kernel_io.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)

</details>



The Xbox kernel provides a set of NT-style File I/O APIs (e.g., `NtCreateFile`, `NtReadFile`) that operate on device-specific paths. In `xboxrecomp`, these calls are intercepted by the kernel bridge and translated into standard host filesystem operations. This involves a complex mapping layer that converts Xbox device strings (like `D:\` or `\Device\CdRom0`) into absolute paths on the host machine, ensuring that game assets and save data are correctly routed to the `game_dir` and `save_dir` respectively.

### Path Translation Logic

Path translation is handled by `kernel_path.c`, which maintains a set of `path_rule` structures to map Xbox-specific prefixes to host directories [src/kernel/kernel_path.c:37-42]().

#### Mapping Table (path_rule)
The translation engine recognizes several standard Xbox partitions and device names:

| Xbox Prefix | Target Root | Sub-directory | Description |
|:---|:---|:---|:---|
| `\Device\CdRom0\` | `game_dir` | None | Primary game data partition |
| `D:\` | `game_dir` | None | Drive alias for the DVD/Game directory |
| `T:\` | `save_dir` | `\TitleData` | Title-specific persistent storage |
| `U:\` | `save_dir` | `\UserData` | User-specific persistent storage |
| `Z:\` | `save_dir` | `\Cache` | Temporary utility/cache partition |
| `Y:\` | `game_dir` | None | Dashboard partition (mapped to game dir) |

**Sources:** [src/kernel/kernel_path.c:44-60]()

#### The Translation Process
1. **Initialization**: `xbox_path_init` is called during startup to establish the base `s_game_dir` and `s_save_dir` [src/kernel/kernel_path.c:73-105]().
2. **Prefix Matching**: `xbox_translate_path` iterates through `s_rules` using `match_prefix` (a case-insensitive comparison) to find the longest matching Xbox path prefix [src/kernel/kernel_path.c:120-128]().
3. **Path Construction**:
   - The prefix is stripped from the Xbox path.
   - Forward slashes `/` are normalized to backslashes `\` for Win32 or vice versa for POSIX [src/kernel/kernel_path.c:139-141]().
   - The remaining path is appended to the identified `base_dir` and any required `sub_dir` [src/kernel/kernel_path.c:146-154]().
4. **Directory Creation**: For save-related paths (T:, U:, Z:), the system automatically ensures the target host directories exist using `CreateDirectoryW` or `mkdir_p` [src/kernel/kernel_path.c:150-151]().

**Sources:** [src/kernel/kernel_path.c:107-159](), [src/kernel/kernel_path.c:226-278]()

### File I/O Bridge Functions

The core I/O operations are implemented in `kernel_file.c`, which bridges the Xbox `Nt*` functions to the host OS. The implementation supports both Win32 (via `CreateFileW`) and POSIX (via `open`/`read`/`write`) backends [src/kernel/kernel_file.c:10-15]().

#### Key Functions
- `xbox_NtCreateFile`: Translates `PXBOX_OBJECT_ATTRIBUTES` to a host path, converts Xbox `CreateDisposition` (e.g., `XBOX_FILE_OPEN_IF`) to host flags, and returns a standard host `HANDLE` [src/kernel/kernel_file.c:99-157]().
- `xbox_NtReadFile` / `xbox_NtWriteFile`: Performs synchronous or asynchronous I/O. If a `ByteOffset` is provided, it uses `OVERLAPPED` I/O on Windows or `pread`/`pwrite` on POSIX to ensure atomicity [src/kernel/kernel_file.c:159-200]().
- `xbox_NtQueryInformationFile`: Handles requests for file metadata, such as `FileStandardInformation` (size) and `FileInternalInformation` [src/kernel/kernel_file.c:248-313]().

#### XBOX_IO_STATUS_BLOCK
All Xbox I/O functions return status information through the `XBOX_IO_STATUS_BLOCK` structure. The bridge functions manually populate this structure with `NTSTATUS` codes and the number of bytes transferred (`Information` field) to maintain compatibility with the recompiled game code [src/kernel/kernel_file.c:137-140](), [src/kernel/kernel_file.c:182-185]().

### Data Flow: Path Translation

The following diagram illustrates how an Xbox file request is transformed into a host filesystem call.

**Path Translation Data Flow**
```mermaid
graph TD
    subgraph "Xbox Virtual Space"
        A["Game Code Calls NtCreateFile"] -- "D:\data\models.bin" --> B["kernel_bridge.c"]
    end

    subgraph "Translation Layer (kernel_path.c)"
        B --> C{"xbox_translate_path"}
        C -- "Matches 'D:\'" --> D["s_rules[2]"]
        D --> E["Base: s_game_dir"]
        E --> F["Result: C:\Games\B3\data\models.bin"]
    end

    subgraph "Host OS Space"
        F --> G["CreateFileW (Win32)"]
        F --> H["open (POSIX)"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
```
**Sources:** [src/kernel/kernel_bridge.c:12-25](), [src/kernel/kernel_path.c:107-134](), [src/kernel/kernel_file.c:113-132]()

### Entity Mapping: Xbox Kernel to Runtime Implementation

This diagram maps the Xbox Kernel API names to the specific implementation functions and data structures within the `xboxrecomp` runtime.

**Kernel I/O Entity Mapping**
```mermaid
graph LR
    subgraph "Xbox Kernel API (Logical)"
        NT_CF["NtCreateFile"]
        NT_RF["NtReadFile"]
        OBJ_ATTR["OBJECT_ATTRIBUTES"]
        IO_STAT["IO_STATUS_BLOCK"]
    end

    subgraph "Runtime Implementation (Code)"
        impl_CF["xbox_NtCreateFile"]
        impl_RF["xbox_NtReadFile"]
        struct_OA["PXBOX_OBJECT_ATTRIBUTES"]
        struct_ISB["PXBOX_IO_STATUS_BLOCK"]
        rule_map["path_rule s_rules[]"]
    end

    NT_CF --> impl_CF
    NT_RF --> impl_RF
    OBJ_ATTR --> struct_OA
    IO_STAT --> struct_ISB
    
    impl_CF -.-> rule_map
    struct_OA -.-> rule_map
    
    linkStyle 0,1,2,3 stroke:#000,stroke-width:2px
```
**Sources:** [src/kernel/kernel_file.c:99-103](), [src/kernel/kernel_file.c:159-163](), [src/kernel/kernel_path.c:37-42](), [src/kernel/kernel_file.c:33-39]()

### I/O Manager Stubs
The Xbox kernel includes an I/O Manager (`Io*` functions) primarily used by drivers. Since `xboxrecomp` replaces hardware-level drivers with high-level HLE implementations (like D3D11 for graphics), many of these functions are implemented as functional stubs in `kernel_io.c`.

- `xbox_IoCreateDevice`: Allocates a `XBOX_FAKE_DEVICE` structure to satisfy XDK library checks without implementing actual device stacks [src/kernel/kernel_io.c:45-86]().
- `xbox_IoBuildDeviceIoControlRequest`: Returns `STATUS_SUCCESS` immediately, as IOCTLs are typically handled by the replaced subsystem libraries rather than the kernel bridge [src/kernel/kernel_io.c:196-222]().

**Sources:** [src/kernel/kernel_io.c:1-10](), [src/kernel/kernel_io.c:38-43]()

---

# Page: Threading, Synchronization, and Other Kernel Services

# Threading, Synchronization, and Other Kernel Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kernel/kernel_crypto.c](src/kernel/kernel_crypto.c)
- [src/kernel/kernel_hal.c](src/kernel/kernel_hal.c)
- [src/kernel/kernel_ob.c](src/kernel/kernel_ob.c)
- [src/kernel/kernel_rtl.c](src/kernel/kernel_rtl.c)
- [src/kernel/kernel_sync.c](src/kernel/kernel_sync.c)
- [src/kernel/kernel_thread.c](src/kernel/kernel_thread.c)
- [src/kernel/kernel_xbox.c](src/kernel/kernel_xbox.c)

</details>



This page documents the high-level emulation (HLE) of the Xbox kernel's threading, synchronization, runtime library (RTL), and cryptographic services. These services bridge the gap between the original Xbox's kernel-mode environment and the standard Win32 user-mode environment where the recompiled code executes.

## Threading Model

The `xboxrecomp` project implements a cooperative threading model that maps Xbox system threads to native Win32 threads. While the original Xbox kernel manages hardware-level context switching, the recompiled environment relies on the Win32 scheduler via `CreateThread` [src/kernel/kernel_thread.c:107-108]().

### Thread Creation and Management
The primary entry point for thread creation is `PsCreateSystemThreadEx`. Because Xbox thread routines use a specific `__stdcall void(*)(PVOID)` signature [src/kernel/kernel_thread.c:9](), the runtime uses a wrapper function, `xbox_thread_wrapper`, to bridge the calling convention and handle thread-local data cleanup [src/kernel/kernel_thread.c:29-46]().

| Xbox Function | Win32 Mapping | Notes |
|:---|:---|:---|
| `PsCreateSystemThreadEx` | `CreateThread` | Wraps routine to match `DWORD WINAPI` [src/kernel/kernel_thread.c:68-125]() |
| `PsTerminateSystemThread` | `ExitThread` | Terminates the calling thread [src/kernel/kernel_thread.c:134-144]() |
| `KeDelayExecutionThread` | `SleepEx` / `Sleep` | Handles NT 100ns units (negative = relative) [src/kernel/kernel_thread.c:157-201]() |
| `KeSetPriorityThread` | `SetThreadPriority` | Maps `KPRIORITY` increments to Win32 levels [src/kernel/kernel_thread.c:203-205]() |

**Sources:** [src/kernel/kernel_thread.c:1-205]()

## Synchronization Primitives

Synchronization in the Xbox kernel is heavily based on the NT model. `xboxrecomp` maps these primitives to native Win32 synchronization objects.

### Events, Semaphores, and Mutexes
The kernel bridge translates Xbox object types to Win32 equivalents:
*   **Events**: `XboxNotificationEvent` maps to manual-reset events; `XboxSynchronizationEvent` maps to auto-reset events [src/kernel/kernel_sync.c:76-77]().
*   **Semaphores**: Implemented via `CreateSemaphoreW` [src/kernel/kernel_sync.c:145]().
*   **Wait Functions**: `KeWaitForSingleObject` and `NtWaitForMultipleObjectsEx` convert NT 100ns intervals to Win32 milliseconds using `xbox_nt_timeout_to_ms` [src/kernel/kernel_sync.c:28-52]().

### Threading and Sync Code Entity Map
This diagram illustrates how Xbox kernel symbols are linked to their C implementation and underlying Win32 APIs.

Title: Threading and Sync Entity Mapping
```mermaid
graph TD
    subgraph "Xbox Kernel Symbols"
        A["PsCreateSystemThreadEx"]
        B["KeWaitForSingleObject"]
        C["NtCreateEvent"]
    end

    subgraph "C Runtime Implementation (xbox_kernel)"
        A1["xbox_PsCreateSystemThreadEx"]
        B1["xbox_KeWaitForSingleObject"]
        C1["xbox_NtCreateEvent"]
        W1["xbox_thread_wrapper"]
    end

    subgraph "Win32 API"
        A2["CreateThread"]
        B2["WaitForSingleObjectEx"]
        C2["CreateEventW"]
    end

    A --> A1
    A1 --> W1
    W1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
```
**Sources:** [src/kernel/kernel_thread.c:68-125](), [src/kernel/kernel_sync.c:62-93](), [src/kernel/kernel_sync.c:226-250]()

## Object Manager

The Xbox Object Manager is simplified in `xboxrecomp`. Since the runtime uses native Win32 `HANDLE` values for most objects, many `Ob*` functions act as thin wrappers or handle-to-pointer pass-throughs.

*   **Reference Counting**: `ObfReferenceObject` and `ObfDereferenceObject` are currently approximate no-ops because Win32 handles manage their own reference counts via the OS [src/kernel/kernel_ob.c:42-61]().
*   **Type Checking**: The system provides dummy non-NULL pointers for `xbox_PsThreadObjectType` and `xbox_ExEventObjectType` to allow game-side type validation to pass [src/kernel/kernel_ob.c:24-28]().
*   **Handle Resolution**: `ObReferenceObjectByHandle` simply returns the `HANDLE` as the object pointer, as the recompiled `Ke*` functions are designed to treat object pointers as Win32 handles [src/kernel/kernel_ob.c:72-94]().

**Sources:** [src/kernel/kernel_ob.c:1-126]()

## Runtime Library (RTL) and String Functions

The RTL provides string manipulation, memory comparison, and critical section management.

### String Handling
Xbox uses `XBOX_ANSI_STRING` and `XBOX_UNICODE_STRING` structures. The bridge implements standard NT string initialization and conversion:
*   `RtlInitAnsiString`: Sets length and buffer pointer [src/kernel/kernel_rtl.c:20-32]().
*   `RtlAnsiStringToUnicodeString`: Uses `MultiByteToWideChar` to convert between formats, optionally allocating memory via `HeapAlloc` [src/kernel/kernel_rtl.c:52-84]().

### Critical Sections
The Xbox `CRITICAL_SECTION` (20 bytes) is smaller than the Win32 64-bit `CRITICAL_SECTION` (40 bytes). To avoid memory corruption, `xbox_RtlEnterCriticalSection` and related functions are currently implemented as **no-ops** [src/kernel/kernel_rtl.c:173-189](). This is safe because the recompiled code executes in a single-threaded cooperative fashion where Xbox threads do not truly preempt each other in a way that requires these locks.

**Sources:** [src/kernel/kernel_rtl.c:1-190]()

## Cryptographic Services

The Xbox kernel exports several crypto functions used for save game signing and content verification.

*   **SHA-1**: Implemented as a software-based transform to ensure byte-exact compatibility with the original Xbox/FIPS 180-1 implementation [src/kernel/kernel_crypto.c:55-113](). This avoids issues with the small 92-byte `XBOX_SHA_CONTEXT` structure which cannot fit a native Win32 `BCRYPT_HASH_HANDLE` [src/kernel/kernel_crypto.c:49-53]().
*   **RC4**: Standard ARC4 stream cipher implemented manually in `xbox_XcRC4Key` and `xbox_XcRC4Crypt` [src/kernel/kernel_crypto.c:205-230]().

**Sources:** [src/kernel/kernel_crypto.c:1-230]()

## Hardware Abstraction Layer (HAL)

The HAL provides low-level timing and processor state management.

### IRQL Simulation
Xbox uses Interrupt Request Levels (IRQL) for synchronization. `xboxrecomp` simulates this using a thread-local variable `g_current_irql` [src/kernel/kernel_hal.c:32]().
*   `KfRaiseIrql`: Raises the current thread's IRQL and returns the old level [src/kernel/kernel_hal.c:38-50]().
*   `KfLowerIrql`: Lowers the IRQL [src/kernel/kernel_hal.c:56-65]().

### Timing and Stalls
*   **Performance Counters**: Mapped 1:1 to `QueryPerformanceCounter` and `QueryPerformanceFrequency` [src/kernel/kernel_hal.c:100-112]().
*   **Processor Stall**: `KeStallExecutionProcessor` performs a busy-wait loop using performance counters to achieve microsecond-precision delays [src/kernel/kernel_hal.c:134-149]().

### HAL and Crypto Entity Map
This diagram maps hardware-centric and cryptographic kernel services to their implementation logic.

Title: HAL and Crypto Entity Mapping
```mermaid
graph LR
    subgraph "Kernel Exports"
        H1["KfRaiseIrql"]
        H2["KeStallExecutionProcessor"]
        C1["XcSHAUpdate"]
        C2["XcRC4Crypt"]
    end

    subgraph "Implementation Logic"
        I1["g_current_irql (TLS)"]
        I2["QueryPerformanceCounter"]
        I3["sha1_transform"]
        I4["RC4 PRGA Loop"]
    end

    H1 --> I1
    H2 --> I2
    C1 --> I3
    C2 --> I4
```
**Sources:** [src/kernel/kernel_hal.c:32-50](), [src/kernel/kernel_hal.c:134-149](), [src/kernel/kernel_crypto.c:130-161](), [src/kernel/kernel_crypto.c:229-239]()

## Xbox Identity and Settings

The kernel provides global data structures representing the hardware and system configuration.

*   **Hardware Info**: `xbox_HardwareInfo` reports a standard Retail Xbox with an NV2A D2 GPU revision [src/kernel/kernel_xbox.c:23-29]().
*   **Non-Volatile Settings**: `ExQueryNonVolatileSetting` emulates the Xbox EEPROM, returning hardcoded defaults for North America (Region 1), NTSC video with widescreen/HDTV support, and English language [src/kernel/kernel_xbox.c:115-198]().
*   **Section Loading**: `XeLoadSection` and `XeUnloadSection` are reference-counting no-ops, as the entire recompiled executable is already resident in memory [src/kernel/kernel_xbox.c:71-100]().

**Sources:** [src/kernel/kernel_xbox.c:1-200]()

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/d3d8_gl.c](src/d3d/d3d8_gl.c)
- [src/platform/CMakeLists.txt](src/platform/CMakeLists.txt)
- [src/platform/win32_compat.c](src/platform/win32_compat.c)
- [src/platform/win32_compat.h](src/platform/win32_compat.h)
- [src/platform/xbox_winnt.h](src/platform/xbox_winnt.h)

</details>



The **Platform Abstraction Layer (PAL)** provides a consistent Win32/NT-style programming interface across different host operating systems. It is divided into two primary components: `xbox_winnt.h`, which establishes the type vocabulary required by the Xbox kernel HLE, and `win32_compat.c`, which provides a POSIX-based implementation of Win32 primitives for Linux hosts.

## Type Vocabulary (`xbox_winnt.h`)

The Xbox kernel is a derivative of the Windows NT kernel, and its API signatures utilize NT types such as `NTSTATUS`, `HANDLE`, and `LARGE_INTEGER` [src/platform/xbox_winnt.h:4-6](). On Windows hosts, this header simply includes `<windows.h>` [src/platform/xbox_winnt.h:57](). On Linux, it defines the exact same vocabulary using `stdint.h` and standard POSIX types [src/platform/xbox_winnt.h:69-72]().

### Key Type Definitions (Linux)
| NT Type | POSIX / C11 Underlying Type | Notes |
| :--- | :--- | :--- |
| `HANDLE` | `void*` | Opaque pointer [src/platform/xbox_winnt.h:135]() |
| `WCHAR` | `uint16_t` | Explicitly 16-bit UTF-16, matching Xbox [src/platform/xbox_winnt.h:145]() |
| `NTSTATUS` | `int32_t` (LONG) | Used for kernel return codes [src/platform/xbox_winnt.h:169-170]() |
| `LARGE_INTEGER` | `union` of `struct` and `int64_t` | 64-bit signed integer with part access [src/platform/xbox_winnt.h:172-176]() |
| `CRITICAL_SECTION` | `struct` with `uint8_t _backing[40]` | Sized to fit a `pthread_mutex_t` [src/platform/xbox_winnt.h:197-206]() |

### Calling Conventions
On x86-64, SysV and Windows have different ABIs, but within the recompiled environment, calling convention macros like `__stdcall`, `__cdecl`, and `WINAPI` expand to nothing on Linux because the host compiler (GCC/Clang) uses a single 64-bit convention [src/platform/xbox_winnt.h:78-87]().

## Win32 Compatibility Layer (`win32_compat.c`)

The compatibility layer implements generic OS primitives (threads, events, mutexes, atomics) on top of POSIX APIs [src/platform/win32_compat.c:4-6](). This allows the Xbox-specific HLE code in `src/kernel` to remain unchanged regardless of the host OS [src/platform/win32_compat.h:8-9]().

### Synchronization Primitives
*   **Critical Sections:** Implemented using recursive `pthread_mutex_t` [src/platform/win32_compat.c:65-72](). `EnterCriticalSection` and `LeaveCriticalSection` manage the `RecursionCount` and underlying mutex lock [src/platform/win32_compat.c:83-95]().
*   **Condition Variables:** Paired with critical sections via `pthread_cond_t`. `SleepConditionVariableCS` uses `pthread_cond_timedwait` for millisecond-based timeouts [src/platform/win32_compat.c:139-154]().
*   **Atomics:** Win32 `Interlocked` functions (e.g., `InterlockedIncrement`, `InterlockedCompareExchange`) are mapped to GCC/Clang `__atomic` built-ins with `__ATOMIC_SEQ_CST` memory ordering [src/platform/win32_compat.c:44-53]().

### Waitable Objects and Handles
The PAL implements a generic handle table using the `w32_object` structure. This structure encapsulates various kernel object types including events, semaphores, mutexes, threads, and file mappings [src/platform/win32_compat.c:172-177]().

**Entity Mapping: Win32 Objects to POSIX Entities**
```mermaid
graph TD
    subgraph "Win32 API Space"
        H["HANDLE"]
        WFSO["WaitForSingleObject"]
        CE["CreateEventA"]
        CT["CreateThread"]
    end

    subgraph "win32_compat.c Implementation"
        W32OBJ["struct w32_object"]
        KIND["w32_kind enum"]
        PLOCK["pthread_mutex_t lock"]
        PCOND["pthread_cond_t cond"]
    end

    subgraph "POSIX / Linux Space"
        PMUTEX["pthread_mutex_t"]
        PTHREAD["pthread_t"]
        MMAP["mmap / memfd_create"]
    end

    H --> W32OBJ
    WFSO --> PLOCK
    WFSO --> PCOND
    CE --> KIND
    CT --> PTHREAD
    W32OBJ --> PMUTEX
    W32OBJ --> PTHREAD
    KIND --> MMAP
```
Sources: [src/platform/win32_compat.c:172-221](), [src/platform/win32_compat.c:420-440]()

### Memory Management
`VirtualAlloc` and `VirtualProtect` are abstracted to allow consistent memory behavior on Linux:
*   **`MEM_RESERVE`**: Implemented using `mmap` with `PROT_NONE` and `MAP_PRIVATE | MAP_ANONYMOUS` [src/platform/win32_compat.c:1165-1175]().
*   **`MEM_COMMIT`**: Uses `mprotect` to grant read/write permissions to previously reserved pages [src/platform/win32_compat.c:1180-1190]().
*   **File Mapping**: `CreateFileMapping` utilizes `memfd_create` (on Linux) to create an anonymous file descriptor that can be mapped into multiple virtual address ranges, facilitating the Xbox memory mirroring (aliasing) required by the hardware [src/platform/win32_compat.c:1250-1270]().

## Threading and APCs
`CreateThread` allocates a `w32_object` of kind `K_THREAD` and spawns a native `pthread` [src/platform/win32_compat.c:645-660](). 

The PAL supports **Asynchronous Procedure Calls (APCs)** via `QueueUserAPC`. Because POSIX does not have a native "alertable wait" state identical to Windows, the PAL implements this by checking the `apc_count` inside `WaitForSingleObjectEx` and executing pending functions when the `alertable` flag is set [src/platform/win32_compat.c:610-630]().

**Data Flow: Thread Creation and APC Dispatch**
```mermaid
sequenceDiagram
    participant App as "Recompiled Game"
    participant PAL as "win32_compat.c"
    participant PTH as "pthread_create"

    App->>PAL: CreateThread(start_routine)
    PAL->>PAL: Allocate w32_object (K_THREAD)
    PAL->>PTH: pthread_create(w32_thread_proxy)
    PTH-->>PAL: Thread ID
    PAL-->>App: HANDLE

    Note over App, PTH: Later: APC Dispatch
    App->>PAL: QueueUserAPC(func, handle, data)
    PAL->>PAL: Append to apc_func[W32_MAX_APC]
    App->>PAL: SleepEx(ms, alertable=TRUE)
    PAL->>PAL: Check apc_count > 0
    PAL->>App: Execute func(data)
```
Sources: [src/platform/win32_compat.c:642-680](), [src/platform/win32_compat.c:610-635](), [src/platform/win32_compat.h:141-156]()

## Build System Integration
The PAL is defined as a CMake library. On Windows, it is an `INTERFACE` library that provides headers but relies on the host's `kernel32.lib`. On Linux, it is a `STATIC` library containing `win32_compat.c` and links against `Threads::Threads` (pthreads) [src/platform/CMakeLists.txt:15-25]().

Sources:
* [src/platform/xbox_winnt.h:1-206]()
* [src/platform/win32_compat.c:1-1270]()
* [src/platform/win32_compat.h:1-166]()
* [src/platform/CMakeLists.txt:1-28]()

---

# Page: Graphics: D3D8 to D3D11 Translation

# Graphics: D3D8 to D3D11 Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/d3d-translation.md](docs/technical/d3d-translation.md)
- [src/d3d/README.md](src/d3d/README.md)
- [src/d3d/d3d8_device.c](src/d3d/d3d8_device.c)
- [src/d3d/d3d8_internal.h](src/d3d/d3d8_internal.h)

</details>



The `xbox_d3d8` library implements a compatibility layer that translates the Xbox's modified Direct3D 8 API into modern Direct3D 11 calls. Because the recompiled game code interacts with the GPU via COM vtable pointers, this library intercepts those calls, maintains a shadow of the Xbox GPU state, and flushes that state to D3D11 during draw calls [docs/technical/d3d-translation.md:5-16]().

## Architecture Overview

The translation layer sits between the recompiled game code and the host D3D11 runtime. It handles the mapping of Xbox-specific hardware features (like NV2A register combiners and swizzled textures) to HLSL shaders and DXGI resource formats.

### System to Code Entity Mapping

The following diagram illustrates how the D3D8 COM interfaces used by the game are mapped to internal D3D11-backed structures.

**D3D8 to D3D11 Bridge**
```mermaid
graph TD
    subgraph "Game Logic Space"
        A["IDirect3DDevice8 vtable call"]
        B["IDirect3DVertexBuffer8 pointer"]
    end

    subgraph "xbox_d3d8 Translation Layer"
        C["g_device_vtbl (IDirect3DDevice8Vtbl)"]
        D["D3D8VertexBuffer (Internal Struct)"]
        E["D3D8DeviceState (Global State)"]
    end

    subgraph "D3D11 Host Space"
        F["ID3D11DeviceContext"]
        G["ID3D11Buffer"]
    end

    A -->|"Intercepted by"| C
    B -->|"Cast to"| D
    C -->|"Updates"| E
    D -->|"Wraps"| G
    E -->|"Dispatches to"| F
```
Sources: [src/d3d/d3d8_device.c:33-68](), [src/d3d/d3d8_internal.h:56-66](), [docs/technical/d3d-translation.md:11-28]()

## COM Vtable Interception

Xbox D3D8 uses COM interfaces where game code calls methods through vtable offsets (e.g., `call [ecx + 0x40]`). The library provides a static `g_device_vtbl` containing over 100 function pointers that match the IDirect3DDevice8 layout [docs/technical/d3d-translation.md:30-69]().

| D3D8 Method | Translation Action |
| :--- | :--- |
| `SetRenderState` | Updates `g_device_state.render_states` and marks state as dirty [src/d3d/d3d8_device.c:51]() |
| `SetTexture` | Binds resource to `g_cur_textures` array [src/d3d/d3d8_device.c:80]() |
| `DrawPrimitive` | Triggers a state flush and issues `ID3D11DeviceContext::Draw` [src/d3d/README.md:54-60]() |
| `Present` | Calls `IDXGISwapChain::Present` and pumps Win32 messages [src/d3d/d3d8_device.c:89-102]() |

Sources: [src/d3d/d3d8_device.c:89-102](), [docs/technical/d3d-translation.md:56-69]()

## Resource and State Management

The library maintains a parallel state: the **D3D8 state** (what the game thinks is set) and the **D3D11 state** (the actual GPU state).

### State Lifecycle
1. **State Update**: When the game calls `SetRenderState`, the value is stored in `D3D8DeviceState` [src/d3d/d3d8_device.c:51]().
2. **Dirty Tracking**: Resources like `D3D8VertexBuffer` use a `dirty` flag set during `Unlock` [src/d3d/d3d8_internal.h:65]().
3. **Draw Call Flush**: On a draw command, `d3d8_states_apply()` converts D3D8 render states into cached D3D11 state objects (Blend, Rasterizer, DepthStencil) [src/d3d/d3d8_internal.h:150-154]().

**Draw Call Execution Flow**
```mermaid
sequenceDiagram
    participant Game as Recompiled Game
    participant D3D8 as xbox_d3d8 (d3d8_device.c)
    participant State as d3d8_states.c
    participant D3D11 as D3D11 Runtime

    Game->>D3D8: SetRenderState(D3DRS_ZENABLE, TRUE)
    D3D8->>D3D8: Update render_states[D3DRS_ZENABLE]
    Game->>D3D8: DrawPrimitive(D3DPT_TRIANGLELIST, ...)
    D3D8->>State: d3d8_states_apply()
    State->>D3D11: PSSetSamplers()
    State->>D3D11: OMSetDepthStencilState()
    D3D8->>D3D11: Draw()
```
Sources: [src/d3d/d3d8_device.c:50-68](), [src/d3d/d3d8_internal.h:145-155](), [src/d3d/README.md:41-60]()

## Sub-Subsystems

The translation process is divided into several specialized components:

*   **[D3D8 Device and Draw Pipeline](#5.1)**: Manages the `D3D8DeviceState` structure, viewport, transforms, and the lifecycle of a frame present.
*   **[Vertex Shader Translation (NV2A Microcode to HLSL)](#5.2)**: Converts NV2A microcode (v0-v15, R0-R11) into HLSL. Handles the mapping of vertex constants (c0-c191) to D3D11 constant buffers.
*   **[Register Combiners and Fixed-Function Shaders](#5.3)**: Emulates the Xbox's unique 8-stage RGB/Alpha register combiners using generated HLSL pixel shaders.
*   **[Resource Management and Texture Swizzling](#5.4)**: Wraps D3D11 buffers and textures. Implements the Morton-order (Z-order) swizzle/unswizzle logic required for Xbox texture formats.
*   **[D3D8LTCG and Push Buffer Replay](#5.5)**: Handles Link-Time Code Generation (LTCG) variants of the D3D8 library and provides a replay system for games that write directly to the GPU push buffer.

Sources: [src/d3d/d3d8_internal.h:56-155](), [src/d3d/README.md:62-185]()

---

# Page: D3D8 Device and Draw Pipeline

# D3D8 Device and Draw Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/d3d8_device.c](src/d3d/d3d8_device.c)
- [src/d3d/d3d8_internal.h](src/d3d/d3d8_internal.h)
- [src/d3d/d3d8_xbox.h](src/d3d/d3d8_xbox.h)

</details>



The `xbox_d3d8` library implements the Xbox Direct3D 8 API by translating calls to a modern D3D11 backend. Because Xbox games were written for a fixed-hardware target (the NV2A GPU), the API contains numerous extensions and behaviors not present in PC D3D8, such as register combiners, specific swizzled texture formats, and unique primitive topologies like `D3DPT_QUADLIST`.

## Device Lifecycle and Initialization

The entry point for the graphics subsystem is `xbox_Direct3DCreate8`, which returns a singleton `IDirect3D8` interface [src/d3d/d3d8_device.c:215-220](). The actual hardware abstraction occurs during `IDirect3D8::CreateDevice`, which initializes the `D3D8DeviceState` and the underlying D3D11 swap chain.

### The D3D8DeviceState Structure
The `D3D8DeviceState` structure tracks the complete logical state of the Xbox GPU to ensure that subsequent draw calls can be correctly translated to D3D11's stateless model.

| Field | Description |
| :--- | :--- |
| `d3d11_device` / `d3d11_context` | Primary D3D11 handles for resource creation and command emission [src/d3d/d3d8_device.c:35-36](). |
| `render_states[256]` | Array of D3D8 render states (e.g., `D3DRS_ZENABLE`, `D3DRS_ALPHABLENDENABLE`) [src/d3d/d3d8_device.c:51](). |
| `tss[4][32]` | Texture Stage States for up to 4 stages, including color/alpha ops and arguments [src/d3d/d3d8_device.c:52](). |
| `transforms[512]` | Matrix stack for World, View, Projection, and Texture transforms [src/d3d/d3d8_device.c:53](). |
| `vertex_shader` | The current FVF (Fixed Function) or handle to a programmable NV2A vertex shader [src/d3d/d3d8_device.c:60](). |

### System Initialization Flow
The following diagram illustrates the relationship between the recompiled game code and the initialization entities in `d3d8_device.c`.

**Device Creation and Context Mapping**
```mermaid
graph TD
    subgraph "Game Logic (Recompiled x86)"
        A["Direct3DCreate8()"] --> B["IDirect3D8::CreateDevice()"]
    end

    subgraph "xbox_d3d8 Library (C Runtime)"
        B --> C["d3d8_CreateDevice"]
        C --> D["d3d11_create_device_and_swap_chain"]
        D --> E["ID3D11Device"]
        D --> F["IDXGISwapChain"]
        C --> G["d3d8_states_init"]
        C --> H["d3d8_shaders_init"]
        C --> I["up_ring_init"]
    end

    E -.-> J["g_device_state.d3d11_device"]
    G -.-> K["Default RenderStates"]
    I -.-> L["DrawPrimitiveUP Ring Buffer"]
```
**Sources:** [src/d3d/d3d8_device.c:236-285](), [src/d3d/d3d8_device.c:142-182](), [src/d3d/d3d8_internal.h:33-68]()

## The Draw Call Lifecycle

When the game calls `IDirect3DDevice8::DrawPrimitive` or `DrawIndexedPrimitive`, the runtime must bridge the gap between Xbox-specific state and D3D11's pipeline state objects (PSOs).

### 1. Shader Selection and Combiner Setup
The runtime first determines if the game is using the Fixed Function Pipeline (FFP) via an FVF or a programmable NV2A vertex shader [src/d3d/d3d8_device.c:580-590]().
- **Vertex Shaders:** If a shader handle is set, `d3d8_vsh_prepare_draw` is called to bind the translated HLSL shader.
- **Register Combiners:** The NV2A's complex pixel pipeline is emulated via `d3d8_combiners_prepare_draw`, which generates or retrieves a pixel shader that matches the current Texture Stage States (TSS) [src/d3d/d3d8_internal.h:131-133]().

### 2. State Application
Before the draw, `d3d8_states_apply` maps the cached `render_states` to D3D11 state objects:
- **Rasterizer State:** Maps `D3DRS_CULLMODE` and `D3DRS_FILLMODE`.
- **Depth Stencil State:** Maps `D3DRS_ZENABLE`, `D3DRS_ZWRITEENABLE`, and stencil operations.
- **Blend State:** Maps `D3DRS_ALPHABLENDENABLE` and blend factors [src/d3d/d3d8_internal.h:150-151]().

### 3. Topology Mapping and Conversion
Xbox D3D8 supports topologies that D3D11 does not support natively, specifically `D3DPT_QUADLIST`.

| Xbox Topology | D3D11 Topology | Implementation Note |
| :--- | :--- | :--- |
| `D3DPT_TRIANGLEFAN` | `D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST` | Converted to list via index buffer manipulation [src/d3d/d3d8_device.c:545-555](). |
| `D3DPT_QUADLIST` | `D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST` | Every 4 vertices are converted to 2 triangles (indices 0,1,2 and 0,2,3) [src/d3d/d3d8_device.c:556-565](). |

**Draw Call Execution Flow**
```mermaid
sequenceDiagram
    participant G as Game (RW)
    participant D as IDirect3DDevice8
    participant S as Shader/Combiner Cache
    participant R as D3D11 Context

    G->>D: DrawPrimitive(Type, Start, Count)
    D->>S: d3d8_shaders_prepare_draw(FVF)
    S-->>D: Bind Vertex Shader & Input Layout
    D->>S: d3d8_combiners_prepare_draw()
    S-->>D: Bind Pixel Shader (Combiner Emulation)
    D->>D: d3d8_states_apply()
    D->>R: IASetPrimitiveTopology()
    D->>R: Draw()
```
**Sources:** [src/d3d/d3d8_device.c:520-610](), [src/d3d/d3d8_internal.h:128-133](), [src/d3d/d3d8_xbox.h:148-157]()

## DrawPrimitiveUP and the Ring Buffer

`DrawPrimitiveUP` (User Pointer) allows the game to draw using vertices stored in arbitrary system memory. Since D3D11 requires vertices to be in an `ID3D11Buffer`, `xboxrecomp` implements a dynamic **Ring Buffer** [src/d3d/d3d8_device.c:84, 1160-1200]().

1. **Allocation:** `up_ring_alloc` finds a slice of a large pre-allocated `ID3D11Buffer`.
2. **Upload:** `memcpy` or `Map/Unmap` is used to move the game's system memory vertices into the GPU-visible ring buffer.
3. **Draw:** The `Draw` call is issued with an offset into this buffer.
4. **Synchronization:** If the ring buffer wraps around, the runtime issues a discard or waits to prevent overwriting data currently in flight on the GPU.

**Sources:** [src/d3d/d3d8_device.c:1150-1220]()

## Present and Frame Pumping

The `d3d8_PresentFrame` function serves as the heartbeat of the runtime. Unlike the original Xbox, which had exclusive control of the hardware, the recompiled version must coexist with the host OS.

- **Message Pumping:** Calls `PeekMessageA`/`DispatchMessageA` to keep the Win32 window responsive [src/d3d/d3d8_device.c:92-97]().
- **Swap Chain Present:** Calls `IDXGISwapChain::Present` with a sync interval of 1 to emulate the Xbox's VSync behavior [src/d3d/d3d8_device.c:100-101]().

**Sources:** [src/d3d/d3d8_device.c:89-102]()

---

# Page: Vertex Shader Translation (NV2A Microcode to HLSL)

# Vertex Shader Translation (NV2A Microcode to HLSL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/CMakeLists.txt](src/d3d/CMakeLists.txt)
- [src/d3d/d3d8_internal.h](src/d3d/d3d8_internal.h)
- [src/d3d/d3d8_vsh.c](src/d3d/d3d8_vsh.c)
- [src/d3d/d3d8_vsh.h](src/d3d/d3d8_vsh.h)

</details>



The Xbox NV2A GPU features a programmable vertex shader unit that is compatible with, and extends, the original GeForce 3/4 vertex shader architecture. Games provide sequences of 128-bit microcode instructions via `D3DDevice_CreateVertexShader`. This module is responsible for parsing this microcode, translating it into HLSL source code, and compiling it into `ID3D11VertexShader` objects for execution on modern hardware.

## NV2A Vertex Shader Architecture

The NV2A vertex shader architecture is a VLIW (Very Long Instruction Word) design where each instruction slot can execute two operations in parallel: a **MAC** (Multiply-Accumulate) unit and an **ILU** (Inverse Logic Unit).

### Register Banks
The translator manages four primary register banks defined in the microcode:
*   **Input Registers (`v0` - `v15`)**: Read-only vertex attributes (e.g., position, normal, texcoords) [src/d3d/d3d8_vsh.h:68-68]().
*   **Temporary Registers (`R0` - `R11`)**: Read/write registers for intermediate calculations [src/d3d/d3d8_vsh.h:71-71]().
*   **Constant Registers (`c0` - `c191`)**: Set via `SetVertexShaderConstant`. These can be indexed using the address register [src/d3d/d3d8_vsh.h:65-65]().
*   **Address Register (`a0`)**: A single integer register used for relative addressing of the constant bank [src/d3d/d3d8_vsh.h:21-21]().

### Output Registers
The NV2A defines specific output semantics mapped to internal registers:
*   `oPos` (Output Position): Aliased to `R12` [src/d3d/d3d8_vsh.h:19-19]().
*   `oD0`, `oD1`: Diffuse and specular colors [src/d3d/d3d8_vsh.h:23-23]().
*   `oT0` - `oT3`: Texture coordinates [src/d3d/d3d8_vsh.h:27-27]().
*   `oFog`, `oPts`: Fog factor and point size [src/d3d/d3d8_vsh.h:24-25]().

**Sources:** [src/d3d/d3d8_vsh.h:14-44](), [src/d3d/d3d8_vsh.h:58-75]()

---

## Translation Pipeline

The translation process follows a multi-stage pipeline that converts raw binary microcode into a functional D3D11 vertex shader.

### 1. Instruction Parsing (`d3d8_vsh_parse`)
The `d3d8_vsh_parse` function iterates through the 128-bit (4 DWORD) instruction slots. It uses `vsh_extract` to pull bitfields from the 128-bit word to populate `NV2AVshInstruction` structures [src/d3d/d3d8_vsh.c:92-105]().

### 2. HLSL Generation (`d3d8_vsh_generate_hlsl`)
The translator generates a complete HLSL string. Key implementation details include:
*   **Constants**: Mapped to a `cbuffer` at `b1` containing 192 `float4` vectors [src/d3d/d3d8_vsh.c:15-15]().
*   **Inputs**: Mapped to `ATTR0-ATTR15` semantics [src/d3d/d3d8_vsh.c:16-16]().
*   **Parallel Execution**: The MAC and ILU operations are emitted as separate HLSL statements within the same instruction cycle to simulate parallel execution [src/d3d/d3d8_vsh.h:29-38]().

### 3. Compilation and Caching
Compiled shaders are stored in a 64-entry shader cache (`NV2A_VS_CACHE_SIZE`) [src/d3d/d3d8_vsh.h:77-77](). The microcode is hashed to determine if a shader has already been translated and compiled, avoiding expensive `D3DCompile` calls during the render loop.

### System Data Flow
The following diagram illustrates the flow from microcode extraction to the final D3D11 Draw call.

**Vertex Shader Translation Flow**
```mermaid
graph TD
    subgraph "NV2A Microcode Space"
        A["Microcode (4xDWORD)"] --> B["d3d8_vsh_parse"]
    end

    subgraph "Translation Engine"
        B --> C["NV2AVshInstruction"]
        C --> D["d3d8_vsh_generate_hlsl"]
        D --> E["HLSL Source String"]
    end

    subgraph "D3D11 Runtime"
        E --> F["D3DCompile"]
        F --> G["ID3D11VertexShader"]
        G --> H["Shader Cache (64 slots)"]
        H --> I["d3d8_shaders_prepare_draw"]
    end

    subgraph "GPU Execution"
        I --> J["ID3D11DeviceContext::VSSetShader"]
    end
```
**Sources:** [src/d3d/d3d8_vsh.c:2-18](), [src/d3d/d3d8_vsh.h:77-77](), [src/d3d/d3d8_internal.h:129-129]()

---

## Execution Units and Opcodes

### MAC Unit (Multiply-Accumulate)
The MAC unit handles vector operations using three source operands (A, B, C).
*   **Opcodes**: `MOV`, `MUL`, `ADD`, `MAD`, `DP3`, `DP4`, `DPH`, `DST`, `MIN`, `MAX`, `SLT`, `SGE`, `ARL` [src/d3d/d3d8_vsh.h:128-144]().
*   **ARL**: Specifically updates the `a0` address register for constant indexing [src/d3d/d3d8_vsh.h:142-142]().

### ILU Unit (Inverse Logic Unit)
The ILU unit handles transcendental and reciprocal operations, usually operating on the `x` component of source operand C.
*   **Opcodes**: `RCP` (Reciprocal), `RSQ` (Reciprocal Square Root), `EXP`, `LOG`, `LIT` (Lighting coefficients) [src/d3d/d3d8_vsh.h:153-163]().

**Sources:** [src/d3d/d3d8_vsh.h:128-163]()

---

## Code Entity Mapping

This diagram maps the architectural components of the NV2A Vertex Shader to their specific implementation structures and functions in the `xboxrecomp` codebase.

**NV2A to Code Mapping**
```mermaid
classDiagram
    class NV2A_Hardware {
        +v0-v15 Inputs
        +c0-c191 Constants
        +R0-R11 Temps
        +a0 Address Reg
    }

    class d3d8_vsh_c {
        <<file>>
        +d3d8_vsh_parse()
        +d3d8_vsh_generate_hlsl()
        +vsh_extract()
    }

    class NV2AVshInstruction {
        <<struct>>
        +NV2AVshMacOp mac_op
        +NV2AVshIluOp ilu_op
        +uint32_t src_a_idx
        +uint32_t mac_dest_idx
    }

    class d3d8_shaders_c {
        <<file>>
        +d3d8_shaders_prepare_draw()
    }

    NV2A_Hardware --> d3d8_vsh_c : "Microcode provided to"
    d3d8_vsh_c --> NV2AVshInstruction : "Parses into"
    NV2AVshInstruction --> d3d8_vsh_c : "Generates HLSL from"
    d3d8_vsh_c --> d3d8_shaders_c : "Provides ID3D11VertexShader to"
```
**Sources:** [src/d3d/d3d8_vsh.c:20-26](), [src/d3d/d3d8_vsh.h:128-210](), [src/d3d/d3d8_shaders.c:9-12]()

---

## Input Layout Management

Because NV2A vertex shaders can read any of the 16 input registers (`v0-v15`), the translator must coordinate with the vertex buffer's FVF (Flexible Vertex Format) or vertex declaration.

1.  **Analysis Phase**: During `d3d8_vsh_parse`, the translator identifies which `v#` registers are accessed [src/d3d/d3d8_vsh.c:9-9]().
2.  **Mapping**: The `d3d8_shaders_prepare_draw` function takes the current FVF and the translated shader to create an `ID3D11InputLayout` that maps the vertex buffer data to the `ATTR#` semantics expected by the generated HLSL [src/d3d/d3d8_internal.h:129-129]().

**Sources:** [src/d3d/d3d8_vsh.c:7-18](), [src/d3d/d3d8_internal.h:129-129]()

---

# Page: Register Combiners and Fixed-Function Shaders

# Register Combiners and Fixed-Function Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/gap-analysis.md](docs/technical/gap-analysis.md)
- [src/d3d/d3d8_combiners.c](src/d3d/d3d8_combiners.c)
- [src/d3d/d3d8_combiners.h](src/d3d/d3d8_combiners.h)
- [src/d3d/d3d8_shaders.c](src/d3d/d3d8_shaders.c)
- [src/d3d/d3d8_states.c](src/d3d/d3d8_states.c)

</details>



This page documents the emulation of the Xbox NV2A GPU's pixel and vertex pipelines. The Xbox does not use standard DirectX 8.0 pixel shaders; instead, it utilizes a proprietary "Register Combiner" system. `xboxrecomp` translates these hardware-level combiner configurations and NV2A vertex microcode into modern HLSL shaders for a D3D11 backend.

## Overview of the NV2A Pipeline

The NV2A GPU features a highly flexible fixed-function pipeline that bridges the gap between traditional fixed-function T&L and fully programmable shaders.

1.  **Vertex Pipeline**: Supports either standard FVF (Fixed Function Vertex) transforms or custom NV2A microcode (Vertex Shaders).
2.  **Texture Fetch**: Up to 4 texture stages can be sampled simultaneously.
3.  **General Combiners**: Up to 8 stages of programmable RGB and Alpha math. Each stage performs $AB + CD$ or $Dot(A,B) + Dot(C,D)$ operations [src/d3d/d3d8_combiners.h:13-19]().
4.  **Final Combiner**: A specialized stage that computes the final output color using a $Lerp(A, B, C) + D$ pattern [src/d3d/d3d8_combiners.h:24-30]().

### Data Flow: From D3D8 State to HLSL
The following diagram illustrates how Xbox D3D8 states are transformed into D3D11 shader objects.

**Pipeline Translation Flow**
```mermaid
graph TD
    subgraph "D3D8 Input Space"
        A["SetRenderState() / SetTextureStageState()"]
        B["SetPixelShader(token)"]
        C["SetVertexShader(handle)"]
    end

    subgraph "Translation Logic (xbox_d3d8)"
        D["d3d8_combiners.c: d3d8_combiners_parse_token"]
        E["d3d8_vsh.c: d3d8_vsh_parse"]
        F["d3d8_shaders.c: Fixed-Function FVF"]
    end

    subgraph "Code Entities & Caches"
        G["NV2ACombinerState (Hash)"]
        H["CombinerCacheEntry (128 entries)"]
        I["VShaderCacheEntry (64 entries)"]
    end

    subgraph "D3D11 Output"
        J["ID3D11PixelShader (HLSL)"]
        K["ID3D11VertexShader (HLSL)"]
    end

    A --> D
    B --> D
    C --> E
    D --> G
    G --> H
    H --> J
    E --> I
    I --> K
    F --> K
```
Sources: [src/d3d/d3d8_combiners.c:8-32](), [src/d3d/d3d8_shaders.c:1-17](), [docs/technical/gap-analysis.md:105-111]()

---

## Register Combiners (Pixel Shaders)

The implementation in `d3d8_combiners.c` translates the 8-stage NV2A register combiner pipeline into HLSL. Unlike standard D3D8, which uses a simple `D3DTOP_MODULATE` chain, the NV2A allows any stage to read from a shared register file [src/d3d/d3d8_combiners.h:55-61]().

### Register File
The combiner register file includes:
*   `NV2A_REG_V0 / V1`: Interpolated Diffuse and Specular colors.
*   `NV2A_REG_T0 - T3`: Results from the 4 texture samplers.
*   `NV2A_REG_R0 / R1`: Temporary "spare" registers for inter-stage communication.
*   `NV2A_REG_C0 / C1`: Per-stage constants.
*   `NV2A_REG_FOG`: Interpolated fog factor.

### HLSL Generation and Caching
The runtime generates HLSL source by walking the `NV2ACombinerState`.
1.  **Parsing**: `d3d8_combiners_parse_token` extracts stage counts and texture modes [src/d3d/d3d8_combiners.c:182-192]().
2.  **Hashing**: The state is hashed using FNV-1a [src/d3d/d3d8_combiners.c:88-103]().
3.  **Cache**: A 128-entry cache `g_cache` stores compiled `ID3D11PixelShader` objects to avoid redundant `D3DCompile` calls [src/d3d/d3d8_combiners.c:68-78]().

**Combiner State Structure**
| Component | Description |
| :--- | :--- |
| `num_stages` | 1 to 8 active general combiner stages. |
| `tex_mode[4]` | 2D, 3D, or CubeMap per texture unit. |
| `rgb_unit[8]` | Input/Output config for RGB math (A, B, C, D). |
| `alpha_unit[8]` | Input/Output config for Alpha math. |
| `final_unit` | Final combiner inputs (A through G). |

Sources: [src/d3d/d3d8_combiners.h:62-80](), [src/d3d/d3d8_combiners.c:33-66]()

---

## Fixed-Function Shaders

When a game uses standard FVF (Flexible Vertex Format) codes instead of custom microcode, `d3d8_shaders.c` provides a robust HLSL implementation of the D3D8 fixed-function pipeline.

### Vertex Shader Features
The embedded HLSL vertex shader `g_vs_source` handles:
*   **Transform**: World, View, and Projection (WVP) matrices [src/d3d/d3d8_shaders.c:39-42]().
*   **Lighting**: Up to 8 hardware lights (Directional, Point, Spot) with attenuation and spotlight factors [src/d3d/d3d8_shaders.c:50-68]().
*   **Fog**: Linear, Exponential, and Exp2 fog calculations [src/d3d/d3d8_shaders.c:101-112]().
*   **Passthrough**: Support for `D3DFVF_XYZRHW` pre-transformed vertices [src/d3d/d3d8_shaders.c:123-131]().

### Texture Stage States (TSS)
The fixed-function pixel shader emulates standard `D3DTEXTURESTAGESTATETYPE` operations (e.g., `D3DTOP_DOTPRODUCT3`, `D3DTOP_LERP`, `D3DTOP_BUMPENVMAP`) by mapping them to internal HLSL logic when register combiners are not explicitly engaged [docs/technical/gap-analysis.md:41-49]().

Sources: [src/d3d/d3d8_shaders.c:1-17](), [src/d3d/d3d8_shaders.c:114-171]()

---

## State Management and Update

The `d3d8_states.c` module manages the translation of D3D8 render states into D3D11 state objects. To minimize driver overhead, these objects are cached and only updated when the underlying D3D8 state is marked "dirty."

### Key State Objects
*   **Blend State**: Translates `D3DRS_ALPHABLENDENABLE`, `D3DRS_SRCBLEND`, and `D3DRS_DESTBLEND` [src/d3d/d3d8_states.c:126-153]().
*   **Depth-Stencil State**: Handles `D3DRS_ZENABLE`, `D3DRS_ZWRITEENABLE`, and stencil operations [src/d3d/d3d8_states.c:155-187]().
*   **Rasterizer State**: Manages `D3DRS_CULLMODE` and `D3DRS_FILLMODE` [src/d3d/d3d8_states.c:189-214]().
*   **Sampler State**: Controls filtering (Anisotropic, Linear, Point) and addressing (Wrap, Mirror, Clamp) for 4 stages [src/d3d/d3d8_states.c:216-258]().

**State Translation Mapping**
```mermaid
classDiagram
    class D3D8_RenderStates {
        DWORD D3DRS_ALPHABLENDENABLE
        DWORD D3DRS_ZENABLE
        DWORD D3DRS_CULLMODE
    }
    class D3D11_State_Manager {
        update_blend_state()
        update_depth_stencil_state()
        update_rasterizer_state()
    }
    class D3D11_Objects {
        ID3D11BlendState g_blend_state
        ID3D11DepthStencilState g_ds_state
        ID3D11RasterizerState g_raster_state
    }

    D3D8_RenderStates --> D3D11_State_Manager : hash_blend_states()
    D3D11_State_Manager --> D3D11_Objects : ID3D11Device_Create*()
```
Sources: [src/d3d/d3d8_states.c:1-11](), [src/d3d/d3d8_states.c:35-81]()

---

# Page: Resource Management and Texture Swizzling

# Resource Management and Texture Swizzling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/d3d8_internal.h](src/d3d/d3d8_internal.h)
- [src/d3d/d3d8_resources.c](src/d3d/d3d8_resources.c)
- [src/d3d/d3d8_swizzle.h](src/d3d/d3d8_swizzle.h)
- [src/nv2a/CMakeLists.txt](src/nv2a/CMakeLists.txt)
- [src/nv2a/nv2a_core.c](src/nv2a/nv2a_core.c)

</details>



This section documents the resource management layer within `xbox_d3d8`, covering how Xbox-specific memory layouts (swizzling) are translated to D3D11-compatible linear layouts, and the lifecycle of vertex buffers, index buffers, and textures.

## Resource Wrapper Architecture

The runtime wraps D3D11 resources in structures that mimic the original Xbox D3D8 COM interfaces. This allows the recompiled code to interact with resources using standard D3D8 vtables while the backend manages synchronization with the modern GPU driver.

### Core Resource Structures
The following structures are defined in [src/d3d/d3d8_internal.h:56-105]():

| Structure | Purpose | Key Members |
| :--- | :--- | :--- |
| `D3D8VertexBuffer` | Wraps vertex data. | `ID3D11Buffer`, `sys_mem` (staging), `fvf`, `dirty` flag. |
| `D3D8IndexBuffer` | Wraps index data. | `ID3D11Buffer`, `sys_mem`, `format` (16/32-bit). |
| `D3D8Texture` | Wraps 2D textures. | `ID3D11Texture2D`, `srv`, `sys_mem`, `d3d8_format`, `swizzle` state. |
| `D3D8Surface` | Wraps Render Targets/Depth. | `ID3D11Texture2D`, `rtv`, `dsv`. |

### Dirty-Flag Lock/Unlock Pattern
To maintain compatibility with the synchronous `Lock`/`Unlock` semantics of D3D8, the runtime uses a system-memory staging approach:
1.  **Lock**: Returns a pointer to a system memory buffer (`sys_mem`) allocated during resource creation [src/d3d/d3d8_resources.c:157-168]().
2.  **Modify**: The recompiled game code writes directly to this CPU-visible buffer.
3.  **Unlock**: Marks the resource as `dirty` and triggers a GPU upload via `ID3D11DeviceContext_UpdateSubresource` [src/d3d/d3d8_resources.c:170-186]().

**Sources:**
- [src/d3d/d3d8_internal.h:56-105]()
- [src/d3d/d3d8_resources.c:157-187]()

## Texture Swizzling (Morton Order)

Xbox textures (excluding DXT compressed formats) use a Z-order curve, or **Morton code** swizzle, to improve 2D cache locality on the NV2A GPU [src/d3d/d3d8_swizzle.h:4-15](). D3D11 requires linear row-major layouts, necessitating a conversion during the `Unlock` phase.

### The Algorithm
The swizzle interleaves the bits of the X and Y coordinates. For a coordinate $(x, y)$, the swizzled offset is calculated by spreading the bits:
- $x = \dots x_2 x_1 x_0$
- $y = \dots y_2 y_1 y_0$
- $Morton(x, y) = \dots y_2 x_2 y_1 x_1 y_0 x_0$

For non-square textures, the larger dimension's bits continue to spread while the smaller dimension wraps within a square power-of-2 tile [src/d3d/d3d8_swizzle.h:64-70]().

### Implementation Details
The runtime provides optimized functions for swizzling and unswizzling using a "masked increment" trick to avoid full Morton recalculation per pixel [src/d3d/d3d8_swizzle.h:122-138]().

#### Data Flow: Texture Update
```mermaid
graph TD
    A["Game: IDirect3DTexture8::Lock"] --> B["Return sys_mem pointer"]
    B --> C["Game: Write Swizzled Data"]
    C --> D["Game: IDirect3DTexture8::Unlock"]
    D --> E{"Is Swizzled Format?"}
    E -- "Yes (e.g. A8R8G8B8)" --> F["xbox_unswizzle_rect"]
    E -- "No (e.g. DXT1/Linear)" --> G["Direct Copy"]
    F --> H["ID3D11DeviceContext::UpdateSubresource"]
    G --> H
    H --> I["GPU Memory"]
```

**Sources:**
- [src/d3d/d3d8_swizzle.h:1-172]()
- [src/d3d/d3d8_resources.c:380-410]()

## Format Mapping

The runtime maps Xbox `D3DFORMAT` enums to `DXGI_FORMAT` equivalents. Note that Xbox-specific formats like `D3DFMT_LIN_A8R8G8B8` (linear versions of swizzled formats) are handled by the same DXGI types but bypass the unswizzle logic.

### Mapping Table (Selected)
| Xbox D3DFORMAT | DXGI_FORMAT | Notes |
| :--- | :--- | :--- |
| `D3DFMT_A8R8G8B8` | `DXGI_FORMAT_B8G8R8A8_UNORM` | Swizzled |
| `D3DFMT_LIN_A8R8G8B8`| `DXGI_FORMAT_B8G8R8A8_UNORM` | Linear |
| `D3DFMT_DXT1` | `DXGI_FORMAT_BC1_UNORM` | Compressed |
| `D3DFMT_D24S8` | `DXGI_FORMAT_D24_UNORM_S8_UINT` | Depth/Stencil |
| `D3DFMT_P8` | `DXGI_FORMAT_R8_UNORM` | Palettized (requires shader help) |

**Sources:**
- [src/d3d/d3d8_resources.c:19-47]()
- [src/d3d/d3d8_resources.c:49-77]() (Bytes-per-pixel mapping)

## Entity Relationship Diagram

This diagram bridges the D3D8 interface entities used by the recompiled code to the internal D3D11 management entities.

```mermaid
classDiagram
    class IDirect3DTexture8 {
        <<Interface>>
        +LockRect()
        +UnlockRect()
    }
    class D3D8Texture {
        +ID3D11Texture2D* d3d11_texture
        +ID3D11ShaderResourceView* srv
        +BYTE* sys_mem
        +BOOL dirty
        +xbox_unswizzle_rect()
    }
    class IDirect3DVertexBuffer8 {
        <<Interface>>
        +Lock()
        +Unlock()
    }
    class D3D8VertexBuffer {
        +ID3D11Buffer* d3d11_buffer
        +BYTE* sys_mem
        +UINT size
    }

    IDirect3DTexture8 <|-- D3D8Texture : "Implements"
    IDirect3DVertexBuffer8 <|-- D3D8VertexBuffer : "Implements"
    
    D3D8Texture --> DXGI_FORMAT : "d3d8_to_dxgi_format"
    D3D8Texture ..> xbox_unswizzle_rect : "calls on Unlock"
```

**Sources:**
- [src/d3d/d3d8_internal.h:56-94]()
- [src/d3d/d3d8_resources.c:111-119]()
- [src/d3d/d3d8_swizzle.h:136-172]()

---

# Page: D3D8LTCG and Push Buffer Replay

# D3D8LTCG and Push Buffer Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/technical/d3d8ltcg-device-context.md](docs/technical/d3d8ltcg-device-context.md)
- [src/nv2a/menu_pb_driver_details.h](src/nv2a/menu_pb_driver_details.h)
- [src/nv2a/menu_pb_main_menu.h](src/nv2a/menu_pb_main_menu.h)
- [src/nv2a/menu_pushbuffer_data.h](src/nv2a/menu_pushbuffer_data.h)
- [src/nv2a/nv2a_pb_replay.c](src/nv2a/nv2a_pb_replay.c)
- [src/nv2a/nv2a_pgraph_d3d11.c](src/nv2a/nv2a_pgraph_d3d11.c)
- [src/nv2a/nv2a_pgraph_d3d11.h](src/nv2a/nv2a_pgraph_d3d11.h)

</details>



This page documents the specialized handling of the Xbox D3D8 Link-Time Code Generation (LTCG) library, the mechanism for bypassing hardware-dependent spin-wait loops, and the push buffer replay system used to reconstruct complex menu systems in recompiled games like Burnout 3.

## D3D8LTCG Device Context

Xbox games using the LTCG version of the D3D8 library (notably RenderWare titles) do not use a standard heap-allocated device object. Instead, they maintain a static ~16KB structure known as the **D3D8LTCG Device Context** [docs/technical/d3d8ltcg-device-context.md:1-13]().

### Context Layout and Memory
The structure is located at a fixed address in the game's data section. For Burnout 3, this is `0x0035D6A0` [docs/technical/d3d8ltcg-device-context.md:11-11](). It contains the complete state of the Xbox GPU command stream (Push Buffer), render targets, and hardware fence counters.

| Category | Offset | Name | Description |
| :--- | :--- | :--- | :--- |
| **PB Control** | `+0x00` | `pb_put` | Write cursor for the Push Buffer [docs/technical/d3d8ltcg-device-context.md:21-21]() |
| **PB Control** | `+0x30` | `pb_gpu_read_ptr` | **Pointer** to the GPU's current read position [docs/technical/d3d8ltcg-device-context.md:28-28]() |
| **PB Control** | `+0x2C` | `pb_write_seq` | Sequence counter for commands written [docs/technical/d3d8ltcg-device-context.md:27-27]() |
| **Render State**| `+0x784` | `render_target` | Pointer to the active D3D surface [docs/technical/d3d8ltcg-device-context.md:40-40]() |
| **Logic** | `+0x2478` | `frame_counter` | Incremented every hardware VBlank [docs/technical/d3d8ltcg-device-context.md:75-75]() |

### The GPU Read Pointer Fix
A critical issue in static recompilation is the **Spin-Wait Loop** found in `sub_003518A3` (and others). On real hardware, the CPU spins while waiting for the GPU read pointer to advance [docs/technical/d3d8ltcg-device-context.md:79-87](). Without a hardware GPU advancing that pointer, the recompiled game hangs indefinitely.

**Implementation:**
The toolkit implements a "Self-Referencing Read Pointer" fix. During initialization, the pointer at `device + 0x30` is set to point to the CPU's own write sequence counter at `device + 0x2C` [docs/technical/d3d8ltcg-device-context.md:93-99]().
- **Result:** `gpu_read` always equals `pb_write_seq`.
- **Effect:** The "available space" check always passes, and the spin-loop exits immediately.

Sources: [docs/technical/d3d8ltcg-device-context.md:1-100]()

## PGRAPH-to-D3D11 Translator

The `xbox_nv2a` library contains a translator that intercepts NV2A "Kelvin" (NV097) push buffer methods and converts them into modern D3D11 calls [src/nv2a/nv2a_pgraph_d3d11.h:1-21]().

### Method Dispatch
The core function `pgraph_d3d11_method` maps NV2A hardware registers to the `xbox_d3d8` translation layer [src/nv2a/nv2a_pgraph_d3d11.c:36-36]().

**Translator Architecture**
The following diagram illustrates how raw hardware methods are routed to the high-level D3D11 backend.

**PGRAPH Method Routing**
```mermaid
graph TD
    PB["Push Buffer Stream"] --> REPLAY["nv2a_pb_replay.c"]
    REPLAY --> DISPATCH["pgraph_d3d11_method()"]
    
    subgraph "nv2a_pgraph_d3d11.c"
        DISPATCH --> SET_BEGIN["NV097_SET_BEGIN_END (0x17FC)"]
        DISPATCH --> INLINE["NV097_INLINE_ARRAY (0x1818)"]
        DISPATCH --> STATE["Render State (Blend/Depth/Cull)"]
        
        INLINE --> ACCUM["g_pg.inline_data accumulator"]
        SET_BEGIN --> DRAW["nv2a_draw_mode_to_d3d()"]
    end
    
    DRAW --> D3D8["xbox_GetD3DDevice()"]
    ACCUM --> D3D8
    D3D8 --> D3D11["D3D11 Draw Call"]
```
Sources: [src/nv2a/nv2a_pgraph_d3d11.c:71-113](), [src/nv2a/nv2a_pgraph_d3d11.h:34-36]()

### Inline Vertex Handling
Burnout 3's menus use `INLINE_ARRAY` methods, where vertex data is pushed directly into the command stream rather than referenced via a pointer [src/nv2a/nv2a_pgraph_d3d11.c:7-12]().
1. **Accumulation:** Data is stored in `g_pg.inline_data` [src/nv2a/nv2a_pgraph_d3d11.c:148-148]().
2. **Detection:** The translator expects 5 DWORDS per vertex (X, Y, U, V, Color) [src/nv2a/nv2a_pgraph_d3d11.c:132-132]().
3. **Translation:** Upon receiving `NV097_SET_BEGIN_END` with the `END` parameter, the translator flushes the accumulated vertices to the D3D11 backend using a `DrawPrimitiveUP` equivalent [src/nv2a/nv2a_pgraph_d3d11.c:101-113]().

## Push Buffer Replay System

For games where the menu system relies on complex, hard-to-lift RenderWare logic, the toolkit supports **Push Buffer Replay**. This involves replaying pre-captured NV2A command streams through the translator [src/nv2a/nv2a_pb_replay.c:1-6]().

### Menu State Machine
The system tracks the game's internal menu state (e.g., Main Menu, World Tour, Race Setup) and selects the corresponding captured push buffer [src/nv2a/nv2a_pb_replay.c:45-55]().

**Entity Mapping: Replay Logic to Code**
```mermaid
graph LR
    subgraph "State Management"
        S1["MENU_MAIN (0)"] -- "fe_menu_get_pb_state()" --> STATE["g_current_menu"]
        S2["MENU_WORLD_TOUR (1)"] --> STATE
    end

    subgraph "Data Storage"
        STATE --> DATA["menu_pb_data[]"]
        DATA -- "menu_pb_main_menu" --> BUF["menu_pb_main_menu.h"]
    end

    subgraph "Execution"
        BUF --> REPLAY["replay_pushbuffer()"]
        REPLAY -- "Iterate DWORDS" --> HDR["PB Header Parsing"]
        HDR -- "Method + Param" --> TRANS["pgraph_d3d11_method()"]
    end
```
Sources: [src/nv2a/nv2a_pb_replay.c:45-68](), [src/nv2a/nv2a_pb_replay.c:134-155]()

### Command Parsing
The replay engine parses the standard Xbox PB encoding [src/nv2a/nv2a_pb_replay.c:38-42]():
- **Increasing Methods:** `0x00000000` mask. Multiple parameters for sequential registers [src/nv2a/nv2a_pb_replay.c:146-155]().
- **Non-Increasing Methods:** `0x40000000` mask. Multiple parameters for a single register (used for vertex data) [src/nv2a/nv2a_pb_replay.c:161-170]().

The engine iterates through the `num_dwords` of the captured buffer, extracting the `subchannel`, `method`, and `parameter` for every command and passing them to the PGRAPH translator [src/nv2a/nv2a_pb_replay.c:140-175]().

Sources: [src/nv2a/nv2a_pb_replay.c:1-190](), [src/nv2a/nv2a_pgraph_d3d11.c:1-193]()

---

# Page: NV2A GPU Emulation

# NV2A GPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/d3d8_swizzle.h](src/d3d/d3d8_swizzle.h)
- [src/nv2a/CMakeLists.txt](src/nv2a/CMakeLists.txt)
- [src/nv2a/README.md](src/nv2a/README.md)
- [src/nv2a/nv2a_core.c](src/nv2a/nv2a_core.c)
- [src/nv2a/nv2a_regs.h](src/nv2a/nv2a_regs.h)
- [src/nv2a/nv2a_state.h](src/nv2a/nv2a_state.h)

</details>



The `xbox_nv2a` library provides a register-level simulation of the Xbox NV2A GPU, a custom NVIDIA chip derived from the GeForce 3/4 architecture [src/nv2a/README.md:3-3](). This library is adapted from the [xemu](https://github.com/xemu-project/xemu) project to work in a standalone environment without a full QEMU system emulation [src/nv2a/nv2a_core.c:4-9]().

The emulation layer serves two primary purposes:
1.  **Hardware State Tracking**: Maintaining the internal state of GPU registers (PMC, PGRAPH, PFIFO, etc.) to satisfy game code that polls or writes to hardware directly [src/nv2a/nv2a_state.h:73-156]().
2.  **Command Interception**: Capturing GPU commands submitted via MMIO or Push Buffers and routing them to the high-level D3D11 translation layer [src/nv2a/README.md:174-184]().

### NV2A System Architecture

The NV2A is organized into several functional blocks, each mapped to a specific range within the `0xFD000000` MMIO window [src/nv2a/README.md:46-68]().

#### System-to-Code Entity Map
The following diagram maps physical GPU components to their corresponding structures and handlers in the `xbox_nv2a` library.

```mermaid
graph TD
    subgraph "Hardware MMIO Space (0xFD000000)"
        PMC_REG["PMC (0x0000)"]
        PFIFO_REG["PFIFO (0x2000)"]
        PTIMER_REG["PTIMER (0x9000)"]
        PGRAPH_REG["PGRAPH (0x400000)"]
    end

    subgraph "xbox_nv2a Library"
        NV2A_STATE["struct NV2AState"]
        BLOCK_TABLE["blocktable [NV_NUM_BLOCKS]"]
        
        subgraph "Handlers (nv2a_core.c)"
            PMC_H["pmc_read / pmc_write"]
            PFIFO_H["pfifo_read / pfifo_write"]
            PTIMER_H["ptimer_read / ptimer_write"]
            PGRAPH_H["pgraph_read / pgraph_write"]
        end
    end

    PMC_REG -->|Dispatch| BLOCK_TABLE
    PFIFO_REG -->|Dispatch| BLOCK_TABLE
    PTIMER_REG -->|Dispatch| BLOCK_TABLE
    PGRAPH_REG -->|Dispatch| BLOCK_TABLE

    BLOCK_TABLE --> PMC_H
    BLOCK_TABLE --> PFIFO_H
    BLOCK_TABLE --> PTIMER_H
    BLOCK_TABLE --> PGRAPH_H

    PMC_H <--> NV2A_STATE
    PFIFO_H <--> NV2A_STATE
    PTIMER_H <--> NV2A_STATE
    PGRAPH_H <--> NV2A_STATE
```
**Sources:** [src/nv2a/nv2a_state.h:73-169](), [src/nv2a/nv2a_core.c:98-233](), [src/nv2a/README.md:46-68]()

---

### Core Components

#### NV2A Core and Hardware Blocks
The core of the library manages the lifecycle of the GPU state via `nv2a_init_standalone` [src/nv2a/nv2a_state.h:223-224](). It handles interrupt aggregation through `nv2a_update_irq`, which collects pending bits from sub-engines (like `PFIFO` or `PGRAPH`) and asserts the master `PMC` interrupt [src/nv2a/nv2a_core.c:30-58](). 

Each hardware block (e.g., `PTIMER` for high-resolution timing or `PCRTC` for display) has a dedicated set of registers defined in `nv2a_regs.h` [src/nv2a/nv2a_regs.h:37-143]().

For details on individual block implementations and the dispatch table, see **[NV2A Core and Hardware Blocks](#6.1)**.

#### MMIO Hooking and Interception
Because the recompiled game code expects to perform direct memory-mapped I/O (MMIO) to addresses like `0xFD000000`, the emulator uses a **Vectored Exception Handler (VEH)** to intercept these accesses [src/nv2a/nv2a_mmio_hook.c:12-13](). When the game triggers an `EXCEPTION_ACCESS_VIOLATION`, the handler decodes the x86-64 instruction and redirects the operation to `nv2a_mmio_read` or `nv2a_mmio_write` [src/nv2a/README.md:147-162]().

For details on the VEH integration and instruction decoding, see **[MMIO Hooking and VEH Integration](#6.2)**.

---

### GPU Command Pipeline

The relationship between the low-level register emulation and the high-level graphics translation is bridged by the **Push Buffer** and **PGRAPH** method dispatch.

#### Command Dispatch Flow
```mermaid
sequenceDiagram
    participant Game as "Recompiled Game Code"
    participant VEH as "VEH Interceptor (nv2a_mmio_hook.c)"
    participant Core as "NV2A Core (nv2a_core.c)"
    participant D3D11 as "D3D11 Translator (nv2a_pgraph_d3d11.c)"

    Game->>VEH: Write to NV_PFIFO_CACHE1_DMA_PUT
    VEH->>Core: pfifo_write()
    Core->>Core: Parse Push Buffer Commands
    Core->>Core: pgraph_method(method, param)
    Core->>D3D11: pgraph_method_d3d11(method, param)
    D3D11->>D3D11: Update D3D11 State / Draw Call
```
**Sources:** [src/nv2a/README.md:176-184](), [src/nv2a/nv2a_core.c:753-764](), [src/nv2a/nv2a_pgraph_d3d11.c:26-35]()

### Texture Swizzling
While the NV2A operates on raw memory, Xbox textures are often stored in a "swizzled" (Morton order/Z-order curve) layout to improve cache locality [src/d3d/d3d8_swizzle.h:4-6](). The emulation library provides utilities like `xbox_unswizzle_rect` to convert these textures into the linear row-major format required by modern APIs like D3D11 [src/d3d/d3d8_swizzle.h:136-172]().

**Key Swizzle Constants:**
| Format Type | Behavior |
| :--- | :--- |
| **Uncompressed** | Uses Morton interleaving of X/Y bits [src/d3d/d3d8_swizzle.h:12-15]() |
| **Non-Square** | Uses masking to "fold" the pattern within power-of-2 tiles [src/d3d/d3d8_swizzle.h:67-70]() |
| **Compressed (DXT)** | Not swizzled; uses standard 4x4 block layout [src/d3d/d3d8_swizzle.h:20-21]() |

**Sources:** [src/d3d/d3d8_swizzle.h:1-172]()

---

# Page: NV2A Core and Hardware Blocks

# NV2A Core and Hardware Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d3d/d3d8_swizzle.h](src/d3d/d3d8_swizzle.h)
- [src/nv2a/CMakeLists.txt](src/nv2a/CMakeLists.txt)
- [src/nv2a/nv2a_core.c](src/nv2a/nv2a_core.c)
- [src/nv2a/nv2a_regs.h](src/nv2a/nv2a_regs.h)
- [src/nv2a/nv2a_state.h](src/nv2a/nv2a_state.h)
- [src/nv2a/qemu_shim.h](src/nv2a/qemu_shim.h)

</details>



The NV2A GPU emulation in `xboxrecomp` is a register-level simulation adapted from the xemu project. It provides a standalone environment for the Xbox GPU hardware blocks, allowing the recompiled game code to interact with hardware registers via Memory-Mapped I/O (MMIO) as if it were running on original hardware. This layer acts as the foundation for the higher-level D3D11 translation pipeline.

### Initialization and Global State

The GPU state is encapsulated within the `NV2AState` structure [src/nv2a/nv2a_state.h:73-156](). This structure maintains the register values and internal state for every hardware block (PMC, PGRAPH, PTIMER, etc.).

The system is initialized via `nv2a_init_standalone` [src/nv2a/nv2a_core.c:451-496](). Unlike a full emulator, this initialization does not require a virtual PCI bus. It accepts pointers to host-allocated memory representing the 64MB Xbox VRAM and the RAMIN area (instance memory).

**Key Initialization Steps:**
1.  Allocates the global `NV2AState` instance `g_nv2a` [src/nv2a/nv2a_core.c:458]().
2.  Sets up the `blocktable` which maps MMIO offsets to specific hardware block handlers [src/nv2a/nv2a_core.c:403-426]().
3.  Initializes hardware blocks, including `PGRAPH` (the 3D engine) via `nv2a_pgraph_init` [src/nv2a/nv2a_core.c:486]().
4.  Sets default hardware constants, such as the `PMC_BOOT_0` register (identifying the chip as an NV2A A03 revision) [src/nv2a/nv2a_core.c:109]().

**Sources:** [src/nv2a/nv2a_core.c:18-24](), [src/nv2a/nv2a_core.c:451-496](), [src/nv2a/nv2a_state.h:73-156]()

---

### MMIO Dispatch via Blocktable

When the game's recompiled code accesses the GPU's MMIO range (typically `0xFD000000`), the access is intercepted and routed to `nv2a_mmio_read` or `nv2a_mmio_write` [src/nv2a/nv2a_core.c:502-532](). These functions use the `blocktable` to dispatch the request to the appropriate hardware block.

#### MMIO Routing Architecture
The `blocktable` divides the 16MB MMIO space into functional blocks of 4KB or larger.

| Block Index | Name | Offset | Purpose |
| :--- | :--- | :--- | :--- |
| `NV_PMC` | PMC | `0x000000` | Master Control / Interrupts |
| `NV_PBUS` | PBUS | `0x001000` | PCI Bus Configuration |
| `NV_PFIFO` | PFIFO | `0x002000` | Command Submission |
| `NV_PTIMER` | PTIMER | `0x009000` | High-resolution Timer |
| `NV_PFB` | PFB | `0x100000` | Framebuffer/VRAM Config |
| `NV_PGRAPH` | PGRAPH | `0x400000` | 3D Graphics Engine |
| `NV_PCRTC` | PCRTC | `0x600000` | Display/Scanout Control |
| `NV_PRAMDAC` | PRAMDAC | `0x680000` | Video DAC and PLLs |

#### Data Flow: MMIO Interception to Block Handler
The following diagram illustrates how an MMIO write to a PGRAPH register is routed through the core.

```mermaid
graph TD
    subgraph "CPU Execution"
        A["MOV [0xFD400000], EAX"] -- "Access Violation" --> B["VEH Handler"]
    end

    subgraph "NV2A Core Dispatch"
        B -- "addr=0x400000" --> C["nv2a_mmio_write"]
        C -- "Lookup in blocktable" --> D["pgraph_write"]
    end

    subgraph "Hardware Block"
        D -- "Update regs" --> E["PGRAPHState.regs"]
        E -- "Trigger Action" --> F["GPU Command Processing"]
    end
```

**Sources:** [src/nv2a/nv2a_core.c:403-426](), [src/nv2a/nv2a_core.c:502-532](), [src/nv2a/nv2a_regs.h:38-59]()

---

### Hardware Blocks Implementation

#### PMC (Power Management / Master Control)
The PMC block manages the master interrupt status and chip identification.
-   **Interrupt Aggregation:** `nv2a_update_irq` [src/nv2a/nv2a_core.c:30-58]() collects pending interrupts from `PFIFO`, `PCRTC`, and `PGRAPH`. If any enabled interrupt is pending, it asserts the master PCI IRQ.
-   **Identification:** Responds to `NV_PMC_BOOT_0` with `0x02A000A3` [src/nv2a/nv2a_core.c:109]().

#### PBUS (PCI Bus)
The PBUS block provides access to the GPU's PCI configuration space through MMIO registers [src/nv2a/nv2a_core.c:149-187]().
-   **PCI Config:** Implements `NV_PBUS_PCI_NV_0` (Vendor/Device ID), `NV_PBUS_PCI_NV_1` (Command), and `NV_PBUS_PCI_NV_2` (Class/Revision) [src/nv2a/nv2a_core.c:155-167]().

#### PTIMER (High-Resolution Timer)
PTIMER provides a nanosecond-accurate clock used by games for performance profiling and timing.
-   **Clock Calculation:** `ptimer_get_clock` [src/nv2a/nv2a_core.c:193-201]() converts the host system's virtual clock to the GPU's core clock frequency using `muldiv64`.
-   **Registers:** Implements `NV_PTIMER_TIME_0` and `NV_PTIMER_TIME_1` [src/nv2a/nv2a_core.c:221-226](), which return the current 64-bit tick count split across two 32-bit registers.

#### PFB (Framebuffer Interface)
PFB manages the memory controller and VRAM configuration.
-   **VRAM Size:** Games read the `NV_PFB_C_VRAM_SIZE` register to determine available memory [src/nv2a/nv2a_core.c:310]().
-   **Tiling:** Manages GPU tiling regions (up to 8 tiles) [src/nv2a/nv2a_regs.h:60]() which define how specific memory ranges are swizzled or pitch-adjusted.

#### PCRTC and PRAMDAC (Display Engine)
These blocks control the video output and PLL frequencies.
-   **VBlank:** `pcrtc_read` handles the raster position and vertical blank status [src/nv2a/nv2a_core.c:338-356]().
-   **Clocking:** `pramdac_write` handles the `NV_PRAMDAC_VPLL_COEFF` and `NV_PRAMDAC_MPLL_COEFF` [src/nv2a/nv2a_core.c:382-390](), though the actual frequency changes are often stubbed in the runtime.

#### PGRAPH (3D Engine)
PGRAPH is the most complex block, containing the state for the 3D pipeline.
-   **Register Storage:** PGRAPH maintains a large array of registers [src/nv2a/nv2a_state.h:63]() that define the current render state (textures, shaders, blending, etc.).
-   **D3D11 Bridge:** Writes to PGRAPH registers often trigger state invalidation in the `nv2a_pgraph_d3d11.c` layer, ensuring the D3D11 backend stays synchronized with the emulated GPU state.

**Sources:** [src/nv2a/nv2a_core.c:30-58](), [src/nv2a/nv2a_core.c:101-143](), [src/nv2a/nv2a_core.c:193-247](), [src/nv2a/nv2a_core.c:298-324](), [src/nv2a/nv2a_state.h:61-66]()

---

### Memory Management and DMA

The GPU uses **Instance Memory (RAMIN)** to store DMA objects and channel descriptors. The `nv_dma_load` and `nv_dma_map` functions [src/nv2a/nv2a_core.c:64-95]() allow the emulation to resolve GPU virtual addresses into host pointers.

| Code Entity | Role |
| :--- | :--- |
| `DMAObject` | Represents a GPU DMA context (address, limit, class) [src/nv2a/nv2a_state.h:48-53]() |
| `nv_dma_load` | Reads a `DMAObject` from RAMIN [src/nv2a/nv2a_core.c:64-79]() |
| `nv_dma_map` | Translates a GPU address within a `DMAObject` to a host `vram_ptr` offset [src/nv2a/nv2a_core.c:81-95]() |

**Sources:** [src/nv2a/nv2a_core.c:64-95](), [src/nv2a/nv2a_state.h:48-53]()

---

### Code Entity Relationship Diagram

The following diagram bridges the emulated hardware concepts to the specific C structures and functions in the `xbox_nv2a` library.

```mermaid
classDiagram
    class NV2AState {
        +pmc
        +pfifo
        +pgraph
        +ptimer
        +pcrtc
        +vram_ptr
        +ramin_ptr
    }
    
    class BlockHandlers {
        +pmc_read()
        +pmc_write()
        +ptimer_read()
        +pgraph_write()
    }

    class CoreFunctions {
        +nv2a_init_standalone()
        +nv2a_mmio_read()
        +nv2a_update_irq()
    }

    NV2AState "1" *-- "1" BlockHandlers : Managed by
    CoreFunctions ..> NV2AState : Initializes/Accesses
    CoreFunctions ..> BlockHandlers : Dispatches to
    
    style NV2AState stroke-width:2px
    style BlockHandlers stroke-dasharray: 5 5
```

**Sources:** [src/nv2a/nv2a_core.c:101-426](), [src/nv2a/nv2a_core.c:451-496](), [src/nv2a/nv2a_state.h:73-156]()

---

# Page: MMIO Hooking and VEH Integration

# MMIO Hooking and VEH Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nv2a/nv2a_mmio_hook.c](src/nv2a/nv2a_mmio_hook.c)
- [src/nv2a/nv2a_mmio_hook.h](src/nv2a/nv2a_mmio_hook.h)

</details>



The MMIO (Memory-Mapped I/O) Hooking system provides the bridge between recompiled Xbox x86-64 code and the hardware emulation layers for the NV2A GPU and the MCPX APU. Because recompiled code attempts to access Xbox hardware registers at their original virtual addresses (e.g., `0xFD000000`), and these addresses do not map to physical memory on the host, the system utilizes **Vectored Exception Handling (VEH)** to intercept the resulting Access Violations.

## Overview of VEH Interception

The core of the MMIO system is an instruction decoder that intercepts faults, parses the x86-64 instruction that caused the fault, and routes the register access to the appropriate emulation handler.

### Key Memory Ranges
The system monitors two primary MMIO ranges and one VRAM range:
*   **NV2A GPU MMIO:** `0xFD000000` - `0xFDFFFFFF` (16MB) [src/nv2a/nv2a_mmio_hook.c:13-14]()
*   **APU MMIO:** `0xFE800000` - `0xFE80FFFF` (64KB) [src/nv2a/nv2a_mmio_hook.c:250-250]()
*   **NV2A VRAM:** `0xF0000000` - `0xF3FFFFFF` (64MB) [src/nv2a/nv2a_mmio_hook.c:15-16]()

### Data Flow: Fault to Emulation
The following diagram illustrates how a memory access in recompiled code is trapped and routed.

**Figure 1: MMIO Fault Dispatch Flow**
```mermaid
graph TD
    subgraph "Recompiled Code Space"
        A["MOV EAX, [0xFD000000]"] -- "Triggers Exception" --> B["Access Violation (0xC0000005)"]
    end

    subgraph "Runtime VEH Handler"
        B --> C["veh_handler (main.c)"]
        C --> D{"Check Fault Address"}
        D -- "0xFDxxxxxx" --> E["nv2a_hook_handle_mmio"]
        D -- "0xFE80xxxx" --> F["apu_hook_handle_mmio"]
        D -- "0xF0xxxxxx" --> G["nv2a_hook_handle_vram"]
    end

    subgraph "Emulation Layer"
        E --> H["nv2a_mmio_read/write"]
        F --> I["apu_mmio_read/write"]
        G --> J["VRAM Page Mapping"]
    end

    H --> K["Update Context RIP"]
    I --> K
    K -- "Return EXCEPTION_CONTINUE_EXECUTION" --> A
```
**Sources:** [src/nv2a/nv2a_mmio_hook.c:41-42](), [src/nv2a/nv2a_mmio_hook.h:29-42]()

---

## Instruction Decoding

Since the recompiled code is x86-64, the MMIO hook must decode the specific instruction that caused the fault to determine the register involved, the access size (8, 16, 32, or 64-bit), and the value being written (if applicable).

### `decode_modrm_len`
This function determines the length of the ModRM byte, the SIB byte, and any displacement bytes. This is critical for advancing the Instruction Pointer (`Rip`) past the faulting instruction after the MMIO operation is emulated.
*   Handles `mod` fields (0-2) and `rm` fields. [src/nv2a/nv2a_mmio_hook.c:88-89]()
*   Accounts for SIB bytes when `rm == 4`. [src/nv2a/nv2a_mmio_hook.c:98-100]()
*   Accounts for `disp8` and `disp32` offsets. [src/nv2a/nv2a_mmio_hook.c:105-109]()

### `ctx_reg64`
This helper maps the register field in the opcode (extended by the REX.R bit) to the corresponding member in the Win32 `CONTEXT` structure.
*   Maps `0` to `ctx->Rax`, `1` to `ctx->Rcx`, etc. [src/nv2a/nv2a_mmio_hook.c:40-44]()
*   Supports the extended x64 registers `R8` through `R15`. [src/nv2a/nv2a_mmio_hook.c:49-56]()

### Supported Instructions
The decoder specifically targets patterns generated by MSVC for volatile memory access (used in the `MEM32` macros):
1.  **Writes:** `MOV r/m, reg` (Opcodes `0x88`, `0x89`) and `MOV r/m, imm` (Opcode `0xC7`). [src/nv2a/nv2a_mmio_hook.c:158-207]()
2.  **Reads:** `MOV reg, r/m` (Opcodes `0x8A`, `0x8B`) and Zero-Extend moves `MOVZX` (Opcodes `0x0F B6`, `0x0F B7`). [src/nv2a/nv2a_mmio_hook.c:176-196]()

**Sources:** [src/nv2a/nv2a_mmio_hook.c:38-59](), [src/nv2a/nv2a_mmio_hook.c:85-112]()

---

## Implementation Details

### MMIO Hook Dispatch
The function `nv2a_hook_handle_mmio` is the primary entry point for GPU register access. It performs the following steps:
1.  Retrieves the global `NV2AState`. [src/nv2a/nv2a_mmio_hook.c:121-122]()
2.  Parses REX prefixes to determine operand size (e.g., `REX.W` for 64-bit). [src/nv2a/nv2a_mmio_hook.c:148-151]()
3.  Identifies the opcode and extracts the register or immediate value. [src/nv2a/nv2a_mmio_hook.c:161-162]()
4.  Calls `nv2a_mmio_write` or `nv2a_mmio_read` to interact with the emulator. [src/nv2a/nv2a_mmio_hook.c:169-180]()
5.  Updates the `ctx->Rip` to skip the decoded instruction length. [src/nv2a/nv2a_mmio_hook.c:170-193]()

**Figure 2: Register Mapping Logic**
| x86-64 Opcode | Operation | Emulation Call |
| :--- | :--- | :--- |
| `89 /r` | Write 32-bit Reg | `nv2a_mmio_write(..., val, 4)` |
| `8B /r` | Read 32-bit Reg | `val = nv2a_mmio_read(..., 4)` |
| `C7 /0 id` | Write 32-bit Imm | `nv2a_mmio_write(..., imm, 4)` |
| `0F B6 /r` | Read 8-bit (ZX) | `val = nv2a_mmio_read(..., 1)` |

**Sources:** [src/nv2a/nv2a_mmio_hook.c:118-210](), [src/nv2a/nv2a_mmio_hook.h:41-42]()

### VRAM and RAMIN Handling
For the VRAM range (`0xF0000000`), the hook doesn't just emulate a register; it maps physical pages.
*   `nv2a_hook_handle_vram` intercepts faults in the VRAM range. [src/nv2a/nv2a_mmio_hook.h:52-52]()
*   It calculates the offset into the 64MB Xbox VRAM and maps the page to the host's allocated VRAM buffer. [src/nv2a/nv2a_mmio_hook.c:15-16]()

### APU Integration
The APU follows a similar pattern but routes to the `MCPX APU` state.
*   `apu_hook_handle_mmio` handles the `0xFE800000` range. [src/nv2a/nv2a_mmio_hook.c:250]()
*   This is the entry point for the Voice Processor (VP), Global Processor (GP), and EPUI registers. [src/nv2a/nv2a_mmio_hook.c:265-275]()

**Sources:** [src/nv2a/nv2a_mmio_hook.c:15-17](), [src/nv2a/nv2a_mmio_hook.c:250-280]()

---

# Page: Audio: APU and DirectSound

# Audio: APU and DirectSound

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apu/apu_core.c](src/apu/apu_core.c)
- [src/apu/apu_mmio_hook.c](src/apu/apu_mmio_hook.c)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/audio/README.md](src/audio/README.md)
- [src/audio/dsound_xbox.h](src/audio/dsound_xbox.h)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/input/xinput_device.c](src/input/xinput_device.c)

</details>



The Xbox audio subsystem in `xboxrecomp` is implemented through two primary libraries: `xbox_apu` and `xbox_dsound`. Together, they provide a complete emulation of the Xbox MCPX Audio Processing Unit (APU) and a high-level compatibility layer for the Xbox-specific DirectSound COM interfaces.

### Architecture Overview

The system operates on two levels. Low-level hardware access is handled by the APU emulator, which simulates the Voice Processor (VP) and Global Processor (GP/DSP). High-level game code typically interacts with the DirectSound API, which `xboxrecomp` implements as a wrapper around a software mixer backend.

#### System Component Map
The following diagram illustrates the relationship between the hardware emulation registers, the software mixer, and the host audio APIs.

```mermaid
graph TD
    subgraph "Game Space (x86)"
        DS8["IDirectSound8 Interface"]
        DSB8["IDirectSoundBuffer8 Interface"]
        MMIO["MMIO Register Access (0xFE800000)"]
    end

    subgraph "xbox_dsound"
        DS_DEV["dsound_device.c"]
        DS_TYPE["dsound_xbox.h"]
    end

    subgraph "xbox_apu (Backend)"
        CORE["apu_core.c (MCPXAPUState)"]
        MIXER["Software Mixer (apu_mixer_*)"]
        HOOK["apu_mmio_hook.c (VEH Decoder)"]
        XA2["apu_xaudio2.h / .cpp"]
    end

    DS8 --> DS_DEV
    DSB8 --> DS_DEV
    DS_DEV --> MIXER
    MMIO --> HOOK
    HOOK --> CORE
    MIXER --> XA2
    CORE --> XA2
    XA2 --> Host["Host Audio (XAudio2 / waveOut)"]
```
**Sources:** [src/audio/dsound_xbox.h:30-33](), [src/audio/README.md:49-62](), [src/apu/apu_mmio_hook.c:23-25](), [src/apu/apu_core.c:180-192]()

---

### MCPX APU Emulation

The `xbox_apu` library provides a standalone emulation of the MCPX APU hardware, largely derived from the `xemu` project. It maintains the hardware state in the `MCPXAPUState` structure [src/apu/apu_core.c:33]().

*   **MMIO Interception**: Access to the APU register range (`0xFE800000`) is intercepted using a Vectored Exception Handler (VEH) and an x86-64 instruction decoder [src/apu/apu_mmio_hook.c:24-25](). This routes reads and writes to `mcpx_apu_read` and `mcpx_apu_write` [src/apu/apu_core.c:83-140]().
*   **Voice Processor (VP)**: Simulates the hardware's ability to decode PCM and ADPCM samples across 64-256 voices.
*   **Software Mixer**: Provides a fallback path for games that bypass DirectSound or for internal system sounds. It renders audio into 256-sample frames at 48kHz [src/apu/apu_core.c:167-171]().

For details, see [MCPX APU Emulation](#7.1).

**Sources:** [src/apu/apu_core.c:22-48](), [src/apu/apu_mmio_hook.c:7-19]()

---

### DirectSound Compatibility Layer

The `xbox_dsound` library implements the Xbox-specific version of the DirectSound8 COM interfaces. While similar to the PC version, it includes several Xbox-only extensions that are critical for game compatibility.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **MixBins** | Routing audio to specific hardware submixes (Front L/R, Center, LFE, etc.) | `DSBUFFERDESC.dwMixBinMask` [src/audio/dsound_xbox.h:44]() |
| **Buffer Data** | Direct pointer access to PCM data without copying | `SetBufferData` [src/audio/dsound_xbox.h:151]() |
| **3D Audio** | Hardware-accelerated HRTF and I3DL2 reverb settings | `DS3DBUFFER` [src/audio/dsound_xbox.h:62-73]() |
| **Streaming** | Native support for streaming buffers with callbacks | `IDirectSoundStream` [src/audio/dsound_xbox.h:32]() |

The implementation maps `IDirectSoundBuffer8` objects directly to APU mixer voice slots [src/audio/README.md:49-54](). When a game calls `Play()`, the compatibility layer triggers the underlying `apu_mixer` to begin processing the buffer [src/audio/README.md:59-61]().

For details, see [DirectSound Compatibility Layer](#7.2).

**Sources:** [src/audio/dsound_xbox.h:117-134](), [src/audio/dsound_xbox.h:144-169](), [src/audio/README.md:120-130]()

---

### Audio Backend (XAudio2 / waveOut)

The final stage of the audio pipeline is the host output backend. `xboxrecomp` prefers **XAudio2** for its low latency and native support for 3D spatialization features [src/apu/apu_core.c:188-190]().

If XAudio2 is unavailable (e.g., on certain Linux configurations or older Windows environments), the system falls back to the **waveOut** API [src/apu/apu_core.c:192-203](). The backend maintains a ring of buffers (default 4 buffers of 2048 samples each) to ensure glitch-free playback [src/apu/apu_core.c:165-166]().

#### Audio Data Flow
```mermaid
sequenceDiagram
    participant G as Game Code
    participant DS as xbox_dsound
    participant M as APU Mixer
    participant H as Host Backend (XAudio2)

    G->>DS: IDirectSoundBuffer8::SetBufferData(ptr)
    DS->>M: apu_mixer_alloc_voice()
    G->>DS: IDirectSoundBuffer8::Play()
    M->>M: Process PCM/ADPCM
    M->>H: Submit 48kHz Frame
    H->>Speakers: Audio Output
```
**Sources:** [src/apu/apu_core.c:194-201](), [src/audio/README.md:52-61]()

**Sources:**
- `src/apu/apu_core.c:31-205`
- `src/apu/apu_mmio_hook.c:13-154`
- `src/audio/dsound_xbox.h:30-173`
- `src/audio/README.md:47-130`
- `src/audio/CMakeLists.txt:1-11`

---

# Page: MCPX APU Emulation

# MCPX APU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [include/xbox/xboxrecomp.h](include/xbox/xboxrecomp.h)
- [src/README.md](src/README.md)
- [src/apu/README.md](src/apu/README.md)
- [src/apu/apu.h](src/apu/apu.h)
- [src/apu/apu_core.c](src/apu/apu_core.c)
- [src/apu/apu_debug.h](src/apu/apu_debug.h)
- [src/apu/apu_dsp.c](src/apu/apu_dsp.c)
- [src/apu/apu_regs.h](src/apu/apu_regs.h)
- [src/apu/apu_shim.h](src/apu/apu_shim.h)
- [src/apu/apu_state.h](src/apu/apu_state.h)
- [src/apu/apu_vp.c](src/apu/apu_vp.c)
- [src/apu/fpconv.h](src/apu/fpconv.h)

</details>



The MCPX APU (Audio Processing Unit) emulation provides a cycle-accurate software recreation of the Xbox audio hardware. Extracted and adapted from the [xemu](https://github.com/xemu-project/xemu) project, it simulates the three primary processors of the MCPX silicon: the **Voice Processor (VP)**, the **Global Processor (GP)**, and the **Encode Processor (EP)** [src/apu/README.md:3-9](). 

In the `xboxrecomp` architecture, this library allows recompiled games to interact with audio hardware via MMIO (Memory Mapped I/O) interception, while also providing a high-level software mixer for direct PCM playback [src/apu/README.md:94-118]().

## System Architecture

The APU emulation operates as a standalone component that interfaces with the Xbox RAM and the host audio system (XAudio2 or waveOut) [src/apu/apu_core.c:188-204]().

### Audio Data Flow
The following diagram illustrates how audio data moves from the game code through the emulated hardware to the host speakers.

**Diagram: APU Audio Pipeline**
```mermaid
graph TD
    subgraph "Guest Space (Xbox)"
        A["Game Code / DirectSound"] -- "MMIO Writes" --> B["APU Registers (0xFE800000)"]
        A -- "PCM/ADPCM Data" --> C["Xbox RAM (64MB)"]
    end

    subgraph "xbox_apu Library"
        B -- "VEH Intercept" --> D["apu_hook_handle_mmio"]
        D -- "Update State" --> E["MCPXAPUState"]
        
        subgraph "Voice Processor (VP)"
            F["Voice Fetcher"] -- "Read RAM" --> C
            G["ADPCM/PCM Decoder"]
            H["Resampler / Pitch"]
            I["Envelopes / Filters"]
            F --> G --> H --> I
        end
        
        E -- "Trigger" --> F
        I -- "32 Mixbins" --> J["DSP (GP/EP Stubs)"]
    end

    subgraph "Host Output"
        J -- "Stereo Mix" --> K["Software Mixer"]
        K -- "16-bit PCM" --> L["XAudio2 / waveOut"]
    end
```
**Sources:** [src/apu/README.md:62-92](), [src/apu/apu_core.c:83-140](), [src/apu/apu_vp.c:1100-1150]()

## Key Structures and Components

### MCPXAPUState
The central state container for the emulation, defined in `apu_state.h`. It holds the register file, the state for all 256 hardware voices, and the DSP cores [src/apu/apu_state.h:443-525]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `regs` | `uint32_t[0x20000]` | The APU MMIO register file [src/apu/apu_state.h:512](). |
| `vp` | `MCPXVPState` | State for the 256-voice Voice Processor [src/apu/apu_state.h:514](). |
| `gp` / `ep` | `DSPState` | States for the Global and Encode Processors [src/apu/apu_state.h:515](). |
| `monitor` | `APUMonitor` | Internal buffer for final mixed audio output [src/apu/apu_state.h:520](). |

**Sources:** [src/apu/apu_state.h:443-525]()

### Voice Processor (apu_vp.c)
The VP is responsible for the bulk of audio generation. It handles:
*   **Decoding**: Supports Xbox ADPCM (4-bit, 64-sample blocks) and various PCM widths (8, 16, 24-bit) [src/apu/README.md:146-147]().
*   **Pitch Shifting**: Uses a 4.12 fixed-point Log2 format for resampling [src/apu/README.md:148]().
*   **Envelopes**: Multi-segment amplitude envelopes (ASR) [src/apu/README.md:149]().
*   **Positioning**: HRTF (Head-Related Transfer Function) for 3D spatialization [src/apu/README.md:150]().

**Sources:** [src/apu/apu_vp.c:1-50](), [src/apu/README.md:142-153]()

### DSP Processing (apu_dsp.c)
In the current implementation, the GP and EP DSPs are **stubbed**. The GP (effects) is bypassed, and the EP (encoder) performs a simple passthrough of Mixbins 0 and 1 (Front Left/Right) to the output buffer [src/apu/apu_dsp.c:4-14]().

**Sources:** [src/apu/apu_dsp.c:51-90]()

## MMIO Interception

The APU registers are mapped to the `0xFE800000` address range. Because the recompiled code performs standard memory operations (e.g., `MOV [0xFE801000], EAX`), the runtime uses a Vectored Exception Handler (VEH) to catch these accesses [src/apu/README.md:126-140]().

**Diagram: MMIO Interception Flow**
```mermaid
sequenceDiagram
    participant Game as "Recompiled Game Code"
    participant VEH as "VEH Handler (apu_mmio_hook.c)"
    participant Decoder as "Instruction Decoder"
    participant APU as "mcpx_apu_mmio_write"

    Game->>Game: MOV [0xFE801100], 0x80 (Access NV_PAPU_FECTL)
    Note over Game: Page Fault at 0xFE801100
    Game-->>VEH: Exception (Access Violation)
    VEH->>Decoder: decode_modrm_len(Context->Rip)
    Decoder-->>VEH: Instruction Length & Regs
    VEH->>APU: mcpx_apu_mmio_write(d, 0x1100, 0x80, 4)
    APU-->>VEH: Return
    VEH->>Game: Advance RIP & Resume
```
**Sources:** [src/apu/apu_mmio_hook.c:1-100](), [src/apu/README.md:126-140]()

## Key Functions

### Initialization and Lifecycle
*   `mcpx_apu_init_standalone(uint8_t *ram_ptr)`: Initializes the global APU state and sets the pointer to the 64MB Xbox RAM [src/apu/apu_core.c:640-700]().
*   `mcpx_apu_shutdown(MCPXAPUState *d)`: Stops the processing threads and cleans up resources [src/apu/apu_core.c:740-760]().

### MMIO Entry Points
*   `mcpx_apu_read(void *opaque, hwaddr addr, unsigned int size)`: Handles register reads. Specifically handles `NV_PAPU_XGSCNT` by returning the virtual QEMU clock [src/apu/apu_core.c:83-105]().
*   `mcpx_apu_write(void *opaque, hwaddr addr, uint64_t val, unsigned int size)`: Handles register writes. Triggers IRQ updates on `NV_PAPU_ISTS` writes and handles "magic writes" to `NV_PAPU_FEMEMDATA` [src/apu/apu_core.c:107-140]().

### Software Mixer
For cases where games do not use the hardware APU directly (or for HLE implementations of DirectSound), a software mixer is provided:
*   `apu_mixer_alloc_voice()`: Reserves one of 64 software voice slots [src/apu/apu_core.c:385-400]().
*   `apu_mixer_play(int slot, int looping)`: Starts playback of a PCM buffer [src/apu/apu_core.c:430-445]().

**Sources:** [src/apu/apu.h:14-67](), [src/apu/apu_core.c:1-140]()

## Register Definitions
The file `apu_regs.h` contains the complete mapping of the MCPX APU. Key register ranges include:
*   **0x1000 - 0x1FFF**: Front-End (FE) control and Interrupt Status (`NV_PAPU_ISTS`, `NV_PAPU_FECTL`) [src/apu/apu_regs.h:27-53]().
*   **0x2000 - 0x2FFF**: Synth Engine (SE) and Voice Address setup (`NV_PAPU_VPVADDR`) [src/apu/apu_regs.h:54-78]().
*   **0x3000 - 0x3FFF**: Global Processor (GP) FIFO and memory offsets [src/apu/apu_regs.h:80-103]().
*   **0x4000 - 0x4FFF**: Encode Processor (EP) FIFO offsets [src/apu/apu_regs.h:105-111]().

**Sources:** [src/apu/apu_regs.h:1-366]()

---

# Page: DirectSound Compatibility Layer

# DirectSound Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/gap-analysis.md](docs/technical/gap-analysis.md)
- [src/apu/apu_mmio_hook.c](src/apu/apu_mmio_hook.c)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/audio/dsound_device.c](src/audio/dsound_device.c)
- [src/audio/dsound_xbox.h](src/audio/dsound_xbox.h)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/input/xinput_device.c](src/input/xinput_device.c)

</details>



The DirectSound Compatibility Layer (`xbox_dsound`) provides a binary-compatible implementation of the Xbox-specific DirectSound COM interfaces. It allows recompiled Xbox games to initialize audio devices, manage sound buffers, and utilize Xbox-specific extensions such as MixBins and environmental reverb by translating these calls to the internal APU software mixer or host audio backends.

## Overview and Architecture

The Xbox DirectSound API, while similar to PC DirectSound8, includes several proprietary extensions for the MCPX APU hardware [src/audio/dsound_xbox.h:1-14](). The compatibility layer intercepts these COM vtable calls and routes them to a software-based mixing engine.

### Data Flow: Game to Host Audio
The following diagram illustrates how a call to a DirectSound buffer is processed through the compatibility layer and routed to the APU mixer.

**DirectSound Data Flow**
```mermaid
graph TD
    subgraph "Game Code Space"
        A["IDirectSoundBuffer8::Play"]
        B["IDirectSoundBuffer8::SetVolume"]
    end

    subgraph "xbox_dsound (COM Layer)"
        A --> C["buf_Play"]
        B --> D["buf_SetVolume"]
        C -.-> E["DSoundBuffer struct"]
        D -.-> E
    end

    subgraph "xbox_apu (Mixer Layer)"
        C --> F["apu_mixer_play"]
        D --> G["apu_mixer_get_voice"]
        F --> H["APUMixerVoice"]
        G --> H
    end

    E -- "mixer_slot" --> H
```
**Sources:** [src/audio/dsound_device.c:157-169](), [src/audio/dsound_device.c:181-200](), [src/audio/dsound_device.c:29-41]()

## COM Interface Implementation

The layer implements three primary Xbox COM interfaces using standard C vtable structures to match the binary layout expected by the recompiled x86 code.

### IDirectSound8
The main entry point is `xbox_DirectSoundCreate`, which returns an `IDirectSound8` interface [src/audio/dsound_device.c:365-379](). This interface manages the creation of buffers and streams.

| Function | Implementation Status | Notes |
| :--- | :--- | :--- |
| `CreateSoundBuffer` | **DONE** | Allocates `DSoundBuffer` and assigns an APU mixer slot [src/audio/dsound_device.c:304-345](). |
| `CreateSoundStream` | **STUB** | Xbox-specific streaming interface [src/audio/dsound_xbox.h:125](). |
| `SetPosition/Velocity` | **STUB** | 3D Listener properties; currently no-ops [src/audio/dsound_device.c:290-300](). |

### IDirectSoundBuffer8
This interface represents a single sound instance. The implementation in `dsound_device.c` maps these buffers to `APUMixerVoice` slots [src/audio/dsound_device.c:40-41]().

*   **Buffer Data:** `SetBufferData` allocates host memory and copies the provided PCM data, then updates the APU mixer voice pointers [src/audio/dsound_device.c:74-97]().
*   **Volume Translation:** DirectSound uses hundredths of decibels (0 to -9600). The layer converts this to a linear float multiplier for the mixer using the formula $10^{(dB/2000)}$ [src/audio/dsound_device.c:186-198]().
*   **Status Tracking:** Tracks `DSBSTATUS_PLAYING` and `DSBSTATUS_LOOPING` to maintain state consistency for the game's polling loops [src/audio/dsound_device.c:157-168]().

**Sources:** [src/audio/dsound_xbox.h:144-169](), [src/audio/dsound_device.c:29-41]()

## Xbox-Specific Extensions

### MixBins and Submixing
Xbox DirectSound introduced "MixBins," which allow audio to be routed to specific hardware DSP inputs (e.g., Front Left, Center, or Reverb Send).
*   `DSBUFFERDESC` includes `dwMixBinMask` [src/audio/dsound_xbox.h:44]().
*   `IDirectSoundBuffer8::SetMixBins` allows runtime routing via the `DSMIXBINS` structure [src/audio/dsound_xbox.h:168]().
*   **Current Status:** The mask is parsed but currently simplified to stereo/mono routing in the software mixer [src/audio/dsound_device.c:335-340]().

### Environmental Audio (I3DL2)
The layer provides definitions for `IDirectSoundBuffer8::SetMaxDistance` and other I3DL2-compliant methods [src/audio/dsound_xbox.h:162-167](). These are currently implemented as silent stubs to ensure compatibility with games like *Blood Wake* and *Burnout 3* that rely on environmental 3D positioning [docs/technical/gap-analysis.md:88-91]().

## Backend Implementation (`dsound_device.c`)

The backend serves as the bridge between the COM interfaces and the `xbox_apu` library.

### Memory and Voice Management
When a buffer is created, it attempts to acquire a voice from the APU mixer:
1.  **Allocation:** `CreateSoundBuffer` allocates a `DSoundBuffer` struct [src/audio/dsound_device.c:310]().
2.  **Mixer Binding:** It calls `apu_mixer_allocate_voice()` to reserve a slot in the software mixer [src/audio/dsound_device.c:331]().
3.  **Deallocation:** Upon the final `Release()` call, the mixer slot is freed and host memory is cleared [src/audio/dsound_device.c:59-72]().

### Code Entity Mapping
The following diagram maps the conceptual DirectSound entities to their specific C structures and management functions in the codebase.

**Entity to Code Mapping**
```mermaid
classDiagram
    class IDirectSound8 {
        <<interface>>
        +CreateSoundBuffer()
        +CreateSoundStream()
    }
    class IDirectSoundBuffer8 {
        <<interface>>
        +Play()
        +SetVolume()
        +SetBufferData()
    }
    class DSoundBuffer {
        <<struct>>
        +int mixer_slot
        +void* buffer_data
        +DWORD status
    }
    class APUMixerVoice {
        <<struct>>
        +float volume
        +uint32_t sample_rate
        +int16_t* pcm_data
    }

    IDirectSound8 ..> DSoundBuffer : creates
    IDirectSoundBuffer8 <|-- DSoundBuffer : implements
    DSoundBuffer --> APUMixerVoice : updates via mixer_slot
    
    style DSoundBuffer font-family:monospace
    style APUMixerVoice font-family:monospace
```
**Sources:** [src/audio/dsound_device.c:29-41](), [src/audio/dsound_xbox.h:136-138](), [src/audio/dsound_xbox.h:171-173]()

### Build Configuration
The `xbox_dsound` library is built as a static library and linked against `xbox_apu`. On Linux, it additionally links against the `platform` library to provide NT type definitions (e.g., `HRESULT`, `DWORD`) [src/audio/CMakeLists.txt:4-16]().

**Sources:** [src/audio/CMakeLists.txt:1-23](), [docs/technical/gap-analysis.md:80-92]()

---

# Page: Input: Xbox Controller to XInput/SDL2

# Input: Xbox Controller to XInput/SDL2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apu/apu_mmio_hook.c](src/apu/apu_mmio_hook.c)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/audio/dsound_xbox.h](src/audio/dsound_xbox.h)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/input/README.md](src/input/README.md)
- [src/input/xinput_device.c](src/input/xinput_device.c)
- [src/input/xinput_xbox.h](src/input/xinput_xbox.h)

</details>



The `xbox_input` library provides a compatibility layer that translates the original Xbox Peripheral Port (XPP) input API into modern host APIs. It abstracts the structural differences between the original Xbox controller—which featured pressure-sensitive analog face buttons—and modern gamepads used on Windows (via XInput) and Linux (via SDL2) [src/input/xinput_device.c:1-11]().

## System Architecture

The library exposes a unified API that mirrors the original Xbox XDK input functions. Internally, it selects a backend based on the target platform at compile time [src/input/CMakeLists.txt:9-14]().

### Data Flow: Host to Xbox Translation

The following diagram illustrates how raw host events are transformed into the `XBOX_INPUT_STATE` structure used by recompiled games.

**Input Translation Pipeline**
```mermaid
graph TD
    subgraph "Host Layer"
        "XInput_API"["Windows XInput"]
        "SDL2_API"["Linux SDL2 GameController"]
    end

    subgraph "xbox_input Library"
        "Backend_Selector"{"#if defined(_WIN32)"}
        "XInput_Backend"["xinput_device.c (Windows)"]
        "SDL2_Backend"["xinput_device.c (Linux)"]
        "Mapping_Logic"["Analog/Digital Mapping Logic"]
    end

    subgraph "Game Space"
        "XBOX_INPUT_STATE"["XBOX_INPUT_STATE Structure"]
        "Game_Logic"["Recompiled Game Logic"]
    end

    "XInput_API" --> "XInput_Backend"
    "SDL2_API" --> "SDL2_Backend"
    "XInput_Backend" --> "Backend_Selector"
    "SDL2_Backend" --> "Backend_Selector"
    "Backend_Selector" --> "Mapping_Logic"
    "Mapping_Logic" --> "XBOX_INPUT_STATE"
    "XBOX_INPUT_STATE" --> "Game_Logic"
```
Sources: [src/input/xinput_device.c:1-11](), [src/input/xinput_xbox.h:53-56](), [src/input/CMakeLists.txt:9-14]()

## Data Structures

The library defines structures that match the memory layout expected by the original Xbox kernel and game code.

### XBOX_INPUT_STATE
This is the primary structure returned by `xbox_InputGetState`. It contains a packet number for change tracking and the `XBOX_GAMEPAD` state [src/input/xinput_xbox.h:53-56]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `dwPacketNumber` | `DWORD` | Incremented every time the controller state changes [src/input/xinput_xbox.h:54](). |
| `Gamepad` | `XBOX_GAMEPAD` | Detailed state of buttons and sticks [src/input/xinput_xbox.h:55](). |

### XBOX_GAMEPAD
The Xbox controller used a unique layout where face buttons were analog [src/input/xinput_xbox.h:44-51]().

*   **`wButtons`**: A bitmask for digital-only buttons (D-Pad, Start, Back, Thumbstick clicks) [src/input/xinput_xbox.h:45]().
*   **`bAnalogButtons[8]`**: An array of 8 bytes (0-255) representing pressure levels for A, B, X, Y, Black, White, Left Trigger, and Right Trigger [src/input/xinput_xbox.h:46]().
*   **Thumbsticks**: Four `SHORT` values for LX, LY, RX, RY axes (-32768 to 32767) [src/input/xinput_xbox.h:47-50]().

Sources: [src/input/xinput_xbox.h:31-80](), [src/input/README.md:63-79]()

## Controller Mapping

Since modern controllers (XInput/SDL2) typically have digital face buttons and analog triggers, the library performs the following mappings to populate the `bAnalogButtons` array:

| Xbox Analog Index | Xbox Button | Modern Equivalent | Translation Logic |
| :--- | :--- | :--- | :--- |
| `XBOX_BUTTON_A` (0) | A | A / Cross | Digital (0 or 255) |
| `XBOX_BUTTON_B` (1) | B | B / Circle | Digital (0 or 255) |
| `XBOX_BUTTON_X` (2) | X | X / Square | Digital (0 or 255) |
| `XBOX_BUTTON_Y` (3) | Y | Y / Triangle | Digital (0 or 255) |
| `XBOX_BUTTON_BLACK` (4) | Black | Right Bumper | Digital (0 or 255) |
| `XBOX_BUTTON_WHITE` (5) | White | Left Bumper | Digital (0 or 255) |
| `XBOX_BUTTON_LTRIGGER` (6)| L Trigger | Left Trigger | Analog (0-255) |
| `XBOX_BUTTON_RTRIGGER` (7)| R Trigger | Right Trigger | Analog (0-255) |

Sources: [src/input/xinput_device.c:57-70](), [src/input/README.md:113-130]()

## Key Functions

### Initialization and Connectivity
*   **`xbox_InputInit`**: Initializes the host backend. On Windows, it polls `XInputGetState` to check for connected devices [src/input/xinput_device.c:27-34](). On Linux, it initializes the `SDL_INIT_GAMECONTROLLER` subsystem and opens available joysticks [src/input/xinput_device.c:142-147]().
*   **`xbox_InputIsConnected`**: Returns the cached connection status for a specific port (0-3) [src/input/xinput_device.c:92-96]().

### State Management
*   **`xbox_InputGetState`**: Polls the host API and translates the data into `XBOX_INPUT_STATE`.
    *   **Windows**: Uses `XInputGetState` and masks `wButtons` to remove high-order bits that didn't exist on Xbox [src/input/xinput_device.c:44-55]().
    *   **Linux**: Uses `SDL_GameControllerGetButton` and `SDL_GameControllerGetAxis` to manually construct the bitmask and analog array [src/input/xinput_device.c:166-185]().
*   **`xbox_InputSetState`**: Handles vibration. It maps `XBOX_VIBRATION` (left/right motor speeds) to the host's vibration function (e.g., `XInputSetState`) [src/input/xinput_device.c:80-90]().

**Code Entity Association**
```mermaid
classDiagram
    class xbox_input_API {
        <<Interface>>
        +xbox_InputInit()
        +xbox_InputGetState(dwPort, pState)
        +xbox_InputSetState(dwPort, pVibration)
        +xbox_InputIsConnected(dwPort)
    }

    class XInput_Backend {
        +XInputGetState()
        +XInputSetState()
        -g_controller_connected[4]
    }

    class SDL2_Backend {
        +SDL_GameControllerUpdate()
        +SDL_GameControllerGetButton()
        -g_pads[4]
    }

    xbox_input_API <|-- XInput_Backend : _WIN32
    xbox_input_API <|-- SDL2_Backend : !(_WIN32)
```
Sources: [src/input/xinput_device.c:17-150](), [src/input/xinput_xbox.h:85-110]()

## Vibration Handling

The Xbox supports two vibration motors: a low-frequency (large) motor and a high-frequency (small) motor. These are controlled via the `XBOX_VIBRATION` structure, where values range from 0 to 65535 [src/input/xinput_xbox.h:58-61]().

On Windows, these values are passed directly to `XINPUT_VIBRATION` [src/input/xinput_device.c:87-89](). On Linux, the implementation utilizes `SDL_GameControllerRumble` [src/input/xinput_device.c:198-204]().

Sources: [src/input/xinput_device.c:80-90](), [src/input/xinput_device.c:193-206](), [src/input/xinput_xbox.h:58-61]()

---

# Page: Debugging and Development Workflow

# Debugging and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/pipeline/06-debugging.md](docs/pipeline/06-debugging.md)
- [docs/technical/candidate-games.md](docs/technical/candidate-games.md)
- [docs/technical/lessons-learned.md](docs/technical/lessons-learned.md)
- [docs/technical/xemu-debugging.md](docs/technical/xemu-debugging.md)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)

</details>



The development of a recompiled Xbox game is an iterative process of "crash, diagnose, and fix." Because the lifter translates machine code to C without semantic understanding of the game's high-level logic, initial builds will fail almost immediately. This page outlines the practical workflow for stabilizing a recompiled executable, utilizing runtime diagnostics, hardware reference tools, and lessons learned from the development of *Burnout 3: Takedown*.

## The Iterative Debugging Cycle

Static recompilation projects typically follow a predictable progression from initial boot to gameplay. Developers should expect to fix dozens to hundreds of minor crashes (primarily uninitialized pointers or missing kernel imports) before reaching a stable game loop.

1.  **Bring-up**: Initialize the memory layout and kernel bridge.
2.  **Diagnostic Phase**: Use the VEH handler and ICALL trace to identify why the entry point fails.
3.  **Hardware Faking**: Stub or override hardware-dependent functions (D3D, Audio) that the recompiled code expects to find.
4.  **Asset Loading**: Fix file I/O path translation to allow the game to read its data.
5.  **Gameplay Iteration**: Implement the rendering and audio backends.

Sources: [docs/pipeline/06-debugging.md:3-8](), [docs/technical/lessons-learned.md:53-61]()

---

## Indirect Call (ICALL) Diagnostics

The most frequent failure in a recompiled game is a failed indirect call. This occurs when the game attempts to call a function through a pointer (e.g., a C++ vtable or a function pointer) that has not been correctly resolved or has been corrupted.

### ICALL Trace Ring Buffer
To diagnose these failures, the runtime maintains a circular buffer of the last 16 indirect call targets. This allows developers to see the execution context leading up to a crash.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["RECOMP_ICALL macro"] -->|1. Record Target| B["g_icall_trace[16]"]
        A -->|2. Increment| C["g_icall_trace_idx"]
        A -->|3. Lookup| D["recomp_lookup()"]
        D -->|4. Failure| E["recomp_icall_fail_log()"]
    end
    
    E -->|Output| F["stderr: Failed to resolve VA"]
    B -->|Dump| F
```

When `RECOMP_ICALL` cannot resolve a target address, it calls `recomp_icall_fail_log` to dump the recent history and the total call count `g_icall_count`.

Sources: [templates/new-game/src/recomp_manual.c:24-38](), [templates/new-game/src/recomp_manual.c:98-122](), [docs/pipeline/06-debugging.md:11-35]()

---

## VEH Crash Dumps and Interpretation

The `veh_handler` is a Vectored Exception Handler installed at the start of `WinMain`. It serves as the primary diagnostic tool for memory access violations and hardware register probes.

### Register and Stack State
When an access violation occurs, the handler prints the native instruction pointer (`Rip`), the faulting address, and the state of the simulated Xbox registers (`g_eax`, `g_ecx`, etc.). It also attempts to walk the native stack to find return addresses within the recompiled code range.

### Common Memory Fault Patterns
| Address Range | Likely Cause | Fix Pattern |
| :--- | :--- | :--- |
| `0x00000000 - 0x0000FFFF` | NULL pointer dereference | Trace initialization of the pointer. |
| `0xFD000000 - 0xFDFFFFFF` | NV2A GPU Register Access | Connect to `xbox_nv2a` or skip instruction. |
| `0x80000000+` | Xbox Kernel Address | Check for code expecting kernel-space memory. |
| `0xCDCDCDCD / 0xDDDDDDDD` | MSVC Debug Fills | Uninitialized or freed heap memory. |

Sources: [templates/new-game/src/main.c:91-144](), [docs/pipeline/06-debugging.md:66-81]()

---

## Reference Debugging with xemu and GDB

When the cause of a crash is unclear from the recompiled code alone, developers use **xemu** as a "ground truth" reference. By connecting a GDB client to xemu's GDB stub (port 1234), you can observe the original game's behavior on emulated hardware.

### Key Discovery Techniques
*   **Page-Level Memory Diffing**: Hash 4KB pages of memory at two different points in time to find where the game stores physics or camera state.
*   **Transform Matrix Detection**: Scan memory for 64-byte blocks matching the signature of 4x4 world matrices (unit-length rotation rows and homogeneous coordinates).
*   **Halt-and-Step**: Use the GDB `s` (step) and `c` (continue) commands to trace complex logic that the lifter may have misinterpreted.

Sources: [docs/technical/xemu-debugging.md:6-15](), [docs/technical/xemu-debugging.md:112-141](), [docs/technical/xemu-debugging.md:167-190]()

---

## Manual Overrides and Stubs

The `recomp_lookup_manual` function in `recomp_manual.c` provides a mechanism to intercept calls to specific Xbox Virtual Addresses (VAs) before they reach the auto-generated dispatch table.

### Common Override Patterns
*   **Tracing**: Wrap a generated function with `fprintf` calls to log arguments and return values.
*   **Stubbing**: Skip a function that crashes (e.g., a hardware probe) by returning a safe value in `g_eax`.
*   **Fixing**: Replace a function that the lifter translated incorrectly (common with complex SSE/SIMD code) with a hand-written C implementation.

For details, see [Common Failure Patterns and Fixes](#9.1).

Sources: [templates/new-game/src/recomp_manual.c:48-81](), [templates/new-game/src/recomp_manual.c:82-94]()

---

## Lessons Learned from Burnout 3

*   **Memory Aliasing**: Using `CreateFileMapping` + `MapViewOfFileEx` is critical for emulating the Xbox's 64MB RAM mirror. Standard `VirtualAlloc` does not provide true memory aliasing.
*   **Global Register Model**: Storing registers as global variables (`g_eax`, etc.) is highly efficient as MSVC optimizes these into physical registers within hot loops.
*   **Bump Allocation**: A simple bump allocator for the Xbox heap is sufficient for most games, as they rarely free memory during a session.
*   **Binary Search Dispatch**: A sorted table of ~22,000 function entries can be searched in ~15 comparisons, making indirect call overhead negligible.

For a walkthrough of setting up a new project, see [Porting a New Game](#9.2).

Sources: [docs/technical/lessons-learned.md:7-23](), [docs/technical/lessons-learned.md:25-27](), [docs/technical/lessons-learned.md:29-45](), [docs/technical/lessons-learned.md:47-50]()

---

# Page: Common Failure Patterns and Fixes

# Common Failure Patterns and Fixes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/06-debugging.md](docs/pipeline/06-debugging.md)
- [docs/technical/indirect-calls.md](docs/technical/indirect-calls.md)
- [docs/technical/lessons-learned.md](docs/technical/lessons-learned.md)

</details>



Static recompilation is an inherently iterative process. Because the recompiled binary lacks the original hardware environment and full kernel context, it will crash frequently during early development [docs/pipeline/06-debugging.md:3-7](). This page catalogs the most frequent failure modes encountered in the `xboxrecomp` ecosystem, their root causes in the "Natural Language Space" of game logic, and the corresponding "Code Entity Space" fixes.

## ICALL Unknown Target

The most frequent crash type occurs when the game attempts an indirect call (through a function pointer or vtable) to an address that does not exist in the recompiled dispatch table [docs/pipeline/06-debugging.md:13-15]().

### Root Causes
1.  **Uninitialized Objects**: A constructor was stubbed or skipped, leaving the object's vtable pointer as garbage (e.g., `0x1C45BA68` or `0xCDCDCDCD`) [docs/pipeline/06-debugging.md:105-107]().
2.  **Use-After-Free**: The game accesses a destroyed object whose vtable has been zeroed [docs/pipeline/06-debugging.md:108-109]().
3.  **Kernel Thunks**: The game calls a kernel function that has not yet been implemented in the `xbox_kernel` library [docs/technical/indirect-calls.md:25-26]().

### Fix Pattern: The 3-Tier Lookup
The `RECOMP_ICALL` macro in `runtime` addresses this via a tiered dispatch system.

| Tier | Mechanism | Purpose |
| :--- | :--- | :--- |
| **1. Manual** | `recomp_lookup_manual` | Redirects specific VAs to hand-written C overrides [docs/technical/indirect-calls.md:62-64](). |
| **2. Auto** | `recomp_lookup` | Binary search through `g_dispatch_table` (all lifted functions) [docs/technical/indirect-calls.md:78-81](). |
| **3. Kernel** | `recomp_lookup_kernel` | Maps synthetic VAs (`0xFE000000+`) to the `kernel_bridge` [docs/technical/indirect-calls.md:114-117](). |

### Fix Pattern: Vtable Guards
If a specific function frequently crashes due to a corrupted object, a manual guard is added to the lifted C code to skip the call if the pointer is outside the valid `.text` range [docs/pipeline/06-debugging.md:122-130]().

**ICALL Dispatch and Safety Flow**
```mermaid
graph TD
    A["RECOMP_ICALL(xbox_va)"] --> B["Trace Ring Buffer (g_icall_trace)"]
    B --> C{"Is VA Garbage? (0x400000 < va < 0xFE000000)"}
    C -- "Yes" --> D["Early Out: g_esp += 4; eax = 0"]
    C -- "No" --> E["recomp_lookup_manual(va)"]
    E -- "Found" --> F["Execute Manual Override"]
    E -- "Not Found" --> G["recomp_lookup(va) (Binary Search)"]
    G -- "Found" --> H["Execute Lifted Function"]
    G -- "Not Found" --> I["recomp_lookup_kernel(va)"]
    I -- "Found" --> J["Execute kernel_bridge_for_slot"]
    I -- "Not Found" --> K["Stack Cleanup & Return 0"]
```
Sources: [docs/technical/indirect-calls.md:34-60](), [docs/pipeline/06-debugging.md:132-149]()

---

## Stack Leaks and Overflows

### The Problem
When `RECOMP_ICALL` fails to find a target, the simulated stack pointer `g_esp` must be corrected. If the target was an `__stdcall` function, the callee was supposed to pop the arguments. If the lookup fails, the arguments remain on the stack [docs/technical/indirect-calls.md:143-145]().

### Fix Pattern: `RECOMP_ICALL_SAFE`
For critical call sites where stack drift causes crashes, the `RECOMP_ICALL_SAFE` variant is used. It captures the stack state before arguments are pushed and restores it on failure [docs/technical/indirect-calls.md:155-160]().

```c
// Usage in manual overrides or patched code
uint32_t saved_esp = g_esp;
PUSH32(g_esp, arg1);
PUSH32(g_esp, 0xDEAD0000); // Dummy return address
RECOMP_ICALL_SAFE(target_va, saved_esp); 
```
Sources: [docs/technical/indirect-calls.md:155-169]()

---

## MMIO Access Violations (GPU/APU)

The Xbox hardware is mapped to specific memory-mapped I/O (MMIO) ranges. Recompiled code attempting to read/write these ranges will trigger a native CPU exception because these addresses are not backed by physical RAM in the host process [docs/pipeline/06-debugging.md:78-79]().

### Diagnosis by Address
| Address Range | Hardware Component | Fix Required |
| :--- | :--- | :--- |
| `0xFD000000` - `0xFDFFFFFF` | NV2A GPU Registers | Register VEH handler to intercept [docs/pipeline/06-debugging.md:78-79](). |
| `0xFE800000` - `0xFE80FFFF` | MCPX APU Registers | Map to `apu_hook_handle_mmio` [docs/pipeline/06-debugging.md:90-92](). |

### Fix Pattern: VEH Interception
The runtime uses a Vectored Exception Handler (VEH) to catch `EXCEPTION_ACCESS_VIOLATION`. It decodes the faulting x86-64 instruction and redirects the access to the emulation libraries (`xbox_nv2a` or `xbox_apu`) [docs/pipeline/06-debugging.md:90-92]().

**Hardware Access Redirection**
```mermaid
graph LR
    subgraph "Native Execution"
        A["Lifted C Code"] -- "MEM32(0xFD001800) = val" --> B["CPU Access Violation"]
    end
    
    subgraph "Runtime Handling"
        B --> C["Vectored Exception Handler (VEH)"]
        C --> D["Instruction Decoder (decode_modrm_len)"]
        D --> E{"Is MMIO Range?"}
        E -- "0xFDxxxxxx" --> F["nv2a_mmio_write(0x1800, val)"]
        E -- "0xFE8xxxxx" --> G["apu_hook_handle_mmio(addr, val)"]
    end
```
Sources: [docs/pipeline/06-debugging.md:78-81](), [docs/pipeline/06-debugging.md:90-92]()

---

## Infinite Spin-Waits

### The Problem
Games often wait for hardware state changes by polling a memory address (e.g., waiting for the GPU to update a "read pointer"). In a recompiled environment, if the hardware emulation is not running on a separate thread or updated during the loop, the value never changes, causing an infinite loop [docs/technical/lessons-learned.md:71-73]().

### Fix Pattern: Hardware State Faking
In the `recomp_lookup_manual` overrides, we identify these loops and manually advance the hardware state or return a "ready" signal.

**Example: GPU Read Pointer Fix**
In `Burnout 3`, the game waits for the NV2A PGRAPH engine. The fix involves manually updating the emulated register within the `recomp_manual.c` logic to allow the game to proceed [docs/technical/lessons-learned.md:71-73]().

---

## Memory Aliasing Failures

### The Problem
The Xbox uses a 64MB RAM limit where addresses wrap (mirror). Code may write to `0x00001000` and expect the change to appear at `0x04001000`. Standard `VirtualAlloc` or `malloc` calls provide unique physical pages, breaking this logic [docs/technical/lessons-learned.md:19-23]().

### Fix Pattern: `CreateFileMapping`
The runtime uses Win32 file mapping to create multiple virtual address views backed by the same physical memory section [docs/technical/lessons-learned.md:7-10]().

```c
// Correct implementation in xbox_memory_init
HANDLE hMap = CreateFileMappingA(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE, 0, 64*1024*1024, NULL);
void* base = MapViewOfFileEx(hMap, FILE_MAP_ALL_ACCESS, 0, 0, 64*1024*1024, (void*)0x00000000);
void* mirror = MapViewOfFileEx(hMap, FILE_MAP_ALL_ACCESS, 0, 0, 64*1024*1024, (void*)0x04000000);
```
Sources: [docs/technical/lessons-learned.md:11-17]()

---

## Summary of Diagnostic Tools

To identify which pattern a crash fits, developers use the following artifacts:

1.  **ICALL Trace Ring Buffer**: Inspect `g_icall_trace` in a debugger to see the last 16 targets [docs/pipeline/06-debugging.md:15-20]().
2.  **Linker Map Files**: Use the `/MAP` flag to correlate native `caller` addresses from `recomp_icall_fail_log` back to lifted function names (e.g., `sub_001B4170`) [docs/pipeline/06-debugging.md:46-58]().
3.  **Crash Address Patterns**:
    *   `0x00000000 - 0x0000FFFF`: Null pointer [docs/pipeline/06-debugging.md:72]().
    *   `0x76XXXXXX`: Windows DLL conflict with Xbox BSS [docs/pipeline/06-debugging.md:76]().
    *   `0xCDCDCDCD / 0xDDDDDDDD`: MSVC debug fills (uninitialized/freed memory) [docs/pipeline/06-debugging.md:79-80]().

Sources: [docs/pipeline/06-debugging.md:15-81]()

---

# Page: Porting a New Game

# Porting a New Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [docs/technical/candidate-games.md](docs/technical/candidate-games.md)
- [include/xbox/xboxrecomp.h](include/xbox/xboxrecomp.h)
- [src/README.md](src/README.md)
- [src/apu/README.md](src/apu/README.md)
- [src/apu/apu.h](src/apu/apu.h)
- [src/apu/apu_debug.h](src/apu/apu_debug.h)
- [src/apu/apu_dsp.c](src/apu/apu_dsp.c)
- [templates/new-game/.gitignore](templates/new-game/.gitignore)
- [templates/new-game/CMakeLists.txt](templates/new-game/CMakeLists.txt)
- [templates/new-game/src/main.c](templates/new-game/src/main.c)
- [templates/new-game/src/recomp_manual.c](templates/new-game/src/recomp_manual.c)

</details>



This page provides a technical walkthrough for porting a new Xbox title to the `xboxrecomp` framework using the provided project template. The process involves configuring the runtime entry point, implementing manual function overrides to handle edge cases, and managing the iterative boot sequence from initial CRT startup to full gameplay.

## Template Overview

The `templates/new-game/` directory contains a skeleton project designed to link against the six `xboxrecomp` static libraries. It provides the necessary boilerplate for memory mapping, kernel initialization, and exception handling.

### Core Project Files
| File | Role | Key Entities |
| :--- | :--- | :--- |
| `CMakeLists.txt` | Build configuration | `XBOXRECOMP_DIR`, `RECOMP_GEN_SOURCES` |
| `src/main.c` | Host entry point | `WinMain`, `veh_handler`, `load_xbe` |
| `src/recomp_manual.c` | Function overrides | `recomp_lookup_manual`, `g_icall_trace` |

Sources: [templates/new-game/CMakeLists.txt:1-13](), [templates/new-game/src/main.c:1-31](), [templates/new-game/src/recomp_manual.c:1-19]()

---

## Configuring the Entry Point (`main.c`)

The host application (`main.c`) is a standard Win32 executable that prepares the environment for the recompiled Xbox code. Before building, you must populate the XBE constants using the output from the `tools.xbe_parser` module.

### Initialization Sequence
1. **XBE Loading**: The original `default.xbe` is loaded into a buffer via `load_xbe` [templates/new-game/src/main.c:170-175]().
2. **Memory Layout**: `xbox_MemoryLayoutInit` maps the Xbox address space (64MB) and sets `g_xbox_mem_offset`, which is the delta between native host pointers and Xbox Virtual Addresses (VA) [templates/new-game/src/main.c:180-189]().
3. **Kernel Setup**: The `xbox_kernel` is initialized, followed by `xbox_kernel_bridge_init`, which populates the kernel thunk table in Xbox memory [templates/new-game/src/main.c:192-194]().
4. **Execution**: The recompiled entry point is resolved via `recomp_lookup` and executed [templates/new-game/src/main.c:75]().

### Configuration Constants
You must set these macros based on your specific game's XBE header:
- `YOUR_GAME_ENTRY_POINT`: The VA where the game code begins (e.g., `0x001D2807`) [templates/new-game/src/main.c:66]().
- `YOUR_GAME_XBE_PATH`: Relative path to the original binary [templates/new-game/src/main.c:67]().

Sources: [templates/new-game/src/main.c:60-75](), [templates/new-game/src/main.c:169-195]()

---

## Implementing Manual Overrides (`recomp_manual.c`)

While the recompiler generates an automatic dispatch table (`recomp_lookup`), some functions require manual intervention. `recomp_lookup_manual` is called **first** by the `RECOMP_ICALL` macro, allowing you to intercept any Xbox VA.

### Common Override Patterns
- **Stubs**: Skipping functions that cause crashes (e.g., hardware spin-locks) by setting `g_eax = 0` and returning [templates/new-game/src/recomp_manual.c:68-71]().
- **Trace Wrappers**: Logging register state before and after calling a recompiled function [templates/new-game/src/recomp_manual.c:61-66]().
- **Native Redirects**: Replacing a recompiled function with a hand-written C implementation to fix lifting errors or improve performance [templates/new-game/src/recomp_manual.c:74-80]().

### ICALL Diagnostics
The template includes a 16-entry ring buffer `g_icall_trace` [templates/new-game/src/recomp_manual.c:35-37](). When an indirect call fails to resolve, `recomp_icall_fail_log` dumps the recent call history to `stderr` to assist in identifying corrupted vtables or uninitialized function pointers [templates/new-game/src/recomp_manual.c:109-122]().

### Boot Flow and Dispatch Logic
The following diagram illustrates how the host entry point transitions into the recompiled game code and how function calls are dispatched.

**Recompiled Execution Flow**
```mermaid
graph TD
    subgraph "Host Space (main.c)"
        A["WinMain"] --> B["xbox_MemoryLayoutInit"]
        B --> C["xbox_kernel_bridge_init"]
        C --> D["recomp_lookup(ENTRY_POINT)"]
        D --> E["Execute xbe_entry_point"]
    end

    subgraph "Recompiled Space (gen_*.c)"
        E --> F["RECOMP_ICALL(target_va)"]
    end

    subgraph "Dispatch Logic (recomp_manual.c)"
        F --> G{"recomp_lookup_manual"}
        G -- "Match Found" --> H["Manual Override / Stub"]
        G -- "NULL" --> I{"recomp_lookup (Auto)"}
        I -- "Match Found" --> J["Generated C Function"]
        I -- "NULL" --> K["recomp_icall_fail_log"]
    end
```
Sources: [templates/new-game/src/recomp_manual.c:82-94](), [templates/new-game/src/recomp_manual.c:109-122](), [templates/new-game/src/main.c:148-195]()

---

## Build System Configuration (`CMakeLists.txt`)

The `CMakeLists.txt` file manages the compilation of potentially thousands of generated C files.

### Key Configurations
- **Generated Sources**: The `file(GLOB RECOMP_GEN_SOURCES ...)` command collects all `gen_XXXX.c` files produced by the `tools.recomp` pipeline [templates/new-game/CMakeLists.txt:45]().
- **Large Object Support**: The `/bigobj` flag is required for MSVC because recompiled functions can exceed standard COFF section limits [templates/new-game/CMakeLists.txt:92]().
- **Memory Awareness**: `/LARGEADDRESSAWARE` is enabled to ensure the host process can access the 4GB virtual address range required for Xbox memory mirroring [templates/new-game/CMakeLists.txt:89]().
- **Linking**: The project links against the `xboxrecomp` umbrella target, which includes all six runtime libraries (`xbox_kernel`, `xbox_d3d8`, etc.) [templates/new-game/CMakeLists.txt:68]().

Sources: [templates/new-game/CMakeLists.txt:42-94]()

---

## Iterative Boot Sequence

Porting a game is an iterative process of clearing "boot hurdles."

### 1. CRT Startup
The game begins with C Runtime initialization (e.g., `_mainCRTStartup`).
- **Common Failure**: Access violations during heap initialization.
- **Diagnosis**: Check `veh_handler` output for faulting VAs in the `0x00010000` range [templates/new-game/src/main.c:115-117]().

### 2. Hardware Initialization
The game calls kernel functions to initialize D3D8, DirectSound, and the NV2A GPU.
- **Common Failure**: `[KERNEL] Unimplemented ordinal XXX`.
- **Fix**: Implement the missing ordinal in `src/kernel/` or stub it in `recomp_manual.c` [CONTRIBUTING.md:43-59]().

### 3. Asset Loading and Menus
The game attempts to read files from `D:\` (the DVD drive).
- **Configuration**: Ensure `YOUR_GAME_DIR` is set correctly in `main.c` [templates/new-game/src/main.c:68]().
- **Diagnosis**: Monitor `stderr` for `NtCreateFile` failures.

### 4. Gameplay
The transition to 3D rendering and physics.
- **Common Failure**: GPU MMIO access violations at `0xFD000000`.
- **Fix**: Connect the `xbox_nv2a` library and ensure `nv2a_hook_init` is called [src/README.md:110-112]().

**System Mapping: Natural Language to Code Entities**
| System Concept | Code Entity (Variable/Function) | File Location |
| :--- | :--- | :--- |
| **Virtual Address Delta** | `g_xbox_mem_offset` | [templates/new-game/src/main.c:58]() |
| **Crash Diagnostic** | `veh_handler` | [templates/new-game/src/main.c:91]() |
| **Call Trace** | `g_icall_trace` | [templates/new-game/src/recomp_manual.c:35]() |
| **Kernel Thunking** | `xbox_kernel_bridge_init` | [templates/new-game/src/main.c:194]() |
| **Memory Mapping** | `xbox_MemoryLayoutInit` | [templates/new-game/src/main.c:180]() |

Sources: [templates/new-game/src/main.c:53-59](), [templates/new-game/src/main.c:91-144](), [templates/new-game/src/recomp_manual.c:24-37](), [templates/new-game/src/main.c:178-195]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/formats/kernel-exports.md](docs/formats/kernel-exports.md)
- [docs/formats/xbe.md](docs/formats/xbe.md)
- [docs/technical/d3d8ltcg-device-context.md](docs/technical/d3d8ltcg-device-context.md)
- [docs/technical/indirect-calls.md](docs/technical/indirect-calls.md)
- [docs/technical/memory-layout.md](docs/technical/memory-layout.md)
- [src/d3d/CMakeLists.txt](src/d3d/CMakeLists.txt)
- [src/d3d/d3d8_swizzle.h](src/d3d/d3d8_swizzle.h)
- [src/d3d/d3d8_vsh.c](src/d3d/d3d8_vsh.c)
- [src/d3d/d3d8_vsh.h](src/d3d/d3d8_vsh.h)
- [src/kernel/kernel_bridge.c](src/kernel/kernel_bridge.c)
- [src/kernel/kernel_path.c](src/kernel/kernel_path.c)
- [src/nv2a/CMakeLists.txt](src/nv2a/CMakeLists.txt)
- [src/nv2a/nv2a_core.c](src/nv2a/nv2a_core.c)
- [src/platform/win32_compat.c](src/platform/win32_compat.c)
- [src/platform/xbox_winnt.h](src/platform/xbox_winnt.h)
- [templates/runtime/kernel_stubs.h](templates/runtime/kernel_stubs.h)
- [tools/disasm/__main__.py](tools/disasm/__main__.py)
- [tools/disasm/disasm.py](tools/disasm/disasm.py)
- [tools/recomp/config.py](tools/recomp/config.py)
- [tools/recomp/lifter.py](tools/recomp/lifter.py)
- [tools/recomp/translator.py](tools/recomp/translator.py)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific abbreviations used throughout the `xboxrecomp` project.

## Core Architectural Terms

### Static Recompilation
The process of translating machine code (x86) from an Xbox executable into equivalent C source code at "offline" time. Unlike emulation, which uses a JIT or interpreter at runtime, static recompilation produces a native binary that executes directly on the host CPU [README.md:34-42]().

### Python Toolchain
The suite of tools (located in `tools/`) responsible for the ingestion and translation of the Xbox binary. It consists of five primary stages: Parse, Disassemble, Identify, Lift, and Build [README.md:54-93]().

### Runtime Libraries
A set of six C static libraries (e.g., `xbox_kernel`, `xbox_d3d8`) that provide the necessary environment for recompiled code to run. They replace the Xbox hardware and kernel services by mapping them to host-native APIs like Win32, D3D11, or POSIX [README.md:95-107]().

---

## Toolchain & Translation Concepts

### XBE (Xbox Executable)
The standard executable format for the original Xbox. It contains a header, section headers, and a kernel thunk table [README.md:60-62]().
*   **Code Pointer**: `tools/xbe_parser/` [README.md:67]().

### Linear Sweep vs. Recursive Descent
Two disassembly strategies used by the `Disassembler`. Linear sweep processes every byte in a section sequentially [tools/disasm/disasm.py:113-138](), while recursive descent follows the control flow (jumps and calls) to identify reachable code [tools/disasm/disasm.py:170-184]().

### Function Identification (func_id)
The process of classifying discovered functions into categories like CRT (C Runtime), XDK (Xbox Development Kit), or game-specific code. This often uses signature matching or symbol recovery from Ghidra [README.md:18-20]().
*   **Code Pointer**: `tools/func_id/` [README.md:77]().

### Lifting / Function Translation
The transformation of x86 assembly instructions into C statements. The `FunctionTranslator` orchestrates this by building basic blocks and using the `Lifter` to emit C macros [tools/recomp/translator.py:1-12]().
*   **Code Pointer**: `tools/recomp/translator.py` [tools/recomp/translator.py:93-111]().

### ICALL (Indirect Call)
A mechanism to handle calls where the target address is determined at runtime (e.g., function pointers or vtables). The recompiler emits `RECOMP_ICALL` macros which look up the native function pointer corresponding to an Xbox Virtual Address (VA) [src/kernel/kernel_bridge.c:14-16]().
*   **ICALL_SAFE**: A variant that saves `g_esp` before the call to allow recovery if the target is unknown [tools/recomp/translator.py:22-31]().

---

## Runtime & Memory Concepts

### Xbox VA (Virtual Address)
The 32-bit memory address used by the original Xbox game. In the recompiled environment, these are translated to native 64-bit pointers by adding a global offset, `g_xbox_mem_offset` [src/kernel/kernel_bridge.c:23-25]().

### Mirror Aliasing
A memory management technique where the same physical memory is mapped to multiple virtual addresses. This is used to reproduce Xbox-specific memory behaviors using `CreateFileMapping` or `memfd_create` [README.md:18-19]().

### Register Model
The recompiled code operates on global variables representing x86 registers (e.g., `g_eax`, `g_ecx`, `g_esp`). These are updated by the recompiled instructions to maintain state parity with the original hardware [src/kernel/kernel_bridge.c:34-36]().

### SEH (Structured Exception Handling)
The Windows/Xbox mechanism for handling hardware and software exceptions. Recompiled code uses `g_seh_ebp` to bridge the recompiled stack frame with the host's exception handling logic [src/kernel/kernel_bridge.c:36]().

### System Mapping: Address Space to Code Entities
The following diagram illustrates how Xbox Virtual Addresses are mapped to the recompiled execution environment.

**Address Space Mapping**
```mermaid
graph TD
    subgraph "Xbox VA Space (32-bit)"
        VA_TEXT["0x00012000 (.text)"]
        VA_DATA["0x00110220 (.data)"]
        VA_KERN["0xFE000000 (Kernel Synthetic)"]
    end

    subgraph "Recompiled Entity Space"
        MEM_MACRO["MEM32(addr)"]
        BRIDGE["kernel_bridge.c"]
        OFFSET["g_xbox_mem_offset"]
    end

    VA_TEXT -->|"+ g_xbox_mem_offset"| OFFSET
    VA_DATA -->|"+ g_xbox_mem_offset"| OFFSET
    VA_KERN -->|Dispatched by| BRIDGE
    OFFSET -->|Accessed via| MEM_MACRO
```
**Sources**: [src/kernel/kernel_bridge.c:18-26](), [src/kernel/kernel_bridge.c:45-48](), [tools/recomp/config.py:33-40]()

---

## Kernel & Hardware Emulation

### Kernel Bridge
A shim layer that intercepts calls to Xbox kernel ordinals and routes them to native host implementations. It uses a "Synthetic VA" scheme (starting at `0xFE000000`) to represent kernel functions in the Xbox address space [src/kernel/kernel_bridge.c:1-26]().
*   **Code Pointer**: `src/kernel/kernel_bridge.c` [src/kernel/kernel_bridge.c:12-20]().

### Kernel Data Exports
Specific kernel ordinals that represent data structures rather than functions (e.g., `XboxHardwareInfo`). These are mapped to a dedicated "Kernel Data Area" in Xbox memory [src/kernel/kernel_bridge.c:55-64]().
*   **Code Pointer**: `kernel_data_va_for_ordinal` [src/kernel/kernel_bridge.c:73-94]().

### NV2A
The GPU found in the original Xbox. The project emulates its registers and translates its push-buffer commands into D3D11 or OpenGL calls [README.md:102-105]().

### Swizzling / Unswizzling
Xbox textures often use a Morton-order (Z-order) curve layout for better cache locality. The `xbox_d3d8` library "unswizzles" these into linear row-major layouts for modern GPUs [src/d3d/d3d8_swizzle.h:1-26]().
*   **Code Pointer**: `xbox_unswizzle_rect` [src/d3d/d3d8_swizzle.h:136-172]().

### D3D8LTCG
A Link-Time Code Generation version of the Xbox D3D8 library. It often uses a large static "Device Context" structure (approx. 16KB) instead of standard COM objects [docs/technical/d3d8ltcg-device-context.md:1-15]().

### System Mapping: Hardware Interface to Emulation
The following diagram maps Xbox hardware interaction methods to the corresponding recompiled runtime entities.

**Hardware Interaction Mapping**
```mermaid
graph LR
    subgraph "Xbox Hardware Interface"
        MMIO["MMIO Access (0xFD000000)"]
        PB["Push Buffer (D3D8LTCG)"]
        KTHUNK["Kernel Thunk Table"]
    end

    subgraph "Runtime Implementation"
        NV2A_CORE["nv2a_core.c"]
        D3D_TRANS["d3d8_device.c"]
        K_BRIDGE["kernel_bridge.c"]
    end

    MMIO -->|Intercepted by| NV2A_CORE
    PB -->|Parsed by| D3D_TRANS
    KTHUNK -->|Patched by| K_BRIDGE
```
**Sources**: [README.md:101-105](), [src/kernel/kernel_bridge.c:5-16](), [docs/technical/d3d8ltcg-device-context.md:17-35]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VA** | Virtual Address | 32-bit address in Xbox memory space [src/kernel/kernel_bridge.c:23](). |
| **XDK** | Xbox Development Kit | The official SDK used to build original Xbox games [README.md:19](). |
| **HLE** | High-Level Emulation | Implementing OS functions in host code rather than emulating the CPU [README.md:101](). |
| **MMIO** | Memory-Mapped I/O | Accessing hardware registers via memory addresses [README.md:105](). |
| **PB** | Push Buffer | The command stream sent from the CPU to the NV2A GPU [docs/technical/d3d8ltcg-device-context.md:17](). |
| **VSH** | Vertex Shader | Microcode executed on the GPU to transform vertices [README.md:26](). |
| **FFP** | Fixed-Function Pipeline | The non-programmable part of the graphics pipeline [README.md:21](). |

**Sources**: [README.md:19-105](), [src/kernel/kernel_bridge.c:23](), [docs/technical/d3d8ltcg-device-context.md:17]()