<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/edb.h](include/edb.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/DebuggerCore/DebuggerCoreBase.cpp](plugins/DebuggerCore/DebuggerCoreBase.cpp)
- [plugins/DebuggerCore/DebuggerCoreBase.h](plugins/DebuggerCore/DebuggerCoreBase.h)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/edb.cpp](src/edb.cpp)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This document explains edb's internal architecture, design patterns, and the relationships between major subsystems. It covers the main application structure, plugin system design, platform abstraction layers, and core services that enable cross-platform debugging capabilities.

For information about specific platform implementations, see [Platform Support](#4). For details about the plugin system interfaces and development, see [Plugin Development](#8.2).

## Application Structure

The edb debugger follows a layered architecture with clear separation between the user interface, core API, and platform-specific implementations. The main application is built around a central `Debugger` class that orchestrates the entire system.

### Main Application Layer

```mermaid
graph TB
    subgraph "Main Application"
        Debugger["Debugger<br/>(QMainWindow)"]
        QDisassemblyView["QDisassemblyView<br/>(CPU View)"]
        QHexView["QHexView<br/>(Data/Stack Views)"]
        TabWidget["TabWidget<br/>(Data Tabs)"]
    end
    
    subgraph "Core API Layer"
        edb_v1["edb::v1 namespace<br/>(Global API)"]
        Configuration["Configuration<br/>(Settings)"]
        SymbolManager["SymbolManager<br/>(Symbols)"]
        MemoryRegions["MemoryRegions<br/>(Memory Map)"]
    end
    
    subgraph "Plugin System"
        IPlugin["IPlugin<br/>(Plugin Interface)"]
        DebuggerCore["DebuggerCore Plugin<br/>(Platform Backend)"]
        UIPlugins["UI Plugins<br/>(Register views, etc.)"]
    end
    
    Debugger --> QDisassemblyView
    Debugger --> QHexView
    Debugger --> TabWidget
    Debugger --> edb_v1
    
    edb_v1 --> Configuration
    edb_v1 --> SymbolManager
    edb_v1 --> MemoryRegions
    edb_v1 --> IPlugin
    
    IPlugin --> DebuggerCore
    IPlugin --> UIPlugins
```

The `Debugger` class serves as the main application controller, implementing the `IDebugEventHandler` interface to process debugging events. It manages the primary UI components and coordinates between the user interface and the underlying debugging functionality.

Sources: [src/Debugger.h:63-373](), [src/Debugger.cpp:366-522]()

### Core API Design

The `edb::v1` namespace provides a global API that abstracts platform-specific functionality and serves as the primary interface between the UI and the debugging backend.

```mermaid
graph LR
    subgraph "edb::v1 API Functions"
        debugger_core["debugger_core<br/>(IDebugger*)"]
        debugger_ui["debugger_ui<br/>(QWidget*)"]
        memory_regions_func["memory_regions()<br/>(MemoryRegions&)"]
        symbol_manager_func["symbol_manager()<br/>(ISymbolManager&)"]
        arch_processor_func["arch_processor()<br/>(ArchProcessor&)"]
    end
    
    subgraph "Core Services"
        IDebugger["IDebugger<br/>(Platform Interface)"]
        MemoryRegions_class["MemoryRegions<br/>(Memory Management)"]
        SymbolManager_class["SymbolManager<br/>(Symbol Resolution)"]
        ArchProcessor["ArchProcessor<br/>(Architecture Support)"]
    end
    
    debugger_core --> IDebugger
    memory_regions_func --> MemoryRegions_class
    symbol_manager_func --> SymbolManager_class
    arch_processor_func --> ArchProcessor
```

The API provides both global state accessors and utility functions for common debugging operations like breakpoint management, memory access, and expression evaluation.

Sources: [include/edb.h:74-232](), [src/edb.cpp:60-62](), [src/edb.cpp:150-239]()

## Plugin Architecture

edb's plugin system is central to its extensibility and cross-platform support. The architecture separates core functionality from platform-specific implementations and optional features.

### Plugin Interfaces and Loading

```mermaid
graph TB
    subgraph "Plugin Base Interfaces"
        IPlugin["IPlugin<br/>(Base Interface)"]
        IDebugger["IDebugger<br/>(Core Debugging)"]
        IAnalyzer["IAnalyzer<br/>(Code Analysis)"]
        IDebugEventHandler["IDebugEventHandler<br/>(Event Processing)"]
    end
    
    subgraph "Essential Plugins"
        DebuggerCore["DebuggerCore<br/>(Platform Backend)"]
        Analyzer["Analyzer<br/>(Binary Analysis)"]
    end
    
    subgraph "UI Plugins"
        ODbgRegisterView["ODbgRegisterView<br/>(Register Display)"]
        Assembler["Assembler<br/>(Assembly Editor)"]
        ROPTool["ROPTool<br/>(ROP Gadgets)"]
    end
    
    subgraph "Plugin Management"
        plugin_list["edb::v1::plugin_list()"]
        finishPluginSetup["Debugger::finishPluginSetup()"]
    end
    
    IPlugin --> DebuggerCore
    IPlugin --> ODbgRegisterView
    IPlugin --> Assembler
    IPlugin --> ROPTool
    
    IDebugger --> DebuggerCore
    IAnalyzer --> Analyzer
    
    plugin_list --> IPlugin
    finishPluginSetup --> IPlugin
```

Plugin loading occurs in two phases: first, all plugins are discovered and instantiated, then `finishPluginSetup()` calls their `init()` methods and integrates them into the UI.

Sources: [src/Debugger.cpp:861-900](), [include/edb.h:181-182]()

### Event Handler System

The debug event system allows plugins to intercept and process debugging events through a chain of responsibility pattern.

```mermaid
graph TD
    subgraph "Event Flow"
        DebugEvent["IDebugEvent<br/>(Platform Event)"]
        execute_debug_event_handlers["edb::v1::execute_debug_event_handlers()"]
        DebugEventHandlers["DebugEventHandlers<br/>(Handler Chain)"]
    end
    
    subgraph "Event Handlers"
        Debugger_handler["Debugger<br/>(Main Handler)"]
        RunUntilRet["RunUntilRet<br/>(Step Out Handler)"]
        Plugin_handlers["Plugin Handlers<br/>(Custom Processors)"]
    end
    
    DebugEvent --> execute_debug_event_handlers
    execute_debug_event_handlers --> DebugEventHandlers
    DebugEventHandlers --> Debugger_handler
    DebugEventHandlers --> RunUntilRet
    DebugEventHandlers --> Plugin_handlers
```

Event handlers return an `EventStatus` that determines whether the event should continue propagating through the chain or be handled exclusively.

Sources: [src/edb.cpp:245-263](), [src/Debugger.cpp:177-358]()

## State Management

edb manages debugging state through a combination of platform-specific state objects and global managers that track memory regions, symbols, and breakpoints.

### State Architecture

```mermaid
graph TB
    subgraph "State Objects"
        State["State<br/>(Register State)"]
        PlatformState["PlatformState<br/>(Architecture-Specific)"]
        Register["Register<br/>(Individual Register)"]
    end
    
    subgraph "Global Managers"
        MemoryRegions["MemoryRegions<br/>(Process Memory Map)"]
        SymbolManager["SymbolManager<br/>(Symbol Database)"]
        Configuration["Configuration<br/>(Settings)"]
    end
    
    subgraph "Persistence"
        SessionManager["SessionManager<br/>(Session State)"]
        CommentServer["CommentServer<br/>(Code Comments)"]
    end
    
    State --> PlatformState
    State --> Register
    
    MemoryRegions --> IRegion["IRegion<br/>(Memory Region)"]
    SymbolManager --> Symbol["Symbol<br/>(Symbol Entry)"]
```

The `State` class provides a platform-independent interface for accessing CPU registers, while platform-specific implementations handle the underlying system calls for reading and writing register values.

Sources: [src/Debugger.cpp:1242-1248](), [src/edb.cpp:197-209]()

### Memory and Symbol Management

```mermaid
graph LR
    subgraph "Memory Management"
        memory_regions["memory_regions()"]
        IRegion["IRegion<br/>(Memory Region Interface)"]
        RegionBuffer["RegionBuffer<br/>(Cached Memory Access)"]
    end
    
    subgraph "Symbol Resolution"
        symbol_manager["symbol_manager()"]
        Symbol["Symbol<br/>(Symbol Entry)"]
        find_function_symbol["find_function_symbol()"]
    end
    
    subgraph "Address Translation"
        get_instruction_bytes["get_instruction_bytes()"]
        format_pointer["format_pointer()"]
        eval_expression["eval_expression()"]
    end
    
    memory_regions --> IRegion
    IRegion --> RegionBuffer
    
    symbol_manager --> Symbol
    Symbol --> find_function_symbol
    
    get_instruction_bytes --> memory_regions
    eval_expression --> symbol_manager
```

The memory management system provides efficient access to process memory through cached region buffers, while the symbol manager handles symbol resolution from debugging information and dynamic libraries.

Sources: [src/edb.cpp:583-743](), [include/edb.h:78-83]()

## UI Architecture

The user interface is built around Qt widgets with custom components for disassembly display, memory viewing, and debugging control.

### Main UI Components

```mermaid
graph TB
    subgraph "Main Window"
        Debugger["Debugger<br/>(QMainWindow)"]
        setupUi["setupUi()"]
        updateMenuState["updateMenuState()"]
    end
    
    subgraph "CPU View"
        QDisassemblyView["QDisassemblyView<br/>(QAbstractScrollArea)"]
        updateDisassembly["updateDisassembly()"]
        SyntaxHighlighter["SyntaxHighlighter<br/>(Instruction Coloring)"]
    end
    
    subgraph "Data Views"
        QHexView["QHexView<br/>(Hex Editor)"]
        DataViewInfo["DataViewInfo<br/>(View State)"]
        TabWidget["TabWidget<br/>(Multiple Tabs)"]
    end
    
    subgraph "Dock Widgets"
        dataDock["dataDock_<br/>(QDockWidget)"]
        stackDock["stackDock_<br/>(QDockWidget)"]
    end
    
    Debugger --> setupUi
    Debugger --> updateMenuState
    Debugger --> QDisassemblyView
    Debugger --> QHexView
    
    QDisassemblyView --> updateDisassembly
    QDisassemblyView --> SyntaxHighlighter
    
    QHexView --> DataViewInfo
    DataViewInfo --> TabWidget
    
    Debugger --> dataDock
    Debugger --> stackDock
```

The UI updates are coordinated through the main `Debugger` class, which responds to debug events and updates the various view components accordingly.

Sources: [src/Debugger.cpp:951-1131](), [src/widgets/QDisassemblyView.cpp:152-177]()

### View Update Coordination

```mermaid
flowchart TD
    debugEvent["Debug Event"]
    handleEvent["Debugger::handleEvent()"]
    updateUi["updateUi()"]
    
    subgraph "View Updates"
        updateCpuView["updateCpuView()"]
        updateDataViews["updateDataViews()"]
        updateStackView["updateStackView()"]
        repaint_cpu_view["edb::v1::repaint_cpu_view()"]
    end
    
    debugEvent --> handleEvent
    handleEvent --> updateUi
    updateUi --> updateCpuView
    updateUi --> updateDataViews
    updateUi --> updateStackView
    updateCpuView --> repaint_cpu_view
```

The view update system ensures that all UI components remain synchronized with the current debugging state when the target process is paused or resumed.

Sources: [src/Debugger.cpp:3648-3685](), [src/edb.cpp:186-191]()

---

