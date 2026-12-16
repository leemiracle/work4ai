<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 2 Getting Started · fetched 2026-11-16 -->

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

