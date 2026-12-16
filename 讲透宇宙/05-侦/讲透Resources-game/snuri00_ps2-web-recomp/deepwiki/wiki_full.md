# Page: Overview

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

# Page: Getting Started and Porting a Game

# Getting Started and Porting a Game

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recomp/snr2.cpp](recomp/snr2.cpp)
- [recomp/snr2.hpp](recomp/snr2.hpp)
- [scripts/build_web.sh](scripts/build_web.sh)
- [scripts/cxx.sh](scripts/cxx.sh)
- [scripts/disc.py](scripts/disc.py)
- [scripts/pnach.py](scripts/pnach.py)
- [scripts/port.sh](scripts/port.sh)
- [scripts/setup.sh](scripts/setup.sh)

</details>



## Purpose and Scope

This document details the initialization, dependency configuration, and porting pipeline used by `ps2-web-recomp` to ingest a PlayStation 2 disc image and produce fully compiled native and web targets. It describes the role of orchestration scripts (`scripts/port.sh`, `scripts/setup.sh`), disc parsing (`scripts/disc.py`), patch handling (`scripts/pnach.py`), binary analysis for relocatable modules (`recomp/snr2.cpp`), and target compilation flows.

Sources: [README.md:1-48](), [scripts/port.sh:1-37]()

---

## Toolchain Setup and Compiler Discovery

Before executing a port, the build environment must be provisioned with a modern C++ compiler supporting `<format>` [scripts/cxx.sh:1-24](), the Emscripten Software Development Kit (EMSDK) for WebAssembly compilation [scripts/setup.sh:9-15](), and `wgpu-native` bindings for the native runner [scripts/setup.sh:17-20]().

The setup process is automated via `scripts/setup.sh`, which performs the following operations:
1. Conditionally checks and clones `emscripten-core/emsdk` into `tools/emsdk`, activating version `6.0.11` [scripts/setup.sh:4-15]().
2. Fetches `wgpu-native` static libraries into `third_party/` if absent [scripts/setup.sh:17-20]().
3. Probes available C++ compilers using `scripts/cxx.sh`, prioritizing user-specified `$CXX`, `clang++` versions, and standard `g++` that successfully compile C++20 `<format>` checks [scripts/cxx.sh:4-24]().
4. Configures a CMake workspace in `build/tools` using the Ninja generator and builds the static recompiler binaries `eerecomp` and `vurecomp` [scripts/setup.sh:22-24]().

Sources: [scripts/setup.sh:1-25](), [scripts/cxx.sh:1-24]()

---

## The Porting Pipeline (`scripts/port.sh`)

The entry point for converting any PS2 game ISO or archive into executable browser and native assets is `scripts/port.sh` [scripts/port.sh:6-36](). The script executes a six-stage pipeline that ingests media, handles binary patches, translates machine code via ahead-of-time (AOT) tooling, executes headless explore rounds to uncover unreached blocks, and compiles output bundles.

```mermaid
graph TD
    A["User Command: port.sh"] --> B["Stage 1: disc"]
    B --> C["Stage 2: executable"]
    C --> D["Stage 3: machine code to C++"]
    D --> E["Stage 4: exploring"]
    E --> F["Stage 5: native build"]
    F --> G["Stage 6: web build"]

    subgraph "Code Entities"
        B:::entity
        C:::entity
        D:::entity
        E:::entity
        F:::entity
        G:::entity
    end

    classDef entity fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: The six-stage porting pipeline mapping high-level build steps to compilation tasks.*

Sources: [scripts/port.sh:73-160](), [scripts/build_web.sh:1-24]()

---

## Stage 1: Disc Ingestion and Module Extraction

In the first stage, `scripts/port.sh` locates or extracts the primary volume descriptor and boot image from the source medium (`.iso`, `.bin`, `.cue`, `.zip`, or `.7z`) [scripts/port.sh:73-90](). 

Disc parsing is handled by `scripts/disc.py`, which implements an ISO 9660 filesystem parser (`Image` and `Layer` classes) [scripts/disc.py:12-85](). It reads `SYSTEM.CNF` to locate the primary ELF executable (`BOOT2`) [scripts/port.sh:84-88]() and scans for relocatable kernel modules (`SNR2`, `xff2`, or `AFS` archives) using magic header signatures [scripts/disc.py:119-138]().

```mermaid
graph TD
    ISO["Disc Image Source"] -->|"scripts/disc.py"| Img["class Image"]
    Img -->|"walk()"| Files["File Extractor"]
    Files -->|"read_at()"| Headers{"Header Check"}
    Headers -->|"SNR2"| Mod1["SNR2 Module"]
    Headers -->|"xff2"| Mod2["XFF Module"]
    Headers -->|"AFS\0"| Mod3["AFS Archive"]

    subgraph "Code Entities"
        Img:::entity
        Files:::entity
        Headers:::entity
        Mod1:::entity
        Mod2:::entity
        Mod3:::entity
    end

    classDef entity fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Disc ingestion and module extraction workflow through `scripts/disc.py`.*

Relocatable modules are processed by `recomp/snr2.cpp`, which parses symbol tables, section relocations, and jump seed addresses into `Snr2Module` structures [recomp/snr2.cpp:48-118]() to feed into the recompiler `eerecomp`.

Sources: [scripts/port.sh:73-90](), [scripts/disc.py:12-138](), [recomp/snr2.cpp:48-118](), [recomp/snr2.hpp:23-33]()

---

## Stage 2 and 3: Executable Preparation and Static Translation

Once the main ELF executable is extracted, it undergoes patching and static analysis preparation:
1. **Game-Specific Core Extractors**: For specialized titles (e.g., Gran Turismo 3/4), auxiliary core binaries are extracted and repacked via helper scripts like `scripts/gt4_core.py` [scripts/port.sh:98-104]().
2. **PCSX2 Patch Files (`.pnach`)**: If patch arguments are supplied, `scripts/pnach.py` computes the ELF CRC [scripts/pnach.py:11-15](), parses patch files with optional section scoping (`--pnach-section`) [scripts/pnach.py:60-103](), applies raw memory overrides directly to the ELF program headers, and generates caves for out-of-bounds patch segments [scripts/pnach.py:110-148]().
3. **Code Windows & Overlays**: The script queries `scripts/windows.py` to identify dynamic overlays and code areas rewritten during runtime loaders [scripts/port.sh:117-126]().
4. **Translation**: `tools/eerecomp` is invoked with the executable, entry points (`games/<name>/entries.txt`), modules, and overlay configurations, emitting translated C++ units into the designated generated directory [scripts/port.sh:133-138]().

Sources: [scripts/port.sh:93-138](), [scripts/pnach.py:1-151]()

---

## Stage 4 and Target Compilation (Native and Web)

Stages 4 through 6 execute run validation, native compilation, and web target generation:
* **Exploring (Stage 4)**: The native runner `ps2run` is executed in a headless harness for a configured duration (`--frames N`, default `3600`) with simulated inputs (`--press`) [scripts/port.sh:41-61, 149-160](). This discovers unreached indirect branch targets and records vector unit programs executed during gameplay, appending them to `entries.txt` for subsequent translation passes.
* **Native Build (Stage 5)**: CMake configures a Release build using Ninja, linking against `ps2runtime` and `wgpu-native` [scripts/port.sh:139-147](). Target game flags (such as `--quick` for `-O1` optimization) can be passed to accelerate iteration [scripts/port.sh:23-25, 49]().
* **Web Build (Stage 6)**: Handled via `scripts/build_web.sh`, which invokes `emcmake` to compile the recompiled game and the runtime into Emscripten WebAssembly targets (`ps2web.wasm`, `ps2web.js`), compresses artifacts using `gzip -kf9`, and outputs instructions for serving via `scripts/serve.py` [scripts/build_web.sh:1-24]().

Sources: [scripts/port.sh:41-61, 139-160](), [scripts/build_web.sh:1-24]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/embed.cmake](cmake/embed.cmake)
- [scripts/build_web.sh](scripts/build_web.sh)
- [scripts/fetch_wgpu.sh](scripts/fetch_wgpu.sh)

</details>



## Purpose and Scope

The `ps2-web-recomp` build system is structured around CMake (version 3.20 or newer) [CMakeLists.txt:1-2]() and targets C++20 [CMakeLists.txt:4-5](). It handles ahead-of-time (AOT) toolchain compilation, core runtime libraries, graphics backends (`wgpu-native` and Emscripten WebGPU), WGSL shader embedding, and game-specific translation units for both native (`ps2run`) and browser (`ps2web`) targets.

Sources: [CMakeLists.txt:1-6]()

---

## CMake Targets and Core Architecture

The build script defines multiple modular targets depending on whether it is building for native execution or compiling to WebAssembly via Emscripten.

*   `eerecomp`: Ahead-of-time recompiler for Emotion Engine (R5900) ELF binaries [CMakeLists.txt:15-21]().
*   `vurecomp`: Recompiler for Vector Unit microcode [CMakeLists.txt:35]().
*   `ps2runtime`: Static library containing core emulation subsystems, including EE runtime, IOP, GS, SIF, and IOP kernel/modules [CMakeLists.txt:40-69]().
*   `ps2game`: Static library compiled from game-specific generated C++ units located in `PS2_GENERATED` [CMakeLists.txt:113-118]().
*   `ps2run`: Native host runner executable combining `ps2game` and `ps2runtime` [CMakeLists.txt:143-144]().
*   `ps2web`: Emscripten-based WebAssembly runner target producing `ps2web.html` [CMakeLists.txt:127-140]().

