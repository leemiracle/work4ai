<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/cutter · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user-docs/command-line.rst](docs/source/user-docs/command-line.rst)
- [src/CutterApplication.cpp](src/CutterApplication.cpp)
- [src/common/InitialOptions.h](src/common/InitialOptions.h)
- [src/core/Cutter.cpp](src/core/Cutter.cpp)
- [src/core/Cutter.h](src/core/Cutter.h)
- [src/core/CutterDescriptions.h](src/core/CutterDescriptions.h)
- [src/core/MainWindow.cpp](src/core/MainWindow.cpp)
- [src/core/MainWindow.h](src/core/MainWindow.h)
- [src/core/MainWindow.ui](src/core/MainWindow.ui)
- [src/dialogs/InitialOptionsDialog.cpp](src/dialogs/InitialOptionsDialog.cpp)
- [src/dialogs/InitialOptionsDialog.h](src/dialogs/InitialOptionsDialog.h)
- [src/dialogs/InitialOptionsDialog.ui](src/dialogs/InitialOptionsDialog.ui)
- [src/menus/DisassemblyContextMenu.cpp](src/menus/DisassemblyContextMenu.cpp)
- [src/menus/DisassemblyContextMenu.h](src/menus/DisassemblyContextMenu.h)

</details>



This document provides an overview of Cutter's core architecture, explaining the main components and their interactions. It describes how the application is structured, how it initializes, and how the graphical interface interacts with the rizin backend. For detailed information about specific core components, see [CutterCore Class](#2.1), [Application Lifecycle](#2.2), and [Configuration System](#2.3).

## Core Architecture Overview

Cutter's architecture follows a layered design that bridges the rizin reverse engineering framework with a Qt-based user interface. The core components provide an abstraction layer over rizin's API, manage the application lifecycle, and coordinate the interactions between different UI widgets.

```mermaid
graph TD
    subgraph "Core Components"
        CA["CutterApplication<br><i>Main application entry point</i>"]
        CC["CutterCore<br><i>Bridge to rizin</i>"]
        MW["MainWindow<br><i>Primary UI container</i>"]
        CF["Configuration<br><i>Settings management</i>"]
    end

    subgraph "Rizin Framework"
        RZ["RzCore<br><i>Rizin core library</i>"]
    end

    subgraph "User Interface"
        WDG["Dockable Widgets<br><i>UI components</i>"]
    end

    CA -->|"initializes"| CC
    CA -->|"creates"| MW
    CA -->|"configures"| CF
    
    CC -->|"interfaces with"| RZ
    MW -->|"contains"| WDG
    WDG -->|"uses"| CC
    MW -->|"uses"| CC
    CC -->|"uses"| CF
```

Sources: [src/CutterApplication.cpp:113-135](), [src/core/Cutter.h:81-95](), [src/core/MainWindow.h:64-76]()

## Key Components

### CutterApplication

`CutterApplication` is the entry point of the application, responsible for:
- Initializing the core components
- Processing command-line arguments
- Setting up the application environment
- Loading plugins and translations
- Creating the main window

The application class inherits from `QApplication` and manages the overall lifecycle of Cutter.

```mermaid
classDiagram
    class CutterApplication {
        -MainWindow* mainWindow
        +initialize()
        +loadTranslations()
        +parseCommandLineOptions()
        +getArgs()
    }
    QApplication <|-- CutterApplication
    CutterApplication --> MainWindow
    CutterApplication --> "1" CutterCore : uses
```

Sources: [src/CutterApplication.cpp:41-186]()

### CutterCore

`CutterCore` is the central component that serves as a bridge between the UI and rizin. It provides a high-level API for:
- Executing rizin commands
- Loading and analyzing files
- Managing the analysis state
- Handling disassembly and decompilation
- Accessing rizin's internal data structures

`CutterCore` is implemented as a singleton, ensuring that only one instance exists throughout the application.

```mermaid
classDiagram
    class CutterCore {
        -RzCore* core_
        -static CutterCore* uniqueInstance
        +initialize(bool loadPlugins)
        +cmd(const char* str)
        +cmdj(const char* str)
        +loadFile(QString path, ...)
        +seek(ut64 offset)
        +getConfig(const char* k)
        +setConfig(const char* k, ...)
    }
    CutterCore --> "1" RzCore : owns
    CutterCore --> "1" AsyncTaskManager : owns
```

Sources: [src/core/Cutter.h:81-95](), [src/core/Cutter.cpp:175-193](), [src/core/Cutter.cpp:193-246]()

### RzCoreLocked

`RzCoreLocked` is a special helper class that provides thread-safe access to the rizin core:

```mermaid
classDiagram
    class RzCoreLocked {
        -CutterCore* core
        +operator RzCore*()
        +operator->()
    }
    RzCoreLocked --> "1" CutterCore : references
```

