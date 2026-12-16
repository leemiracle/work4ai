<!-- source: DeepWiki mcp.deepwiki.com · repo tintinweb/vscode-decompiler · page 3 Decompiler Backends · fetched 2026-11-16 -->

# Decompiler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/commands.js](src/features/commands.js)
- [src/features/decompile.js](src/features/decompile.js)

</details>



The `vscode-decompiler` extension employs a modular architecture for handling various file formats, delegating the actual decompilation logic to specialized backend classes. These backends serve as wrappers around external tools (like Ghidra, JADX, or Panoramix), managing the lifecycle of the decompilation process from input file ingestion to writing the final source code into the virtual filesystem.

### Backend Selection and Dispatch

The orchestration of backends is managed by the `DecompileCtrl` class [src/features/decompile.js:16-22](), which utilizes a `CommandHandler` to route files to the appropriate tool.

When a user initiates a decompilation, the system performs the following steps:
1. **Extension Extraction**: The file extension is extracted from the target URI [src/features/decompile.js:73-73]().
2. **Registry Lookup**: The `CommandHandler` maintains a mapping of file extensions to command instances [src/features/commands.js:25-36]().
3. **Dispatch**: The `DecompileCtrl.decompile` method invokes the `decompile` method of the matching backend [src/features/decompile.js:75-83]().

### Dispatch Logic Flow

The following diagram illustrates how the `DecompileCtrl` associates natural language file types with specific code entities in the `CommandHandler`.

**Decompiler Dispatch System**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User selects .class file"]
        B["User selects .exe file"]
        C["User selects .pyc file"]
    end

    subgraph "Code Entity Space: src/features/commands.js"
        D["CommandHandler.cmdForFileExtension"]
        E["JavaCmd"]
        F["DefaultCmd"]
        G["PythonCmd"]
        H["EthereumEvmCmd"]
        I["AndroidCmd"]
    end

    A -->|"Lookup"| D
    B -->|"Lookup"| D
    C -->|"Lookup"| D

    D -->|".class / .jar"| E
    D -->|"* (Fallback)"| F
    D -->|".pyc / .pyo"| G
    D -->|".evm"| H
    D -->|".apk"| I
```
Sources: [src/features/decompile.js:72-85](), [src/features/commands.js:15-38]()

### Common Patterns and Infrastructure

All backends inherit from a common base pattern (typically `BaseCommand`) and share several infrastructure requirements:

*   **Temporary Directories**: Most backends create local temporary workspaces to store intermediate artifacts (like Ghidra projects or JD-CLI output) before moving them to the VFS.
*   **Virtual File System (memFs)**: Once decompilation is complete, backends use `memFsFromFileSystem` to mirror the resulting directory structure into the `decompileFs:/` URI scheme [src/features/decompile.js:19-20]().
*   **Progress Callbacks**: Backends report status updates back to the UI via a `progressCallback`. This can include percentage increments or specific status messages [src/features/decompile.js:55-64]().
*   **Cancellation Support**: The `vscode.CancellationToken` is passed through to the backend, allowing the extension to terminate subprocesses (often via `SIGKILL`) if the user cancels the operation [src/features/decompile.js:29-32]().

### Backend Execution Architecture

This diagram shows the relationship between the UI progress reporting and the backend command execution.

**Backend Lifecycle and Feedback Loop**
```mermaid
sequenceDiagram
    participant DC as DecompileCtrl
    participant CH as CommandHandler
    participant BC as BaseCommand (Subclass)
    participant FS as DecompileMemFsProvider

    DC->>CH: get cmd for extension
    CH-->>DC: return CmdInstance
    DC->>BC: decompile(uri, progressCallback, token)
    activate BC
    BC->>BC: Create Temp Dir
    BC->>BC: Spawn Subprocess (External Tool)
    BC-->>DC: progressCallback(msg)
    DC-->>DC: progress.report(msg)
    BC->>FS: memFsFromFileSystem(tempDir)
    BC->>BC: Cleanup Temp Dir
    deactivate BC
    BC-->>DC: Decompilation Complete
```
Sources: [src/features/decompile.js:24-70](), [src/features/decompile.js:72-85]()

---

### Supported Backend Categories

#### [Native Binary Decompilation (Ghidra & IDA Pro)](#3.1)
The `DefaultCmd` handles native binaries (ELF, PE, Mach-O). It supports Ghidra's headless analyzer and IDA Pro's batch mode. It includes complex logic for 32/64-bit architecture detection and retry mechanisms.
For details, see [Native Binary Decompilation (Ghidra & IDA Pro)](#3.1).

#### [Java & Android Decompilation (JADX, JD-CLI, dex2jar)](#3.2)
Handled by `JavaCmd` and `AndroidCmd`, this pipeline manages `.class`, `.jar`, and `.apk` files. It utilizes a multi-stage process where APKs are converted to JARs via `dex2jar` before being processed by JADX or JD-CLI.
For details, see [Java & Android Decompilation (JADX, JD-CLI, dex2jar)](#3.2).

#### [Python Bytecode Decompilation (uncompyle6)](#3.3)
The `PythonCmd` backend targets `.pyc` and `.pyo` files. It primarily wraps `uncompyle6` and manages the specific naming conventions required for Python source restoration.
For details, see [Python Bytecode Decompilation (uncompyle6)](#3.3).

#### [EVM Bytecode Decompilation (Panoramix)](#3.4)
The `EthereumEvmCmd` provides decompilation for Ethereum Virtual Machine (EVM) bytecode. It uses a bundled version of the Panoramix engine and requires a local Python 3.8 environment.
For details, see [EVM Bytecode Decompilation (Panoramix)](#3.4).

Sources: [src/features/commands.js:9-13](), [src/features/commands.js:18-24]()

---

