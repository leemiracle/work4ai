# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [cmake/Modules/AddWarnings.cmake](cmake/Modules/AddWarnings.cmake)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [pkg/deb/create-deb-qt5.sh](pkg/deb/create-deb-qt5.sh)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/FasLoader/Fas/fas.txt](plugins/FasLoader/Fas/fas.txt)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/main.cpp](src/main.cpp)
- [src/res/translations/.gitkeep](src/res/translations/.gitkeep)
- [src/session/SessionError.cpp](src/session/SessionError.cpp)
- [src/session/SessionError.h](src/session/SessionError.h)
- [src/session/SessionManager.cpp](src/session/SessionManager.cpp)
- [src/session/SessionManager.h](src/session/SessionManager.h)

</details>



This page provides a comprehensive guide for building, installing, and running the edb debugger. It covers the essential steps needed to get edb operational on your system, from satisfying dependencies through your first debugging session.

For detailed information about edb's internal architecture and design patterns, see [Core Architecture](#3). For platform-specific implementation details, see [Platform Support](#4).

## Prerequisites and Dependencies

Before building edb, you must install several required dependencies. The build system uses CMake and requires a C++17-compatible compiler.

### Required Dependencies

| Dependency | Version Required | Purpose |
|------------|------------------|---------|
| GCC/Clang | Supporting C++17 | Compilation |
| Qt5 | >= 5.9 | GUI framework and core utilities |
| Capstone | >= 3.0 | Disassembly engine |
| CMake | >= 3.15 | Build system |

### Optional Dependencies

| Dependency | Version Required | Purpose |
|------------|------------------|---------|
| Graphviz | >= 2.38.0 | Function call graph visualization |
| double-conversion | Any | Optimized floating-point display |

The build system automatically detects these optional dependencies and enables features accordingly. Without Graphviz, graph-based analysis features will be disabled. Without double-conversion, floating-point values display with maximum precision instead of shortest representation.

**Sources:** [CMakeLists.txt:38-57](), [README.md:35-43]()

## Repository Setup

edb uses git submodules for some dependencies. Always clone with the `--recursive` flag:

```bash
git clone --recursive https://github.com/eteran/edb-debugger.git
```

If you've already cloned without `--recursive`, initialize the submodules:

```bash
git submodule update --init --recursive
```

The build system checks for missing submodules and provides clear error messages if they're not present.

### Submodule Dependencies

```mermaid
graph TB
    EDB["edb-debugger Repository"]
    QHEX["src/qhexview Submodule"]
    GDTOA["lib/gdtoa-desktop Submodule"]
    
    EDB --> QHEX
    EDB --> GDTOA
    
    QHEX --> HEXVIEW["Hex Editor Widget"]
    GDTOA --> FLOAT["Floating Point Conversion"]
```

**Sources:** [CMakeLists.txt:6-8](), [.gitmodules:1-6](), [README.md:23-30]()

## Build System Architecture

edb uses CMake with a hierarchical build structure. The main `CMakeLists.txt` configures platform detection, dependency finding, and global settings, then delegates to subdirectories.

### CMake Build Flow

```mermaid
graph TD
    ROOT["CMakeLists.txt"]
    SRC["src/CMakeLists.txt"]
    PLUGINS["plugins/CMakeLists.txt"]
    LIB["lib/CMakeLists.txt"]
    
    ROOT --> SRC
    ROOT --> PLUGINS  
    ROOT --> LIB
    
    SRC --> EDB_EXE["edb executable"]
    PLUGINS --> DEBUGGER_CORE["DebuggerCore plugin"]
    PLUGINS --> OTHER_PLUGINS["Analysis plugins"]
    LIB --> LIBELF["libELF"]
    LIB --> LIBPE["libPE"]
    
    DEBUGGER_CORE --> LINUX_IMPL["Linux ptrace implementation"]
    DEBUGGER_CORE --> WIN_IMPL["Windows Debug API implementation"]
    DEBUGGER_CORE --> BSD_IMPL["BSD implementations"]
```

The build system automatically configures architecture-specific code and platform-specific implementations based on the target system.

**Sources:** [CMakeLists.txt:103-105](), [src/CMakeLists.txt:244](), [plugins/CMakeLists.txt:5-24]()

## Building from Source

### Basic Build (Development)

For development or running from the build directory:

```bash
mkdir build
cd build
cmake ..
make
./edb
```

This creates a build that can run directly from the build directory without installation.

### Installation Build

For system-wide installation:

```bash
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make
sudo make install
edb
```

### Platform-Specific Configuration

The build system automatically detects your platform and architecture, configuring appropriate preprocessor definitions:

| Platform | Definitions | Include Paths |
|----------|-------------|---------------|
| Linux | Target-specific macros | `include/os/unix/linux` |
| Windows | Target-specific macros | `include/os/win32` |
| FreeBSD | Target-specific macros | `include/os/unix` |

| Architecture | Definitions | Include Paths |
|--------------|-------------|---------------|
| x86 | `EDB_X86`, `EDB_IS_32_BIT=true` | `include/arch/x86-generic` |
| x86-64 | `EDB_X86_64`, `EDB_IS_64_BIT=true` | `include/arch/x86-generic` |
| ARM32 | `EDB_ARM32`, `EDB_IS_32_BIT=true` | `include/arch/arm-generic` |
| ARM64 | `EDB_ARM64`, `EDB_IS_64_BIT=true` | `include/arch/arm-generic` |

**Sources:** [CMakeLists.txt:63-92](), [README.md:52-73]()

## Plugin System Initialization

edb's functionality is built around a plugin architecture. Understanding the plugin loading process is essential for troubleshooting startup issues.

### Plugin Loading Sequence

```mermaid
sequenceDiagram
    participant MAIN as "main()"
    participant LOADER as "load_plugins()"
    participant CORE as "DebuggerCore"
    participant PLUGINS as "Other Plugins"
    participant DEBUGGER as "Debugger Class"
    
    MAIN->>LOADER: "load_plugins(config.plugin_path)"
    LOADER->>CORE: "Load DebuggerCore plugin"
    CORE->>LOADER: "Register as IDebugger"
    LOADER->>PLUGINS: "Load additional plugins"
    PLUGINS->>LOADER: "Register as IPlugin"
    MAIN->>DEBUGGER: "Create main window"
    DEBUGGER->>CORE: "Initialize debugging backend"
```

The `load_plugins()` function in `main.cpp` searches for shared libraries in the plugin directory and attempts to load them. The DebuggerCore plugin must load successfully for edb to function.

### Plugin Directory Resolution

The plugin loading follows this search order:
1. Path specified in configuration (`edb::v1::config().plugin_path`)
2. Directory relative to executable (`plugins/` in build directory)
3. System installation path (`/usr/local/lib/edb` by default)

**Sources:** [src/main.cpp:113-147](), [src/main.cpp:322-323](), [CMakeLists.txt:278-283]()

## First Run and Configuration

### Command Line Options

edb supports several command line options for different debugging scenarios:

```bash
# Attach to running process
edb --attach <pid>

# Launch program for debugging  
edb --run <program> [args...]

# Redirect program I/O
edb --stdin <file> --stdout <file> --run <program>

# Version information
edb --version
edb --dump-version
```

### Initial Plugin Configuration

On first run, if the DebuggerCore plugin cannot be loaded, edb displays a configuration dialog. This typically happens when:
- Plugin path is incorrectly configured
- Required dependencies are missing
- Architecture mismatch between edb and plugins

The configuration dialog (`edb::v1::dialog_options()`) allows you to specify the correct plugin directory path.

### Session Management

edb automatically creates session files for each debugged program, storing:
- Breakpoints and comments
- Plugin-specific state
- UI layout preferences

Session files use JSON format and are stored alongside the debugged executable with a `.edb` extension.

**Sources:** [src/main.cpp:63-89](), [src/main.cpp:169-185](), [src/session/SessionManager.cpp:117-150]()

## Basic Debugging Workflow

### Starting a Debugging Session

1. **Launch edb**: Run `edb` from command line or desktop
2. **Load target**: Use File → Open or `--run` parameter
3. **Set breakpoints**: Click in disassembly view margin
4. **Start execution**: Press F9 or use Debug menu
5. **Examine state**: Use register and memory views

### Essential UI Components

| Component | Purpose | Plugin |
|-----------|---------|--------|
| Disassembly View | Main code view and control | Core UI |
| Register View | CPU register display/editing | ODbgRegisterView |
| Memory View | Raw memory examination | Core UI |
| Stack View | Call stack and local variables | Core UI |

### Plugin Integration

The main debugger window (`Debugger` class) integrates with plugins through the `edb::v1` API. Essential plugins include:

- **DebuggerCore**: Platform-specific debugging backend
- **ODbgRegisterView**: Register display and editing
- **Analyzer**: Code analysis and function detection
- **References**: Cross-reference analysis

**Sources:** [src/main.cpp:156-194](), [src/Debugger.h](), [plugins/ODbgRegisterView/Plugin.h]()

## Troubleshooting

### Common Build Issues

**Missing submodules**: Ensure `git submodule update --init --recursive` was run
**Qt version**: Verify Qt5 >= 5.9 is installed and in PATH
**Capstone**: Install development packages (`libcapstone-dev` on Ubuntu/Debian)

### Runtime Issues

**Plugin loading failures**: Check plugin path in configuration
**Permission denied**: Ensure ptrace permissions on Linux (`echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope`)
**Architecture mismatch**: Verify edb and target have compatible architectures

### Platform-Specific Notes

**Linux**: Requires ptrace permissions for debugging
**Windows**: Requires Debug API access rights
**macOS**: May require additional security permissions

The build system includes platform detection that configures appropriate backends automatically.

**Sources:** [CMakeLists.txt:23-25](), [README.md:45-50](), [src/main.cpp:169-185]()

---

# Page: Core Architecture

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

# Page: Main Application

# Main Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Configuration.h](include/Configuration.h)
- [include/Theme.h](include/Theme.h)
- [include/edb.h](include/edb.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/FasLoader/Fas/fas.txt](plugins/FasLoader/Fas/fas.txt)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [src/Configuration.cpp](src/Configuration.cpp)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/DialogOptions.cpp](src/DialogOptions.cpp)
- [src/DialogOptions.ui](src/DialogOptions.ui)
- [src/Theme.cpp](src/Theme.cpp)
- [src/edb.cpp](src/edb.cpp)
- [src/main.cpp](src/main.cpp)
- [src/res/translations/.gitkeep](src/res/translations/.gitkeep)
- [src/res/translations/edb_zh_CN.ts](src/res/translations/edb_zh_CN.ts)
- [src/session/SessionError.cpp](src/session/SessionError.cpp)
- [src/session/SessionError.h](src/session/SessionError.h)
- [src/session/SessionManager.cpp](src/session/SessionManager.cpp)
- [src/session/SessionManager.h](src/session/SessionManager.h)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This page covers the primary debugger application, its main UI components, and the core API that ties everything together. The main application provides the central user interface and coordinates between the debugging backend, UI components, and plugin system.

For information about the plugin architecture, see [Plugin System](#3.2). For details about platform-specific debugging implementations, see [Platform Support](#4).

## Application Entry Point

The edb debugger application starts in `main.cpp`, which handles initialization, plugin loading, and launching the main debugger window.

### Application Initialization Flow

```mermaid
flowchart TD
    Start["main()"] --> QApp["Create QApplication"]
    QApp --> Config["Load Configuration"]
    Config --> LoadPlugins["load_plugins()"]
    LoadPlugins --> Core["Find DebuggerCore plugin"]
    Core --> Theme["Apply Theme"]
    Theme --> Debugger["Create Debugger window"]
    Debugger --> Show["Show main window"]
    Show --> Args["Process launch arguments"]
    Args --> Exec["QApplication::exec()"]
```

**Application Startup and Plugin Loading**

The application follows this initialization sequence:

1. **Qt Application Setup**: Creates `QApplication` and configures organization settings
2. **Plugin Discovery**: Scans the plugin directory and loads shared libraries
3. **Core Plugin Registration**: Identifies and registers the `IDebugger` implementation
4. **Theme Application**: Loads and applies the user-selected theme
5. **Main Window Creation**: Instantiates the `Debugger` class (main window)
6. **Argument Processing**: Handles command-line arguments for attaching or running programs

Sources: [src/main.cpp:293-394](), [src/main.cpp:113-147]()

## The Debugger Class

The `Debugger` class serves as the main application window and central coordinator for all debugging operations. It inherits from both `QMainWindow` for UI functionality and `IDebugEventHandler` for processing debug events.

### Core Components Architecture

```mermaid
flowchart TB
    subgraph "Debugger Main Window"
        Debugger["Debugger class<br/>(QMainWindow + IDebugEventHandler)"]
        CPUView["cpuView_<br/>(QDisassemblyView*)"]
        DataTabs["tabWidget_<br/>(TabWidget*)"]
        StackView["stackView_<br/>(QHexView*)"]
        ListView["listView_<br/>(QListView*)"]
    end
    
    subgraph "UI Management"
        Actions["Action handlers<br/>(menu/toolbar)"]
        Dialogs["Dialog management<br/>(options, attach, etc)"]
        StatusBar["status_<br/>(QLabel*)"]
    end
    
    subgraph "Debug State"
        GuiState["guiState_<br/>(Running/Paused/Terminated)"]
        RecentFiles["recentFileManager_<br/>(RecentFileManager*)"]
        Timer["timer_<br/>(QTimer*)"]
    end
    
    Debugger --> CPUView
    Debugger --> DataTabs  
    Debugger --> StackView
    Debugger --> ListView
    Debugger --> Actions
    Debugger --> Dialogs
    Debugger --> StatusBar
    Debugger --> GuiState
    Debugger --> RecentFiles
    Debugger --> Timer
```

**Key Responsibilities**

The `Debugger` class manages:

- **UI Layout**: Coordinates the main disassembly view, data tabs, stack view, and other panels
- **Menu and Toolbar Actions**: Handles user commands like run, step, breakpoint management
- **Debug Event Processing**: Receives and processes debug events from the debugging backend  
- **State Management**: Tracks GUI state (running/paused/terminated) and updates UI accordingly
- **Dialog Coordination**: Manages various dialogs for options, attach, memory regions, etc.

Sources: [src/Debugger.h:63-98](), [src/Debugger.cpp:366-504]()

### Main UI Components

The debugger window contains several key UI components:

| Component | Type | Purpose |
|-----------|------|---------|
| `cpuView_` | `QDisassemblyView*` | Main disassembly display |
| `tabWidget_` | `TabWidget*` | Tabbed data/memory views |
| `stackView_` | `QHexView*` | Stack memory display |
| `listView_` | `QListView*` | Instruction details |
| `logger_` | `QPlainTextEdit*` | Debug logging output |

Sources: [src/Debugger.h:302-310]()

## Core API (edb::v1)

The `edb::v1` namespace provides the primary API for interacting with the debugger from plugins and internal components. It acts as a facade that coordinates between the UI, debugging backend, and various managers.

### API Organization

```mermaid
flowchart LR
    subgraph "edb::v1 Core API"
        Globals["Global Pointers<br/>debugger_core<br/>debugger_ui"]
        Managers["Manager Access<br/>memory_regions()<br/>symbol_manager()<br/>arch_processor()"]
        Navigation["UI Navigation<br/>jump_to_address()<br/>dump_data()<br/>dump_stack()"]
        Breakpoints["Breakpoint Management<br/>create_breakpoint()<br/>remove_breakpoint()<br/>toggle_breakpoint()"]
        Expressions["Expression Evaluation<br/>eval_expression()<br/>get_variable()<br/>get_value()"]
        Utils["Utility Functions<br/>format_pointer()<br/>get_instruction_bytes()<br/>find_function_symbol()"]
    end
    
    Globals --> UI["Main Window"]
    Globals --> Backend["Debug Backend"]
    Managers --> MemMgr["MemoryRegions"]
    Managers --> SymMgr["SymbolManager"] 
    Managers --> ArchProc["ArchProcessor"]
    Navigation --> UI
    Breakpoints --> Backend
    Expressions --> Backend
    Utils --> Backend
```

**Core API Categories**

1. **Global Access**: Provides access to the main debugger core and UI instances
2. **Manager Interfaces**: Singleton access to memory, symbol, and architecture managers  
3. **UI Navigation**: Functions to control what the UI displays
4. **Debugging Operations**: Breakpoint management, expression evaluation
5. **Utility Functions**: Common operations like formatting, instruction parsing

Sources: [include/edb.h:71-232](), [src/edb.cpp:150-892]()

### Global State Management

The API maintains key global state through static variables:

```cpp
// Core global pointers (from edb.h)
extern IDebugger *debugger_core;  // Backend debugging implementation
extern QWidget *debugger_ui;      // Main UI window pointer
```

These are initialized during application startup and provide consistent access throughout the application lifecycle.

Sources: [include/edb.h:74-75](), [src/edb.cpp:60-61]()

## QDisassemblyView Widget

The `QDisassemblyView` class is a custom widget that provides the main disassembly display. It inherits from `QAbstractScrollArea` and implements sophisticated disassembly rendering with syntax highlighting, navigation, and interactive features.

### Disassembly View Architecture

```mermaid
flowchart TB
    subgraph "QDisassemblyView"
        View["QDisassemblyView<br/>(QAbstractScrollArea)"]
        Instructions["instructions_<br/>(vector<Instruction>)"]
        Addresses["showAddresses_<br/>(QVector<address_t>)"]
        Region["region_<br/>(shared_ptr<IRegion>)"]
        History["history_<br/>(NavigationHistory)"]
    end
    
    subgraph "Rendering Components"
        Highlighter["highlighter_<br/>(SyntaxHighlighter*)"]
        Cache["syntaxCache_<br/>(QCache<QString,QPixmap>)"]
        Themes["Color themes<br/>(address, filling, etc)"]
    end
    
    subgraph "Interactive Features" 
        Selection["selectedInstructionAddress_"]
        Comments["comments_<br/>(QHash<address_t,QString>)"]
        Breakpoints["Breakpoint rendering"]
        Navigation["Navigation history"]
    end
    
    View --> Instructions
    View --> Addresses
    View --> Region
    View --> History
    View --> Highlighter
    View --> Cache
    View --> Themes
    View --> Selection
    View --> Comments
    View --> Breakpoints
    View --> Navigation
```

**Key Features**

- **Instruction Disassembly**: Renders assembly instructions with proper formatting
- **Syntax Highlighting**: Color-codes different instruction components (registers, constants, etc.)
- **Interactive Navigation**: Supports keyboard/mouse navigation, history tracking
- **Breakpoint Visualization**: Shows breakpoint indicators and current execution position
- **Comment System**: Allows users to add annotations to specific addresses
- **Performance Optimization**: Uses caching for rendered syntax-highlighted text

Sources: [src/widgets/QDisassemblyView.h:45-207](), [src/widgets/QDisassemblyView.cpp:148-178]()

### Instruction Rendering Pipeline

```mermaid
flowchart LR
    Memory["Read Memory"] --> Decode["Decode Instructions"]
    Decode --> Format["Format Assembly"]
    Format --> Highlight["Apply Syntax Highlighting"] 
    Highlight --> Cache["Cache Rendered Pixels"]
    Cache --> Display["Paint to Screen"]
    
    Comments["User Comments"] --> Display
    Breakpoints["Breakpoint Indicators"] --> Display
    Selection["Current Selection"] --> Display
```

The disassembly view implements a sophisticated rendering pipeline that reads raw memory, decodes instructions, applies formatting and syntax highlighting, and efficiently renders the result to screen.

Sources: [src/widgets/QDisassemblyView.cpp:728-772](), [src/widgets/QDisassemblyView.cpp:610-692]()

## Configuration System

The `Configuration` class manages all user preferences and settings for the debugger. It provides a centralized way to access and modify configuration options.

### Configuration Categories

```mermaid
flowchart TD
    subgraph "Configuration Class"
        Config["Configuration<br/>(QObject)"]
        Settings["QSettings integration"]
        Notify["Change notifications"]
    end
    
    subgraph "Setting Categories"
        General["General<br/>close_behavior<br/>startup_window_location"]
        Appearance["Appearance<br/>fonts, themes<br/>data display options"]
        Debugging["Debugging<br/>breakpoint settings<br/>terminal options"]
        Disassembly["Disassembly<br/>syntax preferences<br/>display options"]
        Directories["Directories<br/>plugin_path<br/>symbol_path<br/>session_path"]
    end
    
    Config --> Settings
    Config --> Notify
    Config --> General
    Config --> Appearance  
    Config --> Debugging
    Config --> Disassembly
    Config --> Directories
```

**Configuration Management**

The configuration system:

- **Persistent Storage**: Uses Qt's `QSettings` for cross-platform configuration storage
- **Change Notification**: Emits `settingsUpdated()` signal when configuration changes
- **Default Values**: Provides sensible defaults for all settings
- **Validation**: Normalizes and validates configuration values on load

Sources: [include/Configuration.h:28-122](), [src/Configuration.cpp:69-297]()

## Component Integration

The main application components work together through well-defined interfaces and the central `edb::v1` API.

### Inter-Component Communication

```mermaid
flowchart TB
    subgraph "User Actions"
        MenuBar["Menu/Toolbar Actions"]
        Shortcuts["Keyboard Shortcuts"]
        Mouse["Mouse Interactions"]
    end
    
    subgraph "Debugger Window"
        EventHandlers["Action Handlers<br/>(mnuCPU*, on_action*)"]
        StateManager["GUI State Management<br/>(updateMenuState)"]
    end
    
    subgraph "Core API Layer"
        API["edb::v1 functions"]
        Events["Debug Event System"]
    end
    
    subgraph "Backend/UI Updates"
        Backend["Debugger Core"]
        UIUpdate["UI Refresh<br/>(updateUi, repaint_cpu_view)"]
    end
    
    MenuBar --> EventHandlers
    Shortcuts --> EventHandlers
    Mouse --> EventHandlers
    
    EventHandlers --> API
    StateManager --> UIUpdate
    
    API --> Backend
    Events --> StateManager
    Backend --> Events
    
    UIUpdate --> CPUView["QDisassemblyView"]
    UIUpdate --> DataViews["Data Tabs"]
    UIUpdate --> StackView["Stack View"]
```

**Integration Points**

1. **User Input Processing**: Menu actions and shortcuts are handled by `Debugger` class methods
2. **API Translation**: UI operations are translated to `edb::v1` API calls
3. **Event Propagation**: Debug events flow from backend through event handlers to UI updates
4. **State Synchronization**: GUI state is kept in sync with debugging backend state

Sources: [src/Debugger.cpp:537-594](), [src/Debugger.cpp:2970-3023]()

The main application serves as the central coordination point that ties together the debugging backend, plugin system, and user interface into a cohesive debugging environment. Through its layered architecture and well-defined APIs, it provides both a powerful user interface and a flexible platform for extensibility.

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/BasicBlock.h](include/BasicBlock.h)
- [include/Function.h](include/Function.h)
- [include/IAnalyzer.h](include/IAnalyzer.h)
- [include/QtHelper.h](include/QtHelper.h)
- [include/edb.h](include/edb.h)
- [include/util/Container.h](include/util/Container.h)
- [include/util/Integer.h](include/util/Integer.h)
- [plugins/Analyzer/Analyzer.cpp](plugins/Analyzer/Analyzer.cpp)
- [plugins/Analyzer/Analyzer.h](plugins/Analyzer/Analyzer.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [plugins/ODbgRegisterView/Plugin.cpp](plugins/ODbgRegisterView/Plugin.cpp)
- [plugins/ODbgRegisterView/Plugin.h](plugins/ODbgRegisterView/Plugin.h)
- [plugins/ODbgRegisterView/RegisterView.cpp](plugins/ODbgRegisterView/RegisterView.cpp)
- [plugins/ODbgRegisterView/RegisterView.h](plugins/ODbgRegisterView/RegisterView.h)
- [src/BasicBlock.cpp](src/BasicBlock.cpp)
- [src/BinaryString.cpp](src/BinaryString.cpp)
- [src/ByteShiftArray.cpp](src/ByteShiftArray.cpp)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/Function.cpp](src/Function.cpp)
- [src/edb.cpp](src/edb.cpp)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This document covers the plugin architecture in edb, including plugin interfaces, lifecycle management, registration mechanisms, and integration points with the main application. The plugin system enables extensible functionality through dynamically loaded components that can provide UI elements, analysis capabilities, and debugging tools.

For information about the main application architecture, see [Main Application](#3.1). For details about specific plugin implementations, see [Plugin Reference](#7).

## Architecture Overview

The edb plugin system follows a modular design where plugins implement standard interfaces and are dynamically discovered and loaded by the main application. The system supports multiple plugin types with different capabilities and integration points.

### Plugin System Architecture

```mermaid
graph TB
    subgraph "Main Application"
        DEBUGGER["Debugger<br/>(Main Window)"]
        PLUGIN_MGR["Plugin Management<br/>edb::v1::plugin_list()"]
        EDB_API["edb::v1 API<br/>Global Functions"]
    end
    
    subgraph "Plugin Interfaces"
        IPLUGIN["IPlugin<br/>Base Interface"]
        IANALYZER["IAnalyzer<br/>Code Analysis"]
        IDEBUGGER["IDebugger<br/>Debug Backend"]
        IDEBUGEVENT["IDebugEventHandler<br/>Event Processing"]
    end
    
    subgraph "Core Plugin Types"
        DEBUGGER_CORE["DebuggerCore<br/>Essential Backend"]
        REGISTER_VIEW["ODbgRegisterView<br/>Register Display"]
        ANALYZER_PLUGIN["Analyzer<br/>Code Analysis"]
        ASSEMBLER["Assembler<br/>Inline Assembly"]
    end
    
    subgraph "Plugin Integration Points"
        MENUS["Menu System<br/>QMenu Integration"]
        CONTEXT_MENUS["Context Menus<br/>CPU/Stack/Register"]
        OPTIONS["Options Pages<br/>Configuration UI"]
        DOCKS["Dock Widgets<br/>UI Components"]
    end
    
    DEBUGGER --> PLUGIN_MGR
    PLUGIN_MGR --> IPLUGIN
    
    IPLUGIN --> IANALYZER
    IPLUGIN --> IDEBUGGER
    IPLUGIN --> IDEBUGEVENT
    
    DEBUGGER_CORE -.-> IDEBUGGER
    REGISTER_VIEW -.-> IPLUGIN
    ANALYZER_PLUGIN -.-> IANALYZER
    ASSEMBLER -.-> IPLUGIN
    
    IPLUGIN --> MENUS
    IPLUGIN --> CONTEXT_MENUS
    IPLUGIN --> OPTIONS
    IPLUGIN --> DOCKS
    
    EDB_API <--> DEBUGGER_CORE
    EDB_API <--> ANALYZER_PLUGIN
```

Sources: [src/Debugger.cpp:861-900](), [src/edb.cpp:105-112](), [plugins/ODbgRegisterView/Plugin.cpp:41-122](), [plugins/Analyzer/Analyzer.cpp:168-227]()

## Plugin Interfaces and Lifecycle

### Base Plugin Interface

All plugins must implement the `IPlugin` interface which provides the foundation for plugin discovery, initialization, and integration. The interface defines standard methods for plugin lifecycle management and UI integration.

### Plugin Lifecycle Management

```mermaid
graph TD
    DISCOVERY["Plugin Discovery<br/>Qt Plugin Loading"]
    REGISTRATION["Plugin Registration<br/>register_plugin()"]
    INITIALIZATION["Plugin Initialization<br/>privateInit()"]
    SETUP["Plugin Setup<br/>finishPluginSetup()"]
    MENU_INTEGRATION["Menu Integration<br/>menu(), contextMenus()"]
    OPTIONS_INTEGRATION["Options Integration<br/>optionsPage()"]
    RUNTIME["Runtime Operation<br/>Event Handling"]
    FINALIZATION["Plugin Finalization<br/>fini()"]
    
    DISCOVERY --> REGISTRATION
    REGISTRATION --> INITIALIZATION
    INITIALIZATION --> SETUP
    SETUP --> MENU_INTEGRATION
    SETUP --> OPTIONS_INTEGRATION
    MENU_INTEGRATION --> RUNTIME
    OPTIONS_INTEGRATION --> RUNTIME
    RUNTIME --> FINALIZATION
```

The plugin lifecycle follows these phases:

1. **Discovery**: Qt's plugin system discovers plugins in the plugins directory
2. **Registration**: Plugins are registered through `register_plugin()` 
3. **Initialization**: Each plugin's `privateInit()` method is called
4. **Setup**: `finishPluginSetup()` integrates plugins with the UI
5. **Runtime**: Plugins respond to events and user interactions
6. **Finalization**: `fini()` is called during application shutdown

Sources: [src/Debugger.cpp:496-497](), [src/Debugger.cpp:512-516](), [src/Debugger.cpp:861-900](), [src/edb.cpp:105-112]()

## Plugin Registration and Loading

### Plugin Registration Process

The plugin system uses Qt's plugin loading mechanism combined with a custom registration system:

```mermaid
graph LR
    QT_LOADER["Qt Plugin Loader<br/>QPluginLoader"]
    REGISTER_FUNC["register_plugin()<br/>edb::internal"]
    PLUGIN_MAP["g_GeneralPlugins<br/>QMap<QString, QObject*>"]
    PLUGIN_LIST["plugin_list()<br/>edb::v1 API"]
    
    QT_LOADER --> REGISTER_FUNC
    REGISTER_FUNC --> PLUGIN_MAP
    PLUGIN_MAP --> PLUGIN_LIST
```

The registration process ensures each plugin is loaded once and provides a central registry for plugin access. The `register_plugin()` function prevents duplicate registration and maintains the plugin list.

Sources: [src/edb.cpp:105-112](), [src/edb.cpp:181-183]()

### Plugin Discovery

Plugins are discovered through the standard Qt plugin mechanism. Each plugin must:
- Implement the `IPlugin` interface
- Use `Q_INTERFACES(IPlugin)` macro
- Include `Q_PLUGIN_METADATA` with appropriate IID
- Be compiled as a shared library in the plugins directory

Sources: [plugins/ODbgRegisterView/Plugin.h:28-34](), [plugins/Analyzer/Analyzer.h:41-46]()

## Plugin Integration Points

### Menu System Integration

Plugins can contribute to the application's menu system through multiple mechanisms:

| Integration Point | Method | Usage |
|-------------------|--------|-------|
| Main Menu | `menu(QWidget *parent)` | Adds plugin-specific menu to menu bar |
| CPU Context Menu | `cpuContextMenu()` | Adds actions to CPU view context menu |
| Register Context Menu | `registerContextMenu()` | Adds actions to register view context menu |
| Stack Context Menu | `stackContextMenu()` | Adds actions to stack view context menu |
| Data Context Menu | `dataContextMenu()` | Adds actions to data view context menu |

### Plugin Menu Integration Process

```mermaid
graph TD
    FINISH_SETUP["finishPluginSetup()"]
    ITERATE_PLUGINS["Iterate Plugin List"]
    GET_MENU["plugin->menu(this)"]
    ADD_TO_MENUBAR["ui.menu_Plugins->addMenu()"]
    GET_CONTEXT_MENUS["plugin->cpuContextMenu()"]
    SETUP_SHORTCUTS["Setup Keyboard Shortcuts"]
    GET_OPTIONS["plugin->optionsPage()"]
    ADD_TO_OPTIONS["options->addOptionsPage()"]
    
    FINISH_SETUP --> ITERATE_PLUGINS
    ITERATE_PLUGINS --> GET_MENU
    GET_MENU --> ADD_TO_MENUBAR
    ITERATE_PLUGINS --> GET_CONTEXT_MENUS
    GET_CONTEXT_MENUS --> SETUP_SHORTCUTS
    ITERATE_PLUGINS --> GET_OPTIONS
    GET_OPTIONS --> ADD_TO_OPTIONS
```

Sources: [src/Debugger.cpp:872-899]()

### Options Page Integration

Plugins can provide configuration interfaces by implementing `optionsPage()`. These pages are automatically integrated into the main options dialog during the plugin setup phase.

Sources: [src/Debugger.cpp:879-884]()

## Core Plugin Types

### Analysis Plugins (IAnalyzer)

Analysis plugins implement the `IAnalyzer` interface to provide code analysis capabilities:

```mermaid
graph TB
    IANALYZER["IAnalyzer Interface"]
    ANALYZER_IMPL["Analyzer Plugin<br/>Implementation"]
    FUNCTION_MAP["FunctionMap<br/>QMap<address_t, Function>"]
    BASIC_BLOCKS["BasicBlock Analysis"]
    XREF_ANALYSIS["Cross-Reference Analysis"]
    
    ANALYZER_IMPL -.-> IANALYZER
    ANALYZER_IMPL --> FUNCTION_MAP
    ANALYZER_IMPL --> BASIC_BLOCKS
    ANALYZER_IMPL --> XREF_ANALYSIS
    
    subgraph "Analysis Methods"
        ANALYZE["analyze(region)"]
        FIND_FUNCTION["findContainingFunction()"]
        GET_FUNCTIONS["functions()"]
        INVALIDATE["invalidateAnalysis()"]
    end
    
    IANALYZER --> ANALYZE
    IANALYZER --> FIND_FUNCTION
    IANALYZER --> GET_FUNCTIONS
    IANALYZER --> INVALIDATE
```

Key analysis plugin capabilities:
- Function detection and analysis
- Basic block identification
- Cross-reference tracking
- Code categorization
- Symbol resolution assistance

Sources: [include/IAnalyzer.h:33-58](), [plugins/Analyzer/Analyzer.h:41-119](), [plugins/Analyzer/Analyzer.cpp:168-227]()

### UI Plugins

UI plugins extend the debugger interface with specialized views and tools:

#### Register View Plugin

The `ODbgRegisterView` plugin provides advanced register visualization:

```mermaid
graph TB
    PLUGIN["ODbgRegisterView::Plugin"]
    REGISTER_VIEW["ODBRegView<br/>Register Display Widget"]
    DOCK_WIDGET["QDockWidget<br/>Dockable Container"]
    MODEL["RegisterViewModelBase::Model"]
    
    PLUGIN --> REGISTER_VIEW
    REGISTER_VIEW --> DOCK_WIDGET
    REGISTER_VIEW --> MODEL
    
    subgraph "Register Groups"
        GPR["General Purpose Registers"]
        FPU["Floating Point Registers"]
        SIMD["SIMD/Vector Registers"]
        FLAGS["Status Flags"]
    end
    
    REGISTER_VIEW --> GPR
    REGISTER_VIEW --> FPU
    REGISTER_VIEW --> SIMD
    REGISTER_VIEW --> FLAGS
```

Sources: [plugins/ODbgRegisterView/Plugin.cpp:41-122](), [plugins/ODbgRegisterView/RegisterView.cpp:233-533]()

## Event System Integration

### Debug Event Handling

Plugins can participate in the debug event system by implementing `IDebugEventHandler`:

```mermaid
graph LR
    DEBUG_EVENT["IDebugEvent<br/>Debug Event"]
    EVENT_HANDLERS["DebugEventHandlers<br/>g_DebugEventHandlers"]
    PLUGIN_HANDLER["Plugin Event Handler<br/>IDebugEventHandler"]
    EVENT_STATUS["EventStatus<br/>Return Value"]
    
    DEBUG_EVENT --> EVENT_HANDLERS
    EVENT_HANDLERS --> PLUGIN_HANDLER
    PLUGIN_HANDLER --> EVENT_STATUS
    
    subgraph "Event Types"
        BREAKPOINT["Breakpoint Events"]
        STEP["Step Events"]
        SIGNAL["Signal Events"]
        PROCESS["Process Events"]
    end
    
    DEBUG_EVENT --> BREAKPOINT
    DEBUG_EVENT --> STEP
    DEBUG_EVENT --> SIGNAL
    DEBUG_EVENT --> PROCESS
```

Event handlers can modify debugger behavior by returning appropriate `EventStatus` values to continue, stop, or pass events to other handlers.

Sources: [src/edb.cpp:245-263]()

## Plugin Examples

### Analyzer Plugin Implementation

The Analyzer plugin demonstrates advanced plugin capabilities:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Function Analysis | `collectFunctions()` | Identifies function boundaries |
| Symbol Integration | `bonusSymbols()` | Incorporates symbol information |
| User Markup | `markFunctionStart()` | Allows manual function marking |
| Cross-References | `showXrefs()` | Displays reference relationships |
| UI Integration | Menu and context menus | Provides user interaction |

Sources: [plugins/Analyzer/Analyzer.cpp:364-373](), [plugins/Analyzer/Analyzer.cpp:339-358]()

### Assembler Plugin

The Assembler plugin shows integration with external tools:
- Provides inline assembly capabilities
- Integrates with external assemblers (YASM, NASM)
- Demonstrates custom dialog integration
- Shows temporary file handling for tool integration

Sources: [plugins/Assembler/DialogAssembler.cpp:128-288]()

## Plugin Development Guidelines

### Interface Implementation

Plugins must implement required interface methods and use proper Qt plugin macros:

```cpp
class MyPlugin : public QObject, public IPlugin {
    Q_OBJECT
    Q_INTERFACES(IPlugin)
    Q_PLUGIN_METADATA(IID "edb.IPlugin/1.0")
    
    // Implement required methods
    QMenu *menu(QWidget *parent = nullptr) override;
    void privateInit() override;
    // etc.
};
```

### Resource Management

Plugins should properly manage resources and cleanup in the `fini()` method, as demonstrated in the register view plugin's destructor cleanup.

Sources: [plugins/ODbgRegisterView/Plugin.h:28-34](), [src/Debugger.cpp:512-516]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/FloatX.h](include/FloatX.h)
- [include/IState.h](include/IState.h)
- [include/Register.h](include/Register.h)
- [include/RegisterViewModelBase.h](include/RegisterViewModelBase.h)
- [include/State.h](include/State.h)
- [include/Status.h](include/Status.h)
- [include/Types.h](include/Types.h)
- [include/Util.h](include/Util.h)
- [include/Value.h](include/Value.h)
- [include/util/Float.h](include/util/Float.h)
- [src/FloatX.cpp](src/FloatX.cpp)
- [src/Register.cpp](src/Register.cpp)
- [src/RegisterViewModelBase.cpp](src/RegisterViewModelBase.cpp)
- [src/State.cpp](src/State.cpp)
- [src/arch/x86-generic/RegisterViewModel.cpp](src/arch/x86-generic/RegisterViewModel.cpp)
- [src/arch/x86-generic/RegisterViewModel.h](src/arch/x86-generic/RegisterViewModel.h)

