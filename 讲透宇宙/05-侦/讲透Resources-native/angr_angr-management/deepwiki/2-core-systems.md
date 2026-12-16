<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr-management · page 2 Core Systems · fetched 2026-11-16 -->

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

