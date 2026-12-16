# Page: Project Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SR-games/Albion/SR/bssborder.csv](SR-games/Albion/SR/bssborder.csv)
- [SR-games/Albion/SR/compact_source.py](SR-games/Albion/SR/compact_source.py)
- [SR-games/Albion/SR/compact_source_arm.py](SR-games/Albion/SR/compact_source_arm.py)
- [SR-games/README.md](SR-games/README.md)
- [SR/README.md](SR/README.md)
- [SR/SR_defs.h](SR/SR_defs.h)
- [SR/SR_loader.c](SR/SR_loader.c)
- [SR/SR_vars.h](SR/SR_vars.h)
- [SRW-games/README.md](SRW-games/README.md)
- [SRW/README.md](SRW/README.md)
- [games/Albion/SR-Main/Albion-music-xmiplayer.c](games/Albion/SR-Main/Albion-music-xmiplayer.c)
- [games/Albion/SR-Main/SConstruct](games/Albion/SR-Main/SConstruct)
- [games/Albion/smk_play/SConstruct](games/Albion/smk_play/SConstruct)
- [games/README.md](games/README.md)
- [games/Septerra Core/SR-Septerra/SConstruct](games/Septerra Core/SR-Septerra/SConstruct)
- [games/Warcraft/SR-War/SConstruct](games/Warcraft/SR-War/SConstruct)
- [games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct](games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct)
- [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct](games/X-Com - Ufo Defense/SR-Xcom1/SConstruct)
- [llasm/README.md](llasm/README.md)
- [midi-plugins/README.md](midi-plugins/README.md)
- [pycfg/README.md](pycfg/README.md)
- [pycfg/pycfg.py](pycfg/pycfg.py)
- [scaler-plugins/README.md](scaler-plugins/README.md)

</details>



This page provides a technical guide for setting up the environment, recompiling original game executables, and building the final playable binaries for the SR project. The workflow involves translating original x86 machine code into a portable assembly format (x86, x64, ARM, or LLASM) and linking it with a modern C/C++ runtime layer.

## Prerequisites

Before starting, ensure the following tools and libraries are installed on your host system:

### Build Tools
*   **SCons**: The primary build system used across all subprojects [README.md:22-50]().
*   **NASM (Netwide Assembler)**: Required for generating and compiling x86 and x64 assembler versions. 
    *   *Note*: Versions 2.15.03 through 2.15.05 contain bugs that prevent them from working with the recompiler. Use an earlier or later version [SR-games/README.md:7-8]().
*   **Python 3**: Required for running the configuration utility `pycfg` [pycfg/pycfg.py:1-2]() and various source compaction scripts [SR-games/Albion/SR/compact_source.py:1-5]().
*   **LLVM / Clang**: Required if building the `llasm` version of games to convert intermediate representation to native code [llasm/README.md:1-5]().

### Dependencies
*   **SDL2 / SDL2_mixer**: Used for the display, input, and audio abstraction layers [games/Albion/SR-Main/SConstruct:133-137]().
*   **mpg123**: Required for MP3 decoding in various game runtimes [games/Septerra Core/SR-Septerra/SConstruct:135-135]().
*   **SpeexDSP**: (Optional) Used for higher quality audio resampling [midi-plugins/README.md:7-10]().
*   **GTK+ 2.0 or 3.0**: Required for the `pycfg` configuration GUI [pycfg/pycfg.py:31-50]().

---

## Workflow Overview

The transition from an original game executable to a modern binary follows a three-stage pipeline: **Extraction/Recompilation**, **Translation**, and **Runtime Linking**.

### Data Flow: From EXE to Playable Game

The following diagram illustrates how the `SR` (DOS) and `SRW` (Windows) tools process the original binaries to produce the source files required by the game runtimes.

Title: Recompilation Pipeline
```mermaid
graph TD
    subgraph "Stage 1: Recompilation (SR/SRW)"
        A["Original EXE (DOS/Win)"] --> B["SR_loader.c / SRW_loader.c"]
        B --> C["Static Recompiler Engine"]
        D["SR-games / SRW-games Metadata"] --> C
        C --> E["Generated Assembly (.asm / .s / .llasm)"]
        C --> F["Generated Includes (.inc / .llinc)"]
    end

    subgraph "Stage 2: Translation (llasm)"
        E -- "If LLASM path" --> G["llasm tool"]
        G --> H["LLVM IR (.ll)"]
    end

    subgraph "Stage 3: Runtime Build (SCons)"
        E -- "Native Path" --> I["Linker"]
        F --> I
        H --> I
        J["Game Runtime C/C++ (games/)"] --> I
        K["Plugins (midi/scaler)"] --> I
        I --> L["Final Executable"]
    end
```
Sources: [README.md:22-50](), [SR-games/README.md:5-10](), [SRW-games/README.md:5-9]().

---

## Step 1: Obtain Original Executables

You must provide your own copies of the original game files. The recompiler requires specific versions (usually the latest patched versions or GOG releases).

| Game | Required File | MD5 Hash (Example) |
| :--- | :--- | :--- |
| **Albion** | `MAIN.EXE` (v1.38) | `c4171d5eb0ebd36b132e081f8362a075` |
| **X-Com 1** | `GEOSCAPE.EXE` (v1.4) | `33ea0819e6888f0450f9a1e5e19dc98b` |
| **Warcraft** | `WAR.EXE` (v1.21 Floppy) | `9ffecab1a27fcca3c4a0247bf791caf6` |
| **Septerra Core**| `Septerra104.exe` (v1.04) | `94daaeb19c17d9af3e2ae245219037a9` |

Sources: [SR-games/README.md:15-125](), [SRW-games/README.md:15-20]().

---

## Step 2: Run the Recompiler

1.  Navigate to the appropriate subdirectory in `SR-games` (for DOS) or `SRW-games` (for Windows).
2.  Place the recompiler binary (`SR` or `SRW`) and the original game executable in that directory.
3.  Execute the build script corresponding to your target architecture:
    *   `build-x86.sh` / `build-x64.sh`
    *   `build-arm.sh`
    *   `build-llasm.sh` (for cross-platform compatibility via LLVM)

The recompiler uses `SR_loader.c` to map the executable into memory [SR/SR_loader.c:124-245]() and generates the assembly source code.

Sources: [SR-games/README.md:5-6](), [SRW-games/README.md:5-6]().

---

## Step 3: Build the Game Binary

After generating the assembly files, they must be moved to the game's source directory and linked with the runtime.

### 1. Move Generated Files
Generated `.asm`, `.s`, `.inc`, or `.llasm` files should be moved to the target architecture folder within the `games/` subproject. For example, Albion files go to `games/Albion/SR-Main/[arch]/` [SR-games/README.md:22]().

### 2. Compile via SCons
Navigate to the game's runtime directory (e.g., `games/Albion/SR-Main/`) and run `scons`. You can specify the target device and features:

```bash
# Build for 64-bit Linux with LLASM and SpeexDSP
scons device=pc64-linux llasm=1 speexdsp=1
```

The `SConstruct` file handles platform detection, including `pc-windows`, `pc-linux`, `arm-linux`, and `arm64-darwin` [games/Albion/SR-Main/SConstruct:32-72](). It also configures specific linker flags like `-Wl,-Ttext-segment,0x10000000` to ensure the recompiled 32-bit code resides in a compatible address space on 64-bit systems [games/Albion/SR-Main/SConstruct:158-168]().

### Code Entity Mapping: Build Configuration

The following diagram maps SCons configuration variables to the logic within the build scripts.

Title: SCons Environment Mapping
```mermaid
classDiagram
    class SConsEnvironment {
        +String device
        +Bool llasm
        +Bool ptrofs
        +Int speexdsp
        +String version
    }
    class BuildLogic {
        +select_compiler()
        +set_linker_flags()
        +define_macros()
    }
    SConsEnvironment --> BuildLogic : "Configures"
    BuildLogic ..> "pc-windows" : "device"
    BuildLogic ..> "PTROFS_64BIT" : "ptrofs"
    BuildLogic ..> "USE_SPEEXDSP_RESAMPLER" : "speexdsp"
    BuildLogic ..> "-m32 / -m64" : "arch selection"
```
Sources: [games/Albion/SR-Main/SConstruct:27-48](), [games/Septerra Core/SR-Septerra/SConstruct:27-47](), [games/Warcraft/SR-War/SConstruct:27-52]().

---

## Step 4: Configuration and Running

Once the binary is built, the game requires a configuration file (e.g., `Albion.cfg`) to define display and audio settings.

1.  **Manual Editing**: Configuration files use a simple key-value format [pycfg/pycfg.py:148-190]().
2.  **pycfg Tool**: On Linux, use the `pycfg.py` utility for a GUI-based configuration experience [pycfg/pycfg.py:64-147]().
    *   Supports settings for `Display_ScaledWidth`, `Display_Fullscreen`, `Audio_Sample_Rate`, and `Midi_Plugin` [pycfg/pycfg.py:168-195]().

Sources: [pycfg/pycfg.py:148-195](), [README.md:46-47]().

---

# Page: Supported Games and Platforms

# Supported Games and Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-screenshot.c](games/Albion/SR-Main/Albion-screenshot.c)
- [games/Albion/release/linux/arm-aarch64/readme-Linux.txt](games/Albion/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Albion/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Albion/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Albion/release/linux/readme-Linux.txt](games/Albion/release/linux/readme-Linux.txt)
- [games/Albion/release/linux/riscv64/readme-Linux.txt](games/Albion/release/linux/riscv64/readme-Linux.txt)
- [games/Albion/release/linux/x64/readme-Linux.txt](games/Albion/release/linux/x64/readme-Linux.txt)
- [games/Albion/release/macos/Albion.cfg](games/Albion/release/macos/Albion.cfg)
- [games/Albion/release/macos/arm-aarch64/readme-MacOS.txt](games/Albion/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Albion/release/macos/launcher/launcher.m](games/Albion/release/macos/launcher/launcher.m)
- [games/Albion/release/macos/readme-MacOS.txt](games/Albion/release/macos/readme-MacOS.txt)
- [games/Albion/release/windows/Albion.cmd](games/Albion/release/windows/Albion.cmd)
- [games/Albion/release/windows/readme-Windows.txt](games/Albion/release/windows/readme-Windows.txt)
- [games/Battle Isle 3/release/linux/BI3.cfg](games/Battle Isle 3/release/linux/BI3.cfg)
- [games/Battle Isle 3/release/linux/BattleIsle3.sh](games/Battle Isle 3/release/linux/BattleIsle3.sh)
- [games/Battle Isle 3/release/linux/readme-Linux.txt](games/Battle Isle 3/release/linux/readme-Linux.txt)
- [games/Battle Isle 3/release/windows/BI3.cfg](games/Battle Isle 3/release/windows/BI3.cfg)
- [games/Battle Isle 3/release/windows/BattleIsle3.cmd](games/Battle Isle 3/release/windows/BattleIsle3.cmd)
- [games/Battle Isle 3/release/windows/readme-Windows.txt](games/Battle Isle 3/release/windows/readme-Windows.txt)
- [games/Septerra Core/release/linux/arm-aarch64/readme-Linux.txt](games/Septerra Core/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Septerra Core/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Septerra Core/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Septerra Core/release/linux/readme-Linux.txt](games/Septerra Core/release/linux/readme-Linux.txt)
- [games/Septerra Core/release/linux/riscv64/readme-Linux.txt](games/Septerra Core/release/linux/riscv64/readme-Linux.txt)
- [games/Septerra Core/release/linux/x64/readme-Linux.txt](games/Septerra Core/release/linux/x64/readme-Linux.txt)
- [games/Septerra Core/release/macos/Septerra.cfg](games/Septerra Core/release/macos/Septerra.cfg)
- [games/Septerra Core/release/macos/arm-aarch64/readme-MacOS.txt](games/Septerra Core/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Septerra Core/release/macos/launcher/launcher.m](games/Septerra Core/release/macos/launcher/launcher.m)
- [games/Septerra Core/release/windows/readme-Windows.txt](games/Septerra Core/release/windows/readme-Windows.txt)
- [games/Warcraft/release/linux/Warcraft.cfg](games/Warcraft/release/linux/Warcraft.cfg)
- [games/Warcraft/release/linux/arm-aarch64/readme-Linux.txt](games/Warcraft/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Warcraft/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Warcraft/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Warcraft/release/linux/readme-Linux.txt](games/Warcraft/release/linux/readme-Linux.txt)
- [games/Warcraft/release/linux/riscv64/readme-Linux.txt](games/Warcraft/release/linux/riscv64/readme-Linux.txt)
- [games/Warcraft/release/linux/x64/readme-Linux.txt](games/Warcraft/release/linux/x64/readme-Linux.txt)
- [games/Warcraft/release/macos/Warcraft.cfg](games/Warcraft/release/macos/Warcraft.cfg)
- [games/Warcraft/release/macos/arm-aarch64/readme-MacOS.txt](games/Warcraft/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Warcraft/release/macos/launcher/launcher.m](games/Warcraft/release/macos/launcher/launcher.m)
- [games/Warcraft/release/macos/readme-MacOS.txt](games/Warcraft/release/macos/readme-MacOS.txt)
- [games/Warcraft/release/windows/Warcraft.cfg](games/Warcraft/release/windows/Warcraft.cfg)
- [games/Warcraft/release/windows/Warcraft.cmd](games/Warcraft/release/windows/Warcraft.cmd)
- [games/Warcraft/release/windows/readme-Windows.txt](games/Warcraft/release/windows/readme-Windows.txt)
- [games/X-Com - Terror from the Deep/release/linux/arm-aarch64/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/arm-aarch64/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/linux/armv7-gnueabihf/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/linux/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/linux/x64/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/x64/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt](games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt)
- [games/X-Com - Ufo Defense/release/linux/arm-aarch64/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/arm-aarch64/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/linux/armv7-gnueabihf/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/linux/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/linux/x64/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/x64/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/windows/readme-Windows.txt](games/X-Com - Ufo Defense/release/windows/readme-Windows.txt)

</details>



This page catalogues the specific game versions and target hardware platforms supported by the SR (Static Recompiler) project. The project targets six classic titles, providing recompiled binaries that run natively on modern operating systems and architectures.

## Supported Games

The project requires specific versions of the original game executables to perform the static recompilation process. While GOG.com versions are generally preferred for ease of use, original retail CD or floppy versions are supported if they match the required version numbers.

### Game Version Requirements

| Game | Required Version | Source Compatibility |
| :--- | :--- | :--- |
| **Albion** | 1.38 | GOG.com / Original CD [games/Albion/release/linux/readme-Linux.txt:4-6]() |
| **X-Com: UFO Defense** | DOS Version | GOG.com / Original CD [games/X-Com - Ufo Defense/release/windows/readme-Windows.txt:4-5]() |
| **X-Com: Terror from the Deep** | DOS Version | GOG.com / Original CD [games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt:4-5]() |
| **Warcraft: Orcs & Humans** | DOS CD Version | GOG.com / Original CD [games/Warcraft/release/linux/readme-Linux.txt:4-5]() |
| **Septerra Core** | 1.04 | GOG.com / Original Windows Version [games/Septerra Core/release/linux/readme-Linux.txt:4-5]() |
| **Battle Isle 3** | Original | GOG.com / Original CD [games/Battle Isle 3/release/linux/readme-Linux.txt:4-5]() |

**Sources:**
- [games/Albion/release/linux/readme-Linux.txt:1-6]()
- [games/Septerra Core/release/linux/readme-Linux.txt:1-5]()
- [games/Warcraft/release/linux/readme-Linux.txt:1-5]()
- [games/Battle Isle 3/release/linux/readme-Linux.txt:1-5]()

---

## Target Platforms and Architectures

The SR project supports a wide array of modern desktop and mobile/handheld architectures. The recompiled games run as native processes, utilizing SDL2 for cross-platform hardware abstraction.

### Platform Support Matrix

| Operating System | Architectures | Notes |
| :--- | :--- | :--- |
| **Windows** | x86 (32-bit), x64 (64-bit) | Recompiled as `.exe` or `.cmd` wrappers [games/Albion/release/windows/readme-Windows.txt:1-2]() |
| **Linux** | x86, x64, arm (v7-hf), arm64 (aarch64), riscv64 | Supports desktop and handhelds like Pyra [games/Albion/release/linux/readme-Linux.txt:1-2]() |
| **macOS** | x64, arm64 (Apple Silicon) | Utilizes Objective-C launchers [games/Albion/release/macos/launcher/launcher.m:1-10]() |

### Technical Architecture Association
The following diagram illustrates how target platform requirements map to specific recompiler output types and runtime initialization logic.

**Architecture Mapping Diagram**
```mermaid
graph TD
    subgraph "Target Platforms"
        WIN["Windows x86/x64"]
        LINUX["Linux x86/x64/ARM/RISC-V"]
        MAC["macOS x64/ARM64"]
    end

    subgraph "Code Entities"
        SR_DEF["SR_defs.h (OUTPUT_TYPE)"]
        ASM_CALLS["SR-asm-calls.asm (Calling Convention)"]
        PTR32["ptr32.h (Pointer Abstraction)"]
        LAUNCHER["launcher.m (macOS Entry)"]
    end

    WIN -->|uses| ASM_CALLS
    LINUX -->|uses| PTR32
    MAC -->|uses| LAUNCHER
    SR_DEF -->|defines| WIN
    SR_DEF -->|defines| LINUX
```

**Sources:**
- [games/Albion/release/linux/armv7-gnueabihf/readme-Linux.txt:1-2]()
- [games/Albion/release/linux/riscv64/readme-Linux.txt:1-2]()
- [games/Albion/release/macos/launcher/launcher.m:1-20]()
- [games/Septerra Core/release/windows/readme-Windows.txt:1-2]()

---

## Game-Specific Platform Details

### Albion
Albion requires the `ALBION` subdirectory from the CD to be copied to the local disk, with the `SOURCE_PATH` updated in `SETUP.INI` [games/Albion/release/linux/readme-Linux.txt:42-51](). On Linux, it requires 32-bit `SDL2` and `SDL2_mixer` libraries [games/Albion/release/linux/readme-Linux.txt:11-12]().

### Septerra Core
Unlike the DOS-based titles, Septerra Core was originally a Windows application. The recompiled version (`SR-Septerra.exe`) emulates the Win32 API and DirectDraw using SDL2 [games/Septerra Core/release/windows/readme-Windows.txt:12](). It uses `mpg123` for audio and `quicktime2`/`ffmpeg` for video playback [games/Septerra Core/release/linux/readme-Linux.txt:39-44]().

### Battle Isle 3
Battle Isle 3 requires the original CDs to be placed in a `DATA` subdirectory [games/Battle Isle 3/release/linux/readme-Linux.txt:16-18](). On Linux, it utilizes a shell script (`BattleIsle3.sh`) to manage environment paths and launch the recompiled binary [games/Battle Isle 3/release/linux/readme-Linux.txt:20]().

### Platform to Code Entity Bridge
This diagram maps game-specific assets and runtime requirements to the implementation files in the repository.

**Game-Platform Implementation Bridge**
```mermaid
graph LR
    subgraph "Game Assets"
        ALB_CD["ALBIONCD (Albion)"]
        BI3_DATA["DATA/ (Battle Isle 3)"]
        SEP_PATCH["Unofficial Patch (Septerra)"]
    end

    subgraph "Runtime Code"
        VFS["virtualfs.c (Asset Loading)"]
        PROC_VFS["Albion-proc-vfs.h (Albion I/O)"]
        WINAPI["WinApi-ddraw.c (Septerra GFX)"]
        CFG["BI3.cfg (BI3 Config)"]
    end

    ALB_CD -.->|managed by| PROC_VFS
    BI3_DATA -.->|referenced in| CFG
    SEP_PATCH -.->|logic in| WINAPI
    VFS --- PROC_VFS
```

**Sources:**
- [games/Albion/release/linux/readme-Linux.txt:42-51]()
- [games/Septerra Core/release/linux/readme-Linux.txt:39-44]()
- [games/Battle Isle 3/release/linux/readme-Linux.txt:16-20]()
- [games/Battle Isle 3/release/linux/BI3.cfg:1-20]()
- [games/Albion/SR-Main/Albion-screenshot.c:49-50]()

---

# Page: Static Recompiler Tools (SR and SRW)

# Static Recompiler Tools (SR and SRW)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/bssborder.csv](SR-games/Albion/SR/bssborder.csv)
- [SR-games/Albion/SR/compact_source.py](SR-games/Albion/SR/compact_source.py)
- [SR-games/Albion/SR/compact_source_arm.py](SR-games/Albion/SR/compact_source_arm.py)
- [SR/README.md](SR/README.md)
- [SR/SR_basic.c](SR/SR_basic.c)
- [SR/SR_defs.h](SR/SR_defs.h)
- [SR/SR_full.c](SR/SR_full.c)
- [SR/SR_full_arm_instr.c](SR/SR_full_arm_instr.c)
- [SR/SR_full_llasm_instr.c](SR/SR_full_llasm_instr.c)
- [SR/SR_loader.c](SR/SR_loader.c)
- [SR/SR_main.c](SR/SR_main.c)
- [SR/SR_vars.h](SR/SR_vars.h)
- [SR/llasm-support/llasm.llinc](SR/llasm-support/llasm.llinc)
- [SR/llasm-support/llasm_cmps.c](SR/llasm-support/llasm_cmps.c)
- [SR/llasm-support/llasm_cmps.llinc](SR/llasm-support/llasm_cmps.llinc)
- [SR/llasm-support/llasm_float.llinc](SR/llasm-support/llasm_float.llinc)
- [SR/udis86_dep.c](SR/udis86_dep.c)
- [SRW/README.md](SRW/README.md)
- [SRW/SRW_loader.c](SRW/SRW_loader.c)
- [SRW/SR_basic.c](SRW/SR_basic.c)
- [SRW/SR_defs.h](SRW/SR_defs.h)
- [SRW/SR_full.c](SRW/SR_full.c)
- [SRW/SR_full_llasm_instr.c](SRW/SR_full_llasm_instr.c)
- [SRW/SR_main.c](SRW/SR_main.c)
- [SRW/SR_output.c](SRW/SR_output.c)
- [SRW/judy_helpers.c](SRW/judy_helpers.c)
- [SRW/judy_helpers.h](SRW/judy_helpers.h)
- [SRW/udis86_dep.c](SRW/udis86_dep.c)
- [llasm/llasm.d](llasm/llasm.d)

</details>



The core of the recompilation pipeline consists of two primary tools: **SR** and **SRW**. These tools are responsible for ingesting original 16/32-bit x86 executables, disassembling the machine code, and emitting high-level assembly or C-compatible source code for modern architectures.

## Overview and Shared Architecture

While SR and SRW target different executable formats, they share a significant amount of logic and a common internal data representation. Both tools utilize a section-based architecture where the executable is divided into code and data segments, which are then processed to track cross-references and instruction dependencies.

### Common Components
- **Disassembly Engine**: Both tools use the `udis86` library to decode x86 instructions. SR typically uses version 1.6, while SRW uses 1.7.2.
- **Dependency Tracking**: The `udis86_dep.c` module is used by both tools to track CPU flag dependencies (e.g., which instructions affect the Carry or Zero flags), allowing the recompiler to omit unnecessary flag updates in the generated code [SR/udis86_dep.c:1-30]().
- **Output Types**: The tools support multiple output backends defined in `SR_defs.h`, including x86, x64, ARM, and LLASM [SR/SR_defs.h:41-48]().
- **Internal Database**: Both tools use Judy arrays (via `judy_helpers.c`) to efficiently manage lists of fixups, labels, and entry points across large address spaces [SRW/judy_helpers.c:1-25]().

### The Translation Pipeline
```mermaid
graph TD
    subgraph "Input Space (Original Binaries)"
        DOS_EXE["DOS Executable (.EXE/.LE)"]
        WIN_EXE["Windows PE (.EXE)"]
    end

    subgraph "Code Entity Space (Recompiler Tools)"
        SR["SR Tool (SR_main.c)"]
        SRW["SRW Tool (SRW_main.c)"]
        LOADER["SR_loader.c / SRW_loader.c"]
        UDIS["udis86 Disassembler"]
        DEP["udis86_dep.c (Flag Tracking)"]
    end

    subgraph "Intermediate / Output Space"
        LLASM_IR["LLASM (.llasm)"]
        ASM_OUT["Native ASM (.s / .asm)"]
    end

    DOS_EXE --> LOADER
    WIN_EXE --> LOADER
    LOADER --> SR
    LOADER --> SRW
    SR --> UDIS
    SRW --> UDIS
    UDIS --> DEP
    DEP --> LLASM_IR
    DEP --> ASM_OUT
```
**Sources:** [SR/SR_main.c:261-280](), [SRW/SRW_loader.c:1-45](), [SR/SR_defs.h:41-48](), [SR/udis86_dep.c:1-30]()

---

## SR: DOS Executable Recompiler
The `SR` tool is designed for DOS-era executables, specifically supporting the **Linear Executable (LE)** format often used by DOS extenders like DOS/4GW.

- **Loading**: It uses `SR_loader.c` to map the LE header and segments into memory [SR/SR_loader.c:46-93]().
- **Disassembly**: It performs an initial pass to identify code regions and data offsets [SR/SR_basic.c:36-77]().
- **Instruction Replacement**: SR supports a robust patching system via `.sci` files (e.g., `instruction_replacements.sci`) to handle self-modifying code or hardware-specific calls [SR/SR_full.c:90-117]().

