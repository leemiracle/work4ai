# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [images/icon.png](images/icon.png)
- [images/icon.svg](images/icon.svg)
- [package.json](package.json)

</details>



The `vscode-decompiler` extension provides a unified interface for decompiling various executable formats directly within Visual Studio Code. It orchestrates a collection of specialized external tools—ranging from industrial-strength reverse engineering suites like Ghidra and IDA Pro to language-specific tools like JADX and Panoramix—to transform binary artifacts into human-readable source code.

The extension manages the complexities of tool invocation, temporary file management, and results visualization by presenting decompiled code in a dedicated virtual workspace [README.md:24-24]().

## Supported Formats & Backends

The extension supports a wide array of file formats by mapping file extensions to specific command handlers and external tools [package.json:6-30]().

| Format | Category | Primary Tools |
| :--- | :--- | :--- |
| `ELF`, `PE`, `MACH-O` | Native Binaries | Ghidra (Default), IDA Pro (Experimental) |
| `.jar`, `.class` | Java | JADX, JD-CLI |
| `.apk` | Android | JADX, dex2jar + JD-CLI |
| `.pyc`, `.pyo` | Python | uncompyle6 |
| `.evm` | Ethereum | Panoramix |

Sources: [README.md:11-20](), [package.json:105-132]()

## System Architecture

The extension is built around a central orchestrator, the `DecompileCtrl`, which coordinates the interaction between the VS Code UI, the Virtual File System (VFS), and the various `CommandHandler` backends.

### High-Level Subsystems

The following diagram illustrates how the core components interact to process a decompilation request.

**System Orchestration Flow**
```mermaid
graph TD
    subgraph "VS Code UI Space"
        A["Explorer Context Menu"] -- "vscode-decompiler.decompile" --> B["Extension Entry (extension.js)"]
    end

    subgraph "Orchestration Layer"
        B --> C["DecompileCtrl (features/decompile.js)"]
        C --> D["CommandHandler Registry (features/commands.js)"]
    end

    subgraph "Virtual File System"
        E["decompileFs:/ (DecompileMemFsProvider)"]
    end

    subgraph "Execution Layer"
        D -- "Instantiates" --> F["BaseCommand (features/commands.js)"]
        F -- "Spawns" --> G["External Tool (Ghidra/JADX/etc.)"]
        G -- "Writes to" --> H["Temporary Local Storage"]
        H -- "Mirrored to" --> E
    end

    C -- "Mounts VFS to" --> I["VS Code Workspace"]
```
Sources: [src/extension.js:46-52](), [package.json:135-142](), [src/features/decompile.js:20-30]()

### Command Dispatch Mapping

The extension uses a registry pattern to map file types to the appropriate execution logic.

**Command Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space (features/commands.js)"
        REG["CommandHandler Registry"]
        BC["BaseCommand"]
        DC["DefaultCmd (Native)"]
        JC["JavaCmd (Java)"]
        AC["AndroidCmd (APK)"]
        PC["PythonCmd (Python)"]
        EC["EthereumEvmCmd (EVM)"]
    end

    subgraph "File Extensions"
        EXT1[".exe / .elf"] --> DC
        EXT2[".jar / .class"] --> JC
        EXT3[".apk"] --> AC
        EXT4[".pyc"] --> PC
        EXT5[".evm"] --> EC
    end

    DC -- "inherits" --> BC
    JC -- "inherits" --> BC
    AC -- "inherits" --> BC
    PC -- "inherits" --> BC
    EC -- "inherits" --> BC
```
Sources: [src/features/commands.js:1-100]()

## External Dependencies

While some tools are bundled, others require manual installation and configuration in VS Code settings [package.json:66-134]().

*   **Java (11+):** Required for the core extension and Java/Android tools [README.md:50-51]().
*   **Ghidra:** Required for native binary decompilation. The path to `analyzeHeadless` must be configured [README.md:57-60]().
*   **Python (3.8+):** Required for Python and EVM decompilation [README.md:81-84]().
*   **Bundled Tools:** JADX, JD-CLI, and Panoramix are included within the extension's `bundled_tools/` directory [README.md:51-51]().

For detailed setup instructions, see **[Getting Started & Configuration](#1.1)**.

## Key Features

*   **Virtual File System:** Decompiled results are served via the `decompileFs:/` scheme, preventing clutter in the local physical workspace [package.json:48-48]().
*   **Multi-select Support:** Users can select multiple files in the explorer to trigger parallel decompilation jobs [CHANGELOG.md:38-41]().
*   **Reload Resilience:** The extension uses `workspaceState` to track pending decompilations, allowing it to resume operations if VS Code reloads during a workspace update [CHANGELOG.md:33-36]().
*   **Error Reporting:** Failures from external tools are captured and piped to the VS Code Output channel for debugging [CHANGELOG.md:4-6]().

For a history of features and fixes, see **[Changelog & Version History](#1.2)**.

Sources: [README.md:24-26](), [package.json:47-52](), [CHANGELOG.md:1-50]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscodeignore](.vscodeignore)
- [README.md](README.md)
- [package.json](package.json)

</details>



The `vscode-decompiler` extension provides a seamless interface for decompiling various binary formats directly within VS Code. It acts as an orchestrator for external tools like Ghidra, IDA Pro, JADX, and Panoramix, managing their execution environments and presenting the output in a virtual filesystem.

## Prerequisites

To use the extension, your system must meet specific language runtime requirements. While many tools are bundled, the underlying runtimes are not.

### Core Runtimes
*   **Java (11+)**: Required for Ghidra, JADX, JD-CLI, and dex2jar [README.md:50-51](). Java must be available in your system `PATH`.
*   **Python (3.8+)**: Required for EVM decompilation (Panoramix) [README.md:81-82]() and Python bytecode decompilation (`uncompyle6`) [README.md:72-73]().

### External Tool Installation
Certain tools require manual installation or specific environment setups:
1.  **Ghidra**: Must be installed separately. The extension requires the `analyzeHeadless` script [README.md:57-59]().
2.  **uncompyle6**: Must be installed via pip: `pip3 install uncompyle6` [README.md:72-73]().
3.  **Panoramix Dependencies**: Requires specific Python packages for the bundled engine: `pip install coloredlogs requests web3 timeout_decorator` [README.md:84-84]().

---

## System Configuration & Data Flow

The extension's configuration is managed through VS Code's `package.json` contributions. The `DecompileCtrl` orchestrator reads these settings to determine which tool to invoke and where those tools are located on the host system.

### Configuration Data Flow
The following diagram illustrates how user settings in VS Code flow into the extension's command dispatch logic.

**Configuration Resolution Diagram**
```mermaid
graph TD
    subgraph "VS Code Configuration Space"
        UserSetting["settings.json"]
        PackageJSON["package.json (contributes.configuration)"]
    end

    subgraph "Extension Logic Space"
        SettingsJS["src/features/settings.js"]
        DecompileCtrl["DecompileCtrl (src/features/decompile.js)"]
        CmdRegistry["CommandHandler (src/features/commands.js)"]
    end

    PackageJSON -->|defines| UserSetting
    UserSetting -->|read by| SettingsJS
    SettingsJS -->|provides paths/selections| DecompileCtrl
    DecompileCtrl -->|instantiates| CmdRegistry
    CmdRegistry -->|executes| ExternalTool["External Binary (Ghidra/JADX/etc)"]

    style UserSetting stroke-dasharray: 5 5
```
**Sources:** [package.json:66-133](), [README.md:92-104]()

---

## Configuration Schema

The extension defines several configuration properties under the `vscode-decompiler` namespace. These allow users to override default tool paths and select preferred backends for specific file types.

### Tool Path Settings
These settings point to the executable binaries on the local machine.

| Property | Description | Default |
| :--- | :--- | :--- |
| `vscode-decompiler.tool.ghidra.path` | Path to `ghidra/support/analyzeHeadless` | `""` (Uses PATH) |
| `vscode-decompiler.tool.idaPro.path` | Path to `IDA/idaw.exe` (Windows Only) | `""` |
| `vscode-decompiler.tool.jdcli.path` | Path to `jd-cli` executable | `""` (Bundled) |
| `vscode-decompiler.tool.dex2jar.path` | Path to `dex2jar` executable | `""` (Bundled) |
| `vscode-decompiler.tool.jadx.path` | Path to `jadx` executable | `""` (Bundled) |
| `vscode-decompiler.tool.uncompyle.path` | Path to `uncompyle6` executable | `"uncompyle6"` |
| `vscode-decompiler.tool.python38.path` | Path to Python 3.8+ for EVM tools | `""` |

**Sources:** [package.json:70-104]()

### Decompiler Selection Settings
These settings define which backend is used when multiple options are available for a file type.

| Property | Options | Default |
| :--- | :--- | :--- |
| `vscode-decompiler.default.decompiler.selected` | `ghidra`, `idaPro`, `idaPro legacy` | `ghidra` |
| `vscode-decompiler.java.decompiler.selected` | `jadx`, `jd-cli` | `jd-cli` |
| `vscode-decompiler.apk.decompiler.selected` | `jadx`, `jd-cli` | `jadx` |

**Sources:** [package.json:105-132]()

---

## Initialization Sequence

When a user triggers the `vscode-decompiler.decompile` command [package.json:56-59](), the extension follows a specific lifecycle to prepare the environment.

**Activation and Command Dispatch**
```mermaid
sequenceDiagram
    participant User
    participant VSCode as VS Code (Explorer Context)
    participant Ext as src/extension.js
    participant Ctrl as DecompileCtrl (src/features/decompile.js)
    participant FS as DecompileMemFsProvider (src/features/decompileFs.js)

    User->>VSCode: Right-click -> Decompile
    VSCode->>Ext: activate()
    Ext->>Ctrl: decompile(uri)
    Ctrl->>FS: register() "decompileFs:/"
    Ctrl->>Ctrl: Resolve Command Class (src/features/commands.js)
    Ctrl->>FS: Write decompiled files
    FS-->>VSCode: Update Workspace
