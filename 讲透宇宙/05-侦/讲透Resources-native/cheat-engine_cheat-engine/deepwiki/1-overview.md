<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cheat Engine/Assemblerunit.pas](Cheat Engine/Assemblerunit.pas)
- [Cheat Engine/CEFuncProc.pas](Cheat Engine/CEFuncProc.pas)
- [Cheat Engine/HotKeys.lfm](Cheat Engine/HotKeys.lfm)
- [Cheat Engine/HotKeys.lrt](Cheat Engine/HotKeys.lrt)
- [Cheat Engine/HotKeys.pas](Cheat Engine/HotKeys.pas)
- [Cheat Engine/LuaCaller.pas](Cheat Engine/LuaCaller.pas)
- [Cheat Engine/LuaDisassembler.pas](Cheat Engine/LuaDisassembler.pas)
- [Cheat Engine/LuaHandler.pas](Cheat Engine/LuaHandler.pas)
- [Cheat Engine/MainUnit.lfm](Cheat Engine/MainUnit.lfm)
- [Cheat Engine/MainUnit.pas](Cheat Engine/MainUnit.pas)
- [Cheat Engine/MainUnit2.pas](Cheat Engine/MainUnit2.pas)
- [Cheat Engine/MemoryBrowserFormUnit.lfm](Cheat Engine/MemoryBrowserFormUnit.lfm)
- [Cheat Engine/MemoryBrowserFormUnit.pas](Cheat Engine/MemoryBrowserFormUnit.pas)
- [Cheat Engine/MemoryRecordUnit.pas](Cheat Engine/MemoryRecordUnit.pas)
- [Cheat Engine/MonoDataCollector/MonoDataCollector/MonoDataCollector.vcproj](Cheat Engine/MonoDataCollector/MonoDataCollector/MonoDataCollector.vcproj)
- [Cheat Engine/MonoDataCollector/MonoDataCollector/MonoDataCollector.vcxproj](Cheat Engine/MonoDataCollector/MonoDataCollector/MonoDataCollector.vcxproj)
- [Cheat Engine/MonoDataCollector/MonoDataCollector/MonoDataCollector.vcxproj.filters](Cheat Engine/MonoDataCollector/MonoDataCollector/MonoDataCollector.vcxproj.filters)
- [Cheat Engine/MonoDataCollector/MonoDataCollector/PipeServer.cpp](Cheat Engine/MonoDataCollector/MonoDataCollector/PipeServer.cpp)
- [Cheat Engine/MonoDataCollector/MonoDataCollector/PipeServer.h](Cheat Engine/MonoDataCollector/MonoDataCollector/PipeServer.h)
- [Cheat Engine/OpenSave.pas](Cheat Engine/OpenSave.pas)
- [Cheat Engine/PointerscannerSettingsFrm.lfm](Cheat Engine/PointerscannerSettingsFrm.lfm)
- [Cheat Engine/PointerscannerSettingsFrm.pas](Cheat Engine/PointerscannerSettingsFrm.pas)
- [Cheat Engine/PointerscanresultReader.pas](Cheat Engine/PointerscanresultReader.pas)
- [Cheat Engine/StructuresFrm2.lfm](Cheat Engine/StructuresFrm2.lfm)
- [Cheat Engine/StructuresFrm2.lrt](Cheat Engine/StructuresFrm2.lrt)
- [Cheat Engine/StructuresFrm2.pas](Cheat Engine/StructuresFrm2.pas)
- [Cheat Engine/Structuresfrm.lfm](Cheat Engine/Structuresfrm.lfm)
- [Cheat Engine/Structuresfrm.pas](Cheat Engine/Structuresfrm.pas)
- [Cheat Engine/addresslist.pas](Cheat Engine/addresslist.pas)
- [Cheat Engine/autoassembler.pas](Cheat Engine/autoassembler.pas)
- [Cheat Engine/bin/autorun/dotnetinfo.lua](Cheat Engine/bin/autorun/dotnetinfo.lua)
- [Cheat Engine/bin/autorun/forms/MonoDataCollector.frm](Cheat Engine/bin/autorun/forms/MonoDataCollector.frm)
- [Cheat Engine/bin/autorun/monoscript.lua](Cheat Engine/bin/autorun/monoscript.lua)
- [Cheat Engine/bin/celua.txt](Cheat Engine/bin/celua.txt)
- [Cheat Engine/bin/main.lua](Cheat Engine/bin/main.lua)
- [Cheat Engine/cheatengine.lpi](Cheat Engine/cheatengine.lpi)
- [Cheat Engine/cheatengine.lpr](Cheat Engine/cheatengine.lpr)
- [Cheat Engine/disassembler.pas](Cheat Engine/disassembler.pas)
- [Cheat Engine/disassemblerviewlinesunit.pas](Cheat Engine/disassemblerviewlinesunit.pas)
- [Cheat Engine/disassemblerviewunit.pas](Cheat Engine/disassemblerviewunit.pas)
- [Cheat Engine/docs/todo.txt](Cheat Engine/docs/todo.txt)
- [Cheat Engine/formAddressChangeUnit.lfm](Cheat Engine/formAddressChangeUnit.lfm)
- [Cheat Engine/formAddressChangeUnit.pas](Cheat Engine/formAddressChangeUnit.pas)
- [Cheat Engine/formsettingsunit.lfm](Cheat Engine/formsettingsunit.lfm)
- [Cheat Engine/formsettingsunit.lrt](Cheat Engine/formsettingsunit.lrt)
- [Cheat Engine/formsettingsunit.pas](Cheat Engine/formsettingsunit.pas)
- [Cheat Engine/foundlisthelper.pas](Cheat Engine/foundlisthelper.pas)
- [Cheat Engine/frmMemviewPreferencesUnit.lfm](Cheat Engine/frmMemviewPreferencesUnit.lfm)
- [Cheat Engine/frmMemviewPreferencesUnit.lrt](Cheat Engine/frmMemviewPreferencesUnit.lrt)
- [Cheat Engine/frmMemviewPreferencesUnit.pas](Cheat Engine/frmMemviewPreferencesUnit.pas)
- [Cheat Engine/frmRescanPointerUnit.lfm](Cheat Engine/frmRescanPointerUnit.lfm)
- [Cheat Engine/frmRescanPointerUnit.lrt](Cheat Engine/frmRescanPointerUnit.lrt)
- [Cheat Engine/frmRescanPointerUnit.pas](Cheat Engine/frmRescanPointerUnit.pas)
- [Cheat Engine/frmStructures2ElementInfoUnit.lfm](Cheat Engine/frmStructures2ElementInfoUnit.lfm)
- [Cheat Engine/frmStructures2ElementInfoUnit.lrt](Cheat Engine/frmStructures2ElementInfoUnit.lrt)
- [Cheat Engine/frmStructures2ElementInfoUnit.pas](Cheat Engine/frmStructures2ElementInfoUnit.pas)
- [Cheat Engine/frmautoinjectunit.lfm](Cheat Engine/frmautoinjectunit.lfm)
- [Cheat Engine/frmautoinjectunit.lrt](Cheat Engine/frmautoinjectunit.lrt)
- [Cheat Engine/frmautoinjectunit.pas](Cheat Engine/frmautoinjectunit.pas)
- [Cheat Engine/frmstructuresconfigunit.lfm](Cheat Engine/frmstructuresconfigunit.lfm)
- [Cheat Engine/frmstructuresconfigunit.lrt](Cheat Engine/frmstructuresconfigunit.lrt)
- [Cheat Engine/frmstructuresconfigunit.pas](Cheat Engine/frmstructuresconfigunit.pas)
- [Cheat Engine/hexviewunit.pas](Cheat Engine/hexviewunit.pas)
- [Cheat Engine/hotkeyhandler.pas](Cheat Engine/hotkeyhandler.pas)
- [Cheat Engine/lastdisassembledata.pas](Cheat Engine/lastdisassembledata.pas)
- [Cheat Engine/luaclient/testapp/luaclienttest.lpi](Cheat Engine/luaclient/testapp/luaclienttest.lpi)
- [Cheat Engine/luaclient/testapp/luaclienttest.lps](Cheat Engine/luaclient/testapp/luaclienttest.lps)
- [Cheat Engine/luapipe.pas](Cheat Engine/luapipe.pas)
- [Cheat Engine/luapipeclient.pas](Cheat Engine/luapipeclient.pas)
- [Cheat Engine/luapipeserver.pas](Cheat Engine/luapipeserver.pas)
- [Cheat Engine/luasymbollisthandler.pas](Cheat Engine/luasymbollisthandler.pas)
- [Cheat Engine/memscan.pas](Cheat Engine/memscan.pas)
- [Cheat Engine/pointerscancontroller.pas](Cheat Engine/pointerscancontroller.pas)
- [Cheat Engine/pointerscannerfrm.lfm](Cheat Engine/pointerscannerfrm.lfm)
- [Cheat Engine/pointerscannerfrm.pas](Cheat Engine/pointerscannerfrm.pas)
- [Cheat Engine/pointerscanworker.pas](Cheat Engine/pointerscanworker.pas)
- [Cheat Engine/pointervaluelist.pas](Cheat Engine/pointervaluelist.pas)
- [Cheat Engine/release/readme.txt](Cheat Engine/release/readme.txt)
- [Cheat Engine/symbolhandler.pas](Cheat Engine/symbolhandler.pas)
- [Cheat Engine/symbolhandlerstructs.pas](Cheat Engine/symbolhandlerstructs.pas)
- [Cheat Engine/symbollisthandler.pas](Cheat Engine/symbollisthandler.pas)

