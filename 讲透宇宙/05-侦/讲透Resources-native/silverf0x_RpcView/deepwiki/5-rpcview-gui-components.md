<!-- source: DeepWiki mcp.deepwiki.com · repo silverf0x/RpcView · page 5 RpcView GUI Components · fetched 2026-11-16 -->

# RpcView GUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RpcView/MainWindow.cpp](RpcView/MainWindow.cpp)
- [RpcView/MainWindow.h](RpcView/MainWindow.h)

</details>



This document provides a comprehensive overview of the graphical user interface (GUI) components that make up the RpcView application. It explains the organization of widgets, their relationships, and how they interact using the visitor pattern to display and manipulate RPC data. For more information about the overall system architecture, see [System Architecture](#2), and for details about how the visitor pattern is implemented, see [Visitor Pattern](#2.2).

## GUI Component Overview

RpcView's interface is built using Qt framework and follows a dockable widget architecture that allows users to customize their view layout. The application consists of a main window containing several specialized widgets, each focused on displaying different aspects of RPC information.

```mermaid
graph TD
    subgraph "MainWindow_C"
        A["MainWindow_C"] --> B["ProcessWidget_C"]
        A --> C["ProcessInfoWidget_C"]
        A --> D["EndpointsWidget_C"]
        A --> E["InterfacesWidget_C"]
        A --> F["InterfaceInfoWidget_C"]
        A --> G["ProceduresWidget_C"]
        A --> H["DecompilationWidget_C"]
    end
    
    B --> |"selected process"| C
    B --> |"process selection"| D
    D --> |"endpoint selection"| E
    E --> |"interface selection"| G
    E --> |"interface selection"| F
    E --> |"interface selection"| H
```

Sources: [RpcView/MainWindow.h:67-74](), [RpcView/MainWindow.cpp:730-736]()

## Main Window

The `MainWindow_C` class serves as the container for all other widgets and handles menu creation, configuration, and coordination between widgets. It initializes the RPC core, manages refresh timing, and routes communications between widgets using the visitor pattern.

Key responsibilities:
- Initializes and arranges all dockable widgets
- Sets up the menu system and status bar
- Manages view refresh timing
- Handles configuration settings
- Coordinates communication between widgets using visitors

Widget organization in the main window:
- Central widget: Process Widget
- Docked widgets: All other widgets arranged in various dock areas

```mermaid
classDiagram
    class MainWindow_C {
        +pRpcCoreCtxt: void*
        +pRpcCore: RpcCore_T*
        +RefreshSpeedInMs: uint
        +ProcessWidget_C* pProcessWidget
        +ProcessInfoWidget_C* pProcessInfoWidget
        +EndpointsWidget_C* pEndpointsWidget
        +InterfacesWidget_C* pInterfacesWidget
        +InterfaceInfoWidget_C* pInterfaceInfoWidget
        +ProceduresWidget_C* pProceduresWidget
        +DecompilationWidget_C* pDecompilationWidget
        +SendVisitor(ViewVisitor_C&)
        +ProcessSelected(quint32)
        +EndpointSelected(quint32)
        +InterfaceSelected(quint32, RPC_IF_ID*)
        +RefreshViews()
    }
```

Sources: [RpcView/MainWindow.h:22-118](), [RpcView/MainWindow.cpp:713-837]()

## Core Widget Functionality

### Process Widget

The Process Widget (`ProcessWidget_C`) is the central widget that displays a list of all processes containing RPC servers. It serves as the starting point for RPC exploration by allowing users to select processes for further inspection.

When a process is selected:
1. `MainWindow_C::ProcessSelected()` is called
2. A `ProcessSelectedVisitor_C` is created and sent to all widgets
3. Other widgets update to show information related to the selected process

Sources: [RpcView/MainWindow.cpp:76-84](), [RpcView/MainWindow.cpp:740]()

### Endpoints Widget

The Endpoints Widget (`EndpointsWidget_C`) displays RPC endpoints for the selected process. Endpoints represent the network addresses where RPC servers listen for client connections.

When an endpoint is selected:
1. `MainWindow_C::EndpointSelected()` is called
2. An `EndpointSelectedVisitor_C` is created and sent to all widgets
3. Other widgets update to show information related to the selected endpoint

Sources: [RpcView/MainWindow.cpp:64-72](), [RpcView/MainWindow.cpp:746]()

### Interfaces Widget

The Interfaces Widget (`InterfacesWidget_C`) displays RPC interfaces available in the selected process or endpoint. These interfaces define the set of procedures that can be called remotely.

When an interface is selected:
1. `MainWindow_C::InterfaceSelected()` is called
2. An `InterfaceSelectedVisitor_C` is created and sent to all widgets
3. Other widgets update to show information related to the selected interface

Sources: [RpcView/MainWindow.cpp:43-60](), [RpcView/MainWindow.cpp:730]()

### Procedures Widget

The Procedures Widget (`ProceduresWidget_C`) displays the list of procedures available in a selected RPC interface. These are the actual functions that can be called remotely.

Sources: [RpcView/MainWindow.cpp:732](), [RpcView/MainWindow.cpp:748]()

### Decompilation Widget

The Decompilation Widget (`DecompilationWidget_C`) displays decompiled MIDL (Microsoft Interface Definition Language) for the selected interface. When a user requests decompilation of an interface:

1. The decompiler engine is loaded dynamically
2. The interface information is retrieved from the RPC core
3. The decompiler generates IDL code for the interface
4. The output is displayed in this widget

The decompiler uses callback functions defined in `MainWindow_C` for memory allocation, process memory reading, and text output.

Sources: [RpcView/MainWindow.cpp:736](), [RpcView/MainWindow.cpp:253-306](), [RpcView/MainWindow.cpp:749]()

### Info Widgets

Two specialized widgets provide detailed information:

1. **Process Info Widget** (`ProcessInfoWidget_C`): Displays detailed information about the selected process, including its ID, name, path, and other properties.

2. **Interface Info Widget** (`InterfaceInfoWidget_C`): Displays detailed information about the selected RPC interface, including its UUID, version, and other properties.

Sources: [RpcView/MainWindow.cpp:733-734](), [RpcView/MainWindow.cpp:744-745]()

## Widget Communication via the Visitor Pattern

RpcView uses the visitor pattern extensively to facilitate communication between widgets. This approach allows for decoupled communication where widgets don't need direct references to each other.

```mermaid
sequenceDiagram
    participant MW as "MainWindow_C"
    participant PW as "ProcessWidget_C"
    participant EW as "EndpointsWidget_C"
    participant IW as "InterfacesWidget_C"
    participant PR as "ProceduresWidget_C"
    participant PI as "ProcessInfoWidget_C"
    participant II as "InterfaceInfoWidget_C"
    
    MW->>MW: Create visitor
    MW->>PW: AcceptVisitor()
    MW->>EW: AcceptVisitor()
    MW->>IW: AcceptVisitor()
    MW->>PR: AcceptVisitor()
    MW->>PI: AcceptVisitor()
    MW->>II: AcceptVisitor()
```

When a user selects a process, interface, or endpoint, or when a refresh occurs:

1. The main window creates an appropriate visitor object
2. The visitor is sent to all widgets using `SendVisitor()`
3. Each widget accepts the visitor and responds according to its type
4. This enables coordinated updates across all widgets

Types of visitors used:
- `ProcessSelectedVisitor_C`
- `EndpointSelectedVisitor_C`
- `InterfaceSelectedVisitor_C`
- `RefreshVisitor_C`
- `ConfigurationVisitor_C`
- `InitViewsVisitor_C`

Sources: [RpcView/MainWindow.cpp:387-399](), [RpcView/MainWindow.cpp:10-15]()

## View Refresh Mechanism

RpcView maintains up-to-date information through a configurable refresh mechanism controlled by a timer. The refresh speed can be adjusted through the Options menu:

| Refresh Option | Time Interval |
|----------------|---------------|
| Fast           | 0.5 seconds   |
| Normal         | 1 second      |
| Below Normal   | 2 seconds     |
| Slow           | 5 seconds     |
| Very Slow      | 10 seconds    |
| Manual         | On demand     |

During refresh:
1. A `RefreshVisitor_C` is created and sent to all widgets
2. Each widget updates its data by querying the RPC core
3. Status bar labels are updated with count information

Sources: [RpcView/MainWindow.cpp:17-22](), [RpcView/MainWindow.cpp:433-445](), [RpcView/MainWindow.cpp:474-523]()

## Columns Configuration

RpcView allows customization of which columns are displayed in each widget's view. This is implemented through a dialog that collects column selection preferences for all table views.

```mermaid
graph TD
    subgraph "ColumnsDialog"
        A["ColumnsDialog"] --> B["ProcessColumns"]
        A --> C["EndpointsColumns"]
        A --> D["InterfacesColumns"]
        A --> E["ProceduresColumns"]
        A --> F["ColumnsButtonBox"]
    end
```

The dialog is created in `MainWindow_C::InitColumnsDialog()` and can be accessed via the Options menu or by right-clicking on column headers. When column selections are modified and accepted, a `ConfigurationVisitor_C` is sent to all widgets to update their column visibility.

Sources: [RpcView/MainWindow.cpp:88-116](), [RpcView/MainWindow.cpp:121-137](), [RpcView/MainWindow.cpp:141-169]()

## Menu Structure and Status Bar

The main window provides a comprehensive menu system for accessing RpcView's features:

1. **File Menu**:
   - Show Details for All Processes (requires elevation)
   - Exit

2. **Options Menu**:
   - Configure Symbols
   - Refresh Speed submenu
   - Select Columns
   - Address representation (Absolute or RVA)

3. **View Menu**:
   - Toggle visibility of all dockable widgets

4. **Filter Menu**:
   - Quick access to filter functions for Processes, Endpoints, and Interfaces

5. **Help Menu**:
   - Help information
   - About dialog

The status bar displays summary information:
- Number of processes being monitored
- Number of RPC interfaces found
- Number of RPC endpoints found

Sources: [RpcView/MainWindow.cpp:579-676](), [RpcView/MainWindow.cpp:755-765]()

## Widget Persistence and State

RpcView maintains widget states between sessions using Qt's `QSettings` mechanism. The following items are persisted:

- Main window geometry and docking layout
- Column visibility settings for each widget
- Refresh speed setting
- Address representation preference (Absolute or RVA)
- Symbol path configuration

This state information is loaded when the application starts and saved when it exits.

Sources: [RpcView/MainWindow.cpp:786-825](), [RpcView/MainWindow.cpp:411-428]()

---

