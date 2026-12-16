<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/iaito · page 5 Developer Guide · fetched 2026-11-16 -->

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