</details>



This document describes how edb manages and maintains the state of debugged processes, including CPU registers, floating-point unit state, and SIMD registers. State management in edb is built around a layered architecture that separates platform-independent interfaces from architecture-specific implementations.

For information about the plugin system that provides platform-specific state implementations, see [Plugin System](#3.2). For details about platform-specific debugging implementations, see [Platform Support](#4).

## Overview

The state management system provides a unified interface for accessing and modifying the execution state of debugged processes. It handles multiple types of state including general-purpose registers, instruction pointers, flags registers, floating-point registers, and SIMD registers across different CPU architectures.

## Core State Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        UI["User Interface"]
        DEBUGGER["Debugger Main Window"]
    end
    
    subgraph "State Abstraction Layer"
        STATE["State Class<br/>Value Semantics Wrapper"]
        ISTATE["IState Interface<br/>Platform Contract"]
        REGISTER["Register Class<br/>Individual Register Abstraction"]
    end
    
    subgraph "View Model Layer"
        MODEL_BASE["RegisterViewModelBase::Model<br/>UI State Representation"]
        ARCH_MODEL["Architecture-Specific Models<br/>RegisterViewModel"]
        CATEGORIES["Register Categories<br/>GPR, FPU, SIMD, etc."]
    end
    
    subgraph "Platform Implementation"
        PLATFORM_STATE["PlatformState<br/>OS-Specific Implementation"]
        DEBUGGER_CORE["DebuggerCore Plugin<br/>Platform Backend"]
    end
    
    UI --> STATE
    DEBUGGER --> MODEL_BASE
    STATE --> ISTATE
    STATE --> REGISTER
    MODEL_BASE --> ARCH_MODEL
    ARCH_MODEL --> CATEGORIES
    
    ISTATE -.-> PLATFORM_STATE
    PLATFORM_STATE --> DEBUGGER_CORE
    
    MODEL_BASE --> STATE
    
    style STATE fill:#e1f5fe
    style ISTATE fill:#f3e5f5
    style REGISTER fill:#e8f5e8
    style MODEL_BASE fill:#fff3e0
```

The state management system consists of four main layers:

| Layer | Purpose | Key Classes |
|-------|---------|-------------|
| Application Layer | User interface and main debugger logic | UI components, main debugger window |
| State Abstraction | Platform-independent state interface | `State`, `IState`, `Register` |
| View Model Layer | UI representation and register organization | `RegisterViewModelBase::Model`, architecture-specific models |
| Platform Implementation | OS and architecture-specific state handling | Platform-specific `IState` implementations |

Sources: [include/State.h:1-100](), [include/IState.h:1-82](), [include/Register.h:1-142](), [include/RegisterViewModelBase.h:1-554]()

## State Class and Register Management

```mermaid
graph LR
    subgraph "State Management Core"
        STATE["State<br/>Value Semantics"]
        ISTATE_IMPL["std::unique_ptr&lt;IState&gt;<br/>impl_"]
        
        STATE --> ISTATE_IMPL
    end
    
    subgraph "IState Interface Contract"
        ISTATE["IState Interface"]
        
        GP_REGS["gpRegister(n)<br/>General Purpose Registers"]
        INST_PTR["instructionPointer()<br/>Program Counter"]
        FLAGS_REG["flags() / flagsRegister()<br/>Status Flags"]
        DEBUG_REGS["debugRegister(n)<br/>Hardware Debug Registers"]
        ARCH_REGS["archRegister(type, n)<br/>Architecture-Specific"]
        FPU_REGS["fpuRegister(n)<br/>Floating Point"]
        
        ISTATE --> GP_REGS
        ISTATE --> INST_PTR
        ISTATE --> FLAGS_REG
        ISTATE --> DEBUG_REGS
        ISTATE --> ARCH_REGS
        ISTATE --> FPU_REGS
    end
    
    subgraph "Register Representation"
        REGISTER["Register Class"]
        REG_NAME["name_: QString"]
        REG_VALUE["value_: StoredType"]
        REG_TYPE["type_: Type"]
        REG_SIZE["bitSize_: size_t"]
        
        REGISTER --> REG_NAME
        REGISTER --> REG_VALUE
        REGISTER --> REG_TYPE
        REGISTER --> REG_SIZE
    end
    
    ISTATE_IMPL -.-> ISTATE
    GP_REGS --> REGISTER
    INST_PTR --> REGISTER
    FLAGS_REG --> REGISTER
    DEBUG_REGS --> REGISTER
    ARCH_REGS --> REGISTER
    FPU_REGS --> REGISTER
    
    style STATE fill:#e1f5fe
    style ISTATE fill:#f3e5f5
    style REGISTER fill:#e8f5e8
```

The `State` class provides value semantics around platform-specific `IState` implementations. Key operations include:

- **Register Access**: `value(regName)` and `operator[](regName)` for register lookup by name
- **State Manipulation**: `setRegister()`, `setInstructionPointer()`, `adjustStack()`
- **Specialized Access**: Architecture-specific methods for FPU, debug registers, etc.

The `Register` class encapsulates individual CPU registers with type information and value storage up to 256 bits.

Sources: [src/State.cpp:1-402](), [include/State.h:1-100](), [include/Register.h:31-142](), [src/Register.cpp:1-93]()

## Register View Model System

```mermaid
graph TB
    subgraph "Register View Model Hierarchy"
        MODEL_BASE["RegisterViewModelBase::Model<br/>QAbstractItemModel"]
        
        subgraph "Categories"
            CATEGORIES_HOLDER["CategoriesHolder<br/>Root Container"]
            CATEGORY["Category<br/>Register Group"]
            SIMD_CATEGORY["SIMDCategory<br/>Vector Register Group"]
            FPU_CATEGORY["FPUCategory<br/>Floating Point Group"]
        end
        
        subgraph "Register Items"
            ABSTRACT_REG["AbstractRegisterItem<br/>Base Register Item"]
            SIMPLE_REG["SimpleRegister&lt;T&gt;<br/>Basic Register"]
            FLAGS_REG["FlagsRegister&lt;T&gt;<br/>Bit Field Register"]
            SIMD_REG["SIMDRegister&lt;T&gt;<br/>Vector Register"]
            FPU_REG["FPURegister&lt;T&gt;<br/>Float Register"]
        end
        
        subgraph "Specialized Elements"
            BITFIELD["BitFieldItem&lt;T&gt;<br/>Individual Flag Bits"]
            SIMD_ELEMENT["SIMDSizedElement&lt;T&gt;<br/>Vector Components"]
            SIMD_FORMAT["SIMDFormatItem&lt;T&gt;<br/>Display Format"]
        end
    end
    
    MODEL_BASE --> CATEGORIES_HOLDER
    CATEGORIES_HOLDER --> CATEGORY
    CATEGORIES_HOLDER --> SIMD_CATEGORY
    CATEGORIES_HOLDER --> FPU_CATEGORY
    
    CATEGORY --> ABSTRACT_REG
    ABSTRACT_REG --> SIMPLE_REG
    ABSTRACT_REG --> FLAGS_REG
    ABSTRACT_REG --> SIMD_REG
    ABSTRACT_REG --> FPU_REG
    
    FLAGS_REG --> BITFIELD
    SIMD_REG --> SIMD_ELEMENT
    SIMD_ELEMENT --> SIMD_FORMAT
    
    style MODEL_BASE fill:#e1f5fe
    style CATEGORY fill:#f3e5f5
    style ABSTRACT_REG fill:#e8f5e8
```

The register view model system organizes register state for UI presentation with hierarchical categorization:

| Component | Purpose | Template Parameters |
|-----------|---------|-------------------|
| `SimpleRegister<T>` | Basic register storage | `T`: Storage type (value16, value32, etc.) |
| `FlagsRegister<T>` | Bit field registers with individual flag access | `T`: Underlying storage type |
| `SIMDRegister<T>` | Vector registers with multiple element formats | `T`: Vector width (value128, value256) |
| `FPURegister<T>` | Floating-point registers with format options | `T`: Float type (value80) |

Sources: [include/RegisterViewModelBase.h:473-554](), [src/RegisterViewModelBase.cpp:124-1403]()

## State Update and Synchronization Flow

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant MODEL as "RegisterViewModel"
    participant STATE as "State"
    participant ISTATE as "IState Implementation"
    participant DEBUGGER as "DebuggerCore"
    participant TARGET as "Target Process"
    
    Note over UI,TARGET: State Reading Flow
    
    UI->>MODEL: Request register display
    MODEL->>STATE: getState()
    STATE->>ISTATE: value(registerName)
    ISTATE->>DEBUGGER: Platform-specific read
    DEBUGGER->>TARGET: ptrace/Win32 API call
    TARGET-->>DEBUGGER: Register value
    DEBUGGER-->>ISTATE: Raw register data
    ISTATE-->>STATE: Register object
    STATE-->>MODEL: Register value
    MODEL->>MODEL: updateRegister()
    MODEL-->>UI: Display update
    
    Note over UI,TARGET: State Modification Flow
    
    UI->>MODEL: setData(new value)
    MODEL->>MODEL: setValue()
    MODEL->>STATE: setRegister()
    STATE->>ISTATE: setRegister()
    ISTATE->>DEBUGGER: Platform-specific write
    DEBUGGER->>TARGET: ptrace/Win32 API call
    TARGET-->>DEBUGGER: Success/failure
    DEBUGGER-->>ISTATE: Result
    ISTATE-->>STATE: Updated state
    STATE-->>MODEL: Verification
    MODEL-->>UI: Change confirmation
```

State updates follow a bidirectional flow between the UI and target process:

1. **Reading State**: UI requests trigger a chain from view model → State → IState → platform backend → target process
2. **Modifying State**: User changes propagate through the same chain in reverse, with verification
3. **Change Detection**: The view model tracks previous values to highlight modified registers

Sources: [src/RegisterViewModelBase.cpp:69-122](), [src/State.cpp:180-218](), [src/RegisterViewModelBase.cpp:419-462]()

## Architecture-Specific Register Organization

```mermaid
graph TB
    subgraph "x86/x86-64 Register Categories"
        X86_MODEL["RegisterViewModel<br/>x86-specific implementation"]
        
        subgraph "32-bit Mode Categories"
            GPR32["General Purpose 32-bit<br/>EAX, ECX, EDX, EBX, ESP, EBP, ESI, EDI"]
            STATUS32["General Status 32-bit<br/>EIP, EFLAGS"]
            DEBUG32["Debug Registers 32-bit<br/>DR0-DR7"]
            FPU32["FPU Registers 32-bit<br/>R0-R7, FCR, FSR, FTR"]
            SSE32["SSE Registers 32-bit<br/>XMM0-XMM7, MXCSR"]
            AVX32["AVX Registers 32-bit<br/>YMM0-YMM7"]
        end
        
        subgraph "64-bit Mode Categories"
            GPR64["General Purpose 64-bit<br/>RAX-RDI, R8-R15"]
            STATUS64["General Status 64-bit<br/>RIP, RFLAGS"]
            DEBUG64["Debug Registers 64-bit<br/>DR0-DR7"]
            FPU64["FPU Registers 64-bit<br/>R0-R7, FCR, FSR, FTR"]
            SSE64["SSE Registers 64-bit<br/>XMM0-XMM15, MXCSR"]
            AVX64["AVX Registers 64-bit<br/>YMM0-YMM15"]
        end
        
        subgraph "Common Categories"
            SEGMENT["Segment Registers<br/>ES, CS, SS, DS, FS, GS"]
            MMX["MMX Registers<br/>MM0-MM7"]
        end
    end
    
    X86_MODEL --> GPR32
    X86_MODEL --> STATUS32
    X86_MODEL --> DEBUG32
    X86_MODEL --> FPU32
    X86_MODEL --> SSE32
    X86_MODEL --> AVX32
    
    X86_MODEL --> GPR64
    X86_MODEL --> STATUS64
    X86_MODEL --> DEBUG64
    X86_MODEL --> FPU64
    X86_MODEL --> SSE64
    X86_MODEL --> AVX64
    
    X86_MODEL --> SEGMENT
    X86_MODEL --> MMX
    
    style X86_MODEL fill:#e1f5fe
    style GPR32 fill:#f3e5f5
    style GPR64 fill:#f3e5f5
```

The x86/x86-64 register model dynamically shows/hides register categories based on CPU mode:

- **Mode Detection**: `setCpuMode()` switches between 32-bit and 64-bit register sets
- **Feature Detection**: CPU feature flags control availability of MMX, SSE, AVX registers
- **Register Aliasing**: XMM registers are aliased within YMM registers for AVX mode

Sources: [src/arch/x86-generic/RegisterViewModel.cpp:381-426](), [src/arch/x86-generic/RegisterViewModel.cpp:687-725](), [include/arch/x86-generic/RegisterViewModel.h:25-116]()

## Value Types and Data Storage

The state management system uses a hierarchy of value types to handle different register sizes:

| Type | Size | Usage |
|------|------|-------|
| `edb::value8` | 1 byte | 8-bit registers and SIMD elements |
| `edb::value16` | 2 bytes | 16-bit registers, segment registers |
| `edb::value32` | 4 bytes | 32-bit registers, single-precision floats |
| `edb::value64` | 8 bytes | 64-bit registers, double-precision floats |
| `edb::value80` | 10 bytes | x87 extended precision floats |
| `edb::value128` | 16 bytes | SSE/XMM registers |
| `edb::value256` | 32 bytes | AVX/YMM registers |

These types provide consistent interfaces for register manipulation, hex string conversion, and arithmetic operations while maintaining type safety across different register widths.

Sources: [include/Value.h:1-900](), [include/Types.h:44-45](), [include/Register.h:47-47]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/IDebugger.h](include/IDebugger.h)
- [include/IProcess.h](include/IProcess.h)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h](plugins/DebuggerCore/unix/freebsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp](plugins/DebuggerCore/unix/linux/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.h](plugins/DebuggerCore/unix/linux/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp](plugins/DebuggerCore/unix/linux/PlatformProcess.cpp)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.h](plugins/DebuggerCore/unix/linux/PlatformProcess.h)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h](plugins/DebuggerCore/unix/openbsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp](plugins/DebuggerCore/unix/osx/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.h](plugins/DebuggerCore/unix/osx/DebuggerCore.h)
- [plugins/DebuggerCore/win32/DebuggerCore.cpp](plugins/DebuggerCore/win32/DebuggerCore.cpp)
- [plugins/DebuggerCore/win32/DebuggerCore.h](plugins/DebuggerCore/win32/DebuggerCore.h)

</details>



This document covers edb's cross-platform debugging capabilities and the architecture that enables debugging on multiple operating systems. The platform support is implemented through a plugin-based architecture where platform-specific debugging backends implement a common interface.

For information about the architecture-specific support (x86, ARM, etc.), see [Architecture Support](#5). For details about the core debugging interfaces, see [Core Architecture](#3).

## Platform Abstraction Architecture

The edb debugger achieves cross-platform compatibility through a well-defined abstraction layer that separates platform-independent debugging logic from platform-specific system interfaces.

### Core Interface Design

```mermaid
classDiagram
    class IDebugger {
        <<interface>>
        +attach(pid) Status
        +detach() Status
        +waitDebugEvent(msecs) IDebugEvent
        +open(path, cwd, args) Status
        +kill() void
        +process() IProcess*
        +enumerateProcesses() ProcessMap
        +cpuType() uint64_t
        +pageSize() size_t
    }
    
    class DebuggerCoreBase {
        <<abstract>>
        #breakpoints_ BreakpointList
        #attached() bool
        #endDebugSession() void
        +addBreakpoint(address) IBreakpoint
        +removeBreakpoint(address) void
        +clearBreakpoints() void
    }
    
    class LinuxDebuggerCore {
        -ptraceContinue(tid, status) Status
        -ptraceStep(tid, status) Status
        -ptraceGetSigInfo(tid, siginfo) Status
        -stopThreads() Status
        -handleEvent(tid, status) IDebugEvent
    }
    
    class WindowsDebuggerCore {
        -pageSize_ size_t
        -threads_ threadmap_t
        -activeThread_ tid_t
        -process_ IProcess
    }
    
    class FreeBSDDebuggerCore {
        -readData(address, ok) long
        -writeData(address, value) bool
        -threads_ threadmap_t
    }
    
    IDebugger <|-- DebuggerCoreBase
    DebuggerCoreBase <|-- LinuxDebuggerCore
    DebuggerCoreBase <|-- WindowsDebuggerCore  
    DebuggerCoreBase <|-- FreeBSDDebuggerCore
```

Sources: [include/IDebugger.h:40-114](), [plugins/DebuggerCore/unix/linux/DebuggerCore.h:36-131](), [plugins/DebuggerCore/win32/DebuggerCore.h:32-131]()

### Platform Detection and Build System

```mermaid
flowchart TD
    CMake["CMake Build System"] --> PlatformDetect["Platform Detection"]
    
    PlatformDetect --> Linux["Linux Build"]
    PlatformDetect --> Windows["Windows Build"] 
    PlatformDetect --> FreeBSD["FreeBSD Build"]
    PlatformDetect --> OpenBSD["OpenBSD Build"]
    PlatformDetect --> macOS["macOS Build"]
    
    Linux --> LinuxCore["plugins/DebuggerCore/unix/linux/"]
    Windows --> WindowsCore["plugins/DebuggerCore/win32/"]
    FreeBSD --> FreeBSDCore["plugins/DebuggerCore/unix/freebsd/"]
    OpenBSD --> OpenBSDCore["plugins/DebuggerCore/unix/openbsd/"]
    macOS --> macOSCore["plugins/DebuggerCore/unix/osx/"]
    
    LinuxCore --> LinuxObjects["DebuggerCore + PlatformProcess + PlatformThread"]
    WindowsCore --> WindowsObjects["DebuggerCore + PlatformProcess + PlatformThread"]
    FreeBSDCore --> FreeBSDObjects["DebuggerCore"]
    OpenBSDCore --> OpenBSDObjects["DebuggerCore"]
    macOSCore --> macOSObjects["DebuggerCore"]
```

Sources: Platform-specific directories under [plugins/DebuggerCore/]()

## Platform-Specific Implementations

### Linux Implementation

The Linux debugging backend uses the `ptrace` system call for process control and the `/proc` filesystem for memory access and process information.

#### Core System Calls and APIs

| Function | Purpose | Location |
|----------|---------|----------|
| `ptrace(PTRACE_ATTACH)` | Attach to process | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:673]() |
| `ptrace(PTRACE_CONT)` | Continue execution | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:321]() |
| `ptrace(PTRACE_SINGLESTEP)` | Single step execution | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:344]() |
| `ptrace(PTRACE_GETSIGINFO)` | Get signal information | [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:293]() |
| `/proc/<pid>/mem` | Memory access | [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:279-290]() |
| `/proc/<pid>/maps` | Memory regions | [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:591]() |

#### Linux-Specific Features

```mermaid
graph TB
    subgraph "Linux Debugging Features"
        PtraceOptions["Ptrace Options"]
        ProcFS["Proc Filesystem"]
        MemoryAccess["Memory Access Methods"]
        ThreadTracking["Thread Tracking"]
    end
    
    PtraceOptions --> TracemeOption["PTRACE_TRACEME"]
    PtraceOptions --> CloneOption["PTRACE_O_TRACECLONE"]
    PtraceOptions --> ExitKillOption["PTRACE_O_EXITKILL"]
    
    ProcFS --> MemFile["/proc/pid/mem"]
    ProcFS --> MapsFile["/proc/pid/maps"]
    ProcFS --> StatFile["/proc/pid/stat"]
    ProcFS --> CmdlineFile["/proc/pid/cmdline"]
    
    MemoryAccess --> PtraceAccess["ptrace PEEK/POKE"]
    MemoryAccess --> DirectFileAccess["Direct /proc/pid/mem"]
    
    ThreadTracking --> TGKill["tgkill() for thread control"]
    ThreadTracking --> WaitedThreads["waitedThreads_ tracking"]
```

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:395-421](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:276-291]()

### Windows Implementation

The Windows debugging backend uses the Win32 Debug API, which provides a different model compared to Unix-style ptrace.

#### Core Win32 Debug API Usage

| Function | Purpose | Location |
|----------|---------|----------|
| `DebugActiveProcess()` | Attach to process | [plugins/DebuggerCore/win32/DebuggerCore.cpp:238]() |
| `WaitForDebugEvent()` | Wait for debug events | [plugins/DebuggerCore/win32/DebuggerCore.cpp:162]() |
| `ContinueDebugEvent()` | Continue from debug event | [plugins/DebuggerCore/win32/DebuggerCore.cpp:254]() |
| `CreateProcessW()` | Launch process for debugging | [plugins/DebuggerCore/win32/DebuggerCore.cpp:317-327]() |

#### Windows Debug Event Handling

```mermaid
stateDiagram-v2
    [*] --> WaitForDebugEvent
    
    WaitForDebugEvent --> CreateThreadEvent: CREATE_THREAD_DEBUG_EVENT
    WaitForDebugEvent --> ExitThreadEvent: EXIT_THREAD_DEBUG_EVENT  
    WaitForDebugEvent --> CreateProcessEvent: CREATE_PROCESS_DEBUG_EVENT
    WaitForDebugEvent --> LoadDllEvent: LOAD_DLL_DEBUG_EVENT
    WaitForDebugEvent --> ExceptionEvent: EXCEPTION_DEBUG_EVENT
    WaitForDebugEvent --> ExitProcessEvent: EXIT_PROCESS_DEBUG_EVENT
    
    CreateThreadEvent --> ThreadManagement: "threads_.insert()"
    ExitThreadEvent --> ThreadManagement: "threads_.remove()"
    CreateProcessEvent --> ProcessSetup: "Create PlatformProcess"
    LoadDllEvent --> HandleClose: "CloseHandle(hFile)"
    ExceptionEvent --> EventPropagation: "Return PlatformEvent"
    ExitProcessEvent --> Cleanup: "process_ = nullptr"
    
    ThreadManagement --> ContinueExecution
    ProcessSetup --> ContinueExecution
    HandleClose --> ContinueExecution
    EventPropagation --> [*]
    Cleanup --> [*]
    ContinueExecution --> WaitForDebugEvent
```

Sources: [plugins/DebuggerCore/win32/DebuggerCore.cpp:169-211]()

### BSD Family Implementations

The BSD implementations (FreeBSD, OpenBSD, macOS) share similar ptrace-based approaches but have platform-specific differences.

#### BSD Implementation Matrix

| Platform | Key Features | Special APIs | Memory Access |
|----------|--------------|--------------|---------------|
| FreeBSD | `kvm_getprocs()` for process enumeration | `kvm` library | ptrace only |
| OpenBSD | VM map entries via `kvm` | Custom vmmap loading | ptrace only |
| macOS | Mach kernel interfaces | `task_for_pid()`, `vm_read_overwrite()` | Mach VM API |

#### macOS Mach Kernel Integration

```mermaid
sequenceDiagram
    participant App as "edb Application"
    participant Core as "macOS DebuggerCore"
    participant Mach as "Mach Kernel"
    participant Target as "Target Process"
    
    App->>Core: attach(pid)
    Core->>Mach: task_for_pid(pid)
    Mach-->>Core: mach_port_t task
    Core->>Mach: task_suspend(task)
    Core->>Mach: task_threads(task)
    Mach-->>Core: thread_list[]
    
    App->>Core: readBytes(address)
    Core->>Mach: vm_read_overwrite(task, address)
    Mach-->>Core: memory data
    Core-->>App: return data
    
    App->>Core: getState()
    Core->>Mach: thread_get_state(thread, flavor)
    Mach-->>Core: register state
    Core-->>App: return state
```

Sources: [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:127-137](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:302-315]()

## Platform Capabilities Matrix

### Debugging Features by Platform

| Feature | Linux | Windows | FreeBSD | OpenBSD | macOS |
|---------|-------|---------|---------|---------|-------|
| Process Attachment | ✓ ptrace | ✓ Win32 API | ✓ ptrace | ✓ ptrace | ✓ ptrace |
| Thread Control | ✓ Advanced | ✓ Native | ✓ Basic | ✓ Basic | ✓ Mach |
| Memory Access | ✓ /proc + ptrace | ✓ Win32 API | ✓ ptrace only | ✓ ptrace only | ✓ Mach VM |
| Process Enumeration | ✓ /proc scan | ✓ ToolHelp32 | ✓ kvm_getprocs | ✓ kvm_getprocs | ✓ sysctl |
| Hardware Breakpoints | ✓ Debug registers | ✓ Debug registers | Limited | Limited | ✓ Debug registers |
| Module Loading | ✓ Dynamic linker | ✓ LoadDll events | Basic | Basic | ✓ dyld |

### System Call Interface Mapping

```mermaid
graph LR
    subgraph "edb Interface"
        Attach["attach()"]
        Detach["detach()"]  
        ReadMem["readBytes()"]
        WriteMem["writeBytes()"]
        WaitEvent["waitDebugEvent()"]
    end
    
    subgraph "Linux APIs"
        PtraceAttach["ptrace(PTRACE_ATTACH)"]
        PtraceDetach["ptrace(PTRACE_DETACH)"]
        ProcMem["/proc/pid/mem"]
        PtracePeek["ptrace(PTRACE_PEEKDATA)"]
        Waitpid["waitpid()"]
    end
    
    subgraph "Windows APIs"  
        DebugActive["DebugActiveProcess()"]
        DebugStop["DebugActiveProcessStop()"]
        ReadProcMem["ReadProcessMemory()"]
        WriteProcMem["WriteProcessMemory()"]
        WaitDebugEvent["WaitForDebugEvent()"]
    end
    
    subgraph "macOS APIs"
        PtraceAttachMac["ptrace(PT_ATTACH)"]
        PtraceDetachMac["ptrace(PT_DETACH)"]
        VmRead["vm_read_overwrite()"]
        VmWrite["vm_write()"]
        WaitpidMac["waitpid()"]
    end
    
    Attach --> PtraceAttach
    Attach --> DebugActive  
    Attach --> PtraceAttachMac
    
    ReadMem --> ProcMem
    ReadMem --> ReadProcMem
    ReadMem --> VmRead
    
    WaitEvent --> Waitpid
    WaitEvent --> WaitDebugEvent
    WaitEvent --> WaitpidMac
```

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:710](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:234](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:152]()

## Memory Access Strategies

Different platforms require different strategies for reading and writing target process memory due to varying kernel interfaces and security models.

### Linux Memory Access Optimization

Linux provides multiple methods for memory access, and edb automatically detects and uses the most efficient available method:

```mermaid
flowchart TD
    DetectCapabilities["Feature Detection"] --> ProcMemRead{"/proc/pid/mem readable?"}
    ProcMemRead -->|Yes| ProcMemWrite{"/proc/pid/mem writable?"}
    ProcMemRead -->|No| PtraceOnly["Use ptrace PEEK/POKE only"]
    
    ProcMemWrite -->|Yes| BothMethods["Use /proc/pid/mem for both read/write"]
    ProcMemWrite -->|No| MixedMethods["Use /proc/pid/mem for read, ptrace for write"]
    
    BothMethods --> OptimalPerf["Optimal Performance"]
    MixedMethods --> GoodPerf["Good Performance"]  
    PtraceOnly --> LimitedPerf["Limited Performance"]
    
    DetectCapabilities --> FeatureDetectCode["feature::detect_proc_access()"]
    FeatureDetectCode --> SetFlags["Set procMemReadBroken_, procMemWriteBroken_"]
```

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:188-203](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:342-362]()

### Cross-Platform Memory Interface

The platform abstraction ensures consistent memory access across all supported platforms through the `PlatformProcess` classes:

| Platform | Read Implementation | Write Implementation | Page Access |
|----------|-------------------|---------------------|--------------|
| Linux | `/proc/pid/mem` or `ptrace` | `/proc/pid/mem` or `ptrace` | Direct file I/O |
| Windows | `ReadProcessMemory()` | `WriteProcessMemory()` | Win32 VM API |
| BSD | `ptrace(PT_READ_D)` | `ptrace(PT_WRITE_D)` | Word-by-word |
| macOS | `vm_read_overwrite()` | `ptrace(PT_WRITE_D)` | Mach VM API |

Sources: [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:302-378](), [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:161-176]()

---

# Page: Linux Debugging

# Linux Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/IDebugger.h](include/IDebugger.h)
- [include/IProcess.h](include/IProcess.h)
- [include/IState.h](include/IState.h)
- [include/IThread.h](include/IThread.h)
- [include/State.h](include/State.h)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp](plugins/DebuggerCore/unix/linux/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.h](plugins/DebuggerCore/unix/linux/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp](plugins/DebuggerCore/unix/linux/PlatformProcess.cpp)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.h](plugins/DebuggerCore/unix/linux/PlatformProcess.h)
- [plugins/DebuggerCore/unix/linux/PlatformThread.cpp](plugins/DebuggerCore/unix/linux/PlatformThread.cpp)
- [plugins/DebuggerCore/unix/linux/PlatformThread.h](plugins/DebuggerCore/unix/linux/PlatformThread.h)
- [plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformState.cpp](plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformState.cpp)
- [plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformState.h](plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformState.h)
- [plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformThread.cpp](plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformThread.cpp)
- [src/State.cpp](src/State.cpp)

</details>



This document covers the Linux-specific debugging implementation in edb, which uses the `ptrace` system call and `/proc` filesystem to provide debugging capabilities. This implementation is part of the DebuggerCore plugin architecture and handles process attachment, memory access, register manipulation, and execution control on Linux systems.

For information about Windows debugging, see [Windows Debugging](#4.2). For details about other Unix-like platforms, see [Other Platforms](#4.3). For architecture-specific instruction handling, see [Architecture Support](#5).

## Core Linux Debugging Architecture

The Linux debugging implementation is built around several key classes that work together to provide comprehensive debugging functionality.

### Linux DebuggerCore Class Hierarchy

```mermaid
classDiagram
    class IDebugger {
        <<interface>>
        +attach(pid) Status
        +detach() Status
        +waitDebugEvent() IDebugEvent
        +kill() void
    }
    
    class DebuggerCoreBase {
        +endDebugSession() void
        +clearBreakpoints() void
        +addBreakpoint() IBreakpoint
    }
    
    class DebuggerCore {
        -cpuMode_ CpuMode
        -process_ shared_ptr~IProcess~
        -threads_ QHash~tid_t,PlatformThread~
        -waitedThreads_ set~tid_t~
        -activeThread_ tid_t
        +ptraceContinue(tid,status) Status
        +ptraceStep(tid,status) Status
        +ptraceGetSigInfo(tid,siginfo) Status
        +handleEvent(tid,status) IDebugEvent
        +detectCpuMode() void
    }
    
    class PlatformProcess {
        -core_ DebuggerCore*
        -pid_ pid_t
        -readOnlyMemFile_ PlatformFile
        -readWriteMemFile_ PlatformFile
        +readBytes(address,buf,len) size_t
        +writeBytes(address,buf,len) size_t
        +ptracePeek(address,ok) long
        +ptracePoke(address,value) bool
    }
    
    class PlatformThread {
        -core_ DebuggerCore*
        -tid_ tid_t
        -status_ int
        +getState(state) void
        +setState(state) void
        +resume() Status
        +step() Status
        +getDebugRegister(n) unsigned long
    }
    
    IDebugger <|-- DebuggerCoreBase
    DebuggerCoreBase <|-- DebuggerCore
    DebuggerCore --> PlatformProcess : creates/manages
    DebuggerCore --> PlatformThread : creates/manages
    PlatformProcess --> PlatformThread : contains
```

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.h:36-129](), [plugins/DebuggerCore/unix/linux/PlatformProcess.h:32-94](), [plugins/DebuggerCore/unix/linux/PlatformThread.h:34-87]()

### Memory Access Strategy Selection

```mermaid
flowchart TD
    Start["Memory Access Request"] --> CheckType{"Access Type?"}
    
    CheckType -->|Read| CheckProcMem{"procMemReadBroken_?"}
    CheckType -->|Write| CheckProcWrite{"procMemWriteBroken_?"}
    
    CheckProcMem -->|false| UseProcRead["/proc/pid/mem file read<br/>readOnlyMemFile_->readAt()"]
    CheckProcMem -->|true| UsePtrace["ptrace PEEK operations<br/>ptraceReadByte()"]
    
    CheckProcWrite -->|false| UseProcWrite["/proc/pid/mem file write<br/>readWriteMemFile_->writeAt()"]
    CheckProcWrite -->|true| UsePtraceWrite["ptrace POKE operations<br/>ptraceWriteByte()"]
    
    UseProcRead --> CheckBreakpoints["Check for breakpoints<br/>Replace with original bytes"]
    UsePtrace --> CheckBreakpoints
    UseProcWrite --> Done["Memory Written"]
    UsePtraceWrite --> Done
    CheckBreakpoints --> Done
```

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:188-203](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:302-378](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:426-452]()

## ptrace Operations

