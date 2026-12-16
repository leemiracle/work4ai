# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/Iaito.cpp](src/core/Iaito.cpp)
- [src/core/Iaito.h](src/core/Iaito.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/dialogs/EditStringDialog.cpp](src/dialogs/EditStringDialog.cpp)
- [src/dialogs/EditStringDialog.h](src/dialogs/EditStringDialog.h)
- [src/dialogs/EditStringDialog.ui](src/dialogs/EditStringDialog.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



This document covers iaito's high-level architecture, including the core application framework, widget system, and backend integration patterns. For specific widget implementations, see [User Interface Components](#3). For build system details, see [Build System and Development](#4).

## Application Framework

The application is built around a centralized architecture with `MainWindow` as the coordination hub and `IaitoCore` as the radare2 abstraction layer.

### Core Coordination

```mermaid
graph TD
    MainWindow["MainWindow<br/>Central Coordinator"]
    IaitoCore["IaitoCore<br/>Singleton Backend"]
    Configuration["Configuration<br/>Settings Manager"]
    
    MainWindow --> IaitoCore
    MainWindow --> Configuration
    
    subgraph "UI Layer"
        MemoryWidgets["Memory Widgets<br/>HexdumpWidget, DisassemblyWidget<br/>GraphWidget, DecompilerWidget"]
        AnalysisWidgets["Analysis Widgets<br/>FunctionsWidget, SectionsWidget<br/>StringsWidget, ConsoleWidget"]
        DialogComponents["Dialog Components<br/>NewFileDialog, InitialOptionsDialog<br/>XrefsDialog, PreferencesDialog"]
    end
    
    MainWindow --> MemoryWidgets
    MainWindow --> AnalysisWidgets
    MainWindow --> DialogComponents
    
    subgraph "Backend"
        RCoreLocked["RCoreLocked<br/>Thread-safe Access"]
        RadareCore["radare2 RCore<br/>Analysis Engine"]
    end
    
    IaitoCore --> RCoreLocked
    RCoreLocked --> RadareCore
```

**Core Application Coordination**

The `MainWindow` class serves as the central coordinator, managing all dock widgets and coordinating between UI components. It maintains references to all major widget types and handles layout management, plugin integration, and global application state.

Sources: [src/core/MainWindow.cpp:138-310](), [src/core/MainWindow.h:66-355]()

### Backend Abstraction

```mermaid
graph TB
    subgraph "IaitoCore API"
        CommandSync["cmd()<br/>cmdRaw()<br/>cmdj()"]
        CommandAsync["asyncCmd()<br/>asyncCmdEsil()<br/>R2Task"]
        CoreServices["seek()<br/>loadFile()<br/>setConfig()<br/>getConfig()"]
    end
    
    subgraph "Thread Safety"
        RCoreLocked["RCoreLocked<br/>RAII Mutex Guard"]
        CoreMutex["QMutex coreMutex<br/>Serializes Access"]
    end
    
    subgraph "radare2 Backend"
        RCore["RCore*<br/>Native r2 Instance"]
        R2Libraries["r_core, r_asm, r_anal<br/>r_bin, r_debug, r_io"]
    end
    
    CommandSync --> RCoreLocked
    CommandAsync --> RCoreLocked
    CoreServices --> RCoreLocked
    
    RCoreLocked --> CoreMutex
    RCoreLocked --> RCore
    RCore --> R2Libraries
```

**Backend Integration Architecture**

The `IaitoCore` singleton provides a clean abstraction over the radare2 backend. All radare2 access goes through `RCoreLocked` which provides RAII-style mutex locking to ensure thread safety.

Sources: [src/core/Iaito.cpp:154-191](), [src/core/Iaito.h:53-559]()

## Widget System Architecture

The widget system follows a hierarchical inheritance pattern with specialized base classes for different widget types.

### Widget Hierarchy

```mermaid
graph TD
    QDockWidget["QDockWidget<br/>Qt Base Class"]
    
    IaitoDockWidget["IaitoDockWidget<br/>Base Dock Widget<br/>- Plugin support<br/>- Common functionality"]
    
    MemoryDockWidget["MemoryDockWidget<br/>Memory-aware Base<br/>- Seekable interface<br/>- Address synchronization"]
    
    ListDockWidget["ListDockWidget<br/>List Display Base<br/>- Model/View pattern<br/>- Filtering support"]
    
    AddressableDockWidget["AddressableDockWidget<br/>Address Navigation<br/>- Context menus<br/>- Address operations"]
    
    QDockWidget --> IaitoDockWidget
    IaitoDockWidget --> MemoryDockWidget
    IaitoDockWidget --> ListDockWidget
    IaitoDockWidget --> AddressableDockWidget
    
    subgraph "Memory Widgets"
        HexdumpWidget["HexdumpWidget<br/>Raw Memory View"]
        DisassemblyWidget["DisassemblyWidget<br/>Assembly Display"]
        GraphWidget["GraphWidget<br/>Control Flow Graphs"]
        DecompilerWidget["DecompilerWidget<br/>High-level Code"]
    end
    
    subgraph "Analysis Widgets"
        FunctionsWidget["FunctionsWidget<br/>Function List"]
        SectionsWidget["SectionsWidget<br/>Binary Sections"]
        StringsWidget["StringsWidget<br/>String Data"]
        ConsoleWidget["ConsoleWidget<br/>Command Interface"]
    end
    
    MemoryDockWidget --> HexdumpWidget
    MemoryDockWidget --> DisassemblyWidget
    MemoryDockWidget --> GraphWidget
    MemoryDockWidget --> DecompilerWidget
    
    ListDockWidget --> FunctionsWidget
    ListDockWidget --> SectionsWidget
    ListDockWidget --> StringsWidget
    AddressableDockWidget --> ConsoleWidget
```

**Widget Inheritance Hierarchy**

The widget system provides three main base classes: `MemoryDockWidget` for widgets that display memory content, `ListDockWidget` for widgets that display lists of data, and `AddressableDockWidget` for widgets that can navigate to addresses.

Sources: [src/core/MainWindow.cpp:396-493](), [src/core/MainWindow.h:253-292]()

### Widget Instantiation and Management

```mermaid
graph LR
    subgraph "Widget Factory"
        WidgetTypeMap["widgetTypeToConstructorMap<br/>QString -> Constructor"]
        GetNewInstance["getNewInstance<T>()<br/>Template Factory"]
    end
    
    subgraph "Widget Registration"
        InitDocks["initDocks()<br/>Creates all widgets"]
        AddWidget["addWidget()<br/>Registers widget"]
        AddExtraWidget["addExtraWidget()<br/>Transient widgets"]
    end
    
    subgraph "Widget Collections"
        DockWidgets["QList<IaitoDockWidget*><br/>dockWidgets"]
        PluginDocks["QList<IaitoDockWidget*><br/>pluginDocks"]
    end
    
    WidgetTypeMap --> GetNewInstance
    GetNewInstance --> InitDocks
    InitDocks --> AddWidget
    AddWidget --> DockWidgets
    AddExtraWidget --> DockWidgets
    AddExtraWidget --> PluginDocks
```

**Widget Factory and Management System**

The `MainWindow` uses a factory pattern to create widgets, with a map from widget type strings to constructor functions. All widgets are tracked in collections for lifecycle management.

Sources: [src/core/MainWindow.cpp:121-125](), [src/core/MainWindow.cpp:174-179](), [src/core/MainWindow.cpp:487-492]()

## Context Menu System

The context menu system provides extensible, context-aware menus for different widget types.

### Context Menu Architecture

```mermaid
graph TD
    subgraph "Context Menu Types"
        DisassemblyContextMenu["DisassemblyContextMenu<br/>- Edit instructions<br/>- Set breakpoints<br/>- Analyze functions"]
        AddressableContextMenu["AddressableContextMenu<br/>- Show in widgets<br/>- Copy addresses<br/>- Navigate"]
    end
    
    subgraph "Menu Extensions"
        PluginMenus["Plugin Menus<br/>disassemblyContextMenuExtensions<br/>addressableContextMenuExtensions"]
        DynamicMenus["Dynamic Menus<br/>- Structure offsets<br/>- Relative addressing<br/>- Set base menus"]
    end
    
    subgraph "Action System"
        MenuActions["QAction Objects<br/>- Keyboard shortcuts<br/>- Icon support<br/>- Enable/disable state"]
        ActionSlots["Slot Handlers<br/>- Edit operations<br/>- Navigation<br/>- Analysis commands"]
    end
    
    DisassemblyContextMenu --> PluginMenus
    AddressableContextMenu --> PluginMenus
    
    DisassemblyContextMenu --> DynamicMenus
    DisassemblyContextMenu --> MenuActions
    MenuActions --> ActionSlots
```

**Context Menu System Architecture**

Context menus are built dynamically based on the current selection and available operations. They support plugin extensions and provide consistent keyboard shortcuts across the application.

Sources: [src/menus/DisassemblyContextMenu.cpp:23-228](), [src/menus/DisassemblyContextMenu.h:12-299]()

### Context Menu State Management

```mermaid
sequenceDiagram
    participant Widget as "Widget"
    participant ContextMenu as "DisassemblyContextMenu"
    participant Core as "IaitoCore"
    
    Widget->>ContextMenu: "aboutToShow()"
    ContextMenu->>ContextMenu: "aboutToShowSlot()"
    ContextMenu->>Core: "cmdj(\"aoj @ address\")"
    Core-->>ContextMenu: "Instruction info"
    ContextMenu->>ContextMenu: "updateMenuItems()"
    ContextMenu->>ContextMenu: "setupRenaming()"
    ContextMenu->>Widget: "show()"
    
    Widget->>ContextMenu: "actionTriggered()"
    ContextMenu->>Core: "executeCommand()"
    Core-->>ContextMenu: "result"
    ContextMenu->>Widget: "refreshView()"
```

**Context Menu State Management Flow**

Context menus query the current state when shown and update their available actions based on the current selection, instruction type, and available operations.

Sources: [src/menus/DisassemblyContextMenu.cpp:605-668](), [src/menus/DisassemblyContextMenu.cpp:552-603]()

## Command Execution System

The command execution system provides both synchronous and asynchronous interfaces to the radare2 backend.

### Command Execution Patterns

```mermaid
graph TB
    subgraph "Synchronous Commands"
        CmdSync["cmd(const char*)<br/>Direct execution"]
        CmdRaw["cmdRaw(const char*)<br/>Raw command"]
        CmdJson["cmdj(const char*)<br/>JSON response"]
    end
    
    subgraph "Asynchronous Commands"
        AsyncCmd["asyncCmd()<br/>Returns R2Task"]
        R2Task["R2Task<br/>- finished signal<br/>- getResult()"]
        TaskManager["AsyncTaskManager<br/>- Task tracking<br/>- Progress indication"]
    end
    
    subgraph "Thread Safety"
        CoreLock["CORE_LOCK() macro<br/>RCoreLocked guard"]
        MutexGuard["QMutex coreMutex<br/>Serializes access"]
    end
    
    CmdSync --> CoreLock
    CmdRaw --> CoreLock
    CmdJson --> CoreLock
    AsyncCmd --> R2Task
    R2Task --> TaskManager
    
    CoreLock --> MutexGuard
```

**Command Execution Architecture**

The system provides both blocking and non-blocking command execution. All commands go through the `CORE_LOCK()` macro which ensures thread-safe access to the radare2 core.

Sources: [src/core/Iaito.cpp:441-453](), [src/core/Iaito.cpp:502-522](), [src/core/Iaito.cpp:560-570]()

### Signal-Based Communication

```mermaid
graph TB
    subgraph "Core Signals"
        SeekChanged["seekChanged(RVA)<br/>Address navigation"]
        RefreshAll["refreshAll()<br/>Global refresh"]
        FlagsChanged["flagsChanged()<br/>Flag updates"]
        FunctionsChanged["functionsChanged()<br/>Function updates"]
    end
    
    subgraph "Widget Responses"
        MemoryWidgets["Memory Widgets<br/>Update displays"]
        AnalysisWidgets["Analysis Widgets<br/>Refresh data"]
        StatusBar["Status Bar<br/>Show address"]
    end
    
    SeekChanged --> MemoryWidgets
    SeekChanged --> StatusBar
    RefreshAll --> MemoryWidgets
    RefreshAll --> AnalysisWidgets
    FlagsChanged --> AnalysisWidgets
    FunctionsChanged --> AnalysisWidgets
```

**Signal-Based Communication System**

The application uses Qt signals to coordinate updates between the core and UI components. This decouples the backend from the UI and allows multiple widgets to respond to the same events.

Sources: [src/core/Iaito.h:520-559](), [src/core/MainWindow.cpp:219-235]()

This architecture provides a clean separation between the radare2 backend, application logic, and user interface while maintaining thread safety and extensibility through plugins.

---

# Page: Application Core

# Application Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/Iaito.cpp](src/core/Iaito.cpp)
- [src/core/Iaito.h](src/core/Iaito.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/dialogs/EditStringDialog.cpp](src/dialogs/EditStringDialog.cpp)
- [src/dialogs/EditStringDialog.h](src/dialogs/EditStringDialog.h)
- [src/dialogs/EditStringDialog.ui](src/dialogs/EditStringDialog.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



The Application Core encompasses the central coordination mechanisms of iaito, including the main window framework, the backend interface singleton, and the core application orchestration patterns. This system serves as the foundation for all user interface components and backend operations.

For information about specific widget implementations and UI components, see [Widget System](#2.2). For details about radare2 integration and command execution, see [Backend Integration](#2.3).

## Core Architecture Overview

The application core consists of two primary components working in tandem: `MainWindow` as the central GUI coordinator and `IaitoCore` as the backend interface singleton. These components establish the fundamental application structure and provide the coordination layer for all other subsystems.

**Core Architecture Components**

```mermaid
graph TD
    subgraph "Application Core"
        MW["MainWindow<br/>Central GUI Coordinator"]
        IC["IaitoCore<br/>Backend Interface Singleton"]
        
        subgraph "UI Management"
            DW["dockWidgets<br/>Widget Registry"]
            PD["pluginDocks<br/>Plugin Widget Registry"]
            CFG["Configuration<br/>Settings Management"]
        end
        
        subgraph "Backend Interface"
            RCL["RCoreLocked<br/>Thread-Safe Access"]
            CMD["Command Interface<br/>cmd(), cmdj(), asyncCmd()"]
            EVT["Event System<br/>Qt Signals"]
        end
    end
    
    subgraph "radare2 Backend"
        RC["RCore<br/>Native Analysis Engine"]
    end
    
    subgraph "UI Components"
        WIDGETS["IaitoDockWidget<br/>Base Widget Classes"]
        MENUS["Context Menus<br/>Dynamic Actions"]
    end
    
    MW --> DW
    MW --> PD
    MW --> CFG
    MW --> IC
    
    IC --> RCL
    IC --> CMD
    IC --> EVT
    
    RCL --> RC
    CMD --> RC
    
    DW --> WIDGETS
    MW --> MENUS
    
    WIDGETS --> IC
    MENUS --> IC
```

Sources: [src/core/MainWindow.h:66-355](), [src/core/Iaito.h:53-55](), [src/core/MainWindow.cpp:138-147]()

## MainWindow: Central GUI Coordinator

The `MainWindow` class serves as the primary application window and central coordinator for all GUI components. It manages the dock widget system, handles application-wide actions, and coordinates between different UI components.

**MainWindow Responsibilities**

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| Widget Management | `addWidget()`, `removeWidget()`, `addMemoryDockWidget()` | Manages dock widget lifecycle and registration |
| Layout Management | `restoreDocks()`, `saveSettings()`, `readSettings()` | Handles window layouts and user preferences |
| Menu Systems | `initToolBar()`, `getMenuByType()` | Initializes and manages menu bars and toolbars |
| Plugin Integration | `addPluginDockWidget()` | Provides plugin registration and integration |
| Project Operations | `saveProject()`, `openProject()`, `finalizeOpen()` | Handles project lifecycle management |

**Widget Management System**

```mermaid
graph TD
    subgraph "MainWindow Widget Management"
        MW["MainWindow"]
        
        subgraph "Widget Registries"
            DWL["dockWidgets<br/>QList&lt;IaitoDockWidget*&gt;"]
            PDL["pluginDocks<br/>QList&lt;IaitoDockWidget*&gt;"]
            WTC["widgetTypeToConstructorMap<br/>Factory Functions"]
        end
        
        subgraph "Core Widgets"
            CD["consoleDock<br/>ConsoleWidget"]
            FD["functionsDock<br/>FunctionsWidget"]
            DD["dashboardDock<br/>Dashboard"]
            SD["sectionsDock<br/>SectionsWidget"]
        end
        
        subgraph "Memory Widgets"
            HW["HexdumpWidget"]
            DIS["DisassemblyWidget"]
            GW["GraphWidget"]
            DEC["DecompilerWidget"]
        end
    end
    
    MW --> DWL
    MW --> PDL
    MW --> WTC
    
    DWL --> CD
    DWL --> FD
    DWL --> DD
    DWL --> SD
    
    DWL --> HW
    DWL --> DIS
    DWL --> GW
    DWL --> DEC
```

Sources: [src/core/MainWindow.h:253-292](), [src/core/MainWindow.cpp:396-493](), [src/core/MainWindow.cpp:174-179]()

## IaitoCore: Backend Interface Singleton

`IaitoCore` implements the singleton pattern to provide a unified interface to the radare2 backend. It manages thread-safe access to radare2's `RCore` and provides high-level methods for all backend operations.

**IaitoCore Command Interface**

| Method Category | Methods | Purpose |
|----------------|---------|---------|
| Synchronous Commands | `cmd()`, `cmdj()`, `cmdRaw()` | Direct command execution with immediate results |
| Asynchronous Commands | `asyncCmd()`, `asyncCmdEsil()` | Non-blocking command execution with task management |
| Specialized Commands | `cmdRawAt()`, `cmdjAt()` | Commands executed at specific addresses |
| Configuration | `setConfig()`, `getConfig()`, `getConfigi()` | radare2 configuration management |

**Thread-Safe Backend Access**

```mermaid
graph TD
    subgraph "IaitoCore Thread Safety"
        IC["IaitoCore<br/>Singleton Instance"]
        
        subgraph "Core Access"
            CL["core()<br/>Returns RCoreLocked"]
            RCL["RCoreLocked<br/>RAII Mutex Lock"]
            CM["coreMutex<br/>QMutex"]
        end
        
        subgraph "Command Execution"
            SYNC["Synchronous Commands<br/>cmd(), cmdj(), cmdRaw()"]
            ASYNC["Asynchronous Commands<br/>asyncCmd(), R2Task"]
            CFG_CMD["Configuration Commands<br/>setConfig(), getConfig()"]
        end
        
        subgraph "radare2 Backend"
            RC["core_<br/>RCore* Native Instance"]
            RAPI["radare2 API<br/>r_core_cmd(), r_config_set()"]
        end
    end
    
    IC --> CL
    CL --> RCL
    RCL --> CM
    
    IC --> SYNC
    IC --> ASYNC
    IC --> CFG_CMD
    
    SYNC --> RCL
    ASYNC --> RCL
    CFG_CMD --> RCL
    
    RCL --> RC
    RC --> RAPI
```

Sources: [src/core/Iaito.cpp:154-190](), [src/core/Iaito.h:76-196](), [src/core/Iaito.cpp:207-210]()

## Component Interaction Patterns

The Application Core establishes several key interaction patterns that govern how components communicate and coordinate operations throughout the application.

**Core Interaction Flow**

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant MW as "MainWindow"
    participant IC as "IaitoCore"
    participant RCL as "RCoreLocked"
    participant R2 as "radare2"
    
    UI->>MW: User Action
    MW->>IC: Request Operation
    IC->>RCL: Acquire Core Lock
    RCL->>R2: Execute Command
    R2-->>RCL: Return Result
    RCL-->>IC: Release Lock, Return Data
    IC-->>MW: Emit Signal/Return Data
    MW-->>UI: Update Display
    
    Note over IC,R2: Thread-safe access via RAII lock
    Note over MW,UI: Qt signal/slot communication
```

Sources: [src/core/Iaito.cpp:441-453](), [src/core/MainWindow.cpp:219-234]()

## Initialization and Lifecycle

The application core follows a specific initialization sequence that establishes the proper order of component setup and configuration.

**Application Startup Sequence**

```mermaid
graph TD
    subgraph "Application Initialization"
        START["Application Start"]
        
        subgraph "Core Initialization"
            IC_INIT["IaitoCore::initialize()"]
            R2_INIT["r_core_new()<br/>radare2 Core Creation"]
            PLUGIN_LOAD["Plugin Loading<br/>r_core_loadlibs()"]
            CONFIG_LOAD["Configuration Loading<br/>loadIaitoRC()"]
        end
        
        subgraph "MainWindow Setup"
            MW_INIT["MainWindow Constructor"]
            UI_INIT["initUI()<br/>UI Component Setup"]
            DOCK_INIT["initDocks()<br/>Widget Creation"]
            TOOLBAR_INIT["initToolBar()<br/>Toolbar Setup"]
        end
        
        subgraph "File Operations"
            FILE_OPEN["File Loading<br/>loadFile()"]
            ANALYZE["Analysis Setup<br/>displayInitialOptionsDialog()"]
            FINALIZE["finalizeOpen()<br/>Complete Setup"]
        end
    end
    
    START --> IC_INIT
    IC_INIT --> R2_INIT
    R2_INIT --> PLUGIN_LOAD
    PLUGIN_LOAD --> CONFIG_LOAD
    
    START --> MW_INIT
    MW_INIT --> UI_INIT
    UI_INIT --> DOCK_INIT
    DOCK_INIT --> TOOLBAR_INIT
    
    CONFIG_LOAD --> FILE_OPEN
    TOOLBAR_INIT --> FILE_OPEN
    FILE_OPEN --> ANALYZE
    ANALYZE --> FINALIZE
```

Sources: [src/core/Iaito.cpp:212-268](), [src/core/MainWindow.cpp:151-310](), [src/core/MainWindow.cpp:585-686]()

## Configuration and Settings Management

The Application Core manages both application-level settings and radare2 configuration through a unified system that persists user preferences and maintains session state.

**Configuration Management**

| Component | Scope | Storage | Methods |
|-----------|-------|---------|---------|
| `Configuration` class | UI preferences, themes | QSettings | `readSettings()`, `saveSettings()` |
| `IaitoCore` config | radare2 settings | RConfig | `setConfig()`, `getConfig()` |
| Layout management | Widget arrangements | QSettings | `saveLayouts()`, `loadLayouts()` |

The core maintains separation between UI state (managed by `MainWindow`) and analysis engine state (managed by `IaitoCore`), while providing coordination mechanisms for operations that affect both layers.

Sources: [src/core/MainWindow.cpp:870-896](), [src/core/Iaito.cpp:1121-1174](), [src/core/MainWindow.h:251]()

---

# Page: Widget System

# Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)

</details>



The widget system provides a comprehensive docking interface framework that enables iaito's modular GUI architecture. This system manages the creation, layout, and lifecycle of all UI components including memory viewers, analysis tools, and debugging panels. The widget system is built on Qt's dock widget framework and provides specialized base classes for different widget categories.

For information about the core application framework, see [Application Core](#2.1). For backend integration details, see [Backend Integration](#2.3).

## Widget Hierarchy

The widget system is organized around a clear inheritance hierarchy that provides common functionality and enforces consistent behavior across all UI components.

### Base Widget Classes

```mermaid
graph TD
    QDockWidget["QDockWidget<br/>(Qt Base Class)"]
    
    IaitoDockWidget["IaitoDockWidget<br/>Base Dock Widget"]
    
    MemoryDockWidget["MemoryDockWidget<br/>Memory-Aware Base"]
    ListDockWidget["ListDockWidget<br/>List Display Base"]
    AddressableDockWidget["AddressableDockWidget<br/>Address Navigation"]
    
    QDockWidget --> IaitoDockWidget
    IaitoDockWidget --> MemoryDockWidget
    IaitoDockWidget --> ListDockWidget
    IaitoDockWidget --> AddressableDockWidget
    
    MemoryDockWidget --> HexdumpWidget["HexdumpWidget<br/>Hex Memory View"]
    MemoryDockWidget --> DisassemblyWidget["DisassemblyWidget<br/>Assembly View"]
    MemoryDockWidget --> GraphWidget["GraphWidget<br/>Control Flow"]
    MemoryDockWidget --> DecompilerWidget["DecompilerWidget<br/>High-level Code"]
    
    ListDockWidget --> SectionsWidget["SectionsWidget<br/>Binary Sections"]
    ListDockWidget --> FunctionsWidget["FunctionsWidget<br/>Function List"]
    ListDockWidget --> StringsWidget["StringsWidget<br/>String Data"]
    
    IaitoDockWidget --> ConsoleWidget["ConsoleWidget<br/>Command Interface"]
    IaitoDockWidget --> DebugActions["DebugActions<br/>Debug Controls"]
```

The `IaitoDockWidget` base class provides common functionality for window management, synchronization capabilities, and integration with the main window's layout system. Memory-aware widgets inherit from `MemoryDockWidget` to gain address navigation and memory synchronization features.

Sources: [src/widgets/MemoryDockWidget.h](), [src/widgets/HexdumpWidget.h:31](), [src/widgets/DisassemblyWidget.h:20]()

### Widget Type System

Each widget class implements a static `getWidgetType()` method that returns a unique string identifier used for widget registration and factory creation:

```mermaid
graph LR
    WidgetTypes["Widget Type Identifiers"]
    
    WidgetTypes --> Hexdump["'Hexdump'"]
    WidgetTypes --> Disassembly["'Disassembly'"] 
    WidgetTypes --> Graph["'Graph'"]
    WidgetTypes --> Decompiler["'Decompiler'"]
    
    Hexdump --> HexdumpWidget
    Disassembly --> DisassemblyWidget
    Graph --> GraphWidget
    Decompiler --> DecompilerWidget
```

Sources: [src/widgets/HexdumpWidget.cpp:292-295](), [src/widgets/DisassemblyWidget.h:27]()

## Widget Management System

The `MainWindow` class serves as the central widget manager, coordinating widget creation, layout, and lifecycle through several key mechanisms.

### Widget Factory and Registration

```mermaid
graph TD
    MainWindow["MainWindow"]
    
    FactoryMap["widgetTypeToConstructorMap<br/>QMap&lt;QString, function&gt;"]
    
    MainWindow --> FactoryMap
    
    FactoryMap --> GraphConstructor["getNewInstance&lt;GraphWidget&gt;"]
    FactoryMap --> DisassemblyConstructor["getNewInstance&lt;DisassemblyWidget&gt;"]
    FactoryMap --> HexdumpConstructor["getNewInstance&lt;HexdumpWidget&gt;"]
    FactoryMap --> DecompilerConstructor["getNewInstance&lt;DecompilerWidget&gt;"]
    
    GraphConstructor --> GraphWidget
    DisassemblyConstructor --> DisassemblyWidget
    HexdumpConstructor --> HexdumpWidget
    DecompilerConstructor --> DecompilerWidget
```

The widget factory system uses a map of widget type strings to constructor functions, enabling dynamic widget creation:

| Widget Type | Constructor Function | Purpose |
|-------------|---------------------|---------|
| `"Graph"` | `getNewInstance<GraphWidget>` | Control flow graphs |
| `"Disassembly"` | `getNewInstance<DisassemblyWidget>` | Assembly code view |
| `"Hexdump"` | `getNewInstance<HexdumpWidget>` | Raw memory hex view |
| `"Decompiler"` | `getNewInstance<DecompilerWidget>` | Decompiled source view |

Sources: [src/core/MainWindow.cpp:174-179](), [src/core/MainWindow.cpp:121-125]()

### Widget Collection Management

MainWindow maintains several collections to track different categories of widgets:

```mermaid
graph TD
    MainWindow["MainWindow"]
    
    DockWidgets["dockWidgets<br/>QList&lt;IaitoDockWidget*&gt;"]
    PluginDocks["pluginDocks<br/>QList&lt;IaitoDockWidget*&gt;"]
    
    MainWindow --> DockWidgets
    MainWindow --> PluginDocks
    
    DockWidgets --> CoreWidgets["Core Application Widgets"]
    DockWidgets --> ExtraWidgets["Extra Memory Widgets"]
    
    PluginDocks --> PluginWidgets["Plugin-Provided Widgets"]
    
    CoreWidgets --> functionsDock["functionsDock"]
    CoreWidgets --> consoleDock["consoleDock"]
    CoreWidgets --> sectionsDock["sectionsDock"]
    
    ExtraWidgets --> ExtraGraph["Extra GraphWidget"]
    ExtraWidgets --> ExtraHexdump["Extra HexdumpWidget"]
    ExtraWidgets --> ExtraDisasm["Extra DisassemblyWidget"]
```

Sources: [src/core/MainWindow.h:253-254](), [src/core/MainWindow.cpp:487-492]()

### Widget Creation and Addition Methods

MainWindow provides several methods for widget creation and management:

| Method | Purpose | Widget Type |
|--------|---------|-------------|
| `addWidget()` | Add widget to main collection | Any `IaitoDockWidget` |
| `addExtraWidget()` | Add transient extra widget | Memory widgets |
| `addPluginDockWidget()` | Add plugin-provided widget | Plugin widgets |
| `addNewMemoryWidget()` | Create new memory widget | Memory widgets |

Sources: [src/core/MainWindow.cpp:541-548](), [src/core/MainWindow.cpp:572-577]()

## Memory Widget Pattern

Memory widgets implement a specialized pattern for synchronized navigation and display of memory content across multiple views.

### Memory Widget Synchronization

```mermaid
graph TD
    IaitoSeekable["IaitoSeekable<br/>Synchronization Interface"]
    
    MemoryDockWidget["MemoryDockWidget<br/>Base Memory Widget"]
    
    HexdumpWidget["HexdumpWidget"]
    DisassemblyWidget["DisassemblyWidget"] 
    GraphWidget["GraphWidget"]
    DecompilerWidget["DecompilerWidget"]
    
    IaitoSeekable --> MemoryDockWidget
    MemoryDockWidget --> HexdumpWidget
    MemoryDockWidget --> DisassemblyWidget
    MemoryDockWidget --> GraphWidget
    MemoryDockWidget --> DecompilerWidget
    
    SyncAction["syncAction<br/>Toggle Synchronization"]
    
    MemoryDockWidget --> SyncAction
    
    SeekChanged["seekableSeekChanged<br/>Signal"]
    HexdumpWidget --> SeekChanged
    DisassemblyWidget --> SeekChanged
    GraphWidget --> SeekChanged
    DecompilerWidget --> SeekChanged
```

Memory widgets use the `IaitoSeekable` interface to coordinate address navigation. When one widget seeks to a new address, all synchronized widgets automatically update to show the same location.

Sources: [src/widgets/MemoryDockWidget.h](), [src/widgets/HexdumpWidget.cpp:162-170]()

### Memory Widget Lifecycle

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant Factory as Widget Factory
    participant Widget as Memory Widget
    participant Seekable as IaitoSeekable
    
    MW->>Factory: addNewMemoryWidget(type, address)
    Factory->>Widget: new Widget(MainWindow)
    Widget->>Seekable: create seekable interface
    Widget->>MW: setObjectName(uniqueName)
    MW->>Widget: addWidget()
    MW->>Widget: dockOnMainArea()
    Widget->>Widget: refresh(address)
    Widget->>MW: raiseMemoryWidget()
```

Sources: [src/core/MainWindow.cpp:1060-1062](), [src/widgets/HexdumpWidget.cpp:203-204]()

## Context Menu System

The widget system provides extensible context menu functionality through specialized menu classes that integrate with widget-specific actions.

### Context Menu Architecture

```mermaid
graph TD
    QMenu["QMenu<br/>(Qt Base)"]
    
    DisassemblyContextMenu["DisassemblyContextMenu<br/>Assembly Context Actions"]
    
    QMenu --> DisassemblyContextMenu
    
    MainWindow["MainWindow"] --> ContextExtensions["Context Menu Extensions"]
    
    ContextExtensions --> DisassemblyExt["disassemblyContextMenuExtensions"]
    ContextExtensions --> AddressableExt["addressableContextMenuExtensions"]
    
    DisassemblyContextMenu --> ActionGroups["Action Groups"]
    
    ActionGroups --> EditActions["Edit Actions<br/>actionEditInstruction<br/>actionEditBytes"]
    ActionGroups --> CopyActions["Copy Actions<br/>actionCopy<br/>actionCopyAddr"]
    ActionGroups --> AnalysisActions["Analysis Actions<br/>actionAnalyzeFunction<br/>actionXRefs"]
    ActionGroups --> DebugActions["Debug Actions<br/>actionAddBreakpoint<br/>actionSetPC"]
```

The context menu system supports plugin extensions through dedicated extension menus that plugins can populate with custom actions.

Sources: [src/menus/DisassemblyContextMenu.h:12](), [src/core/MainWindow.h:294-295]()

### Context Menu Integration

Context menus are tightly integrated with their host widgets to provide context-aware functionality:

```mermaid
graph LR
    DisassemblyWidget["DisassemblyWidget"] --> mCtxMenu["mCtxMenu<br/>DisassemblyContextMenu"]
    
    mCtxMenu --> MenuActions["Menu Actions"]
    
    MenuActions --> Copy["Copy Operations"]
    MenuActions --> Navigation["Navigation"]
    MenuActions --> Analysis["Analysis Functions"]
    
    mCtxMenu --> Signals["Context Signals"]
    
    Signals --> CopySignal["copy()"]
    Signals --> CopyBytesSignal["copyBytes()"]
    
    DisassemblyWidget --> SlotHandlers["Slot Handlers"]
    SlotHandlers --> CopyHandler["copy handler"]
    SlotHandlers --> CopyBytesHandler["copyBytes handler"]
```

Context menus emit signals that widgets handle to perform the requested operations, maintaining loose coupling between menu actions and widget functionality.

Sources: [src/widgets/DisassemblyWidget.cpp:176-178](), [src/menus/DisassemblyContextMenu.h:20-25]()

## Widget Layout and Persistence

The widget system includes comprehensive layout management that persists widget arrangements and restores them across application sessions.

### Layout Management System

```mermaid
graph TD
    MainWindow["MainWindow"] --> LayoutSystem["Layout Management"]
    
    LayoutSystem --> SaveLayout["saveSettings()<br/>Persist Current Layout"]
    LayoutSystem --> RestoreLayout["readSettings()<br/>Restore Saved Layout"]
    LayoutSystem --> DefaultLayout["restoreDocks()<br/>Default Arrangement"]
    
    SaveLayout --> LayoutStorage["QSettings Storage"]
    RestoreLayout --> LayoutStorage
    
    LayoutStorage --> Geometry["Widget Geometry"]
    LayoutStorage --> DockState["Dock State"]
    LayoutStorage --> TabState["Tab Arrangements"]
    
    DefaultLayout --> InitialArrangement["Initial Widget Arrangement"]
    
    InitialArrangement --> MainArea["Main Analysis Area"]
    InitialArrangement --> LeftPanel["Functions/Overview"]
    InitialArrangement --> RightPanel["Debug Widgets"]
    InitialArrangement --> BottomPanel["Console/Sections"]
```

The layout system automatically saves widget positions, sizes, and tab arrangements when the application closes and restores them on startup.

Sources: [src/core/MainWindow.cpp:885-896](), [src/core/MainWindow.cpp:932-993]()

### Widget Categorization for Layout

Widgets are categorized for layout purposes to enable appropriate grouping and default arrangements:

| Category | Widgets | Default Location |
|----------|---------|------------------|
| Analysis Widgets | `functionsDock`, `overviewDock`, `searchDock` | Left panel |
| Memory Widgets | `HexdumpWidget`, `DisassemblyWidget`, `GraphWidget` | Main tabbed area |
| Debug Widgets | `stackDock`, `registersDock`, `breakpointDock` | Right panel |
| Info Widgets | `sectionsDock`, `commentsDock`, `consoleDock` | Bottom panel |
| Plugin Widgets | Plugin-provided widgets | Main area |

Sources: [src/core/MainWindow.cpp:465-485](), [src/core/MainWindow.cpp:995-1000]()

---

# Page: Backend Integration

# Backend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/Iaito.cpp](src/core/Iaito.cpp)
- [src/core/Iaito.h](src/core/Iaito.h)
- [src/dialogs/EditStringDialog.cpp](src/dialogs/EditStringDialog.cpp)
- [src/dialogs/EditStringDialog.h](src/dialogs/EditStringDialog.h)
- [src/dialogs/EditStringDialog.ui](src/dialogs/EditStringDialog.ui)
- [src/lib_radare2.pri](src/lib_radare2.pri)

</details>



This document describes how iaito integrates with the radare2 reverse engineering framework, covering the core abstraction layer, command execution system, thread safety mechanisms, and library integration. This integration forms the foundation that allows iaito's Qt-based GUI to leverage radare2's powerful analysis capabilities.

For information about the overall application architecture, see [Architecture](#2). For details about specific UI components that consume backend data, see [User Interface Components](#3).

## Core Architecture Overview

The backend integration centers around the `IaitoCore` singleton class, which serves as the primary abstraction layer between iaito's Qt GUI and the radare2 C libraries. This design provides a clean, thread-safe interface while maintaining access to radare2's full functionality.

```mermaid
graph TD
    subgraph "Qt GUI Layer"
        MW["MainWindow"] 
        Widgets["UI Widgets<br/>(DisassemblyWidget, HexdumpWidget, etc.)"]
    end
    
    subgraph "Backend Integration Layer"
        IC["IaitoCore<br/>(Singleton)"]
        RCL["RCoreLocked<br/>(Thread-safe wrapper)"]
        ATM["AsyncTaskManager"]
        R2T["R2Task<br/>(Async operations)"]
    end
    
    subgraph "radare2 Backend"
        RCore["RCore*<br/>(radare2 core instance)"]
        R2Libs["radare2 Libraries<br/>(r_core, r_anal, r_bin, etc.)"]
    end
    
    MW --> IC
    Widgets --> IC
    IC --> RCL
    IC --> ATM
    ATM --> R2T
    RCL --> RCore
    RCore --> R2Libs
    R2T --> RCore
```

Sources: [src/core/Iaito.h:53-813](), [src/core/Iaito.cpp:41-295]()

The `IaitoCore` class implements several key design patterns:

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| Singleton | `Q_GLOBAL_STATIC(IaitoCore, uniqueInstance)` | Ensures single point of backend access |
| RAII | `RCoreLocked` wrapper class | Automatic mutex management |
| Command Pattern | `cmd()`, `cmdRaw()`, `cmdj()` methods | Encapsulates radare2 command execution |
| Observer | Qt signals/slots | Notifies UI of backend state changes |

## Command Execution System

The backend provides multiple interfaces for executing radare2 commands, each optimized for different use cases:

```mermaid
graph LR
    subgraph "Command Types"
        Sync["Synchronous Commands"]
        Async["Asynchronous Commands"]
        Raw["Raw Commands"]
        JSON["JSON Commands"]
    end
    
    subgraph "Sync Methods"
        cmd["cmd(str)<br/>General purpose"]
        cmdRaw["cmdRaw(str)<br/>No shell processing"]
        cmdj["cmdj(str)<br/>JSON output"]
        cmdAt["cmdRawAt(str, addr)<br/>Execute at address"]
    end
    
    subgraph "Async Methods"
        asyncCmd["asyncCmd(str, task)<br/>Non-blocking"]
        asyncCmdEsil["asyncCmdEsil(str, task)<br/>ESIL with error handling"]
        R2Task["R2Task<br/>Task wrapper"]
    end
    
    Sync --> cmd
    Sync --> cmdRaw
    Sync --> cmdj
    Sync --> cmdAt
    
    Async --> asyncCmd
    Async --> asyncCmdEsil
    Async --> R2Task
```

Sources: [src/core/Iaito.h:76-186](), [src/core/Iaito.cpp:441-631]()

### Synchronous Command Execution

The core synchronous methods handle immediate command execution:

- **`cmd()`** - General-purpose command execution with shell processing and seek tracking
- **`cmdRaw()`** - Direct command execution bypassing radare2's shell interpreter
- **`cmdj()`** - Command execution with automatic JSON parsing
- **`cmdRawAt()`** - Command execution at specific address without affecting current seek

### Asynchronous Command Execution

For operations that may take significant time, the backend provides asynchronous execution:

- **`asyncCmd()`** - Non-blocking command execution returning `R2Task`
- **`R2Task`** - Wrapper class managing command lifecycle and result retrieval
- **Task completion** - Qt signals notify when async operations complete

Sources: [src/core/Iaito.cpp:502-522](), [src/common/R2Task.h]()

## Thread Safety and Locking

The integration implements a comprehensive thread safety system to handle concurrent access to the radare2 core:

```mermaid
graph TD
    subgraph "Thread Safety Architecture"
        CM["QRecursiveMutex<br/>coreMutex"]
        CLD["coreLockDepth<br/>(Lock counter)"]
        CB["coreBed<br/>(Sleep state)"]
    end
    
    subgraph "Locking Mechanism"
        CORE_LOCK["CORE_LOCK()<br/>(Macro)"]
        RCL["RCoreLocked<br/>(RAII wrapper)"]
        Constructor["RCoreLocked::RCoreLocked()"]
        Destructor["RCoreLocked::~RCoreLocked()"]
    end
    
    subgraph "Access Pattern"
        Command["Command Method"]
        Lock["Acquire Lock"]
        Execute["Execute r2 command"]
        Unlock["Release Lock"]
    end
    
    CORE_LOCK --> RCL
    RCL --> Constructor
    Constructor --> CM
    Constructor --> CLD
    RCL --> Destructor
    Destructor --> CM
    
    Command --> Lock
    Lock --> Execute
    Execute --> Unlock
```

Sources: [src/core/Iaito.cpp:154-190](), [src/core/Iaito.h:815-827]()

The `CORE_LOCK()` macro creates a `RCoreLocked` instance that:

1. **Acquires mutex** - Ensures exclusive access to radare2 core
2. **Tracks depth** - Supports recursive locking for nested operations  
3. **Manages sleep state** - Handles radare2's internal threading requirements
4. **Automatic cleanup** - RAII pattern ensures mutex release

## Library Integration

The backend integrates with multiple radare2 libraries through a carefully managed linking system:

```mermaid
graph TB
    subgraph "Build Configuration"
        libr2["lib_radare2.pri<br/>(Build configuration)"]
        pkgconfig["pkg-config<br/>(Library detection)"]
        staticlink["Static linking<br/>(Direct library paths)"]
    end
    
    subgraph "Core Libraries"
        r_core["r_core<br/>(Core functionality)"]
        r_anal["r_anal<br/>(Analysis engine)"]
        r_bin["r_bin<br/>(Binary parsing)"]
        r_asm["r_asm<br/>(Assembly/disassembly)"]
        r_debug["r_debug<br/>(Debugging)"]
        r_io["r_io<br/>(I/O operations)"]
    end
    
    subgraph "Integration Points"
        init["r_core_new()<br/>(Core initialization)"]
        events["r_event_hook()<br/>(Event system)"]
        plugins["r_lib_opendir()<br/>(Plugin loading)"]
    end
    
    libr2 --> pkgconfig
    libr2 --> staticlink
    
    pkgconfig --> r_core
    staticlink --> r_core
    
    r_core --> r_anal
    r_core --> r_bin
    r_core --> r_asm
    r_core --> r_debug
    r_core --> r_io
    
    init --> r_core
    events --> r_core
    plugins --> r_core
```

Sources: [src/lib_radare2.pri:1-107](), [src/core/Iaito.cpp:212-268]()

### Library Linking Strategy

The build system supports multiple linking approaches:

| Platform | Method | Libraries |
|----------|---------|-----------|
| Windows | Static linking | Direct `-lr_*` flags |
| Linux/Unix | pkg-config | Dynamic detection via `r_core.pc` |
| macOS/BSD | Hybrid | pkg-config with fallback to static |

### Core Initialization

The backend initializes radare2 through several steps:

1. **Core creation** - `r_core_new()` or plugin-provided core
2. **Event hooks** - `r_event_hook()` for backend-to-GUI communication
3. **Configuration** - Initial settings and plugin loading
4. **Library loading** - `r_core_loadlibs()` for additional functionality

Sources: [src/core/Iaito.cpp:212-268]()

## Configuration System

The backend provides comprehensive configuration management bridging radare2's config system with Qt's settings:

```mermaid
graph LR
    subgraph "Configuration Interface"
        setConfig["setConfig(key, value)<br/>Multiple overloads"]
        getConfig["getConfig(key)<br/>String values"]
        getConfigi["getConfigi(key)<br/>Integer values"]
        getConfigb["getConfigb(key)<br/>Boolean values"]
    end
    
    subgraph "Type Handling"
        QString["QString values"]
        int["int values"]  
        bool["bool values"]
        QVariant["QVariant values"]
    end
    
    subgraph "Backend Storage"
        r_config["r_config<br/>(radare2 config)"]
        r_config_set["r_config_set()"]
        r_config_get["r_config_get()"]
    end
    
    setConfig --> QString
    setConfig --> int
    setConfig --> bool
    setConfig --> QVariant
    
    QString --> r_config_set
    int --> r_config_set
    bool --> r_config_set
    
    getConfig --> r_config_get
    getConfigi --> r_config_get
    getConfigb --> r_config_get
    
    r_config_set --> r_config
    r_config_get --> r_config
```

Sources: [src/core/Iaito.h:359-381](), [src/core/Iaito.cpp:1121-1246]()

The configuration system handles type conversions and provides overloaded methods for:

- **String values** - Direct mapping to radare2 config strings
- **Integer values** - Conversion via `r_config_set_i()`
- **Boolean values** - Conversion via `r_config_set_b()`
- **QVariant values** - Dynamic type detection and conversion

## Event System Integration

The backend implements bidirectional communication through radare2's event system:

```mermaid
graph TD
    subgraph "Event Flow"
        r2event["radare2 Events<br/>(R_EVENT_*)"]
        callback["iaitoREventCallback()<br/>(Event handler)"]
        handleREvent["IaitoCore::handleREvent()"]
        qtSignals["Qt Signals<br/>(seekChanged, etc.)"]
    end
    
    subgraph "Signal Types"
        seekChanged["seekChanged(RVA)"]
        functionsChanged["functionsChanged()"]
        flagsChanged["flagsChanged()"]
        refreshAll["refreshAll()"]
    end
    
    r2event --> callback
    callback --> handleREvent
    handleREvent --> qtSignals
    
    qtSignals --> seekChanged
    qtSignals --> functionsChanged
    qtSignals --> flagsChanged
    qtSignals --> refreshAll
```

Sources: [src/core/Iaito.cpp:192-196](), [src/core/Iaito.h:715-780]()

This event integration ensures that:

- **Backend changes** propagate to GUI components automatically
- **Seek operations** update all memory views synchronously  
- **Analysis changes** refresh relevant widgets
- **Custom events** can be added for specialized functionality

The backend integration forms the critical foundation enabling iaito's rich GUI to leverage radare2's comprehensive reverse engineering capabilities while maintaining responsiveness and thread safety.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)

</details>



This document provides an overview of iaito's user interface architecture and the main UI components that comprise the graphical reverse engineering environment. It covers the widget system, memory visualization components, analysis views, dialogs, and user interaction mechanisms.

For information about the application core and backend integration, see [Application Core](#2.1). For details about the build system and development setup, see [Build System and Development](#4).

## Overall UI Architecture

The iaito UI is built around a central `MainWindow` that coordinates multiple specialized dock widgets. The architecture follows Qt's dock widget pattern, allowing users to customize layouts by moving, tabbing, and resizing panels.

### Main Window Architecture

```mermaid
graph TB
    subgraph "MainWindow"
        MW[MainWindow<br/>"Central coordinator"]
        TB[mainToolBar<br/>"Main toolbar"]
        VN[VisualNavbar<br/>"Visual navigation"]
        OB[Omnibar<br/>"Command/navigation bar"]
        SB[StatusBar<br/>"Status display"]
    end
    
    subgraph "Memory Widgets"
        HW[HexdumpWidget<br/>"Raw memory view"]
        DW[DisassemblyWidget<br/>"Assembly view"]
        GW[GraphWidget<br/>"Control flow graphs"]
        DeW[DecompilerWidget<br/>"Decompiled code"]
    end
    
    subgraph "Analysis Widgets"
        FW[FunctionsWidget<br/>"Function list"]
        SW[SectionsWidget<br/>"Binary sections"]
        StW[StringsWidget<br/>"String data"]
        IW[ImportsWidget<br/>"Import table"]
        EW[ExportsWidget<br/>"Export table"]
    end
    
    subgraph "Utility Widgets"
        CW[ConsoleWidget<br/>"R2 console"]
        DashW[Dashboard<br/>"Overview panel"]
        SearchW[SearchWidget<br/>"Search interface"]
    end
    
    MW --> TB
    MW --> VN
    MW --> OB
    MW --> SB
    MW --> HW
    MW --> DW
    MW --> GW
    MW --> DeW
    MW --> FW
    MW --> SW
    MW --> StW
    MW --> IW
    MW --> EW
    MW --> CW
    MW --> DashW
    MW --> SearchW
```

Sources: [src/core/MainWindow.cpp:138-310](), [src/core/MainWindow.h:66-355]()

### Widget Registration and Management

The main window manages widgets through a registration system and constructor mapping:

```mermaid
graph LR
    subgraph "Widget Management"
        WTM[widgetTypeToConstructorMap<br/>"Type to constructor mapping"]
        DW_LIST[dockWidgets<br/>"QList&lt;IaitoDockWidget*&gt;"]
        PD[pluginDocks<br/>"Plugin widget list"]
    end
    
    subgraph "Widget Creation"
        GNI[getNewInstance&lt;T&gt;<br/>"Template constructor"]
        AW[addWidget<br/>"Registration method"]
        ANMW[addNewMemoryWidget<br/>"Memory widget factory"]
    end
    
    WTM --> GNI
    GNI --> AW
    AW --> DW_LIST
    ANMW --> DW_LIST
    PD --> DW_LIST
```

Sources: [src/core/MainWindow.cpp:121-125](), [src/core/MainWindow.cpp:174-180](), [src/core/MainWindow.cpp:1060-1061]()

## Widget Hierarchy and Organization

The UI components follow a structured inheritance hierarchy that provides consistent behavior and specialized functionality.

### Base Widget Classes

```mermaid
graph TB
    QDW[QDockWidget<br/>"Qt base class"]
    IDW[IaitoDockWidget<br/>"Base iaito widget"]
    MDW[MemoryDockWidget<br/>"Memory-aware base"]
    LDW[ListDockWidget<br/>"List display base"]
    ADW[AddressableDockWidget<br/>"Address navigation"]
    
    QDW --> IDW
    IDW --> MDW
    IDW --> LDW
    IDW --> ADW
    
    subgraph "Memory Widgets"
        MDW --> HW2[HexdumpWidget]
        MDW --> DW2[DisassemblyWidget]
        MDW --> GW2[GraphWidget]
        MDW --> DeW2[DecompilerWidget]
    end
    
    subgraph "List Widgets"
        LDW --> FW2[FunctionsWidget]
        LDW --> SW2[SectionsWidget]
        LDW --> StW2[StringsWidget]
        LDW --> IW2[ImportsWidget]
    end
    
    subgraph "Other Widgets"
        IDW --> CW2[ConsoleWidget]
        IDW --> DashW2[Dashboard]
        ADW --> SearchW2[SearchWidget]
    end
```

Sources: [src/core/MainWindow.cpp:396-493](), [src/core/MainWindow.h:253-292]()

### Memory Widget Types

Memory widgets provide synchronized views of binary content with different representations:

```mermaid
graph TB
    MWT[MemoryWidgetType<br/>"Enumeration"]
    
    subgraph "Widget Types"
        MWT --> DISASM["Disassembly<br/>'Assembly instructions'"]
        MWT --> HEXDUMP["Hexdump<br/>'Raw memory view'"]
        MWT --> GRAPH["Graph<br/>'Control flow visualization'"]
        MWT --> DECOMP["Decompiler<br/>'High-level code'"]
    end
    
    subgraph "Implementation Classes"
        DISASM --> DW3[DisassemblyWidget<br/>"DisassemblyTextEdit"]
        HEXDUMP --> HW3[HexdumpWidget<br/>"HexWidget"]
        GRAPH --> GW3[GraphWidget<br/>"DisassemblerGraphView"]
        DECOMP --> DeW3[DecompilerWidget<br/>"Decompiler output"]
    end
```

Sources: [src/core/MainWindow.cpp:1008-1014](), [src/core/MainWindow.cpp:1050-1062]()

## Memory Visualization Components

The memory visualization widgets provide different perspectives on the same binary data, synchronized through the `IaitoSeekable` interface.

### HexdumpWidget Structure

The `HexdumpWidget` provides raw memory visualization with multiple analysis tabs:

```mermaid
graph TB
    subgraph "HexdumpWidget"
        HTV[hexTextView<br/>"HexWidget - main hex display"]
        HST[hexSideTab_2<br/>"QTabWidget - analysis panels"]
    end
    
    subgraph "Side Panel Tabs"
        HST --> TAB0["Parsing<br/>'Disassembly interpretation'"]
        HST --> TAB1["Hash<br/>'Cryptographic hashes'"]
        HST --> TAB2["Values<br/>'Data type interpretation'"]
        HST --> TAB3["Format<br/>'Struct interpretation'"]
        HST --> TAB4["Art<br/>'Visual histograms'"]
    end
    
    subgraph "Parsing Controls"
        TAB0 --> PTC[parseTypeComboBox<br/>"Output format"]
        TAB0 --> PAC[parseArchComboBox<br/>"Architecture"]
        TAB0 --> PBC[parseBitsComboBox<br/>"Bit width"]
        TAB0 --> PEC[parseEndianComboBox<br/>"Endianness"]
    end
```

Sources: [src/widgets/HexdumpWidget.ui:35-48](), [src/widgets/HexdumpWidget.ui:68-280](), [src/widgets/HexdumpWidget.cpp:30-226]()

### DisassemblyWidget Architecture

The `DisassemblyWidget` provides assembly instruction view with context menu integration:

```mermaid
graph TB
    subgraph "DisassemblyWidget"
        DSA[mDisasScrollArea<br/>"DisassemblyScrollArea"]
        DTE[mDisasTextEdit<br/>"DisassemblyTextEdit"] 
        DLP[leftPanel<br/>"DisassemblyLeftPanel"]
        DCM[mCtxMenu<br/>"DisassemblyContextMenu"]
    end
    
    subgraph "Text Display"
        DTE --> TB[TextBlocks<br/>"DisassemblyLine data"]
        TB --> TBUD[DisassemblyTextBlockUserData<br/>"Line metadata"]
    end
    
    subgraph "Visual Elements"
        DLP --> ARROWS["Jump arrows<br/>'Control flow visualization'"]
        DLP --> BP["Breakpoint indicators<br/>'Debug markers'"]
    end
    
    subgraph "Context Menu"
        DCM --> EDIT_MENU["Edit submenu<br/>'Instruction modification'"]
        DCM --> SET_MENU["Set As submenu<br/>'Data type conversion'"]
        DCM --> DEBUG_MENU["Debug submenu<br/>'Breakpoints & execution'"]
    end
```

Sources: [src/widgets/DisassemblyWidget.cpp:43-226](), [src/widgets/DisassemblyWidget.h:20-106]()

## Analysis and Information Views

Analysis widgets provide structured views of binary metadata and analysis results.

### Information Widget Categories

```mermaid
graph TB
    subgraph "Binary Structure"
        SECT[SectionsWidget<br/>"Binary sections"]
        SEGM[SegmentsWidget<br/>"Memory segments"] 
        HEAD[HeadersWidget<br/>"File headers"]
    end
    
    subgraph "Symbol Information"
        FUNC[FunctionsWidget<br/>"Function list"]
        SYMS[SymbolsWidget<br/>"Symbol table"]
        IMPS[ImportsWidget<br/>"Import table"]
        EXPS[ExportsWidget<br/>"Export table"]
    end
    
    subgraph "Data Analysis"
        STRS[StringsWidget<br/>"String data"]
        RELS[RelocsWidget<br/>"Relocations"]
        CLSS[ClassesWidget<br/>"Class definitions"]
        TYPS[TypesWidget<br/>"Type information"]
    end
    
    subgraph "Debug Information"
        STACK[StackWidget<br/>"Stack frames"]
        REGS[RegistersWidget<br/>"CPU registers"]
        BREAK[BreakpointWidget<br/>"Breakpoint management"]
        THREADS[ThreadsWidget<br/>"Thread list"]
    end
```

Sources: [src/core/MainWindow.cpp:411-448](), [src/core/MainWindow.h:257-292]()

### Console and Command Interface

The `ConsoleWidget` provides direct access to radare2 commands:

```mermaid
graph LR
    subgraph "ConsoleWidget"
        INPUT[Command Input<br/>"QLineEdit"]
        OUTPUT[Command Output<br/>"QTextEdit"]
        HISTORY[Command History<br/>"Navigation"]
    end
    
    subgraph "Core Integration"
        IC[IaitoCore<br/>"Command execution"]
        R2[radare2<br/>"Backend engine"]
    end
    
    INPUT --> IC
    IC --> R2
    R2 --> OUTPUT
    OUTPUT --> HISTORY
```

Sources: [src/core/MainWindow.cpp:399](), [src/core/MainWindow.cpp:221-222]()

## Dialog Components and User Workflows

Dialog components handle file management, configuration, and specialized analysis tasks.

### Primary Dialog Types

```mermaid
graph TB
    subgraph "File Management"
        NFD[NewFileDialog<br/>"File opening workflow"]
        IOD[InitialOptionsDialog<br/>"Analysis configuration"]
        SPD[SaveProjectDialog<br/>"Project persistence"]
    end
    
    subgraph "Analysis Dialogs"
        XRD[XrefsDialog<br/>"Cross-reference display"]
        EFD[EditFunctionDialog<br/>"Function modification"]
        CFD[CommentsDialog<br/>"Comment management"]
    end
    
    subgraph "Configuration"
        PREF[PreferencesDialog<br/>"Global settings"]
        LM[LayoutManager<br/>"UI layout management"]
        PMGR[PackageManagerDialog<br/>"Plugin management"]
    end
    
    subgraph "Utility Dialogs"
        ABOUT[AboutDialog<br/>"Application info"]
        WELCOME[WelcomeDialog<br/>"First-run setup"]
        FORTUNE[FortuneDialog<br/>"Tips and tricks"]
    end
```

Sources: [src/core/MainWindow.cpp:15-27](), [src/dialogs/NewFileDialog.h](), [src/dialogs/InitialOptionsDialog.h]()

### Dialog Integration Flow

```mermaid
graph TB
    START[Application Start]
    
    START --> NEWFILE{New File?}
    NEWFILE -->|Yes| NFD2[NewFileDialog]
    NEWFILE -->|No| EXISTING[Existing Project]
    
    NFD2 --> IOD2[InitialOptionsDialog]
    IOD2 --> ANALYSIS[Analysis Setup]
    ANALYSIS --> MAIN[MainWindow Display]
    
    EXISTING --> MAIN
    
    subgraph "Runtime Dialogs"
        MAIN --> CTX_MENU[Context Menus]
        MAIN --> PREFS[Preferences]
        MAIN --> XREFS[Cross References]
    end
```

Sources: [src/core/MainWindow.cpp:649-676](), [src/core/MainWindow.cpp:585-621]()

## Context Menus and User Interaction

Context menus provide rich interaction capabilities for different UI components.

### DisassemblyContextMenu Structure

The disassembly context menu provides extensive functionality for code analysis and modification:

```mermaid
graph TB
    subgraph "DisassemblyContextMenu"
        COPY_SECTION["Copy Operations<br/>'actionCopy, actionCopyAddr'"]
        EDIT_SECTION["Edit Operations<br/>'Edit instructions, bytes'"]
        ANALYSIS_SECTION["Analysis Operations<br/>'Comments, functions, flags'"]
        DATA_SECTION["Data Operations<br/>'Set as code/data/string'"]
        DEBUG_SECTION["Debug Operations<br/>'Breakpoints, PC control'"]
    end
    
    subgraph "Dynamic Content"
        SHOW_IN[showInSubmenu<br/>"Show in other widgets"]
        STRUCT_MENU[structureOffsetMenu<br/>"Structure interpretation"]
        RELATIVE_MENU[relativeToMenu<br/>"Relative addressing"]
        PLUGIN_MENU[pluginMenu<br/>"Plugin extensions"]
    end
    
    subgraph "Context Awareness"
        OFFSET[Current Offset<br/>"RVA context"]
        HIGHLIGHT[curHighlightedWord<br/>"Selected text"]
        CANOPY[canCopy<br/>"Selection state"]
    end
    
    COPY_SECTION --> OFFSET
    EDIT_SECTION --> OFFSET
    ANALYSIS_SECTION --> HIGHLIGHT
    DATA_SECTION --> OFFSET
    DEBUG_SECTION --> OFFSET
```

Sources: [src/menus/DisassemblyContextMenu.cpp:23-228](), [src/menus/DisassemblyContextMenu.h:100-298]()

### Context Menu Action Categories

```mermaid
graph TB
    subgraph "Editing Actions"
        EDIT_INST[actionEditInstruction<br/>"Modify assembly"]
        EDIT_BYTES[actionEditBytes<br/>"Modify raw bytes"]
        NOP_INST[actionNopInstruction<br/>"Convert to NOP"]
        JMP_REV[actionJmpReverse<br/>"Reverse jump condition"]
    end
    
    subgraph "Analysis Actions"
        ADD_COMMENT[actionAddComment<br/>"Add/edit comments"]
        RENAME[actionRename<br/>"Rename symbols"]
        ANALYZE_FUNC[actionAnalyzeFunction<br/>"Define function"]
        XREFS[actionXRefs<br/>"Show cross-references"]
    end
    
    subgraph "Data Type Actions"
        SET_CODE[actionSetToCode<br/>"Interpret as code"]
        SET_STRING[actionSetAsString<br/>"Interpret as string"]
        SET_DATA[actionSetToData<br/>"Interpret as data"]
        LINK_TYPE[actionLinkType<br/>"Link to type"]
    end
```

Sources: [src/menus/DisassemblyContextMenu.cpp:386-431](), [src/menus/DisassemblyContextMenu.h:131-213]()

---

# Page: Memory Visualization

# Memory Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/widgets/DisassemblerGraphView.cpp](src/widgets/DisassemblerGraphView.cpp)
- [src/widgets/DisassemblerGraphView.h](src/widgets/DisassemblerGraphView.h)
- [src/widgets/DisassemblyWidget.cpp](src/widgets/DisassemblyWidget.cpp)
- [src/widgets/DisassemblyWidget.h](src/widgets/DisassemblyWidget.h)
- [src/widgets/GraphView.cpp](src/widgets/GraphView.cpp)
- [src/widgets/GraphView.h](src/widgets/GraphView.h)
- [src/widgets/GraphWidget.cpp](src/widgets/GraphWidget.cpp)
- [src/widgets/GraphWidget.h](src/widgets/GraphWidget.h)
- [src/widgets/HexdumpWidget.cpp](src/widgets/HexdumpWidget.cpp)
- [src/widgets/HexdumpWidget.h](src/widgets/HexdumpWidget.h)
- [src/widgets/HexdumpWidget.ui](src/widgets/HexdumpWidget.ui)
- [src/widgets/OverviewView.cpp](src/widgets/OverviewView.cpp)
- [src/widgets/OverviewView.h](src/widgets/OverviewView.h)
- [src/widgets/OverviewWidget.cpp](src/widgets/OverviewWidget.cpp)
- [src/widgets/OverviewWidget.h](src/widgets/OverviewWidget.h)

</details>



This document covers the core memory viewing widgets in iaito that provide different visualizations of binary memory content. These widgets form the primary interface for examining and analyzing executable code and data.

For information about specialized analysis tools and debugging widgets, see [Specialized Tools](#3.3). For configuration of memory visualization settings, see [Configuration System](#3.5).

## Overview

Memory visualization in iaito consists of three primary widget types that work together to provide comprehensive analysis capabilities:

- **Raw Memory View** - Hexadecimal representation with parsing capabilities
- **Disassembly View** - Assembly instruction listing with navigation
- **Graph View** - Control flow graph visualization of functions

All memory visualization widgets inherit from `MemoryDockWidget` and integrate with the central seeking system through `IaitoSeekable` to maintain synchronized views across the application.

## Widget Architecture

```mermaid
graph TD
    MemoryDockWidget["MemoryDockWidget<br/>Base Memory Widget"]
    
    HexdumpWidget["HexdumpWidget<br/>Raw Memory View"]
    DisassemblyWidget["DisassemblyWidget<br/>Assembly View"] 
    GraphWidget["GraphWidget<br/>Graph Container"]
    
    HexWidget["HexWidget<br/>Hex Display Component"]
    DisassemblyTextEdit["DisassemblyTextEdit<br/>Text Display Component"]
    DisassemblerGraphView["DisassemblerGraphView<br/>Graph Visualization"]
    
    MemoryDockWidget --> HexdumpWidget
    MemoryDockWidget --> DisassemblyWidget
    MemoryDockWidget --> GraphWidget
    
    HexdumpWidget --> HexWidget
    DisassemblyWidget --> DisassemblyTextEdit
    GraphWidget --> DisassemblerGraphView
    
    IaitoGraphView["IaitoGraphView<br/>Graph Base Class"]
    GraphView["GraphView<br/>Abstract Graph Widget"]
    OverviewView["OverviewView<br/>Graph Overview"]
    
    GraphView --> IaitoGraphView
    GraphView --> OverviewView
    IaitoGraphView --> DisassemblerGraphView
```

Sources: [src/widgets/HexdumpWidget.h:31](), [src/widgets/DisassemblyWidget.h:20](), [src/widgets/GraphWidget.h:10](), [src/widgets/DisassemblerGraphView.h:19]()

## Raw Memory View - HexdumpWidget

The `HexdumpWidget` provides the primary interface for viewing and editing raw memory content in hexadecimal format. It consists of a main hex display area and configurable side panels for analysis.

### Core Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `HexWidget` | Hex display and editing | [src/widgets/HexdumpWidget.cpp:35]() |
| Side Panels | Analysis and parsing | [src/widgets/HexdumpWidget.ui:49]() |
| Value Editors | Memory editing interface | [src/widgets/HexdumpWidget.cpp:96-131]() |

### Side Panel Functionality

```mermaid
graph LR
    HexdumpWidget["HexdumpWidget"]
    
    subgraph "Side Panel Tabs"
        ParsingTab["Parsing Tab<br/>parseTypeComboBox<br/>parseArchComboBox"]
        HashTab["Hash Tab<br/>bytesMD5<br/>bytesSHA256"]
        ValuesTab["Values Tab<br/>v_int8, v_uint16<br/>valueEndian"]
        FormatTab["Format Tab<br/>formatStructComboBox<br/>formatInlineEdit"]
        ArtTab["Art Tab<br/>histogram<br/>comboBox"]
    end
    
    HexdumpWidget --> ParsingTab
    HexdumpWidget --> HashTab
    HexdumpWidget --> ValuesTab
    HexdumpWidget --> FormatTab
    HexdumpWidget --> ArtTab
```

Sources: [src/widgets/HexdumpWidget.cpp:321-333](), [src/widgets/HexdumpWidget.cpp:416-578]()

The parsing functionality supports multiple output formats controlled by `parseTypeComboBox` including disassembly (`pda`), strings (`pcs`), and various C format outputs. Architecture and endianness can be configured independently from the global settings using `parseArchComboBox` and `parseEndianComboBox`.

### Memory Editing

Value editing is supported through dedicated input fields for different data types. The `writeValueEdit()` method handles conversion between the UI representation and raw memory bytes:

- Supports signed and unsigned integers from 8 to 64 bits
- Handles endianness conversion based on `valueEndian` setting
- Validates input and writes back to memory via `Core()->editBytes()`

Sources: [src/widgets/HexdumpWidget.cpp:238-278]()

## Disassembly View - DisassemblyWidget

The `DisassemblyWidget` provides a linear view of disassembled instructions with syntax highlighting and navigation features.

### Architecture

```mermaid
graph TD
    DisassemblyWidget["DisassemblyWidget"]
    
    subgraph "Core Components"
        DisassemblyTextEdit["DisassemblyTextEdit<br/>Instruction Display"]
        DisassemblyScrollArea["DisassemblyScrollArea<br/>Custom Scrolling"]
        DisassemblyLeftPanel["DisassemblyLeftPanel<br/>Jump Arrows"]
    end
    
    subgraph "Support Systems"
        DisassemblyContextMenu["DisassemblyContextMenu<br/>Right-click Actions"]
        RefreshDeferrer["RefreshDeferrer<br/>Performance Optimization"]
        DisassemblyLine["DisassemblyLine<br/>Data Structure"]
    end
    
    DisassemblyWidget --> DisassemblyTextEdit
    DisassemblyWidget --> DisassemblyScrollArea
    DisassemblyWidget --> DisassemblyLeftPanel
    DisassemblyWidget --> DisassemblyContextMenu
    DisassemblyWidget --> RefreshDeferrer
    
    DisassemblyTextEdit --> DisassemblyLine
```

Sources: [src/widgets/DisassemblyWidget.cpp:43-48](), [src/widgets/DisassemblyWidget.h:66-69]()

### Instruction Management

The widget maintains a list of `DisassemblyLine` objects representing the currently visible instructions. Each line contains offset, text content, and metadata stored as `DisassemblyTextBlockUserData`:

```mermaid
graph LR
    subgraph "Data Flow"
        Core["Core()->disassembleLines()"]
        Lines["QList&lt;DisassemblyLine&gt; lines"]
        TextBlocks["QTextBlock with UserData"]
        Display["Visual Display"]
    end
    
    Core --> Lines
    Lines --> TextBlocks
    TextBlocks --> Display
```

Sources: [src/widgets/DisassemblyWidget.cpp:299-302](), [src/widgets/DisassemblyWidget.cpp:25-31]()

### Navigation and Highlighting

The widget supports both keyboard and mouse navigation with automatic highlighting of the current instruction and program counter location. The `highlightCurrentLine()` and `highlightPCLine()` methods manage visual feedback:

- Current line highlighting uses `ConfigColor("lineHighlight")`
- Program counter highlighting uses `ConfigColor("highlightPC")`
- Word-level highlighting matches tokens under the cursor

Sources: [src/widgets/DisassemblyWidget.cpp:388-439](), [src/widgets/DisassemblyWidget.cpp:441-476]()

## Graph View - DisassemblerGraphView

The `DisassemblerGraphView` provides a control flow graph visualization of functions, displaying basic blocks as nodes connected by edges representing jumps and calls.

### Block Structure

```mermaid
graph TD
    subgraph "DisassemblyBlock Structure"
        BlockEntry["entry: RVA<br/>Block Start Address"]
        HeaderText["header_text: Text<br/>Optional Block Header"]
        Instructions["instrs: vector&lt;Instr&gt;<br/>Block Instructions"]
        Paths["true_path, false_path<br/>Branch Targets"]
    end
    
    subgraph "Instr Structure"
        InstrAddr["addr: ut64<br/>Instruction Address"]
        InstrSize["size: ut64<br/>Instruction Size"]
        InstrText["text: Text<br/>Formatted Display"]
        InstrPlain["plainText: QString<br/>Search/Token Text"]
    end
    
    Instructions --> InstrAddr
    Instructions --> InstrSize
    Instructions --> InstrText
    Instructions --> InstrPlain
```

Sources: [src/widgets/DisassemblerGraphView.h:80-89](), [src/widgets/DisassemblerGraphView.h:57-68]()

### Graph Generation

The graph is constructed by parsing radare2's `agJ` command output, which provides JSON representation of function basic blocks:

1. **Block Processing** - Each JSON block becomes a `DisassemblyBlock`
2. **Instruction Parsing** - Instructions within blocks are processed for display
3. **Edge Creation** - Jump and call relationships become graph edges
4. **Layout Computation** - `GraphLayout` system positions blocks

Sources: [src/widgets/DisassemblerGraphView.cpp:190-334]()

### Interactive Features

The graph supports various interactive operations:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Block Selection | `blockClicked()` | Navigation and context menus |
| Token Highlighting | `getToken()` | Word-level selection |
| Keyboard Navigation | `takeTrue()`, `takeFalse()` | Branch following |
| Tooltip Display | `blockHelpEvent()` | Instruction details |

Sources: [src/widgets/DisassemblerGraphView.cpp:847-867](), [src/widgets/DisassemblerGraphView.cpp:810-840]()

## Graph Overview System

The overview system provides a miniature view of the entire graph for navigation in large functions.

```mermaid
graph LR
    GraphWidget["GraphWidget<br/>Main Graph Container"]
    OverviewWidget["OverviewWidget<br/>Overview Container"]
    
    DisassemblerGraphView["DisassemblerGraphView<br/>Main Graph Display"]
    OverviewView["OverviewView<br/>Miniature Graph"]
    
    RangeRect["Range Rectangle<br/>Viewport Indicator"]
    
    GraphWidget --> DisassemblerGraphView
    OverviewWidget --> OverviewView
    OverviewView --> RangeRect
    
    DisassemblerGraphView -.->|"Graph Data"| OverviewView
    OverviewView -.->|"Navigation"| DisassemblerGraphView
```

Sources: [src/widgets/GraphWidget.cpp:24](), [src/widgets/OverviewWidget.cpp:12]()

The overview maintains synchronization with the main graph through signal connections and shared data structures. User interactions in the overview (clicking, dragging) translate to viewport changes in the main graph view.

## Memory Widget Integration

All memory visualization widgets integrate with the core application through several key systems:

### Seekable Integration

```mermaid
graph LR
    IaitoSeekable["IaitoSeekable<br/>seekable"]
    
    HexdumpWidget["HexdumpWidget"]
    DisassemblyWidget["DisassemblyWidget"] 
    GraphWidget["GraphWidget"]
    
    IaitoSeekable --> HexdumpWidget
    IaitoSeekable --> DisassemblyWidget
    IaitoSeekable --> GraphWidget
    
    IaitoSeekable -.->|"seekableSeekChanged"| HexdumpWidget
    IaitoSeekable -.->|"seekableSeekChanged"| DisassemblyWidget
    IaitoSeekable -.->|"seekableSeekChanged"| GraphWidget
```

Sources: [src/widgets/HexdumpWidget.cpp:162](), [src/widgets/DisassemblyWidget.cpp:182](), [src/widgets/GraphWidget.cpp:58]()

### Core Event Handling

Each widget connects to relevant `IaitoCore` signals for automatic updates:

- `refreshAll` - Complete widget refresh
- `instructionChanged` - Update when instructions are modified
- `functionsChanged` - Refresh when function analysis changes
- `breakpointsChanged` - Update breakpoint indicators

These connections ensure widgets remain synchronized with the underlying analysis state without manual refresh operations.

Sources: [src/widgets/HexdumpWidget.cpp:156-161](), [src/widgets/DisassemblyWidget.cpp:158-167]()

---

# Page: Analysis Views

# Analysis Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/widgets/CommentsWidget.cpp](src/widgets/CommentsWidget.cpp)
- [src/widgets/CommentsWidget.h](src/widgets/CommentsWidget.h)
- [src/widgets/ExportsWidget.cpp](src/widgets/ExportsWidget.cpp)
- [src/widgets/FlagsWidget.cpp](src/widgets/FlagsWidget.cpp)
- [src/widgets/FunctionsWidget.cpp](src/widgets/FunctionsWidget.cpp)
- [src/widgets/FunctionsWidget.h](src/widgets/FunctionsWidget.h)
- [src/widgets/ImportsWidget.cpp](src/widgets/ImportsWidget.cpp)
- [src/widgets/ListDockWidget.cpp](src/widgets/ListDockWidget.cpp)
- [src/widgets/RelocsWidget.cpp](src/widgets/RelocsWidget.cpp)
- [src/widgets/SectionsWidget.cpp](src/widgets/SectionsWidget.cpp)
- [src/widgets/SectionsWidget.h](src/widgets/SectionsWidget.h)
- [src/widgets/StringsWidget.cpp](src/widgets/StringsWidget.cpp)
- [src/widgets/SymbolsWidget.cpp](src/widgets/SymbolsWidget.cpp)
- [src/widgets/VTablesWidget.cpp](src/widgets/VTablesWidget.cpp)

</details>



This section documents the analysis-focused widgets in iaito that present structured data extracted from binary analysis. These widgets display tabular information about functions, sections, strings, imports, exports, and other analytical results in filterable, sortable views.

For memory visualization and raw data viewing, see [Memory Visualization](#3.1). For interactive tools and specialized interfaces, see [Specialized Tools](#3.3).

## Architecture Overview

Analysis views in iaito follow a consistent Model-View-Proxy architecture pattern. Each analysis widget consists of a data model that interfaces with the radare2 backend, a proxy model for filtering and sorting, and a view widget that presents the data to users.

### Widget Hierarchy

```mermaid
graph TD
    IaitoDockWidget["IaitoDockWidget"] --> ListDockWidget["ListDockWidget"]
    IaitoDockWidget --> DirectAnalysisWidgets["Direct Analysis Widgets"]
    
    ListDockWidget --> FunctionsWidget["FunctionsWidget"]
    ListDockWidget --> SectionsWidget["SectionsWidget"] 
    ListDockWidget --> ImportsWidget["ImportsWidget"]
    ListDockWidget --> ExportsWidget["ExportsWidget"]
    ListDockWidget --> RelocsWidget["RelocsWidget"]
    ListDockWidget --> SymbolsWidget["SymbolsWidget"]
    
    DirectAnalysisWidgets --> StringsWidget["StringsWidget"]
    DirectAnalysisWidgets --> FlagsWidget["FlagsWidget"]
    DirectAnalysisWidgets --> CommentsWidget["CommentsWidget"]
    DirectAnalysisWidgets --> VTablesWidget["VTablesWidget"]
```

Sources: [src/widgets/ListDockWidget.cpp:12-85](), [src/widgets/FunctionsWidget.h:100-132](), [src/widgets/SectionsWidget.h:76-117]()

### Model-View-Proxy Pattern

```mermaid
graph LR
    subgraph "Data Models"
        FunctionModel["FunctionModel"]
        SectionsModel["SectionsModel"] 
        StringsModel["StringsModel"]
        ImportsModel["ImportsModel"]
        ExportsModel["ExportsModel"]
    end
    
    subgraph "Proxy Models"
        FunctionSortFilterProxyModel["FunctionSortFilterProxyModel"]
        SectionsProxyModel["SectionsProxyModel"]
        StringsProxyModel["StringsProxyModel"] 
        ImportsProxyModel["ImportsProxyModel"]
        ExportsProxyModel["ExportsProxyModel"]
    end
    
    subgraph "View Widgets"
        FunctionsWidget
        SectionsWidget
        StringsWidget
        ImportsWidget
        ExportsWidget
    end
    
    FunctionModel --> FunctionSortFilterProxyModel
    SectionsModel --> SectionsProxyModel
    StringsModel --> StringsProxyModel
    ImportsModel --> ImportsProxyModel
    ExportsModel --> ExportsProxyModel
    
    FunctionSortFilterProxyModel --> FunctionsWidget
    SectionsProxyModel --> SectionsWidget
    StringsProxyModel --> StringsWidget
    ImportsProxyModel --> ImportsWidget
    ExportsProxyModel --> ExportsWidget
```

Sources: [src/widgets/FunctionsWidget.cpp:378-460](), [src/widgets/SectionsWidget.cpp:129-163](), [src/widgets/StringsWidget.cpp:100-145]()

## Core Analysis Widgets

### FunctionsWidget

The `FunctionsWidget` displays function analysis results including function names, sizes, arguments, and control flow information. It supports both horizontal table view and vertical nested view modes.

**Key Features:**
- Function metadata display (size, arguments, basic blocks, etc.)
- Import/main function highlighting with color coding
- Interactive tooltips with disassembly preview and function highlights
- Rename and undefine function operations
- Nested view showing function details as subnodes

**Model Structure:**
- `FunctionModel` manages function data with columns for name, size, offset, arguments, locals, basic blocks, call type, edges, stack frame, and comments
- Supports nested display mode for detailed function information
- Tracks current function based on seek position

Sources: [src/widgets/FunctionsWidget.cpp:29-376](), [src/widgets/FunctionsWidget.cpp:462-656](), [src/widgets/FunctionsWidget.h:14-86]()

### SectionsWidget

The `SectionsWidget` provides section analysis with both tabular data and graphical memory layout visualization. It includes interactive memory maps showing raw and virtual address spaces.

**Key Features:**
- Section information (name, size, address, permissions, entropy)
- Dual memory visualization docks (raw and virtual address spaces)
- Interactive memory map with section highlighting
- Click-to-seek functionality in memory visualizations
- Color-coded sections for visual identification

**Visualization Components:**
- `AbstractAddrDock` base class for memory visualization
- `RawAddrDock` and `VirtualAddrDock` for different address space views
- `AddrDockScene` handles interactive graphics and mouse events

Sources: [src/widgets/SectionsWidget.cpp:16-529](), [src/widgets/SectionsWidget.h:29-211]()

### StringsWidget

The `StringsWidget` displays strings extracted from the binary with section filtering and search capabilities.

**Key Features:**
- String data with address, type, length, size, and section information
- Section-based filtering via combo box
- Monospaced font for proper string alignment
- Copy string functionality
- Real-time search and filtering

Sources: [src/widgets/StringsWidget.cpp:13-291]()

### ImportsWidget and ExportsWidget

These widgets display import and export tables with safety analysis highlighting potentially unsafe or thread-unsafe functions.

**Import/Export Features:**
- Function safety highlighting (unsafe functions in red, thread-unsafe in blue)
- Library grouping for imports
- Address, type, and comment information
- Invalid symbol highlighting (addresses at 0x0)

Sources: [src/widgets/ImportsWidget.cpp:14-223](), [src/widgets/ExportsWidget.cpp:9-163]()

## Specialized Analysis Widgets

### CommentsWidget

Displays code comments with support for both flat and nested (function-grouped) views.

**Features:**
- Horizontal view: flat comment list with function association
- Vertical view: comments grouped by function in tree structure
- Comment editing and management
- Function-based organization

Sources: [src/widgets/CommentsWidget.cpp:10-312](), [src/widgets/CommentsWidget.h:18-100]()

### FlagsWidget

Manages flag/label information with flagspace filtering capabilities.

**Features:**
- Flag management with size, offset, name, and real name
- Flagspace-based filtering
- Flag renaming and deletion operations
- Integration with omnibar for flag name completion

Sources: [src/widgets/FlagsWidget.cpp:13-302]()

### Additional Analysis Widgets

**RelocsWidget**: Displays relocation information with safety analysis
**SymbolsWidget**: Shows symbol table entries with type and binding information  
**VTablesWidget**: Virtual table analysis with method listings in tree structure

Sources: [src/widgets/RelocsWidget.cpp:9-192](), [src/widgets/SymbolsWidget.cpp:8-147](), [src/widgets/VTablesWidget.cpp:10-205]()

## Integration with Core System

### Data Refresh Mechanism

```mermaid
graph TD
    IaitoCore["IaitoCore"] --> CoreSignals["Core Signals"]
    
    CoreSignals --> refreshAll["refreshAll()"]
    CoreSignals --> functionsChanged["functionsChanged()"] 
    CoreSignals --> codeRebased["codeRebased()"]
    CoreSignals --> commentsChanged["commentsChanged()"]
    CoreSignals --> seekChanged["seekChanged()"]
    
    refreshAll --> AllWidgets["All Analysis Widgets"]
    functionsChanged --> FunctionsWidget
    codeRebased --> AllWidgets
    commentsChanged --> CommentColumns["Comment Columns"]
    seekChanged --> FunctionModel["FunctionModel.seekChanged()"]
    
    AllWidgets --> beginResetModel["model.beginResetModel()"]
    AllWidgets --> CoreDataFetch["Core()->getAllX()"]
    AllWidgets --> endResetModel["model.endResetModel()"]
```

Sources: [src/widgets/FunctionsWidget.cpp:521-526](), [src/widgets/SectionsWidget.cpp:231-253](), [src/widgets/StringsWidget.cpp:211-215]()

### Common UI Patterns

All analysis widgets implement consistent user interface patterns:

- **Search and Filter**: Quick filter views with Ctrl+F shortcut and Escape to clear
- **Sorting**: Column-based sorting with custom comparison logic for each data type
- **Context Menus**: Right-click actions for item-specific operations
- **Status Display**: Item count display in status bars
- **Keyboard Shortcuts**: Standardized shortcuts for common operations

**Column Adjustment**: Automatic column sizing using `qhelpers::adjustColumns()` for optimal display

**Font Handling**: Monospaced fonts for data consistency and proper alignment

Sources: [src/widgets/ListDockWidget.cpp:29-84](), [src/widgets/StringsWidget.cpp:164-229]()

---

# Page: Specialized Tools

# Specialized Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/TextEditDialog.cpp](src/common/TextEditDialog.cpp)
- [src/common/TextEditDialog.h](src/common/TextEditDialog.h)
- [src/common/TypeScriptHighlighter.h](src/common/TypeScriptHighlighter.h)
- [src/dialogs/FlagDialog.cpp](src/dialogs/FlagDialog.cpp)
- [src/dialogs/FlagDialog.h](src/dialogs/FlagDialog.h)
- [src/dialogs/FlagDialog.ui](src/dialogs/FlagDialog.ui)
- [src/dialogs/preferences/PreferencesDialog.cpp](src/dialogs/preferences/PreferencesDialog.cpp)
- [src/menus/DecompilerContextMenu.cpp](src/menus/DecompilerContextMenu.cpp)
- [src/menus/DecompilerContextMenu.h](src/menus/DecompilerContextMenu.h)
- [src/resources.qrc](src/resources.qrc)
- [src/widgets/CodeEditor.cpp](src/widgets/CodeEditor.cpp)
- [src/widgets/CodeEditor.h](src/widgets/CodeEditor.h)
- [src/widgets/ConsoleWidget.cpp](src/widgets/ConsoleWidget.cpp)
- [src/widgets/ConsoleWidget.h](src/widgets/ConsoleWidget.h)
- [src/widgets/ConsoleWidget.ui](src/widgets/ConsoleWidget.ui)
- [src/widgets/DebugActions.cpp](src/widgets/DebugActions.cpp)
- [src/widgets/DebugActions.h](src/widgets/DebugActions.h)
- [src/widgets/DecompilerWidget.cpp](src/widgets/DecompilerWidget.cpp)
- [src/widgets/DecompilerWidget.h](src/widgets/DecompilerWidget.h)
- [src/widgets/HexWidget.cpp](src/widgets/HexWidget.cpp)
- [src/widgets/HexWidget.h](src/widgets/HexWidget.h)

</details>



This document covers the specialized tool widgets that provide advanced functionality beyond basic memory visualization and analysis. These tools offer sophisticated editing, debugging, and command-line capabilities that extend iaito's core functionality.

For information about basic memory viewing widgets like HexdumpWidget and DisassemblyWidget, see [Memory Visualization](#3.1). For analysis-focused widgets like SectionsWidget and FunctionsWidget, see [Analysis Views](#3.2).

## Overview

Specialized tools in iaito provide advanced capabilities for binary analysis, debugging, and direct interaction with the radare2 backend. These tools are designed for power users who need detailed control over the analysis process.

### Specialized Tools Architecture

```mermaid
graph TD
    subgraph "Specialized Tools Layer"
        HexWidget["HexWidget<br/>Advanced Hex Editor"]
        DecompilerWidget["DecompilerWidget<br/>Code Decompilation"]
        ConsoleWidget["ConsoleWidget<br/>Command Interface"]
        DebugActions["DebugActions<br/>Debug Controls"]
    end
    
    subgraph "Core Integration"
        IaitoCore["IaitoCore<br/>Backend Interface"]
        MainWindow["MainWindow<br/>UI Coordinator"]
        Configuration["Configuration<br/>Settings Manager"]
    end
    
    subgraph "Backend Services"
        R2Core["radare2 Core"]
        Decompilers["Decompiler Services"]
        DebugBackend["Debug Backend"]
    end
    
    HexWidget --> IaitoCore
    DecompilerWidget --> IaitoCore
    ConsoleWidget --> IaitoCore
    DebugActions --> IaitoCore
    
    HexWidget --> MainWindow
    DecompilerWidget --> MainWindow
    ConsoleWidget --> MainWindow
    DebugActions --> MainWindow
    
    IaitoCore --> R2Core
    DecompilerWidget --> Decompilers
    DebugActions --> DebugBackend
    
    HexWidget --> Configuration
    DecompilerWidget --> Configuration
    ConsoleWidget --> Configuration
```

Sources: [src/widgets/HexWidget.h:250-513](), [src/widgets/DecompilerWidget.h:21-259](), [src/widgets/ConsoleWidget.h:22-117](), [src/widgets/DebugActions.h:10-77]()

## HexWidget

The `HexWidget` class provides an advanced hex editor with sophisticated editing capabilities, multiple display formats, and direct memory manipulation features.

### HexWidget Architecture

```mermaid
graph TD
    subgraph "HexWidget Core"
        HexWidget_main["HexWidget<br/>Main Widget"]
        HexCursor["HexCursor<br/>Cursor Management"]
        HexSelection["HexSelection<br/>Selection Handling"]
    end
    
    subgraph "Data Management"
        AbstractData["AbstractData<br/>Data Interface"]
        MemoryData["MemoryData<br/>Live Memory"]
        BufferData["BufferData<br/>Static Buffer"]
    end
    
    subgraph "Display Formats"
        ItemFormat["ItemFormat<br/>Hex/Oct/Dec/Float"]
        ItemSize["ItemSize<br/>1/2/4/8 bytes"]
        ColumnMode["ColumnMode<br/>Fixed/PowerOf2"]
    end
    
    subgraph "Context Operations"
        ContextMenu["Context Menu"]
        WriteOperations["Write Operations"]
        FlagOperations["Flag Operations"]
    end
    
    HexWidget_main --> HexCursor
    HexWidget_main --> HexSelection
    HexWidget_main --> AbstractData
    
    AbstractData --> MemoryData
    AbstractData --> BufferData
    
    HexWidget_main --> ItemFormat
    HexWidget_main --> ItemSize
    HexWidget_main --> ColumnMode
    
    HexWidget_main --> ContextMenu
    ContextMenu --> WriteOperations
    ContextMenu --> FlagOperations
```

Sources: [src/widgets/HexWidget.h:250-513](), [src/widgets/HexWidget.cpp:114-330]()

### Key Components

**Data Abstraction Layer**
- `AbstractData`: Base interface for data sources [src/widgets/HexWidget.h:81-89]()
- `MemoryData`: Live memory data with block-based caching [src/widgets/HexWidget.h:125-185]()
- `BufferData`: Static buffer data for fixed content [src/widgets/HexWidget.h:91-123]()

**Display Configuration**
- `ItemFormat`: Supports hex, octal, decimal, signed decimal, and float formats [src/widgets/HexWidget.h:262-268]()
- `ItemSize`: Configurable item sizes from 1 to 8 bytes [src/widgets/HexWidget.h:261]()
- `ColumnMode`: Fixed width or power-of-2 automatic sizing [src/widgets/HexWidget.h:269]()

**Editing Capabilities**
- Write operations for strings, numbers, and binary data [src/widgets/HexWidget.cpp:929-1033]()
- Flag creation and editing directly from hex view [src/widgets/HexWidget.cpp:805-837]()
- Selection-based operations with copy/paste support [src/widgets/HexWidget.cpp:863-927]()

## DecompilerWidget

The `DecompilerWidget` provides decompiled code visualization with advanced analysis features, breakpoint management, and variable editing capabilities.

### DecompilerWidget Flow

```mermaid
graph TD
    subgraph "Decompiler Pipeline"
        DecompilerWidget_main["DecompilerWidget<br/>Main Interface"]
        DecompilerSelection["Decompiler Selection"]
        DecompilationTask["Decompilation Task"]
        CodeDisplay["Code Display"]
    end
    
    subgraph "Context Analysis"
        DecompilerContextMenu["DecompilerContextMenu<br/>Right-click Actions"]
        AnnotationAnalysis["Annotation Analysis"]
        BreakpointManager["Breakpoint Manager"]
        VariableEditor["Variable Editor"]
    end
    
    subgraph "Backend Integration"
        Decompiler_Backend["Decompiler Backend"]
        r2ghidra["r2ghidra"]
        OtherDecompilers["Other Decompilers"]
    end
    
    subgraph "Code Metadata"
        RCodeMeta["RCodeMeta<br/>Annotation Data"]
        SyntaxHighlighter["Syntax Highlighter"]
        SelectionHighlight["Selection Highlight"]
    end
    
    DecompilerWidget_main --> DecompilerSelection
    DecompilerSelection --> DecompilationTask
    DecompilationTask --> CodeDisplay
    
    DecompilerWidget_main --> DecompilerContextMenu
    DecompilerContextMenu --> AnnotationAnalysis
    DecompilerContextMenu --> BreakpointManager
    DecompilerContextMenu --> VariableEditor
    
    DecompilationTask --> Decompiler_Backend
    Decompiler_Backend --> r2ghidra
    Decompiler_Backend --> OtherDecompilers
    
    CodeDisplay --> RCodeMeta
    CodeDisplay --> SyntaxHighlighter
    CodeDisplay --> SelectionHighlight
```

Sources: [src/widgets/DecompilerWidget.cpp:25-699](), [src/menus/DecompilerContextMenu.cpp:18-582]()

### Advanced Features

**Decompiler Management**
- Multiple decompiler backend support [src/widgets/DecompilerWidget.cpp:58-82]()
- Asynchronous decompilation with progress tracking [src/widgets/DecompilerWidget.cpp:280-291]()
- Automatic refresh on code changes [src/widgets/DecompilerWidget.cpp:99-107]()

**Interactive Analysis**
- Context-sensitive right-click menu [src/menus/DecompilerContextMenu.cpp:18-75]()
- Variable renaming and editing [src/menus/DecompilerContextMenu.cpp:438-516]()
- Cross-reference navigation [src/menus/DecompilerContextMenu.cpp:320-324]()
- Comment management [src/menus/DecompilerContextMenu.cpp:428-436]()

**Debugging Integration**
- Breakpoint visualization and management [src/widgets/DecompilerWidget.cpp:173-230]()
- Program counter highlighting [src/widgets/DecompilerWidget.cpp:561-573]()
- Debug action integration [src/menus/DecompilerContextMenu.cpp:60-61]()

## ConsoleWidget

The `ConsoleWidget` provides a command-line interface to radare2 with advanced features like command completion, history, and output redirection.

### ConsoleWidget Command Flow

```mermaid
graph TD
    subgraph "Input Processing"
        InputLineEdit["Input Line Edit"]
        CommandHistory["Command History"]
        Completion["Auto Completion"]
        CommandValidator["Command Validator"]
    end
    
    subgraph "Execution Pipeline"
        CommandTask["CommandTask<br/>Async Execution"]
        IaitoCore_cmd["IaitoCore Command Interface"]
        R2Backend["radare2 Backend"]
    end
    
    subgraph "Output Management"
        OutputRedirection["Output Redirection"]
        OutputTextEdit["Output Text Edit"]
        PipeSocket["QLocalSocket<br/>Pipe Handler"]
    end
    
    subgraph "Debug Integration"
        ConsoleSelection["Console Selection"]
        R2Console["R2 Console Mode"]
        DebugeeInput["Debugee Input Mode"]
    end
    
    InputLineEdit --> CommandHistory
    InputLineEdit --> Completion
    InputLineEdit --> CommandValidator
    
    CommandValidator --> CommandTask
    CommandTask --> IaitoCore_cmd
    IaitoCore_cmd --> R2Backend
    
    R2Backend --> OutputRedirection
    OutputRedirection --> PipeSocket
    PipeSocket --> OutputTextEdit
    
    ConsoleSelection --> R2Console
    ConsoleSelection --> DebugeeInput
    DebugeeInput --> R2Backend
```

Sources: [src/widgets/ConsoleWidget.cpp:41-546](), [src/widgets/ConsoleWidget.h:22-117]()

### Console Features

**Command Interface**
- Synchronous and asynchronous command execution [src/widgets/ConsoleWidget.cpp:223-278]()
- Command history with navigation [src/widgets/ConsoleWidget.cpp:354-379]()
- Auto-completion with radare2 command suggestions [src/widgets/ConsoleWidget.cpp:401-418]()

**Output Management**
- Output redirection from radare2 [src/widgets/ConsoleWidget.cpp:485-545]()
- Pipe-based communication for real-time output [src/widgets/ConsoleWidget.cpp:455-471]()
- ANSI escape sequence to HTML conversion [src/widgets/ConsoleWidget.cpp:468]()

**Debug Support**
- Dual-mode operation: R2 console and debugee input [src/widgets/ConsoleWidget.cpp:300-310]()
- Stdin redirection for debugged processes [src/widgets/ConsoleWidget.cpp:280-298]()
- Real-time debug output capture [src/widgets/ConsoleWidget.cpp:198-204]()

## DebugActions

The `DebugActions` class provides debugging controls and manages the debugging toolbar with comprehensive debugging functionality.

### DebugActions Control Flow

```mermaid
graph TD
    subgraph "Debug Actions Interface"
        DebugToolbar["Debug Toolbar"]
        StartActions["Start Actions"]
        StepActions["Step Actions"]
        ContinueActions["Continue Actions"]
        StopActions["Stop Actions"]
    end
    
    subgraph "Debug Modes"
        LocalDebug["Local Debug"]
        ProcessAttach["Process Attach"]
        RemoteDebug["Remote Debug"]
        Emulation["Emulation Mode"]
    end
    
    subgraph "Debug Backend"
        IaitoCore_debug["IaitoCore Debug Interface"]
        DebugBackend["radare2 Debug Backend"]
        DebugProtocols["Debug Protocols<br/>GDB/WinDbg/etc"]
    end
    
    subgraph "UI State Management"
        ActionState["Action State Manager"]
        ThemeIcons["Theme Icon Manager"]
        ButtonVisibility["Button Visibility"]
    end
    
    DebugToolbar --> StartActions
    DebugToolbar --> StepActions
    DebugToolbar --> ContinueActions
    DebugToolbar --> StopActions
    
    StartActions --> LocalDebug
    StartActions --> ProcessAttach
    StartActions --> RemoteDebug
    StartActions --> Emulation
    
    LocalDebug --> IaitoCore_debug
    ProcessAttach --> IaitoCore_debug
    RemoteDebug --> IaitoCore_debug
    Emulation --> IaitoCore_debug
    
    IaitoCore_debug --> DebugBackend
    DebugBackend --> DebugProtocols
    
    DebugToolbar --> ActionState
    ActionState --> ThemeIcons
    ActionState --> ButtonVisibility
```

Sources: [src/widgets/DebugActions.cpp:21-420](), [src/widgets/DebugActions.h:10-77]()

### Debug Control Features

**Debug Session Management**
- Local debugging with argument configuration [src/widgets/DebugActions.cpp:340-376]()
- Process attachment with PID selection [src/widgets/DebugActions.cpp:304-338]()
- Remote debugging with connection management [src/widgets/DebugActions.cpp:251-302]()
- Emulation mode for dynamic analysis [src/widgets/DebugActions.cpp:188-200]()

**Execution Control**
- Step into, step over, step out operations [src/widgets/DebugActions.cpp:181-202]()
- Continue until main/call/syscall [src/widgets/DebugActions.cpp:203-205]()
- Program suspension and continuation [src/widgets/DebugActions.cpp:206-213]()

**UI Integration**
- Dynamic action state management [src/widgets/DebugActions.cpp:145-164]()
- Theme-aware icon switching [src/widgets/DebugActions.cpp:389-405]()
- Toolbar button visibility control [src/widgets/DebugActions.cpp:378-383]()

## Integration with Core System

All specialized tools integrate deeply with the core iaito architecture through standardized interfaces and shared services.

### Core Integration Patterns

```mermaid
graph TD
    subgraph "Specialized Tools"
        HexWidget_int["HexWidget"]
        DecompilerWidget_int["DecompilerWidget"]
        ConsoleWidget_int["ConsoleWidget"]
        DebugActions_int["DebugActions"]
    end
    
    subgraph "Shared Services"
        IaitoCore_shared["IaitoCore<br/>Command Interface"]
        Configuration_shared["Configuration<br/>Settings"]
        RefreshDeferrer_shared["RefreshDeferrer<br/>Update Management"]
        SignalSystem["Qt Signal System"]
    end
    
    subgraph "Common Patterns"
        MemoryDockWidget_pattern["MemoryDockWidget<br/>Base Class"]
        IaitoDockWidget_pattern["IaitoDockWidget<br/>Base Class"]
        ContextMenus["Context Menus"]
        ShortcutKeys["Shortcut Keys"]
    end
    
    HexWidget_int --> IaitoCore_shared
    DecompilerWidget_int --> IaitoCore_shared
    ConsoleWidget_int --> IaitoCore_shared
    DebugActions_int --> IaitoCore_shared
    
    HexWidget_int --> Configuration_shared
    DecompilerWidget_int --> Configuration_shared
    ConsoleWidget_int --> Configuration_shared
    
    DecompilerWidget_int --> RefreshDeferrer_shared
    
    HexWidget_int --> SignalSystem
    DecompilerWidget_int --> SignalSystem
    ConsoleWidget_int --> SignalSystem
    DebugActions_int --> SignalSystem
    
    DecompilerWidget_int --> MemoryDockWidget_pattern
    ConsoleWidget_int --> IaitoDockWidget_pattern
    
    HexWidget_int --> ContextMenus
    DecompilerWidget_int --> ContextMenus
    
    HexWidget_int --> ShortcutKeys
    DecompilerWidget_int --> ShortcutKeys
    ConsoleWidget_int --> ShortcutKeys
```

Sources: [src/widgets/HexWidget.cpp:114-330](), [src/widgets/DecompilerWidget.cpp:25-114](), [src/widgets/ConsoleWidget.cpp:41-156](), [src/widgets/DebugActions.cpp:21-217]()

---

# Page: Dialogs and User Interaction

# Dialogs and User Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Main.cpp](src/Main.cpp)
- [src/bindings/bindings.xml](src/bindings/bindings.xml)
- [src/common/UpdateWorker.cpp](src/common/UpdateWorker.cpp)
- [src/common/UpdateWorker.h](src/common/UpdateWorker.h)
- [src/dialogs/AboutDialog.cpp](src/dialogs/AboutDialog.cpp)
- [src/dialogs/AboutDialog.h](src/dialogs/AboutDialog.h)
- [src/dialogs/AboutDialog.ui](src/dialogs/AboutDialog.ui)
- [src/dialogs/NewFileDialog.cpp](src/dialogs/NewFileDialog.cpp)
- [src/dialogs/NewFileDialog.h](src/dialogs/NewFileDialog.h)
- [src/dialogs/NewFileDialog.ui](src/dialogs/NewFileDialog.ui)
- [src/dialogs/PackageManagerDialog.cpp](src/dialogs/PackageManagerDialog.cpp)
- [src/dialogs/PackageManagerDialog.h](src/dialogs/PackageManagerDialog.h)
- [src/dialogs/R2PluginsDialog.h](src/dialogs/R2PluginsDialog.h)
- [src/dialogs/SaveProjectDialog.cpp](src/dialogs/SaveProjectDialog.cpp)
- [src/dialogs/SaveProjectDialog.h](src/dialogs/SaveProjectDialog.h)
- [src/dialogs/SaveProjectDialog.ui](src/dialogs/SaveProjectDialog.ui)
- [src/dialogs/WelcomeDialog.ui](src/dialogs/WelcomeDialog.ui)
- [src/dialogs/XrefsDialog.cpp](src/dialogs/XrefsDialog.cpp)
- [src/dialogs/XrefsDialog.h](src/dialogs/XrefsDialog.h)
- [src/dialogs/XrefsDialog.ui](src/dialogs/XrefsDialog.ui)
- [src/menus/AddressableItemContextMenu.cpp](src/menus/AddressableItemContextMenu.cpp)
- [src/menus/AddressableItemContextMenu.h](src/menus/AddressableItemContextMenu.h)
- [src/widgets/ClickableSvgWidget.h](src/widgets/ClickableSvgWidget.h)

</details>



This page documents the dialog components and user interaction systems in iaito. These components handle file management workflows, analysis presentation, system configuration, and contextual user actions. For information about the core application structure, see [Application Core](#2.1). For details about the widget system architecture, see [Widget System](#2.2).

## Dialog System Overview

Iaito implements a comprehensive dialog system for user interactions, ranging from file management to analysis presentation. The dialog components are built on Qt's dialog framework and integrate closely with the `MainWindow` and `IaitoCore` systems.

## Dialog Component Architecture

```mermaid
graph TD
    subgraph "Dialog Base Classes"
        QDialog["QDialog<br/>Qt Base Class"]
    end
    
    subgraph "File Management Dialogs"
        NewFileDialog["NewFileDialog<br/>Primary File Opening"]
        SaveProjectDialog["SaveProjectDialog<br/>Project Saving"]
    end
    
    subgraph "Analysis Dialogs"
        XrefsDialog["XrefsDialog<br/>Cross-reference Analysis"]
        AboutDialog["AboutDialog<br/>Application Information"]
    end
    
    subgraph "System Management"
        PackageManagerDialog["PackageManagerDialog<br/>r2pm Integration"]
        WelcomeDialog["WelcomeDialog<br/>First-time Setup"]
    end
    
    subgraph "Context Interaction"
        AddressableItemContextMenu["AddressableItemContextMenu<br/>Right-click Actions"]
    end
    
    subgraph "Background Services"
        UpdateWorker["UpdateWorker<br/>Version Management"]
    end
    
    QDialog --> NewFileDialog
    QDialog --> SaveProjectDialog
    QDialog --> XrefsDialog
    QDialog --> AboutDialog
    QDialog --> PackageManagerDialog
    QDialog --> WelcomeDialog
    
    NewFileDialog --> MainWindow["MainWindow<br/>Central Controller"]
    SaveProjectDialog --> MainWindow
    XrefsDialog --> MainWindow
    AboutDialog --> PackageManagerDialog
    AboutDialog --> UpdateWorker
    
    AddressableItemContextMenu --> XrefsDialog
    AddressableItemContextMenu --> MainWindow
```

Sources: [src/dialogs/NewFileDialog.h:16-77](), [src/dialogs/AboutDialog.h:12-44](), [src/dialogs/XrefsDialog.h:42-84](), [src/dialogs/SaveProjectDialog.h:13-29](), [src/dialogs/PackageManagerDialog.h:15-42](), [src/menus/AddressableItemContextMenu.h:10-55]()

## File Management Dialogs

### NewFileDialog

The `NewFileDialog` serves as the primary entry point for opening files, loading projects, and analyzing shellcode. It implements a tabbed interface with three main sections:

**File Tab Features:**
- File browser with recent files list
- IO plugin selection (`file://`, network protocols)
- Drag-and-drop support
- Fileless analysis mode

**Hex Tab Features:**  
- Shellcode input with hexadecimal parsing
- Base address configuration
- Automatic hex validation

**Project Tab Features:**
- Project directory management
- Project listing with metadata
- Project deletion capabilities

```mermaid
graph LR
    subgraph "NewFileDialog Components"
        FilesTab["filesTab<br/>File Selection"]
        HexTab["shellcodeTab<br/>Hex Analysis"] 
        ProjectsTab["projectsTab<br/>Project Management"]
        
        RecentsListWidget["recentsListWidget<br/>Recent Files"]
        ProjectsListWidget["projectsListWidget<br/>Project List"]
        ShellcodeText["shellcodeText<br/>Hex Input"]
        IOPlugin["ioPlugin<br/>Protocol Selection"]
    end
    
    subgraph "File Operations"
        LoadFile["loadFile()"]
        LoadProject["loadProject()"]
        LoadShellcode["loadShellcode()"]
    end
    
    subgraph "Integration Points"
        MainWindow["MainWindow"]
        InitialOptionsDialog["InitialOptionsDialog"]
        IaitoCore["IaitoCore"]
    end
    
    FilesTab --> RecentsListWidget
    FilesTab --> IOPlugin
    HexTab --> ShellcodeText
    ProjectsTab --> ProjectsListWidget
    
    RecentsListWidget --> LoadFile
    ShellcodeText --> LoadShellcode
    ProjectsListWidget --> LoadProject
    
    LoadFile --> InitialOptionsDialog
    LoadProject --> MainWindow  
    LoadShellcode --> MainWindow
    
    LoadFile --> IaitoCore
```

Sources: [src/dialogs/NewFileDialog.cpp:54-88](), [src/dialogs/NewFileDialog.cpp:402-446](), [src/dialogs/NewFileDialog.cpp:448-453](), [src/dialogs/NewFileDialog.cpp:456-473]()

### SaveProjectDialog

The `SaveProjectDialog` manages project persistence settings and directory configuration. It integrates with radare2's project system through `IaitoCore`.

**Key Features:**
- Project name validation via `IaitoCore::isProjectNameValid()`
- Directory selection with write permission checks
- Project format options (ZIP, git integration, file inclusion)
- Temporary configuration management via `TempConfig`

Sources: [src/dialogs/SaveProjectDialog.cpp:10-30](), [src/dialogs/SaveProjectDialog.cpp:56-74]()

## Analysis and Information Dialogs  

### XrefsDialog

The `XrefsDialog` provides comprehensive cross-reference analysis with a dual-pane interface showing references to and from selected addresses or variables.

**Architecture Components:**
- `XrefModel` - Data model implementing `AddressableItemModel`
- Dual tree views for "to" and "from" references  
- Code preview panel with syntax highlighting
- Variable reference analysis support

```mermaid
graph TD
    subgraph "XrefsDialog Structure"
        XrefsDialog["XrefsDialog<br/>Main Dialog"]
        ToModel["toModel<br/>XrefModel Instance"]
        FromModel["fromModel<br/>XrefModel Instance"]
        
        ToTreeWidget["toTreeWidget<br/>AddressableItemList"]
        FromTreeWidget["fromTreeWidget<br/>AddressableItemList"]
        PreviewTextEdit["previewTextEdit<br/>Code Preview"]
    end
    
    subgraph "Data Sources"
        IaitoCoreXrefs["IaitoCore::getXRefs()"]
        IaitoCoreVariables["IaitoCore::getXRefsForVariable()"]
        IaitoCoreDisasm["IaitoCore::cmd()"]
    end
    
    subgraph "UI Integration"
        AddressableItemContextMenu["AddressableItemContextMenu"]
        MainWindow["MainWindow"]
    end
    
    XrefsDialog --> ToModel
    XrefsDialog --> FromModel
    ToModel --> ToTreeWidget
    FromModel --> FromTreeWidget
    
    ToModel --> IaitoCoreXrefs
    FromModel --> IaitoCoreXrefs
    ToModel --> IaitoCoreVariables
    FromModel --> IaitoCoreVariables
    
    ToTreeWidget --> PreviewTextEdit
    FromTreeWidget --> PreviewTextEdit
    PreviewTextEdit --> IaitoCoreDisasm
    
    AddressableItemContextMenu --> XrefsDialog
    XrefsDialog --> MainWindow
```

Sources: [src/dialogs/XrefsDialog.cpp:11-78](), [src/dialogs/XrefsDialog.cpp:177-194](), [src/dialogs/XrefsDialog.cpp:235-249](), [src/dialogs/XrefsDialog.cpp:263-294]()

### AboutDialog

The `AboutDialog` presents application information and provides access to system management features:

**Information Display:**
- Version information with build details
- radare2 backend version via `R2_GITTAP`
- Qt framework version and compiler information
- License and contributor information

**Integrated Features:**
- `PackageManagerDialog` access
- `R2PluginsDialog` integration  
- `UpdateWorker` version checking
- radare2 version details via `IaitoCore::getVersionInformation()`

Sources: [src/dialogs/AboutDialog.cpp:22-63](), [src/dialogs/AboutDialog.cpp:67-92](), [src/dialogs/AboutDialog.cpp:94-126]()

## System Management Components

### PackageManagerDialog

The `PackageManagerDialog` provides a Qt frontend for radare2's package manager (`r2pm`). It implements a complete package management workflow:

**Core Functionality:**
- Package listing via `r2pm -Us`
- Installation status tracking via `r2pm -l`  
- Package installation/uninstallation via `r2pm -ci/-u`
- Real-time process output display
- Package filtering and search

**Process Management:**
- `QProcess` integration for `r2pm` commands
- Asynchronous operation handling
- Progress indication and error reporting
- Process timeout management (30 second limit)

Sources: [src/dialogs/PackageManagerDialog.cpp:15-67](), [src/dialogs/PackageManagerDialog.cpp:71-107](), [src/dialogs/PackageManagerDialog.cpp:133-159]()

### UpdateWorker

The `UpdateWorker` class manages application updates through GitHub API integration:

**Update Detection:**
- GitHub API polling (`https://api.github.com/repos/radareorg/iaito/releases/latest`)
- Version comparison using `QVersionNumber`
- Configurable timeout handling
- Update notification dialogs

**Download Management:**  
- Platform-specific binary detection (AppImage, ZIP, DMG)
- Progress tracking via `downloadProcess` signals
- File integrity and error handling
- User-initiated download workflows

Sources: [src/common/UpdateWorker.cpp:41-54](), [src/common/UpdateWorker.cpp:74-151](), [src/common/UpdateWorker.cpp:211-225]()

## Context Menu System

### AddressableItemContextMenu

The `AddressableItemContextMenu` provides contextual actions for memory addresses and code locations throughout the application:

**Standard Actions:**
- Address copying (`Ctrl+Shift+C`)
- Cross-reference display (`X` key) 
- Comment addition (`;` key)
- "Show In" submenu generation

**Integration Points:**
- `MainWindow::createShowInMenu()` for navigation options
- `MainWindow::getContextMenuExtensions()` for plugin actions
- `XrefsDialog` integration for reference analysis
- `CommentsDialog` integration for annotation

```mermaid
graph LR  
    subgraph "Context Menu Actions"
        ActionShowIn["actionShowInMenu<br/>Navigation Options"]
        ActionCopyAddress["actionCopyAddress<br/>Address Copy"]
        ActionShowXrefs["actionShowXrefs<br/>Reference Analysis"]
        ActionAddComment["actionAddcomment<br/>Annotation"]
    end
    
    subgraph "Integration Points"
        MainWindowShowIn["MainWindow::createShowInMenu()"]
        MainWindowExtensions["MainWindow::getContextMenuExtensions()"]
        XrefsDialog["XrefsDialog"]
        CommentsDialog["CommentsDialog"]
    end
    
    subgraph "Target Management"
        SetTarget["setTarget(RVA, QString)"]
        ClearTarget["clearTarget()"]
        WholeFunction["setWholeFunction(bool)"]
    end
    
    ActionShowIn --> MainWindowShowIn
    ActionShowXrefs --> XrefsDialog
    ActionAddComment --> CommentsDialog
    ActionShowIn --> MainWindowExtensions
    
    SetTarget --> ActionShowIn
    SetTarget --> ActionCopyAddress
    SetTarget --> ActionShowXrefs
    ClearTarget --> SetTarget
    WholeFunction --> ActionShowXrefs
```

Sources: [src/menus/AddressableItemContextMenu.cpp:13-57](), [src/menus/AddressableItemContextMenu.cpp:71-81](), [src/menus/AddressableItemContextMenu.cpp:89-104]()

## Dialog Interaction Patterns

### Modal Dialog Workflow

Most dialogs in iaito follow a consistent modal interaction pattern:

1. **Instantiation** - Created with parent window reference
2. **Configuration** - Data population and UI setup  
3. **Execution** - `exec()` call for modal display
4. **Result Processing** - Accept/reject handling with data persistence
5. **Cleanup** - Automatic destruction or explicit cleanup

### Signal-Slot Integration

Dialog components heavily utilize Qt's signal-slot mechanism for:
- **UI Updates** - Configuration changes triggering refreshes
- **Data Validation** - Real-time input validation and error display
- **Cross-Dialog Communication** - Dialog chaining and result passing
- **Background Operations** - Non-blocking operations with progress updates

Sources: [src/dialogs/NewFileDialog.cpp:76-87](), [src/dialogs/XrefsDialog.cpp:42-77](), [src/dialogs/PackageManagerDialog.cpp:49-65]()

## User Experience Patterns

### Drag and Drop Support

The `NewFileDialog` implements comprehensive drag-and-drop functionality:
- MIME data validation for URL content
- Multi-file handling with single-file selection
- Cross-platform path normalization  
- Integration with existing file loading workflows

### Keyboard Navigation

Dialog components support extensive keyboard navigation:
- Tab-based widget traversal
- Shortcut key assignments for common actions
- Enter/Escape for accept/reject operations
- Context-sensitive key bindings

### Visual Feedback

Consistent visual feedback patterns across dialogs:
- Progress indicators for long-running operations
- Status updates via integrated text displays
- Error messaging with user-friendly descriptions
- Real-time validation with input highlighting

Sources: [src/dialogs/NewFileDialog.cpp:290-308](), [src/menus/AddressableItemContextMenu.cpp:27-41](), [src/dialogs/PackageManagerDialog.cpp:161-170]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/Configuration.cpp](src/common/Configuration.cpp)
- [src/common/Configuration.h](src/common/Configuration.h)
- [src/dialogs/WelcomeDialog.cpp](src/dialogs/WelcomeDialog.cpp)
- [src/dialogs/WelcomeDialog.h](src/dialogs/WelcomeDialog.h)
- [src/dialogs/preferences/AppearanceOptionsWidget.cpp](src/dialogs/preferences/AppearanceOptionsWidget.cpp)
- [src/dialogs/preferences/AppearanceOptionsWidget.h](src/dialogs/preferences/AppearanceOptionsWidget.h)
- [src/dialogs/preferences/AppearanceOptionsWidget.ui](src/dialogs/preferences/AppearanceOptionsWidget.ui)
- [src/dialogs/preferences/AsmOptionsWidget.cpp](src/dialogs/preferences/AsmOptionsWidget.cpp)
- [src/dialogs/preferences/AsmOptionsWidget.h](src/dialogs/preferences/AsmOptionsWidget.h)
- [src/dialogs/preferences/AsmOptionsWidget.ui](src/dialogs/preferences/AsmOptionsWidget.ui)
- [src/dialogs/preferences/GraphOptionsWidget.cpp](src/dialogs/preferences/GraphOptionsWidget.cpp)
- [src/dialogs/preferences/GraphOptionsWidget.h](src/dialogs/preferences/GraphOptionsWidget.h)
- [src/dialogs/preferences/GraphOptionsWidget.ui](src/dialogs/preferences/GraphOptionsWidget.ui)

</details>



The Configuration System in iaito manages all user preferences, application settings, and their persistence across sessions. It provides a centralized interface for both GUI settings (themes, fonts, language) and analysis engine configuration (assembly display options, graph settings). The system bridges user preferences with radare2 backend configuration through a unified settings management layer.

For information about the overall application architecture, see [Architecture](#2). For UI component details, see [User Interface Components](#3).

## Overview

The configuration system is built around the `Configuration` singleton class that manages:

- **Application Settings**: Interface themes, fonts, language preferences, and window behavior
- **Analysis Settings**: Assembly display options, graph visualization parameters, and radare2 configuration variables
- **Theme Management**: Color schemes, syntax highlighting, and visual appearance customization
- **Settings Persistence**: Automatic saving and loading of user preferences using Qt's settings framework

```mermaid
graph TD
    User["User Interactions"] --> PrefsDialogs["Preferences Dialogs"]
    PrefsDialogs --> ConfigClass["Configuration Singleton"]
    ConfigClass --> QSettings["QSettings Storage"]
    ConfigClass --> R2Backend["radare2 Backend"]
    ConfigClass --> UIComponents["UI Components"]
    
    subgraph "Preferences Dialogs"
        AsmWidget["AsmOptionsWidget"]
        AppearanceWidget["AppearanceOptionsWidget"] 
        GraphWidget["GraphOptionsWidget"]
    end
    
    subgraph "Configuration Areas"
        Themes["Theme Management"]
        Fonts["Font Settings"]
        Assembly["Assembly Options"]
        Graph["Graph Options"]
        Locale["Language/Locale"]
    end
    
    PrefsDialogs --> Themes
    PrefsDialogs --> Fonts
    PrefsDialogs --> Assembly
    PrefsDialogs --> Graph
    PrefsDialogs --> Locale
    
    ConfigClass --> Themes
    ConfigClass --> Fonts
    ConfigClass --> Assembly
    ConfigClass --> Graph
    ConfigClass --> Locale
```

**Core Configuration Architecture**

Sources: [src/common/Configuration.h:32-218](), [src/common/Configuration.cpp:159-193]()

## Configuration Class Architecture

The `Configuration` class serves as the central configuration manager, implemented as a singleton pattern to ensure consistent settings access throughout the application.

### Core Structure

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| **Singleton Management** | Ensures single instance across application | `instance()`, constructor |
| **Settings Storage** | Persistent configuration using QSettings | `QSettings s` member |
| **Theme Management** | Color and interface theme handling | `setInterfaceTheme()`, `setColorTheme()` |
| **Font Management** | Font selection and zoom factor | `setFont()`, `setZoomFactor()` |
| **Assembly Options** | radare2 configuration variables | `setConfig()`, `getConfigVar()` |

```mermaid
classDiagram
    class Configuration {
        -static Configuration* mPtr
        -QSettings s
        -QPalette nativePalette
        -bool outputRedirectEnabled
        +static instance() Configuration*
        +loadInitial() void
        +resetAll() void
        +setInterfaceTheme(int) void
        +setColorTheme(QString) void
        +setFont(QFont) void
        +setConfig(QString, QVariant) void
        +getConfigVar(QString) QVariant
        +getColor(QString) QColor
        +setColor(QString, QColor) void
    }
    
    class QSettings {
        +setValue(QString, QVariant) void
        +value(QString, QVariant) QVariant
    }
    
    class IaitoCore {
        +setConfig(QString, QVariant) void
        +getConfig(QString) QString
    }
    
    Configuration --> QSettings : "stores settings"
    Configuration --> IaitoCore : "configures backend"
```

**Configuration Class Core Structure**

Sources: [src/common/Configuration.h:32-65](), [src/common/Configuration.cpp:109-182]()

### Settings Categories

The configuration system manages several distinct categories of settings:

#### Theme and Appearance Settings
- **Interface Themes**: Native, Dark, Midnight, Light themes with corresponding stylesheets
- **Color Themes**: radare2 color schemes for syntax highlighting and UI elements  
- **Color Mappings**: Static definitions mapping theme names to color flag categories

```cpp
// From Configuration.cpp lines 23-52
const QHash<QString, ColorFlags> Configuration::relevantThemes = {
    {"ayu", DarkFlag}, {"basic", DarkFlag}, {"bluy", DarkFlag},
    // ... dark themes
    {"iaito", LightFlag}, {"dark", LightFlag}, {"white", LightFlag}
    // ... light themes  
};
```

#### Assembly Display Options
- **Syntax Options**: Assembly syntax, case formatting, instruction display
- **Metadata Options**: Address display, cross-references, comments positioning
- **Byte Display**: Instruction bytes, alignment, spacing configuration

#### Graph and Layout Options  
- **Graph Display**: Block spacing, edge spacing, maximum column width
- **Export Options**: Bitmap transparency, scale factors for image export
- **Block Options**: Entry offset display, address visibility

Sources: [src/common/Configuration.cpp:23-157](), [src/common/Configuration.h:56-61]()

## Settings Storage and Persistence

The configuration system uses Qt's `QSettings` framework for automatic persistence of user preferences. Settings are categorized and stored with hierarchical keys.

### Storage Architecture

```mermaid
graph TD
    ConfigMethods["Configuration Methods"] --> QSettingsAPI["QSettings API"]
    QSettingsAPI --> PlatformStorage["Platform Storage"]
    
    subgraph "Setting Categories"
        ThemeSettings["Theme Settings<br/>ColorPalette, theme, colors.*"]
        FontSettings["Font Settings<br/>font, zoomFactor"]
        AsmSettings["Assembly Settings<br/>asm.*, graph.*"]
        AppSettings["App Settings<br/>dir.*, locale, firstExecution"]
    end
    
    ConfigMethods --> ThemeSettings
    ConfigMethods --> FontSettings  
    ConfigMethods --> AsmSettings
    ConfigMethods --> AppSettings
    
    subgraph "Platform Storage"
        WindowsReg["Windows Registry"]
        LinuxConf["Linux ~/.config"]
        MacPlist["macOS Plist"]
    end
    
    PlatformStorage --> WindowsReg
    PlatformStorage --> LinuxConf
    PlatformStorage --> MacPlist
```

**Settings Storage Flow**

### Key Storage Patterns

| Setting Type | Storage Key Pattern | Example |
|--------------|-------------------|---------|
| **Colors** | `colors.*` | `colors.gui.background` |
| **Assembly Options** | Direct key mapping | `asm.bytes`, `asm.syntax` |
| **Theme Selection** | `ColorPalette`, `theme` | `ColorPalette: 1` |
| **Directories** | `dir.*` | `dir.projects`, `dir.recentFolder` |
| **Application State** | Descriptive keys | `firstExecution`, `locale` |

The system automatically handles platform-specific storage locations through Qt's abstraction layer.

Sources: [src/common/Configuration.cpp:164-171](), [src/common/Configuration.cpp:195-240]()

## Preferences Dialog System

The preferences UI is organized into specialized widget classes that handle different configuration categories. Each widget provides immediate feedback and validation while maintaining synchronization with the central configuration.

### Dialog Architecture

```mermaid
graph TD
    PreferencesDialog["PreferencesDialog<br/>(Main Container)"] --> AsmOptionsWidget
    PreferencesDialog --> AppearanceOptionsWidget
    PreferencesDialog --> GraphOptionsWidget
    
    subgraph "AsmOptionsWidget"
        AsmTabs["Style & Metadata Tabs"]
        AsmCheckboxes["Configuration Checkboxes"]
        AsmSpinBoxes["Numeric Settings"]
        AsmCombos["Dropdown Options"]
    end
    
    subgraph "AppearanceOptionsWidget"  
        ThemeSelection["Interface Theme"]
        ColorThemeSelection["Color Theme Management"]
        FontSelection["Font & Zoom"]
        LanguageSelection["Language Selection"]
    end
    
    subgraph "GraphOptionsWidget"
        BlockOptions["Graph Block Options"]
        LayoutOptions["Layout Spacing"]
        ExportOptions["Bitmap Export"]
    end
    
    AsmOptionsWidget --> ConfigInstance["Configuration::instance()"]
    AppearanceOptionsWidget --> ConfigInstance
    GraphOptionsWidget --> ConfigInstance
```

**Preferences Dialog Architecture**

### Widget Synchronization

Each preferences widget maintains bidirectional synchronization with the configuration:

#### Assembly Options Synchronization
- **Checkbox Mapping**: Generic checkbox handler maps UI controls to configuration keys
- **Signal Routing**: Configuration changes trigger UI updates through `asmOptionsChanged` signal
- **Validation**: Dependent options enable/disable based on parent setting states

```cpp
// From AsmOptionsWidget.cpp lines 60-83
checkboxes = {
    {ui->describeCheckBox, "asm.describe"},
    {ui->refptrCheckBox, "asm.refptr"},
    {ui->xrefCheckBox, "asm.xrefs"},
    // ... additional mappings
};
```

#### Theme Management Synchronization
- **Theme Updates**: Interface theme changes immediately update stylesheets and color palettes
- **Color Persistence**: Theme modifications are saved and restored across sessions
- **Custom Theme Support**: User themes can be created, imported, exported, and deleted

Sources: [src/dialogs/preferences/AsmOptionsWidget.cpp:85-113](), [src/dialogs/preferences/AppearanceOptionsWidget.cpp:94-112]()

## Theme and Appearance Management

The theme system provides comprehensive visual customization through interface themes and color schemes, with support for both built-in and user-created themes.

### Theme System Architecture

```mermaid
graph TD
    UserSelection["User Theme Selection"] --> InterfaceTheme["Interface Theme"]
    UserSelection --> ColorTheme["Color Theme"]
    
    InterfaceTheme --> ThemeLoader["Theme Loader"]
    ColorTheme --> ColorWorker["ColorThemeWorker"]
    
    subgraph "Interface Themes"
        Native["Native Theme<br/>loadNativeStylesheet()"]
        Dark["Dark Theme<br/>loadDarkStylesheet()"]  
        Light["Light Theme<br/>loadLightStylesheet()"]
        Midnight["Midnight Theme<br/>loadMidnightStylesheet()"]
    end
    
    subgraph "Color Themes"
        BuiltinColors["Built-in Themes<br/>ayu, monokai, solarized"]
        CustomColors["Custom Themes<br/>User-created themes"]
    end
    
    ThemeLoader --> Native
    ThemeLoader --> Dark
    ThemeLoader --> Light
    ThemeLoader --> Midnight
    
    ColorWorker --> BuiltinColors
    ColorWorker --> CustomColors
    
    Native --> StyleApplication["Apply Styles & Colors"]
    Dark --> StyleApplication
    Light --> StyleApplication
    Midnight --> StyleApplication
    
    BuiltinColors --> StyleApplication
    CustomColors --> StyleApplication
```

**Theme Management System**

### Theme Categories

#### Interface Themes
Control the overall application appearance through Qt stylesheets:

| Theme | Characteristics | Stylesheet Source |
|-------|-----------------|-------------------|
| **Native** | System default appearance | `:native/native.qss` |
| **Dark** | Dark interface with white text | `:qdarkstyle/style.qss` |
| **Light** | Light interface with custom styling | `:lightstyle/light.qss` |
| **Midnight** | Deep dark theme | `:midnight/style.css` |

#### Color Themes  
Provide syntax highlighting and UI element coloring:

- **Theme Compatibility**: Each color theme is tagged as compatible with dark or light interface themes
- **Dynamic Adjustment**: The system automatically switches color themes when interface theme darkness changes
- **radare2 Integration**: Color themes are applied to the radare2 backend for consistent highlighting

### Theme Operations

```mermaid
flowchart TD
    ThemeChange["Theme Change Request"] --> ValidateTheme["Validate Theme Compatibility"]
    ValidateTheme --> LoadStylesheet["Load Interface Stylesheet"]
    LoadStylesheet --> ApplyColors["Apply Color Palette"]
    ApplyColors --> UpdateBackend["Update radare2 Colors"]
    UpdateBackend --> EmitSignals["Emit Theme Change Signals"]
    EmitSignals --> UpdateUI["Update All UI Components"]
```

**Theme Application Workflow**

Sources: [src/common/Configuration.cpp:320-410](), [src/common/Configuration.cpp:453-485](), [src/dialogs/preferences/AppearanceOptionsWidget.cpp:137-190]()

## Assembly Options Management

The assembly options system manages radare2's extensive configuration variables that control disassembly display, analysis behavior, and metadata presentation.

### Option Categories and Management

```mermaid
graph TD
    AsmOptions["Assembly Options"] --> StyleOptions["Style Options"]
    AsmOptions --> MetadataOptions["Metadata Options"]
    AsmOptions --> DisplayOptions["Display Options"]
    
    subgraph "Style Options"
        Syntax["asm.syntax<br/>intel, att, etc"]
        Case["asm.ucase, asm.capitalize<br/>Case formatting"]
        Indent["asm.indent<br/>Depth-based indentation"]
    end
    
    subgraph "Metadata Options"
        Addresses["asm.addr<br/>Address display"]
        Comments["asm.comments, asm.cmt.right<br/>Comment positioning"]
        Xrefs["asm.xrefs<br/>Cross-reference display"]
        Flags["asm.flags.real<br/>Flag name display"]
    end
    
    subgraph "Display Options"
        Bytes["asm.bytes, asm.nbytes<br/>Instruction bytes"]
        Lines["asm.lines, asm.lines.fcn<br/>Visual connections"]
        Emulation["asm.emu, emu.str<br/>ESIL emulation"]
    end
    
    StyleOptions --> R2Backend["radare2 Backend"]
    MetadataOptions --> R2Backend
    DisplayOptions --> R2Backend
    
    R2Backend --> DisassemblyView["Disassembly Display"]
    R2Backend --> GraphView["Graph Display"]
```

**Assembly Options System**

### Configuration Variable Management

The system maintains a static mapping of supported configuration variables with their default values:

```cpp
// From Configuration.cpp lines 114-157
static const QHash<QString, QVariant> asmOptions = {
    {"asm.esil", false},
    {"asm.pseudo", false}, 
    {"asm.xrefs", false},
    {"asm.lines", true},
    {"asm.bytes", false},
    {"asm.syntax", "intel"},
    // ... additional options
};
```

### Option Persistence Strategy

| Setting Type | Storage Location | Synchronization |
|--------------|-----------------|-----------------|
| **GUI-Managed Options** | QSettings + radare2 | Dual storage for reliability |
| **Backend-Only Options** | radare2 only | Direct backend configuration |
| **Default Values** | Static configuration map | Used for reset operations |

The system provides several key operations:

- **Default Reset**: `resetToDefaultAsmOptions()` restores all assembly options to predefined defaults
- **Saved Application**: `applySavedAsmOptions()` loads user preferences on startup
- **Live Updates**: Changes immediately propagate to radare2 and trigger UI refresh signals

Sources: [src/common/Configuration.cpp:114-157](), [src/common/Configuration.cpp:603-615](), [src/dialogs/preferences/AsmOptionsWidget.cpp:192-205]()

## Configuration Events and Signals

The configuration system uses Qt's signal-slot mechanism to maintain consistency across all application components when settings change.

### Signal Architecture

```mermaid
graph TD
    ConfigChange["Configuration Change"] --> EmitSignal["Emit Appropriate Signal"]
    
    subgraph "Configuration Signals"
        FontSignal["fontsUpdated()"]
        ColorSignal["colorsUpdated()"]
        InterfaceSignal["interfaceThemeChanged()"]
        SyntaxSignal["kSyntaxHighlightingThemeChanged()"]
    end
    
    EmitSignal --> FontSignal
    EmitSignal --> ColorSignal
    EmitSignal --> InterfaceSignal
    EmitSignal --> SyntaxSignal
    
    subgraph "UI Components"
        Widgets["All Widgets"]
        MenuBars["Menu Bars"]
        StatusBars["Status Bars"]
        DockWidgets["Dock Widgets"]
    end
    
    FontSignal --> Widgets
    ColorSignal --> Widgets
    InterfaceSignal --> MenuBars
    InterfaceSignal --> StatusBars
    
    subgraph "Core Components"
        MainWindow["MainWindow"]
        PrefsDialogs["Preferences Dialogs"]
        SyntaxHighlighter["Syntax Highlighter"]
    end
    
    FontSignal --> MainWindow
    ColorSignal --> PrefsDialogs
    SyntaxSignal --> SyntaxHighlighter
```

**Configuration Signal Flow**

### Event Handling Patterns

#### Immediate Updates
Settings that affect visual appearance trigger immediate UI updates:
- **Font Changes**: All text-displaying components receive `fontsUpdated()` signal
- **Color Changes**: Syntax highlighters and themed components receive `colorsUpdated()` signal
- **Interface Theme Changes**: Application-wide stylesheet and palette updates

#### Deferred Updates  
Some configuration changes use deferred update mechanisms for performance:
- **Assembly Option Changes**: Batched updates through `RefreshDeferrer` to avoid excessive redraws
- **Graph Option Changes**: Specialized `graphOptionsChanged` signal for layout recalculation

Sources: [src/common/Configuration.h:209-218](), [src/common/Configuration.cpp:252-253](), [src/common/Configuration.cpp:480-484]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)
- [scripts/deploy_translations.sh](scripts/deploy_translations.sh)
- [src/Iaito.pro](src/Iaito.pro)
- [src/core/IaitoDescriptions.h](src/core/IaitoDescriptions.h)
- [src/org.radare.iaito.appdata.xml](src/org.radare.iaito.appdata.xml)
- [src/plugins/sample-cpp/IaitoSamplePlugin.h](src/plugins/sample-cpp/IaitoSamplePlugin.h)

</details>



This document covers the build infrastructure, configuration system, CI/CD pipeline, and development environment setup for iaito. For information about the application architecture and core components, see [Architecture](#2). For plugin development specifics, see [Plugin Development](#5.2).

## Build System Architecture

Iaito employs a multi-layered build system that supports several build tools and configuration methods to accommodate different platforms and development workflows.

### Build Tool Stack

```mermaid
graph TD
    configure["configure script<br/>(ACR-based)"]
    makefile["Makefile<br/>(wrapper)"]
    qmake["QMake<br/>(primary)"]
    meson["Meson<br/>(alternative)"]
    cmake["CMake<br/>(macOS bundling)"]
    
    configure --> config_mk["config.mk"]
    makefile --> qmake
    makefile --> meson
    config_mk --> makefile
    
    subgraph "Qt Project Files"
        iaito_pro["src/Iaito.pro<br/>(main project)"]
        lib_r2["lib_radare2.pri<br/>(radare2 integration)"]
    end
    
    qmake --> iaito_pro
    iaito_pro --> lib_r2
    
    subgraph "Build Outputs"
        linux_bin["build/iaito<br/>(Linux)"]
        macos_app["build/iaito.app<br/>(macOS)"]
        windows_exe["iaito.exe<br/>(Windows)"]
    end
    
    qmake --> linux_bin
    qmake --> macos_app
    meson --> windows_exe
```

**Sources:** [configure:1-537](), [Makefile:1-144](), [src/Iaito.pro:1-782]()

### Configuration System

The build system uses ACR (Another Configuration Script) to generate platform-specific configuration files. The `configure` script handles dependency detection, compiler configuration, and build option selection.

```mermaid
graph LR
    configure_acr["configure.acr<br/>(template)"]
    configure_script["configure<br/>(generated)"]
    config_mk["config.mk<br/>(output)"]
    
    subgraph "Configuration Options"
        qmake_detection["QMake Detection"]
        r2_detection["radare2 Detection"]
        pkg_config["pkg-config Setup"]
        platform_detection["Platform Detection"]
    end
    
    configure_acr --> configure_script
    configure_script --> qmake_detection
    configure_script --> r2_detection  
    configure_script --> pkg_config
    configure_script --> platform_detection
    
    qmake_detection --> config_mk
    r2_detection --> config_mk
    pkg_config --> config_mk
    platform_detection --> config_mk
```

The configuration process validates required dependencies and sets up build variables:

- **radare2 Core Library**: Detected via `pkg-config` for `r_core` [configure:407-418]()
- **Qt Framework**: Supports both Qt5 and Qt6, with automatic QMake detection [configure:419-480]()
- **Platform Detection**: Handles Linux, macOS, Windows, and BSD variants [configure:64-76]()

**Sources:** [configure.acr:1-45](), [configure:1-537]()

## CI/CD Pipeline

The GitHub Actions workflow provides comprehensive multi-platform building, testing, and release automation.

### Pipeline Architecture

```mermaid
graph TD
    trigger["Push/PR to master"]
    
    subgraph "Build Matrix"
        acr_linux["acr-linux<br/>(Ubuntu 22.04)"]
        acr_linux_r2git["acr-linux-r2git<br/>(latest r2)"]
        acr_macos_x64["acr-macos<br/>(x64)"]
        acr_macos_arm64["acr-macos<br/>(arm64)"]
        w64_meson["w64-meson<br/>(Windows)"]
        meson_ubuntu["meson<br/>(Ubuntu 22.04)"]
        indent_check["indent-check<br/>(clang-format)"]
    end
    
    subgraph "Packaging"
        deb_package["iaito_amd64.deb"]
        dmg_x64["iaito_x64.dmg"]
        dmg_arm64["iaito_arm64.dmg"]
        zip_windows["iaito-w64.zip"]
    end
    
    subgraph "Release Process"
        check_release["check_release<br/>(tag validation)"]
        github_release["GitHub Release<br/>(automated)"]
    end
    
    trigger --> acr_linux
    trigger --> acr_linux_r2git
    trigger --> acr_macos_x64
    trigger --> acr_macos_arm64
    trigger --> w64_meson
    trigger --> meson_ubuntu
    trigger --> indent_check
    
    acr_linux --> deb_package
    acr_macos_x64 --> dmg_x64
    acr_macos_arm64 --> dmg_arm64
    w64_meson --> zip_windows
    
    deb_package --> check_release
    dmg_x64 --> check_release
    dmg_arm64 --> check_release
    zip_windows --> check_release
    
    check_release --> github_release
```

**Sources:** [.github/workflows/ci.yml:1-317]()

### Build Job Details

| Job | Platform | Build System | radare2 Source | Output Format |
|-----|----------|--------------|----------------|---------------|
| `acr-linux-r2git` | Ubuntu 22.04 | ACR+QMake | Git (latest) | .deb package |
| `acr-linux` | Ubuntu 24.04 | ACR+QMake | Release 5.9.8 | .deb package |
| `acr-macos` | macOS (matrix) | ACR+QMake | Release 5.9.8 | .dmg bundle |
| `w64-meson` | Windows | Meson | Release 5.9.8 | .zip/.exe |
| `meson` | Ubuntu 22.04 | Meson | Git (latest) | Binary |

The CI system handles dependency installation, cross-platform compilation, and artifact generation automatically [.github/workflows/ci.yml:25-218]().

**Sources:** [.github/workflows/ci.yml:15-219]()

## Multi-Platform Support

### Platform-Specific Configuration

```mermaid
graph TD
    subgraph "Linux"
        linux_deps["Qt5/Qt6 + radare2<br/>via apt/pkg-config"]
        linux_build["QMake/Meson build"]
        linux_output["Binary + .deb packaging"]
    end
    
    subgraph "macOS"
        macos_deps["Qt via Homebrew<br/>radare2 .pkg installer"]
        macos_build["QMake + Bundle creation"]
        macos_output["iaito.app + .dmg"]
    end
    
    subgraph "Windows"
        windows_deps["Qt6 via jurplel/install-qt-action<br/>radare2 .zip download"]
        windows_build["Meson + MSVC toolchain"]
        windows_output["iaito.exe + dependencies"]
    end
    
    configure_detection["Platform Detection<br/>(configure script)"] --> linux_deps
    configure_detection --> macos_deps
    configure_detection --> windows_deps
```

### Build System Selection

The project provides multiple build system entry points:

- **Primary**: ACR configure + QMake for most platforms [Makefile:69-74]()
- **Alternative**: Direct Meson build for modern workflows [.github/workflows/ci.yml:169-174]()
- **Windows**: Batch scripts (`configure.bat`, `make.bat`) for MSVC [.github/workflows/ci.yml:202-207]()

**Sources:** [src/Iaito.pro:17-21](), [.github/workflows/ci.yml:108-131](), [Makefile:53-57]()

## Development Environment Setup

### Prerequisites

| Component | Version | Detection Method |
|-----------|---------|------------------|
| **radare2** | 5.9.8+ | `pkg-config r_core` |
| **Qt Framework** | 5.15+ or 6.0+ | `qmake`/`qmake6` in PATH |
| **C++ Compiler** | C++20 support | Auto-detected |
| **Build Tools** | make, ninja | Platform-dependent |

### Local Build Process

```mermaid
graph LR
    clone["git clone<br/>iaito repo"]
    configure_run["./configure<br/>(dependency check)"]
    make_build["make<br/>(build orchestration)"]
    
    subgraph "Configure Options"
        prefix["--prefix=/usr/local"]
        qmake6["--with-qmake6"]
        deps["Dependency validation"]
    end
    
    subgraph "Build Process"
        qmake_gen["QMake project generation"]
        compile["C++ compilation"]
        link["Qt/radare2 linking"]
    end
    
    clone --> configure_run
    configure_run --> prefix
    configure_run --> qmake6
    configure_run --> deps
    
    deps --> make_build
    make_build --> qmake_gen
    qmake_gen --> compile
    compile --> link
```

### Development Targets

The Makefile provides several development-oriented targets:

- **`make iaito`**: Standard debug build [Makefile:69-70]()
- **`make asan`**: Address Sanitizer build for debugging [Makefile:42-46]()
- **`make run`**: Execute with proper library paths [Makefile:115-116]()
- **`make indent`**: Code formatting with clang-format [Makefile:138-143]()
- **`make plugin`**: Build and install Core plugin [Makefile:36-40]()

**Sources:** [Makefile:24-144](), [src/Iaito.pro:9-10]()

### Version Management

Version information is centrally managed in the QMake project file and synchronized across build systems:

```cpp
IAITO_VERSION_MAJOR = 5
IAITO_VERSION_MINOR = 9  
IAITO_VERSION_PATCH = 9
```

The `autogen.sh` script coordinates version updates across multiple configuration files including the CI workflow and AppData metadata [autogen.sh:29-40]().

**Sources:** [src/Iaito.pro:5-7](), [autogen.sh:1-47]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [configure.bat](configure.bat)
- [make.bat](make.bat)
- [preconfigure.bat](preconfigure.bat)
- [scripts/deploy_translations.sh](scripts/deploy_translations.sh)
- [scripts/get_version.py](scripts/get_version.py)
- [scripts/meson_configure_qmake_in.py](scripts/meson_configure_qmake_in.py)
- [scripts/meson_parse_qmake.py](scripts/meson_parse_qmake.py)
- [scripts/release-notes.sh](scripts/release-notes.sh)
- [src/core/IaitoDescriptions.h](src/core/IaitoDescriptions.h)
- [src/lib_radare2.pri](src/lib_radare2.pri)
- [src/meson.build](src/meson.build)
- [src/meson_options.txt](src/meson_options.txt)

</details>



This document covers iaito's build configuration system, including its multiple build systems, dependency management, compilation options, and platform-specific configurations. The build system supports QMake, Meson, and Make-based workflows across Windows, macOS, and Linux platforms.

For information about the CI/CD pipeline and automated builds, see [CI/CD Pipeline](#4.2). For development environment setup, see [Getting Started](#5.1).

## Build System Architecture

iaito employs a multi-layered build system that supports both legacy QMake and modern Meson workflows, with platform-specific orchestration scripts.

### Build System Components

```mermaid
graph TD
    subgraph "Build Orchestration"
        Makefile["Makefile<br/>Primary Build Orchestration"]
        make_bat["make.bat<br/>Windows Meson Build"]
        configure_bat["configure.bat<br/>Windows QMake Setup"]
        preconfigure_bat["preconfigure.bat<br/>Windows Environment"]
    end
    
    subgraph "Build Systems"
        QMake["QMake Build System<br/>src/Iaito.pro"]
        Meson["Meson Build System<br/>src/meson.build"]
        lib_radare2_pri["lib_radare2.pri<br/>radare2 Linking"]
    end
    
    subgraph "Configuration Scripts"
        meson_parse["meson_parse_qmake.py<br/>QMake → Meson Bridge"]
        meson_configure["meson_configure_qmake_in.py<br/>Template Processing"]
        get_version["get_version.py<br/>Version Extraction"]
    end
    
    subgraph "Build Artifacts"
        Build_Dir["build/<br/>QMake Output"]
        Build_Platform["build_x64/<br/>Meson Output"]
        Binary["iaito(.exe)<br/>Final Executable"]
    end
    
    Makefile --> QMake
    make_bat --> Meson
    configure_bat --> QMake
    preconfigure_bat --> configure_bat
    
    QMake --> lib_radare2_pri
    Meson --> meson_parse
    Meson --> meson_configure
    
    meson_parse --> QMake
    get_version --> QMake
    get_version --> Meson
    
    QMake --> Build_Dir
    Meson --> Build_Platform
    Build_Dir --> Binary
    Build_Platform --> Binary
```

Sources: [Makefile:1-144](), [make.bat:1-31](), [configure.bat:1-38](), [src/meson.build:1-182](), [scripts/meson_parse_qmake.py:1-33]()

## Primary Build Systems

### QMake Build System

The QMake system serves as the legacy build configuration, with the main project file defining compilation targets and dependencies.

Key QMake configuration elements:
- **Source Definition**: `SOURCES`, `HEADERS`, `FORMS` variables in `Iaito.pro`
- **Qt Modules**: `QT` variable specifying required Qt components
- **Feature Flags**: `IAITO_ENABLE_PYTHON`, `IAITO_ENABLE_PYTHON_BINDINGS`
- **radare2 Integration**: Handled via `lib_radare2.pri` include file

```mermaid
graph LR
    subgraph "QMake Configuration Flow"
        Iaito_pro["src/Iaito.pro<br/>Main Project File"]
        lib_radare2_pri["src/lib_radare2.pri<br/>radare2 Linking"]
        IaitoConfig_h_in["src/IaitoConfig.h.in<br/>Version Template"]
        
        Iaito_pro --> lib_radare2_pri
        Iaito_pro --> IaitoConfig_h_in
        
        subgraph "Build Variables"
            QMAKE_FLAGS["QMAKE_FLAGS<br/>-config release<br/>PREFIX=$(PREFIX)"]
            WANT_PYTHON["WANT_PYTHON=1<br/>IAITO_ENABLE_PYTHON=true"]
            WANT_PYTHON_BINDINGS["WANT_PYTHON_BINDINGS=1<br/>IAITO_ENABLE_PYTHON_BINDINGS=true"]
        end
        
        QMAKE_FLAGS --> Iaito_pro
        WANT_PYTHON --> QMAKE_FLAGS
        WANT_PYTHON_BINDINGS --> QMAKE_FLAGS
    end
```

Sources: [Makefile:9-22](), [src/lib_radare2.pri:1-107]()

### Meson Build System

Meson serves as the primary modern build system, providing cross-platform compilation and dependency management.

Key Meson features:
- **Qt Integration**: Automatic Qt5/Qt6 detection via `qt_mod` import
- **Source Parsing**: Dynamic source extraction from QMake files using `meson_parse_qmake.py`
- **Dependency Resolution**: Automatic radare2 library detection and linking
- **Cross-compilation**: Windows-specific library paths and compiler flags

The Meson configuration automatically bridges to QMake by parsing the `Iaito.pro` file:

Sources: [src/meson.build:11-15,34-44](), [scripts/meson_parse_qmake.py:6-32]()

## Dependency Management

### radare2 Integration

iaito requires radare2 as its core analysis backend. The build system handles radare2 integration through multiple detection mechanisms:

```mermaid
graph TD
    subgraph "radare2 Detection Methods"
        pkgconfig["pkg-config Detection<br/>r_core.pc"]
        system_paths["System Paths<br/>/usr/lib, /usr/local/lib"]
        user_paths["User Paths<br/>$(HOME)/bin/prefix/radare2"]
        windows_paths["Windows Paths<br/>C:\\radare2\\lib"]
        subproject["Subproject Linking<br/>subprojects/radare2"]
    end
    
    subgraph "Library Selection Logic"
        USE_PKGCONFIG["USE_PKGCONFIG=1<br/>Prefer pkg-config"]
        DIRECT_LINKING["Direct Library Linking<br/>-lr_core -lr_anal etc"]
        INCLUDE_PATHS["Include Paths<br/>libr/ and libr/sdb/"]
    end
    
    pkgconfig --> USE_PKGCONFIG
    system_paths --> USE_PKGCONFIG
    user_paths --> USE_PKGCONFIG
    windows_paths --> DIRECT_LINKING
    subproject --> DIRECT_LINKING
    
    USE_PKGCONFIG --> INCLUDE_PATHS
    DIRECT_LINKING --> INCLUDE_PATHS
```

The radare2 library dependencies include core components:
- `r_core`: Main analysis engine
- `r_asm`: Disassembly engine  
- `r_anal`: Code analysis
- `r_bin`: Binary format parsing
- `r_debug`: Debugging support
- `r_io`: Input/output operations

Sources: [src/lib_radare2.pri:39-82](), [src/meson.build:82-112]()

### Qt Framework Integration

The build system supports both Qt5 and Qt6, with automatic module detection and MOC preprocessing.

Required Qt modules:
- **Core Modules**: `Core`, `Widgets`, `Gui`
- **Graphics**: `Svg`, `SvgWidgets` (Qt6 only)
- **Network**: For web-based functionality
- **Additional**: Platform-specific modules

Sources: [src/meson.build:11-19,114-119]()

## Configuration Options and Feature Flags

### Build-time Features

The build system supports several optional features controlled through preprocessor definitions:

| Feature Flag | Purpose | Default |
|-------------|---------|---------|
| `IAITO_ENABLE_PYTHON` | Python scripting support | Disabled |
| `IAITO_ENABLE_PYTHON_BINDINGS` | Python API bindings | Disabled |
| `IAITO_SOURCE_BUILD` | Source build indicator | Enabled |
| `_WINDOWS` | Windows-specific code | Platform-dependent |

### Version Configuration

Version information is extracted from the QMake project file and injected into the build:

```mermaid
graph LR
    subgraph "Version Management"
        Iaito_pro["Iaito.pro<br/>IAITO_VERSION_MAJOR/MINOR/PATCH"]
        get_version_py["get_version.py<br/>Version Extraction"]
        IaitoConfig_h_in["IaitoConfig.h.in<br/>Template File"]
        IaitoConfig_h["IaitoConfig.h<br/>Generated Header"]
        
        Iaito_pro --> get_version_py
        get_version_py --> IaitoConfig_h_in
        IaitoConfig_h_in --> IaitoConfig_h
    end
```

Sources: [scripts/get_version.py:1-24](), [src/meson.build:42-53]()

## Platform-Specific Configuration

### Windows Build Configuration

Windows builds use specialized batch scripts and require additional setup:

**Preconfiguration** (`preconfigure.bat`):
- Downloads radare2 binary releases
- Sets up Visual Studio environment
- Configures platform-specific paths

**Configuration** (`configure.bat`):
- Clones translation repository
- Processes translation files with `lrelease`
- Invokes QMake with Windows-specific flags

**Build Execution** (`make.bat`):
- Uses Meson for compilation
- Handles Qt deployment with `windeployqt`
- Creates release packages

### macOS and Linux Configuration

Unix-like platforms use the main `Makefile` with platform detection:

```mermaid
graph TD
    subgraph "Platform Detection"
        uname["$(shell uname)<br/>Platform Detection"]
        darwin_check["Darwin Detection<br/>macOS Specific"]
        linux_check["Default Unix<br/>Linux/BSD"]
    end
    
    subgraph "Platform Configuration"
        BIN_darwin["BIN=build/iaito.app/Contents/MacOS/iaito"]
        BIN_linux["BIN=build/iaito"]
        R2PREFIX_darwin["R2PREFIX=/usr/local"]
        R2PREFIX_linux["R2PREFIX=/usr"]
    end
    
    uname --> darwin_check
    uname --> linux_check
    darwin_check --> BIN_darwin
    darwin_check --> R2PREFIX_darwin
    linux_check --> BIN_linux
    linux_check --> R2PREFIX_linux
```

Sources: [Makefile:3-7](), [src/lib_radare2.pri:31-62]()

## Build Targets and Workflows

### Primary Build Targets

The `Makefile` defines several key build targets:

| Target | Purpose | Dependencies |
|--------|---------|-------------|
| `all` / `iaito` | Build main executable | `build` target |
| `build` | Create build directory and run QMake | QMake project files |
| `install` | System installation | Built executable |
| `user-install` | User-local installation | Built executable |
| `clean` | Remove build artifacts | None |
| `plugin` | Build radare2 plugin | Built executable |

### Specialized Targets

**Development Targets**:
- `reset`: Remove configuration files
- `asan`: Address sanitizer build
- `run`: Execute with proper library paths
- `gdb` / `lldb`: Debug execution

**Distribution Targets**:
- `dist`: Platform-specific packaging
- `install-translations`: Translation deployment

Sources: [Makefile:24-143]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)
- [dist/MacOSBundlePython.cmake.in](dist/MacOSBundlePython.cmake.in)
- [dist/MacOSSetupBundle.cmake.in](dist/MacOSSetupBundle.cmake.in)
- [src/Iaito.pro](src/Iaito.pro)
- [src/org.radare.iaito.appdata.xml](src/org.radare.iaito.appdata.xml)
- [src/plugins/sample-cpp/IaitoSamplePlugin.h](src/plugins/sample-cpp/IaitoSamplePlugin.h)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for iaito, including the GitHub Actions workflows, build matrix, packaging systems, and release automation. For information about the local build configuration and development setup, see [Build Configuration](#4.1).

The CI/CD pipeline ensures iaito builds correctly across multiple platforms, maintains code quality standards, and automates the release process for distributing binaries to end users.

## Overview

The iaito CI/CD pipeline is implemented using GitHub Actions and consists of multiple build jobs that target different platforms and build systems. The pipeline automatically triggers on pushes to the master branch and pull requests, performing comprehensive testing and artifact generation.

## Workflow Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        Push["Push to master"]
        PR["Pull Request"]
    end
    
    subgraph "Build Jobs"
        LinuxGit["acr-linux-r2git<br/>Ubuntu 22.04<br/>Git r2"]
        LinuxStable["acr-linux<br/>Ubuntu 24.04<br/>Stable r2"]
        IndentCheck["indent-check<br/>Code formatting<br/>clang-format-18"]
        MacOSBuilds["acr-macos<br/>x64 + arm64<br/>macOS 13/latest"]
        MesonBuild["meson<br/>Ubuntu 22.04<br/>Meson build system"]
        WindowsBuild["w64-meson<br/>Windows latest<br/>MSVC + Qt6"]
    end
    
    subgraph "Packaging"
        DebPkg["Debian packages<br/>.deb"]
        DmgPkg["macOS bundles<br/>.dmg"]
        ZipPkg["Windows archives<br/>.zip + .exe"]
    end
    
    subgraph "Release Process"
        CheckRelease["check_release<br/>Tag detection"]
        CreateRelease["release<br/>GitHub release<br/>Asset upload"]
    end
    
    Push --> LinuxGit
    Push --> LinuxStable
    Push --> IndentCheck
    Push --> MacOSBuilds
    Push --> MesonBuild
    Push --> WindowsBuild
    PR --> LinuxGit
    PR --> LinuxStable
    PR --> IndentCheck
    PR --> MacOSBuilds
    PR --> MesonBuild
    PR --> WindowsBuild
    
    LinuxGit --> DebPkg
    LinuxStable --> DebPkg
    MacOSBuilds --> DmgPkg
    WindowsBuild --> ZipPkg
    
    LinuxStable --> CheckRelease
    MacOSBuilds --> CheckRelease
    WindowsBuild --> CheckRelease
    CheckRelease --> CreateRelease
```

Sources: [.github/workflows/ci.yml:1-317]()

## Build Matrix

The CI pipeline employs a comprehensive build matrix covering multiple operating systems, architectures, and build configurations:

```mermaid
graph TD
    subgraph "Linux Builds"
        L1["Ubuntu 22.04<br/>ACR + Git r2<br/>Qt5"]
        L2["Ubuntu 24.04<br/>ACR + Stable r2<br/>Qt5"]
        L3["Ubuntu 22.04<br/>Meson<br/>Qt5"]
        L4["Ubuntu 24.04<br/>Indent Check<br/>clang-format-18"]
    end
    
    subgraph "macOS Builds"
        M1["macOS 13<br/>x64 architecture<br/>Qt5"]
        M2["macOS latest<br/>arm64 architecture<br/>Qt5"]
    end
    
    subgraph "Windows Builds"
        W1["Windows latest<br/>x64 MSVC<br/>Qt6 + Meson"]
    end
    
    subgraph "Build Systems"
        ACR["ACR (AutoConf Replacement)<br/>configure + make"]
        Meson["Meson + Ninja<br/>Modern build system"]
    end
    
    subgraph "Dependencies"
        R2Git["radare2 Git<br/>Latest development"]
        R2Stable["radare2 Stable<br/>Release 5.9.8"]
        Qt5["Qt5 Framework<br/>Stable UI toolkit"]
        Qt6["Qt6 Framework<br/>Modern UI toolkit"]
    end
    
    L1 --> ACR
    L1 --> R2Git
    L1 --> Qt5
    
    L2 --> ACR
    L2 --> R2Stable
    L2 --> Qt5
    
    L3 --> Meson
    L3 --> R2Git
    L3 --> Qt5
    
    M1 --> ACR
    M1 --> R2Stable
    M1 --> Qt5
    
    M2 --> ACR
    M2 --> R2Stable
    M2 --> Qt5
    
    W1 --> Meson
    W1 --> R2Stable
    W1 --> Qt6
```

Sources: [.github/workflows/ci.yml:15-218]()

## Build Job Details

### Linux ACR Builds

The primary Linux builds use the ACR (AutoConf Replacement) build system with traditional make:

| Job | OS | radare2 Source | Key Features |
|-----|----|--------------|-----------| 
| `acr-linux-r2git` | Ubuntu 22.04 | Git HEAD | Development testing |
| `acr-linux` | Ubuntu 24.04 | Release 5.9.8 | Production build |

Both jobs install Qt5 development packages, configure with `./configure --prefix=/usr`, build with `make -j4`, and generate Debian packages.

Sources: [.github/workflows/ci.yml:15-87]()

### macOS Universal Builds  

The macOS builds target both Intel and Apple Silicon architectures:

```mermaid
graph LR
    subgraph "macOS Build Matrix"
        Strategy["Matrix Strategy<br/>fail-fast: false"]
        
        subgraph "Configurations"
            X64["x64 + macOS 13<br/>Intel Macs"]
            ARM64["arm64 + macOS latest<br/>Apple Silicon"]
        end
        
        subgraph "Build Process"
            Deps["brew install qt@5<br/>pip3 install meson ninja"]
            R2Install["Download r2 .pkg<br/>sudo installer"]
            ExtraDeps["make -C dist/macos extra<br/>Additional dependencies"]
            Build["./configure<br/>make -C dist/macos app"]
            Package["make -C dist/macos dmg"]
        end
    end
    
    Strategy --> X64
    Strategy --> ARM64
    X64 --> Deps
    ARM64 --> Deps
    Deps --> R2Install
    R2Install --> ExtraDeps
    ExtraDeps --> Build
    Build --> Package
```

Sources: [.github/workflows/ci.yml:88-131]()

### Windows MSVC Build

The Windows build uses the modern Meson build system with Qt6:

- **Platform**: Windows latest with MSVC x64 toolchain
- **Qt Version**: Qt 6.8.* via `jurplel/install-qt-action`
- **Build Tools**: Meson + Ninja via pip
- **radare2**: Downloaded as zip archive from GitHub releases
- **Configuration**: `configure.bat` followed by `make.bat -Dwith_qt6=true`

Sources: [.github/workflows/ci.yml:175-218]()

## Code Quality Checks

### Formatting Validation

The `indent-check` job enforces consistent code formatting using clang-format-18:

```mermaid
graph TD
    IndentJob["indent-check Job<br/>Ubuntu 24.04"]
    ClangInstall["Install clang-format-18<br/>sudo apt-get install"]
    Configure["./configure --prefix=/usr"]
    FormatCheck["make indent<br/>git diff --exit-code"]
    
    IndentJob --> ClangInstall
    ClangInstall --> Configure  
    Configure --> FormatCheck
    
    subgraph "Validation"
        Success["Exit 0<br/>No formatting changes"]
        Failure["Exit 1<br/>Code needs formatting"]
    end
    
    FormatCheck --> Success
    FormatCheck --> Failure
```

The job continues on error (`continue-on-error: true`) to avoid blocking other builds when formatting issues are detected.

Sources: [.github/workflows/ci.yml:37-58]()

## Packaging Systems

### Debian Package Generation

Linux builds generate `.deb` packages using the packaging scripts in `dist/debian/`:

- **Build Command**: `make -C dist/debian`
- **Artifact Name**: `iaito-amd64.deb`  
- **Package Path**: `dist/debian/*/*.deb`

### macOS DMG Creation

macOS builds create disk image bundles:

- **Build Process**: Custom scripts in `dist/macos/`
- **Extra Dependencies**: Downloaded via `make -C dist/macos extra`
- **Final Command**: `make -C dist/macos dmg`
- **Artifacts**: `iaito-x64.dmg`, `iaito-arm64.dmg`

### Windows Archive Distribution

Windows builds generate both executable and zip archives:

- **Standalone Executable**: `iaito.exe`
- **Full Archive**: `iaito.zip` with all dependencies
- **Compression**: 7zip (`7z a -r iaito.zip iaito`)

Sources: [.github/workflows/ci.yml:84-87, 127-131, 209-218]()

## Release Automation

The release process automatically triggers when version tags are pushed to the master branch:

```mermaid
graph TD
    subgraph "Release Detection" 
        TagPush["Push to master<br/>with version tag"]
        CheckJob["check_release Job"]
        TagDetect["git describe --exact-match<br/>--tags $GITHUB_SHA"]
        VersionCheck["Tag matches /^[0-9]+\.[0-9]+/"]
    end
    
    subgraph "Release Creation"
        DownloadArtifacts["Download all build artifacts"]
        ReleaseNotes["Generate release notes<br/>./scripts/release-notes.sh"]
        CreateRelease["actions/create-release@v1"]
        UploadAssets["Upload platform artifacts"]
    end
    
    subgraph "Distributed Assets"
        LinuxDeb["iaito_VERSION_amd64.deb"]
        MacX64["iaito_VERSION_x64.dmg"]
        MacARM["iaito_VERSION_arm64.dmg"]  
        WinZip["iaito-VERSION-w64.zip"]
        WinExe["iaito-VERSION.exe"]
    end
    
    TagPush --> CheckJob
    CheckJob --> TagDetect
    TagDetect --> VersionCheck
    VersionCheck --> DownloadArtifacts
    DownloadArtifacts --> ReleaseNotes
    ReleaseNotes --> CreateRelease
    CreateRelease --> UploadAssets
    
    UploadAssets --> LinuxDeb
    UploadAssets --> MacX64
    UploadAssets --> MacARM
    UploadAssets --> WinZip
    UploadAssets --> WinExe
```

The release job depends on successful completion of `acr-linux`, `acr-macos`, and `w64-meson` builds, ensuring all platforms are validated before release.

Sources: [.github/workflows/ci.yml:220-316]()

## Environment Configuration

### Dependency Management

Each platform manages dependencies differently:

| Platform | Package Manager | Key Dependencies |
|----------|----------------|------------------|
| Linux | apt-get | `libgraphviz-dev`, `mesa-common-dev`, `ninja-build`, Qt5 packages |
| macOS | Homebrew | `qt@5`, Python packages via pip3 |
| Windows | Direct download | Qt via GitHub Action, radare2 zip archive |

### radare2 Integration

The pipeline supports both stable and development versions of radare2:

- **Stable Version**: Defined by `R2V` environment variable (currently 5.9.8)
- **Git Version**: Clone with `--depth=1` for faster builds
- **Installation**: Platform-specific (.deb, .pkg, .zip archives)

Sources: [.github/workflows/ci.yml:3-4, 25-30, 51-54, 73-77, 109-117, 153-154, 193-199]()

## Build System Integration

The CI pipeline integrates with multiple build systems defined in the codebase:

### ACR Configuration System

Uses the AutoConf Replacement system:
- **Configuration**: `./configure` script with options
- **Generated Files**: `config.mk` with build variables  
- **Source**: ACR templates in `configure.acr`

### Meson Modern Build

Alternative build system for newer environments:
- **Setup**: `meson setup build src`
- **Compilation**: `ninja -C build -j4`
- **Qt6 Support**: `-Dwith_qt6=true` option

Sources: [configure:1-537](), [configure.acr:1-45](), [.github/workflows/ci.yml:167-174, 200-207]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



This document provides essential information for developers working on iaito, covering the application architecture, key extension points, and development workflows. It focuses on the core codebase structure and how to extend iaito's functionality through its widget system and plugin architecture.

For information about building iaito from source, see [Getting Started](#5.1). For plugin development specifically, see [Plugin Development](#5.2).

## Application Architecture Overview

Iaito follows a Qt-based dock widget architecture with a central main window coordinating multiple specialized views. The application is structured around a core abstraction layer that interfaces with radare2, providing a clean separation between the GUI and the analysis backend.

### Core Application Structure

```mermaid
graph TD
    subgraph "Application Layer"
        MW["MainWindow"] --> IU["initUI()"]
        MW --> IT["initToolBar()"]
        MW --> ID["initDocks()"]
    end
    
    subgraph "Core Integration"
        IC["IaitoCore"] --> R2["radare2 Backend"]
        CFG["Configuration"] --> IC
        IOMC["IOModesController"] --> IC
    end
    
    subgraph "Widget Hierarchy"
        IDW["IaitoDockWidget"] --> MDW["MemoryDockWidget"]
        IDW --> LDW["ListDockWidget"]
        IDW --> ADW["AddressableDockWidget"]
        
        MDW --> DW["DisassemblyWidget"]
        MDW --> HW["HexdumpWidget"] 
        MDW --> GW["GraphWidget"]
        MDW --> DCW["DecompilerWidget"]
        
        LDW --> FW["FunctionsWidget"]
        LDW --> SW["StringsWidget"]
        LDW --> SecW["SectionsWidget"]
    end
    
    subgraph "User Interface"
        MW --> IDW
        MW --> ON["Omnibar"]
        MW --> VN["VisualNavbar"]
        MW --> PI["ProgressIndicator"]
    end
    
    MW --> IC
    MW --> CFG
    MW --> IOMC
```

**Sources:** [src/core/MainWindow.cpp:138-310](), [src/core/MainWindow.h:66-357]()

### Widget System Architecture

The widget system forms the foundation of iaito's extensible interface. All widgets inherit from `IaitoDockWidget`, with specialized base classes for different widget types.

```mermaid
graph TD
    subgraph "Widget Base Classes"
        IaitoDockWidget["IaitoDockWidget<br/>Base dock widget class"]
        
        IaitoDockWidget --> MemoryDockWidget["MemoryDockWidget<br/>Memory-aware widgets"]
        IaitoDockWidget --> ListDockWidget["ListDockWidget<br/>List-based widgets"] 
        IaitoDockWidget --> AddressableDockWidget["AddressableDockWidget<br/>Address-navigable widgets"]
    end
    
    subgraph "Memory Visualization Widgets"
        MemoryDockWidget --> DisassemblyWidget["DisassemblyWidget<br/>Assembly code view"]
        MemoryDockWidget --> HexdumpWidget["HexdumpWidget<br/>Hex memory view"]
        MemoryDockWidget --> GraphWidget["GraphWidget<br/>Control flow graphs"]
        MemoryDockWidget --> DecompilerWidget["DecompilerWidget<br/>Decompiled code view"]
    end
    
    subgraph "Analysis Widgets"
        ListDockWidget --> FunctionsWidget["FunctionsWidget<br/>Function list"]
        ListDockWidget --> StringsWidget["StringsWidget<br/>String table"]
        ListDockWidget --> SectionsWidget["SectionsWidget<br/>Binary sections"]
        ListDockWidget --> ImportsWidget["ImportsWidget<br/>Import table"]
        ListDockWidget --> ExportsWidget["ExportsWidget<br/>Export table"]
    end
    
    subgraph "Widget Factory System"
        MainWindow --> WTCM["widgetTypeToConstructorMap<br/>Widget type registry"]
        WTCM --> GNI["getNewInstance<T>()"]
    end
```

**Sources:** [src/core/MainWindow.cpp:121-125](), [src/core/MainWindow.cpp:174-179](), [src/core/MainWindow.h:253-293]()

## Core Development Concepts

### MainWindow Coordination

The `MainWindow` class serves as the central coordinator for the application, managing widget lifecycle, UI state, and communication between components.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `initUI()` | UI initialization | Setup menus, shortcuts, plugin integration |
| `initDocks()` | Dock widget setup | Create and configure all dock widgets |
| `addWidget()` | Widget registration | Register widgets with the main window |
| `addExtraWidget()` | Dynamic widget creation | Add transient memory widgets |

The widget factory system allows dynamic creation of memory widgets:

```mermaid
graph LR
    subgraph "Widget Factory Pattern"
        Request["Widget Creation Request"] --> WTCM["widgetTypeToConstructorMap"]
        WTCM --> Constructor["Widget Constructor"]
        Constructor --> Instance["Widget Instance"]
        Instance --> Registration["addWidget()"]
        Registration --> Docking["dockOnMainArea()"]
    end
```

**Sources:** [src/core/MainWindow.cpp:541-548](), [src/core/MainWindow.cpp:350-351]()

### Context Menu System

The context menu system provides extensible right-click functionality across different widget types. The `DisassemblyContextMenu` demonstrates the pattern for context-sensitive actions.

```mermaid
graph TD
    subgraph "Context Menu Architecture"
        DCM["DisassemblyContextMenu"] --> Actions["QAction Objects"]
        DCM --> Slots["Action Handlers"]
        DCM --> Setup["aboutToShowSlot()"]
        
        Actions --> EditActions["Edit Actions<br/>actionEditInstruction<br/>actionNopInstruction<br/>actionJmpReverse"]
        Actions --> NavActions["Navigation Actions<br/>actionXRefs<br/>actionRename<br/>actionAddComment"]
        Actions --> DebugActions["Debug Actions<br/>actionAddBreakpoint<br/>actionContinueUntil<br/>actionSetPC"]
    end
    
    subgraph "Extension Points"
        PluginMenu["pluginMenu"] --> PluginActions["Plugin Actions"]
        ShowInSubmenu["showInSubmenu"] --> MemoryWidgets["Memory Widget Actions"]
    end
    
    DCM --> PluginMenu
    DCM --> ShowInSubmenu
```

**Sources:** [src/menus/DisassemblyContextMenu.cpp:23-228](), [src/menus/DisassemblyContextMenu.h:12-300]()

### Core Backend Integration

The `IaitoCore` class provides the abstraction layer between the GUI and radare2, handling command execution, state management, and thread safety.

```mermaid
graph TD
    subgraph "IaitoCore Interface"
        IC["IaitoCore"] --> CommandExec["Command Execution<br/>cmd() cmdj() cmdRaw()"]
        IC --> AsyncTasks["Async Tasks<br/>asyncCmd() R2Task"]
        IC --> StateManagement["State Management<br/>seek() updateSeek()"]
        IC --> ConfigManagement["Configuration<br/>getConfig() setConfig()"]
    end
    
    subgraph "Backend Communication"
        CommandExec --> R2Backend["radare2 Backend"]
        AsyncTasks --> TaskManager["AsyncTaskManager"]
        StateManagement --> SignalSystem["Qt Signal System<br/>refreshAll seekChanged"]
    end
    
    subgraph "GUI Integration"
        SignalSystem --> WidgetRefresh["Widget Refresh"]
        TaskManager --> ProgressIndicator["ProgressIndicator"]
    end
```

**Sources:** [src/core/MainWindow.cpp:140](), [src/core/MainWindow.cpp:219-234]()

## Extension Points

### Adding New Widget Types

New widgets should inherit from the appropriate base class and follow the established patterns:

1. **Memory Widgets**: Inherit from `MemoryDockWidget` for address-synchronized views
2. **List Widgets**: Inherit from `ListDockWidget` for tabular data
3. **Addressable Widgets**: Inherit from `AddressableDockWidget` for address navigation

The widget registration process involves:

```mermaid
graph LR
    subgraph "Widget Registration Flow"
        Create["Create Widget Instance"] --> Register["addWidget()"]
        Register --> DockArea["addDockWidget()"]
        DockArea --> MenuEntry["Add to UI Menu"]
        MenuEntry --> ToggleAction["toggleViewAction()"]
    end
```

**Sources:** [src/core/MainWindow.cpp:487-492](), [src/core/MainWindow.cpp:451-463]()

### Plugin Integration

Plugins integrate through the `MainWindow::addPluginDockWidget()` method and context menu extensions:

| Extension Point | Purpose | Implementation |
|----------------|---------|----------------|
| `addPluginDockWidget()` | Add plugin widgets | Register dock widget with plugins menu |
| `getContextMenuExtensions()` | Extend context menus | Add actions to disassembly/addressable menus |
| `getMenuByType()` | Access main menus | Add actions to File, Edit, View, etc. menus |

**Sources:** [src/core/MainWindow.cpp:572-578](), [src/core/MainWindow.cpp:138-145](), [src/core/MainWindow.cpp:550-570]()

### Configuration System

The `Configuration` class manages application settings and provides reactive updates:

```mermaid
graph TD
    subgraph "Configuration Management"
        Config["Configuration"] --> Settings["QSettings"]
        Config --> Signals["Configuration Signals<br/>colorsUpdated<br/>interfaceThemeChanged"]
        Config --> Methods["Config Methods<br/>getConfigBool()<br/>setConfig()"]
    end
    
    subgraph "UI Integration"
        Signals --> WidgetUpdates["Widget Updates"]
        Signals --> ThemeChanges["Theme Changes"]
        Methods --> UserPrefs["User Preferences"]
    end
```

**Sources:** [src/core/MainWindow.cpp:389-394](), [src/core/MainWindow.cpp:144]()

## Development Workflow

### Build System Integration

Iaito supports multiple build systems with the primary focus on Meson:

| Build System | Purpose | Key Files |
|-------------|---------|-----------|
| Meson | Primary build system | `meson.build` files |
| CMake | macOS bundling | `CMakeLists.txt` |
| Makefile | Build orchestration | `Makefile` |

**Sources:** [README.md:49-90]()

### UI Layout System

The layout system manages dock widget arrangements and supports saving/loading configurations:

```mermaid
graph TD
    subgraph "Layout Management"
        LayoutSystem["Layout System"] --> SaveLayout["saveNamedLayout()"]
        LayoutSystem --> LoadLayout["setViewLayout()"]
        LayoutSystem --> DefaultLayouts["Default Layouts<br/>LAYOUT_DEFAULT<br/>LAYOUT_DEBUG"]
    end
    
    subgraph "Layout Storage"
        SaveLayout --> QSettings["QSettings"]
        LoadLayout --> QSettings
        DefaultLayouts --> RestoreDocks["restoreDocks()"]
    end
```

**Sources:** [src/core/MainWindow.cpp:932-993](), [src/core/MainWindow.cpp:894-896]()

### Memory Widget Synchronization

Memory widgets can be synchronized to show the same address across different views:

```mermaid
graph TD
    subgraph "Memory Widget Sync"
        MemoryWidget["MemoryDockWidget"] --> Seekable["IaitoSeekable"]
        Seekable --> SeekSignals["seekableSeekChanged"]
        SeekSignals --> OtherWidgets["Synchronized Widgets"]
        SeekSignals --> StatusBar["updateStatusBar()"]
    end
    
    subgraph "Widget Types"
        DisassemblyWidget --> Seekable
        HexdumpWidget --> Seekable
        GraphWidget --> Seekable
        DecompilerWidget --> Seekable
    end
```

**Sources:** [src/core/MainWindow.cpp:743-764](), [src/core/MainWindow.cpp:127-134]()

This architecture provides a solid foundation for extending iaito with new functionality while maintaining consistency with the existing codebase patterns and Qt best practices.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [autogen.sh](autogen.sh)
- [configure](configure)
- [configure.acr](configure.acr)
- [src/Iaito.pro](src/Iaito.pro)
- [src/org.radare.iaito.appdata.xml](src/org.radare.iaito.appdata.xml)
- [src/plugins/sample-cpp/IaitoSamplePlugin.h](src/plugins/sample-cpp/IaitoSamplePlugin.h)

</details>



This document covers the essential steps for setting up iaito development environment, building from source, and verifying your installation. This includes dependency management, build configuration, and basic development workflow setup.

For information about the overall architecture and core components, see [Architecture](#2). For details about plugin development specifically, see [Plugin Development](#5.2).

## Installation Options

iaito can be obtained through several methods, each suited for different use cases and platforms.

### Prebuilt Binaries

The simplest approach is using official releases or package managers:

| Method | Platform | Command |
|--------|----------|---------|
| Flatpak | Linux/WSL | `flatpak install flathub org.radare.iaito` |
| GitHub Releases | All | Download from releases page |
| Package Managers | Various | Check [Repology](https://repology.org/project/iaito/versions) |

Sources: [README.md:30-48](), [src/org.radare.iaito.appdata.xml:1-203]()

### Source Build Requirements

Building from source provides the most flexibility and is required for development work.

```mermaid
graph TD
    subgraph "Build Dependencies"
        R2["radare2"] --> PKG["pkg-config"]
        QT["Qt5/Qt6"] --> QMAKE["qmake/qmake6"]
        BUILD["Build Tools"] --> GCC["GCC/Clang"]
        BUILD --> MAKE["Make"]
        BUILD --> NINJA["Ninja (optional)"]
    end
    
    subgraph "Configuration System"
        ACR["ACR (configure)"] --> CONFIG["config.mk"]
        QMAKE --> PRO["Iaito.pro"]
    end
    
    subgraph "Output"
        CONFIG --> IAITO["iaito executable"]
        PRO --> IAITO
    end
    
    R2 --> IAITO
    QT --> IAITO
```

**Dependencies and Build Chain**

Sources: [README.md:51-77](), [configure.acr:1-45](), [.github/workflows/ci.yml:26-28]()

## Platform-Specific Dependencies

### Ubuntu/Debian
```bash
sudo apt install qttools5-dev qttools5-dev-tools qtbase5-dev qtchooser \
                 qt5-qmake qtbase5-dev-tools libqt5svg5-dev make \
                 pkg-config build-essential

# For Qt6
sudo apt install qt6-svg-dev
```

### macOS
```bash
brew install qt@5
echo 'export PATH="/opt/homebrew/opt/qt@5/bin:$PATH"' >> ~/.profile
```

### Windows
The CI configuration shows Windows builds use MSVC toolchain with Qt6 installed via `jurplel/install-qt-action`.

Sources: [.github/workflows/ci.yml:69-77](), [.github/workflows/ci.yml:109-117](), [.github/workflows/ci.yml:186-192]()

## radare2 Installation

iaito requires radare2 as its backend engine. Install it before building iaito:

```bash
git clone https://github.com/radareorg/radare2
radare2/sys/install.sh
```

The configure script verifies radare2 installation by checking for the `r2` command and `r_core` pkg-config module.

```mermaid
graph LR
    subgraph "radare2 Detection"
        R2CMD["r2 command"] --> FOUND{Found?}
        FOUND -->|Yes| PKGCFG["pkg-config r_core"]
        FOUND -->|No| ERROR["Configuration Error"]
        PKGCFG --> CFLAGS["R2_CFLAGS"]
        PKGCFG --> LDFLAGS["R2_LDFLAGS"]
    end
    
    subgraph "iaito Build"
        CFLAGS --> COMPILE["Compilation"]
        LDFLAGS --> LINK["Linking"]
        COMPILE --> IAITO["iaito"]
        LINK --> IAITO
    end
```

**radare2 Integration Detection Process**

Sources: [configure:376-403](), [configure.acr:8-9](), [README.md:55-57]()

## Build Configuration

The build system uses ACR (AutoConf Replacement) for configuration and supports both qmake and meson build systems.

### Configuration Process

```bash
./configure [options]
```

Key configuration options:

| Option | Purpose | Default |
|--------|---------|---------|
| `--prefix=DIR` | Installation prefix | `/usr/local` |
| `--with-qmake6` | Use qmake6 instead of qmake | `false` |

The configure script performs these checks:

```mermaid
sequenceDiagram
    participant User
    participant Configure
    participant System
    
    User->>Configure: ./configure
    Configure->>System: Check C++ compiler
    Configure->>System: Check pkg-config
    Configure->>System: Check radare2 (r2 command)
    Configure->>System: Check r_core pkg-config
    Configure->>System: Check qmake/qmake6
    Configure->>Configure: Generate config.mk
    Configure->>User: Configuration complete
```

**Configuration Workflow**

Sources: [configure:292-537](), [configure.acr:5-44]()

## Building from Source

### Standard Build Process

```bash
# Configuration
./configure

# Build
make

# Run without installation
make run

# Install to system
make install
```

### Build System Architecture

The project supports multiple build approaches:

```mermaid
graph TD
    subgraph "Build Systems"
        CONFIGURE["./configure"] --> CONFIGMK["config.mk"]
        CONFIGMK --> MAKE["make"]
        
        MESON["meson"] --> NINJA["ninja"]
        QMAKE["qmake"] --> MAKEQT["make (Qt)"]
    end
    
    subgraph "Qt Project"
        PRO["src/Iaito.pro"] --> QMAKE
        PRO --> SOURCES["Source Files"]
        PRO --> HEADERS["Header Files"]
        PRO --> FORMS["UI Forms"]
    end
    
    subgraph "Output"
        MAKE --> EXECUTABLE["iaito"]
        NINJA --> EXECUTABLE
        MAKEQT --> EXECUTABLE
    end
```

**Multi-Build System Support**

Sources: [README.md:78-91](), [src/Iaito.pro:1-783](), [.github/workflows/ci.yml:132-174]()

### Advanced Build Options

#### Plugin Build
```bash
make plugin
```

This builds iaito as an r2 plugin that can be launched from within radare2:
```bash
r2 /bin/ls
> iaito
```

#### Translation Support
```bash
# Install translations
git clone https://github.com/radareorg/iaito-translations.git
cd iaito-translations
make user-install

# Or via project makefile
make user-install-translations  # User installation
make install-translations      # System installation
```

Sources: [README.md:92-128](), [src/Iaito.pro:108-129]()

## Development Environment Setup

### Project Structure Overview

```mermaid
graph TD
    subgraph "Source Organization"
        SRC["src/"] --> CORE["core/"]
        SRC --> WIDGETS["widgets/"]
        SRC --> DIALOGS["dialogs/"]
        SRC --> COMMON["common/"]
        SRC --> MENUS["menus/"]
        SRC --> PLUGINS["plugins/"]
        
        CORE --> IAITO["Iaito.cpp"]
        CORE --> MAINWINDOW["MainWindow.cpp"]
        
        WIDGETS --> DISASM["DisassemblyWidget"]
        WIDGETS --> HEXDUMP["HexdumpWidget"]
        WIDGETS --> GRAPH["GraphWidget"]
    end
    
    subgraph "Build Configuration"
        IAITOPRO["Iaito.pro"] --> SOURCES["SOURCES +="]
        IAITOPRO --> HEADERS["HEADERS +="]
        IAITOPRO --> FORMS["FORMS +="]
    end
    
    subgraph "Configuration Files"
        CONFIGURE["configure.acr"] --> CONFIGSH["configure"]
        CONFIGSH --> CONFIGMK["config.mk"]
    end
```

**Project Source Structure**

Sources: [src/Iaito.pro:317-479](), [src/Iaito.pro:484-659]()

### Qt Development Setup

The project uses Qt5/Qt6 with these key modules:

| Module | Purpose | Usage |
|--------|---------|-------|
| `QtCore` | Core functionality | Base Qt features |
| `QtGui` | GUI components | Basic UI elements |
| `QtWidgets` | Widget toolkit | Main UI framework |
| `QtSvg` | SVG support | Icons and graphics |
| `QtNetwork` | Networking | Update checking |

### Compiler Configuration

Key compiler settings from the project file:

```cpp
CONFIG += c++20
QMAKE_CXXFLAGS += -std=c++20
```

Debug builds include:
```cpp
QMAKE_CXXFLAGS += -g -O0
```

Sources: [src/Iaito.pro:9-10](), [src/Iaito.pro:30](), [src/Iaito.pro:46-50]()

## Verification and Testing

### Basic Functionality Check

After building, verify the installation:

1. **Command-line test**:
   ```bash
   ./iaito --help
   ./iaito --version
   ```

2. **GUI test**:
   ```bash
   ./iaito /bin/ls  # Open a binary file
   ```

3. **Plugin integration test**:
   ```bash
   r2 /bin/ls
   > iaito  # Should launch GUI
   ```

### Development Verification

For development setups, ensure all core components compile:

```bash
# Clean build test
make clean
make -j4

# Plugin build test  
make plugin

# Run basic functionality
make run
```

Sources: [README.md:82-84](), [README.md:103-106](), [.github/workflows/ci.yml:31-34]()

## Common Build Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|---------|
| "Cannot find r2" | radare2 not installed | Install radare2 first |
| "Missing qmake" | Qt not in PATH | Install Qt development tools |
| "r_core not found" | pkg-config issue | Verify radare2 installation |
| "Permission denied" | Installation prefix | Use `--prefix=$HOME/.local` |

The CI configuration provides platform-specific build examples that can help troubleshoot issues.

Sources: [configure:397-403](), [configure:440-481](), [.github/workflows/ci.yml:15-174]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/lib_radare2.pri](src/lib_radare2.pri)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



This document covers the development of plugins for iaito, including the plugin architecture, available extension points, and integration mechanisms. Plugins allow developers to extend iaito's functionality by adding custom dock widgets, context menu actions, and toolbar integrations.

For information about building iaito from source, see [Getting Started](#5.1). For details about the core architecture that plugins integrate with, see [Application Core](#2.1).

## Plugin Architecture Overview

Iaito's plugin system is built around several key components that enable extensibility through dock widgets, context menus, and menu bar integration. The system is designed to allow plugins to seamlessly integrate with the main application interface while maintaining clean separation of concerns.

```mermaid
graph TD
    subgraph "Plugin System Architecture"
        PM["PluginManager"]
        IP["IaitoPlugin Interface"]
        MW["MainWindow"]
        
        subgraph "Plugin Types"
            DW["Dock Widget Plugins"]
            CM["Context Menu Extensions"]
            MB["Menu Bar Extensions"]
        end
        
        subgraph "Integration Points"
            PDW["pluginDocks List"]
            DCME["disassemblyContextMenuExtensions"]
            ACME["addressableContextMenuExtensions"]
            MENU["menuPlugins"]
        end
    end
    
    PM --> IP
    IP --> DW
    IP --> CM
    IP --> MB
    
    MW --> PM
    MW --> PDW
    MW --> DCME
    MW --> ACME
    MW --> MENU
    
    DW --> PDW
    CM --> DCME
    CM --> ACME
    MB --> MENU
```

**Plugin Architecture Components**

Sources: [src/core/MainWindow.cpp:12-13](), [src/core/MainWindow.h:116-145]()

## Plugin Integration Points

The `MainWindow` class provides several integration points where plugins can extend functionality. These integration points are managed through specific methods and data structures designed to maintain plugin isolation while enabling rich functionality.

```mermaid
graph LR
    subgraph "MainWindow Integration"
        MW["MainWindow"]
        
        subgraph "Plugin Collections"
            PD["pluginDocks<br/>QList<IaitoDockWidget*>"]
            DCE["disassemblyContextMenuExtensions<br/>QMenu*"]
            ACE["addressableContextMenuExtensions<br/>QMenu*"]
        end
        
        subgraph "Plugin Methods"
            APDW["addPluginDockWidget()"]
            GCME["getContextMenuExtensions()"]
            GMT["getMenuByType()"]
        end
        
        subgraph "Plugin Setup"
            SI["setupInterface()"]
            PM["Plugins()->getPlugins()"]
        end
    end
    
    MW --> PD
    MW --> DCE
    MW --> ACE
    MW --> APDW
    MW --> GCME
    MW --> GMT
    MW --> SI
    MW --> PM
    
    APDW --> PD
    GCME --> DCE
    GCME --> ACE
```

**MainWindow Plugin Integration Points**

Sources: [src/core/MainWindow.cpp:271-280](), [src/core/MainWindow.h:294-295](), [src/core/MainWindow.cpp:572-578]()

## Plugin Types and Interfaces

### Dock Widget Plugins

Dock widget plugins are the primary extension mechanism for adding new UI panels to iaito. These plugins inherit from `IaitoDockWidget` and are integrated into the main window's dock system.

| Plugin Method | Purpose | Integration |
|---------------|---------|-------------|
| `addPluginDockWidget()` | Adds plugin dock to UI | Adds to `pluginDocks` list and menu |
| `dockOnMainArea()` | Positions plugin dock | Places in main tabbed area |
| `toggleViewAction()` | Creates menu toggle | Adds show/hide menu item |

The plugin dock widget registration process:

```mermaid
sequenceDiagram
    participant P as "Plugin"
    participant MW as "MainWindow"
    participant Menu as "Plugins Menu"
    participant Dock as "Dock System"
    
    P->>MW: addPluginDockWidget(widget)
    MW->>MW: addWidget(widget)
    MW->>Menu: addAction(toggleViewAction)
    MW->>Dock: addDockWidget(TopDockWidgetArea)
    MW->>MW: pluginDocks.push_back(widget)
```

**Plugin Dock Widget Registration Sequence**

Sources: [src/core/MainWindow.cpp:572-578](), [src/core/MainWindow.cpp:989-991]()

### Context Menu Extensions

Context menu extensions allow plugins to add custom actions to various context menus throughout the application. The system supports different context menu types for different UI components.

Context menu types defined in `MainWindow::ContextMenuType`:
- `Disassembly` - Extensions for disassembly view context menus
- `Addressable` - Extensions for addressable widget context menus

```mermaid
graph TD
    subgraph "Context Menu Extension System"
        GCME["getContextMenuExtensions()"]
        
        subgraph "Menu Types"
            DT["Disassembly Type"]
            AT["Addressable Type"]
        end
        
        subgraph "Menu Objects"
            DCM["disassemblyContextMenuExtensions"]
            ACM["addressableContextMenuExtensions"]
        end
        
        subgraph "Usage"
            DCTX["DisassemblyContextMenu"]
            PAMA["pluginActionMenuAction"]
        end
    end
    
    GCME --> DT
    GCME --> AT
    DT --> DCM
    AT --> ACM
    DCM --> DCTX
    ACM --> DCTX
    DCTX --> PAMA
```

**Context Menu Extension Architecture**

Sources: [src/core/MainWindow.h:138-145](), [src/menus/DisassemblyContextMenu.cpp:217-220]()

## Plugin Lifecycle and Registration

### Plugin Discovery and Setup

The plugin system initializes during `MainWindow::initUI()` where it discovers and configures all available plugins. Each plugin's `setupInterface()` method is called to allow custom initialization.

```mermaid
sequenceDiagram
    participant MW as "MainWindow"
    participant PM as "Plugins()"
    participant P as "Plugin"
    participant UI as "UI System"
    
    MW->>MW: initUI()
    MW->>PM: getPlugins()
    PM->>MW: plugins list
    
    loop For each plugin
        MW->>P: setupInterface(mainWindow)
        P->>MW: addPluginDockWidget()
        P->>MW: getMenuByType()
        P->>MW: getContextMenuExtensions()
    end
    
    MW->>UI: Update menu visibility
    MW->>UI: Set tooltips
```

**Plugin Initialization Sequence**

Sources: [src/core/MainWindow.cpp:271-280](), [src/core/MainWindow.cpp:284-296]()

### Plugin Menu Management

The plugin system manages menu entries and tooltips based on plugin availability:

| Condition | Menu State | Tooltip |
|-----------|------------|---------|
| No plugins + No dock entries | Disabled | "No plugins installed..." |
| Has plugins + No dock entries | Disabled | "The installed plugins didn't add entries..." |
| Has dock entries | Enabled | Default tooltip |

Sources: [src/core/MainWindow.cpp:284-296]()

## Menu Integration

### Menu Type System

Plugins can integrate with different menu types through the `MainWindow::MenuType` enumeration:

```mermaid
graph LR
    subgraph "Menu Type System"
        GMT["getMenuByType()"]
        
        subgraph "Available Menus"
            F["File"]
            E["Edit"] 
            V["View"]
            W["Windows"]
            D["Debug"]
            H["Help"]
            P["Plugins"]
        end
        
        subgraph "Menu Actions"
            AMFA["addMenuFileAction()"]
            AA["addAction()"]
        end
    end
    
    GMT --> F
    GMT --> E
    GMT --> V
    GMT --> W
    GMT --> D
    GMT --> H
    GMT --> P
    
    F --> AMFA
    E --> AA
    V --> AA
    W --> AA
    D --> AA
    H --> AA
    P --> AA
```

**Menu Integration System**

Sources: [src/core/MainWindow.h:117-124](), [src/core/MainWindow.cpp:550-570]()

## Example Plugin Integration

### R2AI Widget Example

The codebase includes an example of plugin-style integration with the R2AI widget, demonstrating the standard pattern for adding plugin dock widgets:

```cpp
// Example from MainWindow::initUI()
R2AIWidget *r2aiDock = new R2AIWidget(this);
addPluginDockWidget(r2aiDock);
```

This example shows the minimal integration required - create the widget and register it with `addPluginDockWidget()`.

Sources: [src/core/MainWindow.cpp:277-280]()

## Context Menu Action Integration

Context menu plugins receive the current offset through action data and can perform contextual operations:

```mermaid
graph TD
    subgraph "Context Menu Plugin Flow"
        CM["Context Menu"]
        PA["Plugin Action"]
        
        subgraph "Data Flow"
            OS["offset (RVA)"]
            AD["action->setData()"]
            GD["action->data()"]
        end
        
        subgraph "Plugin Handler"
            PH["Plugin Handler"]
            OP["Operation"]
        end
    end
    
    CM --> PA
    OS --> AD
    AD --> PA
    PA --> GD
    GD --> PH
    PH --> OP
```

**Context Menu Plugin Data Flow**

Sources: [src/menus/DisassemblyContextMenu.cpp:724-729]()

## Development Guidelines

### Plugin Interface Requirements

1. **Dock Widget Plugins**: Must inherit from `IaitoDockWidget`
2. **Context Menu Extensions**: Must provide `QAction` objects with proper data
3. **Menu Extensions**: Must integrate through `MenuType` system
4. **Interface Setup**: Must implement `setupInterface(MainWindow*)` method

### Integration Best Practices

1. **Widget Registration**: Use `addPluginDockWidget()` for dock widgets
2. **Menu Integration**: Use `getMenuByType()` for menu access
3. **Context Menus**: Use `getContextMenuExtensions()` for context menu access
4. **Data Handling**: Use `QAction::setData()` for passing contextual information

Sources: [src/core/MainWindow.cpp:271-296](), [src/core/MainWindow.h:112-124]()