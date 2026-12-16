<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/iaito · page 2 Architecture · fetched 2026-11-16 -->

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

