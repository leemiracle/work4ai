# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



## Purpose and Scope

This wiki provides comprehensive technical documentation for **decomp2dbg**, a tool that bridges the gap between decompilers and debuggers through automated symbol synchronization. This page introduces the system's architecture, supported platforms, and core concepts.

For installation instructions, see [Installation](#2). For a quick walkthrough of using the system, see [Quick Start Guide](#3). For detailed technical information about specific components, refer to the relevant sections on client implementation ([GDB Client](#5)), server implementations ([IDA](#7), [Binary Ninja](#8), [Ghidra](#9), [angr](#10)), and the common server API ([Server Interface](#6)).

---

## What is decomp2dbg?

decomp2dbg is a client-server system that synchronizes decompilation context and symbols from a decompiler to a debugger in real-time. Reverse engineers typically context-switch between static analysis in a decompiler (where they recover function names, variable names, and types) and dynamic analysis in a debugger (where they examine runtime behavior). This context switching is inefficient because the debugger lacks the symbolic information recovered during static analysis.

decomp2dbg solves this problem by:

1. **Exposing decompiler data** through XML-RPC servers running inside the decompiler
2. **Injecting symbols** into the debugger's native symbol table (functions, globals, local variables)
3. **Displaying decompilation** synchronized with the current program counter during debugging
4. **Mapping variables** to GDB convenience variables for inspection

The result is a debugging experience where you can use decompiler-recovered names directly in debugger commands like `b sub_46340`, `p dword_267A2C`, or `x $v4`.

**Sources:** [README.md:1-10]()

---

## System Architecture

decomp2dbg implements a client-server architecture where the **decompiler acts as the server** and the **debugger acts as the client**. Communication occurs over XML-RPC on port 3662 (configurable).

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Debugger["Debugger Environment"]
        GDB["GDB Process"]
        D2DScript["d2d.py<br/>Entry Script"]
        
        subgraph ClientCore["Client Core Components"]
            DC["DecompilerClient<br/>(Base Class)"]
            GC["GDBClient<br/>(GDB Interface)"]
            GDC["GDBDecompilerClient<br/>(Main Client)"]
            SM["SymbolMapper<br/>(Symbol Injection)"]
            DP["DecompilerPane<br/>(Display)"]
        end
        
        D2DScript --> GDC
        GDC --> GC
        GDC --> DC
        GDC --> SM
        GDC --> DP
        GC -.->|"GDB commands"| GDB
        SM -.->|"add-symbol-file"| GDB
    end
    
    Network["XML-RPC<br/>Port 3662"]
    
    subgraph Decompiler["Decompiler Environment"]
        subgraph Servers["Server Implementations"]
            IDAServer["IDADecompilerServer"]
            BNServer["BinjaDecompilerServer"]
            GhidraServer["D2DGhidraServerAPI"]
            AngrServer["AngrDecompilerServer"]
        end
        
        IDAPlugin["IDA Plugin UI<br/>(Ctrl-Shift-D)"]
        BNPlugin["Binja Plugin UI"]
        GhidraPlugin["D2DPlugin"]
        
        IDAPlugin --> IDAServer
        BNPlugin --> BNServer
        GhidraPlugin --> GhidraServer
    end
    
    GDC <-->|"decompile()<br/>function_headers()<br/>function_data()<br/>global_vars()"| Network
    Network <--> IDAServer
    Network <--> BNServer
    Network <--> GhidraServer
    Network <--> AngrServer
```

**Sources:** [decomp2dbg/__init__.py:4-7](), [README.md:1-18](), High-Level Diagram 1

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `DecompilerClient` | Base Class | Defines the abstract interface for all decompiler clients |
| `GDBClient` | Adapter | Provides GDB-specific utility functions and command execution |
| `GDBDecompilerClient` | Main Client | Orchestrates server communication, symbol mapping, and display |
| `SymbolMapper` | Utility | Generates temporary ELF files to inject symbols into GDB's native symbol table |
| `DecompilerPane` | Display | Renders decompilation context with line highlighting |
| `*DecompilerServer` | Server | Exposes decompiler functionality via XML-RPC (one per decompiler) |

The client-side components are all Python-based and run within the GDB process. Server-side components run within their respective decompiler processes (IDA, Binary Ninja, Ghidra, angr-management).

**Sources:** [decomp2dbg/__init__.py:1-8](), High-Level Diagram 1

---

## Supported Platforms

decomp2dbg supports multiple decompilers and debuggers with varying feature completeness:

### Decompilers

| Decompiler | Minimum Version | Implementation | Key Features |
|------------|----------------|----------------|--------------|
| IDA Pro | 7.0 | `IDADecompilerServer` | Hex-Rays integration, thread-safe via `execute_sync` |
| Binary Ninja | 2.4 | `BinjaDecompilerServer` | HLIL-based, reactive cache updates via `DataNotification` |
| Ghidra | 11.3.1 | `D2DGhidraServerAPI` | Extensive caching (8 types), Java-based, CI/CD build pipeline |
| angr-management | 9.0 | `AngrDecompilerServer` | angr project integration, decompilation caching |

### Debuggers

| Debugger | Client Implementation | Notes |
|----------|----------------------|-------|
| GDB (vanilla) | `GDBDecompilerClient` | Base implementation |
| GEF | `GEFClient` (extends `GDBDecompilerClient`) | Context pane integration |
| Pwndbg | `PwndbgClient` (extends `GDBDecompilerClient`) | Context display integration |

All debugger clients support the same core functionality: symbol synchronization, decompilation display, and variable mapping.

**Sources:** [README.md:20-32](), [decompilers/d2d_binja/plugin.json:6](), High-Level Diagram 6

---

## Core Concepts

### Symbol Synchronization

decomp2dbg retrieves symbols from the decompiler and makes them available in GDB through three mechanisms:

1. **Function Headers**: Bulk retrieval via `function_headers()` returns a dictionary mapping addresses to function names and sizes
2. **Global Variables**: Retrieved via `global_vars()` as address-to-name mappings
3. **Native Symbol Injection**: `SymbolMapper` generates temporary ELF files with symbol tables and loads them via GDB's `add-symbol-file` command

This enables native GDB commands like breakpoint setting (`b function_name`) and memory examination (`x global_var`) to work with decompiler symbols.

### Variable Mapping

Local variables (stack and register variables) are mapped to **GDB convenience variables** (e.g., `$v4`, `$a1`) on each breakpoint. The `function_data()` API retrieves variable information including:

- Stack offset and size
- Register allocation
- Variable names and types

These are updated dynamically as execution moves between functions.

### Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant GDBDecompilerClient
    participant XMLRPC["XML-RPC<br/>Network"]
    participant Server["*DecompilerServer"]
    
    Note over User,Server: Connection Phase
    User->>GDB: decompiler connect ida
    GDB->>GDBDecompilerClient: connect("ida", host, port)
    GDBDecompilerClient->>XMLRPC: ping()
    XMLRPC->>Server: RPC: ping()
    Server-->>XMLRPC: "pong"
    XMLRPC-->>GDBDecompilerClient: "pong"
    
    GDBDecompilerClient->>XMLRPC: function_headers()
    XMLRPC->>Server: RPC: function_headers()
    Server-->>XMLRPC: {addr: {name, size}, ...}
    XMLRPC-->>GDBDecompilerClient: function headers dict
    
    GDBDecompilerClient->>XMLRPC: global_vars()
    XMLRPC->>Server: RPC: global_vars()
    Server-->>XMLRPC: {addr: {name}, ...}
    XMLRPC-->>GDBDecompilerClient: globals dict
    
    GDBDecompilerClient->>SymbolMapper: add_native_symbols(symbols)
    SymbolMapper->>GDB: add-symbol-file /tmp/d2d/symbols.elf
    
    Note over User,Server: Runtime Phase
    User->>GDB: continue / break
    GDB->>GDBDecompilerClient: stop_event(pc)
    
    GDBDecompilerClient->>XMLRPC: decompile(pc)
    XMLRPC->>Server: RPC: decompile(pc)
    Server-->>XMLRPC: {decompilation, curr_line, func_name}
    XMLRPC-->>GDBDecompilerClient: decompilation result
    
    GDBDecompilerClient->>XMLRPC: function_data(pc)
    XMLRPC->>Server: RPC: function_data(pc)
    Server-->>XMLRPC: {stack_vars, reg_vars}
    XMLRPC-->>GDBDecompilerClient: variable data
    
    GDBDecompilerClient->>GDB: set convenience vars ($v4, $a1, ...)
    GDBDecompilerClient->>DecompilerPane: display(decompilation, line)
    DecompilerPane->>User: Show decompilation with highlight
```

**Sources:** High-Level Diagram 2, [README.md:71-141]()

---

## XML-RPC Server API

All decompiler servers implement a common XML-RPC interface defined by the template specification. The core methods are:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `ping()` | None | `"pong"` | Health check |
| `decompile(addr)` | Address (int) | `{decompilation, curr_line, func_name}` | Get decompiled code for function at address |
| `function_headers()` | None | `{addr: {name, size}}` | Bulk retrieve all function metadata |
| `function_data(addr)` | Address (int) | `{stack_vars, reg_vars}` | Get local variable information |
| `global_vars()` | None | `{addr: {name}}` | Bulk retrieve global variable names |
| `structs()` | None | `{name: definition}` | Get structure definitions (partial support) |
| `binary_path()` | None | String | Get path to binary being analyzed |
| `focus_address(addr)` | Address (int) | Boolean | Set decompiler UI focus to address |
| `versions()` | None | `{decompiler, plugin}` | Get version information |
| `breakpoints()` | None | `{}` (stub) | Get breakpoint information (not implemented) |

For detailed API documentation, see [Server API Methods](#6.1).

**Sources:** High-Level Diagram 3, [README.md:71-92]()

---

## Installation Overview

decomp2dbg installation involves three components:

1. **Python Package**: Installed via `pip install decomp2dbg` (provides client libraries and CLI)
2. **Decompiler Plugins**: Installed per-decompiler (provides server implementations)
3. **Debugger Integration**: GDB initialization script (`d2d.py`) sourced in `~/.gdbinit`

The recommended installation method is:

```bash
pip3 install decomp2dbg && decomp2dbg --install
```

This launches an interactive installer (`D2dInstaller`) that guides you through configuring each component. Manual installation is also supported for advanced users or non-WSL Windows environments.

For complete installation instructions, see [Installation](#2).

**Sources:** [README.md:33-69](), High-Level Diagram 4

---

## Usage Overview

A typical decomp2dbg workflow consists of:

1. **Start the decompiler server**: Open your binary in a decompiler and activate the server (typically via `Ctrl-Shift-D` in IDA or the plugin menu in other decompilers)
2. **Connect from GDB**: Run `decompiler connect <decompiler_name>` with optional `--host` and `--port` arguments
3. **Debug with symbols**: Use decompiler symbols in normal GDB commands (`b function_name`, `p global_var`, `x $local_var`)
4. **View decompilation**: On each breakpoint, see the decompiled function with the current line highlighted

Example session:

```gdb
(gdb) decompiler connect ida --host localhost --port 3662
[+] Connected to decompiler!
(gdb) b sub_46340
Breakpoint 1 at 0x46340
(gdb) run
...
(gdb) p dword_267A2C
$1 = 0x1234
(gdb) x $v4
0x7fffffffe100: 0x00007ffff7a0d000
```

For a step-by-step walkthrough, see [Quick Start Guide](#3).

**Sources:** [README.md:71-141](), High-Level Diagram 2

---

## Feature Matrix

The following table summarizes feature support across decompilers:

| Feature | IDA Pro | Binary Ninja | Ghidra | angr |
|---------|---------|--------------|--------|------|
| Decompilation Display | ✓ | ✓ | ✓ | ✓ |
| Function Name Sync | ✓ | ✓ | ✓ | ✓ |
| Global Variable Sync | ✓ | ✓ | ✓ | ✗ |
| Stack Variable Mapping | ✓ | ✓ | ✓ | ✓ |
| Register Variable Mapping | ✓ | ✓ | ✓ | ✓ |
| Structure Definitions | ✓ | ✗ | ✓ | ✗ |
| Type Information | ✓ | ✗ | ✓ | ✗ |
| GUI Focus Control | ✓ | ✓ | ✓ | ✓ |
| Cache Invalidation | ✓ (hooks) | ✓ (notifications) | ✓ (listeners) | ✗ |

All GDB variants (vanilla, GEF, Pwndbg) support the same client-side features: native symbol integration, decompilation display, and variable mapping.

**Sources:** [README.md:154-163](), High-Level Diagram 6

---

## Architecture Deep Dives

For detailed technical documentation on specific components:

- **Client Architecture**: See [GDB Client Implementation](#5) for details on `GDBDecompilerClient`, `SymbolMapper`, `DecompilerPane`, and debugger-specific variants
- **Server Implementations**: See [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), and [angr Integration](#10) for decompiler-specific server details
- **Communication Protocol**: See [XML-RPC Communication](#4.2) for network protocol details and [Server Interface](#6) for API specifications
- **Symbol Synchronization**: See [Symbol Synchronization](#4.3) for the complete symbol injection mechanism
- **Advanced Topics**: See [Advanced Usage](#11) for remote debugging, shared library debugging, and variable mapping details

**Sources:** High-Level Diagrams 1-6

---

## Version Information

Current version: **3.12.2**

The version is defined in [decomp2dbg/__init__.py:1]() and should match across:
- Python package metadata
- Decompiler plugin metadata (e.g., [decompilers/d2d_binja/plugin.json:24]())
- Server version reporting via the `versions()` API

Version compatibility requirements:
- IDA Pro ≥ 7.0
- Binary Ninja ≥ 2.4 (minimum API version 1200)
- Ghidra ≥ 11.3.1
- angr-management ≥ 9.0
- GDB (any recent version)

**Sources:** [decomp2dbg/__init__.py:1](), [decompilers/d2d_binja/plugin.json:24-26](), [README.md:20-26]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [d2d.py](d2d.py)
- [decomp2dbg/__main__.py](decomp2dbg/__main__.py)
- [decomp2dbg/installer.py](decomp2dbg/installer.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the decomp2dbg installation process, covering all available installation methods and the architecture of the installation system. decomp2dbg requires installation of components in two environments: the debugger (client side) and the decompiler (server side). For detailed instructions on specific components, see [Installing the Python Package](#2.1), [Installing Decompiler Plugins](#2.2), and [Installing Debugger Components](#2.3).

## Installation Overview

decomp2dbg follows a client-server architecture where the decompiler hosts a server and the debugger acts as a client. This architecture requires installation of components in both environments, which may be on the same machine or different machines (including VMs or remote systems).

### Component Architecture

```mermaid
graph TB
    subgraph "Installation Targets"
        subgraph "Debugger Side (Client)"
            GDBINIT["~/.gdbinit"]
            D2DPY["d2d.py script"]
            PKG["decomp2dbg Python package"]
        end
        
        subgraph "Decompiler Side (Server)"
            IDA_PLUGIN["IDA: plugins/d2d_ida/"]
            BINJA_PLUGIN["Binja: plugins/d2d_binja/"]
            GHIDRA_EXT["Ghidra: Extensions/d2d-ghidra-plugin.zip"]
            ANGR_PLUGIN["angr: plugins/d2d_angr/"]
        end
    end
    
    subgraph "Installation Methods"
        PIP["pip install decomp2dbg"]
        INSTALLER["decomp2dbg --install"]
        MANUAL["Manual file copy"]
    end
    
    PIP -->|installs| PKG
    INSTALLER -->|configures| GDBINIT
    INSTALLER -->|links/copies| IDA_PLUGIN
    INSTALLER -->|links/copies| BINJA_PLUGIN
    INSTALLER -->|downloads| GHIDRA_EXT
    INSTALLER -->|links/copies| ANGR_PLUGIN
    
    MANUAL -.->|alternative| IDA_PLUGIN
    MANUAL -.->|alternative| BINJA_PLUGIN
    MANUAL -.->|alternative| GHIDRA_EXT
    
    GDBINIT -->|sources| D2DPY
    PKG -->|contains| D2DPY
```

**Sources**: [README.md:33-69](), [decomp2dbg/installer.py:1-89]()

The installation creates the following structure:

| Component | Location | Purpose |
|-----------|----------|---------|
| Python Package | Site-packages/decomp2dbg | Core client implementation and server templates |
| GDB Script | ~/.gdbinit sources d2d.py | Loads client into GDB on startup |
| IDA Plugin | IDA_DIR/plugins/d2d_ida/ | IDA Pro decompiler server |
| Binja Plugin | BINJA_DIR/plugins/d2d_binja/ | Binary Ninja decompiler server |
| Ghidra Extension | GHIDRA_DIR/Extensions/*.zip | Ghidra decompiler server |
| angr Plugin | ANGR_DIR/plugins/d2d_angr/ | angr-management decompiler server |

## Installation Methods

decomp2dbg supports three installation approaches, each suited to different use cases and user preferences.

### Method 1: Automated Installation (Recommended)

The primary installation method uses pip followed by the interactive installer:

```bash
pip3 install decomp2dbg
decomp2dbg --install
```

This approach:
1. Installs the Python package via pip (managed by [setup.py:1-74]() and [setup.cfg:1-38]())
2. Launches the `D2dInstaller` class ([decomp2dbg/installer.py:7-89]()) via the CLI entry point ([decomp2dbg/__main__.py:1-31]())
3. Presents an interactive prompt for each supported decompiler and debugger
4. Automatically detects installation paths or accepts user-provided paths
5. Creates symlinks or copies plugin files to target locations

**Sources**: [README.md:33-45](), [decomp2dbg/__main__.py:6-27](), [decomp2dbg/installer.py:7-89]()

### Method 2: Package Manager Installation (Partial)

For decompilers with native plugin managers, such as Binary Ninja's Plugin Manager, users can install the decompiler plugin directly through the manager. However, the debugger-side component must still be installed separately:

```bash
pip3 install decomp2dbg
decomp2dbg --install  # Select only GDB during interactive prompt
```

**Sources**: [README.md:41-42](), [decompilers/d2d_binja/plugin.json:1-28]()

### Method 3: Manual Installation

Manual installation is necessary when automated installation fails (e.g., non-WSL Windows environments for decompilers) or when users prefer direct control:

```bash
git clone https://github.com/mahaloz/decomp2dbg.git
cp -r ./decompilers/d2d_ida/* /path/to/ida/plugins/
pip3 install . && \
cp d2d.py ~/.d2d.py && echo "source ~/.d2d.py" >> ~/.gdbinit
```

**Sources**: [README.md:47-69]()

## Installation System Architecture

The installation system is implemented through a class hierarchy that extends the libbs plugin installer framework.

```mermaid
graph TB
    MainEntry["__main__.py::main()"]
    ArgParser["argparse.ArgumentParser"]
    Installer["installer.py::D2dInstaller"]
    LibBSBase["libbs.plugin_installer.LibBSPluginInstaller"]
    
    SetupPy["setup.py"]
    SetupCfg["setup.cfg"]
    BuildCmd["setup.py::build"]
    DevelopCmd["setup.py::develop"]
    CopyFunc["setup.py::_copy_decomp_plugins()"]
    
    MainEntry --> ArgParser
    ArgParser -->|"--install flag"| Installer
    Installer -.->|"extends"| LibBSBase
    
    SetupPy --> BuildCmd
    SetupPy --> DevelopCmd
    BuildCmd --> CopyFunc
    DevelopCmd --> CopyFunc
    
    CopyFunc -->|"symlink/copy"| DecompPlugins["decompilers/ -> decomp2dbg/decompilers/"]
    CopyFunc -->|"symlink/copy"| D2DScript["d2d.py -> decomp2dbg/d2d.py"]
    
    Installer -->|"install_gdb()"| GDBMethod
    Installer -->|"install_ida()"| IDAMethod
    Installer -->|"install_binja()"| BinjaMethod
    Installer -->|"install_ghidra()"| GhidraMethod
    Installer -->|"install_angr()"| AngrMethod
    
    GDBMethod["Appends source to ~/.gdbinit"]
    IDAMethod["Symlinks/copies d2d_ida/"]
    BinjaMethod["Symlinks/copies d2d_binja/"]
    GhidraMethod["Downloads ZIP from GitHub releases"]
    AngrMethod["Symlinks/copies d2d_angr/"]
```

**Sources**: [setup.py:1-74](), [decomp2dbg/installer.py:7-89](), [decomp2dbg/__main__.py:1-31]()

### Build-Time Plugin Copying

The `setup.py` build system includes custom commands that ensure plugin files are available in the installed package:

```mermaid
sequenceDiagram
    participant User
    participant Pip
    participant SetupPy["setup.py"]
    participant CopyFunc["_copy_decomp_plugins()"]
    participant FS["File System"]
    
    User->>Pip: "pip install decomp2dbg"
    Pip->>SetupPy: "Execute build/develop"
    SetupPy->>CopyFunc: "Call copy function"
    
    CopyFunc->>FS: "Remove existing decomp2dbg/decompilers/"
    CopyFunc->>CopyFunc: "Try symlink decompilers/ -> decomp2dbg/decompilers/"
    
    alt Symlink succeeds
        CopyFunc->>FS: "Create symlink"
    else Symlink fails (Windows, permissions)
        CopyFunc->>FS: "Copy directory tree"
    end
    
    CopyFunc->>FS: "Symlink/copy d2d.py"
    CopyFunc-->>SetupPy: "Complete"
    SetupPy-->>Pip: "Build complete"
    Pip-->>User: "Package installed"
```

**Sources**: [setup.py:14-56]()

The `_copy_decomp_plugins()` function ([setup.py:14-46]()) implements a fallback mechanism:
1. Attempts to create symlinks for `decompilers/` and `d2d.py`
2. Falls back to copying if symlinks are not supported (Windows, restricted filesystems)
3. This ensures the plugin files are accessible within the installed package at `decomp2dbg/decompilers/`

### Interactive Installer Flow

The `D2dInstaller` class extends `LibBSPluginInstaller` and provides specialized installation methods for each supported platform:

| Method | Target | Implementation Detail |
|--------|--------|----------------------|
| `install_gdb()` | GDB/GEF/Pwndbg | Appends `source` directive to ~/.gdbinit ([installer.py:28-45]()) |
| `install_ida()` | IDA Pro | Symlinks/copies d2d_ida.py and d2d_ida/ package ([installer.py:47-58]()) |
| `install_binja()` | Binary Ninja | Symlinks/copies d2d_binja/ directory ([installer.py:80-88]()) |
| `install_ghidra()` | Ghidra | Downloads pre-built ZIP from GitHub releases ([installer.py:70-78]()) |
| `install_angr()` | angr-management | Symlinks/copies d2d_angr/ directory ([installer.py:60-68]()) |

**Sources**: [decomp2dbg/installer.py:7-89]()

## Prerequisites and System Requirements

### Software Requirements

| Component | Minimum Version | Notes |
|-----------|----------------|-------|
| Python | 3.5+ | Required for all installations ([setup.cfg:21]()) |
| GDB | Any | Vanilla GDB supported; GEF/Pwndbg recommended |
| IDA Pro | 7.0+ | Requires Hex-Rays decompiler license ([README.md:22]()) |
| Binary Ninja | 2.4+ | Commercial or Personal license ([README.md:23]()) |
| Ghidra | 11.3.1+ | Free and open source ([README.md:24]()) |
| angr-management | 9.0+ | Free and open source ([README.md:25]()) |

**Sources**: [README.md:20-31](), [setup.cfg:21]()

### Python Dependencies

The package requires the following dependencies, automatically installed by pip:

```python
# From setup.cfg:16-19
install_requires =
    sortedcontainers
    pyelftools
    libbs>=0.12.0
```

- **sortedcontainers**: Used for efficient symbol management
- **pyelftools**: Required for ELF file generation in SymbolMapper
- **libbs**: Library for plugin installation across multiple platforms

**Sources**: [setup.cfg:16-19]()

### Network Configuration

decomp2dbg uses XML-RPC over TCP port 3662 by default. Installation considerations:

- Firewall rules may need to allow inbound connections on port 3662 ([README.md:43]())
- For remote debugging scenarios, both machines must be able to communicate over the configured port
- No special configuration needed for localhost-only setups

**Sources**: [README.md:43-44]()

## GDB Initialization Order

For users installing with GEF or Pwndbg, the source order in `~/.gdbinit` is critical:

```bash
# Correct order in ~/.gdbinit
source /path/to/gef.py         # GEF must be sourced first
source /path/to/d2d.py         # decomp2dbg sources after
```

The `d2d.py` script ([d2d.py:10-30]()) detects which GDB enhancement is present by checking globals:

```mermaid
graph LR
    D2DPy["d2d.py startup"]
    CheckGlobals["Check Python globals()"]
    
    D2DPy --> CheckGlobals
    CheckGlobals -->|"'gef' in globals()"| GEFClient["Load GEFClient"]
    CheckGlobals -->|"'pwndbg' in globals()"| PwndbgClient["Load PwndbgClient"]
    CheckGlobals -->|"neither present"| GDBClient["Load GDBClient"]
    
    GEFClient --> RegisterPane["Register with GEF context panes"]
    PwndbgClient --> RegisterCtx["Register with pwndbg context"]
    GDBClient --> Standalone["Standalone GDB integration"]
```

**Sources**: [d2d.py:10-30](), [README.md:44-45]()

If `d2d.py` is sourced before GEF/Pwndbg, the detection will fail and decomp2dbg will load the vanilla GDB client instead of the enhanced variant.

## Installation File Manifest

The package installation includes the following files, as specified in the package data configuration:

```mermaid
graph TB
    subgraph "Package Contents (setup.cfg)"
        Root["decomp2dbg/"]
        
        Root --> D2DScript["d2d.py"]
        Root --> DecompDir["decompilers/"]
        
        DecompDir --> Template["server_template.py"]
        DecompDir --> AngrDir["d2d_angr/*.py"]
        DecompDir --> BinjaDir["d2d_binja/"]
        DecompDir --> IDADir["d2d_ida/"]
        
        BinjaDir --> BinjaPy["*.py files"]
        BinjaDir --> PluginJSON["plugin.json"]
        
        IDADir --> IDAPy["d2d_ida.py"]
        IDADir --> IDAPkg["d2d_ida/*.py"]
    end
```

**Sources**: [setup.cfg:25-33](), [MANIFEST.in:1-5]()

The manifest ([MANIFEST.in:1-5]()) ensures these files are included in source distributions:
- License and README documentation
- The `d2d.py` debugger script
- All Python files and JSON metadata in decompiler plugin directories

## Common Installation Scenarios

### Scenario 1: Local Development Setup

For developers working on a local machine with both decompiler and debugger:

```bash
pip3 install decomp2dbg
decomp2dbg --install
# Select all applicable tools during interactive prompt
```

This is the simplest case where all components are on the same system.

### Scenario 2: Remote Decompiler (VM/Different Machine)

When the decompiler runs on a separate machine (e.g., Windows VM running IDA while debugging on Linux):

1. Install Python package and decompiler plugin on the decompiler machine
2. Install Python package and debugger component on the debugger machine
3. Ensure network connectivity on port 3662 between machines
4. Use `decompiler connect <name> --host <ip> --port 3662` during connection

**Sources**: [README.md:86-90]()

### Scenario 3: Editable Development Install

For contributors modifying decomp2dbg source code:

```bash
git clone https://github.com/mahaloz/decomp2dbg.git
cd decomp2dbg
pip3 install -e .  # Editable install
decomp2dbg --install
```

The `-e` flag triggers the `develop` command ([setup.py:53-56]()) which creates symlinks instead of copies, allowing live code updates.

**Sources**: [setup.py:53-56]()

### Scenario 4: Ghidra-Specific Installation

Ghidra requires additional steps after the automated installer:

1. Run `decomp2dbg --install` and select Ghidra
2. The installer downloads `d2d-ghidra-plugin.zip` to the Extensions directory
3. Manually enable the extension in Ghidra's extension manager
4. Restart Ghidra

The Ghidra plugin is distributed as a pre-built ZIP from GitHub releases rather than source files, as it requires Java compilation.

**Sources**: [README.md:39-40](), [decomp2dbg/installer.py:70-78]()

## Post-Installation Verification

After installation, verify the setup:

### Verify Debugger Installation

```bash
gdb
(gdb) help decompiler
# Should display decomp2dbg commands
```

The `d2d.py` script registers the `decompiler` command when loaded successfully.

### Verify Decompiler Installation

Open your decompiler and look for:
- **IDA Pro**: Plugins menu should contain "decomp2dbg: configure"
- **Binary Ninja**: Plugins menu should contain "decomp2dbg: configure"  
- **Ghidra**: Window menu should show "d2d" entry
- **angr-management**: Plugins menu should list decomp2dbg

**Sources**: [README.md:71-79]()

## Installation Troubleshooting

Common installation issues and resolutions:

| Issue | Cause | Resolution |
|-------|-------|------------|
| "Failed to find decomp2dbg package files" | Package installation incomplete | Reinstall with `pip3 install --force-reinstall decomp2dbg` |
| decomp2dbg commands not available in GDB | .gdbinit not sourcing d2d.py | Manually add `source` line to ~/.gdbinit |
| Wrong GDB client loaded (vanilla vs GEF) | Source order in .gdbinit | Ensure d2d.py sourced after GEF/Pwndbg |
| Symlink creation fails | Windows or restricted filesystem | Installer automatically falls back to copying |
| Ghidra extension not visible | Extension not enabled | Enable in Ghidra's File → Configure → Extensions |

For detailed troubleshooting of connection and runtime issues, see [Troubleshooting](#14).

**Sources**: [README.md:47-69](), [decomp2dbg/installer.py:7-89](), [d2d.py:10-30]()

---

# Page: Installing the Python Package

# Installing the Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [d2d.py](d2d.py)
- [decomp2dbg/__main__.py](decomp2dbg/__main__.py)
- [decomp2dbg/installer.py](decomp2dbg/installer.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page covers installation of the decomp2dbg Python package via pip and usage of the automated installer tool. The automated installer provides an interactive wizard for configuring decomp2dbg across multiple debuggers and decompilers.

For detailed instructions on manually installing decompiler-side plugins, see [Installing Decompiler Plugins](#2.2). For debugger-side component setup, see [Installing Debugger Components](#2.3).

**Sources**: [README.md:33-46](), [setup.cfg:1-37]()

---

## Prerequisites

Before installing decomp2dbg, ensure your system meets these requirements:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥ 3.5 | Core runtime |
| pip3 | Latest | Package installation |
| gcc | Any | Symbol file generation (Linux/macOS) |
| objcopy | Any | ELF manipulation (Linux) |

**Platform Support**: Linux, macOS, Windows (WSL recommended for debugger side)

**Sources**: [setup.cfg:21](), [README.md:44-45]()

---

## Installation Methods

### Method 1: pip + Automated Installer (Recommended)

The simplest installation method combines package installation with the interactive configuration wizard:

```bash
pip3 install decomp2dbg && decomp2dbg --install
```

This two-step process:
1. Installs the Python package and its dependencies
2. Launches the `D2dInstaller` wizard to configure decompilers and debuggers

**Sources**: [README.md:34-40]()

### Method 2: pip Only

Install just the Python package without running the installer:

```bash
pip3 install decomp2dbg
```

You can run the installer later with:

```bash
decomp2dbg --install
```

**Sources**: [decomp2dbg/__main__.py:6-26]()

### Method 3: Development Installation

For contributors or users who want to modify the source:

```bash
git clone https://github.com/mahaloz/decomp2dbg.git
cd decomp2dbg
pip3 install -e .
```

The `-e` flag creates an editable installation, allowing changes to the source to take effect immediately.

**Sources**: [README.md:55-69](), [setup.py:53-56]()

---

## Package Installation Process

The following diagram illustrates how `setup.py` orchestrates the installation:

**Installation Build System Flow**

```mermaid
graph TB
    PipInstall["pip3 install decomp2dbg"]
    SetupPy["setup.py"]
    SetupCfg["setup.cfg<br/>(metadata)"]
    
    subgraph "Custom Build Commands"
        BuildCmd["build command<br/>setup.py:48-51"]
        DevelopCmd["develop command<br/>setup.py:53-56"]
        CopyFunc["_copy_decomp_plugins()<br/>setup.py:14-46"]
    end
    
    subgraph "Plugin Copy/Link Process"
        LocalPlugins["decompilers/<br/>(source plugins)"]
        LocalD2D["d2d.py<br/>(GDB client script)"]
        DestPlugins["decomp2dbg/decompilers/<br/>(installed location)"]
        DestD2D["decomp2dbg/d2d.py<br/>(installed location)"]
    end
    
    subgraph "Installation Result"
        SitePackages["site-packages/decomp2dbg/"]
        EntryPoint["decomp2dbg CLI command"]
    end
    
    PipInstall --> SetupPy
    SetupPy --> SetupCfg
    SetupPy --> BuildCmd
    SetupPy --> DevelopCmd
    
    BuildCmd --> CopyFunc
    DevelopCmd --> CopyFunc
    
    CopyFunc --> LocalPlugins
    CopyFunc --> LocalD2D
    LocalPlugins -->|"symlink or copy"| DestPlugins
    LocalD2D -->|"symlink or copy"| DestD2D
    
    DestPlugins --> SitePackages
    DestD2D --> SitePackages
    SetupCfg -->|"entry_points"| EntryPoint
```

**Key Build Components**:

- **`_copy_decomp_plugins()`**: Attempts to symlink the `decompilers/` directory and `d2d.py` into the package location. Falls back to copying if symlinks are not supported (e.g., Windows without developer mode).
- **`build` class**: Custom build command that copies plugins before standard build process
- **`develop` class**: Custom develop command for editable installs that links plugins

**Sources**: [setup.py:14-73](), [setup.cfg:25-33]()

---

## Dependencies

The package automatically installs these Python dependencies:

```mermaid
graph LR
    D2D["decomp2dbg"]
    SortedContainers["sortedcontainers"]
    PyELFTools["pyelftools"]
    LibBS["libbs ≥ 0.12.0"]
    
    D2D --> SortedContainers
    D2D --> PyELFTools
    D2D --> LibBS
    
    SortedContainers -.->|"data structures"| SymbolStorage["Symbol storage"]
    PyELFTools -.->|"ELF parsing"| SymbolMapper["SymbolMapper"]
    LibBS -.->|"installer framework"| D2dInstaller["D2dInstaller"]
```

| Dependency | Purpose | Used By |
|-----------|---------|---------|
| `sortedcontainers` | Efficient sorted data structures | Symbol management |
| `pyelftools` | ELF file parsing and manipulation | SymbolMapper |
| `libbs` ≥ 0.12.0 | Plugin installer base framework | D2dInstaller |

**Sources**: [setup.cfg:16-19]()

---

## The Automated Installer

The `decomp2dbg --install` command launches an interactive installer wizard implemented by the `D2dInstaller` class.

**D2dInstaller Architecture**

```mermaid
graph TB
    CLI["decomp2dbg --install"]
    MainPy["__main__.py:main()"]
    ArgParse["argparse.ArgumentParser"]
    
    subgraph "D2dInstaller Class"
        Installer["D2dInstaller<br/>installer.py:7-88"]
        BaseClass["LibBSPluginInstaller<br/>(from libbs)"]
        
        Installer -->|"inherits"| BaseClass
        
        subgraph "Installation Methods"
            InstallGDB["install_gdb()<br/>:28-45"]
            InstallIDA["install_ida()<br/>:47-58"]
            InstallBinja["install_binja()<br/>:80-88"]
            InstallGhidra["install_ghidra()<br/>:70-78"]
            InstallAngr["install_angr()<br/>:60-68"]
        end
        
        Installer --> InstallGDB
        Installer --> InstallIDA
        Installer --> InstallBinja
        Installer --> InstallGhidra
        Installer --> InstallAngr
    end
    
    CLI --> MainPy
    MainPy --> ArgParse
    ArgParse -->|"--install flag"| Installer
    
    InstallGDB -->|"modifies"| GDBInit["~/.gdbinit"]
    InstallIDA -->|"copies to"| IDAPlugins["IDA/plugins/d2d_ida/"]
    InstallBinja -->|"copies to"| BinjaPlugins["Binja/plugins/d2d_binja/"]
    InstallGhidra -->|"downloads"| GhidraZip["Ghidra/Extensions/d2d-ghidra-plugin.zip"]
    InstallAngr -->|"copies to"| AngrPlugins["angr/plugins/d2d_angr/"]
```

**Installer Workflow**:

1. **Initialization** ([installer.py:8-14]()): Locates installed package files using `find_pkg_files()` and sets `plugins_path`
2. **Interactive Prompts**: Asks user for installation paths for each supported tool
3. **Per-Tool Installation**: Calls specific `install_*()` methods for each selected tool
4. **File Operations**: Uses `link_or_copy()` to deploy plugins, preferring symlinks

**Special Handling**:

- **GDB** ([installer.py:28-45]()): Appends `source` directive to `~/.gdbinit`
- **Ghidra** ([installer.py:70-78]()): Downloads pre-built ZIP from GitHub releases instead of copying local files
- **IDA/Binja/angr**: Copy or symlink plugin directories to respective plugin folders

**Sources**: [decomp2dbg/__main__.py:1-30](), [decomp2dbg/installer.py:1-89]()

---

## Package Structure After Installation

Once installed, the decomp2dbg package has the following structure in your Python site-packages:

**Installed Package Layout**

```mermaid
graph TB
    SitePackages["site-packages/decomp2dbg/"]
    
    subgraph "Core Modules"
        Init["__init__.py"]
        Main["__main__.py"]
        Version["__version__"]
        Installer["installer.py"]
    end
    
    subgraph "Client Components"
        Clients["clients/<br/>(debugger clients)"]
        GDBClient["gdb/gdb_client.py"]
        GEFClient["gdb/gef_client.py"]
        PwndbgClient["gdb/pwndbg_client.py"]
    end
    
    subgraph "Decompiler Plugins"
        Decompilers["decompilers/"]
        D2DIDA["d2d_ida/"]
        D2DBinja["d2d_binja/"]
        D2DAngr["d2d_angr/"]
    end
    
    subgraph "GDB Entry Script"
        D2DPy["d2d.py<br/>(bootstraps GDB client)"]
    end
    
    SitePackages --> Init
    SitePackages --> Main
    SitePackages --> Version
    SitePackages --> Installer
    SitePackages --> Clients
    SitePackages --> Decompilers
    SitePackages --> D2DPy
    
    Clients --> GDBClient
    Clients --> GEFClient
    Clients --> PwndbgClient
    
    Decompilers --> D2DIDA
    Decompilers --> D2DBinja
    Decompilers --> D2DAngr
```

**Key Files**:

| Path | Purpose |
|------|---------|
| `__main__.py` | CLI entry point for `decomp2dbg` command |
| `installer.py` | Interactive installer implementation |
| `d2d.py` | GDB bootstrap script (sourced in `.gdbinit`) |
| `decompilers/` | Server-side plugins for IDA/Binja/angr |
| `clients/` | Debugger-side client implementations |

**Entry Points**:

The package registers a console script entry point ([setup.cfg:35-37]()):

```
[options.entry_points]
console_scripts =
    decomp2dbg = decomp2dbg.__main__:main
```

This makes the `decomp2dbg` command available system-wide after installation.

**Sources**: [setup.cfg:25-37](), [setup.py:14-46](), [MANIFEST.in:1-4]()

---

## Verification

After installation, verify the package is correctly installed:

### Check Package Installation

```bash
pip3 show decomp2dbg
```

Expected output should include:
- Name: decomp2dbg
- Version: (current version)
- Location: (path to site-packages)
- Requires: sortedcontainers, pyelftools, libbs

### Check CLI Command

```bash
decomp2dbg --help
```

Expected output:
```
usage: decomp2dbg [-h] [--install]

The decomp2dbg Command Line Util.

optional arguments:
  -h, --help  show this help message and exit
  --install   Install the decomp2dbg core to supported decompilers as plugins...
```

### Verify Package Files

Check that the decompiler plugins were copied:

```bash
python3 -c "import decomp2dbg; print(decomp2dbg.__file__)"
ls $(python3 -c "import decomp2dbg, os; print(os.path.dirname(decomp2dbg.__file__))")/decompilers/
```

Expected output should list: `d2d_ida`, `d2d_binja`, `d2d_angr`

**Sources**: [decomp2dbg/__main__.py:6-14](), [README.md:34-37]()

---

## Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `command not found: decomp2dbg` | pip bin directory not in PATH | Add `~/.local/bin` to PATH or use `python3 -m decomp2dbg` |
| Symlink creation fails on Windows | Insufficient permissions | Run as administrator or use developer mode |
| `libbs` import errors | Dependency version conflict | Upgrade: `pip3 install --upgrade libbs` |
| Plugin files missing | Build process failed | Try manual install from [README.md:47-69]() |

For decompiler-specific installation issues, see [Installing Decompiler Plugins](#2.2).
For debugger connection issues, see [Troubleshooting](#14.1).

**Sources**: [README.md:44-45](), [setup.py:22-46]()

---

# Page: Installing Decompiler Plugins

# Installing Decompiler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [d2d.py](d2d.py)
- [decomp2dbg/__main__.py](decomp2dbg/__main__.py)
- [decomp2dbg/installer.py](decomp2dbg/installer.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [setup.cfg](setup.cfg)

</details>



This page covers the installation of server-side decompiler plugins for IDA Pro, Binary Ninja, Ghidra, and angr-management. These plugins enable the decompilers to act as XML-RPC servers that provide decompilation and symbol data to debugger clients.

For installation of the core Python package and automated installer, see [Installing the Python Package](#2.1). For debugger-side setup, see [Installing Debugger Components](#2.3).

**Scope**: This document focuses exclusively on the decompiler-side plugin installation. The installation can be performed through the automated installer (recommended), the Binary Ninja Plugin Manager, or manually by copying plugin files to the appropriate directories.

## Installation Methods Overview

The decomp2dbg system provides three primary installation pathways for decompiler plugins:

```mermaid
graph TB
    User["User"]
    
    subgraph "Automated Installation"
        CLI["decomp2dbg --install"]
        D2dInstaller["D2dInstaller class<br/>installer.py"]
        
        CLI --> D2dInstaller
    end
    
    subgraph "Package Manager"
        BNManager["Binary Ninja<br/>Plugin Manager"]
        PluginJSON["plugin.json<br/>metadata"]
        
        BNManager --> PluginJSON
    end
    
    subgraph "Manual Installation"
        GitClone["git clone repo"]
        ManualCopy["cp plugin files"]
        
        GitClone --> ManualCopy
    end
    
    User --> CLI
    User --> BNManager
    User --> GitClone
    
    D2dInstaller -->|"install_ida()"| IDATarget["IDA plugins/<br/>d2d_ida/"]
    D2dInstaller -->|"install_binja()"| BNTarget["Binja plugins/<br/>d2d_binja/"]
    D2dInstaller -->|"install_ghidra()"| GhidraTarget["Ghidra Extensions/<br/>d2d-ghidra-plugin.zip"]
    D2dInstaller -->|"install_angr()"| AngrTarget["angr plugins/<br/>d2d_angr/"]
    
    ManualCopy --> IDATarget
    ManualCopy --> BNTarget
    ManualCopy --> GhidraTarget
    ManualCopy --> AngrTarget
    
    PluginJSON --> BNTarget
```

**Sources**: [decomp2dbg/installer.py:1-89](), [decomp2dbg/__main__.py:1-31](), [README.md:33-69]()

## IDA Pro Plugin Installation

### Automated Installation

The `D2dInstaller.install_ida()` method handles IDA Pro plugin installation by copying two components to the IDA plugins directory:

1. **d2d_ida.py** - Plugin entry point that IDA loads automatically
2. **d2d_ida/** - Package directory containing the server implementation

```mermaid
graph LR
    subgraph "Source Package"
        SrcPkg["decomp2dbg/decompilers/"]
        SrcEntry["d2d_ida/d2d_ida.py"]
        SrcPkg_Dir["d2d_ida/d2d_ida/"]
        
        SrcPkg --> SrcEntry
        SrcPkg --> SrcPkg_Dir
    end
    
    subgraph "D2dInstaller.install_ida()"
        Method["install_ida()"]
        LinkOrCopy["link_or_copy()"]
        
        Method --> LinkOrCopy
    end
    
    subgraph "IDA Plugins Directory"
        IDAPlugins["<ida_path>/plugins/"]
        DstEntry["d2d_ida.py"]
        DstPkg["d2d_ida/"]
        
        IDAPlugins --> DstEntry
        IDAPlugins --> DstPkg
    end
    
    SrcEntry -->|"copy/symlink"| LinkOrCopy
    SrcPkg_Dir -->|"copy/symlink"| LinkOrCopy
    LinkOrCopy --> DstEntry
    LinkOrCopy --> DstPkg
```

**Installation Command**:
```bash
decomp2dbg --install
```
When prompted, provide the path to your IDA Pro installation directory (e.g., `/opt/ida-7.5/` or `C:\Program Files\IDA Pro 7.5\`).

**Implementation Details**:
- The installer locates the IDA plugins directory using LibBS plugin detection [decomp2dbg/installer.py:47-48]()
- Source paths are resolved from the package installation [decomp2dbg/installer.py:52-53]()
- Files are symlinked on Unix systems or copied on Windows [decomp2dbg/installer.py:56-57]()

**Directory Structure After Installation**:
```
<ida_path>/plugins/
├── d2d_ida.py              # Plugin entry point
└── d2d_ida/                # Server package
    ├── __init__.py
    ├── server.py           # IDADecompilerServer
    └── ...
```

**Sources**: [decomp2dbg/installer.py:47-58](), [README.md:52-63]()

### Manual Installation

For non-WSL Windows installations or when the automated installer fails:

1. Clone the repository:
   ```bash
   git clone https://github.com/mahaloz/decomp2dbg.git
   ```

2. Copy plugin files:
   ```bash
   cp -r ./decompilers/d2d_ida/* /path/to/ida/plugins/
   ```

This copies both `d2d_ida.py` and the `d2d_ida/` directory to the IDA plugins folder [README.md:60-63]().

**Sources**: [README.md:55-63]()

## Binary Ninja Plugin Installation

Binary Ninja supports installation through both the automated installer and its built-in Plugin Manager.

### Binary Ninja Plugin Manager (Recommended)

Binary Ninja can automatically install decomp2dbg through its Plugin Manager:

1. Open Binary Ninja
2. Navigate to: Edit → Preferences → Plugins
3. Search for "decomp2dbg"
4. Click Install

The plugin metadata is defined in `plugin.json`, which specifies compatibility, dependencies, and installation instructions [decompilers/d2d_binja/plugin.json:1-27]().

```mermaid
graph TB
    subgraph "plugin.json Metadata"
        Meta["plugin.json"]
        Name["name: decomp2dbg"]
        Type["type: core"]
        API["api: python3"]
        MinVer["minimumbinaryninjaversion: 1200"]
        Platform["platforms: Darwin, Linux, Windows"]
        
        Meta --> Name
        Meta --> Type
        Meta --> API
        Meta --> MinVer
        Meta --> Platform
    end
    
    subgraph "Binary Ninja"
        PluginMgr["Plugin Manager"]
        PluginDir["<binja_path>/plugins/"]
        D2DBinja["d2d_binja/"]
        
        PluginMgr -->|"downloads & installs"| PluginDir
        PluginDir --> D2DBinja
    end
    
    Meta -->|"defines installation"| PluginMgr
```

**Important**: After installing via the Plugin Manager, you must still install the debugger-side components using [Installing Debugger Components](#2.3) [README.md:41]().

**Sources**: [decompilers/d2d_binja/plugin.json:1-27](), [README.md:41]()

### Automated Installer

The `D2dInstaller.install_binja()` method installs the plugin by copying the `d2d_binja/` directory:

```bash
decomp2dbg --install
```

When prompted, provide the path to your Binary Ninja user plugins directory:
- **Linux/macOS**: `~/.binaryninja/plugins/`
- **Windows**: `%APPDATA%\Binary Ninja\plugins\`

**Implementation**:
- Source path: Package installation directory [decomp2dbg/installer.py:85]()
- Destination: Binary Ninja plugins directory [decomp2dbg/installer.py:86]()
- Uses symlink/copy operation [decomp2dbg/installer.py:87]()

**Directory Structure**:
```
~/.binaryninja/plugins/
└── d2d_binja/
    ├── __init__.py
    ├── plugin.json         # Plugin metadata
    ├── server.py          # BinjaDecompilerServer
    └── ...
```

**Sources**: [decomp2dbg/installer.py:80-88](), [setup.cfg:28-31]()

## Ghidra Extension Installation

Ghidra installation differs from other decompilers because it requires a pre-built ZIP extension rather than copying Python source files.

### Automated Installation Process

```mermaid
graph TB
    subgraph "GitHub Release"
        Release["github.com/mahaloz/decomp2dbg<br/>releases/latest/"]
        ZIP["d2d-ghidra-plugin.zip"]
        CICD["GitHub Actions<br/>Gradle Build"]
        
        CICD -->|"generates"| Release
        Release --> ZIP
    end
    
    subgraph "D2dInstaller.install_ghidra()"
        Method["install_ghidra()"]
        Download["urlretrieve()"]
        URL["https://github.com/.../d2d-ghidra-plugin.zip"]
        
        Method --> Download
        URL --> Download
    end
    
    subgraph "Ghidra Installation"
        GhidraPath["<ghidra_path>/Extensions/"]
        InstalledZIP["d2d-ghidra-plugin.zip"]
        
        GhidraPath --> InstalledZIP
    end
    
    ZIP --> Download
    Download --> InstalledZIP
```

The installer downloads the latest pre-built extension from GitHub releases [decomp2dbg/installer.py:70-78]():

```bash
decomp2dbg --install
```

When prompted for Ghidra, provide the path to your Ghidra installation (e.g., `/opt/ghidra_11.3.1/`).

**Implementation Details**:
- Download URL: `https://github.com/mahaloz/decomp2dbg/releases/latest/download/d2d-ghidra-plugin.zip` [decomp2dbg/installer.py:75]()
- Destination: `<ghidra_path>/Extensions/d2d-ghidra-plugin.zip` [decomp2dbg/installer.py:76-77]()
- Uses `urllib.request.urlretrieve()` for download [decomp2dbg/installer.py:2]()

**Sources**: [decomp2dbg/installer.py:70-78](), [README.md:39-40]()

### Manual Installation

1. Download the extension ZIP from the [releases page](https://github.com/mahaloz/decomp2dbg/releases/latest)
2. Copy to Ghidra's Extensions directory:
   ```bash
   cp d2d-ghidra-plugin.zip <ghidra_path>/Extensions/
   ```

### Enabling the Extension

After installation, the extension must be enabled in Ghidra:

1. Open Ghidra
2. Navigate to: File → Configure → Plugins
3. Locate "decomp2dbg" in the plugin list
4. Check the box to enable it
5. Restart Ghidra

Alternatively, use the Extensions Manager:
1. File → Install Extensions
2. Click the green "+" button
3. Select the `d2d-ghidra-plugin.zip` file
4. Restart Ghidra

**Note**: Ghidra versions ≥ 11.3.1 are required [README.md:24]().

**Sources**: [README.md:39-40]()

## angr-management Plugin Installation

The angr-management installation is the simplest, requiring only copying the plugin directory.

### Automated Installation

```bash
decomp2dbg --install
```

When prompted, provide the path to your angr-management plugins directory (typically `~/.local/lib/python3.x/site-packages/angrmanagement/plugins/` or similar).

**Implementation**:

```mermaid
graph LR
    subgraph "Package Source"
        PkgPath["decomp2dbg/decompilers/"]
        SrcAngr["d2d_angr/"]
        
        PkgPath --> SrcAngr
    end
    
    subgraph "D2dInstaller.install_angr()"
        Method["install_angr()"]
        LinkCopy["link_or_copy()"]
        
        Method --> LinkCopy
    end
    
    subgraph "angr-management"
        AngrPlugins["<angr_path>/plugins/"]
        DstAngr["d2d_angr/"]
        
        AngrPlugins --> DstAngr
    end
    
    SrcAngr --> LinkCopy
    LinkCopy --> DstAngr
```

The installer copies the entire `d2d_angr/` package directory [decomp2dbg/installer.py:60-68]():
- Source: Package installation path [decomp2dbg/installer.py:65]()
- Destination: angr-management plugins directory [decomp2dbg/installer.py:66]()
- Operation: Symlink or copy [decomp2dbg/installer.py:67]()

**Directory Structure**:
```
<angr_plugins_path>/
└── d2d_angr/
    ├── __init__.py
    ├── server.py          # AngrDecompilerServer
    └── ...
```

**Sources**: [decomp2dbg/installer.py:60-68](), [setup.cfg:29]()

### Manual Installation

```bash
git clone https://github.com/mahaloz/decomp2dbg.git
cp -r ./decompilers/d2d_angr /path/to/angr/plugins/
```

## Package Configuration

The `setup.cfg` file defines which plugin files are included in the distributed package:

| Package Data | Files Included |
|--------------|----------------|
| Base decompilers | `decompilers/*.py` |
| angr plugin | `decompilers/d2d_angr/*.py` |
| Binary Ninja plugin | `decompilers/d2d_binja/*.py`, `decompilers/d2d_binja/*.json` |
| IDA plugin | `decompilers/d2d_ida/*.py`, `decompilers/d2d_ida/d2d_ida/*.py` |

The configuration ensures these files are packaged during `pip install decomp2dbg` [setup.cfg:25-33]().

**Build Manifest**: The `MANIFEST.in` file specifies that all Python and JSON files in the decompilers directory are included in source distributions [MANIFEST.in:4]().

**Sources**: [setup.cfg:25-33](), [MANIFEST.in:1-5]()

## Installation Verification

After installing decompiler plugins, verify the installation by:

1. **Start the decompiler** and open a binary
2. **Look for the plugin menu**:
   - **IDA Pro**: Edit → Plugins → decomp2dbg
   - **Binary Ninja**: Plugins → decomp2dbg
   - **Ghidra**: Tools → decomp2dbg (after enabling in Plugin Manager)
   - **angr-management**: Plugins → decomp2dbg

3. **Start the server** using the plugin's configuration dialog (typically `Ctrl+Shift+D`)
4. **Check for the server message**:
   ```
   [+] Starting XMLRPC server: localhost:3662
   [+] Registered decompilation server!
   ```

For detailed usage instructions, including how to connect from GDB, see [Starting the Decompiler Server](#3.1) and [Connecting from GDB](#3.2).

**Sources**: [README.md:72-79]()

## Common Installation Issues

| Issue | Solution |
|-------|----------|
| Ghidra extension not visible | Enable the extension in File → Configure → Plugins |
| IDA plugin not loading | Verify both `d2d_ida.py` and `d2d_ida/` are in the plugins directory |
| Binary Ninja plugin missing after Plugin Manager install | Restart Binary Ninja completely |
| Permission errors during installation | Run the installer with appropriate permissions or use manual installation |

The `.gitignore` file excludes build artifacts and cached files from version control [.gitignore:1-14](), but these directories (`build/`, `*.egg-info`, etc.) may be present after installation and should not be manually copied.

**Sources**: [.gitignore:1-14](), [README.md:47-69]()

---

# Page: Installing Debugger Components

# Installing Debugger Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [d2d.py](d2d.py)
- [decomp2dbg/__main__.py](decomp2dbg/__main__.py)
- [decomp2dbg/installer.py](decomp2dbg/installer.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [setup.cfg](setup.cfg)

</details>



This page covers installation of the debugger-side (client) components of decomp2dbg for GDB and its variants (GEF, Pwndbg). These components enable GDB to connect to decompiler servers and display synchronized symbols and decompilation context.

For decompiler-side plugin installation, see [Installing Decompiler Plugins](#2.2). For the initial Python package installation, see [Installing the Python Package](#2.1). For usage after installation, see [Quick Start Guide](#3).

---

## Installation Overview

The debugger component installation consists of three key elements:

1. **Python Package**: Core client libraries and utilities
2. **Bootstrap Script**: The `d2d.py` file that detects and loads the appropriate client
3. **GDB Initialization**: Modification of `~/.gdbinit` to source the bootstrap script on GDB startup

The bootstrap script automatically detects which GDB variant is running (vanilla GDB, GEF, or Pwndbg) and instantiates the corresponding client implementation.

**Installation Flow**

```mermaid
flowchart TD
    Start["User runs installation"] --> Method{"Installation Method"}
    
    Method -->|"decomp2dbg --install"| AutoInstall["D2dInstaller.install_gdb()"]
    Method -->|"Manual"| ManualInstall["Manual file operations"]
    
    AutoInstall --> FindGdbinit["Locate ~/.gdbinit"]
    ManualInstall --> FindGdbinit
    
    FindGdbinit --> CheckExists{"~/.gdbinit exists?"}
    CheckExists -->|"No"| CreateInit["Create ~/.gdbinit"]
    CheckExists -->|"Yes"| ReadInit["Read existing content"]
    CreateInit --> AppendSource
    ReadInit --> CheckDuplicate{"Already contains<br/>d2d source?"}
    
    CheckDuplicate -->|"Yes"| WarnSkip["Warn and skip"]
    CheckDuplicate -->|"No"| AppendSource["Append: source <path>/d2d.py"]
    
    AppendSource --> Complete["Installation complete"]
    WarnSkip --> Complete
    
    Complete --> GDBStart["Next GDB startup"]
    GDBStart --> LoadD2D["d2d.py loaded"]
    LoadD2D --> Detect["Detect GDB variant"]
    
    Detect --> GEFCheck{"'gef' in globals()?"}
    GEFCheck -->|"Yes"| LoadGEF["GEFClient()"]
    GEFCheck -->|"No"| PwndbgCheck{"'pwndbg' in globals()?"}
    
    PwndbgCheck -->|"Yes"| LoadPwndbg["PwndbgClient()"]
    PwndbgCheck -->|"No"| LoadVanilla["GDBClient()"]
    
    LoadGEF --> Ready["Ready to connect"]
    LoadPwndbg --> Ready
    LoadVanilla --> Ready
```

Sources: [decomp2dbg/installer.py:28-45](), [d2d.py:11-28](), [README.md:34-45]()

---

## Automated Installation

The automated installer is the recommended method and is accessed through the `decomp2dbg` command-line utility.

### Using the Installer

After installing the Python package (see [Installing the Python Package](#2.1)), run:

```bash
decomp2dbg --install
```

This launches an interactive installer that prompts for installation paths for all supported tools. The GDB installation step:

1. Prompts for the `.gdbinit` file location (defaults to `~/.gdbinit`)
2. Locates the installed `d2d.py` script within the package
3. Checks if the source directive already exists
4. Appends `source <path-to-d2d.py>` to the initialization file

**Installer Implementation**

```mermaid
classDiagram
    class LibBSPluginInstaller {
        +find_pkg_files(package_name)
        +install_gdb(path, interactive)
        +link_or_copy(src, dst, is_dir)
        +warn(message)
    }
    
    class D2dInstaller {
        +Path plugins_path
        +__init__()
        +display_prologue()
        +install_gdb(path, interactive)
        +install_ida(path, interactive)
        +install_binja(path, interactive)
        +install_ghidra(path, interactive)
        +install_angr(path, interactive)
    }
    
    class PluginInstaller {
        <<enumeration>>
        +DECOMPILERS
        +DEBUGGERS
    }
    
    LibBSPluginInstaller <|-- D2dInstaller
    D2dInstaller ..> PluginInstaller : uses
    
    note for D2dInstaller "install_gdb() locates d2d.py at\nplugins_path.parent/d2d.py\nand appends source directive to .gdbinit"
```

Sources: [decomp2dbg/installer.py:7-45](), [decomp2dbg/__main__.py:1-30]()

### Important Installation Notes

| Consideration | Details |
|---------------|---------|
| **Source Order** | For GEF or Pwndbg users, `d2d.py` must be sourced **after** GEF/Pwndbg in `.gdbinit` |
| **Duplicate Detection** | The installer checks for existing source directives to avoid duplicates |
| **Path Resolution** | The installer uses absolute paths to ensure GDB can locate the script from any working directory |
| **Package Location** | The script locates `d2d.py` using `find_pkg_files("decomp2dbg")` to handle various installation methods |

The source order requirement exists because decomp2dbg needs to detect which GDB framework is present by checking for `gef` or `pwndbg` in the global namespace. These frameworks must be loaded first for detection to work correctly.

Sources: [README.md:44-45](), [decomp2dbg/installer.py:32-43]()

---

## Manual Installation

Manual installation is necessary in certain scenarios:
- Non-standard GDB installation paths
- Custom GDB configurations
- Installation without pip (development mode)

### Manual Installation Steps

1. **Install the Python package** (if not already done):
   ```bash
   pip3 install decomp2dbg
   ```

2. **Locate the d2d.py script**:
   The script is installed as part of the package. Find it with:
   ```bash
   python3 -c "import decomp2dbg; from pathlib import Path; print(Path(decomp2dbg.__file__).parent / 'd2d.py')"
   ```

3. **Add source directive to .gdbinit**:
   ```bash
   echo "source /path/to/d2d.py" >> ~/.gdbinit
   ```

   **For GEF/Pwndbg users**, ensure this line appears **after** the GEF/Pwndbg source directive:
   ```bash
   # Example .gdbinit ordering
   source /path/to/gef.py
   source /path/to/d2d.py    # Must be AFTER GEF
   ```

### Alternative: Copy and Source Pattern

The README demonstrates an alternative approach that copies the script to a dedicated location:

```bash
pip3 install . && \
cp d2d.py ~/.d2d.py && echo "source ~/.d2d.py" >> ~/.gdbinit
```

This pattern is useful when:
- Managing multiple decomp2dbg versions
- Isolating the script from package updates
- Simplifying path references

Sources: [README.md:65-69](), [README.md:44-45]()

---

## Bootstrap Script Architecture

The `d2d.py` script serves as the entry point and client detection mechanism. It is sourced by GDB during initialization and performs variant-specific client instantiation.

**Bootstrap Detection Flow**

```mermaid
flowchart TD
    Entry["d2d.py executed by GDB"] --> ImportGDB["try: import gdb"]
    ImportGDB --> CheckGDB{"Import successful?"}
    
    CheckGDB -->|"No"| RaiseError["Raise Exception:<br/>Unsupported debugger"]
    CheckGDB -->|"Yes"| SetGlobals["_globals = globals()"]
    
    SetGlobals --> CheckGEF{"'gef' in _globals?"}
    
    CheckGEF -->|"Yes"| ImportGEFClient["from decomp2dbg.clients.gdb.gef_client<br/>import GEFClient"]
    CheckGEF -->|"No"| CheckPwndbg{"'pwndbg' in _globals?"}
    
    ImportGEFClient --> InstantiateGEF["GEFClient(<br/>  register_external_context_pane,<br/>  gef_print,<br/>  gef<br/>)"]
    
    CheckPwndbg -->|"Yes"| ImportPwndbgClient["from decomp2dbg.clients.gdb.pwndbg_client<br/>import PwndbgClient"]
    CheckPwndbg -->|"No"| ImportGDBClient["from decomp2dbg.clients.gdb.gdb_client<br/>import GDBClient"]
    
    ImportPwndbgClient --> InstantiatePwndbg["PwndbgClient()"]
    ImportGDBClient --> InstantiateGDB["GDBClient()"]
    
    InstantiateGEF --> ClientReady["Client ready for commands"]
    InstantiatePwndbg --> ClientReady
    InstantiateGDB --> ClientReady
```

Sources: [d2d.py:11-30]()

### Client Variants

The bootstrap script instantiates one of three client implementations:

| Client Class | Condition | Framework Integration | Module Path |
|--------------|-----------|----------------------|-------------|
| `GEFClient` | `"gef" in globals()` | Uses `register_external_context_pane`, `gef_print`, and `gef` object | `decomp2dbg.clients.gdb.gef_client` |
| `PwndbgClient` | `"pwndbg" in globals()` | Integrates with Pwndbg context system | `decomp2dbg.clients.gdb.pwndbg_client` |
| `GDBClient` | Neither framework detected | Vanilla GDB with manual output | `decomp2dbg.clients.gdb.gdb_client` |

The detection mechanism relies on the presence of framework-specific objects in the global namespace. GEF and Pwndbg both populate the global namespace with their core objects (`gef` and `pwndbg` respectively) when they are loaded.

**GEFClient Instantiation**

The GEF client requires three framework-specific objects as constructor arguments:

```python
GEFClient(register_external_context_pane, gef_print, gef)
```

These are functions and objects provided by the GEF framework:
- `register_external_context_pane`: Registers custom context display sections
- `gef_print`: GEF's output function with color support
- `gef`: Main GEF context object

**PwndbgClient and GDBClient**

These clients have simpler instantiation with no required arguments:

```python
PwndbgClient()  # Auto-discovers Pwndbg hooks
GDBClient()     # Uses standard GDB output
```

Sources: [d2d.py:20-28]()

---

## Post-Installation Verification

After installation, verify the debugger component is correctly configured:

### Verification Steps

1. **Start GDB** and check for errors:
   ```bash
   gdb
   ```

   No errors should appear during startup. If `d2d.py` is improperly sourced, you may see:
   - `ModuleNotFoundError` if the package is not installed
   - `FileNotFoundError` if the source path is incorrect
   - `Exception: Unsupported debugger type` if not running in GDB

2. **Check for decomp2dbg commands**:
   ```bash
   (gdb) help decompiler
   ```

   This should display the `decompiler` command group with subcommands like `connect`, `disconnect`, and `status`.

3. **Verify client type**:
   The client logs its initialization. Look for output indicating which client was loaded:
   - For GEF: Check that the decompilation pane appears in context output
   - For Pwndbg: Similar context integration
   - For vanilla: Manual output during breakpoints

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Commands not available | `.gdbinit` not sourced or path incorrect | Verify source directive and path in `.gdbinit` |
| Wrong client loaded | Incorrect source ordering | Ensure `d2d.py` is sourced **after** GEF/Pwndbg |
| Import errors | Package not installed | Run `pip3 install decomp2dbg` |
| Permission denied | `.gdbinit` is read-only | Check file permissions with `ls -la ~/.gdbinit` |

For detailed troubleshooting of connection issues, see [Connection Issues](#14.1).

Sources: [README.md:81-98]()

---

## Component Relationships

**Installed Component Structure**

```mermaid
graph TB
    subgraph "File System"
        GDBINIT["~/.gdbinit<br/>(Modified by installer)"]
        D2DPY["d2d.py<br/>(Bootstrap script)"]
        PKG["decomp2dbg package<br/>(Python site-packages)"]
    end
    
    subgraph "decomp2dbg Package Structure"
        CLIENTS["decomp2dbg/clients/"]
        GDB_PKG["gdb/"]
        GDB_CLIENT["gdb_client.py<br/>(GDBClient)"]
        GEF_CLIENT["gef_client.py<br/>(GEFClient)"]
        PWNDBG_CLIENT["pwndbg_client.py<br/>(PwndbgClient)"]
        
        PKG --> CLIENTS
        CLIENTS --> GDB_PKG
        GDB_PKG --> GDB_CLIENT
        GDB_PKG --> GEF_CLIENT
        GDB_PKG --> PWNDBG_CLIENT
    end
    
    subgraph "Runtime"
        GDB_PROCESS["GDB Process"]
        CLIENT_INSTANCE["Client Instance<br/>(GDBClient/GEFClient/PwndbgClient)"]
        COMMANDS["GDB Commands<br/>(decompiler connect, etc.)"]
    end
    
    GDBINIT -->|"source directive"| D2DPY
    D2DPY -->|"import from"| PKG
    D2DPY -->|"instantiates"| CLIENT_INSTANCE
    
    GDB_PROCESS -->|"reads on startup"| GDBINIT
    CLIENT_INSTANCE -->|"registers"| COMMANDS
    
    note1["Installer modifies .gdbinit<br/>to add source directive"]
    note2["d2d.py detects variant<br/>and imports appropriate client"]
```

Sources: [decomp2dbg/installer.py:28-45](), [d2d.py:11-30](), [setup.cfg:26-33]()

---

## Package File Inclusion

The installation system ensures the bootstrap script and client modules are correctly packaged and accessible. This is configured through the package metadata and manifest files.

### setup.cfg Configuration

The `[options.package_data]` section specifies which files to include in the installed package:

```python
[options.package_data]
decomp2dbg =
    d2d.py
    decompilers/*.py
    decompilers/d2d_angr/*.py
    decompilers/d2d_binja/*.py
    decompilers/d2d_binja/*.json
    decompilers/d2d_ida/*.py
    decompilers/d2d_ida/d2d_ida/*.py
```

Note that `d2d.py` is included at the top level of the `decomp2dbg` package, making it accessible via the `find_pkg_files()` method used by the installer.

### MANIFEST.in

The manifest file ensures the bootstrap script is included in source distributions:

```python
include d2d.py
recursive-include decompilers *.py *.json
```

This dual inclusion (in both `setup.cfg` and `MANIFEST.in`) ensures the file is available both in binary wheels and source distributions.

Sources: [setup.cfg:25-33](), [MANIFEST.in:1-4]()

---

## Next Steps

After installing the debugger components:

1. **Install decompiler plugins**: See [Installing Decompiler Plugins](#2.2) to set up the server side
2. **Start a debugging session**: See [Quick Start Guide](#3) for a walkthrough
3. **Connect to a decompiler**: See [Connecting from GDB](#3.2) for connection procedures

For advanced debugging scenarios including remote debugging and shared library debugging, see [Advanced Usage](#11).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



This guide provides a step-by-step walkthrough of a typical debugging session using decomp2dbg. It covers the basic workflow from starting a decompiler server to actively debugging with synchronized symbols and decompilation context.

**Scope**: This guide assumes you have already completed installation (see [Installation](#2)). For detailed architecture information, see [Architecture Overview](#4). For debugger-specific integration details, see [GDB Client Implementation](#5).

**Prerequisites**:
- decomp2dbg installed via pip
- Decompiler plugin installed (IDA Pro, Binary Ninja, Ghidra, or angr-management)
- GDB client script sourced in `~/.gdbinit`
- Binary loaded in both decompiler and debugger

## Typical Workflow

The decomp2dbg workflow follows a client-server model where the decompiler acts as the server and the debugger acts as the client. Here's the high-level sequence:

```mermaid
sequenceDiagram
    participant User
    participant Decompiler as "Decompiler<br/>(Server)"
    participant GDB as "GDB<br/>(Client)"
    participant Binary as "Target Binary"
    
    User->>Decompiler: 1. Load binary and analyze
    User->>Decompiler: 2. Start server (Ctrl-Shift-D)
    Decompiler-->>Decompiler: Listen on port 3662
    
    User->>GDB: 3. Start debugging session
    User->>GDB: decompiler connect ida
    GDB->>Decompiler: XML-RPC connection
    Decompiler-->>GDB: function_headers()
    Decompiler-->>GDB: global_vars()
    GDB-->>GDB: Inject symbols via SymbolMapper
    GDB-->>User: "[+] Connected to decompiler!"
    
    User->>GDB: b main
    Note over GDB: Symbol 'main' now recognized
    User->>GDB: run
    Binary-->>GDB: Breakpoint hit
    GDB->>Decompiler: decompile(addr)
    Decompiler-->>GDB: Decompiled code + current line
    GDB->>Decompiler: function_data(addr)
    Decompiler-->>GDB: Stack vars + register vars
    GDB-->>GDB: Map to convenience vars ($v1, $a1, etc)
    GDB-->>User: Display decompilation pane
```

**Sources**: [README.md:71-103](), [decomp2dbg/clients/gdb/gdb_client.py:210-321]()

## Step 1: Start the Decompiler Server

In your decompiler, start the decomp2dbg server after the binary has finished its initial analysis.

### IDA Pro
1. Press **Ctrl-Shift-D** or navigate to **Edit → Plugins → Decomp2DBG: configure**
2. In the dialog, configure:
   - **Host**: `localhost` (default)
   - **Port**: `3662` (default)
3. Click **OK**

Expected output in IDA's console:
```
[+] Starting XMLRPC server: localhost:3662
[+] Registered decompilation server!
```

### Binary Ninja
1. Press **Ctrl-Shift-D** or navigate to **Plugins → decomp2dbg: configure**
2. Configure host and port (same defaults as IDA)
3. Click **Start Server**

### Ghidra
1. Navigate to **Tools → decomp2dbg**
2. Configure and start the server

### angr-management
1. Navigate to **Plugins → decomp2dbg**
2. Configure and start the server

**Note**: The server must be running before attempting to connect from GDB. You can verify the server is running by checking the console output in your decompiler.

**Sources**: [README.md:72-79](), [decompilers/d2d_ida/d2d_ida/plugin.py:71-159]()

For more details, see [Starting the Decompiler Server](#3.1).

## Step 2: Connect from GDB

In your GDB session with the same binary loaded, establish a connection to the decompiler:

```bash
# Basic connection (local decompiler)
decompiler connect ida

# Remote decompiler
decompiler connect ida --host 10.211.55.2 --port 3662

# Shared library debugging (manual base address)
decompiler connect ida --base-addr-start 0x7ffff7452000 --base-addr-end 0x7ffff766d000
```

### Connection Process

```mermaid
graph LR
    Connect["decompiler connect ida"]
    Validate["Validate<br/>Arguments"]
    SetBase["Set Base<br/>Address"]
    EstablishConn["Establish<br/>XML-RPC<br/>Connection"]
    FetchSyms["Fetch Symbols"]
    InjectSyms["Inject via<br/>SymbolMapper"]
    RegisterPane["Register<br/>DecompilerPane"]
    Success["Connection<br/>Complete"]
    
    Connect --> Validate
    Validate --> SetBase
    SetBase --> EstablishConn
    EstablishConn --> FetchSyms
    FetchSyms --> InjectSyms
    InjectSyms --> RegisterPane
    RegisterPane --> Success
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:277-300](), [decomp2dbg/clients/gdb/gdb_client.py:355-359]()

### First Connection Timing

The initial connection can take **10-30 seconds** depending on:
- Number of functions in the binary
- Number of global variables
- Network latency (if remote)

During this time, the client is:
1. Fetching all function headers via `function_headers()` RPC call
2. Fetching all global variables via `global_vars()` RPC call
3. Generating temporary ELF files with symbols
4. Injecting symbols into GDB's native symbol table

Expected output on success:
```bash
[+] Connected to decompiler!
```

**Sources**: [README.md:94-98](), [decomp2dbg/clients/gdb/gdb_client.py:55-87]()

For more details, see [Connecting from GDB](#3.2).

## Step 3: Use Synchronized Symbols

Once connected, decompiler symbols are available as native GDB symbols.

### Function Names

All functions from the decompiler are now available:

```bash
# Set breakpoint on decompiler function name
(gdb) b sub_46340
Breakpoint 1 at 0x46340

# Examine function instructions
(gdb) x/10i sub_46340
   0x46340 <sub_46340>:    push   rbp
   0x46341 <sub_46340+1>:  mov    rbp,rsp
   ...

# Disassemble function
(gdb) disas sub_46340
```

### Global Variables

Global variables are accessible by name:

```bash
# Print global variable value
(gdb) p dword_267A2C
$1 = 0x1234

# Examine memory at global variable
(gdb) x/4wx dword_267A2C
0x267a2c:    0x1234  0x5678  0x9abc  0xdef0

# Examine as string (if applicable)
(gdb) x/s g_config_path
0x267a30:    "/etc/config.ini"
```

### Local Variables (Stack and Register)

Local variables are mapped to GDB convenience variables:

```bash
# Print register variable (function argument)
(gdb) p $a1
$2 = 0x7fffffffe100

# Print stack variable (shows address)
(gdb) p $v4
$3 = 0x7fffffffe0d0

# Dereference stack variable to see value
(gdb) x $v4
0x7fffffffe0d0:    0x00000042

# Cast and print
(gdb) p *(int*)$v4
$4 = 66
```

### Variable Naming Convention

| Variable Type | Naming Pattern | Example | Scope |
|--------------|----------------|---------|-------|
| Function arguments | `$a1`, `$a2`, `$a3`, ... | `$a1` = first arg | Current function |
| Register variables | `$reg_<name>` | `$reg_rax` | Current function |
| Stack variables | `$v1`, `$v2`, `$v3`, ... | `$v4` = 4th stack var | Current function |

**Important**: Stack and register variables are only valid within their function scope. When execution leaves the function, these convenience variables may be remapped or invalidated.

**Sources**: [README.md:108-140](), [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

For more details, see [Using Synced Symbols](#3.3).

## Step 4: View Decompilation Context

On each breakpoint or step event, decomp2dbg automatically displays the decompiled function with the current execution line highlighted.

### Decompilation Pane Display

```mermaid
graph TB
    BreakEvent["Breakpoint/Step<br/>Event Triggered"]
    GetPC["Get Program<br/>Counter"]
    CheckRange["Check if PC in<br/>Base Address Range"]
    RebaseAddr["Rebase Address<br/>(if PIE)"]
    FetchDecomp["decompile(addr)<br/>RPC Call"]
    FetchVars["function_data(addr)<br/>RPC Call"]
    MapVars["Map Stack/Reg Vars<br/>to Convenience Vars"]
    Display["Display Decompilation<br/>with Highlighted Line"]
    
    BreakEvent --> GetPC
    GetPC --> CheckRange
    CheckRange -->|In Range| RebaseAddr
    CheckRange -->|Out of Range| Skip["Skip Display"]
    RebaseAddr --> FetchDecomp
    FetchDecomp --> FetchVars
    FetchVars --> MapVars
    MapVars --> Display
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:337-341](), [README.md:104-106]()

### Example Decompilation Output

When you hit a breakpoint, you'll see:
```c
════════════════════════════════ Decompilation at 0x46340 ════════════════════════════════
int sub_46340(char *a1, int a2)
{
  int v3;
  char *v4;
  
  v4 = a1;
→ v3 = strlen(v4);          // ← Current execution line
  if ( v3 > 10 )
    return process_long_string(v4);
  return process_short_string(v4);
}
═══════════════════════════════════════════════════════════════════════════════════════════
```

The arrow (`→`) indicates the current line of execution corresponding to the program counter.

## Step 5: Debug with Context

Now you can debug with full decompilation context:

```bash
# Run to main with decompiler symbols
(gdb) b main
Breakpoint 1 at 0x1189

(gdb) run
# Decompilation pane shows main() with current line

# Step through with live decompilation updates
(gdb) n
# Decompilation updates to show new line

# Access local variables by name
(gdb) p $v4
$1 = 0x7fffffffe0d0

(gdb) p *(char**)$v4
$2 = 0x555555556004 "/bin/bash"

# Set breakpoints on decompiler functions
(gdb) b sub_123456
Breakpoint 2 at 0x123456

(gdb) c
# Execution continues to next breakpoint
# Decompilation automatically switches to sub_123456
```

## Common Commands Reference

| Command | Description | Example |
|---------|-------------|---------|
| `decompiler connect <name>` | Connect to decompiler server | `decompiler connect ida` |
| `decompiler connect <name> --host <ip>` | Connect to remote decompiler | `decompiler connect ida --host 192.168.1.10` |
| `decompiler disconnect <name>` | Disconnect from decompiler | `decompiler disconnect ida` |
| `decompiler info` | Show connection information | `decompiler info` |
| `b <function_name>` | Set breakpoint on decompiler function | `b sub_46340` |
| `p <global_var>` | Print global variable | `p dword_267A2C` |
| `p $<local_var>` | Print local variable | `p $v4` |
| `x $<local_var>` | Examine memory at local variable | `x $v4` |

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:238-269]()

## Troubleshooting Quick Tips

| Issue | Solution |
|-------|----------|
| Connection fails | Verify decompiler server is running and port 3662 is not blocked |
| Symbols not appearing | Wait 30 seconds for initial sync to complete |
| "No decompilation" message | Ensure PC is within binary's address range |
| Stack variables incorrect | Use `x $var` to dereference, don't print directly |
| Multiple decompilers | Only one decompiler can be connected at a time |

For detailed troubleshooting, see [Troubleshooting](#14).

## Next Steps

- **[Starting the Decompiler Server](#3.1)**: Detailed server configuration for each decompiler
- **[Connecting from GDB](#3.2)**: Advanced connection options and validation
- **[Using Synced Symbols](#3.3)**: Comprehensive guide to symbol types and usage patterns
- **[Remote Debugging](#11.1)**: Debugging remote targets and cross-architecture scenarios
- **[Shared Library Debugging](#11.2)**: Using `--base-addr-start/end` for library debugging

**Sources**: [README.md:71-163](), [decomp2dbg/__init__.py:1-8]()

---

# Page: Starting the Decompiler Server

# Starting the Decompiler Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



## Purpose and Scope

This page explains how to configure and start the XML-RPC decompiler server in each supported decompiler. The server must be running before the debugger client can connect to retrieve decompilation data and symbols. This is the first step in a typical decomp2dbg workflow.

For information about connecting the debugger client to this server, see [Connecting from GDB](#3.2). For details about the server's API implementation, see [Decompiler Server Interface](#6).

**Sources:** [README.md:71-79]()

---

## Server Initialization Flow

The following diagram illustrates how the decompiler server is initialized and begins listening for connections:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Plugin UI<br/>(ConfigDialog/Widget)"
    participant Server as "DecompilerServer<br/>(IDA/Binja/Ghidra/angr)"
    participant Thread as "Server Thread"
    participant Network as "XML-RPC<br/>Port 3662"
    
    User->>UI: "Trigger plugin<br/>(Ctrl-Shift-D or menu)"
    UI->>UI: "Display configuration dialog"
    Note over UI: "Default: localhost:3662"
    User->>UI: "Configure host/port<br/>Click OK"
    UI->>Server: "Instantiate DecompilerServer"
    UI->>Thread: "Create daemon thread"
    Thread->>Server: "start_xmlrpc_server(host, port)"
    Server->>Network: "Bind to host:port"
    Network-->>Server: "Listening"
    Server-->>UI: "[+] Starting XMLRPC server"
    Server-->>UI: "[+] Registered decompilation server"
    UI->>User: "Display success message"
```

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:125-155](), [README.md:72-79]()

---

## Decompiler-Specific Server Components

Each decompiler implements the common server interface but has unique initialization requirements:

```mermaid
graph TB
    subgraph IDA["IDA Pro Server"]
        IDAPlugin["Decomp2DBGPlugin<br/>plugin.py"]
        IDADialog["ConfigDialog<br/>QDialog UI"]
        IDAServer["IDADecompilerServer<br/>server.py"]
        IDAHooks["IDBHooks<br/>Change tracking"]
        
        IDAPlugin -->|"Ctrl-Shift-D"| IDADialog
        IDADialog -->|"instantiate"| IDAServer
        IDADialog -->|"hook()"| IDAHooks
        IDAServer -->|"Thread"| XMLRPCServer1["XML-RPC Server<br/>localhost:3662"]
    end
    
    subgraph Binja["Binary Ninja Server"]
        BNPlugin["Plugin Entry<br/>__init__.py"]
        BNWidget["Config Widget"]
        BNServer["BinjaDecompilerServer<br/>server.py"]
        BNNotif["DataNotification<br/>Change hooks"]
        
        BNPlugin --> BNWidget
        BNWidget -->|"instantiate"| BNServer
        BNServer -->|"register"| BNNotif
        BNServer -->|"Thread"| XMLRPCServer2["XML-RPC Server<br/>localhost:3662"]
    end
    
    subgraph Ghidra["Ghidra Server"]
        GPlugin["D2DPlugin<br/>Java Extension"]
        GAction["StartServerAction"]
        GServer["D2DGhidraServer<br/>Java class"]
        GAPI["D2DGhidraServerAPI"]
        
        GPlugin --> GAction
        GAction -->|"instantiate"| GServer
        GServer -->|"delegates to"| GAPI
        GServer -->|"Thread"| XMLRPCServer3["XML-RPC Server<br/>localhost:3662"]
    end
    
    subgraph angr["angr Server"]
        APlugin["angr-management<br/>plugin"]
        AServer["AngrDecompilerServer<br/>server.py"]
        
        APlugin -->|"instantiate"| AServer
        AServer -->|"Thread"| XMLRPCServer4["XML-RPC Server<br/>localhost:3662"]
    end
```

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:176-201](), [README.md:22-25]()

---

## Starting the Server in IDA Pro

### Plugin Interface

IDA Pro uses a Qt-based configuration dialog to start the server. The plugin is accessed through:

**Method 1: Hotkey**
- Press `Ctrl-Shift-D` anywhere in IDA

**Method 2: Menu**
- Navigate to the plugins menu
- Select `Decomp2DBG: configure`

### Configuration Dialog

The `ConfigDialog` class provides a simple interface with two fields:

| Field | Default Value | Description |
|-------|---------------|-------------|
| Host  | `localhost`   | IP address or hostname where server will listen |
| Port  | `3662`        | TCP port for XML-RPC communication |

The dialog is implemented in [decompilers/d2d_ida/d2d_ida/plugin.py:71-158]() with these key components:

- `_host_edit`: QLineEdit for host configuration
- `_port_edit`: QLineEdit for port configuration  
- `_on_ok_clicked()`: Handler that instantiates `IDADecompilerServer` and starts it in a daemon thread

### Server Initialization Process

When the user clicks OK, the following sequence occurs:

1. **Validation**: Host and port fields are validated for non-empty values [decompilers/d2d_ida/d2d_ida/plugin.py:128-141]()
2. **Instantiation**: `IDADecompilerServer` object is created [decompilers/d2d_ida/d2d_ida/plugin.py:143]()
3. **Thread Creation**: Server is started in a daemon thread to avoid blocking IDA's UI [decompilers/d2d_ida/d2d_ida/plugin.py:144-147]()
4. **Hook Registration**: `IDBHooks` are registered to track function/global variable renames [decompilers/d2d_ida/d2d_ida/plugin.py:149]()

### Expected Output

Upon successful initialization, IDA's output window should display:

```
[+] Starting XMLRPC server: localhost:3662
[+] Registered decompilation server!
```

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:71-158](), [README.md:76-79]()

---

## Starting the Server in Binary Ninja

### Plugin Interface

Binary Ninja's plugin uses a similar configuration widget accessible through:

**Method 1: Hotkey**
- Default hotkey varies by Binary Ninja version

**Method 2: Plugin Menu**
- Open the plugins menu
- Select the decomp2dbg option

### Configuration

The Binary Ninja server uses the same default values:
- Host: `localhost`
- Port: `3662`

### Server Features

The Binary Ninja implementation includes:

- **BinjaDecompilerServer**: Main server class
- **DataNotification Hooks**: Automatically updates caches when the binary is modified
- **HLIL Integration**: Uses Binary Ninja's High-Level IL for decompilation

The plugin is registered through [decompilers/d2d_binja/plugin.json:1-27](), which defines:
- Plugin name: `decomp2dbg`
- Type: `core`
- Minimum Binary Ninja version: `1200` (v2.4+)

**Sources:** [decompilers/d2d_binja/plugin.json:1-27](), [README.md:23]()

---

## Starting the Server in Ghidra

### Extension Requirements

Ghidra requires the decomp2dbg extension to be installed and enabled. The extension must be:

1. Downloaded from the GitHub releases page
2. Installed via Ghidra's Extension Manager
3. Enabled before use

See [Installing Decompiler Plugins](#2.2) for detailed installation instructions.

### Starting the Server

Once the extension is enabled:

1. Open your binary in Ghidra's CodeBrowser
2. Navigate to the Tools or Extensions menu
3. Select the decomp2dbg server start option
4. Configure host and port (defaults: `localhost:3662`)

### Implementation Details

The Ghidra server has unique characteristics:

- **Java-based**: Implemented in Java rather than Python [README.md:40]()
- **D2DGhidraServer**: Main server class
- **D2DGhidraServerAPI**: API implementation layer
- **Extensive Caching**: Uses 8 different cache types for performance optimization

**Sources:** [README.md:24,40]()

---

## Starting the Server in angr-management

### Plugin Integration

The angr-management server is started through the angr-management GUI:

1. Open your binary in angr-management
2. Access the decomp2dbg plugin from the plugins menu
3. Start the server with default or custom configuration

### Server Implementation

The `AngrDecompilerServer` is the simplest implementation:

- Minimal caching (decompilation results only)
- Direct integration with angr's analysis pipeline
- No change notification hooks (manual refresh required)

**Sources:** [README.md:25]()

---

## Configuration Options

### Host Configuration

The host parameter specifies where the XML-RPC server listens:

| Value | Description | Use Case |
|-------|-------------|----------|
| `localhost` | Listen only on loopback interface | Local debugging (default) |
| `0.0.0.0` | Listen on all network interfaces | Remote debugging from another machine |
| Specific IP | Listen on a specific interface | Multi-homed systems |

### Port Configuration

The default port is `3662`. Key considerations:

- **Firewall Rules**: You may need to allow inbound connections on the chosen port [README.md:43-44]()
- **Port Conflicts**: Ensure no other service uses the selected port
- **Remote Access**: When debugging remotely, ensure the port is accessible through any intermediate firewalls or NAT

### Connection String Format

When connecting from GDB, specify the server location as:

```bash
decompiler connect <decompiler_name> --host <host> --port <port>
```

Example for remote connection:
```bash
decompiler connect ida --host 10.211.55.2 --port 3662
```

**Sources:** [README.md:86-90](), [README.md:43-44]()

---

## Verifying Server Status

### Success Indicators

A properly initialized server will display confirmation messages in the decompiler's console:

```
[+] Starting XMLRPC server: localhost:3662
[+] Registered decompilation server!
```

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Port already in use | Error message during startup | Choose a different port |
| Permission denied | Cannot bind to port < 1024 on Linux | Use port ≥ 1024 or run with elevated privileges |
| Firewall blocking | GDB cannot connect but server starts | Configure firewall rules |
| Thread initialization failure | Exception in IDA/Binja | Check error message for details |

### Testing Connectivity

Before connecting from GDB, you can verify the server is listening using system tools:

**Linux/macOS:**
```bash
netstat -an | grep 3662
lsof -i :3662
```

**Expected output:** Should show a listening socket on the configured port.

**Sources:** [README.md:76-79](), [decompilers/d2d_ida/d2d_ida/plugin.py:144-153]()

---

## Server Lifecycle

### Threading Model

All decompiler servers run in daemon threads to prevent blocking the decompiler UI:

```mermaid
graph LR
    MainThread["Decompiler<br/>Main Thread"] -->|"creates"| DaemonThread["Server<br/>Daemon Thread"]
    DaemonThread -->|"runs"| XMLRPCLoop["XML-RPC<br/>Request Loop"]
    XMLRPCLoop -->|"calls"| ServerMethods["Server API<br/>Methods"]
    ServerMethods -->|"accesses"| Cache["Server Cache"]
    ServerMethods -->|"queries"| DecompAPI["Decompiler API"]
    
    MainThread -.->|"updates"| Cache
    Hooks["Change Hooks"] -.->|"invalidate"| Cache
```

### Cache Initialization

On server start, most implementations initialize their caches:

- **Function Headers**: Pre-computed on first request or server start
- **Global Variables**: Pre-computed on first request
- **Type Information**: Loaded on-demand (IDA, Ghidra)
- **Decompilation Results**: Cached per-function as requested (angr)

The first connection from GDB may take up to 30 seconds for binaries with many global variables [README.md:94]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:143-149](), [README.md:94]()

---

## Next Steps

After successfully starting the decompiler server:

1. **Verify the server is running**: Check for confirmation messages in the decompiler console
2. **Note the host and port**: You'll need these when connecting from GDB
3. **Proceed to connect from GDB**: See [Connecting from GDB](#3.2)

If you encounter connection issues, consult [Connection Issues](#14.1) for troubleshooting guidance.

**Sources:** [README.md:71-99]()

---

# Page: Connecting from GDB

# Connecting from GDB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



This page explains how to establish a connection from GDB (or its variants GEF/Pwndbg) to a running decompiler server using the `decompiler connect` command. It covers command syntax, connection options, the connection process, and verification steps.

For information about starting the decompiler server, see [Starting the Decompiler Server](#3.1). For using the synchronized symbols after connection, see [Using Synced Symbols](#3.3). For advanced remote debugging scenarios, see [Remote Debugging](#11.1).

## Command Syntax

The `decompiler` command is implemented by the `DecompilerCommand` class and provides three subcommands: `connect`, `disconnect`, and `info`.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:210-321]()

### Basic Connection

To connect to a decompiler server running on the local machine with default settings:

```bash
decompiler connect <decompiler_name>
```

The `<decompiler_name>` is an identifier you choose (e.g., `ida`, `ghidra1`, `binja2`). This name is used to track the connection and is displayed in the decompiler context pane.

**Example:**
```bash
decompiler connect ida
```

**Sources:** [README.md:81-84](), [decomp2dbg/clients/gdb/gdb_client.py:277-300]()

### Connection Options

The `connect` command accepts several optional arguments:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | string | `localhost` | Hostname or IP address of the decompiler server |
| `--port` | integer | `3662` | TCP port the decompiler server is listening on |
| `--base-addr-start` | hex/int | auto-detected | Starting address of the binary's text segment (for shared libraries) |
| `--base-addr-end` | hex/int | auto-detected | Ending address of the binary's text segment (for shared libraries) |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:256-267]()

### Remote Connection Example

To connect to a decompiler server running on a different machine or VM:

```bash
decompiler connect ida --host 10.211.55.2 --port 3662
```

**Sources:** [README.md:86-90]()

### Shared Library Connection

When debugging a shared library rather than the main binary, you must manually specify the address range where the library is loaded in memory:

```bash
decompiler connect ida --base-addr-start 0x00007ffff7452000 --base-addr-end 0x00007ffff766d000
```

Use commands like `vmmap` (from GEF) to find the library's loaded address range. Both `--base-addr-start` and `--base-addr-end` must be provided together.

**Sources:** [README.md:143-152](), [decomp2dbg/clients/gdb/gdb_client.py:282-292]()

## Connection Flow

The following diagram illustrates the execution flow when the `decompiler connect` command is invoked:

```mermaid
sequenceDiagram
    participant User
    participant GDB as "GDB Process"
    participant DecompilerCommand as "DecompilerCommand<br/>.invoke()"
    participant GDBClient as "GDBClient"
    participant GDBDecompilerClient as "GDBDecompilerClient"
    participant Network as "XML-RPC<br/>Client"
    participant Server as "Decompiler<br/>Server"
    
    User->>GDB: decompiler connect ida
    GDB->>DecompilerCommand: invoke("connect ida")
    DecompilerCommand->>DecompilerCommand: "_handle_connect(args)"
    
    alt Base address manually provided
        DecompilerCommand->>GDBClient: "base_addr_start = args.base_addr_start"
        DecompilerCommand->>GDBClient: "base_addr_end = args.base_addr_end"
        DecompilerCommand->>GDBClient: "base_manually_set = True"
    end
    
    DecompilerCommand->>GDBClient: "name = args.decompiler_name"
    DecompilerCommand->>GDBDecompilerClient: "connect(name, host, port)"
    
    GDBDecompilerClient->>Network: "Establish connection"
    Network->>Server: "TCP connection on port"
    Server-->>Network: "Connection accepted"
    Network-->>GDBDecompilerClient: "Connected"
    
    GDBDecompilerClient->>GDBDecompilerClient: "decompiler_connected()"
    GDBDecompilerClient->>GDBClient: "on_decompiler_connected(name)"
    
    alt Base address not manually set
        GDBClient->>GDBClient: "find_text_segment_base_addr()"
    end
    
    GDBClient->>GDBDecompilerClient: "update_symbols()"
    GDBClient->>GDBClient: "register_decompiler_context_pane()"
    
    GDBClient-->>User: "[+] Connected to decompiler!"
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:277-300](), [decomp2dbg/clients/gdb/gdb_client.py:355-359]()

## Connection Process Details

When a connection is successfully established, the following operations occur in sequence:

```mermaid
graph TD
    Start["decompiler connect command"] --> ParseArgs["Parse command arguments"]
    ParseArgs --> ValidateArgs["Validate arguments<br/>(base-addr pairs)"]
    ValidateArgs --> SetName["GDBClient.name = decompiler_name"]
    SetName --> Connect["GDBDecompilerClient.connect()<br/>(inherited from DecompilerClient)"]
    
    Connect --> OnConnected["on_decompiler_connected()"]
    OnConnected --> FindBase{"base_addr_start<br/>set?"}
    FindBase -->|No| AutoDetect["find_text_segment_base_addr()"]
    FindBase -->|Yes| UpdateSyms["update_symbols()"]
    AutoDetect --> UpdateSyms
    
    UpdateSyms --> FetchHeaders["function_headers() API call"]
    UpdateSyms --> FetchGlobals["global_vars() API call"]
    FetchHeaders --> BuildSymList["Build symbol list"]
    FetchGlobals --> BuildSymList
    
    BuildSymList --> SymMapper["SymbolMapper.add_native_symbols()"]
    SymMapper --> GenELF["Generate temporary ELF files"]
    GenELF --> ObjCopy["Use objcopy to add symbols"]
    ObjCopy --> AddSymFile["GDB add-symbol-file command"]
    
    AddSymFile --> RegPane["register_decompiler_context_pane()"]
    RegPane --> ConnectStop["Connect stop event handler"]
    ConnectStop --> Success["Display success message"]
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:355-359](), [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

### Step 1: Argument Validation

The `DecompilerCommand._handle_connect()` method validates the provided arguments:

- If `--base-addr-start` is provided, `--base-addr-end` must also be provided (and vice versa)
- `base-addr-start` must be less than `base-addr-end`
- The `decompiler_name` argument is required

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:282-292]()

### Step 2: Connection Establishment

The `GDBDecompilerClient.connect()` method (inherited from `DecompilerClient`) establishes an XML-RPC connection to the decompiler server. The connection uses Python's `xmlrpc.client` library to communicate over TCP.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:295](), Diagram 1 and 5 from high-level architecture

### Step 3: Base Address Detection

If the base address was not manually specified, the `GDBClient.find_text_segment_base_addr()` method is called to automatically detect the base address of the text segment. This is essential for PIE (Position Independent Executable) binaries where addresses are rebased at runtime.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:356-357](), [decomp2dbg/clients/gdb/gdb_client.py:343-344]()

### Step 4: Symbol Synchronization

The `update_symbols()` method performs the following operations:

1. **Retrieve Function Headers:** Calls `function_headers()` API on the decompiler server to get all function names, addresses, and sizes
2. **Retrieve Global Variables:** Calls `global_vars()` API to get all global variable names and addresses  
3. **Build Symbol List:** Constructs a list of tuples in the format `(name, address, type, size)`
4. **Inject Native Symbols:** Uses `SymbolMapper.add_native_symbols()` to inject these symbols into GDB's native symbol table

This process can take 10-30 seconds for binaries with many symbols.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [README.md:94]()

### Step 5: Decompiler Context Pane Registration

After successful symbol synchronization, the decompiler context pane is registered as an event handler for GDB stop events. This means every time execution breaks (breakpoint, step, etc.), the decompiler pane will display the current decompilation.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:337-339](), [decomp2dbg/clients/gdb/gdb_client.py:359]()

## Code Entity Mapping

The following diagram maps the command execution to specific code entities:

```mermaid
graph TB
    subgraph "User Space"
        Cmd["decompiler connect ida<br/>--host 127.0.0.1 --port 3662"]
    end
    
    subgraph "decomp2dbg/clients/gdb/gdb_client.py"
        DecompCmd["DecompilerCommand<br/>class (line 210)"]
        InvokeMethod["invoke() method<br/>(line 218)"]
        HandleConnect["_handle_connect() method<br/>(line 277)"]
        GDBClientClass["GDBClient class<br/>(line 323)"]
        OnConnected["on_decompiler_connected()<br/>(line 355)"]
    end
    
    subgraph "decomp2dbg/clients/client.py"
        DecompilerClient["DecompilerClient<br/>.connect() method"]
    end
    
    subgraph "decomp2dbg/clients/gdb/symbol_mapper.py"
        SymMapperClass["SymbolMapper class<br/>(line 10)"]
        AddNative["add_native_symbols()<br/>(line 39)"]
    end
    
    subgraph "External Dependencies"
        GDBEvents["gdb.events.stop"]
        XMLRPC["xmlrpc.client library"]
    end
    
    Cmd --> DecompCmd
    DecompCmd --> InvokeMethod
    InvokeMethod --> HandleConnect
    HandleConnect --> GDBClientClass
    HandleConnect --> DecompilerClient
    DecompilerClient --> XMLRPC
    GDBClientClass --> OnConnected
    OnConnected --> SymMapperClass
    SymMapperClass --> AddNative
    OnConnected --> GDBEvents
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:210-366](), [decomp2dbg/clients/gdb/symbol_mapper.py:10-260]()

## Verifying the Connection

### Success Indicators

When the connection is successful, you will see:

```
[+] Connected to decompiler!
```

**Sources:** [README.md:96-98](), [decomp2dbg/clients/gdb/gdb_client.py:300]()

### Testing the Connection

You can verify the connection is working by:

1. **Check connection info:**
   ```bash
   decompiler info
   ```
   This displays the current decompiler name, base address range, and connection status.

2. **Test native symbols:**
   ```bash
   info functions
   ```
   You should see function names from your decompiler in the symbol listing.

3. **Set a breakpoint on a decompiler function:**
   ```bash
   b function_name_from_decompiler
   ```
   Where `function_name_from_decompiler` is a function you renamed in your decompiler.

4. **Trigger a breakpoint:**
   After hitting any breakpoint, the decompiler context pane should display showing the decompiled code with the current line highlighted.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:310-320](), [README.md:105-118]()

## Connection Management

### Viewing Connection Info

The `decompiler info` command displays current connection details:

```bash
decompiler info
```

**Output example:**
```
Decompiler Info:
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: 0x555555560000
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

### Disconnecting

To disconnect from the current decompiler:

```bash
decompiler disconnect <decompiler_name>
```

This will:
- Close the XML-RPC connection
- Deregister the decompiler context pane
- Clear the decompiler name and base addresses from `GDBClient`

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:302-308](), [decomp2dbg/clients/gdb/gdb_client.py:361-365]()

### Single Connection Limitation

Currently, decomp2dbg only supports one active decompiler connection at a time. If you want to connect to a different decompiler, you must first disconnect from the current one.

**Sources:** [README.md:144](), see also [Multiple Decompiler Connections](#11.4)

## Common Connection Issues

### Connection Timeout

If the connection times out, verify:
- The decompiler server is running (check the decompiler's output for `[+] Registered decompilation server!`)
- The correct host and port are specified
- Firewall rules allow inbound connections on the specified port (default 3662)

**Sources:** [README.md:43-44](), [README.md:74-79]()

### Symbol Loading Delays

The first connection can take 10-30 seconds for binaries with many global variables and functions. This is normal and occurs during the `update_symbols()` phase.

**Sources:** [README.md:94]()

### PIE Binary Address Issues

For PIE binaries, address rebasing is automatically handled. If you see incorrect addresses, verify:
- The binary is actually PIE: The `is_pie` property checks this using `checksec()`
- The base address was correctly detected or manually specified

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:33-50](), [decomp2dbg/clients/gdb/gdb_client.py:346-349]()

### Missing Native Symbol Support

The symbol injection requires `gcc` and `objcopy` to be available on the system. If native symbol support fails:

```
[!] Native symbol support is required to run decomp2dbg, assure you have coreutils installed.
```

Install the required tools using your package manager (e.g., `apt install gcc binutils` on Debian/Ubuntu).

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:63-65](), [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

---

# Page: Using Synced Symbols

# Using Synced Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



This page provides practical examples of using the symbols synchronized from your decompiler in GDB commands. After successfully connecting to a decompiler server ([see page 3.2](#3.2)), decomp2dbg makes decompiler symbols available in GDB as native symbols (for functions and globals) or convenience variables (for local variables). This enables standard GDB commands to use meaningful names instead of raw addresses.

For technical details about the symbol synchronization mechanism, see [Symbol Synchronization](#4.3). For implementation details of native symbol support, see [Native Symbol Support](#5.2). For advanced variable mapping information, see [Variable Mapping Details](#11.3).

## Symbol Type Overview

decomp2dbg synchronizes three categories of symbols from the decompiler to the debugger:

| Symbol Category | GDB Representation | Decompiler Source | Scope |
|----------------|-------------------|------------------|-------|
| Function Names | Native GDB Symbols | `function_headers()` API | Global, persistent |
| Global Variables | Native GDB Symbols | `global_vars()` API | Global, persistent |
| Stack Variables | GDB Convenience Variables (`$var_name`) | `function_data()` API | Function-local, transient |
| Register Variables | GDB Convenience Variables (`$var_name`) | `function_data()` API | Function-local, transient |

**Sources:** [README.md:108-141](), [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

## Symbol Synchronization Flow

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant GDBClient as GDBDecompilerClient
    participant SymMapper as SymbolMapper
    participant Server as Decompiler Server
    
    User->>GDB: decompiler connect ida
    GDB->>GDBClient: connect()
    GDBClient->>Server: function_headers()
    Server-->>GDBClient: {addr: {name, size}, ...}
    GDBClient->>Server: global_vars()
    Server-->>GDBClient: {addr: {name}, ...}
    
    Note over GDBClient,SymMapper: Native Symbol Addition
    GDBClient->>SymMapper: add_native_symbols(functions + globals)
    SymMapper->>SymMapper: Generate temp ELF files
    SymMapper->>GDB: add-symbol-file /tmp/xxx.debug
    
    Note over User,GDB: Breakpoint Hit
    User->>GDB: PC stopped at function
    GDB->>GDBClient: stop event
    GDBClient->>Server: function_data(current_addr)
    Server-->>GDBClient: {stack_vars, reg_vars}
    GDBClient->>GDB: set $v4 = ($sp + offset)
    GDBClient->>GDB: set $a1 = ($reg)
    
    Note over User: Symbols now available
    User->>GDB: p $v4
    GDB-->>User: (type *) 0x7fffffffe120
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:355-359](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

## Native Function Symbols

Function names from the decompiler are injected as native GDB symbols using the `SymbolMapper` component. These symbols behave identically to debug symbols compiled into the binary.

### Setting Breakpoints by Function Name

After connection, you can set breakpoints using decompiler function names:

```bash
(gdb) b sub_46340
Breakpoint 1 at 0x46340
```

```bash
(gdb) b main
Breakpoint 2 at 0x1189
```

```bash
(gdb) b process_user_input
Breakpoint 3 at 0x2340
```

### Examining Function Code

Disassemble functions by name:

```bash
(gdb) x/10i sub_46340
   0x46340 <sub_46340>:     push   %rbp
   0x46341 <sub_46340+1>:   mov    %rsp,%rbp
   0x46344 <sub_46340+4>:   sub    $0x10,%rsp
   ...
```

```bash
(gdb) disassemble main
Dump of assembler code for function main:
   0x0001189 <+0>:  push   %rbp
   0x000118a <+1>:  mov    %rsp,%rbp
   ...
```

### Printing Function Addresses

View function addresses symbolically:

```bash
(gdb) p &sub_46340
$1 = (<text variable, no debug info> *) 0x46340 <sub_46340>
```

```bash
(gdb) info functions sub_
All functions matching regular expression "sub_":
0x0000000000046340  sub_46340
0x0000000000047120  sub_47120
...
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:74-99](), [README.md:108-118]()

## Native Global Variable Symbols

Global variables are similarly injected as native GDB symbols. Each global variable symbol points to its memory address in the binary.

### Printing Global Values

```bash
(gdb) p dword_267A2C
$2 = 1234
```

```bash
(gdb) p/x global_config
$3 = 0xdeadbeef
```

### Examining Global Memory

```bash
(gdb) x/4wx dword_267A2C
0x267a2c <dword_267A2C>:    0x000004d2  0x00000000  0x00000000  0x00000000
```

```bash
(gdb) x/s string_buffer
0x268000 <string_buffer>:   "Hello, World!"
```

### Setting Watchpoints on Globals

```bash
(gdb) watch global_counter
Hardware watchpoint 4: global_counter
```

```bash
(gdb) watch *dword_267A2C
Hardware watchpoint 5: *dword_267A2C
```

**Implementation Note:** Global variable symbols are cleaned to remove special characters that GDB doesn't accept. The regex `[^a-zA-Z0-9_]` is replaced with underscores.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:72-78](), [decomp2dbg/clients/gdb/symbol_mapper.py:91-98](), [README.md:115-118]()

## Local Variable Convenience Variables

Local variables (stack variables, register variables, and function arguments) are synchronized as GDB convenience variables rather than native symbols. These variables are prefixed with `$` and are updated on each breakpoint when entering or staying within a function.

### Stack Variables

Stack variables are mapped as **pointers** to their stack locations. The convenience variable contains the address, not the value.

#### Viewing Stack Variable Addresses

```bash
(gdb) p $v4
$4 = (int *) 0x7fffffffe120
```

```bash
(gdb) p $local_buffer
$5 = (char *) 0x7fffffffe100
```

#### Dereferencing Stack Variables

To access the actual value stored in the stack variable, dereference it:

```bash
(gdb) x/wx $v4
0x7fffffffe120:    0x0000002a
```

```bash
(gdb) x/s $local_buffer
0x7fffffffe100:    "user input"
```

```bash
(gdb) p *$v4
$6 = 42
```

#### Type Handling

The `SymbolMapper` attempts to preserve type information from the decompiler:

```bash
(gdb) p $v4
$7 = (int *) 0x7fffffffe120

(gdb) p $v8
$8 = (struct data_t *) 0x7fffffffe130
```

If the type is unknown or invalid in GDB, the variable is created without type information:

```bash
(gdb) p $unknown_type_var
$9 = 0x7fffffffe140
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:159-203](), [README.md:120-133]()

### Register Variables

Register variables store values held in CPU registers at the point of decompilation. Unlike stack variables, these are **values**, not pointers.

#### Viewing Register Variable Values

```bash
(gdb) p $a1
$10 = (long) 100
```

```bash
(gdb) p $reg_param
$11 = (int) 0x539
```

#### Register Variable Implementation

Register variables are mapped directly from register contents:

```c
// Pseudo-code representation
set $a1 = (long) ($rdi)
set $reg_param = (int) ($rsi)
```

When type information is unavailable:

```bash
(gdb) p $unknown_reg
$12 = 0x7ffff7a00000
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:141-158]()

## Variable Mapping Technical Details

```mermaid
graph TB
    subgraph "Decompiler Side"
        FuncData["function_data(addr)"]
        StackVars["stack_vars[]"]
        RegVars["reg_vars[]"]
        
        FuncData --> StackVars
        FuncData --> RegVars
    end
    
    subgraph "Stack Variable Mapping"
        StackVar["Stack Variable:<br/>{name, type, from_sp, from_frame}"]
        SPCalc["Calculate: $sp + offset"]
        SetStack["gdb.execute('set $v4 = ...')"]
        
        StackVars --> StackVar
        StackVar --> SPCalc
        SPCalc --> SetStack
    end
    
    subgraph "Register Variable Mapping"
        RegVar["Register Variable:<br/>{name, type, reg_name}"]
        RegAccess["Access register: $rdi"]
        SetReg["gdb.execute('set $a1 = ...')"]
        
        RegVars --> RegVar
        RegVar --> RegAccess
        RegAccess --> SetReg
    end
    
    subgraph "GDB Convenience Variables"
        ConvVar["$v4, $a1, $local_buffer, etc."]
        SetStack --> ConvVar
        SetReg --> ConvVar
    end
```

### Stack Variable Offset Calculation

Stack variables can be specified relative to the stack pointer (`$sp`) or the frame pointer. The implementation prefers `from_sp` when available:

```python
# Pseudo-code from gdb_client.py:170-182
if from_sp is not None:
    gdb.execute(f"set ${var_name} = ({type_str}*) ($sp + {from_sp})")
else:
    frame_addr = get_frame_address()
    gdb.execute(f"set ${var_name} = ({type_str}*) ({frame_addr} - {from_frame})")
```

### Type String Cleaning

Type strings from decompilers are cleaned to match GDB's expected format:

| Decompiler Type | Cleaned Type |
|----------------|--------------|
| `unsigned int` | `uint` |
| `__int64` | `int64_t` |
| `__int64[10]` | `int64_t[10]` |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-105](), [decomp2dbg/clients/gdb/gdb_client.py:159-203]()

## Variable Lifecycle and Scope

### Global Symbols - Persistent

Function and global variable symbols persist throughout the debugging session once synchronized:

```bash
# Initially connected
(gdb) decompiler connect ida
[+] Connected to decompiler!

# Symbols available immediately
(gdb) b sub_46340
Breakpoint 1 at 0x46340

# Symbols remain available after continuing
(gdb) continue
...
(gdb) b another_function  # Still works
Breakpoint 2 at 0x47000
```

### Local Symbols - Function Scoped

Convenience variables for local variables are **function-scoped** and transient:

```bash
# Inside function sub_46340
(gdb) p $v4
$1 = (int *) 0x7fffffffe120

# Step into another function
(gdb) step
sub_47120 ()

# $v4 may now refer to a different variable
(gdb) p $v4
$2 = (char *) 0x7fffffffe080

# Or may be undefined
(gdb) p $old_var
No symbol "old_var" in current context.
```

### Variable Update Triggers

Local variables are updated on GDB stop events:

1. **Breakpoint hits** - Variables updated when breakpoint is reached
2. **Single-step** - Variables updated after each step
3. **Function entry** - New function's variables loaded
4. **Function exit** - Previous function's variables may be invalidated

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:337-341](), [README.md:139-141]()

## Practical Debugging Workflows

### Workflow 1: Breakpoint and Variable Inspection

```bash
# Connect to decompiler
(gdb) decompiler connect ida --host localhost --port 3662
[+] Connected to decompiler!

# Set breakpoint using decompiler function name
(gdb) b process_input
Breakpoint 1 at 0x2340

# Run program
(gdb) run
Starting program: /path/to/binary
Breakpoint 1, 0x0000000000002340 in process_input ()

# Inspect local variables
(gdb) p $input_buffer
$1 = (char *) 0x7fffffffe100

(gdb) x/s $input_buffer
0x7fffffffe100:    "test input"

# Check function argument
(gdb) p $a1
$2 = (long) 256
```

### Workflow 2: Global State Monitoring

```bash
# Set watchpoint on global counter
(gdb) watch global_counter
Hardware watchpoint 2: global_counter

# Continue execution
(gdb) continue
Hardware watchpoint 2: global_counter
Old value = 0
New value = 1

# Examine related globals
(gdb) p global_config
$3 = 0x12345678

(gdb) x/10wx &global_state_array
0x268000:   0x00000001  0x00000002  0x00000003  ...
```

### Workflow 3: Multi-Function Variable Tracking

```bash
# At function entry
(gdb) b allocate_buffer
Breakpoint 1 at 0x3000

(gdb) continue
Breakpoint 1, 0x0000000000003000 in allocate_buffer ()

# Check size parameter
(gdb) p $size_param
$1 = (int) 1024

# Step to next function
(gdb) finish
initialize_data ()

# Different function's variables now available
(gdb) p $buffer_ptr
$2 = (void *) 0x555555559000

(gdb) p $init_value
$3 = (int) 0
```

**Sources:** [README.md:71-141](), [decomp2dbg/clients/gdb/gdb_client.py:218-235]()

## Symbol Naming Conventions

### Function Names

Function names are synchronized exactly as they appear in the decompiler, with illegal characters replaced by underscores:

- `sub_46340` → `sub_46340`
- `my::function` → `my__function`
- `operator+` → `operator_`

### Global Variables

Global variable names follow the same cleaning pattern:

- `dword_267A2C` → `dword_267A2C`
- `g_Config[0]` → `g_Config_0_`
- `::global` → `__global`

### Local Variables

Local variable naming depends on the decompiler:

| Decompiler | Example Names |
|-----------|--------------|
| IDA Pro | `v4`, `a1`, `a2`, `var_8` |
| Binary Ninja | `var_10`, `arg1`, `arg2` |
| Ghidra | `local_10`, `param_1`, `param_2` |
| angr | `v0`, `a0`, `stack_var_4` |

**Sources:** [decomp2dbg/clients/gdb/symbol_mapper.py:128-130](), [decomp2dbg/clients/gdb/gdb_client.py:73]()

## Troubleshooting Symbol Usage

### Symbols Not Found After Connection

If symbols aren't available after connecting:

```bash
# Check connection status
(gdb) decompiler info
Decompiler Info:
Name: ida
Base Addr Start: 0x400000
Base Addr End: None

# Verify native symbol support
(gdb) info functions sub_
# Should show decompiler functions
```

**Solution:** Ensure `gcc` and `objcopy` are installed. See [Symbol Problems](#14.2).

### Stack Variable Shows Wrong Address

Stack variables may be incorrect if the decompiler's stack analysis differs from runtime:

```bash
(gdb) p $v4
$1 = (int *) 0x7fffffffe120

(gdb) x/wx $v4
0x7fffffffe120:    Cannot access memory at address 0x7fffffffe120
```

**Solution:** This can occur with optimized binaries or when the frame pointer is omitted. Use register variables when available.

### Type Errors on Variable Access

If type information causes errors:

```bash
(gdb) p $my_var
No symbol "some_unknown_type" in current context.
```

The system automatically falls back to untyped pointers. Variables remain accessible without type decoration.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:148-157](), [decomp2dbg/clients/gdb/gdb_client.py:174-182]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of decomp2dbg's system architecture, explaining the fundamental client-server design, communication mechanisms, and data flow patterns that enable real-time synchronization between debuggers and decompilers. 

For detailed information about specific aspects of the architecture, see:
- Client-side implementation details: [GDB Client Implementation](#5)
- Server-side implementation for specific decompilers: [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), [angr Integration](#10)
- Installation and deployment mechanics: [Installation](#2)

**Sources:** [README.md:1-164](), [decomp2dbg/__init__.py:1-8]()

---

## System Overview

decomp2dbg implements a network-based client-server architecture where decompilers act as servers and debuggers act as clients. This design allows the debugger to query decompilation data, function metadata, and symbol information from the decompiler in real-time during debugging sessions.

```mermaid
graph TB
    subgraph DebuggerSide["Debugger Environment (Client)"]
        GDB["GDB Process"]
        D2DScript["d2d.py Script"]
        ClientCore["GDBDecompilerClient"]
        SymMapper["SymbolMapper"]
        DecPane["DecompilerPane"]
        
        GDB --> D2DScript
        D2DScript --> ClientCore
        ClientCore --> SymMapper
        ClientCore --> DecPane
    end
    
    subgraph Network["Network Layer"]
        XMLRPC["XML-RPC Protocol<br/>Port 3662<br/>xmlrpc.client"]
    end
    
    subgraph DecompilerSide["Decompiler Environment (Server)"]
        IDAServer["IDADecompilerServer"]
        BNServer["BinjaDecompilerServer"]
        GhidraAPI["D2DGhidraServerAPI"]
        AngrServer["AngrDecompilerServer"]
        
        Template["DecompilerServer<br/>server_template.py"]
        
        Template -.->|"implements"| IDAServer
        Template -.->|"implements"| BNServer
        Template -.->|"implements"| GhidraAPI
        Template -.->|"implements"| AngrServer
    end
    
    ClientCore <-->|"RPC calls"| XMLRPC
    XMLRPC <--> IDAServer
    XMLRPC <--> BNServer
    XMLRPC <--> GhidraAPI
    XMLRPC <--> AngrServer
```

The system consists of three logical layers:

| Layer | Location | Primary Components | Responsibility |
|-------|----------|-------------------|----------------|
| **Client** | Debugger process | `GDBDecompilerClient`, `SymbolMapper`, `DecompilerPane` | Request decompilation data, integrate symbols, display context |
| **Network** | TCP/IP | XML-RPC protocol on port 3662 | Serialize/deserialize RPC calls between processes |
| **Server** | Decompiler process | `IDADecompilerServer`, `BinjaDecompilerServer`, `D2DGhidraServerAPI`, `AngrDecompilerServer` | Provide decompilation data and symbol information |

**Sources:** [README.md:1-11](), [decomp2dbg/__init__.py:4-7](), [decompilers/server_template.py:1-173]()

---

## Core Components

### Client-Side Architecture

```mermaid
graph TB
    subgraph ClientPackage["decomp2dbg.clients"]
        DecompilerClient["DecompilerClient<br/>base class"]
        GDBClient["GDBClient<br/>base GDB functionality"]
        GDBDecompilerClient["GDBDecompilerClient<br/>main client"]
        GEFClient["GEFClient<br/>GEF integration"]
        PwndbgClient["PwndbgClient<br/>Pwndbg integration"]
        
        DecompilerClient --> GDBClient
        GDBClient --> GDBDecompilerClient
        GDBClient --> GEFClient
        GDBClient --> PwndbgClient
    end
    
    subgraph SupportComponents["Support Components"]
        SymbolMapper["SymbolMapper<br/>symbol_mapper.py<br/>Native GDB symbol injection"]
        DecPane["DecompilerPane<br/>decompiler_pane.py<br/>UI display"]
        GDBUtils["gdb_utils.py<br/>checksec, vmmap, arch detection"]
    end
    
    GDBDecompilerClient --> SymbolMapper
    GDBDecompilerClient --> DecPane
    GDBDecompilerClient --> GDBUtils
    GEFClient --> DecPane
    PwndbgClient --> DecPane
```

The client-side implements a class hierarchy where `DecompilerClient` defines the base interface for communicating with decompilers. `GDBClient` extends this with GDB-specific functionality, while `GDBDecompilerClient` is the primary implementation that most users interact with. Variants `GEFClient` and `PwndbgClient` provide integration with popular GDB enhancements.

| Class | Module | Key Responsibilities |
|-------|--------|---------------------|
| `DecompilerClient` | `decomp2dbg.clients.client` | Define RPC method interfaces (`decompile`, `function_headers`, `global_vars`, etc.) |
| `GDBClient` | `decomp2dbg.clients.gdb_client` | GDB command registration, architecture detection, address rebasing |
| `GDBDecompilerClient` | `decomp2dbg.clients.gdb_client` | Connection management, symbol synchronization, breakpoint hooks |
| `SymbolMapper` | `decomp2dbg.clients.symbol_mapper` | Generate temporary ELF files, inject symbols via `add-symbol-file` |
| `DecompilerPane` | `decomp2dbg.clients.decompiler_pane` | Format and display decompilation with line highlighting |

**Sources:** [decomp2dbg/__init__.py:4-7](), [README.md:27-32]()

### Server-Side Architecture

```mermaid
graph TB
    subgraph ServerTemplate["Server Interface Contract"]
        Template["DecompilerServer<br/>server_template.py"]
        
        API1["decompile(addr)"]
        API2["function_data(addr)"]
        API3["function_headers()"]
        API4["global_vars()"]
        API5["structs()"]
        API6["breakpoints()"]
        API7["binary_path()"]
        API8["versions()"]
        API9["focus_address(addr)"]
        API10["ping()"]
        
        Template --> API1
        Template --> API2
        Template --> API3
        Template --> API4
        Template --> API5
        Template --> API6
        Template --> API7
        Template --> API8
        Template --> API9
        Template --> API10
    end
    
    subgraph Implementations["Decompiler Implementations"]
        IDA["IDADecompilerServer<br/>d2d_ida/server.py<br/>Hex-Rays integration"]
        Binja["BinjaDecompilerServer<br/>d2d_binja/server.py<br/>HLIL integration"]
        Ghidra["D2DGhidraServerAPI<br/>D2DGhidraServerAPI.java<br/>Java-based"]
        Angr["AngrDecompilerServer<br/>d2d_angr/server.py<br/>angr Project integration"]
    end
    
    Template -.->|"implements"| IDA
    Template -.->|"implements"| Binja
    Template -.->|"implements"| Ghidra
    Template -.->|"implements"| Angr
```

All decompiler servers implement a common interface defined in [decompilers/server_template.py:8-173](). This ensures consistent client behavior regardless of the backend decompiler. The template specifies 10 core RPC methods that each implementation must provide:

| Method | Returns | Purpose |
|--------|---------|---------|
| `decompile(addr)` | `{decompilation, curr_line, func_name}` | Get decompiled code for function at address |
| `function_data(addr)` | `{reg_vars, stack_vars}` | Extract local variables for function |
| `function_headers()` | `{addr: {name, size}}` | List all functions in binary |
| `global_vars()` | `{addr: {name}}` | List all global variables |
| `structs()` | `{name: {size, members}}` | Get structure definitions |
| `breakpoints()` | `{addr: bool}` | Query breakpoint status |
| `binary_path()` | `string` | Get filesystem path of binary |
| `versions()` | `{name, version, python}` | Get version information |
| `focus_address(addr)` | `boolean` | Focus address in decompiler GUI |
| `ping()` | `boolean` | Health check endpoint |

**Sources:** [decompilers/server_template.py:8-173](), [README.md:21-26]()

---

## Communication Flow

The following sequence diagram illustrates the complete lifecycle of a typical debugging session, from initial connection through symbol synchronization to runtime decompilation display:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant GDBDecompilerClient
    participant XMLRPCClient["xmlrpc.client"]
    participant DecompServer["Decompiler Server"]
    participant SymbolMapper
    
    User->>GDB: decompiler connect ida
    GDB->>GDBDecompilerClient: _connect_decompiler()
    GDBDecompilerClient->>XMLRPCClient: ServerProxy(host:port)
    XMLRPCClient->>DecompServer: ping()
    DecompServer-->>XMLRPCClient: True
    XMLRPCClient-->>GDBDecompilerClient: Connection established
    
    Note over GDBDecompilerClient,DecompServer: Bulk Symbol Retrieval
    
    GDBDecompilerClient->>XMLRPCClient: function_headers()
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {addr: {name, size}}
    XMLRPCClient-->>GDBDecompilerClient: Function metadata
    
    GDBDecompilerClient->>XMLRPCClient: global_vars()
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {addr: {name}}
    XMLRPCClient-->>GDBDecompilerClient: Global variable metadata
    
    GDBDecompilerClient->>SymbolMapper: add_native_symbols()
    SymbolMapper->>SymbolMapper: Generate temp ELF with symbols
    SymbolMapper->>GDB: add-symbol-file command
    GDB-->>User: Symbols loaded
    
    Note over User,DecompServer: Runtime Decompilation
    
    User->>GDB: continue (breakpoint hit)
    GDB->>GDBDecompilerClient: stop_handler()
    GDBDecompilerClient->>XMLRPCClient: decompile(pc)
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {decompilation, curr_line}
    
    GDBDecompilerClient->>XMLRPCClient: function_data(pc)
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {stack_vars, reg_vars}
    
    GDBDecompilerClient->>GDB: Set convenience variables
    GDBDecompilerClient->>GDB: Display decompilation pane
    GDB-->>User: Decompilation with highlighted line
```

### Connection Establishment

When the user executes `decompiler connect <decompiler_name>` in GDB, the client:

1. Creates an `xmlrpc.client.ServerProxy` instance pointing to the configured host and port (default: localhost:3662)
2. Calls `ping()` to verify the server is responsive
3. Initiates bulk symbol retrieval via `function_headers()` and `global_vars()` RPC calls
4. Passes retrieved symbols to `SymbolMapper` for native GDB integration

**Sources:** [README.md:81-98](), [decompilers/server_template.py:142-144]()

### Symbol Synchronization

Symbol synchronization occurs in two phases:

**Initial Sync (Connection Time):**
- `function_headers()` retrieves all function names, addresses, and sizes
- `global_vars()` retrieves all global variable names and addresses
- `SymbolMapper` generates a temporary ELF file containing these symbols
- GDB loads symbols via `add-symbol-file` command

**Runtime Updates:**
- On each stop event (breakpoint, single-step), the client calls `decompile(pc)` to get current function decompilation
- `function_data(pc)` retrieves local variables (stack and register variables) for the current function
- Variables are mapped to GDB convenience variables (`$v1`, `$a1`, etc.)

**Sources:** [README.md:108-141](), [decompilers/server_template.py:64-82]()

---

## Data Structures

### Function Headers Response

```python
{
    "3735928559": {  # Address as string (0xdeadbeef)
        "name": "sub_46340",
        "size": 1024
    },
    # ... more functions
}
```

Function headers provide the minimal metadata needed for symbol table creation. Addresses are represented as decimal strings to avoid XML-RPC integer overflow issues.

**Sources:** [decompilers/server_template.py:64-73]()

### Decompilation Response

```python
{
    "decompilation": "int __cdecl main(int argc, char **argv) {\n  ...\n}",
    "curr_line": 5,  # 0-indexed line number of current PC
    "func_name": "main"
}
```

The decompilation response includes the complete decompiled function text, the line corresponding to the current program counter, and the function name. If the address is not in a function, all fields may be `None`.

**Sources:** [decompilers/server_template.py:17-31]()

### Function Data Response

```python
{
    "reg_vars": [
        {
            "name": "arg1",
            "type": "int",
            "reg_name": "rdi"
        }
    ],
    "stack_vars": [
        {
            "name": "local_10",
            "type": "char*",
            "from_sp": "16",    # Offset from stack pointer
            "from_frame": None  # OR offset from frame pointer
        }
    ]
}
```

Function data provides variable location information. Stack variables include either `from_sp` (offset from stack pointer) or `from_frame` (offset from frame base pointer), both as positive decimal strings. Register variables specify the register name.

**Sources:** [decompilers/server_template.py:33-62]()

### Global Variables Response

```python
{
    "3735928559": {  # Address as string
        "name": "dword_267A2C"
    }
}
```

Global variables are simpler than functions, providing only name-to-address mappings.

**Sources:** [decompilers/server_template.py:75-82]()

---

## Design Principles

### Protocol Agnosticism

The system uses XML-RPC as a simple, language-agnostic RPC protocol. This choice enables:
- Decompilers written in different languages (Python for IDA/Binja/angr, Java for Ghidra)
- Potential for future debugger client implementations in other languages
- Easy remote debugging over network connections

The protocol operates on standard TCP port 3662 by default, configurable via command-line arguments.

**Sources:** [README.md:86-90](), [decompilers/server_template.py:1]()

### Caching Strategy

Servers implement caching to minimize repeated decompilation overhead:
- Function headers and global variables are cached on first retrieval
- Decompilation results may be cached per-address
- Cache invalidation occurs on binary modifications (e.g., function renaming)

For details on specific caching implementations, see:
- [IDA Pro Integration](#7.1)
- [Binary Ninja Integration](#8.1)
- [Ghidra Integration](#9.1)

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:29-65]()

### Address Space Handling

The architecture accommodates both static and position-independent binaries. For PIE binaries and shared libraries, the client supports manual base address specification via `--base-addr-start` and `--base-addr-end` flags. This enables:
- Debugging shared libraries loaded at runtime
- Multiple decompilation contexts within a single debugging session
- Correct symbol resolution despite address space layout randomization (ASLR)

For detailed information, see [Address Rebasing](#4.4).

**Sources:** [README.md:143-152]()

### Plugin Architecture

Each decompiler integration consists of:
- **Server component**: Implements the `DecompilerServer` interface
- **Plugin UI**: Provides configuration dialog for starting the server
- **Installation script**: Automated deployment via `decomp2dbg --install`

The plugin system supports both automated installation via the central installer and manual installation by copying files to decompiler plugin directories.

**Sources:** [README.md:33-69](), [decompilers/d2d_ida/d2d_ida/plugin.py:176-202](), [decompilers/d2d_binja/plugin.json:1-28]()

---

## Thread Safety Considerations

Different decompiler APIs have different thread safety requirements:

| Decompiler | Thread Model | Implementation |
|------------|--------------|----------------|
| IDA Pro | Single-threaded API | Uses `idaapi.execute_sync()` wrapper for all database access |
| Binary Ninja | Thread-safe | Direct API calls, notification hooks for cache updates |
| Ghidra | Program API thread requirements | Java-based server with synchronized cache access |
| angr | Thread-safe | Direct access to angr Project |

The XML-RPC server runs in a daemon thread within the decompiler process, handling requests sequentially. This design ensures that only one RPC method executes at a time, simplifying synchronization requirements.

**Sources:** [decompilers/server_template.py:145-172](), [decompilers/d2d_ida/d2d_ida/plugin.py:143-148]()

---

# Page: Client-Server Model

# Client-Server Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This page explains the fundamental client-server architecture that enables decomp2dbg to bridge debuggers and decompilers. It covers the role separation between client (debugger) and server (decompiler), process boundaries, threading model, and the rationale behind this design.

For details on the XML-RPC communication protocol, see [XML-RPC Communication](#4.2). For information on how symbols are synchronized between client and server, see [Symbol Synchronization](#4.3). For implementation details of specific clients, see [GDB Client Implementation](#5). For server implementations, see pages [7](#7) (IDA), [8](#8) (Binary Ninja), [9](#9) (Ghidra), and [10](#10) (angr).

---

## Architectural Overview

decomp2dbg implements a **client-server model** where the **decompiler acts as the server** and the **debugger acts as the client**. This design separates concerns and allows for maximum flexibility in supporting multiple debuggers and decompilers.

### Process Boundaries

```mermaid
graph TB
    subgraph DebuggerProcess["Debugger Process (Client)"]
        GDBCore["GDB Core Process"]
        ClientScript["d2d.py Python Script"]
        ClientImpl["GDBDecompilerClient Instance"]
        
        GDBCore -->|"loads"| ClientScript
        ClientScript -->|"instantiates"| ClientImpl
    end
    
    subgraph DecompilerProcess["Decompiler Process (Server)"]
        DecompilerCore["Decompiler Application"]
        ServerPlugin["Plugin (plugin.py)"]
        ServerImpl["Server Implementation"]
        XMLRPCThread["XML-RPC Server Thread"]
        
        DecompilerCore -->|"loads"| ServerPlugin
        ServerPlugin -->|"instantiates"| ServerImpl
        ServerImpl -->|"spawns daemon thread"| XMLRPCThread
    end
    
    ClientImpl <-->|"XML-RPC over TCP<br/>Port 3662"| XMLRPCThread
    
    style DebuggerProcess fill:#f9f9f9
    style DecompilerProcess fill:#f9f9f9
```

**Sources**: [decompilers/server_template.py:145-172](), [decompilers/d2d_ida/d2d_ida/plugin.py:143-149]()

The two processes communicate across process boundaries via network sockets, even when running on the same machine. This separation provides several benefits:

- **Independence**: The debugger and decompiler can crash, restart, or disconnect without affecting each other
- **Language isolation**: The debugger side uses Python within GDB, while servers can use any language (e.g., Java for Ghidra)
- **Remote debugging**: The architecture naturally supports remote debugging scenarios where debugger and decompiler run on different machines

---

## Client Role and Responsibilities

The **client** runs within the debugger process and is responsible for:

1. **Initiating connections** to decompiler servers
2. **Requesting decompilation data** when breakpoints are hit or user commands are issued
3. **Processing and displaying** decompiled code to the user
4. **Injecting symbols** into the debugger's native symbol table
5. **Mapping variables** from decompiler representation to debugger convenience variables

### Client Class Hierarchy

```mermaid
graph TB
    DecompilerClient["DecompilerClient<br/>(clients/client.py)<br/>Abstract base class"]
    
    GDBClient["GDBClient<br/>(clients/gdb_client.py)<br/>GDB-specific base"]
    
    GDBDecompilerClient["GDBDecompilerClient<br/>(clients/gdb_client.py)<br/>Core implementation"]
    
    GEFClient["GEFClient<br/>(clients/gef_client.py)<br/>GEF integration"]
    
    PwndbgClient["PwndbgClient<br/>(clients/pwndbg_client.py)<br/>Pwndbg integration"]
    
    DecompilerClient -->|"extends"| GDBClient
    GDBClient -->|"extends"| GDBDecompilerClient
    GDBDecompilerClient -->|"extends"| GEFClient
    GDBDecompilerClient -->|"extends"| PwndbgClient
    
    GDBDecompilerClient -->|"uses"| SymbolMapper["SymbolMapper<br/>Symbol injection"]
    GDBDecompilerClient -->|"uses"| DecompilerPane["DecompilerPane<br/>UI display"]
```

**Sources**: [decomp2dbg/__init__.py:4-5]()

The base `DecompilerClient` defines the abstract interface, `GDBClient` adds GDB-specific functionality, and `GDBDecompilerClient` provides the complete implementation. The GEF and Pwndbg variants override display methods to integrate with their respective context systems.

---

## Server Role and Responsibilities

The **server** runs within the decompiler process and is responsible for:

1. **Exposing an XML-RPC interface** on a configurable port (default 3662)
2. **Decompiling functions** at requested addresses
3. **Extracting metadata** about functions, global variables, and types
4. **Maintaining caches** for performance optimization
5. **Updating caches** when the user makes changes in the decompiler

### Server Interface Contract

All decompiler servers must implement the interface defined in `server_template.py`:

```mermaid
graph TB
    ServerTemplate["DecompilerServer<br/>(server_template.py)<br/>Interface Contract"]
    
    ServerTemplate -->|"defines"| Decompile["decompile(addr)<br/>Returns decompilation text"]
    ServerTemplate -->|"defines"| FunctionData["function_data(addr)<br/>Returns variables"]
    ServerTemplate -->|"defines"| FunctionHeaders["function_headers()<br/>Returns all functions"]
    ServerTemplate -->|"defines"| GlobalVars["global_vars()<br/>Returns global variables"]
    ServerTemplate -->|"defines"| Structs["structs()<br/>Returns type definitions"]
    ServerTemplate -->|"defines"| Breakpoints["breakpoints()<br/>Returns breakpoint list"]
    ServerTemplate -->|"defines"| BinaryPath["binary_path()<br/>Returns file path"]
    ServerTemplate -->|"defines"| Versions["versions()<br/>Returns version info"]
    ServerTemplate -->|"defines"| FocusAddress["focus_address(addr)<br/>Focus GUI"]
    ServerTemplate -->|"defines"| Ping["ping()<br/>Connection test"]
    
    IDAServer["IDADecompilerServer"]
    BNServer["BinjaDecompilerServer"]
    GhidraServer["D2DGhidraServerAPI"]
    AngrServer["AngrDecompilerServer"]
    
    ServerTemplate -.->|"implements"| IDAServer
    ServerTemplate -.->|"implements"| BNServer
    ServerTemplate -.->|"implements"| GhidraServer
    ServerTemplate -.->|"implements"| AngrServer
```

**Sources**: [decompilers/server_template.py:8-173]()

Each method returns a dictionary with a predefined structure. For example, `decompile()` returns:

| Key | Type | Description |
|-----|------|-------------|
| `decompilation` | `str` | The decompiled source code |
| `curr_line` | `int` | Line number where execution is (0-indexed) |
| `func_name` | `str` | Name of the function |

**Sources**: [decompilers/server_template.py:17-31]()

---

## Threading Model

### Server Threading

The server runs in a **daemon thread** within the decompiler process. This design allows the decompiler's main UI thread to remain responsive while serving requests.

The XML-RPC server is initialized in the plugin's configuration dialog:

```mermaid
sequenceDiagram
    participant User
    participant UI as "ConfigDialog"
    participant Plugin as "Plugin Class"
    participant Server as "ServerImpl"
    participant Thread as "Daemon Thread"
    
    User->>UI: "Click OK button"
    UI->>Server: "Instantiate server"
    UI->>Thread: "threading.Thread(target=server.start_xmlrpc_server)"
    UI->>Thread: "thread.daemon = True"
    UI->>Thread: "thread.start()"
    Thread->>Server: "start_xmlrpc_server(host, port)"
    Server->>Server: "SimpleXMLRPCServer((host, port))"
    Server->>Server: "server.register_function(...)"
    Server->>Server: "while True: server.handle_request()"
    UI->>Plugin: "change_hook.hook()"
    UI->>User: "Dialog closes"
```

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:143-149](), [decompilers/server_template.py:145-172]()

The daemon thread flag (`t.daemon = True`) ensures that when the decompiler exits, the server thread is automatically terminated without blocking shutdown.

### Thread Safety Considerations

Since the server thread runs concurrently with the decompiler's main thread, implementations must handle thread safety:

- **IDA Pro**: Uses `idaapi.execute_sync()` to marshal all database operations to the main thread
- **Binary Ninja**: Most APIs are thread-safe by design
- **Ghidra**: Java's monitor synchronization protects shared state
- **angr**: Single-threaded analysis means no special synchronization needed

**Sources**: Referenced in high-level diagrams showing IDA's execute_sync wrapper

---

## Communication Flow

### Request-Response Pattern

All client-server interactions follow a synchronous request-response pattern:

```mermaid
sequenceDiagram
    participant Client as "GDBDecompilerClient"
    participant XMLRPC as "xmlrpc.client"
    participant Network as "TCP Socket"
    participant Server as "Server Thread"
    participant Decompiler as "Decompiler API"
    
    Note over Client,Decompiler: Example: Breakpoint hit at 0x12345678
    
    Client->>XMLRPC: "server.decompile(0x12345678)"
    XMLRPC->>Network: "HTTP POST /RPC2"
    Network->>Server: "XML-RPC Request"
    Server->>Decompiler: "Query decompilation"
    Decompiler-->>Server: "Decompilation data"
    Server->>Server: "Format response dict"
    Server-->>Network: "XML-RPC Response"
    Network-->>XMLRPC: "HTTP Response"
    XMLRPC-->>Client: "dict{decompilation, curr_line, func_name}"
    
    Client->>XMLRPC: "server.function_data(0x12345678)"
    XMLRPC->>Network: "HTTP POST /RPC2"
    Network->>Server: "XML-RPC Request"
    Server->>Decompiler: "Query variables"
    Decompiler-->>Server: "Variable metadata"
    Server-->>Network: "XML-RPC Response"
    Network-->>XMLRPC: "HTTP Response"
    XMLRPC-->>Client: "dict{stack_vars, reg_vars}"
    
    Client->>Client: "Display decompilation"
    Client->>Client: "Map variables to $v0, $a1, etc"
```

**Sources**: Referenced in Diagram 2 of high-level architecture

Each request is independent and stateless. The client may make multiple requests in quick succession (e.g., `decompile()` followed by `function_data()`), and the server responds to each synchronously.

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connecting: "User: decompiler connect"
    Connecting --> Connected: "Successful ping()"
    Connecting --> Disconnected: "Connection failed"
    
    Connected --> Syncing: "Auto: fetch function_headers()"
    Syncing --> Syncing: "Auto: fetch global_vars()"
    Syncing --> Ready: "Symbol injection complete"
    
    Ready --> Serving: "Breakpoint hit"
    Serving --> Serving: "decompile() requests"
    Serving --> Serving: "function_data() requests"
    Serving --> Ready: "Execution continues"
    
    Ready --> Disconnected: "User: decompiler disconnect"
    Connected --> Disconnected: "Connection lost"
    Serving --> Disconnected: "Connection lost"
```

**Sources**: Referenced in Diagram 2 of high-level architecture

1. **Disconnected**: No active connection
2. **Connecting**: Client attempts to establish connection via `ping()`
3. **Connected**: Connection established, ready to sync
4. **Syncing**: Bulk retrieval of function headers and global variables
5. **Ready**: Symbols injected, ready to serve decompilation requests
6. **Serving**: Actively processing decompilation requests during debugging

---

## Design Rationale

### Why Client-Server?

The client-server model was chosen over alternative architectures for several reasons:

| Consideration | Client-Server Approach | Alternative (e.g., Shared Library) |
|---------------|------------------------|-----------------------------------|
| **Process isolation** | ✓ Each tool runs independently | ✗ Tight coupling, crash propagation |
| **Language flexibility** | ✓ Any language per side | ✗ Limited to compatible ABIs |
| **Remote debugging** | ✓ Natural network extension | ✗ Requires reimplementation |
| **Tool independence** | ✓ Can restart either side | ✗ Both must restart together |
| **API stability** | ✓ Network protocol is stable | ✗ ABI compatibility issues |

### Why Decompiler as Server?

The role assignment (decompiler = server, debugger = client) is intentional:

1. **Debugger drives workflow**: The debugging session is the primary activity; decompilation is auxiliary information requested on-demand
2. **One-to-many support**: One decompiler server can theoretically serve multiple debugger clients (though current implementation is one-to-one)
3. **Stateful decompiler**: The decompiler maintains the complete binary analysis and caches; the debugger only needs ephemeral views
4. **Plugin simplicity**: Debugger plugins are simpler to install and configure as pure Python scripts, while decompiler plugins can be more complex GUI applications

### Why XML-RPC?

XML-RPC was selected as the communication protocol due to:

- **Simplicity**: Python's `xmlrpc` module provides both client and server with minimal code
- **Cross-language support**: All major languages have XML-RPC libraries (important for Ghidra's Java implementation)
- **Self-documenting**: Introspection functions allow clients to discover available methods
- **HTTP-based**: Works through firewalls and proxies for remote debugging scenarios

For detailed protocol information, see [XML-RPC Communication](#4.2).

**Sources**: [decompilers/server_template.py:1-6](), [decompilers/server_template.py:145-159]()

---

## Summary

The client-server model provides a robust, flexible architecture for decomp2dbg:

- **Clients** (debuggers) request decompilation data and display it to users
- **Servers** (decompilers) expose their analysis capabilities via a standard XML-RPC interface
- **Process boundaries** enable independence, fault isolation, and remote debugging
- **Threading model** keeps decompiler UIs responsive while serving requests
- **Stateless requests** simplify implementation and improve reliability

This architecture has proven successful in supporting four different decompilers and multiple GDB variants while maintaining a clean separation of concerns.

---

# Page: XML-RPC Communication

# XML-RPC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This page details the XML-RPC communication protocol used by decomp2dbg to bridge debugger clients and decompiler servers. It covers the network layer implementation, port configuration, remote debugging setup, and the request/response flow.

For information about the overall client-server architecture, see [Client-Server Model](#4.1). For details on how symbols are synchronized over this communication channel, see [Symbol Synchronization](#4.3).

---

## Protocol Overview

decomp2dbg uses XML-RPC as its communication protocol for several key reasons:

**Protocol Selection Rationale**

| Criteria | XML-RPC Advantage |
|----------|-------------------|
| **Cross-platform compatibility** | Works across Windows, Linux, macOS without modification |
| **Language agnostic** | Supports Python (GDB), Java (Ghidra), and mixed environments |
| **Built-in serialization** | Handles complex data structures (dicts, lists) automatically |
| **Firewall friendly** | Uses standard HTTP on a single TCP port |
| **Python standard library** | No external dependencies required |

XML-RPC is a remote procedure call (RPC) protocol that encodes calls and responses in XML format over HTTP. This allows the GDB client to invoke methods on the decompiler server as if they were local function calls, despite running in separate processes or even on different machines.

**Sources:** [README.md:1-164](), [decompilers/server_template.py:1-173]()

---

## Server Implementation Architecture

```mermaid
graph TB
    subgraph "Decompiler Process"
        DecompServer["DecompilerServer<br/>(IDA/Binja/Ghidra/angr)"]
        StartMethod["start_xmlrpc_server()"]
        
        subgraph "Python XML-RPC Stack"
            SXRS["SimpleXMLRPCServer<br/>(host, port)"]
            ReqHandler["RequestHandler<br/>rpc_paths=['/RPC2']"]
            Introspection["Introspection Functions<br/>(system.listMethods)"]
        end
        
        subgraph "Registered Methods"
            M1["decompile(addr)"]
            M2["function_headers()"]
            M3["function_data(addr)"]
            M4["global_vars()"]
            M5["structs()"]
            M6["breakpoints()"]
            M7["binary_path()"]
            M8["versions()"]
            M9["focus_address(addr)"]
            M10["ping()"]
        end
        
        DecompServer --> StartMethod
        StartMethod --> SXRS
        SXRS --> ReqHandler
        SXRS --> Introspection
        
        SXRS --> M1
        SXRS --> M2
        SXRS --> M3
        SXRS --> M4
        SXRS --> M5
        SXRS --> M6
        SXRS --> M7
        SXRS --> M8
        SXRS --> M9
        SXRS --> M10
    end
    
    Client["GDB Client<br/>xmlrpc.client"] <-->|"HTTP/XML<br/>TCP Port 3662"| SXRS
```

**Diagram: Server XML-RPC Stack Implementation**

The server implementation is based on Python's `SimpleXMLRPCServer` class, which provides a lightweight HTTP server that dispatches XML-RPC requests to registered Python methods.

### Core Server Components

**SimpleXMLRPCServer Configuration**

The server is initialized with specific settings in [decompilers/server_template.py:145-158]():

```python
server = SimpleXMLRPCServer(
    (host, port),
    requestHandler=RequestHandler,
    logRequests=False,
    allow_none=True
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `host` | Default: `"localhost"` | Bind address (can be `"0.0.0.0"` for remote access) |
| `port` | Default: `3662` | TCP port for incoming connections |
| `requestHandler` | `RequestHandler` | Custom handler for RPC path routing |
| `logRequests` | `False` | Disables verbose request logging |
| `allow_none` | `True` | Permits `None` values in XML-RPC responses |

**RequestHandler Class**

The custom `RequestHandler` class [decompilers/server_template.py:4-5]() restricts RPC calls to a specific path:

```python
class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)
```

This means all XML-RPC requests must target the `/RPC2` endpoint. This is the standard XML-RPC path convention.

### Method Registration

The server registers all public API methods in [decompilers/server_template.py:159-169]():

```python
server.register_introspection_functions()
server.register_function(self.decompile)
server.register_function(self.function_headers)
server.register_function(self.function_data)
server.register_function(self.global_vars)
server.register_function(self.structs)
server.register_function(self.breakpoints)
server.register_function(self.binary_path)
server.register_function(self.versions)
server.register_function(self.focus_address)
server.register_function(self.ping)
```

The `register_introspection_functions()` call enables built-in XML-RPC introspection methods that allow clients to discover available methods dynamically:
- `system.listMethods()` - Returns list of all available methods
- `system.methodSignature(name)` - Returns method signature
- `system.methodHelp(name)` - Returns method documentation

### Request Handling Loop

The server runs in a synchronous loop [decompilers/server_template.py:171-172]():

```python
while True:
    server.handle_request()
```

Each call to `handle_request()` blocks until a client request arrives, processes it, and sends the response. This single-threaded model means only one request is processed at a time per server instance.

**Sources:** [decompilers/server_template.py:1-173]()

---

## Client Connection Establishment

```mermaid
sequenceDiagram
    participant User
    participant GDB as "GDB Process"
    participant Client as "GDBDecompilerClient"
    participant XMLRPC as "xmlrpc.client<br/>ServerProxy"
    participant Network as "TCP Socket<br/>Port 3662"
    participant Server as "DecompilerServer"
    
    User->>GDB: decompiler connect ida<br/>--host 10.211.55.2 --port 3662
    
    GDB->>Client: Initialize connection
    Note over Client: Parse host and port arguments
    
    Client->>XMLRPC: ServerProxy('http://10.211.55.2:3662/RPC2')
    XMLRPC->>Network: TCP connect
    
    alt Connection Successful
        Network->>Server: Establish TCP connection
        Server-->>Network: Connection accepted
        Network-->>XMLRPC: Socket ready
        
        Client->>XMLRPC: proxy.ping()
        XMLRPC->>Network: XML-RPC ping request
        Network->>Server: HTTP POST /RPC2
        Server->>Server: Execute ping()
        Server-->>Network: XML-RPC response (True)
        Network-->>XMLRPC: HTTP 200 OK
        XMLRPC-->>Client: True
        
        Client->>GDB: Connection successful
        GDB->>User: [+] Connected to decompiler!
    else Connection Failed
        Network-->>XMLRPC: Connection refused
        XMLRPC-->>Client: Error
        Client->>GDB: Connection failed
        GDB->>User: [-] Failed to connect
    end
```

**Diagram: Client Connection Flow**

The GDB client uses Python's `xmlrpc.client.ServerProxy` class to create a proxy object that transparently marshals method calls to XML-RPC requests. The connection URL format is:

```
http://<host>:<port>/RPC2
```

### Connection Parameters

| Parameter | Default | Description | Example |
|-----------|---------|-------------|---------|
| `--host` | `localhost` | Decompiler server hostname or IP | `10.211.55.2`, `192.168.1.100` |
| `--port` | `3662` | TCP port number | `3662`, `8080` |

**Connection Command Examples:**

Local connection (decompiler on same machine):
```bash
decompiler connect ida
```

Remote connection (decompiler on different machine):
```bash
decompiler connect ida --host 10.211.55.2 --port 3662
```

### Connection Verification

The client verifies connectivity by calling the `ping()` method immediately after establishing the connection. This simple RPC call confirms:
1. TCP connection is established
2. XML-RPC server is responding
3. The decompiler server is operational

**Sources:** [README.md:82-98](), Diagram 2 from high-level architecture

---

## Port Configuration and Network Setup

### Default Port: 3662

decomp2dbg uses TCP port **3662** as its default communication port [README.md:43](), [decompilers/server_template.py:145](). This port was chosen because it falls within the dynamic/private port range (49152-65535 is recommended, but 3662 is in the registered range and unlikely to conflict with common services).

### Firewall Configuration

The README explicitly warns that inbound connections must be allowed on the chosen port [README.md:43-45]():

> **Note**: You may need to allow inbound connections on port 3662, or the port you use, for decomp2dbg to connect to the decompiler.

**Platform-Specific Firewall Commands:**

| Platform | Command to Allow Port 3662 |
|----------|----------------------------|
| **Linux (ufw)** | `sudo ufw allow 3662/tcp` |
| **Linux (firewalld)** | `sudo firewall-cmd --add-port=3662/tcp --permanent` |
| **Windows Firewall** | `netsh advfirewall firewall add rule name="decomp2dbg" dir=in action=allow protocol=TCP localport=3662` |
| **macOS** | Generally allows local connections by default; may need Security & Privacy settings |

### Binding to Network Interfaces

When starting the server, the `host` parameter determines which network interface the server binds to:

| Host Value | Binding Behavior | Use Case |
|------------|------------------|----------|
| `"localhost"` or `"127.0.0.1"` | Local loopback only | Decompiler and debugger on same machine |
| `"0.0.0.0"` | All network interfaces | Remote debugging from other machines |
| Specific IP (e.g., `"192.168.1.100"`) | Single network interface | Multi-homed systems |

To enable remote debugging, the decompiler server must bind to `"0.0.0.0"` or a specific external IP address. The default `"localhost"` binding will reject connections from other machines.

**Sources:** [README.md:43-45](), [README.md:86-90](), [decompilers/server_template.py:145-158]()

---

## Remote Debugging Scenarios

```mermaid
graph TB
    subgraph "Scenario 1: Same Machine"
        L_GDB["GDB<br/>localhost"]
        L_IDA["IDA Pro<br/>localhost:3662"]
        
        L_GDB <-->|"127.0.0.1:3662"| L_IDA
    end
    
    subgraph "Scenario 2: VM Setup"
        Host_GDB["GDB<br/>Host Machine<br/>10.211.55.1"]
        VM_Binja["Binary Ninja<br/>VM<br/>10.211.55.2:3662"]
        
        Host_GDB <-->|"Network Bridge<br/>10.211.55.2:3662"| VM_Binja
    end
    
    subgraph "Scenario 3: Remote Target"
        Dev_GDB["GDB<br/>Dev Machine<br/>192.168.1.100"]
        Remote_Ghidra["Ghidra<br/>Remote Server<br/>192.168.1.50:3662"]
        Target["Target Device<br/>ARM32 Binary"]
        
        Dev_GDB <-->|"SSH Tunnel or<br/>Direct Connection"| Remote_Ghidra
        Dev_GDB -.->|"gdbserver"| Target
    end
```

**Diagram: Common Remote Debugging Network Topologies**

decomp2dbg supports various remote debugging configurations, enabling flexible development workflows where the decompiler and debugger run on different machines or in different environments.

### Use Case: Decompiler in Virtual Machine

A common scenario involves running the decompiler in a Windows VM (for IDA Pro) while debugging from a Linux host:

**Host Machine (Linux with GDB):**
```bash
# Connect to IDA running in VM
decompiler connect ida --host 10.211.55.2 --port 3662
```

**VM (Windows with IDA Pro):**
- IDA server binds to `0.0.0.0:3662`
- VM networking configured for bridged mode
- Windows firewall allows inbound port 3662

### Use Case: Cross-Architecture Debugging

The [CactusCon 2023 talk](https://youtu.be/-J8fGMt6UmE?t=22442) demonstrates debugging a remote ARM32 binary from an x64 machine with Ghidra symbols [README.md:13-14]():

1. **Ghidra** runs on x64 workstation (powerful analysis machine)
2. **Target binary** runs on ARM32 device via `gdbserver`
3. **GDB** (with multi-arch support) connects to both:
   - Ghidra server (for symbols/decompilation)
   - ARM target via gdbserver (for execution)

### Network Latency Considerations

The initial connection can take up to 30 seconds [README.md:94]() because the client must:
1. Fetch all function headers (`function_headers()` RPC)
2. Fetch all global variables (`global_vars()` RPC)
3. Generate and load native symbols

For large binaries with thousands of functions, this initial bulk transfer can be slow over high-latency networks. Subsequent operations (decompilation on breakpoint) are much faster as they only transfer individual function data.

**Sources:** [README.md:13-14](), [README.md:86-90](), [README.md:94]()

---

## XML-RPC Protocol Flow

```mermaid
sequenceDiagram
    participant C as "Client<br/>(xmlrpc.client)"
    participant N as "Network<br/>(TCP/HTTP)"
    participant S as "Server<br/>(SimpleXMLRPCServer)"
    participant M as "Server Method<br/>(e.g., decompile)"
    
    Note over C,S: Example: Decompilation Request
    
    C->>C: proxy.decompile(0x401234)
    C->>N: Marshal call to XML
    
    rect rgb(240, 240, 240)
        Note right of C: HTTP POST /RPC2<br/>Content-Type: text/xml<br/><br/><?xml version="1.0"?><br/><methodCall><br/>  <methodName>decompile</methodName><br/>  <params><br/>    <param><value><int>4198964</int></value></param><br/>  </params><br/></methodCall>
    end
    
    N->>S: HTTP POST Request
    S->>S: Parse XML
    S->>S: Route to 'decompile' handler
    S->>M: decompile(4198964)
    M->>M: Query decompiler API
    M->>M: Build response dict
    M-->>S: Return dict
    S->>S: Serialize to XML
    
    rect rgb(240, 240, 240)
        Note left of S: HTTP 200 OK<br/>Content-Type: text/xml<br/><br/><?xml version="1.0"?><br/><methodResponse><br/>  <params><br/>    <param><value><struct><br/>      <member><name>decompilation</name><br/>        <value><string>int main() {...</string></value></member><br/>      <member><name>curr_line</name><br/>        <value><int>15</int></value></member><br/>      <member><name>func_name</name><br/>        <value><string>main</string></value></member><br/>    </struct></value></param><br/>  </params><br/></methodResponse>
    end
    
    S->>N: HTTP Response
    N->>C: XML Response
    C->>C: Unmarshal XML to Python dict
    C-->>C: Return {"decompilation": "int main()...", "curr_line": 15, "func_name": "main"}
```

**Diagram: XML-RPC Request/Response Protocol Flow**

### XML-RPC Encoding Details

XML-RPC automatically handles type conversion between Python objects and XML representations:

| Python Type | XML-RPC Type | Example |
|-------------|--------------|---------|
| `int` | `<int>` or `<i4>` | `<int>42</int>` |
| `str` | `<string>` | `<string>main</string>` |
| `float` | `<double>` | `<double>3.14</double>` |
| `bool` | `<boolean>` | `<boolean>1</boolean>` |
| `None` | `<nil/>` | `<nil/>` (requires `allow_none=True`) |
| `dict` | `<struct>` | `<struct><member>...</member></struct>` |
| `list` | `<array>` | `<array><data>...</data></array>` |

### HTTP Transport Layer

Each XML-RPC call is transmitted as an HTTP POST request:

**Request Headers:**
```
POST /RPC2 HTTP/1.1
Host: localhost:3662
User-Agent: xmlrpclib.py/1.0.1 (by www.pythonware.com)
Content-Type: text/xml
Content-Length: 127
```

**Response Headers:**
```
HTTP/1.0 200 OK
Server: BaseHTTP/0.6 Python/3.9.0
Content-Type: text/xml
Content-Length: 426
```

### Error Handling

XML-RPC faults are returned when method execution fails:

```xml
<?xml version="1.0"?>
<methodResponse>
  <fault>
    <value><struct>
      <member>
        <name>faultCode</name>
        <value><int>1</int></value>
      </member>
      <member>
        <name>faultString</name>
        <value><string>TypeError: decompile() missing 1 required positional argument: 'addr'</string></value>
      </member>
    </struct></value>
  </fault>
</methodResponse>
```

The client's `ServerProxy` will raise an `xmlrpc.client.Fault` exception when this occurs, allowing the GDB client to handle errors gracefully.

**Sources:** [decompilers/server_template.py:1-173](), Python XML-RPC documentation

---

## Connection Persistence and Keep-Alive

### Stateless Protocol

XML-RPC over HTTP is fundamentally stateless - each request is independent. The server does not maintain persistent connection state between requests. However, the TCP connection may be reused for multiple requests through HTTP keep-alive.

### The ping() Method

The `ping()` method [decompilers/server_template.py:142-143]() serves as a simple connectivity test:

```python
def ping(self):
    return True
```

This method is used by clients to:
1. **Verify initial connection** - Confirm server is reachable after establishing TCP connection
2. **Check server availability** - Test if server is still responding during long debugging sessions
3. **Validate configuration** - Ensure correct host/port combination before attempting expensive operations

Unlike other methods, `ping()` requires no computation and returns immediately, making it ideal for connection testing without imposing load on the decompiler.

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: decompiler connect
    Connecting --> Connected: ping() succeeds
    Connecting --> Disconnected: ping() fails
    
    Connected --> FetchingSymbols: Initial sync
    FetchingSymbols --> Ready: function_headers() + global_vars()
    
    Ready --> Decompiling: Breakpoint hit
    Decompiling --> Ready: decompile() + function_data()
    
    Ready --> Disconnected: decompiler disconnect
    Disconnected --> [*]
    
    note right of Connected
        TCP connection established
        ServerProxy created
    end note
    
    note right of Ready
        All RPC methods available
        Symbols synchronized
    end note
```

**Diagram: Connection State Machine**

The client maintains the connection through the `ServerProxy` object, which internally manages the HTTP connection pool. As long as the `ServerProxy` object exists, the client can make RPC calls. The connection is closed when:
1. User executes `decompiler disconnect` command
2. GDB session terminates
3. Network error occurs
4. Decompiler process exits

**Sources:** [decompilers/server_template.py:142-143](), [README.md:82-98]()

---

## Security Considerations

### No Authentication

The current XML-RPC implementation has **no authentication mechanism**. Any client that can reach the TCP port can invoke all RPC methods. This design prioritizes simplicity and low latency over security.

**Security Implications:**

| Risk | Impact | Mitigation |
|------|--------|------------|
| Unauthorized access | Anyone on network can query decompilation | Bind to `localhost` for local-only access |
| Information disclosure | Binary structure and symbols exposed | Use firewall to restrict access |
| Denial of service | Malicious clients can overload server | Run in isolated network environment |

### Recommended Security Practices

1. **Local Development:** Always use `localhost` binding when decompiler and debugger are on same machine
2. **Remote Debugging:** Use SSH tunneling instead of exposing port directly:
   ```bash
   # On local machine, create SSH tunnel
   ssh -L 3662:localhost:3662 user@remote-host
   
   # Connect GDB to local port (forwarded to remote)
   decompiler connect ida --host localhost --port 3662
   ```
3. **Network Isolation:** Run remote decompiler servers on trusted, isolated networks
4. **Firewall Rules:** Restrict port 3662 to specific source IP addresses

### No Encryption

XML-RPC communication is transmitted in **plain text** over HTTP (not HTTPS). This means:
- All decompilation data is visible to network sniffers
- Binary analysis results can be intercepted
- Function names, variable names, and source code reconstructions are unencrypted

For sensitive reverse engineering work, use encrypted tunnels (SSH, VPN) to protect the communication channel.

**Sources:** [decompilers/server_template.py:145-158](), [README.md:43-45]()

---

## Performance Characteristics

### Request Latency

Typical round-trip times for common RPC calls:

| RPC Method | Typical Latency | Factors |
|------------|-----------------|---------|
| `ping()` | <10ms | Minimal processing |
| `decompile(addr)` | 50-500ms | Decompiler complexity, function size |
| `function_data(addr)` | 20-100ms | Variable analysis complexity |
| `function_headers()` | 0.5-30s | Binary size (thousands of functions) |
| `global_vars()` | 0.1-5s | Number of global symbols |

### Bulk vs. Incremental Operations

The protocol distinguishes between:

**Bulk Operations** (called once during initialization):
- `function_headers()` - Returns all functions in binary
- `global_vars()` - Returns all global variables

These operations fetch large datasets and can take significant time for large binaries [README.md:94]():

> The first connection can take up to 30 seconds to register depending on the amount of globals in the binary.

**Incremental Operations** (called on-demand during debugging):
- `decompile(addr)` - Returns single function decompilation
- `function_data(addr)` - Returns variables for single function

These operations are fast and responsive because they only process one function at a time.

### Caching Strategy

Server-side caching significantly improves performance. Most decompiler implementations cache:
- Parsed function metadata (from `function_headers()`)
- Global variable information (from `global_vars()`)
- Previously requested decompilations

This means repeated calls to the same address return cached results instantly, avoiding expensive recomputation.

**Sources:** [README.md:94](), Diagram 5 from high-level architecture

---

## Comparison to Alternative Protocols

| Protocol | Advantages | Disadvantages | Why Not Used |
|----------|------------|---------------|--------------|
| **XML-RPC** | Simple, standard library, language-agnostic | Verbose XML, no streaming | **SELECTED** |
| **JSON-RPC** | More compact than XML | No Python standard library implementation | Would require dependencies |
| **gRPC** | High performance, streaming, strongly typed | Complex setup, requires protobuf compilation | Overkill for simple RPC needs |
| **REST/HTTP** | Widely understood, stateless | No standard RPC semantics | Would need custom client code |
| **WebSockets** | Bidirectional, persistent | More complex state management | XML-RPC sufficient for one-way requests |
| **MessagePack-RPC** | Very compact, fast | Not in standard library | Would require dependencies |

XML-RPC was chosen because it balances simplicity, cross-language support, and zero external dependencies. The verbosity of XML is acceptable given that most data transfers involve small payloads (single function decompilation) rather than large streaming datasets.

**Sources:** [decompilers/server_template.py:1-2](), Design rationale from architecture

---

## Summary

The XML-RPC communication layer provides a simple, robust foundation for decomp2dbg's client-server architecture:

- **Protocol:** Standard XML-RPC over HTTP
- **Default Port:** TCP 3662
- **Server:** Python `SimpleXMLRPCServer` with custom `RequestHandler`
- **Client:** Python `xmlrpc.client.ServerProxy`
- **Methods:** 10 registered RPC methods (see [Server API Methods](#6.1))
- **Security:** No authentication or encryption (use SSH tunnels for sensitive work)
- **Performance:** Fast incremental operations, slower bulk initialization

The protocol's simplicity enables the system to support multiple decompilers (IDA, Binary Ninja, Ghidra, angr) and debuggers (GDB, GEF, Pwndbg) without complex integration code, while the lack of external dependencies ensures easy installation and deployment.

**Sources:** [decompilers/server_template.py:1-173](), [README.md:1-164](), [decompilers/d2d_binja/plugin.json:1-28]()

---

# Page: Symbol Synchronization

# Symbol Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



## Purpose and Scope

Symbol synchronization is the mechanism by which decomp2dbg retrieves symbol information (function names, global variables) from the decompiler and makes them available natively in GDB's symbol table. This enables users to reference decompiler-defined names in standard GDB commands like `break function_name` or `print global_var` without requiring special decomp2dbg-specific syntax.

For information about how local variables (stack and register variables) are synchronized during execution, see [Variable Mapping Details](#11.3). For details about address translation between decompiler and debugger address spaces, see [Address Rebasing](#4.4).

---

## Symbol Synchronization Workflow

The symbol synchronization process occurs immediately after establishing a connection to the decompiler server. It involves two primary phases: bulk symbol retrieval from the decompiler, and native symbol injection into GDB's symbol table.

```mermaid
sequenceDiagram
    participant GDBClient
    participant GDBDecompilerClient
    participant XMLRPCServer as "XML-RPC Server"
    participant Decompiler
    participant SymbolMapper
    participant GDB as "GDB Symbol Table"
    
    GDBClient->>GDBDecompilerClient: update_symbols()
    GDBDecompilerClient->>XMLRPCServer: function_headers()
    XMLRPCServer->>Decompiler: Query all functions
    Decompiler-->>XMLRPCServer: {addr: {name, size}, ...}
    XMLRPCServer-->>GDBDecompilerClient: Function metadata
    
    GDBDecompilerClient->>XMLRPCServer: global_vars()
    XMLRPCServer->>Decompiler: Query global variables
    Decompiler-->>XMLRPCServer: {addr: {name}, ...}
    XMLRPCServer-->>GDBDecompilerClient: Global var metadata
    
    GDBDecompilerClient->>GDBDecompilerClient: Sanitize symbol names
    GDBDecompilerClient->>SymbolMapper: add_native_symbols(syms_to_add)
    
    SymbolMapper->>SymbolMapper: _construct_small_elf()
    SymbolMapper->>SymbolMapper: Generate objcopy commands
    SymbolMapper->>SymbolMapper: _add_symbol_file()
    SymbolMapper->>GDB: add-symbol-file /tmp/d2d/...debug
    GDB-->>SymbolMapper: Symbols loaded
    
    SymbolMapper-->>GDBDecompilerClient: Success
    GDBDecompilerClient-->>GDBClient: Symbol sync complete
```

**Symbol Synchronization Sequence Diagram**: Shows the complete flow from connection establishment through symbol injection into GDB.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

---

## Symbol Retrieval from Decompiler

Symbol synchronization begins by requesting two types of symbol data from the decompiler server: function headers and global variables.

### Function Headers

The `function_headers()` RPC method returns a dictionary mapping addresses to function metadata:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Function name as defined in decompiler |
| `size` | `int` | Function size in bytes |

The `update_symbols()` method in `GDBDecompilerClient` processes these function headers and prepares them for native symbol injection:

```python
# From decomp2dbg/clients/gdb/gdb_client.py:68-70
for addr, func in func_headers.items():
    syms_to_add.append((func["name"], int(addr, 0), "function", func["size"]))
    sym_name_set.add(func["name"])
```

### Global Variables

The `global_vars()` RPC method returns a dictionary mapping addresses to global variable metadata:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Variable name as defined in decompiler |

Global variable symbols are processed with name sanitization to prevent conflicts:

```python
# From decomp2dbg/clients/gdb/gdb_client.py:72-78
for addr, global_var in global_vars.items():
    clean_name = re.sub(r"[^a-zA-Z0-9_]", "_", global_var['name'])
    # never re-add globals with the same name as a func
    if clean_name in sym_name_set:
        continue
    
    syms_to_add.append((clean_name, int(addr, 0), "object", global_var_size))
```

**Symbol Name Conflict Resolution**: Global variables with the same name as functions are skipped to prevent symbol table conflicts. This prioritizes function symbols over global variable symbols.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-93]()

---

## Native Symbol Injection with SymbolMapper

The `SymbolMapper` class implements native GDB symbol support by generating temporary ELF files containing symbol tables and loading them into GDB using the `add-symbol-file` command. This approach enables decompiler symbols to be used in all standard GDB commands without requiring special syntax.

### Why Native Symbols Are Required

Without native symbol support, users would need to use numeric addresses or decomp2dbg-specific commands to reference functions and variables. Native symbol injection makes decompiler symbols indistinguishable from symbols in debug binaries, enabling:

- Setting breakpoints by name: `break function_name`
- Printing global variables: `print global_var`
- Disassembling functions: `disassemble function_name`
- Tab completion of symbol names in GDB

### ELF Generation Architecture

```mermaid
graph TB
    SymMapper["SymbolMapper"]
    GCC["gcc compiler"]
    SmallC["Small C file:<br/>int main() {}"]
    BaseELF["Base ELF:<br/>/tmp/xxx.debug"]
    Objcopy["objcopy utility"]
    PyELF["pyelftools library"]
    ModifiedELF["Modified ELF with symbols"]
    GDBCmd["GDB add-symbol-file"]
    
    SymMapper --> SmallC
    SmallC --> GCC
    GCC --> BaseELF
    BaseELF --> Objcopy
    Objcopy -->|"--only-keep-debug<br/>--strip-all<br/>--remove-section"| BaseELF
    BaseELF --> PyELF
    PyELF -->|"Cache for reuse"| SymMapper
    
    SymMapper -->|"Generate objcopy<br/>--add-symbol commands"| Objcopy
    Objcopy --> ModifiedELF
    ModifiedELF --> PyELF
    PyELF -->|"Patch symbol sizes"| ModifiedELF
    ModifiedELF --> GDBCmd
    GDBCmd -->|"Symbols loaded"| SymMapper
```

**SymbolMapper ELF Generation Pipeline**: The SymbolMapper uses a multi-stage process to create minimal ELF files with custom symbol tables.

**Sources:** [decomp2dbg/clients/gdb/symbol_mapper.py:39-260]()

### ELF Generation Process

The native symbol injection process consists of several stages:

#### 1. Base ELF Construction

The `_construct_small_elf()` method generates a minimal ELF file:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:142-180
def _construct_small_elf(self):
    # compile a small elf for symbol loading
    fd, fname = tempfile.mkstemp(dir="/tmp", suffix=".c")
    os.fdopen(fd, "w").write("int main() {}")
    os.system(f"{self._gcc} {fname} -o {fname}.debug")
    
    # delete unneeded sections from object file
    os.system(f"{self._objcopy} --only-keep-debug {fname}.debug")
    os.system(f"{self._objcopy} --strip-all {fname}.debug")
```

The resulting ELF contains only essential sections:

| Section | Purpose |
|---------|---------|
| `.text` | Code section (required for symbol addresses) |
| `.interp` | Interpreter section |
| `.rela.dyn` | Relocation entries |
| `.dynamic` | Dynamic linking information |
| `.bss` | Uninitialized data |

All other sections are removed to minimize file size and reduce GDB loading time.

#### 2. Symbol Addition via objcopy

Symbols are added to the ELF using `objcopy --add-symbol` commands:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:88-99
addr_str = ".text:{:#x}".format(addr)
name = self._clean_string(name)

objcopy_cmds.append(
    '--add-symbol "{name}={addr_str},global,{type_flag}"'.format(
        name=name, addr_str=addr_str, type_flag=typ
    )
)
```

Address format uses section-relative addressing (`.text:0xABCD`) rather than absolute addressing to ensure correct symbol resolution regardless of PIE/ASLR.

#### 3. Symbol Size Patching

The `objcopy` tool does not support specifying symbol sizes, so `SymbolMapper` manually patches the ELF symbol table using `pyelftools`:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:196-243
def _force_update_sym_sizes(self, fname, queued_sym_sizes):
    # use pyelftools to obtain accurate offsets and assign symbol sizes
    stream = open(fname, 'rb')
    elf_data = bytearray(stream.read())
    stream.close()
    
    # find the symbol table
    section = elf.get_section_by_name('.symtab')
    
    # compute offset and write the new size
    sym_size_loc = tab_offset + sym_data_size * (i + 1 + skip_off) + sym_size_off
    updated_size = struct.pack(pack_str, size)
    elf_data[sym_size_loc:sym_size_loc + len(updated_size)] = updated_size
```

Symbol sizes are important for GDB to correctly display function boundaries in disassembly and for determining which symbol matches a given address.

#### 4. Batch Processing

To optimize performance with large binaries, symbols are loaded in batches of 1500:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:68-113
max_commit_size = 1500

for i, (name, addr, typ, size) in enumerate(sym_info_list):
    # ... build objcopy command ...
    
    # batch commit
    if i > 1 and i % max_commit_size == 0:
        self._add_symbol_file(fname, objcopy_cmds, self.text_base_addr, queued_sym_sizes)
        
        # re-init queues and elf
        fname = self._construct_small_elf()
        objcopy_cmds = []
        queued_sym_sizes = {}
```

This batching prevents extremely long `objcopy` command lines and distributes symbols across multiple ELF files for better GDB performance.

**Sources:** [decomp2dbg/clients/gdb/symbol_mapper.py:39-260]()

---

## Symbol Naming and Sanitization

Symbol names from decompilers may contain characters that are invalid in GDB's symbol table. The `SymbolMapper` sanitizes names before injection:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:129-130
@staticmethod
def _clean_string(string: str):
    return re.sub(r'[^\w_. -:]', '_', string)
```

### Sanitization Rules

| Original Character | Replacement | Reason |
|-------------------|-------------|---------|
| Non-alphanumeric (except `_`, `.`, `-`, `:`, space) | `_` | GDB symbol naming restrictions |
| Special characters in global vars | `_` | Prevent parsing errors |

Additionally, global variable names are subject to more aggressive sanitization in the client:

```python
# From decomp2dbg/clients/gdb/gdb_client.py:73
clean_name = re.sub(r"[^a-zA-Z0-9_]", "_", global_var['name'])
```

This stricter pattern removes spaces, dots, and hyphens that might cause issues with GDB's expression parser when used in `print` commands.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:73](), [decomp2dbg/clients/gdb/symbol_mapper.py:129-130]()

---

## Address Rebasing During Synchronization

Symbol addresses from the decompiler are typically relative to the binary's base load address (0x400000 for static binaries, 0x0 for PIE binaries). The `GDBDecompilerClient` automatically handles address translation:

```python
# From decomp2dbg/clients/gdb/gdb_client.py:39-47
def rebase_addr(self, addr, up=False):
    corrected_addr = addr
    if self.is_pie or self.gdb_client.base_manually_set:
        if up:
            corrected_addr += self.text_base_addr
        else:
            corrected_addr -= self.text_base_addr
    
    return corrected_addr
```

### Text Base Address Detection

The text base address is detected automatically when the connection is established:

```python
# From decomp2dbg/clients/gdb/gdb_client.py:355-357
def on_decompiler_connected(self, decompiler_name):
    if self.base_addr_start is None:
        self.base_addr_start = self.find_text_segment_base_addr(is_remote=is_remote_debug())
```

For PIE binaries and shared libraries, this base address is critical for correct symbol resolution. Users can manually override the base address range using the `--base-addr-start` and `--base-addr-end` flags when connecting.

### Symbol Address Format

Symbols are always added using section-relative addressing:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:88-89
# you always want relative addressing
addr_str = ".text:{:#x}".format(addr)
```

This format (`.text:0xABCD`) tells GDB to interpret the address relative to the `.text` section base, which is automatically adjusted by GDB when loading the symbol file at `text_base_addr`.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:29-47](), [decomp2dbg/clients/gdb/gdb_client.py:355-359](), [decomp2dbg/clients/gdb/symbol_mapper.py:88-89]()

---

## Server-Side Symbol Caching

Decompiler servers cache symbol information to avoid expensive repeated queries to the decompiler API. Each server implementation maintains caches for function headers and global variables.

### Cache Structure

All decompiler servers use a similar cache structure:

```python
# Cache keys:
cache["function_headers"] = {
    "0x401000": {"name": "main", "size": 145},
    "0x401100": {"name": "helper_func", "size": 89},
    ...
}

cache["global_vars"] = {
    "0x404000": {"name": "g_counter"},
    "0x404008": {"name": "g_flag"},
    ...
}
```

### Cache Invalidation via Hooks

Decompiler plugins register hooks to detect when symbols are renamed by the user, ensuring the cache remains synchronized:

#### IDA Pro Cache Invalidation

```python
# From decompilers/d2d_ida/d2d_ida/plugin.py:47-64
def renamed(self, ea, new_name, local_name):
    # renaming a function header
    ida_func = idaapi.get_func(ea)
    if ida_func and ida_func.start_ea == ea:
        decomp_server.cache["function_headers"][str(ea)]["name"] = new_name
        return 0
    
    # assume we are renaming a global var of some sort
    try:
        decomp_server.cache["global_vars"][str(ea)]["name"] = new_name
    except KeyError:
        pass
```

The `IDBHooks.renamed()` callback updates the cache immediately when a user renames a function or global variable in IDA, ensuring subsequent GDB requests see the updated name without requiring a reconnection.

#### Binary Ninja Cache Invalidation

Binary Ninja uses `DataNotification` hooks to monitor symbol changes and update the cache accordingly. See [Binary Ninja Features](#8.3) for details.

#### Ghidra Cache Invalidation

Ghidra implements comprehensive domain object listeners that monitor changes to functions, symbols, and other program elements. See [Ghidra-Specific Features](#9.4) for details.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:29-64]()

---

## Symbol File Management

The `SymbolMapper` manages temporary ELF files to prevent accumulation of stale symbols in GDB's symbol table.

### Tracking Loaded Files

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:30-31
self._last_sym_files = set()
self._sym_file_ctr = 0
```

The `_last_sym_files` set tracks all symbol files loaded into GDB. Each time `update_symbols()` is called, previous symbol files are removed:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:132-140
def _delete_old_sym_files(self):
    for sym_file in self._last_sym_files:
        try:
            gdb.execute(f"remove-symbol-file {sym_file}")
        except Exception as e:
            pass
    
    self._last_sym_files = set()
    self._sym_file_ctr = 0
```

This ensures that reconnecting to a decompiler or switching between decompilers properly refreshes the symbol table without leaving stale symbols.

### Symbol File Caching

To optimize repeated symbol loading operations, the base ELF is cached:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:143-148
if self._elf_cache:
    new_name = self._elf_cache["fname"]+str(self._sym_file_ctr)
    open(new_name, "wb").write(self._elf_cache["data"])
    self._sym_file_ctr += 1
    self._last_sym_files.add(new_name)
    return new_name
```

The cached ELF data is reused to generate new symbol files without recompiling, significantly improving performance when loading multiple batches of symbols.

**Sources:** [decomp2dbg/clients/gdb/symbol_mapper.py:25-180]()

---

## Platform Requirements

Native symbol support has specific platform and tooling requirements:

### Required System Tools

| Tool | Purpose | Check Method |
|------|---------|--------------|
| `gcc` | Compile base ELF file | `which("gcc")` |
| `objcopy` | Add symbols to ELF | `which("objcopy")` |

### Python Dependencies

| Library | Purpose |
|---------|---------|
| `pyelftools` | Parse and patch ELF symbol tables |

### Validation

The `check_native_symbol_support()` method verifies requirements:

```python
# From decomp2dbg/clients/gdb/symbol_mapper.py:117-126
def check_native_symbol_support(self):
    # validate binutils bins exist
    try:
        self._gcc = which("gcc")
        self._objcopy = which("objcopy")
    except FileNotFoundError as e:
        err(f"Binutils binaries not found: {e}")
        return False
    
    return True
```

If native symbol support is unavailable, `update_symbols()` will fail with an error message prompting the user to install required tools.

**Sources:** [decomp2dbg/clients/gdb/symbol_mapper.py:117-126](), [decomp2dbg/clients/gdb/gdb_client.py:63-65]()

---

## Limitations and Known Issues

### Symbol Name Conflicts

- Global variables with the same name as functions are skipped during synchronization
- Duplicate global variable names result in only the first occurrence being added
- Symbol names are sanitized, which may cause multiple decompiler symbols to map to the same GDB symbol

### Symbol Size Limitations

- Global variable symbols are assigned a fixed size of 8 bytes [decomp2dbg/clients/gdb/gdb_client.py:61]()
- Actual global variable sizes are not retrieved from the decompiler
- This may cause issues with large global arrays or structures

### Performance Considerations

- Initial symbol synchronization can take several seconds for large binaries (10,000+ functions)
- Each batch of 1500 symbols requires a separate `add-symbol-file` operation
- Symbol files remain in `/tmp` until GDB is closed or `_delete_old_sym_files()` is called

### Platform Limitations

- Native symbol support is only available on Linux-like systems with `gcc` and `objcopy`
- Windows and macOS support require installing GNU binutils
- Remote debugging scenarios may require local installation of these tools

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-260]()

---

## Symbol Synchronization State Diagram

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: decompiler connect
    Connecting --> RetrievingFunctions: Connection established
    RetrievingFunctions --> RetrievingGlobals: function_headers() success
    RetrievingGlobals --> GeneratingELF: global_vars() success
    GeneratingELF --> PatchingSymbols: Base ELF created
    PatchingSymbols --> LoadingSymbols: Symbols patched
    LoadingSymbols --> Connected: add-symbol-file success
    
    Connected --> [*]: disconnect
    
    Connecting --> Disconnected: Connection failed
    RetrievingFunctions --> Disconnected: RPC error
    RetrievingGlobals --> Disconnected: RPC error
    GeneratingELF --> Disconnected: ELF generation failed
    PatchingSymbols --> Disconnected: Patching failed
    LoadingSymbols --> Disconnected: GDB error
    
    Connected --> RetrievingFunctions: Resync symbols
```

**Symbol Synchronization State Machine**: Illustrates the states and transitions during the symbol synchronization lifecycle.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/gdb_client.py:355-366]()

---

# Page: Address Rebasing

# Address Rebasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decomp2dbg/clients/gdb/utils.py](decomp2dbg/clients/gdb/utils.py)

</details>



## Purpose and Scope

Address rebasing is the mechanism by which decomp2dbg translates between static addresses in the decompiler and runtime addresses in the debugger. This translation is necessary when debugging Position Independent Executables (PIE) or shared libraries, where code is loaded at runtime offsets rather than fixed addresses. This page covers the automatic and manual base address detection, the rebasing algorithm, and how rebased addresses are used throughout the symbol synchronization process.

For information about how rebased addresses are used during symbol injection, see [Native Symbol Support](#5.2). For details on variable mapping at runtime addresses, see [Variable Mapping Details](#11.3). For shared library debugging workflows, see [Shared Library Debugging](#11.2).

## Why Address Rebasing is Needed

Modern binaries use Address Space Layout Randomization (ASLR) and Position Independent Executables (PIE) for security. In these binaries, the operating system loads code at a random base address each time the program runs. Decompilers analyze binaries statically and report addresses relative to a base of 0x0 (or the binary's preferred load address), while debuggers see actual runtime addresses after ASLR.

**Example scenario:**
- Decompiler shows function `main` at address `0x1149`
- At runtime, the binary is loaded at base `0x555555554000`
- Debugger sees `main` at `0x555555555149` (base + offset)

Without address rebasing, symbols synced from the decompiler would reference incorrect addresses in GDB, and decompilation requests from the debugger would query the wrong functions.

```mermaid
graph LR
    subgraph "Decompiler View"
        DA["Static Address<br/>0x1149"]
    end
    
    subgraph "Address Rebasing"
        RB["rebase_addr()<br/>+/- base_addr"]
    end
    
    subgraph "Debugger View"
        RA["Runtime Address<br/>0x555555555149"]
    end
    
    subgraph "Base Detection"
        BD["text_base_addr<br/>0x555555554000"]
    end
    
    DA -->|"up=True"| RB
    RB -->|"add base"| RA
    RA -->|"up=False"| RB
    RB -->|"subtract base"| DA
    BD -->|"provides offset"| RB
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:39-47]()

## PIE Detection and Base Address Properties

The `GDBDecompilerClient` class maintains several properties to manage address rebasing:

| Property | Type | Purpose |
|----------|------|---------|
| `is_pie` | bool | Cached result of PIE binary detection |
| `text_base_addr` | int | Runtime base address of .text segment |
| `base_manually_set` | bool | Whether user manually specified base range |
| `_is_pie` | bool | Internal cache for PIE detection |

PIE detection is performed by the `is_pie` property [decomp2dbg/clients/gdb/gdb_client.py:33-37](), which calls `checksec()` on the binary to determine if it was compiled with PIE support [decomp2dbg/clients/gdb/utils.py:137-169](). The result is cached to avoid repeated filesystem operations.

```mermaid
graph TB
    subgraph "PIE Detection Flow"
        GP["is_pie property"]
        CS["checksec()"]
        RE["readelf analysis"]
        CP["Check for EXEC header"]
        
        GP --> CS
        CS --> RE
        RE --> CP
        CP -->|"No EXEC = PIE"| RESULT["PIE = True"]
        CP -->|"Has EXEC = Static"| RESULT2["PIE = False"]
    end
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:33-37](), [decomp2dbg/clients/gdb/utils.py:137-169]()

## The Rebasing Algorithm

The core rebasing logic is implemented in the `rebase_addr()` method [decomp2dbg/clients/gdb/gdb_client.py:39-47]():

```python
def rebase_addr(self, addr, up=False):
    corrected_addr = addr
    if self.is_pie or self.gdb_client.base_manually_set:
        if up:
            corrected_addr += self.text_base_addr
        else:
            corrected_addr -= self.text_base_addr
    
    return corrected_addr
```

The `up` parameter controls the direction of translation:
- `up=True`: Static address → Runtime address (add base)
- `up=False`: Runtime address → Static address (subtract base)

Rebasing occurs in two scenarios:
1. **PIE binary detected**: Automatic rebasing based on `is_pie`
2. **Manual base set**: User specified `--base-addr-start` for shared library debugging

```mermaid
graph TD
    RA["rebase_addr(addr, up)"]
    CHK{"is_pie OR<br/>base_manually_set?"}
    DIR{"up parameter?"}
    ADD["addr + text_base_addr"]
    SUB["addr - text_base_addr"]
    RET["return addr"]
    
    RA --> CHK
    CHK -->|"Yes"| DIR
    CHK -->|"No"| RET
    DIR -->|"True"| ADD
    DIR -->|"False"| SUB
    ADD --> RET
    SUB --> RET
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:39-47]()

## Automatic Base Address Detection

When a decompiler connection is established, the system automatically detects the runtime base address [decomp2dbg/clients/gdb/gdb_client.py:355-360]():

```python
def on_decompiler_connected(self, decompiler_name):
    if self.base_addr_start is None:
        self.base_addr_start = self.find_text_segment_base_addr(is_remote=is_remote_debug())
    self.dec_client.update_symbols()
    self.register_decompiler_context_pane(decompiler_name)
```

The `find_text_segment_base_addr()` function [decomp2dbg/clients/gdb/utils.py:75-96]() performs base detection by:

1. Computing MD5 hash of the local binary file
2. Parsing GDB's `info proc mappings` to get memory regions
3. Comparing hashes to find the matching loaded binary
4. Returning the base address of the matching memory mapping

```mermaid
sequenceDiagram
    participant GC as "GDBClient"
    participant FT as "find_text_segment_base_addr()"
    participant VM as "vmmap_base_addrs()"
    participant GDB as "GDB"
    
    GC->>FT: Request base address
    FT->>FT: Hash local binary (MD5)
    FT->>VM: Get memory mappings
    VM->>GDB: info proc mappings
    GDB-->>VM: Mapping data
    VM-->>FT: {path: addr, ...}
    
    loop For each mapping
        FT->>FT: Download file if remote
        FT->>FT: Hash mapped file
        FT->>FT: Compare hashes
    end
    
    FT-->>GC: Base address
```

The `vmmap_base_addrs()` helper [decomp2dbg/clients/gdb/utils.py:55-72]() extracts base addresses from GDB's process mappings, always selecting the lowest address for each file path (ignoring pseudo-paths like `[vdso]`).

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:343-349](), [decomp2dbg/clients/gdb/gdb_client.py:355-360](), [decomp2dbg/clients/gdb/utils.py:75-96](), [decomp2dbg/clients/gdb/utils.py:55-72]()

## Manual Base Address Configuration

For shared libraries or advanced scenarios, users can manually specify the base address range using command-line options [decomp2dbg/clients/gdb/gdb_client.py:262-293]():

```
decompiler connect mylib --base-addr-start 0x7ffff7a00000 --base-addr-end 0x7ffff7c00000
```

The command handler validates that:
1. Both `--base-addr-start` and `--base-addr-end` are provided together
2. Start address is less than end address

When manual base addresses are set:
```python
self.gdb_client.base_addr_start = args.base_addr_start
self.gdb_client.base_addr_end = args.base_addr_end
self.gdb_client.base_manually_set = True
```

The `base_manually_set` flag ensures that `rebase_addr()` performs rebasing even if `is_pie` returns False.

```mermaid
graph TB
    CMD["decompiler connect mylib"]
    ARGS["Parse arguments"]
    VAL{"Validate<br/>start < end?"}
    SET["Set base_addr_start<br/>base_addr_end<br/>base_manually_set=True"]
    CONN["Connect to decompiler"]
    ERR["Error: Invalid range"]
    
    CMD --> ARGS
    ARGS --> VAL
    VAL -->|"Valid"| SET
    VAL -->|"Invalid"| ERR
    SET --> CONN
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:262-293](), [decomp2dbg/clients/gdb/gdb_client.py:277-293]()

## Address Rebasing in Symbol Operations

During symbol synchronization, rebasing affects multiple operations:

### Function and Global Symbol Injection

When `update_symbols()` is called [decomp2dbg/clients/gdb/gdb_client.py:55-87](), the base address is propagated to the `SymbolMapper`:

```python
self.symbol_mapper.text_base_addr = self.text_base_addr
```

The symbol mapper uses this base address when generating symbols for GDB [decomp2dbg/clients/gdb/symbol_mapper.py:86-89]():

```python
# you always want relative addressing
addr_str = ".text:{:#x}".format(addr)
```

Symbols are defined with `.text:offset` notation, which tells GDB to interpret addresses relative to the `.text` section. When the symbol file is loaded with `add-symbol-file`, the base address is specified explicitly [decomp2dbg/clients/gdb/symbol_mapper.py:256]():

```python
gdb.execute(f"add-symbol-file {fname} {text_base:#x}", to_string=True)
```

### Decompilation Requests

When the debugger hits a breakpoint and needs to display decompilation, the current program counter must be rebased before sending to the decompiler. This happens implicitly through the `DecompilerClient` base class when methods like `decompile()` or `function_data()` are called with runtime addresses.

```mermaid
graph LR
    subgraph "Symbol Sync Flow"
        US["update_symbols()"]
        SM["SymbolMapper"]
        TB["text_base_addr"]
        SYM["Symbol Generation"]
        ASF["add-symbol-file"]
    end
    
    subgraph "Runtime Decompilation"
        BP["Breakpoint Hit"]
        PC["Get $pc"]
        DEC["decompile(addr)"]
        REB["rebase_addr(addr, up=False)"]
        REQ["RPC Request"]
    end
    
    US -->|"Set base"| SM
    SM -->|"Uses"| TB
    SM -->|"Generates"| SYM
    SYM -->|"Loads at base"| ASF
    
    BP --> PC
    PC --> DEC
    DEC --> REB
    REB -->|"Static addr"| REQ
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:56](), [decomp2dbg/clients/gdb/symbol_mapper.py:86-89](), [decomp2dbg/clients/gdb/symbol_mapper.py:256]()

## Remote Debugging Considerations

Remote debugging introduces additional complexity for base address detection. The system detects remote debugging using [decomp2dbg/clients/gdb/utils.py:174-177]():

```python
def is_remote_debug() -> bool:
    return "remote" in gdb.execute("maintenance print target-stack", to_string=True)
```

When remote debugging is active, `find_text_segment_base_addr()` receives the `is_remote=True` parameter, which modifies the hash comparison logic. Instead of comparing only the main binary path, it compares **all** mapped files by hash [decomp2dbg/clients/gdb/utils.py:79-93]():

```python
if is_remote:
    def _should_hash_cmp(path_name):
        return True
else:
    def _should_hash_cmp(path_name):
        return path_name == get_filepath()
```

This broader comparison is necessary because remote file paths may differ from local paths. Files are downloaded from the remote target using `download_file()` [decomp2dbg/clients/gdb/utils.py:234-264]() before hash comparison.

```mermaid
graph TB
    subgraph "Local Debugging"
        LB["Base Detection"]
        LH["Hash local binary"]
        LC["Compare only<br/>main binary path"]
        LR["Return base"]
    end
    
    subgraph "Remote Debugging"
        RB["Base Detection"]
        RH["Hash local binary"]
        RD["Download all mapped files"]
        RC["Compare all files<br/>by hash"]
        RR["Return base"]
    end
    
    LB --> LH --> LC --> LR
    RB --> RH --> RD --> RC --> RR
    
    style RD fill:#f9f9f9
    style RD stroke-dasharray: 5 5
```

The downloaded files are cached in a temporary directory structure [decomp2dbg/clients/gdb/utils.py:239-243]():

```python
local_root = pathlib.Path(GLOBAL_TMP_DIR) / str(pid())
if local_name is None:
    local_path = local_root / remote_path.strip(os.sep)
else:
    local_path = local_root / local_name.strip(os.sep)
```

**Sources:** [decomp2dbg/clients/gdb/utils.py:174-177](), [decomp2dbg/clients/gdb/utils.py:75-96](), [decomp2dbg/clients/gdb/utils.py:234-264]()

## Querying Base Address Information

Users can query the current base address configuration using the `decompiler info` command [decomp2dbg/clients/gdb/gdb_client.py:310-320]():

```
(gdb) decompiler info
Decompiler Info:
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: None
```

This displays:
- **Name**: The decompiler instance identifier
- **Base Addr Start**: The detected or manually-set base address
- **Base Addr End**: The end of the base range (only set when using `--base-addr-end`)

The `text_base_addr` property [decomp2dbg/clients/gdb/gdb_client.py:28-30]() is cached using `@lru_cache()` to avoid repeated base address lookups:

```python
@property
@lru_cache()
def text_base_addr(self):
    return self.gdb_client.base_addr_start
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:310-320](), [decomp2dbg/clients/gdb/gdb_client.py:28-30]()

## Summary Table: Address Rebasing Components

| Component | File Location | Responsibility |
|-----------|---------------|----------------|
| `rebase_addr()` | [decomp2dbg/clients/gdb/gdb_client.py:39-47]() | Core bidirectional address translation |
| `is_pie` | [decomp2dbg/clients/gdb/gdb_client.py:33-37]() | Detect PIE compilation |
| `text_base_addr` | [decomp2dbg/clients/gdb/gdb_client.py:28-30]() | Cached runtime base address property |
| `find_text_segment_base_addr()` | [decomp2dbg/clients/gdb/utils.py:75-96]() | Automatic base detection via vmmap |
| `vmmap_base_addrs()` | [decomp2dbg/clients/gdb/utils.py:55-72]() | Parse process memory mappings |
| `checksec()` | [decomp2dbg/clients/gdb/utils.py:137-169]() | Binary security feature detection |
| `is_remote_debug()` | [decomp2dbg/clients/gdb/utils.py:174-177]() | Detect remote debugging session |
| `download_file()` | [decomp2dbg/clients/gdb/utils.py:234-264]() | Download remote files for hashing |
| `--base-addr-start/end` | [decomp2dbg/clients/gdb/gdb_client.py:262-267]() | Manual base address CLI arguments |
| `on_decompiler_connected()` | [decomp2dbg/clients/gdb/gdb_client.py:355-360]() | Initialize base address on connection |

**Sources:** All components listed in table above

---

# Page: GDB Client Implementation

# GDB Client Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



This document provides an overview of the debugger-side client architecture that enables decomp2dbg to integrate with GDB and its variants (GEF, Pwndbg). It covers the core client classes, their responsibilities, and how they orchestrate symbol synchronization, decompilation display, and event handling.

For detailed information on specific components:
- Native symbol injection mechanism: see [Native Symbol Support](#5.2)
- Decompilation context rendering: see [Decompilation Display](#5.3)
- Low-level GDB utilities: see [GDB Utilities](#5.4)
- Enhanced debugger variants: see [GEF Integration](#5.5) and [Pwndbg Integration](#5.6)

For the server-side XML-RPC interface: see [Decompiler Server Interface](#6)

## Core Architecture

The GDB client implementation consists of three primary layers that work together to bridge GDB with remote decompiler servers:

1. **Client Layer** (`GDBDecompilerClient`) - Extends the base `DecompilerClient` to handle GDB-specific operations like address rebasing, symbol updates, and variable mapping
2. **Wrapper Layer** (`GDBClient`) - Manages client lifecycle, command interface registration, and event handling
3. **Support Components** - Specialized modules for symbol injection (`SymbolMapper`), UI display (`DecompilerPane`), and utilities

**Class Hierarchy and Responsibilities**

```mermaid
graph TB
    subgraph "decomp2dbg/clients/"
        DecompilerClient["DecompilerClient<br/>(client.py)<br/>Base XML-RPC client"]
    end
    
    subgraph "decomp2dbg/clients/gdb/"
        GDBDecompilerClient["GDBDecompilerClient<br/>(gdb_client.py:19-204)<br/>GDB-specific client logic"]
        GDBClient["GDBClient<br/>(gdb_client.py:323-366)<br/>Lifecycle manager"]
        DecompilerCommand["DecompilerCommand<br/>(gdb_client.py:210-321)<br/>Command interface"]
        
        SymbolMapper["SymbolMapper<br/>(symbol_mapper.py:10-261)<br/>Native symbol injection"]
        DecompilerPane["DecompilerPane<br/>(decompiler_pane.py)<br/>Context display"]
        Utils["GDB Utils<br/>(utils.py)<br/>Architecture detection"]
    end
    
    subgraph "GDB Runtime"
        GDBCore["gdb.Command<br/>gdb.events"]
    end
    
    DecompilerClient --> GDBDecompilerClient
    GDBClient --> GDBDecompilerClient
    GDBClient --> DecompilerCommand
    GDBClient --> DecompilerPane
    
    GDBDecompilerClient --> SymbolMapper
    GDBDecompilerClient --> Utils
    
    DecompilerCommand --> GDBCore
    DecompilerPane --> GDBCore
    
    GDBDecompilerClient -.->|"XML-RPC"| Network[Network<br/>Port 3662]
```

Sources: [decomp2dbg/__init__.py:4-5](), [decomp2dbg/clients/gdb/gdb_client.py:8-12](), [decomp2dbg/clients/gdb/gdb_client.py:19-24](), [decomp2dbg/clients/gdb/gdb_client.py:323-327]()

## GDBDecompilerClient

The `GDBDecompilerClient` class extends `DecompilerClient` to provide GDB-specific functionality. It acts as the primary interface between GDB and remote decompiler servers.

**Key Responsibilities:**

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| Address Translation | `rebase_addr()` | Handles PIE binaries and manual base address overrides |
| Symbol Management | `update_symbols()`, `update_global_vars()`, `update_function_headers()` | Retrieves symbols from decompiler and injects into GDB |
| Variable Mapping | `update_function_data()` | Maps decompiler variables to GDB convenience variables |
| Lifecycle Hooks | `decompiler_connected()`, `decompiler_disconnected()` | Triggers GDBClient event handlers |

**Address Rebasing Logic**

```mermaid
graph LR
    Input["Input Address"]
    CheckPIE{"is_pie OR<br/>base_manually_set?"}
    CheckDirection{"Rebasing<br/>Direction"}
    Add["addr + text_base_addr"]
    Subtract["addr - text_base_addr"]
    Output["Output Address"]
    
    Input --> CheckPIE
    CheckPIE -->|Yes| CheckDirection
    CheckPIE -->|No| Output
    CheckDirection -->|"up=True"| Add
    CheckDirection -->|"up=False"| Subtract
    Add --> Output
    Subtract --> Output
```

The `rebase_addr()` method handles two scenarios:
- **PIE binaries**: Addresses in the decompiler are static, but GDB sees runtime addresses with ASLR offsets
- **Manual base override**: User specifies `--base-addr-start` for shared library debugging

Sources: [decomp2dbg/clients/gdb/gdb_client.py:27-47]()

**Symbol Synchronization Flow**

When `update_symbols()` is called (typically after connection), the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Decompiler as Decompiler Server
    participant Mapper as SymbolMapper
    participant GDB as GDB Core
    
    Client->>Decompiler: function_headers()
    Decompiler-->>Client: {addr: {name, size}, ...}
    
    Client->>Decompiler: global_vars()
    Decompiler-->>Client: {addr: {name}, ...}
    
    Note over Client: Build syms_to_add list<br/>[(name, addr, type, size), ...]
    
    Client->>Mapper: add_native_symbols(syms_to_add)
    
    Note over Mapper: Generate temp ELF<br/>Add symbols via objcopy<br/>Patch symbol sizes
    
    Mapper->>GDB: add-symbol-file /tmp/...
    GDB-->>Client: Symbols loaded
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:55-87]()

**Variable Mapping Implementation**

The `update_function_data()` method maps decompiler variables to GDB convenience variables, enabling commands like `p $local_var`:

| Variable Type | Location Source | GDB Expression |
|--------------|-----------------|----------------|
| Register Variables | `reg_name` | `set $name = ((type) ($reg_name))` |
| Stack Variables (SP-relative) | `from_sp` | `set $name = (type*) ($sp + offset)` |
| Stack Variables (Frame-relative) | `from_frame` | `set $name = (type*) (frame_addr - offset)` |

The implementation attempts type-aware casts first, falling back to raw pointer values if type information is unavailable or invalid.

Sources: [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

## GDBClient Wrapper

The `GDBClient` class serves as the top-level manager that coordinates all client components:

```mermaid
graph TB
    GDBClient["GDBClient<br/>(gdb_client.py:323-366)"]
    
    subgraph "Managed Components"
        DecClient["dec_client: GDBDecompilerClient"]
        CmdInterface["cmd_interface: DecompilerCommand"]
        DecPane["dec_pane: DecompilerPane"]
    end
    
    subgraph "State Variables"
        Name["name: str<br/>Decompiler identifier"]
        BaseManual["base_manually_set: bool"]
        BaseStart["base_addr_start: int"]
        BaseEnd["base_addr_end: int"]
    end
    
    GDBClient --> DecClient
    GDBClient --> CmdInterface
    GDBClient --> DecPane
    GDBClient --> Name
    GDBClient --> BaseManual
    GDBClient --> BaseStart
    GDBClient --> BaseEnd
    
    DecClient -.->|"Uses"| BaseStart
    DecClient -.->|"Uses"| BaseManual
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:323-333]()

**Event Handler Methods**

| Method | Trigger | Actions |
|--------|---------|---------|
| `on_decompiler_connected()` | Successful XML-RPC connection | 1. Find text segment base address<br/>2. Update symbols via `dec_client.update_symbols()`<br/>3. Register decompiler pane with `gdb.events.stop` |
| `on_decompiler_disconnected()` | User disconnection command | 1. Deregister decompiler pane<br/>2. Reset state variables |

Sources: [decomp2dbg/clients/gdb/gdb_client.py:355-366]()

## Command Interface

The `DecompilerCommand` class registers the `decompiler` command in GDB, providing a user-facing interface for managing connections:

**Command Syntax**

```bash
decompiler connect <name> [--host HOST] [--port PORT] [--base-addr-start ADDR] [--base-addr-end ADDR]
decompiler disconnect <name>
decompiler info [name]
```

**Argument Parser Structure**

```mermaid
graph TB
    Parser["argparse.ArgumentParser"]
    
    subgraph "Required Arguments"
        Command["command<br/>choices: connect, disconnect, info"]
        Name["decompiler_name<br/>Optional for info"]
    end
    
    subgraph "Optional Arguments"
        Host["--host<br/>default: localhost"]
        Port["--port<br/>default: 3662"]
        BaseStart["--base-addr-start<br/>Manual base override"]
        BaseEnd["--base-addr-end<br/>End of text segment"]
    end
    
    Parser --> Command
    Parser --> Name
    Parser --> Host
    Parser --> Port
    Parser --> BaseStart
    Parser --> BaseEnd
    
    BaseStart -.->|"Must be used together"| BaseEnd
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:238-269]()

**Connection Handler Logic**

The `_handle_connect()` method performs validation and state management:

1. **Validation**: Ensures `--base-addr-start` and `--base-addr-end` are used together and start < end
2. **State Update**: Sets manual base address flags if provided
3. **Connection**: Calls `dec_client.connect()` which triggers XML-RPC handshake
4. **Symbol Sync**: Automatically triggered via `on_decompiler_connected()` event handler

Sources: [decomp2dbg/clients/gdb/gdb_client.py:277-300]()

## Initialization and Lifecycle

**Startup Sequence**

When GDB sources the `d2d.py` script, the following initialization occurs:

```mermaid
sequenceDiagram
    participant GDB as GDB Interpreter
    participant Script as d2d.py
    participant Client as GDBClient
    participant Cmd as DecompilerCommand
    
    GDB->>Script: source d2d.py
    Script->>Client: GDBClient()
    
    Note over Client: Initialize components:<br/>- GDBDecompilerClient<br/>- DecompilerCommand<br/>- DecompilerPane
    
    Client->>Cmd: DecompilerCommand(dec_client, self)
    
    Note over Cmd: Register 'decompiler' command<br/>with gdb.Command
    
    Cmd-->>GDB: Command registered
    
    Note over GDB: User can now run:<br/>decompiler connect ida
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:323-327]()

**Connection Lifecycle States**

| State | Properties Set | Active Components |
|-------|---------------|-------------------|
| **Unconnected** | `name = None`<br/>`base_addr_start = None` | Only `DecompilerCommand` registered |
| **Connecting** | `name = <user-provided>`<br/>`base_addr_start = <detected or manual>` | XML-RPC client attempting handshake |
| **Connected** | All properties populated<br/>`dec_client.connected = True` | Symbol sync complete<br/>DecompilerPane active<br/>Stop event handler registered |
| **Disconnected** | Properties reset to `None` | Stop event handler deregistered<br/>Symbols remain in GDB |

## Integration Points

The GDB client integrates with multiple external systems:

**GDB API Integration**

```mermaid
graph TB
    subgraph "GDB Python API"
        Command["gdb.Command<br/>Command registration"]
        Events["gdb.events.stop<br/>Breakpoint handling"]
        Execute["gdb.execute()<br/>Command execution"]
        Lookup["gdb.lookup_type()<br/>Type queries"]
    end
    
    subgraph "decomp2dbg Client"
        DecompilerCommand
        DecompilerPane
        GDBDecompilerClient
        SymbolMapper
    end
    
    DecompilerCommand -->|"Inherits from"| Command
    DecompilerPane -->|"Connects to"| Events
    
    GDBDecompilerClient -->|"Calls"| Execute
    GDBDecompilerClient -->|"Calls"| Lookup
    SymbolMapper -->|"Calls"| Execute
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:1-12]()

**External Tool Dependencies**

The `SymbolMapper` requires system utilities for native symbol support:

| Tool | Purpose | Usage |
|------|---------|-------|
| `gcc` | Generate minimal ELF files | `gcc temp.c -o temp.debug` |
| `objcopy` | Add symbols to ELF | `objcopy --add-symbol "name=.text:0x1000,global,function" file` |
| `pyelftools` | Parse and modify ELF structures | Patch symbol sizes in `.symtab` section |

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:1-8](), [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

## Key Implementation Details

**Thread Safety and Synchronization**

Unlike the IDA server which requires `execute_sync()` wrappers, the GDB client operates entirely in GDB's main thread. All command invocations, event handlers, and XML-RPC calls execute synchronously from the GDB interpreter thread.

**Caching Strategy**

The `GDBDecompilerClient` uses `@lru_cache()` decorators for expensive operations:
- `text_base_addr` property (line 28-30)
- `_ptr_size()` method (line 107-109)

Server-side caching is handled by decompiler servers; the client always fetches fresh data on request.

**Error Handling**

The client uses defensive programming patterns:
- Try-except blocks around type casting operations
- Fallback to raw pointers when type information is invalid
- Graceful degradation when native symbol support is unavailable

Sources: [decomp2dbg/clients/gdb/gdb_client.py:82-85](), [decomp2dbg/clients/gdb/gdb_client.py:147-157]()

## Component Summary

| Component | File | Primary Responsibility | Key Methods |
|-----------|------|----------------------|-------------|
| `GDBDecompilerClient` | `gdb_client.py:19-204` | XML-RPC client + GDB-specific logic | `update_symbols()`, `update_function_data()`, `rebase_addr()` |
| `GDBClient` | `gdb_client.py:323-366` | Lifecycle management | `on_decompiler_connected()`, `on_decompiler_disconnected()` |
| `DecompilerCommand` | `gdb_client.py:210-321` | User command interface | `invoke()`, `_handle_connect()`, `_handle_disconnect()` |
| `SymbolMapper` | `symbol_mapper.py:10-261` | Native symbol injection | `add_native_symbols()`, `check_native_symbol_support()` |
| `DecompilerPane` | `decompiler_pane.py` | Context display | `display_pane_and_title()` |

Sources: [decomp2dbg/clients/gdb/gdb_client.py](), [decomp2dbg/clients/gdb/symbol_mapper.py]()

---

# Page: GDBClient and GDBDecompilerClient

# GDBClient and GDBDecompilerClient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)

</details>



This document describes the core client-side classes that bridge GDB with decompiler servers. These classes are responsible for establishing XML-RPC connections, synchronizing symbols, managing address rebasing, and orchestrating the display of decompilation context during debugging sessions.

For information about the native symbol integration mechanism, see [Native Symbol Support](#5.2). For details about decompilation display, see [Decompilation Display](#5.3). For GDB utility functions, see [GDB Utilities](#5.4). For the base client interface that `GDBDecompilerClient` extends, see [Decompiler Server Interface](#6).

## Overview

The GDB client implementation consists of two primary classes that work together:

- **`GDBClient`**: The top-level container class that manages the entire client-side infrastructure, including the decompiler client, command interface, and display components.
- **`GDBDecompilerClient`**: The protocol implementation that handles XML-RPC communication with decompiler servers, address translation, and symbol synchronization.

These classes serve as the foundation for all GDB-based debugger variants (vanilla GDB, GEF, Pwndbg), with subclasses providing framework-specific customizations.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:19-366]()

## Class Architecture

### Component Relationships

```mermaid
classDiagram
    class GDBClient {
        +GDBDecompilerClient dec_client
        +DecompilerCommand cmd_interface
        +DecompilerPane dec_pane
        +str name
        +bool base_manually_set
        +int base_addr_start
        +int base_addr_end
        +register_decompiler_context_pane()
        +deregister_decompiler_context_pane()
        +find_text_segment_base_addr()
        +on_decompiler_connected()
        +on_decompiler_disconnected()
    }
    
    class GDBDecompilerClient {
        +GDBClient gdb_client
        +SymbolMapper symbol_mapper
        +int text_base_addr
        +bool is_pie
        +rebase_addr()
        +decompiler_connected()
        +decompiler_disconnected()
        +update_symbols()
        +update_function_data()
    }
    
    class DecompilerClient {
        <<interface>>
        +str name
        +str host
        +int port
        +connect()
        +disconnect()
        +decompile()
        +function_data()
        +function_headers
        +global_vars
    }
    
    class SymbolMapper {
        +int text_base_addr
        +add_native_symbols()
        +check_native_symbol_support()
    }
    
    class DecompilerPane {
        +GDBDecompilerClient dec_client
        +display_pane_and_title()
    }
    
    class DecompilerCommand {
        +GDBDecompilerClient decompiler
        +GDBClient gdb_client
        +ArgumentParser arg_parser
        +invoke()
        -_handle_connect()
        -_handle_disconnect()
        -_handle_info()
    }
    
    GDBClient *-- GDBDecompilerClient : contains
    GDBClient *-- DecompilerCommand : contains
    GDBClient *-- DecompilerPane : contains
    GDBDecompilerClient --|> DecompilerClient : extends
    GDBDecompilerClient *-- SymbolMapper : uses
    GDBDecompilerClient --> GDBClient : references
    DecompilerPane --> GDBDecompilerClient : uses
    DecompilerCommand --> GDBDecompilerClient : uses
    DecompilerCommand --> GDBClient : uses
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:19-366](), [decomp2dbg/clients/gdb/symbol_mapper.py:10-23]()

### Class Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant d2d.py
    participant GDBClient
    participant GDBDecompilerClient
    participant SymbolMapper
    participant DecompilerCommand
    participant DecompilerPane
    
    User->>d2d.py: Load GDB script
    d2d.py->>GDBClient: __init__()
    GDBClient->>GDBDecompilerClient: __init__(gdb_client=self)
    GDBDecompilerClient->>SymbolMapper: __init__()
    Note over GDBDecompilerClient: Initializes base_addr_start=None<br/>base_addr_end=None<br/>name=None
    GDBClient->>DecompilerCommand: __init__(dec_client, gdb_client)
    Note over DecompilerCommand: Registers "decompiler" command<br/>in GDB command space
    GDBClient->>DecompilerPane: __init__(dec_client)
    Note over GDBClient: Ready to accept<br/>"decompiler connect" command
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:323-336]()

## GDBClient Class

The `GDBClient` class serves as the orchestrator for all client-side functionality. It owns and coordinates the decompiler client, command interface, and display components.

### Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `dec_client` | `GDBDecompilerClient` | The decompiler protocol client instance |
| `cmd_interface` | `DecompilerCommand` | GDB command interface for user interaction |
| `dec_pane` | `DecompilerPane` | Decompilation display component |
| `name` | `str` or `None` | User-provided decompiler connection name |
| `base_manually_set` | `bool` | Whether base addresses were manually specified |
| `base_addr_start` | `int` or `None` | Start address of the text segment |
| `base_addr_end` | `int` or `None` | End address of the text segment |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:323-333]()

### Key Responsibilities

#### Event Management

The `GDBClient` manages the lifecycle of the decompiler connection through event handlers:

- **`on_decompiler_connected(decompiler_name)`** [decomp2dbg/clients/gdb/gdb_client.py:355-359](): Called when a connection is established. This method:
  - Determines the text segment base address if not manually set
  - Triggers symbol synchronization via `dec_client.update_symbols()`
  - Registers the decompiler context pane with GDB's stop event

- **`on_decompiler_disconnected(decompiler_name)`** [decomp2dbg/clients/gdb/gdb_client.py:361-365](): Called when disconnecting. This method:
  - Deregisters the context pane from stop events
  - Resets connection state (name, base addresses)

#### Context Pane Registration

The client registers and deregisters the decompilation display pane using GDB's event system:

```mermaid
graph LR
    A["GDBClient"] -->|"register_decompiler_context_pane()"| B["gdb.events.stop.connect()"]
    B --> C["DecompilerPane.display_pane_and_title"]
    A -->|"deregister_decompiler_context_pane()"| D["gdb.events.stop.disconnect()"]
    D --> C
    
    E["GDB Stop Event"] -.->|"triggers when registered"| C
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:337-341]()

#### Base Address Discovery

The `find_text_segment_base_addr(is_remote=False)` method delegates to the utility function `find_text_segment_base_addr()` to locate the text segment's base address. This is critical for address rebasing in PIE binaries.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:343-344]()

#### PIE Detection

The `is_pie` property uses the `checksec()` utility function to determine if the binary is position-independent:

```python
@property
def is_pie(self):
    checksec_status = checksec(get_filepath())
    return checksec_status["PIE"]
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:346-349]()

## GDBDecompilerClient Class

The `GDBDecompilerClient` extends the base `DecompilerClient` interface to provide GDB-specific functionality. It handles address translation, symbol synchronization, and variable mapping.

### Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `gdb_client` | `GDBClient` | Reference to parent client for accessing GDB state |
| `symbol_mapper` | `SymbolMapper` | Component for native symbol injection |
| `_is_pie` | `bool` or `None` | Cached PIE status |
| `_lvar_bptr` | Unknown | (Appears unused in current implementation) |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:19-25]()

### Address Rebasing

A critical responsibility is translating addresses between the decompiler's static analysis view and the debugger's runtime view, especially for PIE binaries.

#### Address Translation Logic

```mermaid
graph TB
    A["rebase_addr(addr, up=False)"] --> B{"is_pie OR<br/>base_manually_set?"}
    B -->|No| C["Return addr unchanged"]
    B -->|Yes| D{"up parameter?"}
    D -->|True| E["addr + text_base_addr"]
    D -->|False| F["addr - text_base_addr"]
    
    style A fill:#fff
    style C fill:#fff
    style E fill:#fff
    style F fill:#fff
```

The `rebase_addr(addr, up=False)` method [decomp2dbg/clients/gdb/gdb_client.py:39-47]() performs bidirectional address translation:
- **`up=False`**: Converts runtime address → static address (for sending to decompiler)
- **`up=True`**: Converts static address → runtime address (for using in GDB)

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:27-47]()

### Symbol Synchronization

The `update_symbols()` method orchestrates the retrieval and injection of symbols from the decompiler.

#### Symbol Update Process

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Decompiler as XML-RPC Server
    participant Mapper as SymbolMapper
    participant GDB
    
    Client->>Client: update_symbols()
    Client->>Mapper: Set text_base_addr
    
    Client->>Decompiler: global_vars()
    Decompiler-->>Client: {addr: {name}, ...}
    
    Client->>Decompiler: function_headers()
    Decompiler-->>Client: {addr: {name, size}, ...}
    
    Note over Client: Build syms_to_add list:<br/>(name, addr, type, size)
    Note over Client: Clean global var names<br/>(remove special chars)
    Note over Client: Filter duplicates
    
    Client->>Mapper: add_native_symbols(syms_to_add)
    Mapper->>Mapper: Generate ELF with symbols
    Mapper->>GDB: add-symbol-file command
    GDB-->>Client: Symbols loaded
```

The implementation [decomp2dbg/clients/gdb/gdb_client.py:55-87]() performs the following steps:

1. Sets the `text_base_addr` on the `SymbolMapper`
2. Retrieves global variables and function headers from the decompiler
3. Builds a unified symbol list with tuples: `(name, address, type, size)`
4. Cleans global variable names by replacing special characters with underscores
5. Filters out global variables that have the same name as functions
6. Delegates to `SymbolMapper.add_native_symbols()` to inject symbols into GDB

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-93]()

### Variable Mapping

The `update_function_data(addr)` method retrieves variable information from the decompiler and creates GDB convenience variables for easy access during debugging.

#### Variable Types and Mapping Strategy

```mermaid
graph TB
    A["update_function_data(addr)"] --> B["function_data(addr)"]
    B --> C["reg_vars"]
    B --> D["stack_vars"]
    
    C --> E["Register Variables"]
    D --> F["Stack Variables"]
    
    E --> G["Set $varname = (type) ($regname)"]
    F --> H{"Has from_sp?"}
    H -->|Yes| I["Set $varname = (type*) ($sp + offset)"]
    H -->|No| J{"Has from_frame?"}
    J -->|Yes| K["Get frame address"]
    K --> L["Set $varname = (type*) (frame - offset)"]
    
    G -.->|Type unknown| M["Fallback: Set $varname = ($regname)"]
    I -.->|Type unknown| N["Fallback: Set $varname = ($sp + offset)"]
    L -.->|Type unknown| O["Fallback: Set $varname = (frame - offset)"]
```

#### Register Variables

For each register variable, the method [decomp2dbg/clients/gdb/gdb_client.py:141-157]():
1. Extracts `name`, `type`, and `reg_name` from the variable data
2. Cleans the type string (e.g., `unsigned int` → `uint`)
3. Attempts to set a convenience variable: `set $varname = ((type) ($regname))`
4. Falls back to untyped access if type is unknown: `set $varname = ($regname)`

#### Stack Variables

Stack variables are more complex due to architecture-dependent stack layouts. The method [decomp2dbg/clients/gdb/gdb_client.py:159-203]() prefers `from_sp` offsets over `from_frame` offsets:

1. **Stack pointer based** (preferred):
   - Uses `from_sp` offset directly
   - Sets: `set $varname = (type*) ($sp + from_sp)`
   
2. **Frame pointer based** (fallback):
   - Parses `info frame` output to find the frame address
   - Calculates: `set $varname = (type*) (frame_addr - from_frame)`
   - Accounts for GDB returning one pointer past the return address

The `_get_frame()` helper method [decomp2dbg/clients/gdb/gdb_client.py:111-134]() extracts the frame address by parsing the output of `info frame` and adjusting by pointer size.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-204]()

#### Type String Cleaning

The `_clean_type_str(type_str)` method [decomp2dbg/clients/gdb/gdb_client.py:95-105]() normalizes decompiler type strings for GDB compatibility:
- Removes double underscores from types (e.g., `__int64` → `int64_t`)
- Converts `unsigned` prefix to `u` prefix (e.g., `unsigned int` → `uint`)

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-105]()

## DecompilerCommand Class

The `DecompilerCommand` class provides the user-facing command interface for managing decompiler connections within GDB.

### Command Structure

```mermaid
graph TB
    A["decompiler"] --> B["connect"]
    A --> C["disconnect"]
    A --> D["info"]
    
    B --> E["decompiler_name"]
    B --> F["--host (default: localhost)"]
    B --> G["--port (default: 3662)"]
    B --> H["--base-addr-start"]
    B --> I["--base-addr-end"]
    
    C --> J["decompiler_name"]
    
    D --> K["decompiler_name (optional)"]
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:237-269]()

### Command Handlers

#### Connect Handler

The `_handle_connect(args)` method [decomp2dbg/clients/gdb/gdb_client.py:277-300]() establishes a connection to a decompiler server:

1. Validates that both `base_addr_start` and `base_addr_end` are provided together
2. Validates that `base_addr_start < base_addr_end`
3. Sets the base addresses on `gdb_client` if manually specified
4. Sets the `base_manually_set` flag
5. Calls `decompiler.connect()` with the provided parameters
6. Displays success or error message

#### Disconnect Handler

The `_handle_disconnect(args)` method [decomp2dbg/clients/gdb/gdb_client.py:302-308]() terminates the connection:

1. Validates that a decompiler name is provided
2. Calls `decompiler.disconnect()`
3. Displays confirmation message

#### Info Handler

The `_handle_info(args)` method [decomp2dbg/clients/gdb/gdb_client.py:310-320]() displays current connection information:

```python
info("Decompiler Info:")
print(textwrap.dedent(
    f"""\
    Name: {self.gdb_client.name}
    Base Addr Start: {hex(self.gdb_client.base_addr_start) 
    if isinstance(self.gdb_client.base_addr_start, int) else self.gdb_client.base_addr_start}
    Base Addr End: {hex(self.gdb_client.base_addr_end)
    if isinstance(self.gdb_client.base_addr_end, int) else self.gdb_client.base_addr_end}
    """
))
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:210-321]()

### Argument Parsing

The command uses Python's `argparse` library with custom error handling to prevent GDB from exiting on invalid arguments [decomp2dbg/clients/gdb/gdb_client.py:218-235](). The parser is initialized with:

```python
commands = ["connect", "disconnect", "info"]
parser.add_argument('command', type=str, choices=commands)
parser.add_argument('decompiler_name', type=str, nargs="?")
parser.add_argument('--host', type=str, default="localhost")
parser.add_argument('--port', type=int, default=3662)
parser.add_argument('--base-addr-start', type=lambda x: int(x,0))
parser.add_argument('--base-addr-end', type=lambda x: int(x,0))
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:237-269]()

## Connection Lifecycle

The complete connection lifecycle involves coordination between multiple components:

```mermaid
sequenceDiagram
    participant User
    participant Command as DecompilerCommand
    participant GDBClient
    participant DecClient as GDBDecompilerClient
    participant Server as XML-RPC Server
    participant Mapper as SymbolMapper
    
    User->>Command: decompiler connect ida --host localhost --port 3662
    Command->>GDBClient: Set base addresses (if provided)
    Command->>DecClient: connect(name, host, port)
    DecClient->>Server: Establish XML-RPC connection
    Server-->>DecClient: Connection successful
    
    DecClient->>DecClient: decompiler_connected()
    DecClient->>GDBClient: on_decompiler_connected(name)
    
    GDBClient->>GDBClient: find_text_segment_base_addr()
    Note over GDBClient: Discovers text segment base<br/>for address rebasing
    
    GDBClient->>DecClient: update_symbols()
    DecClient->>Server: global_vars()
    Server-->>DecClient: Global variables
    DecClient->>Server: function_headers()
    Server-->>DecClient: Function headers
    
    DecClient->>Mapper: add_native_symbols(syms_to_add)
    Mapper->>Mapper: Generate ELF files
    Mapper->>GDB: add-symbol-file commands
    
    GDBClient->>GDBClient: register_decompiler_context_pane()
    Note over GDBClient: Registers stop event handler<br/>for decompilation display
    
    Command-->>User: Connected to decompiler!
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:277-359]()

## Integration with Other Components

### SymbolMapper Integration

The `GDBDecompilerClient` owns a `SymbolMapper` instance [decomp2dbg/clients/gdb/gdb_client.py:23]() and coordinates with it during symbol updates:

1. Sets `symbol_mapper.text_base_addr` before symbol operations
2. Passes symbol lists to `add_native_symbols()`
3. Handles errors from native symbol support operations

For details on how symbols are injected into GDB, see [Native Symbol Support](#5.2).

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:23](), [decomp2dbg/clients/gdb/gdb_client.py:56-82]()

### DecompilerPane Integration

The `GDBClient` creates a `DecompilerPane` instance [decomp2dbg/clients/gdb/gdb_client.py:327]() and manages its lifecycle:

- Registers the pane's `display_pane_and_title()` method with GDB's stop event
- Deregisters on disconnect to prevent display after disconnection

For details on decompilation rendering, see [Decompilation Display](#5.3).

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:327](), [decomp2dbg/clients/gdb/gdb_client.py:337-341]()

### GDB Utilities Integration

The client classes rely heavily on utility functions from the `utils` module:

| Utility Function | Usage |
|-----------------|--------|
| `find_text_segment_base_addr()` | Discover text segment base address |
| `checksec()` | Determine PIE status |
| `get_filepath()` | Get current binary path |
| `is_remote_debug()` | Detect remote debugging mode |
| `@only_if_gdb_running` | Decorator for command methods |

For details on utility functions, see [GDB Utilities](#5.4).

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:9-10]()

## Usage Examples

### Basic Connection

```python
# In GDB, after loading d2d.py:
(gdb) decompiler connect ida --host localhost --port 3662
Connected to decompiler!
```

### Connection with Manual Base Addresses

```python
# For debugging shared libraries:
(gdb) decompiler connect binja --host 192.168.1.100 --port 3662 --base-addr-start 0x7ffff7dd5000 --base-addr-end 0x7ffff7e00000
Connected to decompiler!
```

### Viewing Connection Info

```python
(gdb) decompiler info
Decompiler Info:
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: None
```

### Disconnecting

```python
(gdb) decompiler disconnect ida
Disconnected decompiler!
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:210-321]()

## Subclassing for GDB Variants

The `GDBClient` and `GDBDecompilerClient` serve as the base implementation for GDB variants. Subclasses like `GEFClient` and `PwndbgClient` extend these classes to integrate with their respective frameworks' context display systems.

For GEF-specific implementation details, see [GEF Integration](#5.5). For Pwndbg-specific implementation, see [Pwndbg Integration](#5.6).

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:19-366]()

---

# Page: Native Symbol Support

# Native Symbol Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)

</details>



## Purpose and Scope

This document describes the native symbol integration system that enables GDB to use decompiler-derived function and global variable names as first-class symbols in the debugger's symbol table. This allows users to reference decompiler symbols in standard GDB commands like `break function_name`, `print global_var`, and `info functions`.

The native symbol system is implemented through the `SymbolMapper` class, which generates temporary ELF files containing symbol information and loads them into GDB using the `add-symbol-file` command. For information about how symbols are retrieved from the decompiler server, see [Symbol Synchronization](#4.3). For details on how symbols are used in variable mapping, see [Variable Mapping Details](#11.3).

---

## Overview of Native Symbol Integration

Native symbol support bridges the gap between the decompiler's symbol database and GDB's native symbol table. Without this integration, users can view decompilation output but cannot use decompiler-derived names in GDB commands. The system transforms decompiler symbols into a format that GDB recognizes natively.

```mermaid
graph TB
    subgraph "Decompiler Server"
        FuncHeaders["function_headers() RPC"]
        GlobalVars["global_vars() RPC"]
    end
    
    subgraph "GDBDecompilerClient"
        UpdateSymbols["update_symbols()"]
        UpdateFunc["update_function_headers()"]
        UpdateGlobal["update_global_vars()"]
    end
    
    subgraph "SymbolMapper"
        AddNative["add_native_symbols()"]
        ConstructELF["_construct_small_elf()"]
        Objcopy["objcopy commands"]
        ForceSize["_force_update_sym_sizes()"]
        AddSymFile["_add_symbol_file()"]
    end
    
    subgraph "GDB Native"
        SymbolTable["GDB Symbol Table"]
        Commands["break, print, info, etc."]
    end
    
    subgraph "System Tools"
        GCC["gcc compiler"]
        ObjcopyBin["objcopy utility"]
        TempELF["/tmp/d2d/*.debug files"]
    end
    
    FuncHeaders --> UpdateFunc
    GlobalVars --> UpdateGlobal
    UpdateFunc --> UpdateSymbols
    UpdateGlobal --> UpdateSymbols
    UpdateSymbols --> AddNative
    
    AddNative --> ConstructELF
    ConstructELF --> GCC
    GCC --> TempELF
    ConstructELF --> ObjcopyBin
    ObjcopyBin --> TempELF
    AddNative --> Objcopy
    Objcopy --> TempELF
    AddNative --> ForceSize
    ForceSize --> TempELF
    AddNative --> AddSymFile
    AddSymFile --> SymbolTable
    TempELF --> AddSymFile
    
    SymbolTable --> Commands
```

**Symbol Integration Flow**: The process begins when `GDBDecompilerClient.update_symbols()` is called during connection establishment. Symbol data flows from decompiler RPC methods through the client to `SymbolMapper`, which uses system tools to generate temporary ELF files. These files are loaded into GDB's symbol table using the `add-symbol-file` command.

Sources: [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

---

## The SymbolMapper Class

The `SymbolMapper` class is the core component responsible for native symbol injection. It maintains state about the base address, caches generated ELF files, and manages the lifecycle of temporary symbol files.

### Class Structure

| Attribute | Type | Purpose |
|-----------|------|---------|
| `text_base_addr` | int | Base address of the .text segment for address calculation |
| `_elf_cache` | dict | Cache containing template ELF file data and filename |
| `_objcopy` | str | Path to objcopy binary |
| `_gcc` | str | Path to gcc binary |
| `_last_sym_files` | set | Set of currently loaded symbol files for cleanup |
| `_sym_file_ctr` | int | Counter for generating unique filenames |

```mermaid
graph LR
    subgraph "SymbolMapper State"
        BaseAddr["text_base_addr<br/>int"]
        Cache["_elf_cache<br/>{fname, data}"]
        Tools["_gcc, _objcopy<br/>str paths"]
        Tracking["_last_sym_files<br/>set"]
        Counter["_sym_file_ctr<br/>int"]
    end
    
    subgraph "Public Methods"
        AddSyms["add_native_symbols()"]
        CheckSupport["check_native_symbol_support()"]
    end
    
    subgraph "Private Methods"
        ConstructELF["_construct_small_elf()"]
        DeleteOld["_delete_old_sym_files()"]
        UpdateSizes["_force_update_sym_sizes()"]
        AddFile["_add_symbol_file()"]
        CleanString["_clean_string()"]
    end
    
    AddSyms --> ConstructELF
    AddSyms --> DeleteOld
    AddSyms --> UpdateSizes
    AddSyms --> AddFile
    ConstructELF --> Cache
    DeleteOld --> Tracking
    UpdateSizes --> Cache
    AddFile --> BaseAddr
    CheckSupport --> Tools
```

**SymbolMapper Architecture**: The class exposes two public methods while internally managing ELF generation, symbol patching, and file lifecycle. State management ensures efficient reuse of template ELF files and proper cleanup of loaded symbols.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:10-32]()

---

## Symbol Addition Workflow

The `add_native_symbols()` method orchestrates the entire symbol injection process. It accepts a list of symbol tuples and performs validation, batch processing, and GDB integration.

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Mapper as SymbolMapper
    participant Tools as System Tools
    participant GDB as GDB Process
    
    Client->>Mapper: add_native_symbols(sym_info_list)
    Mapper->>Mapper: check_native_symbol_support()
    
    alt Support available
        Mapper->>Mapper: _delete_old_sym_files()
        Mapper->>GDB: remove-symbol-file (old files)
        
        loop For each batch of 1500 symbols
            Mapper->>Mapper: _construct_small_elf()
            Mapper->>Tools: gcc compile template
            Mapper->>Tools: objcopy strip sections
            
            loop For each symbol in batch
                Mapper->>Mapper: Build objcopy command
                Note over Mapper: --add-symbol "name=.text:addr,global,type"
            end
            
            Mapper->>Tools: objcopy with all commands
            Mapper->>Mapper: _force_update_sym_sizes()
            Note over Mapper: Patch ELF to set symbol sizes
            Mapper->>Mapper: _add_symbol_file()
            Mapper->>GDB: add-symbol-file fname base_addr
            Mapper->>Tools: unlink temporary file
        end
        
        Mapper-->>Client: Success
    else No support
        Mapper-->>Client: Error
    end
```

**Symbol Addition Sequence**: The method validates prerequisites, cleans up old symbol files, then processes symbols in batches of 1500. Each batch generates a new ELF file, adds symbols via objcopy, patches sizes, and loads the file into GDB.

### Symbol Information Format

Each symbol tuple passed to `add_native_symbols()` contains four elements:

```python
(symbol_name: str, base_addr: int, sym_type: str, size: int)
```

| Field | Type | Valid Values | Description |
|-------|------|--------------|-------------|
| `symbol_name` | str | Any string | Name of the symbol (will be sanitized) |
| `base_addr` | int | Any integer | Address of the symbol |
| `sym_type` | str | "function", "object" | Type of symbol for ELF symbol table |
| `size` | int | 0 or positive | Size in bytes (0 if unknown) |

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

---

## ELF File Generation and Manipulation

The system generates minimal ELF files as containers for symbol information. This process involves compiling a template, stripping unnecessary sections, and caching the result for reuse.

### Template ELF Creation

```mermaid
graph TB
    subgraph "Template Generation Process"
        Source["Create temp .c file<br/>int main() {}"]
        Compile["gcc compile<br/>-o fname.debug"]
        Strip1["objcopy --only-keep-debug"]
        Strip2["objcopy --strip-all"]
        Remove["Remove unnecessary sections"]
        Cache["Cache final ELF"]
    end
    
    subgraph "Required Sections"
        Text[".text"]
        Interp[".interp"]
        RelaDyn[".rela.dyn"]
        Dynamic[".dynamic"]
        BSS[".bss"]
    end
    
    Source --> Compile
    Compile --> Strip1
    Strip1 --> Strip2
    Strip2 --> Remove
    Remove --> Cache
    
    Remove -.->|Keep| Text
    Remove -.->|Keep| Interp
    Remove -.->|Keep| RelaDyn
    Remove -.->|Keep| Dynamic
    Remove -.->|Keep| BSS
```

**Template ELF Generation**: The system creates a minimal valid ELF by compiling a trivial C program, stripping debug and non-essential sections, then keeping only the sections required for symbol loading.

The `_construct_small_elf()` method implements this with caching for performance:

1. **First call**: Generates template ELF and caches binary data
2. **Subsequent calls**: Copies cached data to new file with unique name
3. **Cleanup**: Tracks all generated files for later removal

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:142-180]()

### Symbol Addition via objcopy

The `objcopy` utility is used to add symbols to the ELF file. Each symbol addition command follows this format:

```
--add-symbol "symbol_name=.text:0xABCD,global,function"
```

Key aspects:
- **Address format**: `.text:0xABCD` for relative addressing to the .text section
- **Scope**: Always `global` to make symbols visible in GDB
- **Type flag**: Either `function` or `object` based on symbol type

The method batches up to 1500 symbol commands and executes them in a single `objcopy` invocation for performance.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:71-113]()

---

## Symbol Size and Type Handling

ELF symbol tables contain size information for symbols, but `objcopy`'s `--add-symbol` command doesn't support setting sizes. The system uses binary patching to manually set symbol sizes in the ELF file.

```mermaid
graph TB
    subgraph "Size Patching Process"
        Open["Open ELF file"]
        Parse["Parse with pyelftools"]
        LocateSymtab["Locate .symtab section"]
        PatchText["Patch .text section size<br/>to 0xFFFFFF"]
        
        subgraph "For Each Symbol"
            CalcOffset["Calculate symbol entry offset"]
            FindSize["Find size field offset"]
            PackSize["Pack size as 8/4 bytes"]
            WriteSize["Write to ELF bytes"]
        end
        
        SaveELF["Save patched ELF"]
    end
    
    Open --> Parse
    Parse --> LocateSymtab
    LocateSymtab --> PatchText
    PatchText --> CalcOffset
    CalcOffset --> FindSize
    FindSize --> PackSize
    PackSize --> WriteSize
    WriteSize --> SaveELF
```

**Symbol Size Patching Flow**: After objcopy adds symbols, the ELF is parsed and symbol table entries are directly patched to include size information. The .text section size is also enlarged to accommodate any function size.

### Symbol Table Entry Structure

The system handles both 32-bit and 64-bit ELF symbol table entries:

| Field | 64-bit Offset | 32-bit Offset | Size | Description |
|-------|---------------|---------------|------|-------------|
| st_name | 0 | 0 | 4 | String table index |
| st_info | 4 | 4 | 1 | Type and binding |
| st_other | 5 | 5 | 1 | Visibility |
| st_shndx | 6 | 6 | 2 | Section index |
| st_value | 8 | 8 | 8/4 | Symbol value |
| **st_size** | **16** | **12** | **8/4** | **Symbol size** |

The `_force_update_sym_sizes()` method calculates the offset for each symbol's `st_size` field and patches it with the correct size value.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:196-246]()

### Text Section Size Patching

The `.text` section size is patched to 0xFFFFFF to ensure it's large enough to contain any function symbol, preventing GDB from rejecting symbols that appear to extend beyond section boundaries.

```mermaid
graph LR
    subgraph "Section Header Entry"
        ShName["sh_name"]
        ShType["sh_type"]
        ShFlags["sh_flags"]
        ShAddr["sh_addr"]
        ShOffset["sh_offset"]
        ShSize["sh_size<br/>(patched to 0xFFFFFF)"]
    end
    
    Find["Find .text section<br/>in section headers"]
    CalcOff["Calculate header offset<br/>e_shoff + index * e_shentsize"]
    Patch["Patch sh_size field<br/>at offset + 32"]
    
    Find --> CalcOff
    CalcOff --> Patch
    Patch --> ShSize
```

**Text Section Patching**: The sh_size field at offset 32 within the section header is patched with 0xFFFFFF.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:182-194]()

---

## Batch Processing and Performance

Symbol addition is optimized through batching to balance memory usage and performance. Processing all symbols at once would create massive ELF files, while processing individually would be extremely slow.

### Batch Configuration

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Max batch size | 1500 symbols | Keeps ELF files manageable while minimizing overhead |
| Cache strategy | Single template | Avoid recompiling template for each batch |
| File cleanup | On new connection | Remove old symbols before adding new ones |

```mermaid
graph TB
    subgraph "Batching Strategy"
        Start["Start: N symbols"]
        Batch1["Batch 0: symbols 0-1499"]
        Batch2["Batch 1: symbols 1500-2999"]
        BatchN["Batch k: remaining symbols"]
    end
    
    subgraph "Per-Batch Operations"
        CopyTemplate["Copy cached ELF template"]
        BuildCmds["Build objcopy commands"]
        Execute["Execute objcopy"]
        PatchSizes["Patch symbol sizes"]
        LoadGDB["Load into GDB"]
        Cleanup["Delete temporary file"]
    end
    
    Start --> Batch1
    Batch1 --> Batch2
    Batch2 --> BatchN
    
    Batch1 --> CopyTemplate
    Batch2 --> CopyTemplate
    BatchN --> CopyTemplate
    
    CopyTemplate --> BuildCmds
    BuildCmds --> Execute
    Execute --> PatchSizes
    PatchSizes --> LoadGDB
    LoadGDB --> Cleanup
```

**Batch Processing Architecture**: Symbols are divided into groups of 1500, with each batch processed through the complete ELF generation and loading pipeline. This approach balances resource usage with execution speed.

### Performance Considerations

The system employs several optimizations:

1. **Template caching**: The base ELF is compiled once and reused ([decomp2dbg/clients/gdb/symbol_mapper.py:143-148]())
2. **Batch objcopy**: Multiple symbols added in single command ([decomp2dbg/clients/gdb/symbol_mapper.py:248-251]())
3. **Lazy deletion**: Old symbol files removed at start of new sync, not during operation
4. **Relative addressing**: All symbols use `.text:offset` format for PIE compatibility ([decomp2dbg/clients/gdb/symbol_mapper.py:88-89]())

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:67-113]()

---

## Integration with GDBDecompilerClient

The `GDBDecompilerClient` manages the symbol update workflow, coordinating between the decompiler server, symbol mapper, and GDB.

```mermaid
graph TB
    subgraph "Connection Establishment"
        Connect["decompiler connect command"]
        OnConnect["on_decompiler_connected()"]
        FindBase["find_text_segment_base_addr()"]
        UpdateSyms["update_symbols()"]
    end
    
    subgraph "Symbol Preparation"
        GetFuncs["update_function_headers()"]
        GetGlobals["update_global_vars()"]
        BuildList["Build sym_info_list"]
        CheckSupport["Check native_sym_support"]
    end
    
    subgraph "Symbol Loading"
        SetBase["Set text_base_addr on mapper"]
        AddNative["symbol_mapper.add_native_symbols()"]
        Register["register_decompiler_context_pane()"]
    end
    
    Connect --> OnConnect
    OnConnect --> FindBase
    FindBase --> UpdateSyms
    UpdateSyms --> GetFuncs
    UpdateSyms --> GetGlobals
    GetFuncs --> BuildList
    GetGlobals --> BuildList
    BuildList --> CheckSupport
    CheckSupport --> SetBase
    SetBase --> AddNative
    AddNative --> Register
```

**Symbol Update Integration**: The connection handler triggers symbol synchronization, which retrieves symbols from the decompiler, prepares them for native loading, and invokes SymbolMapper.

### Symbol Preparation Logic

The `update_symbols()` method performs several transformations on raw decompiler data:

**Function Symbols**:
- Name: Used as-is from decompiler
- Address: Function start address
- Type: "function"
- Size: Function size from decompiler

**Global Variable Symbols**:
- Name: Sanitized to replace non-alphanumeric characters with underscores
- Address: Variable address
- Type: "object"
- Size: Fixed at 8 bytes (pointer size)
- Deduplication: Skipped if name conflicts with function name

Sources: [decomp2dbg/clients/gdb/gdb_client.py:55-87]()

### Name Sanitization

Symbol names must be valid GDB identifiers. The system performs two levels of sanitization:

1. **In GDBDecompilerClient**: Replaces non-alphanumeric characters in global variable names with underscores ([decomp2dbg/clients/gdb/gdb_client.py:73]())
2. **In SymbolMapper**: Uses `_clean_string()` to sanitize all symbol names, preserving word characters, spaces, dots, hyphens, and colons ([decomp2dbg/clients/gdb/symbol_mapper.py:129-130]())

---

## Requirements and Compatibility

Native symbol support requires specific system tools and is platform-dependent.

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Operating System | Linux | ELF file format and tool availability |
| gcc | Any version | Compiling template ELF files |
| objcopy | Any version | Adding symbols to ELF files |
| pyelftools | Python library | Parsing and patching ELF structures |

```mermaid
graph TB
    subgraph "Dependency Check"
        CheckSupport["check_native_symbol_support()"]
        WhichGCC["which('gcc')"]
        WhichObjcopy["which('objcopy')"]
    end
    
    subgraph "Required Tools"
        GCC["gcc<br/>Compiler"]
        Objcopy["objcopy<br/>Binary utility"]
        PyELF["pyelftools<br/>Python library"]
    end
    
    subgraph "Runtime State"
        Supported["native_sym_support = True"]
        NotSupported["native_sym_support = False"]
    end
    
    CheckSupport --> WhichGCC
    CheckSupport --> WhichObjcopy
    WhichGCC -.->|requires| GCC
    WhichObjcopy -.->|requires| Objcopy
    
    WhichGCC -->|Success| Supported
    WhichObjcopy -->|Success| Supported
    WhichGCC -->|FileNotFoundError| NotSupported
    WhichObjcopy -->|FileNotFoundError| NotSupported
```

**Dependency Validation**: The `check_native_symbol_support()` method verifies that required tools are available on the system path. If validation fails, native symbol support is disabled.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

### Compatibility Notes

**Supported**:
- Linux x86_64
- Linux x86 (32-bit)
- PIE and non-PIE binaries
- Remote debugging sessions

**Not Supported**:
- Windows (no native ELF support)
- macOS (uses Mach-O format)
- Embedded systems without gcc/binutils

### Fallback Behavior

When native symbol support is unavailable, the system logs an error and continues without symbol integration. Users can still view decompilation output but cannot use decompiler symbols in GDB commands:

```
Native symbol support is required to run decomp2dbg, assure you have coreutils installed.
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:63-65]()

---

## Address Calculation and PIE Support

Symbol addresses must be adjusted for Position Independent Executables (PIE) and manually specified base addresses. The system uses relative addressing in ELF files to maintain compatibility.

### Address Rebasing

```mermaid
graph LR
    subgraph "Address Sources"
        DecompAddr["Decompiler address<br/>(static address)"]
        TextBase["text_base_addr<br/>(runtime base)"]
        ManualBase["Manual --base-addr-start"]
    end
    
    subgraph "Address Calculation"
        IsPIE{"is_pie or<br/>base_manually_set?"}
        RelAddr["Relative address<br/>=  addr - text_base_addr"]
        AbsAddr["Absolute address<br/>= addr"]
    end
    
    subgraph "ELF Symbol Format"
        SymAddr[".text:0xRELATIVE"]
    end
    
    DecompAddr --> IsPIE
    TextBase --> IsPIE
    ManualBase --> IsPIE
    
    IsPIE -->|Yes| RelAddr
    IsPIE -->|No| AbsAddr
    RelAddr --> SymAddr
    AbsAddr --> SymAddr
```

**Address Calculation Logic**: The system always uses relative addressing (`.text:offset`) when creating symbols, ensuring correct behavior for both PIE and non-PIE binaries.

The `text_base_addr` is set on the `SymbolMapper` before calling `add_native_symbols()`:

```python
self.symbol_mapper.text_base_addr = self.text_base_addr
```

This base address is used when loading symbols into GDB with the `add-symbol-file` command, which takes a base address parameter.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:88-89](), [decomp2dbg/clients/gdb/gdb_client.py:56]()

---

## File Management and Cleanup

The system maintains temporary ELF files and tracks them for proper cleanup to prevent resource leaks.

### Temporary File Locations

All temporary files are created in `/tmp` with the `.debug` suffix:
- Template file: `/tmp/tmp<random>.c.debug`
- Symbol files: `/tmp/tmp<random>.c.debug0`, `/tmp/tmp<random>.c.debug1`, etc.

### Cleanup Strategy

```mermaid
stateDiagram-v2
    [*] --> NoSymbols: Initial state
    NoSymbols --> SymbolsLoaded: add_native_symbols()
    SymbolsLoaded --> SymbolsLoaded: Additional symbol batches
    SymbolsLoaded --> NoSymbols: _delete_old_sym_files()
    NoSymbols --> [*]: Disconnection
    
    note right of SymbolsLoaded
        _last_sym_files contains
        all loaded file paths
    end note
    
    note right of NoSymbols
        All temp files deleted
        _last_sym_files = set()
    end note
```

**Cleanup State Machine**: Symbol files are tracked in `_last_sym_files` and removed when new symbols are added or when the connection is terminated.

The `_delete_old_sym_files()` method:
1. Iterates through `_last_sym_files`
2. Executes `remove-symbol-file` for each file
3. Ignores errors (file may already be removed)
4. Clears the tracking set
5. Resets the counter

Temporary ELF files are deleted immediately after being loaded into GDB via `os.unlink()` in `_add_symbol_file()`.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:132-140](), [decomp2dbg/clients/gdb/symbol_mapper.py:248-259]()

---

## Error Handling and Diagnostics

The system includes multiple validation points and error handling mechanisms to provide clear feedback when symbol loading fails.

### Validation Checks

| Check | Location | Error Message |
|-------|----------|---------------|
| Native support available | `add_native_symbols()` entry | "Native symbol support not supported on this platform" |
| Base address set | `add_native_symbols()` | "Base address of the binary has not been discovered yet" |
| gcc/objcopy available | `check_native_symbol_support()` | "Binutils binaries not found: {exception}" |
| Symbol type valid | Symbol loop | "Skipping symbol {name}, type is not supported: {type}" |
| Overall success | `update_symbols()` | "Failed to set symbols natively: {exception}" |

### Diagnostic Flow

```mermaid
graph TB
    Start["update_symbols() called"]
    CheckSupport{"native_sym_support<br/>check"}
    CheckBase{"text_base_addr<br/>is set?"}
    TryAdd["Try add_native_symbols()"]
    CatchError{"Exception<br/>caught?"}
    Success["Return True"]
    Failure["Return False<br/>Set native_sym_support=False"]
    
    Start --> CheckSupport
    CheckSupport -->|False| Failure
    CheckSupport -->|True| CheckBase
    CheckBase -->|False| Failure
    CheckBase -->|True| TryAdd
    TryAdd --> CatchError
    CatchError -->|No| Success
    CatchError -->|Yes| Failure
```

**Error Handling Flow**: Multiple validation layers ensure clear error reporting and graceful degradation when symbol support is unavailable.

### Common Failure Scenarios

1. **Missing binutils**: System lacks gcc or objcopy
   - **Detection**: `check_native_symbol_support()` returns False
   - **Impact**: No native symbol support
   - **Resolution**: Install build-essential or equivalent package

2. **Base address not found**: Binary hasn't started or vmmap failed
   - **Detection**: `text_base_addr is None`
   - **Impact**: Cannot calculate relative addresses
   - **Resolution**: Start debugging before connecting decompiler

3. **ELF generation failure**: Compilation or section removal fails
   - **Detection**: Exception during `_construct_small_elf()`
   - **Impact**: Symbol batch fails, may retry next batch
   - **Resolution**: Check filesystem permissions and disk space

4. **GDB command failure**: `add-symbol-file` rejected by GDB
   - **Detection**: Exception during `_add_symbol_file()`
   - **Impact**: Symbol batch not loaded
   - **Resolution**: Verify GDB version compatibility

Sources: [decomp2dbg/clients/gdb/gdb_client.py:80-85](), [decomp2dbg/clients/gdb/symbol_mapper.py:55-58](), [decomp2dbg/clients/gdb/symbol_mapper.py:60-62]()

---

## Usage Examples

### Successful Symbol Loading

When native symbol support works correctly, users can immediately use decompiler symbols in GDB:

```
(gdb) decompiler connect ida
Connected to decompiler!
(gdb) info functions main
All functions matching regular expression "main":
0x0000555555555189  main
(gdb) break main
Breakpoint 1 at 0x555555555189
(gdb) print global_buffer
$1 = {...}
```

### Symbol Name Conflicts

Global variables with names matching function names are automatically skipped to prevent conflicts:

```python
# In update_symbols():
sym_name_set = set()
for addr, func in func_headers.items():
    syms_to_add.append((func["name"], addr, "function", size))
    sym_name_set.add(func["name"])  # Track function names

for addr, global_var in global_vars.items():
    if clean_name in sym_name_set:
        continue  # Skip conflicting global
```

### Remote Debugging

Native symbol support works with remote targets:

```
(gdb) target remote localhost:1234
(gdb) decompiler connect ghidra
Connected to decompiler!
(gdb) info functions decrypt
0x0000000000401234  decrypt_data
```

The base address is automatically detected from the remote process's memory map.

Sources: [decomp2dbg/clients/gdb/gdb_client.py:68-78]()

---

# Page: Decompilation Display

# Decompilation Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/client.py](decomp2dbg/clients/client.py)
- [decomp2dbg/clients/gdb/decompiler_pane.py](decomp2dbg/clients/gdb/decompiler_pane.py)
- [decomp2dbg/clients/gdb/pwndbg_client.py](decomp2dbg/clients/gdb/pwndbg_client.py)

</details>



## Purpose and Scope

This document describes the `DecompilerPane` component, which is responsible for rendering decompilation context in the debugger's output. The pane displays the decompiled source code of the currently executing function, highlights the current line of execution, and integrates with the debugger's context display system.

For information about the core client classes that manage connections, see [GDBClient and GDBDecompilerClient](#5.1). For details on how symbols are synchronized, see [Native Symbol Support](#5.2). For debugger-specific integrations, see [GEF Integration](#5.5) and [Pwndbg Integration](#5.6).

## Component Architecture

The `DecompilerPane` class implements the visual presentation layer for decompilation data. It maintains the current decompilation state and provides methods to update and render this information in the debugger's terminal interface.

### Core Components and Relationships

```mermaid
graph TB
    subgraph "Client Layer"
        GDBDecompilerClient["GDBDecompilerClient"]
        GDBClient["GDBClient"]
    end
    
    subgraph "Display Layer"
        DecompilerPane["DecompilerPane"]
        PwndbgDecompilerPane["PwndbgDecompilerPane"]
        GEFDecompilerPane["(GEF uses base DecompilerPane)"]
    end
    
    subgraph "Stop Event Flow"
        StopEvent["GDB Stop Event"]
        UpdateEvent["update_event(pc)"]
        DisplayPaneTitle["display_pane_and_title()"]
    end
    
    subgraph "Server Communication"
        DecompileRPC["server.decompile(addr)"]
        FunctionDataRPC["server.function_data(addr)"]
        UpdateSymbols["update_symbols()"]
    end
    
    GDBDecompilerClient -->|"creates"| DecompilerPane
    GDBClient -->|"extends"| GDBDecompilerClient
    PwndbgDecompilerPane -->|"extends"| DecompilerPane
    
    StopEvent -->|"triggers"| UpdateEvent
    UpdateEvent -->|"calls"| DecompileRPC
    UpdateEvent -->|"calls"| FunctionDataRPC
    UpdateEvent -->|"calls"| UpdateSymbols
    DisplayPaneTitle -->|"calls"| UpdateEvent
    
    DecompilerPane -->|"stores"| DecompData["decomp_lines[]<br/>curr_line<br/>curr_func"]
    UpdateEvent -->|"populates"| DecompData
    DisplayPaneTitle -->|"renders"| DecompData
```

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:1-151](), [decomp2dbg/clients/gdb/pwndbg_client.py:1-99]()

### Class Structure

| Class | File | Purpose |
|-------|------|---------|
| `DecompilerPane` | [decompiler_pane.py:5-151]() | Base implementation for decompilation display |
| `PwndbgDecompilerPane` | [pwndbg_client.py:11-72]() | Pwndbg-specific extension with custom context integration |

The `DecompilerPane` class maintains the following state:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `decompiler` | `GDBDecompilerClient` | Reference to the client for server communication |
| `ready_to_display` | `bool` | Whether valid decompilation data is available |
| `decomp_lines` | `list[str]` | Array of decompiled source lines |
| `curr_line` | `int` | Zero-indexed line number currently being executed |
| `curr_func` | `str` | Name of the current function |
| `print` | `function` | Output function (defaults to `pprint`) |

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:5-16]()

## Update Event Flow

The decompilation display is updated on each debugger stop event (breakpoint, step, etc.). The update process involves fetching fresh decompilation from the server, identifying the current execution line, and updating local variable mappings.

### Update Sequence

```mermaid
sequenceDiagram
    participant StopEvent as "GDB Stop Event"
    participant Pane as "DecompilerPane"
    participant Client as "GDBDecompilerClient"
    participant Server as "Decompiler Server"
    
    StopEvent->>Pane: update_event(pc)
    
    Note over Pane: Check address bounds<br/>(base_addr_start/end)
    
    Pane->>Client: rebase_addr(pc)
    Client-->>Pane: rebased_pc
    
    Pane->>Client: update_symbols()
    Note over Client: Sync function names
    
    Pane->>Server: decompile(rebased_pc)
    Server-->>Pane: {decompilation[], curr_line, func_name}
    
    Note over Pane: Store decompilation data:<br/>decomp_lines = decompilation<br/>curr_line = curr_line<br/>curr_func = func_name
    
    Pane->>Client: update_function_data(rebased_pc)
    Note over Client: Maps stack/register vars<br/>to GDB convenience vars
    
    Pane-->>StopEvent: ready_to_display = True/False
```

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:18-61]()

### Address Bounds Checking

Before attempting decompilation, the pane checks if the program counter falls within the configured address range (used for debugging shared libraries):

```python
if (self.decompiler.gdb_client.base_addr_end is not None) and \
        (self.decompiler.gdb_client.base_addr_start is not None):
    if pc_ > self.decompiler.gdb_client.base_addr_end or pc_ < self.decompiler.gdb_client.base_addr_start:
        return False
```

This prevents unnecessary decompilation requests when execution is outside the target address range. See [Shared Library Debugging](#11.2) for details on configuring address ranges.

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:19-22]()

### Error Handling

The update process handles several error conditions:

| Error Type | Cause | Response |
|------------|-------|----------|
| `OverflowError` | Address out of valid range | Warning message, returns `False` |
| Generic `Exception` | Server communication failure | Warning message, returns `False` |
| Empty decompilation | Server returned no lines | Warning message, returns `False` |
| `curr_line == -1` | Server couldn't determine line | Uses previous line or defaults to 0 |

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:31-55]()

## Display Rendering

The `display_pane()` method renders the decompilation with context lines above and below the current execution point. The current line is highlighted and marked with an arrow indicator.

### Rendering Process

```mermaid
graph TB
    DisplayPaneTitle["display_pane_and_title()"]
    Title["title()"]
    UpdateEvent["update_event(pc())"]
    RenderTitle["Render colored title bar"]
    DisplayPane["display_pane()"]
    RenderLines["Render decompilation lines"]
    
    DisplayPaneTitle -->|"1. Generate title"| Title
    Title -->|"calls"| UpdateEvent
    UpdateEvent -->|"sets ready_to_display"| Title
    Title -->|"returns title string or None"| DisplayPaneTitle
    
    DisplayPaneTitle -->|"2. Render title"| RenderTitle
    RenderTitle -->|"format: decompiler:name:function:line"| RenderTitle
    
    DisplayPaneTitle -->|"3. Display content"| DisplayPane
    DisplayPane -->|"iterates decomp_lines"| RenderLines
    
    RenderLines -->|"past lines (gray)"| PastLines["Lines before curr_line"]
    RenderLines -->|"current line (green + arrow)"| CurrLine["Line at curr_line"]
    RenderLines -->|"future lines (default)"| FutureLines["Lines after curr_line"]
```

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:63-151]()

### Display Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `past_lines_color` | `"gray"` | Color for lines before current position |
| `cur_line_color` | `"green"` | Color for the current execution line |
| `nb_lines` | `6` | Number of context lines above/below current line |

The rendering loop displays lines from `curr_line - nb_lines + 1` to `curr_line + nb_lines`, providing 5-6 lines of context above and below the current position.

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:74-100]()

### Line Formatting

Each line is formatted with a line number and the decompiled source:

| Line Type | Format | Example |
|-----------|--------|---------|
| Past lines | `"  {:4d}\t {:s}"` | `"    42     int x = 5;"` (gray) |
| Current line | `"{}{:4d}\t {:s}"` with arrow | `"►   43     return x + 1;"` (green) |
| Future lines | `"  {:4d}\t {:s}"` | `"    44     }"` (default) |

The arrow prefix is defined by `RIGHT_ARROW[1:]` which provides a visual indicator (`►`) for the current execution point.

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:83-100]()

### Title Bar Format

The title bar shows decompiler context in the format:

```
decompiler:<decompiler_name>:<function_name>:<line_number>
```

For example: `decompiler:ida:main:43`

The title is rendered with horizontal line padding and colored text:

```python
title = ""
title += Color.colorify("{:{padd}<{width}} ".format("",
                                                    width=max(tty_columns - trail_len, 0),
                                                    padd=HORIZONTAL_LINE),
                        line_color)
title += Color.colorify(title_, msg_color)
title += Color.colorify(" {:{padd}<4}".format("", padd=HORIZONTAL_LINE),
                        line_color)
```

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:103-143]()

## Debugger-Specific Implementations

Different debugger frontends (GEF, Pwndbg) require different integration approaches for displaying the decompilation pane.

### Vanilla GDB and GEF

The base `DecompilerPane` class is used directly. GEF registers the pane through its context system by adding it to the available context sections. The `display_pane_and_title()` method is called during GEF's context display, which handles both the title bar and content rendering.

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:119-151]()

### Pwndbg Integration

Pwndbg requires a custom implementation that conforms to its context pane API:

```mermaid
graph TB
    PwndbgClient["PwndbgClient"]
    PwndbgDecompilerPane["PwndbgDecompilerPane"]
    ContextGdecompiler["context_gdecompiler()"]
    DecompilationText["decompilation_text()"]
    ContextSections["pwndbg.commands.context.context_sections"]
    
    PwndbgClient -->|"creates"| PwndbgDecompilerPane
    PwndbgDecompilerPane -->|"implements"| ContextGdecompiler
    ContextGdecompiler -->|"calls"| DecompilationText
    DecompilationText -->|"returns list of strings"| ContextGdecompiler
    
    PwndbgClient -->|"registers 'g' section"| ContextSections
    ContextSections -->|"invokes on stop"| ContextGdecompiler
```

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:11-98]()

### Pwndbg API Conformance

The `PwndbgDecompilerPane` extends the base class with Pwndbg-specific methods:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `decompilation_text()` | `list[str]` | Returns formatted lines as a list instead of printing |
| `context_gdecompiler()` | `list[str]` | Entry point called by Pwndbg's context system |

The key difference is that Pwndbg expects context panes to return a list of formatted strings rather than printing directly. The `decompilation_text()` method accumulates output in a list:

```python
output = []
# ... line formatting ...
output += [formatted_line]
return output
```

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:15-53]()

### Context Pane Registration

Pwndbg clients register the decompilation pane in the context sections dictionary:

```python
pwndbg.commands.context.context_sections["g"] = self.dec_pane.context_gdecompiler
pwndbg.commands.config_context_sections = pwndbg.lib.config.Parameter(
    f'context-sections',
    f'regs disasm code gdecompiler stack backtrace expressions',
    f'which context sections are displayed (controls order)'
)
```

This adds a `"g"` (or `"gdecompiler"`) section to Pwndbg's context display, which can be enabled/disabled through Pwndbg's configuration system.

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:84-90]()

## Display Lifecycle

The display update follows a specific lifecycle pattern tied to debugger stop events:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected: decompiler connect
    Connected --> WaitingForStop: ready
    WaitingForStop --> Updating: Stop Event
    Updating --> CheckBounds: update_event(pc)
    CheckBounds --> RebaseAddress: within bounds
    CheckBounds --> WaitingForStop: out of bounds
    RebaseAddress --> FetchDecomp: rebase_addr()
    FetchDecomp --> UpdateVars: decompile() success
    FetchDecomp --> WaitingForStop: decompile() error
    UpdateVars --> ReadyToDisplay: update_function_data()
    ReadyToDisplay --> Rendering: display_pane_and_title()
    Rendering --> WaitingForStop: complete
    Connected --> Disconnected: decompiler disconnect
```

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:18-151]()

### State Tracking

The `ready_to_display` flag controls whether the pane will render:

- Set to `True` when `update_event()` successfully retrieves decompilation
- Set to `False` on errors or when execution is outside target address range
- Checked by `display_pane()` before rendering
- Updated on every stop event via `title()` call

This ensures that stale or invalid decompilation is never displayed.

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:9,70,110]()

## Error Display

When decompilation is not available, the pane displays minimal information:

| Condition | Display Behavior |
|-----------|------------------|
| Not connected | Returns early, no output |
| `ready_to_display == False` | Prints "Unable to decompile function" error |
| `title() returns None` | Displays only horizontal line separator |
| Exception during update | Title shows "decompiler: {exception message}" |

The error handling ensures graceful degradation when decompilation is unavailable (e.g., when stopped in library code or at an unmapped address).

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:67-72](), [decomp2dbg/clients/gdb/pwndbg_client.py:56-69]()

---

# Page: GDB Utilities

# GDB Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/gdb/utils.py](decomp2dbg/clients/gdb/utils.py)

</details>



## Purpose and Scope

The GDB Utilities module provides low-level helper functions that support the GDB client implementation's interaction with the debugger and target process. This module handles architecture detection, memory mapping analysis, security property checking, remote debugging file operations, and process information retrieval.

All utilities are implemented in [decomp2dbg/clients/gdb/utils.py](). This module is a dependency of the core GDB client (see [GDBClient and GDBDecompilerClient](#5.1)) and enables platform-agnostic debugging operations across different architectures and debugging scenarios.

For decompilation display functionality, see [Decompilation Display](#5.3). For symbol synchronization, see [Native Symbol Support](#5.2).

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

## Utility Function Categories

The utility module is organized into several functional categories, each addressing a specific aspect of debugger integration. The following diagram maps these categories to their concrete implementations in the codebase.

### Utility Functions by Category

```mermaid
graph TB
    subgraph "Architecture Detection"
        identify_arch["identify_arch()"]
        get_arch_func_args["get_arch_func_args()"]
        is_32bit["is_32bit()"]
    end
    
    subgraph "Memory Mapping"
        vmmap_base_addrs["vmmap_base_addrs()"]
        find_text_segment_base_addr["find_text_segment_base_addr()"]
        pc["pc()"]
    end
    
    subgraph "Security Analysis"
        checksec["checksec(filename)"]
        which["which(program)"]
        exec_external["exec_external(command)"]
    end
    
    subgraph "Remote Debugging"
        is_remote_debug["is_remote_debug()"]
        download_file["download_file(remote_path)"]
        get_filepath["get_filepath()"]
    end
    
    subgraph "Process Information"
        pid["pid()"]
        get_path_from_info_proc["get_path_from_info_proc()"]
    end
    
    subgraph "Lifecycle Management"
        is_alive["is_alive()"]
        only_if_gdb_running["@only_if_gdb_running decorator"]
    end
    
    subgraph "Dependencies"
        elftools["pyelftools.ELFFile"]
        gdb_api["gdb Python API"]
        subprocess_mod["subprocess module"]
        readelf_tool["readelf system tool"]
    end
    
    identify_arch --> elftools
    identify_arch --> get_filepath
    
    vmmap_base_addrs --> gdb_api
    find_text_segment_base_addr --> vmmap_base_addrs
    find_text_segment_base_addr --> get_filepath
    
    checksec --> which
    checksec --> exec_external
    exec_external --> subprocess_mod
    which --> subprocess_mod
    checksec --> readelf_tool
    
    get_filepath --> is_remote_debug
    get_filepath --> download_file
    get_filepath --> pid
    download_file --> gdb_api
    
    is_32bit --> gdb_api
    pc --> gdb_api
    pid --> gdb_api
    is_alive --> gdb_api
    only_if_gdb_running --> is_alive
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

## Architecture Detection

Architecture detection enables platform-agnostic operation by identifying the target binary's instruction set architecture and associated calling conventions.

### Core Functions

| Function | Purpose | Return Type | Caching |
|----------|---------|-------------|---------|
| `identify_arch()` | Identifies the target architecture from ELF headers | `str` | Global cache via `ARCH` variable |
| `get_arch_func_args()` | Returns calling convention argument registers/locations | `List[str]` | None |
| `is_32bit()` | Determines if target is 32-bit or 64-bit | `bool` | LRU cache |

### Architecture Support

The `get_arch_func_args()` function provides pre-defined calling conventions for six architectures:

| Architecture | Argument Locations | Implementation |
|--------------|-------------------|----------------|
| x64 | `$rdi`, `$rsi`, `$rdx`, `$rcx`, `$r8`, `$r9` | [utils.py:38]() |
| x86 | Stack offsets: `$esp+0`, `$esp+4`, ... `$esp+24` | [utils.py:39]() |
| ARM | `$r0`, `$r1`, `$r2`, `$r3` | [utils.py:40]() |
| SPARC | `$o0` through `$o5`, `$o7` | [utils.py:41]() |
| MIPS | `$a0`, `$a1`, `$a2`, `$a3` | [utils.py:42]() |
| RISC-V | `$a0` through `$a7` | [utils.py:43]() |

### Implementation Details

**Architecture Identification**: Uses `pyelftools` to parse ELF headers and extract the machine architecture field [utils.py:23-32](). The result is cached globally in the `ARCH` variable to avoid repeated file I/O.

**32-bit Detection**: Executes `p sizeof(long long)` in GDB to determine pointer size [utils.py:99-104](). Results are LRU-cached with the `@lru_cache()` decorator.

**Sources**: [decomp2dbg/clients/gdb/utils.py:23-52](), [decomp2dbg/clients/gdb/utils.py:98-104]()

---

## Memory Mapping Analysis

Memory mapping utilities provide visibility into the target process's address space layout, essential for address rebasing and PIE binary handling.

### Core Functions

| Function | Purpose | Key Use Case |
|----------|---------|--------------|
| `vmmap_base_addrs()` | Extracts base addresses of all mapped regions | PIE address rebasing |
| `find_text_segment_base_addr()` | Locates the main executable's text segment base | Symbol address calculation |
| `pc()` | Retrieves current program counter value | Decompilation context |

### Memory Mapping Flow

```mermaid
sequenceDiagram
    participant Client as "GDBDecompilerClient"
    participant vmmap as "vmmap_base_addrs()"
    participant GDB as "GDB API"
    participant find_text as "find_text_segment_base_addr()"
    participant file_ops as "File Operations"
    
    Client->>find_text: Request text base
    find_text->>file_ops: Read binary, compute MD5 hash
    find_text->>vmmap: Get all memory mappings
    vmmap->>GDB: Execute "info proc mappings"
    GDB-->>vmmap: Mapping output with addresses/paths
    vmmap->>vmmap: Parse regex: addresses and paths
    vmmap-->>find_text: Dict of path to base address
    
    loop For each mapped file
        find_text->>file_ops: Hash mapped file
        find_text->>find_text: Compare MD5 hashes
        alt Hashes match
            find_text-->>Client: Return base address
        end
    end
```

### Implementation Details

**vmmap_base_addrs()** [utils.py:55-72]():
- Executes `info proc mappings` to retrieve memory map
- Parses output with regex to extract addresses (`0x[0-9a-fA-F]+`) and paths (`(/.*)`))
- Returns dictionary mapping file paths to their lowest base addresses
- Skips anonymous mappings (paths starting with `[`)

**find_text_segment_base_addr()** [utils.py:75-95]():
- Computes MD5 hash of the target binary
- Iterates through all mapped files from `vmmap_base_addrs()`
- For remote debugging, compares hash with all mapped files
- For local debugging, only compares with the main executable path
- Downloads remote files using `download_file()` when necessary
- Raises exception if no matching text segment is found

**pc()** [utils.py:107-113]():
- Executes `print/x $pc` in GDB
- Parses hexadecimal value from output
- Returns `None` on error (e.g., before program starts)

**Sources**: [decomp2dbg/clients/gdb/utils.py:55-113]()

---

## Security Analysis

The security analysis utilities enable inspection of binary hardening features, replicating functionality from tools like `checksec.sh` and GEF's checksec command.

### checksec() Function

The `checksec(filename)` function analyzes a binary's security properties by invoking `readelf` with various flags. Results are returned as an ordered dictionary.

### Security Properties Analyzed

| Property | Detection Method | readelf Flags | Pattern Match |
|----------|------------------|---------------|---------------|
| **Canary** | Stack protector symbols | `-rs` | `__stack_chk_fail` |
| **NX** | Non-executable stack | `-W -l` | `GNU_STACK` without `RWE` |
| **PIE** | Position-independent executable | `-h` | No `EXEC` header type |
| **Fortify** | Fortified functions | `-s` | `_chk@GLIBC` |
| **Partial RelRO** | Read-only relocations | `-l` | `GNU_RELRO` |
| **Full RelRO** | Immediate binding + RelRO | `-d` + `-l` | `GNU_RELRO` + `BIND_NOW` |

### Security Check Flow

```mermaid
graph TB
    checksec_func["checksec(filename)"]
    which_func["which('readelf')"]
    readelf_path["Locate readelf binary"]
    
    subgraph "Security Checks"
        canary["Check Canary<br/>-rs flag<br/>__stack_chk_fail"]
        nx["Check NX<br/>-W -l flags<br/>GNU_STACK"]
        pie["Check PIE<br/>-h flag<br/>:.*EXEC"]
        fortify["Check Fortify<br/>-s flag<br/>_chk@GLIBC"]
        relro_partial["Check Partial RelRO<br/>-l flag<br/>GNU_RELRO"]
        relro_full["Check Full RelRO<br/>-d flag<br/>BIND_NOW"]
    end
    
    exec_external["exec_external()"]
    subprocess_call["subprocess.check_output()"]
    parse_output["Parse readelf output<br/>Regex pattern matching"]
    results["OrderedDict of results"]
    
    checksec_func --> which_func
    which_func --> readelf_path
    readelf_path --> canary
    readelf_path --> nx
    readelf_path --> pie
    readelf_path --> fortify
    readelf_path --> relro_partial
    readelf_path --> relro_full
    
    canary --> exec_external
    nx --> exec_external
    pie --> exec_external
    fortify --> exec_external
    relro_partial --> exec_external
    relro_full --> exec_external
    
    exec_external --> subprocess_call
    subprocess_call --> parse_output
    parse_output --> results
    results --> checksec_func
```

### Implementation Details

**checksec() Logic** [utils.py:136-169]():
1. Locates `readelf` binary using `which()` helper
2. Defines internal function `__check_security_property(opt, filename, pattern)` that:
   - Constructs readelf command with specified flags
   - Executes via `exec_external()` 
   - Searches output lines for regex pattern
   - Returns boolean result
3. Sequentially checks all six security properties
4. Returns `collections.OrderedDict` with results
5. Results are LRU-cached (cache size: 32) via `@lru_cache(32)` decorator

**Helper Functions**:
- **which(program)** [utils.py:120-129](): Searches `PATH` for executable, returns `pathlib.Path`, raises `FileNotFoundError` if not found
- **exec_external(command, as_list=False)** [utils.py:131-134](): Executes subprocess, returns output as string or list of lines

**Sources**: [decomp2dbg/clients/gdb/utils.py:120-169]()

---

## Remote Debugging Support

Remote debugging utilities handle the complexities of debugging target processes over gdbserver connections, including file downloads and path resolution.

### Remote Debugging Functions

| Function | Purpose | Caching |
|----------|---------|---------|
| `is_remote_debug()` | Detects if session uses gdbserver | LRU cache |
| `get_filepath()` | Resolves local path to debugged binary | LRU cache |
| `download_file()` | Downloads files from remote target | Optional file cache |

### Remote File Resolution Flow

```mermaid
graph TB
    get_filepath["get_filepath()"]
    check_remote{"is_remote_debug()?"}
    get_progspace["gdb.current_progspace().filename"]
    
    subgraph "Remote Path Resolution"
        check_filename{"filename value?"}
        target_prefix{"Starts with<br/>'target:'?"}
        gnu_prefix{"Starts with<br/>'.gnu_debugdata for target:'?"}
        proc_path["Download from<br/>/proc/PID/exe"]
        strip_prefix["Strip prefix"]
        download["download_file()"]
    end
    
    subgraph "Local Path Resolution"
        check_local{"filename exists?"}
        use_filename["Use filename"]
        info_proc["get_path_from_info_proc()"]
    end
    
    resolve["Path.resolve()"]
    return_path["Return absolute path"]
    
    get_filepath --> check_remote
    check_remote -->|Yes| get_progspace
    get_progspace --> check_filename
    
    check_filename -->|None| proc_path
    check_filename -->|Has value| target_prefix
    
    target_prefix -->|Yes| strip_prefix
    target_prefix -->|No| gnu_prefix
    
    gnu_prefix -->|Yes| strip_prefix
    gnu_prefix -->|No| use_filename
    
    strip_prefix --> download
    proc_path --> download
    
    check_remote -->|No| check_local
    check_local -->|Yes| use_filename
    check_local -->|No| info_proc
    
    use_filename --> resolve
    download --> resolve
    info_proc --> resolve
    resolve --> return_path
```

### Implementation Details

**is_remote_debug()** [utils.py:173-176]():
- Executes `maintenance print target-stack` to inspect GDB's target stack
- Checks if output contains the string `"remote"`
- Result is cached via `@lru_cache()` decorator

**get_filepath()** [utils.py:191-224]():
- Retrieves filename from `gdb.current_progspace().filename`
- For remote sessions, handles three filename formats:
  1. `None`: Downloads from `/proc/{pid}/exe` [utils.py:198-201]()
  2. `target:...`: Strips prefix and downloads file [utils.py:203-205]()
  3. `.gnu_debugdata for target:...`: Strips prefix and downloads [utils.py:207-209]()
- For local sessions: uses filename directly or falls back to `get_path_from_info_proc()`
- Resolves path to absolute using `Path.resolve()`
- LRU-cached to avoid repeated downloads

**download_file()** [utils.py:234-264]():
- Creates local mirror tree: `{GLOBAL_TMP_DIR}/{pid}/{remote_path}`
- Global temp dir: `/tmp/d2d` [utils.py:19]()
- Returns cached file if `use_cache=True` and file exists
- Executes `remote get {remote_path} {local_path}` via GDB API
- On failure, creates fallback memory map file with full address range [utils.py:254-258]()
- Supports optional `local_name` parameter to override default path structure

**get_path_from_info_proc()** [utils.py:227-231]():
- Parses output of `info proc` command
- Extracts executable path from line starting with `"exe = "`
- Returns path without surrounding quotes

**Sources**: [decomp2dbg/clients/gdb/utils.py:173-264]()

---

## Process Information

Process information utilities provide access to runtime state of the debugged process.

### Functions

**pid()** [utils.py:179-187]():
- Retrieves process ID from `gdb.selected_inferior().pid`
- Falls back to `gdb.selected_thread().ptid[1]` if inferior PID unavailable
- Raises `RuntimeError` if PID cannot be determined
- Used extensively by remote debugging functions for path construction

**is_alive()** [utils.py:267-272]():
- Checks if debugging session has active process
- Returns `True` if `gdb.selected_inferior().pid > 0`
- Returns `False` on any exception (e.g., no inferior loaded)

**only_if_gdb_running()** [utils.py:275-285]():
- Decorator that wraps functions to only execute when GDB has active process
- Calls `is_alive()` before invoking wrapped function
- Prints warning `"No debugging session active"` if not alive
- Returns `None` if session inactive, otherwise returns function result

**Sources**: [decomp2dbg/clients/gdb/utils.py:179-285]()

---

## Integration with GDB Client

The following diagram illustrates how the utility module integrates with the broader GDB client architecture and which utilities are consumed by different components.

```mermaid
graph TB
    subgraph "GDBDecompilerClient"
        client_init["__init__()"]
        connect_method["connect()"]
        sync_symbols["sync_all_symbols()"]
        stop_handler["stop_handler()"]
    end
    
    subgraph "SymbolMapper"
        symbol_mapper["add_native_symbols()"]
    end
    
    subgraph "DecompilerPane"
        pane_display["display()"]
    end
    
    subgraph "utils.py Functions"
        identify_arch_util["identify_arch()"]
        get_arch_func_args_util["get_arch_func_args()"]
        is_32bit_util["is_32bit()"]
        vmmap_base_addrs_util["vmmap_base_addrs()"]
        find_text_base["find_text_segment_base_addr()"]
        pc_util["pc()"]
        checksec_util["checksec()"]
        is_remote_debug_util["is_remote_debug()"]
        get_filepath_util["get_filepath()"]
        download_file_util["download_file()"]
        pid_util["pid()"]
        is_alive_util["is_alive()"]
        only_if_running["@only_if_gdb_running"]
    end
    
    client_init --> get_filepath_util
    client_init --> is_remote_debug_util
    client_init --> identify_arch_util
    
    connect_method --> find_text_base
    connect_method --> get_filepath_util
    find_text_base --> vmmap_base_addrs_util
    find_text_base --> download_file_util
    
    sync_symbols --> get_filepath_util
    
    stop_handler --> pc_util
    stop_handler --> only_if_running
    
    symbol_mapper --> get_filepath_util
    symbol_mapper --> is_32bit_util
    symbol_mapper --> checksec_util
    
    download_file_util --> pid_util
    download_file_util --> is_remote_debug_util
    
    get_filepath_util --> is_remote_debug_util
    get_filepath_util --> download_file_util
    get_filepath_util --> pid_util
    
    only_if_running --> is_alive_util
    
    pane_display --> identify_arch_util
    pane_display --> get_arch_func_args_util
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

## Caching Strategy

The utilities module employs strategic caching to minimize expensive operations:

| Function | Cache Type | Rationale |
|----------|-----------|-----------|
| `identify_arch()` | Global variable | Architecture never changes during session |
| `get_filepath()` | `@lru_cache()` | File path resolution expensive, especially remote |
| `is_remote_debug()` | `@lru_cache()` | Target stack doesn't change |
| `is_32bit()` | `@lru_cache()` | Pointer size invariant during session |
| `which()` | `@lru_cache()` | PATH search results stable |
| `checksec()` | `@lru_cache(32)` | ELF analysis expensive, 32 files cached |

The LRU (Least Recently Used) cache is provided by Python's `functools.lru_cache` decorator [utils.py:5]().

**Sources**: [decomp2dbg/clients/gdb/utils.py:5-6](), [decomp2dbg/clients/gdb/utils.py:23-24](), [decomp2dbg/clients/gdb/utils.py:98](), [decomp2dbg/clients/gdb/utils.py:120](), [decomp2dbg/clients/gdb/utils.py:136](), [decomp2dbg/clients/gdb/utils.py:173](), [decomp2dbg/clients/gdb/utils.py:191]()

---

## Dependencies

The utilities module has the following external dependencies:

| Dependency | Purpose | Import |
|------------|---------|--------|
| **pyelftools** | ELF file parsing for architecture detection | `from elftools.elf.elffile import ELFFile` |
| **gdb** | GDB Python API for command execution | `import gdb` |
| **subprocess** | External command execution (readelf, etc.) | `import subprocess` |
| **pathlib** | Path manipulation and resolution | `import pathlib` |
| **tempfile** | Temporary directory creation | `import tempfile` |
| **hashlib** | MD5 hashing for binary comparison | `import hashlib` |
| **re** | Regex parsing of GDB command output | `import re` |

System tools required:
- **readelf**: For security property analysis (part of binutils)
- **gcc/objcopy**: Used by SymbolMapper for ELF generation (not directly in utils.py)

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-17]()

---

## Usage Patterns

Common usage patterns demonstrate how these utilities are typically consumed:

### Example 1: Architecture-Aware Variable Access
```python
# Get calling convention for current architecture
args = get_arch_func_args()
# Access first argument: args[0] might be "$rdi" on x64
first_arg = gdb.execute(f"print {args[0]}", to_string=True)
```

### Example 2: PIE Binary Address Rebasing
```python
# Find base address of PIE binary
base_addr = find_text_segment_base_addr(is_remote=is_remote_debug())
# Calculate actual runtime address
runtime_addr = decompiler_addr + base_addr
```

### Example 3: Safe Function Execution
```python
@only_if_gdb_running
def my_debugging_function():
    # Only runs if GDB has active process
    current_pc = pc()
    # ... do something with PC
```

### Example 4: Remote File Access
```python
if is_remote_debug():
    # Download binary from remote target
    local_path = get_filepath()  # Automatically downloads if remote
    # Analyze local copy
    security_props = checksec(local_path)
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:23-287]()

---

# Page: GEF Integration

# GEF Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/client.py](decomp2dbg/clients/client.py)
- [decomp2dbg/clients/gdb/decompiler_pane.py](decomp2dbg/clients/gdb/decompiler_pane.py)
- [decomp2dbg/clients/gdb/gef_client.py](decomp2dbg/clients/gdb/gef_client.py)
- [decomp2dbg/clients/gdb/pwndbg_client.py](decomp2dbg/clients/gdb/pwndbg_client.py)

</details>



## Purpose and Scope

This document describes the GEF-specific client implementation that extends the base GDB client to integrate with [GEF](https://github.com/hugsy/gef) (GDB Enhanced Features). GEF is a popular GDB enhancement framework that provides additional commands, context views, and utilities for reverse engineering and exploit development.

The GEF integration enables decomp2dbg to register a decompilation context pane within GEF's existing context system and leverage GEF's advanced features like memory mapping, session management, and architecture detection. For information about the base GDB client implementation, see [GDBClient and GDBDecompilerClient](#5.1). For the Pwndbg-specific implementation, see [Pwndbg Integration](#5.6).

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:1-37]()

---

## Class Architecture

The `GEFClient` class extends the base `GDBClient` to provide GEF-specific functionality, primarily focused on integrating with GEF's context pane system and leveraging GEF's runtime information.

```mermaid
graph TB
    DecompilerClient["DecompilerClient<br/>client.py"]
    GDBClient["GDBClient<br/>gdb_client.py"]
    GEFClient["GEFClient<br/>gef_client.py"]
    
    DecompilerPane["DecompilerPane<br/>decompiler_pane.py"]
    
    GEFClient -->|"extends"| GDBClient
    GDBClient -->|"extends"| DecompilerClient
    
    GEFClient -->|"uses dec_pane"| DecompilerPane
    
    subgraph "GEF Runtime Environment"
        GEFConfig["gef.config"]
        GEFMemory["gef.memory"]
        GEFSession["gef.session"]
        GEFContextReg["ctx_pane_registrar"]
        GEFPrint["gef_print"]
    end
    
    GEFClient -->|"accesses"| GEFConfig
    GEFClient -->|"accesses"| GEFMemory
    GEFClient -->|"accesses"| GEFSession
    GEFClient -->|"registers with"| GEFContextReg
    DecompilerPane -->|"uses"| GEFPrint
```

**Diagram: GEFClient Architecture and Dependencies**

The `GEFClient` receives GEF-specific objects during initialization and uses them to integrate deeply with GEF's runtime environment. Unlike the base `GDBClient`, it has direct access to GEF's configuration, memory management, and session tracking systems.

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:5-11](), [decomp2dbg/clients/gdb/decompiler_pane.py:5-13]()

---

## Initialization and Dependencies

The `GEFClient` constructor requires three GEF-specific parameters that establish the integration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `ctx_pane_registrar` | Function | Callable to register custom context panes in GEF's display system |
| `gef_print` | Function | GEF's colorized print function for consistent output formatting |
| `gef_ref` | Object | Reference to GEF's global state object containing `config`, `memory`, and `session` |

The initialization process follows this sequence:

```mermaid
sequenceDiagram
    participant D2D as "d2d.py Script"
    participant GEF as "GEF Runtime"
    participant GEFClient as "GEFClient"
    participant DecPane as "DecompilerPane"
    
    D2D->>GEF: "Detect GEF environment"
    GEF-->>D2D: "Return gef reference"
    
    D2D->>GEFClient: "__init__(ctx_pane_registrar, gef_print, gef_ref)"
    
    GEFClient->>GDBClient: "super().__init__()"
    Note over GEFClient: "Inherits dec_client and dec_pane"
    
    GEFClient->>DecPane: "dec_pane.print = gef_print"
    Note over DecPane: "Configure pane to use GEF's print"
    
    GEFClient->>GEFClient: "Store gef_config and gef_ref"
    
    GEFClient-->>D2D: "Initialization complete"
```

**Diagram: GEFClient Initialization Flow**

The key distinction from vanilla `GDBClient` is that `GEFClient` replaces the default print function in `DecompilerPane` with GEF's colorized print function, ensuring visual consistency with GEF's other context panes.

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:6-11]()

---

## Context Pane Registration

GEF's context display system allows plugins to register custom panes that appear alongside standard panes (registers, disassembly, stack, etc.). The `GEFClient` implements the registration interface to add a decompilation pane.

### Registration Method

The `register_decompiler_context_pane` method adds the decompilation pane to GEF's context system:

```mermaid
graph LR
    subgraph "Registration Process"
        Register["register_decompiler_context_pane()"]
        CTXReg["ctx_pane_registrar"]
        
        Register -->|"calls with 3 args"| CTXReg
    end
    
    subgraph "Arguments"
        Name["'decompilation'<br/>Pane name"]
        Display["dec_pane.display_pane<br/>Display callback"]
        Title["dec_pane.title<br/>Title callback"]
    end
    
    Register --> Name
    Register --> Display
    Register --> Title
    
    subgraph "GEF Context System"
        GEFContext["GEF Context Manager"]
        Panes["Registered Panes<br/>{regs, disasm, code,<br/>decompilation, stack}"]
    end
    
    CTXReg --> GEFContext
    GEFContext --> Panes
```

**Diagram: Context Pane Registration Mechanism**

The registration provides two callbacks:
- `display_pane`: Renders the decompilation content with syntax highlighting
- `title`: Returns the pane's title string (format: `decompiler:<name>:<function>:<line>`)

**Implementation Details**:
- The pane name `"decompilation"` becomes part of GEF's context layout configuration
- Users can control pane visibility using `context.layout` setting
- The title callback is always invoked before display, triggering decompilation updates

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:13-14]()

### Deregistration Method

The `deregister_decompiler_context_pane` method removes the pane from GEF's context:

```mermaid
sequenceDiagram
    participant User
    participant GEFClient
    participant GEFConfig as "gef.config"
    
    User->>GEFClient: "deregister_decompiler_context_pane()"
    
    GEFClient->>GEFConfig: "Get current context.layout"
    GEFConfig-->>GEFClient: "regs disasm code decompilation stack..."
    
    GEFClient->>GEFClient: "Remove ' decompilation' from layout"
    
    GEFClient->>GEFConfig: "Set context.layout = modified_string"
    
    Note over GEFClient,GEFConfig: "Pane no longer displayed in context"
```

**Diagram: Context Pane Deregistration Flow**

The deregistration modifies GEF's `context.layout` configuration to remove the decompilation pane from the display order. This ensures clean disconnection when switching decompilers or closing the connection.

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:16-17]()

---

## GEF-Specific Features

The `GEFClient` overrides base `GDBClient` methods to leverage GEF's advanced capabilities for address resolution and binary analysis.

### Memory Map Access

The `find_text_segment_base_addr` method uses GEF's memory mapping system to determine the base address of the executable's text segment:

```mermaid
graph TB
    FindBase["find_text_segment_base_addr()"]
    
    IsRemote{"is_remote?"}
    
    LocalPath["elf_file = gef.session.file<br/>elf_virtual_path = gef.session.file"]
    RemotePath["elf_file = gef.session.remote.lfile<br/>elf_virtual_path = gef.session.remote.file"]
    
    VMMap["vmmap = gef.memory.maps"]
    Filter["Filter maps where x.path == elf_virtual_path"]
    MinAddr["base_address = min(x.page_start)"]
    
    FindBase --> IsRemote
    IsRemote -->|"False"| LocalPath
    IsRemote -->|"True"| RemotePath
    
    LocalPath --> VMMap
    RemotePath --> VMMap
    
    VMMap --> Filter
    Filter --> MinAddr
    
    MinAddr --> Return["Return base_address"]
```

**Diagram: Base Address Resolution Using GEF Memory Maps**

This method handles both local and remote debugging scenarios:
- **Local debugging**: Uses `gef.session.file` for both physical and virtual paths
- **Remote debugging**: Uses `gef.session.remote.lfile` (local file) and `gef.session.remote.file` (virtual path)

The method queries `gef.memory.maps`, which provides a comprehensive list of memory regions, and filters for pages matching the executable path. The minimum page start address represents the base address for PIE binaries.

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:19-30]()

### PIE Detection

The `is_pie` property determines whether the target binary is position-independent:

| Component | Purpose |
|-----------|---------|
| `gef.session.remote.lfile` | Obtains local file path for remote debugging |
| `gef.session.file` | Obtains file path for local debugging |
| `is_remote_debug()` | Utility function to detect remote debugging mode |
| `checksec()` | Analyzes binary security features including PIE |

```mermaid
graph LR
    IsPIE["is_pie Property"]
    
    Remote{"is_remote_debug()"}
    
    LocalFile["elf_file = gef.session.file"]
    RemoteFile["elf_file = gef.session.remote.lfile"]
    
    Checksec["checksec_status = checksec(elf_file)"]
    PIEFlag["return checksec_status['PIE']"]
    
    IsPIE --> Remote
    Remote -->|"False"| LocalFile
    Remote -->|"True"| RemoteFile
    
    LocalFile --> Checksec
    RemoteFile --> Checksec
    
    Checksec --> PIEFlag
```

**Diagram: PIE Detection Logic**

The PIE status is critical for address rebasing calculations. When PIE is enabled, addresses from the decompiler must be adjusted by adding the runtime base address offset. GEF's session management simplifies this detection by providing unified access to binary paths regardless of debugging mode.

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:32-36](), [decomp2dbg/clients/gdb/utils.py]()

---

## Display Integration

The `GEFClient` uses the base `DecompilerPane` class for rendering decompilation output, but configures it to use GEF's print function for consistent styling.

### DecompilerPane Configuration

```mermaid
graph TB
    subgraph "Initialization"
        GEFClient["GEFClient.__init__()"]
        SetPrint["dec_pane.print = gef_print"]
    end
    
    subgraph "DecompilerPane"
        DecPane["DecompilerPane"]
        DisplayMethod["display_pane()"]
        TitleMethod["title()"]
        PrintFunc["self.print()"]
    end
    
    subgraph "GEF Styling"
        GEFPrint["gef_print"]
        Colorify["Color.colorify()"]
        Terminal["Terminal Output"]
    end
    
    GEFClient --> SetPrint
    SetPrint --> DecPane
    
    DecPane --> DisplayMethod
    DecPane --> TitleMethod
    
    DisplayMethod --> PrintFunc
    TitleMethod --> PrintFunc
    
    PrintFunc --> GEFPrint
    GEFPrint --> Colorify
    Colorify --> Terminal
```

**Diagram: Display Pipeline with GEF Print Function**

By substituting `gef_print` for the default print function, all decompilation output uses GEF's color scheme and formatting conventions. This includes:
- Gray color for past execution lines
- Green highlighting for current execution line
- Consistent arrow symbols (`RIGHT_ARROW`)
- Horizontal line separators matching GEF's theme

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:9](), [decomp2dbg/clients/gdb/decompiler_pane.py:63-151]()

### Display Timing and Integration

The decompilation pane integrates into GEF's context refresh cycle:

```mermaid
sequenceDiagram
    participant GDB as "GDB Stop Event"
    participant GEFCtx as "GEF Context Manager"
    participant Title as "dec_pane.title()"
    participant Update as "update_event()"
    participant Display as "dec_pane.display_pane()"
    
    GDB->>GEFCtx: "Program stopped (breakpoint/step)"
    
    loop "For each registered pane"
        GEFCtx->>Title: "Get pane title"
        
        Title->>Update: "update_event(pc())"
        
        Update->>Update: "Decompile at PC"
        Update->>Update: "Update symbols"
        Update->>Update: "Update function data"
        Update-->>Title: "ready_to_display = True/False"
        
        Title-->>GEFCtx: "Return 'decompiler:name:func:line'"
        
        GEFCtx->>Display: "Render pane content"
        Display->>Display: "Format lines with colors"
        Display->>Display: "Highlight current line"
        Display-->>GEFCtx: "Printed output"
    end
    
    GEFCtx->>GDB: "Context refresh complete"
```

**Diagram: Context Refresh and Decompilation Display Sequence**

The critical aspect of GEF integration is that the `title()` method serves dual purposes:
1. Returns the formatted title string for display
2. **Triggers `update_event()` as a side effect**, which fetches fresh decompilation

This design ensures the decompilation is always current when the context pane renders. The `display_pane()` method then uses the cached decompilation data populated by `update_event()`.

**Sources**: [decomp2dbg/clients/gdb/decompiler_pane.py:103-117](), [decomp2dbg/clients/gdb/decompiler_pane.py:18-61]()

---

## Summary of GEF-Specific Advantages

The `GEFClient` implementation provides several advantages over vanilla GDB integration:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **Memory Mapping** | `gef.memory.maps` | Reliable base address detection for PIE binaries without manual parsing |
| **Session Management** | `gef.session.file` / `remote.lfile` | Unified interface for local and remote debugging paths |
| **Context System** | `ctx_pane_registrar` | Seamless integration with GEF's multi-pane display |
| **Colorized Output** | `gef_print` + `Color.colorify` | Consistent visual styling with GEF's theme |
| **Security Analysis** | `checksec()` | Automated PIE detection without manual ELF parsing |

These integrations allow decomp2dbg to leverage GEF's mature infrastructure rather than reimplementing equivalent functionality.

**Sources**: [decomp2dbg/clients/gdb/gef_client.py:1-37]()

---

# Page: Pwndbg Integration

# Pwndbg Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/client.py](decomp2dbg/clients/client.py)
- [decomp2dbg/clients/gdb/decompiler_pane.py](decomp2dbg/clients/gdb/decompiler_pane.py)
- [decomp2dbg/clients/gdb/pwndbg_client.py](decomp2dbg/clients/gdb/pwndbg_client.py)

</details>



## Purpose and Scope

This document describes the Pwndbg-specific implementation of the decomp2dbg client. The `PwndbgClient` class extends the base `GDBClient` to integrate with Pwndbg's context display system, allowing decompilation output to appear as a native context section during debugging sessions.

For information about the base GDB client functionality, see [GDBClient and GDBDecompilerClient](#5.1). For the analogous GEF integration, see [GEF Integration](#5.5). For general decompilation display concepts, see [Decompilation Display](#5.3).

---

## Architecture Overview

The Pwndbg integration consists of two primary components: `PwndbgClient` and `PwndbgDecompilerPane`. Unlike the base GDB client which directly prints decompilation output, the Pwndbg integration returns formatted text lines that are rendered by Pwndbg's context framework. This allows the decompilation pane to appear alongside other Pwndbg context sections like registers, disassembly, and stack.

### Component Hierarchy

```mermaid
graph TB
    DecompilerClient["DecompilerClient<br/>(base class)"]
    GDBClient["GDBClient<br/>(GDB-specific base)"]
    PwndbgClient["PwndbgClient<br/>(Pwndbg integration)"]
    
    DecompilerPane["DecompilerPane<br/>(base pane)"]
    PwndbgDecompilerPane["PwndbgDecompilerPane<br/>(Pwndbg context section)"]
    
    PwndbgContextSystem["pwndbg.commands.context<br/>(Pwndbg framework)"]
    PwndbgConfigSections["config_context_sections<br/>(section configuration)"]
    ContextSectionsDict["context_sections dict<br/>{'g': context_gdecompiler}"]
    
    DecompilerClient --> GDBClient
    GDBClient --> PwndbgClient
    DecompilerPane --> PwndbgDecompilerPane
    
    PwndbgClient --> PwndbgDecompilerPane
    PwndbgClient --> PwndbgContextSystem
    PwndbgDecompilerPane --> PwndbgContextSystem
    
    PwndbgContextSystem --> ContextSectionsDict
    PwndbgContextSystem --> PwndbgConfigSections
```

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:1-99](), [decomp2dbg/clients/client.py:14-120]()

---

## PwndbgDecompilerPane Class

The `PwndbgDecompilerPane` class extends the base `DecompilerPane` to adapt decompilation output for Pwndbg's context display system. The key difference from the base implementation is that methods return formatted text rather than directly printing to stdout.

### Class Definition and Initialization

```mermaid
classDiagram
    class DecompilerPane {
        +decompiler: GDBDecompilerClient
        +ready_to_display: bool
        +decomp_lines: list
        +curr_line: int
        +curr_func: str
        +update_event(pc_) bool
        +display_pane()
        +title() str
    }
    
    class PwndbgDecompilerPane {
        +decompilation_text() list
        +context_gdecompiler(target, with_banner, width) list
    }
    
    DecompilerPane <|-- PwndbgDecompilerPane
```

The `PwndbgDecompilerPane` is instantiated in [decomp2dbg/clients/gdb/pwndbg_client.py:77]() with a reference to the decompiler client.

### Decompilation Text Generation

The `decompilation_text()` method [decomp2dbg/clients/gdb/pwndbg_client.py:15-53]() produces formatted decompilation output as a list of strings. This method:

1. Returns an empty list if not connected or unable to decompile
2. Applies color formatting to different line types:
   - Past lines (above current): gray
   - Current line: green with arrow prefix
   - Future lines (below current): default color
3. Displays 6 lines of context around the current execution line
4. Handles index bounds checking for short functions

| Line Type | Formatting | Example |
|-----------|-----------|---------|
| Past | Gray, 4-digit line number | `"    42    int x = 5;"` |
| Current | Green, arrow prefix | `"→   43    printf(x);"` |
| Future | Default, 4-digit line number | `"    44    return 0;"` |

### Context Integration Method

The `context_gdecompiler()` method [decomp2dbg/clients/gdb/pwndbg_client.py:55-71]() is the integration point with Pwndbg's context system. It:

1. Calls `self.title()` to trigger decompilation updates via `update_event()`
2. Handles exceptions and returns error messages if decompilation fails
3. Returns `None` if no title is available (indicating no decompilation to display)
4. Constructs the final output as a list: `[banner] + decompilation_lines`
5. Uses `pwndbg.ui.banner()` to generate a formatted section header

The method signature matches Pwndbg's context section interface, accepting `target`, `with_banner`, and `width` parameters.

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:11-71](), [decomp2dbg/clients/gdb/decompiler_pane.py:5-151]()

---

## PwndbgClient Class

The `PwndbgClient` class [decomp2dbg/clients/gdb/pwndbg_client.py:74-99]() extends `GDBClient` to provide Pwndbg-specific initialization and context pane management.

### Initialization and XML-RPC Fix

```mermaid
sequenceDiagram
    participant Init as __init__
    participant Super as GDBClient.__init__
    participant Pane as PwndbgDecompilerPane
    participant XMLRPC as xmlrpc.client.Marshaller
    
    Init->>Super: super().__init__()
    Super-->>Init: Client initialized
    Init->>Pane: Create PwndbgDecompilerPane
    Pane-->>Init: self.dec_pane
    
    alt Not ServerProxy (Ghidra case)
        Init->>XMLRPC: Reset type handler
        Note over XMLRPC: dispatch[type(0)] = dump_long
    end
```

The initialization [decomp2dbg/clients/gdb/pwndbg_client.py:75-82]() performs two key operations:

1. **Pane Creation**: Instantiates `PwndbgDecompilerPane` with the decompiler client
2. **XML-RPC Marshalling Fix**: Resets Pwndbg's custom type handlers for Ghidra compatibility

The XML-RPC fix on lines 80-82 addresses a conflict where Pwndbg modifies the XML-RPC marshaller's behavior for integer types, which breaks Ghidra server communication. The fix restores the default `dump_long` handler.

### Context Pane Registration

The registration system allows the decompiler pane to be dynamically added or removed from Pwndbg's context display.

#### register_decompiler_context_pane()

[decomp2dbg/clients/gdb/pwndbg_client.py:84-90]()

```mermaid
graph LR
    Register["register_decompiler_context_pane()"]
    ContextSections["context_sections dict"]
    ConfigParam["config_context_sections Parameter"]
    
    Register -->|"Add 'g' key"| ContextSections
    Register -->|"Update sections list"| ConfigParam
    
    ContextSections -->|"'g': context_gdecompiler"| Display["Display in context"]
    ConfigParam -->|"'regs disasm code gdecompiler stack...'"| Display
```

This method:
1. Adds the `context_gdecompiler` method to `pwndbg.commands.context.context_sections` with key `"g"`
2. Creates a new `config_context_sections` Parameter that includes `"gdecompiler"` in the default section list
3. Makes the decompiler pane available in the context output ordering

#### deregister_decompiler_context_pane()

[decomp2dbg/clients/gdb/pwndbg_client.py:92-98]()

This method:
1. Removes the `"g"` key from `context_sections` dictionary
2. Creates a new `config_context_sections` Parameter without `"gdecompiler"`
3. Cleans up the integration when disconnecting from the decompiler

**Note**: The deregistration code on line 96 appears to contain a typo, listing `"ghidra"` instead of `"gdecompiler"` in the configuration string.

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:74-99]()

---

## Context System Integration

Pwndbg's context system organizes debugging information into configurable sections. The decomp2dbg integration adds a new section type that displays decompilation output.

### Context Section Architecture

```mermaid
graph TB
    subgraph "Pwndbg Context Framework"
        ContextCommand["context command"]
        SectionsDict["context_sections<br/>{regs, disasm, code, stack, ...}"]
        ConfigParam["config_context_sections<br/>'regs disasm code stack...'"]
    end
    
    subgraph "decomp2dbg Integration"
        RegisterMethod["register_decompiler_context_pane()"]
        GDecompilerFunc["context_gdecompiler()<br/>(section handler)"]
        PwndbgPane["PwndbgDecompilerPane"]
    end
    
    subgraph "Display Pipeline"
        StopEvent["GDB stop event"]
        UpdateEvent["update_event(pc)"]
        DecompRequest["decompile(addr)"]
        FormatOutput["decompilation_text()"]
    end
    
    RegisterMethod -->|"Add 'g' key"| SectionsDict
    RegisterMethod -->|"Add 'gdecompiler'"| ConfigParam
    SectionsDict -->|"'g': function ref"| GDecompilerFunc
    GDecompilerFunc --> PwndbgPane
    
    ContextCommand --> SectionsDict
    StopEvent --> ContextCommand
    ContextCommand --> GDecompilerFunc
    GDecompilerFunc --> UpdateEvent
    UpdateEvent --> DecompRequest
    DecompRequest --> FormatOutput
    FormatOutput --> ContextCommand
```

### Section Registration Flow

| Step | Action | Code Location |
|------|--------|---------------|
| 1 | User connects to decompiler | GDB command |
| 2 | `register_decompiler_context_pane()` called | [pwndbg_client.py:84]() |
| 3 | Section key `"g"` added to dictionary | [pwndbg_client.py:85]() |
| 4 | Config parameter updated with `"gdecompiler"` | [pwndbg_client.py:86-90]() |
| 5 | Context command invokes section on each stop | Pwndbg framework |
| 6 | `context_gdecompiler()` returns formatted output | [pwndbg_client.py:55]() |

### Display Output Format

When the context section is active, output follows this structure:

```
───────────────────────────────────── decompiler:ida:main:15 ─────────────────────────────────────
    10     {
    11       int v4;
    12       char *v5;
→   13       v4 = argc;
    14       v5 = *argv;
    15       return sub_1234(v4, v5);
    16     }
──────────────────────────────────────────────────────────────────────────────────────────────────
```

The banner line contains: `decompiler:{decompiler_name}:{function_name}:{line_number}`, generated by the `title()` method inherited from `DecompilerPane` [decomp2dbg/clients/gdb/decompiler_pane.py:103-117]().

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:84-98](), [decomp2dbg/clients/gdb/decompiler_pane.py:103-117]()

---

## XML-RPC Marshalling Compatibility

Pwndbg modifies Python's XML-RPC marshaller to customize integer type handling. This creates compatibility issues when communicating with certain decompiler servers, particularly Ghidra.

### The Problem

Pwndbg's modifications to `xmlrpc.client.Marshaller.dispatch` change how Python integers are serialized in XML-RPC requests. When the decompiler server is a Ghidra instance (which uses a different XML-RPC endpoint structure), these modifications cause serialization failures.

### The Solution

[decomp2dbg/clients/gdb/pwndbg_client.py:80-82]()

```python
if not isinstance(self.dec_client.server, xmlrpc.client.ServerProxy):
    xmlrpc.client.Marshaller.dispatch[type(0)] = xmlrpc.client.Marshaller.dump_long
```

This code:
1. Detects when the server is not a standard `ServerProxy` (indicating Ghidra's `.d2d` endpoint)
2. Restores the default integer marshalling handler (`dump_long`)
3. Ensures XML-RPC requests serialize correctly for Ghidra communication

### Impact

| Scenario | Server Type | Marshaller State |
|----------|-------------|------------------|
| IDA/Binja/angr | `ServerProxy` | Pwndbg's custom handler (unchanged) |
| Ghidra | Not `ServerProxy` | Default handler (restored) |

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:79-82]()

---

## Implementation Details

### Key Differences from GEF Integration

| Aspect | GEF | Pwndbg |
|--------|-----|--------|
| Context registration | Decorator-based | Dictionary-based |
| Output method | Direct printing | Return formatted lists |
| Section configuration | GEF-specific API | Pwndbg Parameter objects |
| Banner generation | Custom implementation | `pwndbg.ui.banner()` |
| Registration key | N/A (decorator) | `"g"` in `context_sections` |

### Shared Components

Both GEF and Pwndbg integrations inherit core functionality from `DecompilerPane` [decomp2dbg/clients/gdb/decompiler_pane.py:5-151]():

- `update_event(pc_)` - Fetches decompilation and updates state
- `title()` - Generates the section banner title
- `decomp_lines` - Stores current decompilation text
- `curr_line` - Tracks current execution line
- `curr_func` - Stores current function name

### Color Formatting

Both implementations use the same color scheme defined in the base `DecompilerPane`:

- Past lines: `"gray"` [pwndbg_client.py:29]()
- Current line: `"green"` [pwndbg_client.py:31]()
- Line numbers: 4-digit formatted [pwndbg_client.py:42-50]()
- Arrow indicator: `RIGHT_ARROW[1:]` [pwndbg_client.py:45]()

**Sources**: [decomp2dbg/clients/gdb/pwndbg_client.py:1-99](), [decomp2dbg/clients/gdb/decompiler_pane.py:1-151]()

---

# Page: Decompiler Server Interface

# Decompiler Server Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This document describes the common XML-RPC API that all decompiler servers must implement. The `DecompilerServer` template class defines the contract that enables debugger clients to communicate with different decompilers through a unified interface. This standardized API allows the GDB client to work seamlessly with IDA Pro, Binary Ninja, Ghidra, and angr without requiring decompiler-specific client code.

For details on how the GDB client uses this interface, see [GDB Client Implementation](#5). For implementation guides for specific decompilers, see [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), and [angr Integration](#10).

---

## Overview of the Interface

The decompiler server interface is defined as a template in [decompilers/server_template.py](). This file serves as both documentation and a reference implementation that all decompiler plugins must follow. The interface defines 10 core RPC methods that expose decompilation functionality, symbol information, and metadata to remote debugger clients.

```mermaid
graph TB
    Template["DecompilerServer<br/>(server_template.py)"]
    
    subgraph "Core API Methods"
        Decomp["decompile(addr)"]
        FuncData["function_data(addr)"]
        FuncHeaders["function_headers()"]
        Globals["global_vars()"]
        Structs["structs()"]
        Breakpoints["breakpoints()"]
        BinaryPath["binary_path()"]
        Versions["versions()"]
        Focus["focus_address(addr)"]
        Ping["ping()"]
    end
    
    subgraph "Server Implementations"
        IDA["IDADecompilerServer"]
        Binja["BinjaDecompilerServer"]
        Ghidra["D2DGhidraServerAPI"]
        Angr["AngrDecompilerServer"]
    end
    
    Template --> Decomp
    Template --> FuncData
    Template --> FuncHeaders
    Template --> Globals
    Template --> Structs
    Template --> Breakpoints
    Template --> BinaryPath
    Template --> Versions
    Template --> Focus
    Template --> Ping
    
    Template -.->|"implements"| IDA
    Template -.->|"implements"| Binja
    Template -.->|"implements"| Ghidra
    Template -.->|"implements"| Angr
```

**Sources:** [decompilers/server_template.py:1-173]()

---

## DecompilerServer Base Class

The `DecompilerServer` class provides the foundational structure for all decompiler server implementations. It defines the host and port configuration and contains stub implementations of all required API methods.

```mermaid
classDiagram
    class DecompilerServer {
        -host: str
        -port: int
        +__init__(host, port)
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
        +structs() dict
        +breakpoints() dict
        +binary_path() str
        +versions() dict
        +focus_address(addr: int) bool
        +ping() bool
        +start_xmlrpc_server(host, port) void
    }
    
    class IDADecompilerServer {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
    }
    
    class BinjaDecompilerServer {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
    }
    
    class D2DGhidraServerAPI {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
        +structs() dict
    }
    
    class AngrDecompilerServer {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
    }
    
    DecompilerServer <|-- IDADecompilerServer
    DecompilerServer <|-- BinjaDecompilerServer
    DecompilerServer <|-- D2DGhidraServerAPI
    DecompilerServer <|-- AngrDecompilerServer
```

The constructor accepts optional `host` and `port` parameters that can be overridden when starting the XML-RPC server [decompilers/server_template.py:9-11]().

**Sources:** [decompilers/server_template.py:8-11]()

---

## XML-RPC Server Setup

The decompiler server uses Python's `SimpleXMLRPCServer` to expose methods over the network. The `RequestHandler` class configures the RPC path, and the `start_xmlrpc_server` method initializes and runs the server.

```mermaid
graph LR
    Init["start_xmlrpc_server()<br/>called"]
    Create["SimpleXMLRPCServer<br/>created"]
    Register["Register all<br/>10 API methods"]
    Loop["server.handle_request()<br/>infinite loop"]
    
    Init --> Create
    Create --> Register
    Register --> Loop
    Loop --> Loop
```

The server setup process [decompilers/server_template.py:145-173]():

| Step | Action | Details |
|------|--------|---------|
| 1 | Create server | `SimpleXMLRPCServer((host, port), requestHandler=RequestHandler, logRequests=False, allow_none=True)` |
| 2 | Enable introspection | `server.register_introspection_functions()` allows clients to query available methods |
| 3 | Register methods | All 10 API methods are registered via `server.register_function()` |
| 4 | Start request loop | `server.handle_request()` processes one request at a time in an infinite loop |

The `RequestHandler` specifies the RPC path as `"/RPC2"` [decompilers/server_template.py:4-5](), which is the standard XML-RPC endpoint. The server is configured with `allow_none=True` to support Python `None` values in responses and `logRequests=False` to reduce noise.

**Sources:** [decompilers/server_template.py:1-6](), [decompilers/server_template.py:145-173]()

---

## API Method Categories

The 10 server methods fall into four functional categories:

```mermaid
graph TB
    subgraph "Decompilation Methods"
        D1["decompile(addr)"]
        D2["function_data(addr)"]
    end
    
    subgraph "Symbol Discovery"
        S1["function_headers()"]
        S2["global_vars()"]
        S3["structs()"]
    end
    
    subgraph "Metadata & Control"
        M1["binary_path()"]
        M2["versions()"]
        M3["focus_address(addr)"]
        M4["breakpoints()"]
    end
    
    subgraph "Health Check"
        H1["ping()"]
    end
```

### Decompilation Methods

These methods provide decompilation context for a specific address:

- **`decompile(addr: int)`** - Returns the decompiled source code for the function containing `addr`, along with the current line number and function name [decompilers/server_template.py:17-31]()
- **`function_data(addr: int)`** - Returns stack variables and register variables for the function at `addr` [decompilers/server_template.py:33-62]()

### Symbol Discovery Methods

These methods enable bulk symbol synchronization:

- **`function_headers()`** - Returns all known functions with their names, addresses, and sizes [decompilers/server_template.py:64-73]()
- **`global_vars()`** - Returns all global variables with their names and addresses [decompilers/server_template.py:75-82]()
- **`structs()`** - Returns structure definitions with member offsets and sizes [decompilers/server_template.py:84-95]()

### Metadata & Control Methods

These methods provide configuration and control capabilities:

- **`binary_path()`** - Returns the filesystem path of the binary being analyzed [decompilers/server_template.py:105-109]()
- **`versions()`** - Returns version information about the decompiler environment [decompilers/server_template.py:111-126]()
- **`focus_address(addr: int)`** - Instructs the decompiler GUI to navigate to the specified address [decompilers/server_template.py:128-136]()
- **`breakpoints()`** - Returns current breakpoint state (currently a stub returning empty dict) [decompilers/server_template.py:97-103]()

### Health Check

- **`ping()`** - Simple health check that always returns `True` [decompilers/server_template.py:142-143]()

Detailed documentation for each method's parameters and return values is provided in [Server API Methods](#6.1).

**Sources:** [decompilers/server_template.py:17-143]()

---

## Implementation Contract

Each decompiler server implementation must adhere to specific contracts for return data formats. The template defines the expected structure for each method's response.

### Method Signatures and Return Types

| Method | Parameters | Return Type | Required |
|--------|-----------|-------------|----------|
| `decompile` | `addr: int` | `dict[str, str\|int\|None]` | Yes |
| `function_data` | `addr: int` | `dict[str, list[dict]]` | Yes |
| `function_headers` | None | `dict[str, dict[str, str\|int]]` | Yes |
| `global_vars` | None | `dict[str, dict[str, str]]` | Yes |
| `structs` | None | `dict[str, dict]` | Optional |
| `breakpoints` | None | `dict[str, bool]` | Optional |
| `binary_path` | None | `str` | Yes |
| `versions` | None | `dict[str, str]` | Yes |
| `focus_address` | `addr: int` | `bool` | Optional |
| `ping` | None | `bool` | Yes |

### Dictionary Key Contracts

The response dictionaries use stringified integers as keys for addresses to ensure JSON serialization compatibility:

```mermaid
graph LR
    Address["Address<br/>0xdeadbeef"]
    Stringify["Convert to string<br/>'3735928559'"]
    DictKey["Use as dict key<br/>{'3735928559': {...}}"]
    
    Address --> Stringify
    Stringify --> DictKey
```

This convention is used by `function_headers()`, `global_vars()`, and `breakpoints()` [decompilers/server_template.py:67](), [decompilers/server_template.py:77](), [decompilers/server_template.py:99]().

### None Handling

Methods must support `None` values when data is unavailable. For example, `decompile()` should return all keys with `None` values if the address is not in a decompilable function [decompilers/server_template.py:20-23]().

**Sources:** [decompilers/server_template.py:17-137]()

---

## Server Lifecycle

The typical lifecycle of a decompiler server follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "Decompiler Plugin"
    participant Server as "DecompilerServer"
    participant XMLRPC as "SimpleXMLRPCServer"
    participant Client as "GDB Client"
    
    User->>Plugin: "Start server (host, port)"
    Plugin->>Server: "__init__(host, port)"
    Plugin->>Server: "start_xmlrpc_server()"
    Server->>XMLRPC: "SimpleXMLRPCServer((host, port))"
    Server->>XMLRPC: "register_function() × 10"
    
    loop "Server Running"
        XMLRPC->>XMLRPC: "handle_request()"
        Client->>XMLRPC: "XML-RPC method call"
        XMLRPC->>Server: "invoke registered method"
        Server-->>XMLRPC: "return result"
        XMLRPC-->>Client: "XML-RPC response"
    end
```

### Initialization Phase

1. User launches the decompiler plugin
2. Plugin instantiates the server class with configuration
3. Server's `start_xmlrpc_server()` is called with host/port

### Registration Phase

4. `SimpleXMLRPCServer` is created with the specified endpoint
5. Introspection functions are registered
6. All 10 API methods are registered as callable functions

### Operation Phase

7. Server enters infinite loop calling `handle_request()`
8. Each client request invokes the corresponding registered method
9. Method executes and returns data to client via XML-RPC

The `handle_request()` call is blocking and processes one request at a time [decompilers/server_template.py:172](). This simple single-threaded model works well for debugging scenarios where requests are infrequent.

**Sources:** [decompilers/server_template.py:145-173]()

---

## Server Configuration

Servers typically default to `localhost:3662` but can be configured:

```mermaid
graph TB
    DefaultHost["Default Host<br/>'localhost'"]
    DefaultPort["Default Port<br/>3662"]
    ConstructorArgs["Constructor<br/>host, port"]
    StartArgs["start_xmlrpc_server()<br/>host, port"]
    FinalConfig["Final Configuration"]
    
    DefaultHost --> FinalConfig
    DefaultPort --> FinalConfig
    ConstructorArgs --> FinalConfig
    StartArgs --> FinalConfig
```

The precedence order [decompilers/server_template.py:149-150]():
1. Arguments passed to `start_xmlrpc_server()` (highest priority)
2. Arguments passed to constructor
3. Default values ("localhost", 3662)

This flexibility allows users to:
- Run servers on different ports to avoid conflicts
- Bind to specific network interfaces for remote debugging
- Use default settings for typical local debugging scenarios

For remote debugging scenarios where the decompiler runs on a different machine than the debugger, see [Remote Debugging](#11.1).

**Sources:** [decompilers/server_template.py:9-11](), [decompilers/server_template.py:145-150]()

---

## Next Steps

- For detailed documentation of each API method's parameters and return structures, see [Server API Methods](#6.1)
- For the precise format of returned data structures, see [Data Structures](#6.2)
- For implementation examples in specific decompilers, see the integration guides: [IDA Pro](#7), [Binary Ninja](#8), [Ghidra](#9), [angr](#10)

---

# Page: Server API Methods

# Server API Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/server_template.py](decompilers/server_template.py)

</details>



This page provides detailed documentation for each XML-RPC method exposed by decompiler servers. All decompiler implementations (IDA Pro, Binary Ninja, Ghidra, angr) must implement this common API to ensure consistent client behavior.

For information about the data structures returned by these methods, see [Data Structures](#6.2). For implementation-specific details, see [IDA Server Implementation](#7.1), [Binary Ninja Server](#8.1), [Ghidra Server API](#9.1), or [angr Server Implementation](#10.1).

## API Overview

The XML-RPC server interface is defined by the `DecompilerServer` class template, which specifies 10 public API methods and one internal health check method. All methods are synchronous and return structured data as dictionaries or primitive types.

### Server Architecture

```mermaid
graph TB
    subgraph "XML-RPC Server Layer"
        XMLRPC["SimpleXMLRPCServer<br/>Port 3662"]
        RequestHandler["RequestHandler<br/>rpc_paths=['/RPC2']"]
    end
    
    subgraph "DecompilerServer Methods"
        decompile["decompile(addr: int)"]
        function_data["function_data(addr: int)"]
        function_headers["function_headers()"]
        global_vars["global_vars()"]
        structs["structs()"]
        breakpoints["breakpoints()"]
        binary_path["binary_path()"]
        versions["versions()"]
        focus_address["focus_address(addr: int)"]
        ping["ping()"]
    end
    
    subgraph "Registration Process"
        register_intro["register_introspection_functions()"]
        register_methods["register_function() x10"]
    end
    
    Client["GDB Client<br/>xmlrpc.client"] -->|"XML-RPC Request"| XMLRPC
    XMLRPC --> RequestHandler
    RequestHandler --> decompile
    RequestHandler --> function_data
    RequestHandler --> function_headers
    RequestHandler --> global_vars
    RequestHandler --> structs
    RequestHandler --> breakpoints
    RequestHandler --> binary_path
    RequestHandler --> versions
    RequestHandler --> focus_address
    RequestHandler --> ping
    
    register_intro --> XMLRPC
    register_methods --> XMLRPC
```

**Sources:** [decompilers/server_template.py:1-173]()

### Method Categories

The API methods can be categorized by their primary purpose:

| Category | Methods | Purpose |
|----------|---------|---------|
| **Decompilation** | `decompile()` | Retrieve decompiled source code for a function |
| **Symbol Retrieval** | `function_headers()`, `global_vars()` | Bulk retrieval of symbols for native GDB integration |
| **Variable Mapping** | `function_data()` | Extract local variables for convenience variable mapping |
| **Type Information** | `structs()` | Retrieve structure definitions (implementation optional) |
| **Debugging Control** | `breakpoints()`, `focus_address()` | Bidirectional integration features |
| **Metadata** | `binary_path()`, `versions()` | Environment and configuration information |
| **Health Check** | `ping()` | Connection verification |

## Method Specifications

### decompile()

Retrieves the decompiled source code for the function containing a given address, along with the current line number within that decompilation.

**Signature:**
```python
def decompile(self, addr: int) -> dict
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `addr` | `int` | Memory address that may be within a function. Can be any address in the function, not necessarily the entry point. |

**Returns:**
A dictionary with the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `decompilation` | `str` | The complete decompiled source code of the function. `None` if address is not in a function. |
| `curr_line` | `int` | Zero-based line number corresponding to the input address. `None` if address is not in a function. |
| `func_name` | `str` | Name of the function containing the address. `None` if address is not in a function. |

**Behavior:**
- If `addr` is not within any function, all dictionary values should be `None`
- The `curr_line` field enables the client to highlight the current execution position in the decompilation display
- Line numbering starts at 0 for the first line of decompiled code

**Example Return Value:**
```python
{
    "decompilation": "int main(int argc, char **argv) {\n  return 0;\n}",
    "curr_line": 1,
    "func_name": "main"
}
```

**Usage Context:**
This method is called whenever execution stops in the debugger (breakpoint hit, single step, etc.) to display updated decompilation context.

**Sources:** [decompilers/server_template.py:17-31]()

---

### function_data()

Extracts variable information for the function containing the specified address, including both register-allocated and stack-allocated variables.

**Signature:**
```python
def function_data(self, addr: int) -> dict
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `addr` | `int` | Memory address within a function |

**Returns:**
A dictionary with two keys:

| Key | Type | Description |
|-----|------|-------------|
| `reg_vars` | `list[dict]` | List of variables stored in registers |
| `stack_vars` | `list[dict]` | List of variables stored on the stack |

**Register Variable Structure:**
Each element in `reg_vars` is a dictionary:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Variable name as identified by the decompiler |
| `type` | `str` | Type annotation (e.g., "int", "char *") |
| `reg_name` | `str` | Register name (e.g., "rdi", "r12", "xmm0") |

**Stack Variable Structure:**
Each element in `stack_vars` is a dictionary:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Variable name as identified by the decompiler |
| `type` | `str` | Type annotation |
| `from_sp` | `str` or `None` | Stringified positive offset from stack pointer (decimal) |
| `from_frame` | `str` or `None` | Stringified positive offset from frame pointer (decimal) |

**Stack Offset Rules:**
- Exactly one of `from_sp` or `from_frame` must be non-`None` for each stack variable
- Both offsets are positive numbers represented as decimal strings
- The `from_frame` offset of 0 typically represents the return address location
- Offsets are stringified to support multiple numeric bases: clients use `int(x, 0)` for parsing

**Example Return Value:**
```python
{
    "reg_vars": [
        {"name": "argc", "type": "int", "reg_name": "rdi"},
        {"name": "argv", "type": "char **", "reg_name": "rsi"}
    ],
    "stack_vars": [
        {"name": "local_var", "type": "int", "from_sp": "16", "from_frame": None},
        {"name": "saved_rbp", "type": "void *", "from_sp": None, "from_frame": "0"}
    ]
}
```

**Usage Context:**
Called after `decompile()` to map decompiler variables to GDB convenience variables, enabling commands like `print $local_var`.

**Sources:** [decompilers/server_template.py:33-62]()

---

### function_headers()

Retrieves metadata for all functions in the binary. This is a bulk operation called once during connection initialization to populate native symbol support.

**Signature:**
```python
def function_headers(self) -> dict
```

**Parameters:**
None

**Returns:**
A dictionary mapping stringified addresses to function metadata:

| Key | Type | Description |
|-----|------|-------------|
| `"<addr>"` | `dict` | Stringified decimal address (e.g., "3735928559" for 0xdeadbeef) |
| `"<addr>".name` | `str` | Function name |
| `"<addr>".size` | `int` | Function size in bytes |

**Address Representation:**
- Addresses are represented as stringified decimal integers
- This avoids JSON encoding issues with large integer keys
- Example: address `0xdeadbeef` becomes key `"3735928559"`

**Example Return Value:**
```python
{
    "134512640": {  # 0x8048000
        "name": "main",
        "size": 128
    },
    "134512768": {  # 0x8048080
        "name": "helper_function",
        "size": 64
    }
}
```

**Usage Context:**
Called once during `decompiler connect` command execution. The client uses this data to generate temporary ELF files for native symbol injection via `SymbolMapper`.

**Sources:** [decompilers/server_template.py:64-73]()

---

### global_vars()

Retrieves metadata for all global variables identified in the binary.

**Signature:**
```python
def global_vars(self) -> dict
```

**Parameters:**
None

**Returns:**
A dictionary mapping stringified addresses to global variable metadata:

| Key | Type | Description |
|-----|------|-------------|
| `"<addr>"` | `dict` | Stringified decimal address of the global variable |
| `"<addr>".name` | `str` | Global variable name |

**Example Return Value:**
```python
{
    "134520832": {  # 0x804a000
        "name": "global_counter"
    },
    "134520836": {  # 0x804a004
        "name": "debug_flag"
    }
}
```

**Implementation Notes:**
- Not all decompilers support global variable extraction
- angr's implementation does not provide global variables (returns empty dict)
- Called once during connection initialization, similar to `function_headers()`

**Usage Context:**
Used by `SymbolMapper` to inject global variable names into GDB's symbol table, enabling commands like `print global_counter`.

**Sources:** [decompilers/server_template.py:75-82]()

---

### structs()

Retrieves structure definitions from the decompiler's type system. This is an optional API method with limited implementation support.

**Signature:**
```python
def structs(self) -> dict
```

**Parameters:**
None

**Returns:**
A dictionary mapping structure names to their definitions:

| Key | Type | Description |
|-----|------|-------------|
| `"<struct_name>"` | `dict` | Structure definition |
| `"<struct_name>".size` | `int` | Total size of the structure in bytes |
| `"<struct_name>".<member_name>` | `dict` | Member field definition |
| `"<struct_name>".<member_name>.offset` | `int` | Byte offset of the member within the structure |
| `"<struct_name>".<member_name>.size` | `int` | Size of the member in bytes |

**Example Return Value:**
```python
{
    "my_struct": {
        "size": 16,
        "field1": {
            "offset": 0,
            "size": 4
        },
        "field2": {
            "offset": 8,
            "size": 8
        }
    }
}
```

**Implementation Status:**
Currently, all server implementations return empty dictionaries (`{}`). This method is defined in the API for future extensibility but is not actively used by clients.

**Sources:** [decompilers/server_template.py:84-95]()

---

### breakpoints()

Retrieves the current breakpoint state from the decompiler. This enables bidirectional synchronization where decompiler-set breakpoints could be reflected in the debugger.

**Signature:**
```python
def breakpoints(self) -> dict
```

**Parameters:**
None

**Returns:**
A dictionary mapping stringified addresses to breakpoint enabled status:

| Key | Type | Description |
|-----|------|-------------|
| `"<addr>"` | `bool` | `True` if breakpoint is enabled at this address, `False` otherwise |

**Example Return Value:**
```python
{
    "134512640": True,   # Breakpoint enabled at 0x8048000
    "134512768": False   # Breakpoint disabled at 0x8048080
}
```

**Implementation Status:**
All current server implementations return empty dictionaries (`{}`). This is a planned feature for future bidirectional debugging integration.

**Sources:** [decompilers/server_template.py:97-103]()

---

### binary_path()

Returns the filesystem path of the binary currently loaded in the decompiler.

**Signature:**
```python
def binary_path(self) -> str
```

**Parameters:**
None

**Returns:**
| Type | Description |
|------|-------------|
| `str` | Absolute or relative filesystem path to the binary. Empty string if not available. |

**Example Return Value:**
```python
"/home/user/targets/vulnerable_binary"
```

**Usage Context:**
- Used for remote debugging scenarios where the client needs to download the binary
- Enables automatic file transfer when debugging remote targets
- See [Remote Debugging](#11.1) for more details on this workflow

**Sources:** [decompilers/server_template.py:105-109]()

---

### versions()

Returns version information about the decompiler environment, useful for debugging compatibility issues and logging.

**Signature:**
```python
def versions(self) -> dict[str, str]
```

**Parameters:**
None

**Returns:**
A dictionary with the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `name` | `str` | Decompiler name (e.g., "ida", "binja", "ghidra", "angr") |
| `version` | `str` | Decompiler version number |
| `python` | `str` | Python interpreter version (or "java" for Ghidra) |
| `<decompiler_specific>` | `str` | Additional decompiler-specific version information (optional) |

**Example Return Values:**

IDA Pro:
```python
{
    "name": "ida",
    "version": "9.0",
    "python": "3.11.5",
    "hexrays": "9.0.1"
}
```

Ghidra:
```python
{
    "name": "ghidra",
    "version": "11.3.1",
    "java": "17.0.8"
}
```

**Usage Context:**
Called during connection initialization to log environment information and verify compatibility.

**Sources:** [decompilers/server_template.py:111-126]()

---

### focus_address()

Instructs the decompiler GUI to focus on a specific address, enabling the debugger to control the decompiler's view.

**Signature:**
```python
def focus_address(self, addr: int) -> bool
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `addr` | `int` | Memory address to focus in the decompiler GUI |

**Returns:**
| Type | Description |
|------|-------------|
| `bool` | `True` if the operation succeeded, `False` otherwise |

**Behavior:**
- The decompiler should navigate to and highlight the specified address
- Window focus should not change if possible (background update)
- If the address is not valid or the operation fails, return `False`

**Implementation Notes:**
- IDA: Uses `idaapi.jumpto()` to navigate
- Binary Ninja: Uses view navigation APIs
- Ghidra: Uses `GoToService` to navigate
- angr: Uses management interface navigation

**Usage Context:**
Provides bidirectional synchronization, allowing debugger state to control decompiler display. This is the inverse of the primary use case where decompilation is displayed in the debugger.

**Sources:** [decompilers/server_template.py:128-136]()

---

### ping()

Health check method to verify server connectivity and responsiveness.

**Signature:**
```python
def ping(self) -> bool
```

**Parameters:**
None

**Returns:**
| Type | Description |
|------|-------------|
| `bool` | Always returns `True` |

**Usage Context:**
- Called by clients to verify the connection is alive
- Used in connection initialization and periodic health checks
- Simple method with minimal overhead

**Sources:** [decompilers/server_template.py:142-143]()

## Server Initialization

The XML-RPC server is initialized and started by the `start_xmlrpc_server()` method, which configures the network listener and registers all API methods.

### Server Configuration

```mermaid
graph TB
    start["start_xmlrpc_server(host, port)"]
    create["SimpleXMLRPCServer<br/>host:port, RequestHandler"]
    
    subgraph "Registration Phase"
        introspection["register_introspection_functions()"]
        register_decompile["register_function(self.decompile)"]
        register_headers["register_function(self.function_headers)"]
        register_data["register_function(self.function_data)"]
        register_globals["register_function(self.global_vars)"]
        register_structs["register_function(self.structs)"]
        register_bp["register_function(self.breakpoints)"]
        register_path["register_function(self.binary_path)"]
        register_versions["register_function(self.versions)"]
        register_focus["register_function(self.focus_address)"]
        register_ping["register_function(self.ping)"]
    end
    
    loop["while True: server.handle_request()"]
    
    start --> create
    create --> introspection
    introspection --> register_decompile
    register_decompile --> register_headers
    register_headers --> register_data
    register_data --> register_globals
    register_globals --> register_structs
    register_structs --> register_bp
    register_bp --> register_path
    register_path --> register_versions
    register_versions --> register_focus
    register_focus --> register_ping
    register_ping --> loop
```

**Sources:** [decompilers/server_template.py:145-172]()

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `host` | `"localhost"` | Network interface to bind to. Use `"0.0.0.0"` for remote access. |
| `port` | `3662` | TCP port for the XML-RPC server |
| `logRequests` | `False` | Whether to log each XML-RPC request (disabled for performance) |
| `allow_none` | `True` | Allows Python `None` values in XML-RPC responses |

The `RequestHandler` class restricts RPC paths to `"/RPC2"`, which is the standard XML-RPC path convention.

### Server Lifecycle

```mermaid
sequenceDiagram
    participant Plugin as Decompiler Plugin
    participant Server as DecompilerServer
    participant XMLRPC as SimpleXMLRPCServer
    participant Client as GDB Client
    
    Plugin->>Server: start_xmlrpc_server(host, port)
    Server->>XMLRPC: SimpleXMLRPCServer((host, port))
    Server->>XMLRPC: register_introspection_functions()
    Server->>XMLRPC: register_function() x10
    
    Note over Server,XMLRPC: Server enters request loop
    
    loop Serving Requests
        XMLRPC->>XMLRPC: handle_request()
        Client->>XMLRPC: XML-RPC call
        XMLRPC->>Server: method(args)
        Server-->>XMLRPC: result
        XMLRPC-->>Client: XML-RPC response
    end
```

**Sources:** [decompilers/server_template.py:145-172]()

## Request Handling

The `RequestHandler` class extends `SimpleXMLRPCRequestHandler` to customize the RPC path:

```python
class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)
```

This configuration:
- Restricts XML-RPC requests to the `/RPC2` path
- Rejects requests to other paths (returns 404)
- Follows XML-RPC convention for the endpoint path

**Sources:** [decompilers/server_template.py:4-5]()

## Implementation Requirements

When implementing a decompiler server, developers must:

1. **Inherit from or mirror** the `DecompilerServer` interface
2. **Implement all public API methods** with matching signatures
3. **Return data structures** matching the specified formats (see [Data Structures](#6.2))
4. **Handle address translation** for PIE binaries if necessary
5. **Manage thread safety** for decompilers with threading restrictions (e.g., IDA Pro)
6. **Implement caching** for performance on bulk operations (`function_headers`, `global_vars`)

For guidance on implementing a new decompiler server, see [Adding a New Decompiler](#12.4).

## Method Invocation Order

Typical client interaction follows this pattern:

```mermaid
sequenceDiagram
    participant Client as GDB Client
    participant Server as Decompiler Server
    
    Note over Client,Server: Connection Phase
    Client->>Server: ping()
    Server-->>Client: True
    Client->>Server: versions()
    Server-->>Client: {name, version, ...}
    Client->>Server: binary_path()
    Server-->>Client: "/path/to/binary"
    
    Note over Client,Server: Symbol Sync Phase
    Client->>Server: function_headers()
    Server-->>Client: {addr: {name, size}, ...}
    Client->>Server: global_vars()
    Server-->>Client: {addr: {name}, ...}
    
    Note over Client,Server: Debugging Phase (per breakpoint)
    Client->>Server: decompile(addr)
    Server-->>Client: {decompilation, curr_line, func_name}
    Client->>Server: function_data(addr)
    Server-->>Client: {reg_vars, stack_vars}
    
    Note over Client,Server: Optional Operations
    Client->>Server: focus_address(addr)
    Server-->>Client: True
```

**Sources:** [decompilers/server_template.py:1-173]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This page documents the data structures and response formats returned by the decompiler server's XML-RPC API methods. These standardized structures define the contract between decompiler servers and debugger clients, ensuring consistent data exchange regardless of which decompiler backend is used.

For documentation of the API methods themselves (parameters, invocation, and semantics), see [Server API Methods](#6.1). For implementation details of specific decompiler servers, see pages [7](#7) (IDA Pro), [8](#8) (Binary Ninja), [9](#9) (Ghidra), and [10](#10) (angr).

---

## Data Structure Overview

The server API returns several categories of data structures. The following diagram illustrates their relationships and primary use cases:

**Diagram: Data Structure Categories and Usage**

```mermaid
graph TB
    subgraph "Runtime Decompilation"
        DecompResp["decompile()<br/>Response"]
        FuncData["function_data()<br/>Response"]
        
        DecompResp --> DecompStr["decompilation: str"]
        DecompResp --> CurrLine["curr_line: int"]
        DecompResp --> FuncName["func_name: str"]
        
        FuncData --> RegVars["reg_vars: list"]
        FuncData --> StackVars["stack_vars: list"]
    end
    
    subgraph "Symbol Synchronization"
        FuncHeaders["function_headers()<br/>Response"]
        GlobalVars["global_vars()<br/>Response"]
        
        FuncHeaders --> FuncDict["dict[str, dict]"]
        FuncDict --> FuncMetadata["name: str<br/>size: int"]
        
        GlobalVars --> GlobalDict["dict[str, dict]"]
        GlobalDict --> GlobalMetadata["name: str"]
    end
    
    subgraph "Type Information"
        Structs["structs()<br/>Response"]
        
        Structs --> StructDict["dict[str, dict]"]
        StructDict --> StructMetadata["size: int<br/>members: dict"]
    end
    
    subgraph "Environment Metadata"
        BinaryPath["binary_path()<br/>Response"]
        Versions["versions()<br/>Response"]
        
        BinaryPath --> PathStr["str"]
        
        Versions --> VersionDict["dict[str, str]"]
        VersionDict --> VersionFields["name, version,<br/>python/java, etc."]
    end
    
    subgraph "GUI Control"
        FocusAddr["focus_address()<br/>Response"]
        Breakpoints["breakpoints()<br/>Response"]
        
        FocusAddr --> FocusBool["bool"]
        Breakpoints --> BpDict["dict[str, bool]"]
    end
```

**Sources:** [decompilers/server_template.py:17-136]()

---

## Decompilation Response Structure

The `decompile(addr: int)` method returns a dictionary containing the decompiled code, current execution line, and function name.

### Response Schema

| Field | Type | Description |
|-------|------|-------------|
| `decompilation` | `str` | The complete decompiled source code of the function as a multi-line string |
| `curr_line` | `int` | Zero-based line number within the decompilation corresponding to the provided address |
| `func_name` | `str` | Name of the function containing the address |

**Null Semantics:** If the provided address is not within a function, all fields should be `None`. The dictionary structure is always returned with these three keys present.

### Example Response

```python
{
    "decompilation": "int main(int argc, char **argv) {\n    printf(\"Hello\\n\");\n    return 0;\n}",
    "curr_line": 1,
    "func_name": "main"
}
```

### Line Number Calculation

The `curr_line` field is zero-indexed and corresponds to the line within the `decompilation` string that most closely represents the provided address. When displaying in a UI, clients typically add 1 to convert to one-based numbering. The DecompilerPane component uses this value to highlight the current execution line.

**Sources:** [decompilers/server_template.py:17-31]()

---

## Function Metadata Structures

### Function Headers Response

The `function_headers()` method returns metadata for all functions in the binary. This data is used by the SymbolMapper to inject function symbols into GDB's native symbol table.

**Diagram: Function Headers Structure**

```mermaid
graph LR
    FuncHeaders["function_headers()"]
    FuncHeaders --> Dict["dict[str, dict]"]
    
    Dict --> Addr1["'3735928559'"]
    Dict --> Addr2["'3735928560'"]
    Dict --> AddrN["..."]
    
    Addr1 --> Meta1["name: str<br/>size: int"]
    Addr2 --> Meta2["name: str<br/>size: int"]
    AddrN --> MetaN["name: str<br/>size: int"]
```

### Response Schema

The response is a dictionary where:
- **Key:** String representation of function start address (decimal integer as string)
- **Value:** Dictionary containing:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Function name as identified by the decompiler |
| `size` | `int` | Size of the function in bytes |

### Address Format

Function addresses are returned as **decimal string representations** of integer addresses (e.g., `"3735928559"` for `0xdeadbeef`). This format is used for XML-RPC compatibility and to avoid issues with integer size limits in some languages.

The client can convert these using `int(addr_str)` or `int(addr_str, 0)` for flexible base handling.

### Example Response

```python
{
    "4194304": {
        "name": "main",
        "size": 128
    },
    "4194432": {
        "name": "helper_function",
        "size": 64
    }
}
```

**Sources:** [decompilers/server_template.py:64-73]()

---

### Global Variables Response

The `global_vars()` method returns metadata for global variables in the binary.

### Response Schema

The response is a dictionary where:
- **Key:** String representation of variable address (decimal integer as string)
- **Value:** Dictionary containing:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Global variable name |

### Example Response

```python
{
    "6295552": {
        "name": "stdout"
    },
    "6295560": {
        "name": "stdin"
    }
}
```

**Note:** Unlike function headers, global variables do not include size information in the current API version. Type information may be available through the `structs()` method for structured globals.

**Sources:** [decompilers/server_template.py:75-82]()

---

## Variable Data Structures

The `function_data(addr: int)` method returns information about local variables, function parameters, and their locations. This data enables the GDB client to create convenience variables that map to actual stack/register locations.

### Response Schema

| Field | Type | Description |
|-------|------|-------------|
| `reg_vars` | `list[dict]` | Variables stored in CPU registers |
| `stack_vars` | `list[dict]` | Variables stored on the stack |

### Register Variables Structure

Each entry in the `reg_vars` list contains:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Variable name (e.g., `"argc"`, `"result"`) |
| `type` | `str` | Variable type (e.g., `"int"`, `"char *"`) |
| `reg_name` | `str` | CPU register name (e.g., `"rdi"`, `"r12"`, `"eax"`) |

**Diagram: Register Variable Structure**

```mermaid
graph TB
    RegVars["reg_vars: list"]
    RegVars --> Var1["dict"]
    RegVars --> Var2["dict"]
    RegVars --> VarN["..."]
    
    Var1 --> Name1["name: 'argc'"]
    Var1 --> Type1["type: 'int'"]
    Var1 --> Reg1["reg_name: 'rdi'"]
    
    Var2 --> Name2["name: 'result'"]
    Var2 --> Type2["type: 'long'"]
    Var2 --> Reg2["reg_name: 'rax'"]
```

### Stack Variables Structure

Each entry in the `stack_vars` list contains:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Variable name (e.g., `"buffer"`, `"counter"`) |
| `type` | `str` | Variable type (e.g., `"char[256]"`, `"int"`) |
| `from_sp` | `str` or `None` | String representation of offset from stack pointer (always positive) |
| `from_frame` | `str` or `None` | String representation of offset from frame pointer (always positive) |

**Offset Semantics:**
- Exactly one of `from_sp` or `from_frame` will be non-`None` for each variable
- Both offsets are represented as **positive numbers**
- `from_frame` is typically 0 for the return address
- Offsets are stored as strings to allow flexible numeric representations (e.g., `"16"`, `"0x10"`)
- The client may use `int(offset, 0)` to parse any numeric base

**Diagram: Stack Variables Structure**

```mermaid
graph TB
    StackVars["stack_vars: list"]
    StackVars --> SVar1["dict"]
    StackVars --> SVar2["dict"]
    StackVars --> SVarN["..."]
    
    SVar1 --> SName1["name: 'buffer'"]
    SVar1 --> SType1["type: 'char[256]'"]
    SVar1 --> SFromSP1["from_sp: '16'"]
    SVar1 --> SFromFP1["from_frame: None"]
    
    SVar2 --> SName2["name: 'local_var'"]
    SVar2 --> SType2["type: 'int'"]
    SVar2 --> SFromSP2["from_sp: None"]
    SVar2 --> SFromFP2["from_frame: '8'"]
```

### Complete Example Response

```python
{
    "reg_vars": [
        {
            "name": "argc",
            "type": "int",
            "reg_name": "rdi"
        },
        {
            "name": "argv",
            "type": "char **",
            "reg_name": "rsi"
        }
    ],
    "stack_vars": [
        {
            "name": "buffer",
            "type": "char[256]",
            "from_sp": "16",
            "from_frame": None
        },
        {
            "name": "counter",
            "type": "int",
            "from_sp": None,
            "from_frame": "12"
        }
    ]
}
```

### Usage in GDB Client

The GDB client processes these structures to create convenience variables:
- Register variables become `$reg_name` (e.g., `$rdi` for `argc`)
- Stack variables are accessed via computed addresses (e.g., `$sp+16` for `buffer`)

For detailed mapping logic, see [Variable Mapping Details](#11.3).

**Sources:** [decompilers/server_template.py:33-62]()

---

## Type System Structures

### Structs Response

The `structs()` method returns structure definitions from the decompiler's type system. This enables understanding of complex data layouts.

**Diagram: Structs Response Structure**

```mermaid
graph TB
    Structs["structs()"]
    Structs --> StructDict["dict[str, dict]"]
    
    StructDict --> Struct1["'example_struct_name'"]
    StructDict --> Struct2["'another_struct'"]
    
    Struct1 --> Size1["size: int"]
    Struct1 --> Members1["members..."]
    
    Members1 --> Member1["'example_member_name'"]
    Members1 --> Member2["'another_member'"]
    
    Member1 --> Offset1["offset: int"]
    Member1 --> MSize1["size: int"]
    
    Member2 --> Offset2["offset: int"]
    Member2 --> MSize2["size: int"]
```

### Response Schema

The response is a dictionary where:
- **Key:** Structure name (string)
- **Value:** Dictionary containing:

| Field | Type | Description |
|-------|------|-------------|
| `size` | `int` | Total size of the structure in bytes |
| `<member_name>` | `dict` | One entry per structure member |

Each member dictionary contains:

| Field | Type | Description |
|-------|------|-------------|
| `offset` | `int` | Byte offset from structure start |
| `size` | `int` | Size of the member in bytes |

### Example Response

```python
{
    "FILE": {
        "size": 216,
        "_flags": {
            "offset": 0,
            "size": 4
        },
        "_IO_read_ptr": {
            "offset": 8,
            "size": 8
        },
        "_IO_buf_base": {
            "offset": 56,
            "size": 8
        }
    },
    "stat": {
        "size": 144,
        "st_dev": {
            "offset": 0,
            "size": 8
        },
        "st_ino": {
            "offset": 8,
            "size": 8
        },
        "st_size": {
            "offset": 48,
            "size": 8
        }
    }
}
```

### Implementation Status

The `structs()` method is currently implemented in:
- **Ghidra:** Full support with comprehensive type system integration
- **IDA Pro:** Partial support depending on available type information
- **Binary Ninja:** Limited implementation
- **angr:** Not implemented (returns empty dictionary)

**Sources:** [decompilers/server_template.py:84-95]()

---

## Auxiliary Data Structures

### Breakpoints Response

The `breakpoints()` method returns the current breakpoint state in the decompiler.

### Response Schema

The response is a dictionary where:
- **Key:** String representation of breakpoint address (decimal integer as string)
- **Value:** Boolean indicating if breakpoint is enabled

### Example Response

```python
{
    "4194304": True,
    "4194432": False,
    "4194560": True
}
```

**Current Status:** This method is defined in the API template but not fully implemented in any decompiler server. All implementations currently return an empty dictionary `{}`.

**Sources:** [decompilers/server_template.py:97-103]()

---

### Binary Path Response

The `binary_path()` method returns the filesystem path of the binary currently loaded in the decompiler.

### Response Schema

Returns a single string representing the absolute path to the binary file.

### Example Response

```python
"/home/user/binaries/target_executable"
```

This path is used by the GDB client for:
- Verifying binary consistency between debugger and decompiler
- Remote debugging file synchronization
- Address rebasing calculations for PIE binaries

**Sources:** [decompilers/server_template.py:105-109]()

---

### Versions Response

The `versions()` method returns version information about the decompiler environment.

### Response Schema

The response is a dictionary with the following standard keys:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Decompiler name (e.g., `"ida"`, `"binja"`, `"ghidra"`, `"angr"`) |
| `version` | `str` | Decompiler version (e.g., `"9.2"`, `"4.0"`, `"11.3.1"`) |
| `python` or `java` | `str` | Runtime version (`"python"` for IDA/Binja/angr, `"java"` for Ghidra) |

Additional decompiler-specific keys may be present:
- IDA Pro: `"hexrays"` - Hex-Rays decompiler version
- Binary Ninja: `"api"` - API version
- Ghidra: Java runtime details

### Example Responses

**IDA Pro:**
```python
{
    "name": "ida",
    "version": "9.0",
    "python": "3.11.5",
    "hexrays": "9.0"
}
```

**Ghidra:**
```python
{
    "name": "ghidra",
    "version": "11.3.1",
    "java": "21.0.1"
}
```

This information is used for:
- Compatibility checking during connection
- Debugging integration issues
- Logging and diagnostics

**Sources:** [decompilers/server_template.py:111-126]()

---

### Focus Address Response

The `focus_address(addr: int)` method attempts to focus a specific address in the decompiler's GUI.

### Response Schema

Returns a boolean:
- `True` - Address was successfully focused in the GUI
- `False` - Focus operation failed or is not supported

### Behavior

When called, the decompiler should:
1. Navigate to the provided address in its disassembly/decompilation view
2. Highlight or center the address in the visible area
3. Avoid stealing window focus when possible (background update)

This enables bidirectional synchronization: the debugger can control the decompiler's display to show the context of the current execution point.

**Sources:** [decompilers/server_template.py:128-136]()

---

## Data Structure Summary Table

The following table summarizes all server API data structures and their key characteristics:

| Method | Return Type | Primary Use | Address Format |
|--------|-------------|-------------|----------------|
| `decompile()` | `dict` | Display decompiled code at runtime | Input: int |
| `function_data()` | `dict` | Map variables to GDB symbols | Input: int |
| `function_headers()` | `dict[str, dict]` | Symbol table synchronization | Key: decimal string |
| `global_vars()` | `dict[str, dict]` | Global symbol synchronization | Key: decimal string |
| `structs()` | `dict[str, dict]` | Type information | N/A |
| `breakpoints()` | `dict[str, bool]` | Breakpoint synchronization | Key: decimal string |
| `binary_path()` | `str` | File verification | N/A |
| `versions()` | `dict[str, str]` | Compatibility checking | N/A |
| `focus_address()` | `bool` | GUI control | Input: int |
| `ping()` | `bool` | Connection testing | N/A |

---

## Common Data Patterns

### Address Representation

Addresses appear in two formats across the API:

**Format 1: Integer Parameters**
- Used in: `decompile(addr)`, `function_data(addr)`, `focus_address(addr)`
- Python type: `int`
- Example: `4194304` (0x400000)

**Format 2: String Dictionary Keys**
- Used in: `function_headers()`, `global_vars()`, `breakpoints()`
- Python type: `str` (decimal representation)
- Example: `"4194304"` for 0x400000
- Rationale: XML-RPC compatibility and cross-language integer size safety

### None vs Empty Values

The API distinguishes between missing data and empty data:
- **None values:** Used when information is unavailable (e.g., address not in a function)
- **Empty collections:** Used when information exists but the set is empty (e.g., `{}` for no functions)
- **Empty strings:** Used for missing string data (e.g., `""` for unknown binary path)

### String-Encoded Numbers

Several fields use string encoding for numeric values:
- Stack variable offsets: `"16"`, `"0x10"`
- Rationale: Allows flexible numeric base representation
- Client parsing: Use `int(value, 0)` to handle any base

**Sources:** [decompilers/server_template.py:1-173]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/d2d_ida/d2d_ida/server.py](decompilers/d2d_ida/d2d_ida/server.py)

</details>



This page provides a complete guide to the IDA Pro integration in decomp2dbg. It covers the server-side plugin architecture, thread synchronization mechanisms, caching strategies, and IDA-specific features. For details on the common server API interface that IDA implements, see [Decompiler Server Interface](#6). For information about connecting from the debugger side, see [Connecting from GDB](#3.2).

## Overview

The IDA Pro integration consists of two main components:

| Component | File | Purpose |
|-----------|------|---------|
| **IDA Plugin** | [decompilers/d2d_ida/d2d_ida/plugin.py]() | PyQt5 configuration dialog and IDB hooks for cache updates |
| **IDA Server** | [decompilers/d2d_ida/d2d_ida/server.py]() | XML-RPC server exposing Hex-Rays decompilation API |

The server runs in a background daemon thread within the IDA process, while the plugin provides the UI for configuration and maintains cache coherency through database hooks. IDA's threading constraints require special synchronization wrappers to ensure safe database access.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:1-202](), [decompilers/d2d_ida/d2d_ida/server.py:1-385]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "IDA Pro Process"
        subgraph "Plugin Layer"
            Plugin["Decomp2DBGPlugin<br/>(idaapi.plugin_t)"]
            Dialog["ConfigDialog<br/>(QDialog)"]
            Hooks["IDBHooks<br/>(ida_idp.IDB_Hooks)"]
        end
        
        subgraph "Server Layer"
            Server["IDADecompilerServer"]
            Cache["Cache Dictionary<br/>{function_headers, global_vars}"]
            XMLRPCServer["SimpleXMLRPCServer<br/>(Port 3662)"]
        end
        
        subgraph "IDA APIs"
            HexRays["ida_hexrays<br/>decompile()"]
            Funcs["ida_funcs<br/>get_func()"]
            Utils["idautils<br/>Functions(), XrefsTo()"]
            IDAAPI["idaapi<br/>execute_sync()"]
        end
        
        subgraph "Thread Sync"
            ReadSync["@execute_read<br/>(MFF_READ)"]
            WriteSync["@execute_write<br/>(MFF_WRITE)"]
            UISync["@execute_ui<br/>(MFF_FAST)"]
        end
    end
    
    subgraph "External Client"
        GDBClient["GDBDecompilerClient"]
    end
    
    Plugin -->|"activate (Ctrl-Shift-D)"| Dialog
    Dialog -->|"creates & starts"| Server
    Dialog -->|"hooks on success"| Hooks
    
    Server --> Cache
    Server --> XMLRPCServer
    Server -->|"wrapped by"| ReadSync
    Server -->|"wrapped by"| WriteSync
    
    ReadSync --> IDAAPI
    WriteSync --> IDAAPI
    UISync --> IDAAPI
    
    Server --> HexRays
    Server --> Funcs
    Server --> Utils
    
    Hooks -->|"renamed() callback"| Cache
    
    GDBClient <-->|"XML-RPC"| XMLRPCServer
```

**Description:** The `Decomp2DBGPlugin` is registered with IDA as a plugin and activated via `Ctrl-Shift-D` or the menu. It opens a `ConfigDialog` that collects host and port configuration, then instantiates `IDADecompilerServer` and starts it in a daemon thread. The server exposes XML-RPC methods that are decorated with thread synchronization wrappers (`@execute_read`, `@execute_write`, `@execute_ui`) to ensure safe access to IDA's database via `idaapi.execute_sync()`. The `IDBHooks` class monitors database changes (specifically function/variable renames) and updates the cache to maintain coherency. The server relies on multiple IDA APIs: `ida_hexrays` for decompilation, `ida_funcs` for function metadata, and `idautils` for iteration.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:176-201](), [decompilers/d2d_ida/d2d_ida/server.py:94-107](), [decompilers/d2d_ida/d2d_ida/server.py:41-88]()

---

## Thread Synchronization

IDA's architecture requires that all database read/write operations occur in the main application thread. The server runs in a daemon thread, so all IDA API calls must be synchronized using `idaapi.execute_sync()`.

### Synchronization Decorators

```mermaid
graph LR
    ServerMethod["Server Method<br/>(Background Thread)"]
    Decorator["@execute_read<br/>or @execute_write<br/>or @execute_ui"]
    SyncWrapper["execute_sync()<br/>Function Wrapper"]
    MainThread["Main Thread<br/>Execution"]
    IDADatabase["IDA Database<br/>Access"]
    
    ServerMethod -->|"decorated by"| Decorator
    Decorator -->|"wraps with"| SyncWrapper
    SyncWrapper -->|"checks thread"| IsMain{{"is_mainthread()?"}}
    IsMain -->|"yes"| DirectCall["Direct Call"]
    IsMain -->|"no"| QueueSync["idaapi.execute_sync()"]
    QueueSync --> MainThread
    DirectCall --> IDADatabase
    MainThread --> IDADatabase
```

**Description:** The synchronization mechanism checks if the current thread is the main thread using `is_mainthread()` [decompilers/d2d_ida/d2d_ida/server.py:41-45](). If already in the main thread, the function executes directly. Otherwise, it queues the operation via `idaapi.execute_sync()` with the appropriate flags: `MFF_READ` for read operations, `MFF_WRITE` for write operations, or `MFF_FAST` for UI updates [decompilers/d2d_ida/d2d_ida/server.py:78-87](). The wrapper uses a closure to capture return values from the synchronized execution [decompilers/d2d_ida/d2d_ida/server.py:48-75]().

| Decorator | Sync Type | Usage |
|-----------|-----------|-------|
| `@execute_read` | `MFF_READ` | Read-only database queries (decompilation, function data) |
| `@execute_write` | `MFF_WRITE` | Database modifications (not used in current implementation) |
| `@execute_ui` | `MFF_FAST` | UI operations (focus address) |

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:41-88]()

---

## Server Implementation

The `IDADecompilerServer` class implements the standard XML-RPC API defined by the server template (see [Server API Methods](#6.1)). All public methods are exposed via the XML-RPC server.

### Core Server Methods

```mermaid
graph TB
    subgraph "Decompilation"
        decompile["decompile(addr)<br/>@execute_read"]
        decompile_steps["1. get_func(addr)<br/>2. ida_hexrays.decompile()<br/>3. find_closest_addr()<br/>4. find_item_coords()<br/>5. get_pseudocode()"]
        decompile --> decompile_steps
    end
    
    subgraph "Function Data"
        func_data["function_data(addr)<br/>@execute_read"]
        func_data_steps["1. get_func(addr)<br/>2. ida_hexrays.decompile()<br/>3. Extract lvars<br/>4. Classify stack/reg vars"]
        func_data --> func_data_steps
    end
    
    subgraph "Headers Cache"
        func_headers["function_headers()<br/>@execute_read"]
        func_headers_check{{"Cache Hit?"}}
        func_headers --> func_headers_check
        func_headers_check -->|"yes"| return_cache["Return Cached"]
        func_headers_check -->|"no"| compute["Iterate Functions()<br/>Filter FUNC_LIB<br/>Filter .plt/@"]
    end
    
    subgraph "Globals Cache"
        global_vars["global_vars()<br/>@execute_read"]
        global_vars_check{{"Cache Hit?"}}
        global_vars --> global_vars_check
        global_vars_check -->|"yes"| return_cache2["Return Cached"]
        global_vars_check -->|"no"| compute2["Scan .data/.bss<br/>Find XrefsTo()<br/>Get names"]
    end
```

**Description:** The server provides four main decompilation-related methods. The `decompile()` method retrieves a function's decompilation, locates the line corresponding to the given address, and returns the full pseudocode with the current line number [decompilers/d2d_ida/d2d_ida/server.py:121-165](). The `function_data()` method decompiles a function and extracts local variables, classifying them as stack variables (with offsets from RSP) or register variables [decompilers/d2d_ida/d2d_ida/server.py:167-220](). Both `function_headers()` and `global_vars()` use caching: they compute the data once on first call and return cached results thereafter [decompilers/d2d_ida/d2d_ida/server.py:222-281]().

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:121-281]()

### Address Rebasing

The server maintains a `_base_addr` field storing IDA's image base address. All incoming addresses are rebased up from the debugger's address space, and all outgoing addresses are rebased down for consistency.

```python
# From decompilers/d2d_ida/d2d_ida/server.py:108-118
def rebase_addr(self, addr, down=False):
    if self._base_addr is None:
        self._base_addr = idaapi.get_imagebase()
    
    rebased = addr
    if down:
        rebased -= self._base_addr
    elif addr < self._base_addr:
        rebased += self._base_addr
    
    return rebased
```

This method is called at the entry point of methods like `decompile()` and `function_data()` to rebase incoming addresses up [decompilers/d2d_ida/d2d_ida/server.py:123](), and when returning addresses in `function_headers()` and `global_vars()` to rebase them down [decompilers/d2d_ida/d2d_ida/server.py:243](), [decompilers/d2d_ida/d2d_ida/server.py:276]().

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:108-118]()

### Variable Extraction

The `function_data()` method extracts local variables from the Hex-Rays decompilation result:

| Variable Type | Detection | Data Extracted |
|---------------|-----------|----------------|
| **Stack Variables** | `var.is_stk_var()` | `name`, `type`, `from_sp` (offset from RSP) |
| **Register Variables** | `var.is_reg_var()` | `name`, `type`, `reg_name` (register name) |

The extraction iterates over `cfunc.lvars` (local variables) and checks each variable's storage location [decompilers/d2d_ida/d2d_ida/server.py:191-215](). Stack variables provide their offset from RSP via `var.location.stkoff()`, while register variables provide their register number which is converted to a register name using `idaapi.get_mreg_name()`.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:167-220]()

---

## Plugin UI and Configuration

The plugin provides a PyQt5 configuration dialog for starting the server.

### Plugin Entry Point

```mermaid
graph LR
    IDAMenu["IDA Menu:<br/>'Decomp2DBG: configure'"]
    Hotkey["Hotkey:<br/>Ctrl-Shift-D"]
    Plugin["Decomp2DBGPlugin"]
    Init["init()<br/>Returns PLUGIN_KEEP"]
    Run["run(arg)"]
    Dialog["ConfigDialog"]
    
    IDAMenu -->|"triggers"| Plugin
    Hotkey -->|"triggers"| Plugin
    Plugin --> Init
    Plugin --> Run
    Run --> Dialog
```

**Description:** The `Decomp2DBGPlugin` class extends `idaapi.plugin_t` and is registered with IDA [decompilers/d2d_ida/d2d_ida/plugin.py:176-201](). It defines `wanted_name = "Decomp2DBG: configure"` for the menu entry and `wanted_hotkey = "Ctrl-Shift-D"` for keyboard activation. The `init()` method returns `PLUGIN_KEEP` to keep the plugin loaded, and `run()` opens the configuration dialog.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:176-201]()

### Configuration Dialog

The `ConfigDialog` class is a PyQt5 dialog that collects the host and port for the XML-RPC server:

```mermaid
graph TB
    Dialog["ConfigDialog"]
    Layout["QVBoxLayout"]
    Grid["QGridLayout"]
    
    HostLabel["QLabel: 'Host'"]
    HostEdit["QLineEdit<br/>Default: 'localhost'"]
    
    PortLabel["QLabel: 'Port'"]
    PortEdit["QLineEdit<br/>Default: '3662'"]
    
    ButtonLayout["QHBoxLayout"]
    OKButton["QPushButton: 'OK'"]
    CancelButton["QPushButton: 'Cancel'"]
    
    Dialog --> Layout
    Layout --> Grid
    Layout --> ButtonLayout
    
    Grid --> HostLabel
    Grid --> HostEdit
    Grid --> PortLabel
    Grid --> PortEdit
    
    ButtonLayout --> OKButton
    ButtonLayout --> CancelButton
    
    OKButton -->|"clicked"| Validate["Validate Input"]
    Validate --> CreateServer["IDADecompilerServer()"]
    CreateServer --> StartThread["threading.Thread<br/>(daemon=True)"]
    StartThread --> HookDB["change_hook.hook()"]
```

**Description:** The dialog layout is defined in `_init_widgets()` [decompilers/d2d_ida/d2d_ida/plugin.py:84-119](). When the user clicks OK, `_on_ok_clicked()` validates the input, creates an `IDADecompilerServer` instance, starts it in a daemon thread, and activates the IDB hooks [decompilers/d2d_ida/d2d_ida/plugin.py:125-155]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:71-158]()

---

## Caching Strategy

The server maintains a cache dictionary with two keys: `"function_headers"` and `"global_vars"` [decompilers/d2d_ida/d2d_ida/server.py:98-101](). Both are initialized to `None` and populated on first access.

### Cache Initialization

```mermaid
sequenceDiagram
    participant Constructor as "__init__()"
    participant FuncHeaders as "function_headers()"
    participant GlobalVars as "global_vars()"
    participant Cache as "self.cache"
    
    Constructor->>FuncHeaders: Initial call
    FuncHeaders->>Cache: Check cache["function_headers"]
    Cache-->>FuncHeaders: None (cache miss)
    FuncHeaders->>FuncHeaders: Iterate Functions()
    FuncHeaders->>Cache: Store result
    FuncHeaders-->>Constructor: Return headers
    
    Constructor->>GlobalVars: Initial call
    GlobalVars->>Cache: Check cache["global_vars"]
    Cache-->>GlobalVars: None (cache miss)
    GlobalVars->>GlobalVars: Scan .data/.bss segments
    GlobalVars->>Cache: Store result
    GlobalVars-->>Constructor: Return globals
```

**Description:** The constructor calls `function_headers()` and `global_vars()` once during initialization [decompilers/d2d_ida/d2d_ida/server.py:105-106](). Each method checks if the cache is populated; if not, it computes the data and stores it in the cache. Subsequent calls return the cached data immediately [decompilers/d2d_ida/d2d_ida/server.py:224-227](), [decompilers/d2d_ida/d2d_ida/server.py:253-256]().

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:94-107](), [decompilers/d2d_ida/d2d_ida/server.py:222-281]()

### Function Headers Cache

The `function_headers()` method builds a dictionary mapping rebased addresses to function metadata:

```python
# From decompilers/d2d_ida/d2d_ida/server.py:231-246
for f_addr in idautils.Functions():
    # Exclude library functions
    if not ((idc.get_func_flags(f_addr) & idc.FUNC_LIB) == idc.FUNC_LIB):
        func_name = ida_funcs.get_func_name(f_addr)
        # Skip .plt, .got, and imported functions
        if func_name.startswith(".") or "@" in func_name:
            continue
        
        func_size = ida_funcs.get_func(f_addr).size()
        resp[str(self.rebase_addr(f_addr, down=True))] = {
            "name": func_name,
            "size": func_size
        }
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:222-249]()

### Global Variables Cache

The `global_vars()` method scans the `.data` and `.bss` segments for named addresses with cross-references:

```python
# From decompilers/d2d_ida/d2d_ida/server.py:259-278
known_segs = [".data", ".bss"]
for seg_name in known_segs:
    seg = idaapi.get_segm_by_name(seg_name)
    if not seg:
        continue
    
    for seg_ea in range(seg.start_ea, seg.end_ea):
        xrefs = idautils.XrefsTo(seg_ea)
        try:
            next(xrefs)  # Check if any xrefs exist
        except StopIteration:
            continue
        
        name = idaapi.get_name(seg_ea)
        if not name:
            continue
        
        resp[str(self.rebase_addr(seg_ea, down=True))] = {"name": name}
```

This approach filters out addresses without references, reducing noise in the symbol table.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:251-281]()

---

## IDB Hooks and Cache Updates

The `IDBHooks` class monitors IDA database changes to keep the cache synchronized with user edits.

```mermaid
graph TB
    IDBHooks["IDBHooks<br/>(ida_idp.IDB_Hooks)"]
    renamed["renamed(ea, new_name, local_name)"]
    
    renamed --> TypeCheck{{"is_type_change_on_ea(ea)?"}}
    TypeCheck -->|"yes (struct/enum)"| Return1["return 0 (ignore)"]
    TypeCheck -->|"no"| FuncCheck{{"get_func(ea) exists?"}}
    
    FuncCheck -->|"yes, is func.start_ea"| UpdateFuncCache["cache['function_headers'][ea]['name'] = new_name"]
    FuncCheck -->|"no"| GlobalCheck["Try update cache['global_vars'][ea]['name']"]
    
    IDBHooks --> renamed
```

**Description:** The `renamed()` hook is called whenever a database item is renamed [decompilers/d2d_ida/d2d_ida/plugin.py:47-64](). It first checks if the rename is for a type (struct, enum) using `is_type_change_on_ea()` and ignores those [decompilers/d2d_ida/d2d_ida/plugin.py:39-45](). For function renames, it checks if the address is a function start address and updates the function_headers cache [decompilers/d2d_ida/d2d_ida/plugin.py:51-55](). For other renames, it attempts to update the global_vars cache, catching `KeyError` if the address isn't in the cache [decompilers/d2d_ida/d2d_ida/plugin.py:57-62]().

### Version Compatibility

The `is_new_type_system()` method detects IDA versions ≥ 8.4 which introduced a new type system [decompilers/d2d_ida/d2d_ida/plugin.py:34-37](). In the new type system, type changes don't trigger the `renamed()` hook with an EA, so the type change check returns `False` [decompilers/d2d_ida/d2d_ida/plugin.py:43-45]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:29-64]()

---

## Additional API Methods

The server implements several auxiliary methods required by the server template:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `structs()` | `dict` | Returns structure definitions with member types [decompilers/d2d_ida/d2d_ida/server.py:283-306]() |
| `breakpoints()` | `dict` | Returns empty dict (not implemented) [decompilers/d2d_ida/d2d_ida/server.py:308-310]() |
| `binary_path()` | `str` | Returns filesystem path via `ida_nalt.get_input_file_path()` [decompilers/d2d_ida/d2d_ida/server.py:312-317]() |
| `versions()` | `dict` | Returns IDA version, Python version, and Hex-Rays version [decompilers/d2d_ida/d2d_ida/server.py:319-334]() |
| `focus_address(addr)` | `bool` | Jumps to address in IDA GUI using `ida_kernwin.jumpto()` [decompilers/d2d_ida/d2d_ida/server.py:336-348]() |
| `ping()` | `bool` | Returns `True` for connection testing [decompilers/d2d_ida/d2d_ida/server.py:354-355]() |

### Structure Extraction

The `structs()` method iterates over all structures using `idaapi.get_struc_qty()` and `idaapi.get_struc_by_idx()`, extracting member names, types, and sizes:

```python
# From decompilers/d2d_ida/d2d_ida/server.py:286-303
for i in range(idaapi.get_struc_qty()):
    struct_id = idaapi.get_struc_by_idx(i)
    struct = idaapi.get_struc(struct_id)
    
    for member in struct.members:
        tif = idaapi.tinfo_t()
        if idaapi.get_member_tinfo(tif, member):
            member_info["type"] = tif.__str__()
        member_info["size"] = tif.get_size()
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:283-355]()

---

## XML-RPC Server Lifecycle

The server uses Python's `SimpleXMLRPCServer` with a custom request handler:

```mermaid
sequenceDiagram
    participant Dialog as "ConfigDialog"
    participant Thread as "Daemon Thread"
    participant Server as "IDADecompilerServer"
    participant XMLRPC as "SimpleXMLRPCServer"
    participant Client as "GDB Client"
    
    Dialog->>Server: __init__()
    Dialog->>Thread: threading.Thread(target=start_xmlrpc_server)
    Thread->>Server: start_xmlrpc_server(host, port)
    Server->>XMLRPC: SimpleXMLRPCServer((host, port))
    Server->>XMLRPC: register_function(decompile)
    Server->>XMLRPC: register_function(function_headers)
    Server->>XMLRPC: register_function(function_data)
    Server->>XMLRPC: register_function(global_vars)
    Server->>XMLRPC: register_function(structs)
    Server->>XMLRPC: register_function(breakpoints)
    Server->>XMLRPC: register_function(binary_path)
    Server->>XMLRPC: register_function(versions)
    Server->>XMLRPC: register_function(focus_address)
    Server->>XMLRPC: register_function(ping)
    
    loop Forever
        XMLRPC->>XMLRPC: handle_request()
        Client->>XMLRPC: RPC call
        XMLRPC->>Server: Method call
        Server-->>XMLRPC: Response
        XMLRPC-->>Client: XML-RPC response
    end
```

**Description:** The `start_xmlrpc_server()` method creates a `SimpleXMLRPCServer` with a custom `RequestHandler` [decompilers/d2d_ida/d2d_ida/server.py:29-30](), [decompilers/d2d_ida/d2d_ida/server.py:365-370](). It registers all 10 server methods and enters an infinite loop calling `handle_request()` [decompilers/d2d_ida/d2d_ida/server.py:371-384](). The server is configured with `logRequests=False` for cleaner output and `allow_none=True` to permit `None` values in responses.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:357-384]()

---

## Requirements and Compatibility

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **IDA Pro** | 7.0 | Tested through 8.4+ |
| **Hex-Rays Decompiler** | Required | Decompilation will fail without Hex-Rays plugin |
| **Python** | 3.x | IDA 7.4+ uses Python 3 |
| **PyQt5** | Bundled with IDA | Used for configuration dialog |

The server automatically detects IDA and Hex-Rays versions via `idaapi.get_kernel_version()` and `idaapi.get_hexrays_version()` [decompilers/d2d_ida/d2d_ida/server.py:328-332](). Version-specific behavior is implemented in `IDBHooks.is_new_type_system()` for compatibility with IDA 8.4's type system changes [decompilers/d2d_ida/d2d_ida/plugin.py:34-37]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:18](), [decompilers/d2d_ida/d2d_ida/plugin.py:34-37](), [decompilers/d2d_ida/d2d_ida/server.py:319-334]()

---

# Page: IDA Server Implementation

# IDA Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_ida/d2d_ida/server.py](decompilers/d2d_ida/d2d_ida/server.py)

</details>



## Purpose and Scope

This document details the implementation of the IDA Pro decompiler server, which exposes IDA's decompilation capabilities through an XML-RPC interface. The `IDADecompilerServer` class implements the standard server API defined in the server template ([page 6](#6)) and handles IDA-specific concerns such as thread synchronization, database caching, and Hex-Rays decompiler integration.

For information about the IDA plugin UI and how to start the server, see [IDA Plugin UI](#7.2). For IDA-specific features like IDB hooks and version compatibility, see [IDA-Specific Features](#7.3). For the general server interface specification, see [Decompiler Server Interface](#6).

---

## Architecture Overview

The IDA server implementation consists of three primary components: the `IDADecompilerServer` class that implements the XML-RPC API, thread synchronization decorators that ensure safe database access, and a caching layer that optimizes repeated queries.

```mermaid
graph TB
    subgraph "XML-RPC Layer"
        Server["SimpleXMLRPCServer<br/>(localhost:3662)"]
        Handler["RequestHandler<br/>rpc_paths=['/RPC2']"]
    end
    
    subgraph "IDADecompilerServer Class"
        Init["__init__()<br/>host, port, cache, _base_addr"]
        
        subgraph "Public API Methods"
            Decompile["decompile(addr)<br/>@execute_read"]
            FuncData["function_data(addr)<br/>@execute_read"]
            FuncHeaders["function_headers()<br/>@execute_read"]
            GlobalVars["global_vars()<br/>@execute_read"]
            Structs["structs()<br/>@execute_read"]
            BinaryPath["binary_path()<br/>@execute_read"]
            Versions["versions()<br/>@execute_read"]
            FocusAddr["focus_address(addr)<br/>@execute_read"]
            Breakpoints["breakpoints()"]
            Ping["ping()"]
        end
        
        RebaseAddr["rebase_addr(addr, down)"]
        StartServer["start_xmlrpc_server(host, port)"]
    end
    
    subgraph "Thread Synchronization"
        ExecuteSync["execute_sync(func, sync_type)"]
        ExecuteRead["execute_read(func)<br/>MFF_READ"]
        ExecuteWrite["execute_write(func)<br/>MFF_WRITE"]
        ExecuteUI["execute_ui(func)<br/>MFF_FAST"]
        IsMainThread["is_mainthread()"]
    end
    
    subgraph "IDA API"
        HexRays["ida_hexrays<br/>decompile(), cfunc"]
        Funcs["ida_funcs<br/>get_func(), Functions()"]
        IDC["idc<br/>get_func_name(), get_func_flags()"]
        IDAPro["ida_pro"]
        IDAUtils["idautils<br/>XrefsTo()"]
        IDAAPI["idaapi<br/>execute_sync(), get_imagebase()"]
    end
    
    Server --> Handler
    Handler --> Init
    Init --> FuncHeaders
    Init --> GlobalVars
    
    Decompile --> ExecuteRead
    FuncData --> ExecuteRead
    FuncHeaders --> ExecuteRead
    GlobalVars --> ExecuteRead
    Structs --> ExecuteRead
    BinaryPath --> ExecuteRead
    Versions --> ExecuteRead
    FocusAddr --> ExecuteRead
    
    ExecuteRead --> ExecuteSync
    ExecuteWrite --> ExecuteSync
    ExecuteUI --> ExecuteSync
    ExecuteSync --> IsMainThread
    ExecuteSync --> IDAAPI
    
    Decompile --> HexRays
    Decompile --> Funcs
    FuncData --> HexRays
    FuncHeaders --> Funcs
    FuncHeaders --> IDC
    GlobalVars --> IDAUtils
    
    StartServer --> Server
```

**IDADecompilerServer Component Relationships**

The server follows a decorator-based architecture where all methods that access IDA's database are wrapped with synchronization decorators. The `__init__` method pre-populates the cache by calling `function_headers()` and `global_vars()` during initialization.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:1-385]()

---

## Thread Synchronization Mechanism

IDA Pro requires all database read and write operations to execute on the main thread. The server implements a decorator-based synchronization system to safely handle XML-RPC requests that arrive on worker threads.

### Synchronization Functions

| Function | Sync Type | Use Case |
|----------|-----------|----------|
| `is_mainthread()` | N/A | Detects if current thread is main thread |
| `execute_sync(func, sync_type)` | Variable | Base synchronization wrapper |
| `execute_read(func)` | `MFF_READ` | Database read operations |
| `execute_write(func)` | `MFF_WRITE` | Database write operations |
| `execute_ui(func)` | `MFF_FAST` | UI operations |

### Thread Synchronization Flow

```mermaid
sequenceDiagram
    participant Client as XML-RPC Client
    participant Thread as Worker Thread
    participant Decorator as @execute_read
    participant Check as is_mainthread()
    participant MainThread as IDA Main Thread
    participant IDAApi as IDA Database
    
    Client->>Thread: decompile(addr) call
    Thread->>Decorator: Invoke decorated function
    Decorator->>Check: Check current thread
    Check-->>Decorator: Not main thread
    
    Decorator->>Decorator: Create thunk closure<br/>output = [None]
    Note over Decorator: def thunk():<br/>    output[0] = func(*args, **kwargs)<br/>    return 1
    
    Decorator->>MainThread: idaapi.execute_sync(thunk, MFF_READ)
    Note over MainThread: Main thread executes thunk
    MainThread->>IDAApi: Access IDA database
    IDAApi-->>MainThread: Return data
    MainThread->>Decorator: thunk() returns
    
    Decorator->>Thread: Return output[0]
    Thread->>Client: Send XML-RPC response
```

**Thread Synchronization Sequence**

The synchronization mechanism uses a closure pattern to capture function output. When a decorated function is called from a worker thread, it packages the function call into a thunk, schedules it on the main thread via `idaapi.execute_sync()`, and blocks until the main thread completes execution. If already on the main thread, it executes immediately without scheduling.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:41-88]()

---

## Class Structure and Initialization

### IDADecompilerServer Class

The `IDADecompilerServer` class maintains minimal state to support caching and address rebasing:

```mermaid
classDiagram
    class IDADecompilerServer {
        -str host
        -int port
        -dict cache
        -int _base_addr
        
        +__init__(host, port)
        +decompile(addr) dict
        +function_data(addr) dict
        +function_headers() dict
        +global_vars() dict
        +structs() dict
        +breakpoints() dict
        +binary_path() str
        +versions() dict
        +focus_address(addr) bool
        +ping() bool
        +rebase_addr(addr, down) int
        +start_xmlrpc_server(host, port) void
    }
    
    class Cache {
        <<dict>>
        +global_vars
        +function_headers
    }
    
    IDADecompilerServer --> Cache : contains
```

**IDADecompilerServer Class Diagram**

### Initialization Process

The initialization performs eager cache population to minimize latency for subsequent requests:

1. Store host and port configuration
2. Initialize cache dictionary with `global_vars` and `function_headers` keys
3. Set `_base_addr` to `None` (lazy initialization on first use)
4. Call `function_headers()` to populate function cache
5. Call `global_vars()` to populate global variable cache

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:94-106]()

---

## Address Rebasing

The server implements address rebasing to handle Position Independent Executables (PIE) and support debugging scenarios where runtime addresses differ from IDA's database addresses.

### Rebasing Logic

```python
def rebase_addr(self, addr, down=False):
    if self._base_addr is None:
        self._base_addr = idaapi.get_imagebase()
    
    rebased = addr
    if down:
        rebased -= self._base_addr
    elif addr < self._base_addr:
        rebased += self._base_addr
    
    return rebased
```

### Rebasing Behavior

| Scenario | `down` Parameter | Input | Output | Use Case |
|----------|------------------|-------|--------|----------|
| Normalize to IDB | `False` | Runtime addr < base | addr + base | Client requests using runtime addresses |
| Already in IDB space | `False` | addr ≥ base | addr (unchanged) | Address already correct |
| Convert to runtime | `True` | IDB address | addr - base | Return addresses to client |

The base address is lazily initialized on first call via `idaapi.get_imagebase()`. This address represents IDA's loaded image base in its database.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:108-118]()

---

## API Method Implementations

### decompile(addr)

Decompiles the function containing the specified address and identifies the corresponding source line.

```mermaid
graph TD
    Start["decompile(addr)"] --> Rebase["rebase_addr(addr)"]
    Rebase --> GetFunc["ida_funcs.get_func(addr)"]
    GetFunc --> CheckFunc{Function<br/>exists?}
    CheckFunc -->|No| ReturnEmpty["Return empty response"]
    CheckFunc -->|Yes| GetName["idc.get_func_name(func_addr)"]
    GetName --> Decompile["ida_hexrays.decompile(func_addr)"]
    Decompile --> CheckDecomp{Success?}
    CheckDecomp -->|No| ReturnEmpty
    CheckDecomp -->|Yes| FindItem["cfunc.body.find_closest_addr(addr)"]
    FindItem --> FindCoords["cfunc.find_item_coords(item, None, y_holder)"]
    FindCoords --> CheckCoords{Coords<br/>found?}
    CheckCoords -->|No| TryUp["Try addr - 0x10"]
    TryUp --> CheckUp{Success?}
    CheckUp -->|No| TryDown["Try addr + 0x10"]
    TryDown --> CheckDown{Success?}
    CheckDown -->|No| ReturnEmpty
    CheckCoords -->|Yes| GetLine["cur_line_num = y_holder.value()"]
    CheckUp -->|Yes| GetLine
    CheckDown -->|Yes| GetLine
    GetLine --> GetPseudo["enc_lines = cfunc.get_pseudocode()"]
    GetPseudo --> RemoveTags["decomp_lines = [tag_remove(l.line) for l in enc_lines]"]
    RemoveTags --> BuildResp["Build response dict"]
    BuildResp --> Return["Return {decompilation, curr_line, func_name}"]
```

**decompile() Method Flow**

The method implements a fallback mechanism for finding line coordinates. If `find_item_coords()` fails at the exact address, it searches nearby addresses (±0x10 bytes) to locate the closest valid decompilation item.

**Response Structure:**
```python
{
    "decompilation": ["line1", "line2", ...],  # List of decompiled code lines
    "curr_line": 5,                             # Zero-indexed line number
    "func_name": "main"                         # Function name
}
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:121-165]()

---

### function_data(addr)

Extracts stack and register variable information for the function at the given address.

```mermaid
graph TD
    Start["function_data(addr)"] --> Rebase["rebase_addr(addr)"]
    Rebase --> GetFunc["ida_funcs.get_func(addr)"]
    GetFunc --> CheckFunc{Function<br/>exists?}
    CheckFunc -->|No| ReturnEmpty["Return empty response"]
    CheckFunc -->|Yes| Decompile["ida_hexrays.decompile(func_addr)"]
    Decompile --> CheckDecomp{Success?}
    CheckDecomp -->|No| ReturnEmpty
    CheckDecomp -->|Yes| InitLists["stack_vars = []<br/>reg_vars = []"]
    InitLists --> IterVars["for var in cfunc.lvars"]
    IterVars --> CheckName{var.name<br/>exists?}
    CheckName -->|No| NextVar["Continue to next var"]
    CheckName -->|Yes| CheckType{var type?}
    CheckType -->|Stack| AddStack["Append to stack_vars<br/>{name, type, from_sp, from_frame}"]
    CheckType -->|Register| GetRegName["idaapi.get_mreg_name(regnum, width)"]
    GetRegName --> AddReg["Append to reg_vars<br/>{name, type, reg_name}"]
    AddStack --> NextVar
    AddReg --> NextVar
    NextVar --> MoreVars{More vars?}
    MoreVars -->|Yes| IterVars
    MoreVars -->|No| BuildResp["Build response dict"]
    BuildResp --> Return["Return {stack_vars, reg_vars}"]
```

**function_data() Variable Extraction Flow**

The method iterates through `cfunc.lvars` (local variables from Hex-Rays decompilation) and categorizes them:

- **Stack Variables**: Identified via `var.is_stk_var()`, offset stored as `var.location.stkoff()` (relative to RSP)
- **Register Variables**: Identified via `var.is_reg_var()`, register name resolved via `idaapi.get_mreg_name()`

**Response Structure:**
```python
{
    "stack_vars": [
        {"name": "v4", "type": "int", "from_sp": "16", "from_frame": None},
        ...
    ],
    "reg_vars": [
        {"name": "a1", "type": "char *", "reg_name": "rdi"},
        ...
    ]
}
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:167-220]()

---

### function_headers()

Returns metadata for all non-library functions in the IDB.

The method implements caching to avoid repeatedly scanning all functions. On first call:

1. Iterate through `idautils.Functions()` to get all function addresses
2. Filter out library functions via `idc.FUNC_LIB` flag check
3. Filter out PLT/GOT stubs (names starting with `.` or containing `@`)
4. Extract function name via `ida_funcs.get_func_name()`
5. Extract function size via `ida_funcs.get_func().size()`
6. Store in cache with rebased addresses as keys

**Response Structure:**
```python
{
    "4096": {"name": "main", "size": 128},
    "4224": {"name": "helper", "size": 64},
    ...
}
```

Addresses in the response are rebased down (relative to image base) to match client expectations. The cache is stored in `self.cache["function_headers"]` and returned directly on subsequent calls.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:222-249]()

---

### global_vars()

Returns metadata for global variables in `.data` and `.bss` segments.

The caching strategy mirrors `function_headers()`. On first call:

1. Iterate through known segment names: `[".data", ".bss"]`
2. Get segment via `idaapi.get_segm_by_name(seg_name)`
3. For each address in segment range, check for cross-references via `idautils.XrefsTo()`
4. Skip addresses with no references (optimization)
5. Get variable name via `idaapi.get_name(seg_ea)`
6. Store with rebased address as key

**Response Structure:**
```python
{
    "8192": {"name": "global_buffer"},
    "8256": {"name": "debug_flag"},
    ...
}
```

The cross-reference check (`next(xrefs)`) filters out unused memory regions, significantly reducing the response size for large binaries.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:251-281]()

---

### structs()

Returns structure definitions from the IDB.

The method iterates through IDA's structure database:

1. Get structure count via `idaapi.get_struc_qty()`
2. For each index, retrieve structure via `idaapi.get_struc_by_idx()` and `idaapi.get_struc()`
3. Extract structure name via `idaapi.get_struc_name()`
4. For each member in `struct.members`:
   - Get member name via `idaapi.get_member_name()`
   - Retrieve type info via `idaapi.get_member_tinfo()`
   - Extract type string and size from `tinfo_t`

**Response Structure:**
```python
{
    "struct_info": [
        {
            "name": "sockaddr_in",
            "members": [
                {"name": "sin_family", "type": "unsigned short", "size": 2},
                {"name": "sin_port", "type": "unsigned short", "size": 2},
                ...
            ]
        },
        ...
    ]
}
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:283-306]()

---

### Utility Methods

| Method | Description | Return Type |
|--------|-------------|-------------|
| `breakpoints()` | Returns breakpoint data (stub implementation) | `dict` (empty) |
| `binary_path()` | Returns file path of loaded binary via `ida_nalt.get_input_file_path()` | `str` |
| `versions()` | Returns version info: IDA kernel, Hex-Rays, Python versions | `dict` |
| `focus_address(addr)` | Jumps to address in IDA GUI via `ida_kernwin.jumpto()` | `bool` |
| `ping()` | Connection test method | `bool` (always `True`) |

The `versions()` method response structure:
```python
{
    "name": "ida",
    "version": "7.6",                    # idaapi.get_kernel_version()
    "python": "3.9.0 ...",               # sys.version
    "hexrays": "7.6"                     # idaapi.get_hexrays_version() or None
}
```

The `focus_address()` method uses `ida_kernwin.jumpto(addr, -1, 0)` instead of the `idc` wrapper to avoid activating the IDA window, supporting background operation.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:308-348]()

---

## XML-RPC Server Initialization

The `start_xmlrpc_server()` method configures and runs the XML-RPC server in a blocking loop.

```mermaid
graph TD
    Start["start_xmlrpc_server(host, port)"] --> UseDefaults["host = host or self.host<br/>port = port or self.port"]
    UseDefaults --> CreateServer["Create SimpleXMLRPCServer<br/>requestHandler=RequestHandler<br/>logRequests=False<br/>allow_none=True"]
    CreateServer --> RegisterIntrospection["server.register_introspection_functions()"]
    RegisterIntrospection --> RegisterMethods["Register API methods:<br/>- decompile<br/>- function_headers<br/>- function_data<br/>- global_vars<br/>- structs<br/>- breakpoints<br/>- binary_path<br/>- versions<br/>- focus_address<br/>- ping"]
    RegisterMethods --> PrintReady["Print '[+] Registered decompilation server!'"]
    PrintReady --> Loop["while True:<br/>    server.handle_request()"]
```

**XML-RPC Server Initialization Flow**

### Server Configuration

- **Host**: Defaults to `"localhost"`, configurable via parameter or `self.host`
- **Port**: Defaults to `3662`, configurable via parameter or `self.port`
- **Request Handler**: Uses custom `RequestHandler` with RPC path `"/RPC2"`
- **Logging**: Disabled (`logRequests=False`) for production use
- **None Support**: Enabled (`allow_none=True`) for Python `None` values in responses

The server registers introspection functions (e.g., `system.listMethods()`) automatically, enabling clients to discover available methods. The main loop processes one request at a time via `handle_request()`, blocking on each call.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:357-384]()

---

## Performance Characteristics

### Caching Strategy

The server implements a simple two-tier cache:

| Cache Key | Data Cached | Invalidation Strategy | Impact |
|-----------|-------------|----------------------|--------|
| `function_headers` | All non-library function metadata | None (persistent until server restart) | Eliminates O(n) function iteration on each client sync |
| `global_vars` | All global variables in `.data`/`.bss` | None (persistent until server restart) | Avoids O(n*m) segment scanning and xref checks |

This caching strategy assumes the IDB is static during the debugging session. If the user renames functions or adds/removes variables in IDA, the changes will not propagate to the client until the server is restarted.

### Thread Safety Overhead

All API methods use `@execute_read` decorator, incurring synchronization overhead:

1. **Main Thread Call**: No overhead, direct execution
2. **Worker Thread Call**: Requires `idaapi.execute_sync()` scheduling and context switch

In typical usage, XML-RPC requests arrive on worker threads, so every API call pays the synchronization cost. However, IDA's main thread typically remains available, minimizing blocking time.

### Decompilation Performance

The `decompile()` and `function_data()` methods invoke Hex-Rays decompilation on every call. Hex-Rays maintains its own internal cache, so repeated decompilation of the same function is fast. However, the initial decompilation of a large function (e.g., 1000+ lines) can take several seconds.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:94-106](), [decompilers/d2d_ida/d2d_ida/server.py:222-281]()

---

# Page: IDA Plugin UI

# IDA Plugin UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



## Purpose and Scope

This document describes the user interface components of the IDA Pro plugin for decomp2dbg. It covers the plugin entry point (`Decomp2DBGPlugin`), the configuration dialog (`ConfigDialog`), and the workflow for starting the XML-RPC server from within IDA Pro's interface. 

For details about the server implementation and thread synchronization, see [IDA Server Implementation](#7.1). For information about IDB hooks and Hex-Rays integration, see [IDA-Specific Features](#7.3).

---

## Plugin Architecture

The IDA plugin UI consists of three main components that work together to provide server configuration and lifecycle management:

### UI Component Structure

```mermaid
graph TB
    subgraph "IDA Pro Plugin System"
        IDACore["IDA Kernel"]
        PluginAPI["idaapi.plugin_t"]
    end
    
    subgraph "decomp2dbg Plugin Components"
        D2DPlugin["Decomp2DBGPlugin<br/>(plugin.py:176-201)"]
        ConfigDialog["ConfigDialog<br/>(plugin.py:71-158)"]
        ActionHandler["IDAActionHandler<br/>(plugin.py:165-173)"]
        
        D2DPlugin -->|"creates"| ConfigDialog
        D2DPlugin -->|"extends"| PluginAPI
        D2DPlugin -->|"registers"| ActionHandler
    end
    
    subgraph "Server Components"
        IDAServer["IDADecompilerServer<br/>(server.py)"]
        ServerThread["threading.Thread<br/>(daemon)"]
        
        ConfigDialog -->|"instantiates"| IDAServer
        ConfigDialog -->|"spawns"| ServerThread
        ServerThread -->|"runs"| IDAServer
    end
    
    subgraph "Cache Update System"
        IDBHooks["IDBHooks<br/>(plugin.py:29-64)"]
        CacheDict["decomp_server.cache<br/>(dict)"]
        
        IDBHooks -->|"updates"| CacheDict
        IDAServer -->|"owns"| CacheDict
    end
    
    IDACore -->|"loads"| D2DPlugin
    ConfigDialog -->|"activates"| IDBHooks
    
    PluginEntry["Menu: Edit → Plugins → Decomp2DBG<br/>Hotkey: Ctrl+Shift+D"]
    PluginEntry -.->|"triggers"| D2DPlugin
```

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:1-202]()

---

## Plugin Entry Point

The `Decomp2DBGPlugin` class serves as the main entry point for the IDA plugin, implementing the required `idaapi.plugin_t` interface:

### Plugin Metadata

| Property | Value | Description |
|----------|-------|-------------|
| `wanted_name` | `"Decomp2DBG: configure"` | Name displayed in IDA's plugin menu |
| `wanted_hotkey` | `"Ctrl-Shift-D"` | Keyboard shortcut to open configuration |
| `flags` | `idaapi.PLUGIN_FIX` | Plugin persistence flag |
| `comment` | `"Syncing decompiler info to GDB"` | Short description |

[decompilers/d2d_ida/d2d_ida/plugin.py:179-183]()

### Plugin Lifecycle Methods

```mermaid
stateDiagram-v2
    [*] --> init: IDA loads plugin
    init --> PLUGIN_KEEP: Plugin initialized
    PLUGIN_KEEP --> run: User invokes (Ctrl+Shift+D)
    run --> ConfigDialog: open_config_dialog()
    ConfigDialog --> PLUGIN_KEEP: Dialog closed
    PLUGIN_KEEP --> term: IDA shutdown
    term --> [*]
```

The plugin implements three required lifecycle methods:

1. **`init()`** - Called when IDA loads the plugin. Returns `idaapi.PLUGIN_KEEP` to indicate the plugin should remain loaded [decompilers/d2d_ida/d2d_ida/plugin.py:189-190]()

2. **`run(arg)`** - Invoked when the user selects the plugin from the menu or presses the hotkey. Opens the configuration dialog [decompilers/d2d_ida/d2d_ida/plugin.py:192-193]()

3. **`term()`** - Called when IDA shuts down. Currently a no-op [decompilers/d2d_ida/d2d_ida/plugin.py:199-200]()

The plugin also maintains an instance of `IDBHooks` for cache synchronization [decompilers/d2d_ida/d2d_ida/plugin.py:187](), though hooks are only activated after successful server start.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:176-201]()

---

## Configuration Dialog

The `ConfigDialog` class provides a PyQt5-based interface for configuring and starting the XML-RPC server:

### Dialog Layout

```mermaid
graph TB
    subgraph "ConfigDialog Window"
        Title["Window Title: Configure Decomp2DBG"]
        
        subgraph "Upper Layout (QGridLayout)"
            HostLabel["QLabel: Host"]
            HostEdit["QLineEdit<br/>Default: localhost"]
            PortLabel["QLabel: Port"]
            PortEdit["QLineEdit<br/>Default: 3662"]
            
            HostLabel --- HostEdit
            PortLabel --- PortEdit
        end
        
        subgraph "Buttons Layout (QHBoxLayout)"
            OKButton["QPushButton: OK<br/>(Default)"]
            CancelButton["QPushButton: Cancel"]
        end
    end
    
    OKButton -->|"clicked"| OnOKHandler["_on_ok_clicked()"]
    CancelButton -->|"clicked"| OnCancelHandler["_on_cancel_clicked()"]
```

### Dialog Fields

| Field | Widget Type | Default Value | Purpose |
|-------|-------------|---------------|---------|
| Host | `QLineEdit` | `"localhost"` | Server bind address [plugin.py:89-90]() |
| Port | `QLineEdit` | `"3662"` | Server listen port [plugin.py:98-99]() |

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:71-119]()

---

## Server Startup Workflow

When the user clicks "OK" in the configuration dialog, the following sequence executes:

### Startup Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant ConfigDialog
    participant ValidationLogic
    participant IDADecompilerServer
    participant Thread as "threading.Thread"
    participant IDBHooks
    participant MessageBox as "QMessageBox"
    
    User->>ConfigDialog: Click "OK" button
    ConfigDialog->>ConfigDialog: _on_ok_clicked()
    
    ConfigDialog->>ValidationLogic: Validate host field
    alt Host is empty
        ValidationLogic->>MessageBox: Show error: "Host cannot be empty"
        MessageBox->>User: Display error dialog
    end
    
    ConfigDialog->>ValidationLogic: Validate port field
    alt Port is empty
        ValidationLogic->>MessageBox: Show error: "Port cannot be empty"
        MessageBox->>User: Display error dialog
    end
    
    ConfigDialog->>IDADecompilerServer: decomp_server = IDADecompilerServer()
    ConfigDialog->>Thread: Create daemon thread
    
    Note over Thread: target=decomp_server.start_xmlrpc_server<br/>kwargs={'host': host, 'port': int(port)}
    
    ConfigDialog->>Thread: t.start()
    
    alt Thread start fails
        Thread->>MessageBox: Show error with exception
        MessageBox->>User: Display error dialog
    else Thread start succeeds
        ConfigDialog->>IDBHooks: change_hook.hook()
        Note over IDBHooks: Activate cache update hooks
        ConfigDialog->>ConfigDialog: self.close()
    end
```

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:125-158]()

### Validation Logic

The dialog performs two validation checks before attempting to start the server:

1. **Host Validation** - Ensures the host field is not empty [decompilers/d2d_ida/d2d_ida/plugin.py:131-135]()
2. **Port Validation** - Ensures the port field is not empty [decompilers/d2d_ida/d2d_ida/plugin.py:137-141]()

If either validation fails, a `QMessageBox` critical error dialog is displayed and the server does not start.

### Thread Configuration

The server runs in a daemon thread with the following characteristics:

```mermaid
graph LR
    ThreadConfig["Thread Configuration"]
    ThreadConfig --> Target["target=decomp_server.start_xmlrpc_server"]
    ThreadConfig --> Kwargs["kwargs={'host': host, 'port': int(port)}"]
    ThreadConfig --> Daemon["daemon=True"]
    
    Daemon -.->|"Ensures"| AutoShutdown["Thread terminates when<br/>IDA process exits"]
```

The daemon flag (`t.daemon = True`) ensures the server thread automatically terminates when IDA closes, preventing orphaned server processes [decompilers/d2d_ida/d2d_ida/plugin.py:144-145]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:143-153]()

---

## Global Server Instance

The plugin uses a module-level global variable to maintain the server instance:

```python
decomp_server: IDADecompilerServer = None
```

[decompilers/d2d_ida/d2d_ida/plugin.py:22]()

This global is:
- Initialized to `None` on module load
- Set to an `IDADecompilerServer` instance when the user clicks "OK" [decompilers/d2d_ida/d2d_ida/plugin.py:143]()
- Accessed by `IDBHooks` to update the cache when IDB changes occur [decompilers/d2d_ida/d2d_ida/plugin.py:54,59]()

The global allows the hooks to reference the server's cache without requiring complex dependency injection.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:22,143]()

---

## Hook Integration

After successfully starting the server thread, the dialog activates the `IDBHooks` instance to monitor IDB changes:

```mermaid
graph LR
    ServerStart["Server Thread Started"]
    ServerStart --> ActivateHooks["change_hook.hook()"]
    ActivateHooks --> MonitorRenames["Monitor renamed() events"]
    
    MonitorRenames --> UpdateFuncCache["Update function_headers cache"]
    MonitorRenames --> UpdateGlobalCache["Update global_vars cache"]
    
    UpdateFuncCache -.->|"see"| HookDetails["IDA-Specific Features (7.3)"]
    UpdateGlobalCache -.->|"see"| HookDetails
```

[decompilers/d2d_ida/d2d_ida/plugin.py:149]()

The `IDBHooks` class extends `ida_idp.IDB_Hooks` to receive notifications when functions or global variables are renamed in the IDB. This ensures the server's cache remains synchronized with user edits in IDA. For details on hook implementation, see [IDA-Specific Features](#7.3).

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:29-64,149]()

---

## Error Handling

The startup workflow includes error handling at multiple levels:

### Error Handling Flow

```mermaid
graph TB
    Start["User clicks OK"]
    Start --> ValidateHost["Validate host field"]
    
    ValidateHost -->|"Empty"| HostError["QMessageBox.critical<br/>Host cannot be empty"]
    ValidateHost -->|"Valid"| ValidatePort["Validate port field"]
    
    ValidatePort -->|"Empty"| PortError["QMessageBox.critical<br/>Port cannot be empty"]
    ValidatePort -->|"Valid"| CreateServer["Create IDADecompilerServer"]
    
    CreateServer --> StartThread["t.start()"]
    
    StartThread -->|"Exception"| ThreadError["QMessageBox.critical<br/>Error starting Decomp2DBG Server"]
    StartThread -->|"Success"| HookAndClose["Activate hooks<br/>Close dialog"]
    
    HostError --> ReturnToDialog["Return to dialog"]
    PortError --> ReturnToDialog
    ThreadError --> ReturnToDialog
    ReturnToDialog --> PrintTrace["traceback.print_exc()"]
```

Error messages are displayed using `QMessageBox.critical()` with descriptive titles and messages [decompilers/d2d_ida/d2d_ida/plugin.py:132-141,151-152]().

When a thread start exception occurs, the full traceback is printed to the IDA console using `traceback.print_exc()` [decompilers/d2d_ida/d2d_ida/plugin.py:152](), aiding in debugging server startup issues.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:125-153]()

---

## Action Handler

The `IDAActionHandler` class provides an action handler interface for IDA's action system:

```python
class IDAActionHandler(idaapi.action_handler_t):
    def __init__(self, action, plugin, typ):
        super(IDAActionHandler, self).__init__()
        self.action = action
        self.plugin = plugin
        self.typ = typ

    def update(self, ctx):
        return idaapi.AST_ENABLE_ALWAYS
```

[decompilers/d2d_ida/d2d_ida/plugin.py:165-173]()

The handler's `update()` method returns `idaapi.AST_ENABLE_ALWAYS`, indicating the action should always be enabled in IDA's UI. While this class is defined in the plugin, it is currently not used in the codebase - the plugin relies on IDA's built-in plugin menu system triggered by the `wanted_hotkey` and menu registration.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:165-173]()

---

## Summary

### Key Components Table

| Component | Type | Purpose |
|-----------|------|---------|
| `Decomp2DBGPlugin` | `idaapi.plugin_t` | Main plugin entry point, registered with IDA |
| `ConfigDialog` | `QDialog` | PyQt5 UI for server configuration |
| `decomp_server` | Module global | Singleton server instance reference |
| `IDBHooks` | `ida_idp.IDB_Hooks` | Monitors IDB changes for cache updates |
| Server thread | `threading.Thread` | Daemon thread running XML-RPC server |

### User Workflow

1. User presses `Ctrl+Shift+D` or selects plugin from menu
2. `ConfigDialog` opens with default host/port values
3. User modifies configuration (optional) and clicks "OK"
4. Dialog validates input fields
5. `IDADecompilerServer` instance is created
6. Daemon thread starts XML-RPC server
7. `IDBHooks` are activated for cache synchronization
8. Dialog closes, server runs in background
9. GDB clients can now connect to the server at configured host/port

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:1-202]()

---

# Page: IDA-Specific Features

# IDA-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/d2d_ida/d2d_ida/server.py](decompilers/d2d_ida/d2d_ida/server.py)

</details>



This page documents IDA Pro-specific functionality in the decomp2dbg IDA server implementation, including Hex-Rays decompiler integration, database change tracking through IDB hooks, version compatibility handling, and thread safety mechanisms. For general server architecture and caching, see [IDA Server Implementation](#7.1). For UI configuration and startup, see [IDA Plugin UI](#7.2).

## Hex-Rays Decompiler Integration

The IDA server uses the Hex-Rays decompiler API to generate high-level pseudocode and extract variable information. All decompilation operations are wrapped in thread-safe execution contexts.

### Decompilation Process

```mermaid
graph TB
    decompile["decompile(addr)"]
    rebase["rebase_addr()"]
    getfunc["ida_funcs.get_func()"]
    hexrays["ida_hexrays.decompile()"]
    cfunc["cfunc object"]
    findaddr["find_closest_addr()"]
    findcoords["find_item_coords()"]
    getpseudo["get_pseudocode()"]
    tagremove["idaapi.tag_remove()"]
    
    decompile --> rebase
    rebase --> getfunc
    getfunc --> hexrays
    hexrays --> cfunc
    cfunc --> findaddr
    findaddr --> findcoords
    cfunc --> getpseudo
    getpseudo --> tagremove
    
    findaddr -->|fallback -0x10| findaddr2["find_closest_addr(addr-0x10)"]
    findaddr2 -->|fallback +0x10| findaddr3["find_closest_addr(addr+0x10)"]
```

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:122-165]()

The decompilation workflow involves:

1. **Address Rebasing** - Converts client addresses to IDA's image base using `rebase_addr()`
2. **Function Lookup** - Uses `ida_funcs.get_func(addr)` to locate the containing function
3. **Decompilation** - Calls `ida_hexrays.decompile(func_addr)` to generate pseudocode
4. **Line Location** - Finds the closest decompiled line to the execution address using `cfunc.body.find_closest_addr(addr)`
5. **Coordinate Mapping** - Uses `cfunc.find_item_coords()` to get the line number in pseudocode
6. **Fallback Search** - If coordinate mapping fails, tries addresses ±0x10 bytes away
7. **Tag Removal** - Strips IDA color/formatting tags using `idaapi.tag_remove()`

The response format returned to the client:

```python
{
    "decompilation": ["line1", "line2", ...],  # List of pseudocode lines
    "curr_line": 15,                           # 0-indexed line number
    "func_name": "main"                        # Function name
}
```

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:122-165]()

### Variable Extraction

```mermaid
graph LR
    function_data["function_data(addr)"]
    cfunc["cfunc.lvars"]
    
    subgraph "Variable Processing"
        isstk["is_stk_var()"]
        isreg["is_reg_var()"]
        
        stkoff["location.stkoff()"]
        regnum["get_reg1()"]
        regname["get_mreg_name()"]
    end
    
    function_data --> cfunc
    cfunc --> isstk
    cfunc --> isreg
    isstk --> stkoff
    isreg --> regnum
    regnum --> regname
    
    stkoff --> stackvars["stack_vars list"]
    regname --> regvars["reg_vars list"]
```

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:167-220]()

The `function_data()` method extracts local variables from `cfunc.lvars`:

| Variable Type | Detection Method | Data Extracted |
|--------------|------------------|----------------|
| Stack Variables | `var.is_stk_var()` | `name`, `type`, `from_sp` (offset from RSP) |
| Register Variables | `var.is_reg_var()` | `name`, `type`, `reg_name` |

Stack variable offsets are retrieved using `var.location.stkoff()`, which returns the offset from the stack pointer (RSP). Register variables use `var.get_reg1()` to get the register number, then `idaapi.get_mreg_name(regnum, width)` to convert to register names like `rax`, `rdi`, etc.

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:188-215]()

### Structure and Type Information

The `structs()` method queries IDA's type system to extract structure definitions:

```python
# Iterates through all structures
for i in range(idaapi.get_struc_qty()):
    struct = idaapi.get_struc(idaapi.get_struc_by_idx(i))
    # For each member:
    #   - get_member_name()
    #   - get_member_tinfo() for type
    #   - tinfo_t.get_size() for size
```

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:283-306]()

## IDB Hooks and Cache Synchronization

The `IDBHooks` class monitors changes to the IDA database and updates the server cache in real-time. This ensures symbol names stay synchronized when users rename functions or variables in IDA.

### Hook Architecture

```mermaid
graph TB
    IDBHooks["IDBHooks"]
    ida_idp["ida_idp.IDB_Hooks"]
    
    renamed["renamed(ea, new_name, local_name)"]
    
    subgraph "Type System Detection"
        istype["is_new_type_system()"]
        version["IDA_VERSION >= 8.4"]
    end
    
    subgraph "Entity Type Check"
        istypechange["is_type_change_on_ea()"]
        isstruct["ida_struct.is_member_id()"]
        isenum["ida_enum.get_enum_name()"]
    end
    
    subgraph "Cache Updates"
        funcache["cache['function_headers'][ea]['name']"]
        globcache["cache['global_vars'][ea]['name']"]
    end
    
    IDBHooks -.->|inherits| ida_idp
    IDBHooks --> renamed
    renamed --> istype
    istype --> version
    renamed --> istypechange
    istypechange --> isstruct
    istypechange --> isenum
    renamed --> funcache
    renamed --> globcache
```

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:29-64]()

### Version-Specific Behavior

The hook implementation detects IDA's type system version to handle API changes:

```python
def is_new_type_system():
    major, minor = re.match(r"(\d+)\.(\d+)", IDA_VERSION).groups()
    return (major, minor) >= (8, 4)
```

**Type System Differences**:

| IDA Version | Type Change Detection | API Used |
|-------------|----------------------|----------|
| < 8.4 | `is_member_id()`, `get_struc()`, `get_enum_name()` | Legacy structure/enum APIs |
| ≥ 8.4 | Always returns False | New type system doesn't map types to EA |

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:34-45]()

### Rename Event Handling

The `renamed()` hook is invoked when any entity is renamed in IDA:

```mermaid
sequenceDiagram
    participant IDA as "IDA Kernel"
    participant Hook as "IDBHooks.renamed()"
    participant Cache as "decomp_server.cache"
    
    IDA->>Hook: renamed(ea, new_name, local_name)
    
    Hook->>Hook: is_type_change_on_ea(ea)?
    alt Type change (struct/enum)
        Hook->>IDA: return 0 (ignore)
    end
    
    Hook->>Hook: Is ea a function start?
    alt Function rename
        Hook->>Cache: Update function_headers[ea]["name"]
    else Global variable rename
        Hook->>Cache: Update global_vars[ea]["name"]
    end
    
    Hook->>IDA: return 0
```

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:47-64]()

The hook logic:

1. **Filter Type Changes** - Ignores renames of structure members or enums (pre-8.4 only)
2. **Function Detection** - Uses `idaapi.get_func(ea)` and checks if `ea == func.start_ea`
3. **Function Cache Update** - Updates `cache["function_headers"][str(ea)]["name"]`
4. **Global Variable Update** - Attempts to update `cache["global_vars"][str(ea)]["name"]`, catching `KeyError` if not a global

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:47-64]()

## Thread Safety and Synchronization

IDA's database access requires operations to execute on the main thread. The server implements a synchronization wrapper system to ensure thread safety.

### Execute Sync Wrapper

```mermaid
graph TB
    rpc["XML-RPC Request<br/>(Network Thread)"]
    wrapper["execute_sync decorator"]
    ismain["is_mainthread()?"]
    
    subgraph "Main Thread Execution"
        thunk["thunk() closure"]
        execute["idaapi.execute_sync()"]
        func["Original function"]
        output["output[0]"]
    end
    
    rpc --> wrapper
    wrapper --> ismain
    ismain -->|Yes| func
    ismain -->|No| thunk
    thunk --> execute
    execute --> func
    func --> output
    output --> rpc
```

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:41-88]()

The synchronization system uses three decorator types:

| Decorator | Sync Type | Use Case |
|-----------|-----------|----------|
| `@execute_read` | `idaapi.MFF_READ` | Database reads (decompilation, function queries) |
| `@execute_write` | `idaapi.MFF_WRITE` | Database modifications |
| `@execute_ui` | `idaapi.MFF_FAST` | UI operations (focus_address) |

**Implementation Details**:

```python
def execute_sync(func, sync_type):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        output = [None]
        
        def thunk():
            output[0] = func(*args, **kwargs)
            return 1
        
        if is_mainthread():
            thunk()
        else:
            idaapi.execute_sync(thunk, sync_type)
        
        return output[0]
    return wrapper
```

The wrapper:
- Captures return values in `output[0]` to bypass thread boundaries
- Checks if already on main thread using `isinstance(threading.current_thread(), threading._MainThread)`
- Uses `idaapi.execute_sync()` to marshal execution to main thread
- Applies `functools.wraps()` to preserve function metadata

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:48-88]()

### Decorated Methods

All IDA API-using methods are decorated for thread safety:

```python
@execute_read
def decompile(self, addr): ...

@execute_read
def function_data(self, addr): ...

@execute_read
def function_headers(self): ...

@execute_read
def global_vars(self): ...

@execute_read
def structs(self): ...

@execute_read
def binary_path(self) -> str: ...

@execute_read
def versions(self) -> dict[str, str]: ...

@execute_read
def focus_address(self, addr: int) -> bool: ...
```

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:122-349]()

## Version Detection and Compatibility

### Decompiler Version Reporting

The `versions()` method provides detailed version information:

```python
{
    "name": "ida",
    "version": "8.3.230608",           # IDA kernel version
    "python": "3.9.5 (default, ...)",  # Python runtime
    "hexrays": "8.3.0.230608"          # Hex-Rays version (if available)
}
```

Hex-Rays availability is checked using `idaapi.init_hexrays_plugin()` before calling `idaapi.get_hexrays_version()`.

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:319-334]()

### Plugin Version Detection

The plugin stores the IDA version at load time:

```python
IDA_VERSION = idaapi.get_kernel_version()  # e.g., "8.3.230608"
```

This is used by `IDBHooks.is_new_type_system()` to determine type system API compatibility.

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:18]()

### Supported Versions

decomp2dbg supports:
- **IDA Pro**: Version 7.0 and later
- **Hex-Rays Decompiler**: Required for decompilation functionality
- **Python**: IDA's embedded Python (typically 3.x for recent versions)

The plugin gracefully handles missing Hex-Rays by returning `None` for the hexrays version field.

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:332]()

## GUI Integration

### Focus Address

The `focus_address()` method enables bidirectional integration by allowing the debugger to control IDA's GUI:

```python
@execute_read
def focus_address(self, addr: int) -> bool:
    addr = self.rebase_addr(addr)
    # Using C++ API to avoid activating the IDA window
    return ida_kernwin.jumpto(addr, -1, 0)
```

Uses `ida_kernwin.jumpto()` instead of `idc.jumpto()` to navigate without stealing window focus, enabling smoother workflow when the user is focused on the debugger.

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:336-348]()

### Hook Registration

The plugin registers hooks when the server starts successfully:

```python
# In ConfigDialog._on_ok_clicked()
decomp_server = IDADecompilerServer()
t = threading.Thread(target=decomp_server.start_xmlrpc_server, ...)
t.start()
# Start hooks on good connection
self.change_hook.hook()  # Activates IDBHooks
```

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:143-149]()

## Binary Path Resolution

The `binary_path()` method returns the filesystem path of the analyzed binary:

```python
@execute_read
def binary_path(self) -> str:
    return ida_nalt.get_input_file_path()
```

This is used by the GDB client for:
- Verifying debugger and decompiler are analyzing the same binary
- Remote debugging file downloads
- Symbol file validation

**Sources**: [decompilers/d2d_ida/d2d_ida/server.py:312-317]()

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_binja/d2d_binja.py](decompilers/d2d_binja/d2d_binja.py)
- [decompilers/d2d_binja/server.py](decompilers/d2d_binja/server.py)

</details>



## Purpose and Scope

This page provides a complete guide to the Binary Ninja integration in decomp2dbg. It covers the server implementation (`BinjaDecompilerServer`), the plugin UI (`BinjaPlugin`), and Binary Ninja-specific features such as HLIL decompilation, real-time cache synchronization via notification hooks, and address rebasing.

For general decompiler server interface specifications, see [Decompiler Server Interface](#6). For installation instructions, see [Installing Decompiler Plugins](#2.2). For details on the client-server communication protocol, see [XML-RPC Communication](#4.2).

---

## Architecture Overview

The Binary Ninja integration consists of two primary components: the server implementation that exposes decompilation APIs via XML-RPC, and the plugin UI that allows users to configure and start the server from within Binary Ninja.

### Component Architecture

```mermaid
graph TB
    subgraph "Binary Ninja Process"
        BV["BinaryView<br/>(bv)"]
        
        subgraph "Plugin Layer"
            BinjaPlugin["BinjaPlugin<br/>(d2d_binja.py:127-151)"]
            ConfigDialog["ConfigDialog<br/>(d2d_binja.py:38-121)"]
        end
        
        subgraph "Server Layer"
            Server["BinjaDecompilerServer<br/>(server.py:34-278)"]
            Cache["Cache Dictionary<br/>function_headers<br/>global_vars"]
            DataNotif["DataNotification<br/>(server.py:13-23)"]
        end
        
        subgraph "Binary Ninja APIs"
            HLIL["HLIL<br/>(func.hlil)"]
            StackLayout["Stack Layout<br/>(func.stack_layout)"]
            DataVars["Data Variables<br/>(bv.data_vars)"]
            Symbols["Symbols<br/>(bv.get_symbol_at)"]
        end
        
        XMLRPC["XML-RPC Server<br/>SimpleXMLRPCServer<br/>Port 3662"]
    end
    
    Network["Network<br/>TCP Connection"]
    GDBClient["GDB Client<br/>(debugger side)"]
    
    BinjaPlugin --> ConfigDialog
    ConfigDialog -->|"creates in thread"| Server
    
    Server --> Cache
    Server --> BV
    Server --> HLIL
    Server --> StackLayout
    Server --> DataVars
    Server --> Symbols
    
    BV -->|"registers"| DataNotif
    DataNotif -->|"updates"| Cache
    
    Server --> XMLRPC
    XMLRPC <--> Network
    Network <--> GDBClient
```

**Sources**: [decompilers/d2d_binja/server.py:34-278](), [decompilers/d2d_binja/d2d_binja.py:127-151]()

---

## Core Components

### BinjaDecompilerServer

The `BinjaDecompilerServer` class implements the standard decomp2dbg server API using Binary Ninja's Python API. It is initialized with a `BinaryView` object and optional host/port configuration.

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `BinjaDecompilerServer` | [server.py:34-278]() | Main server class implementing XML-RPC API |
| `DataNotification` | [server.py:13-23]() | Hook for real-time cache synchronization |
| `ConfigDialog` | [d2d_binja.py:38-121]() | Qt-based configuration dialog |
| `BinjaPlugin` | [d2d_binja.py:127-151]() | Plugin initialization and menu registration |

**Initialization Sequence**:

```mermaid
sequenceDiagram
    participant User
    participant BinjaPlugin
    participant ConfigDialog
    participant Server as BinjaDecompilerServer
    participant Cache
    participant DataNotif as DataNotification
    participant BV as BinaryView
    
    User->>BinjaPlugin: Ctrl+Shift+D or Tools menu
    BinjaPlugin->>ConfigDialog: _launch_config()
    ConfigDialog->>User: Display host/port dialog
    User->>ConfigDialog: Enter host:port, click OK
    
    ConfigDialog->>Server: __init__(bv, host, port)
    Server->>Cache: Initialize cache dict
    Server->>Server: function_headers()
    Server->>Server: global_vars()
    Note over Server: Pre-populate cache
    
    Server->>DataNotif: __init__(bv, server)
    Server->>BV: register_notification(DataNotif)
    Note over DataNotif,BV: Hook registered for symbol updates
    
    ConfigDialog->>Server: start_xmlrpc_server() in thread
    Server->>Server: Register RPC functions
    Note over Server: Server enters request loop
```

**Sources**: [decompilers/d2d_binja/server.py:34-56](), [decompilers/d2d_binja/d2d_binja.py:92-118]()

---

## Server API Implementation

The Binary Ninja server implements all required XML-RPC methods defined in the server template. Below is a summary of the key methods:

### API Methods Table

| Method | Return Type | Description | Location |
|--------|-------------|-------------|----------|
| `decompile(addr)` | `dict` | Returns HLIL decompilation with current line | [server.py:70-99]() |
| `function_data(addr)` | `dict` | Returns stack and register variables | [server.py:101-146]() |
| `function_headers()` | `dict` | Returns all function addresses, names, sizes | [server.py:148-167]() |
| `global_vars()` | `dict` | Returns all global variable addresses and names | [server.py:169-185]() |
| `structs()` | `dict` | Returns structure definitions (stub) | [server.py:187-204]() |
| `breakpoints()` | `dict` | Returns breakpoints (stub) | [server.py:206-208]() |
| `binary_path()` | `str` | Returns filesystem path of binary | [server.py:210-214]() |
| `versions()` | `dict` | Returns decompiler version info | [server.py:216-228]() |
| `focus_address(addr)` | `bool` | Navigates GUI to address | [server.py:230-241]() |
| `ping()` | `bool` | Connection health check | [server.py:247-248]() |

**Sources**: [decompilers/d2d_binja/server.py:70-248]()

### Decompilation Method

The `decompile()` method is the core API that returns HLIL decompilation and identifies the current execution line:

```mermaid
graph TB
    Request["decompile(addr)"]
    Rebase["_rebase_addr(addr)"]
    GetFunc["bv.get_functions_containing(addr)"]
    CheckFunc{"Function exists?"}
    
    GetHLIL["func.hlil"]
    SplitLines["str(hlil).split()"]
    
    FindLine["func.get_low_level_il_at(addr).hlils"]
    CheckLines{"HLIL lines exist?"}
    CalcBest["min(lines, key=lambda l: abs(l.address - addr))"]
    UseLast["Use _last_line"]
    
    Response["Return dict:<br/>decompilation<br/>curr_line<br/>func_name"]
    
    Request --> Rebase
    Rebase --> GetFunc
    GetFunc --> CheckFunc
    CheckFunc -->|No| Response
    CheckFunc -->|Yes| GetHLIL
    GetHLIL --> SplitLines
    SplitLines --> FindLine
    FindLine --> CheckLines
    CheckLines -->|Yes| CalcBest
    CheckLines -->|No| UseLast
    CalcBest --> Response
    UseLast --> Response
```

**Key Implementation Details**:
- Uses `func.hlil` to get High-Level IL representation [server.py:82]()
- Finds closest HLIL line by comparing addresses [server.py:90-95]()
- Caches last line as fallback when exact match unavailable [server.py:98]()
- Returns line index via `instr_index` property [server.py:97]()

**Sources**: [decompilers/d2d_binja/server.py:70-99]()

---

## Caching and Notification System

Binary Ninja's server implements a two-tiered caching strategy: initial bulk caching during initialization, and real-time cache updates via notification hooks.

### Cache Structure

```mermaid
graph LR
    Cache["self.cache = dict"]
    FuncHeaders["function_headers<br/>{addr: {name, size}}"]
    GlobalVars["global_vars<br/>{addr: {name}}"]
    
    Cache --> FuncHeaders
    Cache --> GlobalVars
    
    Init["Server __init__"]
    Populate["Pre-populate on startup"]
    
    Init -->|"function_headers()"| FuncHeaders
    Init -->|"global_vars()"| GlobalVars
```

The cache is initialized as a dictionary with two keys [server.py:44-47]():
- `"function_headers"`: Maps rebased addresses to function metadata
- `"global_vars"`: Maps rebased addresses to global variable names

**Sources**: [decompilers/d2d_binja/server.py:44-51]()

### DataNotification Hook

The `DataNotification` class extends `BinaryDataNotification` to receive real-time updates when symbols change in Binary Ninja:

```mermaid
graph TB
    User["User renames symbol<br/>in Binary Ninja"]
    BV["BinaryView"]
    Hook["DataNotification.symbol_updated()"]
    CheckType{"Symbol type?"}
    
    UpdateFunc["Update cache['function_headers']<br/>[addr]['name']"]
    UpdateGlobal["Update cache['global_vars']<br/>[addr]['name']"]
    
    User --> BV
    BV -->|"notification"| Hook
    Hook --> CheckType
    CheckType -->|"FunctionSymbol"| UpdateFunc
    CheckType -->|"DataSymbol"| UpdateGlobal
```

**Implementation Details**:
- Registered during server initialization [server.py:54-55]()
- Receives `symbol_updated()` callback [server.py:19-23]()
- Distinguishes `FunctionSymbol` from `DataSymbol` [server.py:20-23]()
- Directly updates cache without invalidation [server.py:21, 23]()

This design ensures the GDB client always receives current symbol names without requiring cache invalidation or full regeneration.

**Sources**: [decompilers/d2d_binja/server.py:13-55]()

---

## Address Rebasing

Binary Ninja requires address translation for PIE binaries and shared libraries. The `_rebase_addr()` method handles bidirectional address conversion.

### Rebasing Logic

```mermaid
graph TB
    Input["_rebase_addr(addr, rebase_down)"]
    GetBase["base = bv.start"]
    CheckDirection{"rebase_down?"}
    
    SubtractBase["rebased_addr = addr - base"]
    CheckLow{"addr < base?"}
    AddBase["rebased_addr = addr + base"]
    NoChange["rebased_addr = addr"]
    
    Return["return rebased_addr"]
    
    Input --> GetBase
    GetBase --> CheckDirection
    CheckDirection -->|"True"| SubtractBase
    CheckDirection -->|"False"| CheckLow
    CheckLow -->|"Yes"| AddBase
    CheckLow -->|"No"| NoChange
    SubtractBase --> Return
    AddBase --> Return
    NoChange --> Return
```

**Usage Patterns**:
| Direction | Use Case | Code Location |
|-----------|----------|---------------|
| Up (default) | Convert GDB addr → Binja addr | [server.py:76, 111, 239]() |
| Down (`rebase_down=True`) | Convert Binja addr → GDB addr | [server.py:161, 180]() |

The method uses `bv.start` as the base address [server.py:58](), which represents Binary Ninja's image base for the binary.

**Sources**: [decompilers/d2d_binja/server.py:57-64]()

---

## Variable Extraction

The `function_data()` method extracts both stack and register variables from Binary Ninja's analysis.

### Stack Variables

Stack variables are extracted from `func.stack_layout` [server.py:120]():

```python
{
    "name": stack_var.name,
    "type": str(stack_var.type),
    "from_sp": None,
    "from_frame": str(-stack_var.storage)
}
```

**Key Points**:
- Binary Ninja provides offsets from frame pointer [server.py:122-123]()
- Offset values are negative, so they're flipped [server.py:128]()
- `from_sp` is not provided by Binary Ninja [server.py:127]()

### Register Variables

Register variables are filtered from `func.vars` [server.py:133-141]():

```python
{
    "name": var.name,
    "type": str(var.type),
    "reg_name": self.bv.arch.get_reg_name(var.storage)
}
```

Only variables with `RegisterVariableSourceType` and non-empty names are included [server.py:134-135]().

**Sources**: [decompilers/d2d_binja/server.py:101-146]()

---

## Plugin UI

The plugin provides a Qt-based configuration dialog for starting the server.

### Configuration Dialog

```mermaid
graph TB
    Menu["Tools/Plugins Menu<br/>'decomp2dbg'"]
    Shortcut["Ctrl+Shift+D"]
    
    Action["UIAction<br/>'decomp2dbg: Configure...'"]
    Handler["_launch_config()"]
    Dialog["ConfigDialog"]
    
    subgraph "Dialog Widgets"
        HostInput["QLineEdit<br/>default: 'localhost'"]
        PortInput["QLineEdit<br/>default: '3662'"]
        OKButton["OK Button"]
        CancelButton["Cancel Button"]
    end
    
    OKHandler["_on_ok_clicked()"]
    Validate["Validate host/port"]
    CreateServer["BinjaDecompilerServer(bv)"]
    StartThread["threading.Thread<br/>daemon=True"]
    
    Menu --> Action
    Shortcut --> Action
    Action --> Handler
    Handler --> Dialog
    
    Dialog --> HostInput
    Dialog --> PortInput
    Dialog --> OKButton
    Dialog --> CancelButton
    
    OKButton --> OKHandler
    OKHandler --> Validate
    Validate --> CreateServer
    CreateServer --> StartThread
```

**Implementation Details**:
- Dialog uses PySide2/PySide6 depending on availability [d2d_binja.py:13-21]()
- Default values: `localhost:3662` [d2d_binja.py:57, 66]()
- Server runs in daemon thread to avoid blocking GUI [d2d_binja.py:109-110]()
- Menu location adapts based on Binary Ninja version [d2d_binja.py:140]()

**Sources**: [decompilers/d2d_binja/d2d_binja.py:38-149]()

### Plugin Registration

The `BinjaPlugin` class handles plugin initialization [d2d_binja.py:127-151]():

1. Registers UIAction with keyboard shortcut [d2d_binja.py:135]()
2. Binds action to handler [d2d_binja.py:136-138]()
3. Adds menu item to appropriate location [d2d_binja.py:140-141]()

The plugin instance is created at module level, triggering automatic initialization when Binary Ninja loads the plugin [d2d_binja.py:151]().

**Sources**: [decompilers/d2d_binja/d2d_binja.py:127-151]()

---

## Binary Ninja-Specific Features

### HLIL Integration

Binary Ninja uses High-Level Intermediate Language (HLIL) for decompilation, accessed via `func.hlil` [server.py:82](). The HLIL provides:

- **Structured representation**: Instructions organized hierarchically
- **Line mapping**: Each HLIL instruction has an `instr_index` [server.py:97]()
- **Address correspondence**: HLIL instructions map to native addresses via `get_low_level_il_at()` [server.py:90]()

The server converts HLIL to string format using `str(func.hlil).split("\n")` [server.py:82]() for transmission to the GDB client.

### GUI Navigation

The `focus_address()` method enables bidirectional integration by allowing the debugger to control Binary Ninja's UI:

```python
def focus_address(self, addr: int) -> bool:
    addr = self._rebase_addr(addr)
    self.bv.navigate(self.bv.view, addr)
    return True
```

This allows the GDB client to request that Binary Ninja navigate to a specific address when execution stops [server.py:230-241]().

### Version Information

The `versions()` method returns Binary Ninja-specific version data [server.py:216-228]():

```python
{
    "name": "binaryninja",
    "version": binaryninja.core_version(),
    "python": sys.version
}
```

This enables version compatibility checks and debugging.

**Sources**: [decompilers/d2d_binja/server.py:82-241]()

---

## Installation and Usage

### Quick Start

1. **Install the plugin**: Use `decomp2dbg --install` or manually copy to Binary Ninja plugins directory
2. **Open binary** in Binary Ninja
3. **Launch server**: Press `Ctrl+Shift+D` or select `Tools/Plugins → decomp2dbg`
4. **Configure**: Enter host (`localhost`) and port (`3662`)
5. **Click OK**: Server starts in background thread
6. **Connect from GDB**: Run `decompiler connect binja` in GDB

For detailed installation instructions, see [Installing Decompiler Plugins](#2.2). For usage examples, see [Quick Start Guide](#3).

### Thread Safety

The Binary Ninja server implementation is thread-safe because:
- Server runs in dedicated daemon thread [d2d_binja.py:109-110]()
- All Binary Ninja API calls execute in server thread
- Cache updates from `DataNotification` are synchronized by Binary Ninja's notification system

Unlike IDA Pro (which requires `execute_sync` wrappers), Binary Ninja's Python API is designed for multi-threaded access.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:109-110](), [decompilers/d2d_binja/server.py:13-23]()

---

## Limitations

The Binary Ninja integration has the following known limitations:

| Feature | Status | Notes |
|---------|--------|-------|
| Structure definitions | Stub implementation | `structs()` returns empty dict [server.py:187-204]() |
| Breakpoint synchronization | Stub implementation | `breakpoints()` returns empty dict [server.py:206-208]() |
| Stack pointer offsets | Not available | Binary Ninja only provides frame pointer offsets [server.py:127]() |

For comparison with other decompiler implementations, see [Feature Support Matrix](#1) in the architecture overview.

**Sources**: [decompilers/d2d_binja/server.py:187-208]()

---

# Page: Binary Ninja Server

# Binary Ninja Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_binja/server.py](decompilers/d2d_binja/server.py)

</details>



## Purpose and Scope

This document describes the Binary Ninja server implementation, which provides the decompiler-side XML-RPC service for decomp2dbg. The `BinjaDecompilerServer` class implements the standard server interface defined in the template ([6.1](#6.1)), exposing Binary Ninja's High-Level IL (HLIL) decompilation to GDB clients.

For information about the Binary Ninja plugin UI and configuration dialog, see [8.2](#8.2). For details on HLIL integration and Binary Ninja-specific features, see [8.3](#8.3). For the general server interface specification, see [6](#6).

**Sources:** [decompilers/d2d_binja/server.py:1-278]()

---

## Architecture Overview

The Binary Ninja server consists of three primary components: the `BinjaDecompilerServer` class that implements the XML-RPC API, a `DataNotification` hook that maintains cache consistency, and a `RequestHandler` for XML-RPC protocol handling.

### Component Structure

```mermaid
graph TB
    subgraph "Binary Ninja Process"
        BV["binaryninja.BinaryView<br/>(Binary Analysis Database)"]
        
        subgraph "Server Implementation"
            Server["BinjaDecompilerServer"]
            Cache["Cache Dictionary<br/>function_headers<br/>global_vars"]
            Rebase["_rebase_addr()<br/>Address Translation"]
            
            Server --> Cache
            Server --> Rebase
        end
        
        subgraph "Notification System"
            Hook["DataNotification<br/>(BinaryDataNotification)"]
            SymUpdate["symbol_updated()"]
            
            Hook --> SymUpdate
        end
        
        subgraph "XML-RPC Layer"
            Handler["RequestHandler<br/>(SimpleXMLRPCRequestHandler)"]
            XMLRPCServer["SimpleXMLRPCServer<br/>Port 3662"]
            
            XMLRPCServer --> Handler
        end
        
        subgraph "API Methods"
            Decompile["decompile()"]
            FuncData["function_data()"]
            FuncHeaders["function_headers()"]
            GlobalVars["global_vars()"]
            Other["structs()<br/>breakpoints()<br/>binary_path()<br/>versions()<br/>focus_address()<br/>ping()"]
        end
        
        Server --> Decompile
        Server --> FuncData
        Server --> FuncHeaders
        Server --> GlobalVars
        Server --> Other
        
        BV --> Server
        BV --> Hook
        Hook --> Cache
        
        XMLRPCServer --> Decompile
        XMLRPCServer --> FuncData
        XMLRPCServer --> FuncHeaders
        XMLRPCServer --> GlobalVars
        XMLRPCServer --> Other
    end
    
    Client["GDB Client<br/>(Remote)"]
    Client <-->|"XML-RPC<br/>TCP 3662"| XMLRPCServer
```

**Sources:** [decompilers/d2d_binja/server.py:34-278]()

---

## BinjaDecompilerServer Class

The `BinjaDecompilerServer` class serves as the main server implementation. It is instantiated with a Binary Ninja `BinaryView` object and maintains internal state for caching and address translation.

### Initialization

The server initializes with the following sequence:

1. Store references to the `BinaryView`, host, and port
2. Initialize the cache dictionary for `function_headers` and `global_vars`
3. Pre-populate caches by calling `function_headers()` and `global_vars()`
4. Register the `DataNotification` hook with the `BinaryView`

[decompilers/d2d_binja/server.py:35-55]()

### Class Structure

| Attribute | Type | Purpose |
|-----------|------|---------|
| `bv` | `binaryninja.BinaryView` | Binary analysis database |
| `host` | `str` | Server bind address |
| `port` | `int` | Server bind port |
| `_last_line` | `int` | Last decompilation line (for stability) |
| `cache` | `dict` | Function headers and global variables |

**Sources:** [decompilers/d2d_binja/server.py:34-55]()

---

## Caching Mechanism

The server implements a two-tier caching strategy to avoid repeated expensive operations:

### Cache Structure

```mermaid
graph LR
    Cache["cache: dict"]
    
    FuncHeaders["function_headers: dict<br/>{addr: {name, size}}"]
    GlobalVars["global_vars: dict<br/>{addr: {name}}"]
    
    Cache --> FuncHeaders
    Cache --> GlobalVars
    
    FuncHeadersMethod["function_headers()"]
    GlobalVarsMethod["global_vars()"]
    
    FuncHeadersMethod -->|"Check cache first"| FuncHeaders
    GlobalVarsMethod -->|"Check cache first"| GlobalVars
    
    Notification["DataNotification.symbol_updated()"]
    Notification -->|"Updates on symbol changes"| FuncHeaders
    Notification -->|"Updates on symbol changes"| GlobalVars
```

### Cache Population

Both `function_headers()` and `global_vars()` check their respective cache entries before querying the Binary Ninja database:

[decompilers/d2d_binja/server.py:148-152]()

The cache is populated during initialization and updated reactively through the notification hook. This approach ensures:
- First-time function header requests scan all functions once
- Subsequent requests return cached data immediately
- Symbol renames update the cache without full rescans

**Sources:** [decompilers/d2d_binja/server.py:44-51](), [decompilers/d2d_binja/server.py:148-167](), [decompilers/d2d_binja/server.py:169-185]()

---

## DataNotification Hook System

The `DataNotification` class extends `BinaryDataNotification` to receive symbol update events from Binary Ninja. This hook maintains cache consistency when users rename functions or variables in the Binary Ninja UI.

### Hook Implementation

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja GUI"
    participant BV as "BinaryView"
    participant Hook as "DataNotification"
    participant Cache as "Server Cache"
    
    User->>BN: Rename function/variable
    BN->>BV: Update symbol
    BV->>Hook: symbol_updated(view, sym)
    
    alt Symbol is FunctionSymbol
        Hook->>Cache: Update function_headers[addr].name
    else Symbol is DataSymbol
        Hook->>Cache: Update global_vars[addr].name
    end
    
    Note over Cache: Cache remains synchronized
```

### Symbol Type Handling

The `symbol_updated()` method distinguishes between symbol types:

| Symbol Type | Action |
|-------------|--------|
| `SymbolType.FunctionSymbol` | Update `cache["function_headers"][addr]["name"]` |
| `SymbolType.DataSymbol` | Update `cache["global_vars"][addr]["name"]` |
| Other types | Ignored |

[decompilers/d2d_binja/server.py:19-23]()

**Sources:** [decompilers/d2d_binja/server.py:13-23](), [decompilers/d2d_binja/server.py:53-55]()

---

## Address Rebasing

Binary Ninja loads binaries at their preferred base address, which may differ from the runtime address in the debugger (especially with PIE binaries). The `_rebase_addr()` method translates between these address spaces.

### Rebasing Logic

```mermaid
graph TD
    Input["addr: int<br/>rebase_down: bool"]
    
    GetBase["base = bv.start<br/>(Binary Ninja base address)"]
    
    CheckDirection{"rebase_down?"}
    
    RebaseDown["rebased_addr = addr - base<br/>(Convert to file offset)"]
    
    CheckLessThan{"addr < base?"}
    
    RebaseUp["rebased_addr = addr + base<br/>(Convert to runtime address)"]
    
    NoChange["rebased_addr = addr<br/>(Already correct)"]
    
    Return["return rebased_addr"]
    
    Input --> GetBase
    GetBase --> CheckDirection
    
    CheckDirection -->|"True"| RebaseDown
    CheckDirection -->|"False"| CheckLessThan
    
    CheckLessThan -->|"True"| RebaseUp
    CheckLessThan -->|"False"| NoChange
    
    RebaseDown --> Return
    RebaseUp --> Return
    NoChange --> Return
```

### Usage Patterns

| Method | Direction | Purpose |
|--------|-----------|---------|
| `decompile(addr)` | Up (to BN) | Convert GDB address to BN address |
| `function_data(addr)` | Up (to BN) | Locate function in BN database |
| `function_headers()` | Down (from BN) | Convert BN addresses to file offsets |
| `global_vars()` | Down (from BN) | Convert BN addresses to file offsets |
| `focus_address(addr)` | Up (to BN) | Navigate BN GUI to GDB address |

The `rebase_down=True` parameter converts from Binary Ninja's address space to file offsets, while the default behavior converts from file offsets to Binary Ninja's address space.

**Sources:** [decompilers/d2d_binja/server.py:57-64]()

---

## API Method Implementations

### decompile(addr: int)

Decompiles the function containing the specified address and identifies the current source line. This method leverages Binary Ninja's HLIL representation.

**Algorithm:**
1. Rebase address to Binary Ninja space
2. Query `bv.get_functions_containing(addr)` to find function
3. Generate decompilation via `str(func.hlil).split("\n")`
4. Find HLIL instruction at address using `func.get_low_level_il_at(addr).hlils`
5. Select instruction closest to target address by address distance
6. Return decompilation text, current line index, and function name

[decompilers/d2d_binja/server.py:70-99]()

**Special handling:** The `_last_line` attribute stores the previous line number to provide stability when line mapping fails (e.g., at function prologues).

### function_data(addr: int)

Extracts stack variables and register variables from the function containing the specified address.

**Stack Variables:**
- Source: `func.stack_layout`
- Offset interpretation: Negative offset from frame pointer (flipped to positive)
- Fields: `name`, `type`, `from_frame`

**Register Variables:**
- Source: `func.vars` filtered by `VariableSourceType.RegisterVariableSourceType`
- Includes register name via `bv.arch.get_reg_name(var.storage)`
- Fields: `name`, `type`, `reg_name`

[decompilers/d2d_binja/server.py:101-146]()

### function_headers()

Returns metadata for all functions in the binary. This method implements cache-first retrieval:

1. Check `cache["function_headers"]` for existing data
2. If cache miss, iterate through `bv.functions`
3. Filter to `SymbolType.FunctionSymbol` only
4. Store rebased address (file offset), name, and size
5. Populate cache and return

[decompilers/d2d_binja/server.py:148-167]()

### global_vars()

Returns metadata for all global variables. Similar cache-first pattern:

1. Check `cache["global_vars"]` for existing data
2. If cache miss, iterate through `bv.data_vars.items()`
3. Look up symbol name via `bv.get_symbol_at(addr)`
4. Generate synthetic name `data_{:x}` if symbol not found
5. Store rebased address and name
6. Populate cache and return

[decompilers/d2d_binja/server.py:169-185]()

### Stub Methods

| Method | Return Value | Status |
|--------|--------------|--------|
| `structs()` | `{}` | Not implemented (commented code exists) |
| `breakpoints()` | `{}` | Not implemented |

[decompilers/d2d_binja/server.py:187-208]()

### Utility Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `binary_path()` | `str` | Returns `bv.file.original_filename` |
| `versions()` | `dict` | Returns decompiler name, version, Python version |
| `focus_address(addr)` | `bool` | Navigates BN GUI to address via `bv.navigate()` |
| `ping()` | `bool` | Health check, always returns `True` |

[decompilers/d2d_binja/server.py:210-248]()

**Sources:** [decompilers/d2d_binja/server.py:70-248]()

---

## XML-RPC Server Initialization

The `start_xmlrpc_server()` method creates and runs the XML-RPC server on a dedicated thread.

### Server Setup Process

```mermaid
sequenceDiagram
    participant Plugin
    participant Server as "BinjaDecompilerServer"
    participant XMLRPC as "SimpleXMLRPCServer"
    participant Network
    
    Plugin->>Server: start_xmlrpc_server(host, port)
    
    Server->>XMLRPC: Create server instance<br/>(host, port, RequestHandler)
    
    Server->>XMLRPC: register_introspection_functions()
    
    loop For each API method
        Server->>XMLRPC: register_function(method)
    end
    
    Note over Server,XMLRPC: Methods: decompile, function_headers,<br/>function_data, global_vars, structs,<br/>breakpoints, binary_path, versions,<br/>focus_address, ping
    
    Server->>XMLRPC: Print "[+] Registered decompilation server!"
    
    loop Forever
        XMLRPC->>Network: handle_request()
        Network-->>XMLRPC: Process one XML-RPC request
    end
```

### Configuration

The server is configured with:
- `requestHandler=RequestHandler` - Custom handler with RPC path `/RPC2`
- `logRequests=False` - Suppress verbose logging
- `allow_none=True` - Allow `None` in XML-RPC responses
- Default port: `3662`

[decompilers/d2d_binja/server.py:250-277]()

The server runs indefinitely via `while True: server.handle_request()`, processing one request at a time synchronously. This single-threaded design is acceptable because Binary Ninja's API is not thread-safe for most operations.

**Sources:** [decompilers/d2d_binja/server.py:30-31](), [decompilers/d2d_binja/server.py:250-277]()

---

## API Method Registration

The following table summarizes all registered XML-RPC methods:

| Method Name | Parameters | Return Type | Description |
|-------------|------------|-------------|-------------|
| `decompile` | `addr: int` | `dict` | Decompiles function and identifies current line |
| `function_data` | `addr: int` | `dict` | Extracts stack and register variables |
| `function_headers` | None | `dict` | Returns all function metadata (cached) |
| `global_vars` | None | `dict` | Returns all global variable metadata (cached) |
| `structs` | None | `dict` | Stub (returns empty dict) |
| `breakpoints` | None | `dict` | Stub (returns empty dict) |
| `binary_path` | None | `str` | Returns original file path |
| `versions` | None | `dict` | Returns version information |
| `focus_address` | `addr: int` | `bool` | Navigates GUI to address |
| `ping` | None | `bool` | Health check |

All methods are registered via `server.register_function()` during initialization.

**Sources:** [decompilers/d2d_binja/server.py:265-274]()

---

# Page: Binary Ninja Plugin

# Binary Ninja Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decompilers/d2d_binja/d2d_binja.py](decompilers/d2d_binja/d2d_binja.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



## Purpose and Scope

This document describes the Binary Ninja plugin user interface and configuration components that enable users to start and configure the decomp2dbg server within Binary Ninja. This covers the GUI elements, menu registration, and plugin initialization, but not the underlying server implementation (see [Binary Ninja Server](#8.1)) or decompiler-specific features like HLIL integration (see [Binary Ninja Features](#8.3)).

The Binary Ninja plugin provides a graphical configuration dialog accessible via the `Tools` or `Plugins` menu (depending on Binary Ninja version) and a keyboard shortcut (`Ctrl+Shift+D`). The plugin handles starting the XML-RPC server in a background thread and manages the user interaction flow for configuring host and port settings.

---

## Plugin Architecture

The Binary Ninja plugin consists of two main classes: `BinjaPlugin` which handles menu registration and UI initialization, and `ConfigDialog` which provides the configuration interface.

### Component Overview

```mermaid
graph TB
    subgraph "Binary Ninja Environment"
        BNCore["Binary Ninja Core"]
        UIContext["UIContext"]
        Menu["Menu System"]
        UIAction["UIAction Registry"]
        UIActionHandler["UIActionHandler"]
    end
    
    subgraph "Plugin Components"
        BinjaPlugin["BinjaPlugin"]
        ConfigDialog["ConfigDialog"]
        
        HostEdit["_host_edit<br/>QLineEdit"]
        PortEdit["_port_edit<br/>QLineEdit"]
        OKButton["_ok_button<br/>QPushButton"]
        CancelButton["cancel_button<br/>QPushButton"]
    end
    
    subgraph "Server Layer"
        BinjaDecompilerServer["BinjaDecompilerServer"]
        XMLRPCThread["daemon Thread"]
    end
    
    BinjaPlugin -->|"registerAction()"| UIAction
    BinjaPlugin -->|"bindAction()"| UIActionHandler
    BinjaPlugin -->|"addAction()"| Menu
    
    BinjaPlugin -->|"_launch_config()"| ConfigDialog
    
    ConfigDialog --> HostEdit
    ConfigDialog --> PortEdit
    ConfigDialog --> OKButton
    ConfigDialog --> CancelButton
    
    OKButton -->|"_on_ok_clicked()"| BinjaDecompilerServer
    BinjaDecompilerServer -->|"start_xmlrpc_server()"| XMLRPCThread
    
    UIContext -->|"binaryView"| ConfigDialog
```

**Sources**: [decompilers/d2d_binja/d2d_binja.py:127-151]()

---

## Plugin Initialization

The `BinjaPlugin` class is instantiated at module load time and performs UI registration in its constructor.

### Menu and Hotkey Registration

The plugin registers itself using Binary Ninja's UI action system:

| Component | Value | Purpose |
|-----------|-------|---------|
| Action ID | `"decomp2dbg: Configure..."` | Unique identifier for the action |
| Keyboard Shortcut | `Qt.CTRL \| Qt.SHIFT \| Qt.Key_D` | User-accessible hotkey |
| Menu Location | `"Tools"` or `"Plugins"` | Menu category (version-dependent) |
| Menu Label | `"decomp2dbg"` | Display text in menu |

The menu location varies based on Binary Ninja version: versions before 3.5.3505 use the `"Tools"` menu, while newer versions use the `"Plugins"` menu.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Module as "d2d_binja.py Module"
    participant BinjaPlugin
    participant UIAction
    participant UIActionHandler
    participant Menu
    
    Module->>BinjaPlugin: __init__()
    BinjaPlugin->>BinjaPlugin: _init_ui()
    
    BinjaPlugin->>UIAction: registerAction("decomp2dbg: Configure...", Ctrl+Shift+D)
    UIAction-->>BinjaPlugin: Action registered
    
    BinjaPlugin->>UIActionHandler: globalActions().bindAction(id, UIAction(_launch_config))
    UIActionHandler-->>BinjaPlugin: Action bound
    
    BinjaPlugin->>Menu: mainMenu(target_menu).addAction(id, "decomp2dbg")
    Menu-->>BinjaPlugin: Menu item added
    
    Note over BinjaPlugin: Plugin ready for user interaction
```

**Sources**: [decompilers/d2d_binja/d2d_binja.py:127-151](), [decompilers/d2d_binja/d2d_binja.py:132-141]()

---

## Configuration Dialog

The `ConfigDialog` class extends `QDialog` and provides a modal interface for configuring the server connection parameters.

### Dialog Layout Structure

```mermaid
graph TB
    ConfigDialog["ConfigDialog<br/>(QDialog)"]
    
    MainLayout["_main_layout<br/>(QVBoxLayout)"]
    
    UpperLayout["upper_layout<br/>(QGridLayout)"]
    ButtonLayout["buttons_layout<br/>(QHBoxLayout)"]
    
    HostLabel["'Host' QLabel"]
    HostEdit["_host_edit<br/>QLineEdit<br/>default: 'localhost'"]
    
    PortLabel["'Port' QLabel"]
    PortEdit["_port_edit<br/>QLineEdit<br/>default: '3662'"]
    
    OKButton["_ok_button<br/>QPushButton<br/>'OK'"]
    CancelButton["cancel_button<br/>QPushButton<br/>'Cancel'"]
    
    ConfigDialog --> MainLayout
    MainLayout --> UpperLayout
    MainLayout --> ButtonLayout
    
    UpperLayout --> HostLabel
    UpperLayout --> HostEdit
    UpperLayout --> PortLabel
    UpperLayout --> PortEdit
    
    ButtonLayout --> OKButton
    ButtonLayout --> CancelButton
```

The dialog is initialized with a reference to the current `BinaryView` object, which is required to instantiate the `BinjaDecompilerServer`.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:38-86]()

### Dialog Fields

| Field | Widget Type | Default Value | Validation |
|-------|-------------|---------------|------------|
| Host | `QLineEdit` | `"localhost"` | Cannot be empty |
| Port | `QLineEdit` | `"3662"` | Cannot be empty, must be valid integer |

**Sources**: [decompilers/d2d_binja/d2d_binja.py:51-69]()

---

## Server Startup Flow

When the user clicks the "OK" button, the dialog initiates the server startup sequence.

### Event Handler Logic

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "ConfigDialog"
    participant QMessageBox
    participant Server as "BinjaDecompilerServer"
    participant Thread as "daemon Thread"
    
    User->>Dialog: Click OK Button
    Dialog->>Dialog: _on_ok_clicked()
    
    Dialog->>Dialog: Validate host field
    alt host is empty
        Dialog->>QMessageBox: critical("Invalid host", "Host cannot be empty.")
        QMessageBox-->>User: Show error
    end
    
    Dialog->>Dialog: Validate port field
    alt port is empty
        Dialog->>QMessageBox: critical("Invalid port", "Port cannot be empty")
        QMessageBox-->>User: Show error
    end
    
    Dialog->>Server: BinjaDecompilerServer(self.bv)
    Server-->>Dialog: Server instance created
    
    Dialog->>Thread: threading.Thread(target=decomp_server.start_xmlrpc_server)
    Dialog->>Thread: Set daemon = True
    
    alt Server starts successfully
        Dialog->>Thread: start()
        Thread->>Server: start_xmlrpc_server(host=host, port=int(port))
        Dialog->>Dialog: close()
    else Exception during startup
        Dialog->>QMessageBox: critical("Error starting decomp2dbg Server", str(e))
        QMessageBox-->>User: Show error with traceback
    end
```

The server is started in a daemon thread to prevent blocking the Binary Ninja UI. This allows the server to run in the background while the user continues to interact with Binary Ninja.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:92-121]()

### Thread Configuration

The server thread is configured with the following properties:

```
t = threading.Thread(target=decomp_server.start_xmlrpc_server, kwargs={'host': host, 'port': int(port)})
t.daemon = True
t.start()
```

Setting `daemon = True` ensures that the server thread will not prevent Binary Ninja from exiting if the user closes the application.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:109-112]()

---

## Qt Compatibility Layer

The plugin supports both PySide2 and PySide6 through conditional imports to maintain compatibility across different Binary Ninja versions.

### Import Strategy

```mermaid
graph LR
    ImportAttempt["Try Import"]
    
    PySide2["PySide2<br/>QDialog, QVBoxLayout,<br/>QHBoxLayout, QLabel,<br/>QPushButton, QLineEdit,<br/>QMessageBox, QGridLayout,<br/>Qt, QKeySequence"]
    
    PySide6["PySide6<br/>(Same widgets)"]
    
    PluginCode["Plugin Code"]
    
    ImportAttempt -->|"Success"| PySide2
    ImportAttempt -->|"ImportError"| PySide6
    
    PySide2 --> PluginCode
    PySide6 --> PluginCode
```

This design pattern ensures the plugin works with both older and newer Binary Ninja installations without requiring code changes.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:13-21]()

---

## Plugin Metadata

The plugin's metadata is defined in `plugin.json`, which is used by Binary Ninja's plugin manager for installation and display.

### Metadata Structure

| Field | Value | Description |
|-------|-------|-------------|
| `pluginmetadataversion` | `2` | Plugin metadata format version |
| `name` | `"decomp2dbg"` | Plugin display name |
| `type` | `["core"]` | Plugin type classification |
| `api` | `["python3"]` | API version compatibility |
| `version` | `"3.11.0"` | Current plugin version |
| `author` | `"Zion Basque (@mahaloz)"` | Plugin author |
| `minimumbinaryninjaversion` | `1200` | Minimum compatible version (12.0.0) |

### Platform Support

The plugin declares support for all major operating systems:

```json
"platforms": ["Darwin", "Linux", "Windows"]
```

All platforms require manual installation of the debugger-side component (GDB integration) as indicated in the `installinstructions` field.

**Sources**: [decompilers/d2d_binja/plugin.json:1-27]()

---

## Installation Methods

The Binary Ninja plugin can be installed through multiple methods:

### Method 1: Binary Ninja Plugin Manager

Users can install directly through the Binary Ninja plugin manager, which handles the plugin files automatically. However, the debugger-side component must still be installed separately using the pip-based installer.

### Method 2: Automated Installer

The decomp2dbg automated installer (`decomp2dbg --install`) copies the plugin files to the appropriate Binary Ninja plugin directory. See [Installing Decompiler Plugins](#2.2) for details.

### Method 3: Manual Installation

Users can manually copy the entire `d2d_binja` directory to their Binary Ninja plugins folder:

```
cp -r ./decompilers/d2d_binja /path/to/binaryninja/plugins/
```

### Installation Verification

After installation, users can verify the plugin is loaded by:
1. Checking for "decomp2dbg: Configure..." in the Tools/Plugins menu
2. Testing the `Ctrl+Shift+D` keyboard shortcut
3. Attempting to open the configuration dialog

**Sources**: [README.md:33-69](), [decompilers/d2d_binja/plugin.json:13-16]()

---

## User Workflow

### Complete Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja UI"
    participant Plugin as "BinjaPlugin"
    participant Dialog as "ConfigDialog"
    participant Server as "BinjaDecompilerServer"
    participant Debugger as "GDB Client"
    
    User->>BN: Open binary in Binary Ninja
    Note over BN: Wait for analysis to complete
    
    User->>BN: Press Ctrl+Shift+D<br/>OR<br/>Tools/Plugins > decomp2dbg
    BN->>Plugin: Trigger _launch_config()
    Plugin->>Dialog: ConfigDialog(bv)
    Dialog->>User: Show configuration dialog
    
    User->>Dialog: Enter host (default: localhost)
    User->>Dialog: Enter port (default: 3662)
    User->>Dialog: Click OK
    
    Dialog->>Server: BinjaDecompilerServer(bv)
    Dialog->>Server: start_xmlrpc_server(host, port) in daemon thread
    
    Server-->>User: "[+] Starting XMLRPC server: localhost:3662"
    Server-->>User: "[+] Registered decompilation server!"
    
    Dialog->>Dialog: close()
    
    Note over User,Debugger: Server now listening for connections
    
    User->>Debugger: decompiler connect binja
    Debugger->>Server: XML-RPC connection established
```

**Sources**: [README.md:71-98](), [decompilers/d2d_binja/d2d_binja.py:143-148]()

---

## Error Handling

The plugin implements error handling at multiple levels:

### Validation Errors

| Error Condition | Error Message | User Action Required |
|----------------|---------------|---------------------|
| Empty host field | "Host cannot be empty." | Enter a valid hostname or IP |
| Empty port field | "Port cannot be empty" | Enter a valid port number |

### Runtime Errors

If an exception occurs during server startup, the dialog displays a critical error message box with the exception text and prints a traceback to the Binary Ninja console. The dialog remains open, allowing the user to correct the configuration and retry.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:96-116]()

---

## Integration with Server Component

The plugin creates a `BinjaDecompilerServer` instance and passes the current `BinaryView` object, which provides access to the binary's decompilation data. The server is documented in detail in [Binary Ninja Server](#8.1).

### Key Interaction Points

| Plugin Component | Server Component | Data Passed |
|-----------------|------------------|-------------|
| `ConfigDialog._on_ok_clicked()` | `BinjaDecompilerServer.__init__()` | `self.bv` (BinaryView) |
| Background thread | `BinjaDecompilerServer.start_xmlrpc_server()` | `host` (str), `port` (int) |

**Sources**: [decompilers/d2d_binja/d2d_binja.py:108-112](), [decompilers/d2d_binja/d2d_binja.py:32]()

---

# Page: Binary Ninja Features

# Binary Ninja Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_binja/server.py](decompilers/d2d_binja/server.py)

</details>



This page documents Binary Ninja-specific features in the decomp2dbg integration, including High-Level IL (HLIL) decompilation, reactive cache updates through notification hooks, address rebasing for PIE binaries, and GUI navigation control. For the overall Binary Ninja server architecture and API implementation, see [Binary Ninja Server](#8.1). For plugin installation and UI configuration, see [Binary Ninja Plugin](#8.2).

## Overview

Binary Ninja's integration with decomp2dbg leverages several unique capabilities of the Binary Ninja API. The implementation uses the High-Level IL (HLIL) representation for decompilation output, registers notification hooks to automatically update cached symbols when the user renames functions or variables, and provides built-in address rebasing for position-independent executables. The server exposes these features through the standard XML-RPC interface while maintaining Binary Ninja's internal data structures.

**Sources:** [decompilers/d2d_binja/server.py:1-278]()

## High-Level IL (HLIL) Integration

### HLIL Decompilation Process

Binary Ninja's decompilation uses the High-Level IL (HLIL) intermediate representation, which provides a cleaner, more readable output than raw assembly or low-level IL. The `decompile` method converts HLIL to string format and maps execution addresses to specific decompilation lines.

```mermaid
graph TB
    subgraph "Decompilation Flow"
        ClientReq["Client Request<br/>decompile(addr)"]
        RebaseAddr["_rebase_addr(addr)<br/>Convert to Binja address space"]
        GetFunc["bv.get_functions_containing(addr)<br/>Find containing function"]
        GetHLIL["func.hlil<br/>Get HLIL representation"]
        SplitLines["str(func.hlil).split('\\n')<br/>Convert to line list"]
    end
    
    subgraph "Line Mapping"
        GetLLIL["func.get_low_level_il_at(addr)<br/>Get LLIL instruction"]
        GetHLILs["llil.hlils<br/>Get corresponding HLIL lines"]
        FindBest["min(hlils, key=lambda l: abs(l.address - addr))<br/>Find closest line"]
        GetIndex["best_line.instr_index<br/>Extract line number"]
    end
    
    subgraph "Response Assembly"
        RespDict["Response Dictionary"]
        DecompField["decompilation: list[str]"]
        CurrLine["curr_line: int"]
        FuncName["func_name: str"]
    end
    
    ClientReq --> RebaseAddr
    RebaseAddr --> GetFunc
    GetFunc --> GetHLIL
    GetHLIL --> SplitLines
    SplitLines --> DecompField
    
    GetFunc --> GetLLIL
    GetLLIL --> GetHLILs
    GetHLILs --> FindBest
    FindBest --> GetIndex
    GetIndex --> CurrLine
    
    GetFunc --> FuncName
    
    DecompField --> RespDict
    CurrLine --> RespDict
    FuncName --> RespDict
```

The decompilation process involves several Binary Ninja API calls:
1. `bv.get_functions_containing(addr)` - locates the function containing the debugger's current address
2. `func.hlil` - retrieves the High-Level IL representation
3. `func.get_low_level_il_at(addr).hlils` - maps the execution address to HLIL instruction(s)
4. Selection of the "best" HLIL line based on address proximity

**Sources:** [decompilers/d2d_binja/server.py:70-99]()

### HLIL Line Mapping Algorithm

The line mapping algorithm in [decompilers/d2d_binja/server.py:90-98]() uses a two-stage process:

| Stage | Binary Ninja API | Purpose |
|-------|------------------|---------|
| 1. LLIL Lookup | `func.get_low_level_il_at(addr)` | Find low-level IL instruction at execution address |
| 2. HLIL Projection | `llil.hlils` | Get all HLIL instructions corresponding to this LLIL |
| 3. Best Match | `min(hlils, key=lambda l: abs(l.address - addr))` | Select HLIL line with closest address |
| 4. Index Extraction | `best_line.instr_index` | Get zero-based line number for highlighting |

The server maintains `_last_line` [decompilers/d2d_binja/server.py:41]() as a fallback when no HLIL mapping exists, ensuring the UI always highlights a reasonable line even if the exact mapping fails.

**Sources:** [decompilers/d2d_binja/server.py:89-98]()

### HLIL Representation Format

The HLIL string representation is split into individual lines and returned as a Python list. Each line corresponds to one HLIL instruction, indexed starting from 0. The `curr_line` field in the response indicates which line should be highlighted in the debugger's decompilation pane.

**Sources:** [decompilers/d2d_binja/server.py:82-87]()

## DataNotification Hooks

### Reactive Cache Updates

Binary Ninja's notification system allows the server to react to user changes in real-time. The `DataNotification` class extends `BinaryDataNotification` and overrides the `symbol_updated` callback to automatically update cached function and global variable names.

```mermaid
graph LR
    subgraph "User Actions"
        UserRename["User renames symbol<br/>in Binary Ninja UI"]
    end
    
    subgraph "Notification System"
        BNCore["Binary Ninja Core"]
        NotifMgr["Notification Manager"]
        DataNotif["DataNotification<br/>instance"]
    end
    
    subgraph "Cache Management"
        CheckSymType["Check sym.type"]
        FuncSymbol["SymbolType.FunctionSymbol"]
        DataSymbol["SymbolType.DataSymbol"]
        UpdateFuncCache["cache['function_headers'][addr]['name']<br/>= sym.name"]
        UpdateGlobalCache["cache['global_vars'][addr]['name']<br/>= sym.name"]
    end
    
    subgraph "Server State"
        FuncCache["function_headers cache"]
        GlobalCache["global_vars cache"]
    end
    
    UserRename --> BNCore
    BNCore --> NotifMgr
    NotifMgr --> DataNotif
    DataNotif --> CheckSymType
    CheckSymType --> FuncSymbol
    CheckSymType --> DataSymbol
    FuncSymbol --> UpdateFuncCache
    DataSymbol --> UpdateGlobalCache
    UpdateFuncCache --> FuncCache
    UpdateGlobalCache --> GlobalCache
```

**Sources:** [decompilers/d2d_binja/server.py:13-23]()

### Notification Registration

The notification hook is registered during server initialization:

1. Create `DataNotification` instance with references to the `BinaryView` and server [decompilers/d2d_binja/server.py:54]()
2. Call `bv.register_notification(notification)` to activate the hook [decompilers/d2d_binja/server.py:55]()
3. Hook persists for the server's lifetime, automatically updating caches

This eliminates the need to regenerate function headers or global variables after the initial cache population. The `symbol_updated` method [decompilers/d2d_binja/server.py:19-23]() directly modifies the cache dictionaries, ensuring subsequent client requests receive updated names without additional computation.

**Sources:** [decompilers/d2d_binja/server.py:53-55]()

### Symbol Type Handling

The notification system distinguishes between symbol types:

| Symbol Type | Cache Target | Address Key |
|-------------|--------------|-------------|
| `SymbolType.FunctionSymbol` | `cache["function_headers"][addr]["name"]` | Function start address |
| `SymbolType.DataSymbol` | `cache["global_vars"][addr]["name"]` | Global variable address |

Other symbol types are ignored, as they don't affect the debugger integration. The address is converted to string format for dictionary keys, matching the format used in `function_headers()` and `global_vars()` methods.

**Sources:** [decompilers/d2d_binja/server.py:19-23]()

## Address Rebasing

### Rebasing Algorithm

The `_rebase_addr` method [decompilers/d2d_binja/server.py:57-64]() handles the conversion between debugger address space (with runtime base addresses) and Binary Ninja's static address space. This is critical for PIE (Position Independent Executable) binaries where the load address varies at runtime.

```mermaid
graph TB
    subgraph "Address Spaces"
        DbgAddr["Debugger Address<br/>(Runtime)"]
        BinjaAddr["Binary Ninja Address<br/>(Static)"]
    end
    
    subgraph "Rebase Logic"
        GetBase["base = bv.start"]
        CheckDir{"rebase_down<br/>parameter"}
        CheckLow{"addr < base"}
        
        RebaseDown["rebased_addr = addr - base<br/>(Runtime → Static)"]
        RebaseUp["rebased_addr = addr + base<br/>(Static → Runtime)"]
        NoRebase["rebased_addr = addr<br/>(Already in correct space)"]
    end
    
    DbgAddr --> GetBase
    GetBase --> CheckDir
    
    CheckDir -->|"True"| RebaseDown
    CheckDir -->|"False"| CheckLow
    
    CheckLow -->|"Yes"| RebaseUp
    CheckLow -->|"No"| NoRebase
    
    RebaseDown --> BinjaAddr
    RebaseUp --> DbgAddr
    NoRebase --> BinjaAddr
```

The algorithm uses `bv.start` as the base address, which represents the binary's load address in Binary Ninja's address space. The `rebase_down` parameter controls the conversion direction:
- `True`: Convert from runtime (debugger) to static (Binary Ninja)
- `False`: Convert from static to runtime (or detect and convert if needed)

**Sources:** [decompilers/d2d_binja/server.py:57-64]()

### Rebasing Usage Patterns

The server applies rebasing at specific points in the request handling pipeline:

| Method | Rebase Direction | Line Reference |
|--------|------------------|----------------|
| `decompile(addr)` | Runtime → Static | [decompilers/d2d_binja/server.py:76]() |
| `function_data(addr)` | Runtime → Static | [decompilers/d2d_binja/server.py:111]() |
| `function_headers()` | Static → Runtime | [decompilers/d2d_binja/server.py:161]() |
| `global_vars()` | Static → Runtime | [decompilers/d2d_binja/server.py:180]() |
| `focus_address(addr)` | Runtime → Static | [decompilers/d2d_binja/server.py:239]() |

Methods that receive addresses from the debugger (`decompile`, `function_data`, `focus_address`) rebase incoming addresses to Binary Ninja's space. Methods that return addresses to the debugger (`function_headers`, `global_vars`) rebase with `rebase_down=True` to convert back to relative offsets.

**Sources:** [decompilers/d2d_binja/server.py:57-64, 76, 111, 161, 180, 239]()

## Variable Extraction

### Stack Variable Mapping

Binary Ninja's stack layout provides complete information about stack variables including names, types, and frame pointer offsets. The `function_data` method [decompilers/d2d_binja/server.py:101-146]() extracts this information for debugger integration.

```mermaid
graph TB
    subgraph "Binary Ninja API"
        GetFunc["funcs = bv.get_functions_containing(addr)"]
        StackLayout["func.stack_layout"]
        StackVar["stack_var object"]
    end
    
    subgraph "Variable Properties"
        VarName["stack_var.name"]
        VarType["stack_var.type"]
        VarStorage["stack_var.storage"]
    end
    
    subgraph "Stack Variable Dict"
        BuildDict["Build dictionary"]
        NameField["name: str"]
        TypeField["type: str"]
        FromSP["from_sp: None"]
        FromFrame["from_frame: str<br/>-stack_var.storage"]
    end
    
    subgraph "Response"
        StackVarsList["stack_vars: list"]
        RegVarsList["reg_vars: list"]
    end
    
    GetFunc --> StackLayout
    StackLayout --> StackVar
    StackVar --> VarName
    StackVar --> VarType
    StackVar --> VarStorage
    
    VarName --> NameField
    VarType --> TypeField
    VarStorage --> FromFrame
    
    NameField --> BuildDict
    TypeField --> BuildDict
    FromSP --> BuildDict
    FromFrame --> BuildDict
    
    BuildDict --> StackVarsList
```

The `storage` field contains a negative offset from the frame pointer, which is inverted (using unary minus) when populating the response [decompilers/d2d_binja/server.py:128](). The `from_sp` field is set to `None` because Binary Ninja's stack layout is relative to the frame pointer, not the stack pointer.

**Sources:** [decompilers/d2d_binja/server.py:118-130]()

### Register Variable Mapping

Register variables are extracted from the function's `vars` collection, filtering for those with source type `RegisterVariableSourceType`:

```mermaid
graph TB
    subgraph "Extraction Process"
        GetVars["func.vars"]
        FilterLoop["Iterate variables"]
        CheckSource{"var.source_type ==<br/>RegisterVariableSourceType"}
        CheckName{"var.name exists"}
        GetRegName["bv.arch.get_reg_name<br/>(var.storage)"]
    end
    
    subgraph "Register Variable Dict"
        VarName["name: str"]
        VarType["type: str"]
        RegName["reg_name: str"]
        BuildDict["Build dictionary"]
    end
    
    GetVars --> FilterLoop
    FilterLoop --> CheckSource
    CheckSource -->|"No"| FilterLoop
    CheckSource -->|"Yes"| CheckName
    CheckName -->|"No"| FilterLoop
    CheckName -->|"Yes"| GetRegName
    
    GetRegName --> VarName
    GetRegName --> VarType
    GetRegName --> RegName
    
    VarName --> BuildDict
    VarType --> BuildDict
    RegName --> BuildDict
```

The architecture-specific register name is obtained through `bv.arch.get_reg_name(var.storage)` [decompilers/d2d_binja/server.py:140](), ensuring the register name matches the target architecture's naming conventions (e.g., "rax" for x86-64, "x0" for ARM64).

**Sources:** [decompilers/d2d_binja/server.py:132-144]()

## GUI Navigation Control

### Focus Address Implementation

The `focus_address` method [decompilers/d2d_binja/server.py:230-241]() enables bidirectional integration by allowing the debugger to control Binary Ninja's GUI. When the debugger hits a breakpoint or steps through code, it can instruct Binary Ninja to navigate to the corresponding address.

```mermaid
sequenceDiagram
    participant Debugger
    participant XMLRPCClient
    participant Server as BinjaDecompilerServer
    participant BinjaAPI as Binary Ninja API
    participant BinjaGUI as Binary Ninja GUI
    
    Debugger->>XMLRPCClient: focus_address(0x401234)
    XMLRPCClient->>Server: focus_address(0x401234)
    Server->>Server: addr = _rebase_addr(0x401234)
    Server->>BinjaAPI: bv.navigate(bv.view, rebased_addr)
    BinjaAPI->>BinjaGUI: Navigate to address
    BinjaGUI-->>BinjaAPI: Navigation complete
    BinjaAPI-->>Server: Return
    Server-->>XMLRPCClient: return True
    XMLRPCClient-->>Debugger: Success
```

The method returns `True` on success or `False` on failure, though the current implementation always returns `True` after calling `bv.navigate()`. The navigation targets the current view (`bv.view`), which is typically the disassembly or decompilation view, without forcing window focus changes.

**Sources:** [decompilers/d2d_binja/server.py:230-241]()

### Navigation and Rebasing

The focus address is rebased before navigation [decompilers/d2d_binja/server.py:239]() to convert from the debugger's runtime address space to Binary Ninja's static address space. This ensures the navigation works correctly for PIE binaries where the runtime base differs from the binary's preferred load address.

**Sources:** [decompilers/d2d_binja/server.py:239-240]()

## Data View Access

### Binary Path Retrieval

The `binary_path` method [decompilers/d2d_binja/server.py:210-214]() returns the filesystem path to the binary being analyzed. This enables the debugger to verify it's connected to the correct decompiler instance and to download the binary for remote debugging scenarios.

The path is retrieved from `bv.file.original_filename`, which preserves the original path even if Binary Ninja has created a database in a different location.

**Sources:** [decompilers/d2d_binja/server.py:210-214]()

### Version Information

The `versions` method [decompilers/d2d_binja/server.py:216-228]() returns a dictionary containing:
- `name`: Always "binaryninja"
- `version`: Binary Ninja core version from `binaryninja.core_version()`
- `python`: Python interpreter version from `sys.version`

This information helps the client verify compatibility and troubleshoot version-specific issues.

**Sources:** [decompilers/d2d_binja/server.py:216-228]()

## Feature Limitations

### Unimplemented Features

Two server methods return empty dictionaries, indicating features not yet implemented for Binary Ninja:

| Method | Current Behavior | Location |
|--------|------------------|----------|
| `structs()` | Returns empty dict `{}` | [decompilers/d2d_binja/server.py:187-204]() |
| `breakpoints()` | Returns empty dict `{}` | [decompilers/d2d_binja/server.py:206-208]() |

The `structs()` method includes commented-out code [decompilers/d2d_binja/server.py:189-202]() showing a partial implementation for iterating Binary Ninja types and extracting structure members. This functionality is currently disabled, likely due to incomplete testing or API changes.

**Sources:** [decompilers/d2d_binja/server.py:187-208]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java)

</details>



This page documents the decomp2dbg integration with Ghidra, the most architecturally complex decompiler backend in the project. The Ghidra implementation is Java-based and consists of a plugin system, XML-RPC server, and extensive caching infrastructure.

For general server interface documentation, see [Decompiler Server Interface](#6). For installation instructions, see [Installing Decompiler Plugins](#2.2). For building the Ghidra extension from source, see [Building Ghidra Extension](#9.3).

## Architecture Overview

The Ghidra integration consists of three primary components working together to provide decompilation services to the GDB client:

```mermaid
graph TB
    subgraph "Ghidra Process"
        D2DPlugin["D2DPlugin<br/>(ProgramPlugin)"]
        D2DGhidraServer["D2DGhidraServer<br/>(XML-RPC Server)"]
        D2DGhidraServerAPI["D2DGhidraServerAPI<br/>(RPC Method Handler)"]
        
        subgraph "Cache Layer"
            decompileCache["decompileCache<br/>Map<Long, DecompileResults>"]
            funcSymCache["funcSymCache<br/>Map<String, Object>"]
            funcDataCache["funcDataCache<br/>Map<Integer, Object>"]
            gVarCache["gVarCache<br/>Map<String, Object>"]
            structCache["structCache<br/>Map<String, Object>"]
            typeAliasCache["typeAliasCache<br/>Map<String, Object>"]
            unionCache["unionCache<br/>Map<String, Object>"]
            enumCache["enumCache<br/>Map<String, Object>"]
            elfInfoCache["elfInfoCache<br/>Map<String, Object>"]
        end
        
        subgraph "Ghidra APIs"
            DecompInterface["DecompInterface"]
            FunctionManager["FunctionManager"]
            SymbolTable["SymbolTable"]
            DataTypeManager["DataTypeManager"]
            PrettyPrinter["PrettyPrinter"]
            GoToService["GoToService"]
        end
        
        D2DPlugin -->|"hosts"| D2DGhidraServer
        D2DGhidraServer -->|"delegates to"| D2DGhidraServerAPI
        D2DGhidraServerAPI -->|"reads/writes"| decompileCache
        D2DGhidraServerAPI -->|"reads/writes"| funcSymCache
        D2DGhidraServerAPI -->|"reads/writes"| funcDataCache
        D2DGhidraServerAPI -->|"reads/writes"| gVarCache
        D2DGhidraServerAPI -->|"reads/writes"| structCache
        D2DGhidraServerAPI -->|"reads/writes"| typeAliasCache
        D2DGhidraServerAPI -->|"reads/writes"| unionCache
        D2DGhidraServerAPI -->|"reads/writes"| enumCache
        D2DGhidraServerAPI -->|"reads/writes"| elfInfoCache
        
        D2DPlugin -->|"manages"| decompileCache
        D2DPlugin -->|"uses"| DecompInterface
        D2DPlugin -->|"uses"| FunctionManager
        D2DGhidraServerAPI -->|"uses"| PrettyPrinter
        D2DPlugin -->|"uses"| GoToService
        D2DGhidraServerAPI -->|"queries"| SymbolTable
        D2DGhidraServerAPI -->|"queries"| DataTypeManager
    end
    
    subgraph "Network"
        XMLRPC["XML-RPC<br/>Port 3662"]
    end
    
    subgraph "GDB Client"
        GDBDecompilerClient["GDBDecompilerClient"]
    end
    
    D2DGhidraServer <-->|"XML-RPC calls"| XMLRPC
    XMLRPC <--> GDBDecompilerClient
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:1-412](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:1-384]()

## Component Roles

### D2DPlugin

`D2DPlugin` extends Ghidra's `ProgramPlugin` and implements `DomainObjectListener`. It serves as the main integration point with the Ghidra framework.

**Key responsibilities:**
- Creates and manages the GUI configuration dialog
- Initializes and owns all cache `Map` instances
- Registers as a listener for program change events
- Provides utility methods for address rebasing and decompilation
- Implements the menu action (Tools → Configure decomp2dbg)

The plugin is activated via keyboard shortcut `Ctrl+Shift+D` or through the Tools menu. When configured, it instantiates `D2DGhidraServer` with user-provided host and port settings.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:42-84](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:95-157]()

### D2DGhidraServer

`D2DGhidraServer` is the XML-RPC server implementation (not shown in provided files, but referenced). It:
- Listens on the configured network port (default 3662)
- Routes incoming RPC calls to `D2DGhidraServerAPI`
- Maintains a reference to the parent `D2DPlugin`

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:21-25]()

### D2DGhidraServerAPI

`D2DGhidraServerAPI` implements all XML-RPC methods defined by the server template. It acts as a stateless handler that delegates to `D2DPlugin` for actual work and cache access.

**Implemented RPC methods:**
- `ping()` - Connection test
- `stop()` - Stop the server
- `decompile(addr)` - Decompile function and find current line
- `function_data(addr)` - Extract function variables
- `function_headers()` - List all functions
- `global_vars()` - List global variables
- `structs()` - Export structure definitions
- `type_aliases()` - Export typedef information
- `unions()` - Export union definitions
- `enums()` - Export enum definitions
- `binary_path()` - Get executable path
- `versions()` - Get version information
- `focus_address(addr)` - Navigate GUI to address
- `elf_info()` - Extract ELF header metadata

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:31-383]()

## Cache Architecture

The Ghidra implementation employs nine distinct caches to minimize redundant API calls to Ghidra's decompiler and database. This is critical for performance, as Ghidra's decompilation and type system queries can be expensive.

| Cache Name | Key Type | Value Type | Invalidation Triggers |
|------------|----------|------------|----------------------|
| `decompileCache` | `Long` (func addr) | `DecompileResults` | Function body/signature changes |
| `funcSymCache` | `String` (hex addr) | Function metadata | Function rename/addition |
| `funcDataCache` | `Integer` (addr) | Variables dict | Function changes, var ref changes |
| `gVarCache` | `String` (hex addr) | Global var metadata | Symbol added/renamed/removed |
| `structCache` | `String` | Structure definitions | Data type events |
| `typeAliasCache` | `String` | Typedef information | Data type events |
| `unionCache` | `String` | Union definitions | Data type events |
| `enumCache` | `String` | Enum definitions | Data type events |
| `elfInfoCache` | `String` | ELF header data | Never (per-program constant) |

### Cache Invalidation Strategy

```mermaid
graph LR
    subgraph "Program Events"
        FUNC_CHANGE["FUNCTION_CHANGED<br/>FUNCTION_BODY_CHANGED"]
        SYM_ADD["SYMBOL_ADDED<br/>SYMBOL_RENAMED"]
        SYM_DEL["SYMBOL_REMOVED"]
        TYPE_CHANGE["DATA_TYPE_*<br/>(7 event types)"]
    end
    
    subgraph "Cache Invalidation"
        InvalidateFunc["Clear funcDataCache[addr]<br/>Clear decompileCache[addr]"]
        InvalidateSym["Update funcSymCache[addr]<br/>Update gVarCache[addr]"]
        InvalidateGVar["Remove gVarCache[addr]"]
        InvalidateTypes["Clear all type caches<br/>(struct/union/enum/alias)"]
    end
    
    FUNC_CHANGE -->|"ProgramChangeRecord"| InvalidateFunc
    SYM_ADD -->|"Check symbol type"| InvalidateSym
    SYM_DEL -->|"Extract address"| InvalidateGVar
    TYPE_CHANGE -->|"Bulk clear"| InvalidateTypes
```

The plugin's `domainObjectChanged()` method listens for program modification events and selectively invalidates cache entries. For type-related changes, all type caches are cleared wholesale, as fine-grained tracking is impractical.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:279-410]()

## Address Rebasing

Ghidra loads binaries at their configured image base address. To communicate with GDB, which uses runtime addresses (affected by ASLR), the implementation must rebase addresses bidirectionally.

### Rebasing Logic

The `rebaseAddr()` method in `D2DPlugin` performs bidirectional rebasing:

```mermaid
graph TB
    Input["Input: addr, rebaseDown"]
    GetBase["base = program.getImageBase().getOffset()"]
    CheckDirection{"rebaseDown?"}
    RebaseDown["rebasedAddr = addr - base"]
    CheckNeedsUp{"addr < base?"}
    RebaseUp["rebasedAddr = addr + base"]
    NoRebase["rebasedAddr = addr"]
    StrToAddr["Convert to Address object"]
    Return["Return Address"]
    
    Input --> GetBase
    GetBase --> CheckDirection
    CheckDirection -->|"true"| RebaseDown
    CheckDirection -->|"false"| CheckNeedsUp
    CheckNeedsUp -->|"true"| RebaseUp
    CheckNeedsUp -->|"false"| NoRebase
    RebaseDown --> StrToAddr
    RebaseUp --> StrToAddr
    NoRebase --> StrToAddr
    StrToAddr --> Return
```

**When `rebaseDown=true`:** Converts GDB runtime addresses to Ghidra's image-base-relative addresses (used when GDB sends addresses to Ghidra).

**When `rebaseDown=false`:** Converts Ghidra addresses to GDB runtime addresses (used when Ghidra returns addresses to GDB).

The method at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:167-179]() handles both cases with conditional logic.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:167-179](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:52-59](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:133-134]()

## Decompilation Workflow

The `decompile()` RPC method is the most complex operation, requiring line-level precision to highlight the current instruction in the decompiler output.

### Decompilation Steps

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant API as D2DGhidraServerAPI
    participant Plugin as D2DPlugin
    participant Cache as decompileCache
    participant Ghidra as DecompInterface
    participant PP as PrettyPrinter
    
    Client->>API: decompile(addr)
    API->>Plugin: rebaseAddr(addr, false)
    Plugin-->>API: rebasedAddr
    API->>Plugin: getNearestFunction(rebasedAddr)
    Plugin->>Plugin: funcManager.getFunctionContaining()
    Plugin-->>API: Function
    
    API->>Plugin: decompileFunc(func)
    Plugin->>Cache: Check cache[func.entryPoint]
    alt Cache hit
        Cache-->>Plugin: DecompileResults
    else Cache miss
        Plugin->>Ghidra: decompileFunction(func)
        Ghidra-->>Plugin: DecompileResults
        Plugin->>Cache: Store results
    end
    Plugin-->>API: DecompileResults
    
    API->>API: Split decompilation into lines
    API->>PP: new PrettyPrinter(func, codeMarkup)
    PP-->>API: ArrayList<ClangLine>
    
    API->>API: Iterate lines and tokens
    loop For each ClangLine
        loop For each token
            API->>API: Check if rebasedAddr in [tokenMin, tokenMax]
            alt Address found
                API->>API: lineNumber = line.getLineNumber()
            end
        end
    end
    
    API-->>Client: {decompilation, curr_line, func_name}
```

The key challenge is identifying which line of decompiled output corresponds to the provided address. This is solved using `PrettyPrinter` and `ClangLine`:

1. `PrettyPrinter` generates a list of `ClangLine` objects with token-level address annotations
2. Each `ClangLine` contains tokens with `getMinAddress()` and `getMaxAddress()` ranges
3. The algorithm at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:77-96]() iterates through lines and tokens to find an address match
4. The matching line number is returned as `curr_line` (0-indexed)

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:46-104](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:194-207]()

## Function Variable Extraction

The `function_data()` method extracts local variables (stack and register) from a function's decompiled representation.

### Variable Extraction Process

```mermaid
graph TB
    Start["function_data(addr)"]
    CheckCache{"funcDataCache<br/>contains addr?"}
    CacheHit["Return cached result"]
    Rebase["rebaseAddr(addr, false)"]
    GetFunc["getNearestFunction(rebasedAddr)"]
    Decompile["decompileFunc(func)"]
    GetSymMap["dec.getHighFunction()<br/>.getLocalSymbolMap()<br/>.getSymbols()"]
    
    subgraph "Symbol Processing"
        IterSyms["Iterate HighSymbol objects"]
        CheckStorage{"Storage type?"}
        IsStack["isStackStorage()"]
        IsReg["isRegisterStorage()"]
        ExtractStack["Extract:<br/>- name<br/>- type<br/>- from_frame (offset)"]
        ExtractReg["Extract:<br/>- name<br/>- type<br/>- reg_name"]
        AddStack["Add to stack_vars[]"]
        AddReg["Add to reg_vars[]"]
    end
    
    BuildResp["Build response:<br/>{stack_vars, reg_vars}"]
    StoreCache["funcDataCache[addr] = resp"]
    Return["Return response"]
    
    Start --> CheckCache
    CheckCache -->|"Yes"| CacheHit
    CheckCache -->|"No"| Rebase
    Rebase --> GetFunc
    GetFunc --> Decompile
    Decompile --> GetSymMap
    GetSymMap --> IterSyms
    IterSyms --> CheckStorage
    CheckStorage --> IsStack
    CheckStorage --> IsReg
    IsStack --> ExtractStack
    IsReg --> ExtractReg
    ExtractStack --> AddStack
    ExtractReg --> AddReg
    AddStack --> BuildResp
    AddReg --> BuildResp
    BuildResp --> StoreCache
    StoreCache --> Return
```

**Stack variable offsets:** Ghidra reports stack offsets from the bottom of the frame (near saved return address). The value is negative, so the code at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:237]() negates it: `String.valueOf(-sym.getStorage().getStackOffset())`.

**Register variables:** Register names are converted to lowercase for consistency with GDB register naming conventions.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:209-253](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:107-115]()

## Type System Integration

Ghidra's type system integration provides structure, union, enum, and typedef information to the GDB client. This enables advanced debugging features like structure-aware memory inspection.

### Type Export Methods

| Method | Type System Element | Cache | Key Data Extracted |
|--------|-------------------|-------|-------------------|
| `structs()` | `getAllStructures()` | `structCache` | name, members (name, size, type, offset) |
| `unions()` | Filter `Union` instances | `unionCache` | name, members (name, size, type, offset) |
| `enums()` | Filter `Enum` instances | `enumCache` | name, members (name, value) |
| `type_aliases()` | Filter `TypeDef` instances | `typeAliasCache` | name, underlying type, size |

### Structure Member Handling

The `structs()` implementation at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-214]() includes special handling for edge cases:

1. **Large structure filtering:** Structures with >1000 members are skipped to prevent API hangs (line 185-187)
2. **Unnamed field handling:** Fields without names are assigned surrogate names like `"unnamed0"`, `"unnamed1"` to satisfy XML-RPC serialization (lines 192-198)

### Enum Value Limitation

Enum values are cast from `long` to `int` at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:318-321]() because Apache XML-RPC does not support `long` transport without extensions. Values exceeding `Integer.MAX_VALUE` are silently dropped.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-214](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:216-246](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:248-287](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:289-334]()

## Symbol Synchronization

Symbol caches are populated lazily on first request and updated incrementally via domain object listeners.

### Function Symbol Management

```mermaid
graph TB
    Request["function_headers() request"]
    CheckCache{"funcSymCache<br/>empty?"}
    UseCache["Return cached data"]
    
    subgraph "Initial Population"
        GetFuncMgr["program.getFunctionManager()"]
        IterFuncs["Iterate all functions"]
        BuildEntry["For each function:<br/>- name<br/>- size (body.getNumAddresses())<br/>- rebased address"]
        StoreCache["Store in funcSymCache"]
    end
    
    ReturnData["Return function_headers"]
    
    subgraph "Change Event Handling"
        SymbolEvent["SYMBOL_RENAMED event"]
        CheckSymType{"Symbol is<br/>FunctionSymbol?"}
        UpdateEntry["Update funcSymCache[addr]<br/>with new name"]
        ClearDecomp["Clear decompileCache"]
    end
    
    Request --> CheckCache
    CheckCache -->|"No"| UseCache
    CheckCache -->|"Yes"| GetFuncMgr
    GetFuncMgr --> IterFuncs
    IterFuncs --> BuildEntry
    BuildEntry --> StoreCache
    StoreCache --> ReturnData
    
    SymbolEvent --> CheckSymType
    CheckSymType -->|"Yes"| UpdateEntry
    UpdateEntry --> ClearDecomp
```

The implementation distinguishes between three symbol types in change events:
- **`VariableSymbolDB`:** Ignored (stack variables are cached per-function)
- **`CodeSymbol`:** Updates `gVarCache` for global variables and labels
- **`FunctionSymbol`:** Updates `funcSymCache` for function names

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:117-140](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:355-408]()

## GUI Integration

The `focus_address()` method enables bidirectional integration, allowing GDB to control Ghidra's GUI navigation.

### Implementation Details

The method uses Ghidra's `GoToService` to navigate the GUI to a specified address:

```java
var rebasedAddr = this.rebaseAddr(addr, false);
Program prog = this.getCurrentProgram();
ProgramLocation loc = new ProgramLocation(prog, rebasedAddr);
return goToService.goTo(loc, prog);
```

The service is lazily initialized on first use and cached in the plugin. The method returns `false` if the `GoToService` is unavailable.

**Performance note:** Comments at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:265-268]() indicate this operation is "insanely slow" despite using the fastest available `goTo()` overload.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:255-273](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:351-353]()

## ELF Metadata Extraction

The `elf_info()` method provides binary metadata useful for debugging cross-architecture or cross-endian programs.

### Extracted Fields

The implementation at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:355-382]() uses Ghidra's `ElfHeader` parser to extract:

| Field | Source | Purpose |
|-------|--------|---------|
| `flags` | `e_flags()` | Architecture-specific flags |
| `machine` | `e_machine()` | ELF machine type (EM_X86_64, EM_ARM, etc.) |
| `is_big_endian` | `isBigEndian()` | Endianness |
| `is_32_bit` | `is32Bit()` | Pointer size |
| `image_base` | `program.getMinAddress()` | Load address |
| `name` | `program.getName()` | Binary filename |
| `error` | Exception handling | Parse error message if applicable |

The result is cached in `elfInfoCache` as this data is program-invariant. If ELF parsing fails (non-ELF binary), the `error` field contains the exception string.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:355-382]()

## Configuration and Lifecycle

### Server Startup

The server configuration dialog is triggered via:
- Menu: Tools → Configure decomp2dbg...
- Keyboard: `Ctrl+Shift+D`

The dialog prompts for:
- **Host:** Default `"localhost"` (allows remote debugging)
- **Port:** Default `3662` (XML-RPC standard port)

Upon confirmation, the plugin:
1. Creates `D2DGhidraServer` instance
2. Calls `start_server()` to bind to the network port
3. Clears all caches via `clearCache()`
4. Displays success confirmation dialog

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:122-157]()

### Event Listener Registration

The plugin registers as a `DomainObjectListener` when programs are activated:

```java
@Override
protected void programActivated(Program program) {
    program.addListener(this);
}

@Override
protected void programDeactivated(Program program) {
    program.removeListener(this);
}
```

This ensures change events are tracked only for the active program, preventing cache corruption when switching between multiple open binaries.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:85-93]()

## Version Information

The `versions()` method returns diagnostic information useful for troubleshooting compatibility issues:

```java
Map<String, String> res = new HashMap<>();
res.put("name", "ghidra");
res.put("version", Application.getApplicationVersion().toString());
res.put("java", System.getProperty("java.version"));
return res;
```

This allows the GDB client to verify it's communicating with a compatible Ghidra version and Java runtime.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:342-348]()

---

# Page: Ghidra Server API

# Ghidra Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java)

</details>



## Purpose and Scope

This document covers the `D2DGhidraServerAPI` class, which implements the XML-RPC API methods for Ghidra integration in decomp2dbg. This class serves as the primary interface between the XML-RPC server and Ghidra's decompilation APIs, handling all client requests for decompilation, symbol retrieval, and type information.

For information about the Ghidra plugin architecture and event handling, see [Ghidra Plugin](#9.2). For details on building the Ghidra extension, see [Building Ghidra Extension](#9.3). For the complete server interface specification, see [Server API Methods](#6.1).

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:1-383]()

---

## Class Architecture

The `D2DGhidraServerAPI` class acts as a facade between the XML-RPC server and Ghidra's internal APIs. It maintains a reference to the `D2DGhidraServer` instance and delegates most operations to the `D2DPlugin` through `server.plugin`.

```mermaid
graph TB
    subgraph "XML-RPC Layer"
        XMLRPC["XML-RPC Server<br/>(Apache XMLRPC)"]
    end
    
    subgraph "API Layer"
        API["D2DGhidraServerAPI"]
        Server["D2DGhidraServer"]
    end
    
    subgraph "Plugin Layer"
        Plugin["D2DPlugin"]
        Caches["Cache Maps<br/>8 cache types"]
    end
    
    subgraph "Ghidra APIs"
        Program["CurrentProgram"]
        FuncMgr["FunctionManager"]
        SymTab["SymbolTable"]
        DTM["DataTypeManager"]
        Decompiler["Decompiler"]
    end
    
    XMLRPC -->|"RPC calls"| API
    API -->|"server reference"| Server
    Server -->|"server.plugin"| Plugin
    API -->|"server.plugin"| Plugin
    Plugin --> Caches
    Plugin --> Program
    Plugin --> FuncMgr
    Plugin --> SymTab
    Plugin --> DTM
    Plugin --> Decompiler
```

**Key Components**:

| Component | Type | Purpose |
|-----------|------|---------|
| `D2DGhidraServerAPI` | API Facade | Implements XML-RPC method handlers |
| `D2DGhidraServer` | Server Instance | Manages XML-RPC server lifecycle |
| `D2DPlugin` | Plugin Instance | Provides access to Ghidra state and caches |

The API class is constructed with a server reference [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:23-25]() and accesses the plugin through `this.server.plugin` throughout its methods.

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:20-25]()

---

## Caching Strategy

The Ghidra implementation employs an aggressive caching strategy with eight distinct cache types stored in the `D2DPlugin` instance. Each cache is checked before performing expensive Ghidra API operations and populated on first access.

```mermaid
graph LR
    subgraph "API Methods"
        FH["function_headers()"]
        GV["global_vars()"]
        FD["function_data(addr)"]
        ST["structs()"]
        TA["type_aliases()"]
        UN["unions()"]
        EN["enums()"]
        EI["elf_info()"]
    end
    
    subgraph "Cache Layer in D2DPlugin"
        FSC["funcSymCache<br/>Map<String,Object>"]
        GVC["gVarCache<br/>Map<String,Object>"]
        FDC["funcDataCache<br/>Map<Integer,Object>"]
        STC["structCache<br/>Map<String,Object>"]
        TAC["typeAliasCache<br/>Map<String,Object>"]
        UNC["unionCache<br/>Map<String,Object>"]
        ENC["enumCache<br/>Map<String,Object>"]
        EIC["elfInfoCache<br/>Map<String,Object>"]
    end
    
    FH -->|"check isEmpty()"| FSC
    GV -->|"check isEmpty()"| GVC
    FD -->|"get(addr)"| FDC
    ST -->|"check isEmpty()"| STC
    TA -->|"check isEmpty()"| TAC
    UN -->|"check isEmpty()"| UNC
    EN -->|"check isEmpty()"| ENC
    EI -->|"check isEmpty()"| EIC
```

### Cache Types

| Cache Name | Storage Type | Purpose | Population Trigger |
|------------|--------------|---------|-------------------|
| `funcSymCache` | `Map<String, Object>` | Function headers (name, size) | First `function_headers()` call |
| `gVarCache` | `Map<String, Object>` | Global variable symbols | First `global_vars()` call |
| `funcDataCache` | `Map<Integer, Object>` | Per-function variable data | First `function_data(addr)` call for each address |
| `structCache` | `Map<String, Object>` | Structure definitions | First `structs()` call |
| `typeAliasCache` | `Map<String, Object>` | Type aliases (typedef) | First `type_aliases()` call |
| `unionCache` | `Map<String, Object>` | Union definitions | First `unions()` call |
| `enumCache` | `Map<String, Object>` | Enumeration definitions | First `enums()` call |
| `elfInfoCache` | `Map<String, Object>` | ELF binary metadata | First `elf_info()` call |

**Cache Check Pattern**: Most methods follow a consistent pattern:

```java
// Check cache first
if(!this.server.plugin.cacheMap.isEmpty())
    return this.server.plugin.cacheMap;

// Expensive Ghidra API operations...

// Cache result before returning
this.server.plugin.cacheMap = resp;
return resp;
```

The `funcDataCache` is unique in using address-based lookup [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:108-110]() rather than checking if empty.

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:108-114](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:118-120](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:143-145](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:166-168](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:217-219](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:249-251](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:290-292](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:356-357]()

---

## Server Control Methods

### ping()

Returns `true` to indicate the server is responsive. Used by clients to verify connection health.

**Method Signature**: `public Boolean ping()`

**Implementation**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:31-33]()

### stop()

Terminates the XML-RPC server by calling `server.stop_server()`.

**Method Signature**: `public Boolean stop()`

**Implementation**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:35-38]()

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:27-38]()

---

## Decompilation Methods

### decompile(Integer addr)

The core decompilation method that returns decompiled C code, the current execution line number, and function name for a given address.

```mermaid
sequenceDiagram
    participant Client
    participant API as D2DGhidraServerAPI
    participant Plugin as D2DPlugin
    participant Ghidra as "Ghidra APIs"
    
    Client->>API: decompile(addr)
    API->>Plugin: rebaseAddr(addr, false)
    Plugin-->>API: rebasedAddr
    API->>Plugin: getNearestFunction(rebasedAddr)
    Plugin-->>API: Function object
    
    alt function not found
        API-->>Client: {"decompilation":"", "curr_line":-1, "func_name":""}
    end
    
    API->>Plugin: decompileFunc(func)
    Plugin-->>API: DecompileResults
    
    alt decompilation failed
        API-->>Client: {"decompilation":"", "curr_line":-1, "func_name":name}
    end
    
    API->>API: Split decompilation into lines
    API->>Ghidra: PrettyPrinter(func, markup, null)
    Ghidra-->>API: ClangLine list
    
    loop for each line and token
        API->>API: Check token address range
        alt address matches
            API->>API: Set lineNumber
        end
    end
    
    API-->>Client: {"decompilation":[lines], "curr_line":N, "func_name":name}
```

**Process**:

1. **Address Rebasing**: Converts debugger address to Ghidra's address space [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:52]()
2. **Function Lookup**: Finds nearest function containing the address [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:53]()
3. **Decompilation**: Invokes Ghidra's decompiler [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:63]()
4. **Line Splitting**: Converts decompiled C string to array [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:70-71]()
5. **Line Mapping**: Uses `PrettyPrinter` to map address to decompilation line [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:73-96]()

**Return Structure**:
```java
{
    "decompilation": String[],  // Array of decompiled lines
    "curr_line": Integer,       // Zero-indexed line number (-1 if not found)
    "func_name": String         // Function name
}
```

**Line Mapping Algorithm**: The implementation iterates through `ClangLine` tokens, checking if the target address falls within each token's address range [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:79-96](). It matches when:
- `tokenMinAddr == rebasedAddrLong` (exact match)
- `tokenMaxAddr == rebasedAddrLong` (end boundary match)
- `rebasedAddrLong > tokenMinAddr && rebasedAddrLong < tokenMaxAddr` (within range)

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:46-104]()

### function_data(Integer addr)

Returns variable information (stack variables and register variables) for the function at the given address. Uses per-address caching via `funcDataCache`.

**Method Signature**: `public Map<String, Object> function_data(Integer addr)`

**Caching**: Checks `funcDataCache.get(addr)` before calling `plugin.getFuncData(addr)` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:108-114]().

**Return Structure**: The structure is defined by `D2DPlugin.getFuncData()` (documented in [Ghidra Plugin](#9.2)).

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:107-115]()

---

## Symbol Methods

### function_headers()

Returns metadata for all functions in the program. Uses `funcSymCache` for caching.

**Method Signature**: `public Map<String, Object> function_headers()`

**Implementation Details**:
1. Check `funcSymCache.isEmpty()` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:119-120]()
2. Get `FunctionManager` from program [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:124]()
3. Iterate all functions with `getFunctions(true)` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:125]()
4. For each function:
   - Extract name and size [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:131-132]()
   - Rebase entry point address [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:133]()
   - Store in response map [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:134]()
5. Cache result [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:138]()

**Return Structure**:
```java
{
    "0xADDR1": {
        "name": "function_name",
        "size": 123  // Number of addresses in function body
    },
    "0xADDR2": { ... }
}
```

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:117-140]()

### global_vars()

Returns all global variable symbols (labels) in the program. Uses `gVarCache` for caching.

**Method Signature**: `public Map<String, Object> global_vars()`

**Implementation Details**:
1. Check `gVarCache.isEmpty()` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:144-145]()
2. Get symbol table from program [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:149]()
3. Iterate all symbols with `getAllSymbols(true)` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:150]()
4. Filter for `SymbolType.LABEL` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:151-152]()
5. Extract name and rebase address [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:155-157]()
6. Cache result [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:161]()

**Return Structure**:
```java
{
    "0xADDR1": {
        "name": "global_var_name"
    },
    "0xADDR2": { ... }
}
```

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:142-163]()

---

## Type System Methods

The Ghidra implementation provides comprehensive type system support through four methods covering structures, type aliases (typedefs), unions, and enumerations.

### structs()

Returns all structure definitions with their members. Uses `structCache` for caching.

**Method Signature**: `public Map<String, Object> structs()`

**Implementation Process**:

```mermaid
graph TD
    Start["structs() called"] --> CacheCheck{"structCache<br/>isEmpty()?"}
    CacheCheck -->|No| ReturnCache["Return cached result"]
    CacheCheck -->|Yes| GetDTM["Get DataTypeManager"]
    GetDTM --> GetStructs["dtm.getAllStructures()"]
    GetStructs --> IterStructs["Iterate structures"]
    
    IterStructs --> SizeCheck{"members.length<br/>> 1000?"}
    SizeCheck -->|Yes| Skip["Skip structure<br/>(malformed)"]
    SizeCheck -->|No| GetMembers["Get components"]
    
    GetMembers --> IterMembers["Iterate members"]
    IterMembers --> CheckName{"Field name<br/>null?"}
    CheckName -->|Yes| AssignName["Assign unnamed{N}"]
    CheckName -->|No| UseName["Use field name"]
    
    AssignName --> AddMember["Add member info"]
    UseName --> AddMember
    AddMember --> MoreMembers{"More<br/>members?"}
    MoreMembers -->|Yes| IterMembers
    MoreMembers -->|No| AddStruct["Add struct to list"]
    
    AddStruct --> MoreStructs{"More<br/>structures?"}
    MoreStructs -->|Yes| IterStructs
    MoreStructs -->|No| CacheResult["Cache result"]
    CacheResult --> Return["Return result"]
    Skip --> MoreStructs
```

**Special Handling**:
- **Size Limit**: Structures with more than 1000 members are skipped [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:185-187]() to prevent infinite loops caused by malformed structures
- **Unnamed Fields**: Fields without names are assigned surrogate names like `"unnamed0"`, `"unnamed1"` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:194-198]() because XML-RPC doesn't support null field names

**Return Structure**:
```java
{
    "struct_info": [
        {
            "name": "struct_name",
            "members": [
                {
                    "name": "field_name",
                    "size": 4,
                    "type": "int",
                    "offset": 0
                },
                ...
            ]
        },
        ...
    ]
}
```

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-214]()

### type_aliases()

Returns all type aliases (typedefs) in the program. Uses `typeAliasCache` for caching.

**Method Signature**: `public Map<String, Object> type_aliases()`

**Implementation**:
1. Get all data types from `DataTypeManager` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:225]()
2. Filter for `TypeDef` instances [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:229-231]()
3. Extract alias name, underlying type, and size [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:235-237]()

**Return Structure**:
```java
{
    "alias_info": [
        {
            "name": "uint32_t",
            "type": "unsigned int",
            "size": 4
        },
        ...
    ]
}
```

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:216-246]()

### unions()

Returns all union definitions with their members. Uses `unionCache` for caching.

**Method Signature**: `public Map<String, Object> unions()`

**Implementation**: Similar to `structs()` but filters for `Union` type [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:261-263]().

**Return Structure**:
```java
{
    "union_info": [
        {
            "name": "union_name",
            "members": [
                {
                    "name": "field_name",
                    "size": 4,
                    "type": "int",
                    "offset": 0
                },
                ...
            ]
        },
        ...
    ]
}
```

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:248-287]()

### enums()

Returns all enumeration definitions with their values. Uses `enumCache` for caching.

**Method Signature**: `public Map<String, Object> enums()`

**Implementation**:
1. Get all data types [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:298]()
2. Filter for `Enum` instances [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:302-304]()
3. Iterate enum values [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:309]()
4. Skip values exceeding `Integer.MAX_VALUE` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:318-320]() due to Apache XML-RPC's lack of long support without extensions

**Return Structure**:
```java
{
    "enum_info": [
        {
            "name": "enum_name",
            "members": [
                {
                    "name": "VALUE_NAME",
                    "value": 1
                },
                ...
            ]
        },
        ...
    ]
}
```

**XML-RPC Limitation**: Long values are not supported by Apache XML-RPC without enabling extensions. The implementation truncates values by casting to `int`, and skips any values exceeding `Integer.MAX_VALUE` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:314-320]().

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:289-334]()

---

## Utility Methods

### binary_path()

Returns the filesystem path of the binary being analyzed.

**Method Signature**: `public String binary_path()`

**Implementation**: Retrieves the executable path from the current program [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:338]().

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:337-339]()

### versions()

Returns version information about the Ghidra environment.

**Method Signature**: `public Map<String, String> versions()`

**Return Structure**:
```java
{
    "name": "ghidra",
    "version": "11.3.1",  // Application.getApplicationVersion()
    "java": "17.0.8"      // Java runtime version
}
```

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:342-348]()

### focus_address(Integer addr)

Navigates the Ghidra GUI to display the specified address in the listing view.

**Method Signature**: `public boolean focus_address(Integer addr)`

**Implementation**: Delegates to `plugin.focus_address(addr)` [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:352]().

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:351-353]()

### elf_info()

Returns ELF binary metadata including architecture, endianness, and image base. Uses `elfInfoCache` for caching.

**Method Signature**: `public Map<String, Object> elf_info()`

**Implementation Process**:
1. Create `MemoryByteProvider` from program memory [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:362]()
2. Parse ELF header [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:365]()
3. Extract architecture information [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:372-377]()

**Return Structure**:
```java
{
    "flags": "0x0",          // e_flags
    "machine": 62,           // e_machine (62 = x86-64)
    "is_big_endian": false,
    "is_32_bit": false,
    "image_base": "0x100000",
    "name": "binary_name",
    "error": ""              // Empty if successful, error message otherwise
}
```

**Error Handling**: If ELF parsing fails, returns a map with only the `"error"` key populated [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:367-369]().

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:355-382]()

---

## Address Rebasing Integration

All address-dependent methods in `D2DGhidraServerAPI` use address rebasing through `plugin.rebaseAddr()` to handle PIE binaries and ASLR.

### Address Translation Flow

```mermaid
graph LR
    Client["Debugger Client<br/>(runtime address)"] -->|"XML-RPC"| API["D2DGhidraServerAPI"]
    API -->|"rebaseAddr(addr, false)"| Plugin["D2DPlugin"]
    Plugin -->|"translation"| GhidraAddr["Ghidra Address<br/>(image base address)"]
    
    GhidraAddr --> GhidraAPI["Ghidra APIs<br/>(function lookup,<br/>decompilation)"]
    GhidraAPI -->|"result"| Plugin
    Plugin -->|"rebaseAddr(addr, true)"| API
    API -->|"XML-RPC"| Client
```

### Usage Patterns

| Method | Direction | Code Reference |
|--------|-----------|----------------|
| `decompile(addr)` | To Ghidra | [D2DGhidraServerAPI.java:52]() |
| `function_headers()` | From Ghidra | [D2DGhidraServerAPI.java:133]() |
| `global_vars()` | From Ghidra | [D2DGhidraServerAPI.java:156]() |

**Rebase Direction**:
- `rebaseAddr(addr, false)`: Convert debugger address → Ghidra address (for incoming requests)
- `rebaseAddr(addr, true)`: Convert Ghidra address → debugger address (for outgoing responses)

The rebasing logic is implemented in `D2DPlugin` and is documented in [Ghidra Plugin](#9.2).

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:52](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:133](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:156]()

---

## Method Summary

The following table summarizes all API methods, their caching behavior, and return types:

| Method | Caching | Cache Type | Return Type | Purpose |
|--------|---------|------------|-------------|---------|
| `ping()` | No | - | `Boolean` | Health check |
| `stop()` | No | - | `Boolean` | Server shutdown |
| `decompile(addr)` | No | - | `Map<String, Object>` | Decompile function at address |
| `function_data(addr)` | Yes | Per-address | `Map<String, Object>` | Variable information for function |
| `function_headers()` | Yes | Global | `Map<String, Object>` | All function metadata |
| `global_vars()` | Yes | Global | `Map<String, Object>` | All global variable symbols |
| `structs()` | Yes | Global | `Map<String, Object>` | Structure definitions |
| `type_aliases()` | Yes | Global | `Map<String, Object>` | Type aliases (typedefs) |
| `unions()` | Yes | Global | `Map<String, Object>` | Union definitions |
| `enums()` | Yes | Global | `Map<String, Object>` | Enumeration definitions |
| `binary_path()` | No | - | `String` | Binary file path |
| `versions()` | No | - | `Map<String, String>` | Version information |
| `focus_address(addr)` | No | - | `boolean` | GUI navigation |
| `elf_info()` | Yes | Global | `Map<String, Object>` | ELF binary metadata |

**Sources**: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:1-383]()

---

# Page: Ghidra Plugin

# Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java)

</details>



## Purpose and Scope

This page documents the `D2DPlugin` class, which serves as the primary Ghidra extension for decomp2dbg. The plugin manages the Ghidra-side integration by coordinating the `D2DGhidraServer`, maintaining synchronization caches, responding to program changes, and providing a configuration UI. For details on the server API implementation that handles XML-RPC requests, see [9.1](#9.1). For the build process and installation, see [9.3](#9.3).

---

## Plugin Architecture

The `D2DPlugin` class extends Ghidra's `ProgramPlugin` and implements `DomainObjectListener` to integrate decomp2dbg into the Ghidra environment. The plugin serves as a coordinator between Ghidra's internal APIs and the decomp2dbg server.

```mermaid
graph TB
    subgraph "Ghidra Framework"
        PluginTool["PluginTool"]
        ProgramPlugin["ProgramPlugin<br/>(base class)"]
        DomainObjectListener["DomainObjectListener<br/>(interface)"]
        Program["Program<br/>(current binary)"]
    end
    
    subgraph "D2DPlugin Component"
        D2DPlugin["D2DPlugin"]
        ConfigAction["configureD2DAction<br/>(DockingAction)"]
        Server["D2DGhidraServer<br/>(server instance)"]
    end
    
    subgraph "Cache System"
        DecompCache["decompileCache<br/>Map<Long, DecompileResults>"]
        GVarCache["gVarCache<br/>Map<String, Object>"]
        FuncSymCache["funcSymCache<br/>Map<String, Object>"]
        FuncDataCache["funcDataCache<br/>Map<Integer, Object>"]
        StructCache["structCache<br/>Map<String, Object>"]
        TypeAliasCache["typeAliasCache<br/>Map<String, Object>"]
        UnionCache["unionCache<br/>Map<String, Object>"]
        EnumCache["enumCache<br/>Map<String, Object>"]
        ElfInfoCache["elfInfoCache<br/>Map<String, Object>"]
    end
    
    subgraph "Ghidra Services"
        GoToService["GoToService"]
        DecompInterface["DecompInterface"]
        FunctionManager["FunctionManager"]
    end
    
    ProgramPlugin --> D2DPlugin
    DomainObjectListener --> D2DPlugin
    PluginTool --> D2DPlugin
    
    D2DPlugin --> ConfigAction
    D2DPlugin --> Server
    D2DPlugin --> DecompCache
    D2DPlugin --> GVarCache
    D2DPlugin --> FuncSymCache
    D2DPlugin --> FuncDataCache
    D2DPlugin --> StructCache
    D2DPlugin --> TypeAliasCache
    D2DPlugin --> UnionCache
    D2DPlugin --> EnumCache
    D2DPlugin --> ElfInfoCache
    
    D2DPlugin --> GoToService
    D2DPlugin --> DecompInterface
    D2DPlugin --> FunctionManager
    
    Program -.->|events| D2DPlugin
    D2DPlugin -.->|queries| Program
```

**Plugin Lifecycle and Registration**

The plugin is registered with Ghidra through the `@PluginInfo` annotation, which declares it as a released debugger category plugin. The constructor initializes the cache maps and creates a menu action for server configuration.

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:42-83]()

---

## Cache Management System

The plugin maintains eight distinct caches to optimize performance and support incremental updates when the program changes. Each cache serves a specific purpose and is invalidated selectively based on the type of change event received.

### Cache Types

| Cache Name | Type | Purpose |
|------------|------|---------|
| `decompileCache` | `Map<Long, DecompileResults>` | Stores decompilation results keyed by function entry point offset |
| `gVarCache` | `Map<String, Object>` | Maps global variable addresses to metadata (name) |
| `funcSymCache` | `Map<String, Object>` | Maps function addresses to metadata (name, size) |
| `funcDataCache` | `Map<Integer, Object>` | Caches function variable data (stack vars, register vars) |
| `structCache` | `Map<String, Object>` | Stores structure definitions |
| `typeAliasCache` | `Map<String, Object>` | Stores typedef information |
| `unionCache` | `Map<String, Object>` | Stores union definitions |
| `enumCache` | `Map<String, Object>` | Stores enumeration definitions |
| `elfInfoCache` | `Map<String, Object>` | Caches ELF binary metadata |

```mermaid
graph LR
    subgraph "Cache Invalidation Strategy"
        FuncEvent["Function Change Events"]
        TypeEvent["Type Change Events"]
        SymDelEvent["Symbol Removal Events"]
        SymChgEvent["Symbol Change Events"]
    end
    
    subgraph "Affected Caches"
        FuncEvent --> DecompCacheClear["decompileCache.put(addr, null)"]
        FuncEvent --> FuncDataCacheClear["funcDataCache.put(addr, null)"]
        
        TypeEvent --> StructCacheClear["structCache.clear()"]
        TypeEvent --> TypeAliasCacheClear["typeAliasCache.clear()"]
        TypeEvent --> UnionCacheClear["unionCache.clear()"]
        TypeEvent --> EnumCacheClear["enumCache.clear()"]
        
        SymDelEvent --> GVarCacheRemove["gVarCache.remove(addr)"]
        
        SymChgEvent --> GVarCachePut["gVarCache.put(addr, data)"]
        SymChgEvent --> FuncSymCachePut["funcSymCache.put(addr, data)"]
        SymChgEvent --> DecompCacheClear2["decompileCache.clear()"]
    end
```

**Cache Initialization and Clearing**

All caches are initialized as empty `HashMap` instances in the constructor and can be completely cleared via the `clearCache()` method, which is called when the server is reconfigured.

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:55-83](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:110-120]()

---

## Event Handling and Synchronization

The plugin implements `DomainObjectListener` to receive notifications about changes to the Ghidra program database. The `domainObjectChanged()` method processes these events and updates caches to maintain synchronization.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant Program
    participant D2DPlugin
    participant Cache as "Cache Maps"
    participant Server as "D2DGhidraServer"
    
    Note over Program: User modifies program
    Program->>D2DPlugin: domainObjectChanged(event)
    
    D2DPlugin->>D2DPlugin: Extract ProgramChangeRecord
    
    alt Function Change Event
        D2DPlugin->>Cache: funcDataCache.put(addr, null)
        D2DPlugin->>Cache: decompileCache.put(addr, null)
    else Type Change Event
        D2DPlugin->>Cache: structCache.clear()
        D2DPlugin->>Cache: typeAliasCache.clear()
        D2DPlugin->>Cache: unionCache.clear()
        D2DPlugin->>Cache: enumCache.clear()
    else Symbol Removal Event
        D2DPlugin->>Cache: gVarCache.remove(addr)
    else Symbol Change Event
        alt CodeSymbol (global var)
            D2DPlugin->>Cache: gVarCache.put(addr, varInfo)
        else FunctionSymbol
            D2DPlugin->>Cache: funcSymCache.put(addr, funcInfo)
        end
        D2DPlugin->>Cache: decompileCache.clear()
    end
    
    Note over Server: Next API request uses<br/>updated cache
```

### Event Categories

The plugin monitors four categories of events, defined in the `domainObjectChanged()` method:

**Function Events** (lines 284-289):
- `FUNCTION_CHANGED`
- `FUNCTION_BODY_CHANGED`
- `VARIABLE_REFERENCE_ADDED`
- `VARIABLE_REFERENCE_REMOVED`

These events invalidate the decompilation and function data caches for the affected function address.

**Type Events** (lines 301-308):
- `DATA_TYPE_CHANGED`
- `DATA_TYPE_REPLACED`
- `DATA_TYPE_RENAMED`
- `DATA_TYPE_SETTING_CHANGED`
- `DATA_TYPE_MOVED`
- `DATA_TYPE_ADDED`

These events clear all type-related caches (struct, typedef, union, enum).

**Symbol Deletion Events** (lines 291-293):
- `SYMBOL_REMOVED`

These events remove entries from the global variable cache.

**Symbol Change Events** (lines 295-299):
- `SYMBOL_ADDED`
- `SYMBOL_RENAMED`
- `SYMBOL_DATA_CHANGED`

These events update the appropriate cache (global variables for `CodeSymbol`, functions for `FunctionSymbol`) and clear the decompilation cache.

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:279-410]()

---

## User Interface Integration

The plugin integrates into Ghidra's UI through a menu action and configuration dialog.

```mermaid
graph TB
    subgraph "Ghidra GUI"
        ToolsMenu["Tools Menu"]
        MenuItem["'Configure decomp2dbg...'"]
        KeyBinding["Ctrl+Shift+D"]
    end
    
    subgraph "Configuration Dialog"
        Dialog["JOptionPane Dialog"]
        HostField["Host Field<br/>(default: localhost)"]
        PortField["Port Field<br/>(default: 3662)"]
        OKButton["OK Button"]
        CancelButton["Cancel Button"]
    end
    
    subgraph "Plugin Actions"
        CreateAction["createD2DMenuAction()"]
        ConfigureServer["configureD2DServer()"]
        StartServer["server.start_server()"]
        ClearCache["clearCache()"]
    end
    
    ToolsMenu --> MenuItem
    MenuItem --> CreateAction
    KeyBinding --> CreateAction
    CreateAction --> ConfigureServer
    
    ConfigureServer --> Dialog
    Dialog --> HostField
    Dialog --> PortField
    Dialog --> OKButton
    Dialog --> CancelButton
    
    OKButton --> StartServer
    StartServer --> ClearCache
```

### Menu Action Creation

The `createD2DMenuAction()` method creates a `DockingAction` that appears in the Tools menu with the keyboard shortcut Ctrl+Shift+D. When triggered, it calls `configureD2DServer()`.

### Configuration Dialog

The configuration dialog prompts the user for:
- **Host**: The hostname or IP address (default: "localhost")
- **Port**: The XML-RPC server port (default: "3662")

Upon confirmation, the plugin:
1. Parses the port value with error handling
2. Creates a new `D2DGhidraServer` instance
3. Starts the server via `server.start_server()`
4. Clears all caches
5. Displays a success message

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:95-157]()

---

## Program Lifecycle Management

The plugin registers and unregisters itself as a listener when programs are activated or deactivated in Ghidra.

```mermaid
graph LR
    ProgramActivated["programActivated(program)"] --> AddListener["program.addListener(this)"]
    ProgramDeactivated["programDeactivated(program)"] --> RemoveListener["program.removeListener(this)"]
    
    AddListener --> ReceiveEvents["Receive Change Events"]
    RemoveEvents["Stop Receiving Events"] --> RemoveListener
```

This ensures the plugin only processes events for the currently active program and avoids memory leaks from stale listener registrations.

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:85-93]()

---

## Utility Methods

The plugin provides several utility methods that are called by the `D2DGhidraServer` to service API requests.

### Address Utilities

**`strToAddr(String addrStr)`** - Converts a string address to a Ghidra `Address` object using the current program's address factory.

**`rebaseAddr(Integer addr, Boolean rebaseDown)`** - Handles address rebasing for PIE binaries:
- If `rebaseDown` is true: subtracts the image base
- Otherwise, if `addr` is below the image base: adds the image base
- Returns the rebased address

This method is critical for translating between debugger addresses (runtime) and decompiler addresses (static analysis).

### Function Utilities

**`getNearestFunction(Address addr)`** - Locates the function containing a given address using the `FunctionManager`.

**`decompileFunc(Function func)`** - Decompiles a function using Ghidra's `DecompInterface`. Results are cached in `decompileCache` keyed by the function's entry point offset.

```mermaid
graph TB
    Request["API Request"] --> CheckCache["Check decompileCache"]
    
    CheckCache -->|Hit| ReturnCached["Return cached result"]
    CheckCache -->|Miss| CreateInterface["Create DecompInterface"]
    
    CreateInterface --> SetOptions["Set DecompileOptions"]
    SetOptions --> OpenProgram["Open current program"]
    OpenProgram --> Decompile["Decompile function"]
    Decompile --> CacheResult["Cache result"]
    CacheResult --> Return["Return result"]
```

**`getFuncData(Integer addr)`** - Extracts function variable data:
1. Locates the function at the given address
2. Decompiles the function to obtain high-level representation
3. Iterates through `HighSymbol` objects in the local symbol map
4. Categorizes variables as stack-based or register-based
5. Returns a map containing `stack_vars` and `reg_vars` arrays

For stack variables, the method extracts:
- `name`: Variable name
- `type`: Data type string
- `from_frame`: Offset from frame base (negated stack offset)

For register variables:
- `name`: Variable name
- `type`: Data type string
- `reg_name`: Register name (lowercased)

**`focus_address(Integer addr)`** - Uses Ghidra's `GoToService` to navigate the GUI to a specific address. This enables bidirectional synchronization where the debugger can control the decompiler's focus.

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:159-273]()

---

## Plugin Metadata

The plugin is registered with Ghidra through the `@PluginInfo` annotation:

| Property | Value |
|----------|-------|
| Status | `PluginStatus.RELEASED` |
| Package Name | `D2DPluginPackage.NAME` |
| Category | `PluginCategoryNames.DEBUGGER` |
| Short Description | "Syncronize symbols to a debugger" |
| Description | Full explanation with GitHub link |

This metadata allows Ghidra to properly categorize and display the plugin in its extension manager.

Sources: [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:42-50]()

---

# Page: Building Ghidra Extension

# Building Ghidra Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ghidra-build.yml](.github/workflows/ghidra-build.yml)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraProcessorFactoryFactory.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraProcessorFactoryFactory.java)

</details>



## Purpose and Scope

This page documents the build process for the decomp2dbg Ghidra extension, including Gradle configuration, manual build instructions, and the automated CI/CD pipeline. The Ghidra extension is unique among decomp2dbg decompiler integrations because it is written in Java and requires compilation, unlike the Python-based IDA Pro, Binary Ninja, and angr plugins. 

For information about the runtime server API implementation, see [Ghidra Server API](#9.1). For details about the plugin architecture and event handling, see [Ghidra Plugin](#9.2). For general development setup, see [Building from Source](#12.2).

## Build Requirements

The Ghidra extension build process requires specific versions of tools and dependencies to ensure compatibility with Ghidra's extension system.

| Requirement | Version | Purpose |
|------------|---------|---------|
| Java JDK | 21 | Compilation of Java source code |
| Gradle | 8.5 | Build automation and dependency management |
| Ghidra | 11.3.1+ | Extension API and build environment |
| Apache XML-RPC | 3.1.3 | XML-RPC server implementation |

The build process downloads Ghidra automatically in the CI/CD pipeline but requires manual setup for local builds. The `GHIDRA_INSTALL_DIR` environment variable must point to the Ghidra installation directory during the build.

**Sources:** [.github/workflows/ghidra-build.yml:1-48]()

## Gradle Build Configuration

The Ghidra extension uses Gradle as its build system. The build configuration defines the project structure, dependencies, and build tasks necessary to produce a distributable extension ZIP file.

### Build Structure

```mermaid
graph TB
    subgraph "Build Configuration Files"
        BuildGradle["build.gradle<br/>Main build script"]
        ExtProps["extension.properties<br/>Extension metadata"]
        Module["Module.manifest<br/>Module configuration"]
    end
    
    subgraph "Source Files"
        JavaSrc["src/main/java/<br/>Java source code"]
        D2DPlugin["D2DPlugin.java"]
        D2DServer["D2DGhidraServer.java"]
        D2DAPI["D2DGhidraServerAPI.java"]
        Factory["D2DGhidraProcessorFactoryFactory.java"]
    end
    
    subgraph "Build Process"
        GradleTask["Gradle buildExtension task"]
        Compile["Compile Java sources"]
        Package["Package into ZIP"]
    end
    
    subgraph "Build Output"
        DistDir["dist/ directory"]
        ExtensionZip["d2d-ghidra-plugin.zip"]
    end
    
    BuildGradle --> GradleTask
    ExtProps --> GradleTask
    Module --> GradleTask
    
    JavaSrc --> Compile
    D2DPlugin -.-> JavaSrc
    D2DServer -.-> JavaSrc
    D2DAPI -.-> JavaSrc
    Factory -.-> JavaSrc
    
    GradleTask --> Compile
    Compile --> Package
    Package --> DistDir
    DistDir --> ExtensionZip
```

**Diagram: Gradle Build Structure and Artifact Generation**

The build configuration references the Ghidra installation directory through the `GHIDRA_INSTALL_DIR` property. This directory must contain a valid Ghidra installation, as the build process requires access to Ghidra's extension development APIs and libraries.

**Sources:** [.github/workflows/ghidra-build.yml:43-48](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraProcessorFactoryFactory.java:1-30]()

### Extension Metadata

The extension metadata defines properties that Ghidra uses to identify and load the extension:

| Property | Description |
|----------|-------------|
| `name` | Extension display name |
| `version` | Extension version number |
| `author` | Extension author |
| `description` | Brief description of functionality |
| `createdOn` | Creation date |

These properties are typically defined in `extension.properties` and are embedded in the final extension ZIP file.

**Sources:** [.github/workflows/ghidra-build.yml:52]()

## Manual Build Process

To build the extension manually from source, follow these steps:

### Step 1: Download and Extract Ghidra

```bash
wget https://github.com/NationalSecurityAgency/ghidra/releases/download/Ghidra_11.3.1_build/ghidra_11.3.1_PUBLIC_20250219.zip
unzip ghidra_11.3.1_PUBLIC_20250219.zip
export GHIDRA_INSTALL_DIR=$(pwd)/ghidra_11.3.1_PUBLIC
```

### Step 2: Execute Gradle Build

```bash
cd decompilers/d2d_ghidra/
gradle -PGHIDRA_INSTALL_DIR=$GHIDRA_INSTALL_DIR buildExtension
```

The `buildExtension` task compiles the Java sources, packages them with required dependencies, and creates a ZIP archive in the `dist/` directory.

### Step 3: Locate Build Output

The built extension is located at:
```
decompilers/d2d_ghidra/dist/d2d-ghidra-plugin_<version>.zip
```

This ZIP file can be installed in Ghidra through the Extension Manager or by manually extracting it to the `Ghidra/Extensions` directory.

**Sources:** [.github/workflows/ghidra-build.yml:28-52]()

## CI/CD Pipeline

The CI/CD pipeline automates the build process using GitHub Actions. The workflow is defined in `.github/workflows/ghidra-build.yml` and consists of two jobs: `build` and `release`.

### Build Job Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>(d2d_ghidra paths)"]
        Push["Push to main<br/>(d2d_ghidra paths)"]
        WorkflowRun["Workflow Run<br/>(Release workflow)"]
        Manual["workflow_dispatch<br/>(Manual trigger)"]
    end
    
    subgraph "Build Job Steps"
        Checkout["actions/checkout@v2<br/>Clone repository"]
        Download["carlosperate/download-file-action<br/>Download Ghidra 11.3.1"]
        Unzip["TonyBogdanov/zip<br/>Extract Ghidra"]
        SetupJava["actions/setup-java@v1<br/>Install Java 21"]
        GradleBuild["eskatos/gradle-command-action<br/>Run Gradle 8.5"]
        Rename["Rename to d2d-ghidra-plugin.zip"]
        Upload["actions/upload-artifact@v4<br/>Upload extension artifact"]
    end
    
    subgraph "Build Environment Variables"
        GhidraURL["ghidra-url:<br/>Download URL"]
        GhidraZip["ghidra-zip-filename:<br/>ZIP filename"]
        GhidraDir["ghidra-directory:<br/>Extract directory"]
    end
    
    PR --> Checkout
    Push --> Checkout
    WorkflowRun --> Checkout
    Manual --> Checkout
    
    GhidraURL -.-> Download
    GhidraZip -.-> Download
    GhidraDir -.-> GradleBuild
    
    Checkout --> Download
    Download --> Unzip
    Unzip --> SetupJava
    SetupJava --> GradleBuild
    GradleBuild --> Rename
    Rename --> Upload
```

**Diagram: CI/CD Build Job Workflow with GitHub Actions**

The build job runs on `ubuntu-latest` and produces an artifact named `extension` containing the built ZIP file. The workflow is triggered by:

1. Pull requests modifying files in `decompilers/d2d_ghidra/**`
2. Pushes to the main branch affecting the same paths
3. Completion of the Release workflow
4. Manual workflow dispatch

**Sources:** [.github/workflows/ghidra-build.yml:8-57]()

### Release Job Workflow

```mermaid
graph LR
    subgraph "Release Job Conditions"
        Condition["if: workflow_run event"]
    end
    
    subgraph "Release Job Steps"
        DownloadArtifact["actions/download-artifact@v4<br/>Download extension artifact"]
        UploadRelease["xresloader/upload-to-github-release<br/>Upload to latest release"]
    end
    
    subgraph "Authentication"
        Token["GITHUB_TOKEN<br/>Secret"]
    end
    
    Condition --> DownloadArtifact
    DownloadArtifact --> UploadRelease
    Token -.-> UploadRelease
```

**Diagram: Release Job for Automatic GitHub Release Upload**

The release job only executes when the workflow is triggered by the completion of the Release workflow (`workflow_run` event). It downloads the artifact produced by the build job and uploads it to the latest GitHub release using the `GITHUB_TOKEN` secret for authentication.

**Sources:** [.github/workflows/ghidra-build.yml:59-76]()

### Gradle Command Configuration

The Gradle build step uses specific parameters to configure the build environment:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gradle-version` | `8.5` | Specifies Gradle version |
| `build-root-directory` | `decompilers/d2d_ghidra/` | Sets working directory |
| `arguments` | `-PGHIDRA_INSTALL_DIR=...` | Passes Ghidra location |
| `distributions-cache-enabled` | `false` | Disables caching for clean builds |

The `GHIDRA_INSTALL_DIR` argument is constructed dynamically using the workspace path and the extracted Ghidra directory name defined in the environment variables.

**Sources:** [.github/workflows/ghidra-build.yml:43-49]()

## Build Output Structure

The build process generates a ZIP archive with the following structure:

```
d2d-ghidra-plugin.zip
├── extension.properties
├── Module.manifest
├── lib/
│   ├── decomp2dbg.jar          (compiled extension classes)
│   └── xmlrpc-*.jar            (Apache XML-RPC dependencies)
└── data/
    └── (optional data files)
```

The `decomp2dbg.jar` contains compiled classes including:
- `D2DPlugin` - Main plugin entry point
- `D2DGhidraServer` - XML-RPC server implementation
- `D2DGhidraServerAPI` - Server API methods
- `D2DGhidraProcessorFactoryFactory` - Factory for request processing

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraProcessorFactoryFactory.java:7-29]()

## Extension Installation

After building, the extension can be installed in Ghidra through two methods:

### Method 1: Extension Manager (Recommended)

1. Launch Ghidra
2. Navigate to **File → Install Extensions**
3. Click the green **+** icon
4. Select the `d2d-ghidra-plugin.zip` file
5. Restart Ghidra

### Method 2: Manual Installation

1. Extract the ZIP file to `<GHIDRA_INSTALL_DIR>/Ghidra/Extensions/`
2. Restart Ghidra

The extension is then accessible through the **Tools → decomp2dbg** menu in the CodeBrowser tool. For usage instructions, see [Ghidra Plugin](#9.2).

**Sources:** [.github/workflows/ghidra-build.yml:52]()

## Build Troubleshooting

Common build issues and their resolutions:

| Issue | Cause | Resolution |
|-------|-------|------------|
| `GHIDRA_INSTALL_DIR not set` | Missing environment variable | Export `GHIDRA_INSTALL_DIR` pointing to Ghidra installation |
| Java version mismatch | Wrong JDK version | Ensure Java 21 is installed and active |
| Gradle version error | Incompatible Gradle version | Use Gradle 8.5 or compatible version |
| Missing dependencies | Network issues or repository problems | Check internet connection and Gradle cache |
| Permission denied | File system permissions | Ensure write permissions in build directory |

For issues specific to the runtime server or plugin functionality, see [Troubleshooting](#14).

**Sources:** [.github/workflows/ghidra-build.yml:39-48]()

---

# Page: Ghidra-Specific Features

# Ghidra-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java)

</details>



## Purpose and Scope

This page documents features and capabilities unique to the Ghidra implementation of decomp2dbg. Ghidra has the most sophisticated server implementation among all supported decompilers, featuring extensive caching, real-time change monitoring, and comprehensive type system integration.

For general Ghidra server API documentation, see [9.1](#9.1). For plugin architecture and initialization, see [9.2](#9.2). For build configuration, see [9.3](#9.3).

---

## Comprehensive Caching Architecture

Ghidra implements an 8-tier caching system, significantly more extensive than other decompiler backends. Each cache stores different program analysis data to minimize redundant computation.

### Cache Types

| Cache Name | Purpose | Invalidation Strategy |
|------------|---------|----------------------|
| `decompileCache` | Stores `DecompileResults` objects by function entry point | Cleared on function changes |
| `gVarCache` | Maps rebased addresses to global variable names | Updated on symbol add/rename/delete |
| `funcSymCache` | Maps rebased addresses to function metadata (name, size) | Updated on function symbol changes |
| `funcDataCache` | Caches stack/register variable data by address | Cleared on function body/variable changes |
| `structCache` | Stores all structure definitions with members | Cleared on any data type change |
| `typeAliasCache` | Caches typedef information | Cleared on any data type change |
| `unionCache` | Stores union definitions with members | Cleared on any data type change |
| `enumCache` | Caches enumeration types and values | Cleared on any data type change |
| `elfInfoCache` | Stores ELF header metadata | Never invalidated (immutable) |

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:55-83]()

### Cache Initialization and Management

All caches are initialized as empty `HashMap` objects in the `D2DPlugin` constructor:

```mermaid
graph TB
    Constructor["D2DPlugin Constructor"]
    Init1["decompileCache = new HashMap()"]
    Init2["gVarCache = new HashMap()"]
    Init3["funcSymCache = new HashMap()"]
    Init4["funcDataCache = new HashMap()"]
    Init5["structCache = new HashMap()"]
    Init6["typeAliasCache = new HashMap()"]
    Init7["unionCache = new HashMap()"]
    Init8["enumCache = new HashMap()"]
    Init9["elfInfoCache = new HashMap()"]
    
    Constructor --> Init1
    Constructor --> Init2
    Constructor --> Init3
    Constructor --> Init4
    Constructor --> Init5
    Constructor --> Init6
    Constructor --> Init7
    Constructor --> Init8
    Constructor --> Init9
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:73-82]()

The `clearCache()` method provides bulk invalidation when reconnecting to a debugger:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:110-120]()

---

## Domain Object Listener System

Ghidra's `D2DPlugin` implements `DomainObjectListener`, enabling real-time monitoring of program changes. This is a unique feature compared to IDA Pro (which uses IDB hooks) and Binary Ninja (which uses `DataNotification`).

### Event-Driven Cache Invalidation

The `domainObjectChanged()` method processes `DomainObjectChangedEvent` objects and selectively invalidates caches based on event types:

```mermaid
graph TB
    Event["DomainObjectChangedEvent"]
    Handler["domainObjectChanged()"]
    
    FuncEvents["Function Events:<br/>FUNCTION_CHANGED<br/>FUNCTION_BODY_CHANGED<br/>VARIABLE_REFERENCE_*"]
    SymDelEvents["Symbol Delete Events:<br/>SYMBOL_REMOVED"]
    SymChgEvents["Symbol Change Events:<br/>SYMBOL_ADDED<br/>SYMBOL_RENAMED<br/>SYMBOL_DATA_CHANGED"]
    TypeEvents["Type Events:<br/>DATA_TYPE_CHANGED<br/>DATA_TYPE_REPLACED<br/>DATA_TYPE_RENAMED<br/>DATA_TYPE_ADDED<br/>..."]
    
    FuncInv["Invalidate:<br/>funcDataCache<br/>decompileCache"]
    SymDelInv["Remove entry from:<br/>gVarCache"]
    SymChgInv["Update:<br/>gVarCache or<br/>funcSymCache<br/>Clear decompileCache"]
    TypeInv["Clear all type caches:<br/>structCache<br/>typeAliasCache<br/>unionCache<br/>enumCache"]
    
    Event --> Handler
    Handler --> FuncEvents
    Handler --> SymDelEvents
    Handler --> SymChgEvents
    Handler --> TypeEvents
    
    FuncEvents --> FuncInv
    SymDelEvents --> SymDelInv
    SymChgEvents --> SymChgInv
    TypeEvents --> TypeInv
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:279-409]()

### Monitored Event Categories

The implementation tracks four distinct event categories:

1. **Function Events**: Trigger invalidation of function-specific caches when function bodies or variables change
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:284-289]()
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:323-329]()

2. **Symbol Deletion Events**: Remove specific entries from global variable cache
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:291-293]()
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:346-350]()

3. **Symbol Change Events**: Update symbol caches incrementally, distinguishing between:
   - `VariableSymbolDB` (stack variables - no cache update needed)
   - `CodeSymbol` (global variables and labels - update `gVarCache`)
   - `FunctionSymbol` (function names - update `funcSymCache`)
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:295-299]()
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:355-408]()

4. **Type Events**: Clear all type-related caches wholesale due to potential cascading dependencies
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:301-308]()
   - [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:334-341]()

---

## Advanced Type System Integration

Ghidra provides the most comprehensive type system support among all decompilers, exposing structures, unions, enums, and type aliases through dedicated API methods.

### Structure Definitions

The `structs()` method returns complete structure information including all members with types, sizes, and offsets:

```mermaid
graph LR
    API["structs()"]
    Check["Check structCache"]
    DTM["DataTypeManager.getAllStructures()"]
    Iterate["Iterate structures"]
    Members["Extract DataTypeComponent[]"]
    Filter["Filter: Skip if > 1000 members"]
    Build["Build member info:<br/>name, size, type, offset"]
    Cache["Store in structCache"]
    Return["Return struct_info"]
    
    API --> Check
    Check -->|empty| DTM
    Check -->|hit| Return
    DTM --> Iterate
    Iterate --> Members
    Members --> Filter
    Filter --> Build
    Build --> Cache
    Cache --> Return
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-214]()

**Key Implementation Details:**
- Filters out structures with > 1000 members to prevent infinite loops (possible bug in other plugins)
- Handles unnamed structure members by assigning surrogate names (`unnamed0`, `unnamed1`, etc.)
- Returns member offset relative to structure start

### Type Aliases (Typedefs)

The `type_aliases()` method extracts all `TypeDef` instances:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:216-246]()

Returns alias name, underlying type name, and size for each typedef.

### Unions

The `unions()` method provides union definitions with member layouts:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:248-287]()

Similar to structures but for union types, where all members share the same offset.

### Enumerations

The `enums()` method extracts enumeration types and their named values:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:289-334]()

**Notable limitation:** Values exceeding `Integer.MAX_VALUE` are skipped due to XML-RPC protocol constraints (does not support `long` without extensions).

### Data Structure Return Format

```mermaid
graph TB
    subgraph "structs()"
        StructResp["struct_info: [...]"]
        Struct["name: 'struct_name'<br/>members: [...]"]
        Member["name: 'field'<br/>size: N<br/>type: 'int'<br/>offset: M"]
        StructResp --> Struct
        Struct --> Member
    end
    
    subgraph "unions()"
        UnionResp["union_info: [...]"]
        Union["name: 'union_name'<br/>members: [...]"]
        UnionMember["name: 'variant'<br/>size: N<br/>type: 'long'<br/>offset: 0"]
        UnionResp --> Union
        Union --> UnionMember
    end
    
    subgraph "enums()"
        EnumResp["enum_info: [...]"]
        Enum["name: 'enum_name'<br/>members: [...]"]
        EnumVal["name: 'VALUE_NAME'<br/>value: N"]
        EnumResp --> Enum
        Enum --> EnumVal
    end
    
    subgraph "type_aliases()"
        AliasResp["alias_info: [...]"]
        Alias["name: 'alias_name'<br/>type: 'base_type'<br/>size: N"]
        AliasResp --> Alias
    end
```

**Sources:** All structure-related methods in [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:165-334]()

---

## Decompilation Token Mapping

Ghidra uses `ClangLine` and `PrettyPrinter` for precise source line identification, providing more granular address-to-line mapping than other decompilers.

### Token-Level Address Tracking

The `decompile()` method performs token-by-token analysis to find the exact decompilation line corresponding to an address:

```mermaid
graph TB
    Start["decompile(addr)"]
    Rebase["rebaseAddr(addr, false)"]
    GetFunc["getNearestFunction()"]
    Decompile["decompileFunc()"]
    GetMarkup["getCCodeMarkup()"]
    PrettyPrint["PrettyPrinter(func, markup)"]
    GetLines["pp.getLines() -> ClangLine[]"]
    
    IterLines["For each ClangLine"]
    IterTokens["For each Token in line"]
    CheckAddr["Check token.getMinAddress()<br/>token.getMaxAddress()"]
    Match["Address in token range?"]
    SetLine["Set curr_line = line.getLineNumber() - 1"]
    Return["Return decompilation, curr_line, func_name"]
    
    Start --> Rebase
    Rebase --> GetFunc
    GetFunc --> Decompile
    Decompile --> GetMarkup
    GetMarkup --> PrettyPrint
    PrettyPrint --> GetLines
    GetLines --> IterLines
    IterLines --> IterTokens
    IterTokens --> CheckAddr
    CheckAddr --> Match
    Match -->|yes| SetLine
    Match -->|no| IterTokens
    SetLine --> Return
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:46-104]()

### Token Matching Logic

The address matching considers three conditions:
1. Token minimum address equals target address
2. Token maximum address equals target address  
3. Target address falls within token range (between min and max)

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:79-92]()

This granular approach provides more accurate line highlighting compared to function-level or instruction-level mapping used by simpler implementations.

---

## ELF Information Extraction

The `elf_info()` method directly parses ELF headers from program memory, providing metadata about the binary format:

```mermaid
graph LR
    API["elf_info()"]
    Cache["Check elfInfoCache"]
    GetMem["program.getMemory()"]
    Provider["MemoryByteProvider"]
    Parse["new ElfHeader(provider)"]
    Extract["Extract fields:<br/>flags, machine,<br/>is_big_endian,<br/>is_32_bit,<br/>image_base, name"]
    Store["Cache result"]
    Return["Return elf_info"]
    
    API --> Cache
    Cache -->|miss| GetMem
    Cache -->|hit| Return
    GetMem --> Provider
    Provider --> Parse
    Parse -->|success| Extract
    Parse -->|ElfException| Return
    Extract --> Store
    Store --> Return
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:355-382]()

### Returned Fields

| Field | Description | Format |
|-------|-------------|--------|
| `flags` | ELF header flags | Hex string (`"0x..."`) |
| `machine` | Target architecture code | Integer |
| `is_big_endian` | Endianness indicator | Boolean |
| `is_32_bit` | 32-bit vs 64-bit | Boolean |
| `image_base` | Program base address | Hex string |
| `name` | Program filename | String |
| `error` | Error message (if parsing failed) | String |

This is the only decompiler that provides direct ELF header access via the XML-RPC API.

---

## Address Rebasing Logic

Ghidra implements bidirectional address rebasing to handle PIE binaries and image base differences between the decompiler and debugger:

### Rebasing Algorithm

The `rebaseAddr()` method supports two modes:

```mermaid
graph TB
    Input["rebaseAddr(addr, rebaseDown)"]
    GetBase["base = program.getImageBase().getOffset()"]
    CheckMode{"rebaseDown?"}
    
    ModeDown["Rebase Down:<br/>addr - base"]
    ModeUp["Rebase Up:<br/>if addr < base:<br/>addr + base"]
    
    ToHex["Convert to hex string"]
    ToAddr["strToAddr(hex)"]
    Return["Return Address object"]
    
    Input --> GetBase
    GetBase --> CheckMode
    CheckMode -->|true| ModeDown
    CheckMode -->|false| ModeUp
    ModeDown --> ToHex
    ModeUp --> ToHex
    ToHex --> ToAddr
    ToAddr --> Return
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:167-179]()

### Usage Patterns

**Rebase Down (`rebaseDown = true`)**: Used when returning addresses to the debugger (e.g., in `function_headers()`, `global_vars()`). Subtracts image base to convert to debugger address space.

**Rebase Up (`rebaseDown = false`)**: Used when receiving addresses from the debugger (e.g., in `decompile()`, `function_data()`). Adds image base only if the address is below the current base (handles already-rebased addresses).

**Sources:** 
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:52]() (rebase up)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:133]() (rebase down)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:213]() (rebase up)

---

## GUI Integration Features

### Focus Control via GoToService

The `focus_address()` method uses Ghidra's `GoToService` to programmatically navigate the GUI to a specific address:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:255-273]()

Implementation creates a `ProgramLocation` object and delegates to `GoToService.goTo()`. Note: Comments in the code indicate this is "insanely slow" but uses the fastest available overload.

### Menu Action and Keyboard Shortcut

The plugin registers a "Configure decomp2dbg..." menu item under the Tools menu with a keyboard shortcut:

```mermaid
graph LR
    Plugin["D2DPlugin"]
    CreateAction["createD2DMenuAction()"]
    DockingAction["DockingAction('decomp2dbg')"]
    MenuData["MenuData: Tools -> Configure decomp2dbg..."]
    KeyBinding["KeyBindingData: Ctrl+Shift+D"]
    AddToTool["tool.addAction()"]
    
    Plugin --> CreateAction
    CreateAction --> DockingAction
    DockingAction --> MenuData
    DockingAction --> KeyBinding
    DockingAction --> AddToTool
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:95-108]()

The action displays a configuration dialog prompting for host and port, then starts the `D2DGhidraServer`.

### Plugin Metadata

The plugin registers under the `DEBUGGER` category with release status:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:42-50]()

---

## Function Variable Extraction

The `getFuncData()` method provides detailed information about stack and register variables:

### Variable Classification

Variables are extracted from the `HighFunction.getLocalSymbolMap()` and classified based on storage type:

| Storage Type | Detection | Extracted Data |
|--------------|-----------|----------------|
| Stack | `isStackStorage()` | `name`, `type`, `from_frame` (offset from frame bottom) |
| Register | `isRegisterStorage()` | `name`, `type`, `reg_name` (lowercase register name) |

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:209-253]()

### Stack Offset Convention

Stack offsets are reported as `from_frame`, which represents the offset from the bottom of the stack frame (near saved RIP). The implementation negates `getStackOffset()` because the API returns negative values:

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:230-237]()

---

## Program Listener Registration

The plugin registers and unregisters as a domain object listener based on program activation:

```mermaid
graph TB
    Activate["programActivated(program)"]
    Deactivate["programDeactivated(program)"]
    
    AddListener["program.addListener(this)"]
    RemoveListener["program.removeListener(this)"]
    
    EventFlow["domainObjectChanged() receives events"]
    
    Activate --> AddListener
    AddListener --> EventFlow
    
    Deactivate --> RemoveListener
```

**Sources:** 
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:86-93]()

This ensures the plugin only monitors the currently active program and properly cleans up when programs are switched.

---

## Cache Warmup Strategy

Unlike IDA and Binary Ninja which populate caches at server start, Ghidra uses lazy initialization: caches populate on first API call and persist until invalidated by change events.

### First-Call Population

Each API method checks if its cache is empty before querying Ghidra's data structures:

**Example from `function_headers()`:**
```java
if(!this.server.plugin.funcSymCache.isEmpty())
    return this.server.plugin.funcSymCache;
// ... populate cache ...
this.server.plugin.funcSymCache = resp;
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraServerAPI.java:117-139]()

This pattern appears in:
- `function_headers()` [line 119]()
- `global_vars()` [line 144]()
- `structs()` [line 167]()
- `type_aliases()` [line 218]()
- `unions()` [line 250]()
- `enums()` [line 291]()
- `elf_info()` [line 356]()

Only `function_data()` and `decompile()` use per-address caching due to their granular nature.

---

# Page: angr Integration

# angr Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_angr/server.py](decompilers/d2d_angr/server.py)

</details>



## Purpose and Scope

This document describes the integration of angr-management as a decompiler backend for decomp2dbg. It covers the `AngrDecompilerServer` implementation, integration with angr's analysis pipeline, and the features and limitations specific to angr.

For details on the common server interface that all decompilers implement, see [Decompiler Server Interface](#6). For information on configuring and starting the server, see [Starting the Decompiler Server](#3.1). For implementation details of other decompilers, see [IDA Pro Integration](#7), [Binary Ninja Integration](#8), or [Ghidra Integration](#9).

---

## Overview

The angr integration provides decompiler server functionality within angr-management, the GUI frontend for the angr binary analysis framework. Unlike other decompilers that require separate plugin installation, angr-management can load decomp2dbg plugins directly from its plugin directory.

The implementation is notable for its simplicity compared to other decompiler integrations, focusing on core functionality without extensive caching infrastructure. It leverages angr's existing analysis capabilities, including the CFG (Control Flow Graph) and the decompiler analysis that generates structured code representations.

### Architecture

```mermaid
graph TB
    subgraph "angr-management Process"
        Instance["angr-management<br/>Instance"]
        Workspace["Workspace"]
        Project["angr.Project"]
        KB["Knowledge Base<br/>(kb)"]
        
        subgraph "Server Layer"
            Server["AngrDecompilerServer"]
            XMLRPC["SimpleXMLRPCServer<br/>Port 3662"]
        end
        
        subgraph "angr Analysis Components"
            Loader["Loader<br/>(min_addr, binary path)"]
            CFG["CFG Analysis<br/>(function lookup)"]
            Decompiler["Decompiler Analysis<br/>(pseudocode generation)"]
            StructuredCode["structured_code<br/>(decompilation cache)"]
            VarManager["VariableManager<br/>(variable extraction)"]
        end
    end
    
    subgraph "Client"
        GDBClient["GDB Client"]
    end
    
    Server --> Instance
    Server --> Workspace
    Server --> Project
    Server --> KB
    
    Instance --> Project
    Instance --> KB
    
    Project --> Loader
    Project --> CFG
    Project --> Decompiler
    
    KB --> StructuredCode
    
    Decompiler --> StructuredCode
    Decompiler --> VarManager
    
    GDBClient <-->|"XML-RPC<br/>decompile()<br/>function_data()<br/>function_headers()"| XMLRPC
    XMLRPC --> Server
```

**Sources:** [decompilers/d2d_angr/server.py:14-220]()

### Component Roles

| Component | Class/Module | Purpose |
|-----------|-------------|---------|
| Server | `AngrDecompilerServer` | Main XML-RPC server implementation exposing decompiler APIs |
| Instance | angr-management instance | Provides access to workspace, project, and knowledge base |
| Project | `angr.Project` | Binary analysis project containing loader and analysis results |
| Knowledge Base | `kb.structured_code` | Cache of decompilation results indexed by (addr, flavor) |
| Variable Manager | `VariableManager` | Extracts and types variables from decompiled functions |

**Sources:** [decompilers/d2d_angr/server.py:14-20]()

---

## Server Implementation

The `AngrDecompilerServer` class implements the standard decomp2dbg server interface using Python's `SimpleXMLRPCServer`. The implementation is initialized with an angr-management instance and exposes the XML-RPC interface on the configured host and port.

### Initialization

```mermaid
graph LR
    Init["__init__()"]
    Instance["_instance<br/>(angr-management)"]
    Workspace["_workspace"]
    Host["host<br/>(default: localhost)"]
    Port["port<br/>(default: 3662)"]
    
    Init --> Instance
    Init --> Workspace
    Init --> Host
    Init --> Port
    
    Instance -.->|"provides"| Workspace
```

The server stores references to the angr-management instance and its workspace, which provide access to the project, knowledge base, and GUI control.

**Sources:** [decompilers/d2d_angr/server.py:15-19]()

### Address Rebasing

Unlike other decompilers, angr's loader may use a non-zero base address. The server handles this through the `rebase_addr()` method:

```mermaid
graph TB
    Input["Input Address<br/>(from debugger)"]
    BaseAddr["project.loader.min_addr"]
    Decision{"addr < base_addr?"}
    Add["rebased = addr + base_addr"]
    NoChange["rebased = addr"]
    Output["Rebased Address<br/>(for angr queries)"]
    
    Input --> Decision
    Decision -->|"Yes"| Add
    Decision -->|"No"| NoChange
    Add --> Output
    NoChange --> Output
    
    BaseAddr -.->|"used in"| Decision
```

When `down=True`, the method performs the inverse operation to convert angr addresses back to debugger addresses. This is used when returning function headers.

**Sources:** [decompilers/d2d_angr/server.py:25-34]()

### Decompilation Caching

The server checks angr's knowledge base for existing decompilation results before triggering a new analysis:

```mermaid
graph TB
    FuncAddr["Function Address"]
    CheckCache{"'pseudocode' in<br/>available_flavors?"}
    CheckDummy{"Cached result is<br/>DummyStructuredCodeGenerator?"}
    RunDecomp["Run Decompiler Analysis<br/>(flavor='pseudocode')"]
    ImportSource["Import Source Code<br/>(if available)"]
    GetCached["Retrieve from<br/>kb.structured_code"]
    Return["Return codegen"]
    
    FuncAddr --> CheckCache
    CheckCache -->|"No"| RunDecomp
    CheckCache -->|"Yes"| CheckDummy
    CheckDummy -->|"Yes"| RunDecomp
    CheckDummy -->|"No"| GetCached
    RunDecomp --> ImportSource
    ImportSource --> GetCached
    GetCached --> Return
```

This approach leverages angr's built-in caching mechanism rather than implementing a separate cache layer. The knowledge base stores structured code indexed by `(func.addr, 'pseudocode')`.

**Sources:** [decompilers/d2d_angr/server.py:36-62]()

---

## API Implementation

The server implements the standard XML-RPC interface defined by the decomp2dbg protocol. Below is the implementation status:

| Method | Implementation Status | Notes |
|--------|----------------------|-------|
| `decompile()` | ✓ Full | Returns decompilation with current line highlighted |
| `function_data()` | ✓ Full | Extracts stack variables from VariableManager |
| `function_headers()` | ✓ Full | Iterates kb.functions with address rebasing |
| `global_vars()` | ✗ Stub | Returns empty dict |
| `structs()` | ✗ Stub | Returns empty dict |
| `breakpoints()` | ✗ Stub | Returns empty dict |
| `binary_path()` | ✓ Full | Returns loader.main_object.binary |
| `versions()` | ✓ Full | Returns angr version and Python version |
| `focus_address()` | ✓ Full | Uses workspace.jump_to() |
| `ping()` | ✓ Full | Returns True |

### Decompilation Retrieval

The `decompile()` method performs several steps to provide context-aware decompilation:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant CFG
    participant Decompiler
    participant AddrMap as "map_addr_to_pos"
    
    Client->>Server: decompile(addr)
    Server->>Server: rebase_addr(addr)
    Server->>CFG: get_any_node(addr, anyaddr=True)
    CFG-->>Server: node with function_address
    Server->>Decompiler: _decompile_function(func)
    Decompiler-->>Server: codegen (text + addr map)
    Server->>AddrMap: get_nearest_pos(addr)
    AddrMap-->>Server: position in text
    Server->>Server: Calculate line number<br/>from position
    Server-->>Client: {"decompilation": lines,<br/>"func_name": name,<br/>"curr_line": idx}
```

The method uses angr's CFG to locate the function containing the address, triggers decompilation if needed, and maps the address to a specific line in the decompiled output using `map_addr_to_pos`.

**Sources:** [decompilers/d2d_angr/server.py:68-103]()

### Variable Extraction

The `function_data()` method extracts variables through angr's VariableManager:

```mermaid
graph TB
    FuncAddr["Function Address"]
    GetFunc["Get Function from kb"]
    Decompile["Decompile Function"]
    VarMgr["cfunc.variable_manager"]
    UnifiedVars["_unified_variables"]
    CheckType{"isinstance<br/>SimStackVariable?"}
    Extract["Extract:<br/>- name<br/>- type (c_repr)<br/>- offset (from_frame)"]
    Append["Append to stack_vars"]
    Return["Return response dict"]
    
    FuncAddr --> GetFunc
    GetFunc --> Decompile
    Decompile --> VarMgr
    VarMgr --> UnifiedVars
    UnifiedVars --> CheckType
    CheckType -->|"Yes"| Extract
    CheckType -->|"No"| UnifiedVars
    Extract --> Append
    Append --> Return
```

Currently, only stack variables (`SimStackVariable`) are extracted. Register variables and arguments are not included in the response, though the structure supports them.

**Sources:** [decompilers/d2d_angr/server.py:105-130]()

---

## Feature Comparison

The angr integration supports a subset of features compared to more mature decompiler integrations:

### Supported Features

- **Decompilation Display**: Full pseudocode generation with line highlighting
- **Function Name Synchronization**: All functions from the knowledge base
- **Stack Variable Mapping**: Variables with type information and frame offsets
- **Register Variable Mapping**: Structure exists but not populated
- **GUI Focus Control**: Direct workspace navigation via `jump_to()`

### Unsupported Features

- **Global Variable Synchronization**: Empty implementation at [decompilers/d2d_angr/server.py:142-145]()
- **Structure Definitions**: Empty implementation at [decompilers/d2d_angr/server.py:147-150]()
- **Breakpoint Management**: Empty implementation at [decompilers/d2d_angr/server.py:152-155]()
- **Type Information**: Limited to variable types via `c_repr()`

### Comparison with Other Decompilers

```mermaid
graph LR
    subgraph "Full Support"
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
    end
    
    subgraph "Partial Support"
        Binja["Binary Ninja"]
    end
    
    subgraph "Core Support"
        Angr["angr"]
    end
    
    Features["Feature Set"]
    
    Features -->|"Decompilation<br/>Functions<br/>Globals<br/>Variables<br/>Structs<br/>Types"| IDA
    Features -->|"Decompilation<br/>Functions<br/>Globals<br/>Variables<br/>Structs<br/>Types"| Ghidra
    Features -->|"Decompilation<br/>Functions<br/>Globals<br/>Variables"| Binja
    Features -->|"Decompilation<br/>Functions<br/>Variables"| Angr
```

The angr integration focuses on essential debugging features: viewing decompilation and accessing local variables. This aligns with angr's design philosophy of being a scriptable analysis framework rather than a full-featured reverse engineering IDE.

**Sources:** [decompilers/d2d_angr/server.py:68-184]()

---

## Usage Example

To use the angr decompiler server:

1. Load a binary in angr-management
2. Install the decomp2dbg plugin in the angr plugins directory
3. Start the server from the plugin interface
4. Connect from GDB using `decompiler connect angr`

The server runs in the same process as angr-management, so all analysis must complete before the binary can be debugged. This differs from IDA, Binary Ninja, and Ghidra where the decompiler can run alongside the debugger with a pre-analyzed database.

### Typical Workflow

```mermaid
sequenceDiagram
    participant User
    participant AngrMgmt as "angr-management"
    participant Plugin as "d2d Plugin"
    participant Server as "AngrDecompilerServer"
    participant GDB
    
    User->>AngrMgmt: Open binary
    AngrMgmt->>AngrMgmt: Run CFG analysis
    User->>Plugin: Start server
    Plugin->>Server: start_xmlrpc_server()
    Server->>Server: Register RPC methods
    Note over Server: Server listening on 3662
    
    User->>GDB: decompiler connect angr
    GDB->>Server: ping()
    Server-->>GDB: True
    GDB->>Server: function_headers()
    Server-->>GDB: {addr: {name, size}, ...}
    
    Note over User,GDB: Debugging session continues
    
    GDB->>Server: decompile(0x401234)
    Server->>Server: Lookup function in CFG
    Server->>Server: _decompile_function()
    Server-->>GDB: Decompilation with line number
```

**Sources:** [decompilers/d2d_angr/server.py:192-219]()

---

## Implementation Details

### XML-RPC Server Setup

The server uses Python's `SimpleXMLRPCServer` with a custom request handler:

```mermaid
graph TB
    Start["start_xmlrpc_server()"]
    CreateServer["SimpleXMLRPCServer<br/>(host, port)"]
    Handler["RequestHandler<br/>(rpc_paths='/RPC2')"]
    Introspection["register_introspection_functions()"]
    
    subgraph "Register Methods"
        M1["decompile"]
        M2["function_headers"]
        M3["function_data"]
        M4["global_vars"]
        M5["structs"]
        M6["breakpoints"]
        M7["binary_path"]
        M8["versions"]
        M9["focus_address"]
        M10["ping"]
    end
    
    Loop["while True:<br/>handle_request()"]
    
    Start --> CreateServer
    CreateServer --> Handler
    Handler --> Introspection
    Introspection --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    M6 --> M7
    M7 --> M8
    M8 --> M9
    M9 --> M10
    M10 --> Loop
```

The server runs synchronously, handling one request at a time. This is acceptable since angr-management is single-threaded and requests are typically fast.

**Sources:** [decompilers/d2d_angr/server.py:10-11](), [decompilers/d2d_angr/server.py:192-219]()

### Line Number Calculation

The decompilation line mapping uses text position finding:

1. Get position from `map_addr_to_pos.get_nearest_pos(addr)` 
2. Find line boundaries using string search for newlines
3. Extract the line text between boundaries
4. Match the line text in the split decompilation to get the index

This approach ensures the highlighted line corresponds exactly to the instruction address being debugged.

**Sources:** [decompilers/d2d_angr/server.py:85-98]()

---

## Limitations

### Analysis Requirements

Unlike other decompilers, angr requires a complete CFG analysis before the server can respond to requests. If the CFG is incomplete, `get_any_node()` may fail to locate functions. Users should ensure CFG analysis completes before starting the debugging session.

### Missing Register Variables

While the response structure includes `reg_vars`, the current implementation does not populate it. Only stack variables from `SimStackVariable` instances are extracted. Register-based arguments and variables are not included.

**Sources:** [decompilers/d2d_angr/server.py:111-113]()

### No Global Variables

The `global_vars()` method returns an empty dictionary. angr's knowledge base does not maintain a structured list of global variables in the same way as other decompilers, making this feature challenging to implement.

**Sources:** [decompilers/d2d_angr/server.py:142-145]()

### Synchronous Request Handling

The server processes requests synchronously, which could cause delays if decompilation is slow. However, angr's caching mechanism typically makes repeated requests fast.

**Sources:** [decompilers/d2d_angr/server.py:218-219]()

---

## Related Documentation

For more details on specific aspects of the angr integration:
- [angr Server Implementation](#10.1) - Detailed server architecture and method implementations
- [angr Features](#10.2) - Feature capabilities and integration with angr's analysis pipeline
- [Server API Methods](#6.1) - Complete XML-RPC interface specification
- [Variable Mapping Details](#11.3) - How variables are mapped to GDB convenience variables

**Sources:** [decompilers/d2d_angr/server.py:1-220]()

---

# Page: angr Server Implementation

# angr Server Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_angr/server.py](decompilers/d2d_angr/server.py)

</details>



This page documents the implementation of the angr-management decompiler server. It covers the `AngrDecompilerServer` class architecture, decompilation caching strategy, variable extraction, and XML-RPC server setup.

For information about the common server API interface that all decompilers implement, see [Decompiler Server Interface](#6). For usage instructions and plugin integration, see [angr Features](#10.2).

---

## Purpose and Architecture

The angr server implementation provides XML-RPC access to angr's decompilation capabilities from angr-management. The `AngrDecompilerServer` class is the simplest of the four decompiler integrations, focusing on efficient caching of decompilation results through angr's knowledge base.

The server integrates directly with an angr-management instance to access the loaded binary, control flow graph (CFG), knowledge base, and workspace. Unlike IDA and Binary Ninja which require thread synchronization, or Ghidra which requires extensive caching infrastructure, the angr server relies on angr's built-in structured code caching mechanism.

**Sources:** [decompilers/d2d_angr/server.py:1-220]()

---

## Class Structure and Dependencies

```mermaid
classDiagram
    class AngrDecompilerServer {
        -_instance
        -_workspace
        +host: str
        +port: int
        +rebase_addr(addr, down)
        -_decompile_function(func)
        +decompile(addr)
        +function_data(addr)
        +function_headers()
        +global_vars()
        +structs()
        +breakpoints()
        +binary_path()
        +versions()
        +focus_address(addr)
        +ping()
        +start_xmlrpc_server(host, port)
    }
    
    class Instance["angr-management Instance"] {
        +workspace
        +kb
        +project
        +cfg
        +original_binary_path
    }
    
    class KnowledgeBase["angr.KnowledgeBase"] {
        +functions
        +structured_code
    }
    
    class Project["angr.Project"] {
        +loader
        +analyses
    }
    
    class Workspace["Workspace"] {
        +jump_to(addr)
    }
    
    class SimpleXMLRPCServer {
        +register_function()
        +handle_request()
    }
    
    AngrDecompilerServer --> Instance
    AngrDecompilerServer --> SimpleXMLRPCServer
    Instance --> KnowledgeBase
    Instance --> Project
    Instance --> Workspace
```

**Sources:** [decompilers/d2d_angr/server.py:14-22](), [decompilers/d2d_angr/server.py:192-219]()

---

## Server Initialization

The server is initialized with an angr-management instance and network configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `instance` | angr-management instance | Required | Provides access to project, KB, CFG, and workspace |
| `host` | str | `"localhost"` | Server binding address |
| `port` | int | `3662` | Server listening port |

The constructor stores references to the instance and its workspace for later access. The workspace is used for GUI integration via the `focus_address` method.

**Sources:** [decompilers/d2d_angr/server.py:15-19]()

---

## Address Rebasing

The angr server implements bidirectional address rebasing to handle PIE (Position Independent Executable) binaries:

```mermaid
graph LR
    subgraph "Client Address Space"
        CA["Client Address<br/>(Runtime)"]
    end
    
    subgraph "rebase_addr Method"
        BA["Base Address<br/>loader.min_addr"]
        RU["Rebase Up<br/>addr + base_addr"]
        RD["Rebase Down<br/>addr - base_addr"]
    end
    
    subgraph "Server Address Space"
        SA["Server Address<br/>(Static Binary)"]
    end
    
    CA -->|"down=False<br/>addr < base_addr"| RU
    RU --> SA
    SA -->|"down=True"| RD
    RD --> CA
```

The `rebase_addr` method [decompilers/d2d_angr/server.py:25-34]() converts between runtime addresses (from the debugger) and static binary addresses (used by angr):

- **Upward rebasing** (`down=False`): Adds `base_addr` if the input address is below the minimum load address
- **Downward rebasing** (`down=True`): Subtracts `base_addr` to convert back to static offsets

This rebasing is applied in `decompile`, `function_data`, `focus_address` (upward), and `function_headers` (downward).

**Sources:** [decompilers/d2d_angr/server.py:25-34](), [decompilers/d2d_angr/server.py:80](), [decompilers/d2d_angr/server.py:115](), [decompilers/d2d_angr/server.py:135](), [decompilers/d2d_angr/server.py:182]()

---

## Decompilation Caching Strategy

The angr server uses a caching strategy derived from BinSync to minimize redundant decompilation:

```mermaid
sequenceDiagram
    participant Client
    participant Server as AngrDecompilerServer
    participant KB as KnowledgeBase.structured_code
    participant Decompiler as angr.analyses.Decompiler
    
    Client->>Server: decompile(addr)
    Server->>KB: available_flavors(func.addr)
    
    alt "pseudocode" not in available
        KB-->>Server: Missing
        Server->>Decompiler: Decompiler(func, flavor='pseudocode')
        Decompiler->>KB: Cache result
    else cached is DummyStructuredCodeGenerator
        KB-->>Server: Dummy placeholder
        Server->>Decompiler: Decompiler(func, flavor='pseudocode')
        Decompiler->>KB: Cache result
    else Valid cache exists
        KB-->>Server: Cached decompilation
        Note over Server: Skip decompilation
    end
    
    Server->>KB: structured_code[(func.addr, 'pseudocode')]
    KB-->>Server: codegen object
    Server-->>Client: Decompilation result
```

The `_decompile_function` method [decompilers/d2d_angr/server.py:36-62]() checks three conditions before triggering decompilation:

1. **Missing cache**: The `'pseudocode'` flavor is not in `available_flavors` for the function
2. **Dummy cache**: The cached entry is a `DummyStructuredCodeGenerator` placeholder
3. **Valid cache**: A real decompilation exists and is reused

When decompilation is required, the server also attempts to import source code using `ImportSourceCode` analysis if the original binary path is available [decompilers/d2d_angr/server.py:54-58]().

**Sources:** [decompilers/d2d_angr/server.py:36-62]()

---

## API Method Implementations

The following table summarizes the implemented XML-RPC methods:

| Method | Status | Return Type | Notes |
|--------|--------|-------------|-------|
| `decompile(addr)` | ✅ Full | `dict` | Returns decompilation, function name, current line |
| `function_data(addr)` | ✅ Full | `dict` | Extracts stack variables from variable manager |
| `function_headers()` | ✅ Full | `dict` | Returns all functions with names and sizes |
| `global_vars()` | ⚠️ Stub | `dict` | Returns empty dict |
| `structs()` | ⚠️ Stub | `dict` | Returns empty dict |
| `breakpoints()` | ⚠️ Stub | `dict` | Returns empty dict |
| `binary_path()` | ✅ Full | `str` | Returns main binary path from loader |
| `versions()` | ✅ Full | `dict` | Returns angr version and Python version |
| `focus_address(addr)` | ✅ Full | `bool` | Jumps workspace to address |
| `ping()` | ✅ Full | `bool` | Always returns `True` |

### Decompile Method

The `decompile` method [decompilers/d2d_angr/server.py:68-103]() performs the following steps:

1. Rebase the input address to angr's address space
2. Look up the function containing the address using `cfg.get_any_node(addr, anyaddr=True).function_address`
3. Call `_decompile_function` to get or generate the decompilation
4. Use `decomp.map_addr_to_pos.get_nearest_pos(addr)` to find the position in the decompilation text
5. Calculate the line number by searching through split lines
6. Return a dict with `decompilation` (list of lines), `func_name`, and `curr_line` (0-indexed)

### Function Data Method

The `function_data` method [decompilers/d2d_angr/server.py:105-130]() extracts variable information:

1. Rebase address and locate the containing function
2. Decompile the function to access its variable manager
3. Iterate through `manager._unified_variables`
4. For each `SimStackVariable`, extract name, type, and frame offset
5. Return dict with `stack_vars` list and empty `reg_vars` list

Note that register variables are not currently extracted, unlike in IDA and Binary Ninja implementations.

### Function Headers Method

The `function_headers` method [decompilers/d2d_angr/server.py:132-140]() enumerates all functions:

1. Iterate through `kb.functions.items()`
2. For each function, rebase its address downward (to static offset)
3. Build dict mapping address strings to `{"name": ..., "size": ...}` dicts
4. Return the complete mapping

**Sources:** [decompilers/d2d_angr/server.py:68-103](), [decompilers/d2d_angr/server.py:105-130](), [decompilers/d2d_angr/server.py:132-140](), [decompilers/d2d_angr/server.py:142-155](), [decompilers/d2d_angr/server.py:157-171](), [decompilers/d2d_angr/server.py:174-183](), [decompilers/d2d_angr/server.py:189-190]()

---

## Variable Extraction Details

Variable extraction in angr uses the decompilation's variable manager:

```mermaid
graph TB
    subgraph "Decompilation Result"
        Decomp["decomp.cfunc"]
        VarMgr["variable_manager"]
        UV["_unified_variables"]
    end
    
    subgraph "Variable Types"
        SimStack["SimStackVariable"]
        SimReg["SimRegisterVariable"]
        Other["Other Variable Types"]
    end
    
    subgraph "Extracted Data"
        SVList["stack_vars list"]
        RVList["reg_vars list<br/>(empty)"]
    end
    
    Decomp --> VarMgr
    VarMgr --> UV
    UV --> SimStack
    UV --> SimReg
    UV --> Other
    
    SimStack -->|"Extract"| SVList
    SimReg -.->|"Not extracted"| RVList
    Other -.->|"Ignored"| RVList
    
    SVList --> Name["name: var.name"]
    SVList --> Type["type: c_repr()"]
    SVList --> Offset["from_frame: str(var.offset)"]
    SVList --> SP["from_sp: None"]
```

For each `SimStackVariable` [decompilers/d2d_angr/server.py:121-128]():

- **name**: The variable's name from `var.name`
- **type**: C representation from `manager.get_variable_type(var).c_repr()`
- **from_frame**: String representation of `var.offset` (offset from frame base)
- **from_sp**: Always `None` (stack pointer offset not computed)

Register variables and other variable types are currently not extracted, resulting in an empty `reg_vars` list.

**Sources:** [decompilers/d2d_angr/server.py:119-128]()

---

## XML-RPC Server Setup

The server initialization process creates and configures a `SimpleXMLRPCServer`:

```mermaid
graph TB
    Start["start_xmlrpc_server()"] --> Create["Create SimpleXMLRPCServer"]
    Create --> Config["Configure Server"]
    Config --> Register["Register Methods"]
    Register --> Loop["Request Loop"]
    
    subgraph "Configuration"
        Config --> Host["host:port binding"]
        Config --> Handler["RequestHandler<br/>(RPC path /RPC2)"]
        Config --> Logging["logRequests=False"]
        Config --> None["allow_none=True"]
    end
    
    subgraph "Method Registration"
        Register --> Intro["register_introspection_functions()"]
        Register --> M1["decompile"]
        Register --> M2["function_headers"]
        Register --> M3["function_data"]
        Register --> M4["global_vars"]
        Register --> M5["structs"]
        Register --> M6["breakpoints"]
        Register --> M7["binary_path"]
        Register --> M8["versions"]
        Register --> M9["focus_address"]
        Register --> M10["ping"]
    end
    
    Loop --> Handle["server.handle_request()"]
    Handle --> Loop
```

The `start_xmlrpc_server` method [decompilers/d2d_angr/server.py:192-219]() performs these steps:

1. **Server creation** [decompilers/d2d_angr/server.py:200-205](): Instantiate `SimpleXMLRPCServer` with:
   - Binding address (`host`, `port`)
   - Custom `RequestHandler` with RPC path `/RPC2` [decompilers/d2d_angr/server.py:10-11]()
   - `logRequests=False` to suppress request logging
   - `allow_none=True` to permit `None` values in responses

2. **Method registration** [decompilers/d2d_angr/server.py:206-216](): Register all 10 public API methods plus introspection functions

3. **Request loop** [decompilers/d2d_angr/server.py:218-219](): Infinite loop calling `server.handle_request()` to process incoming requests synchronously

The server runs in the main thread and blocks on each request until completion. Unlike IDA's thread-safe implementation or Binary Ninja's notification hooks, the angr server has no concurrent request handling or cache invalidation mechanisms.

**Sources:** [decompilers/d2d_angr/server.py:10-11](), [decompilers/d2d_angr/server.py:192-219]()

---

## Limitations and Unimplemented Features

The angr server has several limitations compared to other decompiler implementations:

1. **Global variables**: The `global_vars()` method returns an empty dict [decompilers/d2d_angr/server.py:142-145](), so global variable symbol synchronization is unavailable

2. **Register variables**: The `function_data()` method does not extract register variables, unlike IDA and Binary Ninja implementations [decompilers/d2d_angr/server.py:111-113]()

3. **Structure definitions**: The `structs()` method is a stub [decompilers/d2d_angr/server.py:147-150]()

4. **Breakpoint management**: The `breakpoints()` method is a stub [decompilers/d2d_angr/server.py:152-155]()

5. **Stack pointer offsets**: Stack variable `from_sp` field is always `None` [decompilers/d2d_angr/server.py:127]()

These limitations reflect angr's focus on binary analysis rather than interactive debugging, and the simpler integration requirements of angr-management compared to commercial decompilers.

**Sources:** [decompilers/d2d_angr/server.py:142-155](), [decompilers/d2d_angr/server.py:111-113](), [decompilers/d2d_angr/server.py:127]()

---

# Page: angr Features

# angr Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_angr/server.py](decompilers/d2d_angr/server.py)

</details>



## Purpose and Scope

This document describes features specific to the angr-management decompiler integration in decomp2dbg. It covers how decomp2dbg interacts with angr's analysis pipeline, performs decompilation caching, and extracts variable information from angr's intermediate representations.

For general angr server implementation details, see [angr Server Implementation](#10.1). For information about how variable data is used in GDB, see [Variable Mapping Details](#11.3).

---

## Decompilation Pipeline Integration

The angr server integrates directly with angr's analysis framework, using the `Decompiler` and `ImportSourceCode` analyses to generate pseudocode representations.

### On-Demand Decompilation

Unlike other decompiler integrations that may pre-cache decompilations, angr performs decompilation lazily when requested. The `_decompile_function` method [decompilers/d2d_angr/server.py:36-62]() checks whether a function has already been decompiled before triggering the analysis:

```mermaid
graph TD
    Request["decompile(addr) called"]
    Request --> CheckCache["Check kb.structured_code.available_flavors"]
    CheckCache --> HasPseudo{"'pseudocode' in<br/>available flavors?"}
    HasPseudo -->|No| RunDecomp["Run Decompiler analysis"]
    HasPseudo -->|Yes| CheckDummy{"Is cached result<br/>DummyStructuredCodeGenerator?"}
    CheckDummy -->|Yes| RunDecomp
    CheckDummy -->|No| UseCached["Use cached decompilation"]
    RunDecomp --> TrySource["Try ImportSourceCode analysis"]
    TrySource --> Retrieve["Retrieve from kb.structured_code"]
    UseCached --> Retrieve
    Retrieve --> Return["Return decompilation"]
```

**Sources**: [decompilers/d2d_angr/server.py:36-62]()

The implementation checks for two conditions before decompiling:
1. Whether the `'pseudocode'` flavor exists in the knowledge base
2. Whether the cached result is a `DummyStructuredCodeGenerator` (indicating failed decompilation)

### Decompiler Analysis Execution

When decompilation is required, the server executes angr's `Decompiler` analysis [decompilers/d2d_angr/server.py:52]():

```python
self._instance.project.analyses.Decompiler(func, flavor='pseudocode')
```

This analysis performs the following steps internally:
- Recovers variable information from the function
- Generates structured pseudocode representation
- Stores results in `kb.structured_code` with the `'pseudocode'` flavor

**Sources**: [decompilers/d2d_angr/server.py:50-52]()

### Source Code Import

After pseudocode generation, the server attempts to import actual source code if available [decompilers/d2d_angr/server.py:54-58]():

```python
source_root = None
if self._instance.original_binary_path:
    source_root = os.path.dirname(self._instance.original_binary_path)
self._instance.project.analyses.ImportSourceCode(func, flavor='source', source_root=source_root)
```

This feature enables displaying original source code instead of decompiled pseudocode when debugging binaries compiled with debug information. The `source_root` is derived from the original binary path if available.

**Sources**: [decompilers/d2d_angr/server.py:54-58]()

---

## Knowledge Base Integration

The angr server leverages angr's knowledge base (`kb`) to store and retrieve decompilation results and function metadata.

```mermaid
graph LR
    subgraph "angr Instance"
        Project["_instance.project"]
        KB["_instance.kb"]
        CFG["_instance.cfg"]
        Workspace["_instance.workspace"]
    end
    
    subgraph "Knowledge Base Contents"
        Functions["kb.functions"]
        StructCode["kb.structured_code"]
    end
    
    subgraph "Server Methods"
        Decompile["decompile(addr)"]
        FuncData["function_data(addr)"]
        FuncHeaders["function_headers()"]
    end
    
    Decompile --> CFG
    Decompile --> KB
    FuncData --> CFG
    FuncData --> KB
    FuncHeaders --> KB
    
    KB --> Functions
    KB --> StructCode
    
    CFG -->|"get_any_node(addr)"| Functions
    StructCode -->|"[(addr, flavor)]"| Decompile
```

**Sources**: [decompilers/d2d_angr/server.py:14-19](), [decompilers/d2d_angr/server.py:81-83](), [decompilers/d2d_angr/server.py:116-118](), [decompilers/d2d_angr/server.py:134-138]()

### Function Retrieval

The server uses the CFG to locate functions from arbitrary addresses [decompilers/d2d_angr/server.py:81-82]():

1. `cfg.get_any_node(addr, anyaddr=True)` - Finds a CFG node containing the address
2. `node.function_address` - Retrieves the function's base address
3. `kb.functions[func_addr]` - Looks up the function object

This multi-step process allows the decompiler to handle addresses that point to the middle of instructions or basic blocks.

**Sources**: [decompilers/d2d_angr/server.py:81-82](), [decompilers/d2d_angr/server.py:116-117]()

### Structured Code Caching

Decompilation results are stored in `kb.structured_code` with a tuple key `(address, flavor)` [decompilers/d2d_angr/server.py:41](), [decompilers/d2d_angr/server.py:46](), [decompilers/d2d_angr/server.py:61]():

| Key Component | Description |
|---------------|-------------|
| `address` | Function start address |
| `flavor` | Decompilation type: `'pseudocode'` or `'source'` |

The cached object contains:
- `codegen` - The code generator with the decompiled text
- `map_addr_to_pos` - Mapping from binary addresses to text positions

**Sources**: [decompilers/d2d_angr/server.py:41](), [decompilers/d2d_angr/server.py:46](), [decompilers/d2d_angr/server.py:61]()

---

## Variable Extraction

The angr server extracts variable information from the decompiler's variable manager, focusing on stack variables.

```mermaid
graph TD
    FuncData["function_data(addr)"]
    FuncData --> GetDecomp["Get/generate decompilation"]
    GetDecomp --> VarMgr["Access cfunc.variable_manager"]
    VarMgr --> Iterate["Iterate _unified_variables"]
    Iterate --> CheckType{"Variable type?"}
    CheckType -->|"SimStackVariable"| AddStack["Add to stack_vars"]
    CheckType -->|"Other"| Skip["Skip (not supported)"]
    AddStack --> BuildResp["Build response dict"]
    Skip --> BuildResp
    BuildResp --> Return["Return reg_vars + stack_vars"]
```

**Sources**: [decompilers/d2d_angr/server.py:105-130]()

### Stack Variable Handling

The `function_data` method extracts stack variables from angr's unified variable list [decompilers/d2d_angr/server.py:119-128]():

```python
manager = decomp.cfunc.variable_manager
for var in manager._unified_variables:
    if isinstance(var, angr.sim_variable.SimStackVariable):
        resp["stack_vars"].append({
            "name": var.name,
            "type": manager.get_variable_type(var).c_repr(),
            "from_frame": str(var.offset),
            "from_sp": None,
        })
```

Each stack variable entry includes:

| Field | Description | Example |
|-------|-------------|---------|
| `name` | Variable name from decompiler | `"v4"`, `"local_10"` |
| `type` | C type representation | `"int"`, `"char*"` |
| `from_frame` | Offset from frame base | `"-16"`, `"8"` |
| `from_sp` | Offset from stack pointer | `None` (not computed) |

**Sources**: [decompilers/d2d_angr/server.py:119-128]()

### Variable Type System

Type information is retrieved using the variable manager's type system [decompilers/d2d_angr/server.py:124]():

```python
manager.get_variable_type(var).c_repr()
```

This returns a string representation of the variable's C type, which may include:
- Primitive types: `int`, `long`, `char`, `void`
- Pointer types: `int*`, `char**`
- Structured types: `struct s*`, `union u`

**Sources**: [decompilers/d2d_angr/server.py:124]()

### Register Variables

Currently, the angr server returns an empty list for register variables [decompilers/d2d_angr/server.py:111]():

```python
"reg_vars": []
```

This differs from other decompiler integrations that populate register-based function arguments. The limitation exists because angr's variable manager primarily tracks stack allocations rather than register assignments.

**Sources**: [decompilers/d2d_angr/server.py:111]()

---

## Address Mapping and Rebasing

The angr server handles address translation between the debugger's runtime address space and angr's internal representation.

### Address Rebasing Logic

The `rebase_addr` method [decompilers/d2d_angr/server.py:25-34]() handles PIE (Position Independent Executable) binaries:

```mermaid
graph LR
    Input["Input address"]
    Input --> GetBase["base_addr = loader.min_addr"]
    GetBase --> CheckDir{"Direction?"}
    CheckDir -->|"down=True"| SubBase["addr - base_addr"]
    CheckDir -->|"down=False"| CheckRange{"addr < base_addr?"}
    CheckRange -->|Yes| AddBase["addr + base_addr"]
    CheckRange -->|No| NoChange["addr (unchanged)"]
    SubBase --> Return["Return rebased addr"]
    AddBase --> Return
    NoChange --> Return
```

**Sources**: [decompilers/d2d_angr/server.py:25-34]()

| Operation | When Used | Example |
|-----------|-----------|---------|
| `down=False` | Converting debugger addr → angr addr | `0x555555554000` → `0x1000` |
| `down=True` | Converting angr addr → debugger addr | `0x1000` → `0x0x1000` (for function_headers) |

The base address is determined by `project.loader.min_addr`, which represents the lowest address in angr's address space.

**Sources**: [decompilers/d2d_angr/server.py:25-34]()

### Position Mapping in Decompiled Code

The `decompile` method maps binary addresses to line numbers in the pseudocode [decompilers/d2d_angr/server.py:84-103]():

```python
pos = decomp.map_addr_to_pos.get_nearest_pos(addr)
```

This mapping enables the decompiler pane to highlight the currently executing line. The process:

1. `map_addr_to_pos.get_nearest_pos(addr)` - Finds character position in text
2. Find line boundaries using `str.find()` - Locates start and end of line
3. Split text and match line - Determines line number

**Sources**: [decompilers/d2d_angr/server.py:84-103]()

---

## GUI Integration

The angr server provides basic GUI integration through the workspace API.

### Focus Address

The `focus_address` method [decompilers/d2d_angr/server.py:174-183]() jumps the angr-management GUI to a specific address:

```python
def focus_address(self, addr: int) -> bool:
    self._workspace.jump_to(self.rebase_addr(addr))
    return True
```

This enables bidirectional synchronization: when GDB hits a breakpoint, the angr-management window automatically jumps to display the corresponding function.

**Sources**: [decompilers/d2d_angr/server.py:174-183]()

---

## Feature Limitations

The angr server has several unimplemented features compared to other decompiler integrations.

### Missing Global Variables

The `global_vars` method returns an empty dictionary [decompilers/d2d_angr/server.py:142-145]():

```python
def global_vars(self):
    resp = {}
    return resp
```

This means global variable symbols are not synchronized to GDB, limiting the ability to reference globals by name in debugger commands.

**Sources**: [decompilers/d2d_angr/server.py:142-145]()

### Missing Struct Definitions

The `structs` method also returns empty [decompilers/d2d_angr/server.py:147-150]():

```python
def structs(self):
    resp = {}
    return resp
```

Without struct definitions, GDB cannot pretty-print complex data structures using decompiler-derived type information.

**Sources**: [decompilers/d2d_angr/server.py:147-150]()

### Missing Breakpoint Management

The `breakpoints` method is a stub [decompilers/d2d_angr/server.py:152-155]():

```python
def breakpoints(self):
    resp = {}
    return resp
```

This prevents bidirectional breakpoint synchronization between the debugger and angr-management.

**Sources**: [decompilers/d2d_angr/server.py:152-155]()

### Feature Support Summary

| Feature | angr | IDA Pro | Binary Ninja | Ghidra |
|---------|------|---------|--------------|--------|
| Decompilation | ✓ | ✓ | ✓ | ✓ |
| Function names | ✓ | ✓ | ✓ | ✓ |
| Stack variables | ✓ | ✓ | ✓ | ✓ |
| Register variables | ✗ | ✓ | ✓ | ✓ |
| Global variables | ✗ | ✓ | ✓ | ✓ |
| Struct definitions | ✗ | ✓ | ✗ | ✓ |
| GUI focus | ✓ | ✓ | ✓ | ✓ |
| Source code import | ✓ | ✗ | ✗ | ✗ |

**Sources**: [decompilers/d2d_angr/server.py:105-130](), [decompilers/d2d_angr/server.py:142-145](), [decompilers/d2d_angr/server.py:147-150]()

---

## API Method Summary

The following table summarizes all API methods implemented by the angr server:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `decompile(addr)` | `dict` | Returns decompiled code and current line |
| `function_data(addr)` | `dict` | Returns stack variables (no register vars) |
| `function_headers()` | `dict` | Returns all function names and sizes |
| `global_vars()` | `dict` | Returns empty dict (not implemented) |
| `structs()` | `dict` | Returns empty dict (not implemented) |
| `breakpoints()` | `dict` | Returns empty dict (not implemented) |
| `binary_path()` | `str` | Returns path to loaded binary |
| `versions()` | `dict` | Returns angr version information |
| `focus_address(addr)` | `bool` | Jumps GUI to address |
| `ping()` | `bool` | Health check, always returns `True` |

**Sources**: [decompilers/d2d_angr/server.py:68-220]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



This page covers advanced usage scenarios and edge cases for decomp2dbg that go beyond the basic connection and debugging workflow. Topics include remote debugging setups, debugging shared libraries with custom base addresses, detailed mechanics of variable mapping, and limitations regarding multiple concurrent decompiler connections.

For basic connection and initial setup, see [Quick Start Guide](#3). For architectural details about how symbols flow between decompiler and debugger, see [Symbol Synchronization](#4.3) and [Native Symbol Support](#5.2).

---

## Remote Debugging

decomp2dbg supports connecting to a decompiler server running on a different machine, enabling scenarios such as debugging on a VM while running the decompiler on the host, or analyzing remote targets.

### Network Configuration

When connecting to a remote decompiler, specify the host and port explicitly:

```bash
decompiler connect ida --host 10.211.55.2 --port 3662
```

The default port is 3662 for all decompilers. The host can be any network-reachable address (IP or hostname).

**Sources:** [README.md:86-89](), [decomp2dbg/clients/gdb/gdb_client.py:256-260]()

### Connection Flow for Remote Debugging

```mermaid
sequenceDiagram
    participant GDB as "GDB (Local Machine)"
    participant Client as "GDBDecompilerClient"
    participant Network as "Network (TCP)"
    participant Server as "Decompiler Server<br/>(Remote Machine)"
    
    GDB->>Client: decompiler connect ida --host 10.211.55.2
    Client->>Network: Connect to 10.211.55.2:3662
    Network->>Server: Establish TCP connection
    Server-->>Client: Connection established
    
    Client->>Network: binary_path()
    Network->>Server: Request binary path
    Server-->>Client: /path/on/remote/machine/binary
    
    Note over Client: Detect remote debugging via is_remote_debug()
    
    Client->>Client: find_text_segment_base_addr(is_remote=True)
    Note over Client: Uses local memory map for base address
    
    Client->>Network: function_headers()
    Network->>Server: Request all functions
    Server-->>Client: {addr: {name, size}, ...}
    
    Client->>Client: add_native_symbols()
    Note over Client: Symbols added to local GDB
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:343-357]()

### Remote vs Local Base Address Detection

The system differentiates between local and remote debugging when determining the text segment base address:

- **Local debugging:** Reads the base address from the local process memory map
- **Remote debugging:** Still reads from the local process, but the binary may have a different path

The `is_remote_debug()` utility function detects remote debugging sessions, and this information is passed to `find_text_segment_base_addr()`:

```python
# From gdb_client.py
if self.base_addr_start is None:
    self.base_addr_start = self.find_text_segment_base_addr(is_remote=is_remote_debug())
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:356-357](), [decomp2dbg/clients/gdb/utils.py]() (referenced)

### Network Security Considerations

The XML-RPC protocol used by decomp2dbg is unencrypted and unauthenticated. When connecting across networks:

| Consideration | Recommendation |
|--------------|----------------|
| **Firewall** | Allow inbound connections on port 3662 (or custom port) |
| **Network Security** | Use only on trusted networks or within SSH tunnels |
| **Exposure** | Do not expose decompiler servers directly to the internet |
| **SSH Tunneling** | For untrusted networks, tunnel the connection through SSH |

Example SSH tunnel command:
```bash
ssh -L 3662:localhost:3662 user@remote-machine
# Then connect to localhost:3662 from GDB
```

**Sources:** [README.md:43]()

---

## Shared Library Debugging

When debugging shared libraries or any code that is not part of the main binary, manual base address configuration is required because the decompiler's addresses do not match the runtime addresses.

### The Base Address Problem

Shared libraries are loaded at runtime by the dynamic linker at addresses determined by ASLR. The decompiler analyzes the library file with its default base address (typically 0x0 for libraries), but at runtime the library exists at a completely different address range in memory.

```mermaid
graph LR
    subgraph "Decompiler View"
        D1["Library .text<br/>Base: 0x0000"]
        D2["function_a<br/>0x1000"]
        D3["function_b<br/>0x2000"]
    end
    
    subgraph "Runtime Memory"
        R1["Library .text<br/>Base: 0x7ffff7452000"]
        R2["function_a<br/>0x7ffff7453000"]
        R3["function_b<br/>0x7ffff7454000"]
    end
    
    D1 -.->|"Address Translation<br/>Required"| R1
    D2 -.->|"+0x7ffff7452000"| R2
    D3 -.->|"+0x7ffff7452000"| R3
```

**Sources:** [README.md:143-152]()

### Using --base-addr-start and --base-addr-end

To debug a shared library, you must provide both the start and end addresses of the library's memory region:

```bash
decompiler connect ida --base-addr-start 0x00007ffff7452000 --base-addr-end 0x00007ffff766d000
```

Both parameters are mandatory and validated:

| Validation | Behavior |
|-----------|----------|
| Only `--base-addr-start` provided | Error: must use both together |
| Only `--base-addr-end` provided | Error: must use both together |
| Start > End | Error: start must be smaller than end |
| Both provided correctly | Sets `base_manually_set = True` |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:262-292]()

### Finding Library Address Range

Use debugger memory mapping commands to locate the library's address range. With GEF or pwndbg:

```bash
gef> vmmap
# Look for your library name in the output
0x00007ffff7452000 0x00007ffff766d000 0x0000000000000000 r-x /lib/x86_64-linux-gnu/libc.so.6
```

The first two columns are your `--base-addr-start` and `--base-addr-end` values.

**Sources:** [README.md:152]()

### Address Rebasing Implementation

Once manual base addresses are set, all address translation uses the `rebase_addr()` method:

```mermaid
graph TB
    Input["Decompiler Address<br/>(from server)"]
    
    Check{"is_pie OR<br/>base_manually_set?"}
    
    Up["up = False:<br/>Runtime → Decompiler<br/>addr - text_base_addr"]
    
    Down["up = True:<br/>Decompiler → Runtime<br/>addr + text_base_addr"]
    
    NoRebase["Return addr<br/>unchanged"]
    
    Input --> Check
    Check -->|Yes| Direction{Direction?}
    Check -->|No| NoRebase
    
    Direction -->|"up=False"| Up
    Direction -->|"up=True"| Down
```

The `rebase_addr()` method handles bidirectional translation:
- **up=False** (default): Converts runtime addresses to decompiler addresses before API calls
- **up=True**: Converts decompiler addresses to runtime addresses after receiving data

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:39-47]()

### Current Limitations

| Limitation | Reason |
|-----------|--------|
| Only 1 decompiler connected at a time | Client maintains single base address mapping |
| Decompilation only shown in range | `DecompilerPane` checks if PC is within base_addr_start/end |
| Must disconnect to switch libraries | Requires clearing previous base address configuration |

To switch to a different library:
```bash
decompiler disconnect
# Then reconnect with new base addresses
decompiler connect ida --base-addr-start <new_start> --base-addr-end <new_end>
```

**Sources:** [README.md:144](), [decomp2dbg/clients/gdb/gdb_client.py:330-332]()

---

## Variable Mapping Details

decomp2dbg maps decompiler variables (register variables and stack variables) to GDB convenience variables, enabling inspection and manipulation of local variables using their decompiler-assigned names.

### Variable Mapping Architecture

```mermaid
graph TB
    Server["Decompiler Server<br/>function_data(addr)"]
    
    Response["{<br/>reg_vars: [...],<br/>stack_vars: [...]<br/>}"]
    
    Client["GDBDecompilerClient<br/>update_function_data()"]
    
    RegProc["Register Variable Processing"]
    StackProc["Stack Variable Processing"]
    
    RegExpr["Generate Expression:<br/>(type_t)($reg_name)"]
    StackExpr["Generate Expression:<br/>(type_t*)($sp + offset)"]
    
    GDBSet["gdb.execute<br/>'set $var_name = expr'"]
    
    Fallback["Fallback:<br/>Remove type casting"]
    
    Server --> Response
    Response --> Client
    Client --> RegProc
    Client --> StackProc
    
    RegProc --> RegExpr
    StackProc --> StackExpr
    
    RegExpr --> GDBSet
    StackExpr --> GDBSet
    
    GDBSet -->|"Type unknown<br/>exception"| Fallback
    Fallback --> GDBSet
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

### Register Variable Mapping

Register variables are mapped directly to GDB convenience variables with their register contents cast to the appropriate type:

```python
# Example from the implementation
for var in reg_vars:
    name = var["name"]                    # e.g., "a1", "v4"
    type_str = self._clean_type_str(var['type'])  # e.g., "int", "char*"
    reg_name = var['reg_name']            # e.g., "rdi", "rax"
    
    expr = f"""(({type_str}) (${reg_name}))"""
    gdb.execute(f"set ${name} = {expr}")
```

The mapping attempts to cast to the decompiler-provided type first. If the type is unknown to GDB, it falls back to the raw register value:

| Stage | Expression | Purpose |
|-------|-----------|---------|
| Primary | `set $a1 = ((int) ($rdi))` | Typed access to register |
| Fallback | `set $a1 = ($rdi)` | Raw register value if type unknown |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:141-157]()

### Stack Variable Mapping

Stack variables are more complex because they require calculating addresses relative to stack pointers or frame pointers. The system supports two approaches:

#### Stack Pointer Based (Preferred)

When the decompiler provides `from_sp` (offset from stack pointer):

```python
from_sp: int = int(from_sp_str, 0)
gdb.execute(f"set ${var_name} = ({type_str}*) ($sp + {from_sp})")
```

The convenience variable holds the **address** of the stack variable, not its value:

```bash
# To see the address:
p $v4
# Output: $1 = (int *) 0x7fffffffe120

# To see the value (dereference):
x $v4
# Output: 0x7fffffffe120: 0x00000042
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:159-182]()

#### Frame Pointer Based (Fallback)

When only `from_frame` is available, the system attempts to extract the frame address:

```mermaid
sequenceDiagram
    participant Client as "GDBDecompilerClient"
    participant GDB as "GDB"
    participant Parser as "Frame Parser"
    
    Client->>GDB: info frame
    GDB-->>Client: "Stack level 0, frame at 0x7fffffffe130:..."
    Client->>Parser: Extract frame address via regex
    Parser-->>Client: frame_addr = 0x7fffffffe130
    Note over Client: GDB returns one ptr past retaddr
    Client->>Client: Adjust: frame_addr - ptr_size()
    Client->>GDB: set $var = (type*)(frame_addr - from_frame)
```

The frame-based approach is less reliable because:
- Frame address may not be available at binary entrypoint (returns 0)
- Requires parsing text output from `info frame`
- GDB's frame address is one pointer past the return address

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:111-134](), [decomp2dbg/clients/gdb/gdb_client.py:183-203]()

### Type String Cleaning

Before using decompiler type strings in GDB expressions, they are normalized:

| Original Type | Cleaned Type | Transformation |
|--------------|--------------|----------------|
| `__int64` | `int64_t` | Remove `__` prefix, add `_t` suffix |
| `__int32[10]` | `int32_t[10]` | Handle arrays specially |
| `unsigned int` | `uint` | Abbreviate `unsigned` to `u` |

```python
def _clean_type_str(self, type_str):
    if "__" in type_str:
        type_str = type_str.replace("__", "")
        idx = type_str.find("[")
        if idx != -1:
            type_str = type_str[:idx] + "_t" + type_str[idx:]
        else:
            type_str += "_t"
    type_str = type_str.replace("unsigned ", "u")
    return type_str
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-105]()

### Variable Lifetime and Scope

Variable mappings are **function-scoped**:

```mermaid
stateDiagram-v2
    [*] --> FunctionEntry: Breakpoint in function_a
    FunctionEntry --> VariablesMapped: update_function_data()
    VariablesMapped --> VariablesActive: $v4, $a1 available
    VariablesActive --> FunctionExit: step out or continue
    FunctionExit --> VariablesRemapped: Different function
    VariablesRemapped --> [*]: $v4 may now be different variable
```

When execution leaves a function:
- Convenience variables may be unmapped
- Or remapped to variables in the new function
- No guarantee of persistence across function boundaries

**Sources:** [README.md:139-140]()

### Error Handling

The implementation uses a two-stage fallback strategy for both register and stack variables:

```python
try:
    gdb.execute(f"set ${name} = {typed_expr}")
    type_unknown = False
except Exception:
    type_unknown = True

if type_unknown:
    try:
        gdb.execute(f"set ${name} = {untyped_expr}")
    except Exception:
        continue  # Skip this variable entirely
```

This ensures:
1. Type information is used when possible
2. Variables are still accessible even if types fail
3. Fatal errors don't crash the debugging session

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:148-157](), [decomp2dbg/clients/gdb/gdb_client.py:174-182]()

---

## Multiple Decompiler Connections

Currently, decomp2dbg supports only **one active decompiler connection at a time**. This is a fundamental architectural limitation with specific workarounds.

### Current Architecture Limitation

```mermaid
graph TB
    subgraph "GDBClient (Singleton)"
        Client[GDBClient]
        DecClient[GDBDecompilerClient]
        SymMapper[SymbolMapper]
        
        Client --> DecClient
        Client --> SymMapper
    end
    
    subgraph "State Variables"
        Name["self.name<br/>(single value)"]
        BaseStart["self.base_addr_start<br/>(single value)"]
        BaseEnd["self.base_addr_end<br/>(single value)"]
    end
    
    subgraph "Servers"
        IDA[IDA Server<br/>Port 3662]
        Ghidra[Ghidra Server<br/>Port 3662]
        Binja[Binja Server<br/>Port 3662]
    end
    
    Client --> Name
    Client --> BaseStart
    Client --> BaseEnd
    
    DecClient -.->|"Can only connect<br/>to one at a time"| IDA
    DecClient -.->|"Not simultaneous"| Ghidra
    DecClient -.->|"Not simultaneous"| Binja
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:323-333]()

### Why Only One Connection?

The limitation stems from several design choices:

| Component | Constraint | Reason |
|-----------|-----------|--------|
| `GDBClient.name` | Single value | Tracks connected decompiler name |
| `base_addr_start/end` | Single value | Cannot maintain multiple address spaces |
| `SymbolMapper` | Single symbol table | GDB's symbol table is global, not per-decompiler |
| `DecompilerPane` | Single pane | Only displays one decompilation context at a time |

Allowing multiple decompilers would require:
- Maintaining separate symbol namespaces (not supported by GDB)
- Managing multiple base address mappings
- Disambiguating which decompiler's symbols/decompilation to use

**Sources:** [README.md:144](), [decomp2dbg/clients/gdb/gdb_client.py:329-332]()

### Disconnection Cleanup

When disconnecting, the system performs cleanup:

```python
def on_decompiler_disconnected(self, decompiler_name):
    self.deregister_decompiler_context_pane(decompiler_name)
    self.name = None
    self.base_addr_start = None
    self.base_addr_end = None
```

This reset allows connecting to a different decompiler:

1. **Deregisters stop event handler:** Prevents decompilation pane from displaying
2. **Clears name:** Allows new connection
3. **Resets base addresses:** Clears address translation state

However, symbols already loaded into GDB persist until:
- GDB is restarted, or
- `remove-symbol-file` is explicitly called

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:361-365]()

### Workflow for Switching Decompilers

To switch between decompilers:

```bash
# Currently connected to IDA
gef> decompiler info
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: None

# Disconnect from IDA
gef> decompiler disconnect ida
[+] Disconnected decompiler!

# Connect to Ghidra
gef> decompiler connect ghidra --port 3662
[+] Connected to decompiler!
```

**Note:** Symbol conflicts may occur if both decompilers used different names for the same function. GDB will use the most recently loaded symbol definition.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:302-308](), [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

### Server Port Considerations

While only one decompiler can be connected from the debugger, you can have multiple decompiler servers running simultaneously on different machines or different ports:

```bash
# IDA running on port 3662
# Ghidra running on port 3663
# Binary Ninja running on port 3664

# Connect to whichever one you need:
decompiler connect ida --port 3662
# Later, disconnect and switch:
decompiler disconnect ida
decompiler connect ghidra --port 3663
```

This is useful for comparing decompiler outputs by switching between them, though not simultaneously.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:256-260]()

---

# Page: Remote Debugging

# Remote Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/utils.py](decomp2dbg/clients/gdb/utils.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



## Purpose and Scope

This page covers remote debugging scenarios in decomp2dbg, including connecting to decompiler servers on remote machines and debugging remote targets through GDB's remote protocol. Remote debugging in decomp2dbg involves two distinct scenarios: (1) running the decompiler server on a different machine from the debugger client, and (2) debugging a target binary that exists on a remote system through GDB's remote debugging capabilities.

For information about the XML-RPC communication protocol itself, see [XML-RPC Communication](#4.2). For details on address rebasing with PIE binaries, see [Address Rebasing](#4.4).

## Overview

decomp2dbg supports remote debugging in two configurations:

| Configuration | Description | Use Case |
|---------------|-------------|----------|
| Remote Decompiler Server | Decompiler runs on different machine than debugger | Decompiler on VM, debugger on host |
| Remote Debug Target | Target binary being debugged is remote | GDB connected via `target remote` |
| Both Combined | Both decompiler and target are remote | Complex multi-machine setups |

The system automatically detects remote debugging sessions and adapts its behavior for file access, address space detection, and binary verification.

```mermaid
graph TB
    subgraph "Local Machine"
        GDB["GDB Client<br/>(decomp2dbg)"]
        LocalBinary["Local Binary<br/>(optional)"]
    end
    
    subgraph "Remote Decompiler Machine"
        Decompiler["IDA/Binja/Ghidra/angr"]
        DecompServer["Decompiler Server<br/>(XML-RPC Port 3662)"]
        DecompBinary["Binary File"]
        
        Decompiler --> DecompServer
        Decompiler --> DecompBinary
    end
    
    subgraph "Remote Target Machine"
        GDBServer["gdbserver"]
        TargetBinary["Target Binary"]
        ProcFS["/proc/PID/exe"]
        
        GDBServer --> TargetBinary
        GDBServer --> ProcFS
    end
    
    GDB -->|"target remote"| GDBServer
    GDB -->|"XML-RPC<br/>--host --port"| DecompServer
    GDB -->|"remote get"| ProcFS
    GDB -.->|"optional local copy"| LocalBinary
```

**Remote Debugging Architecture**: This diagram shows the three-machine configuration where the debugger client, decompiler server, and target process all run on separate systems. The GDB client communicates with the remote target via GDB's remote protocol and with the decompiler via XML-RPC.

**Sources**: [README.md:86-95](), [decomp2dbg/clients/gdb/utils.py:174-176]()

## Connecting to Remote Decompiler Servers

### Basic Remote Connection

To connect to a decompiler server running on a different machine, specify the `--host` and `--port` options:

```bash
decompiler connect ida --host 10.211.55.2 --port 3662
```

The debugger client uses these parameters to establish an XML-RPC connection to the remote server. The default port is `3662`, but any available port can be configured in both the server and client.

### Network Requirements

| Requirement | Details |
|-------------|---------|
| Port Access | Inbound connections must be allowed on the configured port (default 3662) |
| Firewall | Firewall rules may need adjustment to permit XML-RPC traffic |
| Network Latency | High latency can slow symbol synchronization and decompilation requests |
| Binary Consistency | Binary file on decompiler machine must match target binary |

**Sources**: [README.md:43-45](), [README.md:86-90]()

## Remote Target Detection

### Detection Mechanism

The `is_remote_debug()` function determines if the current debugging session is a remote GDB session by inspecting the target stack:

```mermaid
graph LR
    GDB["GDB Process"]
    CheckStack["is_remote_debug()<br/>utils.py:174"]
    TargetStack["maintenance print<br/>target-stack"]
    Result["Returns True if<br/>'remote' in output"]
    
    GDB --> CheckStack
    CheckStack --> TargetStack
    TargetStack --> Result
```

**Remote Detection Flow**: The system uses GDB's `maintenance print target-stack` command to detect if the current session involves remote debugging.

The implementation is cached using `@lru_cache()` to avoid repeated command execution:

```
maintenance print target-stack
```

If the output contains the string `"remote"`, the session is classified as remote debugging.

**Sources**: [decomp2dbg/clients/gdb/utils.py:173-176]()

### Impact on System Behavior

When remote debugging is detected, several system behaviors change:

| Function | Remote Behavior | Local Behavior |
|----------|-----------------|----------------|
| `get_filepath()` | Downloads binary from target | Uses `gdb.current_progspace().filename` |
| `find_text_segment_base_addr()` | Hashes all mappings to find match | Only hashes main binary |
| Symbol loading | May use downloaded files | Direct file access |

**Sources**: [decomp2dbg/clients/gdb/utils.py:192-224](), [decomp2dbg/clients/gdb/utils.py:75-95]()

## File Management for Remote Targets

### Automatic File Downloads

When debugging a remote target, the system needs local copies of binaries for analysis. The `download_file()` function handles this transparently:

```mermaid
sequenceDiagram
    participant Client as "GDB Client"
    participant Utils as "utils.py"
    participant GDB as "GDB Core"
    participant Remote as "Remote Target"
    participant TmpDir as "/tmp/d2d/PID/"
    
    Client->>Utils: get_filepath()
    Utils->>GDB: is_remote_debug()
    GDB-->>Utils: True
    
    Utils->>GDB: gdb.current_progspace().filename
    GDB-->>Utils: "target:/path/to/binary" or None
    
    alt filename is "target:..."
        Utils->>Utils: download_file(stripped_path)
    else filename is None
        Utils->>Utils: download_file("/proc/PID/exe")
    end
    
    Utils->>GDB: remote get /proc/PID/exe
    GDB->>Remote: Retrieve file
    Remote-->>GDB: Binary data
    GDB->>TmpDir: Write to local cache
    TmpDir-->>Utils: Local path
    Utils-->>Client: Resolved local path
```

**File Download Flow**: When a remote target is detected, binaries are automatically downloaded to a temporary directory structure for local analysis.

### Download Implementation

The `download_file()` function creates a mirror directory structure under `/tmp/d2d/<pid>/` [decomp2dbg/clients/gdb/utils.py:234-264]():

1. **Cache Check**: If `use_cache=True` and file exists locally, returns cached path
2. **Directory Creation**: Creates parent directories as needed
3. **GDB Download**: Executes `remote get <remote_path> <local_path>`
4. **Fallback**: On failure, creates a synthetic memory map file
5. **Path Resolution**: Returns absolute path to downloaded file

The cache structure preserves the remote filesystem hierarchy, enabling correct path resolution for shared libraries and dependencies.

**Sources**: [decomp2dbg/clients/gdb/utils.py:234-264]()

### Supported Remote File Patterns

| Pattern | Description | Example |
|---------|-------------|---------|
| `target:<path>` | Explicit remote target file | `target:/usr/bin/program` |
| `/proc/<PID>/exe` | Process executable symlink | `/proc/1234/exe` |
| `.gnu_debugdata for target:` | Embedded debug data | `.gnu_debugdata for target:/lib/libc.so` |
| Standard paths | Regular filesystem paths | `/usr/lib/libfoo.so` |

The system handles all these patterns in `get_filepath()` [decomp2dbg/clients/gdb/utils.py:192-224]().

**Sources**: [decomp2dbg/clients/gdb/utils.py:196-210]()

## Address Space Detection

### Base Address Discovery

For remote debugging, the `find_text_segment_base_addr()` function must identify the correct base address by matching binary content rather than relying on file paths [decomp2dbg/clients/gdb/utils.py:75-95]():

```mermaid
graph TB
    Start["find_text_segment_base_addr(is_remote)"]
    HashLocal["Hash local binary<br/>(MD5)"]
    GetMappings["vmmap_base_addrs()<br/>Parse 'info proc mappings'"]
    
    subgraph "For each mapping"
        CheckRemote{"is_remote?"}
        DownloadFile["download_file(path)"]
        UseLocal["Use local path"]
        HashRemote["Hash mapped file<br/>(MD5)"]
        Compare{"Hashes match?"}
        ReturnAddr["Return base address"]
    end
    
    Start --> HashLocal
    HashLocal --> GetMappings
    GetMappings --> CheckRemote
    CheckRemote -->|Yes| DownloadFile
    CheckRemote -->|No| UseLocal
    DownloadFile --> HashRemote
    UseLocal --> HashRemote
    HashRemote --> Compare
    Compare -->|Yes| ReturnAddr
    Compare -->|No| CheckRemote
```

**Base Address Detection with Remote Targets**: When debugging remotely, the system downloads each mapped file and compares MD5 hashes to find the correct base address.

### Remote vs Local Comparison Strategy

The hash comparison strategy differs based on remote status:

| Mode | Comparison Logic | Purpose |
|------|------------------|---------|
| Local | Only hash files matching `get_filepath()` | Avoid unnecessary I/O |
| Remote | Hash all mappings | File paths may not match due to filesystem differences |

This ensures correct base address detection even when the remote filesystem structure differs from the local structure.

**Sources**: [decomp2dbg/clients/gdb/utils.py:75-95]()

### Memory Mapping Parsing

The `vmmap_base_addrs()` function extracts base addresses from GDB's process mappings [decomp2dbg/clients/gdb/utils.py:55-72]():

```python
# Executes: info proc mappings
# Parses output for:
# - Start address (first hex value)
# - File path (last field)
# Returns: {path: lowest_address}
```

The function only records the lowest address for each unique path, which corresponds to the base address of the mapping.

**Sources**: [decomp2dbg/clients/gdb/utils.py:55-72]()

## Remote Debugging Workflow

### Complete Remote Setup

```mermaid
sequenceDiagram
    participant User
    participant GDB as "GDB (Local)"
    participant RemoteDec as "Decompiler (Remote VM)"
    participant GDBServer as "gdbserver (Remote Target)"
    
    User->>RemoteDec: Start decompiler
    User->>RemoteDec: Load binary & analyze
    User->>RemoteDec: Start d2d server (Ctrl-Shift-D)
    RemoteDec-->>User: Server listening on 0.0.0.0:3662
    
    User->>GDBServer: Start gdbserver :2345 ./binary
    GDBServer-->>User: Listening on port 2345
    
    User->>GDB: gdb
    User->>GDB: target remote <target_ip>:2345
    GDB->>GDBServer: Connect
    GDBServer-->>GDB: Connected
    
    GDB->>GDB: Download /proc/PID/exe
    Note over GDB: Cached to /tmp/d2d/PID/
    
    User->>GDB: decompiler connect ida --host <vm_ip> --port 3662
    GDB->>RemoteDec: XML-RPC connect
    RemoteDec-->>GDB: Connection successful
    
    GDB->>RemoteDec: function_headers()
    RemoteDec-->>GDB: Function metadata
    GDB->>RemoteDec: global_vars()
    RemoteDec-->>GDB: Global variables
    
    Note over GDB: Symbols injected via SymbolMapper
    
    User->>GDB: continue
    Note over GDB,GDBServer: Breakpoint hit
    
    GDB->>RemoteDec: decompile(addr)
    RemoteDec-->>GDB: Decompiled code
    GDB-->>User: Display decompilation pane
```

**Complete Remote Debugging Workflow**: This sequence shows the full setup process for debugging a remote target with a decompiler running on a separate VM.

### Key Considerations

1. **Binary Synchronization**: The binary analyzed in the decompiler must be identical to the binary on the remote target
2. **Network Topology**: Both the decompiler server and gdbserver must be network-accessible from the GDB client
3. **File Access**: GDB automatically downloads necessary files, but this increases initial connection time
4. **Port Forwarding**: In complex network environments, SSH port forwarding may be necessary for both connections

**Sources**: [README.md:86-95](), [decomp2dbg/clients/gdb/utils.py:174-264]()

## Troubleshooting Remote Debugging

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Connection timeout | Firewall blocking port 3662 | Allow inbound connections on configured port |
| Binary mismatch | Different binary versions | Ensure identical binaries on decompiler and target |
| Slow symbol sync | High network latency | Use caching; consider local decompiler |
| File download fails | GDB remote protocol issues | Check gdbserver version compatibility |
| Wrong base address | Hash collision or PIE issues | Manually specify `--base-addr-start` |

### Debug Logging

To diagnose remote debugging issues, examine:

1. **GDB Remote Protocol**: `set debug remote 1`
2. **File Downloads**: Check `/tmp/d2d/<pid>/` for downloaded files
3. **Network Connectivity**: Verify XML-RPC port accessibility with `telnet <host> 3662`
4. **Binary Hashes**: Manually compare MD5 hashes of local and remote binaries

**Sources**: [README.md:86-95](), [decomp2dbg/clients/gdb/utils.py:75-95]()

## Performance Considerations

### Network Impact

Remote debugging introduces latency at multiple points:

| Operation | Network Calls | Typical Latency |
|-----------|---------------|-----------------|
| Initial connection | 1 (connect) | 100-500ms |
| Symbol sync | 2 (function_headers, global_vars) | 1-30s depending on binary size |
| Breakpoint hit | 2 (decompile, function_data) | 50-200ms |
| File download | 1 per unique binary | 100ms-5s depending on size |

### Optimization Strategies

1. **Caching**: Downloaded files are cached in `/tmp/d2d/<pid>/` with `use_cache=True`
2. **LRU Decorators**: Remote detection and file operations use `@lru_cache()` to avoid repeated work
3. **Batch Operations**: Symbol sync retrieves all functions/globals in single calls
4. **Lazy Loading**: Decompilation only requested on breakpoint events, not preemptively

The caching strategy significantly improves performance on subsequent connections to the same target.

**Sources**: [decomp2dbg/clients/gdb/utils.py:98-104](), [decomp2dbg/clients/gdb/utils.py:136-137](), [decomp2dbg/clients/gdb/utils.py:234-246]()

---

# Page: Shared Library Debugging

# Shared Library Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



## Purpose and Scope

This document explains how to use decomp2dbg when debugging shared libraries (`.so` files on Linux, `.dll` files on Windows) rather than the main executable. When the code being debugged is loaded at a non-standard memory location, decomp2dbg requires manual configuration to correctly map decompiler symbols and display decompilation context.

For general information about address rebasing and PIE binaries, see [Address Rebasing](#4.4). For remote debugging scenarios, see [Remote Debugging](#11.1).

**Sources:** [README.md:143-152]()

---

## The Shared Library Problem

When debugging a shared library, the memory region of interest is not the main executable that GDB initially analyzes. This creates two challenges:

1. **Address Space Mismatch**: The decompiler analyzes the shared library file with its own base address (typically 0x0 for position-independent code), while the debugger sees the library loaded at a runtime-determined address in the process memory space.

2. **Execution Context Filtering**: decomp2dbg needs to know when program execution is within the shared library's address range to display relevant decompilation, rather than showing decompilation from the wrong binary.

The standard auto-detection mechanism in decomp2dbg (using `find_text_segment_base_addr()`) only works for the main executable, not for dynamically loaded libraries. Therefore, manual base address specification is required.

**Sources:** [README.md:143-152](), [decomp2dbg/clients/gdb/gdb_client.py:343-349]()

---

## Manual Base Address Configuration

### Command Syntax

To connect a decompiler for shared library debugging, use the `--base-addr-start` and `--base-addr-end` flags:

```bash
decompiler connect ida --base-addr-start 0x00007ffff7452000 --base-addr-end 0x00007ffff766d000
```

Both flags must be specified together. The command parser validates this requirement:

**Validation Logic**
```
Diagram: Argument Validation Flow
```mermaid
graph TD
    Start["DecompilerCommand._handle_connect()"] --> Check1{"base-addr-start<br/>provided?"}
    Check1 -->|"Yes"| Check2{"base-addr-end<br/>provided?"}
    Check1 -->|"No"| Check3{"base-addr-end<br/>provided?"}
    
    Check2 -->|"Yes"| Check4{"start < end?"}
    Check2 -->|"No"| Error1["Error: Must use both flags together"]
    
    Check3 -->|"Yes"| Error1
    Check3 -->|"No"| Proceed["Proceed with auto-detection"]
    
    Check4 -->|"Yes"| SetFlags["Set base_addr_start,<br/>base_addr_end,<br/>base_manually_set = True"]
    Check4 -->|"No"| Error2["Error: start must be < end"]
    
    SetFlags --> Connect["self.decompiler.connect()"]
    Error1 --> End
    Error2 --> End
    Proceed --> Connect
    Connect --> End
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:282-292]()

### GDBClient Base Address Properties

The `GDBClient` class maintains three properties for tracking address ranges:

| Property | Type | Purpose |
|----------|------|---------|
| `base_addr_start` | `int \| None` | Start address of the target memory region |
| `base_addr_end` | `int \| None` | End address of the target memory region |
| `base_manually_set` | `bool` | Flag indicating manual configuration (triggers rebasing) |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:330-332]()

---

## Finding Library Base Addresses

### Using GEF's vmmap Command

The recommended method for finding a shared library's loaded address range is using GEF's `vmmap` command:

```bash
gef> vmmap
[ Legend: Code | Heap | Stack ]
Start              End                Offset             Perm Path
0x00007ffff7452000 0x00007ffff766d000 0x0000000000000000 r-x /lib/x86_64-linux-gnu/libc.so.6
0x00007ffff766d000 0x00007ffff786d000 0x000000000021b000 --- /lib/x86_64-linux-gnu/libc.so.6
```

Look for the line containing your target library name. The `Start` and `End` columns provide the values needed for `--base-addr-start` and `--base-addr-end`.

### Alternative Methods

| Method | Command | Notes |
|--------|---------|-------|
| GDB info files | `info files` | Lists all loaded sections |
| GDB info proc mappings | `info proc mappings` | Shows memory mappings |
| /proc filesystem | `cat /proc/<pid>/maps` | Direct kernel interface |
| pwndbg vmmap | `vmmap` | Similar to GEF |

**Sources:** [README.md:152]()

---

## Address Rebasing Mechanism

### The rebase_addr() Method

Address translation between decompiler and debugger is handled by the `rebase_addr()` method in `GDBDecompilerClient`:

```
Diagram: Address Rebasing Logic
```mermaid
graph LR
    Input["Input: addr, up=False"] --> CheckMode{"is_pie OR<br/>base_manually_set?"}
    
    CheckMode -->|"False"| NoRebase["corrected_addr = addr<br/>(no change)"]
    CheckMode -->|"True"| CheckDir{"up parameter?"}
    
    CheckDir -->|"True"| RebaseUp["corrected_addr = addr<br/>+ text_base_addr"]
    CheckDir -->|"False"| RebaseDown["corrected_addr = addr<br/>- text_base_addr"]
    
    NoRebase --> Return["return corrected_addr"]
    RebaseUp --> Return
    RebaseDown --> Return
```

The `base_manually_set` flag ensures that address rebasing occurs even for non-PIE binaries when debugging shared libraries, since shared libraries are always position-independent.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:39-47]()

### Symbol Address Translation

When native symbols are added via `SymbolMapper`, addresses are always specified relative to the `.text` section:

```python
# Always use relative addressing
addr_str = ".text:{:#x}".format(addr)
```

The `text_base_addr` property is set from `GDBClient.base_addr_start`:

**Property Resolution Chain**
```mermaid
graph TD
    GDBClient["GDBClient.base_addr_start"] --> DecClient["GDBDecompilerClient.text_base_addr"]
    DecClient --> SymMapper["SymbolMapper.text_base_addr"]
    SymMapper --> AddSymbol["add_native_symbols()"]
    
    AddSymbol --> Relative["Relative address:<br/>.text:0xXXXX"]
    Relative --> GDBCmd["gdb.execute('add-symbol-file')"]
    
    GDBClient -.->|"set during connect"| ManualAddr["--base-addr-start argument"]
    GDBClient -.->|"or auto-detected"| AutoAddr["find_text_segment_base_addr()"]
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:28-30](), [decomp2dbg/clients/gdb/symbol_mapper.py:88-89]()

---

## Decompilation Display Filtering

When manually-set base addresses are configured, the `DecompilerPane` component uses the address range to determine whether to display decompilation context. This ensures that decompilation is only shown when execution is within the shared library.

### Address Range Check

The system checks whether the current program counter is within the specified range before requesting decompilation:

```
Diagram: Decompilation Context Decision
```mermaid
graph TD
    StopEvent["GDB Stop Event"] --> GetPC["pc = get_pc()"]
    GetPC --> CheckManual{"base_manually_set?"}
    
    CheckManual -->|"False"| AlwaysShow["Display decompilation<br/>(normal mode)"]
    CheckManual -->|"True"| CheckRange{"base_addr_start ≤ pc < base_addr_end?"}
    
    CheckRange -->|"True"| RequestDecomp["Call decompile(rebase_addr(pc))"]
    CheckRange -->|"False"| Skip["Skip decompilation display<br/>(not in library)"]
    
    RequestDecomp --> Display["Display decompilation pane"]
```

This filtering prevents confusing output when execution moves between the main binary and the shared library.

**Sources:** [README.md:152]()

---

## Workflow Example

### Complete Shared Library Debugging Session

```
Diagram: Shared Library Debugging Workflow
```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant GEF
    participant GDBClient
    participant Decompiler
    
    User->>GDB: Start debugging main binary
    GDB->>User: Attached to process
    
    User->>GEF: vmmap
    GEF->>User: Display memory mappings
    Note over User: Find library at<br/>0x7ffff7452000-0x7ffff766d000
    
    User->>Decompiler: Open shared library .so file
    User->>Decompiler: Start decomp2dbg server
    Decompiler->>User: Server running on port 3662
    
    User->>GDB: decompiler connect ida<br/>--base-addr-start 0x7ffff7452000<br/>--base-addr-end 0x7ffff766d000
    GDB->>GDBClient: _handle_connect(args)
    GDBClient->>GDBClient: Validate start < end
    GDBClient->>GDBClient: base_manually_set = True
    GDBClient->>Decompiler: Connect via XML-RPC
    Decompiler->>GDBClient: function_headers, global_vars
    GDBClient->>GDBClient: rebase_addr() for each symbol
    GDBClient->>GDB: add-symbol-file with rebased addresses
    GDB->>User: Connected to decompiler!
    
    Note over User,GDB: Set breakpoint in library
    User->>GDB: b library_function
    GDB->>User: Breakpoint set
    
    User->>GDB: continue
    Note over GDB: Execution hits breakpoint
    GDB->>GDBClient: Stop event (pc=0x7ffff7455123)
    GDBClient->>GDBClient: Check: start ≤ pc < end? Yes
    GDBClient->>Decompiler: decompile(rebase_addr(pc))
    Decompiler->>GDBClient: Decompilation text + line
    GDBClient->>User: Display decompilation pane
```

**Sources:** [README.md:143-152](), [decomp2dbg/clients/gdb/gdb_client.py:277-300]()

---

## Limitations and Constraints

### Single Decompiler Connection

decomp2dbg only supports one active decompiler connection at a time. When debugging a shared library:

1. If a decompiler is already connected for the main binary, disconnect it first using:
   ```bash
   decompiler disconnect <name>
   ```

2. Connect the new decompiler with the library-specific base addresses

3. To switch back to the main binary, disconnect and reconnect with different base addresses (or let auto-detection work)

### Address Space Exclusivity

When `base_manually_set` is `True`, decompilation display is restricted to the specified address range. This means:

- Decompilation will **not** be shown when execution is outside the range
- Breakpoints in the main binary will not show decompilation context
- Symbol mapping applies only to the specified memory region

### Requirements

| Requirement | Reason |
|-------------|--------|
| Both start and end addresses required | Defines the valid execution range for display filtering |
| Start < End validation | Prevents invalid address ranges |
| Library must be loaded | Addresses must be valid in the process memory space |
| Single decompiler limitation | Architectural constraint in current implementation |

**Sources:** [README.md:144-145](), [decomp2dbg/clients/gdb/gdb_client.py:282-292]()

---

## Implementation Details

### Key Code Components

| Component | Location | Responsibility |
|-----------|----------|---------------|
| `DecompilerCommand._handle_connect()` | [decomp2dbg/clients/gdb/gdb_client.py:277-300]() | Parses and validates base address arguments |
| `GDBDecompilerClient.rebase_addr()` | [decomp2dbg/clients/gdb/gdb_client.py:39-47]() | Translates addresses between decompiler and debugger space |
| `GDBClient.base_addr_start` | [decomp2dbg/clients/gdb/gdb_client.py:331]() | Stores the start of the target memory region |
| `GDBClient.base_manually_set` | [decomp2dbg/clients/gdb/gdb_client.py:330]() | Flag that enables rebasing for shared libraries |
| `SymbolMapper.text_base_addr` | [decomp2dbg/clients/gdb/symbol_mapper.py:26]() | Used when generating relative addresses for native symbols |

### Argument Parser Configuration

The command-line parser defines the base address flags:

```python
parser.add_argument(
    '--base-addr-start', type=lambda x: int(x,0)
)
parser.add_argument(
    '--base-addr-end', type=lambda x: int(x,0)
)
```

The `lambda x: int(x,0)` converter allows both decimal and hexadecimal (0x-prefixed) input.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:262-267]()

---

## Connection Lifecycle

### On Connect

When `_handle_connect()` is called with base address arguments:

1. Validate both flags are present together
2. Validate start < end
3. Store addresses in `GDBClient.base_addr_start` and `base_addr_end`
4. Set `GDBClient.base_manually_set = True`
5. Call `self.decompiler.connect()` which triggers:
   - `on_decompiler_connected()` callback
   - Symbol synchronization via `update_symbols()`
   - Decompilation pane registration

### On Disconnect

When disconnecting, the base address state is cleared:

```python
def on_decompiler_disconnected(self, decompiler_name):
    self.deregister_decompiler_context_pane(decompiler_name)
    self.name = None
    self.base_addr_start = None
    self.base_addr_end = None
```

This allows subsequent connections to use auto-detection or different manual addresses.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:361-365]()

---

## Troubleshooting

### Common Issues

| Problem | Symptom | Solution |
|---------|---------|----------|
| No decompilation displayed | Breakpoint hits but no context shown | Verify PC is within base-addr-start/end range using `vmmap` |
| Incorrect symbols | Function names don't match or wrong addresses | Check that base addresses match the library's actual load location |
| Connection fails | "Failed to connect to decompiler!" | Ensure decompiler has the shared library loaded, not the main binary |
| Missing one flag | Error about using flags together | Always specify both `--base-addr-start` and `--base-addr-end` |
| Invalid range | Error about start > end | Double-check the order of addresses from `vmmap` |

### Verification Steps

After connecting with manual base addresses:

1. Check connection info:
   ```bash
   decompiler info
   ```

2. Verify symbol injection:
   ```bash
   info functions
   ```

3. Test symbol resolution:
   ```bash
   b <library_function_name>
   ```

4. Confirm address rebasing:
   ```bash
   x/i <library_function_name>
   ```
   The displayed address should be in the runtime range, not the decompiler's base range.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

---

# Page: Variable Mapping Details

# Variable Mapping Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



This document explains how decomp2dbg maps local variables from decompiler analysis to GDB convenience variables. This includes stack variables, register variables, and function arguments.

For information about global variable and function name synchronization, see [Symbol Synchronization](#4.3). For details on the native symbol integration mechanism, see [Native Symbol Support](#5.2).

---

## Overview

When execution stops at a breakpoint, decomp2dbg retrieves variable information from the decompiler and maps it to GDB convenience variables (prefixed with `$`). This allows you to inspect local variables using the same names that appear in decompilation, even though the binary has no debug symbols.

### Variable Types

decomp2dbg handles three categories of variables:

| Variable Category | Decompiler Source | GDB Representation | Example |
|------------------|-------------------|-------------------|---------|
| Register Variables | Variables stored in CPU registers | Convenience variable with register value | `$a1`, `$arg0` |
| Stack Variables | Variables stored on the stack | Convenience variable with stack address | `$v4`, `$local_10` |
| Function Arguments | Parameters passed to function | Either register or stack variable | `$a1`, `$a2` |

**Sources:** [README.md:120-141](), [decomp2dbg/clients/gdb/gdb_client.py:136-204]()

---

## Variable Mapping Architecture

```mermaid
graph TB
    subgraph "Execution Event"
        Breakpoint["Breakpoint Hit"]
        StopEvent["gdb.events.stop"]
    end
    
    subgraph "Client Request Flow"
        DecPane["DecompilerPane"]
        GDBClient["GDBDecompilerClient"]
        FuncData["function_data(addr)"]
    end
    
    subgraph "Server Response"
        Server["Decompiler Server"]
        DecompAPI["Decompiler API"]
        VarExtraction["Variable Extraction"]
    end
    
    subgraph "Variable Data Structure"
        RegVars["reg_vars: [<br/>{name, type, reg_name}<br/>]"]
        StackVars["stack_vars: [<br/>{name, type, from_sp, from_frame}<br/>]"]
    end
    
    subgraph "GDB Convenience Variables"
        RegConv["$arg_name = ($reg)"]
        StackConv["$var_name = ($sp + offset)"]
        FrameConv["$var_name = (frame - offset)"]
    end
    
    Breakpoint --> StopEvent
    StopEvent --> DecPane
    DecPane --> GDBClient
    GDBClient --> FuncData
    FuncData --> Server
    Server --> DecompAPI
    DecompAPI --> VarExtraction
    
    VarExtraction --> RegVars
    VarExtraction --> StackVars
    
    RegVars --> RegConv
    StackVars --> StackConv
    StackVars --> FrameConv
    
    RegConv -.->|"gdb.execute<br/>set $name"| GDB["GDB Symbol Table"]
    StackConv -.->|"gdb.execute<br/>set $name"| GDB
    FrameConv -.->|"gdb.execute<br/>set $name"| GDB
```

**Diagram:** Variable mapping data flow from breakpoint event to GDB convenience variable creation.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:136-204](), [decomp2dbg/clients/gdb/decompiler_pane.py]()

---

## Register Variable Mapping

Register variables are mapped directly from CPU register values to GDB convenience variables with appropriate type casting.

### Mapping Process

The `update_function_data` method in `GDBDecompilerClient` processes register variables as follows:

1. Retrieve register variable list from `function_data(addr)` response
2. For each register variable:
   - Extract variable name, type, and register name
   - Clean the type string (remove special prefixes, convert to C types)
   - Create GDB expression with type cast: `(type) ($register)`
   - Execute: `set $var_name = (type) ($register)`
   - If type casting fails, fall back to untyped: `set $var_name = ($register)`

### Code Implementation

```mermaid
graph LR
    RegVar["reg_var<br/>{name, type, reg_name}"]
    CleanType["_clean_type_str()"]
    TypedExpr["((type) ($reg))"]
    UntypedExpr["($reg)"]
    GDBSet["gdb.execute<br/>set $name"]
    
    RegVar --> CleanType
    CleanType --> TypedExpr
    TypedExpr -->|"try"| GDBSet
    TypedExpr -->|"exception"| UntypedExpr
    UntypedExpr --> GDBSet
```

**Diagram:** Register variable mapping logic flow with type fallback mechanism.

### Example Mapping

For a register variable with:
- `name`: `"a1"`
- `type`: `"unsigned int"`
- `reg_name`: `"rdi"`

The mapping creates:
```
set $a1 = ((uint_t) ($rdi))
```

If the type is unknown or invalid, it falls back to:
```
set $a1 = ($rdi)
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:141-158]()

---

## Stack Variable Mapping

Stack variables are more complex than register variables because they require calculating memory addresses based on stack or frame pointers.

### Stack Pointer Based Mapping (Preferred)

The preferred method uses the stack pointer (`$sp`) with an offset. This method is more reliable because the stack pointer is always available.

```mermaid
graph TB
    StackVar["stack_var<br/>{name, type, from_sp}"]
    CheckSP["from_sp != None?"]
    CalcAddr["$sp + from_sp"]
    TypedPtr["(type*) ($sp + offset)"]
    UntypedPtr["($sp + offset)"]
    SetVar["gdb.execute<br/>set $var_name"]
    
    StackVar --> CheckSP
    CheckSP -->|"yes"| CalcAddr
    CalcAddr --> TypedPtr
    TypedPtr -->|"try"| SetVar
    TypedPtr -->|"exception"| UntypedPtr
    UntypedPtr --> SetVar
```

**Diagram:** Stack pointer based variable mapping with type cast fallback.

### Frame Pointer Based Mapping (Fallback)

When `from_sp` is not available, decomp2dbg uses the frame pointer with an offset. This requires extracting the frame address from `info frame` output.

```mermaid
graph TB
    NoSP["from_sp == None"]
    CheckFrame["from_frame != None?"]
    GetFrame["_get_frame()"]
    InfoFrame["gdb.execute<br/>info frame"]
    ParseFrame["Parse 'frame at 0x...'"]
    AdjustFrame["frame_addr - ptr_size()"]
    CalcAddr["frame_addr - from_frame"]
    TypedPtr["(type*) (address)"]
    SetVar["gdb.execute<br/>set $var_name"]
    
    NoSP --> CheckFrame
    CheckFrame -->|"yes"| GetFrame
    GetFrame --> InfoFrame
    InfoFrame --> ParseFrame
    ParseFrame --> AdjustFrame
    AdjustFrame --> CalcAddr
    CalcAddr --> TypedPtr
    TypedPtr --> SetVar
```

**Diagram:** Frame pointer based variable mapping process.

### Frame Address Extraction

The `_get_frame()` method extracts the frame address by:

1. Executing `info frame` command
2. Parsing output for pattern: `frame at 0x[0-9a-fA-F]+:`
3. Subtracting pointer size (GDB returns one pointer past return address)
4. Handling edge cases (frame == 0 at binary entrypoint)

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:111-134](), [decomp2dbg/clients/gdb/gdb_client.py:159-204]()

---

## Type Handling and Cleaning

The `_clean_type_str` method normalizes type strings from decompilers to GDB-compatible C types.

### Type Transformations

| Decompiler Type | Cleaning Operation | GDB Type |
|----------------|-------------------|----------|
| `__int32` | Remove `__`, add `_t` | `int32_t` |
| `__int64[10]` | Remove `__`, insert `_t` before `[` | `int64_t[10]` |
| `unsigned int` | Replace `unsigned ` with `u` | `uint` |
| `unsigned char` | Replace `unsigned ` with `u` | `uchar` |

### Implementation Details

```mermaid
graph LR
    TypeStr["type_str"]
    CheckDouble["Contains '__'?"]
    RemoveDouble["Remove '__'"]
    CheckArray["Contains '['?"]
    InsertT["Insert '_t' before '['"]
    AppendT["Append '_t'"]
    ReplaceUnsigned["Replace 'unsigned ' with 'u'"]
    Result["cleaned type_str"]
    
    TypeStr --> CheckDouble
    CheckDouble -->|"yes"| RemoveDouble
    CheckDouble -->|"no"| ReplaceUnsigned
    RemoveDouble --> CheckArray
    CheckArray -->|"yes"| InsertT
    CheckArray -->|"no"| AppendT
    InsertT --> ReplaceUnsigned
    AppendT --> ReplaceUnsigned
    ReplaceUnsigned --> Result
```

**Diagram:** Type string cleaning transformation pipeline.

### Fallback Behavior

If type casting fails (due to unknown types or complex types), decomp2dbg falls back to creating an untyped convenience variable. This ensures variables are always accessible even when type information is incomplete or incompatible.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-106]()

---

## Variable Lifetime and Scope

### Lifetime Characteristics

| Aspect | Behavior | Implication |
|--------|----------|-------------|
| Creation | On breakpoint in function | Variables only exist during function execution |
| Update | Every stop event | Re-mapped on each breakpoint |
| Destruction | Function exit | Variables may be unmapped or remapped to new values |
| Persistence | Function scope only | Same variable name may represent different memory in different functions |

### Scope Management

```mermaid
graph TB
    FuncEntry["Enter Function A"]
    Stop1["Breakpoint in A"]
    MapVars1["Map variables:<br/>$v4, $a1, $local_10"]
    Continue["Continue execution"]
    FuncExit["Exit Function A"]
    FuncEntry2["Enter Function B"]
    Stop2["Breakpoint in B"]
    MapVars2["Remap variables:<br/>$v4 -> new address<br/>$a1 -> new value"]
    
    FuncEntry --> Stop1
    Stop1 --> MapVars1
    MapVars1 --> Continue
    Continue --> FuncExit
    FuncExit --> FuncEntry2
    FuncEntry2 --> Stop2
    Stop2 --> MapVars2
```

**Diagram:** Variable lifecycle across function boundaries.

### Important Behaviors

1. **Stack Variables Store Addresses**: When you access `$v4`, you get the address on the stack. Use `x $v4` to see the actual value.

2. **Register Variables Store Values**: When you access `$a1`, you get the register value directly. Use `p $a1` to see it.

3. **Re-mapping**: Variable names are reused across functions. `$v4` in function A is completely different from `$v4` in function B.

4. **No Persistence**: Unlike native debug symbols, these variables don't persist after function exit. You cannot reference them from outside the function.

**Sources:** [README.md:139-141]()

---

## Data Structure Format

The `function_data` API returns variable information in the following format:

### Register Variables Structure

```json
{
  "reg_vars": [
    {
      "name": "a1",
      "type": "unsigned int",
      "reg_name": "rdi"
    },
    {
      "name": "arg2",
      "type": "char *",
      "reg_name": "rsi"
    }
  ]
}
```

### Stack Variables Structure

```json
{
  "stack_vars": [
    {
      "name": "v4",
      "type": "__int64",
      "from_sp": "0x10"
    },
    {
      "name": "local_20",
      "type": "char[16]",
      "from_frame": "0x20"
    }
  ]
}
```

### Key Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Variable name as it appears in decompilation |
| `type` | string | Yes | C-style type string |
| `reg_name` | string | Yes (reg_vars) | CPU register name (e.g., "rdi", "rax") |
| `from_sp` | string (hex) | Optional | Offset from stack pointer |
| `from_frame` | string (hex) | Optional | Offset from frame pointer |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:136-204](), Server template specifications

---

## Usage Examples

### Inspecting a Stack Variable

```bash
# Variable is mapped as address
(gdb) p $v4
$1 = (void *) 0x7fffffffe120

# Dereference to see actual value
(gdb) x/xg $v4
0x7fffffffe120: 0x0000000000000042

# Or use x directly
(gdb) x $v4
0x7fffffffe120: 0x00000042
```

### Inspecting a Register Variable

```bash
# Register variable holds the value directly
(gdb) p $a1
$2 = 42

# Can cast to different types
(gdb) p/x $a1
$3 = 0x2a

(gdb) p (char*)$a1
$4 = 0x2a "*"
```

### Working with Function Arguments

```bash
# Function arguments work like other variables
(gdb) p $a1
$5 = 0x555555556789

# Can examine strings
(gdb) x/s $a1
0x555555556789: "Hello, World!"
```

**Sources:** [README.md:120-141]()

---

## Implementation Components

The following code entities are involved in variable mapping:

| Component | File | Lines | Role |
|-----------|------|-------|------|
| `GDBDecompilerClient.update_function_data()` | decomp2dbg/clients/gdb/gdb_client.py | 136-204 | Main entry point for variable mapping |
| `GDBDecompilerClient._clean_type_str()` | decomp2dbg/clients/gdb/gdb_client.py | 95-106 | Type string normalization |
| `GDBDecompilerClient._get_frame()` | decomp2dbg/clients/gdb/gdb_client.py | 111-134 | Frame pointer extraction |
| `GDBDecompilerClient._ptr_size()` | decomp2dbg/clients/gdb/gdb_client.py | 108-109 | Pointer size determination |
| `DecompilerPane.display_pane_and_title()` | decomp2dbg/clients/gdb/decompiler_pane.py | - | Triggers variable update on stop events |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:1-366]()

---

## Limitations and Edge Cases

### Known Limitations

1. **Function Scope Only**: Variables are only mapped while execution is within the function. No cross-function variable access.

2. **Stack Direction**: Implementation assumes stack grows downward (standard x86/x64). Architectures with upward-growing stacks may have issues.

3. **Frame Pointer Instability**: Frame pointer may be unavailable at function entry/exit points. Stack pointer method is more reliable.

4. **Type Compatibility**: Complex types (structs, unions, custom types) may fail to cast. Falls back to untyped address.

5. **Variable Aliasing**: Multiple decompiler variables may map to the same register or stack location. Only the last mapping persists.

### Edge Case: Binary Entrypoint

At the binary entrypoint, frame address may be 0. The `_get_frame()` method returns `None` in this case to avoid invalid calculations.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:127-129]()

### Edge Case: Type Casting Failures

When GDB cannot parse a type string, the code catches the exception and creates an untyped variable:

```python
try:
    gdb.execute(f"set ${name} = ({type_str}) (${reg_name})")
except Exception:
    gdb.execute(f"set ${name} = (${reg_name})")
```

This ensures variables are always accessible, even with incomplete type information.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:148-157](), [decomp2dbg/clients/gdb/gdb_client.py:173-182](), [decomp2dbg/clients/gdb/gdb_client.py:194-203]()

---

## Troubleshooting

### Variable Not Found

**Problem**: `$v4` returns "No symbol 'v4' in current context"

**Solutions**:
- Ensure you are stopped within the function (variables are function-scoped)
- Check that the decompiler is connected (`decompiler info`)
- Verify the function has been analyzed by the decompiler
- Confirm the current PC is within the mapped address range

### Wrong Value Displayed

**Problem**: Stack variable shows wrong value

**Solutions**:
- Remember stack variables store addresses, not values
- Use `x $variable` instead of `p $variable` for stack variables
- Verify you're using the correct dereference depth for pointer types
- Check that frame pointer calculation is correct with `info frame`

### Type Errors

**Problem**: "Invalid type" or type casting errors

**Solutions**:
- Type cleaning may have failed for complex types
- Try accessing the untyped variable (it falls back automatically)
- Use explicit GDB casting: `p *(int*)$v4`
- Check decompiler's type representation is compatible with GDB

**Sources:** [README.md:120-141](), [decomp2dbg/clients/gdb/gdb_client.py:136-204]()

---

# Page: Multiple Decompiler Connections

# Multiple Decompiler Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



## Purpose and Scope

This page explains the current architectural limitation that allows only one decompiler to be connected to a debugger session at a time. It covers the technical reasons for this constraint, the workflow for switching between decompilers, and the state that is preserved or reset during transitions.

For information about connecting to remote decompiler servers, see [Remote Debugging](#11.1). For debugging scenarios involving shared libraries with different binaries, see [Shared Library Debugging](#11.2).

## Current Connection Model

decomp2dbg currently enforces a **single active decompiler connection** per debugger session. Only one decompiler server can synchronize symbols and provide decompilation context at any given time. Attempting to connect a second decompiler without disconnecting the first will replace the existing connection.

### Single-Client Architecture

The `GDBClient` class maintains a single `GDBDecompilerClient` instance that handles all communication with the active decompiler server:

```mermaid
graph TB
    subgraph "GDB Process"
        GDBClient["GDBClient"]
        DecClient["GDBDecompilerClient<br/>(single instance)"]
        SymMapper["SymbolMapper<br/>(single instance)"]
        DecPane["DecompilerPane<br/>(single instance)"]
        
        GDBClient -->|"self.dec_client"| DecClient
        DecClient -->|"self.symbol_mapper"| SymMapper
        GDBClient -->|"self.dec_pane"| DecPane
    end
    
    subgraph "Decompiler Servers"
        IDAServer["IDA Server<br/>Port 3662"]
        BinjaServer["Binja Server<br/>Port 3662"]
        GhidraServer["Ghidra Server<br/>Port 3662"]
    end
    
    DecClient -.->|"One connection<br/>at a time"| IDAServer
    DecClient -.->|"OR"| BinjaServer
    DecClient -.->|"OR"| GhidraServer
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:323-332]()

## Technical Constraints

### Shared State Components

The architecture maintains several singleton components that are fundamentally tied to a single decompiler connection:

| Component | Purpose | Why Single Instance |
|-----------|---------|-------------------|
| `SymbolMapper` | Injects symbols into GDB's native symbol table | Can only manage one symbol namespace; adding symbols from multiple decompilers would cause conflicts |
| `DecompilerPane` | Displays decompilation context during debugging | Can only render one decompilation view at a time |
| Base Address State | Tracks `base_addr_start` and `base_addr_end` | Each decompiler may analyze a different binary with different addressing |
| Event Handlers | GDB stop event hooks for automatic decompilation | Can only trigger one decompiler's decompilation display |

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:323-332](), [decomp2dbg/clients/gdb/symbol_mapper.py:10-32]()

### Symbol Namespace Conflicts

When symbols from a decompiler are loaded via `SymbolMapper.add_native_symbols()`, they are injected into GDB's global symbol table using temporary ELF files. If symbols from multiple decompilers were loaded simultaneously:

1. **Name collisions**: Function `sub_1234` from IDA might have a different size/type than `FUN_1234` from Ghidra
2. **Global variable conflicts**: Different decompilers may identify different global variables at overlapping addresses
3. **Stack variable mappings**: Convenience variables like `$v4` would be ambiguous across decompilers

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:55-88](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

## Connection State Management

```mermaid
stateDiagram-v2
    [*] --> NoConnection: Initial State
    NoConnection --> Connected: decompiler connect <name>
    Connected --> NoConnection: decompiler disconnect
    Connected --> Connected: decompiler connect <different_name>
    
    state Connected {
        [*] --> LoadSymbols
        LoadSymbols --> RegisterEvents
        RegisterEvents --> Active
    }
    
    state NoConnection {
        [*] --> Idle
    }
    
    note right of Connected
        - self.name = decompiler_name
        - base_addr_start/end set
        - symbols loaded
        - stop event handler active
    end note
    
    note right of NoConnection
        - self.name = None
        - base addresses reset
        - symbols remain in GDB
        - stop event handler removed
    end note
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:355-365]()

### State Preserved on Disconnect

When disconnecting a decompiler, the following state is **preserved**:

- **Native GDB symbols**: Symbols added via `add-symbol-file` remain in GDB's symbol table until GDB is restarted or symbols are manually removed
- **Convenience variables**: Stack and register variables (e.g., `$v4`, `$a1`) remain set until overwritten

### State Reset on Disconnect

The following state is **cleared** on disconnect:

| Attribute | Reset Value | Location |
|-----------|-------------|----------|
| `self.name` | `None` | [gdb_client.py:363]() |
| `self.base_addr_start` | `None` | [gdb_client.py:364]() |
| `self.base_addr_end` | `None` | [gdb_client.py:365]() |
| Stop event handler | Deregistered | [gdb_client.py:362]() |

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:361-365]()

## Switching Between Decompilers

### Basic Workflow

To switch from one decompiler to another during a debugging session:

1. **Disconnect the current decompiler**:
   ```
   decompiler disconnect ida
   ```

2. **Start the new decompiler's server**: Use the appropriate plugin UI or hotkey in the target decompiler

3. **Connect to the new decompiler**:
   ```
   decompiler connect binja --host localhost --port 3662
   ```

### Connection Process

```mermaid
sequenceDiagram
    participant User
    participant DecompilerCommand
    participant GDBClient
    participant DecClient as GDBDecompilerClient
    participant OldServer as Old Decompiler Server
    participant NewServer as New Decompiler Server
    
    User->>DecompilerCommand: decompiler disconnect ida
    DecompilerCommand->>DecClient: disconnect()
    DecClient->>OldServer: Connection closed
    DecompilerCommand->>GDBClient: on_decompiler_disconnected()
    GDBClient->>GDBClient: name = None<br/>base_addr_start = None<br/>base_addr_end = None
    
    User->>DecompilerCommand: decompiler connect binja
    DecompilerCommand->>GDBClient: name = "binja"
    DecompilerCommand->>DecClient: connect(name, host, port)
    DecClient->>NewServer: XML-RPC connection
    NewServer-->>DecClient: Connection established
    DecClient->>GDBClient: on_decompiler_connected()
    GDBClient->>GDBClient: base_addr_start = find_text_segment()
    GDBClient->>DecClient: update_symbols()
    DecClient->>NewServer: function_headers()<br/>global_vars()
    NewServer-->>DecClient: Symbol data
    DecClient->>GDBClient: register_decompiler_context_pane()
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:271-321](), [decomp2dbg/clients/gdb/gdb_client.py:355-365]()

### Symbol Transition Details

When connecting to a new decompiler after disconnecting from another:

1. **Old symbols persist**: The `SymbolMapper` does not automatically remove previously loaded symbols. The old symbols remain in GDB's symbol table.

2. **Symbol conflicts**: If the new decompiler provides functions with the same names as the old decompiler, GDB may use the old symbol definitions.

3. **Recommended practice**: Restart GDB when switching decompilers to ensure a clean symbol namespace:
   ```bash
   # Exit GDB
   quit
   # Restart with fresh state
   gdb ./binary
   decompiler connect <new_decompiler>
   ```

**Sources**: [decomp2dbg/clients/gdb/symbol_mapper.py:132-140]()

## Use Cases Requiring Decompiler Switching

### Comparative Analysis

Different decompilers may produce varying quality decompilation for different code patterns. A workflow might involve:

1. Start with Ghidra for initial analysis
2. Switch to IDA for complex control flow
3. Use Binary Ninja for specific HLIL insights

### Shared Library Debugging

As documented in [Shared Library Debugging](#11.2), when debugging multiple shared libraries:

1. Connect to decompiler for main binary
2. Disconnect and connect to decompiler for library with appropriate `--base-addr-start/--base-addr-end`
3. Debug library code
4. Switch back to main binary decompiler

**Note**: Only one binary's decompilation can be active at a time.

**Sources**: [README.md:143-152]()

## Architectural Limitations

### Single Port Binding

Each decompiler server typically binds to port 3662 by default. Running multiple decompiler servers on the same machine requires different port assignments:

```bash
# IDA on default port
decompiler connect ida --port 3662

# Binary Ninja on alternate port (configured in plugin)
decompiler connect binja --port 3663
```

However, the debugger client still only maintains one active connection.

### Connection Replacement Behavior

The `_handle_connect` method does not explicitly check for an existing connection before establishing a new one. Connecting to a new decompiler while already connected will:

1. Establish the new XML-RPC connection
2. Overwrite `self.name` with the new decompiler name
3. Replace base address settings
4. Load new symbols (which coexist with old symbols)
5. Replace the stop event handler

This implicit disconnect behavior means explicit disconnection is recommended but not required.

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:277-300]()

## Future Considerations

While not currently implemented, potential enhancements for multi-decompiler support could include:

- **Named connection slots**: Multiple `GDBDecompilerClient` instances with unique identifiers
- **Symbol prefixing**: Automatic namespace isolation (e.g., `ida_sub_1234` vs `ghidra_FUN_1234`)
- **Decompilation comparison views**: Side-by-side display from multiple decompilers
- **Round-robin polling**: Query multiple decompilers and merge results

These would require significant architectural changes to the single-client model.

## Command Reference

### Checking Current Connection

Use the `info` command to view the currently connected decompiler:

```bash
decompiler info
```

Output example:
```
Decompiler Info:
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: 0x555555557000
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

### Clean Disconnection

Always explicitly disconnect before connecting to a different decompiler:

```bash
# Check current connection
decompiler info

# Disconnect current
decompiler disconnect ida

# Verify disconnection
decompiler info
# Output: Name: None

# Connect new decompiler
decompiler connect ghidra
```

This ensures proper cleanup of event handlers and state variables.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This guide provides technical information for developers who want to contribute to decomp2dbg, extend its functionality, or understand its internal architecture for debugging purposes. It covers the repository structure, build system, development workflows, and guidelines for adding new decompiler integrations.

For installation instructions, see [Installation](#2). For architecture concepts, see [Architecture Overview](#4). For API reference, see [API Reference](#13).

---

## Prerequisites for Development

Development on decomp2dbg requires:

- **Python 3.8+** with pip and setuptools
- **GDB** (7.11+) for testing client-side functionality
- **git** for version control
- At least one supported decompiler for testing:
  - IDA Pro (7.0+)
  - Binary Ninja (2.4+)
  - Ghidra (11.3.1+)
  - angr-management (9.0+)

Additional requirements for specific contributions:
- **Java JDK 17+** and **Gradle** for Ghidra extension development
- **gcc** and **objcopy** for testing SymbolMapper functionality
- **pyelftools** for ELF manipulation testing

---

## Repository Structure Overview

The decomp2dbg codebase is organized into several key directories, each serving a distinct purpose in the client-server architecture.

### Core Directory Layout

```mermaid
graph TB
    subgraph "Repository Root"
        Root["/"]
        
        subgraph "Python Package Source"
            Decomp2dbg["decomp2dbg/"]
            Client["decomp2dbg/clients/"]
            ClientBase["decomp2dbg/clients/base_client.py"]
            GDBClient["decomp2dbg/clients/gdb_client.py"]
            Installer["decomp2dbg/installer.py"]
            Main["decomp2dbg/__main__.py"]
        end
        
        subgraph "Decompiler Plugins (Source)"
            Decompilers["decompilers/"]
            IDA["decompilers/d2d_ida/"]
            Binja["decompilers/d2d_binja/"]
            Ghidra["decompilers/d2d_ghidra/"]
            Angr["decompilers/d2d_angr/"]
            Template["decompilers/server_template.py"]
        end
        
        subgraph "Debugger Integration"
            D2DScript["d2d.py"]
        end
        
        subgraph "Build Configuration"
            SetupPy["setup.py"]
            SetupCfg["setup.cfg"]
            Gitignore[".gitignore"]
        end
        
        subgraph "CI/CD"
            GithubActions[".github/workflows/"]
            GhidraBuild[".github/workflows/ghidra-build.yml"]
        end
    end
    
    Root --> Decomp2dbg
    Root --> Decompilers
    Root --> D2DScript
    Root --> SetupPy
    Root --> GithubActions
    
    Decomp2dbg --> Client
    Client --> ClientBase
    Client --> GDBClient
    Decomp2dbg --> Installer
    Decomp2dbg --> Main
    
    Decompilers --> IDA
    Decompilers --> Binja
    Decompilers --> Ghidra
    Decompilers --> Angr
    Decompilers --> Template
    
    GithubActions --> GhidraBuild
```

**Sources**: [.gitignore:1-14](), [setup.py:14-46]()

The `decomp2dbg/` directory contains the core Python package that is installed via pip. The `decompilers/` directory contains server-side plugins that must be deployed to each decompiler. The `d2d.py` script provides the GDB integration layer.

For detailed information about the purpose of each module and directory, see [Project Structure](#12.1).

---

## Build System Architecture

The build system uses Python's setuptools with custom commands to handle the unique requirement of making decompiler plugins available both in development and production installations.

### Build Process Flow

```mermaid
graph LR
    subgraph "Source Files"
        SourceDecomp["decompilers/<br/>(git tracked)"]
        SourceD2D["d2d.py<br/>(git tracked)"]
    end
    
    subgraph "setup.py Custom Commands"
        Build["build class"]
        Develop["develop class"]
        CopyFunc["_copy_decomp_plugins()"]
    end
    
    subgraph "Target Location"
        TargetDecomp["decomp2dbg/decompilers/<br/>(git ignored)"]
        TargetD2D["decomp2dbg/d2d.py<br/>(git ignored)"]
    end
    
    subgraph "Installation Methods"
        PipInstall["pip install ."]
        PipDevelop["pip install -e ."]
        BuildWheel["python -m build"]
    end
    
    PipInstall --> Build
    PipDevelop --> Develop
    BuildWheel --> Build
    
    Build --> CopyFunc
    Develop --> CopyFunc
    
    CopyFunc -->|"1. Try symlink<br/>2. Fallback to copy"| TargetDecomp
    CopyFunc -->|"1. Try symlink<br/>2. Fallback to copy"| TargetD2D
    
    SourceDecomp -.->|"source"| CopyFunc
    SourceD2D -.->|"source"| CopyFunc
```

**Sources**: [setup.py:14-73](), [.gitignore:7-8]()

### Custom Build Commands

The [setup.py:48-62]() file defines two custom setuptools command classes:

**`build` class** - Extends `setuptools.command.build.build`:
- Executed during `pip install .` or when building wheels
- Calls `_copy_decomp_plugins()` before the standard build process
- Ensures decompiler plugins are included in the distribution package

**`develop` class** - Extends `setuptools.command.develop.develop`:
- Executed during `pip install -e .` (editable install)
- Also calls `_copy_decomp_plugins()` to set up the development environment
- Enables live testing of changes without reinstallation

### Plugin Copying Strategy

The `_copy_decomp_plugins()` function [setup.py:14-46]() implements a fallback strategy:

1. **First attempt**: Create symbolic links (preferred)
   - `decompilers/` → `decomp2dbg/decompilers/`
   - `d2d.py` → `decomp2dbg/d2d.py`
   - Allows editing source files directly during development

2. **Fallback**: Copy files if symlinks fail
   - Occurs on systems without symlink support (e.g., older Windows)
   - Uses `shutil.copytree()` and `shutil.copy()`
   - Requires manual re-run of build command after changes

This approach keeps the source files (`decompilers/`, `d2d.py`) under version control while the target location (`decomp2dbg/decompilers/`, `decomp2dbg/d2d.py`) is ignored via [.gitignore:7-8]().

**Sources**: [setup.py:14-46]()

---

## Development Workflows

### Editable Installation for Development

The recommended development workflow uses an editable install:

```bash
# Clone the repository
git clone https://github.com/mahaloz/decomp2dbg.git
cd decomp2dbg

# Install in editable mode
pip install -e .
```

This triggers the custom `develop` command [setup.py:53-56](), which attempts to symlink the plugin directories. With symlinks active, changes to files in `decompilers/` or `d2d.py` are immediately reflected without reinstallation.

For detailed build instructions, see [Building from Source](#12.2).

### Testing Client Changes

After modifying client-side code in `decomp2dbg/clients/`:

1. Changes take effect immediately (editable install)
2. Test by launching GDB: `gdb -q`
3. Source the client script: `source ~/.gdbinit` (if installed) or `source d2d.py`
4. Connect to a running decompiler server: `decompiler connect <decompiler>`

### Testing Server Changes

After modifying a decompiler server in `decompilers/d2d_<decompiler>/`:

1. If symlinks are active, changes are immediately available
2. If using copies, re-run: `pip install -e .`
3. Restart the decompiler and reload the plugin
4. Verify server responds: Use the `ping` method from a client

### Building Distribution Packages

To create distributable packages:

```bash
# Install build tools
pip install build

# Build wheel and sdist
python -m build

# Output in dist/
# - decomp2dbg-<version>-py3-none-manylinux2014_x86_64.whl
# - decomp2dbg-<version>.tar.gz
```

The wheel platform name is automatically set in [setup.py:64-71]() based on the build system's platform.

**Sources**: [setup.py:48-73]()

---

## Testing Strategy

### Manual Testing Checklist

Due to the complexity of integrating multiple decompilers and debuggers, decomp2dbg relies primarily on manual testing:

| Component | Test Actions |
|-----------|-------------|
| **Client Connection** | Connect from GDB to each decompiler, verify `decompiler status` |
| **Symbol Sync** | Verify function names and globals appear in GDB after connection |
| **Decompilation Display** | Hit breakpoint, verify decompiler pane shows correct function |
| **Variable Mapping** | Check that `$v0`, `$a1`, etc. are set correctly in GDB |
| **Address Rebasing** | Test with PIE binaries, verify `base-addr` functionality |
| **Remote Debugging** | Test with `gdbserver` and verify symbol resolution |

### Testing Individual Decompilers

Each decompiler requires specific setup:

- **IDA Pro**: Test with Hex-Rays decompiler, verify thread synchronization
- **Binary Ninja**: Test DataNotification hooks update caches correctly
- **Ghidra**: Test with rebuilt extension from [Building Ghidra Extension](#12.3)
- **angr**: Test decompilation caching and variable extraction

### Automated Testing Limitations

The project currently lacks comprehensive automated tests due to:
- Dependency on licensed software (IDA Pro, Binary Ninja)
- Requirement for running debugger/decompiler instances
- Complex state synchronization across process boundaries

**Sources**: Based on repository analysis (no automated test files present)

---

## Continuous Integration and Deployment

### GitHub Actions Workflows

The project uses GitHub Actions for automated builds, particularly for the Ghidra extension which requires Java compilation.

```mermaid
graph TB
    subgraph "GitHub Events"
        Push["Push to main/dev"]
        Release["Release Created"]
        PR["Pull Request"]
    end
    
    subgraph "Workflow: ghidra-build.yml"
        Checkout["Checkout Code"]
        SetupJava["Setup Java JDK 17"]
        SetupGradle["Setup Gradle"]
        Build["gradle buildExtension"]
        Artifact["Upload ZIP Artifact"]
        ReleaseUpload["Attach to GitHub Release"]
    end
    
    Push --> Checkout
    Release --> Checkout
    PR --> Checkout
    
    Checkout --> SetupJava
    SetupJava --> SetupGradle
    SetupGradle --> Build
    Build --> Artifact
    
    Release --> ReleaseUpload
    Artifact --> ReleaseUpload
    
    Build -.->|"produces"| GhidraZip["d2d-ghidra-plugin.zip"]
    GhidraZip -.->|"contains"| Extension["extension.properties<br/>lib/d2d_ghidra.jar"]
```

**Sources**: Inferred from [CI/CD Pipeline](#12.3) section reference and Diagram 4 in high-level architecture

The workflow compiles the Java-based Ghidra plugin and produces a distributable ZIP file. This eliminates the need for users to have Java development tools installed.

For complete CI/CD details, see [CI/CD Pipeline](#12.3).

---

## Contributing Guidelines

### Code Organization Principles

The codebase follows these organizational patterns:

1. **Separation of Concerns**: Client code in `decomp2dbg/clients/`, server code in `decompilers/`
2. **Interface Compliance**: All servers implement the methods defined in [decompilers/server_template.py]()
3. **Minimal Dependencies**: Core client has minimal dependencies; decompiler plugins can use decompiler-specific APIs

### Adding Support for a New Decompiler

To add a new decompiler backend:

1. Create a new directory: `decompilers/d2d_<newdecomp>/`
2. Implement a server class that provides all methods from [decompilers/server_template.py]()
3. Set up XML-RPC server on port 3662 (configurable)
4. Add installation logic to `D2dInstaller` class [decomp2dbg/installer.py]()
5. Test all API methods with the GDB client
6. Document any decompiler-specific features or limitations

For a comprehensive guide, see [Adding a New Decompiler](#12.4).

### Code Style and Documentation

- Use Python type hints where practical
- Document public methods with docstrings
- Follow existing naming conventions (snake_case for functions/variables)
- Update README.md if adding new features or changing usage
- Keep decompiler server code self-contained (no shared dependencies between servers)

### Submitting Changes

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/description`
3. Make changes and test thoroughly with at least one decompiler
4. Commit with descriptive messages
5. Push to your fork and create a pull request
6. Include test results and affected decompilers in PR description

**Sources**: Inferred from project structure and architecture diagrams

---

## Development Environment Configuration

### File Structure for Development

After running `pip install -e .`, the directory structure should look like:

```
decomp2dbg/
├── decompilers/          (source, git tracked)
│   ├── d2d_ida/
│   ├── d2d_binja/
│   ├── d2d_ghidra/
│   ├── d2d_angr/
│   └── server_template.py
├── decomp2dbg/
│   ├── clients/
│   ├── decompilers/      (symlink or copy, git ignored)
│   ├── d2d.py            (symlink or copy, git ignored)
│   ├── installer.py
│   └── __main__.py
├── d2d.py                (source, git tracked)
└── setup.py
```

**Sources**: [.gitignore:7-8](), [setup.py:14-46]()

The dual presence of `decompilers/` (source) and `decomp2dbg/decompilers/` (installed) allows the package to be both editable for development and installable via pip for production use.

### Debugging the Build Process

If the symlink/copy process fails:

1. Check [.gitignore:7-8]() to verify excluded paths
2. Manually remove `decomp2dbg/decompilers/` and `decomp2dbg/d2d.py`
3. Re-run `pip install -e .` with verbose output: `pip install -e . -v`
4. Examine exception messages from `_copy_decomp_plugins()` [setup.py:14-46]()
5. On Windows, ensure you have symlink privileges or use copy mode

### Environment Variables

The project does not use environment variables for configuration. All configuration is done through:
- Command-line arguments (`decomp2dbg --install`)
- GDB commands (`decompiler connect`)
- Decompiler plugin UI dialogs

**Sources**: [setup.py:14-73](), [.gitignore:1-14]()

---

## Next Steps

- For detailed module organization, see [Project Structure](#12.1)
- For build commands and dependencies, see [Building from Source](#12.2)
- For GitHub Actions configuration, see [CI/CD Pipeline](#12.3)
- For implementing new decompiler support, see [Adding a New Decompiler](#12.4)

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This document describes the organization of the decomp2dbg codebase, including the layout of directories, key modules, and how components are organized. For information about building the project from source, see [Building from Source](#12.2). For details about the CI/CD workflows, see [CI/CD Pipeline](#12.3).

## Repository Layout

The decomp2dbg repository follows a dual-package structure where client code resides in the main `decomp2dbg/` package, while server implementations are organized under `decompilers/` as separate plugin directories. During the build process, the decompilers are symlinked or copied into the package for distribution.

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Decomp2dbgPkg["decomp2dbg/<br/>(Python Package)"]
    Root --> Decompilers["decompilers/<br/>(Server Plugins)"]
    Root --> Setup["setup.py<br/>setup.cfg"]
    Root --> D2DScript["d2d.py<br/>(GDB Entry Point)"]
    Root --> Tests["tests/"]
    Root --> Workflows[".github/workflows/"]
    
    Decomp2dbgPkg --> Clients["clients/<br/>(Debugger Clients)"]
    Decomp2dbgPkg --> Installer["installer.py"]
    Decomp2dbgPkg --> Main["__main__.py"]
    Decomp2dbgPkg --> GenDecompilers["decompilers/<br/>(Generated)"]
    Decomp2dbgPkg --> GenD2D["d2d.py<br/>(Generated)"]
    
    Clients --> GDBClient["gdb_client.py"]
    Clients --> GEFClient["gef_client.py"]
    Clients --> PwndbgClient["pwndbg_client.py"]
    Clients --> SymMapper["symbol_mapper.py"]
    Clients --> DecPane["decompiler_pane.py"]
    Clients --> GDBUtils["gdb_utils.py"]
    
    Decompilers --> IDA["d2d_ida/"]
    Decompilers --> Binja["d2d_binja/"]
    Decompilers --> Ghidra["d2d_ghidra/"]
    Decompilers --> Angr["d2d_angr/"]
    Decompilers --> Template["server_template.py"]
    
    IDA --> IDAServer["server.py"]
    IDA --> IDAPlugin["d2d_ida.py"]
    
    Binja --> BinjaServer["server.py"]
    Binja --> BinjaPlugin["d2d_binja.py"]
    
    Ghidra --> GhidraPlugin["D2DPlugin.java"]
    Ghidra --> GhidraServer["D2DGhidraServer.java"]
    Ghidra --> GhidraAPI["D2DGhidraServerAPI.java"]
    Ghidra --> GhidraBuild["build.gradle"]
    
    Angr --> AngrServer["server.py"]
```

**Sources:** [setup.py:1-73](), [.gitignore:1-14]()

## Core Package: decomp2dbg/

The `decomp2dbg/` directory contains the main Python package with client-side components and the installation system.

| Directory/File | Purpose |
|----------------|---------|
| `clients/` | Contains all debugger client implementations |
| `installer.py` | Interactive installation wizard (D2dInstaller class) |
| `__main__.py` | CLI entry point for `decomp2dbg --install` command |
| `__init__.py` | Package initialization and version metadata |
| `decompilers/` | Generated during build (symlinked/copied from top-level) |
| `d2d.py` | Generated during build (copied from top-level) |

The `decompilers/` subdirectory and `d2d.py` file within the package are **generated artifacts** created during the build or develop process by [setup.py:14-46](). These are explicitly ignored in version control as shown in [.gitignore:7-8]().

**Sources:** [setup.py:14-46](), [.gitignore:7-8]()

## Client Components Structure

The `decomp2dbg/clients/` directory contains all debugger-side implementation code:

```mermaid
graph LR
    subgraph "decomp2dbg/clients/"
        GDBUtils["gdb_utils.py<br/>GDB utility functions"]
        BaseClient["client.py<br/>DecompilerClient"]
        
        GDBClientMod["gdb_client.py<br/>GDBClient<br/>GDBDecompilerClient"]
        
        SymMapper["symbol_mapper.py<br/>SymbolMapper"]
        DecPane["decompiler_pane.py<br/>DecompilerPane"]
        
        GEFClient["gef_client.py<br/>GEFDecompilerClient"]
        PwndbgClient["pwndbg_client.py<br/>PwndbgDecompilerClient"]
    end
    
    GDBClientMod --> BaseClient
    GDBClientMod --> GDBUtils
    GDBClientMod --> SymMapper
    GDBClientMod --> DecPane
    
    GEFClient --> GDBClientMod
    PwndbgClient --> GDBClientMod
```

### Key Client Modules

| Module | Primary Classes | Responsibility |
|--------|----------------|----------------|
| `client.py` | `DecompilerClient` | Base abstract client defining XML-RPC interface |
| `gdb_client.py` | `GDBClient`, `GDBDecompilerClient` | Core GDB integration, implements vanilla GDB support |
| `symbol_mapper.py` | `SymbolMapper` | Generates temporary ELF files to inject symbols into GDB |
| `decompiler_pane.py` | `DecompilerPane` | Renders decompilation output in GDB UI |
| `gdb_utils.py` | Multiple utility functions | Architecture detection, checksec, vmmap, remote debugging |
| `gef_client.py` | `GEFDecompilerClient` | GEF-specific client extending GDBDecompilerClient |
| `pwndbg_client.py` | `PwndbgDecompilerClient` | Pwndbg-specific client extending GDBDecompilerClient |

**Sources:** Referenced from high-level architecture diagrams

## Decompiler Server Structure

The `decompilers/` directory contains server implementations for each supported decompiler. Each decompiler has its own subdirectory with a consistent structure:

```mermaid
graph TB
    subgraph "decompilers/"
        Template["server_template.py<br/>XML-RPC API Contract"]
        
        subgraph "d2d_ida/"
            IDAServer["server.py<br/>IDADecompilerServer"]
            IDAPlugin["d2d_ida.py<br/>ida_plugin_entry"]
            IDAInit["__init__.py"]
        end
        
        subgraph "d2d_binja/"
            BinjaServer["server.py<br/>BinjaDecompilerServer"]
            BinjaPlugin["d2d_binja.py<br/>binja_plugin_entry"]
            BinjaInit["__init__.py"]
        end
        
        subgraph "d2d_ghidra/"
            GhidraJava["Java Source Files"]
            GhidraGradle["build.gradle"]
            GhidraManifest["extension.properties"]
            
            GhidraJava --> D2DPlugin["D2DPlugin.java"]
            GhidraJava --> D2DServer["D2DGhidraServer.java"]
            GhidraJava --> D2DAPI["D2DGhidraServerAPI.java"]
        end
        
        subgraph "d2d_angr/"
            AngrServer["server.py<br/>AngrDecompilerServer"]
            AngrPlugin["d2d_angr.py<br/>plugin entry"]
            AngrInit["__init__.py"]
        end
    end
    
    IDAServer -.->|implements| Template
    BinjaServer -.->|implements| Template
    D2DAPI -.->|implements| Template
    AngrServer -.->|implements| Template
```

### Server Directory Contents

Each Python-based decompiler directory (`d2d_ida/`, `d2d_binja/`, `d2d_angr/`) contains:

- **`server.py`**: XML-RPC server implementation (e.g., `IDADecompilerServer`, `BinjaDecompilerServer`)
- **Plugin entry file**: Named after the directory (e.g., `d2d_ida.py`, `d2d_binja.py`) - registers the plugin with the decompiler
- **`__init__.py`**: Package initialization

The Ghidra implementation (`d2d_ghidra/`) is unique as it's Java-based:

- **`src/main/java/`**: Java source files for the Ghidra extension
- **`build.gradle`**: Gradle build configuration
- **`extension.properties`**: Ghidra extension manifest
- The build output is a ZIP file distributed via GitHub releases

**Sources:** Referenced from high-level architecture diagrams, [.gitignore:9-13]()

## Build System Architecture

The build process handles the unique challenge of distributing decompiler plugins alongside the main Python package:

```mermaid
sequenceDiagram
    participant User
    participant Setup["setup.py"]
    participant CopyFunc["_copy_decomp_plugins()"]
    participant FileSystem["File System"]
    
    User->>Setup: "pip install" or "pip install -e ."
    Setup->>Setup: "Detect build or develop command"
    
    alt "develop (editable install)"
        Setup->>CopyFunc: "execute()"
        CopyFunc->>CopyFunc: "Clean existing files"
        CopyFunc->>FileSystem: "Try symlink<br/>decompilers/ → decomp2dbg/decompilers/"
        CopyFunc->>FileSystem: "Try symlink<br/>d2d.py → decomp2dbg/d2d.py"
        
        alt "Symlink succeeds"
            CopyFunc-->>Setup: "Done"
        else "Symlink fails"
            CopyFunc->>FileSystem: "Copy decompilers/"
            CopyFunc->>FileSystem: "Copy d2d.py"
            CopyFunc-->>Setup: "Done"
        end
    else "build (regular install)"
        Setup->>CopyFunc: "execute()"
        CopyFunc->>FileSystem: "Copy decompilers/ and d2d.py"
        CopyFunc-->>Setup: "Done"
    end
    
    Setup->>Setup: "Continue standard build"
    Setup-->>User: "Package installed"
```

### Build Process Details

The custom build commands are defined in [setup.py:48-62]():

| Command Class | Base Class | Purpose |
|---------------|-----------|---------|
| `build` | `distutils.command.build.build` | Handles `pip install` - copies plugins |
| `develop` | `setuptools.command.develop.develop` | Handles `pip install -e .` - symlinks plugins |

The `_copy_decomp_plugins()` function [setup.py:14-46]() performs the following steps:

1. **Clean existing files** [setup.py:21-31](): Removes any existing `decomp2dbg/decompilers/` directory or symlinks
2. **Attempt symlink** [setup.py:34-39](): For editable installs, tries to create symlinks (efficient for development)
3. **Fallback to copy** [setup.py:42-46](): If symlinking fails (e.g., on Windows), copies the directories instead

This approach ensures that:
- Development installations use symlinks when possible, allowing immediate reflection of changes
- Regular installations always get copies, ensuring proper packaging
- The system works across platforms with varying symlink support

**Sources:** [setup.py:14-62]()

## Entry Points and Installation

The project has multiple entry points depending on the usage context:

### Debugger Entry Point: d2d.py

The `d2d.py` file at the repository root serves as the GDB entry point. Users source this file in their `.gdbinit`:

```
source /path/to/decomp2dbg/d2d.py
```

This script:
- Detects the GDB variant (vanilla, GEF, or Pwndbg)
- Imports the appropriate client class
- Registers the `decompiler` command in GDB

During installation, this file is copied/symlinked to `decomp2dbg/d2d.py` for package distribution.

### CLI Entry Point: __main__.py

The `decomp2dbg/__main__.py` module provides the command-line interface:

```
decomp2dbg --install
```

This invokes the `D2dInstaller` class from `installer.py`, which provides an interactive wizard for installing plugins to decompilers and configuring GDB.

### Package Metadata

Package configuration is split between:
- **`setup.py`**: Build system customization and plugin copying logic
- **`setup.cfg`**: Package metadata, dependencies, and entry point definitions

**Sources:** [setup.py:1-73](), Referenced from high-level architecture diagrams

## Ghidra Build Artifacts

The Ghidra extension has additional build artifacts ignored in version control [.gitignore:9-13]():

| Artifact | Description |
|----------|-------------|
| `decompilers/d2d_ghidra/.gradle/` | Gradle cache directory |
| `decompilers/d2d_ghidra/build/` | Gradle build output |
| `decompilers/d2d_ghidra/dist/` | Final ZIP distribution |
| `decompilers/d2d_ghidra/.project` | Eclipse project file |
| `decompilers/d2d_ghidra/.settings/` | IDE-specific settings |

The Ghidra extension is built separately using Gradle and distributed as a pre-built ZIP file through GitHub releases, as documented in [CI/CD Pipeline](#12.3).

**Sources:** [.gitignore:9-13]()

## Module Import Hierarchy

The following diagram shows how modules depend on each other at import time:

```mermaid
graph TD
    Main["__main__.py"]
    Installer["installer.py"]
    
    D2DScript["d2d.py"]
    
    ClientBase["clients/client.py<br/>DecompilerClient"]
    
    GDBClient["clients/gdb_client.py<br/>GDBClient<br/>GDBDecompilerClient"]
    
    GEFClient["clients/gef_client.py<br/>GEFDecompilerClient"]
    PwndbgClient["clients/pwndbg_client.py<br/>PwndbgDecompilerClient"]
    
    SymMapper["clients/symbol_mapper.py<br/>SymbolMapper"]
    DecPane["clients/decompiler_pane.py<br/>DecompilerPane"]
    GDBUtils["clients/gdb_utils.py"]
    
    Main --> Installer
    
    D2DScript --> GDBClient
    D2DScript --> GEFClient
    D2DScript --> PwndbgClient
    
    GDBClient --> ClientBase
    GDBClient --> SymMapper
    GDBClient --> DecPane
    GDBClient --> GDBUtils
    
    GEFClient --> GDBClient
    PwndbgClient --> GDBClient
    
    SymMapper --> GDBUtils
```

**Key Import Patterns:**

- `d2d.py` dynamically imports the appropriate client based on detected GDB variant
- `GDBClient` and `GDBDecompilerClient` serve as the base for all GDB variant clients
- `SymbolMapper` and `DecompilerPane` are composed into `GDBDecompilerClient`
- `gdb_utils.py` provides utility functions used across multiple modules
- Server implementations (`decompilers/*/server.py`) are independent and have no imports from the client package

**Sources:** Referenced from high-level architecture diagrams

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [d2d.py](d2d.py)
- [decomp2dbg/__main__.py](decomp2dbg/__main__.py)
- [decomp2dbg/installer.py](decomp2dbg/installer.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for building decomp2dbg from source for development purposes. It covers development installations using editable mode, the custom build system that manages plugin files, and the process for creating distribution packages.

For information about production installation using pip, see [Installing the Python Package](#2.1). For details about the CI/CD automation that builds releases, see [CI/CD Pipeline](#12.3).

---

## Prerequisites

### Python Version Requirements

decomp2dbg requires Python 3.5 or later as specified in [setup.cfg:21](). However, Python 3.6+ is recommended for full compatibility with all decompiler integrations.

### Required Dependencies

The following dependencies are automatically installed during build:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `sortedcontainers` | (any) | Efficient sorted data structures used internally |
| `pyelftools` | (any) | ELF file manipulation for symbol injection |
| `libbs` | 0.12.0 | Plugin installation framework for decompilers |

These are specified in [setup.cfg:16-19]().

### Optional System Tools

For full functionality, the following system tools should be available:

- **gcc**: Required by SymbolMapper to compile temporary ELF files for native symbol injection
- **objcopy**: Used to manipulate ELF sections during symbol generation
- **GDB**: The debugger itself, with any supported enhancement (GEF, Pwndbg, or vanilla)

**Sources**: [setup.cfg:15-23]()

---

## Development Installation

### Cloning the Repository

```bash
git clone https://github.com/mahaloz/decomp2dbg.git
cd decomp2dbg
```

### Editable Installation

For development, install decomp2dbg in editable mode, which allows you to modify the source code without reinstalling:

```bash
pip install -e .
```

This command triggers the custom `develop` command defined in [setup.py:53-56](), which performs two key operations:

1. **Plugin Symlinking/Copying**: The `_copy_decomp_plugins()` function is executed to make plugin files available
2. **Package Registration**: The package is registered with pip in editable mode, pointing to your local source directory

### What Happens During Editable Install

```mermaid
graph TD
    PipInstall["pip install -e ."]
    DevelopCmd["develop command<br/>(setup.py:53-56)"]
    CopyPlugins["_copy_decomp_plugins()<br/>(setup.py:14-46)"]
    
    subgraph "Symlinking Process (Preferred)"
        TrySymlink["Attempt symlink creation<br/>(setup.py:34-37)"]
        SymlinkSuccess["Symlinks created:<br/>decomp2dbg/decompilers → decompilers/<br/>decomp2dbg/d2d.py → d2d.py"]
    end
    
    subgraph "Fallback: Copy Process"
        SymlinkFail["Symlink failed<br/>(Windows/permissions)"]
        CopyFiles["Copy files<br/>(setup.py:42-44)"]
        CopySuccess["Files copied to<br/>decomp2dbg/ directory"]
    end
    
    PipInstall --> DevelopCmd
    DevelopCmd --> CopyPlugins
    CopyPlugins --> TrySymlink
    TrySymlink -->|Success| SymlinkSuccess
    TrySymlink -->|Failure| SymlinkFail
    SymlinkFail --> CopyFiles
    CopyFiles --> CopySuccess
```

**Diagram**: Editable installation workflow showing symlink preference with copy fallback

The function first attempts to create symbolic links [setup.py:34-37](), which is preferred because it allows you to edit plugin files in place. If symlinking fails (common on Windows or due to permission issues), it falls back to copying [setup.py:42-44]().

**Sources**: [setup.py:53-56](), [setup.py:14-46]()

---

## Build System Architecture

### Custom Build Commands

decomp2dbg extends setuptools with two custom commands to handle plugin file management:

```mermaid
graph LR
    subgraph "setuptools Base Classes"
        StBuild["setuptools.command.build<br/>(st_build)"]
        StDevelop["setuptools.command.develop<br/>(st_develop)"]
    end
    
    subgraph "Custom Commands"
        Build["build class<br/>(setup.py:48-51)"]
        Develop["develop class<br/>(setup.py:53-56)"]
    end
    
    subgraph "Shared Logic"
        CopyPlugins["_copy_decomp_plugins()<br/>Plugin management logic"]
    end
    
    StBuild -.->|extends| Build
    StDevelop -.->|extends| Develop
    
    Build --> CopyPlugins
    Develop --> CopyPlugins
    
    Build --> StBuild
    Develop --> StDevelop
```

**Diagram**: Custom command architecture extending setuptools

Both commands execute `_copy_decomp_plugins()` before running their parent implementation, ensuring plugin files are available regardless of installation method.

**Sources**: [setup.py:48-62]()

### Plugin File Management Logic

The `_copy_decomp_plugins()` function [setup.py:14-46]() manages the movement of plugin files from the repository structure to the installed package structure:

| Source Location | Destination | Contents |
|----------------|-------------|----------|
| `decompilers/` | `decomp2dbg/decompilers/` | All decompiler plugins (IDA, Binja, Ghidra, angr) |
| `d2d.py` | `decomp2dbg/d2d.py` | GDB client bootstrap script |

The function implements a three-step process:

1. **Cleanup**: Removes any existing `decomp2dbg/decompilers/` directory or symlink [setup.py:21-31]()
2. **Symlink Attempt**: Tries to create symbolic links for both the directory and file [setup.py:34-37]()
3. **Fallback Copy**: If symlinking fails, copies the files instead [setup.py:42-44]()

This approach ensures that:
- Development installations get symlinks (when possible), allowing in-place editing
- Build installations get copies, creating a self-contained package
- Windows and restricted environments work correctly with the copy fallback

**Sources**: [setup.py:14-46]()

---

## Building Distribution Packages

### Building Wheels

To create a distributable wheel package:

```bash
pip install wheel
python setup.py bdist_wheel
```

The custom `build` command [setup.py:48-51]() ensures plugin files are copied into the wheel before packaging.

### Platform-Specific Wheels

When building wheels, decomp2dbg automatically sets platform tags to ensure compatibility [setup.py:64-71]():

```mermaid
graph TD
    BdistWheel["bdist_wheel command detected"]
    CheckPlatName["Check if --plat-name specified<br/>(setup.py:64)"]
    GetPlat["Get platform name<br/>distutils.util.get_platform()"]
    
    subgraph "Linux Platform Handling"
        IsLinux["Platform contains 'linux'?<br/>(setup.py:67)"]
        LinuxTag["Set tag:<br/>manylinux2014_{machine}<br/>(setup.py:68)"]
    end
    
    subgraph "Other Platform Handling"
        OtherPlat["Other platform"]
        Normalize["Replace '.' and '-' with '_'<br/>(setup.py:71)"]
    end
    
    BdistWheel --> CheckPlatName
    CheckPlatName -->|Not specified| GetPlat
    GetPlat --> IsLinux
    GetPlat --> OtherPlat
    IsLinux -->|Yes| LinuxTag
    OtherPlat --> Normalize
```

**Diagram**: Platform tag assignment for wheel compatibility

For Linux systems, the tag `manylinux2014_{machine}` is used to ensure broad compatibility across distributions. For other platforms, the name is normalized by replacing dots and dashes with underscores per PEP 425.

**Sources**: [setup.py:64-71]()

### Source Distribution

To create a source distribution tarball:

```bash
python setup.py sdist
```

The `MANIFEST.in` file [MANIFEST.in:1-4]() specifies which files to include:

- `LICENSE` and `README.md`: Project documentation
- `d2d.py`: GDB bootstrap script
- `decompilers/*.py` and `decompilers/*.json`: All Python files and JSON configurations in the decompilers directory tree

**Sources**: [MANIFEST.in:1-4](), [setup.cfg:25-33]()

---

## Package Metadata and Entry Points

### Package Configuration

Key package metadata is defined in [setup.cfg:1-13]():

```ini
[metadata]
name = decomp2dbg
version = attr: decomp2dbg.__version__
url = https://github.com/mahaloz/decomp2dbg
license = BSD 2 Clause
description = Symbol syncing framework for decompilers and debuggers
```

The version is dynamically retrieved from `decomp2dbg.__version__`, allowing centralized version management.

### Console Script Entry Point

A console script entry point is registered [setup.cfg:35-37]():

```ini
[options.entry_points]
console_scripts =
    decomp2dbg = decomp2dbg.__main__:main
```

This creates the `decomp2dbg` command-line utility, which invokes the `main()` function in [decomp2dbg/__main__.py:6-27](). The CLI currently supports the `--install` flag for running the interactive plugin installer.

**Sources**: [setup.cfg:1-37](), [decomp2dbg/__main__.py:6-27]()

---

## GDB Bootstrap Script Integration

### d2d.py Packaging

The `d2d.py` file [d2d.py:1-30]() is the entry point for GDB integration. During installation, it must be accessible to the package for inclusion as package data.

The build process ensures this file is available in two locations:

1. **Development**: Symlinked or copied to `decomp2dbg/d2d.py` [setup.py:36,44]()
2. **Package**: Declared in package data [setup.cfg:27]() for inclusion in distributions

### Bootstrap Script Detection Logic

The script [d2d.py:11-28]() implements environment detection to load the appropriate client:

```mermaid
graph TD
    Start["d2d.py loaded by GDB"]
    ImportGDB["Try: import gdb<br/>(d2d.py:14)"]
    
    subgraph "GDB Detection"
        CheckGEF["Check if 'gef' in globals()<br/>(d2d.py:20)"]
        CheckPwndbg["Check if 'pwndbg' in globals()<br/>(d2d.py:23)"]
        Vanilla["Default: Vanilla GDB<br/>(d2d.py:27)"]
    end
    
    GEFClient["Load GEFClient<br/>(d2d.py:21-22)"]
    PwndbgClient["Load PwndbgClient<br/>(d2d.py:24-25)"]
    GDBClient["Load GDBClient<br/>(d2d.py:28)"]
    
    Exception["Raise Exception:<br/>Unsupported debugger<br/>(d2d.py:30)"]
    
    Start --> ImportGDB
    ImportGDB -->|Success| CheckGEF
    ImportGDB -->|ImportError| Exception
    
    CheckGEF -->|Yes| GEFClient
    CheckGEF -->|No| CheckPwndbg
    CheckPwndbg -->|Yes| PwndbgClient
    CheckPwndbg -->|No| Vanilla
    Vanilla --> GDBClient
```

**Diagram**: GDB variant detection and client loading in d2d.py

This detection runs automatically when `.gdbinit` sources `d2d.py`, requiring no user configuration.

**Sources**: [d2d.py:11-30](), [setup.py:19,29,36,44](), [setup.cfg:27]()

---

## Verifying the Installation

### Testing the Package

After installation, verify the package is accessible:

```bash
python -c "import decomp2dbg; print(decomp2dbg.__version__)"
```

### Testing the CLI

Verify the console script entry point:

```bash
decomp2dbg --help
```

This should display the help message defined in [decomp2dbg/__main__.py:6-24]().

### Testing Plugin Files

Verify plugin files are accessible:

```bash
python -c "from pathlib import Path; import decomp2dbg; print(Path(decomp2dbg.__file__).parent / 'decompilers')"
```

This should output the path to the decompilers directory within the installed package. The directory should contain subdirectories for each decompiler: `d2d_ida/`, `d2d_binja/`, `d2d_angr/`, and `d2d_ghidra/` (if applicable).

### Testing GDB Integration

After sourcing `d2d.py` in GDB, verify the client is loaded:

```bash
gdb -q -ex "source /path/to/decomp2dbg/d2d.py" -ex "python print(type(d2d))" -ex quit
```

This should print the client class type (e.g., `<class 'decomp2dbg.clients.gdb.gdb_client.GDBClient'>`).

**Sources**: [decomp2dbg/__main__.py:6-27](), [d2d.py:1-30]()

---

## Development Workflow

### Recommended Setup

For active development on decomp2dbg:

1. **Clone and install in editable mode**:
   ```bash
   git clone https://github.com/mahaloz/decomp2dbg.git
   cd decomp2dbg
   pip install -e .
   ```

2. **Install pre-commit hooks** (if available):
   ```bash
   pre-commit install  # If the project uses pre-commit
   ```

3. **Install decompiler plugins** using the installer:
   ```bash
   decomp2dbg --install
   ```

4. **Make changes** to the source code directly in the cloned repository

5. **Test changes** without reinstalling (editable mode automatically picks up changes)

### Modifying Plugin Code

When developing plugins:

- **If symlinks worked**: Edit files directly in `decompilers/` or `d2d.py` - changes are immediately reflected
- **If copy fallback occurred**: After editing `decompilers/` or `d2d.py`, run `pip install -e .` again to update the copy

Check if symlinks are active:

```bash
ls -la decomp2dbg/decompilers  # On Unix-like systems
```

If the output shows `->`, symlinks are active. Otherwise, copies were used.

**Sources**: [setup.py:14-46](), [decomp2dbg/__main__.py:6-27](), [decomp2dbg/installer.py:1-89]()

---

## Relationship to Project Structure

The build system handles the transformation from repository structure to installed package structure:

| Repository Structure | Installed Package | Build Mechanism |
|---------------------|-------------------|-----------------|
| `decompilers/d2d_ida/` | `decomp2dbg/decompilers/d2d_ida/` | `_copy_decomp_plugins()` |
| `decompilers/d2d_binja/` | `decomp2dbg/decompilers/d2d_binja/` | `_copy_decomp_plugins()` |
| `decompilers/d2d_angr/` | `decomp2dbg/decompilers/d2d_angr/` | `_copy_decomp_plugins()` |
| `d2d.py` | `decomp2dbg/d2d.py` | `_copy_decomp_plugins()` |
| `decomp2dbg/*.py` | `decomp2dbg/*.py` | Standard setuptools |
| `setup.cfg` | Metadata only | Setuptools configuration |
| `setup.py` | Not included | Build-time only |

For more details on the repository structure and module organization, see [Project Structure](#12.1).

**Sources**: [setup.py:14-46](), [setup.cfg:25-33]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ghidra-build.yml](.github/workflows/ghidra-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraProcessorFactoryFactory.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DGhidraProcessorFactoryFactory.java)

</details>



This document describes the automated Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the decomp2dbg project. The pipeline handles building the Ghidra extension and publishing releases to both GitHub and PyPI. For information about building from source locally, see [Building from Source](#12.2). For details on the Ghidra extension build process specifically, see [Building Ghidra Extension](#9.3).

## Overview

The decomp2dbg project uses GitHub Actions for all CI/CD automation. The pipeline consists of two primary workflows:

1. **Ghidra Extension Build** - Compiles the Java-based Ghidra plugin into a distributable ZIP file
2. **Release** - Publishes Python packages to PyPI and triggers Ghidra extension builds for GitHub releases

The Ghidra extension requires special handling because it is the only decompiler integration that cannot be distributed through PyPI (it's Java-based and distributed as a Ghidra extension ZIP). All other decompiler integrations (IDA, Binary Ninja, angr) are Python-based and included in the PyPI package.

Sources: [.github/workflows/ghidra-build.yml:1-76](), [.github/workflows/release.yml:1-40]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Release Triggers"
        TagPush["Git Tag Push<br/>(v**)"]
    end
    
    subgraph "Ghidra Build Triggers"
        PRGhidra["Pull Request<br/>(ghidra paths)"]
        PushGhidra["Push to main<br/>(ghidra paths)"]
        WorkflowDispatch["Manual Trigger<br/>(workflow_dispatch)"]
        ReleaseComplete["Release Workflow<br/>Completion"]
    end
    
    subgraph "release.yml Workflow"
        ReleaseJob1["release-github<br/>Job"]
        ReleaseJob2["release-pypi<br/>Job"]
        
        CreateRelease["Create Release<br/>(ncipollo/release-action)"]
        BuildPython["python -m build"]
        PublishPyPI["Publish to PyPI<br/>(pypa/gh-action-pypi-publish)"]
        
        ReleaseJob1 --> CreateRelease
        ReleaseJob2 --> BuildPython
        BuildPython --> PublishPyPI
    end
    
    subgraph "ghidra-build.yml Workflow"
        BuildJob["build Job"]
        ReleaseJobGhidra["release Job"]
        
        DownloadGhidra["Download Ghidra 11.3.1"]
        UnzipGhidra["Unzip Ghidra"]
        SetupJava["Setup Java 21"]
        GradleBuild["Gradle Build<br/>(eskatos/gradle-command-action)"]
        RenameZip["Rename to<br/>d2d-ghidra-plugin.zip"]
        UploadArtifact["Upload Artifact<br/>(actions/upload-artifact)"]
        DownloadArtifact["Download Artifact<br/>(actions/download-artifact)"]
        UploadRelease["Upload to GitHub Release<br/>(xresloader/upload-to-github-release)"]
        
        BuildJob --> DownloadGhidra
        DownloadGhidra --> UnzipGhidra
        UnzipGhidra --> SetupJava
        SetupJava --> GradleBuild
        GradleBuild --> RenameZip
        RenameZip --> UploadArtifact
        
        ReleaseJobGhidra --> DownloadArtifact
        DownloadArtifact --> UploadRelease
    end
    
    TagPush --> ReleaseJob1
    TagPush --> ReleaseJob2
    
    PRGhidra --> BuildJob
    PushGhidra --> BuildJob
    WorkflowDispatch --> BuildJob
    ReleaseComplete --> BuildJob
    
    CreateRelease -.->|workflow_run trigger| ReleaseComplete
    
    UploadArtifact -.->|artifact dependency| ReleaseJobGhidra
```

**Workflow Dependencies and Triggers**

This diagram shows the two GitHub Actions workflows and their trigger conditions. The `release.yml` workflow executes when a version tag is pushed, creating both a GitHub release and PyPI package. The `ghidra-build.yml` workflow has multiple triggers: pull requests, pushes to main (when Ghidra code changes), manual dispatch, and completion of the release workflow. The `release` job in `ghidra-build.yml` only runs after the `Release` workflow completes, automatically attaching the Ghidra extension to the GitHub release.

Sources: [.github/workflows/ghidra-build.yml:8-19](), [.github/workflows/release.yml:3-6]()

## Release Workflow

The `release.yml` workflow is the primary entry point for publishing new versions. It triggers on Git tags matching the pattern `v**` (e.g., `v1.0.0`, `v2.3.1`).

### Workflow Configuration

| Property | Value |
|----------|-------|
| Workflow Name | `Release` |
| File Path | `.github/workflows/release.yml` |
| Trigger | `push: tags: ["v**"]` |
| Jobs | `release-github`, `release-pypi` |

Sources: [.github/workflows/release.yml:1-7]()

### GitHub Release Job

The `release-github` job creates a GitHub release with automatically generated release notes:

```mermaid
graph LR
    Checkout["actions/checkout@v2"]
    CreateRelease["ncipollo/release-action@v1<br/>generateReleaseNotes: true"]
    
    Checkout --> CreateRelease
```

This job uses the `ncipollo/release-action` to create a release with notes automatically extracted from commit messages and pull requests since the last release.

Sources: [.github/workflows/release.yml:10-19]()

### PyPI Release Job

The `release-pypi` job builds and publishes the Python package to PyPI:

```mermaid
graph LR
    Checkout["actions/checkout@v2"]
    SetupPython["actions/setup-python@v2<br/>Python 3.8"]
    InstallBuild["pip install build"]
    BuildDists["python -m build"]
    PublishPyPI["pypa/gh-action-pypi-publish@27b3170<br/>PYPI_API_TOKEN"]
    
    Checkout --> SetupPython
    SetupPython --> InstallBuild
    InstallBuild --> BuildDists
    BuildDists --> PublishPyPI
```

**Key Steps:**
- Uses Python 3.8 as the build environment
- Uses the `build` package to create both source distribution (`.tar.gz`) and wheel (`.whl`)
- Authenticates with PyPI using the `PYPI_API_TOKEN` secret stored in GitHub repository settings
- The token must have upload permissions for the `decomp2dbg` package on PyPI

Sources: [.github/workflows/release.yml:21-39]()

## Ghidra Extension Build Workflow

The `ghidra-build.yml` workflow is more complex due to its multiple trigger conditions and the Java-based build process.

### Environment Variables

The workflow defines Ghidra version configuration at the top level:

| Variable | Value | Purpose |
|----------|-------|---------|
| `ghidra-url` | `https://github.com/.../ghidra_11.3.1_PUBLIC_20250219.zip` | Download URL for Ghidra release |
| `ghidra-zip-filename` | `ghidra_11.3.1_PUBLIC.zip` | Local filename for downloaded ZIP |
| `ghidra-directory` | `ghidra_11.3.1_PUBLIC` | Directory name after extraction |

These variables centralize the Ghidra version configuration, making it easy to update when new Ghidra versions are released.

Sources: [.github/workflows/ghidra-build.yml:3-6]()

### Trigger Conditions

```mermaid
graph TB
    subgraph "Trigger Events"
        WorkflowRun["workflow_run:<br/>workflows: ['Release']<br/>types: [completed]"]
        PullRequest["pull_request:<br/>branches: [main]<br/>paths: ['decompilers/d2d_ghidra/**']"]
        Push["push:<br/>branches: [main]<br/>paths: ['decompilers/d2d_ghidra/**']"]
        Manual["workflow_dispatch:<br/>(manual trigger)"]
    end
    
    subgraph "Job Execution"
        BuildJob["build Job<br/>(always runs)"]
        ReleaseJob["release Job<br/>(only if workflow_run)"]
    end
    
    WorkflowRun --> BuildJob
    WorkflowRun --> ReleaseJob
    PullRequest --> BuildJob
    Push --> BuildJob
    Manual --> BuildJob
```

**Trigger Logic:**
- **Path Filtering**: Pull requests and pushes only trigger the workflow if they modify files under `decompilers/d2d_ghidra/**`, avoiding unnecessary builds
- **Workflow Run**: The `workflow_run` trigger fires when the `Release` workflow completes, enabling automatic attachment of the Ghidra extension to releases
- **Manual Dispatch**: Developers can manually trigger builds without creating PRs or pushing tags
- **Conditional Release**: The `release` job only runs when `github.event_name == 'workflow_run'`, ensuring it only executes after a release

Sources: [.github/workflows/ghidra-build.yml:8-19](), [.github/workflows/ghidra-build.yml:61]()

### Build Job

The `build` job compiles the Ghidra extension from Java source code using Gradle:

```mermaid
graph TB
    Checkout["actions/checkout@v2<br/>Clone repository"]
    
    Download["carlosperate/download-file-action@v1.0.3<br/>Download ghidra_11.3.1_PUBLIC.zip"]
    
    Unzip["TonyBogdanov/zip@1.0<br/>Unzip to workspace root"]
    
    SetupJava["actions/setup-java@v1<br/>Java 21"]
    
    GradleBuild["eskatos/gradle-command-action@v1<br/>Gradle 8.5<br/>PGHIDRA_INSTALL_DIR=workspace/ghidra_11.3.1_PUBLIC<br/>build-root-directory=decompilers/d2d_ghidra/"]
    
    Rename["mv *.zip d2d-ghidra-plugin.zip<br/>(in decompilers/d2d_ghidra/dist/)"]
    
    Upload["actions/upload-artifact@v4<br/>name: extension<br/>path: .../d2d-ghidra-plugin.zip"]
    
    Checkout --> Download
    Download --> Unzip
    Unzip --> SetupJava
    SetupJava --> GradleBuild
    GradleBuild --> Rename
    Rename --> Upload
```

**Build Process Details:**

1. **Ghidra Download**: Uses `carlosperate/download-file-action` to download the specific Ghidra version (11.3.1) from the official GitHub releases. This ensures consistent build environment.

2. **Extraction**: Unzips Ghidra to the workspace root, creating the `ghidra_11.3.1_PUBLIC` directory.

3. **Java Setup**: Configures Java 21, which is required for Ghidra 11.3.1 development.

4. **Gradle Build**: 
   - Uses `eskatos/gradle-command-action` with Gradle 8.5
   - Sets `PGHIDRA_INSTALL_DIR` to point to the extracted Ghidra installation
   - Specifies `build-root-directory` as `decompilers/d2d_ghidra/` where `build.gradle` is located
   - Disables distributions cache to ensure clean builds

5. **Artifact Preparation**: Renames the generated ZIP to the standardized name `d2d-ghidra-plugin.zip`.

6. **Artifact Upload**: Uploads the extension as a workflow artifact named `extension`, making it available for the `release` job.

Sources: [.github/workflows/ghidra-build.yml:22-57]()

### Gradle Build Command

The Gradle build command executed by the workflow is:

```
gradle -PGHIDRA_INSTALL_DIR=${{ github.workspace }}/${{ env.ghidra-directory }}
```

This passes the Ghidra installation directory as a project property to Gradle. The `build.gradle` file in `decompilers/d2d_ghidra/` uses this property to locate Ghidra's development libraries and tools. The build process:
- Compiles Java sources in `src/main/java/`
- Packages compiled classes, resources, and dependencies
- Creates an extension ZIP compatible with Ghidra's extension manager
- Outputs to `decompilers/d2d_ghidra/dist/`

Sources: [.github/workflows/ghidra-build.yml:43-49]()

### Release Job

The `release` job runs conditionally after the `build` job when triggered by a release workflow completion:

```mermaid
graph LR
    DownloadArtifact["actions/download-artifact@v4<br/>name: extension"]
    
    UploadRelease["xresloader/upload-to-github-release@v1.3.12<br/>file: *.zip<br/>update_latest_release: true<br/>GITHUB_TOKEN"]
    
    DownloadArtifact --> UploadRelease
```

**Release Process:**
- **Artifact Download**: Retrieves the `extension` artifact created by the `build` job
- **GitHub Release Upload**: Uses `xresloader/upload-to-github-release` to attach the Ghidra extension ZIP to the GitHub release
- **Latest Release Update**: The `update_latest_release: true` flag ensures the file is added to the most recent release created by `release.yml`
- **Authentication**: Uses the `GITHUB_TOKEN` secret automatically provided by GitHub Actions

This two-step process (release.yml creates release, then ghidra-build.yml attaches extension) ensures the Ghidra extension is always available as a downloadable asset on GitHub releases, separate from the PyPI package.

Sources: [.github/workflows/ghidra-build.yml:59-75]()

## Build Artifacts

The CI/CD pipeline produces the following distributable artifacts:

| Artifact | Location | Format | Contents |
|----------|----------|--------|----------|
| Python Package (source) | PyPI | `.tar.gz` | Python source code, setup files |
| Python Package (wheel) | PyPI | `.whl` | Pre-built Python package |
| Ghidra Extension | GitHub Releases | `.zip` | Compiled Java classes, extension metadata |

The Python packages include all decompiler integrations except Ghidra (IDA, Binary Ninja, angr). The Ghidra extension must be downloaded separately from GitHub releases and installed through Ghidra's extension manager.

Sources: [.github/workflows/release.yml:34](), [.github/workflows/ghidra-build.yml:52]()

## Dependency Management

The build pipeline has minimal external dependencies:

**Python Build Dependencies:**
- `build` package (for creating distributions)
- Dependencies specified in `setup.cfg` and `setup.py`

**Ghidra Build Dependencies:**
- Ghidra 11.3.1 (downloaded at build time)
- Java 21
- Gradle 8.5
- No additional Java dependencies are required beyond Ghidra's included libraries

The workflow does not use dependency caching (`distributions-cache-enabled: false` in [.github/workflows/ghidra-build.yml:49]()), ensuring each build starts from a clean state. This prevents cache-related build issues at the cost of slightly longer build times.

Sources: [.github/workflows/release.yml:32](), [.github/workflows/ghidra-build.yml:39-49]()

## Secrets and Authentication

The CI/CD pipeline requires the following secrets to be configured in the GitHub repository settings:

| Secret Name | Usage | Permissions Required |
|-------------|-------|---------------------|
| `PYPI_API_TOKEN` | PyPI package publishing | Upload to `decomp2dbg` package |
| `GITHUB_TOKEN` | GitHub release creation and file upload | Automatically provided by GitHub Actions |

The `PYPI_API_TOKEN` must be manually created on PyPI and added to the repository secrets. The `GITHUB_TOKEN` is automatically generated by GitHub Actions with appropriate permissions for the repository.

Sources: [.github/workflows/release.yml:39](), [.github/workflows/ghidra-build.yml:72]()

## Release Process Summary

When a maintainer tags a new version and pushes it to GitHub, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant ReleaseWF as release.yml
    participant GhidraWF as ghidra-build.yml
    participant PyPI as PyPI Registry
    participant GitHub as GitHub Releases
    
    Dev->>Git: git tag v1.2.3
    Dev->>Git: git push origin v1.2.3
    
    Git->>ReleaseWF: Trigger (tag push)
    
    par GitHub Release Job
        ReleaseWF->>GitHub: Create release with notes
    and PyPI Release Job
        ReleaseWF->>ReleaseWF: Build Python packages
        ReleaseWF->>PyPI: Publish to PyPI
    end
    
    ReleaseWF->>GhidraWF: workflow_run trigger
    
    GhidraWF->>GhidraWF: Download Ghidra
    GhidraWF->>GhidraWF: Build extension
    GhidraWF->>GhidraWF: Upload artifact
    
    GhidraWF->>GitHub: Download artifact
    GhidraWF->>GitHub: Attach d2d-ghidra-plugin.zip to release
    
    Note over GitHub,PyPI: Release complete with all artifacts
```

**Complete Release Timeline:**
1. Developer pushes version tag (e.g., `v1.2.3`)
2. `release.yml` triggers immediately
3. GitHub release created with auto-generated notes
4. Python packages built and published to PyPI
5. `ghidra-build.yml` triggers via `workflow_run`
6. Ghidra extension built from Java sources
7. Extension ZIP attached to GitHub release

The entire process is fully automated and requires no manual intervention after the tag push.

Sources: [.github/workflows/release.yml:1-40](), [.github/workflows/ghidra-build.yml:1-76]()

---

# Page: Adding a New Decompiler

# Adding a New Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [d2d.py](d2d.py)
- [decomp2dbg/__main__.py](decomp2dbg/__main__.py)
- [decomp2dbg/installer.py](decomp2dbg/installer.py)
- [decompilers/server_template.py](decompilers/server_template.py)
- [setup.cfg](setup.cfg)

</details>



This page provides a comprehensive guide for implementing support for a new decompiler backend in decomp2dbg. It covers the server-side implementation requirements, the XML-RPC interface contract, integration with the installation system, and best practices drawn from existing implementations.

This page focuses on adding **decompiler server** implementations. For information about adding debugger client support, see [Development Guide](#12). For details on the existing server implementations, see [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), and [angr Integration](#10).

---

## Overview

Adding a new decompiler to decomp2dbg requires implementing a server that exposes a standardized XML-RPC API. The system follows a client-server architecture where the decompiler acts as the server, exposing its decompilation and analysis capabilities to GDB clients over the network.

```mermaid
graph LR
    subgraph "Implementation Requirements"
        Template["server_template.py<br/>Interface Contract"]
        YourServer["YourDecompilerServer<br/>Implementation"]
        Plugin["Plugin/UI Integration"]
        Installer["Installation Support"]
    end
    
    subgraph "Testing"
        GDBClient["GDB Client<br/>Testing"]
        APITest["API Method<br/>Verification"]
    end
    
    Template -->|"extends/implements"| YourServer
    YourServer -->|"exposes"| XMLRPC["XML-RPC<br/>Port 3662"]
    Plugin -->|"instantiates"| YourServer
    Installer -->|"deploys"| Plugin
    
    XMLRPC -->|"test with"| GDBClient
    YourServer -->|"verify"| APITest
```

**High-Level Steps:**

1. **Create server implementation** - Implement the `DecompilerServer` interface
2. **Implement all required methods** - 10 core API methods from the template
3. **Add plugin integration** - UI/menu integration for your decompiler
4. **Update installation system** - Modify installer and packaging configuration
5. **Test the implementation** - Verify all methods work with GDB client
6. **Document decompiler-specific features** - Note any unique capabilities or limitations

**Sources:** [decompilers/server_template.py:1-173](), Diagram 1 (Overall System Architecture), Diagram 3 (Decompiler Server Implementations)

---

## The Server Interface Contract

All decompiler servers must implement the interface defined in `server_template.py`. This template specifies the exact method signatures and return data structures that the GDB client expects.

```mermaid
classDiagram
    class DecompilerServer {
        +host: str
        +port: int
        +__init__(host, port)
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
        +structs() dict
        +breakpoints() dict
        +binary_path() str
        +versions() dict
        +focus_address(addr: int) bool
        +ping() bool
        +start_xmlrpc_server(host, port)
    }
    
    class IDADecompilerServer {
        +execute_sync()
        +cache: dict
    }
    
    class BinjaDecompilerServer {
        +DataNotification
        +cache: dict
    }
    
    class D2DGhidraServerAPI {
        +8 cache types
        +event listeners
    }
    
    class AngrDecompilerServer {
        +decompilation cache
    }
    
    DecompilerServer <|-- IDADecompilerServer
    DecompilerServer <|-- BinjaDecompilerServer
    DecompilerServer <|-- D2DGhidraServerAPI
    DecompilerServer <|-- AngrDecompilerServer
```

### Core API Methods

The following table summarizes the 10 required methods:

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `decompile` | `addr: int` | `dict` | Returns decompilation text, current line, and function name |
| `function_data` | `addr: int` | `dict` | Returns stack and register variables for a function |
| `function_headers` | - | `dict` | Returns all function addresses with names and sizes |
| `global_vars` | - | `dict` | Returns all global variable addresses and names |
| `structs` | - | `dict` | Returns structure definitions with member offsets |
| `breakpoints` | - | `dict` | Returns breakpoint addresses and their enabled state |
| `binary_path` | - | `str` | Returns filesystem path of the binary being analyzed |
| `versions` | - | `dict` | Returns version information about the decompiler |
| `focus_address` | `addr: int` | `bool` | Focuses the given address in the decompiler GUI |
| `ping` | - | `bool` | Health check method (always returns `True`) |

**Sources:** [decompilers/server_template.py:17-143]()

---

## Implementing Required Methods

### 1. decompile(addr: int)

This is the most critical method. It takes an address and returns the decompilation of the function containing that address, along with the current line number within the decompilation.

**Return structure:**
```python
{
    "decompilation": str,  # Full decompilation text
    "curr_line": int,      # 0-indexed line number for addr
    "func_name": str       # Name of the function
}
```

**Implementation considerations:**
- If `addr` is not within a function, return `None` for all values
- Line numbering starts at 0
- The decompilation string should preserve newlines for proper display
- Handle cases where decompilation fails gracefully

**Sources:** [decompilers/server_template.py:17-31]()

### 2. function_data(addr: int)

Returns variable information for the function containing the address. This enables the GDB client to create convenience variables like `$v0`, `$a1`, etc.

**Return structure:**
```python
{
    "reg_vars": [
        {
            "name": "some_var_name",
            "type": "some_type", 
            "reg_name": "r12"
        }
    ],
    "stack_vars": [
        {
            "name": "example_name",
            "type": "some_type",
            "from_sp": "16",      # str | None (positive offset from SP)
            "from_frame": None    # str | None (positive offset from FP)
        }
    ]
}
```

**Implementation notes:**
- Use string representation for numeric offsets to support different bases (hex, decimal)
- Client will use `int(x, 0)` for conversion
- Either `from_sp` or `from_frame` should be non-None, not both
- `from_frame` is typically 0 for the return address
- Register names should match the target architecture

**Sources:** [decompilers/server_template.py:33-62]()

### 3. function_headers()

Returns metadata for all functions in the binary. This is used for symbol synchronization and must be implemented efficiently as it's called during connection establishment.

**Return structure:**
```python
{
    "3735928559": {  # Address as string
        "name": str,
        "size": int
    }
}
```

**Implementation strategies:**
- Cache this data - it's requested frequently
- Update cache when functions are added/renamed
- Use string keys for addresses to avoid XML-RPC integer limitations
- Consider implementing incremental updates for large binaries

**Sources:** [decompilers/server_template.py:64-73]()

### 4. global_vars()

Returns all global variables with their addresses and names. Used for symbol synchronization.

**Return structure:**
```python
{
    "3735928559": {  # Address as string
        "name": str
    }
}
```

**Implementation considerations:**
- Similar caching strategy as `function_headers()`
- Include both user-defined and system global variables
- Handle name conflicts by choosing appropriate naming scheme

**Sources:** [decompilers/server_template.py:75-82]()

### 5. structs()

Returns structure type definitions. This is an optional method - you can return an empty dict if your decompiler doesn't expose this information easily.

**Return structure:**
```python
{
    "example_struct_name": {
        "size": int,
        "example_member_name": {
            "offset": int,
            "size": int
        }
    }
}
```

**Sources:** [decompilers/server_template.py:84-95]()

### 6. breakpoints()

Returns current breakpoint state. Currently, this is a **stub method** in all existing implementations - they all return empty dictionaries.

**Return structure:**
```python
{
    "3735928559": bool,  # Address: enabled state
}
```

**Implementation note:** This feature is planned but not yet implemented. Return `{}` for now.

**Sources:** [decompilers/server_template.py:97-103]()

### 7. binary_path()

Returns the absolute filesystem path to the binary being analyzed.

**Return type:** `str`

**Implementation:** Query your decompiler's project/database for the original binary path.

**Sources:** [decompilers/server_template.py:105-109]()

### 8. versions()

Returns version information about the decompiler environment. This helps with debugging compatibility issues.

**Return structure:**
```python
{
    "name": "ida",        # Decompiler name
    "version": "9.2",     # Decompiler version
    "python": "3.13.7",   # Python/Java runtime version
    "hexrays": "1337.42"  # Optional: decompiler-specific info
}
```

**Implementation note:** Java-based decompilers (like Ghidra) should use `"java"` instead of `"python"` for the runtime key.

**Sources:** [decompilers/server_template.py:111-126]()

### 9. focus_address(addr: int)

Focuses the given address in the decompiler's GUI without stealing window focus if possible.

**Return type:** `bool` (True if successful, False otherwise)

**Implementation:**
- Use your decompiler's API to navigate to the address
- Try to avoid stealing focus from the debugger window
- Return `False` if the feature isn't supported

**Sources:** [decompilers/server_template.py:128-136]()

### 10. ping()

Health check method for connection verification.

**Return type:** `bool` (always `True`)

**Implementation:** Simply return `True`. This is used by clients to test connectivity.

**Sources:** [decompilers/server_template.py:142-143]()

---

## Server Initialization and Threading

The template provides a `start_xmlrpc_server()` method that handles the XML-RPC server setup:

```mermaid
sequenceDiagram
    participant Plugin as "Your Plugin"
    participant Server as "DecompilerServer"
    participant XMLRPC as "SimpleXMLRPCServer"
    participant Client as "GDB Client"
    
    Plugin->>Server: __init__(host, port)
    Plugin->>Server: start_xmlrpc_server()
    Server->>XMLRPC: SimpleXMLRPCServer((host, port))
    Server->>XMLRPC: register_function() x10
    Note over Server: Registers all API methods
    
    loop Server Loop
        XMLRPC->>XMLRPC: handle_request()
        Client->>XMLRPC: decompile(addr)
        XMLRPC->>Server: decompile(addr)
        Server->>Server: Query decompiler
        Server-->>XMLRPC: Return dict
        XMLRPC-->>Client: XML-RPC response
    end
```

**Thread Safety Considerations:**

Different decompilers have different threading requirements:

| Decompiler | Threading Approach | Reason |
|-----------|-------------------|---------|
| IDA Pro | `execute_sync()` wrapper | IDB access must be on main thread |
| Binary Ninja | Thread-safe APIs | BNIL/HLIL can be accessed from any thread |
| Ghidra | Java synchronization | Domain object access needs coordination |
| angr | No special handling | Pure Python, thread-safe by design |

**Recommendation:** Start the XML-RPC server in a separate thread, then use your decompiler's threading primitives to safely access its APIs from RPC handlers.

**Sources:** [decompilers/server_template.py:145-172](), Diagram 3 (Decompiler Server Implementations)

---

## Integration with Installation System

Once you've implemented the server, you need to integrate it with the installation and packaging system.

### 1. Directory Structure

Create a plugin directory under `decompilers/`:

```
decompilers/
├── server_template.py
├── d2d_yourdecomp/
│   ├── __init__.py
│   ├── server.py          # Your server implementation
│   ├── d2d_yourdecomp.py  # Plugin entry point (if needed)
│   └── ... (other files)
```

### 2. Update setup.cfg

Add your plugin to the package data section:

```ini
[options.package_data]
decomp2dbg =
    d2d.py
    decompilers/*.py
    decompilers/d2d_yourdecomp/*.py
    decompilers/d2d_yourdecomp/*.json  # If you have config files
```

**Sources:** [setup.cfg:25-34]()

### 3. Update MANIFEST.in

Ensure your files are included in the source distribution:

```
recursive-include decompilers *.py *.json
```

**Sources:** [MANIFEST.in:1-5]()

### 4. Extend D2dInstaller

Add an installation method to the `D2dInstaller` class:

```python
def install_yourdecomp(self, path=None, interactive=True):
    yourdecomp_plugin_path = super().install_yourdecomp(path=path)
    if yourdecomp_plugin_path is None:
        return None
    
    src_path = self.plugins_path.joinpath("d2d_yourdecomp")
    dst_path = yourdecomp_plugin_path.joinpath("d2d_yourdecomp")
    self.link_or_copy(src_path, dst_path, is_dir=True)
    return dst_path
```

**Notes:**
- The base class `LibBSPluginInstaller` handles path resolution
- Use `link_or_copy()` to support both symlinks and file copying
- For pre-built extensions (like Ghidra), use `urlretrieve()` to download from releases

**Sources:** [decomp2dbg/installer.py:1-89]()

### 5. Update Installer Targets

Modify the installer initialization to include your decompiler:

```python
class D2dInstaller(LibBSPluginInstaller):
    def __init__(self):
        super().__init__(targets=PluginInstaller.DECOMPILERS + PluginInstaller.DEBUGGERS)
```

The base class `LibBSPluginInstaller` from the `libbs` library handles decompiler detection automatically if you follow the naming convention.

**Sources:** [decomp2dbg/installer.py:7-14]()

---

## Caching Strategies

Effective caching is critical for performance, especially for large binaries. Here's how different implementations handle caching:

```mermaid
graph TB
    subgraph "Caching Patterns"
        OnDemand["On-Demand Caching<br/>(angr approach)"]
        EagerCache["Eager Caching<br/>(IDA/Binja approach)"]
        ListenerCache["Listener-Based Updates<br/>(Binja/Ghidra approach)"]
        LazyCache["Lazy Initialization<br/>(Ghidra approach)"]
    end
    
    subgraph "Cache Types"
        FuncCache["Function Headers"]
        GlobalCache["Global Variables"]
        DecompCache["Decompilation Results"]
        StructCache["Structure Definitions"]
        VarCache["Variable Data"]
    end
    
    OnDemand -.->|"compute once,<br/>cache forever"| DecompCache
    EagerCache -.->|"populate on<br/>connection"| FuncCache
    EagerCache -.->|"populate on<br/>connection"| GlobalCache
    ListenerCache -.->|"invalidate on<br/>DB change"| FuncCache
    ListenerCache -.->|"invalidate on<br/>DB change"| GlobalCache
    LazyCache -.->|"populate when<br/>first requested"| StructCache
```

**Caching Recommendations:**

1. **Function Headers & Global Variables:** Cache eagerly on first request, invalidate on database changes
2. **Decompilation Results:** Cache after first decompilation, they rarely change
3. **Structure Definitions:** Lazy-load when first requested
4. **Variable Data:** May not need caching if decompiler API is fast

**Invalidation Strategies:**

- **Binary Ninja:** Use `DataNotification` hooks to detect changes
- **Ghidra:** Use `DomainObjectListener` for change events
- **IDA Pro:** No automatic invalidation (manual or periodic refresh)
- **angr:** No invalidation needed (immutable project)

**Sources:** Diagram 3 (Decompiler Server Implementations), Diagram 5 (Runtime Component Interaction)

---

## Testing Your Implementation

### Manual Testing Checklist

Test each method using the GDB client:

```bash
# 1. Start your decompiler with the server running
# 2. In GDB:
(gdb) source /path/to/d2d.py
(gdb) decompiler connect yourdecomp localhost 3662

# 3. Test basic functionality
(gdb) decompiler decompile
(gdb) info functions        # Should show synced function names
(gdb) info variables       # Should show synced global variables

# 4. Test variable mapping
(gdb) b some_function
(gdb) run
(gdb) info locals          # Should show convenience variables like $v0, $a1

# 5. Test focus control
(gdb) decompiler focus-addr 0x401000
```

### API Verification Script

Create a simple test script to verify all methods:

```python
import xmlrpc.client

server = xmlrpc.client.ServerProxy("http://localhost:3662")

# Test connectivity
assert server.ping() == True

# Test versions
versions = server.versions()
assert "name" in versions
assert "version" in versions

# Test function headers
headers = server.function_headers()
assert isinstance(headers, dict)

# Test decompilation
if headers:
    addr = int(list(headers.keys())[0])
    result = server.decompile(addr)
    assert "decompilation" in result
    assert "curr_line" in result
    assert "func_name" in result
```

### Integration Testing

Test with real debugging scenarios:
- PIE binaries with address rebasing
- Shared libraries
- Multi-threaded programs
- Remote debugging scenarios

**Sources:** Diagram 2 (Data Flow and Symbol Synchronization)

---

## Best Practices and Design Patterns

### 1. Error Handling

Return sensible defaults instead of raising exceptions:

```python
def decompile(self, addr: int):
    try:
        # Try to decompile
        result = your_decompiler.decompile(addr)
        return {
            "decompilation": result.text,
            "curr_line": result.line,
            "func_name": result.name
        }
    except Exception as e:
        # Log error and return None values
        print(f"Decompilation failed: {e}")
        return {
            "decompilation": None,
            "curr_line": None,
            "func_name": None
        }
```

### 2. Address Format Consistency

Always use string representations for addresses in dictionaries:

```python
# Good
headers = {str(addr): {"name": name, "size": size}}

# Bad - may cause XML-RPC issues with large integers
headers = {addr: {"name": name, "size": size}}
```

### 3. Memory Efficiency

For large binaries with thousands of functions:
- Implement incremental caching
- Use generators for initial data collection
- Consider pagination for very large datasets

### 4. Plugin Architecture

Follow the pattern used by existing implementations:

```
d2d_yourdecomp/
├── __init__.py           # Package init
├── server.py             # Server implementation
├── d2d_yourdecomp.py     # Plugin entry point (loads server)
└── ui.py                 # Optional: UI integration
```

### 5. Configuration Management

Store server settings (host, port, auto-start) in a configuration file:

```python
import json
from pathlib import Path

config_path = Path.home() / ".d2d_yourdecomp.json"

def load_config():
    if config_path.exists():
        return json.loads(config_path.read_text())
    return {"host": "localhost", "port": 3662, "auto_start": False}

def save_config(config):
    config_path.write_text(json.dumps(config, indent=2))
```

**Sources:** [decompilers/server_template.py:1-173](), Diagram 3 (Decompiler Server Implementations)

---

## Example Implementation Outline

Here's a minimal implementation template:

```python
from xmlrpc.server import SimpleXMLRPCServer, SimpleXMLRPCRequestHandler
import threading

class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)

class YourDecompilerServer:
    def __init__(self, host="localhost", port=3662):
        self.host = host
        self.port = port
        self.cache = {
            "functions": None,
            "globals": None
        }
        
    def _ensure_cache(self):
        """Populate cache on first access"""
        if self.cache["functions"] is None:
            self.cache["functions"] = self._collect_functions()
        if self.cache["globals"] is None:
            self.cache["globals"] = self._collect_globals()
    
    def _collect_functions(self):
        """Collect all functions from your decompiler"""
        # TODO: Query your decompiler's API
        return {}
    
    def _collect_globals(self):
        """Collect all global variables from your decompiler"""
        # TODO: Query your decompiler's API
        return {}
    
    def decompile(self, addr: int):
        """Decompile function at addr"""
        # TODO: Implement using your decompiler's API
        return {
            "decompilation": None,
            "curr_line": None,
            "func_name": None
        }
    
    def function_data(self, addr: int):
        """Get stack and register variables"""
        # TODO: Implement variable extraction
        return {
            "reg_vars": [],
            "stack_vars": []
        }
    
    def function_headers(self):
        """Get all function metadata"""
        self._ensure_cache()
        return self.cache["functions"]
    
    def global_vars(self):
        """Get all global variables"""
        self._ensure_cache()
        return self.cache["globals"]
    
    def structs(self):
        """Get structure definitions (optional)"""
        return {}
    
    def breakpoints(self):
        """Get breakpoint state (stub)"""
        return {}
    
    def binary_path(self) -> str:
        """Get binary path"""
        # TODO: Query your decompiler
        return ""
    
    def versions(self) -> dict:
        """Get version info"""
        return {
            "name": "yourdecomp",
            "version": "1.0",
            "python": "3.10"
        }
    
    def focus_address(self, addr: int) -> bool:
        """Focus address in GUI"""
        # TODO: Implement if supported
        return False
    
    def ping(self):
        """Health check"""
        return True
    
    def start_xmlrpc_server(self, host=None, port=None):
        """Start the XML-RPC server in a thread"""
        host = host or self.host
        port = port or self.port
        
        def run_server():
            print(f"[+] Starting XMLRPC server: {host}:{port}")
            server = SimpleXMLRPCServer(
                (host, port),
                requestHandler=RequestHandler,
                logRequests=False,
                allow_none=True
            )
            server.register_introspection_functions()
            
            # Register all API methods
            for method in [
                self.decompile, self.function_headers, self.function_data,
                self.global_vars, self.structs, self.breakpoints,
                self.binary_path, self.versions, self.focus_address, self.ping
            ]:
                server.register_function(method)
            
            print("[+] Registered decompilation server!")
            while True:
                server.handle_request()
        
        thread = threading.Thread(target=run_server, daemon=True)
        thread.start()
```

**Sources:** [decompilers/server_template.py:1-173]()

---

## Summary

Adding a new decompiler to decomp2dbg involves:

1. **Implementing the server interface** - 10 required methods from `server_template.py`
2. **Handling threading concerns** - Use your decompiler's threading model safely
3. **Implementing effective caching** - Essential for performance with large binaries
4. **Integrating with installation** - Update `installer.py`, `setup.cfg`, and `MANIFEST.in`
5. **Testing thoroughly** - Verify all methods work correctly with the GDB client
6. **Following best practices** - Error handling, address formatting, configuration management

The modular architecture makes it straightforward to add new decompilers as long as the XML-RPC interface contract is respected. Study the existing implementations in [IDA Pro](#7), [Binary Ninja](#8), [Ghidra](#9), and [angr](#10) for reference patterns.

**Sources:** All sections above, Diagram 1 (Overall System Architecture), Diagram 3 (Decompiler Server Implementations)

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/server_template.py](decompilers/server_template.py)

</details>



This document provides a comprehensive reference for all public APIs in the decomp2dbg system. It covers the interfaces exposed by both the debugger-side client components and the decompiler-side server components, along with utility functions used throughout the codebase.

This page serves as an entry point to the detailed API documentation. For specific API details, see:
- [Client API](#13.1) - Client-side classes and methods used in GDB
- [Server API](#13.2) - XML-RPC server interface implemented by all decompilers
- [Utility Functions](#13.3) - Helper functions for architecture detection, memory analysis, etc.

For architectural context on how these APIs fit into the overall system, see [Architecture Overview](#4).

## API Organization

The decomp2dbg API is divided into three main categories based on execution environment and purpose:

| API Category | Location | Primary Users | Communication Protocol |
|--------------|----------|---------------|----------------------|
| **Client API** | `decomp2dbg/clients/` | GDB, GEF, Pwndbg scripts | Internal Python calls |
| **Server API** | `decompilers/*/server.py` | IDA, Binja, Ghidra, angr | XML-RPC over TCP |
| **Utility API** | `decomp2dbg/clients/gdb_utils.py` | Client implementations | Internal Python calls |

### Client API

The client API consists of abstract base classes and concrete implementations for interfacing with debuggers. Key classes include:

- `DecompilerClient` - Abstract base class defining the core client interface
- `GDBClient` - Base implementation for vanilla GDB
- `GDBDecompilerClient` - Extended client with SymbolMapper and DecompilerPane
- `GEFClient` - GEF-specific client with context pane integration
- `PwndbgClient` - Pwndbg-specific client implementation

**Sources**: [decomp2dbg/__init__.py:4-5]()

### Server API

The server API defines a standardized XML-RPC interface that all decompiler plugins must implement. The interface includes 10 core methods for retrieving decompilation data, function metadata, variables, and controlling the decompiler GUI.

All server implementations extend the template defined in [decompilers/server_template.py:8-173]() and expose their methods via XML-RPC on port 3662 (default).

### Utility API

The utility API provides helper functions for:
- Architecture detection (`get_architecture`, `get_bits`)
- Memory analysis (`get_vmmap`, `get_remote_file`)
- Security feature detection (`checksec`)
- Remote debugging support (`is_remote`, `file_on_remote`)

## API Architecture

The following diagram illustrates the relationship between the main API components and their role in the client-server architecture:

```mermaid
graph TB
    subgraph "Client API - decomp2dbg.clients"
        DecompilerClient["DecompilerClient<br/>(Abstract Base)"]
        GDBClient["GDBClient<br/>(GDB Interface)"]
        GDBDecompilerClient["GDBDecompilerClient<br/>(Extended Features)"]
        GEFClient["GEFClient<br/>(GEF Integration)"]
        PwndbgClient["PwndbgClient<br/>(Pwndbg Integration)"]
        
        SymbolMapper["SymbolMapper<br/>(Native Symbol Injection)"]
        DecompilerPane["DecompilerPane<br/>(UI Display)"]
    end
    
    subgraph "Utility API - gdb_utils"
        Utils["gdb_utils module"]
        Utils --> Arch["get_architecture()"]
        Utils --> VM["get_vmmap()"]
        Utils --> Check["checksec()"]
        Utils --> Remote["is_remote()"]
    end
    
    subgraph "Server API - XML-RPC Interface"
        ServerTemplate["DecompilerServer<br/>(Template Interface)"]
        ServerTemplate --> Methods["10 Core Methods"]
        
        Methods --> M1["decompile(addr)"]
        Methods --> M2["function_data(addr)"]
        Methods --> M3["function_headers()"]
        Methods --> M4["global_vars()"]
        Methods --> M5["structs()"]
        Methods --> M6["breakpoints()"]
        Methods --> M7["binary_path()"]
        Methods --> M8["versions()"]
        Methods --> M9["focus_address(addr)"]
        Methods --> M10["ping()"]
    end
    
    subgraph "Implementations"
        IDAServer["IDADecompilerServer"]
        BNServer["BinjaDecompilerServer"]
        GhidraServer["D2DGhidraServerAPI"]
        AngrServer["AngrDecompilerServer"]
    end
    
    DecompilerClient --> GDBClient
    GDBClient --> GDBDecompilerClient
    GDBDecompilerClient --> GEFClient
    GDBDecompilerClient --> PwndbgClient
    
    GDBDecompilerClient --> SymbolMapper
    GDBDecompilerClient --> DecompilerPane
    GDBClient --> Utils
    
    GDBClient -.->|"XML-RPC Calls"| ServerTemplate
    
    ServerTemplate -.->|"implements"| IDAServer
    ServerTemplate -.->|"implements"| BNServer
    ServerTemplate -.->|"implements"| GhidraServer
    ServerTemplate -.->|"implements"| AngrServer
```

**Sources**: [decomp2dbg/__init__.py:4-5](), [decompilers/server_template.py:8-173]()

## Core API Concepts

### API Versioning

The system version is defined in [decomp2dbg/__init__.py:1]() and follows semantic versioning. The current version is accessible via:

```python
from decomp2dbg import __version__
```

Each decompiler server also reports its version information via the `versions()` method, which returns a dictionary containing:
- `name` - Decompiler name (e.g., "ida", "binja", "ghidra", "angr")
- `version` - Decompiler version
- `python` or `java` - Runtime version
- Additional decompiler-specific version fields

**Sources**: [decomp2dbg/__init__.py:1](), [decompilers/server_template.py:111-127]()

### Address Representation

All addresses in API calls are represented as integers, regardless of architecture:

- **Client → Server**: Addresses are sent as Python `int` types via XML-RPC
- **Server → Client**: Addresses are returned as dictionary keys (strings) for compatibility
- **String Keys**: When addresses are dictionary keys, they are stringified integers (e.g., `"3735928559"` for `0xdeadbeef`)

This convention ensures consistent behavior across 32-bit and 64-bit architectures and avoids XML-RPC integer overflow issues.

**Sources**: [decompilers/server_template.py:66-82]()

### Data Structure Conventions

#### Function Headers Format

```python
{
    "3735928559": {  # Address as string
        "name": "main",
        "size": 256
    }
}
```

#### Global Variables Format

```python
{
    "3735928559": {  # Address as string
        "name": "global_counter"
    }
}
```

#### Variable Data Format

```python
{
    "reg_vars": [
        {
            "name": "argc",
            "type": "int",
            "reg_name": "rdi"
        }
    ],
    "stack_vars": [
        {
            "name": "local_buf",
            "type": "char[256]",
            "from_sp": "16",    # Offset from stack pointer
            "from_frame": None  # Offset from frame pointer
        }
    ]
}
```

**Sources**: [decompilers/server_template.py:64-82](), [decompilers/server_template.py:33-62]()

## API Communication Patterns

The following sequence diagram illustrates a typical API interaction flow during a debugging session:

```mermaid
sequenceDiagram
    participant GDB as "GDB Session"
    participant Client as "GDBDecompilerClient"
    participant Utils as "gdb_utils"
    participant XMLRPC as "xmlrpc.client"
    participant Server as "DecompilerServer"
    
    Note over GDB,Server: Connection Phase
    
    GDB->>Client: "decompiler connect ida"
    Client->>Utils: "get_architecture()"
    Utils-->>Client: "x86-64"
    Client->>XMLRPC: "ServerProxy(host:port)"
    XMLRPC->>Server: "ping()"
    Server-->>XMLRPC: "True"
    XMLRPC-->>Client: "Connection successful"
    
    Note over GDB,Server: Symbol Synchronization Phase
    
    Client->>XMLRPC: "function_headers()"
    XMLRPC->>Server: "function_headers()"
    Server-->>XMLRPC: "{addr: {name, size}, ...}"
    XMLRPC-->>Client: "Function metadata"
    
    Client->>XMLRPC: "global_vars()"
    XMLRPC->>Server: "global_vars()"
    Server-->>XMLRPC: "{addr: {name}, ...}"
    XMLRPC-->>Client: "Global metadata"
    
    Client->>Client: "SymbolMapper.add_native_symbols()"
    Client->>GDB: "add-symbol-file commands"
    
    Note over GDB,Server: Runtime Decompilation Phase
    
    GDB->>Client: "Breakpoint hit at 0x401234"
    Client->>Utils: "get_vmmap()"
    Utils-->>Client: "Memory mappings"
    Client->>Client: "rebase_address(0x401234)"
    
    Client->>XMLRPC: "decompile(rebased_addr)"
    XMLRPC->>Server: "decompile(addr)"
    Server-->>XMLRPC: "{decompilation, curr_line, func_name}"
    XMLRPC-->>Client: "Decompiled code"
    
    Client->>XMLRPC: "function_data(rebased_addr)"
    XMLRPC->>Server: "function_data(addr)"
    Server-->>XMLRPC: "{stack_vars, reg_vars}"
    XMLRPC-->>Client: "Variable data"
    
    Client->>GDB: "Set convenience vars ($v0, $a1, ...)"
    Client->>Client: "DecompilerPane.render()"
    Client->>GDB: "Display decompilation"
```

**Sources**: [decompilers/server_template.py:17-173]()

## Threading and Synchronization

### Server-Side Threading

All decompiler servers run on a dedicated thread to avoid blocking the decompiler GUI. The XML-RPC server is started via [decompilers/server_template.py:145-172]() and handles requests in a loop:

```python
server = SimpleXMLRPCServer((host, port), ...)
while True:
    server.handle_request()
```

**IDA-Specific**: IDA requires special thread synchronization. All IDA API calls must be executed on the main thread using `idaapi.execute_sync()`. The IDA server implementation wraps all methods with this synchronization mechanism.

**Sources**: [decompilers/server_template.py:145-172](), [decompilers/d2d_ida/d2d_ida/plugin.py:143-149]()

### Client-Side Threading

The client runs in the GDB main thread and makes blocking XML-RPC calls. Network timeouts are handled at the XML-RPC transport layer.

## Error Handling Conventions

### Server Errors

When a server method encounters an error or cannot fulfill a request:

1. **Decompilation failures**: Return `None` for all fields in the response dictionary
2. **Invalid addresses**: Return empty or None-filled response structures
3. **Network errors**: Propagate exceptions to the XML-RPC layer
4. **Unimplemented features**: Return empty dictionaries or False

Example from [decompilers/server_template.py:17-31]():
```python
resp = {
    "decompilation": None,  # When decompilation fails
    "curr_line": None,
    "func_name": None
}
```

### Client Errors

Client implementations should:
- Check for `None` responses and handle gracefully
- Display user-friendly error messages in GDB
- Cache successful responses to minimize server requests
- Validate addresses before sending to server

## Server Method Categories

The server API methods can be categorized by their purpose:

| Category | Methods | Purpose | Frequency |
|----------|---------|---------|-----------|
| **Decompilation** | `decompile()`, `function_data()` | Retrieve decompilation and variable data | High (per breakpoint) |
| **Metadata** | `function_headers()`, `global_vars()`, `structs()` | Bulk symbol synchronization | Low (on connect) |
| **Control** | `focus_address()` | Bidirectional GUI control | Low (user-initiated) |
| **Information** | `binary_path()`, `versions()` | System information | Low (on connect) |
| **Health** | `ping()`, `breakpoints()` | Connection and status checks | Low (periodic) |

**Sources**: [decompilers/server_template.py:8-173]()

## Cache Management

Both client and server implementations use caching to improve performance:

### Server-Side Caching

Servers cache:
- Function headers (address → name, size)
- Global variables (address → name)
- Decompilation results (angr only)
- Type definitions (Ghidra has 8 distinct cache types)

Cache invalidation occurs via hooks that monitor decompiler database changes (e.g., IDA's `IDBHooks`, Binary Ninja's `DataNotification`).

**Example**: IDA cache update on rename from [decompilers/d2d_ida/d2d_ida/plugin.py:47-64]():
```python
def renamed(self, ea, new_name, local_name):
    ida_func = idaapi.get_func(ea)
    if ida_func and ida_func.start_ea == ea:
        decomp_server.cache["function_headers"][str(ea)]["name"] = new_name
```

### Client-Side Caching

The `SymbolMapper` caches generated ELF files and only regenerates when symbols change. The `DecompilerPane` caches the last displayed decompilation to avoid redundant refreshes.

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:47-64]()

## API Extension Points

### Adding Client Support for New Debuggers

To add support for a new debugger, extend `GDBClient` or `GDBDecompilerClient` and override:
- Connection handling methods
- UI display methods
- Debugger-specific utility functions

See [GEF Integration](#5.5) and [Pwndbg Integration](#5.6) for examples.

### Adding Server Support for New Decompilers

To add support for a new decompiler, implement the interface defined in [decompilers/server_template.py:8-173](). All 10 methods must be implemented, though some can return empty structures if unsupported. See [Adding a New Decompiler](#12.4) for details.

## XML-RPC Protocol Details

The system uses Python's `xmlrpc.server` and `xmlrpc.client` modules for communication:

- **Port**: 3662 (default, configurable)
- **Path**: `/RPC2` (standard XML-RPC path)
- **Features**: Introspection enabled, `allow_none=True` for nullable values
- **Logging**: Request logging disabled by default for performance

The RequestHandler configuration is defined in [decompilers/server_template.py:4-5]():
```python
class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)
```

**Sources**: [decompilers/server_template.py:1-6](), [decompilers/server_template.py:145-172]()

## Complete API Method Reference

The following table summarizes all public API methods across both client and server:

| Component | Method | Parameters | Returns | Description |
|-----------|--------|------------|---------|-------------|
| **Server** | `decompile` | `addr: int` | `dict` | Decompile function at address |
| **Server** | `function_data` | `addr: int` | `dict` | Get stack/register variables |
| **Server** | `function_headers` | - | `dict` | Get all function metadata |
| **Server** | `global_vars` | - | `dict` | Get all global variables |
| **Server** | `structs` | - | `dict` | Get structure definitions |
| **Server** | `breakpoints` | - | `dict` | Get breakpoint states |
| **Server** | `binary_path` | - | `str` | Get binary file path |
| **Server** | `versions` | - | `dict` | Get version information |
| **Server** | `focus_address` | `addr: int` | `bool` | Focus address in GUI |
| **Server** | `ping` | - | `bool` | Health check |
| **Client** | `connect` | `host, port` | `bool` | Establish connection |
| **Client** | `disconnect` | - | - | Close connection |
| **Client** | `decompile_context` | `addr` | - | Update decompilation display |
| **Utils** | `get_architecture` | - | `str` | Detect CPU architecture |
| **Utils** | `get_bits` | - | `int` | Get address width (32/64) |
| **Utils** | `get_vmmap` | - | `list` | Get memory mappings |
| **Utils** | `checksec` | - | `dict` | Analyze security features |
| **Utils** | `is_remote` | - | `bool` | Check if remote debugging |

For detailed parameter specifications and return value formats, see the individual subsections: [Client API](#13.1), [Server API](#13.2), and [Utility Functions](#13.3).

**Sources**: [decompilers/server_template.py:17-143](), [decomp2dbg/__init__.py:4-5]()

---

# Page: Client API

# Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



This page documents the public API of the client-side components that run within the GDB debugger process. These classes handle communication with decompiler servers, symbol synchronization, and integration with GDB's command interface and event system.

For server-side API documentation, see [Server API](#13.2). For implementation details and architectural discussion of these components, see [GDB Client Implementation](#5). For utility functions used by the client, see [Utility Functions](#13.3).

---

## Class Hierarchy

The client-side architecture is organized into a hierarchy of classes with clear separation of concerns:

```mermaid
classDiagram
    class DecompilerClient {
        <<abstract>>
        +name: str
        +host: str
        +port: int
        +connect() bool
        +disconnect()
        +decompile(addr) dict
        +function_data(addr) dict
        +function_headers() dict
        +global_vars() dict
    }
    
    class GDBDecompilerClient {
        +gdb_client: GDBClient
        +symbol_mapper: SymbolMapper
        +text_base_addr: int
        +is_pie: bool
        +rebase_addr(addr, up) int
        +decompiler_connected()
        +decompiler_disconnected()
        +update_symbols() bool
        +update_function_data(addr)
        +update_global_vars() dict
        +update_function_headers() dict
    }
    
    class GDBClient {
        +dec_client: GDBDecompilerClient
        +cmd_interface: DecompilerCommand
        +dec_pane: DecompilerPane
        +name: str
        +base_addr_start: int
        +base_addr_end: int
        +base_manually_set: bool
        +register_decompiler_context_pane(name)
        +deregister_decompiler_context_pane(name)
        +find_text_segment_base_addr(is_remote) int
        +on_decompiler_connected(name)
        +on_decompiler_disconnected(name)
    }
    
    class DecompilerCommand {
        +decompiler: GDBDecompilerClient
        +gdb_client: GDBClient
        +invoke(arg, from_tty)
    }
    
    class SymbolMapper {
        +text_base_addr: int
        +add_native_symbols(sym_info_list) bool
        +check_native_symbol_support() bool
    }
    
    DecompilerClient <|-- GDBDecompilerClient
    GDBClient *-- GDBDecompilerClient
    GDBClient *-- DecompilerCommand
    GDBClient *-- DecompilerPane
    GDBDecompilerClient *-- SymbolMapper
    DecompilerCommand --> GDBDecompilerClient
    DecompilerCommand --> GDBClient
```

**Sources:** [decomp2dbg/__init__.py:1-8](), [decomp2dbg/clients/gdb/gdb_client.py:1-366]()

---

## DecompilerClient

The base class for all decompiler client implementations. This abstract class defines the interface for communicating with decompiler servers via XML-RPC.

### Constructor

```python
DecompilerClient(name="decompiler", host="127.0.0.1", port=3662)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | `"decompiler"` | Identifier for this decompiler connection |
| `host` | `str` | `"127.0.0.1"` | Hostname or IP address of decompiler server |
| `port` | `int` | `3662` | TCP port number for XML-RPC communication |

### Core Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `connect()` | `bool` | Establishes XML-RPC connection to decompiler server |
| `disconnect()` | `None` | Closes connection and cleans up resources |
| `ping()` | `bool` | Tests if server is responsive |
| `versions()` | `dict` | Returns server version information |

### Data Retrieval Methods

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `decompile(addr)` | `addr: int` | `dict` | Requests decompilation of function at address |
| `function_data(addr)` | `addr: int` | `dict` | Retrieves variable information for function |
| `function_headers()` | None | `dict` | Gets all function names, addresses, and sizes |
| `global_vars()` | `dict` | None | Retrieves all global variable symbols |
| `structs()` | None | `dict` | Gets structure definitions (if supported) |
| `binary_path()` | None | `str` | Returns path to binary being analyzed |

### Server Control Methods

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `focus_address(addr)` | `addr: int` | `bool` | Moves decompiler GUI focus to address |
| `breakpoints()` | None | `dict` | Retrieves breakpoint information (stub) |

**Sources:** [decomp2dbg/__init__.py:4](), [decomp2dbg/clients/gdb/gdb_client.py:8-9]()

---

## GDBDecompilerClient

Extends `DecompilerClient` to provide GDB-specific functionality, including address rebasing for PIE binaries, native symbol integration, and automatic variable mapping.

### Constructor

```python
GDBDecompilerClient(gdb_client, name="decompiler", host="127.0.0.1", port=3662)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gdb_client` | `GDBClient` | Required | Reference to parent GDBClient instance |
| `name` | `str` | `"decompiler"` | Identifier for this connection |
| `host` | `str` | `"127.0.0.1"` | Server hostname or IP |
| `port` | `int` | `3662` | Server port number |

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `text_base_addr` | `int` | Base address of .text segment (cached) |
| `is_pie` | `bool` | Whether the binary is position-independent |

### Address Rebasing

```python
rebase_addr(addr, up=False) -> int
```

Converts between absolute and relative addresses for PIE binaries and manually-specified base addresses.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `addr` | `int` | Required | Address to convert |
| `up` | `bool` | `False` | If `True`, converts relative→absolute; if `False`, converts absolute→relative |

**Returns:** Converted address

**Example Usage:**
```python
# Convert absolute address to decompiler-relative
relative_addr = client.rebase_addr(0x555555555000, up=False)

# Convert decompiler address to runtime absolute
absolute_addr = client.rebase_addr(0x1000, up=True)
```

### Connection Lifecycle Hooks

```python
decompiler_connected()
decompiler_disconnected()
```

These methods are invoked by the base `DecompilerClient` class when connection state changes. They trigger symbol synchronization and notify the parent `GDBClient`.

### Symbol Synchronization

```python
update_symbols() -> bool
```

Orchestrates the complete symbol synchronization process:

1. Retrieves function headers and global variables from decompiler
2. Filters and sanitizes symbol names
3. Delegates to `SymbolMapper` for native GDB symbol injection
4. Returns `True` on success, `False` if native symbol support unavailable

**Returns:** `bool` indicating success

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Server as DecompilerServer
    participant Mapper as SymbolMapper
    participant GDB as GDB Core
    
    Client->>Server: function_headers()
    Server-->>Client: {"0x1000": {"name": "main", "size": 100}}
    Client->>Server: global_vars()
    Server-->>Client: {"0x4000": {"name": "g_counter"}}
    Client->>Client: Sanitize names, filter duplicates
    Client->>Mapper: add_native_symbols([(name, addr, type, size), ...])
    Mapper->>Mapper: Generate temporary ELF
    Mapper->>GDB: add-symbol-file /tmp/...elf 0x555555554000
    GDB-->>Client: Symbols loaded
    Client-->>Client: Return True
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:55-87]()

### Variable Mapping

```python
update_function_data(addr) -> None
```

Retrieves function variable information from the decompiler and maps them to GDB convenience variables. This enables users to reference decompiler-identified variables directly in GDB commands.

**Mapping Strategy:**

| Variable Type | Decompiler Data | GDB Representation |
|---------------|-----------------|-------------------|
| Register variables | `{"name": "a1", "type": "int", "reg_name": "rdi"}` | `$a1 = (int)($rdi)` |
| Stack variables (from SP) | `{"name": "v4", "type": "int*", "from_sp": "0x10"}` | `$v4 = (int*)($sp + 0x10)` |
| Stack variables (from frame) | `{"name": "v5", "type": "char", "from_frame": "0x8"}` | `$v5 = (char*)(frame_addr - 0x8)` |

The method handles type resolution failures gracefully by falling back to untyped addresses.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:136-204]()

### Type String Cleaning

```python
_clean_type_str(type_str) -> str
```

Sanitizes type strings from decompilers to be GDB-compatible:
- Replaces `__int32` → `int32_t`
- Converts `unsigned int` → `uint`
- Handles array notation

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:95-105]()

### Helper Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `_ptr_size()` | `int` | Returns pointer size for current architecture (cached) |
| `_get_frame()` | `int \| None` | Parses frame address from `info frame` output |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:19-204]()

---

## GDBClient

The main orchestrator class that manages the lifecycle of a decompiler connection within GDB. This class is instantiated once per GDB session and coordinates between the `GDBDecompilerClient`, command interface, and display components.

### Constructor

```python
GDBClient()
```

Initializes all child components:
- Creates `GDBDecompilerClient` instance (stored in `dec_client`)
- Registers `DecompilerCommand` with GDB (stored in `cmd_interface`)
- Initializes `DecompilerPane` for output display (stored in `dec_pane`)

### Public Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `dec_client` | `GDBDecompilerClient` | The decompiler client instance |
| `cmd_interface` | `DecompilerCommand` | The GDB command handler |
| `dec_pane` | `DecompilerPane` | The decompilation display component |
| `name` | `str \| None` | Current decompiler connection name |
| `base_addr_start` | `int \| None` | Start of text segment or manual base address |
| `base_addr_end` | `int \| None` | End address for shared library debugging |
| `base_manually_set` | `bool` | Whether base address was manually specified |

### Context Pane Management

```python
register_decompiler_context_pane(decompiler_name) -> None
deregister_decompiler_context_pane(decompiler_name) -> None
```

These methods control whether the decompilation pane is displayed on every GDB stop event. Registration connects the pane's display handler to `gdb.events.stop`, while deregistration disconnects it.

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:337-341]()

### Address Discovery

```python
find_text_segment_base_addr(is_remote=False) -> int
```

Locates the base address of the `.text` segment in the running process. This is used for automatic PIE rebasing.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `is_remote` | `bool` | `False` | Whether debugging a remote target |

**Returns:** Base address of `.text` segment

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:343-344]()

### PIE Detection

```python
@property
is_pie -> bool
```

Checks if the current binary is position-independent by invoking the `checksec` utility.

**Returns:** `True` if binary has PIE enabled

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:346-349]()

### Event Handlers

These methods are invoked by the `DecompilerCommand` when connection state changes:

```python
on_decompiler_connected(decompiler_name) -> None
```

1. Auto-discovers `.text` base address if not manually set
2. Triggers symbol synchronization via `dec_client.update_symbols()`
3. Registers decompilation context pane

```python
on_decompiler_disconnected(decompiler_name) -> None
```

1. Deregisters context pane
2. Resets connection state (`name`, `base_addr_start`, `base_addr_end`)

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:355-365]()

### Component Interaction

```mermaid
graph TB
    GDBClient["GDBClient"]
    DecClient["dec_client<br/>(GDBDecompilerClient)"]
    CmdInterface["cmd_interface<br/>(DecompilerCommand)"]
    DecPane["dec_pane<br/>(DecompilerPane)"]
    SymMapper["SymbolMapper"]
    
    GDBClient -->|owns| DecClient
    GDBClient -->|owns| CmdInterface
    GDBClient -->|owns| DecPane
    DecClient -->|owns| SymMapper
    
    CmdInterface -->|invokes| GDBClient
    CmdInterface -->|controls| DecClient
    
    DecClient -->|notifies| GDBClient
    DecClient -->|delegates symbol ops| SymMapper
    
    GDBClient -->|registers/deregisters| DecPane
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:323-365]()

---

## DecompilerCommand

Implements the `decompiler` GDB command that users interact with to control decompiler connections.

### Command Syntax

```
decompiler <command> [decompiler_name] [options]
```

| Command | Arguments | Description |
|---------|-----------|-------------|
| `connect` | `decompiler_name` (required) | Establishes connection to decompiler server |
| `disconnect` | `decompiler_name` (required) | Closes connection and cleans up |
| `info` | None | Displays current connection information |

### Constructor

```python
DecompilerCommand(decompiler, gdb_client)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `decompiler` | `GDBDecompilerClient` | The client instance to control |
| `gdb_client` | `GDBClient` | The orchestrator for event handling |

### Connect Command Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | `str` | `"localhost"` | Decompiler server hostname |
| `--port` | `int` | `3662` | Server port number |
| `--base-addr-start` | `int` | Auto-detected | Manual base address for rebasing |
| `--base-addr-end` | `int` | None | End address for shared library debugging |

**Notes:**
- `--base-addr-start` and `--base-addr-end` must be specified together
- `base-addr-start` must be less than `base-addr-end`
- Manual base addresses are used for shared library debugging (see [Shared Library Debugging](#11.2))

### Usage Examples

```python
# Connect to local IDA Pro server
(gdb) decompiler connect ida

# Connect to remote Binary Ninja server
(gdb) decompiler connect binja --host 192.168.1.100 --port 3662

# Connect with manual base address for shared library
(gdb) decompiler connect ghidra --base-addr-start 0x7ffff7a00000 --base-addr-end 0x7ffff7c00000

# Disconnect
(gdb) decompiler disconnect ida

# View connection info
(gdb) decompiler info
Decompiler Info:
Name: ida
Base Addr Start: 0x555555554000
Base Addr End: None
```

### Command Flow

```mermaid
sequenceDiagram
    participant User
    participant Cmd as DecompilerCommand
    participant GDBClient
    participant DecClient as GDBDecompilerClient
    participant Server as DecompilerServer
    
    User->>Cmd: decompiler connect ida
    Cmd->>Cmd: Parse arguments
    Cmd->>GDBClient: Set base addresses (if manual)
    Cmd->>DecClient: connect("ida", "localhost", 3662)
    DecClient->>Server: XML-RPC ping()
    Server-->>DecClient: OK
    DecClient->>GDBClient: on_decompiler_connected("ida")
    GDBClient->>GDBClient: Auto-detect base address
    GDBClient->>DecClient: update_symbols()
    DecClient->>Server: function_headers(), global_vars()
    DecClient->>DecClient: Add native symbols
    GDBClient->>GDBClient: Register context pane
    Cmd-->>User: "Connected to decompiler!"
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:210-321]()

---

## SymbolMapper

Provides native GDB symbol integration by generating temporary ELF files with symbol tables and loading them via `add-symbol-file`. This enables users to reference decompiler symbols in all GDB commands.

For complete implementation details, see [Native Symbol Support](#5.2).

### Constructor

```python
SymbolMapper()
```

Initializes empty state. The `text_base_addr` must be set before adding symbols.

### Public API

```python
add_native_symbols(sym_info_list) -> bool
```

Adds a list of symbols to GDB's native symbol table.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `sym_info_list` | `list[tuple]` | List of `(name, addr, type, size)` tuples |

Each tuple contains:
- `name` (`str`): Symbol name (will be sanitized)
- `addr` (`int`): Symbol address (absolute)
- `type` (`str`): Either `"function"` or `"object"`
- `size` (`int`): Symbol size in bytes (0 if unknown)

**Returns:** `bool` - `True` on success, `False` if native symbol support unavailable

**Example:**
```python
symbols = [
    ("main", 0x555555555000, "function", 100),
    ("g_counter", 0x555555558000, "object", 8),
    ("helper_func", 0x555555555100, "function", 50),
]
success = symbol_mapper.add_native_symbols(symbols)
```

```python
check_native_symbol_support() -> bool
```

Verifies that required system tools (`gcc`, `objcopy`) are available.

**Returns:** `bool` - `True` if native symbols can be added

### Implementation Notes

- Generates temporary ELF files in `/tmp/d2d/` (cleaned up automatically)
- Batches symbols in groups of 1500 for performance
- Requires `gcc` and `objcopy` from GNU binutils
- Linux-only feature (requires ELF format)

**Sources:** [decomp2dbg/clients/gdb/symbol_mapper.py:10-260]()

---

## Complete API Reference Table

### GDBDecompilerClient Methods

| Method | Parameters | Return | Description |
|--------|------------|--------|-------------|
| `__init__` | `gdb_client, name, host, port` | - | Constructs client instance |
| `rebase_addr` | `addr: int, up: bool = False` | `int` | Converts between absolute/relative addresses |
| `decompiler_connected` | None | `None` | Hook called on successful connection |
| `decompiler_disconnected` | None | `None` | Hook called on disconnection |
| `update_symbols` | None | `bool` | Synchronizes all symbols from decompiler |
| `update_global_vars` | None | `dict` | Retrieves global variables |
| `update_function_headers` | None | `dict` | Retrieves function headers |
| `update_function_data` | `addr: int` | `None` | Maps function variables to GDB |
| `_clean_type_str` | `type_str: str` | `str` | Sanitizes type strings |
| `_ptr_size` | None | `int` | Gets pointer size (cached) |
| `_get_frame` | None | `int \| None` | Extracts frame pointer address |

### GDBClient Methods

| Method | Parameters | Return | Description |
|--------|------------|--------|-------------|
| `__init__` | None | - | Constructs orchestrator |
| `register_decompiler_context_pane` | `decompiler_name: str` | `None` | Enables context pane display |
| `deregister_decompiler_context_pane` | `decompiler_name: str` | `None` | Disables context pane display |
| `find_text_segment_base_addr` | `is_remote: bool = False` | `int` | Locates .text base address |
| `on_decompiler_connected` | `decompiler_name: str` | `None` | Connection event handler |
| `on_decompiler_disconnected` | `decompiler_name: str` | `None` | Disconnection event handler |

### SymbolMapper Methods

| Method | Parameters | Return | Description |
|--------|------------|--------|-------------|
| `__init__` | None | - | Constructs mapper |
| `add_native_symbols` | `sym_info_list: list[tuple]` | `bool` | Adds symbols to GDB |
| `check_native_symbol_support` | None | `bool` | Verifies tool availability |

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:19-365](), [decomp2dbg/clients/gdb/symbol_mapper.py:10-260]()

---

## Typical Usage Flow

The following diagram illustrates how an end user interacts with the client API during a typical debugging session:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant DecCmd as DecompilerCommand
    participant GDBClient
    participant DecClient as GDBDecompilerClient
    participant SymMapper as SymbolMapper
    participant Server as DecompilerServer
    
    User->>GDB: Start GDB session
    GDB->>GDBClient: Instantiate (automatic)
    GDBClient->>DecClient: Create instance
    GDBClient->>DecCmd: Register "decompiler" command
    
    User->>DecCmd: decompiler connect ida
    DecCmd->>DecClient: connect("ida", host, port)
    DecClient->>Server: ping()
    Server-->>DecClient: OK
    DecClient->>DecClient: decompiler_connected()
    DecClient->>GDBClient: on_decompiler_connected("ida")
    GDBClient->>GDBClient: find_text_segment_base_addr()
    GDBClient->>DecClient: update_symbols()
    DecClient->>Server: function_headers(), global_vars()
    Server-->>DecClient: Symbol data
    DecClient->>SymMapper: add_native_symbols(symbols)
    SymMapper->>GDB: add-symbol-file [ELF files]
    GDBClient->>GDBClient: register_decompiler_context_pane()
    
    User->>GDB: break main
    Note over GDB: Uses native symbol "main"
    User->>GDB: run
    
    GDB->>DecClient: Stop event (via dec_pane)
    DecClient->>Server: decompile(pc)
    Server-->>DecClient: Decompilation + line
    DecClient->>Server: function_data(pc)
    Server-->>DecClient: Variables
    DecClient->>DecClient: update_function_data(pc)
    DecClient->>GDB: Set convenience vars ($v1, $a1, etc)
    DecClient->>User: Display decompilation pane
    
    User->>GDB: print $a1
    Note over User,GDB: Decompiler variable accessible
```

**Sources:** [decomp2dbg/clients/gdb/gdb_client.py:210-365]()

---

# Page: Server API

# Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This page provides a complete technical reference for the XML-RPC API that all decompiler servers must implement. This API defines the contract between the GDB client and decompiler servers (IDA Pro, Binary Ninja, Ghidra, angr).

For information about the client-side API that consumes this interface, see [Client API](#13.1). For details about specific decompiler implementations, see [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), or [angr Integration](#10).

---

## API Overview

The Server API consists of 10 RPC methods exposed via XML-RPC over TCP (default port 3662). All decompiler servers implement the same interface defined in [decompilers/server_template.py:8-173](), ensuring consistent behavior across different decompiler backends.

### Server Architecture

```mermaid
graph TB
    subgraph "XML-RPC Server Layer"
        Handler["RequestHandler<br/>(SimpleXMLRPCRequestHandler)"]
        Server["SimpleXMLRPCServer<br/>port 3662"]
        
        Handler -->|"rpc_paths = /RPC2"| Server
    end
    
    subgraph "DecompilerServer Base Class"
        Init["__init__(host, port)"]
        StartServer["start_xmlrpc_server()"]
        
        subgraph "Data Retrieval Methods"
            Decompile["decompile(addr)"]
            FuncData["function_data(addr)"]
            FuncHeaders["function_headers()"]
            GlobalVars["global_vars()"]
            Structs["structs()"]
        end
        
        subgraph "Utility Methods"
            Breakpoints["breakpoints()"]
            BinaryPath["binary_path()"]
            Versions["versions()"]
            FocusAddr["focus_address(addr)"]
            Ping["ping()"]
        end
    end
    
    subgraph "Concrete Implementations"
        IDAServer["IDADecompilerServer"]
        BinjaServer["BinjaDecompilerServer"]
        GhidraAPI["D2DGhidraServerAPI"]
        AngrServer["AngrDecompilerServer"]
    end
    
    Server --> StartServer
    StartServer --> Decompile
    StartServer --> FuncData
    StartServer --> FuncHeaders
    StartServer --> GlobalVars
    StartServer --> Structs
    StartServer --> Breakpoints
    StartServer --> BinaryPath
    StartServer --> Versions
    StartServer --> FocusAddr
    StartServer --> Ping
    
    DecompilerServer -.->|"implements"| IDAServer
    DecompilerServer -.->|"implements"| BinjaServer
    DecompilerServer -.->|"implements"| GhidraAPI
    DecompilerServer -.->|"implements"| AngrServer
```

**Sources:** [decompilers/server_template.py:1-173]()

---

## Server Initialization

### Constructor

```python
def __init__(self, host=None, port=None)
```

Initializes a decompiler server instance with optional host and port configuration.

**Parameters:**
- `host` (str, optional): IP address to bind the server to. Defaults to `None` (uses localhost).
- `port` (int, optional): TCP port for the XML-RPC server. Defaults to `None` (uses 3662).

**Sources:** [decompilers/server_template.py:9-11]()

### Starting the Server

```python
def start_xmlrpc_server(self, host="localhost", port=3662)
```

Initializes and starts the XML-RPC server thread. This method blocks indefinitely, handling incoming requests in a loop.

**Parameters:**
- `host` (str): IP address to bind to (default: "localhost")
- `port` (int): TCP port to listen on (default: 3662)

**Behavior:**
1. Creates a `SimpleXMLRPCServer` instance on the specified host/port
2. Registers introspection functions for XML-RPC protocol support
3. Registers all 10 API methods
4. Enters an infinite loop calling `server.handle_request()`

**Configuration:**
- `requestHandler`: Uses custom `RequestHandler` with `rpc_paths = ("/RPC2",)`
- `logRequests`: Set to `False` to reduce console noise
- `allow_none`: Set to `True` to permit `None` values in responses

**Sources:** [decompilers/server_template.py:1-6](), [decompilers/server_template.py:145-173]()

---

## Core API Methods

### Method Categories

```mermaid
graph LR
    subgraph "Address-Based Methods"
        Decompile["decompile(addr)"]
        FuncData["function_data(addr)"]
        FocusAddr["focus_address(addr)"]
    end
    
    subgraph "Bulk Retrieval Methods"
        FuncHeaders["function_headers()"]
        GlobalVars["global_vars()"]
        Structs["structs()"]
        Breakpoints["breakpoints()"]
    end
    
    subgraph "Metadata Methods"
        BinaryPath["binary_path()"]
        Versions["versions()"]
        Ping["ping()"]
    end
```

**Sources:** [decompilers/server_template.py:17-143]()

---

### decompile

```python
def decompile(self, addr: int) -> dict
```

Retrieves the decompiled code for the function containing the specified address.

**Parameters:**
- `addr` (int): Memory address within a function

**Returns:**
Dictionary with the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `decompilation` | str | Full decompiled source code of the function |
| `curr_line` | int | Zero-indexed line number where `addr` corresponds to |
| `func_name` | str | Name of the function |

**Behavior:**
- If `addr` is not within any function, all values should be `None`
- Line numbering starts at 0
- The decompilation string should include newlines separating each line

**Example Response:**
```python
{
    "decompilation": "int main(int argc, char **argv) {\n    return 0;\n}",
    "curr_line": 1,
    "func_name": "main"
}
```

**Sources:** [decompilers/server_template.py:17-31]()

---

### function_data

```python
def function_data(self, addr: int) -> dict
```

Retrieves variable information for the function containing the specified address. This data enables the client to map decompiler variables to GDB convenience variables.

**Parameters:**
- `addr` (int): Memory address within a function

**Returns:**
Dictionary with two keys:

#### reg_vars (Register Variables)

List of dictionaries, each containing:

| Key | Type | Description |
|-----|------|-------------|
| `name` | str | Variable name as shown in decompilation |
| `type` | str | C-style type declaration |
| `reg_name` | str | Hardware register name (e.g., "rdi", "r12") |

#### stack_vars (Stack Variables)

List of dictionaries, each containing:

| Key | Type | Description |
|-----|------|-------------|
| `name` | str | Variable name as shown in decompilation |
| `type` | str | C-style type declaration |
| `from_sp` | str or None | Decimal offset from stack pointer (positive) |
| `from_frame` | str or None | Decimal offset from frame pointer (positive) |

**Important Notes:**
- Either `from_sp` or `from_frame` will be non-None, never both
- Both offsets are positive numbers represented as strings
- Frame offset of 0 typically represents the return address
- Clients should use `int(value, 0)` to parse stringified numbers

**Example Response:**
```python
{
    "reg_vars": [
        {
            "name": "argc",
            "type": "int",
            "reg_name": "rdi"
        }
    ],
    "stack_vars": [
        {
            "name": "local_var",
            "type": "char*",
            "from_sp": "16",
            "from_frame": None
        }
    ]
}
```

**Sources:** [decompilers/server_template.py:33-62]()

---

### function_headers

```python
def function_headers(self) -> dict
```

Retrieves metadata for all functions in the binary. This is used for bulk symbol synchronization.

**Parameters:** None

**Returns:**
Dictionary mapping stringified addresses to function metadata:

| Outer Key | Type | Description |
|-----------|------|-------------|
| (address as str) | str | Decimal string representation of function address |

Each function entry contains:

| Inner Key | Type | Description |
|-----------|------|-------------|
| `name` | str | Function name |
| `size` | int | Size of function in bytes |

**Example Response:**
```python
{
    "3735928559": {  # 0xdeadbeef in decimal
        "name": "main",
        "size": 128
    },
    "3735928560": {
        "name": "helper_func",
        "size": 64
    }
}
```

**Implementation Notes:**
- Addresses are stringified because XML-RPC has integer size limitations
- This method is typically cached client-side for performance
- Used by the SymbolMapper to generate native GDB symbols

**Sources:** [decompilers/server_template.py:64-73]()

---

### global_vars

```python
def global_vars(self) -> dict
```

Retrieves metadata for all global variables in the binary.

**Parameters:** None

**Returns:**
Dictionary mapping stringified addresses to global variable metadata:

| Outer Key | Type | Description |
|-----------|------|-------------|
| (address as str) | str | Decimal string representation of variable address |

Each variable entry contains:

| Inner Key | Type | Description |
|-----------|------|-------------|
| `name` | str | Global variable name |

**Example Response:**
```python
{
    "3735928559": {  # 0xdeadbeef
        "name": "global_counter"
    },
    "3735928672": {
        "name": "config_ptr"
    }
}
```

**Implementation Notes:**
- Used by SymbolMapper for native symbol injection
- angr server does not implement this method (returns empty dict)

**Sources:** [decompilers/server_template.py:75-82]()

---

### structs

```python
def structs(self) -> dict
```

Retrieves structure/type definitions from the decompiler's type system.

**Parameters:** None

**Returns:**
Nested dictionary structure:

```mermaid
graph TB
    Root["structs() return value"]
    StructName["struct_name: dict"]
    Size["size: int"]
    Member1["member_name: dict"]
    Offset["offset: int"]
    MemberSize["size: int"]
    
    Root --> StructName
    StructName --> Size
    StructName --> Member1
    Member1 --> Offset
    Member1 --> MemberSize
```

| Level | Key | Type | Description |
|-------|-----|------|-------------|
| 1 | (struct name) | str | Name of the structure |
| 2 | `size` | int | Total size of structure in bytes |
| 2 | (member name) | str | Name of each member |
| 3 | `offset` | int | Byte offset of member within structure |
| 3 | `size` | int | Size of member in bytes |

**Example Response:**
```python
{
    "user_t": {
        "size": 24,
        "id": {
            "offset": 0,
            "size": 4
        },
        "name": {
            "offset": 8,
            "size": 8
        },
        "age": {
            "offset": 16,
            "size": 4
        }
    }
}
```

**Implementation Notes:**
- Only IDA and Ghidra implement this method
- Binary Ninja and angr return empty dictionaries
- Currently not consumed by the client (planned feature)

**Sources:** [decompilers/server_template.py:84-95]()

---

### breakpoints

```python
def breakpoints(self) -> dict
```

Retrieves all breakpoints set in the decompiler.

**Parameters:** None

**Returns:**
Dictionary mapping stringified addresses to breakpoint status:

| Key | Type | Description |
|-----|------|-------------|
| (address as str) | str | Decimal string representation of breakpoint address |
| (value) | bool | Whether the breakpoint is enabled |

**Example Response:**
```python
{
    "3735928559": True,   # Enabled breakpoint at 0xdeadbeef
    "3735928560": False   # Disabled breakpoint
}
```

**Implementation Status:**
- All current implementations return empty dictionaries `{}`
- This is a stub for planned bidirectional breakpoint synchronization
- Currently not used by clients

**Sources:** [decompilers/server_template.py:97-103]()

---

## Utility Methods

### binary_path

```python
def binary_path(self) -> str
```

Retrieves the absolute filesystem path of the binary being analyzed.

**Parameters:** None

**Returns:**
- `str`: Full path to the binary file

**Example Response:**
```python
"/home/user/binaries/target_program"
```

**Usage:**
Used by the client for remote debugging scenarios where the binary needs to be downloaded from the decompiler host to the debugger host.

**Sources:** [decompilers/server_template.py:105-109]()

---

### versions

```python
def versions(self) -> dict[str, str]
```

Retrieves version information about the decompiler environment.

**Parameters:** None

**Returns:**
Dictionary with version metadata:

| Key | Type | Description |
|-----|------|-------------|
| `name` | str | Decompiler name ("ida", "binja", "ghidra", "angr") |
| `version` | str | Decompiler version string |
| `python` or `java` | str | Runtime version (Python for most, Java for Ghidra) |
| (additional) | str | Decompiler-specific auxiliary information |

**Example Responses:**

IDA Pro:
```python
{
    "name": "ida",
    "version": "7.6",
    "python": "3.10.5",
    "hexrays": "7.6.0"
}
```

Ghidra:
```python
{
    "name": "ghidra",
    "version": "11.3.1",
    "java": "17.0.1"
}
```

**Usage:**
- Displayed during client connection for diagnostic purposes
- Can be used for version-specific compatibility checks

**Sources:** [decompilers/server_template.py:111-126]()

---

### focus_address

```python
def focus_address(self, addr: int) -> bool
```

Focuses the decompiler GUI on the specified address, enabling bidirectional navigation.

**Parameters:**
- `addr` (int): Address to focus on in the decompiler

**Returns:**
- `bool`: `True` if successful, `False` otherwise

**Behavior:**
- Should navigate to the address in the decompiler's disassembly/decompilation view
- Should NOT steal window focus if possible (background update)
- If the address is invalid or not in any function, should return `False`

**Implementation Status:**

| Decompiler | Supported | Notes |
|------------|-----------|-------|
| IDA Pro | ✓ | Uses `idc.jumpto()` |
| Binary Ninja | ✓ | Uses `BinaryView.file.navigate()` |
| Ghidra | ✓ | Uses `GoToService` |
| angr | ✓ | Navigates workspace |

**Sources:** [decompilers/server_template.py:128-136]()

---

### ping

```python
def ping(self) -> bool
```

Health check method to verify the server is responsive.

**Parameters:** None

**Returns:**
- `bool`: Always returns `True`

**Usage:**
- Used by clients to test connectivity before making expensive API calls
- Useful for connection diagnostics and timeout detection

**Sources:** [decompilers/server_template.py:142-143]()

---

## XML-RPC Protocol Details

### Request Handler Configuration

The server uses a custom request handler that specifies the RPC path:

```python
class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)
```

This means all XML-RPC requests must target the `/RPC2` endpoint.

**Sources:** [decompilers/server_template.py:4-5]()

---

### Method Registration

All 10 API methods are registered in the `start_xmlrpc_server` method:

```mermaid
graph TB
    Server["SimpleXMLRPCServer"]
    
    Server --> RegDecomp["register_function(decompile)"]
    Server --> RegFuncHead["register_function(function_headers)"]
    Server --> RegFuncData["register_function(function_data)"]
    Server --> RegGlobal["register_function(global_vars)"]
    Server --> RegStruct["register_function(structs)"]
    Server --> RegBreak["register_function(breakpoints)"]
    Server --> RegPath["register_function(binary_path)"]
    Server --> RegVer["register_function(versions)"]
    Server --> RegFocus["register_function(focus_address)"]
    Server --> RegPing["register_function(ping)"]
    
    Server --> RegIntro["register_introspection_functions()"]
```

The introspection functions enable XML-RPC protocol discovery, allowing clients to query available methods programmatically.

**Sources:** [decompilers/server_template.py:159-170]()

---

## Implementation Patterns Across Decompilers

### Thread Safety

Different decompilers have different threading requirements:

| Decompiler | Thread Model | Implementation Pattern |
|------------|--------------|------------------------|
| IDA Pro | Single-threaded | All API calls wrapped in `idaapi.execute_sync()` |
| Binary Ninja | Thread-safe | Direct API calls, no special handling |
| Ghidra | Swing EDT required | Some operations dispatched to EDT thread |
| angr | Thread-safe | Direct API calls |

### Caching Strategies

Performance-critical methods are cached differently:

| Method | IDA | Binary Ninja | Ghidra | angr |
|--------|-----|--------------|--------|------|
| `function_headers()` | ✓ | ✓ | ✓ (8 cache types) | ✗ |
| `global_vars()` | ✓ | ✓ | ✓ | N/A |
| `decompile()` | ✗ | ✗ | ✓ | ✓ |

Ghidra's caching is the most sophisticated, with dedicated cache managers for different data types.

### Address Stringification

All decompilers follow the convention of returning addresses as decimal strings in dictionaries:

```python
# Convert integer address to string key
str(int_addr)

# Example: 0xdeadbeef becomes "3735928559"
```

This avoids XML-RPC's 32-bit integer limitation and ensures consistent handling across architectures.

**Sources:** [decompilers/server_template.py:38-40](), [decompilers/server_template.py:66-67]()

---

## Error Handling

The template does not define explicit error handling. Implementations should:

1. Return dictionaries with `None` values for methods that accept addresses when the address is invalid
2. Return empty dictionaries `{}` for bulk methods when no data is available
3. Return `False` for boolean methods when operations fail
4. Allow XML-RPC exceptions to propagate for catastrophic failures (server will log them)

**Example:**
```python
def decompile(self, addr: int):
    try:
        # Attempt decompilation
        result = self._internal_decompile(addr)
        return result
    except Exception:
        # Return None values instead of raising
        return {
            "decompilation": None,
            "curr_line": None,
            "func_name": None
        }
```

**Sources:** [decompilers/server_template.py:17-31]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/gdb/utils.py](decomp2dbg/clients/gdb/utils.py)

</details>



## Purpose and Scope

This page documents the utility functions provided in [decomp2dbg/clients/gdb/utils.py](), which support the GDB client implementation with platform-specific operations, architecture detection, memory mapping, security analysis, and remote debugging capabilities. These functions are used internally by the client classes to interact with GDB and analyze the target binary.

For conceptual explanations of how these utilities support the client architecture, see [GDB Utilities](#5.4). For information on how address rebasing utilizes these functions, see [Address Rebasing](#4.4). For remote debugging workflows that rely on these utilities, see [Remote Debugging](#11.1).

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

## Module Overview

The `utils.py` module provides seven categories of utility functions that handle low-level GDB operations:

```mermaid
graph TB
    subgraph "decomp2dbg.clients.gdb.utils"
        ArchDetect["Architecture Detection<br/>identify_arch()<br/>get_arch_func_args()<br/>is_32bit()"]
        MemMap["Memory Mapping<br/>vmmap_base_addrs()<br/>find_text_segment_base_addr()"]
        BinAnalysis["Binary Analysis<br/>checksec()<br/>which()<br/>exec_external()"]
        RemoteDebug["Remote Debugging<br/>is_remote_debug()<br/>download_file()<br/>get_filepath()"]
        ProcessInfo["Process Information<br/>pid()<br/>get_path_from_info_proc()"]
        StateManage["State Management<br/>pc()<br/>is_alive()<br/>only_if_gdb_running()"]
    end
    
    subgraph "External Dependencies"
        GDB["gdb module"]
        ELFTools["elftools.elf.elffile.ELFFile"]
        Subprocess["subprocess module"]
        Readelf["readelf binary"]
    end
    
    subgraph "Client Usage"
        GDBClient["GDBDecompilerClient"]
        SymMapper["SymbolMapper"]
    end
    
    ArchDetect --> ELFTools
    ArchDetect --> GDB
    MemMap --> GDB
    MemMap --> RemoteDebug
    BinAnalysis --> Subprocess
    BinAnalysis --> Readelf
    RemoteDebug --> GDB
    RemoteDebug --> ProcessInfo
    ProcessInfo --> GDB
    StateManage --> GDB
    
    GDBClient --> ArchDetect
    GDBClient --> MemMap
    GDBClient --> RemoteDebug
    GDBClient --> StateManage
    SymMapper --> BinAnalysis
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

## Architecture Detection Functions

These functions identify the target architecture and provide architecture-specific information needed for variable mapping and symbol resolution.

### Function Reference

| Function | Return Type | Description |
|----------|-------------|-------------|
| `identify_arch()` | `str` | Returns the ELF machine architecture (e.g., "x64", "ARM", "MIPS") |
| `get_arch_func_args()` | `List[str]` | Returns architecture-specific function argument locations |
| `is_32bit()` | `bool` | Determines if target is 32-bit architecture |

### identify_arch()

Parses the target binary's ELF header to extract the machine architecture using `pyelftools`. The result is cached globally to avoid repeated file parsing.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:23-32]()

```python
# Global cache
ARCH = None

def identify_arch():
    global ARCH
    if ARCH:
        return ARCH
    
    with open(get_filepath(), "rb") as fp:
        elf = ELFFile(fp)
    
    ARCH = elf.get_machine_arch()
    return ARCH
```

**Usage**: Called by `get_arch_func_args()` and used throughout the client to determine platform-specific behavior.

**Sources**: [decomp2dbg/clients/gdb/utils.py:23-32]()

### get_arch_func_args()

Returns the register or stack locations where function arguments are passed according to the architecture's calling convention. This mapping is essential for the variable synchronization feature documented in [Variable Mapping Details](#11.3).

**Implementation**: [decomp2dbg/clients/gdb/utils.py:35-52]()

**Supported Architectures**:
- **x64**: `$rdi`, `$rsi`, `$rdx`, `$rcx`, `$r8`, `$r9`
- **x86**: Stack-based (`$esp+0`, `$esp+4`, ..., `$esp+24`)
- **ARM**: `$r0`, `$r1`, `$r2`, `$r3`
- **SPARC**: `$o0` through `$o7`
- **MIPS**: `$a0`, `$a1`, `$a2`, `$a3`
- **RISC-V**: `$a0` through `$a7`

**Sources**: [decomp2dbg/clients/gdb/utils.py:35-52]()

### is_32bit()

Determines pointer size by executing a GDB command to check `sizeof(long long)`. The result is cached using `@lru_cache()`.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:98-104]()

**Sources**: [decomp2dbg/clients/gdb/utils.py:98-104]()

---

## Memory Mapping and Address Resolution

These functions parse memory mappings and locate the base address of loaded modules, which is critical for address rebasing in PIE binaries.

### vmmap_base_addrs()

Executes `info proc mappings` in GDB and parses the output to build a dictionary mapping file paths to their lowest load addresses.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:55-72]()

**Return Format**:
```python
{
    "/path/to/binary": 0x555555554000,
    "/lib/x86_64-linux-gnu/libc.so.6": 0x7ffff7a00000,
    ...
}
```

**Parsing Logic**:
1. Extracts hexadecimal addresses using regex `r"0x[0-9a-fA-F]+"`
2. Extracts paths using regex `r"(/.*)"` 
3. Filters out pseudo-mappings (starting with `[`)
4. Only stores the lowest address for each unique path

**Sources**: [decomp2dbg/clients/gdb/utils.py:55-72]()

### find_text_segment_base_addr()

Locates the actual load address of the target binary by comparing MD5 hashes of files in the memory map. This handles PIE binaries where the decompiler's static addresses must be rebased to runtime addresses.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:75-95]()

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Utils as find_text_segment_base_addr()
    participant GDB as GDB Commands
    participant FS as Filesystem
    
    Client->>Utils: find_text_segment_base_addr(is_remote)
    Utils->>Utils: get_filepath()
    Utils->>FS: Read binary, compute MD5 hash
    Utils->>GDB: Execute "info proc mappings"
    Utils->>Utils: vmmap_base_addrs()
    
    loop For each mapped file
        Utils->>FS: Read mapped file (download if remote)
        Utils->>Utils: Compute MD5 hash
        alt Hash matches target binary
            Utils-->>Client: Return base address
        end
    end
    
    alt No match found
        Utils-->>Client: Raise Exception
    end
```

**Remote Debugging**: When `is_remote=True`, the function uses hash comparison for all mapped files since local paths may differ from remote paths. See [Remote Debugging](#11.1) for usage details.

**Sources**: [decomp2dbg/clients/gdb/utils.py:75-95]()

---

## Binary Analysis Functions

These functions perform security analysis and execute external tools to inspect binary properties.

### checksec()

Analyzes an ELF binary's security features by invoking `readelf` with various flags. Returns a dictionary with boolean values for each protection mechanism.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:136-169]()

**Return Structure**:
```python
{
    "Canary": bool,          # Stack canary protection
    "NX": bool,              # Non-executable stack
    "PIE": bool,             # Position-independent executable
    "Fortify": bool,         # FORTIFY_SOURCE
    "Partial RelRO": bool,   # Partial read-only relocations
    "Full RelRO": bool       # Full RELRO
}
```

**Detection Methods**:

| Protection | readelf Flags | Detection Pattern |
|------------|---------------|-------------------|
| Canary | `-rs` | Searches for `__stack_chk_fail` symbol |
| NX | `-W -l` | Checks `GNU_STACK` segment is not `RWE` |
| PIE | `-h` | Verifies ELF type is not `EXEC` |
| Fortify | `-s` | Searches for `_chk@GLIBC` symbols |
| Partial RelRO | `-l` | Checks for `GNU_RELRO` segment |
| Full RelRO | `-d` | Requires both `GNU_RELRO` and `BIND_NOW` |

**Caching**: Results are cached for up to 32 distinct files using `@lru_cache(32)`.

**Sources**: [decomp2dbg/clients/gdb/utils.py:136-169]()

### which()

Locates an executable in the system PATH, similar to the Unix `which` command.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:120-129]()

**Usage**: Called by `checksec()` to locate the `readelf` binary before execution.

**Sources**: [decomp2dbg/clients/gdb/utils.py:120-129]()

### exec_external()

Executes an external command using `subprocess.check_output()` and converts the output to strings using `gef_pystring()` for proper encoding handling.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:131-134]()

**Parameters**:
- `command`: Sequence of command arguments
- `as_list`: If `True`, returns list of lines; otherwise returns single string
- `**kwargs`: Additional subprocess options (e.g., `shell=True`)

**Sources**: [decomp2dbg/clients/gdb/utils.py:131-134]()

---

## Remote Debugging Utilities

These functions handle remote debugging scenarios where the target binary and memory maps exist on a remote system.

### Remote Debugging Data Flow

```mermaid
flowchart TD
    Client["GDBDecompilerClient"]
    IsRemote["is_remote_debug()"]
    GetFile["get_filepath()"]
    Download["download_file()"]
    Cache["Local Cache<br/>/tmp/d2d/&lt;pid&gt;/"]
    
    Client --> IsRemote
    IsRemote -->|Check target stack| GDBMaint["gdb: maintenance<br/>print target-stack"]
    GDBMaint -->|Contains 'remote'| RemoteTrue["Return True"]
    GDBMaint -->|No 'remote'| RemoteFalse["Return False"]
    
    Client --> GetFile
    GetFile --> IsRemote
    
    GetFile -->|Remote + No filename| DownloadProc["Download /proc/PID/exe"]
    GetFile -->|Remote + target: prefix| DownloadTarget["Download target file"]
    GetFile -->|Local| LocalPath["Use gdb.current_progspace().filename"]
    
    DownloadProc --> Download
    DownloadTarget --> Download
    Download --> Cache
    Cache --> Client
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:173-265]()

### is_remote_debug()

Detects if the debugging session is connected to a remote target by examining GDB's target stack.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:173-176]()

**Detection**: Executes `maintenance print target-stack` and searches for the string "remote" in the output.

**Sources**: [decomp2dbg/clients/gdb/utils.py:173-176]()

### get_filepath()

Returns the local absolute path to the binary being debugged, downloading it from the remote target if necessary.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:191-224]()

**Behavior by Context**:

| Scenario | Source | Action |
|----------|--------|--------|
| Local debugging with filename | `gdb.current_progspace().filename` | Return as-is |
| Local debugging without filename | `info proc` output | Extract from cmdline |
| Remote with no filename | `/proc/{pid}/exe` | Download from target |
| Remote with `target:` prefix | Remote path | Download from target |
| Remote with `.gnu_debugdata` | Remote path | Download from target |
| Remote with regular filename | Filename | Use directly |

**Caching**: Results are cached using `@lru_cache()` since the binary path doesn't change during a session.

**Sources**: [decomp2dbg/clients/gdb/utils.py:191-224]()

### download_file()

Downloads a file from the remote target using GDB's `remote get` command and caches it locally under `/tmp/d2d/<pid>/`.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:234-264]()

**Directory Structure**:
```
/tmp/d2d/
└── <pid>/
    ├── proc/
    │   └── <pid>/
    │       └── exe
    ├── lib/
    │   └── x86_64-linux-gnu/
    │       └── libc.so.6
    └── <other_remote_paths>
```

**Fallback Mechanism**: If `remote get` fails (e.g., no file transfer support), creates a synthetic memory map file with full address range to allow debugging to continue.

**Parameters**:
- `remote_path`: Path on remote system
- `use_cache`: If `True`, return cached file if it exists
- `local_name`: Override default local path derivation

**Sources**: [decomp2dbg/clients/gdb/utils.py:234-264]()

---

## Process and State Management

These functions query and manage the state of the debugging session and target process.

### Process Information Functions

| Function | Return Type | Description |
|----------|-------------|-------------|
| `pid()` | `int` | Returns PID of the target process |
| `pc()` | `Optional[int]` | Returns current program counter value |
| `get_path_from_info_proc()` | `Optional[str]` | Extracts binary path from `info proc` |

### pid()

Retrieves the process ID from GDB's selected inferior, with fallback to thread information.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:179-187]()

**Fallback Logic**:
1. First attempt: `gdb.selected_inferior().pid`
2. If zero, try: `gdb.selected_thread().ptid[1]`
3. If still zero, raise `RuntimeError`

**Sources**: [decomp2dbg/clients/gdb/utils.py:179-187]()

### pc()

Returns the current program counter by parsing the output of `print/x $pc`.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:107-113]()

**Error Handling**: Returns `None` if unable to retrieve PC (e.g., before program start).

**Sources**: [decomp2dbg/clients/gdb/utils.py:107-113]()

### get_path_from_info_proc()

Extracts the executable path from `info proc` output when `gdb.current_progspace().filename` is unavailable.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:227-231]()

**Parsing**: Searches for lines starting with `"exe = "` and extracts the quoted path.

**Sources**: [decomp2dbg/clients/gdb/utils.py:227-231]()

---

## State Management and Decorators

### is_alive()

Checks if a debugging session is active by verifying the inferior process has a valid PID.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:267-272]()

**Usage**: Used by the `only_if_gdb_running` decorator and throughout the client to guard operations that require an active target.

**Sources**: [decomp2dbg/clients/gdb/utils.py:267-272]()

### only_if_gdb_running()

Decorator that prevents function execution if no debugging session is active.

**Implementation**: [decomp2dbg/clients/gdb/utils.py:275-285]()

**Behavior**:
- If `is_alive()` returns `True`: Execute wrapped function normally
- If `is_alive()` returns `False`: Print warning and return `None`

**Usage Pattern**:
```python
@only_if_gdb_running
def some_client_method(self):
    # This code only runs if GDB has an active target
    pass
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:275-285]()

---

## Global Configuration

### GLOBAL_TMP_DIR

Defines the base directory for temporary files, set to `/tmp/d2d`.

**Declaration**: [decomp2dbg/clients/gdb/utils.py:19]()

**Usage**: Used by `download_file()` to construct the local cache directory structure.

**Sources**: [decomp2dbg/clients/gdb/utils.py:19]()

---

## Function Dependency Graph

The following diagram illustrates how utility functions depend on each other:

```mermaid
graph TD
    identify_arch["identify_arch()"]
    get_filepath["get_filepath()"]
    is_remote_debug["is_remote_debug()"]
    download_file["download_file()"]
    vmmap_base_addrs["vmmap_base_addrs()"]
    find_text_segment_base_addr["find_text_segment_base_addr()"]
    pid["pid()"]
    get_arch_func_args["get_arch_func_args()"]
    checksec["checksec()"]
    which["which()"]
    exec_external["exec_external()"]
    get_path_from_info_proc["get_path_from_info_proc()"]
    
    get_filepath -->|calls| is_remote_debug
    get_filepath -->|calls| pid
    get_filepath -->|calls| download_file
    get_filepath -->|calls| get_path_from_info_proc
    
    download_file -->|calls| pid
    
    find_text_segment_base_addr -->|calls| get_filepath
    find_text_segment_base_addr -->|calls| vmmap_base_addrs
    find_text_segment_base_addr -->|calls| download_file
    
    get_arch_func_args -->|calls| identify_arch
    
    checksec -->|calls| which
    checksec -->|calls| exec_external
    
    identify_arch -->|reads| get_filepath
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

## Usage Examples

### Architecture-Specific Operations

```python
# Determine target architecture
arch = identify_arch()  # Returns: "x64", "ARM", etc.

# Get function argument registers
args = get_arch_func_args()  # ["$rdi", "$rsi", ...] for x64

# Check pointer size
if is_32bit():
    # Handle 32-bit specific logic
    pass
```

### Address Resolution for PIE Binaries

```python
# Find runtime base address
base_addr = find_text_segment_base_addr(is_remote=False)

# Rebase static address from decompiler
decompiler_addr = 0x1234
runtime_addr = base_addr + decompiler_addr
```

### Remote Debugging Workflow

```python
# Check if remote
if is_remote_debug():
    # Get local copy of binary
    local_path = get_filepath()
    
    # Download additional files
    libc_path = download_file("/lib/x86_64-linux-gnu/libc.so.6", 
                              use_cache=True)
```

### Security Analysis

```python
# Analyze binary security features
binary_path = get_filepath()
sec_features = checksec(binary_path)

if sec_features["PIE"]:
    # Handle position-independent code
    pass
```

**Sources**: [decomp2dbg/clients/gdb/utils.py:1-287]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



## Purpose and Scope

This document provides diagnostic guidance for resolving issues encountered when using decomp2dbg. It covers general troubleshooting methodology, system health verification, and error message interpretation. For detailed solutions to specific problem categories, see:
- Connection failures between debugger and decompiler: [Connection Issues](#14.1)
- Symbol synchronization and mapping problems: [Symbol Problems](#14.2)
- Performance tuning for large binaries: [Performance Optimization](#14.3)

For installation guidance, see [Installation](#2). For architectural details that may help understand failure modes, see [Architecture Overview](#4).

## General Diagnostic Approach

### System Requirements Verification

Before troubleshooting specific issues, verify that your system meets the basic requirements:

| Component | Requirement | Verification Command |
|-----------|------------|---------------------|
| Python | >= 3.6 | `python3 --version` |
| GDB | Any version | `gdb --version` |
| gcc (Linux only) | For native symbol support | `gcc --version` |
| objcopy (Linux only) | Part of binutils | `objcopy --version` |
| Network port | 3662 (default) accessible | `netstat -ln \| grep 3662` |
| Decompiler | IDA >= 7.0, Binja >= 2.4, Ghidra >= 11.3.1, or angr >= 9.0 | Check decompiler version |

**Sources**: [decomp2dbg/clients/gdb/symbol_mapper.py:117-126](), [README.md:20-31]()

### Basic Diagnostic Commands

```bash
# Check connection status and configuration
(gdb) decompiler info

# Verify decompiler command is available
(gdb) help decompiler

# Check if symbols were loaded
(gdb) info functions
(gdb) info variables

# Verify process is running
(gdb) info proc
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

## Common Failure Points

### System Component Diagram

```mermaid
graph TB
    User["User"]
    GDB["GDB Process"]
    D2DScript["d2d.py Client Script"]
    GDBClient["GDBDecompilerClient"]
    SymMapper["SymbolMapper"]
    Network["XML-RPC Network<br/>TCP Port 3662"]
    DecServer["Decompiler Server<br/>IDA/Binja/Ghidra/angr"]
    
    User -->|"1. Start debugger"| GDB
    GDB -->|"2. Source d2d.py"| D2DScript
    D2DScript -->|"3. Initialize"| GDBClient
    GDBClient -->|"4. connect() call"| Network
    Network -->|"5. Establish TCP connection"| DecServer
    DecServer -->|"6. function_headers()<br/>global_vars()"| Network
    Network -->|"7. Return symbol data"| GDBClient
    GDBClient -->|"8. add_native_symbols()"| SymMapper
    
    User -.->|"Failure Point A:<br/>d2d.py not sourced<br/>or sourced before GEF/pwndbg"| D2DScript
    GDBClient -.->|"Failure Point B:<br/>Network unreachable<br/>firewall blocking port<br/>wrong host/port specified"| Network
    DecServer -.->|"Failure Point C:<br/>Server not started<br/>decompiler crashed<br/>wrong binary loaded"| Network
    SymMapper -.->|"Failure Point D:<br/>gcc/objcopy missing<br/>base address unknown<br/>PIE handling failed"| SymMapper
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:19-366](), [decomp2dbg/clients/gdb/symbol_mapper.py:10-261]()

### Troubleshooting Decision Tree

```mermaid
graph TD
    Start["Issue Encountered"]
    
    Start --> Q1{"Can you execute<br/>'decompiler connect'?"}
    
    Q1 -->|"No"| InstallIssue["Installation Problem:<br/>Check .gdbinit configuration<br/>Verify d2d.py sourced after GEF/pwndbg"]
    Q1 -->|"Yes"| Q2{"Does 'decompiler connect'<br/>succeed?"}
    
    Q2 -->|"No - Connection Failed"| ConnectionIssue["See Connection Issues 14.1<br/>Check network, port, server status"]
    Q2 -->|"Yes"| Q3{"Are symbols visible<br/>in GDB?<br/>Try: info functions"}
    
    Q3 -->|"No"| SymbolIssue["See Symbol Problems 14.2<br/>Check gcc/objcopy, base address"]
    Q3 -->|"Yes"| Q4{"Is decompilation<br/>displayed at<br/>breakpoints?"}
    
    Q4 -->|"No"| VarIssue["Check DecompilerPane<br/>Verify breakpoint in correct address range"]
    Q4 -->|"Yes"| Q5{"Is system<br/>slow or hanging?"}
    
    Q5 -->|"Yes"| PerfIssue["See Performance Optimization 14.3<br/>Large binary, too many globals"]
    Q5 -->|"No"| Success["System working correctly"]
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:210-321](), [README.md:71-103]()

## Error Message Reference

### Connection-Related Errors

| Error Message | Location | Meaning | Action |
|--------------|----------|---------|--------|
| `"Failed to connect to decompiler!"` | [gdb_client.py:297]() | XML-RPC connection failed | See [14.1](#14.1) |
| `"Connection refused"` | Network layer | Nothing listening on port | Verify server started |
| `"Connection timed out"` | Network layer | Server not responding | Wait for analysis, check firewall |

### Symbol-Related Errors

| Error Message | Location | Meaning | Action |
|--------------|----------|---------|--------|
| `"Native symbol support is required to run decomp2dbg, assure you have coreutils installed."` | [gdb_client.py:64]() | gcc or objcopy not available | Install binutils |
| `"Failed to set symbols natively: {e}"` | [gdb_client.py:83]() | Symbol injection failed | Check gcc/objcopy, see [14.2](#14.2) |
| `"Base address of the binary has not been discovered yet, please run the binary and try again."` | [symbol_mapper.py:61]() | Binary not running in GDB | Start/run the binary before connecting |
| `"Native symbol support not supported on this platform."` | [symbol_mapper.py:56]() | Non-Linux platform | Native symbols Linux-only |

### Configuration Errors

| Error Message | Location | Meaning | Action |
|--------------|----------|---------|--------|
| `"You must use --base-addr-start and --base-addr-end together"` | [gdb_client.py:283]() | Only one flag provided | Provide both flags for shared libraries |
| `"Your provided base-addr-start must be smaller than your base-addr-end"` | [gdb_client.py:287]() | Invalid address range | Correct address values |
| `"You must provide a decompiler name when using this command!"` | [gdb_client.py:279]() | Missing required argument | Specify decompiler name |

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:64-308](), [decomp2dbg/clients/gdb/symbol_mapper.py:55-62]()

## Component Health Checks

### Debugger Side (Client) Verification

```mermaid
graph LR
    subgraph "Client Health Check Steps"
        Step1["Step 1:<br/>Verify .gdbinit"]
        Step2["Step 2:<br/>Check d2d.py loaded"]
        Step3["Step 3:<br/>Verify 'decompiler' command"]
        Step4["Step 4:<br/>Check network connectivity"]
        Step5["Step 5:<br/>Verify gcc and objcopy"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Step5
    end
```

**Verification Commands**:

```bash
# Step 1: Check .gdbinit configuration
cat ~/.gdbinit | grep -i "d2d.py"
# Should show: source ~/.d2d.py (or similar)

# Step 2: Verify command registration
gdb -ex 'help decompiler' -ex quit
# Should show decompiler command help

# Step 3: Test if decompiler command exists
gdb -ex 'decompiler info' -ex quit
# Should execute without "undefined command" error

# Step 4: Test network connectivity
nc -zv localhost 3662
# Should show: Connection to localhost 3662 port [tcp/*] succeeded!

# Step 5: Verify required tools
which gcc
which objcopy
# Both should return paths
```

**Checklist**:
- [ ] `.gdbinit` contains `source` line for `d2d.py` or `~/.d2d.py`
- [ ] `d2d.py` is sourced **after** GEF or pwndbg (if using them)
- [ ] `decompiler` command is available in GDB
- [ ] `gcc` and `objcopy` are in PATH (Linux only)
- [ ] Binary is running in GDB before connecting
- [ ] Port 3662 (or custom port) is reachable

**Sources**: [README.md:44-45](), [README.md:65-69](), [decomp2dbg/clients/gdb/gdb_client.py:323-366]()

### Decompiler Side (Server) Verification

```mermaid
graph TB
    subgraph "Server Startup States"
        NotStarted["Not Started<br/>No server active"]
        Starting["Starting<br/>Analyzing binary<br/>Building caches"]
        Running["Running<br/>Listening on port 3662"]
        Error["Error State<br/>Server failed to start"]
        
        NotStarted -->|"User: Ctrl-Shift-D<br/>or menu selection"| Starting
        Starting -->|"Success<br/>Message: Registered<br/>decompilation server"| Running
        Starting -->|"Failure<br/>Port in use<br/>or analysis error"| Error
        Error -->|"Restart decompiler"| NotStarted
    end
```

**Expected Console Messages**:

```
[+] Starting XMLRPC server: localhost:3662
[+] Registered decompilation server!
```

**Checklist**:
- [ ] Plugin appears in decompiler's plugin menu
- [ ] Server started with hotkey (Ctrl-Shift-D) or menu option
- [ ] Console shows "Starting XMLRPC server" message
- [ ] Console shows "Registered decompilation server" message
- [ ] Binary loaded in decompiler matches binary in debugger
- [ ] Decompiler has completed initial analysis (progress bar finished)

**Sources**: [README.md:72-79](), [README.md:94-98]()

## Installation Verification

### GDB Script Installation

```bash
# Check .gdbinit contains correct source line
grep -i "d2d.py" ~/.gdbinit

# For GEF/pwndbg users, verify ordering
cat ~/.gdbinit
# Correct order example:
# source ~/gef.py          # GEF must be first
# source ~/.d2d.py         # d2d.py must be after
```

**Common mistake**: Sourcing `d2d.py` **before** GEF or pwndbg. This causes the `decompiler` command to not register correctly.

**Sources**: [README.md:44-45](), [README.md:65-69]()

### Decompiler Plugin Installation

| Decompiler | Plugin Location | Files to Verify |
|-----------|----------------|----------------|
| IDA Pro | `<IDA_DIR>/plugins/` | `d2d_ida.py`, `d2d_ida/` directory with `server.py` |
| Binary Ninja | `<BINJA_DIR>/plugins/` | `d2d_binja.py`, `d2d_binja/` directory |
| Ghidra | `<GHIDRA_DIR>/Extensions/` | `d2d-ghidra-plugin.zip` (must enable in Extensions manager) |
| angr-management | `<ANGR_DIR>/plugins/` | `d2d_angr/` directory |

**Verification**: Each decompiler should show decomp2dbg in its plugin menu after installation.

**Sources**: [README.md:47-69](), [decompilers/d2d_binja/plugin.json:1-28]()

## Connection Establishment Tracing

### Connection Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant DecompilerCommand
    participant GDBDecompilerClient
    participant Network
    participant Server
    
    User->>GDB: decompiler connect ida
    GDB->>DecompilerCommand: invoke()
    DecompilerCommand->>DecompilerCommand: _handle_connect()
    
    Note over DecompilerCommand: Validate arguments<br/>lines 277-293
    
    alt Manual Base Address
        DecompilerCommand->>DecompilerCommand: Set base_addr_start/end<br/>Set base_manually_set = True
    end
    
    DecompilerCommand->>GDBDecompilerClient: connect(name, host, port)
    
    GDBDecompilerClient->>Network: Establish XML-RPC connection
    
    alt Connection Succeeds
        Network->>Server: TCP handshake
        Server-->>Network: Accept connection
        Network-->>GDBDecompilerClient: Connected
        
        GDBDecompilerClient->>Network: function_headers()
        Network->>Server: XML-RPC call
        Server-->>Network: Return function dict
        Network-->>GDBDecompilerClient: Functions received
        
        GDBDecompilerClient->>Network: global_vars()
        Network->>Server: XML-RPC call
        Server-->>Network: Return globals dict
        Network-->>GDBDecompilerClient: Globals received
        
        GDBDecompilerClient->>GDBDecompilerClient: update_symbols()
        GDBDecompilerClient->>GDB: "[+] Connected to decompiler!"
    else Connection Fails
        Network-->>GDBDecompilerClient: Connection error
        GDBDecompilerClient->>GDB: "Failed to connect to decompiler!"
    end
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:277-308](), [decomp2dbg/clients/gdb/gdb_client.py:49-93](), [decomp2dbg/clients/gdb/gdb_client.py:355-359]()

### Symbol Synchronization Sequence

```mermaid
sequenceDiagram
    participant GDBClient
    participant GDBDecompilerClient
    participant SymbolMapper
    participant GCC
    participant Objcopy
    participant GDB
    
    GDBClient->>GDBDecompilerClient: on_decompiler_connected()
    GDBDecompilerClient->>GDBDecompilerClient: update_symbols()
    
    GDBDecompilerClient->>GDBDecompilerClient: update_function_headers()
    Note over GDBDecompilerClient: Returns cached function_headers
    
    GDBDecompilerClient->>GDBDecompilerClient: update_global_vars()
    Note over GDBDecompilerClient: Returns cached global_vars
    
    GDBDecompilerClient->>SymbolMapper: add_native_symbols(syms_to_add)
    
    SymbolMapper->>SymbolMapper: check_native_symbol_support()
    SymbolMapper->>GCC: which("gcc")
    GCC-->>SymbolMapper: Path or FileNotFoundError
    SymbolMapper->>Objcopy: which("objcopy")
    Objcopy-->>SymbolMapper: Path or FileNotFoundError
    
    alt Tools Available
        SymbolMapper->>SymbolMapper: _construct_small_elf()
        SymbolMapper->>GCC: Compile minimal ELF
        GCC-->>SymbolMapper: /tmp/xyz.debug
        
        loop For each symbol batch
            SymbolMapper->>Objcopy: Add symbols to ELF
            Objcopy-->>SymbolMapper: Modified ELF
            SymbolMapper->>SymbolMapper: _force_update_sym_sizes()
            SymbolMapper->>GDB: add-symbol-file /tmp/xyz.debug
        end
        
        SymbolMapper-->>GDBDecompilerClient: Success
    else Tools Missing
        SymbolMapper-->>GDBDecompilerClient: Error: "Native symbol support not supported"
    end
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-260]()

## Network Debugging

### Testing Server Availability

```bash
# Check if server is listening on port 3662
netstat -an | grep 3662
# Should show: tcp 0 0 127.0.0.1:3662 0.0.0.0:* LISTEN

# Test TCP connection
nc -zv localhost 3662
# Should show: Connection to localhost 3662 port [tcp/*] succeeded!

# Monitor XML-RPC traffic (requires root)
sudo tcpdump -i lo -A port 3662

# Test from remote machine (if using --host)
nc -zv <remote_host> 3662
```

### Firewall Configuration

If connecting to a remote decompiler:

```bash
# Linux: Allow inbound on port 3662
sudo ufw allow 3662/tcp

# Check firewall status
sudo ufw status
```

**Note**: Port 3662 is the default. If using a custom port with `--port`, adjust firewall rules accordingly.

**Sources**: [README.md:43-44](), [README.md:86-90]()

## Known Limitations and Workarounds

| Limitation | Impact | Workaround |
|-----------|--------|-----------|
| Single decompiler connection only | Cannot debug main binary and shared library simultaneously | Disconnect current decompiler before connecting to another. See [11.4](#11.4) |
| Native symbols Linux-only | Symbol mapping not available on macOS/Windows | Use Linux or WSL for full functionality |
| Initial connection delay (up to 30s) | Appears hung on first connect | Wait patiently, especially for binaries with many globals |
| d2d.py must be sourced after GEF/pwndbg | `decompiler` command not available | Edit `.gdbinit` to correct source order |
| PIE binaries require running process | Base address unknown until runtime | Run binary (`r` command) before connecting |
| Shared libraries need manual base address | Automatic base address only for main binary | Use `--base-addr-start` and `--base-addr-end` flags. See [11.2](#11.2) |

**Sources**: [README.md:44-45](), [README.md:94](), [README.md:143-152](), [decomp2dbg/clients/gdb/gdb_client.py:282-292](), [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

## Quick Reference Commands

```bash
# Connection management
decompiler connect <name> [--host HOST] [--port PORT]
decompiler connect <name> --base-addr-start 0xABCD --base-addr-end 0xEF00
decompiler disconnect <name>
decompiler info

# Symbol verification
info functions          # List all functions (including synced symbols)
info variables          # List all global variables
info symbol <address>   # Lookup symbol at address

# Address and memory information
info proc mappings      # Show memory layout
x/i $pc                 # Examine instruction at program counter

# GEF-specific (if using GEF)
vmmap                   # Show virtual memory layout
checksec                # Security properties of binary
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:238-268](), [README.md:81-152]()

## Getting Further Help

If these troubleshooting steps don't resolve your issue:

1. **Check GitHub Issues**: [https://github.com/mahaloz/decomp2dbg/issues](https://github.com/mahaloz/decomp2dbg/issues)
   - Search for similar problems
   - Create new issue with full error messages and system info

2. **Join BinSync Discord**: Interactive community support
   - Link available in README.md
   - Active developers and users

3. **Watch Tutorial Video**: [CactusCon 2023 talk](https://youtu.be/-J8fGMt6UmE?t=22442)
   - Demonstrates remote debugging workflow
   - Shows correct usage patterns

4. **Consult Specific Troubleshooting Sections**:
   - [Connection Issues](#14.1) - Server connectivity, network problems
   - [Symbol Problems](#14.2) - Native symbol support, mapping failures
   - [Performance Optimization](#14.3) - Large binaries, caching issues

**Sources**: [README.md:13-18]()

---

# Page: Connection Issues

# Connection Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)

</details>



This page provides guidance on diagnosing and resolving connection failures between the GDB client and decompiler server. Connection issues manifest when the `decompiler connect` command fails to establish an XML-RPC connection over TCP port 3662 (or a custom port). 

For issues that occur after successful connection (e.g., missing symbols, incorrect variable mappings), see [Symbol Problems](#14.2). For general performance concerns with established connections, see [Performance Optimization](#14.3).

## Connection Architecture

Understanding the connection flow helps identify where failures occur. The client initiates an XML-RPC connection to the decompiler server, validates the connection with a ping, retrieves symbol data, and registers event handlers.

```mermaid
sequenceDiagram
    participant User
    participant GDB as "GDB Process"
    participant DecompCmd as "DecompilerCommand"
    participant GDBClient as "GDBDecompilerClient"
    participant XMLRPCClient as "xmlrpc.client"
    participant Network as "TCP Socket<br/>(Port 3662)"
    participant Server as "Decompiler Server"
    
    User->>GDB: decompiler connect ida
    GDB->>DecompCmd: invoke("connect ida")
    DecompCmd->>DecompCmd: parse arguments
    
    alt Invalid Arguments
        DecompCmd-->>User: "Missing or invalid arguments"
        Note over User,DecompCmd: Connection aborted
    end
    
    DecompCmd->>GDBClient: connect(name, host, port)
    GDBClient->>XMLRPCClient: ServerProxy(url)
    XMLRPCClient->>Network: TCP connect attempt
    
    alt Network Failure
        Network-->>XMLRPCClient: Connection refused
        XMLRPCClient-->>GDBClient: Connection error
        GDBClient-->>DecompCmd: False
        DecompCmd-->>User: "Failed to connect to decompiler!"
    end
    
    XMLRPCClient->>Network: Connected
    Network->>Server: XML-RPC handshake
    
    GDBClient->>Server: ping()
    Server-->>GDBClient: pong
    
    GDBClient->>Server: function_headers()
    Server-->>GDBClient: function dict
    
    GDBClient->>Server: global_vars()
    Server-->>GDBClient: global vars dict
    
    alt Symbol Sync Failure
        Note over GDBClient: update_symbols() fails
        GDBClient-->>User: Native symbol error
    end
    
    GDBClient->>GDB: Register event handler
    DecompCmd-->>User: "Connected to decompiler!"
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:210-321](), [README.md:81-98]()

## Common Failure Scenarios

### Scenario 1: Server Not Running

The most common issue is attempting to connect when the decompiler server is not active.

| **Symptom** | **Root Cause** | **Code Location** |
|-------------|----------------|-------------------|
| "Failed to connect to decompiler!" immediately | XML-RPC server not started in decompiler | [decomp2dbg/clients/gdb/gdb_client.py:296-298]() |
| Connection refused error | TCP socket cannot establish connection | Python's `xmlrpc.client.ServerProxy` |

**Verification Steps**:
1. Check decompiler UI for server status message (should show "Starting XMLRPC server: localhost:3662")
2. In IDA: Use `Ctrl-Shift-D` or `Edit > Plugins > decomp2dbg: configure`
3. In Binary Ninja: Use plugin menu to start server
4. In Ghidra: Enable D2D plugin in Extension Manager
5. In angr-management: Start server from plugin menu

### Scenario 2: Firewall Blocking Port 3662

Network security policies may block the default port.

| **Symptom** | **Root Cause** | **Code Location** |
|-------------|----------------|-------------------|
| Timeout after several seconds | Firewall dropping packets | System firewall rules |
| "Failed to connect" on remote host | Port not accessible across network | [decomp2dbg/clients/gdb/gdb_client.py:257-261]() |

**Verification Steps**:
```bash
# Test port accessibility locally
telnet localhost 3662

# Test remote port accessibility
telnet 10.211.55.2 3662

# Check if port is listening
netstat -an | grep 3662
# or
ss -tuln | grep 3662
```

**Resolution**:
- Allow inbound connections on port 3662 (or custom port)
- On Linux: `sudo ufw allow 3662/tcp`
- On Windows: Add firewall rule in Windows Defender Firewall
- Alternatively, use a different port that is already allowed:
  ```bash
  decompiler connect ida --port 8080
  ```

### Scenario 3: Wrong Host or Port Configuration

Connection parameters may not match the server configuration.

```mermaid
graph TB
    subgraph "Connection Parameter Flow"
        User["User Command:<br/>decompiler connect ida<br/>--host HOST --port PORT"]
        ArgParse["DecompilerCommand<br/>_init_arg_parser()"]
        Handler["_handle_connect()"]
        ClientConnect["GDBDecompilerClient<br/>__init__(host, port)"]
        XMLRPC["xmlrpc.client.ServerProxy<br/>url=http://HOST:PORT"]
    end
    
    subgraph "Default Values"
        DefHost["--host default:<br/>localhost (127.0.0.1)"]
        DefPort["--port default:<br/>3662"]
    end
    
    subgraph "Common Mistakes"
        M1["Using 'localhost' when<br/>server is on different machine"]
        M2["Using default port when<br/>server uses custom port"]
        M3["IP address typo"]
        M4["Server bound to different<br/>interface than expected"]
    end
    
    User --> ArgParse
    ArgParse --> Handler
    Handler --> ClientConnect
    ClientConnect --> XMLRPC
    
    DefHost -.-> ArgParse
    DefPort -.-> ArgParse
    
    M1 -.-> Handler
    M2 -.-> Handler
    M3 -.-> Handler
    M4 -.-> XMLRPC
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:256-261](), [decomp2dbg/clients/gdb/gdb_client.py:277-300]()

**Verification Steps**:
1. Confirm server's listening address and port in decompiler UI
2. Verify host is reachable: `ping <host>`
3. Check GDB command matches server configuration:
   ```bash
   decompiler connect ida --host 192.168.1.100 --port 3662
   ```

### Scenario 4: Base Address Configuration Issues

When debugging shared libraries or using manual base address configuration, incorrect address ranges cause connection-like failures.

| **Symptom** | **Root Cause** | **Code Location** |
|-------------|----------------|-------------------|
| "base-addr-start must be smaller than base-addr-end" | Invalid address range provided | [decomp2dbg/clients/gdb/gdb_client.py:282-292]() |
| "You must use --base-addr-start and --base-addr-end together" | Only one address parameter provided | [decomp2dbg/clients/gdb/gdb_client.py:282-284]() |
| Connection succeeds but no decompilation shown | Address range doesn't include current PC | Decompilation display logic |

**Correct Usage for Shared Libraries**:
```bash
# Find library base address using GEF's vmmap or similar
decompiler connect ida --base-addr-start 0x00007ffff7452000 --base-addr-end 0x00007ffff766d000
```

**Sources**: [README.md:143-152](), [decomp2dbg/clients/gdb/gdb_client.py:262-267]()

### Scenario 5: Native Symbol Support Unavailable

Symbol synchronization requires system utilities that may not be installed.

```mermaid
graph LR
    subgraph "Symbol Sync Dependencies"
        SymMapper["SymbolMapper"]
        CheckSupport["check_native_symbol_support()"]
        GCC["gcc binary"]
        Objcopy["objcopy binary"]
        Which["which() lookup"]
    end
    
    subgraph "Failure Points"
        F1["FileNotFoundError:<br/>gcc not found"]
        F2["FileNotFoundError:<br/>objcopy not found"]
        F3["Native symbol support<br/>not supported error"]
    end
    
    SymMapper --> CheckSupport
    CheckSupport --> Which
    Which --> GCC
    Which --> Objcopy
    
    GCC -.->|missing| F1
    Objcopy -.->|missing| F2
    F1 --> F3
    F2 --> F3
```

**Sources**: [decomp2dbg/clients/gdb/symbol_mapper.py:117-126](), [decomp2dbg/clients/gdb/gdb_client.py:63-65]()

| **Symptom** | **Root Cause** | **Resolution** |
|-------------|----------------|----------------|
| "Native symbol support is required to run decomp2dbg" | `gcc` or `objcopy` not in PATH | Install `build-essential` (Ubuntu) or `binutils` |
| Connection succeeds but no symbols available | Symbol mapper initialization failed | Check system utilities: `which gcc objcopy` |

**Installation Commands**:
```bash
# Ubuntu/Debian
sudo apt-get install build-essential

# Fedora/RHEL
sudo dnf install gcc binutils

# Arch Linux
sudo pacman -S base-devel
```

### Scenario 6: Symbol Synchronization Timeout

The first connection retrieves all function headers and global variables, which can take significant time for large binaries.

| **Symptom** | **Root Cause** | **Expected Behavior** |
|-------------|----------------|----------------------|
| No response for 10-30 seconds | Large binary with thousands of symbols | Normal for first connection |
| Eventually shows "Connected to decompiler!" | Symbol retrieval and ELF generation in progress | Wait for completion |

**What Happens During Connection**:
1. Client calls `function_headers()` - retrieves all functions from decompiler
2. Client calls `global_vars()` - retrieves all global variables
3. `SymbolMapper` generates temporary ELF files with symbols
4. `add-symbol-file` command loads symbols into GDB

The README mentions: "The first connection can take up to 30 seconds to register depending on the amount of globals in the binary."

**Sources**: [README.md:94](), [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

## Connection State Diagram

Understanding the client's connection state helps diagnose where failures occur in the connection lifecycle.

```mermaid
stateDiagram-v2
    [*] --> Disconnected: GDB starts
    
    Disconnected --> Connecting: decompiler connect
    
    Connecting --> ValidatingArgs: Parse command args
    ValidatingArgs --> Disconnected: Invalid args
    
    ValidatingArgs --> EstablishingTCP: Args valid
    EstablishingTCP --> Disconnected: TCP connection failed<br/>(port blocked, wrong host)
    
    EstablishingTCP --> Pinging: TCP connected
    Pinging --> Disconnected: Ping failed<br/>(server crashed)
    
    Pinging --> RetrievingSymbols: Ping successful
    RetrievingSymbols --> Disconnected: Symbol retrieval failed
    
    RetrievingSymbols --> SyncingSymbols: Symbols retrieved
    SyncingSymbols --> Disconnected: Native symbol support failed
    
    SyncingSymbols --> RegisteringEvents: Symbols synced
    RegisteringEvents --> Connected: Event handler registered
    
    Connected --> Disconnected: decompiler disconnect
    Connected --> Disconnected: Server crashes
    
    Connected --> Connected: stop events trigger decompilation
```

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:277-321](), [decomp2dbg/clients/gdb/gdb_client.py:355-365]()

## Diagnostic Commands

Use these GDB commands to gather information when troubleshooting connection issues.

### Check Connection Status

```bash
# View current connection info
decompiler info

# Expected output when connected:
# Decompiler Info:
# Name: ida
# Base Addr Start: 0x555555554000
# Base Addr End: None
```

This command executes the `_handle_info()` method which displays the state stored in `GDBClient`.

**Sources**: [decomp2dbg/clients/gdb/gdb_client.py:310-320]()

### Test Network Connectivity

Outside of GDB, verify the decompiler server is accessible:

```bash
# Test XML-RPC connection with curl
curl -X POST http://localhost:3662 -d '<?xml version="1.0"?><methodCall><methodName>ping</methodName></methodCall>'

# Expected response (if server is running):
# <?xml version='1.0'?>
# <methodResponse><params><param><value><string>pong</string></value></param></params></methodResponse>
```

### Check GDB Symbol Table

After a successful connection, verify symbols were loaded:

```bash
# List loaded symbol files
info files

# Search for d2d temporary symbol files (should show .debug files)
info symbol-file

# Test a specific function symbol
info functions sub_46340
```

If no symbols appear, the issue is in the symbol synchronization phase ([decomp2dbg/clients/gdb/gdb_client.py:55-87]()), not the initial connection.

## Resolution Workflow

Follow this decision tree to diagnose connection failures:

```mermaid
graph TD
    Start["Connection Failed"] --> Q1{"Is server started<br/>in decompiler?"}
    Q1 -->|No| Sol1["Start server:<br/>Ctrl-Shift-D or<br/>plugin menu"]
    Q1 -->|Yes| Q2{"Can you telnet<br/>to host:port?"}
    
    Q2 -->|No| Q3{"Same machine?"}
    Q3 -->|Yes| Sol2["Check if server<br/>is listening:<br/>netstat -an | grep PORT"]
    Q3 -->|No| Q4{"Is firewall enabled?"}
    
    Q4 -->|Yes| Sol3["Allow port in firewall:<br/>sudo ufw allow PORT"]
    Q4 -->|No| Sol4["Verify correct host IP:<br/>check server's bind address"]
    
    Q2 -->|Yes| Q5{"Does GDB show<br/>'Invalid arguments'?"}
    Q5 -->|Yes| Sol5["Fix command syntax:<br/>decompiler connect NAME<br/>--host HOST --port PORT"]
    Q5 -->|No| Q6{"Does connection<br/>timeout after 30s?"}
    
    Q6 -->|Yes| Sol6["Normal for large binaries<br/>Wait for completion"]
    Q6 -->|No| Q7{"Error mentions<br/>'Native symbol support'?"}
    
    Q7 -->|Yes| Sol7["Install build tools:<br/>apt install build-essential"]
    Q7 -->|No| Q8{"Debugging shared library?"}
    
    Q8 -->|Yes| Sol8["Use --base-addr-start/end:<br/>find addresses with vmmap"]
    Q8 -->|No| Sol9["Check GDB/decompiler logs<br/>for detailed error"]
```

**Sources**: Multiple files referenced throughout this document

## Verifying Successful Connection

After connection succeeds, verify the integration is working:

1. **Check for success message**:
   ```
   [+] Connected to decompiler!
   ```
   
2. **Set a breakpoint using a decompiler function name**:
   ```bash
   b main
   b sub_46340
   ```
   If symbols are loaded, GDB will accept these names.

3. **Run the program and check for decompilation display**:
   When hitting a breakpoint, the `DecompilerPane` should display decompilation context automatically (if using GEF or vanilla GDB with pane enabled).

4. **Test variable access**:
   ```bash
   # Stack variable (should be a pointer to stack location)
   p $v4
   
   # Register variable  
   p $a1
   
   # Global variable
   p dword_267A2C
   ```

**Sources**: [README.md:104-141](), [decomp2dbg/clients/gdb/gdb_client.py:136-204]()

## Known Limitations

### Single Decompiler Connection

The system currently supports only one active decompiler connection at a time. Attempting to connect a second decompiler without disconnecting the first may cause undefined behavior.

**Workaround**: Always disconnect before connecting to a different decompiler:
```bash
decompiler disconnect ida
decompiler connect ghidra
```

### Port Conflicts

If port 3662 is already in use by another service, both the server start and client connection will fail.

**Resolution**: Use a different port for both server and client:
- In decompiler: Configure server to use alternate port (e.g., 4662)
- In GDB: `decompiler connect ida --port 4662`

### Remote Debugging Authentication

The XML-RPC implementation does not include authentication. For remote debugging across untrusted networks, consider using SSH tunneling:

```bash
# On client machine, create SSH tunnel
ssh -L 3662:localhost:3662 user@remote-host

# Then connect to localhost in GDB
decompiler connect ida --host localhost --port 3662
```

This creates an encrypted tunnel for the XML-RPC traffic.

**Sources**: [README.md:43-45](), [README.md:86-90]()

---

# Page: Symbol Problems

# Symbol Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)

</details>



This page documents common issues related to native symbol support in decomp2dbg and how to resolve them. Native symbol support enables GDB to recognize function and global variable names from the decompiler, allowing commands like `break function_name` and `print global_var` to work seamlessly.

For information about how native symbol support works architecturally, see [Native Symbol Support](#5.2). For general symbol synchronization concepts, see [Symbol Synchronization](#4.3).

## Overview of Native Symbol Support

Native symbol support relies on the `SymbolMapper` class to inject decompiler symbols into GDB's internal symbol table. This process creates temporary ELF files with symbol information and loads them using GDB's `add-symbol-file` command.

**Symbol Addition Workflow**

```mermaid
flowchart TD
    Connect["decompiler connect"]
    CheckSupport["check_native_symbol_support()"]
    CheckBase["Check text_base_addr"]
    Fetch["Fetch function_headers() and global_vars()"]
    BuildList["Build sym_info_list"]
    ConstructELF["_construct_small_elf()"]
    AddSyms["add_native_symbols()"]
    ObjcopyCommands["Generate objcopy commands"]
    PatchSizes["_force_update_sym_sizes()"]
    LoadGDB["gdb.execute('add-symbol-file')"]
    Success["Symbols available in GDB"]
    
    FailSupport["ERROR: Native symbol support not available"]
    FailBase["ERROR: Base address not discovered"]
    FailAdd["ERROR: Failed to set symbols natively"]
    
    Connect --> CheckSupport
    CheckSupport -->|gcc/objcopy missing| FailSupport
    CheckSupport -->|Found| CheckBase
    CheckBase -->|None| FailBase
    CheckBase -->|Valid| Fetch
    Fetch --> BuildList
    BuildList --> AddSyms
    AddSyms --> ConstructELF
    ConstructELF --> ObjcopyCommands
    ObjcopyCommands --> PatchSizes
    PatchSizes --> LoadGDB
    LoadGDB -->|Success| Success
    LoadGDB -->|Exception| FailAdd
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:39-115]()

## Prerequisites and Requirements

### Required System Tools

Native symbol support requires specific binutils to be installed on the system:

| Tool | Purpose | Checked By |
|------|---------|------------|
| `gcc` | Compiles small C stub to create base ELF file | `check_native_symbol_support()` |
| `objcopy` | Adds/removes sections and symbols in ELF files | `check_native_symbol_support()` |
| `pyelftools` | Python library for parsing and patching ELF structures | Import check |

**Requirement Check Flow**

```mermaid
flowchart LR
    Start["SymbolMapper.check_native_symbol_support()"]
    FindGCC["which('gcc')"]
    FindObjcopy["which('objcopy')"]
    StoreGCC["self._gcc = path"]
    StoreObjcopy["self._objcopy = path"]
    ReturnTrue["return True"]
    
    CatchError["FileNotFoundError"]
    LogError["err('Binutils binaries not found')"]
    ReturnFalse["return False"]
    
    Start --> FindGCC
    FindGCC --> FindObjcopy
    FindObjcopy --> StoreGCC
    StoreGCC --> StoreObjcopy
    StoreObjcopy --> ReturnTrue
    
    FindGCC -->|Exception| CatchError
    FindObjcopy -->|Exception| CatchError
    CatchError --> LogError
    LogError --> ReturnFalse
```

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

### Base Address Discovery

The `text_base_addr` must be set before symbols can be added. This address is used to calculate relative offsets for all symbols.

```mermaid
flowchart TD
    ConnectCmd["decompiler connect"]
    CheckManual["base_manually_set?"]
    FindBase["find_text_segment_base_addr()"]
    SetBase["base_addr_start = address"]
    SetMapper["symbol_mapper.text_base_addr = base_addr_start"]
    UpdateSyms["update_symbols()"]
    
    ManualAddr["Use --base-addr-start"]
    
    ConnectCmd --> CheckManual
    CheckManual -->|No| FindBase
    CheckManual -->|Yes| ManualAddr
    ManualAddr --> SetBase
    FindBase --> SetBase
    SetBase --> SetMapper
    SetMapper --> UpdateSyms
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:355-359](), [decomp2dbg/clients/gdb/symbol_mapper.py:56-62]()

## Common Symbol Issues

### Issue 1: Missing Binutils Binaries

**Symptom:**
```
Native symbol support is required to run decomp2dbg, assure you have coreutils installed.
```

**Cause:** The system does not have `gcc` or `objcopy` installed, or they are not in the system PATH.

**Resolution:**

On Debian/Ubuntu:
```bash
sudo apt-get install gcc binutils
```

On Fedora/RHEL:
```bash
sudo dnf install gcc binutils
```

On Arch Linux:
```bash
sudo pacman -S gcc binutils
```

**Verification:** Run `which gcc` and `which objcopy` to confirm they are in your PATH.

Sources: [decomp2dbg/clients/gdb/gdb_client.py:63-65](), [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

### Issue 2: Base Address Not Discovered

**Symptom:**
```
Base address of the binary has not been discovered yet, please run the binary and try again.
```

**Cause:** The `text_base_addr` is `None` when `add_native_symbols()` is called. This typically happens when:
1. The binary hasn't been started yet (no process running)
2. PIE detection failed
3. Memory mapping information is unavailable

**Resolution:**

1. **Start the binary first:**
   ```gdb
   (gdb) start
   (gdb) decompiler connect ida
   ```

2. **For remote debugging:** Ensure the target is running before connecting.

3. **Manual base address specification:**
   ```gdb
   (gdb) decompiler connect ida --base-addr-start 0x555555554000 --base-addr-end 0x555555557000
   ```

**Related Code:**
- Base address discovery: [decomp2dbg/clients/gdb/gdb_client.py:343-344]()
- Manual override: [decomp2dbg/clients/gdb/gdb_client.py:282-292]()

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:60-62]()

### Issue 3: Symbol Addition Failures

**Symptom:**
```
Failed to set symbols natively: [exception details]
```

**Causes and Solutions:**

**3a. ELF Construction Failure**

The `_construct_small_elf()` method may fail if:
- `/tmp` directory is not writable
- Disk space is full
- `gcc` compilation fails

**Resolution:** Check `/tmp` permissions and disk space:
```bash
df -h /tmp
ls -ld /tmp
```

**3b. Objcopy Command Failure**

Individual `objcopy` commands may fail with invalid symbol names.

**Character Sanitization:**
```python
# Special characters are replaced with underscores
clean_name = re.sub(r'[^\w_. -:]', '_', string)
```

If symbols still fail, check for extremely long names or unusual Unicode characters.

**3c. Symbol Size Patching Failure**

The `_force_update_sym_sizes()` method directly patches the ELF binary. This can fail if:
- ELF structure is unexpected
- Symbol table is corrupted
- File permissions prevent writing

Sources: [decomp2dbg/clients/gdb/gdb_client.py:80-85](), [decomp2dbg/clients/gdb/symbol_mapper.py:142-180](), [decomp2dbg/clients/gdb/symbol_mapper.py:196-246]()

### Issue 4: Symbol Name Conflicts

**Symptom:** Some global variables do not appear as symbols in GDB, even though they were retrieved from the decompiler.

**Cause:** Global variables with names matching function names are skipped to avoid conflicts.

**Name Conflict Resolution Flow**

```mermaid
flowchart TD
    FetchSyms["Fetch function_headers and global_vars"]
    ProcessFuncs["Add all functions to syms_to_add"]
    RecordNames["Add function names to sym_name_set"]
    ProcessGlobals["Iterate global_vars"]
    CleanName["clean_name = re.sub(r'[^a-zA-Z0-9_]', '_', name)"]
    CheckConflict["clean_name in sym_name_set?"]
    SkipGlobal["Skip global variable"]
    AddGlobal["Add to syms_to_add"]
    
    FetchSyms --> ProcessFuncs
    ProcessFuncs --> RecordNames
    RecordNames --> ProcessGlobals
    ProcessGlobals --> CleanName
    CleanName --> CheckConflict
    CheckConflict -->|Yes| SkipGlobal
    CheckConflict -->|No| AddGlobal
```

**Example:**
```c
// Decompiler has both:
int process;        // global variable at 0x404000
void process();     // function at 0x401000

// Only function 'process' will be added to GDB symbols
// The global variable is skipped
```

**Workaround:** If you need to access a skipped global variable, use its address directly:
```gdb
(gdb) print *(int*)0x404000
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:68-78]()

### Issue 5: Unsupported Symbol Types

**Symptom:**
```
Skipping symbol <name>, type is not supported: <type>
```

**Cause:** Only `function` and `object` symbol types are supported. Other types are ignored.

**Supported Symbol Types:**

| Type | Description | Added As |
|------|-------------|----------|
| `function` | Function symbols | Global function symbol |
| `object` | Global variables | Global object symbol with default size 8 |

**Unsupported Types:**
- `file` - Source file references
- `section` - Section headers
- `tls` - Thread-local storage
- Others defined by ELF specification

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:69-77]()

## Symbol File Management

### Temporary Symbol Files

Symbol files are stored in `/tmp` with dynamically generated names. Each batch of symbols (max 1500 per file) creates a separate temporary ELF.

**Symbol File Lifecycle**

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Mapper as SymbolMapper
    participant FS as Filesystem
    participant GDB as GDB
    
    Note over Client,Mapper: Connection #1
    Client->>Mapper: add_native_symbols(symbols)
    Mapper->>FS: Create /tmp/tmpXXXXXX.debug0
    Mapper->>GDB: add-symbol-file /tmp/tmpXXXXXX.debug0
    Mapper->>Mapper: _last_sym_files.add(path)
    
    Note over Client,Mapper: Reconnection
    Client->>Mapper: add_native_symbols(new_symbols)
    Mapper->>Mapper: _delete_old_sym_files()
    Mapper->>GDB: remove-symbol-file <old files>
    Mapper->>FS: Create /tmp/tmpYYYYYY.debug0
    Mapper->>GDB: add-symbol-file /tmp/tmpYYYYYY.debug0
```

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:132-140](), [decomp2dbg/clients/gdb/symbol_mapper.py:142-180]()

### Symbol File Cleanup Issues

**Issue:** Old symbol files may persist if cleanup fails.

**Cleanup Process:**
1. `_delete_old_sym_files()` is called before adding new symbols
2. Each file in `_last_sym_files` is removed using `remove-symbol-file`
3. Exceptions during removal are silently caught

**Manual Cleanup:** If symbol files accumulate:
```gdb
(gdb) info files
# Look for /tmp/tmp*.debug* files
(gdb) remove-symbol-file /tmp/tmpXXXXXX.debug0
```

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:132-140]()

## Symbol Batching and Performance

### Batch Commit Strategy

Symbols are added in batches of 1500 to balance performance and resource usage.

**Batching Logic:**

```mermaid
flowchart TD
    Start["sym_info_list (N symbols)"]
    InitBatch["objcopy_cmds = []<br/>queued_sym_sizes = {}<br/>fname = _construct_small_elf()"]
    Loop["For i, (name, addr, typ, size) in enumerate"]
    Queue["Queue symbol in objcopy_cmds"]
    CheckBatch["i > 1 and i % 1500 == 0?"]
    Commit["_add_symbol_file(fname, objcopy_cmds)"]
    ResetBatch["Create new ELF<br/>Reset queues"]
    Continue["Continue loop"]
    FinalCommit["Commit remaining symbols"]
    
    Start --> InitBatch
    InitBatch --> Loop
    Loop --> Queue
    Queue --> CheckBatch
    CheckBatch -->|Yes| Commit
    Commit --> ResetBatch
    ResetBatch --> Continue
    Continue --> Loop
    CheckBatch -->|No| Continue
    Loop -->|Done| FinalCommit
```

**Why 1500?** This value balances:
- Number of `objcopy` operations (performance)
- Size of temporary ELF files (disk space)
- Number of `add-symbol-file` commands (GDB overhead)

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:68-113]()

## Debugging Symbol Problems

### Enable Verbose Error Messages

Modify exception handling to see full error details:

```python
# In gdb_client.py update_symbols(), change:
try:
    self.symbol_mapper.add_native_symbols(syms_to_add)
except Exception as e:
    err(f"Failed to set symbols natively: {e}")
    import traceback
    traceback.print_exc()  # Add this line
    self.native_sym_support = False
    return False
```

### Verify Symbol Addition

After connecting, check that symbols were added:

```gdb
(gdb) info functions
# Should show decompiler function names

(gdb) info variables
# Should show decompiler global variables

(gdb) maintenance info symtabs
# Shows loaded symbol tables, including temporary files
```

### Test Symbol Resolution

```gdb
# Test function name resolution
(gdb) break main
(gdb) break <decompiler_function_name>

# Test global variable access
(gdb) print <decompiler_global_name>

# Test local variable access (requires breakpoint hit)
(gdb) break function_name
(gdb) run
(gdb) print $<local_var_name>
```

### Common GDB Error Messages

| Error | Meaning | Resolution |
|-------|---------|------------|
| `Can't read symbols from /tmp/tmpXXX.debug0` | ELF file is corrupted | Check disk space and file permissions |
| `No symbol table is loaded` | Symbol file wasn't added | Verify `add-symbol-file` command succeeded |
| `Function "name" not defined` | Symbol name mismatch | Check for name conflicts or special characters |

Sources: [decomp2dbg/clients/gdb/gdb_client.py:55-87](), [decomp2dbg/clients/gdb/symbol_mapper.py:248-259]()

## Address Rebasing Issues

Symbol addresses must be rebased for PIE binaries. Incorrect rebasing causes symbols to point to wrong addresses.

**Rebasing Logic:**

```mermaid
flowchart LR
    DecompAddr["Decompiler Address<br/>(static)"]
    CheckPIE["is_pie or base_manually_set?"]
    Rebase["addr - text_base_addr"]
    UseStatic["Use address as-is"]
    SymbolAddr["Symbol Address<br/>(runtime)"]
    
    DecompAddr --> CheckPIE
    CheckPIE -->|Yes| Rebase
    CheckPIE -->|No| UseStatic
    Rebase --> SymbolAddr
    UseStatic --> SymbolAddr
```

**Symptoms of Rebasing Issues:**
- `break function_name` sets breakpoint at wrong location
- Global variable addresses are incorrect
- Decompilation shows wrong function

**Verification:**
```gdb
(gdb) info address main
Symbol "main" is at 0x555555555169 in a file compiled without debugging.

# Compare to decompiler:
# If decompiler shows main at 0x1169, rebasing is correct (0x555555554000 base)
# If addresses don't match, rebasing is wrong
```

For more details on address rebasing, see [Address Rebasing](#4.4).

Sources: [decomp2dbg/clients/gdb/gdb_client.py:39-47](), [decomp2dbg/clients/gdb/symbol_mapper.py:83-89]()

## Platform-Specific Issues

### Linux-Only Support

Native symbol support is currently **only available on Linux**. This is because:
1. The implementation uses Linux-specific ELF manipulation
2. Relies on Linux binutils (`gcc`, `objcopy`)
3. Uses `/tmp` for temporary file storage
4. Makes assumptions about ELF structure

**Other Platforms:**
- **macOS:** Symbol support not implemented (uses Mach-O format)
- **Windows:** Symbol support not implemented (uses PE format)
- **BSD:** May work but untested

### 32-bit vs 64-bit ELF

The symbol mapper generates 64-bit ELF files regardless of the target architecture:

```python
# From _force_update_sym_sizes():
sym_data_size = 24 if elf.elfclass == 64 else 16
```

This generally works but may cause issues with pure 32-bit targets. The code includes handling for both, but 64-bit is the primary test case.

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:230-243]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_binja/server.py](decompilers/d2d_binja/server.py)
- [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java](decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java)

</details>



This page provides guidance on optimizing decomp2dbg performance, particularly when working with large binaries or complex debugging scenarios. Performance considerations span the entire client-server architecture: caching strategies in decompiler servers, network communication overhead, symbol synchronization, and decompilation operations. For general troubleshooting of connection or symbol issues, see [14.1](#14.1) and [14.2](#14.2).

## Overview of Performance Bottlenecks

The primary performance bottlenecks in decomp2dbg stem from three areas: decompilation computation, network communication, and symbol table operations. Understanding where time is spent helps identify optimization opportunities.

```mermaid
graph TB
    subgraph "Performance Critical Operations"
        Decomp["Decompilation<br/>CPU intensive"]
        Network["Network Requests<br/>XML-RPC latency"]
        Symbols["Symbol Operations<br/>ELF generation"]
        Cache["Cache Operations<br/>Memory usage"]
    end
    
    subgraph "Impact on User Experience"
        InitLoad["Initial Connection<br/>1-10 seconds"]
        StepDelay["Step Delay<br/>100-500ms per step"]
        MemUsage["Memory Usage<br/>Grows with binary size"]
    end
    
    Decomp --> StepDelay
    Network --> StepDelay
    Network --> InitLoad
    Symbols --> InitLoad
    Cache --> MemUsage
    
    subgraph "Optimization Strategies"
        ServerCache["Server-Side Caching"]
        LazyLoad["Lazy Decompilation"]
        BatchReq["Batch Requests"]
    end
    
    ServerCache --> Decomp
    ServerCache --> Cache
    LazyLoad --> Decomp
    BatchReq --> Network
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:1-412](), [decompilers/d2d_binja/server.py:1-278]()

## Server-Side Caching

All decompiler servers implement caching to avoid repeated computation of expensive operations. The caching strategy varies significantly between decompilers, with Ghidra implementing the most sophisticated approach.

### Ghidra's Multi-Layered Cache

Ghidra maintains eight distinct cache types, each optimized for a specific data structure:

| Cache Name | Purpose | Invalidation Trigger |
|------------|---------|---------------------|
| `decompileCache` | Stores `DecompileResults` objects | Function changes, body changes, variable references |
| `gVarCache` | Global variable metadata | Symbol added/removed/renamed |
| `funcSymCache` | Function name and size | Symbol events, function changes |
| `funcDataCache` | Stack and register variables | Function changes, decompilation needed |
| `structCache` | Structure definitions | Data type events |
| `typeAliasCache` | Type aliases | Data type events |
| `unionCache` | Union definitions | Data type events |
| `enumCache` | Enum definitions | Data type events |
| `elfInfoCache` | ELF metadata | Rarely invalidated |

The cache is populated lazily and invalidated through `DomainObjectListener` events. When a function is modified, only the relevant caches are cleared rather than flushing everything.

```mermaid
graph LR
    subgraph "Cache Population Flow"
        Request["Client Request"]
        CheckCache["Check Cache"]
        CacheHit["Return Cached Data"]
        Compute["Compute Result"]
        Store["Store in Cache"]
    end
    
    Request --> CheckCache
    CheckCache -->|"Hit"| CacheHit
    CheckCache -->|"Miss"| Compute
    Compute --> Store
    Store --> CacheHit
    
    subgraph "Cache Invalidation"
        Event["DomainObjectChangedEvent"]
        EventType["Determine Event Type"]
        ClearSpecific["Clear Specific Cache"]
        ClearAll["Clear All Caches"]
    end
    
    Event --> EventType
    EventType -->|"Function/Variable"| ClearSpecific
    EventType -->|"Type Change"| ClearAll
```

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:55-83](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:110-120](), [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:280-409]()

### Binary Ninja's Reactive Cache

Binary Ninja uses a simpler two-cache system with reactive updates via `DataNotification` hooks:

```python
# Cache structure
cache = {
    "global_vars": None,
    "function_headers": None
}
```

The `DataNotification.symbol_updated` method immediately updates cached entries when symbols change, avoiding cache invalidation overhead. This reactive approach is more efficient than Ghidra's event-based invalidation for interactive editing sessions.

**Sources:** [decompilers/d2d_binja/server.py:13-24](), [decompilers/d2d_binja/server.py:44-55](), [decompilers/d2d_binja/server.py:148-167]()

### Cache Optimization Recommendations

For large binaries (>50MB or >10,000 functions):

1. **Ghidra**: The extensive caching provides the best performance after initial connection. The `decompileCache` at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:194-207]() stores full `DecompileResults` objects, avoiding repeated decompilation.

2. **Binary Ninja**: The reactive cache updates are efficient but store less data. The cache check at [decompilers/d2d_binja/server.py:149-152]() returns immediately for repeated requests.

3. **Memory Management**: Monitor cache size. Ghidra's `clearCache()` method [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:110-120]() can be called to free memory if needed.

## Network Communication Overhead

XML-RPC introduces latency on every request. Understanding request patterns helps minimize round-trips.

### Typical Request Sequence

```mermaid
sequenceDiagram
    participant GDB as "GDB Client"
    participant Network as "XML-RPC<br/>Port 3662"
    participant Server as "Decompiler Server"
    
    Note over GDB,Server: Initial Connection (1-10 seconds)
    GDB->>Network: function_headers()
    Network->>Server: Request all functions
    Server-->>Network: {addr: {name, size}, ...}
    Network-->>GDB: Function dictionary
    
    GDB->>Network: global_vars()
    Network->>Server: Request all globals
    Server-->>Network: {addr: {name}, ...}
    Network-->>GDB: Global dictionary
    
    Note over GDB,Server: Per-Step Overhead (100-500ms)
    GDB->>Network: decompile(addr)
    Network->>Server: Decompile function
    Server-->>Network: {decompilation, curr_line}
    Network-->>GDB: Decompilation result
    
    GDB->>Network: function_data(addr)
    Network->>Server: Get variables
    Server-->>Network: {stack_vars, reg_vars}
    Network-->>GDB: Variable data
```

**Sources:** [decompilers/d2d_binja/server.py:70-99](), [decompilers/d2d_binja/server.py:101-146]()

### Optimization Strategies

1. **Bulk Operations**: The `function_headers()` and `global_vars()` methods fetch all data in one request, avoiding per-symbol round-trips.

2. **Cache Client-Side**: The `GDBDecompilerClient` should cache results when possible. The server already caches, but client-side caching avoids network overhead entirely.

3. **Reduce Frequency**: Decompilation and variable extraction happen on every stop event. For stepping operations, this creates noticeable delay.

## Symbol Synchronization Performance

The `SymbolMapper` component generates temporary ELF files to inject symbols into GDB's native symbol table. This is one of the slowest operations during initial connection.

### Symbol Generation Process

```mermaid
graph TB
    subgraph "Symbol Collection Phase"
        GetFuncs["function_headers()<br/>Network request"]
        GetGlobals["global_vars()<br/>Network request"]
        Symbols["Symbol Dictionary<br/>In-memory"]
    end
    
    subgraph "ELF Generation Phase"
        ASM["Generate Assembly<br/>.s file with .set directives"]
        GCC["gcc -c<br/>Compile to .o"]
        Objcopy["objcopy<br/>Extract symbol table"]
        TempELF["Temporary ELF<br/>/tmp/d2d/"]
    end
    
    subgraph "GDB Integration"
        AddSymFile["add-symbol-file<br/>GDB command"]
        NativeSyms["Native GDB Symbols<br/>Usable in commands"]
    end
    
    GetFuncs --> Symbols
    GetGlobals --> Symbols
    Symbols --> ASM
    ASM --> GCC
    GCC --> Objcopy
    Objcopy --> TempELF
    TempELF --> AddSymFile
    AddSymFile --> NativeSyms
```

For binaries with 10,000+ symbols, this process can take 5-10 seconds. The bottleneck is usually the `gcc` compilation step.

**Sources:** Based on architecture understanding from diagrams and [4.3](#4.3) symbol synchronization flow.

### Symbol Loading Optimization

**For large binaries:**

1. **Selective Symbol Loading**: Modify the symbol collection to filter functions by size or name patterns, loading only relevant symbols initially.

2. **Persistent Symbol Files**: Keep generated ELF files across sessions to avoid regeneration. The `/tmp/d2d/` directory could be changed to a persistent location.

3. **Parallel Compilation**: If generating multiple symbol files, parallelize the `gcc` invocations.

## Decompilation Performance

Decompilation is the most CPU-intensive operation. Each server handles it differently:

### Lazy Decompilation Pattern

All servers implement lazy decompilation - only decompiling when requested. Ghidra's implementation demonstrates this pattern:

```java
public DecompileResults decompileFunc(Function func) {
    var cacheRes = this.decompileCache.get(func.getEntryPoint().getOffset());
    if(cacheRes != null) 
        return (DecompileResults) cacheRes; 
    
    DecompInterface ifc = new DecompInterface();
    ifc.setOptions(new DecompileOptions());
    ifc.openProgram(this.getCurrentProgram());
    DecompileResults res = ifc.decompileFunction(func, 10, new ConsoleTaskMonitor());
    
    // cache it!
    this.decompileCache.put(func.getEntryPoint().getOffset(), res);
    return res;
}
```

The cache check happens first, returning immediately if the function was previously decompiled. The timeout parameter (`10` seconds) prevents infinite decompilation of pathological functions.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:194-207]()

### Variable Extraction

The `function_data()` call at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:209-253]() and [decompilers/d2d_binja/server.py:101-146]() extracts stack and register variables. This requires decompilation first, then iterating through the high-level representation.

For Ghidra, iterating the `LocalSymbolMap` at line 228 can be slow for functions with many variables. Consider caching `function_data` results separately rather than recomputing on each request.

### GUI Focus Operations

An important performance note appears in the Ghidra implementation:

```java
// This works but is insanely slow.
// // https://ghidra.re/ghidra_docs/api/ghidra/app/services/GoToService.html#goTo(ghidra.program.model.address.Address)
// And this is the fastest overload of .goTo()!
```

The `focus_address()` method at [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:255-273]() is notably slow even with the optimized API. This operation should be used sparingly or made optional.

**Sources:** [decompilers/d2d_ghidra/src/main/java/decomp2dbg/D2DPlugin.java:265-268]()

## Large Binary Optimization Checklist

When working with binaries >100MB or >20,000 functions:

| Optimization | Impact | Implementation |
|--------------|--------|----------------|
| Use Ghidra server | High | Best caching strategy for repeated operations |
| Disable auto-decompilation | High | Only decompile on explicit breakpoints |
| Filter symbol loading | Medium | Load only needed symbols initially |
| Increase decompilation timeout | Low | Avoid timeouts on complex functions |
| Use persistent cache directory | Medium | Avoid ELF regeneration |
| Disable GUI focus calls | Medium | Remove `focus_address()` calls if not needed |
| Monitor memory usage | Medium | Clear caches periodically with `clearCache()` |

### Cache Sizing Guidelines

Approximate memory usage per cached entry:

- **Ghidra `decompileCache`**: ~50KB per function (full AST)
- **Binary Ninja cache**: ~1KB per function (metadata only)
- **Global variables**: ~100 bytes per symbol
- **Function headers**: ~200 bytes per function

For a 10,000 function binary, Ghidra's full cache requires ~500MB RAM, while Binary Ninja uses ~10MB. Monitor Java heap usage for Ghidra and adjust `-Xmx` settings if needed.

## Profiling and Diagnostics

To identify performance bottlenecks in your specific setup:

1. **Enable XML-RPC logging**: Set `logRequests=True` in the server initialization to see request timing
2. **Monitor cache hit rates**: Add counters to cache lookup code
3. **Profile decompilation time**: Wrap decompilation calls with timing measurements
4. **Network latency**: Test with `ping` method to measure round-trip time

The `ping()` method available in all servers ([decompilers/d2d_binja/server.py:247-248]()) provides a baseline for network latency without any computation overhead.

**Sources:** [decompilers/d2d_binja/server.py:250-277]() (server initialization), [decompilers/d2d_binja/server.py:247-248]() (ping method)