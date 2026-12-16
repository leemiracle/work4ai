<!-- source: DeepWiki mcp.deepwiki.com · repo hedge-dev/XenonRecomp · page 1 XenonRecomp Overview · fetched 2026-11-16 -->

# XenonRecomp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



This document provides a high-level introduction to the XenonRecomp system, which converts Xbox 360 executables (.xex files) into recompilable C++ code. It covers the system architecture, component relationships, and core recompilation pipeline.

For detailed build system configuration and dependencies, see [Project Structure and Setup](#2). For in-depth coverage of the recompilation engine internals, see [Core Recompilation Engine](#3). For XEX file format handling, see [XEX File Processing](#5).

## System Purpose

XenonRecomp enables static recompilation of Xbox 360 binaries by translating PowerPC assembly instructions into functionally equivalent C++ code. The system performs instruction-level translation without decompilation, preserving the original program semantics while allowing compilation for different target architectures.

The recompiler operates through a three-phase pipeline: configuration loading, static analysis, and code generation. It requires external runtime implementation to function correctly - XenonRecomp only handles the translation process.

## Component Architecture

The XenonRecomp system consists of three primary components orchestrated through a unified CMake build system:

```mermaid
graph TB
    subgraph "XenonRecomp-ALL Project"
        CMAKE["CMakeLists.txt<br/>Top-level orchestration"]
        CMAKE --> THIRDPARTY["thirdparty/<br/>External dependencies"]
        CMAKE --> XENONUTILS["XenonUtils<br/>Core utilities"]
        CMAKE --> XENONANALYSE["XenonAnalyse<br/>Analysis tools"] 
        CMAKE --> XENONRECOMP["XenonRecomp<br/>Recompilation engine"]
        CMAKE --> XENONTESTS["XenonTests<br/>Test suite"]
    end

    subgraph "Component Dependencies"
        THIRDPARTY --> XXHASH["xxHash<br/>Fast hashing"]
        THIRDPARTY --> FMT["fmt<br/>C++ formatting"]
        THIRDPARTY --> TOML["tomlplusplus<br/>TOML parsing"]
        THIRDPARTY --> MSPACK["libmspack<br/>MS compression"]
        THIRDPARTY --> SIMDE["simde<br/>SIMD intrinsics"]
        THIRDPARTY --> PPCDISASM["PowerPC Disassembler<br/>ppc-dis.c, ppc.h"]
    end

    XENONUTILS --> XENONANALYSE
    XENONUTILS --> XENONRECOMP
    XENONANALYSE --> XENONRECOMP
```

**Sources:** [CMakeLists.txt:16-30](), [README.md:1-7]()

| Component | Purpose | Key Responsibilities |
|-----------|---------|---------------------|
| **XenonUtils** | Core Xbox 360 utilities | XEX loading, patching, PowerPC context management |
| **XenonAnalyse** | Static analysis tools | Jump table detection, function boundary analysis |
| **XenonRecomp** | Recompilation engine | Instruction translation, C++ code generation |

## Data Flow Pipeline

The recompilation process follows a structured data flow from Xbox 360 binaries to C++ source code:

```mermaid
graph LR
    subgraph "Input Files"
        XEX["Xbox 360 Executable<br/>.xex file"]
        PATCH["Patch File<br/>.xexp file"]
        TOMLCONFIG["TOML Configuration<br/>recompiler_config"]
        PPCHEADER["ppc_context.h<br/>PowerPC definitions"]
    end

    subgraph "Processing Pipeline"
        XEXPATCH["XexPatcher::apply<br/>XEX patching"]
        XEXLOAD["Image::ParseImage<br/>XEX loading"]
        ANALYSE["XenonAnalyse<br/>Jump table detection"]
        RECOMP["XenonRecomp<br/>Core recompiler"]
        PPCDIS["ppc::Disassemble<br/>PowerPC disassembly"]
    end

    subgraph "Generated Outputs"
        HEADERS["C++ Headers<br/>ppc_config.h<br/>ppc_context.h<br/>ppc_recomp_shared.h"]
        CPPFILES["C++ Source Files<br/>ppc_recomp.*.cpp<br/>ppc_func_mapping.cpp"]
        JUMPTBLS["Jump Tables<br/>TOML Output"]
    end

    XEX --> XEXPATCH
    PATCH --> XEXPATCH
    XEXPATCH --> XEXLOAD
    XEXLOAD --> ANALYSE
    ANALYSE --> JUMPTBLS
    JUMPTBLS --> TOMLCONFIG
    TOMLCONFIG --> RECOMP
    PPCHEADER --> RECOMP
    XEXLOAD --> RECOMP
    PPCDIS --> RECOMP
    RECOMP --> HEADERS
    RECOMP --> CPPFILES
```

**Sources:** [README.md:86-108](), [README.md:241-248]()

## Core Recompilation Process

XenonRecomp implements a three-phase recompilation pipeline that transforms Xbox 360 binaries into compilable C++ code:

```mermaid
graph TD
    subgraph "Phase 1: LoadConfig"
        LOADCONF["Load TOML Config<br/>Configuration parsing"]
        LOADXEX["Load XEX File<br/>Binary parsing"]
        CHECKPATCH{"Patch File<br/>Available?"}
        APPLYPATCH["Apply XEX Patch<br/>XexPatcher::apply"]
        PARSEIMG["Parse to Image Object<br/>Image::ParseImage"]
    end

    subgraph "Phase 2: Analyse"
        GENREGSAVE["Generate Register Save/Restore<br/>restGpr14, saveFpr14, etc."]
        ADDUSERFUNC["Add User-Defined Functions<br/>config.functions"]
        PARSEPDATA["Parse .pdata Section<br/>Runtime function info"]
        SCANBRANCH["Scan Branch Instructions<br/>PPC_OP_B with PPC_BL"]
        ITERATIVEFUNC["Iterative Function Discovery<br/>Unknown code blocks"]
    end

    subgraph "Phase 3: Recompile"
        GENHEADERS["Generate Config Headers<br/>ppc_config.h, ppc_context.h"]
        GENFUNCMAP["Generate Function Mapping<br/>ppc_func_mapping.cpp"]
        RECOMPFUNCS["Recompile Each Function<br/>Instruction translation"]
        SPLITFILES["Split Output Files<br/>ppc_recomp.0.cpp, ppc_recomp.1.cpp"]
    end

    LOADCONF --> LOADXEX
    LOADXEX --> CHECKPATCH
    CHECKPATCH -->|Yes| APPLYPATCH
    CHECKPATCH -->|No| PARSEIMG
    APPLYPATCH --> PARSEIMG
    PARSEIMG --> GENREGSAVE
    GENREGSAVE --> ADDUSERFUNC
    ADDUSERFUNC --> PARSEPDATA
    PARSEPDATA --> SCANBRANCH
    SCANBRANCH --> ITERATIVEFUNC
    ITERATIVEFUNC --> GENHEADERS
    GENHEADERS --> GENFUNCMAP
    GENFUNCMAP --> RECOMPFUNCS
    RECOMPFUNCS --> SPLITFILES
```

**Sources:** [README.md:9-27](), [README.md:41-46]()

## Key Technical Features

### Instruction Translation
- Direct PowerPC to C++ instruction conversion without decompilation
- CPU state passed as argument to every PPC function via `ppc_context.h`
- Big-endian to little-endian handling for memory operations
- Vector register endianness management with full 16-byte reversal

### Function Resolution
- Perfect hash table for indirect function calls using 64-bit pointers
- Function addresses placed after valid XEX memory region in base pointer
- Export regions defined as macros in generated `ppc_config.h`

### Jump Table Support
- Static detection of jump tables through `mtctr r0` instruction patterns
- TOML-based jump table definitions for switch case generation
- Integration with XenonAnalyse for automated detection

### Optimization Options
- Link register optimization for non-exception code
- Local variable conversion for ABI-compliant registers (CTR, XER, CR, etc.)
- Register save/restore function elimination
- Executable size reduction up to 20MB with full optimizations enabled

**Sources:** [README.md:11-23](), [README.md:29-39](), [README.md:55-69]()

## Configuration System

XenonRecomp uses TOML configuration files to control the recompilation process:

| Configuration Section | Purpose |
|---------------------|---------|
| `[main]` | File paths, output directory, switch table references |
| `[optimizations]` | Performance optimization toggles |
| Register functions | Addresses for `restgprlr_14`, `savefpr_14`, etc. |
| `longjmp_address`, `setjmp_address` | Native function redirection |
| `functions = []` | Explicit function boundary definitions |
| `invalid_instructions = []` | Instruction skip patterns |
| `[[midasm_hook]]` | Mid-assembly hook insertion points |

**Sources:** [README.md:109-239]()

## Output Artifacts

The recompilation process generates several categories of C++ files:

| File Type | Purpose | Example Files |
|-----------|---------|---------------|
| **Configuration Headers** | System definitions and macros | `ppc_config.h`, `ppc_recomp_shared.h` |
| **Context Headers** | PowerPC CPU state structures | `ppc_context.h` |
| **Implementation Files** | Translated function code | `ppc_recomp.0.cpp`, `ppc_recomp.1.cpp` |
| **Function Mapping** | Address-to-function resolution | `ppc_func_mapping.cpp` |

Generated functions use weak linking for easy hooking:
- `PPC_FUNC(sub_XXXXXXXX)` - Main function entry point
- `PPC_FUNC_IMPL(__imp__sub_XXXXXXXX)` - Implementation function
- Mid-asm hooks inserted at specified instruction addresses

**Sources:** [README.md:71-84](), [README.md:207-237]()

---