For details, see [SR: DOS Executable Recompiler](#2.1).

**Sources:** [SR/SR_loader.c:46-93](), [SR/SR_basic.c:36-77](), [SR/SR_full.c:90-117]()

---

## SRW: Windows Executable Recompiler
The `SRW` tool targets 32-bit Windows **Portable Executable (PE)** files.

- **PE Handling**: It parses the `_IMAGE_NT_HEADERS` and handles complex Windows-specific structures like the Import Address Table (IAT) and Export Table [SRW/SRW_loader.c:114-144]().
- **Relocations**: Unlike DOS executables, SRW must strictly manage base relocations to ensure pointers are correctly translated to the new host address space [SRW/SR_basic.c:136-155]().
- **LLASM Integration**: SRW is heavily optimized for generating LLASM output to facilitate 64-bit compatibility [SRW/SR_full_llasm_instr.c:35-81]().

For details, see [SRW: Windows Executable Recompiler](#2.2).

**Sources:** [SRW/SRW_loader.c:114-144](), [SRW/SR_basic.c:136-155](), [SRW/SR_full_llasm_instr.c:35-81]()

---

## LLASM: Low-Level Assembly Intermediate Representation
LLASM is a custom intermediate representation (IR) used as a bridge between the x86 disassembler and LLVM.

- **Architecture**: It defines a virtual CPU state with registers like `eax`, `ecx`, and `eflags` [llasm/llasm.d:157-158]().
- **Instructions**: The IR includes primitives for memory access (`load`, `store`), arithmetic, and control flow (`tcall` for tail calls) [llasm/llasm.d:160-203]().
- **Compilation**: The `llasm.d` tool (written in D) translates `.llasm` files into LLVM bitcode, allowing the game logic to be optimized by the LLVM compiler [llasm/llasm.d:1-32]().

For details, see [LLASM: Low-Level Assembly Intermediate Representation](#2.3).

### LLASM Data Structures
| Structure | Description | File Pointer |
| :--- | :--- | :--- |
| `RegisterState` | Tracks whether a register is Read, Written, or Empty. | [llasm/llasm.d:117]() |
| `proc_struct` | Represents a recompiled procedure with its IR lines. | [llasm/llasm.d:65-70]() |
| `dataseg_struct` | Manages global data segments and labels. | [llasm/llasm.d:109-114]() |

**Sources:** [llasm/llasm.d:65-70](), [llasm/llasm.d:117](), [llasm/llasm.d:157-203]()

---

## SR64-Loader: Legacy 64-bit Loader
The `SR64-loader` is a specialized utility used in earlier versions of the project to run 32-bit recompiled binaries on 64-bit Linux systems by forcing the process into the lower 4GB of address space.

- **Memory Mapping**: It manually maps ELF segments and sets up a 32-bit compatible stack.
- **Current Status**: Most modern builds now use `PTROFS_64BIT` mode in LLASM, making this loader largely obsolete.

For details, see [SR64-Loader: Legacy 64-bit Loader](#2.4).

---

## Recompiler Tool Logic Flow

The following diagram illustrates the internal function flow within the recompiler tools during the disassembly and output phase.

```mermaid
graph LR
    subgraph "Code Entity Space"
        MAIN["SR_main.c: main()"]
        INIT["SR_basic.c: SR_initial_disassembly()"]
        DIS["SR_full.c: SR_disassemble_offset_init_output()"]
        OUT["SR_output.c: SR_write_output_line()"]
        LL_OUT["SR_full_llasm_instr.c: x862llreg()"]
    end

    MAIN --> INIT
    INIT --> DIS
    DIS --> OUT
    OUT --> LL_OUT
```

**Sources:** [SR/SR_main.c:261-280](), [SR/SR_basic.c:36-77](), [SR/SR_full.c:40-86](), [SRW/SR_output.c:62-166](), [SRW/SR_full_llasm_instr.c:144-152]()

---

# Page: SR: DOS Executable Recompiler

# SR: DOS Executable Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/bssborder.csv](SR-games/Albion/SR/bssborder.csv)
- [SR-games/Albion/SR/compact_source.py](SR-games/Albion/SR/compact_source.py)
- [SR-games/Albion/SR/compact_source_arm.py](SR-games/Albion/SR/compact_source_arm.py)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [SR/README.md](SR/README.md)
- [SR/SR_defs.h](SR/SR_defs.h)
- [SR/SR_full_arm.c](SR/SR_full_arm.c)
- [SR/SR_full_dos.c](SR/SR_full_dos.c)
- [SR/SR_full_llasm.c](SR/SR_full_llasm.c)
- [SR/SR_full_llasm_instr_helper.h](SR/SR_full_llasm_instr_helper.h)
- [SR/SR_full_win32.c](SR/SR_full_win32.c)
- [SR/SR_full_x64_instr.c](SR/SR_full_x64_instr.c)
- [SR/SR_loader.c](SR/SR_loader.c)
- [SR/SR_output.c](SR/SR_output.c)
- [SR/SR_source_code_information.c](SR/SR_source_code_information.c)
- [SR/SR_vars.h](SR/SR_vars.h)
- [SR/udis86_dep.h](SR/udis86_dep.h)
- [SR/x64-support/asm_unwind.inc](SR/x64-support/asm_unwind.inc)
- [SRW/README.md](SRW/README.md)
- [SRW/SR_full_dos.c](SRW/SR_full_dos.c)
- [SRW/SR_full_llasm.c](SRW/SR_full_llasm.c)
- [SRW/SR_full_llasm_instr_helper.h](SRW/SR_full_llasm_instr_helper.h)
- [SRW/SR_full_win32.c](SRW/SR_full_win32.c)
- [SRW/SR_full_x64_instr.c](SRW/SR_full_x64_instr.c)
- [SRW/SR_source_code_information.c](SRW/SR_source_code_information.c)
- [SRW/udis86_dep.h](SRW/udis86_dep.h)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)

</details>



The **SR** tool is a static recompiler designed to translate 32-bit DOS x86 executables into native source code for modern architectures (x86, x64, ARM) or a custom Intermediate Representation (LLASM). It facilitates the porting of legacy games by converting binary logic into a maintainable assembly or IR format that can be linked with a modern C-based runtime layer.

### Core Architecture and Data Flow

SR operates by loading a DOS executable, parsing its internal structure (specifically Linear Executable/LE format), and using the `udis86` library to disassemble instructions. The process is guided by metadata files (`.sci`) that provide context not present in the raw binary.

#### Recompilation Pipeline Diagram
This diagram shows how the SR tool transforms a DOS EXE into target-specific source code.

```mermaid
graph TD
    subgraph "Input Space"
        EXE["DOS Executable (.EXE)"]
        SCI["SR-Games Metadata (.sci)"]
    end

    subgraph "SR Recompiler (Code Entity Space)"
        LOADER["SR_loader.c"]
        UDIS["udis86 (v1.6)"]
        DEP["udis86_dep.c"]
        CORE["SR_full_dos.c"]
        OUTPUT["SR_output.c"]
    end

    subgraph "Output Space"
        X86["x86 Assembly"]
        ARM["ARM Assembly"]
        X64["x64 Assembly"]
        LLASM["LLASM IR"]
    end

    EXE --> LOADER
    SCI --> LOADER
    LOADER --> CORE
    CORE --> UDIS
    UDIS --> DEP
    DEP --> CORE
    CORE --> OUTPUT
    OUTPUT --> X86
    OUTPUT --> ARM
    OUTPUT --> X64
    OUTPUT --> LLASM
```
**Sources:** `[SR/SR_loader.c:1-200]()`, `[SR/SR_full_dos.c:1-100]()`, `[SR/SR_output.c:1-150]()`.

---

### Executable Ingestion (SR_loader.c)

The ingestion process begins in `SR_loader.c`, which handles the mapping of the DOS executable into memory. It specifically targets the **LE (Linear Executable)** format commonly used by DOS extenders like DOS/4GW.

- **LE Header Parsing:** The tool defines a `LEHeader` struct to extract entry points (`EIP`), stack pointers (`ESP`), and object table offsets `[SR/SR_loader.c:46-93]()`.
- **Memory Mapping:** The function `load_file` uses `MapViewOfFile` on Windows or `mmap` on POSIX systems to map the binary for analysis `[SR/SR_loader.c:124-202]()`.
- **Object Table:** It iterates through the `ObjectTableEntry` to identify code and data sections, setting up the internal `section` array used during disassembly `[SR/SR_loader.c:95-102]()`.

**Sources:** `[SR/SR_loader.c:46-102]()`, `[SR/SR_loader.c:124-202]()`.

---

### Disassembly and Dependency Tracking

SR utilizes `udis86` (version 1.6) for instruction decoding. Unlike a standard disassembler, SR must track CPU flag dependencies to ensure the recompiled code behaves identically to the original x86 logic.

- **Flag Tracking:** `udis86_dep.c` is used to determine which instructions modify or depend on specific EFLAGS (Carry, Zero, Sign, etc.). This is critical for architectures like ARM where flag handling differs significantly from x86.
- **Fixup Handling:** `SR_disassemble_convert_fixup` translates binary relocations into symbolic labels. It handles different fixup types including `FT_SEGMENT`, `FT_16BITOFS`, and `FT_NORMAL` `[SR/SR_full_dos.c:124-144]()`.
- **Label Generation:** The tool automatically generates labels (e.g., `loc_12345`) for jump targets and data references using `SR_get_label` `[SR/SR_full_dos.c:116-118]()`.

**Sources:** `[SR/SR_full_dos.c:124-215]()`, `[SR/udis86_dep.h:1-30]()`.

---

### SR-Games Input Format (.sci)

Because static analysis cannot always resolve indirect jumps or distinguish code from data perfectly, SR relies on "Source Code Information" (`.sci`) files provided in the `SR-games/` directory.

| File Type | Purpose | Example |
| :--- | :--- | :--- |
| `instruction_replacements.sci` | Replaces specific binary sequences with custom code. Used for VESA calls, self-modifying code, and fixing NULL pointer dereferences. | `loc_113c3,5,@mov edx, 10000h` `[SR-games/Albion/SR/arm/instruction_replacements.sci:1]()` |
| `external_procedures.sci` | Maps internal EXE offsets to external C functions (e.g., `printf`, `fopen`). | `SR_printf`, `SR_fopen` `[SR-games/Albion/SR/x86/extern.inc:100-216]()` |
| `global_aliases.sci` | Defines human-readable names for global variables and functions. | `Game_ScreenWindow`, `Game_VSyncTick` `[SR-games/Albion/SR/x86/extern.inc:55-58]()` |
| `displaced_labels.sci` | Manages labels that must be moved due to code alignment or patching. | Used in `SR_source_code_information.c`. |

**Sources:** `[SR-games/Albion/SR/arm/instruction_replacements.sci:1-50]()`, `[SR-games/Albion/SR/x86/extern.inc:55-238]()`.

---

### Output Generation (SR_output.c)

The `OUTPUT_TYPE` selection in `SR_defs.h` determines the final format. SR supports several emitters:

1.  **x86/x64 Assembly:** Generates NASM-compatible assembly. For x64, it implements a "register-shadowing" approach where x86 registers are mapped to x64 registers `[SR/SR_full_x64_instr.c:35-50]()`.
2.  **ARM Assembly:** Emits GAS-compatible ARM assembly, often including shims for the carry bit (which is inverted in x86 `SBB` vs ARM `SBC`).
3.  **LLASM:** A custom low-level assembly format that is later processed into LLVM IR.

#### Data vs Code Emission
The `SR_write_output_line` function handles the actual writing to disk. It checks if an item has a label, handles alignment (e.g., `align 4`), and writes the instruction string or raw bytes (`db`/`.byte`) `[SR/SR_output.c:86-188]()`.

#### Symbol Aliasing
Global aliases defined in `.sci` files are emitted as global symbols. For example, if a game address is aliased to `Game_stdout`, the output will use that name instead of a raw address `[SR/SR_output.c:115-139]()`.

**Sources:** `[SR/SR_output.c:86-188]()`, `[SR/SR_full_x64_instr.c:35-135]()`, `[SR/SR_defs.h:1-50]()`.

---

### Implementation Mapping: Metadata to Code
This diagram associates specific metadata concepts found in `.sci` files with the C structures and functions that process them in the SR tool.

```mermaid
graph LR
    subgraph "Metadata Entity (.sci)"
        REPL["Instruction Replacement"]
        EXTP["External Procedure"]
        ALIAS["Global Alias"]
    end

    subgraph "Code Entity (SR Tool)"
        PROC_REPL["SR_disassemble_convert_fixup()"]
        STRUCT_EXTRN["extrn_data struct"]
        STRUCT_ALIAS["alias_data struct"]
        FUNC_OUT["SR_write_output_alias_global()"]
    end

    REPL -- "processed by" --> PROC_REPL
    EXTP -- "stored in" --> STRUCT_EXTRN
    ALIAS -- "stored in" --> STRUCT_ALIAS
    STRUCT_ALIAS -- "emitted by" --> FUNC_OUT
```
**Sources:** `[SR/SR_full_dos.c:124-150]()`, `[SR/SR_output.c:37-52]()`, `[SR/SR_vars.h:1-100]()`.

---

# Page: SRW: Windows Executable Recompiler

# SRW: Windows Executable Recompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR/SR_basic.c](SR/SR_basic.c)
- [SR/SR_full.c](SR/SR_full.c)
- [SR/SR_full_arm_instr.c](SR/SR_full_arm_instr.c)
- [SR/SR_full_llasm_instr.c](SR/SR_full_llasm_instr.c)
- [SR/SR_main.c](SR/SR_main.c)
- [SR/llasm-support/llasm.llinc](SR/llasm-support/llasm.llinc)
- [SR/llasm-support/llasm_cmps.c](SR/llasm-support/llasm_cmps.c)
- [SR/llasm-support/llasm_cmps.llinc](SR/llasm-support/llasm_cmps.llinc)
- [SR/llasm-support/llasm_float.llinc](SR/llasm-support/llasm_float.llinc)
- [SR/udis86-1.6/configure](SR/udis86-1.6/configure)
- [SR/udis86-1.6/libudis86/decode.c](SR/udis86-1.6/libudis86/decode.c)
- [SR/udis86-1.6/udcli/udcli.c](SR/udis86-1.6/udcli/udcli.c)
- [SR/udis86_dep.c](SR/udis86_dep.c)
- [SRW-games/Septerra Core/SRW/build-x64.sh](SRW-games/Septerra Core/SRW/build-x64.sh)
- [SRW-games/Septerra Core/SRW/x64/asm_call.inc](SRW-games/Septerra Core/SRW/x64/asm_call.inc)
- [SRW-games/Septerra Core/SRW/x64/asm_fs_mem.inc](SRW-games/Septerra Core/SRW/x64/asm_fs_mem.inc)
- [SRW-games/Septerra Core/SRW/x64/asm_pushx.inc](SRW-games/Septerra Core/SRW/x64/asm_pushx.inc)
- [SRW-games/Septerra Core/SRW/x64/asm_unwind.inc](SRW-games/Septerra Core/SRW/x64/asm_unwind.inc)
- [SRW-games/Septerra Core/SRW/x64/displaced_labels.sci](SRW-games/Septerra Core/SRW/x64/displaced_labels.sci)
- [SRW-games/Septerra Core/SRW/x64/extern.inc](SRW-games/Septerra Core/SRW/x64/extern.inc)
- [SRW-games/Septerra Core/SRW/x64/external_procedures.sci](SRW-games/Septerra Core/SRW/x64/external_procedures.sci)
- [SRW-games/Septerra Core/SRW/x64/fixup_interpret_as_code.sci](SRW-games/Septerra Core/SRW/x64/fixup_interpret_as_code.sci)
- [SRW-games/Septerra Core/SRW/x64/global_aliases.sci](SRW-games/Septerra Core/SRW/x64/global_aliases.sci)
- [SRW/SRW_loader.c](SRW/SRW_loader.c)
- [SRW/SR_basic.c](SRW/SR_basic.c)
- [SRW/SR_defs.h](SRW/SR_defs.h)
- [SRW/SR_full.c](SRW/SR_full.c)
- [SRW/SR_full_llasm_instr.c](SRW/SR_full_llasm_instr.c)
- [SRW/SR_main.c](SRW/SR_main.c)
- [SRW/SR_output.c](SRW/SR_output.c)
- [SRW/judy_helpers.c](SRW/judy_helpers.c)
- [SRW/judy_helpers.h](SRW/judy_helpers.h)
- [SRW/udis86-1.7.2/libudis86/decode.c](SRW/udis86-1.7.2/libudis86/decode.c)
- [SRW/udis86-1.7.2/libudis86/udint.h](SRW/udis86-1.7.2/libudis86/udint.h)
- [SRW/udis86-1.7.2/udcli/udcli.c](SRW/udis86-1.7.2/udcli/udcli.c)
- [SRW/udis86_dep.c](SRW/udis86_dep.c)
- [llasm/llasm.d](llasm/llasm.d)

</details>



The **SRW** (Static Recompiler for Windows) tool is a specialized version of the recompiler designed to translate 32-bit Windows Portable Executable (PE) files into native assembly (x86, x64) or [LLASM IR](llasm-ir). While it shares a core architecture with the DOS-focused SR tool, it features a unique loading pipeline, support for PE-specific structures like Import Tables and Relocations, and utilizes a newer version of the `udis86` disassembly engine.

### Core Architecture and Loading Pipeline

The recompiler begins by loading the PE file into memory using `SRW_loader.c`. Unlike the DOS loader, this must account for the complex structure of Windows binaries, including multiple sections, entry points, and dynamic linking information.

#### PE Loading and Section Management
The loader maps the PE file into an internal representation of sections (`section` array) and handles the various headers defined in `SRW_loader.c`:
*   **Headers**: It parses `_IMAGE_FILE_HEADER` [SRW/SRW_loader.c:49-57](), `_IMAGE_OPTIONAL_HEADER` [SRW/SRW_loader.c:64-111](), and `_IMAGE_SECTION_HEADER` [SRW/SRW_loader.c:120-131]().
*   **Virtual Mapping**: It calculates the virtual addresses and sizes for each section, distinguishing between `VirtualSize` and `SizeOfRawData` [SRW/SRW_loader.c:122-124]().
*   **Import Tables**: It iterates through the `_IMAGE_IMPORT_DESCRIPTOR` [SRW/SRW_loader.c:138-144]() to identify external dependencies, which are later used to generate the `extern` and `import` directives in the output [SRW/SR_output.c:169-177]().

#### Data Flow: PE to Recompiled Source
The following diagram illustrates the flow from the raw PE binary to the generated output.

**Title: SRW Recompilation Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        PE["PE Executable (.exe)"]
        SRW_GAMES["SRW-Games Configs (.sci)"]
    end

    subgraph "SRW Core (Code Entity Space)"
        LOADER["SRW_loader.c"]
        UDIS["udis86 1.7.2 (decode.c)"]
        DEP["udis86_dep.c (Flag Tracking)"]
        VAR["SR_vars.h (Global State)"]
    end

    subgraph "Reconstruction"
        RELOC["Relocation Handling"]
        FIXUP["SR_apply_fixup_data_offset"]
    end

    subgraph "Output Emitters"
        OUT_LLASM["SR_full_llasm_instr.c"]
        OUT_X64["SR_full_x64_instr.c"]
        OUT_GEN["SR_output.c"]
    end

    PE --> LOADER
    LOADER --> VAR
    VAR --> UDIS
    UDIS --> DEP
    DEP --> FIXUP
    SRW_GAMES --> FIXUP
    FIXUP --> OUT_GEN
    OUT_GEN --> OUT_LLASM
    OUT_GEN --> OUT_X64
```
Sources: [SRW/SRW_loader.c:49-160](), [SRW/SR_main.c:42-47](), [SRW/SR_output.c:62-166](), [SRW/SR_basic.c:157-237]()

### Instruction Translation and Output

SRW uses `udis86` version 1.7.2 for disassembly. The translation logic is contained in "full" instruction files that map x86 opcodes to the target architecture.

#### LLASM Output Generation
When the output type is set to `OUT_LLASM`, the tool uses `SR_full_llasm_instr.c`. This file defines a mapping of x86 registers to LLASM virtual registers [SRW/SR_full_llasm_instr.c:37-81]():
*   **General Purpose**: `eax`, `ecx`, `edx`, `ebx`, `esp`, `ebp`, `esi`, `edi`.
*   **Internal Helpers**: `tmpadr` (for complex addressing) and `tmp0`-`tmp7` for intermediate calculations.
*   **State**: `eflags` and FPU stack pointers (`st_top`).

#### Fixups and Relocations
A critical part of the recompiler is handling addresses that must be adjusted. `SR_apply_fixup_data_offset` in `SR_basic.c` is responsible for:
1.  Identifying if a target address is a code label, an external procedure, or data [SRW/SR_basic.c:191-211]().
2.  Generating the appropriate label name (e.g., `loc_XXXXXX`) [SRW/SR_basic.c:79-82]().
3.  Handling `FT_IMAGEBASE` fixups, which are specific to Windows PE files [SRW/SR_basic.c:142-153]().

### Differences from SR (DOS)

| Feature | SR (DOS) | SRW (Windows) |
| :--- | :--- | :--- |
| **Loader** | `SR_loader.c` (MZ/LE/LX support) | `SRW_loader.c` (PE support) |
| **Disassembler** | udis86 1.6 | udis86 1.7.2 |
| **Fixup Types** | `FT_NORMAL`, `FT_SELFREL` | Adds `FT_IMAGEBASE` [SRW/SR_basic.c:142]() |
| **External Calls** | DOS Interrupts / Entry points | PE Import Tables [SRW/SRW_loader.c:138]() |
| **Output Logic** | `SR/SR_output.c` | `SRW/SR_output.c` (supports `.global` and `export`) |

Sources: [SRW/SRW_loader.c:1-160](), [SR/SR_main.c:256-260](), [SRW/SR_main.c:260-263](), [SRW/SR_basic.c:142-155]()

### SRW-Games Input Format

The behavior of SRW is heavily influenced by external configuration files provided in the `SRW-games` directory. These files allow for manual intervention in the automated recompilation process.

*   **`external_procedures.sci`**: Defines functions that exist outside the recompiled binary (e.g., Win32 API calls).
*   **`instruction_replacements.sci`**: Used by `SR_disassemble_replace_instructions` to replace problematic code sequences (like anti-debug checks or timing loops) with custom assembly or NOPs [SRW/SR_full.c:91-117]().
*   **`global_aliases.sci`**: Maps internal offsets to human-readable global names, handled via `SR_write_output_alias_global` [SRW/SR_output.c:44-59]().
*   **`fixup_interpret_as_code.sci`**: Forces the recompiler to treat specific data regions as executable code, triggering `section_entry_list_Insert` [SRW/SR_basic.c:100]().

**Title: Configuration and Fixup Logic**
```mermaid
graph LR
    subgraph "Input Files"
        EXT_PROC["external_procedures.sci"]
        INS_REPL["instruction_replacements.sci"]
        GLB_ALIAS["global_aliases.sci"]
    end

    subgraph "SRW Logic (Code Entity Space)"
        SR_MAIN["SR_main.c"]
        SR_BASIC["SR_basic.c"]
        SR_OUTPUT["SR_output.c"]
        
        FIND_EXTRN["section_extrn_list_FindEntryEqual"]
        FIND_REPL["section_replace_list_FindEntryEqualOrLower"]
        WRITE_ALIAS["SR_write_output_alias_global"]
    end

    EXT_PROC --> FIND_EXTRN
    INS_REPL --> FIND_REPL
    GLB_ALIAS --> WRITE_ALIAS
    
    FIND_EXTRN --> SR_BASIC
    FIND_REPL --> SR_BASIC
    WRITE_ALIAS --> SR_OUTPUT
```
Sources: [SRW/SR_output.c:44-137](), [SRW/SR_basic.c:85-134](), [SRW/SR_full.c:91-117]()

### Implementation Details

#### Alignment and NOP Removal
SRW includes logic to clean up the generated code. `SR_remove_nops` [SRW/SR_full.c:120-134]() is called during the disassembly phase to strip original x86 padding instructions (`0x90` or `0xCC`) when they appear between functions or data regions [SRW/SR_full.c:161](). It also ensures that the first instruction of a new code region is properly aligned (typically to 4 bytes) using `OT_INSTRUCTION` type markers [SRW/SR_full.c:143-152]().

#### Register State and Temporary Storage
During complex instruction translation (e.g., `idiv` or string operations), SRW utilizes temporary registers defined in the `ll_regs` enum [SRW/SR_full_llasm_instr.c:60-81](). These are mapped to the target architecture's scratch registers to ensure that the original x86 register state remains consistent between instruction boundaries.

Sources: [SRW/SR_full.c:120-218](), [SRW/SR_full_llasm_instr.c:37-81]()

---

# Page: LLASM: Low-Level Assembly Intermediate Representation

# LLASM: Low-Level Assembly Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [SR/SR_full_arm_instr.c](SR/SR_full_arm_instr.c)
- [SR/SR_full_llasm_instr.c](SR/SR_full_llasm_instr.c)
- [SR/llasm-support/llasm.llinc](SR/llasm-support/llasm.llinc)
- [SR/llasm-support/llasm_cmps.c](SR/llasm-support/llasm_cmps.c)
- [SR/llasm-support/llasm_cmps.llinc](SR/llasm-support/llasm_cmps.llinc)
- [SR/llasm-support/llasm_divide.llinc](SR/llasm-support/llasm_divide.llinc)
- [SR/llasm-support/llasm_float.c](SR/llasm-support/llasm_float.c)
- [SR/llasm-support/llasm_float.llinc](SR/llasm-support/llasm_float.llinc)
- [SR/llasm-support/llasm_movs.c](SR/llasm-support/llasm_movs.c)
- [SR/llasm-support/llasm_scas.c](SR/llasm-support/llasm_scas.c)
- [SR/llasm-support/llasm_stos.c](SR/llasm-support/llasm_stos.c)
- [SR/udis86_dep.c](SR/udis86_dep.c)
- [SRW/SRW_loader.c](SRW/SRW_loader.c)
- [SRW/SR_full_llasm_instr.c](SRW/SR_full_llasm_instr.c)
- [SRW/udis86_dep.c](SRW/udis86_dep.c)
- [games/Albion/SR-Main/llasm/llasm_divide.llinc](games/Albion/SR-Main/llasm/llasm_divide.llinc)
- [games/Battle Isle 3/SR-BI3/SConstruct](games/Battle Isle 3/SR-BI3/SConstruct)
- [games/Battle Isle 3/SR-BI3/llasm/llasm_divide.llinc](games/Battle Isle 3/SR-BI3/llasm/llasm_divide.llinc)
- [games/Battle Isle 3/SR-BI3/llasm/llasm_float.c](games/Battle Isle 3/SR-BI3/llasm/llasm_float.c)
- [games/Septerra Core/SR-Septerra/llasm/CLIB-asm.llasm](games/Septerra Core/SR-Septerra/llasm/CLIB-asm.llasm)
- [games/Septerra Core/SR-Septerra/llasm/llasm_divide.llinc](games/Septerra Core/SR-Septerra/llasm/llasm_divide.llinc)
- [games/Septerra Core/SR-Septerra/llasm/llasm_float.c](games/Septerra Core/SR-Septerra/llasm/llasm_float.c)
- [games/Septerra Core/SR-Septerra/llasm/llasm_float.llinc](games/Septerra Core/SR-Septerra/llasm/llasm_float.llinc)
- [games/Septerra Core/SR-Septerra/llasm/llasm_movs.c](games/Septerra Core/SR-Septerra/llasm/llasm_movs.c)
- [games/Septerra Core/SR-Septerra/llasm/llasm_scas.c](games/Septerra Core/SR-Septerra/llasm/llasm_scas.c)
- [games/Septerra Core/SR-Septerra/llasm/llasm_stos.c](games/Septerra Core/SR-Septerra/llasm/llasm_stos.c)
- [games/Septerra Core/SR-Septerra/x86/CLIB-asm-x86.c](games/Septerra Core/SR-Septerra/x86/CLIB-asm-x86.c)
- [games/Warcraft/SR-War/llasm/llasm_divide.llinc](games/Warcraft/SR-War/llasm/llasm_divide.llinc)
- [games/X-Com - Terror from the Deep/SR-Xcom2/llasm/llasm_float.c](games/X-Com - Terror from the Deep/SR-Xcom2/llasm/llasm_float.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/llasm/llasm_float.c](games/X-Com - Ufo Defense/SR-Xcom1/llasm/llasm_float.c)
- [llasm/llasm.d](llasm/llasm.d)

</details>



LLASM is a custom low-level intermediate representation (IR) designed to bridge the gap between disassembled x86 machine code and LLVM IR. It provides a platform-independent assembly-like language that captures x86 semantics while being easily consumable by the `llasm` compiler tool to generate optimized LLVM bitcode.

### LLASM Translation Pipeline

The translation process begins with the static recompiler tools (SR or SRW), which emit `.llasm` files. These files are then processed by the `llasm` compiler (written in D) to produce LLVM IR.

"Natural Language to Code Entity Space: LLASM Compilation"
```mermaid
graph TD
    subgraph "Source Input"
        A[".llasm File"] --> B["llasm.d"]
    end

    subgraph "llasm.d Logic"
        B --> C["proc_struct"]
        B --> D["dataseg_struct"]
        B --> E["RegisterState Tracking"]
        C --> F["Instruction Translation"]
    end

    subgraph "Output Generation"
        F --> G["LLVM IR (.ll)"]
        G --> H["Clang/LLVM Linker"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
```
Sources: `llasm/llasm.d:33-117`(), `SR/SR_full_llasm_instr.c:35-81`()

## Instruction Set and Syntax

LLASM utilizes a simplified instruction set that maps closely to common x86 operations but uses a three-operand format where appropriate for easier SSA (Static Single Assignment) conversion.

### Core Instructions
*   **Data Movement:** `mov`, `load`, `store`. LLASM supports specific width loads like `load8s` (sign-extended 8-bit) and `load8z` (zero-extended 8-bit) [llasm/llasm.d:170-174]().
*   **Arithmetic:** `add`, `sub`, `mul`, `imul`, `umul`.
*   **Logic/Shifts:** `shl`, `lshr`, `ashr`, `and`, `or`, `xor`.
*   **Bit Manipulation:** `ext8s`, `ext16s` (sign extensions), `ins8ll` through `ins8hh` (byte insertion into registers) [llasm/llasm.d:178-184]().
*   **Control Flow:** 
    *   `tcall`: Tail call to a register or procedure address [llasm/llasm.d:185]().
    *   `ctcallz` / `ctcallnz`: Conditional tail calls based on zero flag [llasm/llasm.d:186-187]().
    *   `ifz` / `ifnz` / `endif`: Block-level conditional logic [llasm/llasm.d:198-200]().

### Register State Tracking
The compiler tracks the state of virtual x86 registers using the `RegisterState` enum: `Empty`, `Read`, and `Write` [llasm/llasm.d:117](). This allows the compiler to optimize register usage and determine when to spill or reload values from the global `CPU` state structure.

Sources: `llasm/llasm.d:157-203`()

## Memory and Pointers

### PTROFS_64BIT Mode
LLASM supports a specific mode for 64-bit architectures where pointers are handled via an offset from a base address. The `ptrofs` register (part of `registers64_base_list`) is used to maintain 32-bit compatibility on 64-bit host systems [llasm/llasm.d:158-160](). When `pointer_size_64` is enabled, the compiler generates address calculations that incorporate this offset [llasm/llasm.d:121]().

### Data Segments
Data is organized into segments defined by `datasegment` and `endd` keywords. The `dataseg_struct` tracks constants, uninitialized data, and labels within these segments [llasm/llasm.d:109-114]().

Sources: `llasm/llasm.d:96-114`(), `llasm/llasm.d:158-160`()

## FPU Emulation via llasm_float

Since standard LLVM IR floating point operations do not perfectly match x87 FPU behavior (especially regarding the 80-bit stack and status words), LLASM uses a dedicated emulation layer.

### Implementation Details
FPU instructions in LLASM (e.g., `FADD_FLOAT`, `FLD_ST`) are implemented as macros in `llasm_float.llinc` [SR/llasm-support/llasm_float.llinc:143-332](). these macros call C functions defined in `llasm_float.c` that manipulate a virtual `st` register stack [SR/llasm-support/llasm_float.c:118-154]().

"FPU Data Flow"
```mermaid
graph LR
    subgraph "LLASM Source"
        A["FADD_FLOAT"]
    end
    
    subgraph "llasm_float.llinc"
        A --> B["call x87_fadd_float"]
    end
    
    subgraph "llasm_float.c"
        B --> C["ST0 += num.f"]
        C --> D["CLEAR_X87_FLAGS"]
    end
    
    subgraph "CPU State"
        C -.-> E["cpu->_st"]
        D -.-> F["cpu->_st_sw_cond"]
    end
```

Sources: `SR/llasm-support/llasm_float.c:163-207`(), `SR/llasm-support/llasm_float.llinc:25-110`()

## Intrinsics and Helper Functions

LLASM provides specialized intrinsics for complex x86 operations that are inefficient to represent in pure IR.

### String Operations
The recompiler uses C-backed helpers for x86 string instructions to maintain performance and correctness:
*   `llasm_cmps`: Compares memory areas [SR/llasm-support/llasm_cmps.c]().
*   `llasm_movs`: Copies memory [SR/llasm-support/llasm_movs.c]().
*   `llasm_stos`: Fills memory with a value [SR/llasm-support/llasm_stos.c]().
*   `llasm_scas`: Scans memory for a value [SR/llasm-support/llasm_scas.c]().

### Division Helpers
The `llasm_divide.llinc` file provides macros for 64-bit integer division (`DIV_64_ZE`, `IDIV_64_SE`), which handle the specific x86 `EDX:EAX` register pair requirements and potential division-by-zero exceptions [llasm/llasm.d:204-207]().

Sources: `llasm/llasm.d:204-207`(), `SR/llasm-support/llasm_cmps.llinc:1-20`()

## Compiler Tool: llasm.d
The `llasm.d` source file contains the core logic for parsing `.llasm` files and emitting LLVM IR. Key internal structures include:
*   `proc_struct`: Stores procedure metadata, including whether it is external, public, or global [llasm/llasm.d:65-70]().
*   `instruction_struct`: Defines the mapping of LLASM mnemonics to their parameter types and inlining behavior [llasm/llasm.d:72-79]().
*   `macro_struct`: Handles LLASM-level macro expansion before IR generation [llasm/llasm.d:45-50]().

Sources: `llasm/llasm.d:45-80`()

---

# Page: SR64-Loader: Legacy 64-bit Loader

# SR64-Loader: Legacy 64-bit Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR64-loader/SR64-loader.c](SR64-loader/SR64-loader.c)
- [SR64-loader/komp-arm64.sh](SR64-loader/komp-arm64.sh)
- [SR64-loader/komp-x64.sh](SR64-loader/komp-x64.sh)
- [SR64-loader/start-arm64.S](SR64-loader/start-arm64.S)
- [SR64-loader/start-x64.S](SR64-loader/start-x64.S)
- [SR64-loader/syscall-arm64.c](SR64-loader/syscall-arm64.c)
- [SR64-loader/syscall-x64.c](SR64-loader/syscall-x64.c)
- [SR64-loader/syscall64.h](SR64-loader/syscall64.h)

</details>



The **SR64-loader** is a specialized utility designed to execute older 64-bit binaries generated by the SR recompiler on Linux systems. Its primary function is to solve address space constraints where a 64-bit process needs to reside within the lower 2GB of memory to maintain compatibility with 32-bit pointers used by recompiled game logic [SR64-loader/SR64-loader.c:35-37]().

In current builds of the SR project, this component is generally considered **legacy** and is no longer required for standard operation, as modern build flags and linker scripts handle address space constraints more natively.

## Purpose and Operational Logic

The loader functions as a minimal "static" execution environment. It does not link against standard libraries (using `-nostdlib`) and implements its own system call wrappers to avoid dependencies on a host `libc` that might be mapped into conflicting memory regions [SR64-loader/komp-x64.sh:2]().

### Address Space Management
The loader enforces a constrained memory layout to ensure that all program segments are mapped below the 2GB boundary (`MEM_2GB`) [SR64-loader/SR64-loader.c:36](). This is critical for recompiled code that expects 32-bit absolute addresses to remain valid in a 64-bit environment.

### Data Flow: Loading Process
The execution flow of the loader follows these stages:
1.  **Entry**: The OS executes the loader via `_start` [SR64-loader/start-x64.S:28]().
2.  **Stack Inspection**: The loader parses the initial stack to retrieve `argc`, `argv`, `envp`, and the ELF Auxiliary Vector (`auxv`) [SR64-loader/SR64-loader.c:246-261]().
3.  **ELF Parsing**: It opens the target binary, reads the ELF header, and iterates through program headers (`Phdr`) [SR64-loader/SR64-loader.c:514-533]().
4.  **Mapping**: It uses `mmap` to load `PT_LOAD` segments into their specified virtual addresses [SR64-loader/SR64-loader.c:543-556]().
5.  **Stack Setup**: A new 32-bit compatible stack is allocated and populated with the original arguments and environment [SR64-loader/SR64-loader.c:39,788-825]().
6.  **Jump**: The loader transfers control to the target's entry point using `_start3` [SR64-loader/start-x64.S:39-48]().

### Loader Execution Flow
The following diagram illustrates the transition from the host OS environment to the target recompiled binary.

**Diagram: SR64-Loader Execution Lifecycle**
```mermaid
graph TD
    subgraph "OS Initialization"
        START["_start (Assembly)"] --> START2["_start2 (C)"]
    end

    subgraph "Loading Logic (SR64-loader.c)"
        START2 --> READ_STACK["read_stack()"]
        READ_STACK --> OPEN_ELF["sys_openat(target_bin)"]
        OPEN_ELF --> MAP_SEGMENTS["Map PT_LOAD Segments"]
        MAP_SEGMENTS --> SETUP_STACK["setup_stack32()"]
    end

    subgraph "Execution Transfer"
        SETUP_STACK --> START3["_start3 (Assembly)"]
        START3 --> TARGET["Target program_entry"]
    end

    style START fill:none,stroke-width:2px
    style TARGET fill:none,stroke-width:2px
```
**Sources:** [SR64-loader/start-x64.S:23-48](), [SR64-loader/SR64-loader.c:234-261](), [SR64-loader/SR64-loader.c:788-825]()

---

## Implementation Details

### System Call Wrappers
Because the loader is built with `-nostdlib`, it defines raw assembly wrappers for essential Linux system calls. These are implemented for both x64 and ARM64 architectures.

| Function | Syscall Equivalent | Purpose |
| :--- | :--- | :--- |
| `sys_mmap` | `SYS_mmap` | Mapping ELF segments and stack [SR64-loader/SR64-loader.c:170]() |
| `sys_openat` | `SYS_openat` | Opening the target binary [SR64-loader/SR64-loader.c:140]() |
| `sys_prctl` | `SYS_prctl` | Setting process properties [SR64-loader/SR64-loader.c:185]() |
| `sys_exit` | `SYS_exit_group` | Terminating on error [SR64-loader/SR64-loader.c:135]() |

**Sources:** [SR64-loader/syscall-x64.c:33-150](), [SR64-loader/syscall-arm64.c:33-150]()

### Huge Page Management
The loader includes logic to detect and utilize huge pages if supported by the kernel. It reads `/proc/meminfo` and `/sys/kernel/mm/hugepages` to determine available page sizes [SR64-loader/SR64-loader.c:264-338](). This was historically used to optimize memory access patterns for the recompiled game's heap.

### 32-bit Stack Emulation
To maintain compatibility with game logic that might perform stack-relative addressing assuming 32-bit offsets, the loader allocates a dedicated stack in the lower memory region.

**Diagram: Stack and Memory Mapping Entities**
```mermaid
classDiagram
    class SR64_Loader {
        +uint64_t* stack32
        +void* program_entry
        +read_stack()
        +setup_stack32()
    }
    class ELF_Headers {
        +Elf64_Ehdr header
        +Elf64_Phdr* pheaders
    }
    class Syscall_Interface {
        +syscall3(SYS_mmap)
        +syscall3(SYS_openat)
    }

    SR64_Loader ..> ELF_Headers : parses
    SR64_Loader ..> Syscall_Interface : invokes
    SR64_Loader --> stack32 : allocates below 2GB
```
**Sources:** [SR64-loader/SR64-loader.c:44-57](), [SR64-loader/SR64-loader.c:514-533](), [SR64-loader/syscall64.h:25-50]()

---

## Architecture Support

The loader provides platform-specific entry points and syscall implementations for two primary 64-bit architectures:

### x86_64 (x64)
- **Entry Point**: `_start` in `start-x64.S` [SR64-loader/start-x64.S:28]().
- **Syscall Mechanism**: Uses the `syscall` instruction, passing parameters in `rdi`, `rsi`, `rdx`, `r10`, `r8`, and `r9` [SR64-loader/syscall-x64.c:30-31]().

### ARM64 (AArch64)
- **Entry Point**: `_start` in `start-arm64.S` [SR64-loader/start-arm64.S:28]().
- **Syscall Mechanism**: Uses the `svc #0` instruction, passing parameters in `x0` through `x5` and the syscall number in `w8` [SR64-loader/syscall-arm64.c:30-31]().

## Build Configuration
The loader is compiled using shell scripts that invoke `gcc` with specific flags to ensure the resulting binary is a position-independent executable (PIE) without standard library dependencies.

*   **Flags**: `-fPIE -pie -nostdlib -fno-stack-protector -Wl,-z,noexecstack` [SR64-loader/komp-x64.sh:2]().
*   **Output**: Produces a standalone `SR64-loader` binary.

**Sources:** [SR64-loader/komp-x64.sh:1-3](), [SR64-loader/komp-arm64.sh:1-3]()

---

# Page: Game Runtime Layer

# Game Runtime Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-proc-events.c](games/Albion/SR-Main/Albion-proc-events.c)
- [games/Albion/SR-Main/Game_config.c](games/Albion/SR-Main/Game_config.c)
- [games/Albion/SR-Main/Game_thread.c](games/Albion/SR-Main/Game_thread.c)
- [games/Albion/SR-Main/Game_vars.h](games/Albion/SR-Main/Game_vars.h)
- [games/Albion/SR-Main/llasm/Game-asm.c](games/Albion/SR-Main/llasm/Game-asm.c)
- [games/Albion/SR-Main/main.c](games/Albion/SR-Main/main.c)
- [games/Albion/release/linux/Albion.cfg](games/Albion/release/linux/Albion.cfg)
- [games/Albion/release/windows/Albion.cfg](games/Albion/release/windows/Albion.cfg)
- [games/Warcraft/SR-War/Game_config.c](games/Warcraft/SR-War/Game_config.c)
- [games/Warcraft/SR-War/Game_defs.h](games/Warcraft/SR-War/Game_defs.h)
- [games/Warcraft/SR-War/Game_thread.c](games/Warcraft/SR-War/Game_thread.c)
- [games/Warcraft/SR-War/Game_vars.h](games/Warcraft/SR-War/Game_vars.h)
- [games/Warcraft/SR-War/Warcraft-int.c](games/Warcraft/SR-War/Warcraft-int.c)
- [games/Warcraft/SR-War/Warcraft-proc-events.c](games/Warcraft/SR-War/Warcraft-proc-events.c)
- [games/Warcraft/SR-War/display/pc.c](games/Warcraft/SR-War/display/pc.c)
- [games/Warcraft/SR-War/input/pc.c](games/Warcraft/SR-War/input/pc.c)
- [games/Warcraft/SR-War/main.c](games/Warcraft/SR-War/main.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc-events.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc-events.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/main.c](games/X-Com - Terror from the Deep/SR-Xcom2/main.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc-events.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc-events.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/main.c](games/X-Com - Ufo Defense/SR-Xcom1/main.c)

</details>



The **Game Runtime Layer** consists of C/C++ wrapper code located in the `games/` directory. This layer provides a modern host environment for the recompiled game logic, bridging the gap between the static recompiler output and modern operating systems. It handles the main execution loop, platform-specific abstractions (via SDL2), memory management, and high-level subsystems like audio, video, and file I/O.

### Shared Runtime Architecture

While each game has a unique engine, they share a common architectural pattern to handle the transition from a single-threaded DOS/Win32 environment to a multi-threaded modern environment.

*   **Threading Model**: Most runtimes utilize a multi-threaded approach to separate game logic from time-sensitive tasks. Typically, this includes a `MainThread` for recompiled code, a `TimerThread` for periodic interrupts, and a `FlipThread` (or `DisplayThread`) for screen presentation [games/Albion/SR-Main/Game_thread.c]().
*   **Event Loop**: The runtime uses an SDL2 event loop to process input and system messages. It uses custom **Event Codes** (e.g., `EC_DISPLAY_FLIP_START`, `EC_PROGRAM_QUIT`) to communicate between threads [games/Albion/SR-Main/Albion-proc-events.c:79-84]().
*   **Memory Management**: Recompiled games often require a specific memory layout. The runtime manages this via `x86_malloc` and maintains internal tables for DOS-style memory allocation [games/Albion/SR-Main/Game_vars.h:59]().
*   **Virtual File System (VFS)**: A custom VFS layer [virtualfs.c]() maps original game file paths to modern case-sensitive or redirected paths on the host system.

For details, see [Shared Runtime Architecture](#3.1).

### System Overview Diagram

The following diagram illustrates how the C-based runtime wraps the recompiled assembly code and interfaces with host libraries.

```mermaid
graph TD
    subgraph "Host OS (Linux/Windows/macOS)"
        SDL2["SDL2 Library"]
        AudioPlugin["MIDI/Audio Plugins"]
        ScalerPlugin["Scaler Plugins (hqx/xBRZ)"]
    end

    subgraph "Game Runtime Layer (C/C++ Wrapper)"
        MainLoop["main.c (Entry Point)"]
        Config["Game_ReadConfig()"]
        VFS["virtualfs.c"]
        Input["Game_ProcessKEvents()"]
        Display["Game_FlipScreen()"]
        
        subgraph "Thread Management"
            T1["MainThread (Game Logic)"]
            T2["TimerThread (Interrupts)"]
            T3["FlipThread (Rendering)"]
        end
    end

    subgraph "Recompiled Code (Generated)"
        ASM["Recompiled x86/ARM/LLVM"]
        Vars["Game_vars.h (Shared State)"]
    end

    MainLoop --> Config
    MainLoop --> T1
    T1 --> ASM
    ASM <--> Vars
    Vars <--> Display
    Display --> ScalerPlugin
    Display --> SDL2
    Input --> SDL2
    ASM --> VFS
    ASM --> AudioPlugin
```
**Sources:** [games/Albion/SR-Main/main.c:182-208](), [games/Albion/SR-Main/Game_thread.c](), [games/Albion/SR-Main/Game_vars.h:55-120]()

### Supported Game Runtimes

The project provides specific runtimes for several classic titles, each addressing unique engine requirements.

#### [Albion Runtime](#3.2)
Emulates the **BBOPM** software renderer and provides a high-resolution "Enhanced 3D Engine" overlay. It handles complex memory management for the original game's `BBBASMEM` and `BBDOS` systems and includes a custom Smacker video player [games/Albion/SR-Main/main.c:43-55]().

#### [X-Com (UFO Defense and Terror from the Deep) Runtime](#3.3)
Supports both *UFO Defense* and *Terror from the Deep*. It features a multi-executable architecture to switch between **Geoscape**, **Tactical**, and **Intro** modules [games/X-Com - Ufo Defense/SR-Xcom1/main.c:184-203](). It also includes a `gmcat2mid` converter for MT-32 music support.

#### [Warcraft: Orcs & Humans Runtime](#3.4)
Provides compatibility for various versions (Floppy, CD, GOG). It emulates the **Miles Sound System (AIL)** and implements a triple-buffered texture pipeline to ensure smooth rendering on modern displays [games/Warcraft/SR-War/main.c:43-57]().

#### [Septerra Core Runtime](#3.5)
Unlike the DOS titles, this runtime emulates a subset of the **Win32 API** (DirectDraw, DirectSound, Kernel32) to support the recompiled Windows executable. It includes a wrapper for the **QuickTime Media Layer (QTML)** used for cutscenes.

#### [Battle Isle 3 Runtime](#3.6)
Wraps three distinct executables (`ms_figtr`, `sdi_1r`, `wc_figtr`) and emulates the Blue Byte (**BB**) library suite, including `BBAVI` for video and `SDImidi` for music.

### Runtime Configuration

All runtimes utilize a unified configuration system. Settings are read from a `.cfg` file (e.g., `Albion.cfg`) during initialization [games/Albion/SR-Main/Game_config.c:52-74]().

| Category | Key Examples | Purpose |
| :--- | :--- | :--- |
| **Display** | `Display_Fullscreen`, `Display_Scaling` | Controls window mode and filtering [games/Albion/release/windows/Albion.cfg:52-57](). |
| **Audio** | `Audio_MIDI_Subsystem`, `Audio_Sample_Rate` | Selects audio backends and quality [games/Albion/release/windows/Albion.cfg:22-28](). |
| **Input** | `Input_GameController`, `Keys_WSAD` | Configures controller support and key remapping [games/Albion/release/windows/Albion.cfg:95-105](). |
| **Subsystem** | `Display_AdvancedScaler` | Selects plugins like `hqx` or `xbrz` [games/Albion/release/windows/Albion.cfg:58](). |

### Input Subsystem Mapping

The runtime maps modern SDL2 events to the internal state expected by the recompiled x86 code.

```mermaid
graph LR
    subgraph "SDL2 Event Space"
        SDLK["SDL_KEYDOWN (SDLK_w)"]
        SDLM["SDL_MOUSEBUTTONDOWN"]
        SDLC["SDL_CONTROLLERAXISMOTION"]
    end

    subgraph "Runtime Logic (input/pc.c)"
        Proc["Game_ProcessKEvents()"]
        Map["scancode_table"]
        Emu["EmulateKey()"]
    end

    subgraph "Game Logic Space"
        X86_IF["X86_InterruptFlag"]
        KQueue["Game_EventKQueue"]
        MTable["Game_MouseTable"]
    end

    SDLK --> Proc
    Proc --> Map
    Map --> KQueue
    SDLM --> Emu
    Emu --> KQueue
    SDLC --> Proc
    KQueue --> X86_IF
```
**Sources:** [games/Albion/SR-Main/Albion-proc-events.c:34-114](), [games/Warcraft/SR-War/input/pc.c:63-74](), [games/Albion/SR-Main/Game_vars.h:58-69]()

**Sources:**
- Entry point and display init: [games/Albion/SR-Main/main.c:1-208]()
- Global state variables: [games/Albion/SR-Main/Game_vars.h:51-135]()
- Configuration parsing: [games/Albion/SR-Main/Game_config.c:52-108]()
- Input event processing: [games/Albion/SR-Main/Albion-proc-events.c:34-156]()
- X-Com window management: [games/X-Com - Ufo Defense/SR-Xcom1/main.c:184-203]()
- Controller emulation: [games/Warcraft/SR-War/input/pc.c:160-228]()

---

# Page: Shared Runtime Architecture

# Shared Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-proc-events.c](games/Albion/SR-Main/Albion-proc-events.c)
- [games/Albion/SR-Main/Albion-proc-vfs.c](games/Albion/SR-Main/Albion-proc-vfs.c)
- [games/Albion/SR-Main/Albion-proc.c](games/Albion/SR-Main/Albion-proc.c)
- [games/Albion/SR-Main/Albion-proc.h](games/Albion/SR-Main/Albion-proc.h)
- [games/Albion/SR-Main/Albion-timer.c](games/Albion/SR-Main/Albion-timer.c)
- [games/Albion/SR-Main/Game_defs.h](games/Albion/SR-Main/Game_defs.h)
- [games/Albion/SR-Main/Game_misc.c](games/Albion/SR-Main/Game_misc.c)
- [games/Albion/SR-Main/Game_misc.h](games/Albion/SR-Main/Game_misc.h)
- [games/Albion/SR-Main/Game_thread.c](games/Albion/SR-Main/Game_thread.c)
- [games/Albion/SR-Main/audio/SConscript](games/Albion/SR-Main/audio/SConscript)
- [games/Albion/SR-Main/display/SConscript](games/Albion/SR-Main/display/SConscript)
- [games/Albion/SR-Main/display/overlay.h](games/Albion/SR-Main/display/overlay.h)
- [games/Albion/SR-Main/display/pc.c](games/Albion/SR-Main/display/pc.c)
- [games/Albion/SR-Main/input/SConscript](games/Albion/SR-Main/input/SConscript)
- [games/Albion/SR-Main/input/pc.c](games/Albion/SR-Main/input/pc.c)
- [games/Albion/SR-Main/input/pyra.c](games/Albion/SR-Main/input/pyra.c)
- [games/Albion/SR-Main/llasm/Game-asm.c](games/Albion/SR-Main/llasm/Game-asm.c)
- [games/Albion/SR-Main/llasm/SR-asm-calls.llasm](games/Albion/SR-Main/llasm/SR-asm-calls.llasm)
- [games/Albion/SR-Main/main.c](games/Albion/SR-Main/main.c)
- [games/Albion/SR-Main/virtualfs.c](games/Albion/SR-Main/virtualfs.c)
- [games/Warcraft/SR-War/Game_defs.h](games/Warcraft/SR-War/Game_defs.h)
- [games/Warcraft/SR-War/Game_thread.c](games/Warcraft/SR-War/Game_thread.c)
- [games/Warcraft/SR-War/Warcraft-int.c](games/Warcraft/SR-War/Warcraft-int.c)
- [games/Warcraft/SR-War/Warcraft-proc-events.c](games/Warcraft/SR-War/Warcraft-proc-events.c)
- [games/Warcraft/SR-War/Warcraft-proc-vfs.c](games/Warcraft/SR-War/Warcraft-proc-vfs.c)
- [games/Warcraft/SR-War/Warcraft-timer.c](games/Warcraft/SR-War/Warcraft-timer.c)
- [games/Warcraft/SR-War/audio/SConscript](games/Warcraft/SR-War/audio/SConscript)
- [games/Warcraft/SR-War/display/SConscript](games/Warcraft/SR-War/display/SConscript)
- [games/Warcraft/SR-War/display/pc.c](games/Warcraft/SR-War/display/pc.c)
- [games/Warcraft/SR-War/input/SConscript](games/Warcraft/SR-War/input/SConscript)
- [games/Warcraft/SR-War/input/pc.c](games/Warcraft/SR-War/input/pc.c)
- [games/Warcraft/SR-War/input/pyra.c](games/Warcraft/SR-War/input/pyra.c)
- [games/Warcraft/SR-War/main.c](games/Warcraft/SR-War/main.c)
- [games/Warcraft/SR-War/virtualfs.c](games/Warcraft/SR-War/virtualfs.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_thread.c](games/X-Com - Terror from the Deep/SR-Xcom2/Game_thread.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc-events.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc-events.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-proc.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-timer.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-timer.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/main.c](games/X-Com - Terror from the Deep/SR-Xcom2/main.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_thread.c](games/X-Com - Ufo Defense/SR-Xcom1/Game_thread.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc-events.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc-events.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-proc.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-timer.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-timer.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/main.c](games/X-Com - Ufo Defense/SR-Xcom1/main.c)

</details>



The Shared Runtime Architecture provides a standardized host environment for recompiled game logic. It abstracts platform-specific concerns (threading, I/O, events) into a common set of patterns used across all supported games, ensuring that the statically recompiled x86 code can interact with modern operating systems via SDL2.

## Multi-Threaded Architecture

All runtimes utilize a multi-threaded design to separate game logic from time-sensitive tasks and display updates. This prevents the original game's synchronous loops from blocking modern system requirements like event processing or audio mixing.

### Key Threads

*   **MainThread**: Executes the recompiled game logic. It is started from the `main()` function and runs the primary game loop [games/Albion/SR-Main/main.c:663-670]().
*   **TimerThread**: Emulates the DOS timer interrupt (usually IRQ 0). It increments a global `Game_TimerTick` and executes registered timer callbacks at fixed intervals [games/Albion/SR-Main/Albion-timer.c:134-150]().
*   **FlipThread (Display Thread)**: Manages the `Game_FrameBuffer` pipeline. It handles scaling, palette application, and calling `SDL_RenderPresent` to push frames to the GPU [games/Albion/SR-Main/main.c:380-400]().

### Thread Synchronization and Data Flow

The runtime uses semaphores and mutexes to coordinate between the recompiled logic and the host system.

Title: Thread Interaction and Event Loop
```mermaid
graph TD
    subgraph "Main Thread (Game Logic)"
        "Main_Loop"["Main Loop"]
        "Game_ProcessEvents"["Game_ProcessEvents()"]
        "Game_FlipScreen"["Game_FlipScreen()"]
    end

    subgraph "Timer Thread"
        "Timer_Loop"["Timer_Loop()"]
        "Game_TimerTick"["Game_TimerTick++"]
    end

    subgraph "Display Thread (SDL2)"
        "SDL_WaitEvent"["SDL_WaitEvent()"]
        "EC_DISPLAY_FLIP_START"["EC_DISPLAY_FLIP_START"]
        "Display_Flip"["Display_Flip()"]
    end

    "Main_Loop" --> "Game_ProcessEvents"
    "Game_ProcessEvents" -- "SDL_PushEvent" --> "SDL_WaitEvent"
    "Game_FlipScreen" -- "SDL_PushEvent" --> "EC_DISPLAY_FLIP_START"
    "EC_DISPLAY_FLIP_START" --> "Display_Flip"
    "Timer_Loop" -- "Sleep/Wait" --> "Game_TimerTick"
    "Game_TimerTick" -- "Interrupt Emulation" --> "Main_Loop"
```
**Sources:** [games/Albion/SR-Main/main.c:663-700](), [games/Albion/SR-Main/Albion-timer.c:134-150](), [games/Albion/SR-Main/Game_thread.c:45-60]()

## SDL2 Event Loop and Event Codes

The runtime maps modern SDL2 events to internal game states using a custom event loop and specific **Event Codes (EC)**.

| Event Code | Description | Implementation |
| :--- | :--- | :--- |
| `EC_DISPLAY_FLIP_START` | Signals the display thread to begin a frame update. | [games/Albion/SR-Main/main.c:209-213]() |
| `EC_PROGRAM_QUIT` | Triggers a clean shutdown of all threads and SDL2. | [games/Albion/SR-Main/main.c:540-545]() |
| `EC_DELAY` | Used to synchronize timing when emulating game delays. | [games/Warcraft/SR-War/input/pc.c:81-84]() |
| `EC_INPUT_MOUSE_BUTTON` | Injected event for emulated controller/joystick input. | [games/Warcraft/SR-War/input/pc.c:92-96]() |

**Sources:** [games/Albion/SR-Main/main.c:500-600](), [games/Warcraft/SR-War/input/pc.c:76-100]()

## Memory Management (x86_malloc)

To maintain 32-bit pointer compatibility on 64-bit host systems, the runtime uses a custom allocator wrapper.

*   **`x86_malloc(size_t size)`**: Allocates memory that is guaranteed to be accessible within a 32-bit address space if the `PTROFS_64BIT` mode is not active [games/Albion/SR-Main/Game_memory.c:45-60]().
*   **`Game_FopenList`**: A global list that tracks all open file handles allocated via `x86_malloc` to ensure they are cleaned up on exit [games/Albion/SR-Main/Albion-proc-vfs.c:208-216]().

**Sources:** [games/Albion/SR-Main/Game_memory.c:45-80](), [games/Albion/SR-Main/Albion-proc-vfs.c:193-217]()

## Virtual File System (virtualfs.c)

The VFS layer maps DOS-style paths (e.g., `C:\DATA\MAP.DAT`) to host filesystem paths, handling case-insensitivity and directory separators.

*   **`vfs_get_real_name`**: The core function that translates a game-requested path into a physical path on the host disk [games/Albion/SR-Main/Albion-proc-vfs.c:177-182]().
*   **`Game_fopen` / `Game_unlink`**: Wrappers around standard C library calls that invoke the VFS before performing I/O [games/Albion/SR-Main/Albion-proc-vfs.c:165-221]().
*   **`file_pattern_match`**: Implements wildcard matching (asterisks and question marks) for DOS `findfirst`/`findnext` emulation [games/Albion/SR-Main/Albion-proc-vfs.c:49-97]().

**Sources:** [games/Albion/SR-Main/virtualfs.c:10-200](), [games/Albion/SR-Main/Albion-proc-vfs.c:49-250]()

## Game_FrameBuffer Pipeline

The video pipeline handles the transformation from the game's internal 8-bit indexed buffer to the host's 32-bit RGBA display.

Title: FrameBuffer Pipeline Data Flow
```mermaid
graph LR
    "Game_FrameBuffer"["Game_FrameBuffer (8-bit)"]
    "Palette"["Game_PaletteAlpha (32-bit)"]
    "Scaler"["Scaler Plugin (hqx/xBRZ)"]
    "SDL_Texture"["SDL_Texture (32-bit)"]
    "SDL_Renderer"["SDL_Renderer"]

    "Game_FrameBuffer" -- "Indexed Lookup" --> "Palette"
    "Palette" -- "Pixel Data" --> "Scaler"
    "Scaler" -- "Upscaled Data" --> "SDL_Texture"
    "SDL_Texture" -- "SDL_RenderCopy" --> "SDL_Renderer"
```

*   **`Flip_360x240x8_to_360x240x32_advanced`**: Converts the 8-bit indexed pixels to 32-bit BGRA/RGBA using the current `Game_PaletteAlpha` [games/Albion/SR-Main/display/pc.c:46-77]().
*   **Scaler Integration**: If enabled, the `Scaler_Scale` function is called between the palette application and the texture update [games/Albion/SR-Main/main.c:450-460]().
*   **`Game_VideoAspect`**: Variables used to maintain the correct aspect ratio (e.g., 4:3) when rendering to wide-screen monitors [games/Albion/SR-Main/main.c:175-180]().

**Sources:** [games/Albion/SR-Main/display/pc.c:38-128](), [games/Albion/SR-Main/main.c:146-180](), [games/Albion/SR-Main/main.c:430-480]()

## Virtual Keyboard and Input Subsystem

The input subsystem bridges physical hardware (Keyboard, Mouse, Gamepad) to the game's expected input registers.

*   **Virtual Keyboard (`Game_virtualkeyboard.c`)**: Provides an on-screen keyboard for touch-based devices (like the Pandora or Pyra) [games/Albion/SR-Main/Game_virtualkeyboard.c:50-100]().
*   **Input Mapping**: Functions like `Game_ProcessKEvents` translate SDL scancodes to DOS BIOS scancodes using `scancode_table` [games/Albion/SR-Main/Albion-proc-events.c:40-60]().
*   **Controller Emulation**: Maps joystick axes and buttons to keyboard presses (e.g., mapping a D-pad to WASD) via `EmulateKey` [games/Warcraft/SR-War/input/pc.c:63-74]().

**Sources:** [games/Albion/SR-Main/Albion-proc-events.c:34-115](), [games/Warcraft/SR-War/input/pc.c:63-160]()

---

# Page: Albion Runtime

# Albion Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/global_aliases.sci](SR-games/Albion/SR/arm/global_aliases.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/global_aliases.sci](SR-games/Albion/SR/x86/global_aliases.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [games/Albion/SR-Main/Albion-3dengine.c](games/Albion/SR-Main/Albion-3dengine.c)
- [games/Albion/SR-Main/Albion-BBBASMEM.c](games/Albion/SR-Main/Albion-BBBASMEM.c)
- [games/Albion/SR-Main/Albion-BBBASMEM.h](games/Albion/SR-Main/Albion-BBBASMEM.h)
- [games/Albion/SR-Main/Albion-BBDOS.c](games/Albion/SR-Main/Albion-BBDOS.c)
- [games/Albion/SR-Main/Albion-BBDOS.h](games/Albion/SR-Main/Albion-BBDOS.h)
- [games/Albion/SR-Main/Albion-BBERROR.c](games/Albion/SR-Main/Albion-BBERROR.c)
- [games/Albion/SR-Main/Albion-BBERROR.h](games/Albion/SR-Main/Albion-BBERROR.h)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/Albion-music-xmiplayer.h](games/Albion/SR-Main/Albion-music-xmiplayer.h)
- [games/Albion/SR-Main/Albion-music.c](games/Albion/SR-Main/Albion-music.c)
- [games/Albion/SR-Main/Albion-proc-float.c](games/Albion/SR-Main/Albion-proc-float.c)
- [games/Albion/SR-Main/Albion-screenshot.c](games/Albion/SR-Main/Albion-screenshot.c)
- [games/Albion/SR-Main/Albion-smk.c](games/Albion/SR-Main/Albion-smk.c)
- [games/Albion/SR-Main/arm/Albion-3dengineprocs.s](games/Albion/SR-Main/arm/Albion-3dengineprocs.s)
- [games/Albion/SR-Main/arm/Game-asm.s](games/Albion/SR-Main/arm/Game-asm.s)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/ptr32.h](games/Albion/SR-Main/ptr32.h)
- [games/Albion/SR-Main/smack.c](games/Albion/SR-Main/smack.c)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)
- [games/Albion/SR-Main/xmi2mid.c](games/Albion/SR-Main/xmi2mid.c)
- [games/Albion/SR-Main/xmi2mid.h](games/Albion/SR-Main/xmi2mid.h)
- [games/Albion/release/linux/arm-aarch64/readme-Linux.txt](games/Albion/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Albion/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Albion/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Albion/release/linux/readme-Linux.txt](games/Albion/release/linux/readme-Linux.txt)
- [games/Albion/release/linux/riscv64/readme-Linux.txt](games/Albion/release/linux/riscv64/readme-Linux.txt)
- [games/Albion/release/linux/x64/readme-Linux.txt](games/Albion/release/linux/x64/readme-Linux.txt)
- [games/Albion/release/macos/Albion.cfg](games/Albion/release/macos/Albion.cfg)
- [games/Albion/release/macos/arm-aarch64/readme-MacOS.txt](games/Albion/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Albion/release/macos/launcher/launcher.m](games/Albion/release/macos/launcher/launcher.m)
- [games/Albion/release/macos/readme-MacOS.txt](games/Albion/release/macos/readme-MacOS.txt)
- [games/Albion/release/windows/Albion.cmd](games/Albion/release/windows/Albion.cmd)
- [games/Albion/release/windows/readme-Windows.txt](games/Albion/release/windows/readme-Windows.txt)
- [games/Septerra Core/SR-Septerra/Game-DataFiles.c](games/Septerra Core/SR-Septerra/Game-DataFiles.c)
- [games/Septerra Core/SR-Septerra/Game-Registry.c](games/Septerra Core/SR-Septerra/Game-Registry.c)
- [games/Septerra Core/SR-Septerra/QTML.h](games/Septerra Core/SR-Septerra/QTML.h)
- [games/Septerra Core/SR-Septerra/WinApi-kernel32.c](games/Septerra Core/SR-Septerra/WinApi-kernel32.c)
- [games/Septerra Core/SR-Septerra/WinApi-user32.h](games/Septerra Core/SR-Septerra/WinApi-user32.h)
- [games/Septerra Core/SR-Septerra/ptr32.h](games/Septerra Core/SR-Septerra/ptr32.h)
- [games/Warcraft/SR-War/arm/Game-asm.s](games/Warcraft/SR-War/arm/Game-asm.s)
- [games/X-Com - Terror from the Deep/SR-Xcom2/gmcat2mid.c](games/X-Com - Terror from the Deep/SR-Xcom2/gmcat2mid.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/gmcat2mid.c](games/X-Com - Ufo Defense/SR-Xcom1/gmcat2mid.c)

</details>



The Albion runtime provides a specialized environment for the statically recompiled Albion engine. It emulates the original Blue Byte (BB) library suite, including software rendering (BBOPM), memory management (BBBASMEM), file I/O (BBDOS), and the Miles Sound System (AIL). It also features an enhanced 3D engine overlay and integrated Smacker video playback.

## Software Renderer (BBOPM)

The Albion renderer emulates the Blue Byte Object Picture Manager (BBOPM). It operates on `OPM_Struct` objects, which represent drawing surfaces. The system supports "Virtual OPMs," which are clipped or offset views into a parent OPM [games/Albion/SR-Main/Albion-BBOPM.c:115-116]().

### OPM Architecture and Data Flow

The renderer manages drawing to a main backbuffer, which is eventually flipped to the host screen.

| Function | Code Entity | Description |
| :--- | :--- | :--- |
| Create OPM | `OPM_New` | Allocates a new `OPM_Struct` surface [games/Albion/SR-Main/Albion-BBOPM.c:112](). |
| Delete OPM | `OPM_Del` | Frees an OPM surface [games/Albion/SR-Main/Albion-BBOPM.c:113](). |
| Virtual OPM | `OPM_CreateVirtualOPM` | Creates a sub-view of an existing OPM [games/Albion/SR-Main/Albion-BBOPM.c:115](). |
| Drawing | `OPM_Box`, `OPM_FillBox` | Primitive drawing functions [games/Albion/SR-Main/Albion-BBOPM.c:119-120](). |
| Copying | `OPM_CopyOPMOPM` | Blits data between surfaces [games/Albion/SR-Main/Albion-BBOPM.c:121](). |

**Sources:** [games/Albion/SR-Main/Albion-BBOPM.c:112-122](), [games/Albion/SR-Main/Albion-BBOPM.h:1-50]()

## Memory and File Emulation (BBBASMEM / BBDOS)

Albion uses a custom memory manager (BBBASMEM) and file system abstraction (BBDOS) that are mapped to standard C library calls and the SR virtual file system.

*   **BBBASMEM:** Manages a heap for the recompiled game logic. Key functions include `BASEMEM_Alloc` and `BASEMEM_Free` [games/Albion/SR-Main/Albion-BBBASMEM.c:90-91](). It includes alignment helpers like `BASEMEM_AlignMemptr` [games/Albion/SR-Main/Albion-BBBASMEM.c:97]().
*   **BBDOS:** Wraps file operations. It handles DOS-style paths and integrates with the `virtualfs.c` layer to find game assets [games/Albion/SR-Main/Albion-BBDOS.c:102-111]().
*   **BBERROR:** Implements an error stack for the game engine. Functions like `ERROR_PushErrorDOS` and `ERROR_PopError` allow the engine to track and report nested failure states [games/Albion/SR-Main/Albion-BBERROR.c:82-84]().

**Sources:** [games/Albion/SR-Main/Albion-BBBASMEM.c:87-99](), [games/Albion/SR-Main/Albion-BBDOS.c:100-111](), [games/Albion/SR-Main/Albion-BBERROR.c:80-86]()

## Audio and Music Subsystem

Albion's audio system emulates the **Miles Sound System (AIL)**. It supports digital samples and XMI MIDI music.

### XMI Music Player
The game uses a specialized XMI player that converts original `.XMI` files to standard MIDI format at runtime using `xmi2mid.c` [games/Albion/SR-Main/xmi2mid.c:1-50](). The resulting MIDI data is then fed into the selected MIDI plugin (e.g., `libADLMIDI`, `WildMIDI`, or `NativeWindows`) [games/Albion/release/linux/readme-Linux.txt:63-71]().

### AIL Emulation
The AIL layer provides the following interfaces to the recompiled code:
*   **Sample Management:** `AIL_allocate_sample_handle`, `AIL_init_sample`, `AIL_start_sample` [games/Albion/SR-Main/x86/SR-asm-calls.asm:49-61]().
*   **Sequence Management:** `AIL_allocate_sequence_handle`, `AIL_init_sequence`, `AIL_start_sequence` [games/Albion/SR-Main/x86/SR-asm-calls.asm:63-73]().

**Sources:** [games/Albion/SR-Main/x86/SR-asm-calls.asm:33-75](), [games/Albion/release/linux/readme-Linux.txt:60-84](), [games/Albion/SR-Main/xmi2mid.c:1-50]()

## Enhanced 3D Engine Overlay

The static recompiler injects a call to a modern "Enhanced 3D Engine" at offset `loc_94C79` [SR-games/Albion/SR/x86/instruction_replacements.sci:96]().

### 3D Rendering Logic
When `Game_UseEnhanced3DEngine` is enabled, the runtime bypasses the original software 3D renderer and calls `draw_3dscene_proc` [games/Albion/SR-Main/x86/extern.inc:82-83](). This renders the 3D environment (dungeons/cities) at a higher internal resolution before overlaying the 2D UI elements [games/Albion/release/linux/readme-Linux.txt:85-96]().

**Sources:** [SR-games/Albion/SR/x86/instruction_replacements.sci:96-97](), [games/Albion/SR-Main/x86/extern.inc:82-83](), [games/Albion/release/linux/readme-Linux.txt:85-96]()

## Video and Screenshots

### Smacker Playback (Albion-smk.c)
The runtime integrates `smack.c` to handle Smacker video files used for the intro, menu, and credits [games/Albion/SR-Main/Albion-smk.c:76-79]().
*   **Scaling:** Supports `Blit_32_double_height` and `Blit_32_double_pixels` for various display modes [games/Albion/SR-Main/Albion-smk.c:130-198]().
*   **Audio:** Decodes Smacker audio tracks into an internal buffer for playback via SDL [games/Albion/SR-Main/Albion-smk.c:61-66]().

### Screenshot Subsystem (Albion-screenshot.c)
The screenshot system captures the current frame and can save it in PNG format using `zlib` [games/Albion/SR-Main/Albion-screenshot.c:45]().
*   **Advanced Scaling:** If an extra scaler is active, `fill_png_pixel_data_advanced` captures the high-resolution output [games/Albion/SR-Main/Albion-screenshot.c:138-151]().
*   **Dynamic Linking:** On Linux, `zlib` is loaded dynamically via `dlfcn.h` to maintain optional dependency status [games/Albion/SR-Main/Albion-screenshot.c:59-83]().

**Sources:** [games/Albion/SR-Main/Albion-smk.c:38-50](), [games/Albion/SR-Main/Albion-screenshot.c:1-151]()

## Runtime Interaction Diagram

The following diagram illustrates how the Albion runtime components interact with the recompiled x86 code and the host OS.

### Albion Runtime Component Map
```mermaid
graph TD
    subgraph "Recompiled x86 Code"
        MainLogic["loc_113c3 (Entry)"]
        Draw3D["loc_94C79 (3D Scene)"]
        AIL_Call["AIL_start_sample"]
    end

    subgraph "Albion Runtime (C/ASM)"
        BBDOS["Albion-BBDOS.c (File I/O)"]
        BBOPM["Albion-BBOPM.c (Renderer)"]
        AIL_Emu["SR-asm-calls.asm (AIL Shims)"]
        SMK["Albion-smk.c (Smacker)"]
        E3D["Albion-3dengine.c (Enhanced 3D)"]
        XMI["xmi2mid.c (Music)"]
    end

    subgraph "Host Layer (SDL2)"
        VFS["virtualfs.c"]
        Audio["SDL_Audio"]
        Video["SDL_Renderer"]
    end

    MainLogic --> BBDOS
    MainLogic --> BBOPM
    Draw3D -- "if Game_UseEnhanced3DEngine" --> E3D
    AIL_Call --> AIL_Emu
    AIL_Emu --> XMI
    XMI --> Audio
    BBDOS --> VFS
    BBOPM --> Video
    SMK --> Video
```
**Sources:** [SR-games/Albion/SR/x86/instruction_replacements.sci:96](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:100-122](), [games/Albion/SR-Main/Albion-smk.c:25-35]()

### Memory and Error Stack Flow
```mermaid
graph LR
    subgraph "BBMEM/BBERROR Entities"
        Alloc["BASEMEM_Alloc"]
        Free["BASEMEM_Free"]
        PushErr["ERROR_PushErrorDOS"]
        Stack["loc_17E164 (Error Stack Data)"]
    end

    subgraph "System Memory"
        Malloc["x86_malloc"]
        SR_Mem["Game_Memory"]
    end

    Alloc --> Malloc
    Free --> SR_Mem
    PushErr --> Stack
```
**Sources:** [games/Albion/SR-Main/Albion-BBBASMEM.c:90-91](), [games/Albion/SR-Main/Albion-BBERROR.c:82](), [games/Albion/SR-Main/Albion-screenshot.c:98]()

---

# Page: X-Com (UFO Defense and Terror from the Deep) Runtime

# X-Com (UFO Defense and Terror from the Deep) Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/X-Com - Terror from the Deep/SR1/arm/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR1/arm/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/bssborder.csv](SR-games/X-Com - Terror from the Deep/SR1/bssborder.csv)
- [SR-games/X-Com - Terror from the Deep/SR1/compact_source.py](SR-games/X-Com - Terror from the Deep/SR1/compact_source.py)
- [SR-games/X-Com - Terror from the Deep/SR1/compact_source_arm.py](SR-games/X-Com - Terror from the Deep/SR1/compact_source_arm.py)
- [SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements_FPU.sci](SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements_FPU.sci)
- [SR-games/X-Com - Terror from the Deep/SR2/arm/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR2/arm/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR2/bssborder.csv](SR-games/X-Com - Terror from the Deep/SR2/bssborder.csv)
- [SR-games/X-Com - Terror from the Deep/SR2/compact_source.py](SR-games/X-Com - Terror from the Deep/SR2/compact_source.py)
- [SR-games/X-Com - Terror from the Deep/SR2/compact_source_arm.py](SR-games/X-Com - Terror from the Deep/SR2/compact_source_arm.py)
- [SR-games/X-Com - Terror from the Deep/SR2/x86/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR2/x86/instruction_replacements.sci)
- [games/Albion/SR-Main/Albion-sound.c](games/Albion/SR-Main/Albion-sound.c)
- [games/Warcraft/SR-War/Warcraft-sound.c](games/Warcraft/SR-War/Warcraft-sound.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_config.c](games/X-Com - Terror from the Deep/SR-Xcom2/Game_config.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_vars.h](games/X-Com - Terror from the Deep/SR-Xcom2/Game_vars.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.h](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.h](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/input/pc.c](games/X-Com - Terror from the Deep/SR-Xcom2/input/pc.c)
- [games/X-Com - Terror from the Deep/release/linux/Ufo.cfg](games/X-Com - Terror from the Deep/release/linux/Ufo.cfg)
- [games/X-Com - Terror from the Deep/release/linux/arm-aarch64/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/arm-aarch64/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/linux/armv7-gnueabihf/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/linux/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/linux/x64/readme-Linux.txt](games/X-Com - Terror from the Deep/release/linux/x64/readme-Linux.txt)
- [games/X-Com - Terror from the Deep/release/windows/Ufo.cfg](games/X-Com - Terror from the Deep/release/windows/Ufo.cfg)
- [games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt](games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt)
- [games/X-Com - Terror from the Deep/release/windows/xcom2.cmd](games/X-Com - Terror from the Deep/release/windows/xcom2.cmd)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_config.c](games/X-Com - Ufo Defense/SR-Xcom1/Game_config.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_vars.h](games/X-Com - Ufo Defense/SR-Xcom1/Game_vars.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.h](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/input/pc.c](games/X-Com - Ufo Defense/SR-Xcom1/input/pc.c)
- [games/X-Com - Ufo Defense/release/linux/Ufo.cfg](games/X-Com - Ufo Defense/release/linux/Ufo.cfg)
- [games/X-Com - Ufo Defense/release/linux/arm-aarch64/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/arm-aarch64/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/linux/armv7-gnueabihf/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/linux/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/linux/x64/readme-Linux.txt](games/X-Com - Ufo Defense/release/linux/x64/readme-Linux.txt)
- [games/X-Com - Ufo Defense/release/windows/Ufo.cfg](games/X-Com - Ufo Defense/release/windows/Ufo.cfg)
- [games/X-Com - Ufo Defense/release/windows/readme-Windows.txt](games/X-Com - Ufo Defense/release/windows/readme-Windows.txt)
- [games/X-Com - Ufo Defense/release/windows/xcom1.cmd](games/X-Com - Ufo Defense/release/windows/xcom1.cmd)

</details>



The X-Com runtime supports both **UFO Defense (X-Com 1)** and **Terror from the Deep (X-Com 2)**. These games are unique in the SR project due to their multi-executable architecture, where the game transitions between distinct binaries for the Introduction, Geoscape (strategic), and Tactical (combat) modes. The runtime manages these transitions, emulates the complex DOS-era audio hardware (Adlib, Roland MT-32, AWE32), and provides compatibility for various releases including the original DOS v1.4, the Windows "Gold" edition, and the GOG.com versions.

## Multi-Executable Support

X-Com's engine is split into three primary components that the runtime must orchestrate:
1.  **Intro**: Handles the opening cinematic and main menu.
2.  **Geoscape**: Manages base building, research, and the global map.
3.  **Tactical**: Manages turn-based combat on the ground.

The recompiled runtime provides shell scripts and batch files (e.g., `xcom1.sh`, `xcom1.cmd`, `xcom2.sh`, `xcom2.cmd`) to manage the lifecycle of these executables. In the recompiled version, these transitions are handled by the wrapper logic ensuring that game state is preserved or cleaned appropriately between switches using functions like `Game_CleanState`.

### Multi-Executable Data Flow
The following diagram illustrates how the runtime environment interacts with the recompiled game modules.

Title: X-Com Multi-Executable Flow
```mermaid
graph TD
    subgraph "Host Environment"
        [Shell_Script] --> |"Launch"| [SR_Xcom_Wrapper]
        [SR_Xcom_Wrapper] --> [Game_ReadConfig]
    end

    subgraph "Game Modules"
        [SR_Xcom_Wrapper] --> [Intro_Module]
        [Intro_Module] --> |"Exit Code"| [SR_Xcom_Wrapper]
        [SR_Xcom_Wrapper] --> [Geoscape_Module]
        [Geoscape_Module] --> |"Save State"| [Tactical_Module]
        [Tactical_Module] --> |"Results"| [Geoscape_Module]
    end

    subgraph "Runtime Services"
        [Geoscape_Module] --> [Xcom_Sound_Emulation]
        [Tactical_Module] --> [Xcom_Sound_Emulation]
        [Xcom_Sound_Emulation] --> [SDL2_Audio]
    end
```
Sources: [games/X-Com - Ufo Defense/release/linux/x64/readme-Linux.txt:22-41](), [games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt:14-36]()

## Audio Emulation Subsystem

X-Com utilizes a sophisticated audio stack to emulate original DOS sound hardware. The core logic resides in `Xcom-sound.c` and `Xcom-sound.h`.

### Digital Audio (SFX)
Digital sound effects are handled by the `Xcom-sound` subsystem. It emulates the original game's digital drivers and provides support for non-standard frequencies and resampling.
*   **Resampling**: The runtime supports `Audio_Resampling_Quality` settings. High-quality resampling is performed via the SpeexDSP library.
*   **Output**: Supports mono/stereo, 8/16-bit resolution, and various sample rates (11025Hz to 44100Hz+).

### Music and MIDI (GM/MT-32/Adlib)
The runtime supports multiple music backends defined in the `Ufo.cfg` file under `Audio_MIDI_Subsystem`.

| Subsystem | Description | Implementation |
| :--- | :--- | :--- |
| `adlmidi` | OPL3 Emulation | Uses `libADLMIDI` for FM synthesis. |
| `adlib-dosbox_opl` | Adlib/OPL2 | Uses DOSBox or Nuked OPL3 emulator. |
| `mt32-munt` | Roland MT-32 | Requires `MT32_CONTROL.ROM` and `MT32_PCM.ROM`. |
| `gmcat2mid` | GM Conversion | Internal logic to convert `ROLAND.CAT` / GM data to standard MIDI for modern plugins. |
| `awe32-emu8k` | AWE32 Emulation | Uses `emu8k` emulator and requires `awe32.raw` ROM. |

### ROLAND.CAT and MT-32 Detection
For the DOS version of X-Com, the runtime specifically looks for `ROLAND.CAT` to enable high-quality Roland MT-32 music. If `mt32-munt` is selected, the runtime validates the presence of ROM files in the path specified by `Audio_MT32_Roms_Path`.

Sources: [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.c:1-50](), [games/X-Com - Ufo Defense/release/linux/Ufo.cfg:21-63](), [games/X-Com - Terror from the Deep/release/linux/readme-Linux.txt:47-76]()

## Game State and Configuration

### Configuration (Ufo.cfg)
The `Ufo.cfg` file is the central configuration hub for both games. It controls:
*   **Intro Settings**: Toggle the introduction cinematic (`Intro=on/off`).
*   **Display**: Resolution scaling (`Display_ScaledWidth`), fullscreen mode, and advanced scalers (`hqx`, `xbrz`).
*   **Input**: Gamepad/Joystick emulation of mouse/keyboard.

### Difficulty Bug Fix
The recompiled runtime includes a built-in fix for the infamous "Difficulty Bug," where the game would reset to the easiest difficulty level after the first tactical mission regardless of the user's initial choice.

### GOG and Gold Edition Compatibility
The runtime is designed to be compatible with:
1.  **Original DOS v1.4**: Full support for all audio drivers.
2.  **Windows Gold Edition**: Uses `NativeWindows` MIDI by default; the runtime handles the differences in file paths and executable naming.
3.  **GOG.com Version**: Often a mix of DOS files pre-configured for DOSBox; the runtime can be installed directly into the GOG folder.

Title: Xcom Runtime Logic Entities
```mermaid
graph LR
    [Ufo.cfg] --> [Game_ReadConfig]
    [Game_ReadConfig] --> [Config_Struct]
    
    subgraph "Xcom-sound Subsystem"
        [Config_Struct] --> [Xcom_Sound_Init]
        [Xcom_Sound_Init] --> [Xcom_Midi_Plugin_Select]
        [Xcom_Midi_Plugin_Select] --> [midi_plugin_functions]
    end

    subgraph "Input Subsystem"
        [Config_Struct] --> [Input_Init]
        [Input_Init] --> [GameController_Map]
    end

    subgraph "State Management"
        [SR_Xcom_Wrapper] --> [Game_CleanState]
        [Game_CleanState] --> [BSS_Reset]
    end
```
Sources: [games/X-Com - Ufo Defense/release/linux/Ufo.cfg:1-96](), [games/X-Com - Ufo Defense/release/linux/x64/readme-Linux.txt:101-105](), [games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt:4-7]()

## Platform Specifics

### Linux (x86/x64/ARM)
*   Requires `libsdl2` and `libsdl2-mixer`.
*   Uses `xcom1.sh` / `xcom2.sh` as the entry point.
*   ARM/AArch64 versions utilize NEON instructions for the `hqx` scaler and `Nuked OPL3` emulator for performance.

### Windows
*   Uses `xcom1.cmd` / `xcom2.cmd` or the `SR-Xcom1.exe` / `SR-Xcom2.exe` wrapper.
*   Default MIDI subsystem is `NativeWindows`.

### Terror from the Deep (TFTD) Patching
For TFTD, the runtime expects the game to be patched to version 2.1. If using the GOG version (which is often unpatched), users must manually copy `OBDATA.DAT` into the `GEODATA` directory to ensure compatibility with the recompiled binaries.

Sources: [games/X-Com - Terror from the Deep/release/linux/x64/readme-Linux.txt:1-45](), [games/X-Com - Terror from the Deep/release/linux/arm-aarch64/readme-Linux.txt:122-124](), [games/X-Com - Terror from the Deep/release/windows/readme-Windows.txt:91-94]()

---

# Page: Warcraft: Orcs & Humans Runtime

# Warcraft: Orcs & Humans Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Warcraft/SR-cd-gog/x64/extern.inc](SR-games/Warcraft/SR-cd-gog/x64/extern.inc)
- [SR-games/Warcraft/SR-cd/x64/extern.inc](SR-games/Warcraft/SR-cd/x64/extern.inc)
- [SR-games/Warcraft/SR/x64/extern.inc](SR-games/Warcraft/SR/x64/extern.inc)
- [SR/container_helpers.cpp](SR/container_helpers.cpp)
- [SR/container_helpers.h](SR/container_helpers.h)
- [games/Albion/SR-Main/Albion-sound.c](games/Albion/SR-Main/Albion-sound.c)
- [games/Warcraft/SR-War/Game_memory.c](games/Warcraft/SR-War/Game_memory.c)
- [games/Warcraft/SR-War/Warcraft-music.c](games/Warcraft/SR-War/Warcraft-music.c)
- [games/Warcraft/SR-War/Warcraft-proc.c](games/Warcraft/SR-War/Warcraft-proc.c)
- [games/Warcraft/SR-War/Warcraft-sound.c](games/Warcraft/SR-War/Warcraft-sound.c)
- [games/Warcraft/SR-War/arm/war-asm-cd.s](games/Warcraft/SR-War/arm/war-asm-cd.s)
- [games/Warcraft/SR-War/arm/war-asm-cdgog.s](games/Warcraft/SR-War/arm/war-asm-cdgog.s)
- [games/Warcraft/SR-War/llasm/Game-asm.c](games/Warcraft/SR-War/llasm/Game-asm.c)
- [games/Warcraft/SR-War/x64/SR-asm-calls.asm](games/Warcraft/SR-War/x64/SR-asm-calls.asm)
- [games/Warcraft/SR-War/x64/SR-asm-calls.inc](games/Warcraft/SR-War/x64/SR-asm-calls.inc)
- [games/Warcraft/SR-War/x64/extern.inc](games/Warcraft/SR-War/x64/extern.inc)
- [games/Warcraft/SR-War/x86/war-asm-cd.asm](games/Warcraft/SR-War/x86/war-asm-cd.asm)
- [games/Warcraft/SR-War/x86/war-asm-cdgog.asm](games/Warcraft/SR-War/x86/war-asm-cdgog.asm)
- [games/Warcraft/release/linux/Warcraft.cfg](games/Warcraft/release/linux/Warcraft.cfg)
- [games/Warcraft/release/linux/arm-aarch64/readme-Linux.txt](games/Warcraft/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Warcraft/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Warcraft/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Warcraft/release/linux/readme-Linux.txt](games/Warcraft/release/linux/readme-Linux.txt)
- [games/Warcraft/release/linux/riscv64/readme-Linux.txt](games/Warcraft/release/linux/riscv64/readme-Linux.txt)
- [games/Warcraft/release/linux/x64/readme-Linux.txt](games/Warcraft/release/linux/x64/readme-Linux.txt)
- [games/Warcraft/release/macos/Warcraft.cfg](games/Warcraft/release/macos/Warcraft.cfg)
- [games/Warcraft/release/macos/arm-aarch64/readme-MacOS.txt](games/Warcraft/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Warcraft/release/macos/launcher/launcher.m](games/Warcraft/release/macos/launcher/launcher.m)
- [games/Warcraft/release/macos/readme-MacOS.txt](games/Warcraft/release/macos/readme-MacOS.txt)
- [games/Warcraft/release/windows/Warcraft.cfg](games/Warcraft/release/windows/Warcraft.cfg)
- [games/Warcraft/release/windows/Warcraft.cmd](games/Warcraft/release/windows/Warcraft.cmd)
- [games/Warcraft/release/windows/readme-Windows.txt](games/Warcraft/release/windows/readme-Windows.txt)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.h](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.h](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-sound.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc](games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.h](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-sound.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc](games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc)

