<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binsync/__main__.py](binsync/__main__.py)
- [binsync/installer.py](binsync/installer.py)

</details>



This document provides installation instructions, system requirements, and initial setup procedures for BinSync. It covers the basic steps needed to install BinSync across supported decompilers and begin collaborative reverse engineering work. For detailed information about the core architecture and internal components, see [Core Architecture](#3). For advanced features like AI integration, see [Advanced Features](#7).

## Overview and Requirements

BinSync is a collaborative reverse engineering tool that enables fine-grained synchronization of reverse engineering artifacts (REAs) across multiple decompilers using Git as the underlying version control system. The tool supports function headers, stack variables, structs, enums, and comments as synchronizable artifacts.

### System Requirements

| Component | Requirement |
|-----------|-------------|
| Python | >= 3.10 |
| Git | Must be installed and accessible |
| pip | >= 23.0.0 (for editable installs) |

### Supported Decompilers

| Decompiler | Minimum Version | Support Level |
|------------|----------------|---------------|
| IDA Pro | >= 8.4 (v4.10.1 for older versions) | Full |
| Binary Ninja | >= 2.4 | Full |
| angr-management | >= 9.0 | Partial |
| Ghidra | >= 10.1 | Early stage |

Sources: [README.md:44-51]()

## Installation Process

The BinSync installation follows a two-phase approach: first installing the Python package, then deploying plugins to individual decompilers.

### Installation Flow Diagram

```mermaid
flowchart TD
    START["User starts installation"]
    PIP["pip3 install binsync"]
    EXTRAS{"Need extras/AI features?"}
    PIP_EXTRAS["pip3 install binsync[extras]"]
    GHIDRA_CHECK{"Using Ghidra?"}
    PIP_GHIDRA["pip3 install binsync[ghidra]"]
    CLI_INSTALL["binsync --install"]
    INSTALLER["BinSyncInstaller"]
    INTERACTIVE{"Interactive mode?"}
    AUTO_DETECT["Auto-detect decompiler paths"]
    MANUAL_PATH["Manual path specification"]
    COPY_PLUGINS["Copy plugin stub files"]
    COMPLETE["Installation complete"]
    
    START --> PIP
    PIP --> EXTRAS
    EXTRAS -->|Yes| PIP_EXTRAS
    EXTRAS -->|No| GHIDRA_CHECK
    PIP_EXTRAS --> GHIDRA_CHECK
    GHIDRA_CHECK -->|Yes| PIP_GHIDRA
    GHIDRA_CHECK -->|No| CLI_INSTALL
    PIP_GHIDRA --> CLI_INSTALL
    CLI_INSTALL --> INSTALLER
    INSTALLER --> INTERACTIVE
    INTERACTIVE -->|Yes| AUTO_DETECT
    INTERACTIVE -->|No| MANUAL_PATH
    AUTO_DETECT --> COPY_PLUGINS
    MANUAL_PATH --> COPY_PLUGINS
    COPY_PLUGINS --> COMPLETE
```

Sources: [README.md:32-42](), [binsync/__main__.py:16-17](), [binsync/installer.py:8-16]()

### Basic Installation

The standard installation requires two commands:

```bash
pip3 install binsync
binsync --install
```

The first command installs the core BinSync package, while the second triggers the `BinSyncInstaller` class to deploy plugins to detected decompilers.

### Extended Installation Options

For specific use cases, additional installation variants are available:

```bash
# For Ghidra support
pip3 install binsync[ghidra]

# For AI features and extras
pip3 install binsync[extras]

# Combined installation
pip3 install binsync[ghidra,extras]
```

Sources: [README.md:38-39](), [binsync/__main__.py:67-108]()

## Plugin Installation Architecture

### Installation System Components

```mermaid
graph TD
    CLI["binsync --install command"]
    MAIN["__main__.main()"]
    INSTALLER["BinSyncInstaller"]
    LIBBS["LibBSPluginInstaller"]
    
    subgraph "Installation Methods"
        INSTALL_IDA["install_ida()"]
        INSTALL_BINJA["install_binja()"]
        INSTALL_GHIDRA["install_ghidra()"]
        INSTALL_ANGR["install_angr()"]
    end
    
    subgraph "File Operations"
        STUB_FILES["stub_files/ directory"]
        COPY_PLUGIN["_copy_plugin_to_path()"]
        LINK_COPY["link_or_copy()"]
    end
    
    subgraph "Target Locations"
        IDA_PLUGINS["IDA plugins directory"]
        BINJA_PLUGINS["Binary Ninja plugins directory"]
        GHIDRA_SCRIPTS["Ghidra scripts directory"]
        ANGR_PLUGINS["angr-management plugins directory"]
    end
    
    CLI --> MAIN
    MAIN --> INSTALLER
    INSTALLER --> LIBBS
    INSTALLER --> INSTALL_IDA
    INSTALLER --> INSTALL_BINJA
    INSTALLER --> INSTALL_GHIDRA
    INSTALLER --> INSTALL_ANGR
    
    INSTALL_IDA --> COPY_PLUGIN
    INSTALL_BINJA --> STUB_FILES
    INSTALL_GHIDRA --> COPY_PLUGIN
    INSTALL_ANGR --> STUB_FILES
    
    COPY_PLUGIN --> LINK_COPY
    STUB_FILES --> LINK_COPY
    
    LINK_COPY --> IDA_PLUGINS
    LINK_COPY --> BINJA_PLUGINS
    LINK_COPY --> GHIDRA_SCRIPTS
    LINK_COPY --> ANGR_PLUGINS
```

Sources: [binsync/installer.py:8-87](), [binsync/__main__.py:112-138]()

### Decompiler-Specific Installation Details

#### IDA Pro Installation
The `install_ida()` method copies `binsync_plugin.py` to the IDA plugins directory using the `_copy_plugin_to_path()` function with symlink support.

#### Binary Ninja Installation  
The `install_binja()` method creates a `binsync_plugin/` directory and copies multiple stub files including `__init__.py`, `plugin.json`, and `requirements.txt`.

#### Ghidra Installation
Similar to IDA, Ghidra installation uses `_copy_plugin_to_path()` to deploy the main plugin file.

#### angr-management Installation
The `install_angr()` method creates an `angr_binsync/` directory and copies specialized stub files including `plugin.toml` for angr-management integration.

Sources: [binsync/installer.py:55-86]()

## Non-Interactive Installation

For automated deployments, BinSync supports non-interactive installation using CLI parameters:

```bash
binsync --cli-install <decompiler> --install-path <path>
```

This mode bypasses interactive prompts and installs directly to the specified path for the target decompiler.

### CLI Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI["__main__.main()"]
    participant Installer["BinSyncInstaller"]
    participant Target["Target Decompiler"]
    
    User->>CLI: "binsync --cli-install ida --install-path /path"
    CLI->>CLI: "Validate install_path exists"
    CLI->>Installer: "Create BinSyncInstaller()"
    CLI->>CLI: "Select install function based on target"
    
    alt IDA_DECOMPILER
        CLI->>Installer: "install_ida(path, interactive=False)"
    else BINJA_DECOMPILER  
        CLI->>Installer: "install_binja(path, interactive=False)"
    else GHIDRA_DECOMPILER
        CLI->>Installer: "install_ghidra(path, interactive=False)"
    else ANGR_DECOMPILER
        CLI->>Installer: "install_angr(path, interactive=False, force=True)"
    end
    
    Installer->>Target: "Deploy plugin files"
    Target-->>User: "Installation complete"
```

Sources: [binsync/__main__.py:112-137]()

## First Steps After Installation

Once installation is complete, BinSync plugins will be available in the target decompilers. The initial workflow involves:

1. **Plugin Detection**: Each decompiler will detect the installed BinSync plugin on next startup
2. **UI Integration**: The BinSync control panel becomes accessible through decompiler menus
3. **Project Setup**: Users can create or join BinSync projects through configuration dialogs
4. **Git Repository**: BinSync automatically manages Git repositories for version control

For detailed information about using the BinSync interface and setting up projects, see [User Interface](#5) and [Configuration and Setup Dialogs](#5.2).

## Verification

To verify successful installation, check that the appropriate plugin files exist in each decompiler's plugin directory:

- **IDA Pro**: `binsync_plugin.py` in IDA plugins folder
- **Binary Ninja**: `binsync_plugin/` directory with `__init__.py`, `plugin.json`, `requirements.txt`
- **Ghidra**: `binsync_plugin.py` in Ghidra scripts folder  
- **angr-management**: `angr_binsync/` directory with `__init__.py`, `plugin.toml`

The installation process creates these files as symbolic links when possible, allowing for easier updates and development workflows.

Sources: [binsync/installer.py:30-86]()

---

