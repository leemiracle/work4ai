<!-- source: DeepWiki mcp.deepwiki.com · repo blackberry/pe_tree · page 6 Deployment and Installation · fetched 2026-11-16 -->

# Deployment and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pe_tree/__main__.py](pe_tree/__main__.py)
- [setup.py](setup.py)

</details>



This document covers PE Tree's installation system, packaging configuration, and application entry points. It details the dual-mode installation process that supports both standalone application deployment and IDAPython plugin integration, along with the various command-line entry points for different analysis modes.

For information about runtime abstraction and environment-specific integrations, see [Runtime System](#4). For details about external tool integrations, see [External Tool Integrations](#5).

## Installation Architecture

PE Tree uses a flexible installation system that automatically configures itself based on installation parameters. The system supports two primary deployment modes with different dependency requirements and entry points.

### Installation Mode Decision Flow

```mermaid
flowchart TD
    Start["`setup.py execution`"] --> CheckArg{"`--ida argument present?`"}
    
    CheckArg -->|No| StandaloneMode["`Standalone Mode`"]
    CheckArg -->|Yes| IDAMode["`IDA Plugin Mode`"]
    
    StandaloneMode --> StandaloneDeps["`Install PyQt5 + Capstone`"]
    StandaloneMode --> CreateEntryPoints["`Create console_scripts`"]
    
    IDAMode --> IDADeps["`Skip GUI dependencies`"]
    IDAMode --> SkipEntryPoints["`No entry points`"]
    IDAMode --> SearchIDA["`Search for IDA installations`"]
    
    StandaloneDeps --> InstallComplete["`Installation Complete`"]
    CreateEntryPoints --> InstallComplete
    
    IDADeps --> PostInstall["`Post-install IDA search`"]
    SkipEntryPoints --> PostInstall
    SearchIDA --> PostInstall
    PostInstall --> InstallComplete
```

**Installation Mode Detection**

Sources: [setup.py:40-56]()

## Installation Modes

### Standalone Application Mode

The default installation mode creates a full-featured desktop application with GUI dependencies and multiple command-line entry points.

**Entry Points Created:**

| Entry Point | Target Module | Purpose |
|-------------|---------------|---------|
| `pe-tree` | `pe_tree.__main__:main` | Main standalone application |
| `pe-tree-vol` | `pe_tree.volatility:main` | Volatility3 integration |
| `pe-tree-ghidra` | `pe_tree.ghidra:main` | Ghidra integration |
| `pe-tree-carve` | `pe_tree.carve:main` | PE file carving tool |
| `pe-tree-minidump` | `pe_tree.minidump:main` | Minidump analysis tool |

**Additional Dependencies:**
- `pyqt5` - GUI framework
- `capstone` - Disassembly engine

Sources: [setup.py:48-56]()

### IDA Plugin Mode

When installed with the `--ida` flag, PE Tree configures itself as an IDAPython plugin without GUI dependencies or entry points.

**Installation Command:**
```bash
pip install pe-tree --ida
```

The system automatically searches for IDA Pro installations and provides installation instructions for the plugin file.

Sources: [setup.py:40-46](), [setup.py:61-86]()

## Dependencies and Requirements

### Base Requirements

PE Tree shares common dependencies across all installation modes, loaded from `requirements.txt`.

**Python Version Conditional Dependencies:**
- Python 3.0+ only:
  - `filetype` - File type detection
  - `minidump` - Minidump file parsing

### Dependency Resolution Flow

```mermaid
flowchart TD
    LoadBase["`Load requirements.txt`"] --> CheckPython{"`Python >= 3.0?`"}
    
    CheckPython -->|Yes| AddPy3Deps["`Add filetype, minidump`"]
    CheckPython -->|No| SkipPy3Deps["`Skip Python 3 deps`"]
    
    AddPy3Deps --> CheckMode{"`Installation Mode?`"}
    SkipPy3Deps --> CheckMode
    
    CheckMode -->|Standalone| AddGUIDeps["`Add pyqt5, capstone`"]
    CheckMode -->|IDA Plugin| SkipGUIDeps["`Skip GUI deps`"]
    
    AddGUIDeps --> FinalDeps["`Final Dependency List`"]
    SkipGUIDeps --> FinalDeps
```

**Dependency Management**

Sources: [setup.py:31-56]()

## Installation Process

### Custom Install Commands

PE Tree extends the standard setuptools install commands with custom post-installation logic.

```mermaid
graph TD
    subgraph "Install Command Classes"
        InstallCommand["`InstallCommand`<br/>setup.py:88-92"]
        DevelopCommand["`DevelopCommand`<br/>setup.py:94-98"]
    end
    
    subgraph "Post-Install Logic"
        PostSetup["`do_post_setup()`<br/>setup.py:84-86"]
        FindIDA["`find_ida()`<br/>setup.py:61-82"]
    end
    
    InstallCommand --> PostSetup
    DevelopCommand --> PostSetup
    PostSetup --> FindIDA
    
    FindIDA --> SearchPaths["`Search IDA paths:`<br/>/opt/ida-7.*/plugins<br/>~/.idapro/plugins<br/>%ProgramFiles%\\IDA*\\plugins"]
```

**IDA Installation Search**

The `find_ida()` function searches common IDA Pro installation paths:
- Linux: `/opt/ida-7.{0-9}/plugins`
- User directory: `~/.idapro/plugins`  
- Windows: `%ProgramFiles%\\IDA Pro 7.{0-9}\\plugins`

Sources: [setup.py:88-98](), [setup.py:61-86]()

## Application Entry Points

### Primary Application Entry Point

The main `pe-tree` command launches the standalone GUI application through the `ApplicationRuntime` class.

```mermaid
graph LR
    CLI["`pe-tree command`"] --> MainFunc["`pe_tree.__main__:main`"]
    MainFunc --> ArgParser["`ArgumentParser`<br/>pe_tree/__main__.py:52-54"]
    ArgParser --> QtApp["`QtWidgets.QApplication`<br/>pe_tree/__main__.py:57"]
    QtApp --> Window["`pe_tree.window.PETreeWindow`<br/>pe_tree/__main__.py:58"]
    Window --> AppRuntime["`ApplicationRuntime`<br/>pe_tree/__main__.py:39-47"]
```

**ApplicationRuntime Class**

The `ApplicationRuntime` class extends the base runtime system for standalone operation:
- Inherits from `pe_tree.runtime.Runtime`
- Manages configuration file at `{temp_dir}/pe_tree.ini`
- Handles command-line argument processing

Sources: [pe_tree/__main__.py:39-47](), [pe_tree/__main__.py:49-62]()

### Specialized Entry Points

Each specialized entry point targets specific integration scenarios:

| Entry Point | Module Path | Runtime Environment |
|-------------|-------------|-------------------|
| `pe-tree-vol` | `pe_tree.volatility` | Volatility3 framework |
| `pe-tree-ghidra` | `pe_tree.ghidra` | Ghidra via ghidra_bridge |
| `pe-tree-carve` | `pe_tree.carve` | File system scanning |
| `pe-tree-minidump` | `pe_tree.minidump` | Windows crash dumps |

These entry points provide specialized `main()` functions that create appropriate runtime environments for their specific use cases.

Sources: [setup.py:49-53]()

## Package Configuration

### Setup Metadata

PE Tree's package configuration includes comprehensive metadata for PyPI distribution:

**Package Information:**
- Name: `pe-tree`
- Version: Loaded from `pe_tree.info.__version__`
- License: Apache 2.0
- Python compatibility: >= 2.7

**Keywords and Classifiers:**
- Target audiences: Developers, Security Researchers
- Operating systems: Windows, macOS, Linux
- Development status: Beta
- Topics: Security, Utilities, Malware Analysis

Sources: [setup.py:100-146]()

### Package Structure

```mermaid
graph TD
    subgraph "Package Components"
        MainPackage["`pe_tree package`<br/>setup.py:107"]
        PyModules["`pe_tree py_modules`<br/>setup.py:108"]
        IncludeData["`include_package_data`<br/>setup.py:145"]
    end
    
    subgraph "Metadata Sources"
        InfoModule["`pe_tree.info module`<br/>setup.py:101-106"]
        README["`README.md`<br/>setup.py:58-59"]
        Requirements["`requirements.txt`<br/>setup.py:32-33"]
    end
    
    InfoModule --> MainPackage
    README --> MainPackage
    Requirements --> MainPackage
```

**Package Data Inclusion**

The `include_package_data=True` setting ensures all package data files are included in the distribution, supporting the various resource files needed by PE Tree's GUI and analysis components.

Sources: [setup.py:100-146](), [setup.py:57-59]()

---