The Linux implementation heavily relies on `ptrace` system calls for debugging operations. The `DebuggerCore` class provides several wrapper functions around ptrace operations.

### Core ptrace Functions

| Function | ptrace Operation | Purpose |
|----------|------------------|---------|
| `ptraceContinue` | `PTRACE_CONT` | Resume thread execution |
| `ptraceStep` | `PTRACE_SINGLESTEP` | Single-step thread execution |
| `ptraceGetSigInfo` | `PTRACE_GETSIGINFO` | Get signal information |
| `ptraceSetOptions` | `PTRACE_SETOPTIONS` | Configure ptrace options |
| `ptraceGetEventMessage` | `PTRACE_GETEVENTMSG` | Get event message data |

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:315-389]()

### ptrace Options Configuration

The `ptraceOptions()` function configures several important ptrace options:

- `PTRACE_O_TRACECLONE` - Trace thread creation events
- `PTRACE_O_EXITKILL` - Auto-kill child processes when debugger exits (configurable)
- Hardware breakpoint support through debug registers

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:395-421]()

### Memory Access via ptrace

When `/proc/pid/mem` access is unavailable or broken, the implementation falls back to ptrace-based memory access:

```cpp
// Word-aligned ptrace memory access
long PlatformProcess::ptracePeek(edb::address_t address, bool *ok)
uint8_t PlatformProcess::ptraceReadByte(edb::address_t address, bool *ok)
void PlatformProcess::ptraceWriteByte(edb::address_t address, uint8_t value, bool *ok)
```

**Sources:** [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:637-709](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:717-759]()

## /proc Filesystem Integration

The Linux implementation makes extensive use of the `/proc` filesystem for both memory access and process information gathering.

### Process Information Sources

| /proc Path | Purpose | Implementation |
|------------|---------|----------------|
| `/proc/pid/mem` | Direct memory access | `PlatformFile` wrapper |
| `/proc/pid/maps` | Memory region information | `process_map_line()` parser |
| `/proc/pid/cmdline` | Process arguments | `arguments()` method |
| `/proc/pid/exe` | Executable path | `executable()` method |
| `/proc/pid/cwd` | Working directory | `currentWorkingDirectory()` method |
| `/proc/pid/auxv` | Auxiliary vector | ELF entry point detection |
| `/proc/pid/task/` | Thread enumeration | Thread discovery |
| `/proc/pid/stat` | Process statistics | Priority, state information |

**Sources:** [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:588-629](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:486-525](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:966-987]()

### Memory Region Parsing

The `process_map_line()` function parses `/proc/pid/maps` entries to create `PlatformRegion` objects:

```
address_range permissions offset device inode pathname
```

The parser extracts start/end addresses, permissions (`PROT_READ`, `PROT_WRITE`, `PROT_EXEC`), and file paths.

**Sources:** [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:111-153]()

## Process and Thread Management

### Process Attachment

The attachment process involves multiple steps:

1. Attach to the main process thread using `PTRACE_ATTACH`
2. Wait for the thread to stop with `waitpid()`
3. Enumerate additional threads via `/proc/pid/task/`
4. Attach to each discovered thread
5. Configure ptrace options for all threads

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:710-754]()

### Thread Control and Synchronization

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> Stopped : Debug Event
    Stopped --> WaitList : Added to waitedThreads_
    WaitList --> Running : ptraceContinue()
    WaitList --> SingleStep : ptraceStep()
    SingleStep --> WaitList : Step Complete
    WaitList --> [*] : Thread Exit
    
    note right of WaitList
        Threads in waitedThreads_ set
        are under debugger control
    end note
```

The `waitedThreads_` set tracks which threads are currently stopped and under debugger control. The `stopThreads()` function sends `SIGSTOP` to all running threads and waits for them to stop.

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:598-641](), [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:496-592]()

### Event Handling

The `handleEvent()` function processes various debug events:

- Normal debug events (breakpoints, signals, exceptions)
- Thread creation events (`PTRACE_EVENT_CLONE`)
- Thread exit events
- Signal information processing

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:496-592]()

## CPU Mode Detection

The `detectCpuMode()` function determines whether the debugged process is running in 32-bit or 64-bit mode by examining the code segment register:

```cpp
void DebuggerCore::detectCpuMode() {
    // Read CS register via ptrace
    const edb::seg_reg_t cs = ptrace(PTRACE_PEEKUSER, activeThread_, offset, 0);
    
    if (cs == userCodeSegment32_) {
        // 32-bit mode detected
    } else if (cs == userCodeSegment64_) {
        // 64-bit mode detected  
    }
}
```

This detection is crucial for proper disassembly and register interpretation.

**Sources:** [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:808-864]()

## State Management

### Register State Access

The `PlatformThread` class provides register state access through multiple ptrace interfaces:

- `PTRACE_GETREGS`/`PTRACE_SETREGS` - General purpose registers
- `PTRACE_GETFPREGS`/`PTRACE_SETFPREGS` - Floating point registers  
- `PTRACE_GETFPXREGS`/`PTRACE_SETFPXREGS` - Extended FP/SSE registers
- `PTRACE_GETREGSET`/`PTRACE_SETREGSET` - Modern register set interface

The implementation tries multiple methods for maximum compatibility across different kernel versions.

**Sources:** [plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformThread.cpp:163-295]()

### Debug Registers

Hardware debug registers (DR0-DR7) are accessed through ptrace at specific offsets within the `user` structure:

```cpp
unsigned long PlatformThread::getDebugRegister(std::size_t n) const {
    size_t drOffset = offsetof(struct user, u_debugreg) + n * sizeof(user::u_debugreg[0]);
    return ptrace(PTRACE_PEEKUSER, tid_, drOffset, 0);
}
```

**Sources:** [plugins/DebuggerCore/unix/linux/arch/x86-generic/PlatformThread.cpp:320-334]()

---

# Page: Windows Debugging

# Windows Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h](plugins/DebuggerCore/unix/freebsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h](plugins/DebuggerCore/unix/openbsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp](plugins/DebuggerCore/unix/osx/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.h](plugins/DebuggerCore/unix/osx/DebuggerCore.h)
- [plugins/DebuggerCore/win32/DebuggerCore.cpp](plugins/DebuggerCore/win32/DebuggerCore.cpp)
- [plugins/DebuggerCore/win32/DebuggerCore.h](plugins/DebuggerCore/win32/DebuggerCore.h)

</details>



This document covers the Windows-specific debugging implementation in edb, which provides debugging capabilities through the Win32 Debug API. The Windows debugging backend is implemented as a platform-specific plugin that integrates with edb's cross-platform debugging architecture.

For information about Linux debugging implementation, see [Linux Debugging](#4.1). For other BSD-based platforms, see [Other Platforms](#4.3). For the overall plugin architecture, see [Plugin System](#3.2).

## Architecture Overview

The Windows debugging implementation is centered around the `DebuggerCore` class in the `DebuggerCorePlugin` namespace, which implements the `IDebugger` interface and provides Windows-specific debugging functionality through the Win32 Debug API.

```mermaid
graph TB
    subgraph "edb Core API"
        CORE_API["edb::v1 API"]
        IDEBUGGER["IDebugger Interface"]
    end
    
    subgraph "Windows DebuggerCore Plugin"
        DEBUGGER_CORE["DebuggerCore"]
        PLATFORM_PROCESS["PlatformProcess"]
        PLATFORM_THREAD["PlatformThread"] 
        PLATFORM_STATE["PlatformState"]
        PLATFORM_EVENT["PlatformEvent"]
    end
    
    subgraph "Win32 Debug API"
        DEBUG_ACTIVE["DebugActiveProcess"]
        WAIT_DEBUG["WaitForDebugEvent"]
        CONTINUE_DEBUG["ContinueDebugEvent"]
        CREATE_PROCESS["CreateProcessW"]
        DEBUG_STOP["DebugActiveProcessStop"]
    end
    
    subgraph "Win32 System APIs"
        TOOLHELP["CreateToolhelp32Snapshot"]
        PSAPI["Process Status API"]
        TOKEN_API["Token Privileges"]
    end
    
    CORE_API --> IDEBUGGER
    IDEBUGGER --> DEBUGGER_CORE
    DEBUGGER_CORE --> PLATFORM_PROCESS
    DEBUGGER_CORE --> PLATFORM_THREAD
    DEBUGGER_CORE --> PLATFORM_STATE
    DEBUGGER_CORE --> PLATFORM_EVENT
    
    DEBUGGER_CORE --> DEBUG_ACTIVE
    DEBUGGER_CORE --> WAIT_DEBUG
    DEBUGGER_CORE --> CONTINUE_DEBUG
    DEBUGGER_CORE --> CREATE_PROCESS
    DEBUGGER_CORE --> DEBUG_STOP
    
    DEBUGGER_CORE --> TOOLHELP
    DEBUGGER_CORE --> PSAPI
    DEBUGGER_CORE --> TOKEN_API
```

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.h:32-44](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:19-45]()

## Win32 Debug API Integration

The Windows implementation leverages the Win32 Debug API for core debugging operations. The `DebuggerCore` class provides a Qt-based wrapper around these native Windows debugging functions.

### Debug Session Management

| Operation | Win32 API Function | DebuggerCore Method |
|-----------|-------------------|-------------------|
| Attach to Process | `DebugActiveProcess` | `attach()` |
| Wait for Events | `WaitForDebugEvent` | `waitDebugEvent()` |
| Continue Execution | `ContinueDebugEvent` | `resume()` via `PlatformProcess` |
| Detach from Process | `DebugActiveProcessStop` | `detach()` |
| Create Process | `CreateProcessW` | `open()` |

```mermaid
flowchart TD
    START["DebuggerCore::attach()"]
    CHECK_DETACH["detach()"]
    DEBUG_ACTIVE["DebugActiveProcess(pid)"]
    CREATE_PROCESS["std::make_shared<PlatformProcess>"]
    SUCCESS["Return Status::Ok"]
    FAILURE["Return Status(error)"]
    
    START --> CHECK_DETACH
    CHECK_DETACH --> DEBUG_ACTIVE
    DEBUG_ACTIVE --> |"Success"| CREATE_PROCESS
    DEBUG_ACTIVE --> |"Failure"| FAILURE
    CREATE_PROCESS --> SUCCESS
```

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.cpp:234-244](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:250-260]()

## Process Lifecycle Management

The Windows `DebuggerCore` manages the complete lifecycle of debugged processes, from creation or attachment through termination.

### Process Creation

The `open()` method creates new processes for debugging using `CreateProcessW` with appropriate debugging flags:

```mermaid
graph LR
    OPEN["DebuggerCore::open()"]
    SETUP["Setup STARTUPINFO & PROCESS_INFORMATION"]
    FLAGS["CREATE_FLAGS = DEBUG_PROCESS | DEBUG_ONLY_THIS_PROCESS"]
    CREATE["CreateProcessW()"]
    PLATFORM["std::make_shared<PlatformProcess>"]
    
    OPEN --> SETUP
    SETUP --> FLAGS
    FLAGS --> CREATE
    CREATE --> PLATFORM
```

Key creation flags used:
- `DEBUG_PROCESS`: Enable debugging of the target process
- `DEBUG_ONLY_THIS_PROCESS`: Debug only the target, not child processes  
- `CREATE_UNICODE_ENVIRONMENT`: Use Unicode environment block
- `CREATE_NEW_CONSOLE`: Create new console window

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.cpp:280-347](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:300]()

### Process Enumeration

The `enumerateProcesses()` method uses the ToolHelp32 API to discover available processes:

```mermaid
flowchart TD
    ENUM_START["enumerateProcesses()"]
    SNAPSHOT["CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)"]
    FIRST["Process32First()"]
    CREATE_PROC["std::make_shared<PlatformProcess>"]
    NEXT["Process32Next()"]
    CLOSE["CloseHandle()"]
    
    ENUM_START --> SNAPSHOT
    SNAPSHOT --> FIRST
    FIRST --> |"Valid Process"| CREATE_PROC
    CREATE_PROC --> NEXT
    NEXT --> |"More Processes"| CREATE_PROC
    NEXT --> |"No More"| CLOSE
```

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.cpp:369-401]()

## Debug Event Processing

The core of the Windows debugging implementation is the event processing loop in `waitDebugEvent()`, which handles various types of debug events from the Win32 Debug API.

### Debug Event Types

| Event Type | Constant | Handling |
|------------|----------|----------|
| Thread Creation | `CREATE_THREAD_DEBUG_EVENT` | Create `PlatformThread`, add to threads map |
| Thread Exit | `EXIT_THREAD_DEBUG_EVENT` | Remove thread from threads map |
| Process Creation | `CREATE_PROCESS_DEBUG_EVENT` | Create `PlatformProcess` and main thread |
| DLL Load | `LOAD_DLL_DEBUG_EVENT` | Close file handle, continue |
| Process Exit | `EXIT_PROCESS_DEBUG_EVENT` | Resume and cleanup process |
| Exception | `EXCEPTION_DEBUG_EVENT` | Create `PlatformEvent` for propagation |

```mermaid
flowchart TD
    WAIT["WaitForDebugEvent()"]
    SWITCH["Switch on dwDebugEventCode"]
    
    CREATE_THREAD["CREATE_THREAD_DEBUG_EVENT"]
    EXIT_THREAD["EXIT_THREAD_DEBUG_EVENT"] 
    CREATE_PROC["CREATE_PROCESS_DEBUG_EVENT"]
    LOAD_DLL["LOAD_DLL_DEBUG_EVENT"]
    EXIT_PROC["EXIT_PROCESS_DEBUG_EVENT"]
    EXCEPTION["EXCEPTION_DEBUG_EVENT"]
    
    THREAD_CREATE["std::make_shared<PlatformThread>"]
    THREAD_REMOVE["threads_.remove(activeThread_)"]
    PROC_CREATE["std::make_shared<PlatformProcess>"]
    DLL_CLOSE["CloseHandle(de.u.LoadDll.hFile)"]
    PROC_RESUME["process_->resume(edb::DEBUG_CONTINUE)"]
    EVENT_CREATE["std::make_shared<PlatformEvent>"]
    
    CONTINUE["process_->resume(edb::DEBUG_EXCEPTION_NOT_HANDLED)"]
    PROPAGATE["Return event to caller"]
    
    WAIT --> SWITCH
    SWITCH --> CREATE_THREAD
    SWITCH --> EXIT_THREAD
    SWITCH --> CREATE_PROC
    SWITCH --> LOAD_DLL
    SWITCH --> EXIT_PROC
    SWITCH --> EXCEPTION
    
    CREATE_THREAD --> THREAD_CREATE
    EXIT_THREAD --> THREAD_REMOVE
    CREATE_PROC --> PROC_CREATE
    LOAD_DLL --> DLL_CLOSE
    EXIT_PROC --> PROC_RESUME
    EXCEPTION --> EVENT_CREATE
    
    THREAD_CREATE --> CONTINUE
    THREAD_REMOVE --> CONTINUE
    PROC_CREATE --> CONTINUE
    DLL_CLOSE --> CONTINUE
    PROC_RESUME --> PROPAGATE
    EVENT_CREATE --> PROPAGATE
```

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.cpp:159-227](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:169-210]()

## Thread Management

The Windows implementation maintains a collection of threads using a `QHash<edb::tid_t, std::shared_ptr<PlatformThread>>` structure.

### Thread State Tracking

```mermaid
graph TB
    subgraph "DebuggerCore Thread Management"
        THREADS["threadmap_t threads_"]
        ACTIVE["edb::tid_t activeThread_"]
        METHODS["Thread Management Methods"]
    end
    
    subgraph "Thread Operations"
        THREAD_IDS["thread_ids()"]
        ACTIVE_THREAD["active_thread()"]
        SET_ACTIVE["set_active_thread()"]
    end
    
    subgraph "Platform Integration"
        PLATFORM_THREAD["PlatformThread"]
        WIN32_HANDLE["HANDLE hThread"]
        THREAD_INFO["CREATE_THREAD_DEBUG_INFO"]
    end
    
    THREADS --> THREAD_IDS
    ACTIVE --> ACTIVE_THREAD
    METHODS --> SET_ACTIVE
    
    PLATFORM_THREAD --> WIN32_HANDLE
    PLATFORM_THREAD --> THREAD_INFO
    THREADS --> PLATFORM_THREAD
```

The `activeThread_` member tracks the currently active thread ID, which is updated during debug event processing and used for thread-specific operations.

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.h:78-84](), [plugins/DebuggerCore/win32/DebuggerCore.h:122-128]()

## Privilege and Security Considerations

Windows debugging requires elevated privileges to attach to processes owned by other users or system processes. The implementation includes privilege management through the `set_debug_privilege()` function.

### Debug Privilege Management

```mermaid
flowchart TD
    CONSTRUCTOR["DebuggerCore()"]
    SET_PRIV["set_debug_privilege(GetCurrentProcess(), true)"]
    DESTRUCTOR["~DebuggerCore()"]
    CLEAR_PRIV["set_debug_privilege(GetCurrentProcess(), false)"]
    
    TOKEN["OpenProcessToken()"]
    LOOKUP["LookupPrivilegeValue(SE_DEBUG_NAME)"]
    ADJUST["AdjustTokenPrivileges()"]
    
    CONSTRUCTOR --> SET_PRIV
    SET_PRIV --> TOKEN
    TOKEN --> LOOKUP
    LOOKUP --> ADJUST
    
    DESTRUCTOR --> CLEAR_PRIV
```

The debug privilege (`SE_DEBUG_NAME`) allows:
- Attaching to processes owned by other accounts
- Opening system processes (owned by SYSTEM user)
- Bypassing security descriptor checks via `OpenProcess`

**Requirements:**
- Administrator privileges to enable the privilege
- 'Debug programs' user right must be assigned to the current user
- **Security Note:** This privilege change affects the debugged process and can be detected by anti-debug code

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.cpp:72-93](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:100-116]()

## Platform State Management

The Windows implementation provides architecture-specific state management through the `PlatformState` class and supports both x86 and x86-64 architectures.

### Architecture Support

| Architecture | Pointer Size | Stack Pointer | Instruction Pointer | Frame Pointer |
|--------------|--------------|---------------|-------------------|---------------|
| x86 (32-bit) | 4 bytes | `esp` | `eip` | `ebp` |
| x86-64 (64-bit) | 8 bytes | `rsp` | `rip` | `rbp` |

### CPU Feature Detection

The `hasExtension()` method queries Windows CPU features:

```mermaid
graph LR
    HAS_EXT["hasExtension(ext)"]
    CHECK_ARCH["Check Architecture"]
    X86_CHECK["x86: IsProcessorFeaturePresent()"]
    X64_CHECK["x86-64: Return true for MMX/XMM"]
    
    MMX["PF_MMX_INSTRUCTIONS_AVAILABLE"]
    XMM["PF_XMMI_INSTRUCTIONS_AVAILABLE"]
    
    HAS_EXT --> CHECK_ARCH
    CHECK_ARCH --> |"EDB_X86"| X86_CHECK
    CHECK_ARCH --> |"EDB_X86_64"| X64_CHECK
    X86_CHECK --> MMX
    X86_CHECK --> XMM
```

**Sources:** [plugins/DebuggerCore/win32/DebuggerCore.cpp:131-150](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:454-487]()

---

# Page: Other Platforms

# Other Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/DebuggerCore/DebuggerCoreBase.cpp](plugins/DebuggerCore/DebuggerCoreBase.cpp)
- [plugins/DebuggerCore/DebuggerCoreBase.h](plugins/DebuggerCore/DebuggerCoreBase.h)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h](plugins/DebuggerCore/unix/freebsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h](plugins/DebuggerCore/unix/openbsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp](plugins/DebuggerCore/unix/osx/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.h](plugins/DebuggerCore/unix/osx/DebuggerCore.h)
- [plugins/DebuggerCore/win32/DebuggerCore.cpp](plugins/DebuggerCore/win32/DebuggerCore.cpp)
- [plugins/DebuggerCore/win32/DebuggerCore.h](plugins/DebuggerCore/win32/DebuggerCore.h)

</details>



This document covers edb's debugging support for BSD-family operating systems (FreeBSD, OpenBSD) and macOS. These platforms complement the primary Linux and Windows debugging capabilities documented in [Linux Debugging](#4.1) and [Windows Debugging](#4.2).

The "other platforms" share a common UNIX-based debugging foundation using `ptrace` system calls, but each implements platform-specific extensions for process management, memory inspection, and system integration.

## Platform Architecture Overview

Each supported platform implements the `DebuggerCore` class with platform-specific debugging backends:

```mermaid
graph TB
    subgraph "Platform Abstraction"
        IDebugger["IDebugger Interface"]
        DebuggerCoreBase["DebuggerCoreBase"]
    end
    
    subgraph "BSD Platforms"
        FreeBSDCore["FreeBSD DebuggerCore"]
        OpenBSDCore["OpenBSD DebuggerCore"] 
        macOSCore["macOS DebuggerCore"]
    end
    
    subgraph "Platform Services"
        FreeBSDKVM["FreeBSD kvm + ptrace"]
        OpenBSDKVM["OpenBSD kvm + ptrace"]
        macOSMach["macOS Mach + ptrace"]
    end
    
    subgraph "System APIs"
        FreeBSDSys["FreeBSD Kernel"]
        OpenBSDSys["OpenBSD Kernel"]
        macOSSys["macOS/Darwin Kernel"]
    end
    
    IDebugger --> DebuggerCoreBase
    DebuggerCoreBase --> FreeBSDCore
    DebuggerCoreBase --> OpenBSDCore
    DebuggerCoreBase --> macOSCore
    
    FreeBSDCore --> FreeBSDKVM
    OpenBSDCore --> OpenBSDKVM
    macOSCore --> macOSMach
    
    FreeBSDKVM --> FreeBSDSys
    OpenBSDKVM --> OpenBSDSys
    macOSMach --> macOSSys
```

**Sources:** [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h:27-38](), [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h:27-35](), [plugins/DebuggerCore/unix/osx/DebuggerCore.h:27-35](), [plugins/DebuggerCore/DebuggerCoreBase.h:28-57]()

## FreeBSD Implementation

FreeBSD debugging uses a combination of `ptrace` for process control and the `kvm` (kernel virtual memory) interface for process introspection.

### Core Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Process Control | `ptrace` syscalls | Attach, detach, single-step, continue |
| Process Enumeration | `kvm_getprocs` | List running processes |
| Memory Inspection | `ptrace PT_READ_D/PT_WRITE_D` | Read/write process memory |
| State Management | `PlatformState` | CPU register management |

### Key Features

The FreeBSD implementation provides:

```mermaid
graph LR
    subgraph "FreeBSD DebuggerCore"
        Attach["`attach()`"]
        WaitEvent["`waitDebugEvent()`"]
        EnumProc["`enumerateProcesses()`"]
        CreateState["`createState()`"]
    end
    
    subgraph "System Integration"  
        PTrace["`ptrace()`"]
        KVM["`kvm_openfiles()`"]
        KVMProcs["`kvm_getprocs()`"]
    end
    
    Attach --> PTrace
    WaitEvent --> PTrace
    EnumProc --> KVM
    EnumProc --> KVMProcs
    CreateState --> PlatformState["PlatformState"]
```

**Sources:** [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:182-196](), [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:343-365](), [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:109-155]()

## OpenBSD Implementation  

OpenBSD shares the FreeBSD foundation but includes version-specific adaptations for virtual memory map handling.

### Version-Specific Handling

OpenBSD implements specialized memory region enumeration that adapts to kernel changes:

```mermaid
graph TB
    subgraph "OpenBSD Memory Mapping"
        CheckVersion{"`OpenBSD > 201205?`"}
        NewVMMap["`load_vmmap_entries()`<br/>RB tree traversal"]
        OldVMMap["`vm_map_entry`<br/>Linked list traversal"]
    end
    
    subgraph "Common Operations"
        KVMOpen["`kvm_openfiles()`"]
        ReadVMSpace["`kvm_read() vmspace`"]
    end
    
    CheckVersion -->|Yes| NewVMMap
    CheckVersion -->|No| OldVMMap
    KVMOpen --> ReadVMSpace
    ReadVMSpace --> CheckVersion
```

**Sources:** [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:69-158](), [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:569-635]()

### Process Information

OpenBSD provides enhanced process information through `kinfo_proc` structures:

- **Process enumeration**: `kvm_getprocs(KERN_PROC_ALL)`
- **Parent PID lookup**: `kinfo_proc.p_ppid` 
- **Process arguments**: `kvm_getargv()`

**Sources:** [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:493-516](), [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:641-660]()

## macOS Implementation

macOS provides the most sophisticated platform support through Darwin's Mach microkernel APIs alongside traditional UNIX ptrace.

### Mach Kernel Integration

```mermaid
graph TB
    subgraph "macOS DebuggerCore"
        TaskForPid["`task_for_pid()`"]
        ThreadState["`thread_get_state()`"]
        VMRead["`vm_read_overwrite()`"]
        TaskSuspend["`task_suspend()`"]
    end
    
    subgraph "State Management"
        ThreadState32["`x86_THREAD_STATE32`"]
        ThreadState64["`x86_THREAD_STATE64`"] 
        DebugState["`x86_DEBUG_STATE`"]
        FloatState["`x86_FLOAT_STATE`"]
    end
    
    subgraph "Memory Management"
        VMRegion["`vm_region_64()`"]
        VMProtection["`VM_PROT_*` flags"]
    end
    
    TaskForPid --> ThreadState
    ThreadState --> ThreadState32
    ThreadState --> ThreadState64  
    ThreadState --> DebugState
    ThreadState --> FloatState
    
    TaskForPid --> VMRead
    VMRead --> VMRegion
    VMRegion --> VMProtection
```

**Sources:** [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:122-138](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:246-364](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:592-679]()

### Architecture Support

macOS supports both x86 and x86-64 with compile-time architecture selection:

```cpp
#ifdef EDB_X86
    mach_msg_type_number_t state_count = x86_THREAD_STATE32_COUNT;
    const thread_state_flavor_t flavor = x86_THREAD_STATE32;
#elif defined(EDB_X86_64)  
    mach_msg_type_number_t state_count = x86_THREAD_STATE64_COUNT;
    const thread_state_flavor_t flavor = x86_THREAD_STATE64;
#endif
```

**Sources:** [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:288-300](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:406-418]()

## Common Platform Interface

All BSD platforms implement the same core `IDebugger` interface through `DebuggerCoreBase`:

| Method | FreeBSD | OpenBSD | macOS | Notes |
|--------|---------|---------|--------|-------|
| `attach()` | ✓ | ✓ | ✓ | ptrace PT_ATTACH |
| `detach()` | ✓ | ✓ | ✓ | ptrace PT_DETACH |
| `waitDebugEvent()` | ✓ | ✓ | ✓ | Platform-specific event handling |
| `createState()` | ✓ | ✓ | ✓ | Returns PlatformState |
| `enumerateProcesses()` | ✓ | ✓ | ✓ | kvm-based or sysctl-based |
| `cpuType()` | ✓ | ✓ | ✓ | x86 or x86-64 string hash |

**Sources:** [plugins/DebuggerCore/DebuggerCoreBase.h:42-50](), [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h:44-76](), [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h:40-82](), [plugins/DebuggerCore/unix/osx/DebuggerCore.h:40-81]()

## Platform Differences and Limitations

### Memory Region Handling

Each platform uses different approaches for memory region enumeration:

```mermaid
graph TB
    subgraph "Platform Memory APIs"
        FreeBSD["`FreeBSD`<br/>Not fully implemented"]
        OpenBSD["`OpenBSD`<br/>kvm + vm_map traversal"]
        macOS["`macOS`<br/>vm_region_64()"]
    end
    
    subgraph "Common Result"
        RegionList["`QList<IRegion>`<br/>start, end, permissions"]
    end
    
    FreeBSD --> RegionList
    OpenBSD --> RegionList  
    macOS --> RegionList
```

**Sources:** [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:569-635](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:592-679]()

### Known Limitations

| Platform | Limitation | Impact |
|----------|------------|--------|
| FreeBSD | Memory regions not implemented | Limited memory inspection |
| OpenBSD | Some process info incomplete | Partial process management |
| macOS | Thread enumeration simplified | Single-thread debugging focus |
| All | ARM architecture not supported | x86/x86-64 only |

### CPU Architecture Detection

All platforms use consistent CPU type identification:

```cpp
uint64_t DebuggerCore::cpuType() const {
#ifdef EDB_X86
    return edb::string_hash("x86");
#elif defined(EDB_X86_64)  
    return edb::string_hash("x86-64");
#endif
}
```

**Sources:** [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:380-386](), [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:703-709](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:735-741]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.config.yaml](cspell.config.yaml)
- [include/ArchProcessor.h](include/ArchProcessor.h)
- [include/RegisterRef.h](include/RegisterRef.h)
- [src/arch/arm-generic/ArchProcessor.cpp](src/arch/arm-generic/ArchProcessor.cpp)
- [src/arch/arm-generic/RegisterViewModel.cpp](src/arch/arm-generic/RegisterViewModel.cpp)
- [src/arch/arm-generic/RegisterViewModel.h](src/arch/arm-generic/RegisterViewModel.h)
- [src/arch/x86-generic/ArchProcessor.cpp](src/arch/x86-generic/ArchProcessor.cpp)
- [src/capstone-edb/Instruction.cpp](src/capstone-edb/Instruction.cpp)
- [src/capstone-edb/include/Instruction.h](src/capstone-edb/include/Instruction.h)
- [src/capstone-edb/include/Operand.h](src/capstone-edb/include/Operand.h)
- [src/test/Test.cpp](src/test/Test.cpp)

</details>



This page covers edb's multi-architecture support system, which provides debugging capabilities across different CPU architectures including x86/x86-64 and ARM. The architecture support layer abstracts instruction analysis, register management, and architecture-specific debugging features through a unified interface.

For platform-specific debugging implementations (Linux, Windows, BSD), see [Platform Support](#4). For details about the plugin system that loads architecture processors, see [Plugin System](#3.2).

## Architecture Abstraction Layer

edb implements architecture support through a base `ArchProcessor` class that provides a common interface for architecture-specific operations. Each supported CPU architecture has its own implementation that handles instruction analysis, register management, and debugging semantics specific to that architecture.

### Architecture Processor Hierarchy

```mermaid
classDiagram
    class ArchProcessor {
        +updateInstructionInfo(address) QStringList
        +canStepOver(inst) bool
        +isFilling(inst) bool
        +isExecuted(inst, state) bool
        +getEffectiveAddress(inst, op, state) Result
        +setupRegisterView()
        +updateRegisterView(region_name, state)
        +registerViewModel() RegisterViewModelBase
        +aboutToResume()
        +reset()
    }
    
    class x86ArchProcessor {
        +resolve_function_parameters()
        +analyze_syscall()
        +analyze_operands()
        +analyze_jump()
        +analyze_call()
        +analyze_return()
        +is_jcc_taken()
        +format_argument()
    }
    
    class ARMArchProcessor {
        +getOperandValueGPR()
        +adjustR15Value()
        +shift()
        +capstoneRegToGPRIndex()
        +is_jcc_taken()
    }
    
    ArchProcessor <|-- x86ArchProcessor
    ArchProcessor <|-- ARMArchProcessor
    
    class RegisterViewModelBase {
        +Model
        +Category
        +SimpleRegister
        +FlagsRegister
    }
    
    x86ArchProcessor --> RegisterViewModelBase
    ARMArchProcessor --> RegisterViewModelBase
```

Sources: [include/ArchProcessor.h:34-66](), [src/arch/x86-generic/ArchProcessor.cpp:19-30](), [src/arch/arm-generic/ArchProcessor.cpp:21-27]()

### Architecture Initialization

The architecture processor system integrates with the Capstone disassembly engine to provide instruction analysis capabilities:

```mermaid
flowchart TD
    edbMain["edb Main Application"] --> ArchInit["Architecture Initialization"]
    ArchInit --> CapstoneInit["CapstoneEDB::init()"]
    CapstoneInit --> ArchSelect{Architecture Selection}
    
    ArchSelect -->|x86| X86Mode["CS_ARCH_X86 + CS_MODE_32"]
    ArchSelect -->|x86-64| X64Mode["CS_ARCH_X86 + CS_MODE_64"] 
    ArchSelect -->|ARM| ARMMode["CS_ARCH_ARM + CS_MODE_ARM"]
    ArchSelect -->|Thumb| ThumbMode["CS_ARCH_ARM + CS_MODE_THUMB"]
    ArchSelect -->|ARM64| ARM64Mode["CS_ARCH_ARM64 + CS_MODE_ARM"]
    
    X86Mode --> ProcessorCreate["Create ArchProcessor Instance"]
    X64Mode --> ProcessorCreate
    ARMMode --> ProcessorCreate 
    ThumbMode --> ProcessorCreate
    ARM64Mode --> ProcessorCreate
    
    ProcessorCreate --> RegisterSetup["Setup Register View Model"]
    RegisterSetup --> Ready["Ready for Debugging"]
```

Sources: [src/capstone-edb/Instruction.cpp:210-248](), [src/capstone-edb/include/Instruction.h:32-38]()

## x86/x86-64 Architecture Support

The x86 architecture processor handles both 32-bit and 64-bit x86 instruction sets, providing comprehensive analysis of instruction semantics, system calls, and function call conventions.

### x86 Instruction Analysis

The x86 `ArchProcessor` provides detailed instruction analysis including operand evaluation, jump prediction, and function parameter resolution:

| Analysis Type | Function | Purpose |
|---------------|----------|---------|
| Operand Analysis | `analyze_operands()` | Evaluates operand values and memory references |
| Jump Analysis | `analyze_jump()` | Predicts conditional jump outcomes |
| Call Analysis | `analyze_call()` | Resolves function calls and parameters |
| Return Analysis | `analyze_return()` | Shows return destinations |
| System Call Analysis | `analyze_syscall()` | Decodes system call parameters |

Sources: [src/arch/x86-generic/ArchProcessor.cpp:662-851](), [src/arch/x86-generic/ArchProcessor.cpp:503-516](), [src/arch/x86-generic/ArchProcessor.cpp:543-620]()

### x86 Register Management

```mermaid
flowchart LR
    subgraph "x86 Register Categories"
        GPR["General Purpose Registers<br/>rAX, rCX, rDX, rBX<br/>rSP, rBP, rSI, rDI<br/>R8-R15 (x64 only)"]
        FLAGS["Status Registers<br/>EFLAGS/RFLAGS<br/>EIP/RIP"]
        SEG["Segment Registers<br/>ES, CS, SS, DS, FS, GS"]
        FPU["FPU Registers<br/>ST0-ST7<br/>Control/Status Words"]
        SSE["SSE/AVX Registers<br/>XMM0-XMM15/31<br/>YMM0-YMM15/31<br/>ZMM0-ZMM31"]
        DEBUG["Debug Registers<br/>DR0-DR7"]
    end
    
    x86ArchProcessor --> GPR
    x86ArchProcessor --> FLAGS  
    x86ArchProcessor --> SEG
    x86ArchProcessor --> FPU
    x86ArchProcessor --> SSE
    x86ArchProcessor --> DEBUG
```

The x86 processor handles register updates through specialized functions:

- `updateGPRs()` - Updates general purpose registers with comments for string detection
- `updateGeneralStatusRegs()` - Updates instruction pointer and flags with symbol resolution
- `updateFPU()` - Updates floating point unit registers and status
- Various SIMD register update functions for XMM/YMM/ZMM registers

Sources: [src/arch/x86-generic/ArchProcessor.cpp:984-1033](), [src/arch/x86-generic/ArchProcessor.cpp:1051-1065]()

### x86 Function Call Analysis

The x86 processor implements sophisticated function call analysis that resolves parameters according to calling conventions:

```mermaid
sequenceDiagram
    participant Inst as "Call Instruction"
    participant Analyzer as "analyze_call()"
    participant ParamResolver as "resolve_function_parameters()"
    participant Prototype as "Function Prototype"
    
    Inst->>Analyzer: Call detected
    Analyzer->>Analyzer: Get effective address
    Analyzer->>Analyzer: Find symbol name
    Analyzer->>ParamResolver: Resolve parameters
    ParamResolver->>Prototype: Get function info
    ParamResolver->>ParamResolver: Read register/stack args
    ParamResolver->>ParamResolver: Format arguments by type
    ParamResolver-->>Analyzer: Formatted parameter list
    Analyzer-->>Inst: Analysis result