```

### Key Implementation Details
1.  **Extension Activation**: The extension activates on the `decompileFs` filesystem scheme or when the decompile command is invoked [package.json:47-52]().
2.  **Workspace State**: The extension uses `workspaceState` to track `pendingUri` during decompilation, ensuring that if VS Code reloads, the state is preserved [README.md:24-25]().
3.  **Virtual Filesystem**: Decompiled results are not written directly to the user's project directory. Instead, they are stored in a `DecompileMemFsProvider` registered under the `decompileFs` scheme [package.json:48](). This keeps the local workspace clean while allowing the user to browse and "Download" files to their local disk [README.md:24-25]().

**Sources:** [package.json:46-65](), [README.md:22-26]()

---

# Page: Changelog & Version History

# Changelog & Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page documents the evolution of the `vscode-decompiler` extension. It tracks the introduction of new decompiler backends, improvements to the orchestration logic within `DecompileCtrl`, and critical bug fixes related to cross-platform path handling and workspace state persistence.

## Version 0.1.0: Error Reporting & Tool Updates

The primary focus of this release was improving the observability of the decompilation pipeline. Previously, failures in external tools often resulted in silent errors or generic VS Code notifications.

### Enhanced Error Reporting
A new mechanism was implemented to capture `stderr` from external tool processes and pipe it into a dedicated VS Code Output Channel [CHANGELOG.md:4-4](). This allows users to diagnose issues like missing Java runtimes, architecture mismatches in Ghidra, or Python dependency errors directly within the editor.

### Resilience in Ghidra Automation
The `ghidra_decompile.py` script was updated with more robust exception handling [CHANGELOG.md:8-8](). When iterating through functions in a binary, the script now continues processing the remaining functions even if the Ghidra `DecompInterface` fails on a specific symbol.

### Dependency Updates
*   **JADX**: Updated to version 1.4.2 [CHANGELOG.md:9-9]().
*   **JD-CLI**: Updated to version 1.2.1 [CHANGELOG.md:10-10]().

**Sources:**
*   [CHANGELOG.md:3-12]()

---

## Version 0.0.7: EVM Support & API Expansion

This version introduced support for smart contract decompilation and expanded the command set to allow for programmatic decompilation of arbitrary buffers.

### New Features
*   **Ethereum EVM Support**: Integration of the Panoramix decompiler for `.evm` bytecode files [CHANGELOG.md:18-18]().
*   **`decompileShowContent` Command**: Introduced a new command `vscode-decompiler.decompileShowContent` [CHANGELOG.md:19-19](). Unlike the standard `decompile` command which operates on a `Uri` from the filesystem, this variant allows other extensions or internal processes to pass raw file content directly to the decompiler logic.

### Structural Refactoring
The codebase underwent a significant maintenance refactor to decouple the command handling logic from the VS Code UI components [CHANGELOG.md:20-20](). This facilitated the registration of new backends like `EthereumEvmCmd` and `PythonCmd`.

**Sources:**
*   [CHANGELOG.md:17-20]()

---

## Version 0.0.6: Python Support & Windows Fixes

Version 0.0.6 addressed several platform-specific bugs on Windows and expanded the range of supported file formats.

### New Backends
*   **Python Bytecode**: Added support for decompiling `.pyc` and `.pyo` files using `uncompyle6` [CHANGELOG.md:23-23]().
*   **Legacy IDA Pro**: Added support for IDA Pro versions $\le$ 6.6 on Windows via the `hexx` plugin [CHANGELOG.md:24-24]().

### Windows Path & Execution Fixes
*   **Toolpath Escaping**: Fixed a bug where spaces in the path to an external tool (e.g., `C:\Program Files\...`) would break the shell invocation [CHANGELOG.md:26-26](). This was addressed in the `BaseCommand._exec` utility.
*   **Line Endings**: Fixed mixed line-ending issues specifically occurring when Ghidra output was processed on Windows hosts [CHANGELOG.md:27-27]().

### Process Management
*   **Cancellation**: The "Cancel" button in the VS Code progress notification was connected to the underlying process, though the implementation noted that `killtree` was not yet fully utilized to clean up child processes of the decompiler [CHANGELOG.md:28-28]().
*   **Read-only Mode**: Disabled mandatory read-only mode for files inside the `decompileFs:/` virtual filesystem, allowing users to annotate or modify decompiled code locally [CHANGELOG.md:29-29]().

**Sources:**
*   [CHANGELOG.md:22-30]()

---

## Version 0.0.5: Workspace State Reliability

This release focused on the "Reload Lifecycle" managed by the `DecompileCtrl` and `extension.js`.

### Logic Flow: Command Replay
When the extension triggers a decompilation, VS Code may reload the workspace to include the `decompileFs` virtual root. To prevent the user from having to click "Decompile" twice, the extension stores the target `Uri` in `workspaceState` [CHANGELOG.md:34-34]().

### Corruption Safeguards
Version 0.0.5 added safeguards to ignore corrupt `workspaceState` data [CHANGELOG.md:33-35](). If the state becomes malformed, the extension now clears the pending command instead of entering a crash loop upon activation.

### Implementation Diagram: State Recovery
The following diagram illustrates how `DecompileCtrl` handles the reload state during the `activate` lifecycle in `src/extension.js`.

**System State Recovery Flow**
```mermaid
graph TD
    subgraph "Extension_Activation"
        A["activate()"] --> B["new DecompileCtrl(context)"]
        B --> C["DecompileCtrl.onActivate()"]
    end

    subgraph "State_Handling"
        C --> D{"Check pendingUri?"}
        D -- "Valid URI" --> E["Execute decompile(pendingUri)"]
        D -- "Corrupt/Expired" --> F["Clear workspaceState"]
        D -- "None" --> G["Wait for User Command"]
    end

    subgraph "Code_Entities"
        E --> H["src/features/decompile.js: DecompileCtrl"]
        F --> I["vscode.ExtensionContext.workspaceState"]
    end
```

**Sources:**
*   [CHANGELOG.md:32-35]()

---

## Version 0.0.4: Multi-Select Parallelism

Version 0.0.4 introduced the ability to decompile multiple files simultaneously.

### Parallel Execution
The extension was updated to handle arrays of URIs passed from the VS Code explorer context menu [CHANGELOG.md:38-39](). Each selected file triggers an independent instance of the relevant `CommandHandler` (e.g., `JavaCmd` or `DefaultCmd`). These tasks run in parallel, each managed by its own VS Code progress window.

**Sources:**
*   [CHANGELOG.md:37-41]()

---

## Summary of Major Version Milestones

| Version | Key Contribution | Impacted Code Entities |
| :--- | :--- | :--- |
| **0.1.0** | Error Observability | `src/features/commands.js`, `scripts/ghidra_decompile.py` |
| **0.0.7** | EVM & Buffer Support | `src/features/commands.js` (`EthereumEvmCmd`), `src/extension.js` |
| **0.0.6** | Python & Windows Fixes | `src/features/commands.js` (`PythonCmd`, `BaseCommand._exec`) |
| **0.0.5** | State Resilience | `src/features/decompile.js` (`DecompileCtrl`) |
| **0.0.2** | IDA Pro Support | `src/features/commands.js` (`DefaultCmd`), `scripts/ida_batch_decompile.py` |
| **0.0.1** | Initial Release | `src/extension.js`, `src/features/decompileFs.js` |

**Sources:**
*   [CHANGELOG.md:1-50]()

---

# Page: Extension Architecture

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

# Page: Extension Entry Point & Lifecycle

# Extension Entry Point & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/extension.js](src/extension.js)
- [src/features/decompile.js](src/features/decompile.js)

</details>



The extension entry point manages the lifecycle of the decompilation process, from initial activation and command registration to handling workspace reloads. It bridges the VS Code UI with the underlying decompiler logic via the `DecompileCtrl` orchestrator.

## Extension Activation

The extension is activated via the `onActivate` function in `src/extension.js`. This function initializes the primary controller, registers the virtual file system provider, and sets up the command handlers.

### Key Responsibilities during Activation
1.  **Controller Initialization**: A new instance of `DecompileCtrl` is created [src/extension.js:25-25]().
2.  **VFS Registration**: The `decompileFs` scheme is registered using the `memFs` instance from the controller [src/extension.js:27-36]().
3.  **Command Registration**: Two primary commands are registered: `vscode-decompiler.decompile` and `vscode-decompiler.decompileShowContent` [src/extension.js:46-107]().
4.  **State Recovery**: The extension checks for pending decompilation tasks that may have been interrupted by a workspace reload [src/extension.js:109-123]().

### Activation Data Flow
The following diagram illustrates the relationship between the VS Code activation event and the instantiation of core entities.

**Activation Entity Mapping**
```mermaid
graph TD
    subgraph "VS Code Environment"
        A["onActivate(context)"]
    end

    subgraph "src/extension.js"
        B["DecompileCtrl Instance"]
        C["vscode-decompiler.decompile"]
        D["vscode-decompiler.decompileShowContent"]
    end

    subgraph "src/features/decompile.js"
        E["DecompileCtrl Class"]
        F["DecompileMemFsProvider"]
        G["CommandHandler"]
    end

    A --> B
    B -- "instantiates" --> E
    E -- "owns" --> F
    E -- "owns" --> G
    A --> C
    A --> D
```
Sources: [src/extension.js:24-47](), [src/features/decompile.js:16-22]()

## Command Registration

The extension registers two user-facing commands that serve as the entry points for decompilation.

### 1. `vscode-decompiler.decompile`
This is the primary command used to decompile files from the explorer or active editor [src/extension.js:47-87]().
- **Multi-select Support**: It handles both single `uriItem` and `multiSelectUriItems` [src/extension.js:48-48]().
- **Workspace Validation**: If the `decompileFs:/` virtual workspace is not currently open, it saves the target URIs to the `workspaceState` and triggers a workspace reload via `decompileCtrl.reveal()` [src/extension.js:50-57]().
- **Execution**: Iterates through targets and calls `decompileCtrl.showDecompileWithProgress(uri)` [src/extension.js:59-60]().

### 2. `vscode-decompiler.decompileShowContent`
Allows decompiling raw string content without a physical file on disk [src/extension.js:91-107]().
- **Temporary Storage**: Uses the `tmp` library to create a temporary directory and write the content to a file [src/extension.js:96-101]().
- **Proxy Execution**: Once the file is written, it executes the standard `vscode-decompiler.decompile` command pointing to the temporary file [src/extension.js:102-102]().
- **Cleanup**: Invokes the `cleanupCallback` to remove the temporary file after the command is dispatched [src/extension.js:103-103]().

Sources: [src/extension.js:46-107]()

## The PendingUri Mechanism

Because VS Code requires a workspace reload to add a new `WorkspaceFolder` (like `decompileFs:/`), the extension uses a "pending URI" mechanism to persist state across reloads.

1.  **Persistence**: When a decompile command is issued but the VFS is not revealed, the URIs and a timestamp are stored in `context.workspaceState` under the key `vscodeDecompiler.pendingUri` [src/extension.js:52-52]().
2.  **Reload**: `decompileCtrl.reveal()` is called to add the virtual folder, which triggers a VS Code reload [src/features/decompile.js:87-89]().
3.  **Recovery**: Upon reactivation, the extension checks the `pendingUri` [src/extension.js:111-111](). If the timestamp is within a 30-second grace period, it automatically re-triggers the decompilation command for those items [src/extension.js:114-118]().

**State Persistence Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant E as src/extension.js
    participant S as context.workspaceState
    participant V as VS Code API

    U->>E: Execute 'decompile'
    E->>V: getWorkspaceFolder("decompileFs:/")
    V-->>E: null (Not Initialized)
    E->>S: update("vscodeDecompiler.pendingUri", URIs)
    E->>V: updateWorkspaceFolders (Add decompileFs)
    Note over V: VS Code Reloads Window
    V->>E: activate()
    E->>S: get("vscodeDecompiler.pendingUri")
    S-->>E: URIs
    E->>V: executeCommand("decompile", URIs)
```
Sources: [src/extension.js:50-57](), [src/extension.js:109-123](), [src/features/decompile.js:87-89]()

## DecompileCtrl Class

The `DecompileCtrl` class, defined in `src/features/decompile.js`, is the central orchestrator that manages the Virtual File System, the Command Handler, and the UI progress reporting.

### Implementation Details
- **Constructor**: Initializes the `DecompileMemFsProvider` and the `CommandHandler` [src/features/decompile.js:18-22]().
- **showDecompileWithProgress(uri)**: Wraps the decompilation logic in a `vscode.window.withProgress` notification [src/features/decompile.js:24-25](). It also manages the `decompiler.tool` output channel for error logging [src/features/decompile.js:41-51]().
- **decompile(uri, ...)**: Resolves the appropriate tool based on the file extension by querying the `commandHandler.cmdForFileExtension` map [src/features/decompile.js:72-78](). If no specific tool matches, it falls back to the default handler (`*`) [src/features/decompile.js:80-83]().

### Data Flow: Decompilation Request
```mermaid
graph LR
    subgraph "UI Layer"
        A["showDecompileWithProgress(uri)"]
    end

    subgraph "Orchestration"
        B["decompile(uri, ...)"]
        C["CommandHandler"]
    end

    subgraph "Backend Dispatch"
        D["JavaCmd"]
        E["PythonCmd"]
        F["DefaultCmd (Ghidra/IDA)"]
    end

    A --> B
    B --> C
    C -- "ext lookup" --> D
    C -- "ext lookup" --> E
    C -- "fallback '*'" --> F
```
Sources: [src/features/decompile.js:24-85](), [src/features/decompile.js:18-22]()

---

# Page: Virtual File System (decompileFs)

# Virtual File System (decompileFs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/fs/fsProvider.js](src/features/fs/fsProvider.js)
- [src/features/fs/fsProviderTools.js](src/features/fs/fsProviderTools.js)

</details>



The `vscode-decompiler` extension utilizes a custom in-memory Virtual File System (VFS) to manage decompiled source code without necessarily writing it to the user's physical workspace immediately. This system is registered under the `decompileFs:/` URI scheme and allows the extension to present decompiled artifacts as if they were local files, supporting standard VS Code features like the Explorer view, syntax highlighting, and editor management.

### Data Model and Entry Types

The VFS is built on a hierarchical tree of entries. Every object in the file system inherits from a base `Entry` class, which tracks standard metadata required by the `vscode.FileStat` interface.

| Class | Description | Key Properties |
| :--- | :--- | :--- |
| `Entry` | Base class for all VFS objects. | `type`, `ctime`, `mtime`, `size`, `name` |
| `File` | Represents a file containing decompiled data. | `type: File`, `data: Buffer` |
| `Directory` | Represents a folder containing other entries. | `type: Directory`, `entries: Map<string, File \| Directory>` |

The `Directory` class uses a JavaScript `Map` to store its children, allowing for efficient O(1) lookups of files and subdirectories by their name [src/features/fs/fsProvider.js:29-35]().

### DecompileMemFsProvider Implementation

The `DecompileMemFsProvider` class implements the `vscode.FileSystemProvider` interface. It manages the root of the virtual file system and provides methods for standard file operations [src/features/fs/fsProvider.js:37-46]().

#### Key Lifecycle and Lookup Methods

