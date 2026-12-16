<!-- source: DeepWiki mcp.deepwiki.com · repo M-HT/SR · page 1 Project Overview · fetched 2026-11-16 -->

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [SR-games/README.md](SR-games/README.md)
- [SR/llasm-support/llasm_cpu.h](SR/llasm-support/llasm_cpu.h)
- [SRW-games/README.md](SRW-games/README.md)
- [games/Albion/SR-Main/main.c](games/Albion/SR-Main/main.c)
- [games/Albion/release/linux/Albion.sh](games/Albion/release/linux/Albion.sh)
- [games/README.md](games/README.md)
- [games/Warcraft/SR-War/main.c](games/Warcraft/SR-War/main.c)
- [games/Warcraft/release/linux/Warcraft.sh](games/Warcraft/release/linux/Warcraft.sh)
- [games/X-Com - Terror from the Deep/SR-Xcom2/main.c](games/X-Com - Terror from the Deep/SR-Xcom2/main.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/main.c](games/X-Com - Ufo Defense/SR-Xcom1/main.c)
- [llasm/README.md](llasm/README.md)
- [llasm/komp.sh](llasm/komp.sh)
- [midi-plugins/README.md](midi-plugins/README.md)
- [pycfg/README.md](pycfg/README.md)
- [pycfg/pycfg.py](pycfg/pycfg.py)
- [scaler-plugins/README.md](scaler-plugins/README.md)

</details>



The **SR** project is a suite of tools and runtime layers designed for the [static recompilation](https://en.wikipedia.org/wiki/Binary_translation) of legacy DOS and Windows game executables. Unlike traditional emulation, this project translates original binary instructions into native code (x86, x64, ARM) or an intermediate representation (LLASM) to produce high-performance, native binaries for modern platforms including Windows, Linux, and macOS [README.md:1-4]().

## Supported Games and Platforms

The project currently supports six classic titles, spanning both DOS and Windows original platforms.

| Original Platform | Supported Games | Target Platforms |
| :--- | :--- | :--- |
| **DOS** | Albion, X-Com: UFO Defense, X-Com: Terror from the Deep, Warcraft: Orcs & Humans | Windows (x86/x64), Linux (x86/x64/arm/arm64/riscv64), macOS (x64/arm64) |
| **Windows** | Septerra Core, Battle Isle 3 | Windows (x86/x64), Linux (x86/x64/arm/arm64/riscv64), macOS (x64/arm64) |

For specific executable versions and MD5 hashes required for the recompilation process, see [Supported Games and Platforms](#1.2).

## High-Level Architecture

The project is divided into three primary layers: the **Recompiler Tools**, the **Intermediate Representation (LLASM)**, and the **Game Runtime Layer**.

### Recompilation Pipeline
The workflow begins with the original game executable and ends with a native binary.

1.  **Extraction**: `SR` or `SRW` ingests the original EXE/DLL.
2.  **Translation**: The recompiler generates assembly (`.asm`/`.s`) or intermediate (`.llasm`) files [SR-games/README.md:5-9]().
3.  **Wrapping**: These files are integrated into the `games/` directory, which provides a modern C/C++ wrapper for OS services (video, audio, input) via SDL2 [games/README.md:1-7]().
4.  **Compilation**: The final binary is built using SCons [games/README.md:9-10]().

### System Component Relationship
The following diagram illustrates how the subprojects interact to transform a legacy executable into a modern application.

**Recompilation Flow: From EXE to Native Binary**
```mermaid
graph TD
    subgraph "Input Space"
        EXE["Original Game EXE"]
        SCI["SR-games/SRW-games (.sci metadata)"]
    end

    subgraph "Recompiler Tools"
        SR_TOOL["SR (DOS)"]
        SRW_TOOL["SRW (Windows)"]
    end

    subgraph "Intermediate / Assembly Space"
        ASM["Native Assembly (.asm/.s)"]
        LLASM_FILE[".llasm files"]
        LLASM_TOOL["llasm compiler"]
    end

    subgraph "Game Runtime Layer"
        G_SRC["games/ (C/C++ Wrapper)"]
        SDL2["SDL2 / SDL_mixer"]
        PLUGINS["midi-plugins / scaler-plugins"]
    end

    EXE --> SR_TOOL
    EXE --> SRW_TOOL
    SCI --> SR_TOOL
    SCI --> SRW_TOOL

    SR_TOOL --> ASM
    SRW_TOOL --> ASM
    SR_TOOL --> LLASM_FILE
    SRW_TOOL --> LLASM_FILE

    LLASM_FILE --> LLASM_TOOL
    LLASM_TOOL --> G_SRC
    ASM --> G_SRC
    
    G_SRC --> SDL2
    G_SRC --> PLUGINS
    G_SRC --> FINAL["Native Game Binary"]
```
Sources: [README.md:24-50](), [SR-games/README.md:5-9](), [games/README.md:1-12]()

## Subproject Breakdown

### Recompiler Tools (SR & SRW)
*   **SR**: Specifically designed for DOS executables [README.md:24-27]().
*   **SRW**: Handles Windows Portable Executable (PE) files and DLLs [README.md:28-31]().
*   **SR-games / SRW-games**: Contain metadata (`.sci` files) used by the compilers to handle game-specific quirks, such as instruction replacements or global aliases [SR-games/README.md:1-3]().

### Intermediate Representation (LLASM)
The `llasm` tool converts a custom assembly-like intermediate representation into LLVM IR [README.md:32-33](). This allows the project to support architectures where direct assembly translation is not yet implemented by leveraging the LLVM backend.

### Game Runtimes & Plugins
The `games/` directory contains the logic to bridge recompiled code with modern OS APIs.
*   **Shared Runtime**: Most games share a common structure for threading (`Game_thread.h`), memory (`Game_memory.h`), and configuration (`Game_config.h`) [games/Albion/SR-Main/main.c:50-53]().
*   **Audio Plugins**: The `midi-plugins` subproject provides modular backends for music, including OPL3 emulation, MIDI via SoundFonts (BASSMIDI), and GUS patches (WildMIDI) [midi-plugins/README.md:11-18]().
*   **Scaler Plugins**: The `scaler-plugins` subproject provides visual enhancements like `hqx` and `xBRZ` for DOS games [scaler-plugins/README.md:9-14]().

**Code Entity Association: Runtime Entry Point**
```mermaid
graph LR
    subgraph "main.c (e.g., games/Albion/SR-Main/main.c)"
        M["main()"] --> GI["Game_InitThreadConcurency()"]
        M --> GDC["Game_Display_Create()"]
        M --> VFS["virtualfs_init()"]
    end

    subgraph "Platform Abstraction"
        GDC --> SDL_W["SDL_CreateWindow"]
        GDC --> SDL_R["SDL_CreateRenderer"]
    end

    subgraph "Recompiled Logic"
        M --> RECOMP["Recompiled Entry Point (Asm/LLASM)"]
    end
```
Sources: [games/Albion/SR-Main/main.c:119-129](), [games/Albion/SR-Main/main.c:182-208](), [games/Warcraft/SR-War/main.c:180-209]()

## Getting Started
To begin working with the project, you will need the original game files and a supported build environment (SCons, NASM/LLVM). 

For a step-by-step setup guide, see **[Getting Started](#1.1)**.

---