```

Sources: [src/arch/x86-generic/ArchProcessor.cpp:327-399](), [src/arch/x86-generic/ArchProcessor.cpp:543-620]()

## ARM Architecture Support

The ARM architecture processor supports both ARM32 and ARM64 instruction sets, handling ARM-specific addressing modes, condition codes, and register semantics.

### ARM Register Management

ARM processors use a different register organization compared to x86:

```mermaid
flowchart TB
    subgraph "ARM Register Layout"
        GPRBlock["General Purpose Registers<br/>R0-R12 (general use)<br/>R13 (SP - Stack Pointer)<br/>R14 (LR - Link Register)<br/>R15 (PC - Program Counter)"]
        
        StatusBlock["Status Registers<br/>CPSR (Current Program Status)<br/>FPSCR (Floating Point Status)"]
        
        VFPBlock["VFP/NEON Registers<br/>S0-S31 (Single precision)<br/>D0-D31 (Double precision)<br/>Q0-Q15 (Quad precision)"]
    end
    
    ARMArchProcessor --> GPRBlock
    ARMArchProcessor --> StatusBlock
    ARMArchProcessor --> VFPBlock
    
    subgraph "CPSR Bit Fields"
        CPSRBITS["N (Negative)<br/>Z (Zero)<br/>C (Carry)<br/>V (Overflow)<br/>Condition codes<br/>Interrupt masks"]
    end
    
    StatusBlock --> CPSRBITS
```

Sources: [src/arch/arm-generic/RegisterViewModel.cpp:25-54](), [src/arch/arm-generic/ArchProcessor.cpp:295-307]()

### ARM Effective Address Calculation

ARM processors have complex addressing modes that require special handling for PC-relative addressing and shifted operands:

```mermaid
flowchart TD
    GetEffAddr["getEffectiveAddress()"] --> OpType{Operand Type}
    
    OpType -->|Register| RegCalc["Direct Register Value"]
    OpType -->|Expression| ExprCalc["Memory Expression"]
    
    RegCalc --> R15Check{Is R15/PC?}
    R15Check -->|Yes| PCAdj["adjustR15Value()"]
    R15Check -->|No| RegValue["Use Register Value"]
    
    ExprCalc --> BaseReg["Get Base Register"]
    BaseReg --> IndexReg["Get Index Register"]
    IndexReg --> ShiftCalc["Apply Shift Operation"]
    ShiftCalc --> AddrCalc["Base + Displacement + Scaled Index"]
    
    PCAdj --> CPUMode{CPU Mode}
    CPUMode -->|ARM32| ARM32Adj["PC = instruction + 8"]
    CPUMode -->|Thumb| ThumbAdj["PC = instruction + 4"]
    
    ARM32Adj --> FinalAddr["Final Address"]
    ThumbAdj --> FinalAddr
    RegValue --> FinalAddr
    AddrCalc --> FinalAddr
```

Sources: [src/arch/arm-generic/ArchProcessor.cpp:173-227](), [src/arch/arm-generic/ArchProcessor.cpp:115-134](), [src/arch/arm-generic/ArchProcessor.cpp:136-168]()

## Instruction Processing with Capstone

edb integrates the Capstone disassembly engine to provide cross-architecture instruction analysis. The `CapstoneEDB` namespace wraps Capstone functionality with edb-specific enhancements.

### Instruction Class Hierarchy

```mermaid
classDiagram
    class Instruction {
        +operation() unsigned int
        +operandCount() size_t
        +byteSize() size_t
        +rva() uint64_t
        +mnemonic() string
        +operator[](n) Operand
        +conditionCode() ConditionCode
        +valid() bool
    }
    
    class Operand {
        +owner() Instruction*
        +index() size_t
        +valid() bool
        +native() op_type*
    }
    
    class Formatter {
        +toString(instruction) string
        +toString(operand) string
        +registerName(reg) string
        +setOptions(options)
        +adjustInstructionText(insn) QString
    }
    
    Instruction --> Operand : contains
    Formatter --> Instruction : formats
    Formatter --> Operand : formats
    
    class ArchitectureEnum {
        <<enumeration>>
        ARCH_X86
        ARCH_AMD64  
        ARCH_ARM32_ARM
        ARCH_ARM32_THUMB
        ARCH_ARM64
    }
```

Sources: [src/capstone-edb/include/Instruction.h:45-171](), [src/capstone-edb/include/Operand.h:16-54](), [src/capstone-edb/Instruction.cpp:42-47]()

### SIMD Instruction Analysis

The Capstone integration includes sophisticated SIMD instruction analysis for x86 architectures:

```mermaid
flowchart TD
    SIMDCheck["is_SIMD_*() Functions"] --> OpCheck{Operand Check}
    
    OpCheck --> PSCheck["is_SIMD_PS()<br/>Packed Single"]
    OpCheck --> PDCheck["is_SIMD_PD()<br/>Packed Double"] 
    OpCheck --> SSCheck["is_SIMD_SS()<br/>Scalar Single"]
    OpCheck --> SDCheck["is_SIMD_SD()<br/>Scalar Double"]
    OpCheck --> SICheck["is_SIMD_SI()<br/>Signed Integer"]
    OpCheck --> USICheck["is_SIMD_USI()<br/>Unsigned Integer"]
    
    PSCheck --> InstList1["ADDPS, MULPS, MOVAPS<br/>VADDPS, VMULPS, etc."]
    PDCheck --> InstList2["ADDPD, MULPD, MOVAPD<br/>VADDPD, VMULPD, etc."]
    SSCheck --> InstList3["ADDSS, MULSS, MOVSS<br/>VADDSS, VMULSS, etc."]
    SDCheck --> InstList4["ADDSD, MULSD, MOVSD<br/>VADDSD, VMULSD, etc."]
    
    InstList1 --> FormatPS["Format as packed float array"]
    InstList2 --> FormatPD["Format as packed double array"] 
    InstList3 --> FormatSS["Format as single float"]
    InstList4 --> FormatSD["Format as single double"]
```

Sources: [src/capstone-edb/Instruction.cpp:567-760](), [src/capstone-edb/Instruction.cpp:762-945](), [src/capstone-edb/Instruction.cpp:947-1040]()

## Architecture-Specific Analysis Features

Each architecture processor implements specialized analysis features tailored to the architecture's characteristics.

### Condition Code Analysis

Both x86 and ARM processors implement condition code analysis for predicting branch behavior:

| Architecture | Function | Condition Types |
|--------------|----------|-----------------|
| x86 | `is_jcc_taken()` | CF, PF, ZF, SF, OF flags |
| ARM | `is_jcc_taken()` | N, Z, C, V flags |

The condition code analysis examines processor flags to determine whether conditional instructions will be executed:

```mermaid
flowchart LR
    Flags["Processor Flags"] --> CondCheck["Condition Check"]
    CondCheck --> x86Conds["x86: O, NO, B, AE, E, NE<br/>BE, A, S, NS, P, NP<br/>L, GE, LE, G"]
    CondCheck --> ARMConds["ARM: EQ, NE, HS, LO<br/>MI, PL, VS, VC<br/>HI, LS, GE, LT<br/>GT, LE, AL"]
    
    x86Conds --> BranchPred["Branch Prediction"]
    ARMConds --> BranchPred
    BranchPred --> UserInfo["Display to User"]
```

Sources: [src/arch/x86-generic/ArchProcessor.cpp:405-472](), [src/arch/arm-generic/ArchProcessor.cpp:309-347]()

### System Call Analysis

The x86 architecture processor includes comprehensive system call analysis that decodes system call numbers and parameters:

```mermaid
sequenceDiagram
    participant Syscall as "System Call Instruction"
    participant Analyzer as "analyze_syscall()"
    participant XML as "syscalls.xml"
    participant Formatter as "format_argument()"
    
    Syscall->>Analyzer: SYSCALL/SYSENTER detected
    Analyzer->>XML: Query syscall by number
    XML-->>Analyzer: Syscall definition
    Analyzer->>Analyzer: Extract register values
    loop For each argument
        Analyzer->>Formatter: Format argument by type
        Formatter-->>Analyzer: Formatted value
    end
    Analyzer-->>Syscall: Complete syscall description
```

Sources: [src/arch/x86-generic/ArchProcessor.cpp:886-966](), [src/arch/x86-generic/ArchProcessor.cpp:265-325]()

This architecture support system provides edb with the flexibility to debug programs across multiple CPU architectures while maintaining a consistent debugging interface and feature set.

---

# Page: x86 Architecture

# x86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.config.yaml](cspell.config.yaml)
- [include/ArchProcessor.h](include/ArchProcessor.h)
- [include/IBreakpoint.h](include/IBreakpoint.h)
- [include/RegisterRef.h](include/RegisterRef.h)
- [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp](plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp)
- [plugins/DebuggerCore/arch/arm-generic/Breakpoint.h](plugins/DebuggerCore/arch/arm-generic/Breakpoint.h)
- [plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp](plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp)
- [plugins/DebuggerCore/arch/x86-generic/Breakpoint.h](plugins/DebuggerCore/arch/x86-generic/Breakpoint.h)
- [src/arch/x86-generic/ArchProcessor.cpp](src/arch/x86-generic/ArchProcessor.cpp)
- [src/capstone-edb/Instruction.cpp](src/capstone-edb/Instruction.cpp)
- [src/capstone-edb/include/Instruction.h](src/capstone-edb/include/Instruction.h)
- [src/capstone-edb/include/Operand.h](src/capstone-edb/include/Operand.h)

</details>



This page documents edb's support for the x86 and x86-64 (AMD64) processor architectures. It covers instruction analysis, register management, breakpoint handling, and other architecture-specific functionality. For ARM architecture support, see [ARM Architecture](#5.2). For general instruction analysis concepts, see [Instruction Analysis](#5.3).

## Overview

edb provides comprehensive x86/x86-64 debugging support through a dedicated `ArchProcessor` implementation and integration with the Capstone disassembly engine. The architecture support handles both 32-bit x86 and 64-bit x86-64 modes, with automatic detection and mode switching.

```mermaid
graph TB
    subgraph "x86 Architecture Support"
        ARCH_PROC["ArchProcessor<br/>(x86-generic)"]
        CAPSTONE_EDB["CapstoneEDB::Instruction<br/>Wrapper"]
        BREAKPOINT["Breakpoint<br/>(x86-generic)"]
        REG_MODEL["RegisterViewModel<br/>x86/x86-64 registers"]
    end
    
    subgraph "Core edb Systems"
        DEBUGGER_CORE["DebuggerCore Plugin"]
        EDB_API["edb::v1 API"]
        UI_VIEWS["UI Views<br/>(Disassembly, Registers)"]
    end
    
    subgraph "External Libraries"
        CAPSTONE["Capstone Engine<br/>CS_ARCH_X86"]
        SYSCALL_XML["syscalls.xml<br/>Linux syscall data"]
    end
    
    ARCH_PROC --> CAPSTONE_EDB
    ARCH_PROC --> BREAKPOINT
    ARCH_PROC --> REG_MODEL
    
    DEBUGGER_CORE --> ARCH_PROC
    EDB_API --> ARCH_PROC
    UI_VIEWS --> ARCH_PROC
    
    CAPSTONE_EDB --> CAPSTONE
    ARCH_PROC --> SYSCALL_XML
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:1-47](), [include/ArchProcessor.h:34-65](), [src/capstone-edb/Instruction.cpp:32-41]()

## Key Components

### ArchProcessor Implementation

The main x86 architecture processor is implemented in the `ArchProcessor` class, which provides instruction analysis, effective address calculation, and register management for x86/x86-64 processors.

```mermaid
graph TB
    subgraph "ArchProcessor Functions"
        UPDATE_INSTR["updateInstructionInfo()<br/>Analyzes current instruction"]
        GET_EFF_ADDR["getEffectiveAddress()<br/>Calculates operand addresses"]
        CAN_STEP_OVER["canStepOver()<br/>Determines step-over capability"]
        IS_EXECUTED["isExecuted()<br/>Checks instruction execution"]
        UPDATE_REGS["updateRegisterView()<br/>Updates register display"]
    end
    
    subgraph "Analysis Functions"
        ANALYZE_CALL["analyze_call()<br/>Function call analysis"]
        ANALYZE_JUMP["analyze_jump()<br/>Jump/branch analysis"]
        ANALYZE_RETURN["analyze_return()<br/>Return instruction analysis"]
        ANALYZE_SYSCALL["analyze_syscall()<br/>System call analysis"]
        ANALYZE_OPERANDS["analyze_operands()<br/>Operand value analysis"]
    end
    
    subgraph "Helper Functions"
        IS_JCC_TAKEN["is_jcc_taken()<br/>Conditional jump evaluation"]
        FORMAT_ARG["format_argument()<br/>Function argument formatting"]
        RESOLVE_PARAMS["resolve_function_parameters()<br/>Parameter resolution"]
    end
    
    UPDATE_INSTR --> ANALYZE_CALL
    UPDATE_INSTR --> ANALYZE_JUMP
    UPDATE_INSTR --> ANALYZE_RETURN
    UPDATE_INSTR --> ANALYZE_SYSCALL
    UPDATE_INSTR --> ANALYZE_OPERANDS
    
    ANALYZE_JUMP --> IS_JCC_TAKEN
    ANALYZE_CALL --> FORMAT_ARG
    ANALYZE_CALL --> RESOLVE_PARAMS
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:44-45](), [src/arch/x86-generic/ArchProcessor.cpp:402-447](), [src/arch/x86-generic/ArchProcessor.cpp:542-620]()

### Instruction Handling

x86 instructions are handled through the CapstoneEDB wrapper, which provides a unified interface to the Capstone disassembly engine with x86-specific extensions.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `CapstoneEDB::Instruction` | Instruction representation | `operation()`, `operandCount()`, `conditionCode()` |
| `CapstoneEDB::Operand` | Instruction operand wrapper | `operator->()`, `index()`, `owner()` |
| `CapstoneEDB::Formatter` | Instruction formatting | `toString()`, `registerName()`, `setOptions()` |

**Sources:** [src/capstone-edb/include/Instruction.h:45-170](), [src/capstone-edb/Instruction.cpp:210-248]()

## Register Management

The x86 architecture processor manages several register categories with different handling for 32-bit and 64-bit modes.

```mermaid
graph TB
    subgraph "Register Categories"
        GPR["General Purpose Registers<br/>RAX, RBX, RCX, RDX, RSI, RDI, RSP, RBP<br/>R8-R15 (64-bit only)"]
        FLAGS["Flags Register<br/>EFLAGS/RFLAGS"]
        SEGMENT["Segment Registers<br/>ES, CS, SS, DS, FS, GS"]
        FPU["FPU Registers<br/>ST0-ST7, Control/Status Words"]
        SIMD["SIMD Registers<br/>XMM0-XMM15/31, YMM0-YMM15/31"]
        DEBUG["Debug Registers<br/>DR0-DR7"]
    end
    
    subgraph "Register Handling"
        UPDATE_GPRS["updateGPRs()<br/>Updates general purpose registers"]
        UPDATE_STATUS["updateGeneralStatusRegs()<br/>Updates IP and flags"]
        FPU_FUNCS["FPU helper functions<br/>FSR comments, stack fault detection"]
        SIMD_ANALYSIS["SIMD operand analysis<br/>PS/PD/SS/SD detection"]
    end
    
    GPR --> UPDATE_GPRS
    FLAGS --> UPDATE_STATUS
    FPU --> FPU_FUNCS
    SIMD --> SIMD_ANALYSIS
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:984-1033](), [src/arch/x86-generic/ArchProcessor.cpp:1051-1065](), [src/capstone-edb/Instruction.cpp:567-760]()

### Register Constants and Enums

The architecture processor defines register indices and counts for different execution modes:

```mermaid
graph LR
    subgraph "Register Definitions"
        REG_INDEX["RegisterIndex enum<br/>rAX=0, rCX=1, rDX=2, etc."]
        SEG_INDEX["SegmentRegisterIndex<br/>ES, CS, SS, DS, FS, GS"]
        COUNTS["Register counts<br/>GPR32_COUNT=8, GPR64_COUNT=16<br/>SSE32_COUNT=8, SSE64_COUNT=16"]
    end
    
    subgraph "Mode Detection"
        IS_32BIT["debuggeeIs32Bit()"]
        IS_64BIT["debuggeeIs64Bit()"]
        PARAM_REGS["func_param_regs_count()<br/>0 for 32-bit, 6 for 64-bit"]
    end
    
    REG_INDEX --> IS_32BIT
    REG_INDEX --> IS_64BIT
    COUNTS --> PARAM_REGS
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:91-127](), [src/arch/x86-generic/ArchProcessor.cpp:132-134]()

## Instruction Analysis Features

### Conditional Instruction Analysis

The x86 processor provides sophisticated analysis of conditional instructions, including jump prediction and conditional move evaluation.

```mermaid
graph TB
    subgraph "Condition Code Evaluation"
        EXTRACT_CC["Extract condition code<br/>from instruction"]
        EVAL_FLAGS["Evaluate processor flags<br/>CF, PF, ZF, SF, OF"]
        DETERMINE["Determine if condition<br/>is satisfied"]
    end
    
    subgraph "Special Cases"
        JCC_VARIANTS["Jump variants<br/>JRCXZ, JECXZ, JCXZ"]
        CMOV_ANALYSIS["Conditional move<br/>analysis"]
        LOOP_ANALYSIS["Loop instruction<br/>handling"]
    end
    
    EXTRACT_CC --> EVAL_FLAGS
    EVAL_FLAGS --> DETERMINE
    DETERMINE --> JCC_VARIANTS
    DETERMINE --> CMOV_ANALYSIS
    
    subgraph "Flag Combinations"
        CF_FLAG["Carry Flag (CF)"]
        ZF_FLAG["Zero Flag (ZF)"]
        SF_FLAG["Sign Flag (SF)"]
        OF_FLAG["Overflow Flag (OF)"]
        PF_FLAG["Parity Flag (PF)"]
    end
    
    EVAL_FLAGS --> CF_FLAG
    EVAL_FLAGS --> ZF_FLAG
    EVAL_FLAGS --> SF_FLAG
    EVAL_FLAGS --> OF_FLAG
    EVAL_FLAGS --> PF_FLAG
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:405-447](), [src/arch/x86-generic/ArchProcessor.cpp:453-472](), [src/arch/x86-generic/ArchProcessor.cpp:488-497]()

### Function Call Analysis

The architecture processor provides comprehensive analysis of function calls, including parameter resolution and calling convention handling.

| Feature | 32-bit x86 | 64-bit x86-64 |
|---------|------------|---------------|
| Parameter Registers | None (stack-based) | RDI, RSI, RDX, RCX, R8, R9 |
| Parameter Passing | All on stack | First 6 in registers, rest on stack |
| Return Value | EAX | RAX |
| Stack Alignment | 4-byte | 16-byte |

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:374-399](), [src/arch/x86-generic/ArchProcessor.cpp:384-390]()

### SIMD Instruction Support

The x86 processor includes extensive SIMD instruction analysis with support for different data types and vector widths.

```mermaid
graph TB
    subgraph "SIMD Data Types"
        PS["Packed Single (PS)<br/>32-bit floats"]
        PD["Packed Double (PD)<br/>64-bit floats"]
        SS["Scalar Single (SS)<br/>32-bit float"]
        SD["Scalar Double (SD)<br/>64-bit float"]
    end
    
    subgraph "SIMD Analysis Functions"
        IS_SIMD_PS["is_SIMD_PS()<br/>Detects packed single operations"]
        IS_SIMD_PD["is_SIMD_PD()<br/>Detects packed double operations"]
        IS_SIMD_SS["is_SIMD_SS()<br/>Detects scalar single operations"]
        IS_SIMD_SD["is_SIMD_SD()<br/>Detects scalar double operations"]
    end
    
    subgraph "Vector Registers"
        XMM["XMM Registers<br/>128-bit vectors"]
        YMM["YMM Registers<br/>256-bit vectors"]
        ZMM["ZMM Registers<br/>512-bit vectors"]
    end
    
    PS --> IS_SIMD_PS
    PD --> IS_SIMD_PD
    SS --> IS_SIMD_SS
    SD --> IS_SIMD_SD
    
    IS_SIMD_PS --> XMM
    IS_SIMD_PS --> YMM
    IS_SIMD_PS --> ZMM
```

**Sources:** [src/capstone-edb/Instruction.cpp:567-760](), [src/capstone-edb/Instruction.cpp:947-1040](), [src/arch/x86-generic/ArchProcessor.cpp:691-725]()

## Breakpoint Support

x86 breakpoints are implemented using various instruction types, each with different characteristics and use cases.

### Breakpoint Types

```mermaid
graph TB
    subgraph "Software Breakpoint Types"
        INT3["INT3 (0xCC)<br/>Standard breakpoint"]
        INT1["INT1 (0xF1)<br/>ICEBP instruction"]
        HLT["HLT (0xF4)<br/>Halt instruction"]
        CLI["CLI (0xFA)<br/>Clear interrupt flag"]
        STI["STI (0xFB)<br/>Set interrupt flag"]
        UD2["UD2 (0x0F 0x0B)<br/>Undefined instruction"]
    end
    
    subgraph "Breakpoint Properties"
        SIZE["Instruction size<br/>1 or 2 bytes"]
        BEHAVIOR["Exception behavior<br/>INT3, SIGILL, etc."]
        REWIND["Rewind requirements<br/>0, 1, or 2 bytes"]
    end
    
    INT3 --> SIZE
    INT1 --> SIZE
    UD2 --> SIZE
    
    SIZE --> BEHAVIOR
    BEHAVIOR --> REWIND
```

**Sources:** [plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp:28-40](), [plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp:58-74](), [plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp:209-211]()

### Breakpoint Implementation

The x86 `Breakpoint` class manages software breakpoints by replacing original instruction bytes with breakpoint instructions.

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `enable()` | Activates breakpoint | Saves original bytes, writes breakpoint instruction |
| `disable()` | Deactivates breakpoint | Restores original instruction bytes |
| `hit()` | Records breakpoint hit | Increments hit counter |
| `possibleRewindSizes()` | Returns rewind options | `{1, 0, 2}` for different instruction types |

**Sources:** [plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp:105-164](), [plugins/DebuggerCore/arch/x86-generic/Breakpoint.h:52-75]()

## System Call Analysis

The x86 architecture processor provides detailed system call analysis for Linux, including parameter formatting and error code translation.

```mermaid
graph TB
    subgraph "Syscall Analysis"
        DETECT["Detect syscall instruction<br/>SYSCALL, SYSENTER, INT 0x80"]
        LOOKUP["Look up syscall number<br/>in syscalls.xml"]
        FORMAT["Format parameters<br/>according to calling convention"]
        DISPLAY["Display syscall info<br/>name, arguments, return value"]
    end
    
    subgraph "Parameter Sources"
        REGS_64["x86-64 registers<br/>RDI, RSI, RDX, RCX, R8, R9"]
        REGS_32["x86 registers<br/>EBX, ECX, EDX, ESI, EDI, EBP"]
        STACK["Stack arguments<br/>for additional parameters"]
    end
    
    DETECT --> LOOKUP
    LOOKUP --> FORMAT
    FORMAT --> DISPLAY
    
    FORMAT --> REGS_64
    FORMAT --> REGS_32
    FORMAT --> STACK
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:886-966](), [src/arch/x86-generic/ArchProcessor.cpp:891-913]()

---

# Page: ARM Architecture

# ARM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/IBreakpoint.h](include/IBreakpoint.h)
- [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp](plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp)
- [plugins/DebuggerCore/arch/arm-generic/Breakpoint.h](plugins/DebuggerCore/arch/arm-generic/Breakpoint.h)
- [plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp](plugins/DebuggerCore/arch/x86-generic/Breakpoint.cpp)
- [plugins/DebuggerCore/arch/x86-generic/Breakpoint.h](plugins/DebuggerCore/arch/x86-generic/Breakpoint.h)
- [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.cpp](plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.cpp)
- [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.h](plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.h)
- [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp](plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp)
- [src/arch/arm-generic/ArchProcessor.cpp](src/arch/arm-generic/ArchProcessor.cpp)
- [src/arch/arm-generic/RegisterViewModel.cpp](src/arch/arm-generic/RegisterViewModel.cpp)
- [src/arch/arm-generic/RegisterViewModel.h](src/arch/arm-generic/RegisterViewModel.h)
- [src/test/Test.cpp](src/test/Test.cpp)

</details>



This document covers edb's support for ARM architecture debugging, including ARM32 and Thumb instruction modes. It details the architecture-specific components, register management, instruction analysis, and debugging capabilities for ARM processors.

For general instruction analysis concepts that apply across all architectures, see [Instruction Analysis](#5.3). For platform-specific debugging implementations, see [Linux Debugging](#4.1) and [Other Platforms](#4.3).

## ARM CPU Modes

edb supports debugging ARM processors in multiple execution modes:

| Mode | Description | Instruction Size | Address Alignment |
|------|-------------|------------------|-------------------|
| ARM32 | Traditional 32-bit ARM instructions | 4 bytes | 4-byte aligned |
| Thumb | Compressed 16-bit instructions | 2 bytes | 2-byte aligned |
| Thumb-2 | Mixed 16/32-bit instructions | 2 or 4 bytes | 2-byte aligned |

The debugger automatically detects and switches between modes based on the CPSR T-bit and instruction pointer alignment. Jazelle mode is recognized but not supported for single-stepping operations.

**Sources:** [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp:217-220](), [src/arch/arm-generic/ArchProcessor.cpp:120-131]()

## Architecture Components

```mermaid
graph TB
    subgraph "ARM Architecture Layer"
        ArchProc["ArchProcessor<br/>getEffectiveAddress()<br/>isExecuted()<br/>updateRegisterView()"]
        RegVM["RegisterViewModel<br/>updateGPR()<br/>updateCPSR()<br/>updateVFP()"]
    end
    
    subgraph "Platform Implementation"
        PlatState["PlatformState<br/>GPR struct<br/>VFP struct<br/>fillFrom()"]
        PlatThread["PlatformThread<br/>getState()<br/>setState()<br/>doStep()"]
        BP["Breakpoint<br/>ARM32/Thumb types<br/>UDF/BKPT instructions"]
    end
    
    subgraph "Linux Kernel Interface"
        PTRACE["ptrace syscalls<br/>PTRACE_GETREGS<br/>PTRACE_GETVFPREGS<br/>PTRACE_SETHBPREGS"]
        UserStructs["user_regs<br/>user_vfp<br/>Kernel structures"]
    end
    
    subgraph "Capstone Integration"
        InstAnalysis["Instruction Analysis<br/>ARM_INS_* opcodes<br/>Operand processing"]
    end
    
    ArchProc --> PlatState
    ArchProc --> InstAnalysis
    RegVM --> PlatState
    PlatThread --> PlatState
    PlatThread --> BP
    PlatState --> PTRACE
    PlatState --> UserStructs
    ArchProc --> InstAnalysis
    
    style ArchProc fill:#f9f9f9
    style PlatState fill:#f9f9f9
    style PlatThread fill:#f9f9f9
    style BP fill:#f9f9f9
```

**Sources:** [src/arch/arm-generic/ArchProcessor.cpp:243-247](), [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.cpp:44-46](), [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp:126-136]()

## Register Management

### Register Hierarchy

```mermaid
graph TD
    subgraph "ARM Register Types"
        subgraph "General Purpose Registers"
            GPR["R0-R15<br/>32-bit registers"]
            Aliases["Aliases:<br/>SP=R13, LR=R14, PC=R15<br/>FP=R11, IP=R12"]
        end
        
        subgraph "Status Registers"
            CPSR["CPSR<br/>Current Program Status<br/>N,Z,C,V flags<br/>Mode bits, T-bit"]
        end
        
        subgraph "VFP Registers"
            VFPData["D0-D31<br/>64-bit floating point"]
            FPSCR["FPSCR<br/>Floating Point Status<br/>Control Register"]
        end
    end
    
    subgraph "Platform State Structure"
        GPRStruct["PlatformState::GPR<br/>GPRegs[16]<br/>cpsr<br/>filled flag"]
        VFPStruct["PlatformState::VFP<br/>d[32]<br/>fpscr<br/>filled flag"]
    end
    
    GPR --> GPRStruct
    CPSR --> GPRStruct
    VFPData --> VFPStruct
    FPSCR --> VFPStruct
    Aliases -.-> GPR
    
    style GPRStruct fill:#f9f9f9
    style VFPStruct fill:#f9f9f9
```

The `PlatformState` class manages ARM register state through two main structures:

- **GPR structure**: Contains 16 general-purpose registers plus CPSR
- **VFP structure**: Contains 32 double-precision floating-point registers plus FPSCR

Register name resolution supports multiple aliases (e.g., "sp", "r13" for stack pointer).

**Sources:** [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.h:82-107](), [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.cpp:23-39]()

### Register Access Methods

| Method | Purpose | Register Types |
|--------|---------|----------------|
| `gpRegister(n)` | Access GPR by index | R0-R15 |
| `value(name)` | Access register by name | All named registers |
| `flagsRegister()` | Get CPSR register | Status register |
| `instructionPointerRegister()` | Get PC register | Program counter |

**Sources:** [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.cpp:292-300](), [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformState.cpp:96-112]()

## Instruction Processing

### Effective Address Calculation

The `ArchProcessor::getEffectiveAddress()` method handles ARM-specific addressing modes:

1. **Register operands**: Direct register values with R15 adjustment
2. **Memory expressions**: Base + index + displacement with shifting
3. **R15 special handling**: ARM32 mode (+8), Thumb mode (+4)

```mermaid
graph LR
    subgraph "Address Calculation Flow"
        Input["Instruction + Operand + State"]
        RegCheck{"Register<br/>Operand?"}
        MemCheck{"Memory<br/>Expression?"}
        
        RegProc["Get register value<br/>Apply R15 adjustment"]
        MemProc["Base + displacement<br/>+ scaled index<br/>+ shift operations"]
        
        R15Adj["R15 Adjustment:<br/>ARM32: +8<br/>Thumb: +4"]
        ShiftOp["Shift Operations:<br/>LSL, LSR, ASR<br/>ROR, RRX"]
        
        Result["Effective Address"]
    end
    
    Input --> RegCheck
    Input --> MemCheck
    RegCheck -->|Yes| RegProc
    MemCheck -->|Yes| MemProc
    
    RegProc --> R15Adj
    MemProc --> ShiftOp
    R15Adj --> Result
    ShiftOp --> Result
    
    style RegProc fill:#f9f9f9
    style MemProc fill:#f9f9f9
```

**Sources:** [src/arch/arm-generic/ArchProcessor.cpp:173-227](), [src/arch/arm-generic/ArchProcessor.cpp:115-134](), [src/arch/arm-generic/ArchProcessor.cpp:136-168]()

### Conditional Execution

ARM instructions support conditional execution based on CPSR flags. The `isExecuted()` method evaluates condition codes:

| Condition | Flags | Description |
|-----------|-------|-------------|
| EQ | Z=1 | Equal |
| NE | Z=0 | Not Equal |
| CS/HS | C=1 | Carry Set/Higher Same |
| CC/LO | C=0 | Carry Clear/Lower |
| MI | N=1 | Minus/Negative |
| PL | N=0 | Plus/Positive |
| VS | V=1 | Overflow Set |
| VC | V=0 | Overflow Clear |

**Sources:** [src/arch/arm-generic/ArchProcessor.cpp:309-347](), [src/arch/arm-generic/ArchProcessor.cpp:438-440]()

## Breakpoint Implementation

### Breakpoint Types

ARM breakpoints use various instruction encodings to halt execution:

```mermaid
graph TD
    subgraph "ARM Breakpoint Types"
        Auto["Automatic<br/>Mode-dependent selection"]
        
        subgraph "UDF Instructions"
            ARM32UDF["ARM32 UDF<br/>0xe7f001f0<br/>4 bytes"]
            ThumbUDF["Thumb UDF<br/>0xde01<br/>2 bytes"]
            Thumb2UDF["Thumb-2 UDF.W<br/>0xf7f0a000<br/>4 bytes"]
            Universal["Universal UDF<br/>0xe7fddee0<br/>4 bytes"]
        end
        
        subgraph "BKPT Instructions"
            ARM32BKPT["ARM32 BKPT<br/>0xe1200070<br/>4 bytes"]
            ThumbBKPT["Thumb BKPT<br/>0xbe00<br/>2 bytes"]
        end
    end
    
    Auto --> ARM32UDF
    Auto --> ThumbUDF
    
    style Auto fill:#f9f9f9
    style ARM32UDF fill:#f9f9f9
    style ThumbUDF fill:#f9f9f9
```

The automatic mode selects appropriate breakpoint encoding based on current CPU mode detected via `edb::v1::debugger_core->cpuMode()`.

**Sources:** [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp:28-40](), [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp:54-65](), [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp:102-128]()

### Breakpoint Management

The `Breakpoint` class handles:
- **Enabling**: Overwrites target instruction with breakpoint encoding
- **Disabling**: Restores original instruction bytes
- **Type switching**: Changes breakpoint encoding while preserving state

**Sources:** [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp:93-143](), [plugins/DebuggerCore/arch/arm-generic/Breakpoint.cpp:149-159]()

## Single Stepping

### Step Implementation Strategy

ARM single stepping uses software breakpoints due to limited hardware single-step support. The `doStep()` method analyzes the current instruction and places a breakpoint at the next execution address.

```mermaid
flowchart TD
    Start["doStep() called"]
    GetState["Get current thread state"]
    CheckMode{"Check CPU mode<br/>and IT block"}
    
    Disasm["Disassemble current instruction"]
    ModifiesPC{"Instruction<br/>modifies PC?"}
    
    CalcNext["Calculate next address<br/>= PC + instruction_size"]
    
    subgraph "PC-Modifying Instructions"
        CheckBranch{"Branch instruction?<br/>B, BL, BX, BLX"}
        CheckLDR{"LDR with<br/>PC destination?"}
        CheckPOP{"POP with<br/>PC in list?"}
        
        BranchCalc["Calculate branch target<br/>Handle mode switch"]
        LDRCalc["Read memory address<br/>Handle mode switch"]
        POPCalc["Read from stack<br/>SP + offset"]
    end
    
    SetBP["Set single-step breakpoint<br/>at calculated address"]
    Continue["Continue execution"]
    
    Start --> GetState
    GetState --> CheckMode
    CheckMode -->|Invalid mode| Error
    CheckMode -->|Valid| Disasm
    
    Disasm --> ModifiesPC
    ModifiesPC -->|No| CalcNext
    ModifiesPC -->|Yes| CheckBranch
    
    CheckBranch -->|Yes| BranchCalc
    CheckBranch -->|No| CheckLDR
    CheckLDR -->|Yes| LDRCalc
    CheckLDR -->|No| CheckPOP
    CheckPOP -->|Yes| POPCalc
    
    CalcNext --> SetBP
    BranchCalc --> SetBP
    LDRCalc --> SetBP
    POPCalc --> SetBP
    SetBP --> Continue
    
    style GetState fill:#f9f9f9
    style SetBP fill:#f9f9f9
    style Continue fill:#f9f9f9