</details>



The Warcraft: Orcs & Humans runtime provides the execution environment for the statically recompiled logic of the original 1994 real-time strategy game. It abstracts legacy DOS hardware interfaces—specifically the Miles Sound System (AIL), VESA BIOS Extensions, and interrupt-driven timers—into modern equivalents using SDL2 and custom emulation layers.

## Multi-Version Support

The runtime supports three primary versions of the original game executable:
1.  **Floppy Version**: The original disk-based release.
2.  **CD Version**: The standard retail CD-ROM release.
3.  **CD-GOG Version**: The version distributed via GOG.com.

The build system and runtime handle these differences through specific assembly shims and external symbol mappings. For instance, the `extern.inc` files in `SR-games/Warcraft/` define the entry points and global variables specific to each version (e.g., `SR-games/Warcraft/SR-cd/x64/extern.inc`, `SR-games/Warcraft/SR-cd-gog/x64/extern.inc`).

**Sources:**
*   [games/Warcraft/release/linux/readme-Linux.txt:4-5]()
*   [games/Warcraft/release/windows/readme-Windows.txt:4-5]()

## Miles Sound System (AIL) Emulation

Warcraft originally used the Miles Sound System (AIL) for both digital sound effects (`AIL_sample`) and MIDI music (`AIL_sequence`). The runtime emulates these by intercepting calls to the AIL library and routing them to `SDL_mixer` or the internal MIDI subsystem.