```mermaid
graph TD
    sub5["CMake Build System"]
    sub5 --> targetEERecomp["eerecomp"]
    sub5 --> targetVURecomp["vurecomp"]
    sub5 --> targetRuntime["ps2runtime"]
    targetRuntime --> targetGame["ps2game"]
    targetGame --> targetNative["ps2run"]
    targetGame --> targetWeb["ps2web"]
    
    sub5 -.-> subScript["scripts/build_web.sh"]
    subScript --> targetWeb
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: CMake target dependencies bridging system architectures.*

Sources: [CMakeLists.txt:15-69](), [CMakeLists.txt:113-144](), [scripts/build_web.sh:1-24]()

---

## WGSL Shader Embedding

Graphics pipelines utilize WebGPU shading language (`.wgsl`) files for rendering and display blitting. Instead of loading shader source files dynamically at runtime, the build system embeds them directly into C++ object files using a custom CMake script (`cmake/embed.cmake`) [CMakeLists.txt:76-83]().

The embedding script reads a source WGSL file and outputs a C++ compilation unit containing a raw character array [cmake/embed.cmake:1-2]():

```cpp
// Generated by cmake/embed.cmake pattern
extern const char kGsShader[];
const char kGsShader[] = R"WGSL(...)WGSL";
```

In `CMakeLists.txt`, custom commands generate `${PS2_GS_WGSL}` from `runtime/src/gs/gpu/gs.wgsl` into `kGsShader`, and `${PS2_BLIT_WGSL}` from `runtime/src/gs/gpu/blit.wgsl` into `kBlitShader` [CMakeLists.txt:76-83](). These embedded sources are linked directly into `ps2runtime` when `PS2_GPU` is enabled [CMakeLists.txt:84-85]().

Sources: [CMakeLists.txt:74-96](), [cmake/embed.cmake:1-2]()

---

## Emscripten and Web Configuration

When `EMSCRIPTEN` is active, the build system configures compiler and linker flags for WebAssembly execution, enabling SIMD, tail-call optimization, exception handling, and threading [CMakeLists.txt:9-12]().

```mermaid
graph TD
    sub6["Web Build Pipeline"]
    sub6 --> script["scripts/build_web.sh"]
    script --> emcmake["emcmake cmake"]
    emcmake --> ninja["ninja -c ps2web"]
    ninja --> ps2web["ps2web.html/wasm"]
    ps2web --> gzip["gzip compression"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Web target generation flow.*

The `ps2web` target configures critical Emscripten linker arguments [CMakeLists.txt:127-140]():
*   `-sJSPI`: JavaScript Promise Integration for asynchronous yields.
*   `-sALLOW_MEMORY_GROWTH=1` and `-sINITIAL_MEMORY=268435456`: Memory allocation bounds.
*   `-sPTHREAD_POOL_SIZE=2`: Worker thread pool for multi-threaded emulation.
*   `-lidbfs.js`: Persistent IDBFS storage for memory cards.
*   `--shell-file ${CMAKE_SOURCE_DIR}/web/shell.html`: Custom HTML frontend wrapper [CMakeLists.txt:138]().
*   Preloaded files via `--preload-file`: Preloads `core.elf`, `boot.txt`, and `patches.txt` into the virtual file system rooted under `/game/` [CMakeLists.txt:126-138]().
*   Exported functions include `_main`, `_ps2web_pad`, `_ps2web_gpu_ms`, and audio/frame ring buffer handles [CMakeLists.txt:136]().

Sources: [CMakeLists.txt:9-12](), [CMakeLists.txt:123-140](), [scripts/build_web.sh:1-24]()

---

## wgpu-native and Native Graphics Configuration

For native builds, rendering relies on `wgpu-native`. The build script checks for `PS2_WGPU_DIR` (defaulting to `third_party/wgpu-native`) [CMakeLists.txt:74]() or downloads a release via `scripts/fetch_wgpu.sh` [scripts/fetch_wgpu.sh:1-10]().

When compiling `ps2runtime` with GPU support on native platforms:
*   Includes directories from `${PS2_WGPU_DIR}/include` [CMakeLists.txt:90]().
*   Links static library `${PS2_WGPU_DIR}/lib/libwgpu_native.a` alongside `dl`, `pthread`, and `m` [CMakeLists.txt:91]().
*   On Apple platforms, links required system frameworks (`Metal`, `QuartzCore`, `Foundation`, `CoreFoundation`, `IOKit`, `IOSurface`) and `objc` [CMakeLists.txt:92-94]().

Sources: [CMakeLists.txt:74-96](), [scripts/fetch_wgpu.sh:1-10]()

---

## Testing Infrastructure

When `PS2_BUILD_TESTS` is enabled on native non-Emscripten builds, CMake enables testing capabilities and configures synthetic unit test executables [CMakeLists.txt:98-106]():
*   `sif_scratchpad_test`
*   `kernel_exit_delete_thread_test`
*   `gt3_initialization_test`
*   `gt3_state_test`

Each test target links against `ps2runtime` [CMakeLists.txt:104](). Additionally, Python-based test suites such as `gt3_core_test.py` are registered if Python 3 interpreter is present [CMakeLists.txt:107-110]().

Sources: [CMakeLists.txt:98-111]()

---

# Page: Static Recompiler (eerecomp / vurecomp)

# Static Recompiler (eerecomp / vurecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recomp/codegen.cpp](recomp/codegen.cpp)
- [recomp/main.cpp](recomp/main.cpp)

</details>



The static recompiler subsystem (`eerecomp` and `vurecomp`) provides ahead-of-time translation of PlayStation 2 Emotion Engine (EE) R5900 machine code and Vector Unit (VU) microcode into high-performance C++ source files. These generated modules are compiled alongside the runtime engine (`ps2runtime`) to execute game logic natively or within WebAssembly targets without runtime dynamic recompilation overhead.

```mermaid
graph TD
    Input["ELF and Overlays recomp/main.cpp"] --> Parser["ELF Parser recomp/elf.cpp"]
    Parser --> Analysis["Program Analysis recomp/main.cpp"]
    Analysis --> Codegen["Code Generation recomp/codegen.cpp"]
    Codegen --> Output["Generated C++ Units & generated.hpp"]
    
    subclassDef default stroke:#000,stroke-width:1px;
```
Sources: `recomp/main.cpp:1-159`, `recomp/codegen.cpp:75-174`

---

## ELF Loading and Program Analysis

The recompiler begins by consuming PlayStation 2 ELF binaries, parsing section headers, segment tables, and symbol information. Through analysis passes implemented in `recomp/main.cpp` and related modules, the tool discovers valid instruction entry points, analyzes control-flow graphs, handles tail calls, and identifies code windows or runtime-swapped overlays. 

Dynamic jump targets and external references are cataloged so that indirect branches can be properly dispatched against compiled unit tables. Game-specific packaging scripts and overlay readers unpack binary segments into structured memory images before translation.

For details, see [ELF Loading and Program Analysis](#2.1).

Sources: `recomp/main.cpp:23-159`

---

## R5900 Code Generation

Once program regions and entry points are validated, the translation tooling invokes the `Generator` class defined in `recomp/codegen.cpp`. The code generator partitions the executable space into fixed-size units using the `Layout` helper, decoding R5900 instructions into equivalent C++ expressions.

```mermaid
graph TD
    LayoutObj["Layout Class recomp/codegen.cpp:40"] --> Gen["Generator Run recomp/codegen.cpp:75"]
    Gen --> AddEntries["add_required_entries recomp/codegen.cpp:136"]
    Gen --> AssignIDs["assign_ids recomp/codegen.cpp:152"]
    Gen --> WriteUnit["write_unit recomp/codegen.cpp:174"]
    WriteUnit --> OutRows["UnitRow Output recomp/codegen.cpp:88"]
```
Sources: `recomp/codegen.cpp:40-174`

The generator manages register mappings, immediate offsets, branch targets, and memory re-basing for relocatable modules. It outputs partitioned C++ translation units and exports a clean runtime contract via `generated.hpp`.

For details, see [R5900 Code Generation](#2.2).

Sources: `recomp/codegen.cpp:1-174`

---

## VU Microcode Recompilation

Vector Unit (`vurecomp`) microcode translation targets the VLIW (Very Long Instruction Word) architecture of VU0 and VU1. The pipeline decodes parallel upper (arithmetic) and lower (branch/load/store) instructions, tracks flag liveness across microcode instructions via `FlagPipe`, and emits optimized SIMD C++ code leveraging the `vu_ops` intrinsic library.

For details, see [VU Microcode Recompilation](#2.3).

Sources: `recomp/main.cpp:1-40`

---

# Page: ELF Loading and Program Analysis

# ELF Loading and Program Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recomp/analysis.cpp](recomp/analysis.cpp)
- [recomp/analysis.hpp](recomp/analysis.hpp)
- [recomp/elf.cpp](recomp/elf.cpp)
- [recomp/elf.hpp](recomp/elf.hpp)
- [scripts/dump_core.py](scripts/dump_core.py)
- [scripts/seed_pointers.py](scripts/seed_pointers.py)
- [scripts/seed_windows.py](scripts/seed_windows.py)
- [scripts/split_windows.py](scripts/split_windows.py)
- [scripts/windows.py](scripts/windows.py)
- [tests/elf_bss.py](tests/elf_bss.py)

</details>



The purpose of this subsystem is to ingest PlayStation 2 (EE) ELF binaries and code overlays, parse segment headers, discover control flow paths, identify function boundaries, and analyze runtime code windows. It bridges raw binary representations of MIPS R5900 code into structured block layouts ready for static recompilation.

---

## 1. ELF Parsing and Image Abstraction

The recompiler begins by reading 32-bit little-endian ELF files via the `Image::load` method [recomp/elf.cpp:22-73] and representing them through the `Image` and `Segment` abstractions defined in `recomp/elf.hpp` [recomp/elf.hpp:12-39]. 

During loading, `Image::load` verifies the ELF magic bytes (`\x7fELF\x01\x01`) [recomp/elf.cpp:26], extracts the program entry point [recomp/elf.cpp:30], and loops through program headers (`PT_LOAD` segments) [recomp/elf.cpp:36-50]. Segments with no file contents (`filesz == 0`) and executable flags are identified as code windows rather than static text sections [recomp/elf.cpp:43-46]. Section headers are scanned for `.text` bounds [recomp/elf.cpp:53-61] and symbol table maps (`SHT_SYMTAB`) [recomp/elf.cpp:62-71]. 

The `Image::executable` method ensures that zero-filled uninitialized memory (such as BSS or unpopulated overlay windows) is not incorrectly marked as executable code prior to runtime loading [recomp/elf.cpp:107-114, tests/elf_bss.py:23-24].

```mermaid
graph TD
    A["ELFFile"] -->|"Image::load(path)"| B["Image"]
    B -->|"Segments Parsing"| C["Segment"]
    B -->|"Symbol Extraction"| D["symbols_ map"]
    B -->|"Text Section"| E["text_ pair"]
    C -->|"Check executable flag"| F["Image::executable(address)"]
    C -->|"Query memory word"| G["Image::word(address)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Natural Language to Code Entity Mapping for ELF Ingestion.*

Sources: `recomp/elf.cpp:22-114`, `recomp/elf.hpp:12-39`

---

## 2. Control Flow and Function Analysis

Once an `Image` is loaded, control flow analysis determines which memory regions contain valid MIPS R5900 instructions versus padding or embedded data. This is coordinated by the `analyse` function [recomp/analysis.hpp:29-30] utilizing the `Explorer` class [recomp/analysis.cpp:12-117].

The analysis tracks program metadata in the `Program` struct, which maintains base/end addresses, a code bitmap vector (`code`), discovered function entry points (`functions`), general instruction entries (`entries`), and rejected instructions (`rejected`) [recomp/analysis.hpp:12-25].

The `Explorer` class drives recursive control-flow graph traversal:
- **`valid_target`**: Validates that addresses are 32-bit aligned, fall within the valid program memory range, and point to executable sections [recomp/analysis.cpp:16-18].
- **`strong`**: Registers explicit function boundaries or jump destinations and enqueues undiscovered code blocks [recomp/analysis.cpp:20-25].
- **`walk`**: Sequentially decodes instructions using `decode()` [recomp/analysis.cpp:74], marking instructions in `p_.code` [recomp/analysis.cpp:112], and branching based on instruction flow types (`Flow::Branch`, `Flow::Jump`, `Flow::Call`, etc.) [recomp/analysis.cpp:82-101].
- **`tentative`**: Performs bounded speculative execution traces (up to `kTentativeLimit` instructions) to verify jump targets or external overlay linkages without permanently marking invalid speculative paths [recomp/analysis.cpp:10-69].

Address constants, jump tables, and computed branches are detected via constant-propagation helpers like `address_constants` [recomp/analysis.cpp:119-139] and `computed_branches` [recomp/analysis.cpp:164].

Sources: `recomp/analysis.cpp:1-167`, `recomp/analysis.hpp:1-32`

---

## 3. Code Windows, Overlays, and Dynamic Code

PlayStation 2 games frequently stream code overlays or unpack code into memory windows dynamically at runtime. The recompiler manages these dynamic segments through out-of-band tooling and metadata scripts (`scripts/windows.py`, `scripts/seed_windows.py`, `scripts/seed_pointers.py`) [scripts/windows.py:2-30, scripts/seed_windows.py:2-26, scripts/seed_pointers.py:9-17].

- **`windows.py`**: Identifies zero-content executable program headers (`code windows`) from an ELF, scans RAM dumps (`PS2_DUMP`), and hashes captured overlays using CRC32 to associate distinct executable states [scripts/windows.py:38-88].
- **`seed_windows.py`**: Automatically discovers function entry points within raw binary overlay blobs by looking for standard MIPS function prologues (`addiu sp, sp, -N`) following `jr ra` or branch instructions [scripts/seed_windows.py:37-66].
- **`seed_pointers.py`**: Scans runtime RAM dumps for aligned memory addresses pointing into code windows, injecting them as analysis entry points (`misses`) to handle mid-function indirect jumps (e.g., script interpreters) [scripts/seed_pointers.py:9-48].

```mermaid
graph TD
    A["RawRAMDump"] -->|"scripts/windows.py"| B["CodeWindowOverlays"]
    B -->|"scripts/seed_windows.py"| C["FunctionPrologueDetector"]
    B -->|"scripts/seed_pointers.py"| D["PointerScanners"]
    C --> E["entries.txt"]
    D --> F["misses.txt"]
    E --> G["Program Analysis Pass"]
    F --> G

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Natural Language to Code Entity Mapping for Code Window and Overlay Ingestion.*

Sources: `scripts/windows.py:38-112`, `scripts/seed_windows.py:37-66`, `scripts/seed_pointers.py:32-48`, `scripts/split_windows.py:26-32`

---

# Page: R5900 Code Generation

# R5900 Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/templates.md](docs/templates.md)
- [recomp/codegen.cpp](recomp/codegen.cpp)
- [recomp/codegen.hpp](recomp/codegen.hpp)
- [recomp/main.cpp](recomp/main.cpp)
- [recomp/mgs_stages.cpp](recomp/mgs_stages.cpp)
- [recomp/r5900.cpp](recomp/r5900.cpp)
- [recomp/r5900.hpp](recomp/r5900.hpp)
- [recomp/templates.cpp](recomp/templates.cpp)
- [runtime/include/ps2/generated.hpp](runtime/include/ps2/generated.hpp)
- [scripts/mgs_templates.sh](scripts/mgs_templates.sh)

</details>



## Purpose and Scope
This page details the static recompilation pipeline for Emotion Engine (R5900) machine code within `ps2-web-recomp`. It covers instruction decoding (`recomp/r5900.hpp` and `recomp/r5900.cpp`), block layout and C++ code generation (`recomp/codegen.cpp` and `recomp/codegen.hpp`), position-independent code templates (`recomp/templates.cpp`), and the runtime contract binding generated code to the execution environment (`runtime/include/ps2/generated.hpp`).

Sources: `recomp/codegen.cpp`, `recomp/codegen.hpp`, `recomp/r5900.hpp`, `recomp/r5900.cpp`, `recomp/templates.cpp`, `runtime/include/ps2/generated.hpp`

---

## 1. R5900 Instruction Decoding and Representation

The recompiler parses 32-bit Emotion Engine instructions into structured `Insn` objects via `recomp/r5900.hpp` and `recomp/r5900.cpp`. The core data structure is the `Insn` struct, which extracts register indices, immediate values, and jump/branch targets.

```
+-------------------------------------------------------------+
|               Natural Language / System Concept             |
|  Instruction Decoding (R5900 Bitfields & Opcode Tables)       |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                   Code Entity Space                         |
|  - recomp/r5900.hpp: Struct `Insn` (lines 55-76)            |
|  - recomp/r5900.hpp: Enum `Op` (lines 48-53)                |
|  - recomp/r5900.cpp: Function `decode()` (lines 120-255)      |
|  - recomp/r5900.cpp: Arrays `kPrimary`, `kSpecial` (lines 12-32)|
+-------------------------------------------------------------+
```

### Key Structures and Functions
- `recomp::Op`: An enumeration of all supported R5900, MMI, COP0, COP1, and VU instructions defined in `recomp/r5900.hpp:48-53`.
- `recomp::Insn`: Extracts fields such as `rs()`, `rt()`, `rd()`, `simm()`, `uimm()`, `jump_target()`, and `branch_target()` from raw 32-bit instruction words (`recomp/r5900.hpp:55-76`).
- `recomp::decode(std::uint32_t word, std::uint32_t pc)`: Decodes an instruction word by indexing primary opcode tables (`kPrimary`, `kSpecial`, `kMmi`, etc.) defined in `recomp/r5900.cpp:12-161`.

Sources: `recomp/r5900.hpp`, `recomp/r5900.cpp`

---

## 2. Generated Block Layout and Code Generation

The recompiler organizes address spaces into fixed-size units using the `Layout` class and emits C++ translation units via the `Generator` class in `recomp/codegen.cpp`.

```
+-------------------------------------------------------------+
|               Natural Language / System Concept             |
|       Block Layout, Unit Division, and C++ Emission         |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                   Code Entity Space                         |
|  - recomp/codegen.cpp: Class `Layout` (lines 40-57)         |
|  - recomp/codegen.cpp: Class `Generator` (lines 75-91)      |
|  - recomp/codegen.cpp: Function `Generator::run()` (lines 81-91)|
|  - recomp/codegen.hpp: Struct `CodegenOptions` (lines 15-19)  |
+-------------------------------------------------------------+
```

### Layout Calculation
The `Layout` class divides the target memory space into units based on `unit_bits` (defaulting to 14 bits, i.e., 16 KB chunks) (`recomp/codegen.cpp:40-57`). 
- `size()`: Returns `1u << bits_` (`recomp/codegen.cpp:47`).
- `unit_of(std::uint32_t a)`: Computes which unit an address `a` belongs to (`recomp/codegen.cpp:50`).

### Generator Pipeline
The `Generator` class (`recomp/codegen.cpp:75-91`) executes the following stages:
1. `add_required_entries()`: Scans the instruction stream for branches, jumps, and module boundaries, adding entry points (`recomp/codegen.cpp:136-150`).
2. `assign_ids()`: Maps entry addresses to sequential 16-bit IDs within their respective units (`recomp/codegen.cpp:152-163`).
3. `write_unit()`: Emits C++ source code for each active unit, translating R5900 instructions into equivalent C++ runtime function calls and state modifications (`recomp/codegen.cpp:174-877`).

Sources: `recomp/codegen.cpp`, `recomp/codegen.hpp`

---

## 3. Runtime Contract and Generated Header

Generated translation units interface with the core execution engine through the contract specified in `runtime/include/ps2/generated.hpp`.

```
+-------------------------------------------------------------+
|               Natural Language / System Concept             |
|        Runtime Contract, Module Info, and Accessors         |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                   Code Entity Space                         |
|  - runtime/include/ps2/generated.hpp: `UnitInfo` (lines 17-22)|
|  - runtime/include/ps2/generated.hpp: `ModuleInfo` (lines 24-40)|
|  - runtime/include/ps2/generated.hpp: Register helpers `w()`, `d()`|
|  - runtime/include/ps2/generated.hpp: `dispatch()` (line 69)  |
+-------------------------------------------------------------+
```

### Key Data Structures and Functions
- `ps2::UnitFn`: Function pointer signature for recompiled blocks: `void (*)(Cpu &c, std::uint32_t entry, std::uint32_t depth)` (`runtime/include/ps2/generated.hpp:13`).
- `ps2::UnitInfo`: Associates a memory range (`base`, `size`) with its compiled function pointer and entry table (`runtime/include/ps2/generated.hpp:17-22`).
- `ps2::ModuleInfo`: Metadata structure describing relocatable or fixed-base modules, checks, and unit counts (`runtime/include/ps2/generated.hpp:24-40`).
- Register access helpers (`w`, `d`, `sd`, `reg`, `f`) map guest CPU general-purpose and floating-point registers to host variables (`recomp/codegen.cpp:24-30`).

Sources: `runtime/include/ps2/generated.hpp`, `recomp/codegen.cpp`

---

## 4. Position-Independent Code Templates

For games that load identical code blocks into varying memory locations across stages (such as *Metal Gear Solid 3*), `ps2-web-recomp` employs position-independent templates (`recomp/templates.cpp` and `docs/templates.md`).

### Template Mechanism
1. **Masking**: Address fields (such as `j`/`jal` targets and immediates for `lui`, `addiu`, loads/stores) are masked out when hashing code blocks so that structurally identical modules match regardless of absolute relocation addresses (`recomp/templates.cpp:40-45`).
2. **Piece Extraction**: Code images are sliced into pieces ending after `jr ra` and its delay slot (`recomp/templates.cpp:86-91`).
3. **Runtime Lookup**: At runtime, if dispatch encounters an untranslated PC within a template area, it hashes the surrounding masked instruction words, matches them against registered template pieces, and executes the compiled template instance (`docs/templates.md:48-57`).

Sources: `recomp/templates.cpp`, `docs/templates.md`, `runtime/include/ps2/generated.hpp`

---

# Page: VU Microcode Recompilation

# VU Microcode Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recomp/vurecomp.cpp](recomp/vurecomp.cpp)
- [runtime/include/ps2/vu_ops.hpp](runtime/include/ps2/vu_ops.hpp)
- [runtime/src/vu_micro.hpp](runtime/src/vu_micro.hpp)
- [scripts/test_vu_codegen.py](scripts/test_vu_codegen.py)

</details>



## Purpose and Scope
Section 2.3 covers the ahead-of-time (AOT) static recompilation of PlayStation 2 Vector Unit (VU0/VU1) microcode via the `vurecomp` tool. It details the translation pipeline turning raw 64-bit Very Long Instruction Word (VLIW) instructions—combining simultaneous upper vector floating-point operations and lower integer/branch operations—into optimized SIMD C++ source code. Furthermore, it examines flag liveness analysis, the `FlagPipe` hardware runtime hazard model, and the `vu_ops` intrinsic library (`runtime/include/ps2/vu_ops.hpp`) that implements VU vector arithmetic, data loading, and branching semantics.

Sources: `recomp/vurecomp.cpp:1-26`, `runtime/include/ps2/vu_ops.hpp:1-30`, `scripts/test_vu_codegen.py:1-20`

---

## 1. The `vurecomp` Pipeline and Program Discovery
The static recompiler ingests raw VU microcode binaries, discovers program boundaries and control-flow graphs, and translates basic blocks into static C++ functions conforming to `ProgramFn` signatures (`runtime/include/ps2/vu_ops.hpp`). Program discovery uses `ps2::vu::reachable` to traverse conditional branches, jumps, and subroutine calls starting from entry point addresses.

Diagram: VU Microcode Discovery Pipeline (`vurecomp` to `vu_ops`)
```mermaid
graph TD
    A["RawBinaryCode"] -->|reachable| B["parse_reachable_blocks"]
    B -->|decode| C["upper_and_lower_instructions"]
    C -->|analyze_flags| D["FlagPipe_Liveness"]
    D -->|emit_cpp| E["generated_simd_function"]
    
    subgraph "Code Entity Space"
        B --> F["ps2::vu::reachable()"]
        C --> G["upper()"]
        D --> H["FlagPipe"]
        E --> I["ps2::vu::ProgramFn"]
    end
```

Sources: `recomp/vurecomp.cpp:1-50`, `runtime/include/ps2/vu_ops.hpp:59-87`, `scripts/test_vu_codegen.py:22-35`

---

## 2. VLIW Upper and Lower Decoding
VU microcode instructions are encoded as 64-bit VLIW pairs. Each 64-bit word comprises a 32-bit lower instruction (handling integer scalar operations on `vi[16]`, branches, and loads/stores) and a 32-bit upper instruction (handling vector float arithmetic on `vf[32]` and the accumulator `acc`).

The `vurecomp` tool decodes the upper instruction via `upper()` (`recomp/vurecomp.cpp:65-142`) and evaluates instruction dependencies using `vf_use()` (`runtime/include/ps2/vu_ops.hpp:109-146`). Major opcodes for the lower unit are checked using `lower_major()` and helper predicates like `is_branch()` and `branch_target()` (`runtime/include/ps2/vu_ops.hpp:31-58`).

Diagram: VLIW Instruction Dispatch (`upper` and lower decoders)
```mermaid
graph LR
    A["VLIW_64bit_Word"] -->|split| B["Lower_32bit"]
    A -->|split| C["Upper_32bit"]
    B -->|lower_major| D["Integer_VI_or_Branch"]
    C -->|upper_funct| E["Vector_Pipeline_vf_acc"]
    
    subgraph "Code Entity Space"
        B --> F["ps2::vu::lower_major()"]
        C --> G["upper()"]
        D --> H["branch_target()"]
        E --> I["vf_use()"]
    end
```

Sources: `recomp/vurecomp.cpp:65-142`, `runtime/include/ps2/vu_ops.hpp:31-165`, `scripts/test_vu_codegen.py:35-75`

---

## 3. Flag Liveness and the `FlagPipe` Runtime Mechanism
Vector units maintain sticky status flags, MAC flags, and clip flags that interact with pipeline execution and branching. Because real hardware exhibits cycle latency between flag updates and subsequent reads (such as branch evaluations or `FCGET`/`MFIR` transfers), `vurecomp` conducts liveness analysis during code generation.

If analysis proves that generated flags are dead (never read prior to overwrite), flag-setting behaviors and intermediate stall insertions are omitted. For live flags, the runtime relies on `FlagPipe`, tracking cycle timestamps, stalls, and clip registers (`scripts/test_vu_codegen.py:98-102`).

Sources: `recomp/vurecomp.cpp:65-151`, `scripts/test_vu_codegen.py:41-65`, `runtime/include/ps2/vu_ops.hpp:90-107`

---

## 4. Generated SIMD C++ Code and the `vu_ops` Library
The recompiler emits C++ functions that operate on register structures (`Vu0Regs`) and memory buffers using custom SIMD vector types (`v4u`, `v4f`) and inline helpers defined in `runtime/include/ps2/vu_ops.hpp`. 

Vector operations map directly to optimized arithmetic intrinsics while maintaining strict adherence to PS2 floating-point behaviors, clipping logic (`clip_value`), and branching delay slots (`branch_in_delay_slot`).

Sources: `recomp/vurecomp.cpp:40-64`, `runtime/include/ps2/vu_ops.hpp:1-165`, `scripts/test_vu_codegen.py:75-103`

---

# Page: Emotion Engine Runtime

# Emotion Engine Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/ps2/system.hpp](runtime/include/ps2/system.hpp)
- [runtime/src/system.cpp](runtime/src/system.cpp)

</details>



The Emotion Engine (EE) runtime is the central execution environment of `ps2-web-recomp`. It coordinates R5900 CPU instruction dispatch, time-sliced cycle budgeting, an even-driven scheduler, thread management, hardware registers, DMA transfers, vector units, and system memory. The runtime provides both ahead-of-time (AOT) compiled block dispatch and an interpreter fallback to ensure correct execution of PlayStation 2 binaries.

This is a parent page providing a high-level overview of the EE runtime architecture. Detailed technical mechanisms are documented in the child pages linked below.

```mermaid
graph TD
    subgraph "EE Runtime Architecture"
        A["ps2::boot / ps2::run" --> B["ps2::Cpu g_cpu"]]
        B --> C["Event Scheduler"]
        C --> D["ps2::Options g_options"]
        C --> E["HW & Kernel Subsystem"]
        B --> F["Recompiled Block Dispatch / Interpreter"]
        F --> G["DMAC, VIF, and GIF Controllers"]
        G --> H["Vector Units VU0 / VU1"]
    end
```
Sources: [runtime/src/system.cpp:1-188](), [runtime/include/ps2/system.hpp:1-149]()

## Child Pages

- **3.1 System Loop, Scheduling and Save States** — `ps2::run` / `ps2::boot` execution loops, cycle budgeting via `set_budget`, the event scheduler, VBLANK/HBLANK timing, ELF loading, and machine state serialization.
- **3.2 EE Kernel and Hardware Registers** — Kernel primitives (threads, semaphores, syscalls, alarms), INTC/DMAC interrupts, hardware timers, and memory-mapped I/O (MMIO).
- **3.3 CPU Execution: Dispatch, Interpreter, COP** — Block dispatch mechanisms for recompiled code, interpreter fallbacks, COP0/COP1/MMI coprocessor helpers, `Cpu` register states, and the memory map.
- **3.4 DMAC, VIF and GIF Transfers** — DMA controller channels, VIF unpacking into VU instruction/data memory, and GIF packet parsing into Graphics Synthesizer registers.
- **3.5 Vector Units at Runtime** — VU0/VU1 microcode interpretation, native/web JIT paths, microprogram registration, and the dedicated VU thread worker.

---

## 3.1 System Loop, Scheduling and Save States

The core system loop controls the execution lifecycle from initialization to frame presentation. Bootstrapping is managed by `ps2::boot()` and execution cycles proceed through `ps2::run()` [runtime/src/system.cpp:1-188](). The runtime uses slice-based cycle budgeting (`kMaxSlice`), where the R5900 CPU executes up to a specified cycle budget before yielding to check pending events, handle synchronization with the IOP subsystem, or process VBLANK boundaries.

Events such as VBLANK, HBLANK, and timer expirations are managed by an internal priority queue (`g_events`) evaluated via `run_due_events()` and scheduled using `schedule()` [runtime/include/ps2/system.hpp:83](). The system also supports full machine state serialization (`save_state`, `load_state`) for quick saves, checkpointing, and testing.

For details, see [System Loop, Scheduling and Save States](#3.1).

```mermaid
graph TD
    subgraph "System Loop and Scheduler Code Entities"
        A[ps2::boot] --> B[ps2::run]
        B --> C[ps2::refill]
        C --> D[ps2::run_due_events]
        D --> E[ps2::vblank]
        E --> F[hw::vblank_start]
        E --> G[kernel::on_vblank_start]
    end
```
Sources: [runtime/src/system.cpp:1-188](), [runtime/include/ps2/system.hpp:80-103]()

---

## 3.2 EE Kernel and Hardware Registers

The EE kernel implementation (`kernel.cpp`) provides high-level emulation (HLE) of the PlayStation 2 operating system kernel primitives. This includes thread creation and scheduling, semaphores, mutexes, message boxes, and hardware alarms. System calls (syscalls) intercepted from the R5900 are dispatched to these HLE routines.

Hardware registers and MMIO (`hw.cpp`) handle interrupt controllers (`INTC`), DMA controllers (`DMAC`), and system timers. Interrupt raising (`ps2::raise_intc`) and rescheduling requests integrate directly with the event scheduler to trigger handlers when hardware lines assert.

For details, see [EE Kernel and Hardware Registers](#3.2).

Sources: [runtime/src/system.cpp:88-91]()

---

## 3.3 CPU Execution: Dispatch, Interpreter, COP

The R5900 CPU execution model centers around the `Cpu` structure defined in `cpu.hpp` and manipulated by `ThreadContext` save/load routines [runtime/include/ps2/system.hpp:69-78](). Recompiled code blocks generated by `eerecomp` interface with the runtime via a block dispatch table. When a recompiled block is missing or execution falls back due to unsupported patterns, the runtime invokes the instruction interpreter.

Coprocessors are integrated tightly into the execution loop:
- **COP0**: System control, exceptions, and memory mapping.
- **COP1**: FPU scalar floating-point calculations and `fcr31` control [runtime/include/ps2/system.hpp:73-74]().
- **MMI (Multi-Media Instructions)**: 128-bit SIMD operations executed directly via generated C++ intrinsics or helper routines.

For details, see [CPU Execution: Dispatch, Interpreter, COP](#3.3).

Sources: [runtime/include/ps2/system.hpp:69-78]()

---

## 3.4 DMAC, VIF and GIF Transfers

Data movement between main memory, Vector Units, and the Graphics Synthesizer is mediated by specialized hardware controllers:
- **DMAC (`dmac.hpp`)**: Manages primary DMA channels (such as VIF0, VIF1, GIF, SIF, and From-To/To-From RAM channels) using chain tags and direct memory transfers.
- **VIF (`vif.hpp`)**: Unpacks incoming DMA packet data into Vector Unit micro-memory and data memory, performing format conversions and command execution.
- **GIF (`gs/gif.hpp`)**: Parses Graphics Information Field (GIF) packets into GS register writes, handling packed, reg-list, and image tag formats.

For details, see [DMAC, VIF and GIF Transfers](#3.4).

Sources: [runtime/src/system.cpp:1-6]()

---

## 3.5 Vector Units at Runtime

Vector Units 0 and 1 (VU0 and VU1) operate as massively parallel coprocessors executing custom microcode. The runtime manages VU program registration (`g_options.on_vu_program`) [runtime/include/ps2/system.hpp:57]() and dispatches execution through either a built-in micro interpreter or native/web JIT-compiled paths (`vu_micro.hpp`). 

A dedicated asynchronous VU thread (`start_vu_thread`, `run_vu_thread`) [runtime/include/ps2/system.hpp:121-122]() decouples VU execution from the main EE CPU cycle stream, ensuring high throughput for vertex transformation and graphics processing pipelines.

For details, see [Vector Units at Runtime](#3.5).

Sources: [runtime/src/system.cpp:1-4](), [runtime/include/ps2/system.hpp:57-124]()

---

# Page: System Loop, Scheduling and Save States

# System Loop, Scheduling and Save States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gt3.md](docs/gt3.md)
- [runtime/include/ps2/state.hpp](runtime/include/ps2/state.hpp)
- [runtime/include/ps2/state_request.hpp](runtime/include/ps2/state_request.hpp)
- [runtime/src/system.cpp](runtime/src/system.cpp)
- [scripts/gt4_core.py](scripts/gt4_core.py)

</details>



## Purpose and Scope

This page covers the Emotion Engine (EE) runtime's core execution loop, cycle budgeting, event scheduling, VBLANK/HBLANK timing synchronization, executable loading, and machine state serialization. It details how `ps2::run` and boot sequences manage time slices, dispatch recompiled blocks, process scheduled events, and serialize snapshot files.

Sources: `runtime/src/system.cpp:1-188()`, `runtime/include/ps2/state.hpp:1-181()`

---

## 1. System Initialization and Execution Loop

The runtime execution environment centers around `ps2::run` and system initialization routines. The global CPU state and options configuration are maintained via `g_cpu` and `g_options` defined in `runtime/src/system.cpp:40-41()`. 

The system loop governs the forward progress of the Emotion Engine by slicing execution into manageable cycle budgets. The maximum cycle slice per iteration is bounded by `kMaxSlice` [runtime/src/system.cpp:45()]. 

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["ps2::run"] --> B["ps2::refill"]
        B --> C["ps2::next_event_time"]
        B --> D["ps2::set_budget"]
        A --> E["ps2::run_due_events"]
        E --> F["ps2::sync_iop"]
    end
    subnl ["Natural Language Space"]
        A -->|Main Loop| B
        B -->|Check Scheduler| C
        B -->|Update Budget| D
        A -->|Process Timeouts| E
        E -->|Synchronize Coprocessor| F
    end
```
*Diagram 1: System Loop Execution & Cycle Budgeting.*

Sources: `runtime/src/system.cpp:40-92()`

---

## 2. Event Scheduler and Timing

Timers, interrupts, and subsystem synchronization are managed by an in-memory event scheduler. Events are represented by the `Event` structure, which tracks an event identifier, target timestamp `at`, and a callback `action` [runtime/src/system.cpp:47-51()].

The global event list `g_events` [runtime/src/system.cpp:55()] tracks pending triggers. The scheduler queries the next upcoming timeout using `next_event_time()` [runtime/src/system.cpp:69-73()] and executes due events sequentially in `run_due_events()` [runtime/src/system.cpp:75-85()].

```mermaid
graph TD
    EventStruct["ps2::Event"] -->|Contains| ID["id"]
    EventStruct -->|Contains| AT["at (Timestamp)"]
    EventStruct -->|Contains| ACT["action (std::function)"]
    
    Scheduler["Event Scheduler"] -->|Evaluates| NextTime["next_event_time()"]
    Scheduler -->|Dispatches| RunDue["run_due_events()"]
    RunDue -->|Triggers| SyncIop["sync_iop()"]
    RunDue -->|Invokes| Action["action()"]
```
*Diagram 2: Event Queue and Dispatch Flow.*

Frame timing is derived from `frame_cycles()`, which computes cycles per frame based on PAL or NTSC configurations `kEeClock` [runtime/src/system.cpp:94()]. When a VBLANK occurs, `vblank()` increments the frame counter `g_frames`, applies scheduled pad presses and memory patches, triggers hardware updates via `hw::vblank_start()`, and schedules the next VBLANK event [runtime/src/system.cpp:165-181()].

Sources: `runtime/src/system.cpp:47-85()`, `runtime/src/system.cpp:165-181()`

---

## 3. ELF Loading and Executable Ingestion

Before execution begins, programs and container formats (such as Gran Turismo's compressed core files `CORE.GT3` or `CORE.GT4`) are parsed and loaded into memory. Conversion utilities like `scripts/gt4_core.py` unpack zlib streams, extract memory segments, and generate standard ELF files that the recompiler can process [scripts/gt4_core.py:9-67()].

```mermaid
graph TD
    CoreFile["CORE.GT3 / CORE.GT4"] -->|Unpack Zlib Stream| Unpack["scripts/gt4_core.py:unpack"]
    Unpack -->|Extract Sections| Sections["scripts/gt4_core.py:sections"]
    Sections -->|Merge Overlaps| Merge["scripts/gt4_core.py:merge"]
    Merge -->|Construct ELF Headers| ElfGen["scripts/gt4_core.py:elf"]
    ElfGen -->|Ready for Recompiler| Recomp["eerecomp / ps2run"]
```
*Diagram 3: Core Container Ingestion Pipeline.*

Sources: `scripts/gt4_core.py:9-79()`, `docs/gt3.md:10-17()`

---

## 4. Machine State Serialization

Save states and snapshots are implemented via `ps2::state::Stream`, which abstracts reading and writing binary state blocks [runtime/include/ps2/state.hpp:16-25()]. 

- `ps2::state::Writer` appends POD types, vectors, deques, maps, and strings into an output byte vector [runtime/include/ps2/state.hpp:154-163()].
- `ps2::state::Reader` parses byte arrays back into runtime structures with bounds checking and type validation [runtime/include/ps2/state.hpp:165-178()].
- State operations can be asynchronously requested via `request_state_operation`, which queues loads or saves to execute on the emulation thread after recompiled code unwinds [runtime/include/ps2/state_request.hpp:5-8()].

```mermaid
graph TD
    StreamBase["ps2::state::Stream"] -->|Extends| Writer["ps2::state::Writer"]
    StreamBase -->|Extends| Reader["ps2::state::Reader"]
    
    Writer -->|Serializes POD/Containers| OutBytes["std::vector<std::uint8_t> out"]
    Reader -->|Consumes/Validates Bytes| InBytes["const std::uint8_t* at_ / end_"]
    
    StateReq["ps2::request_state_operation"] -->|Triggers on Emulation Thread| StreamBase
```
*Diagram 4: Serialization Stream Architecture.*

Snapshot versioning (such as version 7 introduced for GT3 support) governs layout compatibility, ensuring that fields like the retained INTC latch and i.Link PHY registers are correctly preserved or defaulted [docs/gt3.md:30-41()].

Sources: `runtime/include/ps2/state.hpp:16-178()`, `runtime/include/ps2/state_request.hpp:5-8()`, `docs/gt3.md:30-41()`

---

# Page: EE Kernel and Hardware Registers

# EE Kernel and Hardware Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/hw.cpp](runtime/src/hw.cpp)
- [runtime/src/hw.hpp](runtime/src/hw.hpp)
- [runtime/src/kernel.cpp](runtime/src/kernel.cpp)
- [runtime/src/kernel.hpp](runtime/src/kernel.hpp)

</details>



## Purpose and Scope

This page covers the Emotion Engine (EE) kernel and hardware register implementations located in `runtime/src/kernel.cpp` and `runtime/src/hw.cpp`. The EE kernel provides a high-level emulation (HLE) of the PlayStation 2 kernel primitives, including multi-threading, semaphores, system calls, alarms, and interrupt/exception handler execution. The hardware subsystem (`hw.cpp`) manages memory-mapped I/O (MMIO), INTC/DMAC interrupt controllers, and the four hardware timers.

Sources: `[runtime/src/kernel.cpp:1-21](), [runtime/src/hw.cpp:1-22]()`

---

## EE Kernel Architecture and Threading Model

The kernel maintains game threads via the `Thread` structure, tracking execution state, priorities, stack pointers, and thread contexts (`ThreadContext`). Thread scheduling is cooperative/preemptive based on priority queues and readiness status.

### Thread States and Scheduling
Threads cycle through several statuses: `kRun`, `kReady`, `kWait`, `kSuspend`, `kWaitSuspend`, and `kDormant`. The scheduler identifies the highest-priority ready thread via `best_ready()` and performs context switches using `switch_to()` and `reschedule()`.

```mermaid
graph TD
    subgraph "Thread State Machine"
        Dormant["kDormant"] -->|StartThread| Ready["kReady"]
        Ready -->|switch_to| Run["kRun"]
        Run -->|reschedule| Ready
        Run -->|block_current| Wait["kWait"]
        Wait -->|release| Ready
        Run -->|Suspend| Suspend["kSuspend"]
    end
    subgraph "Code Entities in kernel.cpp"
        GT["g_threads"] --> BR["best_ready()"]
        BR --> ST["switch_to(Cpu&, Thread*)"]
        ST --> RS["reschedule(Cpu&)"]
    end
    Ready -.-> BR
    ST -.-> Run
```
*Figure 3.2.1: Thread scheduling lifecycle bridging natural language states to `kernel.cpp` functions.*

Sources: `[runtime/src/kernel.cpp:33-171]()`

---

## Synchronization: Semaphores and Alarms

### Semaphores
Semaphores are stored in `g_semas` and indexed via `g_sema_index` for rapid lookup. Each `Semaphore` tracks its current count, maximum count, initialization value, and a FIFO queue of waiting thread IDs (`waiters`).

```cpp
struct Semaphore {
    int count{};
    int max{};
    int init{};
    std::uint32_t attr{};
    std::uint32_t option{};
    std::deque<int> waiters;
};
```
`[runtime/src/kernel.cpp:53-60]()`

### Alarms
Alarms (`Alarm`) allow scheduling callback functions to execute at specific cycle counts or time targets (`due`). When an alarm expires, its associated callback is invoked within the kernel context.

```cpp
struct Alarm {
    std::uint32_t callback{};
    std::uint32_t arg{};
    std::uint32_t gp{};
    std::uint64_t due{};
};
```
`[runtime/src/kernel.cpp:70-75]()`

Sources: `[runtime/src/kernel.cpp:53-94]()`

---

## System Calls and Guest Callbacks

System calls made by guest code are intercepted and routed through `handle_syscall()`. When an interrupt or exception handler needs to run within guest memory space, the kernel uses `run_guest()`.

```mermaid
sequenceDiagram
    participant Guest as "Guest EE Code"
    participant Kernel as "kernel.cpp:handle_syscall"
    participant Runner as "kernel.cpp:run_guest"
    
    Guest->>Kernel: SYSCALL instruction
    Kernel->>Kernel: Decode syscall number & arguments
    alt Interrupt Handler Trigger
        Kernel->>Runner: run_guest(Cpu&, address, ...)
        Runner->>Guest: Execute handler at PC
        Guest-->>Runner: Return via kHandlerReturn
        Runner-->>Kernel: Restore thread context
    end
    Kernel-->>Guest: Return control / reschedule
```
*Figure 3.2.2: Sequence flow for syscall handling and guest callback execution.*

Sources: `[runtime/src/kernel.cpp:188-217]()`

---

## Hardware Registers, INTC and DMAC Interrupts

The hardware subsystem in `hw.cpp` manages global interrupt states, the Interrupt Controller (INTC), and the Direct Memory Access Controller (DMAC).

### INTC and DMAC Registries
- **INTC**: Managed via `g_intc_stat`, `g_intc_mask`, and `g_intc_latched`. Interrupts are raised via `intc_raise()` and acknowledged via `intc_ack()`.
- **DMAC**: Managed via `g_dmac_stat`. Channels can be masked or acknowledged via `dmac_ack()` and `dmac_set_mask()`.

```cpp
void intc_raise(unsigned cause) {
    g_intc_stat |= 1u << cause;
    g_intc_latched |= 1u << cause;
    if (g_intc_mask & (1u << cause)) kernel::wake_idle();
}
```
`[runtime/src/hw.cpp:141-145]()`

Sources: `[runtime/src/hw.cpp:120-187]()`

---

## Emotion Engine Timers and MMIO

The EE contains four 16-bit hardware timers (`Timer g_timers[4]`) supporting multiple clock dividers, compare matches, and overflow interrupts.

### Timer Structure and MMIO Dispatch
Timers are configured through MMIO ranges (`is_timer(a)`). Each timer calculates its divider via `timer_divider()` based on mode register bits (e.g., bus clock, bus clock / 16, or HBLANK).

```cpp
struct Timer {
    std::uint32_t mode = 0, comp = 0, hold = 0;
    std::uint64_t base = 0;
    std::uint32_t frozen = 0;
};
```
`[runtime/src/hw.cpp:42-46]()`

Memory-mapped I/O reads and writes are dispatched centrally through `read32()`, `write32()`, and their 64/128-bit variants in `hw.cpp`, routing accesses to INTC, DMAC, GS privileged registers, IPU, GIF, VIF, and Timers.

Sources: `[runtime/src/hw.cpp:42-118,189-314]()`

---

# Page: CPU Execution: Dispatch, Interpreter, COP

# CPU Execution: Dispatch, Interpreter, COP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/ps2/cpu.hpp](runtime/include/ps2/cpu.hpp)
- [runtime/include/ps2/fpu.hpp](runtime/include/ps2/fpu.hpp)
- [runtime/include/ps2/memory.hpp](runtime/include/ps2/memory.hpp)
- [runtime/include/ps2/mmi.hpp](runtime/include/ps2/mmi.hpp)
- [runtime/include/ps2/vu.hpp](runtime/include/ps2/vu.hpp)
- [runtime/src/cop.cpp](runtime/src/cop.cpp)
- [runtime/src/dispatch.cpp](runtime/src/dispatch.cpp)
- [runtime/src/interp.cpp](runtime/src/interp.cpp)
- [runtime/src/memory.cpp](runtime/src/memory.cpp)

</details>



This section details the runtime subsystems responsible for Emotion Engine (R5900) CPU execution within `ps2-web-recomp`. This includes the register state definitions (`cpu.hpp`), memory virtualization and fast/slow path routing (`memory.hpp`/`memory.cpp`), block dispatch and dynamic template resolution for recompiled code (`dispatch.cpp`), the instruction interpreter fallback (`interp.cpp`), and coprocessor/MMI vector arithmetic helpers (`cop.cpp`, `vu.hpp`, `fpu.hpp`, `mmi.hpp`).

---

## 3.3.1 CPU Register State (`cpu.hpp`)

The state of the R5900 core is maintained in the `Cpu` struct defined in `runtime/include/ps2/cpu.hpp`. Because the R5900 features 128-bit general-purpose registers (GPRs) and integrated vector/floating-point facilities, guest registers are modeled using a flexible 128-bit union type (`Reg128`) that supports scalar (64/32/16/8-bit integers, floats) and vector (`u32x4`, `s32x4`, `f32x4`, etc.) accesses.

- **`Reg128` Union**: Defined at `[runtime/include/ps2/cpu.hpp:17-36]()`, `Reg128` provides overlapping views of a 128-bit storage slot as doublewords (`d`, `sd`), words (`w`, `sw`), halfwords (`h`, `sh`), bytes (`b`, `sb`), floats (`f`), and GCC vector extensions (`ub16`, `uh8`, `uw4`, `ud2`, `f4`).
- **`Cpu` Struct**: Houses the 32 general-purpose registers `r[32]`, multiply-accumulate result registers `hi` and `lo`, shift amount register `sa`, program counter `pc`, execution cycle `budget`, and base address pointers `[runtime/include/ps2/cpu.hpp:53-68]()`.
- **Coprocessor State**: Includes FPU floating-point data registers `f[32]`, control/status registers `fcr31`, VU0 vector registers and scalar control states (`Vu0Regs`), and COP0 system control registers `cop0[32]` `[runtime/include/ps2/cpu.hpp:62-67]()`.

Sources: `[runtime/include/ps2/cpu.hpp:1-73]()`

---

## 3.3.2 Memory Map, Physical Translation, and Fast/Slow Paths (`memory.hpp` / `memory.cpp`)

The PS2 memory space is mapped through virtual-to-physical translation routines and optimized via direct host pointer casting for high-performance guest memory access.

### Address Translation & Region Resolution
- **`physical()`**: Translates virtual addresses in KSEG0/KSEG1/KSEG2 to physical addresses by clearing upper bits (`[runtime/src/memory.cpp:137-142]()`).
- **`resolve()`**: Categorizes physical addresses into regions such as `Region::Ram`, `Region::Scratchpad`, `Region::Io`, `Region::Vu`, or `Region::Rom` `[runtime/src/memory.cpp:80-90]()`.
- **Fast Paths**: `fast<T>()` checks if a virtual address falls within the 32MB main RAM (`kRamSize`) or scratchpad RAM (`kScratchpadBase`), returning a direct host pointer (`[runtime/include/ps2/memory.hpp:41-45]()`). This allows `ld32`, `st32`, and other primitives to avoid function call overhead during normal execution `[runtime/include/ps2/memory.hpp:57-110]()`.
- **Slow Paths**: If an address misses the fast path (e.g., MMIO registers or unmapped segments), `read_slow<T>()` and `write_slow<T>()` route requests to `hw::` routines or log unmapped access warnings `[runtime/src/memory.cpp:97-133]()`.
- **Watchpoints**: Debug watchpoints can be enabled via `PS2_WATCH=base,len` environment variables. `watch_hit()` and `watch_span()` intercept writes to specified RAM ranges and print guest PC, return address, and register state `[runtime/src/memory.cpp:25-60]()`.

```mermaid
graph TD
    VirtualAddress["Virtual Address (e.g. ld32)"] --> FastCheck{fast<T> check}
    FastCheck -->|Hit: RAM / SPR| DirectPtr["Direct Host Pointer (g_ram + a)"]
    FastCheck -->|Miss| Resolve["resolve(a) -> Region"]
    
    Resolve -->|Region::Ram| RamHost["g_ram host pointer"]
    Resolve -->|Region::Io| HwIo["hw::read32 / hw::write32"]
    Resolve -->|Region::Vu| VuHost["g_vu0_code / g_vu1_mem"]
    Resolve -->|Region::Rom| RomRead["ROM / BIOS"]
    Resolve -->|Region::None| Unmapped["unmapped warning & return 0"]
```
Sources: `[runtime/src/memory.cpp:1-168]()`, `[runtime/include/ps2/memory.hpp:1-165]()`

---

## 3.3.3 Block Dispatch and Template Management (`dispatch.cpp`)

The recompiled runtime avoids instruction-by-instruction interpretation by dispatching execution directly to statically translated functions. However, because games dynamically load code, overlay segments, or rewrite sections (such as MGS3 stage templates), the dispatch layer (`runtime/src/dispatch.cpp`) continuously validates module integrity.

### Key Dispatch Mechanisms
- **Module Verification (`loaded_at`)**: Inspects fixed-base modules or relocatable ELF code segments, validating checksums and check arrays (`m.checks`) against current memory contents (`[runtime/src/dispatch.cpp:46-56]()`).
- **Near-in-Place Validation (`near_in_place`)**: Optimizes validation checks during execution by spot-checking code words around the current `pc` rather than validating entire modules on every branch (`[runtime/src/dispatch.cpp:101-114]()`).
- **Template Management (`find_template`)**: Handles games (like *Metal Gear Solid 3*) that populate dynamic code execution areas ("templates") with varying relocations. `find_template` searches backwards for a `jr ra` instruction (`kJrRa`) to isolate code blocks, hashes the piece, and caches instance mappings (`[runtime/src/dispatch.cpp:120-168]()`).
- **Template Statistics**: Controlled via `PS2_TEMPLATE_STATS`, recording piece lookup hits, misses, and entries served (`[runtime/src/dispatch.cpp:127-145]()`).

```mermaid
graph TD
    DispatchEntry["Dispatch PC Lookup"] --> InTemplateArea{in_template_area(pc)?}
    InTemplateArea -->|Yes| FindTemplate["find_template(pc)"]
    FindTemplate -->|Cached Instance Found| ReturnInstance["Return Recompiled Instance"]
    FindTemplate -->|Not Found / No Entry| InterpreterFallback["Fallback to Interpreter"]
    
    InTemplateArea -->|No| ModuleScan["Scan Loaded Modules"]
    ModuleScan --> LoadedAt{loaded_at(m, base)?}
    LoadedAt -->|Valid| NearInPlace{near_in_place(instance, pc)?}
    NearInPlace -->|Valid| ReturnInstance
    NearInPlace -->|Invalid| InterpreterFallback
    LoadedAt -->|Invalid| InterpreterFallback
```
Sources: `[runtime/src/dispatch.cpp:1-513]()`

---

## 3.3.4 Interpreter Fallback (`interp.cpp`)

When execution reaches an address that has not been translated ahead-of-time (e.g., dynamic code generated at runtime, unparsed overlays, or rare menu paths), execution falls back to the instruction interpreter defined in `runtime/src/interp.cpp`.

- **Scope & Role**: Mirrors codegen instruction by instruction, executing operations directly on the `Cpu` state structure and handing control back to translated code whenever a branch target with translated code is encountered (`[runtime/src/interp.cpp:10-14]()`).
- **Execution Loop (`simple`)**: Decodes R5900 instructions (bitwise logic, shifts, integer arithmetic, multiplies via `mmi::`, branches, and syscalls) and updates registers via helper functions like `w()`, `d()`, `set_w()`, and `set_d()` (`[runtime/src/interp.cpp:25-134]()`).
- **Condition Handling (`condition`)**: Evaluates branch conditions for standard branches (`Beq`, `Bne`, `Blez`, etc.) as well as coprocessor branch conditions (`Bc0f`, `Bc1t`, `Bc2f`) (`[runtime/src/interp.cpp:36-52]()`).

Sources: `[runtime/src/interp.cpp:1-489]()`

---

## 3.3.5 Coprocessor Helpers and MMI Instructions (`cop.cpp`, `vu.hpp`, `fpu.hpp`, `mmi.hpp`)

Coprocessor interactions and vector extensions are supported through dedicated runtime helper libraries.

### Coprocessors (`cop.cpp`)
- **COP1 (FPU)**: Implements `cfc1` and `ctc1` to read and write floating-point control/status registers (`fcr31`) (`[runtime/src/cop.cpp:9-17]()`).
- **COP2 (VU0)**: Implements `cfc2` and `ctc2` to interface with VU0 control registers (`vu.status`, `vu.mac`, `vu.clip`, `vu.r`, `vu.i`, `vu.q`, `vu.tpc`, `vu.cmsar0`) (`[runtime/src/cop.cpp:19-55]()`).

### Floating-Point Emulation (`fpu.hpp`)
- Implements software floating-point operations (`fp::add`, `fp::sub`, `fp::mul`, `fp::div`, `fp::sqrt`, `fp::rsqrt`) adhering to PS2 IEEE-754 flushing and rounding behavior (`[runtime/include/ps2/fpu.hpp:15-141]()`).

### Vector Unit Operations (`vu.hpp`)
- Provides vector pipeline arithmetic helpers (`vu::add`, `vu::sub`, `vu::mul`, `vu::madd`, `vu::opmula`, etc.) operating on `Reg128` registers with flag generation (`vu::macro_flags`) (`[runtime/include/ps2/vu.hpp:12-159]()`).

### MMI Vector Instructions (`mmi.hpp`)
- Implements Sony's Multimedia Instructions (MMI) for Emotion Engine packed arithmetic. Macros (`PS2_LANES`, `PS2_UNARY`) automatically generate lane-wise operations for packed words, halfwords, and bytes (e.g., `paddw`, `psubh`, `pcgtw`, `pmaxw`, `pextlw`, `ppacw`, `prot3w`) (`[runtime/include/ps2/mmi.hpp:33-110]()`).

Sources: `[runtime/src/cop.cpp:1-63]`, `[runtime/include/ps2/fpu.hpp:1-142]`, `[runtime/include/ps2/vu.hpp:1-204]`, `[runtime/include/ps2/mmi.hpp:1-355]`

---

# Page: DMAC, VIF and GIF Transfers

# DMAC, VIF and GIF Transfers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/dmac.cpp](runtime/src/dmac.cpp)
- [runtime/src/dmac.hpp](runtime/src/dmac.hpp)
- [runtime/src/gs/gif.cpp](runtime/src/gs/gif.cpp)
- [runtime/src/gs/gif.hpp](runtime/src/gs/gif.hpp)
- [runtime/src/ipu/ipu.cpp](runtime/src/ipu/ipu.cpp)
- [runtime/src/vif.cpp](runtime/src/vif.cpp)
- [runtime/src/vif.hpp](runtime/src/vif.hpp)

</details>



The purpose of this page is to detail the implementation of the PlayStation 2 Direct Memory Access Controller (DMAC), the Vector Interface (VIF) units, and the Graphics Interface (GIF) packet parser within the `ps2-web-recomp` runtime. These subsystems form the high-speed data pipeline moving information between the Emotion Engine (EE) main memory/scratchpad, Vector Units (VU0/VU1), and the Graphics Synthesizer (GS).

---

## 1. DMAC Channel Model and Address Translation

The DMAC manages up to 10 hardware channels (`CHCR`, `MADR`, `QWC`, `TADR`, `ASR`, `SADR`) responsible for asynchronous data transfers across the system [runtime/src/dmac.cpp:25-34](). Channels handle transfers from main RAM (`g_ram`), Scratchpad RAM (`g_spr`), or VU memory into peripheral sinks like VIF0, VIF1, GIF, and IPU.

Data routing and address resolution are handled by helper routines that differentiate between main memory, scratchpad memory, and VU memory spaces [runtime/src/dmac.cpp:49-70](). When a transfer targets VU memory, the runtime flushes the pending VU thread state to maintain synchronization [runtime/src/dmac.cpp:75]().

```mermaid
graph TD
    subgraph "ps2::dmac"
        A["source(address)"] --> B{"Address Type?"}
        B -->|Scratchpad| C["g_spr"]
        B -->|VU Memory| D["vu_memory(address)"]
        B -->|Main RAM| E["g_ram"]
        
        F["deliver(ch, address, qwc)"] --> G{"Channel Target?"}
        G -->|Ch 0 / 1| H["vif::transfer()"]
        G -->|Ch 2| I["gif::transfer()"]
        G -->|Ch 9| J["Scratchpad Direct"]
    end
```
*Sources: [runtime/src/dmac.cpp:25-97]()*

### Memory FIFO (MFIFO) and Scratchpad Chains
The DMAC supports Memory FIFO (MFIFO) operations where VIF1 runs a chain out of a ring buffer in main memory (`D_RBOR`, `D_RBSR`), fed asynchronously by `fromSPR` or other sources [runtime/src/dmac.cpp:39-43](). Scratchpad chains are parsed via `run_from_spr_chain()`, reading 8-byte DMA tags directly from scratchpad memory and executing block transfers via `spr_to_ram()` [runtime/src/dmac.cpp:145-167]().

Sources: [runtime/src/dmac.cpp:25-188]()

---

## 2. VIF Unpacking and VU Memory Integration

The Vector Interface (VIF) processes DMA data streams into instructions and unpack commands that load data directly into Vector Unit memories (`g_vu0_mem`, `g_vu1_mem`) [runtime/src/vif.cpp:36](). Each VIF unit maintains internal state tracking cycle counts, unpack modes, masks, and current offsets (`tops`, `itops`) [runtime/src/vif.cpp:19-25]().

```mermaid
graph TD
    subgraph "ps2::vif"
        U["vif::transfer(unit, data, qwc)"] --> V["unpack(unit, cmd, data)"]
        V --> W{"Fast Path Eligible?"}
        W -->|Yes| X["kFastUnpack[vl][vn][usn]"]
        W -->|No| Y["Element-by-Element Loop read_element()"]
        X --> Z["vu_data(unit) Memory"]
        Y --> Z
    end
```
*Sources: [runtime/src/vif.cpp:119-160]()*

### Fast Unpack Optimizations
To avoid overhead during heavy graphics streaming, VIF implements templated fast-path unpackers (`unpack_fast`) that handle 32-bit, 16-bit, and 8-bit source elements with signed/unsigned variants (`usn`) directly into VU memory regions [runtime/src/vif.cpp:74-124](). If masking, custom cycle ratios (`wl > cl`), or special formats are active, the recompiler falls back to element-by-element parsing via `read_element()` closures [runtime/src/vif.cpp:144-164]().

Sources: [runtime/src/vif.cpp:1-164]()

---

## 3. GIF Packet Parsing and GS Register Routing

The Graphics Interface (GIF) accepts packet streams across 4 paths and parses 16-byte GIF tags (`nloop`, `eop`, `flg`, `nreg`, `regs`) to route data into the Graphics Synthesizer (GS) [runtime/src/gif.cpp:17-27]().

```mermaid
graph TD
    subgraph "ps2::gif"
        P1["gif::transfer(path, data, qwc)"] --> P2["walk(Path, data, qwc, Sink)"]
        P2 --> P3{"GIF Flag (flg)"}
        P3 -->|0: PACKED| P4["GsSink::packed() -> gs::write_packed()"]
        P3 -->|1: REGLIST| P5["GsSink::reglist() -> gs::write()"]
        P3 -->|2/3: IMAGE| P6["GsSink::image() -> gs::write_image()"]
    end
```
*Sources: [runtime/src/gif.cpp:30-86]()*

### PATH3 Masking and MSKPATH3
Under VIF1's `MSKPATH3` control, PATH3 data from channel 2 can be gated or held back to synchronize texture and geometry transfers reaching the GS [runtime/src/gif.cpp:148-161](). The `scan()` function pre-scans GIF tags to extract signal commands (`gs::signal()`) and transfer notes before rendering queues execute [runtime/src/gif.cpp:88-144]().

Sources: [runtime/src/gs/gif.cpp:1-179](), [runtime/src/gs/gif.hpp:1-29]()

---

# Page: Vector Units at Runtime

# Vector Units at Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recomp/vujit_dump.cpp](recomp/vujit_dump.cpp)
- [runtime/src/vu_jit.cpp](runtime/src/vu_jit.cpp)
- [runtime/src/vu_jit.hpp](runtime/src/vu_jit.hpp)
- [runtime/src/vu_jit_web.cpp](runtime/src/vu_jit_web.cpp)
- [runtime/src/vu_jit_web.hpp](runtime/src/vu_jit_web.hpp)
- [runtime/src/vu_micro.cpp](runtime/src/vu_micro.cpp)

</details>



## Purpose and Scope

This page covers the execution, interpretation, and runtime compilation of Emotion Engine Vector Unit 0 (VU0) and Vector Unit 1 (VU1) microcode within the `ps2-web-recomp` runtime architecture. It details the implementation of the VU micro interpreter (`runtime/src/vu_micro.cpp`), the WebAssembly/native JIT compilation pipeline (`runtime/src/vu_jit.cpp` and `runtime/src/vu_jit_web.hpp`), flag handling (`FlagPipe`), and program registration/thread execution models.

Sources: [runtime/src/vu_micro.cpp:1-40](), [runtime/src/vu_jit.cpp:1-20](), [runtime/src/vu_jit_web.hpp:1-17]()

---

## 1. VU Micro Interpreter Architecture

The VU micro interpreter is implemented in `runtime/src/vu_micro.cpp` and handles the execution of vector instructions when JIT compilation is bypassed, or when microcode falls back to interpretation.

### The `Unit` Structure and State Tracking
Each Vector Unit is represented via a `Unit` descriptor struct containing pointer references to unit registers, code memory, data memory, masks, and flag pipes (`vuops::FlagPipe`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["ps2::vu::unit_of(int n)"] --> B["Unit Struct"]
        B --> C["g_cpu.vu0 / g_vu1"]
        B --> D["g_vu0_code / g_vu1_code"]
        B --> E["g_vu0_mem / g_vu1_mem"]
        B --> F["vuops::FlagPipe"]
    end
```
*Diagram 1: Mapping Natural Language VU Subsystems to `ps2::vu` Code Entities.*

Sources: [runtime/src/vu_micro.cpp:29-57](), [runtime/src/vu_micro.cpp:94-97]()

### Instruction Execution and Flag Management
The interpreter decodes upper and lower microinstruction fields, managing latency delays and synchronization for the `Q` register (`read_q`, `q_delay_of`) and stall counts (`stall_of`). Arithmetic flags are processed through `mac_flags()` and updated in the status registers via `set_flags()`.

```cpp
// Example: Unit resolution helper in runtime/src/vu_micro.cpp
Unit unit_of(int n) {
    if (n == 0) return Unit{0, &g_cpu.vu0, g_vu0_code, g_vu0_mem, 4095u, 256u, g_cpu.vu0.tpc};
    return Unit{1, &g_vu1, g_vu1_code, g_vu1_mem, 16383u, 1024u, g_vu1.tpc};
}
```

Sources: [runtime/src/vu_micro.cpp:60-90](), [runtime/src/vu_micro.cpp:123-133](), [runtime/src/vu_micro.cpp:94-97]()

Sources: [runtime/src/vu_micro.cpp:25-170]()

---

## 2. Native and Web JIT Paths (`ps2::vu::jit`)

The `ps2::vu::jit` subsystem (located in `runtime/src/vu_jit.cpp` and `runtime/src/vu_jit_web.cpp`) translates VU microcode blocks into native or WebAssembly instructions ahead-of-time or on-demand at runtime.

### JIT Translation and Module Instantiation
In browser/Emscripten environments, microcode is translated into WebAssembly bytecode bytes via `translate()`, then instantiated dynamically at runtime using JavaScript interop (`ps2jit_instantiate`).

```mermaid
graph TD
    subcode["JIT Compilation Flow"]
        A["const uint8_t* code"] -->| "ps2::vu::jit::translate()" | B["std::vector<uint8_t> bytes"]
        B -->| "ps2jit_instantiate()" | C["WebAssembly.Module"]
        C -->| "WebAssembly.Instance" | D["ProgramFn run"]
    end
```
*Diagram 2: WebAssembly JIT Instantiation Pipeline.*

Sources: [runtime/src/vu_jit_web.hpp:10-12](), [runtime/src/vu_jit_web.cpp:47-68]()

### JIT Imports and Runtime Bridges
The WebAssembly JIT relies on a set of imported runtime hooks (`kImportNames`) to resolve operations such as flags computation, element transfer functions (`efu`), kicking units (`ps2jit_kick`), and falling back to the interpreter (`ps2jit_interpret`).

| Import Symbol Index | Import Name | Role in Runtime |
| :--- | :--- | :--- |
| `kMac` | `"mac"` | Retrieves MAC condition flags from `FlagPipe` |
| `kStatus` | `"status"` | Returns current status flags |
| `kClip` | `"clip"` | Returns clipping flags |
| `kEfu` | `"efu"` | Elementary Function Unit calculations (`rsqrt`, `rcp`, etc.) |
| `kKick` | `"kick"` | Triggers microprogram execution kickoff |
| `kInterpret` | `"interpret"` | Fallback path to the software interpreter at target PC |

Sources: [runtime/src/vu_jit.cpp:13-16](), [runtime/src/vu_jit_web.cpp:84-105]()

Sources: [runtime/src/vu_jit.cpp:1-30](), [runtime/src/vu_jit_web.cpp:33-109]()

---

## 3. Program Registration and the VU Thread

Vector units interact closely with DMA controller transfers (VIF unpacking into VU memory) and program kickoffs. 

### Generation Tracking and Top/Itop Registers
VU state isolation is maintained across program executions through generation counters (`g_generation`) and program-shared offset pointers (`g_top`, `g_itop`). This prevents race conditions where VIF0 starts VU0 programs (setting `TOP` to 0) while a VU1 program is actively running.

```cpp
// Generation and register tracking state in runtime/src/vu_micro.cpp
Vu0Regs g_vu1;
std::uint32_t g_generation[2] = {1, 1};
std::uint32_t g_top[2] = {}, g_itop[2] = {};
```

Sources: [runtime/src/vu_micro.cpp:47-53]()

Sources: [runtime/src/vu_micro.cpp:45-97](), [runtime/src/vu_jit_web.cpp:89-97]()

---

# Page: Graphics Synthesizer Emulation

# Graphics Synthesizer Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [scripts/capture_view.py](scripts/capture_view.py)

</details>



The Graphics Synthesizer (GS) emulation subsystem is responsible for faithfully replicating the PlayStation 2's custom video hardware. It handles the GS register model, virtual VRAM management, swizzling and pixel format conversions, rendering commands parsed from GIF packets, and hardware acceleration via a modern WebGPU backend. It also encompasses the Image Processing Unit (IPU) used for MPEG-2 video decoding during full-motion video playback.

This is a parent page. Below is a high-level overview of the GS subsystem components. For detailed technical implementations, refer to the designated child pages.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["GS Register Routing"]
    B["VRAM and Swizzling"]
    C["WebGPU Compute Backend"]
    D["Render Thread and Queue"]
    E["IPU MPEG-2 Decoder"]
  end

  subgraph "Code Entity Space"
    F["ps2::gs::write() / ps2::gs::g_state\n(runtime/src/gs/gs.cpp:26-170)"]
    G["ps2::gs::address32() / kBlock32\n(runtime/src/gs/gs.cpp:69-118)"]
    H["ps2::gpu::mode()\n(runtime/src/gs/gpu/gpu.cpp)"]
    I["ps2::gs::start_thread()\n(runtime/src/gs/gs.hpp:85-88)"]
    J["ps2::ipu\n(runtime/src/gs/ipu.cpp)"]
  end

  A --> F
  B --> G
  C --> H
  D --> I
  E --> J
```
Sources: `runtime/src/gs/gs.cpp:26-170`, `runtime/src/gs/gs.hpp:85-94`

---

## GS Core: Registers, VRAM and Swizzling

The core GS module maintains the complete register state, a 4MB virtual video RAM (`kMemorySize`), pixel storage formats (PSM), and BitBLT transfer machinery. It maps hardware register updates from GIF streams to internal states such as drawing environments (`Context`), primitive attributes, and texture configuration registers (`tex0`, `clamp`, `frame`, `zbuf`). 

To mimic hardware memory layouts efficiently on host hardware, the GS core implements complex swizzle tables and block conversion routines for 32-bit, 16-bit, 8-bit, and 4-bit pixel formats (`PSMCT32`, `PSMT8`, `PSMZ16`, etc.). Diagnostic tools like `PS2_CAPTURE` capture draw calls and register states into trace files that can be visualized via Python tooling (`scripts/capture_view.py`).

For details, see [GS Core: Registers, VRAM and Swizzling](#4.1).

Sources: `runtime/src/gs/gs.cpp:1-170`, `runtime/src/gs/gs.hpp:14-94`, `scripts/capture_view.py:1-96`

---

## WebGPU Compute Backend

To achieve high-performance rendering matching modern hardware capabilities, `ps2-web-recomp` features a WebGPU compute and render backend (`gpu.cpp` and `gs.wgsl`). This backend handles texture uploads, VRAM copies, CLUT (Color Look-Up Table) expansion, rasterization pipelines, render target resolves, and final presentation blits. 

It uses specialized compute pipelines for operations that do not map directly to standard rasterization hardware, reducing CPU-GPU synchronization overhead and batching primitive execution into efficient tiles and texture caches.

For details, see [WebGPU Compute Backend](#4.2).

Sources: `runtime/src/gs/gs.cpp:7-9`

---

## Render Queue and Threading

The GS subsystem decouples emulation execution from rendering work using a concurrent command queue (`queue.hpp`). The Emotion Engine (EE) and GIF parsing loops push pending packets and commands into the queue, which are processed asynchronously by a dedicated render thread (`start_thread()`). 

This architecture prevents pipeline stalls during heavy drawing workloads, manages synchronization for readbacks and frame copies, and coordinates buffer presentation to native window handles or web surfaces (`attach_window()`).

For details, see [Render Queue and Threading](#4.3).

Sources: `runtime/src/gs/gs.hpp:83-88`, `runtime/src/gs/gs.cpp:1-25`

---

## IPU (MPEG-2 Decoder)

The Image Processing Unit (IPU) is a dedicated hardware subsystem inside the PS2 responsible for decompressing encoded video streams (such as MPEG-2 used in FMV sequences). Emulated via `ipu.cpp`, it processes Variable Length Codes (VLC), Discrete Cosine Transforms (DCT), and macroblock assembly, integrating closely with DMA channels to feed decoded video frames into GS memory or system RAM.

For details, see [IPU (MPEG-2 Decoder)](#4.4).

Sources: `runtime/src/gs/gs.cpp:1-25`

---

# Page: GS Core: Registers, VRAM and Swizzling

# GS Core: Registers, VRAM and Swizzling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [runtime/src/gs/raster.hpp](runtime/src/gs/raster.hpp)
- [scripts/capture_view.py](scripts/capture_view.py)

</details>



## Purpose and Scope
This section covers the core Graphics Synthesizer (GS) subsystem implementation in `runtime/src/gs/gs.cpp` and `runtime/src/gs/gs.hpp`. The GS core manages the 4 MB video memory (VRAM) layout, pixel storage formats (PSM), complex swizzling and unswizzling index tables for texture and framebuffers, Color Look-Up Tables (CLUT), BitBLT data transfers, and hardware control/status registers (CSR/IMR) with interrupt routing and capture diagnostics.

Sources: [runtime/src/gs/gs.cpp:1-170](), [runtime/src/gs/gs.hpp:1-93]()

---

## GS Register Model and Routing
The GS state machine maintains global registers, context structures, and transfer parameters. The primary register block and operational flags reside in `gs.cpp` as static variables or within the global `State` structure defined in `gs.hpp`.

- **Control and Status Registers**: `g_csr` (Control and Status Register) and `g_imr` (Interrupt Mask Register) manage hardware synchronization and interrupts [runtime/src/gs/gs.cpp:39]().
- **System and Display Registers**: Variables such as `g_pmode`, `g_smode1`, `g_smode2`, `g_dispfb`, and `g_display` track display configuration [runtime/src/gs/gs.cpp:37-38]().
- **Context Management**: The GS maintains two rendering contexts (`g_state.ctx[2]`) containing texture parameters, scissoring, alpha blending, and testing configuration [runtime/src/gs/gs.hpp:32-39]().

Register writes from the GIF or EE are routed through `write()` and privileged access helpers. When a status change triggers an interrupt condition, `raise()` updates `g_csr` and invokes `hw::intc_raise(0)` if unmasked [runtime/src/gs/gs.cpp:137-140]().

```mermaid
graph TD
    A["EE/GIF Write"] --> B["ps2::gs::write"]
    B --> C["g_csr State Update"]
    C --> D["ps2::gs::raise"]
    D --> E{IMR Masked?}
    E -- No --> F["hw::intc_raise"]
    E -- Yes --> G["Ignored/Pending"]

    subgraph "Code Entities"
    B
    C
    D
    F
    end
```
Sources: [runtime/src/gs/gs.cpp:37-42](), [runtime/src/gs/gs.hpp:36-44](), [runtime/src/gs/gs.cpp:137-140]()

---

## VRAM and Pixel Storage Formats (PSM)
The GS provides `kMemorySize` (4 MB) of local video memory (`g_memory`) [runtime/src/gs/gs.cpp:35](), [runtime/src/gs/gs.hpp:16](). VRAM is organized into pages and blocks whose addressing depends heavily on the Pixel Storage Model (`Psm`).

The `Psm` enumeration defines various color, depth, and indexed formats:
- **Color Buffer Formats**: `PSMCT32` (0x00), `PSMCT24` (0x01), `PSMCT16` (0x02), `PSMCT16S` (0x0A) [runtime/src/gs/gs.hpp:18-19]().
- **Indexed Formats**: `PSMT8` (0x13), `PSMT4` (0x14), `PSMT8H` (0x1B), `PSMT4HL` (0x24), `PSMT4HH` (0x2C) [runtime/src/gs/gs.hpp:20]().
- **Depth Buffer Formats**: `PSMZ32` (0x30), `PSMZ24` (0x31), `PSMZ16` (0x32), `PSMZ16S` (0x3A) [runtime/src/gs/gs.hpp:21]().

Bits-per-pixel mapping is resolved using `bits_per_pixel()`, which maps formats to their respective bit depths (e.g., 32, 24, 16, 8, or 4 bits) [runtime/src/gs/gs.cpp:142-152](). Address calculations for linear and page-based access are handled by `page_address()` and `address32()` [runtime/src/gs/gs.cpp:132-135](), [runtime/src/gs/gs.hpp:67]().

Sources: [runtime/src/gs/gs.cpp:35-36](), [runtime/src/gs/gs.hpp:16-22](), [runtime/src/gs/gs.cpp:132-152]()

---

## Swizzle Tables and Layouts
Because the PS2 GS stores textures and framebuffers in specialized blocked layouts to optimize memory bandwidth, `gs.cpp` precomputes static lookup tables during initialization via `build_tables()` [runtime/src/gs/gs.cpp:79-118]().

The codebase defines mapping arrays for different bit depths:
- **32-bit & Z32**: `g_off32` and `g_offz32` using block lookup matrices `kBlock32` and `kBlockZ32` [runtime/src/gs/gs.cpp:65](), [runtime/src/gs/gs.hpp:69]()
- **16-bit & Z16**: `g_off16`, `g_off16s`, `g_offz16`, and `g_offz16s` using `kBlock16` and `kBlock16S` [runtime/src/gs/gs.cpp:66](), [runtime/src/gs/gs.hpp:69]()
- **8-bit & 4-bit**: `g_off8` and `g_off4` for indexed sub-pixel swizzling [runtime/src/gs/gs.cpp:67]()

```mermaid
graph TD
    A["ps2::gs::init"] --> B["build_tables"]
    B --> C["g_off32 / g_offz32"]
    B --> D["g_off16 / g_off16s"]
    B --> E["g_off8"]
    B --> F["g_off4"]
    C --> G["address32 / read_pixel"]
    D --> G
    E --> G
    F --> G

    subgraph "Code Entities"
    B
    C
    D
    E
    F
    G
    end
```
Sources: [runtime/src/gs/gs.cpp:65-118]()

---

## BitBLT Transfers and CLUT
Host-to-VRAM, VRAM-to-host, and VRAM-to-VRAM BitBLT (Bit Block Transfer) operations rely on transfer descriptor registers:
- `bitbltbuf`: Source and destination buffer configurations.
- `trxpos`: Transfer source/destination coordinates and rectangle direction.
- `trxreg`: Transfer width and height.
- `trxdir`: Transfer direction (host to VRAM, VRAM to host, VRAM to VRAM).

Indexed textures (`PSMT8`, `PSMT4`) require a Color Look-Up Table (CLUT), stored in `g_state.clut[512]` [runtime/src/gs/gs.hpp:43](), which maps indices to true RGBA color values during rasterization or sampling.

Sources: [runtime/src/gs/gs.hpp:38](), [runtime/src/gs/gs.hpp:43]()

---

## CSR, IMR, and Capture Diagnostics
The Control and Status Register (`g_csr`) and Interrupt Mask Register (`g_imr`) coordinate frame rendering sync, FIFO draining, and VSINT (Vertical Blank Interrupt) generation [runtime/src/gs/gs.cpp:39]().

For diagnostic purposes, the runtime supports draw logging and state capture (via `PS2_CAPTURE`). The Python utility `scripts/capture_view.py` processes capture logs (`draws.tsv`) and extracts render state, primitive descriptors, textures, and target formats into an interactive HTML report [scripts/capture_view.py:20-48]().

```python
# Conceptual extraction flow in scripts/capture_view.py
def describe(fields):
    prim, frame, zbuf, tex0, tex1, clamp, alpha, test = (int(f, 16) for f in fields[4:12])
    # Maps raw register values to human-readable primitive and texture parameters
```
Sources: [runtime/src/gs/gs.cpp:39](), [scripts/capture_view.py:20-48]()

---

# Page: WebGPU Compute Backend

# WebGPU Compute Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/ps2/video.hpp](runtime/include/ps2/video.hpp)
- [runtime/src/gs/gpu/blit.wgsl](runtime/src/gs/gpu/blit.wgsl)
- [runtime/src/gs/gpu/gpu.cpp](runtime/src/gs/gpu/gpu.cpp)
- [runtime/src/gs/gpu/gpu.hpp](runtime/src/gs/gpu/gpu.hpp)
- [runtime/src/gs/gpu/gs.wgsl](runtime/src/gs/gpu/gs.wgsl)
- [runtime/src/gs/raster.cpp](runtime/src/gs/raster.cpp)

</details>



## Purpose and Scope

The WebGPU compute backend (`ps2::gs::gpu`) provides high-performance hardware-accelerated Graphics Synthesizer (GS) emulation for `ps2-web-recomp` using WebGPU compute shaders. Instead of traditional graphics pipelines utilizing vertex and fragment shaders for all operations, the backend offloads pixel rasterization, texture swizzling/unswizzling, CLUT loading, local VRAM copies, and format resolution entirely to WebGPU compute shaders defined in `gs.wgsl`. Presentation and scaling are handled via a specialized rendering pipeline defined in `blit.wgsl`.

Sources: `runtime/src/gs/gpu/gpu.hpp:1-50`(), `runtime/src/gs/gpu/gpu.cpp:1-28`()

---

## 1. Pipeline Architecture and Compute Enums

The GPU backend manages a set of distinct compute pipelines corresponding to core GS tasks. These pipelines are enumerated in `gpu.cpp` and compiled against entry points in `gs.wgsl`.

```mermaid
graph TD
    subgraph "C++ Runtime [runtime/src/gs/gpu/gpu.cpp]"
        A["ps2::gs::gpu::draw"] --> B["Pipeline::kRaster"]
        C["ps2::gs::gpu::image_data"] --> D["Pipeline::kUpload"]
        E["ps2::gs::gpu::load_clut"] --> F["Pipeline::kLoadClut"]
        G["ps2::gs::gpu::local_copy"] --> H["Pipeline::kCopyRead / kCopyWrite"]
        I["ps2::gs::gpu::present"] --> J["Pipeline::kResolve / kDisplay"]
    end

    subgraph "WebGPU Shaders [runtime/src/gs/gpu/gs.wgsl]"
        B --> K["raster"]
        D --> L["upload"]
        F --> M["load_clut"]
        H --> N["copy_read / copy_write"]
        J --> O["resolve / display"]
    end

    Sources: ["runtime/src/gs/gpu/gpu.cpp:30-44()", "runtime/src/gs/gpu/gs.wgsl:1-13()"]
```

The core compute pipelines managed by `g_pipelines` include:
*   `kUpload`: Unpacks host pixel data into VRAM textures (`image_data`).
*   `kCopyRead` / `kCopyWrite`: Performs local VRAM-to-VRAM block transfers (`local_copy`).
*   `kLoadClut`: Uploads and expands Color Look-Up Tables (`load_clut`).
*   `kRaster`: Rasterizes primitive batches into VRAM (`draw`).
*   `kResolve` / `kDisplay`: Resolves framebuffers and prepares display buffers.

Sources: `runtime/src/gs/gpu/gpu.cpp:30-44()`

---

## 2. VRAM and Resource Buffer Layout

The WebGPU backend maps PS2 VRAM and operational parameters into structured storage and uniform buffers bound to `@group(0)` in `gs.wgsl`.

```mermaid
graph LR
    subgraph "WebGPU Bind Group @group(0) [runtime/src/gs/gpu/gs.wgsl]"
        B0["Binding 0: vram (atomic<u32>)"]
        B1["Binding 1: tables (u32 swizzle tables)"]
        B2["Binding 2: params (Uniform)"]
        B3["Binding 3: data (Primitive/Upload Data)"]
        B4["Binding 4: clut (Color Look-Up Table)"]
        B5["Binding 5: scratch (Scratchpad VRAM)"]
        B6["Binding 6: cache (Setup/Texture Cache)"]
        B7["Binding 7: decoded (Decoded Primitives)"]
    end

    Sources: ["runtime/src/gs/gpu/gs.wgsl:1-13()", "runtime/src/gs/gpu/gpu.cpp:66-78()"]
```

Key memory buffers allocated on the device (`g_device`) include:
*   `g_vram`: Holds the emulated 4MB/8MB GS VRAM space accessed as `array<atomic<u32>>` in `gs.wgsl` [runtime/src/gs/gpu/gpu.cpp:68](), [runtime/src/gs/gpu/gs.wgsl:5]().
*   `g_tables`: Stores swizzle and unswizzle lookup tables generated by `swizzle_tables()` [runtime/src/gs/gpu/gpu.cpp:25](), [runtime/src/gs/gpu/gs.wgsl:6]().
*   `g_params`: Uniform buffer passing pipeline parameters (`Params`) [runtime/src/gs/gpu/gs.wgsl:1-3]().
*   `g_clut`: Dedicated storage for 2048 CLUT slots [runtime/src/gs/gpu/gpu.cpp:36](), [runtime/src/gs/gpu/gs.wgsl:9]().

Sources: `runtime/src/gs/gpu/gpu.cpp:66-78()`, `runtime/src/gs/gpu/gs.wgsl:1-13()`

---

## 3. Pixel Addressing and Format Translation in WGSL

PS2 VRAM layout uses complex page-based swizzling schemes depending on the Pixel Storage Format (`PSM`). The WGSL compute shaders implement full hardware page decoding via helper functions (`page_addr`, `locate`, `fmt_of`, `addr`) [runtime/src/gs/gpu/gs.wgsl:51-218]().

| PSM Constant | Format Description | Page Width (`pw`) | Page Height (`ph`) | Table Offset Constant |
| :--- | :--- | :--- | :--- | :--- |
| `PSMCT32` | 32-bit RGBA | 64 | 32 | `T_OFF32` [runtime/src/gs/gpu/gs.wgsl:30]() |
| `PSMCT16` | 16-bit RGBA | 64 | 64 | `T_OFF16` [runtime/src/gs/gpu/gs.wgsl:32]() |
| `PSMT8` | 8-bit Indexed | 128 | 64 | `T_OFF8` [runtime/src/gs/gpu/gs.wgsl:36]() |
| `PSMT4` | 4-bit Indexed | 128 | 128 | `T_OFF4` [runtime/src/gs/gpu/gs.wgsl:37]() |
| `PSMZ32` | 32-bit Z-Buffer | 64 | 32 | `T_OFFZ32` [runtime/src/gs/gpu/gs.wgsl:31]() |

The `locate()` and `addr()` functions resolve $(x, y)$ coordinates in VRAM to atomic word indices and bit shifts based on these tables:

```rust
fn locate(psm: u32, bp: u32, bw: u32, x: u32, y: u32) -> Loc {
    // ... handles swizzling switch on psm ...
    return Loc((a & 0x3FFFFFu) >> 2u, shift, mask);
}
```

Sources: `runtime/src/gs/gpu/gs.wgsl:45-123()`, `runtime/src/gs/gpu/gs.wgsl:209-218()`

---

## 4. Batching, Pre-Operations, and Setup Cache

To maximize throughput, `gpu.cpp` batches primitive draws and schedules memory uploads (`PreOp`) relative to read/write dependencies [runtime/src/gs/gpu/gpu.cpp:137-175]().

```mermaid
graph TD
    subgraph "Command Scheduling [runtime/src/gs/gpu/gpu.cpp]"
        A["gpu::draw"] --> B["g_batch (Batch Struct)"]
        C["gpu::image_begin / data"] --> D["g_pre (PreOp Vector)"]
        E["gpu::load_clut"] --> D
        
        B --> F{"Dependency Check <br/> uploads_overlap()"}
        D --> F
        
        F -- "No Overlap" --> G["Batch Execution"]
        F -- "Conflict" --> H["Flush Pending Batch"]
        H --> G
    end

    Sources: ["runtime/src/gs/gpu/gpu.cpp:137-175()"]
```

*   `Batch`: Collects primitives, setup words (`g_setup_cache`), bounding boxes, and framebuffer attributes (`fbp`, `fbw`, `fpsm`) before dispatching to the compute rasterizer [runtime/src/gs/gpu/gpu.cpp:137-148]().
*   `PreOp`: Tracks texture uploads and CLUT loads, verifying memory region overlaps via `uploads_overlap()` to prevent hazard conditions before batch execution [runtime/src/gs/gpu/gpu.cpp:159-175]().
*   `g_tile_count` / `g_tile_fill`: Tile-based occupancy structures (128x128 grid) tracking pixel coverage for acceleration [runtime/src/gs/gpu/gpu.cpp:177-179]().

Sources: `runtime/src/gs/gpu/gpu.cpp:137-179()`

---

## 5. Presentation and Blit Pipeline (`blit.wgsl`)

When presenting frames to a surface or canvas (`present()`), the backend executes the `blit` render pipeline configured with `blit.wgsl` [runtime/src/gs/gpu/gpu.hpp:46](), [runtime/src/gs/gpu/gpu.cpp:52]().

```mermaid
graph TD
    subgraph "Blit Pipeline [runtime/src/gs/gpu/blit.wgsl]"
        A["vs (Vertex Shader) <br/> Fullscreen Triangle"] --> B["fs (Fragment Shader)"]
        B --> C["scene() <br/> Texture Sampling & Previous Frame Blend"]
        C --> D["edge_aa() <br/> Approximate Subpixel Edge AA"]
        D --> E["Output Final RGBA Color"]
    end

    Sources: ["runtime/src/gs/gpu/blit.wgsl:20-85()"]
```

Key features of `blit.wgsl`:
*   `sample()`: Performs scaled bicubic/bilinear-approximate texture reconstruction from source pixel buffers based on output target dimensions [runtime/src/gs/gpu/blit.wgsl:35-49]().
*   Blending: Supports temporal blending between current and previous frames (`blit.blend != 0u`) [runtime/src/gs/gpu/blit.wgsl:51-55]().
*   Edge Antialiasing (`edge_aa`): Evaluates local luminance gradients (`luma`) and direction vectors to perform fast approximate edge antialiasing when option `1u` is enabled via `set_video_options()` [runtime/src/gs/gpu/blit.wgsl:57-78](), [runtime/include/ps2/video.hpp:1-9]().

Sources: `runtime/src/gs/gpu/blit.wgsl:1-86()`, `runtime/include/ps2/video.hpp:1-9()`

---

# Page: Render Queue and Threading

# Render Queue and Threading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [runtime/src/gs/queue.cpp](runtime/src/gs/queue.cpp)
- [runtime/src/gs/queue.hpp](runtime/src/gs/queue.hpp)
- [scripts/capture_view.py](scripts/capture_view.py)

</details>



## Purpose and Scope
This page details the inter-thread communication infrastructure, packet dispatch mechanics, and render thread coordination used by the Graphics Synthesizer (GS) subsystem in `ps2-web-recomp`. It covers the lock-free-style atomic ring buffer (`ps2::gs::queue::Ring`), thread roles (`ps2::gs::queue::Role`), platform-specific synchronization primitives (Linux futex, Emscripten Atomics, and condition variables), and the lifecycle functions managing command execution, frame presentation, and read/write synchronization between emulation, Vector Units (VU), and rendering threads.

---

## 1. The GS Command Queue (`Ring`)
The GS subsystem decouples the Emotion Engine (EE) emulation thread from the rendering backend using asynchronous command queues defined in `runtime/src/gs/queue.hpp` [runtime/src/gs/queue.hpp:12-44]() and implemented in `runtime/src/gs/queue.cpp` [runtime/src/gs/queue.cpp:95-182](). 

The core data structure is the `Ring` class, which manages a contiguous byte buffer of fixed capacity. Communication utilizes atomic head and tail pointers (`head_`, `tail_`) along with flow-control atomic counters (`posted_`, `freed_`) to support single-producer/single-consumer (or multi-producer via thread-local outboxes) ring operations without heavy mutex locking on every post.

Message entries consist of a fixed-size `Header` followed by optional payload bytes [runtime/src/gs/queue.hpp:18-20]() [runtime/src/gs/queue.cpp:119-121]():
- `type`: Identifies the command type via the `ps2::gs::queue::Type` enum (`kWrap`, `kGif`, `kReset`, `kVblank`, `kPresent`, `kDownload`, `kVif1`, etc.) [runtime/src/gs/queue.hpp:14]().
- `bytes`: Length of the payload following the header [runtime/src/gs/queue.hpp:19]().
- `arg0`, `arg1`: Auxiliary arguments for light commands without auxiliary payloads [runtime/src/gs/queue.hpp:19]().

```mermaid
graph TD
    subgraph "Producer (Emulation Thread)"
        A["ps2::gs::queue::post()"] --> B["ps2::gs::queue::Ring::post()"]
    end
    subgraph "Ring Buffer Storage"
        B --> C["runtime/src/gs/queue.cpp buffer_"]
    end
    subgraph "Consumer (Render Thread)"
        C --> D["ps2::gs::queue::Ring::peek()"]
        D --> E["ps2::gs::queue::Ring::pop()"]
    end
    
    Sources: runtime/src/gs/queue.hpp:12-44, runtime/src/gs/queue.cpp:95-147
```

Sources: `runtime/src/gs/queue.hpp:12-44]`, `runtime/src/gs/queue.cpp:95-147]()`

---

## 2. Thread Roles and Outbox Routing
The runtime defines three distinct execution roles (`ps2::gs::queue::Role`) stored in thread-local storage via `ps2::gs::queue::role()` [runtime/src/gs/queue.hpp:16]() [runtime/src/gs/queue.cpp:29]():
- `Role::Emulation`: The primary EE CPU thread and IOP thread context.
- `Role::Vu`: The Vector Unit execution context (when active).
- `Role::Render`: The dedicated GS rendering and GPU submission thread.

Command routing is handled by `ps2::gs::queue::outbox()` [runtime/src/gs/queue.hpp:49]() [runtime/src/gs/queue.cpp:85-88](), which directs packets to the appropriate ring (such as `ps2::gs::queue::render()` or `ps2::gs::queue::vu()`) depending on the calling thread's active role.

```mermaid
graph TD
    subgraph "Thread Context Space"
        T1["Emulation Thread role() == Role::Emulation"] --> O["ps2::gs::queue::outbox()"]
        T2["VU Thread role() == Role::Vu"] --> O
    end
    subgraph "Destination Rings"
        O -->|"if VU active"| V["ps2::gs::queue::vu() Ring"]
        O -->|"otherwise"| R["ps2::gs::queue::render() Ring"]
    end
    
    Sources: runtime/src/gs/queue.hpp:46-49, runtime/src/gs/queue.cpp:29-88
```

Sources: `runtime/src/gs/queue.hpp:46-49]`, `runtime/src/gs/queue.cpp:29-88]()`

---

## 3. Synchronization and Wait Primitives
When the ring buffer is full during a `post()` operation or empty during `wait_for_work()`, threads suspend using platform-optimized wait operations (`ps2::gs::queue::wait()`) [runtime/src/gs/queue.cpp:60-69]():
- **Emscripten / WebAssembly**: Uses `emscripten_futex_wait` or `Atomics.waitAsync` via `ps2_wait_async` [runtime/src/gs/queue.cpp:51-56] [runtime/src/gs/queue.cpp:63] [runtime/src/gs/queue.cpp:169-171].
- **Linux**: Uses the fast atomic userspace futex syscall (`SYS_futex`) with private flags (`FUTEX_WAIT_PRIVATE` / `FUTEX_WAKE_PRIVATE`) [runtime/src/gs/queue.cpp:41-47] [runtime/src/gs/queue.cpp:64-65].
- **Other Platforms (Windows/macOS)**: Falls back to standard C++20 `std::atomic::wait` / `notify_all` or `std::condition_variable` wrappers [runtime/src/gs/queue.cpp:67] [runtime/src/gs/queue.cpp:77] [runtime/src/gs/queue.cpp:175-180].

A RAII helper struct `WaitTimer` automatically records microsecond durations spent waiting on synchronization barriers, aggregated per role via `ps2::gs::queue::waited_ms()` [runtime/src/gs/queue.cpp:32-38] [runtime/src/gs/queue.cpp:58].

Sources: `runtime/src/gs/queue.hpp:39-44]`, `runtime/src/gs/queue.cpp:32-79]()`

---

## 4. Pending Packet Processing and Flow Control
To prevent buffer fragmentation when a payload cannot fit contiguously at the end of the ring buffer, `Ring::post()` injects a padding header of type `Type::kWrap` and wraps the head pointer back to the beginning of `buffer_` [runtime/src/gs/queue.cpp:101-117]().

The consumer reads items using `Ring::peek()` [runtime/src/gs/queue.cpp:127-141](), which automatically skips over `kWrap` headers, returning valid `Header` structures and payload pointers. Once processed, the consumer calls `Ring::pop()` to advance the tail pointer and increment `freed_`, notifying any blocked producer threads via `ps2::gs::queue::notify()` [runtime/src/gs/queue.cpp:143-147]().

Sources: `runtime/src/gs/queue.cpp:100-147]()`

---

## 5. Presentation, Frame Copies, and Lifecycle APIs
The GS host API bridges command submission and window display through functions declared in `runtime/src/gs/gs.hpp` [runtime/src/gs/gs.hpp:83-91]():
- `ps2::gs::start_thread()`: Launches the render thread execution loop.
- `ps2::gs::flush_and_wait()`: Flushes all pending packets in the command queue and blocks until the render thread completes execution up to the current sync point.
- `ps2::gs::present()` / `ps2::gs::present(const DisplayRegs &regs)`: Submits the current display buffers for presentation to the host window or swapchain.
- `ps2::gs::copy_frame()`: Copies the current GS display buffer into a CPU-side `std::vector<std::uint32_t>` for headless or host-side frame capture.
- `ps2::gs::render_pending()`: Processes pending GPU draw commands within a specified millisecond time budget (`budget_ms`) [runtime/src/gs/gs.hpp:88]().

Sources: `runtime/src/gs/gs.hpp:83-91]`, `runtime/src/gs/gs.cpp`

---

# Page: IPU (MPEG-2 Decoder)

# IPU (MPEG-2 Decoder)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/dmac.cpp](runtime/src/dmac.cpp)
- [runtime/src/dmac.hpp](runtime/src/dmac.hpp)
- [runtime/src/ipu/NOTICE](runtime/src/ipu/NOTICE)
- [runtime/src/ipu/ipu.cpp](runtime/src/ipu/ipu.cpp)
- [runtime/src/ipu/ipu.hpp](runtime/src/ipu/ipu.hpp)
- [runtime/src/ipu/tables.hpp](runtime/src/ipu/tables.hpp)
- [runtime/src/vif.hpp](runtime/src/vif.hpp)

</details>



## Purpose and Scope
This page details the implementation of the Image Processing Unit (IPU) emulation within the `ps2-web-recomp` runtime. The IPU handles MPEG-2 decoding tasks—including Variable Length Coding (VLC), macroblock parsing, inverse discrete cosine transform (IDCT), color space conversion (CSC), and packet packing—facilitating full-motion video (FMV) playback. The core logic is implemented in `runtime/src/ipu/ipu.cpp` [runtime/src/ipu/ipu.cpp:1-716]() along with pre-calculated VLC/DCT decoding tables in `runtime/src/ipu/tables.hpp` [runtime/src/ipu/tables.hpp:1-145](), integrated with DMA channels via `runtime/src/dmac.cpp` [runtime/src/dmac.cpp:1-511]().

---

## IPU Architecture and Subsystems

The IPU subsystem is structured around a bitstream FIFO, lookup-table-based decoders for MPEG-2 syntax elements, an IDCT pipeline with configurable intra/non-intra quantization matrices, and register-controlled command execution.

```
+-----------------------------------------------------------------+
|                       IPU Subsystem                             |
|                                                                 |
|  +--------------------+       +------------------------------+  |
|  | Bitstream FIFO     | ----> | Lookup Tables (tables.hpp)   |  |
|  | (ipu.cpp g_in)     |       | (VLC, DCT, CBP, Motion, DC)  |  |
|  +--------------------+       +------------------------------+  |
|            ^                                 |                  |
|            | DMA (Channel 9 / IPU)           v                  |
|  +--------------------+       +------------------------------+  |
|  | DMAC               |       | Command Processor            |  |
|  | (dmac.cpp)         |       | (kBclr, kIdec, kCsc, kPack)  |  |
|  +--------------------+       +------------------------------+  |
+-----------------------------------------------------------------+
```
*Diagram 1: High-level architecture of the IPU subsystem linking bitstream ingestion, lookup tables, and command execution.*

Sources: `runtime/src/ipu/ipu.cpp`, `runtime/src/ipu/tables.hpp`, `runtime/src/dmac.cpp`

---

## Data Flow and Decoding Pipeline

The IPU receives compressed MPEG-2 streams via DMA or FIFO writes (`ipu_push`, `ipu_pull`) [runtime/src/dmac.cpp:19-20](), [runtime/src/ipu/ipu.hpp:16-17](). The stream is fed into an internal bitstream buffer (`g_in`), from which variable-length codes are parsed using pre-built flat array lookups [runtime/src/ipu/ipu.cpp:102-174]().

```
+------------------+     +-------------------+     +------------------+
| Compressed Stream| --> | Bitstream FIFO    | --> | VLC Decoder      |
| (DMAC / FIFO)    |     | (g_in / g_bit)    |     | (decode/peek)    |
+------------------+     +-------------------+     +------------------+
                                                            |
                                                            v
+------------------+     +-------------------+     +------------------+
| Output FIFO/RAM  | <-- | Color Space Conv. | <-- | IDCT / Quant     |
| (g_out / pack)   |     | (kCsc)            |     | (Tables::cosines)|
+------------------+     +-------------------+     +------------------+
```
*Diagram 2: Data flow pipeline for MPEG-2 macroblock decoding inside `ps2::ipu`.*

Sources: `runtime/src/ipu/ipu.cpp`

---

## Key Functions and Data Structures

### Core File and API Reference
- **`runtime/src/ipu/ipu.cpp`**: Main implementation of IPU control registers, command dispatch, bitstream parsing (`peek`, `get`, `decode`), and IDCT/CSC math [runtime/src/ipu/ipu.cpp:1-716]().
- **`runtime/src/ipu/ipu.hpp`**: Public header declaring state serialization, reset, MMIO access (`read32`, `write32`), FIFO queues, and DMA integration hooks (`dma_started`) [runtime/src/ipu/ipu.hpp:1-21]().
- **`runtime/src/ipu/tables.hpp`**: Static VLC and DCT lookup definitions, including macroblock address increments (`kMbAddressIncrement`), macroblock types, motion codes, and DCT tables (`kDctTable0`, `kDctTable1`) [runtime/src/ipu/tables.hpp:1-145]().
- **`runtime/src/dmac.cpp`**: DMA controller routing that interfaces data transfers into and out of the IPU via `ipu_pull` and `ipu_push` [runtime/src/dmac.cpp:19-20]().

### Core Command Set
The IPU processes commands initiated via MMIO writes (`g_command`), which include:
- `kBclr`: Bitstream buffer clear.
- `kIdec`: Intra macroblock decode.
- `kBdec`: Block decode.
- `kVdec`: Variable length decode.
- `kFdec`: Frame decode.
- `kSetiq` / `kSetvq`: Set intra/non-intra quantization matrices.
- `kCsc`: Color space conversion.
- `kPack`: Pixel packing for output DMA/FIFO.
- `kSetth`: Set transfer thresholds.

Sources: `runtime/src/ipu/ipu.cpp`, `runtime/src/ipu/ipu.hpp`, `runtime/src/ipu/tables.hpp`, `runtime/src/dmac.cpp`

---

# Page: IOP Subsystem

# IOP Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/iop/cpu.cpp](runtime/src/iop/cpu.cpp)
- [runtime/src/iop/hw.hpp](runtime/src/iop/hw.hpp)
- [runtime/src/iop/iop.hpp](runtime/src/iop/iop.hpp)
- [runtime/src/iop/kernel.cpp](runtime/src/iop/kernel.cpp)

</details>



## Purpose and Scope
This page provides an overview of the I/O Processor (IOP) emulation subsystem within `ps2-web-recomp`. The IOP is the PlayStation 2's secondary processor (a 33.8 MHz R3000A-based microcontroller) responsible for managing system services, handling I/O devices (pads, memory cards, CDVD), managing audio processing (SPU2), and orchestrating communication with the Emotion Engine (EE) via the SIF bridge.

The IOP runtime comprises an R3000 interpreter, a high-level emulation (HLE) kernel for IRX modules and library exports, hardware timers, and SIF RPC bridges.

For specific details, refer to the following child pages:
- [IOP Kernel and Module Libraries](#5.1) — IOP thread/job scheduler, HLE of IRX modules and library exports in `libs.cpp`, `io.cpp` file services.
- [SIF: EE-IOP Communication and RPC](#5.2) — SIF DMA, command packets, RPC bind/call, HLE servers for `fileio`/`loadfile`/`iopheap`.
- [SPU2 Audio and IOP Hardware](#5.3) — SPU2 cores, voices, ADPCM, ADSR envelopes, DMA and IRQA; IOP MMIO, interrupts and DMA controller.
- [CDVD, Disc Access and Controllers](#5.4) — CDVD/`cdvdfsv` emulation, ISO disc image reading, SIO2 pads and memory cards.

---

## Architecture Overview

The IOP subsystem bridges guest IRX driver modules, hardware registers, and the Emotion Engine runtime. It runs inside the unified execution loop alongside the EE, synchronized via cycle budgets.

```mermaid
title "IOP Subsystem High-Level Architecture"
graph TD
    A["EE Runtime / ps2::run"] -->| "Cycle Budget & SIF" | B[iop::run]
    B --> C[iop::Cpu R3000 Interpreter]
    C --> D[iop::kernel Scheduler & Syscalls]
    D --> E["HLE Modules (libs.cpp)"]
    D --> F["I/O Services (io.cpp)"]
    C --> G["Hardware Registers (hw.hpp)"]
    G --> H[SPU2 Audio]
    G --> I[SIF Bridge]
    G --> J[CDVD & SIO2]
    
    subgraph IOP["IOP Subsystem"]
        C
        D
        E
        F
        G
        H
        I
        J
    end
```
*Sources: `runtime/src/iop/iop.hpp:1-82` [iop/iop.hpp](), `runtime/src/iop/kernel.cpp:1-50` [iop/kernel.cpp]()*

---

## Sub-Topics and Child Pages

### 5.1. IOP Kernel and Module Libraries
The IOP kernel (`runtime/src/iop/kernel.cpp`) manages threads, synchronization primitives (semaphores, mutexes, event flags), alarms, and system calls. It emulates the PlayStation 2 OS kernel environment expected by IRX modules, routing library calls through high-level function bindings (`libs.cpp`) and virtual file system services (`io.cpp`).
- For details, see [IOP Kernel and Module Libraries](#5.1).

### 5.2. SIF: EE-IOP Communication and RPC
The Subsystem Interface (SIF) facilitates data transfer and remote procedure calls between the Emotion Engine and the IOP. It handles SIF DMA channels, command packet queues, RPC binding, and emulates core system servers such as `fileio`, `loadfile`, and `iopheap`.
- For details, see [SIF: EE-IOP Communication and RPC](#5.2).

### 5.3. SPU2 Audio and IOP Hardware
The SPU2 subsystem manages the dual-core sound processor, voice channels, ADPCM decoding, ADSR volume envelopes, and hardware IRQs. The hardware controller (`hw.hpp`) handles memory-mapped I/O (MMIO), interrupt controllers, and DMA channels for peripheral devices.
- For details, see [SPU2 Audio and IOP Hardware](#5.3).

### 5.4. CDVD, Disc Access and Controllers
CDVD and `cdvdfsv` modules handle communication with optical media, reading raw sectors from ISO disc images. The SIO2 serial interface controller manages controllers (DualShock 2 pads) and memory cards.
- For details, see [CDVD, Disc Access and Controllers](#5.4).

---

## Core Code Entities

The IOP runtime centers around a few primary classes and structures defined across the IOP codebase:

| Entity Name | Location | Role |
| :--- | :--- | :--- |
| `ps2::iop::Cpu` | `runtime/src/iop/iop.hpp` [iop/iop.hpp:23-28]() | R3000 register file (`r[32]`, `hi`, `lo`, `pc`, `npc`, control registers). |
| `ps2::iop::kernel::Thread` | `runtime/src/iop/kernel.cpp` | IOP thread control block, priority, status (`kReady`, `kRun`, etc.), and thread context. |
| `ps2::iop::hw` | `runtime/src/iop/hw.hpp` [iop/hw.hpp:9-25]() | MMIO routing, interrupt controller, and DMA channel management. |
| `ps2::iop::register_hle` | `runtime/src/iop/iop.hpp` [iop/iop.hpp:62]() | Registers high-level emulation handlers for IOP library imports. |

```mermaid
title "IOP Control Flow and Execution Bridge"
graph LR
    EE["Emotion Engine"] -->| "SIF / MMIO" | HW["iop::hw::write"]
    HW --> INT["iop::hw::raise_interrupt"]
    INT --> KRN["iop::kernel"]
    KRN --> CPU["iop::execute"]
    CPU --> HLE["HLE Function Bindings"]
```
*Sources: `runtime/src/iop/iop.hpp:54-80` [iop/iop.hpp](), `runtime/src/iop/hw.hpp:14-21` [iop/hw.hpp]()*

---

# Page: IOP Kernel and Module Libraries

# IOP Kernel and Module Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/iop/cpu.cpp](runtime/src/iop/cpu.cpp)
- [runtime/src/iop/hw.hpp](runtime/src/iop/hw.hpp)
- [runtime/src/iop/io.cpp](runtime/src/iop/io.cpp)
- [runtime/src/iop/io.hpp](runtime/src/iop/io.hpp)
- [runtime/src/iop/iop.hpp](runtime/src/iop/iop.hpp)
- [runtime/src/iop/kernel.cpp](runtime/src/iop/kernel.cpp)
- [runtime/src/iop/kernel.hpp](runtime/src/iop/kernel.hpp)
- [runtime/src/iop/libs.cpp](runtime/src/iop/libs.cpp)

</details>



## Purpose and Scope
This page covers the Input/Output Processor (IOP) subsystem's core infrastructure within `ps2-web-recomp`, focusing on the R3000 kernel scheduler, event queue management, High-Level Emulation (HLE) of IRX module library exports implemented in `libs.cpp`, and file I/O services provided by `io.cpp`.

---

## IOP Thread and Job Scheduler Architecture

The IOP kernel manages multitasking via a priority-based preemptive thread scheduler and a deterministic event/job scheduler. 

### Thread States and Scheduling
Threads are represented by the `Thread` structure defined in `runtime/src/iop/kernel.hpp` [runtime/src/iop/kernel.hpp:25-42](). Thread states include `kRun`, `kReady`, `kWait`, `kSuspend`, `kWaitSuspend`, and `kDormant`. The function `best_ready()` scans active threads to locate the runnable thread with the highest priority (lowest integer value) and tie-breaking order [runtime/src/iop/kernel.cpp:89-96]().

When a thread switch occurs, `do_switch()` saves the outgoing CPU context (`g_cpu`), updates states, and loads the incoming thread context [runtime/src/iop/kernel.cpp:98-117]().

### Event and Job Scheduling
Asynchronous actions, timers, SIF callbacks, and driver events are managed by a priority queue of `Event` objects sorted by execution timestamp (`at`) and sequence (`seq`) [runtime/src/iop/kernel.cpp:42-48](). The `Job` structure and `JobKind` enumeration define scheduled operations such as hard timers, alarms, SPU ticks, and DMA completions [runtime/src/iop/kernel.hpp:54-70]().

```mermaid
title "IOP Kernel Scheduling and Dispatch Loop"

graph TD
    subgraph "Kernel Scheduler"
        A[CpuExecute] --> B[CheckEvents]
        B -->|Event Due| C[DispatchJob]
        A -->|Time Slice / Yield| D[do_switch]
        D --> E[best_ready]
        E -->|Select Thread| F[RestoreCpuContext]
    end
    
    subgraph "Code Entities"
        A -.->|invokes| G[execute runtime/src/iop/cpu.cpp:61-211]
        C -.->|executes| H[JobHandler runtime/src/iop/kernel.hpp:75]
        D -.->|modifies| I[g_threads runtime/src/iop/kernel.cpp:66]
    end
```
**Sources:** `runtime/src/iop/kernel.hpp`, `runtime/src/iop/kernel.cpp`, `runtime/src/iop/cpu.cpp`

---

## HLE of IRX Modules and Library Exports (`libs.cpp`)

Many IOP modules (IRXs) are implemented using High-Level Emulation (HLE) rather than interpreting raw MIPS binaries. This avoids executing complex initialization code and improves performance.

### Library Linkage and Registration
Guest modules import functions via stub tables. During module loading, `link_imports()` and `relink_hle_imports()` scan memory for import headers (`0x41E00000u`) and either link them to native C++ HLE handlers via `kHleOpcode` (`0x3Fu`) or direct guest jump targets [runtime/src/iop/kernel.cpp:129-169]().

### HLE Function Definitions
In `libs.cpp`, libraries are defined using helper functions like `def()` and argument extraction utilities like `arg()`, which reads parameters from registers `a0`–`a3` or the stack pointer (`r[29]`) [runtime/src/iop/libs.cpp:32-39]().

```mermaid
title "HLE Module Import and Dispatch Flow"

graph LR
    subgraph "Guest Module"
        A[GuestImportStub] -->|Executes Opcode| B[kHleOpcode runtime/src/iop/iop.hpp:19]
    end
    
    subgraph "Kernel Dispatch"
        B --> C[call_hle runtime/src/iop/iop.hpp:63]
        C --> D[HleFunction runtime/src/iop/libs.cpp:35]
    end
    
    subgraph "Library Implementation"
        D --> E[arg runtime/src/iop/libs.cpp:32]
        D --> F[def runtime/src/iop/libs.cpp:34]
    end
```
**Sources:** `runtime/src/iop/kernel.cpp`, `runtime/src/iop/libs.cpp`, `runtime/src/iop/iop.hpp`

### Synchronization and Memory Primitives
The kernel library runtime implements comprehensive OS primitives mirroring the IOP OS kernel:
* **Semaphores (`Sema`)**: Track counts, maximum limits, attributes, and waiting thread queues [runtime/src/iop/libs.cpp:82-86]() with operations like `signal_sema` [runtime/src/iop/libs.cpp:142-155]().
* **Event Flags (`EventFlag`)**: Bitmask state tracking with condition matching (`event_matches`, `set_event`) [runtime/src/iop/libs.cpp:88-91, 157-184]().
* **Mailboxes (`Mbx`)**: Message passing queues between threads [runtime/src/iop/libs.cpp:93-97, 186-202]().
* **Memory Pools**: Fixed-size (`Fpl`) and variable-size (`Vpl`) memory block allocators [runtime/src/iop/libs.cpp:99-114]().

**Sources:** `runtime/src/iop/libs.cpp`

---

## IOP File Services (`io.cpp`)

File operations from `ioman` and related I/O modules are routed to `io.cpp` to handle device-agnostic file descriptor allocation and stream operations [runtime/src/iop/io.cpp:38-42]().

### Device Abstraction
`device_of()` parses file paths to determine the target hardware or software interface (e.g., `cdrom0:`, `rom0:`, `host:`) [runtime/src/iop/io.cpp:30-36](). 
* **`cdrom`**: Resolves files against the mounted ISO image using `disc::find` and reads sectors via `disc::read` [runtime/src/iop/io.cpp:49-53, 89-94]().
* **`rom`**: Emulates built-in ROM files like `ROMVER` [runtime/src/iop/io.cpp:54-64]().

### `ioman` Integration
`install_io()` registers the `ioman` library exports and hooks system calls for `open`, `close`, `read`, `write`, `lseek`, and `getstat` [runtime/src/iop/io.cpp:142-171](). Writes to file descriptors `1` and `2` are redirected to the IOP TTY output facility [runtime/src/iop/io.cpp:100, 154]().

**Sources:** `runtime/src/iop/io.cpp`, `runtime/src/iop/io.hpp`

---

# Page: SIF: EE-IOP Communication and RPC

# SIF: EE-IOP Communication and RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/iop/sif.cpp](runtime/src/iop/sif.cpp)
- [runtime/src/iop/sif.hpp](runtime/src/iop/sif.hpp)

</details>



## Purpose and Scope

The Subsystem Interface (SIF) provides the communication bridge between the Emotion Engine (EE) and the I/O Processor (IOP) in the PlayStation 2 architecture. This page covers the technical implementation of SIF DMA transfers, command packet structures, the Remote Procedure Call (RPC) binding and invocation lifecycle, and High-Level Emulation (HLE) servers such as `fileio`, `loadfile`, and `iopheap` within `ps2-web-recomp`.

Sources: `runtime/src/iop/sif.cpp:1-21` [runtime/src/iop/sif.cpp:1-21](), `runtime/src/iop/sif.hpp:1-15` [runtime/src/iop/sif.hpp:1-15]()

---

## 1. SIF Architecture and Control Registers

The SIF module manages control registers, mailbox flags (`g_msflag` and `g_smflag`), SIF registers (`g_sreg`), and communication channels [runtime/src/iop/sif.cpp:71-83](). The EE and IOP use these mechanisms to synchronize state, send command packets, and initiate DMA transfers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        EE["Emotion Engine CPU"]
        IOP["I/O Processor R3000"]
        Mailbox["SIF Mailbox Flags"]
        RPCServer["RPC Servers"]
    end

    subgraph "Code Entity Space"
        EE_Read["ps2::sif::ee_read"]
        SetReg["ps2::sif::set_reg"]
        CallFunc["ps2::sif::call"]
        BindFunc["ps2::sif::bind"]
        ServersMap["ps2::sif::g_servers"]
    end

    EE -->|Writes registers| SetReg
    IOP -->|Polls Mailbox| Mailbox
    CallFunc -->|Looks up| ServersMap
    BindFunc -->|Registers/Queues| ServersMap
    EE_Read -->|Reads EE/Scratchpad| EE
```
*Figure 1: SIF Architecture mapping system components to code entities.*

Sources: `runtime/src/iop/sif.cpp:71-95` [runtime/src/iop/sif.cpp:71-95](), `runtime/src/iop/sif.hpp:16-18` [runtime/src/iop/sif.hpp:16-18]()

---

## 2. SIF DMA and Command Packets

Communication packets sent across the SIF bridge conform to specific structures defining headers, transaction identifiers, and payload addresses [runtime/src/iop/sif.cpp:35-48]().

### Packet Layouts

- `Header`: Contains `size_word`, destination address `dest`, command ID `cid`, and options `opt` [runtime/src/iop/sif.cpp:35-38]().
- `Call`: Extends the packet header to include RPC parameters such as `record_id`, `packet_addr`, `rpc_id`, `client_data`, `rpc_number`, `send_size`, and receive buffers [runtime/src/iop/sif.cpp:40-43]().
- `Rend`: Response packet structure utilized for bind confirmations and call completions [runtime/src/iop/sif.cpp:45-48]().

Packets are dispatched via `send()`, which appends serialized packet bytes to `g_outgoing` and invokes `pump()` [runtime/src/iop/sif.cpp:97-101]().

```mermaid
graph TD
    subgraph "Data Flow"
        PacketInput["Raw Packet Bytes"] --> ParseHeader["Header Interpretation"]
        ParseHeader --> CheckType{"Command Type?"}
        CheckType -->|Bind| BindHandler["ps2::sif::bind"]
        CheckType -->|Call| CallHandler["ps2::sif::call"]
        CheckType -->|OtherData| OtherDataHandler["ps2::sif::other_data"]
        CallHandler --> SendReply["ps2::sif::reply_call"]
    end
```
*Figure 2: SIF command packet processing pipeline.*

Sources: `runtime/src/iop/sif.cpp:35-119` [runtime/src/iop/sif.cpp:35-119](), `runtime/src/iop/sif.cpp:184-199` [runtime/src/iop/sif.cpp:184-199]()

---

## 3. RPC Bind and Call Mechanisms

The RPC protocol enables the EE to invoke routines implemented on the IOP. 

### Binding (`bind`)
When an EE client binds to an RPC server, `bind()` inspects `g_servers` [runtime/src/iop/sif.cpp:143](). If the server is registered, a response `Rend` packet is immediately sent back [runtime/src/iop/sif.cpp:144](). If the server is not yet active, the bind request is deferred into `g_binds` with a timeout deadline [runtime/src/iop/sif.cpp:148]().

### Calling (`call`)
When an EE thread invokes an RPC call via `call()`, the target server ID is extracted by applying XOR with `kServerXor` (`0xACACACACu`) [runtime/src/iop/sif.cpp:151-154](). 

- **HLE Servers**: If `it->second.hle` is true, the IOP time is synchronized via `sync_iop()`, the `HleServer` function `invoke` is executed, and reply scheduling is queued using `kHleReplyUsec` latency [runtime/src/iop/sif.cpp:161-171]().
- **Standard IOP Servers**: Requests are marshaled into `g_requests` under the server's queue ID, and `deliver_request()` wakes up the corresponding IOP thread waiting on `kWaitRpc` [runtime/src/iop/sif.cpp:121-129, 173-182]().

Sources: `runtime/src/iop/sif.cpp:121-182` [runtime/src/iop/sif.cpp:121-182]()

---

## 4. HLE Servers (`fileio`, `loadfile`, `iopheap`)

To bypass the overhead and complexity of running full IOP IRX module binaries for basic OS services, `ps2-web-recomp` implements High-Level Emulation (HLE) servers for subsystems such as file I/O, module loading, and IOP heap management.

### Interface and Callbacks

HLE servers are registered using `register_hle_server()` [runtime/src/iop/sif.hpp:25](). The server callback matches the `HleServer` function signature:

```cpp
using HleServer = std::function<bool(std::uint32_t method, std::uint32_t args, std::uint32_t args_size, std::uint32_t ret, std::uint32_t ret_size)>;
```
[runtime/src/iop/sif.hpp:14-14]()

When an RPC call targets an HLE-backed server, the runtime executes the lambda or handler directly against EE memory buffers, populating return values and completing the call via `complete_call()` [runtime/src/iop/sif.hpp:26](). An artificial delay (`kHleReplyUsec`) is introduced to ensure guest games observing thread scheduling and latencies do not outpace expected IOP response windows [runtime/src/iop/sif.cpp:30-33]().

Sources: `runtime/src/iop/sif.cpp:30-33` [runtime/src/iop/sif.cpp:30-33](), `runtime/src/iop/sif.hpp:14-26` [runtime/src/iop/sif.hpp:14-26]()

---

# Page: SPU2 Audio and IOP Hardware

# SPU2 Audio and IOP Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/iop/hw.cpp](runtime/src/iop/hw.cpp)
- [runtime/src/iop/spu2.cpp](runtime/src/iop/spu2.cpp)
- [runtime/src/iop/spu2.hpp](runtime/src/iop/spu2.hpp)

</details>



## Purpose and Scope
This page covers the implementation of the PlayStation 2 SPU2 (Sound Processing Unit 2) audio subsystem and the IOP (Input/Output Processor) hardware runtime within `ps2-web-recomp`. It details the dual-core SPU2 architecture, voice allocation, ADPCM block decoding, ADSR envelope generation, SPU2 DMA transfers, and IRQ generation. It also details the IOP memory-mapped I/O (MMIO), interrupt controller (`g_istat`, `g_imask`, `g_dicr`), and the IOP DMA controller channels.

---

## SPU2 Dual-Core and Voice Architecture
The SPU2 subsystem consists of two identical processing cores (`Core`), each containing 24 independent voices (`Voice`), shared RAM, and global volume/reverb parameters [runtime/src/iop/spu2.cpp:66-76](). 

Each voice maintains its own ADPCM decoding state, pitch, volume registers, and an ADSR envelope generator. Voices process audio samples in batches (`kBatch = 32`) [runtime/src/iop/spu2.cpp:24](). The core execution pipeline decodes 28-sample compressed ADPCM blocks from SPU2 RAM (`g_ram`), applies digital filter coefficients, scales by the ADSR envelope, and mixes the output into stereo buffers.

### ADPCM Decoding and Filters
ADPCM blocks contain a 16-bit header (shift, filter index, and flags) followed by compressed 4-bit nibbles [runtime/src/iop/spu2.cpp:106-112](). The decode function `decode_block()` reads filter coefficients from a predefined table (`kFilter`), applies previous sample states (`v.s1`, `v.s2`), and writes decoded PCM samples to the voice buffer [runtime/src/iop/spu2.cpp:107-122]().

```mermaid
graph TD
    A["VoiceBuffer"] --> B["decode_block"]
    B --> C["RAMHeaderFetch"]
    C --> D["ADPCMSampleExtraction"]
    D --> E["FilterApplication"]
    E --> F["SampleClamping"]
    F --> G["EnvelopeScaling"]
    G --> H["VoiceMixer"]

    subgraph "Code Entities"
    B
    end
```
*Sources: [runtime/src/iop/spu2.cpp:106-132](), [runtime/src/iop/spu2.cpp:179-191]()*

### ADSR Envelope Generator
Envelope state transitions are driven by the `Envelope` struct and `update_envelope()` function [runtime/src/iop/spu2.cpp:33-47, 148-169](). The envelope cycles through distinct phases:
* `kAttack`: Increases level based on `adsr1` rate until maximum level (`0x7FFF`) is reached [runtime/src/iop/spu2.cpp:151-153]().
* `kDecay`: Decreases level towards the sustain level [runtime/src/iop/spu2.cpp:155-158]().
* `kSustain`: Maintains or modulates level according to sustain rate and exponential flags [runtime/src/iop/spu2.cpp:159-161]().
* `kRelease`: Rapidly attenuates volume to zero upon key-off events [runtime/src/iop/spu2.cpp:162-165]().

Sources: [runtime/src/iop/spu2.cpp:33-175]()

---

## SPU2 Transfer, DMA, and IRQ Handling
Core memory transfers are handled by SPU2 DMA (`spu2::dma`) and direct register writes. SPU2 RAM (`g_ram`) is 1 MB (`kRamWords = 1u << 20`) shared across cores [runtime/src/iop/spu2.cpp:21, 78]().

When voice decoding or block loading crosses specific memory boundaries, `check_irq()` evaluates whether the current memory address matches the SPU2 IRQ address register (`irqa`) [runtime/src/iop/spu2.cpp:94-104](). If matched and enabled (`k.attr & 0x40u`), it asserts the core interrupt flag and triggers an IOP hardware interrupt line via `hw::raise_interrupt(kSpuLine)` [runtime/src/iop/spu2.cpp:96-102]().

```mermaid
graph TD
    A["IOPDMAController"] -->|start_dma| B["spu2::dma"]
    B --> C["CoreRAMWrite"]
    C --> D["check_irq"]
    D -->|MatchFound| E["hw::raise_interrupt"]
    E --> F["IOPInterruptController"]

    subgraph "Code Entities"
    B
    D
    E
    end
```
*Sources: [runtime/src/iop/spu2.cpp:94-104](), [runtime/src/iop/hw.cpp:105-120]()*, [runtime/src/iop/spu2.hpp:18]()

Sources: [runtime/src/iop/spu2.cpp:94-104](), [runtime/src/iop/spu2.hpp:10-25]()

---

## IOP Hardware, MMIO and Interrupt Controller
The IOP hardware layer (`runtime/src/iop/hw.cpp`) mediates physical memory accesses, MMIO routing, interrupt management, and DMA channel coordination.

### Physical Address Decoding and MMIO
Memory access functions (`read8`, `read16`, `read32`, `write8`, `write16`, `write32`) translate virtual addresses through `phys()`, checking whether the target resides in IOP RAM (`is_ram`), the 1 KB scratchpad memory (`is_scratchpad`), or peripheral MMIO registers via `hw::read` and `hw::write` [runtime/src/iop/hw.cpp:20-67]().

### Interrupt Controller (`hw`)
The IOP interrupt controller manages interrupt status (`g_istat`), masks (`g_imask`), control (`g_ictrl`), and DMA interrupt control registers (`g_dicr`, `g_dicr2`) [runtime/src/iop/hw.cpp:73-77](). 
* `raise_interrupt(unsigned line)`: Sets the corresponding bit in `g_istat` [runtime/src/iop/hw.cpp:136-138]().
* `next_pending_interrupt()`: Evaluates active masked interrupts, including cascaded DMA interrupt flags, returning the highest-priority pending interrupt line [runtime/src/iop/hw.cpp:161-173]().
* `acknowledge_interrupt(unsigned line)`: Clears pending interrupt flags upon CPU service [runtime/src/iop/hw.cpp:175-183]().

### DMA Controller
The IOP DMA controller manages 14 channels (`g_dma`) [runtime/src/iop/hw.cpp:81-84](). `start_dma()` inspects channel descriptors (MADR, BCR, CHCR) and dispatches transfers to appropriate device handlers such as `spu2::dma` (channels 4 and 7) or `sio2::arm_dma` (channels 11 and 12) [runtime/src/iop/hw.cpp:105-116](). Upon transfer completion, `dma_done()` updates channel control bits and raises interrupt line 8 (`g_istat |= 8u`) [runtime/src/iop/hw.cpp:185-192]().

Sources: [runtime/src/iop/hw.cpp:20-192]()

---

# Page: CDVD, Disc Access and Controllers

# CDVD, Disc Access and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recomp/snr2.cpp](recomp/snr2.cpp)
- [recomp/snr2.hpp](recomp/snr2.hpp)
- [runtime/include/ps2/disc.hpp](runtime/include/ps2/disc.hpp)
- [runtime/src/disc.cpp](runtime/src/disc.cpp)
- [runtime/src/iop/cdvd.cpp](runtime/src/iop/cdvd.cpp)
- [runtime/src/iop/cdvdfsv.cpp](runtime/src/iop/cdvdfsv.cpp)
- [runtime/src/iop/sio2.cpp](runtime/src/iop/sio2.cpp)
- [runtime/src/iop/sio2.hpp](runtime/src/iop/sio2.hpp)
- [scripts/disc.py](scripts/disc.py)

</details>



## Purpose and Scope

This page documents the implementation of the CDVD (Compact Disc / DVD) subsystem, ISO disc image parsing, the `cdvdfsv` remote procedure call server, and the SIO2 serial I/O subsystem handling controllers (pads) and memory cards within `ps2-web-recomp`. These components bridge guest IOP module requests and hardware register accesses to host-side files and input devices.

Sources:
- `runtime/include/ps2/disc.hpp:1-32` [runtime/include/ps2/disc.hpp:1-32]()
- `runtime/src/iop/sio2.hpp:1-24` [runtime/src/iop/sio2.hpp:1-24]()

---

## 1. ISO Disc Image Reading and Sector Access

The host-side disc abstraction (`ps2::disc`) handles opening ISO/BIN/IMG files, parsing ISO 9660 Primary Volume Descriptors (PVD), building file index maps, and managing dual-layer (DVD9) boundary locations.

### Key Functions and Data Structures
- `ps2::disc::open(const std::string &path)`: Opens a disc image file, resolves file size via platform-specific seek operations, and indexes both layers [runtime/src/disc.cpp:65-84]().
- `ps2::disc::index_layer(std::uint32_t pvd_sector, std::uint32_t base)`: Locates and reads the ISO 9660 PVD, recursively walking the directory tree using `ps2::disc::walk()` to populate `g_index` [runtime/src/disc.cpp:31-61]().
- `ps2::disc::find(const std::string &raw)`: Normalizes file paths (stripping drive letters, converting backslashes, ignoring trailing version semicolons) and queries `g_index` [runtime/src/disc.cpp:122-133]().
- `ps2::disc::read(std::uint32_t sector, std::uint32_t count, void *out)`: Reads 2048-byte sectors from the underlying `g_reader` callback [runtime/src/disc.cpp:110-116]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Disc Image File"] --> B["ISO 9660 Parser"]
        B --> C["File Index Map"]
        C --> D["Sector Reader"]
    end
    subgraph "Code Entity Space"
        A1["ps2::disc::open"] --> B1["ps2::disc::index_layer"]
        B1 --> C1["ps2::disc::find"]
        D1["ps2::disc::read"] --> E1["ps2::disc::g_reader"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources:
- `runtime/include/ps2/disc.hpp:1-32` [runtime/include/ps2/disc.hpp:1-32]()
- `runtime/src/disc.cpp:31-138` [runtime/src/disc.cpp:31-138]()

---

## 2. CDVD and CDVDFSV Emulation

The IOP subsystem implements both the low-level CDVD driver (`cdvdman`) and the SIF-based file server (`cdvdfsv`) which handles asynchronous file requests and sector streaming from the EE guest.

### CDVD Driver (`cdvdman`)
`ps2::iop::kernel::install_cdvd()` registers high-level emulation (HLE) functions for `cdvdman` (library `0x0101`) [runtime/src/iop/cdvd.cpp:78-90]().
- `sceCdRead` (`4`): Initiates sector reads via `start_read()`, scheduling a `kJobCdRead` asynchronous job [runtime/src/iop/cdvd.cpp:93-96]().
- `sceCdSeek` (`7`): Schedules `kJobCdSeek` for head seeking emulation [runtime/src/iop/cdvd.cpp:98-107]().
- `sceCdSearchFile` (`10`): Queries `disc::find()` to return sector location and size for requested files [runtime/src/iop/cdvd.cpp:109-119]().
- `sceCdSync` (`11`): Blocks current IOP threads on `g_cd.sync_waiters` until active operations complete [runtime/src/iop/cdvd.cpp:120-126]().

### CDVD File Server (`cdvdfsv`)
`ps2::iop::kernel::install_cdvdfsv()` registers SIF HLE remote servers (`0x80000592u` through `0x80000597u`) [runtime/src/iop/cdvdfsv.cpp:37-158]().
- Server `0x80000595u` handles asynchronous command packets (`sceCdRead`, streaming commands, and IOP-side reads) [runtime/src/iop/cdvdfsv.cpp:100-145]().
- Streaming commands (`cmd == 2`) track sequential sector positions using `g_stream_pos` and dispatch asynchronous jobs [runtime/src/iop/cdvdfsv.cpp:114-126]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["EE Guest RPC Request"] --> B["SIF HLE Server"]
        B --> C["Asynchronous Job Scheduler"]
        C --> D["Disc Sector Reader"]
    end
    subgraph "Code Entity Space"
        A1["ps2::iop::kernel::install_cdvdfsv"] --> B1["sif::register_hle_server"]
        B1 --> C1["ps2::iop::kernel::schedule"]
        C1 --> D1["ps2::iop::kernel::read_to_ee"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources:
- `runtime/src/iop/cdvd.cpp:78-170` [runtime/src/iop/cdvd.cpp:78-170]()
- `runtime/src/iop/cdvdfsv.cpp:37-158` [runtime/src/iop/cdvdfsv.cpp:37-158]()

---

## 3. SIO2 Subsystem: Controllers and Memory Cards

The SIO2 (Serial I/O 2) interface manages communication with DualShock 2 controllers (pads) and memory cards.

### Core Structures and State (`ps2::iop::sio2`)
- `Pad`: Tracks connection state, button bitmasks (`buttons`), analog stick positions (`axes`), mode (`kDigital`, `kAnalog`, `kPressure`, `kConfig`), and configuration flags [runtime/src/iop/sio2.cpp:24-32]().
- `Feel`: Manages motor rumble states and pressure-sensitive button thresholds [runtime/src/iop/sio2.cpp:36-40]().
- `Card`: Represents a 8MB memory card (`kCardBytes = 528 * 0x4000`), holding data buffers, dirty flags, and presence states [runtime/src/iop/sio2.cpp:47-57]().

### Request Dispatch
- `controller(int port, std::size_t at, std::uint32_t out_size)`: Processes incoming controller command streams (such as `0x42` for polling buttons/motors and `0x43`/`0x44` for mode configuration) and populates output buffers [runtime/src/iop/sio2.cpp:73-167]().
- `load_card()`: Loads memory card images from `g_options.memcard_path` into host memory upon first access [runtime/src/iop/sio2.cpp:175-182]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SIO2 Register Write"] --> B["Command Packet Parser"]
        B --> C["Controller State Machine"]
        B --> D["Memory Card Access"]
    end
    subgraph "Code Entity Space"
        A1["ps2::iop::sio2::write"] --> B1["ps2::iop::sio2::controller"]
        A1 --> C1["ps2::iop::sio2::memory_card"]
        B1 --> D1["ps2::iop::sio2::Pad"]
        C1 --> E1["ps2::iop::sio2::Card"]
    end
    A --> A1
    B --> B1
    B --> C1
    C --> D1
    D --> E1
```
Sources:
- `runtime/src/iop/sio2.cpp:24-195` [runtime/src/iop/sio2.cpp:24-195]()
- `runtime/src/iop/sio2.hpp:1-24` [runtime/src/iop/sio2.hpp:1-24]()

---

# Page: Hosts and Frontends

# Hosts and Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/main.cpp](host/main.cpp)
- [host/web.cpp](host/web.cpp)
- [scripts/serve.py](scripts/serve.py)

</details>



## Purpose and Scope

The `ps2-web-recomp` runtime can be embedded into multiple host environments, allowing the statically recompiled PlayStation 2 system to execute natively as a desktop application or within a modern web browser via WebAssembly and WebGPU. 

This page provides a high-level overview of the host and frontend layers. For detailed information, see the child pages:
- [Native Runner (ps2run)](#6.1)
- [Web Frontend (ps2web + shell.html)](#6.2)

```mermaid
graph TD
    subgraph "Hosts and Frontends"
        A["host/main.cpp"] -->|"Native CLI & SDL2"| C["ps2::run"]
        B["host/web.cpp"] -->|"Emscripten & WebGPU"| C
    end
    subgraph "Server Infrastructure"
        D["scripts/serve.py"] -->|"COOP/COEP & Range Requests"| B
    end
```
Sources: [host/main.cpp:1-166](), [host/web.cpp:1-512](), [scripts/serve.py:1-229]()

---

## 6.1 Native Runner (`ps2run`)

The native runner provides a command-line interface (`ps2run`) for executing recompiled ELFs on desktop operating systems. It handles initialization, CLI parameter parsing (such as disc images, memory cards, frame counts, and debugging flags), and optional SDL2 windowing and input handling.

For details, see [Native Runner (ps2run)](#6.1).

Sources: [host/main.cpp:24-116]()

---

## 6.2 Web Frontend (`ps2web + shell.html`)

The web frontend compiles the runtime into WebAssembly using Emscripten. It bridges browser APIs with the hardware emulation subsystems, providing WebGPU-accelerated rendering (`host/web.cpp`), asynchronous disc streaming via HTTP range requests, audio output via AudioWorklets, and multiplayer coordination servers (`scripts/serve.py`).

For details, see [Web Frontend (ps2web + shell.html)](#6.2).

Sources: [host/web.cpp:25-116](), [scripts/serve.py:54-81]()

---

# Page: Native Runner (ps2run)

# Native Runner (ps2run)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/main.cpp](host/main.cpp)
- [host/profile.cpp](host/profile.cpp)
- [host/profile.hpp](host/profile.hpp)
- [host/window.cpp](host/window.cpp)
- [host/window.hpp](host/window.hpp)

</details>



The native runner (`ps2run`) serves as the primary standalone host application for executing statically recompiled PlayStation 2 (PS2) binaries on desktop operating systems. It coordinates command-line argument parsing, platform window creation via SDL2, native graphics/GPU context attachment, game controller and keyboard input handling, haptic feedback rumble, headless discovery and exploration modes, state snapshots, and statistical profiling hooks.

---

## 1. CLI Options and Execution Lifecycle

The entry point for the native runner is located in `host/main.cpp`. It parses command-line flags to configure emulation parameters (`ps2::g_options`), loads the target ELF binary, handles state snapshot loading/saving, and drives the system execution loop.

### Command-Line Parameter Parsing
The application expects an ELF path followed by various optional flags [host/main.cpp:24-33]():
- **Execution bounds**: `--frames <n>`, `--run <n>`, `--frame-every <n>`
- **Hardware config**: `--ntsc`, `--pal`, `--widescreen`, `--disc <image.iso>`, `--memcard <card.ps2>`, `--patches <file>`
- **Debugging & Tracing**: `--trace-syscalls`, `--trace-io`, `--trace-threads`, `--trace-iop`, `--trace-iop-hle`, `--misses <file>`
- **State management**: `--save-state <frame:file>`, `--load-state <file>`
- **Automated Inputs**: `--press <frame:button[+button][:frames]>`, `--axis <spec>`
- **Host Windowing**: `--window`, `--fullscreen`

### Boot Sequence and Execution Flow
Once arguments are parsed, `main()` registers generated recompiled code and VU microcode symbols, loads the ELF file via `ps2::load_elf()`, boots the machine context via `ps2::boot()`, and initiates the main run loop `ps2::run()` [host/main.cpp:121-149]().

```mermaid
graph TD
    A["main(argc, argv)"] --> B["Parse CLI Arguments"]
    B --> C{Window Enabled?}
    C -- Yes --> D["open_window(fullscreen)"]
    C -- No --> E["Register Generated Code & VU"]
    D --> E
    E --> F["ps2::load_elf(argv[1], entry)"]
    F --> G["ps2::boot(entry, args)"]
    G --> H{Load State Specified?}
    H -- Yes --> I["ps2::load_state(load_path)"]
    H -- No --> J["ps2::run()"]
    I --> J
    J --> K["Exit Status"]

    style A fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

*Sources: [host/main.cpp:24-156]()*, *[host/window.hpp:5-6]()*

---

## 2. SDL2 Windowing, Input, and GPU Backends

When launched with windowing enabled (`--window` or `--fullscreen`), `ps2run` initializes SDL2 subsystems for window management, rendering fallback, audio output, controller polling, and native GPU context bridging (`host/window.cpp`).

### Window and Renderer Creation
The host attempts to create an accelerated SDL renderer (`SDL_RENDERER_ACCELERATED`), falling back to a software renderer (`SDL_RENDERER_SOFTWARE`) if hardware acceleration is unavailable [host/window.cpp:71-79](). 

### GPU Surface Attachment (`WindowTarget`)
To support native GPU rendering (such as WebGPU via `wgpu-native` or Metal), the host queries window manager metadata (`SDL_GetWindowWMInfo`) to extract native surface handles [host/window.cpp:81-121]():
- **macOS / Cocoa**: Creates an `SDL_MetalView` and extracts the underlying `CAMetalLayer` surface [host/window.cpp:91-101]().
- **X11 / Linux**: Extracts the X11 `Display` pointer and window ID [host/window.cpp:103-110]().
- **Wayland / Linux**: Extracts the Wayland `display` and `surface` pointers [host/window.cpp:111-117]().

These handles are wrapped in a `ps2::WindowTarget` structure and passed directly to the runtime via `ps2::attach_window(target)` [host/window.cpp:86-120]().

### Input Mapping and Rumble
Input handling supports both keyboard bindings (`kKeys`) mapping to DualShock 2 buttons and `SDL_GameController` mappings (`kPadButtons`) [host/window.cpp:32-58](). Controller states are polled each frame, updating controller button bitmasks, axis values, and analog triggers [host/window.cpp:157-180]().

Additionally, motor rumble feedback requested by the emulation core is translated into SDL haptic rumble calls (`SDL_GameControllerRumble`) with rate-limiting to prevent saturation of the controller driver [host/window.cpp:128-143]().

```mermaid
graph TD
    A["run_window(...)"] --> B["SDL_Init / SDL_CreateWindow"]
    B --> C["create_renderer()"]
    C --> D["attach_gpu()"]
    D --> E["Query SDL_GetWindowWMInfo"]
    E --> F{"Subsystem Type"}
    F -- "Cocoa / Metal" --> G["SDL_Metal_CreateView & CAMetalLayer"]
    F -- "X11" --> H["Extract X11 Display & Window ID"]
    F -- "Wayland" --> I["Extract Wayland Display & Surface"]
    G --> J["ps2::attach_window(target)"]
    H --> J
    I --> J
    J --> K["Enter Emulation Loop"]

    style A fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

*Sources: [host/window.cpp:71-121](), [host/window.cpp:128-180]()*

---

## 3. Headless Explore Mode and Dynamic Discovery

To assist with ahead-of-time recompilation discovery and testing, `ps2run` includes an explore mode triggered via `learn_in_game_folder()` [host/main.cpp:46-60]().

When an `entries.txt` file exists alongside the disc image path:
1. Interpreter mode is forcefully enabled (`ps2::g_options.interpret = true`) to catch uncompiled code paths [host/main.cpp:50]().
2. Known function entry points are loaded into `g_known_entries` [host/main.cpp:52-53]().
3. A miss callback (`ps2::g_options.on_miss`) is registered to intercept uncompiled target discoveries, automatically appending new instruction offsets to `entries.txt` as they are encountered [host/main.cpp:54-58]().

*Sources: [host/main.cpp:35-60]()*

---

## 4. Statistical Profiling Hooks

When compiled with `PS2_PROFILE`, `ps2run` provides low-overhead statistical profiling using POSIX interval timers and Unix signal handlers (`host/profile.cpp`).

### Implementation Details
- **Signal Configuration**: An interval timer (`setitimer` with `ITIMER_PROF`) generates periodic `SIGPROF` signals every millisecond [host/profile.cpp:62-65]().
- **Sampling Hook**: The `sample()` signal handler intercepts the interrupted instruction pointer (`REG_RIP`) from the thread's `ucontext_t` [host/profile.cpp:29-31]().
- **Bucketing**: Samples falling within the base address range of the executable are mapped into PC offset slots (`g_hits`), while stack pointers are inspected to record caller context (`g_caller_hits`) [host/profile.cpp:33-40](). External library calls are resolved using `dladdr()` and tallied in `g_outside_hits` [host/profile.cpp:41-47](), [host/profile.cpp:95-104]().
- **Report Generation**: Upon completion, `write_profile()` dumps collected hit frequencies and symbol resolutions to a specified text output file [host/profile.cpp:84-107]().

```mermaid
graph TD
    A["start_profile(from_frame)"] --> B["dl_iterate_phdr(find_base)"]
    B --> C["Configure ITIMER_PROF (1ms interval)"]
    C --> D["Arm SIGPROF Signal Handler (sample)"]
    D --> E["Emulation Running"]
    E --> F["SIGPROF Fires"]
    F --> G["Extract RIP from ucontext_t"]
    G --> H{RIP within Base Range?}
    H -- Yes --> I["Increment g_hits[offset]"]
    H -- No --> J["Inspect Stack / Resolve via dladdr"]
    J --> K["Increment g_outside_hits"]
    E --> L["write_profile(path)"]
    L --> M["Dump Hit Map to Disk"]

    style A fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
```

*Sources: [host/profile.cpp:29-107]()*, *[host/profile.hpp:5-6]*

---

# Page: Web Frontend (ps2web + shell.html)

# Web Frontend (ps2web + shell.html)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/web.cpp](host/web.cpp)
- [runtime/include/ps2/video.hpp](runtime/include/ps2/video.hpp)
- [runtime/src/gs/gpu/blit.wgsl](runtime/src/gs/gpu/blit.wgsl)
- [scripts/serve.py](scripts/serve.py)
- [web/shell.html](web/shell.html)

</details>



## Purpose and Scope
This page documents the web frontend architecture of `ps2-web-recomp`, which enables running statically recompiled PlayStation 2 games inside modern web browsers via WebAssembly and WebGPU. It covers the Emscripten integration layer (`host/web.cpp`), the browser user interface and touch controls (`web/shell.html`), the WebGPU presentation and post-processing blit shader (`runtime/src/gs/gpu/blit.wgsl`), audio ring buffering, and the development/multiplayer server (`scripts/serve.py`).

---

## 1. Emscripten Bindings and Chunked Disc Streaming

The web runner environment bridges the C++ core execution loop with web APIs using Emscripten macros (`EM_JS` and `EM_ASYNC_JS`). Because PS2 disc images (ISO files) are often gigabytes in size, the frontend does not load the entire disc into memory upfront. Instead, it implements a demand-paging cache using HTTP Range requests.

The disc is divided into fixed-size chunks (`kChunk` of 256 KB) managed by `Slot` structures. When the emulator requests a block of data from the disc image, `host/web.cpp` checks active memory slots. If a chunk is missing, `ps2web_fetch` issues an asynchronous HTTP `GET` request with a `Range` header specifying the exact byte offset and size. Emscripten atomic operations (`Atomics.store`, `Atomics.notify`) synchronize background fetch completions with the synchronous emulation threads running inside WebAssembly workers.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["host/web.cpp:ps2web_fetch"] -->|Fetch HTTP Range| B["scripts/serve.py:Handler"]
        B -->|Read Disc ISO| C["disc.iso"]
        A -->|Atomics Wait/Notify| D["host/web.cpp:Slot"]
        D -->|Data Available| E["ps2::disc"]
    end

    subgraph "Natural Language Space"
        F["Browser WebAssembly Worker"] -->|Demand Paging| G["HTTP Range Server"]
        G -->|Chunked ISO Stream| F
    end

    style A stroke:#000,stroke-width:1px
    style B stroke:#000,stroke-width:1px
    style C stroke:#000,stroke-width:1px
    style D stroke:#000,stroke-width:1px
    style E stroke:#000,stroke-width:1px
```
*Diagram 1: Disc streaming data flow linking `host/web.cpp` range fetching to `scripts/serve.py` and the emulated storage layer.*

Sources: `host/web.cpp:25-45`, `host/web.cpp:147-183`, `scripts/serve.py:170-175`

---

## 2. Browser Interface and Shell Layout

The user interface shell (`web/shell.html`) provides an immersive environment containing the main rendering canvas, remote streaming view ports for multiplayer, status readouts, and a configurable touch gamepad overlay for mobile devices.

### Key Shell Components
- **Canvas & Remote Stage**: Manages `#canvas` for local WebGPU/WebGL rendering and `#remote` for WebRTC guest video streams (`web/shell.html:11-16`).
- **Control Bar (`#bar`)**: Houses status messages (`#status`), performance statistics (`#stats`), and interactive settings dropdowns (`web/shell.html:18-23`).
- **Touch Gamepad Overlay**: Dynamically adjusts when `body.touch` is enabled, rendering virtual analog sticks (`.stick`, `.knob`), directional pads (`.dpad`), face buttons (`.face`), and shoulder bumpers (`.shoulders`) with safe-area insets for mobile viewports (`web/shell.html:32-97`).

```mermaid
graph TD
    UI["web/shell.html"] --> STAGE["#stage"]
    STAGE --> CANVAS["canvas (#canvas)"]
    STAGE --> REMOTE["video (#remote)"]
    UI --> BAR["#bar"]
    BAR --> STATUS["#status"]
    BAR --> STATS["#stats"]
    UI --> TOUCH["Touch Controls (.controls)"]
    TOUCH --> DPAD["D-Pad (.dpad)"]
    TOUCH --> FACE["Face Buttons (.face)"]
    TOUCH --> STICKS["Analog Sticks (.stick)"]

    style UI stroke:#000,stroke-width:1px
    style STAGE stroke:#000,stroke-width:1px
    style CANVAS stroke:#000,stroke-width:1px
    style REMOTE stroke:#000,stroke-width:1px
    style BAR stroke:#000,stroke-width:1px
    style STATUS stroke:#000,stroke-width:1px
    style STATS stroke:#000,stroke-width:1px
    style TOUCH stroke:#000,stroke-width:1px
    style DPAD stroke:#000,stroke-width:1px
    style FACE stroke:#000,stroke-width:1px
    style STICKS stroke:#000,stroke-width:1px
```
*Diagram 2: DOM hierarchy and UI structure within `web/shell.html`.*

Sources: `web/shell.html:1-100`

---

## 3. WebGPU Presentation and Blit Pipeline

Post-processing, scaling, and display presentation are handled via WebGPU/Canvas blit routines. The project includes a WGSL shader (`runtime/src/gs/gpu/blit.wgsl`) that performs screen scaling, frame blending for motion interpolation, and fast approximate edge antialiasing (FXAA-like edge smoothing).

### Blit Shader Implementation Details
- **Vertex Stage (`vs`)**: Generates a full-screen quad procedurally from the `vertex_index` builtin without requiring explicit vertex buffers (`runtime/src/gs/gpu/blit.wgsl:20-27`).
- **Bicubic/Bilinear Scaling (`sample`)**: Applies pixel-art or retro-aware scaling constraints based on viewport dimensions (`runtime/src/gs/gpu/blit.wgsl:35-49`).
- **Edge Antialiasing (`edge_aa`)**: Computes luma values across neighboring pixels (`nw`, `ne`, `sw`, `se`) and conditionally blends high-contrast geometry edges when option flags (`blit.options & 1u`) are enabled (`runtime/src/gs/gpu/blit.wgsl:59-78`).
- **Video Options API**: Display flags can be updated dynamically via `set_video_options` declared in `runtime/include/ps2/video.hpp`.

Sources: `runtime/src/gs/gpu/blit.wgsl:1-86`, `runtime/include/ps2/video.hpp:1-9`

---

## 4. Audio Ring Buffer and Synchronization

Audio synchronization between the native core emulation loop and browser audio contexts is managed via a lock-free ring buffer structure (`AudioRing`) inside `host/web.cpp`.

```
+-------------------------------------------------------------+
|                     AudioRing Structure                     |
|  - write: atomic index                                      |
|  - read:  atomic index                                      |
|  - capacity: kAudioFrames (16384)                           |
|  - samples: int16_t[kAudioFrames * 2] (Stereo PCM)          |
+-------------------------------------------------------------+
```

The emulation thread writes SPU2 audio samples into the ring buffer. An AudioWorklet or browser audio consumer reads from the `read` pointer, maintaining low-latency audio output even under variable frame delivery times. Frame completion is synchronized through MessageChannels and `requestAnimationFrame` hooks (`ps2web_frame_done`) to prevent visual tearing or audio buffer underruns (`host/web.cpp:96-116`).

Sources: `host/web.cpp:152-170`, `host/web.cpp:96-116`

---

## 5. Local Development Server and Multiplayer Signaling (`serve.py`)

Running web recompiled binaries requires strict cross-origin isolation headers (COOP/COEP) to enable high-resolution timers (`SharedArrayBuffer`). The bundled development server (`scripts/serve.py`) fulfills these requirements and provides additional utilities for debugging and WebRTC multiplayer relaying.

### Key Features of `serve.py`
- **Cross-Origin Isolation Headers**: Injects `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: require-corp`, and `Cross-Origin-Resource-Policy: same-origin` into HTTP responses (`scripts/serve.py:77-79`).
- **HTTP Range Requests**: Implements partial content handlers (`206 Partial Content`) allowing the browser to stream chunks of the disc ISO (`scripts/serve.py:170-175`).
- **Gzip Compression**: Automatically serves pre-compressed assets (`.gz`) when accepted by the client browser (`scripts/serve.py:162-169`).
- **Multiplayer Signaling (`/room`)**: Relays WebRTC signaling messages between a host browser and invited guest browsers via thread-safe in-memory inboxes (`scripts/serve.py:91-143`).

Sources: `scripts/serve.py:54-175`, `scripts/serve.py:77-79`

---

# Page: Tooling, Tests and Diagnostics

# Tooling, Tests and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/regress.sh](scripts/regress.sh)
- [tests/README.md](tests/README.md)
- [tests/codegen_fallthrough.py](tests/codegen_fallthrough.py)

</details>



The ps2-web-recomp project includes a suite of test scripts, automated regression frameworks, profiling utilities, and game-specific diagnostic tools. These tools ensure correctness across the recompiler pipeline, runtime environment, and graphics backends.

For details, see the child pages:
- [Test Suite](#7.1)
- [Profiling and Capture Tools](#7.2)
- [Game-Specific Notes and Docs](#7.3)

---

## Regression Testing and Verification

The repository contains automated regression tests targeting both the ahead-of-time recompiler (`eerecomp`) and native runtime execution (`ps2run`). Synthetic tests construct ELFs in-memory to verify compiler analyses, while integration scripts (`scripts/regress.sh`) run headless game instances to compare frame digests and cycle counts [scripts/regress.sh:1-44](), [tests/codegen_fallthrough.py:1-37]().

```mermaid
graph TD
    sub5["scripts/regress.sh"] -->|"replay"| sub6["ps2run"]
    sub6 -->|"output frames"| sub7["sha256sum"]
    sub7 -->|"compare"| sub8["games/game/regress.txt"]
    sub9["tests/codegen_fallthrough.py"] -->|"invokes"| sub10["eerecomp"]
    sub10 -->|"generates C++"| sub11["clang++ / g++"]
```
*Figure 1: Verification workflow mapping helper scripts to compiler and runtime components.*

Sources: `scripts/regress.sh`, `tests/codegen_fallthrough.py`, `tests/README.md`

---

## 7.1 Test Suite

The test suite covers static analysis passes, instruction decoding, code generation edge cases, and runtime subsystem behavior. Python scripts in `tests/` execute synthetic translation checks without requiring proprietary game assets [tests/README.md:1-16](). 

- **Recompiler Unit & Regression Tests**: Scripts like `tests/codegen_fallthrough.py`, `tests/analysis_tailcall.py`, and `tests/elf_bss.py` validate control flow analysis, ELF BSS section handling, and delay slot handling [tests/README.md:1-12]().
- **Integration Regressions**: `scripts/regress.sh` manages frame recording, state loading, and headless execution comparisons to detect divergences in the native runtime [scripts/regress.sh:1-96]().

For details, see [Test Suite](#7.1).

Sources: `scripts/regress.sh`, `tests/codegen_fallthrough.py`, `tests/README.md`

---

## 7.2 Profiling and Capture Tools

Performance analysis and debugging of graphics pipelines rely on dedicated profiling scripts and rendering capture diagnostics.

```mermaid
graph TD
    sub12["PS2_CAPTURE"] -->|"draw logs"| sub13["capture_view.py"]
    sub14["bench.sh"] -->|"measures performance"| sub15["ps2run"]
    sub16["profile_report.py"] -->|"analyzes hotspots"| sub15
```
*Figure 2: Profiling and diagnostic toolchain architecture.*

- **Capture Utilities**: Tools such as `capture_view.py` parse and display draw logs generated via `PS2_CAPTURE` flags.
- **Performance Harnesses**: Shell and Python utilities (`bench.sh`, `profile_report.py`, `gpu_profile.py`) collect cycle metrics and GPU workload distributions.

For details, see [Profiling and Capture Tools](#7.2).

Sources: `scripts/regress.sh`

---

## 7.3 Game-Specific Notes and Docs

Certain titles require unique workarounds, patch definitions, memory layouts, or specialized pipeline tooling. Documentation files within `docs/` and auxiliary Python scripts in the workspace encapsulate these title-specific parameters.

- **Documentation**: Includes titles like `docs/gt3.md` and `templates.md`.
- **Title Helpers**: Scripts such as `gt4_core.py` and MGS stage tooling handle specialized ELF structures and overlay loading schemes.

For details, see [Game-Specific Notes and Docs](#7.3).

Sources: `tests/README.md`

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/regress.sh](scripts/regress.sh)
- [tests/README.md](tests/README.md)
- [tests/analysis_tailcall.py](tests/analysis_tailcall.py)
- [tests/codegen_fallthrough.py](tests/codegen_fallthrough.py)
- [tests/gt3_core_test.py](tests/gt3_core_test.py)
- [tests/gt3_initialization_test.cpp](tests/gt3_initialization_test.cpp)
- [tests/gt3_state_test.cpp](tests/gt3_state_test.cpp)
- [tests/kernel_exit_delete_thread_test.cpp](tests/kernel_exit_delete_thread_test.cpp)
- [tests/sif_scratchpad_test.cpp](tests/sif_scratchpad_test.cpp)

</details>



## Purpose and Scope

The `ps2-web-recomp` test suite validates the correctness of both ahead-of-time static recompilation tooling (`eerecomp`) and the underlying C++ runtime subsystems (Emotion Engine kernel, SIF communication, GS/IOP components, and hardware state serialization). It comprises Python-based static analysis and codegen tests, standalone C++ runtime unit tests, and shell-based native regression replay runners.

Sources: [`tests/README.md:1-17](), [`scripts/regress.sh:1-97]()

---

## Python Recompiler and Analysis Regressions

Python scripts in `tests/` construct synthetic ELF binaries and execute validation checks on recompiler analysis passes and porting utilities without requiring full game distributions [tests/README.md:1-4]().

### Key Test Scripts and Data Flow
- `tests/analysis_tailcall.py`: Verifies control-flow and address-taken function analysis, ensuring functions with tail calls outside their image boundaries are correctly identified and rejected or handled [tests/analysis_tailcall.py:1-42].
- `tests/codegen_fallthrough.py`: Injects synthetic MIPS instructions (such as branch-delay-slot patterns followed by untranslated blocks) into a temporary ELF file, invokes `eerecomp`, and runs `clang++` or `g++` to verify syntactic validity of generated C++ code [tests/codegen_fallthrough.py:1-37].
- `tests/gt3_core_test.py`: Tests `scripts/gt4_core.py` container unpacking (`CORE.GT3`/`CORE.GT4` zlib-compressed sections into valid ELFs) and exercises shell script executable selection logic from `scripts/port.sh` [tests/gt3_core_test.py:1-111].

```mermaid
graph TD
    subgraph "Python Test Space"
        TC["tests/analysis_tailcall.py"]
        CF["tests/codegen_fallthrough.py"]
        GC["tests/gt3_core_test.py"]
    end
    subgraph "Tooling Space"
        EE["build/tools/eerecomp"]
        G4["scripts/gt4_core.py"]
        PS["scripts/port.sh"]
    end
    TC -->|"invokes"| EE
    CF -->|"invokes"| EE
    GC -->|"tests"| G4
    GC -->|"mocks/parses"| PS
```
*Diagram 1: Natural Language to Code Entity mapping for Python recompiler analysis tests.*

Sources: [`tests/README.md:1-17](), [`tests/analysis_tailcall.py:1-42](), [`tests/codegen_fallthrough.py:1-32](), [`tests/gt3_core_test.py:1-111]()

---

## C++ Runtime, Kernel, and Hardware Subsystem Tests

C++ unit tests under `tests/` validate core subsystems including thread lifecycle management, interrupt routing, hardware state serialization schemas, and scratchpad DMA transfers.

### Key C++ Test Modules
- `tests/kernel_exit_delete_thread_test.cpp`: Validates kernel primitives (`ExitThread`, `ExitDeleteThread`, `StartThread`), ensuring that deleting the active thread triggers correct stack unwinding (`ps2::kUnwind`), enters idle state (`ps2::kIdle`), and correctly schedules lower-priority ready threads [tests/kernel_exit_delete_thread_test.cpp:1-97].
- `tests/gt3_state_test.cpp`: Exercises state serialization (`ps2::state::Writer` and `Reader`), confirming that version 7 snapshot layouts correctly restore CPU state, interrupt latches, and PHY registers, while unsupported versions (e.g., version 0, 1, 8) are explicitly rejected prior to mutating memory [tests/gt3_state_test.cpp:1-77].
- `tests/gt3_initialization_test.cpp`: Tests `ps2::hw` interrupt delivery, INT/DMAC mask/acknowledgment rules, i.Link initialization stubs (`iop::hw`), and legacy hardware state migration for snapshot versions 2 through 6 [tests/gt3_initialization_test.cpp:1-124].
- `tests/sif_scratchpad_test.cpp`: Validates SIF DMA descriptor parsing, confirming that DMA transfers correctly resolve scratchpad memory base addresses (`ps2::kScratchpadBase`) over overlapping main-RAM aliases [tests/sif_scratchpad_test.cpp:1-76].

```mermaid
graph TD
    subgraph "C++ Test Modules"
        KT["tests/kernel_exit_delete_thread_test.cpp"]
        ST["tests/gt3_state_test.cpp"]
        IT["tests/gt3_initialization_test.cpp"]
        SIT["tests/sif_scratchpad_test.cpp"]
    end
    subgraph "Runtime Code Entities"
        KRN["ps2::kernel"]
        STE["ps2::state"]
        HW["ps2::hw / iop::hw"]
        SIF["ps2::sif"]
    end
    KT -->|"tests"| KRN
    ST -->|"tests"| STE
    IT -->|"tests"| HW
    SIT -->|"tests"| SIF
```
*Diagram 2: Natural Language to Code Entity mapping for C++ runtime and kernel subsystem tests.*

Sources: [`tests/kernel_exit_delete_thread_test.cpp:1-97](), [`tests/gt3_state_test.cpp:1-77](), [`tests/gt3_initialization_test.cpp:1-124](), [`tests/sif_scratchpad_test.cpp:1-76]()

---

## Native Regression Runner (`scripts/regress.sh`)

The native regression harness (`scripts/regress.sh`) automates headless native runs of configured games to detect regressions in the runtime or translation pipeline [scripts/regress.sh:1-17].

### Recording and Replay Mechanics
- **Recording Mode (`record`)**: Executes `ps2run` natively with specified frame counts and button press schedules (e.g., `--press 300:start`), captures `.ppm` frames into a temporary directory, computes SHA-256 digests for each frame, and serializes the run configuration and digests into `games/<game>/regress.txt` [scripts/regress.sh:48-72].
- **Replay & Verification Mode**: Runs the target game using parameters stored in `regress.txt`, compares newly generated frame hashes against recorded hashes via `diff`, and reports differences in cycle counts, frame output, or termination behavior [scripts/regress.sh:33-44, 83-96].

Sources: [`scripts/regress.sh:1-97]()

---

## Execution Guide

### Running Recompiler Analysis Regressions
```sh
cmake -S . -B build/tools -DCMAKE_BUILD_TYPE=Release
cmake --build build/tools --target eerecomp
python3 tests/analysis_tailcall.py
python3 tests/codegen_fallthrough.py
python3 tests/gt3_core_test.py
```
Sources: [`tests/README.md:1-17](), [`tests/gt3_core_test.py:33-38]()

### Running Native Regressions
```sh
scripts/regress.sh record <game> --frames 3000
scripts/regress.sh <game>
```
Sources: [`scripts/regress.sh:1-16]()

---

# Page: Profiling and Capture Tools

# Profiling and Capture Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/profile.cpp](host/profile.cpp)
- [host/profile.hpp](host/profile.hpp)
- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [scripts/bench.sh](scripts/bench.sh)
- [scripts/capture_view.py](scripts/capture_view.py)
- [scripts/gpu_profile.py](scripts/gpu_profile.py)
- [scripts/profile_report.py](scripts/profile_report.py)

</details>



This page details the instrumentation, profiling runners, and diagnostic capture utilities provided by `ps2-web-recomp`. These tools allow developers to measure CPU and GPU execution times, analyze bottlenecks in recompiled game code versus runtime systems, and inspect Graphics Synthesizer (GS) draw calls, textures, and register states using specialized reporting scripts and HTML viewers.

---

## 1. Native Benchmarking Pipeline (`bench.sh`)

The benchmarking script `scripts/bench.sh` automates the measurement of recompiled games natively from pre-recorded save states. It evaluates CPU time per frame, isolates performance hotspots, and optionally profiles GPU pipeline utilization.

### Execution Flow and Options

The script accepts a target game directory, save state file paths, and optional parameters (`--frames`, `--scale`, `--gpu`) [scripts/bench.sh:4-19](). It dynamically resolves the game's executable ELF file by inspecting `SYSTEM.CNF` or scanning the game's `patched/` and `core.elf` paths [scripts/bench.sh:22-28]().

For each specified save state, `bench.sh` performs two distinct execution phases using the native runner `ps2run`:
1. **Timing Pass**: Runs the game with `PS2_TIME` enabled to extract raw frame timing logs [scripts/bench.sh:35-36]().
2. **CPU Profile Pass**: Executes the game with `PS2_PROFILE` enabled from a frame offset determined by the loaded save state, writing sample counts to a temporary profile file [scripts/bench.sh:37-38](). It then invokes `profile_report.py` to aggregate the profile data [scripts/bench.sh:39]().
3. **GPU Profile Pass** (Optional): If `--gpu` is specified, it runs with `PS2_GPU_PROFILE` active and invokes `gpu_profile.py` [scripts/bench.sh:40-42]().

```mermaid
graph TD
    A["bench.sh"] --> B["ps2run (Timing Pass)"]
    A --> C["ps2run (CPU Profile Pass)"]
    C --> D["profile_report.py"]
    A --> E["ps2run (GPU Profile Pass) [Optional]"]
    E --> F["gpu_profile.py"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/bench.sh:1-46`*

Sources: `scripts/bench.sh:1-46`

---

## 2. CPU Profiling and Sampling (`profile.hpp`, `profile.cpp`, `profile_report.py`)

CPU profiling relies on statistical sampling via POSIX interval timers and signal handlers (`SIGPROF`), avoiding instrumentation overhead in recompiled blocks.

### Sampling Implementation

The runtime profiler is initialized via `start_profile()` [host/profile.cpp:70-82](). It uses `dl_iterate_phdr()` to locate the base load address of the binary (`g_base`) [host/profile.cpp:49-55](). It configures `sigaction` to capture `SIGPROF` signals driven by an `ITIMER_PROF` interval timer running at 1000 microsecond intervals [host/profile.cpp:57-66]().

When a `SIGPROF` signal fires, the `sample()` handler inspects the instruction pointer (`REG_RIP`) from the hardware context [host/profile.cpp:29-32](). 
* If the PC falls within the binary's address range (`g_base` to `g_base + kSlots`), the relative offset is converted into a slot index, and hit counts (`g_hits`) are incremented [host/profile.cpp:33-37]().
* If execution is outside recompiled blocks, the caller address from the stack pointer (`REG_RSP`) is checked against `g_caller_hits` [host/profile.cpp:38-40]().
* Other external samples are hashed into an `g_outside_pc` table for external library attribution [host/profile.cpp:41-47]().

Upon completion, `write_profile()` dumps raw sample counts, caller hits, and resolved external function symbols to disk [host/profile.cpp:84-107]().

```mermaid
graph TD
    A["SIGPROF Signal"] --> B["sample() [host/profile.cpp:29]"]
    B --> C{"In Binary Range?"}
    C -- Yes --> D["Increment g_hits [host/profile.cpp:35]"]
    C -- No --> E["Check Caller Stack REG_RSP [host/profile.cpp:38]"]
    E --> F["Hash External PC into g_outside_pc [host/profile.cpp:41]"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `host/profile.cpp:29-47`, `host/profile.hpp:1-7`*

### Profile Reporting (`profile_report.py`)

`scripts/profile_report.py` parses the output of `PS2_PROFILE` logs and maps instruction addresses back to function names using system `nm -C` symbol tables [scripts/profile_report.py:8-16](). 

It categorizes functions into subsystems using regular expressions via `group()` [scripts/profile_report.py:19-32]():
* `gen::m_[A-Za-z0-9_]+?_unit_` $\to$ Game code per module
* `gen::` $\to$ Main program game code
* `ps2::vu` / `vu1_` $\to$ Vector Unit runtime
* `ps2::gs` / `ps2::gif` $\to$ Graphics Synthesizer / GIF
* `ps2::iop` $\to$ IOP subsystem

Sources: `scripts/profile_report.py:1-73`, `host/profile.cpp:1-107`, `host/profile.hpp:1-7`

---

## 3. GPU Pipeline Profiling (`gpu_profile.py`)

GPU profiling (`gpu_profile.py`) parses logs generated by setting the `PS2_GPU_PROFILE` environment variable (capturing frame ranges, start/end timestamps, pipeline stage durations, and batch parameters).

The script aggregates metrics across frames and categorizes GPU batches by primitive count, rasterization tiles, primitive kinds (`KINDS = ['triangle', 'sprite', 'line', 'point']`), pixel storage formats, and active flags (such as Z-testing and alpha blending) [scripts/gpu_profile.py:4-38](). It outputs average GPU time per frame and ranks heavy render batches by execution time [scripts/gpu_profile.py:32-38]().

```mermaid
graph TD
    A["PS2_GPU_PROFILE Log"] --> B["gpu_profile.py [scripts/gpu_profile.py:15]"]
    B --> C["Aggregate Frame Pipelines [scripts/gpu_profile.py:19]"]
    B --> D["Classify Batch Parameters [scripts/gpu_profile.py:22]"]
    C --> E["Print Pipeline Breakdown [scripts/gpu_profile.py:33]"]
    D --> F["Rank Expensive Batches [scripts/gpu_profile.py:36]"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/gpu_profile.py:1-41`*

Sources: `scripts/gpu_profile.py:1-41`

---

## 4. Graphics Synthesizer Capture Logs and HTML Viewer (`PS2_CAPTURE`, `capture_view.py`)

When debugging rendering discrepancies, `ps2-web-recomp` supports dumping GS draw logs and texture states via the `PS2_CAPTURE` diagnostic flag.

### GS State Diagnostics and Logging

The GS subsystem (`runtime/src/gs/gs.cpp` and `runtime/src/gs/gs.hpp`) manages rendering states, texture buffers (`tex0`, `tex1`), frame buffers (`frame`), and depth buffers (`zbuf`) [runtime/src/gs/gs.hpp:32-44](). When capture mode is active, state transitions and draw commands are serialized into tabular logs (`draws.tsv`) alongside raw texture and render target image dumps.

### HTML Capture Viewer (`capture_view.py`)

`scripts/capture_view.py` ingests the folder generated by `PS2_CAPTURE`, parses `draws.tsv`, converts raw textures and image assets to viewable PNGs using PIL (Python Imaging Library), and compiles them into a dark-themed HTML diagnostic report (`index.html`) [scripts/capture_view.py:51-91]().

The `describe()` function decodes GS primitive attributes, pixel storage formats (`PSM`), texture wrapping modes, alpha test conditions, and blending equations into human-readable strings [scripts/capture_view.py:20-48]().

```mermaid
graph TD
    A["PS2_CAPTURE Run"] --> B["draws.tsv & Raw Dumps"]
    B --> C["capture_view.py [scripts/capture_view.py:51]"]
    C --> D["describe() Decode GS Registers [scripts/capture_view.py:20]"]
    C --> E["PIL Image Conversion [scripts/capture_view.py:67]"]
    D --> F["Generate index.html [scripts/capture_view.py:88]"]
    E --> F

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `scripts/capture_view.py:1-96`, `runtime/src/gs/gs.cpp:1-55`, `runtime/src/gs/gs.hpp:32-44`*

Sources: `scripts/capture_view.py:1-96`, `runtime/src/gs/gs.cpp:1-55`, `runtime/src/gs/gs.hpp:32-44`

---

# Page: Game-Specific Notes and Docs

# Game-Specific Notes and Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gt3.md](docs/gt3.md)
- [docs/media/demo.mp4](docs/media/demo.mp4)
- [docs/media/demo.webp](docs/media/demo.webp)
- [docs/templates.md](docs/templates.md)
- [recomp/mgs_stages.cpp](recomp/mgs_stages.cpp)
- [runtime/include/ps2/state.hpp](runtime/include/ps2/state.hpp)
- [scripts/gt4_core.py](scripts/gt4_core.py)
- [scripts/mgs_templates.sh](scripts/mgs_templates.sh)

</details>



## Purpose and Scope

The `ps2-web-recomp` repository includes specialized tooling, pre-compilation helpers, and runtime adjustments tailored to specific titles that present unique loading mechanisms, packed containers, or memory layouts. This section covers the architecture of game-specific helpers, including Metal Gear Solid (MGS) stage extraction and code templates [docs/templates.md:1-36] [, recomp/mgs_stages.cpp:1-139](), Gran Turismo CORE file conversion utilities [scripts/gt4_core.py:1-83](), and GT3 bring-up documentation and snapshot compatibility [docs/gt3.md:1-41].

Sources: `docs/gt3.md:1-29`, `docs/templates.md:1-13`

---

## 1. Code Templates and Metal Gear Solid Stage Tooling

Certain titles like *Metal Gear Solid 2* and *Metal Gear Solid 3* store stage code inside encrypted, zlib-compressed containers (`STAGE.DAT`) where each stage prelinks the same foundational modules (actors, menus, camera systems) to different base addresses [docs/templates.md:1-8] [, recomp/mgs_stages.cpp:1-12]. Treating every stage as an independent code window would duplicate massive amounts of WebAssembly text. Instead, the project uses **code templates** to recognize shared instruction sequences with variable immediates and dynamic jump targets [docs/templates.md:9-37].

### Stage Extraction (`mgs_stages.cpp`)
The `recomp/mgs_stages.cpp` utility scans the disc image for `/MGS2/STAGE.DAT` or `/MGS/STAGE.DAT`, locates encrypted zlib streams, decrypts them using a key derived from the stream's initial halfword, and writes out inflated memory images [recomp/mgs_stages.cpp:26-138].

```
+-------------------------------------------------------------+
|                        disc.iso                             |
|  (/MGS/STAGE.DAT or /MGS2/STAGE.DAT)                        |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|               recomp/mgs_stages.cpp                         |
|  - find_file() [recomp/mgs_stages.cpp:54-83]                |
|  - decrypt() [recomp/mgs_stages.cpp:26-36]                  |
|  - inflate_at() [recomp/mgs_stages.cpp:39-52]               |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Output Directory (<out dir>/)                               |
|  - load.txt [recomp/mgs_stages.cpp:135]                     |
|  - <offset>.bin (Stage code images) [recomp/mgs_stages.cpp:129] |
+-------------------------------------------------------------+
```

Sources: `docs/templates.md:1-37`, `recomp/mgs_stages.cpp:1-139`, `scripts/mgs_templates.sh:1-18`

### Template Compilation and Matching
Once stage binaries are extracted, `eetemplates` processes them into abstract templates [docs/templates.md:14-36]:
1. **Splitting**: Code blocks are sliced at `jr ra` and its delay slot [docs/templates.md:17-18].
2. **Masking**: Instruction fields containing absolute addresses (immediates of `lui`, `addi`, `j`, `jal`, loads/stores) are masked out [docs/templates.md:9-10].
3. **Hashing**: Masked word sequences are hashed to identify identical pieces across different stage memory layouts [docs/templates.md:24-25].
4. **Fields & Dynamics**: Offsets where immediates or jump targets vary between instances are recorded as `field` or `dyn` entries [docs/templates.md:26-27].

At runtime, when dispatch encounters an untranslated PC inside a template region, it hashes the surrounding instruction words and matches them against registered template pieces [docs/templates.md:48-54].

Sources: `docs/templates.md:14-61`

---

## 2. Gran Turismo 3 and 4 CORE Format Conversion (`gt4_core.py`)

Gran Turismo 3 and Gran Turismo 4 package their primary executable code inside proprietary compressed containers named `CORE.GT3` and `CORE.GT4` rather than standard ELF headers [scripts/gt4_core.py:69-74]. The `scripts/gt4_core.py` script translates these containers into standard ELFs that the recompiler pipeline can consume [scripts/gt4_core.py:52-67].

### Conversion Pipeline
The conversion script unpacks the container, parses section tables, merges overlapping segments, and constructs an R5900 ELF binary [scripts/gt4_core.py:9-67].

```
+-------------------------------------------------------------+
|                         CORE.GT3 / CORE.GT4                 |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|              scripts/gt4_core.py                            |
|  - unpack() [scripts/gt4_core.py:9-17] (zlib decompress)    |
|  - sections() [scripts/gt4_core.py:20-33] (Parse table)     |
|  - merge() [scripts/gt4_core.py:36-49] (Merge segments)     |
|  - elf() [scripts/gt4_core.py:52-67] (Construct ELF)        |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                          core.elf                           |
+-------------------------------------------------------------+
```

Sources: `scripts/gt4_core.py:1-84`, `docs/gt3.md:10-13`

---

## 3. Game-Specific Runtime Adaptations and Snapshots (`docs/gt3.md`, `state.hpp`)

Bringing up complex titles like Gran Turismo 3 required several subtle runtime enhancements and state persistence updates [docs/gt3.md:1-29].

### Key Bring-Up Fixes for GT3
* **SIF Scratchpad Reading**: `docs/gt3.md` notes that SIF EE descriptor words are read through the memory resolver including scratchpad addresses [docs/gt3.md:13-14].
* **Thread Unwinding**: When `ExitDeleteThread` leaves zero runnable threads, the kernel enters idle and unwinds [docs/gt3.md:16-17].
* **i.Link Emulation**: Minimal local i.Link identification, serial-clock-ready, and PHY-access completion registers are implemented to satisfy initialization checks without external hardware peers [docs/gt3.md:17-20].
* **INTC Latch Retention**: Guest-visible INTC status latch state is preserved across HLE handler deliveries and serialized into save states [docs/gt3.md:21-23].

### Snapshot Versioning and Serialization (`state.hpp`)
To support safe saving and loading of game state across sessions (including GT3 race snapshots), snapshot versioning is managed via `ps2::state::Stream` [runtime/include/ps2/state.hpp:16-25]. Runtime snapshot **version 7** introduces support for the retained INTC latch and i.Link PHY registers [docs/gt3.md:30-33].

```cpp
// Example Stream base class handling serialization format contracts
namespace ps2::state {
class Stream {
public:
    explicit Stream(bool saving) : saving_(saving) {}
    virtual ~Stream() = default;
    bool saving() const { return saving_; }
    bool loading() const { return !saving_; }
    virtual void bytes(void *data, std::size_t size) = 0;
    // ...
};
}
```
[runtime/include/ps2/state.hpp:16-25]

Sources: `docs/gt3.md:1-41`, `runtime/include/ps2/state.hpp:16-180`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runtime/src/gs/gs.cpp](runtime/src/gs/gs.cpp)
- [runtime/src/gs/gs.hpp](runtime/src/gs/gs.hpp)
- [runtime/src/iop/sif.cpp](runtime/src/iop/sif.cpp)
- [runtime/src/iop/sif.hpp](runtime/src/iop/sif.hpp)
- [runtime/src/system.cpp](runtime/src/system.cpp)
- [scripts/capture_view.py](scripts/capture_view.py)
- [scripts/port.sh](scripts/port.sh)

</details>



## Purpose and Scope
This page serves as an exhaustive technical reference defining core PlayStation 2 (PS2) architectural subsystems, hardware terminology, and project-specific concepts implemented in `ps2-web-recomp`. Each entry maps high-level emulation and hardware constructs to their corresponding code entities, source files, and runtime mechanisms within the codebase.

---

## Architectural Subsystems & Hardware Terms

### EE (Emotion Engine)
The primary 128-bit RISC central processing unit of the PS2, built around an R5900 core paired with MMI (Micro-Media Instructions) extensions and a vector unit coprocessor (VU0) [README.md:21](). In `ps2-web-recomp`, EE machine code is statically translated ahead-of-time into C++ by `eerecomp`, eliminating the need for a runtime CPU interpreter [README.md:5]().
* **Implementation:** `runtime/src/ps2/system.cpp` (`ps2::Cpu`, `g_cpu`) [runtime/src/system.cpp:40](); recompiler tooling in `recomp/elf.cpp` and `recomp/codegen.cpp`.

### IOP (I/O Processor)
The legacy subsystem derived from the original PlayStation's R3000 CPU. It manages low-level I/O, IRX driver modules, controller polling, and storage devices. The IOP executes game modules on an interpreter while system libraries are re-implemented via High-Level Emulation (HLE) [README.md:23]().
* **Implementation:** `runtime/src/iop/iop.hpp`, `runtime/src/iop/libs.cpp`, and `runtime/src/iop/io.cpp`.

### GS (Graphics Synthesizer)
The dedicated graphics rendering coprocessor containing 4 MiB of high-bandwidth video memory (`kMemorySize`) [runtime/src/gs/gs.hpp:16]() organized in swizzled pixel storage formats [README.md:27](). Rendering is handled via WebGPU compute shaders (`gpu.cpp`, `gs.wgsl`) or a reference CPU rasterizer [README.md:27]().
* **Implementation:** `runtime/src/gs/gs.cpp`, `runtime/src/gs/gs.hpp` [runtime/src/gs/gs.hpp:1-93](), and `runtime/src/gs/gpu.cpp`.

### GIF (Graphics Synthesizer Interface)
The dedicated high-speed DMA interface channel responsible for streaming drawing packets, primitive tags, and texture image data directly from main memory or VU memory into the GS registers.
* **Implementation:** `runtime/src/gs/gif.cpp` and `runtime/src/gs/queue.hpp`.

### VIF (Vector Unit Interface)
The hardware interface channel that parses command streams, unpacks packed scalar or vector data, and transfers microcode or vertex attributes into the local memories of VU0 and VU1.
* **Implementation:** `runtime/src/dmac.hpp` and `runtime/src/vif.hpp`.

### VU0 / VU1 (Vector Units 0 and 1)
Programmable 128-bit vector coprocessors optimized for matrix and vector math. VU0 is tightly coupled with the EE for transform calculations, while VU1 operates independently as a massive parallel geometry pipeline [README.md:25](). Microprograms are compiled into SIMD C++ or JIT-compiled to WebAssembly [README.md:25]().
* **Implementation:** `runtime/src/vu_micro.hpp` and `vurecomp/` translation pipeline.

### SIF (Subsystem Interface)
The communication bridge handling synchronization, message passing, and Remote Procedure Calls (RPC) between the Emotion Engine and the I/O Processor [README.md:23]().
* **Implementation:** `runtime/src/iop/sif.cpp` (`ps2::sif`) [runtime/src/iop/sif.cpp:21-28]().

### SPU2 (Sound Processing Unit 2)
The audio subsystem containing 48 independent voice channels, hardware ADPCM decompression, ADSR envelope generators, and streaming DMA buffers for music and sound effects [README.md:31](). Audio output is streamed to an `AudioWorklet` [README.md:31]().
* **Implementation:** `runtime/src/iop/spu2.hpp`.

### IPU (Image Processing Unit)
The hardware MPEG-2 decoder block used to stream Full Motion Video (FMV) cutscenes. It processes Variable-Length Codes (VLC) and Discrete Cosine Transform (DCT) blocks integrated with DMA channels [README.md:31]().
* **Implementation:** `runtime/src/ipu/ipu.cpp`.

### CDVD (Compact Disc / DVD Subsystem)
The subsystem responsible for optical disc authentication, file seeking, and reading sectors. In `ps2-web-recomp`, disc reads are serviced dynamically over HTTP Range requests or local file streams [README.md:23]().
* **Implementation:** `runtime/src/ps2/disc.hpp`.

```mermaid
graph TD
  EE[EmotionEngineEE] -->|eerecomp| RecompiledCPP[GeneratedCPlusPlus]
  GS[GraphicsSynthesizerGS] -->|WebGPU| ComputeShaders[gs.wgsl]
  SIF[SubsystemInterfaceSIF] -->|RPC/DMA| SifCpp[runtime/src/iop/sif.cpp]
  IOP[InputOutputProcessorIOP] -->|Interpreter| IopCpp[runtime/src/iop/iop.hpp]
```
Sources: [README.md:21-31](), [runtime/src/ps2/system.cpp:40](), [runtime/src/gs/gs.hpp:16](), [runtime/src/iop/sif.cpp:21]()

---

## Graphics & Memory Terms

### PSM (Pixel Storage Mode)
Enumerated pixel formats determining bit depth, color component ordering, and memory layouts within GS VRAM (e.g., `PSMCT32`, `PSMCT16`, `PSMT8`, `PSMT4`, `PSMZ32`) [runtime/src/gs/gs.hpp:18-22]().
* **Implementation:** `runtime/src/gs/gs.hpp` (`ps2::gs::Psm`) [runtime/src/gs/gs.hpp:18-22]().

### CLUT (Color Look-Up Table)
Palette data structures (`g_state.clut`) stored in GS VRAM used to map 4-bit (`PSMT4`) or 8-bit (`PSMT8`) indexed pixel values to full 32-bit RGBA color values [runtime/src/gs/gs.hpp:43]().
* **Implementation:** `runtime/src/gs/gs.hpp` (`State::clut`) [runtime/src/gs/gs.hpp:43]().

### Swizzling
The non-linear organization of pixel data in GS VRAM (such as 32-bit and 16-bit block layouts generated by `build_tables()`) designed to improve 2D spatial cache locality during hardware rasterization [runtime/src/gs/gs.cpp:79-118]().
* **Implementation:** `runtime/src/gs/gs.cpp` (`build_tables()`) [runtime/src/gs/gs.cpp:79-118]().

```mermaid
graph TD
  PSM[PixelStorageModePSM] -->|Defines Format| GSState[gs.hpp State struct]
  CLUT[ColorLookUpTableCLUT] -->|Maps Indices| VRAM[GS Video Memory]
  Swizzling[SwizzlingLayout] -->|Optimizes Caching| BuildTables[gs.cpp build_tables]
```
Sources: [runtime/src/gs/gs.cpp:79-118](), [runtime/src/gs/gs.hpp:18-43]()

---

## Tooling, Patches & Runtime Architecture

### Pnach
PCSX2 patch file format containing memory patch addresses, values, and section groupings. During disc ingestion, patches are applied to ELF executables or injected into runtime memory during boot/VBLANK cycles [scripts/port.sh:26-31]().
* **Implementation:** `scripts/pnach.py`, invoked via `scripts/port.sh` [scripts/port.sh:106-110]().

### Code Windows
Dynamic memory ranges filled by game loaders past the initial ELF executable load. These regions are listed in configuration files and scanned to ensure proper static recompilation coverage.
* **Implementation:** `scripts/windows.py` and `scripts/port.sh` (`windows.txt`) [scripts/port.sh:118-125]().

### Overlays
Segmented binary code images (such as Metal Gear Solid 3 stage files) loaded dynamically into specific memory windows by game engines, linked across multiple binary variations [scripts/port.sh:117-126]().
* **Implementation:** `scripts/port.sh` (`--overlays`) [scripts/port.sh:117-126]().

### HLE (High-Level Emulation)
The strategy of replacing guest operating system kernels, IRX driver modules, and subsystem libraries with native C++ implementations, avoiding the performance overhead of guest machine code execution [README.md:23]().
* **Implementation:** `runtime/src/iop/kernel.cpp`, `runtime/src/iop/libs.cpp`, and `runtime/src/kernel.cpp`.

### JSPI (JavaScript Promise Integration)
An Emscripten feature utilized to bridge asynchronous browser operations (such as HTTP Range requests for disc data and WebGPU resource creation) with synchronous WebAssembly execution flows.
* **Implementation:** Emscripten compilation flags and `runtime/src/web/shell.html`.

### IDBFS
Emscripten's IndexedDB-backed virtual filesystem module that synchronizes memory card data files (`.ps2`) between the browser's volatile MEMFS and persistent browser storage [README.md:13]().
* **Implementation:** `runtime/src/web/shell.html` and Emscripten runtime initialization.

```mermaid
graph TD
  Pnach[PnachPatchFiles] -->|pnach.py| PortScript[scripts/port.sh]
  CodeWindows[CodeWindows] -->|windows.py| Recompiler[tools/eerecomp]
  HLE[HighLevelEmulationHLE] -->|Kernel C++| KernelCpp[runtime/src/kernel.cpp]
  IDBFS[IDBFSStorage] -->|IndexedDB| ShellHtml[runtime/src/web/shell.html]
```
Sources: [README.md:13,23](), [scripts/port.sh:26-126](), [scripts/pnach.py](), [scripts/windows.py]()