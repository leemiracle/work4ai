# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [goomba.cpp](goomba.cpp)
- [images/mba1_after.png](images/mba1_after.png)
- [images/mba1_before.png](images/mba1_before.png)

</details>



## Purpose and Scope

This document provides a high-level overview of gooMBA, a Hex-Rays Decompiler plugin for deobfuscating Mixed Boolean-Arithmetic (MBA) expressions. It covers the plugin's purpose, core capabilities, system architecture, and integration with the IDA Pro environment.

For detailed installation and configuration instructions, see [Getting Started](#2). For in-depth technical details about expression processing algorithms, see [Expression Processing](#4). For formal verification implementation details, see [Formal Verification](#5).

## What is gooMBA

gooMBA is a sophisticated decompiler plugin that automatically identifies and simplifies obfuscated mathematical expressions commonly used in software protection schemes. It achieves this using several heuristics and algorithms to achieve orders-of-magnitude better performance than existing state-of-the-art solutions [README.md:3-6](). The plugin integrates directly with the Hex-Rays Decompiler's microcode optimization pipeline to transform complex Mixed Boolean-Arithmetic expressions into equivalent but simpler forms.

The plugin operates by intercepting the decompiler's optimization phase through the `hxe_glbopt` event and applying a series of specialized algorithms to detect, analyze, and simplify MBA expressions while ensuring mathematical correctness through formal verification.

**Sources:** [README.md:1-10](), [goomba.cpp:1-8]()

## Core Capabilities

gooMBA provides several key deobfuscation capabilities:

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Linear MBA Simplification** | Handles linear combinations and opaque predicates | `linear_expr_t` candidates |
| **Non-linear MBA Processing** | Normalizes complex Boolean-arithmetic combinations | `nonlin_expr_t` with transformation rules |
| **Oracle-based Optimization** | Uses pre-computed equivalence classes | `equiv_class_finder_t` system |
| **Formal Verification** | Ensures mathematical soundness via SMT solving | Z3 integration through `z3_converter_t` |
| **Sign Extension Handling** | Properly manages sign extension in linear functions | Built into linear expression processing |
| **Automatic Detection** | Identifies MBA patterns using heuristics | `is_mba()` and complexity scoring |

**Sources:** [README.md:11-16](), [goomba.cpp:340-370]()

## System Architecture

The following diagram shows gooMBA's integration with IDA Pro and its internal component structure:

### gooMBA Plugin Architecture

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        HEXRAYS["Hex-Rays Decompiler"]
        SDK["IDA SDK 8.2+"]
    end
    
    subgraph "gooMBA Plugin (goomba.cpp)"
        PLUGMOD["plugin_ctx_t"]
        CALLBACK["callback()"]
        RUNAH["run_ah_t"]
    end
    
    subgraph "Core Optimization Engine"
        OPTIMIZER["optimizer_t"]
        OPTRECURSE["optimize_insn_recurse()"]
    end
    
    subgraph "Expression Processing Pipeline"
        LINEAR["linear_expr_t"]
        NONLIN["nonlin_expr_t"] 
        EQUIV["equiv_class_finder_t"]
        SIMP["simp_lin_conj_expr_t"]
    end
    
    subgraph "Verification System"
        Z3CONV["z3_converter_t"]
        Z3["Z3 SMT Solver"]
    end
    
    subgraph "Configuration & Data"
        CONFIG["goomba.cfg"]
        ORACLE["Oracle Files (.oracle)"]
    end
    
    IDA --> HEXRAYS
    HEXRAYS --> PLUGMOD
    SDK --> PLUGMOD
    
    PLUGMOD --> CALLBACK
    PLUGMOD --> RUNAH
    CALLBACK --> OPTIMIZER
    
    OPTIMIZER --> OPTRECURSE
    OPTRECURSE --> LINEAR
    OPTRECURSE --> NONLIN
    OPTRECURSE --> EQUIV
    OPTRECURSE --> SIMP
    
    OPTIMIZER --> Z3CONV
    Z3CONV --> Z3
    
    CONFIG --> PLUGMOD
    ORACLE --> EQUIV
    
    PLUGMOD -.-> ORACLE
```

This architecture demonstrates how gooMBA operates as a bridge between the Hex-Rays decompiler's microcode representation and external verification systems while maintaining seamless integration with the IDA Pro environment.

**Sources:** [goomba.cpp:48-61](), [goomba.cpp:306-377](), [goomba.cpp:100-159]()

## Processing Pipeline

The following diagram illustrates how MBA expressions flow through gooMBA's optimization pipeline:

### MBA Expression Processing Flow

```mermaid
flowchart TD
    INPUT["minsn_t MBA Expression"]
    DETECT["MBA Detection (is_mba)"]
    CANDIDATES["Candidate Generation"]
    
    subgraph "Candidate Types"
        CLIN["Linear Candidates"]
        CNONLIN["Non-linear Candidates"] 
        CORACLE["Oracle Candidates"]
        CSIMP["Simplified Candidates"]
    end
    
    SCORE["Complexity Scoring"]
    VERIFY["Z3 Verification"]
    DECISION{"Verification Result"}
    SUBSTITUTE["substitute()"]
    OUTPUT["Optimized minsn_t"]
    SKIP["Keep Original"]
    
    INPUT --> DETECT
    DETECT --> CANDIDATES
    
    CANDIDATES --> CLIN
    CANDIDATES --> CNONLIN
    CORACLE -- "Loaded by init_oracle()" --> EQUIV_CLASS_FINDER[("equiv_class_finder_lazy_t")]
    CANDIDATES --> CORACLE
    CANDIDATES --> CSIMP
    
    CLIN --> SCORE
    CNONLIN --> SCORE
    CORACLE --> SCORE
    CSIMP --> SCORE
    
    SCORE --> VERIFY
    VERIFY --> DECISION
    
    DECISION -->|"Proven Equivalent"| SUBSTITUTE
    DECISION -->|"Timeout/Unproven"| SKIP
    
    SUBSTITUTE --> OUTPUT
```

The pipeline processes each `minsn_t` instruction by generating multiple candidate simplifications, ranking them by complexity, and formally verifying equivalence before applying any transformations. The `init_oracle()` function is responsible for loading pre-computed equivalence classes if an `MBA_ORACLE_PATH` is specified in `goomba.cfg` [goomba.cpp:64-97]().

**Sources:** [goomba.cpp:340-356](), [goomba.cpp:347-353](), [goomba.cpp:64-97]()

## Integration with Hex-Rays Decompiler

gooMBA integrates with the Hex-Rays Decompiler through a sophisticated event-driven architecture:

### Event Handling and Lifecycle

```mermaid
sequenceDiagram
    participant USER as "User"
    participant IDA as "IDA Pro"
    participant PLUGIN as "plugin_ctx_t"
    participant OPTIMIZER as "optimizer_t"
    participant Z3 as "Z3 Solver"
    
    USER->>IDA: "Load Binary"
    IDA->>PLUGIN: "init()"
    PLUGIN->>PLUGIN: "Read goomba.cfg"
    
    alt Automatic Mode (MBA_RUN_AUTOMATICALLY or VD_MBA_AUTO)
        IDA->>PLUGIN: "hxe_microcode event"
        PLUGIN->>PLUGIN: "plugmod_active = true"
    else Manual Mode  
        USER->>IDA: "Right-click menu"
        IDA->>PLUGIN: "run_ah_t::activate()"
        PLUGIN->>PLUGIN: "plugmod_active = true"
    end
    
    IDA->>PLUGIN: "hxe_glbopt event"
    PLUGIN->>PLUGIN: "init_oracle()"
    
    loop For Each minsn_t
        PLUGIN->>OPTIMIZER: "optimize_insn_recurse()"
        OPTIMIZER->>Z3: "Verify equivalence"
        Z3-->>OPTIMIZER: "Proof result"
        OPTIMIZER-->>PLUGIN: "Optimization result"
    end
    
    PLUGIN->>IDA: "MERR_LOOP or MERR_OK"
```

The plugin leverages three key integration points:
- **`hxe_microcode`**: Detects when microcode is generated and can enable automatic processing. The `always_on()` function checks for the `VD_MBA_AUTO` environment variable to force automatic execution [goomba.cpp:25-28]().
- **`hxe_glbopt`**: Integrates with the global optimization phase for expression processing.
- **`hxe_populating_popup`**: Adds the manual activation option to the context menu. The `run_ah_t::update()` method ensures the action is only enabled for pseudocode views [goomba.cpp:38-43]().

**Sources:** [goomba.cpp:306-377](), [goomba.cpp:162-172](), [goomba.cpp:380-391](), [goomba.cpp:25-28](), [goomba.cpp:38-43]()

## Key Components Overview

The following table summarizes gooMBA's primary components and their responsibilities:

| Component | Class/Function | Responsibility |
|-----------|----------------|----------------|
| **Plugin Core** | `plugin_ctx_t` | Main plugin context, configuration management, event handling |
| **Optimization Engine** | `optimizer_t` | Coordinates MBA detection and simplification algorithms |
| **Linear Processor** | `linear_expr_t` | Handles linear MBA expressions and opaque predicates |
| **Non-linear Processor** | `nonlin_expr_t` | Processes complex Boolean-arithmetic combinations |
| **Oracle System** | `equiv_class_finder_lazy_t` | Manages pre-computed equivalence classes, loaded via `init_oracle()` [goomba.cpp:89]() |
| **Verification** | `z3_converter_t` | Converts expressions to Z3 format for formal verification |
| **Configuration** | `read_config_file()` | Loads settings from `goomba.cfg` [goomba.cpp:111-119]() |
| **User Interface** | `run_ah_t` | Handles manual plugin activation [goomba.cpp:31-44]() |

The plugin follows a modular design where each component has a specific role in the MBA deobfuscation pipeline, allowing for maintainable and extensible code while ensuring mathematical correctness through formal verification.

**Sources:** [goomba.cpp:48-61](), [goomba.cpp:111-119](), [goomba.cpp:31-44](), [goomba.cpp:64-97](), [goomba.cpp:89]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILDING.md](BUILDING.md)
- [goomba.cfg](goomba.cfg)

</details>



This page provides an overview of the prerequisites, installation process, and initial setup required to build and use the gooMBA plugin with IDA Pro. It covers the essential steps to get the plugin operational, including dependency management, build configuration, and basic deployment.

For detailed build instructions and platform-specific considerations, see [Building and Installation](#2.1). For configuration options and customization, see [Configuration](#2.2). For understanding the internal architecture after installation, see [Architecture Overview](#3).

## Requirements and Dependencies

gooMBA requires several key components to function properly:

| Component | Version | Purpose |
|-----------|---------|---------|
| IDA SDK | 8.2 or later | Plugin framework and decompiler API access |
| Z3 SMT Solver | Latest release | Formal verification of expression equivalence |
| C++ Compiler | SDK-compatible | Building the plugin binaries |
| Make | Standard | Build system automation |

Sources: [BUILDING.md:6-6]()

### Installation Flow Overview

The installation process follows a standard pattern for IDA Pro plugins with external dependencies:

```mermaid
flowchart TD
    A["Setup IDA SDK"] --> B["Download Z3 Binaries"]
    B --> C["Extract gooMBA Source"]
    C --> D["Configure Build Environment"]
    D --> E["Build Plugin"]
    E --> F["Copy Files to IDA"]
    F --> G["Configure Plugin"]
    G --> H["Test Installation"]
    
    D --> D1["Set Z3_BIN and Z3_INCLUDE"]
    D --> D2["Verify makefile paths"]
    
    E --> E1["Compile goomba core"]
    E --> E2["Link Z3 library"]
    E --> E3["Generate plugin binaries"]
    
    F --> F1["Copy plugin files"]
    F --> F2["Copy Z3 libraries"] 
    F --> F3["Copy configuration"]
```

Sources: [BUILDING.md:1-47]()

## Build System Architecture

The build system centers around a makefile that orchestrates compilation of multiple source modules and manages Z3 integration:

```mermaid
graph TB
    subgraph "Source Modules"
        goomba_cpp["goomba.cpp<br/>Plugin Entry Point"]
        heuristics_cpp["heuristics.cpp<br/>MBA Detection"]
        smt_convert_cpp["smt_convert.cpp<br/>Z3 Conversion"]
        linear_exprs_cpp["linear_exprs.cpp<br/>Linear Expression Handler"]
        optimizer_cpp["optimizer.cpp<br/>Core Optimization Engine"]
        equiv_class_cpp["equiv_class.cpp<br/>Equivalence Manager"]
        file_cpp["file.cpp<br/>File Operations"]
        parser_cpp["msynth_parser.cpp<br/>Expression Parser"]
        lookup_cpp["bitwise_expr_lookup_tbl.cpp<br/>Lookup Tables"]
    end
    
    subgraph "Build Configuration"
        makefile_main["makefile<br/>PROC=goomba"]
        plugin_mak["../plugin.mak<br/>IDA SDK Integration"]
        goomba_cfg["goomba.cfg<br/>Plugin Configuration"]
    end
    
    subgraph "External Dependencies"
        z3_bin["Z3_BIN<br/>z3/bin/"]
        z3_include["Z3_INCLUDE<br/>z3/include/"]
        ida_sdk["IDA SDK<br/>Headers and Libraries"]
    end
    
    subgraph "Output Artifacts"
        plugin_binary["goomba plugin files"]
        libz3["libz3 shared library"]
        config_file["goomba.cfg"]
    end
    
    makefile_main --> plugin_mak
    makefile_main --> goomba_cfg
    
    goomba_cpp --> plugin_binary
    heuristics_cpp --> plugin_binary
    smt_convert_cpp --> plugin_binary
    linear_exprs_cpp --> plugin_binary
    optimizer_cpp --> plugin_binary
    equiv_class_cpp --> plugin_binary
    file_cpp --> plugin_binary
    parser_cpp --> plugin_binary
    lookup_cpp --> plugin_binary
    
    z3_bin --> libz3
    z3_include --> plugin_binary
    ida_sdk --> plugin_binary
    
    plugin_mak --> plugin_binary
    goomba_cfg --> config_file
```

Sources: [goomba.cfg:1-17]()

## Quick Start Process

### 1. Environment Setup

Extract the gooMBA source into your IDA SDK plugins directory, for example, `C:\idasdk_pro82\plugins\goomba`. [BUILDING.md:10-11]()

Download Z3 binaries and extract them into the `z3` subdirectory within the gooMBA source directory. This should result in the following structure:
```
goomba/z3/bin/       # Z3 executables and libraries
goomba/z3/include/   # Z3 header files
```
Alternatively, you can set the `Z3_BIN` and `Z3_INCLUDE` environment variables to point to the Z3 directories elsewhere. [BUILDING.md:13-21]()

### 2. Build Process

The makefile handles both plugin compilation and Z3 library integration. Navigate to the `goomba` directory within your IDA SDK plugins folder and execute the appropriate `make` command:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "makefile"
    participant SDK as "IDA SDK"
    participant Z3 as "Z3 Libraries"
    participant Output as "Build Output"
    
    Dev->>Make: "make -j" or "make __EA64__=1 -j"
    Make->>SDK: "Include plugin.mak"
    Make->>Z3: "Copy libz3 libraries"
    Make->>Make: "Compile source modules"
    
    loop For each source file
        Make->>Make: "Add Z3_INCLUDE to compiler flags"
        Make->>Output: "Generate object files"
    end
    
    Make->>Output: "Link plugin binary"
    Make->>Output: "Copy goomba.cfg"
    Make->>Output: "Copy libz3 to runtime location"
    Make->>Dev: "Build complete"
```

Use `make -j` for 32-bit IDA or `make __EA64__=1 -j` for IDA64. [BUILDING.md:23-25]()

### 3. Deployment Structure

After building, the generated files must be copied from the SDK's `bin` directory to your IDA installation directory (or user directory). [BUILDING.md:27-28]()

| Source Location (Example) | Target Location (Example) | Purpose |
|---------------------------|---------------------------|---------|
| `C:\idasdk_pro82\bin\plugins\goomba*` | `C:\Program Files\IDA Pro 8.2\plugins\` | Plugin binaries |
| `C:\idasdk_pro82\bin\cfg\goomba.cfg` | `C:\Program Files\IDA Pro 8.2\cfg\` | Configuration file |
| `C:\idasdk_pro82\bin\libz3.*` | `C:\Program Files\IDA Pro 8.2\` | Z3 runtime libraries |

Sources: [BUILDING.md:29-47]()

### 4. Verification

Once installed, gooMBA integrates with IDA Pro through several mechanisms:

- **Automatic activation**: The plugin can engage automatically when the decompiler is invoked if `MBA_RUN_AUTOMATICALLY` is set to `YES` in `goomba.cfg`. [goomba.cfg:7-9]()
- **Manual activation**: Available via right-click context menu "De-obfuscate arithmetic expressions".
- **Configuration**: Controlled through `goomba.cfg` settings for timeouts, oracle paths, and behavior. [goomba.cfg:10-17]()

## Platform-Specific Considerations

The build system accommodates different platforms through conditional compilation and specific deployment steps for Z3 libraries. For example, macOS requires `install_name_tool` to adjust library paths. [BUILDING.md:44-45]()

```mermaid
graph LR
    subgraph "Platform Detection"
        NT["__NT__<br/>Windows"]
        MAC["__MAC__<br/>macOS"]
        UNIX["Default<br/>Unix/Linux"]
    end
    
    subgraph "Linking Strategy"
        NT --> WINLIB["libz3.lib<br/>Import Library"]
        MAC --> MACLIB["-lz3<br/>Dynamic Library"]
        UNIX --> UNIXLIB["-lz3<br/>Shared Object"]
    end
    
    subgraph "Post-Build Actions"
        MAC --> INSTALL_NAME["install_name_tool<br/>@rpath/libz3.dylib"]
        NT --> NOCOPY["No special action"]
        UNIX --> NOCOPY2["No special action"]
    end
```

Sources: [BUILDING.md:29-47]()

## Next Steps

After successful installation:

1. **Review Configuration**: Examine `goomba.cfg` to understand available options - see [Configuration](#2.2). This file allows customization of settings like `MBA_Z3_TIMEOUT` and `MBA_ORACLE_PATH`. [goomba.cfg:10-17]()
2. **Test Basic Functionality**: Open an IDA database with MBA-obfuscated code and verify the plugin loads.
3. **Understand Architecture**: Learn how the optimization engine works - see [Architecture Overview](#3).
4. **Explore Expression Processing**: Understand the different types of mathematical expressions handled - see [Expression Processing](#4).

The plugin will be ready to deobfuscate Mixed Boolean-Arithmetic expressions in your reverse engineering workflow once these steps are completed.

Sources: [BUILDING.md:1-47](), [goomba.cfg:1-17]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [BUILDING.md](BUILDING.md)
- [makefile](makefile)
- [z3/readme.txt](z3/readme.txt)

</details>



This document provides detailed instructions for building the gooMBA plugin from source code and installing it in IDA Pro. It covers dependency management, build configuration, compilation, and platform-specific installation procedures.

For information about configuring the plugin after installation, see [Configuration](#2.2). For details about the build system architecture, see [Build System Details](#7.1).

## Prerequisites

### Required Dependencies

gooMBA requires two primary dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| IDA SDK | 8.2 or later | Plugin development framework and Hex-Rays API |
| Z3 SMT Solver | Latest release | Formal verification backend for expression equivalence |

### Supported Platforms

gooMBA supports cross-platform builds for:

- Windows (32-bit and 64-bit IDA)
- Linux (32-bit and 64-bit IDA) 
- macOS (32-bit and 64-bit IDA)

**Sources**: [BUILDING.md:6](), [makefile:22-34]()

## Build Environment Setup

### Directory Structure Setup

The build process requires a specific directory structure within the IDA SDK:

**Build Environment Directory Structure**
```mermaid
graph TD
    SDK["IDA_SDK_ROOT<br/>(e.g., C:\idasdk_pro82)"]
    PLUGINS["plugins/"]
    GOOMBA["goomba/"]
    Z3["z3/"]
    BIN_DIR["bin/"]
    INCLUDE_DIR["include/"]
    
    SDK --> PLUGINS
    PLUGINS --> GOOMBA
    GOOMBA --> Z3
    Z3 --> BIN_DIR
    Z3 --> INCLUDE_DIR
    
    GOOMBA_SRC["goomba.cpp<br/>optimizer.cpp<br/>smt_convert.cpp<br/>heuristics.cpp"]
    MAKEFILE["makefile"]
    CONFIG["goomba.cfg"]
    
    GOOMBA --> GOOMBA_SRC
    GOOMBA --> MAKEFILE
    GOOMBA --> CONFIG
```

### Setup Steps

1. **Copy gooMBA source**: Place the entire gooMBA source tree under the SDK's `plugins` directory
   - Example path: `C:\idasdk_pro82\plugins\goomba`

2. **Download Z3 binaries**: Extract Z3 release binaries into the `z3` subdirectory
   - Required structure: `z3/bin/` and `z3/include/`
   - Alternative: Set environment variables `Z3_BIN` and `Z3_INCLUDE` to point to directories elsewhere

**Sources**: [BUILDING.md:10-20](), [makefile:16-20](), [z3/readme.txt:1]()

## Build Configuration

### Build System Components

**Build System Architecture**
```mermaid
graph LR
    MAKEFILE["makefile"]
    PLUGIN_MAK["../plugin.mak"]
    Z3_CONFIG["Z3_BIN<br/>Z3_INCLUDE"]
    PLATFORM_CONFIG["Platform Detection<br/>(__NT__, __MAC__)"]
    
    subgraph "Build_Targets"
        PROC["PROC=goomba"]
        GOALS["GOALS += libz3"]
        OBJECTS["O2=heuristics<br/>O3=smt_convert<br/>O4=linear_exprs<br/>O5=msynth_parser<br/>O6=bitwise_expr_lookup_tbl<br/>O7=optimizer<br/>O8=equiv_class<br/>O9=file"]
    end
    
    subgraph "Source_Compilation"
        GOOMBA_O["goomba.o"]
        HEURISTICS_O["heuristics.o"]
        SMT_CONVERT_O["smt_convert.o"]
        LINEAR_EXPRS_O["linear_exprs.o"]
        MSYNTH_PARSER_O["msynth_parser.o"]
        BITWISE_EXPR_LOOKUP_TBL_O["bitwise_expr_lookup_tbl.o"]
        OPTIMIZER_O["optimizer.o"]
        EQUIV_CLASS_O["equiv_class.o"]
        FILE_O["file.o"]
    end
    
    MAKEFILE --> PLUGIN_MAK
    MAKEFILE --> Z3_CONFIG
    MAKEFILE --> PLATFORM_CONFIG
    MAKEFILE --> PROC
    MAKEFILE --> GOALS
    MAKEFILE --> OBJECTS
    
    OBJECTS --> GOOMBA_O
    OBJECTS --> HEURISTICS_O
    OBJECTS --> SMT_CONVERT_O
    OBJECTS --> LINEAR_EXPRS_O
    OBJECTS --> MSYNTH_PARSER_O
    OBJECTS --> BITWISE_EXPR_LOOKUP_TBL_O
    OBJECTS --> OPTIMIZER_O
    OBJECTS --> EQUIV_CLASS_O
    OBJECTS --> FILE_O
```

The `makefile` [makefile:1-14]() defines key object files corresponding to gooMBA's core systems:
- `goomba` - Main plugin entry point [makefile:1]()
- `heuristics` - MBA detection and complexity analysis [makefile:4]()
- `smt_convert` - Z3 SMT-LIB conversion layer [makefile:5]()
- `linear_exprs` - Linear expression candidate generation [makefile:6]()
- `msynth_parser` - Expression parsing and synthesis [makefile:7]()
- `bitwise_expr_lookup_tbl` - Bitwise expression lookup table handling [makefile:8]()
- `optimizer` - Core optimization engine and orchestration [makefile:9]()
- `equiv_class` - Equivalence class management and oracle lookup [makefile:10]()
- `file` - File operations and utilities [makefile:11]()

**Sources**: [makefile:1-14]()

## Building Process

### Compilation Commands

Build the appropriate version of gooMBA using these commands in the gooMBA directory:

| Target | Command | Description |
|--------|---------|-------------|
| 32-bit IDA | `make -j` | Default build for 32-bit IDA Pro |
| 64-bit IDA | `make __EA64__=1 -j` | Build for 64-bit IDA Pro |

**Sources**: [BUILDING.md:23-25]()

### Build Dependencies and Linking

**Compilation and Linking Process**
```mermaid
graph TD
    subgraph "Source_Files"
        GOOMBA_CPP["goomba.cpp"]
        HEURISTICS_CPP["heuristics.cpp"]
        SMT_CONVERT_CPP["smt_convert.cpp"]
        OPTIMIZER_CPP["optimizer.cpp"]
        LINEAR_EXPRS_CPP["linear_exprs.cpp"]
        EQUIV_CLASS_CPP["equiv_class.cpp"]
        MSYNTH_PARSER_CPP["msynth_parser.cpp"]
        BITWISE_EXPR_LOOKUP_TBL_CPP["bitwise_expr_lookup_tbl.cpp"]
        FILE_CPP["file.cpp"]
    end
    
    subgraph "Z3_Integration"
        Z3_HEADERS["Z3_INCLUDE/z3++.h<br/>Z3_INCLUDE/c++/"]
        Z3_LIBRARY["Z3_BIN/libz3"]
    end
    
    subgraph "Platform_Linking"
        WINDOWS_LINK["libz3.lib (import)"]
        UNIX_LINK["-L$(R) -lz3 (direct)"]
        MACOS_POST["install_name_tool"]
    end
    
    subgraph "Build_Outputs"
        PLUGIN_LIB["goomba plugin"]
        LIBZ3_COPY["libz3.dll/so/dylib"]
        CONFIG_COPY["goomba.cfg"]
    end
    
    GOOMBA_CPP --> PLUGIN_LIB
    HEURISTICS_CPP --> PLUGIN_LIB
    SMT_CONVERT_CPP --> PLUGIN_LIB
    OPTIMIZER_CPP --> PLUGIN_LIB
    LINEAR_EXPRS_CPP --> PLUGIN_LIB
    EQUIV_CLASS_CPP --> PLUGIN_LIB
    MSYNTH_PARSER_CPP --> PLUGIN_LIB
    BITWISE_EXPR_LOOKUP_TBL_CPP --> PLUGIN_LIB
    FILE_CPP --> PLUGIN_LIB
    
    Z3_HEADERS --> PLUGIN_LIB
    Z3_LIBRARY --> WINDOWS_LINK
    Z3_LIBRARY --> UNIX_LINK
    
    PLUGIN_LIB --> MACOS_POST
    WINDOWS_LINK --> PLUGIN_LIB
    UNIX_LINK --> PLUGIN_LIB
    
    Z3_LIBRARY --> LIBZ3_COPY
    PLUGIN_LIB --> CONFIG_COPY
```

The build process includes Z3 headers for all source files [makefile:36-44]() and handles platform-specific linking:

- **Windows**: Links to `libz3.lib` import library [makefile:30]()
- **Unix/Linux**: Links directly to shared library with `-L$(R) -lz3` [makefile:33]()
- **macOS**: Uses `install_name_tool` to set proper `@rpath` library paths [makefile:24]()

**Sources**: [makefile:28-48]()

## Installation Process

### File Installation Mapping

After building, copy the generated files from the SDK's `bin` directory to your IDA installation:

**Installation File Mapping**
```mermaid
graph LR
    subgraph "SDK_Build_Output"
        SDK_PLUGINS["idasdk/bin/plugins/goomba*"]
        SDK_CFG["idasdk/bin/cfg/goomba.cfg"]
        SDK_Z3["idasdk/bin/libz3.*"]
    end
    
    subgraph "Windows_Target"
        WIN_PLUGINS["Program Files/IDA Pro 8.2/plugins/"]
        WIN_CFG["Program Files/IDA Pro 8.2/cfg/"]
        WIN_ROOT["Program Files/IDA Pro 8.2/"]
    end
    
    subgraph "Linux_Target"
        LINUX_PLUGINS["/path/to/ida82/plugins/"]
        LINUX_CFG["/path/to/ida82/cfg/"]
        LINUX_ROOT["/path/to/ida82/"]
    end
    
    subgraph "macOS_Target"
        MAC_PLUGINS["ida.app/Contents/MacOS/plugins/"]
        MAC_CFG["ida.app/Contents/MacOS/cfg/"]
        MAC_ROOT["ida.app/Contents/MacOS/"]
        MAC64_ROOT["ida64.app/Contents/MacOS/"]
    end
    
    SDK_PLUGINS --> WIN_PLUGINS
    SDK_CFG --> WIN_CFG
    SDK_Z3 --> WIN_ROOT
    
    SDK_PLUGINS --> LINUX_PLUGINS
    SDK_CFG --> LINUX_CFG
    SDK_Z3 --> LINUX_ROOT
    
    SDK_PLUGINS --> MAC_PLUGINS
    SDK_CFG --> MAC_CFG
    SDK_Z3 --> MAC_ROOT
    SDK_Z3 --> MAC64_ROOT
```

### Platform-Specific Installation Details

#### Windows Installation
Copy files to the main IDA Pro installation directory:
```
C:\idasdk_pro82\bin\plugins\goomba* → C:\Program Files\IDA Pro 8.2\plugins\
C:\idasdk_pro82\bin\cfg\goomba.cfg → C:\Program Files\IDA Pro 8.2\cfg\
C:\idasdk_pro82\bin\libz3.* → C:\Program Files\IDA Pro 8.2\
```

#### Linux Installation  
Copy files to the IDA installation directory:
```
/path/to/idasdk_pro82/bin/plugins/goomba* → /path/to/ida82/plugins/
/path/to/idasdk_pro82/bin/cfg/goomba.cfg → /path/to/ida82/cfg/
/path/to/idasdk_pro82/bin/libz3.* → /path/to/ida82/
```

#### macOS Installation
Copy files to the IDA application bundle:
```
/path/to/idasdk_pro82/bin/plugins/goomba* → /path/to/ida82/ida.app/Contents/MacOS/plugins/
/path/to/idasdk_pro82/bin/cfg/goomba.cfg → /path/to/ida82/ida.app/Contents/MacOS/cfg/
/path/to/idasdk_pro82/bin/libz3.* → /path/to/ida82/ida.app/Contents/MacOS/
/path/to/idasdk_pro82/bin/libz3.* → /path/to/ida82/ida64.app/Contents/MacOS/
```

**Sources**: [BUILDING.md:27-46]()

## Platform-Specific Build Considerations

### macOS Dynamic Library Handling

The macOS build includes special post-processing to handle dynamic library paths using the `install_name_tool` utility:

```bash
install_name_tool -change libz3.dylib @rpath/libz3.dylib $@
```

This ensures the Z3 library can be located at runtime using relative paths within the IDA application bundle [makefile:22-26]().

### Z3 Library Copy Process

The build system automatically handles Z3 library copying through the makefile target:

```makefile
$(R)libz3$(DLLEXT): $(Z3_BIN)libz3$(DLLEXT)
	$(Q)$(CP) $? $@
```

The library is copied from the Z3 `bin` directory to the build output directory during compilation [makefile:47-48]().

**Sources**: [makefile:22-48]()

## Build Verification

After installation, verify the plugin is correctly installed:

| Verification Step | Expected Result |
|-------------------|-----------------|
| **IDA Pro startup** | No error messages about missing dependencies |
| **Plugin loading** | gooMBA appears in plugin list or loads silently |
| **Z3 dependency** | No missing DLL/shared library errors |
| **Configuration** | `goomba.cfg` loads without errors |
| **Integration** | Right-click menu shows "De-obfuscate arithmetic expressions" option |

The plugin integrates with IDA's Hex-Rays decompiler and should be available through the context menu when viewing decompiled code. The plugin will automatically activate during microcode optimization passes if configured for automatic operation.

**Sources**: [BUILDING.md:1-47](), [makefile:1-134]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goomba.cfg](goomba.cfg)
- [goomba.cpp](goomba.cpp)

</details>



This document explains the configuration system for the gooMBA plugin, including the configuration file format, available options, environment variables, and how configuration affects plugin behavior during execution.

For information about building and installing gooMBA, see [Building and Installation](#2.1). For details about the plugin's integration with IDA Pro, see [Plugin Integration](#3.1).

## Configuration File Overview

gooMBA uses a configuration file named `goomba.cfg` to control its behavior. This file uses IDA Pro's standard configuration format and is automatically loaded during plugin initialization.

The configuration file defines four primary settings that control:
- Automatic activation behavior
- Z3 SMT solver timeout and fallback behavior  
- Oracle file location for pre-computed equivalences

## Configuration Options

The following table describes all available configuration options:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `MBA_RUN_AUTOMATICALLY` | Boolean | `NO` | Enables automatic plugin activation when decompiler runs |
| `MBA_Z3_TIMEOUT` | Integer | `1000` | Timeout in milliseconds for Z3 verification proofs |
| `MBA_Z3_ASSUME_TIMEOUTS_CORRECT` | Boolean | `YES` | Assume simplifications are correct when Z3 times out |
| `MBA_ORACLE_PATH` | String | `""` | File path to MBA oracle containing pre-computed equivalences |

### MBA_RUN_AUTOMATICALLY

Controls whether the plugin activates automatically when the decompiler processes functions. When set to `NO` (default), users must manually trigger optimization via the right-click context menu. When set to `YES`, the plugin will automatically process all functions during decompilation.

### MBA_Z3_TIMEOUT

Specifies the timeout in milliseconds for Z3 SMT solver verification. Set to `0` to disable Z3 verification entirely and rely only on heuristic checks. Higher values allow more complex proofs but may slow down analysis.

### MBA_Z3_ASSUME_TIMEOUTS_CORRECT

When Z3 verification times out, this setting determines whether the plugin should assume the proposed simplification is correct. When set to `YES`, timeouts are treated as successful verifications. When set to `NO`, timeouts are treated as failures and the original expression is preserved.

### MBA_ORACLE_PATH

Path to a pre-computed oracle file containing MBA equivalence classes. Oracle files significantly improve performance by providing instant lookups for known MBA patterns. Leave empty to disable oracle-based optimization and use only algorithmic methods.

Sources: [goomba.cfg:1-17]()

## Environment Variables

In addition to the configuration file, gooMBA recognizes several environment variables that can override or supplement the file-based configuration:

```mermaid
flowchart TD
    ENV_AUTO["VD_MBA_AUTO"] --> AUTO_ON["always_on() = true"]
    ENV_ORACLE["VD_MBA_ORACLE_PATH"] --> ORACLE_PATH["oracle_path override"]
    ENV_MSYNTH["VD_MSYNTH_PATH"] --> MSYNTH_MODE["create_minsns_file() and exit"]
    ENV_MINSNS["VD_MBA_MINSNS_PATH"] --> ORACLE_MODE["create_oracle_file() and exit"]
    
    CONFIG_FILE["goomba.cfg"] --> READ_CONFIG["read_config_file()"]
    READ_CONFIG --> PLUGIN_CTX["plugin_ctx_t members"]
    
    AUTO_ON --> PLUGIN_CTX
    ORACLE_PATH --> PLUGIN_CTX
```
**Diagram: Configuration Flow with Environment Variables**

### Runtime Environment Variables

- `VD_MBA_AUTO`: Forces the plugin to always be active, bypassing the `MBA_RUN_AUTOMATICALLY` setting [goomba.cpp:25-28]()
- `VD_MBA_ORACLE_PATH`: Overrides the `MBA_ORACLE_PATH` configuration file setting [goomba.cpp:80-81]()

### Development Environment Variables

- `VD_MSYNTH_PATH`: Triggers generation of a binary minsns file from text input and exits [goomba.cpp:121-136]()
- `VD_MBA_MINSNS_PATH`: Triggers generation of an oracle file from binary minsns input and exits [goomba.cpp:138-156]()

Sources: [goomba.cpp:25-28](), [goomba.cpp:80-81](), [goomba.cpp:121-156]()

## Configuration Loading Process

The configuration loading process occurs during plugin initialization and follows a specific sequence:

```mermaid
sequenceDiagram
    participant INIT as "init()"
    participant CONFIG as "read_config_file()"
    participant PLUGMOD as "plugin_ctx_t"
    participant ENV as "Environment Variables"
    
    INIT->>PLUGMOD: "Create plugin_ctx_t instance"
    INIT->>CONFIG: "read_config_file('goomba', cfgopts, ...)"
    CONFIG->>PLUGMOD: "Set run_automatically (plugin_ctx_t::run_automatically)"
    CONFIG->>PLUGMOD: "Set optimizer.z3_timeout (optimizer_t::z3_timeout)"
    CONFIG->>PLUGMOD: "Set oracle_path (plugin_ctx_t::oracle_path)"
    CONFIG->>PLUGMOD: "Set optimizer.z3_assume_timeouts_correct (optimizer_t::z3_assume_timeouts_correct)"
    
    INIT->>ENV: "Check VD_MSYNTH_PATH (qgetenv)"
    ENV->>INIT: "Process msynth mode if set (create_minsns_file)"
    INIT->>ENV: "Check VD_MBA_MINSNS_PATH (qgetenv)"
    ENV->>INIT: "Process oracle generation if set (create_oracle_file)"
    
    INIT->>PLUGMOD: "Return configured plugin"
```
**Diagram: Configuration Loading Sequence**

The configuration options are mapped to `cfgopt_t` structures that define the relationship between configuration keys and plugin member variables:

- `MBA_RUN_AUTOMATICALLY` → `plugmod->run_automatically` [goomba.cpp:113]()
- `MBA_Z3_TIMEOUT` → `plugmod->optimizer.z3_timeout` [goomba.cpp:114]()
- `MBA_ORACLE_PATH` → `plugmod->oracle_path` [goomba.cpp:115]()
- `MBA_Z3_ASSUME_TIMEOUTS_CORRECT` → `plugmod->optimizer.z3_assume_timeouts_correct` [goomba.cpp:116]()

Sources: [goomba.cpp:111-119]()

## Runtime Configuration Effects

The configuration settings directly influence plugin behavior during execution:

```mermaid
flowchart TD
    START["Plugin Execution"] --> CHECK_AUTO{"MBA_RUN_AUTOMATICALLY or VD_MBA_AUTO?"}
    CHECK_AUTO -->|YES| ACTIVATE["Set plugin_ctx_t::plugmod_active = true"]
    CHECK_AUTO -->|NO| MANUAL["Wait for manual activation"]
    
    MANUAL --> USER_ACTION["User right-click menu (run_ah_t::activate)"]
    USER_ACTION --> ACTIVATE
    
    ACTIVATE --> ORACLE_CHECK{"plugin_ctx_t::oracle_path configured?"}
    ORACLE_CHECK -->|YES| LOAD_ORACLE["plugin_ctx_t::init_oracle()"]
    ORACLE_CHECK -->|NO| SKIP_ORACLE["Skip oracle loading"]
    
    LOAD_ORACLE --> OPTIMIZE["optimizer_t::optimize_insn_recurse()"]
    SKIP_ORACLE --> OPTIMIZE
    
    OPTIMIZE --> Z3_CHECK{"optimizer_t::z3_timeout > 0?"}
    Z3_CHECK -->|YES| Z3_VERIFY["Z3 verification with timeout"]
    Z3_CHECK -->|NO| HEURISTIC["Heuristic-only verification"]
    
    Z3_VERIFY --> TIMEOUT_CHECK{"Z3 timed out?"}
    TIMEOUT_CHECK -->|YES| ASSUME_CHECK{"optimizer_t::z3_assume_timeouts_correct?"}
    TIMEOUT_CHECK -->|NO| REJECT["Keep original expression"]
    
    ASSUME_CHECK -->|YES| APPLY["Apply optimization"]
    ASSUME_CHECK -->|NO| REJECT
    
    HEURISTIC --> APPLY
```
**Diagram: Runtime Behavior based on Configuration**

### Automatic vs Manual Activation

When `MBA_RUN_AUTOMATICALLY` is enabled or `VD_MBA_AUTO` is set, the plugin automatically activates during the `hxe_microcode` event. This is reflected by `plugin_ctx_t::plugmod_active` being set to `true` [goomba.cpp:50](). Otherwise, users must manually trigger optimization through the "De-obfuscate arithmetic expressions" context menu action, which calls `run_ah_t::activate` [goomba.cpp:162-172]().

### Oracle Initialization

If an oracle path (`plugin_ctx_t::oracle_path`) is configured, the plugin attempts to load the oracle file during the first optimization pass via `plugin_ctx_t::init_oracle()` [goomba.cpp:64-97](). The oracle loading is protected by the `inited_oracle` flag [goomba.cpp:68-69]() to ensure it only occurs once per session. Oracle files can be disabled for specific databases by creating a `.disable_oracle` file alongside the IDB file [goomba.cpp:71-77]().

### Z3 Verification Behavior

The Z3 timeout setting (`optimizer_t::z3_timeout`) controls formal verification behavior:
- When `MBA_Z3_TIMEOUT > 0`: Z3 verification is attempted with the specified timeout.
- When `MBA_Z3_TIMEOUT = 0`: Only heuristic verification is used.
- When Z3 times out: The `MBA_Z3_ASSUME_TIMEOUTS_CORRECT` setting (`optimizer_t::z3_assume_timeouts_correct`) determines whether to accept or reject the optimization.

Sources: [goomba.cpp:64-97](), [goomba.cpp:312-318](), [goomba.cpp:329-370]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goomba.cpp](goomba.cpp)
- [optimizer.hpp](optimizer.hpp)

</details>



This document provides a comprehensive overview of gooMBA's internal architecture, explaining how the plugin integrates with IDA Pro's Hex-Rays Decompiler and the relationships between its major components. It covers the plugin framework, optimization engine, expression processing pipeline, and supporting systems that enable Mixed Boolean-Arithmetic (MBA) deobfuscation.

For specific details about plugin integration mechanics, see [Plugin Integration](#3.1). For deep technical details about the optimization algorithms, see [Optimization Engine](#3.2).

## Core System Components

gooMBA is structured as a sophisticated IDA Pro plugin built around several interconnected systems that work together to identify, analyze, and simplify MBA expressions in decompiled code.

### Plugin Architecture Overview

```mermaid
graph TB
    subgraph "IDA_Pro_Environment" ["IDA Pro Environment"]
        IDA["IDA Pro/Teams"]
        SDK["Hex-Rays SDK 8.2+"]
        DECOMPILER["Hex-Rays Decompiler"]
    end
    
    subgraph "Plugin_Core" ["gooMBA Plugin Core"]
        PLUGMOD["plugin_ctx_t"]
        MAIN_CPP["goomba.cpp"]
        CONFIG["goomba.cfg"]
        ACTION_HANDLER["run_ah_t"]
    end
    
    subgraph "Optimization_Engine" ["Optimization Engine"]
        OPTIMIZER["optimizer_t"]
        OPT_HPP["optimizer.hpp"]
        INSN_OPTIMIZE["optimize_insn()"]
        INSN_RECURSE["optimize_insn_recurse()"]
    end
    
    subgraph "Expression_Processors" ["Expression Processing Systems"]
        LINEAR["linear_expr_t"]
        NONLINEAR["nonlin_expr_t"]
        LIN_CONJ["lin_conj_exprs.hpp"]
        SIMP_LIN_CONJ["simp_lin_conj_exprs.hpp"]
        EQUIV_CLASS["equiv_class_finder_t"]
    end
    
    subgraph "Verification_System" ["Formal Verification"]
        SMT_CONVERT["smt_convert.hpp"]
        Z3_SOLVER["Z3 SMT Solver"]
        PROOF_ENGINE["check_and_substitute()"]
    end
    
    IDA --> PLUGMOD
    SDK --> PLUGMOD
    DECOMPILER --> PLUGMOD
    
    PLUGMOD --> OPTIMIZER
    CONFIG --> PLUGMOD
    ACTION_HANDLER --> PLUGMOD
    
    OPTIMIZER --> LINEAR
    OPTIMIZER --> NONLINEAR
    OPTIMIZER --> LIN_CONJ
    OPTIMIZER --> SIMP_LIN_CONJ
    OPTIMIZER --> EQUIV_CLASS
    
    OPTIMIZER --> PROOF_ENGINE
    PROOF_ENGINE --> SMT_CONVERT
    SMT_CONVERT --> Z3_SOLVER
```

*Sources: [goomba.cpp:48-61](), [optimizer.hpp:26-34](), [optimizer.hpp:11-17](), [goomba.cpp:111-119]()*

### Plugin Lifecycle and Event Handling

gooMBA integrates with the Hex-Rays Decompiler through a sophisticated event-driven architecture that responds to decompilation stages and user interactions.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PLUGMOD as "plugin_ctx_t"
    participant OPTIMIZER as "optimizer_t"
    participant CALLBACK as "callback()"
    participant ORACLE as "Oracle System"
    participant Z3 as "Z3 Solver"
    
    IDA->>PLUGMOD: "init()"
    PLUGMOD->>PLUGMOD: "install_hexrays_callback()"
    PLUGMOD->>PLUGMOD: "register_action()"
    
    IDA->>CALLBACK: "hxe_microcode event"
    CALLBACK->>PLUGMOD: "Set plugmod_active=true if auto mode"
    
    IDA->>CALLBACK: "hxe_glbopt event"
    CALLBACK->>PLUGMOD: "init_oracle()"
    PLUGMOD->>ORACLE: "Load equivalence classes"
    
    loop "For each minsn_t instruction"
        CALLBACK->>OPTIMIZER: "optimize_insn_recurse()"
        OPTIMIZER->>OPTIMIZER: "Generate candidates"
        OPTIMIZER->>Z3: "Verify equivalence"
        Z3-->>OPTIMIZER: "Proof result"
    end
    
    CALLBACK->>IDA: "MERR_LOOP if optimizations made"
    CALLBACK->>IDA: "MERR_OK if complete"
```

*Sources: [goomba.cpp:306-377](), [goomba.cpp:380-391](), [goomba.cpp:100-159](), [goomba.cpp:64-97](), [optimizer.hpp:33-34]()*

## Expression Processing Pipeline

The core of gooMBA's functionality lies in its multi-strategy approach to generating and verifying simplified candidates for MBA expressions.

### Candidate Generation Strategies

```mermaid
graph TD
    INPUT["Input: minsn_t MBA Expression"] --> DETECTION["is_mba() Detection"]
    
    DETECTION -->|"MBA Detected"| CANDIDATES["Candidate Generation"]
    DETECTION -->|"Not MBA"| SKIP["Skip Processing"]
    
    subgraph "Generation_Strategies" ["Candidate Generation Strategies"]
        LINEAR_GEN["linear_expr_t<br/>Naive Linear Guess"]
        NONLIN_GEN["nonlin_expr_t<br/>Non-linear MBA Solver"]
        ORACLE_GEN["equiv_class_finder_t<br/>Oracle Lookup"]
        SIMP_GEN["simp_lin_conj_expr_t<br/>SiMBA Algorithm"]
    end
    
    CANDIDATES --> LINEAR_GEN
    CANDIDATES --> NONLIN_GEN
    CANDIDATES --> ORACLE_GEN
    CANDIDATES --> SIMP_GEN
    
    LINEAR_GEN --> RANKING["Complexity Ranking<br/>minsn_complexity_cmptr_t"]
    NONLIN_GEN --> RANKING
    ORACLE_GEN --> RANKING
    SIMP_GEN --> RANKING
    
    RANKING --> VERIFICATION["check_and_substitute()"]
    VERIFICATION --> HEURISTIC["probably_equivalent()"]
    HEURISTIC --> Z3_VERIFY["Z3 Formal Verification"]
    Z3_VERIFY --> SUCCESS["substitute() if proven"]
    Z3_VERIFY --> NEXT["Try next candidate"]
    
    NEXT --> VERIFICATION
```

*Sources: [optimizer.hpp:32-34](), [optimizer.hpp:11-17](), [optimizer.hpp:18-23]()*

### Core Optimization Algorithm

The `optimizer_t::optimize_insn()` method implements the main optimization algorithm that orchestrates candidate generation and verification:

| Phase | Component | Purpose |
|-------|-----------|---------|
| Detection | `is_mba()` | Determine if instruction is MBA-obfuscated |
| Oracle Lookup | `equiv_classes->find_candidates()` | Generate candidates from pre-computed equivalences |
| Linear Guess | `linear_expr_t` | Generate naive linear approximation |
| SiMBA Algorithm | `simp_lin_conj_expr_t` | Apply simplified linear conjunction algorithm |
| Non-linear | `nonlin_expr_t` | Generate non-linear MBA simplifications |
| Ranking | `minsn_complexity_cmptr_t` | Sort candidates by complexity score |
| Verification | `check_and_substitute()` | Formally verify and apply best candidate |

*Sources: [optimizer.hpp:32-34](), [optimizer.hpp:11-17]()*

## Formal Verification Architecture

gooMBA ensures mathematical correctness through a robust formal verification system built on the Z3 SMT solver.

### Verification Pipeline

```mermaid
graph LR
    ORIGINAL["Original minsn_t"] --> COMPLEXITY["score_complexity()"]
    CANDIDATE["Candidate minsn_t"] --> COMPLEXITY
    
    COMPLEXITY --> HEURISTIC["probably_equivalent()"]
    HEURISTIC -->|"Likely Equivalent"| SMT_CONVERT["z3_converter_t"]
    HEURISTIC -->|"Not Equivalent"| REJECT["Reject Candidate"]
    
    SMT_CONVERT --> Z3_EXPR_ORIG["z3::expr (original)"]
    SMT_CONVERT --> Z3_EXPR_CAND["z3::expr (candidate)"]
    
    Z3_EXPR_ORIG --> Z3_SOLVER["Z3 Solver"]
    Z3_EXPR_CAND --> Z3_SOLVER
    
    Z3_SOLVER --> UNSAT["UNSAT: Proven Equivalent"]
    Z3_SOLVER --> SAT["SAT: Not Equivalent"]
    Z3_SOLVER --> UNKNOWN["UNKNOWN: Timeout"]
    
    UNSAT --> SUBSTITUTE["substitute() Apply Change"]
    SAT --> REJECT
    UNKNOWN --> TIMEOUT_POLICY["z3_assume_timeouts_correct"]
    TIMEOUT_POLICY -->|"true"| SUBSTITUTE
    TIMEOUT_POLICY -->|"false"| REJECT
```

*Sources: [optimizer.hpp:29-30](), [optimizer.hpp:31](), [optimizer.hpp:18-23]()*

## Configuration and Extensibility

The plugin supports extensive configuration through multiple mechanisms that control optimization behavior, timeouts, and feature enablement.

### Configuration System

| Configuration Source | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `goomba.cfg` | File-based configuration | `MBA_RUN_AUTOMATICALLY`, `MBA_Z3_TIMEOUT`, `MBA_ORACLE_PATH` |
| Environment Variables | Runtime control | `VD_MBA_AUTO`, `VD_MBA_SKIP_PROOFS`, `VD_MBA_LOG_PERF` |
| `optimizer_t` members | Runtime settings | `z3_timeout`, `z3_assume_timeouts_correct`, `equiv_classes` |

*Sources: [goomba.cpp:111-119](), [optimizer.hpp:29-31](), [goomba.cpp:24-28](), [goomba.cpp:50-52]()*

### Integration Points with IDA Pro

```mermaid
graph TB
    subgraph "IDA_Events" ["IDA Pro Events"]
        MICROCODE["hxe_microcode<br/>Microcode Generated"]
        GLBOPT["hxe_glbopt<br/>Global Optimization"]
        POPUP["hxe_populating_popup<br/>Context Menu"]
    end
    
    subgraph "Plugin_Responses" ["Plugin Response Handlers"]
        ACTIVATE["Set plugmod_active=true"]
        OPTIMIZE["Run optimization pass"]
        ADD_MENU["Add context menu action"]
    end
    
    subgraph "User_Actions" ["User Actions"]
        MANUAL["Manual activation"]
        AUTO["Automatic mode"]
        CONFIG_CTRL["Configuration control"]
    end
    
    MICROCODE --> ACTIVATE
    GLBOPT --> OPTIMIZE
    POPUP --> ADD_MENU
    
    MANUAL --> ACTIVATE
    AUTO --> ACTIVATE
    CONFIG_CTRL --> OPTIMIZE
```

*Sources: [goomba.cpp:306-377](), [goomba.cpp:24-28](), [goomba.cpp:49-56]()*

## Supporting Infrastructure

The architecture includes several supporting systems that enable the core functionality while maintaining performance and reliability.

### Oracle System Integration

The oracle system provides pre-computed equivalence classes for common MBA patterns, significantly improving performance for frequently encountered obfuscation patterns.

```mermaid
graph LR
    IDB_CHECK["Check for .disable_oracle file"] --> ORACLE_PATH["Get VD_MBA_ORACLE_PATH"]
    ORACLE_PATH --> FILE_LOAD["Load oracle file"]
    FILE_LOAD --> LAZY_LOADER["equiv_class_finder_lazy_t"]
    LAZY_LOADER --> OPTIMIZER["optimizer.equiv_classes"]
    
    OPTIMIZER --> FIND_CANDIDATES["find_candidates()"]
    FIND_CANDIDATES --> ORACLE_RESULTS["Pre-computed candidates"]
```

*Sources: [goomba.cpp:64-97](), [goomba.cpp:115]()*

### Error Handling and Robustness

The system includes comprehensive error handling to maintain stability during complex mathematical operations:

- **Exception Handling**: `vd_failure_t` exceptions are caught and logged.
- **Timeout Management**: Z3 solver timeouts are configurable via `z3_timeout` and handled gracefully using `z3_assume_timeouts_correct` ([optimizer.hpp:29-30]()).
- **Side Effect Detection**: Instructions with side effects are automatically skipped.
- **Verification Guards**: Multiple layers of verification prevent incorrect optimizations.

*Sources: [optimizer.hpp:29-31]()*

This architecture provides a robust, extensible foundation for MBA deobfuscation while maintaining integration with IDA Pro's decompilation pipeline and ensuring mathematical correctness through formal verification.

---

# Page: Plugin Integration

# Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [goomba.cpp](goomba.cpp)

</details>



This page explains how gooMBA integrates with the Hex-Rays Decompiler and IDA Pro framework, including the plugin lifecycle, event handling, user interface integration, and activation mechanisms. For information about the core optimization algorithms, see [Optimization Engine](#3.2). For configuration details, see [Configuration](#2.2).

## Plugin Lifecycle and Initialization

gooMBA follows the standard IDA Pro plugin architecture with a well-defined initialization and lifecycle management system. The plugin is implemented as a `plugmod_t` subclass that manages its state throughout the IDA Pro session.

**Plugin Initialization Flow**

```mermaid
flowchart TD
    START["IDA Pro Startup"] --> INIT_CALL["init() Function Called"]
    INIT_CALL --> CHECK_DECOMPILER["init_hexrays_plugin()"]
    CHECK_DECOMPILER --> VERSION_CHECK["get_hexrays_version()"]
    VERSION_CHECK --> CREATE_CONTEXT["new plugin_ctx_t()"]
    
    CREATE_CONTEXT --> READ_CONFIG["read_config_file()"]
    READ_CONFIG --> ENV_CHECK["Check Environment Variables"]
    
    ENV_CHECK --> MSYNTH_PATH{"VD_MSYNTH_PATH set?"}
    MSYNTH_PATH -->|Yes| CREATE_MINSNS["create_minsns_file()"]
    CREATE_MINSNS --> EXIT_EARLY["qexit(0)"]
    
    MSYNTH_PATH -->|No| MBA_MINSNS_PATH{"VD_MBA_MINSNS_PATH set?"}
    MBA_MINSNS_PATH -->|Yes| CREATE_ORACLE["create_oracle_file()"]
    CREATE_ORACLE --> EXIT_EARLY
    
    MBA_MINSNS_PATH -->|No| REGISTER_ACTIONS["Register Actions & Callbacks"]
    REGISTER_ACTIONS --> READY["Plugin Ready"]
    
    subgraph "plugin_ctx_t Constructor"
        INSTALL_CALLBACK["install_hexrays_callback(callback)"]
        REGISTER_ACTION["register_action(ACTION_DESC_LITERAL_PLUGMOD)"]
    end
    
    CREATE_CONTEXT --> INSTALL_CALLBACK
    INSTALL_CALLBACK --> REGISTER_ACTION
    REGISTER_ACTION --> READ_CONFIG
```

Sources: [goomba.cpp:100-159]()

**Key Plugin Components**

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Plugin Context | `plugin_ctx_t` | Main plugin state management |
| Action Handler | `run_ah_t` | Handles manual plugin activation |
| Event Callback | `callback()` | Processes Hex-Rays events |
| Optimizer | `optimizer_t` | Core MBA optimization engine |
| Oracle System | `equiv_class_finder_lazy_t` | Pre-computed equivalence classes |

Sources: [goomba.cpp:48-61](), [goomba.cpp:31-44]()

## Event Handling System

gooMBA integrates deeply with the Hex-Rays Decompiler through a comprehensive event handling system that responds to various stages of the decompilation process.

**Event Processing Flow**

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "plugin_ctx_t"
    participant Optimizer as "optimizer_t"
    participant Oracle as "equiv_class_finder_lazy_t"
    participant Z3 as "Z3 SMT Solver"
    
    IDA->>Plugin: "hxe_microcode event"
    Plugin->>Plugin: "Check always_on() || run_automatically"
    alt "Auto-activation conditions met"
        Plugin->>Plugin: "plugmod_active = true"
        Plugin->>IDA: "mba->set_mba_flags2(MBA2_PROP_COMPLEX)"
    end
    
    IDA->>Plugin: "hxe_populating_popup event"
    Plugin->>IDA: "attach_action_to_popup(ACTION_NAME)"
    
    alt "Manual activation"
        IDA->>Plugin: "run_ah_t::activate()"
        Plugin->>Plugin: "plugmod_active = true"
        Plugin->>IDA: "vu->refresh_view(true)"
    end
    
    IDA->>Plugin: "hxe_glbopt event"
    alt "Plugin active"
        Plugin->>Plugin: "init_oracle()"
        Plugin->>Oracle: "Load equivalence classes"
        
        loop "For each instruction"
            Plugin->>Optimizer: "optimize_insn_recurse(curins)"
            Optimizer->>Z3: "Verify equivalence"
            Z3-->>Optimizer: "Proof result"
            Optimizer-->>Plugin: "Optimization applied"
        end
        
        Plugin->>Plugin: "plugmod_active = false"
        Plugin->>IDA: "mba->clr_mba_flags2(MBA2_PROP_COMPLEX)"
        Plugin->>IDA: "MERR_LOOP (if optimizations) or MERR_OK"
    end
```

Sources: [goomba.cpp:162-172]()

**Event Types and Handlers**

| Event | Handler | Purpose |
|-------|---------|---------|
| `hxe_microcode` | [goomba.cpp:311-319]() | Microcode generation, auto-activation check |
| `hxe_populating_popup` | [goomba.cpp:321-327]() | Add context menu items |
| `hxe_glbopt` | [goomba.cpp:329-371]() | Global optimization pass execution |

Sources: [goomba.cpp:306-377]()

## User Interface Integration

gooMBA provides both manual and automatic activation mechanisms through seamless integration with the IDA Pro user interface.

**UI Integration Architecture**

```mermaid
graph TB
    subgraph "IDA Pro UI"
        PSEUDOCODE["Pseudocode Widget (BWN_PSEUDOCODE)"]
        CONTEXT_MENU["Right-click Context Menu"]
        REFRESH["View Refresh System"]
    end
    
    subgraph "Plugin UI Components"
        ACTION_HANDLER["run_ah_t"]
        ACTION_DESC["ACTION_DESC_LITERAL_PLUGMOD"]
        POPUP_HANDLER["hxe_populating_popup handler"]
    end
    
    subgraph "Plugin State"
        PLUGMOD_ACTIVE["plugmod_active flag"]
        AUTO_CONFIG["run_automatically config"]
        ALWAYS_ON["always_on() environment check"]
    end
    
    PSEUDOCODE --> ACTION_HANDLER
    CONTEXT_MENU --> ACTION_HANDLER
    ACTION_HANDLER --> PLUGMOD_ACTIVE
    
    POPUP_HANDLER --> CONTEXT_MENU
    ACTION_DESC --> POPUP_HANDLER
    
    AUTO_CONFIG --> PLUGMOD_ACTIVE
    ALWAYS_ON --> PLUGMOD_ACTIVE
    
    PLUGMOD_ACTIVE --> REFRESH
```

Sources: [goomba.cpp:31-44](), [goomba.cpp:162-172]()

**Action Registration and Handling**

The plugin registers a context menu action that appears when right-clicking in the pseudocode view:

- **Action Name**: `ACTION_NAME` (defined in consts.hpp)
- **Display Text**: "De-obfuscate arithmetic expressions"
- **Tooltip**: "Attempt to simplify Mixed Boolean Arithmetic-obfuscated expressions using gooMBA"
- **Widget Filter**: Only enabled for `BWN_PSEUDOCODE` widgets

Sources: [goomba.cpp:38-43]()

## Configuration System

gooMBA uses a configuration file-based system combined with environment variable overrides for flexible deployment and testing scenarios.

**Configuration Loading Process**

```mermaid
flowchart TD
    INIT_START["Plugin Initialization"] --> CONFIG_OPTS["Define cfgopt_t array"]
    CONFIG_OPTS --> READ_FILE["read_config_file('goomba', cfgopts)"]
    READ_FILE --> ENV_ORACLE["qgetenv('VD_MBA_ORACLE_PATH')"]
    ENV_ORACLE --> ENV_AUTO["qgetenv('VD_MBA_AUTO')"]
    ENV_AUTO --> CONFIG_READY["Configuration Ready"]
    
    subgraph "Configuration Options"
        MBA_AUTO["MBA_RUN_AUTOMATICALLY"]
        MBA_TIMEOUT["MBA_Z3_TIMEOUT"] 
        MBA_ORACLE["MBA_ORACLE_PATH"]
        MBA_ASSUME["MBA_Z3_ASSUME_TIMEOUTS_CORRECT"]
    end
    
    CONFIG_OPTS --> MBA_AUTO
    CONFIG_OPTS --> MBA_TIMEOUT
    CONFIG_OPTS --> MBA_ORACLE
    CONFIG_OPTS --> MBA_ASSUME
```

Sources: [goomba.cpp:111-119]()

**Configuration Parameters**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `MBA_RUN_AUTOMATICALLY` | `bool` | Enable automatic activation on microcode generation |
| `MBA_Z3_TIMEOUT` | `int` | Z3 solver timeout in milliseconds |
| `MBA_ORACLE_PATH` | `qstring` | Path to oracle file for equivalence classes |
| `MBA_Z3_ASSUME_TIMEOUTS_CORRECT` | `bool` | Treat Z3 timeouts as verification success |

Sources: [goomba.cpp:111-117]()

## Activation Modes

gooMBA supports multiple activation modes to accommodate different usage scenarios from development to production deployment.

**Activation Decision Logic**

```mermaid
flowchart TD
    MICROCODE_EVENT["hxe_microcode Event"] --> CHECK_ALWAYS["always_on()"]
    CHECK_ALWAYS --> ENV_VAR{"VD_MBA_AUTO set?"}
    ENV_VAR -->|Yes| ACTIVATE_AUTO["plugmod_active = true"]
    ENV_VAR -->|No| CHECK_CONFIG["run_automatically"]
    CHECK_CONFIG -->|true| ACTIVATE_AUTO
    CHECK_CONFIG -->|false| WAIT_MANUAL["Wait for manual activation"]
    
    WAIT_MANUAL --> CONTEXT_MENU["Right-click menu"]
    CONTEXT_MENU --> USER_CLICK["User selects action"]
    USER_CLICK --> ACTIVATE_MANUAL["plugmod_active = true"]
    USER_CLICK --> REFRESH_VIEW["vu->refresh_view(true)"]
    
    ACTIVATE_AUTO --> SET_COMPLEXITY["mba->set_mba_flags2(MBA2_PROP_COMPLEX)"]
    ACTIVATE_MANUAL --> SET_COMPLEXITY
    SET_COMPLEXITY --> WAIT_GLBOPT["Wait for hxe_glbopt"]
    
    WAIT_GLBOPT --> OPTIMIZE["Run optimization pass"]
    OPTIMIZE --> DEACTIVATE["plugmod_active = false"]
    DEACTIVATE --> CLEAR_FLAGS["mba->clr_mba_flags2(MBA2_PROP_COMPLEX)"]
```

Sources: [goomba.cpp:25-28](), [goomba.cpp:311-319](), [goomba.cpp:162-172]()

**Testing and Development Support**

The plugin includes special handling for development and testing environments:

- **Environment Variables**: `VD_MSYNTH_PATH` and `VD_MBA_MINSNS_PATH` for oracle generation
- **Database Flags**: `DBFL_KILL` to prevent IDB saving during oracle generation
- **Auto-exit**: `qexit(0)` after processing special environment modes

Sources: [goomba.cpp:121-156]()

## Oracle System Integration

The oracle system provides pre-computed equivalence classes to accelerate MBA expression matching and is lazily initialized during the first optimization pass.

**Oracle Initialization Flow**

```mermaid
flowchart TD
    GLBOPT_EVENT["hxe_glbopt Event"] --> CHECK_ACTIVE["plugmod_active?"]
    CHECK_ACTIVE -->|true| INIT_ORACLE["init_oracle()"]
    INIT_ORACLE --> CHECK_GUARD["inited_oracle guard"]
    CHECK_GUARD -->|false| CHECK_DISABLE["Check .disable_oracle file"]
    CHECK_DISABLE -->|exists| SKIP_ORACLE["Skip oracle loading"]
    CHECK_DISABLE -->|not found| CHECK_PATH["oracle_path empty?"]
    
    CHECK_PATH -->|true| ENV_PATH["qgetenv('VD_MBA_ORACLE_PATH')"]
    ENV_PATH --> CHECK_PATH
    CHECK_PATH -->|false| OPEN_FILE["qfopen(oracle_path, 'rb')"]
    
    OPEN_FILE -->|success| CREATE_FINDER["new equiv_class_finder_lazy_t(fin)"]
    OPEN_FILE -->|failure| LOG_ERROR["msg(path, qstrerror(-1))"]
    
    CREATE_FINDER --> ASSIGN_ORACLE["optimizer.equiv_classes = finder"]
    ASSIGN_ORACLE --> LOG_SUCCESS["msg('loaded MBA oracle')"]
    
    CHECK_GUARD -->|true| RETURN["return (already initialized)"]
    SKIP_ORACLE --> RETURN
    LOG_ERROR --> RETURN
    LOG_SUCCESS --> RETURN
```

Sources: [goomba.cpp:64-97](), [goomba.cpp:338]()

---

# Page: Optimization Engine

# Optimization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optimizer.cpp](optimizer.cpp)
- [optimizer.hpp](optimizer.hpp)

</details>



The Optimization Engine is the core component of gooMBA that drives Mixed Boolean-Arithmetic (MBA) expression simplification. It coordinates candidate generation, complexity analysis, and formal verification to transform obfuscated arithmetic expressions into equivalent but simpler forms. This engine operates on Hex-Rays microcode instructions (`minsn_t`) and ensures mathematical correctness through Z3 SMT solver integration.

For information about the specific expression processing algorithms, see [Expression Processing](#4). For details about Z3 integration and formal verification, see [Formal Verification](#5).

## Architecture Overview

The optimization engine is implemented in the `optimizer_t` class, which serves as the central coordinator for the optimization process. The engine follows a generate-and-test approach where multiple candidate expressions are generated using different algorithms, then ranked by complexity and verified for equivalence.

### Core Components

```mermaid
graph TB
    subgraph "optimizer_t Class"
        OPT["optimizer_t"]
        CONFIG["z3_timeout<br/>z3_assume_timeouts_correct<br/>equiv_classes"]
    end
    
    subgraph "Main Methods"
        OPTIMIZE["optimize_insn()"]
        RECURSE["optimize_insn_recurse()"]
        VISITOR["optimizer_visitor_t"]
    end
    
    subgraph "Candidate Generators"
        LINEAR["linear_expr_t"]
        NONLIN["nonlin_expr_t"] 
        ORACLE["equiv_class_finder_t"]
        SIMBA["simp_lin_conj_expr_t"]
    end
    
    subgraph "Verification Pipeline"
        CHECK["check_and_substitute()"]
        SCORE["score_complexity()"]
        HEUR["probably_equivalent()"]
        Z3CONV["z3_converter_t"]
    end
    
    OPT --> OPTIMIZE
    OPT --> RECURSE
    CONFIG --> OPT
    
    OPTIMIZE --> LINEAR
    OPTIMIZE --> NONLIN  
    OPTIMIZE --> ORACLE
    OPTIMIZE --> SIMBA
    
    LINEAR --> CHECK
    NONLIN --> CHECK
    ORACLE --> CHECK
    SIMBA --> CHECK
    
    CHECK --> SCORE
    CHECK --> HEUR
    CHECK --> Z3CONV
    
    RECURSE --> VISITOR
    VISITOR --> OPTIMIZE
```

**Sources:** [optimizer.hpp:26-34](), [optimizer.cpp:114-140]()

## Optimization Pipeline

The optimization process follows a well-defined pipeline that processes each MBA instruction through multiple stages of candidate generation and verification.

### Main Optimization Flow

```mermaid
flowchart TD
    START["optimize_insn(minsn_t *insn)"] --> SIDEEFF{"has_side_effects()"}
    SIDEEFF -->|true| SKIP["Skip optimization"]
    SIDEEFF -->|false| MBA{"is_mba(*insn)"}
    
    MBA -->|false| SKIP
    MBA -->|true| CANDIDATES["Generate candidates"]
    
    CANDIDATES --> ORACLE_GEN["equiv_classes->find_candidates()"]
    CANDIDATES --> LINEAR_GEN["linear_expr_t(*insn)"]
    CANDIDATES --> SIMBA_GEN["simp_lin_conj_expr_t"]
    CANDIDATES --> NONLIN_GEN["nonlin_expr_t(*insn)"]
    
    ORACLE_GEN --> SORT["std::sort(candidates, minsn_complexity_cmptr_t)"]
    LINEAR_GEN --> SORT
    SIMBA_GEN --> SORT
    NONLIN_GEN --> SORT
    
    SORT --> VERIFY["check_and_substitute()"]
    VERIFY -->|success| SUCCESS["substitute(insn, cand)"]
    VERIFY -->|fail| NEXT["Try next candidate"]
    NEXT --> VERIFY
    
    SUCCESS --> CLEANUP["Delete candidates"]
    SKIP --> END["Return false"]
    CLEANUP --> END2["Return true"]
```

**Sources:** [optimizer.cpp:151-239]()

### Recursive Optimization

When direct optimization fails, the engine uses `optimize_insn_recurse()` to recursively optimize sub-expressions within the instruction.

```mermaid
graph TD
    RECURSE["optimize_insn_recurse()"] --> DIRECT["optimize_insn()"]
    DIRECT -->|success| RETURN_TRUE["return true"]
    DIRECT -->|fail| VISITOR["optimizer_visitor_t"]
    
    VISITOR --> FOREACH["for_all_ops()"]
    FOREACH --> SUBMOP["Visit mop_t operands"]
    SUBMOP --> CHECK_INSN{"op->is_insn()"}
    CHECK_INSN -->|true| OPT_SUBMOP["opt->optimize_insn(op->d)"]
    CHECK_INSN -->|false| CONTINUE["Continue"]
    
    OPT_SUBMOP --> RESULT["result |= success"]
    CONTINUE --> RESULT
    RESULT --> RETURN_RESULT["return opt_mop.result"]
```

**Sources:** [optimizer.cpp:114-140]()

## Candidate Generation Strategies

The optimization engine employs four distinct candidate generation strategies, each targeting different types of MBA expressions.

### Generation Timeline

| Strategy | Class | Purpose | Performance |
|----------|-------|---------|-------------|
| Oracle Lookup | `equiv_class_finder_t` | Pre-computed equivalences | Fast O(1) lookup |
| Linear Guess | `linear_expr_t` | Naive linear approximation | Fast generation |
| SiMBA Algorithm | `simp_lin_conj_expr_t` | Linear conjunctive simplification | Moderate complexity |
| Non-linear | `nonlin_expr_t` | Boolean-to-MBA transformation | Complex analysis |

### Candidate Processing Flow

```mermaid
sequenceDiagram
    participant OPT as "optimize_insn()"
    participant ORACLE as "equiv_classes"
    participant LINEAR as "linear_expr_t"
    participant SIMBA as "simp_lin_conj_expr_t"
    participant NONLIN as "nonlin_expr_t"
    participant VERIFY as "check_and_substitute()"
    
    OPT->>ORACLE: "find_candidates(insn)"
    ORACLE-->>OPT: "Oracle candidates"
    
    OPT->>LINEAR: "linear_expr_t(*insn)"
    LINEAR-->>OPT: "Linear candidate"
    
    OPT->>SIMBA: "simp_lin_conj_expr_t(lin_conj_guess)"
    SIMBA-->>OPT: "SiMBA candidate"
    
    OPT->>NONLIN: "nonlin_expr_t(*insn)"
    NONLIN-->>OPT: "Non-linear candidate (if success)"
    
    Note over OPT: "Sort by complexity score"
    
    loop "For each candidate (simplest first)"
        OPT->>VERIFY: "check_and_substitute(insn, cand)"
        VERIFY-->>OPT: "success/failure"
        alt "Success"
            break
        end
    end
```

**Sources:** [optimizer.cpp:168-198](), [optimizer.cpp:143-148]()

## Verification Process

The `check_and_substitute()` function implements a multi-stage verification process that ensures both complexity improvement and mathematical correctness.

### Verification Pipeline

```mermaid
flowchart TD
    VERIFY_START["check_and_substitute()"] --> SCORE_CHECK["score_complexity() comparison"]
    SCORE_CHECK -->|"candidate_score > original_score"| REJECT["Reject candidate"]
    SCORE_CHECK -->|"candidate_score <= original_score"| HEURISTIC["probably_equivalent()"]
    
    HEURISTIC -->|false| REJECT
    HEURISTIC -->|true| SKIP_CHECK{"skip_proofs() || z3_timeout == 0"}
    
    SKIP_CHECK -->|true| SET_CMT["set_cmt() - proof skipped"]
    SKIP_CHECK -->|false| Z3_SETUP["z3_converter_t setup"]
    
    Z3_SETUP --> Z3_CONVERT["Convert to Z3 expressions"]
    Z3_CONVERT --> Z3_SOLVE["s.add(lge != ie); s.check()"]
    
    Z3_SOLVE --> Z3_RESULT{"Z3 result"}
    Z3_RESULT -->|"unsat"| SUCCESS["Proven equivalent"]
    Z3_RESULT -->|"sat"| COUNTEREX["Show counterexample"]
    Z3_RESULT -->|"unknown"| TIMEOUT_CHECK{"z3_assume_timeouts_correct"}
    
    TIMEOUT_CHECK -->|true| ASSUME["Assume correct"]
    TIMEOUT_CHECK -->|false| REJECT
    
    SET_CMT --> SUBSTITUTE["substitute(insn, cand)"]
    SUCCESS --> SUBSTITUTE
    ASSUME --> SUBSTITUTE
    COUNTEREX --> REJECT
```

**Sources:** [optimizer.cpp:29-111]()

### Z3 Integration Points

The verification process integrates tightly with the Z3 SMT solver:

```mermaid
graph LR
    subgraph "Input"
        ORIG["Original minsn_t"]
        CAND["Candidate minsn_t"]
    end
    
    subgraph "Z3 Conversion"
        CONV["z3_converter_t"]
        IE["z3::expr ie"]
        LGE["z3::expr lge"]
    end
    
    subgraph "Z3 Solver"
        SOLVER["z3::solver s"]
        TIMEOUT["s.set(timeout, z3_timeout)"]
        QUERY["s.add(lge != ie)"]
        CHECK["s.check()"]
    end
    
    subgraph "Results"
        UNSAT["unsat = equivalent"]
        SAT["sat = counterexample"]
        UNKNOWN["unknown = timeout"]
    end
    
    ORIG --> CONV
    CAND --> CONV
    CONV --> IE
    CONV --> LGE
    
    IE --> SOLVER
    LGE --> SOLVER
    SOLVER --> TIMEOUT
    TIMEOUT --> QUERY
    QUERY --> CHECK
    
    CHECK --> UNSAT
    CHECK --> SAT  
    CHECK --> UNKNOWN
```

**Sources:** [optimizer.cpp:45-96]()

## Configuration and Performance

The optimization engine supports several configuration parameters that control verification behavior and performance characteristics.

### Configuration Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `z3_timeout` | `uint` | 1000 | Z3 solver timeout in milliseconds |
| `z3_assume_timeouts_correct` | `bool` | true | Accept timeouts as equivalent |
| `equiv_classes` | `equiv_class_finder_t*` | nullptr | Oracle system pointer |

### Performance Monitoring

The engine includes built-in performance monitoring when the `VD_MBA_LOG_PERF` environment variable is set:

```mermaid
gantt
    title Optimization Stage Timing
    dateFormat X
    axisFormat %s
    
    section Candidate Generation
    Oracle Lookup    :0, 1
    Linear Guess     :1, 2  
    SiMBA Algorithm  :2, 5
    Non-linear       :5, 8
    
    section Verification
    Complexity Check :8, 9
    Heuristic Check  :9, 10
    Z3 Verification  :10, 15
```

**Sources:** [optimizer.cpp:206-217](), [optimizer.hpp:29-31]()

### Environment Variables

| Variable | Effect |
|----------|--------|
| `VD_MBA_SKIP_PROOFS` | Skip Z3 verification entirely |
| `VD_MBA_LOG_PERF` | Enable performance timing logs |
| `IDA_TEST_NAME` | Disable timeout comments in test builds |

**Sources:** [optimizer.cpp:16-19](), [optimizer.cpp:84-92]()

---

# Page: Expression Processing

# Expression Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linear_exprs.hpp](linear_exprs.hpp)
- [minsn_template.hpp](minsn_template.hpp)
- [nonlin_expr.hpp](nonlin_expr.hpp)

</details>



This document covers the expression processing subsystem of gooMBA, which handles the analysis, transformation, and optimization of different types of Mixed Boolean-Arithmetic (MBA) expressions. The system provides specialized algorithms for linear expressions, non-linear MBA expressions, and linear combinations of conjunctions.

For information about the formal verification of expression equivalence, see [Formal Verification](#5). For details about the optimization engine that coordinates expression processing, see [Optimization Engine](#3.2).

## Expression Types and Architecture

gooMBA processes MBA expressions through a unified candidate generation system that supports multiple expression types, each with specialized algorithms for detection, normalization, and simplification.

### Expression Candidate Architecture

```mermaid
classDiagram
    class candidate_expr_t {
        <<abstract>>
        +evaluate(int64_emulator_t) intval64_t
        +to_smt(z3_converter_t) z3::expr
        +to_minsn(ea_t) minsn_t*
        +dstr() const char*
    }
    
    class linear_expr_t {
        +intval64_t const_term
        +map~mop_t,intval64_t~ coeffs
        +set~mop_t~ sext
        +linear_expr_t(minsn_t)
    }
    
    class lin_conj_expr_t {
        #mopvec_t mops
        #coeff_vector_t coeffs
        #eval_trace_t eval_trace
        +compute_coeffs(coeff_vector_t, qvector~intval64_t~)
        +eliminate_variables()
    }
    
    class nonlin_expr_t {
        -mop_t one, two, minus_one
        -minsn_t* cur_mba
        -normal_mba_t nm_mba
        +recur_normalize(minsn_t*)
        +recur_mul_dist(minsn_t*)
        +normalize(minsn_t*)
    }
    
    class default_zero_mcode_emu_t {
        +map~mop_t,intval64_t~ assigned_vals
        +get_mop_value(mop_t) intval64_t
    }
    
    candidate_expr_t <|-- linear_expr_t
    candidate_expr_t <|-- lin_conj_expr_t
    candidate_expr_t <|-- nonlin_expr_t
    lin_conj_expr_t ..> default_zero_mcode_emu_t : uses
    linear_expr_t ..> default_zero_mcode_emu_t : uses
```

Sources: [linear_exprs.hpp:15-80](), [lin_conj_exprs.hpp:18-298](), [nonlin_expr.hpp:28-1007]()

### Expression Processing Pipeline

The expression processing follows a structured pipeline that generates multiple candidate expressions and selects the optimal one through formal verification.

```mermaid
flowchart TD
    A["minsn_t MBA Input"] --> B{"MBA Detection"}
    B -->|"is_mba = true"| C["Candidate Generation"]
    B -->|"is_mba = false"| D["Skip Processing"]
    
    C --> E["linear_expr_t<br/>Linear Candidate"]
    C --> F["lin_conj_expr_t<br/>Linear Conjunctive Candidate"]  
    C --> G["nonlin_expr_t<br/>Non-linear Candidate"]
    C --> H["equiv_class_finder_t<br/>Oracle Candidate"]
    
    E --> I["Complexity Scoring"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Z3 Verification"]
    J --> K{"Equivalence Proven?"}
    K -->|"Yes"| L["Apply Substitution"]
    K -->|"No/Timeout"| M["Try Next Candidate"]
    
    M --> J
    L --> N["Optimized minsn_t"]
    
    subgraph "Expression Analysis"
        E1["default_zero_mcode_emu_t<br/>Variable Assignment"]
        E2["coefficient extraction"]
        E3["truth table evaluation"]
    end
    
    E1 --> E
    E1 --> F
    E2 --> E
    E3 --> F
```

Sources: [linear_exprs.hpp:46-65](), [lin_conj_exprs.hpp:143-173](), [nonlin_expr.hpp:233-281]()

## Expression Candidate System

The `candidate_expr_t` base class provides a uniform interface for all expression types, enabling the optimization engine to work with different algorithms transparently.

### Base Candidate Interface

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `evaluate()` | Evaluate expression with given variable assignments | `intval64_t` |
| `to_smt()` | Convert to Z3 SMT expression for verification | `z3::expr` |
| `to_minsn()` | Generate optimized microcode instruction | `minsn_t*` |
| `dstr()` | Debug string representation | `const char*` |

The emulation system uses `default_zero_mcode_emu_t` to automatically assign variables to zero values during the first evaluation pass, then allows modification of `assigned_vals` for subsequent coefficient extraction.

Sources: [linear_exprs.hpp:15-23](), [linear_exprs.hpp:46-65]()

## Linear Expression Processing

Linear expressions represent the simplest form of MBA expressions, handling cases where the expression can be reduced to a linear combination of variables plus a constant term.

### Linear Expression Structure

```mermaid
classDiagram
    class linear_expr_t {
        +intval64_t const_term
        +map~mop_t,intval64_t~ coeffs
        +set~mop_t~ sext
        +linear_expr_t(minsn_t)
        +evaluate(int64_emulator_t) intval64_t
        +to_minsn(ea_t) minsn_t*
    }
    
    class mop_t {
        +mopt_t t
        +int size
        +reg2_t r
    }
    
    class intval64_t {
        +int64 val
        +int size
    }
    
    linear_expr_t --> mop_t : coefficients map
    linear_expr_t --> intval64_t : coefficient values
```

The linear expression constructor analyzes a `minsn_t` instruction using emulation to extract:
- Constant term (`const_term`)
- Variable coefficients (`coeffs` map)
- Sign extension requirements (`sext` set)

For details, see [Linear Expressions](#4.1).

Sources: [linear_exprs.hpp:68-80]()

## Linear Conjunctive Expression Processing

Linear combinations of conjunctions handle expressions that can be represented as sums of products of Boolean variables, implementing the SiMBA algorithm for efficient MBA analysis.

### Truth Table-Based Analysis

```mermaid
flowchart TD
    A["minsn_t Input"] --> B["default_zero_mcode_emu_t<br/>Variable Discovery"]
    B --> C["Extract Variables<br/>assigned_vals map"]
    C --> D{"nvars <= LIN_CONJ_MAX_VARS?"}
    D -->|"No"| E["Throw Exception"]
    D -->|"Yes"| F["Generate Truth Table<br/>2^nvars assignments"]
    
    F --> G["For each assignment<br/>apply_assignment()"]
    G --> H["Evaluate minsn_value()"]
    H --> I["Store in eval_trace"]
    I --> J["compute_coeffs()<br/>Forward Substitution"]
    J --> K["Generate coeffs vector"]
    K --> L["eliminate_variables()<br/>Remove unused vars"]
    
    subgraph "Matrix Solving"
        J1["A*x = y equation"]
        J2["A[i,j] = (i & j) == j"]
        J3["Lower triangular matrix"]
        J4["Forward substitution"]
    end
    
    J1 --> J
    J2 --> J
    J3 --> J
    J4 --> J
```

The system uses a binary matrix approach where:
- Row numbers represent Boolean assignments
- Column numbers represent conjunctions
- Matrix element `A[i,j] = (i & j) == j`
- Forward substitution solves for coefficients since A is lower-triangular

### Variable Elimination

The `eliminate_variables()` function removes unnecessary variables by checking if all terms containing a variable have zero coefficients, reducing expression complexity.

For details, see [Linear Conjunctive Expressions](#4.3).

Sources: [lin_conj_exprs.hpp:143-173](), [lin_conj_exprs.hpp:85-110](), [lin_conj_exprs.hpp:129-139](), [lin_conj_exprs.hpp:261-297]()

## Non-Linear Expression Processing

Non-linear MBA expressions require sophisticated normalization algorithms that convert Boolean operations to arithmetic equivalents through pattern matching and algebraic manipulation.

### MBA Normalization Pipeline

```mermaid
flowchart TD
    A["minsn_t MBA Input"] --> B["recur_preprocess()<br/>Pattern Replacement"]
    B --> C["recur_normalize()<br/>Boolean to Arithmetic"]
    C --> D["recur_mul_dist()<br/>Distributive Law"]
    D --> E["apply_rm_par()<br/>Remove Parentheses"]
    E --> F["optimize_solo()"]
    F --> G{"is_normalized()?"}
    G -->|"Yes"| H["build_normal_mba()"]
    G -->|"No"| I["Mark as Failed"]
    
    H --> J["simp_nm_mba()<br/>Like-term Merging"]
    J --> K["Normalized Result"]
    
    subgraph "Normalization Rules"
        R1["(not x) and y = y - (x and y)"]
        R2["x xor y = x + y - 2*(x and y)"]
        R3["x or y = x + y - (x and y)"]
        R4["not x = -x - 1"]
    end
    
    C --> R1
    C --> R2
    C --> R3
    C --> R4
```

### MBA Term Structure

The normalization process converts expressions into a structured format using factors, products, and terms, defined within the `nonlin_expr_t` class:

```mermaid
classDiagram
    class normal_mba_t {
        +qvector~term_t~ terms
        +dump()
    }
    
    class term_t {
        +int coeff
        +product_t prod
        +term_t(mop_t, int)
        +to_mop(nonlin_expr_t) mop_t
    }
    
    class product_t {
        <<map~factor_t,int~>>
    }
    
    class factor_t {
        -factor_type_t t
        +set~mop_t~ ops
        +mop_t op
        +is_var() bool
        +is_and_expr() bool
    }
    
    normal_mba_t --> term_t
    term_t --> product_t
    product_t --> factor_t
```

**MBA Terminology:**
- **Factor**: A variable (`VAR`) or an AND expression (`AND_EXPR`) [nonlin_expr.hpp:51-56]()
- **Product**: The multiplication of factors, represented by a frequency map `std::map<factor_t, int>` [nonlin_expr.hpp:123-124]()
- **Term**: A signed coefficient (`coeff`) multiplied by a product (`prod`) [nonlin_expr.hpp:127-132]()
- **Normal MBA**: A list of terms (`qvector<term_t> terms`) representing the complete expression [nonlin_expr.hpp:214-217]()

### Boolean-to-Arithmetic Transformation Rules

The `normalize()` function implements 10 transformation rules to convert Boolean operations to arithmetic equivalents:

| Rule | Pattern | Transformation |
|------|---------|----------------|
| 1-2 | `(not x) and y`, `x and (not y)` | `y - (x and y)` |
| 3-4 | `(not x) or y`, `x or (not y)` | `-x + (x and y) - 1` |
| 5 | `not (x or y)` | `-x - y + (x and y) - 1` |
| 6 | `not (x xor y)` | `-x - y + 2*(x and y) - 1` |
| 7 | `not (x and y)` | `-(x and y) - 1` |
| 8 | `x xor y` | `x + y - 2*(x and y)` |
| 9 | `x or y` | `x + y - (x and y)` |
| 10 | `not x` | `-x - 1` |

For details, see [Non-linear Expressions](#4.2).

Sources: [nonlin_expr.hpp:39-47](), [nonlin_expr.hpp:51-116](), [nonlin_expr.hpp:127-211](), [nonlin_expr.hpp:214-227](), [nonlin_expr.hpp:233-281](), [nonlin_expr.hpp:411-421](), [nonlin_expr.hpp:287-297](), [nonlin_expr.hpp:423-565](), [nonlin_expr.hpp:629-655]()

## Equivalence Classes

gooMBA uses an equivalence class system to identify and manage semantically equivalent expressions. This system helps in avoiding redundant computations and applying known simplifications efficiently.

For details, see [Equivalence Classes](#4.4).

---

# Page: Linear Expressions

# Linear Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linear_exprs.cpp](linear_exprs.cpp)
- [linear_exprs.hpp](linear_exprs.hpp)

</details>



This document covers the linear expression processing system in gooMBA, which handles the simplification of Mixed Boolean-Arithmetic (MBA) expressions that can be represented as linear combinations of variables. Linear expressions are one of the primary candidate generation strategies used during MBA deobfuscation.

For information about non-linear MBA expressions, see [Non-linear Expressions](#4.2). For the broader expression processing pipeline, see [Expression Processing](#4).

## Overview

The linear expression system implements a "naive linear guess" strategy for MBA simplification. When gooMBA encounters a potentially obfuscated MBA expression, it attempts to represent it as a linear combination:

```
result = constant + coefficient₁ × variable₁ + coefficient₂ × variable₂ + ...
```

This approach is effective for many common MBA obfuscation patterns where the underlying computation is fundamentally linear despite appearing complex due to Boolean operations and arithmetic manipulations.

**Linear Expression Construction Process**
```mermaid
flowchart TD
    A[minsn_t] --> B["default_zero_mcode_emu_t"]
    B --> C["Evaluate with all variables = 0"]
    C --> D["const_term"]
    B --> E["Set each variable = 1, others = 0"]
    E --> F["Calculate coefficients"]
    F --> G["Check sign extension requirements"]
    G --> H["linear_expr_t complete"]
    
    D --> H
    
    B -.-> I["assigned_vals map"]
    I --> E
```

Sources: [linear_exprs.cpp:44-68]()

## Core Components

### Class Hierarchy

The linear expression system is built around a polymorphic candidate expression framework:

**Candidate Expression Class Structure**
```mermaid
classDiagram
    class candidate_expr_t {
        <<abstract>>
        +evaluate(int64_emulator_t) intval64_t
        +to_smt(z3_converter_t) z3::expr
        +to_minsn(ea_t) minsn_t*
        +dstr() const char*
    }
    
    class linear_expr_t {
        +intval64_t const_term
        +map~mop_t,intval64_t~ coeffs
        +set~mop_t~ sext
        +linear_expr_t(minsn_t)
        +evaluate(int64_emulator_t) intval64_t
        +to_smt(z3_converter_t) z3::expr
        +to_minsn(ea_t) minsn_t*
        +dstr() const char*
    }
    
    class default_zero_mcode_emu_t {
        +map~mop_t,intval64_t~ assigned_vals
        +get_mop_value(mop_t) intval64_t
    }
    
    candidate_expr_t <|-- linear_expr_t
    linear_expr_t --> default_zero_mcode_emu_t : uses for construction
```

Sources: [linear_exprs.hpp:15-23](), [linear_exprs.hpp:68-80](), [linear_exprs.hpp:46-65]()

### Data Structures

The `linear_expr_t` class maintains three key data structures:

| Field | Type | Purpose |
|-------|------|---------|
| `const_term` | `intval64_t` | Constant term when all variables are zero |
| `coeffs` | `std::map<mop_t, intval64_t>` | Coefficient for each variable |
| `sext` | `std::set<mop_t>` | Variables requiring sign extension |

Sources: [linear_exprs.hpp:71-73]()

## Expression Construction

### Emulation-Based Coefficient Extraction

The construction process uses `default_zero_mcode_emu_t` to systematically determine coefficients through emulation:

1.  **Constant Term Calculation**: Evaluate the instruction with all variables set to zero [linear_exprs.cpp:47]().
2.  **Coefficient Extraction**: For each variable, set it to 1 and recalculate to determine its coefficient [linear_exprs.cpp:50-53]().
3.  **Sign Extension Detection**: Test with variable set to -1 to detect if sign extension is required [linear_exprs.cpp:56-61]().

**Coefficient Extraction Algorithm**
```mermaid
sequenceDiagram
    participant C as "linear_expr_t constructor"
    participant E as "default_zero_mcode_emu_t"
    participant I as "minsn_t instruction"
    
    C->>E: Initialize emulator
    C->>E: minsn_value(insn) with all vars = 0
    E-->>C: const_term
    
    loop For each variable in assigned_vals
        C->>E: Set variable = 1, others = 0
        C->>E: minsn_value(insn)
        E-->>C: result
        C->>C: coefficient = result - const_term
        
        alt Variable size < const_term size
            C->>E: Set variable = -1
            C->>E: minsn_value(insn)
            E-->>C: sext_result
            C->>C: Check if sign extension needed
        end
        
        C->>C: Store coefficient in coeffs map
        C->>E: Reset variable = 0
    end
```

Sources: [linear_exprs.cpp:44-68]()

### Variable Discovery and Assignment

The `default_zero_mcode_emu_t` automatically discovers variables during emulation:

```cpp
intval64_t get_mop_value(const mop_t &mop) override
{
  // Validates mop is a variable type (mop_r, mop_S, mop_v, mop_l)
  mopt_t t = mop.t;
  QASSERT(30695, t == mop_r || t == mop_S || t == mop_v || t == mop_l); // [linear_exprs.hpp:54]()

  auto p = assigned_vals.find(mop); // [linear_exprs.hpp:56]()
  if ( p != assigned_vals.end() )
    return p->second;
  
  // Auto-assign new variables to 0
  intval64_t new_val = intval64_t(0, mop.size); // [linear_exprs.hpp:61]()
  assigned_vals.insert( { mop, new_val } ); // [linear_exprs.hpp:62]()
  return new_val;
}
```

Sources: [linear_exprs.hpp:51-64]()

## Expression Evaluation and Conversion

### Runtime Evaluation

The `evaluate` method computes the linear expression value given variable assignments:

**Evaluation Process Flow**
```mermaid
flowchart LR
    A["const_term"] --> B["res"]
    C["coeffs map"] --> D["For each term in coeffs"]
    D --> E["Get mop_val from emu.get_mop_value(mop)"]
    E --> F["Apply sign/zero extension (ext_val) based on sext set"]
    F --> G["coeff * intval64_t(ext_val, coeff.size)"]
    G --> H["res = res + (coeff * extended_value)"]
    H --> B
    
    I["sext set"] --> F
```

Sources: [linear_exprs.cpp:71-88]()

### SMT Conversion

For formal verification with Z3, linear expressions are converted to SMT format:

```cpp
z3::expr linear_expr_t::to_smt(z3_converter_t &cvtr) const
{
  z3::expr res = cvtr.intval64_to_expr(const_term); // [linear_exprs.cpp:93]()
  
  for ( const auto &term : coeffs ) // [linear_exprs.cpp:95]()
  {
    const mop_t &mop = term.first;
    const intval64_t &coeff = term.second;
    z3::expr mop_expr = cvtr.mop_to_expr(mop); // [linear_exprs.cpp:99]()
    
    z3::expr ext_expr = cvtr.bv_resize_to_len(mop_expr, const_term.size * 8, sext.count(mop) != 0); // [linear_exprs.cpp:101]()
    
    res = res // [linear_exprs.cpp:103]()
        + cvtr.intval64_to_expr(coeff) * ext_expr; // [linear_exprs.cpp:104]()
  }
  
  return res; // [linear_exprs.cpp:107]()
}
```

Sources: [linear_exprs.cpp:91-108]()

### Microcode Generation

The `to_minsn` method reconstructs the linear expression as IDA microcode instructions:

**Microcode Generation Pipeline**
```mermaid
flowchart TD
    A["const_term"] --> B["m_ldc instruction (res)"]
    C["coeffs map"] --> D["For each non-zero coefficient"]
    D --> E["resize_mop(ea, mop, const_term.size, sext.count(mop))"]
    E --> F["m_mul: coeff * resized_mop (mul)"]
    F --> G["m_add: res + mul (add)"]
    G --> H["Update res = add"]
    H --> I["Final minsn_t (res)"]
    
    B --> H
    J["sext set"] --> E
```

The process handles size mismatches through the `resize_mop` helper function [linear_exprs.hpp:27-40](), which generates appropriate extension or truncation instructions (`m_xds`, `m_xdu`, `m_low`, or `m_mov`).

Sources: [linear_exprs.cpp:111-149](), [linear_exprs.hpp:27-40]()

## Integration with MBA Processing

Linear expressions integrate into the broader MBA optimization pipeline as candidate generators. When the optimization engine encounters a potential MBA expression, it creates a `linear_expr_t` instance [linear_exprs.hpp:76]() to test whether the expression can be simplified to a linear form.

The linear expression candidate competes with other strategies (non-linear expressions, oracle lookups, simplified linear conjunctions) based on complexity scoring and formal verification through Z3.

Sources: [linear_exprs.hpp:15-23]()

---

# Page: Non-linear Expressions

# Non-linear Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msynth_parser.hpp](msynth_parser.hpp)
- [nonlin_expr.hpp](nonlin_expr.hpp)

</details>



This document explains how gooMBA handles non-linear Mixed Boolean-Arithmetic (MBA) expressions through normalization and simplification using Boolean-to-MBA transformation rules. This system converts complex Boolean expressions containing logical operations (`AND`, `OR`, `XOR`, `NOT`) into equivalent arithmetic expressions that can be more easily analyzed and optimized.

For information about linear expressions, see [Linear Expressions](#4.1). For equivalence class handling, see [Equivalence Classes](#4.4).

## Overview

The non-linear expression system in gooMBA transforms Boolean expressions into standardized MBA form through a multi-stage pipeline. The `nonlin_expr_t` class implements this transformation by applying a set of predefined Boolean-to-MBA conversion rules, followed by algebraic normalization and simplification.

The system handles expressions containing variables, constants, and Boolean operations by converting them into sums of products where each product consists of variables and conjunctions (AND expressions).

**Processing Pipeline**

```mermaid
flowchart TD
    A[Input_minsn_t] --> B[nonlin_expr_t_constructor]
    B --> C[recur_preprocess]
    C --> D[recur_normalize] 
    D --> E[recur_mul_dist]
    E --> F[apply_rm_par]
    F --> G[is_normalized_check]
    G --> H[build_normal_mba]
    H --> I[simp_nm_mba]
    I --> J[to_minsn_output]
    
    B --> K[Constants_Preparation]
    K --> L["one, two, minus_one"]
    
    G --> |false| M[Processing_Failed]
    G --> |true| H
    
    style A fill:#e1f5fe
    style J fill:#c8e6c9
    style M fill:#ffcdd2
```

Sources: [nonlin_expr.hpp:233-281]()

## Data Structures and Representation

The non-linear expression system uses a hierarchical representation to model MBA expressions in normal form.

**MBA Expression Components**

```mermaid
classDiagram
    class factor_t {
        +factor_type_t t
        +set~mop_t~ ops
        +mop_t op
        +bool is_var()
        +bool is_and_expr()
        +mop_t to_mop()
    }
    
    class product_t {
        <<typedef>>
        map~factor_t, int~
    }
    
    class term_t {
        +int coeff
        +product_t prod
        +mop_t to_mop()
        +qstring print()
    }
    
    class normal_mba_t {
        +qvector~term_t~ terms
        +void dump()
    }
    
    class nonlin_expr_t {
        +mop_t one, two, minus_one
        +minsn_t* cur_mba
        +normal_mba_t nm_mba
        +bool success()
        +minsn_t* to_minsn()
    }
    
    factor_t --> product_t : "counted in"
    product_t --> term_t : "prod member"
    term_t --> normal_mba_t : "terms vector"
    normal_mba_t --> nonlin_expr_t : "nm_mba member"
```

Sources: [nonlin_expr.hpp:51-116](), [nonlin_expr.hpp:123-211](), [nonlin_expr.hpp:214-227]()

### Factor Representation

A `factor_t` represents either a variable or an AND expression:
[nonlin_expr.hpp:51-116]()

| Factor Type | Description | Example |
|-------------|-------------|---------|
| `VAR` | Single variable or negated variable | `x`, `-x` |
| `AND_EXPR` | Conjunction of variables | `x&y`, `x&(-y)&z` |

### Product Representation

Products are represented as frequency maps (`product_t`) where each factor is counted by its occurrence. This approach leverages the commutative and associative properties of multiplication.
[nonlin_expr.hpp:118-123]()

**Example**: `x*y*(x&y)*y*x*y*z` becomes `{ (x, 2), (y, 3), (z, 1), (x&y, 1) }`

Sources: [nonlin_expr.hpp:118-123]()

### Term Structure

Each term consists of a signed coefficient multiplied by a product:
[nonlin_expr.hpp:127-211]()
- **Coefficient**: Integer multiplier
- **Product**: Map of factors to their frequencies

Sources: [nonlin_expr.hpp:127-211]()

## Boolean-to-MBA Transformation Rules

The normalization process applies a comprehensive set of transformation rules that convert Boolean operations into arithmetic equivalents.

**Transformation Rule Mapping**

```mermaid
graph LR
    subgraph "Boolean_Operations"
        A1["(not x) and y"]
        A2["x and (not y)"] 
        A3["(not x) or y"]
        A4["x or (not y)"]
        A5["not (x or y)"]
        A6["not (x xor y)"]
        A7["not (x and y)"]
        A8["x xor y"]
        A9["x or y"]
        A10["not x"]
    end
    
    subgraph "MBA_Equivalents"
        B1["y - (x and y)"]
        B2["swap operands → rule 1"]
        B3["-x + (x and y) - 1"]
        B4["swap operands → rule 3"]
        B5["-x - y + (x and y) - 1"]
        B6["-x - y + 2*(x and y) - 1"]
        B7["-(x and y) - 1"]
        B8["x + y - 2*(x and y)"]
        B9["x + y - (x and y)"]
        B10["-x - 1"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
    A7 --> B7
    A8 --> B8
    A9 --> B9
    A10 --> B10
```

Sources: [nonlin_expr.hpp:423-655]()

### Rule Implementation

The `normalize()` method applies these rules through pattern matching:
[nonlin_expr.hpp:629-655]()

| Rule ID | Pattern | Implementation Function |
|---------|---------|------------------------|
| 1-2 | `(not x) and y` / `x and (not y)` | [nonlin_expr.hpp:444-455]() |
| 3-4 | `(not x) or y` / `x or (not y)` | [nonlin_expr.hpp:458-472]() |
| 5 | `not (x or y)` | [nonlin_expr.hpp:475-486]() |
| 6 | `not (x xor y)` | [nonlin_expr.hpp:489-500]() |
| 7 | `not (x and y)` | [nonlin_expr.hpp:503-512]() |
| 8 | `x xor y` | [nonlin_expr.hpp:515-524]() |
| 9 | `x or y` | [nonlin_expr.hpp:527-536]() |
| 10 | `not x` | [nonlin_expr.hpp:539-547]() |

Sources: [nonlin_expr.hpp:629-655]()

## Processing Pipeline Implementation

The non-linear expression processing follows a structured pipeline that ensures proper transformation and normalization.

**Pipeline Stages**

```mermaid
flowchart TB
    subgraph "Preprocessing_Stage"
        A[recur_preprocess] --> B[Pattern_Replacements]
        B --> C["(x-1) → ~(-x)"]
        B --> D["xdu(and reg,imm) → and new_reg,new_imm"]
    end
    
    subgraph "Normalization_Stage"
        E[recur_normalize] --> F[Boolean_Rule_Application]
        F --> G[match_function]
        G --> H[Transform_Instruction]
    end
    
    subgraph "Distribution_Stage" 
        I[recur_mul_dist] --> J[Multiplicative_Distribution]
        J --> K["(a+b)*c → a*c+b*c"]
    end
    
    subgraph "Simplification_Stage"
        L[apply_rm_par] --> M[Remove_Parentheses]
        M --> N["a-(b+c) → a-b-c"]
    end
    
    subgraph "Validation_Stage"
        O[is_normalized] --> P[Check_Normal_Form]
        P --> Q[build_normal_mba]
        Q --> R[simp_nm_mba]
    end
    
    A --> E
    E --> I  
    I --> L
    L --> O
```

Sources: [nonlin_expr.hpp:242-280]()

### Preprocessing Operations

The preprocessing stage handles special patterns before normalization:
[nonlin_expr.hpp:348-408]()

1. **Subtraction Pattern**: `(x - 1)` in AND context becomes `~(-x)`
2. **Extension Pattern**: `xdu(and reg, imm)` becomes `and new_reg, new_imm`

Sources: [nonlin_expr.hpp:348-408]()

### Multiplication Distribution

The `mul_dist()` function applies the distributive law: `(a+b)*c → a*c + b*c`
[nonlin_expr.hpp:300-334]()

This transformation enables the removal of parentheses and creation of a standardized sum-of-products form.

Sources: [nonlin_expr.hpp:300-334]()

### Parentheses Removal

The `apply_rm_par()` function creates a left-skewed tree structure that facilitates term extraction and merging:
[nonlin_expr.hpp:683-693]()
- `a-(b+c)` becomes `a-b-c`
- `a-(b-c)` becomes `a-b+c`

Sources: [nonlin_expr.hpp:683-693]()

## Validation and Verification

The system includes comprehensive validation to ensure expressions are properly normalized and can be simplified.

**Validation Criteria**

```mermaid
flowchart TD
    A[Input_Expression] --> B[is_factor_check]
    A --> C[is_product_check] 
    A --> D[is_mba_term_check]
    
    B --> E["Variable or AND expression"]
    C --> F["Product of factors"]
    D --> G["Constant, variable, or coefficient*product"]
    
    E --> H[is_normalized_validation]
    F --> H
    G --> H
    
    H --> I[Left_subtree_structure]
    H --> J[Right_operand_mba_terms]
    
    I --> K[Valid_Normal_Form]
    J --> K
    
    style K fill:#c8e6c9
```

Sources: [nonlin_expr.hpp:696-777]()

### Term Validation Functions

| Function | Purpose | Validation Rules |
|----------|---------|------------------|
| `is_factor()` | Validates MBA factors | Variable, negated variable, or AND expression |
| `is_product()` | Validates MBA products | Product of valid factors |
| `is_mba_term()` | Validates MBA terms | Constant, variable, or coefficient*product |
| `is_normalized()` | Validates complete form | Left-skewed tree with MBA terms |

Sources: [nonlin_expr.hpp:698-777]()

## Simplification and Output

After normalization, the system performs algebraic simplification and generates optimized output.

### Like-Term Merging

The `simp_nm_mba()` function combines terms with identical products:
[nonlin_expr.hpp:908-935]()
1. Identify terms with the same product structure
2. Add their coefficients
3. Remove terms with zero coefficients

Sources: [nonlin_expr.hpp:908-935]()

### Output Generation

The `to_minsn()` method reconstructs the simplified expression as a `minsn_t` instruction suitable for the Hex-Rays decompiler:
[nonlin_expr.hpp:960-983]()

```mermaid
flowchart LR
    A[normal_mba_t] --> B[term_iteration]
    B --> C[term_to_mop_conversion]
    C --> D[minsn_construction]
    D --> E[final_minsn_t]
    
    subgraph "Term_Processing"
        F[coefficient] --> G[product_factors]
        G --> H[mop_multiplication]
        H --> I[term_mop]
    end
    
    C --> F
    I --> D
    
    style E fill:#c8e6c9
```

Sources: [nonlin_expr.hpp:960-983]()

This completes the non-linear expression processing pipeline, transforming complex Boolean expressions into optimized MBA form that can be further processed by other gooMBA subsystems.

---

# Page: Linear Conjunctive Expressions

# Linear Conjunctive Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitwise_expr_lookup_tbl.cpp](bitwise_expr_lookup_tbl.cpp)
- [bitwise_expr_lookup_tbl.hpp](bitwise_expr_lookup_tbl.hpp)
- [lin_conj_exprs.hpp](lin_conj_exprs.hpp)
- [simp_lin_conj_exprs.hpp](simp_lin_conj_exprs.hpp)

</details>



Linear conjunctive expressions are a specialized type of MBA (Mixed Boolean-Arithmetic) expression that gooMBA can efficiently recognize and simplify. This system handles expressions that can be represented as linear combinations of conjunctions (AND operations), enabling powerful simplification through coefficient computation and lookup table optimizations.

This page covers the core linear conjunctive expression system and its advanced simplification variant. For information about general linear expressions, see [Linear Expressions](#4.1). For non-linear MBA handling, see [Non-linear Expressions](#4.2).

## Overview

The linear conjunctive expression system consists of two main components:

- **`lin_conj_expr_t`**: Basic linear combination of conjunctions with coefficient computation
- **`simp_lin_conj_expr_t`**: Advanced simplification using the SiMBA algorithm and bitwise lookup tables

These classes enable gooMBA to recognize patterns like `c₀ + c₁(x₀ & x₁) + c₂(x₀ & x₂) + c₃(x₀ & x₁ & x₂)` and simplify them into equivalent but more readable forms.

## Class Hierarchy and Architecture

```mermaid
classDiagram
    candidate_expr_t <|-- lin_conj_expr_t
    lin_conj_expr_t <|-- simp_lin_conj_expr_t
    
    class candidate_expr_t {
        +evaluate(emu) intval64_t
        +to_smt(cvtr) z3_expr
        +to_minsn(ea) minsn_t*
        +dstr() char*
    }
    
    class lin_conj_expr_t {
        #mopvec_t mops
        #coeff_vector_t coeffs
        #eval_trace_t eval_trace
        +compute_coeffs(dest, output_vals)
        +eliminate_variables()
        +assn_to_minsn(assn, size, ea) minsn_t*
        +apply_assignment(assn, dest)
    }
    
    class simp_lin_conj_expr_t {
        -minsn_template_ptr_t non_conj_term
        -qvector~intval64_t~ range
        +simp_2() bool
        +simp_3() bool
        +simp_4() bool
        +simp_5() bool
        +simp_6() bool
        +simp_7() bool
        +simp_8() bool
        +simplify() bool
    }
```

Sources: [lin_conj_exprs.hpp:17-298](), [simp_lin_conj_exprs.hpp:20-311]()

## Basic Linear Conjunctive Expressions

The `lin_conj_expr_t` class forms the foundation for handling linear combinations of conjunctions. It represents expressions of the form:

```
c₀ + c₁·f₁ + c₂·f₂ + ... + cₙ·fₙ
```

where each `fᵢ` is a conjunction (AND operation) of input variables.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `mops` | `mopvec_t` | Input operands (variables) |
| `coeffs` | `coeff_vector_t` | Coefficients for each conjunction term |
| `eval_trace` | `eval_trace_t` | Truth table evaluation results |

Sources: [lin_conj_exprs.hpp:21-23]()

### Coefficient Computation Algorithm

The system uses forward substitution to solve the linear equation `Ax = y`, where:
- `A` is a binary matrix representing conjunctions
- `y` is the output values from truth table evaluation  
- `x` is the desired coefficient vector

```mermaid
flowchart TD
    A[minsn_t Input] --> B["default_zero_mcode_emu_t"]
    B --> C["Truth Table Generation"]
    C --> D["2^n Assignments"]
    D --> E["eval_trace Population"]
    E --> F["compute_coeffs()"]
    F --> G["Forward Substitution"]
    G --> H["Coefficient Vector"]
    
    subgraph "Algorithm Details"
        I["A[i,j] = (i & j) == j"]
        J["Lower Triangular Matrix"]
        K["curr_coeff = output[i] - Σ(dest[j])"]
    end
    
    F --> I
    G --> J
    G --> K
```

The `compute_coeffs` method [lin_conj_exprs.hpp:85-110]() calculates these coefficients. It initializes `dest[0]` with `output_vals[0]` and then iteratively computes `curr_coeff` by subtracting previously computed coefficients `dest[j]` if the `j`-th conjunction is a sub-conjunction of the `i`-th assignment.

Sources: [lin_conj_exprs.hpp:85-116](), [lin_conj_exprs.hpp:143-173]()

### Variable Elimination

The system automatically eliminates unnecessary variables by checking if all terms containing a variable have zero coefficients:

```mermaid
flowchart LR
    A["eliminate_variables()"] --> B["can_eliminate_variable(i)"]
    B --> C{"All coeffs[assn] == 0<br/>where (assn >> i) & 1 == 1?"}
    C -->|Yes| D["eliminate_variable(i)"]
    C -->|No| E["Keep Variable"]
    D --> F["Remove from mops, coeffs, eval_trace"]
    F --> A
```

The `eliminate_variables` method [lin_conj_exprs.hpp:129-139]() iterates through the input operands (`mops`) and calls `can_eliminate_variable` to determine if a variable can be removed. If so, `eliminate_variable` is called to remove the variable and update the `mops`, `coeffs`, and `eval_trace` accordingly.

Sources: [lin_conj_exprs.hpp:129-139](), [lin_conj_exprs.hpp:263-297]()

## Simplified Linear Conjunctive Expressions

The `simp_lin_conj_expr_t` class extends the basic functionality with advanced simplification using the SiMBA (Simplification of Mixed Boolean Arithmetic) algorithm. It introduces additional bitwise expressions beyond simple conjunctions.

### Enhanced Architecture

The `simp_lin_conj_expr_t` class [simp_lin_conj_exprs.hpp:20-21]() inherits from `lin_conj_expr_t` and adds:
- **`non_conj_term`**: A `minsn_template_ptr_t` [simp_lin_conj_exprs.hpp:23]() to store additional bitwise expressions derived from lookup tables. It is initialized to a constant zero.
- **`range`**: A `qvector<intval64_t>` [simp_lin_conj_exprs.hpp:24]() storing the sorted unique values present in the `eval_trace`. This is recomputed by `recompute_range()` [simp_lin_conj_exprs.hpp:26-36]().
- **Simplification cases**: Eight distinct simplification patterns (`simp_2` through `simp_8`) [simp_lin_conj_exprs.hpp:92-271]() that attempt to reduce the expression based on the number and values in `range` and `eval_trace`.

### Simplification Algorithm Flow

The `simp_lin_conj_expr_t` constructor [simp_lin_conj_exprs.hpp:67-72]() first calls the base class constructor, then `eliminate_variables()`, `recompute_range()`, and finally `simplify()`. The `simplify()` method (not shown in provided code, but implied by the `simp_X` methods) attempts to apply a series of simplification rules.

```mermaid
flowchart TD
    A["simp_lin_conj_expr_t(lin_conj_expr_t)"] --> B["eliminate_variables()"]
    B --> C["recompute_range()"]
    C --> D["simplify()"]
    
    D --> E{"simp_2()<br/>2 values, first=0"}
    E -->|Yes| F["Lookup bit_trace<br/>Multiply by a"]
    E -->|No| G{"simp_3()<br/>2 values, b=2a"}
    
    G -->|Yes| H["Negate expression<br/>Multiply by -a"]
    G -->|No| I{"simp_4()<br/>2 values, general"}
    
    I -->|Yes| J["Constant term + weighted expr"]
    I -->|No| K{"simp_5()<br/>3 values, first=0"}
    
    K -->|Yes| L["Two separate expressions<br/>a*expr_a + b*expr_b"]
    K -->|No| M{"simp_6()<br/>3 values, a=b+c"}
    
    M -->|Yes| N["Combined expressions<br/>b*(ab_expr) + c*(ac_expr)"]
    M -->|No| O{"simp_7()<br/>3 values, general"}
    
    O -->|Yes| P["Three separate expressions"]
    O -->|No| Q{"simp_8()<br/>Non-zero first value"}
    
    Q -->|Yes| R["Extract constant<br/>Recurse"]
    Q -->|No| S["No simplification"]
    
    F --> T["reset_eval_trace()"]
    H --> T
    J --> T
    L --> T
    N --> T
    P --> T
    R --> U["Recursive simplify()"]
    T --> V["Success"]
```

Each `simp_X()` method [simp_lin_conj_exprs.hpp:92-271]() checks specific conditions on the `range` size and `eval_trace` values. If a condition is met, it constructs a simplified expression using `minsn_template_ptr_t` objects and updates `non_conj_term`. After a successful simplification, `reset_eval_trace()` [simp_lin_conj_exprs.hpp:56-62]() is called to clear the `eval_trace` and recompute coefficients and range, preparing for further simplification passes.

Sources: [simp_lin_conj_exprs.hpp:274-293](), [simp_lin_conj_exprs.hpp:92-271]()

### Bitwise Expression Integration

A crucial part of the simplification process is the use of a lookup table for common bitwise expressions. The `bw_expr_tbl_t` singleton [bitwise_expr_lookup_tbl.hpp:20-21]() provides this functionality.

```mermaid
graph LR
    A["eval_trace_to_bit_trace()"] --> B["uint64 bit_trace"]
    B --> C["bw_expr_tbl_t::instance"]
    C --> D["lookup(mops.size(), bit_trace)"]
    D --> E["minsn_template_ptr_t"]
    E --> F["Combine with coefficients"]
    F --> G["non_conj_term += coeff * template"]
```

The `eval_trace_to_bit_trace` method [simp_lin_conj_exprs.hpp:41-53]() converts a given `eval_trace_t` and a target value `pos` into a `uint64` bitfield. This bitfield represents the truth vector for a boolean function. This `bit_trace` is then used to query `bw_expr_tbl_t::instance.lookup()` [simp_lin_conj_exprs.hpp:102]() to retrieve a `minsn_template_ptr_t` representing the shortest equivalent bitwise expression. The `lookup` method [bitwise_expr_lookup_tbl.hpp:33-42]() handles up to 3 variables and asserts that the 0th bit of `bit_trace` is 0 (meaning the function returns 0 for all-zero inputs). The `bw_expr_tbl_t` constructor [bitwise_expr_lookup_tbl.cpp:14-111]() pre-populates the lookup table (`tbl`) with `minsn_template_ptr_t` for 1, 2, and 3 variables, ordered by their numeric evaluation trace.

Sources: [simp_lin_conj_exprs.hpp:41-53](), [simp_lin_conj_exprs.hpp:102-106](), [bitwise_expr_lookup_tbl.hpp:20-42](), [bitwise_expr_lookup_tbl.cpp:14-111]()

## Integration with Optimization Pipeline

Linear conjunctive expressions integrate with the broader optimization system through the candidate generation and verification pipeline:

```mermaid
sequenceDiagram
    participant OPT as "Optimizer"
    participant LIN as "lin_conj_expr_t"
    participant SIMP as "simp_lin_conj_expr_t"
    participant LOOKUP as "bw_expr_tbl_t"
    participant Z3 as "Z3 Verifier"
    
    OPT->>LIN: "new lin_conj_expr_t(minsn)"
    LIN->>LIN: "Truth table evaluation"
    LIN->>LIN: "Coefficient computation"
    LIN-->>OPT: "Basic candidate"
    
    OPT->>SIMP: "new simp_lin_conj_expr_t(lin_expr)"
    SIMP->>SIMP: "eliminate_variables()"
    SIMP->>SIMP: "recompute_range()"
    
    loop "Simplification Cases"
        SIMP->>LOOKUP: "lookup(size, bit_trace)"
        LOOKUP-->>SIMP: "minsn_template"
        SIMP->>SIMP: "Combine with coefficients"
    end
    
    SIMP-->>OPT: "Simplified candidate"
    
    OPT->>Z3: "Verify equivalence"
    Z3-->>OPT: "Proof result"
```

Sources: [lin_conj_exprs.hpp:143-173](), [simp_lin_conj_exprs.hpp:67-72]()

## Constants and Limitations

| Constant | Value | Purpose |
|----------|-------|---------|
| `LIN_CONJ_MAX_VARS` | 16 | Maximum input variables for truth table |
| Truth table size | 2^n | Where n = number of variables |
| Variable limit | 1-3 | Simplification works for up to 3 variables |

The `LIN_CONJ_MAX_VARS` constant [lin_conj_exprs.hpp:15]() limits the number of variables for which a `lin_conj_expr_t` can be created, due to the exponential growth of the truth table. The `bw_expr_tbl_t::lookup` method [bitwise_expr_lookup_tbl.hpp:37]() explicitly asserts that `nvars` is less than or equal to 3, indicating that the pre-computed lookup table is currently limited to expressions with up to three variables.

Sources: [lin_conj_exprs.hpp:15](), [simp_lin_conj_exprs.hpp:276-277](), [bitwise_expr_lookup_tbl.hpp:37]()

---

# Page: Equivalence Classes

# Equivalence Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [equiv_class.cpp](equiv_class.cpp)
- [equiv_class.hpp](equiv_class.hpp)

</details>





The equivalence class system provides a mechanism for identifying and managing semantically equivalent mathematical expressions within gooMBA. This system enables the plugin to find pre-computed simplified forms of complex MBA expressions by grouping expressions that produce identical outputs for the same inputs. For information about the oracle files that store pre-computed equivalence classes, see [Oracle System](#6.3).

## Core Concepts

### Expression Fingerprinting

The equivalence class system uses behavioral fingerprinting to identify semantically equivalent expressions. Each expression is evaluated against a set of test cases, and the resulting output values are hashed to create a unique fingerprint.

```mermaid
graph TD
    EXPR["minsn_t Expression"] --> TESTCASES["Test Case Evaluation"]
    TESTCASES --> OUTPUTS["output_behavior_t"]
    OUTPUTS --> HASH["FNV-1a Hash Function"]
    HASH --> FINGERPRINT["func_fingerprint_t"]
    
    subgraph "Test Case Generation"
        TC1["testcase_t[0]"]
        TC2["testcase_t[1]"]  
        TCN["testcase_t[n]"]
    end
    
    TC1 --> TESTCASES
    TC2 --> TESTCASES
    TCN --> TESTCASES
    
    subgraph "Variable Mapping"
        VMAP["var_mapping_t"]
        VMAP --> TESTCASES
    end
```

Sources: [equiv_class.hpp:20-42](), [equiv_class.hpp:95-108]()

The fingerprinting process uses the `compute_fingerprint_from_outputs` function [equiv_class.hpp:31-42]() which implements the FNV-1a hash algorithm to convert output behaviors into compact 64-bit fingerprints.

### Equivalence Class Structure

Equivalence classes are organized as collections of expressions that share the same fingerprint, stored in complexity-sorted sets to prioritize simpler equivalent expressions.

```mermaid
graph LR
    subgraph "equiv_class_map_t"
        FP1["func_fingerprint_t"] --> SET1["minsn_set_t"]
        FP2["func_fingerprint_t"] --> SET2["minsn_set_t"]
        FPN["func_fingerprint_t"] --> SETN["minsn_set_t"]
    end
    
    subgraph "minsn_set_t (Complexity Sorted)"
        SIMPLE["Simple Expression"]
        MEDIUM["Medium Expression"]
        COMPLEX["Complex Expression"]
        SIMPLE --> MEDIUM
        MEDIUM --> COMPLEX
    end
    
    SET1 --> SIMPLE
```

Sources: [equiv_class.hpp:18](), [equiv_class.hpp:24]()

## Main Components

### equiv_class_finder_t

The `equiv_class_finder_t` class [equiv_class.hpp:53-163]() serves as the primary interface for equivalence class operations, managing in-memory collections of equivalent expressions and providing candidate generation functionality.

| Component | Type | Purpose |
|-----------|------|---------|
| `equiv_classes` | `equiv_class_map_t` | Maps fingerprints to sets of equivalent expressions |
| `testcases` | `qvector<testcase_t>` | Test input vectors for fingerprint computation |
| `helper_emu_t` | Nested class | Evaluates expressions against test cases |

```mermaid
graph TD
    FINDER["equiv_class_finder_t"] --> ECLASSES["equiv_classes: equiv_class_map_t"]
    FINDER --> TESTCASES["testcases: qvector<testcase_t>"]
    
    subgraph "Core Operations"
        COMPUTE["compute_fingerprint()"]
        ADD["add_abstract_minsn()"]
        FIND["find_equiv_class()"]
        CANDIDATES["find_candidates()"]
    end
    
    FINDER --> COMPUTE
    FINDER --> ADD
    FINDER --> FIND
    FINDER --> CANDIDATES
    
    subgraph "helper_emu_t"
        EMU["Expression Emulator"]
        GETVAL["get_mop_value()"]
        EMU --> GETVAL
    end
    
    TESTCASES --> EMU
```

Sources: [equiv_class.hpp:53-163](), [equiv_class.hpp:61-81]()

### equiv_class_finder_lazy_t

The lazy-loading variant extends the base finder to efficiently access pre-computed equivalence classes from oracle files without loading entire datasets into memory.

```mermaid
graph TD
    LAZY["equiv_class_finder_lazy_t"] --> BASE["equiv_class_finder_t"]
    
    subgraph "File Management"
        FILE["file: FILE*"]
        FSIZE["fsize: qoff64_t"]
        VERSION["format_version: uint32"]
        OFFSET["minsns_offset: uint64"]
    end
    
    subgraph "Index System"
        IDX["index: equiv_class_idx_t"]
        ENTRIES["qvector<equiv_class_idx_entry_t>"]
        IDX --> ENTRIES
    end
    
    LAZY --> FILE
    LAZY --> IDX
    
    subgraph "Lazy Operations"
        READ["read_minsn_set_from_file()"]
        FINDOVER["find_equiv_class() override"]
    end
    
    LAZY --> READ
    LAZY --> FINDOVER
```

Sources: [equiv_class.hpp:211-303](), [equiv_class.hpp:166-176](), [equiv_class.hpp:179-207]()

## Oracle System Integration

### Index Structure

The oracle system uses a binary index to enable efficient lookups of equivalence classes without loading the entire file into memory. The `equiv_class_idx_t` structure [equiv_class.hpp:179-207]() manages this index.

| Field | Type | Purpose |
|-------|------|---------|
| `fingerprint` | `func_fingerprint_t` | Expression fingerprint for lookup |
| `offset` | `uint64_t` | File offset to equivalence class data |

```mermaid
graph LR
    subgraph "Oracle File Structure"
        HEADER["File Header"]
        VERSION["Format Version"]
        TESTCASES["Test Cases"]
        INDEX["equiv_class_idx_t"]
        MINSNS["Serialized minsn_t Data"]
    end
    
    HEADER --> VERSION
    VERSION --> TESTCASES
    TESTCASES --> INDEX
    INDEX --> MINSNS
    
    subgraph "Index Lookup Process"
        QUERY["Query Fingerprint"]
        BINARY["Binary Search"]
        OFFSET["File Offset"]
        DESERIAL["Deserialize minsn_set_t"]
    end
    
    QUERY --> BINARY
    INDEX --> BINARY
    BINARY --> OFFSET
    OFFSET --> DESERIAL
    MINSNS --> DESERIAL
```

Sources: [equiv_class.hpp:166-207](), [equiv_class.hpp:258-292]()

## Candidate Generation Process

### Expression Concretization

The system transforms abstract expressions from oracle files into concrete expressions that can be applied to specific instructions through variable mapping and resizing. This is handled by `make_concrete_minsn` [equiv_class.cpp:15-54]().

```mermaid
graph TD
    INPUT["Input minsn_t"] --> GETMOPS["get_input_mops()"]
    GETMOPS --> PERMUTE["Variable Permutations"]
    
    PERMUTE --> MAPPING["create_var_mapping()"]
    MAPPING --> FINGERPRINT["compute_fingerprint()"]
    
    FINGERPRINT --> LOOKUP["find_equiv_class()"]
    LOOKUP --> ABSTRACT["Abstract minsn_t from Oracle"]
    
    ABSTRACT --> CONCRETE["make_concrete_minsn()"]
    
    subgraph "make_concrete_minsn Process"
        VISITOR["mop_reassigner_t"]
        REPLACE["Replace mop_l with concrete mop_d"]
        RESIZE["resize_mop()"]
        
        VISITOR --> REPLACE
        REPLACE --> RESIZE
    end
    
    CONCRETE --> VISITOR
    RESIZE --> RESULT["Concrete Candidate"]
```

Sources: [equiv_class.cpp:16-54](), [equiv_class.cpp:64-103]()

### Permutation Strategy

The candidate generation process explores different variable orderings to maximize the chance of finding matching fingerprints in the oracle database. This is implemented in `equiv_class_finder_t::find_candidates` [equiv_class.cpp:64-103]() using `std::next_permutation` [equiv_class.cpp:102]().

```mermaid
graph LR
    VARS["input_mops: mopvec_t"] --> PERM1["Permutation 1"]
    VARS --> PERM2["Permutation 2"]
    VARS --> PERMN["Permutation N"]
    
    PERM1 --> MAP1["var_mapping_t"]
    PERM2 --> MAP2["var_mapping_t"]
    PERMN --> MAPN["var_mapping_t"]
    
    MAP1 --> FP1["fingerprint_1"]
    MAP2 --> FP2["fingerprint_2"]
    MAPN --> FPN["fingerprint_N"]
    
    subgraph "Limits"
        MAXFP["EQUIV_CLASS_MAX_FINGERPRINTS"]
        MAXCAND["EQUIV_CLASS_MAX_CANDIDATES"]
    end
    
    FP1 --> MAXFP
    FP2 --> MAXFP
    FPN --> MAXCAND
```

Sources: [equiv_class.cpp:71-102]()

The system enforces limits defined by `EQUIV_CLASS_MAX_FINGERPRINTS` and `EQUIV_CLASS_MAX_CANDIDATES` constants to prevent excessive computation time during candidate generation.

---

# Page: Formal Verification

# Formal Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optimizer.cpp](optimizer.cpp)
- [smt_convert.hpp](smt_convert.hpp)

</details>



This document explains how gooMBA ensures mathematical correctness of MBA (Mixed Boolean-Arithmetic) expression optimizations through formal verification using the Z3 SMT solver. The formal verification system provides mathematical guarantees that proposed optimizations preserve the semantic meaning of expressions before they are applied to the decompiled code.

For detailed information about Z3 integration specifics, see [Z3 Integration](#5.1). For the technical details of converting expressions to SMT format, see [SMT Conversion](#5.2).

## Purpose and Scope

The formal verification system serves as the mathematical foundation that ensures all MBA optimizations are semantically correct. Without formal verification, expression simplifications could introduce subtle bugs that would corrupt the decompiled output. This system prevents false optimizations by proving mathematical equivalence between original and simplified expressions using satisfiability modulo theories (SMT) solving.

## Role in the Optimization Pipeline

The formal verification system operates as a critical gate in the MBA optimization pipeline. Every proposed optimization must pass through formal verification before being applied to the microcode.

### Verification Workflow

```mermaid
flowchart TD
    A["minsn_t original_expr"] --> B["Generate Candidates"]
    B --> C["candidate_1"]
    B --> D["candidate_2"]
    B --> E["candidate_n"]

    C --> F["z3_converter_t"]
    D --> F
    E --> F

    F --> G["Z3 SMT Expressions"]
    G --> H["z3::solver"]
    H --> I{"Equivalence Check"}

    I -->|"Proven Equivalent"| J["Apply Optimization"]
    I -->|"Not Equivalent"| K["Reject Candidate"]
    I -->|"Timeout/Unknown"| L["Conservative Rejection"]

    J --> M["Optimized Expression"]
    K --> N["Try Next Candidate"]
    L --> N

    N --> O{"More Candidates?"}
    O -->|"Yes"| F
    O -->|"No"| P["Keep Original Expression"]
```

The `check_and_substitute` function [optimizer.cpp:29-111]() is responsible for orchestrating the verification process. It compares the original instruction (`insn`) with a candidate simplified instruction (`cand_insn`) using Z3. If the candidate is simpler and proven equivalent, it is substituted. The `skip_proofs` function [optimizer.cpp:17-19]() allows bypassing the Z3 proof step for debugging or performance reasons.

Sources: [optimizer.cpp:29-111](), [optimizer.cpp:17-19]()

## Formal Verification Architecture

The formal verification system consists of two main components working together to provide mathematical guarantees:

### Core Components

| Component | Class/File | Purpose |
|-----------|------------|---------|
| SMT Converter | `z3_converter_t` | Converts Hex-Rays microcode to Z3 bitvector expressions |
| Z3 Context | `z3::context` | Manages Z3 solver instance and expression creation |
| Variable Mapping | `stk_map`, `glb_map`, `local_map`, `reg_map` | Maps program variables to Z3 bitvector variables |
| Expression Cache | `cache` | Optimizes conversion by caching previously converted expressions |

```mermaid
graph TB
    subgraph "Hex-Rays Microcode Domain"
        MINSN["minsn_t instructions"]
        MOP["mop_t operands"]
        VARS["Program Variables"]
    end

    subgraph "z3_converter_t Translation Layer"
        CACHE["cache"]
        STKMMAP["stk_map (Stack Variables)"]
        GLBMAP["glb_map (Global Variables)"]
        LOCALMAP["local_map (Local Variables)"]
        REGMAP["reg_map (Register Variables)"]
    end

    subgraph "Z3 SMT Domain"
        CONTEXT["z3::context"]
        BITVEC["Bitvector Expressions"]
        SOLVER["z3::solver"]
        PROOF["Equivalence Proofs"]
    end

    MINSN["minsn_t"] --> CONVERTER["z3_converter_t::minsn_to_expr()"]
    CONVERTER --> CACHE["cache"]
    CONVERTER --> MOP_TO_EXPR["z3_converter_t::mop_to_expr()"]
    MOP_TO_EXPR --> STKMMAP["stk_map"]
    MOP_TO_EXPR --> GLBMAP["glb_map"]
    MOP_TO_EXPR --> LOCALMAP["local_map"]
    MOP_TO_EXPR --> REGMAP["reg_map"]

    CACHE --> CONTEXT["z3::context"]
    STKMMAP --> CONTEXT
    GLBMAP --> CONTEXT
    LOCALMAP --> CONTEXT
    REGMAP --> CONTEXT

    CONTEXT --> BITVEC["z3::expr Bitvector"]
    BITVEC --> SOLVER["z3::solver"]
    SOLVER --> PROOF["z3::check_result"]
```

Sources: [smt_convert.hpp:14-148](), [smt_convert.hpp:43](), [smt_convert.hpp:30](), [smt_convert.hpp:31](), [smt_convert.hpp:32](), [smt_convert.hpp:33](), [smt_convert.hpp:35]()

## Z3 SMT Solver Integration

gooMBA integrates the Z3 theorem prover as an external dependency to perform formal verification of expression equivalences. Z3 operates on bitvector theories, making it well-suited for reasoning about fixed-width arithmetic operations common in MBA expressions.

### Integration Architecture

```mermaid
graph LR
    subgraph "gooMBA Plugin"
        CONV["z3_converter_t"]
        CACHE["cache"]
    end

    subgraph "Z3 External Library"
        CONTEXT["z3::context"]
        SOLVER["z3::solver"]
        BITVEC["Bitvector Theory"]
    end

    subgraph "Build System"
        Z3BUILD["Z3 Binary Build"]
        LIBZ3["libz3 Libraries"]
    end

    CONV --> CONTEXT
    CACHE --> CONTEXT
    CONTEXT --> SOLVER
    SOLVER --> BITVEC

    Z3BUILD --> LIBZ3
    LIBZ3 --> CONTEXT
```

The Z3 solver must be built separately and its binaries extracted to the `z3/` directory as indicated in the build documentation. The `z3_converter_t` class [smt_convert.hpp:14]() holds a `z3::context` [smt_convert.hpp:25]() instance to manage the Z3 environment. The `check_and_substitute` function [optimizer.cpp:29-111]() creates a `z3_converter_t` [optimizer.cpp:46]() and uses it to convert `minsn_t` objects into Z3 expressions [optimizer.cpp:56-57](), which are then passed to a `z3::solver` [optimizer.cpp:60]() for checking satisfiability.

Sources: [smt_convert.hpp:14](), [smt_convert.hpp:25](), [optimizer.cpp:29-111](), [optimizer.cpp:46](), [optimizer.cpp:56-57](), [optimizer.cpp:60]()

## Expression Conversion Process

The conversion from Hex-Rays microcode to Z3 expressions follows a systematic approach that preserves the bit-level semantics of operations while enabling formal reasoning.

### Conversion Pipeline

```mermaid
flowchart TD
    A["minsn_t instruction"] --> B["z3_converter_t::minsn_to_expr()"]
    B --> C["Process Operands"]
    C --> D["z3_converter_t::mop_to_expr()"]

    D --> E{"mop_t type?"}
    E -->|"mop_S"| F["Stack Variable"]
    E -->|"mop_v"| G["Global Variable"]
    E -->|"mop_l"| H["Local Variable"]
    E -->|"mop_r"| I["Register"]
    E -->|"mop_n"| J["Immediate Value"]

    F --> K["z3_converter_t::find_update(stk_map)"]
    G --> L["z3_converter_t::find_update(glb_map)"]
    H --> M["z3_converter_t::find_update(local_map)"]
    I --> N["z3_converter_t::find_update(reg_map)"]
    J --> O["z3_converter_t::intval64_to_expr()"]

    K --> P["z3::expr bitvector"]
    L --> P
    M --> P
    N --> P
    O --> P

    P --> Q["cache Result"]
    Q --> R["Return Z3 Expression"]
```

The `z3_converter_t::minsn_to_expr` [smt_convert.hpp:43]() and `z3_converter_t::mop_to_expr` [smt_convert.hpp:42]() methods are central to this process. They recursively convert microcode instructions and their operands into Z3 expressions. The `z3_converter_t::lookup` function [smt_convert.hpp:119-147]() handles the mapping of microcode operands (`mop_t`) to Z3 expressions, utilizing the internal `cache` [smt_convert.hpp:35]() to avoid redundant conversions.

### Variable Mapping Strategy

The conversion system addresses the overlapping variable problem by mapping each byte of program memory to individual 8-bit Z3 bitvectors. This approach ensures that operations on overlapping memory regions are correctly modeled in the SMT domain. The `z3_converter_t::find_update` function [smt_convert.hpp:93-116]() is responsible for creating and managing these byte-level mappings within `stk_map`, `glb_map`, `local_map`, and `reg_map`.

| Variable Type | Map | Address Resolution |
|---------------|-----|-------------------|
| Stack Variables | `stk_map` | `mop.s->off + byte_offset` |
| Global Variables | `glb_map` | `mop.g + byte_offset` |
| Local Variables | `local_map` | `mop.l->off + byte_offset` |
| Registers | `reg_map` | `mop.r + byte_offset` |

Sources: [smt_convert.hpp:42-43](), [smt_convert.hpp:93-116](), [smt_convert.hpp:119-147](), [smt_convert.hpp:30](), [smt_convert.hpp:31](), [smt_convert.hpp:32](), [smt_convert.hpp:33]()

## Verification Guarantees

The formal verification system provides strong mathematical guarantees about optimization correctness:

### Soundness Properties

1.  **Semantic Preservation**: Proven equivalent expressions produce identical outputs for all possible input values
2.  **Bit-level Accuracy**: Operations are modeled at the bit level, preserving overflow and underflow behavior
3.  **Conservative Safety**: Unproven equivalences are rejected, preventing incorrect optimizations
4.  **Timeout Handling**: Time limits prevent verification from blocking the optimization process indefinitely. The `z3_timeout` parameter [optimizer.cpp:32]() controls this behavior, and `z3_assume_timeouts_correct` [optimizer.cpp:33]() allows assuming correctness on timeouts.

### Bitvector Operations Support

The converter supports the full range of bitvector operations required for MBA verification:

```mermaid
graph TD
    subgraph "Bitvector Extensions"
        ZEXT["bv_zext_to_len() - Zero Extension"]
        SEXT["bv_sext_to_len() - Sign Extension"]
        RESIZE["bv_resize_to_len() - Resize with Extract"]
    end

    subgraph "Boolean Conversion"
        BOOL2BV["bool_to_bv() - Boolean to Bitvector"]
        ITE["z3::ite() - Conditional Selection"]
    end

    subgraph "Memory Assembly"
        CONCAT["z3::concat() - Byte Concatenation"]
        EXTRACT["extract() - Bit Range Selection"]
    end

    ZEXT --> RESIZE
    SEXT --> RESIZE
    BOOL2BV --> ITE
    CONCAT --> EXTRACT
```

These operations are implemented as helper functions within `z3_converter_t` [smt_convert.hpp:46-81]() and `z3_converter_t::intval64_to_expr` [smt_convert.hpp:84-87](), ensuring accurate representation of microcode semantics in the Z3 environment.

Sources: [smt_convert.hpp:46-81](), [smt_convert.hpp:84-87](), [optimizer.cpp:32](), [optimizer.cpp:33]()

---

# Page: Z3 Integration

# Z3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [optimizer.cpp](optimizer.cpp)
- [z3++_no_warn.h](z3++_no_warn.h)
- [z3/readme.txt](z3/readme.txt)

</details>



This document covers gooMBA's integration with the Z3 SMT solver, which provides formal verification capabilities for expression equivalence checking. Z3 is used to mathematically prove that candidate simplified expressions are semantically equivalent to the original Mixed Boolean-Arithmetic (MBA) expressions before applying optimizations.

For information about the SMT conversion process and expression formatting, see [SMT Conversion](#5.2). For details about the optimization engine that uses Z3 verification, see [Optimization Engine](#3.2).

## Z3 Setup and Dependencies

The Z3 SMT solver is an external dependency that must be built and installed separately from the main gooMBA plugin. The integration expects Z3 binaries and header files to be available in a specific directory structure.

### Directory Structure

```
z3/
├── bin/        # Z3 executable and dynamic libraries
├── include/    # Z3 C++ API headers
└── readme.txt  # Installation instructions
```

The Z3 build artifacts should be extracted to the `z3/` directory as indicated in [z3/readme.txt:1]().

### Header Integration

The Z3 C++ API is accessed through a wrapper header that suppresses compiler warnings:

```mermaid
graph TD
    CONVERT["smt_convert.hpp"] --> WRAPPER["z3++_no_warn.h"]
    WRAPPER --> Z3API["Z3 C++ API Headers"]
    CONVERT --> HEXRAYS["hexrays.hpp"]
    
    CONVERT --> CONVERTER["z3_converter_t class"]
    
    style CONVERTER fill:#f9f9f9
    style Z3API fill:#e8f4f8
```

**Sources:** [z3++_no_warn.h:1-10]()

## Core Conversion Framework

The `z3_converter_t` class serves as the primary interface between gooMBA's internal expression representation and Z3's SMT-LIB format. This class handles the conversion of Hex-Rays microcode instructions and operands into Z3 bitvector expressions.

### z3_converter_t Class Structure

```mermaid
classDiagram
    class z3_converter_t {
        -char namebuf[12]
        -int next_free_varnum
        +z3::context context
        +map~uval_t, z3::expr~ stk_map
        +map~uval_t, z3::expr~ glb_map  
        +map~uval_t, z3::expr~ local_map
        +map~uval_t, z3::expr~ reg_map
        +map~mop_t, z3::expr~ cache
        
        -build_new_varname() const char*
        +create_new_z3_var(mop_t) z3::expr
        +mop_to_expr(mop_t) z3::expr
        +minsn_to_expr(minsn_t) z3::expr
        +bool_to_bv(z3::expr, uint) z3::expr
        +bv_zext_to_len(z3::expr, uint) z3::expr
        +bv_sext_to_len(z3::expr, uint) z3::expr
        +bv_resize_to_len(z3::expr, uint, bool) z3::expr
        +intval64_to_expr(intval64_t) z3::expr
        +find_update(uval_t, size_t, map) z3::expr
        +lookup(mop_t) z3::expr
    }
```

**Sources:** [smt_convert.hpp:14-148]()

### Variable Naming and Context Management

The converter maintains a Z3 context and generates unique variable names using an internal counter:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `namebuf[12]` | Buffer for generated variable names | [smt_convert.hpp:16]() |
| `next_free_varnum` | Counter for unique variable generation | [smt_convert.hpp:17]() |
| `build_new_varname()` | Creates names like "y0", "y1", etc. | [smt_convert.hpp:18-22]() |
| `context` | Z3 context for all expressions | [smt_convert.hpp:25]() |

**Sources:** [smt_convert.hpp:16-25]()

## Expression Translation Process

The conversion process transforms Hex-Rays microcode operands and instructions into Z3 bitvector expressions through a series of translation methods.

### Operand to Expression Conversion

```mermaid
flowchart TD
    MOP["mop_t operand"] --> CACHE_CHECK{"Check cache"}
    CACHE_CHECK -->|Hit| RETURN_CACHED["Return cached expr"]
    CACHE_CHECK -->|Miss| TYPE_SWITCH{"Switch on mop.t"}
    
    TYPE_SWITCH -->|mop_S| STK_VAR["Stack Variable<br/>find_update(stk_map)"]
    TYPE_SWITCH -->|mop_v| GLB_VAR["Global Variable<br/>find_update(glb_map)"]
    TYPE_SWITCH -->|mop_l| LOCAL_VAR["Local Variable<br/>find_update(local_map)"]
    TYPE_SWITCH -->|mop_r| REG_VAR["Register<br/>find_update(reg_map)"]
    TYPE_SWITCH -->|Other| CREATE_NEW["create_new_z3_var()"]
    
    STK_VAR --> CACHE_STORE["Store in cache"]
    GLB_VAR --> CACHE_STORE
    LOCAL_VAR --> CACHE_STORE
    REG_VAR --> CACHE_STORE
    CREATE_NEW --> CACHE_STORE
    
    CACHE_STORE --> Z3_EXPR["z3::expr result"]
```

**Sources:** [smt_convert.hpp:119-146]()

### Bitvector Size Manipulation

The converter provides utilities for handling different bitvector sizes, which is crucial for accurately modeling different data types:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `bv_zext_to_len()` | Zero-extend bitvector | Preserves unsigned semantics [smt_convert.hpp:52-58]() |
| `bv_sext_to_len()` | Sign-extend bitvector | Preserves signed semantics [smt_convert.hpp:61-67]() |
| `bv_resize_to_len()` | Resize with truncation/extension | Handles both directions [smt_convert.hpp:70-81]() |
| `bool_to_bv()` | Convert boolean to bitvector | Uses ite(bool, 1, 0) pattern [smt_convert.hpp:46-49]() |

**Sources:** [smt_convert.hpp:46-87]()

## Memory and Register Modeling

The Z3 integration models memory and registers as collections of 8-bit bitvectors to handle overlapping accesses accurately. This approach mirrors the byte-level modeling used in the heuristics system.

### Memory Map Organization

```mermaid
graph TB
    subgraph "Memory Maps (8-bit bitvectors)"
        STK_MAP["stk_map<br/>Stack Variables"]
        GLB_MAP["glb_map<br/>Global Variables"] 
        LOCAL_MAP["local_map<br/>Local Variables"]
        REG_MAP["reg_map<br/>Registers"]
    end
    
    subgraph "Access Pattern"
        OFFSET["uval_t offset"] --> FIND_UPDATE["find_update()"]
        SIZE["size_t size"] --> FIND_UPDATE
        FIND_UPDATE --> BYTE_ASSEMBLY["Assemble bytes<br/>high-to-low order"]
        BYTE_ASSEMBLY --> CONCAT["z3::concat()"]
    end
    
    subgraph "Variable Creation"
        MISSING_BYTE["Missing byte"] --> NEW_VAR["build_new_varname()"]
        NEW_VAR --> Z3_CONST["context.bv_const(name, 8)"]
        Z3_CONST --> MAP_UPDATE["Update map"]
    end
    
    STK_MAP --> FIND_UPDATE
    GLB_MAP --> FIND_UPDATE
    LOCAL_MAP --> FIND_UPDATE
    REG_MAP --> FIND_UPDATE
```

**Sources:** [smt_convert.hpp:27-34](), [smt_convert.hpp:93-116]()

### Byte Assembly Algorithm

The `find_update()` method assembles multi-byte values by concatenating individual byte expressions in big-endian order:

1. **Iterate addresses from high to low** - Most significant byte first [smt_convert.hpp:97-99]()
2. **Lookup existing bytes** - Check if byte already has Z3 expression [smt_convert.hpp:100-103]()
3. **Create new variables** - Generate fresh Z3 constants for new bytes [smt_convert.hpp:107-111]()
4. **Concatenate result** - Use `z3::concat()` to combine bytes [smt_convert.hpp:115]()

**Sources:** [smt_convert.hpp:93-116]()

## Integration with Optimization Pipeline

The Z3 converter integrates with gooMBA's optimization engine to provide formal verification of expression equivalence. The conversion process bridges the gap between Hex-Rays microcode and Z3's SMT-LIB format.

### Verification Workflow

The `check_and_substitute` function in `optimizer.cpp` orchestrates the Z3 verification process. It takes an original instruction and a candidate simplified instruction, converts them to Z3 expressions, and then uses a Z3 solver to prove their equivalence.

```mermaid
sequenceDiagram
    participant OPT as "optimizer_t::optimize_insn()"
    participant CHECK_SUB as "check_and_substitute()"
    participant CONV as "z3_converter_t"
    participant Z3_SOLVER as "z3::solver"
    
    OPT->>CHECK_SUB: "insn, cand_insn, z3_timeout, z3_assume_timeouts_correct"
    CHECK_SUB->>CONV: "minsn_to_expr(*cand_insn)"
    CONV-->>CHECK_SUB: "lge (candidate Z3 expr)"
    CHECK_SUB->>CONV: "minsn_to_expr(*insn)"
    CONV-->>CHECK_SUB: "ie (original Z3 expr)"
    
    CHECK_SUB->>Z3_SOLVER: "s(converter.context)"
    CHECK_SUB->>Z3_SOLVER: "s.set('timeout', z3_timeout)"
    CHECK_SUB->>Z3_SOLVER: "s.add(lge != ie)"
    CHECK_SUB->>Z3_SOLVER: "s.check()"
    
    alt Result is UNSAT
        Z3_SOLVER-->>CHECK_SUB: "z3::check_result::unsat"
        CHECK_SUB->>OPT: "true (ok = true)"
    else Result is SAT
        Z3_SOLVER-->>CHECK_SUB: "z3::check_result::sat"
        CHECK_SUB->>CHECK_SUB: "Log counterexample"
        CHECK_SUB->>OPT: "false (ok = false)"
    else Result is UNKNOWN (timeout)
        Z3_SOLVER-->>CHECK_SUB: "z3::check_result::unknown"
        alt z3_assume_timeouts_correct is true
            CHECK_SUB->>CHECK_SUB: "Set comment: 'z3 proof timed out, simplification assumed correct'"
            CHECK_SUB->>OPT: "true (ok = true)"
        else z3_assume_timeouts_correct is false
            CHECK_SUB->>OPT: "false (ok = false)"
        end
    end
    OPT->>OPT: "substitute(insn, cand_insn) if ok"
```

**Sources:** [optimizer.cpp:30-111]()

### Timeout and Assumption Handling

The Z3 solver's behavior can be configured with a timeout and a flag to assume correctness on timeouts:

- **`z3_timeout`**: An integer value (in milliseconds) passed to `s.set("timeout", z3_timeout)` [optimizer.cpp:61](). If `z3_timeout` is 0, Z3 proofs are skipped entirely [optimizer.cpp:49]().
- **`z3_assume_timeouts_correct`**: A boolean flag that, if true, causes the system to assume a simplification is correct if the Z3 proof times out (`z3::check_result::unknown`) [optimizer.cpp:81](). A comment is added to the instruction to indicate this assumption [optimizer.cpp:94]().
- **`VD_MBA_SKIP_PROOFS`**: An environment variable that, if set, bypasses the Z3 proving step entirely, assuming all simplifications are correct [optimizer.cpp:19](), [optimizer.cpp:49]().

**Sources:** [optimizer.cpp:19](), [optimizer.cpp:33](), [optimizer.cpp:49](), [optimizer.cpp:61](), [optimizer.cpp:81-96]()

### Cache Management

The converter maintains a cache to avoid redundant conversions of identical operands:

- **Cache key**: `mop_t` operand structure [smt_convert.hpp:35]()
- **Cache value**: Corresponding `z3::expr` expression [smt_convert.hpp:35]()
- **Lookup strategy**: Check cache before conversion [smt_convert.hpp:121-123]()
- **Update strategy**: Store result after conversion [smt_convert.hpp:144]()

**Sources:** [smt_convert.hpp:35](), [smt_convert.hpp:121-144]()

---

# Page: SMT Conversion

# SMT Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smt_convert.cpp](smt_convert.cpp)
- [smt_convert.hpp](smt_convert.hpp)

</details>



The SMT Conversion system is responsible for translating gooMBA's internal expression representations into Z3 SMT-LIB format for formal verification. This conversion enables the plugin to leverage the Z3 theorem prover to mathematically prove the equivalence of original and optimized expressions, ensuring correctness of all transformations.

For information about Z3 integration and solver configuration, see [Z3 Integration](#5.1). For details about the broader formal verification workflow, see [Formal Verification](#5).

## Conversion Pipeline Overview

The SMT conversion process transforms IDA Pro's microcode instructions and operands into Z3 bitvector expressions that can be processed by the theorem prover. This translation preserves the semantic meaning of expressions while enabling formal analysis.

### High-Level Conversion Flow

```mermaid
flowchart TD
    minsn["minsn_t (IDA Microcode Instruction)"]
    mop["mop_t (Microcode Operand)"]
    converter["z3_converter_t"]
    z3expr["z3::expr (Z3 Bitvector Expression)"]
    
    minsn --> converter
    mop --> converter
    converter --> z3expr
    
    subgraph "Conversion Methods"
        minsn_to_expr["minsn_to_expr()"]
        mop_to_expr["mop_to_expr()"]
        lookup["lookup()"]
        find_update["find_update()"]
    end
    
    converter --> minsn_to_expr
    converter --> mop_to_expr
    converter --> lookup
    converter --> find_update
    
    subgraph "Variable Maps"
        stk_map["stk_map (Stack Variables)"]
        glb_map["glb_map (Global Variables)"]
        local_map["local_map (Local Variables)"]
        reg_map["reg_map (Registers)"]
    end
    
    find_update --> stk_map
    find_update --> glb_map
    find_update --> local_map
    find_update --> reg_map
```

Sources: [smt_convert.hpp:14-148](), [smt_convert.cpp:13-192]()

## Z3 Converter Architecture

The `z3_converter_t` class serves as the primary interface for converting microcode representations to Z3 expressions. It maintains state for variable mappings and provides conversion methods for different types of microcode elements.

### Class Structure and Components

```mermaid
classDiagram
    class z3_converter_t {
        +z3::context context
        +map~uval_t, z3::expr~ stk_map
        +map~uval_t, z3::expr~ glb_map
        +map~uval_t, z3::expr~ local_map
        +map~uval_t, z3::expr~ reg_map
        +map~mop_t, z3::expr~ cache
        -char namebuf[12]
        -int next_free_varnum
        
        +mop_to_expr(mop_t) z3::expr
        +minsn_to_expr(minsn_t) z3::expr
        +create_new_z3_var(mop_t) z3::expr
        +lookup(mop_t) z3::expr
        +find_update(uval_t, size_t, map) z3::expr
        +bool_to_bv(z3::expr, uint) z3::expr
        +bv_zext_to_len(z3::expr, uint) z3::expr
        +bv_sext_to_len(z3::expr, uint) z3::expr
        -build_new_varname() char*
    }
```

The converter maintains several key data structures:

| Component | Type | Purpose |
|-----------|------|---------|
| `context` | `z3::context` | Z3 context for creating expressions |
| `stk_map` | `std::map<uval_t, z3::expr>` | Stack variable mappings |
| `glb_map` | `std::map<uval_t, z3::expr>` | Global variable mappings |
| `local_map` | `std::map<uval_t, z3::expr>` | Local variable mappings |
| `reg_map` | `std::map<uval_t, z3::expr>` | Register mappings |
| `cache` | `std::map<mop_t, z3::expr>` | Expression cache for operands |

Sources: [smt_convert.hpp:24-38](), [smt_convert.hpp:89-147]()

## Variable Mapping System

The converter uses a byte-level mapping approach to handle overlapping variables and registers. Each variable type is mapped separately to 8-bit bitvectors, which are then concatenated to form larger expressions as needed.

### Variable Resolution Process

```mermaid
flowchart TD
    mop_lookup["mop_t operand lookup()"]
    cache_check{"operand in cache?"}
    cached_result["return cached z3::expr"]
    
    determine_type{"determine mop.t type"}
    mop_S["mop_S (Stack)"]
    mop_v["mop_v (Global)"]
    mop_l["mop_l (Local)"]
    mop_r["mop_r (Register)"]
    
    find_update_stk["find_update(op.s->off, op.size, stk_map)"]
    find_update_glb["find_update(op.g, op.size, glb_map)"]
    find_update_local["find_update(op.l->off, op.size, local_map)"]
    find_update_reg["find_update(op.r, op.size, reg_map)"]
    
    byte_lookup{"byte exists in map?"}
    existing_byte["use existing z3::expr"]
    create_new["build_new_varname()"]
    new_byte_var["context.bv_const(name, 8)"]
    update_map["map.insert({addr, new_var})"]
    
    concat_bytes["z3::concat(byte_exprs)"]
    cache_result["cache.insert({op, result})"]
    return_result["return z3::expr"]
    
    mop_lookup --> cache_check
    cache_check -->|yes| cached_result
    cache_check -->|no| determine_type
    
    determine_type --> mop_S
    determine_type --> mop_v
    determine_type --> mop_l
    determine_type --> mop_r
    
    mop_S --> find_update_stk
    mop_v --> find_update_glb
    mop_l --> find_update_local
    mop_r --> find_update_reg
    
    find_update_stk --> byte_lookup
    find_update_glb --> byte_lookup
    find_update_local --> byte_lookup
    find_update_reg --> byte_lookup
    
    byte_lookup -->|exists| existing_byte
    byte_lookup -->|new| create_new
    create_new --> new_byte_var
    new_byte_var --> update_map
    
    existing_byte --> concat_bytes
    update_map --> concat_bytes
    concat_bytes --> cache_result
    cache_result --> return_result
```

The `find_update()` method handles the byte-level variable resolution:

1. **Address Iteration**: Iterates through memory addresses from high to low byte order [smt_convert.hpp:98-99]().
2. **Map Lookup**: Checks if each byte address exists in the appropriate variable map [smt_convert.hpp:100-101]().
3. **Variable Creation**: Creates new 8-bit bitvector constants for unmapped bytes [smt_convert.hpp:106-111]().
4. **Concatenation**: Assembles individual byte expressions into the final bitvector [smt_convert.hpp:114]().

Sources: [smt_convert.hpp:89-116](), [smt_convert.hpp:119-147]()

## Expression Conversion

The conversion system handles two primary types of microcode elements: operands (`mop_t`) and instructions (`minsn_t`). Each type requires different conversion strategies based on its semantic meaning.

### Operand Conversion (`mop_to_expr`)

The `mop_to_expr()` method converts microcode operands based on their type:

| Operand Type | Conversion Strategy |
|--------------|-------------------|
| `mop_n` (Immediate) | `context.bv_val(value, size*8)` [smt_convert.cpp:27-28]() |
| `mop_d` (Instruction Result) | Recursive `minsn_to_expr(*mop.d)` [smt_convert.cpp:32]() |
| `mop_r` (Register) | Variable lookup via `lookup()` [smt_convert.cpp:38]() |
| `mop_S` (Stack Variable) | Variable lookup via `lookup()` [smt_convert.cpp:38]() |
| `mop_v` (Global Variable) | Variable lookup via `lookup()` [smt_convert.cpp:38]() |
| `mop_p` (Operand Pair) | `z3::concat(vhi, vlo)` [smt_convert.cpp:45]() |

Sources: [smt_convert.cpp:20-50]()

### Instruction Conversion (`minsn_to_expr`)

The `minsn_to_expr()` method translates microcode instructions to Z3 expressions, supporting a comprehensive set of operations:

#### Arithmetic Operations

```mermaid
graph LR
    subgraph "Arithmetic Instructions"
        m_add["m_add: mop_to_expr(insn.l) + mop_to_expr(insn.r)"]
        m_sub["m_sub: mop_to_expr(insn.l) - mop_to_expr(insn.r)"]
        m_mul["m_mul: mop_to_expr(insn.l) * mop_to_expr(insn.r)"]
        m_udiv["m_udiv: z3::udiv(mop_to_expr(insn.l), mop_to_expr(insn.r))"]
        m_sdiv["m_sdiv: mop_to_expr(insn.l) / mop_to_expr(insn.r)"]
        m_umod["m_umod: mop_to_expr(insn.l) % mop_to_expr(insn.r)"]
        m_smod["m_smod: z3::smod(mop_to_expr(insn.l), mop_to_expr(insn.r))"]
        m_neg["m_neg: -mop_to_expr(insn.l)"]
    end
```

Sources: [smt_convert.cpp:61](), [smt_convert.cpp:94-106]()

#### Bitwise Operations

```mermaid
graph LR
    subgraph "Bitwise Instructions"
        m_or["m_or: mop_to_expr(insn.l) | mop_to_expr(insn.r)"]
        m_and["m_and: mop_to_expr(insn.l) & mop_to_expr(insn.r)"]
        m_xor["m_xor: mop_to_expr(insn.l) ^ mop_to_expr(insn.r)"]
        m_bnot["m_bnot: ~mop_to_expr(insn.l)"]
        m_shl["m_shl: z3::shl(mop_to_expr(insn.l), bv_zext_to_len(mop_to_expr(insn.r), insn.l.size * 8))"]
        m_shr["m_shr: z3::lshr(mop_to_expr(insn.l), bv_zext_to_len(mop_to_expr(insn.r), insn.l.size * 8))"]
        m_sar["m_sar: z3::ashr(mop_to_expr(insn.l), bv_zext_to_len(mop_to_expr(insn.r), insn.l.size * 8))"]
    end
```

Sources: [smt_convert.cpp:69](), [smt_convert.cpp:108-125]()

#### Comparison Operations

The converter handles both signed and unsigned comparisons, converting boolean results to bitvectors using the `bool_to_bv()` utility:

| Instruction | Z3 Expression |
|-------------|---------------|
| `m_setz` | `bool_to_bv(mop_to_expr(insn.l) == mop_to_expr(insn.r), insn.d.size * 8)` [smt_convert.cpp:131]() |
| `m_setnz` | `bool_to_bv(mop_to_expr(insn.l) != mop_to_expr(insn.r), insn.d.size * 8)` [smt_convert.cpp:129]() |
| `m_setb` | `bool_to_bv(z3::ult(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:135]() |
| `m_setae` | `bool_to_bv(z3::uge(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:133]() |
| `m_setl` | `bool_to_bv(z3::slt(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:145]() |
| `m_setge` | `bool_to_bv(z3::sge(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:143]() |
| `m_seta` | `bool_to_bv(z3::ugt(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:137]() |
| `m_setbe` | `bool_to_bv(z3::ule(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:139]() |
| `m_setg` | `bool_to_bv(z3::sgt(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:141]() |
| `m_setle` | `bool_to_bv(z3::sle(mop_to_expr(insn.l), mop_to_expr(insn.r)), insn.d.size * 8)` [smt_convert.cpp:147]() |
| `m_sets` | `bool_to_bv(mop_to_expr(insn.l) < 0, insn.d.size * 8)` [smt_convert.cpp:127]() |

Sources: [smt_convert.cpp:53-192]()

## Utility Functions

The converter provides several utility functions for handling type conversions and expression manipulation:

### Boolean to Bitvector Conversion

The `bool_to_bv()` function converts Z3 boolean expressions to bitvectors using conditional expressions:

```cpp
z3::expr z3_converter_t::bool_to_bv(z3::expr boolean, uint bitsz)
{
  return z3::ite(boolean, context.bv_val(1, bitsz), context.bv_val(0, bitsz));
}
```

Sources: [smt_convert.hpp:46-49]()

### Bitvector Resizing

The system provides multiple resizing strategies:

| Function | Purpose |
|----------|---------|
| `bv_zext_to_len()` | Zero-extend bitvector to target bit size [smt_convert.hpp:52-58]() |
| `bv_sext_to_len()` | Sign-extend bitvector to target bit size [smt_convert.hpp:61-67]() |
| `bv_resize_to_len()` | Resize with configurable extension type [smt_convert.hpp:70-81]() |

These functions handle cases where operand sizes don't match, ensuring type consistency in Z3 expressions.

Sources: [smt_convert.hpp:46-87]()

## Specialized Operations

The converter handles several specialized microcode operations that require custom Z3 expression construction:

### Extension Operations

- **Zero Extension (`m_xdu`)**: `z3::zext(e, dest_bitsz - orig_bitsz)` [smt_convert.cpp:79]()
- **Sign Extension (`m_xds`)**: `z3::sext(e, dest_bitsz - orig_bitsz)` [smt_convert.cpp:81]()

### Bit Extraction

- **Low Bits (`m_low`)**: `mop_to_expr(insn.l).extract(dest_bitsz - 1, 0)` [smt_convert.cpp:86]()
- **High Bits (`m_high`)**: `mop_to_expr(insn.l).extract(src_bitsz - 1, src_bitsz - dest_bitsz)` [smt_convert.cpp:91]()

### Flag Operations

Flag operations like carry and overflow detection use specialized Z3 expressions:

- **Carry Flag (`m_cfshl`, `m_cfshr`, `m_cfadd`)**: These operations involve specific bit manipulations or comparisons to determine the carry flag. For `m_cfadd`, it's `bool_to_bv(x > mone - y, insn.d.size * 8)` [smt_convert.cpp:167-173]().
- **Overflow Flag (`m_ofadd`)**: `bool_to_bv(((x ^ r) & (y ^ r)) < 0, insn.d.size * 8)` [smt_convert.cpp:176-181]().
- **Overflow Flag (`m_seto`)**: `bool_to_bv(((x ^ r) & (y ^ r)) < 0, insn.d.size * 8)` [smt_convert.cpp:183-188]().

Sources: [smt_convert.cpp:72-191]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [equiv_class.hpp](equiv_class.hpp)
- [heuristics.hpp](heuristics.hpp)
- [mcode_emu.hpp](mcode_emu.hpp)

</details>



This document covers the various supporting systems that enable gooMBA's core functionality. These systems provide essential services like MBA detection, expression evaluation, complexity analysis, and pre-computed optimizations that work together to make the optimization engine effective and efficient.

For details on formal verification using Z3, see [Formal Verification](#5). For information about specific expression processing algorithms, see [Expression Processing](#4).

## Overview

The gooMBA plugin relies on several interconnected supporting systems that provide critical functionality beyond the core optimization algorithms. These systems handle MBA detection, expression evaluation through emulation, heuristic analysis, and access to pre-computed optimization databases.

| System | Primary Purpose | Key Components |
|--------|----------------|----------------|
| Heuristics & Analysis | MBA detection and complexity scoring | `is_mba()`, `score_complexity()`, `probably_equivalent()` |
| Microcode Emulation | Expression evaluation and testing | `mcode_emulator_t`, `mcode_val_t` |
| Oracle System | Pre-computed equivalence classes | Oracle files, equivalence class lookup |
| SMT Conversion | Z3 solver integration | SMT-LIB format conversion |

## System Architecture

**Supporting Systems Architecture**

```mermaid
graph TB
    subgraph "Input Processing"
        INSN["minsn_t<br/>Input Expression"]
        DETECT["is_mba()<br/>MBA Detection"]
    end
    
    subgraph "Heuristic Analysis"
        SCORE["score_complexity()<br/>Complexity Scoring"]
        EQUIV["probably_equivalent()<br/>Quick Equivalence Test"]
        TESTGEN["mcode_emu_rand_vals_t<br/>Test Value Generation"]
    end
    
    subgraph "Microcode Emulation"
        EMULATOR["int64_emulator_t<br/>Abstract Emulator"]
        MCVAL["mcode_val_t<br/>Emulated Values"]
        BYTEMAP["byte_val_map_t<br/>Variable Value Mapping"]
    end
    
    subgraph "Oracle System"
        ORACLE["Oracle Files<br/>.oracle format"]
        LOOKUP["equiv_class_finder_t::find_equiv_class()<br/>Equivalence Class Lookup"]
        PRECOMP["Pre-computed Results"]
    end
    
    subgraph "Verification Support"
        SMT["SMT Conversion<br/>Z3 Format"]
        FORMAL["Formal Verification<br/>External Z3"]
    end
    
    INSN --> DETECT
    DETECT --> SCORE
    DETECT --> EQUIV
    
    SCORE --> EMULATOR
    EQUIV --> TESTGEN
    TESTGEN --> EMULATOR
    EMULATOR --> MCVAL
    EMULATOR --> BYTEMAP
    
    DETECT --> LOOKUP
    LOOKUP --> ORACLE
    ORACLE --> PRECOMP
    
    EQUIV --> SMT
    SMT --> FORMAL
    
    style INSN fill:#e1f5fe
    style ORACLE fill:#e8f5e8
    style FORMAL fill:#fff3e0
```

Sources: [mcode_emu.hpp:1-339](), [heuristics.hpp:1-165](), [equiv_class.hpp:1-208]()

## Heuristics and Analysis

The heuristic analysis system provides fast approximation algorithms for MBA detection, complexity assessment, and equivalence testing that guide the optimization process. This system is crucial for quickly identifying potential MBA expressions and filtering out unlikely candidates before more expensive formal verification. For details, see [Heuristics and Analysis](#6.1).

**Heuristic Analysis Pipeline**

```mermaid
flowchart TD
    INPUT["minsn_t<br/>Input Expression"]
    
    subgraph "MBA Detection"
        DETECT["is_mba()<br/>MBA Pattern Recognition"]
        BOOLOPS["MIN_MBA_BOOL_OPS<br/>Boolean Operation Count"]
        ARITHOPS["MIN_MBA_ARITH_OPS<br/>Arithmetic Operation Count"]
    end
    
    subgraph "Equivalence Testing"
        PROBEQUIV["probably_equivalent()<br/>Heuristic Equivalence"]
        TESTCASES["NUM_TEST_CASES<br/>Test Execution Count"]
        RANDVALS["mcode_emu_rand_vals_t<br/>Random Value Generator"]
    end
    
    subgraph "Complexity Analysis"
        SCORECPLX["score_complexity()<br/>Complexity Scoring"]
        RANKING["minsn_complexity_cmptr_t<br/>Candidate Ranking"]
    end
    
    subgraph "Test Value Generation"
        SPECIAL["SPECIAL[]<br/>Special Value Constants"]
        GENRAND["gen_rand_mcode_val()<br/>Random Value Generation"]
        PROBABILITY["SPECIAL_PROBABILITY<br/>Special Value Selection"]
    end
    
    INPUT --> DETECT
    DETECT --> BOOLOPS
    DETECT --> ARITHOPS
    
    INPUT --> PROBEQUIV
    PROBEQUIV --> TESTCASES
    PROBEQUIV --> RANDVALS
    
    INPUT --> SCORECPLX
    SCORECPLX --> RANKING
    
    RANDVALS --> SPECIAL
    RANDVALS --> GENRAND
    RANDVALS --> PROBABILITY
    
    style INPUT fill:#e1f5fe
    style DETECT fill:#fff3e0
    style PROBEQUIV fill:#e8f5e8
    style SCORECPLX fill:#f3e5f5
```

Sources: [heuristics.hpp:12-165]()

### Key Heuristic Constants

The system uses several tuned constants for analysis:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MIN_MBA_BOOL_OPS` | 1 | Minimum boolean operations for MBA classification [heuristics.hpp:19]() |
| `MIN_MBA_ARITH_OPS` | 1 | Minimum arithmetic operations for MBA classification [heuristics.hpp:20]() |
| `NUM_TEST_CASES` | 256 | Number of test cases for equivalence testing [heuristics.hpp:23]() |
| `SPECIAL_PROBABILITY` | 0.2 | Probability of using special values in testing [heuristics.hpp:15]() |

The `SPECIAL` array [heuristics.hpp:12]() contains commonly used values `{0, 1, 0xffffffffffffffff}` that are more likely to expose differences between non-equivalent expressions.

## Microcode Emulation

The microcode emulation system provides a framework for evaluating expressions with concrete values during optimization. This is essential for testing equivalence candidates and validating transformations. The `int64_emulator_t` class [equiv_class.hpp:61]() serves as the base for emulators, allowing for the evaluation of `minsn_t` objects. For details, see [Microcode Emulation](#6.2).

**Microcode Emulation Components**

```mermaid
graph TB
    subgraph "Value Representation"
        MCVAL["mcode_val_t<br/>Typed Values"]
        TRUNC["trunc()<br/>Value Truncation"]
        SEXT["sext()<br/>Sign Extension"]
        ZEXT["zext()<br/>Zero Extension"]
    end
    
    subgraph "Emulator Interface"
        BASE["int64_emulator_t<br/>Abstract Base Class"]
        GETMOPVAL["get_mop_value()<br/>Operand Evaluation"]
        MINSNVAL["minsn_value()<br/>Instruction Evaluation"]
    end
    
    subgraph "Operations Support"
        ARITH["Arithmetic Ops<br/>+, -, *, /, %"]
        LOGIC["Logical Ops<br/>&, |, ^, ~"]
        SHIFT["Shift Ops<br/><<, >>, sar"]
        COMPARE["Compare Ops<br/>==, <, >, <=, >="]
    end
    
    subgraph "Concrete Implementation"
        RANDEMU["mcode_emu_rand_vals_t<br/>Random Value Emulator"]
        HELPEREMU["equiv_class_finder_t::helper_emu_t<br/>Testcase-based Emulator"]
        BYTEMAP["byte_val_map_t<br/>Variable Storage"]
        CACHE["cache<br/>Memoization"]
    end
    
    BASE --> GETMOPVAL
    BASE --> MINSNVAL
    
    GETMOPVAL --> MCVAL
    MINSNVAL --> MCVAL
    
    MCVAL --> TRUNC
    MCVAL --> SEXT
    MCVAL --> ZEXT
    
    MCVAL --> ARITH
    MCVAL --> LOGIC
    MCVAL --> SHIFT
    MCVAL --> COMPARE
    
    RANDEMU --> BASE
    RANDEMU --> BYTEMAP
    BYTEMAP --> CACHE
    
    HELPEREMU --> BASE
    
    style BASE fill:#e1f5fe
    style MCVAL fill:#fff3e0
    style RANDEMU fill:#e8f5e8
    style HELPEREMU fill:#e8f5e8
```

Sources: [mcode_emu.hpp:22-339](), [equiv_class.hpp:61-81](), [heuristics.hpp:116-130]()

The `mcode_val_t` class [mcode_emu.hpp:22-227]() encapsulates values during emulation with proper size tracking and type-safe operations. It supports all standard arithmetic, logical, and comparison operations while maintaining size constraints.

The abstract `int64_emulator_t` class [equiv_class.hpp:61]() defines the interface for expression evaluation. Concrete implementations like `mcode_emu_rand_vals_t` [heuristics.hpp:116-130]() and `equiv_class_finder_t::helper_emu_t` [equiv_class.hpp:61-81]() provide variable value resolution. `mcode_emu_rand_vals_t` uses the `byte_val_map_t` system [heuristics.hpp:33-111]() to assign consistent random values to variables, while `helper_emu_t` uses pre-generated `testcase_t` values [equiv_class.hpp:58]().

## Oracle System

The Oracle System provides a mechanism for storing and retrieving pre-computed equivalence classes of `minsn_t` expressions. This system significantly speeds up the optimization process by allowing gooMBA to quickly look up known simplifications without re-computing them. For details, see [Oracle System](#6.3).

The core component is `equiv_class_finder_t` [equiv_class.hpp:56-163](), which manages `equiv_class_map_t` [equiv_class.hpp:24]() to store `minsn_set_t` [equiv_class.hpp:18()] (sets of equivalent `minsn_t` pointers) indexed by `func_fingerprint_t` [equiv_class.hpp:23](). Fingerprints are computed using `compute_fingerprint` [equiv_class.hpp:96-108]() based on the output behavior of an instruction across a set of `testcase_t` values [equiv_class.hpp:21]().

Oracle files are indexed by `equiv_class_idx_t` [equiv_class.hpp:178-207()], which contains `equiv_class_idx_entry_t` [equiv_class.hpp:166-176()] entries mapping fingerprints to offsets within the oracle file where the serialized `minsn_t` objects are stored.

**Oracle System Components**

```mermaid
graph TD
    subgraph "Equivalence Class Management"
        ECFINDER["equiv_class_finder_t<br/>Manages Equivalence Classes"]
        ECMAP["equiv_class_map_t<br/>Fingerprint to minsn_set_t"]
        MINSNSET["minsn_set_t<br/>Set of Equivalent minsn_t*"]
        FINGERPRINT["func_fingerprint_t<br/>Expression Fingerprint"]
    end

    subgraph "Fingerprint Computation"
        COMPFINGER["compute_fingerprint()<br/>Calculates Fingerprint"]
        OUTPUTBEHAVIOR["output_behavior_t<br/>Emulated Outputs"]
        TESTCASES["testcase_t<br/>Input Test Cases"]
        HELPEREMU["equiv_class_finder_t::helper_emu_t<br/>Testcase Emulator"]
        VARMAP["var_mapping_t<br/>Variable to Input Index"]
    end

    subgraph "Oracle File Indexing"
        ECIDX["equiv_class_idx_t<br/>Oracle File Index"]
        ECIDXENTRY["equiv_class_idx_entry_t<br/>Fingerprint & Offset"]
    end

    ECFINDER --> ECMAP
    ECMAP --> MINSNSET
    ECMAP --> FINGERPRINT

    ECFINDER --> COMPFINGER
    COMPFINGER --> OUTPUTBEHAVIOR
    COMPFINGER --> TESTCASES
    COMPFINGER --> HELPEREMU
    HELPEREMU --> VARMAP

    ECFINDER --> ECIDX
    ECIDX --> ECIDXENTRY

    style ECFINDER fill:#e1f5fe
    style FINGERPRINT fill:#fff3e0
    style ECIDX fill:#e8f5e8
```

Sources: [equiv_class.hpp:18-24](), [equiv_class.hpp:30-42](), [equiv_class.hpp:56-163](), [equiv_class.hpp:166-176](), [equiv_class.hpp:178-207]()

## Component Interaction Flow

The supporting systems work together in a coordinated flow during optimization:

**Supporting System Interaction Flow**

```mermaid
sequenceDiagram
    participant OPT as "Optimizer"
    participant HEUR as "Heuristics"
    participant EMU as "Emulator"
    participant ORACLE as "Oracle"
    participant SMT as "SMT Converter"
    
    OPT->>HEUR: is_mba(insn)
    HEUR-->>OPT: MBA classification
    
    alt MBA Expression Detected
        OPT->>ORACLE: find_candidates(insn)
        ORACLE->>ORACLE: compute_fingerprint(insn)
        ORACLE->>ORACLE: find_equiv_class(fingerprint)
        ORACLE-->>OPT: Candidate minsns (from oracle)
        
        loop For each candidate
            OPT->>HEUR: score_complexity(candidate)
            HEUR-->>OPT: Complexity score
        end
        
        OPT->>OPT: Sort by complexity
        
        loop For each candidate (best first)
            OPT->>HEUR: probably_equivalent(original, candidate)
            HEUR->>EMU: mcode_emu_rand_vals_t.minsn_value()
            EMU-->>HEUR: Test results
            HEUR-->>OPT: Equivalence probability
            
            alt Likely Equivalent
                OPT->>SMT: Convert for formal verification
                SMT-->>OPT: Z3 proof result
                
                alt Formally Verified
                    OPT->>OPT: Apply substitution
                else Verification Failed
                    OPT->>OPT: Try next candidate
                end
            else Likely Different
                OPT->>OPT: Skip candidate
            end
        end
    else Not MBA
        OPT->>OPT: Skip optimization
    end
```

Sources: [heuristics.hpp:133-141](), [mcode_emu.hpp:230-339](), [equiv_class.hpp:96-108](), [equiv_class.hpp:150-156](), [equiv_class.hpp:160-163]()

This coordinated approach ensures that expensive formal verification is only performed on candidates that pass both heuristic MBA detection and probabilistic equivalence testing, significantly improving optimization performance while maintaining correctness guarantees.

---

# Page: Heuristics and Analysis

# Heuristics and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [heuristics.cpp](heuristics.cpp)
- [heuristics.hpp](heuristics.hpp)

</details>



This document covers the heuristic algorithms and analysis systems that support gooMBA's core optimization functionality. These systems provide fast, probabilistic checks for MBA detection, expression complexity scoring, and equivalence testing that guide the optimization process before formal verification is applied.

For information about formal verification using Z3, see [Formal Verification](#5). For details about the main optimization engine that uses these heuristics, see [Optimization Engine](#3.2).

## Overview

The heuristics system provides several key capabilities:

- **MBA Detection**: Identifying which microcode instructions are likely Mixed Boolean-Arithmetic expressions
- **Complexity Scoring**: Ranking candidate expressions by their computational complexity
- **Equivalence Testing**: Fast probabilistic checks for expression equivalence using random test cases
- **Random Value Generation**: Creating test inputs for heuristic evaluation
- **Microcode Emulation**: Executing expressions with random variable assignments for testing

## MBA Detection System

### Detection Algorithm

The `is_mba` function implements a heuristic classifier that identifies potential MBA expressions by analyzing the mix of boolean and arithmetic operations within a microcode instruction.

```mermaid
flowchart TD
    A["minsn_t input"] --> B["mba_opc_counter_t visitor"]
    B --> C["Count Boolean Operations"]
    B --> D["Count Arithmetic Operations"] 
    C --> E["bool_cnt >= MIN_MBA_BOOL_OPS"]
    D --> F["arith_cnt >= MIN_MBA_ARITH_OPS"]
    E --> G{"Both thresholds met?"}
    F --> G
    G -->|Yes| H["Return true - MBA detected"]
    G -->|No| I["Return false - Not MBA"]
    
    J["Pre-checks"] --> A
    J --> K["Exclude xdsu operations"]
    J --> L["Exclude jump conditionals"] 
    J --> M["Exclude >64-bit operations"]
```

Sources: [heuristics.cpp:52-99]()

### Operation Classification

The MBA detector classifies microcode operations into two categories:

| Category | Operations | Purpose |
|----------|------------|---------|
| **Arithmetic** | `m_neg`, `m_add`, `m_sub`, `m_mul`, `m_udiv`, `m_sdiv`, `m_umod`, `m_smod`, `m_shl`, `m_shr` | Mathematical computations |
| **Boolean** | `m_bnot`, `m_or`, `m_and`, `m_xor`, `m_sar` | Bitwise logical operations |

Sources: [heuristics.cpp:62-80]()

### Detection Thresholds

```mermaid
graph LR
    A["MIN_MBA_BOOL_OPS = 1"] --> C["MBA Classification"]
    B["MIN_MBA_ARITH_OPS = 1"] --> C
    C --> D["Expression must contain at least one operation of each type"]
```

Sources: [heuristics.hpp:18-19]()

## Complexity Analysis

### Complexity Scoring Algorithm

The `score_complexity` function provides a simple metric for ranking candidate expressions by counting the total number of microcode instructions.

```mermaid
flowchart TD
    A["minsn_t input"] --> B["complexity_counter_t visitor"]
    B --> C["for_all_insns traversal"]
    C --> D["Count each minsn_t node"]
    D --> E["Return total count"]
    
    F["minsn_complexity_cmptr_t"] --> G["Comparison operator"]
    G --> H["Sort candidates by complexity"]
    E --> H
```

Sources: [heuristics.cpp:137-151](), [heuristics.hpp:143-151]()

### Complexity-Based Ranking

The system uses `minsn_complexity_cmptr_t` to maintain candidates in order of increasing complexity, ensuring simpler expressions are tried first during optimization.

Sources: [heuristics.hpp:143-151]()

## Equivalence Testing Framework

### Probabilistic Equivalence Checking

The `probably_equivalent` functions provide fast heuristic checks before expensive formal verification:

```mermaid
flowchart TD
    A["Original Expression"] --> C["Random Test Loop"]
    B["Candidate Expression"] --> C
    C --> D["Generate random inputs"]
    D --> E["Evaluate both expressions"]
    E --> F{"Results match?"}
    F -->|No| G["Return false - Not equivalent"]
    F -->|Yes| H{"More test cases?"}
    H -->|Yes| D
    H -->|No| I["Return true - Probably equivalent"]
    
    J["NUM_TEST_CASES = 256"] --> C
```

Sources: [heuristics.cpp:103-133](), [heuristics.hpp:22]()

### Test Case Generation

The equivalence testing uses `mcode_emu_rand_vals_t` to generate consistent random variable assignments across multiple evaluations.

Sources: [heuristics.cpp:103-133]()

## Random Value Generation System

### Value Generation Strategy

The random value generation system balances uniform distribution with edge case coverage:

```mermaid
graph TD
    A["gen_rand_mcode_val"] --> B{"rand() > SPECIAL_PROBABILITY?"}
    B -->|Yes| C["Uniform Random Distribution"]
    B -->|No| D["Special Case Selection"]
    
    C --> E["rand64() for full range"]
    D --> F["SPECIAL array: {0, 1, 0xffffffffffffffff}"]
    
    G["gen_rand_byte"] --> H{"Similar probability check"}
    H --> I["Uniform 0-255"]
    H --> J["SPECIAL8 array: {0, 1, 0xff}"]
```

Sources: [heuristics.cpp:21-48](), [heuristics.hpp:12-15]()

### Special Value Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `SPECIAL_PROBABILITY` | 0.2 | 20% chance of selecting edge cases |
| `SPECIAL` | `{0, 1, 0xffffffffffffffff}` | Critical 64-bit edge values |
| `SPECIAL8` | `{0, 1, 0xff}` | Critical 8-bit edge values |

Sources: [heuristics.hpp:12-15]()

## Microcode Emulation Framework

### Random Value Emulator

The `mcode_emu_rand_vals_t` class extends `int64_emulator_t` to provide consistent random variable assignments:

```mermaid
classDiagram
    class int64_emulator_t {
        +minsn_value()
    }
    
    class mcode_emu_rand_vals_t {
        +byte_val_map_t var_vals
        +get_mop_value() intval64_t
    }
    
    class byte_val_map_t {
        +stk_map: map~uval_t, uint8~
        +glb_map: map~uval_t, uint8~
        +local_map: map~uval_t, uint8~
        +reg_map: map~uval_t, uint8~
        +cache: map~mop_t, intval64_t~
        +lookup() intval64_t
        +find_update() intval64_t
    }
    
    int64_emulator_t <|-- mcode_emu_rand_vals_t
    mcode_emu_rand_vals_t --> byte_val_map_t
```

Sources: [heuristics.hpp:116-130]()

### Memory Operation Handling

The `byte_val_map_t` system handles overlapping memory operations by maintaining byte-level mappings for different memory types:

```mermaid
flowchart TD
    A["Memory Operation mop_t"] --> B{"Operation Type"}
    B -->|mop_S| C["Stack Variable stk_map"]
    B -->|mop_v| D["Global Variable glb_map"]
    B -->|mop_l| E["Local Variable local_map"] 
    B -->|mop_r| F["Register reg_map"]
    
    C --> G["find_update with offset"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Byte-level assembly"]
    H --> I["Cache result"]
    I --> J["Return intval64_t"]
```

Sources: [heuristics.hpp:33-111]()

### Input Variable Discovery

The `get_input_mops` function identifies all input variables used by an expression:

```mermaid
flowchart LR
    A["minsn_t expression"] --> B["default_zero_mcode_emu_t"]
    B --> C["minsn_value execution"]
    C --> D["Extract assigned_vals"]
    D --> E["Sort mop variables"]
    E --> F["Return mopvec_t"]
```

Sources: [heuristics.hpp:153-165]()

---

# Page: Microcode Emulation

# Microcode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcode_emu.hpp](mcode_emu.hpp)

</details>



## Purpose and Scope

The microcode emulation framework provides a computational engine for evaluating Hex-Rays microcode instructions within the gooMBA plugin. This system enables concrete execution of mathematical expressions by simulating the behavior of microcode operations on specific input values. The emulator is primarily used for testing expression equivalence during MBA optimization, allowing the plugin to verify that simplified expressions produce identical results to their original counterparts.

For information about formal verification using Z3, see [Formal Verification](#5). For details about the core optimization algorithms, see [Optimization Engine](#3.2).

## Core Architecture

The microcode emulation system consists of two primary components: a value representation system and an abstract emulator base class that can be extended for specific use cases.

### Class Structure

```mermaid
classDiagram
    class mcode_val_t {
        +uint64 val
        +int size
        +mcode_val_t(uint64 v, int s)
        +int64 signed_val()
        +mcode_val_t sext(int target_sz)
        +mcode_val_t zext(int target_sz)
        +mcode_val_t low(int target_sz)
        +mcode_val_t high(int target_sz)
        +operator+()
        +operator-()
        +operator*()
        +operator/()
        +sdiv()
        +operator%()
        +smod()
        +operator<<()
        +operator>>()
        +sar()
        +operator|()
        +operator&()
        +operator^()
        +operator~()
        +operator!()
    }
    
    class mcode_emulator_t {
        <<abstract>>
        +virtual ~mcode_emulator_t()
        +virtual mcode_val_t get_var_val(mop_t&)* 
        +mcode_val_t mop_value(mop_t&)
        +mcode_val_t minsn_value(minsn_t&)
    }
    
    mcode_emulator_t --> mcode_val_t : uses
```

Sources: [mcode_emu.hpp:22-218]()

## Value Representation

The `mcode_val_t` structure serves as the fundamental data type for the emulation system, encapsulating both the numeric value and its size information.

### Value Properties

| Property | Type | Purpose |
|----------|------|---------|
| `val` | `uint64` | Raw unsigned integer value |
| `size` | `int` | Size in bytes (1, 2, 4, or 8) |

### Value Operations

The emulator supports comprehensive arithmetic, bitwise, and comparison operations with proper size handling:

```mermaid
graph TD
    subgraph "Arithmetic Operations"
        ADD["operator+"]
        SUB["operator-"]
        MUL["operator*"]
        UDIV["operator/"]
        SDIV["sdiv()"]
        UMOD["operator%"]
        SMOD["smod()"]
    end
    
    subgraph "Bitwise Operations"
        OR["operator|"]
        AND["operator&"]
        XOR["operator^"]
        SHL["operator<<"]
        SHR["operator>>"]
        SAR["sar()"]
    end
    
    subgraph "Size Operations"
        SEXT["sext()"]
        ZEXT["zext()"]
        LOW["low()"]
        HIGH["high()"]
    end
    
    subgraph "mcode_val_t"
        VAL["val: uint64"]
        SIZE["size: int"]
    end
    
    VAL --> ADD
    VAL --> OR
    VAL --> SEXT
    SIZE --> ADD
    SIZE --> OR
    SIZE --> SEXT
```

Sources: [mcode_emu.hpp:91-218]()

## Instruction Emulation

The `mcode_emulator_t` class provides a framework for evaluating complete microcode instructions through the `minsn_value()` method.

### Supported Instruction Types

The emulator handles the following categories of microcode operations:

| Category | Instructions | Description |
|----------|-------------|-------------|
| Data Movement | `m_ldc`, `m_mov` | Load constant, move operations |
| Unary Operations | `m_neg`, `m_lnot`, `m_bnot` | Negation, logical not, bitwise not |
| Size Conversion | `m_xds`, `m_xdu`, `m_low`, `m_high` | Sign/zero extend, extract parts |
| Arithmetic | `m_add`, `m_sub`, `m_mul`, `m_udiv`, `m_sdiv`, `m_umod`, `m_smod` | Basic arithmetic operations |
| Bitwise | `m_or`, `m_and`, `m_xor`, `m_shl`, `m_shr`, `m_sar` | Bitwise and shift operations |
| Comparisons | `m_sets`, `m_setnz`, `m_setz`, `m_setae`, `m_setb`, `m_seta`, `m_setbe`, `m_setg`, `m_setge`, `m_setl`, `m_setle` | Condition code generation |

### Emulation Flow

```mermaid
flowchart TD
    INSN["minsn_t instruction"] --> MINSN_VALUE["minsn_value()"]
    MINSN_VALUE --> OPCODE_CHECK{"Check opcode"}
    
    OPCODE_CHECK --> UNARY["Unary Operations"]
    OPCODE_CHECK --> BINARY["Binary Operations"]
    OPCODE_CHECK --> MOVE["Move Operations"]
    OPCODE_CHECK --> COMPARE["Comparison Operations"]
    
    UNARY --> MOP_VALUE_L["mop_value(insn.l)"]
    BINARY --> MOP_VALUE_L
    BINARY --> MOP_VALUE_R["mop_value(insn.r)"]
    MOVE --> MOP_VALUE_L
    COMPARE --> MOP_VALUE_L
    COMPARE --> MOP_VALUE_R
    
    MOP_VALUE_L --> MOP_TYPE{"mop.t type"}
    MOP_VALUE_R --> MOP_TYPE
    
    MOP_TYPE --> MOP_N["mop_n: number"]
    MOP_TYPE --> MOP_D["mop_d: instruction"]
    MOP_TYPE --> MOP_VAR["mop_r/S/v/l: variable"]
    
    MOP_N --> RESULT["mcode_val_t result"]
    MOP_D --> RECURSIVE["Recursive minsn_value()"]
    MOP_VAR --> GET_VAR["get_var_val()"]
    
    RECURSIVE --> RESULT
    GET_VAR --> RESULT
```

Sources: [mcode_emu.hpp:239-257]()

## Variable Resolution

The emulator uses an abstract interface for variable resolution through the pure virtual `get_var_val()` method. Concrete implementations must provide variable value lookup for:

- **Registers** (`mop_r`): Processor registers
- **Stack Variables** (`mop_S`): Local stack-based variables  
- **Global Variables** (`mop_v`): Global memory locations
- **Local Variables** (`mop_l`): Function-local variables

### Implementation Pattern

```mermaid
sequenceDiagram
    participant Client
    participant mcode_emulator_t
    participant ConcreteEmulator
    participant mcode_val_t
    
    Client->>mcode_emulator_t: minsn_value(instruction)
    mcode_emulator_t->>mcode_emulator_t: analyze opcode
    mcode_emulator_t->>mcode_emulator_t: mop_value(operand)
    mcode_emulator_t->>ConcreteEmulator: get_var_val(mop)
    ConcreteEmulator-->>mcode_emulator_t: mcode_val_t
    mcode_emulator_t->>mcode_val_t: perform operation
    mcode_val_t-->>mcode_emulator_t: result
    mcode_emulator_t-->>Client: final mcode_val_t
```

Sources: [mcode_emu.hpp:235-257]()

## Error Handling

The emulator implements robust error handling for common edge cases:

### Division by Zero Protection

The system detects and reports division by zero for both unsigned and signed division operations:

```cpp
if ( o.val == 0 )
  throw "division by zero occurred when emulating instruction";
```

### Unsupported Operations

- **Floating Point**: The emulator explicitly rejects floating-point instructions
- **Large Operands**: Operations on operands larger than 8 bytes are rejected
- **Unknown Opcodes**: Unrecognized instruction opcodes trigger error messages

### Size Validation

All operations include size compatibility checks to ensure operands have matching dimensions where required.

Sources: [mcode_emu.hpp:115-117](), [mcode_emu.hpp:124-125]()

## Integration with MBA Optimization

The microcode emulator serves as a critical component in the MBA deobfuscation pipeline, providing concrete evaluation capabilities for expression equivalence testing. While the primary verification mechanism uses Z3 formal verification, the emulator offers a complementary approach for validation and testing.

### Usage in Equivalence Testing

The emulator enables concrete testing by evaluating both original and candidate simplified expressions with identical input values, allowing direct comparison of computational results to verify semantic equivalence.

Sources: [mcode_emu.hpp:1-8]()

---

# Page: Oracle System

# Oracle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [file.cpp](file.cpp)
- [generate_oracle.bat](generate_oracle.bat)
- [generate_oracle.sh](generate_oracle.sh)
- [msynth_parser.cpp](msynth_parser.cpp)

</details>



## Purpose and Scope

The Oracle System provides pre-computed equivalence classes for Mixed Boolean-Arithmetic (MBA) expressions, enabling fast lookup of equivalent expressions during optimization without requiring runtime computation. This system generates binary oracle files containing fingerprints and serialized expressions grouped by semantic equivalence.

For information about how oracle files are used during optimization, see [Equivalence Classes](#4.4). For details on the formal verification process that validates these equivalences, see [Formal Verification](#5).

## Oracle Generation Process

The oracle generation process consists of two main phases: minsns file creation and oracle file generation. This process is automated through platform-specific scripts that orchestrate IDA Pro execution with specific environment variables.

### Generation Pipeline

```mermaid
flowchart TD
    INPUT["Input Expression File<br/>(e.g., all_combined.txt)"] --> PHASE1["Phase 1: minsns Generation"]
    
    PHASE1 --> ENV1["Set VD_MSYNTH_PATH<br/>environment variable"]
    ENV1 --> IDA1["Execute IDA Pro with<br/>tests/idb/mba_challenge.i64"]
    IDA1 --> PARSE["create_minsns_file()<br/>Parse expressions and filter linear"]
    PARSE --> MINSNS["Generate .b file<br/>(serialized minsns)"]
    
    MINSNS --> PHASE2["Phase 2: Oracle Generation"]
    PHASE2 --> ENV2["Set VD_MBA_MINSNS_PATH<br/>environment variable"]
    ENV2 --> IDA2["Execute IDA Pro again<br/>same test database"]
    IDA2 --> ORACLE_GEN["create_oracle_file()<br/>Group by fingerprints"]
    ORACLE_GEN --> RESULT["Oracle File<br/>(.oracle extension)"]
    
    subgraph "Scripts"
        BAT["generate_oracle.bat<br/>(Windows)"]
        SH["generate_oracle.sh<br/>(Linux/macOS)"]
    end
    
    BAT -.-> PHASE1
    SH -.-> PHASE1
```

Sources: [generate_oracle.bat:1-25](), [generate_oracle.sh:1-13](), [file.cpp:57-99](), [file.cpp:147-238]()

### Expression Filtering

The minsns generation phase filters out linear expressions to focus on complex MBA patterns that benefit from oracle lookup. The `is_linear()` function recursively analyzes expression trees to identify linear combinations.

```mermaid
flowchart TD
    EXPR["Input Expression<br/>minsn_t"] --> LINEAR_CHECK["is_linear()<br/>Recursive Analysis"]
    
    LINEAR_CHECK --> CONST["m_ldc<br/>(Constants)"]
    LINEAR_CHECK --> VAR["m_mov<br/>(Variables)"]
    LINEAR_CHECK --> ADD["m_add/m_sub<br/>(Addition/Subtraction)"]
    LINEAR_CHECK --> MUL["m_mul<br/>(Multiplication)"]
    
    CONST --> LINEAR_YES["Linear: Skip"]
    VAR --> LINEAR_CHECK2["Check if mop_l"]
    ADD --> RECURSE1["Recursive check<br/>on operands"]
    MUL --> CONST_CHECK["One operand<br/>must be constant"]
    
    LINEAR_CHECK2 --> LINEAR_YES
    RECURSE1 --> LINEAR_YES
    CONST_CHECK --> LINEAR_YES
    
    LINEAR_CHECK --> NONLINEAR["Non-linear: Include"]
    NONLINEAR --> SERIALIZE["serialize()<br/>Convert to bytevec_t"]
    SERIALIZE --> WRITE["Write to minsns file<br/>with size prefix"]
```

Sources: [file.cpp:34-54](), [file.cpp:82-96]()

### `create_minsns_file` Function

The `create_minsns_file` function reads expressions from an input file (e.g., `all_combined.txt`), parses them into `minsn_t` objects, filters out linear expressions using `is_linear()`, serializes the non-linear expressions, and writes them to an output file with a size prefix. The input expressions are parsed using `msynth_expr_parser_t` which handles various expression formats like `ExprInt`, `ExprId`, `ExprOp`, and `ExprSlice`.
The `default_vars` are created as abstract `mop_l` placeholders for minsn templates.

```mermaid
graph TD
    A[create_minsns_file(msynth_in, minsns_out)] --> B{Read line from msynth_in};
    B -- Line available --> C[Increment n_proc];
    C --> D{Is line empty or linear?};
    D -- Yes (empty or linear) --> B;
    D -- No (non-linear) --> E[Create default_vars (mop_l placeholders)];
    E --> F[msynth_expr_parser_t mep(line, default_vars)];
    F --> G[minsn_t* insn = mep.parse_next_expr()];
    G --> H{is_linear(insn)?};
    H -- Yes --> I[Delete insn];
    H -- No --> J[Serialize insn to bytevec_t bv];
    J --> K[Write bv size (uint32) to minsns_out];
    K --> L[Write bv data to minsns_out];
    L --> I;
    I --> B;
    B -- No more lines --> M[Report final stats];
```

Sources: [file.cpp:57-99](), [msynth_parser.cpp:15-128]()

### `create_oracle_file` Function

The `create_oracle_file` function reads serialized `minsn_t` objects from the `.b` file, computes their fingerprints using `equiv_class_finder_t`, and groups them into equivalence classes. These equivalence classes are stored in a `std::map` where the key is the `func_fingerprint_t` and the value is a `bvset_t` (a set of `bytevec_t` sorted by length). Finally, it writes the format version, test cases, and the oracle data (index and expression groups) to the output `.oracle` file.

```mermaid
graph TD
    A[create_oracle_file(minsns_in, oracle_out)] --> B{Read minsn_sz from minsns_in};
    B -- EOF --> C[Report final stats];
    B -- Data available --> D[Read minsn data into bytevec_t buf];
    D --> E[func_fingerprint_t fp = ecf.compute_fingerprint_from_serialization(buf)];
    E --> F{Is fp in oracle map?};
    F -- No --> G[Insert new entry {fp, empty bvset_t} into oracle];
    F -- Yes --> H[Insert buf into oracle[fp].bvset_t];
    H --> B;
    C --> I[Write format version to oracle_out];
    I --> J[Write ecf.testcases to oracle_out];
    J --> K[Write oracle map index to oracle_out];
    K --> L[Write oracle map data (bvsets) to oracle_out];
    L --> M[Return true];
```

Sources: [file.cpp:147-238]()

## Oracle File Format

Oracle files use a binary format optimized for fast lookup during runtime. The format includes version information, test cases, an index structure, and serialized expression data.

### File Structure

```mermaid
graph TD
    subgraph "Oracle File Structure"
        HEADER["Format Version<br/>uint32"]
        TESTCASES["Test Cases<br/>n_tcs * CANDIDATE_EXPR_NUMINPUTS * uint64"]
        INDEX["Index Section<br/>fingerprint + offset pairs"]
        DATA["Expression Data<br/>grouped by fingerprint"]
    end
    
    subgraph "Index Entry"
        FP["func_fingerprint_t<br/>(uint64)"]
        OFFSET["Data Offset<br/>(qoff64_t)"]
    end
    
    subgraph "Expression Group"
        COUNT["Expression Count<br/>(uint32)"]
        EXPR1["Serialized Expression 1<br/>size + bytevec_t"]
        EXPR2["Serialized Expression 2<br/>size + bytevec_t"]
        EXPRN["..."]
    end
    
    HEADER --> TESTCASES
    TESTCASES --> INDEX
    INDEX --> FP
    INDEX --> OFFSET
    INDEX --> DATA
    
    DATA --> COUNT
    COUNT --> EXPR1
    EXPR1 --> EXPR2
    EXPR2 --> EXPRN
```

Sources: [file.cpp:185-238]()

### Binary Serialization Functions

The oracle system includes specialized functions for efficient binary serialization with size prefixes and ordering based on expression complexity.

| Function | Purpose | Data Type |
|----------|---------|-----------|
| `write_bv_to_disk()` | Write bytevec with size prefix | `uint32 + bytevec_t` |
| `write_bvset_to_disk()` | Write ordered expression set | `uint32 + multiple bytevec_t` |
| `bv_len_cmptr_t` | Sort expressions by complexity | `std::set comparator` |
| `bvset_sz_on_disk()` | Calculate disk space requirements | `size_t` |

Sources: [file.cpp:103-144]()

## Fingerprint-Based Equivalence Grouping

The oracle generation process uses the `equiv_class_finder_t` class to compute fingerprints for expressions and group semantically equivalent expressions together.

```mermaid
graph LR
    subgraph "Input Processing"
        MINSNS["Serialized minsns<br/>from .b file"]
        DESERIAL["Deserialize<br/>bytevec_t"]
    end
    
    subgraph "Fingerprint Computation"
        ECF["equiv_class_finder_t"]
        COMPUTE["compute_fingerprint_<br/>from_serialization()"]
        FP["func_fingerprint_t<br/>(uint64 hash)"]
    end
    
    subgraph "Oracle Building"
        MAP["std::map<func_fingerprint_t,<br/>bvset_t>"]
        BVSET["std::set<bytevec_t,<br/>bv_len_cmptr_t>"]
        SORT["Sorted by<br/>expression complexity"]
    end
    
    MINSNS --> DESERIAL
    DESERIAL --> ECF
    ECF --> COMPUTE
    COMPUTE --> FP
    FP --> MAP
    MAP --> BVSET
    BVSET --> SORT
```

Sources: [file.cpp:152-182]()

## Integration with Test Cases

Oracle files include test cases from the `equiv_class_finder_t` that are used for runtime verification of expression equivalence. These test cases provide concrete input values for validating semantic equivalence.

```mermaid
flowchart TD
    subgraph "Test Case Generation"
        ECF_TC["ecf.testcases<br/>vector<testcase_t>"]
        TC_SIZE["n_tcs = testcases.size()"]
        TC_WRITE["Write test cases<br/>to oracle file"]
    end
    
    subgraph "Test Case Structure"
        TESTCASE["testcase_t<br/>(array of uint64)"]
        INPUT1["Input 0<br/>(uint64)"]
        INPUT2["Input 1<br/>(uint64)"]
        INPUTN["Input N<br/>(uint64)"]
    end
    
    ECF_TC --> TC_SIZE
    TC_SIZE --> TC_WRITE
    TC_WRITE --> TESTCASE
    TESTCASE --> INPUT1
    TESTCASE --> INPUT2
    TESTCASE --> INPUTN
```

Sources: [file.cpp:192-198]()

## Runtime Oracle Loading

During plugin execution, oracle files are loaded by the equivalence class system to provide fast lookup of pre-computed equivalent expressions, avoiding the need for expensive runtime computation of equivalence classes.

```mermaid
sequenceDiagram
    participant OPT as "optimizer.cpp"
    participant ECF as "equiv_class_finder_t"
    participant ORACLE as "Oracle File"
    participant INDEX as "Index Structure"
    participant DATA as "Expression Data"
    
    OPT->>ECF: init_oracle()
    ECF->>ORACLE: Open .oracle file
    ORACLE->>ECF: Read format version
    ORACLE->>ECF: Read test cases
    ORACLE->>ECF: Read index structure
    ECF->>INDEX: Build in-memory index
    
    Note over OPT,DATA: Runtime lookup process
    OPT->>ECF: find_equivalent_expressions(expr)
    ECF->>ECF: compute_fingerprint(expr)
    ECF->>INDEX: lookup fingerprint
    INDEX->>DATA: seek to offset
    DATA->>ECF: return expression group
    ECF->>OPT: candidate expressions
```

Sources: [file.cpp:147-238]()

## Platform-Specific Generation Scripts

The oracle generation process is automated through platform-specific scripts that handle environment variable setup and IDA Pro execution with appropriate parameters.

### Windows Implementation

The Windows batch script `generate_oracle.bat` uses environment variables to control the two-phase generation process and provides user-friendly output with progress reporting.

```mermaid
flowchart TD
    subgraph "generate_oracle.bat"
        USAGE["Check arguments<br/>goto usage if empty"]
        SET1["Set VD_MSYNTH_PATH<br/>to input file path"]
        EXEC1["Execute idat -A<br/>with mba_challenge.i64"]
        SET2["Set VD_MBA_MINSNS_PATH<br/>to .b file path"]
        EXEC2["Execute idat -A<br/>again with same DB"]
        MOVE["Move .b.c to .oracle<br/>rename final output"]
        LOG["Display log tail<br/>show completion status"]
    end
    
    USAGE --> SET1
    SET1 --> EXEC1
    EXEC1 --> SET2
    SET2 --> EXEC2
    EXEC2 --> MOVE
    MOVE --> LOG
```

Sources: [generate_oracle.bat:10-23]()

### Unix Implementation

The Unix shell script `generate_oracle.sh` provides equivalent functionality with background execution and real-time log monitoring through `tail -F`.

Sources: [generate_oracle.sh:6-13]()

---

# Page: Development Reference

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [consts.hpp](consts.hpp)
- [makefile](makefile)
- [tests/idb/mba_challenge.i64](tests/idb/mba_challenge.i64)
- [tests/idb/nonlinear.o.i64](tests/idb/nonlinear.o.i64)

</details>



This page provides technical reference material for developers working on or extending the gooMBA plugin. It covers code organization, build system architecture, development utilities, and key APIs for plugin modification and enhancement.

For information about the plugin's runtime architecture, see [Architecture Overview](#3). For details about specific algorithms and processing systems, see [Expression Processing](#4) and [Formal Verification](#5).

## Code Organization

The gooMBA codebase is organized into several logical modules, each handling specific aspects of MBA deobfuscation functionality.

### Core Module Structure

```mermaid
graph TB
    subgraph "Plugin Core"
        goomba["goomba.cpp<br/>PROC=goomba"]
        config["goomba.cfg<br/>CONFIGS"]
    end
    
    subgraph "Processing Modules"
        optimizer["optimizer.cpp<br/>O7=optimizer"]
        heuristics["heuristics.cpp<br/>O2=heuristics"]
        linear["linear_exprs.cpp<br/>O4=linear_exprs"]
        smt["smt_convert.cpp<br/>O3=smt_convert"]
        parser["msynth_parser.cpp<br/>O5=msynth_parser"]
        equiv["equiv_class.cpp<br/>O8=equiv_class"]
        bitwise["bitwise_expr_lookup_tbl.cpp<br/>O6=bitwise_expr_lookup_tbl"]
    end
    
    subgraph "Utility Modules"
        file["file.cpp<br/>O9=file"]
        utils["file.hpp<br/>create_minsns_file()"]
        oracle["file.hpp<br/>create_oracle_file()"]
    end
    
    subgraph "External Dependencies"
        z3lib["libz3$(DLLEXT)<br/>Z3 SMT Solver"]
        idasdk["IDA SDK Headers<br/>$(I)*.hpp"]
    end
    
    goomba --> optimizer
    goomba --> heuristics
    goomba --> equiv
    
    optimizer --> linear
    optimizer --> smt
    optimizer --> parser
    optimizer --> bitwise
    
    file --> utils
    file --> oracle
    
    smt --> z3lib
    goomba --> idasdk
```

Sources: [makefile:1-14](), [makefile:50-134]()

### Module Dependencies

The build system defines explicit dependencies between modules through the `MAKEDEP` dependency list, ensuring proper compilation order and header inclusion.

```mermaid
graph LR
    subgraph "Core Dependencies"
        goomba_cpp["$(F)goomba$(O)"]
        optimizer_cpp["$(F)optimizer$(O)"]
        equiv_class_cpp["$(F)equiv_class$(O)"]
    end
    
    subgraph "Processing Dependencies"
        linear_exprs["$(F)linear_exprs$(O)"]
        smt_convert["$(F)smt_convert$(O)"]
        heuristics["$(F)heuristics$(O)"]
        msynth_parser["$(F)msynth_parser$(O)"]
    end
    
    subgraph "Utility Dependencies"
        file_cpp["$(F)file$(O)"]
        bitwise_tbl["$(F)bitwise_expr_lookup_tbl$(O)"]
    end
    
    subgraph "External Headers"
        ida_headers["$(I)hexrays.hpp<br/>$(I)ida.hpp<br/>$(I)kernwin.hpp"]
        z3_headers["z3++_no_warn.h"]
        internal_headers["linear_exprs.hpp<br/>smt_convert.hpp<br/>optimizer.hpp"]
    end
    
    goomba_cpp --> optimizer_cpp
    goomba_cpp --> equiv_class_cpp
    optimizer_cpp --> linear_exprs
    optimizer_cpp --> smt_convert
    equiv_class_cpp --> heuristics
    
    linear_exprs --> ida_headers
    smt_convert --> z3_headers
    file_cpp --> internal_headers
```

Sources: [makefile:81-91](), [makefile:117-127](), [makefile:60-70]()

## Build System Architecture

The build system is implemented through a comprehensive `makefile` that handles cross-platform compilation, Z3 integration, and IDA SDK linking. For details, see [Build System Details](#7.1).

### Build Targets and Variables

| Variable | Purpose | Description |
|----------|---------|-------------|
| `PROC` | Main Target | Set to `goomba` for the primary plugin binary [makefile:1]() |
| `GOALS` | Additional Targets | Includes `$(R)libz3$(DLLEXT)` for Z3 library [makefile:3]() |
| `O2`-`O9` | Object Files | Individual module object file mappings [makefile:4-11]() |
| `CONFIGS` | Configuration | Points to `goomba.cfg` for plugin settings [makefile:13]() |

Sources: [makefile:1-13]()

### Platform-Specific Build Configuration

```mermaid
flowchart TD
    makefile_start["makefile entry point"]
    
    subgraph "Platform Detection"
        check_mac["ifdef __MAC__"]
        check_nt["ifdef __NT__"]
        check_third_party["ifeq $(THIRD_PARTY)"]
    end
    
    subgraph "Z3 Configuration"
        local_z3["Z3_BIN = z3/bin/<br/>Z3_INCLUDE = z3/include/"]
        third_party_z3["Use Hex-Rays Z3 build"]
    end
    
    subgraph "Platform Libraries"
        mac_config["POSTACTION=install_name_tool<br/>-change libz3.dylib @rpath/libz3.dylib"]
        windows_config["STDLIBS += $(Z3_BIN)libz3.lib"]
        unix_config["STDLIBS += -L$(R) -lz3"]
    end
    
    subgraph "Include Paths"
        z3_includes["CC_INCP += $(Z3_INCLUDE) $(Z3_INCLUDE)c++"]
        all_objects["Apply to all O2-O9 objects"]
    end
    
    makefile_start --> check_third_party
    check_third_party -->|empty| local_z3
    check_third_party -->|not empty| third_party_z3
    
    makefile_start --> check_mac
    check_mac -->|true| mac_config
    
    makefile_start --> check_nt
    check_nt -->|true| windows_config
    check_nt -->|false| unix_config
    
    local_z3 --> z3_includes
    third_party_z3 --> z3_includes
    z3_includes --> all_objects
```

Sources: [makefile:16-34](), [makefile:22-26](), [makefile:36-44]()

### Z3 Integration Build Process

The build system handles Z3 integration through a multi-step process that ensures the Z3 library is available for linking.

```mermaid
sequenceDiagram
    participant Make as "makefile"
    participant Z3Src as "Z3 Source"
    participant Z3Bin as "$(Z3_BIN)libz3$(DLLEXT)"
    participant Target as "$(R)libz3$(DLLEXT)"
    participant Objects as "goomba objects"
    
    Make->>Z3Src: Check Z3_BIN and Z3_INCLUDE paths
    Make->>Z3Bin: Locate compiled Z3 library
    Make->>Target: Copy Z3 library to plugin directory
    Note over Make,Target: $(Q)$(CP) $? $@
    
    Make->>Objects: Compile with Z3 include paths
    Note over Make,Objects: CC_INCP += $(Z3_INCLUDE) $(Z3_INCLUDE)c++
    
    Make->>Objects: Link against copied Z3 library
    Note over Make,Objects: $(F)$(PROC)$(O): $(R)libz3$(DLLEXT)
```

Sources: [makefile:47-48](), [makefile:36-44](), [makefile:45]()

## Development Utilities

The codebase includes several utility functions designed for development, testing, and oracle generation workflows. For details, see [File Operations and Utilities](#7.2).

### File Processing Utilities

The `file.hpp` and `file.cpp` modules provide streaming file processing capabilities for handling large datasets without excessive memory usage.

| Function | Purpose | Input | Output |
|----------|---------|-------|---------|
| `create_minsns_file()` | Extract minsn list | `FILE *msynth_in` | `FILE *minsns_out` |
| `create_oracle_file()` | Generate oracle data | `FILE *minsns_in` | `FILE *oracle_out` |

Sources: [file.hpp:14-18]()

### Development Workflow Functions

```mermaid
graph LR
    subgraph "Input Processing"
        msynth_in["msynth_in<br/>FILE* input"]
        progress["REPORT_FREQ = 10000<br/>Progress reporting"]
    end
    
    subgraph "Intermediate Processing"
        minsns_out["minsns_out<br/>FILE* minsn list"]
        fingerprint["Fingerprint generation<br/>create_oracle_file()"]
    end
    
    subgraph "Oracle Generation"
        oracle_out["oracle_out<br/>FILE* serialized oracle"]
        memory_opt["Streaming fashion<br/>Low memory usage"]
    end
    
    msynth_in --> minsns_out
    progress --> minsns_out
    minsns_out --> fingerprint
    fingerprint --> oracle_out
    memory_opt --> oracle_out
```

Sources: [file.hpp:14-18](), [file.hpp:12]()

### Memory Management Strategy

The file processing utilities implement a streaming approach designed to handle large files without consuming excessive memory. This is achieved through:

- **Streaming Processing**: Files are processed in chunks rather than loaded entirely into memory
- **Progress Reporting**: Regular progress updates every `REPORT_FREQ` (10,000) operations [file.hpp:12]()
- **Resource Management**: Proper file handle management for long-running operations

Sources: [file.hpp:12-13]()

## Key Development APIs

### Build System Extension Points

Developers can extend the build system by understanding the key extension points and variables:

| Extension Point | Usage | Example |
|----------------|-------|---------|
| Additional Objects | Add to `O10=`, `O11=`, etc. [makefile:4-11]() | New processing modules |
| Include Paths | Modify `CC_INCP` for specific objects [makefile:36-44]() | External library headers |
| Platform Configs | Add platform-specific sections [makefile:16-34]() | New target platforms |
| Dependencies | Extend `MAKEDEP` lists [makefile:50-134]() | New header dependencies |

Sources: [makefile:4-11](), [makefile:16-34](), [makefile:36-44](), [makefile:50-134]()

### Module Integration Pattern

New modules should follow the established pattern visible in the makefile dependency structure:

```mermaid
graph TD
    subgraph "New Module Integration"
        new_module["$(F)new_module$(O)"]
        new_cpp["new_module.cpp"]
        new_hpp["new_module.hpp"]
    end
    
    subgraph "Required Dependencies"
        ida_deps["$(I)hexrays.hpp<br/>$(I)ida.hpp<br/>$(I)kernwin.hpp"]
        z3_deps["z3++_no_warn.h"]
        internal_deps["smt_convert.hpp<br/>optimizer.hpp"]
    end
    
    subgraph "Build Integration"
        object_var["O10=new_module"]
        include_path["$(F)new_module$(O): CC_INCP += $(Z3_INCLUDE)"]
        dependency_list["$(F)new_module$(O): dependencies"]
    end
    
    new_module --> ida_deps
    new_module --> z3_deps
    new_module --> internal_deps
    new_cpp --> object_var
    new_hpp --> include_path
    object_var --> dependency_list
```

Sources: [makefile:4-11](), [makefile:36-44](), [makefile:50-134]()

This development reference provides the foundation for understanding and extending the gooMBA plugin's architecture, build system, and utility functions.

---

# Page: Build System Details

# Build System Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [makefile](makefile)

</details>



## Purpose and Scope

This document provides detailed information about gooMBA's build system architecture, dependency management, and cross-platform compilation process. It covers the `makefile` structure, Z3 SMT solver integration, and platform-specific build configurations needed to compile the plugin for IDA Pro environments.

For information about plugin installation and basic building instructions, see [Building and Installation](#2.1). For configuration file details, see [Configuration](#2.2).

## Build Architecture Overview

The gooMBA build system is implemented as a GNU Make-based system that extends the standard IDA Pro plugin build framework. The build process coordinates compilation of multiple specialized modules and manages external dependencies, particularly the Z3 SMT solver library.

### Build System Structure

```mermaid
graph TB
    subgraph "Build Entry Point"
        MAKEFILE["makefile"]
        PLUGIN_MAK["../plugin.mak"]
    end
    
    subgraph "Core Modules"
        GOOMBA["goomba.cpp"]
        OPTIMIZER["optimizer.cpp"]
        HEURISTICS["heuristics.cpp"]
        SMT_CONVERT["smt_convert.cpp"]
    end
    
    subgraph "Expression Processing Modules"
        LINEAR_EXPRS["linear_exprs.cpp"]
        MSYNTH_PARSER["msynth_parser.cpp"]
        BITWISE_LOOKUP["bitwise_expr_lookup_tbl.cpp"]
        EQUIV_CLASS["equiv_class.cpp"]
        FILE_MOD["file.cpp"]
    end
    
    subgraph "External Dependencies"
        Z3_INCLUDE["Z3_INCLUDE"]
        Z3_BIN["Z3_BIN"]
        LIBZ3["libz3$(DLLEXT)"]
    end
    
    subgraph "Build Products"
        PLUGIN_LIB["goomba plugin library"]
        CONFIG["goomba.cfg"]
    end
    
    MAKEFILE --> PLUGIN_MAK
    MAKEFILE --> GOOMBA
    MAKEFILE --> OPTIMIZER
    MAKEFILE --> HEURISTICS
    MAKEFILE --> SMT_CONVERT
    MAKEFILE --> LINEAR_EXPRS
    MAKEFILE --> MSYNTH_PARSER
    MAKEFILE --> BITWISE_LOOKUP
    MAKEFILE --> EQUIV_CLASS
    MAKEFILE --> FILE_MOD
    
    Z3_INCLUDE --> GOOMBA
    Z3_INCLUDE --> OPTIMIZER
    Z3_INCLUDE --> HEURISTICS
    Z3_INCLUDE --> SMT_CONVERT
    Z3_INCLUDE --> LINEAR_EXPRS
    Z3_INCLUDE --> MSYNTH_PARSER
    Z3_INCLUDE --> BITWISE_LOOKUP
    Z3_INCLUDE --> EQUIV_CLASS
    Z3_INCLUDE --> FILE_MOD
    
    Z3_BIN --> LIBZ3
    LIBZ3 --> PLUGIN_LIB
    CONFIG --> PLUGIN_LIB
```

*Sources: [makefile:1-134]()*

## Module Compilation Structure

The build system defines nine core object modules that are compiled into the final plugin. Each module has specific responsibilities and dependency requirements.

### Object Module Definitions

| Makefile Variable | Source File | Primary Purpose |
|------------------|-------------|-----------------|
| `O2` | `heuristics.cpp` | MBA detection and complexity scoring |
| `O3` | `smt_convert.cpp` | Z3 SMT-LIB conversion |
| `O4` | `linear_exprs.cpp` | Linear expression processing |
| `O5` | `msynth_parser.cpp` | Expression parsing utilities |
| `O6` | `bitwise_expr_lookup_tbl.cpp` | Bitwise operation lookup tables |
| `O7` | `optimizer.cpp` | Core optimization engine |
| `O8` | `equiv_class.cpp` | Equivalence class management |
| `O9` | `file.cpp` | File I/O operations |

### Compilation Dependencies Flow

```mermaid
graph TD
    subgraph "Include Dependencies"
        IDA_SDK["IDA SDK Headers"]
        HEXRAYS["Hex-Rays Headers"]
        Z3_HEADERS["Z3 C/C++ Headers"]
    end
    
    subgraph "Internal Headers"
        CONSTS["consts.hpp"]
        MINSN_TEMPLATE["minsn_template.hpp"]
        SMT_CONVERT_H["smt_convert.hpp"]
        Z3_NO_WARN["z3++_no_warn.h"]
    end
    
    subgraph "Module Specific Headers"
        LINEAR_EXPRS_H["linear_exprs.hpp"]
        HEURISTICS_H["heuristics.hpp"]
        EQUIV_CLASS_H["equiv_class.hpp"]
        OPTIMIZER_H["optimizer.hpp"]
        BITWISE_LOOKUP_H["bitwise_expr_lookup_tbl.hpp"]
    end
    
    IDA_SDK --> GOOMBA_O["$(F)goomba$(O)"]
    HEXRAYS --> GOOMBA_O
    Z3_HEADERS --> GOOMBA_O
    CONSTS --> GOOMBA_O
    MINSN_TEMPLATE --> GOOMBA_O
    SMT_CONVERT_H --> GOOMBA_O
    Z3_NO_WARN --> GOOMBA_O
    
    Z3_HEADERS --> OPTIMIZER_O["$(F)optimizer$(O)"]
    LINEAR_EXPRS_H --> OPTIMIZER_O
    HEURISTICS_H --> OPTIMIZER_O
    EQUIV_CLASS_H --> OPTIMIZER_O
    OPTIMIZER_H --> OPTIMIZER_O
    BITWISE_LOOKUP_H --> OPTIMIZER_O
    
    Z3_HEADERS --> SMT_CONVERT_O["$(F)smt_convert$(O)"]
    SMT_CONVERT_H --> SMT_CONVERT_O
    Z3_NO_WARN --> SMT_CONVERT_O
```

*Sources: [makefile:4-11](), [makefile:50-134]()*

## Z3 Dependency Management

The Z3 SMT solver is a critical external dependency that requires careful integration across different platforms. The build system handles Z3 library location, linking, and runtime deployment.

### Z3 Integration Architecture

```mermaid
graph LR
    subgraph "Z3 Source Detection"
        THIRD_PARTY_CHECK["THIRD_PARTY variable check"]
        LOCAL_Z3["Local z3 build"]
        HEXRAYS_Z3["Hex-Rays tree Z3"]
    end
    
    subgraph "Z3 Paths"
        Z3_BIN_VAR["Z3_BIN = z3/bin/"]
        Z3_INCLUDE_VAR["Z3_INCLUDE = z3/include/"]
    end
    
    subgraph "Include Path Setup"
        CC_INCP_Z3["CC_INCP += Z3_INCLUDE"]
        CC_INCP_CPP["CC_INCP += Z3_INCLUDE/c++"]
    end
    
    subgraph "Library Deployment"
        Z3_COPY["Copy libz3 to plugin directory"]
        RUNTIME_GOAL["GOALS += libz3$(DLLEXT)"]
    end
    
    THIRD_PARTY_CHECK --> LOCAL_Z3
    THIRD_PARTY_CHECK --> HEXRAYS_Z3
    LOCAL_Z3 --> Z3_BIN_VAR
    LOCAL_Z3 --> Z3_INCLUDE_VAR
    
    Z3_INCLUDE_VAR --> CC_INCP_Z3
    Z3_INCLUDE_VAR --> CC_INCP_CPP
    
    Z3_BIN_VAR --> Z3_COPY
    Z3_COPY --> RUNTIME_GOAL
```

*Sources: [makefile:16-20](), [makefile:36-48]()*

### Platform-Specific Z3 Linking

The build system implements different linking strategies based on the target platform:

| Platform | Linking Strategy | Implementation |
|----------|------------------|----------------|
| Windows (`__NT__`) | Import library linking | `STDLIBS += $(Z3_BIN)libz3.lib` |
| Unix/Linux | Direct shared object linking | `STDLIBS += -L$(R) -lz3` |
| macOS (`__MAC__`) | Dynamic library with rpath | `install_name_tool -change libz3.dylib @rpath/libz3.dylib` |

*Sources: [makefile:22-34]()*

## Platform-Specific Build Configuration

### macOS Library Path Handling

```mermaid
graph TD
    MAC_BUILD["macOS Build (__MAC__)"]
    CODE_CHECKER["Code Checker Check"]
    INSTALL_NAME_TOOL["install_name_tool"]
    RPATH_CONFIG["@rpath/libz3.dylib"]
    
    MAC_BUILD --> CODE_CHECKER
    CODE_CHECKER -->|"ifndef __CODE_CHECKER__"| INSTALL_NAME_TOOL
    INSTALL_NAME_TOOL --> RPATH_CONFIG
    
    RPATH_CONFIG -->|"POSTACTION"| FINAL_BINARY["Final plugin binary"]
```

*Sources: [makefile:22-26]()*

### Windows Library Integration

On Windows platforms, the build system links against the Z3 import library (`libz3.lib`) and ensures the corresponding DLL is available at runtime through the copy mechanism defined in the makefile rules.

*Sources: [makefile:28-30]()*

## Configuration and Deployment

### Configuration File Management

The build system includes `goomba.cfg` as a required configuration file that gets deployed alongside the compiled plugin:

```makefile
CONFIGS=goomba.cfg
```

This configuration file contains runtime parameters for the plugin and must be present for proper operation.

*Sources: [makefile:13]()*

### Build Targets and Goals

The primary build targets are managed through the standard IDA Pro plugin build framework:

1. **Main Plugin Target**: `$(PROC)` (goomba)
2. **Z3 Library Target**: `$(R)libz3$(DLLEXT)`
3. **Configuration Deployment**: `goomba.cfg`

The Z3 library deployment rule ensures the external dependency is copied to the correct runtime location:

```makefile
$(R)libz3$(DLLEXT): $(Z3_BIN)libz3$(DLLEXT)
	$(Q)$(CP) $? $@
```

*Sources: [makefile:1](), [makefile:3](), [makefile:47-48]()*

## Dependency Graph Analysis

The build system maintains comprehensive dependency tracking through automatically generated MAKEDEP rules. Each compiled object has explicit dependencies on IDA SDK headers, internal headers, and Z3 components.

### Critical Dependency Patterns

1. **Universal Z3 Dependency**: All modules require Z3 include paths
2. **Core Header Dependencies**: Most modules depend on `smt_convert.hpp` and `z3++_no_warn.h`
3. **Expression Processing Chain**: Complex interdependencies between linear expressions, heuristics, and optimization modules
4. **Template System**: Extensive use of `minsn_template.hpp` across expression processing modules

*Sources: [makefile:50-134]()*

## Continuous Integration (CI) Workflow

The project utilizes GitHub Actions for its CI workflow, defined in `.github/workflows/build.yml`. This workflow automates the build process across different operating systems and IDA Pro SDK versions, ensuring compatibility and facilitating releases.

### CI Workflow Overview

```mermaid
graph TD
    A[Push or Pull Request] --> B{Trigger Workflow};
    B --> C[Build Job];
    C --> D{Setup MSBuild (Windows)};
    C --> E{Setup Visual Studio (Windows)};
    C --> F[Setup uv];
    C --> G[Download IDA SDK];
    C --> H{Setup IDA SDK Env (Windows)};
    C --> I[Checkout gooMBA];
    C --> J[Fetch Z3];
    C --> K[Build gooMBA];
    C --> L[Collect Artifacts];
    C --> M[Upload Artifacts];
    M --> N{Release Job (on tag push)};
    N --> O[Download all artifacts];
    N --> P[Create release and upload artifacts];

    subgraph "Build Job Matrix"
        IDA_9_2_LINUX["IDA 9.2 Linux"]
        IDA_9_2_WINDOWS["IDA 9.2 Windows"]
        IDA_9_2_MACOS["IDA 9.2 macOS"]
    end

    C -- "Runs for each matrix entry" --> IDA_9_2_LINUX;
    C -- "Runs for each matrix entry" --> IDA_9_2_WINDOWS;
    C -- "Runs for each matrix entry" --> IDA_9_2_MACOS;
```

*Sources: [.github/workflows/build.yml:1-188]()*

### Build Environment Configuration

The CI workflow uses a build matrix to test against various IDA Pro SDK versions and operating systems. Currently, it targets IDA 9.2 on Linux, Windows, and macOS. Each environment specifies the `os`, `os_name`, `ida_version`, `sdk_slug`, `sdk_subdir`, and `z3_url`.

```yaml
strategy:
  fail-fast: false
  matrix:
    environment:
      - os: ubuntu-latest
        os_name: "linux"
        ida_version: "9.2"
        sdk_slug: "release/9.2/sdk-and-utilities/idasdk92.zip"
        sdk_subdir: "src/"
        z3_url: https://github.com/Z3Prover/z3/releases/download/z3-4.15.3/z3-4.15.3-x64-glibc-2.39.zip
      # ... other environments ...
```

*Sources: [.github/workflows/build.yml:26-50]()*

### Key CI Steps

1.  **Setup Build Tools**:
    *   `Setup MSBuild` and `Setup Visual Studio 2022` are used for Windows builds [.github/workflows/build.yml:101-110]().
    *   `Setup uv` is used for Python environment management, specifically for `hcli` [.github/workflows/build.yml:112-116]().
2.  **Download IDA SDK**: The `hcli` tool is used to download the specified IDA SDK version, which is then unzipped and moved to `./ida-sdk` [.github/workflows/build.yml:117-124]().
3.  **Setup IDA SDK Environment**: On Windows, `make env` is run within the SDK directory to set up necessary environment variables like `__EA64__` and `NDEBUG` [.github/workflows/build.yml:125-133]().
4.  **Checkout gooMBA**: The gooMBA repository is checked out into `./ida-sdk/plugins/goomba/` [.github/workflows/build.yml:134-141]().
5.  **Fetch Z3**: The Z3 SMT solver binaries and headers are downloaded from a specified URL, unzipped, and moved into the gooMBA project's `z3/include` and `z3/bin` directories [.github/workflows/build.yml:142-149](). This ensures that the local build uses the correct Z3 version.
6.  **Build gooMBA**: The `make __EA64__=1` command is executed within the gooMBA plugin directory to compile the plugin [.github/workflows/build.yml:150-154]().
7.  **Collect and Upload Artifacts**: The compiled plugin (`goomba*`), configuration file (`goomba.cfg`), and Z3 library (`libz3.*`) are collected into an `artifacts` directory and then uploaded as a workflow artifact [.github/workflows/build.yml:155-170]().

### Release Automation

A separate `release` job is triggered only when a tag starting with `v` is pushed. This job downloads all artifacts from the `build` job and creates a GitHub Release, attaching the compiled binaries and configuration files to it [.github/workflows/build.yml:171-188]().

*Sources: [.github/workflows/build.yml:1-188]()*

---

# Page: File Operations and Utilities

# File Operations and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [file.cpp](file.cpp)
- [file.hpp](file.hpp)
- [minsn_template.hpp](minsn_template.hpp)

</details>



This document covers the file processing utilities in gooMBA that handle conversion between different data formats and the generation of oracle files. These utilities are primarily used for preparing pre-computed equivalence data and managing the serialization of microinstruction expressions. For information about how the oracle system is used during optimization, see [Oracle System](#6.3).

## File Processing Pipeline

The gooMBA file operations system implements a multi-stage pipeline for converting mathematical expressions from human-readable text format into binary oracle files that can be efficiently loaded during optimization.

### Pipeline Overview

```mermaid
flowchart TD
    A["msynth input file<br/>(text expressions)"] --> B["create_minsns_file()"]
    B --> C["minsns file<br/>(serialized microinstructions)"]
    C --> D["create_oracle_file()"]
    D --> E["oracle file<br/>(fingerprinted equivalence classes)"]
    
    subgraph "Processing Steps"
        F["msynth_expr_parser_t<br/>Parse expressions"]
        G["is_linear()<br/>Filter linear expressions"]
        H["minsn_t::serialize()<br/>Binary serialization"]
        I["equiv_class_finder_t<br/>Compute fingerprints"]
        J["Equivalence class grouping"]
    end
    
    B -.-> F
    B -.-> G
    B -.-> H
    D -.-> I
    D -.-> J
```

Sources: [file.cpp:57-99](), [file.cpp:147-238]()

### Data Flow and Transformations

```mermaid
graph LR
    subgraph "Input Format"
        TEXT["Text expressions<br/>qstring line"]
    end
    
    subgraph "Intermediate Format"
        MINSN["minsn_t*<br/>Microinstruction"]
        BV["bytevec_t<br/>Serialized bytes"]
    end
    
    subgraph "Oracle Format"
        FP["func_fingerprint_t<br/>Expression fingerprint"]
        BVSET["bvset_t<br/>Equivalent expressions"]
    end
    
    subgraph "File Storage"
        DISK["Binary oracle file<br/>Indexed equivalence classes"]
    end
    
    TEXT --> MINSN
    MINSN --> BV
    BV --> FP
    FP --> BVSET
    BVSET --> DISK
```

Sources: [file.cpp:82-84](), [file.cpp:88-93](), [file.cpp:174-179]()

## Expression Parsing and Filtering

The `create_minsns_file` function processes text-based mathematical expressions and converts them to binary microinstruction format while filtering out expressions that are too simple to be useful.

### Linear Expression Detection

The `is_linear` function [file.cpp:34-54]() determines if a given `minsn_t` represents a linear expression. This is crucial for filtering out simple expressions that do not require complex MBA deobfuscation.

| Expression Type | Detection Logic | Example Operations |
|----------------|-----------------|-------------------|
| Constants | `m_ldc` opcode | Literal values |
| Variables | `m_mov` with non-instruction operand | Simple variable references |
| Addition/Subtraction | Both operands linear | `a + b`, `x - y` |
| Multiplication | One operand constant, other linear | `2 * x`, `a * 5` |
| Non-linear | All other cases | `x * y`, `a ^ b`, `x & y` |

Sources: [file.cpp:34-54]()

### Processing Workflow

The `create_minsns_file` function [file.cpp:57-99]() reads expressions line by line from an input file (`msynth_in`), parses them into `minsn_t` objects using `msynth_expr_parser_t`, and then serializes non-linear expressions to an output file (`minsns_out`).

```mermaid
sequenceDiagram
    participant Input as "msynth_in file"
    participant Parser as "msynth_expr_parser_t"
    participant Filter as "is_linear()"
    participant Serializer as "minsn_t::serialize()"
    participant Output as "minsns_out file"
    
    loop "For each line"
        Input->>Parser: "qgetline() expression text" [file.cpp:62]()
        Parser->>Parser: "parse_next_expr()" [file.cpp:83]()
        Parser->>Filter: "minsn_t* instruction" [file.cpp:85]()
        Filter->>Filter: "Check linearity" [file.cpp:85]()
        alt "Non-linear expression"
            Filter->>Serializer: "Complex instruction" [file.cpp:88]()
            Serializer->>Output: "bytevec_t + size" [file.cpp:89-92]()
        else "Linear expression"
            Filter->>Filter: "Skip (too simple)" [file.cpp:86]()
        end
        Parser->>Parser: "delete insn" [file.cpp:95]()
    end
```

Sources: [file.cpp:62-96]()

## Oracle Generation

The `create_oracle_file` function [file.cpp:147-238]() processes serialized microinstructions and organizes them into equivalence classes based on functional fingerprints.

### Oracle File Structure

The oracle file stores a format version, test cases used for fingerprinting, an index mapping fingerprints to data offsets, and the actual serialized equivalence classes.

```mermaid
graph TB
    subgraph "Oracle File Layout"
        A["Format Version<br/>uint32"]
        B["Test Cases<br/>n_tcs + testcase_t[]"]
        C["Index Section<br/>fingerprint + offset pairs"]
        D["Data Section<br/>bvset_t equivalence classes"]
    end
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Index Entry"
        E["func_fingerprint_t<br/>64-bit hash"]
        F["qoff64_t<br/>file offset"]
    end
    
    subgraph "Equivalence Class"
        G["uint32<br/>set size"]
        H["bytevec_t[]<br/>equivalent expressions"]
    end
    
    C -.-> E
    C -.-> F
    D -.-> G
    D -.-> H
```

Sources: [file.cpp:186-190](), [file.cpp:192-198](), [file.cpp:202-219](), [file.cpp:224-233]()

### Fingerprint-Based Organization

The oracle system groups expressions by their functional fingerprints using the `equiv_class_finder_t` class. The `compute_fingerprint_from_serialization` method [file.cpp:174]() generates a `func_fingerprint_t` for each serialized microinstruction. These fingerprints are then used as keys in an `std::map` to group `bytevec_t` objects into `bvset_t` (sets of equivalent expressions).

| Component | Type | Purpose |
|-----------|------|---------|
| `func_fingerprint_t` | `uint64` | Hash of expression behavior |
| `bvset_t` | `std::set<bytevec_t, bv_len_cmptr_t>` | Ordered equivalent expressions |
| `testcase_t` | Array of `uint64` | Input values for fingerprinting |

Sources: [file.cpp:152-154](), [file.cpp:174-179]()

## Data Serialization

The file utilities implement custom serialization for efficient storage and retrieval of microinstruction data.

### Serialization Functions

The `write_bv_to_disk` function [file.cpp:121-126]() writes a single `bytevec_t` to a file, prefixed by its size. The `write_bvset_to_disk` function [file.cpp:138-144]() writes an entire `bvset_t` (a set of `bytevec_t`s), prefixed by the set's size, and then each `bytevec_t` within the set. Corresponding size calculation functions `bv_sz_on_disk` [file.cpp:115-118]() and `bvset_sz_on_disk` [file.cpp:129-135]() are provided.

```mermaid
graph TD
    subgraph "Write Operations"
        A["write_bv_to_disk()"]
        B["write_bvset_to_disk()"]
    end
    
    subgraph "Size Calculation"
        C["bv_sz_on_disk()"]
        D["bvset_sz_on_disk()"]
    end
    
    subgraph "Data Types"
        E["bytevec_t<br/>Raw instruction bytes"]
        F["bvset_t<br/>Sorted instruction set"]
    end
    
    C --> A
    D --> B
    E --> A
    F --> B
    
    A --> G["uint32 size + bytes"]
    B --> H["uint32 count + bytevec_t[]"]
```

Sources: [file.cpp:121-126](), [file.cpp:138-144](), [file.cpp:115-118](), [file.cpp:129-135]()

### Byte Vector Ordering

The `bv_len_cmptr_t` struct [file.cpp:103-112]() defines a custom comparator for `bytevec_t` objects. This comparator is used by `std::set` (specifically `bvset_t`) to ensure a deterministic ordering of equivalent expressions. The comparison prioritizes shorter byte vectors first, and then uses lexicographical comparison for byte vectors of the same length.

```cpp
// Comparison logic: shorter expressions first, then lexicographic
std::tie(asz, a) < std::tie(bsz, b)
```

Sources: [file.cpp:103-112]()

## Utility Functions

### Progress Reporting

The file processing operations use consistent progress reporting through the `curtime()` function [file.cpp:21-31]() and `REPORT_FREQ` constant [file.hpp:14](). This provides feedback during long-running file generation tasks.

| Function | Report Frequency | Format |
|----------|-----------------|--------|
| `create_minsns_file()` | Every `REPORT_FREQ` (10,000) lines | "HH:MM:SS.mmm: Processed X, Wrote Y" [file.cpp:67-68]() |
| `create_oracle_file()` | Every `REPORT_FREQ` (10,000) instructions | "HH:MM:SS.mmm: Processed X, #Fingerprints Y" [file.cpp:158-159]() |

Sources: [file.cpp:21-31](), [file.hpp:14](), [file.cpp:67-68](), [file.cpp:158-159]()

### Error Handling

File operations include validation and error recovery:

- Sanity checking of instruction sizes against file bounds [file.cpp:164-168]()
- Graceful handling of truncated or corrupted input files [file.cpp:163](), [file.cpp:171]()
- Progress preservation across processing interruptions

Sources: [file.cpp:164-168]()

### Memory Management

The processing pipeline is designed for streaming operation to handle large datasets:

- Line-by-line processing for input files [file.cpp:62]()
- Immediate serialization of parsed instructions [file.cpp:88-92]()
- Dynamic memory cleanup after each instruction [file.cpp:95]()

Sources: [file.cpp:62-96](), [file.cpp:95]()

---

# Page: Constants and Configuration Reference

# Constants and Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [consts.hpp](consts.hpp)
- [goomba.cfg](goomba.cfg)

</details>



This document provides a comprehensive reference for all constants, configuration parameters, and tunable values used throughout the gooMBA plugin system. These values control various aspects of the plugin's behavior, from optimization timeouts to equivalence class limits and performance tuning parameters.

For information about the build system configuration, see [Build System Details](#7.1). For details on oracle file generation parameters, see [Oracle System](#6.3).

## Core System Constants

The primary constants that control gooMBA's core functionality are defined in the main constants header file. These values directly impact optimization performance, timeout behavior, and resource limits.

### Optimization and Verification Constants

| Constant | Value | Purpose | Impact |
|----------|-------|---------|---------|
| `Z3_TIMEOUT_MS` | 1000 | Z3 theorem prover timeout in milliseconds | Controls how long formal verification attempts run before giving up |
| `ACTION_NAME` | "goomba:run" | IDA Pro action identifier | Used for plugin activation and menu integration |

### Equivalence Class System Constants

| Constant | Value | Purpose | Impact |
|----------|-------|---------|---------|
| `TCS_PER_EQUIV_CLASS` | 128 | Test cases per equivalence class for oracle generation | Determines fingerprint accuracy during oracle creation |
| `CANDIDATE_EXPR_NUMINPUTS` | 5 | Number of inputs for expression evaluation | Controls fingerprinting granularity |
| `EQUIV_CLASS_MAX_CANDIDATES` | 10 | Maximum number of candidates to consider which have the same fingerprint as the expression being simplified | Limits search space for performance |
| `EQUIV_CLASS_MAX_FINGERPRINTS` | 50 | Maximum number of fingerprints to consider for each expression being simplified | Controls memory usage and search scope |

**Sources:** [consts.hpp:10-27]()

## Configuration Parameters

The gooMBA plugin supports runtime configuration through the `goomba.cfg` file, which allows users to customize plugin behavior without recompilation.

### Configuration Categories

```mermaid
graph TD
    subgraph "goomba.cfg"
        CONFIG["Configuration File: goomba.cfg"]
    end
    
    subgraph "Runtime Settings"
        MBA_RUN_AUTOMATICALLY["MBA_RUN_AUTOMATICALLY"]
        MBA_Z3_TIMEOUT["MBA_Z3_TIMEOUT"]
        MBA_Z3_ASSUME_TIMEOUTS_CORRECT["MBA_Z3_ASSUME_TIMEOUTS_CORRECT"]
        MBA_ORACLE_PATH["MBA_ORACLE_PATH"]
    end
    
    CONFIG --> MBA_RUN_AUTOMATICALLY
    CONFIG --> MBA_Z3_TIMEOUT
    CONFIG --> MBA_Z3_ASSUME_TIMEOUTS_CORRECT
    CONFIG --> MBA_ORACLE_PATH
    
    MBA_RUN_AUTOMATICALLY -- "Controls automatic plugin engagement" --> PLUGIN_LIFECYCLE["Plugin Activation"]
    MBA_Z3_TIMEOUT -- "Overrides Z3_TIMEOUT_MS" --> Z3_INTEGRATION["Z3 SMT Solver"]
    MBA_Z3_ASSUME_TIMEOUTS_CORRECT -- "Behavior on Z3 timeout" --> FORMAL_VERIFICATION["Formal Verification"]
    MBA_ORACLE_PATH -- "Path to MBA oracle file" --> EQUIV_SYSTEM["Equivalence Class System"]
```

**Sources:** [goomba.cfg:9-17]()

### Configuration Parameters Reference

| Parameter | Default Value | Purpose | Description |
|---|---|---|---|
| `MBA_RUN_AUTOMATICALLY` | `NO` | Plugin Activation | If set to `YES`, the plugin will engage automatically when the decompiler is invoked. Otherwise, it must be triggered manually via a right-click menu option. |
| `MBA_Z3_TIMEOUT` | `1000` | Z3 Proof Timeout | The timeout in milliseconds for Z3 proofs. Setting this to `0` disables Z3 proofs entirely, assuming simplifications are correct after heuristic checks. This value overrides `Z3_TIMEOUT_MS` [consts.hpp:13](). |
| `MBA_Z3_ASSUME_TIMEOUTS_CORRECT` | `YES` | Z3 Timeout Assumption | When Z3 times out during a proof, this parameter determines whether the simplification should be assumed correct (`YES`) or discarded (`NO`). |
| `MBA_ORACLE_PATH` | `""` | MBA Oracle Path | Path to an MBA oracle file. If left empty, the function fingerprinting algorithm is disabled, and only linear methods are used for simplification. |

**Sources:** [goomba.cfg:9-17]()

## Lookup Table Constants

The bitwise expression lookup table system uses several important constants and validation checks that ensure correct operation within defined limits.

### Table Dimension Limits

| Validation | Constraint | Purpose |
|------------|------------|---------|
| `nvars <= 3` | Maximum 3 variables | Keeps lookup table size manageable |
| `nvars >= 1` | Minimum 1 variable | Ensures meaningful expressions |
| `(bit_trace & 1) == 0` | Even bit traces only | Excludes functions returning 1 on all-zeros input |
| `bit_trace < (1ull << (1ull << nvars))` | Valid trace range | Prevents buffer overflows |

### Table Structure Constants

```mermaid
graph LR
    subgraph "bw_expr_tbl_t"
        SINGLETON["static instance"]
        TABLE["qvector<minsn_templates_t> tbl"]
    end
    
    subgraph "Access Pattern"
        NVARS["nvars parameter"]
        BIT_TRACE["bit_trace parameter"]
        INDEX_CALC["tbl[nvars-1][bit_trace >> 1]"]
    end
    
    subgraph "Constraints"
        MAX_VARS["nvars <= 3"]
        MIN_VARS["nvars >= 1"]
        EVEN_TRACE["(bit_trace & 1) == 0"]
        VALID_RANGE["bit_trace < (1ull << (1ull << nvars))"]
    end
    
    NVARS --> INDEX_CALC
    BIT_TRACE --> INDEX_CALC
    INDEX_CALC --> TABLE
    
    MAX_VARS --> INDEX_CALC
    MIN_VARS --> INDEX_CALC
    EVEN_TRACE --> INDEX_CALC
    VALID_RANGE --> INDEX_CALC
    
    SINGLETON --> TABLE
```

**Sources:** [bitwise_expr_lookup_tbl.hpp:20-43]()

## Assertion and Debug Constants

The system includes numerous assertion checks with unique identifiers for debugging and validation purposes.

### Assertion Identifiers

| Assertion ID | Location | Validation |
|--------------|----------|------------|
| `30698` | bit_trace validation | Ensures even bit traces |
| `30699` | nvars upper bound | Maximum variable limit |
| `30700` | nvars lower bound | Minimum variable requirement |
| `30701` | bit_trace range | Valid trace value range |

**Sources:** [bitwise_expr_lookup_tbl.hpp:35-38]()

## Build Configuration Constants

The build system relies on several compile-time constants and feature flags that determine plugin capabilities and dependencies.

### Z3 Integration Constants

```mermaid
graph TB
    subgraph "Build-time Configuration"
        Z3_PATH["Z3_PATH environment variable"]
        IDA_SDK["IDA_SDK_PATH"]
        PLATFORM["Target platform (Windows/Linux/macOS)"]
    end
    
    subgraph "Runtime Constants (from consts.hpp)"
        Z3_TIMEOUT_MS_CONST["Z3_TIMEOUT_MS = 1000"]
        ACTION_ID_CONST["ACTION_NAME = goomba:run"]
    end
    
    subgraph "Performance Limits (from consts.hpp)"
        TCS_PER_EQUIV_CLASS_CONST["TCS_PER_EQUIV_CLASS = 128"]
        CANDIDATE_EXPR_NUMINPUTS_CONST["CANDIDATE_EXPR_NUMINPUTS = 5"]
        EQUIV_CLASS_MAX_CANDIDATES_CONST["EQUIV_CLASS_MAX_CANDIDATES = 10"]
        EQUIV_CLASS_MAX_FINGERPRINTS_CONST["EQUIV_CLASS_MAX_FINGERPRINTS = 50"]
    end
    
    subgraph "Plugin Systems"
        OPTIMIZER["optimizer.cpp"]
        Z3_CONVERT["smt_convert.cpp"]
        EQUIV_CLASS["equiv_class.cpp"]
        HEURISTICS["heuristics.cpp"]
    end
    
    Z3_PATH --> Z3_CONVERT
    Z3_TIMEOUT_MS_CONST --> Z3_CONVERT
    ACTION_ID_CONST --> OPTIMIZER
    
    TCS_PER_EQUIV_CLASS_CONST --> EQUIV_CLASS
    CANDIDATE_EXPR_NUMINPUTS_CONST --> EQUIV_CLASS
    EQUIV_CLASS_MAX_CANDIDATES_CONST --> EQUIV_CLASS
    EQUIV_CLASS_MAX_FINGERPRINTS_CONST --> EQUIV_CLASS
    
    IDA_SDK --> OPTIMIZER
    PLATFORM --> OPTIMIZER
```

**Sources:** [consts.hpp:10-27](), build system references from architectural overview

## Configuration File Structure

The `goomba.cfg` configuration file follows a structured format that allows users to override default behavior:

### Configuration Sections

| Section | Parameters | Default Behavior |
|---------|------------|------------------|
| `[Plugin Activation]` | `MBA_RUN_AUTOMATICALLY` | Manual activation |
| `[Z3 Verification]` | `MBA_Z3_TIMEOUT`, `MBA_Z3_ASSUME_TIMEOUTS_CORRECT` | Uses `Z3_TIMEOUT_MS` constant, assumes correctness on timeout |
| `[Oracle System]` | `MBA_ORACLE_PATH` | Disables fingerprinting if empty |

### Parameter Override Hierarchy

1. **Configuration file values** (highest priority) - e.g., `MBA_Z3_TIMEOUT` in `goomba.cfg` overrides `Z3_TIMEOUT_MS`.
2. **Compile-time constants** (fallback) - e.g., `Z3_TIMEOUT_MS` in `consts.hpp`.
3. **Built-in defaults** (lowest priority)

**Sources:** [goomba.cfg:9-17]()

## Memory and Resource Constants

The plugin includes several constants that manage memory usage and prevent resource exhaustion during complex optimization tasks.

### Resource Management

| Constant Category | Purpose | Typical Range | Code Reference |
|-------------------|---------|---------------|----------------|
| Z3 Timeout | Prevents Z3 solver from running indefinitely | 100-10000 milliseconds | `Z3_TIMEOUT_MS` [consts.hpp:13](), `MBA_Z3_TIMEOUT` [goomba.cfg:12]() |
| Test Cases per Equivalence Class | Controls the number of test cases used for oracle generation, impacting fingerprint accuracy and generation time. | 10-1000 test cases | `TCS_PER_EQUIV_CLASS` [consts.hpp:18]() |
| Candidate Expression Inputs | Defines the number of inputs used when evaluating functions for fingerprinting. | 1-10 inputs | `CANDIDATE_EXPR_NUMINPUTS` [consts.hpp:21]() |
| Max Equivalence Class Candidates | Limits the number of candidate expressions considered for a given fingerprint. | 1-100 candidates | `EQUIV_CLASS_MAX_CANDIDATES` [consts.hpp:24]() |
| Max Equivalence Class Fingerprints | Limits the number of fingerprints considered for each expression, balancing accuracy and performance. | 1-100 fingerprints | `EQUIV_CLASS_MAX_FINGERPRINTS` [consts.hpp:27]() |

These constants work together to ensure the plugin operates efficiently within IDA Pro's resource constraints while maintaining optimization effectiveness.

**Sources:** [consts.hpp:10-27](), [goomba.cfg:12]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [consts.hpp](consts.hpp)
- [equiv_class.hpp](equiv_class.hpp)

</details>


This page defines key terms, jargon, abbreviations, and domain concepts specific to the gooMBA plugin codebase. Understanding these terms is crucial for comprehending the plugin's functionality and internal workings.

## MBA (Mixed Boolean-Arithmetic)
MBA refers to Mixed Boolean-Arithmetic expressions. These are mathematical expressions that combine both Boolean operations (AND, OR, XOR, NOT) and arithmetic operations (addition, subtraction, multiplication, etc.). MBA expressions are often used in obfuscation techniques to make code analysis more difficult. The gooMBA plugin's primary purpose is to simplify these complex expressions.
Sources: [README.md:3-4]()

## Microcode
In the context of gooMBA, microcode refers to the Hex-Rays Decompiler's internal intermediate representation (IR) of the program's instructions. The plugin operates on this microcode representation to perform its optimizations. The `int64_emulator_t` class and its derivatives, like `helper_emu_t`, are used to evaluate microcode instructions.
Sources: [equiv_class.hpp:61-80]()

## `minsn_t`
`minsn_t` is a structure representing a single microcode instruction within the Hex-Rays Decompiler's IR. gooMBA extensively manipulates and analyzes `minsn_t` objects to identify and simplify MBA expressions. The `equiv_class_finder_t` uses `minsn_t` objects to compute fingerprints and manage equivalence classes.
Sources: [equiv_class.hpp:18](), [equiv_class.hpp:96-98](), [equiv_class.hpp:122-124]()

## Oracle
An oracle, in gooMBA, is a pre-computed database of simplified non-linear MBA expressions. It stores mappings between complex expressions (represented by their fingerprints) and their simpler, equivalent forms. This allows gooMBA to quickly find simplifications for non-linear expressions without needing to perform complex symbolic analysis in real-time. The oracle is generated from a list of candidate expressions in `msynth` syntax.
Sources: [README.md:16-17](), [README.md:43-49]()

### Oracle Generation and Usage
The oracle is generated using scripts like `generate_oracle.sh` or `generate_oracle.bat`. The path to the generated binary oracle file is specified in `goomba.cfg` using the `MBA_ORACLE_PATH` parameter.
Sources: [README.md:46-49]()

### Oracle Structure
The oracle consists of an index (`equiv_class_idx_t`) and the serialized `minsn_t` objects. The index maps `func_fingerprint_t` to an offset within the oracle file where the corresponding `minsn_t` objects are stored.

```mermaid
graph TD
    A[Oracle File] --> B[Oracle Header]
    A --> C[Equivalence Class Index (equiv_class_idx_t)]
    A --> D[Serialized minsn_t Objects]

    C --> C1[fingerprint: func_fingerprint_t]
    C --> C2[offset: uint64_t]

    D --> D1[minsn_t 1]
    D --> D2[minsn_t 2]
    D --> D3[...]
```
Sources: [equiv_class.hpp:166-207]()

## Fingerprint (`func_fingerprint_t`)
A fingerprint is a unique identifier (`func_fingerprint_t`) computed for a given microcode instruction (`minsn_t`). It represents the "behavior" of the instruction across a set of test cases. gooMBA uses fingerprints to identify semantically equivalent expressions. The `compute_fingerprint_from_outputs` function calculates the fingerprint using the FNV-1a hash algorithm.
Sources: [equiv_class.hpp:22](), [equiv_class.hpp:32-42](), [equiv_class.hpp:96-108]()

### Fingerprint Computation
The `equiv_class_finder_t::compute_fingerprint` method evaluates a `minsn_t` against a set of `testcase_t` inputs using a `helper_emu_t`. The outputs from these evaluations form an `output_behavior_t`, which is then hashed to produce the `func_fingerprint_t`.

```mermaid
graph TD
    A[minsn_t] --> B{helper_emu_t}
    B --> C[testcase_t 1]
    B --> D[testcase_t 2]
    B --> E[...]

    C --> F[Output 1]
    D --> G[Output 2]
    E --> H[...]

    F & G & H --> I[output_behavior_t]
    I --> J{compute_fingerprint_from_outputs}
    J --> K[func_fingerprint_t]
```
Sources: [equiv_class.hpp:96-108](), [equiv_class.hpp:32-42]()

## Equivalence Class (`equiv_class_map_t`)
An equivalence class is a set of `minsn_t` objects that are semantically equivalent, meaning they produce the same output for the same inputs. In gooMBA, these classes are grouped by their `func_fingerprint_t`. The `equiv_class_map_t` stores these mappings, where the key is the fingerprint and the value is a set of `minsn_t` pointers (`minsn_set_t`).
Sources: [equiv_class.hpp:23](), [equiv_class.hpp:129-146]()

## `mop_t`
`mop_t` stands for "microcode operand type". It represents an operand within a microcode instruction (`minsn_t`). Operands can be registers, memory locations, constants, or other microcode expressions. The `var_mapping_t` maps `mop_t` objects to input indices for emulation.
Sources: [equiv_class.hpp:21](), [equiv_class.hpp:71-79]()

## `int64_emulator_t`
This is a base class for emulating microcode instructions. It provides the framework for evaluating `minsn_t` objects. The `helper_emu_t` in `equiv_class.hpp` is a specialized emulator derived from `int64_emulator_t` used for computing fingerprints.
Sources: [equiv_class.hpp:61-80]()

## `helper_emu_t`
A specialized microcode emulator used by `equiv_class_finder_t` to evaluate `minsn_t` objects against specific test cases. It handles mapping variables in the microcode to the input values provided by a `testcase_t`.
Sources: [equiv_class.hpp:61-80]()

## `testcase_t`
A `testcase_t` is a vector of `uint64` values representing a set of inputs for evaluating a microcode instruction. Multiple test cases are used to generate a fingerprint for an expression, ensuring a robust representation of its behavior.
Sources: [equiv_class.hpp:20](), [equiv_class.hpp:45-50](), [equiv_class.hpp:88-91]()

## `output_behavior_t`
This is a vector of `uint64` values, where each value is the output of a microcode instruction when evaluated with a specific `testcase_t`. The `output_behavior_t` is then used to compute the `func_fingerprint_t`.
Sources: [equiv_class.hpp:19](), [equiv_class.hpp:100-106]()

## `var_mapping_t`
A map that associates `mop_t` (microcode operands) with integer indices. This mapping is used by the `helper_emu_t` to determine which input value from a `testcase_t` corresponds to a particular operand in the microcode instruction.
Sources: [equiv_class.hpp:21](), [equiv_class.hpp:64](), [equiv_class.hpp:71-79]()

## `Z3_TIMEOUT_MS`
A constant defining the maximum amount of time (in milliseconds) that the Z3 SMT solver is allowed to take to prove any given statement during formal verification. This prevents the solver from getting stuck on overly complex problems.
Sources: [consts.hpp:13]()

## `TCS_PER_EQUIV_CLASS`
A constant specifying the number of test cases to run against each function when generating oracles. This value influences the robustness of the generated fingerprints.
Sources: [consts.hpp:17-19]()

## `CANDIDATE_EXPR_NUMINPUTS`
A constant defining the number of inputs used when evaluating functions for fingerprinting.
Sources: [consts.hpp:21]()

## `EQUIV_CLASS_MAX_CANDIDATES`
A constant that sets the maximum number of candidate expressions with the same fingerprint that gooMBA will consider for simplification.
Sources: [consts.hpp:23-24]()

## `EQUIV_CLASS_MAX_FINGERPRINTS`
A constant indicating the maximum number of fingerprints to consider for each expression being simplified. This is greater than one because gooMBA considers every possible assignment of input variables.
Sources: [consts.hpp:26-27]()