### Digital Audio (AIL_sample)
The emulation maintains an internal array `Game_samples` of type `AIL_sample` to track active sound handles.

*   **Allocation**: `Game_AIL_allocate_sample_handle` finds an available slot in `Game_samples` and initializes the structure [games/Warcraft/SR-War/Warcraft-sound.c:63-91]().
*   **Sample Management**: Functions like `Game_AIL_set_sample_address` [games/Warcraft/SR-War/Warcraft-sound.c:159-167]() and `Game_AIL_set_sample_type` [games/Warcraft/SR-War/Warcraft-sound.c:169-178]() map original memory pointers and formats (8/16-bit, mono/stereo) to the emulator's internal state.
*   **Resampling**: If the game's sample rate differs from the output hardware rate, the runtime uses either a custom `Interpolated_Resample` [games/Warcraft/SR-War/Warcraft-sound.c:239-240]() or the SpeexDSP resampler if enabled [games/Warcraft/SR-War/Warcraft-sound.c:33-35]().

### Music Subsystem (AIL_sequence)
MIDI playback is handled by a modular plugin system. The runtime supports several backends:
*   **ADLMIDI**: OPL3 emulation (default) [games/Warcraft/release/linux/Warcraft.cfg:32]().
*   **Native MIDI**: OS-specific MIDI (ALSA on Linux, WinMM on Windows).
*   **BASSMIDI/WildMIDI**: SoundFont or GUS patch-based synthesis.

**Sources:**
*   [games/Warcraft/SR-War/Warcraft-sound.c:38-178]()
*   [games/Warcraft/SR-War/Warcraft-music.c:1-50]()
*   [games/Warcraft/release/linux/Warcraft.cfg:20-36]()

## Runtime Subsystems (int/inout/proc)

The runtime implements several specialized modules to bridge the recompiled x86 code with the host OS.

### Warcraft-proc
Handles process-level operations and high-level game state transitions. It wraps standard C library functions like `exit`, `malloc`, and `free` into `SR_` prefixed versions that the recompiled code can call via the calling convention bridges.

### Warcraft-int and Warcraft-inout
These modules emulate DOS interrupts and I/O port access.
*   **Interrupts**: `Game_int386x` emulates x86 software interrupts, particularly for mouse services (Int 33h) and DOS system calls (Int 21h) [games/Warcraft/SR-War/x64/SR-asm-calls.asm:100]().
*   **I/O Ports**: Functions like `Game_inp` and `Game_outp` are used to simulate hardware port communication, though most are redirected to the sound or timer subsystems [games/Warcraft/SR-War/x64/SR-asm-calls.asm:70-80]().

### Memory Management
The runtime provides `x86_malloc` and `x86_free` wrappers. In 64-bit builds, these ensure that memory allocated for the game logic remains within a 32-bit addressable range if required by the recompiler configuration.

**Sources:**
*   [games/Warcraft/SR-War/x64/SR-asm-calls.asm:61-105]()
*   [games/Warcraft/SR-War/Game_memory.c:1-20]()
*   [games/Warcraft/SR-War/Warcraft-proc.c:1-10]()

## Texture Pipeline and Video

Warcraft uses a triple-buffered texture pipeline to ensure smooth rendering and minimize flickering during screen flips.

### Display Logic Flow
The recompiled game logic writes to a virtual framebuffer. The runtime then:
1.  Captures the raw 8-bit paletted data.
2.  Applies the current palette to convert it to a 32-bit RGBA texture.
3.  Passes the texture through the `Display_AdvancedScaler` (e.g., hqx, xBRZ) if configured [games/Warcraft/release/linux/Warcraft.cfg:47]().
4.  Presents the final frame via SDL2.

### Input Mapping
The runtime includes a "Mouse Helper" [games/Warcraft/release/linux/Warcraft.cfg:64-74]() that modernizes the original control scheme:
*   **Right-Click**: Context-sensitive Move/Attack/Harvest commands.
*   **Middle-Click**: Repair/Stop or specialized building commands.
*   **Selection**: Automatic "Control + Left Click" logic for group selection based on a pixel threshold [games/Warcraft/release/linux/Warcraft.cfg:75]().

**Sources:**
*   [games/Warcraft/release/linux/Warcraft.cfg:39-82]()

## Code Entity Architecture

The following diagrams illustrate the relationship between the original game's requirements and the modern C implementation.

### System Mapping: Audio and Execution
"This diagram bridges the original DOS Miles Sound System and Interrupt concepts to the specific C functions and variables in the SR runtime."

```mermaid
graph TD
    subgraph "Original DOS Logic"
        AIL_Sample["AIL_sample (Digital)"]
        AIL_Seq["AIL_sequence (MIDI)"]
        Int21["Int 21h (DOS)"]
    end

    subgraph "SR Runtime Entity Space"
        G_Samples["Game_samples[] (Warcraft-sound.c)"]
        G_Channels["Game_channels[] (Warcraft-sound.c)"]
        G_AIL_Alloc["Game_AIL_allocate_sample_handle()"]
        G_Int386["Game_int386x() (SR-asm-calls.asm)"]
        M_Subsystem["Audio_MIDI_Subsystem (Warcraft.cfg)"]
    end

    AIL_Sample --> G_AIL_Alloc
    G_AIL_Alloc --> G_Samples
    G_Samples --> G_Channels
    AIL_Seq --> M_Subsystem
    Int21 --> G_Int386
```

**Sources:**
*   [games/Warcraft/SR-War/Warcraft-sound.c:40-46]()
*   [games/Warcraft/SR-War/Warcraft-sound.c:63-75]()
*   [games/Warcraft/SR-War/x64/SR-asm-calls.asm:100-187]()

### Assembly Bridge Architecture
"This diagram shows how the recompiled assembly calls out to the C runtime using the `SR_` to `Game_` shim layer."

```mermaid
graph LR
    subgraph "Recompiled Code (x64 Assembly)"
        CallSite["call SR_AIL_init_sample"]
    end

    subgraph "SR-asm-calls.asm (Bridge)"
        SR_Init["SR_AIL_init_sample:"]
        Macro["Game_Call_Asm_Stack1"]
    end

    subgraph "C Runtime (Warcraft-sound.c)"
        Game_Init["Game_AIL_init_sample(AIL_sample *S)"]
    end

    CallSite --> SR_Init
    SR_Init --> Macro
    Macro --> Game_Init
```

**Sources:**
*   [games/Warcraft/SR-War/x64/SR-asm-calls.asm:119]()
*   [games/Warcraft/SR-War/x64/SR-asm-calls.asm:283-289]()
*   [games/Warcraft/SR-War/Warcraft-sound.c:138-140]()

---

# Page: Septerra Core Runtime

# Septerra Core Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SRW-games/Septerra Core/SRW/llasm/instruction_replacements.sci](SRW-games/Septerra Core/SRW/llasm/instruction_replacements.sci)
- [SRW-games/Septerra Core/SRW/x86/extern.inc](SRW-games/Septerra Core/SRW/x86/extern.inc)
- [SRW-games/Septerra Core/SRW/x86/instruction_replacements.sci](SRW-games/Septerra Core/SRW/x86/instruction_replacements.sci)
- [games/Albion/SR-Main/Albion-smk.c](games/Albion/SR-Main/Albion-smk.c)
- [games/Septerra Core/SR-Septerra/Game-Config.c](games/Septerra Core/SR-Septerra/Game-Config.c)
- [games/Septerra Core/SR-Septerra/Game-Config.h](games/Septerra Core/SR-Septerra/Game-Config.h)
- [games/Septerra Core/SR-Septerra/Game-DataFiles.c](games/Septerra Core/SR-Septerra/Game-DataFiles.c)
- [games/Septerra Core/SR-Septerra/Game-Main.c](games/Septerra Core/SR-Septerra/Game-Main.c)
- [games/Septerra Core/SR-Septerra/Game-Patch.c](games/Septerra Core/SR-Septerra/Game-Patch.c)
- [games/Septerra Core/SR-Septerra/Game-Patch.h](games/Septerra Core/SR-Septerra/Game-Patch.h)
- [games/Septerra Core/SR-Septerra/Game-Registry.c](games/Septerra Core/SR-Septerra/Game-Registry.c)
- [games/Septerra Core/SR-Septerra/Game-SoundEngine.c](games/Septerra Core/SR-Septerra/Game-SoundEngine.c)
- [games/Septerra Core/SR-Septerra/QTML.c](games/Septerra Core/SR-Septerra/QTML.c)
- [games/Septerra Core/SR-Septerra/VKfont.h](games/Septerra Core/SR-Septerra/VKfont.h)
- [games/Septerra Core/SR-Septerra/WinApi-ddraw.c](games/Septerra Core/SR-Septerra/WinApi-ddraw.c)
- [games/Septerra Core/SR-Septerra/WinApi-dsound-conv.h](games/Septerra Core/SR-Septerra/WinApi-dsound-conv.h)
- [games/Septerra Core/SR-Septerra/WinApi-dsound.c](games/Septerra Core/SR-Septerra/WinApi-dsound.c)
- [games/Septerra Core/SR-Septerra/WinApi-kernel32.c](games/Septerra Core/SR-Septerra/WinApi-kernel32.c)
- [games/Septerra Core/SR-Septerra/WinApi-user32.c](games/Septerra Core/SR-Septerra/WinApi-user32.c)
- [games/Septerra Core/SR-Septerra/llasm/Game-Patch-asm.llasm](games/Septerra Core/SR-Septerra/llasm/Game-Patch-asm.llasm)
- [games/Septerra Core/SR-Septerra/llasm/extern.llinc](games/Septerra Core/SR-Septerra/llasm/extern.llinc)
- [games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm](games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm)
- [games/Septerra Core/SR-Septerra/x86/QTML-asm.asm](games/Septerra Core/SR-Septerra/x86/QTML-asm.asm)
- [games/Septerra Core/SR-Septerra/x86/WinApi-user32-asm.asm](games/Septerra Core/SR-Septerra/x86/WinApi-user32-asm.asm)
- [games/Septerra Core/SR-Septerra/x86/extern.inc](games/Septerra Core/SR-Septerra/x86/extern.inc)
- [games/Septerra Core/release/linux/Septerra.cfg](games/Septerra Core/release/linux/Septerra.cfg)
- [games/Septerra Core/release/linux/arm-aarch64/readme-Linux.txt](games/Septerra Core/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Septerra Core/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Septerra Core/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Septerra Core/release/linux/readme-Linux.txt](games/Septerra Core/release/linux/readme-Linux.txt)
- [games/Septerra Core/release/linux/riscv64/readme-Linux.txt](games/Septerra Core/release/linux/riscv64/readme-Linux.txt)
- [games/Septerra Core/release/linux/x64/readme-Linux.txt](games/Septerra Core/release/linux/x64/readme-Linux.txt)
- [games/Septerra Core/release/macos/Septerra.cfg](games/Septerra Core/release/macos/Septerra.cfg)
- [games/Septerra Core/release/macos/arm-aarch64/readme-MacOS.txt](games/Septerra Core/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Septerra Core/release/macos/launcher/launcher.m](games/Septerra Core/release/macos/launcher/launcher.m)
- [games/Septerra Core/release/windows/Septerra.cfg](games/Septerra Core/release/windows/Septerra.cfg)
- [games/Septerra Core/release/windows/readme-Windows.txt](games/Septerra Core/release/windows/readme-Windows.txt)

</details>



The Septerra Core runtime provides a specialized execution environment for the recompiled Win32-based game logic. Unlike the DOS-based titles in the SR project, Septerra Core requires a robust Win32 API emulation layer, a DirectDraw-to-SDL2 translation system, and a QuickTime Media Layer (QTML) wrapper to function on modern non-Windows platforms.

## Architecture Overview

The runtime acts as a bridge between the recompiled x86 code (or LLASM equivalent) and the host operating system. It emulates essential Windows subsystems while providing modern enhancements like integer scaling and controller support.

### System Components Bridge
The following diagram illustrates how the natural language components map to specific code entities within the runtime.

**Runtime Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        API["Win32 API Emulation"]
        GFX["Graphics Translation"]
        SFX["Audio Emulation"]
        VFS["Data & Registry"]
        FIX["Game Patches"]
    end

    subgraph "Code Entity Space"
        API --> K32["WinApi-kernel32.c"]
        API --> U32["WinApi-user32.c"]
        GFX --> DD["WinApi-ddraw.c"]
        SFX --> DS["WinApi-dsound.c"]
        VFS --> REG["Game-Registry.c"]
        VFS --> DF["Game-DataFiles.c"]
        FIX --> PAT["Game-Patch.c"]
    end

    K32 --- K_SYM["GetModuleHandleA, GetProcAddress"]
    U32 --- U_SYM["CreateWindowExA, GetMessageA"]
    DD --- DD_SYM["IDirectDraw_CreateSurface, Blt"]
    DS --- DS_SYM["IDirectSound_CreateSoundBuffer"]
```
Sources: [games/Septerra Core/SR-Septerra/WinApi-kernel32.c:1-50](), [games/Septerra Core/SR-Septerra/WinApi-user32.c:1-100](), [games/Septerra Core/SR-Septerra/WinApi-ddraw.c:1-100](), [games/Septerra Core/SR-Septerra/WinApi-dsound.c:1-100]()

## Win32 API Emulation Layer

The runtime provides a "High-Level Emulation" (HLE) of the Windows API. Instead of running a full Windows kernel, it implements specific DLL exports required by the game's executable.

### User32 Emulation (`WinApi-user32.c`)
Handles window management, message loops, and input.
- **Message Loop**: Implements `GetMessageA` and `DispatchMessageA` by translating SDL2 events into Windows `MSG` structures [games/Septerra Core/SR-Septerra/WinApi-user32.c:210-224]().
- **Input Translation**: Maps SDL scan codes to Windows Virtual-Key (VK) codes (e.g., `VK_TAB`, `VK_RETURN`) [games/Septerra Core/SR-Septerra/WinApi-user32.c:130-191]().
- **Windowing**: `CreateWindowExA` creates a pseudo-handle `PSEUDO_HANDLE_MAIN_WINDOW` which the rest of the runtime uses to reference the SDL2 window [games/Septerra Core/SR-Septerra/WinApi-user32.c:198-202]().

### Kernel32 Emulation (`WinApi-kernel32.c`)
Provides basic system services:
- **Module Management**: Emulates `GetModuleHandleA` and `GetProcAddress` to satisfy the recompiled code's dynamic linking requirements.
- **Time**: Implements `GetTickCount` using SDL's timer or native OS high-resolution clocks [games/Septerra Core/SR-Septerra/WinApi-user32.c:51-52]().

Sources: [games/Septerra Core/SR-Septerra/WinApi-user32.c:130-224](), [games/Septerra Core/SR-Septerra/WinApi-kernel32.c:1-30]()

## Graphics: DirectDraw to SDL2

The game's original DirectDraw 7 code is intercepted and routed through `WinApi-ddraw.c`.

- **Surfaces**: The runtime manages `IDirectDrawSurface_c` structures. The "Primary Surface" is mapped to an `SDL_Texture` [games/Septerra Core/SR-Septerra/WinApi-ddraw.c:152-162]().
- **Blitting**: Calls to `Blt` and `BltFast` are translated into memory copies or `SDL_RenderCopy` operations.
- **Pixel Formats**: Supports 8-bit indexed (`DDPF_PALETTEINDEXED8`) and 16/32-bit RGB modes [games/Septerra Core/SR-Septerra/WinApi-ddraw.c:116-117]().
- **Scaling**: Integrates with the `Game-Config.h` settings to provide `Display_ScalingQuality` (bilinear vs nearest neighbor) and `Display_IntegerScaling` [games/Septerra Core/SR-Septerra/Game-Config.h:43-44]().

Sources: [games/Septerra Core/SR-Septerra/WinApi-ddraw.c:152-162](), [games/Septerra Core/SR-Septerra/Game-Config.h:38-46]()

## Audio: DirectSound Emulation

DirectSound is emulated via SDL_Audio in `WinApi-dsound.c`.

- **Buffer Management**: Implements `IDirectSoundBuffer_c` which holds the PCM data, frequency, and volume state [games/Septerra Core/SR-Septerra/WinApi-dsound.c:107-140]().
- **Mixing**: A software mixer combines multiple secondary buffers into the primary buffer.
- **Resampling**: Optionally uses the SpeexDSP resampler for higher quality audio when `Audio_ResamplingQuality` is set to 1 [games/Septerra Core/SR-Septerra/WinApi-dsound.c:35-37]().
- **Configuration**: Respects `Audio_SampleRate` and `Audio_BufferSize` from `Septerra.cfg` [games/Septerra Core/release/windows/Septerra.cfg:44-50]().

Sources: [games/Septerra Core/SR-Septerra/WinApi-dsound.c:107-140](), [games/Septerra Core/release/windows/Septerra.cfg:41-51]()

## QuickTime Media Layer (QTML)

Septerra Core uses QuickTime for its cinematic sequences. The runtime provides a wrapper (`QTML.c`) that bridges the game's QTML calls to modern libraries.

- **Backend**: On Linux and Windows, it utilizes `libquicktime` and `ffmpeg` to decode video frames [games/Septerra Core/release/linux/readme-Linux.txt:42-44]().
- **Resolution**: Supports doubling movie resolution via `Option_MovieResolution` [games/Septerra Core/SR-Septerra/Game-Config.h:54]().

Sources: [games/Septerra Core/SR-Septerra/QTML.c:1-50](), [games/Septerra Core/release/linux/readme-Linux.txt:42-44]()

## Data and Registry Management

### Game-Registry (`Game-Registry.c`)
The original game relies on the Windows Registry for installation paths and settings. The runtime emulates this:
- **Portable Mode**: When `Game_Installation=portable`, registry keys are redirected to a local configuration file [games/Septerra Core/release/windows/Septerra.cfg:4-9]().
- **Installed Mode**: On Windows, it can still read from the real registry if configured [games/Septerra Core/SR-Septerra/Game-Config.c:177-187]().

### Game-DataFiles (`Game-DataFiles.c`)
Manages access to the game's `.db` data archives, ensuring cross-platform file path compatibility (handling backslash vs forward slash).

Sources: [games/Septerra Core/SR-Septerra/Game-Registry.c:1-50](), [games/Septerra Core/SR-Septerra/Game-DataFiles.c:1-50](), [games/Septerra Core/SR-Septerra/Game-Config.c:171-189]()

## Game-Patch System

The `Game-Patch.c` system applies unofficial fixes and enhancements directly to the recompiled logic.

- **Combat Preselection**: Implements the `Patch_PreselectCharacters` fix, allowing right-click to preselect characters in combat [games/Septerra Core/SR-Septerra/Game-Config.c:86]().
- **Cheats**: Injects toggles for `Cheat_ENEMIES` (show status), `Cheat_SIGHT` (line of sight), and `Cheat_FPS` [games/Septerra Core/SR-Septerra/Game-Main.c:92-98]().
- **Assembly Integration**: Uses `Game-Patch-asm.asm` (or `.llasm`) to hook into specific binary offsets identified in the recompiled code [games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm:1-50]().

**Data Flow: Configuration to Patch Injection**
```mermaid
graph LR
    CFG["Septerra.cfg"] --> READ["ReadConfiguration()"]
    READ --> VAR["Patch_PreselectCharacters (Variable)"]
    VAR --> MAIN["Game-Main.c: apply_cheats()"]
    MAIN --> ASM["Game-Patch-asm.asm Hooks"]
    ASM --> LOGIC["Recompiled Game Logic"]
```
Sources: [games/Septerra Core/SR-Septerra/Game-Main.c:92-98](), [games/Septerra Core/SR-Septerra/Game-Config.c:62-86](), [games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm:1-50]()

## Configuration (`Septerra.cfg`)

The runtime is configured via a plain-text file. Key sections include:

| Section | Keys | Description |
| :--- | :--- | :--- |
| **Display** | `Display_Mode`, `Display_VSync`, `Display_IntegerScaling` | Controls SDL2 window and renderer state [games/Septerra Core/release/windows/Septerra.cfg:22-29](). |
| **Audio** | `Audio_SampleRate`, `Audio_ResamplingQuality` | Configures the DirectSound emulation layer [games/Septerra Core/release/windows/Septerra.cfg:44-46](). |
| **Input** | `Input_GameController`, `Controller_Deadzone` | Enables joystick-to-mouse emulation [games/Septerra Core/release/windows/Septerra.cfg:94-95](). |
| **CPU** | `CPU_SleepMode` | Adjusts `standard/reduced/nosleep` to balance performance and power [games/Septerra Core/release/windows/Septerra.cfg:114-115](). |

Sources: [games/Septerra Core/release/windows/Septerra.cfg:1-115](), [games/Septerra Core/SR-Septerra/Game-Config.c:62-250]()

---

# Page: Battle Isle 3 Runtime

# Battle Isle 3 Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SRW-games/Battle Isle 3/SRW-sdi_1r/llasm/instruction_replacements.sci](SRW-games/Battle Isle 3/SRW-sdi_1r/llasm/instruction_replacements.sci)
- [SRW-games/Battle Isle 3/SRW-sdi_1r/x86/instruction_replacements.sci](SRW-games/Battle Isle 3/SRW-sdi_1r/x86/instruction_replacements.sci)
- [games/Albion/SR-Main/Albion-music-midiplugin2.c](games/Albion/SR-Main/Albion-music-midiplugin2.c)
- [games/Battle Isle 3/SR-BI3/BBAVI.c](games/Battle Isle 3/SR-BI3/BBAVI.c)
- [games/Battle Isle 3/SR-BI3/CLIB.c](games/Battle Isle 3/SR-BI3/CLIB.c)
- [games/Battle Isle 3/SR-BI3/Game-Config.c](games/Battle Isle 3/SR-BI3/Game-Config.c)
- [games/Battle Isle 3/SR-BI3/Game-Config.h](games/Battle Isle 3/SR-BI3/Game-Config.h)
- [games/Battle Isle 3/SR-BI3/Game-Display.c](games/Battle Isle 3/SR-BI3/Game-Display.c)
- [games/Battle Isle 3/SR-BI3/Game-Display.h](games/Battle Isle 3/SR-BI3/Game-Display.h)
- [games/Battle Isle 3/SR-BI3/SDI.c](games/Battle Isle 3/SR-BI3/SDI.c)
- [games/Battle Isle 3/SR-BI3/SDIcmdline.c](games/Battle Isle 3/SR-BI3/SDIcmdline.c)
- [games/Battle Isle 3/SR-BI3/SDImidi.c](games/Battle Isle 3/SR-BI3/SDImidi.c)
- [games/Battle Isle 3/SR-BI3/SDIresource.c](games/Battle Isle 3/SR-BI3/SDIresource.c)
- [games/Battle Isle 3/SR-BI3/llasm/X86_FS_mem.c](games/Battle Isle 3/SR-BI3/llasm/X86_FS_mem.c)
- [games/Battle Isle 3/SR-BI3/llasm/sdi_1r/extern.llinc](games/Battle Isle 3/SR-BI3/llasm/sdi_1r/extern.llinc)
- [games/Battle Isle 3/SR-BI3/main.c](games/Battle Isle 3/SR-BI3/main.c)
- [games/Battle Isle 3/SR-BI3/x86/sdi_1r/extern.inc](games/Battle Isle 3/SR-BI3/x86/sdi_1r/extern.inc)
- [games/Battle Isle 3/release/linux/BI3.cfg](games/Battle Isle 3/release/linux/BI3.cfg)
- [games/Battle Isle 3/release/linux/BattleIsle3.sh](games/Battle Isle 3/release/linux/BattleIsle3.sh)
- [games/Battle Isle 3/release/linux/readme-Linux.txt](games/Battle Isle 3/release/linux/readme-Linux.txt)
- [games/Battle Isle 3/release/windows/BI3.cfg](games/Battle Isle 3/release/windows/BI3.cfg)
- [games/Battle Isle 3/release/windows/BattleIsle3.cmd](games/Battle Isle 3/release/windows/BattleIsle3.cmd)
- [games/Battle Isle 3/release/windows/readme-Windows.txt](games/Battle Isle 3/release/windows/readme-Windows.txt)
- [games/Septerra Core/SR-Septerra/CLIB.c](games/Septerra Core/SR-Septerra/CLIB.c)
- [games/Septerra Core/SR-Septerra/llasm/CLIB-asm-llasm.c](games/Septerra Core/SR-Septerra/llasm/CLIB-asm-llasm.c)
- [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c](games/Warcraft/SR-War/Warcraft-music-midiplugin2.c)
- [games/Warcraft/SR-War/arm/SR-asm-calls.s](games/Warcraft/SR-War/arm/SR-asm-calls.s)
- [games/Warcraft/SR-War/x86/SR-asm-calls.asm](games/Warcraft/SR-War/x86/SR-asm-calls.asm)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin2.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin2.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/arm/SR-asm-calls.s](games/X-Com - Terror from the Deep/SR-Xcom2/arm/SR-asm-calls.s)
- [games/X-Com - Terror from the Deep/SR-Xcom2/x86/SR-asm-calls.asm](games/X-Com - Terror from the Deep/SR-Xcom2/x86/SR-asm-calls.asm)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/arm/SR-asm-calls.s](games/X-Com - Ufo Defense/SR-Xcom1/arm/SR-asm-calls.s)

</details>



The Battle Isle 3 runtime provides the host environment for the recompiled executables of *Battle Isle 3: Shadow of the Emperor*. It bridges the original 16-bit/32-bit Windows game logic to modern systems by emulating the **Blue Byte (BB)** library suite, implementing the **SDI** (Strategic Defense Initiative) subsystems, and providing a WinApi emulation layer for graphics, sound, and input.

## Executable Architecture

Battle Isle 3 consists of three primary executables, each handled by specific SRW (Static Recompiler for Windows) configurations:
*   `ms_figtr`: The main strategic map and game engine.
*   `sdi_1r`: The primary game runtime and mission handler.
*   `wc_figtr`: The cinematic and combat animation engine.

These executables rely on a shared set of runtime libraries located in `games/Battle Isle 3/SR-BI3/`.

### Source-to-Entity Mapping

This diagram maps the high-level game subsystems to their specific implementation files and entities in the codebase.

| Subsystem | Code Entity / File | Description |
| :--- | :--- | :--- |
| **BBAVI** | `BBAVI.c` | Video playback wrapper for QuickTime/FFmpeg. |
| **BBDOS** | `BBDOS.c` | File I/O and directory management. |
| **BBOPM** | `BBOPM.c` | Software rendering and pixel manipulation. |
| **SDImidi** | `SDImidi.c` | MIDI music orchestration using `midi-plugins`. |
| **SDIresource** | `SDIresource.c` | Embedded UI strings and icon data. |
| **WinApi** | `WinApi-*.c` | Emulation of `gdi32`, `user32`, `kernel32`. |

**Sources:** `games/Battle Isle 3/SR-BI3/` directory structure.

## The BB Library Suite

The game uses a proprietary library suite developed by Blue Byte. The SR project reimplements these as C wrappers that interface with SDL2 or standard C libraries.

### BBAVI (Video Subsystem)
The runtime uses `quicktime2` and `ffmpeg` to handle the game's extensive cinematic sequences [games/Battle Isle 3/release/linux/readme-Linux.txt:58-60](). The recompiled logic calls into `BBAVI.c` which manages the video stream decoding and frame delivery to the renderer.

### BBOPM (Object Processing Manager)
This is the core software renderer. It handles:
*   Virtual framebuffers and pixel formats.
*   Transparency and blitting operations.
*   Resolution management, supporting original and increased resolutions via `Display_Width` and `Display_Height` [games/Battle Isle 3/SR-BI3/Game-Config.h:58-61]().

**Sources:** [games/Battle Isle 3/SR-BI3/BBAVI.c](), [games/Battle Isle 3/SR-BI3/Game-Config.h:58-61]().

## SDI Subsystems

The SDI layer acts as the high-level application framework for Battle Isle 3.

### SDImidi
`SDImidi.c` manages music playback by loading external MIDI plugins. It supports multiple backends:
*   **Linux:** ALSA, WildMIDI, BASSMIDI, ADLMIDI [games/Battle Isle 3/release/linux/readme-Linux.txt:26-27]().
*   **Windows:** NativeWindows, WildMIDI, BASSMIDI, ADLMIDI [games/Battle Isle 3/release/windows/readme-Windows.txt:22-23]().

The subsystem uses a dual-buffer approach (`MP_midi` struct) to stream MIDI data to the host audio device [games/Battle Isle 3/SR-BI3/SDImidi.c:60-69]().

```mermaid
graph TD
    subgraph "SDImidi Data Flow"
        A["Game Logic"] -- "Play Music" --> B["SDImidi.c"]
        B -- "Load Plugin" --> C["midi-plugins.h / midi-plugins2.h"]
        C --> D1["midi2-alsa.so"]
        C --> D2["midi2-windows.dll"]
        C --> D3["libADLMIDI"]
        B -- "Buffer Management" --> E["MP_ProcessData Thread"]
        E -- "waveOutWrite" --> F["Host Audio Device"]
    end
```
**Sources:** [games/Battle Isle 3/SR-BI3/SDImidi.c:60-69](), [games/Battle Isle 3/SR-BI3/SDImidi.c:94-167](), [games/Battle Isle 3/release/linux/BI3.cfg:13-21]().

### SDIresource
Because the recompiled binary does not include original Windows resources, `SDIresource.c` contains hardcoded translations and icons. It includes string tables for German, English, and French [games/Battle Isle 3/SR-BI3/SDIresource.c:114-127](). The language is selected via command-line arguments (e.g., `-0` for German, `-1` for English) [games/Battle Isle 3/release/linux/BattleIsle3.sh:19-24]().

**Sources:** [games/Battle Isle 3/SR-BI3/SDIresource.c:31-110](), [games/Battle Isle 3/SR-BI3/SDIresource.c:114-127](), [games/Battle Isle 3/release/linux/BattleIsle3.sh:19-24]().

## WinApi Emulation

The runtime provides a thin layer to satisfy the recompiled code's dependencies on the Windows API. Unlike a full emulator like Wine, these are specific implementations designed to map game calls directly to the SR host environment.

*   **Kernel32:** Memory management and thread synchronization (e.g., `CRITICAL_SECTION`).
*   **User32:** Window management and input event handling.
*   **GDI32/Wing32:** Legacy graphics operations used for UI elements.
*   **WinMM:** Low-level audio timing and `waveOut` functions.

Battle Isle 3 on Linux specifically requires **Wine** to host the `.exe.so` recompiled library [games/Battle Isle 3/release/linux/readme-Linux.txt:9](), while the Windows version runs as a native process.

**Sources:** [games/Battle Isle 3/SR-BI3/SDImidi.c:29-37](), [games/Battle Isle 3/release/linux/readme-Linux.txt:9]().

## Configuration and Input Files

### BI3.cfg
The game behavior is tuned via `BI3.cfg`, which is parsed by `ReadConfiguration` in `Game-Config.c` [games/Battle Isle 3/SR-BI3/Game-Config.c:55-65]().

| Key | Values | Description |
| :--- | :--- | :--- |
| `Intro_Play` | `yes/no` | Toggles intro cinematics [games/Battle Isle 3/release/linux/BI3.cfg:7](). |
| `Audio_MidiSubsystem` | `adlmidi`, `alsa`, etc. | Selects the MIDI backend [games/Battle Isle 3/release/linux/BI3.cfg:21](). |
| `Display_Width/Height` | `Integer` | Custom resolution override [games/Battle Isle 3/release/linux/BI3.cfg:38-39](). |
| `Patch_IncreaseMaxWindowSize`| `yes/no` | Allows larger windowed modes [games/Battle Isle 3/release/linux/BI3.cfg:48](). |

### SRW Input Files
The recompiler uses `.sci` files to handle specific binary patches and external procedure mappings for the three executables. These files (e.g., `instruction_replacements.sci`) ensure that self-modifying code or hardcoded Windows paths in the original binaries are replaced with calls to the modern runtime.

**Sources:** [games/Battle Isle 3/SR-BI3/Game-Config.c:118-200](), [games/Battle Isle 3/release/linux/BI3.cfg:1-50](), [SRW-games/Battle Isle 3/SRW-sdi_1r/x86/instruction_replacements.sci]().

---

# Page: Audio Subsystem

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-music-midiplugin.c](games/Albion/SR-Main/Albion-music-midiplugin.c)
- [games/Albion/SR-Main/Albion-music-midiplugin2.c](games/Albion/SR-Main/Albion-music-midiplugin2.c)
- [games/Albion/SR-Main/midi-plugins.h](games/Albion/SR-Main/midi-plugins.h)
- [games/Battle Isle 3/SR-BI3/SDImidi.c](games/Battle Isle 3/SR-BI3/SDImidi.c)
- [games/Battle Isle 3/SR-BI3/main.c](games/Battle Isle 3/SR-BI3/main.c)
- [games/Battle Isle 3/SR-BI3/midi-plugins.h](games/Battle Isle 3/SR-BI3/midi-plugins.h)
- [games/Warcraft/SR-War/Warcraft-music-midiplugin.c](games/Warcraft/SR-War/Warcraft-music-midiplugin.c)
- [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c](games/Warcraft/SR-War/Warcraft-music-midiplugin2.c)
- [games/Warcraft/SR-War/midi-plugins.h](games/Warcraft/SR-War/midi-plugins.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin2.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin2.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins.h](games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins.h](games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins.h)
- [midi-plugins/midi-plugins.h](midi-plugins/midi-plugins.h)
- [midi-plugins/xcom12/include/emu_x86.h](midi-plugins/xcom12/include/emu_x86.h)
- [midi-plugins/xcom12/src/dosbox_opl/opl.cpp](midi-plugins/xcom12/src/dosbox_opl/opl.cpp)

</details>



The Audio Subsystem provides a modular architecture for MIDI and digital audio playback across all recompiled games. Because the original games relied on a variety of DOS-era sound drivers (Miles Sound System, HMI, etc.), the runtime layer abstracts these into a plugin-based system. This allows the games to support modern backends like BASSMIDI, WildMIDI, ALSA, and Windows MIDI Services, as well as specialized emulators for OPL3 and Roland MT-32 hardware.

### High-Level Architecture

The system is divided into two primary plugin generations and a set of game-specific emulated drivers. Games load these plugins as dynamic libraries (`.so` or `.dll`) at runtime based on the user's configuration in the `.cfg` file.

Title: Audio Architecture Overview
```mermaid
graph TD
    subgraph "Game Runtime"
        G[Game Logic] --> |"MidiPlugin_Startup"| ML["Plugin Loader"]
        G --> |"MidiPlugin_MusicPlayer"| AT["Audio Thread / SDL_callback"]
    end

    subgraph "Plugin Interface v1 (midi-plugins)"
        ML --> |"initialize_midi_plugin"| P1["General MIDI Plugins"]
        P1 --> |"midi_plugin_functions"| AT
    end

    subgraph "Plugin Interface v2 (midi-plugins2)"
        ML --> |"midi_plugin2_initialize"| P2["Platform MIDI Plugins"]
        P2 --> |"midi_plugin2_functions"| AT
    end

    subgraph "Specialized Drivers"
        ML --> |"emu_x86"| P3["X-Com DOS Driver Plugins"]
    end

    P1 --- W[WildMIDI]
    P1 --- B[BASSMIDI]
    P1 --- A[ADLMIDI]
    
    P2 --- AL[ALSA]
    P2 --- WM[Windows MIDI]
    P2 --- CM[CoreMIDI]

    P3 --- OPL[Nuked OPL3]
    P3 --- MT[Munt MT-32]
