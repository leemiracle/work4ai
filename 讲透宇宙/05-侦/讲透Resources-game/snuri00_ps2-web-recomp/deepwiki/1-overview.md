<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [runtime/include/ps2/system.hpp](runtime/include/ps2/system.hpp)
- [scripts/port.sh](scripts/port.sh)

</details>



`ps2-web-recomp` is an ahead-of-time (AOT) static recompilation framework that translates PlayStation 2 (PS2) Emotion Engine (EE) machine code and Vector Unit (VU) microcode into C++ and WebAssembly. Rather than interpreting the main CPU, the framework executes recompiled game code natively on the host or inside a web browser, while a comprehensive hardware runtime emulates the rest of the console's subsystems (including memory, timers, DMA, vector units, GS graphics via WebGPU, SPU2 audio, and the IOP co-processor) [README.md:1-28]().

```mermaid
graph TD
    ISO["Disc Image (.iso)"] -->|scripts/port.sh| RECOMP["Static Recompiler eerecomp"]
    RECOMP -->|C++ Translation| GEN["Generated Game Unit ps2game"]
    GEN -->|Links to| RT["EE Runtime ps2runtime"]
    RT -->|WebGPU Rendering| GPU["Graphics Synthesizer gpu.cpp"]
    RT -->|Emscripten Build| WEB["Web Frontend ps2web"]
    RT -->|Native Build| RUN["Native Runner ps2run"]

    subcode1["recomp/elf.cpp"]
    subcode2["recomp/codegen.cpp"]
    subcode3["runtime/src/dispatch.cpp"]
    subcode4["runtime/src/gs/gpu/gpu.cpp"]
```
*Figure 1: High-level architecture mapping project phases to core code entities.*

Sources: `[README.md:1-28]`, `[CMakeLists.txt:15-69]`, `[runtime/include/ps2/system.hpp:10-149]()`

---

## 1.1. Getting Started and Porting a Game

Turning a PS2 ISO into a native executable or web build is managed by the porting pipeline script `scripts/port.sh`. The workflow handles disc ingestion via `scripts/disc.py`, application of PCSX2 patch files (`pnach`), automated execution explore rounds to discover unreferenced functions, and compilation for native or browser targets [scripts/port.sh:1-160]().

```mermaid
graph TD
    Start["scripts/port.sh"] --> Stage1["Disc Ingestion scripts/disc.py"]
    Stage1 --> Stage2["Patch Application scripts/pnach.py"]
    Stage2 --> Stage3["Code Translation eerecomp"]
    Stage3 --> Stage4["Headless Explore Runs ps2run"]
    Stage4 --> Stage5["VU Microcode vurecomp"]
    Stage5 --> Stage6["Final Binary Build CMake/Ninja"]

    subcode1["scripts/port.sh:73-116"]
    subcode2["scripts/port.sh:117-147"]
```
*Figure 2: The six-stage porting pipeline and corresponding execution scripts.*

For full details on environment setup, disc extraction, pnach configuration, explore rounds, and build invocation, see [Getting Started and Porting a Game](#1.1).

Sources: `[scripts/port.sh:1-160]()`

---

## 1.2. Build System

The project uses CMake (`CMakeLists.txt`) to configure targets for static recompilers (`eerecomp`, `vurecomp`), runtime libraries (`ps2runtime`, `ps2game`), native execution (`ps2run`), and WebAssembly/Emscripten web applications (`ps2web`) [CMakeLists.txt:1-144](). WGSL shaders for the WebGPU graphics backend are embedded directly into the build via custom command scripts [CMakeLists.txt:74-96]().

| CMake Target | Type | Primary Role / Source Files |
| --- | --- | --- |
| `eerecomp` | Executable | R5900 static recompiler (`recomp/main.cpp`, `recomp/codegen.cpp`) [CMakeLists.txt:15-21]() |
| `vurecomp` | Executable | Vector unit microcode compiler (`recomp/vurecomp.cpp`) [CMakeLists.txt:35-37]() |
| `ps2runtime` | Static Library | EE kernel, GS, IOP subsystem, and hardware runtimes (`runtime/src/`) [CMakeLists.txt:40-69]() |
| `ps2game` | Static Library | Generated C++ output units for the target game (`${PS2_GENERATED}/*.cpp`) [CMakeLists.txt:113-121]() |
| `ps2run` | Executable | Native CLI runner (`host/main.cpp`) [CMakeLists.txt:143-144]() |
| `ps2web` | Executable | Emscripten web runner (`host/web.cpp`) [CMakeLists.txt:127-139]() |

For full details on target definitions, compiler flags, Emscripten setup, and GPU integration options, see [Build System](#1.2).

Sources: `[CMakeLists.txt:1-144]()`

---