The `RzCoreLocked` class uses RAII (Resource Acquisition Is Initialization) to ensure that the core is properly locked during operations, preventing race conditions in multithreaded contexts.

Sources: [src/core/Cutter.cpp:135-165](), [src/core/Cutter.h:40]()

### MainWindow

`MainWindow` is the primary UI container that:
- Creates and manages all dock widgets
- Handles user interactions
- Manages layouts
- Coordinates UI updates

```mermaid
classDiagram
    class MainWindow {
        -CutterCore* core
        -QList~CutterDockWidget*~ dockWidgets
        -Omnibar* omnibar
        -VisualNavbar* visualNavbar
        +initUI()
        +addWidget(CutterDockWidget* widget)
        +showMemoryWidget()
    }
    MainWindow --> "1" CutterCore : uses
    MainWindow --> "*" CutterDockWidget : contains
```

Sources: [src/core/MainWindow.h:64-76](), [src/core/MainWindow.cpp:132-146]()

### Configuration System

The `Configuration` class manages Cutter's settings, including:
- User preferences
- UI customization
- Analysis options
- Visualization settings

The configuration is shared across all components and provides a centralized way to access and modify application settings.

Sources: [src/core/MainWindow.cpp:136-137]()

## Initialization and Startup Flow

The following diagram illustrates the initialization flow of Cutter from application launch to UI display:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant App as "CutterApplication"
    participant Core as "CutterCore"
    participant Config as "Configuration"
    participant MainWin as "MainWindow"
    participant Plugins as "PluginManager"
    
    Main->>App: create application
    App->>App: parseCommandLineOptions()
    App->>Core: initialize(loadPlugins)
    Core->>Core: rz_core_new()
    Core->>Core: asyncTaskManager = new AsyncTaskManager()
    App->>Config: loadInitial()
    App->>Core: loadCutterRC()
    App->>Plugins: loadPlugins()
    App->>MainWin: create MainWindow
    MainWin->>MainWin: initUI()
    MainWin->>MainWin: initToolBar()
    MainWin->>MainWin: initDocks()
    App->>MainWin: openNewFile() or displayNewFileDialog()
```

Sources: [src/CutterApplication.cpp:113-153](), [src/core/Cutter.cpp:193-235](), [src/core/MainWindow.cpp:143-146]()

## Command Execution Model

Cutter provides multiple ways to execute commands and interact with rizin:

```mermaid
flowchart TD
    subgraph "UI Command Sources"
        UI["User Interface Widgets"]
        Console["Console Widget"]
        Omnibar["Omnibar"]
    end

    subgraph "Command Processing"
        CC["CutterCore"]
        CMD["cmd()/cmdRaw()"]
        CMDJ["cmdj()"]
        TASK["cmdTask()"]
        ASYNC["asyncTask()"]
    end

    subgraph "Rizin Execution"
        RZ["RzCore"]
        JSON["JSON output"]
        RAW["Raw output"]
    end

    UI -->|"function calls"| CC
    Console -->|"text commands"| CMD
    Omnibar -->|"navigation commands"| CC
    
    CC -->|"direct execution"| CMD
    CC -->|"JSON execution"| CMDJ
    CC -->|"background execution"| TASK
    CC -->|"complex operations"| ASYNC
    
    CMD -->|"rz_core_cmd_str()"| RZ
    CMDJ -->|"rz_core_cmd_str() + parse"| JSON
    TASK -->|"threaded execution"| RZ
    ASYNC -->|"custom callback"| RZ
    
    RZ -->|"format results"| RAW
    RZ -->|"format JSON"| JSON
```

Cutter implements several command execution patterns:
- Synchronous commands through `cmd()` and `cmdRaw()`
- JSON-returning commands through `cmdj()`
- Background commands through `cmdTask()`
- Complex operations through `asyncTask()`

Sources: [src/core/Cutter.cpp:363-499]()

### Key Command Methods

| Method | Description | Usage |
|--------|-------------|-------|
| `cmd()` | Executes a command and returns string output | General purpose commands |
| `cmdRaw()` | Low-level command execution without seek tracking | Direct rizin commands |
| `cmdj()` | Executes a command and parses JSON output | Structured data retrieval |
| `cmdTask()` | Executes a command in a separate thread | Long-running operations |
| `asyncTask()` | Runs a custom function in a separate thread | Complex operations |

Sources: [src/core/Cutter.h:104-116](), [src/core/Cutter.cpp:363-462]()

## File Loading and Analysis Process

When opening a file, Cutter follows a structured process to load, parse, and analyze the binary:

```mermaid
sequenceDiagram
    participant UI as "MainWindow"
    participant Dlg as "InitialOptionsDialog"
    participant Core as "CutterCore"
    participant RZ as "RzCore"
    
    UI->>Dlg: displayInitialOptionsDialog()
    Dlg->>UI: setupAndStartAnalysis()
    UI->>Core: loadFile(options.filename, ...)
    Core->>RZ: rz_core_file_open()
    alt loadbin && va
        Core->>RZ: rz_core_bin_load()
    end
    Core->>RZ: rz_flag_get(core->flags, "entry0")
    alt found entry point
        Core->>RZ: rz_core_seek()
    end
    UI->>UI: finalizeOpen()
    UI->>UI: refreshAll()
