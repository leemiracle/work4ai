# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



## Purpose and Scope

The `iblessing` project is an iOS security exploiting toolkit designed for comprehensive binary analysis of iOS applications. It provides a unified framework for **application information gathering**, **static analysis**, and **dynamic analysis** of Mach-O binaries through a two-stage architecture consisting of scanners and generators.

The toolkit operates as a command-line interface that orchestrates analysis workflows through specialized dispatchers, leveraging industry-standard disassembly and emulation engines. For detailed information about building and installation procedures, see [Getting Started](#2). For in-depth coverage of individual analysis modules, see [Analysis Modules](#4).

**Sources:** [README.md:12-14](), [README.md:16-24]()

## System Architecture Overview

The `iblessing` architecture follows a layered design where a CLI orchestrator coordinates analysis through specialized dispatchers that leverage a core analysis library integrated with external engines.

**CLI Orchestration and Mode Dispatch**

```mermaid
graph TB
    subgraph "CLI Interface"
        MAIN["main.cpp<br/>CLI Orchestrator"]
        ARGPARSE["ArgumentParser<br/>Command Line Processing"]
        REGISTRY["PluginRegistry<br/>Plugin Management"]
    end
    
    subgraph "Dispatch Layer"
        SD["ScannerDispatcher<br/>Scanner Coordination"]
        GD["GeneratorDispatcher<br/>Generator Coordination"] 
        TM["TestManager<br/>Test Execution"]
    end
    
    subgraph "Core Analysis Engine"
        CORE["iblessing-core.dylib/.so<br/>Analysis Library"]
        VM["VirtualMemoryV2<br/>Memory Emulation"]
        OBJC["ObjcRuntime<br/>Runtime Analysis"]
        MACHO["MachO Parser<br/>Binary Parsing"]
    end
    
    subgraph "External Engines"
        UE["Unicorn Engine<br/>CPU Emulation"]
        CE["Capstone Engine<br/>Disassembly"]
        KE["Keystone Engine<br/>Assembly"]
    end
    
    MAIN --> ARGPARSE
    MAIN --> REGISTRY
    MAIN --> SD
    MAIN --> GD  
    MAIN --> TM
    
    SD --> CORE
    GD --> CORE
    
    CORE --> VM
    CORE --> OBJC
    CORE --> MACHO
    
    VM --> UE
    OBJC --> CE
    MACHO --> CE
    
    CORE --> KE
```

The system entry point in [main.cpp:26-265]() processes command-line arguments and dispatches to one of three operational modes: `scan`, `generator`, or `test`. The `ScannerDispatcher` coordinates binary analysis scanners, while the `GeneratorDispatcher` processes scanner reports to produce actionable outputs such as IDA scripts and web servers.

**Sources:** [iblessing/iblessing/main.cpp:26-265](), [README.md:149-169]()

## Core Component Relationships

The `iblessing-core` library serves as the foundation for all analysis operations, providing memory management, Objective-C runtime introspection, and integration with external analysis engines.

**Core Library Architecture**

```mermaid
graph TD
    subgraph "iblessing-core Library Structure"
        subgraph "Memory Management"
            VM2["VirtualMemoryV2<br/>Memory Emulation"]
            DYLD["DyldSimulator<br/>Symbol Binding"]
        end
        
        subgraph "Runtime Analysis"
            OBJC_RT["ObjcRuntime<br/>Class/Method Analysis"]
            SYMTAB["SymbolTable<br/>Symbol Management"]
        end
        
        subgraph "Binary Processing"
            MACHO_PARSER["MachO Parser<br/>Binary Structure"]
            ARM64_DISASM["ARM64Disassembler<br/>Instruction Analysis"]
        end
        
        subgraph "Scanner Framework"
            SCANNER_BASE["Scanner<br/>Base Analysis Class"]
            SCANNER_CTX["ScannerContext<br/>Analysis State"]
        end
        
        subgraph "Generator Framework"
            GENERATOR_BASE["Generator<br/>Report Processing"]
            SERIAL_MGR["SerializationManager<br/>Output Formatting"]
        end
    end
    
    subgraph "External Dependencies"
        UNICORN["libunicorn.a<br/>CPU Emulation"]
        CAPSTONE["libcapstone.a<br/>Disassembly Engine"]
        KEYSTONE["libkeystone.a<br/>Assembly Engine"]
    end
    
    VM2 --> UNICORN
    ARM64_DISASM --> CAPSTONE
    OBJC_RT --> CAPSTONE
    DYLD --> SYMTAB
    
    SCANNER_BASE --> VM2
    SCANNER_BASE --> OBJC_RT
    SCANNER_BASE --> ARM64_DISASM
    
    GENERATOR_BASE --> SERIAL_MGR
    SCANNER_CTX --> SCANNER_BASE
```

The core library exposes a plugin-based architecture where scanners inherit from a base `Scanner` class and generators extend a base `Generator` class. The `ScannerContext` manages analysis state and working directories, while external engines provide low-level disassembly and emulation capabilities.

**Sources:** [README.md:19-23](), [iblessing/iblessing/main.cpp:42](), [iblessing/iblessing/main.cpp:116-133]()

## Analysis Workflow and Data Flow

The `iblessing` system implements a two-stage pipeline where scanners analyze Mach-O binaries to produce structured reports, which generators then transform into various output formats.

**Scanner to Generator Pipeline**

```mermaid
graph LR
    subgraph "Input Stage"
        BINARY["Mach-O Binary<br/>iOS Application"]
        ARGS["CLI Arguments<br/>--mode scan<br/>--identifier scanner-id<br/>--file binary-path"]
    end
    
    subgraph "Scan Stage"
        DISPATCH["ScannerDispatcher.start()<br/>Scanner Coordination"]
        LOAD["Binary Loading<br/>Memory Mapping"]
        ANALYZE["Scanner Analysis<br/>Dynamic/Static Execution"]
        REPORT["Report Generation<br/>.iblessing.txt output"]
    end
    
    subgraph "Generate Stage"
        GEN_DISPATCH["GeneratorDispatcher.start()<br/>Generator Coordination"]
        PROCESS["Report Processing<br/>Data Transformation"]
        OUTPUT["Output Generation<br/>Scripts/Servers/Statistics"]
    end
    
    subgraph "Output Formats"
        IDA["IDA Python Scripts<br/>Cross-reference injection"]
        SERVER["Web Query Server<br/>127.0.0.1:2345"]
        STATS["Analysis Statistics<br/>Usage reporting"]
    end
    
    BINARY --> DISPATCH
    ARGS --> DISPATCH
    
    DISPATCH --> LOAD
    LOAD --> ANALYZE
    ANALYZE --> REPORT
    
    REPORT --> GEN_DISPATCH
    GEN_DISPATCH --> PROCESS
    PROCESS --> OUTPUT
    
    OUTPUT --> IDA
    OUTPUT --> SERVER
    OUTPUT --> STATS
```

The workflow begins when [main.cpp:150-246]() processes scan mode arguments and instantiates a `ScannerDispatcher`. Scanners perform binary analysis using Unicorn engine emulation and Capstone disassembly, generating structured reports. These reports can then be processed by generators to produce IDA scripts for reverse engineering, web servers for interactive analysis, or statistical summaries.

**Sources:** [iblessing/iblessing/main.cpp:150-246](), [README.md:334-409](), [README.md:473-502]()

## Built-in Analysis Modules

The toolkit includes specialized scanners for different aspects of iOS binary analysis, each targeting specific attack surfaces and reverse engineering needs.

**Scanner Specialization Matrix**

| Scanner Type | Identifier | Primary Function | Output Format |
|--------------|------------|------------------|---------------|
| **ObjcMethodXrefScanner** | `objc-msg-xref` | Dynamic `objc_msgSend` call tracing | Method cross-reference chains |
| **ObjcClassXrefScanner** | `objc-class-xref` | Static class reference detection | Class usage locations |
| **SymbolWrapperScanner** | `symbol-wrapper` | Function wrapper detection | Wrapper function mappings |
| **AppInfoScanner** | `app-info` | Application metadata extraction | Bundle information and URLs |
| **ObjcUnserializationScanner** | `predicate` | NSPredicate vulnerability detection | SQL injection surfaces |

**Generator Output Matrix**

| Generator Type | Identifier | Input Source | Output Format |
|----------------|------------|--------------|---------------|
| **IDAObjMsgXREFGenerator** | `ida-objc-msg-xref` | `objc-msg-xref` reports | IDA Python cross-reference scripts |
| **ObjcMsgXrefServerGenerator** | `objc-msg-xref-server` | `objc-msg-xref` reports | HTTP query server on port 2345 |
| **IDASymbolWrapperGenerator** | `ida-symbol-wrapper-naming` | `symbol-wrapper` reports | IDA function renaming scripts |
| **StatisticsGenerator** | `objc-msg-xref-statistic` | `objc-msg-xref` reports | Usage statistics and metrics |

The most sophisticated scanner, `objc-msg-xref`, uses Unicorn engine emulation to trace Objective-C method calls dynamically, supporting anti-wrapper detection to identify function call obfuscation patterns commonly used in iOS applications.

**Sources:** [README.md:153-159](), [README.md:164-169](), [README.md:25-34]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [compile-cmake.command](compile-cmake.command)
- [compile-cmake.sh](compile-cmake.sh)
- [compile.command](compile.command)
- [compile.sh](compile.sh)
- [copy-headers.sh](copy-headers.sh)
- [doc/heap.md](doc/heap.md)

</details>



This document covers installation, building, and basic usage of iblessing to perform your first iOS binary analysis. It provides the essential steps to get the toolkit running and demonstrates the core workflow from binary input to analysis reports.

For detailed information about the analysis modules and their capabilities, see [Built-in Scanners](#4.2). For extending iblessing with custom functionality, see [Plugin Development](#5.2).

## System Requirements

iblessing has specific memory requirements due to its binary analysis approach:

| Requirement | Specification |
|-------------|---------------|
| **Virtual Memory** | 12GB+ (required for Mach-O loading) |
| **Physical Memory** | 12GB+ recommended, or sufficient swap space |
| **Platforms** | macOS, Linux (Ubuntu tested) |
| **Architecture** | x86_64 |
| **Target Binaries** | ARM64 iOS applications |

⚠️ **Critical**: Binary scanners require 12GB of virtual memory space for loading Mach-O files. Ensure your system has adequate physical memory or configure swap space accordingly.

*Sources: [README.md:62-62]()*

## Installation Options

iblessing provides multiple distribution formats to accommodate different usage scenarios:

### Distribution Formats

```mermaid
graph TB
    subgraph "Distribution Options"
        PRE["Pre-built Releases<br/>github.com/Soulghost/iblessing/releases"]
        AIO["All-in-One Binary<br/>iblessing-darwin-all<br/>iblessing-linux"]
        FRAMEWORK["Framework Distribution<br/>iblessing + libiblessing-core.dylib/.so"]
        DEV["Development Framework<br/>Custom tools + core library"]
    end
    
    subgraph "Build Targets"
        CMAKE["CMake Build<br/>./compile-cmake.sh"]
        XCODE["Xcode Build<br/>compile.command"]
        TRAVIS["CI/CD Pipeline<br/>.travis.yml"]
    end
    
    subgraph "Core Dependencies"
        UNICORN["libunicorn.a<br/>CPU Emulation"]
        CAPSTONE["libcapstone.a<br/>Disassembly"]
        KEYSTONE["libkeystone.a<br/>Assembly"]
    end
    
    PRE --> AIO
    PRE --> FRAMEWORK
    CMAKE --> AIO
    CMAKE --> FRAMEWORK
    XCODE --> AIO
    
    CMAKE --> UNICORN
    CMAKE --> CAPSTONE
    CMAKE --> KEYSTONE
    
    FRAMEWORK --> DEV
    
    style PRE fill:#e1f5fe
    style CMAKE fill:#f3e5f5
```

### Option 1: Pre-built Binaries (Recommended)

Download the latest release from the GitHub releases page:

1. Download `iblessing-darwin-all` (macOS) or `iblessing-linux` (Linux)
2. Make the binary executable: `chmod +x iblessing-darwin-all`
3. Run: `./iblessing-darwin-all -h`

### Option 2: Framework Distribution

For integration with other tools or custom development:

1. Download `iblessing-framework-darwin.tar.gz` or `iblessing-framework-linux.tar.gz`
2. Extract: `tar -xzf iblessing-framework-darwin.tar.gz`
3. Use `iblessing` binary with `libiblessing-core.dylib/.so`

*Sources: [README.md:63-79](), [.travis.yml:30-36]()*

## Building from Source

### CMake Build (Cross-platform)

The CMake build system supports both macOS and Linux platforms:

```bash
git clone --recursive -j4 https://github.com/Soulghost/iblessing
cd iblessing
./compile-cmake.sh
```

The build process performs these steps:

```mermaid
graph LR
    subgraph "Dependency Build"
        CLONE["git clone --recursive<br/>Clone with submodules"]
        CAP["Build Capstone<br/>submodules/capstone/make"]
        UNI["Build Unicorn<br/>UNICORN_ARCHS='arm aarch64 x86'"]
        KEY["Build Keystone<br/>make-lib.sh"]
    end
    
    subgraph "Library Staging"
        COPY["Copy Static Libraries<br/>libcapstone.a<br/>libunicorn.a<br/>libkeystone.a"]
        STAGE["Stage to vendor/libs/"]
    end
    
    subgraph "iblessing Build"
        CMAKE_CONFIG["cmake -Diblessing.PLATFORM=<platform>"]
        CMAKE_BUILD["cmake --build ."]
        OUTPUTS["iblessing-darwin/linux<br/>iblessing-darwin-all/linux-all<br/>libiblessing-core.dylib/.so"]
    end
    
    CLONE --> CAP
    CLONE --> UNI
    CLONE --> KEY
    
    CAP --> COPY
    UNI --> COPY
    KEY --> COPY
    
    COPY --> STAGE
    STAGE --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD
    CMAKE_BUILD --> OUTPUTS
```

Build outputs are located in the `cmake-build/` directory:

- `iblessing-darwin`/`iblessing-linux`: Shell program requiring core library
- `iblessing-darwin-all`/`iblessing-linux-all`: Self-contained executables
- `libiblessing-core.dylib`/`.so`: Core analysis library
- `iblessing-framework-*.tar.gz`: Complete framework distributions

*Sources: [README.md:86-91](), [compile-cmake.command:1-56](), [copy-headers.sh:1-15]()*

### Manual Dependency Resolution

If automatic building fails, manually compile dependencies and place libraries in the vendor directory:

```bash
# Build dependencies manually
cd submodules/capstone && make
cd ../unicorn && UNICORN_ARCHS="arm aarch64 x86" ./make.sh
cd ../keystone/build && ../make-lib.sh

# Copy to vendor location
cp libcapstone.a iblessing/iblessing-core/vendor/libs/
cp libunicorn.a iblessing/iblessing-core/vendor/libs/
cp libkeystone.a iblessing/iblessing-core/vendor/libs/
```

*Sources: [README.md:106-106](), [compile-cmake.command:7-23]()*

## Basic Usage Workflow

iblessing operates through a command-line interface with two primary modes:

### CLI Interface Overview

```mermaid
graph TD
    subgraph "Command Structure"
        CLI["iblessing [options]"]
        MODE["-m, --mode<br/>scan | generator"]
        ID["-i, --identifier<br/>scanner-id | generator-id"]
        FILE["-f, --file<br/>input file path"]
        OUTPUT["-o, --output<br/>output path"]
        DATA["-d, --data<br/>extra parameters"]
    end
    
    subgraph "Scan Mode"
        SCAN_IDS["Scanner IDs:<br/>app-info<br/>objc-class-xref<br/>objc-msg-xref<br/>symbol-wrapper<br/>predicate"]
        SCAN_INPUT["Input: iOS Binary<br/>Mach-O file"]
        SCAN_OUTPUT["Output: .iblessing.txt<br/>Analysis report"]
    end
    
    subgraph "Generator Mode"
        GEN_IDS["Generator IDs:<br/>ida-objc-msg-xref<br/>objc-msg-xref-server<br/>ida-symbol-wrapper-naming<br/>objc-msg-xref-statistic"]
        GEN_INPUT["Input: Scanner report<br/>.iblessing.txt file"]
        GEN_OUTPUT["Output: IDA scripts<br/>Web server<br/>Statistics"]
    end
    
    CLI --> MODE
    MODE --> SCAN_IDS
    MODE --> GEN_IDS
    
    SCAN_IDS --> SCAN_INPUT
    SCAN_INPUT --> SCAN_OUTPUT
    
    GEN_IDS --> GEN_INPUT
    GEN_INPUT --> GEN_OUTPUT
```

### Essential Commands

Check available scanners and generators:
```bash
iblessing -l                    # List all available modules
iblessing -h                    # Show help and usage
```

Basic analysis workflow:
```bash
# Step 1: Scan binary for method cross-references
iblessing -m scan -i objc-msg-xref -f /path/to/app/binary

# Step 2: Generate IDA script from scan report
iblessing -m generator -i ida-objc-msg-xref -f binary_method-xrefs.iblessing.txt

# Step 3: Start analysis web server
iblessing -m generator -i objc-msg-xref-server -f binary_method-xrefs.iblessing.txt
```

*Sources: [README.md:133-146](), [README.md:149-169]()*

## First Analysis Example

### Scanning an iOS Application

Perform a basic scan to extract application metadata:

```bash
# Extract app information (macOS only)
iblessing -m scan -i app-info -f WeChat.app

# Scan for Objective-C method cross-references
iblessing -m scan -i objc-msg-xref -f WeChat
```

Expected output structure:
```
WeChat.app_info.iblessing.txt          # Application metadata
WeChat_method-xrefs.iblessing.txt      # Method cross-reference chains
```

### Generating Analysis Tools

Transform scan reports into actionable tools:

```bash
# Generate IDA Python script for cross-references
iblessing -m generator -i ida-objc-msg-xref -f WeChat_method-xrefs.iblessing.txt

# Start web-based query server on localhost:2345
iblessing -m generator -i objc-msg-xref-server -f WeChat_method-xrefs.iblessing.txt
```

*Sources: [README.md:172-231](), [README.md:334-410]()*

## Verification Steps

Confirm successful installation and basic functionality:

1. **Version Check**: `iblessing -h` should display the banner and help text
2. **Module Listing**: `iblessing -l` should show available scanners and generators
3. **Memory Test**: Verify 12GB+ virtual memory availability via system monitoring
4. **Sample Scan**: Run `app-info` scanner on a test iOS application bundle
5. **Core Library**: For framework distributions, verify `libiblessing-core.dylib/.so` loads correctly

### Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| "12GB virtual memory" error | Increase system swap space or use machine with more RAM |
| "Library not found" error | Ensure `libiblessing-core.dylib/.so` is in same directory as binary |
| Build failures | Manually compile capstone/unicorn/keystone dependencies |
| ARM64 binary requirement | Use `file` command to verify target binary architecture |

*Sources: [README.md:62-62](), [README.md:106-115]()*

The next step is to explore the available analysis modules. For comprehensive scanner documentation, see [Built-in Scanners](#4.2). For understanding the underlying architecture, see [Core Architecture](#3).

---

# Page: Core Architecture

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

# Page: CLI Interface and Dispatchers

# CLI Interface and Dispatchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



This document covers the command-line interface and dispatching architecture of iblessing, which serves as the primary entry point for all analysis operations. The CLI orchestrates between three main operational modes (scan, generator, test) through dedicated dispatcher classes that manage the execution of specific analysis modules.

For information about the individual scanner and generator implementations, see [Scanner Framework](#4.1) and [Generator Framework](#4.3). For details about the core library components that the dispatchers utilize, see [Core Library (iblessing-core)](#3.2).

## CLI Argument Structure

The iblessing CLI provides a comprehensive argument interface built using the `argparse` library. The command-line arguments are structured around three primary operational modes with supporting configuration options.

### Core Arguments

| Argument | Description | Required | Example |
|----------|-------------|----------|---------|
| `-m, --mode` | Operation mode: `scan`, `generator`, or `test` | Yes | `-m scan` |
| `-i, --identifier` | Module identifier (scanner-id or generator-id) | Yes* | `-i objc-method-xref` |
| `-f, --file` | Input binary file path | Yes | `-f /path/to/binary` |
| `-o, --output` | Output directory path | No | `-o /tmp/results` |
| `-l, --list` | List available scanners and generators | No | `-l` |
| `-d, --data` | Extra configuration data in key=value format | No | `-d option1=value1;option2=value2` |
| `-j, --jobs` | Number of concurrent jobs (1-16, default 8) | No | `-j 4` |

*Required for scan and generator modes, not applicable for test mode.

The CLI supports flexible file path specification - the input file can be provided either through the `-f` argument or as the last positional argument.

**Sources:** [iblessing/iblessing/main.cpp:54-93]()

## Main Entry Point Flow

The application entry point follows a structured initialization and dispatch pattern that handles plugin registration, argument parsing, and mode-specific execution.

```mermaid
flowchart TD
    ENTRY["main()"] --> ASCII["Display ASCII Art & Version"]
    ASCII --> PLUGIN["registerPlugins()"]
    PLUGIN --> SIP_CHECK["CSR/SIP Status Check"]
    SIP_CHECK --> PARSE["ArgumentParser.parse()"]
    PARSE --> HELP_CHECK{"Help or Parse Error?"}
    HELP_CHECK -->|Yes| HELP["Display Help & Exit"]
    HELP_CHECK -->|No| LIST_CHECK{"List Mode?"}
    LIST_CHECK -->|Yes| LIST_SCANNERS["List All Scanners"]
    LIST_SCANNERS --> LIST_GENERATORS["List All Generators"]
    LIST_GENERATORS --> EXIT["Exit"]
    LIST_CHECK -->|No| FILE_PATH["Extract File Path"]
    FILE_PATH --> MODE_DISPATCH{"Mode Selection"}
    MODE_DISPATCH -->|scan| SCAN_MODE["Scan Mode Handler"]
    MODE_DISPATCH -->|generator| GEN_MODE["Generator Mode Handler"]
    MODE_DISPATCH -->|test| TEST_MODE["Test Mode Handler"]
    SCAN_MODE --> SCAN_DISPATCH["ScannerDispatcher.start()"]
    GEN_MODE --> GEN_DISPATCH["GeneratorDispatcher.start()"]
    TEST_MODE --> TEST_EXEC["TestManager.testAll()"]
```

The main function implements several critical initialization steps:

1. **Plugin Registration**: Calls `registerPlugins()` to initialize the plugin system
2. **Security Check**: Optionally detects System Integrity Protection status when compiled with CSR support
3. **Argument Validation**: Handles malformed arguments and provides contextual help
4. **Module Discovery**: The `--list` option enumerates all available scanners and generators

**Sources:** [iblessing/iblessing/main.cpp:26-51](), [iblessing/iblessing/main.cpp:97-134]()

## Dispatcher Architecture

iblessing implements a dispatcher pattern that separates concerns between different types of analysis operations. Each dispatcher manages its own set of modules and execution context.

```mermaid
graph TD
    subgraph "CLI Layer"
        MAIN_CLI["main.cpp"]
        ARG_PARSER["ArgumentParser"]
    end
    
    subgraph "Dispatcher Layer"
        SCANNER_DISP["ScannerDispatcher"]
        GENERATOR_DISP["GeneratorDispatcher"] 
        TEST_MGR["TestManager"]
    end
    
    subgraph "Module Registry"
        SCANNER_REG["Scanner Registry"]
        GENERATOR_REG["Generator Registry"]
        PLUGIN_REG["Plugin Registry"]
    end
    
    subgraph "Execution Context"
        SCANNER_CTX["Scanner Context"]
        GEN_CTX["Generator Context"]
        TEST_CTX["Test Context"]
    end
    
    MAIN_CLI --> ARG_PARSER
    ARG_PARSER --> SCANNER_DISP
    ARG_PARSER --> GENERATOR_DISP
    ARG_PARSER --> TEST_MGR
    
    SCANNER_DISP --> SCANNER_REG
    GENERATOR_DISP --> GENERATOR_REG
    PLUGIN_REG --> SCANNER_REG
    PLUGIN_REG --> GENERATOR_REG
    
    SCANNER_DISP --> SCANNER_CTX
    GENERATOR_DISP --> GEN_CTX
    TEST_MGR --> TEST_CTX
```

### ScannerDispatcher

The `ScannerDispatcher` class follows a singleton pattern and manages the execution of binary analysis scanners. It provides module discovery and concurrent execution capabilities.

**Key Methods:**
- `getInstance()`: Returns singleton instance
- `allScanners()`: Enumerates available scanner modules
- `start(scannerId, options, filePath, outputPath)`: Executes specified scanner

The dispatcher supports job parallelization through the `jobs` property, allowing 1-16 concurrent analysis threads with a default of 8.

### GeneratorDispatcher

The `GeneratorDispatcher` processes scanner output reports to generate actionable artifacts like IDA scripts, web servers, and statistics reports.

**Key Methods:**
- `allGenerators()`: Lists available generator modules  
- `start(generatorId, options, filePath, outputPath)`: Executes specified generator

### TestManager

The `TestManager` provides a unified interface for running the iblessing test suite, validating core functionality and module implementations.

**Key Methods:**
- `testAll()`: Executes complete test suite, returns boolean success status

**Sources:** [iblessing/iblessing/main.cpp:116-133](), [iblessing/iblessing/main.cpp:242-246]()

## Scan Mode Dispatching

Scan mode represents the primary analysis workflow where binary files are processed through specialized scanner modules to extract security-relevant information.

```mermaid
sequenceDiagram
    participant CLI as "main.cpp"
    participant SD as "ScannerDispatcher"
    participant SC as "Scanner Context"
    participant SCAN as "Specific Scanner"
    
    CLI->>CLI: Parse Arguments & Validate
    CLI->>CLI: Extract Scanner ID & Options
    CLI->>SD: getInstance()
    CLI->>SD: Set jobs count
    CLI->>SD: start(scannerId, options, filePath, outputPath)
    SD->>SC: Initialize Scanner Context
    SD->>SCAN: Create Scanner Instance
    SD->>SCAN: Execute Analysis
    SCAN-->>SD: Analysis Results
    SD-->>CLI: Return Status Code
    CLI->>CLI: Cleanup & Exit
```

The scan mode implementation handles several configuration aspects:

**Option Parsing**: The `-d` argument accepts semicolon-separated key-value pairs that are passed to the scanner as configuration options.

**Output Management**: If no output path is specified, the system defaults to the current working directory, with fallback to `/tmp` if the current directory is inaccessible.

**Concurrency Control**: The `-j` argument controls parallel execution, with bounds checking to ensure values between 1-16.

**Sources:** [iblessing/iblessing/main.cpp:192-246](), [iblessing/iblessing/main.cpp:218-232](), [iblessing/iblessing/main.cpp:234-244]()

## Generator Mode Dispatching

Generator mode processes existing scanner reports to produce various output formats including IDA Python scripts, web servers, and statistical reports.

```mermaid
sequenceDiagram
    participant CLI as "main.cpp"
    participant GD as "GeneratorDispatcher"
    participant GEN as "Specific Generator"
    participant FS as "File System"
    
    CLI->>CLI: Validate Generator ID Required
    CLI->>CLI: Parse Extra Data Options
    CLI->>GD: new GeneratorDispatcher()
    CLI->>GD: start(generatorId, options, filePath, outputPath)
    GD->>FS: Read Scanner Report
    GD->>GEN: Create Generator Instance
    GD->>GEN: Process Report Data
    GEN->>FS: Write Generated Artifacts
    GEN-->>GD: Generation Results
    GD-->>CLI: Return Status Code
    CLI->>GD: delete GeneratorDispatcher()
```

Generator mode enforces stricter validation than scan mode, requiring the `-i` identifier argument since generators must specify which type of artifact to produce.

**Sources:** [iblessing/iblessing/main.cpp:150-191](), [iblessing/iblessing/main.cpp:162-170]()

## Test Mode Dispatching

Test mode provides a comprehensive validation framework for verifying iblessing functionality across all components.

The test execution is straightforward:
1. Initialize `TestManager`
2. Execute `testAll()` method
3. Report success/failure with colored terminal output
4. Return appropriate exit codes for CI/CD integration

**Sources:** [iblessing/iblessing/main.cpp:247-258]()

## Plugin System Integration

The CLI integrates with iblessing's plugin system through early initialization in the main function. The `registerPlugins()` call occurs before any dispatcher operations, ensuring all scanner and generator modules are available for discovery and execution.

This registration process populates the internal registries that the dispatchers query when listing available modules or instantiating specific analysis components.

**Sources:** [iblessing/iblessing/main.cpp:42](), [iblessing/iblessing/main.cpp:16]()

---

# Page: Core Library (iblessing-core)

# Core Library (iblessing-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/CMakeLists.txt](iblessing/CMakeLists.txt)
- [iblessing/iblessing.xcodeproj/project.pbxproj](iblessing/iblessing.xcodeproj/project.pbxproj)
- [iblessing/iblessing.xcodeproj/xcshareddata/xcschemes/iblessing.xcscheme](iblessing/iblessing.xcodeproj/xcshareddata/xcschemes/iblessing.xcscheme)

</details>



The `iblessing-core` library provides the foundational analysis infrastructure for the iblessing iOS security toolkit. This shared library encapsulates binary analysis capabilities including Mach-O parsing, memory emulation, Objective-C runtime introspection, and the scanner framework that enables dynamic analysis of iOS binaries.

For information about the command-line interface that orchestrates this core library, see [CLI Interface and Dispatchers](#3.1). For details about specific analysis modules that build upon this core infrastructure, see [Analysis Modules](#4).

## Library Architecture Overview

The core library exhibits a dual architecture pattern with both legacy "core" components and modern "v2" components, reflecting ongoing architectural evolution while maintaining backward compatibility.

```mermaid
graph TB
    subgraph "iblessing-core Library Architecture"
        subgraph "v2 Architecture (Modern)"
            V2_MACHO["v2/mach-o<br/>mach-o.cpp"]
            V2_MEMORY["v2/memory<br/>memory.cpp"]
            V2_DYLD["v2/dyld<br/>dyld.cpp"]
            V2_OBJC["v2/objc<br/>objc.cpp"]
            V2_UTIL["v2/util<br/>StringUtils.cpp"]
        end
        
        subgraph "Core Architecture (Legacy)"
            CORE_SYMTAB["core/symtab<br/>SymbolTable.cpp"]
            CORE_MEMORY["core/memory<br/>VirtualMemoryV2.cpp"]
            CORE_DISASM["core/disasm<br/>ARM64Disasembler.cpp"]
            CORE_RUNTIME["core/runtime<br/>ObjcRuntime.cpp"]
            CORE_DYLD["core/dyld<br/>DyldSimulator.cpp"]
        end
        
        subgraph "Infrastructure Layer"
            INFRA_OBJ["infra/Object.cpp"]
            SCANNER_CTX["scanner/context<br/>ScannerContext.cpp"]
            SCANNER_DISP["scanner/dispatcher<br/>ScannerDispatcher.cpp"]
        end
        
        subgraph "Analysis Engines"
            ANALYSER_WRAP["v2/analyser/wrapper<br/>AntiWrapper.cpp"]
            ANALYSER_XREF["v2/analyser/xref<br/>FunctionXrefAnalyser.cpp"]
        end
    end
    
    subgraph "External Dependencies"
        EXT_UNICORN["libunicorn.a<br/>CPU Emulation"]
        EXT_CAPSTONE["libcapstone.a<br/>Disassembly"]  
        EXT_KEYSTONE["libkeystone.a<br/>Assembly"]
    end
    
    CORE_MEMORY --> EXT_UNICORN
    CORE_DISASM --> EXT_CAPSTONE
    V2_MACHO --> CORE_SYMTAB
    V2_MEMORY --> CORE_MEMORY
    V2_OBJC --> CORE_RUNTIME
    ANALYSER_WRAP --> CORE_DISASM
    ANALYSER_XREF --> CORE_RUNTIME
    SCANNER_DISP --> SCANNER_CTX
    SCANNER_CTX --> CORE_MEMORY
```

**Sources:** [iblessing/CMakeLists.txt:211-263](), [iblessing/iblessing.xcodeproj/project.pbxproj:555-569]()

## Build Targets and Configuration

The core library provides multiple build configurations to support different deployment scenarios and linking requirements.

| Target | Type | Purpose | Output |
|--------|------|---------|---------|
| `iblessing-core` | Shared Library | Runtime linking for main CLI tool | `libiblessing-core.dylib` |
| `iblessing-core-static` | Static Library | Embedded linking for all-in-one builds | `libiblessing-core.a` |

### Platform-Specific Features

The library includes conditional compilation flags that enable platform-specific functionality:

```mermaid
graph LR
    subgraph "Platform Configuration"
        PLATFORM{"iblessing.PLATFORM"}
        MACOS["macOS"]
        LINUX["Linux"]
        
        CSR_FLAG["IB_CSR_ENABLED<br/>System Integrity Protection"]
        COCOA_FLAG["IB_COCOA_FOUNDATION_ENABLED<br/>Cocoa Frameworks"] 
        DARWIN_FLAG["IB_PLATFORM_DARWIN<br/>Darwin-specific APIs"]
        
        PLATFORM --> MACOS
        PLATFORM --> LINUX
        MACOS --> CSR_FLAG
        MACOS --> COCOA_FLAG  
        MACOS --> DARWIN_FLAG
    end
```

**Sources:** [iblessing/CMakeLists.txt:26-32](), [iblessing/CMakeLists.txt:64-81]()

## Core Module Organization

### Symbol Management Subsystem

The symbol table infrastructure provides centralized management of binary symbols, string tables, and symbol resolution across the analysis pipeline.

```mermaid
graph TD
    subgraph "Symbol Management"
        SYMTAB["SymbolTable.cpp<br/>Central symbol registry"]
        STRINGTAB["StringTable.cpp<br/>String pool management"]
        SYMBOL["Symbol.cpp<br/>Individual symbol representation"]
        
        SYMTAB --> STRINGTAB
        SYMTAB --> SYMBOL
        STRINGTAB --> SYMBOL
    end
    
    subgraph "Runtime Integration"
        OBJC_RUNTIME["ObjcRuntime.cpp<br/>Objective-C symbols"]
        MACHO_LOADER["mach-o.cpp<br/>Binary symbol loading"]
        
        OBJC_RUNTIME --> SYMTAB
        MACHO_LOADER --> SYMTAB
    end
```

**Sources:** [iblessing/CMakeLists.txt:241-243](), [iblessing/iblessing-core/core/symtab/]()

### Memory Emulation Infrastructure

The memory management layer provides virtual memory abstraction with support for both legacy and modern memory models, integrated with Unicorn Engine for CPU emulation.

| Component | File | Responsibility |
|-----------|------|----------------|
| `VirtualMemory` | `core/memory/VirtualMemory.cpp` | Legacy memory interface |
| `VirtualMemoryV2` | `core/memory/VirtualMemoryV2.cpp` | Modern memory management |
| Memory API | `v2/memory/memory.cpp` | V2 memory interface layer |

**Sources:** [iblessing/CMakeLists.txt:226-227](), [iblessing/CMakeLists.txt:256]()

### ARM64 Analysis Components

The disassembly and runtime analysis infrastructure provides ARM64-specific analysis capabilities built on Capstone Engine.

```mermaid
graph TB
    subgraph "ARM64 Analysis Stack"
        DISASM["ARM64Disasembler.cpp<br/>Instruction analysis"]
        REGISTERS["ARM64Registers.cpp<br/>Register state management"] 
        THREADSTATE["ARM64ThreadState.cpp<br/>Thread context"]
        RUNTIME["ARM64Runtime.cpp<br/>Runtime environment"]
        
        DISASM --> REGISTERS
        DISASM --> THREADSTATE
        RUNTIME --> DISASM
        RUNTIME --> REGISTERS
        RUNTIME --> THREADSTATE
    end
    
    subgraph "Objective-C Runtime"
        OBJC_CLASS["ObjcClass.cpp<br/>Class introspection"]
        OBJC_METHOD["ObjcMethod.cpp<br/>Method analysis"]
        OBJC_OBJECT["ObjcObject.cpp<br/>Object representation"]
        OBJC_RUNTIME_CORE["ObjcRuntime.cpp<br/>Runtime coordinator"]
        
        OBJC_RUNTIME_CORE --> OBJC_CLASS
        OBJC_RUNTIME_CORE --> OBJC_METHOD
        OBJC_RUNTIME_CORE --> OBJC_OBJECT
        RUNTIME --> OBJC_RUNTIME_CORE
    end
```

**Sources:** [iblessing/CMakeLists.txt:220-223](), [iblessing/CMakeLists.txt:229-237]()

## Scanner Framework Integration

The core library provides the infrastructure layer for the scanner framework, enabling dynamic analysis through context management and dispatch coordination.

```mermaid
graph LR
    subgraph "Scanner Infrastructure"
        CTX_MGR["ScannerContextManager.cpp<br/>Context lifecycle"]
        CTX["ScannerContext.cpp<br/>Analysis state"]
        WORKDIR["ScannerWorkDirManager.cpp<br/>Working directory"]
        DISPATCHER["ScannerDispatcher.cpp<br/>Scanner coordination"]
        DRIVER["ScannerDisassemblyDriver.cpp<br/>Disassembly driver"]
        
        CTX_MGR --> CTX
        DISPATCHER --> CTX_MGR
        DISPATCHER --> WORKDIR
        DRIVER --> CTX
    end
    
    subgraph "Core Integration"
        MEMORY_SYS["Memory Subsystem"]
        RUNTIME_SYS["Runtime Subsystem"]
        DISASM_SYS["Disassembly Subsystem"]
        
        CTX --> MEMORY_SYS
        CTX --> RUNTIME_SYS
        DRIVER --> DISASM_SYS
    end
```

**Sources:** [iblessing/CMakeLists.txt:248-252](), [iblessing-core/scanner/]()

## Dependency Management

The core library integrates three major external analysis engines through static linking, providing a unified interface for binary analysis operations.

| Engine | Library | Integration Point | Functionality |
|--------|---------|-------------------|---------------|
| Unicorn | `libunicorn.a` | `VirtualMemoryV2` | CPU emulation, execution simulation |
| Capstone | `libcapstone.a` | `ARM64Disasembler` | Instruction disassembly, analysis |
| Keystone | `libkeystone.a` | Core infrastructure | Assembly generation, patching |

The build system ensures these dependencies are properly linked across all build targets through CMake configuration.

**Sources:** [iblessing/CMakeLists.txt:42-51](), [iblessing/iblessing.xcodeproj/project.pbxproj:414-423]()

---

# Page: Memory Management and Emulation

# Memory Management and Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp](iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp)
- [iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp](iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp)
- [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp](iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp)
- [iblessing/iblessing-core/v2/memory/memory.cpp](iblessing/iblessing-core/v2/memory/memory.cpp)
- [iblessing/iblessing-core/v2/memory/memory.hpp](iblessing/iblessing-core/v2/memory/memory.hpp)
- [iblessing/iblessing-core/v2/objc/objc.cpp](iblessing/iblessing-core/v2/objc/objc.cpp)
- [iblessing/iblessing-core/v2/objc/objc.hpp](iblessing/iblessing-core/v2/objc/objc.hpp)

</details>



This document covers iblessing's memory management and emulation subsystem, which provides virtual memory abstraction over Mach-O binaries using the Unicorn CPU emulation engine. The system handles binary loading, memory mapping, address translation, and provides a unified interface for reading/writing emulated memory during analysis.

For information about Objective-C runtime analysis that builds on this memory foundation, see [Objective-C Runtime Analysis](#3.4). For details about how scanners use this emulated memory environment, see [Scanner Framework](#4.1).

## Architecture Overview

The memory management system consists of two primary layers: a high-level `Memory` abstraction and a low-level `VirtualMemoryV2` implementation that interfaces directly with Unicorn Engine.

### Memory Management Architecture

```mermaid
graph TD
    subgraph "High-Level Memory Interface"
        MEMORY["Memory"]
        MEMORY_FACTORY["Memory::createFromMachO()"]
        MEMORY_LOAD["Memory::loadSync()"]
        MEMORY_COPY["Memory::copyToUCEngine()"]
    end
    
    subgraph "Virtual Memory Implementation"
        VM2["VirtualMemoryV2"]
        VM2_LOAD["VirtualMemoryV2::loadWithMachOData()"]
        VM2_MAP["VirtualMemoryV2::mappingMachOToEngine()"]
        VM2_RELOC["VirtualMemoryV2::relocAllRegions()"]
        VM2_IO["Memory I/O Operations"]
    end
    
    subgraph "Legacy File Memory"
        VM1["VirtualMemory"]
        VM1_FILE["fileMemory->mappedFile"]
        VM1_SEGMENTS["Segment/Section Metadata"]
    end
    
    subgraph "External Engines"
        UC["Unicorn Engine"]
        UC_API["uc_mem_map(), uc_mem_write()"]
        KS["Keystone Engine"]
        CS["Capstone Engine"]
    end
    
    subgraph "Integration Targets"
        OBJC["Objc Runtime"]
        SYMTAB["SymbolTable"]
        SCANNERS["Analysis Scanners"]
    end
    
    MEMORY_FACTORY --> MEMORY
    MEMORY --> MEMORY_LOAD
    MEMORY_LOAD --> VM2_LOAD
    MEMORY_COPY --> VM2_MAP
    
    VM2 --> VM2_LOAD
    VM2 --> VM2_MAP
    VM2 --> VM2_RELOC
    VM2 --> VM2_IO
    
    VM2_LOAD --> UC_API
    VM2_MAP --> UC_API
    VM2_RELOC --> KS
    VM2_RELOC --> CS
    
    VM1 --> VM1_FILE
    VM1 --> VM1_SEGMENTS
    VM2 --> VM1
    
    MEMORY --> OBJC
    VM2 --> SYMTAB
    VM2_IO --> SCANNERS
```

Sources: [iblessing/iblessing-core/v2/memory/memory.hpp:20-34](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp:24-63]()

## Memory Loading Pipeline

The memory loading process transforms a Mach-O binary file into an emulated memory environment that analysis modules can interact with.

### Memory Loading Sequence

```mermaid
sequenceDiagram
    participant CLI as "Scanner/CLI"
    participant MEM as "Memory"
    participant VM2 as "VirtualMemoryV2" 
    participant UC as "Unicorn Engine"
    participant MACHO as "MachO Parser"
    participant SYM as "SymbolTable"
    
    CLI->>MEM: createFromMachO(macho)
    MEM->>MEM: Memory(macho)
    CLI->>MEM: loadSync()
    
    MEM->>VM2: make_shared<VirtualMemoryV2>(vm)
    MEM->>VM2: loadWithMachOData(symtab, objcRuntime, mappedFile)
    
    VM2->>UC: uc_open(UC_ARCH_ARM64, UC_MODE_ARM)
    VM2->>VM2: mappingMachOToEngine(symtab, objcRuntime, uc, mappedFile)
    
    VM2->>UC: uc_mem_map(unicorn_vm_start, 12GB, UC_PROT_ALL)
    VM2->>UC: uc_mem_write(vmaddr_base, mappedFile, mappedSize)
    
    loop For each LC_SEGMENT_64
        VM2->>UC: uc_mem_write(segment->vmaddr, data, segment->filesize)
        loop For each section in segment
            VM2->>UC: uc_mem_write(section->addr, data, section->size)
        end
    end
    
    VM2->>UC: uc_mem_write(linkedit_base + symoff, symtab_data, symsize)
    VM2->>UC: uc_mem_write(linkedit_base + stroff, strtab_data, strsize)
    
    MEM->>MEM: Handle relocations with Keystone/Capstone
    MEM->>VM2: relocAllRegions(symtab, objcRuntime)
    
    MEM->>MEM: Create Objc runtime integration
```

Sources: [iblessing/iblessing-core/v2/memory/memory.cpp:23-124](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:51-197]()

## Virtual Memory Implementation

The `VirtualMemoryV2` class provides the core emulation capabilities and memory management interface.

### Memory Layout and Addressing

| Address Range | Purpose | Size | Description |
|---------------|---------|------|-------------|
| `vmaddr_base` | Mach-O Base | Variable | App: 0x100000000, Dylib: 0x0 |
| `vmaddr_base` + 0 | Heap Region | 12GB | General purpose memory allocation |
| `vmaddr_base` + 12GB | Stack Region | Variable | Stack and high memory |

### Memory Operations Interface

The system provides comprehensive memory access operations:

```mermaid
graph LR
    subgraph "Read Operations"
        READ64["read64(address, success)"]
        READ32["read32(address, success)"] 
        READSIZE["readBySize(address, size)"]
        READSTR["readString(address, limit)"]
        READCF["readAsCFString(address)"]
    end
    
    subgraph "Write Operations"
        WRITE64["write64(address, value)"]
        WRITE32["write32(address, value)"]
    end
    
    subgraph "Unicorn Engine Interface"
        UC_READ["uc_mem_read()"]
        UC_WRITE["uc_mem_write()"]
    end
    
    subgraph "Memory Analysis"
        SEGINFO["querySegInfo(address)"]
        ADDR2SEG["addr2segInfo mapping"]
    end
    
    READ64 --> UC_READ
    READ32 --> UC_READ
    READSIZE --> UC_READ
    READSTR --> UC_READ
    READCF --> UC_READ
    
    WRITE64 --> UC_WRITE
    WRITE32 --> UC_WRITE
    
    SEGINFO --> ADDR2SEG
```

Sources: [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:238-387](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp:36-44]()

## Relocation Handling

The memory system handles ARM64 instruction relocations during binary loading to ensure proper address resolution in the emulated environment.

### Relocation Processing Pipeline

```mermaid
graph TD
    subgraph "Relocation Detection"
        ALLRELOCS["vm->allRelocs"]
        RELOCINFO["ib_scattered_relocation_info"]
        TEXTRANGE["Text Section Address Range"]
    end
    
    subgraph "Instruction Analysis"
        CAPSTONE["Capstone Disassembly"]
        ADRP["ADRP Instructions"]
        LDR["LDR Instructions"] 
        ADD["ADD Instructions"]
    end
    
    subgraph "Address Fixup"
        SYMQUERY["symtab->relocQuery()"]
        KEYSTONE["Keystone Assembly"]
        PAGECALC["Page Address Calculation"]
        OFFSETCALC["Page Offset Calculation"]
    end
    
    subgraph "Memory Patching"
        WRITE32["vm2->write32()"]
        TEXTPATCH["textPatch vector"]
        ENGINECOPY["Copy to external engines"]
    end
    
    ALLRELOCS --> RELOCINFO
    RELOCINFO --> TEXTRANGE
    TEXTRANGE --> CAPSTONE
    
    CAPSTONE --> ADRP
    CAPSTONE --> LDR
    CAPSTONE --> ADD
    
    ADRP --> SYMQUERY
    LDR --> SYMQUERY
    ADD --> SYMQUERY
    
    SYMQUERY --> PAGECALC
    SYMQUERY --> OFFSETCALC
    PAGECALC --> KEYSTONE
    OFFSETCALC --> KEYSTONE
    
    KEYSTONE --> WRITE32
    WRITE32 --> TEXTPATCH
    TEXTPATCH --> ENGINECOPY
```

Sources: [iblessing/iblessing-core/v2/memory/memory.cpp:39-116](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:199-236]()

## Integration with Analysis Systems

The memory management system serves as the foundation for higher-level analysis components.

### System Integration Points

```mermaid
graph TB
    subgraph "Memory Foundation"
        MEM_CORE["Memory + VirtualMemoryV2"]
        UC_ENGINE["Unicorn Engine Instance"]
        FILE_MAP["File Memory Mapping"]
    end
    
    subgraph "Objective-C Integration"
        OBJC_RT["ObjcRuntime"]
        OBJC_CLASSES["Class List Loading"]
        OBJC_CATEGORIES["Category List Loading"]
        OBJC_EXTERNAL["External Class References"]
    end
    
    subgraph "Symbol Integration"
        SYMTAB["SymbolTable"]
        RELOCS["Symbol Relocations"]
        CLASSREFS["__objc_classrefs"]
    end
    
    subgraph "Scanner Usage"
        SCANNER_CTX["Scanner Context"]
        METHOD_XREF["ObjcMethodXrefScanner"]
        CLASS_XREF["ObjcClassXrefScanner"]
        WRAPPER["SymbolWrapperScanner"]
    end
    
    MEM_CORE --> UC_ENGINE
    MEM_CORE --> FILE_MAP
    
    UC_ENGINE --> OBJC_RT
    FILE_MAP --> OBJC_CLASSES
    FILE_MAP --> OBJC_CATEGORIES
    
    SYMTAB --> RELOCS
    RELOCS --> CLASSREFS
    CLASSREFS --> OBJC_EXTERNAL
    
    MEM_CORE --> SCANNER_CTX
    OBJC_RT --> METHOD_XREF
    OBJC_RT --> CLASS_XREF
    UC_ENGINE --> WRAPPER
```

Sources: [iblessing/iblessing-core/v2/memory/memory.cpp:119-122](), [iblessing/iblessing-core/v2/objc/objc.cpp:14-47](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:29-50]()

## Engine Copying and External Usage

The memory system supports copying its state to external Unicorn Engine instances for use by analysis scanners.

### Engine Copy Operations

The `copyToUCEngine()` method enables scanners to work with isolated copies of the emulated memory:

| Function | Purpose | Usage |
|----------|---------|-------|
| `Memory::copyToUCEngine(uc_engine *uc)` | Copy memory to external engine | Scanner initialization |
| `VirtualMemoryV2::mappingMachOToEngine()` | Core mapping implementation | Internal and external engines |
| Text patch synchronization | Apply relocations to new engines | Consistency maintenance |

Sources: [iblessing/iblessing-core/v2/memory/memory.cpp:126-142](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:189-196]()

---

# Page: Objective-C Runtime Analysis

# Objective-C Runtime Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp](iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp)
- [iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp](iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp)
- [iblessing/iblessing-core/core/runtime/ObjcCategory.cpp](iblessing/iblessing-core/core/runtime/ObjcCategory.cpp)
- [iblessing/iblessing-core/core/runtime/ObjcCategory.hpp](iblessing/iblessing-core/core/runtime/ObjcCategory.hpp)
- [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp](iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp)
- [iblessing/iblessing-core/core/runtime/ObjcRuntime.hpp](iblessing/iblessing-core/core/runtime/ObjcRuntime.hpp)
- [iblessing/iblessing-core/core/symtab/SymbolTable.cpp](iblessing/iblessing-core/core/symtab/SymbolTable.cpp)

</details>



The Objective-C Runtime Analysis component is responsible for parsing, loading, and managing Objective-C runtime data structures from iOS binaries. This system extracts class hierarchies, method implementations, categories, and runtime metadata to support static analysis and dynamic emulation workflows.

The runtime analysis integrates closely with the memory management system (see [Memory Management and Emulation](#3.3)) and provides foundational data for various scanners (see [Built-in Scanners](#4.2)). For general information about the scanner framework that uses this runtime data, see [Scanner Framework](#4.1).

## Core Runtime Analysis Architecture

The runtime analysis system centers around the `ObjcRuntime` class, which manages runtime metadata extraction and provides APIs for class and method resolution. The system works by parsing Objective-C runtime data structures directly from mapped binary memory.

**Runtime Analysis Component Architecture**

```mermaid
graph TD
    subgraph "Runtime Analysis Core"
        OR["ObjcRuntime"]
        OCRI["ObjcClassRuntimeInfo"]
        OM["ObjcMethod"]
        OC["ObjcCategory"]
        OB["ObjcBlock"]
    end
    
    subgraph "Memory Integration"
        VM2["VirtualMemoryV2"]
        ST["SymbolTable"]
        UC["Unicorn Engine"]
    end
    
    subgraph "Runtime Data Structures"
        CL["__objc_classlist"]
        CAT["__objc_catlist"]
        CREF["__objc_classrefs"]
        METH["__objc_methods"]
        IVAR["__objc_ivars"]
    end
    
    subgraph "Analysis Products"
        CLMAP["classList"]
        A2RI["address2RuntimeInfo"]
        EXTCLS["externalClassRuntimeInfo"]
        CATLIST["categoryList"]
    end
    
    OR --> OCRI
    OR --> OM
    OR --> OC
    OR --> OB
    
    OR --> VM2
    OR --> ST
    VM2 --> UC
    
    CL --> OR
    CAT --> OR
    CREF --> OR
    METH --> OR
    IVAR --> OR
    
    OR --> CLMAP
    OR --> A2RI
    OR --> EXTCLS
    OR --> CATLIST
```

Sources: [iblessing/iblessing-core/core/runtime/ObjcRuntime.hpp:27-66](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:20-225](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.hpp:24-63]()

## Runtime Data Structure Loading

The runtime analysis begins by loading core Objective-C data structures from specific sections in the binary. The `ObjcRuntime` class provides methods to load class lists and category lists from their respective sections.

**Class List Loading Process**

```mermaid
graph LR
    subgraph "Binary Sections"
        CLSECT["__objc_classlist section"]
        CATSECT["__objc_catlist section"]
    end
    
    subgraph "Loading Methods"
        LCL["loadClassList()"]
        LCAT["loadCatList()"]
    end
    
    subgraph "Memory Operations"
        RBS["readBySize()"]
        RS["readString()"]
        R64["read64()"]
    end
    
    subgraph "Runtime Maps"
        CLMAP["classList map"]
        A2CN["address2className"]
        CATLIST["categoryList"]
    end
    
    CLSECT --> LCL
    CATSECT --> LCAT
    
    LCL --> RBS
    LCL --> RS
    LCL --> R64
    
    LCAT --> RBS
    LCAT --> RS
    LCAT --> R64
    
    LCL --> CLMAP
    LCL --> A2CN
    LCAT --> CATLIST
```

The `loadClassList` method reads an array of class pointers from the `__objc_classlist` section and builds internal mappings between class names and addresses. Each class pointer is resolved to extract the class name using `ObjcClassRuntimeInfo::classNameAtAddress`.

Sources: [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:60-78](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:80-97]()

## Class Information Resolution

The runtime system provides multiple ways to resolve class information, supporting both internal classes (defined in the binary) and external classes (referenced from other libraries). The primary entry points are `getClassInfoByAddress` and `getClassInfoByName`.

| Method | Purpose | Fallback Behavior |
|--------|---------|-------------------|
| `getClassInfoByAddress` | Resolve class info from memory address | Realizes from address if not cached |
| `getClassInfoByName` | Resolve class info from class name | Checks external class registry |
| `getClassAddrByName` | Get memory address for class name | Handles `_OBJC_CLASS_$` prefixes |
| `isExistMethod` | Check if method exists in class | Supports external class validation |

**Class Resolution Workflow**

```mermaid
graph TD
    ADDR["Class Address"]
    NAME["Class Name"]
    
    subgraph "Resolution Paths"
        GIA["getClassInfoByAddress()"]
        GIN["getClassInfoByName()"]
        GCAN["getClassAddrByName()"]
    end
    
    subgraph "Cache Lookups"
        A2RI["address2RuntimeInfo"]
        CL["classList"]
        EXTCLS["externalClassRuntimeInfo"]
        N2EXT["name2ExternalClassRuntimeInfo"]
    end
    
    subgraph "Fallback Actions"
        REALIZE["ObjcClassRuntimeInfo::realizeFromAddress()"]
        STRIPPREFIX["Strip _OBJC_CLASS_$ prefix"]
    end
    
    ADDR --> GIA
    NAME --> GIN
    NAME --> GCAN
    
    GIA --> A2RI
    GIA --> EXTCLS
    GIN --> CL
    GIN --> N2EXT
    GCAN --> CL
    GCAN --> N2EXT
    
    GIA --> REALIZE
    GCAN --> STRIPPREFIX
```

Sources: [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:29-50](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:99-112](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:114-124]()

## Category Processing

Objective-C categories are loaded and processed through the `ObjcCategory` class, which parses category data structures and integrates their methods into the appropriate class runtime information. Categories extend existing classes with additional methods without modifying the original class definition.

The category loading process reads the category data structure, extracts instance and class methods, and adds them to the target class's method list. Each method is also registered in the symbol table for analysis purposes.

**Category Data Structure Layout**

```mermaid
graph TD
    subgraph "Category Memory Layout"
        CATADDR["Category Address"]
        NAME["name (offset 0x0)"]
        CLASS["_class (offset 0x8)"]
        INST["inst_meths (offset 0x10)"]
        CLSMETH["class_meths (offset 0x18)"]
        PROTS["prots (offset 0x20)"]
        PROPS["props (offset 0x28)"]
    end
    
    subgraph "Method Loading"
        LMFA["loadMethodsFromAddress()"]
        METHCOUNT["read32(address + 4)"]
        METHLOOP["Method iteration loop"]
    end
    
    subgraph "Method Data"
        SEL["SEL name"]
        TYPES["Method types"]
        IMP["Implementation address"]
    end
    
    CATADDR --> NAME
    CATADDR --> CLASS
    CATADDR --> INST
    CATADDR --> CLSMETH
    
    INST --> LMFA
    CLSMETH --> LMFA
    
    LMFA --> METHCOUNT
    LMFA --> METHLOOP
    
    METHLOOP --> SEL
    METHLOOP --> TYPES
    METHLOOP --> IMP
```

Sources: [iblessing/iblessing-core/core/runtime/ObjcCategory.cpp:19-29](), [iblessing/iblessing-core/core/runtime/ObjcCategory.cpp:31-88](), [iblessing/iblessing-core/core/runtime/ObjcCategory.cpp:90-135]()

## External Class Handling

The runtime system handles references to external classes (classes defined in system frameworks or other libraries) through a specialized relocation and registration mechanism. When the memory system encounters `__objc_classrefs` relocations, it creates external class runtime info entries.

External classes are identified by symbols with the `_OBJC_CLASS_$` prefix and are stored in separate data structures from internal classes. This allows the analysis system to reason about method calls to framework classes even when their implementations are not available.

**External Class Registration Process**

```mermaid
graph LR
    subgraph "Relocation Processing"
        RELOC["SymbolRelocation"]
        CLASSREF["__objc_classrefs section"]
        SYMBOL["_OBJC_CLASS_$ symbol"]
    end
    
    subgraph "External Class Creation"
        EXTINFO["ObjcClassRuntimeInfo"]
        ISEXT["isExternal = true"]
        EXTRACT["Extract class name"]
    end
    
    subgraph "Registration Maps"
        EXTCLS["externalClassRuntimeInfo"]
        N2EXT["name2ExternalClassRuntimeInfo"]
        RI2ADDR["runtimeInfo2address"]
    end
    
    RELOC --> CLASSREF
    CLASSREF --> SYMBOL
    SYMBOL --> EXTINFO
    SYMBOL --> ISEXT
    SYMBOL --> EXTRACT
    
    EXTINFO --> EXTCLS
    EXTINFO --> N2EXT
    EXTINFO --> RI2ADDR
```

This external class handling occurs during the relocation process in `VirtualMemoryV2::relocAllRegions`, specifically when processing relocations in the `__objc_classrefs` section.

Sources: [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:199-236](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:211-228]()

## Method Analysis and Inference

The runtime system provides advanced method analysis capabilities, including method existence checking and method inference for external classes. The `inferNearestMethod` function attempts to resolve method signatures even when they're not directly available in the binary.

| Analysis Function | Purpose | Integration |
|------------------|---------|-------------|
| `isExistMethod` | Validate method exists in class | Used by scanners for call validation |
| `inferNearestMethod` | Resolve method signatures | Integrates with `SimpleSimProcedure` |
| `evalReturnForIvarGetter` | Infer return types for property getters | Supports type propagation analysis |

The method inference system uses type encoding to reconstruct method signatures and integrates with the `SimpleSimProcedure` evaluation system to provide comprehensive method analysis for both internal and external classes.

Sources: [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:135-152](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:192-225](), [iblessing/iblessing-core/core/runtime/ObjcRuntime.cpp:126-133]()

## Integration with Memory and Symbol Systems

The runtime analysis system is tightly integrated with the virtual memory and symbol table systems. The `ObjcRuntime` constructor requires both a `SymbolTable` and `VirtualMemoryV2` instance, establishing the dependency relationships needed for runtime data extraction.

The runtime system uses the virtual memory interface for all memory access operations, including reading strings, parsing data structures, and validating memory regions. Symbol table integration ensures that discovered Objective-C methods are properly registered as symbols for use by other analysis components.

**Memory System Integration Points**

```mermaid
graph TD
    subgraph "Memory Operations"
        READ64["read64()"]
        READSTRING["readString()"]
        READSIZE["readBySize()"]
        READCF["readAsCFString()"]
    end
    
    subgraph "Symbol Operations"
        INSERTSYM["insertSymbol()"]
        GETSYM["getSymbolByAddress()"]
        RELOC["relocSymbol()"]
    end
    
    subgraph "Runtime Analysis"
        LOADCLS["Class loading"]
        LOADCAT["Category loading"]
        METHPARSE["Method parsing"]
        EXTREF["External references"]
    end
    
    READ64 --> LOADCLS
    READSTRING --> LOADCLS
    READSIZE --> LOADCLS
    
    READ64 --> LOADCAT
    READSTRING --> LOADCAT
    
    READSTRING --> METHPARSE
    READ64 --> METHPARSE
    
    INSERTSYM --> METHPARSE
    RELOC --> EXTREF
    GETSYM --> EXTREF
```

Sources: [iblessing/iblessing-core/core/runtime/ObjcRuntime.hpp:29](), [iblessing/iblessing-core/core/runtime/ObjcCategory.cpp:75-82](), [iblessing/iblessing-core/core/memory/VirtualMemoryV2.cpp:224-228]()

---

# Page: Analysis Modules

# Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm](iblessing/iblessing/builtin/scanner/AppInfoScanner.mm)
- [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp)
- [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp)
- [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp](iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp)
- [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.hpp](iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.hpp)
- [iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp](iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp)
- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



Analysis Modules form the core analytical capabilities of iblessing, providing a plugin-based framework for performing different types of binary analysis on iOS applications. The system is organized around two main component types: **Scanners** that extract information from binaries, and **Generators** that transform scanner results into actionable outputs like IDA scripts and analysis reports.

For detailed information about the scanner framework implementation, see [Scanner Framework](#4.1). For generator-specific functionality, see [Generator Framework](#4.3). For core library integration details, see [Core Library (iblessing-core)](#3.2).

## System Architecture

The Analysis Modules system operates through a dispatcher-based architecture where the CLI orchestrates analysis through specialized dispatchers that manage scanner and generator execution.

### Analysis Module Flow

```mermaid
graph TD
    CLI["main.cpp<br/>CLI Entry Point"] --> Parser["ArgumentParser<br/>Command Processing"]
    Parser --> ModeSwitch{"Mode Selection"}
    
    ModeSwitch -->|scan| ScannerDispatcher["ScannerDispatcher<br/>Scanner Orchestration"]
    ModeSwitch -->|generator| GeneratorDispatcher["GeneratorDispatcher<br/>Generator Orchestration"]
    
    ScannerDispatcher --> ScannerRegistry["Scanner Registry<br/>Plugin Registration"]
    GeneratorDispatcher --> GeneratorRegistry["Generator Registry<br/>Plugin Registration"]
    
    ScannerRegistry --> ObjcScanners["Objective-C Scanners"]
    ScannerRegistry --> SymbolScanners["Symbol Scanners"] 
    ScannerRegistry --> SecurityScanners["Security Scanners"]
    ScannerRegistry --> AppScanners["App Info Scanners"]
    
    GeneratorRegistry --> IDAGenerators["IDA Script Generators"]
    GeneratorRegistry --> ServerGenerators["Web Server Generators"]
    GeneratorRegistry --> StatsGenerators["Statistics Generators"]
    
    ObjcScanners --> Reports["Analysis Reports<br/>.iblessing.txt"]
    SymbolScanners --> Reports
    SecurityScanners --> Reports
    AppScanners --> Reports
    
    Reports --> IDAGenerators
    Reports --> ServerGenerators
    Reports --> StatsGenerators
```

Sources: [iblessing/iblessing/main.cpp:26-265]()

### Scanner Registration and Discovery

The system uses a constructor-based registration mechanism where scanners automatically register themselves at program startup:

```mermaid
graph LR
    Constructor["__attribute__((constructor))<br/>Static Registration"] --> ScannerDispatcher["ScannerDispatcher::getInstance()"]
    ScannerDispatcher --> RegisterCall["registerScanner(id, factory)"]
    RegisterCall --> Factory["Lambda Factory Function"]
    Factory --> Instance["Scanner Instance Creation"]
    
    CLI_List["CLI --list"] --> ScannerDispatcher
    ScannerDispatcher --> AllScanners["allScanners()"]
    AllScanners --> Display["Scanner ID + Description Display"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:73-78](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:21-26](), [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm:21-26]()

## Built-in Scanner Types

The system provides several categories of specialized scanners for different analysis tasks:

| Scanner Category | Scanner ID | Purpose | Key Techniques |
|-----------------|------------|---------|----------------|
| **Objective-C Analysis** | `objc-msg-xref` | Method cross-reference analysis | Unicorn emulation, dynamic tracing |
| | `objc-class-xref` | Class cross-reference analysis | Static disassembly, pattern matching |
| **Symbol Analysis** | `symbol-wrapper` | Function wrapper detection | Control flow analysis, call graph |
| | `symbol-xref` | Function cross-reference analysis | Static analysis, symbol resolution |
| **Security Analysis** | `objc-unserialization` | Unsafe deserialization detection | Pattern matching, vulnerability scanning |
| **Application Analysis** | `app-info` | Metadata and configuration extraction | Plist parsing, string analysis |

### Objective-C Analysis Scanners

The `ObjcMethodXrefScanner` represents the most sophisticated scanner, using CPU emulation to trace method calls dynamically:

```mermaid
graph TD
    Start["ObjcMethodXrefScanner::start()"] --> MemLoad["Memory::createFromMachO()"]
    MemLoad --> ObjcLoad["ObjC Runtime Loading"]
    ObjcLoad --> MethodEnum["Method Enumeration"]
    
    MethodEnum --> ThreadPool["pthread Worker Pool"]
    ThreadPool --> UnicornSetup["Unicorn Engine Setup"]
    UnicornSetup --> Hooks["Register Instruction Hooks"]
    
    Hooks --> Emulation["CPU Emulation Loop"]
    Emulation --> MsgSendDetect["objc_msgSend Detection"]
    MsgSendDetect --> CallTrace["Method Call Tracing"]
    CallTrace --> StateManager["ProgramStateManager<br/>Branch Tracking"]
    
    StateManager --> MethodChain["MethodChain Generation"]
    MethodChain --> Serialization["ObjcMethodChainSerializationManager"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:1075-1200](), [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:832-915]()

### Symbol Analysis Scanners

The `SymbolWrapperScanner` identifies function wrappers that obscure direct symbol calls:

```mermaid
graph TD
    SymbolWrapper["SymbolWrapperScanner::start()"] --> MemCreate["Memory::createFromMachO()"]
    MemCreate --> SymbolExpr["Parse symbols= option"]
    SymbolExpr --> WrapperAnalyser["SimpleWrapperAnalyser::create()"]
    
    WrapperAnalyser --> TargetSet["Set targetSymbols"]
    TargetSet --> Analysis["wrapperAnalyser->start()"]
    Analysis --> AntiWrapper["Generate antiWrapper mapping"]
    
    AntiWrapper --> Serialize["SymbolWrapperSerializationManager"]
    Serialize --> Output["_wrapper-graph.iblessing.txt"]
```

Sources: [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:28-61]()

## Scanner Framework Integration

All scanners inherit from the base `Scanner` class and integrate with the core library components:

```mermaid
graph TB
    BaseScanner["Scanner Base Class"] --> Implementation["Concrete Scanner Implementation"]
    Implementation --> MachO["macho: MachO Context"]
    Implementation --> Memory["memory: Memory Manager"]
    Implementation --> ObjC["objc: ObjC Runtime"]
    
    MachO --> SymbolTable["SymbolTable Access"]
    Memory --> VirtualMemory["VirtualMemoryV2"]
    ObjC --> RuntimeInfo["ObjcClassRuntimeInfo"]
    
    Implementation --> Options["options: map<string, string>"]
    Implementation --> Paths["inputPath, outputPath, fileName"]
    
    Options --> Configuration["Scanner-specific Configuration"]
    Paths --> OutputGen["Report Generation"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:9-42](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:9-19]()

## Analysis Techniques and Engine Integration

The scanners leverage multiple analysis engines for comprehensive binary analysis:

```mermaid
graph LR
    Scanner["Scanner Instance"] --> UnicornEng["Unicorn Engine<br/>CPU Emulation"]
    Scanner --> CapstoneEng["Capstone Engine<br/>Disassembly"]
    Scanner --> KeystoneEng["Keystone Engine<br/>Assembly"]
    
    UnicornEng --> DynamicTrace["Dynamic Execution Tracing"]
    UnicornEng --> StateMan["Program State Management"] 
    UnicornEng --> MemEmu["Memory Emulation"]
    
    CapstoneEng --> StaticAnal["Static Code Analysis"]
    CapstoneEng --> InsnDecode["Instruction Decoding"]
    CapstoneEng --> ControlFlow["Control Flow Analysis"]
    
    DynamicTrace --> CallChains["Method Call Chains"]
    StaticAnal --> XRefDetect["Cross-Reference Detection"]
    MemEmu --> RuntimeSim["ObjC Runtime Simulation"]
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:24-42](), [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp:74-153]()

## Scanner Output and Serialization

Scanners produce structured output files that generators can process:

| Output Type | File Pattern | Content | Used By |
|-------------|--------------|---------|---------|
| Method Chains | `*_method-chain.iblessing.txt` | Objective-C method call sequences | IDA script generators |
| Call Snapshots | `*_method-call-snapshot.iblessing.txt` | Method call state snapshots | Analysis tools |
| Wrapper Graphs | `*_wrapper-graph.iblessing.txt` | Function wrapper mappings | Symbol analysis |
| App Info | `*_info.iblessing.txt` | Application metadata and configurations | Security assessment |

The serialization system uses specialized managers for different data types:

```mermaid
graph TD
    ScannerOutput["Scanner Analysis Results"] --> ChainSerial["ObjcMethodChainSerializationManager"]
    ScannerOutput --> SnapshotSerial["ObjcMethodCallSnapshotSerializationManager"] 
    ScannerOutput --> WrapperSerial["SymbolWrapperSerializationManager"]
    
    ChainSerial --> ChainFile["method-chain.iblessing.txt"]
    SnapshotSerial --> SnapshotFile["method-call-snapshot.iblessing.txt"]
    WrapperSerial --> WrapperFile["wrapper-graph.iblessing.txt"]
    
    ChainFile --> Generators["Generator Framework"]
    SnapshotFile --> Generators
    WrapperFile --> Generators
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:29-30](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:52-57]()

---

# Page: Scanner Framework

# Scanner Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing-core/core/runtime/ARM64Runtime.cpp](iblessing/iblessing-core/core/runtime/ARM64Runtime.cpp)
- [iblessing/iblessing-core/core/runtime/ARM64Runtime.hpp](iblessing/iblessing-core/core/runtime/ARM64Runtime.hpp)
- [iblessing/iblessing-core/v2/analyser/wrapper/SimpleWrapperAnalyser.hpp](iblessing/iblessing-core/v2/analyser/wrapper/SimpleWrapperAnalyser.hpp)
- [iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.cpp](iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.cpp)
- [iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.hpp](iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.hpp)
- [iblessing/iblessing.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist](iblessing/iblessing.xcodeproj/project.xcworkspace/xcshareddata/IDEWorkspaceChecks.plist)
- [iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp)

</details>



The Scanner Framework provides the core infrastructure for performing static and dynamic analysis on iOS binaries within iblessing. This framework handles scanner registration, execution lifecycle, ARM64 runtime simulation, and context management for analysis modules.

For information about specific scanner implementations like `ObjcMethodXrefScanner` and `SymbolWrapperScanner`, see [Built-in Scanners](#4.2). For information about how scanner outputs are processed into reports and tools, see [Generator Framework](#4.3).

## Framework Architecture

The Scanner Framework operates as a plugin-based system where individual scanners register themselves with the `ScannerDispatcher` and execute within a shared runtime environment that provides ARM64 instruction simulation and memory management.

```mermaid
graph TB
    subgraph "Scanner Registration & Dispatch"
        REG["__attribute__((constructor))<br/>scannerRegister()"]
        DISP["ScannerDispatcher"]
        FACTORY["Scanner Factory Functions"]
    end
    
    subgraph "Scanner Execution Environment"
        CTX["Scanner Context"]
        VM["VirtualMemoryV2"]
        ARM64["ARM64Runtime"]
        DISASM["ScannerDisassemblyDriver"]
    end
    
    subgraph "Analysis Infrastructure"
        THREAD["ARM64ThreadState"]
        SYMTAB["SymbolTable"]
        OBJC["ObjcRuntime"]
        MEMORY["Memory Management"]
    end
    
    subgraph "Concrete Scanners"
        OCXS["ObjcClassXrefScanner"]
        OMXS["ObjcMethodXrefScanner"] 
        SWS["SymbolWrapperScanner"]
        AIS["AppInfoScanner"]
    end
    
    REG --> DISP
    FACTORY --> DISP
    DISP --> CTX
    
    CTX --> VM
    CTX --> ARM64
    CTX --> DISASM
    
    ARM64 --> THREAD
    VM --> SYMTAB
    VM --> OBJC
    VM --> MEMORY
    
    DISASM --> OCXS
    DISASM --> OMXS
    DISASM --> SWS
    DISASM --> AIS
    
    ARM64 --> OCXS
    ARM64 --> OMXS
```

**Sources:** [iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:24-29](), [iblessing-core/core/runtime/ARM64Runtime.hpp:19-31](), [iblessing-core/core/runtime/ARM64Runtime.cpp:30-32]()

## Scanner Registration and Lifecycle

Scanners use constructor-based auto-registration to integrate with the framework. Each scanner implements a standardized lifecycle managed by the `ScannerDispatcher`.

### Registration Pattern

```mermaid
graph LR
    subgraph "Scanner Implementation"
        IMPL["Scanner Class<br/>(e.g., ObjcClassXrefScanner)"]
        CTOR["__attribute__((constructor))<br/>scannerRegister()"]
        FACTORY["Factory Lambda Function"]
    end
    
    subgraph "Framework Core"
        DISPATCHER["ScannerDispatcher::getInstance()"]
        REGISTRY["registerScanner(name, factory)"]
        LOOKUP["Scanner Name → Factory Map"]
    end
    
    CTOR --> DISPATCHER
    FACTORY --> REGISTRY
    DISPATCHER --> REGISTRY
    REGISTRY --> LOOKUP
    IMPL --> FACTORY
```

Each scanner registers itself using the pattern shown in [ObjcClassXrefScanner.cpp:24-29]():

| Registration Component | Purpose | Example |
|----------------------|---------|---------|
| `__attribute__((constructor))` | Automatic registration on library load | Called before `main()` |
| `ScannerDispatcher::getInstance()` | Singleton registry access | Central scanner management |
| `registerScanner(name, factory)` | Name-to-factory mapping | `"objc-class-xref" → factory` |
| Factory lambda | Scanner instantiation | `[]() { return new ObjcClassXrefScanner(...); }` |

### Scanner Execution Lifecycle

```mermaid
graph TD
    START["Scanner::start()"] --> INIT["Initialize Context"]
    INIT --> LOAD["Load Mach-O & Memory"]
    LOAD --> BIND["ARM64Runtime::bindVirtualMemory()"]
    BIND --> SETUP["Setup Analysis Parameters"]
    SETUP --> DISASM["Start Disassembly Loop"]
    DISASM --> PROCESS["Process Instructions"]
    PROCESS --> ANALYZE["ARM64Runtime::handleInstruction()"]
    ANALYZE --> UPDATE["Update Scanner State"]
    UPDATE --> CHECK{"More Instructions?"}
    CHECK -->|Yes| PROCESS
    CHECK -->|No| RESULTS["Generate Results"]
    RESULTS --> CLEANUP["Cleanup Resources"]
```

**Sources:** [iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:31-215](), [iblessing-core/core/runtime/ARM64Runtime.cpp:34-69]()

## ARM64 Runtime Simulation

The framework provides sophisticated ARM64 instruction simulation through the `ARM64Runtime` class, enabling scanners to trace data flow and analyze program behavior without full emulation.

### Instruction Handling Architecture

```mermaid
graph TB
    subgraph "Instruction Processing Pipeline"
        INSN["cs_insn *insn"]
        DISPATCH["ARM64Runtime::handleInstruction()"]
        HANDLERS["Instruction-Specific Handlers"]
    end
    
    subgraph "Register State Management"
        STATE["ARM64ThreadState::mainThreadState()"]
        REGS["ARM64Register Objects"]
        VALUES["Register Value Tracking"]
    end
    
    subgraph "Memory Simulation"
        VM["VirtualMemoryV2"]
        STORE["storeRegister()"]
        READ["readBySize()"]
    end
    
    subgraph "Specific Handlers"
        ADRP["handleADRP()"]
        ADD["handleADD()"]
        LDR["handleLDR()"]
        STR["handleSTR()"]
        MOV["handleMOV()"]
    end
    
    INSN --> DISPATCH
    DISPATCH --> HANDLERS
    HANDLERS --> ADRP
    HANDLERS --> ADD
    HANDLERS --> LDR
    HANDLERS --> STR
    HANDLERS --> MOV
    
    ADRP --> STATE
    ADD --> STATE
    LDR --> STATE
    STR --> STATE
    MOV --> STATE
    
    STATE --> REGS
    REGS --> VALUES
    
    LDR --> VM
    STR --> VM
    VM --> STORE
    VM --> READ
```

### Supported Instruction Set

The `ARM64Runtime` provides handlers for key instruction categories:

| Instruction Type | Handler Method | Purpose | Example Usage |
|------------------|----------------|---------|---------------|
| Address Calculation | `handleADRP()` | Page-relative addressing | Loading class references |
| Arithmetic | `handleADD()` | Register addition | Address offset calculations |
| Memory Load | `handleLDR()` | Load from memory | Dereferencing pointers |
| Memory Store | `handleSTR()`, `handleSTP()` | Store to memory | Stack operations |
| Data Movement | `handleMOV()` | Register-to-register | Value propagation |

**Sources:** [iblessing-core/core/runtime/ARM64Runtime.cpp:34-69](), [iblessing-core/core/runtime/ARM64Runtime.cpp:259-275](), [iblessing-core/core/runtime/ARM64Runtime.cpp:277-354]()

## Context Management and Work Directories

Scanners operate within a managed context that provides access to shared resources and maintains state isolation between different analysis passes.

### Scanner Context Structure

```mermaid
graph TB
    subgraph "Scanner Context Environment"
        MACHO["MachO Binary Context"]
        MEMORY["Memory Object"]
        OPTIONS["Scanner Options Map"]
        WORKDIR["Work Directory"]
    end
    
    subgraph "Shared Resources"
        SYMTAB["SymbolTable"]
        OBJC["ObjcRuntime"]
        DYLD["Dyld Simulator"]
        VM["VirtualMemoryV2"]
    end
    
    subgraph "Analysis State"
        PROGRESS["Progress Tracking"]
        RESULTS["Scanner Results"]
        XREFS["Cross-Reference Maps"]
        ANNOTATIONS["Code Annotations"]
    end
    
    MACHO --> SYMTAB
    MACHO --> OBJC
    MEMORY --> VM
    MEMORY --> DYLD
    
    OPTIONS --> WORKDIR
    WORKDIR --> RESULTS
    WORKDIR --> XREFS
    WORKDIR --> ANNOTATIONS
    
    VM --> PROGRESS
```

### Context Initialization Pattern

As demonstrated in [ObjcClassXrefScanner.cpp:41-44](), scanners follow a standard context initialization:

1. **Memory Loading**: `shared_ptr<Memory> memory = Memory::createFromMachO(macho)`
2. **Runtime Binding**: `ARM64Runtime::bindVirtualMemory(memory->virtualMemory)`  
3. **Resource Access**: Access to `memory->objc`, `memory->fileMemory`, `macho->context->symtab`
4. **Option Processing**: Parse scanner-specific options from `options` map

**Sources:** [iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:41-68](), [iblessing-core/core/runtime/ARM64Runtime.cpp:30-32]()

## Disassembly Integration

The framework integrates with the Capstone disassembly engine through the `ScannerDisassemblyDriver`, providing event-driven instruction processing with progress tracking and error handling.

### Disassembly Event Flow

```mermaid
graph LR
    subgraph "Disassembly Setup"
        TEXTSECT["__TEXT,__text Section"]
        CODEDATA["Raw Code Bytes"]
        STARTADDR["Start Address"]
        ENDADDR["End Address"]
    end
    
    subgraph "Event Processing"
        DISASM["ARM64Disassembler"]
        CALLBACK["Disassembly Callback"]
        SUCCESS["success bool"]
        INSN["cs_insn *insn"]
        STOP["*stop flag"]
    end
    
    subgraph "Scanner Processing"
        PATTERN["Pattern Matching"]
        RUNTIME["ARM64Runtime Simulation"]
        XREF["Cross-Reference Detection"]
        PROGRESS["Progress Reporting"]
    end
    
    TEXTSECT --> CODEDATA
    CODEDATA --> DISASM
    STARTADDR --> DISASM
    ENDADDR --> DISASM
    
    DISASM --> CALLBACK
    CALLBACK --> SUCCESS
    CALLBACK --> INSN
    CALLBACK --> STOP
    
    SUCCESS --> PATTERN
    INSN --> RUNTIME
    RUNTIME --> XREF
    XREF --> PROGRESS
```

### Event Callback Pattern

The disassembly integration uses a callback pattern as shown in [ObjcClassXrefScanner.cpp:115-191]():

```cpp
disasm->startDisassembly(codeData, startAddr, [&](bool success, cs_insn *insn, bool *stop, ARM64PCRedirect **redirect) {
    // Pattern: Check for instruction sequences like ADRP + ADD
    if (strcmp(insn->mnemonic, "adrp") == 0) {
        ARM64Runtime::handleADRP(insn, nullptr, nullptr, false);
    }
    if (strcmp(last_mnemonic.c_str(), "adrp") == 0 && strcmp(insn->mnemonic, "add") == 0) {
        // Process address calculations and detect cross-references
    }
});
```

| Callback Parameter | Purpose | Scanner Usage |
|-------------------|---------|---------------|
| `bool success` | Disassembly status | Skip processing on failure |
| `cs_insn *insn` | Current instruction | Pattern matching and analysis |
| `bool *stop` | Early termination | Set to halt processing |
| `ARM64PCRedirect **redirect` | Control flow changes | Handle jumps and calls |

**Sources:** [iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:115-191](), [iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.cpp:81-172]()

---

# Page: Built-in Scanners

# Built-in Scanners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing-core/core/runtime/ARM64Runtime.cpp](iblessing/iblessing-core/core/runtime/ARM64Runtime.cpp)
- [iblessing/iblessing-core/core/runtime/ARM64Runtime.hpp](iblessing/iblessing-core/core/runtime/ARM64Runtime.hpp)
- [iblessing/iblessing-core/v2/analyser/wrapper/SimpleWrapperAnalyser.hpp](iblessing/iblessing-core/v2/analyser/wrapper/SimpleWrapperAnalyser.hpp)
- [iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.cpp](iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.cpp)
- [iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.hpp](iblessing/iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.hpp)
- [iblessing/iblessing-sample/insecureUnserialization/InsecureUnSerialization.h](iblessing/iblessing-sample/insecureUnserialization/InsecureUnSerialization.h)
- [iblessing/iblessing-sample/insecureUnserialization/InsecureUnSerialization.m](iblessing/iblessing-sample/insecureUnserialization/InsecureUnSerialization.m)
- [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm](iblessing/iblessing/builtin/scanner/AppInfoScanner.mm)
- [iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp)
- [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp)
- [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp](iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp)
- [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp](iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp)
- [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.hpp](iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.hpp)
- [iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp](iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp)

</details>



This page documents the built-in scanner implementations that perform specific types of binary analysis in iblessing. These scanners analyze iOS binaries to extract security-relevant information, method cross-references, class relationships, and application metadata.

For information about the scanner framework and how to create custom scanners, see [Scanner Framework](#4.1). For details on how scanner outputs are processed into actionable formats, see [Generator Framework](#4.3).

## Scanner Registration and Architecture

All built-in scanners follow a consistent registration pattern using constructor attributes and the `ScannerDispatcher`. Each scanner inherits from the base `Scanner` class and registers itself at startup.

```mermaid
graph TD
    subgraph "Scanner Registration System"
        SD["ScannerDispatcher"] --> |"registerScanner()"| REG["Scanner Registry"]
        REG --> OMXS["ObjcMethodXrefScanner"]
        REG --> OCXS["ObjcClassXrefScanner"]
        REG --> SWS["SymbolWrapperScanner"]
        REG --> SXREFS["SymbolXREFScanner"]
        REG --> OUS["ObjcUnserializationScanner"]
        REG --> AIS["AppInfoScanner"]
    end
    
    subgraph "Scanner Base Components"
        SCANNER["Scanner base class"]
        MACHO["shared_ptr<MachO> macho"]
        MEMORY["shared_ptr<Memory> memory"]
        OPTIONS["map<string, string> options"]
    end
    
    OMXS --> SCANNER
    OCXS --> SCANNER
    SWS --> SCANNER
    SXREFS --> SCANNER
    OUS --> SCANNER
    AIS --> SCANNER
    
    SCANNER --> MACHO
    SCANNER --> MEMORY
    SCANNER --> OPTIONS
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:73-78](), [iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:24-29](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:21-26]()

## Objective-C Analysis Scanners

### ObjcMethodXrefScanner

The `ObjcMethodXrefScanner` performs comprehensive dynamic analysis of Objective-C method calls using CPU emulation. It tracks `objc_msgSend` calls through ARM64 instruction emulation to build method call chains and snapshots.

**Registration**: `"objc-msg-xref"`

**Key Features**:
- ARM64 CPU emulation using Unicorn Engine
- Dynamic method call tracking with state management
- Block capture analysis for closure detection
- Multi-threaded analysis with pthread worker pools
- Method chain serialization and call snapshot generation

**Analysis Techniques**:
- Unicorn Engine emulation with instruction hooks
- ARM64 register state simulation via `ARM64ThreadState`
- Memory exception handling for unmapped regions
- Branch path exploration with `ProgramStateManager`

Sources: [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:75-77](), [iblessing/iblessing/builtin/scanner/ObjcMethodXrefScanner.cpp:384-796]()

### ObjcClassXrefScanner

The `ObjcClassXrefScanner` locates cross-references to specific Objective-C classes through static disassembly analysis.

**Registration**: `"objc-class-xref"`

**Required Options**: `classes=<class1>,<class2>` - Comma-separated list of target class names

**Analysis Process**:
1. Resolves class addresses from Objective-C runtime metadata
2. Disassembles `__TEXT,__text` section using Capstone Engine
3. Tracks `adrp`/`add` and `adrp`/`ldr` instruction patterns
4. Identifies class reference locations and symbolicates callers

Sources: [iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:26-28](), [iblessing/iblessing/builtin/scanner/ObjcClassXrefScanner.cpp:31-215]()

### ObjcUnserializationScanner

The `ObjcUnserializationScanner` detects potential insecure deserialization vulnerabilities by analyzing usage patterns of `NSKeyedUnarchiver` and `UIPasteboard`.

**Analysis Methodology**:
- Locates class references through dyld binding analysis
- Scans for dangerous unarchiver method calls:
  - `unarchiveObjectWithData:`
  - `unarchiveTopLevelObjectWithData:error:`
  - `unarchiveObjectWithFile:`
- Cross-references findings with symbol table information

Sources: [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp:25-271]()

```mermaid
graph LR
    subgraph "Objective-C Scanner Analysis Flow"
        DYLD["Dyld Binding"] --> CLASSREF["Class References"]
        CLASSREF --> DISASM["ARM64 Disassembly"]
        DISASM --> PATTERN["Pattern Matching"]
        PATTERN --> XREFS["Cross-References"]
        XREFS --> SYMTAB["Symbol Table Lookup"]
    end
    
    subgraph "Detection Targets"
        NSARCHIVER["NSKeyedUnarchiver"]
        PASTEBOARD["UIPasteboard"]
        METHODS["unarchiveObjectWithData:<br/>unarchiveTopLevelObjectWithData:error:<br/>unarchiveObjectWithFile:"]
    end
    
    CLASSREF --> NSARCHIVER
    CLASSREF --> PASTEBOARD
    PATTERN --> METHODS
```

Sources: [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp:28-49](), [iblessing/iblessing/builtin/scanner/ObjcUnserializationScanner.cpp:235-241]()

## Symbol Analysis Scanners

### SymbolWrapperScanner

The `SymbolWrapperScanner` identifies function wrappers that obscure direct symbol calls, using the `SimpleWrapperAnalyser` for pattern detection.

**Registration**: `"symbol-wrapper"`

**Required Options**: `symbols=<symbol1>,<symbol2>` or `symbols=*`

**Output**: Generates wrapper graph files (`_wrapper-graph.iblessing.txt`) showing wrapper relationships

Sources: [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:23-25](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:46-53]()

### SymbolXREFScanner

The `SymbolXREFScanner` performs function-level cross-reference analysis using the `FunctionXrefAnalyser`.

**Registration**: `"symbol-xref"`

**Required Options**: `symbols=<symbol1>,<symbol2>` or `symbols=*`

**Analysis Output**: Function address ranges and call relationships

Sources: [iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp:22-24](), [iblessing/iblessing/builtin/scanner/SymbolXREFScanner.cpp:45-56]()

## Application Analysis Scanners

### AppInfoScanner

The `AppInfoScanner` extracts comprehensive application metadata from iOS app bundles, including security configurations and deep link analysis.

**Registration**: `"app-info"`

**Analysis Capabilities**:
- **Info.plist Parsing**: Bundle identifiers, version information, executable names
- **Security Configuration Analysis**: ATS (App Transport Security) settings, HTTP allowances
- **Deep Link Discovery**: URL schemes, callout whitelists
- **Privacy Permission Scanning**: Privacy usage descriptions and permissions
- **String Literal Analysis**: URL discovery from binary string literals

**Options**:
- `infoName=<filename>`: Specify custom Info.plist filename
- `privacy=true`: Enable privacy permission scanning

```mermaid
graph TD
    subgraph "AppInfoScanner Analysis Pipeline"
        BUNDLE["App Bundle"] --> PLIST["Info.plist Parser"]
        BUNDLE --> BINARY["Binary Strings Extraction"]
        
        PLIST --> META["App Metadata"]
        PLIST --> ATS["ATS Configuration"]
        PLIST --> DEEPLINKS["Deep Link Schemes"]
        PLIST --> PRIVACY["Privacy Permissions"]
        
        BINARY --> STRINGS["/usr/bin/strings"]
        STRINGS --> REGEX["URL Pattern Matching"]
        REGEX --> URLCATS["URL Categories"]
        
        META --> REPORT["Final Report"]
        ATS --> REPORT
        DEEPLINKS --> REPORT
        PRIVACY --> REPORT
        URLCATS --> REPORT
    end
    
    subgraph "Privacy Permission Map"
        PRIVMAP["PrivacyMap<br/>NSCameraUsageDescription<br/>NSLocationWhenInUseUsageDescription<br/>NSMicrophoneUsageDescription<br/>..."]
    end
    
    PRIVACY --> PRIVMAP
```

Sources: [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm:22-25](), [iblessing/iblessing/builtin/scanner/AppInfoScanner.mm:88-327]()

## Scanner Analysis Components

Built-in scanners leverage shared analysis components from the core library:

| Component | Purpose | Used By |
|-----------|---------|---------|
| `ARM64Runtime` | ARM64 instruction simulation | ObjcMethodXrefScanner, ObjcClassXrefScanner |
| `VirtualMemoryV2` | Memory emulation and mapping | ObjcMethodXrefScanner, ObjcUnserializationScanner |
| `ARM64ThreadState` | Register state management | ObjcMethodXrefScanner, ObjcClassXrefScanner |
| `SimpleWrapperAnalyser` | Wrapper function detection | SymbolWrapperScanner |
| `FunctionXrefAnalyser` | Function cross-reference analysis | SymbolXREFScanner |
| `SymbolTable` | Symbol resolution and lookup | All scanners |

Sources: [iblessing-core/core/runtime/ARM64Runtime.hpp:19-31](), [iblessing-core/v2/analyser/wrapper/SimpleWrapperAnalyser.hpp:23-55](), [iblessing-core/v2/analyser/xref/FunctionXrefAnalyser.hpp:35-52]()

## Scanner Output Integration

All scanners produce structured output that integrates with the generator framework:

- **Serialization Managers**: Handle structured report generation
- **File Output**: Generate `.iblessing.txt` reports in designated output directories  
- **Data Structures**: Use consistent data formats for downstream processing

The scanners form the foundation for higher-level analysis workflows, with their outputs feeding into IDA script generation, web-based visualization, and statistical analysis tools.

Sources: [iblessing/iblessing/builtin/serialization/SymbolWrapperSerializationManager.hpp](), [iblessing/iblessing/builtin/scanner/SymbolWrapperScanner.cpp:50-57]()

---

# Page: Generator Framework

# Generator Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [iblessing/iblessing/main.cpp](iblessing/iblessing/main.cpp)

</details>



The Generator Framework is iblessing's secondary processing system that transforms analysis reports produced by scanners into actionable outputs for reverse engineering workflows. Generators consume structured report files and produce various outputs including IDA Pro scripts, web-based query interfaces, and statistical summaries.

For information about the primary analysis phase that produces input reports for generators, see [Scanner Framework](#4.1) and [Built-in Scanners](#4.2).

## Purpose and Architecture

The Generator Framework implements a two-stage analysis architecture where scanners perform the heavy computational work of binary analysis, and generators provide user-friendly interfaces to consume the results. This separation allows multiple output formats to be generated from a single analysis run without repeating expensive emulation and disassembly operations.

### Generator Architecture Overview

```mermaid
graph TD
    subgraph "Input_Sources" ["Input Sources"]
        OBJC_REPORT["objc-msg-xref Scanner Report<br/>WeChat_method-xrefs.iblessing.txt"]
        WRAPPER_REPORT["symbol-wrapper Scanner Report<br/>Aweme_wrapper-graph.iblessing.txt"]
        CLASS_REPORT["objc-class-xref Scanner Report<br/>NSPredicate_class-xrefs.iblessing.txt"]
    end
    
    subgraph "Generator_Framework" ["Generator Framework"]
        GEN_DISPATCHER["GeneratorDispatcher"]
        GEN_REGISTRY["Generator Registry"]
        
        subgraph "Generator_Types" ["Generator Types"]
            IDA_GEN["IDA Script Generators"]
            SERVER_GEN["Web Server Generators"]
            STATS_GEN["Statistics Generators"]
        end
    end
    
    subgraph "Output_Products" ["Output Products"]
        IDA_SCRIPTS["IDA Python Scripts<br/>.iblessing.py"]
        WEB_SERVER["HTTP Query Server<br/>127.0.0.1:2345"]
        STATISTICS["Analysis Statistics<br/>Report Summaries"]
    end
    
    OBJC_REPORT --> GEN_DISPATCHER
    WRAPPER_REPORT --> GEN_DISPATCHER
    CLASS_REPORT --> GEN_DISPATCHER
    
    GEN_DISPATCHER --> GEN_REGISTRY
    GEN_REGISTRY --> IDA_GEN
    GEN_REGISTRY --> SERVER_GEN
    GEN_REGISTRY --> STATS_GEN
    
    IDA_GEN --> IDA_SCRIPTS
    SERVER_GEN --> WEB_SERVER
    STATS_GEN --> STATISTICS
```

Sources: [README.md:101-104](), [iblessing/iblessing/main.cpp:125-132]()

### Generator Dispatch Process

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant GD as "GeneratorDispatcher"
    participant GEN as "Specific Generator"
    participant FS as "File System"
    
    CLI->>GD: start(generatorId, options, filePath, outputPath)
    GD->>GD: allGenerators()
    GD->>GEN: create generator instance
    GD->>FS: validate input file exists
    GD->>GEN: init(options)
    GD->>GEN: start(inputPath, outputPath)
    GEN->>FS: read scanner report
    GEN->>GEN: process report data
    GEN->>FS: write output files
    GEN-->>GD: return status
    GD-->>CLI: return exit code
```

Sources: [iblessing/iblessing/main.cpp:188-191](), [iblessing/iblessing/main.cpp:150-186]()

## Built-in Generators

The framework includes several built-in generators that handle common reverse engineering tasks. Each generator is identified by a unique string identifier and processes specific report formats.

| Generator ID | Input Report Type | Output Product | Purpose |
|--------------|-------------------|----------------|---------|
| `objc-msg-xref-server` | objc-msg-xref scanner | HTTP web server | Interactive cross-reference queries |
| `ida-objc-msg-xref` | objc-msg-xref scanner | IDA Python script | Add cross-references to IDA Pro |
| `ida-symbol-wrapper-naming` | symbol-wrapper scanner | IDA Python script | Rename wrapper functions in IDA Pro |
| `objc-msg-xref-statistic` | objc-msg-xref scanner | Statistics report | Analysis metrics and summaries |

Sources: [README.md:164-169](), [iblessing/iblessing/main.cpp:116-133]()

### IDA Script Generators

IDA script generators produce Python scripts that integrate analysis results directly into IDA Pro's reverse engineering environment.

#### objc-msg-xref IDA Generator

Processes Objective-C method cross-reference reports and generates IDA Python scripts that add cross-reference annotations:

```
iblessing -m generator -i ida-objc-msg-xref -f WeChat_method-xrefs.iblessing.txt
```

The generated script contains `ida_xref.add_cref()` calls that establish code cross-references between calling sites and target methods. This enables IDA Pro's built-in cross-reference navigation features for Objective-C method calls that are normally obscured by `objc_msgSend` indirection.

Sources: [README.md:367-409]()

#### symbol-wrapper-naming IDA Generator

Processes symbol wrapper detection reports and generates IDA Python scripts that rename wrapper functions and apply proper function prototypes:

```
iblessing -m generator -i ida-symbol-wrapper-naming -f Aweme_wrapper-graph.iblessing.txt
```

The output script uses `idc.set_name()` and `idc.apply_type()` to transform generic wrapper functions into properly typed function calls, improving decompiler output quality.

Sources: [README.md:475-509]()

### Web Server Generators

#### objc-msg-xref-server Generator

Creates an interactive HTTP server for querying Objective-C method cross-references. The server provides a web interface accessible at `http://127.0.0.1:2345` by default.

```
iblessing -m generator -i objc-msg-xref-server -f WeChat_method-xrefs.iblessing.txt
```

Server configuration can be customized using the `-d` option:

```
iblessing -m generator -i objc-msg-xref-server -f report.txt -d 'host=0.0.0.0;port=12345'
```

The server loads method chain databases from scanner reports and provides search functionality for exploring call graphs and method relationships.

Sources: [README.md:334-365]()

## CLI Integration

The Generator Framework integrates with iblessing's command-line interface through the `GeneratorDispatcher` class. The CLI parsing logic handles generator-specific arguments and options.

### Command Structure

```
iblessing -m generator -i <generator-id> -f <input-report> [-o <output-path>] [-d <options>]
```

### Argument Processing

The CLI processes generator arguments through the following sequence:

1. **Mode Selection**: `-m generator` activates generator mode
2. **Generator ID**: `-i <generator-id>` specifies which generator to invoke
3. **Input File**: `-f <path>` specifies the scanner report file to process
4. **Output Path**: `-o <path>` optionally specifies output directory (defaults to current working directory)
5. **Extra Options**: `-d <key=value;key=value>` provides generator-specific configuration

Sources: [iblessing/iblessing/main.cpp:150-191]()

### Option Parsing

Generator options are parsed from semicolon-delimited key-value pairs in the `-d` argument. The parsing logic splits on semicolons, then on equals signs to build a configuration map:

```cpp
map<string, string> options;
if (parser.exists("data")) {
    string extraData = parser.get<string>("data");
    vector<string> ops = StringUtils::split(extraData, ';');
    for (string op : ops) {
        vector<string> lr = StringUtils::split(op, '=');
        if (lr.size() != 2) {
            // Error handling
        }
        options[lr[0]] = lr[1];
    }
}
```

Sources: [iblessing/iblessing/main.cpp:172-186]()

## Report Format Processing

Generators consume structured report files produced by scanners. These reports follow standardized formats that enable generators to parse and process analysis results consistently.

### Report Format Examples

#### Objective-C Method Cross-Reference Reports

Reports from the `objc-msg-xref` scanner use a CSV-like format with the following structure:

```
iblessing methodchains,ver:0.2;
chainId,sel,prefix,className,methodName,prevMethods,nextMethods
182360,0x1008a0ab8,+[A8KeyControl initialize],+,A8KeyControl,initialize,[],[4429#0x1008a1064@4376#0x1008a1050@13769#0x1008a10d0]
```

Each line represents a method call relationship with chain identifiers, selector addresses, class information, and linked method references.

Sources: [README.md:319-330]()

#### Symbol Wrapper Reports

Reports from the `symbol-wrapper` scanner describe detected wrapper functions:

```
iblessing symbol-wrappers,ver:0.1;
wrapperId;address;name;prototype
0;0x100022190;_objc_retainAutoreleasedReturnValue;id __usercall f@<x0>(id@<x0>)
```

Each entry identifies a wrapper function with its address, target symbol name, and proper function prototype for type reconstruction.

Sources: [README.md:460-471]()

### Error Handling

Generators implement robust error handling for malformed report lines. The processing logic includes validation and skipping of corrupted entries while continuing to process valid data:

```
[-] bad line 104467,0x0,+[TPLock P,	],+,TPLock,P,	,[104426#0x1043b9904],[]
[-] bad line 114905,0x0,?[0x108ce1578 (,],?,0x108ce1578,(,,[114900#0x1011e8c68],[]
[+] load storage from disk succeeded!
```

Sources: [README.md:355-361](), [README.md:382-387]()

## Extension and Development

The Generator Framework is designed for extensibility, allowing developers to create custom generators for specialized output formats or integration with other reverse engineering tools.

### Generator Interface

New generators implement a standard interface that includes:

- **Identifier**: Unique string identifier for CLI selection
- **Description**: Human-readable description for help text
- **Initialization**: Configuration from command-line options
- **Processing**: Main logic for transforming input reports to output products

### Registration System

Generators are registered with the `GeneratorDispatcher` through a plugin-style system that allows enumeration and dynamic instantiation based on CLI identifiers.

Sources: [iblessing/iblessing/main.cpp:125-132]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [compile-cmake.command](compile-cmake.command)
- [compile-cmake.sh](compile-cmake.sh)
- [copy-headers.sh](copy-headers.sh)
- [doc/heap.md](doc/heap.md)
- [iblessing/CMakeLists.txt](iblessing/CMakeLists.txt)

</details>



This document provides a comprehensive guide for developers who want to build, modify, or extend the iblessing iOS security analysis toolkit. It covers the build system architecture, development workflow, extension mechanisms, and CI/CD pipeline.

For information about creating custom scanners and generators, see [Plugin Development](#5.2). For details about the build system configuration, see [Build System](#5.1). For testing and sample implementations, see [Sample Code and Testing](#5.3).

## Build System Architecture

The iblessing project uses a CMake-based build system with support for multiple platforms and build configurations. The system is designed to handle complex dependencies and provides both shared and static library builds.

### Build Target Architecture

```mermaid
graph TD
    subgraph "External Dependencies"
        CAPSTONE["libcapstone.a<br/>ARM64 Disassembly"]
        UNICORN["libunicorn.a<br/>CPU Emulation"] 
        KEYSTONE["libkeystone.a<br/>ARM64 Assembly"]
    end
    
    subgraph "Core Libraries"
        CORE_SHARED["iblessing-core.dylib/.so<br/>Shared Library"]
        CORE_STATIC["iblessing-core-static.a<br/>Static Library"]
    end
    
    subgraph "Executables"
        IBLESSING["iblessing<br/>Main Executable"]
        IBLESSING_ALL["iblessing-all<br/>Static Linked"]
    end
    
    subgraph "Source Components"
        CORE_SOURCES["iblessing-core.SOURCE_LIST<br/>Core Implementation"]
        CLI_SOURCES["iblessing.SOURCE_LIST<br/>CLI and Plugins"]
        MAIN_CPP["main.cpp<br/>Entry Point"]
    end
    
    CAPSTONE --> CORE_SHARED
    CAPSTONE --> CORE_STATIC
    UNICORN --> CORE_SHARED
    UNICORN --> CORE_STATIC
    KEYSTONE --> CORE_SHARED
    KEYSTONE --> CORE_STATIC
    
    CORE_SOURCES --> CORE_SHARED
    CORE_SOURCES --> CORE_STATIC
    
    CLI_SOURCES --> IBLESSING
    CLI_SOURCES --> IBLESSING_ALL
    MAIN_CPP --> IBLESSING
    MAIN_CPP --> IBLESSING_ALL
    
    CORE_SHARED --> IBLESSING
    CORE_STATIC --> IBLESSING_ALL
```

Sources: [CMakeLists.txt:34-54]()

### Platform Configuration Matrix

| Platform | Compiler | Features | Build Targets |
|----------|----------|----------|---------------|
| macOS | clang/gcc | CSR_ENABLED, COCOA_FOUNDATION_ENABLED | iblessing-darwin, iblessing-darwin-all |
| Linux | gcc | Basic functionality | iblessing-linux, iblessing-linux-all |

The build system uses conditional compilation with platform-specific macro definitions:

```mermaid
graph LR
    subgraph "Platform Detection"
        CMAKE_PLATFORM["iblessing.PLATFORM<br/>macos/linux"]
    end
    
    subgraph "macOS Features"
        CSR["IB_CSR_ENABLED<br/>System Integrity Protection"]
        COCOA["IB_COCOA_FOUNDATION_ENABLED<br/>Foundation Framework"]
        DARWIN["IB_PLATFORM_DARWIN<br/>Darwin APIs"]
    end
    
    subgraph "Linux Features"
        STDC_FS["stdc++fs<br/>Filesystem Library"]
        DL["dl<br/>Dynamic Loading"]
    end
    
    CMAKE_PLATFORM -->|"macos"| CSR
    CMAKE_PLATFORM -->|"macos"| COCOA
    CMAKE_PLATFORM -->|"macos"| DARWIN
    CMAKE_PLATFORM -->|"linux"| STDC_FS
    CMAKE_PLATFORM -->|"linux"| DL
```

Sources: [CMakeLists.txt:13-32](), [CMakeLists.txt:64-81](), [CMakeLists.txt:56-61]()

## Development Workflow

### Build Process

The development build process follows a structured sequence that ensures all dependencies are properly compiled and linked:

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant SCRIPT as "compile-cmake.command"
    participant DEPS as "External Dependencies"
    participant CMAKE as "CMake Build System"
    participant OUTPUT as "Build Artifacts"
    
    DEV->>SCRIPT: Execute build script
    SCRIPT->>DEPS: Build capstone (make)
    SCRIPT->>DEPS: Build unicorn (UNICORN_ARCHS="arm aarch64 x86")
    SCRIPT->>DEPS: Build keystone (make-lib.sh)
    SCRIPT->>SCRIPT: Copy libraries to vendor/libs/
    SCRIPT->>CMAKE: Configure platform (-Diblessing.PLATFORM)
    CMAKE->>CMAKE: Generate build files
    CMAKE->>OUTPUT: Build executables and libraries
    SCRIPT->>OUTPUT: Rename platform-specific binaries
    SCRIPT->>OUTPUT: Package framework headers
    OUTPUT->>DEV: iblessing-{platform}, framework.tar.gz
```

Sources: [compile-cmake.command:7-34](), [compile-cmake.command:36-42]()

### Source Code Organization

The project maintains a clear separation between core functionality and platform-specific implementations:

```mermaid
graph TD
    subgraph "Include Directories"
        VENDOR_INCLUDES["iblessing.VENDOR_INCLUDES<br/>capstone, unicorn, keystone"]
        SOURCE_INCLUDES["iblessing.SOURCE_INCLUDES<br/>Core and CLI modules"]
        CORE_INCLUDES["iblessing-core.SOURCE_INCLUDES<br/>Core library only"]
    end
    
    subgraph "Source Lists"
        CLI_LIST["iblessing.SOURCE_LIST<br/>Scanners, Generators, Tests"]
        CORE_LIST["iblessing-core.SOURCE_LIST<br/>Memory, Runtime, Analysis"]
    end
    
    subgraph "Conditional Sources"
        CSR_SOURCES["csrutil.cpp<br/>macOS SIP Management"]
        COCOA_SOURCES["AppInfoScanner.mm<br/>Foundation Framework"]
    end
    
    SOURCE_INCLUDES --> CLI_LIST
    CORE_INCLUDES --> CORE_LIST
    
    CLI_LIST --> CSR_SOURCES
    CLI_LIST --> COCOA_SOURCES
    
    VENDOR_INCLUDES --> CLI_LIST
    VENDOR_INCLUDES --> CORE_LIST
```

Sources: [CMakeLists.txt:83-130](), [CMakeLists.txt:172-209](), [CMakeLists.txt:265-279]()

## Extension Architecture

### Plugin Registry System

The iblessing framework provides a plugin registry system that allows developers to extend functionality through modular components:

```mermaid
graph TD
    subgraph "Plugin Framework"
        REGISTRY["PluginRegistry.cpp<br/>Plugin Management"]
        DISPATCHER["ScannerDispatcher<br/>Plugin Orchestration"]
        CONTEXT["ScannerContext<br/>Execution Environment"]
    end
    
    subgraph "Built-in Plugins"
        OBJC_SCANNER["ObjcMethodXrefScanner<br/>Method Analysis"]
        CLASS_SCANNER["ObjcClassXrefScanner<br/>Class Analysis"] 
        SYMBOL_SCANNER["SymbolWrapperScanner<br/>Symbol Analysis"]
        APP_SCANNER["AppInfoScanner<br/>App Metadata"]
    end
    
    subgraph "Generator Plugins"
        IDA_GEN["IDAObjcMsgXREFGenerator<br/>IDA Script Output"]
        SERVER_GEN["ObjcMsgXREFServerGenerator<br/>Web Interface"]
        STATS_GEN["ObjcMsgXREFStatisticsGenerator<br/>Analytics"]
    end
    
    REGISTRY --> DISPATCHER
    DISPATCHER --> CONTEXT
    
    CONTEXT --> OBJC_SCANNER
    CONTEXT --> CLASS_SCANNER
    CONTEXT --> SYMBOL_SCANNER
    CONTEXT --> APP_SCANNER
    
    DISPATCHER --> IDA_GEN
    DISPATCHER --> SERVER_GEN
    DISPATCHER --> STATS_GEN
```

Sources: [CMakeLists.txt:183-184](), [CMakeLists.txt:173-178](), [CMakeLists.txt:187-194]()

### Serialization Framework

The framework includes a comprehensive serialization system for analysis results:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `ObjcMethodChainSerializationManager` | Method call chain persistence | [CMakeLists.txt:197]() |
| `SymbolWrapperSerializationManager` | Symbol wrapper data export | [CMakeLists.txt:198]() |
| `ObjcMethodCallSnapshotSerializationManager` | Runtime snapshot storage | [CMakeLists.txt:199]() |

Sources: [CMakeLists.txt:196-199]()

## CI/CD Pipeline

### Automated Build and Deployment

The project uses Travis CI for continuous integration with multi-platform support:

```mermaid
graph TD
    subgraph "CI Configuration"
        TRAVIS_YML[".travis.yml<br/>Pipeline Definition"]
        GIT_SUBMODULES["git submodules: true<br/>Dependency Management"]
    end
    
    subgraph "Build Matrix"
        LINUX_BUILD["Linux + GCC<br/>cmake-build/iblessing-linux"]
        MACOS_BUILD["macOS + Xcode 11.6<br/>cmake-build/iblessing-darwin"]
    end
    
    subgraph "Build Artifacts"
        EXECUTABLES["iblessing-{platform}<br/>iblessing-{platform}-all"]
        FRAMEWORKS["iblessing-framework-{platform}.tar.gz<br/>Headers + Libraries"]
        PLUGINS["iblessing-simple-simprocedure.json<br/>Plugin Configurations"]
    end
    
    subgraph "Deployment"
        GITHUB_RELEASES["GitHub Releases<br/>Tagged Deployments"]
    end
    
    TRAVIS_YML --> GIT_SUBMODULES
    GIT_SUBMODULES --> LINUX_BUILD
    GIT_SUBMODULES --> MACOS_BUILD
    
    LINUX_BUILD --> EXECUTABLES
    MACOS_BUILD --> EXECUTABLES
    LINUX_BUILD --> FRAMEWORKS
    MACOS_BUILD --> FRAMEWORKS
    
    EXECUTABLES --> GITHUB_RELEASES
    FRAMEWORKS --> GITHUB_RELEASES
    PLUGINS --> GITHUB_RELEASES
```

Sources: [.travis.yml:1-18](), [.travis.yml:26-40]()

### Framework Packaging

The build system includes automated header and library packaging for framework distribution:

```mermaid
graph LR
    subgraph "Header Collection"
        COPY_SCRIPT["copy-headers.sh<br/>Header Extraction"]
        RSYNC_V2["v2/*.h, *.hpp<br/>New Architecture"]
        RSYNC_CORE["core/*.h, *.hpp<br/>Legacy Architecture"]
        RSYNC_INFRA["infra/*.h, *.hpp<br/>Infrastructure"]
        RSYNC_SCANNER["scanner/*.h, *.hpp<br/>Analysis Framework"]
    end
    
    subgraph "Package Creation"
        INCLUDE_DIR["cmake-build/include/<br/>Organized Headers"]
        FRAMEWORK_TAR["iblessing-framework-{platform}.tar.gz<br/>Distribution Package"]
    end
    
    COPY_SCRIPT --> RSYNC_V2
    COPY_SCRIPT --> RSYNC_CORE
    COPY_SCRIPT --> RSYNC_INFRA
    COPY_SCRIPT --> RSYNC_SCANNER
    
    RSYNC_V2 --> INCLUDE_DIR
    RSYNC_CORE --> INCLUDE_DIR
    RSYNC_INFRA --> INCLUDE_DIR
    RSYNC_SCANNER --> INCLUDE_DIR
    
    INCLUDE_DIR --> FRAMEWORK_TAR
```

Sources: [copy-headers.sh:3-14](), [compile-cmake.command:45-52]()

## Development Environment Setup

### Prerequisites and Dependencies

| Dependency | Purpose | Build Configuration |
|------------|---------|-------------------|
| CMake 3.5+ | Build system | [CMakeLists.txt:1]() |
| C++17 Compiler | Main language standard | [CMakeLists.txt:5]() |
| C11 Compiler | Legacy component support | [CMakeLists.txt:8]() |
| Git Submodules | External engine management | [.travis.yml:6]() |

### Build Commands

The development workflow supports both manual and automated builds:

```bash
# Automated build (recommended)
./compile-cmake.command

# Manual build process
cd submodules/capstone && make
cd submodules/unicorn && UNICORN_ARCHS="arm aarch64 x86" ./make.sh  
cd submodules/keystone/build && ../make-lib.sh
cmake -Diblessing.PLATFORM=macos ../iblessing
cmake --build .
```

Sources: [compile-cmake.command:7-34]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/c-cpp.yml](.github/workflows/c-cpp.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [compile-cmake.command](compile-cmake.command)
- [compile-cmake.sh](compile-cmake.sh)
- [compile.command](compile.command)
- [compile.sh](compile.sh)
- [copy-headers.sh](copy-headers.sh)
- [doc/heap.md](doc/heap.md)
- [iblessing/CMakeLists.txt](iblessing/CMakeLists.txt)

</details>



This document covers the comprehensive build system for iblessing, including CMake configuration, platform support, dependency management, and CI/CD pipelines. For information about using the built binaries or plugin development, see [Plugin Development](#5.2).

## Overview

The iblessing build system is centered around CMake with cross-platform support for macOS and Linux. It manages complex dependencies on external analysis engines (Unicorn, Capstone, Keystone) and produces both shared and static library variants of the core analysis framework along with command-line executables.

## Build System Architecture

```mermaid
graph TD
    subgraph "Source Dependencies"
        CAPSTONE["submodules/capstone<br/>libcapstone.a"]
        UNICORN["submodules/unicorn<br/>libunicorn.a"] 
        KEYSTONE["submodules/keystone<br/>libkeystone.a"]
    end
    
    subgraph "CMake Build Configuration"
        CMAKE_ROOT["iblessing/CMakeLists.txt"]
        PLATFORM_OPT["iblessing.PLATFORM<br/>(macos/linux)"]
        CSR_OPT["iblessing.CSR_ENABLED"]
        COCOA_OPT["iblessing.COCOA_FOUNDATION_ENABLED"]
    end
    
    subgraph "Build Targets"
        CORE_SHARED["iblessing-core<br/>(shared library)"]
        CORE_STATIC["iblessing-core-static<br/>(static library)"]
        EXEC_SHARED["iblessing<br/>(executable + shared)"]
        EXEC_STATIC["iblessing-all<br/>(executable + static)"]
    end
    
    subgraph "Platform Outputs"
        DARWIN_OUT["iblessing-darwin<br/>iblessing-darwin-all<br/>libiblessing-core.dylib"]
        LINUX_OUT["iblessing-linux<br/>iblessing-linux-all<br/>libiblessing-core.so"]
        FRAMEWORK["iblessing-framework-*.tar.gz<br/>(libraries + headers)"]
    end
    
    CAPSTONE --> CORE_SHARED
    UNICORN --> CORE_SHARED
    KEYSTONE --> CORE_SHARED
    
    CAPSTONE --> CORE_STATIC
    UNICORN --> CORE_STATIC  
    KEYSTONE --> CORE_STATIC
    
    CMAKE_ROOT --> PLATFORM_OPT
    CMAKE_ROOT --> CSR_OPT
    CMAKE_ROOT --> COCOA_OPT
    
    PLATFORM_OPT --> CORE_SHARED
    PLATFORM_OPT --> CORE_STATIC
    
    CORE_SHARED --> EXEC_SHARED
    CORE_STATIC --> EXEC_STATIC
    
    EXEC_SHARED --> DARWIN_OUT
    EXEC_STATIC --> DARWIN_OUT
    CORE_SHARED --> DARWIN_OUT
    
    EXEC_SHARED --> LINUX_OUT
    EXEC_STATIC --> LINUX_OUT
    CORE_SHARED --> LINUX_OUT
    
    DARWIN_OUT --> FRAMEWORK
    LINUX_OUT --> FRAMEWORK
```

**Build System Flow**: External dependencies are built first, then CMake configures platform-specific options and creates multiple build targets for different linking scenarios.

Sources: [iblessing/CMakeLists.txt:1-303](), [compile-cmake.command:1-56]()

## CMake Configuration Structure

```mermaid
graph TD
    subgraph "CMake Targets"
        TARGET_EXEC["add_executable(iblessing)"]
        TARGET_EXEC_ALL["add_executable(iblessing-all)"]
        TARGET_CORE_SHARED["add_library(iblessing-core SHARED)"]
        TARGET_CORE_STATIC["add_library(iblessing-core-static STATIC)"]
    end
    
    subgraph "Source Collections"
        MAIN_SOURCES["iblessing.SOURCE_LIST<br/>Scanner/Generator/Registry"]
        CORE_SOURCES["iblessing-core.SOURCE_LIST<br/>Core Analysis Components"]
        MAIN_INCLUDES["iblessing.SOURCE_INCLUDES<br/>CLI + Builtin Components"]
        CORE_INCLUDES["iblessing-core.SOURCE_INCLUDES<br/>Core + V2 Architecture"]
    end
    
    subgraph "External Dependencies"
        VENDOR_INCLUDES["iblessing.VENDOR_INCLUDES<br/>capstone/unicorn/keystone"]
        VENDOR_LIBS["Static Libraries<br/>libcapstone.a, libunicorn.a, libkeystone.a"]
    end
    
    subgraph "Platform Configuration"
        MACOS_CONFIG["macOS: CSR + Foundation<br/>-framework Foundation"]
        LINUX_CONFIG["Linux: dl + stdc++fs"]
        COMPILE_DEFS["Platform Macros<br/>IB_PLATFORM_DARWIN, etc."]
    end
    
    TARGET_EXEC --> MAIN_SOURCES
    TARGET_EXEC_ALL --> MAIN_SOURCES
    TARGET_CORE_SHARED --> CORE_SOURCES
    TARGET_CORE_STATIC --> CORE_SOURCES
    
    TARGET_EXEC --> MAIN_INCLUDES
    TARGET_EXEC_ALL --> MAIN_INCLUDES
    TARGET_CORE_SHARED --> CORE_INCLUDES
    TARGET_CORE_STATIC --> CORE_INCLUDES
    
    TARGET_CORE_SHARED --> VENDOR_LIBS
    TARGET_CORE_STATIC --> VENDOR_LIBS
    
    TARGET_EXEC --> TARGET_CORE_SHARED
    TARGET_EXEC_ALL --> TARGET_CORE_STATIC
    
    MACOS_CONFIG --> TARGET_EXEC
    LINUX_CONFIG --> TARGET_EXEC
    COMPILE_DEFS --> TARGET_CORE_SHARED
```

**CMake Target Dependencies**: The build system creates four primary targets with different linking strategies and manages platform-specific dependencies through conditional configuration.

Sources: [iblessing/CMakeLists.txt:34-54](), [iblessing/CMakeLists.txt:172-303]()

## Platform-Specific Configuration

The build system supports two primary platforms with distinct configuration requirements:

### macOS Configuration

| Feature | CMake Option | Compiler Definitions | Dependencies |
|---------|--------------|---------------------|--------------|
| Platform Detection | `iblessing.PLATFORM=macos` | `IB_PLATFORM_DARWIN` | None |
| System Integrity Protection | `iblessing.CSR_ENABLED=ON` | `IB_CSR_ENABLED` | macOS CSR APIs |
| Cocoa Foundation | `iblessing.COCOA_FOUNDATION_ENABLED=ON` | `IB_COCOA_FOUNDATION_ENABLED` | `-framework Foundation` |

On macOS, the build system automatically enables CSR (System Integrity Protection) management and Cocoa Foundation support, which provides native macOS integration for analysis tasks.

### Linux Configuration

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Dynamic Loading | Links `dl` library | Plugin and dynamic library support |
| Filesystem | Links `stdc++fs` | C++17 filesystem operations |
| Platform Macros | No `IB_PLATFORM_DARWIN` | Conditional compilation paths |

Sources: [iblessing/CMakeLists.txt:13-32](), [iblessing/CMakeLists.txt:56-82]()

## External Dependencies

The build system manages three critical external analysis engines:

### Dependency Build Process

| Engine | Library | Build Location | Purpose |
|--------|---------|----------------|---------|
| Capstone | `libcapstone.a` | `submodules/capstone/` | ARM64/x86 disassembly |
| Unicorn | `libunicorn.a` | `submodules/unicorn/` | CPU emulation (ARM64/x86) |
| Keystone | `libkeystone.a` | `submodules/keystone/build/llvm/lib/` | Assembly compilation |

The build process follows this sequence:
1. Build Capstone with `make`
2. Build Unicorn with architecture-specific configuration: `UNICORN_ARCHS="arm aarch64 x86"`
3. Build Keystone using LLVM backend: `../make-lib.sh`
4. Copy static libraries to vendor directory
5. Link libraries to both shared and static core targets

### Include Directory Management

The CMake configuration maintains comprehensive include paths:

```
iblessing.VENDOR_INCLUDES:
- submodules/capstone/include
- submodules/unicorn/include  
- submodules/keystone/include
```

Sources: [iblessing/CMakeLists.txt:40-51](), [iblessing/CMakeLists.txt:83-87](), [compile-cmake.command:7-23]()

## Build Targets and Source Organization

### Primary Build Targets

| Target | Type | Linking | Purpose |
|--------|------|---------|---------|
| `iblessing` | Executable | Shared library | Development/distribution binary |
| `iblessing-all` | Executable | Static library | Standalone binary |
| `iblessing-core` | Shared library | External engines | Framework distribution |
| `iblessing-core-static` | Static library | External engines | Embedded usage |

### Source File Organization

The build system organizes source files into two primary collections:

**Main Application Sources** (`iblessing.SOURCE_LIST`):
- Scanner implementations: `ObjcClassXrefScanner.cpp`, `ObjcMethodXrefScanner.cpp`, `SymbolWrapperScanner.cpp`
- Generator implementations: `IDAObjcMsgXREFGenerator.cpp`, `ObjcMsgXREFServerGenerator.cpp`
- Registry system: `PluginRegistry.cpp`
- Serialization managers: `ObjcMethodChainSerializationManager.cpp`
- Domain objects: `ObjcMethodChain.cpp`, `ObjcMethodCall.cpp`
- Testing framework: `TestManager.cpp`, `TestObjcMethodXrefs.cpp`

**Core Library Sources** (`iblessing-core.SOURCE_LIST`):
- V2 architecture: `mach-o.cpp`, `memory.cpp`, `dyld.cpp`, `objc.cpp`
- Core analysis: `ARM64Disasembler.cpp`, `VirtualMemoryV2.cpp`, `ObjcRuntime.cpp`
- Symbol management: `SymbolTable.cpp`, `StringTable.cpp`
- Analysis frameworks: `AntiWrapper.cpp`, `FunctionXrefAnalyser.cpp`

Sources: [iblessing/CMakeLists.txt:172-209](), [iblessing/CMakeLists.txt:211-263]()

## CI/CD Pipeline

```mermaid
graph TD
    subgraph "Triggers"
        PUSH_MASTER["Push to master"]
        PULL_REQUEST["Pull Request"]
        TAG_RELEASE["Git Tag"]
    end
    
    subgraph "GitHub Actions (.github/workflows/c-cpp.yml)"
        GA_LINUX["build-linux<br/>ubuntu-latest"]
        GA_MACOS["build-macos<br/>macos-latest + tests"]
    end
    
    subgraph "Travis CI (.travis.yml)"
        TRAVIS_LINUX["Linux + GCC"]
        TRAVIS_MACOS["macOS + Xcode 11.6"]
        TRAVIS_BUILD["./compile-cmake.sh"]
    end
    
    subgraph "Build Outputs"
        LINUX_ARTIFACTS["iblessing-linux<br/>iblessing-linux-all<br/>iblessing-framework-linux.tar.gz"]
        DARWIN_ARTIFACTS["iblessing-darwin<br/>iblessing-darwin-all<br/>iblessing-framework-darwin.tar.gz"]
        PLUGIN_ARTIFACTS["iblessing-simple-simprocedure.json"]
    end
    
    subgraph "Deployment"
        GITHUB_RELEASES["GitHub Releases<br/>(prerelease)"]
    end
    
    PUSH_MASTER --> GA_LINUX
    PUSH_MASTER --> GA_MACOS
    PULL_REQUEST --> GA_LINUX
    PULL_REQUEST --> GA_MACOS
    
    TAG_RELEASE --> TRAVIS_LINUX
    TAG_RELEASE --> TRAVIS_MACOS
    
    GA_LINUX --> TRAVIS_BUILD
    GA_MACOS --> TRAVIS_BUILD
    TRAVIS_LINUX --> TRAVIS_BUILD
    TRAVIS_MACOS --> TRAVIS_BUILD
    
    TRAVIS_BUILD --> LINUX_ARTIFACTS
    TRAVIS_BUILD --> DARWIN_ARTIFACTS
    TRAVIS_BUILD --> PLUGIN_ARTIFACTS
    
    LINUX_ARTIFACTS --> GITHUB_RELEASES
    DARWIN_ARTIFACTS --> GITHUB_RELEASES
    PLUGIN_ARTIFACTS --> GITHUB_RELEASES
```

**CI/CD Flow**: Dual CI systems with GitHub Actions for continuous integration and Travis CI for release deployment.

### CI Configuration Details

**GitHub Actions** provides rapid feedback for development:
- Builds on `ubuntu-latest` and `macos-latest`
- Includes submodule checkout with `submodules: true`
- Runs full test suite on macOS: `./run-test.sh`

**Travis CI** handles release deployment:
- Uses Xcode 11.6 for macOS builds
- Supports GCC compiler on Linux
- Automatically deploys tagged releases to GitHub Releases
- Creates prerelease artifacts with comprehensive binary distribution

Sources: [.github/workflows/c-cpp.yml:1-28](), [.travis.yml:1-41]()

## Development Workflow

### Local Build Process

The standard development build follows this workflow:

1. **Dependency Preparation**: Run `./compile-cmake.sh` which builds external engines
2. **CMake Configuration**: Platform detection and option configuration
3. **Compilation**: Multi-target build producing executables and libraries
4. **Header Distribution**: Run `copy-headers.sh` to prepare framework distribution

### Build Scripts

| Script | Purpose | Build System |
|--------|---------|--------------|
| `compile-cmake.sh` | Primary build script | CMake + Make |
| `compile.sh` | Alternative build script | Xcode |
| `copy-headers.sh` | Header preparation | rsync |

### Framework Distribution

The build system creates distributable frameworks:

```bash
# Darwin framework
iblessing-framework-darwin.tar.gz:
  - libiblessing-core.dylib
  - include/ (headers)

# Linux framework  
iblessing-framework-linux.tar.gz:
  - libiblessing-core.so
  - include/ (headers)
```

The header copying process uses `rsync` to selectively include `.h` and `.hpp` files from core modules while maintaining directory structure.

Sources: [compile-cmake.command:1-56](), [compile.command:1-30](), [copy-headers.sh:1-15]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing/registry/PluginRegistry.cpp](iblessing/iblessing/registry/PluginRegistry.cpp)
- [iblessing/iblessing/registry/PluginRegistry.h](iblessing/iblessing/registry/PluginRegistry.h)
- [iblessing/plugin-example/example/classdump.cpp](iblessing/plugin-example/example/classdump.cpp)
- [iblessing/plugin-example/example/classdump.hpp](iblessing/plugin-example/example/classdump.hpp)
- [iblessing/plugin-example/example/otool.cpp](iblessing/plugin-example/example/otool.cpp)
- [iblessing/plugin-example/example/otool.hpp](iblessing/plugin-example/example/otool.hpp)
- [iblessing/plugin-example/main.cpp](iblessing/plugin-example/main.cpp)
- [iblessing/plugin-example/plugin-example.entitlements](iblessing/plugin-example/plugin-example.entitlements)

</details>



This document covers the development of custom plugins for iblessing that extend the framework's analysis capabilities. Plugins allow developers to create specialized analysis tools while leveraging the full power of iblessing's core library infrastructure.

For information about the core analysis modules and built-in scanners, see [Built-in Scanners](#4.2). For details about the build system used to compile plugins, see [Build System](#5.1).

## Plugin Architecture Overview

The iblessing plugin system provides a dynamic loading mechanism that allows external libraries to extend functionality without modifying the core framework. Plugins are implemented as shared libraries that can access the full iblessing-core API.

```mermaid
graph TD
    subgraph "iblessing Main Process"
        MAIN["main executable"]
        REGISTRY["PluginRegistry"]
        PLUGINS_DIR["Plugins/ directory"]
    end
    
    subgraph "Plugin Libraries"
        PLUGIN1["custom.dylib/.so"]
        PLUGIN2["example.dylib/.so"]
        PLUGIN3["analysis.dylib/.so"]
    end
    
    subgraph "iblessing-core Library"
        MACHO_API["MachO API"]
        MEMORY_API["Memory API"]
        OBJC_API["Objc API"]
        DYLD_API["Dyld API"]
        ENGINES["Unicorn/Capstone/Keystone"]
    end
    
    MAIN --> REGISTRY
    REGISTRY --> PLUGINS_DIR
    PLUGINS_DIR --> PLUGIN1
    PLUGINS_DIR --> PLUGIN2
    PLUGINS_DIR --> PLUGIN3
    
    PLUGIN1 --> MACHO_API
    PLUGIN1 --> MEMORY_API
    PLUGIN1 --> OBJC_API
    PLUGIN2 --> DYLD_API
    PLUGIN3 --> ENGINES
    
    REGISTRY -.->|"dlopen()"| PLUGIN1
    REGISTRY -.->|"dlopen()"| PLUGIN2
    REGISTRY -.->|"dlopen()"| PLUGIN3
```

**Plugin Loading Workflow**
The plugin system automatically discovers and loads shared libraries at runtime using a directory-based approach with dynamic library loading.

Sources: [iblessing/iblessing/registry/PluginRegistry.cpp:30-71](), [iblessing/iblessing/registry/PluginRegistry.h:16]()

## Plugin Discovery and Loading

The `registerPlugins()` function implements the core plugin loading mechanism that scans for plugin libraries and loads them dynamically.

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Registry as "PluginRegistry"
    participant FS as "File System"
    participant DL as "Dynamic Loader"
    
    Main->>Registry: registerPlugins()
    Registry->>FS: getcwd() + "/Plugins"
    Registry->>FS: fs::directory_iterator()
    
    loop "For each file"
        FS->>Registry: filename
        Registry->>Registry: check extension (.dylib/.so)
        alt "Valid plugin"
            Registry->>DL: dlopen(plugin_path, RTLD_NOW)
            DL->>Registry: handle or error
            Registry->>Main: load success/failure
        end
    end
```

**Plugin Discovery Process**

| Platform | Extension | Search Path | Loading Method |
|----------|-----------|-------------|----------------|
| macOS/iOS | `.dylib` | `./Plugins/` | `dlopen()` with `RTLD_NOW` |
| Linux | `.so` | `./Plugins/` | `dlopen()` with `RTLD_NOW` |

The system performs the following steps:

1. **Directory Scanning**: Uses `std::filesystem` to iterate through the `Plugins` directory relative to the current working directory
2. **Extension Filtering**: Only loads files with platform-appropriate extensions (`.dylib` on Darwin, `.so` on Linux)
3. **Dynamic Loading**: Uses `dlopen()` with `RTLD_NOW` flag for immediate symbol resolution
4. **Error Handling**: Reports loading failures with detailed error messages using `dlerror()`

Sources: [iblessing/iblessing/registry/PluginRegistry.cpp:37-70]()

## Plugin Development Workflow

Plugins access iblessing functionality through the comprehensive iblessing-core API, which provides direct access to all major analysis components.

```mermaid
graph LR
    subgraph "Plugin Implementation"
        ENTRY["Plugin Entry Point"]
        INIT["Initialize Analysis"]
        PROCESS["Process Binary"]
        OUTPUT["Generate Results"]
    end
    
    subgraph "Core API Access"
        MACHO_CREATE["MachO::createFromFile()"]
        MEMORY_CREATE["Memory::createFromMachO()"]
        OBJC_LOAD["objc->loadClassList()"]
        DYLD_BIND["dyld->doBindAll()"]
        ENGINES_USE["Unicorn/Capstone direct access"]
    end
    
    ENTRY --> INIT
    INIT --> MACHO_CREATE
    MACHO_CREATE --> MEMORY_CREATE
    MEMORY_CREATE --> OBJC_LOAD
    OBJC_LOAD --> DYLD_BIND
    
    INIT --> PROCESS
    PROCESS --> ENGINES_USE
    PROCESS --> OUTPUT
```

**Core API Integration Pattern**
Plugins typically follow a standard initialization and analysis pattern using the v2 architecture APIs.

### Essential API Components

Plugins have access to the complete iblessing-core library through these primary interfaces:

**Binary Loading APIs**
- `MachO::createFromFile()` - Load and parse Mach-O binaries
- `Memory::createFromMachO()` - Set up virtual memory management
- `macho->loadSync()` - Synchronous binary loading with validation

**Runtime Analysis APIs**  
- `Objc` class - Objective-C runtime structure analysis
- `objc->loadClassList()` - Load Objective-C class information
- `objc->loadCategoryList()` - Load category definitions
- `objc->realizeClasses()` - Process class runtime information

**Dynamic Linking APIs**
- `Dyld::create()` - Initialize dynamic linking simulation
- `dyld->doBindAll()` - Perform symbol binding operations

**Low-Level Engine Access**
- Direct Unicorn engine access via `memory->virtualMemory->getEngine()`
- Capstone disassembly through `cs_open()` and `cs_disasm()`
- Virtual memory operations through `VirtualMemoryV2`

Sources: [iblessing/plugin-example/example/classdump.cpp:19-33](), [iblessing/plugin-example/example/otool.cpp:31-76]()

## Example Plugin Implementations

The plugin-example directory contains two complete plugin implementations demonstrating different analysis approaches.

### Class Dump Plugin

The classdump plugin demonstrates Objective-C runtime introspection and class structure analysis.

**Key Implementation Details:**

```mermaid
graph TD
    CLASSDUMP["classdump_main()"]
    LOAD_BINARY["Load Mach-O binary"]
    SETUP_MEMORY["Setup virtual memory"]
    LOAD_OBJC["Load Objective-C runtime"]
    REALIZE["Realize class structures"]
    OUTPUT_HEADERS["Generate .h files"]
    
    CLASSDUMP --> LOAD_BINARY
    LOAD_BINARY --> SETUP_MEMORY
    SETUP_MEMORY --> LOAD_OBJC
    LOAD_OBJC --> REALIZE
    REALIZE --> OUTPUT_HEADERS
    
    REALIZE -.->|"Progress callback"| PROGRESS["Progress reporting"]
    OUTPUT_HEADERS -.->|"For each class"| CLASS_INFO["@interface generation"]
    CLASS_INFO -.->|"Methods & properties"| METHOD_DUMP["Method signatures"]
```

**Class Analysis Workflow**
The classdump plugin processes Objective-C classes by loading runtime structures and generating traditional header file output.

The plugin uses the `objc->realizeClasses()` callback mechanism to process each class and generate interface declarations with:
- Class inheritance relationships (`info->superClassInfo`)
- Method signatures with type encoding resolution
- Instance variable declarations with type information
- Property generation from ivar analysis

Sources: [iblessing/plugin-example/example/classdump.cpp:35-55]()

### Assembly Analysis Plugin

The otool plugin demonstrates low-level disassembly with runtime context analysis.

```mermaid
graph TD
    OTOOL["otool_main()"]
    SETUP_EMU["Setup Unicorn emulation"]
    DISASM_LOOP["Disassembly loop"]
    CONTEXT_ANALYSIS["Context-aware analysis"]
    COMMENT_GEN["Generate comments"]
    
    subgraph "Analysis Types"
        OBJC_REFS["Objective-C references"]
        SYMBOL_REFS["Symbol references"] 
        BRANCH_ANALYSIS["Branch target analysis"]
        STRING_REFS["String references"]
    end
    
    OTOOL --> SETUP_EMU
    SETUP_EMU --> DISASM_LOOP
    DISASM_LOOP --> CONTEXT_ANALYSIS
    CONTEXT_ANALYSIS --> OBJC_REFS
    CONTEXT_ANALYSIS --> SYMBOL_REFS
    CONTEXT_ANALYSIS --> BRANCH_ANALYSIS
    CONTEXT_ANALYSIS --> STRING_REFS
    CONTEXT_ANALYSIS --> COMMENT_GEN
```

**Advanced Disassembly Features**
The otool plugin combines static disassembly with dynamic emulation to provide enhanced code analysis.

The plugin implements sophisticated analysis including:

**Emulation-Enhanced Analysis**
- Unicorn engine setup with ARM64 stack configuration at `UnicornStackTopAddr`
- CPACR_EL1 register configuration for floating-point operations
- Single-step emulation for each instruction to track register states

**Context-Aware Comment Generation**
- Objective-C selector reference resolution via `__objc_selrefs` segment analysis
- CFString content extraction from `__cfstring` segments
- Class reference resolution through `__objc_classrefs` 
- Dynamic method call analysis with `objc_msgSend` pattern detection

**Branch Target Analysis**
- Symbol resolution for branch destinations
- Detection of stub functions vs. direct function calls
- Super method call identification via `objc_msgSendSuper` variants

Sources: [iblessing/plugin-example/example/otool.cpp:63-268]()

## Plugin Build Configuration

Plugins must be compiled as shared libraries with proper linkage to iblessing-core components.

**Required Dependencies:**
- iblessing-core library (dylib/so)
- Unicorn engine (`libunicorn.a`)
- Capstone engine (`libcapstone.a`) 
- Keystone engine (`libkeystone.a`)

**Header Includes:**
Plugins access functionality through v2 architecture headers:
- `<iblessing-core/v2/mach-o/mach-o.hpp>` - Mach-O parsing
- `<iblessing-core/v2/memory/memory.hpp>` - Memory management
- `<iblessing-core/v2/objc/objc.hpp>` - Objective-C runtime
- `<iblessing-core/v2/dyld/dyld.hpp>` - Dynamic linking
- `<iblessing-core/v2/util/StringUtils.h>` - Utility functions

**Deployment:**
1. Compile plugin as shared library with appropriate extension
2. Place in `Plugins/` directory relative to iblessing executable
3. Plugin automatically discovered and loaded on next iblessing launch

Sources: [iblessing/plugin-example/example/classdump.cpp:10-14](), [iblessing/plugin-example/example/otool.cpp:11-24](), [iblessing/plugin-example/main.cpp:10-11]()

---

# Page: Sample Code and Testing

# Sample Code and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iblessing/iblessing-sample/methodChain/MethodChainClasses.h](iblessing/iblessing-sample/methodChain/MethodChainClasses.h)
- [iblessing/iblessing-sample/methodChain/MethodChainClasses.m](iblessing/iblessing-sample/methodChain/MethodChainClasses.m)
- [iblessing/plugin-example/example/classdump.cpp](iblessing/plugin-example/example/classdump.cpp)
- [iblessing/plugin-example/example/classdump.hpp](iblessing/plugin-example/example/classdump.hpp)
- [iblessing/plugin-example/example/otool.cpp](iblessing/plugin-example/example/otool.cpp)
- [iblessing/plugin-example/example/otool.hpp](iblessing/plugin-example/example/otool.hpp)
- [iblessing/plugin-example/main.cpp](iblessing/plugin-example/main.cpp)
- [iblessing/plugin-example/plugin-example.entitlements](iblessing/plugin-example/plugin-example.entitlements)

</details>



This document covers the sample code, test applications, and plugin examples provided with iblessing for testing analysis capabilities and demonstrating usage patterns. The sample code serves as both a test suite for validating scanner functionality and educational examples for understanding how iblessing analyzes iOS binaries.

For information about building the samples, see [Build System](#5.1). For details about creating custom analysis plugins, see [Plugin Development](#5.2).

## Sample Application Architecture

The primary test application is located in `iblessing-sample` and contains a comprehensive Objective-C codebase designed to exercise different analysis scenarios.

```mermaid
graph TD
    subgraph "Sample Application Structure"
        APP["iblessing-sample.app"]
        MAIN["MethodChainClasses"]
        
        subgraph "Core Test Classes"
            IBSROOT["IBSRoot<br/>Target Analysis Class"]
            CALLTESTER["IBSCallTester<br/>Call Pattern Generator"]
            IMPORTTEST["IBImportTest<br/>System Class Usage"]
        end
        
        subgraph "Specialized Test Classes"
            BLOCKSUBA["BlockSubA<br/>Block Argument Testing"]
            BLOCKSUBB["BlockSubB<br/>Block Argument Testing"]
            BRANCHCALL["BranchCall<br/>Control Flow Testing"]
            CATEGORYOBJ["CategoryObject<br/>Category Method Testing"]
            TRAPOBJ["TrapObject<br/>Type Confusion Testing"]
            INSTANCEOBJ["InstanceObject<br/>Instance Tracking"]
        end
        
        subgraph "Test Scenarios"
            METHODXREF["Method Cross-References"]
            CLASSXREF["Class Cross-References"]
            BLOCKANALYSIS["Block Analysis"]
            REFLECTION["Runtime Reflection"]
            CONTROLFLOW["Control Flow Analysis"]
            CATEGORIES["Category Methods"]
        end
    end
    
    APP --> MAIN
    MAIN --> IBSROOT
    MAIN --> CALLTESTER
    MAIN --> IMPORTTEST
    
    MAIN --> BLOCKSUBA
    MAIN --> BLOCKSUBB
    MAIN --> BRANCHCALL
    MAIN --> CATEGORYOBJ
    MAIN --> TRAPOBJ
    MAIN --> INSTANCEOBJ
    
    CALLTESTER --> METHODXREF
    IBSROOT --> CLASSXREF
    BLOCKSUBA --> BLOCKANALYSIS
    CALLTESTER --> REFLECTION
    BRANCHCALL --> CONTROLFLOW
    CATEGORYOBJ --> CATEGORIES
```

**Sources:** [iblessing/iblessing-sample/methodChain/MethodChainClasses.h:1-89](), [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:1-354]()

## Plugin Example Architecture

The plugin examples demonstrate how to use the iblessing-core library to build custom analysis tools.

```mermaid
graph TD
    subgraph "Plugin Example Structure"
        PLUGINMAIN["main.cpp<br/>Plugin Entry Point"]
        
        subgraph "Example Implementations"
            CLASSDUMP["classdump.cpp<br/>Class Structure Dumper"]
            OTOOL["otool.cpp<br/>Disassembly Tool"]
        end
        
        subgraph "Core Library Integration"
            MACHO["MachO::createFromFile()"]
            MEMORY["Memory::createFromMachO()"]
            OBJC["objc->loadClassList()"]
            DYLD["dyld->doBindAll()"]
        end
        
        subgraph "Analysis Engines"
            UNICORN["Unicorn Engine<br/>uc_engine"]
            CAPSTONE["Capstone Engine<br/>cs_disasm"]
            VIRTUALMEM["VirtualMemoryV2<br/>Memory Emulation"]
        end
    end
    
    PLUGINMAIN --> CLASSDUMP
    PLUGINMAIN --> OTOOL
    
    CLASSDUMP --> MACHO
    OTOOL --> MACHO
    
    MACHO --> MEMORY
    MEMORY --> OBJC
    MEMORY --> DYLD
    
    OTOOL --> UNICORN
    OTOOL --> CAPSTONE
    OTOOL --> VIRTUALMEM
```

**Sources:** [iblessing/plugin-example/main.cpp:1-19](), [iblessing/plugin-example/example/classdump.cpp:1-58](), [iblessing/plugin-example/example/otool.cpp:1-270]()

## Test Scenario Coverage

The sample code systematically tests different analysis scenarios that iblessing's scanners need to handle.

| Test Class | Primary Purpose | Scanner Coverage |
|------------|----------------|------------------|
| `IBSRoot` | Target class for cross-reference analysis | `ObjcMethodXrefScanner`, `ObjcClassXrefScanner` |
| `IBSCallTester` | Method call pattern generation | `ObjcMethodXrefScanner`, `SymbolWrapperScanner` |
| `IBImportTest` | System framework usage | `AppInfoScanner` |
| `BlockSubA`/`BlockSubB` | Block argument analysis | `ObjcMethodXrefScanner` block handling |
| `BranchCall` | Control flow patterns | Unicorn emulation validation |
| `CategoryObject` | Category method analysis | `ObjcClassXrefScanner` category support |

### Method Call Test Patterns

The `IBSCallTester` class implements comprehensive call pattern testing:

```mermaid
graph LR
    subgraph "Call Pattern Tests"
        PRIMARY["testPrimaryCallToRootClassMethodAncestor<br/>[IBSRoot rootClassMethodCallFromPrimary]"]
        REFLECTION["testReflectionCallToRootClassMethodAncestor<br/>NSClassFromString(@\"IBSRoot\")"]
        INSTANCE["testInstanceCallToRootClassMethodAncestor<br/>[[[[IBSRoot alloc] init] class] rootClass...]"]
        ALLOCATE["testAllocateCall<br/>[[IBSRoot alloc] init]"]
        IVAR["testIvarCall<br/>[self.root rootInstanceMethod...]"]
        BLOCKS["testLocalBlockOnStack<br/>Block capture analysis"]
        BRANCHES["simpleBranchCallWithoutLoop<br/>Control flow testing"]
    end
    
    PRIMARY --> REFLECTION
    REFLECTION --> INSTANCE
    INSTANCE --> ALLOCATE
    ALLOCATE --> IVAR
    IVAR --> BLOCKS
    BLOCKS --> BRANCHES
```

**Sources:** [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:138-148](), [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:170-177](), [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:195-227]()

### Block Analysis Test Cases

The sample code includes sophisticated block testing scenarios:

```mermaid
graph TD
    subgraph "Block Test Scenarios"
        LOCALSTACK["testLocalBlockOnStack<br/>Local Block Creation"]
        SYSTEMBLOCK["testSystemBlockOnStack<br/>System Block Usage"]
        MIXEDBLOCK["testMixedBlockOnStack<br/>Complex Block Arguments"]
        
        subgraph "Block Type Definitions"
            MIXEDV1["BlockWithMixedArgsV1<br/>(NSString *a, BOOL b, id c, IBSRoot *d, BlockSubA *e, BlockSubB *f)"]
            MIXEDV2["BlockWithMixedArgsV2<br/>(int a, BlockSubB *b, BOOL c, BOOL *d, int *e, Class f, BlockSubA *g)"]
        end
        
        subgraph "Capture Analysis"
            SELFCAPTURE["testSelfCapture<br/>Self Reference Testing"]
            ALLOCATECAPTURE["testAllocateCapture<br/>Heap Object Capture"]
            ARGCAPTURE["testCallFromBlockArg<br/>Argument Passing"]
        end
    end
    
    LOCALSTACK --> SELFCAPTURE
    LOCALSTACK --> ALLOCATECAPTURE
    SYSTEMBLOCK --> SELFCAPTURE
    MIXEDBLOCK --> MIXEDV1
    MIXEDBLOCK --> MIXEDV2
    MIXEDV1 --> ARGCAPTURE
    MIXEDV2 --> ARGCAPTURE
```

**Sources:** [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:11-12](), [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:195-227]()

## Plugin Implementation Examples

### Class Dump Plugin

The `classdump.cpp` example demonstrates complete class structure analysis:

```mermaid
graph LR
    subgraph "ClassDump Analysis Flow"
        LOADMACHO["MachO::createFromFile()"]
        CREATEMEM["Memory::createFromMachO()"]
        LOADOBJC["objc->loadClassList()<br/>objc->loadCategoryList()"]
        BIND["dyld->doBindAll()"]
        REALIZE["objc->realizeClasses()"]
        OUTPUT["Class Header Output"]
    end
    
    LOADMACHO --> CREATEMEM
    CREATEMEM --> LOADOBJC
    LOADOBJC --> BIND
    BIND --> REALIZE
    REALIZE --> OUTPUT
```

**Sources:** [iblessing/plugin-example/example/classdump.cpp:19-57]()

### Disassembly Tool Plugin

The `otool.cpp` example shows comprehensive disassembly with runtime analysis:

```mermaid
graph TD
    subgraph "OTool Analysis Components"
        SETUP["Engine Setup<br/>Unicorn + Capstone"]
        TEXTSCAN["__TEXT,__text Section Scan"]
        DISASM["Instruction Disassembly"]
        EMULATION["Single-Step Emulation"]
        ANALYSIS["Runtime Analysis"]
        
        subgraph "Analysis Types"
            SELREFS["__objc_selrefs<br/>Selector References"]
            CLASSREFS["__objc_classrefs<br/>Class References"]
            CFSTRING["__cfstring<br/>String Literals"]
            MSGCALLS["objc_msgSend<br/>Message Calls"]
        end
    end
    
    SETUP --> TEXTSCAN
    TEXTSCAN --> DISASM
    DISASM --> EMULATION
    EMULATION --> ANALYSIS
    
    ANALYSIS --> SELREFS
    ANALYSIS --> CLASSREFS
    ANALYSIS --> CFSTRING
    ANALYSIS --> MSGCALLS
```

**Sources:** [iblessing/plugin-example/example/otool.cpp:77-268]()

## Running Sample Code

The sample application builds as part of the main iblessing project and can be analyzed using the built-in scanners:

### Method Cross-Reference Analysis
```bash
iblessing -m scan -i objc-method-xref -f iblessing-sample
```

### Class Cross-Reference Analysis  
```bash
iblessing -m scan -i objc-class-xref -f iblessing-sample
```

### Symbol Wrapper Detection
```bash
iblessing -m scan -i symbol-wrapper -f iblessing-sample
```

The sample code is specifically designed to trigger various code paths in these scanners, providing comprehensive test coverage for the analysis engine.

**Sources:** [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:30-37](), [iblessing/iblessing-sample/methodChain/MethodChainClasses.m:235-267]()