```

**Sources:** [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp:195-368](), [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp:225-337]()

### Instruction-Specific Handling

The single stepper handles these ARM instruction categories:

1. **Branch Instructions** (`ARM_INS_B`, `ARM_INS_BL`, `ARM_INS_BX`, `ARM_INS_BLX`): Calculate target address, handle mode switches
2. **Load to PC** (`ARM_INS_LDR` with PC destination): Read target from memory
3. **Stack Operations** (`ARM_INS_POP` with PC): Read return address from stack

Special considerations:
- **Mode switching**: BX/BLX instructions can switch between ARM32 and Thumb modes
- **Address alignment**: Ensures breakpoints align to instruction boundaries
- **IT blocks**: Thumb-2 IT blocks are detected but not yet supported for single stepping

**Sources:** [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp:237-336](), [plugins/DebuggerCore/unix/linux/arch/arm-generic/PlatformThread.cpp:217-220]()

---

# Page: Instruction Analysis

# Instruction Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.config.yaml](cspell.config.yaml)
- [include/ArchProcessor.h](include/ArchProcessor.h)
- [include/IBinary.h](include/IBinary.h)
- [include/RegisterRef.h](include/RegisterRef.h)
- [plugins/BinaryInfo/ELF32.cpp](plugins/BinaryInfo/ELF32.cpp)
- [plugins/BinaryInfo/ELF64.cpp](plugins/BinaryInfo/ELF64.cpp)
- [plugins/BinaryInfo/ELFXX.cpp](plugins/BinaryInfo/ELFXX.cpp)
- [plugins/BinaryInfo/ELFXX.h](plugins/BinaryInfo/ELFXX.h)
- [plugins/BinaryInfo/PE32.cpp](plugins/BinaryInfo/PE32.cpp)
- [plugins/BinaryInfo/PE32.h](plugins/BinaryInfo/PE32.h)
- [plugins/BinaryInfo/symbols.cpp](plugins/BinaryInfo/symbols.cpp)
- [src/MemoryRegions.cpp](src/MemoryRegions.cpp)
- [src/arch/x86-generic/ArchProcessor.cpp](src/arch/x86-generic/ArchProcessor.cpp)
- [src/capstone-edb/Instruction.cpp](src/capstone-edb/Instruction.cpp)
- [src/capstone-edb/include/Instruction.h](src/capstone-edb/include/Instruction.h)
- [src/capstone-edb/include/Operand.h](src/capstone-edb/include/Operand.h)

</details>



## Purpose and Scope

The instruction analysis system in edb provides comprehensive disassembly, formatting, and semantic analysis of machine instructions across multiple CPU architectures. This system bridges the gap between raw machine code bytes and meaningful debugging information, enabling features like instruction interpretation, operand evaluation, and control flow analysis.

For information about architecture-specific register handling, see [x86 Architecture](#5.1) and [ARM Architecture](#5.2). For broader architectural overview, see [Core Architecture](#3).

## Core Components

The instruction analysis system is built around several key components that work together to provide comprehensive instruction processing capabilities.

```mermaid
graph TB
    subgraph "Capstone Integration Layer"
        CAPSTONE_EDB["CapstoneEDB Namespace"]
        INSTRUCTION["Instruction Class"]
        OPERAND["Operand Class"] 
        FORMATTER["Formatter Class"]
    end
    
    subgraph "Architecture Processing"
        ARCH_PROC["ArchProcessor"]
        UPDATE_INST["updateInstructionInfo()"]
        ANALYZE_FUNCS["Analysis Functions"]
    end
    
    subgraph "Platform Support"
        X86_SUPPORT["x86/x86-64 Support"]
        ARM_SUPPORT["ARM32/ARM64 Support"]
        CAPSTONE_LIB["Capstone Library"]
    end
    
    subgraph "Analysis Types"
        JUMP_ANALYSIS["Jump Analysis"]
        CALL_ANALYSIS["Call Analysis"] 
        OPERAND_ANALYSIS["Operand Analysis"]
        SIMD_ANALYSIS["SIMD Analysis"]
    end
    
    CAPSTONE_EDB --> INSTRUCTION
    CAPSTONE_EDB --> OPERAND
    CAPSTONE_EDB --> FORMATTER
    
    INSTRUCTION --> ARCH_PROC
    ARCH_PROC --> UPDATE_INST
    UPDATE_INST --> ANALYZE_FUNCS
    
    ANALYZE_FUNCS --> JUMP_ANALYSIS
    ANALYZE_FUNCS --> CALL_ANALYSIS
    ANALYZE_FUNCS --> OPERAND_ANALYSIS
    ANALYZE_FUNCS --> SIMD_ANALYSIS
    
    CAPSTONE_LIB --> X86_SUPPORT
    CAPSTONE_LIB --> ARM_SUPPORT
    X86_SUPPORT --> INSTRUCTION
    ARM_SUPPORT --> INSTRUCTION
```

**Sources:** [src/capstone-edb/include/Instruction.h:1-177](), [src/capstone-edb/include/Operand.h:1-58](), [include/ArchProcessor.h:1-68]()

### Instruction Class

The `Instruction` class serves as the primary interface for individual machine instructions, wrapping Capstone's `cs_insn` structure with additional edb-specific functionality.

```mermaid
graph LR
    subgraph "Instruction Creation"
        RAW_BYTES["Raw Machine Code"]
        CAPSTONE_DECODE["cs_disasm()"]
        INSTRUCTION_OBJ["Instruction Object"]
    end
    
    subgraph "Instruction Properties"
        OPERATION["operation()"]
        OPERANDS["operand(n)"]
        MNEMONIC["mnemonic()"]
        CONDITION["conditionCode()"]
        SIZE["byteSize()"]
        RVA["rva()"]
    end
    
    subgraph "Validation"
        VALID_CHECK["valid()"]
        BOOL_CONV["operator bool()"]
    end
    
    RAW_BYTES --> CAPSTONE_DECODE
    CAPSTONE_DECODE --> INSTRUCTION_OBJ
    INSTRUCTION_OBJ --> OPERATION
    INSTRUCTION_OBJ --> OPERANDS
    INSTRUCTION_OBJ --> MNEMONIC
    INSTRUCTION_OBJ --> CONDITION
    INSTRUCTION_OBJ --> SIZE
    INSTRUCTION_OBJ --> RVA
    INSTRUCTION_OBJ --> VALID_CHECK
    INSTRUCTION_OBJ --> BOOL_CONV
```

**Sources:** [src/capstone-edb/include/Instruction.h:45-171](), [src/capstone-edb/Instruction.cpp:271-293]()

## Capstone Integration

The system integrates with the Capstone disassembly engine through the `CapstoneEDB` namespace, providing architecture-agnostic instruction processing with platform-specific optimizations.

```mermaid
graph TB
    subgraph "Architecture Initialization"
        ARCH_DETECT["Architecture Detection"]
        CS_OPEN["cs_open()"]
        CS_OPTION["cs_option()"]
        INIT_SUCCESS["capstoneInitialized = true"]
    end
    
    subgraph "Supported Architectures" 
        X86_32["ARCH_X86 (CS_MODE_32)"]
        X86_64["ARCH_AMD64 (CS_MODE_64)"]
        ARM32_ARM["ARCH_ARM32_ARM"]
        ARM32_THUMB["ARCH_ARM32_THUMB"] 
        ARM64["ARCH_ARM64"]
    end
    
    subgraph "Disassembly Process"
        BYTES_IN["Machine Code Bytes"]
        CS_DISASM["cs_disasm()"]
        CS_INSN["cs_insn Structure"]
        INSTRUCTION_WRAP["Instruction Wrapper"]
    end
    
    subgraph "Formatting Options"
        SYNTAX["Intel/AT&T Syntax"]
        CAPITALIZATION["Upper/Lower Case"]
        TABS["Tab Formatting"]
        RIP_RELATIVE["RIP-Relative Simplification"]
    end
    
    ARCH_DETECT --> CS_OPEN
    CS_OPEN --> CS_OPTION
    CS_OPTION --> INIT_SUCCESS
    
    X86_32 --> CS_OPEN
    X86_64 --> CS_OPEN
    ARM32_ARM --> CS_OPEN
    ARM32_THUMB --> CS_OPEN
    ARM64 --> CS_OPEN
    
    BYTES_IN --> CS_DISASM
    CS_DISASM --> CS_INSN
    CS_INSN --> INSTRUCTION_WRAP
    
    SYNTAX --> CS_OPTION
    CAPITALIZATION --> INSTRUCTION_WRAP
    TABS --> INSTRUCTION_WRAP
    RIP_RELATIVE --> INSTRUCTION_WRAP
```

**Sources:** [src/capstone-edb/Instruction.cpp:210-248](), [src/capstone-edb/Instruction.cpp:441-458]()

## Instruction Analysis Process

The `ArchProcessor` class orchestrates comprehensive instruction analysis through its `updateInstructionInfo` method, which coordinates various specialized analysis functions.

```mermaid
flowchart TD
    START["updateInstructionInfo(address)"]
    
    GET_INST["Get Instruction at Address"]
    CHECK_VALID{"Instruction Valid?"}
    
    subgraph "Analysis Dispatch"
        JUMP_CHECK{"is_jump()?"}
        CALL_CHECK{"is_call()?"}
        RET_CHECK{"is_return()?"}
        CMOV_CHECK{"is_conditional_move()?"}
        SYSCALL_CHECK{"is_syscall()?"}
    end
    
    subgraph "Specific Analysis Functions"
        ANALYZE_JUMP["analyze_jump()"]
        ANALYZE_CALL["analyze_call()"]
        ANALYZE_RETURN["analyze_return()"]
        ANALYZE_CMOV["analyze_cmov()"]
        ANALYZE_SYSCALL["analyze_syscall()"]
    end
    
    ANALYZE_OPERANDS["analyze_operands()"]
    ANALYZE_TARGETS["analyze_jump_targets()"]
    
    RETURN_RESULTS["Return QStringList"]
    
    START --> GET_INST
    GET_INST --> CHECK_VALID
    CHECK_VALID -->|No| RETURN_RESULTS
    CHECK_VALID -->|Yes| JUMP_CHECK
    
    JUMP_CHECK -->|Yes| ANALYZE_JUMP
    JUMP_CHECK -->|No| CALL_CHECK
    CALL_CHECK -->|Yes| ANALYZE_CALL
    CALL_CHECK -->|No| RET_CHECK
    RET_CHECK -->|Yes| ANALYZE_RETURN
    RET_CHECK -->|No| CMOV_CHECK
    CMOV_CHECK -->|Yes| ANALYZE_CMOV
    CMOV_CHECK -->|No| SYSCALL_CHECK
    SYSCALL_CHECK -->|Yes| ANALYZE_SYSCALL
    
    ANALYZE_JUMP --> ANALYZE_OPERANDS
    ANALYZE_CALL --> ANALYZE_OPERANDS
    ANALYZE_RETURN --> ANALYZE_OPERANDS
    ANALYZE_CMOV --> ANALYZE_OPERANDS
    ANALYZE_SYSCALL --> ANALYZE_OPERANDS
    SYSCALL_CHECK -->|No| ANALYZE_OPERANDS
    
    ANALYZE_OPERANDS --> ANALYZE_TARGETS
    ANALYZE_TARGETS --> RETURN_RESULTS
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:488-516](), [src/arch/x86-generic/ArchProcessor.cpp:543-620](), [src/arch/x86-generic/ArchProcessor.cpp:522-537]()

### Jump Analysis

Jump instruction analysis determines whether conditional jumps will be taken based on current processor flags and evaluates jump targets.

```mermaid
graph TB
    subgraph "Condition Evaluation"
        FLAGS_REG["Processor Flags Register"]
        EXTRACT_FLAGS["Extract CF, PF, ZF, SF, OF"]
        CONDITION_CODE["Instruction Condition Code"]
        IS_JCC_TAKEN["is_jcc_taken()"]
    end
    
    subgraph "Special Cases"
        RCXZ_CHECK["CC_RCXZ: RCX == 0?"]
        ECXZ_CHECK["CC_ECXZ: ECX == 0?"]
        CXZ_CHECK["CC_CXZ: CX == 0?"]
        UNCONDITIONAL["CC_UNCONDITIONAL"]
    end
    
    subgraph "Flag Combinations"
        OF_CHECK["Overflow (OF)"]
        CF_CHECK["Carry (CF)"]
        ZF_CHECK["Zero (ZF)"]
        SF_CHECK["Sign (SF)"]
        PF_CHECK["Parity (PF)"]
        COMPLEX_COND["Complex Conditions (SF != OF, etc.)"]
    end
    
    subgraph "Analysis Result"
        TAKEN["jump taken"]
        NOT_TAKEN["jump NOT taken"]
        TARGET_INFO["Jump Target Information"]
    end
    
    FLAGS_REG --> EXTRACT_FLAGS
    EXTRACT_FLAGS --> IS_JCC_TAKEN
    CONDITION_CODE --> IS_JCC_TAKEN
    
    IS_JCC_TAKEN --> RCXZ_CHECK
    IS_JCC_TAKEN --> ECXZ_CHECK
    IS_JCC_TAKEN --> CXZ_CHECK
    IS_JCC_TAKEN --> UNCONDITIONAL
    
    EXTRACT_FLAGS --> OF_CHECK
    EXTRACT_FLAGS --> CF_CHECK
    EXTRACT_FLAGS --> ZF_CHECK
    EXTRACT_FLAGS --> SF_CHECK
    EXTRACT_FLAGS --> PF_CHECK
    OF_CHECK --> COMPLEX_COND
    SF_CHECK --> COMPLEX_COND
    
    IS_JCC_TAKEN --> TAKEN
    IS_JCC_TAKEN --> NOT_TAKEN
    TAKEN --> TARGET_INFO
    NOT_TAKEN --> TARGET_INFO
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:405-447](), [src/arch/x86-generic/ArchProcessor.cpp:453-472](), [src/arch/x86-generic/ArchProcessor.cpp:503-516]()

## Operand Analysis

The operand analysis system evaluates instruction operands to provide detailed information about memory references, register contents, and immediate values.

```mermaid
graph TB
    subgraph "Operand Types"
        IMMEDIATE["Immediate Values"]
        REGISTER["Register Operands"] 
        EXPRESSION["Memory Expressions"]
    end
    
    subgraph "Register Analysis"
        REG_VALUE["Register Value Lookup"]
        SIMD_CHECK["SIMD Type Detection"]
        FPU_CHECK["FPU Type Detection"]
        VALUE_FORMAT["Value Formatting"]
    end
    
    subgraph "Memory Analysis"
        EFFECTIVE_ADDR["Calculate Effective Address"]
        READ_MEMORY["Read Memory Content"]
        SIZE_DETECTION["Operand Size Detection"]
        FORMAT_CONTENT["Format Memory Content"]
    end
    
    subgraph "Specialized Formatting"
        FLOAT_FORMAT["Floating Point Values"]
        PACKED_FORMAT["Packed SIMD Values"]
        STRING_FORMAT["String Detection"]
        SYMBOL_LOOKUP["Symbol Resolution"]
    end
    
    subgraph "Output Generation"
        FORMAT_STRING["Formatted String"]
        ERROR_HANDLING["Error Messages"]
    end
    
    REGISTER --> REG_VALUE
    REG_VALUE --> SIMD_CHECK
    REG_VALUE --> FPU_CHECK
    SIMD_CHECK --> VALUE_FORMAT
    FPU_CHECK --> VALUE_FORMAT
    
    EXPRESSION --> EFFECTIVE_ADDR
    EFFECTIVE_ADDR --> READ_MEMORY
    READ_MEMORY --> SIZE_DETECTION
    SIZE_DETECTION --> FORMAT_CONTENT
    
    VALUE_FORMAT --> FLOAT_FORMAT
    VALUE_FORMAT --> PACKED_FORMAT
    FORMAT_CONTENT --> STRING_FORMAT
    FORMAT_CONTENT --> SYMBOL_LOOKUP
    
    FLOAT_FORMAT --> FORMAT_STRING
    PACKED_FORMAT --> FORMAT_STRING
    STRING_FORMAT --> FORMAT_STRING
    SYMBOL_LOOKUP --> FORMAT_STRING
    
    IMMEDIATE --> FORMAT_STRING
    FORMAT_STRING --> ERROR_HANDLING
```

**Sources:** [src/arch/x86-generic/ArchProcessor.cpp:659-851](), [src/arch/x86-generic/ArchProcessor.cpp:640-656](), [src/arch/x86-generic/ArchProcessor.cpp:622-638]()

## SIMD and Specialized Instruction Support

The system provides comprehensive support for SIMD (Single Instruction, Multiple Data) instructions and other specialized instruction types through detailed operand type analysis.

```mermaid
graph TB
    subgraph "SIMD Detection Functions"
        IS_SIMD_PS["is_SIMD_PS()"]
        IS_SIMD_PD["is_SIMD_PD()"]
        IS_SIMD_SS["is_SIMD_SS()"]
        IS_SIMD_SD["is_SIMD_SD()"]
        IS_SIMD_SI["is_SIMD_SI()"]
        IS_SIMD_USI["is_SIMD_USI()"]
    end
    
    subgraph "Instruction Categories"
        AVX_FAMILY["AVX/AVX2/AVX-512"]
        SSE_FAMILY["SSE/SSE2/SSE3/SSE4"]
        FMA_FAMILY["FMA3/FMA4"]
        GATHER_SCATTER["Gather/Scatter"]
        CONVERSION["Conversion Instructions"]
    end
    
    subgraph "Operand Analysis"
        PACKED_SINGLE["Packed Single (PS)"]
        PACKED_DOUBLE["Packed Double (PD)"]
        SCALAR_SINGLE["Scalar Single (SS)"]
        SCALAR_DOUBLE["Scalar Double (SD)"]
        SIGNED_INT["Signed Integer (SI)"]
        UNSIGNED_INT["Unsigned Integer (USI)"]
    end
    
    subgraph "Special Cases"
        MASK_OPERANDS["Mask Register Operands"]
        MEMORY_VSIB["VSIB Memory Addressing"]
        BROADCAST["Broadcast Operations"]
        BLENDING["Blend/Permute Operations"]
    end
    
    IS_SIMD_PS --> PACKED_SINGLE
    IS_SIMD_PD --> PACKED_DOUBLE
    IS_SIMD_SS --> SCALAR_SINGLE
    IS_SIMD_SD --> SCALAR_DOUBLE
    IS_SIMD_SI --> SIGNED_INT
    IS_SIMD_USI --> UNSIGNED_INT
    
    AVX_FAMILY --> IS_SIMD_PS
    AVX_FAMILY --> IS_SIMD_PD
    SSE_FAMILY --> IS_SIMD_SS
    SSE_FAMILY --> IS_SIMD_SD
    FMA_FAMILY --> IS_SIMD_PS
    GATHER_SCATTER --> MEMORY_VSIB
    CONVERSION --> IS_SIMD_SI
    
    MASK_OPERANDS --> BLENDING
    MEMORY_VSIB --> GATHER_SCATTER
    BROADCAST --> PACKED_SINGLE
    BROADCAST --> PACKED_DOUBLE
```

**Sources:** [src/capstone-edb/Instruction.cpp:567-760](), [src/capstone-edb/Instruction.cpp:762-945](), [src/capstone-edb/Instruction.cpp:947-1040]()

### Formatter Integration

The `Formatter` class provides customizable instruction formatting with support for different assembly syntaxes and display preferences.

```mermaid
graph LR
    subgraph "Format Options"
        SYNTAX_CHOICE["Intel vs AT&T Syntax"]
        CASE_CHOICE["Upper vs Lower Case"]
        TAB_OPTION["Tab vs Space Separation"]
        RIP_SIMPLIFY["RIP-Relative Simplification"]
    end
    
    subgraph "Formatting Process"
        MNEMONIC_FORMAT["Format Mnemonic"]
        OPERAND_FORMAT["Format Operands"]
        ADJUST_TEXT["adjustInstructionText()"]
        FINAL_OUTPUT["Final Assembly String"]
    end
    
    subgraph "Operand String Processing"
        SPLIT_OPERANDS["to_operands()"]
        SIB_HANDLING["SIB Address Handling"]
        REGISTER_NAMES["registerName()"]
        CAPITALIZE["checkCapitalize()"]
    end
    
    SYNTAX_CHOICE --> MNEMONIC_FORMAT
    CASE_CHOICE --> CAPITALIZE
    TAB_OPTION --> MNEMONIC_FORMAT
    RIP_SIMPLIFY --> ADJUST_TEXT
    
    MNEMONIC_FORMAT --> OPERAND_FORMAT
    OPERAND_FORMAT --> ADJUST_TEXT
    ADJUST_TEXT --> FINAL_OUTPUT
    
    OPERAND_FORMAT --> SPLIT_OPERANDS
    SPLIT_OPERANDS --> SIB_HANDLING
    OPERAND_FORMAT --> REGISTER_NAMES
    REGISTER_NAMES --> CAPITALIZE
    CAPITALIZE --> FINAL_OUTPUT
```

**Sources:** [src/capstone-edb/Instruction.cpp:417-439](), [src/capstone-edb/Instruction.cpp:460-501](), [src/capstone-edb/Instruction.cpp:517-565]()

---

# Page: User Interface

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

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Configuration.h](include/Configuration.h)
- [include/Theme.h](include/Theme.h)
- [include/edb.h](include/edb.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [src/Configuration.cpp](src/Configuration.cpp)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/DialogOptions.cpp](src/DialogOptions.cpp)
- [src/DialogOptions.ui](src/DialogOptions.ui)
- [src/Theme.cpp](src/Theme.cpp)
- [src/edb.cpp](src/edb.cpp)
- [src/res/translations/edb_zh_CN.ts](src/res/translations/edb_zh_CN.ts)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This document covers the primary debugger window, its layout, core UI components, and how they integrate to provide the main debugging interface. The main window serves as the central hub for all debugging activities, containing the disassembly view, data/stack views, menus, and controls.

For information about specific UI dialogs and tools, see [Dialogs and Tools](#6.3). For details about register display components, see [Register Views](#6.2).

## Overview

The main window is implemented by the `Debugger` class, which inherits from both `QMainWindow` and `IDebugEventHandler`. It provides the primary interface for debugging operations, integrating multiple specialized view components into a cohesive debugging environment.

## Main Window Architecture

```mermaid
graph TB
    subgraph "Debugger Class Hierarchy"
        QMainWindow["QMainWindow"]
        IDebugEventHandler["IDebugEventHandler"] 
        Debugger["Debugger"]
        
        QMainWindow --> Debugger
        IDebugEventHandler --> Debugger
    end
    
    subgraph "Core UI Components"
        cpuView["cpuView_<br/>QDisassemblyView"]
        tabWidget["tabWidget_<br/>TabWidget"]
        dataDock["dataDock_<br/>QDockWidget"]
        stackDock["stackDock_<br/>QDockWidget"]
        listView["listView_<br/>QListView"]
        logger["logger_<br/>QPlainTextEdit"]
    end
    
    subgraph "Supporting Elements"
        menubar["MenuBar"]
        toolbar["ToolBar"] 
        statusbar["StatusBar"]
        splitter["splitter_<br/>QSplitter"]
    end
    
    Debugger --> cpuView
    Debugger --> tabWidget
    Debugger --> dataDock
    Debugger --> stackDock
    Debugger --> listView
    Debugger --> logger
    Debugger --> menubar
    Debugger --> toolbar
    Debugger --> statusbar
    Debugger --> splitter
```

Sources: [src/Debugger.h:302-310](), [src/Debugger.cpp:366-375]()

## UI Layout Structure

The main window uses a sophisticated layout with dockable components and splitters to provide a flexible debugging environment:

```mermaid
graph TB
    subgraph "Main Window Layout"
        menubar["MenuBar<br/>File, View, Debug, Plugins, Options, Help"]
        toolbar["ToolBar<br/>Run, Step, Pause Controls"]
        
        subgraph "Central Area"
            mainWindow["mainWindow_<br/>QMainWindow"]
            
            subgraph "CPU Section"
                cpuView["QDisassemblyView<br/>Assembly code display"]
                listView["QListView<br/>Instruction details"]
            end
            
            subgraph "Data Section"  
                dataDock["Data Dock<br/>QDockWidget"]
                tabWidget["TabWidget<br/>Multiple data views"]
                hexViews["QHexView instances<br/>Memory content"]
            end
            
            subgraph "Stack Section"
                stackDock["Stack Dock<br/>QDockWidget"] 
                stackView["QHexView<br/>Stack content"]
            end
        end
        
        statusbar["StatusBar<br/>Debug status and messages"]
        logger["Debug Logger<br/>QPlainTextEdit"]
    end
    
    menubar --> mainWindow
    toolbar --> mainWindow
    mainWindow --> cpuView
    mainWindow --> listView
    mainWindow --> dataDock
    mainWindow --> stackDock
    dataDock --> tabWidget
    tabWidget --> hexViews
    stackDock --> stackView
    mainWindow --> statusbar
    mainWindow --> logger
```

Sources: [src/Debugger.cpp:951-1055](), [src/Debugger.ui:17-18]()

## Key Components

### Debugger Class

The `Debugger` class serves as the main window controller and coordinates all UI components:

**Core Responsibilities:**
- Debug session management and state tracking
- UI component initialization and layout
- Event handling for debugging operations
- Integration with plugins and external tools

**Key Methods:**
- `setupUi()` - Initializes the complete UI layout
- `updateUi()` - Refreshes UI state based on debugging context
- `handleEvent()` - Processes debug events as an `IDebugEventHandler`

Sources: [src/Debugger.h:63-69](), [src/Debugger.cpp:366-504]()

### QDisassemblyView

The central disassembly view (`cpuView_`) provides the primary code visualization:

**Features:**
- Assembly instruction display with syntax highlighting
- Breakpoint visualization and management
- Address navigation and selection
- Register badge display showing register contents
- Jump arrow visualization for control flow
- Comment support for code annotation

**Key Components:**
- Instruction parsing and formatting via `CapstoneEDB`
- Syntax highlighting through `SyntaxHighlighter`
- Theme integration for visual customization
- Navigation history management

Sources: [src/widgets/QDisassemblyView.h:45-63](), [src/widgets/QDisassemblyView.cpp:152-177]()

### Data and Stack Views

The tabbed data views and stack view use `QHexView` components to display memory content:

**Data View Features:**
- Multiple tabs for different memory regions
- Hexadecimal and ASCII display modes
- Address-based navigation
- Comment integration
- Configurable display formats

**Stack View Features:**
- Dedicated stack memory visualization
- Stack pointer tracking
- Push/pop operation support
- Lock functionality to maintain view stability

Sources: [src/Debugger.cpp:779-854](), [src/Debugger.cpp:1056-1100]()

## Menu and Action Integration

The main window provides comprehensive menu-driven access to debugging functions:

### Menu Structure

| Menu | Primary Functions |
|------|------------------|
| **File** | Open, Attach, Recent Files |
| **View** | Memory Regions, Threads, Breakpoints |
| **Debug** | Run, Step, Pause, Restart, Detach |
| **Plugins** | Plugin management and access |
| **Options** | Configuration and preferences |
| **Help** | Documentation and about information |

### Action Management

The `Debugger` class creates and manages numerous `QAction` objects for keyboard shortcuts and menu integration:

```mermaid
graph LR
    subgraph "Action Categories"
        cpuActions["CPU Actions<br/>gotoAddressAction_<br/>toggleBreakpointAction_<br/>runToThisLineAction_"]
        
        registerActions["Register Actions<br/>registerFollowInDumpAction_<br/>registerFollowInStackAction_"]
        
        dataActions["Data Actions<br/>dumpFollowInCPUAction_<br/>dumpSaveToFileAction_"]
        
        stackActions["Stack Actions<br/>stackGotoRSPAction_<br/>stackPushAction_<br/>stackPopAction_"]
    end
    
    createAction["createAction<br/>template method"]
    
    createAction --> cpuActions
    createAction --> registerActions  
    createAction --> dataActions
    createAction --> stackActions
```

Sources: [src/Debugger.cpp:384-473](), [src/Debugger.h:344-372]()

## State Management

The main window tracks and displays debugging state through multiple mechanisms:

### GUI State Tracking

The `GuiState` enum manages overall UI state:

```mermaid
stateDiagram-v2
    [*] --> Terminated
    Terminated --> Paused : Process attached/launched
    Paused --> Running : Continue execution
    Running --> Paused : Breakpoint hit
    Running --> Terminated : Process exit
    Paused --> Terminated : Detach/Kill
    
    state Terminated {
        [*] --> NoProcess : No active process
        NoProcess --> RestartAvailable : Recent file available
    }
    
    state Paused {
        [*] --> CanStep : Debug controls enabled
        CanStep --> CanRun : All debug operations available
    }
    
    state Running {
        [*] --> CanPause : Only pause/detach available
    }
```

The `updateMenuState()` method synchronizes menu and toolbar states with the current debugging context.

Sources: [src/Debugger.h:93-97](), [src/Debugger.cpp:537-594]()

## Integration Points

### Plugin Integration

The main window serves as the primary integration point for plugins:

- Menu contribution through `finishPluginSetup()`
- Context menu integration for different view types
- Options page registration in the preferences dialog
- Keyboard shortcut management for plugin actions

### Configuration Integration

The main window responds to configuration changes through:

- Font updates for all text-based views
- Theme changes affecting colors and styling
- Display format changes for addresses and data
- Debugging behavior configuration

### Debug Event Processing

As an `IDebugEventHandler`, the main window processes debug events to:

- Update UI state and displays
- Handle breakpoint conditions
- Manage stepping and execution flow
- Coordinate with other debugging components

Sources: [src/Debugger.cpp:861-900](), [src/Debugger.cpp:228-352]()

---

# Page: Register Views

# Register Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/FloatX.h](include/FloatX.h)
- [include/QtHelper.h](include/QtHelper.h)
- [include/Register.h](include/Register.h)
- [include/RegisterViewModelBase.h](include/RegisterViewModelBase.h)
- [include/Status.h](include/Status.h)
- [include/Types.h](include/Types.h)
- [include/Util.h](include/Util.h)
- [include/Value.h](include/Value.h)
- [include/util/Float.h](include/util/Float.h)
- [plugins/ODbgRegisterView/Plugin.cpp](plugins/ODbgRegisterView/Plugin.cpp)
- [plugins/ODbgRegisterView/Plugin.h](plugins/ODbgRegisterView/Plugin.h)
- [plugins/ODbgRegisterView/RegisterView.cpp](plugins/ODbgRegisterView/RegisterView.cpp)
- [plugins/ODbgRegisterView/RegisterView.h](plugins/ODbgRegisterView/RegisterView.h)
- [src/FloatX.cpp](src/FloatX.cpp)
- [src/Register.cpp](src/Register.cpp)
- [src/RegisterViewModelBase.cpp](src/RegisterViewModelBase.cpp)
- [src/arch/x86-generic/RegisterViewModel.cpp](src/arch/x86-generic/RegisterViewModel.cpp)
- [src/arch/x86-generic/RegisterViewModel.h](src/arch/x86-generic/RegisterViewModel.h)

</details>



The Register Views system provides comprehensive CPU register display and editing capabilities within the edb debugger. This system presents registers in a hierarchical, organized format with support for multiple display modes, real-time editing, and architecture-specific register sets. The register views are implemented as a plugin-based system that integrates with edb's core debugging functionality.

For information about the main debugger window and disassembly view, see [Main Window](#6.1). For details about dialog-based tools and utilities, see [Dialogs and Tools](#6.3).

## System Architecture Overview

The Register Views system follows a model-view architecture with plugin-based integration into the main debugger interface.

```mermaid
graph TB
    subgraph "Plugin Layer"
        Plugin["ODbgRegisterView::Plugin"]
        PluginMenu["Plugin Menu System"]
    end
    
    subgraph "UI Layer"
        ODBRegView["ODBRegView (QScrollArea)"]
        RegisterGroup["RegisterGroup containers"]
        FieldWidget["FieldWidget components"]
        Dialogs["Edit Dialogs<br/>(GPR, SIMD, FPU)"]
    end
    
    subgraph "Model Layer"
        ModelBase["RegisterViewModelBase::Model"]
        Category["Category containers"]
        RegisterItem["RegisterItem<T> instances"]
    end
    
    subgraph "Architecture Layer"
        RegisterViewModel["RegisterViewModel (x86)"]
        ArchProcessor["ArchProcessor integration"]
    end
    
    subgraph "Core Data"
        Register["Register class"]
        ValueTypes["edb::value16/32/64/80/128/256"]
        State["Debugger State"]
    end
    
    Plugin --> ODBRegView
    Plugin --> PluginMenu
    ODBRegView --> RegisterGroup
    ODBRegView --> Dialogs
    RegisterGroup --> FieldWidget
    ODBRegView --> ModelBase
    ModelBase --> Category
    Category --> RegisterItem
    RegisterViewModel --> ModelBase
    RegisterViewModel --> ArchProcessor
    RegisterItem --> Register
    RegisterItem --> ValueTypes
    Register --> State
```

**Sources:** [plugins/ODbgRegisterView/Plugin.h:28-58](), [plugins/ODbgRegisterView/RegisterView.h:40-117](), [include/RegisterViewModelBase.h:24-169](), [src/arch/x86-generic/RegisterViewModel.h:25-115]()

## Core Components

The register view system consists of several key components that work together to provide register display and editing functionality.

```mermaid
graph TB
    subgraph "ODBRegView"
        RegView["ODBRegView"]
        ViewMenu["showMenu()"]
        ViewUpdate["modelReset()"]
        ViewFields["fields() / valueFields()"]
    end
    
    subgraph "Register Groups"
        GPRGroup["GPR RegisterGroup"]
        FPUGroup["FPU RegisterGroup"]
        SIMDGroup["SIMD RegisterGroup"]
        FlagsGroup["Flags RegisterGroup"]
    end
    
    subgraph "Model Hierarchy"
        CategoriesHolder["CategoriesHolder"]
        CategoryType["Category<br/>SIMDCategory<br/>FPUCategory"]
        AbstractRegItem["AbstractRegisterItem"]
        RegisterItemT["RegisterItem<T><br/>SimpleRegister<T><br/>FlagsRegister<T>"]
    end
    
    subgraph "Value Management"
        ValueField["ValueField"]
        SimdManager["SimdValueManager"]
        BitField["BitFieldItem<T>"]
    end
    
    RegView --> GPRGroup
    RegView --> FPUGroup
    RegView --> SIMDGroup
    RegView --> FlagsGroup
    
    RegView --> CategoriesHolder
    CategoriesHolder --> CategoryType
    CategoryType --> AbstractRegItem
    AbstractRegItem --> RegisterItemT
    
    GPRGroup --> ValueField
    SIMDGroup --> SimdManager
    FlagsGroup --> BitField
    
    ViewMenu --> "Context Menus"
    ViewUpdate --> "Data Refresh"
    ViewFields --> "Field Navigation"
```

**Sources:** [plugins/ODbgRegisterView/RegisterView.cpp:55-114](), [include/RegisterViewModelBase.h:176-549](), [plugins/ODbgRegisterView/RegisterView.cpp:379-470]()

## Register Organization and Categories

Registers are organized into logical categories that reflect the CPU architecture. Each category contains specific register types with appropriate display formats.

### Register Group Types

The system defines architecture-specific register groups through the `RegisterGroupType` enumeration:

```mermaid
graph LR
    subgraph "x86/x86-64 Groups"
        GPR["GPR<br/>(General Purpose)"]
        RIP["rIP<br/>(Instruction Pointer)"]
        EFL["EFL/ExpandedEFL<br/>(Flags)"]
        SEG["Segment<br/>(ES, CS, SS, DS, FS, GS)"]
        FPU["FPUData/FPUWords/FPULastOp<br/>(x87 FPU)"]
        DBG["Debug<br/>(DR0-DR7)"]
        MMX["MMX<br/>(MM0-MM7)"]
        SSE["SSEData<br/>(XMM0-XMM15)"]
        AVX["AVXData<br/>(YMM0-YMM15)"]
        MXCSR["MXCSR<br/>(SSE Control)"]
    end
    
    subgraph "ARM32 Groups"
        ARMGPR["GPR<br/>(R0-R15)"]
        CPSR["CPSR<br/>(Status Register)"]
        ECPSR["ExpandedCPSR<br/>(Bit Fields)"]
        FPSCR["FPSCR<br/>(FP Status)"]
    end
