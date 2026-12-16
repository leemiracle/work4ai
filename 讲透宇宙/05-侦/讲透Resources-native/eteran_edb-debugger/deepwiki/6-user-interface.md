<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 6 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/edb.h](include/edb.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [src/CommentServer.cpp](src/CommentServer.cpp)
- [src/CommentServer.h](src/CommentServer.h)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogAbout.h](src/DialogAbout.h)
- [src/DialogArguments.cpp](src/DialogArguments.cpp)
- [src/DialogArguments.h](src/DialogArguments.h)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/DialogAttach.cpp](src/DialogAttach.cpp)
- [src/DialogAttach.h](src/DialogAttach.h)
- [src/DialogInputBinaryString.cpp](src/DialogInputBinaryString.cpp)
- [src/DialogInputBinaryString.h](src/DialogInputBinaryString.h)
- [src/DialogInputValue.h](src/DialogInputValue.h)
- [src/DialogMemoryRegions.cpp](src/DialogMemoryRegions.cpp)
- [src/DialogMemoryRegions.h](src/DialogMemoryRegions.h)
- [src/DialogOptions.h](src/DialogOptions.h)
- [src/DialogPlugins.h](src/DialogPlugins.h)
- [src/DialogThreads.cpp](src/DialogThreads.cpp)
- [src/DialogThreads.h](src/DialogThreads.h)
- [src/DialogThreads.ui](src/DialogThreads.ui)
- [src/edb.cpp](src/edb.cpp)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This document covers the graphical user interface components and architecture of the edb debugger application. It focuses on the main window structure, key UI widgets, and dialog interfaces that users interact with during debugging sessions.

