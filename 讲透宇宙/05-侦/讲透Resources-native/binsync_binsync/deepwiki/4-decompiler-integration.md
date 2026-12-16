<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 4 Decompiler Integration · fetched 2026-11-16 -->

# Decompiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [binsync/__init__.py](binsync/__init__.py)
- [binsync/controller.py](binsync/controller.py)
- [binsync/stub_files/plugin.json](binsync/stub_files/plugin.json)
- [binsync/stub_files/requirements.txt](binsync/stub_files/requirements.txt)
- [pyproject.toml](pyproject.toml)

</details>



This document describes how BinSync integrates with multiple reverse engineering tools through a unified plugin architecture. It covers the plugin detection system, decompiler-specific implementations, and the installation process that enables cross-decompiler collaboration.

For information about the core synchronization engine that these plugins connect to, see [BSController](#3.1). For details about the user interface components provided by these plugins, see [User Interface](#5).

## Plugin Architecture Overview

BinSync uses a multi-layered architecture to support different decompilers through a common interface. The system automatically detects the current decompiler environment and instantiates the appropriate plugin components.

### Plugin Creation Flow

```mermaid
flowchart TD
    ENTRY["Plugin Entry Point<br/>(decompiler-specific)"] --> CREATE["create_plugin()"]
    CREATE --> DETECT["DecompilerInterface.find_current_decompiler()"]
    DETECT --> IDA_CHECK{"IDA_DECOMPILER?"}
    DETECT --> BINJA_CHECK{"BINJA_DECOMPILER?"}
    DETECT --> ANGR_CHECK{"ANGR_DECOMPILER?"}
    DETECT --> GHIDRA_CHECK{"GHIDRA_DECOMPILER?"}
    
    IDA_CHECK -->|Yes| IDA_IF["IDABSInterface"]
    BINJA_CHECK -->|Yes| BINJA_IF["BinjaBSInterface"]
    ANGR_CHECK -->|Yes| ANGR_IF["deci_cls = None"]
    GHIDRA_CHECK -->|Yes| GHIDRA_IF["deci_cls = None"]
    
    IDA_IF --> PLUGIN_INIT["deci_cls(plugin_name='BinSync', init_plugin=True)"]
    BINJA_IF --> PLUGIN_INIT
    ANGR_IF --> PLUGIN_INIT
    GHIDRA_IF --> PLUGIN_INIT
    
    PLUGIN_INIT --> GUI_PLUGIN["return deci.gui_plugin"]
```

The `create_plugin()` function serves as the universal entry point for all decompiler plugins. It performs runtime detection of the current decompiler environment and instantiates the appropriate interface class.

Sources: [binsync/__init__.py:23-56]()

### Decompiler Detection System

The plugin system relies on the libbs library for decompiler detection, which identifies the current runtime environment and returns constants like `IDA_DECOMPILER`, `BINJA_DECOMPILER`, `ANGR_DECOMPILER`, or `GHIDRA_DECOMPILER`.

```mermaid
graph TB
    LIBBS["libbs.api.DecompilerInterface"] --> DETECT["find_current_decompiler()"]
    DETECT --> IDA["IDA_DECOMPILER"]
    DETECT --> BINJA["BINJA_DECOMPILER"] 
    DETECT --> ANGR["ANGR_DECOMPILER"]
    DETECT --> GHIDRA["GHIDRA_DECOMPILER"]
    
    IDA --> IDA_OVERRIDE["binsync.interface_overrides.ida.IDABSInterface"]
    BINJA --> BINJA_OVERRIDE["binsync.interface_overrides.binja.BinjaBSInterface"]
    ANGR --> ANGR_NATIVE["Native angr integration"]
    GHIDRA --> GHIDRA_NATIVE["Native Ghidra integration"]
```

Sources: [binsync/__init__.py:24-43]()

## Interface Overrides and Specialization

BinSync provides specialized interface classes that extend the base libbs functionality with BinSync-specific features for supported decompilers.

### IDA Pro Integration

For IDA Pro, BinSync uses `IDABSInterface` which extends the base IDA interface with additional UI components and synchronization features.

```mermaid
classDiagram
    DecompilerInterface <|-- IDAInterface
    IDAInterface <|-- IDABSInterface
    
    class DecompilerInterface {
        +find_current_decompiler()
        +artifact_change_callbacks
        +start_artifact_watchers()
    }
    
    class IDABSInterface {
        +plugin_name: "BinSync"
        +init_plugin: True
        +gui_init_args
        +gui_init_kwargs
        +gui_plugin
    }
```

The IDA integration creates a plugin instance with specific initialization parameters that configure the BinSync control panel within the IDA Pro interface.

Sources: [binsync/__init__.py:29-31](), [binsync/__init__.py:48-55]()

### Binary Ninja Integration

Binary Ninja uses `BinjaBSInterface` for its integration, following a similar pattern to IDA Pro but with Binary Ninja-specific adaptations.

Sources: [binsync/__init__.py:32-34]()

### angr-management Integration

The angr-management integration is handled differently since BinSync is shipped directly within angr-management. The `deci_cls` is set to `None` for this case, indicating native integration rather than plugin-based installation.

Sources: [binsync/__init__.py:36-38]()

### Ghidra Integration

Like angr-management, Ghidra uses a native integration approach with `deci_cls` set to `None`.

Sources: [binsync/__init__.py:39-41]()

## Plugin Distribution and Metadata

### Binary Ninja Plugin Metadata

Binary Ninja plugins are distributed through a JSON metadata file that defines plugin properties, compatibility, and installation instructions.

| Property | Value |
|----------|-------|
| Name | BinSync |
| Type | sync |
| API | python3 |
| Platforms | Darwin, Linux, Windows |
| Minimum Version | 1200 |
| Version | 5.4.3 |

The plugin metadata specifies cross-platform support and provides platform-specific installation instructions that direct users to install through the Binary Ninja Plugin Manager.

Sources: [binsync/stub_files/plugin.json:1-21]()

### Package Dependencies

BinSync's decompiler integration relies on several key dependencies managed through the project configuration:

```toml
dependencies = [
    "libbs>=2.14.1",  # Core decompiler interfaces
    "PySide6-Essentials>=6.4.2,!=6.7.0",  # GUI components (Ghidra)
]
```

The `libbs` library provides the foundational decompiler interface abstractions, while `PySide6-Essentials` is specifically required for Ghidra integration due to its Qt-based UI components.

Sources: [pyproject.toml:25](), [pyproject.toml:40-42]()

## Controller Integration

### Artifact Change Monitoring

The decompiler integration establishes artifact change callbacks that automatically trigger synchronization when users modify reverse engineering artifacts within the decompiler.

```mermaid
sequenceDiagram
    participant USER as "User in Decompiler"
    participant DECI as "DecompilerInterface"
    participant BSC as "BSController"
    participant CLIENT as "Client"
    
    USER->>DECI: "Modify Function/Comment/etc"
    DECI->>BSC: "artifact_change_callback"
    BSC->>BSC: "_commit_hook_based_changes()"
    BSC->>BSC: "should_watch_artifacts()"
    BSC->>BSC: "commit_artifact()"
    BSC->>CLIENT: "Update master state"
```

The BSController sets up change watchers for specific artifact types including `FunctionHeader`, `StackVariable`, `Comment`, `GlobalVariable`, `Enum`, `Struct`, and `Typedef`.

Sources: [binsync/controller.py:89-91](), [binsync/controller.py:141-144]()

### Artifact Dictionary Mapping

The controller maintains mappings between artifact types and their corresponding decompiler interface dictionaries:

```python
artifact_dict_map = {
    Function: self.deci.functions,
    Comment: self.deci.comments,
    GlobalVariable: self.deci.global_vars,
    Enum: self.deci.enums,
    Typedef: self.deci.typedefs,
    Struct: self.deci.structs,
    Patch: self.deci.patches
}
```

This mapping enables the controller to directly update decompiler artifacts during synchronization operations.

Sources: [binsync/controller.py:147-155]()

## Installation System

### Cross-Platform Distribution

BinSync plugins are distributed through a unified installation system that places plugin stub files in the appropriate decompiler directories. The installation process includes stub files for multiple decompilers and handles platform-specific requirements.

The MANIFEST.in file ensures that all necessary plugin files are included in the distribution package:

```
recursive-include binsync/stub_files *.png *.json *.toml *.txt *.md
```

Sources: [MANIFEST.in:3]()

### Plugin Requirements

Each decompiler plugin maintains a minimal requirements file that specifies the BinSync version dependency:

```
binsync>=4.6.0
```

This ensures that decompiler-specific plugin stubs always have access to compatible BinSync functionality.

Sources: [binsync/stub_files/requirements.txt:1]()

---