```

**Sources:** [plugins/ODbgRegisterView/RegisterView.cpp:66-114](), [plugins/ODbgRegisterView/RegisterView.h:44-68]()

### Register Creation and Management

Register groups are dynamically created based on the target architecture:

```mermaid
sequenceDiagram
    participant ODBRegView
    participant ModelBase as RegisterViewModelBase::Model
    participant Category
    participant RegisterItem as RegisterItem<T>
    
    ODBRegView->>+ModelBase: setModel()
    ModelBase->>+ODBRegView: modelReset() signal
    ODBRegView->>+ODBRegView: makeGroup(RegisterGroupType)
    
    alt GPR Group
        ODBRegView->>+Category: find_model_category("General Purpose")
        Category->>+RegisterItem: SimpleRegister<value32/64>
    else SIMD Group  
        ODBRegView->>+Category: createSIMDGroup()
        Category->>+RegisterItem: SIMDRegister<value128/256>
    else Flags Group
        ODBRegView->>+Category: create_eflags()/create_expanded_eflags()
        Category->>+RegisterItem: FlagsRegister<value32/64>
    end
    
    RegisterItem-->>-ODBRegView: Register widgets created
```

**Sources:** [plugins/ODbgRegisterView/RegisterView.cpp:372-377](), [plugins/ODbgRegisterView/RegisterView.cpp:379-470](), [plugins/ODbgRegisterView/RegisterView.cpp:131-161]()

## Display Formats and Data Types

The register view system supports multiple display formats for different register types, implemented through specialized classes and formatting systems.

### SIMD Register Display Formats

SIMD registers support multiple element sizes and display formats:

| Element Size | Display Formats | Implementation |
|--------------|----------------|----------------|
| Byte (8-bit) | Hex, Signed, Unsigned | `SIMDSizedElement<StoredType, edb::value8>` |
| Word (16-bit) | Hex, Signed, Unsigned | `SIMDSizedElement<StoredType, edb::value16>` |
| DWord (32-bit) | Hex, Signed, Unsigned, Float | `SIMDSizedElement<StoredType, edb::value32>` |
| QWord (64-bit) | Hex, Signed, Unsigned, Float | `SIMDSizedElement<StoredType, edb::value64>` |

```mermaid
graph TB
    subgraph "SIMD Register Structure"
        SIMDReg["SIMDRegister<edb::value128>"]
        SIMDContainer["SIMDSizedElementsContainer"]
        SIMDElement["SIMDSizedElement<StoredType, SizingType>"]
        FormatItem["SIMDFormatItem<StoredType, SizingType>"]
    end
    
    subgraph "Format Selection"
        ElementSize["ElementSize enum<br/>(BYTE, WORD, DWORD, QWORD)"]
        DisplayMode["NumberDisplayMode enum<br/>(Hex, Signed, Unsigned, Float)"]
    end
    
    SIMDReg --> SIMDContainer
    SIMDContainer --> SIMDElement
    SIMDElement --> FormatItem
    
    SIMDReg --> ElementSize
    SIMDElement --> DisplayMode
```

**Sources:** [include/RegisterViewModelBase.h:35-60](), [src/RegisterViewModelBase.cpp:990-1077](), [include/RegisterViewModelBase.h:381-404]()

### FPU Register Formatting

FPU registers use specialized formatting for extended precision floating-point values:

```mermaid
graph LR
    FPUReg["FPURegister<edb::value80>"]
    FloatClass["FloatValueClass<br/>(Normal, Infinity, NaN, etc.)"]
    FormatFunc["format_float<T>()"]
    SpecialHandling["Special Value Handling<br/>(±INF, ±QNAN, ±SNAN)"]
    
    FPUReg --> FloatClass
    FloatClass --> FormatFunc
    FormatFunc --> SpecialHandling
```

**Sources:** [src/FloatX.cpp:412-524](), [include/FloatX.h:15-24](), [include/RegisterViewModelBase.h:447-471]()

## Architecture-Specific Implementation

The system provides architecture-specific register models that inherit from the base model infrastructure.

### x86/x86-64 Register Model

The `RegisterViewModel` class implements x86-specific register handling:

```mermaid
classDiagram
    class RegisterViewModel {
        +CpuMode mode
        +setCpuMode(CpuMode)
        +updateGPR(size_t, value32/64)
        +updateIP(value32/64)
        +updateFlags(value32/64)
        +updateFPUReg(size_t, value80)
        +updateSSEReg(size_t, value128)
        +updateAVXReg(size_t, value256)
    }
    
    class RegisterViewModelBase_Model {
        +addCategory(QString)
        +addSIMDCategory(QString, formats)
        +addFPUCategory(QString)
        +setChosenSIMDSize(index, ElementSize)
        +setChosenSIMDFormat(index, NumberDisplayMode)
    }
    
    class Categories {
        +Category* gprs32
        +Category* gprs64
        +FPUCategory* fpuRegs32
        +SIMDCategory* sseRegs64
        +SIMDCategory* avxRegs64
    }
    
    RegisterViewModel --|> RegisterViewModelBase_Model
    RegisterViewModel --> Categories
```

**Sources:** [src/arch/x86-generic/RegisterViewModel.h:25-115](), [src/arch/x86-generic/RegisterViewModel.cpp:381-426](), [src/arch/x86-generic/RegisterViewModel.cpp:230-337]()

### Register Update Process

Register updates flow from the debugger core through the architecture-specific model:

```mermaid
sequenceDiagram
    participant Core as Debugger Core
    participant ArchProc as ArchProcessor
    participant RegModel as RegisterViewModel
    participant ModelBase as RegisterViewModelBase
    participant UI as ODBRegView
    
    Core->>+ArchProc: State updated
    ArchProc->>+RegModel: updateGPR(i, value, comment)
    RegModel->>+ModelBase: Register item update
    ModelBase->>+UI: dataChanged signal
    UI->>+UI: Field refresh
    
    Note over RegModel,ModelBase: saveValues() before execution
    Note over ModelBase,UI: Model emits dataChanged for UI update
```

**Sources:** [src/arch/x86-generic/RegisterViewModel.cpp:441-469](), [src/RegisterViewModelBase.cpp:550-554](), [plugins/ODbgRegisterView/RegisterView.cpp:535-545]()

## Register Editing and Value Management

The register view system provides comprehensive editing capabilities through specialized dialog classes and in-place editing.

### Edit Dialog System

Different register types use specialized editing dialogs:

```mermaid
graph TB
    subgraph "Dialog Classes"
        GPRDialog["DialogEditGPR<br/>(General Purpose Registers)"]
        SIMDDialog["DialogEditSimdRegister<br/>(SIMD Registers)"]
        FPUDialog["DialogEditFPU<br/>(x87 FPU Registers)"]
    end
    
    subgraph "Value Field Integration"
        ValueField["ValueField"]
        DefaultAction["defaultAction()"]
        ShowMenu["showMenu()"]
    end
    
    subgraph "Register Setting"
        SetRegister["setValue(QString/QByteArray/Register)"]
        DebuggerCore["set_debuggee_register<T>()"]
        StateUpdate["State modification"]
    end
    
    ValueField --> DefaultAction
    DefaultAction --> GPRDialog
    DefaultAction --> SIMDDialog
    DefaultAction --> FPUDialog
    
    ValueField --> ShowMenu
    GPRDialog --> SetRegister
    SIMDDialog --> SetRegister
    FPUDialog --> SetRegister
    
    SetRegister --> DebuggerCore
    DebuggerCore --> StateUpdate
```

**Sources:** [plugins/ODbgRegisterView/RegisterView.h:74-76](), [plugins/ODbgRegisterView/RegisterView.cpp:292-302](), [src/RegisterViewModelBase.cpp:75-120]()

### Value Type System

The register system uses a comprehensive value type hierarchy to represent different register sizes:

| Type | Size | Usage |
|------|------|-------|
| `edb::value8` | 8-bit | Byte values, SIMD elements |
| `edb::value16` | 16-bit | Segment registers, FPU control words |
| `edb::value32` | 32-bit | 32-bit GPRs, single-precision floats |
| `edb::value64` | 64-bit | 64-bit GPRs, MMX registers |
| `edb::value80` | 80-bit | x87 FPU extended precision |
| `edb::value128` | 128-bit | SSE/XMM registers |
| `edb::value256` | 256-bit | AVX/YMM registers |

**Sources:** [include/Value.h:108-451](), [include/Types.h:44](), [src/RegisterViewModelBase.cpp:736-762]()

---

# Page: Dialogs and Tools

# Dialogs and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Configuration.h](include/Configuration.h)
- [include/Theme.h](include/Theme.h)
- [plugins/BinarySearcher/DialogBinaryString.cpp](plugins/BinarySearcher/DialogBinaryString.cpp)
- [plugins/DumpState/DumpState.cpp](plugins/DumpState/DumpState.cpp)
- [plugins/FunctionFinder/DialogFunctions.cpp](plugins/FunctionFinder/DialogFunctions.cpp)
- [plugins/OpcodeSearcher/DialogOpcodes.cpp](plugins/OpcodeSearcher/DialogOpcodes.cpp)
- [plugins/ProcessProperties/DialogStrings.cpp](plugins/ProcessProperties/DialogStrings.cpp)
- [plugins/ROPTool/DialogROPTool.cpp](plugins/ROPTool/DialogROPTool.cpp)
- [plugins/References/DialogReferences.cpp](plugins/References/DialogReferences.cpp)
- [plugins/SymbolViewer/DialogSymbolViewer.cpp](plugins/SymbolViewer/DialogSymbolViewer.cpp)
- [src/CommentServer.cpp](src/CommentServer.cpp)
- [src/CommentServer.h](src/CommentServer.h)
- [src/Configuration.cpp](src/Configuration.cpp)
- [src/DialogAbout.h](src/DialogAbout.h)
- [src/DialogArguments.cpp](src/DialogArguments.cpp)
- [src/DialogArguments.h](src/DialogArguments.h)
- [src/DialogAttach.cpp](src/DialogAttach.cpp)
- [src/DialogAttach.h](src/DialogAttach.h)
- [src/DialogInputBinaryString.cpp](src/DialogInputBinaryString.cpp)
- [src/DialogInputBinaryString.h](src/DialogInputBinaryString.h)
- [src/DialogInputValue.h](src/DialogInputValue.h)
- [src/DialogMemoryRegions.cpp](src/DialogMemoryRegions.cpp)
- [src/DialogMemoryRegions.h](src/DialogMemoryRegions.h)
- [src/DialogOptions.cpp](src/DialogOptions.cpp)
- [src/DialogOptions.h](src/DialogOptions.h)
- [src/DialogOptions.ui](src/DialogOptions.ui)
- [src/DialogPlugins.h](src/DialogPlugins.h)
- [src/DialogThreads.cpp](src/DialogThreads.cpp)
- [src/DialogThreads.h](src/DialogThreads.h)
- [src/DialogThreads.ui](src/DialogThreads.ui)
- [src/Theme.cpp](src/Theme.cpp)
- [src/res/translations/edb_zh_CN.ts](src/res/translations/edb_zh_CN.ts)

</details>



This page covers the various dialogs, utility tools, and configuration systems that comprise edb's user interface beyond the main window and register views. For information about the primary debugger interface, see [Main Window](#6.1). For register-specific UI components, see [Register Views](#6.2).

The dialogs and tools in edb can be categorized into core system dialogs that provide essential debugging functionality, plugin-provided specialized tools, and supporting systems for configuration and theming.

## Core System Dialogs

The core edb application provides several essential dialogs for fundamental debugging operations. These dialogs are implemented as standalone classes that integrate with the main debugger interface.

### Process Management Dialogs

The `DialogAttach` class provides functionality for attaching to running processes. It maintains a real-time view of system processes with filtering capabilities:

```mermaid
graph TB
    subgraph "DialogAttach System"
        DA["DialogAttach"]
        PM["ProcessModel"]
        PNF["processNameFilter_<br/>(QSortFilterProxyModel)"]
        PPF["processPidFilter_<br/>(QSortFilterProxyModel)"]
        UT["updateTimer_<br/>(QTimer)"]
    end
    
    subgraph "Core Integration"
        DC["edb::v1::debugger_core"]
        IP["IProcess"]
    end
    
    DA --> PM
    DA --> PNF
    DA --> PPF
    DA --> UT
    PM --> PNF
    PNF --> PPF
    
    DA --> DC
    DC --> IP
    
    UT --> DA
```

The `DialogThreads` class manages thread visualization and selection using a similar model-view pattern with `ThreadsModel` and filtering capabilities.

Sources: [src/DialogAttach.cpp:1-166](), [src/DialogAttach.h:1-66](), [src/DialogThreads.cpp:1-98](), [src/DialogThreads.h:1-50]()

### Memory and Resource Dialogs

The `DialogMemoryRegions` provides an interface for viewing and modifying memory region permissions:

```mermaid
graph LR
    subgraph "Memory Region Management"
        DMR["DialogMemoryRegions"]
        SFP["filterModel_<br/>(QSortFilterProxyModel)"]
        MR["edb::v1::memory_regions()"]
        IR["IRegion"]
    end
    
    subgraph "Operations"
        SP["setPermissions()"]
        SR["selectedRegion()"]
        CM["Context Menu Actions"]
    end
    
    DMR --> SFP
    SFP --> MR
    MR --> IR
    
    DMR --> SP
    DMR --> SR
    DMR --> CM
    
    SP --> IR
    SR --> IR
```

The `DialogArguments` class provides a simple interface for managing program execution arguments through a list widget.

Sources: [src/DialogMemoryRegions.cpp:1-180](), [src/DialogMemoryRegions.h:1-67](), [src/DialogArguments.cpp:1-57](), [src/DialogArguments.h:1-41]()

### Input and Value Dialogs

Several dialogs handle user input for various data types:

- `DialogInputValue` - Handles register value input with hex, signed, and unsigned representations
- `DialogInputBinaryString` - Provides binary string input capabilities through the `BinaryString` widget

Sources: [src/DialogInputValue.h:1-53](), [src/DialogInputBinaryString.cpp:1-38](), [src/DialogInputBinaryString.h:1-43]()

## Configuration System

The configuration system centers around the `Configuration` class, which manages persistent settings across application sessions. The system integrates with Qt's `QSettings` framework and provides change notifications.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Management"
        CONF["Configuration"]
        QS["QSettings"]
        DO["DialogOptions"]
        TB["QToolBox"]
    end
    
    subgraph "Configuration Categories"
        GEN["General Settings<br/>(CloseBehavior)"]
        APP["Appearance Settings<br/>(Fonts, Colors, Layout)"]
        DBG["Debugging Settings<br/>(Breakpoints, TTY)"]
        DIS["Disassembly Settings<br/>(Syntax, Display)"]
        DIR["Directory Settings<br/>(Paths)"]
        EXC["Exception Settings<br/>(Ignored Signals)"]
    end
    
    subgraph "Plugin Integration"
        POP["Plugin Options Pages"]
        AOPT["addOptionsPage()"]
    end
    
    CONF --> QS
    DO --> CONF
    DO --> TB
    TB --> POP
    DO --> AOPT
    
    CONF --> GEN
    CONF --> APP
    CONF --> DBG
    CONF --> DIS
    CONF --> DIR
    CONF --> EXC
```

The `DialogOptions` class provides a tabbed interface for configuration management, with support for plugin-provided options pages through the `addOptionsPage()` method.

Sources: [src/Configuration.cpp:1-298](), [include/Configuration.h:1-125](), [src/DialogOptions.cpp:1-391](), [src/DialogOptions.ui:1-980]()

### Theme System

The theming system allows customization of edb's appearance through the `Theme` class:

```mermaid
graph TB
    subgraph "Theme System"
        TH["Theme"]
        RT["readTheme()"]
        RST["readSystemTheme()"]
        TD["themeDirectory()"]
    end
    
    subgraph "Theme Sources"
        SYS["System Theme"]
        BIN["Built-in Themes<br/>(Dark, Light)"]
        USR["User Themes<br/>(INI Files)"]
    end
    
    subgraph "Theme Data"
        PAL["Palette Colors<br/>(Window, Text, etc.)"]
        TXT["Text Formats<br/>(Syntax Highlighting)"]
        MSC["Misc Formats<br/>(Badges)"]
    end
    
    TH --> RT
    RT --> RST
    RT --> TD
    
    RST --> SYS
    RT --> BIN
    TD --> USR
    
    TH --> PAL
    TH --> TXT
    TH --> MSC
```

Sources: [src/Theme.cpp:1-238](), [include/Theme.h:1-119]()

## Plugin-Provided Dialogs and Tools

Many specialized dialogs and tools are provided by plugins, following a consistent architectural pattern. These dialogs typically implement search/analysis functionality with progress tracking and results display.

### Search and Analysis Dialogs

Plugin dialogs follow a common pattern with progress bars, filter models, and results dialogs:

```mermaid
graph TB
    subgraph "Common Plugin Dialog Pattern"
        PD["Plugin Dialog<br/>(DialogOpcodes, DialogReferences, etc.)"]
        BF["buttonFind_<br/>(QPushButton)"]
        FM["filterModel_<br/>(QSortFilterProxyModel)"]
        TV["QTableView"]
        PB["Progress Bar"]
    end
    
    subgraph "Results System"
        DR["DialogResults"]
        AR["addResult()"]
        RC["resultCount()"]
    end
    
    subgraph "Memory Integration"
        MR["edb::v1::memory_regions()"]
        IP["IProcess"]
        DBG["edb::v1::debugger_core"]
    end
    
    PD --> BF
    PD --> FM
    PD --> TV
    PD --> PB
    PD --> DR
    
    DR --> AR
    DR --> RC
    
    PD --> MR
    PD --> IP
    PD --> DBG
```

Examples include:
- `DialogOpcodes` - ROP gadget and opcode searching
- `DialogReferences` - Cross-reference analysis
- `DialogROPTool` - ROP chain discovery
- `DialogBinaryString` - Binary pattern searching
- `DialogStrings` - String extraction and analysis

Sources: [plugins/OpcodeSearcher/DialogOpcodes.cpp:1-894](), [plugins/References/DialogReferences.cpp:1-189](), [plugins/ROPTool/DialogROPTool.cpp:1-487]()

### Utility Tools

#### DumpState Tool

The `DumpState` plugin provides console output functionality for debugging state information:

```mermaid
graph LR
    subgraph "DumpState Tool"
        DS["DumpState"]
        SM["showMenu()"]
        DR["dumpRegisters()"]
        DC["dumpCode()"]
        DK["dumpStack()"]
        DD["dumpData()"]
    end
    
    subgraph "Formatting"
        FR["format_register()"]
        FS["format_segment()"]
        FA["format_address()"]
        COL["Colorization Support"]
    end
    
    DS --> SM
    SM --> DR
    SM --> DC
    SM --> DK
    SM --> DD
    
    DR --> FR
    DR --> FS
    DD --> FA
    FR --> COL
```

Sources: [plugins/DumpState/DumpState.cpp:1-355]()

#### Comment System

The `CommentServer` provides automatic and manual code annotation capabilities:

```mermaid
graph TB
    subgraph "Comment System"
        CS["CommentServer"]
        CC["customComments_<br/>(QHash)"]
        RFC["resolveFunctionCall()"]
        RS["resolveString()"]
    end
    
    subgraph "Comment Types"
        CUST["Custom Comments"]
        FUNC["Function Return Comments"]
        STR["String Comments<br/>(ASCII, UTF16)"]
    end
    
    CS --> CC
    CS --> RFC
    CS --> RS
    
    CC --> CUST
    RFC --> FUNC
    RS --> STR
```

Sources: [src/CommentServer.cpp:1-144](), [src/CommentServer.h:1-45]()

## Dialog Integration Patterns

All dialogs in edb follow consistent integration patterns with the main application. Core dialogs are typically instantiated by the main debugger window, while plugin dialogs are created and managed by their respective plugins.

### Common Dialog Features

Most dialogs implement these common features:
- Progress tracking for long-running operations
- Filter models for large data sets
- Context menus for additional actions
- Integration with the memory regions system
- Results display and navigation

The plugin system allows for seamless integration of specialized tools while maintaining consistent user experience patterns across all dialogs and tools.

Sources: [src/DialogOptions.cpp:82-93](), [plugins/OpcodeSearcher/DialogOpcodes.cpp:715-734](), [plugins/References/DialogReferences.cpp:41-58]()

---

# Page: Plugin Reference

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

# Page: DebuggerCore Plugin

# DebuggerCore Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/IDebugger.h](include/IDebugger.h)
- [include/IProcess.h](include/IProcess.h)
- [plugins/DebuggerCore/DebuggerCoreBase.cpp](plugins/DebuggerCore/DebuggerCoreBase.cpp)
- [plugins/DebuggerCore/DebuggerCoreBase.h](plugins/DebuggerCore/DebuggerCoreBase.h)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/freebsd/DebuggerCore.h](plugins/DebuggerCore/unix/freebsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp](plugins/DebuggerCore/unix/linux/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/linux/DebuggerCore.h](plugins/DebuggerCore/unix/linux/DebuggerCore.h)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp](plugins/DebuggerCore/unix/linux/PlatformProcess.cpp)
- [plugins/DebuggerCore/unix/linux/PlatformProcess.h](plugins/DebuggerCore/unix/linux/PlatformProcess.h)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp](plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/openbsd/DebuggerCore.h](plugins/DebuggerCore/unix/openbsd/DebuggerCore.h)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp](plugins/DebuggerCore/unix/osx/DebuggerCore.cpp)
- [plugins/DebuggerCore/unix/osx/DebuggerCore.h](plugins/DebuggerCore/unix/osx/DebuggerCore.h)
- [plugins/DebuggerCore/win32/DebuggerCore.cpp](plugins/DebuggerCore/win32/DebuggerCore.cpp)
- [plugins/DebuggerCore/win32/DebuggerCore.h](plugins/DebuggerCore/win32/DebuggerCore.h)

</details>



The DebuggerCore plugin provides the essential debugging backend functionality for edb. It implements platform-specific debugging capabilities including process control, memory management, breakpoint handling, and thread management. This plugin serves as the bridge between edb's platform-independent debugging interface and the underlying operating system's debugging APIs.

For information about the main application architecture, see [Main Application](#3.1). For details about other plugins, see [Plugin Reference](#7).

## Purpose and Scope

The DebuggerCore plugin is the fundamental debugging engine that enables edb to attach to processes, control execution, manage breakpoints, and interact with debugged programs. It provides a unified interface (`IDebugger`) with platform-specific implementations for Linux, Windows, FreeBSD, OpenBSD, and macOS.

**Core Responsibilities:**
- Process lifecycle management (attach, detach, launch, kill)
- Memory operations (read, write, patch)
- Breakpoint creation and management
- Thread control and state management
- CPU architecture detection and mode switching
- Debug event handling and processing

Sources: [include/IDebugger.h:40-114](), [plugins/DebuggerCore/DebuggerCoreBase.h:26-58]()

## Architecture Overview

```mermaid
graph TB
    subgraph "edb Core API"
        CoreAPI["edb::v1 API"]
    end
    
    subgraph "DebuggerCore Plugin Interface"
        IDebugger["IDebugger Interface"]
        DebuggerCoreBase["DebuggerCoreBase<br/>Common Functionality"]
    end
    
    subgraph "Platform Implementations"
        LinuxCore["DebuggerCore (Linux)<br/>ptrace + /proc"]
        WindowsCore["DebuggerCore (Windows)<br/>Win32 Debug API"]
        FreeBSDCore["DebuggerCore (FreeBSD)<br/>ptrace + kvm"]
        OpenBSDCore["DebuggerCore (OpenBSD)<br/>ptrace + kvm"]
        OSXCore["DebuggerCore (macOS)<br/>ptrace + mach"]
    end
    
    subgraph "Platform Components"
        PlatformProcess["PlatformProcess"]
        PlatformThread["PlatformThread"]
        PlatformState["PlatformState"]
        PlatformEvent["PlatformEvent"]
    end
    
    subgraph "System APIs"
        PtraceAPI["ptrace()"]
        Win32API["Win32 Debug API"]
        ProcFS["/proc filesystem"]
        KVMAPI["kvm API"]
        MachAPI["Mach API"]
    end
    
    CoreAPI --> IDebugger
    IDebugger --> DebuggerCoreBase
    DebuggerCoreBase --> LinuxCore
    DebuggerCoreBase --> WindowsCore
    DebuggerCoreBase --> FreeBSDCore
    DebuggerCoreBase --> OpenBSDCore
    DebuggerCoreBase --> OSXCore
    
    LinuxCore --> PlatformProcess
    LinuxCore --> PlatformThread
    LinuxCore --> PlatformState
    LinuxCore --> PlatformEvent
    
    LinuxCore --> PtraceAPI
    LinuxCore --> ProcFS
    WindowsCore --> Win32API
    FreeBSDCore --> PtraceAPI
    FreeBSDCore --> KVMAPI
    OpenBSDCore --> PtraceAPI
    OpenBSDCore --> KVMAPI
    OSXCore --> PtraceAPI
    OSXCore --> MachAPI
```

Sources: [plugins/DebuggerCore/DebuggerCoreBase.h:28](), [plugins/DebuggerCore/unix/linux/DebuggerCore.h:36](), [plugins/DebuggerCore/win32/DebuggerCore.h:32]()

## Platform-Specific Implementations

### Linux Implementation

The Linux `DebuggerCore` uses `ptrace()` for process control and the `/proc` filesystem for memory access and process information.

```mermaid
graph LR
    subgraph "Linux DebuggerCore"
        LinuxDebugger["DebuggerCore"]
        LinuxProcess["PlatformProcess"]
        LinuxThread["PlatformThread"]
    end
    
    subgraph "System Resources"
        PtraceSys["ptrace() syscalls"]
        ProcMem["/proc/PID/mem"]
        ProcMaps["/proc/PID/maps"]
        ProcStat["/proc/PID/stat"]
        ProcTask["/proc/PID/task/"]
    end
    
    subgraph "Key Operations"
        Attach["PTRACE_ATTACH"]
        Continue["PTRACE_CONT"]
        Step["PTRACE_SINGLESTEP"]
        PeekPoke["PTRACE_PEEK/POKE"]
    end
    
    LinuxDebugger --> PtraceSys
    LinuxProcess --> ProcMem
    LinuxProcess --> ProcMaps
    LinuxProcess --> ProcStat
    LinuxDebugger --> ProcTask
    
    PtraceSys --> Attach
    PtraceSys --> Continue
    PtraceSys --> Step
    PtraceSys --> PeekPoke
```

**Key Features:**
- Memory optimization using `/proc/PID/mem` for faster I/O
- Automatic detection of broken `/proc/mem` implementations
- Thread enumeration via `/proc/PID/task/`
- Hardware debug register support
- CPU mode detection for x86/x64 and ARM architectures

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:179-204](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:276-291]()

### Windows Implementation

The Windows `DebuggerCore` uses the Win32 Debug API for comprehensive debugging support.

```mermaid
graph LR
    subgraph "Windows DebuggerCore"
        WinDebugger["DebuggerCore"]
        WinProcess["PlatformProcess"]
        WinThread["PlatformThread"]
    end
    
    subgraph "Win32 APIs"
        DebugAPI["Debug API"]
        ProcessAPI["Process API"]
        ThreadAPI["Thread API"]
        ToolHelp["Tool Help API"]
    end
    
    subgraph "Debug Events"
        CreateProcess["CREATE_PROCESS_DEBUG_EVENT"]
        CreateThread["CREATE_THREAD_DEBUG_EVENT"]
        Exception["EXCEPTION_DEBUG_EVENT"]
        ExitProcess["EXIT_PROCESS_DEBUG_EVENT"]
    end
    
    WinDebugger --> DebugAPI
    WinProcess --> ProcessAPI
    WinThread --> ThreadAPI
    WinDebugger --> ToolHelp
    
    DebugAPI --> CreateProcess
    DebugAPI --> CreateThread
    DebugAPI --> Exception
    DebugAPI --> ExitProcess
```

**Key Features:**
- Event-driven debugging model
- Automatic thread creation/destruction tracking
- Debug privilege elevation for system processes
- Module load/unload notifications
- Structured exception handling

Sources: [plugins/DebuggerCore/win32/DebuggerCore.cpp:159-227](), [plugins/DebuggerCore/win32/DebuggerCore.cpp:72-93]()

### BSD and macOS Implementations

The BSD variants and macOS use `ptrace()` with platform-specific extensions:

| Platform | Key Features | Special APIs |
|----------|-------------|-------------|
| FreeBSD | `kvm` library for process introspection | `kvm_getprocs()`, `kvm_read()` |
| OpenBSD | VM map enumeration, signal info | `uvm_map_addr`, `kinfo_proc` |
| macOS | Mach kernel interface | `task_for_pid()`, `vm_read_overwrite()` |

Sources: [plugins/DebuggerCore/unix/freebsd/DebuggerCore.cpp:69-77](), [plugins/DebuggerCore/unix/openbsd/DebuggerCore.cpp:164-172](), [plugins/DebuggerCore/unix/osx/DebuggerCore.cpp:62-64]()

## Core Functionality

### Process Management

The `DebuggerCore` provides comprehensive process lifecycle management:

```mermaid
stateDiagram-v2
    [*] --> NotAttached
    NotAttached --> Attaching : attach(pid)
    NotAttached --> Launching : open(path, args)
    
    Attaching --> Attached : success
    Attaching --> NotAttached : failure
    
    Launching --> Attached : success
    Launching --> NotAttached : failure
    
    Attached --> Running : resume()
    Attached --> Stepping : step()
    
    Running --> Paused : debug_event
    Stepping --> Paused : debug_event
    
    Paused --> Running : resume()
    Paused --> Stepping : step()
    Paused --> NotAttached : detach()/kill()
    
    Running --> NotAttached : process_exit
    Stepping --> NotAttached : process_exit
```

**Process Operations:**
- `attach(edb::pid_t pid)` - Attach to existing process
- `open(path, cwd, args, input, output)` - Launch new process
- `detach()` - Cleanly detach from process
- `kill()` - Terminate debugged process
- `waitDebugEvent(msecs)` - Wait for debug events with timeout

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:710-754](), [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:874-997]()

### Memory Management

The plugin provides multi-level memory access with optimizations:

```mermaid
graph TB
    subgraph "Memory Operations"
        ReadBytes["readBytes()"]
        WriteBytes["writeBytes()"]
        PatchBytes["patchBytes()"]
        ReadPages["readPages()"]
    end
    
    subgraph "Implementation Layers"
        FastPath["Fast Path<br/>/proc/PID/mem"]
        SlowPath["Slow Path<br/>ptrace PEEK/POKE"]
        Breakpoints["Breakpoint<br/>Restoration"]
    end
    
    subgraph "Optimizations"
        SingleByte["Single Byte<br/>Optimization"]
        BulkRead["Bulk Read<br/>Operations"]
        MemoryFile["Memory File<br/>Caching"]
    end
    
    ReadBytes --> FastPath
    ReadBytes --> SlowPath
    WriteBytes --> FastPath
    WriteBytes --> SlowPath
    
    FastPath --> MemoryFile
    SlowPath --> SingleByte
    ReadBytes --> Breakpoints
    
    BulkRead --> FastPath
```

**Memory Features:**
- Automatic fallback between `/proc/mem` and `ptrace()`
- Breakpoint-aware memory reads (shows original bytes)
- Page-aligned bulk operations
- Memory patching with original byte backup

Sources: [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:302-378](), [plugins/DebuggerCore/unix/linux/PlatformProcess.cpp:390-415]()

### Breakpoint Management

The `DebuggerCoreBase` class provides platform-independent breakpoint management:

```mermaid
graph LR
    subgraph "Breakpoint Lifecycle"
        Create["addBreakpoint()"]
        Find["findBreakpoint()"]
        Trigger["findTriggeredBreakpoint()"]
        Remove["removeBreakpoint()"]
        Clear["clearBreakpoints()"]
    end
    
    subgraph "Breakpoint Storage"
        BreakpointList["BreakpointList<br/>QHash<address, IBreakpoint>"]
        BackupList["backupBreakpoints()"]
    end
    
    subgraph "Breakpoint Types"
        Software["Software Breakpoints"]
        Hardware["Hardware Breakpoints"]
        Conditional["Conditional Breakpoints"]
    end
    
    Create --> BreakpointList
    Find --> BreakpointList
    Remove --> BreakpointList
    Clear --> BreakpointList
    
    BackupList --> BreakpointList
    
    Software --> BreakpointList
    Hardware --> BreakpointList
    Conditional --> BreakpointList
```

**Breakpoint Features:**
- Reference-counted breakpoint management
- Automatic original byte restoration
- Hardware breakpoint support on x86/x64
- Triggered breakpoint detection with rewind logic

Sources: [plugins/DebuggerCore/DebuggerCoreBase.cpp:45-63](), [plugins/DebuggerCore/DebuggerCoreBase.cpp:89-101]()

### Thread and CPU Architecture Support

The plugin automatically detects and manages different CPU architectures and threading models:

| Architecture | Detection Method | Supported Modes |
|-------------|------------------|-----------------|
| x86/x64 | Code segment register (`CS`) | 32-bit, 64-bit |
| ARM32 | CPSR thumb bit | ARM, Thumb |
| ARM64 | Static detection | 64-bit ARM |

**Thread Management:**
- Automatic thread enumeration
- Per-thread state management
- Hardware debug register replication across threads
- Thread-specific event handling

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:809-864](), [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:441-487]()

## Integration Points

The DebuggerCore plugin integrates with the broader edb ecosystem through several key interfaces:

```mermaid
graph TB
    subgraph "edb Core"
        CoreAPI["edb::v1 API"]
        MemoryRegions["MemoryRegions"]
        Configuration["Configuration"]
    end
    
    subgraph "DebuggerCore Plugin"
        IDebuggerImpl["IDebugger Implementation"]
        ProcessImpl["IProcess Implementation"]
        ThreadImpl["IThread Implementation"]
    end
    
    subgraph "Other Plugins"
        RegisterView["Register View Plugins"]
        Analyzer["Analysis Plugins"]
        Utilities["Utility Plugins"]
    end
    
    CoreAPI <--> IDebuggerImpl
    MemoryRegions <--> ProcessImpl
    Configuration --> IDebuggerImpl
    
    RegisterView --> IDebuggerImpl
    Analyzer --> ProcessImpl
    Utilities --> ThreadImpl
```

**Key Integration Points:**
- `edb::v1::debugger_core` - Global access to debugger instance
- `edb::v1::config()` - Configuration system integration
- `edb::v1::memory_regions()` - Memory map integration
- Plugin metadata and Qt plugin system integration

Sources: [plugins/DebuggerCore/unix/linux/DebuggerCore.cpp:33](), [plugins/DebuggerCore/DebuggerCoreBase.cpp:127-145]()

---

# Page: Analysis Plugins