*   **`_lookup(uri, silent)`**: The core traversal logic. It splits the URI path by `/` and iterates through the `Directory` tree. If a path segment is missing, it either returns `undefined` (if `silent` is true) or throws a `FileNotFound` error [src/features/fs/fsProvider.js:147-168]().
*   **`writeFile(uri, content, options)`**: Handles the creation or updating of virtual files. It looks up the parent directory, validates permissions (create/overwrite flags), and updates the file's `mtime` and `size` before storing the raw `Buffer` [src/features/fs/fsProvider.js:71-94]().
*   **`createDirectory(uri)`**: Creates a new `Directory` entry and attaches it to the parent. It also increments the parent's size and updates its modification time [src/features/fs/fsProvider.js:133-143]().

#### Event Buffering via _fireSoon

To prevent performance degradation during bulk operations (e.g., when a decompiler outputs hundreds of files), the provider implements an event buffering mechanism. Instead of firing a change event for every single file write, it aggregates events.

1.  Events are pushed into `this._bufferedEvents` [src/features/fs/fsProvider.js:201]().
2.  A 5ms timeout is set via `setTimeout` [src/features/fs/fsProvider.js:207-210]().
3.  Subsequent calls within that 5ms window reset the timer [src/features/fs/fsProvider.js:203-205]().
4.  Once the timer expires, all accumulated events are fired at once via `this._emitter.fire()` [src/features/fs/fsProvider.js:208]().

**Sources:**
* [src/features/fs/fsProvider.js:12-35]() (Entry Model)
* [src/features/fs/fsProvider.js:37-212]() (Provider Implementation)

### Mapping VFS Logic to Code Entities

The following diagram illustrates how the abstract concepts of a file system are mapped to specific class instances and internal methods within the `decompileFs` implementation.

**VFS Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Virtual File"]
        B["Virtual Directory"]
        C["File Events"]
        D["Path Resolution"]
    end

    subgraph "Code Entity Space (fsProvider.js)"
        A --> E["class File"]
        B --> F["class Directory"]
        C --> G["_fireSoon()"]
        D --> H["_lookup()"]
        
        F -- "holds" --> I["this.entries: Map"]
        G -- "aggregates" --> J["_bufferedEvents: FileChangeEvent[]"]
        H -- "validates" --> K["vscode.FileSystemError"]
    end
```
**Sources:**
* [src/features/fs/fsProvider.js:22-35]() (File/Directory Classes)
* [src/features/fs/fsProvider.js:147-168]() (_lookup Logic)
* [src/features/fs/fsProvider.js:200-211]() (_fireSoon Logic)

### Mirroring Physical Directories (memFsFromFileSystem)

Decompilers often output results to a temporary directory on the physical disk. The utility function `memFsFromFileSystem` is used to recursively mirror these physical files into the `decompileFs` VFS.

#### Execution Flow

1.  **Anchor Creation**: It creates a base directory in the VFS named after the `anchor` (usually the name of the binary being decompiled) [src/features/fs/fsProviderTools.js:45]().
2.  **Recursive Traversal**: The `getFiles` inner function uses `fs.readdir` to scan the physical `srcPath` [src/features/fs/fsProviderTools.js:22-27]().
3.  **VFS Synchronization**:
    *   For every physical directory found, it calls `memFs.createDirectory` with a `decompileFs:/` URI [src/features/fs/fsProviderTools.js:24]().
    *   For every physical file, it reads the content into a `Buffer` and calls `memFs.writeFile` [src/features/fs/fsProviderTools.js:33-37]().
4.  **URI Normalization**: All paths are processed through `normalizePlatformUri` to ensure backslashes (Windows) are converted to forward slashes for URI compatibility [src/features/fs/fsProviderTools.js:16-18]().

**Mirroring Data Flow**
```mermaid
graph LR
    subgraph "Physical Disk (Temp Dir)"
        PD["/tmp/decomp_123/"]
        PF["/tmp/decomp_123/main.c"]
    end

    subgraph "memFsFromFileSystem Utility"
        direction TB
        M1["readdir(dir)"]
        M2["stat(res).isDirectory()"]
        M3["fs.readFileSync(res)"]
    end

    subgraph "Virtual File System (decompileFs)"
        VD["decompileFs:/anchor/"]
        VF["decompileFs:/anchor/main.c"]
    end

    PD --> M1
    M1 --> M2
    M2 -- "Yes" --> VD
    M2 -- "No" --> M3
    M3 --> VF
```

**Sources:**
* [src/features/fs/fsProviderTools.js:16-18]() (normalizePlatformUri)
* [src/features/fs/fsProviderTools.js:20-47]() (memFsFromFileSystem)

### Integration with VS Code

The VFS is integrated into the extension during activation. It is registered using `vscode.workspace.registerFileSystemProvider`. This allows the rest of the extension to use `vscode.workspace.fs` or standard URI-based commands to interact with decompiled code.

| Operation | VFS Interaction |
| :--- | :--- |
| **Opening a File** | `vscode.workspace.openTextDocument(Uri.parse('decompileFs:/...'))` triggers `readFile()` [src/features/fs/fsProvider.js:63](). |
| **Explorer Refresh** | `_fireSoon` triggers `onDidChangeFile` [src/features/fs/fsProvider.js:45](), causing VS Code to call `readDirectory()` [src/features/fs/fsProvider.js:52](). |
| **Metadata Check** | VS Code calls `stat()` [src/features/fs/fsProvider.js:48]() to determine if a URI is a file or directory and to get its size. |

**Sources:**
* [src/features/fs/fsProvider.js:45-59]() (Event and Directory reading)
* [src/features/fs/fsProvider.js:63-94]() (File I/O)

---

# Page: Command Dispatch & Settings

# Command Dispatch & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/commands.js](src/features/commands.js)
- [src/features/commands/_basecommand.js](src/features/commands/_basecommand.js)

</details>



The command dispatch system is the bridge between the high-level VS Code UI and the specialized decompiler backends. It manages the lifecycle of external processes, maps file extensions to appropriate decompiler classes, and provides a centralized configuration accessor for extension settings.

## CommandHandler Registry

The `CommandHandler` class acts as the central registry for all decompilation logic. It initializes a suite of command objects and builds an internal mapping to route files to the correct decompiler based on their extension.

### Initialization and Mapping
During instantiation, the `CommandHandler` creates instances of all supported command classes and iterates through their supported extensions to populate a lookup table.

| Class | Supported Formats (Examples) | File Path |
| :--- | :--- | :--- |
| `DefaultCmd` | ELF, PE, MACH-O (Native Binaries) | [src/features/commands.js:9-9]() |
| `JavaCmd` | .class, .jar | [src/features/commands.js:10-10]() |
| `AndroidCmd` | .apk | [src/features/commands.js:11-11]() |
| `PythonCmd` | .pyc, .pyo | [src/features/commands.js:12-12]() |
| `EthereumEvmCmd` | .evm | [src/features/commands.js:13-13]() |

The registry ensures that no two command classes claim the same file extension, throwing an error if a collision occurs [src/features/commands.js:29-35]().

### Command Dispatch Flow
The following diagram illustrates how a file URI is dispatched to a specific backend:

**Entity Mapping: Extension to Command Dispatch**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserFile["User clicks '.jar' file"]
    end

    subgraph "Code Entity Space"
        CH["CommandHandler (src/features/commands.js)"]
        Map["this.cmdForFileExtension"]
        JC["JavaCmd (src/features/commands/java.js)"]
        DC["DefaultCmd (src/features/commands/default.js)"]
        
        CH -- "builds" --> Map
        Map -- ".jar / .class" --> JC
        Map -- ".exe / .so" --> DC
    end

    UserFile --> CH
```
Sources: [src/features/commands.js:15-38]()

---

## BaseCommand & Execution Utility

All decompiler backends inherit from the `BaseCommand` abstract class. This class defines the interface for decompilation and provides a robust utility for executing external shell commands.

### The BaseCommand Interface
Every command implementation must provide:
*   `getSupportedFileExtensions()`: Returns an array of strings representing handled extensions [src/features/commands/_basecommand.js:18-20]().
*   `decompile(uri, progressCallback, token)`: The core logic for invoking the decompiler and writing to the virtual filesystem [src/features/commands/_basecommand.js:22-24]().

### Process Execution (`_exec`)
The static `_exec` method is a wrapper around Node.js `child_process.spawn`. It handles standard I/O piping and process lifecycle events like `close` and `error` [src/features/commands/_basecommand.js:40-52]().

#### Windows Path-Space Bugfix
A critical fix is implemented in `_exec` to handle Windows environments where tool paths contain spaces (e.g., `C:\Program Files\...`). 
1.  **Detection**: It checks if the platform is Windows and if the command path contains spaces [src/features/commands/_basecommand.js:28-32]().
2.  **Mitigation**: Instead of executing the full path directly (which often fails in shell-spawned `.bat` files), it changes the Working Directory (`cwd`) to the tool's directory and executes the `basename` of the command [src/features/commands/_basecommand.js:34-36]().

**Process Execution Logic**
```mermaid
graph TD
    subgraph "Execution Pipeline"
        Start["_exec(command, args, options)"]
        WinCheck{"is Windows & Space in Path?"}
        CwdFix["Set options.cwd = dirname(command)"]
        CmdFix["command = basename(command)"]
        Spawn["spawn(command, args, options)"]
        
        Start --> WinCheck
        WinCheck -- "Yes" --> CwdFix --> CmdFix --> Spawn
        WinCheck -- "No" --> Spawn
    end

    subgraph "Event Handling"
        Spawn -- "stdout" --> onStdOut["options.onStdOut"]
        Spawn -- "stderr" --> onStdErr["options.onStdErr"]
        Spawn -- "close/error" --> onClose["options.onClose"]
    end
```
Sources: [src/features/commands/_basecommand.js:26-53]()

---

## Settings & Configuration

The extension's behavior is controlled via VS Code settings, which are accessed through a centralized configuration layer. This allows users to point the extension to local installations of tools like Ghidra or IDA Pro.

### Configuration Accessor
Settings are typically retrieved from the `vscode-decompiler` namespace. Key settings include:
*   `ghidra.path`: Path to the Ghidra installation or `support/analyzeHeadless`.
*   `ida.path`: Path to the IDA Pro executable (`idat`, `idat64`).
*   `java.path`: Path to the Java runtime if the bundled version is not used.
*   `python.path`: Path to the Python 3.8+ interpreter required for EVM and Python decompilation.

### Data Flow for Settings
When a command is executed, it queries the `ctrl.settings` object (or directly via `vscode.workspace.getConfiguration`) to resolve the absolute path of the required tool before calling `_exec`.

**Settings to Code Mapping**
```mermaid
graph LR
    subgraph "VS Code Settings (package.json)"
        S1["vscode-decompiler.ghidra.path"]
        S2["vscode-decompiler.python.path"]
    end

    subgraph "Code Accessors"
        BC["BaseCommand subclasses"]
        SET["settings.js / vscode.workspace"]
        
        BC -- "queries" --> SET
        SET -- "reads" --> S1
        SET -- "reads" --> S2
    end
```
Sources: [src/features/commands/_basecommand.js:14-16](), [src/features/commands.js:18-24]()

---

# Page: Decompiler Backends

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

# Page: Native Binary Decompilation (Ghidra & IDA Pro)

# Native Binary Decompilation (Ghidra & IDA Pro)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ghidra_decompile.py](scripts/ghidra_decompile.py)
- [scripts/ida_batch_decompile.py](scripts/ida_batch_decompile.py)
- [src/features/commands/default.js](src/features/commands/default.js)

</details>



The `DefaultCmd` class serves as the primary entry point for decompiling native binaries, including ELF, PE, and Mach-O formats. It orchestrates the invocation of heavy-weight external analysis suites—Ghidra and IDA Pro—managing their lifecycle, configuration, and output extraction.

## The DefaultCmd Orchestrator

The `DefaultCmd` class handles any file extension not explicitly claimed by other specialized commands (via the `*` wildcard) [src/features/commands/default.js:21-23](). It acts as a dispatcher that selects between Ghidra and IDA Pro based on user settings [src/features/commands/default.js:27-30]().

### Tool Selection Logic
The `decompile` method checks the `vscode-decompiler.default.decompiler.selected` setting. If it contains "idaPro", the extension routes the request to `idaDecompile`; otherwise, it defaults to `ghidraDecompile` [src/features/commands/default.js:25-31]().

### Native Decompilation Data Flow
The following diagram illustrates the flow from a VS Code URI to the final decompiled C++ file in the virtual filesystem.

**Diagram: Native Decompilation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User clicks 'Decompile'"]
        Binary["Binary File (ELF/PE)"]
    end

    subgraph "Code Entity Space: DefaultCmd"
        URI["vscode.Uri"] --> DISPATCH{"DefaultCmd.decompile()"}
        DISPATCH -- "config: ghidra" --> GHIDRA["ghidraDecompile()"]
        DISPATCH -- "config: idaPro" --> IDA["idaDecompile()"]
        
        GHIDRA --> G_EXEC["BaseCommand._exec(analyzeHeadless)"]
        G_EXEC --> G_SCRIPT["ghidra_decompile.py"]
        
        IDA --> I_EXEC["BaseCommand._exec(ida(w|w64))"]
        I_EXEC --> I_SCRIPT["ida_batch_decompile.py"]
        
        G_SCRIPT --> VFS["DecompileMemFsProvider.writeFile()"]
        I_SCRIPT --> VFS
    end
