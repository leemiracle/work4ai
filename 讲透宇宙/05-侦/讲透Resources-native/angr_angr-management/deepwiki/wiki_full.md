# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/__main__.py](angrmanagement/__main__.py)
- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)
- [start.py](start.py)

</details>



This document provides an overview of the architectural design of angr-management, detailing how its components are organized and interact with each other. For information about installation and basic usage, see [Installation and Quick Start](#1.2).

angr-management is a graphical user interface for the angr binary analysis framework. It follows a modular, component-based architecture that separates the UI, data model, and background processing. This design provides a responsive interface even during intensive analyses and enables extensibility through plugins.

## Core System Components

The architecture of angr-management consists of several key components that work together:

```mermaid
graph TD
    MainApp["Main Application"] --> MainWindow["MainWindow"]
    MainWindow --> Workspace["Workspace"]
    
    Workspace --> Instance["Instance"]
    Workspace --> ViewManager["ViewManager"]
    Workspace --> PluginManager["PluginManager"]
    Workspace --> JobManager["JobManager"]
    
    Instance --> Project["angr.Project"]
    Instance --> KnowledgeBase["KnowledgeBase"]
    Instance --> CFG["Control Flow Graph"]
    Instance --> Variables["Analysis Results"]
    
    ViewManager --> Views["UI Views/Panels"]
```

Sources: [angrmanagement/__main__.py:155-156](), [angrmanagement/ui/main_window.py:142-155](), [angrmanagement/ui/workspace.py:98-104]()

## Main Application Flow

The application startup and execution flow:

```mermaid
sequenceDiagram
    participant Main as __main__.py
    participant App as QApplication
    participant Window as MainWindow
    participant Work as Workspace
    participant Inst as Instance
    
    Main->>App: start_management()
    App->>Window: MainWindow(app)
    Window->>Work: Workspace(main_window)
    Work->>Inst: Instance()
    Window->>Window: _init_menus()
    Window->>Window: _init_toolbars()
    Window->>Window: _init_plugins()
    App->>App: exec_()
```

When a user opens angr-management, the application:
1. Creates a QApplication instance
2. Initializes the MainWindow
3. Creates a Workspace
4. Sets up the Instance (data model)
5. Initializes UI components (menus, toolbars, plugins)
6. Enters the main UI event loop

Sources: [angrmanagement/__main__.py:47-170](), [angrmanagement/ui/main_window.py:142-168]()

## Core Components in Detail

### MainWindow

The `MainWindow` class is the top-level UI container and primary controller for user interaction.

```mermaid
classDiagram
    class MainWindow {
        +Workspace workspace
        +dock_manager: QtAds.CDockManager
        +toolbar_manager: ToolbarManager
        +_init_workspace()
        +_init_menus()
        +_init_toolbars()
        +_init_plugins()
        +load_file(file_path)
        +save_database()
        +run_analysis()
    }
```

Key responsibilities:
- Initialize the Workspace
- Manage UI components (menus, toolbars, dock widgets)
- Handle file operations (open, save)
- Manage application lifecycle events
- Process user commands

Sources: [angrmanagement/ui/main_window.py:137-350](), [angrmanagement/ui/main_window.py:606-836]()

### Workspace

The `Workspace` is the central project environment that coordinates all other components.

```mermaid
classDiagram
    class Workspace {
        +main_window: MainWindow
        +main_instance: Instance
        +view_manager: ViewManager
        +job_manager: JobManager
        +plugins: PluginManager
        +command_manager: CommandManager
        +generate_cfg()
        +run_analysis()
        +reload()
        +refresh()
        +jump_to(addr)
        +add_view(view)
    }
```

Key responsibilities:
- Manage the data model (`Instance`)
- Coordinate views through `ViewManager`
- Schedule analysis tasks via `JobManager`
- Manage plugins with `PluginManager`
- Provide high-level user action methods
- Handle integration between components

Sources: [angrmanagement/ui/workspace.py:91-109](), [angrmanagement/ui/workspace.py:224-357]()

### Instance (Data Model)

The `Instance` class serves as the central data model that maintains all analysis state.

```mermaid
classDiagram
    class Instance {
        +project: ObjectContainer[angr.Project]
        +cfg: ObjectContainer[CFGModel]
        +kb: KnowledgeBase
        +simgrs: ObjectContainer[list]
        +states: ObjectContainer[list]
        +traces: ObjectContainer[list]
        +breakpoint_mgr: BreakpointManager
        +debugger_mgr: DebuggerManager
        +register_container()
        +initialize()
        +set_comment(addr, text)
    }
    
    class ObjectContainer {
        +am_obj: T
        +am_subscribe(callback)
        +am_event(**kwargs)
    }
    
    Instance --> "many" ObjectContainer
```

The `Instance` uses `ObjectContainer` wrappers to make its data observable by UI components.

Key features:
- Wraps angr objects in `ObjectContainer` for observability
- Manages the core angr project, CFG, and knowledge base
- Provides callback mechanisms for UI updates
- Stores analysis results and project state

Sources: [angrmanagement/data/instance.py:30-108](), [angrmanagement/data/instance.py:165-177]()

### View System

The view system provides different UI panels for visualizing and interacting with binary analysis data.

```mermaid
graph TD
    ViewManager["ViewManager"] --> Views["Views"]
    
    Views --> DisassemblyView["DisassemblyView"]
    Views --> CodeView["CodeView"]
    Views --> FunctionsView["FunctionsView"]
    Views --> HexView["HexView"]
    Views --> SymexecView["SymexecView"]
    
    FunctionsView --> QFunctionTable["QFunctionTable"]
    QFunctionTable --> QFunctionTableModel["QFunctionTableModel"]
    QFunctionTable --> QFunctionTableView["QFunctionTableView"]
```

Notable views include:
- `DisassemblyView`: Displays assembly in graph or linear form
- `CodeView`: Shows decompiled C-like code
- `FunctionsView`: Lists all functions in the binary
- `HexView`: Displays raw binary data
- `SymexecView`: Interface for symbolic execution

Each view subscribes to relevant data in the Instance and updates when changes occur.

Sources: [angrmanagement/ui/workspace.py:118-133](), [angrmanagement/ui/views/functions_view.py:16-28]()

### Job System

The job system manages background tasks to keep the UI responsive during time-consuming analyses.

```mermaid
classDiagram
    class JobManager {
        +add_job(job)
        +interrupt_current_job()
        +job_starting: Signal
        +job_progressed: Signal
        +job_finished: Signal
    }
    
    class Job {
        +name: str
        +blocking: bool
        +on_finish: Callable
        +run()
        +terminate()
    }
    
    class CFGGenerationJob {
        +run()
    }
    
    class VariableRecoveryJob {
        +prioritize_function(addr)
    }
    
    Job <|-- CFGGenerationJob
    Job <|-- VariableRecoveryJob
    JobManager --> "many" Job
```

Key features:
- Runs analyses in background threads
- Provides progress updates to the UI
- Allows cancellation of running jobs
- Executes callbacks on completion

Sources: [angrmanagement/ui/workspace.py:100](), [angrmanagement/ui/workspace.py:224-234]()

### Plugin System

The plugin system enables extending angr-management with new functionality.

```mermaid
classDiagram
    class PluginManager {
        +discover_and_initialize_plugins()
        +activate_plugin(plugin_cls)
        +deactivate_plugin(plugin)
    }
    
    class BasePlugin {
        +PLUGIN_NAME: str
        +PLUGIN_VERSION: str
        +initialize()
        +teardown()
    }
    
    PluginManager --> "many" BasePlugin
```

Key capabilities:
- Discovers plugins from predefined locations
- Initializes plugins on startup
- Allows plugins to extend views and menus
- Provides hooks for various application events

Sources: [angrmanagement/ui/workspace.py:104](), [angrmanagement/ui/main_window.py:386-387]()

## Data Flow and Communication Model

### Binary Loading and Analysis Flow

```mermaid
flowchart TD
    LoadFile["MainWindow.load_file()"] --> LoadBinaryJob["LoadBinaryJob"]
    LoadBinaryJob --> Project["Create angr.Project"]
    Project --> Instance["Update Instance"]
    
    RunAnalysis["Workspace.run_analysis()"] --> AnalysisOptions["Analysis Options Dialog"]
    AnalysisOptions --> CFGJob["CFGGenerationJob"]
    
    CFGJob --> JobManager["JobManager.add_job()"]
    JobManager --> |"On completion"| OnCFGGenerated["Workspace.on_cfg_generated()"]
    OnCFGGenerated --> CFG["Update CFG in Instance"]
    
    CFG --> |"Notifies"| Views["View Updates"]
    Views --> FunctionsView["FunctionsView.reload()"]
    Views --> DisassemblyView["DisassemblyView.reload()"]
```

The workflow for loading and analyzing a binary follows these steps:
1. User opens a binary, triggering `MainWindow.load_file()`
2. A `LoadBinaryJob` creates an angr Project and updates the Instance
3. User runs analysis via `Workspace.run_analysis()`
4. CFG generation job runs in the background
5. On completion, the CFG in Instance is updated
6. Views observe this change and update accordingly

Sources: [angrmanagement/ui/main_window.py:680-701](), [angrmanagement/ui/workspace.py:518-617](), [angrmanagement/ui/workspace.py:224-232]()

### Observer Pattern with ObjectContainer

Communication between components uses the Observer pattern through `ObjectContainer`:

```mermaid
sequenceDiagram
    participant View as UI View
    participant Instance as Instance
    participant Container as ObjectContainer
    participant Data as Analysis Data
    
    View->>Container: am_subscribe(callback)
    Note over View,Container: View subscribes to data changes
    
    Data->>Container: Update am_obj
    Container->>Container: am_event(**kwargs)
    Container->>View: Execute callback(**kwargs)
    View->>View: Update UI
```

This pattern enables:
- Loose coupling between data model and UI
- Automatic UI updates when data changes
- Multiple views to observe the same data
- Asynchronous updates after background jobs complete

Sources: [angrmanagement/data/instance.py:86-87](), [angrmanagement/ui/views/functions_view.py:27]()

## Example Component Interaction

A practical example of how components interact: when a user selects a function in the Functions view, the system:

| Step | Component | Action |
|------|-----------|--------|
| 1 | User | Clicks on function in Functions view |
| 2 | QFunctionTableView | Calls `_on_function_selected` |
| 3 | QFunctionTableView | Updates `_selected_func` ObjectContainer |
| 4 | FunctionsView | Receives notification via subscription |
| 5 | FunctionsView | Calls `workspace.on_function_selected(func)` |
| 6 | Workspace | Directs current view to display the function |
| 7 | DisassemblyView | Updates to show the selected function |

Sources: [angrmanagement/ui/widgets/qfunction_table.py:401-404](), [angrmanagement/ui/views/functions_view.py:78-85](), [angrmanagement/ui/workspace.py:184-203]()

## Conclusion

The architecture of angr-management employs a modular design with clear separation of concerns:

- **MainWindow** manages the overall UI and application lifecycle
- **Workspace** coordinates between all components
- **Instance** maintains the data model as observable containers
- **ViewManager** handles UI panels that visualize data
- **JobManager** runs analysis tasks in the background
- **PluginManager** enables extensibility

This architecture provides several key benefits:
- Responsive UI during long-running analyses
- Extensibility through the plugin system
- Clear separation between data and presentation
- Observable data model for reactive UI updates

Understanding this architecture is essential for both using angr-management effectively and extending it with new functionality.

Sources: [angrmanagement/ui/main_window.py:137-168](), [angrmanagement/ui/workspace.py:91-109](), [angrmanagement/data/instance.py:30-53]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/__main__.py](angrmanagement/__main__.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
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
- [start.py](start.py)

</details>



This page provides detailed instructions for installing angr-management and getting started with basic usage. It covers various installation methods, initial configuration, and the fundamental workflow for binary analysis. For information about angr-management's architecture, see [Architecture](#1.1).

## Installation Methods

angr-management can be installed through several different methods depending on your needs and platform. Each method has advantages for different use cases.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        Prebuilt["Pre-built Executable"]
        PyPI["PyPI Package"]
        UVTool["UV Package Manager"]
        DevInstall["Development Install"]
    end
    
    Prebuilt -->|"Extract and Run"| AMExe["angr-management.exe\n(No dependencies needed)"]
    PyPI -->|"pip install angr-management"| AMCommand["'angr-management' or 'am' command"]
    UVTool -->|"uv tool install angr-management"| AMCommand
    DevInstall -->|"git clone, setup.sh/bat"| StartPy["python start.py"]
    
    AMExe -->|"Launch"| MainApp["Main Application"]
    AMCommand -->|"Launch"| MainApp
    StartPy -->|"Launch"| MainApp
    
    MainApp -->|"Creates"| MainWindow["Main Window"]
    MainWindow -->|"Initializes"| Workspace["Workspace Environment"]
```

Sources: [docs/quickstart.rst:7-32](), [angrmanagement/__main__.py:47-170](), [start.py:1-11]()

### Pre-built Executable

The simplest way to get started is to download a pre-built executable from the [official GitHub releases page](https://github.com/angr/angr-management/releases). These bundled releases:

- Require no Python installation or dependency management
- Can be extracted and run from any location
- Are available for Windows, macOS, and Linux
- Are currently unsigned (you may need to override security warnings)

This method is recommended for users who want to try angr-management without setting up a Python environment.

Sources: [docs/quickstart.rst:7-12](), [docs/development/pyinstaller.rst:1-8]()

### PyPI Installation

For users who already have Python installed (Python 3.10 or newer is required), angr-management can be installed via pip:

```bash
pip install angr-management
```

After installation, you can run the program with either of these commands:

```bash
angr-management
# or the shorter alias
am
```

Sources: [docs/quickstart.rst:14-24](), [pyproject.toml:5-74]()

### UV Package Manager

If you're using the [UV package manager](https://docs.astral.sh/uv/), you can install angr-management with:

```bash
uv tool install angr-management
```

This installs the same package as the pip method but may provide faster dependency resolution.

Sources: [docs/quickstart.rst:20-22]()

### Development Installation

For contributors or users who want the latest features, a development installation is recommended:

1. Clone the [angr-dev](https://github.com/angr/angr-dev) repository
2. Run `setup.sh` (Linux/macOS) or `setup.bat` (Windows)
3. The angr-management repository will be cloned into the `angr-management` directory
4. For FLIRT signatures (binary pattern matching), clone with submodules:
   ```bash
   git clone --recurse-submodules https://github.com/angr/angr-management
   ```
5. Run with `python start.py` from the angr-management directory

Sources: [docs/quickstart.rst:26-34](), [start.py:1-11]()

## Dependencies and Requirements

angr-management is built on several key dependencies:

| Category | Dependencies |
|----------|-------------|
| UI Framework | PySide6 (Qt for Python) |
| Core Analysis | angr, archinfo, pyvex, cle, claripy, ailment |
| Decompilation | PyQodeNG |
| Console | IPython |
| Optional | bintrace, binharness, keystone-engine |

The minimum Python version required is 3.10.

Sources: [pyproject.toml:9-37](), [angrmanagement/__init__.py:1-15]()

## Initial Setup and Configuration

When you first run angr-management, it will create configuration files in a platform-specific location:

| Platform | Configuration Path |
|----------|-------------------|
| Windows | `~\AppData\Local\angr-management\config.toml` |
| macOS | `~/Library/Preferences/angr-management/config.toml` |
| Linux | `~/.config/angr-management/config.toml` |

The configuration is automatically created on first run and can be modified to customize the behavior and appearance of angr-management.

Sources: [docs/quickstart.rst:69-76](), [angrmanagement/__main__.py:125-128]()

## Starting the Application

### Command Line Interface

angr-management provides several command-line options for advanced usage:

```mermaid
flowchart LR
    subgraph "Command Line Options"
        Binary["binary\n(Optional file to open)"]
        Script["-s / --script\n(Run Python script)"]
        Interactive["-i / --interactive\n(IPython mode)"]
        NoGUI["-n / --no-gui\n(Headless mode)"]
        WithDaemon["-d / --with-daemon\n(Support URL handling)"]
        Profiling["-p / --profiling\n(Show profiling logs)"]
    end
    
    Binary --> AMCommand["angr-management command"]
    Script --> AMCommand
    Interactive --> AMCommand
    NoGUI --> AMCommand
    WithDaemon --> AMCommand
    Profiling --> AMCommand
    
    AMCommand --> Startup["Application Startup"]
```

Sources: [angrmanagement/__main__.py:173-201]()

To get a list of all available options, run:

```bash
angr-management --help
# or
am --help
```

### Graphical User Interface

Upon starting angr-management without a binary specified, a welcome dialog appears, allowing you to:

1. Open a recent project
2. Create a new project by loading a binary
3. Access documentation and help resources

Sources: [angrmanagement/__main__.py:167-168]()

## Loading a Binary

To load a binary for analysis:

1. Select "File > Open" from the menu, or use the welcome dialog
2. Choose the binary file to analyze
3. Configure load options if necessary (base address, architecture, etc.)
4. The binary will be loaded and initial analysis will begin

```mermaid
flowchart TD
    LoadBinary["Load Binary\n(File > Open)"] --> LoadOptions["Configure Load Options\n- Base Address\n- Architecture\n- Load Options"]
    LoadOptions --> CreateProject["Create angr Project"]
    CreateProject --> Instance["Create Instance\n(Data Model)"]
    Instance --> |"Auto Analysis"| CFGGeneration["Generate Control Flow Graph"]
    CFGGeneration --> UpdateViews["Update UI Views"]
    UpdateViews --> FunctionsView["Functions View\n(List of functions)"]
    UpdateViews --> DisassemblyView["Disassembly View\n(Instructions)"]
    UpdateViews --> CodeView["Pseudocode View\n(Decompilation)"]
```

Sources: [angrmanagement/__main__.py:161-162]()

## User Interface Overview

After loading a binary, you'll interact with various views that provide different perspectives on the binary:

| View | Purpose |
|------|---------|
| Functions | Lists all identified functions in the binary |
| Disassembly | Shows assembly instructions in graph or linear form |
| Pseudocode | Displays decompiled C-like code for functions |
| Hex | Provides a hex editor view of the binary |
| Console | Offers an IPython terminal for scripting |
| Strings | Shows strings found in the binary |
| Patches | Displays applied binary patches |

You can open and arrange these views to suit your workflow by dragging and dropping their title bars.

Sources: [docs/quickstart.rst:36-48]()

## Navigation and Analysis

### Command Palette

Press `Ctrl+Shift+P` to open the Command Palette, which provides quick access to most functions in angr-management.

Sources: [docs/quickstart.rst:50-52]()

### Goto Anything

Double-tap the `Shift` key to open the Goto Anything dialog, which allows you to quickly navigate to functions using fuzzy search.

Sources: [docs/quickstart.rst:54-56]()

### Analysis Operations

Common operations for binary analysis include:

1. Generating a control flow graph (automatic on load)
2. Decompiling functions (right-click a function and select "Decompile")
3. Running symbolic execution (use the SymEx view)
4. Analyzing strings (use the Strings view)
5. Applying patches (right-click in disassembly or decompilation)

## Plugins and Extensions

angr-management includes a plugin system that allows extending functionality:

1. Access plugins through the "Plugins > Manage Plugins" menu
2. Enable or disable individual plugins
3. Install custom plugins by placing them in the appropriate plugins directory

```mermaid
flowchart LR
    PluginManager["Plugin Manager\n(Plugins Menu)"] --> DiscoverPlugins["Discover Plugins\n(Built-in & User)"]
    DiscoverPlugins --> EnablePlugins["Enable/Disable Plugins"]
    EnablePlugins --> PluginFeatures["Plugin Features\n- New Views\n- Context Menu Items\n- Analysis Tools"]
    
    subgraph "Plugin Locations"
        BuiltIn["Built-in Plugins\n(angrmanagement/plugins)"]
        User["User Plugins\n(~/.local/share/angr-management/plugins)"]
    end
    
    DiscoverPlugins --> BuiltIn
    DiscoverPlugins --> User
```

Sources: [docs/quickstart.rst:58-67](), [angrmanagement/plugins/plugin_description.py:1-104]()

## Troubleshooting

If you encounter issues:

1. Check that your Python version is 3.10 or newer
2. Ensure all dependencies are correctly installed
3. For development installations, run the setup script again to update dependencies
4. Check for any error messages in the console output
5. Visit the [angr-management GitHub repository](https://github.com/angr/angr-management) for known issues and solutions

Sources: [pyproject.toml:9-37](), [docs/quickstart.rst:26-34]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/data/jobs/cfg_generation.py](angrmanagement/data/jobs/cfg_generation.py)
- [angrmanagement/data/jobs/code_tagging.py](angrmanagement/data/jobs/code_tagging.py)
- [angrmanagement/data/jobs/ddg_generation.py](angrmanagement/data/jobs/ddg_generation.py)
- [angrmanagement/data/jobs/job.py](angrmanagement/data/jobs/job.py)
- [angrmanagement/data/jobs/prototype_finding.py](angrmanagement/data/jobs/prototype_finding.py)
- [angrmanagement/data/jobs/simgr_explore.py](angrmanagement/data/jobs/simgr_explore.py)
- [angrmanagement/data/jobs/simgr_step.py](angrmanagement/data/jobs/simgr_step.py)
- [angrmanagement/data/jobs/variable_recovery.py](angrmanagement/data/jobs/variable_recovery.py)
- [angrmanagement/data/jobs/vfg_generation.py](angrmanagement/data/jobs/vfg_generation.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)
- [pyproject.toml](pyproject.toml)

</details>



## Introduction and Purpose

This document provides an overview of the fundamental systems that power angr-management, the official GUI for the angr binary analysis framework. These core systems form the foundation of the application architecture, managing everything from UI rendering to binary analysis execution.

This page focuses on the high-level overview of how these systems work together. For details about the user interface components built on top of these systems, see [User Interface](#3). For specific implementation details about individual components, refer to their dedicated pages: [Main Window and Workspace](#2.1), [Instance and Data Model](#2.2), [Configuration System](#2.3), [Job System](#2.4), and [Plugin System](#2.5).

## System Architecture Overview

### High-Level Architecture Diagram

```mermaid
graph TD
    MainApp["Main Application Entry Point"] --> MainWindow["MainWindow class"]
    MainWindow --> Workspace["Workspace class"]
    
    Workspace --> Instance["Instance class <br> (Data Model)"]
    Workspace --> ViewManager["ViewManager class <br> (UI Panels)"]
    Workspace --> PluginManager["PluginManager class"]
    Workspace --> JobManager["JobManager class <br> (Background Tasks)"]
    Workspace --> CommandManager["CommandManager class"]
    
    Instance --> Project["angr.Project object"]
    Instance --> KB["KnowledgeBase object"]
    Instance --> CFG["CFG object <br> (Control Flow Graph)"]
    Instance --> ObjectContainers["ObjectContainer instances"]
    
    MainWindow --- Conf["Conf class <br> (Configuration)"]
```

Sources: [angrmanagement/ui/main_window.py:137-195](), [angrmanagement/ui/workspace.py:91-130](), [angrmanagement/data/instance.py:30-50]()

The architecture follows a hierarchical organization where:
1. The `MainWindow` creates and holds a `Workspace` instance
2. The `Workspace` manages several core subsystems
3. Each subsystem provides specific functionality to the application

## Main Window

The `MainWindow` class serves as the primary UI controller for angr-management, initializing the application's visual components and handling top-level user interactions.

```mermaid
graph TD
    MainWindow["MainWindow class"] --> DockManager["CDockManager <br> (PySide6QtAds)"]
    MainWindow --> Workspace["workspace attribute"]
    MainWindow --> Menus["Menu objects"]
    MainWindow --> Toolbars["Toolbar objects"]
    MainWindow --> StatusBar["QAmStatusBar"]
    MainWindow --> ProgressDialog["ProgressDialog"]
    
    Menus --> FileMenu["FileMenu"]
    Menus --> AnalyzeMenu["AnalyzeMenu"]
    Menus --> ViewMenu["ViewMenu"]
    Menus --> PluginMenu["PluginMenu"]
    Menus --> HelpMenu["HelpMenu"]
    
    Toolbars --> FileToolbar["FileToolbar"]
    Toolbars --> DebugToolbar["DebugToolbar"]
    Toolbars --> FeatureMapToolbar["FeatureMapToolbar"]
```

Sources: [angrmanagement/ui/main_window.py:137-195](), [angrmanagement/ui/main_window.py:270-292](), [angrmanagement/ui/main_window.py:334-346]()

Key responsibilities:
- Creates and manages the docking framework for UI panels
- Initializes the workspace and its subsystems
- Sets up menus, toolbars, and status indicators
- Registers application-wide commands
- Handles file loading operations
- Manages project loading/saving operations
- Controls application lifecycle (startup/shutdown)

The `MainWindow` initializes the dock manager system from PySide6QtAds, which provides the docking capabilities that allow views to be arranged, tabbed, and floated.

## Workspace

The `Workspace` class serves as the central coordinator for the application, managing various subsystems and coordinating their interactions.

```mermaid
graph TD
    Workspace["Workspace class"] --> Instance["main_instance <br> (Instance object)"]
    Workspace --> ViewManager["view_manager <br> (View management)"]
    Workspace --> PluginManager["plugins <br> (Extension management)"]
    Workspace --> JobManager["job_manager <br> (Background tasks)"]
    Workspace --> CommandManager["command_manager <br> (Command registry)"]
    
    ViewManager --> ViewCategories["View categories <br> (disassembly, functions, etc.)"]
    ViewManager --> ViewObjects["View objects <br> (DisassemblyView, CodeView, etc.)"]
    
    JobManager --> AnalysisJobs["Analysis Jobs <br> (CFG, Variable Recovery, etc.)"]
```

Sources: [angrmanagement/ui/workspace.py:91-130](), [angrmanagement/ui/workspace.py:395-437]()

Key responsibilities:
- Maintains the central `Instance` object containing analysis data
- Coordinates views through the `ViewManager`
- Schedules analysis jobs through the `JobManager`
- Handles plugins via the `PluginManager`
- Processes function selection and navigation events
- Initiates and coordinates analyses like CFG generation
- Provides methods for refreshing and reloading views

The `Workspace` acts as the coordination hub between the data model (`Instance`), the UI views, and the analysis jobs. It provides methods for common operations like creating views, refreshing data, and managing the analysis workflow.

## Instance and Data Model

The `Instance` class serves as the primary data model for angr-management, containing the angr project, knowledge base, and analysis results.

```mermaid
graph TD
    Instance["Instance class"] --> ObjectContainers["ObjectContainer instances"]
    
    ObjectContainers --> ProjectContainer["project (angr.Project)"]
    ObjectContainers --> CFGContainer["cfg (CFG model)"]
    ObjectContainers --> CFBContainer["cfb (CFBlanket)"]
    ObjectContainers --> SimgrsContainer["simgrs (SimulationManager list)"]
    ObjectContainers --> StatesContainer["states (SimState list)"]
    ObjectContainers --> PatchesContainer["patches (Patches object)"]
    ObjectContainers --> TracesContainer["traces (Trace list)"]
    
    Instance --> KB["Knowledge Base <br> (Functions, CFG data, etc.)"]
    Instance --> PseudocodeVariableKB["pseudocode_variable_kb"]
    Instance --> BreakpointManager["breakpoint_mgr"]
    Instance --> DebuggerManager["debugger_mgr"]
```

Sources: [angrmanagement/data/instance.py:30-50](), [angrmanagement/data/instance.py:62-79]()

The `Instance` class uses `ObjectContainer` wrappers to implement the observer pattern, allowing UI components to subscribe to changes in the underlying data. When an analysis result changes, the UI can automatically update to reflect the new data.

Key container registrations:
```python
self.register_container("project", lambda: None, angr.Project | None, "The current angr project")
self.register_container("cfg", lambda: None, angr.knowledge_plugins.cfg.CFGModel | None, "The current CFG")
self.register_container("cfb", lambda: None, angr.analyses.cfg.CFBlanket | None, "The current CFBlanket")
self.register_container("simgrs", list, list[angr.SimulationManager], "Global simulation managers list")
self.register_container("states", list, list[angr.SimState], "Global states list")
self.register_container("traces", list, list[Trace], "Global traces list")
```

The containers provide a notification mechanism, allowing views to subscribe to data changes. When data is updated, the views automatically refresh.

## Job System

The Job System manages background tasks for long-running analyses, keeping the UI responsive while computationally intensive operations run in the background.

```mermaid
graph TD
    JobManager["JobManager class"] --> Job["Job class <br> (Abstract Base)"]
    
    Job --> InstanceJob["InstanceJob class"]
    
    InstanceJob --> CFGGenerationJob["CFGGenerationJob"]
    InstanceJob --> VariableRecoveryJob["VariableRecoveryJob"]
    InstanceJob --> CodeTaggingJob["CodeTaggingJob"]
    InstanceJob --> FlirtSignatureJob["FlirtSignatureRecognitionJob"]
    InstanceJob --> PrototypeFindingJob["PrototypeFindingJob"]
    InstanceJob --> LoadBinaryJob["LoadBinaryJob"]
    
    Job --> JobState["JobState enum <br> (PENDING, RUNNING, FINISHED, etc.)"]
    JobManager --> JobContext["JobContext <br> (Progress reporting)"]
```

Sources: [angrmanagement/data/jobs/job.py:51-114](), [angrmanagement/data/jobs/cfg_generation.py:19-96](), [angrmanagement/data/jobs/variable_recovery.py:14-98]()

The job system is built around the base `Job` class, which defines the interface for all background tasks:

```python
class Job:
    def __init__(self, name: str, on_finish: Callable[[Any], None] | None = None, blocking: bool = False) -> None:
        self.name = name
        self.progress_percentage = 0.0
        self.last_text = None
        self.start_at = 0.0
        self.blocking = blocking
        self.cancelled = False
        self.result = None
        self._on_finish = on_finish
```

Common job types include:
- `CFGGenerationJob`: Creates control flow graphs
- `VariableRecoveryJob`: Identifies variables and their usage
- `CodeTaggingJob`: Adds semantic tags to functions
- `FlirtSignatureJob`: Recognizes standard library functions
- `LoadBinaryJob`: Loads a binary into angr
- `SimgrStepJob` and `SimgrExploreJob`: Manages symbolic execution

Jobs provide progress updates to the UI and can be cancelled by the user. When a job completes, it triggers a completion callback that often updates the UI to reflect the analysis results.

## Plugin System

The Plugin System enables extending angr-management with custom functionality through a modular architecture.

```mermaid
graph TD
    PluginManager["PluginManager class"] --> BasePlugin["BasePlugin class <br> (Abstract Base)"]
    
    PluginManager --> PluginDiscovery["Plugin discovery mechanism"]
    PluginManager --> PluginDescription["PluginDescription class"]
    
    BasePlugin --> PluginLifecycle["Plugin lifecycle <br> (setup, teardown)"]
    BasePlugin --> PluginHandlers["Event handlers <br> (on_workspace_initialized, etc.)"]
    
    PluginDescription --> PluginMetadata["Plugin metadata <br> (name, version, etc.)"]
    PluginDescription --> Entrypoints["Entrypoints <br> (Plugin class references)"]
```

Sources: [angrmanagement/plugins/plugin_description.py:7-104]()

The `PluginDescription` class defines the metadata for plugins:
```python
class PluginDescription:
    def __init__(self) -> None:
        # Metadata
        self.plugin_metadata_version: int = None
        # Plugin info
        self.name: str = ""
        self.shortname: str = ""
        self.version: str = ""
        self.description: str = ""
        self.entrypoints: list[str] = []
        # ...additional fields...
```

Plugins can extend the application in various ways:
- Add new views
- Integrate with existing views
- Add menu items and context menus
- Provide new analysis capabilities
- Register custom commands

The plugin system provides a well-defined integration point for third-party extensions, making angr-management highly extensible.

## Data Flow in Analysis Operations

The following diagram illustrates how data flows through the system during a typical analysis operation:

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant Workspace
    participant JobManager
    participant Job as Analysis Job
    participant Instance
    participant Project as angr.Project
    
    UI->>Workspace: Request analysis (e.g., CFG generation)
    Workspace->>JobManager: Create & schedule job
    JobManager->>Job: Start job in worker thread
    Job->>Project: Run analysis
    Project-->>Job: Return analysis result
    Job-->>Instance: Update data model
    Instance-->>UI: Notify UI of changes (via observers)
    UI->>UI: Update display
```

Sources: [angrmanagement/ui/workspace.py:224-234](), [angrmanagement/data/jobs/cfg_generation.py:48-66]()

This pattern ensures the UI remains responsive during long-running analyses while providing progress updates and enabling cancellation.

## Function Management System

The Functions View uses a specialized component called `QFunctionTable` to display and manage functions in the binary.

```mermaid
graph TD
    FunctionsView["FunctionsView class"] --> QFunctionTable["QFunctionTable class"]
    
    QFunctionTable --> QFunctionTableModel["QFunctionTableModel <br> (Data handling)"]
    QFunctionTable --> QFunctionTableView["QFunctionTableView <br> (UI rendering)"]
    QFunctionTable --> QFunctionTableFilterBox["QFunctionTableFilterBox <br> (Search)"]
    
    QFunctionTableModel --> FunctionList["Function list from Instance"]
    QFunctionTableView --> SelectionCallbacks["Selection callbacks"]
    
    QFunctionTableModel --- Headers["Fixed columns: <br> Name, Tags, Address, Binary, Size, etc."]
    QFunctionTableModel --- PluginColumns["Plugin-provided columns"]
```

Sources: [angrmanagement/ui/widgets/qfunction_table.py:39-184](), [angrmanagement/ui/widgets/qfunction_table.py:447-596](), [angrmanagement/ui/views/functions_view.py:16-86]()

The function table provides:
- Display of all functions in the binary
- Sorting by various attributes (name, address, size, etc.)
- Filtering by name or other attributes
- Color-coding based on function type (PLT, syscall, etc.)
- Plugin-extensible columns
- Context menu actions for functions

When a function is selected in the table, the selection is propagated to the workspace, which then updates other views to display that function.

## Summary

The core systems of angr-management work together to provide a powerful and extensible environment for binary analysis:

1. The `MainWindow` provides the overall UI container and application lifecycle
2. The `Workspace` coordinates all subsystems and manages workflow
3. The `Instance` maintains the data model with observable containers
4. The Job System handles background tasks for long-running analyses
5. The Plugin System enables extending the application with custom functionality
6. The View System displays different aspects of the binary

These systems are designed with a clear separation of concerns:
- The data model (Instance) is separated from the presentation (Views)
- Long-running operations (Jobs) run in the background to keep the UI responsive
- Components communicate through well-defined interfaces and events
- The architecture is extensible through plugins

Sources: [angrmanagement/ui/main_window.py:137-195](), [angrmanagement/ui/workspace.py:91-130](), [angrmanagement/data/instance.py:30-50](), [angrmanagement/data/jobs/job.py:51-114]()

---

# Page: Main Window and Workspace

# Main Window and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)

</details>



This page documents the main window and workspace components of angr-management. These two core components form the foundation of the user interface, providing a framework for hosting and coordinating views, plugins, and analysis tasks. For information about the data model, see [Instance and Data Model](#2.2).

## Overview

The Main Window is the top-level container of the application, providing menus, toolbars, and a dock-based UI framework. The Workspace is the central coordinator that manages the active project, views, plugins, and analysis tasks.

```mermaid
graph TD
    subgraph "Main Window Components"
        MainWindow["MainWindow"] --> DockManager["QtAds.CDockManager <br> (Docking System)"]
        MainWindow --> Menus["Application Menus <br> (File, View, Analyze, etc.)"]
        MainWindow --> Toolbars["Toolbars <br> (File, Debug, etc.)"]
        MainWindow --> StatusBar["Status Bar <br> (Job Status)"]
        MainWindow --> Workspace["Workspace <br> (Project Environment)"]
    end
    
    subgraph "Workspace Components"
        Workspace --> ViewManager["ViewManager <br> (UI Panel Coordination)"]
        Workspace --> JobManager["JobManager <br> (Background Tasks)"]
        Workspace --> CommandManager["CommandManager <br> (User Commands)"]
        Workspace --> PluginManager["PluginManager <br> (Extensions)"]
        Workspace --> MainInstance["Instance <br> (Data Model)"]
    end
    
    ViewManager --> Views["Views <br> (Disassembly, Functions, etc.)"]
    MainWindow -- "Initializes" --> Workspace
```

Sources: [angrmanagement/ui/main_window.py:137-187](), [angrmanagement/ui/workspace.py:91-146]()

## Main Window

The MainWindow class (`angrmanagement/ui/main_window.py`) is the core UI container for the application. It serves as the primary window that users interact with and provides a framework for hosting various UI components.

### Structure and Components

The MainWindow contains several key components:

1. **Dock Manager**: A QtAdvancedDocking system that allows flexible arrangement of views
2. **Menus**: File, View, Analyze, Plugin, and Help menus
3. **Toolbars**: File operations, debugging, and feature mapping tools
4. **Status Bar**: Displays job progress and application status
5. **Workspace**: The central coordinator for project-related operations

```mermaid
classDiagram
    class MainWindow {
        +Workspace workspace
        +QtAds.CDockManager dock_manager
        +ToolbarManager toolbar_manager
        +JobManager job_manager
        +initialize()
        +open_file_button()
        +save_database()
        +load_database()
        +run_analysis()
        +show_command_palette()
    }
    
    class QMainWindow {
        +setWindowTitle()
        +menuBar()
        +setCentralWidget()
    }
    
    QMainWindow <|-- MainWindow
    MainWindow o-- Workspace
    MainWindow o-- "QtAds.CDockManager" : contains
    MainWindow o-- "ToolbarManager" : contains
    MainWindow o-- "QAmStatusBar" : contains
    MainWindow o-- "ProgressDialog" : contains
```

Sources: [angrmanagement/ui/main_window.py:137-157]()

### Initialization Process

When the MainWindow is created, it follows this initialization sequence:

1. Setup window properties (icon, title)
2. Initialize the workspace
3. Setup status indicators for job progress
4. Initialize toolbars (File, Debug, FeatureMap)
5. Setup menus (File, View, Analyze, Plugin, Help)
6. Initialize plugins through the workspace
7. Register commands for various actions
8. Initialize shortcuts for navigation and debugging
9. Load FLIRT signatures and library documentation

Sources: [angrmanagement/ui/main_window.py:142-194]()

### Menu Structure

The MainWindow initializes several menus that provide access to core functionality:

| Menu     | Purpose                                          | Key Functions                                  |
|----------|--------------------------------------------------|------------------------------------------------|
| File     | Binary and project management                    | Open/Load/Save files and databases             |
| View     | Managing UI components and layouts               | Show/Hide views, navigate between views        |
| Analyze  | Running binary analysis operations               | CFG generation, decompilation, variable recovery |
| Plugin   | Access to plugin functionality                   | Plugin-specific features                       |
| Help     | Documentation and about information              | View docs, show about dialog                   |

Sources: [angrmanagement/ui/main_window.py:278-292]()

### Command Registration

The MainWindow registers commands that can be accessed through menus, shortcuts, or the command palette. These commands provide access to functionality like:

- File operations (open, load, save)
- View management (showing and hiding views)
- Analysis operations (decompilation, CFG generation)
- Navigation (jumping to addresses)

Sources: [angrmanagement/ui/main_window.py:495-543]()

## Workspace

The Workspace (`angrmanagement/ui/workspace.py`) is the central coordination layer that manages the active project, views, plugins, and analysis tasks. It serves as a bridge between the UI and the underlying angr engine.

### Structure and Components

The Workspace contains several key components:

1. **Instance**: The data model containing the angr project and analysis results
2. **ViewManager**: Manages UI views (disassembly, functions, etc.)
3. **JobManager**: Coordinates background tasks like CFG generation
4. **PluginManager**: Handles plugin discovery and lifecycle
5. **CommandManager**: Manages commands that can be executed by users

```mermaid
classDiagram
    class Workspace {
        +Instance main_instance
        +ViewManager view_manager
        +JobManager job_manager
        +PluginManager plugins
        +CommandManager command_manager
        +reload()
        +refresh()
        +run_analysis()
        +generate_cfg()
        +jump_to()
        +decompile_function()
    }
    
    class Instance {
        +ObjectContainer project
        +ObjectContainer cfg
        +ObjectContainer cfb
        +ObjectContainer patches
        +initialize()
    }
    
    class ViewManager {
        +List~BaseView~ views
        +Dict views_by_category
        +add_view()
        +remove_view()
        +raise_view()
    }
    
    Workspace o-- Instance : manages
    Workspace o-- ViewManager : coordinates
    Workspace o-- JobManager : schedules tasks
    Workspace o-- PluginManager : manages extensions
    Workspace o-- CommandManager : handles commands
```

Sources: [angrmanagement/ui/workspace.py:91-146]()

### View Management

The Workspace manages various views that provide different perspectives on the binary:

1. **Disassembly View**: Shows assembly code in graph or linear format
2. **Functions View**: Lists functions in the binary
3. **Code View**: Shows decompiled C-like code
4. **Hex View**: Provides a hex editor for binary data
5. **Strings View**: Shows strings found in the binary
6. **Console View**: Provides an IPython console for scripting

The Workspace handles:
- Adding/removing views
- Raising views to the front
- Coordinating view updates
- Relaying events (e.g., function selection) to appropriate views

Sources: [angrmanagement/ui/workspace.py:363-394](), [angrmanagement/ui/workspace.py:772-858]()

### Default View Layout

The Workspace initializes with a set of default views arranged in a predefined layout:

```mermaid
graph TB
    subgraph "Main Window Layout"
        subgraph "Left Dock"
            Functions["FunctionsView <br> (Function Listing)"]
        end
        
        subgraph "Center Dock"
            Disassembly["DisassemblyView <br> (Graph/Linear)"]
            Hex["HexView <br> (Binary Data)"]
            Code["CodeView <br> (Decompiler)"]
        end
        
        subgraph "Bottom Dock (Minimized)"
            Console["ConsoleView <br> (IPython)"]
            Log["LogView <br> (Messages)"]
            Jobs["JobsView <br> (Background Tasks)"]
        end
    end
```

Sources: [angrmanagement/ui/workspace.py:118-141]()

### Analysis Workflows

The Workspace coordinates analysis tasks through the JobManager:

1. **CFG Generation**: Creates a control flow graph of the binary
2. **Variable Recovery**: Identifies variables in functions
3. **FLIRT Signature Recognition**: Identifies library functions
4. **Decompilation**: Converts assembly to C-like code
5. **API Deobfuscation**: Identifies obfuscated API calls
6. **Code Tagging**: Tags functions with properties (crypto, compression, etc.)

These analyses are configured through the AnalysisOptionsDialog and executed as background jobs.

Sources: [angrmanagement/ui/workspace.py:518-546](), [angrmanagement/ui/workspace.py:224-318]()

### Navigation Capabilities

The Workspace provides methods to navigate through the binary:

- `jump_to(addr)`: Navigates to a specific address
- `on_function_selected(func)`: Displays a selected function
- `decompile_function(func)`: Shows decompiled code for a function
- `view_proximity_for_current_function()`: Shows function relationships

Sources: [angrmanagement/ui/workspace.py:456-462](), [angrmanagement/ui/workspace.py:631-657]()

## Instance Integration

The Workspace manages an Instance object that serves as the data model for the application. Key aspects of this integration include:

1. **Project Initialization**: Setting up the angr project when a binary is loaded
2. **Data Containers**: Managing containers for project, CFG, functions, etc.
3. **Event Propagation**: Relaying events from the data model to views
4. **Analysis Results**: Storing and accessing analysis results

```mermaid
graph TD
    subgraph "Data Flow in angr-management"
        Workspace["Workspace"] --> Instance["Instance <br> (Data Model)"]
        Instance --> Project["angr.Project <br> (Binary Analysis)"]
        Instance --> KB["Knowledge Base <br> (Analysis Results)"]
        Instance --> CFG["Control Flow Graph"]
        Instance --> Functions["Function Manager"]
        
        Project --> Loader["CLE Loader <br> (Binary Loading)"]
        KB --> Comments["Comments"]
        KB --> Patches["Patches"]
        
        Workspace --> Views["UI Views"]
        Views --> UserActions["User Actions"]
        UserActions --> Workspace
        
        Instance -- "Event Notifications" --> Views
    end
```

Sources: [angrmanagement/ui/workspace.py:107-115](), [angrmanagement/data/instance.py:30-108]()

## Function Table Integration

The Functions View displays a table of functions in the binary. This view is tightly integrated with the Workspace and Instance:

1. **Data Source**: Functions from the Instance's knowledge base
2. **Selection Events**: Function selection events propagate to the Workspace
3. **Filtering**: Functions can be filtered by name, address, or tags
4. **Sorting**: Functions can be sorted by various properties

```mermaid
classDiagram
    class FunctionsView {
        +QFunctionTable _function_table
        +reload()
        +refresh()
        +subscribe_func_select()
    }
    
    class QFunctionTable {
        +QFunctionTableView _table_view
        +QFunctionTableFilterBox _filter_box
        +function_manager
        +refresh()
        +filter_functions()
    }
    
    class QFunctionTableView {
        +QFunctionTableModel _model
        +function_manager
        +filter()
        +load_functions()
    }
    
    class QFunctionTableModel {
        +func_list
        +filter()
        +data()
        +sort()
    }
    
    FunctionsView o-- QFunctionTable : contains
    QFunctionTable o-- QFunctionTableView : contains
    QFunctionTableView o-- QFunctionTableModel : uses
    FunctionsView -- Workspace : communicates with
```

Sources: [angrmanagement/ui/views/functions_view.py:16-85](), [angrmanagement/ui/widgets/qfunction_table.py:447-596]()

## Common Workflows

### Opening a Binary

The workflow for opening a binary involves several components:

1. User triggers open file action from MainWindow
2. MainWindow gets file path from dialog
3. MainWindow creates LoadBinaryJob
4. JobManager executes the job
5. Instance receives project initialization
6. Workspace triggers analysis (CFG generation)
7. Views are updated with new data

Sources: [angrmanagement/ui/main_window.py:607-731]()

### Running Analysis

The workflow for running analysis:

1. User triggers analysis from menu/command
2. Workspace shows AnalysisOptionsDialog
3. User configures analysis options
4. Workspace creates analysis jobs (CFG, variable recovery, etc.)
5. JobManager executes jobs in background
6. Progress is shown in status bar
7. Results are stored in Instance
8. Views are updated with results

Sources: [angrmanagement/ui/workspace.py:518-546](), [angrmanagement/ui/workspace.py:224-318]()

### Navigation Between Views

The workflow for navigating between views:

1. User selects a function in Functions View
2. FunctionsView notifies Workspace
3. Workspace updates current view or creates appropriate view
4. View jumps to selected function
5. User can navigate through code in the view
6. Jump history is maintained for backward/forward navigation

Sources: [angrmanagement/ui/workspace.py:456-462](), [angrmanagement/ui/workspace.py:183-203]()

## Conclusion

The Main Window and Workspace form the core UI framework of angr-management. The Main Window provides the container and user interface elements, while the Workspace coordinates the data model, views, and analysis tasks. Together, they create an integrated environment for binary analysis using angr.

---

# Page: Instance and Data Model

# Instance and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/data/jobs/cfg_generation.py](angrmanagement/data/jobs/cfg_generation.py)
- [angrmanagement/data/jobs/code_tagging.py](angrmanagement/data/jobs/code_tagging.py)
- [angrmanagement/data/jobs/ddg_generation.py](angrmanagement/data/jobs/ddg_generation.py)
- [angrmanagement/data/jobs/job.py](angrmanagement/data/jobs/job.py)
- [angrmanagement/data/jobs/prototype_finding.py](angrmanagement/data/jobs/prototype_finding.py)
- [angrmanagement/data/jobs/simgr_explore.py](angrmanagement/data/jobs/simgr_explore.py)
- [angrmanagement/data/jobs/simgr_step.py](angrmanagement/data/jobs/simgr_step.py)
- [angrmanagement/data/jobs/variable_recovery.py](angrmanagement/data/jobs/variable_recovery.py)
- [angrmanagement/data/jobs/vfg_generation.py](angrmanagement/data/jobs/vfg_generation.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)

</details>



## Purpose and Scope

This page documents the Instance class and data model in angr-management, which forms the central foundation for managing analysis data and state. This system provides a reactive data architecture that enables UI components to respond to changes in the underlying analysis data.

For information about the workspace and how it uses the Instance, see [Main Window and Workspace](#2.1). For details on how background tasks update the data model, see [Job System](#2.4).

## Overview

The Instance class serves as the central repository that maintains:
1. The angr Project object
2. Analysis results (CFG, functions, etc.)
3. Program state information
4. Knowledge Base data
5. Observable data containers that notify subscribers of changes

```mermaid
graph TD
    subgraph "Instance Data Model"
        Instance["Instance"] --> Project["project <br> (angr.Project)"]
        Instance --> CFG["cfg <br> (Control Flow Graph)"]
        Instance --> CFB["cfb <br> (CFG Blanket)"]
        Instance --> KB["Knowledge Base <br> (kb)"]
        Instance --> PVarKB["pseudocode_variable_kb <br> (Specialized KB)"]
        Instance --> BpMgr["breakpoint_mgr <br> (BreakpointManager)"]
        Instance --> DebugMgr["debugger_mgr <br> (DebuggerManager)"]
        Instance --> DebugListMgr["debugger_list_mgr"]
        
        KB --> Functions["functions <br> (FunctionManager)"]
        KB --> Comments["comments <br> (Comments Dict)"]
        KB --> Patches["patches <br> (Patch Manager)"]
        
        Project --> Loader["loader <br> (CLE Loader)"]
        Project --> AnalysisCenter["analyses <br> (Analysis Center)"]
    end
    
    Instance --> ExtraContainers["extra_containers <br> (Dynamic Registry)"]
    
    subgraph "Observable Containers"
        ExtraContainers --> SimGRs["simgrs <br> (Simulation Managers)"]
        ExtraContainers --> States["states <br> (Program States)"]
        ExtraContainers --> Traces["traces <br> (Execution Traces)"]
        ExtraContainers --> Log["log <br> (Log Records)"]
        ExtraContainers --> CurrentTrace["current_trace"]
    end
    
    style Instance fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [angrmanagement/data/instance.py:30-300]()

## Instance Class

The Instance class is the primary data model in angr-management. It encapsulates the angr Project, analysis results, and provides a container system for reactive data binding.

### Core Properties and Containers

The Instance class maintains several key object containers that form the backbone of angr-management's data model:

| Container | Type | Description |
|-----------|------|-------------|
| `project` | `angr.Project` | The current angr project object |
| `cfg` | `angr.analyses.cfg.CFGModel` | Control Flow Graph model |
| `cfb` | `angr.analyses.cfg.CFBlanket` | CFG Blanket (simplified CFG representation) |
| `kb` | `angr.KnowledgeBase` | Knowledge Base storing analysis results |
| `simgrs` | `list[angr.SimulationManager]` | Simulation managers for symbolic execution |
| `states` | `list[angr.SimState]` | Program states list |
| `traces` | `list[Trace]` | Execution traces |
| `patches` | N/A | Notifier for code patches |

Sources: [angrmanagement/data/instance.py:62-78]()

### Object Container System

The Instance implements a reactive data model using the `ObjectContainer` class. This system allows UI components to subscribe to changes in data objects and receive notifications when those objects change.

```mermaid
sequenceDiagram
    participant View as "UI View"
    participant Instance
    participant Container as "ObjectContainer"
    participant Data as "Data Object"
    participant Job as "Analysis Job"
    
    View->>Instance: Subscribe to data changes
    Instance->>Container: Register subscriber callback
    
    Job->>Instance: Modify data
    Instance->>Container: Update contained object
    Container->>Container: Detect change
    Container->>View: Notify of change
    View->>View: Update UI
```

The registration of containers is handled through the `register_container` method:

```python
def register_container(self, name: str, default_val_func, ty, description: str, logging_permitted: bool = True)
```

Sources: [angrmanagement/data/instance.py:165-177]()

## Data Model Integrations

### Knowledge Base Integration

The Instance provides direct access to the angr Knowledge Base (`kb`), which stores analysis results like functions, comments, and patches. When the project is initialized, the Instance also initializes a specialized `pseudocode_variable_kb` for storing pseudocode-specific variable information.

```python
def initialize_pseudocode_variable_kb(self) -> None:
    self.pseudocode_variable_kb = KnowledgeBase(self.project.am_obj, name="pseudocode_variable_kb")
```

Sources: [angrmanagement/data/instance.py:188-189]()

### Callback System

The Instance manages several callback systems for UI interactions:

1. `insn_backcolor_callback`: For customizing instruction background colors
2. `label_rename_callback`: For handling label/symbol renaming
3. `set_comment_callback`: For setting comments
4. `handle_comment_changed_callback`: For responding to comment changes

Sources: [angrmanagement/data/instance.py:89-92](), [angrmanagement/data/instance.py:138-160]()

## Job System Integration

The Instance serves as the central data store that jobs operate on. Jobs receive an Instance reference and update its contents as they run.

```mermaid
flowchart TD
    subgraph "Job System"
        Job["Job Base Class"]
        InstanceJob["InstanceJob"]
        CFGJob["CFGGenerationJob"]
        VarRecJob["VariableRecoveryJob"]
        CodeTagJob["CodeTaggingJob"]
        
        Job --> InstanceJob
        InstanceJob --> CFGJob
        InstanceJob --> VarRecJob
        InstanceJob --> CodeTagJob
    end
    
    subgraph "Data Model"
        Instance["Instance"]
        Project["project"]
        CFG["cfg"]
        KB["kb"]
    end
    
    InstanceJob -->|"operates on"| Instance
    CFGJob -->|"updates"| CFG
    VarRecJob -->|"updates"| KB
    CodeTagJob -->|"updates"| KB
    
    Instance -->|"contains"| Project
    Instance -->|"contains"| CFG
    Instance -->|"contains"| KB
```

Common job types that update the Instance include:

1. **CFG Generation**: Updates the Instance's `cfg` container
2. **Variable Recovery**: Updates function variable information in the KB
3. **Code Tagging**: Updates function tags in the KB

Sources: [angrmanagement/data/jobs/cfg_generation.py:19-96](), [angrmanagement/data/jobs/variable_recovery.py:14-98](), [angrmanagement/data/jobs/code_tagging.py:12-32]()

## Workspace and View Integration

The Instance is primarily consumed by the Workspace, which makes it available to individual Views. Views subscribe to changes in the Instance's data containers to stay updated.

```mermaid
graph TD
    subgraph "Main Window"
        Workspace["Workspace"]
    end
    
    subgraph "Views"
        DisasmView["DisassemblyView"]
        FuncView["FunctionsView"]
        CodeView["CodeView"]
        HexView["HexView"]
    end
    
    subgraph "Data Model"
        Instance["Instance"]
        CFG["cfg"]
        KB["kb"]
        Functions["functions"]
    end
    
    Workspace -->|"maintains"| Instance
    
    DisasmView -->|"subscribes to"| CFG
    FuncView -->|"subscribes to"| Functions
    
    Instance -->|"contains"| CFG
    Instance -->|"contains"| KB
    KB -->|"contains"| Functions
    
    Workspace -->|"provides instance to"| DisasmView
    Workspace -->|"provides instance to"| FuncView
    Workspace -->|"provides instance to"| CodeView
    Workspace -->|"provides instance to"| HexView
```

The Workspace and Views interact with the Instance as follows:

1. The Workspace maintains a main Instance object
2. Views are created with a reference to this Instance
3. Views subscribe to relevant data containers in the Instance
4. When data changes (e.g., due to a completed job), Views are notified and update themselves

Sources: [angrmanagement/ui/workspace.py:108-115](), [angrmanagement/ui/views/functions_view.py:27]()

## Function View Example

The Functions View provides a concrete example of how views interact with the Instance data model. The view maintains a QFunctionTable widget that displays functions from the Instance's knowledge base:

```python
def reload(self) -> None:
    if not self.instance.cfg.am_none:
        self._function_table.function_manager = self.instance.kb.functions
```

When the CFG is updated (typically by a CFGGenerationJob), the view is notified and reloads its data from the Instance.

Sources: [angrmanagement/ui/views/functions_view.py:52-54](), [angrmanagement/ui/widgets/qfunction_table.py:448-597]()

## Debugging and Breakpoint Management

The Instance class provides integrated support for debugging and breakpoints:

```python
def add_breakpoint(self, obj: str | int, type_: str | None = None, size: int | None = None)
```

This allows for adding breakpoints on:
- Memory addresses
- Function names
- Global variables

The breakpoint manager and debugger managers within Instance handle the execution control when debugging.

Sources: [angrmanagement/data/instance.py:223-267]()

## Benefits of the Instance Data Model

The Instance data model provides several key benefits:

1. **Separation of concerns**: Data storage is separated from UI logic
2. **Reactive updates**: UI components automatically update when data changes
3. **Centralized state**: All analysis data is accessible from a single point
4. **Observable pattern**: Components can subscribe only to the specific data they need
5. **Consistent access**: Jobs and views access data through the same interfaces

This design enables angr-management to maintain a responsive UI while performing complex binary analysis operations in the background.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/config/__init__.py](angrmanagement/config/__init__.py)
- [angrmanagement/config/color_schemes.py](angrmanagement/config/color_schemes.py)
- [angrmanagement/config/config_entry.py](angrmanagement/config/config_entry.py)
- [angrmanagement/config/config_manager.py](angrmanagement/config/config_manager.py)
- [angrmanagement/consts/__init__.py](angrmanagement/consts/__init__.py)
- [angrmanagement/plugins/binharness/run_target_dialog.py](angrmanagement/plugins/binharness/run_target_dialog.py)
- [angrmanagement/ui/css/__init__.py](angrmanagement/ui/css/__init__.py)
- [angrmanagement/ui/dialogs/about.py](angrmanagement/ui/dialogs/about.py)
- [angrmanagement/ui/dialogs/preferences.py](angrmanagement/ui/dialogs/preferences.py)
- [angrmanagement/ui/dialogs/welcome.py](angrmanagement/ui/dialogs/welcome.py)
- [angrmanagement/ui/toolbars/file_toolbar.py](angrmanagement/ui/toolbars/file_toolbar.py)
- [angrmanagement/ui/toolbars/function_table_toolbar.py](angrmanagement/ui/toolbars/function_table_toolbar.py)
- [angrmanagement/ui/widgets/qccode_highlighter.py](angrmanagement/ui/widgets/qccode_highlighter.py)
- [angrmanagement/ui/widgets/qfont_option.py](angrmanagement/ui/widgets/qfont_option.py)
- [angrmanagement/ui/widgets/qlog_widget.py](angrmanagement/ui/widgets/qlog_widget.py)
- [angrmanagement/ui/widgets/qminimap.py](angrmanagement/ui/widgets/qminimap.py)

</details>



The Configuration System in angr-management provides a centralized mechanism for managing application settings, preferences, and themes. It handles everything from UI appearance (fonts, colors, themes) to plugin configurations, file paths, and network settings. This document details how configurations are defined, stored, accessed, and modified within the application.

## Core Components

The Configuration System consists of several key components that work together to provide a complete configuration management solution:

```mermaid
graph TD
    A["ConfigurationManager"] --> B["Configuration Entries"]
    A --> C["Configuration Storage"]
    A --> D["Theme Management"]
    E["User Preferences Dialog"] --> A
    F["Application Components"] --> G["Global Conf Object"]
    G --> A
    D --> H["CSS Styling"]
    H --> I["UI Components"]
```

Sources: [angrmanagement/config/config_manager.py](), [angrmanagement/config/config_entry.py](), [angrmanagement/config/__init__.py]()

### Configuration Manager

The `ConfigurationManager` class ([angrmanagement/config/config_manager.py:322-748]()) serves as the central component that manages all configuration entries. It provides methods for loading, saving, and accessing configuration values throughout the application.

Key responsibilities include:
- Loading configuration entries from a TOML file
- Saving configuration entries to a TOML file
- Providing property-based access to configuration values
- Managing special configurations like fonts and their metrics
- Handling theme-specific configurations

### Configuration Entries

Configuration entries are defined by the `ConfigurationEntry` class ([angrmanagement/config/config_entry.py:38-78]()). Each entry has:
- A name (string identifier)
- A type (Python type like `str`, `int`, `QColor`, etc.)
- A current value
- A default value

Configuration entries support change notification through both:
- Qt signals: Using the `changed` signal that can be connected to slots
- Observer pattern: Using `am_subscribe()` and `am_unsubscribe()` methods

### Configuration Storage

Configurations are stored in a TOML file located in the platform-specific application configuration directory:
- Windows: `%APPDATA%\angr-management\config.toml`
- macOS: `~/Library/Application Support/angr-management/config.toml`
- Linux: `~/.config/angr-management/config.toml`

The global configuration instance is initialized in [angrmanagement/config/__init__.py:10-32]() by either:
1. Loading the existing configuration file, or
2. Creating a new instance with default values if the file doesn't exist

## Configuration Entry Types

The Configuration System manages a wide range of entry types, each with specific serialization and deserialization handling:

```mermaid
graph TD
    A["ConfigurationEntry"] --> B["Font Entries\n(QFont)"]
    A --> C["Color Entries\n(QColor)"]
    A --> D["Enum Entries\n(QFont.Weight, etc.)"]
    A --> E["Boolean Entries"]
    A --> F["String Entries"]
    A --> G["Path Entries"]
    A --> H["List Entries"]
    A --> I["Integer Entries"]

    B --> J["UI Fonts"]
    B --> K["Code Fonts"]
    B --> L["Disassembly Fonts"]

    C --> M["UI Colors"]
    C --> N["Theme Colors"]
    C --> O["Syntax Highlighting Colors"]

    F --> P["Plugin Settings"]
    F --> Q["Network Settings"]
```

Sources: [angrmanagement/config/config_manager.py:169-319](), [angrmanagement/config/config_manager.py:37-146]()

### Font Configurations

The system manages multiple font configurations for different parts of the application:
- `ui_default_font`: Default font for UI elements
- `tabular_view_font`: Font for tabular views like function tables
- `disasm_font`: Font for disassembly view
- `symexec_font`: Font for symbolic execution view
- `code_font`: Font for decompiled code view

Font entries are stored as `QFont` objects, with specialized parsers for serialization and deserialization. The system also caches font metrics to improve rendering performance.

### Color Configurations

Color configurations are stored as `QColor` objects and include:
- UI element colors (background, text, buttons)
- Component-specific colors (disassembly view, code view, hex view)
- Syntax highlighting colors for code and assembly

### Theme System

The application includes several built-in themes:
- Light (base theme)
- Dark
- Dracula
- Catppuccin Mocha

Each theme defines a comprehensive set of colors for all UI elements, stored in [angrmanagement/config/color_schemes.py:7-428]().

## User Preferences Dialog

The Preferences dialog ([angrmanagement/ui/dialogs/preferences.py:265-332]()) provides a graphical interface for users to customize application settings. It includes three main sections:

1. **OS Integration**: Settings for integrating with the operating system
2. **Theme and Colors**: Theme selection and color customization
3. **Style**: Font selection and other styling options

When opened, the dialog displays the current configuration values and allows users to modify them. Upon saving, it updates the global `Conf` object and persists changes to the configuration file.

### Theme and Colors Page

The Theme and Colors page ([angrmanagement/ui/dialogs/preferences.py:125-203]()) allows users to:
- Select from predefined themes (Light, Dark, Dracula, etc.)
- View and customize individual color settings
- See real-time previews of color changes

```mermaid
sequenceDiagram
    participant User
    participant PreferencesDialog as "Preferences Dialog"
    participant ConfigManager as "ConfigurationManager"
    participant ThemeSystem as "Theme System"
    participant UIComponents as "UI Components"
    
    User->>PreferencesDialog: Select theme
    PreferencesDialog->>ThemeSystem: Fetch theme colors
    ThemeSystem-->>PreferencesDialog: Return color scheme
    PreferencesDialog->>PreferencesDialog: Update UI with new colors
    User->>PreferencesDialog: Click "Save"
    PreferencesDialog->>ConfigManager: Update theme_name
    PreferencesDialog->>ConfigManager: Update theme colors
    ConfigManager->>UIComponents: Notify of theme change
    ConfigManager-->>User: Visual feedback (theme applied)
```

Sources: [angrmanagement/ui/dialogs/preferences.py:125-203](), [angrmanagement/config/color_schemes.py]()

## CSS and Theme Application

When a theme is selected or modified, the changes are applied to the UI through the CSS system:

1. The `refresh_theme()` function ([angrmanagement/ui/css/__init__.py:60-106]()) is called
2. It updates the application's palette with theme colors
3. It rebuilds the CSS stylesheet based on the selected theme
4. It resets code highlighting formats for the decompiler

This allows for consistent styling across all UI components without requiring each component to manually handle theme changes.

## Programmatic Access to Configurations

The global `Conf` object provides a simple interface for accessing and modifying configurations programmatically:

```python
from angrmanagement.config import Conf, save_config

# Access a configuration value
current_theme = Conf.theme_name
disasm_font = Conf.disasm_font

# Modify a configuration value
Conf.theme_name = "Dark"

# Subscribe to configuration changes
def on_theme_changed(new_theme):
    print(f"Theme changed to: {new_theme}")
Conf.connect("theme_name", on_theme_changed, init=True)

# Save changes to disk
save_config()
```

Configuration access is implemented through Python's property system, with `__getattr__` and `__setattr__` methods in the `ConfigurationManager` class ([angrmanagement/config/config_manager.py:511-529]()).

## Adding New Configuration Entries

New configuration entries can be added to the `ENTRIES` list in [angrmanagement/config/config_manager.py:170-319]() following this pattern:

```python
CE("entry_name", type, default_value)
```

The system will automatically handle serialization, deserialization, and property access for the new entry.

## Themes and Syntax Highlighting

The configuration system directly controls syntax highlighting for code and disassembly views:

1. Theme colors are defined in the configuration system
2. The `reset_formats()` function in [angrmanagement/ui/widgets/qccode_highlighter.py:40-86]() creates text formats from these colors
3. The `QCCodeHighlighter` class applies these formats to code elements based on their types

This tight integration ensures consistent styling across all code views in the application.

```mermaid
graph TD
    A["Configuration\nSystem"] --> B["Theme Colors"]
    B --> C["Code Highlighter\nFormats"]
    C --> D["Syntax\nHighlighting"]
    D --> E["Code View"]
    D --> F["Disassembly View"]
    D --> G["Log View"]
```

Sources: [angrmanagement/ui/widgets/qccode_highlighter.py](), [angrmanagement/ui/css/__init__.py]()

## Default Configuration Entries

The system includes over 200 default configuration entries covering:
- UI fonts and appearance
- Theme colors for all views
- Plugin settings and paths
- Network settings
- Recently opened files

These defaults ensure the application works correctly out of the box while giving users extensive customization options.

## Conclusion

The Configuration System in angr-management provides a robust, extensible mechanism for managing application settings. It supports a wide range of configuration types, includes a user-friendly preferences dialog, and integrates deeply with the application's theming and styling systems.

For information about how the Configuration System relates to other core systems, see the [Core Systems overview](#2) and [Main Window and Workspace](#2.1) pages.

---

# Page: Job System

# Job System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/jobs/cfg_generation.py](angrmanagement/data/jobs/cfg_generation.py)
- [angrmanagement/data/jobs/code_tagging.py](angrmanagement/data/jobs/code_tagging.py)
- [angrmanagement/data/jobs/ddg_generation.py](angrmanagement/data/jobs/ddg_generation.py)
- [angrmanagement/data/jobs/job.py](angrmanagement/data/jobs/job.py)
- [angrmanagement/data/jobs/prototype_finding.py](angrmanagement/data/jobs/prototype_finding.py)
- [angrmanagement/data/jobs/simgr_explore.py](angrmanagement/data/jobs/simgr_explore.py)
- [angrmanagement/data/jobs/simgr_step.py](angrmanagement/data/jobs/simgr_step.py)
- [angrmanagement/data/jobs/variable_recovery.py](angrmanagement/data/jobs/variable_recovery.py)
- [angrmanagement/data/jobs/vfg_generation.py](angrmanagement/data/jobs/vfg_generation.py)
- [angrmanagement/logic/__init__.py](angrmanagement/logic/__init__.py)
- [angrmanagement/logic/jobmanager.py](angrmanagement/logic/jobmanager.py)
- [angrmanagement/logic/threads.py](angrmanagement/logic/threads.py)
- [angrmanagement/ui/dialogs/progress_dialog.py](angrmanagement/ui/dialogs/progress_dialog.py)
- [angrmanagement/ui/views/jobs_view.py](angrmanagement/ui/views/jobs_view.py)
- [angrmanagement/ui/widgets/qjobs.py](angrmanagement/ui/widgets/qjobs.py)

</details>



## Purpose and Scope

The angr-management Job System provides a framework for executing potentially long-running tasks in the background without blocking the GUI thread. This ensures the application remains responsive during computationally intensive operations such as control flow graph generation, variable recovery, or symbolic execution. This page documents the architecture, components, and workflow of the job system.

For information about specific types of analysis that run as jobs, see [Analysis Capabilities](#4).

## Job System Architecture

The Job System consists of several interconnected components that work together to manage background tasks:

```mermaid
graph TD
    JobManager["JobManager"] --> JobQueue["Job Queue"]
    JobManager --> Worker["Worker Thread"]
    JobManager --> |"signals"| UIComponents["UI Components"]
    Worker --> JobContext["JobContext"]
    Worker --> |"executes"| Job["Job"]
    Job --> |"reports progress"| JobContext
    JobContext --> |"updates"| Worker
    Worker --> |"updates"| JobManager
    UIComponents --> |"cancel"| JobManager
```

**Job System Components Diagram**

Sources: [angrmanagement/logic/jobmanager.py:26-199](), [angrmanagement/data/jobs/job.py:51-102]()

The system involves:

1. **JobManager**: Central coordinator that manages jobs, maintains the job queue, and handles job lifecycle events.
2. **Worker**: A thread separate from the GUI thread that executes jobs.
3. **Job**: Base class for all job types, containing job-specific logic.
4. **JobContext**: Provides methods for jobs to report progress and check for cancellation.
5. **UI Components**: Display job status and allow users to manage jobs.

## Job Class Hierarchy

Jobs in angr-management follow a class hierarchy to support different types of analysis:

```mermaid
classDiagram
    class Job {
        +name: str
        +progress_percentage: float
        +state: JobState
        +blocking: bool
        +start(ctx)
        +run(ctx)
        +finish()
    }
    
    class InstanceJob {
        +instance: Instance
    }
    
    Job <|-- InstanceJob
    
    InstanceJob <|-- CFGGenerationJob
    InstanceJob <|-- VariableRecoveryJob
    InstanceJob <|-- CodeTaggingJob
    InstanceJob <|-- SimgrStepJob
    InstanceJob <|-- SimgrExploreJob
    InstanceJob <|-- PrototypeFindingJob
    InstanceJob <|-- VFGGenerationJob
    InstanceJob <|-- DDGGenerationJob
```

**Job Class Hierarchy Diagram**

Sources: [angrmanagement/data/jobs/job.py:51-102](), [angrmanagement/data/jobs/job.py:103-115](), [angrmanagement/data/jobs/cfg_generation.py:19-96](), [angrmanagement/data/jobs/variable_recovery.py:14-99](), [angrmanagement/data/jobs/code_tagging.py:12-33]()

### Core Job Classes

- **Job**: The abstract base class for all jobs, defining the interface for job execution and state management.
- **InstanceJob**: A specialized job that operates on an Instance object, which represents the project being analyzed.

### Common Job Implementations

| Job Type | Purpose | Source File |
|----------|---------|-------------|
| CFGGenerationJob | Generates control flow graph | cfg_generation.py |
| VariableRecoveryJob | Identifies variables and recovers calling conventions | variable_recovery.py |
| CodeTaggingJob | Tags functions with metadata | code_tagging.py |
| SimgrStepJob | Steps simulation manager | simgr_step.py |
| SimgrExploreJob | Explores states using simulation manager | simgr_explore.py |
| PrototypeFindingJob | Finds function prototypes | prototype_finding.py |
| VFGGenerationJob | Generates value flow graph | vfg_generation.py |
| DDGGenerationJob | Generates data dependency graph | ddg_generation.py |

Sources: [angrmanagement/data/jobs/]()

## Job Lifecycle

Jobs in angr-management follow a specific lifecycle from creation to completion:

```mermaid
stateDiagram-v2
    [*] --> PENDING: Job created
    PENDING --> RUNNING: Worker starts job
    RUNNING --> FINISHED: Job completes successfully
    RUNNING --> FAILED: Exception occurs
    RUNNING --> CANCELLED: User cancels job
    FINISHED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

**Job Lifecycle State Diagram**

Sources: [angrmanagement/data/jobs/job.py:39-48](), [angrmanagement/logic/jobmanager.py:69-99]()

1. **Creation**: Jobs are created with a name and optional callback function to be called upon completion.
2. **Scheduling**: Jobs are added to the JobManager's queue via the `add_job` method.
3. **Execution**: The Worker executes each job's `run` method in a background thread.
4. **Progress Reporting**: Jobs report progress through the JobContext provided to them.
5. **Completion/Cancellation**: Jobs transition to Finished, Failed, or Cancelled state, and signals are emitted.
6. **Cleanup**: The job is removed from the job queue and its `finish` method is called in the GUI thread.

## JobManager and Worker Thread

The JobManager is the central component that manages job execution:

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant JM as JobManager
    participant W as Worker Thread
    participant J as Job
    
    UI->>JM: add_job(job)
    JM->>JM: jobs.append(job)
    JM->>W: job_added.emit(job)
    W->>W: execute_job(job)
    W->>JM: job_starting.emit(job)
    JM->>UI: job_starting.emit(job)
    W->>J: start(ctx)
    J->>J: run(ctx)
    J->>W: ctx.set_progress(percentage, text)
    W->>JM: job_progressed.emit(job, percentage, text)
    JM->>UI: job_progressed.emit(job, percentage, text)
    
    alt Job Completes Successfully
        J-->>W: return result
        W->>JM: job_finished.emit(job)
        JM->>UI: job_finished.emit(job)
        JM->>UI: job.finish()
    else Job Fails
        J-->>W: raise Exception
        W->>JM: job_exception.emit(job, exception)
        JM->>UI: job_exception.emit(job, exception)
    else Job is Cancelled
        UI->>JM: cancel_job(job)
        JM->>J: job.state = CANCELLED
        J-->>W: raise JobCancelled
    end
```

**Job Execution Sequence Diagram**

Sources: [angrmanagement/logic/jobmanager.py:101-199](), [angrmanagement/logic/jobmanager.py:57-99]()

### Key Components

1. **JobManager**: Created by the Workspace and manages all jobs.
   - Maintains a list of active jobs
   - Provides methods to add, cancel, and join jobs
   - Emits signals for job state changes
   - Lives in the GUI thread

2. **Worker**: Executes jobs in a separate thread.
   - Receives jobs via signals from JobManager
   - Provides JobContext to jobs for progress reporting
   - Reports job state changes back to JobManager
   - Lives in a worker thread

### Thread Management

The system uses Qt's signal/slot mechanism for thread-safe communication between the GUI thread and the worker thread:

```python
# In JobManager initialization
self._worker_thread = QThread()
self._worker = Worker(self)
self._worker.moveToThread(self._worker_thread)
self._worker.job_starting.connect(self._on_job_starting)
self._worker.job_progressed.connect(self._on_job_progress)
self._worker.job_exception.connect(self._on_job_exception)
self._worker.job_finished.connect(self._on_job_finished)
self.job_added.connect(self._worker.execute_job)
self._worker_thread.start()
```

Additionally, the `gui_thread_schedule` and `gui_thread_schedule_async` functions in `threads.py` facilitate executing code on the GUI thread from the worker thread.

Sources: [angrmanagement/logic/jobmanager.py:125-133](), [angrmanagement/logic/threads.py:55-106]()

## UI Integration

The Job System integrates with the UI through several components:

### QJobs Widget

The `QJobs` widget displays jobs in a table format with columns for:
- Status icon (pending, running, finished, or cancelled)
- Job name
- Progress bar
- Cancel button

It subscribes to signals from the JobManager to update the UI when job status changes.

Sources: [angrmanagement/ui/widgets/qjobs.py:110-215]()

### JobsView

The `JobsView` is a dockable panel that contains the `QJobs` widget, allowing users to monitor and manage background tasks.

Sources: [angrmanagement/ui/views/jobs_view.py:17-44]()

### Progress Dialog

For blocking operations, a `ProgressDialog` can be used to display progress and allow cancellation.

Sources: [angrmanagement/ui/dialogs/progress_dialog.py:12-24]()

## Creating Custom Jobs

To create a custom job, subclass `Job` or `InstanceJob` and implement the `run` method:

```python
class MyCustomJob(InstanceJob):
    def __init__(self, instance, on_finish=None, **kwargs):
        super().__init__("My Custom Job", instance, on_finish=on_finish)
        self.kwargs = kwargs
        
    def run(self, ctx):
        # Initial progress
        ctx.set_progress(0, "Starting analysis")
        
        # Do some work
        result = perform_analysis(self.instance.project, **self.kwargs)
        
        # Update progress
        ctx.set_progress(50, "Processing results")
        
        # Do more work
        processed_result = process_results(result)
        
        # Final progress
        ctx.set_progress(100, "Analysis complete")
        
        return processed_result
```

### Key Implementation Points

1. **Progress Reporting**: Use `ctx.set_progress(percentage, text)` to update progress.
2. **Cancellation Checking**: The `JobContext` automatically checks if a job is cancelled when `set_progress` is called.
3. **Return Values**: The return value of `run` is stored in `job.result` and passed to the `on_finish` callback.
4. **GUI Thread Access**: Use `gui_thread_schedule_async` to update UI elements from the job.

Sources: [angrmanagement/data/jobs/job.py:90-95](), [angrmanagement/logic/jobmanager.py:42-54]()

## Example: CFG Generation Job

The `CFGGenerationJob` is a good example of a typical job implementation:

```python
class CFGGenerationJob(InstanceJob):
    def __init__(self, instance, on_finish=None, **kwargs):
        super().__init__("CFG generation", instance, on_finish=on_finish)
        self.cfg_args = dict(kwargs)
        # Add default args
        
    def run(self, ctx):
        # Create temporary CFB
        temp_cfb = self.instance.project.analyses.CFB(...)
        
        # Generate CFG with progress callback
        cfg = self.instance.project.analyses.CFG(
            progress_callback=functools.partial(self._progress_callback, ctx),
            low_priority=True,
            **self.cfg_args,
        )
        
        # Build final CFB
        cfb = self.instance.project.analyses.CFB(kb=cfg.kb, ...)
        
        return cfg.model, cfb
        
    def _progress_callback(self, ctx, percentage, text=None, cfg=None):
        # Update progress
        ctx.set_progress(percentage, text)
        
        # Optionally update UI with partial results
        if cfg is not None:
            gui_thread_schedule_async(
                self._refresh,
                args=(cfg, self._cfb),
            )
```

Sources: [angrmanagement/data/jobs/cfg_generation.py:19-96]()

## Conclusion

The Job System is a core component of angr-management that enables a responsive UI while performing complex analyses. It provides a flexible framework for executing long-running tasks, reporting progress, and handling cancellation. Understanding the Job System is essential for extending angr-management with new analysis capabilities.

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/plugins/base_plugin.py](angrmanagement/plugins/base_plugin.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/plugins/plugin_manager.py](angrmanagement/plugins/plugin_manager.py)
- [angrmanagement/plugins/sample_plugin.py](angrmanagement/plugins/sample_plugin.py)
- [angrmanagement/plugins/trace_viewer/multi_trace.py](angrmanagement/plugins/trace_viewer/multi_trace.py)
- [angrmanagement/plugins/trace_viewer/qtrace_viewer.py](angrmanagement/plugins/trace_viewer/qtrace_viewer.py)
- [angrmanagement/plugins/trace_viewer/trace_plugin.py](angrmanagement/plugins/trace_viewer/trace_plugin.py)
- [angrmanagement/plugins/trace_viewer/trace_statistics.py](angrmanagement/plugins/trace_viewer/trace_statistics.py)
- [angrmanagement/ui/dialogs/rename_node.py](angrmanagement/ui/dialogs/rename_node.py)
- [angrmanagement/ui/dialogs/retype_node.py](angrmanagement/ui/dialogs/retype_node.py)
- [angrmanagement/ui/documents/qcodedocument.py](angrmanagement/ui/documents/qcodedocument.py)
- [angrmanagement/ui/menus/function_context_menu.py](angrmanagement/ui/menus/function_context_menu.py)
- [angrmanagement/ui/views/code_view.py](angrmanagement/ui/views/code_view.py)
- [angrmanagement/ui/widgets/qccode_edit.py](angrmanagement/ui/widgets/qccode_edit.py)
- [angrmanagement/ui/widgets/qdecomp_options.py](angrmanagement/ui/widgets/qdecomp_options.py)
- [pyproject.toml](pyproject.toml)

</details>



The Plugin System in angr-management provides a framework for extending the application's functionality through custom plugins. This page details the architecture, components, and mechanisms of the plugin system to help developers understand how plugins are discovered, loaded, and integrated into the application.

For detailed guidance on developing your own plugins, see [Plugin Development](#5.4).

## Plugin System Architecture

The plugin system is built around several key components that work together to discover, load, activate, and manage plugins.

```mermaid
graph TD
    PM["PluginManager"] --> BP["BasePlugin"]
    PM --> PD["PluginDescription"]
    BP --> CP1["CustomPlugin1"]
    BP --> CP2["CustomPlugin2"]
    BP --> CPn["..."]
    PD --> PT["plugin.toml"]
    PM --> WS["Workspace"]
    PM --> UI["UI Integration"]
    UI --> DV["DisassemblyView"]
    UI --> CV["CodeView"]
    UI --> CM["ContextMenus"]
    UI --> TB["Toolbars"]
```

The **PluginManager** is responsible for managing the plugin lifecycle. It maintains two key collections:
- `loaded_plugins`: Maps plugin shortnames to PluginDescription objects
- `active_plugins`: Maps plugin shortnames to BasePlugin instances

Each plugin inherits from **BasePlugin**, which defines the interface that all plugins must implement. Plugins are described by **PluginDescription** objects, which are loaded from `plugin.toml` files.

Sources: [angrmanagement/plugins/plugin_manager.py:31-55](). [angrmanagement/plugins/base_plugin.py:27-36](). [angrmanagement/plugins/plugin_description.py:7-13]().

## Plugin Discovery and Loading

The plugin system discovers and loads plugins through a defined process:

```mermaid
sequenceDiagram
    participant PM as "PluginManager"
    participant FS as "FileSystem"
    participant PD as "PluginDescription"
    participant BP as "BasePlugin"
    
    PM->>FS: "Search for plugin.toml files"
    FS-->>PM: "Return plugin.toml files"
    PM->>PD: "Load plugin descriptions"
    PD-->>PM: "Return plugin descriptions"
    PM->>FS: "Load plugin modules"
    FS-->>PM: "Return plugin modules"
    PM->>BP: "Instantiate plugin classes"
    BP-->>PM: "Return plugin instances"
    PM->>PM: "Register plugin hooks"
```

The discovery process begins in the `discover_and_initialize_plugins` method:

1. It reads the enabled plugins from configuration
2. It searches for plugin.toml files in configured search paths
3. It loads plugin descriptions from these files
4. It activates enabled plugins by creating instances

Sources: [angrmanagement/plugins/plugin_manager.py:56-101](). [angrmanagement/plugins/plugin_description.py:69-104]().

### Plugin Metadata

Plugins are described by metadata in their `plugin.toml` files:

```toml
[meta]
plugin_metadata_version = 0

[plugin]
name = "Sample Plugin"
shortname = "sample_plugin"
version = "0.1.0"
description = "A sample plugin that demonstrates basic functionality"
entrypoints = ["sample_plugin.py"]
require_workspace = true
has_url_actions = false
```

The `PluginDescription` class parses and validates this metadata to ensure plugins meet requirements for loading.

Sources: [angrmanagement/plugins/plugin_description.py:33-66]().

## Plugin Activation and Lifecycle

Plugins follow a defined lifecycle from discovery to active use:

```mermaid
stateDiagram-v2
    [*] --> "Discovered"
    "Discovered" --> "Loaded": "load_plugins_from_file"
    "Loaded" --> "Activated": "activate_plugin"
    "Activated" --> "Deactivated": "deactivate_plugin"
    "Deactivated" --> [*]
```

### Plugin Activation

The `activate_plugin` method is responsible for activating plugins:

1. It verifies the plugin class is valid
2. It instantiates the plugin class with the workspace object
3. It registers the plugin instance with the plugin manager
4. It registers the plugin's hooks with the relevant UI components

Sources: [angrmanagement/plugins/plugin_manager.py:142-154](). [angrmanagement/plugins/plugin_manager.py:119-141]().

### Plugin Deactivation

The `deactivate_plugin` method handles plugin deactivation:

1. It unregisters the plugin's hooks from UI components
2. It calls the plugin's `teardown` method for cleanup
3. It removes the plugin instance from the active_plugins dictionary

Sources: [angrmanagement/plugins/plugin_manager.py:230-256]().

## BasePlugin Interface

The `BasePlugin` class serves as the foundation for all angr-management plugins. It defines the interface that plugins must implement.

```mermaid
classDiagram
    class BasePlugin {
        +DISPLAY_NAME: str
        +REQUIRE_WORKSPACE: bool
        +TOOLBAR_BUTTONS: list
        +MENU_BUTTONS: list
        +FUNC_COLUMNS: list
        +URL_ACTIONS: list
        +CONFIG_ENTRIES: list
        +OPTIMIZATION_PASSES: list
        +__init__(workspace)
        +teardown()
        +instrument_disassembly_view(dview)
        +instrument_code_view(cview)
        +build_context_menu_insn(item)
        +build_context_menu_block(item)
        +build_context_menu_node(node)
        +build_context_menu_functions(funcs)
        +handle_click_menu(idx)
        +handle_click_toolbar(idx)
        +step_callback(simgr)
        +decompile_callback(func)
    }
```

Plugin developers can override these methods to implement custom behavior. The most commonly overridden methods include:

- `__init__`: Initialize the plugin's state
- `teardown`: Clean up plugin resources
- `instrument_disassembly_view`: Add custom widgets to the disassembly view
- `instrument_code_view`: Add custom widgets to the code view
- `handle_click_menu`: Handle menu button clicks
- `build_context_menu_*`: Add entries to context menus

Sources: [angrmanagement/plugins/base_plugin.py:27-235]().

## Plugin Integration Points

Plugins can integrate with angr-management through multiple extension points:

```mermaid
graph TD
    Plugin --> ViewInst["View Instrumentation"]
    Plugin --> CtxMenus["Context Menus"]
    Plugin --> UIActions["UI Actions"]
    Plugin --> Custom["Custom Views"]
    Plugin --> Analysis["Analysis Callbacks"]
    
    ViewInst --> DisassemblyView["DisassemblyView"]
    ViewInst --> CodeView["CodeView"]
    
    CtxMenus --> InsnMenu["Instruction Menu"]
    CtxMenus --> BlockMenu["Block Menu"]
    CtxMenus --> NodeMenu["Node Menu"]
    CtxMenus --> FuncMenu["Function Menu"]
    
    UIActions --> ToolbarBtns["Toolbar Buttons"]
    UIActions --> MenuBtns["Menu Buttons"]
    
    Analysis --> DecompileCB["Decompile Callback"]
    Analysis --> StepCB["Step Callback"]
    Analysis --> ProjectInit["Project Initialization"]
```

### View Instrumentation

Plugins can add custom widgets to views by overriding these methods:

```python
def instrument_disassembly_view(self, dview) -> None:
    # Add custom widgets to the disassembly view
    pass

def instrument_code_view(self, cview) -> None:
    # Add custom widgets to the code view
    pass
```

The `instrument_code_view` method is called for each code view when the plugin is activated or when a new code view is created. This allows plugins to extend code views with additional functionality.

Sources: [angrmanagement/plugins/base_plugin.py:104-108](). [angrmanagement/ui/views/code_view.py:547]().

### Context Menus

Plugins can add entries to context menus by implementing methods like:

```python
def build_context_menu_insn(self, item) -> Iterable[None | tuple[str, Callable]]:
    # Return menu entries for instruction context menu
    return []

def build_context_menu_node(self, node) -> Iterable[None | tuple[str, Callable]]:
    # Return menu entries for node context menu
    return []
```

These methods are called when a context menu is opened, allowing plugins to add custom actions to menus throughout the application.

Sources: [angrmanagement/plugins/base_plugin.py:138-158](). [angrmanagement/ui/widgets/qccode_edit.py:166-174]().

### Toolbar and Menu Actions

Plugins can add custom actions to the toolbar and menus by defining class variables and handler methods:

```python
# Toolbar buttons: list of (icon, tooltip) tuples
TOOLBAR_BUTTONS = []

def handle_click_toolbar(self, idx: int) -> None:
    pass

# Menu buttons: list of button texts
MENU_BUTTONS = []

def handle_click_menu(self, idx: int) -> None:
    pass
```

Example from TraceViewer plugin:

```python
MENU_BUTTONS = [
    "Open/Add trace...",
    "Clear trace",
    "Open AFL bitmap...",
    "Open inverted AFL bitmap...",
    "Reset AFL bitmap",
]

def handle_click_menu(self, idx: int) -> None:
    # Handle menu button clicks
    mapping = {
        self.ADD_TRACE_ID: self.add_trace,
        self.RESET_TRACE_ID: self.reset_trace,
        # ...
    }
    mapping.get(idx)()
```

Sources: [angrmanagement/plugins/base_plugin.py:120-130](). [angrmanagement/plugins/trace_viewer/trace_plugin.py:216-245](). [angrmanagement/plugins/plugin_manager.py:168-188]().

### Custom Views and Data Containers

Plugins can register custom object containers to store and visualize data:

```python
# In plugin's __init__ method
workspace.main_instance.register_container(
    "my_container", 
    lambda: None,  # default factory
    MyDataType | None,  # type
    "Description"  # description
)
```

This allows plugins to maintain state and integrate with angr-management's reactive data flow architecture.

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:30-35]().

### Analysis Callbacks

Plugins can hook into analysis events by implementing callback methods:

```python
def decompile_callback(self, func) -> None:
    # Called after decompilation of a function
    pass

def step_callback(self, simgr) -> None:
    # Called after each step of a simulation manager
    pass

def handle_project_initialization(self) -> None:
    # Called when a new project is loaded
    pass
```

These callbacks allow plugins to respond to analysis events and extend angr-management's analysis capabilities.

Sources: [angrmanagement/plugins/base_plugin.py:168-234](). [angrmanagement/plugins/sample_plugin.py:28-29]().

## Plugin Implementation

### Plugin Structure

A typical plugin follows this structure:

```
my_plugin/
├── __init__.py
├── my_plugin.py
└── plugin.toml
```

The `plugin.toml` file contains metadata, and `my_plugin.py` contains the implementation inheriting from BasePlugin.

### Sample Plugin Example

The SamplePlugin provides a minimal example:

```python
class SamplePlugin(BasePlugin):
    def __init__(self, workspace: Workspace) -> None:
        super().__init__(workspace)
        workspace.main_instance.register_container(
            "bookmarks", list, list[int], "Bookmarked addresses"
        )

    MENU_BUTTONS = ("Add Bookmark",)

    def build_context_menu_functions(self, funcs):
        yield ("owo", [("uwu", lambda: None), ("o_O", lambda: None)])

    def step_callback(self, simgr: SimulationManager) -> None:
        print(f"Active States: {simgr}")
```

Sources: [angrmanagement/plugins/sample_plugin.py:17-33]().

### Trace Viewer Plugin Example

The TraceViewer plugin demonstrates a more complex plugin that:

1. Adds custom UI components to the disassembly view
2. Registers custom data containers
3. Adds menu entries for trace operations
4. Implements analysis callbacks

This plugin shows how to build and integrate a significant feature into angr-management.

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:26-408]().

## Plugin Configuration and Management

### Plugin Search Paths

The plugin system searches for plugins in paths specified in configuration:

```python
for search_dir in Conf.plugin_search_path.split(":"):
    search_dir = os.path.expanduser(search_dir)
    search_dir = os.path.expandvars(search_dir)
    # load plugin descriptions
    dir_and_descs = load_plugin_descriptions_from_dir(search_dir)
```

Sources: [angrmanagement/plugins/plugin_manager.py:59-63]().

### Enabling and Disabling Plugins

Plugins can be enabled or disabled through the configuration system:

```python
# Enable plugins based on configuration
enabled_plugins = [plugin_.strip() for plugin_ in Conf.enabled_plugins.split(",") if plugin_.strip()]

# Save enabled plugins to configuration
def save_enabled_plugins_to_config(self) -> None:
    Conf.enabled_plugins = ",".join(self.active_plugins.keys())
    save_config()
```

Sources: [angrmanagement/plugins/plugin_manager.py:58](). [angrmanagement/plugins/plugin_manager.py:155-158]().

## Advanced Plugin Features

Plugins can implement additional advanced features:

### URL Actions

Plugins can register handlers for URL actions:

```python
URL_ACTIONS = ["my_action"]

def handle_url_action(self, action, kwargs) -> None:
    if action == "my_action":
        # Handle the action
        pass
```

Sources: [angrmanagement/plugins/base_plugin.py:163-166](). [angrmanagement/plugins/trace_viewer/trace_plugin.py:74-105]().

### Custom Function Table Columns

Plugins can add columns to the function table:

```python
FUNC_COLUMNS = ("MyColumn",)

def extract_func_column(self, func, idx: int) -> tuple[Any, str]:
    # Return (sortable value, display string)
    return value, display_string
```

Sources: [angrmanagement/plugins/base_plugin.py:132-136](). [angrmanagement/plugins/trace_viewer/trace_plugin.py:199-210]().

### Custom Configuration Entries

Plugins can define custom configuration entries:

```python
CONFIG_ENTRIES = [
    ConfigurationEntry("my_plugin_setting", bool, True, "My plugin setting")
]
```

Sources: [angrmanagement/plugins/base_plugin.py:172](). [angrmanagement/plugins/plugin_manager.py:195-206]().

## Internal Mechanics

### Plugin Dispatch System

The PluginManager uses a dispatch system to route events to plugins:

```python
def _dispatch(self, func, sensitive, *args):
    for plugin in list(self.active_plugins.values()):
        custom = getattr(plugin, func.__name__)
        if custom.__func__ is not func:
            try:
                res = custom(*args)
            except Exception as e:
                self._handle_error(plugin, func, sensitive, e)
            else:
                yield res
```

This allows the plugin manager to call methods on all active plugins while handling exceptions properly.

Sources: [angrmanagement/plugins/plugin_manager.py:261-270]().

### Plugin Error Handling

The plugin manager includes error handling to prevent plugin failures from crashing the application:

```python
def _handle_error(self, plugin, func, sensitive, exc) -> None:
    self.workspace.log(f"Plugin {plugin.get_display_name()} errored during {func.__name__}")
    self.workspace.log(exc)
    if sensitive:
        self.workspace.log(f"Deactivating {plugin.get_display_name()} for error during sensitive operation")
        self.deactivate_plugin(plugin)
```

For "sensitive" operations, plugins that cause errors are automatically deactivated to prevent further issues.

Sources: [angrmanagement/plugins/plugin_manager.py:291-297]().

## Conclusion

The plugin system in angr-management provides a comprehensive framework for extending the application's functionality. By understanding the architecture, components, and integration points, developers can create plugins that enhance angr-management's capabilities with custom visualizations, analysis techniques, and user interface improvements.

For detailed guidance on developing your own plugins, see [Plugin Development](#5.4).

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/logic/disassembly/info_dock.py](angrmanagement/logic/disassembly/info_dock.py)
- [angrmanagement/plugins/base_plugin.py](angrmanagement/plugins/base_plugin.py)
- [angrmanagement/plugins/plugin_manager.py](angrmanagement/plugins/plugin_manager.py)
- [angrmanagement/plugins/sample_plugin.py](angrmanagement/plugins/sample_plugin.py)
- [angrmanagement/ui/dialogs/rename_node.py](angrmanagement/ui/dialogs/rename_node.py)
- [angrmanagement/ui/dialogs/retype_node.py](angrmanagement/ui/dialogs/retype_node.py)
- [angrmanagement/ui/documents/qcodedocument.py](angrmanagement/ui/documents/qcodedocument.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/menus/function_context_menu.py](angrmanagement/ui/menus/function_context_menu.py)
- [angrmanagement/ui/views/code_view.py](angrmanagement/ui/views/code_view.py)
- [angrmanagement/ui/views/disassembly_view.py](angrmanagement/ui/views/disassembly_view.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qblock.py](angrmanagement/ui/widgets/qblock.py)
- [angrmanagement/ui/widgets/qccode_edit.py](angrmanagement/ui/widgets/qccode_edit.py)
- [angrmanagement/ui/widgets/qdecomp_options.py](angrmanagement/ui/widgets/qdecomp_options.py)
- [angrmanagement/ui/widgets/qdisasm_base_control.py](angrmanagement/ui/widgets/qdisasm_base_control.py)
- [angrmanagement/ui/widgets/qdisasm_graph.py](angrmanagement/ui/widgets/qdisasm_graph.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/widgets/qgraph.py](angrmanagement/ui/widgets/qgraph.py)
- [angrmanagement/ui/widgets/qgraph_object.py](angrmanagement/ui/widgets/qgraph_object.py)
- [angrmanagement/ui/widgets/qinstruction.py](angrmanagement/ui/widgets/qinstruction.py)
- [angrmanagement/ui/widgets/qlinear_viewer.py](angrmanagement/ui/widgets/qlinear_viewer.py)
- [angrmanagement/ui/widgets/qoperand.py](angrmanagement/ui/widgets/qoperand.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)

</details>



This page provides a comprehensive overview of the angr-management user interface system, its architecture, and key components. It covers the main UI elements, their organization, and interaction patterns. For information about specific UI-related features such as plugins, see [Plugin System](#2.5), and for theming details, see [Styling and Theming](#3.9).

## UI Architecture Overview

The angr-management UI is built using PySide6 (Qt for Python) and follows a modular, extensible design that separates the UI components from the underlying analysis engine. The UI architecture is organized around several key concepts:

```mermaid
flowchart TD
    subgraph "UI Layer"
        MainWindow["MainWindow<br>Main application window"]
        Workspace["Workspace<br>Manages views & state"]
        ViewManager["ViewManager<br>Manages UI views"]
        Views["Views<br>Specialized UI panels"]
        Widgets["Widgets<br>UI components"]

        MainWindow --> Workspace
        Workspace --> ViewManager
        ViewManager --> Views
        Views --> Widgets
    end

    subgraph "Data Layer"
        Instance["Instance<br>Data container"]
        Project["angr.Project<br>Analysis project"]
        KB["KnowledgeBase<br>Analysis results"]
    end

    Workspace --> Instance
    Instance --> Project
    Project --> KB

    subgraph "Integration Layer"
        Plugins["Plugins<br>UI extensions"]
        Commands["Commands<br>User actions"]
        Jobs["Jobs<br>Background tasks"]
    end

    MainWindow --> Commands
    Workspace --> Jobs
    Workspace --> Plugins
```

The UI system is organized into three main layers:
1. **UI Layer**: Visual components for user interaction
2. **Data Layer**: Storage and management of analysis data
3. **Integration Layer**: Connects UI to analysis capabilities and extensions

Sources: [angrmanagement/ui/main_window.py:137-969](angrmanagement/ui/main_window.py:137-969), [angrmanagement/ui/workspace.py:91-145](angrmanagement/ui/workspace.py:91-145)

## Main UI Components

### Main Window

The `MainWindow` class serves as the primary container for the entire application. It creates and maintains the menu system, toolbars, workspace, and provides methods for user actions like opening files, saving databases, and triggering analyses.

```mermaid
classDiagram
    class MainWindow {
        +Workspace workspace
        +QDockManager dock_manager
        +ToolbarManager toolbar_manager
        +load_file(file_path)
        +run_analysis()
        +open_file_button()
        +show_command_palette()
        +show_goto_palette()
    }
    
    MainWindow --> Workspace: contains
    MainWindow --> FileMenu: has
    MainWindow --> AnalyzeMenu: has
    MainWindow --> ViewMenu: has
    MainWindow --> HelpMenu: has
    MainWindow --> PluginMenu: has
    
    class FileMenu {
        +load_file()
        +save_database()
    }
    
    class ViewMenu {
        +show_disassembly()
        +show_functions()
    }
```

The main window handles:
- File operations (open, save)
- Menu and toolbar management
- Command registration and execution
- Global event propagation
- Dock widget organization

Sources: [angrmanagement/ui/main_window.py:137-200](angrmanagement/ui/main_window.py:137-200), [angrmanagement/ui/main_window.py:495-543](angrmanagement/ui/main_window.py:495-543)

### Workspace

The `Workspace` class is the central coordinator of the application. It manages:
- The `Instance` that holds all data and analysis results
- Views and their lifecycle
- Background jobs through the `JobManager`
- Plugin integration
- User navigation and history

The workspace is responsible for coordinating between views, so that when a function is selected in the Functions View, it can be displayed in the Disassembly View and Code View.

```mermaid
classDiagram
    class Workspace {
        +Instance main_instance
        +ViewManager view_manager
        +JobManager job_manager
        +PluginManager plugins
        +CommandManager command_manager
        +on_function_selected(func)
        +run_analysis()
        +decompile_function(func)
        +jump_to(addr)
        +add_view(view)
    }
    
    Workspace --> Instance: manages
    Workspace --> ViewManager: contains
    Workspace --> JobManager: contains
    Workspace --> PluginManager: contains
    
    class Instance {
        +Project project
        +KnowledgeBase kb
        +cfg
        +cfb
    }
    
    class ViewManager {
        +add_view(view)
        +remove_view(view)
        +first_view_in_category(category)
    }
    
    class JobManager {
        +add_job(job)
        +interrupt_current_job()
    }
```

Sources: [angrmanagement/ui/workspace.py:91-758](angrmanagement/ui/workspace.py:91-758)

### View Manager

The `ViewManager` organizes all views in the application, categorizes them, and handles their lifecycle. It allows for:
- Adding and removing views
- Finding views by category or type
- Showing, hiding, and focusing views
- Handling dock widgets through Qt Advanced Docking System

Sources: [angrmanagement/ui/workspace.py:53-77](angrmanagement/ui/workspace.py:53-77)

## View System

Views are specialized UI panels that provide different ways to interact with the binary being analyzed. Each view is a Qt widget that extends a base view class and specializes in displaying a particular type of information.

```mermaid
classDiagram
    class BaseView {
        +String category
        +Workspace workspace
        +Instance instance
        +reload()
        +refresh()
    }
    
    class FunctionView {
        +Function function
    }
    
    class DisassemblyView {
        +QDisassemblyGraph _flow_graph
        +QLinearDisassembly _linear_viewer
        +InfoDock infodock
        +toggle_disasm_view()
        +jump_to(addr)
    }
    
    class CodeView {
        +QCCodeEdit _textedit
        +QCodeDocument _doc
        +QDecompilationOptions _options
        +decompile()
        +jump_to(addr)
    }
    
    class FunctionsView {
        +QFunctionTable _function_table
    }
    
    BaseView <|-- FunctionView
    FunctionView <|-- DisassemblyView
    FunctionView <|-- CodeView
    BaseView <|-- FunctionsView
```

### Disassembly View

The `DisassemblyView` shows the assembly code of the binary in either a graph or linear representation. It allows users to:
- Navigate the control flow graph
- Inspect instructions and operands
- Add comments and rename labels
- Toggle between graph and linear views
- Change the level of disassembly (machine code, lifter IR, or AIL)

```mermaid
flowchart TD
    DisassemblyView["DisassemblyView"] --> FlowGraph["QDisassemblyGraph<br>Graph representation"]
    DisassemblyView --> LinearViewer["QLinearDisassembly<br>Linear representation"]
    DisassemblyView --> InfoDock["InfoDock<br>Selection state"]
    
    FlowGraph --> QBlock["QBlock<br>Basic block"]
    QBlock --> QInstruction["QInstruction<br>Assembly instruction"]
    QInstruction --> QOperand["QOperand<br>Instruction operand"]
    
    LinearViewer --> QLinearBlock["QLinearBlock<br>Linear basic block"]
    QLinearBlock --> QInstruction2["QInstruction<br>Assembly instruction"]
```

The Disassembly View integrates with the rest of the system by:
- Subscribing to function selection events from the Functions View
- Exposing selected instructions to other views
- Allowing navigation to referenced addresses
- Supporting context menu actions defined by plugins

Sources: [angrmanagement/ui/views/disassembly_view.py:60-280](angrmanagement/ui/views/disassembly_view.py:60-280), [angrmanagement/ui/widgets/qdisasm_graph.py:61-141](angrmanagement/ui/widgets/qdisasm_graph.py:61-141)

### Code View (Decompiler)

The `CodeView` displays decompiled C-like code generated from the binary. It offers:
- Syntax highlighting
- Navigation to source code locations
- Variable renaming and retyping
- Cross-references
- Adjustable decompilation options

The Code View uses several specialized components:
- `QCCodeEdit`: A custom code editor for the decompiled code
- `QCodeDocument`: A document class that maps positions to AST nodes
- `QDecompilationOptions`: UI for configuring decompilation parameters

Sources: [angrmanagement/ui/views/code_view.py:52-472](angrmanagement/ui/views/code_view.py:52-472), [angrmanagement/ui/widgets/qccode_edit.py:54-182](angrmanagement/ui/widgets/qccode_edit.py:54-182)

### Functions View

The `FunctionsView` displays a list of all functions in the binary. It includes:
- Sortable columns (name, address, size, etc.)
- Filtering capabilities
- Function selection that propagates to other views
- Visual indicators for special function types (syscalls, PLT stubs, etc.)

The main component of this view is the `QFunctionTable` widget, which displays function information in a tabular format and handles user interactions.

Sources: [angrmanagement/ui/views/functions_view.py:16-86](angrmanagement/ui/views/functions_view.py:16-86), [angrmanagement/ui/widgets/qfunction_table.py:39-304](angrmanagement/ui/widgets/qfunction_table.py:39-304)

### Other Views

The angr-management UI includes several other specialized views:
- `SymexecView`: For symbolic execution and state inspection
- `HexView`: For examining raw binary data
- `StringsView`: For viewing and navigating string data
- `ConsoleView`: An interactive Python console
- `LogView`: Displays log messages
- `ProximityView`: Shows function relationships

Views can be added, removed, and rearranged through the Qt Advanced Docking System, which provides a flexible layout.

Sources: [angrmanagement/ui/workspace.py:118-132](angrmanagement/ui/workspace.py:118-132)

## UI Widgets

The UI is built using a variety of custom widgets that render specific types of data and handle user interactions.

### Disassembly Graph

The `QDisassemblyGraph` widget renders assembly code as a control flow graph. It features:
- Interactive graph nodes representing basic blocks
- Edges showing control flow
- Zooming and panning capabilities
- Minimap for navigation
- Highlighted selection
- Multiple disassembly levels (machine code, lifter IR, AIL)

```mermaid
flowchart TD
    QDisassemblyGraph["QDisassemblyGraph"] --> Scene["QGraphicsScene<br>Scene graph"]
    QDisassemblyGraph --> QMiniMapView["QMiniMapView<br>Navigation overview"]
    
    Scene --> QBlock1["QBlock<br>Basic block"]
    Scene --> QBlock2["QBlock<br>Basic block"]
    Scene --> QDisasmGraphArrow["QDisasmGraphArrow<br>Control flow edge"]
    
    QBlock1 --> QInstruction1["QInstruction<br>Assembly instruction"]
    QBlock1 --> QInstruction2["QInstruction<br>Assembly instruction"]
    QInstruction1 --> QOperand1["QOperand<br>Instruction operand"]
    QInstruction1 --> QOperand2["QOperand<br>Instruction operand"]
```

The graph is created by processing the control flow graph (CFG) generated by angr's analysis, and rendering each basic block as a `QBlock` widget containing `QInstruction` widgets.

Sources: [angrmanagement/ui/widgets/qdisasm_graph.py:61-371](angrmanagement/ui/widgets/qdisasm_graph.py:61-371)

### Code Editor

The `QCCodeEdit` widget is a specialized text editor for displaying decompiled code. It provides:
- Syntax highlighting
- Navigation to corresponding assembly
- Selection and highlighting of related code elements
- Context menu for code operations
- Renaming and retyping of variables and functions

```mermaid
flowchart TD
    QCCodeEdit["QCCodeEdit<br>Code editor widget"] --> QCodeDocument["QCodeDocument<br>Document model"]
    QCCodeEdit --> QCCodeHighlighter["QCCodeHighlighter<br>Syntax highlighting"]
    
    QCodeDocument --> PosToNodeMap["Position to AST node mapping"]
    QCodeDocument --> NodeToPosMap["AST node to position mapping"]
    
    QCCodeEdit --> ContextMenu["Context menu<br>Code operations"]
    ContextMenu --> Rename["Rename node"]
    ContextMenu --> Retype["Retype node"]
    ContextMenu --> XRef["Show cross-references"]
```

The code editor works closely with the `QCodeDocument` which maps text positions to AST nodes, enabling rich interactions with the decompiled code.

Sources: [angrmanagement/ui/widgets/qccode_edit.py:54-456](angrmanagement/ui/widgets/qccode_edit.py:54-456), [angrmanagement/ui/documents/qcodedocument.py:24-107](angrmanagement/ui/documents/qcodedocument.py:24-107)

### Function Table

The `QFunctionTable` widget displays function information in a tabular format. It includes:
- Sortable columns
- Filtering capabilities
- Selection handling
- Visual indications for function types
- Plugin integration for function operations

```mermaid
flowchart TD
    QFunctionTable["QFunctionTable<br>Main container"] --> QFunctionTableView["QFunctionTableView<br>Table view"]
    QFunctionTable --> QFunctionTableFilterBox["QFunctionTableFilterBox<br>Filter input"]
    QFunctionTable --> ToolbarManager["QToolbarManager<br>Toolbar actions"]
    
    QFunctionTableView --> QFunctionTableModel["QFunctionTableModel<br>Data model"]
    QFunctionTableView --> FunctionContextMenu["FunctionContextMenu<br>Context menu"]
    
    QFunctionTableModel --> Functions["Function objects"]
```

The function table uses a model-view architecture, where `QFunctionTableModel` provides data to `QFunctionTableView`, and interactions are handled through the view.

Sources: [angrmanagement/ui/widgets/qfunction_table.py:39-506](angrmanagement/ui/widgets/qfunction_table.py:39-506)

## Interaction Patterns

### Selection and Highlighting

The UI implements several selection mechanisms:
- Instruction selection in the Disassembly View
- Operand selection for cross-referencing
- Node selection in the Code View
- Function selection in the Functions View

Selection state is managed by the `InfoDock` class, which tracks:
- Selected instructions
- Selected operands
- Selected variables and labels
- Smart highlighting mode

When an element is selected, related elements are highlighted across views, providing visual cues about relationships between different parts of the code.

Sources: [angrmanagement/logic/disassembly/info_dock.py:33-232](angrmanagement/logic/disassembly/info_dock.py:33-232)

### Navigation

Navigation in angr-management follows several patterns:
- Direct address input through the "Jump To" dialog
- Clicking on cross-references, function calls, or constants
- Function selection in the Functions View
- Back/forward navigation using history
- Command palette for quick actions
- Keyboard shortcuts for common operations

```mermaid
flowchart TD
    Navigation["Navigation Methods"] 
    
    Navigation --> Direct["Direct Jump<br>(Jump To dialog)"]
    Navigation --> Clicking["Clicking references<br>(operands, calls)"]
    Navigation --> Selection["Function selection<br>(Functions View)"]
    Navigation --> History["History navigation<br>(back/forward)"]
    Navigation --> CommandPalette["Command palette<br>(Ctrl+Shift+P)"]
    Navigation --> Shortcuts["Keyboard shortcuts<br>(Tab, Alt+arrows)"]
    
    Direct --> JumpHistory["JumpHistory<br>Tracks locations"]
    Clicking --> JumpHistory
    History --> JumpHistory
```

The `JumpHistory` class maintains a navigation history for each view, allowing users to move backward and forward through previously visited locations.

Sources: [angrmanagement/ui/main_window.py:836-850](angrmanagement/ui/main_window.py:836-850), [angrmanagement/logic/disassembly/jump_history.py](angrmanagement/logic/disassembly/jump_history.py)

### Context Menus

Context menus provide contextual actions based on what element is right-clicked:
- Instruction context menu for assembly instructions
- Operand context menu for instruction operands
- Function context menu for functions in the function table
- Node context menu for nodes in the decompiled code

Context menus are extensible through the plugin system, allowing plugins to add custom actions.

Sources: [angrmanagement/ui/views/disassembly_view.py:358-437](angrmanagement/ui/views/disassembly_view.py:358-437), [angrmanagement/ui/widgets/qccode_edit.py:132-176](angrmanagement/ui/widgets/qccode_edit.py:132-176)

### Dialogs

The UI includes various dialogs for specific operations:
- `JumpTo`: Jump to an address or function
- `RenameLabel`: Rename a label
- `SetComment`: Add a comment to an instruction
- `RenameNode`: Rename a variable or function
- `RetypeNode`: Change the type of a variable or function
- `XRefDialog`: Show cross-references

These dialogs follow a consistent pattern, typically inheriting from `QDialog` and implementing specific functionality for their purpose.

Sources: [angrmanagement/ui/dialogs/rename_node.py:49-222](angrmanagement/ui/dialogs/rename_node.py:49-222), [angrmanagement/ui/dialogs/retype_node.py:22-199](angrmanagement/ui/dialogs/retype_node.py:22-199)

## Plugin Integration

The UI system integrates with plugins through the `PluginManager`, which provides hooks for plugins to:
- Add custom views and widgets
- Extend context menus
- Add toolbar and menu items
- Customize rendering of UI elements
- Define custom commands

Plugins can register callbacks that are triggered during UI events, such as when a function is selected or an instruction is rendered.

```mermaid
flowchart TD
    PluginManager["PluginManager<br>Plugin coordinator"]
    
    PluginManager --> LoadedPlugins["Loaded plugins<br>Available plugins"]
    PluginManager --> ActivePlugins["Active plugins<br>Initialized instances"]
    
    PluginManager --> UIHooks["UI integration hooks"]
    
    UIHooks --> ContextMenus["Context menu entries<br>build_context_menu_*"]
    UIHooks --> Rendering["Custom rendering<br>color_*, draw_*"]
    UIHooks --> ToolbarActions["Toolbar actions<br>build_toolbar"]
    UIHooks --> ViewAddition["Custom views<br>build_view_*"]
```

The `BasePlugin` class defines methods that plugins can override to integrate with different parts of the UI system.

Sources: [angrmanagement/plugins/plugin_manager.py:31-457](angrmanagement/plugins/plugin_manager.py:31-457), [angrmanagement/plugins/base_plugin.py:27-169](angrmanagement/plugins/base_plugin.py:27-169), [angrmanagement/plugins/sample_plugin.py:17-32](angrmanagement/plugins/sample_plugin.py:17-32)

## UI Configuration and Theming

The UI appearance is controlled through the `Conf` object, which contains settings for:
- Font styles and sizes
- Color schemes
- Layout preferences
- Feature visibility options

The configuration system supports light and dark themes, and plugins can define their own configuration entries through the configuration system.

The UI widgets use the system palette, making them compatible with system themes and accessible to users with visual impairments.

Sources: [angrmanagement/ui/widgets/qdisasm_graph.py:83-84](angrmanagement/ui/widgets/qdisasm_graph.py:83-84), [angrmanagement/ui/widgets/qccode_edit.py:312-329](angrmanagement/ui/widgets/qccode_edit.py:312-329)

## Summary

The angr-management UI system is a modular, extensible framework built on PySide6/Qt that provides a rich interface for binary analysis using angr. Its key components include:

1. The `MainWindow` which serves as the primary container
2. The `Workspace` that coordinates views and data
3. Various specialized views for different aspects of binary analysis
4. Custom widgets for rendering and interacting with analysis data
5. Interaction patterns for selection, navigation, and modification
6. Plugin integration for extending the UI

These components work together to provide a comprehensive environment for analyzing binaries, with a focus on flexibility, extensibility, and usability.

---

# Page: Views Overview

# Views Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/data/tagged_interval_map.py](angrmanagement/data/tagged_interval_map.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/menus/view_menu.py](angrmanagement/ui/menus/view_menu.py)
- [angrmanagement/ui/view_manager.py](angrmanagement/ui/view_manager.py)
- [angrmanagement/ui/views/__init__.py](angrmanagement/ui/views/__init__.py)
- [angrmanagement/ui/views/console_view.py](angrmanagement/ui/views/console_view.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/views/hex_view.py](angrmanagement/ui/views/hex_view.py)
- [angrmanagement/ui/views/interaction_view.py](angrmanagement/ui/views/interaction_view.py)
- [angrmanagement/ui/views/view.py](angrmanagement/ui/views/view.py)
- [angrmanagement/ui/widgets/qfeature_map.py](angrmanagement/ui/widgets/qfeature_map.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)
- [tests/test_tagged_interval_map.py](tests/test_tagged_interval_map.py)

</details>



This document provides an overview of the view system in angr-management, which forms the foundation of the user interface. Views are specialized panels that display different aspects of a binary or analysis results. This page explains the architecture of the view system, common view types, and how they're managed within the application.

For information about the Workspace that contains and coordinates views, see [Core Systems](#2).

## View System Architecture

The view system consists of a hierarchy of view classes with specialized capabilities, managed by a central ViewManager that coordinates their lifecycle and interactions.

### Base View Classes

```mermaid
classDiagram
    class BaseView {
        +category: str
        +workspace: Workspace
        +default_docking_position: str
        +caption: str
        +reload()
        +refresh()
    }
    
    class InstanceView {
        +instance: Instance
        +notify_view_state_updated()
    }
    
    class FunctionView {
        +function: Function
    }
    
    class SynchronizedView {
        +sync_state: SynchronizedViewState
        +sync_with_view(view)
        +set_synchronized_cursor_address(addr)
    }
    
    BaseView <|-- InstanceView
    BaseView <|-- SynchronizedView
    InstanceView <|-- FunctionView
    InstanceView <|-- SynchronizedInstanceView
    SynchronizedView <|-- SynchronizedInstanceView
    FunctionView <|-- SynchronizedFunctionView
    SynchronizedView <|-- SynchronizedFunctionView
```

The view system follows a hierarchical class structure:

- **BaseView**: The root view class that all views derive from. It provides basic functionality for integrating with the docking system, refreshing, reloading, and caption management.
  
- **InstanceView**: Extends BaseView with functionality to interact with an angr Instance, which contains the project, CFG, and other analysis data.
  
- **FunctionView**: Specialized view for displaying function-specific information. Maintains a reference to the currently selected function.
  
- **SynchronizedView**: Provides mechanisms for synchronizing the state between multiple views (e.g., cursor position), enabling coordinated navigation.
  
- **Combination Views**: SynchronizedInstanceView and SynchronizedFunctionView combine their parent classes' functionality to provide synchronized views that interact with an instance or function.

Sources: [angrmanagement/ui/views/view.py:22-307](), [angrmanagement/ui/views/__init__.py:1-52]()

### View Manager

```mermaid
graph TD
    ViewManager["ViewManager"] --> Views["Views Collection"]
    ViewManager --> ViewsByCategory["Views by Category"]
    ViewManager --> ViewsByActivation["Recently Activated Views"]
    ViewManager --> ViewToDock["View to Dock Mapping"]
    
    ViewManager --> AddView["add_view(view)"]
    ViewManager --> RemoveView["remove_view(view)"]
    ViewManager --> RaiseView["raise_view(view)"]
    
    Workspace --> ViewManager
    
    ViewManager --> DockManager["Qt Dock Manager"]
    
    DockManager --> DockWidgets["Dock Widgets"]
```

The ViewManager coordinates all active views within the application:

- Maintains collections of views organized by category
- Tracks view activation history for focus management
- Maps views to their corresponding dock widgets
- Handles view lifecycle (adding, removing, raising)
- Provides methods to find views by category or activation status

The ViewManager is created by the Workspace and uses PySide6QtAds (Advanced Docking System) to handle the actual docking and tab management in the UI.

Sources: [angrmanagement/ui/view_manager.py:21-231](). [angrmanagement/ui/workspace.py:97-105]()

## Standard View Categories

angr-management provides several categories of views, each serving a specific purpose:

```mermaid
graph TD
    subgraph "Code Analysis Views"
        DisassemblyView["DisassemblyView<br>(Graph & Linear)"]
        CodeView["CodeView<br>(Decompiler)"]
        FunctionsView["FunctionsView<br>(Function List)"]
    end
    
    subgraph "Data Views"
        HexView["HexView<br>(Memory Editor)"]
        StringsView["StringsView<br>(String Data)"]
        TypesView["TypesView<br>(Type Definitions)"]
    end
    
    subgraph "Analysis Views"
        SymexecView["SymexecView<br>(Symbolic Execution)"]
        ProximityView["ProximityView<br>(Function Relations)"]
        DependencyView["DependencyView<br>(Data Dependencies)"]
    end
    
    subgraph "Utility Views"
        ConsoleView["ConsoleView<br>(iPython Console)"]
        LogView["LogView<br>(Application Log)"]
        JobsView["JobsView<br>(Background Tasks)"]
    end
```

### Code Analysis Views
- **DisassemblyView**: Shows assembly code in either graph or linear mode
- **CodeView**: Displays decompiled C-like pseudocode
- **FunctionsView**: Lists all functions in the binary

### Data Examination Views
- **HexView**: Displays and edits raw binary data with a traditional hex editor interface
- **StringsView**: Shows string data found in the binary

### Analysis Views
- **SymexecView**: Interface for symbolic execution
- **ProximityView**: Visualizes relationships between functions
- **DependencyView**: Shows data dependencies between variables and registers

### Utility Views
- **ConsoleView**: Embedded IPython console for interactive scripting
- **LogView**: Application logging display
- **JobsView**: Background task management and monitoring

Sources: [angrmanagement/ui/views/__init__.py:1-52](), [angrmanagement/ui/workspace.py:118-141]()

## View Lifecycle and Operations

```mermaid
sequenceDiagram
    participant W as Workspace
    participant VM as ViewManager
    participant V as View
    participant DM as DockManager
    
    W->>VM: add_view(view)
    VM->>VM: _update_view_index_in_category()
    VM->>VM: Add to view collections
    VM->>DM: Create dock widget
    DM->>DM: Add dock widget to UI
    
    Note over V,VM: View is now visible
    
    W->>VM: reload()
    VM->>V: reload()
    
    W->>VM: refresh()
    VM->>V: refresh()
    
    W->>VM: raise_view(view)
    VM->>VM: _promote_view(view)
    VM->>DM: Bring dock to front
    
    W->>VM: remove_view(view)
    VM->>VM: Remove from collections
    VM->>DM: Close dock widget
    DM-->>V: closeEvent()
    V-->>V: Handle cleanup
```

### Common View Operations

All views support these foundational operations:

- **reload()**: Completely rebuild the view's content (expensive operation)
- **refresh()**: Update the view based on changes to underlying data (lightweight update)
- **is_shown()**: Check if the view is currently visible
- **focus()**: Bring the view to the front

### View Registration and Management

Views are typically created by the Workspace and then registered with the ViewManager:

1. **Creation**: Views are instantiated either at application startup (default tabs) or through user actions
2. **Registration**: Views are registered with the ViewManager via `add_view()`
3. **Display**: Views are added to the docking system and displayed to the user
4. **Updates**: Views receive updates through `refresh()` or `reload()`
5. **Removal**: Views are removed via `remove_view()` when closed

Sources: [angrmanagement/ui/view_manager.py:74-153](), [angrmanagement/ui/views/view.py:52-70](), [angrmanagement/ui/workspace.py:362-415]()

## View Synchronization

One powerful feature of the view system is the ability to synchronize views to maintain a consistent state:

```mermaid
graph TD
    State["SynchronizedViewState"] --- View1["DisassemblyView"]
    State --- View2["CodeView"]
    
    State --> CursorAddress["cursor_address"]
    State --> HighlightRegions["highlight_regions"]
    
    View1 --> SetAddress["set_synchronized_cursor_address()"]
    SetAddress --> CursorAddress
    
    View2 --> HandleAddressChange["on_synchronized_cursor_address_changed()"]
    CursorAddress --> HandleAddressChange
    HandleAddressChange --> JumpTo["jump_to()"]
```

- Views sharing a `SynchronizedViewState` automatically synchronize cursor position
- When one view updates the synchronized cursor address, all synchronized views are notified
- This enables coordinated navigation between different representations of the same code
- A common use case is synchronizing the disassembly view with the decompiler view

Views can be synchronized or desynchronized through context menu options or programmatically:
- `sync_with_view(other_view)`: Synchronize with another view
- `desync()`: Stop synchronization with other views
- `sync_with_state_object(state)`: Synchronize with a specific state object

Sources: [angrmanagement/ui/views/view.py:141-286]()

## Creating and Using Views Programmatically

The Workspace provides methods to create, find, and operate on views programmatically:

```python
# Create a specific view if it doesn't exist
disasm_view = workspace._get_or_create_view("disassembly", DisassemblyView)

# Show and focus the view
workspace.raise_view(disasm_view)

# Jump to an address in the view
disasm_view.jump_to(0x8048000)

# Change the function displayed in a function view
func_view.function = some_function
```

Each specific view type typically provides specialized methods related to its purpose. For example:
- DisassemblyView: `jump_to()`, `display_function()`, `display_disasm_graph()`
- CodeView: `decompile()`, `set_current_function()`
- HexView: `set_cursor()`, `set_data()`

Sources: [angrmanagement/ui/workspace.py:362-394](), [angrmanagement/ui/workspace.py:420-621]()

## Default View Arrangement

When angr-management starts, it loads a default set of views:

```mermaid
graph TD
    subgraph "Main Window"
        subgraph "Center Area"
            Disassembly["DisassemblyView"]
            Hex["HexView"]
            Code["CodeView"]
        end
        
        subgraph "Left Area"
            Functions["FunctionsView"]
        end
        
        subgraph "Bottom Area"
            Console["ConsoleView"]
            Log["LogView"]
            Jobs["JobsView"]
        end
    end
```

- The central area contains the primary analysis views: Disassembly, Hex, and Code views
- The left sidebar contains the Functions view for navigation
- The bottom panel contains utility views: Console, Log, and Jobs
- Additional views can be opened from the View menu or programmatically

Sources: [angrmanagement/ui/workspace.py:118-141](), [angrmanagement/ui/menus/view_menu.py:85-146]()

## View Menu Integration

Views can be accessed through the View menu in the main menu bar:

| Menu Item | Action | Related View |
|-----------|--------|--------------|
| Linear Disassembly | Show linear disassembly view | DisassemblyView |
| Graph Disassembly | Show graph disassembly view | DisassemblyView |
| Hex | Show hex view | HexView |
| Pseudocode | Show pseudocode view | CodeView |
| Functions | Show functions view | FunctionsView |
| Strings | Show strings view | StringsView |
| Console | Show console view | ConsoleView |

The View menu provides access to all available views and allows users to create new instances of certain views.

Sources: [angrmanagement/ui/menus/view_menu.py:85-146]()

---

# Page: Disassembly View

# Disassembly View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/logic/disassembly/info_dock.py](angrmanagement/logic/disassembly/info_dock.py)
- [angrmanagement/ui/views/disassembly_view.py](angrmanagement/ui/views/disassembly_view.py)
- [angrmanagement/ui/widgets/__init__.py](angrmanagement/ui/widgets/__init__.py)
- [angrmanagement/ui/widgets/qblock.py](angrmanagement/ui/widgets/qblock.py)
- [angrmanagement/ui/widgets/qdisasm_base_control.py](angrmanagement/ui/widgets/qdisasm_base_control.py)
- [angrmanagement/ui/widgets/qdisasm_graph.py](angrmanagement/ui/widgets/qdisasm_graph.py)
- [angrmanagement/ui/widgets/qdisasm_statusbar.py](angrmanagement/ui/widgets/qdisasm_statusbar.py)
- [angrmanagement/ui/widgets/qgraph.py](angrmanagement/ui/widgets/qgraph.py)
- [angrmanagement/ui/widgets/qgraph_object.py](angrmanagement/ui/widgets/qgraph_object.py)
- [angrmanagement/ui/widgets/qinstruction.py](angrmanagement/ui/widgets/qinstruction.py)
- [angrmanagement/ui/widgets/qlinear_viewer.py](angrmanagement/ui/widgets/qlinear_viewer.py)
- [angrmanagement/ui/widgets/qoperand.py](angrmanagement/ui/widgets/qoperand.py)
- [angrmanagement/utils/cfg.py](angrmanagement/utils/cfg.py)
- [angrmanagement/utils/edge.py](angrmanagement/utils/edge.py)
- [angrmanagement/utils/graph.py](angrmanagement/utils/graph.py)
- [angrmanagement/utils/graph_layouter.py](angrmanagement/utils/graph_layouter.py)

</details>



The Disassembly View is the core binary code visualization component in angr-management, providing both graph-based and linear representations of disassembled code. It allows users to analyze assembly code, visualize control flow, and interact with binary functions while supporting multiple representation levels from machine code to higher-level intermediate languages.

This page documents the Disassembly View's implementation, features, and usage. For information about the decompiled C-like representation, see [Code View](#3.3), and for details about memory visualization, see [Hex View](#3.4).

## Architecture

The Disassembly View is implemented as a QT-based view that integrates with the rest of angr-management's interface. It provides a rich visualization of functions and blocks, with support for multiple rendering modes and interactivity features.

```mermaid
classDiagram
    direction TB
    class DisassemblyView {
        +BaseView
        +SynchronizedFunctionView
        -QDisassemblyGraph _flow_graph
        -QLinearDisassembly _linear_viewer
        -QDisasmStatusBar _statusbar
        -InfoDock infodock
        -JumpHistory jump_history
        +function()
        +disassembly_level
        +redraw_current_graph()
        +jump_to()
        +toggle_disasm_view()
    }
    
    class InfoDock {
        +selected_insns
        +selected_operands
        +selected_blocks
        +selected_labels
        +hovered_block
        +hovered_edge
        +smart_highlighting
    }
    
    class QDisassemblyGraph {
        +QDisassemblyBaseControl
        +QZoomableDraggableGraphicsView
        -FunctionGraph function_graph
        +show_instruction()
        +reload()
        +refresh()
    }
    
    class QLinearDisassembly {
        +QDisassemblyBaseControl
        +QAbstractScrollArea
        -QLinearDisassemblyView _viewer
        +navigate_to_addr()
        +reload()
        +refresh()
    }
    
    DisassemblyView *-- InfoDock : contains
    DisassemblyView *-- QDisassemblyGraph : contains
    DisassemblyView *-- QLinearDisassembly : contains
    DisassemblyView *-- QDisasmStatusBar : contains
    
    class QDisasmStatusBar {
        +NavToolbar _nav_toolbar
        +QLabel _function_label
        +QComboBox _view_combo
        +QComboBox _disasm_level_combo
    }
    
    class QBlock {
        +addr
        +addr_to_insns
        +addr_to_labels
        +refresh()
        +reload()
    }
    
    class QInstruction {
        +addr
        +insn
        +out_branch
        +selected
        +refresh()
    }
    
    class QOperand {
        +text
        +operand
        +variable
        +is_constant
        +constant_value
        +selected
        +refresh()
    }
    
    QDisassemblyGraph ..> QGraphBlock : creates
    QLinearDisassembly ..> QLinearBlock : creates
    QGraphBlock --|> QBlock : inherits
    QLinearBlock --|> QBlock : inherits
    QBlock o-- QInstruction : contains
    QInstruction o-- QOperand : contains
```

Sources: [angrmanagement/ui/views/disassembly_view.py:60-902](angrmanagement/ui/views/disassembly_view.py:60-902), [angrmanagement/ui/widgets/qdisasm_graph.py:61-380](angrmanagement/ui/widgets/qdisasm_graph.py:61-380), [angrmanagement/ui/widgets/qlinear_viewer.py:64-543](angrmanagement/ui/widgets/qlinear_viewer.py:64-543), [angrmanagement/logic/disassembly/info_dock.py:33-318](angrmanagement/logic/disassembly/info_dock.py:33-318)

## Display Modes

The Disassembly View offers two primary modes for visualizing code:

### Graph View

The graph view displays the control flow graph of a function, showing each basic block as a node and control flow transitions as edges between nodes. This view is effective for understanding the structure and flow of a function, especially for complex code with many branches and loops.

The graph is implemented using `QDisassemblyGraph`, which combines a zoomable, draggable canvas with node rendering and edge routing. Nodes are represented by `QGraphBlock` objects, and edges are created and routed by the `EdgeRouter` and `GraphLayouter` classes.

### Linear View

The linear view displays a sequential, traditional disassembly listing format, similar to what most disassemblers provide. This view is useful for examining code in a linear fashion and for viewing large contiguous sections of code that may span multiple functions.

The linear view is implemented using `QLinearDisassembly` and shows memory regions, functions, blocks, and data objects in a scrollable view.

```mermaid
flowchart TB
    subgraph "DisassemblyView"
        Toggle["toggle_disasm_view()"]
        GraphView["QDisassemblyGraph"]
        LinearView["QLinearDisassembly"]
        Toggle -->|switch between| GraphView
        Toggle -->|switch between| LinearView
    end
    
    subgraph "Graph View Components"
        GraphView --> FunctionGraph["FunctionGraph"]
        FunctionGraph --> QGraphBlock["QGraphBlock (Basic Blocks)"]
        FunctionGraph --> EdgeRouter["EdgeRouter (Connections)"]
        QGraphBlock --> QInstruction["QInstruction (Assembly)"]
        QInstruction --> QOperand["QOperand (Instruction Parts)"]
    end
    
    subgraph "Linear View Components"
        LinearView --> QLinearBlock["QLinearBlock"]
        LinearView --> QMemoryDataBlock["QMemoryDataBlock"]
        LinearView --> QUnknownBlock["QUnknownBlock"]
        QLinearBlock --> QLInstruction["QInstruction (Assembly)"]
    end
```

Sources: [angrmanagement/ui/views/disassembly_view.py:594-636](angrmanagement/ui/views/disassembly_view.py:594-636), [angrmanagement/ui/widgets/qdisasm_graph.py:61-380](angrmanagement/ui/widgets/qdisasm_graph.py:61-380), [angrmanagement/ui/widgets/qlinear_viewer.py:64-543](angrmanagement/ui/widgets/qlinear_viewer.py:64-543)

## Disassembly Levels

The Disassembly View supports three different representation levels, allowing users to view code at different levels of abstraction:

1. **Machine Code**: The native assembly language of the target architecture (e.g., x86, ARM).
2. **Lifter IR**: The intermediate representation used by the architecture's instruction lifter.
3. **AIL**: angr's Intermediate Language, a higher-level representation used for analysis.

These different levels can be toggled via the status bar's dropdown menu or through keyboard shortcuts.

```mermaid
flowchart TB
    Status["QDisasmStatusBar"]
    LevelCombo["_disasm_level_combo"]
    Status --> LevelCombo
    
    subgraph "Disassembly Levels"
        MachineCode["DisassemblyLevel.MachineCode"]
        LifterIR["DisassemblyLevel.LifterIR"]
        AIL["DisassemblyLevel.AIL"]
    end
    
    LevelCombo -->|select| MachineCode
    LevelCombo -->|select| LifterIR
    LevelCombo -->|select| AIL
    
    MachineCode --> MCRenderer["Native Assembly Rendering"]
    LifterIR --> IRRenderer["IR Display"]
    AIL --> AILRenderer["AIL Statements View"]
```

Sources: [angrmanagement/ui/widgets/qdisasm_statusbar.py:74-80](angrmanagement/ui/widgets/qdisasm_statusbar.py:74-80), [angrmanagement/ui/widgets/qdisasm_base_control.py:16-20](angrmanagement/ui/widgets/qdisasm_base_control.py:16-20), [angrmanagement/ui/views/disassembly_view.py:133-150](angrmanagement/ui/views/disassembly_view.py:133-150)

## Navigation and User Interface

The Disassembly View provides several navigation mechanisms and UI components that help users analyze binary code:

### Status Bar

The status bar at the top of the view provides:
- Navigation buttons (back, forward)
- Current function display
- View mode selection (Graph/Linear)
- Disassembly level selection
- Options menu

### Context Menus

Context menus provide access to various actions depending on the selected element:
- **Instruction context menu**: Provides operations like "Create comment", "XRef", "Hook", etc.
- **Label context menu**: Allows renaming labels, jumping to an address, etc.
- **Operand context menu**: Enabled when clicking on instruction operands, with specialized options.

### Keyboard Navigation

Several keyboard shortcuts are available for navigation and interaction:
- **G**: Jump to address
- **Alt+Left/Right**: Navigate back/forward in history
- **Tab**: Switch to decompile view
- **Semicolon**: Add comment
- **Space**: Toggle between graph and linear views
- **Escape**: Jump back

```mermaid
sequenceDiagram
    participant User
    participant DisassemblyView
    participant JumpHistory
    participant InfoDock
    participant Function
    participant Graph
    
    User->>DisassemblyView: Click function in FunctionsView
    DisassemblyView->>JumpHistory: Record jump
    DisassemblyView->>Function: Load function data
    DisassemblyView->>Graph: Display function graph
    User->>Graph: Double-click instruction operand
    Graph->>InfoDock: Select operand
    Graph->>DisassemblyView: Jump to target address
    DisassemblyView->>JumpHistory: Record jump
    DisassemblyView->>Function: Load new function
    DisassemblyView->>Graph: Display new function
    User->>DisassemblyView: Press Alt+Left
    DisassemblyView->>JumpHistory: Request previous address
    JumpHistory-->>DisassemblyView: Return to previous location
    DisassemblyView->>Graph: Display previous function
```

Sources: [angrmanagement/ui/views/disassembly_view.py:273-314](angrmanagement/ui/views/disassembly_view.py:273-314), [angrmanagement/ui/widgets/qdisasm_statusbar.py:19-145](angrmanagement/ui/widgets/qdisasm_statusbar.py:19-145)

## User Interaction and Selection

The Disassembly View implements a sophisticated selection model that allows users to interact with various elements of the disassembly:

### Selection Model

The `InfoDock` class maintains the selection state, including:
- Selected instructions
- Selected operands
- Selected blocks
- Hovered elements
- Selected labels
- Selected variables

This selection state is synchronized between the graph and linear views, ensuring a consistent user experience regardless of which view is active.

### Instruction Rendering

Instructions are rendered using the `QInstruction` class, which handles:
- Displaying the instruction address
- Displaying the mnemonic
- Rendering operands
- Displaying comments or referenced strings
- Highlighting selected instructions

### Operand Handling

Operands are rendered using the `QOperand` class, which provides:
- Text representation of the operand
- Highlighting when selected
- Detection of constants, registers, and memory references
- Integration with variable recovery
- Support for branch targets

```mermaid
flowchart TB
    subgraph "Selection Model"
        InfoDock["InfoDock"]
        SelectedInsns["selected_insns"]
        SelectedOperands["selected_operands"]
        SelectedBlocks["selected_blocks"]
        HoveredBlock["hovered_block"]
        SelectedLabels["selected_labels"]
        
        InfoDock --> SelectedInsns
        InfoDock --> SelectedOperands
        InfoDock --> SelectedBlocks
        InfoDock --> HoveredBlock
        InfoDock --> SelectedLabels
    end
    
    subgraph "User Interactions"
        Click["Mouse Click"]
        DoubleClick["Double Click"]
        RightClick["Right Click"]
        Hover["Mouse Hover"]
        KeyPress["Key Press"]
        
        Click --> Selection["Toggle Selection"]
        DoubleClick --> Navigate["Navigate to Target"]
        RightClick --> ContextMenu["Show Context Menu"]
        Hover --> Highlight["Highlight Element"]
        KeyPress --> Commands["Execute Command"]
    end
    
    Selection -->|updates| InfoDock
    Navigate -->|updates| JumpHistory["Jump History"]
    ContextMenu -->|performs action on| SelectedElement["Selected Element"]
```

Sources: [angrmanagement/logic/disassembly/info_dock.py:33-318](angrmanagement/logic/disassembly/info_dock.py:33-318), [angrmanagement/ui/widgets/qinstruction.py:21-318](angrmanagement/ui/widgets/qinstruction.py:21-318), [angrmanagement/ui/widgets/qoperand.py:20-525](angrmanagement/ui/widgets/qoperand.py:20-525)

## Display Customization

The Disassembly View offers several customization options to tailor the display according to user preferences:

### Visual Options

- **Show Addresses**: Toggle display of instruction addresses
- **Show Minimap**: Toggle the minimap in graph view
- **Smart Highlighting**: Toggle between variable-based and text-based highlighting
- **Show Variables**: Toggle the display of recovered variables
- **Show Variable Identifiers**: Toggle display of internal variable identifiers
- **Show Exception Edges**: Toggle display of exception handling edges

These options can be toggled via commands or through the options menu in the status bar.

### Graph Appearance

The graph view's appearance is heavily customizable through the configuration system:
- Node background color
- Selected node border color
- Mnemonic, operand, and address colors
- Comment and string colors
- Font configuration

```mermaid
flowchart TB
    Options["DisassemblyView Options"]
    
    Options --> ShowAddr["show_address"]
    Options --> ShowMinimap["show_minimap"]
    Options --> SmartHighlight["smart_highlighting"]
    Options --> ShowVars["show_variable"]
    Options --> ShowVarIds["show_variable_identifier"]
    Options --> ShowExceptionEdges["show_exception_edges"]
    
    ShowAddr -->|affects| Instructions["Instruction Display"]
    ShowMinimap -->|affects| GraphView["Graph View"]
    SmartHighlight -->|affects| OperandHighlighting["Operand Highlighting"]
    ShowVars -->|affects| VariableDisplay["Variable Display"]
    ShowVarIds -->|affects| VariableDisplay
    ShowExceptionEdges -->|affects| GraphLayout["Graph Layout"]
    
    subgraph "Commands"
        ToggleAddr["toggle_show_address()"]
        ToggleMinimap["toggle_show_minimap()"]
        ToggleHighlight["toggle_smart_highlighting()"]
        ToggleVars["toggle_show_variable()"]
        ToggleVarId["toggle_show_variable_identifier()"]
        ToggleExEdges["toggle_show_exception_edges()"]
    end
    
    ToggleAddr -->|changes| ShowAddr
    ToggleMinimap -->|changes| ShowMinimap
    ToggleHighlight -->|changes| SmartHighlight
    ToggleVars -->|changes| ShowVars
    ToggleVarId -->|changes| ShowVarIds
    ToggleExEdges -->|changes| ShowExceptionEdges
```

Sources: [angrmanagement/ui/views/disassembly_view.py:659-723](angrmanagement/ui/views/disassembly_view.py:659-723)

## Advanced Features

The Disassembly View integrates deeply with angr's analysis capabilities and provides several advanced features:

### Variable Recovery and Display

The view integrates with angr's variable recovery analysis to display:
- Memory variables
- Register variables
- Variable cross-references

Variables are rendered alongside the corresponding operands, making it easier to understand data flow within a function.

### Cross References (XRefs)

Cross-reference capabilities allow users to:
- Find references to an address
- Find references to a variable
- Navigate to the source of references

### Context-Sensitive Analysis

Several context-sensitive features are available:
- **Hook Creation**: Create hooks for functions
- **Function Documentation**: View available documentation for known functions
- **Dependency Analysis**: Analyze how values flow through a function
- **Induction Variable Analysis**: Identify and display loop induction variables

### Integration with Decompiler

The Disassembly View integrates with the Decompiler View:
- Synchronized cursor positioning
- Easy switching between views via Tab key
- Parallel analysis of the same function

```mermaid
flowchart TB
    DisassemblyView["DisassemblyView"]
    
    DisassemblyView --> XRef["XRef Dialog"]
    DisassemblyView --> Hook["Hook Dialog"]
    DisassemblyView --> Rename["Rename Dialog"]
    DisassemblyView --> Comment["Set Comment"]
    DisassemblyView --> DependsOn["DependsOn Analysis"]
    DisassemblyView --> FuncDoc["Function Documentation"]
    
    DisassemblyView -->|Tab key| CodeView["Code View (Decompiler)"]
    
    subgraph "Synchronized Selection"
        SyncCursor["Synchronized Cursor"]
        HighlightRegion["Synchronized Highlight Region"]
        DisassemblyView -->|synchronizes with| SyncCursor
        DisassemblyView -->|creates| HighlightRegion
        SyncCursor -->|shared with other views| OtherViews["Other Views"]
    end
    
    subgraph "Variable Recovery"
        VarRecovery["Variable Recovery Analysis"]
        VarManager["Variable Manager"]
        Variables["Recovered Variables"]
        
        VarRecovery --> VarManager
        VarManager --> Variables
        Variables -->|displayed in| DisassemblyView
    end
```

Sources: [angrmanagement/ui/views/disassembly_view.py:460-507](angrmanagement/ui/views/disassembly_view.py:460-507), [angrmanagement/ui/views/disassembly_view.py:550-589](angrmanagement/ui/views/disassembly_view.py:550-589), [angrmanagement/ui/widgets/qoperand.py:226-322](angrmanagement/ui/widgets/qoperand.py:226-322)

## Graph Rendering

The graph rendering system is one of the most complex parts of the Disassembly View, responsible for laying out and drawing the control flow graph:

### Graph Layout

The layout algorithm uses a modified Sugiyama approach implemented in the `GraphLayouter` class:
1. Convert the function's CFG to an acyclic graph
2. Assign rows to nodes based on topological order
3. Assign columns to minimize edge crossings
4. Route edges between nodes

### Block Rendering

Each basic block is rendered as a `QGraphBlock`, which contains:
- A list of instructions (`QInstruction`)
- Labels associated with the block's address
- Variables defined in the block

### Edge Routing

The `EdgeRouter` class handles routing edges between blocks, supporting:
- Different edge types (direct, conditional true/false branches, back edges)
- Edge styling based on type
- Smart path routing to avoid overlaps

```mermaid
flowchart TB
    Function["Function"] --> Supergraph["to_supergraph()"]
    Supergraph --> GraphLayouter["GraphLayouter"]
    
    GraphLayouter --> NodePositions["Node Coordinates"]
    GraphLayouter --> EdgesList["Edges List"]
    
    EdgesList --> EdgeRouter["EdgeRouter"]
    EdgeRouter --> RoutedEdges["Routed Edges"]
    
    NodePositions --> QGraphBlock["QGraphBlock Positions"]
    RoutedEdges --> QGraphArrow["QDisasmGraphArrow"]
    
    QGraphBlock --> Instructions["QInstruction"]
    QGraphBlock --> Labels["QBlockLabel"]
    
    Instructions --> Operands["QOperand"]
    
    subgraph "Rendering Pipeline"
        QDisassemblyGraph["QDisassemblyGraph"]
        QScene["QGraphicsScene"]
        QPainter["QPainter"]
        
        QDisassemblyGraph --> QScene
        QScene --> QPainter
    end
```

Sources: [angrmanagement/utils/graph_layouter.py:15-388](angrmanagement/utils/graph_layouter.py:15-388), [angrmanagement/ui/widgets/qblock.py:29-421](angrmanagement/ui/widgets/qblock.py:29-421), [angrmanagement/ui/widgets/qdisasm_graph.py:116-318](angrmanagement/ui/widgets/qdisasm_graph.py:116-318)

## Linear View Implementation

The linear view provides a traditional, sequential disassembly listing:

### Memory Region Handling

The linear view displays content from the Control Flow Blanket (CFB), showing:
- Code blocks
- Data regions
- Unknown memory regions

### Navigation Model

The linear view's navigation model is offset-based:
1. Memory regions are mapped to offset ranges
2. Navigation converts between addresses and offsets
3. Scrolling updates the visible offset range

### Object Rendering

Different objects are rendered based on their type:
- `QLinearBlock` for code blocks
- `QMemoryDataBlock` for data regions
- `QUnknownBlock` for unidentified regions

```mermaid
flowchart TB
    QLinearDisassembly["QLinearDisassembly"]
    QLinearDisassemblyView["QLinearDisassemblyView"]
    
    QLinearDisassembly -->|contains| QLinearDisassemblyView
    QLinearDisassembly -->|maintains| OffsetMapping["Offset to Region Mapping"]
    QLinearDisassembly -->|maintains| AddrMapping["Address to Region Offset"]
    
    ScrollBar["Vertical ScrollBar"] -->|changes| Offset["Current Offset"]
    Offset -->|determines| VisibleObjects["Visible Objects"]
    
    VisibleObjects -->|rendered as| ObjectsInScene["Objects in Scene"]
    
    CFB["Control Flow Blanket"] -->|provides| MemoryRegions["Memory Regions"]
    MemoryRegions -->|converted to| Paintables["Paintable Objects"]
    
    Paintables -->|can be| QLinearBlock["QLinearBlock"]
    Paintables -->|can be| QMemoryDataBlock["QMemoryDataBlock"] 
    Paintables -->|can be| QUnknownBlock["QUnknownBlock"]
    
    QLinearBlock -->|contains| Instructions["QInstruction"]
    QMemoryDataBlock -->|displays| DataValues["Data Values"]
```

Sources: [angrmanagement/ui/widgets/qlinear_viewer.py:34-543](angrmanagement/ui/widgets/qlinear_viewer.py:34-543)

## Integration with Analysis Systems

The Disassembly View integrates with several angr analysis systems:

### Variable Recovery

The view displays recovered variables from angr's variable recovery analysis:
- Variables are displayed alongside operands
- Variable cross-references can be explored
- Variables can be renamed

### Control Flow Analysis

The view leverages angr's control flow analysis:
- Displays the CFG of functions
- Categorizes edges (true/false branches, back edges)
- Shows exception handling edges

### Induction Variable Analysis

Support for displaying results of loop analysis:
- Identified induction variables
- Loop stride and initial values
- Custom variable rendering

### Integration with Function Manager

The view interacts with angr's function manager:
- Displays function names and prototypes
- Allows renaming functions
- Shows cross-references between functions

```mermaid
flowchart TB
    DisassemblyView["DisassemblyView"]
    
    subgraph "angr Analysis Components"
        CFG["CFG Analysis"]
        VarRecovery["Variable Recovery"]
        Clinic["Clinic (AIL)"]
        Disassembly["Disassembly Analysis"]
        Functions["Function Manager"]
        KB["Knowledge Base"]
    end
    
    DisassemblyView -->|uses| CFG
    DisassemblyView -->|uses| VarRecovery
    DisassemblyView -->|uses for AIL| Clinic
    DisassemblyView -->|uses for assembly| Disassembly
    DisassemblyView -->|accesses| Functions
    DisassemblyView -->|stores comments in| KB
    
    subgraph "User Interaction Flows"
        RenameLabel["Rename Label/Function"]
        JumpTo["Jump To Address"]
        AddComment["Add Comment"]
        RenameVar["Rename Variable"]
    end
    
    RenameLabel -->|updates| KB
    RenameLabel -->|updates| Functions
    JumpTo -->|queries| CFG
    AddComment -->|updates| KB
    RenameVar -->|updates| VarRecovery
```

Sources: [angrmanagement/ui/views/disassembly_view.py:749-784](angrmanagement/ui/views/disassembly_view.py:749-784), [angrmanagement/ui/widgets/qoperand.py:226-523](angrmanagement/ui/widgets/qoperand.py:226-523)

## Conclusion

The Disassembly View is a central component of angr-management, providing powerful and flexible visualization of binary code. It combines sophisticated graph layout algorithms, advanced visualization techniques, and deep integration with angr's analysis capabilities to deliver a comprehensive interface for binary analysis.

Key strengths of the implementation include:
- Support for multiple visualization modes (graph and linear)
- Multiple disassembly levels (machine code, lifter IR, AIL)
- Extensive customization options
- Tight integration with other views and analysis systems
- Rich user interaction model

The view's architecture balances performance, interactivity, and feature richness to provide an effective tool for binary analysis tasks ranging from simple code navigation to complex vulnerability assessment.

---

# Page: Code View

# Code View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/plugins/base_plugin.py](angrmanagement/plugins/base_plugin.py)
- [angrmanagement/plugins/plugin_manager.py](angrmanagement/plugins/plugin_manager.py)
- [angrmanagement/plugins/sample_plugin.py](angrmanagement/plugins/sample_plugin.py)
- [angrmanagement/ui/dialogs/rename_node.py](angrmanagement/ui/dialogs/rename_node.py)
- [angrmanagement/ui/dialogs/retype_node.py](angrmanagement/ui/dialogs/retype_node.py)
- [angrmanagement/ui/documents/qcodedocument.py](angrmanagement/ui/documents/qcodedocument.py)
- [angrmanagement/ui/menus/function_context_menu.py](angrmanagement/ui/menus/function_context_menu.py)
- [angrmanagement/ui/views/code_view.py](angrmanagement/ui/views/code_view.py)
- [angrmanagement/ui/widgets/qccode_edit.py](angrmanagement/ui/widgets/qccode_edit.py)
- [angrmanagement/ui/widgets/qdecomp_options.py](angrmanagement/ui/widgets/qdecomp_options.py)

</details>



The Code View is a core component of angr-management that displays decompiled pseudocode of binary functions. It provides an intuitive interface for analyzing decompiled code, navigating between functions, and manipulating code elements like variables and function calls. For information about the disassembly representation, see [Disassembly View](#3.2).

## Overview

The Code View transforms binary code into readable C-like pseudocode through angr's decompiler. It allows users to:

- View decompiled pseudocode of functions
- Navigate through decompiled code
- Rename and retype variables and functions
- Cross-reference variables and functions
- Toggle code representation formats
- Customize decompilation settings and optimization passes

### Code View Architecture

```mermaid
graph TD
    subgraph "Code View Components"
        CodeView["CodeView <br> (Core component)"]
        QCCodeEdit["QCCodeEdit <br> (Text editor)"]
        QCodeDocument["QCodeDocument <br> (Document model)"]
        QDecompOptions["QDecompilationOptions <br> (Settings panel)"]
        NavToolbar["NavToolbar <br> (Navigation controls)"]
    end

    subgraph "Data Containers"
        ObjFunction["function <br> (ObjectContainer)"]
        ObjCodegen["codegen <br> (ObjectContainer)"]
        ObjAddr["addr <br> (ObjectContainer)"]
        ObjCurrentNode["current_node <br> (ObjectContainer)"]
    end

    subgraph "Decompilation Process"
        DecompJob["DecompileFunctionJob"]
        StructCodegen["CStructuredCodeGenerator"]
        VarRec["VariableRecoveryJob"]
    end

    CodeView --> QCCodeEdit
    CodeView --> QCodeDocument
    CodeView --> QDecompOptions
    CodeView --> NavToolbar
    
    CodeView --> ObjFunction
    CodeView --> ObjCodegen
    CodeView --> ObjAddr
    CodeView --> ObjCurrentNode
    
    CodeView --> DecompJob
    DecompJob --> VarRec
    DecompJob --> StructCodegen
    StructCodegen --> QCodeDocument
    
    ObjCodegen --> QCodeDocument
    
    QCCodeEdit --> QCodeDocument
```

Sources: [angrmanagement/ui/views/code_view.py:52-85](), [angrmanagement/ui/widgets/qccode_edit.py:54-69](), [angrmanagement/ui/widgets/qdecomp_options.py:42-50](), [angrmanagement/ui/documents/qcodedocument.py:24-39]()

## Core Components

### CodeView Class

The `CodeView` class is the main component that orchestrates all other elements. It manages several key pieces of state through ObjectContainers:

- `function`: The current function being decompiled
- `codegen`: The code generator object that produces pseudocode
- `addr`: The current cursor address
- `current_node`: The currently selected C-code node

The class implements decompilation, navigation, and user interaction handling.

Sources: [angrmanagement/ui/views/code_view.py:52-88]()

### QCCodeEdit

`QCCodeEdit` is a specialized code editor that handles user interactions with the decompiled code. It provides:

- Syntax highlighting for pseudocode
- Context menus for different code elements (variables, functions, constants)
- Keyboard shortcut handling
- Code selection and highlighting

Sources: [angrmanagement/ui/widgets/qccode_edit.py:54-97]()

### QCodeDocument

`QCodeDocument` represents the document model that contains the decompiled code. It maps between:

- Text positions and corresponding code nodes
- Addresses in the binary and positions in the text
- AST nodes and their text representation

This mapping enables features like highlighting related variables and navigating between related code elements.

Sources: [angrmanagement/ui/documents/qcodedocument.py:24-39]()

### QDecompilationOptions

`QDecompilationOptions` provides a widget for configuring the decompilation process, including:

- Selecting optimization passes
- Setting various decompilation options
- Configuring peephole optimizations
- Choosing preset configurations

Sources: [angrmanagement/ui/widgets/qdecomp_options.py:42-73]()

## Decompilation Process

```mermaid
sequenceDiagram
    participant User
    participant CodeView
    participant JobManager
    participant VarRecovery as "VariableRecoveryJob"
    participant DecompileJob as "DecompileFunctionJob"
    participant KnowledgeBase as "Knowledge Base"
    
    User->>CodeView: Select function
    CodeView->>CodeView: Update function container
    CodeView->>JobManager: Submit VariableRecoveryJob
    JobManager->>VarRecovery: Execute job
    VarRecovery-->>JobManager: Complete
    JobManager->>CodeView: Callback
    CodeView->>JobManager: Submit DecompileFunctionJob
    JobManager->>DecompileJob: Execute job
    DecompileJob-->>KnowledgeBase: Store decompilation
    DecompileJob-->>JobManager: Complete
    JobManager->>CodeView: Callback
    CodeView->>CodeView: Update codegen container
    CodeView->>QCodeDocument: Update document
    CodeView->>QCCodeEdit: Display pseudocode
```

When a function is selected for decompilation, the Code View initiates the following process:

1. First, a `VariableRecoveryJob` is submitted to the job manager to analyze variables and calling conventions
2. Upon completion, a `DecompileFunctionJob` is submitted, which performs the actual decompilation
3. The decompilation job applies the selected optimization passes and options
4. The resulting code generator (codegen) is stored in the knowledge base for caching
5. The Code View updates its display with the decompiled pseudocode

Sources: [angrmanagement/ui/views/code_view.py:123-187]()

## User Interaction

### Navigation

The Code View provides several navigation capabilities:

1. **Jump History**: Navigate backward and forward through previously visited functions
2. **Jump to Address**: Go directly to a specific address
3. **Jump to Function**: Navigate to a function's decompiled code
4. **Cross-references**: View and navigate to references to a variable or function

The navigation toolbar at the top of the view provides buttons for back/forward navigation.

Sources: [angrmanagement/ui/views/code_view.py:74-75](), [angrmanagement/ui/views/code_view.py:425-445]()

### Code Interaction

```mermaid
flowchart TD
    DoubleClick["Double-click on code element"] --> ElementType{"Element type?"}
    
    ElementType -->|"Function call"| CalleeFunc{"Has callee function?"}
    CalleeFunc -->|"Yes"| NavigateToFunc["Navigate to function"]
    
    ElementType -->|"Constant"| RefValues{"Has reference values?"}
    RefValues -->|"Yes"| CheckValueType{"Value type?"}
    CheckValueType -->|"Function"| NavigateToFunc
    CheckValueType -->|"Other"| JumpToValue["Jump to value address"]
    
    ElementType -->|"Variable"| VarType{"Is memory variable?"}
    VarType -->|"Yes"| JumpToVarAddr["Jump to variable address"]
    
    ElementType -->|"Label"| HasInsAddr{"Has instruction address?"}
    HasInsAddr -->|"Yes"| JumpToInsAddr["Jump to instruction address"]
    
    RightClick["Right-click on code element"] --> ContextMenu["Show context menu"]
    ContextMenu --> MenuOptions{"Menu options based on element type"}
    
    MenuOptions -->|"Variable"| VarOptions["- Rename\n- Retype\n- Toggle struct/array\n- Xrefs"]
    MenuOptions -->|"Function"| FuncOptions["- Rename\n- Retype\n- Xrefs"]
    MenuOptions -->|"Constant"| ConstOptions["- Toggle hex\n- Toggle negative\n- Toggle char\n- Toggle float/double"]
    MenuOptions -->|"Operator"| OpOptions["- Swap operands\n- Create ternary expression"]
```

Users can interact with the decompiled code in several ways:

1. **Double-clicking** on elements:
   - Function calls navigate to the called function
   - Constants with reference values navigate to their target
   - Variables with memory addresses jump to their location

2. **Right-clicking** on elements shows a context menu with options like:
   - Rename variables and functions
   - Change the type of variables and functions
   - View cross-references
   - Toggle display formats for constants

3. **Keyboard shortcuts** provide quick access to common operations

Sources: [angrmanagement/ui/views/code_view.py:398-423](), [angrmanagement/ui/widgets/qccode_edit.py:132-176]()

### Renaming and Retyping

The Code View allows users to rename and retype various code elements:

- **Variables**: Change the name or type of local variables, global variables, and function arguments
- **Functions**: Rename functions or change their signature
- **Struct fields**: Rename fields in structures

These changes are propagated to the knowledge base and reflected throughout the UI.

Sources: [angrmanagement/ui/dialogs/rename_node.py:49-174](), [angrmanagement/ui/dialogs/retype_node.py:85-204]()

## Decompilation Options

The decompilation options panel allows fine-tuning of the decompilation process. Users can:

1. Select from predefined presets
2. Enable/disable specific optimization passes
3. Configure peephole optimizations
4. Set various decompilation options

Changes to these options can be applied to regenerate the pseudocode with different settings.

Sources: [angrmanagement/ui/widgets/qdecomp_options.py:42-233]()

## Code View UI Layout

```mermaid
graph TD
    subgraph "Code View Layout"
        MainView["Main View Container"]
        StatusBar["Status Bar"]
        EditorArea["Editor Area"]
        OptionsPanel["Decompilation Options Panel"]
    end
    
    StatusBar --> NavToolbar["Navigation Toolbar"]
    StatusBar --> ViewSelector["View Selector Dropdown"]
    StatusBar --> OptionsToggle["Options Toggle Button"]
    
    EditorArea --> TextEditor["QCCodeEdit <br> (Code Editor)"]
    
    OptionsPanel --> OptimizationPasses["Optimization Passes"]
    OptionsPanel --> PeepholeOpts["Peephole Optimizations"]
    OptionsPanel --> DecompOptions["Decompilation Options"]
    OptionsPanel --> PresetSelector["Preset Selector"]
    
    MainView --> StatusBar
    MainView --> EditorArea
    MainView --> OptionsPanel
```

The Code View's UI is organized into several sections:

1. **Status Bar**: Contains navigation controls, view selector, and options toggle
2. **Editor Area**: Displays the decompiled pseudocode with syntax highlighting
3. **Decompilation Options Panel**: A collapsible panel for controlling decompilation settings

The view selector dropdown allows switching between different representations of the same function (e.g., pseudocode and other formats if available).

Sources: [angrmanagement/ui/views/code_view.py:491-547]()

## Plugin Integration

The Code View supports extension through the plugin system. Plugins can:

1. Instrument the Code View to add custom functionality
2. Add context menu items for code elements
3. Listen for events like variable renaming or function retyping
4. Modify the decompilation process by adding custom optimization passes

When a plugin is activated, its `instrument_code_view` method is called, allowing it to integrate with the Code View.

Sources: [angrmanagement/plugins/plugin_manager.py:133-135](), [angrmanagement/plugins/base_plugin.py:107-108]()

## Example Use Cases

### Analyzing Function Behavior

1. Navigate to a function of interest in the Functions View
2. View the decompiled pseudocode in the Code View
3. Analyze the logic, variable usage, and control flow
4. Rename variables and functions to make the code more readable
5. Set proper types to clarify data structures and function signatures

### Cross-Referencing

1. Right-click on a variable or function call
2. Select "Xrefs" from the context menu
3. View all references to the selected element
4. Navigate to any of the references to explore usage

### Customizing Decompilation

1. Click the options toggle in the status bar to show the Decompilation Options panel
2. Select a preset configuration or customize individual options
3. Enable or disable specific optimization passes
4. Click "Apply" to regenerate the pseudocode with the new settings

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| Tab | Switch between Code View and Disassembly View |
| G | Open jump dialog |
| Esc | Navigate back to previous address |
| Space | Cycle through available view formats |
| N | Rename selected element |
| X | Show cross-references for selected element |
| Y | Change type of selected element |
| H | Toggle hex format for constants |
| R | Toggle character format for constants |
| _ | Toggle negative format for constants |
| / or ? | Add/edit comment |
| Ctrl+- | Zoom out |
| Ctrl+= | Zoom in |

Sources: [angrmanagement/ui/views/code_view.py:451-473](), [angrmanagement/ui/widgets/qccode_edit.py:251-284]()

## Integration with Other Views

The Code View is synchronized with other views in angr-management, particularly the Disassembly View. When navigating in one view, the other views update to show the same function or address. This allows for seamless transitions between viewing assembly code and decompiled pseudocode.

The relationship between Code View and other views is maintained through address tracking and function selection, both of which are shared across the workspace.

Sources: [angrmanagement/ui/views/code_view.py:455-456]()

---

# Page: Hex View

# Hex View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/tagged_interval_map.py](angrmanagement/data/tagged_interval_map.py)
- [angrmanagement/ui/menus/view_menu.py](angrmanagement/ui/menus/view_menu.py)
- [angrmanagement/ui/view_manager.py](angrmanagement/ui/view_manager.py)
- [angrmanagement/ui/views/__init__.py](angrmanagement/ui/views/__init__.py)
- [angrmanagement/ui/views/console_view.py](angrmanagement/ui/views/console_view.py)
- [angrmanagement/ui/views/hex_view.py](angrmanagement/ui/views/hex_view.py)
- [angrmanagement/ui/views/interaction_view.py](angrmanagement/ui/views/interaction_view.py)
- [angrmanagement/ui/views/view.py](angrmanagement/ui/views/view.py)
- [angrmanagement/ui/widgets/qfeature_map.py](angrmanagement/ui/widgets/qfeature_map.py)
- [tests/test_tagged_interval_map.py](tests/test_tagged_interval_map.py)

</details>



The Hex View provides a traditional hexadecimal editor interface for examining and modifying binary data within angr-management. It allows users to view and edit individual bytes in both hexadecimal and ASCII formats, visualize memory regions, set breakpoints, and apply patches to the binary.

![Hex View Screenshot](placeholder-for-screenshot)

## Overview

The Hex View consists of two main components:
1. The hex editor area that displays memory contents in both hexadecimal and ASCII representations
2. A feature map that provides a visual overview of the entire binary memory space

```mermaid
graph TD
    subgraph "Hex View Components"
        HV["HexView"] --> HGO["HexGraphicsObject<br>(Hex Editor)"]
        HV --> QFM["QFeatureMap<br>(Memory Overview)"]
        
        HGO --> HexDisplay["Hex/ASCII Display"]
        HGO --> HighlightRegions["Highlight Regions"]
        
        HighlightRegions --> BP["Breakpoint Regions"]
        HighlightRegions --> PR["Patch Regions"]
        
        QFM --> FMSI["Feature Map Scene Item"]
    end
```

Sources: [angrmanagement/ui/views/hex_view.py:1-70]()

## Architecture

The Hex View is implemented as a specialized view that integrates with angr-management's view system. It inherits from `SynchronizedInstanceView`, allowing it to synchronize with other views like the Disassembly View and Code View.

```mermaid
classDiagram
    class BaseView {
        +workspace
        +category
        +default_docking_position
    }
    class InstanceView {
        +instance
    }
    class SynchronizedInstanceView {
        +sync_state
        +set_synchronized_cursor_address()
    }
    class HexView {
        +inner_widget
        +jump_to()
        +on_bytes_changed()
    }
    
    BaseView <|-- InstanceView
    InstanceView <|-- SynchronizedInstanceView
    SynchronizedInstanceView <|-- HexView
```

Sources: [angrmanagement/ui/views/view.py:22-307](), [angrmanagement/ui/views/hex_view.py:1-70]()

## Main Components

### HexView

The `HexView` class is the main container that integrates the hex editor into the angr-management UI framework. It manages the data sources, handles synchronization with other views, and provides an interface for other components to interact with the hex editor.

The view can display data from different sources:

```mermaid
graph LR
    HexView["HexView"] --> DataSources["Data Sources"]
    DataSources --> Loader["Loader<br>(Binary File)"]
    DataSources --> Debugger["Debugger<br>(Live Memory)"]
```

Sources: [angrmanagement/ui/views/hex_view.py:62-70]()

### HexGraphicsObject

The `HexGraphicsObject` is the core visualization component that renders binary data in both hexadecimal and ASCII formats. It handles user interactions like:
- Text rendering of address, hex bytes, and ASCII representation
- Cursor management and navigation
- Byte selection and editing
- Highlighting of special regions

```mermaid
graph TD
    HGO["HexGraphicsObject"] --> Display["Display Layout"]
    Display --> AddrCol["Address Column"]
    Display --> HexCols["Hex Columns"]
    Display --> ASCIICols["ASCII Columns"]
    
    HGO --> Interaction["User Interaction"]
    Interaction --> Cursor["Cursor Management"]
    Interaction --> Selection["Selection"]
    Interaction --> Editing["Byte Editing"]
    
    HGO --> HL["Highlighting"]
    HL --> BPHighlight["Breakpoint Highlights"]
    HL --> PatchHighlight["Patch Highlights"]
```

Sources: [angrmanagement/ui/views/hex_view.py:243-1009]()

### QFeatureMap

The `QFeatureMap` widget provides a visual overview of the entire binary memory space. It shows different types of memory regions (code, data, strings) and allows quick navigation to different parts of the binary.

```mermaid
graph TD
    QFM["QFeatureMap"] --> FMSI["FeatureMapItem"]
    FMSI --> Regions["Memory Regions"]
    FMSI --> Cursors["Cursor Indicators"]
    FMSI --> Tags["Feature Tags<br>(Code, Data, Strings)"]
    
    Regions --> TIM["TaggedIntervalMap<br>(Efficient Memory Mapping)"]
```

Sources: [angrmanagement/ui/widgets/qfeature_map.py:67-794]()

## Highlight Regions

The Hex View supports highlighting specific memory regions to indicate special properties:

1. **Breakpoint Highlight Regions**: Display memory locations where breakpoints are set
2. **Patch Highlight Regions**: Show areas where the binary has been modified with patches

Each highlight type has its own context menu options and appearance.

```mermaid
graph TD
    HHR["HexHighlightRegion<br>(Base Class)"] --> BPHR["BreakpointHighlightRegion"]
    HHR --> PHR["PatchHighlightRegion"]
    
    BPHR --> BPMenu["Breakpoint Menu<br>(Remove)"]
    PHR --> PMenu["Patch Menu<br>(Split, Comment, Revert)"]
```

Sources: [angrmanagement/ui/views/hex_view.py:71-241]()

## Integration with View System

The Hex View integrates with angr-management's view management system to provide a consistent user experience. It can be opened, closed, and arranged like other views in the interface.

```mermaid
graph TD
    ViewManager["ViewManager"] --> Views["Views"]
    Views --> HexView["HexView"]
    Views --> DisassemblyView["DisassemblyView"]
    Views --> CodeView["CodeView"]
    
    ViewManager --> ViewSynchronization["View Synchronization"]
    ViewSynchronization --> SSO["Synchronized State Object"]
    SSO --> SyncCursor["Synchronized Cursor"]
    SSO --> SyncHighlights["Synchronized Highlights"]
```

Sources: [angrmanagement/ui/view_manager.py:21-231]()

## User Interactions

### Navigation

The Hex View provides several ways to navigate through memory:

| Key/Action | Effect |
|------------|--------|
| Arrow Keys | Navigate through bytes |
| Page Up/Down | Jump by pages |
| Home/End | Jump to start/end of current line |
| Mouse Click | Position cursor |
| Feature Map Click | Jump to memory location |

Sources: [angrmanagement/ui/views/hex_view.py:679-718]()

### Editing

Users can edit bytes in both hexadecimal and ASCII mode:

| Mode | Keys | Effect |
|------|------|--------|
| Hex | 0-9, A-F | Edit hexadecimal values |
| ASCII | Printable characters | Replace byte with ASCII value |

Ctrl+Space toggles between hex and ASCII editing modes.

Sources: [angrmanagement/ui/views/hex_view.py:724-736]()

### Context Menus

Right-clicking on highlighted regions provides context-specific options:

1. **Breakpoint Regions**:
   - Remove breakpoint

2. **Patch Regions**:
   - Split patch at cursor position
   - Set patch comment
   - Revert patch

Sources: [angrmanagement/ui/views/hex_view.py:96-118](), [angrmanagement/ui/views/hex_view.py:139-172]()

## TaggedIntervalMap: Efficient Memory Range Management

The Feature Map uses a `TaggedIntervalMap` to efficiently represent and visualize memory regions. This data structure:

- Tracks intervals of memory with associated tag values
- Efficiently handles overlapping intervals
- Provides different levels of detail based on the zoom level
- Merges adjacent intervals with the same tag values

```mermaid
graph TD
    TIM["TaggedIntervalMap"] --> SortedDict["SortedDict<br>(Interval Storage)"]
    TIM --> Add["add()<br>(Add Intervals)"]
    TIM --> Iterate["irange()<br>(Iterate Over Intervals)"]
    
    LOD["Level of Detail"] --> TIM
    LOD --> BinBits["Binning Bits<br>(Control Detail Level)"]
```

Sources: [angrmanagement/data/tagged_interval_map.py:11-117](), [angrmanagement/ui/widgets/qfeature_map.py:145-150]()

## Usage Examples

### Opening the Hex View

The Hex View can be opened from the View menu or programmatically:

```python
# Open from View menu: View -> Hex
# Or programmatically:
workspace.create_and_show_hex_view()
```

Sources: [angrmanagement/ui/menus/view_menu.py:38](), [angrmanagement/ui/menus/view_menu.py:124]()

### Synchronizing with Other Views

When synchronizing with other views like the Disassembly View, actions in one view (like navigating to an address) will be reflected in the other synchronized views.

Sources: [angrmanagement/ui/views/view.py:176-228]()

### Setting and Managing Breakpoints

Breakpoints set in the Hex View will be displayed as highlighted regions and can be managed through the context menu.

Sources: [angrmanagement/ui/views/hex_view.py:96-118]()

### Applying Patches

The Hex View allows editing bytes directly, creating patches that can be managed, split, or reverted as needed.

Sources: [angrmanagement/ui/views/hex_view.py:139-172]()

## Technical Implementation Details

### HexGraphicsObject Rendering

The hex editor's rendering is implemented in the `paint` method of `HexGraphicsObject`, which handles:

1. Drawing the background for each row
2. Rendering highlight regions for breakpoints and patches
3. Drawing the selection region
4. Rendering text for addresses, hex values, and ASCII representation

Performance optimizations include:
- Only rendering visible portions of the view
- Caching brushes and pens for rendering
- Efficient handling of large binary files

Sources: [angrmanagement/ui/views/hex_view.py:919-1009]()

### Feature Map Visualization

The Feature Map visualizes memory regions by:
1. Mapping address ranges to screen coordinates
2. Using different levels of detail based on the zoom level
3. Representing different memory content types with different appearances

It handles user interactions with mouse events to navigate through the binary.

Sources: [angrmanagement/ui/widgets/qfeature_map.py:102-610]()

## Conclusion

The Hex View is a powerful component of angr-management that provides low-level byte examination and editing capabilities. It integrates with other views to provide a comprehensive interface for binary analysis and modification.

---

# Page: Functions View

# Functions View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/instance.py](angrmanagement/data/instance.py)
- [angrmanagement/ui/main_window.py](angrmanagement/ui/main_window.py)
- [angrmanagement/ui/views/functions_view.py](angrmanagement/ui/views/functions_view.py)
- [angrmanagement/ui/widgets/qfunction_table.py](angrmanagement/ui/widgets/qfunction_table.py)
- [angrmanagement/ui/workspace.py](angrmanagement/ui/workspace.py)

</details>



The Functions View provides a tabular interface for browsing, filtering, and selecting functions discovered in a binary loaded for analysis. It serves as a primary navigation tool for exploring the program's functions, allowing analysts to quickly find and select functions for further examination in other views such as the Disassembly View or Code View.

## Architecture Overview

The Functions View consists of several interconnected components that work together to display and manage function data:

```mermaid
graph TD
    FunctionsView["FunctionsView\n(Main View Class)"] --> QFunctionTable["QFunctionTable\n(Widget Container)"]
    QFunctionTable --> QFunctionTableView["QFunctionTableView\n(Table UI Component)"]
    QFunctionTable --> QFunctionTableFilterBox["QFunctionTableFilterBox\n(Search Component)"]
    QFunctionTable --> FunctionTableToolbar["FunctionTableToolbar\n(UI Controls)"]
    QFunctionTableView --> QFunctionTableModel["QFunctionTableModel\n(Data Model)"]
    QFunctionTableView --> QFunctionTableHeaderView["QFunctionTableHeaderView\n(Column Management)"]
    QFunctionTableView --> FunctionContextMenu["FunctionContextMenu\n(Right-click Menu)"]
    QFunctionTableModel --- FunctionManager["Instance.kb.functions\n(Function Data)"]
    FunctionsView --- Workspace["Workspace.on_function_selected()"]
```

Sources: [angrmanagement/ui/views/functions_view.py:16-86](), [angrmanagement/ui/widgets/qfunction_table.py:39-138](), [angrmanagement/ui/widgets/qfunction_table.py:447-597]()

## Data Flow

When a user interacts with the Functions View, data flows through the system as follows:

```mermaid
sequenceDiagram
    participant User
    participant FunctionsView
    participant QFunctionTable
    participant QFunctionTableModel
    participant Instance
    participant Workspace
    
    User->>FunctionsView: Open Functions View
    FunctionsView->>QFunctionTable: Initialize
    FunctionsView->>Instance: Subscribe to cfg changes
    
    Note over FunctionsView,Instance: When CFG is generated/updated
    
    Instance-->>FunctionsView: CFG updated event
    FunctionsView->>Instance: Get kb.functions
    Instance-->>FunctionsView: Function manager
    FunctionsView->>QFunctionTable: Set function_manager
    QFunctionTable->>QFunctionTableModel: Update func_list
    
    Note over User,QFunctionTableModel: User interaction
    
    User->>QFunctionTable: Filter functions (type text)
    QFunctionTable->>QFunctionTableModel: Apply filter
    QFunctionTableModel-->>QFunctionTable: Filtered data
    
    User->>QFunctionTableView: Select function (double-click)
    QFunctionTableView->>FunctionsView: _on_function_selected callback
    FunctionsView->>Workspace: on_function_selected(func)
    Workspace->>DisassemblyView: Display selected function
```

Sources: [angrmanagement/ui/views/functions_view.py:16-86](), [angrmanagement/ui/workspace.py:184-203]()

## Function Table Display

The Function View presents information in a tabular format with the following default columns:

| Column | Description | Source Column |
| ------ | ----------- | ------------ |
| Name | Function name or demangled name | `func.demangled_name` |
| Tags | Tags associated with the function (e.g., "Xor", "Shift", "SQL") | `func.tags` |
| Address | Memory address of the function (hexadecimal) | `func.addr` |
| Binary | Name of the binary containing the function | Derived from `func.binary` |
| Size | Size of the function in bytes | `func.size` |
| Blocks | Number of basic blocks in the function | `len(func.block_addrs_set)` |
| Complexity | Cyclomatic complexity measure | `func.cyclomatic_complexity` |

Additional columns can be added by plugins through the plugin system.

Sources: [angrmanagement/ui/widgets/qfunction_table.py:44-51](), [angrmanagement/ui/widgets/qfunction_table.py:189-205]()

## Key Components

### FunctionsView

The primary view class that integrates with the workspace. It initializes the function table widget and manages its lifecycle.

Key aspects:
- Subscribes to CFG changes to reload function data
- Handles function selection and forwards it to the workspace
- Provides an API for refreshing and reloading the table

Sources: [angrmanagement/ui/views/functions_view.py:16-86]()

### QFunctionTable

The main widget containing the table, filter box, and toolbar.

Key responsibilities:
- Tracks the known function addresses to detect additions/removals
- Updates the display count of functions
- Provides filtering capabilities
- Manages the UI components for the function table

Sources: [angrmanagement/ui/widgets/qfunction_table.py:447-597]()

### QFunctionTableModel

Data model that provides function data to the table view.

Key features:
- Defines the table columns and data sources
- Handles function filtering based on keywords
- Manages function sorting
- Colors functions based on type (syscall, PLT entry, simprocedure, etc.)

Sources: [angrmanagement/ui/widgets/qfunction_table.py:39-241]()

### QFunctionTableView

The table view component that displays the function data and handles user interactions.

Key capabilities:
- Displays functions in a table format
- Handles sorting operations
- Manages function selection
- Provides keyboard navigation
- Shows context menus for selected functions

Sources: [angrmanagement/ui/widgets/qfunction_table.py:304-422]()

## Features and Usage

### Opening the Functions View

The Functions View can be accessed from the View menu or through the command palette:

```
View → Functions
```

Or using the command palette (Ctrl+Shift+P):
```
View: Functions
```

Sources: [angrmanagement/ui/main_window.py:499-542]()

### Filtering Functions

The Functions View provides a powerful filter box that allows filtering by function name, address, tags, or binary name:

1. Type in the filter box or start typing when the table has focus
2. Results are filtered in real-time
3. Press Enter to jump to the first matching function
4. Press Escape to clear the filter

The filter applies to:
- Function names (including demangled names)
- Hex addresses
- Tags
- Binary names
- Plugin-defined columns

Sources: [angrmanagement/ui/widgets/qfunction_table.py:242-272](), [angrmanagement/ui/widgets/qfunction_table.py:424-444]()

### Selecting Functions

When a function is selected in the table:

1. The function selection callback is triggered
2. The workspace is notified via `on_function_selected()`
3. The Disassembly View updates to display the selected function

Double-clicking a function jumps to it in the current or new Disassembly View.

Sources: [angrmanagement/ui/views/functions_view.py:78-85](), [angrmanagement/ui/workspace.py:184-203]()

### Column Management

Right-click on the column headers to show/hide columns:

1. A context menu shows all available columns
2. Check/uncheck columns to show/hide them
3. At least one column must remain visible

Sources: [angrmanagement/ui/widgets/qfunction_table.py:276-302]()

### Function Coloring

Functions are color-coded based on their type:

- Syscalls
- PLT entries
- SimProcedures (library functions implemented in angr)
- Alignment functions
- Signature-matched functions

The colors are customizable through the configuration system.

Sources: [angrmanagement/ui/widgets/qfunction_table.py:146-169]()

## Integration with Other Views

When a function is selected in the Functions View, the selection is forwarded to the workspace, which handles displaying the function in the appropriate view:

1. If no current view exists or the current view is not a function view, a new Disassembly View is created
2. If the current view is a function view, that view is updated to display the selected function

This integration allows seamless navigation between the Functions View and other views like the Disassembly View and Code View.

Sources: [angrmanagement/ui/workspace.py:184-203]()

## Implementation Details

### Data Updates

The Functions View updates in response to several events:

- When a CFG is generated or updated
- When the function filter is changed
- When a function is added, removed, or modified

The view uses the angr management event system to subscribe to CFG changes and responds by reloading the function data.

Sources: [angrmanagement/ui/views/functions_view.py:27](), [angrmanagement/ui/views/functions_view.py:52-54]()

### Performance Considerations

The function table uses caching to improve performance:

- Data is cached by row, column, and role
- Cache is cleared when function data changes or when filtering is applied
- An issue with cache updates is documented in the code

Sources: [angrmanagement/ui/widgets/qfunction_table.py:98-99](), [angrmanagement/ui/views/functions_view.py:43-47]()

## Extending the Functions View

The Functions View can be extended by plugins in several ways:

1. Adding new columns to the function table
2. Providing custom coloring for functions
3. Adding additional actions to the context menu

The plugin system queries registered plugins for function columns and other customizations.

Sources: [angrmanagement/ui/widgets/qfunction_table.py:107-120](), [angrmanagement/ui/widgets/qfunction_table.py:204-217]()

## Summary

The Functions View is a central component of angr-management that allows analysts to efficiently browse, filter, and navigate the functions within a binary. It integrates closely with other views to provide a seamless analysis experience and can be extended through the plugin system to support custom workflows.

---

# Page: Symbolic Execution View

# Symbolic Execution View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/ui/dialogs/new_state.py](angrmanagement/ui/dialogs/new_state.py)
- [angrmanagement/ui/menus/disasm_insn_context_menu.py](angrmanagement/ui/menus/disasm_insn_context_menu.py)
- [angrmanagement/ui/views/states_view.py](angrmanagement/ui/views/states_view.py)
- [angrmanagement/ui/views/symexec_view.py](angrmanagement/ui/views/symexec_view.py)
- [angrmanagement/ui/widgets/qsimulation_managers.py](angrmanagement/ui/widgets/qsimulation_managers.py)
- [angrmanagement/ui/widgets/qstate_combobox.py](angrmanagement/ui/widgets/qstate_combobox.py)
- [angrmanagement/ui/widgets/qstate_table.py](angrmanagement/ui/widgets/qstate_table.py)

</details>



The Symbolic Execution View is the primary interface for performing symbolic execution analysis in angr-management. It provides tools for creating, managing, and exploring symbolic states, as well as visualizing execution paths and inspecting the internal state of the program during analysis.

For information about the underlying symbolic execution engine, see [Symbolic Execution](#4.4).

## Overview

The Symbolic Execution View integrates several components that work together to provide a comprehensive interface for symbolic analysis:

```mermaid
flowchart TD
    subgraph "Symbolic Execution View"
        PathTree["QPathTree<br>(Execution Path Visualization)"]
        SimManagers["QSimulationManagers<br>(SimulationManager Controls)"]
        StateInspector["StateInspector<br>(State Content Viewer)"]
        
        CurrentSimgr["current_simgr<br>(ObjectContainer)"] --> PathTree
        CurrentSimgr --> SimManagers
        CurrentState["current_state<br>(ObjectContainer)"] --> PathTree
        CurrentState --> SimManagers
        CurrentState --> StateInspector
    end
    
    DisasmView["Disassembly View"] <--> SymexecView["Symbolic Execution View"]
    StatesView["States View"] <--> SymexecView
    ConsoleView["Console View"] <--> SymexecView
    
    SimManagers --> Jobs["SimgrStepJob/<br>SimgrExploreJob"]
```

Sources: [angrmanagement/ui/views/symexec_view.py:19-154]()

## Components

The Symbolic Execution View consists of three main components:

1. **Path Tree** - Visualizes execution paths as they are explored
2. **Simulation Managers** - Manages simulation manager instances and provides controls for execution
3. **State Inspector** - Displays detailed information about the selected state

These components are linked through shared state containers (`current_simgr` and `current_state`) that propagate selections and state changes throughout the view.

### UI Layout

The Symbolic Execution View arranges its components as follows:

```mermaid
graph TD
    subgraph "Symbolic Execution View"
        direction LR
        PathTree["Path Tree<br>(Central Widget)"]
        
        subgraph "Right Sidebar"
            SimManagers["Simulation Managers"]
            StateInspector["State Inspector"]
        end
    end
```

Sources: [angrmanagement/ui/views/symexec_view.py:109-140]()

## Creating and Managing States

Symbolic execution requires creation of initial states that serve as the starting point for analysis.

### Creating New States

The New State dialog provides a comprehensive interface for creating symbolic states with various configurations:

```mermaid
flowchart TD
    NewState["New State Dialog"]
    
    NewState --> Name["Set Name"]
    NewState --> Address["Set Starting Address"]
    NewState --> Template["Select Template<br>(blank/call/entry/full-init)"]
    NewState --> Mode["Select Mode<br>(symbolic/static/fastpath/tracing)"]
    NewState --> Options["Configure SimOptions"]
    
    Template -->|"If entry"| Args["Configure Args"]
    Template -->|"If entry"| Env["Configure Environment"]
    Template -->|"If entry"| FS["Configure Filesystem"]
    Template -->|"If entry"| Sockets["Configure Sockets"]
    
    NewState --> |"Create"| SimState["angr.SimState with gui_data"]
    
    SimState -->|"Optional"| SimManager["New Simulation Manager"]
```

The New State dialog can be accessed through:
- Menu actions
- The context menu in the States View
- The instruction context menu in the Disassembly View

Sources: [angrmanagement/ui/dialogs/new_state.py:62-462](), [angrmanagement/ui/menus/disasm_insn_context_menu.py:46-46]()

### State Management

States can be viewed and managed in the States View, which displays a table of all available states:

| Column | Description |
|--------|-------------|
| Name | User-defined state name |
| Address | Current program counter (or "Symbolic") |
| Changed? | Whether the state has been modified |
| Base State | The state this was derived from |
| Mode | Execution mode (symbolic, static, etc.) |
| Options | Active SimOptions (additions and removals) |

The States View also provides actions for:
- Creating new states
- Duplicating existing states
- Deleting states
- Creating simulation managers from states

Sources: [angrmanagement/ui/widgets/qstate_table.py:65-192](), [angrmanagement/ui/views/states_view.py:17-54]()

## Working with Simulation Managers

Simulation managers organize and control the execution of multiple states through different execution paths.

### Simulation Manager Tab

The Simulation Manager tab in the Symbolic Execution View provides:

```mermaid
flowchart TD
    SimgrList["Simulation Manager Selector"]
    SimgrViewer["Stash Viewer<br>(active/deadended/etc.)"]
    
    SimgrList --> SimgrViewer
    SimgrViewer --> StatesList["States in Selected Stash"]
    
    ButtonsGroup{{"Control Buttons"}} --> StepButton["Step Actives"]
    ButtonsGroup --> StepUntilBranchButton["Step Until Branch"]
    ButtonsGroup --> ExploreButton["Explore"]
    
    ExploreButton --> FindAvoidLists["Use Find/Avoid Lists"]
```

Sources: [angrmanagement/ui/widgets/qsimulation_managers.py:31-248]()

### Execution Controls

The Simulation Manager component provides several execution control options:

- **Step Actives**: Execute a single step for all active states
- **Step Until Branch**: Execute until a branch is encountered
- **Explore**: Automatically explore paths according to find/avoid criteria
- **Keep at most one active path**: Option to limit exploration to one path at a time

Sources: [angrmanagement/ui/widgets/qsimulation_managers.py:246-286]()

### Find and Avoid Addresses

The Symbolic Execution View allows setting "find" and "avoid" addresses to guide exploration:

- **Find addresses**: Target addresses to reach during exploration
- **Avoid addresses**: Addresses to avoid during exploration

These can be set through:
- The Find/Avoid tabs in the Simulation Managers widget
- The context menu in the Disassembly View

Sources: [angrmanagement/ui/widgets/qsimulation_managers.py:219-240](), [angrmanagement/ui/menus/disasm_insn_context_menu.py:47-48]()

## State Inspection

The State Inspector component provides detailed information about a selected state:

- Memory contents
- Register values
- Symbolic variables
- Constraints
- File system and socket states

When a state is selected, it is also made available in the Console View through the `state` variable for further inspection and manipulation.

Sources: [angrmanagement/ui/views/symexec_view.py:62-72]()

## Integration with Other Views

The Symbolic Execution View integrates with other views in angr-management:

- **Disassembly View**: Navigate to the current address of a selected state
- **Console View**: Access selected state through the `state` variable
- **States View**: Manage all available states

This integration provides a comprehensive environment for performing symbolic execution analysis.

Sources: [angrmanagement/ui/views/symexec_view.py:90-153]()

## Typical Workflow

A typical symbolic execution workflow in angr-management involves:

1. Creating an initial state at a specific program address
2. Creating a simulation manager for the state
3. Setting find/avoid addresses to guide exploration
4. Running step-by-step or automatic exploration
5. Inspecting states to understand program behavior
6. Switching between the Symbolic Execution View and Disassembly View to correlate execution with code

This workflow enables powerful program analysis capabilities by combining symbolic execution with other analysis features in angr-management.

---

# Page: Strings View

# Strings View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/ui/dialogs/xref.py](angrmanagement/ui/dialogs/xref.py)
- [angrmanagement/ui/views/strings_view.py](angrmanagement/ui/views/strings_view.py)
- [angrmanagement/ui/widgets/qstring_table.py](angrmanagement/ui/widgets/qstring_table.py)
- [angrmanagement/ui/widgets/qxref_viewer.py](angrmanagement/ui/widgets/qxref_viewer.py)

</details>



The Strings View provides users with a comprehensive interface for discovering, viewing, and analyzing strings within binary files. This component allows users to identify potential hard-coded texts, messages, file paths, URLs, and other string literals that can provide valuable insights during reverse engineering.

## Purpose and Integration

The Strings View displays all identified strings in a binary, along with their memory locations and properties. Users can filter strings by content and limit the display to strings referenced by specific functions. It integrates closely with the [Disassembly View](#3.2) and cross-reference system to facilitate navigation to string references within the code.

```mermaid
graph TD
    subgraph "Strings View System"
        StringsView["StringsView <br> (Main component)"]
        StringTable["QStringTable <br> (UI Table Widget)"]
        StringModel["QStringModel <br> (Data Model)"]
        FunctionComboBox["QFunctionComboBox <br> (Function Filter)"]
        FilterBox["QLineEdit <br> (String Filter)"]
        RegexCheckbox["QCheckBox <br> (Regex Mode)"]
    end

    subgraph "External Components"
        CFG["Control Flow Graph <br> (String Source)"]
        XRefs["XRefs Manager <br> (References)"]
        DisasmView["Disassembly View <br> (Navigation Target)"]
    end

    StringsView --> StringTable
    StringsView --> FunctionComboBox
    StringsView --> FilterBox
    StringsView --> RegexCheckbox
    
    StringTable --> StringModel
    StringModel --> CFG
    StringTable --> XRefs
    StringsView --> DisasmView
```

Sources: [angrmanagement/ui/views/strings_view.py:22-123](), [angrmanagement/ui/widgets/qstring_table.py:166-284]()

## Key Components

The Strings View is built around several key components that work together:

1. **StringsView**: The main view class that manages the overall UI layout and coordinates component interactions
2. **QStringTable**: A specialized table widget displaying the strings and handling user interactions
3. **QStringModel**: The underlying data model that retrieves and organizes string data
4. **QFunctionComboBox**: A dropdown component for filtering strings by the functions that reference them
5. **XRef System**: A cross-reference system for viewing string references in the code

```mermaid
classDiagram
    class StringsView {
        +QStringTable string_table
        +QFunctionComboBox function_list
        +QLineEdit filter_string
        +QCheckBox regex_checkbox
        +reload()
        +select_function()
        +on_filter_change()
    }
    
    class QStringTable {
        +QStringModel _model
        +QSortFilterProxyModel _proxy
        +cfg
        +xrefs
        +function
        +filter_string
        +fast_resize()
    }
    
    class QStringModel {
        +HEADER[4]
        +cfg
        +xrefs
        +function
        +values
        +rowCount()
        +columnCount() 
        +data()
        +sort()
    }
    
    StringsView o-- QStringTable : contains
    QStringTable o-- QStringModel : contains
```

Sources: [angrmanagement/ui/views/strings_view.py:22-123](), [angrmanagement/ui/widgets/qstring_table.py:21-164](), [angrmanagement/ui/widgets/qstring_table.py:166-284]()

## User Interface and Functionality

### Interface Layout

The Strings View interface consists of:

1. A function selector dropdown at the top
2. A filter text field with regex option
3. A table displaying string information with columns for:
   - Address (memory location of the string)
   - Size (in bytes)
   - Length (character count)
   - String content (the actual string value)

The interface allows for sorting by any column and features context-sensitive actions.

### String Filtering

Users can filter the displayed strings in two primary ways:

1. **By Function**: Select a function from the dropdown to show only strings referenced by that function
2. **By Content**: Enter text in the filter box to show only strings containing that text
   - Regular expression filtering is available by checking the "Regex" checkbox

```
+-----------------------------------------------+
| Function: [All Functions v] Filter: [      ] [x] Regex |
+-----------------------------------------------+
| Address | Size | Length | String             |
+-----------------------------------------------+
| 0x4010  | 12   | 11     | "Hello World"     |
| 0x4028  | 8    | 7      | "Success"         |
| 0x4036  | 15   | 14     | "Error: %s"       |
+-----------------------------------------------+
```

Sources: [angrmanagement/ui/views/strings_view.py:95-122](), [angrmanagement/ui/widgets/qstring_table.py:166-246]()

### Cross-References (XRefs)

The Strings View integrates with the cross-reference system to show where strings are referenced in the code. Users can:

1. Select a string in the table
2. Press the 'X' key to open the XRef dialog
3. View all code locations that reference the selected string
4. Double-click a reference to navigate to that location

This provides context for how strings are used within the binary.

Sources: [angrmanagement/ui/widgets/qstring_table.py:261-283](), [angrmanagement/ui/dialogs/xref.py:18-96]()

## Technical Implementation

### String Discovery and Storage

Strings are identified during Control Flow Graph (CFG) analysis, where the binary is scanned for continuous sequences of printable characters. These are stored in the CFG's `memory_data` dictionary with types:

- `MemoryDataSort.String` for ASCII strings
- `MemoryDataSort.UnicodeString` for Unicode strings

The `QStringModel` retrieves this data and provides it to the table for display.

Sources: [angrmanagement/ui/widgets/qstring_table.py:71-86](), [angrmanagement/ui/widgets/qstring_table.py:88-93]()

### String Table Data Model

The QStringModel class implements a four-column data model:

| Column | Description | Source Code Reference |
|--------|-------------|------------------------|
| Address | Memory location of the string | `.ADDRESS_COL` |
| Size | String size in bytes | `.SIZE_COL` |
| Length | Character count | `.LENGTH_COL` |
| String | Actual string content | `.STRING_COL` |

The model supports sorting by any column and interfaces with the filter proxy model to enable searching.

Sources: [angrmanagement/ui/widgets/qstring_table.py:21-102](), [angrmanagement/ui/widgets/qstring_table.py:139-163]()

### Function-Specific String Display

When a function is selected, the Strings View filters to show only strings referenced by that function. This is accomplished by:

1. Getting the function's blocks (instructions)
2. Checking the XRefs (cross-references) to identify which strings are referenced from those blocks
3. Displaying only strings with references from the selected function

This helps users focus on strings relevant to a specific function.

Sources: [angrmanagement/ui/widgets/qstring_table.py:71-86](), [angrmanagement/ui/views/strings_view.py:51-62]()

### Navigation Integration

Double-clicking a string in the table navigates to that string's location in the Disassembly View. This is handled by:

1. Capturing the double-click event in `_on_string_selected()`
2. Finding the appropriate Disassembly View
3. Calling `jump_to()` with the string's address
4. Selecting the label at that address
5. Bringing the Disassembly View to the front

This provides seamless navigation between string discovery and code analysis.

Sources: [angrmanagement/ui/views/strings_view.py:64-79](), [angrmanagement/ui/widgets/qstring_table.py:193-194]()

## Usage Examples

### Finding Hardcoded URLs or File Paths

1. Open the Strings View
2. Enter a filter like `http://` or `.dll` in the Filter box
3. Double-click results to see where they're used in the code

### Analyzing Function-Specific Strings

1. Select a function from the dropdown (e.g., `main`)
2. Review all strings referenced by that function
3. Use the 'X' key to view cross-references for specific strings

### Using Regular Expressions

1. Check the "Regex" checkbox
2. Enter a pattern like `error|fail` to find error messages
3. Sort by address to understand string storage patterns

## Integration with Other Views

The Strings View works closely with:

1. **Disassembly View**: Jump to string locations and view them in context
2. **Functions View**: Filter strings by specific functions
3. **XRef System**: View and navigate to string references throughout the code

This integration creates a comprehensive environment for string analysis during binary reverse engineering.

---

# Page: Menus and Toolbars

# Menus and Toolbars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/config/__init__.py](angrmanagement/config/__init__.py)
- [angrmanagement/config/config_entry.py](angrmanagement/config/config_entry.py)
- [angrmanagement/consts/__init__.py](angrmanagement/consts/__init__.py)
- [angrmanagement/logic/disassembly/jump_history.py](angrmanagement/logic/disassembly/jump_history.py)
- [angrmanagement/plugins/binharness/run_target_dialog.py](angrmanagement/plugins/binharness/run_target_dialog.py)
- [angrmanagement/ui/css/__init__.py](angrmanagement/ui/css/__init__.py)
- [angrmanagement/ui/dialogs/about.py](angrmanagement/ui/dialogs/about.py)
- [angrmanagement/ui/dialogs/welcome.py](angrmanagement/ui/dialogs/welcome.py)
- [angrmanagement/ui/menus/analyze_menu.py](angrmanagement/ui/menus/analyze_menu.py)
- [angrmanagement/ui/menus/file_menu.py](angrmanagement/ui/menus/file_menu.py)
- [angrmanagement/ui/menus/help_menu.py](angrmanagement/ui/menus/help_menu.py)
- [angrmanagement/ui/menus/log_menu.py](angrmanagement/ui/menus/log_menu.py)
- [angrmanagement/ui/menus/menu.py](angrmanagement/ui/menus/menu.py)
- [angrmanagement/ui/toolbars/file_toolbar.py](angrmanagement/ui/toolbars/file_toolbar.py)
- [angrmanagement/ui/toolbars/function_table_toolbar.py](angrmanagement/ui/toolbars/function_table_toolbar.py)
- [angrmanagement/ui/widgets/qlog_widget.py](angrmanagement/ui/widgets/qlog_widget.py)

</details>



This document describes the menu and toolbar system in angr-management, detailing the architecture, standard menus, and toolbar implementations. This system provides the user interface for accessing the various functions and features of the application through traditional dropdown menus and clickable toolbar buttons.

For information about theming and styling of these UI elements, see [Styling and Theming](#3.9).

## Menu System Architecture

The menu system in angr-management uses a flexible architecture that allows for dynamic creation and modification of menus. Menus can be created independently or as part of the main application window.

```mermaid
classDiagram
    class Menu {
        +String caption
        +List entries
        +QMenu _qmenu
        +__init__(caption, children, parent)
        +add(action, index)
        +remove(action)
        +qmenu(extra_entries, cached)
        +translate_element(menu, entry, index)
    }
    
    class MenuEntry {
        +String caption
        +Function action
        +QKeySequence shortcut
        +bool checkable
        +bool enabled
        +QIcon icon
        +QAction _qaction
        +enable()
        +disable()
    }
    
    class MenuSeparator {
        +__init__()
    }
    
    Menu *-- MenuEntry : contains
    Menu *-- MenuSeparator : contains
    Menu *-- Menu : can contain
    
    class FileMenu {
        +List _save_entries
        +Menu recent_menu
        +add_recent(path)
    }
    
    class AnalyzeMenu {
    }
    
    class HelpMenu {
    }
    
    class LogMenu {
    }
    
    Menu <|-- FileMenu : extends
    Menu <|-- AnalyzeMenu : extends
    Menu <|-- HelpMenu : extends
    Menu <|-- LogMenu : extends
```

The menu system is built around three main classes:

1. `Menu`: The base class for all menus, manages a collection of menu entries
2. `MenuEntry`: Represents a single actionable item in a menu
3. `MenuSeparator`: Represents a visual separator between menu entries

### Base Classes

#### Menu

The `Menu` class serves as the foundation for all menus in the application. It manages a collection of entries (which can be `MenuEntry` objects, `MenuSeparator` objects, or other `Menu` objects for submenus).

Key methods:
- `__init__(caption, children, parent)`: Creates a new menu with the given caption, optional children, and optional parent
- `add(action, index)`: Adds a new entry to the menu at the specified index
- `remove(action)`: Removes an entry from the menu
- `qmenu(extra_entries, cached)`: Creates and returns a Qt QMenu object representing this menu

#### MenuEntry

The `MenuEntry` class represents a single actionable item in a menu.

Key attributes and methods:
- `caption`: The displayed text
- `action`: The function to call when the entry is selected
- `shortcut`: Optional keyboard shortcut
- `checkable`: Whether the entry can be checked
- `icon`: Optional icon to display
- `enable()/disable()`: Methods to enable or disable the entry

#### MenuSeparator

The `MenuSeparator` class represents a visual separator between menu entries. It has no methods or attributes beyond its constructor.

Sources: [angrmanagement/ui/menus/menu.py:12-176]()

## Standard Menus

The application includes several standard menus that provide access to common functionality.

```mermaid
graph TD
    MainWindow["MainWindow"] --> MenuBar["Menu Bar"]
    
    MenuBar --> FileMenu["FileMenu"]
    MenuBar --> AnalyzeMenu["AnalyzeMenu"]
    MenuBar --> HelpMenu["HelpMenu"]
    
    FileMenu --> FM1["Load Binary"]
    FileMenu --> FM2["Save Database"]
    FileMenu --> FM3["Load Trace"]
    FileMenu --> FM4["Recent Files"]
    FileMenu --> FM5["Preferences"]
    FileMenu --> FM6["Exit"]
    
    AnalyzeMenu --> AM1["Run Analysis"]
    AnalyzeMenu --> AM2["Decompile"]
    AnalyzeMenu --> AM3["View in Proximity Browser"]
    AnalyzeMenu --> AM4["Interact"]
    
    HelpMenu --> HM1["Documentation"]
    HelpMenu --> HM2["About"]
    
    QLogWidget --> LogMenu["Context Menu"]
    LogMenu --> LM1["Copy Selected Content"]
    LogMenu --> LM2["Copy All Content"]
    LogMenu --> LM3["Clear Log"]
```

### File Menu

The `FileMenu` provides options for opening, saving, and managing files and projects.

Key features:
- Loading binaries and traces
- Saving and loading angr databases
- Managing recent files
- Accessing preferences
- Exiting the application

```python
# Example of File Menu entries
[
    "Load a new binary...",
    "Load a trace file...",
    "Load recent" (submenu),
    "Load angr database...",
    "Save angr database...",
    "Save angr database as...",
    "Save patched binary as...",
    "Preferences...",
    "Exit"
]
```

The File Menu also includes special handling for recent files, with the `add_recent` method adding files to a "Load recent" submenu.

Sources: [angrmanagement/ui/menus/file_menu.py:35-121]()

### Analyze Menu

The `AnalyzeMenu` provides options for analyzing the loaded binary.

Key features:
- Running analysis
- Decompiling the current function
- Viewing functions in the proximity browser
- Interacting with the current function

Sources: [angrmanagement/ui/menus/analyze_menu.py:16-42]()

### Help Menu

The `HelpMenu` provides access to documentation and information about the application.

Key features:
- Accessing documentation
- Viewing the about dialog

Sources: [angrmanagement/ui/menus/help_menu.py:15-34]()

### Context Menus

The application also uses context menus in various views to provide context-specific actions. An example is the `LogMenu`, which provides options for copying and clearing log entries.

Sources: [angrmanagement/ui/menus/log_menu.py:13-31]()

## Creating Menu Entries

Menu entries are typically created with a caption, action function, and optional parameters:

```python
MenuEntry(
    "Save angr database...",        # Caption
    main_window.save_database,      # Action function
    shortcut=QKeySequence("Ctrl+S"), # Keyboard shortcut
    icon=icon("file-save"),         # Icon
)
```

Each entry can have:
- Caption text
- Action function (called when the entry is selected)
- Keyboard shortcut
- Icon
- Checkable state (for toggle options)
- Role (for platform-specific menu behaviors)

Sources: [angrmanagement/ui/menus/menu.py:12-64](), [angrmanagement/ui/menus/file_menu.py:44-109]()

## Toolbar System

Toolbars provide quick access to common actions through clickable buttons.

```mermaid
classDiagram
    class Toolbar {
        +QWidget window
        +String name
        +List actions
        +Dict _cached_actions
        +__init__(window, name)
        +qtoolbar()
    }
    
    class ToolbarAction {
        +QIcon icon
        +String name
        +String tooltip
        +Function triggered
        +bool checkable
        +bool checked
        +__init__(icon, name, tooltip, triggered)
    }
    
    Toolbar *-- ToolbarAction : contains
    
    class FileToolbar {
        +__init__(main_window)
    }
    
    class FunctionTableToolbar {
        +__init__(function_table)
        +toggle_show_alignment_functions()
    }
    
    Toolbar <|-- FileToolbar : extends
    Toolbar <|-- FunctionTableToolbar : extends
```

### Toolbar Base Classes

#### Toolbar

The `Toolbar` class is the base class for all toolbars. It manages a collection of toolbar actions and provides methods to convert these into Qt toolbar widgets.

#### ToolbarAction

The `ToolbarAction` class represents a single button or action in a toolbar. It includes:
- Icon
- Name
- Tooltip
- Triggered function (called when the action is activated)
- Checkable state (for toggle actions)

Sources: [angrmanagement/ui/toolbars/toolbar.py]() (inferred from usage in other files)

### Standard Toolbars

#### File Toolbar

The `FileToolbar` provides quick access to file operations:
- Opening files
- Opening Docker targets (if archr is available)
- Saving the database

Sources: [angrmanagement/ui/toolbars/file_toolbar.py:22-49]()

#### Function Table Toolbar

The `FunctionTableToolbar` provides options for the function table view:
- Toggling display of alignment functions

Sources: [angrmanagement/ui/toolbars/function_table_toolbar.py:12-34]()

## Integration with Main Window

The menu and toolbar systems integrate with the main window to provide a unified user interface. When the main window is created, it initializes the standard menus and toolbars.

```mermaid
sequenceDiagram
    participant MainWindow
    participant FileMenu
    participant AnalyzeMenu
    participant HelpMenu
    participant FileToolbar
    
    MainWindow->>FileMenu: create(main_window)
    MainWindow->>AnalyzeMenu: create(main_window)
    MainWindow->>HelpMenu: create(main_window)
    MainWindow->>FileToolbar: create(main_window)
    
    MainWindow->>MainWindow: setMenuBar(menuBar)
    MainWindow->>MainWindow: addToolBar(fileToolbar.qtoolbar())
    
    Note over MainWindow,FileToolbar: Menus and toolbars are now part of the UI
    
    User->>FileMenu: clicks "Open File"
    FileMenu->>MainWindow: open_file_button()
    MainWindow->>MainWindow: show file dialog
```

The main window passes itself as the parent to each menu and toolbar, allowing them to call its methods when their actions are triggered.

## Managing Menu State

Menus can update their state based on the application's current state. For example, the `FileMenu` disables save options when no project is loaded:

```python
def _edit_save(self, **_) -> None:
    enable: bool = not self._project.am_none
    for i in self._save_entries:
        (i.enable if enable else i.disable)()
```

Sources: [angrmanagement/ui/menus/file_menu.py:111-114]()

## Jump Navigation via Menus and Toolbars

The navigation system in angr-management, particularly for jumping between addresses in the disassembly and code views, is managed through the `JumpHistory` class which integrates with menu and toolbar actions.

Key features:
- Back and forward navigation through previously visited addresses
- Recording of address history
- Methods to step through the history

This allows the application to implement familiar browser-like navigation through the binary.

Sources: [angrmanagement/logic/disassembly/jump_history.py:4-71]()

## Theme and Style Integration

The menus and toolbars follow the application's theme and styling system. When the theme is changed:

1. The application palette is updated
2. Icon colors are adjusted to match the theme
3. The CSS is rebuilt and applied to all UI elements

This ensures a consistent look and feel across the application.

Sources: [angrmanagement/ui/css/__init__.py:60-106]()

## Configuration and Settings

Menu and toolbar preferences can be saved in the application's configuration system. The `Conf` object provides access to these settings, which are stored in a TOML file.

Sources: [angrmanagement/config/__init__.py:1-39](), [angrmanagement/config/config_entry.py:1-78]()

## Plugin System Integration

The menu and toolbar systems are designed to be extensible through plugins. Plugins can:
- Add new menu entries to existing menus
- Create new menus and toolbars
- Modify the behavior of existing menu entries and toolbar actions

This allows for customization and extension of the application's functionality.

---

# Page: Styling and Theming

# Styling and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/config/__init__.py](angrmanagement/config/__init__.py)
- [angrmanagement/config/color_schemes.py](angrmanagement/config/color_schemes.py)
- [angrmanagement/config/config_entry.py](angrmanagement/config/config_entry.py)
- [angrmanagement/config/config_manager.py](angrmanagement/config/config_manager.py)
- [angrmanagement/consts/__init__.py](angrmanagement/consts/__init__.py)
- [angrmanagement/plugins/binharness/run_target_dialog.py](angrmanagement/plugins/binharness/run_target_dialog.py)
- [angrmanagement/ui/css/__init__.py](angrmanagement/ui/css/__init__.py)
- [angrmanagement/ui/dialogs/about.py](angrmanagement/ui/dialogs/about.py)
- [angrmanagement/ui/dialogs/preferences.py](angrmanagement/ui/dialogs/preferences.py)
- [angrmanagement/ui/dialogs/welcome.py](angrmanagement/ui/dialogs/welcome.py)
- [angrmanagement/ui/toolbars/file_toolbar.py](angrmanagement/ui/toolbars/file_toolbar.py)
- [angrmanagement/ui/toolbars/function_table_toolbar.py](angrmanagement/ui/toolbars/function_table_toolbar.py)
- [angrmanagement/ui/widgets/qccode_highlighter.py](angrmanagement/ui/widgets/qccode_highlighter.py)
- [angrmanagement/ui/widgets/qfont_option.py](angrmanagement/ui/widgets/qfont_option.py)
- [angrmanagement/ui/widgets/qlog_widget.py](angrmanagement/ui/widgets/qlog_widget.py)
- [angrmanagement/ui/widgets/qminimap.py](angrmanagement/ui/widgets/qminimap.py)

</details>



This document explains the styling and theming system in angr-management, which controls the visual appearance of the application including colors, fonts, and CSS styling. This system allows users to customize the UI for better usability during extended analysis sessions and accommodates various preferences for visual elements.

## Theme System Architecture

The theme system in angr-management consists of several interconnected components that work together to provide a consistent and customizable user interface:

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigManager["ConfigurationManager"]
        ConfigEntries["Configuration Entries"]
        ColorSchemes["Color Schemes Definitions"]
    end
    
    subgraph "CSS System"
        CSSClass["CSS Class"]
        ThemeCSS["Theme CSS Files"]
        RefreshTheme["refresh_theme() Function"]
    end
    
    subgraph "UI Components"
        PreferencesDialog["Preferences Dialog"]
        ThemeAndColorsPage["Theme & Colors Page"]
        StylePage["Style Page"]
        FontOptions["Font Option Widgets"]
    end
    
    subgraph "Application"
        Palette["Application Palette"]
        Stylesheet["Application Stylesheet"]
        SyntaxHighlighting["Syntax Highlighting"]
    end
    
    ConfigManager --> ConfigEntries
    ConfigManager --> ColorSchemes
    ColorSchemes --> RefreshTheme
    ConfigEntries --> RefreshTheme
    CSSClass --> ThemeCSS
    RefreshTheme --> Palette
    RefreshTheme --> Stylesheet
    RefreshTheme --> SyntaxHighlighting
    PreferencesDialog --> ThemeAndColorsPage
    PreferencesDialog --> StylePage
    ThemeAndColorsPage --> ConfigManager
    StylePage --> ConfigManager
    StylePage --> FontOptions
    FontOptions --> ConfigManager
```

Sources: [angrmanagement/config/config_manager.py](), [angrmanagement/config/color_schemes.py](), [angrmanagement/ui/css/__init__.py](), [angrmanagement/ui/dialogs/preferences.py]()

## Configuration System

### Configuration Manager

The `ConfigurationManager` class is responsible for managing all theme-related settings:

- Loading and saving configuration values to/from TOML files
- Managing font caching for performance
- Handling theme color loading and application
- Providing access to all styling-related settings via property access

```mermaid
classDiagram
    class ConfigurationManager {
        -_entries: dict
        -_disasm_font, _code_font, _symexec_font
        +load_initial_entries()
        +init_font_config()
        +save(file)
        +parse(file)
        +reinterpet()
        +load_default_theme_entries()
        +remove_default_theme_entries()
    }
    
    class ConfigurationEntry {
        +name: str
        +type_: type
        +value
        +default_value
        +changed: Signal
    }
    
    ConfigurationManager "1" *-- "many" ConfigurationEntry : contains
```

Sources: [angrmanagement/config/config_manager.py:322-748](), [angrmanagement/config/config_entry.py:38-77]()

### Theme-Related Configuration Entries

The system defines numerous configuration entries for styling, including:

1. **Theme Settings**:
   - `theme_name`: The current theme name
   - `base_theme_name`: The underlying base theme name

2. **Font Settings**:
   - `ui_default_font`: Default application font
   - `tabular_view_font`: Font for tabular data views
   - `disasm_font`: Font for disassembly view
   - `symexec_font`: Font for symbolic execution view
   - `code_font`: Font for decompiled code view

3. **Color Settings**:
   Multiple color entries are defined for UI elements, organized by component:
   - `disasm_view_*`: Colors for disassembly view elements
   - `hex_view_*`: Colors for hex view elements
   - `function_table_*`: Colors for function table
   - `palette_*`: Colors for Qt palette elements
   - `pseudocode_*`: Colors for decompiled code

Sources: [angrmanagement/config/config_manager.py:170-318]()

## Color Schemes

The color scheme system provides predefined sets of colors through the `COLOR_SCHEMES` dictionary. Each scheme defines colors for all UI elements that can be customized.

```mermaid
classDiagram
    class COLOR_SCHEMES {
        +dict Light
        +dict Dark
        +dict Dracula
        +dict "Catppuccin Mocha"
    }
    
    class ThemeEntry {
        +QColor disasm_view_background_color
        +QColor disasm_view_node_mnemonic_color
        +QColor hex_view_data_color
        +QColor function_table_color
        +QColor palette_window
        +QColor pseudocode_comment_color
        +QColor pseudocode_keyword_color
        +QColor pseudocode_types_color
        +QColor pseudocode_function_color
        +QColor proximity_node_background_color
        +...more colors
    }
    
    COLOR_SCHEMES "1" *-- "4" ThemeEntry : contains
```

Built-in themes include:
- **Light**: Default light theme (serves as the base theme)
- **Dark**: Dark theme with high contrast 
- **Dracula**: Dark theme based on the popular Dracula color scheme
- **Catppuccin Mocha**: Soothing pastel dark theme

When a non-base theme is applied, its colors are merged with the base Light theme. This allows themes to specify only the colors they want to override.

Sources: [angrmanagement/config/color_schemes.py:7-428]()

## CSS System

The CSS system handles loading and applying CSS styles to the application.

### CSS Loading and Application

The `CSS` class manages CSS loading and application:

1. Loads base CSS from `resources/themes/base.css`
2. Loads theme-specific CSS from `resources/themes/<theme_name>/theme.css` if it exists
3. Combines and processes these stylesheets
4. Makes the stylesheet available through the `global_css` property

### Theme Refresh Process

The `refresh_theme()` function applies theme changes throughout the application:

```mermaid
flowchart TD
    A["refresh_theme() called"] --> B["Determine application style"]
    B --> C["Create QPalette with theme colors"]
    C --> D["Update icon colors"]
    D --> E["Set application palette"]
    E --> F["Rebuild CSS"]
    F --> G["Apply stylesheet to application"]
    G --> H["Reset syntax highlighting formats"]
    H --> I["Update code editor palettes"]
```

Sources: [angrmanagement/ui/css/__init__.py:26-57](), [angrmanagement/ui/css/__init__.py:60-106]()

## Preferences Dialog

The Preferences dialog provides a user interface for customizing the application appearance.

### Theme and Colors Page

The `ThemeAndColors` class implements a preferences page that allows users to:

1. Select from predefined themes in a dropdown
2. View the current base theme
3. Modify individual color settings for UI components
4. Preview color changes

### Style Page

The `Style` class implements a preferences page for other style-related settings:

1. Log timestamp format configuration
2. Font selection for different application components:
   - Application font
   - Tabular view font
   - Disassembly font
   - Symbolic execution font
   - Code font

```mermaid
classDiagram
    class Preferences {
        +_pages: list
        +_init_widgets()
        +_on_ok_clicked()
    }
    
    class Page {
        +NAME: str
        +save_config()
    }
    
    class ThemeAndColors {
        +NAME = "Theme and Colors"
        +_schemes_combo: QComboBox
        +_base_scheme: QLabel
        +_colors_to_save: dict
        +_load_color_scheme(name)
        +_on_scheme_selected(text)
        +save_config()
    }
    
    class Style {
        +NAME = "Style"
        +log_format_entry: QComboBox
        +_fonts_widgets: list
        +save_config()
    }
    
    Preferences "1" *-- "many" Page : contains
    Page <|-- ThemeAndColors : extends
    Page <|-- Style : extends
```

Sources: [angrmanagement/ui/dialogs/preferences.py:125-203](), [angrmanagement/ui/dialogs/preferences.py:205-263](), [angrmanagement/ui/dialogs/preferences.py:265-332]()

## Syntax Highlighting

The syntax highlighting system provides colored syntax highlighting for decompiled code based on the current theme.

### Highlighter Implementation

The `QCCodeHighlighter` class:

1. Defines text formats for different code elements (keywords, functions, variables, etc.)
2. Uses the theme colors to create these formats
3. Applies the formats to text based on syntax analysis and pattern matching
4. Updates when the theme changes via `reset_formats()`

```mermaid
classDiagram
    class QCCodeHighlighter {
        +HIGHLIGHTING_RULES: list
        +doc: QCodeDocument
        +highlight_block(text, block)
    }
    
    class FORMATS {
        +background: QTextCharFormat
        +normal: QTextCharFormat
        +keyword: QTextCharFormat
        +quotation: QTextCharFormat
        +function: QTextCharFormat
        +library_function: QTextCharFormat
        +comment: QTextCharFormat
        +variable: QTextCharFormat
        +type: QTextCharFormat
        +label: QTextCharFormat
        +global_variable: QTextCharFormat
    }
    
    QCCodeHighlighter --> FORMATS : uses
    
    class reset_formats {
        <<function>>
    }
    
    reset_formats --> FORMATS : updates
```

The formats are refreshed when the theme changes, ensuring consistent styling across the application.

Sources: [angrmanagement/ui/widgets/qccode_highlighter.py:28-87](), [angrmanagement/ui/widgets/qccode_highlighter.py:129-277]()

## Theme Change Workflow

When a user changes theme settings, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant ThemeAndColorsPage
    participant ConfigManager as Conf
    participant RefreshTheme
    participant Application

    User->>ThemeAndColorsPage: Select theme
    User->>ThemeAndColorsPage: Modify colors
    User->>ThemeAndColorsPage: Click Save
    ThemeAndColorsPage->>Conf: Update theme_name
    ThemeAndColorsPage->>Conf: Update base_theme_name
    ThemeAndColorsPage->>Conf: Update color values
    ThemeAndColorsPage->>Conf: save_config()
    ThemeAndColorsPage->>RefreshTheme: refresh_theme()
    RefreshTheme->>Application: Set application style
    RefreshTheme->>Application: Set application palette
    RefreshTheme->>Application: Update icon colors
    RefreshTheme->>Application: Apply stylesheet
    RefreshTheme->>Application: Reset code formats
    RefreshTheme->>Application: Update code editor palettes
    Application->>User: Display updated UI
```

Sources: [angrmanagement/ui/dialogs/preferences.py:327-332](), [angrmanagement/ui/css/__init__.py:60-106]()

## Font Configuration

Fonts are configured using the `QFontOption` widget, which:

1. Displays the current font family and size
2. Allows users to select a new font via the system font dialog
3. Updates the configuration when changes are made

The system caches font metrics for performance when rendering text.

Sources: [angrmanagement/ui/widgets/qfont_option.py:13-50](), [angrmanagement/config/config_manager.py:374-495]()

## Creating Custom Themes

Users can create custom themes through the UI by:

1. Selecting a base theme as a starting point
2. Modifying individual colors for UI elements
3. Saving the configuration with a theme name of "Custom"

This approach allows for personalized themes without requiring code modifications.

Sources: [angrmanagement/ui/dialogs/preferences.py:122-204]()

---

# Page: Analysis Capabilities

# Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/analysis_options.py](angrmanagement/data/analysis_options.py)
- [angrmanagement/data/jobs/__init__.py](angrmanagement/data/jobs/__init__.py)
- [angrmanagement/data/jobs/cfg_generation.py](angrmanagement/data/jobs/cfg_generation.py)
- [angrmanagement/data/jobs/code_tagging.py](angrmanagement/data/jobs/code_tagging.py)
- [angrmanagement/data/jobs/ddg_generation.py](angrmanagement/data/jobs/ddg_generation.py)
- [angrmanagement/data/jobs/deobfuscation.py](angrmanagement/data/jobs/deobfuscation.py)
- [angrmanagement/data/jobs/flirt_signature_recognition.py](angrmanagement/data/jobs/flirt_signature_recognition.py)
- [angrmanagement/data/jobs/job.py](angrmanagement/data/jobs/job.py)
- [angrmanagement/data/jobs/loading.py](angrmanagement/data/jobs/loading.py)
- [angrmanagement/data/jobs/prototype_finding.py](angrmanagement/data/jobs/prototype_finding.py)
- [angrmanagement/data/jobs/simgr_explore.py](angrmanagement/data/jobs/simgr_explore.py)
- [angrmanagement/data/jobs/simgr_step.py](angrmanagement/data/jobs/simgr_step.py)
- [angrmanagement/data/jobs/variable_recovery.py](angrmanagement/data/jobs/variable_recovery.py)
- [angrmanagement/data/jobs/vfg_generation.py](angrmanagement/data/jobs/vfg_generation.py)
- [angrmanagement/ui/dialogs/analysis_options.py](angrmanagement/ui/dialogs/analysis_options.py)
- [angrmanagement/ui/dialogs/load_binary.py](angrmanagement/ui/dialogs/load_binary.py)
- [angrmanagement/ui/toolbars/nav_toolbar.py](angrmanagement/ui/toolbars/nav_toolbar.py)

</details>



This document provides an overview of the binary analysis capabilities available in angr-management. It covers the various types of analyses that can be performed, how they are configured, and the workflow for executing them. For information about the user interface components used to visualize analysis results, see [User Interface](#3).

## Overview of Analysis Features

angr-management provides a comprehensive suite of binary analysis capabilities powered by the angr framework. These analyses help users understand program behavior, recover semantic information, and perform various security assessments. Analysis tasks run as background jobs to maintain UI responsiveness, with results integrated into the interactive display.

```mermaid
flowchart TD
    subgraph "Analysis Capabilities"
        BinaryLoading["Binary Loading"]
        CFG["Control Flow Analysis"]
        VarRec["Variable Recovery"]
        FuncSig["Function Signature Matching"]
        CodeTag["Code Tagging"]
        Decomp["Decompilation"]
        SymExec["Symbolic Execution"]
        Deobfuscation["API Deobfuscation"]
    end

    BinaryLoading --> |"Provides base"| CFG
    CFG --> |"Identifies functions"| VarRec
    CFG --> |"Identifies functions"| FuncSig
    CFG --> |"Identifies functions"| CodeTag
    CFG --> |"Provides control flow"| Decomp
    VarRec --> |"Enhances"| Decomp
    FuncSig --> |"Names functions"| Decomp
    Decomp --> |"Provides lifted code"| SymExec
    Decomp --> |"Provides pseudocode"| Deobfuscation
```

Sources: [angrmanagement/data/jobs/__init__.py:1-31]()

## Binary Loading Process

Before any analysis can be performed, a binary must be loaded. The loading process allows users to configure architecture, operating system, loading options, and dependencies through an interactive dialog.

```mermaid
sequenceDiagram
    participant User
    participant LoadBinary as "LoadBinary Dialog"
    participant LoadBinaryJob as "LoadBinaryJob"
    participant angr as "angr.Project"
    participant Instance as "Instance (Data Model)"
    
    User->>LoadBinary: Select file
    LoadBinary->>LoadBinaryJob: Create job with options
    LoadBinaryJob->>LoadBinary: Show configuration dialog
    User->>LoadBinary: Configure architecture, OS, etc.
    LoadBinary-->>LoadBinaryJob: Return configuration
    LoadBinaryJob->>angr: Create Project with options
    angr-->>LoadBinaryJob: Return Project instance
    LoadBinaryJob->>Instance: Update with new Project
    Instance-->>User: Update UI with loaded binary
```

The loading dialog allows configuration of:
- Binary architecture
- Operating system
- Base and entry addresses
- Debug information loading
- Library dependencies

Sources: [angrmanagement/ui/dialogs/load_binary.py:64-552](), [angrmanagement/data/jobs/loading.py:62-132]()

## Analysis System Architecture

Analyses in angr-management run as background jobs managed by the Job system. This allows the UI to remain responsive while computationally intensive analyses execute.

```mermaid
classDiagram
    class Job {
        +name: str
        +progress_percentage: float
        +state: JobState
        +run(ctx: JobContext)
        +finish()
    }
    
    class InstanceJob {
        +instance: Instance
    }
    
    class CFGGenerationJob {
        +cfg_args: dict
        +run(ctx: JobContext)
    }
    
    class VariableRecoveryJob {
        +variable_recovery_args: dict
        +run(ctx: JobContext)
    }
    
    class CodeTaggingJob {
        +run(ctx: JobContext)
    }
    
    class FlirtSignatureRecognitionJob {
        +run(ctx: JobContext)
    }
    
    Job <|-- InstanceJob
    InstanceJob <|-- CFGGenerationJob
    InstanceJob <|-- VariableRecoveryJob
    InstanceJob <|-- CodeTaggingJob
    InstanceJob <|-- FlirtSignatureRecognitionJob
```

The `JobContext` passed to each job's `run` method provides progress reporting and cancellation capabilities. Jobs update their progress and can be monitored from the UI while they run.

Sources: [angrmanagement/data/jobs/job.py:51-115](), [angrmanagement/data/jobs/cfg_generation.py:19-95](), [angrmanagement/data/jobs/variable_recovery.py:14-98](), [angrmanagement/data/jobs/code_tagging.py:12-32](), [angrmanagement/data/jobs/flirt_signature_recognition.py:17-32]()

## Analysis Configuration

angr-management provides a unified configuration system for analyses through the Analysis Options dialog. This dialog allows users to select which analyses to run and configure their parameters.

```mermaid
flowchart TD
    Start["Start Analysis"] --> AnalysisOptionsDialog["Analysis Options Dialog"]
    AnalysisOptionsDialog --> |"Configure"| CFGOptions["CFG Options"]
    AnalysisOptionsDialog --> |"Configure"| VarRecOptions["Variable Recovery Options"]
    AnalysisOptionsDialog --> |"Configure"| FlirtOptions["FLIRT Options"]
    AnalysisOptionsDialog --> |"Configure"| TaggingOptions["Code Tagging Options"]
    AnalysisOptionsDialog --> |"Configure"| DeobfOptions["API Deobfuscation Options"]
    
    CFGOptions --> |"Set parameters"| CFGConfigClass["CFGAnalysisConfiguration"]
    VarRecOptions --> |"Set parameters"| VarRecConfigClass["VariableRecoveryConfiguration"]
    FlirtOptions --> |"Set parameters"| FlirtConfigClass["FlirtAnalysisConfiguration"]
    TaggingOptions --> |"Set parameters"| TaggingConfigClass["CodeTaggingConfiguration"]
    DeobfOptions --> |"Set parameters"| DeobfConfigClass["APIDeobfuscationConfiguration"]
    
    CFGConfigClass --> RunAnalyses["Execute Selected Analyses"]
    VarRecConfigClass --> RunAnalyses
    FlirtConfigClass --> RunAnalyses
    TaggingConfigClass --> RunAnalyses
    DeobfConfigClass --> RunAnalyses
```

Each analysis has its own configuration class that defines available options:

| Analysis | Configuration Class | Key Options |
|----------|---------------------|------------|
| Control Flow Graph | CFGAnalysisConfiguration | Resolve indirect jumps, collect cross-references, scan mode |
| Variable Recovery | VariableRecoveryConfiguration | Number of workers, skip signature-matched functions |
| FLIRT Signature Matching | FlirtAnalysisConfiguration | (No specific options) |
| Code Tagging | CodeTaggingConfiguration | (No specific options) |
| API Deobfuscation | APIDeobfuscationConfiguration | (No specific options) |

Sources: [angrmanagement/data/analysis_options.py:171-339](), [angrmanagement/ui/dialogs/analysis_options.py:69-194]()

## Supported Analyses

### Control Flow Analysis (CFG)

The Control Flow Graph (CFG) analysis is a foundational analysis that identifies functions, basic blocks, and control flow within a binary. It serves as the basis for many other analyses.

```mermaid
flowchart TD
    CFGJob["CFGGenerationJob"] --> CFGAnalysis["angr.analyses.CFG"]
    CFGAnalysis --> CFModel["CFG Model"]
    CFGAnalysis --> CFB["Code Function Boundaries"]
    
    CFModel --> |"Stores"| Functions["Functions"]
    CFModel --> |"Stores"| Blocks["Basic Blocks"]
    CFModel --> |"Stores"| Edges["Control Flow Edges"]
    
    CFGJob --> |"Updates"| Instance["Instance"]
    Instance --> |"Notifies"| Views["UI Views"]
```

The CFG generation supports multiple configuration options:
- Scanning mode (disabled, smart scan, complete scan)
- Indirect jump resolution
- Cross-reference collection
- Data type inference
- Function start point specification

Sources: [angrmanagement/data/jobs/cfg_generation.py:19-95](), [angrmanagement/data/analysis_options.py:171-227]()

### Variable Recovery

The Variable Recovery analysis identifies stack variables, registers, and their relationships within functions. It also recovers calling conventions.

```mermaid
flowchart TD
    VarRecJob["VariableRecoveryJob"] --> CompleteCCC["CompleteCallingConventions Analysis"]
    CompleteCCC --> |"For each function"| VarRec["VariableRecovery Analysis"]
    
    VarRec --> StackVars["Stack Variables"]
    VarRec --> RegVars["Register Variables"]
    VarRec --> ArgTypes["Argument Types"]
    VarRec --> RetType["Return Type"]
    
    CompleteCCC --> |"Updates"| Instance["Instance"]
    Instance --> |"Enhances"| CodeView["Decompiler View"]
```

Variable recovery can be configured to:
- Run in parallel using multiple workers
- Skip functions already identified through signature matching
- Prioritize specific functions of interest

Sources: [angrmanagement/data/jobs/variable_recovery.py:14-98](), [angrmanagement/data/analysis_options.py:257-326]()

### Function Signature Matching (FLIRT)

FLIRT (Fast Library Identification and Recognition Technology) analysis identifies standard library functions in binaries by matching against known signatures.

```mermaid
flowchart TD
    FlirtJob["FlirtSignatureRecognitionJob"] --> FlirtAnalysis["angr.analyses.Flirt"]
    FlirtAnalysis --> |"Uses"| Signatures["FLIRT Signatures Database"]
    FlirtAnalysis --> |"Identifies"| LibFuncs["Library Functions"]
    
    LibFuncs --> |"Updates"| FunctionNames["Function Names"]
    LibFuncs --> |"Updates"| FunctionTypes["Function Prototypes"]
    
    FlirtJob --> |"Updates"| Instance["Instance"]
    Instance --> |"Improves"| FuncView["Functions View"]
```

FLIRT signature matching is architecture-dependent and automatically uses the signature database appropriate for the binary's architecture.

Sources: [angrmanagement/data/jobs/flirt_signature_recognition.py:17-32](), [angrmanagement/data/analysis_options.py:230-241]()

### Code Tagging

Code Tagging analysis adds semantic tags to functions based on features detected in their assembly code and referenced strings.

```mermaid
flowchart TD
    TaggingJob["CodeTaggingJob"] --> |"For each function"| CodeTaggingAnalysis["CodeTagging Analysis"]
    CodeTaggingAnalysis --> |"Analyzes"| Assembly["Assembly Instructions"]
    CodeTaggingAnalysis --> |"Analyzes"| Strings["Referenced Strings"]
    
    CodeTaggingAnalysis --> |"Produces"| Tags["Function Tags"]
    
    Tags --> |"Updates"| Functions["Function Objects"]
    Functions --> |"Enhances"| FuncView["Functions View"]
```

The Code Tagging analysis helps identify functions with specific behaviors such as:
- Cryptographic operations
- Networking functionality
- File operations
- Memory allocation
- String manipulation

Sources: [angrmanagement/data/jobs/code_tagging.py:12-32](), [angrmanagement/data/analysis_options.py:244-254]()

### Symbolic Execution

angr-management provides interfaces for symbolic execution through the Simulation Manager (SimgrStep and SimgrExplore jobs).

```mermaid
flowchart TD
    SimgrStepJob["SimgrStepJob"] --> |"Single step"| Simgr["Simulation Manager"]
    SimgrExploreJob["SimgrExploreJob"] --> |"Explore paths"| Simgr
    
    Simgr --> |"Contains"| States["Program States"]
    States --> |"Categorized as"| StateGroups["State Groups (active, found, etc.)"]
    
    Simgr --> |"Updates"| Instance["Instance"]
    Instance --> |"Visualized in"| SymexecView["Symbolic Execution View"]
```

Two main symbolic execution modes are supported:
1. **Step Mode**: Executes a single instruction or basic block
2. **Explore Mode**: Runs until specified target addresses are reached or avoided

Sources: [angrmanagement/data/jobs/simgr_step.py:12-41](), [angrmanagement/data/jobs/simgr_explore.py:12-48]()

### Other Analyses

Additional analyses available in angr-management include:

| Analysis | Purpose | Job Class |
|----------|---------|-----------|
| Decompilation | Produces pseudocode for functions | DecompileFunctionJob |
| API Deobfuscation | Identifies and clarifies obfuscated API calls | APIDeobfuscationJob |
| Dependency Analysis | Analyzes data dependencies between program elements | DependencyAnalysisJob |
| Value Flow Graph | Tracks value propagation through a function | VFGGenerationJob |
| Data Dependency Graph | Analyzes data dependencies between instructions | DDGGenerationJob |
| Function Prototype Finding | Recovers function declarations | PrototypeFindingJob |

These specialized analyses complement the primary analyses and provide deeper insights into specific aspects of the binary.

Sources: [angrmanagement/data/jobs/__init__.py:1-31](), [angrmanagement/data/jobs/deobfuscation.py:14-28](), [angrmanagement/data/jobs/vfg_generation.py:12-26](), [angrmanagement/data/jobs/ddg_generation.py:14-29](), [angrmanagement/data/jobs/prototype_finding.py:12-26]()

## Analysis Workflow

The typical workflow for analyzing a binary in angr-management follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant LoadBinary as "LoadBinary Dialog"
    participant Instance as "Instance"
    participant AnalysisOptions as "Analysis Options Dialog"
    participant JobManager as "Job Manager"
    participant Views as "UI Views"
    
    User->>LoadBinary: Load binary file
    LoadBinary->>Instance: Create project
    User->>AnalysisOptions: Configure analyses
    AnalysisOptions->>JobManager: Create and queue analysis jobs
    JobManager->>Instance: Update with analysis results
    Instance->>Views: Display analysis results
    User->>Views: Explore and interact with results
```

Each analysis builds upon previous analyses, with the CFG typically serving as the foundation. The user can choose which analyses to run based on their specific needs, and can run additional analyses later as needed.

Sources: [angrmanagement/ui/dialogs/analysis_options.py:69-194](), [angrmanagement/data/jobs/job.py:51-115]()

---

# Page: Binary Loading

# Binary Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/jobs/flirt_signature_recognition.py](angrmanagement/data/jobs/flirt_signature_recognition.py)
- [angrmanagement/data/jobs/loading.py](angrmanagement/data/jobs/loading.py)
- [angrmanagement/ui/dialogs/load_binary.py](angrmanagement/ui/dialogs/load_binary.py)

</details>



## Purpose and Scope

This document describes the binary loading process in angr-management, including how to configure loading options, supported file formats, and the underlying mechanisms that handle binary loading. It covers the load dialog interface, options for customizing the loading process, and the job system that performs the actual loading. For information about post-loading analysis operations, see [Control Flow Analysis](#4.2).

## Binary Loading Process Overview

Binary loading in angr-management follows a two-phase process: initial inspection and fully configured loading. This approach allows users to review and customize how the binary is loaded before committing to a full analysis.

```mermaid
flowchart TD
    A["User selects binary file"] --> B["Preliminary load with CLE\n(minimal options)"]
    B --> C["Load binary dialog appears"]
    C --> D["User configures loading options"]
    D --> E["Full binary load with angr.Project"]
    E --> F["Instance is updated\nwith new project"]
    F --> G["Views refresh to show\nloaded binary"]
    
    subgraph "Configuration Options"
        D1["Backend selection"]
        D2["OS selection"]
        D3["Architecture selection"]
        D4["Base/Entry address"]
        D5["Debug info options"]
        D6["Library dependency options"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> D6
```

Sources: [angrmanagement/data/jobs/loading.py:62-132](), [angrmanagement/ui/dialogs/load_binary.py:64-125]()

## Loading Dialog Interface

The binary loading dialog (`LoadBinary`) is the primary interface for configuring how binaries are loaded. It's presented after the initial file selection and preliminary loading attempt.

```mermaid
classDiagram
    class LoadBinary {
        file_path
        md5
        sha256
        option_widgets
        suggested_backend
        suggested_os_name
        available_backends
        available_simos
        arch
        load_options
        simos
        _init_widgets()
        _init_central_tab()
        _init_load_options_tab()
        _on_ok_clicked()
        run()
    }
    
    LoadBinary --> ArchTreeWidgetItem
    LoadBinary --> LoadBinaryError
    
    class ArchTreeWidgetItem {
        name
        arch
    }
    
    class LoadBinaryError {
        <<Exception>>
    }
```

Sources: [angrmanagement/ui/dialogs/load_binary.py:42-63](), [angrmanagement/ui/dialogs/load_binary.py:64-543]()

### Loading Options

The dialog organizes loading options into tabs, providing detailed control over how the binary is processed.

#### Backend Selection

The backend determines which loader will be used to handle the binary file:

- **ELF** - For ELF binaries (Linux, Unix)
- **PE** - For PE binaries (Windows)
- **Mach-O** - For Mach-O binaries (macOS)
- **CGC** - For CGC binaries (Cyber Grand Challenge)
- **Blob** - Generic format for unrecognized binary formats

The system attempts to automatically select the appropriate backend based on the binary's format, but users can override this selection if needed.

Sources: [angrmanagement/ui/dialogs/load_binary.py:244-254]()

#### OS Selection

The OS selection determines which SimOS (simulation operating system) angr will use:

- **Linux**
- **Windows**
- **CGC**
- **macOS**
- **Unknown**

The correct OS selection enables appropriate system call simulation and environment modeling.

Sources: [angrmanagement/ui/dialogs/load_binary.py:260-275]()

#### Architecture Selection

Architecture selection determines the CPU architecture that will be used for disassembly and analysis:

```mermaid
flowchart TD
    ArchSelection["Architecture Selection"] --> Suggested["Suggested Architectures"]
    ArchSelection --> Other["Other Architectures"]
    
    Suggested --> DetectedArch["Detected architecture\n(from binary headers)"]
    Suggested --> RelatedArch["Related architectures\n(same family)"]
    
    Other --> AllArch["All other supported\narchitectures"]
    
    subgraph "Architecture Types"
        ArchInfo["archinfo.Arch\n(Native angr)"]
        PCode["pypcode.ArchLanguage\n(P-code engine)"]
    end
```

The system automatically categorizes architectures into "Suggested" and "Other" based on what it detects from the binary, making it easier to select the correct architecture.

Sources: [angrmanagement/ui/dialogs/load_binary.py:282-339](), [angrmanagement/ui/dialogs/load_binary.py:405-435]()

#### Base Address and Entry Point

For binary formats that don't specify base addresses or entry points (like raw binary blobs), users can manually set:

- **Base address** - Where the binary should be loaded in virtual memory
- **Entry address** - Where execution should begin

These options are enabled by default for blobs and disabled for standard binary formats that already include this information.

Sources: [angrmanagement/ui/dialogs/load_binary.py:341-363](), [angrmanagement/ui/dialogs/load_binary.py:162-177]()

#### Debug Information and Dependencies

Additional loading options include:

- **Load debug information** - Includes symbol names, type information, and source line mapping when available
- **Automatically load libraries** - Attempts to find and load all referenced libraries
- **Dependency selection** - Manual selection of which referenced libraries to load

Sources: [angrmanagement/ui/dialogs/load_binary.py:365-403]()

## Loading Job System

Binary loading operations run as background jobs to keep the UI responsive during potentially lengthy loading processes.

### Job Types

```mermaid
classDiagram
    class InstanceJob {
        <<abstract>>
        instance
        run()
    }
    
    InstanceJob <|-- LoadBinaryJob
    InstanceJob <|-- LoadTargetJob
    InstanceJob <|-- LoadAngrDBJob
    
    class LoadBinaryJob {
        fname
        load_options
        run()
    }
    
    class LoadTargetJob {
        target
        run()
    }
    
    class LoadAngrDBJob {
        file_path
        kb_names
        other_kbs
        extra_info
        run()
    }
```

Sources: [angrmanagement/data/jobs/loading.py:33-183]()

### LoadBinaryJob

The primary job for loading standard binary files. It handles:

1. Preliminary loading attempt to determine binary format
2. Displaying the `LoadBinary` dialog for user configuration
3. Creating the angr Project with selected options
4. Updating the instance with the new project

Sources: [angrmanagement/data/jobs/loading.py:62-132]()

### LoadTargetJob

Specialized job for loading archr targets, which provide a containerized environment for analyzing binaries. This is useful for analyzing binaries that require specific system environments.

Sources: [angrmanagement/data/jobs/loading.py:33-60]()

### LoadAngrDBJob

Job for loading saved angr database files (`.angrdb`), which contain previously saved analysis results. This allows resuming work without repeating time-consuming analyses.

Sources: [angrmanagement/data/jobs/loading.py:134-183]()

## Binary Loading Process in Detail

The complete binary loading process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant UI as "angr-management UI"
    participant LoadBinaryJob
    participant CLELoader as "CLE Loader"
    participant LoadBinaryDialog
    participant angrProject as "angr.Project"
    participant Instance
    
    User->>UI: Select file to load
    UI->>LoadBinaryJob: Create job
    LoadBinaryJob->>CLELoader: Preliminary load
    Note over CLELoader: Try loading with default settings
    
    alt Successful preliminary load
        CLELoader-->>LoadBinaryJob: partial_ld object
    else Failed to recognize format
        CLELoader-->>LoadBinaryJob: Error
        LoadBinaryJob->>CLELoader: Try loading as blob
        CLELoader-->>LoadBinaryJob: partial_ld object
    end
    
    LoadBinaryJob->>LoadBinaryDialog: Show dialog with partial_ld
    LoadBinaryDialog->>User: Present loading options
    User->>LoadBinaryDialog: Configure options
    LoadBinaryDialog-->>LoadBinaryJob: Return load_options
    
    LoadBinaryJob->>angrProject: Create project with options
    angrProject-->>LoadBinaryJob: Return project
    
    LoadBinaryJob->>Instance: Update with new project
    Instance->>UI: Trigger refresh
    UI->>User: Show loaded binary
```

Sources: [angrmanagement/data/jobs/loading.py:72-131](), [angrmanagement/ui/dialogs/load_binary.py:526-542]()

### Error Handling

The loading process includes error handling for common issues:

1. **Architecture detection failures** - When the binary's architecture cannot be automatically determined
2. **Binary loading failures** - When the binary cannot be loaded even as a generic blob
3. **Invalid user input** - When user-provided options (like base address) are invalid

Sources: [angrmanagement/ui/dialogs/load_binary.py:545-552](), [angrmanagement/data/jobs/loading.py:97-108]()

## Post-Loading Analysis

After successful binary loading, various automatic analyses can be performed. One such analysis is FLIRT signature recognition, which identifies standard library functions based on their binary patterns.

```mermaid
flowchart TD
    BinaryLoad["Binary Loading Complete"] --> Project["angr.Project in Instance"]
    Project --> FlirtJob["FlirtSignatureRecognitionJob"]
    FlirtJob --> RecognizedFunctions["Functions recognized\nby signatures"]
    RecognizedFunctions --> AnalysisResults["Analysis Results in\nKnowledge Base"]
```

Sources: [angrmanagement/data/jobs/flirt_signature_recognition.py:17-32]()

## Integration with angr-management

The binary loading system is integrated with the broader angr-management architecture:

```mermaid
flowchart TD
    LoadBinary["Load Binary Dialog"] --> LoadOptions["Configure Load Options"]
    LoadOptions --> LoadBinaryJob["LoadBinaryJob"]
    LoadBinaryJob --> instance["Instance"]
    
    instance --> |"Contains"| project["angr.Project"]
    instance --> |"Updates"| ViewManager["View Manager"]
    
    ViewManager --> DisassemblyView["Disassembly View"]
    ViewManager --> FunctionsView["Functions View"]
    ViewManager --> CodeView["Decompiler View"]
    ViewManager --> HexView["Hex View"]
```

After a binary is loaded, the Instance is updated with the new angr Project, which triggers updates to all views that display binary information.

Sources: [angrmanagement/data/jobs/loading.py:126-131]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/jobs/cfg_generation.py](angrmanagement/data/jobs/cfg_generation.py)
- [angrmanagement/data/jobs/code_tagging.py](angrmanagement/data/jobs/code_tagging.py)
- [angrmanagement/data/jobs/ddg_generation.py](angrmanagement/data/jobs/ddg_generation.py)
- [angrmanagement/data/jobs/job.py](angrmanagement/data/jobs/job.py)
- [angrmanagement/data/jobs/prototype_finding.py](angrmanagement/data/jobs/prototype_finding.py)
- [angrmanagement/data/jobs/simgr_explore.py](angrmanagement/data/jobs/simgr_explore.py)
- [angrmanagement/data/jobs/simgr_step.py](angrmanagement/data/jobs/simgr_step.py)
- [angrmanagement/data/jobs/variable_recovery.py](angrmanagement/data/jobs/variable_recovery.py)
- [angrmanagement/data/jobs/vfg_generation.py](angrmanagement/data/jobs/vfg_generation.py)
- [angrmanagement/ui/widgets/__init__.py](angrmanagement/ui/widgets/__init__.py)
- [angrmanagement/ui/widgets/qdisasm_statusbar.py](angrmanagement/ui/widgets/qdisasm_statusbar.py)
- [angrmanagement/utils/__init__.py](angrmanagement/utils/__init__.py)
- [angrmanagement/utils/cfg.py](angrmanagement/utils/cfg.py)
- [angrmanagement/utils/edge.py](angrmanagement/utils/edge.py)
- [angrmanagement/utils/graph.py](angrmanagement/utils/graph.py)
- [angrmanagement/utils/graph_layouter.py](angrmanagement/utils/graph_layouter.py)

</details>



Control Flow Analysis in angr-management is a foundational capability that analyzes execution paths in binary code to create Control Flow Graphs (CFGs). These graphs represent all possible execution paths through a program and serve as the basis for many other analyses including function identification, variable recovery, and symbolic execution.

For information about decompilation that uses CFG data, see [Decompilation](#4.3).

## CFG Generation

The CFG generation process in angr-management is implemented as a background job through the `CFGGenerationJob` class, which interfaces with angr's CFG analysis.

```mermaid
graph TD
    User["User Interaction"] --> CFGGenJob["CFGGenerationJob"]
    CFGGenJob --> ConfigOptions["Configuration Options:<br>- normalize<br>- scanning_mode"]
    CFGGenJob --> TempCFB["temporary_cfb:<br>Control Flow Backend"]
    CFGGenJob --> AngrCFG["project.analyses.CFG()"]
    AngrCFG --> CFGModel["cfg_model"]
    AngrCFG --> CFGKnowledgeBase["Knowledge Base"]
    CFGModel --> InstanceCFG["instance.cfg"]
    CFGKnowledgeBase --> InstanceKB["instance.kb"]
    TempCFB --> InstanceCFB["instance.cfb"]
```

The `CFGGenerationJob` accepts several configuration options:

- `normalize`: Whether to normalize the CFG (default: `True`)
- `scanning_mode`: How to scan the binary (Smart Scan or Complete Scan)
- Additional custom options passed to angr's CFG analysis

During CFG generation, a temporary Control Flow Backend (CFB) provides real-time visualization of analysis progress. Once complete, the generated CFG is stored in the instance's `cfg` property.

Sources: [angrmanagement/data/jobs/cfg_generation.py:18-96]()

## CFG Data Model

The CFG analysis produces a graph where:

- Nodes represent basic blocks (sequences of instructions with a single entry and exit)
- Edges represent possible control flow between blocks
- Function boundaries are identified and tracked in the knowledge base

The CFG stores additional metadata about memory regions, including:
- Function boundaries
- Known strings
- Jump tables
- References between code segments

Sources: [angrmanagement/utils/__init__.py:12-31](), [angrmanagement/utils/__init__.py:168-262]()

## SuperGraph Construction

For visualization and analysis purposes, angr-management converts the raw CFG into a more readable "super graph" using the `to_supergraph()` function.

```mermaid
graph TD
    CFG["CFG Transition Graph"] --> Function["to_supergraph() function"]
    Function --> Step1["1. Copy graph"]
    Step1 --> Step2["2. Remove external edges"]
    Step2 --> Step3["3. Identify shrinkable edges"]
    Step3 --> Step4["4. Create SuperCFGNode objects"]
    Step4 --> Step5["5. Register branch information"]
    Step5 --> SuperGraph["Super Graph with SuperCFGNodes"]
    
    subgraph "Edge Shrinking Criteria"
        Criteria1["- Call edges"]
        Criteria2["- Fake return edges"]
        Criteria3["- Direct fallthrough edges"]
    end
    
    subgraph "SuperCFGNode Structure"
        SupNode["SuperCFGNode class"]
        SupNode --> Addr["addr: int"]
        SupNode --> CFGNodes["cfg_nodes: list"]
        SupNode --> OutBranches["out_branches: dict"]
    end
```

A SuperGraph improves CFG visualization by:
- Combining consecutive blocks that are always executed together
- Preserving logical structure
- Reducing visual complexity

The `SuperCFGNode` class manages multiple original nodes, tracking their addresses, contained blocks, and outgoing branches.

Sources: [angrmanagement/utils/graph.py:16-188](), [angrmanagement/utils/graph.py:241-316]()

## CFG Visualization Architecture

Visualizing the CFG requires transforming the graph data structure into a graphical representation.

```mermaid
graph TD
    CFGModel["instance.cfg"] --> ToSupergraph["to_supergraph()"]
    ToSupergraph --> SuperGraph["SuperCFGNode graph"]
    SuperGraph --> GraphLayouter["GraphLayouter"]
    GraphLayouter --> NodePlacement["Node placement:<br>_assign_rows()<br>_assign_columns()"]
    GraphLayouter --> EdgeRouter["EdgeRouter"]
    EdgeRouter --> EdgeRouting["Edge routing:<br>_route_edges()<br>_route_edge()"]
    NodePlacement --> Coordinates["node_coordinates"]
    EdgeRouting --> EdgePoints["edge.coordinates"]
    Coordinates --> QDisasmGraph["QDisassemblyGraph"]
    EdgePoints --> QDisasmGraph
    QDisasmGraph --> QDisasmView["DisassemblyView"]
```

The visualization process involves:
1. Creating a super graph from the CFG
2. Calculating optimal node positions using `GraphLayouter`
3. Routing edges between nodes using `EdgeRouter`
4. Rendering the graph through `QDisassemblyGraph`

Users can toggle between graph and linear disassembly modes through the view selector in the disassembly status bar.

Sources: [angrmanagement/utils/graph_layouter.py:15-827](), [angrmanagement/ui/widgets/qdisasm_statusbar.py:67-71]()

## Edge Classification

CFG edges are classified into distinct types to provide visual cues about control flow patterns:

| Edge Type | Constant | Description |
|-----------|----------|-------------|
| Direct Jump | `EdgeSort.DIRECT_JUMP` | Unconditional branch |
| True Branch | `EdgeSort.TRUE_BRANCH` | Taken when condition is true |
| False Branch | `EdgeSort.FALSE_BRANCH` | Taken when condition is false |
| Back Edge | `EdgeSort.BACK_EDGE` | Edge going backward (often in loops) |
| Exception Edge | `EdgeSort.EXCEPTION_EDGE` | Exceptional control flow |

The `categorize_edges` function analyzes disassembly and program structure to determine edge types, which are then rendered with different visual styles.

```mermaid
graph TD
    DisassemblyAnalysis["Disassembly"] --> EdgeCategorize["categorize_edges()"]
    CFGEdges["CFG Edges"] --> EdgeCategorize
    EdgeCategorize --> SortEdges["Sort by node"]
    SortEdges --> CheckSingleEdge["Check if single outgoing edge"]
    SortEdges --> CheckTwoEdges["Check if condition branch"]
    CheckSingleEdge --> MaybeBackEdge["Check if target addr < source addr"]
    CheckTwoEdges --> IdentifyFallthrough["Identify fallthrough addr"]
    MaybeBackEdge --> BackEdge["Mark as BACK_EDGE"]
    IdentifyFallthrough --> MarkTrueFalse["Mark TRUE_BRANCH and FALSE_BRANCH"]
```

Sources: [angrmanagement/utils/edge.py:4-9](), [angrmanagement/utils/cfg.py:41-93]()

## Integration with Other Analyses

Control Flow Analysis integrates with numerous other analyses in angr-management:

```mermaid
graph TD
    CFG["instance.cfg"] --> VR["VariableRecoveryJob"]
    CFG --> CT["CodeTaggingJob"]
    CFG --> SE["SimgrStepJob/SimgrExploreJob"]
    CFG --> DC["DecompilationJob"]
    
    VR --> Variables["Recovered Variables:<br>instance.kb.variables"]
    CT --> FunctionTags["Function Tags:<br>func.tags"]
    SE --> Paths["Execution Paths:<br>simgr.stashes"]
    DC --> Code["Decompiled Code"]
```

Key integrations include:

1. **Variable Recovery**: `VariableRecoveryJob` uses the CFG to identify variables and calling conventions.
2. **Code Tagging**: `CodeTaggingJob` analyzes functions in the CFG to assign semantic tags.
3. **Symbolic Execution**: CFGs guide symbolic execution to focus on interesting paths.
4. **Decompilation**: CFGs provide the control flow structure for decompilation.

Sources: [angrmanagement/data/jobs/variable_recovery.py:14-98](), [angrmanagement/data/jobs/code_tagging.py:12-32](), [angrmanagement/data/jobs/simgr_step.py:12-41](), [angrmanagement/data/jobs/simgr_explore.py:12-48]()

## Utility Functions for CFG Analysis

angr-management provides several utility functions that facilitate working with CFGs:

| Function | Purpose |
|----------|---------|
| `locate_function(inst, addr)` | Finds the function containing a given address |
| `get_block_objects(disasm, nodes, func_addr)` | Gets objects to display in a disassembly block |
| `get_out_branches(supernode)` | Gets branches from a supernode |
| `string_at_addr(cfg, addr, project, max_size)` | Retrieves strings at memory addresses |
| `categorize_edges(disassembly, edges)` | Classifies edges in the CFG |

These utilities make it easier to extract and use information from the CFG throughout the application.

Sources: [angrmanagement/utils/__init__.py:12-31](), [angrmanagement/utils/__init__.py:54-111](), [angrmanagement/utils/__init__.py:114-123](), [angrmanagement/utils/__init__.py:168-200](), [angrmanagement/utils/cfg.py:41-93]()

## Advanced CFG-Based Analyses

Beyond basic control flow analysis, angr-management supports advanced CFG-derived analyses:

- **Value-Set Analysis (VFG)**: Implemented via `VFGGenerationJob`, this analyzes value flows through the CFG.
- **Data Dependency Graphs (DDG)**: Created by `DDGGenerationJob`, this identifies data dependencies between instructions.
- **Function Prototype Recovery**: The `PrototypeFindingJob` uses the CFG to identify function signatures.

These analyses build on the CFG to provide deeper insights into program behavior and structure.

Sources: [angrmanagement/data/jobs/vfg_generation.py:12-26](), [angrmanagement/data/jobs/ddg_generation.py:12-29](), [angrmanagement/data/jobs/prototype_finding.py:12-26]()

## Conclusion

Control Flow Analysis in angr-management provides the foundation for most binary analysis tasks. The CFG represents program structure as a graph, enabling visualization of execution paths, identification of functions, and various advanced analyses. This structural information forms the basis for accurate decompilation, effective symbolic execution, and comprehensive static analysis of binary code.

---

# Page: Decompilation

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/plugins/base_plugin.py](angrmanagement/plugins/base_plugin.py)
- [angrmanagement/plugins/plugin_manager.py](angrmanagement/plugins/plugin_manager.py)
- [angrmanagement/plugins/sample_plugin.py](angrmanagement/plugins/sample_plugin.py)
- [angrmanagement/ui/dialogs/rename_node.py](angrmanagement/ui/dialogs/rename_node.py)
- [angrmanagement/ui/dialogs/retype_node.py](angrmanagement/ui/dialogs/retype_node.py)
- [angrmanagement/ui/documents/qcodedocument.py](angrmanagement/ui/documents/qcodedocument.py)
- [angrmanagement/ui/menus/function_context_menu.py](angrmanagement/ui/menus/function_context_menu.py)
- [angrmanagement/ui/views/code_view.py](angrmanagement/ui/views/code_view.py)
- [angrmanagement/ui/widgets/qccode_edit.py](angrmanagement/ui/widgets/qccode_edit.py)
- [angrmanagement/ui/widgets/qdecomp_options.py](angrmanagement/ui/widgets/qdecomp_options.py)

</details>



This document provides a comprehensive overview of the decompilation subsystem in angr-management. It covers the architecture, components, process flow, and user interaction capabilities for decompiling binary functions into human-readable pseudocode. For information about symbolic execution, see [Symbolic Execution](#4.4), and for control flow analysis, see [Control Flow Analysis](#4.2).

## Architecture Overview

The decompilation system in angr-management creates a bridge between the powerful angr decompiler backend and a user-friendly interface for viewing and interacting with decompiled code. The system provides pseudocode viewing, integrated navigation, and the ability to modify variable names, types, and function signatures.

```mermaid
graph TD
    CodeView["CodeView <br> (Pseudocode UI)"] --> Document["QCodeDocument <br> (Code Document Model)"]
    CodeView --> TextEdit["QCCodeEdit <br> (Code Editor)"]
    CodeView --> Options["QDecompilationOptions <br> (Decompiler Settings)"]
    
    CodeView --> DecompJob["DecompileFunctionJob <br> (Background Task)"]
    DecompJob --> VariableRecovery["Variable Recovery"]
    DecompJob --> Decompiler["angr.Decompiler <br> (Core Decompiler)"]
    
    Decompiler --> StructCodeGen["StructuredCodeGenerator <br> (Code Generation)"]
    StructCodeGen --> CCode["C Code <br> (Pseudocode Output)"]
    
    Document --> Posmap["Position Mapping <br> (Code ↔ AST Nodes)"]
    
    TextEdit --> ContextMenus["Context Menus <br> (User Actions)"]
    ContextMenus --> RenameNode["RenameNode <br> (Variable/Function Renaming)"]
    ContextMenus --> RetypeNode["RetypeNode <br> (Type Specification)"]
```

Sources: [angrmanagement/ui/views/code_view.py:52-158](), [angrmanagement/ui/widgets/qccode_edit.py:54-108](), [angrmanagement/ui/widgets/qdecomp_options.py:42-74]()

## Decompilation Process Flow

When a user selects a function to decompile, the system goes through a series of steps to produce and display pseudocode.

```mermaid
sequenceDiagram
    participant User
    participant CodeView
    participant JobManager
    participant DecompJob as "DecompileFunctionJob"
    participant VariableRecovery as "VariableRecoveryJob"
    participant Decompiler
    participant KB as "Knowledge Base"
    
    User->>CodeView: Select function
    CodeView->>CodeView: _on_new_function()
    
    alt Function already decompiled
        CodeView->>KB: Retrieve cached decompilation
        KB-->>CodeView: Return codegen
        CodeView->>CodeView: Update display
    else Function not decompiled
        CodeView->>VariableRecovery: Run variable recovery
        VariableRecovery->>JobManager: Schedule decompilation
        JobManager->>DecompJob: Execute job
        DecompJob->>Decompiler: Run decompiler
        Decompiler-->>DecompJob: Return results
        DecompJob->>KB: Store decompilation
        DecompJob-->>CodeView: Notify completion
        CodeView->>KB: Retrieve decompilation
        KB-->>CodeView: Return codegen
        CodeView->>CodeView: Update display
    end
```

Sources: [angrmanagement/ui/views/code_view.py:123-187](), [angrmanagement/ui/views/code_view.py:345-374]()

The key steps in the decompilation process are:

1. **Function Selection**: The user selects a function to decompile.
2. **Cache Check**: The system checks if the function has already been decompiled.
3. **Variable Recovery**: If needed, variable recovery analysis is performed.
4. **Decompilation Job**: A `DecompileFunctionJob` is created and executed in the background.
5. **Caching Results**: Decompilation results are stored in the knowledge base for future use.
6. **UI Update**: The decompiled code is displayed in the `CodeView`.

## Core Components

### CodeView

The `CodeView` is the main UI component for displaying decompiled code. It manages the display of pseudocode and handles user interactions.

Key attributes of `CodeView`:
- Maintains the current function being decompiled
- Tracks the current selected node and address
- Manages the code generation object
- Handles navigation history

Important methods:
- `decompile()`: Initiates the decompilation process
- `highlight_chunks()`: Highlights related code sections
- `jump_to()`: Navigates to specific addresses
- `_on_cursor_position_changed()`: Updates selections based on cursor position
- `_on_mouse_doubleclicked()`: Handles double-click navigation

Sources: [angrmanagement/ui/views/code_view.py:52-546]()

### QCCodeEdit

The `QCCodeEdit` class provides a specialized code editor for pseudocode with context-sensitive actions.

Key features include:
- Context menus tailored to different node types (variables, functions, constants)
- Functions for renaming, retyping, and commenting
- Toggle options for display formatting (hex, char, etc.)
- Syntax highlighting and code navigation

```mermaid
graph TD
    QCCodeEdit["QCCodeEdit"] --> NodeDetection["Node Under Cursor Detection"]
    QCCodeEdit --> ContextMenus["Context-Sensitive Menus"]
    QCCodeEdit --> SyntaxHighlighting["Syntax Highlighting"]
    
    ContextMenus --> VariableMenu["Variable Menu <br> (Rename, Retype, Xref)"]
    ContextMenus --> FunctionMenu["Function Menu <br> (Rename, Xref)"]
    ContextMenus --> ConstantMenu["Constant Menu <br> (Format Options)"]
    ContextMenus --> OperatorMenu["Operator Menu <br> (Swap Operands)"]
    
    VariableMenu --> RenameDialog["RenameNode Dialog"]
    VariableMenu --> RetypeDialog["RetypeNode Dialog"]
    VariableMenu --> XrefDialog["XRef Dialog"]
```

Sources: [angrmanagement/ui/widgets/qccode_edit.py:54-708]()

### QCodeDocument

The `QCodeDocument` class bridges the gap between the text document and the underlying code structure:

- Maps between text positions and AST nodes
- Finds related text chunks for highlighting
- Locates instruction addresses from document positions
- Maintains bidirectional mappings between text, nodes, and addresses

Sources: [angrmanagement/ui/documents/qcodedocument.py:24-185]()

### QDecompilationOptions

The `QDecompilationOptions` widget allows users to configure the decompilation process:

- Preset selection for different decompilation strategies
- Configuration options for the decompiler
- Optimization pass selection
- Peephole optimization toggles

Sources: [angrmanagement/ui/widgets/qdecomp_options.py:42-233]()

## Decompilation Configuration

The decompilation system offers extensive configuration options to control the decompilation process.

### Option Categories

Decompilation options are organized into categories:

1. **General Options**: Controls basic decompiler behavior
2. **Optimization Passes**: Structured code transformations 
3. **Peephole Optimizations**: Small, localized optimizations

```mermaid
graph TD
    DecompOptions["Decompilation Options"] --> Presets["Presets <br> (Predefined Configurations)"]
    DecompOptions --> GeneralOptions["General Options <br> (Base Behavior)"]
    DecompOptions --> OptimizationPasses["Optimization Passes <br> (Code Transformations)"]
    DecompOptions --> PeepholeOpts["Peephole Optimizations <br> (Local Optimizations)"]
    
    OptimizationPasses --> StructuralOpts["Structural <br> (Control Flow)"]
    OptimizationPasses --> ExpressionOpts["Expression <br> (Simplifications)"]
    OptimizationPasses --> TypeOpts["Type-based <br> (Type Inference)"]
    
    PeepholeOpts --> StmtOpts["Statement <br> Optimizations"]
    PeepholeOpts --> ExprOpts["Expression <br> Optimizations"]
    PeepholeOpts --> MultiStmtOpts["Multi-Statement <br> Optimizations"]
```

Sources: [angrmanagement/ui/widgets/qdecomp_options.py:75-149]()

### Applying Options

Options can be applied in two ways:
1. **During Decompilation**: When starting a new decompilation
2. **After Decompilation**: By applying options to an existing decompiled function

The `QDecompilationOptions` widget handles both scenarios through its `_on_apply_pressed()` method, which either triggers a complete redecompilation or applies options to the existing codegen.

Sources: [angrmanagement/ui/widgets/qdecomp_options.py:97-106]()

## User Interactions

### Navigation

The decompilation system offers various navigation capabilities:

- Jump to addresses by clicking code elements
- Navigate to function calls by double-clicking
- View cross-references for variables and functions
- Back/forward navigation history
- Tab to switch between decompilation and disassembly views

Sources: [angrmanagement/ui/views/code_view.py:398-450]()

### Modifications

Users can modify the decompilation through various interactions:

1. **Renaming**: Change names of variables, functions, and fields
2. **Retyping**: Specify types for variables and functions
3. **Commenting**: Add comments to statements and expressions
4. **Display Formatting**: Toggle format options for constants (hex, char, etc.)
5. **Structure Creation**: Toggle between struct and array views of variables

```mermaid
flowchart TD
    UserAction["User Action on Code Element"] --> NodeType["Determine Node Type"]
    
    NodeType --> |"Variable"| VarActions["Variable Actions"]
    NodeType --> |"Function"| FuncActions["Function Actions"]
    NodeType --> |"Constant"| ConstActions["Constant Actions"]
    NodeType --> |"Operator"| OpActions["Operator Actions"]
    
    VarActions --> Rename["Rename <br> (RenameNode Dialog)"]
    VarActions --> Retype["Retype <br> (RetypeNode Dialog)"]
    VarActions --> ToggleStruct["Toggle Struct/Array"]
    VarActions --> ShowXrefs["Show Cross-references"]
    
    FuncActions --> RenameFn["Rename Function"]
    FuncActions --> RetypeFn["Change Function Signature"]
    FuncActions --> ShowFnXrefs["Show Function Cross-references"]
    
    ConstActions --> ToggleHex["Toggle Hex Display"]
    ConstActions --> ToggleChar["Toggle Character Display"]
    ConstActions --> ToggleNeg["Toggle Negative Display"]
    
    OpActions --> SwapOperands["Swap Binary Operands"]
    OpActions --> MakeTernary["Convert to Ternary Expression"]
    
    Rename --> UpdateCodegen["Update Codegen"]
    Retype --> UpdateCodegen
    ToggleStruct --> Redecompile["Redecompile Function"]
    ToggleHex --> UpdateDisplay["Update Display Only"]
    SwapOperands --> Redecompile
```

Sources: [angrmanagement/ui/widgets/qccode_edit.py:334-619](), [angrmanagement/ui/dialogs/rename_node.py:49-266](), [angrmanagement/ui/dialogs/retype_node.py:85-204]()

### Keyboard Shortcuts

The decompilation view supports several keyboard shortcuts for quick interaction:

| Shortcut | Action |
|----------|--------|
| Tab | Switch to disassembly view |
| G | Jump to address dialog |
| Esc | Navigate back in history |
| Space | Toggle between available decompilation flavors |
| N | Rename selected node |
| X | Show cross-references for selected node |
| Y | Change type of selected node |
| H | Toggle hex format for constants |
| R | Toggle character format for constants |
| _ | Toggle negative format for constants |
| / or ? | Add comment |
| Ctrl+- | Zoom out |
| Ctrl+= | Zoom in |

Sources: [angrmanagement/ui/views/code_view.py:451-473](), [angrmanagement/ui/widgets/qccode_edit.py:637-708]()

## Plugin Integration

The decompilation system can be extended through the plugin system, allowing for customization of both appearance and behavior.

### Decompiler Callbacks

Plugins can respond to various decompilation events:

- `instrument_code_view()`: Called when a code view is created
- `handle_stack_var_renamed()`: Called when a stack variable is renamed
- `handle_stack_var_retyped()`: Called when a stack variable's type is changed
- `handle_function_renamed()`: Called when a function is renamed
- `handle_function_retyped()`: Called when a function's signature is changed
- `handle_comment_changed()`: Called when comments are added or modified
- `decompile_callback()`: Called after a function is decompiled

Sources: [angrmanagement/plugins/base_plugin.py:177-235](), [angrmanagement/plugins/plugin_manager.py:328-450]()

### Custom Menu Actions

Plugins can add custom menu items to the context menus in the decompilation view:

- `build_context_menu_node()`: Adds menu items for code nodes
- `build_context_menu_functions()`: Adds menu items for function context

The menu actions are passed through the plugin manager to all active plugins, which can each contribute their own actions.

Sources: [angrmanagement/plugins/base_plugin.py:150-157](), [angrmanagement/plugins/plugin_manager.py:353-360]()

### Optimization Passes

Plugins can also provide custom optimization passes that are integrated into the decompilation process:

```python
OPTIMIZATION_PASSES = [(MyCustomOptimizationPass, True)]
```

These passes appear in the decompilation options dialog and can be enabled/disabled by users.

Sources: [angrmanagement/plugins/base_plugin.py:178](), [angrmanagement/plugins/plugin_manager.py:495-497]()

## Implementation Details

### Position Mapping

A critical component of the decompilation system is the mapping between text positions, AST nodes, and addresses. This is implemented through several mapping objects:

- `map_pos_to_node`: Maps text positions to AST nodes
- `map_ast_to_pos`: Maps AST nodes to text positions
- `map_addr_to_pos`: Maps instruction addresses to text positions
- `map_pos_to_addr`: Maps text positions to instruction addresses

These mappings enable features like node highlighting, cursor navigation, and double-click jumping.

Sources: [angrmanagement/ui/documents/qcodedocument.py:40-185]()

### Decompilation Result Caching

To improve performance, decompilation results are cached in the knowledge base:

```
self.instance.kb.decompilations[(self._function.addr, flavor)]
```

This cache can be cleared when options are changed or when a full redecompilation is needed.

Sources: [angrmanagement/ui/views/code_view.py:141-161](), [angrmanagement/ui/views/code_view.py:345-369]()

### Multiple View Flavors

The decompilation system supports different "flavors" of decompiled code, such as pseudocode and other representations. Users can switch between these with the Space key or using a dropdown in the UI.

Sources: [angrmanagement/ui/views/code_view.py:464-471](), [angrmanagement/ui/views/code_view.py:475-485]()

## Conclusion

The decompilation system in angr-management provides a powerful interface for viewing and interacting with decompiled code. It combines the advanced analysis capabilities of angr with user-friendly UI features, making it easier to understand complex binaries through high-level code representations.

The system's modular design allows for extensive customization through configuration options and plugin integration, enabling users to tailor the decompilation process to their specific needs.

---

# Page: Symbolic Execution

# Symbolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/ui/dialogs/new_state.py](angrmanagement/ui/dialogs/new_state.py)
- [angrmanagement/ui/menus/disasm_insn_context_menu.py](angrmanagement/ui/menus/disasm_insn_context_menu.py)
- [angrmanagement/ui/views/states_view.py](angrmanagement/ui/views/states_view.py)
- [angrmanagement/ui/views/symexec_view.py](angrmanagement/ui/views/symexec_view.py)
- [angrmanagement/ui/widgets/qsimulation_managers.py](angrmanagement/ui/widgets/qsimulation_managers.py)
- [angrmanagement/ui/widgets/qstate_combobox.py](angrmanagement/ui/widgets/qstate_combobox.py)
- [angrmanagement/ui/widgets/qstate_table.py](angrmanagement/ui/widgets/qstate_table.py)

</details>



## Overview

This document details the symbolic execution capabilities in angr-management, focusing on how users can create, manage, and analyze symbolic states and simulation managers through the user interface. For information about the underlying symbolic execution engine in angr, please refer to the angr documentation. For information about the symbolic execution view UI component, see [Symbolic Execution View](#3.6).

The symbolic execution system in angr-management provides a graphical interface to angr's powerful symbolic execution engine, allowing users to:

- Create and manage simulation states with various configurations
- Execute programs symbolically using simulation managers
- Visualize execution paths through a path tree
- Set find and avoid targets for path exploration
- Inspect state contents during analysis

## Architecture

### System Components

```mermaid
graph TD
    subgraph "UI Components"
        SymexecView["SymexecView <br> Main Symbolic Execution View"]
        StatesView["StatesView <br> States List View"]
        DisasmView["DisassemblyView <br> Disassembly Integration"]
    end
    
    subgraph "State Management"
        StateTable["QStateTable <br> State Listing"]
        NewStateDialog["NewState <br> State Creation Dialog"]
        StateInspector["StateInspector <br> State Examination"]
        StateMetadata["StateMetadata <br> State GUI Data"]
    end
    
    subgraph "Simulation Management"
        SimManagers["QSimulationManagers <br> SimMgr Controls"]
        SimMgrViewer["QSimulationManagerViewer <br> Stash Display"]
        PathTree["QPathTree <br> Execution Path Visualization"]
        ExploreJob["SimgrExploreJob <br> Background Exploration"]
        StepJob["SimgrStepJob <br> Background Stepping"]
    end
    
    SymexecView --> SimManagers
    SymexecView --> PathTree
    SymexecView --> StateInspector
    
    StatesView --> StateTable
    
    SimManagers --> SimMgrViewer
    SimManagers --> ExploreJob
    SimManagers --> StepJob
    
    StateTable --> NewStateDialog
    
    DisasmView --> NewStateDialog
    DisasmView --> SimManagers
    
    StateMetadata --> StateTable
    StateMetadata --> StateInspector
    
    class SymexecView,SimManagers,StateTable,NewStateDialog important
```

Sources: [angrmanagement/ui/views/symexec_view.py:19-154](), [angrmanagement/ui/widgets/qsimulation_managers.py:31-381](), [angrmanagement/ui/dialogs/new_state.py:34-463]()

### Data Flow

```mermaid
flowchart TD
    subgraph "User Actions"
        CreateState["Create State"]
        CreateSimgr["Create Simulation Manager"]
        StepSimgr["Step Execution"]
        ExploreSimgr["Explore Paths"]
        SetFind["Set Find Address"]
        SetAvoid["Set Avoid Address"]
    end
    
    subgraph "Object Containers"
        CurrentState["current_state <br> ObjectContainer"]
        CurrentSimgr["current_simgr <br> ObjectContainer"]
        StatesList["instance.states <br> List"]
        SimgrsList["instance.simgrs <br> List"]
    end
    
    subgraph "Background Jobs"
        StepJob["SimgrStepJob"]
        ExploreJob["SimgrExploreJob"]
    end
    
    subgraph "UI Updates"
        PathTreeUpdate["Update Path Tree"]
        StashesUpdate["Update Stashes Display"]
        StateInspUpdate["Update State Inspector"]
    end
    
    CreateState --> |"NewState Dialog"| StatesList
    StatesList --> CurrentState
    
    CreateSimgr --> SimgrsList
    SimgrsList --> CurrentSimgr
    
    StepSimgr --> |"JobManager"| StepJob
    ExploreSimgr --> |"JobManager"| ExploreJob
    
    SetFind --> ExploreJob
    SetAvoid --> ExploreJob
    
    StepJob --> CurrentSimgr
    ExploreJob --> CurrentSimgr
    
    CurrentSimgr --> PathTreeUpdate
    CurrentSimgr --> StashesUpdate
    
    CurrentState --> StateInspUpdate
    
    class CurrentState,CurrentSimgr,StepJob,ExploreJob important
```

Sources: [angrmanagement/ui/views/symexec_view.py:19-154](), [angrmanagement/ui/widgets/qsimulation_managers.py:246-286]()

## Creating Symbolic States

Symbolic states are the foundation of symbolic execution in angr. These states represent the program at a particular point of execution, including register values, memory contents, and constraints.

### State Creation Dialog

The state creation dialog allows users to configure a new symbolic state with various options:

- **Name**: A unique identifier for the state
- **Address**: Starting address for execution
- **Template**: Type of state to create (blank, call, entry, full-init)
- **Base state**: Optionally use an existing state as a template
- **Mode**: Execution mode (symbolic, static, fastpath, tracing)
- **Options**: Fine-grained configuration of execution features

The dialog can be accessed from:
- The States view context menu
- The Disassembly view context menu (right-click on an instruction)

```mermaid
flowchart TD
    NewState["NewState Dialog"] --> Templates["State Templates"]
    Templates --> Blank["Blank State <br> Empty Starting Point"]
    Templates --> Call["Call State <br> Function Call Setup"]
    Templates --> Entry["Entry State <br> Program Entry Point"]
    Templates --> Full["Full-init State <br> Complete Program State"]
    
    NewState --> Options["State Options"]
    Options --> SymbolicMode["Symbolic Mode <br> Full Symbolic Execution"]
    Options --> StaticMode["Static Mode <br> Static Analysis"]
    Options --> FastPath["FastPath Mode <br> Optimized Execution"]
    Options --> Tracing["Tracing Mode <br> Trace Execution"]
    
    NewState --> AdvancedConfig["Advanced Configuration"]
    AdvancedConfig --> EnvConfig["Environment Variables"]
    AdvancedConfig --> FSMount["Filesystem Mounts"]
    AdvancedConfig --> SocketConfig["Socket Configuration"]
    
    NewState --> |"Creates"| State["SimState <br> With StateMetadata"]
    
    State --> |"Added to"| StatesList["instance.states"]
    State --> |"Optional"| NewSimgr["New Simulation Manager"]
```

Sources: [angrmanagement/ui/dialogs/new_state.py:62-462]()

### State Metadata

Each state in angr-management maintains GUI-specific metadata using a custom state plugin:

```
StateMetadata:
- name: The state's display name
- base_name: Name of the base state (if derived)
- is_original: Whether this is the original instantiation
- is_base: Whether this state was created as a base state
```

This metadata is used throughout the UI to display state information and show relationships between states.

Sources: [angrmanagement/ui/dialogs/new_state.py:34-55]()

### States View

The States view provides a table of all available states in the current instance:

| Column | Description |
|--------|-------------|
| Name | State's unique identifier |
| Address | Current execution address |
| Changed | Whether state has been modified |
| Base State | Name of the parent state |
| Mode | Execution mode |
| Options | Enabled/disabled options |

The States view allows operations like:
- Creating new states
- Duplicating states
- Deleting states
- Creating simulation managers from states

Sources: [angrmanagement/ui/views/states_view.py:17-54](), [angrmanagement/ui/widgets/qstate_table.py:65-192]()

## Working with Simulation Managers

Simulation managers (simgrs) are containers that manage collections of states. They provide methods for advancing states through program execution and organizing them into "stashes" based on their status.

### Creating Simulation Managers

Simulation managers can be created from:
- The States view context menu by selecting a state
- Within the New State dialog by enabling the "Create simulation manager" option

Each simulation manager is given a unique name and holds references to its states sorted into stashes.

### Simulation Manager Controls

The QSimulationManagers widget provides controls for managing and executing simulation managers:

```mermaid
flowchart TD
    SimMgrControls["QSimulationManagers <br> Simulation Manager Controls"]
    
    SimMgrControls --> StepButtons["Execution Controls"]
    StepButtons --> StepActive["Step Actives <br> Advance Active States"]
    StepButtons --> StepUntilBranch["Step Until Branch <br> Run Until Path Split"]
    StepButtons --> Explore["Explore <br> Run With Find/Avoid"]
    
    SimMgrControls --> Tabs["Configuration Tabs"]
    Tabs --> GeneralTab["General Tab <br> Manager Selection"]
    Tabs --> SettingsTab["Settings Tab <br> Execution Settings"]
    Tabs --> AvoidsTab["Avoids Tab <br> Avoid Addresses"]
    Tabs --> FindsTab["Finds Tab <br> Find Addresses"]
    
    SimMgrControls --> |"Executes"| Jobs["Background Jobs"]
    Jobs --> StepJob["SimgrStepJob <br> Single-step Execution"]
    Jobs --> ExploreJob["SimgrExploreJob <br> Path Exploration"]
    
    SimMgrControls --> |"Displays"| SimMgrViewer["QSimulationManagerViewer <br> Stash Contents"]
```

Sources: [angrmanagement/ui/widgets/qsimulation_managers.py:31-381]()

### Step and Explore Operations

The main operations for simulation managers are:

1. **Step**: Execute one step of the program for all active states
   - Regular step advances each state by a single instruction
   - Step until branch runs until paths diverge

2. **Explore**: Run execution to find specific targets
   - Find addresses: Target addresses to reach
   - Avoid addresses: Addresses to avoid during execution
   - Uses angr.exploration_techniques.Explorer under the hood

Both operations run as background jobs to keep the UI responsive during execution.

Sources: [angrmanagement/ui/widgets/qsimulation_managers.py:246-286]()

## Path Exploration

Path exploration allows users to guide symbolic execution toward specific program locations while avoiding others.

### Finding and Avoiding Addresses

Find and avoid addresses direct the symbolic execution engine:

- **Find addresses**: Target addresses to reach during exploration
- **Avoid addresses**: Addresses to avoid (execution paths encountering these will be moved to the 'avoided' stash)

These can be set through:
- The Simulation Managers widget's "Finds" and "Avoids" tabs
- Right-clicking on instructions in the Disassembly view
- Importing lists of addresses

```mermaid
flowchart TD
    AddFindAvoid["Add Find/Avoid Address"] --> Sources["Sources"]
    
    Sources --> DisasmContextMenu["Disassembly Context Menu"]
    Sources --> SymexecView["Symexec View Tabs"]
    Sources --> ImportLists["Import Address Lists"]
    
    AddFindAvoid --> Used["Used In"]
    Used --> ExploreJob["SimgrExploreJob"]
    Used --> PathAnnotation["Disassembly Annotations"]
    
    ExploreJob --> |"Uses angr <br> Explorer technique"| PathResults["Execution Results"]
    PathResults --> FoundStash["'found' Stash <br> States reaching targets"]
    PathResults --> AvoidedStash["'avoided' Stash <br> States hitting avoid targets"]
```

Sources: [angrmanagement/ui/widgets/qsimulation_managers.py:82-106](), [angrmanagement/ui/menus/disasm_insn_context_menu.py:45-75]()

### Path Tree Visualization

The QPathTree widget visualizes execution paths from a simulation manager:

- Shows states as nodes in a graph
- Displays branches where execution paths diverge
- Allows selection of states for inspection
- Updates in real-time as execution progresses

The path tree is central to understanding how program execution evolves during symbolic analysis.

## State Inspection

The State Inspector allows detailed examination of state contents:

- Register values and flags
- Memory contents
- Symbolic variables and constraints
- File descriptors and OS resources

### Integration with Console View

Selected states can be pushed to the Console view (iPython) for programmatic inspection:

```python
# Example of what's available in Console after selecting a state
state  # The currently selected state object
```

This allows advanced users to perform custom analysis and manipulations.

Sources: [angrmanagement/ui/views/symexec_view.py:62-72]()

## Integration with Disassembly

The symbolic execution system integrates closely with the disassembly view.

### Context Menu Integration

The disassembly view's context menu provides options to:

- Execute instructions symbolically (creates a new state)
- Set addresses as find targets
- Set addresses as avoid targets

```mermaid
flowchart TD
    DisasmView["DisassemblyView <br> Code Visualization"] --> RightClick["Right-Click on Instruction"]
    
    RightClick --> MenuOptions["Context Menu Options"]
    MenuOptions --> ExecSym["Execute symbolically..."]
    MenuOptions --> Avoid["Avoid in execution"]
    MenuOptions --> Find["Find in execution"]
    
    ExecSym --> NewStateDialog["NewState Dialog"]
    NewStateDialog --> |"Creates"| State["New SimState"]
    
    Avoid --> |"Adds to"| AvoidList["Avoid Addresses List"]
    Find --> |"Adds to"| FindList["Find Addresses List"]
    
    State --> |"Can create"| Simgr["New Simulation Manager"]
    
    AvoidList --> |"Used by"| ExploreJob["SimgrExploreJob"]
    FindList --> |"Used by"| ExploreJob
```

Sources: [angrmanagement/ui/menus/disasm_insn_context_menu.py:16-112]()

### Switching Between Views

Users can seamlessly switch between symbolic execution and disassembly:

- From symexec to disassembly: Jump to the address of the selected state
- From disassembly to symexec: Start symbolic execution from the selected instruction

This integration provides a comprehensive environment for understanding program behavior both statically and symbolically.

Sources: [angrmanagement/ui/views/symexec_view.py:90-153]()

## Advanced Features

### Execution Modes and Options

angr-management provides access to angr's execution modes and options:

| Mode | Purpose |
|------|---------|
| Symbolic | Full symbolic execution with constraint solving |
| Static | Static analysis mode with simplified modeling |
| FastPath | Optimized execution for concrete execution |
| Tracing | Mode optimized for concrete trace replaying |

Additionally, fine-grained options allow enabling/disabling specific features like:
- Symbolic memory addressing
- Symbolic jump resolution
- Lazy solving
- Many other analysis features

Sources: [angrmanagement/ui/dialogs/new_state.py:297-303]()

### Setting Environment and Filesystem

For more realistic program execution, users can configure:

- Command-line arguments
- Environment variables
- Filesystem mounts
- Socket configurations

These options help model the program's expected execution environment more accurately.

Sources: [angrmanagement/ui/dialogs/new_state.py:216-289]()

---

# Page: String Analysis

# String Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/ui/dialogs/xref.py](angrmanagement/ui/dialogs/xref.py)
- [angrmanagement/ui/views/strings_view.py](angrmanagement/ui/views/strings_view.py)
- [angrmanagement/ui/widgets/qstring_table.py](angrmanagement/ui/widgets/qstring_table.py)
- [angrmanagement/ui/widgets/qxref_viewer.py](angrmanagement/ui/widgets/qxref_viewer.py)
- [angrmanagement/utils/__init__.py](angrmanagement/utils/__init__.py)

</details>



## Overview

The String Analysis system in angr-management provides functionality for discovering, displaying, and analyzing string data within binary files. This system helps users identify string literals, examine their content, and find references to these strings throughout the program.

Unlike other analysis tools that might only focus on plaintext ASCII strings, angr-management's string analysis leverages angr's Control Flow Graph (CFG) analysis to identify various string types, including Unicode strings and strings referenced through pointers.

Sources: [angrmanagement/ui/views/strings_view.py:1-123](), [angrmanagement/ui/widgets/qstring_table.py:1-284]()

## System Architecture

The string analysis functionality is implemented through several interconnected components that work with angr's memory data analysis capabilities.

```mermaid
graph TD
    subgraph "User Interface"
        StringsView["StringsView<br>(Main UI Panel)"]
        QStringTable["QStringTable<br>(String Display Widget)"]
        QStringModel["QStringModel<br>(Data Model)"]
        XRefDialog["XRefDialog<br>(Cross-References)"]
    end

    subgraph "Data Sources"
        CFG["CFG<br>(Control Flow Graph)"]
        MemData["Memory Data<br>(String Content)"]
        XRefs["XRefs Manager<br>(Cross-References)"]
    end

    subgraph "Utilities"
        StringUtils["String Utilities<br>(Formatting/Processing)"]
    end

    StringsView --> QStringTable
    QStringTable --> QStringModel
    QStringTable --> XRefDialog
    QStringModel --> CFG
    QStringModel --> MemData
    XRefDialog --> XRefs
    StringUtils --> QStringModel
```

Sources: [angrmanagement/ui/views/strings_view.py:22-123](), [angrmanagement/ui/widgets/qstring_table.py:21-164](), [angrmanagement/ui/widgets/qstring_table.py:166-284]()

## Data Sources

String analysis in angr-management works with two primary data sources:

1. **Memory Data from CFG**: The Control Flow Graph analysis in angr identifies regions of memory that appear to contain string data.
   
2. **Cross-References (XRefs)**: The XRefs system tracks all references to memory addresses, allowing the tool to show where strings are used.

### String Data Types

The system recognizes multiple types of string data:

| Data Type | Description | Recognition Method |
|-----------|-------------|-------------------|
| Direct Strings | Standard null-terminated strings | Identified by CFG analysis as memory data with `sort = "string"` |
| Unicode Strings | Wide character strings | Identified as memory data with `sort = "unicode_string"` |
| Pointer Arrays | Pointers to string data | Identified as memory data with `sort = "pointer-array"` pointing to string data |

Sources: [angrmanagement/utils/__init__.py:168-200](), [angrmanagement/ui/widgets/qstring_table.py:147-150]()

## String Analysis UI Components

### StringsView

The `StringsView` is the main interface panel for string analysis, providing:

1. Function filtering (to show strings used by specific functions)
2. String content filtering with regex support
3. A table display of all discovered strings
4. Integration with disassembly view for navigation

```mermaid
classDiagram
    class StringsView {
        +QFunctionComboBox _function_list
        +QLineEdit _filter_string
        +QCheckBox _regex_checkbox
        +QStringTable _string_table
        +Function _selected_function
        +reload()
        +select_function(function)
        +_on_string_selected(s)
    }
    
    class QStringTable {
        +QStringModel _model
        +QSortFilterProxyModel _proxy
        +cfg
        +xrefs
        +function
        +filter_string
    }
    
    StringsView --> QStringTable : contains
    StringsView --> QFunctionComboBox : contains
```

Sources: [angrmanagement/ui/views/strings_view.py:22-123]()

### QStringTable

The `QStringTable` widget displays string data in a tabular format with the following columns:

1. Address - Memory location of the string
2. Size (Bytes) - Size of the string data in memory
3. Length - Character length of the string
4. String - The actual string content (filtered for display)

The table provides features like:
- Sorting by any column
- Filtering by string content
- Navigation to string addresses
- Cross-reference lookup (via 'X' key)

Sources: [angrmanagement/ui/widgets/qstring_table.py:166-284]()

### String Data Model

The `QStringModel` class serves as the data model for the string table, responsible for:

1. Retrieving string data from the CFG
2. Filtering strings by function when required
3. Providing formatted string data for display
4. Supporting sorting and filtering operations

Sources: [angrmanagement/ui/widgets/qstring_table.py:21-164]()

## Cross-Reference Functionality

The string analysis system integrates with angr-management's cross-reference (XRef) system to show where strings are used in the code.

```mermaid
graph TD
    subgraph "String Cross-Reference Flow"
        StringSelect["Select String in Table"]
        PressX["Press 'X' Key"]
        XRefDialog["XRef Dialog Opens"]
        XRefTable["XRef Table Shows References"]
        JumpTo["Double-click to Jump to Reference"]
    end
    
    StringSelect --> PressX
    PressX --> XRefDialog
    XRefDialog --> XRefTable
    XRefTable --> JumpTo
```

### XRef Dialog

When viewing cross-references for a string:

1. The dialog shows all locations where the string is referenced
2. For each reference, it displays:
   - Direction (relative to current position)
   - Type of reference
   - Location (address and function name)
   - Instruction text that references the string
3. Double-clicking a reference jumps to that location in the disassembly view

Sources: [angrmanagement/ui/dialogs/xref.py:1-96](), [angrmanagement/ui/widgets/qxref_viewer.py:193-258]()

## String Analysis Implementation Details

### String Discovery

Strings are discovered through angr's CFG analysis, which identifies memory regions containing string data. For each memory address, the system determines:

1. If it contains a direct string
2. If it contains a pointer to a string
3. The size and content of the string

The string data is stored in the CFG's `memory_data` dictionary, keyed by address.

Sources: [angrmanagement/utils/__init__.py:168-200](), [angrmanagement/utils/__init__.py:236-262]()

### String Display Processing

Before displaying strings in the UI, they undergo processing to:

1. Handle unprintable characters (replacing with escape sequences)
2. Truncate long strings for better display
3. Format with quotes to indicate string literals

Example of string processing:
```python
# Converts unprintable characters to escape sequences
# e.g. "\n" becomes "\\n", character 0x01 becomes "\x01"
def filter_string_for_display(s):
    output = ""
    for ch in s.replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t"):
        char = ord(ch)
        if not is_printable(char):
            ch = f"\\x{char:02x}"
        output += ch
    return output
```

Sources: [angrmanagement/utils/__init__.py:222-233]()

### Function-Specific String Filtering

The string analysis system can filter strings to show only those referenced by a specific function:

1. The user selects a function from the dropdown
2. The system uses cross-references (XRefs) to determine which strings are referenced by the function
3. Only those strings are displayed in the table

Sources: [angrmanagement/ui/views/strings_view.py:54-62](), [angrmanagement/ui/widgets/qstring_table.py:73-86]()

### String Content Filtering

Users can search for specific strings using:

1. Simple wildcard search (default)
2. Regular expression search (when the "Regex" checkbox is selected)

The filter is applied to the string content column, allowing users to quickly find strings containing specific patterns.

Sources: [angrmanagement/ui/views/strings_view.py:81-90](), [angrmanagement/ui/widgets/qstring_table.py:229-236]()

## Integration with Other Views

The string analysis system integrates with other views in angr-management:

1. **Disassembly View**: Clicking a string jumps to its address in the disassembly view
2. **XRef System**: Allows finding all code locations that reference a string
3. **Function View**: Can filter strings to only those used by a specific function

This integration allows users to quickly understand how strings are used throughout the binary, aiding in reverse engineering and program understanding tasks.

Sources: [angrmanagement/ui/views/strings_view.py:64-79]()

---

# Page: Trace Analysis

# Trace Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/plugins/trace_viewer/multi_trace.py](angrmanagement/plugins/trace_viewer/multi_trace.py)
- [angrmanagement/plugins/trace_viewer/qtrace_viewer.py](angrmanagement/plugins/trace_viewer/qtrace_viewer.py)
- [angrmanagement/plugins/trace_viewer/trace_plugin.py](angrmanagement/plugins/trace_viewer/trace_plugin.py)
- [angrmanagement/plugins/trace_viewer/trace_statistics.py](angrmanagement/plugins/trace_viewer/trace_statistics.py)

</details>



## Purpose and Overview

This document details the Trace Analysis subsystem, which allows users to visualize and analyze execution traces within angr-management. Execution traces represent the paths a program took during runtime, captured as sequences of basic block addresses. The Trace Analysis system enables users to:

- Load and visualize execution traces
- Analyze code coverage and execution patterns
- Compare multiple traces using heatmaps
- Navigate through traces while syncing with disassembly and other views
- Support for AFL (American Fuzzy Lop) bitmap trace formats

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:26-45](), [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:28-32]()

## Architecture Overview

The Trace Analysis subsystem is implemented as a plugin for angr-management and consists of several key components:

```mermaid
graph TD
    subgraph "Trace Analysis System"
        TV["TraceViewer Plugin"] --> QTV["QTraceViewer"]
        TV --> MT["MultiTrace"]
        TV --> TS["TraceStatistics"]
        MT --> TS
        QTV --> TS
    end

    subgraph "angr-management"
        WS["Workspace"]
        DV["DisassemblyView"]
        FV["FunctionsView"]
    end

    TV --> WS
    QTV --> DV
    TS --> FV

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class TV,QTV,MT,TS component;
```

**Trace Analysis Components**

| Component | Purpose |
|-----------|---------|
| **TraceViewer** | Main plugin class that integrates with angr-management, registers object containers, and provides menu options for loading traces |
| **QTraceViewer** | UI component that visualizes trace execution in a timeline view and provides navigation controls |
| **MultiTrace** | Manages collections of traces for comparison and heatmap generation |
| **TraceStatistics** | Processes a single trace, maps addresses, and provides analysis functions |

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:26-45](), [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:28-45](), [angrmanagement/plugins/trace_viewer/multi_trace.py:14-25](), [angrmanagement/plugins/trace_viewer/trace_statistics.py:51-87]()

## Data Model and Integration

```mermaid
classDiagram
    class TraceViewer {
        -_viewers: list
        +trace: ObjectContainer
        +multi_trace: ObjectContainer
        +color_block(addr)
        +color_func(func)
        +draw_insn(qinsn, painter)
        +add_trace(trace_path, base_addr)
    }
    
    class TraceStatistics {
        -bbl_addrs: list
        -id: string
        -input_id: string
        -trace_func: list
        -mapped_trace: list
        +get_positions(addr)
        +get_mark_color(addr, i)
        +get_func_color(func_name)
    }
    
    class MultiTrace {
        -_traces: dict
        -_traces_summary: list
        -function_info: dict
        -addr_color_map: dict
        +add_trace(trace, base_addr)
        +get_hit_miss_color(addr)
        +get_coverage(func)
        +reload_heatmap(targets)
    }
    
    class QTraceViewer {
        -traceView: QGraphicsView
        -traceScene: QGraphicsScene
        -listView: QTableWidget
        -multiTraceList: QTableWidget
        +jump_next_insn()
        +jump_prev_insn()
    }
    
    TraceViewer --> TraceStatistics : contains
    TraceViewer --> MultiTrace : contains
    TraceViewer --> QTraceViewer : creates
    MultiTrace --> TraceStatistics : creates and manages
```

The Trace Analysis system is integrated with angr-management through object containers registered in the main instance:

1. `trace` - Contains the current trace statistics and analysis (TraceStatistics object)
2. `multi_trace` - Contains multiple traces for comparison (MultiTrace object)

When a trace is loaded or updated, the system updates the disassembly view to highlight blocks and instructions that were executed in the trace.

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:30-35](), [angrmanagement/plugins/trace_viewer/trace_plugin.py:52-58]()

## Loading and Managing Traces

The Trace Analysis system supports loading traces in several formats:

1. **JSON Traces** - Containing basic block addresses and optional metadata
2. **AFL Bitmaps** - Coverage information from AFL fuzzing
3. **Remote Traces** - Loading traces from URLs

### Trace Loading Process

```mermaid
sequenceDiagram
    participant User
    participant TV as TraceViewer
    participant MT as MultiTrace
    participant TS as TraceStatistics
    
    User->>TV: Click "Open/Add trace..."
    TV->>User: Show file dialog
    User->>TV: Select trace file
    TV->>User: Request base address
    User->>TV: Provide base address
    TV->>TV: _open_trace()
    TV->>MT: add_trace(trace, base_addr)
    MT->>TS: Create TraceStatistics
    TS->>TS: _statistics() process trace
    TS-->>MT: Return processed trace
    MT-->>TV: Update trace container
    TV->>TV: _on_trace_updated()
    TV->>DisassemblyView: redraw_current_graph()
    TV->>FunctionsView: refresh()
```

When loading a trace, the user needs to specify the base address, which is the runtime memory address where the binary was loaded when the trace was captured. This is necessary for correct address mapping between the trace and the static analysis.

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:247-263](), [angrmanagement/plugins/trace_viewer/trace_plugin.py:402-407](), [angrmanagement/plugins/trace_viewer/trace_statistics.py:190-236]()

## Trace Visualization

The Trace Analysis system provides several visualization methods for execution traces:

### Timeline View

The main visualization component is a timeline displaying the execution sequence. Each row in the timeline represents a basic block execution, and blocks are color-coded by function. A gradient legend helps navigate through the trace chronologically.

The timeline view is implemented in the `QTraceViewer` class and features:

- Function annotations showing where execution transitioned between functions
- Color gradient to represent execution progress
- Selection markers to highlight the current position in the trace

### Disassembly Integration

The Trace Analysis plugin integrates with the Disassembly view to highlight basic blocks that were executed in the trace:

- Blocks appear with a background color indicating whether they were hit
- When viewing multiple traces, colors indicate hit frequency
- Functions in the function table are color-coded based on coverage

Sources: [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:111-153](), [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:428-452](), [angrmanagement/plugins/trace_viewer/trace_plugin.py:111-126](), [angrmanagement/plugins/trace_viewer/trace_plugin.py:182-210]()

## Multiple Trace Analysis

The Trace Analysis system supports analyzing multiple traces simultaneously:

```mermaid
flowchart TD
    subgraph "MultiTrace Management"
        L["Load Multiple Traces"] --> M["MultiTrace Object"]
        M --> ST["Store Individual TraceStatistics"]
        M --> CA["Calculate Aggregate Coverage"]
        M --> HM["Generate Heatmap"]
    end
    
    subgraph "Visualization"
        HM --> CV["Color Blocks in Disassembly View"]
        HM --> CF["Color Functions in Function Table"]
        ST --> TL["Populate Trace List"]
        TL --> TS["Select Traces for Heatmap"]
    end
    
    TS --> HM
```

The MultiTrace feature allows users to:

1. Load multiple traces into a single analysis session
2. Switch between individual traces for detailed inspection
3. Generate heatmaps showing execution frequency across traces
4. Visualize code coverage at both block and function levels

Sources: [angrmanagement/plugins/trace_viewer/multi_trace.py:25-45](), [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:253-284]()

## Navigating Traces

The Trace Analysis system provides several navigation methods:

1. **Timeline Navigation** - Click on the timeline to jump to a specific point in the trace
2. **Keyboard Navigation** - Use Shift+Arrow keys to move forward and backward in the trace
3. **Trace Selection** - Select from a list of loaded traces to switch between them

When navigating through a trace, the system automatically:
- Updates the disassembly view to show the current basic block
- Scrolls the timeline to the current position
- Highlights the current instruction in the disassembly

Sources: [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:348-377](), [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:381-393]()

## Address Mapping and Relocation

One key challenge in trace analysis is mapping addresses from the runtime trace to the static analysis. The system handles this through several mechanisms:

1. **Base Address Adjustment** - Applies an offset between runtime and analysis addresses
2. **Object Mapping** - For traces with multiple loaded objects (libraries), maps each address according to its object's base address
3. **Position Tracking** - Maintains index positions of each address in the trace for efficient navigation

This mapping process occurs during trace loading and is critical for correctly visualizing the trace in the context of the static analysis.

Sources: [angrmanagement/plugins/trace_viewer/trace_statistics.py:158-188](), [angrmanagement/plugins/trace_viewer/trace_statistics.py:90-122]()

## AFL Bitmap Support

The Trace Analysis system includes special support for AFL fuzzing bitmap files:

```mermaid
flowchart TD
    subgraph "AFL Bitmap Processing"
        LB["Load Bitmap File"] --> BR["Parse Raw Binary Data"]
        BR --> BM["Create AFLQemuBitmap Object"]
        BM --> CM["Generate Coverage Map"]
    end
    
    subgraph "Visualization"
        CM --> CB["Color Blocks in Disassembly"]
        CM --> CF["Color Functions in Function Table"]
    end
```

AFL bitmaps provide coverage information in a compact format. The Trace Analysis system can:

1. Load AFL bitmap files directly
2. Map the bitmap to code locations in the binary
3. Visualize coverage information in both the disassembly and function views
4. Support inverted bitmaps for differential analysis

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:260-313]()

## Use Cases

The Trace Analysis system is valuable for several reverse engineering and analysis tasks:

| Use Case | Description |
|----------|-------------|
| **Coverage Analysis** | Identify code paths that have been executed during testing or fuzzing |
| **Behavior Analysis** | Understand program behavior by following execution paths |
| **Vulnerability Research** | Identify interesting paths that might lead to vulnerabilities |
| **Comparative Analysis** | Compare multiple execution traces to identify differences in behavior |
| **Fuzzing Support** | Analyze and visualize results from fuzzing campaigns |

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:14-25](), [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:29-32]()

## Trace Format Requirements

The Trace Analysis system expects JSON traces to follow a specific format:

```json
{
  "id": "trace_identifier",
  "bb_addrs": [0x400100, 0x400120, 0x400130, ...],
  "syscalls": [...],
  "created_at": "timestamp",
  "input_id": "input_identifier",
  "complete": true,
  "map": {
    "binary_name": 0x400000,
    "library.so": 0x7f0000000000
  }
}
```

The `bb_addrs` field is required and contains an ordered list of basic block addresses that were executed. The `map` field is optional but recommended for traces from programs with multiple loaded objects.

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:367-396](), [angrmanagement/plugins/trace_viewer/trace_statistics.py:58-70]()

---

# Page: Analysis Options

# Analysis Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/analysis_options.py](angrmanagement/data/analysis_options.py)
- [angrmanagement/data/jobs/__init__.py](angrmanagement/data/jobs/__init__.py)
- [angrmanagement/data/jobs/deobfuscation.py](angrmanagement/data/jobs/deobfuscation.py)
- [angrmanagement/ui/dialogs/analysis_options.py](angrmanagement/ui/dialogs/analysis_options.py)
- [angrmanagement/ui/toolbars/nav_toolbar.py](angrmanagement/ui/toolbars/nav_toolbar.py)

</details>



The Analysis Options system in angr-management provides a flexible framework for configuring and executing various binary analysis tasks. This system bridges the gap between the user interface and angr's powerful analysis capabilities, allowing users to customize analysis behavior through a graphical interface instead of writing code directly.

For information about running specific analyses from the command line, see [Binary Loading](#4.1).

Sources: [angrmanagement/data/analysis_options.py:1-339]()

## System Architecture Overview

The Analysis Options system connects user configuration with analysis execution through several key components:

```mermaid
flowchart TD
    User["User"] -->|interacts with| OptionsDialog["AnalysisOptionsDialog"]
    OptionsDialog -->|configures| AnalysisConfig["AnalysisConfiguration objects"]
    AnalysisConfig -->|generates| AnalysisJobs["Analysis Jobs"]
    AnalysisJobs -->|executed by| JobManager["Job Manager"]
    JobManager -->|updates| Instance["Instance"]
    Instance -->|reflects in| UI["User Interface Views"]
```

The system consists of:
1. **Configuration Classes**: Hierarchical classes that define analyses and their options
2. **UI Dialog**: Interface for selecting and configuring analyses
3. **Job Generation**: Mechanism to create analysis jobs based on user selections

Sources: [angrmanagement/data/analysis_options.py:24-339](), [angrmanagement/ui/dialogs/analysis_options.py:69-194]()

## Configuration Class Hierarchy

Analysis options are structured through a hierarchy of classes that represent analyses and their configurable parameters:

```mermaid
classDiagram
    class AnalysesConfiguration {
        +analyses: Sequence[AnalysisConfiguration]
        +instance: Instance
        +by_name(name): AnalysisConfiguration
    }
    
    class AnalysisConfiguration {
        +instance: Instance
        +enabled: bool
        +name: str
        +display_name: str
        +description: str
        +options: Mapping[str, AnalysisOption]
        +to_dict(): dict
        +update_dict(out: dict): None
    }
    
    class AnalysisOption {
        +name: str
        +display_name: str
        +tooltip: str
        +update_dict(out: dict): None
    }
    
    class PrimitiveAnalysisOption {
        +default: Any
        +value: Any
    }
    
    class BoolAnalysisOption {
        +value: bool
    }
    
    class StringAnalysisOption {
        +value: str
        +enabled: bool
    }
    
    class IntAnalysisOption {
        +value: int
        +minimum_value: int
        +maximum_value: int
    }
    
    class ChoiceAnalysisOption {
        +value: Any
        +choices: Mapping[Any, str]
    }
    
    AnalysesConfiguration --> "1..*" AnalysisConfiguration
    AnalysisConfiguration --> "0..*" AnalysisOption
    AnalysisOption <|-- PrimitiveAnalysisOption
    PrimitiveAnalysisOption <|-- BoolAnalysisOption
    PrimitiveAnalysisOption <|-- StringAnalysisOption
    PrimitiveAnalysisOption <|-- IntAnalysisOption
    PrimitiveAnalysisOption <|-- ChoiceAnalysisOption
    
    class CFGAnalysisConfiguration {
        +name: "cfg"
        +display_name: "Control-Flow Graph Recovery"
    }
    
    class FlirtAnalysisConfiguration {
        +name: "flirt"
        +display_name: "Function Signature Matching"
    }
    
    class CodeTaggingConfiguration {
        +name: "code_tagging"
        +display_name: "Tag Functions Based on Syntactic Features"
    }
    
    class VariableRecoveryConfiguration {
        +name: "varec"
        +display_name: "Recover Variables on All Functions"
    }
    
    class APIDeobfuscationConfiguration {
        +name: "api_deobfuscation"
        +display_name: "Deobfuscate API usage"
    }
    
    AnalysisConfiguration <|-- CFGAnalysisConfiguration
    AnalysisConfiguration <|-- FlirtAnalysisConfiguration
    AnalysisConfiguration <|-- CodeTaggingConfiguration
    AnalysisConfiguration <|-- VariableRecoveryConfiguration
    AnalysisConfiguration <|-- APIDeobfuscationConfiguration
```

The key classes are:

- **AnalysesConfiguration**: Container for multiple analysis configurations
- **AnalysisConfiguration**: Base class for a specific analysis configuration
- **AnalysisOption**: Base class for configurable parameters within an analysis

Sources: [angrmanagement/data/analysis_options.py:24-84]()

## Option Types

The system provides several types of configurable options:

| Option Type | Description | Implementation |
|-------------|-------------|----------------|
| BoolAnalysisOption | Boolean toggle (true/false) | [angrmanagement/data/analysis_options.py:118-125]() |
| StringAnalysisOption | Text input field | [angrmanagement/data/analysis_options.py:127-138]() |
| IntAnalysisOption | Integer with optional min/max bounds | [angrmanagement/data/analysis_options.py:140-157]() |
| ChoiceAnalysisOption | Selection from predefined choices | [angrmanagement/data/analysis_options.py:159-169]() |

Each option has:
- A name (internal identifier)
- A display name (shown in the UI)
- A tooltip (help text)
- A default value

Sources: [angrmanagement/data/analysis_options.py:85-169]()

## Available Analyses

angr-management provides several built-in analyses that can be configured through the Analysis Options system:

### Control-Flow Graph (CFG) Recovery

Performs control flow graph recovery, which is fundamental for most other analyses.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| resolve_indirect_jumps | Boolean | True | Attempt to resolve indirect jumps |
| data_references | Boolean | True | Collect cross-references and guess data types |
| cross_references | Boolean | False | Perform deep analysis on cross-references (slow) |
| skip_unmapped_addrs | Boolean | True | Skip unmapped addresses |
| exclude_sparse_regions | Boolean | True | Exclude regions with sparse code |
| explicit_analysis_starts | Boolean | False | Exclude non-explicit functions for analysis |
| scanning_mode | Choice | SmartScan | Scanning mode: Disabled, SmartScan, or CompleteScan |
| regions | String | "" | Regions for analysis (e.g., "0x400000-0x401000") |
| function_starts | String | "" | Function addresses to start analysis |

Sources: [angrmanagement/data/analysis_options.py:181-227]()

### Function Signature Matching (FLIRT)

Identifies library functions by matching against known signatures.

This analysis has no configurable options in the UI, but is enabled by default.

Sources: [angrmanagement/data/analysis_options.py:230-241]()

### Code Tagging

Tags functions based on syntactic features in assembly code and referenced strings.

This analysis has no configurable options in the UI and is disabled by default.

Sources: [angrmanagement/data/analysis_options.py:244-254]()

### Variable Recovery

Performs variable recovery and calling-convention recovery analysis on functions.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| workers | Integer | System-dependent | Number of parallel workers (0 disables parallelization) |
| skip_signature_matched_functions | Boolean | True | Skip variable recovery for signature-matched functions |

The default worker count is intelligently determined based on:
- Available CPU cores
- Binary size
- Operating system platform

Sources: [angrmanagement/data/analysis_options.py:257-326]()

### API Deobfuscation

Searches for obfuscated API usage patterns and attempts to deobfuscate them.

This analysis has no configurable options in the UI and is disabled by default.

Sources: [angrmanagement/data/analysis_options.py:329-339](), [angrmanagement/data/jobs/deobfuscation.py:1-29]()

## Analysis Options Dialog

The Analysis Options dialog provides the user interface for selecting and configuring analyses:

```mermaid
flowchart TD
    Dialog["AnalysisOptionsDialog"] -->|contains| AnalysisList["QListWidget\n(Available Analyses)"]
    Dialog -->|contains| DescriptionBox["QLabel\n(Analysis Description)"]
    Dialog -->|contains| OptionsTree["QPropertyEditor\n(Analysis Options)"]
    
    AnalysisList -->|"itemSelectionChanged()"| UpdateDetails["_update_item_details()"]
    UpdateDetails -->|updates| DescriptionBox
    UpdateDetails -->|populates| OptionsTree
    
    AnalysisList -->|"itemChanged()"| ToggleEnabled["_on_item_changed()"]
    ToggleEnabled -->|sets| AnalysisEnabled["analysis.enabled = checked"]
    
    Dialog -->|"Run Analysis button"| RunAnalyses["accept() → Return configured analyses"]
```

The dialog includes:
1. A list of available analyses with checkboxes to enable/disable them
2. A description of the selected analysis
3. A property editor for configuring the options of the selected analysis
4. "Run Analysis" and "Cancel" buttons

Sources: [angrmanagement/ui/dialogs/analysis_options.py:69-194]()

### UI Property Mapping

Analysis options are mapped to UI property editor widgets:

| Analysis Option Type | UI Widget Type | Implementation |
|---------------------|----------------|----------------|
| BoolAnalysisOption | BoolPropertyItem | [angrmanagement/ui/dialogs/analysis_options.py:44-45]() |
| IntAnalysisOption | IntPropertyItem | [angrmanagement/ui/dialogs/analysis_options.py:46-54]() |
| ChoiceAnalysisOption | ComboPropertyItem | [angrmanagement/ui/dialogs/analysis_options.py:55-62]() |
| StringAnalysisOption | TextPropertyItem | [angrmanagement/ui/dialogs/analysis_options.py:63-64]() |

Sources: [angrmanagement/ui/dialogs/analysis_options.py:43-66]()

## Analysis Execution Flow

When analyses are configured and executed, the process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Dialog as AnalysisOptionsDialog
    participant AnalysisConfig as Analysis Configurations
    participant Instance
    participant JobManager
    participant Jobs
    
    User->>Dialog: Configure analyses and click "Run Analysis"
    Dialog->>AnalysisConfig: Collect enabled analyses and options
    AnalysisConfig->>Instance: Convert to configuration dictionaries
    Instance->>JobManager: Create and submit jobs
    JobManager->>Jobs: Execute jobs in background
    Jobs-->>Instance: Update with analysis results
    Instance-->>User: UI views reflect analysis results
```

Each enabled analysis generates appropriate jobs:

| Analysis | Job Type | Description |
|----------|----------|-------------|
| CFG | CFGGenerationJob | Generates control flow graph |
| FLIRT | FlirtSignatureRecognitionJob | Identifies library functions |
| Code Tagging | CodeTaggingJob | Tags functions based on features |
| Variable Recovery | VariableRecoveryJob | Recovers variables and calling conventions |
| API Deobfuscation | APIDeobfuscationJob | Deobfuscates API usage patterns |

Sources: [angrmanagement/data/jobs/__init__.py:1-31](), [angrmanagement/data/jobs/deobfuscation.py:1-29]()

## Customizing and Extending

To add a new analysis type to the system:

1. Create a new subclass of `AnalysisConfiguration` in [angrmanagement/data/analysis_options.py]()
2. Define the analysis name, display name, description, and options
3. Implement a corresponding `Job` subclass to execute the analysis
4. Register the analysis to make it available in the UI

Here's an example of the structure for a custom analysis configuration:

```python
class MyCustomAnalysisConfiguration(AnalysisConfiguration):
    def __init__(self, instance):
        super().__init__(instance)
        self.name = "custom_analysis"
        self.display_name = "My Custom Analysis"
        self.description = "Description of what this analysis does."
        self.enabled = False
        self.options = {
            o.name: o
            for o in [
                BoolAnalysisOption("option1", "First Option", False, "Help text for option 1"),
                IntAnalysisOption("option2", "Second Option", 42, "Help text for option 2"),
                # Add more options as needed
            ]
        }
```

And a corresponding job implementation:

```python
class MyCustomAnalysisJob(Job):
    def __init__(self, instance, options, on_finish=None):
        super().__init__("My Custom Analysis", instance, on_finish=on_finish)
        self.options = options
        
    def run(self, ctx):
        # Implement analysis logic here, using self.options for configuration
        pass
```

Sources: [angrmanagement/data/analysis_options.py:24-84](), [angrmanagement/data/jobs/job.py]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly-build.sh](.github/workflows/nightly-build.sh)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/pyinstaller-build.yml](.github/workflows/pyinstaller-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/data/log.py](angrmanagement/data/log.py)
- [angrmanagement/logic/singleton.py](angrmanagement/logic/singleton.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/resources/images/benchmark-icon.png](angrmanagement/resources/images/benchmark-icon.png)
- [angrmanagement/resources/images/error-icon.png](angrmanagement/resources/images/error-icon.png)
- [angrmanagement/resources/images/warning-icon.png](angrmanagement/resources/images/warning-icon.png)
- [angrmanagement/ui/widgets/qblock_code.py](angrmanagement/ui/widgets/qblock_code.py)
- [pyproject.toml](pyproject.toml)

</details>



This developer guide provides essential information for developers who want to contribute to or extend the angr-management codebase. It covers the development environment setup, code organization, building processes, contribution guidelines, and plugin development.

For user-focused documentation on how to use angr-management, see [Overview](#1).

## Development Setup and Structure

### Setting Up Your Development Environment

To begin developing for angr-management, you'll need to set up a proper development environment:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/angr/angr-management.git
   cd angr-management
   ```

2. **Install dependencies**:
   
   For a basic development environment:
   ```bash
   python -m pip install -e .
   ```
   
   For development with testing capabilities:
   ```bash
   python -m pip install -e .[testing]
   ```
   
   For plugin development or building releases:
   ```bash
   python -m pip install -e .[pyinstaller,binharness]
   ```

3. **Configure pre-commit hooks**:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

The project uses several pre-commit hooks to ensure code quality and consistency, including black for formatting, ruff for linting, and various checks for common issues.

Sources: [pyproject.toml:1-154](), [.pre-commit-config.yaml:1-139]()

### Code Organization

The angr-management codebase is organized as follows:

```
angr-management/
├── angrmanagement/         # Main package
│   ├── __init__.py         # Version and initialization
│   ├── config/             # Configuration system
│   ├── data/               # Data models 
│   ├── logic/              # Business logic
│   ├── plugins/            # Plugin system
│   ├── resources/          # UI resources (images, themes)
│   ├── ui/                 # UI components
│   └── utils/              # Utility functions
├── tests/                  # Test suite
├── screenshots/            # Screenshots for documentation
└── pyproject.toml          # Project configuration
```

Core components of the codebase are organized according to their functionality:

- **data/**: Contains the data model classes like `Instance` that wrap angr's analysis objects
- **logic/**: Contains the business logic for operations like disassembly analysis
- **ui/**: Contains the user interface components, views, and widgets
- **plugins/**: Contains built-in plugins and the plugin management system

## Development Architecture

The angr-management application follows a modular architecture that separates concerns between data, presentation, and processing:

### Component Architecture

```mermaid
graph TD
    subgraph "Core System"
        MainApp["MainApp"] --> MainWindow["MainWindow"]
        MainWindow --> Workspace["Workspace"]
        
        Workspace --> Instance["Instance"]
        Workspace --> JobManager["JobManager"]
        Workspace --> ViewManager["ViewManager"]
        Workspace --> PluginManager["PluginManager"]
        
        Instance --> Project["angr.Project"]
        Instance --> KnowledgeBase["KnowledgeBase"]
    end
    
    subgraph "UI Layer"
        ViewManager --> Views["Views"]
        Views --> |"Subclasses"| BaseView["BaseView"]
        BaseView --> |"Examples"| DisassemblyView["DisassemblyView"]
        BaseView --> |"Examples"| CodeView["CodeView"]
        BaseView --> |"Examples"| FunctionsView["FunctionsView"]
    end
    
    subgraph "Background Processing"
        JobManager --> |"Manages"| Job["Job"]
        Job --> |"Examples"| CFGGenerationJob["CFGGenerationJob"]
        Job --> |"Examples"| DecompileFunctionJob["DecompileFunctionJob"]
    end
    
    subgraph "Extension System"
        PluginManager --> |"Manages"| Plugin["BasePlugin"]
        Plugin --> |"Examples"| TraceViewerPlugin["TraceViewerPlugin"]
    end
```

Sources: [angrmanagement/__init__.py:1-15]()

### Observer Pattern

Data flow in angr-management follows an observer pattern where UI components subscribe to changes in the data model:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "UI Component"
    participant Instance as "Instance"
    participant Job as "Background Job"
    
    User->>UI: Requests action
    UI->>Instance: Modifies data
    Instance->>UI: Notifies of change
    UI->>Job: Schedules background task
    Job-->>Instance: Updates data
    Instance-->>UI: Notifies of change
    UI-->>User: Updates display
```

## Building and Packaging

angr-management can be packaged as a standalone application using PyInstaller for distribution to end users without requiring a Python installation.

### Building with PyInstaller

The repository contains a PyInstaller spec file (`angr-management.spec`) that defines how to build the standalone application:

```bash
# Install PyInstaller dependencies
pip install -e .[pyinstaller]

# Build the package
pyinstaller angr-management.spec
```

This creates a standalone application in the `dist/` directory.

Sources: [.github/workflows/nightly-build.sh:1-53](), [.github/workflows/pyinstaller-build.yml:1-146]()

### Automated Builds

The project uses GitHub Actions workflows to automate builds for multiple platforms:

1. **CI Builds**: Run on every pull request and push to master
2. **Nightly Builds**: Run daily to create nightly preview releases
3. **Release Builds**: Manually triggered to create official releases

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Workflow"]
    Push["Push to master"] --> CI
    
    Schedule["Daily Schedule"] --> Nightly["Nightly Build Workflow"]
    Nightly --> Build["Build packages"]
    Build --> Test["Test packages"]
    Test --> Deploy["Deploy to GitHub Releases"]
    
    Manual["Manual Trigger"] --> Release["Release Workflow"]
    Release --> ReleaseBuild["Build packages"]
    ReleaseBuild --> ReleaseTest["Test packages"]
    ReleaseTest --> ReleaseDeploy["Deploy to GitHub Releases"]
```

Sources: [.github/workflows/ci.yml:1-17](), [.github/workflows/nightly-build.yml:1-70](), [.github/workflows/release.yml:1-42]()

## Contributing

The angr-management project follows a structured contribution process to maintain code quality and ensure that changes integrate well with the existing codebase.

### Contribution Workflow

1. **Fork the repository** on GitHub
2. **Create a branch** for your feature or bug fix
3. **Make your changes**, following the code style guidelines
4. **Add tests** for new functionality
5. **Run pre-commit hooks** to ensure code quality
6. **Submit a pull request** to the main repository

### Code Style Guidelines

The project uses automated formatting and linting tools to maintain consistent code style:

- **Black**: For code formatting with a line length of 120 characters
- **Ruff**: For linting with various rules enabled
- **Type Annotations**: Python type hints are used throughout the codebase

Pre-commit hooks enforce these standards automatically when you commit your changes.

Sources: [pyproject.toml:105-143](), [.pre-commit-config.yaml:1-139]()

### Logging and Debugging

angr-management includes a logging system for debugging and diagnostics. This system allows messages from different components to be captured and displayed:

```python
# Example of using the logging system
import logging
logger = logging.getLogger(__name__)
logger.debug("Detailed debugging information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
```

The logs can be viewed in the application console as well as redirected to files for analysis.

Sources: [angrmanagement/data/log.py:1-103]()

## Plugin Development

The plugin system is one of the most powerful ways to extend angr-management. Plugins can add new views, integrate with existing views, add menu items, and implement additional functionality.

### Plugin Architecture

```mermaid
classDiagram
    class BasePlugin {
        +__init__(workspace)
        +setup()
        +teardown()
        +build_menus(category, menus)
        +handle_event(event_type, event)
    }
    
    class PluginDescription {
        +name: str
        +shortname: str
        +version: str
        +description: str
        +author: str
        +entrypoints: list
    }
    
    BasePlugin -- PluginDescription: described by
    
    class PluginManager {
        +load_plugins()
        +discover_plugins()
        +instance_plugin(plugin_cls)
    }
    
    PluginManager -- BasePlugin: manages
    
    class YourPlugin {
        +setup()
        +teardown()
    }
    
    BasePlugin <|-- YourPlugin: extends
```

Sources: [angrmanagement/plugins/plugin_description.py:1-105]()

### Creating a Plugin

To create a plugin for angr-management:

1. **Create a Python package** with the following structure:
   ```
   your_plugin/
   ├── __init__.py       # Plugin initialization
   ├── plugin.py         # Plugin implementation
   └── plugin.toml       # Plugin description
   ```

2. **Implement the plugin class** by subclassing `BasePlugin`:
   ```python
   from angrmanagement.plugins import BasePlugin
   
   class YourPlugin(BasePlugin):
       def __init__(self, workspace):
           super().__init__(workspace)
           # Initialize your plugin
           
       def setup(self):
           # Set up your plugin
           # Register event handlers, create UI components, etc.
           
       def teardown(self):
           # Clean up when the plugin is disabled
           
       def build_menus(self, category, menus):
           # Add menu items to the application
           
       def handle_event(self, event_type, event):
           # Handle events from the application
   ```

3. **Create a plugin.toml description file**:
   ```toml
   [meta]
   plugin_metadata_version = 0
   
   [plugin]
   name = "Your Plugin Name"
   shortname = "your_plugin"
   version = "0.1.0"
   description = "Description of your plugin"
   author = "Your Name"
   entrypoints = ["your_plugin.plugin.YourPlugin"]
   ```

4. **Install your plugin**:
   - For development: Place your plugin in a directory in `PYTHONPATH`
   - For distribution: Package your plugin and install it with pip

Sources: [angrmanagement/plugins/plugin_description.py:1-105]()

### Plugin Integration Points

Plugins can integrate with angr-management in several ways:

1. **Views**: Add new views to display data
2. **Menus**: Add items to the application's menus
3. **Events**: React to events in the application
4. **Data Processing**: Extend the analysis capabilities

Example plugin hooks:

| Hook | Purpose |
|------|---------|
| `setup()` | Initialize the plugin |
| `teardown()` | Clean up resources |
| `build_menus()` | Add menu items |
| `handle_event()` | React to events |
| `on_workspace_initialized()` | Called when workspace is ready |
| `on_binary_loaded()` | Called when a binary is loaded |

## Testing

angr-management uses pytest for testing. The test suite includes unit tests and integration tests to ensure the functionality of the application.

### Running Tests

To run the tests:

```bash
# Install testing dependencies
pip install -e .[testing]

# Run all tests
pytest

# Run tests in parallel
pytest -n auto

# Run specific tests
pytest tests/test_file.py
```

### Writing Tests

When adding new functionality, you should also add tests to ensure it works as expected:

1. **Unit tests**: Test individual components in isolation
2. **Integration tests**: Test interactions between components
3. **UI tests**: Test user interface components

Place your tests in the `tests/` directory, following the existing structure and naming conventions.

### Handling Multiple Processes

angr-management uses multiprocessing for background tasks. When testing code that involves multiple processes, be careful about shared resources and process synchronization:

```python
from angr.utils.mp import Initializer

# Example of multiprocessing-safe code
def function_to_run_in_subprocess(initializer, arg):
    # Initialize the subprocess environment
    initializer.initialize()
    
    # Your code here
    ...
```

Sources: [angrmanagement/logic/singleton.py:1-168]()

## Conclusion

This developer guide provides an overview of the angr-management development process and architecture. For more detailed information about specific components, refer to the source code and comments. The angr-management team welcomes contributions and is available to answer questions about the codebase.

If you encounter issues or have questions, please open an issue on the GitHub repository or join the angr community channels for assistance.

---

# Page: Setup and Structure

# Setup and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/__main__.py](angrmanagement/__main__.py)
- [angrmanagement/data/log.py](angrmanagement/data/log.py)
- [angrmanagement/logic/singleton.py](angrmanagement/logic/singleton.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/resources/images/benchmark-icon.png](angrmanagement/resources/images/benchmark-icon.png)
- [angrmanagement/resources/images/error-icon.png](angrmanagement/resources/images/error-icon.png)
- [angrmanagement/resources/images/warning-icon.png](angrmanagement/resources/images/warning-icon.png)
- [angrmanagement/ui/widgets/qblock_code.py](angrmanagement/ui/widgets/qblock_code.py)
- [pyproject.toml](pyproject.toml)
- [start.py](start.py)

</details>



This document provides an overview of the angr-management codebase organization and development setup. It is intended for developers who want to understand, contribute to, or extend angr-management. For information about building distributable versions, see [Building and Packaging](#5.2), and for information on creating plugins, see [Plugin Development](#5.4).

## Development Environment Setup

To set up a development environment for angr-management, you need to install the required dependencies and configure your development tools.

### Prerequisites

- Python 3.10 or later
- Git

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/angr/angr-management.git
cd angr-management
```

2. Install dependencies:
```bash
pip install -e .
```

For development with extra tools:
```bash
pip install -e ".[testing,docs]"
```

3. Run the application:
```bash
python start.py
```

Alternatively, you can use the entry point script:
```bash
python -m angrmanagement
```

Sources: [start.py:1-10](), [angrmanagement/__main__.py:173-246](), [pyproject.toml:1-154]()

### Development Tools

angr-management uses several tools to maintain code quality:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Black | Code formatting | Line length: 120 |
| Ruff | Linting and style checking | Various rules enabled |
| MyPy | Type checking | Follows PEP 484 |
| pytest | Testing | For test execution |
| pre-commit | Pre-commit hooks | Ensures code quality before commits |

The pre-commit hooks automatically run these tools when you commit changes, helping maintain consistent code quality.

Sources: [.pre-commit-config.yaml:1-97](), [pyproject.toml:105-154]()

## Project Structure

angr-management follows a modular organization with well-defined components.

### Directory Organization

```mermaid
graph TD
    subgraph "Project Root"
        start.py["start.py<br>(Entry Script)"]
        pyproject["pyproject.toml<br>(Project Configuration)"]
        precommit[".pre-commit-config.yaml<br>(Dev Tools Config)"]
        
        subgraph "angrmanagement/"
            init["__init__.py<br>(Version)"]
            main["__main__.py<br>(Main Entry Point)"]
            
            data["data/<br>(Data Models)"]
            logic["logic/<br>(Business Logic)"]
            ui["ui/<br>(User Interface)"]
            plugins["plugins/<br>(Plugin System)"]
            resources["resources/<br>(Static Assets)"]
        end
    end
    
    start.py --> main
    
    data --> logic
    logic --> ui
    ui --> plugins
    plugins --> resources
```

### Key Directories and Files

- **angrmanagement/**: Main package
  - **__init__.py**: Version definition and Qt environment setup
  - **__main__.py**: Application entry point and initialization
  - **data/**: Data models and core objects
    - **instance.py**: Project data management
    - **log.py**: Logging system
  - **logic/**: Business logic
    - **singleton.py**: Singleton pattern implementation
    - **disassembly/**: Disassembly logic
    - **jobs/**: Background task definitions
  - **ui/**: User interface components
    - **main_window.py**: Application main window
    - **widgets/**: Custom UI widgets
    - **views/**: Different view implementations
  - **plugins/**: Plugin system
    - **plugin_description.py**: Plugin metadata parsing
  - **resources/**: Static resources
    - **fonts/**: Font files
    - **images/**: Image files
    - **themes/**: Theme configurations

Sources: [angrmanagement/__init__.py:1-15](), [angrmanagement/__main__.py:1-246](), [angrmanagement/plugins/plugin_description.py:1-105](), [angrmanagement/data/log.py:1-103]()

## Application Initialization Flow

The application follows a structured initialization sequence when started.

### Startup Sequence

```mermaid
sequenceDiagram
    participant main as "__main__.main()"
    participant start as "start_management()"
    participant App as "QApplication"
    participant Splash as "SplashScreen"
    participant Conf as "Conf"
    participant MainWindow as "MainWindow"
    participant Workspace as "Workspace"
    
    main->>start: Call with args
    start->>start: set_app_user_model_id()
    start->>start: set_windows_event_loop_policy()
    start->>App: Create QApplication
    start->>Splash: Create and show splash screen
    start->>Conf: Load configuration
    Splash->>Splash: setProgress(0.2, "Importing modules")
    start->>start: Import angr
    start->>start: Configure theme
    Splash->>Splash: setProgress(0.5, "Configuring theme")
    start->>start: Load fonts
    start->>MainWindow: Create
    MainWindow->>Workspace: Initialize
    Splash->>Splash: setProgress(1.0, "")
    start->>Splash: finish(main_window)
    start->>MainWindow: load_file if filepath provided
    start->>MainWindow: show_welcome_dialog if no file
    start->>App: Execute event loop
```

The initialization process:

1. Setup platform-specific configurations
2. Create the Qt application object
3. Show a splash screen while loading
4. Load the application configuration
5. Import required modules
6. Configure the UI theme and fonts
7. Initialize the main window and workspace
8. Process command line arguments
9. Show the welcome dialog if no file is opened
10. Enter the application event loop

Sources: [angrmanagement/__main__.py:47-170](), [angrmanagement/__main__.py:173-246]()

## Core System Architecture

The angr-management application is built with a modular architecture that separates concerns and promotes extensibility.

### Component Relationships

```mermaid
classDiagram
    class MainWindow {
        +Workspace workspace
        +show_welcome_dialog()
        +load_file(file_path)
    }
    
    class Workspace {
        +Instance instance
        +ViewManager view_manager
        +PluginManager plugin_manager
        +JobManager job_manager
        +save_to_file(file_path)
        +load_from_file(file_path)
    }
    
    class Instance {
        +Project project
        +CFG cfg
        +KnowledgeBase kb
        +load_binary(binary_path)
        +run_analysis()
    }
    
    class ViewManager {
        +BaseView[] views
        +add_view(view)
        +remove_view(view)
        +find_view_by_type(view_type)
    }
    
    class PluginManager {
        +discover_and_initialize_plugins()
        +get_plugin_by_name(name)
    }
    
    class JobManager {
        +Job[] jobs
        +create_job(job_class)
        +run_job(job)
    }
    
    class GlobalInfo {
        +gui_thread
        +main_window
        +autoreload
    }

    MainWindow "1" --* "1" Workspace : contains
    Workspace "1" --* "1" Instance : manages
    Workspace "1" --* "1" ViewManager : manages
    Workspace "1" --* "1" PluginManager : manages
    Workspace "1" --* "1" JobManager : manages
    GlobalInfo "1" --o "1" MainWindow : references
```

The core components are:

1. **MainWindow**: The top-level UI container that creates and manages the workspace
2. **Workspace**: Manages the analysis instance, views, plugins, and jobs
3. **Instance**: Contains the angr project, knowledge base, and analysis results
4. **ViewManager**: Manages the various UI views
5. **PluginManager**: Handles plugin discovery, loading, and management
6. **JobManager**: Manages background tasks for analysis operations
7. **GlobalInfo**: Stores global application state and references

Sources: [angrmanagement/__main__.py:153-157](), [angrmanagement/__main__.py:164-165]()

## Configuration System

angr-management uses a configuration system to manage user preferences and application settings.

### Configuration Management

Configuration is handled through the `Conf` class, which acts as a centralized manager for all settings:

1. **Configuration Loading**: During startup, configurations are loaded from disk
2. **Default Values**: Fallback values are provided for all settings
3. **Dynamic Updates**: Changes to settings are propagated to relevant components
4. **Theme Management**: UI themes are loaded through the configuration system
5. **Font Configuration**: Font settings are managed by the configuration system

The configuration is loaded during application startup:

```python
# Load configuration
Conf.attempt_importing_initial_config()

# Initialize font configuration
Conf.init_font_config()

# Connect font changes to application
Conf.connect("ui_default_font", app.setFont, True)
```

Sources: [angrmanagement/__main__.py:125-128](), [angrmanagement/__main__.py:145-147]()

## Logging System

angr-management implements a centralized logging system that works across processes.

### Logging Architecture

```mermaid
flowchart TD
    subgraph "Main Process"
        Logger["Python Logger"]
        Queue["Log Queue"]
        Listener["QueueListener"]
        Handler["LogDumpHandler"]
        Instance["Instance.log"]
    end
    
    subgraph "Worker Processes"
        WorkerLogger["Python Logger"]
        QueueHandler["AMQueueHandler"]
    end
    
    Logger --> Queue
    Queue --> Listener
    Listener --> Handler
    Handler --> Instance
    
    WorkerLogger --> QueueHandler
    QueueHandler --> Queue
```

The logging system:

1. Uses a multiprocess-safe queue for log messages
2. Forwards logs from worker processes to the main process
3. Formats log messages with timestamps
4. Stores logs in the Instance object for UI display
5. Emits events when new logs are added

Sources: [angrmanagement/data/log.py:1-103]()

## Plugin System

The plugin system allows extending angr-management's functionality.

### Plugin Discovery and Loading

```mermaid
flowchart TD
    subgraph "Plugin System"
        PluginManager["PluginManager"]
        PluginDesc["PluginDescription"]
        TomlFiles["plugin.toml Files"]
        BasePlugin["BasePlugin"]
        Plugins["Loaded Plugins"]
    end
    
    PluginManager --> TomlFiles
    TomlFiles --> PluginDesc
    PluginDesc --> PluginManager
    PluginManager --> BasePlugin
    BasePlugin --> Plugins
```

Plugins are described by TOML files that specify:

1. **Name**: Full and short name of the plugin
2. **Version**: Plugin version
3. **Description**: Plugin purpose
4. **Entrypoints**: Classes to load
5. **Dependencies**: Required components

The plugin manager:

1. Discovers plugins through search paths
2. Parses plugin.toml files
3. Loads plugin classes
4. Initializes plugins
5. Manages plugin lifecycle

Sources: [angrmanagement/plugins/plugin_description.py:1-105](), [angrmanagement/__main__.py:221-223]()

## Singleton Pattern Usage

angr-management uses the singleton pattern to ensure only one instance of the application runs at a time.

### Singleton Implementation

The `SingleInstance` class ensures that only one instance of a named process can run:

1. Creates a lock file based on process name
2. Attempts to lock the file
3. Raises an exception if another instance is already running
4. Cleans up on program exit

This is useful for:

1. Preventing multiple instances from modifying the same files
2. Enabling the URL handler system
3. Supporting the daemon functionality

Sources: [angrmanagement/logic/singleton.py:1-168](), [angrmanagement/__main__.py:208-227]()

## Development Workflow

To contribute to angr-management, follow these steps:

1. Set up your development environment as described above
2. Create a feature branch for your changes
3. Make your changes following the project's coding standards
4. Run pre-commit hooks to ensure code quality
5. Write tests for your changes
6. Submit a pull request

### Coding Standards

The project follows these coding standards:

1. Use type annotations whenever possible
2. Follow PEP 8 style guidelines with the project's modifications
3. Document functions, classes, and methods
4. Keep the codebase modular and maintainable
5. Add proper error handling

Sources: [.pre-commit-config.yaml:1-97](), [pyproject.toml:105-154]()

## Conclusion

This document provided an overview of the angr-management codebase structure and development setup. By understanding the organization of the code and the responsibilities of each component, developers can effectively contribute to or extend the project.

For more detailed information, refer to the other sections of the developer guide:
- [Building and Packaging](#5.2)
- [Contributing](#5.3)
- [Plugin Development](#5.4)
- [Testing](#5.5)

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly-build.sh](.github/workflows/nightly-build.sh)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [.github/workflows/pyinstaller-build.yml](.github/workflows/pyinstaller-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [angrmanagement/resources/images/angr.ico](angrmanagement/resources/images/angr.ico)

</details>



This document details the process of building distributable versions of angr-management for Windows, macOS, and Linux platforms. It covers both manual building procedures and the automated CI/CD workflows that generate official releases and nightly builds.

For information about development setup and code organization, see [Setup and Structure](#5.1). For guidelines on contributing to the project, see [Contributing](#5.3).

## Build System Overview

angr-management uses PyInstaller to create standalone executables that bundle all dependencies, allowing users to run the application without installing Python or other requirements. The build process is automated through GitHub Actions workflows, which create builds for multiple platforms and test them to ensure functionality.

### Build Workflow Architecture

```mermaid
flowchart TD
    subgraph "Trigger Sources"
        Manual["Manual Release Trigger"]
        Nightly["Scheduled Nightly Build"]
        CI["Continuous Integration"]
    end

    subgraph "Workflow Files"
        RM["release.yml"]
        NB["nightly-build.yml"]
        CY["ci.yml"]
        PB["pyinstaller-build.yml"]
    end

    subgraph "Build & Test Process"
        Build["Build Jobs <br> (Multiple Platforms)"]
        Test["Test Jobs <br> (Verify Executables)"]
        Deploy["Deploy to GitHub Releases"]
    end

    Manual --> RM
    Nightly --> NB
    CI --> CY
    
    RM --> PB
    NB --> PB
    CY --> PB
    
    PB --> Build
    Build --> Test
    Test --> Deploy
```

Sources: [.github/workflows/nightly-build.yml](), [.github/workflows/release.yml](), [.github/workflows/ci.yml](), [.github/workflows/pyinstaller-build.yml]()

## PyInstaller Packaging Process

PyInstaller is used to create standalone executables by analyzing dependencies and bundling them with the application code.

```mermaid
flowchart LR
    subgraph "Build Process"
        Venv["Python Virtual <br> Environment"]
        Deps["Install Dependencies"]
        AMInst["Install angr-management <br> with PyInstaller extras"]
        PyInst["PyInstaller <br> (angr-management.spec)"]
    end

    subgraph "Platform-Specific Packaging"
        Mac["macOS <br> .app + zip"]
        Win["Windows <br> directory + zip"]
        Linux["Linux <br> directory + tar.gz"]
    end

    Venv --> Deps
    Deps --> AMInst
    AMInst --> PyInst
    
    PyInst --> Mac
    PyInst --> Win
    PyInst --> Linux
```

Sources: [.github/workflows/nightly-build.sh:32-52]()

## Building Locally

### Prerequisites

To build angr-management locally, you need:

- Python 3.8 or newer
- Git
- Platform-specific dependencies:
  - Windows: Microsoft Visual C++ Build Tools
  - macOS: Xcode Command Line Tools
  - Linux: Required libraries (see below)

#### Linux Dependencies

On Ubuntu/Debian systems, the following packages are required:

```bash
sudo apt-get install -y \
  libfuse2 \
  libegl1 \
  libxkbcommon-x11-0 \
  libxcb-cursor0 \
  libxcb-icccm4 \
  libxcb-image0 \
  libxcb-keysyms1 \
  libxcb-randr0 \
  libxcb-render-util0 \
  libxcb-shape0
```

Sources: [.github/workflows/pyinstaller-build.yml:32-44]()

### Building Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/angr/angr-management.git
   cd angr-management
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   
   # On Windows:
   .venv\Scripts\activate
   
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. Install angr components and dependencies:
   ```bash
   pip install -U pip wheel setuptools unicorn==2.0.1.post1
   pip install git+https://github.com/eliben/pyelftools.git
   pip install git+https://github.com/angr/archinfo.git
   pip install git+https://github.com/angr/pyvex.git
   pip install git+https://github.com/angr/cle.git#egg=cle[ar,minidump,uefi,xbe,pdb]
   pip install git+https://github.com/angr/claripy.git
   pip install git+https://github.com/angr/ailment.git
   pip install --no-build-isolation git+https://github.com/angr/angr.git#egg=angr[pcode]
   ```

4. Install angr-management with PyInstaller extras:
   ```bash
   pip install -e .[pyinstaller,binharness]
   ```

5. Build with PyInstaller:
   ```bash
   pyinstaller angr-management.spec
   ```

The build output will be in the `dist` directory.

Sources: [.github/workflows/nightly-build.sh:6-30]()

## Automated Build System

### Build Matrix

The automated build system creates packages for multiple platforms:

| Platform | Architecture | Package Format | Test Method |
|----------|--------------|----------------|------------|
| Ubuntu 22.04 | x86_64 | `.tar.gz` | Xvfb + xwininfo |
| Ubuntu 24.04 | x86_64 | `.tar.gz` | Xvfb + xwininfo |
| Windows 2022 | x86_64 | `.zip` | PowerShell (Get-Process) |
| macOS 13 | x86_64 | `.zip` (containing `.app`) | AppleScript |
| macOS 15 | arm64 | `.zip` (containing `.app`) | AppleScript |

Sources: [.github/workflows/pyinstaller-build.yml:13-22](), [.github/workflows/pyinstaller-build.yml:61-145]()

### Nightly Builds

Nightly builds are automatically generated every day at midnight UTC. The build process:

1. Runs the `pyinstaller-build.yml` workflow to build for all platforms
2. Creates or updates a GitHub release named "nightly" with prerelease flag
3. Uploads all build artifacts to the release
4. Sends email notification if the build fails

You can also manually trigger a nightly build through the GitHub Actions interface.

Sources: [.github/workflows/nightly-build.yml:1-52](), [.github/workflows/nightly-build.yml:53-69]()

### Release Builds

Official releases are created manually through the GitHub Actions interface:

1. Trigger the release workflow
2. Optionally specify a version tag (defaults to "master")
3. The workflow builds packages for all supported platforms
4. Creates a GitHub release with the specified tag
5. Uploads all build artifacts to the release

Sources: [.github/workflows/release.yml:1-41]()

## Platform-Specific Packaging Details

### Windows Packaging

Windows builds are packaged as a ZIP file containing the `angr-management` directory with the executable and all dependencies.

```
angr-management-win64.zip
└── angr-management/
    ├── angr-management.exe
    └── [support files and libraries]
```

The Windows build process uses Microsoft Visual C++ Build Tools to compile any necessary native extensions.

Sources: [.github/workflows/nightly-build.sh:46-52](), [.github/workflows/pyinstaller-build.yml:46-50]()

### macOS Packaging

macOS builds are packaged as a ZIP file containing an `.app` bundle. Separate builds are created for Intel (x86_64) and Apple Silicon (arm64) architectures.

```
angr-management-macOS-[architecture].zip
└── angr-management.app/
    └── Contents/
        ├── MacOS/
        │   └── angr-management
        ├── Resources/
        │   └── [resources and libraries]
        └── Info.plist
```

The macOS builds are not code-signed by default, so users may need to right-click and select "Open" the first time they run the application.

Sources: [.github/workflows/nightly-build.sh:38-43]()

### Linux Packaging

Linux builds are packaged as a gzipped tarball (`.tar.gz`) containing the `angr-management` directory with the executable and all dependencies.

```
angr-management-[distro]-[version].tar.gz
└── angr-management/
    ├── angr-management
    └── [support files and libraries]
```

Sources: [.github/workflows/nightly-build.sh:44-46]()

## Testing Built Packages

The automated build system includes tests to verify that the built packages can run correctly:

- **Linux**: Uses Xvfb (X Virtual Framebuffer) to run the application and checks for the window title using xwininfo
- **Windows**: Launches the application and uses PowerShell to check for running window processes
- **macOS**: Uses AppleScript to launch the application and verify window creation

These tests ensure that the built packages are functional across all supported platforms.

Sources: [.github/workflows/pyinstaller-build.yml:61-145]()

## Future Development

The `.gitignore` file indicates support for AppImage packaging for Linux, although this is not currently implemented in the automated workflows. AppImages would provide a more user-friendly distribution format for Linux users, as they would be single-file executables that run on most Linux distributions without installation.

Sources: [.gitignore:25-33]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [angrmanagement/data/log.py](angrmanagement/data/log.py)
- [angrmanagement/logic/singleton.py](angrmanagement/logic/singleton.py)
- [angrmanagement/resources/images/benchmark-icon.png](angrmanagement/resources/images/benchmark-icon.png)
- [angrmanagement/resources/images/error-icon.png](angrmanagement/resources/images/error-icon.png)
- [angrmanagement/resources/images/warning-icon.png](angrmanagement/resources/images/warning-icon.png)
- [angrmanagement/ui/widgets/qblock_code.py](angrmanagement/ui/widgets/qblock_code.py)
- [docs/development/events.rst](docs/development/events.rst)
- [docs/development/index.rst](docs/development/index.rst)
- [docs/development/overview.rst](docs/development/overview.rst)
- [docs/development/plugins.rst](docs/development/plugins.rst)
- [docs/development/pyinstaller.rst](docs/development/pyinstaller.rst)
- [docs/development/testing.rst](docs/development/testing.rst)
- [docs/development/ui.rst](docs/development/ui.rst)
- [docs/index.rst](docs/index.rst)
- [docs/quickstart.rst](docs/quickstart.rst)

</details>



This document provides guidelines and instructions for contributing to the angr-management project. It covers development environment setup, coding standards, workflow, and best practices to help you effectively contribute to the project. For information about building distributable versions, see [Building and Packaging](#5.2), and for plugin development details, see [Plugin Development](#5.4).

## Setting Up Development Environment

The recommended approach for contributing to angr-management is to use the angr-dev environment.

```mermaid
flowchart TD
    A["Clone angr-dev repository"] --> B["Run setup.sh/setup.bat"]
    B --> C["Environment installs dependencies"]
    C --> D["Navigate to angr-management directory"]
    D --> E["Run with python start.py"]
    F["Clone with submodules for FLIRT signatures"] -.-> D
```

### Development Environment Setup Process

1. Clone the angr-dev repository:
   ```
   git clone https://github.com/angr/angr-dev
   ```
   
2. Run the setup script:
   - Linux/macOS: `./setup.sh`
   - Windows: `setup.bat`
   
3. Navigate to the angr-management directory:
   ```
   cd angr-management
   ```
   
4. Run the development version:
   ```
   python start.py
   ```

For FLIRT signatures, you need to clone with submodules:
```
git clone --recurse-submodules https://github.com/angr/angr-management
```

Sources: docs/quickstart.rst

## Project Structure Overview

Understanding the project structure is essential for effective contributions. The diagram below shows the high-level architecture and primary code entities.

```mermaid
graph TD
    MainApp["Main Application (Entry Point)"] --> MainWindow["MainWindow Class"]
    MainWindow --> Workspace["Workspace Class"]
    
    Workspace --> Instance["Instance Class<br>(Data Model)"]
    Workspace --> ViewManager["ViewManager Class"]
    Workspace --> PluginManager["PluginManager Class"]
    Workspace --> JobManager["JobManager Class"]
    
    Instance --> Project["angr.Project"]
    Instance --> KnowledgeBase["KnowledgeBase"]
    Instance --> CFG["CFG Container"]
    
    ViewManager --> DisassemblyView["DisassemblyView Class"]
    ViewManager --> CodeView["CodeView Class"]
    ViewManager --> FunctionsView["FunctionsView Class"]
    ViewManager --> HexView["HexView Class"]
```

### Key Components for Contributors

- **MainWindow**: The primary UI container and controller
- **Workspace**: Coordinates UI elements and manages the tabbed environment
- **Instance**: The data model containing mechanisms for synchronizing components
- **ViewManager**: Manages different views (disassembly, code, etc.)
- **PluginManager**: Handles plugin loading and integration
- **JobManager**: Manages background analysis tasks

Sources: docs/development/overview.rst, high-level architecture diagrams

## Code Standards and Pre-commit Hooks

angr-management enforces code standards through pre-commit hooks. These tools automatically check and fix common issues before code is committed.

```mermaid
flowchart LR
    Code["Code Changes"] --> PreCommit["Pre-commit Hooks"]
    PreCommit --> Ruff["Ruff<br>(Linting)"]
    PreCommit --> Black["Black<br>(Formatting)"]
    PreCommit --> TypeChecks["Type Annotations"]
    PreCommit --> OtherChecks["Other Checks"]
    
    Ruff --> Commit["Commit"]
    Black --> Commit
    TypeChecks --> Commit
    OtherChecks --> Commit
```

### Setting Up Pre-commit Hooks

1. Install pre-commit: `pip install pre-commit`
2. Install the hooks: `pre-commit install`

### Code Quality Tools

The project uses several tools configured in `.pre-commit-config.yaml`:

- **Black**: For consistent code formatting
- **Ruff**: For linting and fixing common issues
- **Type annotations**: Python type hints are required
- **Pre-commit hooks**: Additional checks for syntax, file formatting, etc.

### Code Style Requirements

- Use type annotations for function parameters and return values
- Follow Black's code formatting
- Avoid debug statements in production code
- Use docstrings for classes and functions

Sources: .pre-commit-config.yaml

## Contribution Workflow

Follow this workflow when contributing to angr-management:

```mermaid
flowchart TD
    Fork["Fork Repository"] --> Branch["Create Feature Branch"]
    Branch --> Changes["Make Code Changes"]
    Changes --> PreCommit["Run Pre-commit Hooks"]
    PreCommit --> Tests["Run Tests"]
    Tests --> PR["Submit Pull Request"]
    PR --> Review["Address Review Feedback"]
    Review --> Merge["Merge"]
```

### Step-by-Step Contribution Process

1. **Fork the repository** on GitHub
2. **Create a branch** for your feature or bugfix
3. **Make your changes**, adhering to coding standards
4. **Ensure pre-commit hooks pass** on your changes
5. **Run tests** to verify functionality
6. **Submit a pull request** with a clear description of the changes
7. **Address feedback** from reviewers
8. **Changes get merged** after approval

Sources: Standard GitHub workflow, .pre-commit-config.yaml

## Testing

Testing is crucial for maintaining code quality. The angr-management project requires tests for new functionality.

```mermaid
flowchart TD
    Code["Write Code"] --> Tests["Write Tests"]
    Tests --> LocalTest["Run Tests Locally"]
    LocalTest --> CI["CI/CD Pipeline Tests"]
    CI --> Review["Code Review"]
```

### Writing Tests

- Look at existing tests in the `tests` directory for examples
- Test UI components by creating the component and driving input via QTest
- Create headless MainWindow instances for testing with `MainWindow(show=False)`

#### Example Test Approach

```python
# Creating a headless MainWindow for testing
main_window = MainWindow(show=False)
workspace = main_window.workspace
instance = workspace.instance

# Test your functionality
# ...
```

Sources: docs/development/testing.rst

## Event System and ObjectContainer

Understanding the event system is important for UI development:

```mermaid
flowchart TD
    ObjContainer["ObjectContainer Class"] --> Subscribe["am_subscribe(callback)"]
    ObjContainer --> Notify["am_event(**kwargs)"]
    ObjContainer --> Update["am_obj property"]
    
    Subscribe --> Callback["Callback Functions"]
    Notify --> Callback
```

### Key Event System Concepts

angr-management uses `ObjectContainer` for a pub-sub model:

- Subscribe to changes with `instance.project.am_subscribe(callback)`
- Notify listeners with `instance.project.am_event(**kwargs)`
- Update object references with `instance.project.am_obj = new_object`
- Check if an object is None with `instance.project.am_none`

When creating UI elements, always use the ObjectContainer system to ensure components stay synchronized.

Sources: docs/development/events.rst

## Logging System

The logging system in angr-management helps with debugging and diagnostics:

```mermaid
flowchart TD
    Logger["Python Logger"] --> QueueHandler["AMQueueHandler"]
    QueueHandler --> Queue["Multiprocessing Queue"]
    Queue --> QueueListener["QueueListener"]
    QueueListener --> LogDumpHandler["LogDumpHandler"]
    LogDumpHandler --> Instance["Instance.log"]
```

### Using the Logging System

- Import Python's standard logging module
- Use standard logger methods (`logger.info()`, `logger.debug()`, etc.)
- Log messages will be captured by the LogDumpHandler and available in the instance

Sources: angrmanagement/data/log.py

## Configuration System

The configuration system allows for consistent settings access:

```mermaid
flowchart TD
    ConfigManager["ConfigurationManager Class"] --> ConfigEntries["Configuration Entries"]
    ConfigManager --> ThemeManager["Theme & Colors"]
    ConfigEntries --> UserConfig["User Config Files<br>(config.toml)"]
```

### Configuration Files Location

Configuration files are located in platform-specific directories:
- Windows: `~\AppData\Local\angr-management\config.toml`
- macOS: `~/Library/Preferences/angr-management/config.toml`
- Linux: `~/.config/angr-management/config.toml`

### Accessing Configuration

Access configuration values through the `Conf` object, which is a singleton providing access to all configuration entries.

Example usage from the codebase:
```python
from angrmanagement.config import Conf

# Use a configuration value
font = Conf.disasm_font
```

Sources: docs/quickstart.rst, angrmanagement/ui/widgets/qblock_code.py

## Documentation Guidelines

Good documentation is essential for collaborative development:

### Documentation Best Practices

- Use clear docstrings for classes and functions
- Follow the existing documentation style
- Update relevant documentation for new features
- Use type annotations to improve code understanding
- For complex features, consider updating the wiki

When documenting UI components, include:
- Purpose of the component
- Interaction with other components
- Key public methods and properties
- Event handling and subscription patterns

Sources: Code inspection across repository

## Singleton Pattern Usage

The project uses the Singleton pattern in various places to ensure only one instance exists:

```mermaid
flowchart TD
    SingletonClass["SingleInstance Class"] --> LockFile["Lock File Creation"]
    LockFile --> Exception["Raises SingleInstanceException<br>if already running"]
```

The SingleInstance class ensures that only one instance of a particular component can run at a time.

Sources: angrmanagement/logic/singleton.py

## Pull Request Guidelines

When submitting a pull request:

1. **Include a clear title and description**
2. **Reference any related issues**
3. **Ensure all tests pass**
4. **Make sure pre-commit hooks have been run**
5. **Keep changes focused** - submit separate PRs for unrelated changes
6. **Include screenshots** for UI changes
7. **Be responsive to feedback**

Sources: Common GitHub practices

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/__init__.py](angrmanagement/__init__.py)
- [angrmanagement/plugins/base_plugin.py](angrmanagement/plugins/base_plugin.py)
- [angrmanagement/plugins/plugin_description.py](angrmanagement/plugins/plugin_description.py)
- [angrmanagement/plugins/plugin_manager.py](angrmanagement/plugins/plugin_manager.py)
- [angrmanagement/plugins/sample_plugin.py](angrmanagement/plugins/sample_plugin.py)
- [angrmanagement/plugins/trace_viewer/multi_trace.py](angrmanagement/plugins/trace_viewer/multi_trace.py)
- [angrmanagement/plugins/trace_viewer/qtrace_viewer.py](angrmanagement/plugins/trace_viewer/qtrace_viewer.py)
- [angrmanagement/plugins/trace_viewer/trace_plugin.py](angrmanagement/plugins/trace_viewer/trace_plugin.py)
- [angrmanagement/plugins/trace_viewer/trace_statistics.py](angrmanagement/plugins/trace_viewer/trace_statistics.py)
- [angrmanagement/ui/dialogs/rename_node.py](angrmanagement/ui/dialogs/rename_node.py)
- [angrmanagement/ui/dialogs/retype_node.py](angrmanagement/ui/dialogs/retype_node.py)
- [angrmanagement/ui/documents/qcodedocument.py](angrmanagement/ui/documents/qcodedocument.py)
- [angrmanagement/ui/menus/function_context_menu.py](angrmanagement/ui/menus/function_context_menu.py)
- [angrmanagement/ui/views/code_view.py](angrmanagement/ui/views/code_view.py)
- [angrmanagement/ui/widgets/qccode_edit.py](angrmanagement/ui/widgets/qccode_edit.py)
- [angrmanagement/ui/widgets/qdecomp_options.py](angrmanagement/ui/widgets/qdecomp_options.py)
- [pyproject.toml](pyproject.toml)

</details>



This guide covers how to develop plugins for angr-management. Plugins allow you to extend angr-management's functionality by adding custom features, interfaces, and analysis capabilities. This document explains the plugin architecture, how to create new plugins, and how to integrate them into the existing framework.

For information about installing and configuring existing plugins, see [Configuration System](#2.3).

## Plugin System Architecture

The angr-management plugin system consists of several key components that work together to discover, load, and manage plugins:

```mermaid
classDiagram
    class BasePlugin {
        +DISPLAY_NAME: str
        +REQUIRE_WORKSPACE: bool
        +TOOLBAR_BUTTONS: list
        +MENU_BUTTONS: list
        +FUNC_COLUMNS: list
        +URL_ACTIONS: list
        +CONFIG_ENTRIES: list
        +__init__(workspace)
        +teardown()
        +instrument_disassembly_view(dview)
        +instrument_code_view(cview)
        +handle_click_menu(idx)
        +handle_click_toolbar(idx)
        +build_context_menu_node(node)
    }
    
    class PluginManager {
        +workspace: Workspace
        +loaded_plugins: dict
        +active_plugins: dict
        +discover_and_initialize_plugins()
        +activate_plugin_by_name(shortname)
        +register_active_plugin(shortname, plugin_obj)
        +deactivate_plugin(plugin)
        +get_plugin_instance(plugin_cls)
    }
    
    class PluginDescription {
        +name: str
        +shortname: str
        +version: str
        +description: str
        +entrypoints: list
        +require_workspace: bool
        +has_url_actions: bool
        +plugin_file_path: str
        +from_toml(file_path)
    }
    
    BasePlugin <-- PluginManager : manages
    PluginDescription <-- PluginManager : loads
```

Sources: [angrmanagement/plugins/base_plugin.py:26-235](), [angrmanagement/plugins/plugin_manager.py:31-497](), [angrmanagement/plugins/plugin_description.py:7-104]()

### Plugin Lifecycle

```mermaid
sequenceDiagram
    participant PluginManager
    participant PluginDescription
    participant BasePlugin
    participant UI
    
    PluginManager->>PluginManager: discover_and_initialize_plugins()
    loop For each search directory
        PluginManager->>PluginDescription: load_plugin_descriptions_from_dir()
        PluginDescription-->>PluginManager: plugin descriptions
    end
    loop For enabled plugins
        PluginManager->>PluginManager: activate_plugin_by_name(shortname)
        PluginManager->>BasePlugin: load plugin class
        PluginManager->>BasePlugin: create instance(workspace)
        PluginManager->>PluginManager: register_active_plugin(shortname, plugin_obj)
        PluginManager->>UI: register toolbar/menu buttons
        PluginManager->>UI: register status bar widgets
        PluginManager->>UI: register URL actions
    end
    UI->>BasePlugin: invoke callbacks (handle_click_menu, etc.)
```

Sources: [angrmanagement/plugins/plugin_manager.py:56-101](), [angrmanagement/plugins/plugin_manager.py:118-154]()

## Creating a Plugin

### Basic Structure

A plugin consists of at least two files:

1. A Python module containing a class that inherits from `BasePlugin`
2. A TOML metadata file (`plugin.toml`)

Here's the structure of a simple plugin:

```
my_plugin/
├── plugin.toml
└── my_plugin.py
```

### Plugin Metadata

The `plugin.toml` file contains metadata about your plugin:

```toml
[meta]
plugin_metadata_version = 0

[plugin]
name = "My Plugin"
shortname = "my_plugin"
version = "0.1.0"
description = "A simple example plugin"
author = "Your Name"
entrypoints = ["my_plugin.py"]
```

Required metadata fields:

| Field | Description |
|-------|-------------|
| plugin_metadata_version | Version of metadata format (currently 0) |
| name | Human-readable name of the plugin |
| shortname | Unique identifier for the plugin |
| entrypoints | Python files containing plugin classes |

Sources: [angrmanagement/plugins/plugin_description.py:32-66]()

### Basic Plugin Implementation

Here's a minimal plugin implementation:

```python
from angrmanagement.plugins import BasePlugin

class MyPlugin(BasePlugin):
    DISPLAY_NAME = "My Plugin"
    MENU_BUTTONS = ["Do Something"]
    
    def __init__(self, workspace):
        super().__init__(workspace)
        # Initialize your plugin here
    
    def handle_click_menu(self, idx):
        if idx == 0:  # First button in MENU_BUTTONS
            print("Button clicked!")
            
    def teardown(self):
        # Clean up when plugin is deactivated
        pass
```

Sources: [angrmanagement/plugins/sample_plugin.py:1-32]()

## Plugin Integration Points

angr-management provides multiple ways for plugins to integrate with the UI and codebase:

### 1. User Interface Integration

#### Menu and Toolbar Buttons

```python
class MyPlugin(BasePlugin):
    # Add menu buttons to the Plugins menu
    MENU_BUTTONS = ["Button 1", "Button 2"]
    
    # Add toolbar buttons with icons and tooltips
    TOOLBAR_BUTTONS = [
        (QIcon("icon.png"), "Tooltip 1"),
        (QIcon("icon2.png"), "Tooltip 2")
    ]
    
    def handle_click_menu(self, idx):
        if idx == 0:
            print("Button 1 clicked!")
    
    def handle_click_toolbar(self, idx):
        if idx == 0:
            print("Toolbar button 1 clicked!")
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:216-227](), [angrmanagement/plugins/plugin_manager.py:168-187]()

#### Status Bar Widgets

```python
def status_bar_permanent_widgets(self):
    label = QLabel("Plugin Status")
    yield label
```

Sources: [angrmanagement/plugins/plugin_manager.py:160-166]()

#### Context Menus

You can add items to context menus throughout the application:

```python
def build_context_menu_node(self, node):
    # Add items to decompiler node context menu
    return [
        ("My Action", lambda: self.do_something(node)),
        None,  # Add a separator
        ("Another Action", lambda: self.do_something_else(node))
    ]
```

Available context menu points:
- `build_context_menu_insn` - Instruction context menu
- `build_context_menu_block` - Basic block context menu
- `build_context_menu_node` - Decompiler node context menu
- `build_context_menu_functions` - Function list context menu

Sources: [angrmanagement/ui/widgets/qccode_edit.py:166-174](), [angrmanagement/plugins/sample_plugin.py:24-26]()

### 2. View Customization

Plugins can customize existing views:

```python
def instrument_disassembly_view(self, dview):
    # Add custom widget to disassembly view
    custom_widget = QWidget(dview)
    dview.layout().addWidget(custom_widget)

def instrument_code_view(self, cview):
    # Customize decompiler view
    pass
```

Sources: [angrmanagement/ui/views/code_view.py:547](), [angrmanagement/plugins/trace_viewer/trace_plugin.py:114-119]()

### 3. Visualization Enhancements

You can customize the appearance of instructions, blocks, and functions:

```python
def color_insn(self, addr, selected, disasm_view):
    # Customize instruction colors
    return QColor(0, 255, 0)  # Green

def color_block(self, addr):
    # Customize block colors
    return QColor(0, 0, 255)  # Blue

def color_func(self, func):
    # Customize function colors in the function list
    return QColor(255, 0, 0)  # Red
```

You can also add custom drawing:

```python
def draw_insn(self, qinsn, painter):
    # Custom drawing for instructions
    pass

def draw_block(self, qblock, painter):
    # Custom drawing for blocks
    pass
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:121-144](), [angrmanagement/plugins/plugin_manager.py:298-322]()

### 4. Data Storage and Access

Plugins can register data containers:

```python
def __init__(self, workspace):
    super().__init__(workspace)
    workspace.main_instance.register_container(
        "my_data", 
        lambda: None,  # Default value factory
        dict,  # Type annotation
        "Plugin data"  # Description
    )
```

Later, you can access this data:

```python
# Get data
data = self.workspace.main_instance.my_data.am_obj

# Set data
self.workspace.main_instance.my_data.am_obj = {"key": "value"}

# Subscribe to changes
self.workspace.main_instance.my_data.am_subscribe(self._on_data_changed)
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:30-32](), [angrmanagement/plugins/sample_plugin.py:21]()

### 5. Event Handling

Plugins can handle various events:

```python
def handle_click_insn(self, qinsn, event):
    # Handle clicks on instructions
    return True  # Return True if the event was handled

def handle_click_block(self, qblock, event):
    # Handle clicks on blocks
    return True  # Return True if the event was handled

def handle_raise_view(self, view):
    # Called when a view becomes active
    pass
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:128-144](), [angrmanagement/plugins/plugin_manager.py:332-340]()

### 6. URL Actions

Plugins can define custom URL actions for integration with external tools:

```python
class MyPlugin(BasePlugin):
    URL_ACTIONS = ["my_action"]
    
    def handle_url_action(self, action, kwargs):
        if action == "my_action":
            # Handle URL action, e.g.: angr-management://my_action?param=value
            param = kwargs.get("param")
            print(f"Handling my_action with param={param}")
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:74-105]()

### 7. Analysis Extensions

Plugins can extend angr's analysis capabilities:

```python
def step_callback(self, simgr):
    # Called after each step of the simulation manager
    print(f"Active states: {len(simgr.active)}")

OPTIMIZATION_PASSES = [
    (MyOptimizationPass, True)  # (Pass class, enabled by default)
]
```

Sources: [angrmanagement/plugins/sample_plugin.py:28-29](), [angrmanagement/plugins/plugin_manager.py:497]()

## Adding UI Components

### Custom Views and Widgets

For more complex plugins, you can create custom widgets and views:

```mermaid
graph TD
    BasePlugin["BasePlugin"] --> CustomPlugin["YourPlugin"]
    CustomPlugin --> CustomWidget["QCustomWidget"]
    
    QWidget["QWidget"] --> CustomWidget
    
    CustomPlugin -- "instrument_disassembly_view()" --> DisassemblyView
    DisassemblyView -- "layout().addWidget()" --> CustomWidget
    
    CustomPlugin -- "Data flow" --> CustomWidget
```

The process typically involves:

1. Creating a custom widget class inheriting from QWidget
2. Adding the widget to an existing view in your plugin
3. Setting up data flow between your plugin and widget

Sources: [angrmanagement/plugins/trace_viewer/qtrace_viewer.py:28-1073]()

### Function Columns

Plugins can add custom columns to the function table:

```python
class MyPlugin(BasePlugin):
    FUNC_COLUMNS = ["Custom Column"]
    
    def extract_func_column(self, func, idx):
        # Return (sortable_value, display_string)
        return func.size, f"{func.size} bytes"
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:199-210](), [angrmanagement/plugins/plugin_manager.py:362-385]()

## Example Plugins

### Sample Plugin

The sample plugin demonstrates a minimal implementation:

```python
class SamplePlugin(BasePlugin):
    def __init__(self, workspace):
        super().__init__(workspace)
        workspace.main_instance.register_container(
            "bookmarks", list, list[int], "Bookmarked addresses")

    MENU_BUTTONS = ("Add Bookmark",)

    def build_context_menu_functions(self, funcs):
        yield ("owo", [("uwu", lambda: None), ("o_O", lambda: None)])

    def step_callback(self, simgr):
        print(f"Active States: {simgr}")

    def build_qblock_annotations(self, qblock):
        return [QPassthroughCount(qblock.addr, "entry")]
```

Sources: [angrmanagement/plugins/sample_plugin.py:17-32]()

### Trace Viewer Plugin

The Trace Viewer plugin is a more complex example:

```python
class TraceViewer(BasePlugin):
    def __init__(self, workspace):
        super().__init__(workspace)
        self.workspace.main_instance.register_container(
            "trace", lambda: None, TraceStatistics | None, "The current trace")
        self.workspace.main_instance.register_container(
            "multi_trace", lambda: None, MultiTrace | None, "The current set of multiple traces")
        self.multi_trace.am_subscribe(self._on_trace_updated)
        self._viewers = []

    MENU_BUTTONS = [
        "Open/Add trace...",
        "Clear trace",
        "Open AFL bitmap...",
        "Open inverted AFL bitmap...",
        "Reset AFL bitmap",
    ]
    
    URL_ACTIONS = ["openbitmap", "opentrace"]
    
    def instrument_disassembly_view(self, dview):
        trace_viewer = QTraceViewer(self.workspace, dview, parent=dview)
        self._viewers.append(trace_viewer)
        dview.layout().addWidget(trace_viewer)
        trace_viewer.hide()
```

This plugin:
- Registers containers to store trace data
- Adds menu buttons for trace operations
- Defines URL actions for opening traces
- Customizes the disassembly view with a custom viewer widget
- Colors blocks based on trace coverage

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:26-407](), [angrmanagement/plugins/trace_viewer/multi_trace.py:14-137]()

## Plugin Installation

### Directory Structure

For a plugin to be discovered by angr-management, it must follow this structure:

```
plugin_directory/
├── plugin.toml
└── your_plugin_files.py
```

### Plugin Search Paths

angr-management searches for plugins in these locations:

1. Built-in plugins directory: `angrmanagement/plugins/`
2. User-specified paths in the `plugin_search_path` configuration

The default user plugin path is a colon-separated list, typically including `~/.local/share/angr-management/plugins`.

Sources: [angrmanagement/plugins/plugin_manager.py:56-74](), [pyproject.toml:84-90]()

## Best Practices

### Error Handling

Always handle exceptions in your plugin callbacks to avoid crashing angr-management:

```python
def handle_click_menu(self, idx):
    try:
        # Your code here
    except Exception as e:
        self.workspace.log(f"Error in plugin: {e}")
```

### Efficient UI Updates

Avoid performing heavy computations in UI callbacks. Use the job system for long-running tasks:

```python
from angrmanagement.data.jobs import Job

class MyAnalysisJob(Job):
    def run(self):
        # Long-running analysis
        pass
        
    def finish(self, result):
        # Update UI with result
        pass

self.workspace.job_manager.add_job(MyAnalysisJob())
```

### Plugin Cleanup

Implement the `teardown` method to clean up resources when your plugin is deactivated:

```python
def teardown(self):
    # Remove UI elements
    for widget in self._widgets:
        widget.hide()
        widget.deleteLater()
    
    # Unsubscribe from events
    self._data.am_unsubscribe(self._on_data_changed)
```

Sources: [angrmanagement/plugins/trace_viewer/trace_plugin.py:43-46]()

### Plugin Communication

Prefer using the container system for sharing data between plugins rather than direct coupling:

```python
# Plugin A
def __init__(self, workspace):
    workspace.main_instance.register_container(
        "shared_data", lambda: {}, dict, "Data for other plugins")

# Plugin B
def use_shared_data(self):
    if not self.workspace.main_instance.shared_data.am_none:
        data = self.workspace.main_instance.shared_data.am_obj
        # Use the data
```

## Testing Your Plugin

1. Place your plugin directory in one of the plugin search paths
2. Set appropriate permissions for the plugin directory and files
3. Enable the plugin in angr-management's settings
4. Test all functionality with different binaries and configurations

## Conclusion

The angr-management plugin system provides powerful ways to extend the tool's functionality. By inheriting from `BasePlugin` and implementing the appropriate methods, you can integrate deeply with the UI, add new analysis capabilities, and enhance the user experience.

For more details about specific integration points, refer to the [BasePlugin](#) class documentation and study existing plugins like the Trace Viewer.

Sources: [angrmanagement/plugins/base_plugin.py:26-235](), [angrmanagement/plugins/plugin_manager.py:31-497]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly-build.sh](.github/workflows/nightly-build.sh)
- [.github/workflows/nightly-build.yml](.github/workflows/nightly-build.yml)
- [.github/workflows/pyinstaller-build.yml](.github/workflows/pyinstaller-build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [angrmanagement/data/log.py](angrmanagement/data/log.py)
- [angrmanagement/logic/singleton.py](angrmanagement/logic/singleton.py)
- [angrmanagement/resources/images/benchmark-icon.png](angrmanagement/resources/images/benchmark-icon.png)
- [angrmanagement/resources/images/error-icon.png](angrmanagement/resources/images/error-icon.png)
- [angrmanagement/resources/images/warning-icon.png](angrmanagement/resources/images/warning-icon.png)
- [angrmanagement/ui/widgets/qblock_code.py](angrmanagement/ui/widgets/qblock_code.py)

</details>



This page documents the testing methodology and framework used in the angr-management project. It covers how to run existing tests, how tests are structured within the codebase, continuous integration setup, and guidelines for writing new tests.

## Overview

The angr-management project employs a multi-layered testing approach to ensure code quality and functionality. Testing is performed through a combination of:

1. Automated tests using pytest
2. Pre-commit hooks for code quality
3. Continuous integration (CI) pipelines
4. Platform-specific testing for cross-platform verification

The testing infrastructure aims to provide developers with tools to validate changes locally before submitting them, while also ensuring all contributions are automatically verified in the CI environment.

## Testing Framework

The primary testing framework used in angr-management is pytest. Tests are typically found in the same directory as the code they're testing, often with filenames following the pattern `test_*.py`.

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        pytest["pytest Framework"]
        pytest_plugins["pytest Plugins"]
        test_files["Test Files (test_*.py)"]
        fixtures["Test Fixtures"]
        CI["CI Environment"]
        
        pytest --> pytest_plugins
        pytest --> test_files
        test_files --> fixtures
        CI --> pytest
    end
```

Sources: [.github/workflows/windows.yml:43-45]()

The project uses the `[testing]` extra in its setup to specify testing dependencies. When developing or running tests, you should install the package with:

```
pip install -e .[testing]
```

This ensures all necessary testing dependencies are available in your environment.

## Running Tests

### Local Test Execution

To run tests locally:

1. Ensure you have installed the package with testing dependencies:
```
pip install -e .[testing]
```

2. Run tests using pytest:
```
pytest angrmanagement
```

For parallel execution (to speed up test runs):
```
pytest -n auto angrmanagement
```

### Test Execution in CI

Tests run automatically in the CI pipeline for pull requests and commits to the master branch. This helps catch issues across different platforms.

```mermaid
flowchart TD
    subgraph "CI Test Workflow"
        pr["Pull Request/Commit"]
        ci_workflow["CI Workflow"]
        angr_ci["angr-ci.yml"]
        pyinstaller["pyinstaller-build.yml"]
        windows["windows.yml"]
        
        pr --> ci_workflow
        ci_workflow --> angr_ci
        ci_workflow --> pyinstaller
        ci_workflow --> windows
        
        subgraph "Platform Testing"
            ubuntu["Ubuntu Tests"]
            macos["macOS Tests"]
            win["Windows Tests"]
            
            windows --> win
            pyinstaller --> ubuntu
            pyinstaller --> macos
            pyinstaller --> win
        end
    end
```

Sources: [.github/workflows/ci.yml:10-16](), [.github/workflows/pyinstaller-build.yml:1-60](), [.github/workflows/windows.yml:7-46]()

## Types of Tests

The codebase includes several types of tests:

### Unit Tests

Unit tests verify individual components in isolation. These are typically the smallest and fastest tests in the codebase.

### Functional Tests

Functional tests verify that the application can perform specific operations correctly. These are often more integrated than unit tests.

### UI Tests

UI-specific tests verify that the graphical interface works correctly. The CI system runs simple UI startup tests to ensure the application can initialize properly across platforms.

For example, the Windows test checks for the presence of the "angr management" window title:

```
Get-Process | Where-Object {$_.MainWindowTitle -ne ""} | Select-Object MainWindowTitle | where {$_ -match 'angr management'}
```

Sources: [.github/workflows/windows.yml:107-115]()

## Continuous Integration

angr-management uses GitHub Actions for continuous integration. The CI pipeline is configured to:

1. Run tests on multiple platforms (Ubuntu, Windows, macOS)
2. Build application packages using PyInstaller
3. Test that built applications can start successfully
4. Deploy nightly builds and releases

### Test Workflow Structure

```mermaid
flowchart TD
    subgraph "angr-management Testing CI"
        trigger["Trigger (PR/Push/Schedule)"]
        
        trigger --> ci["ci.yml"]
        
        ci --> angr_ci["angr/ci-settings/.github/workflows/angr-ci.yml"]
        ci --> pyinstaller["pyinstaller-build.yml"]
        ci --> windows["windows.yml"]
        
        pyinstaller --> build["Build Application"]
        build --> test_ubuntu["Test on Ubuntu"]
        build --> test_windows["Test on Windows"]
        build --> test_macos["Test on macOS"]
        
        windows --> setup["Setup Python & Dependencies"] 
        setup --> run_win_tests["Run pytest -n auto"]
    end
```

Sources: [.github/workflows/ci.yml:10-16](), [.github/workflows/pyinstaller-build.yml:61-145](), [.github/workflows/windows.yml:7-46]()

### Platform-Specific Tests

Platform-specific tests ensure the application functions correctly across different operating systems:

- **Ubuntu (22.04 & 24.04)**: Tests both building and starting the application
- **Windows**: Tests installation, pytest execution, and application startup
- **macOS (Intel & Apple Silicon)**: Tests building and application startup

The CI pipeline is configured to test the application on both latest and previous OS versions to ensure compatibility.

## Pre-commit Hooks

The project uses pre-commit hooks to maintain code quality. These hooks run automatically before each commit when properly set up.

### Available Hooks

The following pre-commit hooks are configured:

| Category | Hooks |
|----------|-------|
| Fail Fast | validate-pyproject, check-merge-conflict, check-case-conflict, destroyed-symlinks, check-symlinks, check-added-large-files, check-toml, check-json, check-yaml, check-ast |
| Modifiers | mixed-line-ending, trailing-whitespace, rm-unneeded-f-str, ruff, black |
| Static Checks | python-use-type-annotations, python-no-log-warn, rst-checks, debug-statements, check-builtin-literals, check-docstring-first |

### Setting Up Pre-commit Hooks

To set up pre-commit hooks:

1. Install pre-commit:
```
pip install pre-commit
```

2. Install the hooks:
```
pre-commit install
```

After installation, the hooks will run automatically on every commit.

Sources: [.pre-commit-config.yaml:1-96]()

## Writing New Tests

When writing new tests for angr-management, follow these guidelines:

### Test Structure

Place tests in the same directory as the code they're testing, with filenames prefixed with `test_`. This makes it easier to locate and maintain tests alongside the code they verify.

### Test Functions

- Test function names should clearly describe what they're testing
- Use descriptive assertions to make test failures informative
- Keep tests focused on one specific behavior

### Fixtures

Use pytest fixtures for setup and teardown operations. Fixtures help you avoid duplicating setup code across tests.

### UI Testing

For UI component testing:

1. Create the UI component
2. Simulate user interactions (clicks, key presses, etc.)
3. Verify the component's state or behavior changes as expected

### Test Coverage

Aim to test:
1. Normal operation paths
2. Edge cases and error handling
3. Integration between components

## Nightly Builds and Testing

The project maintains a nightly build system that:

1. Builds the application with the latest master code
2. Runs tests across platforms
3. Publishes the nightly build artifacts if successful
4. Reports failures via email

This ensures continuous validation of the main branch beyond individual pull requests.

```mermaid
flowchart TD
    subgraph "Nightly Build Process"
        schedule["Daily Schedule (Cron)"]
        build_workflow["Nightly Build Workflow"]
        build_step["Build on All Platforms"]
        test_step["Test Built Applications"]
        
        schedule --> build_workflow
        build_workflow --> build_step
        build_step --> test_step
        
        test_step -->|Success| deploy["Deploy Nightly"]
        test_step -->|Failure| report["Report Failure"]
    end
```

Sources: [.github/workflows/nightly-build.yml:1-69](), [.github/workflows/nightly-build.sh:1-52]()

## Test Environment Setup

The test environment requires several dependencies beyond the core angr-management requirements:

1. Core angr components (built from the specified tag/branch):
   - archinfo
   - pyvex
   - cle
   - claripy
   - ailment
   - angr

2. Testing-specific dependencies (installed with `.[testing]`)

This ensures tests run against compatible versions of all components.

Sources: [.github/workflows/nightly-build.sh:14-27](), [.github/workflows/windows.yml:22-36]()

---

By following the practices and processes documented here, you can help maintain and improve the quality and reliability of the angr-management codebase.