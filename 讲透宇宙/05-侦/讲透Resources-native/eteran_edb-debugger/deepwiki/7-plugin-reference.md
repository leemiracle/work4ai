<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 7 Plugin Reference · fetched 2026-11-16 -->

# Plugin Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/BasicBlock.h](include/BasicBlock.h)
- [include/Function.h](include/Function.h)
- [include/IAnalyzer.h](include/IAnalyzer.h)
- [include/IDebugger.h](include/IDebugger.h)
- [include/IProcess.h](include/IProcess.h)
- [include/util/Container.h](include/util/Container.h)
- [include/util/Integer.h](include/util/Integer.h)
- [plugins/Analyzer/Analyzer.cpp](plugins/Analyzer/Analyzer.cpp)
- [plugins/Analyzer/Analyzer.h](plugins/Analyzer/Analyzer.h)
- [plugins/BinarySearcher/DialogBinaryString.cpp](plugins/BinarySearcher/DialogBinaryString.cpp)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp](plugins/DebuggerCore/unix/linux/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.h](plugins/DebuggerCore/unix/linux/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp](plugins/DebuggerCore/unix/linux/PlatformProcess.cpp)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.h](plugins/DebuggerCore/unix/linux/PlatformProcess.h)
- [plugins/DumpState/DumpState.cpp](plugins/DumpState/DumpState.cpp)
- [plugins/FunctionFinder/DialogFunctions.cpp](plugins/FunctionFinder/DialogFunctions.cpp)
- [plugins/OpcodeSearcher/DialogOpcodes.cpp](plugins/OpcodeSearcher/DialogOpcodes.cpp)
- [plugins/ProcessProperties/DialogStrings.cpp](plugins/ProcessProperties/DialogStrings.cpp)
- [plugins/ROPTool/DialogROPTool.cpp](plugins/ROPTool/DialogROPTool.cpp)
- [plugins/References/DialogReferences.cpp](plugins/References/DialogReferences.cpp)
- [plugins/SymbolViewer/DialogSymbolViewer.cpp](plugins/SymbolViewer/DialogSymbolViewer.cpp)
- [src/BasicBlock.cpp](src/BasicBlock.cpp)
- [src/BinaryString.cpp](src/BinaryString.cpp)
- [src/ByteShiftArray.cpp](src/ByteShiftArray.cpp)
- [src/Function.cpp](src/Function.cpp)

</details>



This document provides a comprehensive reference for all plugins included with edb. Plugins extend edb's functionality through well-defined interfaces, providing capabilities ranging from core debugging operations to specialized analysis tools.

For information about developing custom plugins, see [Plugin Development](#8.2). For details about the underlying plugin system architecture, see [Plugin System](#3.2).

## Plugin Architecture Overview

edb uses a modular plugin architecture where plugins implement specific interfaces to extend debugger functionality. The system supports several plugin types, each serving different purposes in the debugging workflow.

```mermaid
graph TB
    subgraph "Core Application"
        MAIN["edb::v1 API"]
        PLUGINMGR["Plugin Manager"]
    end
    
    subgraph "Plugin Interfaces"
        IPLUGIN["IPlugin<br/>Base plugin interface"]
        IDEBUGGER["IDebugger<br/>Core debugging operations"]
        IANALYZER["IAnalyzer<br/>Code analysis"]
    end
    
    subgraph "Essential Plugins"
        DEBUGGERCORE["DebuggerCore<br/>Platform-specific debugging"]
    end
    
    subgraph "Analysis Plugins"
        ANALYZER["Analyzer<br/>Function detection"]
        ROPTOOLS["ROPTool<br/>ROP gadget search"]
        OPCODESEARCH["OpcodeSearcher<br/>Instruction patterns"]
        FUNCTIONFINDER["FunctionFinder<br/>Function discovery"]
    end
    
    subgraph "Utility Plugins"
        REFERENCES["References<br/>Cross-reference search"]
        DUMPSTATE["DumpState<br/>State dumping"]
        BINARYSEARCH["BinarySearcher<br/>Binary pattern search"]
        SYMBOLVIEWER["SymbolViewer<br/>Symbol management"]
        PROCESSPROPS["ProcessProperties<br/>Process inspection"]
    end
    
    MAIN --> PLUGINMGR
    PLUGINMGR --> IPLUGIN
    
    DEBUGGERCORE -.-> IDEBUGGER
    ANALYZER -.-> IANALYZER
    
    IPLUGIN --> DEBUGGERCORE
    IPLUGIN --> ANALYZER
    IPLUGIN --> ROPTOOLS
    IPLUGIN --> OPCODESEARCH
    IPLUGIN --> FUNCTIONFINDER
    IPLUGIN --> REFERENCES
    IPLUGIN --> DUMPSTATE
    IPLUGIN --> BINARYSEARCH
    IPLUGIN --> SYMBOLVIEWER
    IPLUGIN --> PROCESSPROPS
```

**Plugin Interface Hierarchy**

```mermaid
graph TB
    IPLUGIN["IPlugin<br/>menu(), cpuContextMenu(), optionsPage()"]
    IDEBUGGER["IDebugger<br/>attach(), detach(), waitDebugEvent()"]
    IANALYZER["IAnalyzer<br/>analyze(), functions(), category()"]
    
    IPLUGIN --> IDEBUGGER
    IPLUGIN --> IANALYZER
    
    DEBUGGERCORE["DebuggerCore<br/>Platform debugging backend"]
    ANALYZER["Analyzer<br/>Code analysis engine"]
    UTILITIES["Utility Plugins<br/>Specialized tools"]
    
    IDEBUGGER --> DEBUGGERCORE
    IANALYZER --> ANALYZER
    IPLUGIN --> UTILITIES
```

Sources: [include/IDebugger.h:40-116](), [include/IAnalyzer.h:33-59](), [plugins/Analyzer/Analyzer.h:41-46]()

## Plugin Categories

edb's plugins are organized into three main categories based on their functionality and role in the debugging process:

| Category | Purpose | Key Interfaces | Examples |
|----------|---------|----------------|----------|
| **DebuggerCore** | Essential debugging backend | `IDebugger` | Platform-specific process control |
| **Analysis** | Code analysis and discovery | `IAnalyzer`, `IPlugin` | Function detection, ROP analysis |
| **Utility** | Specialized tools and helpers | `IPlugin` | State dumping, symbol viewing |

### DebuggerCore Plugin

The `DebuggerCore` plugin provides the essential debugging functionality and is the only plugin that implements the `IDebugger` interface. It handles:

- Process attachment and control
- Memory access operations  
- Breakpoint management
- Debug event handling
- Platform-specific debugging APIs

**Key Classes:**
- `DebuggerCore` - Main debugger implementation
- `PlatformProcess` - Process abstraction  
- `PlatformThread` - Thread management

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.h:36-129](), [plugins/DebuggerCore/unix/linux/PlatformProcess.h:32-94]()

