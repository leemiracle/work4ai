<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Resources/FileWindow.png](Resources/FileWindow.png)
- [Resources/MainWindow.png](Resources/MainWindow.png)
- [dyld_cache_extract.xcodeproj/project.pbxproj](dyld_cache_extract.xcodeproj/project.pbxproj)
- [dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata](dyld_cache_extract.xcodeproj/project.xcworkspace/contents.xcworkspacedata)

</details>



## Purpose and Scope
`dyld_cache_extract` is a macOS utility designed to inspect and extract individual or all dynamic libraries (`.dylib`) from the `dyld_shared_cache` files found on macOS and iOS systems [README.md:16-21](). Delivered in dual formats—a command-line interface (CLI) and a native Cocoa graphical user interface (GUI)—the project encapsulates its core parsing logic within a shared C++ static library (`libDCE.a`) [dyld_cache_extract.xcodeproj/project.pbxproj:36]().

This page serves as a high-level parent overview of the repository structure, architecture, and delivery mechanisms. For detailed instructions on building and execution, see [Getting Started and Usage](#1.1). For details on the directory layout and Xcode targets, see [Project Layout and Targets](#1.2).

Sources: `README.md:1-51`, `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

---

## Obsolescence Notice
The `dyld_cache_extract` project is officially marked as **obsolete** [README.md:6](). Users and developers looking for modern alternatives or continued maintenance are advised to migrate to the successor project, [`dyld-cache-dump`](https://github.com/macmade/dyld-cache-dump) [README.md:11-15]().

Sources: `README.md:1-15`

---

## Dual Delivery Architecture: CLI and GUI
The codebase delivers functionality through two primary user-facing interfaces built on top of the DCE core engine (`libDCE.a`) [dyld_cache_extract.xcodeproj/project.pbxproj:36]().

1. **Command-Line Interface (CLI)**: A lightweight command-line utility (`dyld_cache_extract`) providing direct parsing, cache inspection (`--info`), and library extraction (`--extract`, `--extract-all`) [README.md:25-35]().
2. **Graphical User Interface (GUI)**: A native macOS application (`DCE-GUI`) featuring cache file discovery in `/var/db/dyld`, recent files tracking, interactive table bindings (`ImageItem.m`, `FileItem.m`), and window controllers (`MainWindowController.m`, `FileWindowController.m`) [dyld_cache_extract.xcodeproj/project.pbxproj:12-21]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared Cache File"] --> B["Command-Line Interface Tool"]
        A --> C["macOS Cocoa GUI Application"]
    end
    subgraph "Code Entity Space"
        CacheFile["CacheFile.cpp"] --> CLI["main.cpp"]
        CacheFile --> GUI["MainWindowController.m"]
        CacheFile --> Lib["libDCE.a"]
    end
    B -.-> CLI
    C -.-> GUI
    CLI --> Lib
    GUI --> Lib

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Dual delivery architecture mapping natural language system concepts to `main.cpp`, `MainWindowController.m`, and `libDCE.a`.*

Sources: `README.md:16-35`, `dyld_cache_extract.xcodeproj/project.pbxproj:10-36`

---

## Xcode Targets and Submodules
The Xcode workspace `dyld_cache_extract.xcodeproj` organizes the codebase into three main build targets and integrates supporting submodules:

```mermaid
graph TD
    subgraph "Xcode Targets"
        T1["libDCE.a (Static Library Target)"]
        T2["dyld_cache_extract (Command Line Target)"]
        T3["DCE-GUI (Application Target)"]
    end
    
    subgraph "Source Subsystems"
        S1["BinaryStream.cpp / CacheFile.cpp"]
        S2["main.cpp"]
        S3["MainWindowController.m / FileWindowController.m"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T3 --> T1
    T2 --> T1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Xcode target dependency mapping linking build targets to underlying implementation files like `BinaryStream.cpp` and `FileWindowController.m`.*

For details on the project layout, source directories (`DCE/`, `DCE-GUI/`, `dyld_cache_extract/`), and submodule wiring, see [Project Layout and Targets](#1.2).

Sources: `dyld_cache_extract.xcodeproj/project.pbxproj:1-58`

---

## Child Pages
- **[Getting Started and Usage](#1.1)**: Cloning with submodules, building via Xcode schemes, and CLI flag syntax (`--help`, `--info`, `--extract`, `--extract-all`).
- **[Project Layout and Targets](#1.2)**: Comprehensive mapping of repository directories (`DCE/`, `DCE-GUI/`, `dyld_cache_extract/`, `Submodules/`) to build artifacts.

Sources: `README.md:1-51`

---

