<!-- source: DeepWiki mcp.deepwiki.com · repo eteran/edb-debugger · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/edb.h](include/edb.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/FasLoader/Fas/fas.txt](plugins/FasLoader/Fas/fas.txt)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/edb.cpp](src/edb.cpp)
- [src/main.cpp](src/main.cpp)
- [src/res/translations/.gitkeep](src/res/translations/.gitkeep)
- [src/session/SessionError.cpp](src/session/SessionError.cpp)
- [src/session/SessionError.h](src/session/SessionError.h)
- [src/session/SessionManager.cpp](src/session/SessionManager.cpp)
- [src/session/SessionManager.h](src/session/SessionManager.h)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This document provides a high-level overview of the edb debugger architecture, its core components, and the relationships between major subsystems. edb is a cross-platform, plugin-based debugger with support for multiple CPU architectures and operating systems.

For detailed information about specific subsystems, see [Core Architecture](#3), [Platform Support](#4), [Architecture Support](#5), and [Plugin Reference](#7).

## Purpose and Scope

edb (Evan's Debugger) is a cross-platform APA-style debugger designed for reverse engineering and software analysis. The system provides:

- **Multi-platform debugging**: Native support for Linux, Windows, FreeBSD, OpenBSD, and macOS
- **Multi-architecture support**: x86, x86-64, ARM32, and ARM64 instruction sets
- **Plugin-based extensibility**: Modular architecture allowing custom analysis tools and debugging features
- **Advanced disassembly**: Integration with Capstone engine for accurate instruction decoding
- **Interactive debugging**: Full-featured GUI with breakpoint management, memory inspection, and register manipulation

## High-Level Architecture

### Core Application Structure

The debugger is built around a layered architecture with clear separation between the user interface, core debugging logic, and platform-specific implementations.

#### Main Application Layer

```mermaid
graph TB
    main["main()"]
    Debugger["Debugger"]
    edbAPI["edb::v1 API"]
    PluginManager["Plugin Manager"]
    
    main --> Debugger
    Debugger --> edbAPI
    Debugger --> PluginManager
    
    subgraph "UI Components"
        QDisassemblyView["QDisassemblyView"]
        QHexView["QHexView"]
        TabWidget["TabWidget"]
        StatusBar["Status Bar"]
    end
    
    subgraph "Core Services"
        ArchProcessor["ArchProcessor"]
        MemoryRegions["MemoryRegions"]
        SymbolManager["SymbolManager"]
        CommentServer["CommentServer"]
    end
    
    Debugger --> QDisassemblyView
    Debugger --> QHexView
    Debugger --> TabWidget
    edbAPI --> ArchProcessor
    edbAPI --> MemoryRegions
    edbAPI --> SymbolManager
    Debugger --> CommentServer
```

**Sources:** [src/main.cpp:293-394](), [src/Debugger.cpp:366-504](), [src/edb.cpp:79-81]()

#### Plugin Architecture Integration

```mermaid
graph LR
    subgraph "Core Application"
        Debugger["Debugger"]
        edbAPI["edb::v1"]
    end
    
    subgraph "Essential Plugin"
        DebuggerCore["DebuggerCore"]
        IDebugger["IDebugger Interface"]
    end
    
    subgraph "Utility Plugins"
        ODbgRegisterView["ODbgRegisterView"]
        Analyzer["Analyzer"]
        Assembler["Assembler"]
        ROPTool["ROPTool"]
        SymbolViewer["SymbolViewer"]
    end
    
    subgraph "Plugin Interfaces"
        IPlugin["IPlugin"]
        IAnalyzer["IAnalyzer"]
    end
    
    Debugger --> DebuggerCore
    edbAPI --> DebuggerCore
    DebuggerCore -.-> IDebugger
    
    Debugger --> ODbgRegisterView
    Debugger --> Analyzer
    Debugger --> Assembler
    Debugger --> ROPTool
    Debugger --> SymbolViewer
    
    ODbgRegisterView -.-> IPlugin
    Analyzer -.-> IAnalyzer
    Assembler -.-> IPlugin
    ROPTool -.-> IPlugin
    SymbolViewer -.-> IPlugin
```

**Sources:** [src/main.cpp:113-147](), [plugins/CMakeLists.txt:5-32](), [src/Debugger.cpp:861-900]()

### Platform and Architecture Abstraction

The debugger abstracts platform and architecture differences through a layered approach that separates generic debugging logic from platform-specific implementations.

#### Platform Support Matrix

| Platform | Debug API | Process Control | Memory Access |
|----------|-----------|-----------------|---------------|
| Linux | ptrace | /proc filesystem | ptrace + /proc/maps |
| Windows | Win32 Debug API | Process/Thread APIs | VirtualQueryEx |
| FreeBSD | ptrace | procfs | ptrace + procfs |
| OpenBSD | ptrace | kvm | ptrace + kvm |
| macOS | ptrace | Mach APIs | ptrace + vm_map |

#### Architecture Support Implementation

```mermaid
graph TB
    subgraph "Architecture Layer"
        ArchProcessor["ArchProcessor"]
        
        subgraph "x86 Family"
            x86Proc["x86 ArchProcessor"]
            x86State["x86 PlatformState"]
            x86Thread["x86 PlatformThread"]
        end
        
        subgraph "ARM Family"
            ARMProc["ARM ArchProcessor"]
            ARMState["ARM PlatformState"]
            ARMThread["ARM PlatformThread"]
        end
    end
    
    subgraph "Instruction Processing"
        Capstone["Capstone Engine"]
        CapstoneEDB["CapstoneEDB::Formatter"]
        Instruction["edb::Instruction"]
    end
    
    subgraph "Platform Layer"
        DebuggerCore["DebuggerCore Plugin"]
        IProcess["IProcess"]
        IThread["IThread"]
        IRegion["IRegion"]
    end
    
    ArchProcessor --> x86Proc
    ArchProcessor --> ARMProc
    
    x86Proc --> x86State
    x86Proc --> x86Thread
    ARMProc --> ARMState
    ARMProc --> ARMThread
    
    x86Proc --> CapstoneEDB
    ARMProc --> CapstoneEDB
    CapstoneEDB --> Capstone
    CapstoneEDB --> Instruction
    
    x86State --> DebuggerCore
    ARMState --> DebuggerCore
    DebuggerCore --> IProcess
    DebuggerCore --> IThread
    DebuggerCore --> IRegion
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp](), [src/arch/arm-generic/ArchProcessor.cpp](), [plugins/DebuggerCore/CMakeLists.txt:97-153]()

## Core Data Flow

### Debug Event Processing

The debugger processes debug events through a chain of handlers that can intercept, modify, or respond to debugging events.

```mermaid
sequenceDiagram
    participant Target as "Target Process"
    participant DC as "DebuggerCore"
    participant EH as "Event Handlers"
    participant UI as "Debugger UI"
    participant User as "User"
    
    Target->>DC: Debug Event
    DC->>DC: Create IDebugEvent
    DC->>EH: execute_debug_event_handlers()
    
    alt Event Handled
        EH->>DC: EventStatus
        DC->>DC: Process Response
    else Event Not Handled
        EH->>UI: Forward Event
        UI->>UI: Update Display
        UI->>User: Show Current State
        User->>UI: User Action
        UI->>DC: Debug Command
    end
    
    DC->>Target: Continue/Step/etc
```

**Sources:** [src/edb.cpp:245-263](), [src/Debugger.cpp:2724-2890]()

### Memory and Register State Management

```mermaid
graph TD
    subgraph "State Management"
        State["State"]
        Register["Register"]
        PlatformState["PlatformState"]
    end
    
    subgraph "Memory Management"
        MemoryRegions["MemoryRegions"]
        IRegion["IRegion"]
        RegionBuffer["RegionBuffer"]
    end
    
    subgraph "Data Views"
        QDisassemblyView["QDisassemblyView"]
        QHexView["QHexView (Data)"]
        QHexViewStack["QHexView (Stack)"]
    end
    
    subgraph "Target Process"
        IProcess["IProcess"]
        IThread["IThread"]
    end
    
    IThread --> State
    State --> Register
    State --> PlatformState
    
    IProcess --> MemoryRegions
    MemoryRegions --> IRegion
    IRegion --> RegionBuffer
    
    RegionBuffer --> QDisassemblyView
    RegionBuffer --> QHexView
    RegionBuffer --> QHexViewStack
    
    State --> QDisassemblyView
```

**Sources:** [src/State.cpp](), [src/MemoryRegions.cpp](), [src/widgets/QDisassemblyView.cpp:519-539]()

## Build System and Dependencies

### CMake Configuration

The project uses CMake for cross-platform builds with modular configuration for different targets:

- **Main executable**: Built from `src/CMakeLists.txt` with Qt5, Capstone, and platform-specific sources
- **Plugin system**: Each plugin has its own CMakeLists.txt with shared build patterns
- **Platform detection**: Automatic detection of target OS and architecture in `cmake/Modules/`
- **Dependency management**: External dependencies include Qt5, Capstone, and optional Graphviz

### Key Dependencies

| Component | Purpose | Integration |
|-----------|---------|-------------|
| Qt5 | GUI framework and core utilities | Widgets, XML, SVG modules |
| Capstone | Disassembly engine | CapstoneEDB wrapper classes |
| QHexView | Hex dump widget | Git submodule |
| gdtoa-desktop | Floating point formatting | Optional x86 enhancement |

**Sources:** [CMakeLists.txt:1-110](), [src/CMakeLists.txt:8-316](), [plugins/CMakeLists.txt:1-33]()

## Session Management

The debugger supports persistent sessions that save debugging state, breakpoints, comments, and plugin-specific data across debugging sessions.

```mermaid
graph LR
    subgraph "Session Data"
        SessionManager["SessionManager"]
        SessionData["QVariantMap sessionData_"]
        Comments["Comments"]
        PluginData["Plugin State"]
    end
    
    subgraph "Persistence"
        JSONFile["JSON Session File"]
        QJsonDocument["QJsonDocument"]
    end
    
    subgraph "Plugin Integration"
        IPlugin["IPlugin::saveState()"]
        IPluginRestore["IPlugin::restoreState()"]
    end
    
    SessionManager --> SessionData
    SessionData --> Comments
    SessionData --> PluginData
    
    SessionManager --> QJsonDocument
    QJsonDocument --> JSONFile
    
    PluginData --> IPlugin
    PluginData --> IPluginRestore
```

**Sources:** [src/session/SessionManager.cpp:117-175](), [src/session/SessionManager.h:30-55]()

---

