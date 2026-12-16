<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.img/yagi.gif](.img/yagi.gif)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of Yagi, a plugin that integrates Ghidra's decompiler into IDA Pro. It covers the project's purpose, architecture, and key capabilities. For detailed installation instructions, see [Getting Started](#2). For in-depth technical details about specific components, refer to the relevant subsections such as [Core Decompilation Engine](#3) and [Architecture Support](#7).

## Purpose and Scope

Yagi (Yet Another Ghidra Integration for IDA) is an IDA Pro plugin that embeds the Ghidra decompiler directly into both IDA Pro and IDA Free. The project enables users to leverage Ghidra's powerful decompilation capabilities while remaining within their familiar IDA environment, providing seamless integration between the two reverse engineering tools.

The plugin supports multiple processor architectures and provides interactive decompilation with the ability to edit function prototypes, variable names, and types directly within the decompiled output. All changes are automatically synchronized back to the IDA database for persistence.

## Core Functionality

Yagi provides the following key capabilities:

| Feature | Description | Keyboard Shortcut |
|---------|-------------|-------------------|
| Function Decompilation | Convert assembly to readable C code | `F3` |
| Type Editing | Modify variable and function types | `Y` |
| Name Editing | Rename variables and functions | `N` |
| Type Clearing | Remove type annotations | `C` |
| Cross References | Navigate symbol references | `X` |
| Code Navigation | Jump to definitions and references | Double-click |

All modifications are automatically saved to the IDA database, ensuring persistence across analysis sessions.

Sources: [README.md:40-54]()

## Supported Architectures

Yagi supports a comprehensive range of processor architectures through Ghidra's Sleigh language definitions:

| Architecture | Support Status | Notes |
|--------------|----------------|-------|
| x86/x86_64 | ✅ Supported | Full support including 16-bit real mode |
| ARM/AArch64 | ✅ Supported | ARMv8 and earlier versions |
| PowerPC | ✅ Supported | 32-bit and 64-bit variants |
| MIPS | ✅ Supported | With T9 optimization support |
| SPARC | ✅ Supported | SPARC V9 architecture |
| AVR8 | ✅ Supported | Atmel microcontrollers |
| 6502 | ✅ Supported | Classic 8-bit processor |
| Z80 | ✅ Supported | 8-bit microprocessor |
| eBPF | 🐝 Supported | Extended Berkeley Packet Filter |

Additional architectures supported by Ghidra can be easily integrated upon request.

Sources: [README.md:13-38]()

## System Architecture

### High-Level Component Overview

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro/Free"]
        IDASDK["IDA SDK"]
        IDADB[("IDA Database")]
    end
    
    subgraph "Yagi Plugin Core"
        PLUGIN["yagi_init / Plugin::run"]
        GHIDRADEC["GhidraDecompiler"]
        YAGIARCH["YagiArchitecture"] 
        SLEIGHARCH["SleighArchitecture"]
    end
    
    subgraph "Management Layer"
        TYPEMGR["TypeManager"]
        SYMBMGR["SymbolInfoFactory"]
        YAGIGLOB["YagiGlobalSymbol"]
        YAGILOCAL["YagiLocalVariable"]
    end
    
    subgraph "IDA Integration"
        IDALOAD["IdaLoader"]
        IDASYMB["IdaSymbolInfo"]
        IDATYPE["IdaTypeInfo"]
        IDAPRINT["IdaPrint"]
    end
    
    subgraph "Action System"
        SYNCSTACK["ActionSyncStackVar"]
        RENAMEVAR["ActionRenameVar"]
        LOADSCOPE["ActionLoadLocalScope"]
        MIPST9["ActionMIPST9Optimization"]
    end
    
    IDA --> PLUGIN
    PLUGIN --> GHIDRADEC
    GHIDRADEC --> YAGIARCH
    YAGIARCH --> SLEIGHARCH
    
    YAGIARCH --> TYPEMGR
    YAGIARCH --> SYMBMGR
    SYMBMGR --> YAGIGLOB
    SYMBMGR --> YAGILOCAL
    
    YAGIARCH --> IDALOAD
    YAGIARCH --> IDASYMB
    YAGIARCH --> IDATYPE
    YAGIARCH --> IDAPRINT
    
    YAGIARCH --> SYNCSTACK
    YAGIARCH --> RENAMEVAR
    YAGIARCH --> LOADSCOPE
    YAGIARCH --> MIPST9
    
    IDALOAD --> IDADB
    IDAPRINT --> IDA
```

Sources: Architecture analysis from system diagrams

### Decompilation Data Flow

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "yagi_init"
    participant GhidraDec as "GhidraDecompiler"
    participant YagiArch as "YagiArchitecture"
    participant TypeMgr as "TypeManager"
    participant SymbolMgr as "SymbolInfoFactory"
    
    User->>IDA: "Select function + F3"
    IDA->>Plugin: "Plugin activation"
    Plugin->>GhidraDec: "build() and initialize"
    GhidraDec->>YagiArch: "decompile(address)"
    
    YagiArch->>SymbolMgr: "find_function(address)"
    SymbolMgr-->>YagiArch: "Function metadata"
    
    YagiArch->>TypeMgr: "resolve_types()"
    TypeMgr-->>YagiArch: "Type information"
    
    YagiArch->>YagiArch: "performActions()"
    Note over YagiArch: "Apply variable renaming,<br/>stack sync, optimizations"
    
    YagiArch-->>GhidraDec: "Decompiled C code"
    GhidraDec-->>Plugin: "Display results"
    Plugin->>IDA: "Create custom viewer"
    IDA-->>User: "Interactive decompiled view"
```

Sources: System sequence analysis from architectural patterns

## Major System Components

### Core Decompilation Engine

The heart of Yagi consists of several key classes that orchestrate the decompilation process:

- **`GhidraDecompiler`**: Primary interface that manages the decompilation workflow and coordinates between IDA and Ghidra components
- **`YagiArchitecture`**: Architecture-specific implementation that handles processor-specific decompilation logic and integrates with Ghidra's `SleighArchitecture`
- **`YagiScope`**: Manages symbol resolution and scope handling during decompilation

### IDA Integration Layer

Yagi provides seamless integration with IDA through specialized adapter classes:

- **`IdaLoader`**: Handles loading of binary data from IDA's database into Ghidra's memory model
- **`IdaSymbolInfo`** and **`IdaTypeInfo`**: Bridge symbol and type information between IDA and Ghidra formats
- **`IdaPrint`**: Manages the display and formatting of decompiled output within IDA's interface

### Management Systems

Several manager classes handle specific aspects of the decompilation process:

- **`TypeManager`**: Parses and manages C type definitions, handling complex type hierarchies and resolving cyclic dependencies
- **`SymbolInfoFactory`**: Creates and manages symbol information objects for different symbol types (global, local, parameters)

### Extensible Action Framework

Yagi implements an action system for extending decompilation capabilities:

- **`ActionSyncStackVar`**: Synchronizes stack variable information between IDA and Ghidra
- **`ActionRenameVar`**: Handles variable renaming operations
- **`ActionLoadLocalScope`**: Loads local scope information for better variable resolution
- **`ActionMIPST9Optimization`**: Provides MIPS-specific T9 register optimization

Sources: Component analysis from codebase structure

## Build System and Dependencies

### Build Architecture

```mermaid
graph TB
    subgraph "External Dependencies"
        GHIDRASRC["ghidra/ghidra submodule"]
        IDASDK["IDA SDK"]
        WINFLEXBISON["WinFlexBison"]
        GTEST["Google Test"]
    end
    
    subgraph "Ghidra Libraries"
        LIBBASE["libbase"]
        LIBSLEIGH["libsleigh"] 
        LIBDECOMP["libdecomp"]
        SLEIGHC["sleighc executable"]
    end
    
    subgraph "Yagi Components"
        YAGISTATIC["yagi_static library"]
        YAGI32["yagi.dll (32-bit)"]
        YAGI64["yagi64.dll (64-bit)"]
    end
    
    subgraph "Testing"
        UNITTEST["yagi_unit_test"]
        TESTPAYLOADS["Architecture test payloads"]
    end
    
    subgraph "Distribution"
        WINMSI["yagi-1.0.0-win64.msi"]
        LINUXSH["yagi-1.0.0-Linux.sh"]
        SLAFILES["Processor .sla files"]
    end
    
    GHIDRASRC --> LIBBASE
    GHIDRASRC --> LIBSLEIGH
    GHIDRASRC --> LIBDECOMP
    WINFLEXBISON --> SLEIGHC
    
    LIBBASE --> YAGISTATIC
    LIBSLEIGH --> YAGISTATIC
    LIBDECOMP --> YAGISTATIC
    IDASDK --> YAGISTATIC
    
    YAGISTATIC --> YAGI32
    YAGISTATIC --> YAGI64
    
    GTEST --> UNITTEST
    YAGISTATIC --> UNITTEST
    
    YAGI32 --> WINMSI
    YAGI64 --> WINMSI
    SLAFILES --> WINMSI
    
    YAGI32 --> LINUXSH
    YAGI64 --> LINUXSH
    SLAFILES --> LINUXSH
```

Sources: [README.md:56-163]()

### Key Build Requirements

Yagi requires several external dependencies for compilation:

**Windows:**
- Visual Studio with C++ toolchain
- CMake 3.x or higher
- WinFlexBison for Sleigh grammar parsing
- IDA SDK (version-matched to target IDA installation)
- WiX Toolset (for MSI package generation)

**Linux:**
- GCC/Clang C++ compiler
- CMake, Flex, Bison, and Yacc
- IDA SDK (version-matched to target IDA installation)

The build system uses CMake with git submodules to manage the Ghidra dependency, requiring a recursive clone during initial setup.

Sources: [README.md:64-122]()

## Project Status and Development

Yagi is actively maintained with regular updates to support new Ghidra versions and additional processor architectures. The current version supports Ghidra 10.1 and includes recent enhancements such as Z80 architecture support, improved variable management, and MIPS T9 register optimization fixes.

Key areas for future development include enum type handling, enhanced AARCH64 function boundary detection, and constant type modification capabilities.

Sources: [CHANGELOG.md:1-26]()

---

