<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/iaito · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [src/common/AnalTask.cpp](src/common/AnalTask.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/common/SettingsUpgrade.cpp](src/common/SettingsUpgrade.cpp)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/widgets/AddressableItemList.h](src/widgets/AddressableItemList.h)
- [src/widgets/CallGraph.cpp](src/widgets/CallGraph.cpp)

</details>



This document provides a comprehensive introduction to iaito, covering its purpose, core features, architecture, and relationship to the radare2 reverse engineering framework. For detailed information about specific architectural components, see [Architecture](#2). For UI component details, see [User Interface Components](#3). For build and development setup, see [Build System and Development](#4).

## What is iaito

iaito is the official graphical user interface for radare2, a libre reverse engineering framework. It provides a comprehensive Qt-based GUI that exposes radare2's powerful analysis capabilities through an intuitive interface designed for reverse engineers, malware analysts, and security researchers.

**Key Identity:**
- Official GUI frontend for radare2
- Originally named "iaito" before being forked as Cutter
- Focuses on simplicity and parity with radare2 commands
- Maintains compatibility with all radare2 plugins and scripts

Sources: [README.md:1-12](), [CONTRIBUTING.md:1-8]()

## Core Features and Capabilities

iaito offers a wide range of reverse engineering capabilities through its integration with radare2:

| Feature Category | Capabilities |
|------------------|--------------|
| **Static Analysis** | Disassembly, control flow graphs, function analysis |
| **Memory Visualization** | Hexdump view, assembly view, decompiled code view |
| **Binary Analysis** | Section analysis, imports/exports, string analysis |
| **Advanced Analysis** | ESIL emulation, type analysis, cross-references |
| **Debugging** | Dynamic analysis, breakpoints, register inspection |
| **Extensibility** | radare2 plugin support, scripting capabilities |

**Analysis Options:**
iaito provides flexible analysis configuration through its `InitialOptionsDialog`, supporting analysis levels from basic (`aa`) to experimental (`aaaa`, `aaaaa`) with custom analysis command selection.

Sources: [README.md:10-11](), [src/dialogs/InitialOptionsDialog.cpp:70-89](), [src/common/InitialOptions.h:45]()

## High-Level System Architecture

The following diagram shows iaito's overall system architecture and main components:

### System Overview Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        MainWindow["MainWindow<br/>Central Application Hub"]
        
        subgraph "Analysis Views"
            HexdumpWidget["HexdumpWidget<br/>Memory Hex View"]
            DisassemblyWidget["DisassemblyWidget<br/>Assembly Code View"]
            GraphWidget["GraphWidget<br/>Control Flow Graphs"]
            DecompilerWidget["DecompilerWidget<br/>Decompiled Code"]
        end
        
        subgraph "Data Views"
            SectionsWidget["SectionsWidget<br/>Binary Sections"]
            FunctionsWidget["FunctionsWidget<br/>Function Lists"]
            ConsoleWidget["ConsoleWidget<br/>r2 Command Interface"]
        end
        
        subgraph "Dialog System"
            InitialOptionsDialog["InitialOptionsDialog<br/>Analysis Configuration"]
            NewFileDialog["NewFileDialog<br/>File Loading"]
        end
    end
    
    subgraph "Core Layer"
        IaitoCore["IaitoCore<br/>Singleton Core Abstraction"]
        AnalTask["AnalTask<br/>Analysis Pipeline"]
        Configuration["Configuration<br/>Settings Management"]
    end
    
    subgraph "Backend"
        radare2["radare2 Framework<br/>RCore Instance"]
        r2_libs["radare2 Libraries<br/>r_core, r_asm, r_anal, r_bin"]
    end
    
    MainWindow --> HexdumpWidget
    MainWindow --> DisassemblyWidget
    MainWindow --> GraphWidget
    MainWindow --> DecompilerWidget
    MainWindow --> SectionsWidget
    MainWindow --> FunctionsWidget
    MainWindow --> ConsoleWidget
    MainWindow --> InitialOptionsDialog
    MainWindow --> NewFileDialog
    
    HexdumpWidget --> IaitoCore
    DisassemblyWidget --> IaitoCore
    GraphWidget --> IaitoCore
    DecompilerWidget --> IaitoCore
    SectionsWidget --> IaitoCore
    FunctionsWidget --> IaitoCore
    ConsoleWidget --> IaitoCore
    InitialOptionsDialog --> AnalTask
    AnalTask --> IaitoCore
    
    IaitoCore --> radare2
    IaitoCore --> Configuration
    radare2 --> r2_libs
```

Sources: [README.md:7](), [src/dialogs/InitialOptionsDialog.h:15-21](), [src/common/AnalTask.h:9-13]()

## Core Component Relationships

This diagram shows how iaito's main classes interact and their responsibilities:

### Component Integration Diagram

```mermaid
graph LR
    subgraph "Application Initialization"
        main_function["main()<br/>Application Entry"]
        MainWindow_ctor["MainWindow::MainWindow()<br/>UI Setup"]
        InitialOptionsDialog_ctor["InitialOptionsDialog::InitialOptionsDialog()<br/>Analysis Setup"]
    end
    
    subgraph "Core Services"
        IaitoCore_singleton["IaitoCore (Singleton)<br/>Core()->instance()"]
        
        subgraph "Command Execution"
            cmd_methods["cmd(), cmdj(), cmdRaw()<br/>Synchronous Commands"]
            asyncCmd["asyncCmd(), R2Task<br/>Asynchronous Commands"]
        end
        
        subgraph "Analysis Pipeline"
            AnalTask_runTask["AnalTask::runTask()<br/>File Loading & Analysis"]
            analysis_commands["Analysis Commands<br/>aa, aac, aaa, aaaa"]
        end
    end
    
    subgraph "Widget System"
        AddressableItemList["AddressableItemList<T><br/>Base List Widget"]
        IaitoDockWidget["IaitoDockWidget<br/>Base Dock Widget"]
        MemoryDockWidget["MemoryDockWidget<br/>Memory-aware Widgets"]
    end
    
    subgraph "Backend Integration"
        RCore_instance["RCore*<br/>radare2 Core Instance"]
        RCoreLocked["RCoreLocked<br/>Thread-safe Access"]
    end
    
    main_function --> MainWindow_ctor
    MainWindow_ctor --> InitialOptionsDialog_ctor
    InitialOptionsDialog_ctor --> AnalTask_runTask
    
    AnalTask_runTask --> IaitoCore_singleton
    IaitoCore_singleton --> cmd_methods
    IaitoCore_singleton --> asyncCmd
    cmd_methods --> RCoreLocked
    asyncCmd --> RCoreLocked
    RCoreLocked --> RCore_instance
    
    AnalTask_runTask --> analysis_commands
    
    IaitoDockWidget --> AddressableItemList
    MemoryDockWidget --> IaitoDockWidget
    AddressableItemList --> IaitoCore_singleton
```

Sources: [src/widgets/AddressableItemList.h:19-41](), [src/common/AnalTask.cpp:31-123](), [src/dialogs/InitialOptionsDialog.cpp:18-24]()

## Technology Stack

iaito is built on the following core technologies:

| Component | Technology | Purpose |
|-----------|------------|---------|
| **GUI Framework** | Qt 5/6 | Cross-platform user interface |
| **Backend Engine** | radare2 | Binary analysis and reverse engineering |
| **Build System** | Meson (primary), QMake (legacy) | Compilation and dependency management |
| **Language** | C++ | Core application development |
| **Packaging** | Flatpak, Snap, native packages | Distribution across platforms |
| **CI/CD** | GitHub Actions | Automated testing and releases |

**Platform Support:**
- Linux (Ubuntu, Debian, Arch, Fedora)
- macOS (x64, ARM64)
- Windows (MSVC, MinGW)
- WSL (Windows Subsystem for Linux)

Sources: [README.md:7](), [README.md:30-48](), [README.md:53-76]()

## Installation and Distribution

iaito provides multiple installation methods to accommodate different user preferences and system configurations:

### Installation Methods

```mermaid
graph TD
    subgraph "Binary Distributions"
        github_releases["GitHub Releases<br/>Pre-built Binaries"]
        flatpak["Flatpak<br/>org.radare.iaito"]
        snap["Snap Store<br/>iaito snap"]
        distro_packages["Distribution Packages<br/>Arch, Debian, Fedora, etc."]
    end
    
    subgraph "Source Installation"
        source_build["Source Build<br/>./configure && make"]
        dependencies["Dependencies<br/>radare2 + Qt5/6"]
        plugin_build["Plugin Build<br/>make plugin"]
    end
    
    subgraph "Development Setup"
        dev_dependencies["Development Dependencies<br/>qttools5-dev, build-essential"]
        translation_support["Translation Support<br/>iaito-translations repo"]
    end
    
    github_releases --> flatpak
    github_releases --> snap
    github_releases --> distro_packages
    
    source_build --> dependencies
    plugin_build --> dependencies
    source_build --> dev_dependencies
    dev_dependencies --> translation_support
```

**Quick Installation (Flatpak):**
```bash
sudo flatpak remote-add flathub https://dl.flathub.org/repo/flathub.flatpakrepo
sudo flatpak install flathub org.radare.iaito
flatpak run org.radare.iaito
```

Sources: [README.md:30-48](), [README.md:49-90](), [README.md:92-106]()

## Settings and Configuration

iaito includes a sophisticated settings management system that handles configuration migration and theme management:

**Configuration Features:**
- Automatic settings migration between versions
- Layout management (Default and Debug layouts)
- Theme system with custom theme support
- Widget synchronization preferences
- Per-widget configuration persistence

The settings system uses versioned migrations to ensure compatibility across iaito updates, with the current settings version defined in `IAITO_SETTINGS_VERSION_CURRENT`.

Sources: [src/common/SettingsUpgrade.cpp:31-157](), [src/common/SettingsUpgrade.cpp:10-29]()

## Project Status and Community

iaito focuses on simplicity and maintainability, with active community support through multiple channels:

**Community Channels:**
- Discord: https://discord.gg/6RwDEJFr  
- Telegram: https://t.me/radare
- Mastodon: @radareorg
- Translation Platform: Crowdin

**Development Philosophy:**
- Emphasizes simplicity over feature complexity
- Reduces technical debt by removing unused dependencies
- Focuses on exposing radare2 capabilities rather than duplicating them
- Maintains compatibility with radare2 ecosystem

Sources: [README.md:18-26](), [CONTRIBUTING.md:3-8]()

---

