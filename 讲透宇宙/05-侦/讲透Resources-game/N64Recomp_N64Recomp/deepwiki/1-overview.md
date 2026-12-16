<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64Recomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



N64Recomp is a tool designed to statically recompile Nintendo 64 binaries into C code that can be compiled and run on modern platforms. Unlike dynamic recompilers or emulators that translate code at runtime, static recompilation performs the translation once during an offline process, resulting in native code that can run efficiently without continuous translation overhead.

For detailed information on the specific recompilation process, see [Core Recompilation Engine](#2).

## Purpose and Scope

The primary goals of N64Recomp are:

1. Transform MIPS assembly from N64 games into readable and functional C code while preserving original behavior
2. Enable porting N64 games to modern platforms
3. Provide tools for modding and extending N64 games
4. Allow running portions of N64 binaries in standalone environments
5. Offer a faster alternative to emulation for simulating N64 code behavior

Sources: [README.md:1-5]()

## System Architecture

N64Recomp consists of several interconnected components that work together to process N64 binaries and produce usable output:

```mermaid
graph TD
    subgraph "Core Components"
        N64RecompCore["N64Recomp Core Library"]
        N64RecompElf["ELF Parsing Library"]
        N64RecompCLI["Command Line Interface"]
    end
    
    subgraph "Specialized Tools"
        RSPRecomp["RSP Microcode Recompiler"]
        LiveRecomp["Live Recompilation with JIT"]
        ModTool["Mod Creation Tool"]
        OfflineMod["Offline Mod Recompiler"]
    end
    
    subgraph "Input"
        ELF["ELF Files"]
        ROM["N64 ROMs"]
        Symbols["Symbol Metadata"]
        Config["TOML Configuration"]
    end
    
    subgraph "Output"
        CCode["C Source Code"]
        Headers["Header Files"]
        JITCode["JIT-compiled Native Code"]
        ModPackages["Mod Packages (.nrm)"]
    end
    
    ELF --> N64RecompElf
    ROM --> N64RecompCLI
    Symbols --> N64RecompCLI
    Config --> N64RecompCLI
    
    N64RecompElf --> N64RecompCore
    N64RecompCLI --> N64RecompCore
    
    N64RecompCore --> CCode
    N64RecompCore --> Headers
    
    N64RecompCore --> RSPRecomp
    N64RecompCore --> LiveRecomp
    N64RecompCore --> ModTool
    N64RecompCore --> OfflineMod
    
    RSPRecomp --> CCode
    LiveRecomp --> JITCode
    ModTool --> ModPackages
    OfflineMod --> CCode
```

Sources: [CMakeLists.txt:77-93](), [CMakeLists.txt:114-128](), [CMakeLists.txt:130-139](), [CMakeLists.txt:142-156](), [CMakeLists.txt:158-166](), [CMakeLists.txt:169-181]()

## Recompilation Workflow

The recompilation process follows these steps:

```mermaid
flowchart TD
    Input["Input Sources:
    - ELF/ROM
    - Symbol Metadata
    - Configuration"] --> Parse["Parse Input Files"]
    
    Parse --> Context["Create Context:
    - Sections
    - Functions
    - Symbols
    - Relocations"]
    
    Context --> Analyze["Analyze Functions:
    - Identify jump tables
    - Detect branch targets
    - Track register usage"]
    
    Analyze --> Process["Process Instructions:
    - Translate MIPS to C
    - Handle control flow
    - Process function calls"]
    
    Process --> Generate["Generate Output:
    - C functions (default: one per file)
    - Header files
    - Relocation data"]
    
    Generate --> Build["Build with C Compiler"]
    Generate --> JIT["JIT Compile (optional)"]
    
    Build --> Runtime["Run in Target Environment"]
    JIT --> Runtime
```

Sources: [README.md:15-20](), [README.md:24-29]()

## Core Component Relationships

The N64Recomp codebase is organized into several key libraries and executables with clear relationships:

```mermaid
classDiagram
    class N64Recomp {
        "Core recompilation library"
        analysis.cpp
        operations.cpp
        cgenerator.cpp
        recompilation.cpp
        mod_symbols.cpp
    }
    
    class N64RecompElf {
        "ELF parsing library"
        elf.cpp
        symbol_lists.cpp
    }
    
    class N64RecompCLI {
        "Command-line interface"
        config.cpp
        main.cpp
    }
    
    class RSPRecomp {
        "RSP microcode recompiler"
        rsp_recomp.cpp
    }
    
    class LiveRecomp {
        "JIT compilation library"
        live_generator.cpp
        sljitLir.c
    }
    
    class RecompModTool {
        "Mod creation tool"
        config.cpp
        mod_symbols.cpp
        main.cpp
    }
    
    class OfflineModRecomp {
        "Offline mod recompiler"
        config.cpp
        main.cpp
    }
    
    N64RecompCLI --> N64Recomp : uses
    N64RecompCLI --> N64RecompElf : uses
    RSPRecomp ..> Rabbitizer : depends on
    LiveRecomp --> N64Recomp : extends
    RecompModTool --> N64RecompElf : uses
    OfflineModRecomp --> N64Recomp : uses
    N64Recomp --> Rabbitizer : uses
```

Sources: [CMakeLists.txt:81-87](), [CMakeLists.txt:99-101](), [CMakeLists.txt:118-121](), [CMakeLists.txt:138-139](), [CMakeLists.txt:172-174](), [CMakeLists.txt:145-148](), [CMakeLists.txt:161-163]()

## External Dependencies

N64Recomp relies on several external libraries to provide key functionality:

| Library | Purpose | Used By |
|---------|---------|---------|
| Rabbitizer | MIPS instruction decoding and analysis | N64Recomp, RSPRecomp |
| ELFIO | Parsing ELF files | N64RecompElf |
| tomlplusplus | TOML configuration parsing | N64RecompCLI, Config system |
| fmt | String formatting | Throughout codebase |
| SLJIT | JIT compiler | LiveRecomp |

Sources: [CMakeLists.txt:8-56](), [CMakeLists.txt:58-63](), [README.md:56-59]()

## Key Features

### Instruction Translation

The recompiler processes MIPS instructions one-by-one and produces corresponding C code. For example, the instruction `addiu $r4, $r4, 0x20` gets recompiled into `ctx->r4 = ADD32(ctx->r4, 0X20);`. The translation is intentionally literal to maintain behavioral accuracy while keeping complexity manageable.

Sources: [README.md:17-18]()

### Overlay Support

N64Recomp can handle both statically linked and relocatable overlays by:

1. Emitting function lookups for function pointers/virtual functions
2. Modifying instructions with relocation data to enable runtime relocation
3. Providing macros (`RELOC_HI16`, `RELOC_LO16`) that the runtime can implement to handle dynamic address adjustment

Sources: [README.md:24-29]()

### Mod Support

The system includes tools specifically designed for modding:

- **RecompModTool**: Creates mod packages (.nrm files) from ELF files
- **OfflineModRecomp**: Recompiles mods into C code for integration

These tools enable easier development and distribution of game modifications.

Sources: [CMakeLists.txt:142-156](), [CMakeLists.txt:158-166](), [README.md:36-41]()

### Single File Output Mode

For patching purposes, N64Recomp can output all recompiled functions into a single file rather than one file per function. This allows developers to:

1. Create patches by modifying specific functions
2. Leverage linker behavior to replace original functions with patched versions
3. Iterate on patches more efficiently without recompiling the entire codebase

Sources: [README.md:36-41]()

## Configuration

N64Recomp is configured via TOML files that specify:

- Input and output file paths
- Functions to stub out or ignore
- Instruction patches
- Output mode settings (single file vs. per-function)

The configuration system allows fine-grained control over the recompilation process.

Sources: [README.md:31-35]()

## Build Requirements

N64Recomp requires:

- CMake 3.20 or above
- C++ compiler with C++20 support
- Recursive cloning (with submodules)

Sources: [CMakeLists.txt:1-5](), [README.md:53-54]()

This overview provides a high-level understanding of the N64Recomp system. For more detailed information on specific components, refer to the corresponding documentation pages.

---