```

The file loading process involves:
1. Collecting user options through `InitialOptionsDialog`
2. Opening the file with `CutterCore::loadFile()`
3. Loading binary information if enabled
4. Setting up initial analysis options
5. Executing analysis commands
6. Refreshing the UI to display results

Sources: [src/core/Cutter.cpp:546-610](), [src/core/MainWindow.cpp:534-566](), [src/dialogs/InitialOptionsDialog.cpp:298-447]()

## Core-Widget Communication

Cutter uses a signal-slot mechanism for communication between the core and widgets:

```mermaid
flowchart TD
    subgraph "Core Components"
        CC["CutterCore"]
        ATM["AsyncTaskManager"]
    end

    subgraph "Events"
        SC["seekChanged()"]
        FC["functionsChanged()"]
        RC["refreshAll()"]
        PC["progressUpdated()"]
    end

    subgraph "UI Components"
        DW["DisassemblyWidget"]
        FW["FunctionsWidget"]
        GW["GraphWidget"]
        MW["MainWindow"]
    end

    CC -->|"emits"| SC
    CC -->|"emits"| FC
    CC -->|"emits"| RC
    ATM -->|"emits"| PC
    
    SC -->|"triggers"| DW
    SC -->|"triggers"| GW
    FC -->|"triggers"| FW
    RC -->|"triggers"| MW
    PC -->|"triggers update of"| MW
```

The core emits signals when:
- The current address changes (seek)
- Analysis data is updated
- Functions are modified
- Flags are changed
- Comments are added or removed
- Analysis completes

Widgets connect to these signals to update their content accordingly, creating a reactive UI that responds to changes in the underlying data.

Sources: [src/core/Cutter.h:703-772](), [src/core/MainWindow.cpp:201-213]()

## Memory Management and Threading Model

Cutter uses a combination of threading approaches to maintain UI responsiveness while performing potentially long-running operations:

```mermaid
flowchart LR
    subgraph "Main Thread"
        UI["UI Components"]
        CC["CutterCore"]
    end

    subgraph "Task System"
        ATM["AsyncTaskManager"]
        RT["RizinTask"]
        CT["CommandTask"]
        AT["AnalysisTask"]
    end

    subgraph "Worker Threads"
        T1["Task Thread 1"]
        T2["Task Thread 2"]
    end

    UI -->|"calls"| CC
    CC -->|"uses"| ATM
    ATM -->|"manages"| RT
    RT -.->|"implements"| CT
    RT -.->|"implements"| AT
    
    ATM -->|"schedules"| T1
    ATM -->|"schedules"| T2
    T1 -->|"executes"| RT
    T2 -->|"executes"| RT
    RT -->|"signals completion"| CC
    CC -->|"updates"| UI
```

The threading model includes:
- A main thread for UI operations
- An `AsyncTaskManager` for scheduling background tasks
- Task-specific classes (`RizinTask`, `CommandTask`, `AnalysisTask`)
- Worker threads for executing tasks without blocking the UI

The `RzCoreLocked` class ensures thread safety when accessing the rizin core from different threads.

Sources: [src/core/Cutter.cpp:135-165](), [src/core/Cutter.cpp:437-462]()

## Configuration and Persistence

Cutter stores and retrieves configuration through multiple mechanisms:

| Configuration Type | Storage Mechanism | Purpose |
|-------------------|-------------------|---------|
| User Settings | QSettings | User preferences and UI state |
| rizin Configuration | rz_config | rizin-specific settings |
| Layout State | QByteArray (serialized) | UI layout arrangement |
| Projects | .rzdb files | Complete session state |
| RC Scripts | .cutterrc files | Startup initialization |

Sources: [src/core/Cutter.cpp:253-297](), [src/core/Cutter.cpp:1079-1195]()

## Summary

Cutter's core architecture provides a robust foundation for the application by:
1. Creating a clean separation between the UI and the underlying rizin framework
2. Establishing a multi-threaded model for responsive operation
3. Providing a unified command execution interface
4. Managing configuration and persistence across sessions
5. Coordinating communication between components through signals and slots

This architecture allows Cutter to expose the powerful analysis capabilities of rizin through an intuitive graphical interface while maintaining flexibility and extensibility.

---

