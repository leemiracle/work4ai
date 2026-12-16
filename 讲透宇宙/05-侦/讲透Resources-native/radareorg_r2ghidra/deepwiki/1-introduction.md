<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ghidra · page 1 Introduction · fetched 2026-11-16 -->

# Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure](configure)
- [configure.acr](configure.acr)
- [meson.build](meson.build)

</details>



## Purpose and Scope

This document provides a high-level overview of r2ghidra, a radare2 plugin that integrates Ghidra's decompiler engine to provide advanced binary decompilation capabilities. r2ghidra acts as a bridge between radare2's reverse engineering framework and Ghidra's native C++ decompiler components, enabling users to decompile binary code across multiple architectures without requiring the full Ghidra application.

This introduction covers the plugin's architecture, key features, and core components. For installation procedures, see [Installation and Setup](#2). For detailed usage instructions and command reference, see [User Guide](#3). For in-depth technical documentation of individual components, see [Core Components](#5).

**Sources:** [README.md:1-11]()

## What is r2ghidra?

r2ghidra is a radare2 plugin that integrates the Ghidra decompiler engine to transform binary machine code into readable pseudocode. Unlike traditional integrations that require the full Ghidra application, r2ghidra uses only Ghidra's decompiler C++ libraries (`libdecomp_static.a` and `slgh_static.a`), making it a self-contained, lightweight plugin that operates entirely within radare2's ecosystem.

The plugin operates by translating radare2's internal representations (functions, variables, types, symbols) into formats compatible with Ghidra's decompiler, then formatting the decompiled output for display within radare2's interface. This bidirectional translation occurs across three primary domains: architecture specifications, type systems, and symbol databases.

**Sources:** [README.md:1-11](), [meson.build:88-93]()

## System Architecture Overview

r2ghidra implements a three-tier architecture that separates concerns between radare2's plugin interfaces, translation/adaptation logic, and Ghidra's native decompiler components.

```mermaid
graph TB
    subgraph "Tier 1: radare2 Plugin Interface"
        RCorePlugin["RCorePlugin<br/>(core_ghidra_plugin.c)"]
        RAnalPlugin["RAnalPlugin<br/>(anal_ghidra_plugin.c)"]
        R2Core["radare2 Core<br/>(RCore)"]
    end
    
    subgraph "Tier 2: Bridge/Translation Layer"
        CoreGhidra["core_ghidra.cpp<br/>Command Dispatcher"]
        AnalGhidra["anal_ghidra.cpp<br/>Instruction Analyzer"]
        R2Architecture["R2Architecture.cpp<br/>Architecture Context"]
        R2Scope["R2Scope.cpp<br/>Symbol Translation"]
        R2TypeFactory["R2TypeFactory.cpp<br/>Type System Bridge"]
        ArchMap["ArchMap.cpp<br/>Architecture Mapping"]
        SleighAsm["SleighAsm.cpp<br/>Sleigh Engine Wrapper"]
    end
    
    subgraph "Tier 3: Ghidra Native Components"
        LibDecomp["libdecomp_static.a<br/>Decompiler Engine"]
        SlghStatic["slgh_static.a<br/>Sleigh Processor Specs"]
        SleighDefs["Sleigh Definitions<br/>(*.sla, *.lspec, *.pspec, *.cspec)"]
    end
    
    R2Core --> RCorePlugin
    R2Core --> RAnalPlugin
    RCorePlugin --> CoreGhidra
    RAnalPlugin --> AnalGhidra
    
    CoreGhidra --> R2Architecture
    CoreGhidra --> R2Scope
    CoreGhidra --> R2TypeFactory
    AnalGhidra --> SleighAsm
    R2Architecture --> ArchMap
    
    R2Architecture --> LibDecomp
    SleighAsm --> SlghStatic
    SlghStatic --> SleighDefs
    ArchMap --> SleighDefs
```

**Tier 1** provides the plugin registration mechanism, implementing radare2's `RCorePlugin` and `RAnalPlugin` interfaces to expose decompilation commands (`pdg*`) and instruction analysis capabilities.

**Tier 2** contains the translation logic that converts between radare2 and Ghidra data structures. Each component has a specific responsibility:
- `R2Architecture` creates Ghidra-compatible architecture contexts
- `R2Scope` translates symbol databases
- `R2TypeFactory` converts type definitions
- `ArchMap` maps architecture identifiers
- `SleighAsm` wraps Sleigh instruction processing

**Tier 3** comprises Ghidra's native C++ libraries, linked statically into the plugin. These provide the core decompilation engine and Sleigh processor specifications.

**Sources:** [meson.build:10-24](), [meson.build:97-104](), [meson.build:112-120]()

## Key Features