### Analysis Plugins

Analysis plugins implement code analysis capabilities, with the `Analyzer` plugin serving as the primary analysis engine. These plugins examine code structure to identify functions, gadgets, and patterns.

**Core Analysis Plugin:**
- **Analyzer** - Primary code analysis engine implementing `IAnalyzer`

**Specialized Analysis Tools:**
- **ROPTool** - ROP gadget discovery and classification
- **OpcodeSearcher** - Instruction pattern matching
- **FunctionFinder** - Function boundary detection

Sources: [plugins/Analyzer/Analyzer.h:41-119](), [plugins/ROPTool/DialogROPTool.cpp:287-312](), [plugins/OpcodeSearcher/DialogOpcodes.cpp:41-70]()

### Utility Plugins

Utility plugins provide specialized tools that enhance the debugging experience without implementing core debugging or analysis interfaces.

**State and Information Tools:**
- **DumpState** - Debugger state output formatting
- **SymbolViewer** - Symbol table management
- **ProcessProperties** - Process information display

**Search and Reference Tools:**
- **References** - Cross-reference analysis
- **BinarySearcher** - Binary pattern search

Sources: [plugins/DumpState/DumpState.cpp:115-121](), [plugins/References/DialogReferences.cpp:35-70](), [plugins/BinarySearcher/DialogBinaryString.cpp:35-59]()

## Plugin Loading and Registration

Plugins are loaded dynamically at startup and register themselves with the main application through Qt's plugin system. Each plugin must implement the required interfaces and provide metadata for proper integration.

```mermaid
graph LR
    START["Application Startup"]
    SCAN["Scan Plugin Directory"]
    LOAD["Load Plugin Libraries"]
    INSTANTIATE["Instantiate Plugin Objects"]
    REGISTER["Register with edb::v1"]
    ACTIVE["Active Plugin"]
    
    START --> SCAN
    SCAN --> LOAD
    LOAD --> INSTANTIATE
    INSTANTIATE --> REGISTER
    REGISTER --> ACTIVE
    
    subgraph "Plugin Metadata"
        QOBJECT["Q_OBJECT macro"]
        QPLUGIN["Q_PLUGIN_METADATA"]
        QINTERFACES["Q_INTERFACES"]
    end
    
    INSTANTIATE --> QOBJECT
    INSTANTIATE --> QPLUGIN
    INSTANTIATE --> QINTERFACES
```

**Plugin Registration Example:**
```cpp
Q_OBJECT
Q_PLUGIN_METADATA(IID "edb.IPlugin/1.0")
Q_INTERFACES(IPlugin)
```

Sources: [plugins/Analyzer/Analyzer.h:42-46](), [plugins/DebuggerCore/unix/linux/DebuggerCore.h:37-39]()

## Common Plugin Patterns

Most plugins follow consistent patterns for integration with the edb framework:

### Menu Integration
Plugins typically provide menu items through the `menu()` function:
- **Analysis menu items** - Trigger analysis operations
- **Context menu items** - CPU view right-click actions  
- **Tool windows** - Dockable analysis results

### Dialog-Based Interfaces
Many plugins use dialog-based interfaces for user interaction:
- **Configuration dialogs** - Plugin-specific settings
- **Results dialogs** - Display analysis results
- **Search dialogs** - Interactive search interfaces

### Progress Reporting
Analysis plugins commonly implement progress reporting for long-running operations using Qt's signal-slot mechanism.

Sources: [plugins/Analyzer/Analyzer.cpp:185-220](), [plugins/ROPTool/DialogROPTool.cpp:302-311](), [plugins/References/DialogReferences.cpp:41-58]()

---

For detailed information about specific plugin categories:
- [DebuggerCore Plugin](#7.1) - Essential debugging backend
- [Analysis Plugins](#7.2) - Code analysis and discovery tools  
- [Utility Plugins](#7.3) - Specialized debugging utilities

---

