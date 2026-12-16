<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr-management · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)
- [docs/development/events.rst](docs/development/events.rst)
- [docs/development/index.rst](docs/development/index.rst)
- [docs/development/overview.rst](docs/development/overview.rst)
- [docs/development/plugins.rst](docs/development/plugins.rst)
- [docs/development/pyinstaller.rst](docs/development/pyinstaller.rst)
- [docs/development/testing.rst](docs/development/testing.rst)
- [docs/development/ui.rst](docs/development/ui.rst)
- [docs/index.rst](docs/index.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [pyproject.toml](pyproject.toml)

</details>



angr-management is the official GUI front-end for the [angr](https://angr.io) binary analysis platform. It provides a comprehensive, visual environment for analyzing binaries through disassembly, decompilation, function analysis, and other analysis techniques. This document introduces the core concepts, architecture, and organization of the angr-management application.

For information about installing angr-management, see [Installation and Quick Start](#1.2).

## System Purpose

angr-management makes angr's sophisticated binary analysis capabilities accessible through a graphical interface. It allows users to:

- Load and inspect binary files
- View disassembly in both graph and linear forms
- Decompile functions to pseudo-C code
- Navigate the control flow graph (CFG)
- Perform various analyses, including symbolic execution
- Apply patches to binaries
- Extend functionality through plugins

Sources:
[README.md:1-9]()
[pyproject.toml:5-9]()
[docs/index.rst:1-17]()

## Architecture Overview

angr-management follows a modular architecture organized around several core systems. At its center is the Instance, which manages the data model (angr Project, analyses, etc.). Around this are various UI components, coordinated by the Workspace and MainWindow classes. Background analysis tasks are handled by the Job System, and the application is extensible through plugins.

### Core Components Diagram

```mermaid
graph TD
    subgraph "User Interface"
        MainWindow["MainWindow<br>Main UI Container"]
        Workspace["Workspace<br>View Management"]
        Views["Views<br>UI Panels"]
    end
    
    subgraph "Data Model"
        Instance["Instance<br>Data Container"]
        Project["angr.Project<br>Binary Analysis Engine"]
        KB["KnowledgeBase<br>Analysis Results"]
    end
    
    subgraph "Background Work"
        JobManager["JobManager<br>Task Scheduler"]
        Jobs["Analysis Jobs<br>CFG, Decompilation, etc."]
    end
    
    subgraph "Extension"
        PluginManager["PluginManager<br>Plugin Loader"]
        Plugins["Plugins<br>Extensions"]
    end
    
    MainWindow --> Workspace
    Workspace --> Views
    Workspace --> JobManager
    Workspace --> PluginManager
    Workspace --> Instance
    Instance --> Project
    Project --> KB
    JobManager --> Jobs
    Jobs --> Instance
    PluginManager --> Plugins
    Plugins --> Views
```

Sources:
[angrmanagement/ui/main_window.py:137-201]()
[angrmanagement/ui/workspace.py:91-145]()
[angrmanagement/data/instance.py:30-108]()

## Main Components

### MainWindow

The `MainWindow` class acts as the top-level UI container. It manages the application's main window, menus, and toolbars. It's responsible for:

- Creating and configuring the workspace
- Managing the menu structure
- Handling file loading/saving operations
- Coordinating user input and actions

The `MainWindow` instantiates other main components and connects them together.

Sources:
[angrmanagement/ui/main_window.py:137-187]()
[angrmanagement/ui/main_window.py:296-336]()

### Workspace

The `Workspace` object coordinates the user interface and manages the project environment. It's responsible for:

- Managing the views (disassembly, decompilation, etc.)
- Coordinating communication between views
- Executing analysis operations
- Managing the content currently being displayed

The workspace serves as the central hub that connects the UI with the underlying data model (Instance).

Sources:
[angrmanagement/ui/workspace.py:91-145]()
[angrmanagement/ui/workspace.py:154-160]()

### Instance

The `Instance` class is the primary data container for angr-management. It holds references to:

- The angr Project object
- Analysis results (CFG, functions, etc.)
- Knowledge base containing binary information
- Analysis configuration

The Instance uses a publish-subscribe pattern through `ObjectContainer` to notify UI components when data changes, enabling reactive UI updates.

Sources:
[angrmanagement/data/instance.py:30-108]()
[angrmanagement/data/instance.py:112-117]()

## View System

The view system provides different perspectives on the binary being analyzed. Views are managed by the `ViewManager` within the Workspace.

### Key Views

The following diagram illustrates the main views and their relationships:

```mermaid
graph TD
    subgraph "Views"
        BaseView["BaseView<br>Abstract Base Class"]
        
        DisassemblyView["DisassemblyView<br>Assembly Visualization"]
        CodeView["CodeView<br>Decompiled Code"]
        FunctionsView["FunctionsView<br>Function List"]
        HexView["HexView<br>Binary Memory View"]
        SymexecView["SymexecView<br>Symbolic Execution"]
        StringsView["StringsView<br>String Data"]
        
        BaseView --> DisassemblyView
        BaseView --> CodeView
        BaseView --> FunctionsView
        BaseView --> HexView
        BaseView --> SymexecView
        BaseView --> StringsView
    end
    
    subgraph "View Components"
        QFunctionTable["QFunctionTable<br>Function Listing Widget"]
        QDisassemblyGraph["QDisassemblyGraph<br>Graph Visualization"]
        QLinearDisassembly["QLinearDisassembly<br>Linear Assembly View"]
    end
    
    FunctionsView --> QFunctionTable
    DisassemblyView --> QDisassemblyGraph
    DisassemblyView --> QLinearDisassembly
```

Sources:
[angrmanagement/ui/workspace.py:118-131]()
[angrmanagement/ui/views/functions_view.py:16-85]()
[angrmanagement/ui/widgets/qfunction_table.py:39-173]()
[angrmanagement/ui/widgets/qfunction_table.py:447-596]()

### View Docking System

angr-management uses a flexible docking system that allows users to arrange views in various configurations. The main window uses QtAdvancedDocking to manage the dock areas.

Sources:
[angrmanagement/ui/main_window.py:298-316]()
[angrmanagement/ui/workspace.py:371-394]()

## Data Flow Architecture

Data flows through angr-management in a structured way, from binary loading to analysis results display.

```mermaid
flowchart TD
    subgraph "Binary Loading"
        LoadDialog["Load Binary Dialog"]
        LoadOptions["Configure Options"]
        CreateProject["Create angr.Project"]
    end
    
    subgraph "Analysis"
        CFGAnalysis["CFG Generation"]
        VarRecovery["Variable Recovery"]
        Decompilation["Function Decompilation"]
    end
    
    subgraph "Data Model"
        Instance["Instance"]
        KB["Knowledge Base"]
        Functions["Functions"]
    end
    
    subgraph "User Interface"
        DisasmView["Disassembly View"]
        CodeView["Decompiler View"]
        FuncView["Functions View"]
    end
    
    LoadDialog --> LoadOptions
    LoadOptions --> CreateProject
    CreateProject --> Instance
    Instance --> CFGAnalysis
    CFGAnalysis --> KB
    KB --> Functions
    VarRecovery --> KB
    Instance --> Decompilation
    
    KB --> DisasmView
    KB --> FuncView
    Functions --> FuncView
    Decompilation --> CodeView
```

Sources:
[angrmanagement/ui/main_window.py:610-731]()
[angrmanagement/ui/workspace.py:224-257]()
[angrmanagement/ui/workspace.py:518-617]()

## Job System

The Job System handles long-running tasks in angr-management. It allows the UI to remain responsive during complex analyses.

Key job types include:
- CFG generation
- Decompilation
- Variable recovery
- FLIRT signature recognition
- Code tagging

Jobs run in background worker threads while updating the UI with progress information.

Sources:
[angrmanagement/ui/workspace.py:224-334]()
[angrmanagement/data/jobs/loading.py]()
[angrmanagement/ui/main_window.py:951-967]()

## Plugin System

angr-management is extensible through a plugin system. Plugins can add new views, toolbars, menu items, and analyses to the application.

### Plugin Discovery and Loading

Plugins are discovered from:
- Built-in plugins in the `angrmanagement.plugins` package
- User plugins in platform-specific plugin directories

Each plugin is defined by a class that inherits from `BasePlugin` and can be activated/deactivated at runtime.

Sources:
[angrmanagement/plugins/plugin_description.py:7-104]()
[angrmanagement/ui/main_window.py:386-387]()
[docs/development/plugins.rst:1-19]()

## Data Synchronization

angr-management uses an event-driven architecture based on the `ObjectContainer` class to synchronize data between components. This allows UI elements to update automatically when the underlying data changes.

Key examples include:
- Function selection updates the disassembly view
- CFG generation updates function lists and disassembly
- Project changes propagate throughout the application

Sources:
[angrmanagement/data/instance.py:112-136]()
[angrmanagement/ui/workspace.py:184-202]()
[docs/development/events.rst:4-61]()

## Command and Control System

angr-management provides multiple ways for users to interact with the application:

1. **Menu System**: Traditional menus organized by functionality
2. **Command Palette**: Searchable command interface (Ctrl+Shift+P)
3. **Goto Palette**: Quick navigation to functions (Shift+Shift)
4. **Context Menus**: Right-click menus for context-specific actions

The Command Manager registers commands that can be executed from the Command Palette.

Sources:
[angrmanagement/ui/main_window.py:495-543]()
[angrmanagement/ui/main_window.py:838-851]()
[angrmanagement/ui/main_window.py:91-134]()
[docs/quickstart.rst:50-56]()

## Conclusion

angr-management provides a powerful, extensible graphical interface to the angr binary analysis framework. Its modular architecture allows for flexible analysis of binaries through multiple perspectives, while its job system enables complex analyses to run in the background without blocking the UI. The plugin system allows users to extend the functionality to meet specific needs.

For more information, see:
- [Core Systems](#2) for detailed information about the main components
- [User Interface](#3) for information about the UI components
- [Analysis Capabilities](#4) for information about the analysis features

---