| Feature | Description | Commands/Components |
|---------|-------------|---------------------|
| **Function Decompilation** | Converts binary machine code to pseudocode C representation | `pdg`, `pdga`, `pdgo` |
| **Multiple Output Formats** | Supports text, JSON, and XML output for integration with other tools | `pdgj`, `pdgx` |
| **P-code Disassembly** | Displays Ghidra's intermediate P-code representation | `pdgsd` |
| **Multi-Architecture Support** | Supports 30+ architectures via Sleigh processor specifications | `pdgs`, `pdgss`, `ArchMap.cpp` |
| **Instruction Analysis** | Provides opcode analysis and ESIL generation through `RAnalPlugin` | `anal_ghidra.cpp`, `SleighAsm.cpp` |
| **Register Profile Generation** | Generates radare2 register profiles from Sleigh specs | `r2ghidra_regs()` |
| **Type System Integration** | Translates radare2 SDB types to Ghidra Datatype objects | `R2TypeFactory.cpp` |
| **Symbol Management** | Maps radare2 functions, flags, and symbols to Ghidra scope model | `R2Scope.cpp` |
| **Comment Preservation** | Maintains user comments during decompilation | `R2CommentDatabase.cpp` |
| **Configurable Behavior** | Extensive configuration options via `r2ghidra.*` eval variables | 11+ config variables |

**Sources:** [README.md:48-83](), [meson.build:10-24]()

## Core Plugin Components

The following diagram maps r2ghidra's functional components to their corresponding source files:

```mermaid
graph TB
    subgraph "Command Interface"
        pdg["pdg command"]
        pdga["pdga command"]
        pdgj["pdgj command"]
        pdgx["pdgx command"]
        pdgsd["pdgsd command"]
        pdgs["pdgs command"]
        pdgp["pdgp command"]
    end
    
    subgraph "Core Implementation"
        core_ghidra_plugin["core_ghidra_plugin.c<br/>RCorePlugin registration"]
        core_ghidra["core_ghidra.cpp<br/>r2ghidra_cmd() dispatcher<br/>Decompile() function"]
        anal_ghidra_plugin["anal_ghidra_plugin.c<br/>RAnalPlugin registration"]
        anal_ghidra["anal_ghidra.cpp<br/>sleigh_op() analysis<br/>sleigh_esil() generator<br/>r2ghidra_regs() profiles"]
    end
    
    subgraph "Translation Components"
        R2Architecture["R2Architecture.cpp<br/>R2Architecture class<br/>buildArchitecture() method"]
        R2LoadImage["R2LoadImage.cpp<br/>R2LoadImage class<br/>Binary data access"]
        R2Scope["R2Scope.cpp<br/>R2Scope class<br/>Symbol database bridge"]
        R2TypeFactory["R2TypeFactory.cpp<br/>R2TypeFactory class<br/>Type system conversion"]
        R2PrintC["R2PrintC.cpp<br/>R2PrintC class<br/>C code formatting"]
        R2CommentDatabase["R2CommentDatabase.cpp<br/>R2CommentDatabase class"]
        ArchMap["ArchMap.cpp<br/>SleighIdFromCore() function"]
    end
    
    subgraph "Sleigh Integration"
        SleighAsm["SleighAsm.cpp<br/>SleighAsm class<br/>Instruction decoding"]
        SleighInstruction["SleighInstruction.cpp<br/>SleighInstruction class"]
        SleighAnalValue["SleighAnalValue.cpp<br/>SleighAnalValue class<br/>Analysis value extraction"]
        PcodeFixup["PcodeFixupPreprocessor.cpp<br/>PcodeFixupPreprocessor class"]
    end
    
    pdg --> core_ghidra
    pdga --> core_ghidra
    pdgj --> core_ghidra
    pdgx --> core_ghidra
    pdgsd --> anal_ghidra
    pdgs --> anal_ghidra
    pdgp --> anal_ghidra
    
    core_ghidra_plugin --> core_ghidra
    anal_ghidra_plugin --> anal_ghidra
    
    core_ghidra --> R2Architecture
    core_ghidra --> R2Scope
    core_ghidra --> R2PrintC
    anal_ghidra --> SleighAsm
    
    R2Architecture --> R2LoadImage
    R2Architecture --> R2TypeFactory
    R2Architecture --> R2CommentDatabase
    R2Architecture --> ArchMap
    
    SleighAsm --> SleighInstruction
    SleighAsm --> SleighAnalValue
    SleighAsm --> PcodeFixup
```

Each source file implements a specific aspect of the bridge between radare2 and Ghidra:

- **Plugin Registration**: `core_ghidra_plugin.c` and `anal_ghidra_plugin.c` implement the minimal C wrappers required by radare2's plugin system
- **Command Dispatching**: `core_ghidra.cpp` contains the `r2ghidra_cmd()` function that routes user commands to appropriate handlers
- **Decompilation**: The `Decompile()` function in `core_ghidra.cpp` orchestrates the complete decompilation pipeline
- **Architecture Adaptation**: `R2Architecture` creates `SleighArchitecture` instances configured for radare2's context
- **Symbol Translation**: `R2Scope` implements Ghidra's `Scope` interface using radare2's symbol database as the backing store
- **Type Conversion**: `R2TypeFactory` implements Ghidra's `TypeFactory` interface, converting radare2 SDB types to `Datatype` objects
- **Instruction Processing**: `SleighAsm` wraps Ghidra's Sleigh translator for instruction decoding and analysis

