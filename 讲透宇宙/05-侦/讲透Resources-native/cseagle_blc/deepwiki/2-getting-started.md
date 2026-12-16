<!-- source: DeepWiki mcp.deepwiki.com · repo cseagle/blc · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ast.hh](ast.hh)
- [bins/win/ida75/blc.dll](bins/win/ida75/blc.dll)
- [bins/win/ida75/blc64.dll](bins/win/ida75/blc64.dll)
- [ida_minimal.hh](ida_minimal.hh)
- [ida_scope.cc](ida_scope.cc)

</details>



This guide covers the installation, configuration, and basic usage of the blc (Binary Lifting Contraption) plugin for IDA Pro. The blc plugin integrates Ghidra's decompiler engine into IDA Pro, providing C-like decompiled source code for analyzed functions across all architectures supported by both tools.

For information about the core plugin architecture and decompilation pipeline, see [Core Architecture](#3). For development and building from source, see [Development](#4).

## Installation Requirements and Dependencies

The blc plugin requires three main components to function correctly: IDA Pro installation, plugin binaries, and Ghidra processor specifications.

```mermaid
graph TB
    subgraph "Prerequisites"
        IDA["IDA Pro 7.x+"]
        GHIDRA_INSTALL["Ghidra Installation"]
    end
    
    subgraph "Plugin Components"
        BLC_BINARIES["blc Plugin Binaries<br/>(blc.dll/so/dylib)"]
        SLEIGH_FILES["Compiled SLEIGH Files<br/>(.sla files)"]
        GHIDRA_PROCESSORS["Ghidra/Processors<br/>Directory Structure"]
    end
    
    subgraph "Installation Locations"
        IDA_PLUGINS["<idadir>/plugins/"]
        GHIDRA_DIR_ENV["$GHIDRA_DIR Environment<br/>Variable"]
        PLUGIN_GHIDRA["<idadir>/plugins/Ghidra/"]
    end
    
    IDA --> IDA_PLUGINS
    BLC_BINARIES --> IDA_PLUGINS
    GHIDRA_INSTALL --> GHIDRA_PROCESSORS
    GHIDRA_PROCESSORS --> GHIDRA_DIR_ENV
    GHIDRA_PROCESSORS --> PLUGIN_GHIDRA
    GHIDRA_INSTALL --> SLEIGH_FILES
    SLEIGH_FILES --> GHIDRA_PROCESSORS
```

Sources: [README.md:75-123](), [bins/win/ida75/blc.dll:1-10](), [bins/win/ida75/blc64.dll:1-10]()

### Binary Installation

The plugin provides pre-compiled binaries for multiple platforms and IDA Pro versions. Copy the appropriate binary to your IDA Pro plugins directory:

| Platform | IDA 32-bit | IDA 64-bit | Location |
|----------|------------|------------|----------|
| Windows | `blc.dll` | `blc64.dll` | `<idadir>/plugins/` |
| Linux | `blc.so` | `blc64.so` | `<idadir>/plugins/` |
| macOS | `blc.dylib` | `blc64.dylib` | `<idadir>/idabin/plugins/` |

Available binaries support IDA Pro versions 7.0 through 8.2, located in the `bins/` directory structure organized by platform and IDA version.

Sources: [README.md:124-127](), [bins/win/ida75/](), [bins/linux/ida75/](), [bins/mac/ida75/]()

### Ghidra Dependencies Setup

The plugin requires access to Ghidra's processor specifications and compiled SLEIGH language files. Set up either through environment variable or directory copy:

**Option 1: Environment Variable (Recommended)**
```bash
export GHIDRA_DIR=/path/to/ghidra/installation
# Ensures $GHIDRA_DIR/Ghidra/Processors exists
```

**Option 2: Local Copy**
```bash
# Copy from Ghidra installation to IDA plugins directory
cp -r /path/to/ghidra/Ghidra <idadir>/plugins/
```

Sources: [README.md:81-93]()

### SLEIGH File Compilation

Ghidra uses SLEIGH language specifications (`.slaspec` files) compiled into `.sla` files for processor definitions. The plugin requires these compiled files but does not generate them automatically.

**Compile all SLEIGH files:**
```bash
cd <ghidra_installation>
# Windows
Ghidra/Features/Decompiler/os/win64/sleigh.exe -a Ghidra/Processors

# Linux/macOS  
Ghidra/Features/Decompiler/os/linux64/sleigh -a Ghidra/Processors
```

Alternatively, extract the pre-compiled files from `blc_sleigh_files.tgz` included with the plugin:
```bash
cd <idadir>/plugins
tar -xzf /path/to/blc_sleigh_files.tgz
```

Sources: [README.md:95-123]()

## Basic Usage Workflow

Once installed, the plugin integrates into IDA Pro's interface and provides decompilation capabilities through the Ghidra engine.

```mermaid
sequenceDiagram
    participant User
    participant IDA["IDA Pro Interface"]
    participant BLC["blc Plugin"]
    participant IDA_SCOPE["ida_scope"]
    participant GHIDRA["Ghidra Engine"]
    participant AST["AST Generator"]
    participant VIEWER["Source Viewer"]
    
    User->>IDA: Position cursor in function
    User->>IDA: Select Edit/Plugins/Ghidra Decompiler
    IDA->>BLC: blc_hook() event handler
    BLC->>BLC: decompile_at() function
    BLC->>GHIDRA: do_decompile() with function address
    GHIDRA->>IDA_SCOPE: ida_query() for symbols
    IDA_SCOPE->>IDA_SCOPE: Query IDA for function/symbol info
    GHIDRA->>AST: Generate XML representation
    AST->>AST: func_from_tree() conversion
    AST->>VIEWER: Display decompiled C source
    VIEWER->>User: Show interactive source window
    
    Note over User,VIEWER: User can navigate, rename symbols
    User->>VIEWER: Double-click function name
    VIEWER->>BLC: Trigger decompilation of target function
    User->>VIEWER: Press 'N' key on symbol
    VIEWER->>IDA: Rename symbol in disassembly
```

Sources: [plugin.cc](), [run.cc](), [ida_scope.cc:43-122](), [ast.hh:471-472]()

### Invoking the Decompiler

1. **Open a binary** in IDA Pro with an architecture supported by both IDA and Ghidra
2. **Position the cursor** inside the body of a function you want to decompile
3. **Select** `Edit/Plugins/Ghidra Decompiler` from the menu
4. **Wait for processing** - initial decompilation may take time as the plugin loads processor specifications

The decompiler will open a new window displaying the C-like source code generated by Ghidra's decompilation engine.

Sources: [README.md:129-142]()

### Navigation and Interaction

The decompiled source viewer provides several interactive features:

| Action | Method | Result |
|--------|--------|--------|
| **Function Navigation** | Double-click function name | Decompiles target function |
| **Data Navigation** | Double-click global variable | Jumps to symbol in IDA disassembly |
| **Back Navigation** | Press `ESC` key | Returns to previous function or closes viewer |
| **Symbol Renaming** | Press `N` key on symbol | Renames symbol in both source and disassembly |

The plugin maintains synchronization between the decompiled view and IDA's disassembly, allowing seamless navigation between high-level and low-level representations.

Sources: [README.md:135-145]()

### Symbol Management

The plugin uses the `ida_scope` class to bridge symbol information between IDA Pro and Ghidra's decompiler. When symbols are renamed in the source view using the `N` hotkey, the changes propagate back to IDA's symbol table through the `ida_scope::addSymbol()` and related methods.

Key symbol types handled include:
- **Function symbols** (`FunctionSymbol`) - Entry points and function names
- **Code labels** (`LabSymbol`) - Jump targets and local labels  
- **External references** (`ExternRefSymbol`) - Imported functions and data
- **Data symbols** (`Symbol`) - Global variables and constants

Sources: [ida_scope.cc:43-83](), [ida_scope.cc:248-255]()

## Troubleshooting Common Issues

**Plugin not appearing in menu:**
- Verify binary is in correct plugins directory for your platform
- Check IDA Pro version compatibility with available binaries
- Ensure proper file permissions on plugin binary

**Decompilation fails with processor errors:**
- Verify `GHIDRA_DIR` environment variable points to valid Ghidra installation
- Ensure SLEIGH files (`.sla`) are compiled for target architecture
- Check that `Ghidra/Processors/<arch>/data/languages/` contains `.sla` files

**Slow initial decompilation:**
- First decompilation per architecture loads processor specifications
- Subsequent decompilations of same architecture will be faster
- Consider pre-compiling all SLEIGH files to improve startup time

Sources: [README.md:95-123](), [ida_scope.cc:62-121]()

---

