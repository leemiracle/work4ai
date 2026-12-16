<!-- source: DeepWiki mcp.deepwiki.com · repo arcanite24/gb-recompiled · page 1 Overview · fetched 2026-11-16 -->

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