For information about plugin-specific UI extensions, see [Plugin Reference](#7). For details about the underlying state management that drives UI updates, see [State Management](#3.3).

## Overview

The edb user interface is built using Qt and follows a traditional debugger layout with a main window containing dockable panels, a central disassembly view, and various specialized dialogs. The UI architecture separates concerns between display logic, user interaction handling, and integration with the debugging core.

```mermaid
graph TB
    subgraph "Main Window Structure"
        MW["Debugger (QMainWindow)"]
        MENU["Menu Bar"]
        TOOLBAR["Tool Bar"]
        STATUS["Status Bar"]
        
        MW --> MENU
        MW --> TOOLBAR
        MW --> STATUS
    end
    
    subgraph "Central Widget Area"
        SPLITTER["QSplitter"]
        CPU["QDisassemblyView (cpuView_)"]
        LIST["QListView (listView_)"]
        
        SPLITTER --> CPU
        SPLITTER --> LIST
        MW --> SPLITTER
    end
    
    subgraph "Dockable Panels"
        DATADOCK["Data Dock (dataDock_)"]
        STACKDOCK["Stack Dock (stackDock_)"]
        TABWIDGET["TabWidget (tabWidget_)"]
        HEXVIEWS["QHexView instances"]
        STACKVIEW["Stack QHexView (stackView_)"]
        
        DATADOCK --> TABWIDGET
        TABWIDGET --> HEXVIEWS
        STACKDOCK --> STACKVIEW
        MW --> DATADOCK
        MW --> STACKDOCK
    end
    
    subgraph "Dialogs"
        ATTACH["DialogAttach"]
        THREADS["DialogThreads"]
        MEMORY["DialogMemoryRegions"]
        OPTIONS["DialogOptions"]
        ARGS["DialogArguments"]
        
        MW -.-> ATTACH
        MW -.-> THREADS
        MW -.-> MEMORY
        MW -.-> OPTIONS
        MW -.-> ARGS
    end
```

Sources: [src/Debugger.h:63-373](), [src/Debugger.cpp:366-504](), [src/Debugger.ui:1-408]()

## Main Window Components

### Debugger Class

The `Debugger` class serves as the primary UI controller, inheriting from both `QMainWindow` and `IDebugEventHandler`. It manages the overall application window layout and coordinates between UI components and the debugging engine.

| Component | Type | Purpose |
|-----------|------|---------|
| `cpuView_` | `QDisassemblyView*` | Primary disassembly and code view |
| `listView_` | `QListView*` | Instruction details display |
| `dataDock_` | `QDockWidget*` | Container for data viewing tabs |
| `stackDock_` | `QDockWidget*` | Container for stack view |
| `tabWidget_` | `TabWidget*` | Manages multiple data view tabs |
| `stackView_` | `std::shared_ptr<QHexView>` | Stack memory viewer |
| `logger_` | `QPlainTextEdit*` | Debug output logging |

The main window setup occurs in `setupUi()` which creates the layout, configures docking behavior, and establishes connections between components.

```mermaid
graph LR
    subgraph "UI Event Flow"
        USER["User Input"]
        ACTIONS["QAction Events"]
        DEBUGGER["Debugger Class"]
        CORE["Debug Core"]
        
        USER --> ACTIONS
        ACTIONS --> DEBUGGER
        DEBUGGER --> CORE
        CORE --> DEBUGGER
        DEBUGGER --> UI_UPDATE["UI Updates"]
    end
    
    subgraph "Menu Actions"
        FILE_MENU["File Menu"]
        DEBUG_MENU["Debug Menu"]
        VIEW_MENU["View Menu"]
        
        FILE_MENU --> ACTIONS
        DEBUG_MENU --> ACTIONS
        VIEW_MENU --> ACTIONS
    end
    
    subgraph "Context Menus"
        CPU_CONTEXT["CPU Context Menu"]
        DATA_CONTEXT["Data Context Menu"]
        STACK_CONTEXT["Stack Context Menu"]
        
        CPU_CONTEXT --> ACTIONS
        DATA_CONTEXT --> ACTIONS
        STACK_CONTEXT --> ACTIONS
    end
```

Sources: [src/Debugger.h:302-310](), [src/Debugger.cpp:951-1290](), [src/Debugger.cpp:383-498]()

### Menu and Toolbar System

The menu system is defined in the UI file and connected to action handlers in the `Debugger` class. Key menu categories include:

- **File Menu**: Program loading, attaching, and recent files
- **Debug Menu**: Execution control (run, pause, step, breakpoints)
- **View Menu**: Window management and information dialogs
- **Plugins Menu**: Plugin-specific functionality
- **Options Menu**: Configuration and preferences

The toolbar provides quick access to common debugging operations with themed icons for run, pause, step into, step over, and step out operations.

Sources: [src/Debugger.ui:20-98](), [src/Debugger.ui:100-120](), [src/Debugger.cpp:124-150]()

## Disassembly View

### QDisassemblyView Architecture

The `QDisassemblyView` class provides the central code viewing and navigation interface. It inherits from `QAbstractScrollArea` and implements custom rendering for assembly instructions, addresses, and debugging annotations.

```mermaid
graph TB
    subgraph "QDisassemblyView Components"
        QDASMVIEW["QDisassemblyView"]
        REGION["IRegion (region_)"]
        INSTRUCTIONS["instructions_ vector"]
        ADDRESSES["showAddresses_ vector"]
        HIGHLIGHTER["SyntaxHighlighter"]
        CACHE["syntaxCache_"]
        
        QDASMVIEW --> REGION
        QDASMVIEW --> INSTRUCTIONS
        QDASMVIEW --> ADDRESSES
        QDASMVIEW --> HIGHLIGHTER
        QDASMVIEW --> CACHE
    end
    
    subgraph "Rendering Context"
        DRAWCTX["DrawingContext struct"]
        LINES["Line Positions (l1-l4)"]
        COLORS["Theme Colors"]
        METRICS["Font Metrics"]
        
        DRAWCTX --> LINES
        DRAWCTX --> COLORS
        DRAWCTX --> METRICS
    end
    
    subgraph "Display Elements"
        ADDRESSES_COL["Addresses Column"]
        BYTES_COL["Instruction Bytes"]
        DISASM_COL["Disassembly Column"]
        COMMENTS_COL["Comments Column"]
        
        QDASMVIEW --> ADDRESSES_COL
        QDASMVIEW --> BYTES_COL
        QDASMVIEW --> DISASM_COL
        QDASMVIEW --> COMMENTS_COL
    end
```

Sources: [src/widgets/QDisassemblyView.h:45-209](), [src/widgets/QDisassemblyView.cpp:152-178]()

### Display Features

The disassembly view includes several specialized rendering features:

- **Syntax Highlighting**: Instruction mnemonics, operands, and addresses are colored according to theme settings
- **Breakpoint Indicators**: Visual markers for active and disabled breakpoints
- **Current Instruction Pointer**: Arrow indicator showing execution position
- **Jump Arrow Visualization**: Graphical arrows showing control flow for jumps and calls
- **Register Badges**: Small indicators showing which registers point to visible addresses
- **Symbol Resolution**: Function names and labels displayed alongside addresses

The rendering pipeline uses a cached approach for syntax-highlighted text to improve performance during scrolling and updates.

Sources: [src/widgets/QDisassemblyView.cpp:610-693](), [src/widgets/QDisassemblyView.cpp:832-891]()

## Data and Stack Views

### Hexadecimal Data Viewers

The data viewing system uses `QHexView` components to display memory contents in hexadecimal format. The system supports multiple tabbed data views and a dedicated stack view.

```mermaid
graph TB
    subgraph "Data View System"
        DATADOCK["Data Dock Widget"]
        TABWIDGET["TabWidget"]
        DATAVIEWS["DataViewInfo instances"]
        HEXVIEWS["QHexView instances"]
        
        DATADOCK --> TABWIDGET
        TABWIDGET --> DATAVIEWS
        DATAVIEWS --> HEXVIEWS
    end
    
    subgraph "Stack View System"
        STACKDOCK["Stack Dock Widget"]
        STACKVIEW["Stack QHexView"]
        STACKINFO["stackViewInfo_"]
        
        STACKDOCK --> STACKVIEW
        STACKVIEW --> STACKINFO
    end
    
    subgraph "Data Management"
        REGIONS["Memory Regions"]
        STREAMS["Data Streams"]
        COMMENTS["CommentServer"]
        
        DATAVIEWS --> REGIONS
        DATAVIEWS --> STREAMS
        HEXVIEWS --> COMMENTS
    end
```

Sources: [src/Debugger.cpp:779-854](), [src/Debugger.h:334-338](), [src/CommentServer.h:29-44]()

### Tab Management

The data view system supports creating and managing multiple tabs, each displaying different memory regions. Users can:

- Create new tabs for different memory regions
- Navigate between tabs using tab buttons
- Close tabs when no longer needed
- Synchronize views with current debugging state

Sources: [src/Debugger.cpp:760-773](), [src/Debugger.cpp:1260-1270]()

## Dialog Interfaces

### Process Attachment Dialog

The `DialogAttach` class provides an interface for attaching to running processes. It includes:

- Process list with PID, name, and user information
- Filtering capabilities by process name or PID
- User ID filtering for security
- Real-time process list updates

```mermaid
graph TB
    subgraph "DialogAttach Components"
        DIALOG["DialogAttach"]
        MODEL["ProcessModel"]
        NAMEFILTER["Process Name Filter"]
        PIDFILTER["Process PID Filter"]
        TABLE["Process Table View"]
        
        DIALOG --> MODEL
        MODEL --> NAMEFILTER
        NAMEFILTER --> PIDFILTER
        PIDFILTER --> TABLE
    end
    
    subgraph "Process Data Flow"
        CORE["Debugger Core"]
        PROCESSES["Process Enumeration"]
        FILTERING["Filter Logic"]
        DISPLAY["Table Display"]
        
        CORE --> PROCESSES
        PROCESSES --> FILTERING
        FILTERING --> DISPLAY
    end
```

Sources: [src/DialogAttach.h:36-65](), [src/DialogAttach.cpp:46-166]()

### Thread Management Dialog

The `DialogThreads` class displays thread information for the currently debugged process:

- Thread ID and status information
- Current thread highlighting
- Thread switching capabilities
- Automatic updates on debug events

Sources: [src/DialogThreads.h:30-49](), [src/DialogThreads.cpp:33-98]()

### Memory Regions Dialog

The `DialogMemoryRegions` class provides memory layout visualization and management:

- Memory region boundaries and permissions
- Permission modification capabilities
- Navigation to regions in different views (CPU, Stack, Dump)
- Filtering by region properties

Sources: [src/DialogMemoryRegions.h:33-66](), [src/DialogMemoryRegions.cpp:36-183]()

### Configuration Dialog

The `DialogOptions` class manages debugger configuration settings including fonts, colors, paths, and behavioral options. It uses a toolbox interface to organize settings into categories.

Sources: [src/DialogOptions.h:28-58](), [src/Debugger.ui:378-408]()

## Event Handling and Updates

### UI State Management

The debugger UI maintains state consistency through a coordinated update system:

- **GuiState Enum**: Tracks whether the debugger is Paused, Running, or Terminated
- **Menu State Updates**: Enables/disables actions based on current state
- **Automatic Refresh**: UI components update when debug events occur
- **Event Propagation**: Debug events trigger UI updates across all views

The `updateMenuState()` function manages the enabled/disabled state of menu items and toolbar buttons based on the current debugging context.

Sources: [src/Debugger.h:93-97](), [src/Debugger.cpp:537-594](), [src/Debugger.cpp:111-117]()

---