```
**Sources:** [src/features/commands/default.js:19-31](), [src/features/commands/default.js:112-118](), [src/features/commands/default.js:169-174]()

---

## Ghidra Integration

The Ghidra backend utilizes the `analyzeHeadless` tool provided by the Ghidra suite to perform non-interactive analysis.

### Auto-Discovery and Installation
The extension attempts to find Ghidra automatically if the path is not configured:
1. **Search Path**: It uses the `which` module to locate `ghidraRun` [src/features/commands/default.js:41-42]().
2. **Path Resolution**: If found, it resolves the real path and appends `../support/analyzeHeadless` (or `.bat` on Windows) [src/features/commands/default.js:43-45]().
3. **macOS Homebrew Fallback**: On Darwin, if `ghidraRun` is missing but `brew` is available, it offers to install Ghidra via `brew install --cask ghidra` [src/features/commands/default.js:49-65]().

### Headless Invocation
The extension creates a temporary project directory and executes `analyzeHeadless` with the following arguments [src/features/commands/default.js:101-118]():
- `projectPath`: A temporary directory for the Ghidra project.
- `-import`: The path to the binary.
- `-postScript`: Points to the bundled `ghidra_decompile.py`.
- `outputFilePath`: A temporary file where the script writes the C code.

### Progress Parsing via #DECOMPILE-PROGRESS
The `ghidra_decompile.py` script uses a custom IPC protocol over `stderr`. It wraps `sys.stderr` in an `Unbuffered` class to ensure real-time delivery [scripts/ghidra_decompile.py:10-22]().
As it iterates through functions using `program.getFunctionManager().getFunctions(True)`, it emits signals in the format:
`#DECOMPILE-PROGRESS,<current>,<total>,<function_name>` [scripts/ghidra_decompile.py:43-44]().

**Sources:** [src/features/commands/default.js:33-91](), [scripts/ghidra_decompile.py:1-53]()

---

## IDA Pro Integration

The IDA Pro backend supports both modern 7.x+ versions and legacy 6.x environments. It relies on the `ida_batch_decompile.py` script and requires the Hex-Rays decompiler plugin to be installed.

### 32/64-bit Retry Logic
Since binaries may be 32-bit or 64-bit, the extension implements a retry mechanism:
1. It first attempts decompilation using the 64-bit executable (`idat64` or `idaw64`) [src/features/commands/default.js:169-170]().
2. If the process fails, it falls back to the 32-bit version [src/features/commands/default.js:184-188]().

### Batch Mode Execution
IDA is invoked in batch mode using the `-B` (batch) and `-S` (script) flags. The extension passes the script path and arguments as a single string to the `-S` flag [src/features/commands/default.js:171-174]().

### ida_batch_decompile.py Capabilities
The script `scripts/ida_batch_decompile.py` provides advanced features beyond simple decompilation:
- **Annotation**: It can annotate functions with cross-references (XREFS) and stack variable sizes [scripts/ida_batch_decompile.py:153-203]().
- **Compatibility**: It uses `idaapi.IDA_SDK_VERSION` to bridge differences between IDA 6.x and 7.x APIs [scripts/ida_batch_decompile.py:30-35]().
- **Batch Controller**: The `IdaDecompileBatchController` class manages the subprocess when the script is used as a standalone tool or plugin [scripts/ida_batch_decompile.py:206-207]().

**Sources:** [src/features/commands/default.js:163-195](), [scripts/ida_batch_decompile.py:1-35](), [scripts/ida_batch_decompile.py:149-151]()

---

## Technical Implementation Details

### DefaultCmd Class Structure
The class inherits from `BaseCommand` and utilizes the `_exec` helper for process management.

| Function | Role | Key Logic |
| :--- | :--- | :--- |
| `ghidraDecompile` | Ghidra Lifecycle | Temp dir creation, `analyzeHeadless` execution, VFS write. |
| `idaDecompile` | IDA Pro Lifecycle | Path resolution for `idat`/`idat64`, batch script injection. |
| `_exec` | Process Execution | Handles `stdout`/`stderr` streams and `onClose` callbacks. |

### System Interaction Diagram
This diagram shows how `DefaultCmd` interacts with the OS and external tools.

**Diagram: Tool Invocation Architecture**
```mermaid
graph LR
    subgraph "VS Code Extension"
        DCMD["DefaultCmd (default.js)"]
        BASE["BaseCommand (_basecommand.js)"]
        SETTINGS["settings.js"]
    end

    subgraph "External Process (OS)"
        G_PROC["Ghidra analyzeHeadless"]
        I_PROC["IDA Pro (idat64)"]
        BREW["Homebrew (macOS)"]
    end

    DCMD -- "get config" --> SETTINGS
    DCMD -- "calls" --> BASE
    BASE -- "spawn" --> G_PROC
    BASE -- "spawn" --> I_PROC
    DCMD -- "check/install" --> BREW
    
    G_PROC -- "stderr IPC" --> DCMD
    I_PROC -- "exit code retry" --> DCMD
```

**Sources:** [src/features/commands/default.js:19-31](), [src/features/commands/default.js:112-120](), [src/features/commands/default.js:169-180]()

---

# Page: Java & Android Decompilation (JADX, JD-CLI, dex2jar)

# Java & Android Decompilation (JADX, JD-CLI, dex2jar)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/commands/android.js](src/features/commands/android.js)
- [src/features/commands/java.js](src/features/commands/java.js)

</details>



This section details the implementation of Java and Android decompilation within `vscode-decompiler`. The extension supports `.class`, `.jar`, and `.apk` files by orchestrating a pipeline of external tools, including JADX, JD-CLI, and dex2jar. These processes involve complex state management, such as temporary file handling, stdout progress parsing, and the migration of decompiled directory structures into the virtual `decompileFs`.

## Architecture Overview

The Java and Android decompilation logic is encapsulated in two primary command classes: `JavaCmd` and `AndroidCmd`. `AndroidCmd` inherits from `JavaCmd`, allowing it to reuse the core decompilation methods while adding a preprocessing stage for APK files.

### Code-to-System Mapping: Java/Android Pipeline

The following diagram bridges the natural language concepts of "Java Decompilation" to the specific classes and methods implemented in the codebase.

**Java and Android Command Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Java Decompilation (.class, .jar)"]
        B["Android Decompilation (.apk)"]
        C["Progress Reporting"]
    end

    subgraph "Code Entity Space"
        A --> JavaCmd["class JavaCmd (src/features/commands/java.js)"]
        B --> AndroidCmd["class AndroidCmd (src/features/commands/android.js)"]
        
        JavaCmd --> jadxDecompile["jadxDecompile()"]
        JavaCmd --> jdcliDecompile["jdcliDecompile()"]
        
        AndroidCmd --> decompile["decompile() override"]
        AndroidCmd --> dex2jarConvert["dex2jarConvert()"]
        
        C --> onStdOut["onStdOut regex parsing"]
    end

    jadxDecompile -.-> BaseCommand_exec["BaseCommand._exec()"]
    dex2jarConvert -.-> JavaCmd_exec["JavaCmd._exec()"]
```
**Sources:** [src/features/commands/java.js:14-180](), [src/features/commands/android.js:14-72]()

---

## Java Decompilation (JavaCmd)

The `JavaCmd` class handles files with `.class` and `.jar` extensions [src/features/commands/java.js:16-18](). It provides two main execution paths based on the user's configuration: `jadx` (default) or `jd-cli` [src/features/commands/java.js:20-25]().

### JADX Direct Decompilation
`jadxDecompile` invokes the JADX binary to transform bytecode directly into a directory of Java source files.
*   **Tool Resolution:** If no custom path is provided in settings, it resolves to the bundled version: `bundled_tools/jadx-1.4.2/bin/jadx` (with `.bat` suffix on Windows) [src/features/commands/java.js:102-106]().
*   **Progress Parsing:** JADX output is parsed via regex `(\d+)%` in the `onStdOut` callback to provide real-time percentage updates to the VS Code UI [src/features/commands/java.js:151-158]().
*   **Output Handling:** Results are written to a temporary directory created via `tmp.dir` [src/features/commands/java.js:116-119](). Once complete, the directory structure is mirrored into the extension's memory filesystem using `ctrl.memFsFromFileSystem` [src/features/commands/java.js:133-141]().

### JD-CLI Pipeline
`jdcliDecompile` serves as an alternative backend.
*   **Tool Resolution:** Resolves to `bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli` [src/features/commands/java.js:30-34]().
*   **Execution:** It uses the `--outputDir` flag to specify the target for decompiled sources [src/features/commands/java.js:55]().
*   **Progress:** Unlike JADX, JD-CLI does not provide granular percentage output; it reports a fixed increment for every chunk of stdout received [src/features/commands/java.js:74-80]().

**Sources:** [src/features/commands/java.js:27-97](), [src/features/commands/java.js:99-175]()

---

## Android Decompilation (AndroidCmd)

The `AndroidCmd` class extends `JavaCmd` to handle `.apk` files [src/features/commands/android.js:14-18](). It introduces a conversion stage to bridge the gap between Dalvik Executable (DEX) format and standard Java JAR format.

### The dex2jar Conversion Stage
When the `jd-cli` decompiler is selected for APKs, the extension first runs `dex2jarConvert` [src/features/commands/android.js:21-26]().
1.  **Tool Selection:** It invokes `d2j-dex2jar` from the bundled `dex-tools-2.1-SNAPSHOT` directory [src/features/commands/android.js:34-37]().
2.  **Conversion:** The APK is converted into a temporary JAR file [src/features/commands/android.js:54-58]().
3.  **Handoff:** The resulting JAR is then passed to `jdcliDecompile` (inherited from `JavaCmd`) to complete the process [src/features/commands/android.js:25]().

### JADX for Android
If the default `jadx` decompiler is used, `AndroidCmd` bypasses the manual `dex2jar` step because JADX natively supports APK/DEX files. It calls `jadxDecompile` directly with the APK path [src/features/commands/android.js:29]().

**Sources:** [src/features/commands/android.js:20-30](), [src/features/commands/android.js:32-66]()

---

## Data Flow & Tool Execution

The decompilation process follows a strict lifecycle of environment setup, external execution, and virtual filesystem integration.

### Execution Flow Diagram
The following diagram illustrates the data flow from the physical file on disk to the `decompileFs` virtual filesystem.

**Decompilation Data Flow**
```mermaid
sequenceDiagram
    participant VS as VS Code
    participant AC as AndroidCmd/JavaCmd
    participant EXT as External Tool (JADX/JD-CLI)
    participant FS as FileSystem (tmp)
    participant MFS as DecompileMemFsProvider

    VS->>AC: decompile(uri)
    AC->>FS: tmp.dir(options)
    FS-->>AC: projectPath
    AC->>EXT: _exec(toolPath, ["-d", projectPath, binaryPath])
    loop Progress Monitoring
        EXT-->>AC: stdout (e.g., "50%")
        AC->>VS: progressCallback("java decompile: 50%")
    end
    EXT-->>AC: onClose(code 0)
    AC->>MFS: memFsFromFileSystem(projectPath)
    MFS-->>AC: done
    AC->>VS: resolve(memFsPath)
