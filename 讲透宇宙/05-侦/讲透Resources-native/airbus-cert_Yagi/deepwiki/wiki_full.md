# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/decompiler.hh](yagi/include/decompiler.hh)
- [yagi/include/yagiarchitecture.hh](yagi/include/yagiarchitecture.hh)
- [yagi/src/yagirule.cc](yagi/src/yagirule.cc)

</details>



This document provides a high-level view of Yagi's architecture, focusing on the core design patterns, interfaces, and component relationships that enable Ghidra's decompiler to operate within IDA Pro. For specific implementation details of individual subsystems, see [Core Decompilation Engine](#3), [IDA Pro Integration](#4), [Type and Symbol Management](#5), and [Action System](#6).

## Core Design Principles

Yagi's architecture follows several key design patterns to achieve modularity and extensibility:

**Factory Pattern**: Abstract factories provide platform-specific implementations for symbol resolution (`SymbolInfoFactory`), type management (`TypeInfoFactory`), and program loading (`LoaderFactory`).

**Strategy Pattern**: The `Decompiler` interface allows different decompilation backends, with `GhidraDecompiler` as the primary implementation.

**Extension Architecture**: The `Action` system provides a plugin-like mechanism for adding architecture-specific optimizations and transformations.

**Bridge Pattern**: `YagiArchitecture` bridges Ghidra's `SleighArchitecture` with IDA Pro's data structures and APIs.

Sources: [yagi/include/decompiler.hh:89-136](), [yagi/include/yagiarchitecture.hh:19-204]()

## System Component Architecture

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro/Free"]
        IDASDK["IDA SDK APIs"]
        IDADB[("IDA Database")]
    end
    
    subgraph "Yagi Plugin Layer"
        PLUGIN["Yagi Plugin Entry"]
        GHIDRADEC["GhidraDecompiler"]
        DECOMPILER["Decompiler Interface"]
    end
    
    subgraph "Core Architecture"
        YAGIARCH["YagiArchitecture"]
        SLEIGHARCH["SleighArchitecture"]
        TRANSLATE["Translate"]
    end
    
    subgraph "Factory System"
        LOADERFACT["LoaderFactory"]
        SYMBFACT["SymbolInfoFactory"] 
        TYPEFACT["TypeInfoFactory"]
    end
    
    subgraph "Data Management"
        YAGISCOPE["YagiScope"]
        LOGGER["Logger"]
        TYPEMGR["TypeManager"]
    end
    
    subgraph "Action Framework"
        ARCHACTIONS["m_archSpecific ActionGroup"]
        RENAMEACTIONS["m_renameAction ActionGroup"]
        RETYPEACTIONS["m_retypeAction ActionGroup"]
        INITACTIONS["m_initAction ActionGroup"]
    end
    
    IDA --> PLUGIN
    PLUGIN --> GHIDRADEC
    GHIDRADEC --> DECOMPILER
    DECOMPILER --> YAGIARCH
    
    YAGIARCH --> SLEIGHARCH
    YAGIARCH --> TRANSLATE
    
    YAGIARCH --> LOADERFACT
    YAGIARCH --> SYMBFACT
    YAGIARCH --> TYPEFACT
    
    YAGIARCH --> YAGISCOPE
    YAGIARCH --> LOGGER
    SYMBFACT --> TYPEMGR
    
    YAGIARCH --> ARCHACTIONS
    YAGIARCH --> RENAMEACTIONS
    YAGIARCH --> RETYPEACTIONS
    YAGIARCH --> INITACTIONS
    
    LOADERFACT --> IDADB
    SYMBFACT --> IDADB
    TYPEFACT --> IDADB
```

Sources: [yagi/include/yagiarchitecture.hh:19-48](), [yagi/include/decompiler.hh:91-136]()

## Core Abstractions and Interfaces

### Decompiler Interface

The `Decompiler` class defines the primary contract for decompilation services:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Decompiler` | Abstract interface for decompilation | `decompile(uint64_t funcAddress)` |
| `Decompiler::Result` | Encapsulates decompilation output | Contains `cCode`, `name`, `ea`, `symbolAddress` |
| `Compiler` | Configuration for target architecture | Defines `Language`, `Endianess`, `Mode` enums |
| `MemoryLocation` | Memory address representation | Contains `spaceName`, `offset`, `addrSize`, `pc` |

Sources: [yagi/include/decompiler.hh:14-86](), [yagi/include/decompiler.hh:91-136]()

### YagiArchitecture Core

`YagiArchitecture` extends Ghidra's `SleighArchitecture` and serves as the central orchestrator:

```mermaid
graph TB
    subgraph "YagiArchitecture Core"
        YAGIARCH["YagiArchitecture"]
        SLEIGHBASE["SleighArchitecture (base)"]
        
        subgraph "Factory Members"
            MLOADERFACT["m_loaderFactory"]
            MSYMBOLS["m_symbols"]
            MTYPE["m_type"]
        end
        
        subgraph "Action Groups"
            MRENAMEACTION["m_renameAction"]
            MRETYPEACTION["m_retypeAction"] 
            MARCHSPECIFIC["m_archSpecific"]
            MINITACTION["m_initAction"]
        end
        
        subgraph "Core Services"
            MLOGGER["m_logger"]
            MTRANSLATE["m_translate"]
            MDEFAULTCC["m_defaultCC"]
            MINJECTIONMAP["m_injectionMap"]
        end
    end
    
    YAGIARCH --> SLEIGHBASE
    YAGIARCH --> MLOADERFACT
    YAGIARCH --> MSYMBOLS
    YAGIARCH --> MTYPE
    YAGIARCH --> MRENAMEACTION
    YAGIARCH --> MRETYPEACTION
    YAGIARCH --> MARCHSPECIFIC
    YAGIARCH --> MINITACTION
    YAGIARCH --> MLOGGER
    YAGIARCH --> MTRANSLATE
    YAGIARCH --> MDEFAULTCC
    YAGIARCH --> MINJECTIONMAP
```

Sources: [yagi/include/yagiarchitecture.hh:22-84]()

## Factory System Architecture

The factory pattern provides abstraction for platform-specific implementations:

```mermaid
graph LR
    subgraph "Abstract Factories"
        LOADERFACT["LoaderFactory"]
        SYMBFACT["SymbolInfoFactory"]
        TYPEFACT["TypeInfoFactory"]
    end
    
    subgraph "IDA Pro Implementations"
        IDALOAD["IdaLoader"]
        IDASYMB["IdaSymbolInfo"]
        IDATYPE["IdaTypeInfo"]
    end
    
    subgraph "Core Services"
        YAGISCOPE["YagiScope"]
        TYPEMGR["TypeManager"]
        LOGGER["Logger"]
    end
    
    LOADERFACT --> IDALOAD
    SYMBFACT --> IDASYMB
    TYPEFACT --> IDATYPE
    
    SYMBFACT --> YAGISCOPE
    TYPEFACT --> TYPEMGR
    LOADERFACT --> LOGGER
```

Sources: [yagi/include/yagiarchitecture.hh:31-41]()

## Decompilation Data Flow

The following sequence illustrates the high-level data flow during function decompilation:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "Yagi Plugin"
    participant GDec as "GhidraDecompiler"
    participant YArch as "YagiArchitecture"
    participant Factories as "Factory System"
    participant Actions as "Action Groups"
    participant Ghidra as "Sleigh/Ghidra Core"
    
    User->>Plugin: "Request decompilation (F3)"
    Plugin->>GDec: "decompile(funcAddress)"
    GDec->>YArch: "Initialize architecture"
    YArch->>Factories: "Load symbols, types, program data"
    Factories-->>YArch: "Provide IDA Pro integration"
    
    YArch->>Actions: "Execute m_initAction group"
    YArch->>Actions: "Execute m_archSpecific group"
    YArch->>Ghidra: "Perform core decompilation"
    Ghidra-->>YArch: "P-code and analysis results"
    
    YArch->>Actions: "Execute m_retypeAction group"
    YArch->>Actions: "Execute m_renameAction group"
    YArch-->>GDec: "Processed decompilation"
    GDec-->>Plugin: "Decompiler::Result"
    Plugin-->>User: "Display formatted C code"
```

Sources: [yagi/include/yagiarchitecture.hh:44-61](), [yagi/include/decompiler.hh:98-126]()

## Extension Points

Yagi provides several extension mechanisms for customization:

**Action System**: Four distinct action groups allow insertion of custom processing at different phases:

| Action Group | Timing | Purpose |
|-------------|--------|---------|
| `m_initAction` | Before all processing | Architecture initialization |
| `m_archSpecific` | After initialization | Architecture-specific optimizations |
| `m_retypeAction` | After core analysis | Variable retyping |
| `m_renameAction` | Final phase | Symbol renaming and cleanup |

**Factory Injection**: Custom implementations can be provided for `LoaderFactory`, `SymbolInfoFactory`, and `TypeInfoFactory` to support different program analysis backends.

**Rule System**: Custom rules can be added for specific optimization patterns, as demonstrated by `RuleWindowsControlFlowGuard`.

Sources: [yagi/include/yagiarchitecture.hh:44-61](), [yagi/include/yagiarchitecture.hh:194-203](), [yagi/src/yagirule.cc:9-37]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [loader/CMakeLists.txt](loader/CMakeLists.txt)
- [yagi/src/idaloader.cc](yagi/src/idaloader.cc)

</details>



This guide covers the essential steps to install, configure, and begin using Yagi for decompiling functions in IDA Pro. It provides installation options, basic usage instructions, and key interactions needed to get productive quickly with the plugin.

For detailed build instructions and development setup, see [Building from Source](#2.1). For advanced installation configuration, see [Installation and Setup](#2.2).

## What is Yagi

Yagi integrates Ghidra's powerful decompilation engine directly into IDA Pro, providing high-quality C-like pseudocode generation for multiple processor architectures. The plugin operates as a native IDA extension that leverages Ghidra's Sleigh language framework and decompilation algorithms while maintaining full integration with IDA's database and user interface.

### Supported Architectures

| Architecture | Status | Sleigh Definition |
|-------------|--------|-------------------|
| x86/x86_64 | ✔️ | `x86.slaspec` |
| ARM/AArch64 | ✔️ | `ARM.slaspec`, `AARCH64.slaspec` |
| MIPS 32/64 | ✔️ | `MIPS.slaspec` |
| PowerPC | ✔️ | `PowerPC.slaspec` |
| SPARC | ✔️ | `sparc.slaspec` |
| AVR8 | ✔️ | `avr8.slaspec` |
| 6502 | ✔️ | `6502.slaspec` |
| Z80 | ✔️ | `z80.slaspec` |
| eBPF | ✔️ | `eBPF.slaspec` |

Sources: [README.md:13-37]()

## Installation Options

### Prebuilt Installers (Recommended)

Download the appropriate installer for your platform from the GitHub releases page:

- **Windows**: `yagi-1.0.0-win64.msi` - MSI package with all dependencies
- **Linux**: `yagi-1.0.0-Linux.sh` - Self-extracting shell script

#### Windows Installation
```
yagi-1.0.0-win64.msi
```
The installer automatically detects IDA Pro installation paths and installs the plugin files.

#### Linux Installation
```bash
./yagi-1.0.0-Linux.sh --prefix=[PATH_TO_IDA_INSTALL_FOLDER]
y
n
```

### Building from Source

For development or custom builds, Yagi requires:
- CMake 3.11+
- C++ compiler with IDA SDK
- Bison and Flex for Sleigh grammar parsing
- Git with submodules for Ghidra dependencies

```bash
git clone https://github.com/airbus-cert/Yagi --recursive
mkdir build_yagi
cd build_yagi
cmake ../Yagi -DIDA_SDK_SOURCE_DIR=[PATH_TO_IDA_SDK_ROOT_FOLDER]
cmake --build . --target package --config release
```

Sources: [README.md:58-144](), [CMakeLists.txt:1-54]()

## Plugin Architecture Overview

The following diagram shows how Yagi integrates into IDA Pro's environment and the key components involved in the decompilation process:

**Yagi Plugin Integration Architecture**

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro/Free"]
        IDASDK["IDA SDK"]
        IDADB[("IDA Database")]
        UI["IDA User Interface"]
    end
    
    subgraph "Yagi Plugin Components"
        PLUGIN["yagi_init()"]
        PLUGINRUN["Plugin::run()"]
        GHIDRADEC["GhidraDecompiler"]
        YAGIARCH["YagiArchitecture"]
    end
    
    subgraph "Ghidra Engine"
        SLEIGH["SleighArchitecture"]
        DECOMPCORE["Decompiler Core"]
        SLAFILES["Processor .sla Files"]
    end
    
    subgraph "IDA Integration Layer"
        IDALOAD["IdaLoader"]
        IDASYMB["IdaSymbolInfo"]
        IDATYPE["IdaTypeInfo"]
    end
    
    UI --> PLUGIN
    PLUGIN --> PLUGINRUN
    PLUGINRUN --> GHIDRADEC
    GHIDRADEC --> YAGIARCH
    
    YAGIARCH --> SLEIGH
    SLEIGH --> DECOMPCORE
    SLEIGH --> SLAFILES
    
    YAGIARCH --> IDALOAD
    YAGIARCH --> IDASYMB
    YAGIARCH --> IDATYPE
    
    IDALOAD --> IDADB
    IDASYMB --> IDADB
    IDATYPE --> IDADB
    
    IDASDK --> PLUGIN
```

Sources: [yagi/src/idaloader.cc:13-40](), [CMakeLists.txt:29-30]()

## First Use

Once installed, Yagi integrates seamlessly into IDA Pro's workflow. The plugin automatically initializes when IDA loads and becomes available through standard IDA interface interactions.

### Decompiling Your First Function

1. **Open a binary** in IDA Pro (any supported architecture)
2. **Navigate to a function** using IDA's standard navigation
3. **Position cursor** on the function name or within the function body
4. **Press F3** to trigger decompilation

The decompilation process follows this workflow:

**Decompilation Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "yagi_init/Plugin::run"
    participant Arch as "YagiArchitecture"
    participant Ghidra as "GhidraDecompiler"
    participant Loader as "IdaLoader"
    
    User->>IDA: "Press F3 on function"
    IDA->>Plugin: "Trigger plugin execution"
    Plugin->>Plugin: "compute_compiler()"
    Plugin->>Arch: "Initialize architecture"
    
    Arch->>Loader: "loadFill() - get bytes"
    Loader->>IDA: "get_bytes() IDA API call"
    IDA-->>Loader: "Function bytes"
    
    Arch->>Ghidra: "Analyze with Sleigh"
    Ghidra->>Ghidra: "Generate P-code"
    Ghidra->>Ghidra: "Perform decompilation"
    
    Ghidra-->>Arch: "Decompiled C code"
    Arch-->>Plugin: "Formatted output"
    Plugin->>IDA: "Display in custom viewer"
    IDA-->>User: "Show decompiled code"
```

Sources: [README.md:47](), [yagi/src/idaloader.cc:29-32]()

## Key Interactions

Yagi provides intuitive keyboard shortcuts and mouse interactions that integrate with IDA's standard interface patterns:

| Interaction | Method | Function |
|-------------|--------|----------|
| **Decompile Function** | Position cursor + `F3` | Trigger `GhidraDecompiler::decompile()` |
| **Edit Variable Type** | `Y` | Modify type information in IDA database |
| **Clear Type Definition** | `C` | Remove custom type annotations |
| **Edit Variable Name** | `N` | Rename local variables and parameters |
| **View Cross References** | `X` | Navigate to symbol references |
| **Navigate to Definition** | Double-click | Jump to symbol definitions |

### Data Persistence

All modifications made through Yagi are automatically synchronized with IDA's database:
- **Variable names** are stored in IDA's local variable tables
- **Type information** integrates with IDA's type system
- **Function prototypes** are saved to IDA's function database

Changes persist across IDA sessions and are included in IDA database saves.

Sources: [README.md:45-54]()

## Quick Troubleshooting

### Plugin Not Loading
- Verify IDA SDK compatibility with your IDA version
- Check that processor `.sla` files are installed in the correct directory
- Ensure all dependencies (Ghidra submodules) are properly initialized

### Decompilation Errors
- Confirm the target architecture is supported (see table above)
- Verify function boundaries are correctly identified in IDA
- Check IDA's log window for specific error messages from the `YagiArchitecture` component

### Performance Considerations
- Large functions may take several seconds to decompile
- Complex control flow (many nested loops, exception handlers) increases processing time
- The `compute_compiler()` function runs once per session to optimize subsequent decompilations

## Next Steps

After successfully installing and testing basic decompilation:

- **Advanced Usage**: Learn about type management and symbol resolution in [Type and Symbol Management](#5)
- **Architecture-Specific Features**: Explore specialized optimizations in [Architecture-Specific Actions](#6.2)
- **Customization**: Understand the action system for extending functionality in [Action System](#6)
- **Development**: Set up a development environment in [Building from Source](#2.1)

The core decompilation engine and its integration with IDA Pro are covered in detail in [Core Decompilation Engine](#3).

Sources: [README.md:1-176](), [CMakeLists.txt:1-54](), [CHANGELOG.md:1-26]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)
- [yagi/CMakeLists.txt](yagi/CMakeLists.txt)
- [yagi/src/idaloader.cc](yagi/src/idaloader.cc)

</details>



This document provides comprehensive instructions for building Yagi from source code on Windows, Linux, and macOS platforms. It covers all required dependencies, build configuration, and the complete compilation process from Ghidra integration through plugin generation.

For information about installing pre-built binaries, see [Installation and Setup](#2.2). For details about the plugin architecture, see [Architecture Overview](#1.1).

## Prerequisites and Dependencies

Yagi requires several external dependencies and tools to build successfully. The build system uses CMake with minimum version 3.11 and compiles against C++17 standard.

### Required Dependencies

| Dependency | Purpose | Detection Method |
|------------|---------|------------------|
| **IDA SDK** | Plugin development headers and libraries | `FindIdaSdk.cmake` module |
| **Ghidra Source** | Decompiler engine and Sleigh compiler | Git submodule at `ghidra/ghidra` |
| **Bison** | Parser generator for Sleigh language | `find_package(BISON REQUIRED)` |
| **Flex** | Lexical analyzer generator | `find_package(FLEX REQUIRED)` |
| **Google Test** | Unit testing framework (optional) | Enabled with `BUILD_TESTS=ON` |

### Platform-Specific Build Tools

**Windows:**
- Visual Studio 2017 or later with MSVC compiler
- CMake 3.11+
- Git for submodule management

**Linux:**
- GCC with C++17 support
- CMake 3.11+
- Development packages for Bison and Flex

**macOS:**
- Xcode command line tools or Clang
- CMake (via Homebrew recommended)
- Bison and Flex (via Homebrew)

**Build Dependency Flow Diagram**
```mermaid
graph TD
    CMAKE["cmake_minimum_required(VERSION 3.11)"] --> PROJECT["project(yagi LANGUAGES CXX VERSION 1.5.0)"]
    
    PROJECT --> FINDBISON["find_package(BISON REQUIRED)"]
    PROJECT --> FINDFLEX["find_package(FLEX REQUIRED)"]
    PROJECT --> FINDIDA["find_package(IdaSdk)"]
    
    FINDBISON --> PARSERS["Bison Parsers"]
    FINDFLEX --> LEXERS["Flex Lexers"]
    FINDIDA --> IDASDK["IDA SDK Libraries"]
    
    PARSERS --> LIBBASE["libbase (Base Ghidra Components)"]
    LEXERS --> LIBSLEIGH["libsleigh (Sleigh Compiler)"]
    LIBBASE --> LIBSLEIGH
    
    LIBSLEIGH --> SLEIGHC["sleighc (Sleigh Compiler Executable)"]
    LIBSLEIGH --> LIBDECOMP["libdecomp (Decompiler Core)"]
    
    SLEIGHC --> SLAFILES["*.sla Architecture Files"]
    LIBDECOMP --> YAGISTATIC["yagi_static (Core Library)"]
    
    YAGISTATIC --> YAGI32["yagi (32-bit Plugin)"]
    YAGISTATIC --> YAGI64["yagi64 (64-bit Plugin)"]
    IDASDK --> YAGI32
    IDASDK --> YAGI64
    
    SLAFILES --> INSTALL["Installation Package"]
    YAGI32 --> INSTALL
    YAGI64 --> INSTALL
```

Sources: [CMakeLists.txt:1-54](), [ghidra/CMakeLists.txt:89-154](), [yagi/CMakeLists.txt:71-149]()

## Build Configuration

### Environment Setup

**1. Clone Repository with Submodules**
```bash
git clone --recursive https://github.com/airbus-cert/Yagi.git
cd Yagi
```

**2. Set IDA SDK Path**
The build system requires the `IDA_SDK_SOURCE_DIR` environment variable pointing to your IDA SDK installation:

```bash
# Linux/macOS
export IDA_SDK_SOURCE_DIR=/path/to/idasdk

# Windows
set IDA_SDK_SOURCE_DIR=C:\path\to\idasdk
```

**3. Configure Build Options**
Available CMake options include:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TESTS` | `OFF` | Enable unit test compilation |
| `CMAKE_BUILD_TYPE` | `Release` | Build configuration (Release/Debug) |

**CMake Target Architecture**
```mermaid
graph LR
    subgraph "Core Libraries"
        LIBBASE["libbase"]
        LIBSLEIGH["libsleigh"] 
        LIBDECOMP["libdecomp"]
    end
    
    subgraph "Yagi Components"
        YAGISTATIC["yagi_static"]
        YAGI["yagi (32-bit)"]
        YAGI64["yagi64 (64-bit)"]
    end
    
    subgraph "Tools & Tests"
        SLEIGHC["sleighc"]
        UNITTEST["yagi_unit_test"]
    end
    
    LIBBASE --> LIBSLEIGH
    LIBSLEIGH --> LIBDECOMP
    LIBDECOMP --> YAGISTATIC
    YAGISTATIC --> YAGI
    YAGISTATIC --> YAGI64
    
    LIBBASE --> SLEIGHC
    LIBSLEIGH --> SLEIGHC
    
    YAGISTATIC --> UNITTEST
```

Sources: [CMakeLists.txt:5-38](), [yagi/CMakeLists.txt:4-41](), [cmake/FindIdaSdk.cmake:3-21]()

## Sleigh Architecture Compilation

Yagi supports multiple processor architectures through Sleigh language definitions that must be compiled into `.sla` files during the build process.

### Architecture Compilation Process

The build system uses the `SLA_TARGET` macro from `CmakeGenerateSLA.cmake` to compile each architecture's `.slaspec` file into a binary `.sla` file using the `sleighc` compiler.

**Supported Architecture Matrix**

| Architecture | Variants | Source Files | Output Files |
|--------------|----------|--------------|--------------|
| **x86** | 32-bit, 64-bit | `x86.slaspec`, `x86-64.slaspec` | `x86.sla`, `x86-64.sla` |
| **ARM** | Big/Little Endian | `ARM7_be.slaspec`, `ARM7_le.slaspec` | `ARM7_be.sla`, `ARM7_le.sla` |
| **AArch64** | Big/Little Endian | `AARCH64.slaspec`, `AARCH64BE.slaspec` | `AARCH64.sla`, `AARCH64BE.sla` |
| **PowerPC** | 32/64-bit BE/LE | `ppc_32_be.slaspec`, `ppc_64_le.slaspec`, etc. | `ppc_32_be.sla`, `ppc_64_le.sla`, etc. |
| **MIPS** | 32/64-bit BE/LE | `mips32be.slaspec`, `mips64le.slaspec`, etc. | `mips32be.sla`, `mips64le.sla`, etc. |
| **SPARC** | 32/64-bit | `SparcV9_32.slaspec`, `SparcV9_64.slaspec` | `SparcV9_32.sla`, `SparcV9_64.sla` |
| **Atmel AVR** | 8/32-bit variants | `avr8.slaspec`, `avr32a.slaspec`, `avr8xmega.slaspec` | `avr8.sla`, `avr32a.sla`, `avr8xmega.sla` |
| **6502** | 8-bit | `6502.slaspec` | `6502.sla` |
| **Z80** | 8-bit | `z80.slaspec` | `z80.sla` |
| **eBPF** | Extended Berkeley Packet Filter | `eBPF.slaspec` | `eBPF.sla` |

**Sleigh Compilation Flow**
```mermaid
graph TD
    subgraph "Ghidra Processors"
        X86SPEC["x86.slaspec"]
        ARMSPEC["ARM7_le.slaspec"] 
        MIPSSPEC["mips32le.slaspec"]
        PPCSPEC["ppc_64_le.slaspec"]
        OTHER["... other .slaspec files"]
    end
    
    subgraph "Build Process"
        SLEIGHC["sleighc (Sleigh Compiler)"]
        BISONXML["xml.y (Bison Parser)"]
        BISONPCODE["pcodeparse.y (Bison Parser)"]
        BISONGRAMMAR["grammar.y (Bison Parser)"]
        BISONSLGH["slghparse.y (Bison Parser)"]
        FLEXSCAN["slghscan.l (Flex Lexer)"]
    end
    
    subgraph "Output Directory"
        SLEIGHDIR["${CMAKE_BINARY_DIR}/sleigh/"]
        X86SLA["x86.sla"]
        ARMSLA["ARM7_le.sla"]
        MIPSSLA["mips32le.sla"]
        PPCSLA["ppc_64_le.sla"]
        OTHERSLA["... other .sla files"]
    end
    
    BISONXML --> SLEIGHC
    BISONPCODE --> SLEIGHC
    BISONGRAMMAR --> SLEIGHC
    BISONSLGH --> SLEIGHC
    FLEXSCAN --> SLEIGHC
    
    X86SPEC --> SLEIGHC
    ARMSPEC --> SLEIGHC
    MIPSSPEC --> SLEIGHC
    PPCSPEC --> SLEIGHC
    OTHER --> SLEIGHC
    
    SLEIGHC --> SLEIGHDIR
    SLEIGHDIR --> X86SLA
    SLEIGHDIR --> ARMSLA
    SLEIGHDIR --> MIPSSLA
    SLEIGHDIR --> PPCSLA
    SLEIGHDIR --> OTHERSLA
```

Sources: [ghidra/CMakeLists.txt:154-315](), [ghidra/CMakeLists.txt:89-92](), [ghidra/CMakeLists.txt:110-135]()

## Platform-Specific Build Instructions

### Windows Build

**1. Configure with Visual Studio**
```cmd
mkdir build
cd build
cmake -G "Visual Studio 16 2019" -A x64 -DIDA_SDK_SOURCE_DIR=C:\idasdk ..
```

**2. Build All Targets**
```cmd
cmake --build . --config Release
```

The Windows build uses specific MSVC compiler flags and linking options defined in the CMakeLists.txt files:

- Static runtime linking (`/MT` for Release, `/MTd` for Debug)
- Warnings as errors (`/WX`)
- Whole archive linking for `libbase.lib` to ensure static initializers are preserved

### Linux Build

**1. Configure Build**
```bash
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release -DIDA_SDK_SOURCE_DIR=/path/to/idasdk ..
```

**2. Compile**
```bash
make -j$(nproc)
```

### macOS Build

**1. Install Dependencies**
```bash
brew install cmake bison flex
```

**2. Configure and Build**
```bash
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release -DIDA_SDK_SOURCE_DIR=/path/to/idasdk ..
make -j$(sysctl -n hw.ncpu)
```

The macOS build automatically detects ARM64 vs x86_64 architecture and selects appropriate IDA SDK libraries.

**Platform-Specific Library Paths**
```mermaid
graph TD
    subgraph "IDA SDK Detection"
        FINDIDA["FindIdaSdk.cmake"]
        IDASDKDIR["IDA_SDK_SOURCE_DIR"]
    end
    
    subgraph "Windows"
        WINLIB64["lib/x64_win_vc_64/ida.lib"]
        WINLIB32["lib/x64_win_vc_32/ida.lib"]
    end
    
    subgraph "Linux"
        LINUXLIB64["lib/x64_linux_gcc_64/libida64.so"]
        LINUXLIB32["lib/x64_linux_gcc_32/libida.so"]
    end
    
    subgraph "macOS Intel"
        MACLIB64["lib/x64_mac_clang_64/libida64.dylib"]
        MACLIB32["lib/x64_mac_clang_32/libida.dylib"]
    end
    
    subgraph "macOS Apple Silicon"
        MACARMLIB64["lib/arm64_mac_clang_64/libida64.dylib"]
        MACARMLIB32["lib/arm64_mac_clang_32/libida.dylib"]
    end
    
    FINDIDA --> IDASDKDIR
    IDASDKDIR --> WINLIB64
    IDASDKDIR --> WINLIB32
    IDASDKDIR --> LINUXLIB64
    IDASDKDIR --> LINUXLIB32
    IDASDKDIR --> MACLIB64
    IDASDKDIR --> MACLIB32
    IDASDKDIR --> MACARMLIB64
    IDASDKDIR --> MACARMLIB32
```

Sources: [cmake/FindIdaSdk.cmake:24-41](), [CMakeLists.txt:18-21](), [yagi/CMakeLists.txt:105-112](), [yagi/CMakeLists.txt:140-147]()

## Build Output Structure

After successful compilation, the build generates the following artifacts in the `${CMAKE_BINARY_DIR}/bin` directory:

### Core Libraries
- `libbase` - Base Ghidra components and XML parsing
- `libsleigh` - Sleigh language compiler and processor definitions  
- `libdecomp` - Core decompilation engine
- `yagi_static` - Yagi core functionality (for testing)

### Executable Tools
- `sleighc` - Sleigh compiler for generating `.sla` files

### Plugin Binaries
- `yagi.dll/.so/.dylib` - 32-bit IDA Pro plugin
- `yagi64.dll/.so/.dylib` - 64-bit IDA Pro plugin

### Architecture Support Files
All compiled `.sla` files are placed in `${CMAKE_BINARY_DIR}/sleigh/` and organized by processor family for installation.

### Installation Packaging

The build system supports creating installation packages:

**Windows:** Uses WiX toolset to generate `.msi` installers with GUID `3fceb3d1-542b-469d-a5af-7068f95e7a68`

**Linux/macOS:** Creates compressed archives (`.tar.gz`) for manual installation

Sources: [CMakeLists.txt:15-16](), [CMakeLists.txt:45-53](), [yagi/CMakeLists.txt:93-96](), [yagi/CMakeLists.txt:130-133]()

## Troubleshooting Common Build Issues

### IDA SDK Not Found
Ensure `IDA_SDK_SOURCE_DIR` points to a valid IDA SDK installation containing `include/ida.hpp`. The SDK path detection is handled by the `FindIdaSdk.cmake` module.

### Missing Bison/Flex
Install development packages for parser generators. On Ubuntu: `sudo apt-get install bison flex`. On macOS: `brew install bison flex`.

### Static Initializer Issues (Windows)
The Windows build uses `/WHOLEARCHIVE:libbase.lib` linker option to ensure all static initializers from Ghidra libraries are properly included, preventing missing `PrintLanguage` registrations.

### Submodule Update Issues
Ensure Ghidra submodule is properly initialized:
```bash
git submodule update --init --recursive
```

Sources: [cmake/FindIdaSdk.cmake:16-20](), [yagi/CMakeLists.txt:108-111](), [yagi/CMakeLists.txt:143-146]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This page covers the installation of pre-built Yagi plugin packages into IDA Pro or IDA Free environments. It focuses on deploying the compiled plugin binaries and configuring the system for first use.

For information about building Yagi from source code, see [Building from Source](#2.1). For details about how the plugin initializes and integrates with IDA Pro after installation, see [Plugin Initialization](#3.1).

## Overview

Yagi provides pre-built installers that automatically deploy the plugin files, Ghidra decompiler components, and processor language definitions into your IDA installation. The installation process places the necessary files in IDA's plugin directory structure and configures the integration between IDA Pro and the Ghidra decompilation engine.

## Prerequisites

Before installing Yagi, ensure you have:

| Requirement | Details |
|-------------|---------|
| **IDA Pro/Free** | Compatible with IDA Pro or IDA Free (version 7.0+) |
| **Operating System** | Windows (64-bit) or Linux (64-bit) |
| **Architecture Support** | Target binaries using supported processor architectures |
| **Disk Space** | ~100MB for plugin files and language definitions |

### Supported Architectures

Yagi supports decompilation for the following processor architectures through Sleigh language definitions:

| Architecture | Status | Notes |
|--------------|--------|-------|
| x86/x86_64 | ✔️ | Full support including 16-bit Real Mode |
| ARM/AArch64 | ✔️ | ARMv8 support included |
| PowerPC 32/64 | ✔️ | Big and little endian |
| MIPS 32/64 | ✔️ | With T9 register optimization |
| SPARC | ✔️ | SPARC V9 support |
| AVR8 | ✔️ | Atmel processors |
| 6502 | ✔️ | Classic 8-bit processor |
| Z80 | ✔️ | Z80 family |
| eBPF | ✔️ | Extended Berkeley Packet Filter |

Sources: [README.md:13-37]()

## Installation Process

### Installation Flow Diagram

```mermaid
flowchart TD
    Download["Download Installer"]
    CheckOS{"Operating System?"}
    WinInstall["Run .msi Installer"]
    LinInstall["Run .sh Script"]
    Deploy["Deploy Plugin Files"]
    ConfigIDA["Configure IDA Integration"]
    VerifyInstall["Verify Installation"]
    Ready["Ready to Use"]
    
    Download --> CheckOS
    CheckOS -->|"Windows"| WinInstall
    CheckOS -->|"Linux"| LinInstall
    WinInstall --> Deploy
    LinInstall --> Deploy
    Deploy --> ConfigIDA
    ConfigIDA --> VerifyInstall
    VerifyInstall --> Ready
```

Sources: [README.md:11](), [README.md:88-92](), [README.md:136-142]()

### Downloading Pre-built Installers

Pre-built installers are available from the GitHub releases page. Download the appropriate package for your platform:

- **Windows**: `yagi-1.0.0-win64.msi`
- **Linux**: `yagi-1.0.0-Linux.sh`

The installers include all necessary dependencies and Sleigh language processor definitions.

Sources: [README.md:11]()

### Windows Installation

#### Using the MSI Installer

1. **Run the Installer**: Double-click the downloaded `.msi` file
2. **Choose Installation Directory**: The installer defaults to detecting your IDA Pro installation
3. **Complete Installation**: The installer will deploy:
   - Plugin binaries (`yagi.dll`, `yagi64.dll`)
   - Ghidra decompiler libraries
   - Sleigh processor language files (`.sla`)
   - Configuration files

The installer automatically detects IDA Pro installations and places files in the appropriate plugin directories.

#### Manual Directory Configuration

If the installer cannot auto-detect your IDA installation, specify the installation directory manually. The installer uses the `CPACK_PACKAGE_INSTALL_DIRECTORY` parameter to determine the target location.

Sources: [README.md:88-92]()

### Linux Installation

#### Using the Shell Script Installer

1. **Make Executable**: `chmod +x yagi-1.0.0-Linux.sh`
2. **Run with Prefix**: 
   ```bash
   ./yagi-1.0.0-Linux.sh --prefix=[PATH_TO_IDA_INSTALL_FOLDER]
   ```
3. **Confirm Installation**: 
   - Answer `y` to install
   - Answer `n` to skip creating shortcuts

The script will extract and deploy all plugin components to the specified IDA installation directory.

Sources: [README.md:136-142]()

## Post-Installation File Structure

After successful installation, the following file structure is created within your IDA installation:

### Plugin File Layout

```mermaid
graph TD
    IDARoot["IDA Installation Root"]
    PluginsDir["plugins/"]
    ProcDir["procs/"]
    
    Yagi32["yagi.dll / yagi.so"]
    Yagi64["yagi64.dll / yagi64.so"]
    
    SleighFiles["*.sla processor files"]
    ConfigFiles["yagi configuration"]
    
    IDARoot --> PluginsDir
    IDARoot --> ProcDir
    
    PluginsDir --> Yagi32
    PluginsDir --> Yagi64
    
    ProcDir --> SleighFiles
    PluginsDir --> ConfigFiles
```

The plugin files are automatically loaded by IDA Pro's plugin system during startup.

Sources: [README.md:92](), [README.md:142]()

## Verification and First Use

### Testing the Installation

1. **Start IDA Pro**: Launch IDA Pro or IDA Free
2. **Load a Binary**: Open a binary file for analysis
3. **Navigate to Function**: Place cursor on a function in the disassembly view
4. **Trigger Decompilation**: Press `F3` to invoke Yagi decompilation

If installation was successful, a new window will display the decompiled C code.

### Available Keyboard Shortcuts

Once installed, Yagi provides the following interaction methods:

| Key | Function | Description |
|-----|----------|-------------|
| `F3` | Decompile | Primary decompilation trigger |
| `Y` | Edit Type | Modify variable/symbol types |
| `C` | Clear Type | Remove type annotations |
| `N` | Edit Name | Rename variables/symbols |
| `X` | Cross References | Navigate to references |

Double-clicking on keywords in the decompiled output provides navigation functionality.

Sources: [README.md:45-53]()

## Integration Architecture

### IDA Pro Plugin Integration

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDACore["IDA Pro Core"]
        PluginMgr["Plugin Manager"]
        IDADatabase["IDA Database"]
        IDASDK["IDA SDK Interface"]
    end
    
    subgraph "Yagi Plugin Components"
        YagiDLL["yagi.dll/yagi64.dll"]
        PluginInit["yagi_init()"]
        DecompilerEngine["GhidraDecompiler"]
        UICallbacks["UI Event Handlers"]
    end
    
    subgraph "Ghidra Integration"
        SleighArch["SleighArchitecture"]
        ProcessorDefs["Sleigh .sla Files"]
        DecompCore["Decompiler Core"]
    end
    
    PluginMgr --> YagiDLL
    YagiDLL --> PluginInit
    PluginInit --> DecompilerEngine
    DecompilerEngine --> UICallbacks
    
    UICallbacks --> IDASDK
    IDASDK --> IDADatabase
    
    DecompilerEngine --> SleighArch
    SleighArch --> ProcessorDefs
    SleighArch --> DecompCore
    
    IDACore --> PluginMgr
```

The plugin integrates with IDA Pro through the standard plugin API, registering event handlers and UI callbacks for decompilation requests.

Sources: [README.md:47]()

## Configuration Considerations

### Compiler Detection

Yagi automatically detects compiler characteristics during initialization:
- **Compiler Type**: MSVC, GCC detection
- **Architecture**: Processor type and bitness
- **Endianness**: Big/little endian configuration
- **Calling Conventions**: Platform-specific conventions

### Memory Requirements

The plugin loads Ghidra decompiler components into memory, requiring additional RAM:
- Base plugin: ~50MB
- Processor definitions: ~20MB per architecture
- Decompilation workspace: Variable based on function complexity

### Performance Considerations

Initial decompilation may take longer as the plugin:
1. Loads appropriate Sleigh language definitions
2. Analyzes function control flow
3. Builds symbol and type information
4. Generates optimized C code representation

Subsequent decompilations of the same function use cached results for improved performance.

## Troubleshooting

### Common Installation Issues

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Plugin Not Loading** | F3 has no effect | Verify plugin files in correct directory |
| **Architecture Unsupported** | Error during decompilation | Check supported architecture table |
| **Missing Dependencies** | Plugin fails to initialize | Reinstall using complete installer package |
| **Permission Issues** | Installation fails | Run installer with administrator privileges |

### Verification Commands

To verify successful installation:
1. Check IDA Pro plugin menu for Yagi entry
2. Verify plugin files exist in IDA's `plugins/` directory
3. Confirm processor `.sla` files in appropriate processor directory
4. Test decompilation on simple function

Changes made through Yagi (variable names, types) are automatically saved to the IDA database file.

Sources: [README.md:54]()

---

# Page: Core Decompilation Engine

# Core Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/z80_payload_test.cc](tests/z80_payload_test.cc)
- [yagi/include/ghidradecompiler.hh](yagi/include/ghidradecompiler.hh)
- [yagi/include/print.hh](yagi/include/print.hh)
- [yagi/src/ghidradecompiler.cc](yagi/src/ghidradecompiler.cc)
- [yagi/src/yagiarchitecture.cc](yagi/src/yagiarchitecture.cc)

</details>



The core decompilation engine provides the fundamental infrastructure for converting binary code into readable C code using Ghidra's decompilation algorithms within the IDA Pro environment. This system is built around two primary classes: `GhidraDecompiler` and `YagiArchitecture`, which work together to manage the entire decompilation pipeline from binary analysis to C code generation.

For information about the plugin initialization and integration with IDA Pro, see [Plugin Initialization](#3.1). For details about the step-by-step decompilation process, see [Decompilation Process](#3.2).

## Architecture Overview

The core decompilation engine follows a layered architecture where `GhidraDecompiler` serves as the primary interface while `YagiArchitecture` provides the execution environment and manages the underlying Ghidra components.

**Core Decompilation Engine Architecture**
```mermaid
graph TB
    subgraph "Decompiler Interface"
        GhidraDecompiler["GhidraDecompiler"]
        DecompilerInterface["Decompiler::decompile()"]
        BuildFactory["GhidraDecompiler::build()"]
    end
    
    subgraph "Architecture Layer"
        YagiArchitecture["YagiArchitecture"]
        SleighArchitecture["Ghidra SleighArchitecture"]
        DocumentStorage["DocumentStorage"]
    end
    
    subgraph "Core Systems"
        TypeManager["TypeManager"]
        Database["Database (symboltab)"]
        YagiScope["YagiScope"]
        LoaderFactory["LoaderFactory"]
    end
    
    subgraph "Action System"
        ActionRenameVar["ActionRenameVar"]
        ActionSyncStackVar["ActionSyncStackVar"] 
        ActionLoadLocalScope["ActionLoadLocalScope"]
        ActionMIPST9["ActionMIPST9Optimization"]
    end
    
    subgraph "Output Generation"
        IdaPrint["IdaPrint"]
        IdaEmit["IdaEmit"]
        PrintLanguage["PrintLanguage"]
    end
    
    GhidraDecompiler --> YagiArchitecture
    DecompilerInterface --> GhidraDecompiler
    BuildFactory --> YagiArchitecture
    
    YagiArchitecture --> SleighArchitecture
    YagiArchitecture --> TypeManager
    YagiArchitecture --> Database
    YagiArchitecture --> LoaderFactory
    
    Database --> YagiScope
    
    YagiArchitecture --> ActionRenameVar
    YagiArchitecture --> ActionSyncStackVar
    YagiArchitecture --> ActionLoadLocalScope
    YagiArchitecture --> ActionMIPST9
    
    YagiArchitecture --> IdaPrint
    IdaPrint --> IdaEmit
    IdaPrint --> PrintLanguage
    
    style GhidraDecompiler fill:#e1f5fe
    style YagiArchitecture fill:#f3e5f5
    style IdaPrint fill:#e8f5e8
```

Sources: [yagi/src/ghidradecompiler.cc:16-20](), [yagi/src/yagiarchitecture.cc:11-30](), [yagi/include/print.hh:189-195]()

## GhidraDecompiler Class

The `GhidraDecompiler` class implements the main `Decompiler` interface and serves as the primary entry point for all decompilation operations. It manages a single `YagiArchitecture` instance and provides methods for function decompilation and architecture configuration.

### Key Responsibilities

| Method | Purpose | Return Type |
|--------|---------|--------------|
| `decompile()` | Main decompilation entry point | `std::optional<Decompiler::Result>` |
| `build()` | Static factory for creating instances | `std::optional<std::unique_ptr<Decompiler>>` |
| `compute_sleigh_id()` | Generates Sleigh language identifier | `std::string` |
| `findVarSymbols()` | Extracts variable symbol information | `void` |
| `findFunctionSymbols()` | Extracts function call information | `void` |

### Sleigh ID Computation

The decompiler maps compiler types to Ghidra's Sleigh language specifications through `compute_sleigh_id()`. The method constructs identifiers in the format: `language:endianness:bitness:variant`.

**Supported Architecture Mappings**
```mermaid
graph LR
    subgraph "Compiler Types"
        X86["Compiler::Language::X86"]
        ARM["Compiler::Language::ARM"] 
        MIPS["Compiler::Language::MIPS"]
        eBPF["Compiler::Language::eBPF"]
        SPARC["Compiler::Language::SPARC"]
    end
    
    subgraph "Sleigh Languages"
        X86Sleigh["x86:LE:32:default"]
        ARMSleigh["ARM:LE:32:v7"]
        MIPSSleigh["MIPS:BE:32:default"]
        eBPFSleigh["eBPF:LE:64:default"]
        SPARCSleigh["sparc:BE:32:default"]
    end
    
    X86 --> X86Sleigh
    ARM --> ARMSleigh
    MIPS --> MIPSSleigh
    eBPF --> eBPFSleigh
    SPARC --> SPARCSleigh
```

Sources: [yagi/src/ghidradecompiler.cc:222-343](), [yagi/include/ghidradecompiler.hh:80-86]()

### Symbol Extraction Pipeline

The decompiler extracts three categories of symbols during analysis:

1. **Variable Symbols** - Local variables with memory locations and program counter references
2. **Function Symbols** - Called functions and the current function being analyzed  
3. **Constant Symbols** - Immediate values used in operations

Each symbol extraction method populates a `std::map<std::string, MemoryLocation>` that associates symbol names with their memory locations and usage points.

Sources: [yagi/src/ghidradecompiler.cc:23-147](), [yagi/include/ghidradecompiler.hh:37-51]()

## YagiArchitecture Class

`YagiArchitecture` extends Ghidra's `SleighArchitecture` to provide the execution environment for decompilation. It manages the type system, symbol database, action framework, and architecture-specific optimizations.

### Core Components

The architecture initializes several key subsystems during the `build*` methods:

| Component | Method | Purpose |
|-----------|--------|---------|
| `TypeManager` | `buildTypegrp()` | Manages data types and type resolution |
| `Database` | `buildDatabase()` | Symbol table with `YagiScope` |
| `LoaderFactory` | `buildLoader()` | Memory and file loading interface |
| Action System | `buildAction()` | Variable renaming and optimization actions |

### Action Framework

`YagiArchitecture` implements a sophisticated action system that processes functions through multiple stages:

**Action Execution Flow**
```mermaid
sequenceDiagram
    participant Caller
    participant YagiArch as "YagiArchitecture"
    participant InitAction as "m_initAction"
    participant ArchAction as "m_archSpecific" 
    participant RetypeAction as "m_retypeAction"
    participant RenameAction as "m_renameAction"
    participant GhidraActions as "allacts.getCurrent()"
    
    Caller->>YagiArch: "performActions(Funcdata)"
    YagiArch->>InitAction: "perform(data)"
    YagiArch->>GhidraActions: "perform(data) [break at constbase]"
    YagiArch->>ArchAction: "perform(data)"
    YagiArch->>RetypeAction: "perform(data)"
    YagiArch->>GhidraActions: "perform(data) [complete]"
    YagiArch->>RenameAction: "perform(data)"
    YagiArch-->>Caller: "return combined result"
```

### Architecture-Specific Optimizations

The architecture supports specialized actions for different processor families:

- **x86/Windows**: Control Flow Guard patching via `RuleWindowsControlFlowGuard`
- **MIPS**: T9 register optimization via `ActionMIPST9Optimization`  
- **eBPF**: System call injection via `ActionAddeBPFSyscall`

Sources: [yagi/src/yagiarchitecture.cc:104-136](), [yagi/src/yagiarchitecture.cc:86-101](), [yagi/src/yagiarchitecture.cc:386-400]()

## Decompiler Factory System

The `GhidraDecompiler::build()` method implements a factory pattern that creates configured decompiler instances:

**Factory Build Process**
```mermaid
graph TD
    BuildRequest["GhidraDecompiler::build()"]
    ComputeSleigh["compute_sleigh_id()"]
    CreateArch["new YagiArchitecture()"]
    AddOptimizations["Add arch-specific actions"]
    InitArch["architecture->init()"]
    CreateDecompiler["new GhidraDecompiler()"]
    
    BuildRequest --> ComputeSleigh
    ComputeSleigh --> CreateArch
    CreateArch --> AddOptimizations
    AddOptimizations --> InitArch
    InitArch --> CreateDecompiler
    
    subgraph "Dependencies"
        Logger["std::unique_ptr<Logger>"]
        SymbolDB["std::unique_ptr<SymbolInfoFactory>"]
        TypeDB["std::unique_ptr<TypeInfoFactory>"]
    end
    
    CreateArch --> Logger
    CreateArch --> SymbolDB  
    CreateArch --> TypeDB
```

The factory configures the architecture with:

- Sleigh language specification based on `Compiler` settings
- Default calling convention computation via `compute_default_cc()`
- Injection mappings for function name replacements
- Architecture-specific rules and actions

Sources: [yagi/src/ghidradecompiler.cc:365-413](), [yagi/include/ghidradecompiler.hh:103-108]()

## Type System Integration  

The core engine integrates closely with Yagi's type management system. `YagiArchitecture` creates a `TypeManager` instance that maintains core C types and interfaces with IDA Pro's type information.

### Core Type Definitions

The architecture initializes fundamental types during `buildTypegrp()`:

```cpp
types->setCoreType("void", 1, TYPE_VOID, false);
types->setCoreType("uint32_t", 4, TYPE_UINT, false);  
types->setCoreType("int32_t", 4, TYPE_INT, false);
types->setCoreType("float", 4, TYPE_FLOAT, false);
```

The type system supports both standard C types and IDA-specific types like `__uint8`, `__uint16` for unknown-sized integers.

Sources: [yagi/src/yagiarchitecture.cc:44-67](), [yagi/include/ghidradecompiler.hh:8-9]()

## Error Handling and Recovery

The decompilation engine implements comprehensive error handling with multiple exception types:

- `LowlevelError` - Ghidra internal errors during analysis
- `Error` - General Ghidra framework errors  
- `std::exception` - Standard C++ exceptions
- `NoDefaultCallingConvention` - Missing calling convention for architecture

All errors are logged through the injected `Logger` instance and result in `std::nullopt` return values rather than propagating exceptions to the caller.

Sources: [yagi/src/ghidradecompiler.cc:204-218](), [yagi/src/ghidradecompiler.cc:408-412]()

---

# Page: Plugin Initialization

# Plugin Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/plugin.cc](yagi/src/plugin.cc)
- [yagi/src/yagi.cc](yagi/src/yagi.cc)

</details>



This document explains how the Yagi plugin initializes within IDA Pro, including compiler detection, Ghidra path discovery, and the creation of core decompilation components. This covers the startup sequence from IDA Pro's plugin loading through the instantiation of the `GhidraDecompiler` and `Plugin` objects.

For information about the decompilation process after initialization, see [Decompilation Process](#3.2). For details about user interface integration, see [User Interface and Interaction](#4.1).

## Initialization Flow

The plugin initialization follows a structured sequence that begins when IDA Pro loads the plugin and culminates in a ready-to-use decompilation engine.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant yagi_init as "yagi_init()"
    participant compute_compiler as "compute_compiler()"
    participant ghidra_init as "ghidra::init()"
    participant GhidraDecompiler as "GhidraDecompiler"
    participant Plugin as "Plugin"
    
    IDA->>yagi_init: "Load plugin"
    yagi_init->>yagi_init: "Create IdaLogger"
    yagi_init->>yagi_init: "Search Ghidra paths"
    yagi_init->>ghidra_init: "Initialize Ghidra subsystem"
    yagi_init->>compute_compiler: "Detect compiler settings"
    compute_compiler-->>yagi_init: "Compiler configuration"
    yagi_init->>GhidraDecompiler: "build(compiler, logger, factories)"
    GhidraDecompiler-->>yagi_init: "Decompiler instance"
    yagi_init->>Plugin: "new Plugin(decompiler)"
    Plugin-->>IDA: "plugmod_t instance"
```

The initialization process is managed by the `yagi_init()` function, which serves as the primary entry point called by IDA Pro's plugin system.

**Sources:** [yagi/src/yagi.cc:119-159]()

## Compiler Detection

The `compute_compiler()` function analyzes the current IDA database to determine the target architecture, compiler, and execution environment. This information is critical for selecting the appropriate Ghidra language specification and decompilation settings.

### Architecture Detection Logic

```mermaid
flowchart TD
    compute_compiler["compute_compiler()"] --> get_processor_id["processor_id()"]
    get_processor_id --> switch_arch["Switch on processor ID"]
    
    switch_arch --> plfm_386["PLFM_386<br/>(x86/x64)"]
    switch_arch --> plfm_arm["PLFM_ARM"]
    switch_arch --> plfm_mips["PLFM_MIPS"]
    switch_arch --> plfm_ppc["PLFM_PPC"]
    switch_arch --> plfm_sparc["PLFM_SPARC"]
    switch_arch --> plfm_avr["PLFM_AVR"]
    switch_arch --> plfm_6502["PLFM_6502"]
    switch_arch --> plfm_z80["PLFM_Z80"]
    switch_arch --> ebpf["0xeb7f (eBPF)"]
    
    plfm_386 --> compiler_check["Check compiler type"]
    compiler_check --> comp_ms["COMP_MS → X86_WINDOWS"]
    compiler_check --> comp_gnu["COMP_GNU → X86_GCC"]
    
    plfm_arm --> arm_lang["ARM Language"]
    plfm_mips --> mips_lang["MIPS Language"]
    plfm_ppc --> ppc_lang["PPC Language"]
    plfm_sparc --> sparc_lang["SPARC Language"]
    plfm_avr --> atmel_lang["ATMEL Language"]
    plfm_6502 --> p6502_lang["P6502 Language"]
    plfm_z80 --> z80_lang["Z80 Language"]
    ebpf --> ebpf_lang["eBPF Language"]
```

The detection process examines multiple attributes:

| Attribute | Detection Method | Possible Values |
|-----------|------------------|-----------------|
| **Architecture** | `processor_id()` | x86, ARM, MIPS, PPC, SPARC, AVR, 6502, Z80, eBPF |
| **Compiler** | `inf_get_cc(&info)` | MSVC, GCC (x86 only) |
| **Bitness** | `inf_is_64bit()`, `inf_is_32bit_exactly()`, `inf_is_16bit()` | 16-bit, 32-bit, 64-bit |
| **Endianness** | `inf_is_be()` | Big Endian, Little Endian |

**Sources:** [yagi/src/yagi.cc:47-114](), [yagi/src/yagi.cc:30-36]()

## Path Discovery

The initialization process must locate the Ghidra installation directory to access processor specifications and decompiler resources.

### Ghidra Path Resolution

```mermaid
flowchart TD
    init_start["yagi_init() starts"] --> create_path["Create path: PLG_SUBDIR/Ghidra"]
    create_path --> search_paths["get_ida_subdirs()"]
    search_paths --> check_empty["paths_list.empty()?"]
    
    check_empty -->|Yes| throw_error["throw UnableToFoundGhidraFolder()"]
    check_empty -->|No| get_first["paths_list.at(0)"]
    
    get_first --> extract_parent["ghidraPath.parent_path()"]
    extract_parent --> ghidra_init["ghidra::init(path)"]
    
    throw_error --> initialization_failed["Initialization Failed"]
    ghidra_init --> continue_init["Continue initialization"]
```

The path discovery mechanism searches through IDA's standard directory structure:

1. **Base Path Construction**: Creates `PLG_SUBDIR/Ghidra` path
2. **Directory Search**: Uses `get_ida_subdirs()` to find existing Ghidra directories
3. **Path Validation**: Ensures at least one valid path exists
4. **Parent Path Extraction**: Removes `/Ghidra` suffix to get base installation directory
5. **Ghidra Initialization**: Calls `ghidra::init()` with the discovered path

**Sources:** [yagi/src/yagi.cc:125-139]()

## Component Assembly

After successful path discovery and compiler detection, the initialization process assembles the core decompilation components.

### Component Creation Flow

```mermaid
graph TD
    subgraph "Factory Creation"
        create_logger["IdaLogger"]
        create_symbol_factory["IdaSymbolInfoFactory"]
        create_type_factory["IdaTypeInfoFactory"]
    end
    
    subgraph "Decompiler Building"
        compiler_id["Compiler ID"]
        ghidra_decompiler_build["GhidraDecompiler::build()"]
        decompiler_instance["Decompiler instance"]
    end
    
    subgraph "Plugin Assembly"
        plugin_constructor["Plugin constructor"]
        plugin_instance["Plugin instance"]
    end
    
    create_logger --> ghidra_decompiler_build
    create_symbol_factory --> ghidra_decompiler_build
    create_type_factory --> ghidra_decompiler_build
    compiler_id --> ghidra_decompiler_build
    
    ghidra_decompiler_build --> decompiler_instance
    decompiler_instance --> plugin_constructor
    plugin_constructor --> plugin_instance
```

The component assembly process creates:

- **IdaLogger**: Logging interface for debug and error messages
- **IdaSymbolInfoFactory**: Factory for creating symbol information objects
- **IdaTypeInfoFactory**: Factory for creating type information objects
- **GhidraDecompiler**: Core decompilation engine configured with detected compiler settings
- **Plugin**: Main plugin interface that handles IDA Pro integration

**Sources:** [yagi/src/yagi.cc:121](), [yagi/src/yagi.cc:143-151]()

## Plugin Registration

The final step registers the plugin with IDA Pro's plugin system through the `PLUGIN` structure.

### Plugin Structure Definition

```mermaid
graph LR
    subgraph "PLUGIN Structure"
        version["IDP_INTERFACE_VERSION"]
        flags["PLUGIN_MULTI"]
        init_func["yagi_init"]
        term_func["nullptr (term)"]
        run_func["nullptr (run)"]
        comment["Plugin metadata"]
        help["Help text"]
        wanted_name["yagi"]
        wanted_hotkey["F3"]
    end
    
    subgraph "IDA Integration"
        ida_plugin_system["IDA Plugin System"]
        plugin_loader["Plugin Loader"]
        hotkey_handler["Hotkey Handler"]
    end
    
    init_func --> ida_plugin_system
    wanted_hotkey --> hotkey_handler
    flags --> plugin_loader
```

The plugin registration includes these key components:

| Field | Value | Purpose |
|-------|-------|---------|
| **Interface Version** | `IDP_INTERFACE_VERSION` | Ensures compatibility with IDA SDK |
| **Plugin Flags** | `PLUGIN_MULTI` | Allows multiple instances |
| **Init Function** | `yagi_init` | Entry point for initialization |
| **Plugin Name** | `"yagi"` | Internal identifier |
| **Hotkey** | `"F3"` | Default activation key |
| **Comment** | `"Yet Another Ghidra Integration"` | User-visible description |

**Sources:** [yagi/src/yagi.cc:164-175]()

## Error Handling

The initialization process includes comprehensive error handling to manage various failure scenarios.

### Error Handling Flow

```mermaid
flowchart TD
    yagi_init_start["yagi_init() begins"] --> try_block["try block"]
    try_block --> path_search["Search Ghidra paths"]
    try_block --> ghidra_init_call["ghidra::init()"]
    try_block --> compiler_detect["compute_compiler()"]
    try_block --> decompiler_build["GhidraDecompiler::build()"]
    
    path_search -->|Fail| throw_path_error["UnableToFoundGhidraFolder"]
    compiler_detect -->|Fail| throw_compiler_error["UnknownCompiler"]
    decompiler_build -->|Fail| return_optional_empty["Return empty optional"]
    
    throw_path_error --> catch_block["catch (yagi::Error& e)"]
    throw_compiler_error --> catch_block
    
    catch_block --> log_error["logger->error(e.what())"]
    log_error --> return_nullptr["return nullptr"]
    
    decompiler_build -->|Success| check_optional["decompiler.has_value()"]
    check_optional -->|True| create_plugin["new Plugin(decompiler)"]
    check_optional -->|False| return_nullptr
    
    create_plugin --> return_plugin["return Plugin instance"]
    return_optional_empty --> return_nullptr
```

The error handling mechanism addresses:

- **Path Discovery Failures**: When Ghidra installation cannot be found
- **Unknown Architecture**: When the processor type is not supported
- **Decompiler Build Failures**: When the Ghidra decompiler cannot be initialized
- **Exception Propagation**: All exceptions are caught and logged appropriately

**Sources:** [yagi/src/yagi.cc:154-158](), [yagi/src/yagi.cc:91-93](), [yagi/src/yagi.cc:134]()

---

# Page: Decompilation Process

# Decompilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/ghidradecompiler.cc](yagi/src/ghidradecompiler.cc)
- [yagi/src/yagiarchitecture.cc](yagi/src/yagiarchitecture.cc)

</details>



This document explains the step-by-step process by which Yagi analyzes binary functions and converts them into readable C code. It covers the core decompilation pipeline from function discovery through symbol extraction to C code generation.

For information about plugin initialization and compiler detection, see [Plugin Initialization](#3.1). For details about the action system that enhances decompilation, see [Action System](#6).

## Overview

The decompilation process is orchestrated by the `GhidraDecompiler` class and executed through the `YagiArchitecture` framework. The process transforms binary functions into structured C code through multiple analysis phases, symbol resolution, and code generation.

### Decompilation Pipeline

```mermaid
flowchart TD
    A["decompile(funcAddress)"] --> B["find_function(address)"]
    B --> C["Clear scope and types"]
    C --> D["findFunction in global scope"]
    D --> E["clearAnalysis(func)"]
    E --> F["performActions(func)"]
    F --> G["Extract symbols"]
    G --> H["Generate C code"]
    H --> I["Return Result"]
    
    F --> F1["Init Actions"]
    F --> F2["Core Ghidra Actions"]
    F --> F3["Architecture Actions"]
    F --> F4["Retype Actions"]
    F --> F5["Rename Actions"]
    
    G --> G1["findVarSymbols()"]
    G --> G2["findFunctionSymbols()"]
    G --> G3["findConstantSymbols()"]
```

Sources: [yagi/src/ghidradecompiler.cc:150-219](), [yagi/src/yagiarchitecture.cc:104-136]()

## Function Discovery and Preparation

The decompilation process begins when `GhidraDecompiler::decompile()` receives a function address. The system first locates the function symbol and prepares the analysis environment.

### Function Location Process

```mermaid
sequenceDiagram
    participant D as "GhidraDecompiler"
    participant SDB as "SymbolDatabase"
    participant S as "YagiScope"
    participant TM as "TypeManager"
    
    D->>SDB: "find_function(funcAddress)"
    SDB-->>D: "Optional<SymbolInfo>"
    
    alt Function found
        D->>S: "getGlobalScope()"
        D->>S: "clear()"
        D->>TM: "clearNoncore()"
        D->>S: "findFunction(Address)"
        S-->>D: "Funcdata pointer"
    else Function not found
        D-->>D: "Return nullopt"
    end
```

The system performs several preparation steps:
- **Symbol Resolution**: Uses `m_architecture->getSymbolDatabase().find_function(funcAddress)` to locate the function symbol
- **Scope Clearing**: Calls `scope->clear()` to reset the global scope for fresh analysis  
- **Type Cleanup**: Invokes `m_architecture->types->clearNoncore()` to remove non-core type definitions
- **Function Retrieval**: Locates the `Funcdata` object using `scope->findFunction()`

Sources: [yagi/src/ghidradecompiler.cc:154-174]()

## Action Execution Phases

The core decompilation logic is handled by `YagiArchitecture::performActions()`, which executes multiple phases of analysis actions in a specific sequence.

### Action Phase Sequence

| Phase | Actions | Purpose |
|-------|---------|---------|
| **Initialization** | `m_initAction` | Architecture-specific setup (e.g., eBPF syscalls) |
| **Core Analysis** | Ghidra's standard actions | Control flow analysis, P-code generation |
| **Architecture-Specific** | `m_archSpecific` | Platform optimizations (e.g., MIPS T9, CFG) |
| **Type Resolution** | `m_retypeAction` | Load local scope type information |
| **Core Completion** | Resume Ghidra actions | Complete standard decompilation |
| **Variable Renaming** | `m_renameAction` | Synchronize with IDA variable names |

The action execution uses strategic breakpoints:

```mermaid
flowchart LR
    A["Reset all actions"] --> B["Init actions"]
    B --> C["Core actions (to constbase)"]
    C --> D["Architecture actions"]
    D --> E["Retype actions"] 
    E --> F["Resume core actions"]
    F --> G["Rename actions"]
    
    C -.->|"setBreakPoint"| BP["break_start at constbase"]
    BP -.->|"clearBreakPoints"| F
```

Sources: [yagi/src/yagiarchitecture.cc:104-136](), [yagi/src/yagiarchitecture.cc:86-101]()

### Action Types

The architecture initializes several action categories:

- **Rename Actions**: `ActionSyncStackVar`, `ActionRenameVar` for different address spaces (register, stack, unique, const)
- **Retype Actions**: `ActionLoadLocalScope` for each address space to load type information
- **Architecture Actions**: Added via `addArchAction()` for processor-specific optimizations
- **Init Actions**: Added via `addInitAction()` for early setup requirements

Sources: [yagi/src/yagiarchitecture.cc:88-101](), [yagi/src/yagiarchitecture.cc:139-148]()

## Symbol Extraction

After decompilation actions complete, the system extracts three categories of symbols from the analyzed function to provide context for the generated C code.

### Symbol Extraction Process

```mermaid
graph TB
    subgraph "Symbol Extraction"
        A["Funcdata analysis complete"] --> B["findVarSymbols()"]
        A --> C["findFunctionSymbols()"]  
        A --> D["findConstantSymbols()"]
    end
    
    subgraph "Variable Symbols"
        B --> B1["Iterate data.beginDef()"]
        B1 --> B2["Check varnode->getHigh()"]
        B2 --> B3["Extract symbol name"]
        B3 --> B4["Create MemoryLocation"]
        B4 --> B5["Add PC addresses"]
    end
    
    subgraph "Function Symbols"
        C --> C1["Add current function"]
        C1 --> C2["Iterate data.numCalls()"]
        C2 --> C3["Extract call targets"]
        C3 --> C4["Handle import prefixes"]
    end
    
    subgraph "Constant Symbols"  
        D --> D1["Iterate operations"]
        D1 --> D2["Check input varnodes"]
        D2 --> D3["Identify constants"]
        D3 --> D4["Track PC locations"]
    end
```

### Variable Symbol Extraction

The `findVarSymbols()` method processes variable definitions:

- **High-Level Variables**: Extracts symbols from `varnode->getHigh()->getSymbol()`
- **Name Representatives**: Gets memory locations from `getNameRepresentative()->getAddr()`
- **Definition Tracking**: Records PC addresses where variables are defined or used
- **Memory Location**: Creates `MemoryLocation` objects with space name, offset, and size

Sources: [yagi/src/ghidradecompiler.cc:23-85]()

### Function Symbol Extraction

The `findFunctionSymbols()` method handles function references:

- **Current Function**: Adds the decompiled function itself to the symbol table
- **Call Targets**: Iterates through `data.numCalls()` to find function calls  
- **Import Handling**: Strips `SymbolInfo::IMPORT_PREFIX` from imported function names
- **Address Resolution**: Uses `call->getEntryAddress()` for function locations

Sources: [yagi/src/ghidradecompiler.cc:88-122]()

## C Code Generation

The final phase generates readable C code using Ghidra's printing system configured for Yagi's specific requirements.

### Code Generation Configuration

The system configures the print engine with:
- **Language**: Set to "yagi-c-language" via `setPrintLanguage()`
- **Indentation**: Uses 3-space increments via `setIndentIncrement(3)`  
- **Output Stream**: Directs output to a `stringstream` for capture
- **Function Documentation**: Calls `print->docFunction(func)` to generate C code

### Result Assembly

The decompilation process concludes by creating a `Decompiler::Result` containing:

| Component | Source | Description |
|-----------|--------|-------------|
| **Function Name** | `funcSym->getSymbol().getName()` | Original function identifier |
| **Address** | `funcSym->getSymbol().getAddress()` | Function entry point |
| **C Code** | `stringstream.str()` | Generated C source code |
| **Symbols** | Combined symbol maps | Variable, function, and constant symbols |

Sources: [yagi/src/ghidradecompiler.cc:185-201]()

## Error Handling

The decompilation process includes comprehensive error handling for various failure scenarios:

```mermaid
flowchart TD
    A["decompile() starts"] --> B["Function lookup"]
    B --> C{Function found?}
    C -->|No| D["Log info message"]
    D --> E["Return nullopt"]
    
    C -->|Yes| F["Decompilation process"]
    F --> G{Exception thrown?}
    
    G -->|LowlevelError| H["Log error.explain"]
    G -->|Error| I["Log error.what()"]
    G -->|std::exception| J["Log e.what()"]
    
    H --> E
    I --> E  
    J --> E
    
    G -->|Success| K["Return Result"]
```

The error handling catches three exception types:
- **LowlevelError**: Ghidra-specific low-level errors with `explain` field
- **Error**: General Ghidra errors with `what()` method
- **std::exception**: Standard C++ exceptions

All errors are logged through the architecture's logger and result in returning `std::nullopt` to indicate decompilation failure.

Sources: [yagi/src/ghidradecompiler.cc:204-218]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/idasymbol.hh](yagi/include/idasymbol.hh)
- [yagi/src/idasymbol.cc](yagi/src/idasymbol.cc)
- [yagi/src/plugin.cc](yagi/src/plugin.cc)

</details>



This document covers how Yagi integrates with IDA Pro's APIs, database, and user interface to provide seamless decompilation functionality. It details the plugin architecture, custom viewer implementation, symbol extraction mechanisms, and interactive features that bridge IDA Pro's reverse engineering environment with Ghidra's decompilation engine.

For information about the core decompilation process itself, see [Core Decompilation Engine](#3). For details about the action system that enhances decompilation, see [Action System](#6).

## Plugin Architecture and Entry Points

Yagi implements a standard IDA Pro plugin through the `Plugin` class, which serves as the main interface between IDA Pro and the Ghidra decompiler. The plugin follows IDA's plugin architecture with initialization and execution entry points.

```mermaid
graph TB
    subgraph "IDA Pro Plugin System"
        IDAENTRY["IDA Plugin Entry"]
        PLUGINLIST["get_plugins()"]
        RUNPLUGIN["run_plugin()"]
    end
    
    subgraph "Yagi Plugin Implementation"
        PLUGIN["Plugin class"]
        PLUGINRUN["Plugin::run()"]
        DECOMPILER["std::unique_ptr<Decompiler>"]
        VIEWER["view() method"]
    end
    
    subgraph "IDA APIs Used"
        SCREENEA["get_screen_ea()"]
        CUSTOMVIEWER["create_custom_viewer()"]
        CODEVIEWER["create_code_viewer()"]
        DISPLAYWIDGET["display_widget()"]
    end
    
    IDAENTRY --> PLUGINLIST
    PLUGINLIST --> RUNPLUGIN
    RUNPLUGIN --> PLUGIN
    PLUGIN --> PLUGINRUN
    PLUGINRUN --> DECOMPILER
    PLUGINRUN --> VIEWER
    VIEWER --> CUSTOMVIEWER
    VIEWER --> CODEVIEWER
    VIEWER --> DISPLAYWIDGET
    PLUGINRUN --> SCREENEA
```

The `Plugin` class constructor accepts a `std::unique_ptr<Decompiler>` and stores it as a member variable. The main execution occurs in `Plugin::run()`, which retrieves the current screen address using `get_screen_ea()` and initiates decompilation.

Sources: [yagi/src/plugin.cc:326-342]()

## User Interface Integration

Yagi creates custom viewers within IDA Pro to display decompiled C code with full interactivity. The integration uses IDA's custom viewer API to provide syntax highlighting, keyboard shortcuts, and mouse interaction.

```mermaid
graph TB
    subgraph "Custom Viewer Creation"
        STRVEC["strvec_t* sv"]
        SIMPLELINE["simpleline_t objects"]
        PLACE1["simpleline_place_t s1"]
        PLACE2["simpleline_place_t s2"]
    end
    
    subgraph "Viewer Setup"
        CREATEVIEWER["create_custom_viewer()"]
        CODECREATE["create_code_viewer()"]
        SETSOURCE["set_code_viewer_is_source()"]
        DISPLAYWIDGET["display_widget()"]
    end
    
    subgraph "Event Handlers"
        VIEWHANDLERS["_ViewHandlers"]
        KEYBOARDCB["_KeyboardCallback"]
        DOUBLECLICKCB["_DoubleClickCallback"]
        CLOSECB["_Close"]
    end
    
    subgraph "User Data"
        DECOMPRESULT["Decompiler::Result*"]
        SYMBOLADDR["symbolAddress map"]
    end
    
    STRVEC --> CREATEVIEWER
    SIMPLELINE --> STRVEC
    PLACE1 --> CREATEVIEWER
    PLACE2 --> CREATEVIEWER
    CREATEVIEWER --> CODECREATE
    CODECREATE --> SETSOURCE
    SETSOURCE --> DISPLAYWIDGET
    
    VIEWHANDLERS --> CREATEVIEWER
    KEYBOARDCB --> VIEWHANDLERS
    DOUBLECLICKCB --> VIEWHANDLERS
    CLOSECB --> VIEWHANDLERS
    
    DECOMPRESULT --> CREATEVIEWER
    SYMBOLADDR --> DECOMPRESULT
```

The viewer creation process involves parsing the decompiled C code into individual lines, creating `simpleline_t` objects, and configuring custom event handlers. The `_ViewHandlers` structure defines callback functions for keyboard input, double-click events, and cleanup.

Sources: [yagi/src/plugin.cc:345-367](), [yagi/src/plugin.cc:313-323]()

## Symbol and Data Extraction from IDA

The `IdaSymbolInfoFactory` and `IdaSymbolInfo` classes provide the interface for extracting symbol information from IDA Pro's database. This system converts IDA's internal symbol representation into Yagi's unified symbol model.

```mermaid
graph TB
    subgraph "IDA Symbol APIs"
        GETNAME["get_name()"]
        GETFUNC["get_func()"]
        GETSHORTNAME["get_short_name()"]
        GETSEG["getseg()"]
        ENUMIMPORT["enum_import_names()"]
    end
    
    subgraph "Yagi Symbol Classes"
        IDASYMBOL["IdaSymbolInfo"]
        IDAFUNCSYMBOL["IdaFunctionSymbolInfo"]
        IDASYMBOLFACTORY["IdaSymbolInfoFactory"]
    end
    
    subgraph "Symbol Properties"
        ISFUNCTION["isFunction()"]
        ISIMPORT["isImport()"]
        ISLABEL["isLabel()"]
        ISREADONLY["isReadOnly()"]
        GETFUNCSIZE["getFunctionSize()"]
    end
    
    subgraph "Stack Frame Integration"
        GETFRAME["get_frame()"]
        FRAMEMEMBERS["frame->members"]
        FINDSTACKVAR["findStackVar()"]
    end
    
    GETNAME --> IDASYMBOLFACTORY
    GETFUNC --> IDASYMBOLFACTORY
    GETSHORTNAME --> IDASYMBOLFACTORY
    IDASYMBOLFACTORY --> IDASYMBOL
    IDASYMBOLFACTORY --> IDAFUNCSYMBOL
    
    IDASYMBOL --> ISFUNCTION
    IDASYMBOL --> ISIMPORT
    IDASYMBOL --> ISLABEL
    IDASYMBOL --> ISREADONLY
    IDASYMBOL --> GETFUNCSIZE
    
    GETSEG --> ISREADONLY
    ENUMIMPORT --> ISIMPORT
    
    GETFRAME --> FINDSTACKVAR
    FRAMEMEMBERS --> FINDSTACKVAR
    IDAFUNCSYMBOL --> FINDSTACKVAR
```

The symbol extraction process involves querying IDA's APIs for names, function boundaries, import tables, and segment information. The `IdaSymbolInfo` class provides methods to determine symbol characteristics such as whether it's a function, import, label, or read-only data.

Sources: [yagi/src/idasymbol.cc:15-40](), [yagi/src/idasymbol.cc:48-128](), [yagi/include/idasymbol.hh:11-72]()

## Interactive Features and Callbacks

Yagi provides rich keyboard shortcuts and mouse interactions within the decompiled code viewer. These features allow users to navigate, rename symbols, change types, and perform cross-references directly from the decompiled output.

### Keyboard Shortcuts

| Key | Function | Target | Action |
|-----|----------|--------|---------|
| `X` | Cross-references | RAM symbols | Opens `open_xrefs_window()` |
| `N` | Rename | RAM/Local symbols | Prompts for new name via `ask_str()` |
| `Y` | Retype | RAM/Local symbols | Prompts for type declaration |
| `C` | Clear type | Local symbols | Removes custom type information |

```mermaid
graph TB
    subgraph "Keyword Detection"
        COMPUTEKEYWORD["_ComputeKeyword()"]
        GETCURSORPOS["get_custom_viewer_place()"]
        GETCURLINE["get_custom_viewer_curline()"]
        COLORPARSING["COLOR_ON/COLOR_OFF parsing"]
    end
    
    subgraph "Symbol Resolution"
        SYMBOLADDR["code->symbolAddress map"]
        MEMORYLOC["MemoryLocation struct"]
        SPACENAME["spaceName field"]
        OFFSET["offset field"]
    end
    
    subgraph "IDA API Calls"
        OPENXREFS["open_xrefs_window()"]
        ASKSTR["ask_str()"]
        SETNAME["set_name()"]
        PARSEDECL["parse_decl()"]
        SETTINFO["set_tinfo()"]
        OPENFRAME["open_frame_window()"]
    end
    
    subgraph "Data Persistence"
        SAVENAME["saveName()"]
        SAVETYPE["saveType()"]
        CLEARTYPE["clearType()"]
        RUNYAGI["_RunYagi()"]
    end
    
    COMPUTEKEYWORD --> GETCURSORPOS
    COMPUTEKEYWORD --> GETCURLINE
    COMPUTEKEYWORD --> COLORPARSING
    
    COMPUTEKEYWORD --> SYMBOLADDR
    SYMBOLADDR --> MEMORYLOC
    MEMORYLOC --> SPACENAME
    MEMORYLOC --> OFFSET
    
    SPACENAME --> OPENXREFS
    SPACENAME --> ASKSTR
    ASKSTR --> SETNAME
    ASKSTR --> PARSEDECL
    PARSEDECL --> SETTINFO
    SPACENAME --> OPENFRAME
    
    SETNAME --> SAVENAME
    SETTINFO --> SAVETYPE
    SAVENAME --> RUNYAGI
    SAVETYPE --> RUNYAGI
    CLEARTYPE --> RUNYAGI
```

The keyboard callback system parses the current cursor position to extract the symbol under the cursor, accounting for IDA's color coding markup. Based on the symbol's memory space (`ram`, `stack`, `const`), different actions are performed.

Sources: [yagi/src/plugin.cc:148-264](), [yagi/src/plugin.cc:94-145]()

### Double-Click Navigation

Double-clicking on symbols provides context-sensitive navigation:

- **RAM symbols**: Jump to address using `jumpto()`
- **Stack variables**: Open stack frame window with `open_frame_window()`
- **Const variables**: Navigate to frame offset

The double-click handler performs address size conversions for 32-bit addresses in 64-bit environments, handling sign extension for negative stack offsets.

Sources: [yagi/src/plugin.cc:274-310]()

## Data Persistence

Yagi uses IDA Pro's `netnode` system to persist custom symbol names and type information across analysis sessions. This allows users to maintain their custom annotations and type assignments.

```mermaid
graph TB
    subgraph "Netnode Key Format"
        FUNCADDR["Function address"]
        NODETYPE["Node type (yagireg/yagitype)"]
        SPACENAME["Memory space name"]
        PCADDR["PC address"]
        KEYFORMAT["$<func>.yagi<type>.<space>.<pc>"]
    end
    
    subgraph "Storage Operations"
        SAVENAME["saveName()"]
        SAVETYPE["saveType()"]
        FINDNAME["findName()"]
        FINDTYPE["findType()"]
        CLEARTYPE["clearType()"]
    end
    
    subgraph "Data Format"
        NAMEVALUE["name|offset"]
        TYPEVALUE["typename|offset"]
        NETNODE["netnode object"]
        VALSTR["valstr() retrieval"]
    end
    
    FUNCADDR --> KEYFORMAT
    NODETYPE --> KEYFORMAT
    SPACENAME --> KEYFORMAT
    PCADDR --> KEYFORMAT
    
    KEYFORMAT --> NETNODE
    NETNODE --> SAVENAME
    NETNODE --> SAVETYPE
    NETNODE --> FINDNAME
    NETNODE --> FINDTYPE
    NETNODE --> CLEARTYPE
    
    NAMEVALUE --> SAVENAME
    TYPEVALUE --> SAVETYPE
    VALSTR --> FINDNAME
    VALSTR --> FINDTYPE
```

The netnode keys follow a structured format that includes the function address, node type (`yagireg` for names, `yagitype` for types), memory space name, and program counter address. Values are stored as pipe-separated strings containing the name/type and offset information.

Sources: [yagi/src/idasymbol.cc:187-298](), [yagi/include/idasymbol.hh:110-159]()

## Integration with IDA Database

The integration extends beyond basic symbol extraction to include comprehensive database queries for imports, segments, cross-references, and frame analysis.

### Import Detection

```mermaid
graph TB
    subgraph "Import Analysis"
        GETIMPORTQTY["get_import_module_qty()"]
        ENUMIMPORTNAMES["enum_import_names()"]
        IMPORTPREFIX["IMPORT_PREFIX checking"]
        IMPORTCALLBACK["Import enumeration callback"]
    end
    
    subgraph "Symbol Classification"
        ISIMPORT["isImport() method"]
        SYMBOLNAME["Symbol name analysis"]
        NAMESTRIPPING["Prefix stripping"]
        MODULECHECK["Module enumeration"]
    end
    
    GETIMPORTQTY --> ENUMIMPORTNAMES
    ENUMIMPORTNAMES --> IMPORTCALLBACK
    IMPORTCALLBACK --> ISIMPORT
    SYMBOLNAME --> IMPORTPREFIX
    IMPORTPREFIX --> NAMESTRIPPING
    NAMESTRIPPING --> MODULECHECK
    MODULECHECK --> ISIMPORT
```

### Cross-Reference Integration

The system integrates with IDA's cross-reference engine to provide navigation capabilities directly from decompiled code. This includes both code and data references.

Sources: [yagi/src/idasymbol.cc:55-81](), [yagi/src/idasymbol.cc:84-98](), [yagi/src/plugin.cc:174-180]()

---

# Page: User Interface and Interaction

# User Interface and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/plugin.cc](yagi/src/plugin.cc)

</details>



This document covers how Yagi integrates with IDA Pro's user interface to provide interactive decompiled code viewing and editing capabilities. It details the custom viewer system, keyboard shortcuts, symbol navigation, and widget management that enables seamless interaction between users and the decompiler output.

For information about the underlying decompilation process, see [3.2](#3.2). For details about data exchange between IDA and the decompiler, see [4.2](#4.2).

## Custom Viewer System

Yagi creates custom code viewers within IDA Pro to display decompiled C code with syntax highlighting and interactive features. The viewer system is built around IDA's custom viewer API and provides specialized handlers for user interactions.

```mermaid
graph TD
    subgraph "User Interaction Flow"
        UserAction["User Action"] --> PluginRun["Plugin::run()"]
        PluginRun --> DecompilerCall["decompiler->decompile()"]
        DecompilerCall --> ViewCreation["Plugin::view()"]
    end
    
    subgraph "Custom Viewer Creation"
        ViewCreation --> CreateSV["Create strvec_t"]
        CreateSV --> ParseCode["Parse C code lines"]
        ParseCode --> CreateViewer["create_custom_viewer()"]
        CreateViewer --> CreateCodeViewer["create_code_viewer()"]
        CreateCodeViewer --> DisplayWidget["display_widget()"]
    end
    
    subgraph "Event Handlers"
        CreateViewer --> ViewHandlers["_ViewHandlers"]
        ViewHandlers --> KeyboardCB["_KeyboardCallback"]
        ViewHandlers --> DoubleClickCB["_DoubleClickCallback"]  
        ViewHandlers --> CloseCB["_Close"]
    end
    
    subgraph "User Interactions"
        KeyboardCB --> XRefAction["'X' - Cross References"]
        KeyboardCB --> RenameAction["'N' - Rename Symbol"]
        KeyboardCB --> RetypeAction["'Y' - Retype Symbol"]
        KeyboardCB --> ClearAction["'C' - Clear Type"]
        DoubleClickCB --> JumpAction["Jump to Definition"]
    end
```

The `Plugin::view()` method creates the primary interface for displaying decompiled code:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `strvec_t` | Line-by-line code storage | Parses C code into individual lines for display |
| `simpleline_place_t` | Cursor positioning | Manages viewer navigation and cursor placement |
| `custom_viewer_handlers_t` | Event handling | Routes keyboard and mouse events to appropriate handlers |
| `create_code_viewer()` | Source code display | Enables syntax highlighting and code-specific features |

**Sources:** [yagi/src/plugin.cc:345-367]()

## Keyboard Shortcuts and Interactions

Yagi provides several keyboard shortcuts that operate on symbols under the cursor. The `_KeyboardCallback` function processes these interactions by first identifying the symbol at the current cursor position, then performing the requested operation.

### Symbol Detection System

```mermaid
graph TD
    subgraph "Cursor Position Analysis"
        GetCursor["get_custom_viewer_curline()"] --> ParseColors["Parse COLOR_ON/COLOR_OFF"]
        ParseColors --> ExtractKeyword["Extract symbol name"]
        ExtractKeyword --> ValidateSymbol["Validate in symbolAddress map"]
    end
    
    subgraph "Address Resolution"
        ValidateSymbol --> CheckSpaceName["Check spaceName"]
        CheckSpaceName --> RAMSpace["RAM space"]
        CheckSpaceName --> StackSpace["Stack space"]  
        CheckSpaceName --> ConstSpace["Const space"]
    end
    
    subgraph "Action Dispatch"
        RAMSpace --> GlobalActions["Global symbol actions"]
        StackSpace --> LocalActions["Local variable actions"]
        ConstSpace --> LocalActions
        GlobalActions --> ExecuteAction["Execute keyboard action"]
        LocalActions --> ExecuteAction
    end
```

The `_ComputeKeyword()` function handles the complex task of extracting symbol names from color-coded text:

**Sources:** [yagi/src/plugin.cc:94-145](), [yagi/src/plugin.cc:148-264]()

### Available Keyboard Commands

| Key | Command | Scope | Action |
|-----|---------|-------|--------|
| `X` | Cross References | RAM symbols | Opens IDA's cross-reference window using `open_xrefs_window()` |
| `N` | Rename Symbol | All symbols | Prompts for new name, updates symbol table |
| `Y` | Retype Symbol | All symbols | Prompts for type declaration, parses and applies type |
| `C` | Clear Type | Local symbols | Removes type information from symbol |

The keyboard handler distinguishes between different address spaces to provide appropriate functionality:

- **RAM space symbols**: Global variables and functions that exist in the program's memory space
- **Stack space symbols**: Local variables and function parameters stored on the stack
- **Const space symbols**: Constant values and immediate operands

**Sources:** [yagi/src/plugin.cc:172-261]()

## Navigation and Symbol Interaction

Double-click navigation provides quick access to symbol definitions and related IDA views. The `_DoubleClickCallback` function handles different navigation scenarios based on the symbol's address space.

```mermaid
graph TD
    subgraph "Double-Click Navigation"
        DoubleClick["Double-click event"] --> ComputeKeyword["_ComputeKeyword()"]
        ComputeKeyword --> LookupSymbol["Find in symbolAddress map"]
        LookupSymbol --> CheckSpace["Check address space"]
    end
    
    subgraph "Navigation Actions"
        CheckSpace --> RAMNav["RAM: jumpto()"]
        CheckSpace --> StackNav["Stack: open_frame_window()"]
        CheckSpace --> ConstNav["Const: open_frame_window()"]
    end
    
    subgraph "Address Space Handling"
        StackNav --> OffsetCalc["Calculate frame offset"]
        OffsetCalc --> Handle32Bit["Handle 32-bit sign extension"]
        Handle32Bit --> OpenFrame["Open stack frame viewer"]
    end
```

### Navigation Behavior by Address Space

| Address Space | Navigation Target | Implementation |
|---------------|-------------------|----------------|
| `ram` | Symbol location in disassembly | `jumpto(addr->second.offset)` |
| `stack` | Stack frame viewer | `open_frame_window()` with calculated offset |
| `const` | Stack frame viewer | Same as stack space handling |

The stack navigation includes special handling for 32-bit address sign extension in 64-bit environments:

**Sources:** [yagi/src/plugin.cc:274-310]()

## Widget Lifecycle Management

Yagi manages custom viewer widgets throughout their lifecycle, ensuring proper cleanup and preventing conflicts with existing viewers.

```mermaid
graph TD
    subgraph "Widget Creation"
        CheckExisting["find_widget(name)"] --> CloseOld["close_widget() if exists"]
        CloseOld --> CreateNew["create_custom_viewer()"]
        CreateNew --> AttachHandlers["Attach _ViewHandlers"]
        AttachHandlers --> CreateCodeView["create_code_viewer()"]
        CreateCodeView --> SetSourceMode["set_code_viewer_is_source()"]
        SetSourceMode --> DisplayTab["display_widget(WOPN_DP_TAB)"]
    end
    
    subgraph "Event Handler Registration"
        ViewHandlers["_ViewHandlers structure"]
        ViewHandlers --> KeyboardHandler["_KeyboardCallback"]
        ViewHandlers --> DoubleClickHandler["_DoubleClickCallback"]
        ViewHandlers --> CloseHandler["_Close"]
    end
    
    subgraph "Memory Management"
        CloseHandler --> DeleteResult["delete Decompiler::Result"]
        DeleteResult --> CleanupComplete["Widget cleanup complete"]
    end
```

The widget system ensures that:
- Only one viewer exists per function (existing viewers are closed before creating new ones)
- Decompiler results are properly cleaned up when viewers are closed
- Source code highlighting is enabled for better readability
- Viewers are displayed in tabbed format within IDA's interface

**Sources:** [yagi/src/plugin.cc:356-367](), [yagi/src/plugin.cc:267-271](), [yagi/src/plugin.cc:313-323]()

## Integration with IDA Pro APIs

Yagi leverages several IDA Pro APIs to provide seamless integration with the existing user interface:

| API Category | Functions Used | Purpose |
|--------------|----------------|---------|
| Widget Management | `find_widget()`, `close_widget()`, `create_custom_viewer()` | Viewer lifecycle |
| Code Display | `create_code_viewer()`, `set_code_viewer_is_source()` | Syntax highlighting |
| User Input | `ask_str()`, `parse_decl()` | Interactive dialogs |
| Navigation | `jumpto()`, `open_xrefs_window()`, `open_frame_window()` | Symbol navigation |
| Symbol Management | `set_name()`, `set_tinfo()` | Symbol modification |

The integration provides a native IDA Pro experience while adding advanced decompilation capabilities through the Ghidra engine.

**Sources:** [yagi/src/plugin.cc:178-261]()

---

# Page: Data Exchange with IDA

# Data Exchange with IDA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/x86_payload_16bits_test.cc](tests/x86_payload_16bits_test.cc)
- [yagi/include/exception.hh](yagi/include/exception.hh)
- [yagi/src/exception.cc](yagi/src/exception.cc)
- [yagi/src/idasymbol.cc](yagi/src/idasymbol.cc)
- [yagi/src/idatype.cc](yagi/src/idatype.cc)

</details>



This document covers how Yagi exchanges symbol information, type data, and metadata between IDA Pro's database and the Ghidra decompilation engine. The focus is on the technical mechanisms for data retrieval, conversion, and storage rather than user interface aspects.

For information about custom viewers and user interaction mechanisms, see [User Interface and Interaction](#4.1). For details about the symbol resolution and type management systems that consume this data, see [Symbol Resolution](#5.1) and [Type System](#5.2).

## Symbol Information Exchange

Yagi retrieves symbol information from IDA Pro's database through the `IdaSymbolInfoFactory` class, which implements factory methods for creating symbol objects that bridge IDA's internal representation with Ghidra's requirements.

### Symbol Discovery and Creation

The primary entry point for symbol discovery is the `IdaSymbolInfoFactory::find()` method, which queries IDA's name database to locate symbols at specific addresses:

```mermaid
graph TD
    YagiArch["YagiArchitecture"] --> SymbolFactory["IdaSymbolInfoFactory"]
    SymbolFactory --> |"find(ea)"| IdaAPI["IDA SDK get_name()"]
    IdaAPI --> |"symbol found"| IdaSymbolInfo["IdaSymbolInfo"]
    IdaAPI --> |"no symbol"| NullOpt["std::nullopt"]
    
    SymbolFactory --> |"find_function(ea)"| IdaFuncAPI["IDA SDK get_func()"]
    IdaFuncAPI --> |"function found"| IdaFunctionSymbolInfo["IdaFunctionSymbolInfo"]
    IdaFuncAPI --> |"no function"| NullOpt
    
    IdaSymbolInfo --> |"symbol classification"| SymbolChecks["isFunction(), isImport(), isLabel(), isReadOnly()"]
    IdaFunctionSymbolInfo --> |"stack variable lookup"| StackVars["findStackVar()"]
    IdaFunctionSymbolInfo --> |"persistent storage"| NetNodes["saveName(), saveType()"]
```

Sources: [yagi/src/idasymbol.cc:15-23](), [yagi/src/idasymbol.cc:26-40]()

### Symbol Classification

The `IdaSymbolInfo` class provides methods to classify symbols based on IDA's internal data structures:

| Classification Method | IDA API Used | Purpose |
|---------------------|-------------|---------|
| `isFunction()` | `get_func()` | Determines if symbol represents a function entry point |
| `isImport()` | `enum_import_names()` | Identifies imported function symbols |
| `isLabel()` | `xrefblk_t` cross-references | Detects code labels based on jump references |
| `isReadOnly()` | Segment permissions | Determines if symbol points to read-only memory |

Sources: [yagi/src/idasymbol.cc:48-52](), [yagi/src/idasymbol.cc:55-81](), [yagi/src/idasymbol.cc:84-98](), [yagi/src/idasymbol.cc:101-115]()

### Function Symbol Operations

Function symbols require additional metadata for decompilation, handled by the `IdaFunctionSymbolInfo` class:

```mermaid
graph LR
    FuncSymbol["IdaFunctionSymbolInfo"] --> StackVarLookup["findStackVar()"]
    FuncSymbol --> NameStorage["saveName() / findName()"]
    FuncSymbol --> TypeStorage["saveType() / findType()"]
    
    StackVarLookup --> IdaFrame["IDA frame structure"]
    NameStorage --> NetNode1["netnode: funcaddr.yagireg.space.pc"]
    TypeStorage --> NetNode2["netnode: funcaddr.yagitype.space.pc"]
    
    IdaFrame --> FrameMembers["frame->members iteration"]
    NetNode1 --> NamePersist["name|offset storage"]
    NetNode2 --> TypePersist["typename|offset storage"]
```

Sources: [yagi/src/idasymbol.cc:159-184](), [yagi/src/idasymbol.cc:214-231](), [yagi/src/idasymbol.cc:242-251]()

## Type Information Exchange

Type information flows from IDA Pro to Ghidra through the `IdaTypeInfoFactory` and related type wrapper classes. The system supports function types, structures, pointers, and arrays.

### Type Factory Operations

The `IdaTypeInfoFactory` provides multiple methods for type construction:

```mermaid
graph TD
    TypeFactory["IdaTypeInfoFactory"] --> BuildByName["build(name)"]
    TypeFactory --> BuildByAddr["build(ea)"]
    TypeFactory --> BuildByTinfo["build(tinfo_t)"]
    TypeFactory --> BuildDecl["build_decl(declaration)"]
    
    BuildByName --> |"get_named_type()"| IdaTypeDB["IDA Type Database"]
    BuildByAddr --> |"get_tinfo() / guess_tinfo()"| IdaAddrType["Address-based Type"]
    BuildByTinfo --> |"direct construction"| IdaTypeInfo["IdaTypeInfo"]
    BuildDecl --> |"parse_decl()"| ParsedType["Parsed Type Declaration"]
    
    IdaTypeInfo --> TypeWrappers["Type-specific wrappers"]
    TypeWrappers --> IdaFuncInfo["IdaFuncInfo"]
    TypeWrappers --> IdaStructInfo["IdaStructInfo"] 
    TypeWrappers --> IdaPtrInfo["IdaPtrInfo"]
    TypeWrappers --> IdaArrayInfo["IdaArrayInfo"]
```

Sources: [yagi/src/idatype.cc:318-328](), [yagi/src/idatype.cc:331-341](), [yagi/src/idatype.cc:344-347](), [yagi/src/idatype.cc:350-363]()

### Type Conversion System

Each type wrapper class handles specific IDA type categories:

| Wrapper Class | IDA Type Check | Key Methods | Data Extracted |
|--------------|----------------|-------------|----------------|
| `IdaFuncInfo` | `is_func()` | `getFuncPrototype()`, `getCallingConv()` | Function signature, calling convention |
| `IdaStructInfo` | `is_struct()` | `getFields()` | Structure member layout and types |
| `IdaPtrInfo` | `is_ptr()` | `getPointedObject()` | Pointed-to type information |
| `IdaArrayInfo` | `is_array()` | `getPointedObject()`, `getSize()` | Element type and array dimensions |

Sources: [yagi/src/idatype.cc:25-46](), [yagi/src/idatype.cc:127-142](), [yagi/src/idatype.cc:164-167](), [yagi/src/idatype.cc:182-191]()

## Persistent Data Storage

Yagi uses IDA's netnode system to store decompilation-specific metadata that persists across IDA sessions. This data includes variable names and type information discovered during decompilation.

### Netnode Storage Schema

The storage system uses a hierarchical naming scheme for netnodes:

```
$ <function_address>.yagireg.<space>.<pc>    → variable_name|offset
$ <function_address>.yagitype.<space>.<pc>   → type_name|offset
```

```mermaid
graph TD
    MemoryLocation["MemoryLocation"] --> SaveName["saveName()"]
    MemoryLocation --> SaveType["saveType()"]
    
    SaveName --> NetNodeReg["netnode: funcaddr.yagireg.space.pc"]
    SaveType --> NetNodeType["netnode: funcaddr.yagitype.space.pc"]
    
    NetNodeReg --> |"store"| NameData["name|hex_offset"]
    NetNodeType --> |"store"| TypeData["typename|hex_offset"]
    
    DecompQuery["Decompilation Query"] --> FindName["findName()"]
    DecompQuery --> FindType["findType()"]
    
    FindName --> NetNodeReg
    FindType --> NetNodeType
    
    NetNodeReg --> |"retrieve"| ParsedName["name + offset"]
    NetNodeType --> ParsedType["TypeInfo + offset"]
```

Sources: [yagi/src/idasymbol.cc:214-231](), [yagi/src/idasymbol.cc:242-251](), [yagi/src/idasymbol.cc:274-298]()

### Data Persistence Operations

The `IdaFunctionSymbolInfo` class manages persistent storage operations:

| Operation | Method | Storage Format | Purpose |
|-----------|--------|----------------|---------|
| Save variable name | `saveName()` | `name\|offset_hex` | Store decompiler-generated variable names |
| Save type info | `saveType()` | `typename\|offset_hex` | Store inferred type information |
| Retrieve name | `findName()` | Parse stored string | Recover variable names for display |
| Retrieve type | `findType()` | Parse and build `TypeInfo` | Recover type information for analysis |
| Clear type | `clearType()` | Delete netnode entry | Remove outdated type associations |

Sources: [yagi/src/idasymbol.cc:223-231](), [yagi/src/idasymbol.cc:243-251](), [yagi/src/idasymbol.cc:187-211](), [yagi/src/idasymbol.cc:274-298](), [yagi/src/idasymbol.cc:265-271]()

## Error Handling

Data exchange operations can fail due to missing symbols, invalid types, or IDA API limitations. Yagi defines specific exception types for different failure modes:

```mermaid
graph TD
    DataExchange["Data Exchange Operations"] --> Exceptions["Exception Types"]
    
    Exceptions --> SymbolNotFunc["SymbolIsNotAFunction"]
    Exceptions --> UnknownType["UnknownTypeError"]
    Exceptions --> UnableToFind["UnableToFindFunction"]
    Exceptions --> UnableToFindType["UnableToFindType"]
    Exceptions --> UnknownCallConv["UnknownCallingConvention"]
    
    SymbolNotFunc --> |"getFunctionSize()"| FuncSizeError["Function size query on non-function"]
    UnknownType --> |"TypeInfoFactory"| TypeBuildError["Type construction failure"]
    UnableToFind --> |"find_function()"| FuncLookupError["Function not found at address"]
    UnableToFindType --> |"Type cache"| TypeCacheError["Type ID not in cache"]
    UnknownCallConv --> |"getCallingConv()"| CallConvError["Unsupported calling convention"]
```

Sources: [yagi/include/exception.hh:44-50](), [yagi/include/exception.hh:34-41](), [yagi/include/exception.hh:62-69](), [yagi/include/exception.hh:71-78](), [yagi/include/exception.hh:80-87]()

### Exception Context

Each exception type provides specific context about the failure:

| Exception Class | Trigger Condition | Context Information | Recovery Strategy |
|----------------|-------------------|-------------------|------------------|
| `SymbolIsNotAFunction` | Calling function methods on non-function symbol | Symbol name | Verify symbol type before function operations |
| `UnknownTypeError` | Type name not found in IDA database | Type name string | Check type availability or use fallback types |
| `UnableToFindFunction` | Function lookup fails at address | Address value | Verify function exists at target address |
| `UnknownCallingConvention` | Unsupported calling convention in function type | Function name | Use default calling convention |

Sources: [yagi/src/exception.cc:30-36](), [yagi/src/exception.cc:21-27](), [yagi/src/exception.cc:48-54](), [yagi/src/exception.cc:66-72]()

---

# Page: Type and Symbol Management

# Type and Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/symbolinfo.hh](yagi/include/symbolinfo.hh)
- [yagi/include/typeinfo.hh](yagi/include/typeinfo.hh)
- [yagi/src/scope.cc](yagi/src/scope.cc)
- [yagi/src/symbolinfo.cc](yagi/src/symbolinfo.cc)
- [yagi/src/typemanager.cc](yagi/src/typemanager.cc)

</details>



This document covers Yagi's sophisticated system for managing program types and symbols during decompilation. The type and symbol management system serves as a bridge between IDA Pro's database and Ghidra's internal representation, handling type conversion, symbol resolution, and scope management throughout the decompilation process.

For information about the broader decompilation workflow, see [Core Decompilation Engine](#3). For details about specific actions that operate on symbols and types, see [Action System](#6).

## Overview

The type and symbol management system consists of several key components that work together to provide seamless integration between IDA Pro's symbol database and Ghidra's decompiler:

- **TypeManager**: Converts type information from IDA's format to Ghidra's internal type system
- **YagiScope**: Manages symbol resolution and provides a unified interface for symbol lookup
- **Symbol and Type Info Factories**: Abstract interfaces for accessing symbol and type information from the underlying database
- **Memory Location Management**: Tracks variable names and types at specific memory locations during decompilation

```mermaid
graph TB
    subgraph "IDA Pro Database"
        IDASYM["IDA Symbol Database"]
        IDATYPE["IDA Type Database"]
        IDAFUNC["IDA Function Database"]
    end
    
    subgraph "Yagi Bridge Layer"
        SYMBFACT["SymbolInfoFactory"]
        TYPEFACT["TypeInfoFactory"]
        SYMBINFO["SymbolInfo"]
        TYPEINFO["TypeInfo"]
    end
    
    subgraph "Ghidra Integration"
        YAGISCOPE["YagiScope"]
        TYPEMGR["TypeManager"]
        PROXY["ScopeInternal m_proxy"]
        GHIDRATYPE["Ghidra Datatype"]
    end
    
    subgraph "Decompilation Process"
        FUNCDATA["Funcdata"]
        SYMBOL["Symbol"]
        VARNODE["Varnode"]
    end
    
    IDASYM --> SYMBFACT
    IDATYPE --> TYPEFACT
    IDAFUNC --> SYMBFACT
    
    SYMBFACT --> SYMBINFO
    TYPEFACT --> TYPEINFO
    
    SYMBINFO --> YAGISCOPE
    TYPEINFO --> TYPEMGR
    
    YAGISCOPE --> PROXY
    TYPEMGR --> GHIDRATYPE
    
    YAGISCOPE --> FUNCDATA
    TYPEMGR --> FUNCDATA
    PROXY --> SYMBOL
    GHIDRATYPE --> VARNODE
    
    style YAGISCOPE fill:#e1f5fe
    style TYPEMGR fill:#f3e5f5
```

**Sources:** [yagi/src/typemanager.cc:1-246](), [yagi/src/scope.cc:1-474](), [yagi/include/symbolinfo.hh:1-230](), [yagi/include/typeinfo.hh:1-219]()

## TypeManager Architecture

The `TypeManager` class serves as the primary interface for type conversion between IDA Pro's type system and Ghidra's internal type representation. It inherits from Ghidra's `TypeFactory` and provides specialized parsing capabilities.

### Type Conversion Flow

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra Decompiler"
    participant TypeMgr as "TypeManager"
    participant Factory as "TypeInfoFactory"
    participant Parser as "parseTypeInfo"
    participant Cache as "Type Cache"
    
    Ghidra->>TypeMgr: "findById(name, id, size)"
    TypeMgr->>Cache: "findByIdLocal(name, id)"
    alt "Type cached"
        Cache-->>TypeMgr: "Cached Datatype"
    else "Type not cached"
        TypeMgr->>Factory: "build(name)"
        Factory-->>TypeMgr: "TypeInfo object"
        TypeMgr->>Parser: "parseTypeInfo(typeInfo)"
        Parser-->>TypeMgr: "Ghidra Datatype"
    end
    TypeMgr-->>Ghidra: "Datatype result"
```

**Sources:** [yagi/src/typemanager.cc:17-34]()

### Supported Type Conversions

The `TypeManager::parseTypeInfo` method handles conversion for the following type categories:

| Type Category | IDA Source | Ghidra Target | Handler Method |
|--------------|------------|---------------|----------------|
| Pointer Types | IDA pointer types | `TypePointer` | [typemanager.cc:87-97]() |
| Boolean Types | IDA bool types | `TypeBase(TYPE_BOOL)` | [typemanager.cc:99-104]() |
| Unicode Types | IDA unicode types | `TypeUnicode` | [typemanager.cc:106-111]() |
| Character Types | IDA char types | `TypeChar` | [typemanager.cc:113-118]() |
| Integer Types | IDA integer types | `TypeBase(TYPE_INT)` | [typemanager.cc:120-125]() |
| Float Types | IDA float types | `TypeBase(TYPE_FLOAT)` | [typemanager.cc:127-132]() |
| Struct Types | IDA structures | `TypeStruct` | [typemanager.cc:134-148]() |
| Function Types | IDA function signatures | `TypeCode` | [typemanager.cc:162-166]() |
| Array Types | IDA arrays | `TypeArray` | [typemanager.cc:168-183]() |
| Void Types | IDA void types | `TypeBase(TYPE_VOID)` | [typemanager.cc:150-160]() |

**Sources:** [yagi/src/typemanager.cc:83-193]()

### Function Type Processing

Function types require special handling due to calling convention management and parameter processing:

```mermaid
graph TD
    FUNCTYPE["FuncInfo from TypeInfoFactory"]
    PROTOTYPE["getFuncPrototype()"]
    RETTYPE["Extract Return Type"]
    PARAMS["Extract Parameter Types"]
    CALLCONV["getCallingConv()"]
    
    FUNCTYPE --> PROTOTYPE
    PROTOTYPE --> RETTYPE
    PROTOTYPE --> PARAMS
    FUNCTYPE --> CALLCONV
    
    CALLCONV --> CCCHECK{"Calling Convention Valid?"}
    CCCHECK -->|"Yes"| USECC["Use Specified CC"]
    CCCHECK -->|"No"| DEFAULTCC["Use Default CC"]
    
    DEFAULTCC --> ARCHDEFAULT["m_archi->getDefaultCC()"]
    ARCHDEFAULT --> FALLBACK["First Available CC"]
    
    USECC --> TYPECODE["getTypeCode(model, retType, paramTypes)"]
    FALLBACK --> TYPECODE
    
    TYPECODE --> RESULT["TypeCode with Prototype"]
```

**Sources:** [yagi/src/typemanager.cc:37-80]()

## YagiScope Symbol Resolution

The `YagiScope` class implements Ghidra's `Scope` interface and serves as the primary symbol resolution mechanism. It delegates most operations to an internal `ScopeInternal` proxy while providing custom logic for IDA Pro integration.

### Symbol Lookup Architecture

```mermaid
graph TB
    subgraph "Symbol Lookup Entry Points"
        FINDFUNC["findFunction(addr)"]
        FINDCONT["findContainer(addr, size)"]
        FINDEXT["findExternalRef(addr)"]
        FINDLABEL["findCodeLabel(addr)"]
    end
    
    subgraph "Resolution Process"
        PROXY["m_proxy ScopeInternal"]
        SYMBDB["getSymbolDatabase()"]
        FACTORY["getTypeInfoFactory()"]
    end
    
    subgraph "Symbol Creation"
        ADDFUNC["addFunction()"]
        ADDEXT["addExternalRef()"]
        ADDLABEL["addCodeLabel()"]
        ADDSYMB["addSymbol()"]
    end
    
    subgraph "Post-Processing"
        INJECT["setInjectAttribute()"]
        UPDATE["TypeManager::update()"]
        READONLY["setAttribute(readonly)"]
    end
    
    FINDFUNC --> PROXY
    FINDCONT --> PROXY
    FINDEXT --> PROXY
    FINDLABEL --> PROXY
    
    PROXY -->|"Cache Miss"| SYMBDB
    SYMBDB --> FACTORY
    
    SYMBDB --> ADDFUNC
    SYMBDB --> ADDEXT
    SYMBDB --> ADDLABEL
    SYMBDB --> ADDSYMB
    
    ADDFUNC --> INJECT
    ADDFUNC --> UPDATE
    ADDSYMB --> READONLY
```

**Sources:** [yagi/src/scope.cc:23-59](), [yagi/src/scope.cc:79-154]()

### Symbol Type Classification

The system classifies symbols into distinct categories based on their properties:

```mermaid
graph TD
    SYMBOLINFO["SymbolInfo::getType()"]
    
    SYMBOLINFO --> ISFUNC{"isFunction()"}
    SYMBOLINFO --> ISLABEL{"isLabel()"}
    SYMBOLINFO --> ISIMPORT{"isImport()"}
    
    ISFUNC -->|"true"| FUNCTYPE["Type::Function"]
    ISLABEL -->|"true"| LABELTYPE["Type::Label"]
    ISIMPORT -->|"true"| IMPORTTYPE["Type::Import"]
    
    ISFUNC -->|"false"| ISLABEL
    ISLABEL -->|"false"| ISIMPORT
    ISIMPORT -->|"false"| OTHERTYPE["Type::Other"]
    
    FUNCTYPE --> FUNCHANDLER["addFunction(addr, name)"]
    LABELTYPE --> LABELHANDLER["addCodeLabel(addr, name)"]
    IMPORTTYPE --> IMPORTHANDLER["addExternalRef(addr, name)"]
    OTHERTYPE --> TYPEBUILDER["Build with TypeInfoFactory"]
```

**Sources:** [yagi/src/symbolinfo.cc:30-46](), [yagi/src/scope.cc:110-141]()

## Factory Pattern Implementation

The type and symbol management system uses the factory pattern to abstract access to underlying IDA Pro databases through well-defined interfaces.

### Symbol Information Hierarchy

```mermaid
classDiagram
    class SymbolInfo {
        <<abstract>>
        +uint64_t m_ea
        +string m_name
        +getAddress() uint64_t
        +getName() string
        +getType() Type
        +isFunction() bool*
        +isLabel() bool*
        +isImport() bool*
        +isReadOnly() bool*
        +getFunctionSize() uint64_t*
    }
    
    class FunctionSymbolInfo {
        +unique_ptr~SymbolInfo~ m_symbol
        +getSymbol() SymbolInfo&
        +findStackVar(offset, addrSize) optional~string~*
        +findName(pc, space, offset) optional~string~*
        +saveName(loc, space)*
        +saveType(loc, newType)*
        +clearType(loc) bool*
        +findType(pc, from, offset) optional~TypeInfo~*
    }
    
    class SymbolInfoFactory {
        <<interface>>
        +find(ea) optional~SymbolInfo~*
        +find_function(ea) optional~FunctionSymbolInfo~*
    }
    
    SymbolInfo <|-- "concrete implementations"
    FunctionSymbolInfo *-- SymbolInfo
    SymbolInfoFactory ..> SymbolInfo
    SymbolInfoFactory ..> FunctionSymbolInfo
```

**Sources:** [yagi/include/symbolinfo.hh:13-228]()

### Type Information Hierarchy

```mermaid
classDiagram
    class TypeInfo {
        <<abstract>>
        +getSize() size_t*
        +getName() string*
        +isInt() bool*
        +isBool() bool*
        +isFloat() bool*
        +isVoid() bool*
        +isConst() bool*
        +isChar() bool*
        +isUnicode() bool*
        +toFunc() optional~FuncInfo~*
        +toStruct() optional~StructInfo~*
        +toPtr() optional~PtrInfo~*
        +toArray() optional~ArrayInfo~*
    }
    
    class FuncInfo {
        <<abstract>>
        +isDotDotDot() bool*
        +getFuncPrototype() vector~TypeInfo~*
        +getFuncParamName() vector~string~*
        +getCallingConv() string*
        +getName() string*
    }
    
    class StructInfo {
        <<abstract>>
        +getFields() vector~TypeStructField~*
    }
    
    class PtrInfo {
        <<abstract>>
        +getPointedObject() TypeInfo*
    }
    
    class ArrayInfo {
        <<abstract>>
        +getPointedObject() TypeInfo*
        +getSize() uint64_t*
    }
    
    class TypeInfoFactory {
        <<interface>>
        +build(name) optional~TypeInfo~*
        +build(ea) optional~TypeInfo~*
    }
    
    TypeInfo <|-- "concrete implementations"
    TypeInfo ..> FuncInfo
    TypeInfo ..> StructInfo
    TypeInfo ..> PtrInfo
    TypeInfo ..> ArrayInfo
    TypeInfoFactory ..> TypeInfo
```

**Sources:** [yagi/include/typeinfo.hh:75-218]()

## Memory Location Tracking

The system provides sophisticated tracking of variable names and types at specific memory locations, which is crucial for maintaining consistency between IDA Pro's analysis and Ghidra's decompilation results.

### Variable Management Interface

The `FunctionSymbolInfo` class provides methods for managing local variables within function scope:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `findStackVar` | Locate stack variable by offset | `offset`, `addrSize` |
| `findName` | Find variable name at PC in memory space | `pc`, `space`, `offset` |
| `saveName` | Store variable name for memory location | `MemoryLocation`, `space` |
| `saveType` | Associate type with memory location | `MemoryLocation`, `TypeInfo` |
| `clearType` | Remove type association | `MemoryLocation` |
| `findType` | Retrieve type at memory location | `pc`, `from`, `offset` |

**Sources:** [yagi/include/symbolinfo.hh:156-203]()

## Integration with Decompilation Process

The type and symbol management system integrates tightly with the decompilation workflow, providing just-in-time symbol resolution and type information as the decompiler analyzes code.

### Function Update Process

When the decompiler encounters a function, the `TypeManager::update` method synchronizes the function's type information:

```mermaid
sequenceDiagram
    participant Decompiler as "Ghidra Decompiler"
    participant TypeMgr as "TypeManager"
    participant Factory as "TypeInfoFactory"
    participant FuncData as "Funcdata"
    
    Decompiler->>TypeMgr: "update(funcdata)"
    TypeMgr->>Factory: "build(funcAddress)"
    Factory-->>TypeMgr: "TypeInfo (possibly pointer to function)"
    
    alt "Pointer to Function"
        TypeMgr->>TypeMgr: "Extract pointed function type"
    end
    
    TypeMgr->>TypeMgr: "parseFunc(funcType)"
    TypeMgr->>TypeMgr: "Build TypeCode with prototype"
    TypeMgr->>FuncData: "setPieces(prototype)"
    
    alt "Parameter names available"
        TypeMgr->>FuncData: "Update parameter names"
    end
```

**Sources:** [yagi/src/typemanager.cc:208-245]()

The type and symbol management system forms the foundation for accurate decompilation by ensuring that symbol names, types, and calling conventions are properly translated between IDA Pro's analysis and Ghidra's internal representation.

---

# Page: Symbol Resolution

# Symbol Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/symbolinfo.hh](yagi/include/symbolinfo.hh)
- [yagi/src/scope.cc](yagi/src/scope.cc)
- [yagi/src/typemanager.cc](yagi/src/typemanager.cc)

</details>



This document covers the symbol resolution system in Yagi, specifically how the `YagiScope` class manages symbol lookups and integrates symbol information from IDA Pro into Ghidra's decompilation process. Symbol resolution is the process of identifying and retrieving information about functions, variables, imports, and labels referenced during decompilation.

For information about type resolution and management, see [Type System](#5.2). For details about the core decompilation process, see [Decompilation Process](#3.2).

## Overview

The symbol resolution system bridges IDA Pro's symbol database with Ghidra's decompilation engine. The `YagiScope` class serves as the primary interface for symbol lookups, maintaining a cache of resolved symbols and delegating actual symbol storage to a proxy `ScopeInternal` object.

## YagiScope Architecture

```mermaid
graph TB
    subgraph "Ghidra Decompiler"
        DecompEngine["Decompilation Engine"]
        SymbolRequest["Symbol Lookup Request"]
    end
    
    subgraph "YagiScope System"
        YagiScope["YagiScope"]
        ProxyScope["ScopeInternal m_proxy"]
        SymbolCache["Symbol Cache"]
    end
    
    subgraph "IDA Integration"
        SymbolDB["SymbolInfoFactory"]
        IDASymbols["IDA Symbol Database"]
        TypeFactory["TypeInfoFactory"]
    end
    
    subgraph "Symbol Types"
        FuncSymbol["Function Symbols"]
        ImportSymbol["Import Symbols"] 
        LabelSymbol["Code Labels"]
        DataSymbol["Data Symbols"]
    end
    
    DecompEngine --> SymbolRequest
    SymbolRequest --> YagiScope
    YagiScope --> ProxyScope
    ProxyScope --> SymbolCache
    
    YagiScope --> SymbolDB
    SymbolDB --> IDASymbols
    YagiScope --> TypeFactory
    
    YagiScope --> FuncSymbol
    YagiScope --> ImportSymbol
    YagiScope --> LabelSymbol
    YagiScope --> DataSymbol
```

**YagiScope Symbol Resolution Architecture**

Sources: [yagi/src/scope.cc:12-14](), [yagi/src/scope.cc:17-20]()

## Symbol Lookup Process

The symbol resolution follows a consistent pattern across different symbol types, with caching and fallback to IDA's symbol database:

```mermaid
sequenceDiagram
    participant Decompiler as "Ghidra Decompiler"
    participant YagiScope as "YagiScope"
    participant Proxy as "ScopeInternal m_proxy"
    participant SymbolDB as "SymbolDatabase"
    participant TypeFactory as "TypeInfoFactory"
    
    Decompiler->>YagiScope: "findContainer(addr, size, usepoint)"
    YagiScope->>Proxy: "findContainer(addr, size, usepoint)"
    Proxy-->>YagiScope: "result or nullptr"
    
    alt Symbol found in cache
        YagiScope-->>Decompiler: "Return cached SymbolEntry"
    else Symbol not cached
        YagiScope->>SymbolDB: "find(addr.getOffset())"
        SymbolDB-->>YagiScope: "Optional<SymbolInfo>"
        
        alt Symbol found in IDA
            YagiScope->>YagiScope: "Determine symbol type"
            
            alt Function Symbol
                YagiScope->>Proxy: "addFunction(addr, name)"
            else Import Symbol  
                YagiScope->>Proxy: "addExternalRef(addr, addr, name)"
            else Label Symbol
                YagiScope->>Proxy: "addCodeLabel(addr, name)"
            else Data Symbol
                YagiScope->>TypeFactory: "build(addr.getOffset())"
                TypeFactory-->>YagiScope: "Optional<TypeInfo>"
                YagiScope->>Proxy: "addSymbol(name, type)"
            end
            
            YagiScope->>Proxy: "addMapPoint(symbol, addr, usepoint)"
            Proxy-->>YagiScope: "SymbolEntry"
            YagiScope-->>Decompiler: "Return SymbolEntry"
        else Symbol not found
            YagiScope-->>Decompiler: "Return nullptr"
        end
    end
```

**Symbol Lookup Sequence**

Sources: [yagi/src/scope.cc:85-154](), [yagi/src/scope.cc:110-141]()

## Symbol Type Classification

The `YagiScope` handles four main categories of symbols, each with specific processing logic:

| Symbol Type | IDA Detection | Proxy Method | Special Processing |
|-------------|---------------|--------------|-------------------|
| Function | `SymbolInfo::Type::Function` | `addFunction()` | Injection lookup, type updates |
| Import | `SymbolInfo::Type::Import` | `addExternalRef()` | External reference resolution |
| Label | `SymbolInfo::Type::Label` | `addCodeLabel()` | Basic code label creation |
| Data | `SymbolInfo::Type::Other` | `addSymbol()` | Type resolution via `TypeInfoFactory` |

### Function Symbol Resolution

Function symbols receive the most complex processing, including injection detection and prototype updates:

```mermaid
graph TD
    FindFunc["findFunction(addr)"] --> CheckProxy["Check m_proxy cache"]
    CheckProxy --> ProxyHit{"Cache Hit?"}
    ProxyHit -->|Yes| ReturnCached["Return cached Funcdata"]
    ProxyHit -->|No| QueryIDA["Query SymbolDatabase.find(addr)"]
    
    QueryIDA --> IDAResult{"Found in IDA?"}
    IDAResult -->|No| ReturnNull["Return nullptr"]
    IDAResult -->|Yes| AddFunc["proxy.addFunction(addr, name)"]
    
    AddFunc --> CheckInject["findInjection(funcName)"]
    CheckInject --> HasInject{"Has Injection?"}
    HasInject -->|Yes| ApplyInject["setInjectAttribute(funcData, injection)"]
    HasInject -->|No| UpdateType["TypeManager.update(funcData)"]
    ApplyInject --> UpdateType
    
    UpdateType --> ReturnFunc["Return Funcdata"]
```

**Function Symbol Resolution Flow**

Sources: [yagi/src/scope.cc:23-59](), [yagi/src/scope.cc:47-53](), [yagi/src/scope.cc:56]()

### External Reference Resolution

Import symbols and external references are handled through the `findExternalRef()` method:

```mermaid
graph LR
    ExtRef["findExternalRef(addr)"] --> CheckCache["Check proxy cache"]
    CheckCache --> CacheHit{"Found?"}
    CacheHit -->|Yes| Return1["Return ExternRefSymbol"]
    CacheHit -->|No| QueryDB["Query symbol database"]
    
    QueryDB --> IsImport{"isImport()?"}
    IsImport -->|No| Return2["Return nullptr"] 
    IsImport -->|Yes| AddExtRef["addExternalRef(addr, addr, name)"]
    AddExtRef --> Return3["Return ExternRefSymbol"]
```

**External Reference Resolution**

Sources: [yagi/src/scope.cc:163-183](), [yagi/src/scope.cc:175-182]()

## Integration with Type System

Symbol resolution is tightly integrated with the type system through the `TypeManager`. When data symbols are encountered, the system attempts to resolve their types:

```cpp
// From scope.cc lines 126-136
auto type = archi->getTypeInfoFactory().build(addr.getOffset());
if (type.has_value())
{
    archi->getLogger().info("Found type", type.value()->getName(), 
                           std::string("for"), name);
    symbol = proxy->addSymbol(name, 
        static_cast<TypeManager*>(glb->types)->findByTypeInfo(*(type.value())));
}
```

The `TypeManager::findByTypeInfo()` method converts IDA type information into Ghidra's type system, handling pointers, structures, functions, and basic types.

Sources: [yagi/src/scope.cc:126-136](), [yagi/src/typemanager.cc:196-205]()

## Proxy Pattern Implementation

The `YagiScope` uses a proxy pattern with `ScopeInternal m_proxy` to delegate symbol storage and management. This design allows `YagiScope` to focus on IDA integration while leveraging Ghidra's built-in symbol management:

```cpp
// Key proxy delegation methods
ScopeInternal* YagiScope::getProxy() { return &m_proxy; }
void YagiScope::clear(void) { m_proxy.clear(); }
void YagiScope::adjustCaches(void) { m_proxy.adjustCaches(); }
string YagiScope::makeNameUnique(const string& nm) const 
{ 
    return m_proxy.makeNameUnique(nm); 
}
```

This pattern enables the system to maintain Ghidra's expected symbol interface while adding custom IDA-specific lookup logic.

Sources: [yagi/src/scope.cc:17-20](), [yagi/src/scope.cc:289-292](), [yagi/src/scope.cc:433-436]()

## Symbol Naming and Collision Handling

The system includes mechanisms for handling symbol name collisions and generating unique names when necessary. For unknown symbols at runtime, it generates names using the pattern `unk_{hex_address}`:

```cpp
string YagiScope::buildVariableName(const Address& addr, const Address& pc, 
                                   Datatype* ct, int4& index, uint4 flags) const
{
    return "unk_" + to_hex(addr.getOffset());
}
```

Sources: [yagi/src/scope.cc:247-250]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/typeinfo.hh](yagi/include/typeinfo.hh)
- [yagi/src/scope.cc](yagi/src/scope.cc)
- [yagi/src/symbolinfo.cc](yagi/src/symbolinfo.cc)
- [yagi/src/typemanager.cc](yagi/src/typemanager.cc)

</details>



The Type System in Yagi is responsible for converting type information from IDA Pro into Ghidra-compatible data types during decompilation. It provides a bridge between IDA's type representation and Ghidra's internal type system, handling primitive types, complex structures, function prototypes, and calling conventions.

For information about symbol resolution that uses these types, see [Symbol Resolution](#5.1). For details about the action system that operates on typed data, see [Action System](#6).

## Architecture Overview

The Type System is built around the `TypeManager` class, which extends Ghidra's `TypeFactory` and coordinates with various type information interfaces to create appropriate Ghidra `Datatype` objects.

### Core Components

```mermaid
graph TB
    subgraph "Type Information Sources"
        IDA_TYPES["IDA Type Database"]
        TYPE_FACTORY["TypeInfoFactory"]
    end
    
    subgraph "Type Interfaces"
        TYPE_INFO["TypeInfo"]
        STRUCT_INFO["StructInfo"] 
        PTR_INFO["PtrInfo"]
        ARRAY_INFO["ArrayInfo"]
        FUNC_INFO["FuncInfo"]
    end
    
    subgraph "Type Manager Core"
        TYPE_MANAGER["TypeManager"]
        PARSE_TYPE["parseTypeInfo()"]
        PARSE_FUNC["parseFunc()"]
        FIND_BY_ID["findById()"]
    end
    
    subgraph "Ghidra Types"
        DATATYPE["Datatype"]
        TYPE_BASE["TypeBase"]
        TYPE_STRUCT["TypeStruct"] 
        TYPE_CODE["TypeCode"]
        TYPE_POINTER["TypePointer"]
    end
    
    IDA_TYPES --> TYPE_FACTORY
    TYPE_FACTORY --> TYPE_INFO
    TYPE_INFO --> STRUCT_INFO
    TYPE_INFO --> PTR_INFO
    TYPE_INFO --> ARRAY_INFO
    TYPE_INFO --> FUNC_INFO
    
    TYPE_MANAGER --> PARSE_TYPE
    TYPE_MANAGER --> PARSE_FUNC  
    TYPE_MANAGER --> FIND_BY_ID
    
    PARSE_TYPE --> TYPE_INFO
    PARSE_FUNC --> FUNC_INFO
    FIND_BY_ID --> TYPE_FACTORY
    
    TYPE_MANAGER --> DATATYPE
    PARSE_TYPE --> TYPE_BASE
    PARSE_TYPE --> TYPE_STRUCT
    PARSE_FUNC --> TYPE_CODE
    PARSE_TYPE --> TYPE_POINTER
    
    style TYPE_MANAGER fill:#e1f5fe
    style TYPE_INFO fill:#f3e5f5
```

Sources: [yagi/src/typemanager.cc:10-14](), [yagi/include/typeinfo.hh:117-218]()

## Type Information Interfaces

The Type System defines several abstract interfaces to represent different categories of type information:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `TypeInfo` | Base type information | `getSize()`, `getName()`, `isInt()`, `isBool()`, `isFloat()` |
| `StructInfo` | Structure/class types | `getFields()` |
| `PtrInfo` | Pointer types | `getPointedObject()` |
| `ArrayInfo` | Array types | `getPointedObject()`, `getSize()` |
| `FuncInfo` | Function types | `getFuncPrototype()`, `getCallingConv()`, `isDotDotDot()` |

### Type Categories and Detection

```mermaid
graph TD
    TYPE_REQUEST["Type Resolution Request"]
    
    TYPE_REQUEST --> IS_PTR{"isPtr()"}
    TYPE_REQUEST --> IS_BOOL{"isBool()"}
    TYPE_REQUEST --> IS_UNICODE{"isUnicode()"}
    TYPE_REQUEST --> IS_CHAR{"isChar()"}
    TYPE_REQUEST --> IS_INT{"isInt()"}
    TYPE_REQUEST --> IS_FLOAT{"isFloat()"}
    TYPE_REQUEST --> IS_STRUCT{"isStruct()"}
    TYPE_REQUEST --> IS_VOID{"isVoid()"}
    TYPE_REQUEST --> IS_FUNC{"isFunc()"}
    TYPE_REQUEST --> IS_ARRAY{"isArray()"}
    
    IS_PTR -->|Yes| CREATE_PTR["getTypePointer()"]
    IS_BOOL -->|Yes| CREATE_BOOL["TypeBase(TYPE_BOOL)"]
    IS_UNICODE -->|Yes| CREATE_UNICODE["TypeUnicode()"]
    IS_CHAR -->|Yes| CREATE_CHAR["TypeChar()"]
    IS_INT -->|Yes| CREATE_INT["TypeBase(TYPE_INT)"]
    IS_FLOAT -->|Yes| CREATE_FLOAT["TypeBase(TYPE_FLOAT)"]
    IS_STRUCT -->|Yes| CREATE_STRUCT["getTypeStruct()"]
    IS_VOID -->|Yes| CREATE_VOID["TypeBase(TYPE_VOID)"]
    IS_FUNC -->|Yes| CREATE_FUNC["parseFunc()"]
    IS_ARRAY -->|Yes| CREATE_ARRAY["getTypeArray()"]
    
    IS_PTR -->|No| IS_BOOL
    IS_BOOL -->|No| IS_UNICODE
    IS_UNICODE -->|No| IS_CHAR
    IS_CHAR -->|No| IS_INT
    IS_INT -->|No| IS_FLOAT
    IS_FLOAT -->|No| IS_STRUCT
    IS_STRUCT -->|No| IS_VOID
    IS_VOID -->|No| IS_FUNC
    IS_FUNC -->|No| IS_ARRAY
    IS_ARRAY -->|No| CREATE_UNKNOWN["TypeBase(TYPE_UNKNOWN)"]
```

Sources: [yagi/src/typemanager.cc:83-193](), [yagi/include/typeinfo.hh:117-207]()

## TypeManager Implementation

The `TypeManager` class serves as the central coordinator for type conversion, implementing several key methods:

### Core Methods

- **`findById()`**: Locates types by name and ID, with caching support
- **`parseTypeInfo()`**: Converts `TypeInfo` objects to Ghidra `Datatype` objects  
- **`parseFunc()`**: Handles function type conversion with calling convention resolution
- **`findByTypeInfo()`**: Resolves types by `TypeInfo` reference
- **`update()`**: Updates function metadata with type information

### Function Type Processing

Function types require special handling for calling conventions and parameter resolution:

```mermaid
sequenceDiagram
    participant TM as "TypeManager"
    participant FI as "FuncInfo"
    participant CC as "Calling Convention"
    participant GT as "Ghidra TypeCode"
    
    TM->>FI: "getFuncPrototype()"
    FI-->>TM: "Vector<TypeInfo>"
    
    TM->>TM: "Parse return type"
    TM->>TM: "Parse parameter types"
    
    TM->>FI: "getCallingConv()"
    FI-->>TM: "Calling convention string"
    
    TM->>CC: "Check if supported"
    CC-->>TM: "Validation result"
    
    alt Convention not supported
        TM->>TM: "Use default CC from architecture"
    end
    
    TM->>GT: "getTypeCode(model, retType, paramTypes)"
    GT-->>TM: "Function TypeCode"
    
    TM->>TM: "setName()"
```

Sources: [yagi/src/typemanager.cc:37-80]()

### Calling Convention Resolution

The system handles calling convention mapping between IDA and Ghidra:

```mermaid
graph LR
    FUNC_TYPE["Function Type Request"]
    GET_CC["getCallingConv()"]
    CHECK_SUPPORT["glb->hasModel(cc)"]
    USE_DEFAULT["getDefaultCC()"]
    USE_FIRST["Use first available model"]
    CREATE_TYPE["getTypeCode()"]
    
    FUNC_TYPE --> GET_CC
    GET_CC --> CHECK_SUPPORT
    CHECK_SUPPORT -->|Supported| CREATE_TYPE
    CHECK_SUPPORT -->|Not Supported| USE_DEFAULT
    USE_DEFAULT -->|Available| CREATE_TYPE
    USE_DEFAULT -->|Not Available| USE_FIRST
    USE_FIRST --> CREATE_TYPE
```

Sources: [yagi/src/typemanager.cc:57-77]()

## Integration with Symbol Resolution

The Type System integrates closely with `YagiScope` for symbol resolution:

```mermaid
graph TB
    SYMBOL_REQ["Symbol Resolution Request"]
    YAGI_SCOPE["YagiScope"]
    TYPE_FACTORY["TypeInfoFactory"]
    TYPE_MANAGER["TypeManager"]
    SYMBOL_CREATE["Symbol Creation"]
    
    SYMBOL_REQ --> YAGI_SCOPE
    YAGI_SCOPE --> TYPE_FACTORY
    TYPE_FACTORY --> TYPE_MANAGER
    TYPE_MANAGER --> SYMBOL_CREATE
    
    subgraph "Type Resolution Flow"
        BUILD_TYPE["build(address)"]
        FIND_BY_INFO["findByTypeInfo()"]
        PARSE_INFO["parseTypeInfo()"]
        GHIDRA_TYPE["Ghidra Datatype"]
        
        BUILD_TYPE --> FIND_BY_INFO
        FIND_BY_INFO --> PARSE_INFO
        PARSE_INFO --> GHIDRA_TYPE
    end
    
    TYPE_FACTORY --> BUILD_TYPE
    GHIDRA_TYPE --> SYMBOL_CREATE
```

Sources: [yagi/src/scope.cc:126-136](), [yagi/src/typemanager.cc:196-205]()

## Type Resolution Process

The complete type resolution process follows this workflow:

```mermaid
flowchart TD
    START["Type Resolution Request"]
    CACHE_CHECK["Check Local Cache"]
    FACTORY_BUILD["TypeInfoFactory.build()"]
    PARSE_TYPE["parseTypeInfo()"]
    CATEGORIZE["Categorize Type"]
    CREATE_GHIDRA["Create Ghidra Datatype"]
    SET_NAME["setName()"]
    CACHE_STORE["Store in Cache"]
    END["Return Datatype"]
    
    START --> CACHE_CHECK
    CACHE_CHECK -->|Hit| END
    CACHE_CHECK -->|Miss| FACTORY_BUILD
    FACTORY_BUILD --> PARSE_TYPE
    PARSE_TYPE --> CATEGORIZE
    CATEGORIZE --> CREATE_GHIDRA
    CREATE_GHIDRA --> SET_NAME
    SET_NAME --> CACHE_STORE
    CACHE_STORE --> END
    
    subgraph "Type Categories"
        PTR_TYPE["Pointer Type"]
        STRUCT_TYPE["Struct Type"]  
        FUNC_TYPE["Function Type"]
        BASIC_TYPE["Basic Type"]
        ARRAY_TYPE["Array Type"]
    end
    
    CATEGORIZE --> PTR_TYPE
    CATEGORIZE --> STRUCT_TYPE
    CATEGORIZE --> FUNC_TYPE
    CATEGORIZE --> BASIC_TYPE
    CATEGORIZE --> ARRAY_TYPE
```

Sources: [yagi/src/typemanager.cc:17-34](), [yagi/src/typemanager.cc:83-193]()

## Error Handling

The Type System includes comprehensive error handling for unknown types and unsupported calling conventions:

- **`UnknownTypeError`**: Thrown when a requested type cannot be resolved
- **`UnknownCallingConvention`**: Handled gracefully with fallback to default calling convention
- **Type size validation**: Handles zero-size arrays and void types appropriately

Sources: [yagi/src/typemanager.cc:30](), [yagi/src/typemanager.cc:63-64](), [yagi/src/typemanager.cc:171-175]()

---

# Page: Action System

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/include/yagiaction.hh](yagi/include/yagiaction.hh)
- [yagi/src/yagiaction.cc](yagi/src/yagiaction.cc)

</details>



The Action System provides an extensible framework for enhancing decompilation through specialized transformations applied during the analysis process. This system allows Yagi to perform variable renaming, type loading, architecture-specific optimizations, and other enhancements that improve the quality and accuracy of decompiled code.

For information about the core decompilation process, see [Core Decompilation Engine](#3). For details about type and symbol resolution, see [Type and Symbol Management](#5).

## Overview

The Action System in Yagi extends Ghidra's action framework with custom actions that integrate IDA Pro's analysis data into the decompilation process. Each action represents a specific transformation or enhancement that can be applied to function data during decompilation.

```mermaid
graph TB
    subgraph "Ghidra Framework"
        Action["Action (Base Class)"]
        ActionGroupList["ActionGroupList"]
        Funcdata["Funcdata"]
    end
    
    subgraph "Yagi Action System"
        ActionSyncStackVar["ActionSyncStackVar"]
        ActionRenameVar["ActionRenameVar"] 
        ActionLoadLocalScope["ActionLoadLocalScope"]
        ActionMIPST9Optimization["ActionMIPST9Optimization"]
        ActionAddeBPFSyscall["ActionAddeBPFSyscall"]
    end
    
    subgraph "Integration Points"
        YagiArchitecture["YagiArchitecture"]
        SymbolDatabase["Symbol Database"]
        TypeManager["TypeManager"]
    end
    
    Action --> ActionSyncStackVar
    Action --> ActionRenameVar
    Action --> ActionLoadLocalScope
    Action --> ActionMIPST9Optimization
    Action --> ActionAddeBPFSyscall
    
    ActionSyncStackVar --> YagiArchitecture
    ActionRenameVar --> YagiArchitecture
    ActionLoadLocalScope --> YagiArchitecture
    ActionMIPST9Optimization --> YagiArchitecture
    ActionAddeBPFSyscall --> YagiArchitecture
    
    YagiArchitecture --> SymbolDatabase
    YagiArchitecture --> TypeManager
    
    ActionGroupList --> Action
    Funcdata --> Action
```

Sources: [yagi/include/yagiaction.hh:1-120](), [yagi/src/yagiaction.cc:1-50]()

## Action Base Framework

All Yagi actions inherit from Ghidra's `Action` base class and implement the standard action interface. Each action is configured to run once per function during decompilation and belongs to a specific action group.

| Action Class | Purpose | Space Target |
|--------------|---------|--------------|
| `ActionSyncStackVar` | Synchronize stack variable names with IDA frame | stack |
| `ActionRenameVar` | Apply variable renames from IDA netnodes | configurable |
| `ActionLoadLocalScope` | Load type information into local scope | configurable |
| `ActionMIPST9Optimization` | Insert T9 register context for MIPS | register |
| `ActionAddeBPFSyscall` | Add eBPF syscall function definitions | syscall |

### Action Interface

Every action implements the core interface methods:

```mermaid
classDiagram
    class Action {
        +apply(Funcdata& data) int4
        +clone(ActionGroupList& grouplist) Action*
        +getGroup() string
    }
    
    class ActionSyncStackVar {
        +ActionSyncStackVar(string& g)
        +apply(Funcdata& data) int4
        +clone(ActionGroupList& grouplist) ActionSyncStackVar*
    }
    
    class ActionRenameVar {
        -m_space: string
        +ActionRenameVar(string& g, string& space)
        +apply(Funcdata& data) int4
        +clone(ActionGroupList& grouplist) ActionRenameVar*
    }
    
    Action <|-- ActionSyncStackVar
    Action <|-- ActionRenameVar
```

Sources: [yagi/include/yagiaction.hh:14-49](), [yagi/src/yagiaction.cc:13-82]()

## Variable Management Actions

### ActionSyncStackVar

This action synchronizes stack variable names between Ghidra's analysis and IDA Pro's frame structure. It iterates through all local scope symbols in the stack space and applies names found in IDA's frame database.

```mermaid
sequenceDiagram
    participant Action as "ActionSyncStackVar"
    participant Funcdata as "Funcdata"
    participant Arch as "YagiArchitecture" 
    participant SymDB as "Symbol Database"
    participant Scope as "Local Scope"
    
    Action->>Arch: get symbol database
    Action->>Funcdata: getScopeLocal()
    Action->>Funcdata: iterate symbols
    
    loop "For each stack symbol"
        Action->>SymDB: findStackVar(offset, size)
        alt "Name found in IDA frame"
            Action->>Funcdata: findHigh(symbol name)
            Action->>Scope: renameSymbol(symbol, new_name)
            Action->>Arch: log rename operation
        end
    end
```

The action processes stack variables by:
1. Finding the function symbol in the database [yagi/src/yagiaction.cc:16]()
2. Iterating through local scope symbols [yagi/src/yagiaction.cc:17-44]()
3. Checking for stack space symbols [yagi/src/yagiaction.cc:21]()
4. Looking up corresponding IDA frame variable names [yagi/src/yagiaction.cc:23-26]()
5. Applying renames when matches are found [yagi/src/yagiaction.cc:34-39]()

Sources: [yagi/src/yagiaction.cc:13-46](), [yagi/include/yagiaction.hh:14-26]()

### ActionRenameVar  

This action applies variable renames stored in IDA netnodes for different address spaces. It supports renaming variables in stack, register, and constant spaces based on operation addresses.

The action operates by:
1. Iterating through all operations in the function [yagi/src/yagiaction.cc:57-59]()
2. Looking up rename information for each operation address [yagi/src/yagiaction.cc:63]()
3. Handling space name mapping (const → stack) [yagi/src/yagiaction.cc:65-69]()
4. Finding symbols at the specified address and use point [yagi/src/yagiaction.cc:71]()
5. Applying renames and setting name locks [yagi/src/yagiaction.cc:74-78]()

Sources: [yagi/src/yagiaction.cc:52-82](), [yagi/include/yagiaction.hh:33-49]()

### ActionLoadLocalScope

This action loads type information from IDA's analysis into Ghidra's local scope, creating properly typed symbols for variables that don't already exist in the scope.

The loading process:
1. Searches for type information at operation addresses [yagi/src/yagiaction.cc:95-96]()
2. Maps address spaces (const → stack for type consistency) [yagi/src/yagiaction.cc:98-102]()
3. Handles different use point strategies for stack vs other spaces [yagi/src/yagiaction.cc:107-111]()
4. Creates new symbols with type information when not present [yagi/src/yagiaction.cc:115-128]()
5. Sets type locks to preserve the loaded information [yagi/src/yagiaction.cc:126]()

Sources: [yagi/src/yagiaction.cc:85-133](), [yagi/include/yagiaction.hh:52-69]()

## Architecture-Specific Actions

### ActionMIPST9Optimization

This MIPS-specific action addresses the T9 register convention where T9 must contain the function address when calling certain functions. The action inserts a COPY operation at the function start to establish this context.

```mermaid
graph LR
    FuncStart["Function Start"] --> NewPcode["CPUI_COPY Operation"]
    NewPcode --> T9["t9 = funcAddr"]
    T9 --> RestOfFunction["Rest of Function"]
    
    subgraph "Operation Details"
        Input["funcAddr (constant)"]
        Output["t9 register"]
        Input --> NewPcode
        NewPcode --> Output
    end
```

Implementation details:
1. Gets function address and architecture address size [yagi/src/yagiaction.cc:139-140]()
2. Finds the first operation in the function [yagi/src/yagiaction.cc:144-145]()
3. Locates the T9 register address [yagi/src/yagiaction.cc:148]()
4. Creates a new COPY operation [yagi/src/yagiaction.cc:154-157]()
5. Inserts the operation at function beginning [yagi/src/yagiaction.cc:158]()

Sources: [yagi/src/yagiaction.cc:136-161](), [yagi/include/yagiaction.hh:72-87]()

### ActionAddeBPFSyscall

This action provides comprehensive eBPF syscall support by adding function definitions for all eBPF helper functions to the syscall address space. It defines over 100 syscall functions with proper prototypes.

```mermaid
graph TB
    subgraph "eBPF Syscall Categories"
        MapOps["Map Operations<br/>bpf_map_lookup_elem<br/>bpf_map_update_elem<br/>bpf_map_push_elem"]
        NetOps["Network Operations<br/>bpf_skb_store_bytes<br/>bpf_skb_load_bytes<br/>bpf_l3_csum_replace"]
        TraceOps["Tracing Operations<br/>bpf_trace_printk<br/>bpf_get_current_pid_tgid<br/>bpf_probe_read"]
        TimeOps["Time Operations<br/>bpf_ktime_get_ns<br/>bpf_jiffies64<br/>bpf_ktime_get_boot_ns"]
    end
    
    subgraph "Type System"
        INT["INT (8-byte)"]
        PTR["PTR (pointer)"] 
        STR["STR (string pointer)"]
        U32["U32 (4-byte unsigned)"]
        U64["U64 (8-byte unsigned)"]
    end
    
    MapOps --> PTR
    NetOps --> U32
    TraceOps --> STR
    TimeOps --> U64
```

The action uses helper macros for type definitions [yagi/src/yagiaction.cc:195-203]() and systematically adds syscalls by:
1. Using the `addSyscall` helper method [yagi/src/yagiaction.cc:164-191]()
2. Creating function symbols in syscall space [yagi/src/yagiaction.cc:176-177]()
3. Setting up function prototypes with parameters [yagi/src/yagiaction.cc:179-190]()
4. Supporting variadic functions where needed [yagi/src/yagiaction.cc:189]()

Major syscall categories include:
- Map operations (lookup, update, delete) [yagi/src/yagiaction.cc:215-229]()
- Network packet manipulation [yagi/src/yagiaction.cc:255-299]()
- System information queries [yagi/src/yagiaction.cc:301-305]()
- Tracing and debugging helpers [yagi/src/yagiaction.cc:231-247]()

Sources: [yagi/src/yagiaction.cc:164-1467](), [yagi/include/yagiaction.hh:90-117]()

## Action Execution Flow

Actions are applied during the decompilation process as part of Ghidra's rule-based transformation system. Each action is configured to run once per function and integrates with the YagiArchitecture to access IDA-specific data.

```mermaid
sequenceDiagram
    participant Decompiler as "GhidraDecompiler"
    participant Architecture as "YagiArchitecture"
    participant ActionSys as "Action System"
    participant Actions as "Individual Actions"
    participant SymDB as "Symbol Database"
    
    Decompiler->>Architecture: performActions()
    Architecture->>ActionSys: execute action group
    
    loop "For each registered action"
        ActionSys->>Actions: apply(Funcdata)
        Actions->>Architecture: getSymbolDatabase()
        Actions->>SymDB: query symbol/type info
        Actions->>Actions: transform function data
        Actions->>Architecture: log changes
    end
    
    ActionSys->>Architecture: actions complete
    Architecture->>Decompiler: transformation results
```

The execution flow ensures that:
1. Actions run in the appropriate phase of decompilation
2. IDA Pro data is properly integrated through the YagiArchitecture
3. Symbol and type information is consistently applied
4. Changes are logged for debugging and verification

Sources: [yagi/src/yagiaction.cc:13-46](), [yagi/src/yagiaction.cc:52-82](), [yagi/src/yagiaction.cc:85-133]()

---

# Page: Variable Management Actions

# Variable Management Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/yagiaction.cc](yagi/src/yagiaction.cc)

</details>



This document covers the variable management actions within Yagi's action system that handle synchronization, renaming, and scope resolution of variables during decompilation. These actions bridge the gap between IDA Pro's symbol information and Ghidra's decompiler engine, ensuring consistent variable naming and type information.

For architecture-specific actions like MIPS T9 optimization and eBPF syscall injection, see [Architecture-Specific Actions](#6.2). For the broader action system framework, see [Action System](#6).

## Overview

Variable management actions are specialized components that operate on `Funcdata` objects during the decompilation process to enhance variable representation and consistency. The primary actions focus on three key areas:

| Action Class | Purpose | IDA Integration |
|--------------|---------|-----------------|
| `ActionSyncStackVar` | Synchronize stack variable names with IDA frame information | Stack frame analysis |
| `ActionRenameVar` | Apply variable renames from IDA netnode registry | Symbol database |
| `ActionLoadLocalScope` | Load type information into local scope | Type system |

## Action Flow Architecture

```mermaid
graph TD
    subgraph "Decompilation Process"
        FD["Funcdata"]
        SCOPE["ScopeLocal"]
        SYMDB["Symbol Database"]
    end
    
    subgraph "Variable Management Actions"
        SYNC["ActionSyncStackVar"]
        RENAME["ActionRenameVar"] 
        LOAD["ActionLoadLocalScope"]
    end
    
    subgraph "IDA Pro Data Sources"
        FRAME["IDA Stack Frame"]
        NETNODE["Netnode Registry"]
        TYPEINFO["Type Information"]
    end
    
    FD --> SYNC
    FD --> RENAME
    FD --> LOAD
    
    SYNC --> SCOPE
    RENAME --> SCOPE
    LOAD --> SCOPE
    
    SYNC --> FRAME
    RENAME --> NETNODE
    LOAD --> TYPEINFO
    
    SYMDB --> SYNC
    SYMDB --> RENAME
    SYMDB --> LOAD
```

Sources: [yagi/src/yagiaction.cc:13-133]()

## Stack Variable Synchronization

The `ActionSyncStackVar` action ensures that stack-based variables in the decompiled output match the variable names defined in IDA Pro's stack frame analysis. This action operates by iterating through local scope symbols and checking for stack space variables.

### Synchronization Process

```mermaid
sequenceDiagram
    participant Action as "ActionSyncStackVar"
    participant Funcdata as "Funcdata"
    participant ScopeLocal as "ScopeLocal"
    participant SymDB as "Symbol Database"
    participant Logger as "Logger"
    
    Action->>Funcdata: "getScopeLocal()"
    Funcdata-->>Action: "Local scope iterator"
    
    loop "For each symbol in scope"
        Action->>Action: "Check if symbol is in stack space"
        Action->>SymDB: "findStackVar(offset, size)"
        SymDB-->>Action: "Stack variable name (optional)"
        
        alt "Stack variable found"
            Action->>Funcdata: "findHigh(symbolName)"
            Action->>ScopeLocal: "renameSymbol(symbol, newName)"
            Action->>Logger: "Log rename operation"
        end
    end
```

The action queries the symbol database using `findStackVar()` with the variable's stack offset and size to retrieve the corresponding IDA frame variable name. When a match is found, it renames the symbol in the local scope and logs the operation.

Sources: [yagi/src/yagiaction.cc:13-46]()

## Variable Renaming System

The `ActionRenameVar` action applies variable renames stored in IDA's netnode registry system. This action is space-aware and can handle different address spaces including stack and const spaces.

### Rename Operation Flow

```mermaid
graph LR
    subgraph "Input Processing"
        OPS["P-code Operations"]
        ADDR["Operation Address"]
        SPACE["Target Space"]
    end
    
    subgraph "Name Resolution"
        SYMDB["Symbol Database"]
        FINDNAME["findName(addr, space)"]
        NEWNAME["New Variable Name"]
    end
    
    subgraph "Scope Management"
        FINDADDR["findAddr(address, usepoint)"]
        SYMENTRY["Symbol Entry"]
        RENAME["renameSymbol()"]
        LOCK["setAttribute(namelock)"]
    end
    
    OPS --> ADDR
    ADDR --> FINDNAME
    SPACE --> FINDNAME
    FINDNAME --> NEWNAME
    NEWNAME --> FINDADDR
    FINDADDR --> SYMENTRY
    SYMENTRY --> RENAME
    RENAME --> LOCK
```

The action includes special handling for const space variables, which are mapped to stack space for symbol lookup. When a rename is applied, the symbol receives a `namelock` attribute to prevent further automatic renaming.

Sources: [yagi/src/yagiaction.cc:52-82]()

## Local Scope Type Loading

The `ActionLoadLocalScope` action populates the local scope with type information for variables that don't already have symbols defined. This action creates new symbol entries with type constraints but without names, allowing the decompiler to generate appropriate variable names.

### Type Loading Process

```mermaid
flowchart TD
    START["Begin Operation Scan"]
    
    GETOP["Get P-code Operation"]
    FINDTYPE["findType(addr, space, offset)"]
    CHECKEXIST["Check if symbol exists"]
    
    CREATESPACE["Map const → stack space"]
    SETADDR["Set operation address"]
    STACKCHECK{"Is stack space?"}
    
    ADDSYM["addSymbol(name='', type, addr)"]
    TYPELOCK["setAttribute(typelock)"]
    
    NEXT["Next Operation"]
    END["Complete"]
    
    START --> GETOP
    GETOP --> FINDTYPE
    FINDTYPE --> CHECKEXIST
    CHECKEXIST -->|"Type found & no existing symbol"| CREATESPACE
    CREATESPACE --> STACKCHECK
    STACKCHECK -->|"Yes"| SETADDR
    STACKCHECK -->|"No"| ADDSYM
    SETADDR -->|"Clear usepoint"| ADDSYM
    ADDSYM --> TYPELOCK
    TYPELOCK --> NEXT
    CHECKEXIST -->|"No type or symbol exists"| NEXT
    NEXT --> GETOP
    GETOP -->|"All operations processed"| END
```

This action uses the `TypeManager` to resolve type information and creates symbols with `typelock` attributes to preserve type constraints during further decompilation phases.

Sources: [yagi/src/yagiaction.cc:85-133]()

## Integration with YagiArchitecture

Variable management actions operate within the broader `YagiArchitecture` framework and rely on several key components:

```mermaid
graph TB
    subgraph "YagiArchitecture Context"
        ARCH["YagiArchitecture"]
        SYMDB["Symbol Database"]
        TYPEMGR["TypeManager"]
        LOGGER["Logger"]
        SPACES["Address Spaces"]
    end
    
    subgraph "Variable Actions"
        SYNCACTION["ActionSyncStackVar"]
        RENAMEACTION["ActionRenameVar"]
        LOADACTION["ActionLoadLocalScope"]
    end
    
    subgraph "Funcdata Processing"
        FUNCDATA["Funcdata"]
        LOCALSCOPE["ScopeLocal"]
        SYMBOLS["Symbol Entries"]
        TYPES["Type Information"]
    end
    
    ARCH --> SYMDB
    ARCH --> TYPEMGR
    ARCH --> LOGGER
    ARCH --> SPACES
    
    SYNCACTION --> SYMDB
    SYNCACTION --> LOGGER
    RENAMEACTION --> SYMDB
    RENAMEACTION --> SPACES
    LOADACTION --> TYPEMGR
    LOADACTION --> SPACES
    
    SYNCACTION --> LOCALSCOPE
    RENAMEACTION --> LOCALSCOPE
    LOADACTION --> LOCALSCOPE
    
    LOCALSCOPE --> SYMBOLS
    LOCALSCOPE --> TYPES
```

Each action accesses the architecture through static casting from the `Funcdata` object: `static_cast<YagiArchitecture*>(data.getArch())` to obtain references to shared components like the symbol database and type manager.

Sources: [yagi/src/yagiaction.cc:15-16, 54-55, 87-88]()

---

# Page: Architecture-Specific Actions

# Architecture-Specific Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/yagiaction.cc](yagi/src/yagiaction.cc)

</details>



This document covers the specialized actions in Yagi that provide architecture-specific optimizations and enhancements during the decompilation process. These actions extend the base action framework to handle unique characteristics and requirements of specific processor architectures.

For information about the general action system and variable management actions, see [Variable Management Actions](#6.1). For broader architecture support details, see [Architecture Support](#7).

## Overview

Architecture-specific actions in Yagi address unique decompilation challenges that arise from particular processor architectures or execution environments. Unlike general-purpose actions that work across all architectures, these actions are triggered only when decompiling code for their target architecture.

The system currently implements two primary architecture-specific actions:

| Action Class | Target Architecture | Purpose |
|--------------|-------------------|---------|
| `ActionMIPST9Optimization` | MIPS | Optimizes function prologue by setting T9 register |
| `ActionAddeBPFSyscall` | eBPF | Injects comprehensive syscall definitions |

## Action Class Hierarchy

```mermaid
graph TD
    Action["Action (Base Class)"]
    ActionMIPST9["ActionMIPST9Optimization"]
    ActionAddeBPF["ActionAddeBPFSyscall"]
    
    Action --> ActionMIPST9
    Action --> ActionAddeBPF
    
    ActionMIPST9 --> |"apply(Funcdata&)"| MIPSApply["Inject T9 = funcAddr PCODE"]
    ActionAddeBPF --> |"apply(Funcdata&)"| eBPFApply["Register BPF syscalls"]
    
    eBPFApply --> SyscallSpace["syscall address space"]
    MIPSApply --> T9Register["T9 register varnode"]
```

Sources: [yagi/src/yagiaction.cc:136-161](), [yagi/src/yagiaction.cc:164-1467]()

## MIPS T9 Optimization

The `ActionMIPST9Optimization` addresses a MIPS-specific calling convention requirement where the T9 register must contain the address of the current function at function entry. This optimization improves decompilation accuracy by explicitly modeling this architectural constraint.

### Implementation Details

The action inserts a PCODE operation at the beginning of each MIPS function:

```mermaid
sequenceDiagram
    participant Action as "ActionMIPST9Optimization"
    participant Funcdata as "Function Data"
    participant Arch as "YagiArchitecture"
    participant Pcode as "PCODE Engine"
    
    Action->>Funcdata: "apply(data)"
    Action->>Funcdata: "getAddress()"
    Action->>Arch: "getRegister('t9')"
    Action->>Funcdata: "newVarnode(t9Addr)"
    Action->>Funcdata: "newOp(CPUI_COPY)"
    Action->>Pcode: "t9 = funcAddr"
    Action->>Funcdata: "opInsertBegin()"
    Action->>Funcdata: "warningHeader()"
```

The inserted operation: `t9 = funcAddr` (CPUI_COPY input=funcAddr, output=t9)

Sources: [yagi/src/yagiaction.cc:136-161]()

### Technical Implementation

```cpp
// Key steps from ActionMIPST9Optimization::apply()
auto t9Addr = data.getArch()->getDefaultCodeSpace()->getTrans()->getRegister("t9").getAddr();
auto t9Vn = data.newVarnode(addrSize, t9Addr);
auto newPcode = data.newOp(1, funcAddr);
data.opSetOpcode(newPcode, CPUI_COPY);
data.opSetInput(newPcode, data.newConstant(arch->getDefaultCodeSpace()->getAddrSize(), funcAddr.getOffset()), 0);
data.opSetOutput(newPcode, t9Vn);
```

Sources: [yagi/src/yagiaction.cc:144-158]()

## eBPF Syscall Injection

The `ActionAddeBPFSyscall` provides comprehensive syscall support for eBPF (extended Berkeley Packet Filter) programs by injecting over 160 syscall function definitions into the decompiler's symbol space.

### Syscall Categories

The action defines syscalls across several functional categories:

| Category | Examples | Count Range |
|----------|----------|-------------|
| Map Operations | `bpf_map_lookup_elem`, `bpf_map_update_elem` | 0x1-0x3 |
| Probe Functions | `bpf_probe_read`, `bpf_probe_write_user` | 0x4, 0x24 |
| Network/SKB | `bpf_skb_store_bytes`, `bpf_skb_vlan_push` | 0x9-0x2b |
| System Info | `bpf_get_current_pid_tgid`, `bpf_get_numa_node_id` | 0xe-0x2a |
| Socket Operations | `bpf_setsockopt`, `bpf_sk_storage_get` | 0x31-0x6c |

### Syscall Definition Process

```mermaid
graph TD
    Action["ActionAddeBPFSyscall"]
    addSyscall["addSyscall() helper"]
    YagiScope["YagiScope proxy"]
    SyscallSpace["syscall address space"]
    
    Action --> |"for each syscall"| addSyscall
    addSyscall --> |"addFunction()"| YagiScope
    addSyscall --> |"Address(syscall, number)"| SyscallSpace
    addSyscall --> |"setPieces()"| FuncProto["Function Prototype"]
    
    FuncProto --> ReturnType["Return Type"]
    FuncProto --> ParamTypes["Parameter Types"]
    FuncProto --> ParamNames["Parameter Names"]
    FuncProto --> Variadic["Variadic Flag"]
```

Sources: [yagi/src/yagiaction.cc:164-191](), [yagi/src/yagiaction.cc:205-1467]()

### Type System Integration

The action uses predefined type macros for consistent syscall signatures:

```cpp
#define INT arch->types->getBase(8, TYPE_INT)
#define PTR arch->types->getTypePointer(8, arch->types->getTypeVoid(), 8)
#define STR arch->types->getTypePointer(8, arch->types->getBase(1, TYPE_INT), 8)
#define U32 arch->types->getBase(4, TYPE_UINT)
#define U64 arch->types->getBase(8, TYPE_UINT)
```

Sources: [yagi/src/yagiaction.cc:195-204]()

### Example Syscall Definitions

Representative syscall implementations:

```cpp
// bpf_map_lookup_elem(map, key) -> void*
addSyscall(arch, "bpf_map_lookup_elem", 0x1, PTR, Parameters{
    std::make_tuple("map", PTR),
    std::make_tuple("key", PTR)
});

// bpf_trace_printk(fmt, fmt_size, ...) -> int  
addSyscall(arch, "bpf_trace_printk", 0x6, INT, Parameters{
    std::make_tuple("fmt", PTR),
    std::make_tuple("fmt_size", U32)
}, true);  // variadic
```

Sources: [yagi/src/yagiaction.cc:215-247]()

## Integration with Action System

Architecture-specific actions integrate with the broader Yagi action framework through the standard `apply()` interface. They are typically registered and executed during the decompilation pipeline when the target architecture is detected.

```mermaid
graph LR
    YagiArch["YagiArchitecture"]
    ActionSys["Action System"]
    MIPSAction["ActionMIPST9Optimization"]
    eBPFAction["ActionAddeBPFSyscall"]
    
    YagiArch --> |"performActions()"| ActionSys
    ActionSys --> |"if MIPS"| MIPSAction
    ActionSys --> |"if eBPF"| eBPFAction
    
    MIPSAction --> |"modify"| Funcdata1["Function PCODE"]
    eBPFAction --> |"populate"| SyscallDB["Syscall Database"]
```

These actions enhance the decompilation process by providing architecture-specific knowledge that general-purpose actions cannot address, resulting in more accurate and readable decompiled output for specialized architectures.

Sources: [yagi/src/yagiaction.cc:1-1468]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)
- [tests/MIPS_payload_32bits_test.cc](tests/MIPS_payload_32bits_test.cc)
- [tests/Sparc_payload_32bits_test.cc](tests/Sparc_payload_32bits_test.cc)

</details>



This document covers Yagi's multi-architecture support system, which enables the Ghidra decompiler to work with binaries from various processor architectures. The architecture support is implemented through Sleigh language definitions that describe processor instruction sets and semantics.

For information about architecture-specific actions and optimizations, see [Architecture-Specific Actions](#6.2). For details about the core decompilation process, see [Core Decompilation Engine](#3).

## Sleigh Language System

Yagi leverages Ghidra's Sleigh language system to provide processor-independent decompilation. Sleigh is a domain-specific language that describes processor instruction semantics, allowing the decompiler to understand how different architectures execute code.

```mermaid
graph TB
    subgraph "Sleigh Compilation Process"
        SLASPEC[".slaspec files<br/>(Architecture Definitions)"]
        SLEIGHC["sleighc<br/>(Sleigh Compiler)"]
        SLA[".sla files<br/>(Compiled Languages)"]
    end
    
    subgraph "Core Sleigh Libraries"
        LIBSLEIGH["libsleigh<br/>(Sleigh Runtime)"]
        LIBBASE["libbase<br/>(Base Components)"]
        SLEIGHARCH["sleigh_arch.cc"]
        SLGHSYMBOL["slghsymbol.cc"]
    end
    
    subgraph "Yagi Integration"
        YAGIARCH["YagiArchitecture"]
        SLEIGHARCHCLASS["SleighArchitecture"]
        GHIDRADECOMP["GhidraDecompiler"]
    end
    
    SLASPEC --> SLEIGHC
    SLEIGHC --> SLA
    
    LIBBASE --> LIBSLEIGH
    SLEIGHARCH --> LIBSLEIGH
    SLGHSYMBOL --> LIBSLEIGH
    
    SLA --> YAGIARCH
    LIBSLEIGH --> SLEIGHARCHCLASS
    SLEIGHARCHCLASS --> YAGIARCH
    YAGIARCH --> GHIDRADECOMP
```

**Sleigh Language Compilation Process**

Sources: [ghidra/CMakeLists.txt:71-82](), [ghidra/CMakeLists.txt:142-145]()

## Supported Architectures

Yagi supports a comprehensive range of processor architectures through their respective Sleigh language definitions. Each architecture includes support for different variants (endianness, bit width) where applicable.

| Architecture | Variants | Sleigh Files | Build Targets |
|--------------|----------|--------------|---------------|
| **x86** | 32-bit, 64-bit | `x86.slaspec`, `x86-64.slaspec` | `sla_x86`, `sla_x86_64` |
| **ARM** | 32-bit BE/LE | `ARM7_be.slaspec`, `ARM7_le.slaspec` | `sla_ARM_BE`, `sla_ARM_LE` |
| **AArch64** | 64-bit BE/LE | `AARCH64.slaspec`, `AARCH64BE.slaspec` | `sla_AARCH64_LE`, `sla_AARCH64_BE` |
| **PowerPC** | 32/64-bit BE/LE | `ppc_32_be.slaspec`, `ppc_32_le.slaspec`, `ppc_64_be.slaspec`, `ppc_64_le.slaspec` | `sla_PPC_BE_32`, `sla_PPC_LE_32`, `sla_PPC_BE_64`, `sla_PPC_LE_64` |
| **MIPS** | 32/64-bit BE/LE | `mips32be.slaspec`, `mips32le.slaspec`, `mips64be.slaspec`, `mips64le.slaspec` | `sla_MIPS_BE_32`, `sla_MIPS_LE_32`, `sla_MIPS_BE_64`, `sla_MIPS_LE_64` |
| **SPARC** | 32-bit, 64-bit | `SparcV9_32.slaspec`, `SparcV9_64.slaspec` | `sla_SPARC_32`, `sla_SPARC_64` |
| **AVR** | 8-bit, 32-bit, XMega | `avr8.slaspec`, `avr32a.slaspec`, `avr8xmega.slaspec` | `sla_ATMEL_8`, `sla_ATMEL_32`, `sla_ATMEL_8_XMEGA` |
| **6502** | 8-bit | `6502.slaspec` | `sla_6502` |
| **Z80** | 8-bit | `z80.slaspec` | `sla_Z80` |
| **eBPF** | Extended BPF | `eBPF.slaspec` | `sla_eBPF` |

Sources: [ghidra/CMakeLists.txt:159-315]()

## Build System Integration

The CMake build system handles the compilation of Sleigh language definitions and their integration into the plugin distribution. The `SLA_TARGET` macro automates the process of compiling `.slaspec` files into `.sla` binary files.

```mermaid
graph LR
    subgraph "Build Dependencies"
        BISON["Bison<br/>(Parser Generator)"]
        FLEX["Flex<br/>(Lexer Generator)"]
        GHIDRASRC["ghidra/ghidra<br/>(Submodule)"]
    end
    
    subgraph "Compilation Targets"
        SLEIGHC_BUILD["sleighc<br/>(Executable)"]
        SLA_TARGETS["SLA_TARGET<br/>(Macro)"]
    end
    
    subgraph "Generated Files"
        XMLY["xml.cpp<br/>(from xml.y)"]
        SLGHPARSE["slghparse.cpp<br/>(from slghparse.y)"]
        SLGHSCAN["slghscan.cpp<br/>(from slghscan.l)"]
    end
    
    subgraph "Installation"
        PLUGINS_DIR["plugins/Ghidra/Processors/"]
        SLA_FILES[".sla files"]
        LANG_DIRS["Language directories"]
    end
    
    BISON --> XMLY
    BISON --> SLGHPARSE
    FLEX --> SLGHSCAN
    GHIDRASRC --> SLEIGHC_BUILD
    
    SLEIGHC_BUILD --> SLA_TARGETS
    SLA_TARGETS --> SLA_FILES
    SLA_FILES --> PLUGINS_DIR
    LANG_DIRS --> PLUGINS_DIR
```

**Architecture Build and Installation Flow**

The build process follows this pattern for each architecture:

1. **Source Directory Installation**: Processor directories are copied from Ghidra source
2. **Sleigh Compilation**: `.slaspec` files are compiled to `.sla` files using `sleighc`
3. **Binary Installation**: Compiled `.sla` files are installed to the appropriate language directories

Sources: [ghidra/CMakeLists.txt:89-92](), [ghidra/CMakeLists.txt:154-156]()

## Architecture Detection and Configuration

Yagi includes sophisticated architecture detection capabilities that automatically determine the target processor, endianness, and calling conventions from IDA Pro's analysis.

```mermaid
graph TB
    subgraph "Architecture Detection"
        IDA_INFO["IDA Database Info"]
        COMPUTE_COMPILER["compute_compiler()<br/>(Function)"]
        ARCH_STRING["Architecture String<br/>(e.g., 'x86:LE:32:default')"]
    end
    
    subgraph "Compiler Detection"
        MSVC_DETECT["MSVC Detection"]
        GCC_DETECT["GCC Detection"]
        CALLING_CONV["Calling Convention<br/>(__stdcall, __cdecl, etc.)"]
    end
    
    subgraph "Architecture Configuration"
        YAGI_ARCH["YagiArchitecture<br/>(Constructor)"]
        SLEIGH_LOAD["Sleigh Language Load"]
        DECOMP_CONTEXT["Decompiler Context"]
    end
    
    IDA_INFO --> COMPUTE_COMPILER
    COMPUTE_COMPILER --> ARCH_STRING
    COMPUTE_COMPILER --> MSVC_DETECT
    COMPUTE_COMPILER --> GCC_DETECT
    
    MSVC_DETECT --> CALLING_CONV
    GCC_DETECT --> CALLING_CONV
    
    ARCH_STRING --> YAGI_ARCH
    CALLING_CONV --> YAGI_ARCH
    YAGI_ARCH --> SLEIGH_LOAD
    SLEIGH_LOAD --> DECOMP_CONTEXT
```

**Architecture Detection and Configuration Process**

Sources: Referenced in test files [tests/Sparc_payload_32bits_test.cc:26](), [tests/MIPS_payload_32bits_test.cc:29]()

## Architecture-Specific Features

Several architectures have specialized handling and optimization features:

### Windows Control Flow Guard (CFG)
For x86/x64 Windows binaries, Yagi can detect and handle Control Flow Guard protection mechanisms. See [Control Flow Guard Support](#7.2) for detailed information.

### MIPS T9 Register Optimization
MIPS architectures include specific optimizations for the T9 register, which is used in position-independent code for function addressing.

### eBPF Syscall Injection
The eBPF architecture support includes specialized actions for handling system call mechanisms specific to the extended Berkeley Packet Filter virtual machine.

```mermaid
graph TB
    subgraph "Architecture-Specific Actions"
        MIPS_T9["ActionMIPST9Optimization<br/>(MIPS only)"]
        CFG_PATCH["Windows CFG Patching<br/>(x86/x64 only)"]
        EBPF_SYS["ActionAddeBPFSyscall<br/>(eBPF only)"]
    end
    
    subgraph "Generic Actions"
        SYNC_STACK["ActionSyncStackVar"]
        RENAME_VAR["ActionRenameVar"]
        LOAD_SCOPE["ActionLoadLocalScope"]
    end
    
    subgraph "Architecture Detection"
        ARCH_CHECK["Architecture Check"]
    end
    
    ARCH_CHECK --> MIPS_T9
    ARCH_CHECK --> CFG_PATCH
    ARCH_CHECK --> EBPF_SYS
    
    MIPS_T9 --> SYNC_STACK
    CFG_PATCH --> RENAME_VAR
    EBPF_SYS --> LOAD_SCOPE
```

**Architecture-Specific Action Selection**

Sources: Referenced in context diagrams and architecture support matrix

## Testing Architecture Support

Yagi includes comprehensive testing for each supported architecture using binary payloads that exercise different instruction patterns and calling conventions.

### Test Structure
Each architecture has dedicated test files that:
- Load architecture-specific binary payloads
- Configure the `YagiArchitecture` with the appropriate Sleigh language string
- Execute decompilation and verify output correctness
- Test both with and without type information

### Example Architecture Strings
The test files demonstrate the format used for architecture identification:
- `"sparc:BE:32:default"` - 32-bit big-endian SPARC
- `"MIPS:BE:32:default"` - 32-bit big-endian MIPS
- `"x86:LE:32:default"` - 32-bit little-endian x86
- `"AARCH64:LE:64:default"` - 64-bit little-endian AArch64

Sources: [tests/Sparc_payload_32bits_test.cc:26](), [tests/MIPS_payload_32bits_test.cc:29]()

---

# Page: Supported Architectures

# Supported Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra/CMakeLists.txt](ghidra/CMakeLists.txt)

</details>



This document provides a comprehensive overview of the processor architectures supported by Yagi through Ghidra's Sleigh language framework. It covers the complete list of supported architectures, their Sleigh language definitions, and the compilation process that enables multi-architecture decompilation capabilities.

For information about architecture-specific optimization actions, see [Architecture-Specific Actions](#6.2). For details about the overall architecture support system, see [Architecture Support](#7).

## Architecture Support Framework

Yagi leverages Ghidra's Sleigh language framework to provide comprehensive multi-architecture support. Each processor architecture is defined through Sleigh specification files (`.slaspec`) that are compiled into binary Sleigh language files (`.sla`) during the build process.

### Sleigh Compilation Pipeline

The following diagram illustrates how architecture definitions flow through the build system:

**Sleigh Language Compilation Process**
```mermaid
graph TB
    subgraph "Source Definitions"
        SLASPEC["*.slaspec files"]
        GHIDRAPROC["ghidra/Ghidra/Processors/*/data/languages/"]
        EBPFPROC["eBPF-for-Ghidra/data/languages/"]
    end
    
    subgraph "Build System"
        SLEIGHC["sleighc executable"]
        SLATARGET["SLA_TARGET() CMake macro"]
        BISON["BISON parser"]
        FLEX["FLEX lexer"]
    end
    
    subgraph "Compiled Output"
        SLEIGHDIR["CMAKE_BINARY_DIR/sleigh/"]
        SLAFILES["*.sla binary files"]
        INSTALL["plugins/Ghidra/Processors/*/"]
    end
    
    subgraph "Runtime Usage"
        YAGIARCH["YagiArchitecture"]
        SLEIGHARCH["SleighArchitecture"]
        DECOMPILER["GhidraDecompiler"]
    end
    
    SLASPEC --> SLATARGET
    GHIDRAPROC --> SLATARGET
    EBPFPROC --> SLATARGET
    
    SLATARGET --> SLEIGHC
    BISON --> SLEIGHC
    FLEX --> SLEIGHC
    
    SLEIGHC --> SLAFILES
    SLAFILES --> SLEIGHDIR
    SLEIGHDIR --> INSTALL
    
    INSTALL --> YAGIARCH
    YAGIARCH --> SLEIGHARCH
    SLEIGHARCH --> DECOMPILER
```

Sources: [ghidra/CMakeLists.txt:154-315]()

## Complete Architecture Support Matrix

The following table details all supported processor architectures with their corresponding Sleigh specifications and build targets:

| Architecture | Variants | Sleigh Spec Files | Build Targets | Install Location |
|--------------|----------|-------------------|---------------|------------------|
| **x86** | 32-bit, 64-bit | `x86.slaspec`, `x86-64.slaspec` | `sla_x86`, `sla_x86_64` | `x86/data/languages/` |
| **ARM** | ARMv7 BE/LE | `ARM7_be.slaspec`, `ARM7_le.slaspec` | `sla_ARM_BE`, `sla_ARM_LE` | `ARM/data/languages/` |
| **AArch64** | 64-bit BE/LE | `AARCH64.slaspec`, `AARCH64BE.slaspec` | `sla_AARCH64_LE`, `sla_AARCH64_BE` | `AARCH64/data/languages/` |
| **PowerPC** | 32/64-bit BE/LE | `ppc_32_le.slaspec`, `ppc_64_le.slaspec`, `ppc_32_be.slaspec`, `ppc_64_be.slaspec` | `sla_PPC_LE_32`, `sla_PPC_LE_64`, `sla_PPC_BE_32`, `sla_PPC_BE_64` | `PowerPC/data/languages/` |
| **MIPS** | 32/64-bit BE/LE | `mips32le.slaspec`, `mips32be.slaspec`, `mips64le.slaspec`, `mips64be.slaspec` | `sla_MIPS_LE_32`, `sla_MIPS_BE_32`, `sla_MIPS_LE_64`, `sla_MIPS_BE_64` | `MIPS/data/languages/` |
| **SPARC** | V9 32/64-bit | `SparcV9_32.slaspec`, `SparcV9_64.slaspec` | `sla_SPARC_32`, `sla_SPARC_64` | `Sparc/data/languages/` |
| **Atmel AVR** | 8-bit, 32-bit, 8-bit XMega | `avr8.slaspec`, `avr32a.slaspec`, `avr8xmega.slaspec` | `sla_ATMEL_8`, `sla_ATMEL_32`, `sla_ATMEL_8_XMEGA` | `Atmel/data/languages/` |
| **MOS 6502** | 8-bit | `6502.slaspec` | `sla_6502` | `6502/data/languages/` |
| **Zilog Z80** | 8-bit | `z80.slaspec` | `sla_Z80` | `Z80/data/languages/` |
| **eBPF** | 64-bit | `eBPF.slaspec` | `sla_eBPF` | `eBPF-for-Ghidra/data/languages/` |

Sources: [ghidra/CMakeLists.txt:159-315]()

## Architecture Support Infrastructure

The build system integrates multiple components to enable comprehensive architecture support:

**Architecture Support Dependencies and Libraries**
```mermaid
graph TB
    subgraph "Core Libraries"
        LIBBASE["libbase"]
        LIBSLEIGH["libsleigh"]
        LIBDECOMP["libdecomp"]
    end
    
    subgraph "Sleigh Compiler Components"
        SLEIGHLIB["SLEIGH_COMPILER_LIB"]
        SLEIGHSRC["SLEIGH_COMPILER_SOURCE"]
        SLEIGHEXE["sleighc executable"]
    end
    
    subgraph "Parser Generation"
        XMLBISON["xml.y -> xml.cpp"]
        PCODEBISON["pcodeparse.y -> pcodeparse.cpp"]
        GRAMMARBISON["grammar.y -> grammar.cpp"]
        SLGHBISON["slghparse.y -> slghparse.cpp"]
        SLGHFLEX["slghscan.l -> slghscan.cpp"]
    end
    
    subgraph "Sleigh Source Files"
        SLEIGHARCH["sleigh_arch.cc"]
        SLEIGHBASE["sleighbase.cc"]
        SEMANTICS["semantics.cc"]
        SLGHSYMBOL["slghsymbol.cc"]
        CONTEXT["context.cc"]
    end
    
    XMLBISON --> LIBBASE
    PCODEBISON --> LIBSLEIGH
    GRAMMARBISON --> LIBSLEIGH
    SLGHBISON --> LIBSLEIGH
    SLGHFLEX --> LIBSLEIGH
    
    SLEIGHARCH --> SLEIGHLIB
    SLEIGHBASE --> SLEIGHLIB
    SEMANTICS --> SLEIGHLIB
    SLGHSYMBOL --> SLEIGHLIB
    CONTEXT --> SLEIGHLIB
    
    SLEIGHLIB --> LIBSLEIGH
    SLEIGHSRC --> SLEIGHEXE
    
    LIBBASE --> LIBSLEIGH
    LIBBASE --> SLEIGHEXE
    LIBSLEIGH --> SLEIGHEXE
    LIBSLEIGH --> LIBDECOMP
    LIBBASE --> LIBDECOMP
```

Sources: [ghidra/CMakeLists.txt:71-152]()

## Build Configuration Details

### Compiler and Parser Requirements

The Sleigh language compilation process requires specific build tools:

- **BISON**: Required for parsing `.y` grammar files into C++ parsers
- **FLEX**: Required for generating lexical analyzers from `.l` specification files
- **CMake**: Orchestrates the build process through the `SLA_TARGET` macro

### SLA_TARGET Build Macro

The build system uses a custom `SLA_TARGET` CMake macro to compile each architecture's Sleigh specification. This macro:

1. Invokes the `sleighc` compiler on the `.slaspec` source file
2. Generates the corresponding `.sla` binary language definition
3. Places output files in the `CMAKE_BINARY_DIR/sleigh/` directory
4. Configures installation to the appropriate processor-specific directory

### Installation Structure

Compiled Sleigh files are installed with the following directory structure:
```
plugins/Ghidra/Processors/
├── x86/data/languages/
├── ARM/data/languages/
├── AARCH64/data/languages/
├── PowerPC/data/languages/
├── MIPS/data/languages/
├── Sparc/data/languages/
├── Atmel/data/languages/
├── 6502/data/languages/
├── Z80/data/languages/
└── eBPF-for-Ghidra/data/languages/
```

Sources: [ghidra/CMakeLists.txt:161-315]()

## Architecture-Specific Features

### Endianness Support

Most modern architectures support both big-endian and little-endian variants:

- **ARM**: `ARM7_be.sla`, `ARM7_le.sla`
- **AArch64**: `AARCH64.sla` (LE), `AARCH64BE.sla` (BE)
- **PowerPC**: Separate specifications for 32/64-bit and BE/LE combinations
- **MIPS**: Complete matrix of 32/64-bit and BE/LE variants

### Specialized Architectures

Several architectures receive specialized treatment:

- **eBPF**: Sourced from external `eBPF-for-Ghidra` submodule with dedicated syscall injection actions
- **Atmel AVR**: Multiple variants including standard AVR8, AVR32, and XMega extensions
- **SPARC**: Implements SPARC V9 architecture for both 32-bit and 64-bit modes

### Legacy and Embedded Support

Yagi includes support for historical and embedded processor architectures:

- **MOS 6502**: Classic 8-bit processor used in early personal computers
- **Zilog Z80**: Popular 8-bit processor from the microcomputer era
- **Atmel AVR**: Modern 8-bit and 32-bit microcontroller families

Sources: [ghidra/CMakeLists.txt:268-315]()

---

# Page: Control Flow Guard Support

# Control Flow Guard Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/x86_payload_64bits_cfg.cc](tests/x86_payload_64bits_cfg.cc)
- [yagi/include/typemanager.hh](yagi/include/typemanager.hh)
- [yagi/include/yagiarchitecture.hh](yagi/include/yagiarchitecture.hh)
- [yagi/src/yagirule.cc](yagi/src/yagirule.cc)

</details>



This document covers Yagi's support for Windows Control Flow Guard (CFG) detection and patching during decompilation. CFG is a Windows security mitigation that wraps indirect function calls with validation dispatchers, and Yagi provides specialized handling to improve decompilation readability by unwrapping these calls.

For information about other architecture-specific optimizations, see [Architecture-Specific Actions](#6.2). For general architecture support details, see [Supported Architectures](#7.1).

## Overview

Windows Control Flow Guard is a security feature that prevents certain types of memory corruption exploits by validating indirect call targets at runtime. When CFG is enabled, the compiler wraps indirect function calls with dispatcher functions that verify the target address before making the actual call.

During decompilation, these CFG wrappers can obscure the original program logic, making the decompiled code harder to understand. Yagi addresses this by detecting CFG patterns and unwrapping them to restore the original indirect call semantics.

```mermaid
graph TD
    subgraph "Original Code"
        A["Indirect Call"] --> B["call rax"]
    end
    
    subgraph "CFG Protected Code"
        C["CFG Wrapper Call"] --> D["call [guard_dispatch_icall_fptr]"]
        D --> E["CFG Validation"]
        E --> F["Actual Target Call"]
    end
    
    subgraph "Yagi Processing"
        G["RuleWindowsControlFlowGuard"] --> H["Detect CFG Pattern"]
        H --> I["Replace Wrapper with Register"]
        I --> J["Restored Indirect Call"]
    end
    
    C --> G
    J --> A
```

**CFG Detection and Unwrapping Process**

Sources: [yagi/src/yagirule.cc:1-38](), [tests/x86_payload_64bits_cfg.cc:1-86]()

## RuleWindowsControlFlowGuard Implementation

The CFG support is implemented through the `RuleWindowsControlFlowGuard` class, which extends Ghidra's rule system to detect and patch CFG-protected indirect calls.

### Core Detection Logic

The rule operates on indirect call operations (`CPUI_CALLIND`) and performs the following steps:

1. **Pattern Matching**: Identifies indirect calls that target CFG wrapper functions
2. **Symbol Resolution**: Verifies that the call target matches a known CFG wrapper symbol name
3. **Varnode Replacement**: Replaces the constant space varnode with a register varnode to restore the original call semantics

```mermaid
flowchart LR
    A["PcodeOp CPUI_CALLIND"] --> B["getIn(0)->getAddr()"]
    B --> C["findContainer()"]
    C --> D{"Symbol matches CFG wrapper?"}
    D -->|Yes| E["Replace with RAX register"]
    D -->|No| F["No modification"]
    E --> G["Generate warning"]
    G --> H["Continue decompilation"]
```

**CFG Rule Processing Flow**

The implementation in `RuleWindowsControlFlowGuard::applyOp()` performs the actual patching:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Get address size from architecture | [yagi/src/yagirule.cc:17]() |
| 2 | Find symbol container for call target | [yagi/src/yagirule.cc:19]() |
| 3 | Check if symbol matches CFG wrapper name | [yagi/src/yagirule.cc:24]() |
| 4 | Create RAX register varnode | [yagi/src/yagirule.cc:26-30]() |
| 5 | Replace call input with register | [yagi/src/yagirule.cc:32]() |
| 6 | Generate user warning | [yagi/src/yagirule.cc:33]() |

Sources: [yagi/src/yagirule.cc:9-37]()

## Integration with Action System

The CFG rule integrates with Yagi's extensible action system through the extra rule pool mechanism. It is added to the architecture's rule processing pipeline as an additional transformation rule.

```mermaid
graph TB
    subgraph "YagiArchitecture Rule Processing"
        A["extra_pool_rules"] --> B["RuleWindowsControlFlowGuard"]
        C["Rule Registration"] --> A
        D["performActions()"] --> E["Process all rules"]
        E --> B
    end
    
    subgraph "Rule Configuration"
        F["Rule Name"] --> G["analysis"]
        H["CFG Wrapper Symbol"] --> I["guard_dispatch_icall_fptr"]
        G --> B
        I --> B
    end
    
    subgraph "Rule Execution"
        B --> J["getOpList()"]
        J --> K["CPUI_CALLIND operations"]
        K --> L["applyOp()"]
        L --> M["CFG Pattern Detection"]
        M --> N["Varnode Replacement"]
    end
```

**CFG Rule Integration Architecture**

The rule is configured with two key parameters:
- **Rule Name**: Identifies the rule within the action system (typically "analysis")
- **CFG Wrapper Symbol**: The symbol name to detect (e.g., "guard_dispatch_icall_fptr")

Sources: [tests/x86_payload_64bits_cfg.cc:65-66](), [yagi/src/yagirule.cc:9-12]()

## Configuration and Usage

### Rule Registration

CFG support is enabled by adding the `RuleWindowsControlFlowGuard` to the architecture's extra rule pool:

```cpp
arch->extra_pool_rules.push_back(
    new yagi::RuleWindowsControlFlowGuard("analysis", "guard_dispatch_icall_fptr")
);
```

### Supported CFG Wrapper Symbols

The rule can be configured to detect different CFG wrapper function names commonly used by Windows:

| Symbol Name | Description | Usage Context |
|-------------|-------------|---------------|
| `guard_dispatch_icall_fptr` | Standard CFG dispatcher | Most common CFG implementation |
| Custom wrapper names | User-defined dispatchers | Specialized or custom CFG implementations |

### Architecture Requirements

CFG support requires:
- **x86/x86_64 architecture**: Currently implemented for Intel architectures
- **Windows target**: CFG is a Windows-specific security feature  
- **Symbol information**: Accurate symbol resolution for wrapper detection
- **Register mapping**: Access to RAX register definition for replacement

Sources: [tests/x86_payload_64bits_cfg.cc:31-33](), [tests/x86_payload_64bits_cfg.cc:65-66]()

## Testing and Validation

### Test Coverage

The CFG functionality is validated through comprehensive unit tests that simulate real-world CFG-protected binaries:

```mermaid
graph LR
    subgraph "Test Setup"
        A["Mock Architecture"] --> B["x86:LE:64:default:windows"]
        C["Mock Symbol Factory"] --> D["guard_dispatch_icall_fptr symbol"]
        E["Test Payload"] --> F["CFG-protected assembly"]
    end
    
    subgraph "Test Execution"
        G["Add CFG Rule"] --> H["Initialize Architecture"]
        H --> I["Perform Actions"]
        I --> J["Generate C Code"]
    end
    
    subgraph "Validation"
        K["Check Output"] --> L["Verify CFG Warning"]
        L --> M["Validate Register Usage"] 
        M --> N["Confirm Code Readability"]
    end
    
    A --> G
    D --> G
    F --> G
    J --> K
```

**CFG Test Architecture**

The test validates that:
- CFG patterns are correctly detected in the binary payload
- Wrapper calls are successfully replaced with register-based calls
- Appropriate warnings are generated for user awareness
- The resulting decompiled code maintains logical flow

Sources: [tests/x86_payload_64bits_cfg.cc:27-86]()

### Expected Output

When CFG patching is successful, users will see:
- **Warning message**: "Yagi : Control Flow Guard patching" in the decompiled output
- **Simplified calls**: Indirect calls through registers instead of complex wrapper functions
- **Improved readability**: Cleaner control flow in the decompiled C code

The test case demonstrates this transformation from CFG-obfuscated assembly to readable C code with proper indirect call semantics restored.

Sources: [tests/x86_payload_64bits_cfg.cc:85](), [yagi/src/yagirule.cc:33]()

---

# Page: Output and Display

# Output and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/print.cc](yagi/src/print.cc)

</details>



This document covers Yagi's sophisticated output formatting and display system that renders decompiled C code with syntax highlighting in IDA Pro. The system translates Ghidra's decompilation output into color-coded text that integrates seamlessly with IDA's user interface conventions.

For information about the core decompilation process that generates the code being formatted, see [Core Decompilation Engine](#3). For details about user interface integration, see [User Interface and Interaction](#4.1).

## Color-Coded C Code Generation

Yagi implements a comprehensive color-coding system that applies IDA Pro's standard color scheme to decompiled C code. The system uses escape sequences to embed color information directly into the output text, allowing IDA to render syntax-highlighted code that matches user expectations.

### IDA Color Code Integration

The color system maps Ghidra's syntax highlighting categories to IDA Pro's predefined color constants. These constants follow IDA's internal color scheme conventions:

| Color Constant | Purpose | IDA Usage |
|---|---|---|
| `COLOR_KEYWORD` | C keywords, operators, punctuation | Reserved words like `if`, `while`, braces |
| `COLOR_IMPNAME` | Imported function names | External library functions |
| `COLOR_DSTR` | String constants | String literals in code |
| `COLOR_DREF` | Variable references | Local and global variable names |
| `COLOR_RPTCMT` | Comments and type information | Code comments and type annotations |

The escape sequence protocol uses special characters to delimit color regions:
- `COLOR_ON` (\1) followed by color code starts coloring
- `COLOR_OFF` (\2) followed by color code ends coloring  
- `COLOR_ESC` (\3) escapes literal \1 and \2 characters
- `COLOR_INV` (\4) inverts foreground/background colors

Sources: [yagi/src/print.cc:7-58]()

### Print Architecture Overview

```mermaid
graph TB
    subgraph "Ghidra Decompiler Output"
        FuncData["Funcdata"]
        PcodeOp["PcodeOp"]
        Varnode["Varnode"]
        Datatype["Datatype"]
    end
    
    subgraph "Yagi Print System"
        IdaPrintCapability["IdaPrintCapability"]
        IdaPrint["IdaPrint"]
        IdaEmit["IdaEmit"]
        EmitColorGuard["EmitColorGuard"]
    end
    
    subgraph "IDA Pro Display"
        ColoredText["Colored C Code"]
        IdaViewer["IDA Custom Viewer"]
    end
    
    FuncData --> IdaPrint
    PcodeOp --> IdaEmit
    Varnode --> IdaEmit
    Datatype --> IdaEmit
    
    IdaPrintCapability --> IdaPrint
    IdaPrint --> IdaEmit
    IdaEmit --> EmitColorGuard
    
    EmitColorGuard --> ColoredText
    ColoredText --> IdaViewer
    
    style IdaPrint fill:#e1f5fe
    style IdaEmit fill:#f3e5f5
    style EmitColorGuard fill:#e8f5e8
```

The print architecture follows a layered design where `IdaPrintCapability` registers the print language, `IdaPrint` serves as the main interface extending Ghidra's `PrintC`, and `IdaEmit` handles the low-level text emission with color codes.

Sources: [yagi/src/print.cc:64-91]()

## Print Language Implementation

### IdaPrintCapability Registration

The `IdaPrintCapability` class registers Yagi's custom C language printer with Ghidra's architecture system. This singleton instance automatically registers itself during static initialization:

```mermaid
graph LR
    StaticInit["Static Initialization"]
    IdaPrintCapability["IdaPrintCapability::inst"]
    ArchRegister["Architecture Registration"]
    BuildLanguage["buildLanguage()"]
    IdaPrint["IdaPrint Instance"]
    
    StaticInit --> IdaPrintCapability
    IdaPrintCapability --> ArchRegister
    ArchRegister --> BuildLanguage
    BuildLanguage --> IdaPrint
    
    style IdaPrintCapability fill:#e1f5fe
```

The capability uses the identifier `"yagi-c-language"` and is not set as the default language, allowing it to coexist with other print languages in the Ghidra ecosystem.

Sources: [yagi/src/print.cc:64-77]()

### IdaPrint Class Structure

The `IdaPrint` class extends Ghidra's `PrintC` to provide IDA-specific formatting. It instantiates an `IdaEmit` object as its emission engine and configures it with appropriate formatting parameters:

| Configuration | Value | Purpose |
|---|---|---|
| Max Line Size | 400 characters | Prevents overly long lines in IDA's display |
| Emission Engine | `IdaEmit` | Handles color-coded text output |
| Language Name | `"yagi-c-language"` | Identifies the print language |

Sources: [yagi/src/print.cc:80-91]()

## Color Application System

### EmitColorGuard RAII Pattern

The color application system uses the RAII (Resource Acquisition Is Initialization) pattern through the `EmitColorGuard` class. This ensures that color codes are properly paired and prevents color bleeding between different syntax elements:

```mermaid
sequenceDiagram
    participant Code as "Calling Code"
    participant Guard as "EmitColorGuard"
    participant Emitter as "IdaEmit"
    participant Output as "Text Output"
    
    Code->>Guard: "EmitColorGuard(emitter, COLOR_KEYWORD)"
    Guard->>Emitter: "startColorTag(COLOR_KEYWORD)"
    Emitter->>Output: "\\1\\x20" 
    Note over Output: Color ON + Keyword Color
    
    Code->>Emitter: "print('if')"
    Emitter->>Output: "if"
    
    Code->>Guard: "~EmitColorGuard()"
    Guard->>Emitter: "endColorTag(COLOR_KEYWORD)"
    Emitter->>Output: "\\2\\x20"
    Note over Output: Color OFF + Keyword Color
```

This pattern guarantees that every color start tag has a corresponding end tag, even if exceptions occur during text emission.

Sources: [yagi/src/print.cc:243-294]()

### Syntax Element Color Mapping

The `EmitColorGuard` constructor maps Ghidra's generic syntax highlighting categories to specific IDA color codes:

```mermaid
graph TB
    subgraph "Ghidra Syntax Categories"
        KeywordColor["keyword_color"]
        CommentColor["comment_color"]
        TypeColor["type_color"]
        FuncnameColor["funcname_color"]
        VarColor["var_color"]
        ConstColor["const_color"]
        ParamColor["param_color"]
        GlobalColor["global_color"]
        NoColor["no_color"]
    end
    
    subgraph "IDA Color Constants"
        ColorKeyword["COLOR_KEYWORD"]
        ColorRptcmt["COLOR_RPTCMT"]
        ColorDefault["COLOR_DEFAULT"]
        ColorDref["COLOR_DREF"]
    end
    
    KeywordColor --> ColorKeyword
    CommentColor --> ColorRptcmt
    TypeColor --> ColorRptcmt
    FuncnameColor --> ColorDefault
    VarColor --> ColorDref
    ConstColor --> ColorKeyword
    ParamColor --> ColorDefault
    GlobalColor --> ColorDefault
    NoColor --> ColorDefault
```

This mapping ensures consistent visual representation across different types of code elements while maintaining compatibility with IDA's color scheme.

Sources: [yagi/src/print.cc:250-288]()

## Specialized Syntax Handling

### Variable and Function Name Processing

The system provides specialized handling for different types of identifiers, particularly imported symbols and string literals:

| Element Type | Detection Method | Color Applied |
|---|---|---|
| Imported Functions | Prefix with `SymbolInfo::IMPORT_PREFIX` | `COLOR_IMPNAME` |
| String Literals | Starts with `"` or `'` | `COLOR_DSTR` |
| Unicode Strings | Starts with `L"` or `L'` | `COLOR_DSTR` |
| Regular Variables | Default case | Based on syntax highlight category |

The import prefix detection strips the prefix before display while applying the appropriate import color, allowing users to distinguish between local and external symbols.

Sources: [yagi/src/print.cc:140-201]()

### C Syntax Token Handling

The `print` method includes special handling for common C syntax tokens, automatically applying keyword coloring to structural elements:

```mermaid
graph LR
    Token["Input Token"]
    Check["Check First Character"]
    Brace1["{"]
    Brace2["}"]
    Semicolon[";"]
    Comma[","]
    Keyword["Apply COLOR_KEYWORD"]
    Default["Use Provided Color"]
    
    Token --> Check
    Check --> Brace1
    Check --> Brace2
    Check --> Semicolon
    Check --> Comma
    Check --> Default
    
    Brace1 --> Keyword
    Brace2 --> Keyword
    Semicolon --> Keyword
    Comma --> Keyword
```

This automatic categorization ensures consistent formatting of structural C elements without requiring explicit classification from the decompiler.

Sources: [yagi/src/print.cc:217-233]()

### Output Integration Flow

```mermaid
sequenceDiagram
    participant Decompiler as "GhidraDecompiler"
    participant PrintLang as "IdaPrint"
    participant Emitter as "IdaEmit"
    participant Guard as "EmitColorGuard"
    participant IDA as "IDA Pro Viewer"
    
    Decompiler->>PrintLang: "Generate C code"
    PrintLang->>Emitter: "tagVariable('myvar', var_color, vn, op)"
    Emitter->>Guard: "EmitColorGuard(COLOR_DREF)"
    Guard->>Emitter: "startColorTag(COLOR_DREF)"
    Emitter->>Emitter: "EmitPrettyPrint::tagVariable()"
    Guard->>Emitter: "endColorTag(COLOR_DREF)"
    Emitter-->>IDA: "\\1\\x0Fmyvar\\2\\x0F"
    IDA->>IDA: "Render colored text"
```

The complete flow demonstrates how decompiled elements flow through the print system to produce color-coded output that IDA Pro can directly display to users.

Sources: [yagi/src/print.cc:137-176](), [yagi/src/print.cc:180-201]()

---

# Page: Error Handling and Exceptions

# Error Handling and Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/x86_payload_16bits_test.cc](tests/x86_payload_16bits_test.cc)
- [yagi/include/exception.hh](yagi/include/exception.hh)
- [yagi/src/exception.cc](yagi/src/exception.cc)
- [yagi/src/idatype.cc](yagi/src/idatype.cc)

</details>



This page documents Yagi's comprehensive error handling system, which provides specific exception types for different failure modes during decompilation. The system is built around a hierarchical exception model that helps identify and debug issues across the integration between IDA Pro, Ghidra, and the decompilation process.

For information about logging and debugging output during decompilation, see page [8](#8).

## Exception Hierarchy

Yagi implements a structured exception hierarchy with a base `Error` class and specialized exception types for different failure scenarios.

### Exception Class Hierarchy

```mermaid
classDiagram
    class Error {
        -string m_reason
        +Error(string reason)
        +what() const noexcept
    }
    
    class UnknownTypeError {
        +UnknownTypeError(string typeName)
    }
    
    class SymbolIsNotAFunction {
        +SymbolIsNotAFunction(string functionName)
    }
    
    class TypeIsNotAFunction {
        +TypeIsNotAFunction(string typeName)
    }
    
    class UnableToFindFunction {
        +UnableToFindFunction(uint64_t ea)
    }
    
    class UnableToFindType {
        +UnableToFindType(uint32_t typeId)
    }
    
    class UnknownCallingConvention {
        +UnknownCallingConvention(string funcName)
    }
    
    class UnknownCompiler {
        +UnknownCompiler(uint32_t compilerId)
    }
    
    class UnImplementedFunction {
        +UnImplementedFunction(string funcName)
    }
    
    class NoDefaultCallingConvention {
        +NoDefaultCallingConvention()
    }
    
    class NoMoreData {
        +NoMoreData()
    }
    
    class UnableToFoundGhidraFolder {
        +UnableToFoundGhidraFolder()
    }
    
    Error <|-- UnknownTypeError
    Error <|-- SymbolIsNotAFunction
    Error <|-- TypeIsNotAFunction
    Error <|-- UnableToFindFunction
    Error <|-- UnableToFindType
    Error <|-- UnknownCallingConvention
    Error <|-- UnknownCompiler
    Error <|-- UnImplementedFunction
    Error <|-- NoDefaultCallingConvention
    Error <|-- NoMoreData
    Error <|-- UnableToFoundGhidraFolder
```

Sources: [yagi/include/exception.hh:1-135]()

## Exception Categories

The exception system is organized into logical categories based on the type of failure:

| Category | Exception Classes | Purpose |
|----------|------------------|---------|
| **Type System** | `UnknownTypeError`, `UnableToFindType`, `TypeIsNotAFunction` | Type resolution and validation failures |
| **Symbol Resolution** | `SymbolIsNotAFunction`, `UnableToFindFunction` | Symbol lookup and validation issues |
| **Function Analysis** | `UnknownCallingConvention`, `NoDefaultCallingConvention` | Function signature and calling convention problems |
| **Architecture Support** | `UnknownCompiler` | Unsupported compiler or architecture configurations |
| **Data Access** | `NoMoreData` | Insufficient data for decompilation |
| **Installation** | `UnableToFoundGhidraFolder` | Missing or incorrect Yagi installation |
| **Implementation** | `UnImplementedFunction` | Features not yet implemented |

Sources: [yagi/include/exception.hh:34-132]()

## Base Exception Class

The `Error` class serves as the foundation for all Yagi exceptions:

```cpp
class Error : public std::exception
{
protected:
    std::string m_reason;
public:
    explicit Error(std::string reason);
    virtual char const* what() const noexcept override;
};
```

### Key Features

- **Standard Compliance**: Inherits from `std::exception` for compatibility with standard exception handling
- **Message Storage**: Maintains error details in `m_reason` member variable
- **Formatted Output**: Provides `what()` method for retrieving human-readable error messages

Sources: [yagi/include/exception.hh:12-32](), [yagi/src/exception.cc:8-18]()

## Exception Flow During Decompilation

The following diagram shows how exceptions propagate through the decompilation process:

### Decompilation Exception Flow

```mermaid
sequenceDiagram
    participant User
    participant Plugin["Yagi Plugin"]
    participant Arch["YagiArchitecture"]
    participant TypeMgr["TypeManager"]
    participant SymMgr["SymbolManager"]
    participant Ghidra["Ghidra Engine"]
    
    User->>Plugin: "Decompile function"
    Plugin->>Arch: "decompile(address)"
    
    alt Symbol Resolution Failure
        Arch->>SymMgr: "find_function(address)"
        SymMgr-->>Arch: "throw UnableToFindFunction"
        Arch-->>Plugin: "Exception propagated"
        Plugin-->>User: "Error displayed"
    else Type Resolution Failure
        Arch->>TypeMgr: "resolve_type(typeName)"
        TypeMgr-->>Arch: "throw UnknownTypeError"
        Arch-->>Plugin: "Exception propagated"
        Plugin-->>User: "Error displayed"
    else Calling Convention Error
        Arch->>Ghidra: "analyze_function()"
        Ghidra->>Arch: "getCallingConv()"
        Arch-->>Plugin: "throw UnknownCallingConvention"
        Plugin-->>User: "Error displayed"
    else Installation Error
        Plugin->>Arch: "init()"
        Arch-->>Plugin: "throw UnableToFoundGhidraFolder"
        Plugin-->>User: "Installation error"
    end
```

Sources: [yagi/src/exception.cc:48-117](), [yagi/src/idatype.cc:87-105]()

## Specific Exception Types

### Type-Related Exceptions

#### UnknownTypeError
Thrown when a type cannot be resolved from the database.

```cpp
UnknownTypeError::UnknownTypeError(const std::string& typeName)
    : Error("")
{
    std::stringstream ss(m_reason);
    ss << "Unknown type : " << typeName;
    m_reason = ss.str();
}
```

#### UnableToFindType
Thrown when a specific type ID cannot be found in the cache.

```cpp
UnableToFindType::UnableToFindType(uint32_t typeId)
    : Error("")
{
    std::stringstream ss(m_reason);
    ss << "Unable to find a type " << typeId << " in cache";
    m_reason = ss.str();
}
```

#### TypeIsNotAFunction
Thrown when attempting to access a type as a function when it's not.

Sources: [yagi/src/exception.cc:21-63]()

### Symbol-Related Exceptions

#### UnableToFindFunction
Thrown when a function cannot be located at a specified address.

```cpp
UnableToFindFunction::UnableToFindFunction(uint64_t ea)
    : Error("")
{
    std::stringstream ss(m_reason);
    ss << "Unable to find a function at  " << to_hex(ea);
    m_reason = ss.str();
}
```

#### SymbolIsNotAFunction
Thrown when a symbol exists but is not associated with a function.

Sources: [yagi/src/exception.cc:30-54]()

### Function Analysis Exceptions

#### UnknownCallingConvention
Thrown when the calling convention for a function cannot be determined. This is commonly seen in the `IdaFuncInfo::getCallingConv()` method:

```cpp
std::string IdaFuncInfo::getCallingConv() const
{
    func_type_data_t funcInfo;
    if (!m_info.m_type.get_func_details(&funcInfo))
    {
        throw UnknownCallingConvention(m_info.getName());
    }
    
    switch (funcInfo.get_cc())
    {
        // ... handle known calling conventions
        case CM_CC_INVALID:
        case CM_CC_UNKNOWN:
        default:
            throw UnknownCallingConvention(m_info.getName());
    }
}
```

Sources: [yagi/src/exception.cc:66-72](), [yagi/src/idatype.cc:82-106]()

### System-Level Exceptions

#### UnableToFoundGhidraFolder
Critical installation error thrown when Ghidra components cannot be located.

#### NoMoreData
Thrown when the loader cannot retrieve expected data, causing decompilation cancellation.

#### UnknownCompiler
Thrown when an unsupported compiler ID is encountered.

Sources: [yagi/src/exception.cc:75-117]()

## Exception Usage Patterns

### Common Exception Throwing Locations

```mermaid
flowchart TD
    Init["Plugin Initialization"] --> CheckGhidra{"Ghidra folder exists?"}
    CheckGhidra -->|No| ThrowGhidra["throw UnableToFoundGhidraFolder"]
    
    Decompile["Function Decompilation"] --> FindFunc{"Function found?"}
    FindFunc -->|No| ThrowFunc["throw UnableToFindFunction"]
    FindFunc -->|Yes| CheckType{"Type valid?"}
    CheckType -->|No| ThrowType["throw UnknownTypeError"]
    CheckType -->|Yes| GetCC{"Get calling convention"}
    GetCC --> CCValid{"CC recognized?"}
    CCValid -->|No| ThrowCC["throw UnknownCallingConvention"]
    
    LoadData["Data Loading"] --> DataAvail{"Data available?"}
    DataAvail -->|No| ThrowData["throw NoMoreData"]
```

Sources: [yagi/src/exception.cc:1-118](), [yagi/src/idatype.cc:1-365]()

### Exception Handling Best Practices

1. **Specific Exceptions**: Use the most specific exception type for each error condition
2. **Meaningful Messages**: Include relevant context (addresses, type names, function names) in error messages
3. **Proper Propagation**: Allow exceptions to propagate up the call stack to appropriate handling points
4. **Resource Cleanup**: Ensure proper cleanup in exception scenarios using RAII patterns

## Error Message Formatting

All exceptions use `std::stringstream` for consistent message formatting and include relevant contextual information:

- **Addresses**: Formatted using `to_hex()` helper function
- **Names**: Include function names, type names, or other identifiers
- **IDs**: Include numeric identifiers for types, compilers, etc.

Sources: [yagi/src/exception.cc:24-116]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/6502_payload_test.cc](tests/6502_payload_test.cc)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/mock_symbol_test.h](tests/mock_symbol_test.h)
- [tests/x86_payload_32bits_test_local_var.cc](tests/x86_payload_32bits_test_local_var.cc)

</details>



This page provides resources for developers who want to extend, test, or contribute to the Yagi project. It covers the testing framework, mock infrastructure, architecture validation, and build system configuration for development workflows.

For information about the core build process and installation, see [Building from Source](#2.1). For details about the plugin architecture being tested, see [Core Decompilation Engine](#3).

## Testing Framework Architecture

Yagi uses Google Test (gtest) as its primary testing framework, integrated through CMake's FetchContent mechanism. The test suite is designed around mock objects that isolate components for unit testing and architecture-specific payload tests that validate decompilation accuracy.

### Test Infrastructure Components

```mermaid
graph TB
    subgraph "Test Executable"
        UNITTEST["yagi_unit_test"]
        GTEST["gtest_main"]
        YAGISTATIC["yagi_static"]
    end
    
    subgraph "Mock Infrastructure"
        MOCKLOG["MockLogger"]
        MOCKSYMB["MockSymbolInfoFactory"]
        MOCKTYPE["MockTypeInfoFactory"] 
        MOCKLOAD["MockLoaderFactory"]
    end
    
    subgraph "Architecture Tests"
        X86_16["x86_payload_16bits_test"]
        X86_32["x86_payload_32bits_test"]
        X86_64["x86_payload_64bits_test"]
        ARM_32["ARM_payload_32bits_test"]
        PPC_32["PPC_payload_32bits_test"]
        MIPS_32["MIPS_payload_32bits_test"]
        SPARC_32["Sparc_payload_32bits_test"]
        CHIP_6502["6502_payload_test"]
        Z80_TEST["z80_payload_test"]
    end
    
    subgraph "Test Resources"
        SLAFILES["Compiled .sla Files"]
        GHIDRAPROC["Ghidra/Processors Directory"]
        TESTENV["GHIDRADIRTEST Environment"]
    end
    
    UNITTEST --> GTEST
    UNITTEST --> YAGISTATIC
    
    UNITTEST --> MOCKLOG
    UNITTEST --> MOCKSYMB
    UNITTEST --> MOCKTYPE
    UNITTEST --> MOCKLOAD
    
    UNITTEST --> X86_16
    UNITTEST --> X86_32
    UNITTEST --> X86_64
    UNITTEST --> ARM_32
    UNITTEST --> PPC_32
    UNITTEST --> MIPS_32
    UNITTEST --> SPARC_32
    UNITTEST --> CHIP_6502
    UNITTEST --> Z80_TEST
    
    X86_16 --> SLAFILES
    X86_32 --> SLAFILES
    X86_64 --> SLAFILES
    ARM_32 --> SLAFILES
    PPC_32 --> SLAFILES
    MIPS_32 --> SLAFILES
    SPARC_32 --> SLAFILES
    CHIP_6502 --> SLAFILES
    Z80_TEST --> SLAFILES
    
    SLAFILES --> GHIDRAPROC
    GHIDRAPROC --> TESTENV
```

Sources: [tests/CMakeLists.txt:1-96]()

## Mock Testing Infrastructure

The testing framework provides comprehensive mock objects that simulate IDA Pro's interfaces, allowing isolated testing of decompilation components without requiring a full IDA environment.

### Mock Object Hierarchy

```mermaid
graph TB
    subgraph "Factory Interfaces"
        SYMBFACTORY["SymbolInfoFactory"]
        TYPEFACTORY["TypeInfoFactory"]
        LOADERFACTORY["LoaderFactory"]
        LOGGER["Logger"]
    end
    
    subgraph "Mock Implementations"
        MOCKSYMBFACT["MockSymbolInfoFactory"]
        MOCKTYPEFACT["MockTypeInfoFactory"]
        MOCKLOADFACT["MockLoaderFactory"]
        MOCKLOG["MockLogger"]
    end
    
    subgraph "Symbol Mock Classes"
        MOCKSYMB["MockSymbolInfo"]
        MOCKFUNCSYMB["MockFunctionSymbolInfo"]
    end
    
    subgraph "Type Mock Classes"
        MOCKTYPE["MockTypeInfo"]
    end
    
    subgraph "Callback Functions"
        FINDCB["MockSymbolInfoFactoryFind"]
        FINDFUNCCB["MockSymbolInfoFactoryFindFunction"]
        TYPECB["TypeInfoFactory callbacks"]
        LOADCB["LoaderFactory callback"]
    end
    
    SYMBFACTORY --> MOCKSYMBFACT
    TYPEFACTORY --> MOCKTYPEFACT
    LOADERFACTORY --> MOCKLOADFACT
    LOGGER --> MOCKLOG
    
    MOCKSYMBFACT --> MOCKSYMB
    MOCKSYMBFACT --> MOCKFUNCSYMB
    MOCKTYPEFACT --> MOCKTYPE
    
    MOCKSYMBFACT --> FINDCB
    MOCKSYMBFACT --> FINDFUNCCB
    MOCKTYPEFACT --> TYPECB
    MOCKLOADFACT --> LOADCB
```

### Mock Symbol Infrastructure

The `MockSymbolInfoFactory` class provides controllable symbol resolution through callback functions, enabling precise testing scenarios:

| Mock Class | Purpose | Key Methods |
|------------|---------|-------------|
| `MockSymbolInfoFactory` | Factory for creating symbol info objects | `find()`, `find_function()` |
| `MockSymbolInfo` | Basic symbol information | `getFunctionSize()`, `isFunction()`, `isLabel()` |
| `MockFunctionSymbolInfo` | Function-specific symbol data | `findStackVar()`, `findName()`, `saveType()` |

The mock system uses `std::function` callbacks to allow test cases to define custom behavior:

```cpp
using MockSymbolInfoFactoryFind = std::function<std::optional<std::unique_ptr<yagi::SymbolInfo>>(uint64_t)>;
using MockSymbolInfoFactoryFindFunction = std::function<std::optional<std::unique_ptr<yagi::FunctionSymbolInfo>>(uint64_t)>;
```

Sources: [tests/mock_symbol_test.h:1-143]()

## Architecture Testing with Payload Validation

Architecture-specific tests use binary payloads to validate decompilation accuracy across different processor architectures. Each test creates a controlled environment with known input and expected output.

### Payload Test Structure

```mermaid
sequenceDiagram
    participant TEST["Test Case"]
    participant ARCH["YagiArchitecture"]
    participant MOCK["Mock Factories"]
    participant GHIDRA["Ghidra Engine"]
    participant ASSERT["Assertions"]
    
    TEST->>MOCK: "Setup mock callbacks"
    TEST->>ARCH: "Create YagiArchitecture"
    ARCH->>MOCK: "Initialize with mocks"
    
    TEST->>ARCH: "init(DocumentStorage)"
    TEST->>ARCH: "findFunction(address)"
    TEST->>ARCH: "performActions(function)"
    
    ARCH->>GHIDRA: "Decompile payload"
    GHIDRA-->>ARCH: "Generated C code"
    
    TEST->>ARCH: "setPrintLanguage('c-language')"
    TEST->>ARCH: "print->docFunction(func)"
    
    ARCH-->>TEST: "Decompiled output string"
    TEST->>ASSERT: "ASSERT_STREQ(expected, actual)"
```

### Test Configuration Parameters

Each payload test configures specific parameters for the target architecture:

| Parameter | Example Value | Purpose |
|-----------|---------------|---------|
| Architecture String | `"x86:LE:32:default:windows"` | Defines processor, endianness, word size |
| Function Address | `0x401fa0` | Start address of test function |
| Function Size | `34` | Size in bytes of test function |
| Calling Convention | `"__stdcall"` | Expected calling convention |

Example test setup from x86 32-bit local variable test:

```cpp
auto arch = std::make_unique<yagi::YagiArchitecture>(
    "test",
    "x86:LE:32:default:windows",
    std::make_unique<MockLoaderFactory>([](uint1* ptr, int4 size, const Address& addr) {
        memcpy(ptr, PAYLOAD + addr.getOffset() - FUNC_ADDR, size);
    }),
    // ... other mock factories
    "__stdcall"
);
```

Sources: [tests/x86_payload_32bits_test_local_var.cc:1-128](), [tests/6502_payload_test.cc:1-67]()

## Build System Integration

The CMake build system handles test compilation, dependency management, and resource preparation for the development environment.

### Test Build Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        GTEST["Google Test (FetchContent)"]
        GHIDRAREPO["Ghidra Source Repository"]
        SLEIGHCOMP["Sleigh Compiler"]
    end
    
    subgraph "Core Libraries"
        YAGISTATIC["yagi_static"]
        LIBBASE["libbase.lib"]
        LIBDECOMP["libdecomp"]
    end
    
    subgraph "Test Resources"
        SLATARGETS["SLA Build Targets"]
        COPYSLA["copy_sla_files Target"]
        PROCESSORS["Ghidra/Processors Copy"]
    end
    
    subgraph "Test Executable"
        UNITTESTS["yagi_unit_test"]
        TESTDISCOVERY["gtest_discover_tests"]
    end
    
    GTEST --> UNITTESTS
    YAGISTATIC --> UNITTESTS
    LIBBASE --> UNITTESTS
    
    GHIDRAREPO --> PROCESSORS
    SLEIGHCOMP --> SLATARGETS
    SLATARGETS --> COPYSLA
    COPYSLA --> UNITTESTS
    PROCESSORS --> UNITTESTS
    
    UNITTESTS --> TESTDISCOVERY
```

### SLA File Management

The build system automatically compiles Sleigh language definitions and copies them to the test environment:

| Architecture | SLA File | Target Directory |
|--------------|----------|------------------|
| x86 32-bit | `x86.sla` | `Ghidra/Processors/x86/data/languages/` |
| x86 64-bit | `x86-64.sla` | `Ghidra/Processors/x86/data/languages/` |
| ARM | `ARM7_le.sla`, `ARM7_be.sla` | `Ghidra/Processors/ARM/data/languages/` |
| MIPS | `mips32le.sla`, `mips32be.sla` | `Ghidra/Processors/PowerPC/data/languages/` |
| 6502 | `6502.sla` | `Ghidra/Processors/6502/data/languages/` |

The `copy_sla_files` target ensures all compiled language definitions are available before tests run, with dependencies on individual SLA build targets like `sla_x86`, `sla_x86_64`, etc.

### Test Environment Configuration

Tests run with the `GHIDRADIRTEST` environment variable pointing to the build directory containing copied Ghidra processor definitions:

```cmake
gtest_discover_tests(yagi_unit_test
    PROPERTIES ENVIRONMENT "GHIDRADIRTEST=${CMAKE_CURRENT_BINARY_DIR}"
)
```

Sources: [tests/CMakeLists.txt:62-95]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/6502_payload_test.cc](tests/6502_payload_test.cc)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/mock_symbol_test.h](tests/mock_symbol_test.h)
- [tests/x86_payload_32bits_test_local_var.cc](tests/x86_payload_32bits_test_local_var.cc)

</details>



The Yagi testing framework provides comprehensive unit testing infrastructure for validating decompilation functionality across multiple processor architectures. The framework uses mock objects to isolate components during testing and includes architecture-specific test payloads to verify decompilation accuracy.

For information about architecture-specific test payloads and validation procedures, see [Architecture Testing](#10.2). For build system configuration details, see [Build System Details](#10.3).

## Test Infrastructure Architecture

The testing framework is built around Google Test and provides a modular approach to testing decompilation components through dependency injection and mocking.

```mermaid
graph TB
    subgraph "Test Framework Components"
        GTEST["Google Test Framework"]
        UNITTEST["yagi_unit_test executable"]
        MOCKS["Mock Object System"]
        PAYLOADS["Architecture Test Payloads"]
    end
    
    subgraph "Mock Implementations"
        MOCKLOGGER["MockLogger"]
        MOCKSYMBOL["MockSymbolInfoFactory"]
        MOCKLOADER["MockLoaderFactory"]
        MOCKTYPE["MockTypeInfoFactory"]
    end
    
    subgraph "Test Target Components"
        YAGIARCH["YagiArchitecture"]
        DECOMPILER["Decompilation Engine"]
        GHIDRACORE["Ghidra Core Libraries"]
    end
    
    subgraph "Test Data & Environment"
        SLAFILES["Processor .sla Files"]
        TESTENV["GHIDRADIRTEST Environment"]
        BINPAYLOADS["Binary Test Payloads"]
    end
    
    GTEST --> UNITTEST
    UNITTEST --> MOCKS
    MOCKS --> MOCKLOGGER
    MOCKS --> MOCKSYMBOL
    MOCKS --> MOCKLOADER
    MOCKS --> MOCKTYPE
    
    UNITTEST --> YAGIARCH
    YAGIARCH --> DECOMPILER
    DECOMPILER --> GHIDRACORE
    
    UNITTEST --> TESTENV
    TESTENV --> SLAFILES
    UNITTEST --> BINPAYLOADS
    
    MOCKLOGGER --> YAGIARCH
    MOCKSYMBOL --> YAGIARCH
    MOCKLOADER --> YAGIARCH
    MOCKTYPE --> YAGIARCH
```

Sources: [tests/CMakeLists.txt:1-96]()

## Mock Object System

The testing framework provides mock implementations of key Yagi interfaces to enable isolated unit testing without dependencies on IDA Pro or actual binary files.

### Symbol Information Mocking

The `MockSymbolInfoFactory` class provides controlled symbol resolution for testing scenarios:

```mermaid
classDiagram
    class MockSymbolInfoFactory {
        -MockSymbolInfoFactoryFind m_findCallback
        -MockSymbolInfoFactoryFindFunction m_findFunctionCallback
        +find(uint64_t ea) optional~unique_ptr~SymbolInfo~~
        +find_function(uint64_t ea) optional~unique_ptr~FunctionSymbolInfo~~
    }
    
    class MockSymbolInfo {
        -uint64_t m_size
        -bool m_isFunction
        -bool m_isLabel
        -bool m_isImport
        -bool m_isReadOnly
        +getFunctionSize() uint64_t
        +isFunction() bool
        +isLabel() bool
        +isImport() bool
        +isReadOnly() bool
    }
    
    class MockFunctionSymbolInfo {
        +map~string tuple~string uint64_t~~ m_name
        +map~string tuple~MockTypeInfo uint64_t~~ m_type
        +findStackVar(uint64_t offset, uint32_t addrSize) optional~string~
        +findName(uint64_t pc, string space, uint64_t& offset) optional~string~
        +saveName(MemoryLocation loc, string value) void
        +saveType(MemoryLocation loc, TypeInfo newType) void
        +findType(uint64_t pc, string from, uint64_t& offset) optional~unique_ptr~TypeInfo~~
    }
    
    MockSymbolInfoFactory --> MockSymbolInfo : creates
    MockSymbolInfoFactory --> MockFunctionSymbolInfo : creates
    MockFunctionSymbolInfo --> MockSymbolInfo : contains
```

The mock system uses callback functions to provide test-specific behavior:

| Mock Class | Primary Purpose | Key Methods |
|------------|-----------------|-------------|
| `MockSymbolInfoFactory` | Symbol lookup coordination | `find()`, `find_function()` |
| `MockSymbolInfo` | Basic symbol properties | `getFunctionSize()`, `isFunction()` |
| `MockFunctionSymbolInfo` | Function-specific symbol data | `findName()`, `saveType()`, `findType()` |

Sources: [tests/mock_symbol_test.h:11-141]()

### Additional Mock Components

The framework includes mocks for other core interfaces:

- **MockLogger**: Captures logging output for verification
- **MockLoaderFactory**: Provides controlled memory access for test payloads  
- **MockTypeInfoFactory**: Manages type information during testing

Sources: [tests/CMakeLists.txt:14-20]()

## Test Execution Framework

### Architecture-Specific Test Structure

Tests follow a consistent pattern for validating decompilation across different processor architectures:

```mermaid
sequenceDiagram
    participant TEST as "Test Case"
    participant GHIDRA as "ghidra::init"
    participant ARCH as "YagiArchitecture"
    participant MOCKS as "Mock Factories"
    participant DECOMPILER as "Decompiler Engine"
    participant VALIDATOR as "Output Validator"
    
    TEST->>GHIDRA: "init(GHIDRADIRTEST)"
    TEST->>MOCKS: "Create mock factories"
    TEST->>ARCH: "Create YagiArchitecture with mocks"
    ARCH->>MOCKS: "Request symbol/type/loader info"
    MOCKS-->>ARCH: "Return mock data"
    
    TEST->>ARCH: "init(DocumentStorage)"
    TEST->>ARCH: "findFunction(address)"
    TEST->>ARCH: "performActions(function)"
    TEST->>DECOMPILER: "setPrintLanguage('c-language')"
    TEST->>DECOMPILER: "docFunction(func)"
    DECOMPILER-->>TEST: "Generated C code"
    
    TEST->>VALIDATOR: "ASSERT_STREQ(expected, actual)"
```

### Test Environment Setup

The build system configures the test environment with required processor definitions and Sleigh language files:

| Environment Component | Purpose | Configuration |
|----------------------|---------|---------------|
| `GHIDRADIRTEST` | Ghidra processor directory path | Set to `CMAKE_CURRENT_BINARY_DIR` |
| Processor files | Sleigh language definitions | Copied from `ghidra/ghidra/Ghidra/Processors` |
| `.sla` files | Compiled processor specifications | Generated and copied by `copy_sla_files` target |

Sources: [tests/CMakeLists.txt:62-88](), [tests/CMakeLists.txt:93-95]()

## Supported Test Architectures

The framework includes test coverage for all supported processor architectures:

```mermaid
graph LR
    subgraph "x86 Family"
        X86_16["x86 16-bit"]
        X86_32["x86 32-bit"]
        X86_64["x86 64-bit"]
        X86_GCC["x86 64-bit GCC"]
        X86_CFG["x86 64-bit CFG"]
        X86_PARAMS["x86 64-bit Parameters"]
        X86_LOCALVAR["x86 32-bit Local Variables"]
    end
    
    subgraph "ARM Family"
        ARM_32["ARM 32-bit"]
    end
    
    subgraph "Other Architectures"
        PPC_32["PowerPC 32-bit"]
        MIPS_32["MIPS 32-bit"]
        SPARC_32["SPARC 32-bit"]
        M6502["6502"]
        Z80["Z80"]
    end
    
    subgraph "Test Files"
        TESTFILES["Architecture test .cc files"]
    end
    
    X86_16 --> TESTFILES
    X86_32 --> TESTFILES
    X86_64 --> TESTFILES
    X86_GCC --> TESTFILES
    X86_CFG --> TESTFILES
    X86_PARAMS --> TESTFILES
    X86_LOCALVAR --> TESTFILES
    ARM_32 --> TESTFILES
    PPC_32 --> TESTFILES
    MIPS_32 --> TESTFILES
    SPARC_32 --> TESTFILES
    M6502 --> TESTFILES
    Z80 --> TESTFILES
```

Each test file contains binary payloads and expected decompilation results for validation.

Sources: [tests/CMakeLists.txt:30-42]()

## Test Case Implementation Pattern

### Basic Decompilation Test Structure

Test cases follow a standardized pattern for creating isolated test environments:

```cpp
TEST(TestDecompilationPayload_Architecture, TestScenario) {
    yagi::ghidra::init(std::getenv("GHIDRADIRTEST"));
    
    auto arch = std::make_unique<yagi::YagiArchitecture>(
        "test",
        "architecture:endian:bits:variant:abi",
        std::make_unique<MockLoaderFactory>(/* payload loader */),
        std::make_unique<MockLogger>(/* log handler */),
        std::make_unique<MockSymbolInfoFactory>(/* symbol callbacks */),
        std::make_unique<MockTypeInfoFactory>(/* type callbacks */),
        "calling_convention"
    );
    
    // Perform decompilation and validate output
}
```

### Variable Management Testing

The framework includes specialized tests for variable renaming and type management:

- **Variable Renaming**: Tests `saveName()` functionality with register-based variables
- **Type Assignment**: Tests `saveType()` functionality with custom type information
- **Memory Location Tracking**: Validates `MemoryLocation` handling for different address spaces

Sources: [tests/x86_payload_32bits_test_local_var.cc:20-73](), [tests/x86_payload_32bits_test_local_var.cc:75-128]()

## Test Execution and Validation

### Build Integration

The testing framework integrates with CMake through Google Test discovery:

- Tests are automatically discovered using `gtest_discover_tests()`
- Environment variables are configured for each test execution
- Dependencies ensure Sleigh files are built before test execution

### Validation Approach

Tests validate decompilation accuracy by:

1. **Exact String Matching**: Using `ASSERT_STREQ()` for C code output verification
2. **Functional Behavior**: Ensuring mock callbacks receive expected parameters
3. **Architecture Coverage**: Validating processor-specific decompilation features

Sources: [tests/CMakeLists.txt:92-95](), [tests/6502_payload_test.cc:66]()

---

# Page: Architecture Testing

# Architecture Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/MIPS_payload_32bits_test.cc](tests/MIPS_payload_32bits_test.cc)
- [tests/Sparc_payload_32bits_test.cc](tests/Sparc_payload_32bits_test.cc)
- [tests/x86_payload_64bits_cfg.cc](tests/x86_payload_64bits_cfg.cc)
- [yagi/include/typemanager.hh](yagi/include/typemanager.hh)

</details>



Architecture testing in Yagi validates decompilation accuracy across different processor architectures through comprehensive test suites that use binary payloads and mock IDA Pro interfaces. This testing framework ensures that the Ghidra decompiler engine correctly handles architecture-specific instruction sets, calling conventions, and code patterns when integrated with IDA Pro.

For information about the core unit testing framework and mock objects, see [Testing Framework](#10.1). For details about architecture support and Sleigh language definitions, see [Architecture Support](#7).

## Test Framework Architecture

The architecture testing system uses Google Test with a sophisticated mock architecture that simulates IDA Pro's interfaces without requiring the actual IDA Pro environment.

```mermaid
graph TB
    subgraph "Test Environment"
        GTEST["GoogleTest Framework"]
        TESTCASE["Architecture Test Cases"]
        PAYLOAD["Binary Payloads"]
    end
    
    subgraph "Mock IDA Interface"
        MOCKLOADER["MockLoaderFactory"]
        MOCKSYMBOL["MockSymbolInfoFactory"] 
        MOCKTYPE["MockTypeInfoFactory"]
        MOCKLOGGER["MockLogger"]
    end
    
    subgraph "Yagi Architecture Under Test"
        YAGIARCH["YagiArchitecture"]
        GHIDRA["Ghidra Engine"]
        TYPEMANAGER["TypeManager"]
        SYMBOLTAB["Symbol Table"]
    end
    
    subgraph "Validation"
        COUTPUT["C Code Output"]
        ASSERTION["String Assertions"]
        EXPECTED["Expected Results"]
    end
    
    TESTCASE --> PAYLOAD
    TESTCASE --> MOCKLOADER
    TESTCASE --> MOCKSYMBOL
    TESTCASE --> MOCKTYPE
    TESTCASE --> MOCKLOGGER
    
    MOCKLOADER --> YAGIARCH
    MOCKSYMBOL --> YAGIARCH
    MOCKTYPE --> YAGIARCH
    MOCKLOGGER --> YAGIARCH
    
    YAGIARCH --> GHIDRA
    YAGIARCH --> TYPEMANAGER
    YAGIARCH --> SYMBOLTAB
    
    PAYLOAD --> MOCKLOADER
    GHIDRA --> COUTPUT
    COUTPUT --> ASSERTION
    EXPECTED --> ASSERTION
    
    GTEST --> TESTCASE
    ASSERTION --> GTEST
```

Sources: [tests/Sparc_payload_32bits_test.cc:1-68](), [tests/x86_payload_64bits_cfg.cc:1-86](), [tests/MIPS_payload_32bits_test.cc:1-71]()

## Architecture Test Structure

Each architecture test follows a standardized pattern that creates isolated, reproducible test conditions for validating decompilation accuracy.

### Test Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Binary Payload** | Raw machine code bytes for target architecture | Static `uint8_t` arrays with actual compiled code |
| **Function Metadata** | Address, size, and symbol information | `FUNC_ADDR`, `FUNC_SIZE`, `FUNC_NAME` macros |
| **Mock Factories** | Simulate IDA Pro data sources | Lambda-based factories for loader, symbols, types |
| **Architecture String** | Ghidra architecture specification | Format: `"arch:endian:bits:variant:os"` |
| **Expected Output** | Reference C code for validation | Exact string match with decompiler output |

Sources: [tests/Sparc_payload_32bits_test.cc:9-17](), [tests/x86_payload_64bits_cfg.cc:10-24](), [tests/MIPS_payload_32bits_test.cc:9-20]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant TEST as "Test Case"
    participant GHIDRA as "ghidra::init()"
    participant ARCH as "YagiArchitecture"
    participant MOCK as "Mock Factories"
    participant ENGINE as "Decompiler Engine"
    participant VALID as "Validation"
    
    TEST->>GHIDRA: "Initialize with GHIDRADIRTEST"
    TEST->>ARCH: "Create with architecture string"
    TEST->>MOCK: "Setup loader, symbol, type factories"
    ARCH->>MOCK: "Request binary data via loader"
    MOCK-->>ARCH: "Return payload bytes"
    
    TEST->>ARCH: "init() with DocumentStorage"
    TEST->>ARCH: "findFunction() at target address"
    TEST->>ARCH: "performActions() on function"
    TEST->>ARCH: "setPrintLanguage('c-language')"
    
    ARCH->>ENGINE: "Decompile function with actions"
    ENGINE-->>ARCH: "Generated function data"
    ARCH->>ARCH: "print->docFunction()"
    ARCH-->>TEST: "C code string output"
    
    TEST->>VALID: "ASSERT_STREQ() against expected"
    VALID-->>TEST: "Pass/Fail result"
```

Sources: [tests/Sparc_payload_32bits_test.cc:22-68](), [tests/x86_payload_64bits_cfg.cc:29-86]()

## Architecture-Specific Test Cases

### SPARC 32-bit Testing

The SPARC test validates big-endian 32-bit decompilation with register windowing and delayed branch semantics.

```mermaid
graph LR
    subgraph "SPARC Test Configuration"
        ARCHSTR["sparc:BE:32:default"]
        ADDR["0x000111A8"]
        PAYLOAD["36 bytes machine code"]
    end
    
    subgraph "Expected Behavior"
        UNREACHABLE["Unreachable block warnings"]
        FUNCALLS["Function call recognition"]
        PARAMS["Parameter analysis"]
    end
    
    ARCHSTR --> ADDR
    ADDR --> PAYLOAD
    PAYLOAD --> UNREACHABLE
    PAYLOAD --> FUNCALLS
    PAYLOAD --> PARAMS
```

The test expects specific warnings about unreachable blocks and validates function call analysis:
- Function calls to `func_0x000227dc` and `func_0x000227c4`
- Parameter passing through `__uint32` types
- Return value handling

Sources: [tests/Sparc_payload_32bits_test.cc:20-68]()

### x86-64 Control Flow Guard Testing  

The x86-64 CFG test validates Windows Control Flow Guard detection and patching capabilities.

```mermaid
graph TB
    subgraph "CFG Test Setup"
        CFGRULE["RuleWindowsControlFlowGuard"]
        GUARD["guard_dispatch_icall_fptr"]
        MOCKGUARD["Mock CFG Symbol at 0x1400335d8"]
    end
    
    subgraph "CFG Processing"
        DETECT["CFG Pattern Detection"]
        PATCH["Control Flow Patching"]
        WARNING["CFG Patching Warning"]
    end
    
    subgraph "Validated Output"
        INDIRECT["Indirect call recognition"]
        DOWHILE["Do-while loop structure"]
        GLOBALS["Global variable access"]
    end
    
    CFGRULE --> DETECT
    GUARD --> CFGRULE
    MOCKGUARD --> GUARD
    
    DETECT --> PATCH
    PATCH --> WARNING
    WARNING --> INDIRECT
    INDIRECT --> DOWHILE
    DOWHILE --> GLOBALS
```

The test validates CFG-specific functionality:
- `RuleWindowsControlFlowGuard` rule application at [tests/x86_payload_64bits_cfg.cc:66]()
- CFG patching warning generation
- Complex control flow with indirect calls through function pointers

Sources: [tests/x86_payload_64bits_cfg.cc:27-86]()

### MIPS 32-bit Testing

The MIPS test validates big-endian MIPS decompilation with GP register handling and delay slot processing.

Key validation points:
- Global pointer (`$gp`) register usage in function calls
- T9 register convention for function addresses  
- Pointer arithmetic and memory operations
- Loop structure recognition with conditional branches

Sources: [tests/MIPS_payload_32bits_test.cc:23-71]()

## Mock System Architecture

The testing framework uses a comprehensive mock system that replaces IDA Pro's interfaces with controllable test doubles.

### Mock Factory Implementation

```mermaid
graph TB
    subgraph "MockLoaderFactory"
        LOADERLAMBDA["Lambda: (ptr, size, addr)"]
        MEMCPY["memcpy from payload"]
    end
    
    subgraph "MockSymbolInfoFactory"  
        SYMBOLLAMBDA["Lambda: (ea) -> SymbolInfo"]
        FUNCLAMBDA["Lambda: (addr) -> FunctionSymbolInfo"]
        MOCKFUNC["MockFunctionSymbolInfo"]
        MOCKSYMB["MockSymbolInfo"]
    end
    
    subgraph "MockTypeInfoFactory"
        TYPELAMBDA["Lambda: (addr/name) -> nullopt"]
        NOTYPES["Returns no type information"]
    end
    
    subgraph "MockLogger"
        LOGLAMBDA["Lambda: (string) -> void"]
        SILENT["Silent logging for tests"]
    end
    
    LOADERLAMBDA --> MEMCPY
    SYMBOLLAMBDA --> MOCKSYMB
    FUNCLAMBDA --> MOCKFUNC
    TYPELAMBDA --> NOTYPES
    LOGLAMBDA --> SILENT
```

Sources: [tests/Sparc_payload_32bits_test.cc:27-49](), [tests/x86_payload_64bits_cfg.cc:34-63]()

### Type Manager Integration

The `TypeManager` class is tested indirectly through architecture tests, validating its integration with the mock type system.

| TypeManager Method | Test Validation |
|-------------------|-----------------|
| `parseTypeInfo()` | Mock factory returns `nullopt`, tests default type handling |
| `findByTypeInfo()` | Validates type resolution fallback mechanisms |
| `update()` | Tests function signature updates during decompilation |

Sources: [yagi/include/typemanager.hh:18-82]()

## Validation Methodology

### Output Validation

Architecture tests use exact string matching against expected decompiled C code, validating:

1. **Function Signatures**: Parameter types, calling conventions, return types
2. **Control Flow**: Loop structures, conditional branches, function calls  
3. **Data Types**: Variable declarations, pointer operations, type casting
4. **Warnings**: Architecture-specific warnings and analysis notes
5. **Memory Operations**: Stack access, global variables, pointer arithmetic

### Test Environment Setup

Each test requires the `GHIDRADIRTEST` environment variable pointing to Ghidra installation:

```cpp
yagi::ghidra::init(std::getenv("GHIDRADIRTEST"));
```

This initializes the Ghidra decompiler engine with necessary Sleigh language definitions and architecture support files.

Sources: [tests/Sparc_payload_32bits_test.cc:22](), [tests/x86_payload_64bits_cfg.cc:29](), [tests/MIPS_payload_32bits_test.cc:25]()

## Supported Architecture Testing Matrix

| Architecture | Test File | Payload Size | Key Features Tested |
|-------------|-----------|--------------|-------------------|
| **SPARC 32-bit BE** | `Sparc_payload_32bits_test.cc` | 36 bytes | Register windows, delayed branches |
| **x86-64 LE Windows** | `x86_payload_64bits_cfg.cc` | 144 bytes | CFG patching, indirect calls |
| **MIPS 32-bit BE** | `MIPS_payload_32bits_test.cc` | 88 bytes | GP register, T9 convention |

The testing framework supports expansion for additional architectures by following the established pattern of payload definition, mock setup, and output validation.

Sources: [tests/Sparc_payload_32bits_test.cc](), [tests/x86_payload_64bits_cfg.cc](), [tests/MIPS_payload_32bits_test.cc]()

---

# Page: Build System Details

# Build System Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [yagi/CMakeLists.txt](yagi/CMakeLists.txt)
- [yagi/src/idaloader.cc](yagi/src/idaloader.cc)

</details>



This document covers the advanced build configuration, dependency management, and packaging system used by Yagi developers. It details the CMake-based build system that handles multi-platform compilation, IDA SDK integration, and the creation of both 32-bit and 64-bit plugin variants.

For basic compilation instructions, see [Building from Source](#2.1). For testing infrastructure details, see [Testing Framework](#10.1).

## Build System Architecture

Yagi uses a hierarchical CMake build system that manages complex dependencies between Ghidra components, IDA SDK integration, and platform-specific configurations.

### CMake Build Structure

```mermaid
graph TD
    ROOT["CMakeLists.txt<br/>Project Root"]
    GHIDRA["ghidra/<br/>CMakeLists.txt"]
    YAGI["yagi/<br/>CMakeLists.txt"]
    LOADER["loader/<br/>CMakeLists.txt"]
    TESTS["tests/<br/>CMakeLists.txt"]
    
    FINDIDA["cmake/<br/>FindIdaSdk.cmake"]
    
    LIBBASE["libbase"]
    LIBSLEIGH["libsleigh"]
    LIBDECOMP["libdecomp"]
    
    YAGISTATIC["yagi_static"]
    YAGI32["yagi"]
    YAGI64["yagi64"]
    
    UNITTEST["yagi_unit_test"]
    
    ROOT --> GHIDRA
    ROOT --> YAGI
    ROOT --> LOADER
    ROOT --> TESTS
    ROOT --> FINDIDA
    
    GHIDRA --> LIBBASE
    GHIDRA --> LIBSLEIGH
    GHIDRA --> LIBDECOMP
    
    YAGI --> FINDIDA
    YAGI --> YAGISTATIC
    YAGI --> YAGI32
    YAGI --> YAGI64
    
    YAGISTATIC --> LIBDECOMP
    YAGI32 --> LIBDECOMP
    YAGI64 --> LIBDECOMP
    
    TESTS --> UNITTEST
    UNITTEST --> YAGISTATIC
```

**Sources:** [CMakeLists.txt:1-54](), [yagi/CMakeLists.txt:1-150]()

### Target Configuration Matrix

The build system creates multiple targets to support different IDA Pro configurations:

| Target | Purpose | Architecture | Linking |
|--------|---------|-------------|---------|
| `yagi_static` | Testing library | Platform native | Static |
| `yagi` | IDA Pro 32-bit plugin | 32-bit EA space | Shared |
| `yagi64` | IDA Pro 64-bit plugin | 64-bit EA space | Shared |

**Sources:** [yagi/CMakeLists.txt:32-33](), [yagi/CMakeLists.txt:84-85](), [yagi/CMakeLists.txt:120-121]()

## Dependency Management

### External Dependencies

```mermaid
graph LR
    subgraph "Required Dependencies"
        IDASDK["IDA SDK"]
        GHIDRASRC["Ghidra Source<br/>(submodule)"]
        BISON["Bison Parser"]
        FLEX["Flex Lexer"]
    end
    
    subgraph "Optional Dependencies"
        GTEST["Google Test<br/>(BUILD_TESTS=ON)"]
    end
    
    subgraph "Build Targets"
        YAGITARGETS["Yagi Targets"]
        TESTSTARGETS["Test Targets"]
    end
    
    IDASDK --> YAGITARGETS
    GHIDRASRC --> YAGITARGETS
    BISON --> YAGITARGETS
    FLEX --> YAGITARGETS
    
    GTEST --> TESTSTARGETS
    YAGITARGETS --> TESTSTARGETS
```

**Sources:** [yagi/CMakeLists.txt:71](), [CMakeLists.txt:36-38]()

### IDA SDK Integration

The build system uses a custom CMake module to locate and configure the IDA SDK:

```mermaid
graph TD
    FINDIDASDK["FindIdaSdk.cmake"]
    
    subgraph "Detection Logic"
        SEARCHPATH["IDA_SDK_SOURCE_DIR<br/>Environment Variable"]
        VALIDATION["include/ida.hpp<br/>Validation"]
    end
    
    subgraph "Platform Libraries"
        WINLIBS["Windows:<br/>ida.lib"]
        MACLIBS["macOS:<br/>libida64.dylib<br/>libida.dylib"]
        LINUXLIBS["Linux:<br/>libida64.so<br/>libida.so"]
    end
    
    subgraph "Architecture Variants"
        IDA32["IDA_SDK_LIBS_IDA32"]
        IDA64["IDA_SDK_LIBS_IDA64"]
    end
    
    FINDIDASDK --> SEARCHPATH
    SEARCHPATH --> VALIDATION
    VALIDATION --> WINLIBS
    VALIDATION --> MACLIBS  
    VALIDATION --> LINUXLIBS
    
    WINLIBS --> IDA32
    WINLIBS --> IDA64
    MACLIBS --> IDA32
    MACLIBS --> IDA64
    LINUXLIBS --> IDA32
    LINUXLIBS --> IDA64
```

**Sources:** [cmake/FindIdaSdk.cmake:3-41]()

## Platform-Specific Build Configurations

### Compiler Flags and Definitions

The build system applies platform-specific compiler settings:

| Platform | Compiler Flags | Preprocessor Definitions |
|----------|---------------|-------------------------|
| MSVC | `/MT` `/MTd` `/WX` | `__NT__` `__EA64__` (64-bit only) |
| GCC/Clang | Position independent code | Platform-specific |

**Sources:** [CMakeLists.txt:18-21](), [yagi/CMakeLists.txt:98](), [yagi/CMakeLists.txt:106](), [yagi/CMakeLists.txt:141]()

### MSVC-Specific Workarounds

The Windows build includes special handling for static library initialization:

```mermaid
graph TD
    STATICINIT["Static Initializer Problem"]
    LIBDECOMP["libdecomp<br/>(Static Library)"]
    PRINTLANG["PrintLanguage Singletons<br/>Not Registered"]
    
    WHOLEARCHIVE["/WHOLEARCHIVE:libbase.lib<br/>Linker Option"]
    SOLUTION["Force Static Constructor<br/>Execution"]
    
    STATICINIT --> LIBDECOMP
    LIBDECOMP --> PRINTLANG
    PRINTLANG --> WHOLEARCHIVE
    WHOLEARCHIVE --> SOLUTION
```

**Sources:** [yagi/CMakeLists.txt:108-111](), [yagi/CMakeLists.txt:143-146]()

## Source File Organization

### Static Library Components

The `yagi_static` target includes core functionality without IDA dependencies for testing:

| Component | Source Files | Purpose |
|-----------|-------------|---------|
| Actions | `yagiaction.cc` | Decompilation enhancement actions |
| Architecture | `yagiarchitecture.cc` | Core architecture abstraction |
| Symbols | `scope.cc`, `symbolinfo.cc` | Symbol and scope management |
| Types | `typemanager.cc` | Type system management |
| Core | `base.cc`, `ghidra.cc` | Base functionality and Ghidra integration |

**Sources:** [yagi/CMakeLists.txt:4-14]()

### Full Plugin Components

The complete plugin targets add IDA-specific implementations:

| Component | Source Files | Purpose |
|-----------|-------------|---------|
| Decompiler | `ghidradecompiler.cc` | Main decompilation interface |
| IDA Integration | `idatype.cc`, `idasymbol.cc`, `idaloader.cc` | IDA Pro backend implementations |
| Plugin Interface | `plugin.cc`, `yagi.cc` | IDA plugin entry points |
| Output | `print.cc` | Formatted output system |

**Sources:** [yagi/CMakeLists.txt:44-54]()

## Packaging System

### CPack Configuration

The build system uses CPack for creating distributable packages:

```mermaid
graph TD
    CPACK["CPack Integration"]
    
    subgraph "Windows Packaging"
        WIX["WIX Toolset"]
        MSI["MSI Installer"]
        UPGRADEGUID["Upgrade GUID<br/>3fceb3d1-542b-469d-a5af-7068f95e7a68"]
    end
    
    subgraph "Linux/macOS Packaging"
        TGZ["Source Tarball<br/>TGZ Format"]
    end
    
    subgraph "Installation Targets"
        PLUGINS["plugins/<br/>Directory"]
    end
    
    CPACK --> WIX
    CPACK --> TGZ
    WIX --> MSI
    MSI --> UPGRADEGUID
    
    MSI --> PLUGINS
    TGZ --> PLUGINS
```

**Sources:** [CMakeLists.txt:46-53](), [yagi/CMakeLists.txt:93-96](), [yagi/CMakeLists.txt:130-133]()

### Installation Layout

Both plugin targets install to the `plugins` directory for easy deployment to IDA Pro:

| File | Target Directory | Purpose |
|------|-----------------|---------|
| `yagi.dll/.so/.dylib` | `plugins/` | 32-bit IDA Pro plugin |
| `yagi64.dll/.so/.dylib` | `plugins/` | 64-bit IDA Pro plugin |

**Sources:** [yagi/CMakeLists.txt:94-95](), [yagi/CMakeLists.txt:131-132]()

## Build Options and Configuration

### CMake Options

| Option | Default | Effect |
|--------|---------|--------|
| `BUILD_TESTS` | `OFF` | Enables test target compilation |
| `IDA_SDK_SOURCE_DIR` | - | Path to IDA SDK root directory |

**Sources:** [CMakeLists.txt:8](), [cmake/FindIdaSdk.cmake:3]()

### Build Properties

The build system sets several global properties for consistency:

| Property | Value | Purpose |
|----------|-------|---------|
| `USE_FOLDERS` | `ON` | IDE project organization |
| `POSITION_INDEPENDENT_CODE` | `ON` | Required for shared libraries |
| `CMAKE_CXX_STANDARD` | `17` | C++17 language standard |

**Sources:** [CMakeLists.txt:11](), [CMakeLists.txt:13](), [yagi/CMakeLists.txt:33]()