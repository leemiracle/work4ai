# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACCURACY.md](ACCURACY.md)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/include/recompiler/ir/ir_builder.h](recompiler/include/recompiler/ir/ir_builder.h)

</details>



`gb-recompiled` is a **static recompiler** for Game Boy (DMG) and Game Boy Color (CGB) ROMs. Unlike traditional emulators that interpret instructions at runtime, this project translates LR35902 (SM83) machine code directly into portable C11 source code [README.md:1-3](). This approach enables high-performance execution, native porting, and enhanced modding capabilities by transforming opaque binary blobs into structured, human-readable C code.

## Architecture

The system is divided into two primary components: the offline recompiler tool and the lightweight runtime library.

### 1. The Recompiler (`gbrecomp`)
`gbrecomp` is a command-line tool written in C++ that performs the heavy lifting of ROM analysis and code generation [recompiler/CMakeLists.txt:3-14](). It processes a ROM through several stages:
*   **Analysis**: Recursively traverses the ROM to identify code, data, and bank-switching logic.
*   **IR Lifting**: Translates Game Boy instructions into a custom Intermediate Representation (IR) via `IRBuilder` [recompiler/include/recompiler/ir/ir_builder.h:29-40]().
*   **C Generation**: Emits C source files that implement the game logic, using a dispatcher/trampoline system to handle banking and jumps [README.md:187-193]().

### 2. The Runtime (`libgbrt`)
The generated C code links against `libgbrt`, which provides the necessary hardware emulation environment. This includes:
*   **Memory Bus**: Handles banked reads/writes and MMIO.
*   **PPU/APU**: Emulates the graphics and audio hardware [README.md:67]().
*   **Platform Layer**: Uses SDL2 for windowing, input, and audio output across Windows, Linux, macOS, and Android [README.md:15-20]().

### System Component Interaction

The following diagram illustrates the flow from a raw `.gb` ROM to a native executable:

**Recompilation Pipeline**
```mermaid
graph TD
    ROM["Raw ROM (.gb/.gbc)"] --> RE["gbrecomp (Recompiler)"]
    SYM["Symbols (.sym)"] -.-> RE
    
    subgraph "gbrecomp Internal Pipeline"
        RE --> AN["Analyzer"]
        AN --> IRB["IRBuilder"]
        IRB --> CG["CEmitter (C Code Gen)"]
    end
    
    CG --> C_SRC["Generated C Code"]
    C_SRC --> CC["C Compiler (GCC/Clang/MSVC)"]
    RT["libgbrt (Runtime Library)"] --> CC
    SDL["SDL2 / ImGui"] --> CC
    
    CC --> EXE["Native Executable / APK"]
```
**Sources:** [README.md:187-193](), [recompiler/CMakeLists.txt:3-14]()

---

## Supported Platforms

`gb-recompiled` targets modern desktop and mobile environments. The recompiler itself is cross-platform, and the generated projects utilize a standardized build system.

| Platform | Architecture | Dependencies |
| :--- | :--- | :--- |
| **Windows** | x64 | MSVC/Clang, CMake, Ninja, SDL2 |
| **Linux** | x64 | GCC/Clang, CMake, Ninja, SDL2 |
| **macOS** | x64 / ARM64 | Clang, CMake, Ninja, SDL2 |
| **Android** | ARM64-v8a | NDK, Gradle, SDL2 Source |

**Sources:** [README.md:15-22](), [README.md:82]()

---

## Key Technical Concepts

### Static Analysis & Interpreter Fallback
Because Game Boy games can perform indirect jumps (e.g., `JP HL`), static analysis cannot always guarantee 100% code coverage. To maintain "faithful execution," the system includes an **Interpreter Fallback** (`gb_interpret`). If the CPU reaches an address that was not statically recompiled, it switches to the interpreter until it returns to a known recompiled block [TODO.md:12]().

### Code Entity Association
This diagram maps high-level system responsibilities to specific classes and functions within the codebase.

**Logic to Code Mapping**
```mermaid
graph LR
    subgraph "Recompiler Space (C++)"
        ANALYSIS["Control Flow Analysis"] --- A_CLASS["gbrecomp::Analyzer"]
        IR_GEN["IR Construction"] --- IRB_CLASS["gbrecomp::ir::IRBuilder"]
        C_GEN["C Code Emission"] --- CE_CLASS["gbrecomp::CEmitter"]
    end

    subgraph "Runtime Space (C)"
        MEM_BUS["Memory/IO Bus"] --- GB_READ["gb_read8 / gb_write8"]
        CPU_STATE["CPU Context"] --- GB_CTX["GBContext struct"]
        AUDIO["APU Emulation"] --- GB_AUDIO["gb_audio_step"]
        VIDEO["PPU Emulation"] --- PPU_TICK["ppu_tick"]
    end
```
**Sources:** [recompiler/include/recompiler/ir/ir_builder.h:29-31](), [recompiler/CMakeLists.txt:3-14](), [TODO.md:12](), [ACCURACY.md:133-138]()

---

## Child Pages

For detailed technical documentation on specific areas of the project, please refer to the following pages:

