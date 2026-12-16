<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 4 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diaphora_ida.py](diaphora_ida.py)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)

</details>



This document explains how Diaphora integrates with IDA Pro, allowing binary diffing capabilities to be used directly within the IDA Pro disassembler interface.

## Plugin Architecture

Diaphora integrates with IDA Pro through a plugin system that loads the main diffing functionality and provides access to IDA-specific features.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        Plugin["CDiaphoraPlugin class"]
        Action["CDiaphoraAction class"]
        Menu["MENU_ITEMS list"]
    end

    subgraph "Diaphora IDA Layer"
        IDA_Main["diaphora_ida.main()"]
        CIDABinDiff["CIDABinDiff class"]
    end

    subgraph "Diaphora Core"
        CBinDiff["CBinDiff class"]
    end

    Plugin -->|"1. init() registers"| Action
    Action -->|"2. activate() calls"| IDA_Main
    IDA_Main -->|"3. instantiates"| CIDABinDiff
    CIDABinDiff -- "inherits from" --> CBinDiff
```

The plugin is defined in `diaphora_plugin.py` and implements IDA's plugin interface (`ida_idaapi.plugin_t`). It registers a set of actions and menu items that point to functions in `diaphora_ida.py`.

### Plugin Entry Points

The plugin adds a "Diaphora" menu to the IDA interface with several actions:

| Action Name | Function Called | Description |
|-------------|-----------------|-------------|
| `diaphora:export` | `diaphora_ida.main()` | Main entry point for exporting or starting a diff. |
| `diaphora:show` | `diaphora_ida.show_choosers()` | Shows the results choosers (Hotkey: F3). |
| `diaphora:load` | `diaphora_ida.load_results()` | Loads previously saved `.diaphora` results. |
| `diaphora:save` | `diaphora_ida.save_results()` | Saves current diffing results to a file. |
| `diaphora:local_diff` | `local_diff()` | Runs the helper for quick local function diffing. |

Sources: [diaphora_plugin.py:44-55](), [diaphora_plugin.py:71-100](), [diaphora_plugin.py:115-116]()

## CIDABinDiff Class

The `CIDABinDiff` class is the core of the IDA Pro integration, extending the base `CBinDiff` class with IDA-specific functionality. For deep technical details on this class, see [CIDABinDiff Class](#4.1).

The `CIDABinDiff` class provides:
- **Export pipeline**: Methods like `read_function` and `export_structures` to convert IDB data to SQLite.
- **Import pipeline**: Methods like `import_definitions` and `import_one` to port data back into IDA.
- **UI Interaction**: Management of the various result choosers and diff viewers.

Sources: [diaphora_ida.py:2553-2566](), [diaphora_ida.py:3466-3475]()

## UI Components

Diaphora's IDA integration provides several UI components for displaying and interacting with diffing results. For details, see [UI Components](#4.2).

### Choosers and Viewers

- **CIDAChooser**: A specialized version of IDA's `Choose` class used to display match results (Best, Partial, Unreliable, etc.) with color-coding.
- **CHtmlViewer**: A `PluginForm` used to display side-by-side assembly, pseudocode, or microcode diffs.
- **CDiffGraphViewer**: An `idaapi.GraphViewer` implementation for visualizing control flow graph differences.

```mermaid
flowchart TD
    subgraph "UI Classes"
        CIDAChooser["CIDAChooser (Result Tables)"]
        CHtmlViewer["CHtmlViewer (Code Diffs)"]
        CDiffGraphViewer["CDiffGraphViewer (Graph Diffs)"]
        CSetup["CBinDiffExporterSetup (Form)"]
    end

    CIDABinDiff["CIDABinDiff Instance"] --> CIDAChooser
    CIDAChooser -->|"Right-click -> Diff"| CHtmlViewer
    CIDAChooser -->|"Right-click -> Graph Diff"| CDiffGraphViewer
    CIDABinDiff -->|"Initialization"| CSetup
```

Sources: [diaphora_ida.py:488-510](), [diaphora_ida.py:1515-1543](), [diaphora_ida.py:2098-2125]()

## Import and Export Features

Diaphora facilitates the transfer of knowledge between different versions of a binary. For details, see [Import and Export Features](#4.3).

### Export Process
The export process extracts features from the current IDB, including:
- **Function Features**: Primes, SPP hashes, MD-Index, and KOKA hashes.
- **Decompilation**: Pseudocode extraction via Hex-Rays.
- **Structures**: Enums, structs, and unions via `export_structures`.

### Import Process
Matching results can be imported back into the IDB:
- **`import_definitions`**: Ports structures and enums.
- **`load_and_import_all_results`**: A batch process to load a result database and apply all matches.
- **`diaphora_import.py`**: A standalone script for importing results into an IDA database.

Sources: [diaphora_ida.py:174-184](), [diaphora_ida.py:221-231](), [diaphora_ida.py:4460-4490]()

## External and Local Diffing

Diaphora includes utilities for diffing that do not require a full export/diff cycle:

1. **Local Diff**: The `extras/diaphora_local.py` script allows for a quick side-by-side diff of the current function against another address in the same IDB.
2. **External Tools**: Diaphora can launch external diffing tools (like `vimdiff` or `meld`) to compare exported pseudocode or assembly.

Sources: [extras/diaphora_local.py:164-189](), [diaphora_ida.py:1456-1480]()

## Feature Detection

Diaphora dynamically adjusts its capabilities based on the available IDA environment:

- **Hex-Rays**: If `ida_hexrays` is available, Diaphora enables pseudocode and microcode export.
- **IDAMagicStrings**: If present, it uses `get_source_strings` to assist in function naming and matching.
- **PySide/PyQt**: Diaphora supports both modern (PySide6) and legacy (PyQt5) IDA versions.

Sources: [diaphora_ida.py:40-45](), [diaphora_ida.py:61-67](), [diaphora_ida.py:69-74]()

---

