<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 2 Installation · fetched 2026-11-16 -->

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

