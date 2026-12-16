<!-- source: DeepWiki mcp.deepwiki.com · repo tintinweb/vscode-decompiler · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/ghidra_decompile.py](scripts/ghidra_decompile.py)
- [scripts/ida_batch_decompile.py](scripts/ida_batch_decompile.py)
- [src/extension.js](src/extension.js)
- [src/features/commands/default.js](src/features/commands/default.js)
- [src/features/commands/ethereum.js](src/features/commands/ethereum.js)
- [src/features/decompile.js](src/features/decompile.js)
- [src/features/fs/fsProvider.js](src/features/fs/fsProvider.js)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the `vscode-decompiler` extension. It serves as a technical reference for engineers to map conceptual terminology to specific implementation entities.

## Core Concepts

### DecompileCtrl
The central orchestrator for the extension's decompilation logic. It manages the lifecycle of the virtual filesystem and dispatches decompilation requests to the appropriate command handlers.
*   **Implementation**: `DecompileCtrl` class in [src/features/decompile.js:16-91]().
*   **Key Functions**: 
    * `showDecompileWithProgress(uri)`: Handles the VS Code progress UI and output channel management [src/features/decompile.js:24-70]().
    * `decompile(uri, ...)`: Routes the request to a specific `CommandHandler` based on file extension [src/features/decompile.js:72-85]().

### decompileFs (Virtual File System)
A custom in-memory filesystem registered under the `decompileFs:/` URI scheme. It is used to present decompiled source code to the user without cluttering their local physical workspace.
*   **Implementation**: `DecompileMemFsProvider` in [src/features/fs/fsProvider.js:37-212]().
*   **Data Model**: Uses `Entry`, `File`, and `Directory` classes to represent the in-memory tree [src/features/fs/fsProvider.js:12-35]().
*   **Usage**: Accessed via `vscode.workspace.registerFileSystemProvider` during activation [src/extension.js:28-36]().

### CommandHandler
A registry that maps file extensions (e.g., `.jar`, `.apk`, `.evm`, or `*` for binaries) to specific command classes responsible for invoking external tools.
*   **Implementation**: `CommandHandler` class in `src/features/commands.js`.
*   **Registration**: Instantiated within the `DecompileCtrl` constructor [src/features/decompile.js:21-21]().

---

## Tool-Specific Terms

### Ghidra Headless (analyzeHeadless)
The command-line interface for Ghidra used by the extension to perform automated analysis and decompilation without launching the Ghidra GUI.
*   **Path Resolution**: Configured via `vscode-decompiler.tool.ghidra.path` [src/features/commands/default.js:36-36]().
*   **Automation**: Uses `scripts/ghidra_decompile.py` as a `-postScript` to extract C code [src/features/commands/default.js:117-117]().

### Panoramix
The decompilation engine used for Ethereum Virtual Machine (EVM) bytecode. It generates Python-like pseudocode from `.evm` files.
*   **Implementation**: `EthereumEvmCmd` class in [src/features/commands/ethereum.js:17-147]().
*   **Workspace**: Uses a local directory `~/.panoramix` for caching signatures [src/features/commands/ethereum.js:36-40]().

### IPC Signaling (#DECOMPILE-PROGRESS)
A string-based protocol used by helper scripts (running in external processes) to communicate progress back to the VS Code extension via `stderr`.
*   **Protocol**: `#DECOMPILE-PROGRESS,<current>,<total>,<function_name>` [scripts/ghidra_decompile.py:44-44]().
*   **Parsing**: Handled in the extension to update the `vscode.window.withProgress` UI [src/features/decompile.js:56-58]().

---

## System Mapping Diagrams

### Natural Language to Code Entity: Decompilation Flow
The following diagram maps the high-level user action to the specific code entities that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User: 'Right-click -> Decompile'"]
        B["Progress Bar"]
        C["Virtual Workspace"]
    end

    subgraph "Code Entity Space"
        A -->|"Triggers"| CMD["vscode-decompiler.decompile (src/extension.js)"]
        CMD -->|"Calls"| CTRL["DecompileCtrl.showDecompileWithProgress (src/features/decompile.js)"]
        CTRL -->|"Dispatches"| HANDLER["CommandHandler (src/features/commands.js)"]
        HANDLER -->|"Invokes"| BASE["BaseCommand._exec (src/features/commands/_basecommand.js)"]
        BASE -->|"Updates"| VFS["DecompileMemFsProvider (src/features/fs/fsProvider.js)"]
        VFS -->|"Populates"| C
        CTRL -->|"Reports"| B
    end
```
**Sources**: [src/extension.js:46-87](), [src/features/decompile.js:24-70](), [src/features/fs/fsProvider.js:71-94]()

### Data Flow: External Tool to VS Code UI
This diagram illustrates how data and status signals move from external decompiler processes back into the VS Code environment.

```mermaid
graph LR
    subgraph "External Process Space"
        TOOL["analyzeHeadless (Ghidra)"]
        SCRIPT["ghidra_decompile.py"]
        TOOL --- SCRIPT
    end

    subgraph "Extension Host (Node.js)"
        EXEC["BaseCommand._exec"]
        PARSER["ProgressCallback (src/features/decompile.js)"]
        MEMFS["DecompileMemFsProvider.writeFile"]
    end

    subgraph "VS Code UI"
        NOTIF["vscode.ProgressLocation.Notification"]
        EDITOR["TextDocument (decompileFs:/...)"]
    end

    SCRIPT -->|"stderr: #DECOMPILE-PROGRESS"| EXEC
    EXEC -->|"Stream Data"| PARSER
    PARSER -->|"progress.report()"| NOTIF
    SCRIPT -->|"stdout / File Output"| MEMFS
    MEMFS -->|"fireSoon()"| EDITOR
```
**Sources**: [scripts/ghidra_decompile.py:42-53](), [src/features/decompile.js:55-68](), [src/features/fs/fsProvider.js:200-211]()

---

## Technical Definitions Table

| Term | Definition | Reference |
| :--- | :--- | :--- |
| **Pending URI** | A workspace state mechanism used to store the target file URI during a workspace reload (required when adding the `decompileFs` folder). | [src/extension.js:52-55]() |
| **Unbuffered Stderr** | A Python wrapper used in helper scripts to ensure progress signals are sent immediately to Node.js without buffering. | [scripts/ghidra_decompile.py:10-22]() |
| **_fireSoon** | A private method in the MemFS provider that batches filesystem events (Created, Changed) to prevent UI flickering. | [src/features/fs/fsProvider.js:200-211]() |
| **ida_batch_decompile.py** | An IDA Pro plugin/script that handles batch decompilation and XREF annotation for the extension. | [scripts/ida_batch_decompile.py:5-16]() |
| **Ghidra Project** | A temporary directory created by the extension to house the Ghidra `.gpr` and `.rep` files during headless analysis. | [src/features/commands/default.js:101-104]() |

**Sources**: [src/extension.js](), [src/features/fs/fsProvider.js](), [scripts/ghidra_decompile.py](), [src/features/commands/default.js]()