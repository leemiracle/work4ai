<!-- source: DeepWiki mcp.deepwiki.com · repo tintinweb/vscode-decompiler · page 1 Overview · fetched 2026-11-16 -->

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