```
**Sources:** [src/features/commands/java.js:116-141](), [src/features/commands/java.js:147-159](), [src/features/commands/android.js:54-64]()

### Key Implementation Details

| Feature | Implementation | File:Line |
| :--- | :--- | :--- |
| **Bundled JADX Path** | `bundled_tools/jadx-1.4.2/bin/jadx` | [src/features/commands/java.js:105]() |
| **Bundled dex2jar Path** | `bundled_tools/dex-tools-2.1-SNAPSHOT/d2j-dex2jar` | [src/features/commands/android.js:36]() |
| **Cancellation** | `cmd.kill("SIGKILL")` on `token.onCancellationRequested` | [src/features/commands/java.js:169-172]() |
| **VFS Integration** | `ctrl.memFsFromFileSystem(ctrl.memFs, ...)` | [src/features/commands/java.js:133]() |
| **Error Handling** | `onErrorCallback` captures `onStdErr` data | [src/features/commands/java.js:160-165]() |

### Memory FS Integration
Both `JavaCmd` and `AndroidCmd` produce "multi-file" output. Instead of returning a single string of source code, they return a `memFsPath` pointing to a directory in `decompileFs:/` [src/features/commands/java.js:137-138](). The utility `memFsFromFileSystem` is used to recursively read the temporary `projectPath` and populate the `DecompileMemFsProvider` so that the user can browse the decompiled Java package structure within VS Code.

**Sources:** [src/features/commands/java.js:59-68](), [src/features/commands/java.js:132-141]()

---

# Page: Python Bytecode Decompilation (uncompyle6)

# Python Bytecode Decompilation (uncompyle6)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/commands/python.js](src/features/commands/python.js)

</details>



The `PythonCmd` class facilitates the decompilation of Python bytecode files (`.pyc` and `.pyo`) into readable Python source code. It acts as a wrapper around the `uncompyle6` tool, managing the external process execution, temporary file lifecycle, and integration with the extension's virtual file system.

## Implementation Details

The decompilation logic is encapsulated within `src/features/commands/python.js`. The class `PythonCmd` extends `BaseCommand`, inheriting utility methods for process execution and workspace management.

### Supported Formats
The handler explicitly registers support for two Python bytecode extensions:
*   `.pyc`: Compiled Python files.
*   `.pyo`: Optimized compiled Python files.

Sources: `[src/features/commands/python.js:17-21]()`

### Decompilation Pipeline
When a decompilation request is triggered, the `pythonDecompile` method performs the following steps:

1.  **Tool Resolution**: It retrieves the path to the `uncompyle6` executable from the extension configuration via `settings.extensionConfig().tool.uncompyle.path` `[src/features/commands/python.js:30-30]()`.
2.  **Temp Directory Creation**: Using the `tmp` library, it creates a unique temporary directory with `unsafeCleanup: true` to ensure the directory and its contents are removed after execution `[src/features/commands/python.js:35-43]()`.
3.  **Output Path Calculation**: It determines the expected output filename based on the input extension. If the input is `.pyc`, the output is named `.py`; if `.pyo`, it uses `.pyo_dis` `[src/features/commands/python.js:44-44]()`.
4.  **Execution**: It invokes `BaseCommand._exec` to run `uncompyle6 -o <projectPath> <binaryPath>` `[src/features/commands/python.js:51-51]()`.
5.  **VFS Integration**: Upon successful completion (exit code 0), the resulting file is read from the temporary directory, wrapped in a metadata header containing the generator name and version, and written to the `decompileFs` virtual file system `[src/features/commands/python.js:54-73]()`.

### Lifecycle and Cancellation
The command supports VS Code's `CancellationToken`. If a user cancels the operation, the extension sends a `SIGKILL` to the `uncompyle6` process to immediately terminate the decompilation task `[src/features/commands/python.js:103-106]()`.

Sources: `[src/features/commands/python.js:27-109]()`

## Data Flow Architecture

The following diagram illustrates the flow of data from the physical file system through the `uncompyle6` tool and into the extension's Virtual File System (`decompileFs`).

**Python Decompilation Data Flow**
```mermaid
graph TD
    subgraph "Physical FS"
        A[".pyc / .pyo File"]
        B["Temp Directory (tmp.dir)"]
    end

    subgraph "PythonCmd Execution"
        C["PythonCmd.pythonDecompile()"]
        D["uncompyle6 Process"]
        E["BaseCommand._exec()"]
    end

    subgraph "Virtual FS (VFS)"
        F["decompileFs:/filename.py"]
    end

    A --> C
    C --> E
    E --> D
    D -- "Writes to" --> B
    B -- "fs.readFileSync" --> C
    C -- "ctrl.memFs.writeFile" --> F
```
Sources: `[src/features/commands/python.js:40-73]()`, `[src/features/commands/python.js:102-102]()`

## Code Entity Mapping

The following diagram bridges the high-level system components with the specific classes and methods implemented in the codebase.

**Component to Code Entity Mapping**
```mermaid
classDiagram
    class PythonCmd {
        +getSupportedFileExtensions()
        +decompile(uri, progressCallback, token)
        +pythonDecompile(binaryPath, progressCallback, token)
    }
    class BaseCommand {
        <<abstract>>
        #_exec(toolpath, args, options)
    }
    class settings {
        +extensionConfig()
        +extension()
    }
    class DecompileCtrl {
        +memFs
    }

    PythonCmd --|> BaseCommand : extends
    PythonCmd ..> settings : resolves tool path
    PythonCmd ..> DecompileCtrl : writes to memFs
```
Sources: `[src/features/commands/python.js:13-17]()`, `[src/features/commands/python.js:28-30]()`, `[src/features/commands/python.js:69-73]()`

## Execution Parameters

The `uncompyle6` tool is invoked with specific arguments to manage output locations and ensure the resulting source code is captured correctly.

| Parameter | Source/Value | Description |
| :--- | :--- | :--- |
| **Executable** | `settings.extensionConfig().tool.uncompyle.path` | Path to the `uncompyle6` binary. |
| **Output Flag** | `-o` | Directs `uncompyle6` to write the output to a directory. |
| **Output Dir** | `projectPath` | A temporary directory created via `tmp.dir`. |
| **Input File** | `binaryPath` | The absolute path to the `.pyc` or `.pyo` file. |

Sources: `[src/features/commands/python.js:30-51]()`

## Error Handling and Feedback

*   **Process Errors**: If `uncompyle6` returns a non-zero exit code, the promise is rejected with the exit code `[src/features/commands/python.js:83-85]()`.
*   **Missing Output**: If the process exits successfully but the expected output file is missing from the temporary directory, the operation fails with "Output file not produced" `[src/features/commands/python.js:56-58]()`.
*   **Progress Updates**: Standard output from the tool is logged, and a generic progress increment is sent back to the VS Code UI `[src/features/commands/python.js:88-94]()`.
*   **Stderr Capture**: Errors reported by the tool to `stderr` are passed to the `onErrorCallback` provided by the caller `[src/features/commands/python.js:95-101]()`.

Sources: `[src/features/commands/python.js:53-102]()`

---

# Page: EVM Bytecode Decompilation (Panoramix)

# EVM Bytecode Decompilation (Panoramix)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py)
- [src/features/commands/ethereum.js](src/features/commands/ethereum.js)

</details>



The `EthereumEvmCmd` class provides support for decompiling Ethereum Virtual Machine (EVM) bytecode files (`.evm`) using the **Panoramix** decompiler engine. This implementation relies on a specific Python 3.8 environment and utilizes a stdin-based piping mechanism to process bytecode.

### Implementation Overview

The `EthereumEvmCmd` class extends `BaseCommand` to handle the specific requirements of EVM decompilation. Unlike native binary decompilers that operate on files, Panoramix is invoked via a Python 3.8 interpreter with the bytecode piped into its standard input.

#### Key Class and Methods
- **`EthereumEvmCmd`**: The main command handler for `.evm` files [[src/features/commands/ethereum.js:17-17]]().
- **`getSupportedFileExtensions()`**: Returns `['.evm']` to register the handler for EVM files [[src/features/commands/ethereum.js:19-21]]().
- **`panoramixDecompile(binaryPath, ...)`**: Orchestrates the decompilation process, including environment validation, directory setup, and process execution [[src/features/commands/ethereum.js:27-146]]().

### Requirements and Environment

Panoramix has strict environment requirements that the extension validates before execution:

1.  **Python 3.8**: The decompiler heavily utilizes the `tilde` library for pattern matching, which requires the walrus operator and specific AST features of Python 3.8 [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:17-17](), [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:83-90]]().
2.  **Configuration**: The path to the Python 3.8 executable must be defined in the extension settings under `vscode-decompiler.tool.python38.path` [[src/features/commands/ethereum.js:30-33]]().
3.  **Working Directory**: The extension creates and uses a `~/.panoramix` directory in the user's home folder to manage Panoramix's internal state and cache [[src/features/commands/ethereum.js:36-40]]().

### Data Flow and Execution

The decompilation pipeline follows a specific flow from reading the local `.evm` file to writing a Python-formatted output to the Virtual File System (`decompileFs`).

#### Process Pipeline Diagram
Title: EVM Decompilation Data Flow
```mermaid
graph TD
    subgraph "VS Code Extension"
        A["EthereumEvmCmd.decompile()"] --> B["read .evm file (utf8)"]
        B --> C["BaseCommand._exec(python3.8, [panoramix.py, 'stdin', '--fast'])"]
    end

    subgraph "External Process (Python 3.8)"
        C --> D["stdin.end(inputData)"]
        D --> E["panoramix.py engine"]
        E --> F["stdout (Raw Output)"]
        E --> G["stderr (Progress/Errors)"]
    end

    subgraph "Output Processing"
        F --> H["Strip ANSI & Junk"]
        H --> I["Prepend Metadata Header"]
        I --> J["memFs.writeFile()"]
    end

    G --> K["progressCallback ('Parsing...')"]
    G --> L["ModuleNotFoundError Handling"]
```
Sources: [[src/features/commands/ethereum.js:65-70]](), [[src/features/commands/ethereum.js:120-125]](), [[src/features/commands/ethereum.js:135-138]]()

### Handling Output and Errors

The raw output from Panoramix often contains ANSI escape codes for coloring and diagnostic "garbage" before the actual decompilation result.

-   **ANSI Stripping**: The extension uses the regex `/\x1b\[[0-9;]*m/g` to remove terminal color codes from the final string [[src/features/commands/ethereum.js:90-90]]().
-   **Marker Detection**: It searches for the `# Panoramix ` string to identify the start of the valid decompilation data, discarding any preceding logs or warnings [[src/features/commands/ethereum.js:78-78]]().
-   **Dependency Errors**: If the process fails with a `ModuleNotFoundError`, the extension provides a specific error message directing the user to install Panoramix's Python dependencies via `pip` [[src/features/commands/ethereum.js:108-112]]().
-   **Progress Tracking**: The extension parses `stderr` for the string `" Parsing "` to extract the current function name being processed and updates the VS Code progress notification [[src/features/commands/ethereum.js:121-124]]().

### Bundled Panoramix Engine

The extension includes a specific version of the Panoramix engine located in the `bundled_tools` directory [[src/features/commands/ethereum.js:63-63]]().

#### Internal Architecture
The engine is structured into several specialized modules:
-   **`tilde`**: A language extension library that enables the `~` pattern matching operator used throughout the codebase [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:65-65]]().
-   **`pano/contract.py`**: The high-level orchestrator that manages `Contract` objects and coordinates `postprocess()` and `make_asts()` [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:44-81]]().
-   **`pano/folder.py`**: Handles code folding and simplification of the symbolic execution trace [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:181-181]]().

Title: Panoramix Engine Components
```mermaid
classDiagram
    class Contract {
        +functions: List
        +stor_defs: Dict
        +postprocess()
        +make_asts()
    }
    class Function {
        +hash: str
        +trace: list
        +ast: tuple
    }
    class Tilde {
        <<Library>>
        +PatternMatch(~)
    }
    Contract "1" *-- "many" Function : contains
    Contract ..> Tilde : uses for AST simplification
```
Sources: [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:44-53]](), [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:83-95]]()

### Summary of EthereumEvmCmd Operations

| Feature | Implementation Detail |
| :--- | :--- |
| **Input Method** | Stdin pipe via `cmd.stdin.end(inputData)` [[src/features/commands/ethereum.js:138-138]]() |
| **Working Dir** | `~/.panoramix` [[src/features/commands/ethereum.js:36-36]]() |
| **Cleanup** | `tmp.setGracefulCleanup()` and `cleanupCallback()` [[src/features/commands/ethereum.js:43-105]]() |
| **Cancellation** | `SIGKILL` sent to the Python process [[src/features/commands/ethereum.js:141-141]]() |
| **VFS Integration** | Writes to `decompileFs:/[filename].py` [[src/features/commands/ethereum.js:93-93]]() |

Sources: [[src/features/commands/ethereum.js:1-151]](), [[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:1-100]]()

---

# Page: Bundled Tools Reference

# Bundled Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundled_tools/jadx-1.4.2/README.md](bundled_tools/jadx-1.4.2/README.md)
- [bundled_tools/jd-cli-jd-cli-1.2.1/README.md](bundled_tools/jd-cli-jd-cli-1.2.1/README.md)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md)

</details>



The `vscode-decompiler` extension ships with a set of pre-configured third-party tools located in the `bundled_tools/` directory. These tools allow the extension to provide out-of-the-box decompilation for Java, Android (Dex/APK), and Ethereum Virtual Machine (EVM) bytecode without requiring the user to manually install complex toolchains.

### Tool Resolution & Prioritization

The extension follows a specific resolution logic when determining whether to use a bundled tool or a user-installed version. This is managed by the `settings.js` module and individual command classes.