# Analysis Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/BasicBlock.h](include/BasicBlock.h)
- [include/Function.h](include/Function.h)
- [include/IAnalyzer.h](include/IAnalyzer.h)
- [include/IBinary.h](include/IBinary.h)
- [include/util/Container.h](include/util/Container.h)
- [include/util/Integer.h](include/util/Integer.h)
- [plugins/Analyzer/Analyzer.cpp](plugins/Analyzer/Analyzer.cpp)
- [plugins/Analyzer/Analyzer.h](plugins/Analyzer/Analyzer.h)
- [plugins/BinaryInfo/ELF32.cpp](plugins/BinaryInfo/ELF32.cpp)
- [plugins/BinaryInfo/ELF64.cpp](plugins/BinaryInfo/ELF64.cpp)
- [plugins/BinaryInfo/ELFXX.cpp](plugins/BinaryInfo/ELFXX.cpp)
- [plugins/BinaryInfo/ELFXX.h](plugins/BinaryInfo/ELFXX.h)
- [plugins/BinaryInfo/PE32.cpp](plugins/BinaryInfo/PE32.cpp)
- [plugins/BinaryInfo/PE32.h](plugins/BinaryInfo/PE32.h)
- [plugins/BinaryInfo/symbols.cpp](plugins/BinaryInfo/symbols.cpp)
- [plugins/BinarySearcher/DialogBinaryString.cpp](plugins/BinarySearcher/DialogBinaryString.cpp)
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
- [src/MemoryRegions.cpp](src/MemoryRegions.cpp)

</details>



