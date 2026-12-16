<!-- source: DeepWiki mcp.deepwiki.com · repo ran-j/PS2Recomp · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ps2xRecomp/example_config.toml](ps2xRecomp/example_config.toml)
- [ps2xRuntime/include/ps2_runtime.h](ps2xRuntime/include/ps2_runtime.h)

</details>



## Purpose and Scope

This document provides a high-level introduction to PS2Recomp, a static recompilation system that transforms PlayStation 2 ELF binaries into native C++ code. PS2Recomp enables PlayStation 2 games to run natively on modern platforms without traditional emulation by performing ahead-of-time translation of MIPS R5900 assembly instructions to equivalent C++ operations.

For detailed information about the static recompilation subsystem, see [ps2xRecomp: Static Recompilation System](#3). For runtime environment details, see [ps2xRuntime: Execution Environment](#4). For analysis tools, see [ps2xAnalyzer: Analysis Tools](#5).

Sources: [README.md:1-25]()

## System Architecture Overview

PS2Recomp consists of three main subsystems that work together to provide a complete static recompilation toolchain:

```mermaid
graph TB
    subgraph "PS2Recomp Toolchain"
        subgraph "ps2xAnalyzer"
            ElfAnalyzer["ElfAnalyzer"]
            StaticAnalysis["Static Analysis"]
            TomlGen["TOML Generator"]
        end
        
        subgraph "ps2xRecomp"
            PS2Recompiler["PS2Recompiler"]
            ElfParser["ElfParser"]
            R5900Decoder["R5900Decoder"] 
            CodeGenerator["CodeGenerator"]
        end
        
        subgraph "ps2xRuntime"
            PS2Runtime["PS2Runtime"]
            PS2Memory["PS2Memory"]
            R5900Context["R5900Context"]
            Syscalls["System Call Handlers"]
        end
    end
    
    PS2Elf["PS2 ELF Binary"] --> ElfAnalyzer
    ElfAnalyzer --> TomlConfig["TOML Configuration"]
    TomlConfig --> PS2Recompiler
    PS2Elf --> PS2Recompiler
    
    PS2Recompiler --> ElfParser
    PS2Recompiler --> R5900Decoder
    PS2Recompiler --> CodeGenerator
    
    CodeGenerator --> CppCode["Generated C++ Code"]
    CppCode --> Compiler["C++20 Compiler"]
    Compiler --> NativeExe["Native Executable"]
    
    NativeExe --> PS2Runtime
    PS2Runtime --> PS2Memory
    PS2Runtime --> R5900Context
    PS2Runtime --> Syscalls
```

**PS2Recomp Toolchain Architecture**

This architecture provides a complete workflow from PlayStation 2 binaries to native executables through three distinct phases: analysis, recompilation, and execution.

Sources: [CMakeLists.txt:7-9](), [README.md:18-24]()

## Core Subsystems

The PS2Recomp project is organized into three main subsystems, each with specific responsibilities:

| Subsystem | Primary Purpose | Key Components |
|-----------|-----------------|----------------|
| **ps2xRecomp** | Static recompilation of PS2 MIPS code to C++ | `PS2Recompiler`, `R5900Decoder`, `CodeGenerator` |
| **ps2xRuntime** | Execution environment for recompiled code | `PS2Runtime`, `PS2Memory`, `R5900Context` |
| **ps2xAnalyzer** | Analysis and configuration generation | `ElfAnalyzer`, static analysis tools |

```mermaid
graph LR
    subgraph "Data Flow"
        Input["PS2 ELF Binary"] --> Analysis["ps2xAnalyzer"]
        Analysis --> Config["TOML Configuration"]
        Config --> Recomp["ps2xRecomp"]
        Input --> Recomp
        Recomp --> Generated["Generated C++ Code"]
        Generated --> Compile["C++ Compilation"]
        Compile --> Runtime["ps2xRuntime Execution"]
    end
```

**Data Flow Between Subsystems**

Sources: [CMakeLists.txt:7-9](), [README.md:47-54]()

## Recompilation Process

PS2Recomp performs static recompilation using a literal translation approach where each MIPS R5900 instruction maps directly to equivalent C++ operations:

```mermaid
flowchart TD
    ElfFile["PS2 ELF File"] --> Parse["ELF Parsing"]
    Parse --> Functions["Extract Functions & Symbols"]
    Functions --> Decode["R5900 Instruction Decoding"]
    Decode --> Translate["C++ Code Generation"]
    
    TomlConfig["TOML Configuration"] --> Parse
    TomlConfig --> Decode
    TomlConfig --> Translate
    
    InstructionSet["MIPS R5900 Instruction Set"] --> Decode
    RuntimeMacros["Runtime Macros"] --> Translate
    
    Translate --> CppFiles["Generated C++ Files"]
    CppFiles --> Headers["ps2_runtime_macros.h"]
    CppFiles --> Source["recompiled.cpp"]
    CppFiles --> Register["register_functions.cpp"]
```

**Recompilation Pipeline**

The recompilation process translates MIPS instructions to C++ operations with a 1:1 mapping. For example, the MIPS instruction `addiu $r4, $r4, 0x20` becomes the C++ operation `ctx->r4 = ADD32(ctx->r4, 0X20);`.

Sources: [README.md:20-25]()

## Key Features and Capabilities

PS2Recomp supports the full range of PlayStation 2 architecture features required for game compatibility:

### Processor Support
- **MIPS R5900 CPU**: Complete instruction set translation including 64-bit operations
- **128-bit MMI Instructions**: PlayStation 2's multimedia instructions for SIMD operations  
- **VU0 Macro Mode**: Vector Unit 0 operations when used as a coprocessor

### Memory and System Features
- **Relocations and Overlays**: Dynamic code loading and address resolution
- **System Call Handling**: PS2 BIOS and kernel function emulation
- **Memory Management**: RDRAM, scratchpad, and I/O register emulation

### Configuration and Flexibility
- **TOML Configuration**: Fine-grained control over recompilation behavior
- **Function Stubbing**: Replace specific functions with custom implementations
- **Instruction Patches**: Modify specific instructions during recompilation
- **Multi-file Output**: Generate organized C++ source file structure

Sources: [README.md:9-16](), [README.md:57-82]()

## Technical Requirements

PS2Recomp requires modern development tools and hardware capabilities:

| Requirement | Specification | Purpose |
|-------------|---------------|---------|
| **CMake** | Version 3.20+ | Build system management |
| **C++ Compiler** | C++20 compatible | Modern language features for generated code |
| **CPU Extensions** | SSE4/AVX support | 128-bit operations for PS2 vector processing |
| **Architecture** | x86-64 recommended | Tested platform for compatibility |

The system generates C++20 code that relies on modern compiler optimizations and SIMD instruction sets to achieve performance comparable to the original PlayStation 2 hardware.

Sources: [README.md:27-31](), [CMakeLists.txt:1]()

## Project Status and Limitations

PS2Recomp is currently in experimental development with several important limitations:

### Current Limitations
- **VU1 Microcode**: Limited support for Vector Unit 1 programs
- **Graphics Synthesizer**: Requires external implementation for rendering
- **Hardware Components**: Some PS2-specific features need additional development
- **Compatibility**: Not all games are guaranteed to work correctly

### Development Status
The project is actively seeking contributions and is not considered production-ready. Users should expect ongoing development and potential breaking changes.

Sources: [README.md:1-3](), [README.md:93-97]()

---