1.  **User Configuration**: If a specific path is provided in VS Code settings (e.g., `vscode-decompiler.java.jadxPath`), the extension prioritizes that path [src/settings.js:34-45]().
2.  **Bundled Fallback**: If no path is configured, the extension checks the `bundled_tools/` directory within the extension's installation folder [src/features/commands.js:106-112]().
3.  **System Path**: For tools not bundled (like Ghidra or IDA Pro), the extension attempts to resolve the binary via the system `PATH` using the `which` command [src/features/commands.js:126-128]().

### Bundled Tool Overview

| Tool Suite | Version | License | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **JADX** | 1.4.2 | Apache 2.0 | Dex to Java (APK, DEX, JAR, CLASS) |
| **JD-CLI** | 1.2.1 | GPLv3 | Java Decompiler (JAR, CLASS) |
| **dex-tools** | 2.1 | Apache 2.0 | DEX to JAR conversion |
| **Panoramix** | a75744c | MIT-like | EVM Bytecode symbolic decompilation |

### Tool Invocation Architecture

The following diagram illustrates how the `BaseCommand` and its subclasses interact with the `bundled_tools` directory to execute decompilation tasks.

**Tool Execution Flow**
```mermaid
graph TD
    subgraph "Extension Logic"
        A["DecompileCtrl"] -- "dispatch" --> B["Command Class"]
        B -- "resolve path" --> C["settings.js"]
    end

    subgraph "bundled_tools/"
        D["jadx-1.4.2/bin/"]
        E["jd-cli-jd-cli-1.2.1/"]
        F["panoramix_a75744c/"]
    end

    C -- "Check Bundled" --> G{"File Exists?"}
    G -- "Yes" --> H["Execute Bundled Binary"]
    G -- "No" --> I["Search System PATH"]

    B -- "JavaCmd" --> D
    B -- "JavaCmd/AndroidCmd" --> E
    B -- "EthereumEvmCmd" --> F
```
Sources: [src/features/commands.js:106-128](), [src/settings.js:34-60]()

---

### [JADX 1.4.2](#4.1)

JADX is the primary engine for Android and modern Java decompilation. The bundled distribution includes both the command-line interface (`jadx`) and the GUI version, though the extension primarily utilizes the CLI for background processing.

*   **Capabilities**: Produces Java source code from Android Dex, APK, AAR, and ZIP files [bundled_tools/jadx-1.4.2/README.md:13-22]().
*   **Requirements**: Requires Java 11 or later (64-bit) [bundled_tools/jadx-1.4.2/README.md:47-48]().
*   **Integration**: The extension invokes `jadx` with specific flags like `--single-class` or `-d` for output directory management [bundled_tools/jadx-1.4.2/README.md:83-90]().