This document covers the analysis plugins in edb that provide code analysis, pattern searching, and binary analysis capabilities. These plugins help users understand program structure, find specific code patterns, and analyze binary content. For information about the core debugger functionality, see [DebuggerCore Plugin](#7.1). For utility plugins like register viewers and state dumpers, see [Utility Plugins](#7.3).

## Overview

Analysis plugins in edb provide various forms of static and dynamic analysis of debugged programs. The core analysis framework is built around the `Analyzer` plugin which implements the `IAnalyzer` interface and provides function detection, basic block analysis, and control flow analysis. Additional specialized plugins extend this functionality with pattern searching, ROP gadget detection, reference finding, and binary content analysis.

## Core Analysis Framework

### Analyzer Plugin Architecture

```mermaid
graph TB
    IAnalyzer["IAnalyzer Interface"] 
    AnalyzerPlugin["Analyzer Plugin<br/>AnalyzerPlugin::Analyzer"]
    
    subgraph "Analysis Data Structures"
        Function["Function Class"]
        BasicBlock["BasicBlock Class"] 
        RegionData["RegionData Struct"]
    end
    
    subgraph "Analysis Types"
        FunctionDetection["Function Detection"]
        BasicBlockAnalysis["Basic Block Analysis"]
        CrossReferenceAnalysis["Cross Reference Analysis"]
        FuzzyAnalysis["Fuzzy Function Analysis"]
    end
    
    subgraph "Analysis Inputs"
        EntryPoints["Entry Points"]
        Symbols["Symbol Information"]
        UserMarked["User Marked Functions"]
        HeuristicDetection["Heuristic Detection"]
    end
    
    IAnalyzer --> AnalyzerPlugin
    AnalyzerPlugin --> Function
    AnalyzerPlugin --> BasicBlock
    AnalyzerPlugin --> RegionData
    
    AnalyzerPlugin --> FunctionDetection
    AnalyzerPlugin --> BasicBlockAnalysis
    AnalyzerPlugin --> CrossReferenceAnalysis
    AnalyzerPlugin --> FuzzyAnalysis
    
    EntryPoints --> AnalyzerPlugin
    Symbols --> AnalyzerPlugin
    UserMarked --> AnalyzerPlugin
    HeuristicDetection --> AnalyzerPlugin
```

The `Analyzer` plugin serves as the core analysis engine, implementing function detection, basic block construction, and control flow analysis. It maintains analysis state in `RegionData` structures and provides results through `Function` and `BasicBlock` objects.

Sources: [plugins/Analyzer/Analyzer.h:41-119](), [include/IAnalyzer.h:33-58](), [include/Function.h:27-91](), [include/BasicBlock.h:32-90]()

### Analysis Process Flow

```mermaid
graph TD
    StartAnalysis["analyze(region)"]
    
    subgraph "Preparation Phase"
        ValidateCache["Check MD5 Cache"]
        InitRegionData["Initialize RegionData"]
    end
    
    subgraph "Function Discovery Phase"
        IdentHeader["identHeader()"]
        BonusEntryPoint["bonusEntryPoint()"]
        BonusMain["bonusMain()"] 
        BonusSymbols["bonusSymbols()"]
        BonusMarked["bonusMarkedFunctions()"]
        CollectFuzzy["collectFuzzyFunctions()"]
    end
    
    subgraph "Analysis Phase"
        CollectFunctions["collectFunctions()"]
        SplitBlocks["splitBlocks()"]
        ComputeNonReturning["computeNonReturning()"]
        SetFunctionTypes["set_function_types()"]
    end
    
    UpdateWidget["Update AnalyzerWidget"]
    
    StartAnalysis --> ValidateCache
    ValidateCache --> InitRegionData
    InitRegionData --> IdentHeader
    IdentHeader --> BonusEntryPoint
    BonusEntryPoint --> BonusMain
    BonusMain --> BonusSymbols
    BonusSymbols --> BonusMarked
    BonusMarked --> CollectFuzzy
    CollectFuzzy --> CollectFunctions
    CollectFunctions --> SplitBlocks
    SplitBlocks --> ComputeNonReturning
    ComputeNonReturning --> SetFunctionTypes
    SetFunctionTypes --> UpdateWidget
```

The analysis process follows a structured pipeline that first discovers function entry points through various methods, then performs detailed analysis to construct basic blocks and determine function characteristics.

Sources: [plugins/Analyzer/Analyzer.cpp:709-779](), [plugins/Analyzer/Analyzer.cpp:743-769]()

## Analysis Plugin Types

### Pattern Search Plugins

#### OpcodeSearcher Plugin

```mermaid
graph TB
    OpcodeDialog["DialogOpcodes"]
    OpcodeTests["Opcode Test Functions"]
    
    subgraph "Search Patterns"
        RegToIP["test_reg_to_ip()"]
        DerefRegToIP["test_deref_reg_to_ip()"]
        EspAdd["test_esp_add_*()"]
        EspSub["test_esp_sub_*()"]
    end
    
    subgraph "Target Detection"
        RegisterJumps["Register Jumps/Calls"]
        StackOperations["Stack Manipulations"]
        MemoryIndirection["Memory Indirection"]
    end
    
    OpcodeDialog --> OpcodeTests
    OpcodeTests --> RegToIP
    OpcodeTests --> DerefRegToIP  
    OpcodeTests --> EspAdd
    OpcodeTests --> EspSub
    
    RegToIP --> RegisterJumps
    DerefRegToIP --> MemoryIndirection
    EspAdd --> StackOperations
    EspSub --> StackOperations
```

The `OpcodeSearcher` plugin searches for specific instruction patterns, particularly those useful for exploit development like register-to-instruction-pointer transfers and stack manipulations.

Sources: [plugins/OpcodeSearcher/DialogOpcodes.cpp:514-706](), [plugins/OpcodeSearcher/DialogOpcodes.cpp:78-179]()

#### ROPTool Plugin

```mermaid
graph TB
    ROPDialog["DialogROPTool"]
    GadgetDetection["Gadget Detection Logic"]
    
    subgraph "Gadget Types"
        SimpleRet["Simple Return Gadgets"]
        PopJmp["Pop/Jump Gadgets"]  
        SyscallGadgets["Syscall Gadgets"]
        IntGadgets["Interrupt Gadgets"]
    end
    
    subgraph "Gadget Classification"
        ALUOps["ALU Operations (0x01)"]
        StackOps["Stack Operations (0x02)"]
        LogicOps["Logic Operations (0x04)"]
        DataOps["Data Operations (0x08)"]
        OtherOps["Other Operations (0x10)"]
    end
    
    ROPDialog --> GadgetDetection
    GadgetDetection --> SimpleRet
    GadgetDetection --> PopJmp
    GadgetDetection --> SyscallGadgets
    GadgetDetection --> IntGadgets
    
    GadgetDetection --> ALUOps
    GadgetDetection --> StackOps
    GadgetDetection --> LogicOps
    GadgetDetection --> DataOps
    GadgetDetection --> OtherOps
```

The `ROPTool` plugin specializes in finding ROP (Return-Oriented Programming) gadgets by searching for instruction sequences that end in returns or equivalent control transfers.

Sources: [plugins/ROPTool/DialogROPTool.cpp:354-485](), [plugins/ROPTool/DialogROPTool.cpp:46-158]()

### Reference Analysis Plugins

#### References Plugin

The `References` plugin finds all references to a specified address, both in code (as immediate operands) and in data (as stored values). It scans memory regions looking for the target address in instruction operands and as raw data values.

Sources: [plugins/References/DialogReferences.cpp:71-170]()

#### Binary Pattern Search

The `BinarySearcher` plugin provides byte-level pattern matching across memory regions with support for alignment constraints and access permission filtering.

Sources: [plugins/BinarySearcher/DialogBinaryString.cpp:64-139]()

## Function Analysis Integration

### FunctionFinder Plugin Integration

```mermaid
graph TB
    FunctionDialog["DialogFunctions"]
    AnalyzerIntegration["IAnalyzer Integration"]
    
    subgraph "Analysis Workflow"
        SelectRegions["Select Memory Regions"]
        TriggerAnalysis["analyzer->analyze(region)"]
        GetResults["analyzer->functions(region)"]
        DisplayResults["DialogResults Display"]
    end
    
    subgraph "Progress Tracking"
        ProgressSignal["updateProgress(int) Signal"]
        ProgressBar["UI Progress Bar"]
    end
    
    FunctionDialog --> AnalyzerIntegration
    AnalyzerIntegration --> SelectRegions
    SelectRegions --> TriggerAnalysis
    TriggerAnalysis --> GetResults
    GetResults --> DisplayResults
    
    TriggerAnalysis --> ProgressSignal
    ProgressSignal --> ProgressBar
```

The `FunctionFinder` plugin serves as a user interface to the core `Analyzer` functionality, allowing users to trigger analysis on selected memory regions and view the discovered functions.

Sources: [plugins/FunctionFinder/DialogFunctions.cpp:74-119]()

## Analysis Data Management

### Region Data Structure

The analysis system maintains analysis state using the `RegionData` structure which caches analysis results and tracks various function discovery methods:

- `knownFunctions`: Functions discovered through definitive methods
- `fuzzyFunctions`: Functions discovered through heuristic analysis  
- `functions`: Complete `FunctionMap` of analyzed functions
- `basicBlocks`: Hash map of basic blocks by address
- `md5`: Cache validation hash
- `memory`: Cached region content

Sources: [plugins/Analyzer/Analyzer.h:100-113]()

### Function and Basic Block Model

The analysis results are structured hierarchically:
- `Function` objects contain collections of `BasicBlock` objects
- `BasicBlock` objects contain sequences of `instruction_pointer` objects
- Cross-references are tracked between blocks for control flow analysis

Sources: [include/Function.h:27-91](), [include/BasicBlock.h:32-90](), [src/BasicBlock.cpp:245-272]()

## Cross-Plugin Integration

Analysis plugins integrate with the core edb framework through several mechanisms:
- The `IAnalyzer` interface provides standardized analysis access
- Memory region models supply consistent memory layout information
- Result dialogs provide common presentation of analysis findings
- Progress signaling enables responsive user interfaces during long-running analysis

The analysis plugins collectively provide comprehensive static analysis capabilities ranging from high-level function detection to low-level pattern matching, supporting both security research and reverse engineering workflows.

Sources: [include/IAnalyzer.h:33-58](), [src/MemoryRegions.cpp:50-83]()

---

# Page: Utility Plugins

# Utility Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/QtHelper.h](include/QtHelper.h)
- [plugins/BinarySearcher/DialogBinaryString.cpp](plugins/BinarySearcher/DialogBinaryString.cpp)
- [plugins/DumpState/DumpState.cpp](plugins/DumpState/DumpState.cpp)
- [plugins/FunctionFinder/DialogFunctions.cpp](plugins/FunctionFinder/DialogFunctions.cpp)
- [plugins/ODbgRegisterView/Plugin.cpp](plugins/ODbgRegisterView/Plugin.cpp)
- [plugins/ODbgRegisterView/Plugin.h](plugins/ODbgRegisterView/Plugin.h)
- [plugins/ODbgRegisterView/RegisterView.cpp](plugins/ODbgRegisterView/RegisterView.cpp)
- [plugins/ODbgRegisterView/RegisterView.h](plugins/ODbgRegisterView/RegisterView.h)
- [plugins/OpcodeSearcher/DialogOpcodes.cpp](plugins/OpcodeSearcher/DialogOpcodes.cpp)
- [plugins/ProcessProperties/DialogStrings.cpp](plugins/ProcessProperties/DialogStrings.cpp)
- [plugins/ROPTool/DialogROPTool.cpp](plugins/ROPTool/DialogROPTool.cpp)
- [plugins/References/DialogReferences.cpp](plugins/References/DialogReferences.cpp)
- [plugins/SymbolViewer/DialogSymbolViewer.cpp](plugins/SymbolViewer/DialogSymbolViewer.cpp)

</details>



This section covers utility plugins in edb, which provide auxiliary functionality to enhance the debugging experience through specialized viewers, search tools, and state management capabilities. These plugins complement the core debugging functionality without being essential to the basic debugging process.

For information about the essential debugging backend, see [DebuggerCore Plugin](#7.1). For code analysis and ROP detection tools, see [Analysis Plugins](#7.2).

## Overview

Utility plugins in edb serve three primary functions: state visualization, search operations, and information browsing. Unlike the core debugging functionality, these plugins provide convenience features that make debugging more efficient and user-friendly.

```mermaid
graph TB
    subgraph "Utility Plugin Categories"
        StateViz["State Visualization<br/>ODbgRegisterView<br/>DumpState"]
        SearchTools["Search Tools<br/>OpcodeSearcher<br/>References<br/>BinarySearcher"]
        InfoBrowsing["Information Browsing<br/>SymbolViewer<br/>ProcessProperties"]
    end
    
    subgraph "Core Integration Points"
        EDB_API["edb::v1 API"]
        MemRegions["MemoryRegions"]
        StateManager["State Management"]
        SymbolManager["Symbol Manager"]
    end
    
    StateViz --> StateManager
    StateViz --> EDB_API
    SearchTools --> MemRegions
    SearchTools --> EDB_API
    InfoBrowsing --> SymbolManager
    InfoBrowsing --> MemRegions
    
    style StateViz fill:#e8f5e8
    style SearchTools fill:#f3e5f5
    style InfoBrowsing fill:#e1f5fe
```

Sources: [plugins/ODbgRegisterView/Plugin.cpp:1-227](), [plugins/DumpState/DumpState.cpp:1-354](), [plugins/References/DialogReferences.cpp:1-188]()

## Register and State Management

### ODbgRegisterView Plugin

The `ODbgRegisterView` plugin provides an advanced register viewer inspired by OllyDbg. It displays registers in organized groups with real-time updates and editing capabilities.

```mermaid
graph TB
    subgraph "Register View Architecture"
        Plugin["Plugin"]
        ODBRegView["ODBRegView"]
        RegisterGroups["RegisterGroup[]<br/>GPR, EFL, Segment, etc."]
        ValueFields["ValueField[]<br/>Individual register displays"]
    end
    
    subgraph "Model Integration"
        RegViewModel["RegisterViewModelBase::Model"]
        ArchProcessor["ArchProcessor"]
        StateManager["State Management"]
    end
    
    subgraph "UI Components"
        Canvas["Canvas<br/>Container widget"]
        DialogEdit["Edit Dialogs<br/>GPR, SIMD, FPU"]
    end
    
    Plugin --> ODBRegView
    ODBRegView --> RegisterGroups
    RegisterGroups --> ValueFields
    ODBRegView --> Canvas
    ODBRegView --> DialogEdit
    
    RegViewModel --> ODBRegView
    ArchProcessor --> RegViewModel
    StateManager --> ArchProcessor
    
    style ODBRegView fill:#e8f5e8
    style RegisterGroups fill:#f3e5f5
```

The plugin supports multiple register views and provides architecture-specific groupings:

| Register Group | x86/x86-64 | ARM32 | Description |
|----------------|------------|--------|-------------|
| GPR | ✓ | ✓ | General purpose registers |
| EFL/CPSR | ✓ | ✓ | Flags register with bit expansion |
| Segment | ✓ | ✗ | Segment registers (x86 only) |
| FPU/SIMD | ✓ | Partial | Floating point and vector registers |

Sources: [plugins/ODbgRegisterView/RegisterView.cpp:1-671](), [plugins/ODbgRegisterView/RegisterView.h:44-68](), [plugins/ODbgRegisterView/Plugin.cpp:78-122]()

### DumpState Plugin

The `DumpState` plugin provides console-based state dumping functionality, displaying registers, stack, code, and data in a compact format similar to GDB's output.

Key features include:
- **Colorized output** for better readability
- **Multi-architecture support** (32-bit and 64-bit x86)
- **Configurable instruction count** after the instruction pointer
- **Integrated stack and data views**

Sources: [plugins/DumpState/DumpState.cpp:144-343](), [plugins/DumpState/DumpState.cpp:172-256]()

## Search and Reference Tools

### Pattern Search Plugins

Several plugins provide specialized search capabilities across process memory:

```mermaid
graph LR
    subgraph "Search Input"
        OpcodeSearch["OpcodeSearcher<br/>Instruction patterns"]
        BinarySearch["BinarySearcher<br/>Byte sequences"]  
        RefSearch["References<br/>Address references"]
    end
    
    subgraph "Memory Scanning"
        MemRegions["MemoryRegions<br/>Target selection"]
        ReadPages["edb::v1::read_pages()"]
        PatternMatch["Pattern Matching<br/>Algorithm"]
    end
    
    subgraph "Results"
        DialogResults["DialogResults<br/>Unified results display"]
    end
    
    OpcodeSearch --> MemRegions
    BinarySearch --> MemRegions
    RefSearch --> MemRegions
    
    MemRegions --> ReadPages
    ReadPages --> PatternMatch
    PatternMatch --> DialogResults
    
    style OpcodeSearch fill:#e8f5e8
    style BinarySearch fill:#f3e5f5
    style RefSearch fill:#e1f5fe
```

#### OpcodeSearcher

Searches for specific instruction patterns and ROP gadgets. Supports various search patterns:
- Register-to-instruction-pointer transfers (`EAX -> EIP`)
- Stack-based control flow (`[ESP] -> EIP`, `[ESP + 4] -> EIP`)
- Memory dereference patterns (`[EAX] -> EIP`)

The plugin uses templated test functions for different register configurations:

Sources: [plugins/OpcodeSearcher/DialogOpcodes.cpp:514-706](), [plugins/OpcodeSearcher/DialogOpcodes.cpp:78-106]()

#### References Plugin

Finds all references to a specified address by scanning memory for:
- **Data references**: Direct address values in memory
- **Code references**: Immediate operands in instructions (`MOV`, `PUSH`, `JMP`, `CALL`)

Sources: [plugins/References/DialogReferences.cpp:71-169](), [plugins/References/DialogReferences.cpp:108-168]()

#### BinarySearcher

Performs raw byte sequence searches with alignment options. Uses a sliding window approach for efficient scanning of large memory regions.

Sources: [plugins/BinarySearcher/DialogBinaryString.cpp:64-139](), [plugins/BinarySearcher/DialogBinaryString.cpp:105-129]()

## Information Browsing Plugins

### SymbolViewer Plugin

Provides a comprehensive view of all symbols in the debugged process with filtering and navigation capabilities.

```mermaid
graph TB
    subgraph "Symbol Management"
        SymbolManager["ISymbolManager<br/>Central symbol registry"]
        Symbols["Symbol[]<br/>Address + Name + Type"]
    end
    
    subgraph "Viewer Components"  
        DialogSymbolViewer["DialogSymbolViewer"]
        StringListModel["QStringListModel<br/>Symbol display"]
        FilterModel["QSortFilterProxyModel<br/>Search filtering"]
    end
    
    subgraph "Navigation Actions"
        FollowCPU["Follow in Disassembly"]
        FollowDump["Follow in Dump"]
        FollowStack["Follow in Stack"]
    end
    
    SymbolManager --> Symbols
    Symbols --> DialogSymbolViewer
    DialogSymbolViewer --> StringListModel
    StringListModel --> FilterModel
    
    DialogSymbolViewer --> FollowCPU
    DialogSymbolViewer --> FollowDump  
    DialogSymbolViewer --> FollowStack
    
    style DialogSymbolViewer fill:#e8f5e8
    style SymbolManager fill:#f3e5f5
```

Sources: [plugins/SymbolViewer/DialogSymbolViewer.cpp:160-169](), [plugins/SymbolViewer/DialogSymbolViewer.cpp:73-85]()

### Process Properties

The ProcessProperties plugin includes string extraction functionality that scans memory regions for ASCII and UTF-16 strings:

- **Configurable minimum length** from global settings
- **Unicode support** for UTF-16 strings
- **Region-based scanning** with progress tracking

Sources: [plugins/ProcessProperties/DialogStrings.cpp:75-136](), [plugins/ProcessProperties/DialogStrings.cpp:105-127]()

## Common Plugin Patterns

### Memory Region Integration

Most utility plugins follow a common pattern for memory region selection and scanning:

1. **Region Selection**: Use `QSortFilterProxyModel` with `MemoryRegions` as source
2. **Progress Tracking**: Update progress bars during scanning operations  
3. **Result Display**: Use `DialogResults` or custom result dialogs
4. **Asynchronous Operations**: Disable UI elements during long-running operations

### Dialog Architecture

Utility plugins typically implement a dialog-based interface with these components:
- **Search/filter input fields**
- **Memory region selection table**
- **Progress bar for long operations**
- **Action buttons** (Find, Refresh, etc.)
- **Results display** with navigation capabilities

Sources: [plugins/References/DialogReferences.cpp:41-58](), [plugins/OpcodeSearcher/DialogOpcodes.cpp:715-734](), [plugins/BinarySearcher/DialogBinaryString.cpp:40-59]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [pkg/deb/create-deb-qt5.sh](pkg/deb/create-deb-qt5.sh)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document provides comprehensive information for developers wanting to build, extend, or contribute to the edb debugger project. It covers the build system architecture, plugin development framework, and contribution workflow.

For information about the core architecture and plugin interfaces, see [Core Architecture](#3). For specific plugin implementation details, see [Plugin Reference](#7).

## Build System Architecture

The edb project uses CMake as its primary build system, providing cross-platform support for Linux, Windows, FreeBSD, OpenBSD, and macOS. The build system is modular, supporting multiple architectures and platform-specific implementations.

### CMake Structure and Dependencies

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>Root Configuration"] --> MAIN_APP["src/CMakeLists.txt<br/>Main Application Build"]
    ROOT --> PLUGINS["plugins/CMakeLists.txt<br/>Plugin System Build"]
    ROOT --> LIBS["lib/CMakeLists.txt<br/>External Libraries"]
    
    ROOT --> DEPS_CHECK["Dependency Detection<br/>Qt5, Capstone, Graphviz"]
    ROOT --> PLATFORM_CONFIG["Platform Configuration<br/>TARGET_PLATFORM_*"]
    ROOT --> ARCH_CONFIG["Architecture Configuration<br/>TARGET_ARCH_*"]
    
    MAIN_APP --> QT_DEPS["Qt5 Dependencies<br/>Widgets, Xml, XmlPatterns, Svg"]
    MAIN_APP --> CAPSTONE_LIB["Capstone Integration<br/>CAPSTONE_LIBRARIES"]
    MAIN_APP --> QHEXVIEW["QHexView Submodule<br/>src/qhexview"]
    
    PLUGINS --> DEBUGGER_CORE["DebuggerCore Plugin<br/>plugins/DebuggerCore"]
    PLUGINS --> UI_PLUGINS["UI Plugins<br/>ODbgRegisterView, Analyzer"]
    PLUGINS --> UTIL_PLUGINS["Utility Plugins<br/>References, SymbolViewer"]
    
    DEBUGGER_CORE --> PLATFORM_IMPL["Platform Implementations<br/>unix/linux, win32, unix/freebsd"]
    DEBUGGER_CORE --> ARCH_IMPL["Architecture Implementations<br/>arch/x86-generic, arch/arm-generic"]
```

**Sources:** [CMakeLists.txt:1-110](), [src/CMakeLists.txt:1-316](), [plugins/CMakeLists.txt:1-33](), [plugins/DebuggerCore/CMakeLists.txt:1-176]()

### Build Configuration and Targets

The root `CMakeLists.txt` establishes the build environment with version detection, dependency checking, and platform-specific configuration. Key configuration variables include:

| Variable | Purpose | Source |
|----------|---------|---------|
| `TARGET_PLATFORM_*` | Platform detection (Linux, Windows, FreeBSD) | [CMakeLists.txt:63-70]() |
| `TARGET_ARCH_*` | Architecture detection (x86, x64, ARM32, ARM64) | [CMakeLists.txt:72-92]() |
| `DEFAULT_PLUGIN_DIR` | Plugin installation directory | [src/CMakeLists.txt:278-281]() |
| `CMAKE_INSTALL_PREFIX` | Installation prefix for system-wide install | [CMakeLists.txt:12]() |

**Sources:** [CMakeLists.txt:1-110](), [src/CMakeLists.txt:278-284]()

### Dependency Management

```mermaid
graph LR
    subgraph "Required Dependencies"
        QT5["Qt5 Framework<br/>find_package(Qt5 5.0.0)"]
        CAPSTONE["Capstone Engine<br/>find_package(Capstone)"]
        CMAKE_MIN["CMake 3.15+<br/>cmake_minimum_required"]
    end
    
    subgraph "Optional Dependencies"
        GRAPHVIZ["Graphviz<br/>pkg_check_modules(GRAPHVIZ)"]
        DOUBLE_CONV["Double Conversion<br/>check_include_file_cxx"]
        GDTOA["GDTOA Library<br/>pkg_check_modules(GDTOA)"]
    end
    
    subgraph "Git Submodules"
        QHEXVIEW_SUB["qhexview<br/>src/qhexview/.git"]
        GDTOA_SUB["gdtoa-desktop<br/>lib/gdtoa-desktop/.git"]
    end
    
    QT5 --> BUILD_PROCESS["Build Process"]
    CAPSTONE --> BUILD_PROCESS
    CMAKE_MIN --> BUILD_PROCESS
    
    GRAPHVIZ -.-> GRAPH_FEATURE["Graph Visualization<br/>ENABLE_GRAPH"]
    DOUBLE_CONV -.-> FLOAT_PRECISION["Enhanced Float Display<br/>HAVE_DOUBLE_CONVERSION"]
    
    QHEXVIEW_SUB --> QHEXVIEW_LIB["QHexView Library"]
    GDTOA_SUB --> GDTOA_LIB["GDTOA Library"]
```

**Sources:** [CMakeLists.txt:32-57](), [CMakeLists.txt:6-8](), [src/CMakeLists.txt:8-9]()

## Plugin Development Framework

The plugin system uses a standardized CMake configuration pattern that enables modular development and platform-specific implementations.

### Plugin Build Pattern

```mermaid
graph TB
    PLUGIN_CMAKE["Plugin CMakeLists.txt<br/>set(PLUGIN_NAME)"] --> PLUGIN_SOURCES["Plugin Sources<br/>set(PluginSources)"]
    PLUGIN_CMAKE --> PLATFORM_DETECTION["Platform Detection<br/>TARGET_PLATFORM_*"]
    PLUGIN_CMAKE --> ARCH_DETECTION["Architecture Detection<br/>TARGET_ARCH_*"]
    
    PLUGIN_SOURCES --> COMMON_SOURCES["Common Sources<br/>Base classes, interfaces"]
    PLATFORM_DETECTION --> PLATFORM_SOURCES["Platform Sources<br/>unix/linux, win32, unix/freebsd"]
    ARCH_DETECTION --> ARCH_SOURCES["Architecture Sources<br/>arch/x86-generic, arch/arm-generic"]
    
    COMMON_SOURCES --> LIBRARY_TARGET["add_library(PLUGIN_NAME SHARED)"]
    PLATFORM_SOURCES --> LIBRARY_TARGET
    ARCH_SOURCES --> LIBRARY_TARGET
    
    LIBRARY_TARGET --> INCLUDE_DIRS["target_include_directories"]
    LIBRARY_TARGET --> LINK_LIBS["target_link_libraries<br/>Qt5::Widgets edb"]
    LIBRARY_TARGET --> INSTALL_TARGET["install(TARGETS)<br/>CMAKE_INSTALL_LIBDIR/edb"]
    
    INCLUDE_DIRS --> PLUGIN_INCLUDES["PLUGIN_INCLUDES<br/>Platform/Arch specific paths"]
```

**Sources:** [plugins/DebuggerCore/CMakeLists.txt:8-176](), [plugins/ODbgRegisterView/CMakeLists.txt:8-101]()

### Platform-Specific Plugin Configuration

The DebuggerCore plugin demonstrates the platform-specific build pattern used throughout the plugin system:

```cmake
if(TARGET_PLATFORM_LINUX)
    set(PLUGIN_INCLUDES
        ${PLUGIN_INCLUDES}
        unix/linux
        unix
    )
    set(DebuggerCore_SRCS
        ${DebuggerCore_SRCS}
        unix/linux/DebuggerCore.cpp
        unix/linux/PlatformProcess.cpp
        # ... additional Linux-specific sources
    )
elseif(TARGET_PLATFORM_WINDOWS)
    # Windows-specific configuration
elseif(TARGET_PLATFORM_FREEBSD)
    # FreeBSD-specific configuration
endif()
```

**Sources:** [plugins/DebuggerCore/CMakeLists.txt:17-95]()

## CI/CD Pipeline and Testing

The project maintains continuous integration across multiple platforms using Travis CI for Linux builds and AppVeyor for Windows builds.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Source Control"
        GIT_REPO["GitHub Repository<br/>eteran/edb-debugger"]
        SUBMODULES["Git Submodules<br/>qhexview, gdtoa-desktop"]
    end
    
    subgraph "Linux CI - Travis"
        TRAVIS_CONFIG[".travis.yml<br/>Ubuntu Bionic"]
        TRAVIS_DEPS["Package Dependencies<br/>libcapstone-dev, qt5-default"]
        TRAVIS_BUILD["Build Process<br/>mkdir build && cmake .. && make"]
    end
    
    subgraph "Windows CI - AppVeyor"
        APPVEYOR_CONFIG["appveyor.yml<br/>Visual Studio 2017"]
        CAPSTONE_DOWNLOAD["Capstone Download<br/>capstone-3.0.5-rc2-win64"]
        WIN_BUILD["MSBuild Process<br/>edb.sln"]
    end
    
    subgraph "Package Generation"
        DEB_SCRIPT["create-deb-qt5.sh<br/>Debian Package Creation"]
        INSTALL_PROCESS["make install<br/>DESTDIR packaging"]
    end
    
    GIT_REPO --> TRAVIS_CONFIG
    GIT_REPO --> APPVEYOR_CONFIG
    SUBMODULES --> TRAVIS_BUILD
    SUBMODULES --> WIN_BUILD
    
    TRAVIS_DEPS --> TRAVIS_BUILD
    CAPSTONE_DOWNLOAD --> WIN_BUILD
    
    TRAVIS_BUILD --> DEB_SCRIPT
    DEB_SCRIPT --> INSTALL_PROCESS
```

**Sources:** [.travis.yml:1-35](), [appveyor.yml:1-36](), [pkg/deb/create-deb-qt5.sh:1-64]()

### Build Environment Configuration

The Travis CI configuration demonstrates the Linux build environment setup:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Distribution | `bionic` | Ubuntu 18.04 LTS base |
| Compiler | `gcc` | GNU Compiler Collection |
| Build Jobs | `MAKEFLAGS="-j2"` | Parallel build optimization |
| Dependencies | `build-essential`, `cmake`, `libcapstone-dev`, `qt5-default` | Required build tools and libraries |

**Sources:** [.travis.yml:3-34]()

### Windows Build Configuration

AppVeyor handles Windows builds with Visual Studio toolchain:

```yaml
environment:
  CAPSTONE_SDK: C:\capstone\sdk
  matrix:
    - APPVEYOR_BUILD_WORKER_IMAGE: Visual Studio 2017
      CMAKE_GENERATOR: Visual Studio 15 2017 Win64
      QT_BASEDIR: C:\Qt\5.9\msvc2017_64
```

**Sources:** [appveyor.yml:3-9]()

## Development Workflow

### Building from Source

The standard development build process follows these steps:

1. **Clone with Submodules:** `git clone --recursive https://github.com/eteran/edb-debugger.git`
2. **Create Build Directory:** `mkdir build && cd build`
3. **Configure with CMake:** `cmake ..`
4. **Build:** `make`
5. **Run:** `./edb`

For system installation: `cmake -DCMAKE_INSTALL_PREFIX=/usr/local/ .. && make install`

**Sources:** [README.md:57-73]()

### Plugin Development Process

To create a new plugin:

1. Create plugin directory under `plugins/`
2. Implement `CMakeLists.txt` following the standard pattern
3. Define `PLUGIN_NAME` and `PluginSources` variables
4. Add platform/architecture-specific sources as needed
5. Link against required libraries (`Qt5::Widgets`, `edb`)
6. Install to `${CMAKE_INSTALL_LIBDIR}/edb`

**Sources:** [plugins/ODbgRegisterView/CMakeLists.txt:8-100](), [plugins/DebuggerCore/CMakeLists.txt:8-164]()

### Package Creation

The Debian package creation process demonstrates the installation and packaging workflow:

```bash
# Build and install to temporary directory
cmake $SOURCE_DIR
make -j8
make DESTDIR=$DEB_DIR install

# Generate package metadata
find $DEB_DIR -type f | xargs md5sum > $DEB_DIR/DEBIAN/md5sums
dpkg-deb -b $DEB_DIR edb-debugger-qt5_${VERSION}_${ARCH}.deb
```

**Sources:** [pkg/deb/create-deb-qt5.sh:10-63]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [cmake/Modules/AddWarnings.cmake](cmake/Modules/AddWarnings.cmake)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [pkg/deb/create-deb-qt5.sh](pkg/deb/create-deb-qt5.sh)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document covers the CMake-based build system used by edb, including dependency management, platform detection, plugin compilation, and continuous integration. For information about developing new plugins, see [Plugin Development](#8.2). For details about the CI/CD pipeline and testing, see [Contributing](#8.3).

## Overview

The edb debugger uses CMake as its primary build system, providing cross-platform compilation support for Linux, Windows, FreeBSD, OpenBSD, and macOS. The build system handles multiple target architectures (x86, x86-64, ARM32, ARM64) and manages a complex plugin architecture with platform-specific implementations.

**Sources:** [CMakeLists.txt:1-2](), [README.md:52-63]()

## Build System Architecture

The following diagram illustrates the overall build system structure and relationships between different components:

**CMake Build System Structure**

```mermaid
graph TB
    subgraph "Root Build Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>Main project configuration"]
        CMAKE_MODULES["cmake/Modules/<br/>Custom CMake modules"]
        GITMODULES[".gitmodules<br/>Git submodules"]
    end
    
    subgraph "Source Directories"
        SRC_CMAKE["src/CMakeLists.txt<br/>Main application build"]
        PLUGINS_CMAKE["plugins/CMakeLists.txt<br/>Plugin orchestration"]
        LIB_CMAKE["lib/CMakeLists.txt<br/>External libraries"]
    end
    
    subgraph "Platform Detection"
        DETECT_OS["DetectOS.cmake<br/>Platform identification"]
        DETECT_ARCH["DetectArchitecture.cmake<br/>Architecture detection"]
        DETECT_COMPILER["DetectCompiler.cmake<br/>Compiler detection"]
    end
    
    subgraph "Build Targets"
        EDB_TARGET["edb executable<br/>Main debugger application"]
        PLUGIN_TARGETS["Plugin shared libraries<br/>DebuggerCore, ODbgRegisterView, etc."]
        LIB_TARGETS["Static libraries<br/>PE, ELF, QHexView"]
    end
    
    ROOT_CMAKE --> SRC_CMAKE
    ROOT_CMAKE --> PLUGINS_CMAKE
    ROOT_CMAKE --> LIB_CMAKE
    ROOT_CMAKE --> CMAKE_MODULES
    
    CMAKE_MODULES --> DETECT_OS
    CMAKE_MODULES --> DETECT_ARCH
    CMAKE_MODULES --> DETECT_COMPILER
    
    SRC_CMAKE --> EDB_TARGET
    PLUGINS_CMAKE --> PLUGIN_TARGETS
    LIB_CMAKE --> LIB_TARGETS
    
    GITMODULES --> LIB_CMAKE
```

**Sources:** [CMakeLists.txt:103-105](), [src/CMakeLists.txt:1-2](), [plugins/CMakeLists.txt:1-2](), [lib/CMakeLists.txt:1-2]()

## Dependencies and Requirements

The build system manages several categories of dependencies through CMake's `find_package` mechanism and platform-specific package managers:

| Dependency | Version | Required | Purpose |
|------------|---------|----------|---------|
| GCC/Clang | C++17 support | Yes | Compiler with C++17 features |
| Qt5 | >= 5.0.0 | Yes | UI framework and core libraries |
| Capstone | >= 3.0 | Yes | Disassembly engine |
| Graphviz | >= 2.38.0 | No | Graph visualization (enables -DENABLE_GRAPH) |
| double-conversion | Any | No | Floating-point formatting |

**Core Dependencies Configuration**

```mermaid
graph LR
    subgraph "CMake Dependency Resolution"
        FIND_QT5["find_package(Qt5...)"]
        FIND_CAPSTONE["find_package(Capstone REQUIRED)"]
        FIND_GRAPHVIZ["pkg_check_modules(GRAPHVIZ)"]
        CHECK_DOUBLE["check_include_file_cxx(double-conversion)"]
    end
    
    subgraph "Qt5 Components"
        QT5_CORE["Qt5::Core"]
        QT5_WIDGETS["Qt5::Widgets"]
        QT5_XML["Qt5::Xml"]
        QT5_XMLPATTERNS["Qt5::XmlPatterns"]
        QT5_SVG["Qt5::Svg"]
        QT5_LINGUIST["Qt5::LinguistTools"]
    end
    
    subgraph "Optional Features"
        GRAPH_SUPPORT["-DENABLE_GRAPH<br/>Graph visualization"]
        DOUBLE_CONV["-DHAVE_DOUBLE_CONVERSION<br/>Enhanced float formatting"]
    end
    
    FIND_QT5 --> QT5_CORE
    FIND_QT5 --> QT5_WIDGETS
    FIND_QT5 --> QT5_XML
    FIND_QT5 --> QT5_XMLPATTERNS
    FIND_QT5 --> QT5_SVG
    FIND_QT5 --> QT5_LINGUIST
    
    FIND_GRAPHVIZ --> GRAPH_SUPPORT
    CHECK_DOUBLE --> DOUBLE_CONV
```

**Sources:** [CMakeLists.txt:32-57](), [src/CMakeLists.txt:8](), [README.md:37-43]()

## Platform and Architecture Support

The build system performs comprehensive platform and architecture detection to configure appropriate compilation flags and include directories:

### Platform Detection

The build system supports multiple platforms through conditional compilation:

- **Linux**: Uses `ptrace` API and `/proc` filesystem
- **Windows**: Uses Win32 Debug API  
- **FreeBSD/OpenBSD**: BSD-specific debugging interfaces
- **macOS**: Darwin-specific implementations

**Sources:** [CMakeLists.txt:63-70](), [plugins/DebuggerCore/CMakeLists.txt:17-95]()

### Architecture Configuration

Architecture-specific settings are applied based on target platform:

```cmake
if(TARGET_ARCH_X86 OR TARGET_ARCH_ARM32)
    add_definitions(-DEDB_IS_32_BIT=true -DEDB_IS_64_BIT=false)
elseif(TARGET_ARCH_X64 OR TARGET_ARCH_ARM64)
    add_definitions(-DEDB_IS_32_BIT=false -DEDB_IS_64_BIT=true)
endif()
```

**Architecture-Specific Include Paths:**
- x86/x86-64: `include/arch/x86-generic`
- ARM32/ARM64: `include/arch/arm-generic`

**Sources:** [CMakeLists.txt:72-92](), [src/CMakeLists.txt:193-209]()

## Main Application Build Configuration

The main `edb` executable is built through `src/CMakeLists.txt` with the following key configuration:

### Source File Organization

```cmake
set(edb_SRCS
    ${QRC_SOURCES}           # Qt resource files
    BasicBlock.cpp           # Core debugging components
    Debugger.cpp             # Main debugger class
    CommentServer.cpp        # Code annotation system
    # ... additional sources
)
```

### Key Build Properties

- **C++ Standard**: C++17 with extensions disabled
- **Qt Integration**: MOC, UIC, and resource compilation enabled
- **Translation Support**: `qt5_add_translation` for internationalization
- **Plugin Directory**: Configurable via `DEFAULT_PLUGIN_DIR`

**Sources:** [src/CMakeLists.txt:39-191](), [src/CMakeLists.txt:305-312](), [src/CMakeLists.txt:278-283]()

## Plugin Build System

The plugin system uses a standardized CMake configuration pattern across all plugins:

**Plugin Build Pattern**

```mermaid
graph TD
    subgraph "Plugin CMake Structure"
        PLUGIN_NAME["set(PLUGIN_NAME 'PluginName')"]
        FIND_QT["find_package(Qt5 5.0.0 REQUIRED Widgets)"]
        SOURCE_LIST["set(PluginSources ...)"]
        ARCH_CONDITIONAL["Architecture-specific sources"]
        PLATFORM_CONDITIONAL["Platform-specific sources"]
    end
    
    subgraph "Build Configuration"
        CREATE_LIB["add_library(PLUGIN_NAME SHARED)"]
        INCLUDE_DIRS["target_include_directories()"]
        LINK_LIBS["target_link_libraries()"]
        SET_PROPS["set_target_properties()"]
    end
    
    subgraph "Installation"
        INSTALL_TARGET["install(TARGETS PLUGIN_NAME)"]
        PLUGIN_DIR["DESTINATION CMAKE_INSTALL_LIBDIR/edb"]
    end
    
    PLUGIN_NAME --> CREATE_LIB
    FIND_QT --> LINK_LIBS
    SOURCE_LIST --> CREATE_LIB
    ARCH_CONDITIONAL --> SOURCE_LIST
    PLATFORM_CONDITIONAL --> SOURCE_LIST
    
    CREATE_LIB --> INCLUDE_DIRS
    INCLUDE_DIRS --> LINK_LIBS
    LINK_LIBS --> SET_PROPS
    SET_PROPS --> INSTALL_TARGET
    INSTALL_TARGET --> PLUGIN_DIR
```

### Plugin Examples

**DebuggerCore Plugin:**
- Platform-specific implementations in `unix/linux/`, `win32/`, `unix/freebsd/`
- Architecture-specific breakpoint handling in `arch/x86-generic/`, `arch/arm-generic/`
- Links against `Qt5::Widgets`, `PE`, `ELF`, and `edb` libraries

**ODbgRegisterView Plugin:**
- Architecture-specific register display in `arch/x86-generic/`, `arch/arm-generic/`
- Custom UI components for register editing and visualization

**Sources:** [plugins/DebuggerCore/CMakeLists.txt:8-175](), [plugins/ODbgRegisterView/CMakeLists.txt:8-100](), [plugins/CMakeLists.txt:5-32]()

## Git Submodules and External Libraries

The build system integrates external dependencies through Git submodules and library subdirectories:

### Submodule Configuration

```
src/qhexview          -> https://github.com/eteran/qhexview.git
lib/gdtoa-desktop     -> https://github.com/10110111/gdtoa-desktop.git
```

### Library Build Integration

The `lib/` directory contains:
- **libELF**: ELF binary format parsing
- **libPE**: PE binary format parsing  
- **gdtoa-desktop**: Floating-point conversion utilities (x86 architectures only)

**Sources:** [.gitmodules:1-6](), [CMakeLists.txt:6-8](), [lib/CMakeLists.txt:5-9]()

## Continuous Integration and Packaging

### CI/CD Configuration

**Travis CI (Linux):**
```yaml
language: cpp
dist: bionic
before_script:
  - mkdir build && cd build && cmake ..
script:
  - make
```

**AppVeyor (Windows):**
```yaml
before_build:
  - git submodule update --init
  - cmake -G "Visual Studio 15 2017 Win64" ...
build_script:
  - msbuild edb.sln /t:edb
  - msbuild edb.sln /t:DebuggerCore
```

### Package Creation

The build system includes Debian package generation through `pkg/deb/create-deb-qt5.sh`:

1. **Build Process**: CMake configuration and compilation
2. **Installation**: `make DESTDIR=$DEB_DIR install`
3. **Metadata Generation**: Control file creation with dependencies
4. **Package Assembly**: `dpkg-deb -b` for final `.deb` creation

**Sources:** [.travis.yml:14-18](), [appveyor.yml:25-34](), [pkg/deb/create-deb-qt5.sh:10-63]()

## Build Commands and Usage

### Basic Build Process

```bash
# Clone with submodules
git clone --recursive https://github.com/eteran/edb-debugger.git

# Development build
mkdir build && cd build
cmake ..
make

# Installation build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local/ ..
make
make install
```

### CMake Configuration Options

- **CMAKE_INSTALL_PREFIX**: Installation directory prefix
- **DEFAULT_PLUGIN_DIR**: Plugin installation directory
- **CMAKE_BUILD_TYPE**: Debug/Release configuration
- **CAPSTONE_SDK**: Custom Capstone installation path (Windows)

**Sources:** [README.md:57-73](), [CMakeLists.txt:278-283](), [appveyor.yml:30]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/BasicBlock.h](include/BasicBlock.h)
- [include/Function.h](include/Function.h)
- [include/IAnalyzer.h](include/IAnalyzer.h)
- [include/QtHelper.h](include/QtHelper.h)
- [include/edb.h](include/edb.h)
- [include/util/Container.h](include/util/Container.h)
- [include/util/Integer.h](include/util/Integer.h)
- [plugins/Analyzer/Analyzer.cpp](plugins/Analyzer/Analyzer.cpp)
- [plugins/Analyzer/Analyzer.h](plugins/Analyzer/Analyzer.h)
- [plugins/Assembler/DialogAssembler.cpp](plugins/Assembler/DialogAssembler.cpp)
- [plugins/InstructionInspector/Plugin.cpp](plugins/InstructionInspector/Plugin.cpp)
- [plugins/ODbgRegisterView/Plugin.cpp](plugins/ODbgRegisterView/Plugin.cpp)
- [plugins/ODbgRegisterView/Plugin.h](plugins/ODbgRegisterView/Plugin.h)
- [plugins/ODbgRegisterView/RegisterView.cpp](plugins/ODbgRegisterView/RegisterView.cpp)
- [plugins/ODbgRegisterView/RegisterView.h](plugins/ODbgRegisterView/RegisterView.h)
- [src/BasicBlock.cpp](src/BasicBlock.cpp)
- [src/BinaryString.cpp](src/BinaryString.cpp)
- [src/ByteShiftArray.cpp](src/ByteShiftArray.cpp)
- [src/Debugger.cpp](src/Debugger.cpp)
- [src/Debugger.h](src/Debugger.h)
- [src/Debugger.ui](src/Debugger.ui)
- [src/DialogArguments.ui](src/DialogArguments.ui)
- [src/Function.cpp](src/Function.cpp)
- [src/edb.cpp](src/edb.cpp)
- [src/widgets/QDisassemblyView.cpp](src/widgets/QDisassemblyView.cpp)
- [src/widgets/QDisassemblyView.h](src/widgets/QDisassemblyView.h)

</details>



This document provides comprehensive guidance for developing plugins for the edb debugger. It covers the plugin architecture, development workflow, API usage, and practical examples of creating different types of plugins.

For information about using existing plugins, see [Plugin Reference](#7). For details about the core debugger architecture that plugins integrate with, see [Core Architecture](#3).

## Plugin Architecture Overview

The edb debugger uses a plugin-based architecture that allows extending functionality through dynamically loaded modules. Plugins are Qt-based shared libraries that implement specific interfaces and integrate with the core debugger through a well-defined API.

### Plugin System Architecture

```mermaid
graph TB
    subgraph "Main Application"
        DEBUGGER["Debugger Class<br/>Main UI Controller"]
        CORE_API["edb::v1 API Layer<br/>Core Functions"]
        PLUGIN_MGR["Plugin Manager<br/>Loading & Lifecycle"]
    end
    
    subgraph "Plugin Interfaces"
        IPLUGIN["IPlugin<br/>Base Interface"]
        IANALYZER["IAnalyzer<br/>Code Analysis"]
        IDEBUGGER["IDebugger<br/>Debug Backend"]
        IEVENT_HANDLER["IDebugEventHandler<br/>Event Processing"]
    end
    
    subgraph "Plugin Types"
        UI_PLUGINS["UI Plugins<br/>ODbgRegisterView<br/>Dialogs & Views"]
        ANALYSIS_PLUGINS["Analysis Plugins<br/>Analyzer<br/>Code Analysis Tools"]
        TOOL_PLUGINS["Tool Plugins<br/>Assembler<br/>InstructionInspector"]
        CORE_PLUGINS["Core Plugins<br/>DebuggerCore<br/>Platform Backends"]
    end
    
    DEBUGGER --> PLUGIN_MGR
    PLUGIN_MGR --> IPLUGIN
    CORE_API --> IPLUGIN
    
    IPLUGIN -.-> UI_PLUGINS
    IANALYZER -.-> ANALYSIS_PLUGINS
    IPLUGIN -.-> TOOL_PLUGINS
    IDEBUGGER -.-> CORE_PLUGINS
    
    UI_PLUGINS --> CORE_API
    ANALYSIS_PLUGINS --> CORE_API
    TOOL_PLUGINS --> CORE_API
    CORE_PLUGINS --> CORE_API
```

Sources: [src/Debugger.cpp:861-900](), [src/edb.cpp:105-112](), [plugins/ODbgRegisterView/Plugin.cpp:41-45](), [plugins/Analyzer/Analyzer.h:41-47]()

### Plugin Types and Interfaces

edb supports several types of plugins, each serving different purposes:

| Plugin Type | Interface | Purpose | Examples |
|-------------|-----------|---------|----------|
| UI Plugins | `IPlugin` | Extend user interface | `ODbgRegisterView`, dialog boxes |
| Analysis Plugins | `IPlugin` + `IAnalyzer` | Code analysis and reverse engineering | `Analyzer`, function detection |
| Tool Plugins | `IPlugin` | Standalone tools and utilities | `Assembler`, `InstructionInspector` |
| Core Plugins | `IPlugin` + `IDebugger` | Platform-specific debugging backends | `DebuggerCore` implementations |

## Plugin Development Workflow

### Basic Plugin Structure

Every plugin must implement the `IPlugin` interface and use Qt's plugin system. Here's the essential structure:

```cpp
class MyPlugin : public QObject, public IPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "edb.IPlugin/1.0")
    Q_INTERFACES(IPlugin)
    Q_CLASSINFO("author", "Your Name")
    Q_CLASSINFO("url", "http://your-website.com")

public:
    explicit MyPlugin(QObject *parent = nullptr);
    
    // Required IPlugin methods
    QMenu *menu(QWidget *parent = nullptr) override;
    QWidget *optionsPage() override;
    
    // Lifecycle methods
    void init() override;
    void fini() override;
    
    // Context menu integration
    QList<QAction *> cpuContextMenu() override;
    QList<QAction *> dataContextMenu() override;
    QList<QAction *> stackContextMenu() override;
    QList<QAction *> registerContextMenu() override;
};
```

Sources: [plugins/ODbgRegisterView/Plugin.h:28-37](), [plugins/Analyzer/Analyzer.h:41-47](), [plugins/InstructionInspector/Plugin.cpp:53-65]()

### Plugin Loading and Lifecycle

```mermaid
sequenceDiagram
    participant App as "Main Application"
    participant PM as "Plugin Manager"
    participant Plugin as "Plugin Instance"
    participant API as "edb::v1 API"
    
    App->>PM: Load plugins from directory
    PM->>Plugin: Create instance
    Plugin->>PM: Register with metadata
    PM->>Plugin: init()
    Plugin->>API: Access core functionality
    
    Note over Plugin,API: Plugin operation phase
    
    Plugin->>API: Register menus/actions
    Plugin->>API: Hook debug events
    Plugin->>API: Access memory/symbols
    
    App->>PM: Shutdown
    PM->>Plugin: fini()
    PM->>Plugin: Destroy instance
```

Sources: [src/Debugger.cpp:861-900](), [src/edb.cpp:105-112](), [plugins/ODbgRegisterView/Plugin.cpp:44-45]()

## Core API Access

Plugins access debugger functionality through the `edb::v1` namespace, which provides a comprehensive API for:

### Essential API Categories

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Process Control** | `debugger_core`, `jump_to_address()` | Control debugging session |
| **Memory Management** | `memory_regions()`, `get_instruction_bytes()` | Access process memory |
| **UI Integration** | `debugger_ui`, `dump_data()`, `repaint_cpu_view()` | Interact with UI components |
| **Symbol Management** | `symbol_manager()`, `find_function_symbol()` | Work with symbols |
| **Breakpoint Control** | `create_breakpoint()`, `toggle_breakpoint()` | Manage breakpoints |

### Memory and Process Access

```cpp
// Access debugger core
IDebugger *core = edb::v1::debugger_core;

// Read instruction bytes
uint8_t buffer[16];
int size = sizeof(buffer);
if (edb::v1::get_instruction_bytes(address, buffer, &size)) {
    // Process instruction bytes
}

// Access memory regions
auto region = edb::v1::memory_regions().findRegion(address);
```

Sources: [include/edb.h:74-76](), [src/edb.cpp:160-175](), [plugins/Analyzer/Analyzer.cpp:240-251]()

### UI Integration Patterns

```cpp
// Create plugin menu
QMenu *MyPlugin::menu(QWidget *parent) {
    if (!menu_) {
        menu_ = new QMenu(tr("My Plugin"), parent);
        menu_->addAction(tr("Do Something"), this, SLOT(doSomething()));
        
        // Add to main window if available
        if (auto mainWindow = qobject_cast<QMainWindow *>(edb::v1::debugger_ui)) {
            // Create dock widgets, toolbars, etc.
        }
    }
    return menu_;
}

// Add context menu items
QList<QAction *> MyPlugin::cpuContextMenu() {
    QList<QAction *> actions;
    auto action = new QAction(tr("Analyze Here"), this);
    connect(action, &QAction::triggered, this, &MyPlugin::analyzeAddress);
    actions << action;
    return actions;
}
```

Sources: [plugins/Analyzer/Analyzer.cpp:185-220](), [plugins/ODbgRegisterView/Plugin.cpp:113-121]()

## Advanced Plugin Development

### Analysis Plugin Implementation

For plugins that perform code analysis, implement the `IAnalyzer` interface:

```cpp
class AnalysisPlugin : public QObject, public IAnalyzer, public IPlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "edb.IPlugin/1.0")
    Q_INTERFACES(IPlugin)

public:
    // IAnalyzer interface
    AddressCategory category(edb::address_t address) const override;
    FunctionMap functions() const override;
    Result<edb::address_t, QString> findContainingFunction(edb::address_t address) const override;
    void analyze(const std::shared_ptr<IRegion> &region) override;
    void invalidateAnalysis() override;
    
    // Register as analyzer
    void init() override {
        edb::v1::set_analyzer(this);
    }
};
```

Sources: [plugins/Analyzer/Analyzer.h:41-72](), [include/IAnalyzer.h:33-58]()

### Debug Event Handling

Plugins can hook into the debug event system to monitor execution:

```cpp
class EventHandlerPlugin : public QObject, public IPlugin, public IDebugEventHandler {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID "edb.IPlugin/1.0")
    Q_INTERFACES(IPlugin)

public:
    void init() override {
        edb::v1::add_debug_event_handler(this);
    }
    
    void fini() override {
        edb::v1::remove_debug_event_handler(this);
    }
    
    // Handle debug events
    edb::EventStatus handleEvent(const std::shared_ptr<IDebugEvent> &event) override {
        if (event->isTrap()) {
            // Handle breakpoint/trap events
        }
        return edb::DEBUG_NEXT_HANDLER;
    }
};
```

Sources: [src/Debugger.cpp:177-358](), [src/edb.cpp:245-263]()

### UI Widget Integration

```mermaid
graph LR
    subgraph "Plugin UI Integration"
        PLUGIN["Plugin Class"]
        MENU["Plugin Menu"]
        DOCK["Dock Widget"]
        TOOLBAR["Toolbar"]
        CONTEXT["Context Menus"]
    end
    
    subgraph "Main Window"
        MAINWIN["QMainWindow"]
        MENUBAR["Menu Bar"]
        DOCKAREA["Dock Areas"]
        TOOLBARS["Toolbar Areas"]
    end
    
    PLUGIN --> MENU
    PLUGIN --> DOCK
    PLUGIN --> TOOLBAR
    PLUGIN --> CONTEXT
    
    MENU --> MENUBAR
    DOCK --> DOCKAREA
    TOOLBAR --> TOOLBARS
    CONTEXT --> MAINWIN
```

Sources: [plugins/ODbgRegisterView/Plugin.cpp:51-122](), [plugins/Analyzer/Analyzer.cpp:200-218]()

### Settings and Configuration

Plugins can provide configuration pages and save settings:

```cpp
// Provide options page
QWidget *MyPlugin::optionsPage() {
    return new MyOptionsPage;
}

// Save plugin settings
void MyPlugin::saveSettings() {
    QSettings settings;
    settings.beginGroup("MyPlugin");
    settings.setValue("option1", value1);
    settings.setValue("option2", value2);
}
```

Sources: [plugins/ODbgRegisterView/Plugin.cpp:66-76](), [plugins/Analyzer/Analyzer.cpp:175-178]()

## Plugin Examples and Patterns

### Register View Plugin Pattern

The `ODbgRegisterView` plugin demonstrates creating custom UI components:

- Implements custom widget (`ODBRegView`) for register display
- Integrates with main window dock system  
- Provides context menus and keyboard shortcuts
- Saves/restores state across sessions

Sources: [plugins/ODbgRegisterView/RegisterView.cpp:233-283](), [plugins/ODbgRegisterView/Plugin.cpp:82-122]()

### Tool Plugin Pattern  

The `Assembler` plugin shows how to create standalone tools:

- Provides dialog-based interface (`DialogAssembler`)
- Integrates with external tools (assemblers)
- Modifies debuggee memory through API
- Handles user input validation and error reporting

Sources: [plugins/Assembler/DialogAssembler.cpp:159-288]()

### Analysis Plugin Pattern

The `Analyzer` plugin demonstrates code analysis integration:

- Implements `IAnalyzer` interface for function detection
- Provides progress reporting for long operations
- Maintains analysis cache and invalidation
- Integrates with symbol management system

Sources: [plugins/Analyzer/Analyzer.cpp:364-373](), [plugins/Analyzer/Analyzer.cpp:495-641]()

This architecture provides a flexible foundation for extending edb's capabilities while maintaining clean separation between core functionality and plugin-specific features.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [appveyor.yml](appveyor.yml)
- [pkg/deb/create-deb-qt5.sh](pkg/deb/create-deb-qt5.sh)
- [plugins/CMakeLists.txt](plugins/CMakeLists.txt)
- [plugins/DebuggerCore/CMakeLists.txt](plugins/DebuggerCore/CMakeLists.txt)
- [plugins/ODbgRegisterView/CMakeLists.txt](plugins/ODbgRegisterView/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document covers the continuous integration, testing, build automation, and package creation systems that support development contributions to edb. For information about developing plugins, see [Plugin Development](#8.2). For details about the build system configuration itself, see [Build System](#8.1).

## CI/CD Pipeline

The edb project uses a multi-platform continuous integration setup to ensure code quality and compatibility across different operating systems and architectures.

### Continuous Integration Architecture

```mermaid
graph TB
    subgraph "Source Control"
        GIT["Git Repository<br/>github.com/eteran/edb-debugger"]
        SUBMODULES["Git Submodules<br/>qhexview, gdtoa-desktop"]
    end
    
    subgraph "CI Platforms"
        TRAVIS["Travis CI<br/>Linux builds"]
        APPVEYOR["AppVeyor<br/>Windows builds"]
    end
    
    subgraph "Build Matrix"
        LINUX_GCC["Linux + GCC<br/>Ubuntu Bionic"]
        WIN_VS2017["Windows + VS2017<br/>Qt 5.9 MSVC"]
    end
    
    subgraph "Dependencies"
        LINUX_DEPS["Linux Dependencies<br/>libcapstone-dev, qt5-default<br/>libgraphviz-dev"]
        WIN_DEPS["Windows Dependencies<br/>Capstone SDK, Qt5 MSVC"]
    end
    
    subgraph "Build Outputs"
        LINUX_BIN["Linux Binaries<br/>edb + plugins"]
        WIN_BIN["Windows Binaries<br/>edb.exe + DLLs"]
        DEB_PKG["Debian Packages<br/>edb-debugger-qt5"]
    end
    
    GIT --> TRAVIS
    GIT --> APPVEYOR
    SUBMODULES --> TRAVIS
    SUBMODULES --> APPVEYOR
    
    TRAVIS --> LINUX_GCC
    APPVEYOR --> WIN_VS2017
    
    LINUX_GCC --> LINUX_DEPS
    WIN_VS2017 --> WIN_DEPS
    
    LINUX_DEPS --> LINUX_BIN
    WIN_DEPS --> WIN_BIN
    
    LINUX_BIN --> DEB_PKG
```

**Sources:** [.travis.yml:1-35](), [appveyor.yml:1-36]()

### Travis CI Configuration

The Linux CI pipeline runs on Ubuntu Bionic with GCC compilation:

| Component | Configuration |
|-----------|---------------|
| **OS** | Ubuntu Bionic (dist: bionic) |
| **Compiler** | GCC |
| **Build System** | CMake |
| **Parallelism** | `MAKEFLAGS="-j2"` |

**Build Dependencies:**
- `build-essential` - Essential compilation tools
- `cmake` - Build system
- `libcapstone-dev` - Disassembly engine
- `libgraphviz-dev` - Graph visualization (optional)
- `libqt5svg5-dev` - Qt5 SVG support
- `libqt5xmlpatterns5-dev` - Qt5 XML patterns
- `qt5-default`, `qtbase5-dev` - Qt5 development files

**Sources:** [.travis.yml:7-34]()

### AppVeyor Configuration

The Windows CI pipeline uses Visual Studio 2017 with automated Capstone SDK setup:

| Component | Configuration |
|-----------|---------------|
| **Image** | Visual Studio 2017 |
| **Generator** | Visual Studio 15 2017 Win64 |
| **Qt Version** | 5.9 MSVC 2017 64-bit |
| **Configurations** | Debug, Release |

**Dependency Management:**
- Downloads Capstone 3.0.5-rc2 automatically
- Extracts to `C:\capstone\sdk`
- Copies headers and libraries to expected paths
- Configures CMake with proper SDK paths

**Sources:** [appveyor.yml:3-30]()

## Build Automation

### CMake Build Flow

```mermaid
flowchart TD
    subgraph "Pre-Build Checks"
        SUBMOD_CHECK["Git Submodules Check<br/>qhexview/.git, gdtoa-desktop/.git"]
        COMPILER_CHECK["Compiler Version Check<br/>GCC >= 7.0, C++17 support"]
    end
    
    subgraph "Platform Detection"
        DETECT_OS["DetectOS.cmake<br/>TARGET_PLATFORM_*"]
        DETECT_ARCH["DetectArchitecture.cmake<br/>TARGET_ARCH_*"]
        DETECT_COMPILER["DetectCompiler.cmake<br/>TARGET_COMPILER_*"]
    end
    
    subgraph "Dependency Resolution"
        FIND_CAPSTONE["find_package(Capstone REQUIRED)"]
        FIND_QT5["find_package(Qt5Core)"]
        FIND_GRAPHVIZ["pkg_check_modules(GRAPHVIZ)"]
        FIND_DOUBLE_CONV["check_include_file_cxx(double-conversion)"]
    end
    
    subgraph "Target Configuration"
        CONFIGURE_MAIN["configure_file(version.h.in)"]
        ADD_DEFINITIONS["Architecture/Platform Definitions<br/>EDB_X86_64, EDB_IS_64_BIT"]
        INCLUDE_DIRS["Platform-specific Include Dirs<br/>os/unix/linux, arch/x86-generic"]
    end
    
    subgraph "Build Targets"
        BUILD_SRC["add_subdirectory(src)<br/>Main Application"]
        BUILD_PLUGINS["add_subdirectory(plugins)<br/>Plugin Libraries"]
        BUILD_LIB["add_subdirectory(lib)<br/>External Libraries"]
    end
    
    SUBMOD_CHECK --> COMPILER_CHECK
    COMPILER_CHECK --> DETECT_OS
    DETECT_OS --> DETECT_ARCH
    DETECT_ARCH --> DETECT_COMPILER
    
    DETECT_COMPILER --> FIND_CAPSTONE
    FIND_CAPSTONE --> FIND_QT5
    FIND_QT5 --> FIND_GRAPHVIZ
    FIND_GRAPHVIZ --> FIND_DOUBLE_CONV
    
    FIND_DOUBLE_CONV --> CONFIGURE_MAIN
    CONFIGURE_MAIN --> ADD_DEFINITIONS
    ADD_DEFINITIONS --> INCLUDE_DIRS
    
    INCLUDE_DIRS --> BUILD_SRC
    BUILD_SRC --> BUILD_PLUGINS
    BUILD_PLUGINS --> BUILD_LIB
```

**Sources:** [CMakeLists.txt:1-110]()

### Plugin Build Architecture

The plugin system uses conditional compilation based on platform and architecture detection:

```mermaid
graph TB
    subgraph "Plugin Configuration"
        PLUGIN_CMAKE["plugins/CMakeLists.txt<br/>QT_PLUGIN definition"]
    end
    
    subgraph "Core Plugin"
        DEBUGGER_CORE["DebuggerCore Plugin<br/>Essential debugging backend"]
        DC_PLATFORM["Platform-specific Sources<br/>unix/linux, win32, unix/freebsd"]
        DC_ARCH["Architecture-specific Sources<br/>arch/x86-generic, arch/arm-generic"]
    end
    
    subgraph "UI Plugins"
        ODBG_REG["ODbgRegisterView<br/>Register display plugin"]
        ANALYZER["Analyzer Plugin<br/>Code analysis"]
        OTHER_PLUGINS["25+ Additional Plugins<br/>ROPTool, References, etc."]
    end
    
    subgraph "Conditional Builds"
        X86_ONLY["x86-only Plugins<br/>HardwareBreakpoints"]
        LINUX_ONLY["Linux-only Plugins<br/>HeapAnalyzer"]
    end
    
    PLUGIN_CMAKE --> DEBUGGER_CORE
    PLUGIN_CMAKE --> ODBG_REG
    PLUGIN_CMAKE --> ANALYZER
    PLUGIN_CMAKE --> OTHER_PLUGINS
    
    DEBUGGER_CORE --> DC_PLATFORM
    DEBUGGER_CORE --> DC_ARCH
    
    PLUGIN_CMAKE --> X86_ONLY
    PLUGIN_CMAKE --> LINUX_ONLY
```

**Sources:** [plugins/CMakeLists.txt:1-33](), [plugins/DebuggerCore/CMakeLists.txt:1-176](), [plugins/ODbgRegisterView/CMakeLists.txt:1-101]()

## Testing Infrastructure

### Build Testing Matrix

| Test Type | Platform | Architecture | Compiler | Status |
|-----------|----------|--------------|----------|---------|
| **Integration** | Linux | x86_64 | GCC | [![Build Status](https://github.com/eteran/edb-debugger/actions/workflows/build.yaml/badge.svg?branch=master)](https://github.com/eteran/edb-debugger/actions/workflows/build.yaml) |
| **Integration** | Windows | x86_64 | MSVC 2017 | [![Build status](https://ci.appveyor.com/api/projects/status/91jfbbyg075wk96q?svg=true)](https://ci.appveyor.com/project/eteran/edb-debugger) |

### Test Execution

The CMake configuration includes test infrastructure through `enable_testing()`, though specific test implementations are handled by individual components.

**Sources:** [CMakeLists.txt:4](), [src/CMakeLists.txt:314]()

## Package Creation

### Debian Package Generation

The project includes automated Debian package creation through a shell script that builds, installs, and packages edb:

```mermaid
flowchart LR
    subgraph "Package Build Process"
        TEMP_DIR["mktemp -d<br/>Temporary build directory"]
        CMAKE_BUILD["cmake + make -j8<br/>Compile from source"]
        INSTALL_TEMP["make DESTDIR=deb install<br/>Install to temp directory"]
    end
    
    subgraph "Package Metadata"
        DETECT_ARCH["uname -m detection<br/>amd64 vs i386"]
        VERSION_EXTRACT["edb --dump-version<br/>Extract version string"]
        CALC_SIZE["du -b -s calculation<br/>Installed package size"]
    end
    
    subgraph "Debian Control"
        GEN_CONTROL["Generate DEBIAN/control<br/>Package metadata"]
        GEN_MD5["find + md5sum<br/>Generate md5sums file"]
        BUILD_DEB["dpkg-deb -b<br/>Create .deb package"]
    end
    
    TEMP_DIR --> CMAKE_BUILD
    CMAKE_BUILD --> INSTALL_TEMP
    
    INSTALL_TEMP --> DETECT_ARCH
    DETECT_ARCH --> VERSION_EXTRACT
    VERSION_EXTRACT --> CALC_SIZE
    
    CALC_SIZE --> GEN_CONTROL
    GEN_CONTROL --> GEN_MD5
    GEN_MD5 --> BUILD_DEB
```

**Package Dependencies:**
- `libqt5core5a (>= 5.0.0)` - Qt5 Core runtime
- `libqt5gui5 (>= 5.0.0)` - Qt5 GUI runtime  
- `libcapstone3` - Capstone disassembly engine

**Sources:** [pkg/deb/create-deb-qt5.sh:1-64]()

## Contribution Workflow

### Prerequisites

Before contributing, ensure your development environment includes:

1. **Git Submodules**: Clone with `--recursive` flag or run `git submodule update --init --recursive`
2. **Dependencies**: Install platform-specific dependencies as documented in [README.md:36-44]()
3. **Compiler**: GCC 7.0+ or equivalent C++17 support
4. **CMake**: Version 3.15 or newer

### Development Process

1. **Fork and Clone**: Fork the repository and clone with submodules
2. **Branch**: Create feature branches from `master`
3. **Build**: Use CMake out-of-source builds in `build/` directory
4. **Test**: Ensure builds pass on both Linux and Windows platforms
5. **Submit**: Create pull requests with clear descriptions

### Quality Assurance

All contributions are automatically tested through the CI pipeline, which verifies:
- Compilation on Linux (GCC) and Windows (MSVC)
- Plugin loading and basic functionality
- Package creation for distribution

**Sources:** [README.md:23-31](), [.travis.yml:14-18](), [appveyor.yml:25-34]()