```
**Sources:** [games/Battle Isle 3/SR-BI3/SDImidi.c:72-81](), [games/Albion/SR-Main/Albion-music-midiplugin.c:87-93](), [midi-plugins/midi-plugins.h:48-58]()

---

### Plugin Interfaces

The system utilizes two distinct interfaces to handle different audio output strategies.

#### 1. General MIDI Interface (v1)
The `midi_plugin_functions` struct defines a stream-based interface. The plugin is responsible for synthesizing MIDI data into PCM audio buffers, which the game then mixes or sends to the host audio device (usually via SDL2).

| Function | Purpose |
| :--- | :--- |
| `open_buffer` | Loads MIDI data from memory into the plugin. |
| `get_data` | Renders a chunk of PCM audio from the loaded MIDI. |
| `set_master_volume` | Adjusts the synthesis volume (0-127). |
| `rewind_midi` | Resets playback to the beginning for looping. |

**Sources:** [midi-plugins/midi-plugins.h:48-56](), [games/Battle Isle 3/SR-BI3/SDImidi.c:129-132]()

#### 2. Platform MIDI Interface (v2)
The `midi_plugin2_functions` interface is designed for native OS MIDI sequencers. Unlike v1, these plugins do not return PCM data; they send MIDI events directly to system ports (e.g., ALSA sequencer or Windows MIDI Mapper). This is primarily used for external hardware or system-level software synths.

**Sources:** [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c:132-157](), [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin2.c:250-280]()

---

### Plugin Categories

#### [General MIDI Plugins (WildMIDI, BASSMIDI, ADLMIDI)](#4.1)
These plugins implement the v1 interface. They are used when the user wants the game to handle its own synthesis using SoundFonts (`.sf2`), GUS patches, or OPL3 emulation. 
*   **WildMIDI:** Uses Gravis UltraSound patches.
*   **BASSMIDI:** Uses high-quality SoundFonts via the BASS library.
*   **ADLMIDI:** Provides OPL3 FM synthesis via libADLMIDI.

For details, see [General MIDI Plugins (WildMIDI, BASSMIDI, ADLMIDI)](#4.1).

#### [Platform MIDI Plugins (ALSA, Windows, CoreMIDI)](#4.2)
These plugins implement the v2 interface. They allow the recompiled games to communicate with the host operating system's MIDI infrastructure. They include features for MT-32 SysEx handling and "GM-on-MT32" mapping for games like X-Com that have specific Roland MT-32 soundtracks.

For details, see [Platform MIDI Plugins (ALSA, Windows, CoreMIDI)](#4.2).

#### [X-Com Game-Specific Audio Plugins (OPL3, MT-32, AWE32)](#4.3)
Unique to the X-Com recompiled binaries, these plugins utilize a lightweight 16-bit x86 emulator (`emu_x86`) to execute the original DOS `.ADV` or `.MDI` sound drivers. This ensures 100% bit-perfect reproduction of the original game's audio behavior, including specific OPL3 register writes and AWE32 initialization sequences.

For details, see [X-Com Game-Specific Audio Plugins (OPL3, MT-32, AWE32)](#4.3).

---

### Runtime Selection and Loading

At startup, the game runtime checks the `Game_MidiSubsystem` variable (derived from the configuration file) to determine which plugin to load.

Title: MIDI Plugin Selection Logic
```mermaid
graph LR
    Start["MidiPlugin_Startup"] --> Subsys{Game_MidiSubsystem}
    Subsys -->|1-10| V1["Load midi-plugins (v1)"]
    Subsys -->|11-23| V2["Load midi-plugins2 (v2)"]
    
    V1 --> Name1{Plugin ID}
    Name1 -->|1| WM1["midi-wildmidi"]
    Name1 -->|2| BM1["midi-bassmidi"]
    Name1 -->|3| AM1["midi-adlmidi"]
    
    V2 --> Platform{OS / ID}
    Platform -->|11/21| Win["midi2-windows"]
    Platform -->|12/22| Lin["midi2-alsa"]
    Platform -->|13/23| Mac["midi2-coremidi"]
```

**Sources:** [games/Warcraft/SR-War/Warcraft-music-midiplugin2.c:94-122](), [games/Battle Isle 3/SR-BI3/SDImidi.c:2038-2080]()

---

# Page: General MIDI Plugins (WildMIDI, BASSMIDI, ADLMIDI)

# General MIDI Plugins (WildMIDI, BASSMIDI, ADLMIDI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-music-midiplugin.c](games/Albion/SR-Main/Albion-music-midiplugin.c)
- [games/Albion/SR-Main/audio/pc.c](games/Albion/SR-Main/audio/pc.c)
- [games/Warcraft/SR-War/Warcraft-music-midiplugin.c](games/Warcraft/SR-War/Warcraft-music-midiplugin.c)
- [games/Warcraft/SR-War/audio/pc.c](games/Warcraft/SR-War/audio/pc.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.c](games/X-Com - Terror from the Deep/SR-Xcom2/Xcom-music-midiplugin.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/audio/pc.c](games/X-Com - Terror from the Deep/SR-Xcom2/audio/pc.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin.c](games/X-Com - Ufo Defense/SR-Xcom1/Xcom-music-midiplugin.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/audio/pc.c](games/X-Com - Ufo Defense/SR-Xcom1/audio/pc.c)
- [midi-plugins/midi-adlmidi.c](midi-plugins/midi-adlmidi.c)
- [midi-plugins/midi-bassmidi.c](midi-plugins/midi-bassmidi.c)
- [midi-plugins/midi-wildmidi.c](midi-plugins/midi-wildmidi.c)
- [midi-plugins/xcom12/mpsmusic-driver.c](midi-plugins/xcom12/mpsmusic-driver.c)
- [midi-plugins/xcom12/src/dosbox_opl/opl.cpp](midi-plugins/xcom12/src/dosbox_opl/opl.cpp)
- [midi-plugins/xcom12/src/emu_x86.c](midi-plugins/xcom12/src/emu_x86.c)
- [midi-plugins/xcom12/src/nuked_opl3/opl3.c](midi-plugins/xcom12/src/nuked_opl3/opl3.c)
- [midi-plugins/xcom12/src/nuked_opl3/opl3.h](midi-plugins/xcom12/src/nuked_opl3/opl3.h)
- [scaler-plugins/hqx/hqx-common-asm.S](scaler-plugins/hqx/hqx-common-asm.S)

</details>



This page documents the general-purpose MIDI plugins used to provide high-quality music synthesis across the recompiled games. These plugins implement a standardized interface that allows the game runtimes to load different synthesis backends (GUS patches, SoundFonts, or OPL3 emulation) at runtime based on user configuration.

## Overview and Plugin Interface

All general MIDI plugins are compiled as dynamic libraries (DLL/SO) and export a primary entrypoint `initialize_midi_plugin`. This function populates a `midi_plugin_functions` structure with function pointers that the game runtime uses to control playback.

### Key Data Structures

- **`midi_plugin_functions`**: Contains pointers to `open_file`, `open_buffer`, `get_data`, `rewind_midi`, `close_midi`, `set_master_volume`, and `shutdown_plugin` [midi-plugins/midi-adlmidi.c:236-242]().
- **`midi_plugin_parameters`**: Passed during initialization to provide configuration such as `sampling_rate`, `resampling_quality`, and paths to external data (SoundFonts, OPL3 banks) [midi-plugins/midi-adlmidi.c:212-231]().

### Plugin Initialization Flow

The diagram below illustrates how a plugin is initialized and how it maps internal logic to the standard interface.

**MIDI Plugin Initialization and Interface Mapping**
```mermaid
graph TD
    subgraph "Game Runtime Space"
        A["Load Plugin Library"] --> B["Call initialize_midi_plugin(rate, params, &functions)"]
    end

    subgraph "Plugin Code Space (Entity Space)"
        B --> C["initialize_midi_plugin"]
        C --> D["Setup Internal State (adl_handle, etc.)"]
        D --> E["Assign Function Pointers"]
        
        E --> F["functions->open_file = &open_file"]
        E --> G["functions->get_data = &get_data"]
        E --> H["functions->set_master_volume = &set_master_volume"]
    end

    subgraph "Backend Space"
        F -.-> I["Backend API (libADLMIDI / BASS / WildMIDI)"]
        G -.-> I
        H -.-> J["Master Volume SysEx"]
    end
```
Sources: [midi-plugins/midi-adlmidi.c:212-246](), [midi-plugins/midi-bassmidi.c:185-212](), [midi-plugins/midi-wildmidi.c:248-268]()

---

## 1. midi-wildmidi (GUS Patches)

The `midi-wildmidi` plugin utilizes the **WildMIDI** library to synthesize MIDI using Gravis UltraSound (GUS) patch files (`.pat`).

- **Initialization**: It initializes the WildMIDI library and checks for a valid configuration file [midi-plugins/midi-wildmidi.c:264-266]().
- **Resampling**: If the requested sampling rate exceeds 65535Hz, the plugin uses an internal `resampling_handle` to manage output via SpeexDSP [midi-plugins/midi-wildmidi.c:49-59]().
- **Data Flow**: `get_data` calls `WildMidi_GetOutput` to retrieve synthesized PCM data [midi-plugins/midi-wildmidi.c:188-216]().

Sources: [midi-plugins/midi-wildmidi.c:1-268]()

---

## 2. midi-bassmidi (SoundFont)

The `midi-bassmidi` plugin leverages the **BASS** and **BASSMIDI** libraries to provide SoundFont-based synthesis (`.sf2`).

- **SoundFont Loading**: At initialization, it searches for `.sf2` files in the local directory if no path is provided in `midi_plugin_parameters` [midi-plugins/midi-bassmidi.c:224-250]().
- **Volume Handling**: Unlike other plugins that use SysEx, this calls `BASS_MIDI_FontSetVolume` directly [midi-plugins/midi-bassmidi.c:89]().
- **Implementation**:
    - `open_file`: Uses `BASS_MIDI_StreamCreateFile` with `BASS_STREAM_DECODE` [midi-plugins/midi-bassmidi.c:103]().
    - `get_data`: Uses `BASS_ChannelGetData` to pull decoded PCM [midi-plugins/midi-bassmidi.c:141]().

Sources: [midi-plugins/midi-bassmidi.c:1-260]()

---

## 3. midi-adlmidi (OPL3 Emulation)

The `midi-adlmidi` plugin uses **libADLMIDI** to emulate the Yamaha YMF262 (OPL3) FM synthesis chip. This is particularly useful for authentic DOS-era sound.

### Master Volume via SysEx
Because libADLMIDI synthesizes FM audio, master volume is handled by sending a Real-Time Universal System Exclusive message to the internal player [midi-plugins/midi-adlmidi.c:57-71]().

```c
static void send_master_volume_sysex(void)
{
    ADL_UInt8 sysex[8];
    sysex[0] = 0xf0; // System Exclusive
    sysex[1] = 0x7f; // Real-Time
    sysex[3] = 0x04; // Device Control
    sysex[4] = 0x01; // Master Volume
    sysex[6] = adl_volume;
    sysex[7] = 0xf7; // End of SysEx
    adl_rt_systemExclusive(adl_handle, sysex, 8);
}
```
Sources: [midi-plugins/midi-adlmidi.c:57-71]()

### SpeexDSP Resampling Pipeline
When `USE_SPEEXDSP_RESAMPLER` is defined, the plugin can resample the OPL3 output to match the game's audio device rate.

**Data Flow: get_data with Resampling**
```mermaid
graph LR
    subgraph "Input Processing"
        A["get_data(size)"] --> B["Calculate num_to_read"]
    end

    subgraph "Synthesis"
        B --> C["adl_play()"]
        C --> D["Fill resample_samples buffer"]
    end

    subgraph "SpeexDSP"
        D --> E["speex_resampler_process_interleaved_int"]
        E --> F["Output to game buffer"]
    end
    
    subgraph "State Management"
        F --> G["Update resample_num_samples"]
        G --> H["Shift remaining samples"]
    end
```
Sources: [midi-plugins/midi-adlmidi.c:125-166]()

---

## 4. Internal OPL3 Emulators (Nuked & DOSBox)

Within the OPL3 ecosystem of the project, two primary emulators are used:
1. **Nuked OPL3**: A cycle-accurate emulator that replicates the bit-level behavior of the YMF262 chip [midi-plugins/xcom12/src/nuked_opl3/opl3.c:1-31]().
2. **DOSBox OPL**: A performance-oriented OPL2/OPL3 library [midi-plugins/xcom12/src/dosbox_opl/opl.cpp:1-18]().

### Nuked OPL3 Structure
The emulator tracks state via `opl3_chip`, `opl3_channel`, and `opl3_slot` structures [midi-plugins/xcom12/src/nuked_opl3/opl3.h:56-159](). It uses lookup tables like `logsinrom` and `exprom` for FM synthesis calculations [midi-plugins/xcom12/src/nuked_opl3/opl3.c:150-211]().

### Driver Selection
In X-Com specifically, these drivers are often wrapped in a small x86 emulator (`emu_x86.c`) to execute original DOS MIDI driver code while piping the output through the modern plugin interface [midi-plugins/xcom12/src/emu_x86.c:38-56]().

Sources: [midi-plugins/xcom12/src/nuked_opl3/opl3.c](), [midi-plugins/xcom12/src/dosbox_opl/opl.cpp](), [midi-plugins/xcom12/src/emu_x86.c]()

---

# Page: Platform MIDI Plugins (ALSA, Windows, CoreMIDI)

# Platform MIDI Plugins (ALSA, Windows, CoreMIDI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/midi-plugins2.h](games/Albion/SR-Main/midi-plugins2.h)
- [games/Battle Isle 3/SR-BI3/midi-plugins2.h](games/Battle Isle 3/SR-BI3/midi-plugins2.h)
- [games/Warcraft/SR-War/midi-plugins2.h](games/Warcraft/SR-War/midi-plugins2.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins2.h](games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins2.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins2.h](games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins2.h)
- [midi-plugins/komp-arm.sh](midi-plugins/komp-arm.sh)
- [midi-plugins/komp-arm64-macos.sh](midi-plugins/komp-arm64-macos.sh)
- [midi-plugins/komp-arm64-windows-MSVC.cmd](midi-plugins/komp-arm64-windows-MSVC.cmd)
- [midi-plugins/komp-arm64ec-windows-MSVC.cmd](midi-plugins/komp-arm64ec-windows-MSVC.cmd)
- [midi-plugins/komp-riscv64.sh](midi-plugins/komp-riscv64.sh)
- [midi-plugins/komp-x64-macos.sh](midi-plugins/komp-x64-macos.sh)
- [midi-plugins/komp-x64-windows-MSVC.cmd](midi-plugins/komp-x64-windows-MSVC.cmd)
- [midi-plugins/komp-x64-windows.cmd](midi-plugins/komp-x64-windows.cmd)
- [midi-plugins/komp-x64.sh](midi-plugins/komp-x64.sh)
- [midi-plugins/komp-x86-windows-MSVC.cmd](midi-plugins/komp-x86-windows-MSVC.cmd)
- [midi-plugins/komp-x86-windows.cmd](midi-plugins/komp-x86-windows.cmd)
- [midi-plugins/komp-x86.sh](midi-plugins/komp-x86.sh)
- [midi-plugins/midi-plugins2.h](midi-plugins/midi-plugins2.h)
- [midi-plugins/midi2-alsa.c](midi-plugins/midi2-alsa.c)
- [midi-plugins/midi2-common.h](midi-plugins/midi2-common.h)
- [midi-plugins/midi2-gm_on_mt32.h](midi-plugins/midi2-gm_on_mt32.h)
- [midi-plugins/midi2-windows.c](midi-plugins/midi2-windows.c)
- [midi-plugins/xcom12/src/emu_mt32.cpp](midi-plugins/xcom12/src/emu_mt32.cpp)

</details>



The **midi2** plugin family provides native operating system MIDI output for recompiled games. Unlike the software-synthesis plugins (e.g., WildMIDI, ADLMIDI), these plugins interface directly with host OS MIDI subsystems like **ALSA** (Linux), **WinMM/Windows MIDI Services** (Windows), and **Core MIDI** (macOS). They support advanced features including native Roland MT-32 hardware/emulation support and a "GM-on-MT32" translation layer.

## Plugin Interface: `midi_plugin2_initialize`

All platform plugins implement the version 2 MIDI plugin interface defined in `midi-plugins2.h`. This interface allows the game runtime to pass specific hardware-related parameters that were not present in the version 1 API used by software synthesizers.

### Key Data Structures
- **`midi_plugin2_parameters`**: Contains configuration for the backend, including `midi_device_name`, `midi_type` (0=GM, 1=MT-32, 2=GM-on-MT-32), and `mt32_delay` [midi-plugins/midi-plugins2.h:36-43]().
- **`midi_plugin2_functions`**: A table of function pointers (`play`, `pause`, `resume`, `halt`, `set_volume`, `set_loop_count`, `shutdown_plugin`) returned to the game engine [midi-plugins/midi-plugins2.h:45-53]().

### System-to-Code Mapping: Initialization Flow
The following diagram illustrates how the host system parameters are ingested by the plugin initialization routine.

**Title: MIDI2 Plugin Initialization Data Flow**
```mermaid
graph TD
    subgraph "Host Environment (Natural Language Space)"
        A["MIDI Device Name"]
        B["MT-32 Mode Selection"]
        C["Initial SysEx Data"]
    end

    subgraph "Code Entity Space (midi-plugins2.h)"
        D["midi_plugin2_parameters (struct)"]
        E["initialize_midi_plugin2 (function)"]
        F["midi_plugin2_functions (struct)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F -- "play()" --> G["OS-Specific MIDI Subsystem"]
```
Sources: [midi-plugins/midi-plugins2.h:36-57](), [midi-plugins/midi2-common.h:212-236]()

---

## ALSA Plugin (`midi2-alsa.c`)

The Linux implementation uses the **ALSA Sequencer API** (`snd_seq_t`). It supports port discovery and can automatically reconnect to devices if the target port is specified by name.

### Implementation Details
- **Event Preprocessing**: MIDI files are parsed and converted into a list of `midi_event_info` structures, where delta times are converted to absolute nanosecond timestamps [midi-plugins/midi2-alsa.c:45-61]().
- **Sequencer Queue**: Uses `snd_seq_alloc_named_queue` to manage timing [midi-plugins/midi2-alsa.c:67]().
- **MT-32 Delay**: Implements a specific delay calculation for MT-32 SysEx messages to prevent buffer overflows on real hardware, using `next_sysex_time` [midi-plugins/midi2-alsa.c:177-191]().

Sources: [midi-plugins/midi2-alsa.c:32-75](), [midi-plugins/midi2-alsa.c:119-198]()

---

## Windows Plugin (`midi2-windows.c`)

The Windows implementation supports both the legacy **Multimedia API (WinMM)** and modern **Windows MIDI Services**. It includes sophisticated device management via `cfgmgr32.h`.

### Key Features
- **Device Notifications**: Uses `CM_Register_Notification` with `CM_NOTIFY_FILTER` to detect when MIDI devices are added or removed from the system [midi-plugins/midi2-windows.c:63-65]().
- **Thread Optimization**: Utilizes the **Multimedia Class Scheduler Service (MMCSS)** via `AvSetMmThreadCharacteristicsW` to ensure high-priority MIDI timing [midi-plugins/midi2-windows.c:59-61]().
- **Stream API**: Employs `midiStreamOut` for precise scheduled playback of MIDI event buffers [midi-plugins/midi2-windows.c:98]().

### Code Mapping: Windows Notification Loop
This diagram bridges the OS notification events to the internal plugin state management.

**Title: Windows MIDI Device Notification Handling**
```mermaid
graph TD
    subgraph "Windows OS Events"
        CM["CM_NOTIFY_ACTION_DEVICEINTERFACEARRIVAL"]
        MM["MIM_CLOSE / MIM_OPEN"]
    end

    subgraph "midi2-windows.c Entities"
        N_CB["NotificationCallback (function)"]
        N_EV["notification_events (volatile int)"]
        P_PROC["ProcessNotifications (internal)"]
        H_STR["hStream (HMIDISTRM)"]
    end

    CM --> N_CB
    N_CB --> N_EV
    N_EV --> P_PROC
    P_PROC -- "If NOTIFY_REREGISTER" --> H_STR
```
Sources: [midi-plugins/midi2-windows.c:63-75](), [midi-plugins/midi2-windows.c:107-113]()

---

## MT-32 Support and GM-on-MT32 Conversion

A significant feature of the `midi2` family is the ability to play General MIDI (GM) music on Roland MT-32 hardware or emulators (like Munt). This is handled in `midi2-gm_on_mt32.h`.

### Conversion Logic
1. **Timbre Management**: The plugin maintains a `mt32_timb_data` array to track the 64 RAM timbres of the MT-32 [midi-plugins/midi2-gm_on_mt32.h:46-52]().
2. **LRU Allocation**: When a GM program change occurs, the plugin uses a Least Recently Used (LRU) algorithm to decide which MT-32 timbre slot to overwrite with a new GM-compatible instrument [midi-plugins/midi2-gm_on_mt32.h:87-88]().
3. **Rhythm Mapping**: GM drum notes are remapped to the MT-32 rhythm part using the `mt32_rhythm_setup` table [midi-plugins/midi2-gm_on_mt32.h:104-196]().
4. **Display Support**: The plugin can send SysEx messages to update the MT-32's LCD with custom text provided via `mt32_display_text` [midi-plugins/midi2-common.h:52-53]().

Sources: [midi-plugins/midi2-gm_on_mt32.h:31-88](), [midi-plugins/midi2-common.h:78-80](), [midi-plugins/midi2-common.h:224-235]()

---

## Build System Integration

The plugins are built as shared libraries (`.so` or `.dll`) using platform-specific scripts.

| Platform | Script | Compiler/Linker Flags |
| :--- | :--- | :--- |
| **Linux (x86)** | `komp-x86.sh` | `-lasound -lpthread` [midi-plugins/komp-x86.sh:29]() |
| **Windows (x86)** | `komp-x86-windows.cmd` | `-lwinmm` [midi-plugins/komp-x86-windows.cmd:30]() |
| **Windows (MSVC)** | `komp-x64-windows-MSVC.cmd` | `winmm.lib uuid.lib` [midi-plugins/komp-x64-windows-MSVC.cmd:34]() |
| **ARM (Linux)** | `komp-arm.sh` | `-lasound -lpthread` [midi-plugins/komp-arm.sh:29]() |

Sources: [midi-plugins/komp-x86.sh:29](), [midi-plugins/komp-x86-windows.cmd:30](), [midi-plugins/komp-x64-windows-MSVC.cmd:33-34](), [midi-plugins/komp-arm.sh:29]()

---

# Page: X-Com Game-Specific Audio Plugins (OPL3, MT-32, AWE32)

# X-Com Game-Specific Audio Plugins (OPL3, MT-32, AWE32)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [midi-plugins/midi-adlmidi.c](midi-plugins/midi-adlmidi.c)
- [midi-plugins/midi-bassmidi.c](midi-plugins/midi-bassmidi.c)
- [midi-plugins/midi-wildmidi.c](midi-plugins/midi-wildmidi.c)
- [midi-plugins/xcom12/mpsmusic-driver.c](midi-plugins/xcom12/mpsmusic-driver.c)
- [midi-plugins/xcom12/src/emu_x86.c](midi-plugins/xcom12/src/emu_x86.c)
- [midi-plugins/xcom12/src/munt-2.8/mt32emu/MemoryRegion.h](midi-plugins/xcom12/src/munt-2.8/mt32emu/MemoryRegion.h)
- [midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.cpp](midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.cpp)
- [midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.h](midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.h)
- [midi-plugins/xcom12/src/munt-2.8/mt32emu/SysexBuilder.h](midi-plugins/xcom12/src/munt-2.8/mt32emu/SysexBuilder.h)
- [midi-plugins/xcom12/src/munt-2.8/mt32emu/config.h](midi-plugins/xcom12/src/munt-2.8/mt32emu/config.h)
- [midi-plugins/xcom12/src/nuked_opl3/opl3.c](midi-plugins/xcom12/src/nuked_opl3/opl3.c)
- [midi-plugins/xcom12/src/nuked_opl3/opl3.h](midi-plugins/xcom12/src/nuked_opl3/opl3.h)
- [midi-plugins/xcom12/src/pcem_emu8k/sound_emu8k.c](midi-plugins/xcom12/src/pcem_emu8k/sound_emu8k.c)
- [scaler-plugins/hqx/hqx-common-asm.S](scaler-plugins/hqx/hqx-common-asm.S)

</details>



This section documents the specialized audio plugins developed for X-Com: UFO Defense and X-Com: Terror from the Deep. These plugins utilize a 16-bit x86 emulator to execute original DOS music drivers, ensuring bit-perfect behavior for the games' complex MIDI-to-FM and MIDI-to-PCM translation logic.

## Architecture Overview

The X-Com audio subsystem bridges modern MIDI commands to emulated legacy hardware. Unlike general-purpose MIDI plugins, these drivers load the original `DRIVERS.CAT` file from the game directory and execute the actual x86 code contained within using the `emu_x86` engine.

### System Data Flow

The following diagram illustrates how MIDI data flows from the game runtime into the emulated hardware pipelines.

**X-Com Audio Pipeline Architecture**
```mermaid
graph TD
    subgraph "Game Runtime"
        G["Game Engine"] -- "MIDI Commands" --> P["mpsmusic-driver.c"]
    end

    subgraph "x86 Emulation Layer"
        P -- "Initialize/Execute" --> E["emu_x86.c"]
        E -- "Load Driver" --> D["DRIVERS.CAT"]
    end

    subgraph "Synthesis Backends"
        E -- "OPL2/OPL3 I/O" --> OPL["nuked_opl3/opl3.c"]
        E -- "MT-32 SysEx/Notes" --> MT32["munt-2.8/mt32emu/Synth.cpp"]
        E -- "AWE32 Commands" --> AWE["pcem_emu8k/sound_emu8k.c"]
    end

    OPL -- "PCM Stream" --> S["SDL2 Audio"]
    MT32 -- "PCM Stream" --> S
    AWE -- "PCM Stream" --> S
```
Sources: `[midi-plugins/xcom12/mpsmusic-driver.c:1-223]()`, `[midi-plugins/xcom12/src/emu_x86.c:38-56]()`

---

## 16-bit x86 Emulator (`emu_x86`)

The core of these plugins is a lightweight 16-bit x86 emulator designed specifically to host real-mode DOS drivers.

### Implementation Details
*   **Memory Model**: The emulator provides a 64KB flat memory space `[midi-plugins/xcom12/src/emu_x86.c:176-179]()`. All segments (`CS`, `DS`, `ES`, `SS`) are mapped to the same base value `0x1000` to simplify 16-bit real-mode addressing `[midi-plugins/xcom12/src/emu_x86.c:191]()`.
*   **Register State**: Tracks standard 16-bit registers (`AX`, `BX`, `CX`, `DX`, `SI`, `DI`, `BP`, `SP`) and flags via the `x86` struct `[midi-plugins/xcom12/src/emu_x86.c:108-153]()`.
*   **Instruction Support**: Implements a subset of x86 instructions required by MicroProse audio drivers, including arithmetic (`op_addw`, `op_subw`), logic (`op_xorw`), and control flow `[midi-plugins/xcom12/src/emu_x86.c:77-106]()`.
*   **Interrupt Handling**: Intercepts `int 66h`, which is the standard vector used by MicroProse music drivers to communicate with the game engine `[midi-plugins/xcom12/src/emu_x86.c:145]()`.

### Key Functions
| Function | Purpose |
| :--- | :--- |
| `initialize()` | Allocates 64KB and sets up the initial CPU state `[midi-plugins/xcom12/src/emu_x86.c:174-195]()`. |
| `x86_get_flag_c()` | Calculates the Carry flag based on the last operation's result `[midi-plugins/xcom12/src/emu_x86.c:229-250]()`. |
| `loadfilebuffer()` | Loads the driver binary into the emulated memory at offset `0x100` `[midi-plugins/xcom12/src/emu_x86.c:197-204]()`. |

Sources: `[midi-plugins/xcom12/src/emu_x86.c:1-250]()`

---

## OPL3 Synthesis (`adlib-dosbox_opl`)

The OPL3 implementation uses the **Nuked OPL3** emulator, providing high-fidelity FM synthesis.

### Synthesis Pipeline
The engine simulates the YMF262 (OPL3) chip architecture, which consists of 18 channels and 36 slots (operators).

**Nuked OPL3 Internal Structure**
```mermaid
classDiagram
    class _opl3_chip {
        +opl3_channel channel[18]
        +opl3_slot slot[36]
        +uint32_t noise
        +int32_t mixbuff[4]
        +OPL3_WriteReg()
    }
    class _opl3_channel {
        +opl3_slot* slotz[2]
        +uint16_t f_num
        +uint8_t block
        +uint8_t fb
        +uint8_t con
    }
    class _opl3_slot {
        +uint32_t pg_phase
        +uint16_t eg_out
        +uint8_t reg_ar
        +uint8_t reg_dr
        +uint8_t reg_sl
        +uint8_t reg_rr
    }
    _opl3_chip *-- _opl3_channel
    _opl3_channel *-- _opl3_slot
```
Sources: `[midi-plugins/xcom12/src/nuked_opl3/opl3.h:56-159]()`

### Key Components
1.  **Phase Generator (PG)**: Calculates the sine wave position based on `f_num` and `block` (octave) `[midi-plugins/xcom12/src/nuked_opl3/opl3.h:83-84]()`.
2.  **Envelope Generator (EG)**: Manages the ADSR (Attack, Decay, Sustain, Release) volume levels `[midi-plugins/xcom12/src/nuked_opl3/opl3.h:63-68]()`.
3.  **Operator Functions**: Uses `logsinrom` `[midi-plugins/xcom12/src/nuked_opl3/opl3.c:150-183]()` and `exprom` `[midi-plugins/xcom12/src/nuked_opl3/opl3.c:189-211]()` tables to perform FM synthesis without expensive floating-point math.

---

## MT-32 Emulation (`mt32-munt`)

The MT-32 plugin integrates the **Munt** library to emulate the Roland MT-32, CM-32L, and LAPC-I modules.

### Memory Regions
The emulator mimics the MT-32's internal memory map, allowing the DOS driver to send SysEx messages to modify patches and system configuration.

| Region Type | Start Address | Description |
| :--- | :--- | :--- |
| `MR_PatchTemp` | `0x030000` | Temporary storage for active patches `[midi-plugins/xcom12/src/munt-2.8/mt32emu/MemoryRegion.h:97]()`. |
| `MR_System` | `0x100000` | System-wide settings (reverb, master tune) `[midi-plugins/xcom12/src/munt-2.8/mt32emu/MemoryRegion.h:117]()`. |
| `MR_Display` | `0x200000` | LCD display buffer `[midi-plugins/xcom12/src/munt-2.8/mt32emu/MemoryRegion.h:123]()`. |

### Synthesis Engine (`Synth.cpp`)
*   **Partial Management**: Tracks active "partials" (the basic building blocks of MT-32 sounds). It handles `onNoteOnIgnored` and `onPlayingPolySilenced` events when partial limits are reached `[midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.h:132-141]()`.
*   **ROM Handling**: Requires original Control and PCM ROMs to function. It supports multiple ROM versions, including `ctrl_mt32_1_04` through `ctrl_cm32ln_1_00` `[midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.cpp:109-124]()`.

Sources: `[midi-plugins/xcom12/src/munt-2.8/mt32emu/Synth.cpp:1-147]()`, `[midi-plugins/xcom12/src/munt-2.8/mt32emu/MemoryRegion.h:29-130]()`

---

## AWE32 Emulation (`awe32-emu8k`)

The AWE32 plugin utilizes the `emu8k` engine (sourced from PCem) to emulate the E-mu 8000 synthesis chip found on Sound Blaster AWE32 cards.

### Core Features
*   **Wavetable Synthesis**: Uses PCM samples stored in a SoundFont or ROM image to generate audio.
*   **Initialization**: The plugin is initialized via `initialize_midi_plugin`, which sets the sampling rate and loads the `awe32_rom_path` if provided in the configuration `[midi-plugins/xcom12/mpsmusic-driver.c:176-222]()`.
*   **Data Processing**: The `get_data` function invokes `emu_x86_getdata`, which runs the x86 driver to fill the hardware buffers and then reads the resulting PCM stream from the `emu8k` backend `[midi-plugins/xcom12/mpsmusic-driver.c:135-143]()`.

Sources: `[midi-plugins/xcom12/mpsmusic-driver.c:176-222]()`, `[midi-plugins/xcom12/src/emu_x86.c:51-56]()`

---

# Page: Scaler Plugins

# Scaler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR/SConstruct](SR/SConstruct)
- [SRW/SConstruct](SRW/SConstruct)
- [SRW/container_helpers.cpp](SRW/container_helpers.cpp)
- [scaler-plugins/komp-arm.sh](scaler-plugins/komp-arm.sh)
- [scaler-plugins/komp-x64-windows-MSVC.cmd](scaler-plugins/komp-x64-windows-MSVC.cmd)
- [scaler-plugins/komp-x64-windows.cmd](scaler-plugins/komp-x64-windows.cmd)
- [scaler-plugins/komp-x64.sh](scaler-plugins/komp-x64.sh)
- [scaler-plugins/komp-x86-windows-MSVC.cmd](scaler-plugins/komp-x86-windows-MSVC.cmd)
- [scaler-plugins/komp-x86-windows.cmd](scaler-plugins/komp-x86-windows.cmd)
- [scaler-plugins/komp-x86.sh](scaler-plugins/komp-x86.sh)
- [scaler-plugins/scaler-hqx.c](scaler-plugins/scaler-hqx.c)
- [scaler-plugins/scaler-xbrz.cpp](scaler-plugins/scaler-xbrz.cpp)
- [scaler-plugins/xbrz/Changelog.txt](scaler-plugins/xbrz/Changelog.txt)
- [scaler-plugins/xbrz/xbrz.cpp](scaler-plugins/xbrz/xbrz.cpp)
- [scaler-plugins/xbrz/xbrz.h](scaler-plugins/xbrz/xbrz.h)
- [scaler-plugins/xbrz/xbrz_config.h](scaler-plugins/xbrz/xbrz_config.h)
- [scaler-plugins/xbrz/xbrz_tools.h](scaler-plugins/xbrz/xbrz_tools.h)

</details>



The Scaler Plugin system provides a modular interface for visual enhancement in recompiled DOS games. These plugins allow the runtime to upscale low-resolution game frames (typically 320x200 or 640x480) using sophisticated edge-detection and interpolation algorithms before they are presented via SDL2.

## Plugin Interface

All scaler plugins must implement the interface defined in `scaler-plugins.h`. This C-based interface allows the game runtime to dynamically load plugins as shared libraries (`.dll` or `.so`) and invoke them without knowing the underlying algorithm details.

### The `scaler_plugin_functions` Structure
The primary handshake between the game and the plugin occurs via the `initialize_scaler_plugin` entry point, which populates a structure of function pointers.

| Function Pointer | Description |
| :--- | :--- |
| `scale` | The core routine that performs the upscaling of a source buffer to a destination buffer. |
| `get_maximum_scale_factor` | Returns the highest multiplier supported by the plugin (e.g., 4 for hqx, 6 for xBRZ). |
| `shutdown_plugin` | Cleans up any allocated resources or threads before the plugin is unloaded. |

### System Architecture Diagram
The following diagram illustrates the relationship between the Game Runtime, the Plugin Wrapper, and the specialized Scaling Engines.

**Scaler System Architecture**
```mermaid
graph TD
    subgraph "Game Runtime Space"
        A["Game_FrameBuffer"] -- "Invokes" --> B["scaler_plugin_functions"]
    end

    subgraph "Plugin Library (DLL/SO)"
        B -- "points to" --> C["initialize_scaler_plugin"]
        C -- "wraps" --> D["scale()"]
        
        subgraph "Scaling Engines"
            D -- "calls" --> E["hqx Engine (C/ASM)"]
            D -- "calls" --> F["xBRZ Engine (C++)"]
        end
    end

    style A stroke-width:2px
    style B stroke-dasharray: 5 5
```
**Sources:** [scaler-plugins/scaler-xbrz.cpp:52-68](), [scaler-plugins/scaler-xbrz.cpp:36-48]()

## Available Scalers

The project currently supports two major scaling algorithms, each optimized for different visual styles and performance profiles.

### hqx Scaler Plugin
The **hqx** (High Quality Magnification) plugin implements the hq2x, hq3x, and hq4x algorithms. It is highly optimized for performance, featuring platform-specific interpolation headers and a dedicated ARM NEON assembly path for handheld devices.

*   **Capabilities:** 2x, 3x, and 4x scaling.
*   **Implementation:** Written in C with assembly optimizations.
*   **Key Files:** `scaler-hqx.c`, `hqx-common.c`.
*   **For details, see [hqx Scaler Plugin](#5.1).**

### xBRZ Scaler Plugin
The **xBRZ** plugin is a "Scale by rules" filter that improves upon the xBR algorithm. It is designed to preserve small image features and supports much higher scaling factors than hqx.

*   **Capabilities:** 2x up to 6x scaling.
*   **Implementation:** Written in C++ with support for multi-threaded scaling via image slicing.
*   **Key Files:** `scaler-xbrz.cpp`, `xbrz/xbrz.cpp`, `xbrz/xbrz_config.h`.
*   **For details, see [xBRZ Scaler Plugin](#5.2).**

**Code-to-Entity Mapping**
```mermaid
classDiagram
    class scaler_plugin_functions {
        +scale_func scale
        +get_max_factor_func get_maximum_scale_factor
        +shutdown_func shutdown_plugin
    }
    class xbrz_engine {
        +xbrz::scale()
        +xbrz::SCALE_FACTOR_MAX
    }
    class hqx_engine {
        +hq2x_32()
        +hq3x_32()
        +hq4x_32()
    }
    scaler_plugin_functions ..> xbrz_engine : "wraps in scaler-xbrz.cpp"
    scaler_plugin_functions ..> hqx_engine : "wraps in scaler-hqx.c"
```
**Sources:** [scaler-plugins/scaler-xbrz.cpp:36-68](), [scaler-plugins/xbrz/xbrz.h:48-64]()

## Build and Deployment

Plugins are built separately from the main game executables using platform-specific scripts. These scripts handle the complexity of selecting the correct C++ standard (up to C++23 for xBRZ) and architecture-specific flags (SSE2 for x86/x64, NEON for ARM).

### Build Scripts
The project uses a variety of `komp-*` scripts to ensure compatibility across Windows, Linux, and macOS:
*   **Windows (MSVC):** `komp-x86-windows-MSVC.cmd`, `komp-x64-windows-MSVC.cmd` [scaler-plugins/komp-x86-windows-MSVC.cmd:1-34]()
*   **Windows (GCC/MinGW):** `komp-x86-windows.cmd`, `komp-x64-windows.cmd` [scaler-plugins/komp-x86-windows.cmd:1-40]()
*   **Linux/Unix:** `komp-x86.sh`, `komp-x64.sh`, `komp-arm.sh` [scaler-plugins/komp-arm.sh:1-41]()

### Runtime Configuration
The scaler is selected at runtime via the game's `.cfg` file under the `[Display]` section. The recompiled runtime loads the specified `.dll` or `.so` and initializes it before the main game loop starts.

**Sources:** [scaler-plugins/komp-x86-windows.cmd:12-35](), [scaler-plugins/komp-arm.sh:10-36]()

---

# Page: hqx Scaler Plugin

# hqx Scaler Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR/x64-support/asm_fs_mem.asm](SR/x64-support/asm_fs_mem.asm)
- [SR/x64-support/asm_inout.asm](SR/x64-support/asm_inout.asm)
- [SR/x64-support/asm_movmem.asm](SR/x64-support/asm_movmem.asm)
- [scaler-plugins/hqx/hq2x.c](scaler-plugins/hqx/hq2x.c)
- [scaler-plugins/hqx/hq3x.c](scaler-plugins/hqx/hq3x.c)
- [scaler-plugins/hqx/hq4x.c](scaler-plugins/hqx/hq4x.c)
- [scaler-plugins/hqx/hqx-common.c](scaler-plugins/hqx/hqx-common.c)
- [scaler-plugins/hqx/hqx-interp-alt.h](scaler-plugins/hqx/hqx-interp-alt.h)
- [scaler-plugins/hqx/hqx-interp.h](scaler-plugins/hqx/hqx-interp.h)
- [scaler-plugins/hqx/hqx-platform.h](scaler-plugins/hqx/hqx-platform.h)

</details>



The **hqx Scaler Plugin** provides a family of high-quality magnification algorithms (hq2x, hq3x, and hq4x) designed to enhance the visual quality of low-resolution DOS games. It functions by comparing adjacent pixels in YUV color space and applying specific interpolation patterns based on detected edges and gradients.

### Architecture Overview

The plugin is structured to provide a unified interface while allowing for platform-specific optimizations, particularly for SIMD-capable architectures like x86 (SSE2) and ARM (NEON).

| Component | Files | Description |
|:---|:---|:---|
| **Core Logic** | `hq2x.c`, `hq3x.c`, `hq4x.c` | Implementation of the 2x, 3x, and 4x scaling passes. |
| **Shared Infrastructure** | `hqx-common.c`, `hqx-common.h` | YUV conversion and pattern calculation logic. |
| **Interpolation Headers** | `hqx-interp.h`, `hqx-interp-alt.h` | Inline functions for pixel blending and color averaging. |
| **Platform Abstraction** | `hqx-platform.h` | Macro-based detection of CPU features (SSE2, ARMV6, ARMV7, ARMV8). |
| **ARM Optimization** | `hqx-common-asm.S` | Hand-optimized NEON assembly for pattern calculation. |

**Sources:** [scaler-plugins/hqx/hqx-platform.h:19-86](), [scaler-plugins/hqx/hqx-common.c:21-32]()

---

### Data Flow and Pipeline

The scaling process follows a specific pipeline to transform a source frame into a magnified output frame.

#### 1. YUV Conversion
The plugin first converts the source RGB32 buffer into a YUV format. This is handled by `convert_yuv_32` [scaler-plugins/hqx/hqx-common.c:124-149](). The conversion uses a simplified integer-based formula:
- $Y = (r + g + b) >> 2$
- $u = 128 + ((r - b) >> 2)$
- $v = 128 + ((-r + 2g - b) >> 3)$

#### 2. Pattern Calculation
The core of the hqx algorithm is the `calculate_pattern` function [scaler-plugins/hqx/hqx-common.c:155-194](). It examines a $3 \times 3$ grid of pixels around a target pixel. It calculates a bitmask (pattern) where each bit represents whether a neighbor pixel is "different" from the center pixel based on a YUV distance threshold (`trYUV`) [scaler-plugins/hqx/hqx-common.c:35-41]().

#### 3. Interpolation
Based on the generated pattern, the scaler selects an interpolation rule. These rules are implemented as macros (e.g., `PIXEL00_1M`, `PIXEL01_C`) in the scaler files [scaler-plugins/hqx/hq2x.c:92-139]().

#### Scaling Pipeline Diagram
```mermaid
graph TD
    subgraph "Input Processing"
        A["Source RGB32 Buffer"] --> B["convert_yuv_32()"]
        B --> C["YUV Buffer (dst)"]
    end

    subgraph "Edge Detection"
        C --> D["calculate_pattern()"]
        D --> E["Pattern Table (8-bit mask per pixel)"]
    end

    subgraph "Scaling Pass (hq2x/hq3x/hq4x)"
        E --> F["fill_dst()"]
        C --> F
        F --> G["Interpolation (hqx-interp.h)"]
        G --> H["Output Scaled Buffer"]
    end
```
**Sources:** [scaler-plugins/hqx/hqx-common.c:124-149](), [scaler-plugins/hqx/hqx-common.c:155-194](), [scaler-plugins/hqx/hq2x.c:143-163]()

---

### Platform-Specific Optimizations

The plugin utilizes SIMD instructions to accelerate the computationally expensive `yuv_diff` and interpolation operations.

#### x86 and x64 (SSE2)
On Intel/AMD platforms, `hqx-interp.h` uses `emmintrin.h` intrinsics. Functions like `Interp1` use `_mm_unpacklo_epi8` to expand 8-bit color components to 16-bit for arithmetic, then `_mm_packus_epi16` to saturate and pack them back [scaler-plugins/hqx/hqx-interp.h:43-55]().

#### ARM (NEON)
For ARMv7 and ARMv8, the plugin switches to `hqx-interp-alt.h`, which uses NEON intrinsics.
- **Interp5**: Uses `vhadd_u8` for efficient averaging [scaler-plugins/hqx/hqx-interp-alt.h:106-114]().
- **yuv_diff**: Uses `vabd_u8` (Absolute Difference) and `vmax_u8` to calculate color distance across multiple components simultaneously [scaler-plugins/hqx/hqx-common.c:61-71]().

#### Component Mapping Diagram
```mermaid
classDiagram
    class hqx_common {
        +convert_yuv_32()
        +calculate_pattern()
        +yuv_diff()
    }
    class hqx_interp {
        +Interp1(c1, c2)
        +Interp2(c1, c2, c3)
        +Interp5(c1, c2)
    }
    class hqx_platform {
        <<interface>>
        +X86SSE2
        +X64SSE2
        +ARMV8
        +ARMV7
    }

    hqx_common ..> hqx_platform : uses macros for path selection
    hqx_interp ..> hqx_platform : selects SSE2 vs NEON
    hq2x_c --> hqx_common : calls pattern logic
    hq2x_c --> hqx_interp : calls blending logic
```
**Sources:** [scaler-plugins/hqx/hqx-platform.h:22-80](), [scaler-plugins/hqx/hqx-interp.h:40-64](), [scaler-plugins/hqx/hqx-interp-alt.h:38-52]()

---

### Implementation Details: Interpolation Functions

The interpolation functions calculate new pixel values by weighted averaging of source pixels. The weights vary depending on the specific scaler (2x, 3x, or 4x).

| Function | Logical Operation | SSE2 Implementation | NEON Implementation |
|:---|:---|:---|:---|
| `Interp1` | $(c1 \times 3 + c2) / 4$ | `_mm_add_epi16` | `vadd_u16` + `vshrn_n_u16` |
| `Interp3` | $(c1 \times 7 + c2) / 8$ | `_mm_slli_epi16(c1, 3)` | `vshll_n_u8` |
| `Interp5` | $(c1 + c2) / 2$ | `_mm_srli_epi16(sum, 1)` | `vhadd_u8` |

**Sources:** [scaler-plugins/hqx/hqx-interp.h:40-118](), [scaler-plugins/hqx/hqx-interp-alt.h:38-114]()

### Memory Alignment
The plugin requires specific memory alignment for optimal SIMD performance. `hqx-platform.h` defines `ALIGNMENT` as 16 bytes for SSE2 and 8 bytes otherwise, providing the `ALIGNPTR` macro to ensure buffers are correctly positioned [scaler-plugins/hqx/hqx-platform.h:82-87]().

---

# Page: xBRZ Scaler Plugin

# xBRZ Scaler Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scaler-plugins/komp-arm.sh](scaler-plugins/komp-arm.sh)
- [scaler-plugins/komp-arm64-macos.sh](scaler-plugins/komp-arm64-macos.sh)
- [scaler-plugins/komp-riscv64.sh](scaler-plugins/komp-riscv64.sh)
- [scaler-plugins/komp-x64-windows.cmd](scaler-plugins/komp-x64-windows.cmd)
- [scaler-plugins/komp-x64.sh](scaler-plugins/komp-x64.sh)
- [scaler-plugins/komp-x86-windows.cmd](scaler-plugins/komp-x86-windows.cmd)
- [scaler-plugins/komp-x86.sh](scaler-plugins/komp-x86.sh)
- [scaler-plugins/scaler-xbrz.cpp](scaler-plugins/scaler-xbrz.cpp)
- [scaler-plugins/xbrz/Changelog.txt](scaler-plugins/xbrz/Changelog.txt)
- [scaler-plugins/xbrz/xbrz.cpp](scaler-plugins/xbrz/xbrz.cpp)
- [scaler-plugins/xbrz/xbrz.h](scaler-plugins/xbrz/xbrz.h)
- [scaler-plugins/xbrz/xbrz_config.h](scaler-plugins/xbrz/xbrz_config.h)
- [scaler-plugins/xbrz/xbrz_tools.h](scaler-plugins/xbrz/xbrz_tools.h)

</details>



The xBRZ scaler plugin provides high-quality image upscaling for the recompiled games, implementing the "Scale by Rules" algorithm. It supports scaling factors from 2x up to 6x and is designed for high performance on modern CPUs through multi-threading support and SIMD optimizations.

## Architecture Overview

The xBRZ plugin is composed of the core xBRZ algorithm implementation and a C++ wrapper that interfaces with the game runtime's plugin system.

### Core Components

| Component | File | Description |
| :--- | :--- | :--- |
| **Plugin Wrapper** | `scaler-xbrz.cpp` | Implements the `scaler_plugin_functions` interface to expose the scaler to the host application. |
| **Algorithm Core** | `xbrz/xbrz.cpp` | The main implementation of the xBRZ scaling logic, including pattern analysis and pixel blending. |
| **Configuration** | `xbrz/xbrz_config.h` | Defines the `ScalerCfg` structure with tuning parameters for color distance and direction thresholds. |
| **Utilities** | `xbrz/xbrz_tools.h` | Provides pixel manipulation helpers (RGB/ARGB conversion) and fallback scalers (Nearest Neighbor, Bilinear). |

### Data Flow and Entity Mapping

The following diagram illustrates how the plugin translates high-level scaling requests into the internal xBRZ algorithm execution.

**Plugin Interface Mapping**
```mermaid
graph TD
    subgraph "Host Application (Game Runtime)"
        A["Display_ExtraScalerThreads"] -- "Parallel Slices" --> B["scaler_plugin_functions::scale"]
    end

    subgraph "scaler-xbrz.cpp Wrapper"
        B --> C["scale() function"]
        C --> D["xbrz::scale()"]
    end

    subgraph "xbrz/xbrz.cpp Algorithm"
        D --> E["xbrz::ColorFormat::rgb"]
        D --> F["xbrz::ScalerCfg"]
        E --> G["Pattern Analysis"]
        F --> G
        G --> H["Pixel Blending"]
    end
```
Sources: [scaler-plugins/scaler-xbrz.cpp:36-39](), [scaler-plugins/xbrz/xbrz.h:60-64](), [scaler-plugins/xbrz/xbrz_config.h:27-34]()

## Implementation Details

### Plugin Initialization
The plugin entry point is `initialize_scaler_plugin` [scaler-plugins/scaler-xbrz.cpp:52](). During initialization, it performs a small "one-time buffer creation" by running a 2x scale on an 8x8 dummy buffer [scaler-plugins/scaler-xbrz.cpp:59-61](). This warms up internal structures to avoid latency during the first frame of gameplay. It then populates the `scaler_plugin_functions` struct with pointers to `scale`, `get_maximum_scale_factor`, and `shutdown_plugin` [scaler-plugins/scaler-xbrz.cpp:63-65]().

### The Scaling Process
The core scaling function `xbrz::scale` [scaler-plugins/xbrz/xbrz.h:60]() supports processing specific horizontal slices of the image defined by `yFirst` and `yLast`. This is critical for the project's multi-threaded rendering:
*   **Multi-threading:** The host application can divide the source frame into slices and call the scaler from multiple threads simultaneously, provided the `[yFirst, yLast)` ranges do not overlap [scaler-plugins/xbrz/xbrz.h:57-59]().
*   **Analysis Window:** The algorithm requires an additional 2 rows above and below the current slice for proper pattern analysis [scaler-plugins/xbrz/xbrz.h:52-53]().

### Algorithm Tuning
Tuning is managed via the `ScalerCfg` struct [scaler-plugins/xbrz/xbrz_config.h:27]():
*   `equalColorTolerance`: Threshold for determining if two colors are "similar" (default: 30) [scaler-plugins/xbrz/xbrz_config.h:29]().
*   `centerDirectionBias`: Weight for the center pixel during direction analysis (default: 4) [scaler-plugins/xbrz/xbrz_config.h:30]().
*   `dominantDirectionThreshold`: Threshold for identifying dominant edges (default: 3.6) [scaler-plugins/xbrz/xbrz_config.h:31]().

**Algorithm Internal Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        I["Source Pixels"] --> R["MatrixRotation"]
    end

    subgraph "Pattern Logic"
        R --> DA["Direction Analysis"]
        DA --> PC["Pattern Classification"]
    end

    subgraph "Output Generation"
        PC --> GB["gradientRGB / gradientARGB"]
        GB --> OM["OutputMatrix"]
    end
```
Sources: [scaler-plugins/xbrz/xbrz.cpp:161-185](), [scaler-plugins/xbrz/xbrz.cpp:189-207](), [scaler-plugins/xbrz/xbrz.cpp:91-137]()

## Optimization and Platform Support

The plugin is highly optimized for various architectures using SIMD intrinsics and compiler-specific flags.

### SIMD Acceleration
`xbrz.cpp` detects hardware capabilities at compile-time to enable specialized code paths:
*   **x86/x64:** Uses `SSE2` via `<emmintrin.h>` [scaler-plugins/xbrz/xbrz.cpp:76-77]().
*   **ARMv8 (AArch64):** Uses `NEON` via `<arm_neon.h>` [scaler-plugins/xbrz/xbrz.cpp:78-79]().
*   **ARMv6:** Uses SIMD32 via `<arm_acle.h>` if supported [scaler-plugins/xbrz/xbrz.cpp:80-82]().

### Compilation Pipeline
The build process uses scripts (e.g., `komp-x64.sh`, `komp-x86-windows.cmd`) that automatically detect the highest supported C++ standard (from C++11 up to C++23) available in the environment [scaler-plugins/komp-x64.sh:8-30]().

Specific compiler flags used for the `xbrz` core include:
*   `-ffast-math`: Enables aggressive floating-point optimizations [scaler-plugins/komp-x64.sh:34]().
*   `-fno-threadsafe-statics`: Reduces overhead for local static variables [scaler-plugins/komp-x64.sh:34]().
*   `-DNO_BUFFER_HEAP_ALLOCATION`: Forces the use of stack-based or pre-allocated buffers [scaler-plugins/komp-x64.sh:34]().
*   `-DNO_ALPHA_SUPPORT`: In this project's configuration, alpha support is often disabled to maximize performance for 8-bit DOS game assets [scaler-plugins/komp-x64.sh:34]().

### Utility Functions
`xbrz_tools.h` contains high-performance color conversion routines:
*   **Format Conversion:** `rgb555to888`, `rgb565to888`, and their inverses [scaler-plugins/xbrz/xbrz_tools.h:41-45]().
*   **Fallback Scalers:** If the xBRZ algorithm is not required, the file provides `nearestNeighborScale` [scaler-plugins/xbrz/xbrz_tools.h:60]() and `bilinearScale` [scaler-plugins/xbrz/xbrz_tools.h:113]() implementations.

Sources: [scaler-plugins/xbrz/xbrz.cpp:28-82](), [scaler-plugins/komp-x64.sh:32-34](), [scaler-plugins/xbrz/xbrz_tools.h:18-120]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/bssborder.csv](SR-games/Albion/SR/bssborder.csv)
- [SR-games/Albion/SR/compact_source.py](SR-games/Albion/SR/compact_source.py)
- [SR-games/Albion/SR/compact_source_arm.py](SR-games/Albion/SR/compact_source_arm.py)
- [SR/README.md](SR/README.md)
- [SR/SConstruct](SR/SConstruct)
- [SR/SR_defs.h](SR/SR_defs.h)
- [SR/SR_loader.c](SR/SR_loader.c)
- [SR/SR_vars.h](SR/SR_vars.h)
- [SRW/README.md](SRW/README.md)
- [SRW/SConstruct](SRW/SConstruct)
- [SRW/container_helpers.cpp](SRW/container_helpers.cpp)
- [games/Albion/SR-Main/Albion-music-xmiplayer.c](games/Albion/SR-Main/Albion-music-xmiplayer.c)
- [games/Albion/SR-Main/SConstruct](games/Albion/SR-Main/SConstruct)
- [games/Albion/smk_play/SConstruct](games/Albion/smk_play/SConstruct)
- [games/Septerra Core/SR-Septerra/SConstruct](games/Septerra Core/SR-Septerra/SConstruct)
- [games/Warcraft/SR-War/SConstruct](games/Warcraft/SR-War/SConstruct)
- [games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct](games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct)
- [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct](games/X-Com - Ufo Defense/SR-Xcom1/SConstruct)
- [scaler-plugins/komp-x64-windows-MSVC.cmd](scaler-plugins/komp-x64-windows-MSVC.cmd)
- [scaler-plugins/komp-x86-windows-MSVC.cmd](scaler-plugins/komp-x86-windows-MSVC.cmd)