For details on configuration and library dependencies, see **[JADX 1.4.2](#4.1)**.

Sources: [bundled_tools/jadx-1.4.2/README.md:1-125]()

---

### [JD-CLI 1.2.1 & dex-tools 2.1](#4.2)

These tools provide an alternative Java decompilation pipeline. `JD-CLI` acts as a wrapper around the JD-Core engine, while `dex-tools` (specifically `d2j-dex2jar`) facilitates the conversion of Android-specific formats into standard Java formats.

*   **JD-CLI**: A GPLv3 licensed command-line wrapper for JD-Core [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:1-3](). It supports structured directory output via the `-ods` flag [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:41-43]().
*   **dex-tools**: Used primarily by `AndroidCmd` to transform `.dex` files into `.jar` files before passing them to a Java decompiler.
*   **Platform Support**: Includes `.bat` scripts for Windows and shell scripts for Linux/Unix environments [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:17-18]().

For details on the pipeline and script selection logic, see **[JD-CLI 1.2.1 & dex-tools 2.1](#4.2)**.

Sources: [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:1-127]()

---

### [Panoramix EVM Decompiler Engine](#4.3)

Panoramix is a symbolic decompiler for Ethereum smart contracts. Unlike the Java tools, it is a Python-based engine that requires a specific runtime environment.

*   **Algebraic Core**: Uses symbolic execution and pattern matching to reconstruct high-level contract logic [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:61-66]().
*   **Python 3.8 Requirement**: Panoramix relies on the `tilde` library for pattern matching, which specifically requires Python 3.8 features [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:17-18]().
*   **Output**: Generates `.pan` files (high-level decompilation) and cached assembly/JSON data in `cache_pan/` [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:33-35]().

For details on the symbolic engine and the `tilde` pattern matching library, see **[Panoramix EVM Decompiler Engine](#4.3)**.

Sources: [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:1-100]()

---

### Code-to-Tool Mapping

The following diagram maps internal extension classes to the specific bundled tool directories they manage.

**Class and Directory Association**
```mermaid
classDiagram
    class AndroidCmd {
        +execute()
        +jadxPath
    }
    class JavaCmd {
        +execute()
        +jdCliPath
    }
    class EthereumEvmCmd {
        +execute()
        +panoramixPath
    }

    folder "bundled_tools" {
        folder "jadx-1.4.2"
        folder "jd-cli-jd-cli-1.2.1"
        folder "panoramix_a75744c"
    }

    AndroidCmd --> "jadx-1.4.2" : uses
    JavaCmd --> "jd-cli-jd-cli-1.2.1" : uses
    EthereumEvmCmd --> "panoramix_a75744c" : uses
```
Sources: [src/features/commands.js:106-112](), [src/settings.js:34-45]()

---

# Page: JADX 1.4.2

# JADX 1.4.2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundled_tools/jadx-1.4.2/LICENSE](bundled_tools/jadx-1.4.2/LICENSE)
- [bundled_tools/jadx-1.4.2/README.md](bundled_tools/jadx-1.4.2/README.md)
- [bundled_tools/jadx-1.4.2/bin/jadx](bundled_tools/jadx-1.4.2/bin/jadx)
- [bundled_tools/jadx-1.4.2/bin/jadx.bat](bundled_tools/jadx-1.4.2/bin/jadx.bat)
- [bundled_tools/jadx-1.4.2/lib/jadx-core-1.4.2.jar](bundled_tools/jadx-1.4.2/lib/jadx-core-1.4.2.jar)

</details>



JADX is a specialized Dex to Java decompiler primarily used for producing Java source code from Android `.dex` and `.apk` files. In the `vscode-decompiler` extension, JADX 1.4.2 is bundled as a core dependency to handle Java and Android-based artifacts. It provides both a command-line interface (CLI) for automated extraction and a graphical user interface (GUI) for interactive analysis.

## Distribution & Entry Points

The bundled distribution is located within the `bundled_tools/jadx-1.4.2/` directory. It includes shell scripts for POSIX-compliant systems and batch files for Windows.

### Binary Executables
| Entry Point | Platform | Description |
| :--- | :--- | :--- |
| `bin/jadx` | POSIX | CLI tool used by the extension for headless decompilation [bundled_tools/jadx-1.4.2/bin/jadx:1-85](). |
| `bin/jadx.bat` | Windows | Windows batch variant of the CLI tool [bundled_tools/jadx-1.4.2/bin/jadx.bat:1-34](). |
| `bin/jadx-gui` | POSIX | Graphical interface for manual inspection [bundled_tools/jadx-1.4.2/README.md:44-44](). |
| `bin/jadx-gui.bat` | Windows | Windows batch variant of the GUI [bundled_tools/jadx-1.4.2/README.md:46-46](). |

### Runtime Requirements
JADX 1.4.2 requires **Java 11 or later** (64-bit version recommended) to execute correctly [bundled_tools/jadx-1.4.2/README.md:47-48](). The startup scripts automatically attempt to resolve `JAVA_HOME` or find `java` in the system `PATH` [bundled_tools/jadx-1.4.2/bin/jadx:121-140]().

**Sources:**
- [bundled_tools/jadx-1.4.2/bin/jadx]()
- [bundled_tools/jadx-1.4.2/bin/jadx.bat]()
- [bundled_tools/jadx-1.4.2/README.md]()

## Library Dependency Set

JADX is built upon a complex set of libraries that handle Dalvik bytecode parsing, resource decoding, and Java code generation. The classpath defined in the startup scripts reveals the full dependency tree.

### Core JADX Modules
*   `jadx-core-1.4.2.jar`: The engine responsible for decompilation logic and IR (Intermediate Representation) generation [bundled_tools/jadx-1.4.2/bin/jadx:117-117]().
*   `jadx-cli-1.4.2.jar`: The command-line wrapper [bundled_tools/jadx-1.4.2/bin/jadx:117-117]().
*   `jadx-dex-input-1.4.2.jar`: Specialized handler for `.dex` file formats [bundled_tools/jadx-1.4.2/bin/jadx:117-117]().
*   `jadx-java-input-1.4.2.jar`: Handler for standard `.class` and `.jar` inputs [bundled_tools/jadx-1.4.2/bin/jadx:117-117]().

### Third-Party Dependencies
| Category | Libraries |
| :--- | :--- |
| **Bytecode Manipulation** | `dexlib2`, `smali`, `baksmali`, `asm`, `dalvik-dx` [bundled_tools/jadx-1.4.2/bin/jadx:117-117]() |
| **Android Resources** | `aapt2-proto`, `protobuf-java` [bundled_tools/jadx-1.4.2/bin/jadx:117-117]() |
| **Utilities** | `guava`, `gson`, `jcommander`, `antlr` [bundled_tools/jadx-1.4.2/bin/jadx:117-117]() |
| **Logging** | `slf4j-api`, `logback-classic`, `logback-core` [bundled_tools/jadx-1.4.2/bin/jadx:117-117]() |

**Sources:**
- [bundled_tools/jadx-1.4.2/bin/jadx]()
- [bundled_tools/jadx-1.4.2/bin/jadx.bat]()

## Extension Invocation & Data Flow

The extension utilizes JADX through the `JavaCmd` and `AndroidCmd` classes (documented in section 3.2). It invokes the CLI with specific flags to ensure the output is compatible with the VS Code Virtual File System (`decompileFs`).

### Execution Flow: APK/JAR Decompilation
The following diagram illustrates how the extension orchestrates JADX to transform binary artifacts into source code.

**JADX Execution Pipeline**
```mermaid
graph TD
    subgraph "Extension Logic"
        A["Input File (.apk, .jar, .class)"] --> B["JavaCmd / AndroidCmd"]
        B --> C["Generate Temp Directory"]
    end

    subgraph "External Process: JADX CLI"
        C --> D["jadx --output-dir [temp] --no-res [input]"]
        D --> E["JadxCLI.main()"]
        E --> F["jadx-core Engine"]
        F --> G["Write .java files to disk"]
    end

    subgraph "Virtual File System Mapping"
        G --> H["memFsFromFileSystem()"]
        H --> I["decompileFs:/ (VFS)"]
    end
```

### CLI Configuration
When `vscode-decompiler` invokes JADX, it typically uses the following options:
*   `-d, --output-dir`: Specifies the temporary workspace where decompiled files are written [bundled_tools/jadx-1.4.2/README.md:84-84]().
*   `--no-res`: Often used to skip resource decoding if only source code is requested [bundled_tools/jadx-1.4.2/README.md:87-87]().
*   `-j`: Controls thread count for parallel processing (default 4) [bundled_tools/jadx-1.4.2/README.md:93-93]().

**Sources:**
- [bundled_tools/jadx-1.4.2/README.md]()
- [bundled_tools/jadx-1.4.2/bin/jadx.bat]()

## Implementation Details: JADX API

While the extension primarily uses the CLI, the `jadx-core` library provides a structured API for managing renames and code references.

**Code Entity Association: JADX Data Models**
```mermaid
classDiagram
    class JadxCLI {
        +main(args)
    }
    class JadxCodeRef {
        +int nodeId
        +int offset
    }
    class JadxCodeRename {
        +String oldName
        +String newName
        +Symbol type
    }
    JadxCLI --> JadxCodeRef : "Identifies code positions"
    JadxCLI --> JadxCodeRename : "Handles deobfuscation"
```

### Key Classes in `jadx-core`
*   `jadx.cli.JadxCLI`: The main entry point for the command-line tool [bundled_tools/jadx-1.4.2/bin/jadx.bat:74-74]().
*   `jadx.api.data.impl.JadxCodeRef`: Represents a reference to a specific node (class, method, field) within the decompiled source [bundled_tools/jadx-1.4.2/lib/jadx-core-1.4.2.jar:40-40]().
*   `jadx.api.data.impl.JadxCodeRename`: Used by the deobfuscator to track changes between original obfuscated names and human-readable aliases [bundled_tools/jadx-1.4.2/lib/jadx-core-1.4.2.jar:34-34]().

**Sources:**
- [bundled_tools/jadx-1.4.2/bin/jadx.bat]()
- [bundled_tools/jadx-1.4.2/lib/jadx-core-1.4.2.jar]()

## Licensing
JADX 1.4.2 is distributed under the **Apache License 2.0**. This allows the extension to bundle the binaries and libraries for redistribution, provided the license terms are met [bundled_tools/jadx-1.4.2/LICENSE:1-131]().

**Sources:**
- [bundled_tools/jadx-1.4.2/LICENSE]()

---

# Page: JD-CLI 1.2.1 & dex-tools 2.1

# JD-CLI 1.2.1 & dex-tools 2.1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundled_tools/jd-cli-jd-cli-1.2.1/README.md](bundled_tools/jd-cli-jd-cli-1.2.1/README.md)
- [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli](bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli)
- [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.bat](bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.bat)
- [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.jar](bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.jar)

</details>



This page documents the integration and usage of the bundled **JD-CLI 1.2.1** and **dex-tools 2.1-SNAPSHOT** (dex2jar) within the `vscode-decompiler` extension. These tools form the core pipeline for converting Android Dalvik Executable (`.dex`) files into Java source code via an intermediate JAR representation.

## JD-CLI 1.2.1

`jd-cli` is a command-line wrapper around the **JD-Core** Java decompiler project [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:1-3](). It is used by the extension to process `.class` and `.jar` files when the user selects it as the preferred decompiler or when JADX is unavailable.

### Tool Components
The bundled distribution includes the following files:
*   `jd-cli.jar`: The main executable Java archive [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.jar:1-1]().
*   `jd-cli`: A shell script for Linux/Unix environments [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli:1-7]().
*   `jd-cli.bat`: A batch script for Windows environments [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.bat:1-21]().

### Execution Logic
The extension invokes `jd-cli` using the following command structure:
`java -jar jd-cli.jar [options] [Files to decompile]` [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:20-20]().

Key CLI options utilized or supported:
| Option | Description | Default |
| :--- | :--- | :--- |
| `--outputDir`, `-od` | Configures a flat directory output path [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:38-40]() | N/A |
| `--outputDirStructured`, `-ods` | Configures a structured directory output [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:41-43]() | N/A |
| `--displayLineNumbers`, `-n` | Displays line numbers in decompiled classes [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:22-24]() | `false` |
| `--logLevel`, `-g` | Sets log level (ALL, TRACE, DEBUG, INFO, etc.) [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:31-34]() | `INFO` |

### Platform-Specific Script Selection
The extension detects the host operating system to choose the appropriate launcher:
- **Windows**: Uses `jd-cli.bat`, which resolves the directory via `%~dp0%` and executes the JAR [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.bat:18-20]().
- **Linux/Unix**: Uses the `jd-cli` shell script, which uses `dirname "$0"` to locate the JAR [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli:3-6]().

## dex-tools 2.1 (dex2jar)

The `dex-tools` suite (specifically `d2j-dex2jar`) is the primary mechanism for handling Android `.apk` and `.dex` files. Since `jd-cli` cannot decompile Dalvik bytecode directly, `dex-tools` acts as a transpiler in the pipeline.

### Android Decompilation Pipeline
When a user decompiles an APK or DEX file using the `AndroidCmd` handler, the following data flow occurs:

#### Java/Android Pipeline Data Flow
```mermaid
graph TD
    subgraph "Input Space"
        A[".apk / .dex File"]
    end

    subgraph "dex-tools 2.1"
        B["d2j-dex2jar.sh/.bat"]
        C["Converted .jar (Temporary)"]
    end

    subgraph "JD-CLI 1.2.1"
        D["jd-cli.jar"]
        E["Java Source (.java)"]
    end

    subgraph "VS Code VFS"
        F["decompileFs:/"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
**Sources:** [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:3-3](), [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli:6-6]()

### Tool Mapping and Code Entities
The extension maps natural language file types to specific command classes and bundled tool scripts.

#### Entity Mapping: Decompiler Orchestration
```mermaid
classDiagram
    class AndroidCmd {
        +String toolName = "dex2jar"
        +execute(uri)
    }
    class JavaCmd {
        +String toolName = "jd-cli"
        +execute(uri)
    }
    class JDCLI_Wrapper {
        +String jarPath = "jd-cli.jar"
        +String outputDir = "-od"
    }
    class Dex2Jar_Wrapper {
        +String script = "d2j-dex2jar"
    }

    AndroidCmd ..> Dex2Jar_Wrapper : invokes
    Dex2Jar_Wrapper ..> JavaCmd : produces JAR for
    JavaCmd ..> JDCLI_Wrapper : invokes
```
**Sources:** [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:20-43](), [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli:6-6]()

## Implementation Details

### Path Resolution
The scripts use relative path resolution to ensure the `jd-cli.jar` is found regardless of the current working directory:
- **Shell**: `DIR=`cd "$DIRNAME"; pwd`` [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli:4-4]().
- **Batch**: `set "DIRNAME=%~dp0%"` [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.bat:18-18]().

### Logging and Error Handling
`jd-cli` uses SLF4J for logging [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:83-87](). The extension typically monitors the `stdout` and `stderr` of these processes to identify completion or failure. For instance, `jd-cli` supports an `--outputConsole` (`-oc`) flag which can be used to stream results directly to the extension's output channel [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:35-37]().

### Configuration Summary
The following table summarizes how these tools are integrated:

| Feature | JD-CLI Component | dex-tools Component |
| :--- | :--- | :--- |
| **Primary Entry** | `com.github.kwart.jd.cli.Main` [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.jar:20-20]() | `d2j-dex2jar` |
| **Logic Layer** | `jd-lib` [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:78-82]() | `dex-reader`, `dex-translator` |
| **Arguments** | `CLIArguments.class` [bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.jar:4-4]() | Script-based |
| **Requirements** | Java 8+ [bundled_tools/jd-cli-jd-cli-1.2.1/README.md:11-11]() | Java 8+ |

**Sources:**
- `bundled_tools/jd-cli-jd-cli-1.2.1/README.md`
- `bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli`
- `bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.bat`
- `bundled_tools/jd-cli-jd-cli-1.2.1/jd-cli.jar`

---

# Page: Panoramix EVM Decompiler Engine

# Panoramix EVM Decompiler Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/core/algebra.py](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/core/algebra.py)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py)
- [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/loader.py](bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/loader.py)

</details>



The Panoramix engine is a symbolic EVM (Ethereum Virtual Machine) decompiler bundled with the extension to provide high-level, readable Solidity-like output from raw bytecode. It utilizes a specialized symbolic algebra core and a custom pattern-matching library named **Tilde** to transform low-level EVM opcodes into structured code.

## Core Symbolic Subsystem

The foundation of Panoramix lies in its ability to perform symbolic operations rather than simple disassembly. This allows the engine to reason about expressions, masks, and memory locations.

### Symbolic Algebra and Arithmetic
The engine handles complex EVM expressions by simplifying them through symbolic rules.
*   **Algebra (`core/algebra.py`)**: Manages symbolic comparisons and expression simplification. It includes logic to determine if expressions are greater/less than others without concrete values [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/core/algebra.py:4-15](). It uses a `simplify` function that recursively flattens additions and multiplications [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/core/algebra.py:41-80]().
*   **Arithmetic (`core/arithmetic.py`)**: Complements algebra by handling boolean simplifications and basic math operations.
*   **Masks (`core/masks.py`)**: Specifically handles EVM bitmasking (e.g., `AND` operations with `0xff...f`), converting them into high-level types like `uint32` or `address` [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py:7-7]().

### Tilde Pattern Matching
Panoramix requires **Python 3.8** specifically because of the **Tilde** library [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:17-17](). Tilde introduces the `~` operator, which the decompiler uses extensively to match code structures against known patterns [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:83-90]().

**Example Tilde Usage:**
```python
if exp ~ ('mask_shl', :size, :offset, :shl, :val):
    # Matches a bitmask/shift expression and extracts variables
```
[bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/core/algebra.py:53-54]()

Sources: [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:83-95](), [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/core/algebra.py:4-80]()

---

## Decompiler Pipeline (`pano/`)

The decompilation process is structured as a multi-stage pipeline that moves from raw binary to a structured `Contract` object.

### 1. Loading and Disassembly (`loader.py`)
The `Loader` class fetches or accepts bytecode and identifies function entry points.
*   **Entry Point Detection**: It runs the VM in a special mode to find `funccall` markers, which indicate where the contract dispatches based on function selectors [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/loader.py:172-181]().
*   **Signature Resolution**: It attempts to resolve 4-byte selectors into human-readable names using a local cache or external database [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/loader.py:50-83]().

### 2. Function Analysis (`function.py`)
Each detected entry point is wrapped in a `Function` object.
*   **Parameter Inference**: The engine guesses parameter types by analyzing how `calldata` (`cd`) is accessed (e.g., if it's masked to 20 bytes, it's likely an `address`) [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py:141-238]().
*   **Trace Cleaning**: It removes redundant masks and simplifies the internal symbolic trace [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py:84-101]().

### 3. Contract Reconstruction (`contract.py`)
The `Contract` class aggregates all functions and performs global post-processing.
*   **Storage Reconstruction**: It uses `sparser.rewrite_functions` to identify state variables and storage layouts across the entire contract [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:81-89]().
*   **AST Generation**: Converts the linear trace into an Abstract Syntax Tree (AST) using `folder.fold` to create high-level control structures like `if` and `while` [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:180-187]().

### Decompiler Data Flow

| Stage | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Ingestion** | `Loader.load_binary` | Converts hex string to byte array. |
| **Discovery** | `Loader.run` | Identifies function selectors and JUMPDESTs. |
| **Inference** | `Function.make_params` | Analyzes calldata usage to determine ABI types. |
| **Structuring** | `folder.fold` | Collapses jumps into loops and conditionals. |
| **Refinement** | `Contract.postprocess` | Resolves storage names and cross-function dependencies. |

### System Entity Mapping: Bytecode to AST
This diagram shows how the code entities in the `pano/` directory bridge the gap between raw bytecode and the final decompiled output.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ContractDesc["Smart Contract Structure"]
        FuncDesc["Function Logic & Params"]
    end

    subgraph "Code Entity Space"
        Bytecode["Raw EVM Bytecode"]
        
        LoaderEntity["Loader (loader.py)"]
        FuncEntity["Function (function.py)"]
        ContractEntity["Contract (contract.py)"]
        
        TildeMatch["tilde matching (~ operator)"]
        Folder["folder.py (Control Flow)"]
        Prettify["prettify.py (Output)"]
    end

    Bytecode --> LoaderEntity
    LoaderEntity -- "identifies" --> FuncEntity
    FuncEntity -- "uses" --> TildeMatch
    FuncEntity -- "populates" --> ContractEntity
    
    ContractEntity -- "calls" --> Folder
    Folder -- "generates AST" --> Prettify
    
    Prettify -.-> ContractDesc
    FuncEntity -.-> FuncDesc
```
Sources: [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/loader.py:85-111](), [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:44-80](), [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py:54-83]()

---

## Internal Pipeline Components

The decompiler relies on several specialized modules to handle the transformation of logic:

*   **Matcher (`pano/matcher.py`)**: Provides the logic for the Tilde pattern matching engine.
*   **Folder (`pano/folder.py`)**: Responsible for "folding" the linear execution trace into nested structures (e.g., converting a conditional jump into an `if/else` block) [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:181-181]().
*   **Rewriter (`pano/rewriter.py`)**: Applies transformation rules to simplify the AST.
*   **Prettify (`pano/prettify.py`)**: The final stage that converts the AST into human-readable Solidity-like syntax, including colorization for the console [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:10-12]().

### Execution Flow: Decompile Command
The following diagram traces the execution from the initial bytecode loading to the final post-processed contract.

```mermaid
sequenceDiagram
    participant L as Loader (loader.py)
    participant F as Function (function.py)
    participant C as Contract (contract.py)
    participant S as Sparser (sparser.py)

    L->>L: load_binary(code)
    L->>L: run(vm)
    Note over L: Discovers function hashes
    L->>F: __init__(hash, trace)
    F->>F: make_params()
    Note over F: Guesses types from cd access
    F-->>C: Add to functions list
    C->>C: postprocess()
    C->>S: rewrite_functions(functions)
    Note over S: Global storage analysis
    C->>C: make_asts()
    Note over C: Final AST folding & cleanup
```
Sources: [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/loader.py:165-214](), [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/function.py:141-150](), [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/pano/contract.py:81-113]()

## Requirements and Environment
*   **Python Version**: Strictly requires **Python 3.8** due to the Tilde language extension [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:17-17]().
*   **Caching**: The engine creates several cache directories:
    *   `cache_code/`: Raw bytecodes [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:68-68]().
    *   `cache_pan/`: Decompilation outputs [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:69-69]().
    *   `cache_pabi/`: Generated P-ABI files [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:70-70]().
*   **Databases**: Uses `supplement.db` (SQLite3) to store function definitions and metadata [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:71-72]().

Sources: [bundled_tools/panoramix_a75744cc2e7d1ad4cb3514d172d1872233f645fd/README.md:1-100]()

---

# Page: Helper Scripts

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

# Page: ghidra_decompile.py — Ghidra Headless Post-Script

# ghidra_decompile.py — Ghidra Headless Post-Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ghidra_decompile.py](scripts/ghidra_decompile.py)

</details>



This script is a Ghidra Python automation script designed to be executed via Ghidra's `analyzeHeadless` utility. It orchestrates the decompilation of an entire binary by iterating through all identified functions, extracting their C representation, and communicating progress back to the VS Code extension via a specific IPC signaling protocol over `stderr`.

## System Architecture & Data Flow

The script operates within the Ghidra Jython environment, where it has access to the Ghidra API (e.g., `ghidra.app.decompiler`) and predefined variables like `currentProgram`.

### Ghidra Decompilation Pipeline

The following diagram illustrates how `ghidra_decompile.py` interacts with the Ghidra Headless analyzer and the VS Code extension:

**Ghidra Automation Data Flow**
```mermaid
graph TD
    subgraph "VS Code Extension (DefaultCmd)"
        A["DefaultCmd._exec()"] -- "Spawn analyzeHeadless" --> B["Ghidra Process"]
    end

    subgraph "Ghidra Headless Environment"
        B -- "Loads" --> C["currentProgram"]
        B -- "Executes" --> D["ghidra_decompile.py"]
        D -- "Initializes" --> E["DecompInterface"]
        E -- "Iterates" --> F["FunctionManager"]
        
        subgraph "Per-Function Loop"
            F -- "Function Object" --> G["decompileFunction()"]
            G -- "DecompiledFunction" --> H["getC()"]
        end
    end

    subgraph "Output & IPC"
        H -- "C Code" --> I["Output .c File"]
        D -- "#DECOMPILE-PROGRESS" --> J["Unbuffered stderr"]
        J -- "Stream" --> A
    end
```
Sources: [scripts/ghidra_decompile.py:24-30](), [scripts/ghidra_decompile.py:42-53]()

## Key Implementation Details

### Unbuffered I/O Wrapper
To ensure that progress signals are received by the VS Code extension in real-time without being held in Python's internal buffers, the script implements an `Unbuffered` class. This class wraps `sys.stderr` and forces a `flush()` after every `write` or `writelines` call.

| Class | Method | Description |
| :--- | :--- | :--- |
| `Unbuffered` | `__init__` | Wraps a stream (e.g., `sys.stderr`). |
| `Unbuffered` | `write` | Writes data and immediately calls `self.stream.flush()`. |
| `Unbuffered` | `__getattr__` | Proxies all other attribute access to the underlying stream. |

Sources: [scripts/ghidra_decompile.py:10-22]()

### IPC Signaling Protocol
The script communicates its internal state to the parent process (the VS Code extension) using a text-based protocol on the `stderr` stream. This allows the extension's UI to update progress bars and status messages.

*   **Progress Signal**: `#DECOMPILE-PROGRESS,<current>,<total>,<function_name>`
    *   Example: `#DECOMPILE-PROGRESS,10,100,main` [scripts/ghidra_decompile.py:44-44]()
*   **Completion Signal**: `#DECOMPILE-STATUS,ok` [scripts/ghidra_decompile.py:53-53]()

### Decompilation Logic
The core logic utilizes the `DecompInterface` to transform Ghidra's internal function representation into C code.

1.  **Initialization**: An instance of `DecompInterface` is created and the `currentProgram` is opened [scripts/ghidra_decompile.py:28-29]().
2.  **Function Retrieval**: The `FunctionManager` provides an iterator for all functions in the program [scripts/ghidra_decompile.py:30-30]().
3.  **Argument Handling**: The script expects the destination file path as the first script argument (`argv[0]`) [scripts/ghidra_decompile.py:31-38]().
4.  **Resilient Iteration**: The script loops through all functions. If a specific function fails to decompile, the error is caught and written into the output file as a comment, allowing the rest of the binary to be processed [scripts/ghidra_decompile.py:49-52]().

**Logic Flow Diagram**
```mermaid
flowchart TD
    Start["Start Script"] --> InitDecomp["Initialize DecompInterface"]
    InitDecomp --> GetFuncs["Get All Functions from currentProgram"]
    GetFuncs --> OpenFile["Open Output File (argv[0])"]
    
    OpenFile --> LoopStart{"For each Function"}
    LoopStart -- "Next" --> Signal["Write #DECOMPILE-PROGRESS to stderr"]
    Signal --> Decompile["DecompInterface.decompileFunction()"]
    
    Decompile --> TryWrite{Try getC()}
    TryWrite -- "Success" --> WriteC["Write C code to file"]
    TryWrite -- "Exception" --> WriteErr["Write Error Comment to file"]
    
    WriteC --> LoopStart
    WriteErr --> LoopStart
    
    LoopStart -- "Done" --> SignalDone["Write #DECOMPILE-STATUS,ok"]
    SignalDone --> End["Exit"]
```
Sources: [scripts/ghidra_decompile.py:27-53]()

## Output Format
The resulting output is a single C source file containing all decompiled functions concatenated together. Each function is preceded by a header comment:

```c
/* Function: <function_name> */
void function_name(int param_1) {
    // ... decompiled code ...
}

/* vscode-decompiler: Error decompiling function: <error_details> */
```
Sources: [scripts/ghidra_decompile.py:45-52]()

---

# Page: ida_batch_decompile.py — IDA Pro Batch Plugin

# ida_batch_decompile.py — IDA Pro Batch Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ida_batch_decompile.py](scripts/ida_batch_decompile.py)

</details>



The `ida_batch_decompile.py` script is a multi-purpose IDA Pro plugin and standalone automation script designed to extend IDA Pro's capabilities with batch decompilation, code annotation, and headless execution. It serves as the bridge between the VS Code extension and the Hex-Rays decompiler, providing a structured way to extract decompiled C code and metadata from binary files.

### Plugin Architecture and Entry Points

The script is designed to be versatile, supporting three primary execution modes:
1.  **IDA GUI Script**: Executed via `File -> Script file...` within the IDA interface [scripts/ida_batch_decompile.py:11-11]().
2.  **Command-line Batch Mode**: Executed headlessly using IDA's `-B` and `-S` flags [scripts/ida_batch_decompile.py:12-12]().
3.  **IDA Plugin**: Installed into the IDA `plugins/` directory for persistent access [scripts/ida_batch_decompile.py:14-14]().

The `IdaBatchDecompile` class implements the standard `idaapi.plugin_t` interface, allowing it to integrate into the IDA Pro menu system and hotkey registry [scripts/ida_batch_decompile.py:417-450]().

### Subprocess Management: IdaDecompileBatchController

The `IdaDecompileBatchController` manages the lifecycle of decompilation jobs, particularly when running in batch mode. It handles the configuration of the environment and the orchestration of the Hex-Rays decompiler.

| Feature | Implementation Detail |
| :--- | :--- |
| **Output Management** | Uses a temporary directory or a specified `--outfile` to store results [scripts/ida_batch_decompile.py:149-150](). |
| **Batch Decompilation** | Wraps `idaapi.decompile_many()` to process multiple functions efficiently [scripts/ida_batch_decompile.py:150-150](). |
| **Logging** | Uses the standard `logging` module to track progress and errors during headless execution [scripts/ida_batch_decompile.py:38-38](). |

**Sources:** [scripts/ida_batch_decompile.py:206-207](), [scripts/ida_batch_decompile.py:149-150]()

### Annotation Subsystem

One of the core features of the script is its ability to enrich IDA's database with automated annotations. This is handled by the `IdaHelper` class and the `IdaLocation` wrapper.

#### XREFS and Code References
The script can automatically annotate functions with their cross-references. It uses `idautils.CodeRefsTo` to identify callers and appends this information as a function comment [scripts/ida_batch_decompile.py:71-72](), [scripts/ida_batch_decompile.py:153-177]().

#### Stack Variable Analysis
The script performs stack frame analysis to document local variables and arguments.
*   **Frame Identification**: Locates the stack frame using `GetFrame(self.start)` [scripts/ida_batch_decompile.py:101-101]().
*   **Offset Calculation**: Determines the base of the stack by looking for saved registers (` s`) or return addresses (` r`) [scripts/ida_batch_decompile.py:105-110]().
*   **Variable Enumeration**: Iterates through the stack size, extracting variable names, offsets (e.g., `[bp-10h]`), and sizes [scripts/ida_batch_decompile.py:113-130]().

**Sources:** [scripts/ida_batch_decompile.py:41-76](), [scripts/ida_batch_decompile.py:99-130](), [scripts/ida_batch_decompile.py:179-203]()

### Compatibility and Import Management

The script includes a compatibility layer to support both legacy IDA 6.x (Python 2.7) and modern IDA 7.x+ (Python 3.x) environments.

*   **IDA 7.x+ Detection**: Checks `idaapi.IDA_SDK_VERSION >= 700` to import `ida_idaapi` and `ida_kernwin` [scripts/ida_batch_decompile.py:30-34]().
*   **Import Image Enumeration**: The `get_imports()` method uses `idaapi.get_import_module_qty()` and `idaapi.get_import_module_name()` to list all external libraries the binary depends on [scripts/ida_batch_decompile.py:142-147]().

### Technical Entity Mapping

The following diagrams illustrate the relationship between the natural language requirements and the specific code entities implemented in the script.

#### Decompilation and Annotation Flow
This diagram shows how `IdaLocation` and `IdaHelper` interact to produce decompiled output and annotations.

```mermaid
graph TD
    subgraph "Logic Entities"
        "Batch Controller"["IdaDecompileBatchController"]
        "Helper Utilities"["IdaHelper"]
        "Location Wrapper"["IdaLocation"]
    end

    subgraph "IDA API Space"
        "HexRays"["idaapi.decompile"]
        "Functions"["idautils.Functions"]
        "Xrefs"["idautils.XrefsTo"]
        "Stack"["GetFrame"]
    end

    "Batch Controller" -->|"Uses"| "Helper Utilities"
    "Helper Utilities" -->|"Iterates"| "Functions"
    "Helper Utilities" -->|"Creates"| "Location Wrapper"
    "Location Wrapper" -->|"Calls"| "HexRays"
    "Location Wrapper" -->|"Extracts"| "Xrefs"
    "Location Wrapper" -->|"Analyzes"| "Stack"
    
    "Location Wrapper" -- "decompile()" --> "HexRays"
    "Location Wrapper" -- "get_function_args()" --> "Stack"
```
**Sources:** [scripts/ida_batch_decompile.py:41-45](), [scripts/ida_batch_decompile.py:77-84](), [scripts/ida_batch_decompile.py:99-101](), [scripts/ida_batch_decompile.py:133-138]()

#### Command Line and Plugin Entry
This diagram maps the execution modes to the class responsible for UI and Batch management.

```mermaid
graph LR
    subgraph "Entry Points"
        "CLI"["Command Line (-S)"]
        "GUI_Menu"["IDA Edit/Plugins Menu"]
        "GUI_Script"["IDA File/Script File"]
    end

    subgraph "Code Entities"
        "PluginClass"["IdaBatchDecompile (plugin_t)"]
        "UI_Form"["DecompileBatchForm"]
        "Controller"["IdaDecompileBatchController"]
    end

    "CLI" --> "Controller"
    "GUI_Menu" --> "PluginClass"
    "GUI_Script" --> "UI_Form"
    "PluginClass" --> "UI_Form"
    "UI_Form" --> "Controller"
```
**Sources:** [scripts/ida_batch_decompile.py:11-14](), [scripts/ida_batch_decompile.py:206-207](), [scripts/ida_batch_decompile.py:417-420]()

### Key Functions Reference

| Function/Class | Role |
| :--- | :--- |
| `IdaLocation.decompile()` | Invokes `idaapi.decompile()` and handles `DecompilationFailure` exceptions [scripts/ida_batch_decompile.py:77-84](). |
| `IdaHelper.annotate_xrefs()` | Iterates all functions and writes cross-reference data into function comments [scripts/ida_batch_decompile.py:153-177](). |
| `IdaHelper.get_imports()` | Yields the names of all imported modules in the binary [scripts/ida_batch_decompile.py:142-147](). |
| `IdaLocation.get_function_args()` | Parses the stack frame to return a list of local variables with offsets and sizes [scripts/ida_batch_decompile.py:99-130](). |

**Sources:** [scripts/ida_batch_decompile.py:77-84](), [scripts/ida_batch_decompile.py:142-147](), [scripts/ida_batch_decompile.py:153-155](), [scripts/ida_batch_decompile.py:99-100]()

---

# Page: Glossary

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