<!-- source: DeepWiki mcp.deepwiki.com · repo Soulghost/iblessing · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing.xcodeproj/project.pbxproj](iblessing/iblessing.xcodeproj/project.pbxproj)
- [iblessing/iblessing.xcodeproj/xcshareddata/xcschemes/iblessing.xcscheme](iblessing/iblessing.xcodeproj/xcshareddata/xcschemes/iblessing.xcscheme)
- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



This document describes the high-level architecture of iblessing, covering the main structural components, their interactions, and the overall system design. For detailed information about specific analysis modules, see [Analysis Modules](#4). For build system specifics, see [Build System](#5.1).

## Overview

The iblessing architecture follows a layered design that separates concerns between command-line orchestration, core analysis functionality, and external analysis engines. The system operates in three primary modes: scanning binaries for analysis, generating output from scan results, and running tests.

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["main.cpp<br/>CLI Orchestrator"]
        SD["ScannerDispatcher"]
        GD["GeneratorDispatcher"] 
        TM["TestManager"]
        PR["PluginRegistry"]
    end
    
    subgraph "Core Library"
        CORE["iblessing-core.dylib"]
        VM["VirtualMemoryV2<br/>Memory Emulation"]
        RT["ObjcRuntime<br/>Runtime Analysis"]
        ST["SymbolTable<br/>Symbol Management"] 
        MO["MachO Parser"]
    end
    
    subgraph "External Engines"
        UE["Unicorn Engine<br/>libunicorn.a"]
        CE["Capstone Engine<br/>libcapstone.a"] 
        KE["Keystone Engine<br/>libkeystone.a"]
    end
    
    CLI --> SD
    CLI --> GD
    CLI --> TM
    CLI --> PR
    
    SD --> CORE
    GD --> CORE
    TM --> CORE
    
    CORE --> VM
    CORE --> RT
    CORE --> ST
    CORE --> MO
    
    VM --> UE
    RT --> UE
    ST --> CE
    MO --> CE
    CORE --> KE
```

**Sources:** [iblessing/main.cpp:1-265](), [iblessing.xcodeproj/project.pbxproj:1-1800]()

## CLI Layer Components

The command-line interface layer provides the primary user interaction point and orchestrates the analysis workflow through several key components:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `main.cpp` | [iblessing/main.cpp]() | Entry point, argument parsing, mode selection |
| `ScannerDispatcher` | Referenced in includes | Orchestrates binary scanning operations |
| `GeneratorDispatcher` | [iblessing/GeneratorDispatcher.hpp]() | Manages output generation from scan results |
| `TestManager` | [iblessing/TestManager.hpp]() | Coordinates testing framework |
| `PluginRegistry` | [iblessing/registry/PluginRegistry.h]() | Manages plugin registration and loading |

### Argument Processing and Mode Selection

The CLI supports three primary operating modes through command-line arguments:

```mermaid
graph LR
    INPUT["`Binary Input +
    CLI Arguments`"]
    PARSE["argparse<br/>Argument Parser"]
    MODE{Mode Selection}
    
    SCAN["Scan Mode<br/>-m scan"]
    GEN["Generator Mode<br/>-m generator"] 
    TEST["Test Mode<br/>-m test"]
    
    INPUT --> PARSE
    PARSE --> MODE
    MODE --> SCAN
    MODE --> GEN  
    MODE --> TEST
    
    SCAN --> SCANOUT["Analysis Reports<br/>.iblessing.txt"]
    GEN --> GENOUT["`IDA Scripts
    Web Server
    Statistics`"]
    TEST --> TESTOUT["Test Results"]
```

**Sources:** [iblessing/main.cpp:52-263]()

## Core Library Architecture

The `iblessing-core` library encapsulates the primary analysis functionality and provides a stable API for the CLI layer. The library is built as a dynamic library (`libiblessing-core.dylib`) and integrates multiple analysis subsystems:

```mermaid
graph TD
    subgraph "iblessing-core Internal Structure"
        subgraph "Legacy Core Components"
            SYMTAB["SymbolTable<br/>Symbol Management"]
            VMEM["VirtualMemoryV2<br/>Memory Emulation"] 
            DISASM["ARM64Disasembler<br/>Code Analysis"]
            RUNTIME["ObjcRuntime<br/>Runtime Introspection"]
            DYLD["DyldSimulator<br/>Dynamic Linking"]
        end
        
        subgraph "v2 Architecture"
            V2_MACHO["mach-o Parser v2"]
            V2_MEM["Memory Management v2"]
            V2_OBJC["ObjC Analysis v2"]
            V2_DYLD["Dynamic Linker v2"]
        end
        
        subgraph "Analysis Framework"
            SCANNER["Scanner Framework"]
            GENERATOR["Generator Framework"]
            CONTEXT["ScannerContext<br/>Management"]
        end
    end
    
    subgraph "External Dependencies"
        EXT_UNI["libunicorn.a<br/>CPU Emulation"]
        EXT_CAP["libcapstone.a<br/>Disassembly"]
        EXT_KEY["libkeystone.a<br/>Assembly"]
    end
    
    VMEM --> EXT_UNI
    DISASM --> EXT_CAP
    RUNTIME --> EXT_CAP
    DYLD --> EXT_UNI
    
    SCANNER --> VMEM
    SCANNER --> RUNTIME
    SCANNER --> DISASM
    
    V2_MEM --> VMEM
    V2_OBJC --> RUNTIME
    V2_DYLD --> DYLD
```

**Sources:** [iblessing.xcodeproj/project.pbxproj:1083-1095](), [iblessing-core directory structure from project file]()

## Data Flow and Processing Pipeline

The system processes iOS binaries through a structured pipeline that transforms Mach-O files into actionable security analysis results:

```mermaid
graph LR
    subgraph "Input Stage"
        BINARY["iOS Binary<br/>Mach-O File"]
        ARGS["CLI Arguments<br/>-m, -i, -f, -d"]
    end
    
    subgraph "Processing Pipeline"
        LOAD["Binary Loading<br/>VirtualMemoryV2"]
        OBJC_LOAD["ObjC Runtime<br/>Loading & Parsing"]
        SYM_BIND["Symbol Binding<br/>DyldSimulator"]
        ANALYSIS["Dynamic Analysis<br/>Unicorn + Capstone"]
    end
    
    subgraph "Output Generation"
        REPORTS["Scan Reports<br/>.iblessing.txt"]
        IDA["IDA Python Scripts"]
        SERVER["Analysis Web Server<br/>127.0.0.1:2345"]
        STATS["Usage Statistics"]
    end
    
    BINARY --> LOAD
    ARGS --> LOAD
    LOAD --> OBJC_LOAD
    OBJC_LOAD --> SYM_BIND
    SYM_BIND --> ANALYSIS
    
    ANALYSIS --> REPORTS
    REPORTS --> IDA
    REPORTS --> SERVER
    REPORTS --> STATS
```

**Sources:** [iblessing/main.cpp:148-263]() (mode handling), data flow inferred from architecture

## Build Targets and Dependencies

The project defines multiple build targets that serve different purposes in the development and deployment workflow:

| Target | Type | Purpose | Dependencies |
|--------|------|---------|-------------|
| `iblessing` | Executable | Main CLI tool | `libiblessing-core.dylib`, `libSystem.B.tbd` |
| `iblessing-core` | Dynamic Library | Core analysis functionality | `libunicorn.a`, `libcapstone.a`, `libkeystone.a` |
| `iblessing-sample` | iOS App | Test application for analysis | iOS frameworks |
| `plugin-example` | Executable | Plugin development example | `libiblessing-core.dylib` |
| `Tests` | Test Bundle | Unit test framework | Test frameworks |

### External Engine Integration

The core library integrates three critical external analysis engines:

- **Unicorn Engine** (`libunicorn.a`): Provides CPU emulation for dynamic analysis and ARM64 runtime simulation
- **Capstone Engine** (`libcapstone.a`): Handles disassembly of ARM64 instructions and code analysis
- **Keystone Engine** (`libkeystone.a`): Supports assembly generation and code manipulation

**Sources:** [iblessing.xcodeproj/project.pbxproj:414-423]() (framework dependencies), [iblessing.xcodeproj/project.pbxproj:683-691]() (library paths)

## Plugin Architecture

The system supports extensibility through a plugin registry mechanism that allows custom analysis modules:

```mermaid
graph TB
    MAIN["main.cpp<br/>registerPlugins()"]
    REG["PluginRegistry"]
    
    subgraph "Plugin Types"
        SCAN_P["Scanner Plugins"]
        GEN_P["Generator Plugins"]
        CUSTOM["Custom Analysis"]
    end
    
    MAIN --> REG
    REG --> SCAN_P
    REG --> GEN_P
    REG --> CUSTOM
    
    SCAN_P --> CORE["iblessing-core"]
    GEN_P --> CORE
    CUSTOM --> CORE
```

**Sources:** [iblessing/main.cpp:42]() (registerPlugins call), [iblessing/registry/PluginRegistry.h]() (plugin system)

---

