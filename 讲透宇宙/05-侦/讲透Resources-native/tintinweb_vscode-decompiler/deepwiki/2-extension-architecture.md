<!-- source: DeepWiki mcp.deepwiki.com · repo tintinweb/vscode-decompiler · page 2 Extension Architecture · fetched 2026-11-16 -->

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/extension.js](src/extension.js)
- [src/features/decompile.js](src/features/decompile.js)

</details>



The `vscode-decompiler` extension is designed as an orchestrator that bridges the VS Code environment with various external decompilation tools (Ghidra, JADX, IDA Pro, etc.). It manages the lifecycle of decompilation tasks, provides a virtual workspace for output files, and handles the mapping of file types to specific decompiler backends.

## System Overview

The extension architecture revolves around three main components:
1.  **Extension Entry Point**: Manages activation, command registration, and state persistence.
2.  **DecompileCtrl**: The central orchestrator that manages the flow between user input, progress reporting, and backend execution.
3.  **Virtual File System (`decompileFs`)**: A custom `FileSystemProvider` that stores decompiled source code in memory, preventing clutter on the user's physical disk.

### Component Relationship

The following diagram illustrates how the core entities interact when a user triggers a decompilation command.

**Architecture Orchestration Flow**
```mermaid
graph TD
    subgraph "VS Code Environment"
        A["package.json"] -- "registers" --> B["onActivate()"]
        B -- "instantiates" --> C["DecompileCtrl"]
        D["Explorer Context Menu"] -- "triggers" --> E["vscode-decompiler.decompile"]
    end

    subgraph "Extension Logic (src/)"
        E -- "calls" --> F["DecompileCtrl.showDecompileWithProgress()"]
        F -- "requests tool from" --> G["CommandHandler"]
        G -- "dispatches to" --> H["BaseCommand Subclasses"]
        H -- "writes to" --> I["DecompileMemFsProvider"]
    end

    subgraph "External Tools"
        H -- "spawns" --> J["External Process (Ghidra/JADX/etc.)"]
        J -- "returns output" --> H
    end

    I -- "reveals in" --> K["Virtual Workspace Folder"]
```
Sources: [src/extension.js:24-46](), [src/features/decompile.js:16-22](), [src/features/decompile.js:72-85]()

---

## Core Components

### 1. Extension Entry Point & Lifecycle
The extension activates when a user interacts with a supported file or explicitly invokes a decompiler command. It uses `workspaceState` to handle the "Reload Window" requirement when the virtual filesystem is first initialized, ensuring that the decompilation process resumes automatically after the workspace refresh.

For details, see [Extension Entry Point & Lifecycle](#2.1).

**Sources:** [src/extension.js:24-124](), [package.json:47-52]()

### 2. DecompileCtrl Orchestrator
`DecompileCtrl` is the primary class defined in `src/features/decompile.js`. It acts as the glue between the VS Code UI and the decompilation logic. Its responsibilities include:
*   **Progress Management**: Using `vscode.window.withProgress` to show real-time feedback [src/features/decompile.js:24-70]().
*   **Tool Selection**: Consulting the `CommandHandler` to determine which backend to use based on the file extension [src/features/decompile.js:72-85]().
*   **Workspace Management**: Adding the `decompileFs:/` URI to the VS Code workspace folders to make decompiled files visible to the user [src/features/decompile.js:87-89]().

**Sources:** [src/features/decompile.js:16-91]()

### 3. Virtual File System (decompileFs)
To provide a seamless experience without writing temporary files to the user's project directory, the extension implements a custom `FileSystemProvider` registered under the `decompileFs` scheme. This allows decompiled code to be viewed, searched, and managed as if it were on disk, while remaining entirely in-memory.

For details, see [Virtual File System (decompileFs)](#2.2).

**Sources:** [src/extension.js:28-36](), [src/features/decompile.js:19-20]()

### 4. Command Dispatch & Settings
The `CommandHandler` maps file extensions (e.g., `.class`, `.apk`, `.exe`) to specific command classes. These classes encapsulate the logic for calling external binaries and parsing their output. Configuration for these tools is managed via the standard VS Code settings mechanism.

For details, see [Command Dispatch & Settings](#2.3).

**Sources:** [src/features/commands.js:1-20](), [package.json:66-134]()

---

## Execution Logic

The following diagram maps the Natural Language concepts of "Selection" and "Execution" to the specific Code Entities that handle them.

**Logic Mapping: Request to Execution**
```mermaid
graph LR
    subgraph "Selection Logic"
        Ext["File Extension"] --> CH["CommandHandler"]
        CH --> Map["cmdForFileExtension"]
    end

    subgraph "Execution Logic"
        Map -- ".jar/.class" --> JavaCmd["JavaCmd"]
        Map -- ".apk" --> AndroidCmd["AndroidCmd"]
        Map -- ".pyc" --> PythonCmd["PythonCmd"]
        Map -- "*" --> DefaultCmd["DefaultCmd (Ghidra/IDA)"]
    end

    subgraph "Output Handling"
        JavaCmd & AndroidCmd & PythonCmd & DefaultCmd -- "executes" --> _exec["BaseCommand._exec()"]
        _exec -- "pipes to" --> MemFs["DecompileMemFsProvider"]
    end
```
Sources: [src/features/decompile.js:72-85](), [src/features/commands.js:1-20]()

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `DecompileCtrl` | Manages progress UI and workspace folder injection. |
| **Registry** | `CommandHandler` | Maintains the mapping of file extensions to command classes. |
| **FileSystem** | `DecompileMemFsProvider` | Implements the `vscode.FileSystemProvider` for the `decompileFs` scheme. |
| **Base Logic** | `BaseCommand` | Abstract class providing shared execution and path handling utilities. |

**Sources:** [src/features/decompile.js:16-22](), [src/extension.js:25-36]()

---