**Sources:** [meson.build:10-24](), [meson.build:97-104]()

## Technology Stack

r2ghidra is built using the following technologies and dependencies:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Language** | C++14 | Core implementation language for decompiler integration |
| **Build Systems** | Meson, ACR/Make, CMake | Multi-platform build support |
| **radare2** | r_core, r_anal, r_asm, r_bin | Host framework providing binary analysis infrastructure |
| **Ghidra Libraries** | libdecomp_static.a, slgh_static.a | Static libraries containing decompiler and Sleigh processor specs |
| **XML Parsing** | pugixml | Parsing Ghidra's XML output formats |
| **Compression** | zlib ≥1.2.8 | Binary data decompression for load images |
| **Version Control** | Git submodules | Managing ghidra-native, pugixml, zlib dependencies |

The plugin requires radare2's development headers and libraries at build time, accessed via `pkg-config` on Unix-like systems or manually configured on Windows. Ghidra's native components are built from source as part of the r2ghidra build process, eliminating the need for a separate Ghidra installation.

**Sources:** [meson.build:1-8](), [meson.build:66-67](), [meson.build:80-95](), [configure.acr:1-26]()

## Integration Model

r2ghidra integrates with radare2 through two primary plugin interfaces:

### RCorePlugin Integration

The `RCorePlugin` interface (registered in `core_ghidra_plugin.c`) provides user-facing decompilation commands accessible from radare2's command line:

```
pdg   - Basic decompilation
pdga  - Assembly view (side-by-side)
pdgd  - Debug XML dump
pdgj  - JSON output
pdgo  - Decompilation with offsets
pdgp  - Enable Sleigh-driven plugins
pdgs  - List Sleigh languages
pdgsd - Sleigh P-code disassembly
pdgss - Show matched Sleigh language
pdgx  - XML output
```

These commands are dispatched by the `r2ghidra_cmd()` function in `core_ghidra.cpp`, which invokes the appropriate decompilation or query functions.

### RAnalPlugin Integration

The `RAnalPlugin` interface (registered in `anal_ghidra_plugin.c`) provides instruction-level analysis capabilities:

- **Opcode Analysis**: The `sleigh_op()` function analyzes individual instructions using Sleigh specifications
- **ESIL Generation**: The `sleigh_esil()` function generates radare2's ESIL (Evaluable Strings Intermediate Language) from P-code
- **Register Profiles**: The `r2ghidra_regs()` function generates register profiles for architectures
- **Architecture Info**: Provides architecture-specific information queries

This dual-plugin architecture allows r2ghidra to function both as a high-level decompilation tool and as a low-level instruction analyzer, seamlessly integrating with radare2's analysis workflows.

**Sources:** [meson.build:100-101](), [meson.build:102-103](), [README.md:48-64]()

## Configuration System

r2ghidra's behavior can be customized through radare2's eval variable system. All configuration variables use the `r2ghidra.*` namespace:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `r2ghidra.casts` | bool | true | Display type casts in decompiled output |
| `r2ghidra.cmt.cpp` | bool | false | Use C++ style comments (`//`) instead of C style (`/* */`) |
| `r2ghidra.cmt.indent` | int | 2 | Indentation level for comments |
| `r2ghidra.indent` | int | 4 | Indentation increment for code blocks |
| `r2ghidra.lang` | string | auto | Override Sleigh language ID (e.g., `x86:LE:32:default`) |
| `r2ghidra.linelen` | int | 120 | Maximum line length before wrapping |
| `r2ghidra.maximplref` | int | 2 | Threshold for explicit variable display |
| `r2ghidra.rawptr` | bool | false | Show unknown globals as raw addresses |
| `r2ghidra.roprop` | int | 0 | Read-only constant propagation level (0-4) |
| `r2ghidra.sleighhome` | string | auto | Path to Sleigh specification files directory |
| `r2ghidra.timeout` | int | 0 | Decompilation timeout in seconds (0=disabled) |
| `r2ghidra.verbose` | bool | false | Enable verbose warning messages |

The `r2ghidra.sleighhome` variable is automatically configured during installation to point to the directory containing Sleigh specification files (`*.sla`, `*.lspec`, `*.pspec`, `*.cspec`). This directory is essential for multi-architecture support.

**Sources:** [README.md:66-82]()

## Licensing

r2ghidra is licensed under the GNU Lesser General Public License version 3 (LGPLv3). This license allows the plugin to be used with both open-source and proprietary radare2 installations, as the LGPL permits dynamic linking with non-LGPL software. For detailed licensing information, see [Licensing](#9).

**Sources:** [meson.build:4](), [README.md:142-144](), [configure.acr:1]()

---

