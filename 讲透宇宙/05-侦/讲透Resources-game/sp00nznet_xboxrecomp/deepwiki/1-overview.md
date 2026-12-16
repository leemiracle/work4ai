<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 1 Overview · fetched 2026-11-16 -->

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