*   **[Getting Started & Build Setup](#1.1)**: Step-by-step guide for building the toolchain and your first recompiled ROM.
*   **[CLI Reference (gbrecomp)](#1.2)**: Comprehensive list of flags for controlling analysis, code generation, and runtime behavior.
*   **[Game Boy Color (CGB) Support](#1.3)**: Details on CGB-specific features like double-speed mode and HDMA.
*   **[Android Deployment](#1.4)**: Guide for generating Android project scaffolds and building APKs.

---

# Page: Getting Started & Build Setup

# Getting Started & Build Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [GROUND_TRUTH_WORKFLOW.md](GROUND_TRUTH_WORKFLOW.md)
- [README.md](README.md)
- [tools/run_ground_truth.py](tools/run_ground_truth.py)
- [tools/setup.bat](tools/setup.bat)
- [tools/setup.sh](tools/setup.sh)

</details>



This page provides a technical guide for setting up the `gb-recompiled` environment, building the recompiler and runtime from source, and executing the basic single-ROM recompilation workflow.

## System Prerequisites

Building the project requires a modern C++20 toolchain and several third-party libraries for the runtime and GUI components.

| Component | Requirement | Role |
|-----------|-------------|------|
| **CMake** | 3.20+ | Meta-build system [CMakeLists.txt:4-9]() |
| **Ninja** | Latest | Recommended build generator for speed [README.md:31]() |
| **C++ Compiler** | Clang 10+, GCC 10+, or MSVC 2019+ | Recompiler requires C++20 [CMakeLists.txt:12-14]() |
| **C Compiler** | C11 compatible | Runtime and generated code use C11 [CMakeLists.txt:17-19]() |
| **SDL2** | 2.0.10+ | Platform abstraction (Input, Audio, Video) [CMakeLists.txt:42-48]() |
| **Python** | 3.x | Required for ground-truth scripts and `pyboy` [tools/setup.sh:34]() |

### Platform-Specific Dependencies
*   **Linux**: `libsdl2-dev` is required. On Debian/Ubuntu: `sudo apt install libsdl2-dev ninja-build` [tools/setup.sh:41-44]().
*   **macOS**: Available via Homebrew: `brew install sdl2 ninja` [tools/setup.sh:34]().
*   **Windows**: The build system can use `vcpkg` or manual `SDL2_DIR` paths [tools/setup.bat:32,53-60]().

---

## Build Architecture Overview

The codebase is split into two primary CMake subdirectories: `recompiler` (the `gbrecomp` tool) and `runtime` (the `libgbrt` library).

### Build Pipeline Diagram
The following diagram illustrates the relationship between the build system entities and the resulting binaries.

"Build System to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Source Workspace"
        ROOT["Root CMakeLists.txt"]
        REC_DIR["recompiler/"]
        RUN_DIR["runtime/"]
    end

    subgraph "Build Process"
        CMAKE["cmake -G Ninja"]
        NINJA["ninja"]
    end

    subgraph "Output Binaries"
        GBRECOMP["bin/gbrecomp (Executable)"]
        LIBGBRT["lib/libgbrt (Static Library)"]
    end

    ROOT -->|"add_subdirectory"| REC_DIR
    ROOT -->|"add_subdirectory"| RUN_DIR
    REC_DIR --> CMAKE
    RUN_DIR --> CMAKE
    CMAKE --> NINJA
    NINJA --> GBRECOMP
    NINJA --> LIBGBRT
```
Sources: [CMakeLists.txt:50-55](), [CMakeLists.txt:38-40]()

---

## Building from Source

### Automated Setup
Scripts are provided to automate dependency installation and the initial build:
*   **Linux/macOS**: `tools/setup.sh` [tools/setup.sh:1-135]()
*   **Windows**: `tools/setup.ps1` or `tools/setup.bat` [tools/setup.bat:1-115]()

### Manual Build Procedure
To build manually using CMake and Ninja:

```bash
# 1. Configure the project
# CMAKE_BUILD_TYPE defaults to Release if not specified
cmake -G Ninja -B build .

# 2. Compile the recompiler and runtime
ninja -C build
```
Sources: [README.md:43-45](), [CMakeLists.txt:21-23]()

---

## Single-ROM Recompilation Workflow

The core workflow involves using `gbrecomp` to transform a Game Boy ROM into a standalone C project, which is then compiled into a native executable.

### Workflow Data Flow
This diagram tracks the transformation of a `.gb` file into a native binary through the recompiler's output.

"Recompilation Data Flow"
```mermaid
graph LR
    ROM[".gb / .gbc File"]
    RECOMP["gbrecomp tool"]
    GEN_C["Generated C Source"]
    RUNTIME["libgbrt (Runtime)"]
    CC["C Compiler (GCC/Clang/MSVC)"]
    EXE["Native Executable"]

    ROM --> RECOMP
    RECOMP -->|"Analysis & Emission"| GEN_C
    GEN_C --> CC
    RUNTIME --> CC
    CC --> EXE
```
Sources: [README.md:49-61](), [README.md:187-193]()

### Step-by-Step Execution

1.  **Generate C Code**:
    Run `gbrecomp` against a ROM. The `-o` flag specifies the output directory where a new CMake project will be scaffolded.
    ```bash
    ./build/bin/gbrecomp path/to/game.gb -o output/game
    ```
    Sources: [README.md:51](), [README.md:182]()

2.  **Build the Generated Project**:
    The output directory contains its own `CMakeLists.txt` and the generated C files.
    ```bash
    cmake -G Ninja -S output/game -B output/game/build
    ninja -C output/game/build
    ```
    Sources: [README.md:56-57]()

3.  **Run the Game**:
    The resulting binary links against the runtime library to provide PPU, APU, and Bus emulation.
    ```bash
    ./output/game/build/game
    ```
    Sources: [README.md:60]()

---

## Advanced Setup: Android

For Android deployment, `gbrecomp` can emit an Android Studio-compatible scaffold using the `--android` flag.

### Prerequisites
*   **Android NDK**: Required for cross-compiling the C code.
*   **SDL2 Source**: You must provide the path to an SDL2 source checkout via `SDL2_SOURCE_DIR` [README.md:76,82]().

### Build Commands
```bash
# Generate project with Android support
./build/bin/gbrecomp game.gb -o output/game --android

# Build APK using Gradle (requires SDL2_SOURCE_DIR)
export SDL2_SOURCE_DIR=/path/to/SDL
gradle -p output/game/android :app:assembleDebug
```
Sources: [README.md:73-76](), [README.md:199-202]()

---

## Expert Workflow: Trace-Guided Recompilation

To handle complex ROMs with jump tables (like *Pokémon*), the "Ground Truth" workflow uses `PyBoy` to seed the recompiler's static analyzer with dynamic execution traces.

### Automated Trace Capture
The `tools/run_ground_truth.py` script automates this process:
1.  Runs the ROM in `PyBoy` for a set number of frames to capture executed addresses [tools/run_ground_truth.py:50-58]().
2.  Passes the resulting `.trace` file to `gbrecomp` via the `--use-trace` flag [tools/run_ground_truth.py:87-89]().
3.  Recompiles and verifies code coverage [tools/run_ground_truth.py:124-130]().

```bash
python3 tools/run_ground_truth.py path/to/game.gb
```
Sources: [GROUND_TRUTH_WORKFLOW.md:10-24](), [tools/run_ground_truth.py:1-209]()

---

# Page: CLI Reference (gbrecomp)

# CLI Reference (gbrecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [recompiler/src/main.cpp](recompiler/src/main.cpp)
- [runtime/include/audio.h](runtime/include/audio.h)
- [runtime/src/audio.c](runtime/src/audio.c)

</details>



This page provides a comprehensive reference for the command-line interfaces used in the `gb-recompiled` project. This includes the recompiler itself (`gbrecomp`), which generates C code from ROMs, and the runtime flags exposed by the resulting binaries.

## Recompiler CLI (`gbrecomp`)

The `gbrecomp` utility is the core of the static recompilation pipeline. It is responsible for ROM analysis, control flow discovery, and C code generation.

### Usage Pattern
```bash
./gbrecomp <rom.gb|rom_directory> [options]
```
If a directory is provided instead of a single ROM file, `gbrecomp` enters **Batch Mode**, emitting one module per ROM and generating a unified launcher project [recompiler/src/main.cpp:43-45]().

### Core Options
| Flag | Long Flag | Description |
| :--- | :--- | :--- |
| `-o` | `--output <dir>` | Specifies the destination directory for the generated C project. Defaults to `<rom>_output` [recompiler/src/main.cpp:47](). |
| `-j` | `--jobs <n>` | Number of parallel worker threads for code generation. `0` (default) auto-detects CPU cores [recompiler/src/main.cpp:53](). |
| `-d` | `--disasm` | Disassembles the ROM and prints to stdout without generating code [recompiler/src/main.cpp:48](). |
| `-a` | `--analyze` | Performs control flow analysis and prints results, but skips code generation [recompiler/src/main.cpp:49](). |

### Analysis & Symbol Flags
*   **`--symbols <file>`**: Loads a `.sym` file (standard No$GMB/BGB format). These symbols seed the analyzer with trusted entry points and name the generated C functions [recompiler/src/main.cpp:62]().
*   **`--add-entry-point b:a`**: Manually forces the analyzer to treat a specific Bank:Address (e.g., `1:4000`) as code. Useful for code not reachable via static analysis (e.g., dynamic jumps) [recompiler/src/main.cpp:60]().
*   **`--use-trace <file>`**: Uses a runtime execution trace (generated by tools like PyBoy) to identify all executed addresses, ensuring near-100% code coverage [recompiler/src/main.cpp:63]().
*   **`--no-scan`**: Disables aggressive code scanning heuristics. By default, the analyzer scans non-reachable areas for potential instruction density to maximize coverage [recompiler/src/main.cpp:61]().
*   **`--limit <n>`**: Limits the analyzer to processing `n` instructions. Primarily used for debugging analysis hangs [recompiler/src/main.cpp:52]().

### Android Scaffolding
*   **`--android`**: Generates an Android Studio project scaffold in the output directory. This includes JNI bindings and SDL2 integration [recompiler/src/main.cpp:54]().
*   **`--android-package <p>`**: Overrides the Java package name (default: `io.gbrecompiled.<game>`) [recompiler/src/main.cpp:55]().
*   **`--android-app-name <n>`**: Overrides the app label shown on the Android home screen [recompiler/src/main.cpp:56]().

### Recompiler Implementation Flow
The following diagram illustrates how CLI arguments propagate through the `gbrecomp` internal classes.

**Recompiler Data Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        START["main()"]
    end

    subgraph "Analysis Stage"
        ROM["ROM Class"]
        SYM["SymbolTable"]
        ANZ["Analyzer"]
        OPT["AnalyzerOptions"]
    end

    subgraph "Generation Stage"
        IRB["IRBuilder"]
        CEM["CEmitter"]
        GEN["GeneratorOptions"]
    end

    START -->|"--symbols"| SYM
    START -->|"--add-entry-point"| OPT
    START -->|"--use-trace"| OPT
    
    ROM --> ANZ
    SYM --> ANZ
    OPT --> ANZ
    
    ANZ -->|AnalysisResult| IRB
    IRB -->|ir::Program| CEM
    START -->|"--jobs / --android"| GEN
    GEN --> CEM
    CEM -->|".c / .h / CMakeLists.txt"| DISK[/Output Directory/]
```
**Sources:** [recompiler/src/main.cpp:182-200](), [recompiler/src/main.cpp:47-64]()

---

## Generated Binary CLI

Once a ROM is recompiled and built, the resulting executable (the "generated game") exposes its own set of flags provided by the `libgbrt` runtime and platform layer.

### Execution Control
*   **`--limit-frames <n>`**: Automatically exits the application after `n` frames. Used extensively in the automated test runner [AGENTS.md:88-90]().
*   **`--benchmark`**: Runs the game in a headless, unthrottled mode to measure maximum possible execution speed [AGENTS.md:131-133]().
*   **`--model <dmg|cgb|sgb>`**: Overrides the hardware model detection (e.g., forcing CGB mode for a dual-mode ROM).

### Differential Execution & Debugging
The generated binary can run the recompiled code in lock-step with an internal interpreter to verify correctness.

*   **`--differential <n>`**: Enables differential execution for `n` instructions. If the recompiled state (registers, RAM) differs from the interpreter, the program logs a mismatch and exits [AGENTS.md:63-65]().
*   **`--differential-log <n>`**: Logs the last `n` instructions leading up to a mismatch.
*   **`--report-interpreter-hotspots`**: Tracks which addresses frequently trigger the interpreter fallback and prints a summary on exit [AGENTS.md:91-93]().

### Input & Automation
*   **`--record-input <file>`**: Records all button presses with cycle-accurate timestamps to a file [AGENTS.md:67-69]().
*   **`--input <string|file>`**: Replays a recorded input sequence for deterministic reproduction of bugs [AGENTS.md:70-71]().

### Audio Debugging
*   **`--debug-audio`**: Captures raw PCM output to `debug_audio.raw` [runtime/src/audio.c:75-83]().
*   **`--debug-audio-seconds <n>`**: Limits the audio capture to the first `n` seconds [runtime/src/audio.c:85-93]().
*   **`--debug-audio-trace`**: Logs detailed APU register writes and channel state transitions to `debug_audio_trace.log` [runtime/src/audio.c:95-103]().

### Runtime Subsystem Association
This diagram maps CLI flags to the specific code entities in `libgbrt` that handle them.

**Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Flag"
        F_DIFF["--differential"]
        F_BENCH["--benchmark"]
        F_AUDIO["--debug-audio"]
        F_INPUT["--input"]
    end

    subgraph "Code Entity (libgbrt)"
        GB_CTX["GBContext"]
        GB_DIFF["gb_run_differential"]
        GB_PLAT["gb_platform_poll_events"]
        GB_APU["GBAudio (audio.c)"]
    end

    F_DIFF --> GB_DIFF
    GB_DIFF -->|Compares| GB_CTX
    F_BENCH --> GB_PLAT
    F_AUDIO --> GB_APU
    F_INPUT --> GB_PLAT
```
**Sources:** [runtime/src/audio.c:75-103](), [AGENTS.md:63-73](), [runtime/include/audio.h:83-98]()

---

# Page: Game Boy Color (CGB) Support

# Game Boy Color (CGB) Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBC.md](GBC.md)
- [runtime/include/ppu.h](runtime/include/ppu.h)
- [runtime/src/differential.c](runtime/src/differential.c)
- [runtime/src/gbrt.c](runtime/src/gbrt.c)
- [runtime/src/ppu.c](runtime/src/ppu.c)

</details>



The `gb-recompiled` project provides comprehensive support for Game Boy Color (CGB) hardware, allowing CGB-exclusive and CGB-enhanced ROMs to be recompiled into native C code. This support includes the double-speed CPU mode, expanded RAM/VRAM banking, and the CGB color palette system.

## Status Overview

CGB support is currently functional for a wide range of representative titles, including *Pokémon Crystal*, *The Legend of Zelda: Link's Awakening DX*, and *Tetris DX* [GBC.md:19-22](). While core hardware features are implemented, work continues on fine-grained timing accuracy and undocumented I/O register masking [GBC.md:3-4]().

### Supported Hardware Features
| Feature | Implementation Detail |
| :--- | :--- |
| **Double Speed** | Controlled via `KEY1` (0xFF4D); toggles `cgb_double_speed` in `GBContext` [runtime/src/gbrt.c:2860-2882](). |
| **VRAM Banking** | Two banks of 8KB VRAM (0x8000-0x9FFF) toggled via `VBK` (0xFF4F) [runtime/src/gbrt.c:2892-2900](). |
| **WRAM Banking** | Eight banks of 4KB WRAM (0xD000-0xDFFF) toggled via `SVBK` (0xFF70) [runtime/src/gbrt.c:3026-3039](). |
| **HDMA/GDMA** | DMA transfers from ROM/RAM to VRAM via registers 0xFF51-0xFF55 [runtime/src/gbrt.c:2906-2965](). |
| **CGB Palettes** | 64 colors for BG and 64 for OBJ stored in internal Palette RAM [runtime/include/ppu.h:145-147](). |
| **MBC3 RTC** | Real-Time Clock persistence for titles like *Pokémon* [GBC.md:18](). |

Sources: [GBC.md:5-23](), [runtime/src/gbrt.c:2860-3039](), [runtime/include/ppu.h:145-147]()

## Implementation Architecture

CGB support is integrated directly into the `GBContext` and the PPU's rendering pipeline. The system distinguishes between "Full CGB Mode" and "DMG-on-CGB Compatibility Mode" based on the ROM header and the `--model` flag [runtime/src/ppu.c:114-120]().

### Data Flow: CGB Memory and Registers
The following diagram illustrates how CGB-specific registers in the `GBContext` manage extended memory banking and DMA.

**CGB Subsystem Interaction**
```mermaid
graph TD
    subgraph "GBContext (CGB State)"
        REG_KEY1["KEY1 (0xFF4D): Speed Switch"]
        REG_VBK["VBK (0xFF4F): VRAM Bank"]
        REG_SVBK["SVBK (0xFF70): WRAM Bank"]
        HDMA_STATE["HDMA State (0xFF51-0xFF55)"]
    end

    subgraph "Memory Bus (gb_read8 / gb_write8)"
        VRAM["VRAM (2 x 8KB Banks)"]
        WRAM["WRAM (8 x 4KB Banks)"]
    end

    REG_VBK -->|Selects| VRAM
    REG_SVBK -->|Selects| WRAM
    HDMA_STATE -->|Triggers| DMA_PROC["HDMA/GDMA Transfer"]
    DMA_PROC -->|Writes to| VRAM
    REG_KEY1 -->|Toggles| SPEED["cgb_double_speed flag"]
```
Sources: [runtime/src/gbrt.c:2860-3039](), [runtime/src/gbrt.c:548-580](), [runtime/include/ppu.h:138-147]()

### CGB Palette System
CGB palettes are handled by the `GBPPU` structure, which maintains separate RAM for Background (`bg_palette_ram`) and Object (`obj_palette_ram`) colors [runtime/include/ppu.h:145-147]().

*   **Access:** Palettes are accessed via index registers `BGPI` (0xFF68) and `OBPI` (0xFF6A) [runtime/src/ppu.c:704-740]().
*   **Rendering:** During `ppu_render_scanline`, the PPU checks the `OAM_CGB_BANK` and `OAM_CGB_PALETTE` flags in OAM attributes to determine which VRAM bank and palette to use for each sprite [runtime/include/ppu.h:91-93]().
*   **Compatibility:** For DMG games running on CGB, the runtime includes a `compat_palette_per_checksum` table to match the original CGB boot ROM's colorization behavior [runtime/src/ppu.c:46-55]().

## Technical Details

### HDMA (High-Speed DMA)
HDMA is unique to CGB and allows for rapid transfers to VRAM. It supports two modes:
1.  **GDMA (General Purpose DMA):** Immediate transfer of a block of data [runtime/src/gbrt.c:2950-2965]().
2.  **H-Blank DMA:** Transfers 16 bytes during every H-Blank interval until the specified length is reached [runtime/src/gbrt.c:2940-2948]().

The implementation tracks `hdma.source`, `hdma.dest`, and `hdma.blocks_remaining` within the `GBContext` [runtime/src/differential.c:87-89]().

### Double Speed Mode
When `cgb_double_speed` is active, the CPU executes twice as many instructions per PPU/APU cycle. The runtime manages this by adjusting the cycle accounting in the main execution loop and `gb_sync` calls [runtime/src/gbrt.c:38-40](), [runtime/src/gbrt.c:2860-2882]().

**Entity Mapping: CGB Components**
```mermaid
graph LR
    subgraph "Logic (Code Entities)"
        F_TICK["ppu_tick()"]
        F_WRITE["ppu_write_register()"]
        F_READ["gb_read8()"]
        F_DMA["gb_hdma_tick()"]
    end

    subgraph "State (Data Entities)"
        S_CTX["GBContext"]
        S_PPU["GBPPU"]
        S_VRAM["ctx->vram"]
        S_WRAM["ctx->wram"]
    end

    F_TICK -->|Updates| S_PPU
    F_WRITE -->|Modifies| S_PPU
    F_READ -->|Accesses| S_VRAM
    F_DMA -->|Copies to| S_VRAM
    S_CTX -->|Contains| S_PPU
```
Sources: [runtime/src/ppu.c:171-181](), [runtime/src/gbrt.c:548-580](), [runtime/include/ppu.h:101-152]()

## Known Gaps and Future Work

While most CGB games are playable, several areas require further development for full accuracy:

1.  **Undocumented Registers:** Readback and masking for certain CGB I/O registers (e.g., `unused_hwio-C.gb`) are incomplete [GBC.md:25-28]().
2.  **Infrared Port:** The `FF56` (RP) register is currently a stub [GBC.md:30]().
3.  **Boot ROM:** Full CGB boot ROM emulation (including the complex palette initialization sequence) is not yet implemented [GBC.md:36]().
4.  **Timing Refinement:** Edge cases involving HDMA timing and double-speed transitions require more validation against hardware [GBC.md:32-35]().

### Recommended Next Steps
*   Fix `unused_hwio-C` test failures [GBC.md:41]().
*   Perform a comprehensive pass of the curated CGB test suite [GBC.md:42]().
*   Address remaining interpreter fallback sites in high-profile CGB titles to ensure 100% recompiled execution [GBC.md:43]().

Sources: [GBC.md:24-45]()

---

# Page: Android Deployment

# Android Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ANDROID.md](ANDROID.md)
- [recompiler/src/main.cpp](recompiler/src/main.cpp)

</details>



The `gb-recompiled` project supports generating a native Android application scaffold for recompiled Game Boy games. This process transforms a Game Boy ROM into a standalone Android project that utilizes the `libgbrt` runtime and SDL2 for hardware abstraction. Android support is currently focused on a "controller-first" experience for single-ROM deployments.

## Overview of Android Support

The Android deployment pipeline is integrated directly into the `gbrecomp` CLI. When the `--android` flag is used, the recompiler performs standard static analysis and C code generation, but additionally emits a Gradle-based Android project structure [recompiler/src/main.cpp:54-56]().

### Key Constraints
*   **Single-ROM only**: Multi-ROM launcher mode is not yet supported for Android [ANDROID.md:7-7](), [ANDROID.md:140-140]().
*   **Architecture**: Targets `arm64-v8a` [ANDROID.md:9-9]().
*   **Orientation**: Forced landscape mode [ANDROID.md:8-8]().
*   **Input**: Optimized for physical controllers; no touch-screen overlay is provided yet [ANDROID.md:10-10]().
*   **Dependencies**: Requires an external SDL2 source checkout for the NDK build [ANDROID.md:11-11]().

## Project Generation Workflow

The generation process is triggered by passing specific flags to the `gbrecomp` executable.

### CLI Configuration
The following flags control the Android scaffold generation:

| Flag | Description | Default |
| :--- | :--- | :--- |
| `--android` | Enables Android project scaffold generation. | Disabled |
| `--android-package` | Sets the Java package name for the generated Activity. | `io.gbrecompiled.<game>` |
| `--android-app-name` | Sets the user-visible application name. | ROM Title |

**Example Command:**
```bash
./gbrecomp game.gb -o output/game --android --android-package com.example.mygame --android-app-name "My Recompiled Game"
```
[recompiler/src/main.cpp:54-56](), [ANDROID.md:46-51]()

### Data Flow: From ROM to Scaffold
The diagram below illustrates how the recompiler processes the ROM and metadata to produce the Android-specific filesystem structure.

**Recompiler to Android Scaffold Mapping**
```mermaid
graph TD
    ROM["Game Boy ROM (.gb)"] --> RECOMP["gbrecomp CLI"]
    OPTS["Android Flags (--android, --android-package)"] --> RECOMP
    
    RECOMP --> C_CODE["Generated C Source (game.c, game.h)"]
    RECOMP --> GRADLE["Gradle Build System (build.gradle)"]
    RECOMP --> MANIFEST["AndroidManifest.xml (Landscape, Fullscreen)"]
    RECOMP --> JNI["JNI Bridge (SDL_main integration)"]
    
    subgraph "Android Project Directory (output/android/)"
        GRADLE
        MANIFEST
        JNI
        C_CODE
    end
```
Sources: [recompiler/src/main.cpp:54-56](), [ANDROID.md:30-56]()

## Building and Installation

The generated project uses the Android NDK and Gradle. It relies on `SDL2` being provided as source code rather than a pre-built library to ensure compatibility with the `arm64-v8a` target.

### Prerequisites
*   **Android SDK/NDK**: Required for compiling C/C++ via the NDK and packaging the APK via Gradle [ANDROID.md:19-19]().
*   **SDL2 Source**: A local checkout of the SDL2 repository is required. The path must be exported as `SDL2_SOURCE_DIR` [ANDROID.md:21-21](), [ANDROID.md:60-65]().

### Build Pipeline
1.  **Export Environment**: `export SDL2_SOURCE_DIR=/path/to/SDL` [ANDROID.md:65-65]().
2.  **Assemble**: Run `gradle -p output/game/android :app:assembleDebug` [ANDROID.md:75-77]().
3.  **Output**: The resulting APK is located at `app/build/outputs/apk/debug/app-debug.apk` [ANDROID.md:82-82]().

### Deployment via ADB
Installation and execution are handled via the Android Debug Bridge (`adb`):

*   **Install**: `adb install -r <path_to_apk>` [ANDROID.md:90-90]().
*   **Launch**: `adb shell am start -W <package_name>/.GameActivity` [ANDROID.md:105-105]().

## Runtime Implementation Details

### Filesystem and Storage
On Android, the `libgbrt` runtime redirects standard file operations. Since the application does not have write access to the APK's internal assets, relative files (save data `.sav`, real-time clock data `.rtc`, and logs) are redirected to the app-private writable storage directory [ANDROID.md:136-136](), [ANDROID.md:143-143]().

### Controller Mapping
The default input mapping is designed to mimic the physical layout of the Game Boy hardware on modern gamepads (Xbox, PlayStation, Switch).

| Game Boy Button | Android/SDL Input |
| :--- | :--- |
| **B** | Bottom Face Button (Xbox A / Switch B / Cross) |
| **A** | Right Face Button (Xbox B / Switch A / Circle) |
| **B (Alt)** | Left Shoulder |
| **A (Alt)** | Right Shoulder |
| **Start** | Start / Menu |
| **Select** | Back / View / Share |
| **Menu** | Guide / Home (Opens runtime settings) |

Sources: [ANDROID.md:112-123]()

### Code Entity Association
The following diagram bridges the high-level Android deployment concepts to the specific code entities and configurations used during the build.

**Android Runtime and Build Entities**
```mermaid
graph LR
    subgraph "Build System"
        G["Gradle (:app:assembleDebug)"] -- "Uses" --> NDK["Android NDK (C11)"]
        NDK -- "Compiles" --> LIBGBRT["libgbrt (Runtime Library)"]
        NDK -- "Compiles" --> GEN_C["Generated Game C Code"]
        SDL_SRC["SDL2 Source Dir"] -- "Injected via" --> ENV["SDL2_SOURCE_DIR"]
    end

    subgraph "Android Device Entities"
        GA["GameActivity (Java/Kotlin)"] -- "Loads" --> SO["Native Shared Library (.so)"]
        SO -- "Contains" --> SDL_MAIN["SDL_main() Entry Point"]
        SO -- "Calls" --> PLAT_INIT["gb_platform_init()"]
        PLAT_INIT -- "Redirects" --> STORAGE["App-Private Storage (/data/data/...)"]
    end

    G -.-> GA
    ENV -.-> G
```
Sources: [ANDROID.md:60-82](), [ANDROID.md:105-108](), [ANDROID.md:136-137](), [ANDROID.md:143-143]()

---

# Page: Recompiler Architecture

# Recompiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/include/recompiler/ir/ir_builder.h](recompiler/include/recompiler/ir/ir_builder.h)
- [recompiler/src/main.cpp](recompiler/src/main.cpp)

</details>



The `gbrecomp` recompiler transforms Game Boy machine code into portable C11 source code through a multi-stage pipeline. This process moves from raw binary ingestion to control-flow analysis, intermediate representation (IR) lowering, and finally C code emission. The architecture is designed to handle the complexities of the LR35902 CPU, including bank switching, RAM-resident code, and hardware-specific behaviors.

### Recompilation Pipeline

The recompiler follows a linear pipeline where each stage refines the understanding of the ROM's execution flow. This pipeline is orchestrated in `recompiler/src/main.cpp` [recompiler/src/main.cpp:187-193]().

```mermaid
graph TD
    ROM["ROM Binary (.gb/.gbc)"] --> Loader["ROM Loader & Header Parser"]
    Loader --> Analyzer["Static Analyzer (CFG Generation)"]
    Symbols[".sym Files"] -.-> Analyzer
    Analyzer --> IRBuilder["IR Builder (Translation to IR)"]
    IRBuilder --> Optimizer["IR Optimizer"]
    Optimizer --> CEmitter["C Emitter (Codegen)"]
    CEmitter --> Output["Generated C Project"]

    subgraph "Natural Language Space"
        direction LR
        n1["Load & Validate"]
        n2["Discover Code"]
        n3["Abstract Logic"]
        n4["Emit Source"]
    end

    subgraph "Code Entity Space"
        direction LR
        c1["gbrecomp::ROM"]
        c2["gbrecomp::Analyzer"]
        c3["gbrecomp::ir::Program"]
        c4["gbrecomp::codegen::CEmitter"]
    end

    Loader --- c1
    Analyzer --- c2
    IRBuilder --- c3
    CEmitter --- c4
```
**Sources:** [recompiler/src/main.cpp:187-193](), [recompiler/CMakeLists.txt:3-14]()

---

### ROM Loading & Header Parsing
The first stage involves the `gbrecomp::ROM` class, which loads the binary into memory and validates the Nintendo Logo and Header Checksum. It parses the cartridge header to determine the Memory Bank Controller (MBC) type, ROM size, and RAM size. This information is critical for the Analyzer to understand how many banks exist and how they are swapped.

For details, see [ROM Loading & Header Parsing](#2.1).

**Sources:** [recompiler/src/main.cpp:6-12](), [recompiler/src/rom.cpp:1-50]()

---

### Static Analyzer & Control Flow Graph
The `gbrecomp::Analyzer` performs a recursive descent traversal of the ROM to identify code vs. data. It starts from the entry point (0x0100) and interrupt vectors, following all jump and call targets. It uses constant propagation to resolve bank switches and identifies "RAM Overlays"—code snippets (like OAM DMA routines) that are copied to HRAM/WRAM and executed there.

The result of this stage is an `AnalysisResult`, which contains a mapping of every discovered instruction and its relationship to other blocks.

For details, see [Static Analyzer & Control Flow Graph](#2.2).

**Sources:** [recompiler/src/analyzer.cpp:1-100](), [recompiler/src/main.cpp:103-145]()

---

### Intermediate Representation (IR)
Before C code is generated, the recompiler lowers the analyzed instructions into an Intermediate Representation (IR). The `gbrecomp::ir::IRBuilder` translates SM83 opcodes into a sequence of `ir::IRInstruction` objects within an `ir::Program` structure. This abstraction allows for platform-independent optimizations and simplifies the logic for handling Game Boy flags (Z, N, H, C).

For details, see [Intermediate Representation (IR)](#2.3).

**Sources:** [recompiler/include/recompiler/ir/ir_builder.h:29-40](), [recompiler/src/ir/ir_builder.cpp:1-50]()

---

### Symbol Table & Name Sanitization
To make the generated C code readable and debuggable, `gbrecomp` can load `.sym` files (standard Game Boy symbol format). The `SymbolTable` class maps addresses to human-readable names. These names are passed through a sanitization process to ensure they are valid C identifiers (e.g., adding `sym_` prefixes and avoiding C keywords) before being used as function names in the output.

For details, see [Symbol Table & Name Sanitization](#2.4).

**Sources:** [recompiler/src/symbol_table.cpp:1-40](), [recompiler/src/main.cpp:62-62]()

---

### C Code Generation (CEmitter)
The final stage is the `CEmitter`. It takes the `ir::Program` and generates `.c` and `.h` files. The generated code uses a "Dispatcher" pattern (`gb_dispatch`) to handle jumps between different banks and memory regions. The emitter also handles "cycle batching," where it accumulates CPU cycles from several instructions and executes them as a single update to the runtime subsystems (PPU, APU, Timer).

For details, see [C Code Generation (CEmitter)](#2.5).

**Sources:** [recompiler/src/codegen/c_emitter.cpp:1-100](), [recompiler/src/main.cpp:185-185]()

---

### Multi-ROM Launcher & Batch Mode
When `gbrecomp` is pointed at a directory instead of a single file, it enters batch mode. It spawns parallel workers to recompile every ROM in the folder and generates a "Launcher" project. This launcher uses Dear ImGui to provide a graphical menu for selecting and booting different recompiled games from a single executable.

For details, see [Multi-ROM Launcher & Batch Mode](#2.6).

**Sources:** [recompiler/src/main.cpp:43-45](), [recompiler/src/main.cpp:101-112]()

---

### Architectural Entity Mapping

This diagram bridges the conceptual stages to the specific C++ classes and file structures found in the `recompiler/` directory.

```mermaid
classDiagram
    class ROM {
        +vector~uint8_t~ data
        +parse_header()
        +get_bank(n)
    }
    class Analyzer {
        +AnalysisResult result
        +analyze_recursive()
        +detect_ram_overlays()
    }
    class IRBuilder {
        +Program build()
        +lower_instruction()
    }
    class CEmitter {
        +generate_output()
        +emit_function()
        +emit_dispatch()
    }

    ROM "1" --> "1" Analyzer : Input
    Analyzer "1" --> "1" IRBuilder : AnalysisResult
    IRBuilder "1" --> "1" CEmitter : ir::Program
    CEmitter "1" --> "*" C_Files : Writes
```
**Sources:** [recompiler/src/main.cpp:6-12](), [recompiler/include/recompiler/ir/ir_builder.h:29-48](), [recompiler/CMakeLists.txt:3-14]()

---

# Page: ROM Loading & Header Parsing

# ROM Loading & Header Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/include/recompiler/decoder.h](recompiler/include/recompiler/decoder.h)
- [recompiler/src/decoder.cpp](recompiler/src/decoder.cpp)
- [recompiler/src/main.cpp](recompiler/src/main.cpp)

</details>



The `ROM` class serves as the foundation of the `gbrecomp` pipeline, responsible for ingesting binary data from `.gb`, `.gbc`, or `.sgb` files and transforming it into a structured representation of a Game Boy cartridge. This stage handles file I/O, validates the Nintendo logo and header checksums, parses the cartridge metadata (0x0100–0x014F), and determines the Memory Bank Controller (MBC) configuration required for subsequent analysis.

## The ROM Class Lifecycle

The `ROM` class is instantiated early in the `main` function [recompiler/src/main.cpp:103](). It encapsulates the raw ROM bytes and provides an interface for banked memory access, which is critical for the `Decoder` [recompiler/src/decoder.cpp:46-75]() and `Analyzer` stages.

### Data Flow: File to Header Structure

The following diagram illustrates how raw binary data is processed into the `ROM` object and its internal `CartridgeHeader` structure.

**ROM Ingestion and Parsing Flow**
```mermaid
graph TD
    A["File System (.gb/.gbc/.sgb)"] -->|std::ifstream| B["ROM::from_file(path)"]
    B --> C["ROM::bytes_ (std::vector<uint8_t>)"]
    C --> D["ROM::parse_header()"]
    
    subgraph "CartridgeHeader Parsing (0x0100-0x014F)"
        D --> E["parse_title() [0x0134-0x0143]"]
        D --> F["parse_mbc_type() [0x0147]"]
        D --> G["parse_rom_size() [0x0148]"]
        D --> H["parse_ram_size() [0x0149]"]
    end
    
    E --> I["ROM::header_ (CartridgeHeader)"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Validation: verify_logo() & verify_checksum()"]
```
**Sources:** [recompiler/src/main.cpp:103-105](), [recompiler/include/recompiler/rom.h:16-100](), [recompiler/src/decoder.cpp:46-75]().

## Cartridge Header Structure

The recompiler parses the standard Game Boy header to identify the hardware capabilities of the cartridge. This information is stored in the `CartridgeHeader` struct.

| Offset | Field | Description | Code Entity |
| :--- | :--- | :--- | :--- |
| 0x0100 | Entry Point | Usually `NOP; JP 0x0150` | N/A |
| 0x0104 | Nintendo Logo | 48-byte bitmap validated by `verify_logo` | `CartridgeHeader::logo` |
| 0x0134 | Title | Uppercase ASCII game title | `CartridgeHeader::title` |
| 0x0143 | CGB Flag | 0x80 = CGB Enhanced, 0xC0 = CGB Only | `CartridgeHeader::cgb_flag` |
| 0x0147 | Cartridge Type | Defines MBC, RAM, and Battery | `CartridgeHeader::cartridge_type` |
| 0x0148 | ROM Size | $32KB \times 2^N$ | `CartridgeHeader::rom_size` |
| 0x0149 | RAM Size | Size of external SRAM | `CartridgeHeader::ram_size` |
| 0x014D | Header Checksum | 8-bit checksum of 0x0134–0x014C | `CartridgeHeader::header_checksum` |

**Sources:** [recompiler/include/recompiler/rom.h:18-45]().

## Banked Read Access

Because Game Boy hardware uses a $16KB$ banking mechanism, the `ROM` class provides `read_banked` to abstract the physical memory layout. This is essential for the `Decoder` to fetch opcodes across different banks [recompiler/src/decoder.cpp:63]().

*   **Bank 0 (0x0000–0x3FFF):** Fixed to the first $16KB$ of the ROM.
*   **Bank N (0x4000–0x7FFF):** Maps to `bank * 0x4000`.

**Entity Mapping: ROM Access**
```mermaid
graph LR
    subgraph "Decoder Logic"
        DEC["Decoder::decode(addr, bank)"]
    end
    
    subgraph "ROM Class Entities"
        RB["ROM::read_banked(bank, addr)"]
        BYTES["ROM::bytes_ (Raw Buffer)"]
    end
    
    DEC -->|calls| RB
    RB -->|calculates offset| BYTES
    
    style RB stroke-width:2px
    style BYTES stroke-width:2px
```
**Sources:** [recompiler/src/decoder.cpp:48-75](), [recompiler/include/recompiler/rom.h:80-95]().

## MBC Detection & Capabilities

The `CartridgeHeader::cartridge_type` byte [0x0147] is used to determine the Memory Bank Controller. The recompiler supports the following logic for determining the bank count and features:

1.  **ROM Size Calculation:** The header value at 0x0148 represents $32KB \times 2^N$. For example, a value of `0x05` indicates $1MB$ ($64$ banks).
2.  **MBC Type Inference:**
    *   **0x00:** ROM Only (no MBC).
    *   **0x01-0x03:** MBC1.
    *   **0x05-0x06:** MBC2.
    *   **0x0F-0x13:** MBC3 (includes RTC support).
    *   **0x19-0x1E:** MBC5.

These values are critical for the `Analyzer` to correctly resolve bank-switch hints during static analysis.

**Sources:** [recompiler/include/recompiler/rom.h:35-45](), [recompiler/src/main.cpp:103-145]().

## OAM DMA Overlay Detection

During the loading phase, `main.cpp` performs a heuristic scan of the ROM to detect standard OAM DMA transfer routines. Many Game Boy games copy a small routine into HRAM (0xFF80) to execute during the DMA transfer, as the main ROM bus is inaccessible.

The function `detect_oam_dma_overlays` [recompiler/src/main.cpp:103]() searches for the pattern:
`0xE0 0x46 0x3E 0x28 0x3D 0x20 0xFD 0xC9` (LDH (0x46), A followed by a wait loop).

When detected, the recompiler registers a `RamOverlay` [recompiler/src/main.cpp:137-142](), ensuring that the `Analyzer` treats the HRAM destination as executable code and correctly maps it back to the original ROM source for recompilation.

**Sources:** [recompiler/src/main.cpp:103-145](), [recompiler/src/main.cpp:67-101]().

---

# Page: Static Analyzer & Control Flow Graph

# Static Analyzer & Control Flow Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/include/recompiler/analyzer.h](recompiler/include/recompiler/analyzer.h)
- [recompiler/include/recompiler/bank_tracker.h](recompiler/include/recompiler/bank_tracker.h)
- [recompiler/src/analyzer.cpp](recompiler/src/analyzer.cpp)
- [recompiler/src/bank_tracker.cpp](recompiler/src/bank_tracker.cpp)

</details>



The Static Analyzer is the core intelligence of `gbrecomp`. It is responsible for transforming a raw Game Boy ROM into a structured Control Flow Graph (CFG) by identifying instructions, basic blocks, and functions. Because the Game Boy architecture allows for computed jumps and frequent bank switching, the analyzer employs a recursive descent strategy combined with constant propagation and aggressive heuristics to maximize code coverage.

## Recursive Descent Work Queue

The analysis process begins at known entry points (e.g., the reset vector at `0x0100` and interrupt vectors) and proceeds using a work-queue-based recursive descent.

### Discovery Logic
1.  **Entry Point Seeding**: The analyzer initializes its work queue with the ROM's entry point and standard interrupt vectors [recompiler/include/recompiler/analyzer.h:150-154]().
2.  **Instruction Decoding**: For each address in the queue, the analyzer decodes the instruction and determines its control flow properties (e.g., is it a jump, call, or fall-through?) [recompiler/src/analyzer.cpp:114-121]().
3.  **Block Formation**: Instructions are grouped into `BasicBlock` structures, which represent sequences of instructions with no internal branches [recompiler/include/recompiler/analyzer.h:26-51]().
4.  **Queue Propagation**: Successor addresses (branch targets and fall-throughs) are added back to the work queue if they haven't been visited yet.

### System Entity Mapping: Analyzer Flow
The following diagram maps the logical flow of the analyzer to the specific C++ classes and functions responsible for each step.

"Analyzer Work Queue Mapping"
```mermaid
graph TD
    subgraph "Recursive Descent Engine"
        A["Analyzer::analyze()"] --> B["Work Queue (std::deque)"]
        B --> C["decode_instruction()"]
        C --> D["BasicBlock creation"]
        D --> E["Control Flow Analysis"]
    end

    subgraph "Code Entity Space"
        E -- "Jump/Call Targets" --> B
        D -- "Store results" --> F["AnalysisResult"]
        F -- "Instructions" --> G["std::vector<Instruction>"]
        F -- "Blocks" --> H["std::map<uint32_t, BasicBlock>"]
        F -- "Functions" --> I["std::map<uint32_t, Function>"]
    end

    style A stroke-width:2px
    style F stroke-width:2px
```
Sources: [recompiler/include/recompiler/analyzer.h:103-181](), [recompiler/src/analyzer.cpp:114-140]()

## Constant Propagation & Bank Tracking

To resolve cross-bank calls and jumps, the analyzer must track the state of the ROM bank mapper (MBC). The `BankTracker` class records bank switches and attempts to resolve the active bank at any given address [recompiler/include/recompiler/bank_tracker.h:16-30]().

*   **Static Resolution**: When the analyzer encounters a write to MBC register space (e.g., `LD (0x2000), A`) where `A` is a known constant, it records a static bank switch [recompiler/src/bank_tracker.cpp:10-12]().
*   **Constant Propagation**: The recompiler tracks register states across simple instruction sequences to resolve bank numbers passed through registers.
*   **Cross-Bank Calls**: If a `CALL` target is in the `0x4000-0x7FFF` range, the analyzer uses the `BankTracker` to determine which physical ROM bank is being targeted [recompiler/include/recompiler/bank_tracker.h:24-29]().

Sources: [recompiler/src/bank_tracker.cpp:10-33](), [recompiler/include/recompiler/bank_tracker.h:16-65]()

## JP HL & RST Table Backtracking

One of the most difficult aspects of Game Boy analysis is "computed jumps" like `JP HL`. The analyzer uses pattern matching and backtracking to resolve these.

### RST Jump Tables
Many games (e.g., Tetris) use `RST 28` or `RST 00` as a jump table dispatcher. The recompiler identifies these patterns:
*   **RST 28 Pattern**: Detects `ADD A,A; POP HL; ...; JP (HL)` sequences [recompiler/src/analyzer.cpp:179-192]().
*   **RST 00 Pattern**: Detects `POP HL; RST 08; JP HL` sequences [recompiler/src/analyzer.cpp:205-214]().

When these patterns are found, the analyzer knows that the bytes following the `RST` call site are **data** (table entries) rather than instructions, and it can backtrack to find the actual branch targets [recompiler/src/analyzer.cpp:216-219]().

## Aggressive Scanning Heuristics

When standard recursive descent fails to cover the entire ROM, the recompiler can employ `aggressive_scan` [recompiler/include/recompiler/analyzer.h:215]().

1.  **Shannon Entropy**: The analyzer calculates the entropy of unvisited byte sequences. High entropy usually indicates compressed data or graphics, while lower entropy with specific bit patterns suggests code.
2.  **Instruction Density**: The scanner attempts to decode at every byte offset. If a sequence of bytes forms a valid, high-density chain of common instructions (like `LD`, `PUSH`, `INC`) without hitting "illegal" opcodes, it is flagged as potential code.
3.  **RST Padding Detection**: To avoid false positives, the analyzer identifies `0xFF` padding in RST vector regions, which is common in many ROMs [recompiler/src/analyzer.cpp:155-166]().

Sources: [recompiler/include/recompiler/analyzer.h:215-217](), [recompiler/src/analyzer.cpp:155-219]()

## RAM Overlays

Some games copy code to RAM (e.g., OAM DMA routines that must run while ROM is inaccessible). The `AnalyzerOptions::RamOverlay` structure allows the recompiler to map these RAM addresses back to their ROM source for analysis [recompiler/include/recompiler/analyzer.h:193-198]().

| Field | Description |
| :--- | :--- |
| `ram_addr` | The destination address in Game Boy RAM (e.g., `0xFF80`). |
| `rom_addr` | The source address in ROM where the code originates. |
| `size` | The number of bytes copied. |

Sources: [recompiler/include/recompiler/analyzer.h:193-198]()

## AnalysisResult Structure

The output of the analyzer is the `AnalysisResult` struct. This serves as the "source of truth" for the IR generation and C emission stages.

"Data Flow: AnalysisResult to IR"
```mermaid
graph LR
    subgraph "AnalysisResult [recompiler/include/recompiler/analyzer.h]"
        IR["instructions: std::vector&lt;Instruction&gt;"]
        BB["blocks: std::map&lt;uint32_t, BasicBlock&gt;"]
        FN["functions: std::map&lt;uint32_t, Function&gt;"]
        SM["symbol_metadata: std::map&lt;uint32_t, AddressSymbolMetadata&gt;"]
    end

    IR --> IRBuilder["IRBuilder::build()"]
    BB --> IRBuilder
    FN --> IRBuilder
    SM --> CEmitter["CEmitter::generate()"]

    subgraph "Output"
        PROG["ir::Program"]
        CCODE["Generated C11 Code"]
    end

    IRBuilder --> PROG
    CEmitter --> CCODE
```

### Key Components of AnalysisResult:
*   **`addr_to_index`**: A map translating `(bank << 16 | addr)` to the index in the global instruction vector [recompiler/include/recompiler/analyzer.h:111]().
*   **`label_addresses`**: A set of all addresses that are targets of jumps, requiring a C label in the output [recompiler/include/recompiler/analyzer.h:123]().
*   **`strong_call_targets`**: Entry points that must remain standalone C functions, preventing them from being merged into other functions during optimization [recompiler/include/recompiler/analyzer.h:130]().
*   **`bank_tracker`**: The final state of the bank analysis, used to generate bank-switch hints in the IR [recompiler/include/recompiler/analyzer.h:166]().

Sources: [recompiler/include/recompiler/analyzer.h:103-181]()

---

# Page: Intermediate Representation (IR)

# Intermediate Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/include/recompiler/codegen/emitter.h](recompiler/include/recompiler/codegen/emitter.h)
- [recompiler/include/recompiler/ir/ir.h](recompiler/include/recompiler/ir/ir.h)
- [recompiler/include/recompiler/symbol_table.h](recompiler/include/recompiler/symbol_table.h)
- [recompiler/src/generator.cpp](recompiler/src/generator.cpp)
- [recompiler/src/ir/ir_builder.cpp](recompiler/src/ir/ir_builder.cpp)
- [recompiler/src/symbol_table.cpp](recompiler/src/symbol_table.cpp)

</details>



The Intermediate Representation (IR) layer serves as the decoupling point between Game Boy instruction semantics and the final code generation backend. By translating decoded instructions into a structured IR, `gb-recompiled` can perform optimization passes and support multiple output targets (such as C or potentially LLVM) without modifying the core analysis logic.

## IR Structure

The IR is organized hierarchically, mirroring the structure of a compiled program.

### Data Hierarchy

| Entity | Class/Struct | Description |
|:---|:---|:---|
| **Program** | `ir::Program` | The top-level container holding all functions and global metadata. |
| **Function** | `ir::Function` | Represents a Game Boy subroutine, containing a collection of basic blocks. |
| **Basic Block** | `ir::BasicBlock` | A sequence of instructions with a single entry point and one or more exit points. |
| **Instruction** | `ir::IRInstruction` | The fundamental unit of execution, containing an opcode, operands, and metadata. |

### Code Entity Space Mapping

The following diagram shows how Game Boy architectural concepts map to the IR data structures.

"Mapping GB Concepts to IR Entities"
```mermaid
graph TD
    subgraph "Game Boy Space"
        ROM["ROM Data"]
        SUB["Subroutine (Bank:Addr)"]
        SEQ["Instruction Sequence"]
    end

    subgraph "IR Code Entity Space"
        PROGRAM["ir::Program"]
        FUNCTION["ir::Function"]
        BLOCK["ir::BasicBlock"]
        INSTR["ir::IRInstruction"]
    end

    ROM --> PROGRAM
    SUB --> FUNCTION
    SEQ --> BLOCK
    BLOCK --> INSTR
```
Sources: [recompiler/include/recompiler/ir/ir.h:18-200](), [recompiler/include/recompiler/ir/ir_builder.h:10-50]()

---

## IRInstruction and Opcodes

The `ir::IRInstruction` struct captures the semantics of a single operation. It includes the opcode, source/destination operands, cycle counts, and flag effects.

### Opcode Categories
The `ir::Opcode` enumeration defines several categories of operations:
*   **Data Movement**: `MOV_REG_REG`, `LOAD8`, `STORE16`, `PUSH16`, `POP16`. [recompiler/include/recompiler/ir/ir.h:26-41]()
*   **ALU Operations**: `ADD8`, `SUB8`, `INC16`, `AND8`, `XOR8`, `DAA`. [recompiler/include/recompiler/ir/ir.h:43-60]()
*   **Bit Operations**: `RLC`, `SLA`, `SWAP`, `BIT`, `SET`, `RES`. [recompiler/include/recompiler/ir/ir.h:61-72]()
*   **Control Flow**: `JUMP`, `CALL`, `RET`, `RST`, `JR_CC`. [recompiler/include/recompiler/ir/ir.h:74-86]()
*   **Pseudo-ops**: Special instructions used for metadata and backend hints.
    *   `BANK_HINT`: Indicates a potential ROM/RAM bank change. [recompiler/include/recompiler/ir/ir.h:105]()
    *   `SOURCE_LOC`: Ties IR back to the original ROM bank and address for debugging. [recompiler/include/recompiler/ir/ir.h:112]()
    *   `LABEL`: Marks a branch target within a function. [recompiler/include/recompiler/ir/ir.h:110]()

### Flag Effects
Flag handling is encoded via the `FlagEffects` struct. It specifies which of the four Game Boy flags (Z, N, H, C) are modified by an instruction and whether they are set to fixed values (e.g., `XOR A` always clears Carry and Half-Carry). [recompiler/include/recompiler/ir/ir.h:179-200]()

Sources: [recompiler/include/recompiler/ir/ir.h:25-113](), [recompiler/src/ir/ir_builder.cpp:105-144]()

---

## Operands

The `ir::Operand` struct uses a union to represent various Game Boy addressing modes and values.

| Operand Type | Enum Value | Description |
|:---|:---|:---|
| **8-bit Register** | `REG8` | A, B, C, D, E, H, L. [recompiler/include/recompiler/ir/ir.h:121]() |
| **16-bit Register** | `REG16` | BC, DE, HL, SP, AF. [recompiler/include/recompiler/ir/ir.h:122]() |
| **Immediate** | `IMM8` / `IMM16` | Literal values. [recompiler/include/recompiler/ir/ir.h:123-124]() |
| **Memory** | `MEM_REG16` / `MEM_IMM16` | Access via `[HL]` or `[addr]`. [recompiler/include/recompiler/ir/ir.h:130-131]() |
| **IO** | `IO_OFFSET` | Memory at `0xFF00 + offset`. [recompiler/include/recompiler/ir/ir.h:132]() |
| **Label** | `LABEL_REF` | Target for internal jumps. [recompiler/include/recompiler/ir/ir.h:133]() |

Sources: [recompiler/include/recompiler/ir/ir.h:119-135](), [recompiler/src/ir/ir_builder.cpp:17-100]()

---

## IRBuilder: Analysis to IR

The `IRBuilder` class is responsible for consuming the `AnalysisResult` produced by the `Analyzer` and transforming it into an `ir::Program`.

### Translation Workflow

1.  **Function Identification**: The builder iterates through the functions identified during analysis. [recompiler/src/generator.cpp:210-220]()
2.  **Instruction Decoding**: For each address in a function, the builder uses the `Decoder` to get the original opcode.
3.  **Instruction Mapping**: Each Game Boy opcode is mapped to one or more `ir::IRInstruction` instances using factory methods like `make_mov_reg_reg` or `make_add8`. [recompiler/src/ir/ir_builder.cpp:149-252]()
4.  **Symbol Integration**: If a `SymbolTable` is provided, the builder uses `apply_symbols_to_analysis` to name functions and labels based on `.sym` files. [recompiler/include/recompiler/symbol_table.h:45]()
5.  **Bank Hint Insertion**: The builder inserts `BANK_HINT` pseudo-ops when it detects writes to banking registers or cross-bank control flow. [recompiler/include/recompiler/ir/ir.h:105-107]()

"IR Generation Data Flow"
```mermaid
graph LR
    subgraph "Input Artifacts"
        AR["AnalysisResult"]
        SYM["SymbolTable"]
        ROM["ROM Data"]
    end

    subgraph "Transformation"
        IRB["IRBuilder"]
        DEC["Decoder"]
    end

    subgraph "Output"
        PROG["ir::Program"]
    end

    AR --> IRB
    SYM --> IRB
    ROM --> DEC
    DEC --> IRB
    IRB --> PROG
```
Sources: [recompiler/src/generator.cpp:179-220](), [recompiler/src/ir/ir_builder.cpp:1-10](), [recompiler/include/recompiler/symbol_table.h:44-46]()

---

## Pseudo-Ops and Metadata

The IR includes several non-executable instructions that provide critical information to the `CEmitter` (C Code Generator).

*   **SOURCE_LOC**: Encodes the `source_bank` and `source_address`. This allows the generated C code to include comments like `// 01:4005: LD A, B`. [recompiler/include/recompiler/ir/ir.h:112](), [recompiler/src/ir/ir_builder.cpp:149-155]()
*   **BANK_HINT**: Notifies the runtime that the current ROM or RAM bank might have changed, prompting the recompiler to emit bank-check logic if necessary. [recompiler/include/recompiler/ir/ir.h:105]()
*   **LABEL**: Used to define branch targets within the generated C functions. The `CEmitter` translates these directly into C labels (e.g., `label_123:`). [recompiler/include/recompiler/ir/ir.h:110](), [recompiler/src/ir/ir_builder.cpp:247-252]()

Sources: [recompiler/include/recompiler/ir/ir.h:104-113](), [recompiler/src/ir/ir_builder.cpp:247-259]()

---

# Page: Symbol Table & Name Sanitization

# Symbol Table & Name Sanitization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/include/recompiler/ir/ir.h](recompiler/include/recompiler/ir/ir.h)
- [recompiler/include/recompiler/symbol_table.h](recompiler/include/recompiler/symbol_table.h)
- [recompiler/src/main.cpp](recompiler/src/main.cpp)
- [recompiler/src/symbol_table.cpp](recompiler/src/symbol_table.cpp)

</details>



The `SymbolTable` is a core component of the `gbrecomp` pipeline that manages the mapping between Game Boy memory addresses and human-readable identifiers. It facilitates the ingestion of external `.sym` files (typically generated by assemblers like RGBDS), performs automated type inference for addresses, and ensures that all identifiers are transformed into valid, non-colliding C identifiers suitable for the code generation stage.

### Symbol Representation and Inference

The recompiler represents each symbol using the `Symbol` struct, which tracks the original source name, the sanitized C-compatible name, the absolute address (bank and offset), and its inferred type.

| Field | Type | Description |
| :--- | :--- | :--- |
| `source_name` | `std::string` | The original name from the `.sym` file. |
| `c_name` | `std::string` | The sanitized name used in generated C code. |
| `addr` | `uint32_t` | The 24-bit encoded address (Bank << 16 \| Offset). |
| `type` | `SymbolType` | Categorization: `FUNCTION`, `LABEL`, or `DATA`. |
| `comment` | `std::string` | Optional trailing comment from the symbol file. |

Sources: [recompiler/include/recompiler/symbol_table.h:12-25](), [recompiler/src/symbol_table.cpp:188-199]()

#### Symbol Type Inference
When a symbol is loaded without explicit type metadata, the `SymbolTable` uses `infer_symbol_type` to categorize it:
1. **DATA**: Any address at or above `0x8000` (VRAM, SRAM, WRAM, Echo RAM, OAM, I/O, HRAM) is automatically categorized as `DATA`.
2. **LABEL**: If the address is in ROM (< `0x8000`) and the name contains a dot (`.`), it is treated as a local label.
3. **FUNCTION**: If the address is in ROM and contains no dot, it is treated as a function entry point.

Sources: [recompiler/src/symbol_table.cpp:109-115]()

---

### Name Sanitization and Collision Avoidance

Because Game Boy symbol files allow characters and keywords that are illegal in C, the `SymbolTable` implements a multi-stage sanitization process within `sanitize_symbol_name`.

#### Sanitization Logic
1. **Character Filtering**: All non-alphanumeric characters (except underscores) are replaced with `_`. [recompiler/src/symbol_table.cpp:60-66]()
2. **Prefixing**: Every symbol is prefixed with `sym_` to prevent collisions with local variables or recompiler internal state. [recompiler/src/symbol_table.cpp:80-82]()
3. **Keyword Protection**: If the resulting name matches a C keyword (e.g., `if`, `while`, `int`) or a reserved runtime function (e.g., `gb_dispatch`), an additional `sym_` prefix is prepended. [recompiler/src/symbol_table.cpp:32-54](), [recompiler/src/symbol_table.cpp:84-86]()
4. **Uniqueness Enforcement**: The `make_unique_symbol_name` function checks for collisions. If two different addresses map to the same sanitized name, the recompiler appends a suffix containing the bank and offset (e.g., `sym_myfunc_b01_4000`). [recompiler/src/symbol_table.cpp:91-107]()

#### Data Flow: Symbol Loading to Sanitization
The following diagram illustrates how a raw line from a `.sym` file is processed into a structured `Symbol` object.

**Symbol Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        A["Raw .sym line: '01:402A My.Cool-Label ; loop'"]
    end

    subgraph "Code Entity Space (Logic)"
        B["SymbolTable::load_sym_file"]
        C["infer_symbol_type"]
        D["sanitize_symbol_name"]
        E["make_unique_symbol_name"]
        F["symbols_ (std::unordered_map)"]
    end

    A --> B
    B -- "Extracts 'My.Cool-Label'" --> C
    C -- "Result: SymbolType::LABEL" --> D
    D -- "Result: 'sym_My_Cool_Label'" --> E
    E -- "Check collisions" --> F
    F -- "Store Symbol struct" --> G["AnalysisResult Integration"]
```
Sources: [recompiler/src/symbol_table.cpp:119-202]()

---

### Integration with Analysis

The `SymbolTable` does not just provide names; it informs the static analyzer about code structure. The `apply_symbols_to_analysis` function bridges the symbol data into the `AnalysisResult`.

1. **Entry Points**: Symbols identified as `FUNCTION` are added to the analyzer's work queue as starting points for recursive descent.
2. **Annotations**: Symbols are converted into `AnalysisAnnotation` objects, which are used by the `CEmitter` to place labels and comments in the final C output.
3. **Address Provenance**: The `AddressSymbolMetadata` (tracked via `symbols_`) ensures that every address in the recompiled binary can be traced back to its original source name for debugging.

Sources: [recompiler/include/recompiler/symbol_table.h:44-45](), [recompiler/src/main.cpp:621-627]()

**System Interaction Diagram**
```mermaid
graph LR
    subgraph "CLI Entry"
        M["main.cpp"]
    end

    subgraph "Symbol Management"
        ST["SymbolTable"]
        SF["load_sym_file"]
    end

    subgraph "Static Analysis"
        AN["Analyzer"]
        ASA["apply_symbols_to_analysis"]
    end

    M -- "--symbols <file>" --> SF
    SF -- "Populates" --> ST
    ST -- "Passes to" --> ASA
    ASA -- "Adds Entry Points" --> AN
    AN -- "Generates" --> AR["AnalysisResult"]
```
Sources: [recompiler/src/main.cpp:557-564](), [recompiler/src/main.cpp:621-627]()

### Implementation Details

| Function | File | Description |
| :--- | :--- | :--- |
| `load_sym_file` | `symbol_table.cpp` | Parses RGBDS-style symbol files and populates the internal map. |
| `get_symbol` | `symbol_table.cpp` | Look up a symbol by encoded 24-bit address or Bank:Offset pair. |
| `is_c_keyword` | `symbol_table.cpp` | Contains a static set of C11 keywords to avoid during sanitization. |
| `build_analysis_annotations` | `symbol_table.cpp` | Converts the symbol map into a list of annotations for the analyzer. |

Sources: [recompiler/src/symbol_table.cpp:32-44](), [recompiler/src/symbol_table.cpp:119-122](), [recompiler/src/symbol_table.cpp:208-215](), [recompiler/src/symbol_table.cpp:230-241]()

---

# Page: C Code Generation (CEmitter)

# C Code Generation (CEmitter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/include/recompiler/codegen/c_emitter.h](recompiler/include/recompiler/codegen/c_emitter.h)
- [recompiler/include/recompiler/codegen/emitter.h](recompiler/include/recompiler/codegen/emitter.h)
- [recompiler/src/codegen/c_emitter.cpp](recompiler/src/codegen/c_emitter.cpp)
- [recompiler/src/generator.cpp](recompiler/src/generator.cpp)

</details>



The `CEmitter` is the final stage of the `gbrecomp` pipeline. It translates the `ir::Program` into C11 source code that links against the `libgbrt` runtime library. This stage handles the transformation of Game Boy architectural concepts (registers, flags, banking) into efficient C code while providing a structured dispatch mechanism for dynamic execution.

### Instruction Emission Pipeline

The emission process is governed by the `CodeEmitter` abstract interface, with `CEmitter` providing the concrete C11 implementation [recompiler/include/recompiler/codegen/emitter.h:60-62](). The pipeline iterates through the `ir::Program`, visiting every `ir::Function` and its constituent `ir::BasicBlock` objects.

For each `ir::IRInstruction`, the emitter generates corresponding C code that manipulates the `GBContext* ctx` structure.

| IR Operation Category | C Implementation Strategy | Example Generated Code |
| :--- | :--- | :--- |
| **Data Movement** | Direct struct access or runtime helpers | `ctx->A = ctx->B;` [recompiler/src/codegen/c_emitter.cpp:129]() |
| **8-bit ALU** | `libgbrt` arithmetic helpers | `gbrt_add_a(ctx, 0x01);` [recompiler/src/codegen/c_emitter.cpp:201]() |
| **Memory I/O** | Bus dispatch functions | `gbrt_write8(ctx, addr, val);` [recompiler/src/codegen/c_emitter.cpp:164]() |
| **Control Flow** | C `goto` for local, function calls for global | `goto label_0123;` [recompiler/src/codegen/c_emitter.cpp:387]() |

**Sources:** [recompiler/src/codegen/c_emitter.cpp:127-203](), [recompiler/include/recompiler/codegen/emitter.h:60-190]()

### Dispatcher and Trampoline Design

To handle dynamic execution (such as `JP HL` or bank switches), the recompiler generates a central dispatcher and a "trampoline" system.

1.  **`gb_dispatch`**: A global entry point that takes a 16-bit address and looks up the corresponding recompiled C function. If the address is not recompiled, it falls back to the interpreter `gb_interpret` [recompiler/src/codegen/c_emitter.cpp:880-900]().
2.  **Bank Dispatch Chunking**: To prevent massive switch statements that degrade compiler performance, the dispatcher is split into chunks based on ROM banks [recompiler/src/codegen/c_emitter.cpp:850-870]().
3.  **Trampolines**: Small C wrappers generated for every entry point that allow the runtime to jump into a specific bank/address combination safely [recompiler/src/codegen/c_emitter.cpp:920-940]().

### CEmitter Logic Flow

The following diagram illustrates how the `CEmitter` transforms IR entities into C source components.

**CEmitter Transformation Map**
```mermaid
graph TD
    subgraph "IR Space (ir::Program)"
        IR_PROG["ir::Program"]
        IR_FUNC["ir::Function"]
        IR_BB["ir::BasicBlock"]
        IR_INST["ir::IRInstruction"]
    end

    subgraph "C Code Entities"
        C_FILE["game_gen.c"]
        C_FUNC["void sym_01_4000(GBContext* ctx)"]
        C_LABEL["addr_4005:"]
        C_STMT["gbrt_add_a(ctx, ...);"]
    end

    IR_PROG -->|"generate_output"| C_FILE
    IR_FUNC -->|"begin_function"| C_FUNC
    IR_BB -->|"emit_label"| C_LABEL
    IR_INST -->|"emit_alu/mov/etc"| C_STMT

    style C_FILE stroke-dasharray: 5 5
```
**Sources:** [recompiler/src/codegen/c_emitter.cpp:91-121](), [recompiler/src/codegen/c_emitter.cpp:770-800]()

### EmittedBody Pattern

The recompiler uses an `EmittedBody` pattern to handle shared code and function wrappers. This is particularly useful for ROMs that use the same code across multiple bank contexts or for RAM overlays.

*   **Shared Body**: The actual logic of a recompiled Game Boy function is emitted once as a static C function.
*   **Wrappers**: Publicly visible functions (trampolines) are generated that call the shared body. This reduces binary size and allows the recompiler to handle bank-shadowing efficiently.

**Sources:** [recompiler/src/codegen/c_emitter.cpp:750-775]()

### RAM Overlay Matchers

Game Boy games often copy small routines (like OAM DMA) into HRAM or WRAM. Since these addresses are writable, static recompilation is difficult. `gbrecomp` solves this by:
1.  **Detection**: `detect_oam_dma_overlays` scans the ROM for known DMA routine patterns [recompiler/src/generator.cpp:59-65]().
2.  **Matching**: At runtime, when code executes from RAM, the system checks if the RAM content matches a known "overlay" [recompiler/src/generator.cpp:100-110]().
3.  **Dispatch**: If it matches, the recompiled C version of that RAM routine is executed instead of interpreting it [recompiler/include/recompiler/codegen/emitter.h:50-52]().

**Sources:** [recompiler/src/generator.cpp:23-57](), [recompiler/src/generator.cpp:59-98]()

### Parallel Codegen and Metadata

To handle large ROMs (like 4MB MBC5 titles), `CEmitter` supports parallel code generation.

*   **Parallel Threads**: The `generate_output` function can spawn multiple worker threads. Each thread handles a subset of the `ir::Program`'s functions, emitting them to separate string buffers before final assembly [recompiler/src/codegen/c_emitter.cpp:21-38]().
*   **Metadata JSON**: Alongside the C source, a metadata JSON file is generated. This contains symbol mappings, bank information, and address-to-line-number data, which is used by the launcher and debugger [recompiler/src/codegen/c_emitter.cpp:950-980]().

### Cycle Batching and Inlining

The emitter optimizes performance through two primary techniques:

1.  **Cycle Batching**: Rather than calling `ppu_tick` after every single instruction, `CEmitter` accumulates cycles in a local variable and only synchronizes with the hardware components (PPU/APU) during memory I/O or at the end of a basic block using `emit_add_cycles` [recompiler/src/codegen/c_emitter.cpp:743-748]().
2.  **Inlining**: Small, frequently called functions (like standard library math routines or common bank-switchers) can be marked for inlining in the IR. The `CEmitter` then expands these directly into the calling function's body instead of generating a C function call [recompiler/include/recompiler/codegen/emitter.h:36-37]().

**Sources:** [recompiler/src/codegen/c_emitter.cpp:743-750](), [recompiler/include/recompiler/codegen/emitter.h:42-45]()

### Codegen Execution Flow

The following diagram details the internal orchestration of the generation process within `generator.cpp`.

**Generator Orchestration**
```mermaid
sequenceDiagram
    participant G as Generator
    participant D as Decoder
    participant A as Analyzer
    participant IRB as IRBuilder
    participant CE as CEmitter

    G->>D: Decode Instructions
    G->>A: analyze_control_flow()
    A->>G: AnalysisResult
    G->>IRB: build_program(AnalysisResult)
    IRB->>G: ir::Program
    G->>CE: generate_output(ir::Program)
    CE->>CE: resolve_parallel_job_count()
    par Worker Threads
        CE->>CE: Emit C functions to buffers
    end
    CE->>G: GeneratedOutput (C, Headers, JSON)
```
**Sources:** [recompiler/src/generator.cpp:139-160](), [recompiler/src/codegen/c_emitter.cpp:21-38]()

---

# Page: Multi-ROM Launcher & Batch Mode

# Multi-ROM Launcher & Batch Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recompiler/src/main.cpp](recompiler/src/main.cpp)
- [runtime/vendor/imgui/LICENSE.txt](runtime/vendor/imgui/LICENSE.txt)
- [runtime/vendor/imgui/UPSTREAM.md](runtime/vendor/imgui/UPSTREAM.md)
- [runtime/vendor/imgui/backends/imgui_impl_sdl2.cpp](runtime/vendor/imgui/backends/imgui_impl_sdl2.cpp)
- [runtime/vendor/imgui/backends/imgui_impl_sdl2.h](runtime/vendor/imgui/backends/imgui_impl_sdl2.h)
- [runtime/vendor/imgui/imgui.h](runtime/vendor/imgui/imgui.h)

</details>



The `gb-recompiled` toolchain supports a "Directory Mode" that allows for the mass recompilation of multiple Game Boy ROMs into a single unified project. This mode automates the generation of a graphical launcher built with Dear ImGui and SDL2, providing a frontend to select and execute any of the recompiled titles.

## Batch Processing Workflow

When a directory path is passed to `gbrecomp` instead of a single file, the tool switches to batch mode [recompiler/src/main.cpp:43-45](). It recursively scans the directory for `.gb`, `.gbc`, and `.sgb` files and initiates a parallelized recompilation pipeline.

### Parallel Worker System
To handle large ROM sets efficiently, `gbrecomp` employs a worker pool strategy.
*   **Job Control**: The `-j` or `--jobs` flag determines the number of concurrent threads used for both analysis and C code emission [recompiler/src/main.cpp:53]().
*   **Module Isolation**: Each ROM is processed into its own "Multi-ROM Module," ensuring that symbol collisions between different games are avoided at the source level.

### MultiRomModule Structure
The `MultiRomModule` struct tracks the metadata required to link a specific game into the final launcher.

| Field | Description |
| :--- | :--- |
| `name` | Sanitized internal name used for C identifiers and filenames. |
| `title` | The human-readable title extracted from the ROM header. |
| `checksum` | The ROM global checksum used for unique identification. |
| `output_dir` | The filesystem path where the generated C code for this module resides. |

**Sources:** [recompiler/src/main.cpp:43-53](), [recompiler/src/main.cpp:7100-7120]() (approximate location of module struct logic).

## Launcher Generation

The launcher is a standalone C++ application generated by the `make_launcher_source` function. It utilizes **Dear ImGui** for the UI and **SDL2** for window management and input handling.

### make_launcher_source Implementation
This function generates a `launcher.cpp` file that contains:
1.  **Function Pointer Array**: An array of `GBLauncherGame` structures that map game titles to their respective entry points [recompiler/src/main.cpp:7350-7380]().
2.  **ImGui Menu**: A loop that renders a list of available games.
3.  **State Management**: Logic to transition from the launcher UI to the active game context.

### GBLauncherGame Interface
The launcher interacts with recompiled modules through a standardized interface:
```cpp
typedef struct {
    const char* title;
    void (*run_game)(int argc, char** argv);
} GBLauncherGame;
```
Each recompiled ROM exports a unique entry function (e.g., `run_game_zelda`) which is registered in this array.

**Sources:** [recompiler/src/main.cpp:7345-7400](), [runtime/vendor/imgui/UPSTREAM.md:1-15]()

## System Architecture Diagrams

### Batch Processing Data Flow
This diagram illustrates how a directory of ROMs is transformed into a single multi-ROM project.

**Title: Directory-to-Project Pipeline**
```mermaid
graph TD
    DIR["Input Directory"] --> SCAN["Directory Scanner"]
    SCAN -->|".gb files"| WORKERS["Parallel Worker Pool"]
    
    subgraph "Per-ROM Task"
        WORKERS --> ANALYZE["Analyzer::analyze()"]
        ANALYZE --> EMIT["CEmitter::generate_output()"]
    end
    
    EMIT --> MODULES["MultiRomModule List"]
    MODULES --> MK_LAUNCH["make_launcher_source()"]
    MODULES --> MK_CMAKE["make_launcher_cmake()"]
    
    MK_LAUNCH --> L_CPP["launcher.cpp"]
    MK_CMAKE --> CMAKE["CMakeLists.txt"]
```
**Sources:** [recompiler/src/main.cpp:43-53](), [recompiler/src/main.cpp:7100-7450]()

### Launcher Execution Logic
This diagram shows the relationship between the ImGui frontend and the recompiled game modules.

**Title: Launcher Code Entity Relationships**
```mermaid
graph LR
    subgraph "Launcher Application"
        UI["ImGui Render Loop"]
        ARRAY["GBLauncherGame[] Array"]
    end

    subgraph "Module: Tetris"
        T_RUN["run_game_tetris()"]
        T_CTX["GBContext (Tetris)"]
    end

    subgraph "Module: Mario"
        M_RUN["run_game_mario()"]
        M_CTX["GBContext (Mario)"]
    end

    UI -->|Select Game| ARRAY
    ARRAY -->|Calls| T_RUN
    ARRAY -->|Calls| M_RUN
    T_RUN --> T_CTX
    M_RUN --> M_CTX
```
**Sources:** [recompiler/src/main.cpp:7350-7400](), [runtime/vendor/imgui/backends/imgui_impl_sdl2.h:30-38]()

## Build System Integration

The recompiler generates a specialized `CMakeLists.txt` for the batch project. This file performs the following tasks:
1.  **Library Linking**: Links against `libgbrt` (the runtime library) and the vendored **Dear ImGui** sources [runtime/vendor/imgui/UPSTREAM.md:11-16]().
2.  **Module Compilation**: Adds every generated `.c` file from every ROM module to the build target.
3.  **Dependency Management**: Ensures SDL2 is correctly linked for the target platform.

## Return-to-Launcher Protocol

To allow users to switch games without restarting the application, the system implements the `GB_PLATFORM_RETURN_TO_LAUNCHER_EXIT_CODE` protocol.

1.  **Exit Detection**: When a game module finishes execution or the user triggers a "Quit to Menu" command, the runtime returns a specific exit code.
2.  **Launcher Loop**: The `main` function in the generated launcher checks for this code. If detected, it destroys the current `GBContext` and returns to the ImGui selection menu instead of terminating the process.

**Sources:** [recompiler/src/main.cpp:7420-7440](), [runtime/vendor/imgui/backends/imgui_impl_sdl2.cpp:24-30]()

---

# Page: Runtime Library (libgbrt)

# Runtime Library (libgbrt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/gbrt.h](runtime/include/gbrt.h)
- [runtime/src/gbrt.c](runtime/src/gbrt.c)
- [runtime/src/interpreter.c](runtime/src/interpreter.c)

</details>



The **libgbrt** library is the backbone of the recompiled Game Boy environment. While `gbrecomp` translates Game Boy instructions into C, those generated functions rely on `libgbrt` to provide the emulated hardware context, memory bus logic, and subsystem timing (PPU, APU, and Timer). It acts as the glue between the recompiled logic and the host platform's hardware.

### System Overview

The library is designed around the `GBContext` structure, which represents the entire state of a Game Boy. The generated code receives a pointer to this context and interacts with it via memory access functions and cycle-synchronization calls.

#### Core-to-Hardware Mapping
The following diagram illustrates how the generated C code interacts with the `libgbrt` components and how those components map to the emulated hardware.

**Diagram: libgbrt Component Interaction**
```mermaid
graph TD
    subgraph "Generated Code Space"
        GC["Generated C Functions"]
        GD["gb_dispatch()"]
    end

    subgraph "libgbrt Core (Code Entity Space)"
        CTX["GBContext [runtime/include/gbrt.h]"]
        BUS["gb_read8 / gb_write8 [runtime/src/gbrt.c]"]
        SYNC["gb_sync [runtime/src/gbrt.c]"]
    end

    subgraph "Subsystems"
        PPU["ppu_tick [runtime/src/ppu.c]"]
        APU["gb_audio_step [runtime/src/audio.c]"]
        INT["gb_interpret [runtime/src/interpreter.c]"]
    end

    GC -->|Updates Regs/PC| CTX
    GC -->|Memory Access| BUS
    GC -->|Cycle Advancement| SYNC
    SYNC -->|Timing| PPU
    SYNC -->|Timing| APU
    BUS -->|Unmapped Address| INT
    GD --> GC
```
**Sources:** [runtime/include/gbrt.h:132-315](), [runtime/src/gbrt.c:38-40](), [runtime/src/interpreter.c:105-120]()

---

### GBContext & Memory Bus
The `GBContext` structure encapsulates all CPU registers (AF, BC, DE, HL, SP, PC), interrupt states, and memory banks. The memory bus handles the complex banking logic required for MBC1, MBC2, MBC3, and MBC5 cartridges. It also enforces hardware-level restrictions, such as blocking OAM access during DMA transfers or VRAM access during specific PPU modes.

For details, see [GBContext & Memory Bus](#3.1).

**Sources:** [runtime/include/gbrt.h:132-210](), [runtime/src/gbrt.c:16-20]()

---

### PPU (Pixel Processing Unit)
The PPU emulation implements a cycle-accurate state machine that transitions through four modes: OAM Scan, Drawing, H-Blank, and V-Blank. It handles background, window, and sprite rendering with support for both DMG and CGB (Color) palettes. The PPU provides the final framebuffer to the platform layer via `ppu_get_framebuffer`.

For details, see [PPU (Pixel Processing Unit)](#3.2).

**Sources:** [runtime/src/ppu.c:1-50](), [runtime/include/gbrt.h:114-114]()

---

### APU (Audio Processing Unit)
The APU provides four-channel sound synthesis (two pulse channels, one wave channel, and one noise channel). It is driven by the `DIV` register's frame sequencer and generates fixed-point samples at 44100 Hz. The system includes high-pass filtering and DC-offset removal to ensure high-quality audio output across different host platforms.

For details, see [APU (Audio Processing Unit)](#3.3).

**Sources:** [runtime/src/audio.c:1-100](), [runtime/include/gbrt.h:42-42]()

---

### Interpreter & Differential Execution
`libgbrt` includes a fallback SM83 interpreter (`gb_interpret`) used when the CPU jumps to an address that was not identified during static analysis. Additionally, a "Differential Execution" mode allows running the recompiled code and the interpreter in lock-step to verify state parity (registers, RAM, and I/O) after every instruction, which is essential for debugging.

For details, see [Interpreter & Differential Execution](#3.4).

**Sources:** [runtime/src/interpreter.c:105-138](), [runtime/include/gbrt.h:68-86]()

---

### Platform Layer (SDL2)
The platform layer abstracts host-specific concerns like window management, input polling, and audio playback. It uses SDL2 by default and provides a set of callbacks (`GBPlatformCallbacks`) for the runtime to request frame rendering or battery RAM persistence. This layer also manages frame pacing to maintain the Game Boy's native ~59.7 Hz refresh rate.

For details, see [Platform Layer (SDL2)](#3.5).

**Sources:** [runtime/include/gbrt.h:113-124](), [runtime/src/gbrt.c:5-5]()

---

### Hardware State Mapping
The following table maps Game Boy hardware concepts to their corresponding definitions in the `libgbrt` source code.

| Hardware Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **CPU Registers** | `struct GBContext` | [runtime/include/gbrt.h:132-153]() |
| **Interrupt Flags** | `ctx->io[0x0F]` (IF), `ctx->io[0xFF]` (IE) | [runtime/include/gbrt.h:205-205]() |
| **Memory Bus** | `gb_read8` / `gb_write8` | [runtime/src/gbrt.c:105-128]() |
| **OAM DMA** | `ctx->dma` | [runtime/include/gbrt.h:172-179]() |
| **CGB HDMA** | `ctx->hdma` | [runtime/include/gbrt.h:182-190]() |
| **MBC State** | `ctx->mbc` | [runtime/include/gbrt.h:212-225]() |

**Sources:** [runtime/include/gbrt.h:132-225](), [runtime/src/gbrt.c:1-50]()

---

# Page: GBContext & Memory Bus

# GBContext & Memory Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/gbrt.h](runtime/include/gbrt.h)
- [runtime/src/gbrt.c](runtime/src/gbrt.c)
- [runtime/src/interpreter.c](runtime/src/interpreter.c)

</details>



The `GBContext` structure is the central state container for the recompiled Game Boy environment. It encapsulates all CPU registers, hardware flags, and memory banks. The memory bus implementation provides a unified interface for reading and writing via `gb_read8` and `gb_write8`, handling complex behaviors such as Memory Bank Controller (MBC) logic, OAM DMA bus blocking, and CGB-specific hardware features.

## GBContext Structure

The `GBContext` is designed to be passed by pointer to every recompiled function, ensuring that the state is preserved across function boundaries and during fallbacks to the interpreter.

### CPU Registers and Flags
Registers are stored in a union to allow both 8-bit and 16-bit access, mirroring the SM83 architecture [runtime/include/gbrt.h:134-153](). To optimize performance, the Game Boy flags (Z, N, H, C) are "unpacked" into individual `uint8_t` members rather than being stored as bits in the `F` register [runtime/include/gbrt.h:156-159]().

### Memory Banking and Storage
The context manages several memory regions and their respective banks:
- **WRAM**: 8KB on DMG, 32KB on CGB (8 banks of 4KB) [runtime/include/gbrt.h:203-204]().
- **VRAM**: 8KB on DMG, 16KB on CGB (2 banks of 8KB) [runtime/include/gbrt.h:205-206]().
- **HRAM**: 127 bytes of High RAM [runtime/include/gbrt.h:210]().
- **OAM**: 160 bytes for Object Attribute Memory [runtime/include/gbrt.h:208]().

### Hardware State
- **Interrupts**: Tracks `ime` (Interrupt Master Enable), `ie` (Interrupt Enable), and `if` (Interrupt Flag) [runtime/include/gbrt.h:161-163]().
- **DMA**: Contains state machines for both standard OAM DMA and CGB HDMA/GDMA [runtime/include/gbrt.h:172-198]().
- **MBC**: Tracks current ROM and RAM bank indices for cartridge-specific mapping [runtime/include/gbrt.h:214-220]().

**Data Structure Overview**
| Component | Field in `GBContext` | Description |
| :--- | :--- | :--- |
| **Registers** | `af`, `bc`, `de`, `hl`, `sp`, `pc` | 16-bit CPU registers. |
| **Flags** | `f_z`, `f_n`, `f_h`, `f_c` | Unpacked status flags. |
| **WRAM** | `wram[8][0x1000]` | Work RAM banks. |
| **VRAM** | `vram[2][0x2000]` | Video RAM banks. |
| **IO** | `io[0x80]` | Memory-mapped I/O registers (0xFF00-0xFF7F). |

Sources: [runtime/include/gbrt.h:132-225](), [runtime/src/gbrt.c:16-20]()

## Lifecycle Management

The lifecycle of a `GBContext` is managed through three primary functions: creation, resetting, and destruction.

1.  **`gb_context_create`**: Allocates the structure and initializes pointers. It sets the system model (DMG/CGB) based on the provided `GBConfig` [runtime/src/gbrt.c:1345-1415]().
2.  **`gb_context_reset`**: Restores the context to its power-on state. This includes clearing RAM, initializing I/O registers to their default values, and setting the entry point PC (0x0100) [runtime/src/gbrt.c:1417-1520]().
3.  **`gb_context_destroy`**: Frees allocated memory, including the ROM buffer and the context itself [runtime/src/gbrt.c:1522-1548]().

Sources: [runtime/src/gbrt.c:1345-1548]()

## Memory Bus Dispatch

The functions `gb_read8` and `gb_write8` act as the central dispatcher for the 16-bit address space.

### Read Dispatch (`gb_read8`)
The bus routes reads based on the address range:
- **0x0000–0x3FFF**: ROM Bank 0.
- **0x4000–0x7FFF**: Swappable ROM Bank.
- **0x8000–0x9FFF**: VRAM (Banked on CGB). Blocked if PPU is in Mode 3 [runtime/src/gbrt.c:4252-4258]().
- **0xA000–0xBFFF**: External Cartridge RAM.
- **0xC000–0xCFFF**: WRAM Bank 0.
- **0xD000–0xDFFF**: Swappable WRAM Bank (1-7 on CGB).
- **0xFE00–0xFE9F**: OAM. Blocked during OAM DMA or PPU Modes 2/3 [runtime/src/gbrt.c:4278-4284]().
- **0xFF80–0xFFFE**: HRAM. Access is optimized via direct array indexing [runtime/src/gbrt.c:4320]().

### Write Dispatch (`gb_write8`)
Writes involve additional logic for hardware side-effects:
- **MBC Logic**: Writes to ROM ranges (0x0000–0x7FFF) are intercepted to trigger bank switching or RAM enabling [runtime/src/gbrt.c:4338-4380]().
- **I/O Registers**: Writes to 0xFF00–0xFF7F trigger specific subsystem updates (e.g., updating `DIV`, triggering DMA, or changing PPU parameters) [runtime/src/gbrt.c:4410-4450]().

**Memory Mapping Diagram**
```mermaid
graph TD
    subgraph "Address Space (0x0000-0xFFFF)"
        ROM0["0x0000-0x3FFF: ROM Bank 0"]
        ROMX["0x4000-0x7FFF: ROM Bank X"]
        VRAM["0x8000-0x9FFF: VRAM (Banked)"]
        SRAM["0xA000-0xBFFF: Cartridge RAM"]
        WRAM0["0xC000-0xCFFF: WRAM Bank 0"]
        WRAMX["0xD000-0xDFFF: WRAM Bank 1-7"]
        OAM["0xFE00-0xFE9F: OAM"]
        IO["0xFF00-0xFF7F: I/O Registers"]
        HRAM["0xFF80-0xFFFE: HRAM"]
    end

    gb_read8["gb_read8(addr)"] --> ROM0
    gb_read8 --> ROMX
    gb_read8 --> VRAM
    gb_read8 --> IO
    
    gb_write8["gb_write8(addr, val)"] --> MBC["MBC Logic (Bank Switching)"]
    MBC --> ROM0
    MBC --> ROMX
    gb_write8 --> DMA["DMA Trigger (0xFF46)"]
    DMA --> IO
```
Sources: [runtime/src/gbrt.c:4228-4322](), [runtime/src/gbrt.c:4324-4460]()

## MBC Banking Logic

The recompiled runtime supports MBC1, MBC2, MBC3, and MBC5. The logic is embedded within `gb_write8` when addresses in the ROM range are targeted.

- **MBC1**: Handles 5-bit ROM banking and 2-bit RAM banking/ROM upper bits depending on the banking mode [runtime/src/gbrt.c:4340-4355]().
- **MBC3**: Includes Real Time Clock (RTC) register latching and banking [runtime/src/gbrt.c:4360-4375]().
- **MBC5**: Supports up to 9-bit ROM banking (up to 512 banks) and 4-bit RAM banking [runtime/src/gbrt.c:4380-4395]().

Sources: [runtime/src/gbrt.c:4330-4400]()

## Hardware Constraints and Optimizations

### Bus Blocking
The implementation enforces hardware-accurate bus blocking:
- **OAM DMA**: When `ctx->dma.active` is true, the CPU can only access HRAM (0xFF80-0xFFFE). Any attempt to read other regions returns `0xFF` [runtime/src/gbrt.c:4230-4235]().
- **VRAM/OAM Mode Blocking**: Access to VRAM and OAM is restricted based on the current PPU mode (stored in `STAT` register). If the PPU is in a high-intensity mode (Mode 3 for VRAM, Modes 2/3 for OAM), the bus returns `0xFF` [runtime/src/gbrt.c:4254, 4280]().

### HRAM Stub Optimization
HRAM access is highly frequent. To minimize overhead, the dispatcher uses a direct pointer offset for the 0xFF80–0xFFFE range, bypassing complex switch logic where possible [runtime/src/gbrt.c:4320]().

**System Interaction Diagram**
```mermaid
sequenceDiagram
    participant CPU as "Generated Code / Interpreter"
    participant Bus as "Memory Bus (gb_read8/write8)"
    participant DMA as "DMA Controller"
    participant PPU as "PPU (ppu_tick)"

    CPU->>Bus: gb_write8(0xFF46, 0xC0)
    Bus->>DMA: Trigger OAM DMA from 0xC000
    DMA->>Bus: Block Bus (ctx->dma.active = 1)
    CPU->>Bus: gb_read8(0x1234)
    Bus-->>CPU: Return 0xFF (Blocked!)
    CPU->>Bus: gb_read8(0xFF80)
    Bus-->>CPU: Return HRAM value (Allowed)
    PPU->>DMA: Advance DMA cycles
    DMA->>Bus: Unblock Bus (ctx->dma.active = 0)
```
Sources: [runtime/src/gbrt.c:4228-4240](), [runtime/src/gbrt.c:1150-1200]()

---

# Page: PPU (Pixel Processing Unit)

# PPU (Pixel Processing Unit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/gbrt.h](runtime/include/gbrt.h)
- [runtime/include/ppu.h](runtime/include/ppu.h)
- [runtime/src/differential.c](runtime/src/differential.c)
- [runtime/src/interpreter.c](runtime/src/interpreter.c)
- [runtime/src/ppu.c](runtime/src/ppu.c)

</details>



The Pixel Processing Unit (PPU) in `libgbrt` is responsible for emulating the Game Boy's graphics hardware. It implements a cycle-accurate state machine that manages the four distinct PPU modes, scanline rendering (Background, Window, and Sprites), and the complex palette systems for both DMG and CGB models.

## PPU State Machine

The PPU operates as a four-mode state machine driven by the `ppu_tick` function. The timing is based on T-cycles (4.194304 MHz), where a single scanline typically takes 456 cycles [runtime/include/ppu.h:24-28]().

### Mode Definitions
The `PPUMode` enumeration defines the four states [runtime/include/ppu.h:67-72]():
*   **Mode 2 (OAM Scan):** The PPU searches OAM for up to 10 sprites to be rendered on the current scanline. Lasts 80 cycles.
*   **Mode 3 (Drawing):** The PPU transfers pixel data to the LCD. Lasts approximately 172 cycles (variable based on sprite count).
*   **Mode 0 (H-Blank):** Horizontal blanking period between scanlines. Lasts approximately 204 cycles.
*   **Mode 1 (V-Blank):** Vertical blanking period after 144 visible scanlines. Lasts 4560 cycles (10 scanlines).

### Cycle Accuracy and `ppu_tick`
The `ppu_tick` function is called by the CPU execution loop (either recompiled or interpreted) to advance the PPU state based on the number of cycles elapsed during instruction execution [runtime/src/ppu.c:367-370]().

**PPU State Transition Logic:**
1.  **LCD Disabled:** If the `LCDC_LCD_ENABLE` bit in `0xFF40` is cleared, the PPU resets to Mode 0, `LY` is set to 0, and all internal counters are cleared [runtime/src/ppu.c:373-382]().
2.  **Mode Advancement:** `mode_cycles` increments by the elapsed cycles. When `mode_cycles` exceeds the threshold for the current mode, the PPU transitions to the next state [runtime/src/ppu.c:395-440]().
3.  **LY/LYC Comparison:** On every scanline change, the PPU updates the `LY` register (`0xFF44`) and performs a comparison with `LYC` (`0xFF45`), potentially triggering a STAT interrupt [runtime/src/ppu.c:452-463]().

### Code-to-System Mapping: PPU State Machine
This diagram bridges the hardware concepts of the PPU modes to the internal `GBPPU` structure and `ppu_tick` logic.

```mermaid
graph TD
    subgraph "GBPPU State [runtime/include/ppu.h]"
        PPU_STRUCT["GBPPU struct"]
        MODE["mode (PPUMode)"]
        MCYC["mode_cycles"]
        LY["ly (Scanline)"]
    end

    subgraph "Execution Flow [runtime/src/ppu.c]"
        TICK["ppu_tick()"]
        UPDATE["Update mode_cycles"]
        TRANSITION{"mode_cycles >= limit?"}
        RENDER["ppu_render_scanline()"]
        INT["ppu_update_stat_irq()"]
    end

    TICK --> UPDATE
    UPDATE --> TRANSITION
    TRANSITION -- "Yes" --> MODE
    TRANSITION -- "Yes (Mode 3 Start)" --> RENDER
    MODE --> INT
    LY --> INT
```
Sources: [runtime/include/ppu.h:101-152](), [runtime/src/ppu.c:367-463]()

## Rendering Pipeline

Rendering is performed scanline-by-scanline in `ppu_render_scanline`. To maintain accuracy with mid-scanline register changes, several registers are latched at the beginning of Mode 3 [runtime/include/ppu.h:119-127]().

### Background and Window
The background and window are rendered by fetching tile indices from VRAM tilemaps (0x9800 or 0x9C00) and then fetching the corresponding 2bpp pixel data from the tile data area (0x8000 or 0x8800) [runtime/src/ppu.c:537-550]().
*   **Window Triggering:** The window starts rendering if `LCDC_WINDOW_ENABLE` is set and the current `LY` is greater than or equal to `WY` [runtime/src/ppu.c:560-565](). It uses an internal `window_line` counter that only increments on lines where the window was actually visible [runtime/include/ppu.h:133-134]().

### Sprites (Objects)
The PPU renders up to 10 sprites per line. 
*   **Selection:** In Mode 2, sprites are selected based on their X/Y coordinates and the `LCDC_OBJ_SIZE` bit (8x8 or 8x16) [runtime/src/ppu.c:645-660]().
*   **Priority:** In DMG mode, priority is determined by the sprite's X-coordinate. In CGB mode, priority is determined by the sprite's index in OAM [runtime/src/ppu.c:662-675]().
*   **Attributes:** Sprites support horizontal/vertical flipping and background priority (rendering behind non-zero background colors) [runtime/include/ppu.h:86-89]().

### Code-to-System Mapping: Rendering Data Flow
This diagram illustrates how VRAM and OAM data flow through the rendering functions to produce the final framebuffer.

```mermaid
graph LR
    subgraph "Memory Buffers"
        VRAM["VRAM (Banks 0-1)"]
        OAM["OAM (Object Attribute Memory)"]
        PRAM["Palette RAM (CGB)"]
    end

    subgraph "Rendering Functions [runtime/src/ppu.c]"
        SCAN["ppu_render_scanline()"]
        BG["ppu_render_bg()"]
        WIN["ppu_render_window()"]
        OBJ["ppu_render_sprites()"]
    end

    VRAM --> BG
    VRAM --> WIN
    VRAM --> OBJ
    OAM --> OBJ
    BG --> SCAN
    WIN --> SCAN
    OBJ --> SCAN
    SCAN --> FB["framebuffer / color_framebuffer"]
    PRAM --> SCAN
```
Sources: [runtime/src/ppu.c:514-530](), [runtime/src/ppu.c:641-710]()

## Palette Systems

`libgbrt` supports three distinct palette systems depending on the emulated hardware and the ROM header.

### DMG Palettes
DMG uses three registers: `BGP` (`0xFF47`), `OBP0` (`0xFF48`), and `OBP1` (`0xFF49`). Each register maps four 2-bit color indices to one of four shades of gray [runtime/src/ppu.c:129-131]().

### CGB Palettes
CGB hardware uses internal Palette RAM (BCPS/BCPD and OCPS/OCPD registers). 
*   **Storage:** 64 bytes for Background palettes and 64 bytes for Object palettes, allowing 8 palettes of 4 colors each [runtime/include/ppu.h:145-147]().
*   **Color Format:** Colors are stored as 15-bit RGB (5 bits per channel) [runtime/src/ppu.c:122-127]().

### Compatibility Palettes
When a DMG game is run on CGB hardware, the CGB boot ROM applies specific color palettes based on the ROM's header checksum. `libgbrt` implements this via `compat_palette_index`, which calculates a checksum of the ROM title and looks up a predefined palette combo [runtime/src/ppu.c:186-218]().
*   **Tables:** The implementation includes the full table of checksums and palette words ported from `SameBoy` [runtime/src/ppu.c:35-108]().

## Interrupts and STAT Blocking

The PPU triggers two main interrupts via the `IF` register:
1.  **V-Blank Interrupt:** Triggered when entering Mode 1 [runtime/src/ppu.c:427-430]().
2.  **STAT Interrupt:** A configurable interrupt triggered by various conditions (LY=LYC, Mode 0, Mode 1, or Mode 2 entry) [runtime/include/ppu.h:60-64]().

**STAT Blocking:** The STAT interrupt is "level-triggered" internally. If multiple STAT conditions become true simultaneously, or if a new condition becomes true while a previous one is still active and enabled, no new interrupt is generated. `libgbrt` emulates this by maintaining a `stat_irq_state` and only triggering a CPU interrupt on a rising edge [runtime/src/ppu.c:483-512]().

## Output and Framebuffer

The PPU maintains several framebuffers in the `GBPPU` structure [runtime/include/ppu.h:136-143]():
*   `framebuffer`: Stores 2-bit color indices (DMG).
*   `color_framebuffer`: Stores 15-bit RGB555 values (CGB).
*   `rgb_framebuffer`: Stores final 32-bit RGBA values for host display.

The host application retrieves the final image using `ppu_get_framebuffer`, which returns a pointer to the `rgb_framebuffer` [runtime/src/ppu.c:363-365](). When a frame is complete (end of Mode 1), the `on_vblank` callback is invoked to notify the platform layer [runtime/src/ppu.c:433-435]().

Sources: [runtime/include/ppu.h:136-143](), [runtime/src/ppu.c:363-365](), [runtime/src/ppu.c:433-435]()

---

# Page: APU (Audio Processing Unit)

# APU (Audio Processing Unit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [runtime/include/audio.h](runtime/include/audio.h)
- [runtime/include/audio_stats.h](runtime/include/audio_stats.h)
- [runtime/src/audio.c](runtime/src/audio.c)
- [runtime/src/audio_stats.c](runtime/src/audio_stats.c)
- [tools/diagnose_audio.py](tools/diagnose_audio.py)

</details>



The Audio Processing Unit (APU) in `libgbrt` provides a four-channel sound synthesis engine that emulates the original Game Boy (DMG) and Game Boy Color (CGB) audio hardware. It generates stereo 16-bit signed PCM samples at a fixed rate of 44100 Hz [runtime/src/audio.c:205-207]().

## System Architecture

The APU is encapsulated within the `GBAudio` structure [runtime/src/audio.c:187-220](). It consists of four independent sound channels, a frame sequencer for modulation timing, and a mixer for final output.

### Component Mapping

| Hardware Component | Code Entity | Implementation Details |
| :--- | :--- | :--- |
| **Channel 1** | `Channel1` | Pulse wave with sweep and envelope [runtime/src/audio.c:109-133]() |
| **Channel 2** | `Channel2` | Pulse wave with envelope [runtime/src/audio.c:135-150]() |
| **Channel 3** | `Channel3` | Custom wave table (Wave RAM) [runtime/src/audio.c:152-169]() |
| **Channel 4** | `Channel4` | Noise generator via LFSR [runtime/src/audio.c:171-185]() |
| **Frame Sequencer** | `fs_step`, `fs_timer` | Driven by the `DIV` register [runtime/src/audio.c:198-199]() |
| **Mixer** | `gb_audio_step` | Fixed-point sample generation and filtering [runtime/src/audio.c:47]() |

### APU Data Flow and Control

The following diagram illustrates how MMIO writes and CPU cycles flow through the APU to produce audio samples.

**APU Core Logic Flow**
```mermaid
graph TD
    subgraph "MMIO Interface"
        NR_WRITE["gb_audio_write()"]
        NR_READ["gb_audio_read()"]
    end

    subgraph "Timing Sources"
        DIV_TICK["gb_audio_div_tick()"]
        CPU_STEP["gb_audio_step(cycles)"]
    end

    subgraph "Synthesis Engine"
        FS["Frame Sequencer"]
        CH1["CH1: Pulse + Sweep"]
        CH2["CH2: Pulse"]
        CH3["CH3: Wave RAM"]
        CH4["CH4: Noise (LFSR)"]
    end

    subgraph "Output Pipeline"
        MIX["Mixer (NR50/NR51)"]
        HPF["High-Pass Filter (DC Removal)"]
        SAMP["44100Hz Sample Buffer"]
    end

    NR_WRITE --> CH1 & CH2 & CH3 & CH4
    DIV_TICK --> FS
    FS --> CH1 & CH2 & CH4
    CPU_STEP --> CH1 & CH2 & CH3 & CH4
    CH1 & CH2 & CH3 & CH4 --> MIX
    MIX --> HPF
    HPF --> SAMP
```
**Sources:** [runtime/src/audio.c:47](), [runtime/include/audio.h:42-60]()

## Implementation Details

### Frame Sequencer
The frame sequencer manages the timing of length counters, sweep units, and volume envelopes. It is clocked by the `DIV` register (specifically the transition of bit 4 in normal speed or bit 5 in double speed) [runtime/include/audio.h:54-60]().
*   **Length Counters:** Clocked at 256 Hz.
*   **Sweep Unit:** Clocked at 128 Hz (Channel 1 only).
*   **Volume Envelope:** Clocked at 64 Hz.

### Sample Generation (`gb_audio_step`)
The APU uses a fixed-point accumulator to maintain accurate 44100 Hz timing regardless of the variable cycle counts passed from the recompiled CPU [runtime/src/audio.c:205-208]().
*   **Base Frequency:** 4,194,304 Hz.
*   **Target Frequency:** 44,100 Hz.
*   **Fixed-point ratio:** 16.16 fixed-point value of ~95.108 cycles per sample [runtime/src/audio.c:207]().

### Mixer and Post-Processing
The mixer combines the 4-bit digital outputs of each channel based on the `NR51` (Selection of Sound Output) and `NR50` (Master Volume) registers [runtime/src/audio.c:193-195]().
To prevent audio popping and hardware-level DC bias, the APU implements:
1.  **DC-Offset Removal:** Simple high-pass filtering for both left and right channels [runtime/src/audio.c:211-215]().
2.  **CGB PCM Registers:** Support for `PCM12` (0xFF76) and `PCM34` (0xFF77) for digital signal monitoring [runtime/include/audio.h:74-80]().

## Audio Performance and Statistics

The runtime tracks audio health via the `AudioStats` structure [runtime/include/audio_stats.h:19-51](). This is used to detect buffer underruns and sample drops, which are common when the recompiled binary's execution speed fluctuates.

**Audio Stats Entity Relationship**
```mermaid
classDiagram
    class AudioStats {
        +uint32_t samples_generated
        +uint32_t samples_dropped
        +float buffer_latency_ms
        +float sample_rate_actual
        +audio_stats_sample_generated()
        +audio_stats_update_buffer()
    }
    class GBAudio {
        +uint32_t sample_timer_fixed
        +gb_audio_step()
    }
    GBAudio ..> AudioStats : "triggers samples_generated"
    AudioStats --> SDL2_Platform : "queried for latency/fill"
```
**Sources:** [runtime/include/audio_stats.h:19-51](), [runtime/src/audio_stats.c:63-76]()

## Debugging and Diagnostics

The APU provides several mechanisms for diagnosing audio issues:

### 1. Raw Capture and Tracing
*   **`gb_audio_set_debug(true)`**: Captures raw 16-bit PCM data to `debug_audio.raw` [runtime/src/audio.c:75-83]().
*   **`gb_audio_set_debug_trace(true)`**: Logs detailed register changes and internal channel state to `debug_audio_trace.log` [runtime/src/audio.c:95-103]().

### 2. Diagnostic Tools
The codebase includes a Python utility, `tools/diagnose_audio.py`, which analyzes the `debug_audio.raw` file to identify:
*   **Gap Detection:** Identifies silent frames longer than 20ms, indicating buffer underruns [tools/diagnose_audio.py:103-140]().
*   **DC Offset:** Calculates the mean value of samples to check for bias [tools/diagnose_audio.py:81-85]().
*   **RMS Levels:** Measures volume distribution and dynamic range [tools/diagnose_audio.py:143-159]().

**Sources:** [runtime/src/audio.c:14-32](), [tools/diagnose_audio.py:1-26]()

---

# Page: Interpreter & Differential Execution

# Interpreter & Differential Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [runtime/include/audio.h](runtime/include/audio.h)
- [runtime/include/gbrt.h](runtime/include/gbrt.h)
- [runtime/include/ppu.h](runtime/include/ppu.h)
- [runtime/src/audio.c](runtime/src/audio.c)
- [runtime/src/differential.c](runtime/src/differential.c)
- [runtime/src/interpreter.c](runtime/src/interpreter.c)
- [runtime/src/ppu.c](runtime/src/ppu.c)

</details>



The `gb-recompiled` runtime provides a dual-execution strategy to ensure compatibility and correctness. A built-in interpreter (`gb_interpret`) handles code at addresses not covered by static recompilation, while a differential execution engine (`gb_run_differential`) allows for lock-step verification of the recompiled code against the interpreter's ground truth.

## Interpreter Fallback

The interpreter serves as a safety net for dynamic code execution that the static analyzer could not resolve (e.g., code in RAM, bank-switching edge cases, or obfuscated jumps).

### Implementation Details
The interpreter is implemented in `runtime/src/interpreter.c` and follows the standard SM83 (Game Boy CPU) fetch-decode-execute cycle. It operates directly on the `GBContext` structure, ensuring that any state changes (registers, flags, or memory) are identical to those produced by recompiled code [runtime/src/interpreter.c:105-121]().

Key features of the interpreter include:
*   **Cycle Accuracy:** Uses T-cycle timing tables (`OPCODE_CYCLES` and `CB_OPCODE_CYCLES`) to increment `ctx->cycles` correctly for every instruction [runtime/src/interpreter.c:14-51]().
*   **Hotspot Tracking:** When the generated code falls back to the interpreter, the runtime notes the entry point and duration. This data can be reported to help developers identify areas needing better static analysis coverage [runtime/src/interpreter.c:89-103]().
*   **Instruction Limits:** Supports a global instruction limit (`gbrt_instruction_limit`) to prevent infinite loops during debugging [runtime/src/interpreter.c:130-137]().

### Data Flow: Interpreter Entry
When a recompiled function encounters a jump to an unknown address, it calls `gb_interpret`.

```mermaid
graph TD
    subgraph "Generated Code"
        A["gb_dispatch()"] --> B{"Address Analyzed?"}
        B -- "Yes" --> C["Execute Recompiled Function"]
        B -- "No" --> D["gb_interpret(ctx, addr)"]
    end

    subgraph "Interpreter (interpreter.c)"
        D --> E["Set ctx->pc = addr"]
        E --> F["Fetch Opcode (gb_read8)"]
        F --> G["Decode & Execute Instruction"]
        G --> H["Update ctx->cycles & Registers"]
        H --> I{"ctx->stopped?"}
        I -- "No" --> F
        I -- "Yes" --> J["Return to Dispatcher"]
    end
```
Sources: [runtime/src/interpreter.c:105-123](), [runtime/include/gbrt.h:132-170]()

---

## Differential Execution

Differential execution is a diagnostic mode where the recompiled code and the interpreter run the same ROM in lock-step. After every instruction, the system compares the entire hardware state to detect mismatches.

### State Comparison
The `gb_run_differential` function manages two `GBContext` instances: a "Generated" context and an "Interpreted" context. It compares the following fields [runtime/src/differential.c:55-93]():
*   **Registers:** AF, BC, DE, HL, SP, and PC.
*   **CPU Flags:** Z, N, H, C (packed for comparison).
*   **Memory:** WRAM, VRAM, OAM, HRAM, and IO registers.
*   **Hardware State:** Interrupt masters (IME), DMA/HDMA progress, and the Divider (DIV) counter.

### Mismatch Reporting
If a mismatch is detected, the runtime logs the exact step, the values of both contexts, and the memory bytes at the current PC to `stderr` or a log file [runtime/src/differential.c:55-107]().

### Differential Configuration
Execution is controlled via two primary structures defined in `gbrt.h`:

| Structure | Purpose | Key Fields |
| :--- | :--- | :--- |
| `GBDifferentialOptions` | Configures the comparison session. | `max_steps`, `compare_memory`, `fail_on_fallback`, `input_script` |
| `GBDifferentialResult` | Stores the outcome of the comparison. | `matched`, `steps_completed`, `mismatch_step`, `pc`, `message` |

Sources: [runtime/include/gbrt.h:68-86](), [runtime/src/differential.c:37-42]()

---

## Code Entity Map

The following diagrams map the conceptual systems to specific code entities within the runtime.

### Execution Control Logic
This diagram shows how the runtime decides between generated and interpreted paths during a differential run.

```mermaid
graph LR
    subgraph "Differential Engine (differential.c)"
        RUN["gb_run_differential"] -- "manages" --> CTX_G["GBContext (Generated)"]
        RUN -- "manages" --> CTX_I["GBContext (Interpreted)"]
        
        RUN -- "calls" --> STEP_G["Generated Step"]
        RUN -- "calls" --> STEP_I["gb_interpret (1 instruction)"]
        
        STEP_G -- "updates" --> CTX_G
        STEP_I -- "updates" --> CTX_I
        
        RUN -- "invokes" --> COMP["gb_diff_print_state"]
    end

    subgraph "State Tracking (gbrt.h)"
        CTX_G -- "uses" --> REGS["CPU Registers (af, bc, de, hl)"]
        CTX_G -- "uses" --> HW["Hardware State (dma, hdma, ppu)"]
    end
```
Sources: [runtime/src/differential.c:1-93](), [runtime/include/gbrt.h:132-180]()

### Interpreter Logging & Instrumentation
Mapping of hotspot tracking and tracing entities.

```mermaid
graph TD
    subgraph "Instrumentation (interpreter.c)"
        INT["gb_interpret"] -- "calls" --> NOTE["gbrt_note_interpreter_session"]
        NOTE -- "updates" --> HOT["GBInterpreterHotspot"]
    end

    subgraph "Data Structures (gbrt.h)"
        HOT -- "fields" --> ADDR["addr / bank"]
        HOT -- "fields" --> COUNT["instructions / cycles"]
    end

    subgraph "Debug API (gbrt_debug.h)"
        INT -- "calls" --> TRACE["gbrt_log_trace"]
    end
```
Sources: [runtime/src/interpreter.c:89-103](), [runtime/include/gbrt.h:88-98]()

---

## Usage via CLI
Differential execution is typically invoked via the generated binary's command-line interface:
*   `--differential <steps>`: Runs the specified number of steps in differential mode.
*   `--differential-log <interval>`: Sets how often to print progress logs.
*   `--input <script>`: Provides a cycle-anchored input script to ensure both contexts receive identical joypad input [runtime/src/differential.c:200-220]().

Sources: [runtime/include/gbrt.h:68-76](), [AGENTS.md:62-65]()

---

# Page: Platform Layer (SDL2)

# Platform Layer (SDL2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RECOMPILER_CORRECTNESS_AUDIT_PLAN.md](docs/RECOMPILER_CORRECTNESS_AUDIT_PLAN.md)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/include/gbrt_debug.h](runtime/include/gbrt_debug.h)
- [runtime/include/platform_sdl.h](runtime/include/platform_sdl.h)
- [runtime/src/platform_sdl.cpp](runtime/src/platform_sdl.cpp)

</details>



The Platform Layer provides the essential bridge between the Game Boy runtime (`libgbrt`) and the host operating system. Implemented primarily using **SDL2** and **Dear ImGui**, it handles window management, hardware-accelerated rendering, audio device synchronization, input mapping, and frame pacing to ensure the recompiled Game Boy code runs at the correct physical speed (approx. 59.7 Hz).

### Core API and Lifecycle

The platform layer is initialized by the host application (usually the generated recompiled binary or the launcher) and interfaces with the `GBContext` through a set of registration and polling functions.

*   `gb_platform_init(int scale)`: Initializes SDL2 subsystems (Video, Audio, GameController), creates the `SDL_Window` and `SDL_Renderer`, and sets up the initial window scale [runtime/include/platform_sdl.h:45]().
*   `gb_platform_register_context(GBContext* ctx)`: Attaches a runtime context to the platform layer, which populates the `GBPlatformCallbacks` within the context to enable audio and save-data persistence [runtime/include/platform_sdl.h:50]().
*   `gb_platform_poll_events(GBContext* ctx)`: Processes the SDL event queue, handling window resizing, keyboard/controller input, and ImGui interactions. It returns `false` if a quit event is detected [runtime/include/platform_sdl.h:76]().
*   `gb_platform_render_frame(const uint32_t* framebuffer)`: Uploads the 160x144 RGBA8888 guest framebuffer to an `SDL_Texture` and presents it using the configured scaling mode [runtime/include/platform_sdl.h:81]().
*   `gb_platform_vsync(uint32_t frame_cycles)`: The primary synchronization point that throttles the execution loop to match the Game Boy's clock [runtime/include/platform_sdl.h:136]().

#### Platform Implementation Flow
The following diagram illustrates how the platform layer connects the host hardware to the `GBContext`.

**Host to Guest Abstraction**
```mermaid
graph TD
    subgraph "Host OS (SDL2/ImGui)"
        "SDL_Event"["SDL_Event Queue"]
        "SDL_Renderer"["SDL_Renderer (GPU)"]
        "SDL_Audio"["SDL_Audio Device"]
    end

    subgraph "Platform Layer (platform_sdl.cpp)"
        "poll_events"["gb_platform_poll_events"]
        "render_frame"["gb_platform_render_frame"]
        "vsync"["gb_platform_vsync"]
        "audio_cb"["sdl_audio_callback"]
    end

    subgraph "Runtime (libgbrt)"
        "GBContext"["GBContext (Registers/RAM)"]
        "Callbacks"["GBPlatformCallbacks"]
    end

    "SDL_Event" --> "poll_events"
    "poll_events" --> "GBContext"
    "GBContext" -- "ppu_get_framebuffer" --> "render_frame"
    "render_frame" --> "SDL_Renderer"
    "GBContext" -- "on_audio_sample" --> "audio_cb"
    "audio_cb" --> "SDL_Audio"
    "vsync" -- "Sleep/BusyWait" --> "Host OS (SDL2/ImGui)"
```
Sources: [runtime/src/platform_sdl.cpp:29-41](), [runtime/include/platform_sdl.h:40-152]()

---

### Frame Pacing and Hybrid Synchronization

Game Boy hardware runs at exactly **59.7275 Hz**. To achieve smooth motion without stutter, `gb-recompiled` implements a hybrid frame pacing strategy in `gb_platform_vsync`. By default, host VSync is disabled (`g_vsync = false`) to avoid locking to 60Hz or 144Hz monitors, which would cause audio pitch shifting or drift [runtime/src/platform_sdl.cpp:39]().

The pacing logic calculates the target wall-clock time for the next frame and uses a three-stage approach:
1.  **Long Sleep**: If the remaining time is significant, it uses `SDL_Delay` to yield the CPU.
2.  **Short Sleep**: As the deadline approaches, it uses high-precision OS sleeps.
3.  **Busy-Wait**: For the final few microseconds, it spins in a loop to ensure sub-millisecond accuracy [runtime/src/platform_sdl.cpp:136]().

Sources: [runtime/src/platform_sdl.cpp:36-48](), [runtime/include/platform_sdl.h:136]()

---

### Audio Architecture

Audio is handled via a push-pull ring buffer system. The `GBContext` triggers the `on_audio_sample` callback whenever the APU generates a new sample (at 44100 Hz).

*   **Ring Buffer**: Samples are pushed into a thread-safe ring buffer.
*   **Start Threshold**: To prevent immediate underruns, audio playback only begins once the buffer reaches a `g_audio_start_threshold` (typically 80ms of latency) [runtime/src/platform_sdl.cpp:40-41]().
*   **SDL Callback**: `sdl_audio_callback` pulls samples from the ring buffer on the SDL audio thread. If the buffer is empty, it outputs silence and increments an underrun counter [runtime/src/platform_sdl.cpp:175]().

Sources: [runtime/src/platform_sdl.cpp:111-120](), [runtime/src/platform_sdl.cpp:170-180]()

---

### Input and Automation

The platform layer maps host keyboard and game controller events to the Game Boy's `g_joypad_buttons` and `g_joypad_dpad` registers [runtime/include/platform_sdl.h:17-18]().

#### Input Mapping and Capture
Users can bind keys or controller axes to Game Boy buttons via an ImGui-based binding UI. The system supports:
*   **Binding Capture**: A state machine that listens for the next physical input to assign it to a specific `GBInputAction` [runtime/src/platform_sdl.cpp:148-151]().
*   **Live Recording**: Input can be serialized to a file in real-time for later replay [runtime/include/platform_sdl.h:104]().

#### Automation Scripts
The platform supports two types of automation scripts for testing and speedrunning:
1.  **Frame-Anchored**: Legacy format `frame:buttons:duration`.
2.  **Cycle-Anchored**: High-precision format `c<cycle>:buttons:<duration_cycles>`, allowing inputs to be injected at specific CPU cycles for cycle-accurate reproducibility [runtime/include/platform_sdl.h:94-98]().

**Input Data Flow**
```mermaid
graph LR
    subgraph "Physical Input"
        "KB"["Keyboard"]
        "Pad"["Game Controller"]
    end

    subgraph "Binding Logic"
        "g_keyboard_bindings"["g_keyboard_bindings"]
        "g_controller_bindings"["g_controller_bindings"]
    end

    subgraph "Automation"
        "Script"["Automation Script"]
        "Record"["Input Recorder"]
    end

    "KB" --> "g_keyboard_bindings"
    "Pad" --> "g_controller_bindings"
    "g_keyboard_bindings" --> "FinalState"["gb_platform_get_joypad"]
    "g_controller_bindings" --> "FinalState"
    "Script" -- "Override" --> "FinalState"
    "FinalState" --> "Record"
    "FinalState" --> "GBContext"["GBContext Joypad Reg"]
```
Sources: [runtime/src/platform_sdl.cpp:142-161](), [runtime/include/platform_sdl.h:131]()

---

### Viewport and Scaling

The renderer supports multiple `GBRenderScalingMode` options to handle different window sizes and aspect ratios [runtime/src/platform_sdl.cpp:63-68]():

| Mode | Description |
| :--- | :--- |
| `PIXEL_PERFECT` | Integer scaling of 160x144, centered in the window. |
| `ASPECT_FIT` | Scales to fit the window while maintaining the 10:9 aspect ratio. |
| `ASPECT_FILL` | Scales to fill the window, cropping edges if necessary. |
| `STRETCH` | Non-uniform scaling to fill the entire window area. |

Additionally, the layer supports `GB_RENDER_FILTER_NEAREST` (crisp pixels) and `GB_RENDER_FILTER_LINEAR` (smooth scaling) [runtime/src/platform_sdl.cpp:69-72]().

Sources: [runtime/src/platform_sdl.cpp:121-130](), [runtime/src/platform_sdl.cpp:32-35]()

---

### Persistence and Preferences

The platform layer manages the persistence of both guest data and host settings:
*   **Battery RAM / RTC**: Implements `load_battery_ram`, `save_battery_ram`, and RTC data callbacks to save `.sav` files to the filesystem [runtime/include/gbrt.h]().
*   **Preferences (.ini)**: Host settings such as volume, scaling mode, window size, and input bindings are persisted to an `.ini` file using a simple key-value parser, ensuring the emulator state is restored across sessions [runtime/src/platform_sdl.cpp:113-115]().

Sources: [runtime/src/platform_sdl.cpp:52-60](), [runtime/include/platform_sdl.h:31-38]()

---

# Page: Testing & Verification

# Testing & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACCURACY.md](ACCURACY.md)
- [dino.png](dino.png)
- [tools/run_tests.py](tools/run_tests.py)

</details>



This page provides an overview of the testing and verification strategies used to ensure the functional accuracy and performance of the `gb-recompiled` pipeline. Testing is divided into automated regression suites, trace-guided coverage analysis, and runtime differential execution.

The verification process bridges the gap between the static analysis performed by `gbrecomp` and the hardware-accurate behavior expected by the Game Boy architecture.

## Verification Architecture

The testing ecosystem consists of Python-based drivers that orchestrate the recompilation of test ROMs, the building of the resulting C code, and the execution of the final binaries to verify output against known hardware behaviors.

### System Mapping

The following diagram illustrates how testing tools interact with the core codebase components:

**Testing Infrastructure Overview**
```mermaid
graph TD
    subgraph "Testing Tools (Python Space)"
        RUNNER["tools/run_tests.py"]
        GT_COMP["tools/compare_ground_truth.py"]
        BENCH["tools/benchmark_emulators.py"]
    end

    subgraph "Recompilation Pipeline"
        RECOMP["gbrecomp (CLI)"]
        ANALYZER["Analyzer Class"]
        EMITTER["CEmitter Class"]
    end

    subgraph "Execution & Runtime"
        BIN["Generated Binary"]
        LIBGBRT["libgbrt (Runtime)"]
        DIFF["gb_run_differential"]
        INTERP["gb_interpret"]
    end

    RUNNER -->|"Invokes"| RECOMP
    RECOMP --> ANALYZER
    ANALYZER --> EMITTER
    EMITTER -->|"Generates"| BIN
    BIN -->|"Links"| LIBGBRT
    LIBGBRT -->|"Verification Mode"| DIFF
    DIFF -->|"Fallback"| INTERP
    GT_COMP -->|"Validates"| ANALYZER
```
**Sources:** [tools/run_tests.py:1-19](), [tools/compare_ground_truth.py:1-20](), [tools/benchmark_emulators.py:1-15]()

---

## Automated Test Runner

The primary tool for regression testing is `tools/run_tests.py`. This script automates the end-to-end workflow for the **Blargg** and **Mooneye** test suites.

*   **Workflow**: The runner recompiles each ROM, builds it using CMake and Ninja, and executes the binary with the `--limit-frames` flag [tools/run_tests.py:151-194]().
*   **Success Criteria**: 
    *   **Blargg**: Searches for the "Passed" substring in the serial output [tools/run_tests.py:12-12]().
    *   **Mooneye**: Monitors the serial port for a specific Fibonacci sequence (`03 05 08 0D 15 22`) [tools/run_tests.py:39-40]().
*   **Current Status**: As of the latest report, the project maintains approximately **40% overall accuracy** across the Mooneye acceptance suite [ACCURACY.md:7-13]().

For details on configuring and running these tests, see [Automated Test Runner (Blargg & Mooneye)](#4.1).

---

## Ground-Truth & Trace-Guided Recompilation

Static analysis often fails to discover code reachable only through complex bank-switching or jump tables. To achieve high coverage, `gb-recompiled` supports **Trace-Guided Recompilation**.

*   **Trace Capture**: Dynamic execution traces (Bank:Address pairs) are captured using external emulators like PyBoy.
*   **Seeding the Analyzer**: These traces are fed into `gbrecomp` via the `--use-trace` flag, ensuring the `Analyzer` processes every instruction executed during a real game session.
*   **Coverage Measurement**: `tools/compare_ground_truth.py` compares the static analysis results against the dynamic trace to identify "blind spots" in the recompiler.

For details on the trace format and iterative refinement, see [Ground Truth & Trace-Guided Recompilation](#4.2).

---

## Differential Execution & Diagnostics

When a recompiled game behaves incorrectly, the **Differential Mode** is used to pinpoint the exact instruction where the state diverges from the reference.

**Differential Logic Flow**
```mermaid
sequenceDiagram
    participant B as Recompiled Binary
    participant D as gb_run_differential
    participant I as gb_interpret (Interpreter)
    participant C as GBContext (State)

    B->>D: Execute Instruction Block
    D->>I: Run same instructions in Interpreter
    I->>C: Update Shadow State
    D->>C: Compare Registers, RAM, VRAM
    alt Mismatch Detected
        D->>B: Log GBDifferentialResult & Abort
    else Match
        D->>B: Continue Execution
    end
```
**Sources:** [libgbrt/include/gbrt/differential.h:1-20](), [libgbrt/src/differential.c:1-50]()

*   **Hotspot Analysis**: The `--report-interpreter-hotspots` flag identifies code that frequently falls back to the interpreter, which is critical for performance tuning.
*   **Subsystem Diagnostics**: Specialized tools like `tools/analyze_audio.py` and `tools/compare_lcd_transitions.py` are used to verify the `ppu_tick` and `gb_audio_step` implementations.

For details on differential debugging and performance profiling, see [Interpreter Hotspot Analysis & Benchmarking](#4.3).

---

## Accuracy Summary & Limitations

The project tracks accuracy metrics in `ACCURACY.md`. Current limitations include:

| Limitation | Impact |
| :--- | :--- |
| **Cycle-Exact Timing** | Batching instructions between sync points causes failures in Mooneye timing tests [ACCURACY.md:133-133](). |
| **Boot ROM** | The recompiler does not emulate the boot ROM; tests checking post-boot register state are skipped [ACCURACY.md:134-134](). |
| **PPU Granularity** | PPU sub-mode timing is not yet accurate to the T-cycle [ACCURACY.md:137-137](). |

**Sources:** [ACCURACY.md:131-138]()

---

# Page: Automated Test Runner (Blargg & Mooneye)

# Automated Test Runner (Blargg & Mooneye)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACCURACY.md](ACCURACY.md)
- [tools/run_tests.py](tools/run_tests.py)

</details>



The `gb-recompiled` project utilizes an automated test suite to verify the accuracy of the recompiler and its runtime library. The primary tool for this is `tools/run_tests.py`, which orchestrates the end-to-end process of recompiling test ROMs, building the resulting C code, executing the binaries, and validating the output against established test protocols from the Game Boy community.

## Test Runner Architecture

The test runner is a Python-based automation script that manages a pipeline of four distinct stages for every ROM in the test catalogue [tools/run_tests.py:4-12](). It targets two major test suites: **Blargg's Game Boy Test ROMs** and the **Mooneye Test Suite (MTS)** [tools/run_tests.py:36-57]().

### Execution Pipeline

The `run_test` function encapsulates the logic for a single test case [tools/run_tests.py:151-164]().

1.  **Recompilation**: The script invokes the `gbrecomp` binary on a target `.gb` file, outputting a generated C project into a dedicated subdirectory within `output/test_run/` [tools/run_tests.py:177-189]().
2.  **Compilation**: It runs `cmake` followed by `ninja` within the output directory to compile the generated C code and link it against `libgbrt` [tools/run_tests.py:7-8]().
3.  **Execution**: The resulting executable is launched with the `--limit-frames` flag to prevent infinite loops and ensure tests terminate within a reasonable "game-time" window [tools/run_tests.py:8]().
4.  **Verification**: The script captures the serial output (SB register) from the execution and applies suite-specific regex or byte-sequence matching to determine the result [tools/run_tests.py:9-12]().

### Data Flow Diagram

The following diagram illustrates the flow from a raw ROM file to a PASS/FAIL status.

**Test Runner Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        ROM["Test ROM (.gb)"]
        Catalogue["Test Catalogue (BLARGG_ROMS, MOONEYE_ACCEPTANCE)"]
    end

    subgraph "Processing Space (run_test)"
        RECOMP["gbrecomp (Step 1)"]
        CMAKE["CMake + Ninja (Step 2)"]
        EXEC["Test Binary --limit-frames (Step 3)"]
    end

    subgraph "Verification Space"
        SERIAL["Serial Output Capture"]
        MOONEYE_VAL["Mooneye Fibonacci Check"]
        BLARGG_VAL["Blargg 'Passed' String Match"]
    end

    ROM --> RECOMP
    Catalogue --> RECOMP
    RECOMP --> CMAKE
    CMAKE --> EXEC
    EXEC --> SERIAL
    SERIAL --> MOONEYE_VAL
    SERIAL --> BLARGG_VAL
    MOONEYE_VAL --> RESULT["PASS/FAIL Status"]
    BLARGG_VAL --> RESULT
```
Sources: [tools/run_tests.py:43-128](), [tools/run_tests.py:151-194]()

## PASS/FAIL Determination

Different test suites use different protocols for signaling success via the Game Boy's serial port.

### Mooneye MTS Protocol
Mooneye tests signal a successful completion by writing a specific sequence of bytes to the serial data register. This sequence follows the Fibonacci progression: `0x03, 0x05, 0x08, 0x0D, 0x15, 0x22` [tools/run_tests.py:39-40](). If this exact sequence is detected in the captured serial stream, the test is marked as `PASS`.

### Blargg Protocol
Blargg's tests output ASCII text via the serial port. The test runner scans the resulting string for the substring `"Passed"` [tools/run_tests.py:12](). These tests often take significantly longer to run than Mooneye tests, sometimes requiring frame limits as high as 3600 frames (approx. 60 seconds) [tools/run_tests.py:48-57]().

Sources: [tools/run_tests.py:11-12](), [tools/run_tests.py:39-40]()

## Implementation Details

The test runner utilizes several helper functions and data structures to manage the test lifecycle.

| Entity | Role |
| :--- | :--- |
| `BLARGG_ROMS` | List of tuples defining test name, ROM path, frame limit, and suite type [tools/run_tests.py:48-57](). |
| `MOONEYE_ACCEPTANCE` | List of paths to Mooneye acceptance tests [tools/run_tests.py:59-128](). |
| `run_test()` | The core driver function for recompiling, building, and running a test [tools/run_tests.py:151](). |
| `find_executable()` | Locates the compiled test binary in the build directory, filtering out non-executable files [tools/run_tests.py:143-148](). |
| `sanitize()` | Ensures test names are safe for use as directory names [tools/run_tests.py:139-140](). |

**Code Entity Interaction**
```mermaid
graph LR
    subgraph "tools/run_tests.py"
        Main["__main__"]
        RT["run_test()"]
        FE["find_executable()"]
        CAT["Test Catalogues"]
    end

    subgraph "System Commands"
        GBR["gbrecomp"]
        NIN["ninja"]
        BIN["Generated Binary"]
    end

    Main --> CAT
    Main --> RT
    RT --> GBR
    RT --> NIN
    RT --> FE
    FE --> BIN
    RT --> BIN
```
Sources: [tools/run_tests.py:139-194]()

## Current Accuracy & Results

As of the latest report, the recompiler achieves approximately **40% overall accuracy** across the standard test suites [ACCURACY.md:9-13]().

### Accuracy Summary
| Suite | Passed | Total | Pass Rate |
| :--- | :--- | :--- | :--- |
| Blargg | 3 | 8 | 38% |
| Mooneye Acceptance | 25 | 62 | 40% |
| **Total** | **28** | **70** | **40%** |

### Known Limitations
The following factors contribute to current test failures:

*   **Cycle-Exact Timing**: The static recompiler batches instructions between synchronization points. This optimization causes failures in Mooneye timing tests (e.g., `call_timing`, `push_timing`) that expect T-cycle precision [ACCURACY.md:133]().
*   **Boot ROM**: The recompiler does not emulate the Game Boy boot ROM. Tests that rely on the initial state of registers or hardware after the boot sequence (e.g., `boot_regs-cgb`) are skipped or fail [ACCURACY.md:134]().
*   **PPU Granularity**: Most Mooneye PPU tests check interrupt timing at exact T-cycle boundaries. The current PPU emulation does not yet reach this level of sub-mode timing accuracy [ACCURACY.md:137]().
*   **Edge Case Modeling**: Specific hardware quirks like the `HALT` bug, OAM corruption, and memory access timing are not yet fully modeled in `libgbrt` [ACCURACY.md:136]().

Sources: [ACCURACY.md:7-13](), [ACCURACY.md:131-138]()

---

# Page: Ground Truth & Trace-Guided Recompilation

# Ground Truth & Trace-Guided Recompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GROUND_TRUTH_WORKFLOW.md](GROUND_TRUTH_WORKFLOW.md)
- [tools/capture_ground_truth.py](tools/capture_ground_truth.py)
- [tools/capture_pyboy_frames.py](tools/capture_pyboy_frames.py)
- [tools/compare_ground_truth.py](tools/compare_ground_truth.py)
- [tools/run_ground_truth.py](tools/run_ground_truth.py)
- [tools/setup.bat](tools/setup.bat)
- [tools/setup.sh](tools/setup.sh)

</details>



The `gb-recompiled` project utilizes a hybrid approach to code discovery, combining static recursive descent analysis with dynamic execution traces. This "Trace-Guided Recompilation" strategy is essential for handling complex Game Boy ROMs that utilize computed control flow (e.g., jump tables) which are often invisible to purely static analysis [GROUND_TRUTH_WORKFLOW.md:5-6]().

## Overview of the Trace-Guided Workflow

The workflow bridges the gap between a mature emulator (PyBoy) and the static recompiler (`gbrecomp`). By recording a "Ground Truth" of executed instructions, the recompiler can seed its analysis with proven entry points [GROUND_TRUTH_WORKFLOW.md:6-7]().

### Trace-Guided Data Flow
The following diagram illustrates the transition from dynamic execution in PyBoy to the static analysis seeds in `gbrecomp`.

**System-to-Code Mapping: Trace Generation and Ingestion**
```mermaid
graph TD
    subgraph "Dynamic Space (PyBoy)"
        A["tools/capture_ground_truth.py"] --> B["PyBoy.tick()"]
        B --> C["pyboy.register_file.PC"]
        B --> D["pyboy.cartridge.active_rom_bank"]
        C & D --> E["visited (Set of Bank:Addr)"]
    end

    E --> F[".trace File"]

    subgraph "Static Space (gbrecomp)"
        F --> G["gbrecomp --use-trace"]
        G --> H["Analyzer::add_entry_point"]
        H --> I["Recursive Descent Analysis"]
    end
```
Sources: [tools/capture_ground_truth.py:22-48](), [GROUND_TRUTH_WORKFLOW.md:38-44](), [tools/run_ground_truth.py:87-89]()

## Capturing Ground Truth

The `tools/capture_ground_truth.py` script uses the PyBoy emulator to execute a ROM and log every unique `Bank:Address` pair encountered [tools/capture_ground_truth.py:9-12]().

### Key Mechanics
- **Sampling**: The script samples the Program Counter (`PC`) and the `active_rom_bank` from the emulator state [tools/capture_ground_truth.py:41-45]().
- **Automation**: To maximize code coverage, it employs random input mashing to explore various game states and code paths [tools/capture_ground_truth.py:52-61]().
- **Output Format**: The resulting `.trace` file is a plain-text list of unique execution points sorted by bank and address [tools/capture_ground_truth.py:70-72]().

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Headless Mode** | Runs PyBoy with `window="null"` for performance. | [tools/capture_ground_truth.py:26]() |
| **Input Automation** | Simulates A/Start to skip intros, then randomizes D-pad/buttons. | [tools/capture_ground_truth.py:54-61]() |
| **Bank Detection** | Specifically handles ROM bank detection for addresses in `0x4000-0x7FFF`. | [tools/capture_ground_truth.py:43-47]() |

Sources: [tools/capture_ground_truth.py:1-78]()

## Recompilation and Coverage Verification

Once a trace is captured, it is passed to `gbrecomp` using the `--use-trace` flag [GROUND_TRUTH_WORKFLOW.md:41-44](). The recompiler treats every address in the trace as a guaranteed function entry point, triggering recursive descent from each one.

### Measuring Coverage
The `tools/compare_ground_truth.py` script measures the effectiveness of the recompilation by comparing the generated C code against the ground truth trace [tools/compare_ground_truth.py:154-157]().

**Coverage Analysis Process**
```mermaid
graph TD
    subgraph "Input Sources"
        TR["ground_truth.trace"]
        C_SRC["Recompiled .c Files"]
    end

    subgraph "tools/compare_ground_truth.py"
        P1["parse_trace_file()"]
        P2["parse_recompiled_code()"]
        COMP["Set Intersection/Difference"]
    end

    TR --> P1
    C_SRC --> P2
    P1 & P2 --> COMP
    COMP --> OUT["Coverage % & Missing Addresses"]
```
Sources: [tools/compare_ground_truth.py:42-108](), [tools/compare_ground_truth.py:154-175]()

The tool parses recompiled C files for comments in the format `/* BB:AAAA */` (where BB is bank and AAAA is address), which are emitted by the `CEmitter` to mark instruction boundaries [tools/compare_ground_truth.py:61-80]().

## Iterative Refinement

For complex ROMs, a single random trace may not reach 100% coverage. The workflow supports an iterative refinement loop [GROUND_TRUTH_WORKFLOW.md:59-60]().

1. **Profiling**: The recompiled binary itself can log its own execution using the `--trace-entries` flag [GROUND_TRUTH_WORKFLOW.md:64](). This is useful for capturing paths reached during manual play of the recompiled version.
2. **Merging**: New traces can be merged with existing ones using standard shell commands or `tools/run_ground_truth.py` logic to create a comprehensive seed list [GROUND_TRUTH_WORKFLOW.md:68-70](), [tools/run_ground_truth.py:186-207]().
3. **Automated Runner**: The `tools/run_ground_truth.py` script automates this entire cycle: capturing, compiling, and verifying in a single command [tools/run_ground_truth.py:12-17]().

### Comparison with Disassembly
Alternatively, `compare_ground_truth.py` can compare recompiled code against a full disassembly generated by `mgbdis` [tools/compare_ground_truth.py:11-16](). This provides a "static-to-static" coverage metric, though it is often less accurate than trace-based comparison because disassemblers also struggle with data-mixed-with-code [tools/compare_ground_truth.py:180-196]().

Sources: [tools/run_ground_truth.py:1-215](), [GROUND_TRUTH_WORKFLOW.md:1-86](), [tools/compare_ground_truth.py:110-151]()

---

# Page: Interpreter Hotspot Analysis & Benchmarking

# Interpreter Hotspot Analysis & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/audio_stats.h](runtime/include/audio_stats.h)
- [runtime/src/audio_stats.c](runtime/src/audio_stats.c)
- [tools/analyze_audio.py](tools/analyze_audio.py)
- [tools/benchmark_emulators.py](tools/benchmark_emulators.py)
- [tools/compare_lcd_transitions.py](tools/compare_lcd_transitions.py)
- [tools/diagnose_audio.py](tools/diagnose_audio.py)
- [tools/summarize_interpreter_log.py](tools/summarize_interpreter_log.py)

</details>



This page details the tools and methodologies used to analyze the performance of recompiled Game Boy binaries, identify execution bottlenecks that trigger the interpreter fallback, and perform subsystem-specific diagnostics for the PPU and APU.

## Interpreter Hotspot Analysis

When `gb-recompiled` encounters an address that was not identified during static analysis, it falls back to a cycle-accurate interpreter (`gb_interpret`). While this ensures correctness, frequent transitions to the interpreter significantly degrade performance.

### Data Collection and Reporting
The generated binaries support a specific flag to log these events. When executed with `--report-interpreter-hotspots`, the runtime tracks every entry into the interpreter, including the bank, address, instruction count, and cycle count [tools/summarize_interpreter_log.py:37-45]().

### Log Summarization
The `tools/summarize_interpreter_log.py` script parses the resulting console output or log file to provide a structured report of execution "hotspots."

**Key Functions and Logic:**
* **Regex Parsing**: The script uses `FRAME_RE`, `SUMMARY_RE`, and `HOTSPOT_RE` to extract data from the runtime's standard output [tools/summarize_interpreter_log.py:19-45]().
* **Address Resolution**: It maps raw addresses to Game Boy memory regions (e.g., `ROM0`, `VRAM`, `WRAM`) to help developers identify if the code is running from a bank-switched area or RAM [tools/summarize_interpreter_log.py:193-215]().
* **Coverage Gap Detection**: It specifically identifies opcodes that triggered the fallback, which is useful for refining the `Analyzer` heuristics [tools/summarize_interpreter_log.py:46-50]().

### Hotspot Analysis Workflow
The following diagram illustrates the flow from running a recompiled binary to identifying missing code coverage.

**Interpreter Diagnostic Pipeline**
```mermaid
graph TD
    subgraph "Runtime Execution"
        A["Recompiled Binary"] -- "--report-interpreter-hotspots" --> B["gb_interpret()"]
        B --> C["Log: [INTERP] Hotspot #N"]
    end

    subgraph "Post-Processing"
        C --> D["tools/summarize_interpreter_log.py"]
        D --> E["ParsedLog Object"]
        E --> F["Ranked Hotspot List"]
        F --> G["Action: Update Symbols or Trace"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
```
Sources: [tools/summarize_interpreter_log.py:19-50](), [tools/summarize_interpreter_log.py:253-263]()

## Performance Benchmarking

The `tools/benchmark_emulators.py` utility provides a standardized way to compare the performance of `gb-recompiled` against `PyBoy` (the ground-truth reference).

### Benchmark Metrics
The script measures several key performance indicators (KPIs):
* **Mean FPS**: Calculated based on total frames divided by wall-clock time [tools/benchmark_emulators.py:42]().
* **Realtime Multiple**: How many times faster than original hardware (DMG ~59.7 FPS) the emulator runs [tools/benchmark_emulators.py:43]().
* **Peak RSS**: Peak Resident Set Size (memory usage) of the process [tools/benchmark_emulators.py:44]().
* **Speedup**: The relative performance gain of the recompiled binary over the PyBoy baseline [tools/benchmark_emulators.py:45]().

### Automated Build Integration
The benchmarker can automatically trigger optimized builds of the recompiled project using `cmake` and `ninja`. It forces `CMAKE_BUILD_TYPE=Release` and allows overriding the generated C code optimization level via `-DGBRECOMP_GENERATED_OPT_LEVEL` [tools/benchmark_emulators.py:103-114]().

### Data Flow for Benchmarking
```mermaid
graph LR
    subgraph "Benchmark Runner"
        SR["RunnerSpec"] --> RM["run_and_measure()"]
        RM --> TR["TrialResult"]
    end

    subgraph "System Monitoring"
        RM -- "psutil" --> RSS["Peak RSS Bytes"]
        RM -- "perf_counter" --> WS["Wall Seconds"]
    end

    TR --> SUM["RunnerSummary"]
    SUM --> JSON["benchmark_results.json"]
```
Sources: [tools/benchmark_emulators.py:28-46](), [tools/benchmark_emulators.py:161-195]()

## Subsystem Diagnostics

### PPU: LCD Transition Analysis
The PPU's timing is critical for games that toggle the LCD on/off for effects or during loading. `tools/compare_lcd_transitions.py` compares the cycles spent with the LCD disabled between a `libgbrt` log and a PyBoy execution [tools/compare_lcd_transitions.py:2-10]().

* **LCD Spans**: The tool tracks "spans" (contiguous blocks of cycles where the LCD is off) and compares their duration and start/end points [tools/compare_lcd_transitions.py:62-81]().
* **Frame Alignment**: It uses `FRAME_RE` to synchronize the runtime log with PyBoy's frame count [tools/compare_lcd_transitions.py:28-34]().

### APU: Audio Analysis
Audio performance is tracked via the `AudioStats` structure in the runtime and analyzed using Python scripts.

| Component | Role | File |
| :--- | :--- | :--- |
| `AudioStats` | Struct tracking samples generated, queued, and dropped. | [runtime/include/audio_stats.h:19-51]() |
| `audio_stats_tick` | Resets per-second counters and calculates actual sample rate. | [runtime/src/audio_stats.c:26-61]() |
| `diagnose_audio.py` | Analyzes `debug_audio.raw` for gaps, DC offset, and RMS levels. | [tools/diagnose_audio.py:32-88]() |
| `analyze_audio.py` | Converts raw PCM data to WAV and calculates peak amplitude. | [tools/analyze_audio.py:13-62]() |

**Key Diagnostic Checks:**
1. **Gap Detection**: `diagnose_audio.py` identifies consecutive silent frames longer than 20ms, which indicate buffer underruns [tools/diagnose_audio.py:103-140]().
2. **Buffer Latency**: The runtime calculates estimated latency in milliseconds based on the current fill of the SDL audio ring buffer [runtime/src/audio_stats.c:68-71]().
3. **Sample Rate Consistency**: The `sample_rate_actual` is measured by comparing samples generated against the system clock [runtime/src/audio_stats.c:39-42]().

Sources: [runtime/include/audio_stats.h:19-51](), [runtime/src/audio_stats.c:26-61](), [tools/diagnose_audio.py:32-140](), [tools/analyze_audio.py:13-62]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [recompiler/include/recompiler/ir/ir.h](recompiler/include/recompiler/ir/ir.h)
- [recompiler/include/recompiler/symbol_table.h](recompiler/include/recompiler/symbol_table.h)
- [recompiler/src/analyzer.cpp](recompiler/src/analyzer.cpp)
- [recompiler/src/codegen/c_emitter.cpp](recompiler/src/codegen/c_emitter.cpp)
- [recompiler/src/symbol_table.cpp](recompiler/src/symbol_table.cpp)
- [runtime/include/audio.h](runtime/include/audio.h)
- [runtime/include/ppu.h](runtime/include/ppu.h)
- [runtime/src/audio.c](runtime/src/audio.c)
- [runtime/src/differential.c](runtime/src/differential.c)
- [runtime/src/gbrt.c](runtime/src/gbrt.c)
- [runtime/src/ppu.c](runtime/src/ppu.c)

</details>



This glossary defines the technical terms, architectural components, and hardware concepts specific to the `gb-recompiled` project. It serves as a reference for understanding the relationship between Game Boy hardware emulation and static recompilation.

## Core Architectural Terms

### Static Recompiler (`gbrecomp`)
The offline tool that translates Game Boy LR35902 machine code into C source code. It performs control-flow analysis to identify function boundaries and bank-switching patterns before generating code.
*   **Key Files**: `recompiler/src/main.cpp`, `recompiler/src/analyzer.cpp` [recompiler/src/analyzer.cpp:1-6]()
*   **Primary Output**: A C project containing recompiled instructions and a `gb_dispatch` table.

### Runtime Library (`libgbrt`)
The shared support library that recompiled ROMs link against. It provides the implementation for the CPU state, memory bus, PPU, APU, and platform abstraction (SDL2).
*   **Key Files**: `runtime/src/gbrt.c`, `runtime/include/gbrt.h` [runtime/src/gbrt.c:1-5]()

### GBContext
The central data structure representing the entire state of a Game Boy instance. It includes CPU registers (`A`, `B`, `C`, `D`, `E`, `H`, `L`, `PC`, `SP`), flags, and pointers to all memory regions (WRAM, VRAM, HRAM, OAM).
*   **Implementation**: `struct GBContext` in `gbrt.h`.
*   **Usage**: Every recompiled function accepts a `GBContext* ctx` as its first argument [recompiler/src/codegen/c_emitter.cpp:101-107]().

---

## Recompiler & Analysis Terms

### Analyzer
The component responsible for recursive descent traversal of the ROM to build a Control Flow Graph (CFG). It identifies `BasicBlock` and `Function` entities.
*   **Key Function**: `Analyzer::analyze()` in `analyzer.cpp`.
*   **Logic**: It handles complex Game Boy patterns like `RST` jump tables and bank-switch propagation [recompiler/src/analyzer.cpp:145-219]().

### Symbol Table
A mapping of memory addresses to human-readable names, typically imported from `.sym` files. It is used to seed the analyzer with entry points and to generate sanitized C identifiers (e.g., `sym_MainLoop`).
*   **Sanitization**: Logic that converts assembly labels into C-safe names, prefixing with `sym_` and avoiding C keywords [recompiler/src/symbol_table.cpp:56-89]().
*   **Type Inference**: Differentiating between `FUNCTION`, `LABEL`, and `DATA` based on address and naming conventions [recompiler/src/symbol_table.cpp:109-115]().

### IR (Intermediate Representation)
The platform-independent representation of Game Boy instructions used between analysis and C emission.
*   **Structures**: `ir::Program`, `ir::Function`, `ir::BasicBlock`, and `ir::IRInstruction` [recompiler/include/recompiler/ir/ir.h]().

### CEmitter
The C code generator that translates the IR into valid C11 code. It manages indentation, function scoping, and the emission of hardware-wrapped macros (e.g., `gbrt_read8`).
*   **Key Class**: `CEmitter` in `c_emitter.cpp` [recompiler/src/codegen/c_emitter.cpp:44-45]().

### Analysis Entities to Code Mapping
The following diagram illustrates how architectural concepts in the recompiler map to specific C code structures.

**Recompiler Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Boy Function"]
        B["Jump Target"]
        C["Memory Access"]
        D["Bank Switch"]
    end

    subgraph "Code Entity Space (recompiler/src/codegen/c_emitter.cpp)"
        A --> E["CEmitter::begin_function"]
        B --> F["CEmitter::emit_label"]
        C --> G["CEmitter::emit_load8_addr"]
        D --> H["CEmitter::emit_bank_hint"]
    end

    subgraph "Generated C Output"
        E --> I["void sym_MyFunc(GBContext* ctx) { ... }"]
        F --> J["sym_Label_01_4000:"]
        G --> K["ctx->A = gbrt_read8(ctx, 0x1234);"]
    end
```
Sources: [recompiler/src/codegen/c_emitter.cpp:101-110](), [recompiler/src/codegen/c_emitter.cpp:118-121](), [recompiler/src/codegen/c_emitter.cpp:144-148]()

---

## Hardware & Runtime Terms

### PPU (Pixel Processing Unit)
The hardware subsystem responsible for generating the video signal. It operates in four modes: H-Blank, V-Blank, OAM Scan, and Drawing.
*   **Cycle Accuracy**: Driven by `ppu_tick` which advances the PPU state machine based on CPU cycles [runtime/src/ppu.c:1-8]().
*   **CGB Support**: Includes CGB-specific palettes and VRAM banking [runtime/src/ppu.c:114-120]().

### APU (Audio Processing Unit)
The subsystem providing four sound channels (Pulse 1, Pulse 2, Wave, Noise).
*   **Frame Sequencer**: A state machine clocked by the `DIV` register that controls envelopes and sweeps [runtime/src/audio.c:197-200]().
*   **Sampling**: Generates 44.1kHz audio using a fixed-point timer for accuracy [runtime/src/audio.c:205-209]().

### Interpreter Fallback
A traditional emulator loop (`gb_interpret`) used when the recompiled code reaches an address that was not analyzed or generated.
*   **Hotspot Analysis**: The runtime tracks which addresses trigger the interpreter most frequently to help engineers improve recompiler coverage [runtime/src/gbrt.c:81-96]().
*   **Key Function**: `gbrt_find_or_allocate_interpreter_hotspot` [runtime/src/gbrt.c:98-128]().

### Differential Execution
A debug mode where the recompiled code and the interpreter run in lock-step. After every instruction, the `GBContext` of both is compared to find divergence.
*   **Key File**: `runtime/src/differential.c` [AGENTS.md:63-66]().

### Hardware to Runtime Mapping
This diagram maps Game Boy hardware components to their respective implementations in the `libgbrt` runtime.

**Hardware Subsystem Mapping**
```mermaid
graph LR
    subgraph "Game Boy Hardware"
        HW_CPU["LR35902 CPU"]
        HW_MEM["Memory Bus"]
        HW_PPU["PPU (LCD)"]
        HW_APU["APU (Sound)"]
    end

    subgraph "Runtime Code (libgbrt)"
        HW_CPU --> RT_CTX["GBContext (gbrt.h)"]
        HW_MEM --> RT_BUS["gb_read8 / gb_write8 (gbrt.c)"]
        HW_PPU --> RT_PPU["ppu_tick (ppu.c)"]
        HW_APU --> RT_APU["gb_audio_step (audio.c)"]
    end

    RT_CTX --- RT_BUS
    RT_BUS --- RT_PPU
    RT_BUS --- RT_APU
```
Sources: [runtime/src/gbrt.c:16-21](), [runtime/src/ppu.c:1-8](), [runtime/src/audio.c:47-48]()

---

## Abbreviations & Jargon

| Term | Definition | Context |
| :--- | :--- | :--- |
| **MBC** | Memory Bank Controller | Hardware on the cartridge used to swap ROM/SRAM banks (e.g., MBC1, MBC5). |
| **CGB** | Color Game Boy | Handheld model with color support and double-speed mode. |
| **DMG** | Dot Matrix Game | The original monochrome Game Boy model. |
| **HRAM** | High RAM | 127 bytes of fast RAM located at `0xFF80-0xFFFE`. |
| **OAM** | Object Attribute Memory | Memory at `0xFE00-0xFE9F` storing sprite data. |
| **RST** | Restart | One-byte call instructions to fixed vectors (e.g., `RST 28h`). Often used for jump tables [recompiler/src/analyzer.cpp:145-219](). |
| **VRAM** | Video RAM | Memory used for tiles and maps. Banked in CGB mode. |
| **WRAM** | Work RAM | General purpose RAM. Banked in CGB mode. |

Sources: [README.md:67-68](), [runtime/src/gbrt.c:16-21](), [recompiler/src/analyzer.cpp:168-192]()