<!-- source: DeepWiki mcp.deepwiki.com · repo tintinweb/vscode-decompiler · page 5 Helper Scripts · fetched 2026-11-16 -->

# Helper Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ghidra_decompile.py](scripts/ghidra_decompile.py)
- [scripts/ida_batch_decompile.py](scripts/ida_batch_decompile.py)

</details>



The `vscode-decompiler` extension relies on two specialized Python scripts to automate the interaction with Ghidra and IDA Pro. These scripts are executed as subprocesses by the extension's backend to perform headless decompilation, function iteration, and metadata extraction.

## Overview of Automation Scripts

The scripts located in the `scripts/` directory serve as bridge components between the VS Code environment and the specialized APIs of binary analysis tools. They handle the "heavy lifting" of iterating through discovered functions and emitting formatted C code or metadata that the extension can consume.

### Execution Flow

The following diagram illustrates how the `DefaultCmd` class in the extension orchestrates these scripts.

**Subprocess Orchestration Flow**
```mermaid
graph TD
    subgraph "VS Code Extension Space"
        A["DefaultCmd (_exec)"] -- "Spawn Process" --> B["External Tool"]
    end

    subgraph "External Tool Runtime"
        B -- "Load Script" --> C["Helper Script"]
        C -- "Iterate Functions" --> D["Decompiler Engine"]
        D -- "C Code" --> C
        C -- "Progress Signals" --> E["stderr (IPC)"]
        C -- "Write Results" --> F["Output File (.c)"]
    end

    E -- "Regex Parsing" --> A
```
Sources: [scripts/ghidra_decompile.py:43-53](), [scripts/ida_batch_decompile.py:77-84]()

---

## Ghidra Headless Post-Script

The `ghidra_decompile.py` script is designed to be executed by Ghidra's `analyzeHeadless` utility. It uses the Ghidra `DecompInterface` to transform binary functions into C source code.

### Key Features
*   **IPC Signaling**: It uses a specific string format `#DECOMPILE-PROGRESS,<current>,<total>,<function_name>` sent to `stderr` to update the VS Code progress bar [scripts/ghidra_decompile.py:44-44]().
*   **Unbuffered Output**: Implements an `Unbuffered` class to ensure that progress signals are flushed immediately to the extension [scripts/ghidra_decompile.py:10-22]().
*   **Resilience**: Wraps individual function decompilation in try-except blocks to ensure that a single failure does not abort the entire batch process [scripts/ghidra_decompile.py:49-52]().

For details, see [ghidra_decompile.py — Ghidra Headless Post-Script](#5.1).

---

## IDA Pro Batch Plugin

The `ida_batch_decompile.py` script is a multi-purpose tool that functions as an IDA Pro plugin, an IDA script (IDC replacement), or a command-line batch utility. It requires the Hex-Rays decompiler plugin to be present in the IDA installation.

### Key Components
| Component | Responsibility |
| :--- | :--- |
| `IdaLocation` | Wraps `idautils` functions to provide cross-reference (XREF) and stack variable metadata [scripts/ida_batch_decompile.py:41-62](). |
| `IdaHelper` | Provides static methods for enumerating imports and batch decompilation [scripts/ida_batch_decompile.py:133-151](). |
| `IdaDecompileBatchController` | Manages the lifecycle of the decompilation process when run in batch mode [scripts/ida_batch_decompile.py:206-207](). |

### Annotation Subsystem
Unlike the Ghidra script, the IDA script can enrich the output with metadata:
*   **XREF Annotations**: Injects comments into the decompiled output listing all callers of a function [scripts/ida_batch_decompile.py:153-171]().
*   **Stack Variable Analysis**: Extracts stack frame sizes and member offsets, converting them into JSON-formatted comments [scripts/ida_batch_decompile.py:179-198]().

For details, see [ida_batch_decompile.py — IDA Pro Batch Plugin](#5.2).

---

## Comparison of Capabilities

| Feature | Ghidra (`ghidra_decompile.py`) | IDA Pro (`ida_batch_decompile.py`) |
| :--- | :--- | :--- |
| **Primary API** | `ghidra.app.decompiler` | `idaapi`, `idautils`, `idc` |
| **Progress Reporting** | `#DECOMPILE-PROGRESS` via stderr | Standard IDA log/stdout |
| **Error Handling** | Per-function `try-except` | `DecompilationFailure` catch |
| **Metadata** | Function Names | XREFS, Stack Variables, Imports |
| **Compatibility** | Ghidra 9.x+ | IDA 6.x and 7.x (via compatibility layer) |

Sources: [scripts/ghidra_decompile.py:5-6](), [scripts/ida_batch_decompile.py:26-35]()

---