</details>



The SR project utilizes an **SCons-based** build system to manage the compilation of its various components, including the recompiler tools, game-specific runtimes, and modular plugins. The system is designed for cross-platform support, handling differences between Windows (MSVC/MinGW), Linux (GCC/Clang), and various ARM-based handhelds like the Pyra or Pandora.

### Core Build Variables

Across all subprojects, a set of common build variables is used to control the compilation process. These are typically defined in `SConstruct` files and can be overridden via command-line arguments or a `custom.py` file.

| Variable | Type | Description |
| :--- | :--- | :--- |
| `device` | Enum | Target architecture/OS (e.g., `pc-linux`, `pc-windows`, `arm-linux`, `pc64-linux`). |
| `debug` | Enum | Debug level: `0` (Release), `1` (Debug symbols), `2` (Debug symbols + `__DEBUG__` define). |
| `llasm` | Bool | If `True`, compiles the [LLASM: Low-Level Assembly Intermediate Representation](#2.3) version instead of native assembly. |
| `ptrofs` | Bool | Enables 64-bit offset pointers (`PTROFS_64BIT`) for LLASM builds. |
| `speexdsp`| Enum | Enables `speexdsp` library for high-quality audio resampling. |
| `mingw` | Bool | Forces the use of the MinGW toolchain on Windows. |

**Sources:**
- [games/Septerra Core/SR-Septerra/SConstruct:27-40]()
- [games/Albion/SR-Main/SConstruct:27-39]()
- [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct:27-43]()

### Platform Detection Logic

The build system automatically detects the host platform if the `device` variable is not explicitly provided. It uses `env['PLATFORM']` and `os.uname()` to categorize the target into one of the supported device profiles.

```mermaid
graph TD
    Start["SConstruct Execution"] --> CheckDevice{"'device' set?"}
    CheckDevice -- "No" --> DetectOS{"Detect OS (env['PLATFORM'])"}
    DetectOS -- "win32" --> SetWin["device = 'pc-windows'"]
    DetectOS -- "darwin" --> DetectMac{"Check os.uname()[4]"}
    DetectMac -- "x86_64" --> SetMac64["device = 'pc64-darwin'"]
    DetectMac -- "arm64" --> SetMacArm["device = 'arm64-darwin'"]
    DetectOS -- "posix" --> DetectArch{"Check os.uname()[4]"}
    DetectArch -- "x86_64/amd64" --> SetLin64["device = 'pc64-linux'"]
    DetectArch -- "aarch64" --> SetLinArm64["device = 'arm64-linux'"]
    DetectArch -- "arm*" --> SetLinArm["device = 'arm-linux'"]
    CheckDevice -- "Yes" --> ApplySettings["Apply Device Settings"]
    SetWin --> ApplySettings
    SetLin64 --> ApplySettings
```

**Sources:**
- [games/Septerra Core/SR-Septerra/SConstruct:50-72]()
- [games/Albion/SR-Main/SConstruct:51-73]()

### Library Dependencies

The build system manages dependencies based on the target `device`. Common libraries include:
- **SDL2**: Used for windowing, input, and basic audio across all games [games/Septerra Core/SR-Septerra/SConstruct:135-136]().
- **mpg123 / libquicktime**: Used by Septerra Core for media playback [games/Septerra Core/SR-Septerra/SConstruct:135]().
- **SDL2_mixer**: Used by Albion and Warcraft for audio management [games/Albion/SR-Main/SConstruct:136]().
- **Judy**: An optional dependency for the recompiler tools (`SR` and `SRW`) to optimize internal mapping containers [SR/SConstruct:31-43]().

### Sub-script Composition

The project structure separates the recompiler tools, game runtimes, and plugins into distinct directories, each with its own `SConstruct` or compilation script.

1.  **Recompiler Tools**: `SR` (DOS) and `SRW` (Windows) use SCons to compile the recompiler engine, linking against `udis86` for disassembly [SR/SConstruct:81-85]().
2.  **Game Runtimes**: Located in `games/`, these scripts handle complex logic such as 64-bit memory mapping (using `-Wl,-Ttext-segment,0x10000000` to keep code in the lower 4GB) and architecture-specific assembly inclusion [games/Albion/SR-Main/SConstruct:158-167]().
3.  **Plugins**: Audio and scaler plugins often use shell scripts (`komp-*.sh`) or batch files (`komp-*.cmd`) for simplified compilation across multiple toolchains without requiring SCons globally for every small plugin [scaler-plugins/komp-x86-windows-MSVC.cmd:2-6]().

### Child Page Overview

For more detailed information on specific build configurations, refer to the following sub-pages:

*   **[Game Build Configuration](#6.1)**: Detailed breakdown of per-game `SConstruct` files, 64-bit address space constraints, and multi-executable handling (e.g., X-Com Geoscape vs. Tactical).
*   **[Recompiler and Plugin Build Scripts](#6.2)**: Technical details on building the `SR`/`SRW` tools and the cross-platform compilation scripts for audio and scaler plugins.

**Sources:**
- [games/Septerra Core/SR-Septerra/SConstruct:1-180]()
- [SR/SConstruct:1-86]()
- [scaler-plugins/komp-x86-windows-MSVC.cmd:1-34]()

---

# Page: Game Build Configuration

# Game Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [games/Albion/SR-Main/Albion-music-xmiplayer.c](games/Albion/SR-Main/Albion-music-xmiplayer.c)
- [games/Albion/SR-Main/SConstruct](games/Albion/SR-Main/SConstruct)
- [games/Albion/SR-Main/audio/SConscript](games/Albion/SR-Main/audio/SConscript)
- [games/Albion/SR-Main/display/SConscript](games/Albion/SR-Main/display/SConscript)
- [games/Albion/SR-Main/input/SConscript](games/Albion/SR-Main/input/SConscript)
- [games/Albion/SR-Main/input/pyra.c](games/Albion/SR-Main/input/pyra.c)
- [games/Albion/release/linux/Albion-setup.sh](games/Albion/release/linux/Albion-setup.sh)
- [games/Albion/smk_play/SConstruct](games/Albion/smk_play/SConstruct)
- [games/Septerra Core/SR-Septerra/SConstruct](games/Septerra Core/SR-Septerra/SConstruct)
- [games/Warcraft/SR-War/SConstruct](games/Warcraft/SR-War/SConstruct)
- [games/Warcraft/SR-War/audio/SConscript](games/Warcraft/SR-War/audio/SConscript)
- [games/Warcraft/SR-War/display/SConscript](games/Warcraft/SR-War/display/SConscript)
- [games/Warcraft/SR-War/input/SConscript](games/Warcraft/SR-War/input/SConscript)
- [games/Warcraft/SR-War/input/pyra.c](games/Warcraft/SR-War/input/pyra.c)
- [games/Warcraft/release/linux/Warcraft-setup.sh](games/Warcraft/release/linux/Warcraft-setup.sh)
- [games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct](games/X-Com - Terror from the Deep/SR-Xcom2/SConstruct)
- [games/X-Com - Terror from the Deep/release/linux/xcom2-setup.sh](games/X-Com - Terror from the Deep/release/linux/xcom2-setup.sh)
- [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct](games/X-Com - Ufo Defense/SR-Xcom1/SConstruct)
- [games/X-Com - Ufo Defense/release/linux/xcom1-setup.sh](games/X-Com - Ufo Defense/release/linux/xcom1-setup.sh)

</details>



The build system for the recompiled games is based on **SCons** and is designed to handle a wide variety of target architectures (x86, x64, ARM, ARM64, RISC-V) and operating systems (Linux, Windows, macOS). Each game directory contains an `SConstruct` file that manages architecture-specific object directories, library linking, and binary generation constraints.

## Architecture Selection and Object Management

The build system uses a `device` variable to determine the target platform. If not explicitly provided via the command line (e.g., `scons device=pc64-linux`), the script attempts to auto-detect the host environment using `env['PLATFORM']` and `os.uname()` [games/Septerra Core/SR-Septerra/SConstruct:50-69]().

### Target Architecture Mapping
| Device String | Architecture | OS | Binary Format |
| :--- | :--- | :--- | :--- |
| `pc-windows` | x86 (32-bit) | Windows | PE (.exe) |
| `pc-linux` | x86 (32-bit) | Linux | ELF |
| `pc64-linux` | x86_64 (64-bit) | Linux | ELF |
| `arm-linux` | ARM (32-bit) | Linux | ELF |
| `pyra` | ARM (32-bit) | Linux | ELF (Handheld optimized) |
| `arm64-darwin` | ARM64 | macOS | Mach-O |

Each architecture uses a specific subdirectory for its build artifacts (e.g., `x86/`, `x64/`, `arm/`, `llasm/`) to prevent object file collisions when cross-compiling for multiple targets in the same tree [games/Albion/SR-Main/SConstruct:139-210]().

### Code Entity Space: Architecture Selection
The following diagram illustrates how the `SConstruct` logic maps the `device` parameter to specific compiler flags and LLVM triples.

```mermaid
graph TD
    SCON["SConstruct Environment"] --> DEV_VAR["device Variable"]
    DEV_VAR -->|pc-linux| X86_32["-m32 / i686-unknown-linux-gnu"]
    DEV_VAR -->|pc64-linux| X86_64["-m64 / x86_64-unknown-linux-gnu"]
    DEV_VAR -->|arm-linux| ARM32["-EL / arm-linux-gnueabihf"]
    DEV_VAR -->|arm64-linux| ARM64["-m64 / aarch64-unknown-linux-gnu"]

    X86_64 --> PTROFS{prefer_ptrofs?}
    PTROFS -->|Yes| PIC_MODE["-fpie -DPTROFS_64BIT"]
    PTROFS -->|No| FIXED_BASE["-no-pie -Wl,-Ttext-segment,0x10000000"]

    subgraph "Compilers/Tools"
        X86_32 --- GCC["gcc/clang"]
        X86_64 --- GCC
        ARM32 --- LLVM["llasm -> llc"]
    end
```
**Sources:** [games/Septerra Core/SR-Septerra/SConstruct:131-190](), [games/Albion/SR-Main/SConstruct:132-195]()

## 64-bit Address Space Constraints

A significant challenge in static recompilation of 32-bit x86 binaries to 64-bit targets is the assumption of a 32-bit address space. The build system employs two primary strategies to handle this:

1.  **Fixed Image Base (`-Ttext-segment`)**: For standard 64-bit builds, the linker is instructed to map the executable at a low memory address (typically `0x10000000`) to ensure that pointers remain within the 32-bit range. The script checks for linker support of `-Ttext-segment` or `-Wl,--image-base` [games/Albion/SR-Main/SConstruct:158-167]().
2.  **Pointer Offsets (`PTROFS_64BIT`)**: If the `ptrofs` variable is enabled, the code is compiled with `-DPTROFS_64BIT`. This mode uses a base pointer and 32-bit offsets for all memory accesses, allowing the recompiled code to run anywhere in the 64-bit address space. This mode requires Position Independent Executables (`-fpie`) [games/Septerra Core/SR-Septerra/SConstruct:149-155]().

## Library Dependencies and Linking

The games link against several external libraries to provide the runtime environment:
*   **SDL2**: Core for video, input, and event handling [games/Septerra Core/SR-Septerra/SConstruct:135-136]().
*   **mpg123 / quicktime**: Used for audio/video decoding in games like Septerra Core [games/Septerra Core/SR-Septerra/SConstruct:135]().
*   **SpeexDSP**: Conditionally linked if `speexdsp=1` is passed to SCons, providing high-quality audio resampling [games/Albion/SR-Main/SConstruct:123-124]().
*   **SDL2_mixer**: Used for music and sound effect management in Albion and Warcraft [games/Albion/SR-Main/SConstruct:136]().

### Build Data Flow
The diagram below shows how source files are processed into the final executable.

```mermaid
graph LR
    SR_SRC["SR Source (.c/.cpp)"] --> CC["Compiler (GCC/Clang/CL)"]
    LL_SRC["LLASM Source (.llasm)"] --> LLASM_TOOL["llasm tool"]
    LLASM_TOOL --> LLVM_IR[".ll"]
    LLVM_IR --> LLC["llc (LLVM Compiler)"]
    LLC --> OBJ_LL["Object (.o/.obj)"]
    CC --> OBJ_C["Object (.o/.obj)"]
    
    OBJ_C --> LINK["Linker (ld/link)"]
    OBJ_LL --> LINK
    
    LIBS["Libraries (SDL2, mpg123, SpeexDSP)"] --> LINK
    LINK --> EXE["Final Executable"]
    
    subgraph "Architecture Subdirs"
        OBJ_C
        OBJ_LL
    end
```
**Sources:** [games/Septerra Core/SR-Septerra/SConstruct:131-210](), [games/Albion/SR-Main/SConstruct:230-260]()

## Multi-Executable and Handheld Targets

### X-Com Build Variants
The X-Com games (UFO Defense and Terror from the Deep) support compiling different parts of the game separately or as a "combined" binary. The `executable` variable selects between:
*   `combined`: Single binary containing all game logic.
*   `geoscape`: The strategic layer.
*   `tactical`: The combat layer.
*   `intro`: The cinematic introduction (UFO Defense only) [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct:40-42]().

### Pyra Handheld Support
The **Pyra** device target is a specialized ARM-linux build. It uses specific `SConscript` files for input handling that select `pyra.c` instead of `pc.c`, enabling support for the handheld's integrated controls and hardware-specific input mapping [games/Warcraft/SR-War/input/SConscript:25-28]().

### Resampling Quality
The SpeexDSP integration allows for high-quality audio resampling. When `USE_SPEEXDSP_RESAMPLER` is defined, the runtime (e.g., in Albion's XMI player) initializes `SpeexResamplerState` to handle audio output at different sample rates, governed by the `Game_ResamplingQuality` configuration [games/Albion/SR-Main/Albion-music-xmiplayer.c:31-33](), [games/Albion/SR-Main/Albion-music-xmiplayer.c:209-214]().

**Sources:**
*   **Septerra Core Build Logic**: [games/Septerra Core/SR-Septerra/SConstruct:27-190]()
*   **Albion Build Logic**: [games/Albion/SR-Main/SConstruct:27-210]()
*   **X-Com 1 Build Logic**: [games/X-Com - Ufo Defense/SR-Xcom1/SConstruct:27-52]()
*   **Pyra Input Logic**: [games/Warcraft/SR-War/input/SConscript:23-30]()
*   **SpeexDSP Implementation**: [games/Albion/SR-Main/Albion-music-xmiplayer.c:209-225]()

---

# Page: Recompiler and Plugin Build Scripts

# Recompiler and Plugin Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [SR/llasm-support/llasm_cpu.h](SR/llasm-support/llasm_cpu.h)
- [games/Albion/release/linux/Albion.sh](games/Albion/release/linux/Albion.sh)
- [games/Warcraft/release/linux/Warcraft.sh](games/Warcraft/release/linux/Warcraft.sh)
- [llasm/komp.sh](llasm/komp.sh)
- [midi-plugins/komp-arm.sh](midi-plugins/komp-arm.sh)
- [midi-plugins/komp-arm64-macos.sh](midi-plugins/komp-arm64-macos.sh)
- [midi-plugins/komp-arm64-windows-MSVC.cmd](midi-plugins/komp-arm64-windows-MSVC.cmd)
- [midi-plugins/komp-arm64ec-windows-MSVC.cmd](midi-plugins/komp-arm64ec-windows-MSVC.cmd)
- [midi-plugins/komp-riscv64.sh](midi-plugins/komp-riscv64.sh)
- [midi-plugins/komp-x64-macos.sh](midi-plugins/komp-x64-macos.sh)
- [midi-plugins/komp-x64-windows-MSVC.cmd](midi-plugins/komp-x64-windows-MSVC.cmd)
- [midi-plugins/komp-x64-windows.cmd](midi-plugins/komp-x64-windows.cmd)
- [midi-plugins/komp-x64.sh](midi-plugins/komp-x64.sh)
- [midi-plugins/komp-x86-windows-MSVC.cmd](midi-plugins/komp-x86-windows-MSVC.cmd)
- [midi-plugins/komp-x86-windows.cmd](midi-plugins/komp-x86-windows.cmd)
- [midi-plugins/komp-x86.sh](midi-plugins/komp-x86.sh)
- [midi-plugins/xcom12/src/emu_mt32.cpp](midi-plugins/xcom12/src/emu_mt32.cpp)
- [scaler-plugins/komp-arm.sh](scaler-plugins/komp-arm.sh)
- [scaler-plugins/komp-arm64-macos.sh](scaler-plugins/komp-arm64-macos.sh)
- [scaler-plugins/komp-x64-macos.sh](scaler-plugins/komp-x64-macos.sh)
- [scaler-plugins/komp-x64-windows.cmd](scaler-plugins/komp-x64-windows.cmd)
- [scaler-plugins/komp-x64.sh](scaler-plugins/komp-x64.sh)
- [scaler-plugins/komp-x86-windows.cmd](scaler-plugins/komp-x86-windows.cmd)
- [scaler-plugins/komp-x86.sh](scaler-plugins/komp-x86.sh)
- [scaler-plugins/scaler-xbrz.cpp](scaler-plugins/scaler-xbrz.cpp)
- [scaler-plugins/xbrz/Changelog.txt](scaler-plugins/xbrz/Changelog.txt)
- [scaler-plugins/xbrz/xbrz.cpp](scaler-plugins/xbrz/xbrz.cpp)
- [scaler-plugins/xbrz/xbrz.h](scaler-plugins/xbrz/xbrz.h)
- [scaler-plugins/xbrz/xbrz_config.h](scaler-plugins/xbrz/xbrz_config.h)
- [scaler-plugins/xbrz/xbrz_tools.h](scaler-plugins/xbrz/xbrz_tools.h)

</details>



This page documents the build infrastructure for the SR project's supporting tools and modular plugins. Unlike the main game runtimes which use SCons, the recompiler tools and plugins utilize a mix of SCons and specialized shell/batch scripts to handle diverse cross-platform compilation requirements across x86, x64, ARM, ARM64, RISC-V, and macOS.

## Tool Build System (SR, SRW, llasm)

The primary recompiler tools, **SR** (DOS) and **SRW** (Windows), are built using SCons to manage their dependencies on `udis86`. The **llasm** tool follows a simpler script-based approach for its compilation.

### llasm Build Script
The `llasm` compiler (written in D) is compiled using a simple shell script that invokes the `gdc` compiler.

| Script Path | Target | Compiler |
|:---|:---|:---|
| `llasm/komp.sh` | llasm binary | `gdc` |

**Sources:**
- `llasm/komp.sh`

---

## Plugin Compilation Scripts

Plugins (Audio and Scalers) are built as dynamic libraries (`.dll` or `.so`) using platform-specific scripts named `komp-[arch]-[os]`. These scripts handle complex logic such as detecting the maximum supported C++ standard for `xBRZ` or linking against specific architecture-optimized libraries.

### MIDI Plugin Build Logic
The MIDI plugins (WildMIDI, BASSMIDI, ADLMIDI, and X-Com specific drivers) support an optional `USE_SPEEXDSP` flag to enable high-quality resampling [midi-plugins/komp-x86-windows.cmd:3-25]().

#### Build Data Flow for X-Com Audio Plugins
The X-Com plugins (`adlib-dosbox_opl`, `mt32-munt`, `awe32-emu8k`) require a multi-stage compilation process involving an x86 emulator (`emu_x86.c`) and specific synthesis cores.

Title: X-Com Audio Plugin Compilation Flow
```mermaid
graph TD
    subgraph "Source Files"
        A["emu_x86.c"]
        B["mpsmusic-driver.c"]
        C1["opl.cpp (DOSBox)"]
        C2["opl3.c (Nuked)"]
        D["emu_mt32.cpp + mt32emu/"]
        E["emu_awe32.c + sound_emu8k.c"]
    end

    subgraph "Compilation Steps"
        S1["Compile emu_x86.c with -DDRIVER=ADLIB"]
        S2["Compile emu_x86.c with -DDRIVER=ROLAND"]
        S3["Compile emu_x86.c with -DDRIVER=EMU8000"]
    end

    subgraph "Output Binaries"
        O1["adlib-dosbox_opl.dll/so"]
        O2["mt32-munt.dll/so"]
        O3["awe32-emu8k.dll/so"]
    end

    A --> S1
    A --> S2
    A --> S3
    B --> O1
    B --> O2
    B --> O3
    C1 & C2 --> O1
    D --> O2
    E --> O3
    S1 --> O1
    S2 --> O2
    S3 --> O3
```
**Sources:**
- [midi-plugins/komp-x86-windows.cmd:32-77]()
- [midi-plugins/komp-x86.sh:31-76]()

### Scaler Plugin Build Logic
The scaler plugins (`hqx` and `xBRZ`) utilize different optimization paths. `hqx` often includes assembly files (`.S`) for ARM NEON [scaler-plugins/komp-arm.sh:4](), while `xBRZ` requires a feature-detection loop to determine the available C++ standard (C++11 through C++23) [scaler-plugins/komp-x86.sh:8-30]().

#### xBRZ Architecture Detection
The `xBRZ` source code uses preprocessor macros to select SIMD optimizations based on the architecture identified by the build script [scaler-plugins/xbrz/xbrz.cpp:28-82]().

Title: xBRZ SIMD Optimization Selection
```mermaid
graph LR
    subgraph "Build Script Environment"
        ARCH["Architecture Flag (-m32, -m64, arm)"]
    end

    subgraph "Code Entity: xbrz.cpp"
        V8["#define ARMV8"]
        V6["#define ARMV6"]
        X64["#define X64SSE2"]
        X86["#define X86SSE2"]
    end

    subgraph "Intrinsics Headers"
        NEON["arm_neon.h"]
        SSE["emmintrin.h"]
        ACLE["arm_acle.h"]
    end

    ARCH -- "aarch64" --> V8
    ARCH -- "x86_64" --> X64
    ARCH -- "i386" --> X86
    V8 --> NEON
    X64 --> SSE
    X86 --> SSE
    V6 --> ACLE
```
**Sources:**
- [scaler-plugins/xbrz/xbrz.cpp:28-82]()
- [scaler-plugins/komp-x86-windows.cmd:11-35]()

---

## Platform Support Matrix

The following table summarizes the compilation scripts available for plugins:

| Platform | MIDI Script | Scaler Script | Key Compilers/Flags |
|:---|:---|:---|:---|
| **Windows x86** | `komp-x86-windows.cmd` | `komp-x86-windows.cmd` | `gcc -m32`, `g++` |
| **Windows x64** | `komp-x64-windows.cmd` | `komp-x64-windows.cmd` | `gcc -m64`, `g++` |
| **Windows MSVC**| `komp-x64-windows-MSVC.cmd` | N/A | `cl.exe`, `link.exe` |
| **Linux x86** | `komp-x86.sh` | `komp-x86.sh` | `cc -m32`, `-fpic` |
| **Linux x64** | `komp-x64.sh` | `komp-x64.sh` | `cc -m64`, `-fpic` |
| **Linux ARM** | `komp-arm.sh` | `komp-arm.sh` | `cc`, `-march=armv7-a` |
| **macOS x64** | `komp-x64-macos.sh` | `komp-x64-macos.sh` | `cc -arch x86_64` |
| **macOS ARM64** | `komp-arm64-macos.sh` | `komp-arm64-macos.sh` | `cc -arch arm64` |

### Special Build Considerations
1.  **Visibility**: Linux/macOS scripts use `-fvisibility=hidden` to ensure only the plugin entry points (defined in `.def` files for Windows) are exported [midi-plugins/komp-x86.sh:26-29]().
2.  **Static Linking**: Windows scripts often use `-static-libgcc` and `-static-libstdc++` to reduce external dependencies for the `.dll` files [midi-plugins/komp-x86-windows.cmd:27-30]().
3.  **Munt MT-32**: The Munt library compilation involves stripping specific objects like `FileStream.o` and `MidiStreamParser.o` that are not required for the plugin implementation [midi-plugins/komp-x86-windows.cmd:55]().

**Sources:**
- [midi-plugins/komp-x86-windows.cmd:27-30]()
- [midi-plugins/komp-x86.sh:26-29]()
- [midi-plugins/komp-x86-windows.cmd:55]()
- [scaler-plugins/komp-arm.sh:1-41]()
- [midi-plugins/komp-x64-windows-MSVC.cmd:1-34]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SR-games/README.md](SR-games/README.md)
- [SRW-games/README.md](SRW-games/README.md)
- [games/Albion/SR-Main/Game_config.c](games/Albion/SR-Main/Game_config.c)
- [games/Albion/SR-Main/Game_vars.h](games/Albion/SR-Main/Game_vars.h)
- [games/Albion/release/linux/Albion.cfg](games/Albion/release/linux/Albion.cfg)
- [games/Albion/release/windows/Albion.cfg](games/Albion/release/windows/Albion.cfg)
- [games/README.md](games/README.md)
- [games/Warcraft/SR-War/Game_config.c](games/Warcraft/SR-War/Game_config.c)
- [games/Warcraft/SR-War/Game_vars.h](games/Warcraft/SR-War/Game_vars.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_config.c](games/X-Com - Terror from the Deep/SR-Xcom2/Game_config.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/Game_vars.h](games/X-Com - Terror from the Deep/SR-Xcom2/Game_vars.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_config.c](games/X-Com - Ufo Defense/SR-Xcom1/Game_config.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/Game_vars.h](games/X-Com - Ufo Defense/SR-Xcom1/Game_vars.h)
- [llasm/README.md](llasm/README.md)
- [midi-plugins/README.md](midi-plugins/README.md)
- [pycfg/README.md](pycfg/README.md)
- [pycfg/pycfg.py](pycfg/pycfg.py)
- [scaler-plugins/README.md](scaler-plugins/README.md)

</details>



The configuration system provides a unified mechanism for users to customize the behavior of recompiled games. Each game uses a plain-text `.cfg` file to manage settings for display, audio, input, and game-specific enhancements. The system is designed to be human-readable while also supporting programmatic access via the `pycfg` utility.

### System Overview

At startup, the game runtime invokes `Game_ReadConfig` to parse the configuration file [games/Albion/SR-Main/Game_config.c:52-53](). This function iterates through the file, identifies key-value pairs separated by `=`, and updates the global runtime variables defined in `Game_vars.h` [games/Albion/SR-Main/Game_vars.h:51-135]().

The configuration system bridges the gap between the recompiled original game logic and the modern host environment provided by SDL2 and the various MIDI and scaler plugins.

#### Logic Flow: Configuration Loading
```mermaid
graph TD
    subgraph "Filesystem"
        CFG["Game.cfg File"]
    end

    subgraph "Game Runtime (C/C++)"
        RC["Game_ReadConfig()"]
        VAR["Global Variables (Game_vars.h)"]
        
        subgraph "Subsystem Parsers"
            P_DISP["Config_Display()"]
            P_AUD["Config_Audio()"]
            P_INP["Config_Input()"]
        end
    end

    CFG -->|Read Line| RC
    RC -->|Tokenize| P_DISP
    RC -->|Tokenize| P_AUD
    RC -->|Tokenize| P_INP
    
    P_DISP -->|Update| VAR
    P_AUD -->|Update| VAR
    P_INP -->|Update| VAR
```
**Sources:** [games/Albion/SR-Main/Game_config.c:52-108](), [games/Albion/SR-Main/Game_vars.h:51-135]()

---

### Configuration File Format

The `.cfg` files use a simple `Key=Value` format with support for `#` comments [games/Albion/release/windows/Albion.cfg:1-6](). Settings are generally grouped into logical categories:

*   **Display:** Controls resolution (`Display_ScaledWidth`), fullscreen mode, and scaling algorithms (hqx, xBRZ) [games/Albion/release/windows/Albion.cfg:50-60]().
*   **Audio:** Configures sample rates, buffer sizes, and the MIDI subsystem (e.g., `adlmidi`, `wildmidi`, `nativewindows`) [games/Albion/release/windows/Albion.cfg:22-32]().
*   **Input:** Manages game controller support and key remapping (e.g., `Keys_WSAD`) [games/Albion/release/windows/Albion.cfg:95-106]().
*   **Game-Specific:** Unique settings such as `Intro=on/off` or Albion's `Display_Enhanced_3D_Rendering` [games/Albion/release/windows/Albion.cfg:4-6, 53-55]().

For a full list of keys and valid values, see **[Configuration File Format](#7.1)**.

**Sources:** [games/Albion/release/windows/Albion.cfg:1-111](), [games/Albion/SR-Main/Game_config.c:109-210]()

---

### pycfg: GTK Configuration Utility

`pycfg` is a Python-based graphical utility (supporting both Python 2 and 3) that provides a user-friendly interface for editing configuration files without manual text editing [pycfg/pycfg.py:1-2](). It uses GTK+ (via `pygtk` or `gi.repository`) to render a tabbed interface [pycfg/pycfg.py:31-62]().

The utility is built around the `ConfigEntry` class, which defines data types for every setting, including `ListOfValues` (e.g., `on/off`) and `IntegerRange` [pycfg/pycfg.py:64-84](). This ensures that users can only select valid options supported by the game runtime.

#### Logic Flow: pycfg Architecture
```mermaid
graph TD
    subgraph "GUI Layer (GTK)"
        GUI["ConfigGUI (Notebook Tabs)"]
    end

    subgraph "Data Management"
        CF["ConfigFile Class"]
        CE["ConfigEntry Class"]
    end

    subgraph "I/O Layer"
        READ["ReadConfigFile()"]
        WRITE["WriteConfigFile()"]
    end

    GUI <-->|Get/Set Value| CE
    CF *-- CE
    READ -->|Parse| CF
    CF -->|Serialize| WRITE
```
**Sources:** [pycfg/pycfg.py:64-84, 147-151, 600-610]()

For details on the utility's implementation and platform requirements, see **[pycfg: GTK Configuration Utility](#7.2)**.

**Sources:** [pycfg/pycfg.py:1-191](), [README.md:46-47]()

---

# Page: Configuration File Format

# Configuration File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SRW-games/Battle Isle 3/SRW-sdi_1r/llasm/instruction_replacements.sci](SRW-games/Battle Isle 3/SRW-sdi_1r/llasm/instruction_replacements.sci)
- [SRW-games/Battle Isle 3/SRW-sdi_1r/x86/instruction_replacements.sci](SRW-games/Battle Isle 3/SRW-sdi_1r/x86/instruction_replacements.sci)
- [games/Albion/SR-Main/Game_config.c](games/Albion/SR-Main/Game_config.c)
- [games/Albion/SR-Main/Game_vars.h](games/Albion/SR-Main/Game_vars.h)
- [games/Albion/release/linux/Albion.cfg](games/Albion/release/linux/Albion.cfg)
- [games/Albion/release/windows/Albion.cfg](games/Albion/release/windows/Albion.cfg)
- [games/Battle Isle 3/SR-BI3/BBAVI.c](games/Battle Isle 3/SR-BI3/BBAVI.c)
- [games/Battle Isle 3/SR-BI3/Game-Config.c](games/Battle Isle 3/SR-BI3/Game-Config.c)
- [games/Battle Isle 3/SR-BI3/Game-Config.h](games/Battle Isle 3/SR-BI3/Game-Config.h)
- [games/Battle Isle 3/SR-BI3/Game-Display.c](games/Battle Isle 3/SR-BI3/Game-Display.c)
- [games/Battle Isle 3/SR-BI3/Game-Display.h](games/Battle Isle 3/SR-BI3/Game-Display.h)
- [games/Battle Isle 3/SR-BI3/llasm/X86_FS_mem.c](games/Battle Isle 3/SR-BI3/llasm/X86_FS_mem.c)
- [games/Battle Isle 3/SR-BI3/llasm/sdi_1r/extern.llinc](games/Battle Isle 3/SR-BI3/llasm/sdi_1r/extern.llinc)
- [games/Battle Isle 3/SR-BI3/x86/sdi_1r/extern.inc](games/Battle Isle 3/SR-BI3/x86/sdi_1r/extern.inc)
- [games/Septerra Core/SR-Septerra/Game-Config.c](games/Septerra Core/SR-Septerra/Game-Config.c)
- [games/Septerra Core/SR-Septerra/Game-Config.h](games/Septerra Core/SR-Septerra/Game-Config.h)
- [games/Septerra Core/SR-Septerra/Game-Main.c](games/Septerra Core/SR-Septerra/Game-Main.c)
- [games/Septerra Core/SR-Septerra/WinApi-ddraw.c](games/Septerra Core/SR-Septerra/WinApi-ddraw.c)
- [games/Septerra Core/SR-Septerra/WinApi-user32.c](games/Septerra Core/SR-Septerra/WinApi-user32.c)
- [games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm](games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm)
- [games/Septerra Core/release/linux/Septerra.cfg](games/Septerra Core/release/linux/Septerra.cfg)
- [games/Septerra Core/release/windows/Septerra.cfg](games/Septerra Core/release/windows/Septerra.cfg)
- [games/Warcraft/SR-War/Game_config.c](games/Warcraft/SR-War/Game_config.c)
- [games/Warcraft/SR-War/Game_vars.h](games/Warcraft/SR-War/Game_vars.h)
- [games/Warcraft/release/linux/Warcraft.cfg](games/Warcraft/release/linux/Warcraft.cfg)
- [games/Warcraft/release/linux/arm-aarch64/readme-Linux.txt](games/Warcraft/release/linux/arm-aarch64/readme-Linux.txt)
- [games/Warcraft/release/linux/armv7-gnueabihf/readme-Linux.txt](games/Warcraft/release/linux/armv7-gnueabihf/readme-Linux.txt)
- [games/Warcraft/release/linux/readme-Linux.txt](games/Warcraft/release/linux/readme-Linux.txt)
- [games/Warcraft/release/linux/riscv64/readme-Linux.txt](games/Warcraft/release/linux/riscv64/readme-Linux.txt)
- [games/Warcraft/release/linux/x64/readme-Linux.txt](games/Warcraft/release/linux/x64/readme-Linux.txt)
- [games/Warcraft/release/macos/Warcraft.cfg](games/Warcraft/release/macos/Warcraft.cfg)
- [games/Warcraft/release/macos/arm-aarch64/readme-MacOS.txt](games/Warcraft/release/macos/arm-aarch64/readme-MacOS.txt)
- [games/Warcraft/release/macos/launcher/launcher.m](games/Warcraft/release/macos/launcher/launcher.m)
- [games/Warcraft/release/macos/readme-MacOS.txt](games/Warcraft/release/macos/readme-MacOS.txt)
- [games/Warcraft/release/windows/Warcraft.cfg](games/Warcraft/release/windows/Warcraft.cfg)
- [games/Warcraft/release/windows/Warcraft.cmd](games/Warcraft/release/windows/Warcraft.cmd)
- [games/Warcraft/release/windows/readme-Windows.txt](games/Warcraft/release/windows/readme-Windows.txt)
- [games/X-Com - Terror from the Deep/release/linux/Ufo.cfg](games/X-Com - Terror from the Deep/release/linux/Ufo.cfg)
- [games/X-Com - Terror from the Deep/release/windows/Ufo.cfg](games/X-Com - Terror from the Deep/release/windows/Ufo.cfg)
- [games/X-Com - Ufo Defense/release/linux/Ufo.cfg](games/X-Com - Ufo Defense/release/linux/Ufo.cfg)
- [games/X-Com - Ufo Defense/release/windows/Ufo.cfg](games/X-Com - Ufo Defense/release/windows/Ufo.cfg)

</details>



The SR project uses plain-text `.cfg` files to manage runtime parameters for recompiled games. These files allow users to configure display resolution, audio backends, input mapping, and game-specific patches without modifying the binary. Each game has its own configuration file (e.g., `Albion.cfg`, `Ufo.cfg`, `Septerra.cfg`, `Warcraft.cfg`).

## Configuration Lifecycle

The configuration is loaded at the very beginning of the application lifecycle, typically within the `main` function of the game's C wrapper.

### Initialization Flow
1. **Entry Point**: The `main` function calls `ReadConfiguration` (or `Game_ReadConfig` in some titles) before initializing the recompiled game logic [games/Septerra Core/SR-Septerra/Game-Main.c:217-217]().
2. **File Selection**: The system checks for a `--config-file` command-line argument. If absent, it defaults to a hardcoded filename like `Septerra.cfg` [games/Septerra Core/SR-Septerra/Game-Config.c:109-138]().
3. **Parsing**: The file is read line-by-line. Lines starting with `#` are treated as comments. Parameters are expected in `Key=Value` format [games/Septerra Core/SR-Septerra/Game-Config.c:142-170]().
4. **Variable Assignment**: Parsed values are stored in global configuration variables (e.g., `Display_Mode`, `Audio_SampleRate`) defined in `Game-Config.h` or `Game_vars.h` [games/Septerra Core/SR-Septerra/Game-Config.h:34-71]().

### Configuration Data Flow
The following diagram illustrates how the configuration subsystem bridges the text file to internal code entities.

**Configuration Parsing and Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (.cfg file)"
        CFG_FILE["Septerra.cfg / Albion.cfg"]
        K_DISP["Display_Mode=fullscreen"]
        K_AUDIO["Audio_MIDI_Subsystem=adlmidi"]
    end

    subgraph "Code Entity Space (C Runtime)"
        FUNC_READ["ReadConfiguration()"]
        VAR_DISP["Display_Mode (int)"]
        VAR_AUDIO["Audio_MIDI_Subsystem (plugin)"]
        FUNC_MAIN["main()"]
    end

    CFG_FILE -->|fopen/fscanf| FUNC_READ
    K_DISP -->|strcasecmp| FUNC_READ
    K_AUDIO -->|strcasecmp| FUNC_READ
    
    FUNC_MAIN -->|Calls| FUNC_READ
    FUNC_READ -->|Updates| VAR_DISP
    FUNC_READ -->|Updates| VAR_AUDIO
```
Sources: [games/Septerra Core/SR-Septerra/Game-Config.c:62-170](), [games/Septerra Core/SR-Septerra/Game-Main.c:171-217]()

---

## Supported Keys by Subsystem

### Display Subsystem
These keys control the SDL2 window and rendering pipeline.

| Key | Valid Values | Default | Description |
|:---|:---|:---|:---|
| `Display_Mode` | `window`, `desktop`, `fullscreen` | `window` | `0`: Window, `1`: Desktop res, `2`: Exclusive [games/Septerra Core/SR-Septerra/Game-Config.c:215-229]() |
| `Display_Width` | Integer (min 640) | 640 | Physical window width [games/Septerra Core/SR-Septerra/Game-Config.c:241-249]() |
| `Display_Height` | Integer (min 480) | 480 | Physical window height [games/Septerra Core/SR-Septerra/Game-Config.c:250-258]() |
| `Display_VSync` | `on`, `off` | `on` | Enable/Disable vertical synchronization [games/Septerra Core/SR-Septerra/Game-Config.c:230-240]() |
| `Display_Scaling` | `basic`, `basicnb`, `advanced` | `basic` | `basic`: Bilinear, `nb`: Nearest Neighbor [games/Albion/release/windows/Albion.cfg:57-57]() |
| `Display_IntegerScaling`| `yes`, `no` | `no` | Scale only by integer factors [games/Septerra Core/SR-Septerra/Game-Config.c:283-293]() |

### Audio Subsystem
Configures the SDL_AudioSpec and selects MIDI backends.

| Key | Valid Values | Default | Description |
|:---|:---|:---|:---|
| `Audio_SampleRate` | Integer (Hz) | `0` (Auto) | Frequency (e.g., 44100) [games/Septerra Core/SR-Septerra/Game-Config.c:305-314]() |
| `Audio_BufferSize` | Power of 2 | `0` (Auto) | Buffer size in samples (e.g., 1024, 2048) [games/Septerra Core/SR-Septerra/Game-Config.c:315-324]() |
| `Audio_MIDI_Subsystem` | `adlmidi`, `wildmidi`, `bassmidi`, `alsa`, `nativewindows` | Varies | Selects the MIDI plugin to load [games/Albion/release/windows/Albion.cfg:28-28]() |
| `Audio_OPL3_Emulator` | `fast`, `precise` | `precise` | `fast`: DOSBox, `precise`: Nuked OPL3 [games/Albion/release/windows/Albion.cfg:31-31]() |
| `Audio_SoundFont_Path` | File Path | (Empty) | Path to `.sf2` for BASSMIDI [games/Albion/release/windows/Albion.cfg:29-29]() |

### Input & Keys
Maps physical hardware (Gamepads/Keyboards) to game actions.

| Key | Valid Values | Default | Description |
|:---|:---|:---|:---|
| `Input_GameController` | `yes`, `no` | `no` | Use SDL_GameController as mouse/kb [games/Septerra Core/SR-Septerra/Game-Config.c:431-441]() |
| `Controller_Deadzone` | `0-8190` | `1000` | Analog stick deadzone [games/Septerra Core/SR-Septerra/Game-Config.c:442-450]() |
| `Keys_WSAD` | `WSAD`, `ArrowKeys` | `WSAD` | Swap WSAD with Arrow keys [games/Septerra Core/SR-Septerra/Game-Config.c:451-461]() |

Sources: [games/Septerra Core/SR-Septerra/Game-Config.c:209-461](), [games/Albion/release/windows/Albion.cfg:19-71]()

---

## Game-Specific Keys

Different games introduce unique keys to handle their original engine's quirks or specific recompiled features.

### Septerra Core
*   **Game_Installation**: `installed` (uses Registry) or `portable` (uses local files) [games/Septerra Core/SR-Septerra/Game-Config.c:177-187]().
*   **Patch_PreselectCharacters**: `yes/no`. Implements an unofficial combat patch for right-click selection [games/Septerra Core/release/windows/Septerra.cfg:56-56]().
*   **CPU_SleepMode**: `standard`, `reduced`, `nosleep`. Controls `SDL_Delay` calls to prevent 100% CPU usage [games/Septerra Core/SR-Septerra/Game-Config.c:473-487]().

### Albion
*   **Display_Enhanced_3D_Rendering**: `on/off`. Renders the 3D engine at native resolution instead of 360x240 [games/Albion/release/windows/Albion.cfg:53-55]().
*   **Screenshot_Format**: `Original`, `LBM`, `TGA`, `BMP`, `PNG`. Controls the output of the F4 key [games/Albion/release/windows/Albion.cfg:76-81]().

### X-Com (UFO/TFTD)
*   **Audio_Sample_Volume**: `0-128`. Independent digital sound volume [games/X-Com - Ufo Defense/release/windows/Ufo.cfg:22-22]().
*   **Audio_MT32_Roms_Path**: Directory path for MUNT control/PCM ROMs [games/X-Com - Ufo Defense/release/windows/Ufo.cfg:40-43]().

---

## Implementation Details

### Parsing Logic
The `ReadConfiguration` function in `Game-Config.c` uses a combination of `fscanf` and `strcasecmp` to process the file.

```mermaid
graph LR
    subgraph "Parser Loop"
        L1["Read Line (fscanf)"]
        L2["Trim Whitespace"]
        L3["Split at '='"]
        L4["Identify Prefix"]
    end

    subgraph "Logic Branches"
        B1["Display_..."]
        B2["Audio_..."]
        B3["Cheat_..."]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 -->|Prefix Match| B1
    L4 -->|Prefix Match| B2
    L4 -->|Prefix Match| B3
```
Sources: [games/Septerra Core/SR-Septerra/Game-Config.c:142-170]()

### Command Line Integration
In `Septerra Core`, settings parsed from the `.cfg` file are used to construct a synthetic command line passed to the recompiled `WinMain_asm`. For example, `Option_MoviesPlay=no` results in the `/m` flag being added to the command line string [games/Septerra Core/SR-Septerra/Game-Main.c:116-119]().

### Cheat System Integration
Cheats specified in the config file are applied directly to the recompiled game's global variables. In `Septerra Core`, `Cheat_FPS=enabled` sets the `bShowFPS` variable, which is a symbol originally located in the game's data segment [games/Septerra Core/SR-Septerra/Game-Main.c:92-98]().

Sources: [games/Septerra Core/SR-Septerra/Game-Main.c:92-135](), [games/Septerra Core/SR-Septerra/Game-Config.c:381-420]()

---

# Page: pycfg: GTK Configuration Utility

# pycfg: GTK Configuration Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SR-games/README.md](SR-games/README.md)
- [SRW-games/README.md](SRW-games/README.md)
- [games/README.md](games/README.md)
- [llasm/README.md](llasm/README.md)
- [midi-plugins/README.md](midi-plugins/README.md)
- [pycfg/README.md](pycfg/README.md)
- [pycfg/pycfg.py](pycfg/pycfg.py)
- [scaler-plugins/README.md](scaler-plugins/README.md)

</details>



The `pycfg` utility is a Python-based graphical interface designed to manage and edit configuration files for the recompiled games. It provides a user-friendly alternative to manual text editing of `.cfg` files, specifically targeting the Linux platform [README.md:47-47](). It supports both GTK 2 and GTK 3 environments [pycfg/pycfg.py:31-62]().

### Platform and Environment
The utility is restricted to Linux systems [pycfg/README.md:3-3](). It is implemented as a single Python script (`pycfg.py`) that is compatible with both Python 2 and Python 3 [pycfg/pycfg.py:1-2]().

| Feature | Specification |
| :--- | :--- |
| **Language** | Python 2 / Python 3 |
| **UI Toolkit** | GTK 2 (via `pygtk`) or GTK 3 (via `gi.repository`) |
| **Target OS** | Linux (e.g., PC, OpenPandora, Pyra) |
| **Input** | Game-specific `.cfg` files |

**Sources:** [pycfg/pycfg.py:1-62](), [pycfg/README.md:3-3]()

---

### Core Data Structures

The utility uses two primary classes to model the configuration data: `ConfigEntry` for individual settings and `ConfigFile` for the collection of settings associated with a specific game.

#### ConfigEntry Class
The `ConfigEntry` class encapsulates a single configuration key, its constraints, and its current state. It supports three data types derived from a "format" string:
*   **ListOfValues**: Defined by a forward-slash separated string (e.g., `on/off`). It performs case-insensitive validation [pycfg/pycfg.py:73-75]().
*   **IntegerRange**: Defined by a hyphenated range (e.g., `640-3840`). It ensures values remain within `MinIntValue` and `MaxIntValue` [pycfg/pycfg.py:76-80]().
*   **Wildcard (`*`)**: Allows any string value [pycfg/pycfg.py:81-82]().

The `CorrectValue` method is the primary validation engine, ensuring that any value loaded from a file or entered by the user conforms to the entry's defined `DataType` [pycfg/pycfg.py:103-123]().

#### ConfigFile Class
The `ConfigFile` class manages the lifecycle of a configuration file. Upon initialization, it populates a dictionary of `ConfigEntry` objects based on the specific game and hardware platform (e.g., `pyra`, `openpandora`, or `pc`) [pycfg/pycfg.py:148-210]().

**Sources:** [pycfg/pycfg.py:64-210]()

---

### Logic and Data Flow

The following diagram illustrates how configuration data moves from the physical file through the `ConfigEntry` validation logic into the `ConfigGUI` for user interaction.

**Configuration Data Flow**
```mermaid
graph TD
    subgraph "File System"
        CFG_FILE["Game.cfg File"]
    end

    subgraph "pycfg.py Entity Space"
        IO_READ["ReadConfigFile()"]
        IO_WRITE["WriteConfigFile()"]
        C_FILE["ConfigFile Class"]
        C_ENTRY["ConfigEntry Object"]
        VAL["CorrectValue() Logic"]
    end

    subgraph "GTK UI Space"
        GUI["ConfigGUI (Notebook)"]
        TAB_MIDI["MIDI Tab"]
        TAB_DISP["Display Tab"]
        TAB_AUD["Audio Tab"]
    end

    CFG_FILE --> IO_READ
    IO_READ --> C_FILE
    C_FILE --> C_ENTRY
    C_ENTRY -.-> VAL
    C_ENTRY --> GUI
    GUI --> TAB_MIDI
    GUI --> TAB_DISP
    GUI --> TAB_AUD

    TAB_DISP -- "User Edit" --> C_ENTRY
    C_ENTRY -- "IsValueChanged()" --> IO_WRITE
    IO_WRITE --> CFG_FILE
```
**Sources:** [pycfg/pycfg.py:64-146](), [pycfg/pycfg.py:255-334](), [pycfg/pycfg.py:536-586]()

---

### GUI Implementation: ConfigGUI

The `ConfigGUI` class builds the visual interface using a `gtk.Notebook` to categorize settings into tabs [pycfg/pycfg.py:545-555]().

#### Tab Structure and Entry Types
The GUI maps `ConfigEntry` types to specific GTK widgets:
*   **ListOfValues**: Represented by a `gtk.ComboBox` [pycfg/pycfg.py:785-802]().
*   **IntegerRange**: Represented by a `gtk.HScale` (slider) for visual adjustment [pycfg/pycfg.py:814-825]().
*   **Wildcard/Other**: Represented by a standard `gtk.Entry` text box [pycfg/pycfg.py:840-845]().

#### MIDI Configuration Logic
The MIDI tab dynamically filters options based on the host architecture. For example, if the system is `riscv64`, certain MIDI drivers like `wildmidi` or `alsa` are prioritized or excluded based on platform-specific availability [pycfg/pycfg.py:192-205]().

**Entity Mapping: Code to UI**
| Code Entity | UI Component | Purpose |
| :--- | :--- | :--- |
| `ConfigGUI.Midi_Tab()` | "MIDI" Notebook Tab | Configures MIDI device, driver, and volume [pycfg/pycfg.py:591-627]() |
| `ConfigGUI.Display_Tab()` | "Display" Notebook Tab | Configures resolution, scaling, and fullscreen [pycfg/pycfg.py:633-685]() |
| `ConfigGUI.Audio_Tab()` | "Audio" Notebook Tab | Configures sample rate, channels, and quality [pycfg/pycfg.py:691-724]() |

**Sources:** [pycfg/pycfg.py:536-845]()

---

### File I/O and Preservation

A critical feature of `pycfg` is its ability to modify configuration values while preserving the original file's structure and comments.

#### ReadConfigFile
This function reads the configuration file line-by-line. If a line matches the `Key = Value` pattern, it updates the corresponding `ConfigEntry` in the `ConfigFile` object [pycfg/pycfg.py:255-285](). Lines that do not match (comments, empty lines) are stored in the `Lines` list to be restored during the write process [pycfg/pycfg.py:279-281]().

#### WriteConfigFile
When saving, the utility iterates through the original `Lines` list. If a line contains a key that has been modified in the GUI, the new value is substituted into that line. This ensures that user comments and specific formatting are not lost [pycfg/pycfg.py:291-334]().

**Configuration Key Mapping**
```mermaid
classDiagram
    class ConfigFile {
        +dict Entries
        +list Lines
        +string EOL
        +AddEntry(name, format, default)
    }
    class ConfigEntry {
        +string EntryName
        +string DataType
        +string CurrentValue
        +string FileValue
        +CorrectValue(value)
        +IsValueChanged()
    }
    ConfigFile "1" *-- "many" ConfigEntry : contains
    
    note for ConfigFile "Maintains 'Lines' to preserve\ncomments during WriteConfigFile()"
```
**Sources:** [pycfg/pycfg.py:64-85](), [pycfg/pycfg.py:147-151](), [pycfg/pycfg.py:291-334]()

---

# Page: Platform Abstraction and Porting Layer

# Platform Abstraction and Porting Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [SR/container_helpers.cpp](SR/container_helpers.cpp)
- [SR/container_helpers.h](SR/container_helpers.h)
- [games/Albion/SR-Main/Albion-3dengine.c](games/Albion/SR-Main/Albion-3dengine.c)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/ptr32.h](games/Albion/SR-Main/ptr32.h)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)
- [games/Septerra Core/SR-Septerra/QTML.h](games/Septerra Core/SR-Septerra/QTML.h)
- [games/Septerra Core/SR-Septerra/WinApi-user32.h](games/Septerra Core/SR-Septerra/WinApi-user32.h)
- [games/Septerra Core/SR-Septerra/ptr32.h](games/Septerra Core/SR-Septerra/ptr32.h)
- [games/Warcraft/SR-War/x64/SR-asm-calls.asm](games/Warcraft/SR-War/x64/SR-asm-calls.asm)
- [games/Warcraft/SR-War/x64/SR-asm-calls.inc](games/Warcraft/SR-War/x64/SR-asm-calls.inc)
- [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc](games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc)
- [games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc](games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc)

</details>



The **Platform Abstraction and Porting Layer** provides the necessary infrastructure to execute statically recompiled x86 code on diverse modern architectures (x86, x64, ARM, ARM64, RISC-V) and operating systems (Windows, Linux, macOS). Because the original games relied on specific 32-bit memory layouts, register-based calling conventions, and DOS/Windows-specific hardware interrupts, this layer acts as a translation bridge between the legacy binary logic and the host environment.

### Core Abstraction Components

The abstraction layer is composed of three primary mechanisms:

1.  **Calling Convention Bridges**: Assembly shims that translate between the recompiled game's internal register state and the standard C ABI of the host.
2.  **Pointer Compatibility (`ptr32.h`)**: A template and macro system that ensures 32-bit pointers within recompiled data structures remain valid even when the host application is running in a 64-bit address space.
3.  **Instruction Patching (`.sci`)**: A mechanism for replacing problematic x86 instructions (like self-modifying code or VESA calls) with platform-appropriate logic or high-level C function calls.

### Architecture-to-Code Mapping

The following diagram illustrates how different platform requirements are mapped to specific implementation files and entities within the codebase.

**Platform Bridge Mapping**
```mermaid
graph TD
    subgraph "Host Architecture"
        X64["x86_64 (Linux/Win)"]
        ARM["ARM / ARM64"]
        X86["x86 (Legacy)"]
    end

    subgraph "Abstraction Entities"
        PTR32["ptr32.h (32-bit Pointer Emulation)"]
        ASM_CALLS["SR-asm-calls (.asm / .s)"]
        SCI["instruction_replacements.sci"]
    end

    subgraph "Code Implementation"
        M_CALLS["Game_Call_Asm_RegX Macros"]
        M_PTR["PTR32(type) Macro"]
        M_PATCH["loc_XXXXX replacement"]
    end

    X64 --> PTR32
    X64 --> ASM_CALLS
    ARM --> ASM_CALLS
    ARM --> SCI
    X86 --> ASM_CALLS

    PTR32 --> M_PTR
    ASM_CALLS --> M_CALLS
    SCI --> M_PATCH
```
Sources: [games/Albion/SR-Main/ptr32.h:1-30](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:25-160](), [SR-games/Albion/SR/arm/instruction_replacements.sci:1-60]()

---

### Calling Convention Bridges and Assembly Shims

Recompiled code often expects arguments in specific registers (e.g., `EAX`, `EDX`, `EBX`) rather than on the stack. The `SR-asm-calls` subsystem provides assembly wrappers that:
*   Save the current register state.
*   Extract arguments from registers or the emulated stack.
*   Invoke the high-level C runtime function.
*   Place the return value back into the appropriate register (usually `EAX`).

For 64-bit platforms, these shims also handle stack alignment requirements (16-byte alignment for x64/ARM) and manage the "Red Zone" where applicable.

For details, see [Calling Convention Bridges and Assembly Shims](#8.1).

**Bridge Implementation Flow**
```mermaid
sequenceDiagram
    participant Game as "Recompiled x86 Logic"
    participant Shim as "SR-asm-calls (Assembly)"
    participant Host as "C Runtime (Game_defs.h)"

    Game->>Shim: CALL SR_fopen (Args in EAX, EDX)
    Note over Shim: Save Volatile Registers
    Note over Shim: Game_Call_Asm_Reg2 Macro
    Shim->>Host: call Game_fopen(arg1, arg2)
    Host-->>Shim: return FILE* (in RAX/EAX)
    Note over Shim: Restore Registers
    Shim-->>Game: RET (Result in EAX)
```
Sources: [games/Albion/SR-Main/x86/SR-asm-calls.asm:143-160](), [games/Albion/SR-Main/arm/SR-asm-calls.s:144-167](), [games/Warcraft/SR-War/x64/SR-asm-calls.asm:225-250]()

---

### Instruction Replacement and Binary Patching

The static recompiler cannot always translate instructions literally, especially when they involve self-modifying code, hardware-specific I/O, or length-dependent loops. The `.sci` (Static Code Injection) files define replacements for specific offsets.

*   **Self-Modifying Code**: Replaced with variables (e.g., `self_mod_width`) that are updated by the runtime [SR-games/Albion/SR/x86/instruction_replacements.sci:39-41]().
*   **Graphics**: VESA calls are intercepted and redirected to the `Game_ScreenWindow` pointer [SR-games/Albion/SR/x86/instruction_replacements.sci:7-9]().
*   **ARM Compatibility**: Instructions like `ADC` or `RCR` require carry-bit swapping because the x86 carry flag and ARM carry flag behave differently in certain arithmetic operations [SR-games/Albion/SR/x86/instruction_replacements.sci:104-110]().

For details, see [Instruction Replacement and Binary Patching](#8.2).

---

### 32-bit Pointer Compatibility (`ptr32.h`)

On 64-bit systems, pointers are 8 bytes, but the recompiled game data structures expect 4-byte pointers. The `ptr32.h` header provides the `PTR32` macro, which ensures that these fields are treated as 32-bit integers in memory but can be cast to host pointers during execution.

This is critical for structures shared between the C runtime and the recompiled assembly, such as the `struc_1` viewport structure in Albion [games/Albion/SR-Main/Albion-3dengine.c:51-56]().

| Macro / Type | Purpose | File |
| :--- | :--- | :--- |
| `PTR32(type)` | Defines a 32-bit compatible pointer field | [games/Albion/SR-Main/ptr32.h]() |
| `self_mod_width` | Global variable for patched width-dependent code | [games/Albion/SR-Main/x86/extern.inc:31]() |
| `Game_ScreenWindow` | Abstracted pointer to the VESA-compatible framebuffer | [games/Albion/SR-Main/x86/extern.inc:24]() |

Sources: [games/Albion/SR-Main/ptr32.h:1-30](), [games/Albion/SR-Main/Albion-3dengine.c:51-56](), [games/Albion/SR-Main/x86/extern.inc:24-31]()

---

# Page: Calling Convention Bridges and Assembly Shims

# Calling Convention Bridges and Assembly Shims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/build-x64.sh](SR-games/Albion/SR/build-x64.sh)
- [SR-games/Albion/SR/x64/asm_call.inc](SR-games/Albion/SR/x64/asm_call.inc)
- [SR-games/Albion/SR/x64/asm_inout.inc](SR-games/Albion/SR/x64/asm_inout.inc)
- [SR-games/Albion/SR/x64/asm_int.inc](SR-games/Albion/SR/x64/asm_int.inc)
- [SR-games/Albion/SR/x64/asm_pushx.inc](SR-games/Albion/SR/x64/asm_pushx.inc)
- [SR-games/Albion/SR/x64/asm_unwind.inc](SR-games/Albion/SR/x64/asm_unwind.inc)
- [SR-games/Albion/SR/x64/asm_xti.inc](SR-games/Albion/SR/x64/asm_xti.inc)
- [SR-games/Albion/SR/x64/displaced_labels.sci](SR-games/Albion/SR/x64/displaced_labels.sci)
- [SR-games/Albion/SR/x64/extern.inc](SR-games/Albion/SR/x64/extern.inc)
- [SR-games/Albion/SR/x64/external_procedures.sci](SR-games/Albion/SR/x64/external_procedures.sci)
- [SR-games/Albion/SR/x64/fixup_do_not_interpret_as_code.sci](SR-games/Albion/SR/x64/fixup_do_not_interpret_as_code.sci)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [SR-games/X-Com - Ufo Defense/SR1/x64/asm_call.inc](SR-games/X-Com - Ufo Defense/SR1/x64/asm_call.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/asm_inout.inc](SR-games/X-Com - Ufo Defense/SR1/x64/asm_inout.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/asm_int.inc](SR-games/X-Com - Ufo Defense/SR1/x64/asm_int.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/asm_pushx.inc](SR-games/X-Com - Ufo Defense/SR1/x64/asm_pushx.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/asm_unwind.inc](SR-games/X-Com - Ufo Defense/SR1/x64/asm_unwind.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/asm_xti.inc](SR-games/X-Com - Ufo Defense/SR1/x64/asm_xti.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/extern.inc](SR-games/X-Com - Ufo Defense/SR1/x64/extern.inc)
- [SR-games/X-Com - Ufo Defense/SR1/x64/external_procedures.sci](SR-games/X-Com - Ufo Defense/SR1/x64/external_procedures.sci)
- [SR-games/X-Com - Ufo Defense/SR1/x64/fixup_do_not_interpret_as_code.sci](SR-games/X-Com - Ufo Defense/SR1/x64/fixup_do_not_interpret_as_code.sci)
- [SR-games/X-Com - Ufo Defense/SR1/x64/fixup_interpret_as_code.sci](SR-games/X-Com - Ufo Defense/SR1/x64/fixup_interpret_as_code.sci)
- [SR/container_helpers.cpp](SR/container_helpers.cpp)
- [SR/container_helpers.h](SR/container_helpers.h)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)
- [games/Battle Isle 3/SR-BI3/CLIB.c](games/Battle Isle 3/SR-BI3/CLIB.c)
- [games/Septerra Core/SR-Septerra/CLIB.c](games/Septerra Core/SR-Septerra/CLIB.c)
- [games/Septerra Core/SR-Septerra/llasm/CLIB-asm-llasm.c](games/Septerra Core/SR-Septerra/llasm/CLIB-asm-llasm.c)
- [games/Warcraft/SR-War/arm/SR-asm-calls.s](games/Warcraft/SR-War/arm/SR-asm-calls.s)
- [games/Warcraft/SR-War/x64/SR-asm-calls.asm](games/Warcraft/SR-War/x64/SR-asm-calls.asm)
- [games/Warcraft/SR-War/x64/SR-asm-calls.inc](games/Warcraft/SR-War/x64/SR-asm-calls.inc)
- [games/Warcraft/SR-War/x86/SR-asm-calls.asm](games/Warcraft/SR-War/x86/SR-asm-calls.asm)
- [games/X-Com - Terror from the Deep/SR-Xcom2/arm/SR-asm-calls.s](games/X-Com - Terror from the Deep/SR-Xcom2/arm/SR-asm-calls.s)
- [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc](games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc)
- [games/X-Com - Terror from the Deep/SR-Xcom2/x86/SR-asm-calls.asm](games/X-Com - Terror from the Deep/SR-Xcom2/x86/SR-asm-calls.asm)
- [games/X-Com - Ufo Defense/SR-Xcom1/arm/SR-asm-calls.s](games/X-Com - Ufo Defense/SR-Xcom1/arm/SR-asm-calls.s)
- [games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc](games/X-Com - Ufo Defense/SR-Xcom1/x64/SR-asm-calls.inc)

</details>



This section documents the mechanisms used to bridge the gap between recompiled x86 code—which often uses custom register-based calling conventions (e.g., Watcom `__regcall`)—and the standard C Application Binary Interface (ABI) of the host platform. These bridges are implemented via assembly files (`SR-asm-calls.asm`, `SR-asm-calls.s`) and macro definition files (`SR-asm-calls.inc`) that handle stack alignment, register preservation, and architecture-specific flag adjustments.

### Calling Convention Translation Overview

Recompiled games typically expect arguments in specific registers (e.g., `EAX`, `EDX`, `EBX`, `ECX`) rather than on the stack. The runtime provides "SR-prefixed" assembly wrappers that intercept these calls, move register values to ABI-compliant locations (registers or stack), and then invoke the native C implementation.

#### Mapping Logic
The system maps original game procedure locations to these assembly bridges using `external_procedures.sci` files. For example, in Albion, the original game's `printf` at `loc_837FE` is redirected to the bridge `SR_printf` [SR-games/Albion/SR/x86/external_procedures.sci:9-9]().

### Assembly Bridge Implementation

#### x86 and x64 Bridges
For x86 and x64 targets, the bridges are defined in `SR-asm-calls.asm`. These files utilize macros to handle the transition. On x64, where the stack must be 16-byte aligned for ABI compliance, the `Game_Call_Asm_RegX` and `Game_Call_Asm_StackX` macros manage the necessary adjustments.

**Key Macro Types:**
*   `Game_Call_Asm_RegX`: Used for functions where arguments are passed in registers.
*   `Game_Call_Asm_StackX`: Used for functions where arguments are passed on the 32-bit guest stack [games/Warcraft/SR-War/x64/SR-asm-calls.asm:258-258]().
*   `Game_Call_Asm_VariableStackX`: Specifically for variadic functions like `printf` or `sprintf`, translating the guest stack to a `va_list` or standard parameters [games/Warcraft/SR-War/x64/SR-asm-calls.asm:225-248]().

#### ARM Shims and Carry Bit Swapping
ARM implementations require additional shims due to differences in how the carry flag is handled compared to x86. In certain instructions like `rcr` (rotate carry right) or `adc` (add with carry), the carry bit must be swapped or adjusted before and after the instruction to maintain logical parity with the original x86 behavior [SR-games/Albion/SR/x86/instruction_replacements.sci:104-110]().

### Symbol Declaration Files

The bridge system relies on `extern.inc` (for x86/x64) and `extern.llinc` (for LLASM) to declare symbols that are defined in the C runtime but called from assembly.

| File Type | Purpose | Example |
| :--- | :--- | :--- |
| `extern.inc` | Declares runtime variables and C functions to the assembly recompiler output. | `extern Game_VSyncTick` [games/Albion/SR-Main/x86/extern.inc:58-58]() |
| `SR-asm-calls.inc` | Contains the implementation of the `Game_Call_Asm` macro family. | `Game_Call_Prologue_0` [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc:66-80]() |
| `external_procedures.sci` | Maps original binary offsets to the `SR_` assembly shims. | `loc_858AE,SR_DOS_Open` [SR-games/Albion/SR/arm/external_procedures.sci:78-78]() |

### Data Flow: Guest to Host Call

The following diagram illustrates the flow of a call from the recompiled game logic to a host C function.

**Calling Convention Translation Flow**
```mermaid
graph TD
    subgraph "Guest Space (x86 Logic)"
        A["loc_OFFSET"] -- "Custom Register Convention" --> B["SR_Function Shim"]
    end

    subgraph "Assembly Bridge (SR-asm-calls)"
        B --> C{"Macro Choice"}
        C -- "Reg Parameters" --> D["Game_Call_Asm_RegX"]
        C -- "Stack Parameters" --> E["Game_Call_Asm_StackX"]
        D --> F["Align Stack (16-byte)"]
        E --> F
        F --> G["Move Registers to ABI Regs/Stack"]
    end

    subgraph "Host Space (C Runtime)"
        G --> H["Native C Function (e.g., DOS_Open)"]
        H -- "Return Value (EAX/RAX)" --> I["Restore Guest State"]
    end
    
    I --> J["Return to Recompiled Code"]
```
Sources: [games/Warcraft/SR-War/x64/SR-asm-calls.asm:218-260](), [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc:108-151](), [SR-games/Albion/SR/arm/external_procedures.sci:1-10]()

### System Entity Mapping

This diagram bridges the conceptual "Calling Convention" names with the specific code entities implementing them.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Definitions"
        DEF1["external_procedures.sci"]
        DEF2["extern.inc"]
    end

    subgraph "Implementation"
        IMP1["SR-asm-calls.asm (x86/x64)"]
        IMP2["SR-asm-calls.s (ARM)"]
        IMP3["SR-asm-calls.inc (Macros)"]
    end

    subgraph "Runtime Symbols"
        SYM1["Game_Call_Asm_Reg1-8"]
        SYM2["Game_Set_errno"]
        SYM3["SR_AIL_startup"]
    end

    DEF1 -->|Redirection| IMP1
    DEF1 -->|Redirection| IMP2
    DEF2 -->|Visibility| IMP1
    IMP3 -->|Logic| SYM1
    IMP3 -->|Logic| SYM2
    IMP1 -->|Exports| SYM3
```
Sources: [games/Albion/SR-Main/x86/extern.inc:55-85](), [games/Albion/SR-Main/arm/SR-asm-calls.s:172-250](), [games/X-Com - Terror from the Deep/SR-Xcom2/x64/SR-asm-calls.inc:23-63]()

### Instruction Replacements for Compatibility

In addition to calling convention bridges, the `instruction_replacements.sci` files handle specific opcode-level shims:
1.  **VESA Emulation:** Replacing standard VGA/x-mode calls with VESA windowed mode pointers [SR-games/Albion/SR/x86/instruction_replacements.sci:1-9]().
2.  **Self-Modifying Code:** Replacing dynamic code sections with static calls to width-aware functions (e.g., `self_mod_width`) [SR-games/Albion/SR/x86/instruction_replacements.sci:39-50]().
3.  **NULL Pointer Protection:** Injecting checks to prevent crashes when the original game reads from address 0 [SR-games/Albion/SR/x86/instruction_replacements.sci:13-13]().

Sources: [SR-games/Albion/SR/x86/instruction_replacements.sci:1-110](), [SR-games/Albion/SR/arm/instruction_replacements.sci:1-60](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:23-160]()

---

# Page: Instruction Replacement and Binary Patching

# Instruction Replacement and Binary Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/build-llasm.sh](SR-games/Albion/SR/build-llasm.sh)
- [SR-games/Albion/SR/compact_source_llasm.py](SR-games/Albion/SR/compact_source_llasm.py)
- [SR-games/Albion/SR/llasm/displaced_labels.sci](SR-games/Albion/SR/llasm/displaced_labels.sci)
- [SR-games/Albion/SR/llasm/external_procedures.sci](SR-games/Albion/SR/llasm/external_procedures.sci)
- [SR-games/Albion/SR/llasm/fixup_do_not_interpret_as_code.sci](SR-games/Albion/SR/llasm/fixup_do_not_interpret_as_code.sci)
- [SR-games/Albion/SR/llasm/fixup_interpret_as_code.sci](SR-games/Albion/SR/llasm/fixup_interpret_as_code.sci)
- [SR-games/Albion/SR/llasm/global_aliases.sci](SR-games/Albion/SR/llasm/global_aliases.sci)
- [SR-games/Albion/SR/llasm/instruction_flags.sci](SR-games/Albion/SR/llasm/instruction_flags.sci)
- [SR-games/Albion/SR/llasm/instruction_replacements.sci](SR-games/Albion/SR/llasm/instruction_replacements.sci)
- [SR-games/Albion/SR/llasm/instruction_replacements_FPU.sci](SR-games/Albion/SR/llasm/instruction_replacements_FPU.sci)
- [SR-games/Albion/SR/repair_short_jumps.py](SR-games/Albion/SR/repair_short_jumps.py)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [SR-games/Warcraft/SR-cd-gog/repair_short_jumps.py](SR-games/Warcraft/SR-cd-gog/repair_short_jumps.py)
- [SR-games/Warcraft/SR-cd/repair_short_jumps.py](SR-games/Warcraft/SR-cd/repair_short_jumps.py)
- [SR-games/Warcraft/SR/build-x86.sh](SR-games/Warcraft/SR/build-x86.sh)
- [SR-games/Warcraft/SR/repair_short_jumps.py](SR-games/Warcraft/SR/repair_short_jumps.py)
- [SR-games/X-Com - Terror from the Deep/SR1-gog/arm/external_procedures.sci](SR-games/X-Com - Terror from the Deep/SR1-gog/arm/external_procedures.sci)
- [SR-games/X-Com - Terror from the Deep/SR1-gog/arm/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR1-gog/arm/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR1-gog/x86/external_procedures.sci](SR-games/X-Com - Terror from the Deep/SR1-gog/x86/external_procedures.sci)
- [SR-games/X-Com - Terror from the Deep/SR1-gog/x86/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR1-gog/x86/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/arm/external_procedures.sci](SR-games/X-Com - Terror from the Deep/SR1/arm/external_procedures.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/arm/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR1/arm/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/bssborder.csv](SR-games/X-Com - Terror from the Deep/SR1/bssborder.csv)
- [SR-games/X-Com - Terror from the Deep/SR1/compact_source.py](SR-games/X-Com - Terror from the Deep/SR1/compact_source.py)
- [SR-games/X-Com - Terror from the Deep/SR1/compact_source_arm.py](SR-games/X-Com - Terror from the Deep/SR1/compact_source_arm.py)
- [SR-games/X-Com - Terror from the Deep/SR1/repair_short_jumps.py](SR-games/X-Com - Terror from the Deep/SR1/repair_short_jumps.py)
- [SR-games/X-Com - Terror from the Deep/SR1/x86/external_procedures.sci](SR-games/X-Com - Terror from the Deep/SR1/x86/external_procedures.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements_FPU.sci](SR-games/X-Com - Terror from the Deep/SR1/x86/instruction_replacements_FPU.sci)
- [SR-games/X-Com - Terror from the Deep/SR2/arm/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR2/arm/instruction_replacements.sci)
- [SR-games/X-Com - Terror from the Deep/SR2/bssborder.csv](SR-games/X-Com - Terror from the Deep/SR2/bssborder.csv)
- [SR-games/X-Com - Terror from the Deep/SR2/compact_source.py](SR-games/X-Com - Terror from the Deep/SR2/compact_source.py)
- [SR-games/X-Com - Terror from the Deep/SR2/compact_source_arm.py](SR-games/X-Com - Terror from the Deep/SR2/compact_source_arm.py)
- [SR-games/X-Com - Terror from the Deep/SR2/repair_short_jumps.py](SR-games/X-Com - Terror from the Deep/SR2/repair_short_jumps.py)
- [SR-games/X-Com - Terror from the Deep/SR2/x86/instruction_replacements.sci](SR-games/X-Com - Terror from the Deep/SR2/x86/instruction_replacements.sci)
- [SR-games/X-Com - Ufo Defense/SR1/repair_short_jumps.py](SR-games/X-Com - Ufo Defense/SR1/repair_short_jumps.py)
- [SR-games/X-Com - Ufo Defense/SR2/repair_short_jumps.py](SR-games/X-Com - Ufo Defense/SR2/repair_short_jumps.py)
- [SR-games/X-Com - Ufo Defense/SR3/repair_short_jumps.py](SR-games/X-Com - Ufo Defense/SR3/repair_short_jumps.py)
- [SRW-games/Septerra Core/SRW/repair_short_jumps.py](SRW-games/Septerra Core/SRW/repair_short_jumps.py)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)

</details>



The Static Recompiler (SR) system utilizes a sophisticated mechanism for modifying the behavior of original game executables during the translation process. Rather than modifying the source code of the recompiler itself for game-specific logic, the system uses a set of data-driven configuration files (typically with the `.sci` extension) to define instruction replacements and binary patches. This allows the recompiler to fix bugs in the original code, bypass hardware-specific limitations (like VESA or CD-ROM checks), and inject modern engine enhancements.

## The Instruction Replacement System (`instruction_replacements.sci`)

The core of the patching mechanism is the `instruction_replacements.sci` file. This file maps specific binary locations (identified by labels like `loc_XXXXX`) to new assembly instructions. The recompiler replaces the original instructions at these offsets with the provided custom code during the emission phase.

### Replacement Categories

The system handles several critical categories of patches:

1.  **VESA and Video Call Redirection**: Original DOS games often used VESA BIOS Extensions for high-resolution modes. The system patches these calls to point to modern framebuffers. For example, in Albion, calls to VESA functions are redirected to use `Game_ScreenWindow` [SR-games/Albion/SR/x86/instruction_replacements.sci:1-24]().
2.  **Self-Modifying Code (SMC) Fixes**: Many DOS games modified their own code at runtime (e.g., for fast blitting). The recompiler replaces these dynamic regions with static macros or procedures that emulate the intended behavior [SR-games/Albion/SR/x86/instruction_replacements.sci:39-59]().
3.  **NULL Pointer Protection**: Patches are frequently applied to add checks before memory accesses that were known to crash the original game or rely on segment wrapping behavior [SR-games/Albion/SR/x86/instruction_replacements.sci:58-93]().
4.  **Enhanced Engine Injection**: The system can hijack original procedure calls to inject modern replacements, such as the **Enhanced 3D Engine** in Albion [SR-games/Albion/SR/x86/instruction_replacements.sci:96-97]().
5.  **Timer and Sync Handling**: Calls to original timer interrupts or vertical retrace loops are replaced with calls to the runtime's synchronization helpers like `SR_Sync` or `SR_RunTimerDelay` [SR-games/X-Com - Terror from the Deep/SR2/arm/instruction_replacements.sci:16-34]().

### Replacement Format
The format of a replacement entry generally follows:
`LocationLabel, OriginalSize, NewInstruction1 | NewInstruction2 | ...`

| Component | Description |
| :--- | :--- |
| `LocationLabel` | The symbol/offset in the original binary (e.g., `loc_113c3`). |
| `OriginalSize` | The number of bytes of original code being replaced. |
| `NewInstructions` | The target-specific assembly (x86, ARM, or LLASM) to emit instead. |

**Sources:** [SR-games/Albion/SR/x86/instruction_replacements.sci:1-115](), [SR-games/Albion/SR/arm/instruction_replacements.sci:1-60]().

## Architecture Bridge: Replacement to Runtime

The following diagram illustrates how instruction replacements bridge the gap between recompiled game logic and the modern C runtime.

### Data Flow: Patch to Runtime
```mermaid
graph TD
    subgraph "Input Space"
        SCI["instruction_replacements.sci"]
        EXT["external_procedures.sci"]
    end

    subgraph "SR Tool Logic"
        SR_Loader["SR_loader.c"]
        Replace["Instruction Replacement Logic"]
    end

    subgraph "Code Entity Space"
        ASM_CODE["Generated Assembly (.asm / .s)"]
        ASM_CALLS["SR-asm-calls.asm / .s"]
        RUNTIME_C["Game Runtime (C/C++)"]
    end

    SCI -->|Defines Offsets| Replace
    EXT -->|Maps Labels to C Symbols| Replace
    Replace -->|Emits Calls| ASM_CODE
    ASM_CODE -->|Calls Shim| ASM_CALLS
    ASM_CALLS -->|Invokes| RUNTIME_C
    
    RUNTIME_C -->|Provides| GS["Game_ScreenWindow"]
    RUNTIME_C -->|Provides| GVS["Game_VSyncTick"]
    GS -.->|Referenced in| SCI
    GVS -.->|Referenced in| SCI
```
**Sources:** [SR-games/Albion/SR/x86/instruction_replacements.sci:15-37](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:123-142](), [SR-games/Albion/SR/x86/external_procedures.sci:1-146]().

## Platform-Specific Patching

### ARM Carry-Bit Handling
A significant technical challenge addressed by the patching system is the difference in how x86 and ARM handle the carry bit during certain operations (like `dec` or `rcr`). In the ARM-specific `instruction_replacements.sci`, instructions are injected to swap or preserve the carry bit to ensure logic parity with the original x86 behavior [SR-games/Albion/SR/x86/instruction_replacements.sci:104-110]().

### VESA Redirection (x86 vs ARM)
While x86 replacements can often use simple `mov` instructions to global variables, ARM replacements must handle address loading via literal pools (`LDR tmpadr, =Game_ScreenWindow`) due to ARM's fixed-length instruction constraints [SR-games/Albion/SR/arm/instruction_replacements.sci:7-9]().

## Utility Scripts

The project includes several Python utilities to manage the complexity and size of recompiled output.

### `repair_short_jumps.py`
This utility is used during the build process to handle cases where the recompiler's code emission results in jump targets that are out of range for "short" jump instructions. It analyzes the generated assembly and promotes short jumps to near jumps where necessary to ensure the binary assembles correctly.
**Sources:** [SR-games/Albion/SR/repair_short_jumps.py:1](), [SR-games/X-Com - Ufo Defense/SR1/repair_short_jumps.py:1]().

### `compact_source.py`
Recompiled games generate massive assembly files. The `compact_source.py` script (and its architecture-specific variants like `compact_source_arm.py`) post-processes the generated source code to:
1.  Remove redundant labels.
2.  Consolidate literal pools (in ARM).
3.  Reduce overall file size to improve assembler performance and memory usage during the build.

**Sources:** [SR-games/X-Com - Terror from the Deep/SR1/compact_source.py:1](), [SR-games/Albion/SR/compact_source_llasm.py:1]().

## Mapping External Procedures

While `instruction_replacements.sci` handles inline code changes, `external_procedures.sci` maps original internal function addresses to the recompiler's "SR" shims. These shims are defined in `SR-asm-calls.asm` and provide the calling convention bridge to the C runtime.

### Entity Mapping: Address to C Function
| Original Address | SR Shim Name | Target Runtime Function |
| :--- | :--- | :--- |
| `loc_858AE` | `SR_DOS_Open` | `DOS_Open` |
| `loc_91AA4` | `SR_OPM_SetPixel` | `OPM_SetPixel` |
| `loc_8C0C5` | `SR_AIL_startup` | `Game_AIL_startup` |
| `loc_264A1` | `SR_save_screenshot`| `Game_save_screenshot` |

**Sources:** [SR-games/Albion/SR/x86/external_procedures.sci:78-118](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:35-141]().

### Recompiler Procedure Resolution
```mermaid
classDiagram
    class InstructionReplacements {
        +loc_113c3: mov edx, 10000h
        +loc_94C79: call draw_3dscene_proc
    }
    class ExternalProcedures {
        +loc_858AE: SR_DOS_Open
        +loc_91AA4: SR_OPM_SetPixel
    }
    class SR_Asm_Calls {
        +SR_DOS_Open()
        +SR_OPM_SetPixel()
    }
    class Game_Runtime {
        +DOS_Open()
        +OPM_SetPixel()
        +draw_3dscene_proc()
    }

    InstructionReplacements --> Game_Runtime : "Direct Call/Var Access"
    ExternalProcedures --> SR_Asm_Calls : "Label Mapping"
    SR_Asm_Calls --> Game_Runtime : "Calling Convention Bridge"
```
**Sources:** [SR-games/Albion/SR/x86/instruction_replacements.sci:96](), [SR-games/Albion/SR/x86/external_procedures.sci:78-92](), [games/Albion/SR-Main/x86/SR-asm-calls.asm:102-116]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SR-games/Albion/SR/arm/external_procedures.sci](SR-games/Albion/SR/arm/external_procedures.sci)
- [SR-games/Albion/SR/arm/instruction_replacements.sci](SR-games/Albion/SR/arm/instruction_replacements.sci)
- [SR-games/Albion/SR/x86/extern.inc](SR-games/Albion/SR/x86/extern.inc)
- [SR-games/Albion/SR/x86/external_procedures.sci](SR-games/Albion/SR/x86/external_procedures.sci)
- [SR-games/Albion/SR/x86/instruction_replacements.sci](SR-games/Albion/SR/x86/instruction_replacements.sci)
- [SR-games/README.md](SR-games/README.md)
- [SR/SR_full_arm_instr.c](SR/SR_full_arm_instr.c)
- [SR/SR_full_llasm_instr.c](SR/SR_full_llasm_instr.c)
- [SR/llasm-support/llasm.llinc](SR/llasm-support/llasm.llinc)
- [SR/llasm-support/llasm_cmps.c](SR/llasm-support/llasm_cmps.c)
- [SR/llasm-support/llasm_cmps.llinc](SR/llasm-support/llasm_cmps.llinc)
- [SR/llasm-support/llasm_float.llinc](SR/llasm-support/llasm_float.llinc)
- [SR/udis86_dep.c](SR/udis86_dep.c)
- [SRW-games/README.md](SRW-games/README.md)
- [SRW/SRW_loader.c](SRW/SRW_loader.c)
- [SRW/SR_full_llasm_instr.c](SRW/SR_full_llasm_instr.c)
- [SRW/udis86_dep.c](SRW/udis86_dep.c)
- [games/Albion/SR-Main/Albion-BBOPM.c](games/Albion/SR-Main/Albion-BBOPM.c)
- [games/Albion/SR-Main/Albion-BBOPM.h](games/Albion/SR-Main/Albion-BBOPM.h)
- [games/Albion/SR-Main/arm/SR-asm-calls.s](games/Albion/SR-Main/arm/SR-asm-calls.s)
- [games/Albion/SR-Main/arm/extern.inc](games/Albion/SR-Main/arm/extern.inc)
- [games/Albion/SR-Main/main.c](games/Albion/SR-Main/main.c)
- [games/Albion/SR-Main/midi-plugins2.h](games/Albion/SR-Main/midi-plugins2.h)
- [games/Albion/SR-Main/x86/SR-asm-calls.asm](games/Albion/SR-Main/x86/SR-asm-calls.asm)
- [games/Albion/SR-Main/x86/extern.inc](games/Albion/SR-Main/x86/extern.inc)
- [games/Battle Isle 3/SR-BI3/midi-plugins2.h](games/Battle Isle 3/SR-BI3/midi-plugins2.h)
- [games/README.md](games/README.md)
- [games/Septerra Core/SR-Septerra/Game-Config.c](games/Septerra Core/SR-Septerra/Game-Config.c)
- [games/Septerra Core/SR-Septerra/Game-Config.h](games/Septerra Core/SR-Septerra/Game-Config.h)
- [games/Septerra Core/SR-Septerra/Game-Main.c](games/Septerra Core/SR-Septerra/Game-Main.c)
- [games/Septerra Core/SR-Septerra/WinApi-ddraw.c](games/Septerra Core/SR-Septerra/WinApi-ddraw.c)
- [games/Septerra Core/SR-Septerra/WinApi-user32.c](games/Septerra Core/SR-Septerra/WinApi-user32.c)
- [games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm](games/Septerra Core/SR-Septerra/x86/Game-Patch-asm.asm)
- [games/Septerra Core/release/linux/Septerra.cfg](games/Septerra Core/release/linux/Septerra.cfg)
- [games/Septerra Core/release/windows/Septerra.cfg](games/Septerra Core/release/windows/Septerra.cfg)
- [games/Warcraft/SR-War/main.c](games/Warcraft/SR-War/main.c)
- [games/Warcraft/SR-War/midi-plugins2.h](games/Warcraft/SR-War/midi-plugins2.h)
- [games/X-Com - Terror from the Deep/SR-Xcom2/main.c](games/X-Com - Terror from the Deep/SR-Xcom2/main.c)
- [games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins2.h](games/X-Com - Terror from the Deep/SR-Xcom2/midi-plugins2.h)
- [games/X-Com - Ufo Defense/SR-Xcom1/main.c](games/X-Com - Ufo Defense/SR-Xcom1/main.c)
- [games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins2.h](games/X-Com - Ufo Defense/SR-Xcom1/midi-plugins2.h)
- [llasm/README.md](llasm/README.md)
- [llasm/llasm.d](llasm/llasm.d)
- [midi-plugins/README.md](midi-plugins/README.md)
- [midi-plugins/midi-adlmidi.c](midi-plugins/midi-adlmidi.c)
- [midi-plugins/midi-bassmidi.c](midi-plugins/midi-bassmidi.c)
- [midi-plugins/midi-plugins2.h](midi-plugins/midi-plugins2.h)
- [midi-plugins/midi-wildmidi.c](midi-plugins/midi-wildmidi.c)
- [midi-plugins/midi2-alsa.c](midi-plugins/midi2-alsa.c)
- [midi-plugins/midi2-common.h](midi-plugins/midi2-common.h)
- [midi-plugins/midi2-gm_on_mt32.h](midi-plugins/midi2-gm_on_mt32.h)
- [midi-plugins/midi2-windows.c](midi-plugins/midi2-windows.c)
- [midi-plugins/xcom12/mpsmusic-driver.c](midi-plugins/xcom12/mpsmusic-driver.c)
- [midi-plugins/xcom12/src/emu_x86.c](midi-plugins/xcom12/src/emu_x86.c)
- [midi-plugins/xcom12/src/nuked_opl3/opl3.c](midi-plugins/xcom12/src/nuked_opl3/opl3.c)
- [midi-plugins/xcom12/src/nuked_opl3/opl3.h](midi-plugins/xcom12/src/nuked_opl3/opl3.h)
- [pycfg/README.md](pycfg/README.md)
- [pycfg/pycfg.py](pycfg/pycfg.py)
- [scaler-plugins/README.md](scaler-plugins/README.md)
- [scaler-plugins/hqx/hqx-common-asm.S](scaler-plugins/hqx/hqx-common-asm.S)
- [scaler-plugins/komp-arm.sh](scaler-plugins/komp-arm.sh)
- [scaler-plugins/komp-x64-windows.cmd](scaler-plugins/komp-x64-windows.cmd)
- [scaler-plugins/komp-x64.sh](scaler-plugins/komp-x64.sh)
- [scaler-plugins/komp-x86-windows.cmd](scaler-plugins/komp-x86-windows.cmd)
- [scaler-plugins/komp-x86.sh](scaler-plugins/komp-x86.sh)
- [scaler-plugins/scaler-xbrz.cpp](scaler-plugins/scaler-xbrz.cpp)
- [scaler-plugins/xbrz/Changelog.txt](scaler-plugins/xbrz/Changelog.txt)
- [scaler-plugins/xbrz/xbrz.cpp](scaler-plugins/xbrz/xbrz.cpp)
- [scaler-plugins/xbrz/xbrz.h](scaler-plugins/xbrz/xbrz.h)
- [scaler-plugins/xbrz/xbrz_config.h](scaler-plugins/xbrz/xbrz_config.h)
- [scaler-plugins/xbrz/xbrz_tools.h](scaler-plugins/xbrz/xbrz_tools.h)

</details>



This page provides definitions for codebase-specific terms, architectural concepts, and domain-specific abbreviations used throughout the SR project. It serves as a technical reference for onboarding engineers to understand the mapping between high-level concepts and their implementation in code.

## Core Recompiler Concepts

### SR / SRW
The two primary static recompiler tools. **SR** (Static Recompiler) targets 16/32-bit DOS executables, while **SRW** (Static Recompiler for Windows) targets 32-bit Windows PE executables.
*   **SR Implementation:** [SR/SR_full_llasm_instr.c:35-36]()
*   **SRW Implementation:** [SRW/SRW_loader.c:1-20]()

### LLASM (Low-Level Assembly)
A custom intermediate representation (IR) used as a bridge between x86 machine code and LLVM IR. It allows the recompiler to emit a text-based assembly format that is easier to debug and more portable than direct machine code generation.
*   **Compiler:** [llasm/llasm.d:1-23]()
*   **Instruction Definitions:** [llasm/llasm.d:160-203]()
*   **Register Mapping:** [SR/SR_full_llasm_instr.c:37-58]()

### SCI (Static Compiler Input)
Files used to provide metadata to the recompiler that cannot be easily inferred from the binary alone.
*   `instruction_replacements.sci`: Used to patch specific instructions (e.g., replacing a `CD-ROM` check with a `NOP`). [SR-games/Albion/SR/x86/instruction_replacements.sci:1-10]()
*   `external_procedures.sci`: Maps original code offsets to C functions in the runtime layer. [SR-games/Albion/SR/x86/external_procedures.sci:1-10]()

---

## Runtime & Execution Environment

### Calling Convention Bridge
Recompiled code uses the original game's register-based calling convention. The runtime uses "bridges" (assembly shims) to transition between the recompiled environment and standard C ABI.
*   **x86 Implementation:** [games/Albion/SR-Main/x86/SR-asm-calls.asm:1-20]()
*   **ARM Implementation:** [games/Albion/SR-Main/arm/SR-asm-calls.s:1-20]()

### PTROFS (Pointer Offset)
A mechanism to support 32-bit games on 64-bit host systems. All game-side pointers are treated as 32-bit offsets relative to a base `pointer_offset`.
*   **Definition:** [llasm/llasm.d:158-158]()
*   **Usage in WinApi Emulation:** [games/Septerra Core/SR-Septerra/WinApi-user32.c:198-202]()

### VFS (Virtual File System)
A layer that redirects original DOS/Windows file paths to host-compatible paths, often handling case-sensitivity issues on Linux.
*   **Shared Logic:** [games/Albion/SR-Main/main.c:55-55]()
*   **Game-Specific Hook:** [games/Albion/SR-Main/main.c:44-44]()

---

## Visual & Audio Domain Concepts

### Scaler Plugins
External libraries used to upscale the low-resolution output of original games (e.g., 320x200) to modern resolutions using algorithms like hqx or xBRZ.
*   **Interface:** `scaler_plugin_functions` defined in `scaler-plugins.h`.
*   **xBRZ Implementation:** [scaler-plugins/scaler-xbrz.cpp:1-30]()

### MIDI Plugins (v1 and v2)
Modular backends for music playback.
*   **v1:** Standard MIDI playback (e.g., WildMIDI, BASSMIDI). [midi-plugins/midi-adlmidi.c:1-40]()
*   **v2:** Advanced plugins supporting native OS MIDI services and device hot-plugging. [midi-plugins/midi2-alsa.c:40-40]()

### OPL3 Emulation
Used specifically for X-Com games to emulate the Yamaha YMF262 (OPL3) FM synthesis chip.
*   **Nuked OPL3:** [midi-plugins/xcom12/src/nuked_opl3/opl3.c:1-30]()

---

## System Mapping: Natural Language to Code Entity

### Audio Pipeline Mapping
The following diagram maps high-level audio concepts to the specific structures and files in the MIDI subsystem.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MIDI Event"]
        B["MIDI Device"]
        C["Music Playback"]
    end

    subgraph "Code Entity Space"
        A --> D["midi_event_info struct"]
        B --> E["midi_plugin2_initialize()"]
        C --> F["preprocess_state struct"]
        
        D --- [midi-plugins/midi2-alsa.c:45-55]
        E --- [midi-plugins/midi-plugins2.h:1-40]
        F --- [midi-plugins/midi2-windows.c:84-89]
    end
```
**Sources:** [midi-plugins/midi2-alsa.c:45-61](), [midi-plugins/midi2-windows.c:77-90](), [midi-plugins/midi-plugins2.h:1-40]()

### Recompiler Logic Mapping
This diagram shows how a raw instruction is transformed into the LLASM intermediate representation.

```mermaid
graph LR
    subgraph "Recompilation Flow"
        direction LR
        EXE["Original EXE"] --> Loader["SR_loader.c / SRW_loader.c"]
        Loader --> Disasm["udis86 Disassembler"]
        Disasm --> Emit["SR_full_llasm_instr.c"]
        Emit --> LLASM_File[".llasm file"]
        LLASM_File --> LLASM_Comp["llasm.d (Compiler)"]
        LLASM_Comp --> LLVM_IR["LLVM Bitcode"]
    end

    subgraph "Key Code Entities"
        Loader --- [SRW/SRW_loader.c:1-20]
        Emit --- [SR/SR_full_llasm_instr.c:144-153]
        LLASM_Comp --- [llasm/llasm.d:160-203]
    end
```
**Sources:** [SR/SR_full_llasm_instr.c:144-168](), [SRW/SRW_loader.c:1-20](), [llasm/llasm.d:160-203]()

---

## Technical Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| `st_top` | FPU Stack Top pointer used in x87 emulation. | [llasm/llasm.d:157-157]() |
| `eflags` | Emulated x86 status flags register. | [SR/SR_full_llasm_instr.c:70-70]() |
| `tmpadr` | Temporary address register used in LLASM for complex memory calculations. | [SR/SR_full_llasm_instr.c:71-71]() |
| `madr` | Memory Address calculation string used during instruction emission. | [SR/SR_full_llasm_instr.c:203-207]() |
| `fixup` | Metadata describing a relocation or a cross-section reference in the binary. | [SR/SR_full_llasm_instr.c:209-215]() |
| `datasegment` | A block of data in LLASM that maps to a specific section of the original EXE. | [llasm/llasm.d:109-114]() |
| `tcall` | Tail Call instruction in LLASM used for optimized jumps between procedures. | [llasm/llasm.d:185-185]() |

**Sources:** [llasm/llasm.d:109-185](), [SR/SR_full_llasm_instr.c:70-207]()