</details>



Cheat Engine is a comprehensive memory manipulation and reverse engineering toolkit that provides debugging capabilities, memory scanning, disassembly, and scripting functionality for analyzing and modifying running processes. This document provides a high-level overview of Cheat Engine's architecture, core subsystems, and how they interact to provide its extensive feature set.

For detailed information about specific subsystems, see [Architecture](#1.1) for the overall system design, [Memory System](#2) for memory manipulation features, [Scanning System](#3) for memory and pointer scanning, [Debugging System](#4) for debugging capabilities, [Scripting System](#5) for Lua integration and extensibility, and [Advanced Features](#6) for platform-specific and remote debugging features.

## System Purpose and Scope

Cheat Engine serves as a multi-layered platform for memory analysis and manipulation, supporting both interactive GUI-based workflows and automated scripting scenarios. The system bridges user-friendly interfaces with low-level system access, enabling everything from simple value modification to complex reverse engineering tasks.

The architecture supports multiple execution environments including native Windows/Mac processes, .NET/Mono applications, Java applications, and remote debugging scenarios through network protocols. The system is designed for extensibility through Lua scripting and plugin architectures.

## Overall Architecture

Cheat Engine follows a layered architecture pattern with clear separation between user interface, core engine functionality, runtime integration, and low-level system access:

### System Layer Overview

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI["TMainForm<br/>(MainUnit.pas)"] 
        MB["TMemoryBrowser<br/>(MemoryBrowserFormUnit.pas)"]
        PS["Tfrmpointerscanner<br/>(pointerscannerfrm.pas)"]
        SD["TfrmStructures2<br/>(StructuresFrm2.pas)"]
    end
    
    subgraph "Core Engine Layer"
        LUA["TLuaHandler<br/>(LuaHandler.pas)"]
        DIS["TDisassembler<br/>(disassembler.pas)"] 
        SYM["TSymHandler<br/>(symbolhandler.pas)"]
        MEM["TMemscan<br/>(memscan.pas)"]
        ASM["Auto Assembler<br/>(autoassembler.pas)"]
    end
    
    subgraph "Process Interface Layer"
        AL["TAddressList<br/>(addresslist.pas)"]
        MR["TMemoryRecord<br/>(MemoryRecordUnit.pas)"]
        CEF["CEFuncProc<br/>(CEFuncProc.pas)"]
    end
    
    subgraph "System Access Layer"
        PKH["ProcessHandlerUnit<br/>(ProcessHandlerUnit.pas)"]
        NKH["NewKernelHandler<br/>(NewKernelHandler.pas)"]
    end
    
    UI --> LUA
    UI --> DIS
    UI --> SYM
    MB --> MEM
    PS --> AL
    SD --> MR
    
    LUA --> CEF
    DIS --> SYM
    MEM --> AL
    ASM --> CEF
    
    AL --> PKH
    MR --> PKH
    CEF --> NKH
    
    PKH --> NKH
```

Sources: [cheatengine.lpr:1-200](), [MainUnit.pas:1-100](), [LuaHandler.pas:1-200](), [MemoryBrowserFormUnit.pas:1-50]()

### Core Subsystem Integration

```mermaid
graph LR
    subgraph "Memory Analysis"
        MS["TMemscan"]
        FL["TFoundList"]
        PVL["TPointerValueList"]
    end
    
    subgraph "Symbol Management"
        SH["TSymHandler"]
        SL["TSymbolListHandler"] 
        SLS["TSymbolLoaderThread"]
    end
    
    subgraph "Code Analysis"
        DIS["TDisassembler"]
        ASS["TAssembler"]
        AA["autoassemble()"]
    end
    
    subgraph "Runtime Integration"
        MDC["MonoDataCollector"]
        NET[".NET Pipe"]
        JAVA["Java Agent"]
    end
    
    MS --> FL
    FL --> PVL
    SH --> SL
    SH --> SLS
    DIS --> SH
    ASS --> SH
    AA --> ASS
    
    MDC --> NET
    NET --> SH
    JAVA --> SH
```

Sources: [memscan.pas:40-100](), [symbolhandler.pas:1-100](), [disassembler.pas:1-100](), [autoassembler.pas:1-100]()

## Core Engine Components

### Lua Scripting Engine

The `TLuaHandler` class serves as the central integration point for Lua scripting functionality. It manages Lua state creation, script execution, and provides extensive APIs for interacting with Cheat Engine's core features.

Key components:
- `_LuaVM`: Global Lua state for thread management
- `Thread_LuaVM`: Thread-local Lua states for safe concurrent execution
- Extensive Lua API bindings for memory manipulation, debugging, and UI interaction

The Lua engine supports both synchronous and asynchronous script execution, with thread-safe mechanisms for cross-thread communication.

Sources: [LuaHandler.pas:42-50](), [LuaHandler.pas:188-214]()

### Memory Scanning System

The `TMemscan` class provides comprehensive memory scanning capabilities with support for multiple scan types, custom comparison routines, and multi-threaded scanning.

Core scanning functionality includes:
- First scan operations for discovering initial memory locations
- Next scan operations for filtering based on value changes
- Custom scan types through Lua formulas and group scan commands
- Undo/redo functionality for scan operations

Sources: [memscan.pas:40-150]()

### Disassembly and Assembly

The disassembly system consists of multiple components:
- `TDisassembler`: Core disassembly engine with x86/x64 and ARM support
- Assembly engine: Machine code generation from assembly mnemonics
- Auto assembler: High-level scripting language for code generation and injection

The system supports syntax highlighting, symbol resolution, and context-aware disassembly based on the target process architecture.

Sources: [disassembler.pas:65-198](), [Assemblerunit.pas:1-50](), [autoassembler.pas:1-50]()

### Symbol Handling

The `TSymHandler` class manages symbol resolution and debugging information:
- `TSymbolloaderthread`: Background symbol loading from PDB files, exports, and debug info
- Module enumeration and symbol database management
- Integration with external symbol sources and custom symbol definitions

Sources: [symbolhandler.pas:216-304]()

## Data Flow Architecture

### Memory Manipulation Pipeline

```mermaid
flowchart TD
    Target["Target Process"] --> Attach["Process Attachment"]
    Attach --> Scan["Memory Scanning<br/>(TMemscan)"]
    Scan --> Results["Found Results<br/>(TFoundList)"]
    Results --> Records["Memory Records<br/>(TMemoryRecord)"]
    Records --> Monitor["Value Monitoring<br/>& Freezing"]
    
    Records --> UI["Address List UI<br/>(TAddressList)"]
    UI --> User["User Interaction"]
    
    User --> Modify["Value Modification"]
    Modify --> Write["Memory Write<br/>(writeBytes/writeInteger)"]
    Write --> Target
    
    Monitor --> Freeze["Freeze Thread<br/>(TFreezeThread)"]
    Freeze --> Write
```

Sources: [memscan.pas:100-200](), [MemoryRecordUnit.pas:1-100](), [addresslist.pas:1-50]()

### Debugging Event Flow

```mermaid
flowchart LR
    Process["Target Process"] --> Events["Debug Events"]
    Events --> Handler["Debug Event Handler"]
    Handler --> BP["Breakpoint Processing"]
    Handler --> Trace["Trace Processing"] 
    Handler --> Exception["Exception Handling"]
    
    BP --> Context["Context Manipulation"]
    Trace --> Log["Trace Logging"]
    Exception --> Filter["Exception Filtering"]
    
    Context --> LuaHook["Lua Breakpoint Hooks<br/>(LUA_onBreakpoint)"]
    Log --> Analysis["Code Analysis"]
    Filter --> Continue["Continue Execution"]
    
    LuaHook --> Script["User Scripts"]
    Analysis --> UI["Memory Browser<br/>(TMemoryBrowser)"]
```

Sources: [LuaHandler.pas:922-962](), [MemoryBrowserFormUnit.pas:30-100]()

## Extension and Integration Points

### Plugin Architecture

Cheat Engine provides a plugin system allowing external modules to extend functionality:
- Plugin loading and initialization through `plugin.pas`
- Export functions for plugins to access CE's core functionality
- Event-driven plugin communication

### Lua API Integration

The Lua integration provides extensive APIs for:
- Memory manipulation (`readBytes`, `writeBytes`, `readInteger`, etc.)
- Process control and debugging
- UI creation and manipulation
- Custom scan types and analysis routines

### Runtime Integration Points

Support for multiple runtime environments:
- **Mono/.NET**: `MonoDataCollector` provides access to managed object inspection
- **Java**: JVMTI-based agent for Java application analysis  
- **Native**: Direct process memory and debugging API access

Sources: [bin/autorun/monoscript.lua:1-100](), [LuaHandler.pas:500-600]()

### Network Protocol Support

Remote debugging capabilities through `ceserver` protocol:
- Network-based memory access and debugging
- Distributed scanning support for pointer analysis
- Cross-platform debugging support

The architecture is designed for both local analysis and remote debugging scenarios, with consistent APIs across different access methods.

Sources: [cheatengine.lpi:35-50](), [MainUnit.pas:1-50](), [pointerscancontroller.pas:1-100]()

---

