<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 2 Getting Started · fetched 2026-11-16 -->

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

