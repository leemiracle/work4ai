# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Plugins/Sources/scyllatoimprectree.rar](Plugins/Sources/scyllatoimprectree.rar)
- [README.md](README.md)
- [Scylla/Scylla.h](Scylla/Scylla.h)
- [Scylla/main.cpp](Scylla/main.cpp)

</details>



This document provides a high-level introduction to Scylla, explaining its purpose as an imports reconstruction tool, key features, and overall system architecture. For detailed information about specific subsystems, see [Getting Started](#2), [Core Architecture](#3), [Process Analysis](#5), [Import Address Table Management](#6), and [PE File Operations](#7).

## Purpose and Scope

Scylla is a sophisticated reverse engineering tool designed specifically for reconstructing import tables in Windows Portable Executable (PE) files. This overview covers the tool's fundamental purpose, key capabilities, architectural design, and how its major components work together to analyze processes and rebuild import address tables.

## What is Scylla

Scylla is an imports reconstruction tool that addresses limitations found in earlier tools like ImpREC and CHimpREC. It specializes in analyzing running processes to discover their Import Address Tables (IATs) and rebuilding clean import tables for dumped executable files.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Architecture Support** | Native x64 and x86 support |
| **Unicode Support** | Full Unicode compatibility for international systems |
| **Dual Operation Modes** | Functions as both standalone GUI application and embeddable DLL |
| **Plugin System** | Extensible through native Scylla plugins and legacy ImpREC plugin compatibility |
| **Advanced IAT Analysis** | Multiple algorithms for IAT discovery and reference scanning |
| **Process Memory Analysis** | Comprehensive process enumeration and memory access capabilities |

**Sources:** [README.md:1-18](), [Scylla/Scylla.h:8-15]()

## System Architecture Overview

### Application Structure

```mermaid
graph TB
    subgraph "Application Entry Points"
        main["main.cpp<br/>_tWinMain()"]
        dll["main.cpp<br/>DllMain()"]
    end
    
    subgraph "Core Orchestration"
        scylla["Scylla<br/>Global State Manager"]
        config["ConfigurationHolder<br/>Settings"]
        logger["Logger Systems<br/>debugLog & windowLog"]
    end
    
    subgraph "User Interface Layer"
        maingui["MainGui<br/>Primary Application Window"]
        dialogs["Secondary Dialogs<br/>OptionsGui, PickDllGui, etc."]
    end
    
    subgraph "Process Analysis Engine"
        processaccess["ProcessAccessHelp<br/>Memory & Process Operations"]
        apireader["ApiReader<br/>Module & API Resolution"]
        processlister["ProcessLister<br/>Process Enumeration"]
    end
    
    subgraph "Import Management Core"
        importshandling["ImportsHandling<br/>Import Tree Management"]
        iatsearch["IATSearch<br/>IAT Discovery Algorithms"]
        iatrefscan["IATReferenceScan<br/>Code Reference Analysis"]
    end
    
    subgraph "PE File Operations"
        peparser["PeParser<br/>PE File Reading/Writing"]
        importrebuilder["ImportRebuilder<br/>IAT Reconstruction"]
    end
    
    main --> scylla
    dll --> scylla
    scylla --> maingui
    scylla --> config
    scylla --> logger
    scylla --> processlister
    
    maingui --> processaccess
    maingui --> importshandling
    maingui --> iatsearch
    maingui --> peparser
    maingui --> importrebuilder
    
    importshandling --> iatrefscan
    iatsearch --> processaccess
    apireader --> processaccess
    iatrefscan --> apireader
    importrebuilder --> peparser
```

**Sources:** [main.cpp:21-63](), [Scylla/Scylla.h:17-35]()

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Input Sources"
        targetproc["Target Process Selection"]
        configfile["Configuration Files"]
        xmlimport["XML Import Tree"]
    end
    
    subgraph "Process Analysis Phase"
        processlist["ProcessLister<br/>EnumerateProcesses()"]
        processaccess["ProcessAccessHelp<br/>OpenProcessHandle()"]
        moduleread["ApiReader<br/>readAndParseModule()"]
    end
    
    subgraph "IAT Discovery Phase"
        iatsearch["IATSearch<br/>scanForIat()"]
        iatfind["IAT Location Discovery"]
        iatvalid["IAT Validation"]
    end
    
    subgraph "Import Resolution Phase"
        importshandle["ImportsHandling<br/>addFunction()"]
        apiresolve["API Resolution"]
        importtree["Import Tree Construction"]
    end
    
    subgraph "Analysis & Editing Phase"
        treeedit["User Import Tree Editing"]
        iatrefscan["IATReferenceScan<br/>scanDirectImports()"]
        validation["Import Validation"]
    end
    
    subgraph "Output Generation Phase"
        peparser["PeParser<br/>dumpProcess()"]
        importrebuild["ImportRebuilder<br/>rebuildImportTable()"]
        xmlexport["TreeImportExport<br/>XML Save"]
    end
    
    targetproc --> processlist
    processlist --> processaccess
    processaccess --> moduleread
    processaccess --> iatsearch
    
    iatsearch --> iatfind
    iatfind --> iatvalid
    iatvalid --> importshandle
    moduleread --> apiresolve
    apiresolve --> importshandle
    importshandle --> importtree
    
    importtree --> treeedit
    treeedit --> iatrefscan
    iatrefscan --> validation
    
    validation --> peparser
    validation --> importrebuild
    validation --> xmlexport
    
    configfile --> processaccess
    xmlimport --> importshandle
```

**Sources:** [Scylla/Scylla.h:1-35](), [main.cpp:28-70]()

## Operating Modes

Scylla operates in two distinct modes, each initialized differently:

### GUI Application Mode
- **Entry Point:** `_tWinMain()` in [main.cpp:21-26]()
- **Initialization:** `Scylla::initAsGuiApp()` in [main.cpp:34]()
- **Primary Interface:** `MainGui` class provides full interactive functionality
- **Exception Handling:** Global exception handler for crash reporting

### DLL Mode  
- **Entry Point:** `DllMain()` in [main.cpp:73-99]()
- **Initialization:** `Scylla::initAsDll()` in [main.cpp:69]()
- **Usage:** Embedded in other applications through exported functions
- **Interface:** Programmatic API access without GUI components

**Sources:** [main.cpp:21-99]()

## Core Components

### Global State Management
The `Scylla` class serves as the central orchestrator, managing:
- **Static Members:** `config`, `plugins`, `processLister`, `debugLog`, `windowLog`
- **Initialization:** Different initialization paths for GUI vs DLL modes
- **Lifetime Management:** Global state accessible throughout the application

### Process Interaction Layer
- **ProcessAccessHelp:** Low-level process memory access and manipulation
- **ProcessLister:** Enumeration and management of system processes  
- **ApiReader:** Module discovery and API resolution from process memory

### Import Analysis System
- **ImportsHandling:** Central import tree data structure and operations
- **IATSearch:** Multiple algorithms for locating Import Address Tables
- **IATReferenceScan:** Analysis of code references to IAT entries

### File Operations
- **PeParser:** Portable Executable file parsing and memory dumping
- **ImportRebuilder:** Reconstruction of import tables in PE files
- **TreeImportExport:** XML serialization for import tree persistence

**Sources:** [Scylla/Scylla.h:17-35]()

## Plugin Architecture

Scylla features an extensible plugin system supporting:

- **Native Scylla Plugins:** Modern plugin interface with full feature access
- **Legacy ImpREC Plugins:** Backward compatibility with existing ImpREC plugins
- **DLL Injection:** Plugin execution within target process context
- **Inter-Process Communication:** Shared memory communication for plugin data exchange

For detailed plugin development information, see [Plugin System](#8).

**Sources:** [README.md:38-41](), [Scylla/Scylla.h:25]()

## Configuration and Extensibility

The system provides comprehensive configuration management through:
- **ConfigurationHolder:** Centralized settings management
- **XML Import/Export:** Persistent storage of import tree configurations  
- **User Preferences:** Customizable analysis and reconstruction options
- **Keyboard Shortcuts:** Efficient operation through hotkey support

For configuration details, see [Configuration and Persistence](#10).

**Sources:** [README.md:43-54](), [Scylla/Scylla.h:24]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Plugins/Sources/scyllatoimprectree.rar](Plugins/Sources/scyllatoimprectree.rar)
- [README.md](README.md)
- [Scylla.sln](Scylla.sln)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)
- [Scylla/main.cpp](Scylla/main.cpp)
- [tinyxml/tinyxml.vcxproj](tinyxml/tinyxml.vcxproj)
- [tinyxml/tinyxml.vcxproj.filters](tinyxml/tinyxml.vcxproj.filters)
- [tinyxml/tinyxml.vcxproj.user](tinyxml/tinyxml.vcxproj.user)

</details>



This document provides essential information for building, configuring, and using Scylla for the first time. It covers the build process, operating modes, basic usage patterns, and project structure. For detailed information about specific subsystems, refer to the Core Architecture documentation ([3](#3)).

## Prerequisites and Building

Scylla is designed as a Windows-native application built with Visual Studio. The solution supports both x86 and x64 architectures with Debug and Release configurations.

### Build Requirements

| Component | Purpose | Location |
|-----------|---------|----------|
| Visual Studio 2010+ | Primary build environment | Solution file at root |
| WTL (Windows Template Library) | GUI framework | `WTL\Include` directory |
| diStorm3 | Disassembly engine | `diStorm` project |
| TinyXML | XML processing | `tinyxml` project |

### Build Process

The solution uses a dependency-based build system where the main `Scylla` project depends on two static libraries:

```mermaid
graph TD
    ScyllaSln["Scylla.sln"] --> ScyllaProj["Scylla Project"]
    ScyllaSln --> DiStormProj["diStorm Project"]
    ScyllaSln --> TinyXMLProj["tinyxml Project"]
    
    ScyllaProj --> DiStormLib["diStorm.lib"]
    ScyllaProj --> TinyXMLLib["tinyxml.lib"]
    
    DiStormProj --> DiStormLib
    TinyXMLProj --> TinyXMLLib
    
    ScyllaProj --> ScyllaExe["Scylla.exe"]
    ScyllaProj --> ScyllaDll["Scylla.dll"]
```

**Build Configuration Targets:**

1. **Debug|Win32** - 32-bit debug build with debug symbols
2. **Release|Win32** - 32-bit optimized build  
3. **Debug|x64** - 64-bit debug build with debug symbols
4. **Release|x64** - 64-bit optimized build

The build system automatically handles library dependencies and generates both executable and DLL outputs in the appropriate platform directories.

Sources: [Scylla.sln:1-52](), [Scylla/Scylla.vcxproj:1-266](), [tinyxml/tinyxml.vcxproj:1-166]()

## Understanding Scylla's Operating Modes

Scylla operates in two distinct modes determined at build-time through project configuration:

### Application Entry Points and Initialization

```mermaid
graph TD
    WinMain["_tWinMain()"] --> AddExceptionHandler["AddExceptionHandler()"]
    AddExceptionHandler --> InitializeGui["InitializeGui()"]
    
    DllMain["DllMain()"] --> DLL_PROCESS_ATTACH["DLL_PROCESS_ATTACH"]
    DLL_PROCESS_ATTACH --> AddExceptionHandlerDll["AddExceptionHandler()"]
    AddExceptionHandlerDll --> InitializeDll["InitializeDll()"]
    
    InitializeGui --> CoInitialize["CoInitialize()"]
    CoInitialize --> AtlInitCommonControls["AtlInitCommonControls()"]
    AtlInitCommonControls --> ScyllaInitAsGuiApp["Scylla::initAsGuiApp()"]
    ScyllaInitAsGuiApp --> MainGuiCreate["MainGui::Create()"]
    
    InitializeDll --> ScyllaInitAsDll["Scylla::initAsDll()"]
    ScyllaInitAsDll --> SetDllMode["IsDllMode = true"]
```

### GUI Application Mode

When built as an executable (`ConfigurationType=Application`), Scylla operates as a standalone Windows application:

- **Entry Point**: `_tWinMain()` function in [main.cpp:21-26]()
- **Initialization**: Calls `InitializeGui()` which sets up COM, ATL controls, and creates the main window
- **User Interface**: Full-featured GUI with process selection, import analysis, and reconstruction tools
- **Global State**: Sets `IsDllMode = false` and initializes `pMainGui` pointer

### DLL Library Mode  

When built as a dynamic library (`ConfigurationType=DynamicLibrary`), Scylla provides programmatic access:

- **Entry Point**: `DllMain()` function handles `DLL_PROCESS_ATTACH` 
- **Initialization**: Calls `InitializeDll()` which sets module handle and DLL mode flag
- **API Surface**: Exports functions for programmatic import reconstruction (see [DLL Export Interface](#9))
- **Global State**: Sets `IsDllMode = true` and stores `hDllModule` handle

Sources: [main.cpp:21-99](), [Scylla/Scylla.vcxproj:27-49]()

## Basic Usage Workflow

### GUI Application Workflow

The typical workflow for using Scylla as a GUI application follows this pattern:

```mermaid
flowchart TD
    Start["Launch Scylla.exe"] --> SelectProcess["Select Target Process"]
    SelectProcess --> AttachProcess["Attach to Process Memory"]
    
    AttachProcess --> SetOEP["Set Original Entry Point"]
    SetOEP --> IATSearch["IAT Auto Search (Ctrl+I)"]
    
    IATSearch --> GetImports["Get Imports (Ctrl+G)"]
    GetImports --> ValidateTree["Validate Import Tree"]
    
    ValidateTree --> ChooseOutput{Choose Output}
    ChooseOutput --> DumpProcess["Dump Process (Ctrl+D)"]
    ChooseOutput --> FixDump["Fix Dump (Ctrl+F)"]
    ChooseOutput --> SaveTree["Save Tree (Ctrl+S)"]
    ChooseOutput --> LoadTree["Load Tree (Ctrl+O)"]
    
    DumpProcess --> PEFile["Reconstructed PE File"]
    FixDump --> FixedPE["Fixed PE File"]
    SaveTree --> XMLFile["Import Tree XML"]
    LoadTree --> ValidateTree
```

### Key User Actions and Keyboard Shortcuts

The application provides extensive keyboard shortcuts for efficient operation:

| Shortcut | Action | Function |
|----------|--------|----------|
| `Ctrl+I` | IAT Autosearch | Automatically locate Import Address Table |
| `Ctrl+G` | Get Imports | Resolve and populate import tree |
| `Ctrl+D` | Dump Process | Extract process memory to PE file |
| `Ctrl+F` | Fix Dump | Repair extracted PE file |
| `Ctrl+R` | PE Rebuild | Reconstruct PE with new import table |
| `Ctrl+S` | Save Tree | Export import tree to XML |
| `Ctrl+O` | Load Tree | Import tree from XML |
| `Ctrl+T` | Autotrace | Plugin-based automatic analysis |

Sources: [README.md:43-54]()

## Project Structure and Dependencies

### Solution Architecture

The Scylla solution is organized into three main projects with clear separation of concerns:

```mermaid
graph TB
    subgraph "Solution Components"
        MainProject["Scylla Project<br/>(Main Application)"]
        DiStormProject["diStorm Project<br/>(Disassembly Engine)"]
        TinyXMLProject["tinyxml Project<br/>(XML Processing)"]
    end
    
    subgraph "Build Outputs"
        ScyllaExe["Scylla.exe / Scylla.dll"]
        DiStormLib["diStorm.lib"]
        TinyXMLLib["tinyxml.lib"]
    end
    
    subgraph "External Dependencies"
        WTLHeaders["WTL Headers<br/>(GUI Framework)"]
        WindowsSDK["Windows SDK<br/>(System APIs)"]
    end
    
    MainProject --> DiStormLib
    MainProject --> TinyXMLLib
    MainProject --> WTLHeaders
    MainProject --> WindowsSDK
    MainProject --> ScyllaExe
    
    DiStormProject --> DiStormLib
    TinyXMLProject --> TinyXMLLib
```

### Core File Organization

The main Scylla project contains approximately 50 source files organized into logical categories:

| Category | Purpose | Key Files |
|----------|---------|-----------|
| **Application Core** | Main entry points and orchestration | `main.cpp`, `Scylla.cpp` |
| **GUI Components** | User interface dialogs and controls | `MainGui.cpp`, `OptionsGui.cpp`, `PickDllGui.cpp` |
| **Process Analysis** | Memory access and process interaction | `ProcessAccessHelp.cpp`, `ProcessLister.cpp` |
| **Import Management** | IAT discovery and reconstruction | `IATSearch.cpp`, `ImportsHandling.cpp`, `ImportRebuilder.cpp` |
| **PE Operations** | Portable Executable file handling | `PeParser.cpp` |
| **Plugin System** | Extensibility and DLL injection | `PluginLoader.cpp`, `DllInjectionPlugin.cpp` |
| **Utilities** | Configuration, logging, and helpers | `ConfigurationHolder.cpp`, `Logger.cpp` |

### Build Configuration Details

Each project uses specific preprocessor definitions and library configurations:

- **Character Set**: Unicode (`_UNICODE`, `UNICODE`)
- **Runtime Library**: Multi-threaded static linking (`/MT` for Release, `/MTd` for Debug)
- **Platform Toolset**: Visual Studio 2008 (`v90`) for x86, default for x64
- **Additional Dependencies**: Automatic linking to `diStorm.lib` and `tinyxml.lib`

The build system generates map files and debug information for troubleshooting, with platform-specific output directories under the solution root.

Sources: [Scylla/Scylla.vcxproj.filters:1-253](), [Scylla/Scylla.vcxproj:94-175]()

## System Requirements and Compatibility

### Operating System Support

Scylla is designed primarily for Windows 7 x64, with varying levels of support for other Windows versions:

| Platform | Support Level | Notes |
|----------|---------------|-------|
| **Windows 7 x64** | Full Support | Recommended platform |
| **Windows 7 x86** | Full Support | Complete functionality |
| **Windows Vista** | Partial Support | May work with limitations |
| **Windows XP x64** | Limited Support | Known API resolution issues |
| **Windows XP x86** | Limited Support | Basic functionality only |

### Known Limitations

Several platform-specific issues may affect functionality:

- **Windows 7**: Occasional `GetProcAddress` resolution failures due to `apphelp.dll` IAT entries
- **Windows XP x64**: API bugs prevent 100% correct import reconstruction
- **Plugin Compatibility**: Some ImpREC plugins require DllMain return value fixes for Vista/7

Sources: [README.md:15-41]()

## Next Steps

After building and launching Scylla successfully, consider exploring these areas:

1. **Core Architecture** ([3](#3)) - Understanding the overall system design and component interactions
2. **User Interface** ([4](#4)) - Detailed GUI component documentation and usage patterns  
3. **Process Analysis** ([5](#5)) - In-depth coverage of process attachment and memory analysis
4. **Import Address Table Management** ([6](#6)) - The core functionality for IAT reconstruction
5. **Plugin System** ([8](#8)) - Extending Scylla with custom analysis plugins

For immediate hands-on experience, try attaching to a simple Windows process and experimenting with the IAT search and import resolution features using the keyboard shortcuts outlined above.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/MainGui.cpp](Scylla/MainGui.cpp)
- [Scylla/Scylla.h](Scylla/Scylla.h)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)

</details>



## Purpose and Scope

This document explains the overall system architecture of Scylla, covering the major components and their interactions. It focuses on the structural organization of the codebase and how the various subsystems work together to provide import table reconstruction functionality.

For information about application initialization and startup sequences, see [Application Initialization](#3.1). For details about the main GUI orchestrator specifically, see [Main GUI System](#3.2). For low-level process interaction details, see [Process Access Layer](#3.3).

## High-Level Architecture Overview

Scylla follows a layered architecture pattern with clear separation between the user interface, analysis engines, and utility services. The system is designed around a central orchestrator pattern where the `Scylla` class and `MainGui` coordinate interactions between specialized subsystems.

### System Organization

```mermaid
graph TB
    subgraph "Application Core"
        Scylla["Scylla<br/>Global Orchestrator"]
        ConfigurationHolder["ConfigurationHolder<br/>Settings Management"]
    end
    
    subgraph "User Interface Layer"
        MainGui["MainGui<br/>Primary Interface"]
        OptionsGui["OptionsGui"]
        PickDllGui["PickDllGui"]
        DisassemblerGui["DisassemblerGui"]
        AboutGui["AboutGui"]
    end
    
    subgraph "Process Analysis Engine"
        ProcessAccessHelp["ProcessAccessHelp<br/>Memory & Process Access"]
        ApiReader["ApiReader<br/>API Resolution"]
        ProcessLister["ProcessLister<br/>Process Enumeration"]
    end
    
    subgraph "Import Management System"
        ImportsHandling["ImportsHandling<br/>Import Tree Management"]
        IATSearch["IATSearch<br/>IAT Discovery"]
        IATReferenceScan["IATReferenceScan<br/>Reference Analysis"]
    end
    
    subgraph "PE File Operations"
        PeParser["PeParser<br/>PE File Parsing"]
        ImportRebuilder["ImportRebuilder<br/>IAT Reconstruction"]
    end
    
    subgraph "Plugin Architecture"
        PluginLoader["PluginLoader<br/>Plugin Discovery"]
        DllInjectionPlugin["DllInjectionPlugin<br/>Plugin Injection"]
    end
    
    Scylla --> MainGui
    Scylla --> ConfigurationHolder
    Scylla --> ProcessLister
    
    MainGui --> ProcessAccessHelp
    MainGui --> ImportsHandling
    MainGui --> ApiReader
    MainGui --> IATSearch
    MainGui --> PeParser
    MainGui --> ImportRebuilder
    MainGui --> PluginLoader
    
    ImportsHandling --> IATReferenceScan
    ApiReader --> ProcessAccessHelp
    IATSearch --> ProcessAccessHelp
    ImportRebuilder --> PeParser
    DllInjectionPlugin --> ProcessAccessHelp
```

Sources: [Scylla/Scylla.h:17-35](), [Scylla/MainGui.cpp:1-18]()

## Core Component Breakdown

### Central Orchestration Layer

The `Scylla` class serves as the global orchestrator, providing static access to major subsystems. It manages initialization for both GUI and DLL modes of operation.

```mermaid
graph LR
    subgraph "Scylla Static Members"
        config["config<br/>ConfigurationHolder"]
        plugins["plugins<br/>PluginLoader"] 
        processLister["processLister<br/>ProcessLister"]
        debugLog["debugLog<br/>FileLog"]
        windowLog["windowLog<br/>ListboxLog"]
    end
    
    initAsGuiApp["initAsGuiApp()"]
    initAsDll["initAsDll()"]
    
    initAsGuiApp --> config
    initAsGuiApp --> plugins
    initAsGuiApp --> processLister
    initAsDll --> config
    initAsDll --> plugins
```

The `MainGui` class acts as the primary UI orchestrator, coordinating between user actions and backend systems. It maintains references to key analysis components and handles the main application workflow.

```mermaid
graph TB
    subgraph "MainGui Key Members"
        selectedProcess["selectedProcess<br/>Process*"]
        importsHandling["importsHandling<br/>ImportsHandling"]
        apiReader["apiReader<br/>ApiReader"]
        iatReferenceScan["iatReferenceScan<br/>IATReferenceScan"]
        TreeImports["TreeImports<br/>CTreeViewCtrl"]
        ListLog["ListLog<br/>CListBox"]
    end
    
    subgraph "Action Handlers"
        processSelectedActionHandler["processSelectedActionHandler()"]
        iatAutosearchActionHandler["iatAutosearchActionHandler()"]
        getImportsActionHandler["getImportsActionHandler()"]
        dumpActionHandler["dumpActionHandler()"]
        dumpFixActionHandler["dumpFixActionHandler()"]
    end
    
    processSelectedActionHandler --> selectedProcess
    iatAutosearchActionHandler --> IATSearch
    getImportsActionHandler --> apiReader
    getImportsActionHandler --> importsHandling
    dumpActionHandler --> PeParser
    dumpFixActionHandler --> ImportRebuilder
```

Sources: [Scylla/Scylla.h:17-35](), [Scylla/MainGui.cpp:28-54](), [Scylla/MainGui.cpp:595-644]()

### Process Analysis Architecture

The process analysis layer provides foundational capabilities for interacting with target processes and resolving API information.

```mermaid
graph TB
    subgraph "Process Analysis Components"
        ProcessAccessHelp["ProcessAccessHelp<br/>Static Helper Class"]
        ProcessLister["ProcessLister<br/>Process Enumeration"]
        ApiReader["ApiReader<br/>API Resolution Engine"]
    end
    
    subgraph "ProcessAccessHelp Static Members"
        hProcess["hProcess<br/>HANDLE"]
        moduleList["moduleList<br/>std::vector&lt;ModuleInfo&gt;"]
        selectedModule["selectedModule<br/>ModuleInfo*"]
        targetImageBase["targetImageBase<br/>DWORD_PTR"]
        targetSizeOfImage["targetSizeOfImage<br/>DWORD_PTR"]
    end
    
    subgraph "Key Operations"
        openProcessHandle["openProcessHandle()"]
        getProcessModules["getProcessModules()"]
        readMemoryFromProcess["readMemoryFromProcess()"]
        writeMemoryToProcess["writeMemoryToProcess()"]
    end
    
    ProcessLister --> ProcessAccessHelp
    ApiReader --> ProcessAccessHelp
    ProcessAccessHelp --> hProcess
    ProcessAccessHelp --> moduleList
    
    openProcessHandle --> hProcess
    getProcessModules --> moduleList
```

Sources: [Scylla/MainGui.cpp:595-644](), [Scylla/MainGui.cpp:618-622]()

### Import Management System

The import management system handles discovery, analysis, and manipulation of Import Address Tables (IATs).

```mermaid
graph TB
    subgraph "Import Management Flow"
        IATSearch["IATSearch<br/>IAT Discovery"]
        ImportsHandling["ImportsHandling<br/>Tree Management"]
        IATReferenceScan["IATReferenceScan<br/>Reference Scanning"]
        TreeImportExport["TreeImportExport<br/>XML Serialization"]
    end
    
    subgraph "Data Structures"
        moduleList["moduleList<br/>std::map&lt;DWORD_PTR, ImportModuleThunk&gt;"]
        TreeImports["TreeImports<br/>CTreeViewCtrl Display"]
    end
    
    IATSearch --> ImportsHandling
    ImportsHandling --> moduleList
    ImportsHandling --> TreeImports
    ImportsHandling --> IATReferenceScan
    ImportsHandling --> TreeImportExport
    
    searchImportAddressTableInProcess["searchImportAddressTableInProcess()"] --> IATSearch
    readAndParseIAT["readAndParseIAT()"] --> ImportsHandling
    scanAndFixModuleList["scanAndFixModuleList()"] --> ImportsHandling
    displayAllImports["displayAllImports()"] --> TreeImports
```

Sources: [Scylla/MainGui.cpp:826-894](), [Scylla/MainGui.cpp:896-966](), [Scylla/MainGui.cpp:765-798]()

## Component Interaction Patterns

### Analysis Workflow

The typical analysis workflow demonstrates how components collaborate to analyze a target process:

```mermaid
sequenceDiagram
    participant User
    participant MainGui
    participant ProcessAccessHelp
    participant ApiReader
    participant IATSearch
    participant ImportsHandling
    
    User->>MainGui: Select Process
    MainGui->>ProcessAccessHelp: openProcessHandle()
    MainGui->>ProcessAccessHelp: getProcessModules()
    MainGui->>ApiReader: readApisFromModuleList()
    
    User->>MainGui: IAT Auto Search
    MainGui->>IATSearch: searchImportAddressTableInProcess()
    IATSearch->>ProcessAccessHelp: readMemoryFromProcess()
    IATSearch-->>MainGui: IAT Address & Size
    
    User->>MainGui: Get Imports
    MainGui->>ApiReader: readAndParseIAT()
    ApiReader->>ProcessAccessHelp: readMemoryFromProcess()
    MainGui->>ImportsHandling: scanAndFixModuleList()
    MainGui->>ImportsHandling: displayAllImports()
```

### Reconstruction Workflow

The import table reconstruction process shows integration between analysis and file operations:

```mermaid
sequenceDiagram
    participant User
    participant MainGui
    participant ImportRebuilder
    participant PeParser
    participant ImportsHandling
    participant ProcessAccessHelp
    
    User->>MainGui: Fix Dump
    MainGui->>ImportRebuilder: new ImportRebuilder()
    MainGui->>ImportRebuilder: rebuildImportTable()
    ImportRebuilder->>PeParser: readPeSectionsFromFile()
    ImportRebuilder->>ImportsHandling: moduleList access
    ImportRebuilder->>ProcessAccessHelp: memory operations
    ImportRebuilder-->>MainGui: Success/Failure
```

Sources: [Scylla/MainGui.cpp:1358-1448](), [Scylla/MainGui.cpp:1212-1286]()

## Plugin Integration Architecture

Scylla supports extensibility through a plugin system that can inject DLLs into target processes:

```mermaid
graph TB
    subgraph "Plugin Discovery"
        PluginLoader["PluginLoader<br/>Plugin Management"]
        scyllaPluginList["scyllaPluginList<br/>std::vector&lt;Plugin&gt;"]
        imprecPluginList["imprecPluginList<br/>std::vector&lt;Plugin&gt;"]
    end
    
    subgraph "Plugin Execution"
        DllInjectionPlugin["DllInjectionPlugin<br/>Injection Engine"]
        DllInjection["DllInjection<br/>Low-level Injection"]
    end
    
    subgraph "Communication"
        SCYLLA_EXCHANGE["SCYLLA_EXCHANGE<br/>Shared Memory Structure"]
        UNRESOLVED_IMPORT["UNRESOLVED_IMPORT<br/>Import Data Exchange"]
    end
    
    PluginLoader --> scyllaPluginList
    PluginLoader --> imprecPluginList
    DllInjectionPlugin --> DllInjection
    DllInjectionPlugin --> SCYLLA_EXCHANGE
    DllInjectionPlugin --> UNRESOLVED_IMPORT
    
    pluginActionHandler["pluginActionHandler()"] --> DllInjectionPlugin
    injectPlugin["injectPlugin()"] --> DllInjectionPlugin
```

Sources: [Scylla/MainGui.cpp:1568-1602](), [Scylla/MainGui.cpp:1091-1123]()

The architecture demonstrates a well-structured separation of concerns with clear interfaces between major subsystems. The `Scylla` and `MainGui` classes serve as coordination points, while specialized components handle specific aspects of PE analysis, memory operations, and import table reconstruction.

---

# Page: Application Initialization

# Application Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Plugins/Sources/scyllatoimprectree.rar](Plugins/Sources/scyllatoimprectree.rar)
- [README.md](README.md)
- [Scylla/Scylla.h](Scylla/Scylla.h)
- [Scylla/main.cpp](Scylla/main.cpp)

</details>



This document details how Scylla initializes its core systems and components during application startup. It covers both GUI application mode and DLL library mode initialization sequences, including exception handling setup, subsystem initialization, and the bootstrap process for the main application components.

For information about the main GUI orchestration after initialization, see [Main GUI System](#3.2). For details about the foundational process access layer, see [Process Access Layer](#3.3).

## Overview

Scylla supports two distinct operational modes with different initialization requirements:

- **GUI Application Mode**: Full windowed application with user interface
- **DLL Library Mode**: Embedded functionality for use by other applications

The initialization process is orchestrated through the `Scylla` class static methods and platform-specific entry points in [Scylla/main.cpp]().

## Initialization Flow

The following diagram shows the high-level initialization sequence for both modes:

**Application Initialization Flow**
```mermaid
flowchart TD
    Start["Application Start"] --> Mode{Mode Detection}
    
    Mode -->|GUI Application| GuiEntry["_tWinMain()"]
    Mode -->|DLL Library| DllEntry["DllMain()"]
    
    GuiEntry --> ExceptionSetup1["AddExceptionHandler()"]
    DllEntry --> ExceptionSetup2["AddExceptionHandler()"]
    
    ExceptionSetup1 --> GuiInit["InitializeGui()"]
    ExceptionSetup2 --> DllInit["InitializeDll()"]
    
    GuiInit --> ComInit["CoInitialize()"]
    ComInit --> ControlsInit["AtlInitCommonControls()"]
    ControlsInit --> ScyllaGuiInit["Scylla::initAsGuiApp()"]
    
    DllInit --> ScyllaDllInit["Scylla::initAsDll()"]
    
    ScyllaGuiInit --> SubsystemInit["Core Subsystems"]
    ScyllaDllInit --> SubsystemInit
    
    SubsystemInit --> ConfigInit["ConfigurationHolder"]
    SubsystemInit --> PluginInit["PluginLoader"]  
    SubsystemInit --> ProcessInit["ProcessLister"]
    SubsystemInit --> LogInit["Logger Systems"]
    
    ScyllaGuiInit --> AtlInit["_Module.Init()"]
    AtlInit --> MainGuiCreate["MainGui Creation"]
    MainGuiCreate --> MessageLoop["Message Loop"]
    
    MessageLoop --> Running["Application Running"]
    SubsystemInit --> Running
```

Sources: [Scylla/main.cpp:21-62](), [Scylla/main.cpp:65-70](), [Scylla/main.cpp:73-99]()

## Exception Handling Setup

Both initialization modes begin by establishing a global exception handler to capture and report unhandled exceptions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `AddExceptionHandler()` | Installs global exception filter | Sets `HandleUnknownException` as top-level filter |
| `HandleUnknownException()` | Processes unhandled exceptions | Captures context, registers, module info |
| `RemoveExceptionHandler()` | Restores previous exception filter | Called during DLL process detach |

The exception handler captures detailed crash information including register states, module information, and memory addresses for debugging purposes.

Sources: [Scylla/main.cpp:103-110](), [Scylla/main.cpp:112-178]()

## GUI Mode Initialization

GUI mode initialization follows a specific sequence to properly configure the Windows application environment:

**GUI Initialization Sequence**
```mermaid
sequenceDiagram
    participant WinMain as "_tWinMain()"
    participant InitGui as "InitializeGui()"
    participant Scylla as "Scylla Class"
    participant Module as "_Module (ATL)"
    participant MainGui as "MainGui"
    participant Loop as "CMessageLoop"
    
    WinMain->>+InitGui: Call with hInstance
    InitGui->>InitGui: CoInitialize(NULL)
    InitGui->>InitGui: AtlInitCommonControls()
    InitGui->>+Scylla: initAsGuiApp()
    Scylla-->>-InitGui: Subsystems initialized
    InitGui->>+Module: Init(NULL, hInstance)
    Module-->>-InitGui: ATL module ready
    InitGui->>+MainGui: Create(GetDesktopWindow())
    MainGui-->>-InitGui: Window created
    InitGui->>MainGui: ShowWindow(SW_SHOW)
    InitGui->>+Loop: Run()
    Loop-->>-InitGui: Message loop terminated
    InitGui->>Module: Term()
    InitGui->>InitGui: CoUninitialize()
```

### Key GUI Initialization Steps

1. **COM Initialization**: `CoInitialize(NULL)` prepares COM subsystem
2. **Common Controls**: `AtlInitCommonControls()` enables ListView and TreeView controls  
3. **Scylla Subsystems**: `Scylla::initAsGuiApp()` initializes core components
4. **ATL Module**: `_Module.Init()` prepares ATL framework
5. **Main Window**: `MainGui` dialog creation and display
6. **Message Loop**: `CMessageLoop` handles Windows messages

Sources: [Scylla/main.cpp:28-62]()

## DLL Mode Initialization

DLL mode provides a simplified initialization for embedded usage:

**DLL Initialization Process**
```mermaid
stateDiagram-v2
    [*] --> DLL_PROCESS_ATTACH
    DLL_PROCESS_ATTACH --> AddExceptionHandler
    AddExceptionHandler --> InitializeDll
    InitializeDll --> SetGlobals
    SetGlobals --> ScyllaInitAsDll
    ScyllaInitAsDll --> Ready
    
    Ready --> DLL_PROCESS_DETACH
    DLL_PROCESS_DETACH --> RemoveExceptionHandler
    RemoveExceptionHandler --> [*]
    
    note right of SetGlobals
        hDllModule = hinstDLL
        IsDllMode = true
    end note
```

The DLL initialization is minimal, focusing only on core subsystem setup without GUI components:

1. **Global State**: Sets `hDllModule` and `IsDllMode` flags
2. **Core Systems**: Calls `Scylla::initAsDll()` to initialize essential components  
3. **Exception Handling**: Maintains crash reporting capability

Sources: [Scylla/main.cpp:65-70](), [Scylla/main.cpp:73-99]()

## Core Subsystem Initialization

The `Scylla` class manages static instances of core subsystems that are initialized during application startup:

**Core Subsystems Architecture**
```mermaid
classDiagram
    class Scylla {
        +initAsGuiApp()$ 
        +initAsDll()$
        +config$ : ConfigurationHolder
        +plugins$ : PluginLoader
        +processLister$ : ProcessLister
        +debugLog$ : FileLog
        +windowLog$ : ListboxLog
        -DEBUG_LOG_FILENAME[]$ : WCHAR
    }
    
    class ConfigurationHolder {
        +loadConfiguration()
        +saveConfiguration()
    }
    
    class PluginLoader {
        +findAllPlugins()
        +loadPlugin()
    }
    
    class ProcessLister {
        +refresh()
        +getProcessByPID()
    }
    
    class FileLog {
        +log()
        +setMinLogLevel()
    }
    
    class ListboxLog {
        +log()
        +setWindow()
    }
    
    Scylla *-- ConfigurationHolder
    Scylla *-- PluginLoader
    Scylla *-- ProcessLister
    Scylla *-- FileLog
    Scylla *-- ListboxLog
```

### Static Component Initialization

| Component | Type | Purpose |
|-----------|------|---------|
| `config` | `ConfigurationHolder` | Application settings and preferences |
| `plugins` | `PluginLoader` | Plugin discovery and management |
| `processLister` | `ProcessLister` | System process enumeration |
| `debugLog` | `FileLog` | File-based diagnostic logging |
| `windowLog` | `ListboxLog` | GUI listbox logging output |

The initialization methods `initAsGuiApp()` and `initAsDll()` configure these subsystems according to the operational mode.

Sources: [Scylla/Scylla.h:17-35]()

## Global State Management

The application maintains several global variables to track initialization state and mode:

```cpp
// Global state variables
MainGui* pMainGui = NULL;        // GUI reference for logging
HINSTANCE hDllModule = 0;        // DLL instance handle  
bool IsDllMode = false;          // Mode flag
```

These globals enable subsystems to adapt behavior based on whether Scylla is running as a standalone application or embedded DLL.

Sources: [Scylla/main.cpp:12-14]()

## Error Handling and Diagnostics

The initialization process includes comprehensive error reporting through the exception handling system. When exceptions occur, the handler captures:

- Exception code and flags
- Virtual address and module information  
- CPU register state (x86/x64 specific)
- Call stack context

This diagnostic information is formatted and displayed to assist with troubleshooting initialization failures.

Sources: [Scylla/main.cpp:112-178]()

---

# Page: Main GUI System

# Main GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/MainGui.cpp](Scylla/MainGui.cpp)
- [Scylla/MainGui.h](Scylla/MainGui.h)

</details>



The Main GUI System serves as the central orchestrator and primary user interface for Scylla's import reconstruction functionality. This system coordinates user interactions with the underlying analysis engines, manages the application's visual components, and provides the primary workflow for import table analysis and reconstruction. For information about the overall application initialization, see [Application Initialization](#3.1). For details about the underlying process access mechanisms, see [Process Access Layer](#3.3).

## Architecture Overview

The `MainGui` class serves as the central hub that coordinates between the user interface layer and Scylla's various analysis subsystems. It inherits from multiple WTL (Windows Template Library) base classes to provide dialog management, data exchange, resizing capabilities, and message filtering.

### MainGui Class Structure

```mermaid
graph TB
    MainGui["MainGui<br/>CDialogImpl<br/>CWinDataExchange<br/>CDialogResize<br/>CMessageFilter"]
    
    subgraph "Core UI Controls"
        TreeImports["TreeImports<br/>CMultiSelectTreeViewCtrl"]
        ComboProcessList["ComboProcessList<br/>CComboBox"]
        EditOEP["EditOEPAddress<br/>CHexEdit<DWORD_PTR>"]
        EditIAT["EditIATAddress<br/>CHexEdit<DWORD_PTR>"]
        EditSize["EditIATSize<br/>CHexEdit<DWORD>"]
        ListLog["ListLog<br/>CListBox"]
        StatusBar["StatusBar<br/>CStatusBarCtrl"]
    end
    
    subgraph "Analysis Components"
        ImportsHandling["importsHandling<br/>ImportsHandling"]
        ApiReader["apiReader<br/>ApiReader"]
        IATRefScan["iatReferenceScan<br/>IATReferenceScan"]
    end
    
    subgraph "Process State"
        SelectedProcess["selectedProcess<br/>Process*"]
        ProcessSuspended["isProcessSuspended<br/>bool"]
    end
    
    MainGui --> TreeImports
    MainGui --> ComboProcessList
    MainGui --> EditOEP
    MainGui --> EditIAT
    MainGui --> EditSize
    MainGui --> ListLog
    MainGui --> StatusBar
    
    MainGui --> ImportsHandling
    MainGui --> ApiReader
    MainGui --> IATRefScan
    MainGui --> SelectedProcess
    MainGui --> ProcessSuspended
```

Sources: [Scylla/MainGui.h:28-318](), [Scylla/MainGui.cpp:28-54]()

### Message Handling Architecture

The MainGui implements a comprehensive message handling system using WTL's message map macros to route Windows messages to appropriate handler functions.

```mermaid
graph TD
    subgraph "Message Flow"
        WinMsg["Windows Messages"]
        MsgMap["BEGIN_MSG_MAP_EX"]
        
        subgraph "Message Types"
            InitDialog["MSG_WM_INITDIALOG"]
            Destroy["MSG_WM_DESTROY"]
            Size["MSG_WM_SIZE"]
            ContextMenu["MSG_WM_CONTEXTMENU"]
            Command["MSG_WM_COMMAND"]
            Notify["NOTIFY_HANDLER_EX"]
            CommandID["COMMAND_ID_HANDLER_EX"]
        end
        
        subgraph "Handler Functions"
            OnInitDialog["OnInitDialog()"]
            OnDestroy["OnDestroy()"]
            OnSize["OnSize()"]
            OnContextMenu["OnContextMenu()"]
            ActionHandlers["Various Action Handlers"]
        end
    end
    
    WinMsg --> MsgMap
    MsgMap --> InitDialog
    MsgMap --> Destroy
    MsgMap --> Size
    MsgMap --> ContextMenu
    MsgMap --> Command
    MsgMap --> Notify
    MsgMap --> CommandID
    
    InitDialog --> OnInitDialog
    Destroy --> OnDestroy
    Size --> OnSize
    ContextMenu --> OnContextMenu
    Command --> ActionHandlers
    CommandID --> ActionHandlers
```

Sources: [Scylla/MainGui.h:51-105](), [Scylla/MainGui.cpp:56-68]()

## Core Components and Controls

### Primary UI Controls

The MainGui manages several key UI controls that provide the primary interface for user interaction:

| Control | Type | Purpose |
|---------|------|---------|
| `TreeImports` | `CMultiSelectTreeViewCtrl` | Displays import tree structure with modules and APIs |
| `ComboProcessList` | `CComboBox` | Lists available processes for analysis |
| `EditOEPAddress` | `CHexEdit<DWORD_PTR>` | Entry point address input |
| `EditIATAddress` | `CHexEdit<DWORD_PTR>` | Import Address Table location |
| `EditIATSize` | `CHexEdit<DWORD>` | IAT size specification |
| `ListLog` | `CListBox` | Application logging output |
| `StatusBar` | `CStatusBarCtrl` | Status information display |

Sources: [Scylla/MainGui.h:175-181](), [Scylla/MainGui.h:36-44]()

### Status Bar Management

The status bar provides real-time feedback about the current analysis state:

```mermaid
graph LR
    StatusBar["StatusBar<br/>CStatusBarCtrl"]
    
    subgraph "Status Parts"
        PartCount["PART_COUNT<br/>Import Count"]
        PartInvalid["PART_INVALID<br/>Invalid Imports"]
        PartImagebase["PART_IMAGEBASE<br/>Image Base Address"]
        PartModule["PART_MODULE<br/>Module Name"]
    end
    
    StatusBar --> PartCount
    StatusBar --> PartInvalid
    StatusBar --> PartImagebase
    StatusBar --> PartModule
    
    UpdateStatus["updateStatusBar()"] --> StatusBar
```

Sources: [Scylla/MainGui.h:183-188](), [Scylla/MainGui.cpp:402-421](), [Scylla/MainGui.cpp:423-471]()

## Action Handler System

### Process Selection and Analysis

The MainGui coordinates process selection and analysis through a series of action handlers:

```mermaid
flowchart TD
    ProcessDrop["OnProcessListDrop()"] --> FillList["fillProcessListComboBox()"]
    ProcessSelected["OnProcessListSelected()"] --> ProcessAction["processSelectedActionHandler()"]
    
    ProcessAction --> ClearImports["clearImportsActionHandler()"]
    ProcessAction --> OpenHandle["ProcessAccessHelp::openProcessHandle()"]
    ProcessAction --> GetModules["ProcessAccessHelp::getProcessModules()"]
    ProcessAction --> ReadAPIs["apiReader.readApisFromModuleList()"]
    ProcessAction --> SetTargets["Set targetImageBase & targetSizeOfImage"]
    ProcessAction --> EnableControls["enableDialogControls(TRUE)"]
    ProcessAction --> UpdateStatus["updateStatusBar()"]
```

Sources: [Scylla/MainGui.cpp:262-274](), [Scylla/MainGui.cpp:595-644](), [Scylla/MainGui.cpp:646-657]()

### Import Analysis Workflow

The core import analysis workflow is managed through several key action handlers:

```mermaid
flowchart TD
    IATAutoSearch["iatAutosearchActionHandler()"] --> SearchIAT["IATSearch.searchImportAddressTableInProcess()"]
    SearchIAT --> SetIATDialog["setDialogIATAddressAndSize()"]
    
    GetImports["getImportsActionHandler()"] --> ReadIAT["apiReader.readAndParseIAT()"]
    ReadIAT --> ScanFix["importsHandling.scanAndFixModuleList()"]
    ScanFix --> DisplayImports["importsHandling.displayAllImports()"]
    
    ScanDirectImports["Scan Direct Imports"] --> IATRefScan["iatReferenceScan.startScan()"]
    IATRefScan --> AddAPIs["iatReferenceScan.addAdditionalApisToList()"]
    AddAPIs --> PatchImports["iatReferenceScan.patchDirectImportsMemory()"]
```

Sources: [Scylla/MainGui.cpp:826-894](), [Scylla/MainGui.cpp:896-966]()

### Dump and Rebuild Operations

```mermaid
flowchart TD
    DumpAction["dumpActionHandler()"] --> CreatePeParser["new PeParser()"]
    CreatePeParser --> CheckSuspend["checkSuspendProcess()"]
    CheckSuspend --> DumpProcess["peFile->dumpProcess()"]
    
    FixDumpAction["dumpFixActionHandler()"] --> CreateImportRebuilder["new ImportRebuilder()"]
    CreateImportRebuilder --> ConfigureRebuilder["Configure OFT, Direct Imports, etc"]
    ConfigureRebuilder --> RebuildImports["importRebuild.rebuildImportTable()"]
    
    PeRebuildAction["peRebuildActionHandler()"] --> LoadPeFile["new PeParser(file)"]
    LoadPeFile --> FixHeaders["peFile.fixPeHeader()"]
    FixHeaders --> SaveFile["peFile.savePeFileToDisk()"]
```

Sources: [Scylla/MainGui.cpp:1212-1286](), [Scylla/MainGui.cpp:1358-1448](), [Scylla/MainGui.cpp:1288-1356]()

## Context Menu and Plugin Integration

### Context Menu System

The MainGui provides context-sensitive menus for the import tree and log controls:

```mermaid
graph TD
    ContextMenu["OnContextMenu()"] --> CheckControl["Check Control ID"]
    
    CheckControl --> TreeMenu["IDC_TREE_IMPORTS"]
    CheckControl --> LogMenu["IDC_LIST_LOG"]
    
    TreeMenu --> SetupImportsMenu["SetupImportsMenuItems()"]
    SetupImportsMenu --> DisplayImportsMenu["DisplayContextMenuImports()"]
    
    LogMenu --> DisplayLogMenu["DisplayContextMenuLog()"]
    
    subgraph "Import Menu Actions"
        Invalidate["ID__INVALIDATE"]
        Disassemble["ID__DISASSEMBLE"]
        CutThunk["ID__CUTTHUNK"]
        DeleteNode["ID__DELETETREENODE"]
        ExpandAll["ID__EXPANDALLNODES"]
        CollapseAll["ID__COLLAPSEALLNODES"]
    end
    
    DisplayImportsMenu --> Invalidate
    DisplayImportsMenu --> Disassemble
    DisplayImportsMenu --> CutThunk
    DisplayImportsMenu --> DeleteNode
    DisplayImportsMenu --> ExpandAll
    DisplayImportsMenu --> CollapseAll
```

Sources: [Scylla/MainGui.cpp:168-181](), [Scylla/MainGui.cpp:968-1059](), [Scylla/MainGui.cpp:1061-1089]()

### Plugin Integration

```mermaid
graph TD
    AppendPlugins["appendPluginListToMenu()"] --> GetPluginLists["Scylla::plugins.getScyllaPluginList()<br/>Scylla::plugins.getImprecPluginList()"]
    
    GetPluginLists --> CreateScyllaMenu["Create Scylla Plugins Submenu"]
    GetPluginLists --> CreateImprecMenu["Create ImpREC Plugins Submenu"]
    
    PluginCommand["OnCommand() with Plugin ID"] --> PluginHandler["pluginActionHandler()"]
    PluginHandler --> DllInjectionPlugin["DllInjectionPlugin.injectPlugin()"]
    PluginHandler --> UpdateImports["importsHandling.scanAndFixModuleList()"]
```

Sources: [Scylla/MainGui.cpp:1091-1123](), [Scylla/MainGui.cpp:1568-1602]()

## Integration with Analysis Systems

### Coordination with Core Systems

The MainGui serves as the coordination point between various analysis subsystems:

```mermaid
graph TB
    MainGui["MainGui"]
    
    subgraph "Process Access"
        ProcessAccessHelp["ProcessAccessHelp"]
        ProcessLister["Scylla::processLister"]
    end
    
    subgraph "Import Management"
        ImportsHandling["importsHandling"]
        ApiReader["apiReader"]
        IATSearch["IATSearch"]
        IATReferenceScan["iatReferenceScan"]
    end
    
    subgraph "File Operations"
        PeParser["PeParser"]
        ImportRebuilder["ImportRebuilder"]
        TreeImportExport["TreeImportExport"]
    end
    
    subgraph "Plugin System"
        DllInjectionPlugin["DllInjectionPlugin"]
        PluginLoader["Scylla::plugins"]
    end
    
    MainGui --> ProcessAccessHelp
    MainGui --> ProcessLister
    MainGui --> ImportsHandling
    MainGui --> ApiReader
    MainGui --> IATSearch
    MainGui --> IATReferenceScan
    MainGui --> PeParser
    MainGui --> ImportRebuilder
    MainGui --> TreeImportExport
    MainGui --> DllInjectionPlugin
    MainGui --> PluginLoader
```

Sources: [Scylla/MainGui.cpp:1-18](), [Scylla/MainGui.h:156-160]()

### Configuration and State Management

```mermaid
graph LR
    MainGui["MainGui"] --> ConfigChecks["Scylla::config checks"]
    
    subgraph "Configuration Options"
        UseAdvancedIAT["USE_ADVANCED_IAT_SEARCH"]
        ScanDirectImports["SCAN_DIRECT_IMPORTS"]
        SuspendProcess["SUSPEND_PROCESS_FOR_DUMPING"]
        CreateBackup["CREATE_BACKUP"]
        UpdateChecksum["UPDATE_HEADER_CHECKSUM"]
        UsePeFromDisk["USE_PE_HEADER_FROM_DISK"]
    end
    
    ConfigChecks --> UseAdvancedIAT
    ConfigChecks --> ScanDirectImports
    ConfigChecks --> SuspendProcess
    ConfigChecks --> CreateBackup
    ConfigChecks --> UpdateChecksum
    ConfigChecks --> UsePeFromDisk
```

Sources: [Scylla/MainGui.cpp:842-852](), [Scylla/MainGui.cpp:912-916](), [Scylla/MainGui.cpp:1629-1641]()

The MainGui system provides the essential coordination layer that transforms user interactions into coordinated operations across Scylla's analysis subsystems, maintaining state consistency and providing real-time feedback through its comprehensive UI controls and status management systems.

---

# Page: Process Access Layer

# Process Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ProcessAccessHelp.cpp](Scylla/ProcessAccessHelp.cpp)
- [Scylla/ProcessAccessHelp.h](Scylla/ProcessAccessHelp.h)

</details>



The Process Access Layer serves as the foundational system for all low-level process and memory interaction within Scylla. This layer abstracts Windows API calls for process access, memory manipulation, module enumeration, and PE file operations, providing a unified interface for higher-level components to interact with target processes and files.

For information about higher-level process analysis workflows, see [Process Analysis](#5). For details about the GUI coordination of these operations, see [Main GUI System](#3.2).

## Core Architecture

The Process Access Layer is implemented primarily through the static `ProcessAccessHelp` class, which maintains global state and provides static methods for all process interaction operations.

### System Components Overview

```mermaid
graph TB
    subgraph "ProcessAccessHelp Static Class"
        PH["hProcess<br/>Process Handle"]
        TIB["targetImageBase<br/>targetSizeOfImage<br/>Target Process Info"]
        ML["moduleList<br/>Module Vector"]
        OML["ownModuleList<br/>Own Modules"]
        SM["selectedModule<br/>Current Module"]
    end
    
    subgraph "Memory Operations"
        RMP["readMemoryFromProcess()"]
        RMPF["readMemoryPartlyFromProcess()"]
        WMP["writeMemoryToProcess()"]
        GMR["getMemoryRegionFromAddress()"]
    end
    
    subgraph "Process Management"
        OPH["openProcessHandle()"]
        CPH["closeProcessHandle()"]
        GPM["getProcessModules()"]
        SP["suspendProcess()"]
        RP["resumeProcess()"]
        TP["terminateProcess()"]
    end
    
    subgraph "File Operations"
        RHF["readHeaderFromFile()"]
        WMTNF["writeMemoryToNewFile()"]
        WMTF["writeMemoryToFile()"]
        CFMV["createFileMappingView()"]
    end
    
    subgraph "Disassembly Integration"
        DM["decomposeMemory()"]
        DISM["disassembleMemory()"]
        DR["decomposerResult[]"]
        DI["decodedInstructions[]"]
    end
    
    subgraph "Utility Functions"
        FP["findPattern()"]
        GPBN["getProcessByName()"]
        IPA["isPageAccessable()"]
        IPE["isPageExecutable()"]
    end
    
    PH --> RMP
    PH --> WMP
    PH --> GPM
    PH --> SP
    
    ML --> GPM
    TIB --> RMP
    SM --> ML
    
    RMP --> DM
    RMP --> DISM
    DR --> DM
    DI --> DISM
```

Sources: [Scylla/ProcessAccessHelp.h:81-231](), [Scylla/ProcessAccessHelp.cpp:8-27]()

### Data Structures and State Management

```mermaid
graph TB
    subgraph "ModuleInfo Structure"
        MI["ModuleInfo"]
        FP["fullPath[MAX_PATH]"]
        MBA["modBaseAddr"]
        MBS["modBaseSize"]
        IAP["isAlreadyParsed"]
        PAR["parsing"]
        PRI["priority"]
        AL["apiList<ApiInfo*>"]
    end
    
    subgraph "ApiInfo Structure"
        AI["ApiInfo"]
        NAME["name[MAX_PATH]"]
        HINT["hint"]
        VA["va"]
        RVA["rva"]
        ORD["ordinal"]
        IF["isForwarded"]
        MOD["module*"]
    end
    
    subgraph "Global State"
        HP["hProcess"]
        TIB2["targetImageBase"]
        TSI["targetSizeOfImage"]
        MVA["maxValidAddress"]
        SM2["selectedModule*"]
        ML2["moduleList<vector>"]
        OML2["ownModuleList<vector>"]
    end
    
    MI --> FP
    MI --> MBA
    MI --> MBS
    MI --> AL
    
    AI --> NAME
    AI --> VA
    AI --> MOD
    
    ML2 --> MI
    OML2 --> MI
    SM2 --> MI
    AL --> AI
```

Sources: [Scylla/ProcessAccessHelp.h:21-80](), [Scylla/ProcessAccessHelp.cpp:8-17]()

## Process Handle Management

The foundation of all process operations is the centralized process handle management system. The `ProcessAccessHelp` class maintains a single static `hProcess` handle that represents the connection to the target process.

### Handle Lifecycle

| Function | Purpose | Access Rights |
|----------|---------|---------------|
| `openProcessHandle()` | Opens process with comprehensive rights | `PROCESS_CREATE_THREAD \| PROCESS_VM_OPERATION \| PROCESS_QUERY_INFORMATION \| PROCESS_VM_READ \| PROCESS_VM_WRITE \| PROCESS_SUSPEND_RESUME \| PROCESS_TERMINATE` |
| `closeProcessHandle()` | Closes handle and resets state | N/A |
| `NativeOpenProcess()` | Native API wrapper using `NtOpenProcess` | Configurable |

The system uses both standard Windows API (`OpenProcess`) and native API (`NtOpenProcess`) approaches for maximum compatibility across different Windows versions and privilege levels.

```mermaid
graph LR
    A["openProcessHandle(dwPID)"] --> B{"hProcess exists?"}
    B -->|Yes| C["Return false"]
    B -->|No| D["NativeOpenProcess()"]
    D --> E["NtOpenProcess"]
    E --> F{"Success?"}
    F -->|Yes| G["Store hProcess"]
    F -->|No| H["Return false"]
    G --> I["Return true"]
    
    J["closeProcessHandle()"] --> K["CloseHandle(hProcess)"]
    K --> L["Reset hProcess = 0"]
    L --> M["Clear moduleList"]
    M --> N["Reset targetImageBase"]
    N --> O["Reset selectedModule"]
```

Sources: [Scylla/ProcessAccessHelp.cpp:30-107]()

## Memory Operations

The memory operations subsystem provides robust methods for reading and writing process memory, with built-in error handling and memory protection management.

### Memory Access Methods

| Method | Description | Error Handling |
|--------|-------------|----------------|
| `readMemoryFromProcess()` | Standard memory read with protection changes | Attempts `VirtualProtectEx` on failure |
| `readMemoryPartlyFromProcess()` | Reads memory across region boundaries | Uses `VirtualQueryEx` to handle unmapped regions |
| `writeMemoryToProcess()` | Standard memory write | Basic error checking |

### Memory Region Analysis

The system provides sophisticated memory region analysis through `getMemoryRegionFromAddress()` and `getSizeOfImageProcess()` functions:

```mermaid
graph TB
    A["getSizeOfImageProcess()"] --> B["getSizeOfImageProcessNative()"]
    B --> C{"Native method success?"}
    C -->|Yes| D["Return native size"]
    C -->|No| E["VirtualQueryEx loop"]
    E --> F["GetMappedFileNameW"]
    F --> G{"Same filename?"}
    G -->|Yes| H["Add region size"]
    G -->|No| I["Break loop"]
    H --> J{"Type == MEM_IMAGE?"}
    J -->|Yes| E
    J -->|No| I
    I --> K["Return total size"]
```

Sources: [Scylla/ProcessAccessHelp.cpp:109-257](), [Scylla/ProcessAccessHelp.cpp:743-793](), [Scylla/ProcessAccessHelp.cpp:949-959]()

## Module Management

The module management system maintains comprehensive information about all loaded modules in both the target process and the current process.

### Module Enumeration Process

```mermaid
graph TB
    A["getProcessModules(hProcess, moduleList)"] --> B["EnumProcessModules()"]
    B --> C["Allocate HMODULE array"]
    C --> D["Skip first module"]
    D --> E["For each module"]
    E --> F["Get base address"]
    F --> G["getSizeOfImageProcess()"]
    G --> H["GetMappedFileNameW()"]
    H --> I["DeviceNameResolver"]
    I --> J{"Resolve device name?"}
    J -->|Yes| K["Use resolved path"]
    J -->|No| L["GetModuleFileNameExW()"]
    K --> M["Add to moduleList"]
    L --> M
    M --> N{"More modules?"}
    N -->|Yes| E
    N -->|No| O["Return success"]
```

The `ModuleInfo` structure includes priority handling for import reconstruction, where certain system modules like `ntdll` and `kernelbase` receive lower priority compared to `kernel32`.

Sources: [Scylla/ProcessAccessHelp.cpp:654-707](), [Scylla/ProcessAccessHelp.h:21-66]()

## File Operations

The file operations subsystem provides comprehensive PE file handling capabilities, including memory mapping, header reading, and file I/O operations.

### File Mapping Operations

| Function | Access Level | Protection | Map Access |
|----------|-------------|------------|------------|
| `createFileMappingViewRead()` | `GENERIC_READ` | `PAGE_READONLY \| SEC_IMAGE` | `FILE_MAP_READ` |
| `createFileMappingViewFull()` | `GENERIC_ALL` | `PAGE_EXECUTE_READWRITE` | `FILE_MAP_ALL_ACCESS` |

### File I/O Methods

```mermaid
graph LR
    subgraph "File Reading"
        RHF2["readHeaderFromFile()"]
        RMFF["readMemoryFromFile()"]
        GFS["getFileSize()"]
    end
    
    subgraph "File Writing"
        WMTNF2["writeMemoryToNewFile()"]
        WMTF2["writeMemoryToFile()"]
        WMTFE["writeMemoryToFileEnd()"]
    end
    
    subgraph "File Mapping"
        CFMVR["createFileMappingViewRead()"]
        CFMVF["createFileMappingViewFull()"]
        CFMV2["createFileMappingView()"]
    end
    
    RHF2 --> RMFF
    RMFF --> GFS
    WMTNF2 --> WMTF2
    CFMVR --> CFMV2
    CFMVF --> CFMV2
```

Sources: [Scylla/ProcessAccessHelp.cpp:348-623]()

## Disassembly Integration

The Process Access Layer integrates the distorm disassembly engine to provide instruction decoding capabilities for IAT analysis and code scanning.

### Disassembly Components

| Component | Purpose | Buffer Size |
|-----------|---------|-------------|
| `decomposerResult[]` | Raw instruction decomposition | `MAX_INSTRUCTIONS` (200) |
| `decodedInstructions[]` | Formatted instruction data | `MAX_INSTRUCTIONS` (200) |
| `decomposerCi` | Code information structure | Single instance |

### Architecture Detection

```mermaid
graph TB
    A["Disassembly Request"] --> B{"Architecture Check"}
    B -->|"_WIN64"| C["dt = Decode64Bits"]
    B -->|"!_WIN64"| D["dt = Decode32Bits"]
    C --> E["decomposeMemory()"]
    D --> E
    E --> F["distorm_decompose()"]
    F --> G["decomposerResult[]"]
    
    E --> H["disassembleMemory()"]
    H --> I["distorm_decode()"]
    I --> J["decodedInstructions[]"]
```

Sources: [Scylla/ProcessAccessHelp.h:101-113](), [Scylla/ProcessAccessHelp.cpp:259-325]()

## Process Control

The system provides process lifecycle management through native API wrappers for process suspension, resumption, and termination.

### Process Control Operations

| Function | Native API | Return Condition |
|----------|-----------|------------------|
| `suspendProcess()` | `NtSuspendProcess` | `NT_SUCCESS` check |
| `resumeProcess()` | `NtResumeProcess` | `NT_SUCCESS` check |
| `terminateProcess()` | `NtTerminateProcess` | `NT_SUCCESS` check |

All process control operations require the native API functions to be available through the `NativeWinApi` interface and operate on the current `hProcess` handle.

Sources: [Scylla/ProcessAccessHelp.cpp:864-901]()

## Utility Functions

The Process Access Layer includes several utility functions for pattern matching, memory analysis, and process discovery.

### Memory Analysis Utilities

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `findPattern()` | Search for byte patterns with masks | Linear search with wildcard support |
| `isPageAccessable()` | Check memory page accessibility | Protection flags analysis |
| `isPageExecutable()` | Check memory page execution rights | Specific protection flag matching |

### Process Discovery

The `getProcessByName()` function provides process enumeration by name using the ToolHelp32 API:

```mermaid
graph TB
    A["getProcessByName(processName)"] --> B["CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)"]
    B --> C["Process32FirstW()"]
    C --> D["Compare szExeFile"]
    D --> E{"Name matches?"}
    E -->|Yes| F["Return th32ProcessID"]
    E -->|No| G["Process32NextW()"]
    G --> H{"More processes?"}
    H -->|Yes| D
    H -->|No| I["Return 0"]
```

Sources: [Scylla/ProcessAccessHelp.cpp:327-346](), [Scylla/ProcessAccessHelp.cpp:624-652](), [Scylla/ProcessAccessHelp.cpp:903-947]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/MainGui.h](Scylla/MainGui.h)
- [Scylla/MainGui.rc](Scylla/MainGui.rc)
- [Scylla/resource.h](Scylla/resource.h)

</details>



This document covers Scylla's graphical user interface system, including the main application window, dialog components, and user interaction patterns. The UI is built using the Windows Template Library (WTL) and provides interfaces for process analysis, import reconstruction, and PE file operations.

For information about the underlying import management logic, see [Import Management Interface](#4.2). For details about configuration options, see [Configuration and Options](#4.3).

## Overview

Scylla's user interface consists of a primary application window (`MainGui`) and several specialized dialogs for specific operations. The interface is designed around a workflow of attaching to processes, analyzing Import Address Tables (IAT), and reconstructing import information.

The UI system is implemented using WTL (Windows Template Library) controls with custom extensions for hex editing and multi-selection tree views. All dialogs support resizing and provide context-sensitive menus for enhanced usability.

## GUI Architecture

```mermaid
graph TB
    subgraph "Main Application"
        MainGui["MainGui<br/>CDialogImpl"]
    end
    
    subgraph "Secondary Dialogs"
        PickDllGui["PickDllGui<br/>DLL Selection"]
        OptionsGui["OptionsGui<br/>Configuration"]
        DisassemblerGui["DisassemblerGui<br/>Code Analysis"]
        DumpMemoryGui["DumpMemoryGui<br/>Memory Operations"]
        DumpSectionGui["DumpSectionGui<br/>Section Operations"]
        PickApiGui["PickApiGui<br/>API Selection"]
        AboutGui["AboutGui<br/>Information"]
    end
    
    subgraph "Control Components"
        TreeImports["CMultiSelectTreeViewCtrl<br/>Import Tree"]
        ComboProcessList["CComboBox<br/>Process List"]
        EditControls["CHexEdit Controls<br/>Address/Size Input"]
        ListLog["CListBox<br/>Log Output"]
        StatusBar["CStatusBarCtrl<br/>Status Display"]
    end
    
    MainGui --> PickDllGui
    MainGui --> OptionsGui
    MainGui --> DisassemblerGui
    MainGui --> DumpMemoryGui
    MainGui --> DumpSectionGui
    MainGui --> PickApiGui
    MainGui --> AboutGui
    
    MainGui --> TreeImports
    MainGui --> ComboProcessList
    MainGui --> EditControls
    MainGui --> ListLog
    MainGui --> StatusBar
```

Sources: [Scylla/MainGui.h:28-198](), [Scylla/MainGui.rc:103-441]()

## Main Application Window

The primary interface is implemented by the `MainGui` class, which inherits from multiple WTL base classes to provide dialog implementation, data exchange, resizing capabilities, and message filtering.

### Control Layout

```mermaid
graph TB
    subgraph "Main Window Layout"
        subgraph "Process Attachment"
            ComboProcessList["IDC_CBO_PROCESSLIST<br/>Process Selection"]
            PickDllBtn["IDC_BTN_PICKDLL<br/>Pick DLL"]
        end
        
        subgraph "Import Management"
            TreeImports["IDC_TREE_IMPORTS<br/>Import Tree View"]
            ShowInvalidBtn["IDC_BTN_INVALIDIMPORTS"]
            ShowSuspectBtn["IDC_BTN_SUSPECTIMPORTS"]
            ClearImportsBtn["IDC_BTN_CLEARIMPORTS"]
        end
        
        subgraph "IAT Information"
            EditOEP["IDC_EDIT_OEPADDRESS<br/>OEP Address"]
            EditIAT["IDC_EDIT_IATADDRESS<br/>IAT Address"]  
            EditSize["IDC_EDIT_IATSIZE<br/>IAT Size"]
            AutoSearchBtn["IDC_BTN_IATAUTOSEARCH"]
            GetImportsBtn["IDC_BTN_GETIMPORTS"]
        end
        
        subgraph "Actions"
            AutotraceBtn["IDC_BTN_AUTOTRACE"]
        end
        
        subgraph "Dump Operations"
            DumpBtn["IDC_BTN_DUMP"]
            RebuildBtn["IDC_BTN_PEREBUILD"]
            FixDumpBtn["IDC_BTN_FIXDUMP"]
        end
        
        subgraph "Logging"
            ListLog["IDC_LIST_LOG<br/>Log Output"]
        end
    end
```

Sources: [Scylla/MainGui.rc:115-164](), [Scylla/resource.h:47-85]()

### Key Controls

The main window contains several specialized controls:

| Control | Type | Purpose |
|---------|------|---------|
| `TreeImports` | `CMultiSelectTreeViewCtrl` | Displays import tree with DLLs and functions |
| `ComboProcessList` | `CComboBox` | Lists running processes for attachment |
| `EditOEPAddress` | `CHexEdit<DWORD_PTR>` | Original Entry Point address input |
| `EditIATAddress` | `CHexEdit<DWORD_PTR>` | Import Address Table location |
| `EditIATSize` | `CHexEdit<DWORD>` | Size of the IAT in bytes |
| `ListLog` | `CListBox` | Displays operation logs and messages |
| `StatusBar` | `CStatusBarCtrl` | Shows import counts and process information |

Sources: [Scylla/MainGui.h:175-181](), [Scylla/MainGui.h:183-188]()

## Dialog Data Exchange and Message Handling

The `MainGui` class uses WTL's Dialog Data Exchange (DDX) system to manage control initialization and message routing:

```mermaid
graph LR
    subgraph "Message Flow"
        WinMsg["Windows Messages"]
        MsgMap["BEGIN_MSG_MAP_EX"]
        Handlers["Message Handlers"]
        Actions["Action Methods"]
    end
    
    subgraph "DDX System"
        DDXMap["BEGIN_DDX_MAP"]
        Controls["Control Wrappers"]
        Subclass["Control Subclassing"]
    end
    
    WinMsg --> MsgMap
    MsgMap --> Handlers
    Handlers --> Actions
    
    DDXMap --> Controls
    Controls --> Subclass
```

The message map handles various types of events:
- **Window messages**: `WM_INITDIALOG`, `WM_DESTROY`, `WM_SIZE`, `WM_CONTEXTMENU`
- **Control notifications**: Tree view double-clicks, combo box selections
- **Command messages**: Button clicks, menu selections

Sources: [Scylla/MainGui.h:36-105](), [Scylla/MainGui.h:51-94]()

## Secondary Dialogs

Scylla provides several specialized dialogs for specific operations:

### Dialog Overview

| Dialog | Resource ID | Purpose |
|--------|-------------|---------|
| `PickDllGui` | `IDD_DLG_PICKDLL` | Select DLL from loaded modules |
| `OptionsGui` | `IDD_DLG_OPTIONS` | Configure application settings |
| `DisassemblerGui` | `IDD_DLG_DISASSEMBLER` | Disassemble code at specific addresses |
| `DumpMemoryGui` | `IDD_DLG_DUMPMEMORY` | Dump process memory regions |
| `DumpSectionGui` | `IDD_DLG_DUMPSECTION` | Dump specific PE sections |
| `PickApiGui` | `IDD_DLG_PICKAPI` | Select API functions with filtering |
| `AboutGui` | `IDD_DLG_ABOUT` | Application information and credits |

Sources: [Scylla/MainGui.rc:169-441](), [Scylla/resource.h:10-44]()

### Context Menu System

The interface provides context-sensitive menus for different areas:

```mermaid
graph TB
    subgraph "Context Menus"
        ImportMenu["IDR_MENU_IMPORTS<br/>Import Tree Context"]
        DisMenu["IDR_MENU_DISASSEMBLER<br/>Disassembler Context"]
        LogMenu["IDR_MENU_LOG<br/>Log Context"]
    end
    
    subgraph "Import Menu Actions"
        Invalidate["Invalidate"]
        Disassemble["Disassemble"]
        CutThunk["Cut Thunk"]
        DeleteNode["Delete Tree Node"]
        ExpandAll["Expand All Nodes"]
        CollapseAll["Collapse All Nodes"]
    end
    
    subgraph "Disassembler Menu Actions"
        Follow["Follow"]
        DisHere["Disassemble Here"]
        CopyAddr["Copy Address"]
        CopySize["Copy Size"]
        CopyOpcodes["Copy OpCodes"]
        CopyInstr["Copy Instructions"]
    end
    
    ImportMenu --> Invalidate
    ImportMenu --> Disassemble
    ImportMenu --> CutThunk
    ImportMenu --> DeleteNode
    ImportMenu --> ExpandAll
    ImportMenu --> CollapseAll
    
    DisMenu --> Follow
    DisMenu --> DisHere
    DisMenu --> CopyAddr
    DisMenu --> CopySize
    DisMenu --> CopyOpcodes
    DisMenu --> CopyInstr
```

Sources: [Scylla/MainGui.rc:733-805](), [Scylla/resource.h:245-287]()

## Window Resizing and Layout

The interface supports dynamic resizing using WTL's `CDialogResize` mixin. Controls are configured to resize, move, or stay fixed as the window changes size:

### Resize Behavior

- **Size with window**: Import tree, log list, process combo box
- **Move with window**: Action buttons, dump controls, status information
- **Fixed position**: Static labels and group boxes

The resize map ensures that the import tree remains the primary focus as it grows to fill available space, while keeping critical controls accessible.

Sources: [Scylla/MainGui.h:110-141]()

## Keyboard Shortcuts

The application provides keyboard accelerators for common operations:

| Shortcut | Action | Command ID |
|----------|---------|------------|
| `Ctrl+S` | Save Tree | `ID_IMPORTS_SAVETREE` |
| `Ctrl+O` | Load Tree | `ID_IMPORTS_LOADTREE` |
| `Ctrl+D` | Dump | `ID_FILE_DUMP` |
| `Ctrl+R` | PE Rebuild | `ID_FILE_PEREBUILD` |
| `Ctrl+F` | Fix Dump | `ID_FILE_FIXDUMP` |
| `Ctrl+T` | Autotrace | `ID_TRACE_AUTOTRACE` |
| `Ctrl+I` | IAT Autosearch | `IDC_BTN_IATAUTOSEARCH` |
| `Ctrl+G` | Get Imports | `IDC_BTN_GETIMPORTS` |

Sources: [Scylla/MainGui.rc:821-841]()

---

# Page: Main Interface

# Main Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/MainGui.cpp](Scylla/MainGui.cpp)
- [Scylla/MainGui.rc](Scylla/MainGui.rc)
- [Scylla/resource.h](Scylla/resource.h)

</details>



This document covers the primary user interface window of Scylla, implemented by the `MainGui` class. This serves as the central control hub where users attach to processes, configure IAT settings, view import trees, and execute analysis operations. For information about specific import management functionality, see [Import Management Interface](#4.2). For configuration dialogs, see [Configuration and Options](#4.3).

## Main Window Architecture

The main interface is implemented as a dialog-based application using the Windows Template Library (WTL). The primary dialog resource `IDD_DLG_MAIN` defines the layout, while the `MainGui` class handles all user interactions and coordinates with the underlying analysis engine.

```mermaid
graph TB
    subgraph "MainGui Dialog (IDD_DLG_MAIN)"
        PL["Process List\n(IDC_CBO_PROCESSLIST)"]
        PD["Pick DLL Button\n(IDC_BTN_PICKDLL)"]
        
        subgraph "IAT Info Group"
            OEP["OEP Address\n(IDC_EDIT_OEPADRESS)"]
            IAT["IAT Address\n(IDC_EDIT_IATADDRESS)"]
            SIZE["IAT Size\n(IDC_EDIT_IATSIZE)"]
            AS["IAT Autosearch\n(IDC_BTN_IATAUTOSEARCH)"]
            GI["Get Imports\n(IDC_BTN_GETIMPORTS)"]
        end
        
        subgraph "Import Tree Area"
            IT["Import Tree\n(IDC_TREE_IMPORTS)"]
            INV["Show Invalid\n(IDC_BTN_INVALIDIMPORTS)"]
            SUS["Show Suspect\n(IDC_BTN_SUSPECTIMPORTS)"]
            CLR["Clear\n(IDC_BTN_CLEARIMPORTS)"]
        end
        
        subgraph "Actions Group"
            AT["Autotrace\n(IDC_BTN_AUTOTRACE)"]
        end
        
        subgraph "Dump Group"
            DMP["Dump\n(IDC_BTN_DUMP)"]
            PR["PE Rebuild\n(IDC_BTN_PEREBUILD)"]
            FD["Fix Dump\n(IDC_BTN_FIXDUMP)"]
        end
        
        subgraph "Log Area"
            LOG["Log List\n(IDC_LIST_LOG)"]
        end
        
        SB["Status Bar\n(IDC_STATUS_BAR)"]
    end
```

Sources: [Scylla/MainGui.rc:103-165]()

## Core UI Components

### Process Selection Area

The process selection area allows users to choose target processes and modules for analysis. The main control is a combo box that lists all running processes with their PID, filename, and full path.

```mermaid
graph LR
    PL[ComboProcessList] --> PH[processSelectedActionHandler]
    PD[PickDLL] --> PDH[pickDllActionHandler]
    PH --> PAH[ProcessAccessHelp]
    PH --> AR[ApiReader]
    PDH --> PDLG[PickDllGui]
```

The process list is populated by calling `fillProcessListComboBox()` which uses `Scylla::processLister.getProcessListSnapshotNative()` to enumerate running processes. When a process is selected, `processSelectedActionHandler()` opens a handle to the process and initializes the module enumeration.

Sources: [Scylla/MainGui.cpp:646-657](), [Scylla/MainGui.cpp:595-644]()

### IAT Information Controls

The IAT (Import Address Table) information section contains the core addressing information needed for import reconstruction:

| Control | Purpose | Type |
|---------|---------|------|
| OEP Address | Original Entry Point address | Edit box (hex) |
| IAT Address | Virtual address of IAT | Edit box (hex) |
| IAT Size | Size of IAT in bytes | Edit box (hex) |

These controls use custom edit controls that support hexadecimal input through `EditOEPAddress.SetValue()`, `EditIATAddress.SetValue()`, and `EditIATSize.SetValue()` methods.

Sources: [Scylla/MainGui.rc:133-143](), [Scylla/MainGui.cpp:826-894]()

### Status Bar Integration

The status bar provides real-time feedback about the analysis state, showing import counts, validation status, and current module information:

```mermaid
graph TB
    SB[StatusBar] --> PC["Part Count\n(PART_COUNT)"]
    SB --> PI["Part Invalid\n(PART_INVALID)"]
    SB --> PIB["Part ImageBase\n(PART_IMAGEBASE)"]
    SB --> PM["Part Module\n(PART_MODULE)"]
    
    PC --> IC[hIconCheck]
    PI --> IE[hIconError]
    
    US[updateStatusBar] --> IH[importsHandling]
    US --> SP[selectedProcess]
```

The status bar is configured with four parts and updates automatically when import data changes. Icons indicate the validation state of imports (check mark for valid, error icon for invalid imports).

Sources: [Scylla/MainGui.cpp:402-421](), [Scylla/MainGui.cpp:423-471]()

## User Interaction Patterns

### Menu Integration

The main window integrates a comprehensive menu system that provides access to all major functionality:

```mermaid
graph TB
    MB[MenuBar] --> FM[File Menu]
    MB --> IM[Imports Menu]
    MB --> TM[Trace Menu]
    MB --> MM[Misc Menu]
    MB --> HM[Help Menu]
    
    FM --> D[Dump]
    FM --> DM[Dump Memory]
    FM --> DS[Dump Section]
    FM --> PR[PE Rebuild]
    FM --> FD[Fix Dump]
    
    IM --> SI[Show Invalid]
    IM --> SS[Show Suspect]
    IM --> ST[Save Tree]
    IM --> LT[Load Tree]
    
    MM --> DI[DLL Injection]
    MM --> DA[Disassembler]
    MM --> OP[Options]
```

Plugin menus are dynamically populated by `appendPluginListToMenu()` which enumerates both Scylla and ImpREC plugins and adds them to the import menu structure.

Sources: [Scylla/MainGui.rc:645-729](), [Scylla/MainGui.cpp:1091-1123]()

### Keyboard Shortcuts

The application supports keyboard accelerators for common operations:

| Key Combination | Action | Handler |
|-----------------|--------|---------|
| Ctrl+S | Save Tree | `ID_IMPORTS_SAVETREE` |
| Ctrl+O | Load Tree | `ID_IMPORTS_LOADTREE` |
| Ctrl+D | Dump | `ID_FILE_DUMP` |
| Ctrl+R | PE Rebuild | `ID_FILE_PEREBUILD` |
| Ctrl+F | Fix Dump | `ID_FILE_FIXDUMP` |
| Ctrl+I | IAT Autosearch | `IDC_BTN_IATAUTOSEARCH` |
| Ctrl+G | Get Imports | `IDC_BTN_GETIMPORTS` |

Sources: [Scylla/MainGui.rc:821-841](), [Scylla/MainGui.cpp:56-67]()

### Context Menu Support

The interface provides context-sensitive menus for the import tree and log list:

```mermaid
graph LR
    IT[TreeImports] --> CM[DisplayContextMenuImports]
    LL[ListLog] --> LCM[DisplayContextMenuLog]
    
    CM --> SMI[SetupImportsMenuItems]
    CM --> HM[hMenuImports]
    
    LCM --> HML[hMenuLog]
    
    SMI --> VAL[Validation Logic]
    VAL --> EN[Enable/Disable Items]
```

The context menu items are dynamically enabled/disabled based on the current selection state and item type (module vs. import).

Sources: [Scylla/MainGui.cpp:968-1059](), [Scylla/MainGui.cpp:1061-1089]()

## Integration with Analysis Engine

### Process Analysis Coordination

The main interface coordinates with the core analysis components through well-defined interaction patterns:

```mermaid
graph TB
    MG[MainGui] --> PAH[ProcessAccessHelp]
    MG --> AR[ApiReader]
    MG --> IH[ImportsHandling]
    MG --> IAS[IATSearch]
    MG --> IARS[IATReferenceScan]
    
    PAH --> PM[Process Memory]
    AR --> ML[Module List]
    IH --> IT[Import Tree Display]
    
    IAS --> ADDR[IAT Address Discovery]
    IARS --> DI[Direct Import Analysis]
    
    MG --> LOG[Scylla::windowLog]
```

The GUI acts as an orchestrator, calling into analysis components and updating the display based on results. All major operations log their progress to the integrated log window.

Sources: [Scylla/MainGui.cpp:826-966](), [Scylla/MainGui.cpp:896-966]()

### File Operations Integration

File operations are handled through standardized dialog patterns and coordinated with the underlying PE analysis systems:

```mermaid
graph LR
    FD[File Dialogs] --> SF[showFileDialog]
    SF --> OFN[OPENFILENAME]
    
    DUMP[Dump Operations] --> PP[PeParser]
    REBUILD[Rebuild Operations] --> IR[ImportRebuilder]
    
    TREE[Tree Operations] --> TIE[TreeImportExport]
    
    PP --> FILE[Output Files]
    IR --> FILE
    TIE --> XML[XML Files]
```

The interface provides consistent file dialogs with appropriate filters for different operation types (executables, DLLs, XML files, memory dumps).

Sources: [Scylla/MainGui.cpp:473-514](), [Scylla/MainGui.cpp:1212-1448]()

---

# Page: Import Management Interface

# Import Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ImportsHandling.cpp](Scylla/ImportsHandling.cpp)
- [Scylla/ImportsHandling.h](Scylla/ImportsHandling.h)
- [Scylla/MainGui.cpp](Scylla/MainGui.cpp)

</details>



The Import Management Interface provides a hierarchical tree view for displaying, filtering, and editing import address table (IAT) data within Scylla. This interface allows users to visualize the relationship between imported modules and their individual API functions, validate import data, and perform various editing operations on the import tree structure.

For information about the underlying IAT discovery and analysis processes, see [Import Address Table Management](#6). For details about the main application window layout, see [Main Interface](#4.1).

## Tree View Structure

The import management interface centers around a hierarchical tree view control that organizes import data in a two-level structure. The tree displays import modules (DLLs) as parent nodes, with individual API imports as child nodes under each module.

```mermaid
graph TD
    TreeImports["TreeImports Control<br/>(CMultiSelectTreeViewCtrl)"]
    
    subgraph "Module Level (Parent Nodes)"
        ModuleNode1["kernel32.dll (5)<br/>FThunk: 00401000"]
        ModuleNode2["user32.dll (3)<br/>FThunk: 00401028"]
        ModuleNode3["ntdll.dll (8)<br/>FThunk: 00401040"]
    end
    
    subgraph "Import Level (Child Nodes)"
        Import1["rva: 00401000 mod: kernel32.dll ord: 0123 name: GetProcAddress"]
        Import2["rva: 00401004 mod: kernel32.dll ord: 0089 name: LoadLibraryA"]
        Import3["rva: 00401008 mod: kernel32.dll ord: 0156 name: VirtualAlloc"]
        Import4["rva: 00401028 mod: user32.dll ord: 0234 name: MessageBoxA"]
        Import5["rva: 0040102C mod: user32.dll ord: 0189 name: GetWindowTextA"]
    end
    
    TreeImports --> ModuleNode1
    TreeImports --> ModuleNode2
    TreeImports --> ModuleNode3
    
    ModuleNode1 --> Import1
    ModuleNode1 --> Import2
    ModuleNode1 --> Import3
    ModuleNode2 --> Import4
    ModuleNode2 --> Import5
```

**Sources:** [Scylla/ImportsHandling.cpp:229-261](), [Scylla/ImportsHandling.cpp:271-301]()

The tree structure is managed by the `ImportsHandling` class, which maintains the relationship between tree view items and the underlying data structures through the `itemData` hash map.

## Data Structure Mapping

The tree view interface maps directly to core data structures that represent the import information:

```mermaid
graph LR
    subgraph "UI Layer"
        TreeItem["CTreeItem<br/>(Tree Node)"]
        TreeIcons["TreeIcons<br/>(CImageList)"]
    end
    
    subgraph "Data Layer"
        ItemData["TreeItemData<br/>(Hash Map Entry)"]
        ModuleThunk["ImportModuleThunk<br/>(Module Data)"]
        ImportThunk["ImportThunk<br/>(Import Data)"]
    end
    
    subgraph "Icon States"
        IconCheck["iconCheck<br/>(Valid Import)"]
        IconWarning["iconWarning<br/>(Suspect Import)"]
        IconError["iconError<br/>(Invalid Import)"]
    end
    
    TreeItem --> ItemData
    ItemData --> ModuleThunk
    ItemData --> ImportThunk
    
    TreeIcons --> IconCheck
    TreeIcons --> IconWarning
    TreeIcons --> IconError
    
    TreeItem --> TreeIcons
```

**Sources:** [Scylla/ImportsHandling.h:59-67](), [Scylla/ImportsHandling.h:83-87](), [Scylla/ImportsHandling.cpp:52-74]()

## Import Display and Status Indicators

The tree view uses visual indicators to communicate the status of imports and modules. Each tree item displays an icon and formatted text that provides detailed information about the import.

| Icon Type | Status | Description |
|-----------|--------|-------------|
| Check (Green) | Valid | Import has been successfully resolved |
| Warning (Yellow) | Suspect | Import appears valid but may be questionable |
| Error (Red) | Invalid | Import could not be resolved or is corrupted |

The text format for module nodes displays: `{ModuleName} ({Count}) FThunk: {FirstThunkAddress}`
The text format for import nodes displays: `rva: {RVA} mod: {ModuleName} ord: {Ordinal} name: {APIName}`

**Sources:** [Scylla/ImportsHandling.cpp:418-452](), [Scylla/ImportsHandling.cpp:454-483]()

## User Interaction Handling

The interface supports multiple interaction methods for navigating and manipulating the import tree:

```mermaid
graph TD
    subgraph "User Interactions"
        DoubleClick["Double Click<br/>OnTreeImportsDoubleClick"]
        KeyPress["Key Press<br/>OnTreeImportsKeyDown"]
        ContextMenu["Right Click<br/>DisplayContextMenuImports"]
    end
    
    subgraph "Actions"
        PickAPI["pickApiActionHandler<br/>(Edit Import)"]
        DeleteImport["deleteSelectedImportsActionHandler<br/>(Remove Import)"]
        InvalidateImport["invalidateSelectedImportsActionHandler<br/>(Mark Invalid)"]
        Disassemble["startDisassemblerGui<br/>(View Assembly)"]
    end
    
    subgraph "Key Mappings"
        ReturnKey["VK_RETURN → Edit Import"]
        DeleteKey["VK_DELETE → Delete Import"]
    end
    
    DoubleClick --> PickAPI
    KeyPress --> ReturnKey
    KeyPress --> DeleteKey
    ContextMenu --> DeleteImport
    ContextMenu --> InvalidateImport
    ContextMenu --> Disassemble
    
    ReturnKey --> PickAPI
    DeleteKey --> DeleteImport
```

**Sources:** [Scylla/MainGui.cpp:197-233](), [Scylla/MainGui.cpp:989-1059]()

## Filtering and Selection Operations

The import management interface provides filtering capabilities to help users identify problematic imports:

```mermaid
graph LR
    subgraph "Filter Functions"
        ShowInvalid["showInvalidImportsActionHandler"]
        ShowSuspect["showSuspectImportsActionHandler"]
        SelectImports["selectImports(invalid, suspect)"]
    end
    
    subgraph "Selection Criteria"
        Invalid["invalid = true<br/>valid = false"]
        Suspect["suspect = true<br/>valid = true"]
    end
    
    subgraph "Tree Operations"
        SelectAll["SelectAllItems(FALSE)"]
        SelectItem["SelectItem(item, TRUE)"]
        EnsureVisible["EnsureVisible()"]
    end
    
    ShowInvalid --> SelectImports
    ShowSuspect --> SelectImports
    SelectImports --> Invalid
    SelectImports --> Suspect
    
    SelectImports --> SelectAll
    SelectImports --> SelectItem
    SelectImports --> EnsureVisible
```

**Sources:** [Scylla/MainGui.cpp:721-731](), [Scylla/ImportsHandling.cpp:303-331]()

## Import Editing Operations

The interface provides several operations for modifying import data:

| Operation | Function | Description |
|-----------|----------|-------------|
| Edit Import | `setImport()` | Modify import details (module, API name, ordinal) |
| Invalidate Import | `invalidateImport()` | Mark single import as invalid |
| Invalidate Module | `invalidateModule()` | Mark entire module as invalid |
| Cut Import | `cutImport()` | Remove single import from tree |
| Cut Module | `cutModule()` | Remove entire module from tree |

```mermaid
graph TD
    subgraph "Edit Operations"
        SetImport["setImport<br/>(Update Import Data)"]
        InvalidateImport["invalidateImport<br/>(Mark as Invalid)"]
        CutImport["cutImport<br/>(Remove Import)"]
    end
    
    subgraph "Module Operations"
        InvalidateModule["invalidateModule<br/>(Mark Module Invalid)"]
        CutModule["cutModule<br/>(Remove Module)"]
    end
    
    subgraph "Tree Updates"
        UpdateImport["updateImportInTreeView"]
        UpdateModule["updateModuleInTreeView"]
        UpdateCounts["updateCounts"]
    end
    
    SetImport --> UpdateImport
    InvalidateImport --> UpdateImport
    InvalidateImport --> UpdateModule
    InvalidateModule --> UpdateModule
    CutImport --> UpdateCounts
    CutModule --> UpdateCounts
    
    UpdateImport --> UpdateCounts
    UpdateModule --> UpdateCounts
```

**Sources:** [Scylla/ImportsHandling.cpp:333-546](), [Scylla/ImportsHandling.cpp:381-416]()

## Context Menu System

The tree view provides context-sensitive menus with operations specific to the selected item type:

```mermaid
graph TD
    subgraph "Context Menu Items"
        MenuInvalidate["ID__INVALIDATE<br/>(Invalidate Item)"]
        MenuDisassemble["ID__DISASSEMBLE<br/>(View Assembly)"]
        MenuCutThunk["ID__CUTTHUNK<br/>(Remove Import)"]
        MenuDeleteNode["ID__DELETETREENODE<br/>(Remove Module)"]
        MenuExpand["ID__EXPANDALLNODES<br/>(Expand All)"]
        MenuCollapse["ID__COLLAPSEALLNODES<br/>(Collapse All)"]
    end
    
    subgraph "Menu Availability"
        ImportOnly["Import Selected<br/>(isImport = true)"]
        ItemOnly["Any Item Selected<br/>(isItem = true)"]
        Always["Always Available"]
    end
    
    subgraph "Plugin Support"
        PluginMenu["Plugin Menu Items<br/>(PLUGIN_MENU_BASE_ID)"]
        ScyllaPlugins["Scylla Plugins"]
        ImprecPlugins["ImpREC Plugins"]
    end
    
    MenuDisassemble --> ImportOnly
    MenuCutThunk --> ImportOnly
    MenuInvalidate --> ItemOnly
    MenuDeleteNode --> ItemOnly
    MenuExpand --> Always
    MenuCollapse --> Always
    
    PluginMenu --> ScyllaPlugins
    PluginMenu --> ImprecPlugins
```

**Sources:** [Scylla/MainGui.cpp:968-988](), [Scylla/MainGui.cpp:1032-1056](), [Scylla/MainGui.cpp:1091-1123]()

## Tree Management and Navigation

The interface provides utilities for managing the overall tree structure:

| Function | Purpose | Key Binding |
|----------|---------|-------------|
| `expandAllTreeNodes()` | Expand all module nodes | Context menu |
| `collapseAllTreeNodes()` | Collapse all module nodes | Context menu |
| `clearAllImports()` | Remove all imports from tree | Button/Menu |
| `displayAllImports()` | Refresh tree display | Automatic |

The tree view automatically updates its display when the underlying import data changes, ensuring consistency between the data model and the visual representation.

**Sources:** [Scylla/ImportsHandling.cpp:798-821](), [Scylla/ImportsHandling.cpp:263-269](), [Scylla/MainGui.cpp:562-566]()

---

# Page: Configuration and Options

# Configuration and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/MainGui.rc](Scylla/MainGui.rc)
- [Scylla/OptionsGui.cpp](Scylla/OptionsGui.cpp)
- [Scylla/OptionsGui.h](Scylla/OptionsGui.h)

</details>



This document covers Scylla's configuration system and the options dialog interface that allows users to customize the tool's behavior across various aspects of PE analysis, import reconstruction, and process manipulation.

For information about the main application interface controls, see [Main Interface](#4.1). For details about configuration persistence and serialization, see [Configuration Management](#10.1).

## Overview

Scylla provides an extensive configuration system that allows users to customize behavior across multiple functional areas including IAT rebuilding, PE file operations, DLL injection, and process analysis. The configuration is managed through a centralized options dialog accessible via the main interface menu.

The configuration system consists of two main components:
- **OptionsGui** - The dialog interface for modifying settings
- **ConfigurationHolder** - The backend storage and persistence system

Sources: [Scylla/OptionsGui.h:1-84](), [Scylla/OptionsGui.cpp:1-73]()

## Options Dialog Architecture

### Dialog Implementation Structure

```mermaid
classDiagram
    class OptionsGui {
        +IDD_DLG_OPTIONS
        +OnInitDialog()
        +OnOK()
        +OnCancel()
        +loadOptions()
        +saveOptions()
        -iatSectionName[9]
        -updateHeaderChecksum
        -createBackup
        -dllInjectionAutoUnload
        -usePEHeaderFromDisk
        -debugPrivilege
        -removeDosHeaderStub
        -fixIatAndOep
        -suspendProcessForDumping
        -oftSupport
        -useAdvancedIatSearch
        -scanDirectImports
        -fixDirectImportsNormal
        -fixDirectImportsUniversal
        -createNewIatInSection
        -dontCreateNewSection
        -readApisAlwaysFromDisk
    }
    
    class CDialogImpl {
        <<WTL Base>>
    }
    
    class CWinDataExchange {
        <<WTL DDX>>
    }
    
    class ConfigurationHolder {
        +setBool()
        +getBool()
        +setString()
        +getString()
        +saveConfiguration()
    }
    
    OptionsGui --|> CDialogImpl
    OptionsGui --|> CWinDataExchange
    OptionsGui --> ConfigurationHolder : "loads/saves to"
```

The `OptionsGui` class inherits from WTL dialog classes and uses Data Exchange (DDX) to automatically map dialog controls to member variables.

Sources: [Scylla/OptionsGui.h:14-84](), [Scylla/OptionsGui.cpp:4-28]()

### Dialog Data Exchange Mapping

```mermaid
flowchart LR
    subgraph "Dialog Controls"
        IDC_OPTIONS_SECTIONNAME["IDC_OPTIONS_SECTIONNAME"]
        IDC_CHECK_HEADER_CHECKSUM["IDC_CHECK_HEADER_CHECKSUM"]
        IDC_CHECK_CREATE_BACKUP["IDC_CHECK_CREATE_BACKUP"]
        IDC_CHECK_UNLOAD_DLL["IDC_CHECK_UNLOAD_DLL"]
        IDC_CHECK_PE_HEADER_FROM_DISK["IDC_CHECK_PE_HEADER_FROM_DISK"]
        IDC_CHECK_DEBUG_PRIVILEGES["IDC_CHECK_DEBUG_PRIVILEGES"]
        IDC_CHECK_REMOVE_DOS_STUB["IDC_CHECK_REMOVE_DOS_STUB"]
        IDC_CHECK_FIX_IAT_AND_OEP["IDC_CHECK_FIX_IAT_AND_OEP"]
        IDC_CHECK_SUSPEND_PROCESS["IDC_CHECK_SUSPEND_PROCESS"]
        IDC_CHECKOFTSUPPORT["IDC_CHECKOFTSUPPORT"]
        IDC_CHECK_USEADVANCEDIATSEARCH["IDC_CHECK_USEADVANCEDIATSEARCH"]
        IDC_SCANDIRECTIMPORT["IDC_SCANDIRECTIMPORT"]
        IDC_FIXDIRECTIMPORTSNORMAL["IDC_FIXDIRECTIMPORTSNORMAL"]
        IDC_FIXDIRECTIMPORTSUNIVERSAL["IDC_FIXDIRECTIMPORTSUNIVERSAL"]
        IDC_NEWIATINSECTION["IDC_NEWIATINSECTION"]
        IDC_CHECKNOSECTION["IDC_CHECKNOSECTION"]
        IDC_CHECKAPIALWAYSDISK["IDC_CHECKAPIALWAYSDISK"]
    end
    
    subgraph "Member Variables"
        iatSectionName["iatSectionName"]
        updateHeaderChecksum["updateHeaderChecksum"]
        createBackup["createBackup"]
        dllInjectionAutoUnload["dllInjectionAutoUnload"]
        usePEHeaderFromDisk["usePEHeaderFromDisk"]
        debugPrivilege["debugPrivilege"]
        removeDosHeaderStub["removeDosHeaderStub"]
        fixIatAndOep["fixIatAndOep"]
        suspendProcessForDumping["suspendProcessForDumping"]
        oftSupport["oftSupport"]
        useAdvancedIatSearch["useAdvancedIatSearch"]
        scanDirectImports["scanDirectImports"]
        fixDirectImportsNormal["fixDirectImportsNormal"]
        fixDirectImportsUniversal["fixDirectImportsUniversal"]
        createNewIatInSection["createNewIatInSection"]
        dontCreateNewSection["dontCreateNewSection"]
        readApisAlwaysFromDisk["readApisAlwaysFromDisk"]
    end
    
    IDC_OPTIONS_SECTIONNAME --> iatSectionName
    IDC_CHECK_HEADER_CHECKSUM --> updateHeaderChecksum
    IDC_CHECK_CREATE_BACKUP --> createBackup
    IDC_CHECK_UNLOAD_DLL --> dllInjectionAutoUnload
    IDC_CHECK_PE_HEADER_FROM_DISK --> usePEHeaderFromDisk
    IDC_CHECK_DEBUG_PRIVILEGES --> debugPrivilege
    IDC_CHECK_REMOVE_DOS_STUB --> removeDosHeaderStub
    IDC_CHECK_FIX_IAT_AND_OEP --> fixIatAndOep
    IDC_CHECK_SUSPEND_PROCESS --> suspendProcessForDumping
    IDC_CHECKOFTSUPPORT --> oftSupport
    IDC_CHECK_USEADVANCEDIATSEARCH --> useAdvancedIatSearch
    IDC_SCANDIRECTIMPORT --> scanDirectImports
    IDC_FIXDIRECTIMPORTSNORMAL --> fixDirectImportsNormal
    IDC_FIXDIRECTIMPORTSUNIVERSAL --> fixDirectImportsUniversal
    IDC_NEWIATINSECTION --> createNewIatInSection
    IDC_CHECKNOSECTION --> dontCreateNewSection
    IDC_CHECKAPIALWAYSDISK --> readApisAlwaysFromDisk
```

The DDX system automatically handles the mapping between UI controls and class member variables through the `BEGIN_DDX_MAP` macros.

Sources: [Scylla/OptionsGui.h:19-38]()

## Configuration Categories

### IAT Rebuilder Options

| Option | Configuration Key | Description |
|--------|-------------------|-------------|
| Section Name | `IAT_SECTION_NAME` | Custom name for the IAT section (max 8 chars) |

The IAT section name is limited to `IMAGE_SIZEOF_SHORT_NAME` characters as enforced by the edit control.

Sources: [Scylla/OptionsGui.cpp:9](), [Scylla/MainGui.rc:251-255]()

### PE Rebuilder Options

| Option | Configuration Key | Description |
|--------|-------------------|-------------|
| Update Header Checksum | `UPDATE_HEADER_CHECKSUM` | Recalculate PE header checksum |
| Create Backup | `CREATE_BACKUP` | Create backup files before modification |
| Remove DOS Header Stub | `REMOVE_DOS_HEADER_STUB` | Strip DOS stub from PE files |
| Fix IAT and OEP | `IAT_FIX_AND_OEP_FIX` | Apply IAT and entry point fixes |
| New IAT | `CREATE_NEW_IAT_IN_SECTION` | Create new IAT in separate section |
| Don't Create New Section | `DONT_CREATE_NEW_SECTION` | Avoid creating new PE sections |

Sources: [Scylla/MainGui.rc:257-261](), [Scylla/OptionsGui.cpp:32-48]()

### DLL Injection Options

| Option | Configuration Key | Description |
|--------|-------------------|-------------|
| Unload DLL After Injection | `DLL_INJECTION_AUTO_UNLOAD` | Automatically unload injected DLLs |

Sources: [Scylla/MainGui.rc:265-267](), [Scylla/OptionsGui.cpp:35]()

### Miscellaneous Options

| Option | Configuration Key | Description |
|--------|-------------------|-------------|
| Use PE Header from Disk | `USE_PE_HEADER_FROM_DISK` | Read PE headers from disk instead of memory |
| Enable Debug Privileges | `DEBUG_PRIVILEGE` | Enable debug privileges for process access |
| Suspend Process for Dumping | `SUSPEND_PROCESS_FOR_DUMPING` | Suspend target process during memory dumps |
| Use OriginalFirstThunk | `OriginalFirstThunk_SUPPORT` | Support for OriginalFirstThunk in imports |
| Use Advanced IAT Search | `USE_ADVANCED_IAT_SEARCH` | Enable advanced IAT detection algorithms |
| Scan for Direct Imports | `SCAN_DIRECT_IMPORTS` | Detect direct API calls |
| Fix Direct Imports Normal | `FIX_DIRECT_IMPORTS_NORMAL` | Standard direct import fixing |
| Fix Direct Imports Universal | `FIX_DIRECT_IMPORTS_UNIVERSAL` | Universal direct import fixing |
| Read APIs Always from Disk | `APIS_ALWAYS_FROM_DISK` | Always read API information from disk |

Sources: [Scylla/MainGui.rc:269-315](), [Scylla/OptionsGui.cpp:32-48]()

## Configuration Data Flow

### Options Dialog Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant OptionsGui
    participant ConfigurationHolder as "Scylla::config"
    
    User->>OptionsGui: Open Options Dialog
    OptionsGui->>OptionsGui: OnInitDialog()
    OptionsGui->>OptionsGui: loadOptions()
    OptionsGui->>ConfigurationHolder: getBool()/getString()
    ConfigurationHolder-->>OptionsGui: Current values
    OptionsGui->>OptionsGui: DoDataExchange(DDX_LOAD)
    OptionsGui-->>User: Display current settings
    
    User->>OptionsGui: Modify settings
    User->>OptionsGui: Click Accept
    OptionsGui->>OptionsGui: OnOK()
    OptionsGui->>OptionsGui: DoDataExchange(DDX_SAVE)
    OptionsGui->>OptionsGui: saveOptions()
    OptionsGui->>ConfigurationHolder: setBool()/setString()
    OptionsGui->>ConfigurationHolder: saveConfiguration()
    OptionsGui->>OptionsGui: EndDialog(0)
```

The dialog follows a standard load-modify-save pattern with automatic persistence to the configuration system.

Sources: [Scylla/OptionsGui.cpp:4-28](), [Scylla/OptionsGui.cpp:51-72]()

### Configuration Keys Mapping

```mermaid
flowchart TD
    subgraph "OptionsGui Variables"
        A[usePEHeaderFromDisk]
        B[debugPrivilege]
        C[createBackup]
        D[dllInjectionAutoUnload]
        E[updateHeaderChecksum]
        F[iatSectionName]
        G[removeDosHeaderStub]
        H[fixIatAndOep]
        I[suspendProcessForDumping]
        J[oftSupport]
        K[useAdvancedIatSearch]
        L[scanDirectImports]
        M[fixDirectImportsNormal]
        N[fixDirectImportsUniversal]
        O[createNewIatInSection]
        P[dontCreateNewSection]
        Q[readApisAlwaysFromDisk]
    end
    
    subgraph "Configuration Keys"
        A --> A1["USE_PE_HEADER_FROM_DISK"]
        B --> B1["DEBUG_PRIVILEGE"]
        C --> C1["CREATE_BACKUP"]
        D --> D1["DLL_INJECTION_AUTO_UNLOAD"]
        E --> E1["UPDATE_HEADER_CHECKSUM"]
        F --> F1["IAT_SECTION_NAME"]
        G --> G1["REMOVE_DOS_HEADER_STUB"]
        H --> H1["IAT_FIX_AND_OEP_FIX"]
        I --> I1["SUSPEND_PROCESS_FOR_DUMPING"]
        J --> J1["OriginalFirstThunk_SUPPORT"]
        K --> K1["USE_ADVANCED_IAT_SEARCH"]
        L --> L1["SCAN_DIRECT_IMPORTS"]
        M --> M1["FIX_DIRECT_IMPORTS_NORMAL"]
        N --> N1["FIX_DIRECT_IMPORTS_UNIVERSAL"]
        O --> O1["CREATE_NEW_IAT_IN_SECTION"]
        P --> P1["DONT_CREATE_NEW_SECTION"]
        Q --> Q1["APIS_ALWAYS_FROM_DISK"]
    end
```

Each GUI variable has a corresponding configuration key used for persistence.

Sources: [Scylla/OptionsGui.cpp:30-49](), [Scylla/OptionsGui.cpp:51-72]()

## Dialog Resource Definition

The options dialog is defined in the resource file with multiple grouped sections:

### Resource Structure

| Group | Controls | Purpose |
|-------|----------|---------|
| IAT Rebuilder | Section name edit control | IAT section naming |
| PE Rebuilder | Header checksum, backup checkboxes | PE file modification options |
| Dll Injection | Auto-unload checkbox | DLL injection behavior |
| Misc | Various analysis and process options | General tool behavior |

The dialog uses a modal frame style with standard Accept/Cancel buttons.

Sources: [Scylla/MainGui.rc:241-317]()

## Integration Points

### Access from Main Interface

The options dialog is accessible through the main application menu under **Misc → Options**, with the menu ID `ID_MISC_OPTIONS`.

Sources: [Scylla/MainGui.rc:715]()

### Configuration Persistence

When the user clicks Accept, the dialog:
1. Saves changes to member variables via DDX
2. Transfers values to the global `Scylla::config` object
3. Calls `saveConfiguration()` to persist changes
4. Closes the dialog

The configuration system handles automatic loading of saved settings on application startup.

Sources: [Scylla/OptionsGui.cpp:16-23]()

---

# Page: Utility Dialogs

# Utility Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/AboutGui.cpp](Scylla/AboutGui.cpp)
- [Scylla/AboutGui.h](Scylla/AboutGui.h)
- [Scylla/DisassemblerGui.cpp](Scylla/DisassemblerGui.cpp)
- [Scylla/DisassemblerGui.h](Scylla/DisassemblerGui.h)
- [Scylla/PickDllGui.cpp](Scylla/PickDllGui.cpp)
- [Scylla/PickDllGui.h](Scylla/PickDllGui.h)

</details>



This document covers the specialized utility dialogs that provide auxiliary functionality within Scylla's user interface. These dialogs supplement the main interface with focused tools for disassembly analysis, module selection, and application information. For information about the primary application interface, see [Main Interface](#4.1). For configuration dialogs, see [Configuration and Options](#4.3).

## Overview

Scylla provides several utility dialogs that offer specialized functionality beyond the main interface. These dialogs are modal windows that provide focused tools for specific tasks during the reverse engineering workflow.

### Dialog Architecture

```mermaid
graph TB
    subgraph "Main Application"
        MG["MainGui<br/>Primary Interface"]
    end
    
    subgraph "Utility Dialogs"
        DA["DisassemblerGui<br/>Memory Disassembly"]
        PD["PickDllGui<br/>Module Selection"] 
        AB["AboutGui<br/>Application Info"]
    end
    
    subgraph "Support Systems"
        AR["ApiReader<br/>API Resolution"]
        PAH["ProcessAccessHelp<br/>Memory Access"]
        ML["ModuleList<br/>Process Modules"]
    end
    
    MG -->|Launch| DA
    MG -->|Launch| PD
    MG -->|Launch| AB
    
    DA --> AR
    DA --> PAH
    PD --> ML
    
    style MG fill:#e1f5fe
    style DA fill:#f3e5f5
    style PD fill:#fff3e0
    style AB fill:#e8f5e8
```

**Sources:** [Scylla/DisassemblerGui.h:37-134](), [Scylla/PickDllGui.h:19-89](), [Scylla/AboutGui.h:14-114]()

## Disassembler Dialog

The `DisassemblerGui` class provides an interactive disassembly viewer for examining executable code at specific memory addresses within the target process.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `ListDisassembler` | `CListViewCtrl` | Main disassembly display |
| `EditAddress` | `CHexEdit<DWORD_PTR>` | Address input control |
| `addressHistory` | `std::vector<DWORD_PTR>` | Navigation history |
| `addressCommentList` | `std::vector<DisassemblerAddressComment>` | API/module comments |

### Disassembly Process Flow

```mermaid
flowchart TD
    A["User Input Address"] --> B["DisassemblerGui::disassembleNewAddress()"]
    B --> C["ProcessAccessHelp::readMemoryFromProcess()"]
    C --> D["ProcessAccessHelp::decomposeMemory()"]
    D --> E["ProcessAccessHelp::disassembleMemory()"]
    E --> F["Display in ListDisassembler"]
    
    F --> G["Generate Comments"]
    G --> H["ApiReader::getApiByVirtualAddress()"]
    H --> I["Show API Names"]
    
    G --> J["Check Module Boundaries"]
    J --> K["Show Module Names"]
    
    L["Context Menu"] --> M["Copy to Clipboard"]
    L --> N["Follow Jump/Call"]
    N --> B
    
    style B fill:#e1f5fe
    style F fill:#f3e5f5
    style I fill:#fff3e0
```

**Sources:** [Scylla/DisassemblerGui.cpp:134-148](), [Scylla/DisassemblerGui.cpp:187-234](), [Scylla/DisassemblerGui.cpp:339-393]()

### Instruction Analysis Features

The disassembler provides several analysis features:

- **Color Coding**: Instructions are color-coded based on type ([Scylla/DisassemblerGui.cpp:267-291]())
  - Red background: Non-decodable instructions
  - Aqua: Return instructions (`FC_RET`)
  - Yellow: Call instructions (`FC_CALL`) 
  - Lime green: Unconditional branches (`FC_UNC_BRANCH`)
  - Green yellow: Conditional branches (`FC_CND_BRANCH`)

- **API Resolution**: Comments show resolved API names using `ApiReader` ([Scylla/DisassemblerGui.cpp:452-464]())

- **Navigation**: History-based navigation with back/forward buttons ([Scylla/DisassemblerGui.cpp:150-174]())

**Sources:** [Scylla/DisassemblerGui.cpp:86-118](), [Scylla/DisassemblerGui.cpp:445-481]()

## DLL Picker Dialog

The `PickDllGui` class presents a sortable list of loaded modules in the target process, allowing users to select a specific DLL for analysis.

### Module Display Structure

```mermaid
graph LR
    subgraph "PickDllGui Dialog"
        A["ListDLLSelect<br/>CListViewCtrl"]
        B["Module Selection Logic"]
    end
    
    subgraph "Data Source"
        C["std::vector<ModuleInfo>"]
        D["ModuleInfo Properties"]
    end
    
    subgraph "Display Columns" 
        E["COL_NAME<br/>Filename"]
        F["COL_IMAGEBASE<br/>Base Address"] 
        G["COL_IMAGESIZE<br/>Size"]
        H["COL_PATH<br/>Full Path"]
    end
    
    C --> A
    D --> E
    D --> F  
    D --> G
    D --> H
    
    A --> B
    B --> I["Selected Module"]
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style I fill:#fff3e0
```

**Sources:** [Scylla/PickDllGui.cpp:75-114](), [Scylla/PickDllGui.h:62-67]()

### Selection and Sorting

The dialog supports multiple selection methods:
- Double-click on any module row ([Scylla/PickDllGui.cpp:46-58]())
- Single-click and OK button ([Scylla/PickDllGui.cpp:60-68]())
- Column header clicks for sorting ([Scylla/PickDllGui.cpp:25-44]())

The sorting algorithm compares modules based on the selected column:

| Column | Comparison Method |
|--------|------------------|
| Name | Case-insensitive string comparison |
| ImageBase | Numerical address comparison |
| ImageSize | Numerical size comparison |
| Path | Case-insensitive path comparison |

**Sources:** [Scylla/PickDllGui.cpp:117-144]()

## About Dialog

The `AboutGui` class displays application information, credits, and external links with integrated tooltips and link handling.

### Dialog Components

```mermaid
graph TB
    subgraph "AboutGui Layout"
        A["StaticTitle<br/>Application Name + Version"]
        B["Static Text Fields"]
        C["Hyperlink Controls"]
        D["Tooltip System"]
    end
    
    subgraph "Link Management"
        E["LinkVisit<br/>Community Links"]
        F["LinkDistorm<br/>Disassembler Library"]
        G["LinkWTL<br/>UI Framework"]
        H["LinkSilk<br/>Icon Package"]
        I["LinkTinyxml<br/>XML Library"]
        J["LinkLicense<br/>GPL License"]
    end
    
    subgraph "External Resources"
        K["German Reversing Newbies"]
        L["Seek n Destroy Forum"] 
        M["diStorm Library"]
        N["Windows Template Library"]
        O["Silk Icons"]
        P["TinyXML Project"]
        Q["GPL v3 License"]
    end
    
    A --> B
    B --> C
    C --> D
    
    C --> E
    C --> F
    C --> G 
    C --> H
    C --> I
    C --> J
    
    E --> K
    E --> L
    F --> M
    G --> N
    H --> O
    I --> P
    J --> Q
    
    style A fill:#e1f5fe
    style C fill:#f3e5f5
    style K fill:#fff3e0
```

**Sources:** [Scylla/AboutGui.cpp:73-105](), [Scylla/AboutGui.h:78-98]()

### Link Handling System

The about dialog implements a sophisticated link management system:

1. **Link Setup**: URLs are assigned to anchor points in the link text ([Scylla/AboutGui.cpp:107-115]())
2. **Tooltip Creation**: Each link gets a dedicated tooltip showing the target URL ([Scylla/AboutGui.cpp:117-124]())
3. **Click Handling**: Links open in the default browser via `ShellExecute` ([Scylla/AboutGui.cpp:61-66]())

The dialog showcases the dependencies and technologies used in Scylla:
- **diStorm**: Disassembly engine
- **WTL**: User interface framework  
- **TinyXML**: XML processing
- **Silk Icons**: Interface graphics

**Sources:** [Scylla/AboutGui.cpp:6-22](), [Scylla/AboutGui.cpp:24-49]()

## Dialog Integration

All utility dialogs follow a consistent integration pattern with the main application:

1. **Modal Operation**: Dialogs block interaction with the main window until closed
2. **Resource Management**: Proper cleanup of fonts, tooltips, and other resources
3. **Centering**: All dialogs center themselves relative to the parent window
4. **Resize Support**: Where applicable, dialogs support dynamic resizing

The dialogs are typically launched from menu commands or button clicks in the main interface, providing focused functionality without cluttering the primary workspace.

**Sources:** [Scylla/DisassemblerGui.cpp:18-31](), [Scylla/PickDllGui.cpp:13-23](), [Scylla/AboutGui.cpp:24-49]()

---

# Page: Process Analysis

# Process Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ApiReader.cpp](Scylla/ApiReader.cpp)
- [Scylla/ApiReader.h](Scylla/ApiReader.h)
- [Scylla/ProcessAccessHelp.cpp](Scylla/ProcessAccessHelp.cpp)
- [Scylla/ProcessAccessHelp.h](Scylla/ProcessAccessHelp.h)

</details>



Process analysis forms the foundation of Scylla's reverse engineering capabilities. This system is responsible for attaching to target processes, enumerating their loaded modules, resolving API addresses, and providing low-level memory access operations. The process analysis engine enables all higher-level functionality including IAT discovery, import reconstruction, and code analysis.

For information about IAT-specific analysis operations, see [IAT Discovery and Search](#6.1). For details on PE file parsing and manipulation, see [PE File Operations](#7).

## Core Architecture

The process analysis system consists of two primary components that work together to provide comprehensive process introspection capabilities:

### Process Analysis Components

```mermaid
graph TB
    subgraph "Process Analysis Engine"
        PAH["ProcessAccessHelp<br/>Memory & Process Access"]
        AR["ApiReader<br/>API Resolution & Module Parsing"]
    end
    
    subgraph "Data Structures"
        ML["moduleList<br/>vector&lt;ModuleInfo&gt;"]
        AL["apiList<br/>hash_multimap&lt;DWORD_PTR, ApiInfo*&gt;"]
        MTL["moduleThunkList<br/>map&lt;DWORD_PTR, ImportModuleThunk&gt;"]
    end
    
    subgraph "Target Process"
        TP["Target Process<br/>hProcess handle"]
        TM["Target Modules<br/>DLLs & Executables"]
        ET["Export Tables<br/>API Information"]
    end
    
    subgraph "External Dependencies"
        DIST["DiStorm<br/>Disassembly Engine"]
        NAPI["NativeWinApi<br/>Low-level APIs"]
    end
    
    PAH --> TP
    PAH --> TM
    PAH --> ML
    PAH --> DIST
    PAH --> NAPI
    
    AR --> PAH
    AR --> ET
    AR --> AL
    AR --> MTL
    
    TP --> TM
    TM --> ET
    
    style PAH fill:#e8f5e8
    style AR fill:#f3e5f5
    style ML fill:#fff3e0
    style AL fill:#fff3e0
```

**Sources:** [Scylla/ProcessAccessHelp.h:81-230](), [Scylla/ApiReader.h:11-75]()

The `ProcessAccessHelp` class provides the foundational layer for all process interaction, while `ApiReader` builds upon this foundation to extract and organize API information from loaded modules.

## Process Access Management

### Process Handle Operations

The system manages target process access through a centralized handle management system:

| Function | Purpose | Location |
|----------|---------|----------|
| `openProcessHandle` | Opens handle with comprehensive access rights | [ProcessAccessHelp.cpp:30-69]() |
| `NativeOpenProcess` | Native API process opening with error handling | [ProcessAccessHelp.cpp:71-94]() |
| `closeProcessHandle` | Cleanup and resource management | [ProcessAccessHelp.cpp:96-107]() |

The process handle is opened with extensive permissions (`PROCESS_CREATE_THREAD|PROCESS_VM_OPERATION|PROCESS_QUERY_INFORMATION|PROCESS_VM_READ|PROCESS_VM_WRITE|PROCESS_SUSPEND_RESUME|PROCESS_TERMINATE`) to support all analysis operations.

**Sources:** [Scylla/ProcessAccessHelp.cpp:30-107]()

### Memory Access Operations

ProcessAccessHelp provides robust memory reading capabilities with fault tolerance:

```mermaid
flowchart TD
    MR["readMemoryFromProcess()"] 
    MPR["readMemoryPartlyFromProcess()"]
    VQ["VirtualQueryEx()"]
    VP["VirtualProtectEx()"]
    RPM["ReadProcessMemory()"]
    
    MR --> RPM
    RPM -->|Fails| VP
    VP --> RPM
    
    MPR --> VQ
    VQ --> RPM
    VQ -->|No Access| ZM["ZeroMemory()"]
    
    subgraph "Memory Protection Handling"
        VP
        ZM
    end
    
    subgraph "Core Reading Functions"
        RPM
        VQ
    end
    
    style MR fill:#e8f5e8
    style MPR fill:#f3e5f5
```

**Sources:** [Scylla/ProcessAccessHelp.cpp:109-257]()

The `readMemoryPartlyFromProcess` function [ProcessAccessHelp.cpp:109-177]() handles cases where memory regions have different protection levels by using `VirtualQueryEx` to examine each memory region and zero-filling inaccessible areas.

## Module Discovery and Enumeration

### Module Information Structure

The `ModuleInfo` class encapsulates essential module metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `fullPath` | `WCHAR[MAX_PATH]` | Complete module file path |
| `modBaseAddr` | `DWORD_PTR` | Module base address in memory |
| `modBaseSize` | `DWORD` | Module size in memory |
| `isAlreadyParsed` | `bool` | Parsing state tracking |
| `priority` | `int` | Module priority for API resolution |
| `apiList` | `vector<ApiInfo*>` | Discovered APIs in module |

**Sources:** [Scylla/ProcessAccessHelp.h:21-66]()

### Module Enumeration Process

```mermaid
sequenceDiagram
    participant GI as "getProcessModules()"
    participant EPM as "EnumProcessModules()"
    participant GMF as "GetMappedFileNameW()"
    participant DNR as "DeviceNameResolver"
    participant ML as "moduleList"
    
    GI->>EPM: Get module handles
    EPM-->>GI: HMODULE array
    
    loop For each module
        GI->>GMF: Get mapped filename
        GMF-->>GI: Device path
        GI->>DNR: Resolve device name
        DNR-->>GI: Standard path
        GI->>ML: Add ModuleInfo
    end
```

**Sources:** [Scylla/ProcessAccessHelp.cpp:654-707]()

The enumeration process starts at index 1 to skip the main executable module, focusing on loaded DLLs. Each module's size is calculated using `getSizeOfImageProcess` which handles both native queries and manual memory region walking.

## API Resolution System

### API Discovery Architecture

The `ApiReader` class implements a sophisticated API resolution system that builds comprehensive lookup tables:

```mermaid
graph TB
    subgraph "API Reading Process"
        RAFML["readApisFromModuleList()"]
        PM["parseModule()"]
        PET["parseExportTable()"]
    end
    
    subgraph "Module Parsing Methods"
        PMWP["parseModuleWithProcess()"]
        PMWOP["parseModuleWithOwnProcess()"]
        PMWM["parseModuleWithMapping()"]
    end
    
    subgraph "API Storage"
        AL["apiList<br/>hash_multimap"]
        MINAPI["minApiAddress"]
        MAXAPI["maxApiAddress"]
    end
    
    subgraph "Export Table Parsing"
        AOF["AddressOfFunctions"]
        AON["AddressOfNames"] 
        AONO["AddressOfNameOrdinals"]
        FA["Forwarded APIs"]
    end
    
    RAFML --> PM
    PM --> PMWP
    PM --> PMWOP  
    PM --> PMWM
    
    PMWP --> PET
    PMWOP --> PET
    PMWM --> PET
    
    PET --> AOF
    PET --> AON
    PET --> AONO
    PET --> FA
    
    PET --> AL
    PET --> MINAPI
    PET --> MAXAPI
    
    style RAFML fill:#e8f5e8
    style AL fill:#fff3e0
```

**Sources:** [Scylla/ApiReader.cpp:18-49](), [Scylla/ApiReader.cpp:51-76]()

### Export Table Analysis

The export table parsing process extracts API information using multiple data arrays:

| Array | Purpose | Processing |
|-------|---------|------------|
| `AddressOfFunctions` | RVAs of exported functions | Maps ordinals to addresses |
| `AddressOfNames` | RVAs of function name strings | Provides name-to-ordinal mapping |
| `AddressOfNameOrdinals` | Ordinal indices | Links names to function addresses |

**Sources:** [Scylla/ApiReader.cpp:381-458]()

### API Priority System

Modules are assigned priority levels to resolve conflicts when multiple modules export the same API:

```mermaid
graph LR
    subgraph "Priority Levels"
        P2["Priority 2<br/>kernel32.dll"]
        P1["Priority 1<br/>Normal Modules"]
        P0["Priority 0<br/>ntdll.dll<br/>shlwapi.dll<br/>ShimEng.dll"]
        PN1["Priority -1<br/>kernelbase.dll"]
    end
    
    subgraph "API Resolution Logic"
        HA["High Priority + Name"]
        UA["Unicode/ANSI Name"]
        NU["No Underscore"]
        ANY["Any Available"]
    end
    
    P2 --> HA
    P1 --> HA
    P0 --> HA
    PN1 -.-> |"Excluded"| HA
    
    HA --> UA
    UA --> NU
    NU --> ANY
    
    style P2 fill:#e8f5e8
    style PN1 fill:#ffebee
```

**Sources:** [Scylla/ApiReader.cpp:640-673](), [Scylla/ApiReader.cpp:680-763]()

### Forwarded API Handling

The system handles API forwarding, including Windows 7+ API sets:

1. **Standard Forwarding**: APIs that redirect to other modules using `DLL.Function` format
2. **API Sets**: Special handling for `API-*` and `EXT-*` prefixed modules
3. **Circular Dependencies**: Detection and prevention of infinite parsing loops

**Sources:** [Scylla/ApiReader.cpp:114-233]()

## Memory Analysis Capabilities

### Disassembly Integration

ProcessAccessHelp integrates with the DiStorm disassembly engine for code analysis:

| Function | Purpose | Engine |
|----------|---------|--------|
| `disassembleMemory` | High-level instruction decoding | DiStorm `distorm_decode` |
| `decomposeMemory` | Low-level instruction decomposition | DiStorm `distorm_decompose` |
| `findPattern` | Binary pattern searching | Custom implementation |

**Sources:** [Scylla/ProcessAccessHelp.cpp:259-346]()

### File I/O Operations

The system provides comprehensive file operations for PE analysis:

```mermaid
graph TB
    subgraph "File Operations"
        FH["File Handle Management"]
        FM["File Mapping Operations"]
        RW["Read/Write Operations"]
    end
    
    subgraph "Mapping Types"
        CFMVR["createFileMappingViewRead()"]
        CFMVF["createFileMappingViewFull()"]
    end
    
    subgraph "I/O Functions"
        RMF["readMemoryFromFile()"]
        WMF["writeMemoryToFile()"]
        WMTF["writeMemoryToNewFile()"]
    end
    
    FH --> FM
    FH --> RW
    
    FM --> CFMVR
    FM --> CFMVF
    
    RW --> RMF
    RW --> WMF
    RW --> WMTF
    
    style FH fill:#e8f5e8
    style FM fill:#f3e5f5
    style RW fill:#fff3e0
```

**Sources:** [Scylla/ProcessAccessHelp.cpp:566-624](), [Scylla/ProcessAccessHelp.cpp:396-524]()

## Integration Points

The process analysis system serves as the foundation for other Scylla components:

- **IAT Search**: Uses API lookup tables and memory reading capabilities
- **Import Reconstruction**: Leverages module enumeration and API resolution
- **Plugin System**: Utilizes process access for DLL injection
- **PE Operations**: Employs file mapping and memory operations

The static nature of key data members (`hProcess`, `moduleList`, `apiList`) enables system-wide access to process analysis results while maintaining centralized state management.

**Sources:** [Scylla/ProcessAccessHelp.h:85-94](), [Scylla/ApiReader.h:14-19]()

---

# Page: Process Access and Memory Operations

# Process Access and Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/DeviceNameResolver.cpp](Scylla/DeviceNameResolver.cpp)
- [Scylla/DeviceNameResolver.h](Scylla/DeviceNameResolver.h)
- [Scylla/NativeWinApi.cpp](Scylla/NativeWinApi.cpp)
- [Scylla/ProcessAccessHelp.cpp](Scylla/ProcessAccessHelp.cpp)
- [Scylla/ProcessAccessHelp.h](Scylla/ProcessAccessHelp.h)

</details>



This page documents the foundational layer of Scylla's process analysis capabilities, focusing on low-level process access, memory manipulation, and system interaction. The `ProcessAccessHelp` class serves as the central component for all process-related operations, providing the foundation for higher-level analysis features.

For information about API resolution and discovery, see [API Resolution System](#5.2). For details about Import Address Table discovery, see [IAT Discovery and Search](#6.1).

## Core Architecture

The process access layer is built around the `ProcessAccessHelp` class, which maintains static state for the currently targeted process and provides utilities for memory operations, module enumeration, and low-level analysis.

### ProcessAccessHelp Class Overview

```mermaid
classDiagram
    class ProcessAccessHelp {
        +HANDLE hProcess
        +DWORD_PTR targetImageBase
        +DWORD_PTR targetSizeOfImage
        +DWORD_PTR maxValidAddress
        +ModuleInfo* selectedModule
        +vector~ModuleInfo~ moduleList
        +vector~ModuleInfo~ ownModuleList
        +BYTE fileHeaderFromDisk[PE_HEADER_BYTES_COUNT]
        +openProcessHandle(DWORD dwPID) bool
        +closeProcessHandle() void
        +readMemoryFromProcess(DWORD_PTR address, SIZE_T size, LPVOID dataBuffer) bool
        +writeMemoryToProcess(DWORD_PTR address, SIZE_T size, LPVOID dataBuffer) bool
        +getProcessModules(HANDLE hProcess, vector~ModuleInfo~& moduleList) bool
        +disassembleMemory(BYTE* dataBuffer, SIZE_T bufferSize, DWORD_PTR startOffset) bool
        +findPattern(DWORD_PTR startOffset, DWORD size, BYTE* pattern, char* mask) DWORD_PTR
    }
    
    class ModuleInfo {
        +WCHAR fullPath[MAX_PATH]
        +DWORD_PTR modBaseAddr
        +DWORD modBaseSize
        +bool isAlreadyParsed
        +bool parsing
        +int priority
        +vector~ApiInfo*~ apiList
        +getFilename() WCHAR*
    }
    
    class ApiInfo {
        +char name[MAX_PATH]
        +WORD hint
        +DWORD_PTR va
        +DWORD_PTR rva
        +WORD ordinal
        +bool isForwarded
        +ModuleInfo* module
    }
    
    class DeviceNameResolver {
        +resolveDeviceLongNameToShort(TCHAR* sourcePath, TCHAR* targetPath) bool
        -vector~HardDisk~ deviceNameList
        -initDeviceNameList() void
        -fixVirtualDevices() void
    }
    
    ProcessAccessHelp --> ModuleInfo : "manages"
    ModuleInfo --> ApiInfo : "contains"
    ProcessAccessHelp --> DeviceNameResolver : "uses for path resolution"
```

*Sources: [Scylla/ProcessAccessHelp.h:81-230](), [Scylla/ProcessAccessHelp.h:21-66](), [Scylla/ProcessAccessHelp.h:68-79](), [Scylla/DeviceNameResolver.h:17-28]()*

## Process Handle Management

The `ProcessAccessHelp` class manages a single process handle that represents the current target process. Handle management follows a strict lifecycle with validation and error handling.

### Process Handle Operations

```mermaid
flowchart TD
    A["openProcessHandle(dwPID)"] --> B{"dwPID > 0?"}
    B -->|No| C["Return false"]
    B -->|Yes| D{"hProcess exists?"}
    D -->|Yes| E["Log warning, Return false"]
    D -->|No| F["NativeOpenProcess()"]
    F --> G["NtOpenProcess with permissions"]
    G --> H{"Success?"}
    H -->|No| I["Log error, Return false"]
    H -->|Yes| J["Set hProcess, Return true"]
    
    K["closeProcessHandle()"] --> L{"hProcess exists?"}
    L -->|Yes| M["CloseHandle(hProcess)"]
    M --> N["Clear hProcess = 0"]
    N --> O["Clear moduleList"]
    O --> P["Reset targetImageBase"]
    P --> Q["Reset selectedModule"]
    L -->|No| O
```

*Sources: [Scylla/ProcessAccessHelp.cpp:30-69](), [Scylla/ProcessAccessHelp.cpp:96-107]()*

The process opening uses native Windows APIs for enhanced privileges:

| Permission | Purpose |
|------------|---------|
| `PROCESS_CREATE_THREAD` | Thread injection for plugins |
| `PROCESS_VM_OPERATION` | Memory protection changes |
| `PROCESS_QUERY_INFORMATION` | Process information queries |
| `PROCESS_VM_READ` | Memory reading operations |
| `PROCESS_VM_WRITE` | Memory writing operations |
| `PROCESS_SUSPEND_RESUME` | Process control |
| `PROCESS_TERMINATE` | Process termination |

*Sources: [Scylla/ProcessAccessHelp.cpp:46](), [Scylla/ProcessAccessHelp.cpp:71-94]()*

## Memory Operations

The memory access system provides robust reading and writing capabilities with automatic memory protection handling and partial read support for complex memory layouts.

### Memory Reading Operations

```mermaid
flowchart TD
    A["readMemoryFromProcess(address, size, buffer)"] --> B["ReadProcessMemory()"]
    B --> C{"Success?"}
    C -->|Yes| D["Validate bytes read"]
    C -->|No| E["VirtualProtectEx(PAGE_READWRITE)"]
    E --> F{"Protection changed?"}
    F -->|Yes| G["Retry ReadProcessMemory()"]
    F -->|No| H["Return false"]
    G --> I{"Success?"}
    I -->|Yes| J["Restore original protection"]
    I -->|No| H
    J --> D
    D --> K{"Full size read?"}
    K -->|Yes| L["Return true"]
    K -->|No| H
    
    M["readMemoryPartlyFromProcess(address, size, buffer)"] --> N["Try readMemoryFromProcess()"]
    N --> O{"Success?"}
    O -->|Yes| P["Return true"]
    O -->|No| Q["Begin region-by-region reading"]
    Q --> R["VirtualQueryEx for each region"]
    R --> S{"Region committed?"}
    S -->|Yes| T["Read committed region"]
    S -->|No| U["Zero-fill uncommitted region"]
    T --> V["Continue to next region"]
    U --> V
    V --> W{"All regions processed?"}
    W -->|No| R
    W -->|Yes| X["Return success"]
```

*Sources: [Scylla/ProcessAccessHelp.cpp:194-257](), [Scylla/ProcessAccessHelp.cpp:109-177]()*

### Memory Writing and File Operations

The system provides comprehensive file I/O operations for dumping memory contents and working with PE files:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Write to Process | `writeMemoryToProcess` | Direct process memory modification |
| Write to New File | `writeMemoryToNewFile` | Create new files from memory |
| Write to File End | `writeMemoryToFileEnd` | Append data to existing files |
| Read from File | `readMemoryFromFile` | Load file contents to memory |
| File Mapping | `createFileMappingView*` | Memory-mapped file access |

*Sources: [Scylla/ProcessAccessHelp.cpp:179-192](), [Scylla/ProcessAccessHelp.cpp:438-524](), [Scylla/ProcessAccessHelp.cpp:566-622]()*

## Process and Module Enumeration

The system provides comprehensive process discovery and module enumeration capabilities, essential for target selection and analysis scope determination.

### Module Enumeration Process

```mermaid
flowchart TD
    A["getProcessModules(hProcess, moduleList)"] --> B["EnumProcessModules() for size"]
    B --> C["Allocate HMODULE array"]
    C --> D["EnumProcessModules() for modules"]
    D --> E["Iterate modules (skip index 0)"]
    E --> F["Get module base address"]
    F --> G["getSizeOfImageProcess()"]
    G --> H["GetMappedFileNameW()"]
    H --> I{"Path resolution needed?"}
    I -->|Yes| J["DeviceNameResolver.resolveDeviceLongNameToShort()"]
    I -->|No| K["GetModuleFileNameExW()"]
    J --> L["Create ModuleInfo entry"]
    K --> L
    L --> M["Add to moduleList"]
    M --> N{"More modules?"}
    N -->|Yes| E
    N -->|No| O["Return success"]
```

*Sources: [Scylla/ProcessAccessHelp.cpp:654-707](), [Scylla/DeviceNameResolver.cpp:46-59]()*

### Process Discovery

The `getProcessByName` function enables process selection by executable name:

```mermaid
flowchart LR
    A["CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)"] --> B["Process32FirstW()"]
    B --> C["Compare process name (_wcsicmp)"]
    C --> D{"Match found?"}
    D -->|Yes| E["Return PID"]
    D -->|No| F["Process32NextW()"]
    F --> G{"More processes?"}
    G -->|Yes| C
    G -->|No| H["Return 0"]
```

*Sources: [Scylla/ProcessAccessHelp.cpp:624-652]()*

## Disassembly and Analysis

The system integrates the Distorm disassembly engine for code analysis and pattern recognition, supporting both 32-bit and 64-bit architectures.

### Disassembly Architecture

```mermaid
graph TD
    A["Memory Buffer"] --> B["disassembleMemory()"]
    A --> C["decomposeMemory()"]
    
    B --> D["distorm_decode()"]
    C --> E["distorm_decompose()"]
    
    D --> F["decodedInstructions[MAX_INSTRUCTIONS]"]
    E --> G["decomposerResult[MAX_INSTRUCTIONS]"]
    
    F --> H["Instruction Analysis"]
    G --> I["Code Structure Analysis"]
    
    J["findPattern()"] --> K["Byte Pattern Matching"]
    K --> L["Mask-based Search"]
```

*Sources: [Scylla/ProcessAccessHelp.cpp:283-325](), [Scylla/ProcessAccessHelp.cpp:259-281](), [Scylla/ProcessAccessHelp.cpp:327-346]()*

The disassembly system supports:
- Architecture-specific decoding (32/64-bit via `_DecodeType dt`)
- Instruction decomposition for structural analysis
- Pattern matching with wildcard masks
- Large instruction buffers (`MAX_INSTRUCTIONS = 200`)

*Sources: [Scylla/ProcessAccessHelp.h:109-113](), [Scylla/ProcessAccessHelp.h:15]()*

## Native API Integration

The system leverages native Windows APIs through the `NativeWinApi` class for enhanced capabilities and privilege escalation.

### Process Control Operations

```mermaid
flowchart TD
    A["Process Control"] --> B["suspendProcess()"]
    A --> C["resumeProcess()"]
    A --> D["terminateProcess()"]
    
    B --> E["NtSuspendProcess()"]
    C --> F["NtResumeProcess()"]
    D --> G["NtTerminateProcess()"]
    
    E --> H{"NT_SUCCESS?"}
    F --> H
    G --> H
    
    H -->|Yes| I["Return true"]
    H -->|No| J["Return false"]
```

*Sources: [Scylla/ProcessAccessHelp.cpp:864-901](), [Scylla/NativeWinApi.cpp:25-59]()*

### Memory Protection Analysis

The system includes utilities for analyzing memory page protection attributes:

| Function | Purpose | Protected Attributes Handled |
|----------|---------|------------------------------|
| `isPageAccessable` | Check if page can be read | `PAGE_NOCACHE`, `PAGE_GUARD`, `PAGE_WRITECOMBINE` |
| `isPageExecutable` | Check if page contains code | All execute permissions combinations |
| `getSizeOfImageProcessNative` | Get image size via native API | Uses `NtQueryVirtualMemory` |

*Sources: [Scylla/ProcessAccessHelp.cpp:903-947](), [Scylla/ProcessAccessHelp.cpp:949-959]()*

## Integration with Device Name Resolution

The process access system integrates with `DeviceNameResolver` to handle Windows device path resolution, converting kernel-level device paths to standard drive letter paths.

### Device Path Resolution Flow

```mermaid
flowchart LR
    A["\\Device\\HarddiskVolume1\\path\\file.exe"] --> B["DeviceNameResolver"]
    B --> C["QueryDosDevice() mapping"]
    C --> D["fixVirtualDevices()"]
    D --> E["C:\\path\\file.exe"]
    
    F["Process Module Path"] --> G["GetMappedFileNameW()"]
    G --> A
    E --> H["ModuleInfo.fullPath"]
```

*Sources: [Scylla/DeviceNameResolver.cpp:16-44](), [Scylla/DeviceNameResolver.cpp:61-102](), [Scylla/ProcessAccessHelp.cpp:682-691]()*

This integration ensures that module paths are consistently presented in user-friendly format while maintaining compatibility with both kernel and user-mode path formats.

---

# Page: API Resolution System

# API Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ApiReader.cpp](Scylla/ApiReader.cpp)
- [Scylla/ApiReader.h](Scylla/ApiReader.h)

</details>



The API Resolution System is responsible for discovering, resolving, and managing Windows API functions from loaded modules in target processes. This system forms the foundation for import table reconstruction by building a comprehensive database of available APIs and their virtual addresses, enabling accurate resolution of Import Address Table (IAT) entries.

For information about IAT discovery and reconstruction, see [IAT Discovery and Search](#6.1) and [Import Table Rebuilding](#7.2). For details about process memory access operations, see [Process Access and Memory Operations](#5.1).

## System Overview

The API Resolution System centers around the `ApiReader` class, which provides comprehensive API discovery and resolution capabilities. The system maintains a global API lookup table and supports multiple parsing strategies to handle different module loading scenarios.

## Core Architecture

```mermaid
graph TB
    subgraph "API Resolution Pipeline"
        RML["readApisFromModuleList()"]
        PM["parseModule()"]
        PET["parseExportTable()"]
        AL["apiList (hash_multimap)"]
    end
    
    subgraph "Parsing Strategies"
        PMO["parseModuleWithOwnProcess()"]
        PMP["parseModuleWithProcess()"]
        PMM["parseModuleWithMapping()"]
    end
    
    subgraph "API Discovery"
        AA["addApi()"]
        HFA["handleForwardedApi()"]
        SMP["setModulePriority()"]
    end
    
    subgraph "IAT Resolution"
        RPIA["readAndParseIAT()"]
        GAVA["getApiByVirtualAddress()"]
        GSA["getScoredApi()"]
    end
    
    RML --> PM
    PM --> PMO
    PM --> PMP
    PM --> PMM
    PMO --> PET
    PMP --> PET
    PMM --> PET
    PET --> AA
    PET --> HFA
    AA --> AL
    HFA --> AL
    PM --> SMP
    
    RPIA --> GAVA
    GAVA --> GSA
    GAVA --> AL
```

*Sources: [Scylla/ApiReader.cpp:18-49](), [Scylla/ApiReader.h:11-75]()*

## Data Structures and Storage

The system uses several key data structures for efficient API storage and lookup:

| Structure | Type | Purpose |
|-----------|------|---------|
| `apiList` | `hash_multimap<DWORD_PTR, ApiInfo*>` | Primary API lookup table indexed by virtual address |
| `moduleThunkList` | `map<DWORD_PTR, ImportModuleThunk>*` | Stores resolved import modules and functions |
| `minApiAddress` / `maxApiAddress` | `DWORD_PTR` | Valid API address range boundaries |

```mermaid
graph LR
    subgraph "ApiInfo Structure"
        AI["ApiInfo"]
        AI --> N["name[MAX_PATH]"]
        AI --> O["ordinal"]
        AI --> VA["va (Virtual Address)"]
        AI --> RVA["rva (Relative Virtual Address)"]
        AI --> H["hint"]
        AI --> IF["isForwarded"]
        AI --> M["module (ModuleInfo*)"]
    end
    
    subgraph "Storage Maps"
        AL["apiList<br/>hash_multimap"]
        MTL["moduleThunkList<br/>map"]
    end
    
    VA --> AL
    AL --> AI
    MTL --> IMT["ImportModuleThunk"]
    IMT --> TL["thunkList<br/>map<DWORD_PTR, ImportThunk>"]
```

*Sources: [Scylla/ApiReader.h:14-19](), [Scylla/Thunks.h]()*

## Module Parsing Strategies

The system employs three different parsing strategies based on module characteristics and availability:

### Strategy Selection Logic

```mermaid
flowchart TD
    PM["parseModule()"]
    PM --> WSX{"isWinSxSModule()"}
    WSX -->|Yes| PMM["parseModuleWithMapping()"]
    WSX -->|No| OWN{"isModuleLoadedInOwnProcess()"}
    OWN -->|Yes| PMO["parseModuleWithOwnProcess()"]
    OWN -->|No| DISK{"readExportTableAlwaysFromDisk"}
    DISK -->|True| PMM2["parseModuleWithMapping()"]
    DISK -->|False| PMP["parseModuleWithProcess()"]
    
    PMM --> ET["Export Table Parsing"]
    PMO --> ET
    PMM2 --> ET
    PMP --> ET
```

*Sources: [Scylla/ApiReader.cpp:51-76]()*

### Parsing Method Details

| Method | Use Case | Description |
|--------|----------|-------------|
| `parseModuleWithOwnProcess` | Module loaded in Scylla's process | Direct memory access using `GetModuleHandle` and `GetProcAddress` |
| `parseModuleWithProcess` | Module in target process | Remote memory reading with PE header validation |
| `parseModuleWithMapping` | WinSxS modules or disk-only parsing | File mapping for export table analysis |

*Sources: [Scylla/ApiReader.cpp:356-379](), [Scylla/ApiReader.cpp:526-548](), [Scylla/ApiReader.cpp:78-100]()*

## Export Table Processing

The core of API discovery lies in parsing PE export tables to extract function information:

```mermaid
graph TB
    subgraph "Export Table Components"
        ED["PIMAGE_EXPORT_DIRECTORY"]
        AFA["AddressOfFunctions Array"]
        ANA["AddressOfNames Array"]
        ANOA["AddressOfNameOrdinals Array"]
    end
    
    subgraph "Processing Logic"
        NE["Named Exports"]
        UE["Unnamed Exports"]
        FA["Forwarded APIs"]
    end
    
    subgraph "API Creation"
        AA["addApi()"]
        AAWN["addApiWithoutName()"]
        HFA["handleForwardedApi()"]
    end
    
    ED --> AFA
    ED --> ANA
    ED --> ANOA
    
    ANA --> NE
    AFA --> UE
    NE --> IAF{"isApiForwarded()"}
    IAF -->|No| AA
    IAF -->|Yes| HFA
    UE --> IAF2{"isApiForwarded()"}
    IAF2 -->|No| AAWN
    IAF2 -->|Yes| HFA
```

*Sources: [Scylla/ApiReader.cpp:381-458]()*

## Forwarded API Handling

Windows API forwarding requires special handling to resolve the actual implementation:

```mermaid
flowchart TD
    HFA["handleForwardedApi()"]
    HFA --> PS["Parse forwarded string"]
    PS --> AS{"API Set Module?<br/>(API-*/EXT-*)"}
    AS -->|Yes| GL["GetModuleHandle/<br/>LoadLibrary"]
    GL --> GPA["GetProcAddress"]
    GPA --> AA1["addApi()"]
    
    AS -->|No| FMN["findModuleByName()"]
    FMN --> ORD{"By Ordinal?"}
    ORD -->|Yes| FAMO["findApiByModuleAndOrdinal()"]
    ORD -->|No| FAMN["findApiByModuleAndName()"]
    FAMO --> AA2["addApi()"]
    FAMN --> AA2
```

*Sources: [Scylla/ApiReader.cpp:114-233]()*

## Module Prioritization System

The system assigns priorities to modules to handle API name conflicts:

| Module | Priority | Rationale |
|--------|----------|-----------|
| `kernelbase.dll` | -1 | Imports by kernelbase don't exist |
| `ntdll.dll` | 0 | Core system library |
| `shlwapi.dll` | 0 | System utility library |
| `ShimEng.dll` | 0 | Application compatibility |
| API Set modules (`API-*`, `EXT-*`) | 0 | Windows 7+ API sets |
| `kernel32.dll` | 2 | Primary Win32 API |
| Other modules | 1 | Standard priority |

*Sources: [Scylla/ApiReader.cpp:640-673]()*

## API Resolution and Scoring

When multiple APIs exist at the same virtual address, the system uses a sophisticated scoring algorithm:

```mermaid
graph TB
    GAVA["getApiByVirtualAddress()"]
    GAVA --> CD{"countDuplicates"}
    CD -->|1| Return["Return single API"]
    CD -->|>1| GSA["getScoredApi()"]
    
    subgraph "Scoring Criteria"
        HN["Has Name"]
        HUA["Has Unicode/Ansi Name"]
        HNU["Has No Underline"]
        HP["Has Priority DLL"]
        HP0["Has Priority 0"]
        HP1["Has Priority 1"]
        HP2["Has Priority 2"]
    end
    
    GSA --> HN
    GSA --> HUA
    GSA --> HNU
    GSA --> HP
    GSA --> HP0
    GSA --> HP1
    GSA --> HP2
    
    GSA --> BM["Best Match"]
```

*Sources: [Scylla/ApiReader.cpp:680-763](), [Scylla/ApiReader.cpp:765-885]()*

## IAT Analysis Integration

The API Resolution System integrates with IAT analysis to resolve import addresses:

```mermaid
sequenceDiagram
    participant IAT as "IAT Parser"
    participant AR as "ApiReader"
    participant AL as "apiList"
    participant ML as "moduleThunkList"
    
    IAT->>AR: readAndParseIAT(addressIAT, sizeIAT)
    AR->>AR: parseIAT(addressIAT, iatBuffer, size)
    loop For each IAT entry
        AR->>AR: isInvalidMemoryForIat(address)
        AR->>AL: getApiByVirtualAddress(address)
        AL-->>AR: ApiInfo* (if found)
        AR->>ML: addFoundApiToModuleList()
        Note over AR,ML: or addNotFoundApiToModuleList()
    end
    AR-->>IAT: Complete module list
```

*Sources: [Scylla/ApiReader.cpp:905-994]()*

## Configuration and Behavior

The system behavior is controlled by configuration settings:

| Setting | Effect | Default |
|---------|--------|---------|
| `APIS_ALWAYS_FROM_DISK` | Forces file-based parsing instead of process memory | Configurable |
| Module blacklisting | Excludes specific APIs (e.g., `RestoreLastError` on pre-Vista) | OS-dependent |

*Sources: [Scylla/ApiReader.cpp:20-27](), [Scylla/ApiReader.cpp:1189-1214]()*

## Memory Validation

The system includes comprehensive memory validation for IAT entries:

```mermaid
graph LR
    IMFI["isInvalidMemoryForIat()"]
    IMFI --> NZ{"address != 0"}
    NZ -->|No| Invalid1["Return true"]
    NZ -->|Yes| NM1{"address != -1"}
    NM1 -->|No| Invalid2["Return true"]
    NM1 -->|Yes| VQE["VirtualQueryEx()"]
    VQE --> MC{"MEM_COMMIT &<br/>isPageAccessible"}
    MC -->|Yes| Valid["Return false"]
    MC -->|No| Invalid3["Return true"]
```

*Sources: [Scylla/ApiReader.cpp:1232-1257]()*

---

# Page: Import Address Table Management

# Import Address Table Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/IATReferenceScan.cpp](Scylla/IATReferenceScan.cpp)
- [Scylla/IATReferenceScan.h](Scylla/IATReferenceScan.h)
- [Scylla/IATSearch.cpp](Scylla/IATSearch.cpp)
- [Scylla/IATSearch.h](Scylla/IATSearch.h)
- [Scylla/ImportsHandling.cpp](Scylla/ImportsHandling.cpp)
- [Scylla/ImportsHandling.h](Scylla/ImportsHandling.h)

</details>



## Purpose and Scope

This document covers Scylla's core functionality for discovering, analyzing, and reconstructing Import Address Tables (IATs) in target processes. The IAT management system encompasses IAT location discovery, import tree manipulation, reference scanning, and import table rebuilding operations.

For information about the broader process analysis framework, see [Process Analysis](#5). For details about PE file manipulation and rebuilding, see [PE File Operations](#7).

## System Architecture

The IAT management system consists of three primary components that work together to provide comprehensive import analysis and reconstruction capabilities:

```mermaid
graph TB
    subgraph "IAT Management System"
        IH["ImportsHandling<br/>Import Tree Management"]
        IAS["IATSearch<br/>IAT Discovery"]
        IARS["IATReferenceScan<br/>Reference Analysis"]
    end
    
    subgraph "Data Structures"
        IMT["ImportModuleThunk<br/>Module Container"]
        IT["ImportThunk<br/>Individual Import"]
        IATR["IATReference<br/>Code Reference"]
    end
    
    subgraph "UI Components"
        MTV["CMultiSelectTreeViewCtrl<br/>Import Tree Display"]
        ICO["TreeIcons<br/>Visual Status"]
    end
    
    subgraph "External Dependencies"
        PAH["ProcessAccessHelp<br/>Memory Access"]
        AR["ApiReader<br/>API Resolution"]
        PP["PeParser<br/>File Parsing"]
    end
    
    IAS --> IH
    IARS --> IH
    IH --> MTV
    IH --> IMT
    IMT --> IT
    IARS --> IATR
    
    IAS --> PAH
    IARS --> PAH
    IH --> AR
    IARS --> PP
    
    style IH fill:#f9f9f9
    style IAS fill:#e1f5fe
    style IARS fill:#f3e5f5
```

**IAT Management Component Architecture**

Sources: [Scylla/ImportsHandling.h:16-113](), [Scylla/IATSearch.h:6-34](), [Scylla/IATReferenceScan.h:29-109]()

## Core Data Structures

The IAT management system uses hierarchical data structures to represent import information:

| Structure | Purpose | Key Fields | Location |
|-----------|---------|------------|----------|
| `ImportModuleThunk` | Container for module imports | `moduleName`, `firstThunk`, `thunkList` | [Scylla/ImportsHandling.h]() |
| `ImportThunk` | Individual import entry | `name`, `ordinal`, `va`, `rva`, `valid`, `suspect` | [Scylla/ImportsHandling.h]() |
| `IATReference` | Code reference to IAT | `addressVA`, `targetPointer`, `type`, `instructionSize` | [Scylla/IATReferenceScan.h:18-26]() |

```mermaid
graph TB
    subgraph "Import Tree Structure"
        ML["moduleList<br/>map&lt;DWORD_PTR, ImportModuleThunk&gt;"]
        IMT["ImportModuleThunk"]
        TL["thunkList<br/>map&lt;DWORD_PTR, ImportThunk&gt;"]
        IT["ImportThunk"]
    end
    
    subgraph "Tree View Mapping"
        ID["itemData<br/>hash_map&lt;HTREEITEM, TreeItemData&gt;"]
        TID["TreeItemData"]
        HTI["HTREEITEM<br/>Tree Node Handle"]
    end
    
    subgraph "Reference Tracking"
        IRL["iatReferenceList<br/>vector&lt;IATReference&gt;"]
        IDIL["iatDirectImportList<br/>vector&lt;IATReference&gt;"]
        IATR["IATReference"]
    end
    
    ML --> IMT
    IMT --> TL
    TL --> IT
    
    HTI --> ID
    ID --> TID
    TID --> IMT
    TID --> IT
    
    IRL --> IATR
    IDIL --> IATR
```

**Import Data Structure Relationships**

Sources: [Scylla/ImportsHandling.h:19-20](), [Scylla/ImportsHandling.h:59-67](), [Scylla/IATReferenceScan.h:87-88]()

## IAT Discovery Process

The `IATSearch` class provides two primary methods for locating Import Address Tables in target processes:

### Basic IAT Discovery

The basic search algorithm follows a step-by-step approach to locate IAT entries:

```mermaid
flowchart TD
    START["searchImportAddressTableInProcess()"]
    FIND_API["findAPIAddressInIAT()<br/>Locate API Reference"]
    DECOMP["decomposeMemory()<br/>Disassemble Instructions"]
    FIND_PTR["findIATPointer()<br/>Extract IAT Pointer"]
    VALID["isIATPointerValid()<br/>Validate Pointer"]
    FIND_SIZE["findIATStartAndSize()<br/>Determine Boundaries"]
    
    START --> FIND_API
    FIND_API --> DECOMP
    DECOMP --> FIND_PTR
    FIND_PTR --> VALID
    VALID --> FIND_SIZE
    
    VALID -->|Invalid| DECOMP
    FIND_SIZE --> END["Return IAT Info"]
```

**Basic IAT Discovery Flow**

Sources: [Scylla/IATSearch.cpp:8-34](), [Scylla/IATSearch.cpp:105-146](), [Scylla/IATSearch.cpp:179-219]()

### Advanced IAT Discovery

The advanced discovery method performs comprehensive executable memory analysis:

```mermaid
flowchart TD
    ADV_START["findIATAdvanced()"]
    FIND_EXEC["findExecutableMemoryPagesByStartAddress()<br/>Locate Executable Regions"]
    READ_MEM["readMemoryFromProcess()<br/>Read Memory Pages"]
    DECOMP_LOOP["decomposeMemory() Loop<br/>Analyze Instructions"]
    FIND_PTRS["findIATPointers()<br/>Collect All Pointers"]
    FILTER["filterIATPointersList()<br/>Remove Invalid Entries"]
    CALC_SIZE["Calculate IAT Bounds"]
    
    ADV_START --> FIND_EXEC
    FIND_EXEC --> READ_MEM
    READ_MEM --> DECOMP_LOOP
    DECOMP_LOOP --> FIND_PTRS
    FIND_PTRS --> FILTER
    FILTER --> CALC_SIZE
    CALC_SIZE --> ADV_END["Return Filtered IAT"]
```

**Advanced IAT Discovery Flow**

Sources: [Scylla/IATSearch.cpp:36-103](), [Scylla/IATSearch.cpp:404-447](), [Scylla/IATSearch.cpp:449-532]()

## Import Tree Management

The `ImportsHandling` class manages the hierarchical display and manipulation of import data through a tree view interface:

### Tree Operations

| Operation | Method | Purpose |
|-----------|--------|---------|
| Display | `displayAllImports()` | Populate tree view from module list |
| Clear | `clearAllImports()` | Remove all imports from display |
| Select | `selectImports(invalid, suspect)` | Select problematic imports |
| Cut | `cutImport()`, `cutModule()` | Remove imports/modules |
| Invalidate | `invalidateImport()`, `invalidateModule()` | Mark as invalid |

```mermaid
graph LR
    subgraph "Tree View Operations"
        DISPLAY["displayAllImports()"]
        UPDATE["updateImportInTreeView()"]
        ADD_DLL["addDllToTreeView()"]
        ADD_API["addApiToTreeView()"]
    end
    
    subgraph "Tree Icons"
        CHECK["iconCheck<br/>Valid Import"]
        WARN["iconWarning<br/>Suspect Import"]
        ERR["iconError<br/>Invalid Import"]
    end
    
    subgraph "Item Management"
        GET_MOD["getModuleThunk()"]
        GET_IMP["getImportThunk()"]
        SET_DATA["setItemData()"]
    end
    
    DISPLAY --> ADD_DLL
    DISPLAY --> ADD_API
    ADD_DLL --> UPDATE
    ADD_API --> UPDATE
    
    UPDATE --> CHECK
    UPDATE --> WARN
    UPDATE --> ERR
    
    ADD_DLL --> SET_DATA
    ADD_API --> SET_DATA
    SET_DATA --> GET_MOD
    SET_DATA --> GET_IMP
```

**Import Tree Management Operations**

Sources: [Scylla/ImportsHandling.cpp:229-261](), [Scylla/ImportsHandling.cpp:271-301](), [Scylla/ImportsHandling.cpp:418-452]()

### Import Validation and Status

The system maintains import status through validation flags and visual indicators:

```mermaid
graph TB
    subgraph "Import Status"
        VALID["valid: bool<br/>API Resolution Success"]
        SUSPECT["suspect: bool<br/>Questionable Import"]
        INVALID["invalid: bool<br/>Failed Resolution"]
    end
    
    subgraph "Visual Indicators"
        CHECK_ICON["Check Icon<br/>Valid Import"]
        WARN_ICON["Warning Icon<br/>Suspect Import"]
        ERR_ICON["Error Icon<br/>Invalid Import"]
    end
    
    subgraph "Count Tracking"
        TOTAL["m_thunkCount<br/>Total Imports"]
        INV_COUNT["m_invalidThunkCount<br/>Invalid Count"]
        SUSP_COUNT["m_suspectThunkCount<br/>Suspect Count"]
    end
    
    VALID --> CHECK_ICON
    SUSPECT --> WARN_ICON
    INVALID --> ERR_ICON
    
    VALID --> TOTAL
    INVALID --> INV_COUNT
    SUSPECT --> SUSP_COUNT
```

**Import Status and Validation System**

Sources: [Scylla/ImportsHandling.cpp:128-156](), [Scylla/ImportsHandling.cpp:454-483](), [Scylla/ImportsHandling.h:25-27]()

## Reference Scanning and Analysis

The `IATReferenceScan` class performs comprehensive analysis of IAT usage throughout the target process, identifying both normal and direct import references:

### Reference Types

```mermaid
graph TB
    subgraph "Normal IAT References"
        PTR_CALL["IAT_REFERENCE_PTR_CALL<br/>call [iat_entry]"]
        PTR_JMP["IAT_REFERENCE_PTR_JMP<br/>jmp [iat_entry]"]
    end
    
    subgraph "Direct Import References"
        DIR_CALL["IAT_REFERENCE_DIRECT_CALL<br/>call api_address"]
        DIR_JMP["IAT_REFERENCE_DIRECT_JMP<br/>jmp api_address"]
        DIR_MOV["IAT_REFERENCE_DIRECT_MOV<br/>mov reg, api_address"]
        DIR_PUSH["IAT_REFERENCE_DIRECT_PUSH<br/>push api_address"]
        DIR_LEA["IAT_REFERENCE_DIRECT_LEA<br/>lea reg, [api_address]"]
    end
    
    subgraph "Reference Structure"
        ADDR_VA["addressVA<br/>Reference Location"]
        TARGET_PTR["targetPointer<br/>IAT Entry"]
        TARGET_ADDR["targetAddressInIat<br/>API Address"]
        SIZE["instructionSize<br/>Instruction Length"]
    end
    
    PTR_CALL --> ADDR_VA
    PTR_JMP --> ADDR_VA
    DIR_CALL --> TARGET_PTR
    DIR_MOV --> TARGET_ADDR
    DIR_PUSH --> SIZE
```

**IAT Reference Types and Structure**

Sources: [Scylla/IATReferenceScan.h:8-26](), [Scylla/IATReferenceScan.cpp:214-272](), [Scylla/IATReferenceScan.cpp:456-530]()

### Scanning Workflow

The reference scanning process analyzes executable memory pages to identify IAT usage patterns:

```mermaid
flowchart TD
    SCAN_START["startScan(imageBase, imageSize, iatAddress, iatSize)"]
    QUERY_MEM["VirtualQueryEx()<br/>Query Memory Regions"]
    CHECK_EXEC["isPageExecutable()<br/>Filter Executable Pages"]
    SCAN_PAGE["scanMemoryPage()<br/>Read and Analyze"]
    DECOMPOSE["distorm_decompose()<br/>Disassemble Instructions"]
    ANALYZE["analyzeInstruction()<br/>Check for References"]
    
    subgraph "Reference Detection"
        NORMAL["findNormalIatReference()<br/>IAT Pointer References"]
        DIRECT["findDirectIatReference*()<br/>Direct API References"]
    end
    
    SCAN_START --> QUERY_MEM
    QUERY_MEM --> CHECK_EXEC
    CHECK_EXEC --> SCAN_PAGE
    SCAN_PAGE --> DECOMPOSE
    DECOMPOSE --> ANALYZE
    
    ANALYZE --> NORMAL
    ANALYZE --> DIRECT
    
    NORMAL --> END_SCAN["Store References"]
    DIRECT --> END_SCAN
```

**Reference Scanning Workflow**

Sources: [Scylla/IATReferenceScan.cpp:49-97](), [Scylla/IATReferenceScan.cpp:128-184](), [Scylla/IATReferenceScan.cpp:186-203]()

## IAT Reconstruction Workflow

The complete IAT management workflow integrates discovery, analysis, and reconstruction:

```mermaid
flowchart TD
    START["IAT Management Start"]
    
    subgraph "Discovery Phase"
        SEARCH["IATSearch::searchImportAddressTableInProcess()"]
        VALIDATE["Validate IAT Boundaries"]
    end
    
    subgraph "Analysis Phase"
        RESOLVE["ApiReader::resolveImports()"]
        BUILD_TREE["ImportsHandling::displayAllImports()"]
        SCAN_REFS["IATReferenceScan::startScan()"]
    end
    
    subgraph "Reconstruction Phase"
        PATCH_REFS["patchNewIat()"]
        REBUILD["ImportRebuilder::rebuildImportTable()"]
        WRITE_PE["Write Fixed PE File"]
    end
    
    START --> SEARCH
    SEARCH --> VALIDATE
    VALIDATE --> RESOLVE
    RESOLVE --> BUILD_TREE
    BUILD_TREE --> SCAN_REFS
    SCAN_REFS --> PATCH_REFS
    PATCH_REFS --> REBUILD
    REBUILD --> WRITE_PE
    
    BUILD_TREE -->|User Editing| BUILD_TREE
```

**Complete IAT Management Workflow**

Sources: [Scylla/IATSearch.cpp:8-34](), [Scylla/ImportsHandling.cpp:229-261](), [Scylla/IATReferenceScan.cpp:375-410]()

The IAT management system provides comprehensive functionality for discovering, analyzing, and reconstructing import tables, forming the core of Scylla's import reconstruction capabilities. The modular design allows for flexible import analysis workflows while maintaining clear separation of concerns between discovery, tree management, and reference analysis components.

---

# Page: IAT Discovery and Search

# IAT Discovery and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/IATSearch.cpp](Scylla/IATSearch.cpp)
- [Scylla/IATSearch.h](Scylla/IATSearch.h)

</details>



## Purpose and Scope

The IAT Discovery and Search system is responsible for automatically locating Import Address Tables (IATs) within target processes. This system analyzes executable code to identify indirect calls and jumps that reference API functions through the IAT, then determines the precise boundaries and structure of these tables. For information about manipulating the discovered import data, see [Import Handling and Tree Management](#6.2). For details on scanning IAT references in executable code, see [IAT Reference Scanning](#6.3).

## Overview

The `IATSearch` class inherits from `ApiReader` and provides two main discovery algorithms: a basic heuristic-based approach and an advanced disassembly-based method. Both algorithms analyze executable memory to locate indirect function calls that target the IAT, then work backwards to determine the table's start address and size.

### IAT Discovery Workflow

```mermaid
flowchart TD
    A["searchImportAddressTableInProcess()"] --> B{"Advanced Mode?"}
    B -->|Yes| C["findIATAdvanced()"]
    B -->|No| D["findAPIAddressInIAT()"]
    
    C --> E["findExecutableMemoryPagesByStartAddress()"]
    E --> F["decomposeMemory()"]
    F --> G["findIATPointers()"]
    G --> H["filterIATPointersList()"]
    H --> I["Calculate IAT bounds"]
    
    D --> J["findIATPointer()"]
    J --> K["isIATPointerValid()"]
    K --> L["findIATStartAndSize()"]
    
    L --> M["findIATStartAddress()"]
    M --> N["findIATSize()"]
    
    I --> O["Return IAT address and size"]
    N --> O
```

Sources: [Scylla/IATSearch.cpp:8-34](), [Scylla/IATSearch.cpp:36-103](), [Scylla/IATSearch.h:13]()

## Search Algorithms

### Basic Search Algorithm

The basic algorithm follows a targeted approach starting from a specific address, typically the Original Entry Point (OEP). It disassembles small chunks of code to locate indirect calls or jumps.

```mermaid
flowchart TD
    A["findAPIAddressInIAT()"] --> B["Read 200-byte memory block"]
    B --> C["decomposeMemory()"]
    C --> D["findIATPointer()"]
    D --> E{"IAT pointer found?"}
    E -->|Yes| F["isIATPointerValid()"]
    E -->|No| G["findNextFunctionAddress()"]
    
    F --> H{"Valid pointer?"}
    H -->|Yes| I["Return IAT pointer"]
    H -->|No| G
    
    G --> J{"Counter < 8?"}
    J -->|Yes| B
    J -->|No| K["Return 0 (failed)"]
```

Sources: [Scylla/IATSearch.cpp:105-146](), [Scylla/IATSearch.cpp:148-177](), [Scylla/IATSearch.cpp:179-219]()

### Advanced Search Algorithm

The advanced algorithm analyzes entire executable memory regions using comprehensive disassembly to build a complete picture of IAT usage.

#### Advanced Search Process

```mermaid
flowchart TD
    A["findIATAdvanced()"] --> B["findExecutableMemoryPagesByStartAddress()"]
    B --> C["Allocate memory buffer"]
    C --> D["Read entire executable region"]
    D --> E["Initialize IAT pointer set"]
    
    E --> F["decomposeMemory()"]
    F --> G["findIATPointers()"]
    G --> H["Advance to next instruction block"]
    H --> I{"More memory to analyze?"}
    I -->|Yes| F
    I -->|No| J["filterIATPointersList()"]
    
    J --> K{"Valid pointers found?"}
    K -->|Yes| L["Calculate IAT bounds from pointer set"]
    K -->|No| M["Return false"]
    
    L --> N["Validate IAT size < 2MB"]
    N --> O["Return IAT address and size"]
```

Sources: [Scylla/IATSearch.cpp:36-103](), [Scylla/IATSearch.cpp:404-447](), [Scylla/IATSearch.cpp:362-402]()

## Code Analysis and Instruction Processing

### Instruction Analysis for IAT Detection

The system uses the distorm disassembler to identify relevant instructions that access the IAT. Different architectures require different analysis approaches:

| Architecture | Instruction Pattern | Detection Method |
|--------------|-------------------|------------------|
| x86 (32-bit) | `call dword ptr [address]` | `O_DISP` operand type |
| x64 (64-bit) | `call qword ptr [rip+offset]` | `FLAG_RIP_RELATIVE` flag |

```mermaid
flowchart TD
    A["findIATPointer()"] --> B["Iterate decomposed instructions"]
    B --> C{"Instruction type"}
    C -->|FC_CALL| D["Check instruction size >= 5"]
    C -->|FC_UNC_BRANCH| D
    C -->|Other| E["Continue to next"]
    
    D --> F{"Architecture"}
    F -->|x64| G["Check FLAG_RIP_RELATIVE"]
    F -->|x86| H["Check O_DISP operand"]
    
    G --> I["Extract RIP-relative target"]
    H --> J["Extract displacement address"]
    
    I --> K["Return IAT pointer"]
    J --> K
    E --> B
```

Sources: [Scylla/IATSearch.cpp:179-219](), [Scylla/IATSearch.cpp:362-402]()

### Function Traversal

The `findNextFunctionAddress()` method identifies control flow instructions to follow execution paths and discover additional IAT references.

Sources: [Scylla/IATSearch.cpp:148-177]()

## Validation and Filtering

### IAT Pointer Validation

The `isIATPointerValid()` method ensures discovered pointers actually reference valid API addresses or legitimate redirected imports.

```mermaid
flowchart TD
    A["isIATPointerValid()"] --> B["Read memory at IAT pointer"]
    B --> C["isApiAddressValid()"]
    C --> D{"Valid API address?"}
    D -->|Yes| E["Return true"]
    D -->|No| F{"Check redirects enabled?"}
    
    F -->|Yes| G{"Address in known memory region?"}
    F -->|No| H["Return false"]
    
    G -->|Yes| I["Return true (redirected)"]
    G -->|No| J["getMemoryRegionFromAddress()"]
    J --> H
```

Sources: [Scylla/IATSearch.cpp:221-258]()

### IAT Pointer List Filtering

The advanced search collects many potential IAT pointers that require filtering to remove false positives.

#### Filtering Algorithm

```mermaid
flowchart TD
    A["filterIATPointersList()"] --> B{"Pointer count <= 2?"}
    B -->|Yes| C["Return (no filtering needed)"]
    B -->|No| D["Start from middle of set"]
    
    D --> E["Check consecutive pointer gaps"]
    E --> F{"Gap > 0x100 bytes?"}
    F -->|Yes| G["Validate both pointers"]
    F -->|No| H["Continue to next pair"]
    
    G --> I{"Both pointers valid?"}
    I -->|Yes| J["Continue scanning"]
    I -->|No| K["Remove invalid pointers"]
    
    K --> L["Repeat until clean"]
    H --> J
    J --> M["Return filtered set"]
    L --> M
```

Sources: [Scylla/IATSearch.cpp:449-532]()

## IAT Boundary Detection

### Start Address Detection

The `findIATStartAddress()` method works backwards from a known IAT pointer to locate the table's beginning by identifying invalid memory patterns that typically precede IAT entries.

```mermaid
flowchart TD
    A["findIATStartAddress()"] --> B["Start at known IAT pointer"]
    B --> C["Move backwards through memory"]
    C --> D["isInvalidMemoryForIat()"]
    D --> E{"Current entry invalid?"}
    E -->|Yes| F["Check previous entry"]
    E -->|No| G["Continue backwards"]
    
    F --> H{"Previous entry also invalid?"}
    H -->|Yes| I["Check entry before that"]
    H -->|No| G
    
    I --> J{"Third entry back non-API?"}
    J -->|Yes| K["Found IAT start"]
    J -->|No| G
    
    G --> L{"Reached buffer start?"}
    L -->|Yes| M["Return base address"]
    L -->|No| C
```

Sources: [Scylla/IATSearch.cpp:298-327]()

### Size Calculation

The `findIATSize()` method scans forward from the IAT start to find the table's end by detecting consecutive invalid entries.

Sources: [Scylla/IATSearch.cpp:329-360]()

## Memory Management

### Memory Region Analysis

The system analyzes memory layout to ensure reliable IAT detection across different memory protection scenarios.

```mermaid
flowchart TD
    A["getMemoryBaseAndSizeForIat()"] --> B["VirtualQueryEx() on target address"]
    B --> C["Get neighboring memory regions"]
    C --> D["Check region states"]
    D --> E{"All regions committed?"}
    E -->|No| F["Use single region"]
    E -->|Yes| G["Check access permissions"]
    
    G --> H{"No PAGE_NOACCESS?"}
    H -->|No| F
    H -->|Yes| I["Check region sizes"]
    
    I --> J{"All sizes reasonable?"}
    J -->|No| F
    J -->|Yes| K["Combine all three regions"]
    
    F --> L["Return single region info"]
    K --> M["Return expanded region info"]
```

The system includes protection against anti-analysis techniques that use oversized memory sections to consume resources.

Sources: [Scylla/IATSearch.cpp:548-596](), [Scylla/IATSearch.cpp:534-546]()

---

# Page: Import Handling and Tree Management

# Import Handling and Tree Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ImportsHandling.cpp](Scylla/ImportsHandling.cpp)
- [Scylla/ImportsHandling.h](Scylla/ImportsHandling.h)

</details>



This document covers the `ImportsHandling` system, which manages the hierarchical tree view of imported APIs and provides operations for manipulating import data. This system serves as the central data model and UI controller for displaying and editing import information in Scylla's main interface.

For information about IAT discovery and scanning, see [IAT Discovery and Search](#6.1). For details about reference scanning and validation, see [IAT Reference Scanning](#6.3).

## Core Data Structures

The import handling system is built around three primary data structures that represent the hierarchical nature of import tables:

### Import Thunk Structure

Individual API imports are represented by `ImportThunk` objects, which contain both resolved and unresolved import information:

| Field | Type | Purpose |
|-------|------|---------|
| `va` | `DWORD_PTR` | Virtual address of the import |
| `rva` | `DWORD_PTR` | Relative virtual address |
| `apiAddressVA` | `DWORD_PTR` | Target API address |
| `ordinal` | `WORD` | API ordinal number |
| `hint` | `WORD` | Import hint value |
| `valid` | `bool` | Whether import is resolved |
| `suspect` | `bool` | Whether import is questionable |
| `moduleName` | `WCHAR[MAX_PATH]` | Containing module name |
| `name` | `CHAR[MAX_PATH]` | API function name |

**Import Thunk State Management**

```mermaid
graph LR
    A["Unresolved"] --> B["Valid"]
    A --> C["Invalid"]
    B --> D["Suspect"]
    B --> E["Confirmed"]
    C --> F["Cut/Removed"]
    D --> B
    D --> C
```

Sources: [Scylla/ImportsHandling.h:13-14](), [Scylla/Thunks.h]()

### Module Thunk Structure  

Modules containing imports are represented by `ImportModuleThunk` objects that aggregate related imports:

```mermaid
graph TB
    A["ImportModuleThunk"] --> B["firstThunk: DWORD_PTR"]
    A --> C["moduleName: WCHAR[MAX_PATH]"]
    A --> D["thunkList: map<DWORD_PTR, ImportThunk>"]
    A --> E["hTreeItem: CTreeItem"]
    A --> F["key: DWORD_PTR"]
    
    D --> G["ImportThunk 1"]
    D --> H["ImportThunk 2"]
    D --> I["ImportThunk N"]
```

Sources: [Scylla/ImportsHandling.h:14](), [Scylla/Thunks.h]()

## ImportsHandling Class Architecture

The `ImportsHandling` class serves as the central orchestrator for import tree management:

```mermaid
graph TB
    subgraph "ImportsHandling Class"
        A["moduleList: map<DWORD_PTR, ImportModuleThunk>"]
        B["moduleListNew: map<DWORD_PTR, ImportModuleThunk>"]
        C["itemData: hash_map<HTREEITEM, TreeItemData>"]
        D["TreeImports: CMultiSelectTreeViewCtrl&"]
        E["TreeIcons: CImageList"]
    end
    
    subgraph "UI Components"
        F["Tree View Control"]
        G["Icon Management"]
        H["Selection Handling"]
    end
    
    subgraph "Data Operations"
        I["Module Scanning"]
        J["Import Validation"]
        K["Tree Synchronization"]
    end
    
    A --> I
    B --> I
    C --> F
    D --> F
    E --> G
    
    F --> H
    G --> H
    I --> J
    J --> K
```

Sources: [Scylla/ImportsHandling.h:19-21](), [Scylla/ImportsHandling.h:69](), [Scylla/ImportsHandling.h:76-77]()

### Tree Item Data Mapping

The system maintains a mapping between tree view items and underlying data structures using the `TreeItemData` union:

```mermaid
graph LR
    A["HTREEITEM"] --> B["TreeItemData"]
    B --> C{"isModule?"}
    C -->|true| D["ImportModuleThunk*"]
    C -->|false| E["ImportThunk*"]
    
    D --> F["Module Display"]
    E --> G["API Display"]
```

Sources: [Scylla/ImportsHandling.h:59-67](), [Scylla/ImportsHandling.cpp:112-116]()

## Tree View Management

### Display and Visualization

The tree view uses a hierarchical structure with modules as parent nodes and individual imports as children:

```mermaid
graph TB
    A["Root"] --> B["kernel32.dll (5) FThunk: 0x401000"]
    A --> C["user32.dll (3) FThunk: 0x401020"]
    A --> D["? (2) FThunk: 0x401030"]
    
    B --> E["ord: 0123 name: GetProcAddress"]
    B --> F["ord: 0456 name: LoadLibraryA"]
    B --> G["ord: 0789 name: ExitProcess"]
    
    C --> H["ord: 0ABC name: MessageBoxA"]
    C --> I["ord: 0DEF name: SetWindowTextA"]
    
    D --> J["rva: 0x1030 ptr: 0x77E41234"]
    D --> K["rva: 0x1034 ptr: 0x77E41567"]
```

The display format for modules follows the pattern: `moduleName (count) FThunk: address`
The display format for imports varies based on resolution status:
- Resolved: `rva: address mod: module ord: ordinal name: function`  
- Unresolved: `rva: address ptr: pointer`

Sources: [Scylla/ImportsHandling.cpp:447](), [Scylla/ImportsHandling.cpp:433-438]()

### Icon System

Three icons indicate the status of imports and modules:

| Icon | Status | Usage |
|------|--------|-------|
| Check | Valid/Resolved | Confirmed imports and valid modules |
| Warning | Suspect | Questionable but valid imports |
| Error | Invalid | Unresolved or corrupted imports |

Sources: [Scylla/ImportsHandling.h:83-87](), [Scylla/ImportsHandling.cpp:54-66]()

## Import Operations

### Selection and Filtering

The system provides selective operations for working with subsets of imports:

```mermaid
graph LR
    A["selectImports()"] --> B{"Filter Type"}
    B -->|invalid| C["Select Invalid Imports"]
    B -->|suspect| D["Select Suspect Imports"]
    C --> E["Update Tree Selection"]
    D --> E
    E --> F["Ensure Visibility"]
```

Sources: [Scylla/ImportsHandling.cpp:303-331]()

### Validation and Invalidation

Individual imports and entire modules can be invalidated, which resets their resolved status:

```mermaid
graph TD
    A["invalidateImport()"] --> B["Get ImportThunk"]
    B --> C["Call invalidate()"]
    C --> D["Reset Fields"]
    D --> E["Update Tree Display"]
    E --> F["Update Counts"]
    
    G["invalidateModule()"] --> H["Get ImportModuleThunk"]  
    H --> I["Iterate thunkList"]
    I --> J["Invalidate Each Import"]
    J --> K["Update Module Display"]
```

Sources: [Scylla/ImportsHandling.cpp:333-379](), [Scylla/ImportsHandling.cpp:14-22]()

### Cutting and Removal

The system supports removing imports and modules from the tree:

```mermaid
graph TD
    A["cutImport()"] --> B{"Module Empty?"}
    B -->|Yes| C["Remove Module"]
    B -->|No| D["Update Module Info"]
    C --> E["Update Counts"]
    D --> E
    
    F["cutModule()"] --> G["Remove All Child Items"]
    G --> H["Remove Module"]
    H --> E
```

Sources: [Scylla/ImportsHandling.cpp:485-546]()

## Module List Management

### Scanning and Reorganization

The `scanAndFixModuleList()` function reorganizes imports into proper module groups:

```mermaid
graph TD
    A["scanAndFixModuleList()"] --> B["Iterate Current Modules"]
    B --> C["Process Each Import"]
    C --> D{"Import Has Module?"}
    D -->|No| E["Add to Unknown Module"]
    D -->|Yes| F{"New Module?"}
    F -->|Yes| G["Create New Module"]
    F -->|No| H["Add to Existing Module"]
    E --> I["Clear Old Lists"]
    G --> I
    H --> I
    I --> J["Replace moduleList"]
```

Sources: [Scylla/ImportsHandling.cpp:559-605]()

### Module Creation Logic

The system handles both known and unknown modules during reorganization:

```mermaid
graph LR
    A["API Import"] --> B{"Has Module Name?"}
    B -->|Yes| C["addModuleToModuleList()"]
    B -->|No| D["addUnknownModuleToModuleList()"]
    C --> E["addFunctionToModuleList()"]
    D --> F["addNotFoundApiToModuleList()"]
    E --> G["Updated moduleListNew"]
    F --> G
```

Sources: [Scylla/ImportsHandling.cpp:612-622](), [Scylla/ImportsHandling.cpp:642-651]()

## Statistics and Counting

The system maintains real-time statistics about import status:

```mermaid
graph LR
    A["updateCounts()"] --> B["Reset Counters"]
    B --> C["Iterate All Modules"]
    C --> D["Iterate All Imports"]
    D --> E{"Import Status?"}
    E -->|Invalid| F["m_invalidThunkCount++"]
    E -->|Suspect| G["m_suspectThunkCount++"]
    E -->|Valid| H["Continue"]
    F --> I["m_thunkCount++"]
    G --> I
    H --> I
```

Sources: [Scylla/ImportsHandling.cpp:128-156](), [Scylla/ImportsHandling.h:25-27]()

## UI Integration

### Tree View Control Integration

The `ImportsHandling` class integrates with a `CMultiSelectTreeViewCtrl` for display:

```mermaid
graph TB
    A["displayAllImports()"] --> B["Clear Tree View"]
    B --> C["Set Image List"]
    C --> D["Iterate moduleList"]
    D --> E["addDllToTreeView()"]
    E --> F["addApiToTreeView()"]
    F --> G["Update Tree Item Data"]
    G --> H["updateCounts()"]
```

Sources: [Scylla/ImportsHandling.cpp:229-261](), [Scylla/ImportsHandling.cpp:271-301]()

### Expansion State Management

Tree nodes can be collectively expanded or collapsed:

```mermaid
graph LR
    A["expandAllTreeNodes()"] --> B["changeExpandStateOfTreeNodes(TVE_EXPAND)"]
    C["collapseAllTreeNodes()"] --> D["changeExpandStateOfTreeNodes(TVE_COLLAPSE)"]
    B --> E["Iterate All Modules"]
    D --> E
    E --> F["Apply State to hTreeItem"]
```

Sources: [Scylla/ImportsHandling.cpp:798-821]()

---

# Page: IAT Reference Scanning

# IAT Reference Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/IATReferenceScan.cpp](Scylla/IATReferenceScan.cpp)
- [Scylla/IATReferenceScan.h](Scylla/IATReferenceScan.h)

</details>



The IAT Reference Scanning system analyzes executable code to locate references to Import Address Table (IAT) entries and API addresses. This component is crucial for import reconstruction, as it identifies how code accesses imported functions and enables proper patching during PE file rebuilding.

For information about IAT discovery and location, see [IAT Discovery and Search](#6.1). For details about import tree management, see [Import Handling and Tree Management](#6.2).

## Purpose and Scope

The `IATReferenceScan` class performs two primary functions:

1. **Normal Import Scanning**: Locates instructions that reference IAT entries indirectly (e.g., `call [iat_entry]`, `jmp [iat_entry]`)
2. **Direct Import Scanning**: Identifies instructions that directly reference API addresses outside the standard IAT mechanism

This scanning enables Scylla to:
- Track all code locations that depend on import addresses
- Patch references when moving or rebuilding the IAT
- Handle non-standard import patterns like direct API calls
- Generate jump tables for direct imports during reconstruction

## System Architecture

```mermaid
graph TB
    subgraph "IATReferenceScan System"
        IRS["IATReferenceScan"]
        IATREF["IATReference"]
        API["ApiReader"]
        PAH["ProcessAccessHelp"]
    end
    
    subgraph "Memory Analysis"
        VP["VirtualQueryEx()"]
        MEM["scanMemoryPage()"]
        DIST["distorm_decompose()"]
        ANALYZE["analyzeInstruction()"]
    end
    
    subgraph "Reference Detection"
        NORMAL["findNormalIatReference()"]
        DIRECT_CALL["findDirectIatReferenceCallJmp()"]
        DIRECT_MOV["findDirectIatReferenceMov()"]
        DIRECT_PUSH["findDirectIatReferencePush()"]
        DIRECT_LEA["findDirectIatReferenceLea()"]
    end
    
    subgraph "Patching Operations"
        PATCH_MEM["patchDirectImportsMemory()"]
        PATCH_IAT["patchNewIat()"]
        JUMP_TABLE["patchDirectJumpTable()"]
    end
    
    IRS --> VP
    VP --> MEM
    MEM --> DIST
    DIST --> ANALYZE
    
    ANALYZE --> NORMAL
    ANALYZE --> DIRECT_CALL
    ANALYZE --> DIRECT_MOV
    ANALYZE --> DIRECT_PUSH
    ANALYZE --> DIRECT_LEA
    
    IRS --> PATCH_MEM
    IRS --> PATCH_IAT
    IRS --> JUMP_TABLE
    
    IRS --> API
    IRS --> PAH
```

**Scanning and Detection Architecture**

Sources: [Scylla/IATReferenceScan.h:29-109](), [Scylla/IATReferenceScan.cpp:49-97]()

## Core Data Structures

### IATReference Class

The `IATReference` class represents a single reference to an IAT entry or API address found in the code:

| Field | Type | Purpose |
|-------|------|---------|
| `addressVA` | `DWORD_PTR` | Virtual address of the instruction making the reference |
| `targetPointer` | `DWORD_PTR` | Address of the IAT entry being referenced |
| `targetAddressInIat` | `DWORD_PTR` | The actual API address stored in the IAT |
| `instructionSize` | `BYTE` | Size of the referencing instruction |
| `type` | `IATReferenceType` | Type of reference (see below) |

### Reference Types

```mermaid
graph LR
    subgraph "Normal References"
        PTR_CALL["IAT_REFERENCE_PTR_CALL<br/>call [iat_entry]"]
        PTR_JMP["IAT_REFERENCE_PTR_JMP<br/>jmp [iat_entry]"]
    end
    
    subgraph "Direct References"
        DIR_CALL["IAT_REFERENCE_DIRECT_CALL<br/>call api_address"]
        DIR_JMP["IAT_REFERENCE_DIRECT_JMP<br/>jmp api_address"]
        DIR_MOV["IAT_REFERENCE_DIRECT_MOV<br/>mov reg, api_address"]
        DIR_PUSH["IAT_REFERENCE_DIRECT_PUSH<br/>push api_address"]
        DIR_LEA["IAT_REFERENCE_DIRECT_LEA<br/>lea reg, [api_address]"]
    end
```

**Reference Type Classification**

Sources: [Scylla/IATReferenceScan.h:8-16](), [Scylla/IATReferenceScan.h:18-26]()

## Scanning Process

### Memory Page Analysis

The scanning process iterates through all executable memory pages in the target process:

```mermaid
flowchart TD
    START["startScan()"] --> SETUP["Setup scan parameters"]
    SETUP --> QUERY["VirtualQueryEx() on memory region"]
    QUERY --> EXEC_CHECK{"Is page executable?"}
    EXEC_CHECK -->|Yes| SCAN["scanMemoryPage()"]
    EXEC_CHECK -->|No| NEXT["Move to next region"]
    SCAN --> DISASM["distorm_decompose()"]
    DISASM --> ANALYZE["analyzeInstruction()"]
    ANALYZE --> NEXT
    NEXT --> MORE{"More regions?"}
    MORE -->|Yes| QUERY
    MORE -->|No| COMPLETE["Scan complete"]
```

**Memory Scanning Flow**

The `startScan()` method [Scylla/IATReferenceScan.cpp:49-97]() performs the following steps:

1. **Initialize scan parameters**: Set IAT address, size, image base, and size
2. **Clear reference lists**: Reset `iatReferenceList` and `iatDirectImportList` vectors
3. **Iterate memory regions**: Use `VirtualQueryEx()` to examine each memory region
4. **Filter executable pages**: Only scan pages with executable protection
5. **Analyze page content**: Read and disassemble instructions in executable pages

Sources: [Scylla/IATReferenceScan.cpp:49-97](), [Scylla/IATReferenceScan.cpp:128-184]()

### Instruction Analysis

Each instruction is analyzed using the distorm disassembly engine:

```mermaid
graph TB
    INST["_DInst instruction"] --> ANALYZE["analyzeInstruction()"]
    
    ANALYZE --> NORMAL_CHECK{"ScanForNormalImports?"}
    ANALYZE --> DIRECT_CHECK{"ScanForDirectImports?"}
    
    NORMAL_CHECK -->|Yes| NORMAL["findNormalIatReference()"]
    DIRECT_CHECK -->|Yes| DIRECT_HANDLERS["Direct Reference Handlers"]
    
    subgraph "Direct Reference Detection"
        DIRECT_HANDLERS --> MOV["findDirectIatReferenceMov()"]
        DIRECT_HANDLERS --> CALL_JMP["findDirectIatReferenceCallJmp()"]
        DIRECT_HANDLERS --> PUSH["findDirectIatReferencePush()"]
        DIRECT_HANDLERS --> LEA["findDirectIatReferenceLea()"]
    end
    
    NORMAL --> VALIDATE["Validate IAT range"]
    MOV --> VALIDATE_DIRECT["Validate API address"]
    CALL_JMP --> VALIDATE_DIRECT
    PUSH --> VALIDATE_DIRECT
    LEA --> VALIDATE_DIRECT
    
    VALIDATE --> ADD_NORMAL["Add to iatReferenceList"]
    VALIDATE_DIRECT --> ADD_DIRECT["Add to iatDirectImportList"]
```

**Instruction Analysis Pipeline**

Sources: [Scylla/IATReferenceScan.cpp:186-203](), [Scylla/IATReferenceScan.cpp:205-273]()

## Normal IAT Reference Detection

Normal references are indirect calls or jumps through IAT entries. The detection logic differs between x86 and x64 architectures:

### x64 Architecture
- Uses RIP-relative addressing: `call [rip + offset]`
- Checks `FLAG_RIP_RELATIVE` flag
- Calculates target using `INSTRUCTION_GET_RIP_TARGET()`

### x86 Architecture  
- Uses direct displacement: `call [0x12345678]`
- Checks for `O_DISP` operand type
- Uses `instruction->disp` for target address

The `findNormalIatReference()` method [Scylla/IATReferenceScan.cpp:205-273]() validates that the target address falls within the known IAT range before adding references to the list.

Sources: [Scylla/IATReferenceScan.cpp:205-273](), [Scylla/IATReferenceScan.cpp:275-281]()

## Direct Import Detection

Direct imports bypass the standard IAT mechanism by referencing API addresses directly. Detection methods include:

### Call/Jump Instructions
```cpp
// x86: call 0x12345678 (5 bytes)
// Pattern: E8/E9 + 4-byte address
```

### MOV Instructions
```cpp
// x86: mov eax, 0x12345678 (5 bytes)
// x64: mov rax, 0x1234567812345678 (10 bytes)
```

### PUSH Instructions
```cpp
// x86: push 0x12345678 (5 bytes)
```

### LEA Instructions
```cpp
// x86: lea edx, [0x12345678] (6 bytes)
```

The `checkMemoryRangeAndAddToList()` method [Scylla/IATReferenceScan.cpp:532-560]() validates detected addresses by:

1. **Range validation**: Address must be > 0x000FFFFF and outside the PE image
2. **API validation**: Address must be a valid API using `ApiReader`
3. **IAT lookup**: Find corresponding IAT entry using `lookUpIatForPointer()`

Sources: [Scylla/IATReferenceScan.cpp:456-478](), [Scylla/IATReferenceScan.cpp:480-501](), [Scylla/IATReferenceScan.cpp:503-514](), [Scylla/IATReferenceScan.cpp:516-530]()

## Reference Patching

### Memory Patching

The system can patch references directly in process memory:

```mermaid
graph LR
    subgraph "Patching Operations"
        PATCH_NORMAL["patchNewIat()<br/>Update normal IAT references"]
        PATCH_DIRECT["patchDirectImportsMemory()<br/>Convert direct imports to IAT calls"]
    end
    
    subgraph "Patch Targets"
        MEMORY["Process Memory"]
        PE_FILE["PE File Dump"]
        JUMP_TABLE["Jump Table Section"]
    end
    
    PATCH_NORMAL --> MEMORY
    PATCH_NORMAL --> PE_FILE
    PATCH_DIRECT --> MEMORY
    PATCH_DIRECT --> JUMP_TABLE
```

**Reference Patching Overview**

### Direct Import Patching

Direct imports are converted to standard IAT calls by:

1. **Instruction modification**: Change direct calls to indirect calls through IAT
2. **Opcode patching**: Replace opcodes (e.g., `E8` → `FF 15` for call)
3. **Address calculation**: Compute new relative/absolute addresses

The `patchDirectImportInMemory()` method [Scylla/IATReferenceScan.cpp:309-345]() handles this conversion for both x86 and x64 architectures.

### Jump Table Generation

For complex direct import scenarios, the system can generate jump tables that redirect direct calls to IAT entries. The `patchDirectJumpTable()` method [Scylla/IATReferenceScan.cpp:619-657]() creates small trampolines of the form:

```assembly
; Jump table entry (6 bytes)
FF 25 [address]  ; jmp [iat_entry]
```

Sources: [Scylla/IATReferenceScan.cpp:119-126](), [Scylla/IATReferenceScan.cpp:309-345](), [Scylla/IATReferenceScan.cpp:375-410](), [Scylla/IATReferenceScan.cpp:619-657]()

## Statistics and Reporting

The system provides several metrics for analysis:

| Method | Purpose |
|--------|---------|
| `numberOfFoundDirectImports()` | Total count of direct import references |
| `numberOfFoundUniqueDirectImports()` | Count of unique API addresses referenced |
| `numberOfDirectImportApisNotInIat()` | Count of APIs not present in current IAT |
| `getSizeInBytesOfJumpTableInSection()` | Required size for jump table generation |

The `printDirectImportLog()` method [Scylla/IATReferenceScan.cpp:412-454]() generates detailed logs of all discovered direct imports, including instruction types, addresses, and resolved API names.

Sources: [Scylla/IATReferenceScan.cpp:11-47](), [Scylla/IATReferenceScan.cpp:412-454](), [Scylla/IATReferenceScan.cpp:697-734]()

---

# Page: PE File Operations

# PE File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ImportRebuilder.cpp](Scylla/ImportRebuilder.cpp)
- [Scylla/ImportRebuilder.h](Scylla/ImportRebuilder.h)
- [Scylla/MainGui.cpp](Scylla/MainGui.cpp)
- [Scylla/PeParser.cpp](Scylla/PeParser.cpp)
- [Scylla/PeParser.h](Scylla/PeParser.h)

</details>



This document covers Scylla's PE (Portable Executable) file manipulation capabilities, including parsing PE headers and sections, dumping process memory to disk, and reconstructing import tables. These operations form the core functionality that enables Scylla to extract and repair executable files from memory.

For information about IAT discovery and analysis that precedes PE reconstruction, see [Import Address Table Management](#6). For details about the GUI interfaces that trigger these operations, see [Main Interface](#4.1).

## PE File Parsing System

The `PeParser` class provides comprehensive PE file manipulation capabilities, supporting both reading from disk files and extracting from process memory. It handles both 32-bit and 64-bit PE formats and manages the complete PE structure including headers, sections, and overlays.

```mermaid
graph TB
    subgraph "PE File Sources"
        FH["File Handle<br/>CreateFile()"]
        PM["Process Memory<br/>ReadProcessMemory()"]
    end
    
    subgraph "PeParser Core"
        PP["PeParser<br/>Main Controller"]
        DH["DOS Header<br/>pDosHeader"]
        NH32["NT Header 32<br/>pNTHeader32"]
        NH64["NT Header 64<br/>pNTHeader64"]
        SH["Section Headers<br/>listPeSection"]
    end
    
    subgraph "Memory Management"
        HM["Header Memory<br/>headerMemory"]
        SD["Section Data<br/>PeFileSection.data"]
        OV["Overlay Data<br/>overlayData"]
    end
    
    subgraph "Operations"
        RP["readPeHeaderFromFile()<br/>readPeHeaderFromProcess()"]
        RS["readPeSectionsFromFile()<br/>readPeSectionsFromProcess()"]
        SP["savePeFileToDisk()"]
        DP["dumpProcess()"]
    end
    
    FH --> RP
    PM --> RP
    RP --> DH
    RP --> NH32
    RP --> NH64
    
    DH --> HM
    NH32 --> HM
    NH64 --> HM
    
    RS --> SD
    RS --> SH
    
    PP --> RP
    PP --> RS
    PP --> SP
    PP --> DP
    
    DP --> SP
    SP --> OV
```

**Sources:** [Scylla/PeParser.h:23-143](), [Scylla/PeParser.cpp:10-55]()

### PE Header Processing

The parser initializes by reading PE headers with adaptive sizing to handle malformed files. It starts with an initial read size and expands if necessary based on the actual PE structure discovered.

```mermaid
flowchart TD
    START["Start PE Parsing"]
    IRS["getInitialHeaderReadSize()<br/>~0x500 bytes"]
    READ["Read Initial Headers"]
    VAL["isValidPeFile()<br/>Check DOS/NT signatures"]
    CALC["calcCorrectPeHeaderSize()<br/>Calculate actual size needed"]
    REREAD["Re-read with correct size"]
    PARSE["getDosAndNtHeader()<br/>Parse structures"]
    
    START --> IRS
    IRS --> READ
    READ --> VAL
    VAL -->|Valid| CALC
    VAL -->|Invalid| END["Return false"]
    CALC -->|Size OK| PARSE
    CALC -->|Need more| REREAD
    REREAD --> PARSE
    PARSE --> END
```

**Sources:** [Scylla/PeParser.cpp:198-287](), [Scylla/PeParser.cpp:418-453]()

### Section Management

The parser maintains a vector of `PeFileSection` objects that encapsulate both the section header and the actual section data. Smart reading algorithms detect the actual end of sections by scanning backwards from the end to find non-null data.

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `PeFileSection` | Section container | `sectionHeader`, `data`, `dataSize`, `normalSize` |
| `getSectionHeaders()` | Header extraction | Populates `listPeSection` vector |
| `readSectionFrom()` | Smart data reading | Detects actual vs. declared section sizes |
| `convertRVAToOffsetVector()` | Address translation | Maps virtual addresses to file offsets |

**Sources:** [Scylla/PeParser.h:7-21](), [Scylla/PeParser.cpp:345-363](), [Scylla/PeParser.cpp:540-644]()

## Memory Dumping Operations

Scylla provides multiple dumping modes through the main GUI, each targeting different scenarios for extracting executables from memory. The operations integrate `PeParser` with process access capabilities to create reconstructed PE files.

### Process Dumping Workflow

```mermaid
sequenceDiagram
    participant GUI as "MainGui"
    participant PA as "ProcessAccessHelp"
    participant PP as "PeParser"
    participant FS as "File System"
    
    GUI->>GUI: "dumpActionHandler()"
    GUI->>GUI: "checkSuspendProcess()"
    
    alt "Use PE header from disk"
        GUI->>PP: "new PeParser(filename, true)"
    else "Use PE header from memory"
        GUI->>PP: "new PeParser(moduleBase, true)"
    end
    
    PP->>PA: "readMemoryPartlyFromProcess()"
    PP->>PP: "readPeSectionsFromProcess()"
    PP->>PP: "setDefaultFileAlignment()"
    PP->>PP: "alignAllSectionHeaders()"
    PP->>PP: "fixPeHeader()"
    PP->>FS: "savePeFileToDisk()"
    
    GUI->>GUI: "Log success/failure"
```

**Sources:** [Scylla/MainGui.cpp:1212-1286](), [Scylla/PeParser.cpp:1097-1139]()

### Selective Section Dumping

The `dumpSectionActionHandler()` provides fine-grained control over which sections to include in the dump, allowing users to exclude damaged or unnecessary sections.

**Sources:** [Scylla/MainGui.cpp:1147-1210]()

## Import Table Rebuilding

The `ImportRebuilder` class extends `PeParser` to reconstruct import tables, creating new import sections with properly formatted import descriptors and thunk data. This process is essential for creating functional executables from unpacked code.

### Import Rebuilding Architecture

```mermaid
graph TB
    subgraph "Input Data"
        ML["Module List<br/>map<DWORD_PTR, ImportModuleThunk>"]
        IAT["Original IAT<br/>Import Address Table"]
        OFT["Optional OFT<br/>Original First Thunk"]
    end
    
    subgraph "ImportRebuilder"
        IR["ImportRebuilder<br/>extends PeParser"]
        CIS["createNewImportSection()"]
        FIS["fillImportSection()"]
        CS["calculateImportSizes()"]
    end
    
    subgraph "New Import Section Layout"
        JT["Jump Table<br/>(optional)"]
        NIAT["New IAT<br/>(optional)"]
        OFTA["OFT Array<br/>(optional)"]
        ID["Import Descriptors<br/>IMAGE_IMPORT_DESCRIPTOR[]"]
        IN["Import Names<br/>Module + API names"]
    end
    
    subgraph "Output Operations"
        PATCH["Patch References<br/>patchFileForNewIatLocation()"]
        SAVE["Save PE File<br/>savePeFileToDisk()"]
    end
    
    ML --> CS
    IAT --> CS
    CS --> CIS
    CIS --> FIS
    
    FIS --> JT
    FIS --> NIAT
    FIS --> OFTA
    FIS --> ID
    FIS --> IN
    
    JT --> PATCH
    NIAT --> PATCH
    PATCH --> SAVE
```

**Sources:** [Scylla/ImportRebuilder.h:9-74](), [Scylla/ImportRebuilder.cpp:18-54]()

### Import Section Construction

The rebuilder calculates required space for all import components and creates a new section with a configurable name (default ".SCY"). The section layout is carefully organized to maintain proper alignment and accessibility.

```mermaid
flowchart LR
    subgraph "Size Calculation"
        CALC["calculateImportSizes()"]
        MOD["Module name lengths"]
        API["API name lengths + hints"]
        DESC["Import descriptor count"]
        THUNK["Thunk array sizes"]
    end
    
    subgraph "Section Creation"
        SECT["addNewLastSection()"]
        NAME["Section name (.SCY)"]
        SIZE["Total calculated size"]
        PERMS["RWX permissions"]
    end
    
    subgraph "Data Population"
        FILL["fillImportSection()"]
        WNAME["Write module names"]
        WAPI["Write API names/hints"]
        WDESC["Write import descriptors"]
        WTHUNK["Write thunk arrays"]
    end
    
    CALC --> MOD
    CALC --> API
    CALC --> DESC
    CALC --> THUNK
    
    MOD --> SECT
    API --> SECT
    DESC --> SECT
    THUNK --> SECT
    
    SECT --> NAME
    SECT --> SIZE
    SECT --> PERMS
    
    NAME --> FILL
    SIZE --> FILL
    PERMS --> FILL
    
    FILL --> WNAME
    FILL --> WAPI
    FILL --> WDESC
    FILL --> WTHUNK
```

**Sources:** [Scylla/ImportRebuilder.cpp:316-360](), [Scylla/ImportRebuilder.cpp:162-276]()

## PE File Reconstruction Features

### Header Fixing and Alignment

The reconstruction process includes comprehensive PE header repair to ensure the resulting file is valid and loadable. This includes updating data directories, section alignments, and size calculations.

| Operation | Function | Purpose |
|-----------|----------|---------|
| Data Directory Cleanup | `fixPeHeader()` | Removes bound imports, zeros invalid entries |
| Section Alignment | `alignAllSectionHeaders()` | Ensures proper file/section alignment |
| Size Calculation | `getSectionHeaderBasedSizeOfImage()` | Updates `SizeOfImage` field |
| Checksum Update | `updatePeHeaderChecksum()` | Optional PE checksum generation |

**Sources:** [Scylla/PeParser.cpp:949-1005](), [Scylla/PeParser.cpp:1061-1095]()

### Advanced Features

The system supports several advanced reconstruction scenarios:

- **OFT Support**: Original First Thunk arrays for better compatibility with some loaders
- **New IAT Relocation**: Moving the IAT to the new import section with automatic reference patching  
- **Direct Import Jump Tables**: Support for direct import calls through jump table intermediaries
- **Overlay Preservation**: Maintaining data appended after the last section

**Sources:** [Scylla/ImportRebuilder.cpp:435-485](), [Scylla/PeParser.cpp:1160-1206]()

## Integration with Main Interface

The PE operations integrate seamlessly with the main GUI through action handlers that manage file dialogs, process suspension, and user feedback. Each operation provides comprehensive logging and error handling.

### Main GUI Integration Points

```mermaid
graph LR
    subgraph "User Actions"
        DUMP["Dump Process"]
        DUMPSEC["Dump Section"]
        DUMPMEM["Dump Memory"]
        REBUILD["PE Rebuild"]
        FIX["Fix Dump"]
    end
    
    subgraph "Action Handlers"
        DAH["dumpActionHandler()"]
        DSAH["dumpSectionActionHandler()"]
        DMAH["dumpMemoryActionHandler()"]
        PRAH["peRebuildActionHandler()"]
        DFAH["dumpFixActionHandler()"]
    end
    
    subgraph "PE Operations"
        PP["PeParser"]
        IR["ImportRebuilder"]
        PAH["ProcessAccessHelp"]
    end
    
    DUMP --> DAH
    DUMPSEC --> DSAH
    DUMPMEM --> DMAH
    REBUILD --> PRAH
    FIX --> DFAH
    
    DAH --> PP
    DSAH --> PP
    DMAH --> PAH
    PRAH --> PP
    DFAH --> IR
```

**Sources:** [Scylla/MainGui.cpp:286-309](), [Scylla/MainGui.cpp:1124-1397]()

---

# Page: PE File Parsing and Manipulation

# PE File Parsing and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ImportRebuilder.cpp](Scylla/ImportRebuilder.cpp)
- [Scylla/ImportRebuilder.h](Scylla/ImportRebuilder.h)
- [Scylla/PeParser.cpp](Scylla/PeParser.cpp)
- [Scylla/PeParser.h](Scylla/PeParser.h)

</details>



This document covers Scylla's PE (Portable Executable) file parsing and manipulation capabilities. The system provides comprehensive functionality for reading, analyzing, and reconstructing PE files from both disk files and process memory. For information about import table discovery and management, see [Import Address Table Management](#6). For details about the import rebuilding process specifically, see [Import Table Rebuilding](#7.2).

## Core PE Parser Architecture

The PE parsing system is built around the `PeParser` class, which provides dual-mode operation for handling PE files from disk or directly from process memory. The parser supports both 32-bit and 64-bit PE formats and handles all major PE structures including headers, sections, and data directories.

### PeParser Class Structure

```mermaid
classDiagram
    class PeParser {
        +PeParser(file, readSectionHeaders)
        +PeParser(moduleBase, readSectionHeaders)
        +isValidPeFile() bool
        +isPE32() bool
        +isPE64() bool
        +getNumberOfSections() WORD
        +readPeSectionsFromFile() bool
        +readPeSectionsFromProcess() bool
        +savePeFileToDisk(newFile) bool
        +dumpProcess(modBase, entryPoint, dumpFilePath) bool
        -pDosHeader PIMAGE_DOS_HEADER
        -pNTHeader32 PIMAGE_NT_HEADERS32
        -pNTHeader64 PIMAGE_NT_HEADERS64
        -listPeSection vector~PeFileSection~
        -headerMemory BYTE*
        -fileMemory BYTE*
    }
    
    class PeFileSection {
        +sectionHeader IMAGE_SECTION_HEADER
        +data BYTE*
        +dataSize DWORD
        +normalSize DWORD
    }
    
    class ImportRebuilder {
        +rebuildImportTable(newFilePath, moduleList) bool
        +enableOFTSupport()
        +enableNewIatInSection(iatAddress, iatSize)
        -pImportDescriptor PIMAGE_IMPORT_DESCRIPTOR
        -numberOfImportDescriptors size_t
        -sizeOfImportSection size_t
    }
    
    PeParser ||--o{ PeFileSection : "contains"
    ImportRebuilder --|> PeParser : "extends"
```

Sources: [Scylla/PeParser.h:23-143](), [Scylla/PeParser.cpp:10-95](), [Scylla/ImportRebuilder.h:9-74]()

## PE File Structure Parsing

The parser handles the complete PE file structure, from DOS header through section data. It supports both file-based and memory-based parsing with automatic header validation and format detection.

### PE Header Processing Workflow

```mermaid
flowchart TD
    A["File/Memory Input"] --> B["Read Initial Header"]
    B --> C["getDosAndNtHeader()"]
    C --> D{"isValidPeFile()?"}
    D -->|Yes| E["calcCorrectPeHeaderSize()"]
    D -->|No| F["Return Error"]
    E --> G{"Size Sufficient?"}
    G -->|No| H["Re-read with Correct Size"]
    G -->|Yes| I["Parse Section Headers"]
    H --> I
    I --> J["getSectionHeaders()"]
    J --> K["Complete PE Structure"]
    
    style A fill:#e1f5fe
    style K fill:#e8f5e8
    style F fill:#ffebee
```

Sources: [Scylla/PeParser.cpp:198-231](), [Scylla/PeParser.cpp:234-287](), [Scylla/PeParser.cpp:391-441]()

The header parsing process begins with reading an initial header size using `getInitialHeaderReadSize()` [Scylla/PeParser.cpp:443-452](), then validates the PE structure and recalculates the exact size needed using `calcCorrectPeHeaderSize()` [Scylla/PeParser.cpp:418-441](). This ensures proper handling of PE files with varying header sizes.

## Section Management

PE sections are managed through the `PeFileSection` class and stored in the `listPeSection` vector. The parser provides comprehensive section manipulation capabilities including reading, writing, and creating new sections.

### Section Data Operations

| Operation | File Mode | Memory Mode | Key Methods |
|-----------|-----------|-------------|-------------|
| Read Section Headers | `readPeHeaderFromFile()` | `readPeHeaderFromProcess()` | `getSectionHeaders()` |
| Read Section Data | `readPeSectionsFromFile()` | `readPeSectionsFromProcess()` | `readSectionFrom()` |
| Write Sections | `savePeFileToDisk()` | N/A | `writeZeroMemoryToFile()` |
| Add New Section | `addNewLastSection()` | `addNewLastSection()` | `alignAllSectionHeaders()` |

The section reading process optimizes memory usage by detecting the actual end of section data using `isMemoryNotNull()` [Scylla/PeParser.cpp:647-658](), which scans backwards from the end to find the last non-zero byte, reducing unnecessary data storage.

### RVA/Offset Conversion System

```mermaid
flowchart LR
    A["RVA Input"] --> B["convertRVAToOffsetVectorIndex()"]
    B --> C{"Section Found?"}
    C -->|Yes| D["Calculate File Offset"]
    C -->|No| E["Return Error"]
    D --> F["convertRVAToOffsetVector()"]
    F --> G["File Offset Output"]
    
    H["File Offset Input"] --> I["convertOffsetToRVAVector()"]
    I --> J{"Section Found?"}
    J -->|Yes| K["Calculate RVA"]
    J -->|No| L["Return Error"]
    K --> M["RVA Output"]
```

Sources: [Scylla/PeParser.cpp:897-947](), [Scylla/PeParser.h:68-72]()

## File Reconstruction and Dumping

The parser provides robust file reconstruction capabilities for creating valid PE files from memory dumps or modified structures. This includes header fixing, section alignment, and overlay preservation.

### Process Dumping Workflow

```mermaid
flowchart TD
    A["dumpProcess() Called"] --> B["readPeSectionsFromProcess()"]
    B --> C["setDefaultFileAlignment()"]
    C --> D["setEntryPointVa()"]
    D --> E["alignAllSectionHeaders()"]
    E --> F["fixPeHeader()"]
    F --> G["getFileOverlay()"]
    G --> H["savePeFileToDisk()"]
    
    I["Header Fixing"] --> J["Remove IAT Directory"]
    I --> K["Update Data Directories"]
    I --> L["Calculate SizeOfImage"]
    I --> M["Set Correct ImageBase"]
    
    F --> I
```

Sources: [Scylla/PeParser.cpp:1097-1115](), [Scylla/PeParser.cpp:949-1004](), [Scylla/PeParser.cpp:1061-1095]()

The `fixPeHeader()` method [Scylla/PeParser.cpp:949-1004]() performs critical PE header corrections including:
- Removing bound import directories
- Zeroing unused data directory entries
- Updating `SizeOfImage` based on section headers
- Setting correct optional header sizes
- Removing IAT directory entries via `removeIatDirectory()` [Scylla/PeParser.cpp:1007-1037]()

## Memory vs File Operations

The parser supports dual-mode operation with separate code paths for file-based and memory-based PE handling, each optimized for their respective access patterns.

### Dual-Mode Architecture

```mermaid
graph TB
    subgraph "File Mode"
        A["CreateFile()"] --> B["ReadFile()"]
        B --> C["File Header Reading"]
        C --> D["Section Data Reading"]
    end
    
    subgraph "Memory Mode" 
        E["ProcessAccessHelp"] --> F["readMemoryPartlyFromProcess()"]
        F --> G["Memory Header Reading"]
        G --> H["Memory Section Reading"]
    end
    
    subgraph "Common Processing"
        I["getDosAndNtHeader()"]
        J["Section Validation"]
        K["PE Structure Building"]
    end
    
    C --> I
    G --> I
    I --> J
    J --> K
```

Sources: [Scylla/PeParser.cpp:234-287](), [Scylla/PeParser.cpp:198-231](), [Scylla/PeParser.cpp:312-342](), [Scylla/PeParser.cpp:290-309]()

## Import Table Rebuilding Integration

The `ImportRebuilder` class extends `PeParser` to provide specialized import table reconstruction capabilities. It creates new import sections and rebuilds the complete import table structure.

### Import Rebuilding Process

```mermaid
flowchart TD
    A["rebuildImportTable()"] --> B["buildNewImportTable()"]
    B --> C["createNewImportSection()"]
    C --> D["calculateImportSizes()"]
    D --> E["addNewLastSection()"]
    E --> F["fillImportSection()"]
    F --> G["addImportDescriptor()"]
    G --> H["addImportToImportTable()"]
    H --> I["Update Data Directories"]
    I --> J["alignAllSectionHeaders()"]
    J --> K["savePeFileToDisk()"]
```

Sources: [Scylla/ImportRebuilder.cpp:18-53](), [Scylla/ImportRebuilder.cpp:56-118](), [Scylla/ImportRebuilder.cpp:121-147]()

The rebuilder supports advanced features including:
- **OFT Support**: Original First Thunk array creation via `enableOFTSupport()` [Scylla/ImportRebuilder.cpp:435-437]()
- **New IAT Section**: Relocating IAT to new section via `enableNewIatInSection()` [Scylla/ImportRebuilder.cpp:440-449]()
- **Direct Import Patching**: Jump table creation for direct imports [Scylla/ImportRebuilder.cpp:475-485]()

## Error Handling and Validation

The parser implements comprehensive validation throughout the parsing process, with specific checks for malformed PE files and memory access errors.

### Validation Methods

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `isValidPeFile()` | Validates DOS and NT signatures | `bool` |
| `isPE32()` / `isPE64()` | Checks PE format type | `bool` |
| `isTargetFileSamePeFormat()` | Matches target architecture | `bool` |
| `hasDirectory()` | Validates data directory presence | `bool` |

Sources: [Scylla/PeParser.cpp:130-148](), [Scylla/PeParser.cpp:97-127](), [Scylla/PeParser.cpp:151-164]()

The validation system ensures robust handling of corrupted or malicious PE files by checking signatures, bounds, and structural integrity at each parsing stage.

---

# Page: Import Table Rebuilding

# Import Table Rebuilding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ImportRebuilder.cpp](Scylla/ImportRebuilder.cpp)
- [Scylla/ImportRebuilder.h](Scylla/ImportRebuilder.h)
- [Scylla/PeParser.cpp](Scylla/PeParser.cpp)
- [Scylla/PeParser.h](Scylla/PeParser.h)

</details>



This document covers the import table reconstruction system in Scylla, specifically focusing on the `ImportRebuilder` class and its associated components. This system is responsible for creating new import tables in PE files and rebuilding Import Address Tables (IATs) during the reconstruction process.

For information about PE file parsing and manipulation, see [PE File Parsing and Manipulation](#7.1). For IAT discovery and scanning, see [IAT Discovery and Search](#6.1) and [IAT Reference Scanning](#6.3).

## Overview

The import table rebuilding system reconstructs the import directory structure of PE files, creating new import sections that contain properly formatted import descriptors, thunk data, and module/API name strings. The system supports advanced features including Original First Thunk (OFT) arrays, new IAT placement within custom sections, and direct import jump tables.

## Import Rebuilding Architecture

```mermaid
graph TB
    subgraph "Core Import Rebuilding Components"
        IR["ImportRebuilder<br/>(inherits PeParser)"]
        MT["ImportModuleThunk<br/>Module Container"]
        IT["ImportThunk<br/>Individual Import"]
        IRS["IATReferenceScan<br/>Reference Patcher"]
    end
    
    subgraph "PE Structure Components"
        IID["IMAGE_IMPORT_DESCRIPTOR<br/>Import Directory Entry"]
        ITD["IMAGE_THUNK_DATA<br/>IAT/OFT Entry"]
        IBN["IMAGE_IMPORT_BY_NAME<br/>Named Import"]
    end
    
    subgraph "Section Management"
        NS["New Import Section<br/>(.SCY default)"]
        JT["Jump Table<br/>(optional)"]
        NIAT["New IAT<br/>(optional)"]
        OFT["Original First Thunk<br/>(optional)"]
    end
    
    IR --> MT
    IR --> IRS
    MT --> IT
    IR --> IID
    IR --> ITD
    IR --> IBN
    
    IR --> NS
    NS --> JT
    NS --> NIAT
    NS --> OFT
    
    style IR fill:#e8f5e8
    style NS fill:#f3e5f5
    style IRS fill:#fff3e0
```

**Import Rebuilding System Architecture**

Sources: [Scylla/ImportRebuilder.h:1-74](), [Scylla/ImportRebuilder.cpp:1-487]()

## Key Data Structures

The import rebuilding system works with several key data structures that represent different aspects of the import table:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `ImportModuleThunk` | Represents a single DLL module | `moduleName`, `firstThunk`, `thunkList` |
| `ImportThunk` | Represents individual API import | `rva`, `name`, `ordinal`, `hint` |
| `IMAGE_IMPORT_DESCRIPTOR` | PE import directory entry | `FirstThunk`, `Name`, `OriginalFirstThunk` |
| `IMAGE_THUNK_DATA` | IAT/OFT array entry | `AddressOfData` (union) |
| `IMAGE_IMPORT_BY_NAME` | Named import structure | `Hint`, `Name` |

Sources: [Scylla/ImportRebuilder.h:35-56](), [Scylla/Thunks.h]()

## Import Rebuilding Process Flow

```mermaid
flowchart TD
    Start["rebuildImportTable()"] --> Validate["Validate PE File"]
    Validate --> ReadSections["readPeSectionsFromFile()"]
    ReadSections --> SetAlign["setDefaultFileAlignment()"]
    SetAlign --> BuildTable["buildNewImportTable()"]
    
    subgraph "buildNewImportTable()"
        CreateSection["createNewImportSection()"]
        CalcSizes["calculateImportSizes()"]
        FillSection["fillImportSection()"]
        SetFlags["setFlagToIATSection()"]
        UpdateDir["Update Import Directory"]
    end
    
    BuildTable --> CreateSection
    CreateSection --> CalcSizes
    CalcSizes --> FillSection
    FillSection --> SetFlags
    SetFlags --> UpdateDir
    
    UpdateDir --> AlignHeaders["alignAllSectionHeaders()"]
    AlignHeaders --> FixHeader["fixPeHeader()"]
    FixHeader --> CheckNewIAT{"newIatInSection?"}
    
    CheckNewIAT -->|Yes| PatchIAT["patchFileForNewIatLocation()"]
    CheckNewIAT -->|No| CheckJumpTable{"BuildDirectImportsJumpTable?"}
    PatchIAT --> CheckJumpTable
    
    CheckJumpTable -->|Yes| PatchJump["patchFileForDirectImportJumpTable()"]
    CheckJumpTable -->|No| SaveFile["savePeFileToDisk()"]
    PatchJump --> SaveFile
    
    style CreateSection fill:#e8f5e8
    style FillSection fill:#f3e5f5
    style PatchIAT fill:#fff3e0
```

**Import Table Rebuilding Process Flow**

Sources: [Scylla/ImportRebuilder.cpp:18-54](), [Scylla/ImportRebuilder.cpp:56-119]()

## Import Section Structure

The `ImportRebuilder` creates a new section with a specific layout that accommodates various import table features:

```mermaid
graph TB
    subgraph "New Import Section Layout"
        JumpTable["1. Direct Imports Jump Table<br/>(optional)"]
        NewIAT["2. New IAT Array<br/>(optional)"]
        OFTArray["3. Original First Thunk Array<br/>(optional)"]
        ImportDesc["4. Import Descriptors<br/>(required)"]
        ModNames["5. Module Names<br/>(null-terminated strings)"]
        APINames["6. API Names & Hints<br/>(IMAGE_IMPORT_BY_NAME)"]
    end
    
    JumpTable --> NewIAT
    NewIAT --> OFTArray
    OFTArray --> ImportDesc
    ImportDesc --> ModNames
    ModNames --> APINames
    
    style JumpTable fill:#e8f5e8
    style ImportDesc fill:#f3e5f5
    style APINames fill:#fff3e0
```

**Import Section Memory Layout**

Sources: [Scylla/ImportRebuilder.cpp:179-202](), [Scylla/ImportRebuilder.cpp:121-148]()

## Size Calculation and Memory Management

The system calculates required memory sizes before creating the import section:

### Size Calculation Process

The `calculateImportSizes()` function computes:

- **Import Descriptors**: `(moduleCount + 1) * sizeof(IMAGE_IMPORT_DESCRIPTOR)`
- **OFT Arrays**: One `DWORD_PTR` per import plus null terminators
- **Module Names**: Length of each DLL name plus null terminators  
- **API Names**: `sizeof(WORD)` (hint) plus name length plus null terminator

**Special Import Descriptors**: Additional descriptors are created when IAT entries are non-contiguous, detected by checking if `(lastRVA + sizeof(DWORD_PTR)) != currentRVA`.

Sources: [Scylla/ImportRebuilder.cpp:316-360](), [Scylla/ImportRebuilder.cpp:336-342]()

## Advanced IAT Reconstruction Features

### New IAT in Section

When `enableNewIatInSection()` is called, the system:

1. **Creates New IAT**: Places a new IAT at the beginning of the import section
2. **Updates References**: Uses `IATReferenceScan` to find and patch all references to the old IAT
3. **Adjusts Addresses**: Recalculates all thunk RVAs relative to the new IAT location

```mermaid
graph LR
    OldIAT["Old IAT Location<br/>(original process)"] --> Scan["IATReferenceScan<br/>findAllReferences()"]
    Scan --> NewIAT["New IAT Location<br/>(import section)"]
    NewIAT --> Patch["patchNewIat()<br/>update all references"]
    
    style OldIAT fill:#ffeeee
    style NewIAT fill:#eeffee
    style Patch fill:#fff3e0
```

**IAT Relocation Process**

Sources: [Scylla/ImportRebuilder.cpp:440-450](), [Scylla/ImportRebuilder.cpp:457-473]()

### Original First Thunk Support

OFT arrays provide backup import information and are enabled via `enableOFTSupport()`:

- **Parallel Arrays**: OFT mirrors the IAT structure but points to import names instead of resolved addresses
- **Loader Compatibility**: Some packers/protectors require OFT for proper import resolution
- **Section Placement**: OFT arrays are placed before import descriptors in the section layout

Sources: [Scylla/ImportRebuilder.cpp:435-438](), [Scylla/ImportRebuilder.cpp:231-257]()

## Import Thunk Processing

```mermaid
flowchart TD
    ProcessThunk["addImportToImportTable()"] --> CheckName{"Import by name?"}
    CheckName -->|No| Ordinal["Set IMAGE_ORDINAL_FLAG<br/>pThunk->AddressOfData = ordinal"]
    CheckName -->|Yes| ByName["Create IMAGE_IMPORT_BY_NAME"]
    
    ByName --> SetHint["pImportByName->Hint = hint"]
    SetHint --> CopyName["memcpy(Name, importName)"]
    CopyName --> SetRVA["pThunk->AddressOfData = RVA"]
    SetRVA --> NullNext["pThunk[1].AddressOfData = 0"]
    
    Ordinal --> Return["Return string length"]
    NullNext --> Return
    
    style CheckName fill:#f3e5f5
    style ByName fill:#e8f5e8
    style SetRVA fill:#fff3e0
```

**Import Thunk Processing Logic**

Sources: [Scylla/ImportRebuilder.cpp:362-397]()

## Memory Pointer Management

The `getMemoryPointerFromRVA()` function handles dynamic section allocation:

1. **Section Lookup**: Finds the appropriate section for the given RVA
2. **Size Validation**: Ensures section data buffer can accommodate the required space
3. **Dynamic Expansion**: Reallocates and copies section data if more space is needed
4. **Minimum Size**: Guarantees space for at least one IAT address (`sizeof(DWORD_PTR) * 2`)

Sources: [Scylla/ImportRebuilder.cpp:399-433]()

## Integration with Reference Scanning

The `ImportRebuilder` integrates with `IATReferenceScan` for comprehensive import reconstruction:

- **Direct Import Scanning**: Identifies code that directly calls import APIs
- **Reference Patching**: Updates all code references to point to new IAT locations  
- **Jump Table Creation**: Builds trampolines for direct import calls when needed

The integration occurs through the `iatReferenceScan` member and methods like `patchFileForNewIatLocation()` and `patchFileForDirectImportJumpTable()`.

Sources: [Scylla/ImportRebuilder.cpp:452-485](), [Scylla/ImportRebuilder.h:32-33]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/DllInjectionPlugin.cpp](Scylla/DllInjectionPlugin.cpp)
- [Scylla/PluginLoader.cpp](Scylla/PluginLoader.cpp)

</details>



The Plugin System provides extensibility to Scylla by allowing external DLLs to assist with import resolution. This system enables third-party developers to create specialized plugins that can resolve imports which Scylla's built-in analysis cannot handle automatically. The plugin system supports both native Scylla plugins and legacy ImpRec plugins through a wrapper mechanism.

For information about the core import resolution system that plugins extend, see [Import Address Table Management](#6).

## Plugin Architecture Overview

The plugin system consists of two main components: plugin discovery and loading (`PluginLoader`), and plugin execution through DLL injection (`DllInjectionPlugin`). Plugins operate by receiving unresolved import data from Scylla, processing it within the target process context, and returning resolved import information.

**Plugin Discovery and Loading Flow**
```mermaid
flowchart TD
    A["PluginLoader::findAllPlugins()"] --> B["buildSearchString()"]
    B --> C["searchForPlugin() Scylla Plugins"]
    C --> D["isValidDllFile()"]
    D --> E["getScyllaPluginName()"]
    E --> F["ScyllaPluginNameW/A Export"]
    
    A --> G["buildSearchStringImprecPlugins()"]
    G --> H["searchForPlugin() ImpRec Plugins"]  
    H --> I["isValidImprecPlugin()"]
    I --> J["Trace Export"]
    
    F --> K["scyllaPluginList"]
    J --> L["imprecPluginList"]
```

Sources: [Scylla/PluginLoader.cpp:27-63](), [Scylla/PluginLoader.cpp:152-207](), [Scylla/PluginLoader.cpp:247-276]()

## Plugin Discovery and Loading

The `PluginLoader` class handles discovery and validation of plugins from the filesystem. It maintains separate lists for Scylla and ImpRec plugins and performs validation to ensure plugins are compatible.

### Directory Structure

| Plugin Type | Directory | Wrapper Required |
|-------------|-----------|------------------|
| Scylla Plugins | `Plugins\` | No |
| ImpRec Plugins | `ImpRec_Plugins\` | Yes (`Imprec_Wrapper_DLL.dll`) |

The plugin loader searches for DLL files using the pattern `*.dll` in both directories [Scylla/PluginLoader.cpp:10-13](). 

### Plugin Validation

Each discovered DLL undergoes validation:

1. **File Size Check**: Files must be at least 200 bytes but not exceed 4GB [Scylla/PluginLoader.cpp:97-102]()
2. **PE Format Validation**: Uses `PeParser` to verify valid PE format and export directory [Scylla/PluginLoader.cpp:242-244]()
3. **Export Function Check**: Validates required export functions exist

**Plugin Validation Process**
```mermaid
flowchart LR
    A["DLL File"] --> B{"File Size\n200+ bytes?"}
    B -->|Yes| C["isValidDllFile()"]
    B -->|No| D["Reject"]
    
    C --> E{"Valid PE +\nExports?"}
    E -->|No| D
    E -->|Yes| F{"Plugin Type?"}
    
    F -->|Scylla| G["Check ScyllaPluginNameW/A"]
    F -->|ImpRec| H["Check Trace Export"]
    
    G --> I{"Export Found?"}
    H --> J{"Export Found?"}
    
    I -->|Yes| K["Add to scyllaPluginList"]
    I -->|No| D
    J -->|Yes| L["Add to imprecPluginList"]
    J -->|No| D
```

Sources: [Scylla/PluginLoader.cpp:112-137](), [Scylla/PluginLoader.cpp:240-244](), [Scylla/PluginLoader.cpp:247-276]()

## Plugin Types

### Scylla Plugins

Native Scylla plugins must export either `ScyllaPluginNameW` or `ScyllaPluginNameA` function to provide their display name [Scylla/PluginLoader.cpp:163-194](). These functions return wide character or ANSI strings respectively.

```cpp
typedef const WCHAR * (__cdecl * def_ScyllaPluginNameW)();
typedef const char * (__cdecl * def_ScyllaPluginNameA)();
```

### ImpRec Plugins

Legacy ImpRec plugins must export a `Trace` function [Scylla/PluginLoader.cpp:256-260](). These plugins are supported through a wrapper DLL mechanism that translates between ImpRec and Scylla plugin interfaces.

```cpp
typedef bool (__cdecl * def_Imprec_Trace)();
```

The wrapper DLL path is constructed as `ImpRec_Plugins\Imprec_Wrapper_DLL.dll` [Scylla/PluginLoader.cpp:286-288]().

## Plugin Injection and Communication

The `DllInjectionPlugin` class handles plugin execution by injecting the plugin DLL into the target process and establishing communication through shared memory.

### Communication Architecture

**Plugin Injection and Data Exchange**
```mermaid
flowchart TB
    subgraph "Scylla Process"
        A["DllInjectionPlugin::injectPlugin()"] 
        B["FILE_MAPPING_NAME\n'ScyllaPluginExchange'"]
        C["SCYLLA_EXCHANGE Structure"]
        D["UNRESOLVED_IMPORT Array"]
    end
    
    subgraph "Target Process"
        E["Injected Plugin DLL"]
        F["Plugin Logic"]
        G["Import Resolution"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> H["dllInjection()"]
    H --> E
    E --> F
    F --> G
    G --> I["Update Shared Memory"]
    I --> B
    B --> J["handlePluginResults()"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:10-69](), [Scylla/DllInjectionPlugin.cpp:112-139]()

### File Mapping Communication

Communication uses a named file mapping object `ScyllaPluginExchange` [Scylla/DllInjectionPlugin.cpp:4](). The mapping size is calculated as:

```
sizeof(SCYLLA_EXCHANGE) + sizeof(UNRESOLVED_IMPORT) + (numberOfUnresolvedImports * sizeof(UNRESOLVED_IMPORT))
```

## Data Exchange Format

### SCYLLA_EXCHANGE Structure

The main communication structure contains:

| Field | Purpose |
|-------|---------|
| `status` | Plugin execution status (initialized to 0xFF) |
| `imageBase` | Target process image base address |
| `imageSize` | Target process image size |
| `numberOfUnresolvedImports` | Count of unresolved imports |
| `offsetUnresolvedImportsArray` | Offset to import array (always `sizeof(SCYLLA_EXCHANGE)`) |

### UNRESOLVED_IMPORT Structure

Each unresolved import is represented by:

| Field | Purpose |
|-------|---------|
| `InvalidApiAddress` | Virtual address of unresolved API |
| `ImportTableAddressPointer` | Virtual address in import table |

The array is terminated with an entry containing zeros [Scylla/DllInjectionPlugin.cpp:221-222]().

**Data Population Process**
```mermaid
flowchart LR
    A["moduleList"] --> B["getNumberOfUnresolvedImports()"]
    B --> C["createFileMapping()"]
    C --> D["SCYLLA_EXCHANGE Header"]
    D --> E["addUnresolvedImports()"]
    E --> F["UNRESOLVED_IMPORT Array"]
    F --> G["Plugin Injection"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:155-187](), [Scylla/DllInjectionPlugin.cpp:189-223]()

## Plugin Results Processing

After plugin execution, results are processed based on the status code returned in the `SCYLLA_EXCHANGE` structure.

### Status Codes

| Status | Constant | Meaning | Action |
|--------|----------|---------|--------|
| Success | `SCYLLA_STATUS_SUCCESS` | Plugin resolved imports successfully | Update imports |
| Unknown Error | `SCYLLA_STATUS_UNKNOWN_ERROR` | Plugin encountered error | Log error |
| Unsupported Protection | `SCYLLA_STATUS_UNSUPPORTED_PROTECTION` | Unknown protection detected | Update partial results |
| Import Resolving Failed | `SCYLLA_STATUS_IMPORT_RESOLVING_FAILED` | Import resolution failed | Update partial results |
| Mapping Failed | `SCYLLA_STATUS_MAPPING_FAILED` | File mapping failed | Log error |

### Import Update Process

When plugins successfully resolve imports, the `updateImportsWithPluginResult()` function updates the import module list [Scylla/DllInjectionPlugin.cpp:254-303]():

1. Iterates through unresolved imports in the result array
2. Validates resolved API addresses using `apiReader->isApiAddressValid()`
3. Retrieves API information using `apiReader->getApiByVirtualAddress()`
4. Updates `ImportThunk` properties: `valid`, `suspect`, `apiAddressVA`, `hint`, `ordinal`, `name`, `moduleName`
5. Updates module name if previously unknown (marked with `?`)

**Plugin Result Processing Flow**
```mermaid
flowchart TD
    A["Plugin Execution Complete"] --> B["MapViewOfFile()"]
    B --> C["handlePluginResults()"]
    C --> D{"Plugin Status?"}
    
    D -->|SUCCESS| E["updateImportsWithPluginResult()"]
    D -->|UNKNOWN_ERROR| F["Log Error"]
    D -->|UNSUPPORTED_PROTECTION| E
    D -->|IMPORT_RESOLVING_FAILED| E
    D -->|MAPPING_FAILED| F
    
    E --> G["Validate API Addresses"]
    G --> H["Update ImportThunk Data"]
    H --> I["Update Module Names"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:225-252](), [Scylla/DllInjectionPlugin.cpp:254-303]()

---

# Page: Plugin Architecture and Loading

# Plugin Architecture and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/DllInjectionPlugin.cpp](Scylla/DllInjectionPlugin.cpp)
- [Scylla/PluginLoader.cpp](Scylla/PluginLoader.cpp)

</details>



This document covers Scylla's plugin discovery, validation, and loading mechanisms. It explains how plugins are found in the filesystem, validated for compatibility, and prepared for execution. For information about plugin execution and inter-process communication, see [DLL Injection and Communication](#8.2).

## Overview

Scylla's plugin system supports two distinct plugin types: native Scylla plugins and legacy ImpRec plugins. The `PluginLoader` class manages the discovery and validation of both plugin types through filesystem scanning and PE file analysis.

## Plugin Types and Directory Structure

The plugin system organizes plugins in a standardized directory structure relative to the Scylla executable:

| Plugin Type | Directory | Purpose |
|-------------|-----------|---------|
| Scylla Plugins | `Plugins\` | Native plugins implementing Scylla's plugin interface |
| ImpRec Plugins | `ImpRec_Plugins\` | Legacy plugins compatible with ImpRec through a wrapper DLL |

### Plugin Directory Layout

```mermaid
graph TD
    SE["Scylla.exe"] 
    PD["Plugins/"]
    IPD["ImpRec_Plugins/"]
    SP1["ScyllaPlugin1.dll"]
    SP2["ScyllaPlugin2.dll"] 
    IP1["ImpRecPlugin1.dll"]
    IP2["ImpRecPlugin2.dll"]
    WD["Imprec_Wrapper_DLL.dll"]
    
    SE --> PD
    SE --> IPD
    PD --> SP1
    PD --> SP2
    IPD --> IP1
    IPD --> IP2
    IPD --> WD
```

Sources: [Scylla/PluginLoader.cpp:10-13]()

## Plugin Discovery Process

The plugin discovery process is initiated through `PluginLoader::findAllPlugins()` and follows a systematic approach to locate and validate plugins in both directory structures.

### Discovery Workflow

```mermaid
flowchart TD
    Start["findAllPlugins()"] --> Clear["Clear existing plugin lists"]
    Clear --> BuildSearch["buildSearchString()"]
    BuildSearch --> SearchScylla["searchForPlugin(scyllaPluginList, dirSearchString, true)"]
    SearchScylla --> CheckWin64{{"#ifndef _WIN64"}}
    CheckWin64 -->|32-bit| BuildImpRec["buildSearchStringImprecPlugins()"]
    CheckWin64 -->|64-bit| End["Return success"]
    BuildImpRec --> SearchImpRec["searchForPlugin(imprecPluginList, dirSearchString, false)"]
    SearchImpRec --> End
    
    BuildSearch --> GetModule["GetModuleFileName()"]
    GetModule --> RemoveFile["PathRemoveFileSpec()"]
    RemoveFile --> AppendDir["PathAppend(PLUGIN_DIR)"]
    AppendDir --> AddWildcard["Add PLUGIN_SEARCH_STRING"]
```

Sources: [Scylla/PluginLoader.cpp:27-63](), [Scylla/PluginLoader.cpp:209-238]()

## Plugin Validation System

### Scylla Plugin Validation

Scylla plugins must meet specific requirements to be considered valid:

1. **PE File Validation**: Must be a valid PE file with export directory
2. **Export Function Presence**: Must export either `ScyllaPluginNameW` or `ScyllaPluginNameA`
3. **Name Retrieval**: Plugin name must be successfully extracted

```mermaid
graph TD
    PluginDLL["Plugin DLL File"] --> ValidDLL{"isValidDllFile()"}
    ValidDLL -->|Valid| LoadLib["LoadLibraryEx(DONT_RESOLVE_DLL_REFERENCES)"]
    ValidDLL -->|Invalid| Reject["Reject Plugin"]
    LoadLib --> CheckNameW["GetProcAddress('ScyllaPluginNameW')"]
    CheckNameW -->|Found| GetNameW["Call ScyllaPluginNameW()"]
    CheckNameW -->|Not Found| CheckNameA["GetProcAddress('ScyllaPluginNameA')"]
    CheckNameA -->|Found| GetNameA["Call ScyllaPluginNameA()"]
    CheckNameA -->|Not Found| Reject
    GetNameW --> Accept["Accept Plugin"]
    GetNameA --> Convert["StringConversion::ToUTF16()"]
    Convert --> Accept
```

Sources: [Scylla/PluginLoader.cpp:152-207](), [Scylla/PluginLoader.cpp:240-245]()

### ImpRec Plugin Validation

ImpRec plugins require different validation criteria:

1. **PE File Validation**: Standard PE file checks
2. **Trace Export**: Must export a `Trace` function
3. **Wrapper DLL Presence**: `Imprec_Wrapper_DLL.dll` must exist

```mermaid
graph TD
    ImpRecDLL["ImpRec Plugin DLL"] --> ValidDLL{"isValidDllFile()"}
    ValidDLL -->|Valid| LoadLib["LoadLibraryEx(DONT_RESOLVE_DLL_REFERENCES)"]
    ValidDLL -->|Invalid| Reject["Reject Plugin"]
    LoadLib --> CheckTrace["GetProcAddress('Trace')"]
    CheckTrace -->|Found| CheckWrapper{"Wrapper DLL exists?"}
    CheckTrace -->|Not Found| Reject
    CheckWrapper -->|Yes| Accept["Accept Plugin"]
    CheckWrapper -->|No| Reject
```

Sources: [Scylla/PluginLoader.cpp:247-276](), [Scylla/PluginLoader.cpp:278-298]()

## Plugin Data Structures

### Plugin Information Storage

The `Plugin` structure stores essential information for each discovered plugin:

| Field | Purpose |
|-------|---------|
| `pluginName` | Display name extracted from plugin exports |
| `fullpath` | Complete filesystem path to plugin DLL |
| `fileSize` | Size of plugin file for validation |

### Plugin List Management

The `PluginLoader` maintains separate collections for each plugin type:

```mermaid
classDiagram
    class PluginLoader {
        -std::vector~Plugin~ scyllaPluginList
        -std::vector~Plugin~ imprecPluginList
        -WCHAR dirSearchString[]
        -WCHAR baseDirPath[]
        -WCHAR imprecWrapperDllPath[]
        +getScyllaPluginList() std::vector~Plugin~&
        +getImprecPluginList() std::vector~Plugin~&
        +findAllPlugins() bool
        +searchForPlugin() bool
        +isValidDllFile() bool
        +isValidImprecPlugin() bool
    }
    
    class Plugin {
        +WCHAR pluginName[]
        +WCHAR fullpath[]
        +DWORD fileSize
    }
    
    PluginLoader --> Plugin : manages
```

Sources: [Scylla/PluginLoader.cpp:17-25]()

## File System Operations

### Search Path Construction

The plugin loader constructs search paths dynamically based on the executable location:

1. **Base Path Determination**: Uses `GetModuleFileName()` to locate Scylla executable
2. **Directory Navigation**: Removes filename and appends plugin directory
3. **Search Pattern Application**: Adds wildcard pattern for DLL discovery

### File Validation

Each discovered file undergoes validation:

- **Size Check**: Files must be larger than 200 bytes but smaller than 4GB
- **PE Analysis**: Uses `PeParser` to verify PE format and export directory
- **Architecture Compatibility**: Ensures plugin matches host process architecture

Sources: [Scylla/PluginLoader.cpp:65-150](), [Scylla/PluginLoader.cpp:240-245]()

## Integration with Main System

The plugin architecture integrates with Scylla's main components through the global `Scylla::plugins` instance, providing access to discovered plugins for the execution system documented in [DLL Injection and Communication](#8.2).

Sources: [Scylla/PluginLoader.cpp:1-304](), [Scylla/DllInjectionPlugin.cpp:103]()

---

# Page: DLL Injection and Communication

# DLL Injection and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/DllInjectionPlugin.cpp](Scylla/DllInjectionPlugin.cpp)
- [Scylla/PluginLoader.cpp](Scylla/PluginLoader.cpp)

</details>



This document covers the DLL injection mechanism and inter-process communication system used by Scylla to execute plugins within target processes. This system enables plugins to directly access and analyze the target process memory space while communicating results back to the main Scylla application.

For information about plugin discovery and loading, see [Plugin Architecture and Loading](#8.1). For details about Scylla's DLL export interface, see [DLL Export Interface](#9).

## DLL Injection Process

The `DllInjectionPlugin` class orchestrates the injection of plugin DLLs into target processes. The injection process involves creating shared memory for communication, injecting the plugin DLL, and processing the results.

### Injection Flow

```mermaid
flowchart TD
    A["injectPlugin()"] --> B["getNumberOfUnresolvedImports()"]
    B --> C["createFileMapping()"]
    C --> D["Setup SCYLLA_EXCHANGE structure"]
    D --> E["addUnresolvedImports()"]
    E --> F["UnmapViewOfFile()"]
    F --> G["dllInjection()"]
    G --> H["Plugin execution in target process"]
    H --> I["unloadDllInProcess()"]
    I --> J["MapViewOfFile()"]
    J --> K["handlePluginResults()"]
    K --> L["closeAllHandles()"]
```

**DLL Injection Sequence**

```mermaid
sequenceDiagram
    participant S as "Scylla Main Process"
    participant FM as "File Mapping (ScyllaPluginExchange)"
    participant TP as "Target Process"
    participant P as "Injected Plugin"
    
    S->>FM: CreateFileMapping()
    S->>FM: Setup SCYLLA_EXCHANGE data
    S->>FM: Add UNRESOLVED_IMPORT array
    S->>FM: UnmapViewOfFile()
    S->>TP: dllInjection(plugin.fullpath)
    TP->>P: LoadLibrary() & DllMain()
    P->>FM: MapViewOfFile()
    P->>P: Process unresolved imports
    P->>FM: Update results in shared memory
    P-->>TP: Plugin unloaded
    S->>FM: MapViewOfFile()
    S->>S: handlePluginResults()
    S->>FM: CloseHandle()
```

Sources: [Scylla/DllInjectionPlugin.cpp:10-69]()

## Inter-Process Communication Architecture

Communication between Scylla and injected plugins uses Windows file mapping to create shared memory regions. The primary communication mechanism uses a named file mapping called `"ScyllaPluginExchange"`.

### File Mapping Structure

```mermaid
graph TD
    subgraph "Shared Memory Layout"
        SE["SCYLLA_EXCHANGE<br/>Header Structure"]
        UA["UNRESOLVED_IMPORT<br/>Array"]
        SE --> UA
    end
    
    subgraph "SCYLLA_EXCHANGE Fields"
        ST["status: Plugin execution status"]
        IB["imageBase: Target image base address"]
        IS["imageSize: Target image size"]
        NU["numberOfUnresolvedImports: Count"]
        OF["offsetUnresolvedImportsArray: Offset to data"]
    end
    
    subgraph "UNRESOLVED_IMPORT Fields"
        IA["InvalidApiAddress: Current invalid address"]
        IT["ImportTableAddressPointer: IAT entry address"]
    end
    
    SE --> ST
    SE --> IB
    SE --> IS
    SE --> NU
    SE --> OF
    
    UA --> IA
    UA --> IT
```

The file mapping is created with a calculated size based on the data structures:

| Component | Size Calculation |
|-----------|------------------|
| Header | `sizeof(SCYLLA_EXCHANGE)` |
| Array Header | `sizeof(UNRESOLVED_IMPORT)` |
| Import Entries | `sizeof(UNRESOLVED_IMPORT) * numberOfUnresolvedImports` |

Sources: [Scylla/DllInjectionPlugin.cpp:4](), [Scylla/DllInjectionPlugin.cpp:24](), [Scylla/DllInjectionPlugin.cpp:32-41]()

## Data Exchange Structures

### SCYLLA_EXCHANGE Structure Setup

The `SCYLLA_EXCHANGE` structure serves as the header for all communication between Scylla and plugins:

```mermaid
graph LR
    subgraph "Data Population Process"
        A["scyllaExchange->status = 0xFF"] --> B["scyllaExchange->imageBase = imageBase"]
        B --> C["scyllaExchange->imageSize = imageSize"]
        C --> D["scyllaExchange->numberOfUnresolvedImports = count"]
        D --> E["scyllaExchange->offsetUnresolvedImportsArray = sizeof(SCYLLA_EXCHANGE)"]
    end
```

### Unresolved Imports Processing

The `addUnresolvedImports()` method iterates through the module list to populate the shared memory with unresolved import information:

```mermaid
flowchart TD
    A["addUnresolvedImports()"] --> B["Iterate moduleList"]
    B --> C["For each ImportModuleThunk"]
    C --> D["Iterate thunkList"]
    D --> E["For each ImportThunk"]
    E --> F{"importThunk->valid == false?"}
    F -->|Yes| G["Set InvalidApiAddress = importThunk->apiAddressVA"]
    G --> H["Set ImportTableAddressPointer = importThunk->va"]
    H --> I["Increment to next UNRESOLVED_IMPORT"]
    F -->|No| J["Continue to next thunk"]
    I --> J
    J --> K{"More thunks?"}
    K -->|Yes| E
    K -->|No| L{"More modules?"}
    L -->|Yes| C
    L -->|No| M["Terminate array with null entry"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:189-223]()

## Plugin Result Processing

### Status Code Handling

The `handlePluginResults()` method processes different plugin execution outcomes based on status codes:

| Status Code | Description | Action |
|-------------|-------------|---------|
| `SCYLLA_STATUS_SUCCESS` | Plugin completed successfully | Update imports with results |
| `SCYLLA_STATUS_UNKNOWN_ERROR` | Generic plugin error | Log error only |
| `SCYLLA_STATUS_UNSUPPORTED_PROTECTION` | Unknown protection detected | Update imports with partial results |
| `SCYLLA_STATUS_IMPORT_RESOLVING_FAILED` | Import resolution failed | Update imports with partial results |
| `SCYLLA_STATUS_MAPPING_FAILED` | File mapping failed | No import updates |

### Import Update Process

```mermaid
flowchart TD
    A["updateImportsWithPluginResult()"] --> B["Iterate moduleList again"]
    B --> C["For each invalid ImportThunk"]
    C --> D["apiReader->isApiAddressValid(address)"]
    D -->|Valid| E["apiReader->getApiByVirtualAddress()"]
    E --> F["Update importThunk fields:<br/>- suspect<br/>- valid<br/>- apiAddressVA<br/>- hint<br/>- ordinal<br/>- name<br/>- moduleName"]
    F --> G["Update moduleThunk->moduleName if needed"]
    G --> H["Increment to next UNRESOLVED_IMPORT"]
    D -->|Invalid| H
    H --> I{"More invalid imports?"}
    I -->|Yes| C
    I -->|No| J["Complete"]
```

Sources: [Scylla/DllInjectionPlugin.cpp:225-252](), [Scylla/DllInjectionPlugin.cpp:254-303]()

## ImpRec Plugin Support

Scylla provides backward compatibility with ImpRec plugins through a wrapper mechanism. The `injectImprecPlugin()` method creates an additional file mapping to pass the original plugin path to the wrapper DLL.

### ImpRec Plugin Injection Flow

```mermaid
flowchart TD
    A["injectImprecPlugin()"] --> B["CreateFileMappingW(PLUGIN_IMPREC_EXCHANGE_DLL_PATH)"]
    B --> C["MapViewOfFile()"]
    C --> D["CopyMemory(plugin.fullpath)"]
    D --> E["UnmapViewOfFile()"]
    E --> F["Setup newPlugin with wrapper DLL path"]
    F --> G["injectPlugin(newPlugin)"]
    G --> H["CloseHandle(hImprecMap)"]
    
    subgraph "Wrapper DLL Process"
        W1["Wrapper DLL loads in target process"]
        W2["Reads original plugin path from file mapping"]
        W3["Loads and executes original ImpRec plugin"]
        W4["Translates results to Scylla format"]
    end
    
    G --> W1
    W1 --> W2
    W2 --> W3
    W3 --> W4
```

The wrapper DLL path is constructed from the ImpRec plugins directory:

- Base path: `ImpRec_Plugins\`
- Wrapper DLL: `Imprec_Wrapper_DLL.dll`

Sources: [Scylla/DllInjectionPlugin.cpp:71-108](), [Scylla/PluginLoader.cpp:12-13]()

---

# Page: DLL Export Interface

# DLL Export Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/FunctionExport.cpp](Scylla/FunctionExport.cpp)
- [Scylla/FunctionExport.h](Scylla/FunctionExport.h)
- [Scylla/scylla_export_functions.def](Scylla/scylla_export_functions.def)
- [Scylla_Exports.txt](Scylla_Exports.txt)

</details>



This document covers Scylla's functionality when used as a Dynamic Link Library (DLL), including the exported functions and their usage patterns. When built as a DLL, Scylla exposes a programmatic interface that allows other applications to leverage its import reconstruction capabilities without requiring the graphical user interface.

For information about Scylla's standalone GUI application mode, see [Main GUI System](#3.2). For details about the core analysis engines used by these exports, see [Process Analysis](#5) and [Import Address Table Management](#6).

## Export Function Categories

Scylla exports functions in several distinct categories, each serving specific aspects of import reconstruction and PE file manipulation.

```mermaid
graph TD
    subgraph "DLL Export Interface"
        VI["Version Information<br/>ScyllaVersionInformation*"]
        PD["Process Dumping<br/>ScyllaDumpProcess*<br/>ScyllaDumpCurrentProcess*"]
        FR["File Rebuilding<br/>ScyllaRebuildFile*"]
        IS["IAT Search<br/>ScyllaIatSearch"]
        AF["Automatic Fixing<br/>ScyllaIatFixAutoW"]
        GUI["GUI Integration<br/>ScyllaStartGui"]
    end
    
    subgraph "Internal Systems"
        PP["PeParser"]
        PAH["ProcessAccessHelp"]
        AR["ApiReader"]
        IATS["IATSearch"]
        IR["ImportRebuilder"]
        MG["MainGui"]
    end
    
    VI --> PP
    PD --> PP
    PD --> PAH
    FR --> PP
    IS --> IATS
    IS --> AR
    IS --> PAH
    AF --> AR
    AF --> IR
    AF --> PAH
    GUI --> MG
    
    style VI fill:#e1f5fe
    style PD fill:#f3e5f5
    style FR fill:#e8f5e8
    style IS fill:#fff3e0
    style AF fill:#fce4ec
    style GUI fill:#f1f8e9
```

Sources: [Scylla/FunctionExport.h:22-43](), [Scylla/scylla_export_functions.def:1-14]()

## Version Information Functions

The version information exports provide programmatic access to Scylla's build information and version details.

| Function | Return Type | Description |
|----------|-------------|-------------|
| `ScyllaVersionInformationW` | `const WCHAR*` | Returns wide-character version string |
| `ScyllaVersionInformationA` | `const char*` | Returns ANSI version string |
| `ScyllaVersionInformationDword` | `DWORD` | Returns version as packed DWORD |

The version string format combines application name, architecture, and version number from build-time constants defined in the `Architecture.h` file. The DWORD version uses a packed format where the high word contains the major version and the low word contains the minor version.

Sources: [Scylla/FunctionExport.cpp:15-28](), [Scylla/FunctionExport.h:35-37]()

## Process Dumping Interface

The process dumping functions provide the core functionality for extracting process memory to PE files on disk.

```mermaid
flowchart TD
    A["Client Application"] --> B{{"Process Target?"}}
    B -->|"Current Process"| C["ScyllaDumpCurrentProcess*"]
    B -->|"External Process"| D["ScyllaDumpProcess*"]
    
    C --> E["ProcessAccessHelp::setCurrentProcessAsTarget"]
    D --> F["ProcessAccessHelp::openProcessHandle"]
    
    E --> G["DumpProcessW"]
    F --> G
    
    G --> H{{"File Source?"}}
    H -->|"From File"| I["PeParser(fileToDump)"]
    H -->|"From Memory"| J["PeParser(imagebase)"]
    
    I --> K["peFile->dumpProcess"]
    J --> K
    
    K --> L["Output PE File"]
```

Sources: [Scylla/FunctionExport.cpp:30-171]()

### Current Process Dumping

- `ScyllaDumpCurrentProcessW` / `ScyllaDumpCurrentProcessA`: Dumps the current process by setting it as the target via `ProcessAccessHelp::setCurrentProcessAsTarget()`
- Parameters include optional source file path, image base, entry point, and output file path
- Handles both memory-based dumps (when `fileToDump` is NULL) and file-based reconstruction

### External Process Dumping  

- `ScyllaDumpProcessW` / `ScyllaDumpProcessA`: Dumps an external process by PID
- Opens target process handle using `ProcessAccessHelp::openProcessHandle()`
- Same reconstruction capabilities as current process dumping
- Returns `FALSE` if process handle acquisition fails

Sources: [Scylla/FunctionExport.cpp:94-171]()

## File Rebuilding Functions

The rebuilding interface allows reconstruction of PE files without requiring process attachment.

### ScyllaRebuildFileW/A Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `fileToRebuild` | String | Path to target PE file |
| `removeDosStub` | BOOL | Remove DOS stub from PE header |
| `updatePeHeaderChecksum` | BOOL | Recalculate PE header checksum |
| `createBackup` | BOOL | Create backup before modification |

The rebuilding process follows this sequence:
1. Optional backup creation via `ProcessAccessHelp::createBackupFile()`
2. PE section reading with `PeParser::readPeSectionsFromFile()`
3. File alignment adjustment via `setDefaultFileAlignment()`
4. Optional DOS stub removal
5. Section header alignment and PE header fixing
6. File output and optional checksum update

Sources: [Scylla/FunctionExport.cpp:49-92](), [Scylla/FunctionExport.h:32-33]()

## IAT Search and Analysis

The `ScyllaIatSearch` function provides programmatic IAT discovery capabilities without requiring GUI interaction.

```mermaid
sequenceDiagram
    participant Client
    participant ScyllaIatSearch
    participant ProcessLister
    participant ProcessAccessHelp
    participant ApiReader
    participant IATSearch
    
    Client->>ScyllaIatSearch: dwProcessId, searchStart, advancedSearch
    ScyllaIatSearch->>ProcessLister: getProcessListSnapshotNative()
    ProcessLister-->>ScyllaIatSearch: Process list
    ScyllaIatSearch->>ProcessAccessHelp: openProcessHandle(PID)
    ScyllaIatSearch->>ProcessAccessHelp: getProcessModules()
    ScyllaIatSearch->>ApiReader: readApisFromModuleList()
    ScyllaIatSearch->>IATSearch: searchImportAddressTableInProcess()
    IATSearch-->>ScyllaIatSearch: iatStart, iatSize
    ScyllaIatSearch-->>Client: Return code + IAT location
```

### Return Codes

| Code | Constant | Description |
|------|----------|-------------|
| 0 | `SCY_ERROR_SUCCESS` | IAT successfully located |
| -1 | `SCY_ERROR_PROCOPEN` | Failed to open process |
| -4 | `SCY_ERROR_IATNOTFOUND` | IAT not found in process |
| -5 | `SCY_ERROR_PIDNOTFOUND` | Process ID not found |

Sources: [Scylla/FunctionExport.cpp:183-240](), [Scylla/FunctionExport.h:5-10]()

## Automatic IAT Reconstruction

The `ScyllaIatFixAutoW` function provides a complete automated workflow for IAT reconstruction, combining search, analysis, and rebuilding operations.

### Workflow Steps

1. **Process Attachment**: Same process enumeration and attachment as IAT search
2. **API Resolution**: Full API reading via `ApiReader::readApisFromModuleList()`
3. **IAT Parsing**: Direct IAT analysis using `ApiReader::readAndParseIAT()`
4. **Import Rebuilding**: Automated reconstruction via `ImportRebuilder` with OFT support enabled

The function operates on pre-located IAT addresses and produces a rebuilt PE file with reconstructed import tables.

Sources: [Scylla/FunctionExport.cpp:243-298]()

## GUI Integration Function

The `ScyllaStartGui` function allows external applications to launch Scylla's GUI with specific process context.

### GUI_DLL_PARAMETER Structure

```cpp
typedef struct _GUI_DLL_PARAMETER {
    DWORD dwProcessId;
    HINSTANCE mod;
    DWORD_PTR entrypoint;
} GUI_DLL_PARAMETER;
```

This function bridges DLL usage with the full GUI application by:
- Packaging process parameters into `GUI_DLL_PARAMETER` structure
- Calling `InitializeGui()` with the DLL module handle
- Enabling GUI operation with pre-selected process context

Sources: [Scylla/FunctionExport.cpp:173-181](), [Scylla/FunctionExport.h:13-17](), [Scylla/FunctionExport.h:39]()

## Error Handling and Integration

### Consistent Error Patterns

All major functions follow consistent error handling:
- **Boolean Returns**: Process dumping and file rebuilding return `TRUE`/`FALSE`
- **Integer Returns**: Search and analysis functions use defined error constants
- **Resource Cleanup**: Functions properly close handles and clear data structures
- **String Conversion**: ANSI variants handle UTF-8 to UTF-16 conversion with proper error checking

### Memory Management

The DLL exports manage memory carefully:
- Temporary `PeParser` objects are allocated and deleted within function scope
- Process lists and module lists are cleared after use
- `ProcessAccessHelp` handles are closed even on error paths
- `ApiReader` instances are cleared to prevent memory leaks

Sources: [Scylla/FunctionExport.cpp:30-298](), [Scylla/FunctionExport.h:5-43]()

---

# Page: Configuration and Persistence

# Configuration and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ConfigurationHolder.cpp](Scylla/ConfigurationHolder.cpp)
- [Scylla/TreeImportExport.cpp](Scylla/TreeImportExport.cpp)
- [Scylla/TreeImportExport.h](Scylla/TreeImportExport.h)

</details>



This document covers Scylla's configuration management and data persistence capabilities. The configuration system manages application settings and user preferences, while the persistence system handles saving and loading import tree data for analysis sessions.

For information about specific configuration options available in the user interface, see [Configuration and Options](#4.3). For details about the import tree data structures that are persisted, see [Import Handling and Tree Management](#6.2).

## Overview

Scylla implements two primary persistence mechanisms:

1. **Configuration Management** - Application settings stored in INI format
2. **XML Serialization** - Import tree data export/import functionality

The configuration system uses Windows INI files to store user preferences and analysis settings, while the XML serialization system allows users to save and restore complete import analysis sessions including module information, import addresses, and validation states.

## Configuration System Architecture

The configuration system is built around the `ConfigurationHolder` class, which manages application settings using Windows INI file APIs.

```mermaid
graph TB
    subgraph "Configuration Management"
        CH["ConfigurationHolder"]
        CF["Configuration Objects"]
        INI["INI File Storage"]
    end
    
    subgraph "Configuration Types"
        BOOL["Boolean Settings"]
        STR["String Settings"] 
        DEC["Decimal Settings"]
        HEX["Hexadecimal Settings"]
    end
    
    subgraph "Storage Operations"
        LOAD["loadConfiguration()"]
        SAVE["saveConfiguration()"]
        READ["readXxxFromConfigFile()"]
        WRITE["saveXxxToConfigFile()"]
    end
    
    CH --> CF
    CF --> BOOL
    CF --> STR
    CF --> DEC
    CF --> HEX
    
    CH --> LOAD
    CH --> SAVE
    LOAD --> READ
    SAVE --> WRITE
    
    READ --> INI
    WRITE --> INI
    
    INI --> DISK["config.ini"]
```

Sources: [Scylla/ConfigurationHolder.cpp:10-30](), [Scylla/ConfigurationHolder.cpp:32-48](), [Scylla/ConfigurationHolder.cpp:50-69]()

### Configuration Data Types

The `Configuration` class supports four data types with specialized serialization methods:

| Type | Description | Storage Method |
|------|-------------|----------------|
| `Boolean` | True/false flags | INI integer values (0/1) |
| `String` | Text configuration | INI string values |
| `Decimal` | Numeric base-10 | INI string representation |
| `Hexadecimal` | Numeric base-16 | INI string with hex formatting |

Sources: [Scylla/ConfigurationHolder.cpp:159-174](), [Scylla/ConfigurationHolder.cpp:176-191]()

### Configuration Options

The system manages various application settings through enumerated configuration options:

```mermaid
graph LR
    subgraph "Core Settings"
        USE_PE["USE_PE_HEADER_FROM_DISK"]
        DEBUG["DEBUG_PRIVILEGE"]
        BACKUP["CREATE_BACKUP"]
        CHECKSUM["UPDATE_HEADER_CHECKSUM"]
    end
    
    subgraph "IAT Processing"
        IAT_NAME["IAT_SECTION_NAME"]
        IAT_FIX["IAT_FIX_AND_OEP_FIX"]
        ADVANCED["USE_ADVANCED_IAT_SEARCH"]
        NEW_IAT["CREATE_NEW_IAT_IN_SECTION"]
    end
    
    subgraph "Import Handling"
        SCAN_DIRECT["SCAN_DIRECT_IMPORTS"]
        FIX_NORMAL["FIX_DIRECT_IMPORTS_NORMAL"]
        FIX_UNIVERSAL["FIX_DIRECT_IMPORTS_UNIVERSAL"]
        APIS_DISK["APIS_ALWAYS_FROM_DISK"]
    end
    
    subgraph "Process Operations"
        SUSPEND["SUSPEND_PROCESS_FOR_DUMPING"]
        AUTO_UNLOAD["DLL_INJECTION_AUTO_UNLOAD"]
        ORIGINAL_THUNK["OriginalFirstThunk_SUPPORT"]
    end
```

Sources: [Scylla/ConfigurationHolder.cpp:12-28]()

## XML Serialization System

The `TreeImportExport` class provides XML-based persistence for import tree data, allowing users to save and restore analysis sessions.

```mermaid
graph TB
    subgraph "XML Export Process"
        EXP_START["exportTreeList()"]
        XML_DOC["TiXmlDocument Creation"]
        TARGET_INFO["setTargetInformation()"]
        MODULE_LIST["addModuleListToRootElement()"]
        SAVE_XML["saveXmlToFile()"]
    end
    
    subgraph "XML Import Process"
        IMP_START["importTreeList()"]
        READ_XML["readXmlFile()"]
        PARSE_TARGET["Parse Target Element"]
        PARSE_MODULES["parseAllElementModules()"]
        PARSE_IMPORTS["parseAllElementImports()"]
    end
    
    subgraph "Data Structures"
        MODULE_MAP["std::map<DWORD_PTR, ImportModuleThunk>"]
        IMPORT_THUNK["ImportThunk"]
        PROCESS_INFO["Process Information"]
    end
    
    EXP_START --> XML_DOC
    XML_DOC --> TARGET_INFO
    TARGET_INFO --> MODULE_LIST
    MODULE_LIST --> SAVE_XML
    
    IMP_START --> READ_XML
    READ_XML --> PARSE_TARGET
    PARSE_TARGET --> PARSE_MODULES
    PARSE_MODULES --> PARSE_IMPORTS
    
    MODULE_LIST --> MODULE_MAP
    PARSE_MODULES --> MODULE_MAP
    PARSE_IMPORTS --> IMPORT_THUNK
    TARGET_INFO --> PROCESS_INFO
```

Sources: [Scylla/TreeImportExport.cpp:11-27](), [Scylla/TreeImportExport.cpp:29-56]()

### XML Schema Structure

The XML format follows a hierarchical structure representing the complete import analysis state:

```mermaid
graph TB
    subgraph "XML Document Structure"
        ROOT["<target>"]
        MODULE["<module>"]
        IMPORT_VALID["<import_valid>"]
        IMPORT_INVALID["<import_invalid>"]
    end
    
    subgraph "Target Attributes"
        FILENAME["filename"]
        OEP_VA["oep_va"]
        IAT_VA["iat_va"] 
        IAT_SIZE["iat_size"]
    end
    
    subgraph "Module Attributes"
        MOD_NAME["filename"]
        FIRST_THUNK["first_thunk_rva"]
    end
    
    subgraph "Import Attributes"
        API_NAME["name"]
        ORDINAL["ordinal"]
        HINT["hint"]
        SUSPECT["suspect"]
        IAT_RVA["iat_rva"]
        ADDR_VA["address_va"]
    end
    
    ROOT --> FILENAME
    ROOT --> OEP_VA
    ROOT --> IAT_VA
    ROOT --> IAT_SIZE
    ROOT --> MODULE
    
    MODULE --> MOD_NAME
    MODULE --> FIRST_THUNK
    MODULE --> IMPORT_VALID
    MODULE --> IMPORT_INVALID
    
    IMPORT_VALID --> API_NAME
    IMPORT_VALID --> ORDINAL
    IMPORT_VALID --> HINT
    IMPORT_VALID --> SUSPECT
    IMPORT_VALID --> IAT_RVA
    IMPORT_VALID --> ADDR_VA
    
    IMPORT_INVALID --> IAT_RVA
    IMPORT_INVALID --> ADDR_VA
```

Sources: [Scylla/TreeImportExport.cpp:58-71](), [Scylla/TreeImportExport.cpp:125-136](), [Scylla/TreeImportExport.cpp:138-172]()

### Data Type Conversion

The XML serialization system includes specialized conversion functions for different data types:

| Function | Purpose | Format |
|----------|---------|--------|
| `ConvertDwordPtrToString()` | Address serialization | Hexadecimal with full precision |
| `ConvertWordToString()` | Ordinal/hint values | 4-digit hex format |
| `ConvertBoolToString()` | Boolean flags | "1" or "0" |
| `ConvertStringToDwordPtr()` | Address deserialization | Platform-specific parsing |
| `ConvertStringToWord()` | Word value parsing | Hex string to WORD |
| `ConvertStringToBool()` | Boolean parsing | String "1" to boolean true |

Sources: [Scylla/TreeImportExport.cpp:174-235]()

## File Storage Locations

Both persistence systems store data relative to the Scylla executable location:

```mermaid
graph LR
    subgraph "File System Layout"
        EXE_DIR["Scylla.exe Directory"]
        CONFIG_FILE["config.ini"]
        XML_FILES["*.xml files"]
    end
    
    subgraph "Path Resolution"
        GET_MODULE["GetModuleFileName()"]
        PATH_REMOVE["PathRemoveFileSpec()"]
        PATH_APPEND["PathAppend()"]
    end
    
    GET_MODULE --> PATH_REMOVE
    PATH_REMOVE --> PATH_APPEND
    PATH_APPEND --> EXE_DIR
    
    EXE_DIR --> CONFIG_FILE
    EXE_DIR --> XML_FILES
```

Sources: [Scylla/ConfigurationHolder.cpp:193-209](), [Scylla/TreeImportExport.cpp:6-9]()

The configuration file uses the section name `SCYLLA_CONFIG` for organizing settings within the INI file structure, while XML files are user-specified and can be saved to any accessible location.

Sources: [Scylla/ConfigurationHolder.cpp:6](), [Scylla/TreeImportExport.cpp:87-100]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/ConfigurationHolder.cpp](Scylla/ConfigurationHolder.cpp)

</details>



This document covers Scylla's configuration management system, which handles persistent storage and retrieval of application settings and user preferences. The system provides a centralized mechanism for managing configuration options that control various aspects of PE analysis, import reconstruction, and file operations.

For information about the user interface for modifying these settings, see [Configuration and Options](#4.3). For details about data serialization and XML operations, see [XML Import and Export](#10.2).

## Purpose and Architecture

The configuration management system is built around the `ConfigurationHolder` class, which serves as a centralized registry for all configurable options in Scylla. The system uses Windows INI file format for persistence, storing configuration data in a file located alongside the main executable.

### Configuration System Overview

```mermaid
flowchart TD
    subgraph "Configuration Management"
        CH["ConfigurationHolder"]
        CO["Configuration Objects"]
        CF["Config File (.ini)"]
    end
    
    subgraph "Application Components"
        MG["MainGui"]
        OG["OptionsGui"] 
        PE["PeParser"]
        IR["ImportRebuilder"]
        PS["ProcessAccessHelp"]
    end
    
    subgraph "Windows APIs"
        GPS["GetPrivateProfileString"]
        WPS["WritePrivateProfileString"]
        GPI["GetPrivateProfileInt"]
    end
    
    CH --> CO
    CH --> CF
    CF --> GPS
    CF --> WPS
    CF --> GPI
    
    MG --> CH
    OG --> CH
    PE --> CH
    IR --> CH
    PS --> CH
    
    CO --> CH
```

Sources: [Scylla/ConfigurationHolder.cpp:1-210]()

## Configuration Options and Types

The system manages a comprehensive set of configuration options that control different aspects of Scylla's operation. Each option is defined with a specific data type and stored with a descriptive name.

### Core Configuration Options

| Option Name | Type | Purpose |
|-------------|------|---------|
| `USE_PE_HEADER_FROM_DISK` | Boolean | Controls whether to read PE headers from disk vs memory |
| `DEBUG_PRIVILEGE` | Boolean | Enables debug privilege for process access |
| `CREATE_BACKUP` | Boolean | Creates backup files before modification |
| `DLL_INJECTION_AUTO_UNLOAD` | Boolean | Automatically unloads injected DLLs |
| `UPDATE_HEADER_CHECKSUM` | Boolean | Updates PE header checksum after reconstruction |
| `IAT_SECTION_NAME` | String | Custom name for IAT sections |
| `REMOVE_DOS_HEADER_STUB` | Boolean | Removes DOS stub from reconstructed files |
| `IAT_FIX_AND_OEP_FIX` | Boolean | Performs both IAT and OEP fixing |
| `SUSPEND_PROCESS_FOR_DUMPING` | Boolean | Suspends target process during memory dumping |

### Advanced Analysis Options

| Option Name | Type | Purpose |
|-------------|------|---------|
| `OriginalFirstThunk_SUPPORT` | Boolean | Enables OriginalFirstThunk handling |
| `USE_ADVANCED_IAT_SEARCH` | Boolean | Uses advanced IAT discovery algorithms |
| `SCAN_DIRECT_IMPORTS` | Boolean | Scans for direct import references |
| `FIX_DIRECT_IMPORTS_NORMAL` | Boolean | Applies normal direct import fixing |
| `FIX_DIRECT_IMPORTS_UNIVERSAL` | Boolean | Applies universal direct import fixing |
| `CREATE_NEW_IAT_IN_SECTION` | Boolean | Creates new IAT in separate section |
| `DONT_CREATE_NEW_SECTION` | Boolean | Prevents creation of new sections |
| `APIS_ALWAYS_FROM_DISK` | Boolean | Always reads API information from disk |

Sources: [Scylla/ConfigurationHolder.cpp:12-28]()

## Configuration Data Flow

The configuration system implements a straightforward data flow for loading and saving settings, with type-specific serialization methods.

### Configuration Loading and Saving Process

```mermaid
flowchart LR
    subgraph "Initialization"
        CTOR["ConfigurationHolder Constructor"]
        INIT["Initialize Config Map"]
        PATH["Build Config File Path"]
    end
    
    subgraph "Loading Process"
        LOAD["loadConfiguration()"]
        ITER["Iterate Config Objects"]
        TYPE["Check Configuration Type"]
        READ["Type-Specific Read Methods"]
    end
    
    subgraph "Type-Specific Readers"
        RBOOL["readBooleanFromConfigFile()"]
        RSTR["readStringFromConfigFile()"]
        RNUM["readNumericFromConfigFile()"]
    end
    
    subgraph "Saving Process"
        SAVE["saveConfiguration()"]
        WRITE["Type-Specific Write Methods"]
    end
    
    subgraph "Type-Specific Writers"
        WBOOL["saveBooleanToConfigFile()"]
        WSTR["saveStringToConfigFile()"]
        WNUM["saveNumericToConfigFile()"]
    end
    
    CTOR --> INIT
    INIT --> PATH
    PATH --> LOAD
    
    LOAD --> ITER
    ITER --> TYPE
    TYPE --> READ
    
    READ --> RBOOL
    READ --> RSTR
    READ --> RNUM
    
    SAVE --> WRITE
    WRITE --> WBOOL
    WRITE --> WSTR
    WRITE --> WNUM
```

Sources: [Scylla/ConfigurationHolder.cpp:32-48](), [Scylla/ConfigurationHolder.cpp:50-69]()

## File-Based Persistence

Configuration data is persisted using the Windows INI file format through the `GetPrivateProfileString` and `WritePrivateProfileString` APIs. All configuration values are stored under the section name `SCYLLA_CONFIG`.

### Configuration File Structure

The configuration file follows standard INI format:

```ini
[SCYLLA_CONFIG]
USE_PE_HEADER_FROM_DISK=1
DEBUG_PRIVILEGE=0
CREATE_BACKUP=1
IAT_SECTION_NAME=.scylla
UPDATE_HEADER_CHECKSUM=1
```

### File Path Construction

The configuration file is located using `buildConfigFilePath()`, which:

1. Retrieves the current module's file path using `GetModuleFileName`
2. Removes the filename component using `PathRemoveFileSpec`
3. Appends the specified configuration filename using `PathAppend`

Sources: [Scylla/ConfigurationHolder.cpp:193-209]()

## Data Type Handling

The configuration system supports four data types with specialized serialization methods for each type.

### Type-Specific Serialization Methods

```mermaid
flowchart TD
    subgraph "Configuration Types"
        BOOL["Configuration::Boolean"]
        STR["Configuration::String"]
        DEC["Configuration::Decimal"]
        HEX["Configuration::Hexadecimal"]
    end
    
    subgraph "Read Methods"
        RBOOL["readBooleanFromConfigFile()"]
        RSTR["readStringFromConfigFile()"]
        RNUM_DEC["readNumericFromConfigFile(base=10)"]
        RNUM_HEX["readNumericFromConfigFile(base=16)"]
    end
    
    subgraph "Write Methods"
        WBOOL["saveBooleanToConfigFile()"]
        WSTR["saveStringToConfigFile()"]
        WNUM_DEC["saveNumericToConfigFile(base=10)"]
        WNUM_HEX["saveNumericToConfigFile(base=16)"]
    end
    
    subgraph "Windows APIs"
        GPI["GetPrivateProfileInt"]
        GPS["GetPrivateProfileString"]
        WPS["WritePrivateProfileString"]
    end
    
    BOOL --> RBOOL
    STR --> RSTR
    DEC --> RNUM_DEC
    HEX --> RNUM_HEX
    
    BOOL --> WBOOL
    STR --> WSTR
    DEC --> WNUM_DEC
    HEX --> WNUM_HEX
    
    RBOOL --> GPI
    RSTR --> GPS
    RNUM_DEC --> GPS
    RNUM_HEX --> GPS
    
    WBOOL --> WPS
    WSTR --> WPS
    WNUM_DEC --> WPS
    WNUM_HEX --> WPS
```

### Boolean Configuration Handling

Boolean values are stored as "1" for true and "0" for false. The `readBooleanFromConfigFile` method uses `GetPrivateProfileInt` to retrieve the value and converts any non-zero value to true.

### String Configuration Handling

String values are stored directly in the INI file. The `readStringFromConfigFile` method uses a buffer size of `Configuration::CONFIG_STRING_LENGTH` to read string values.

### Numeric Configuration Handling

Numeric values support both decimal and hexadecimal formats. The base parameter determines the parsing and formatting behavior:
- Decimal values use base 10 with `PRINTF_INTEGER` format
- Hexadecimal values use base 16 with `PRINTF_DWORD_PTR_FULL` format

Sources: [Scylla/ConfigurationHolder.cpp:145-157](), [Scylla/ConfigurationHolder.cpp:126-143](), [Scylla/ConfigurationHolder.cpp:91-123]()

## API and Usage Patterns

The `ConfigurationHolder` class provides a simple interface for accessing configuration values through operator overloading and direct methods.

### Configuration Access Interface

```mermaid
classDiagram
    class ConfigurationHolder {
        -map~ConfigOption,Configuration~ config
        -WCHAR configPath[MAX_PATH]
        +ConfigurationHolder(fileName)
        +loadConfiguration() bool
        +saveConfiguration() bool
        +operator[](ConfigOption) Configuration&
        +operator[](ConfigOption) const Configuration&
        -buildConfigFilePath(fileName) bool
        -loadConfig(Configuration&) bool
        -saveConfig(Configuration&) bool
    }
    
    class Configuration {
        +getName() WCHAR*
        +getType() ConfigurationType
        +isTrue() bool
        +setBool(bool)
        +getString() WCHAR*
        +setString(WCHAR*)
        +getNumeric() DWORD_PTR
        +setNumeric(DWORD_PTR)
    }
    
    ConfigurationHolder --> Configuration : manages
```

The primary access pattern uses the subscript operator to retrieve configuration objects:

```cpp
ConfigurationHolder config(L"config.ini");
config.loadConfiguration();

// Access boolean configuration
bool useDebugPrivilege = config[DEBUG_PRIVILEGE].isTrue();

// Access string configuration  
const WCHAR* sectionName = config[IAT_SECTION_NAME].getString();
```

Sources: [Scylla/ConfigurationHolder.cpp:71-89]()

---

# Page: XML Import and Export

# XML Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla/TreeImportExport.cpp](Scylla/TreeImportExport.cpp)
- [Scylla/TreeImportExport.h](Scylla/TreeImportExport.h)

</details>



## Purpose and Scope

The XML Import and Export system provides serialization capabilities for Scylla's import tree data, allowing users to save and restore import analysis results. This system enables persistence of import reconstruction work, sharing of analysis configurations between sessions, and backup of complex import tree modifications.

For information about the underlying import data structures and tree management, see [Import Handling and Tree Management](#6.2). For details about the configuration system that manages general application settings, see [Configuration Management](#10.1).

## System Overview

The XML serialization system is centered around the `TreeImportExport` class, which handles bidirectional conversion between Scylla's in-memory import data structures and XML format. The system serializes complete import analysis sessions including target process information, module lists, and individual import entries with their metadata.

```mermaid
graph TB
    UI[MainGui] --> TIE[TreeImportExport]
    TIE --> XML[XML File]
    TIE --> IH[ImportsHandling]
    
    subgraph "Data Structures"
        MLT[std::map ImportModuleThunk] --> IMT[ImportModuleThunk]
        IMT --> TL[thunkList]
        TL --> IT[ImportThunk]
    end
    
    subgraph "Target Information"
        PI[Process Info]
        OEP[OEP Address]
        IAT[IAT Address]
        IATS[IAT Size]
    end
    
    IH --> MLT
    TIE --> PI
    TIE --> OEP
    TIE --> IAT
    TIE --> IATS
```

Sources: [Scylla/TreeImportExport.h:1-43](), [Scylla/TreeImportExport.cpp:1-302]()

## XML Schema Structure

The XML output follows a hierarchical structure that mirrors Scylla's import data organization. The root element contains target process metadata, with nested module and import elements preserving the complete import tree structure.

```mermaid
graph TD
    ROOT["target"] --> MODULES["module (multiple)"]
    MODULES --> IMPORTS["import_valid / import_invalid"]
    
    ROOT --> ATTR1["filename attribute"]
    ROOT --> ATTR2["oep_va attribute"] 
    ROOT --> ATTR3["iat_va attribute"]
    ROOT --> ATTR4["iat_size attribute"]
    
    MODULES --> MATTR1["filename attribute"]
    MODULES --> MATTR2["first_thunk_rva attribute"]
    
    IMPORTS --> IATTR1["name attribute"]
    IMPORTS --> IATTR2["ordinal attribute"]
    IMPORTS --> IATTR3["hint attribute"]
    IMPORTS --> IATTR4["suspect attribute"]
    IMPORTS --> IATTR5["iat_rva attribute"]
    IMPORTS --> IATTR6["address_va attribute"]
```

### XML Element Structure

| Element | Attributes | Purpose |
|---------|------------|---------|
| `target` | `filename`, `oep_va`, `iat_va`, `iat_size` | Root element containing process metadata |
| `module` | `filename`, `first_thunk_rva` | Module container with DLL name and thunk location |
| `import_valid` | `name`, `ordinal`, `hint`, `suspect`, `iat_rva`, `address_va` | Valid import entry with full metadata |
| `import_invalid` | `iat_rva`, `address_va` | Invalid import entry with minimal data |

Sources: [Scylla/TreeImportExport.cpp:58-71](), [Scylla/TreeImportExport.cpp:125-136](), [Scylla/TreeImportExport.cpp:138-172]()

## Export Process

The export operation converts in-memory import data to XML format through the `exportTreeList` method. The process creates a structured XML document with target information and recursively serializes all modules and their associated import entries.

```mermaid
flowchart TD
    START[exportTreeList] --> DOC[Create TiXmlDocument]
    DOC --> DECL[Add XML Declaration]
    DECL --> ROOT[Create target root element]
    ROOT --> TARGET[setTargetInformation]
    TARGET --> MODULES[addModuleListToRootElement]
    
    MODULES --> ITERATE[Iterate moduleList]
    ITERATE --> MODXML[getModuleXmlElement]
    MODXML --> THUNKS[Iterate thunkList]
    THUNKS --> IMPXML[getImportXmlElement]
    IMPXML --> LINK[Link to module]
    LINK --> NEXT{More imports?}
    NEXT -->|Yes| THUNKS
    NEXT -->|No| NEXTMOD{More modules?}
    NEXTMOD -->|Yes| ITERATE
    NEXTMOD -->|No| SAVE[saveXmlToFile]
    SAVE --> END[Return success]
```

The export process handles both valid and invalid imports differently, creating `import_valid` elements for resolved imports with complete metadata, and `import_invalid` elements for unresolved entries containing only address information.

Sources: [Scylla/TreeImportExport.cpp:11-27](), [Scylla/TreeImportExport.cpp:102-123]()

## Import Process

The import operation reconstructs in-memory data structures from XML files through the `importTreeList` method. The system parses the XML structure and populates the import tree with validated data, ensuring type safety through conversion utilities.

```mermaid
flowchart TD
    START[importTreeList] --> CLEAR[Clear moduleList]
    CLEAR --> LOAD[readXmlFile]
    LOAD --> CHECK{Valid XML?}
    CHECK -->|No| ERROR[Log error & return false]
    CHECK -->|Yes| GETTARGET[Get target element]
    GETTARGET --> PARSE[Parse target attributes]
    PARSE --> OEP[Extract addressOEP]
    OEP --> IAT[Extract addressIAT]
    IAT --> SIZE[Extract sizeIAT]
    SIZE --> MODULES[parseAllElementModules]
    MODULES --> SUCCESS[Return true]
```

The import parser validates XML structure and gracefully handles missing or malformed data by using default values and logging errors through the Scylla logging system.

Sources: [Scylla/TreeImportExport.cpp:29-56](), [Scylla/TreeImportExport.cpp:237-256](), [Scylla/TreeImportExport.cpp:258-301]()

## Data Type Conversion System

The `TreeImportExport` class includes a comprehensive set of conversion utilities that handle serialization between native C++ types and their XML string representations. These converters ensure proper formatting and parsing across different architectures.

| Conversion Method | Purpose | Format |
|-------------------|---------|---------|
| `ConvertDwordPtrToString` | Address serialization | Hexadecimal with architecture-specific width |
| `ConvertStringToDwordPtr` | Address parsing | Handles both 32-bit and 64-bit addresses |
| `ConvertWordToString` | Ordinal/hint serialization | 4-digit uppercase hexadecimal |
| `ConvertStringToWord` | Ordinal/hint parsing | Hexadecimal to 16-bit integer |
| `ConvertBoolToString` | Boolean serialization | "1" for true, "0" for false |
| `ConvertStringToBool` | Boolean parsing | "1" interpreted as true |

The conversion system uses architecture-aware formatting, automatically adjusting address width based on the target platform (32-bit vs 64-bit) using conditional compilation directives.

Sources: [Scylla/TreeImportExport.cpp:174-235]()

## Integration with Import Management

The XML serialization system integrates with Scylla's broader import management infrastructure, particularly the `ImportsHandling` system and the main GUI. The `TreeImportExport` class operates on the standard import data structures used throughout the application.

```mermaid
graph LR
    MG[MainGui] --> IH[ImportsHandling]
    IH --> MLT["std::map<DWORD_PTR, ImportModuleThunk>"]
    MLT --> TIE[TreeImportExport]
    TIE --> TXML[TinyXML Library]
    
    subgraph "File Operations"
        TXML --> SAVE[saveXmlToFile]
        TXML --> READ[readXmlFile]
        SAVE --> FS[File System]
        READ --> FS
    end
    
    subgraph "Data Structures"
        MLT --> IMT[ImportModuleThunk]
        IMT --> THUNKS["std::map<DWORD_PTR, ImportThunk>"]
    end
```

The system preserves complete import tree state including module names, thunk locations, API addresses, ordinals, hints, and validity flags. This enables full restoration of import analysis sessions without data loss.

Sources: [Scylla/TreeImportExport.h:14-15](), [Scylla/TreeImportExport.cpp:73-100]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Scylla.sln](Scylla.sln)
- [Scylla/Scylla.vcxproj](Scylla/Scylla.vcxproj)
- [Scylla/Scylla.vcxproj.filters](Scylla/Scylla.vcxproj.filters)
- [tinyxml/tinyxml.vcxproj](tinyxml/tinyxml.vcxproj)
- [tinyxml/tinyxml.vcxproj.filters](tinyxml/tinyxml.vcxproj.filters)
- [tinyxml/tinyxml.vcxproj.user](tinyxml/tinyxml.vcxproj.user)

</details>



This document provides comprehensive information for developers working on the Scylla codebase, covering project structure, build system configuration, code organization patterns, and development workflows. For information about the overall system architecture and component interactions, see [Core Architecture](#3). For user-facing build instructions and basic usage, see [Getting Started](#2).

## Project Structure and Organization

Scylla is organized as a Visual Studio solution with three main projects that work together to provide the complete reverse engineering toolkit.

### Solution Architecture

```mermaid
graph TB
    subgraph "Scylla.sln"
        SP["Scylla Project<br/>{710434C9-FC4B-4F1D-B318-E10ADC78499F}"]
        DP["diStorm Project<br/>{A4B94DE4-BE0E-4E7D-95E7-7B84E6F117A1}"]
        TP["tinyxml Project<br/>{187A751B-B47D-4A95-9F24-55D3D7ABB570}"]
    end
    
    subgraph "Build Dependencies"
        SP --> DP
        SP --> TP
        DP --> DL["diStorm.lib"]
        TP --> TL["tinyxml.lib"]
        DL --> SE["Scylla.exe"]
        TL --> SE
    end
    
    subgraph "External Dependencies"
        WTL["WTL\\Include<br/>Windows Template Library"]
        WTL --> SP
    end
    
    subgraph "Build Configurations"
        subgraph "Platforms"
            W32["Win32"]
            X64["x64"]
        end
        subgraph "Configurations"
            DBG["Debug"]
            REL["Release"]
        end
    end
    
    SP --> W32
    SP --> X64
    SP --> DBG
    SP --> REL
```

**Sources:** [Scylla.sln:1-52](), [Scylla/Scylla.vcxproj:2-25](), [Scylla/Scylla.vcxproj:71-86]()

### File Organization Structure

The main Scylla project follows a logical organization pattern that separates GUI components from core functionality:

```mermaid
graph TB
    subgraph "Scylla Project Files"
        subgraph "Source Files"
            SGUI["Source Files\\GUI"]
            SHELP["Source Files\\Helper"] 
            SCORE["Source Files\\Core"]
        end
        
        subgraph "Header Files"
            HGUI["Header Files\\GUI"]
            HHELP["Header Files\\Helper"]
            HCORE["Header Files\\Core"]
        end
        
        subgraph "Resource Files"
            RF["Resource Files"]
        end
    end
    
    subgraph "GUI Components"
        SGUI --> MG["MainGui.cpp"]
        SGUI --> AG["AboutGui.cpp"]
        SGUI --> OG["OptionsGui.cpp"]
        SGUI --> PDG["PickDllGui.cpp"]
        SGUI --> DSG["DisassemblerGui.cpp"]
        SGUI --> DMG["DumpMemoryGui.cpp"]
        SGUI --> IH["ImportsHandling.cpp"]
        SGUI --> SC["Scylla.cpp"]
        SGUI --> LOG["Logger.cpp"]
    end
    
    subgraph "Core Engine"
        SCORE --> AR["ApiReader.cpp"]
        SCORE --> PAH["ProcessAccessHelp.cpp"]
        SCORE --> IAS["IATSearch.cpp"]
        SCORE --> PP["PeParser.cpp"]
        SCORE --> IR["ImportRebuilder.cpp"]
        SCORE --> PL["ProcessLister.cpp"]
        SCORE --> DIP["DllInjectionPlugin.cpp"]
        SCORE --> PLG["PluginLoader.cpp"]
        SCORE --> CFG["ConfigurationHolder.cpp"]
    end
    
    subgraph "Helper Utilities"
        SHELP --> DNR["DeviceNameResolver.cpp"]
    end
    
    subgraph "Resources"
        RF --> RC["MainGui.rc"]
        RF --> ICO["*.ico files"]
    end
```

**Sources:** [Scylla/Scylla.vcxproj.filters:22-125](), [Scylla/Scylla.vcxproj:178-211]()

## Build System Configuration

### Compiler and Platform Settings

Scylla uses Visual Studio's MSBuild system with specific configurations optimized for reverse engineering tool development:

| Configuration | Platform Toolset | Runtime Library | Optimization | Debug Info |
|---------------|------------------|-----------------|--------------|------------|
| Debug\|Win32  | v90              | MultiThreadedDebug | Disabled | Full |
| Debug\|x64    | Default          | MultiThreadedDebug | Disabled | Full |
| Release\|Win32| v90              | MultiThreaded | MaxSpeed | None |
| Release\|x64  | Default          | MultiThreaded | MaxSpeed | None |

**Sources:** [Scylla/Scylla.vcxproj:27-50](), [Scylla/Scylla.vcxproj:87-177]()

### Dependency Configuration

The build system is configured with specific include paths and library dependencies:

```mermaid
graph LR
    subgraph "Include Paths"
        WTL["$(SolutionDir)WTL\\Include"]
        TXML["$(SolutionDir)tinyxml"]
        DIST["$(SolutionDir)diStorm\\include"]
    end
    
    subgraph "Library Dependencies"
        DLIB["$(SolutionDir)$(Platform)\\$(Configuration)\\diStorm.lib"]
        TLIB["$(SolutionDir)$(Platform)\\$(Configuration)\\tinyxml.lib"]
    end
    
    subgraph "Manifest Dependencies"
        COMCTL["Microsoft.Windows.Common-Controls v6.0.0.0"]
    end
    
    subgraph "Scylla Build"
        COMP["Compiler"]
        LINK["Linker"]
    end
    
    WTL --> COMP
    TXML --> COMP
    DIST --> COMP
    
    DLIB --> LINK
    TLIB --> LINK
    COMCTL --> LINK
    
    COMP --> LINK
```

**Sources:** [Scylla/Scylla.vcxproj:71-86](), [Scylla/Scylla.vcxproj:94-142]()

### Preprocessor Definitions

The build system uses these key preprocessor definitions:

- **Debug builds**: `WIN32`, `_DEBUG`, `_WINDOWS`
- **Release builds**: `WIN32`, `NDEBUG`, `_WINDOWS`
- **Character set**: Unicode throughout all configurations

**Sources:** [Scylla/Scylla.vcxproj:93-131]()

## Code Organization Patterns

### Component Classification System

Scylla's codebase follows a clear separation of concerns with three main component categories:

```mermaid
graph TB
    subgraph "Application Entry Points"
        MAIN["main.cpp<br/>Application Bootstrap"]
        SCYLLA["Scylla.cpp<br/>Global Orchestrator"]
    end
    
    subgraph "User Interface Layer"
        MAINGUI["MainGui.cpp<br/>Primary Interface"]
        OPTGUI["OptionsGui.cpp<br/>Configuration Dialog"]
        PICKDLL["PickDllGui.cpp<br/>DLL Selection"]
        ABOUT["AboutGui.cpp<br/>Information Dialog"]
        DISASM["DisassemblerGui.cpp<br/>Code Analysis"]
        DUMPMEM["DumpMemoryGui.cpp<br/>Memory Operations"]
        DUMPSEC["DumpSectionGui.cpp<br/>Section Operations"]
        PICKAPI["PickApiGui.cpp<br/>API Selection"]
        DONATE["DonateGui.cpp<br/>Support Dialog"]
    end
    
    subgraph "Core Analysis Engine"
        PROCHELP["ProcessAccessHelp.cpp<br/>Memory & Process Access"]
        APIREADER["ApiReader.cpp<br/>API Resolution"]
        IATSEARCH["IATSearch.cpp<br/>IAT Discovery"]
        IATREF["IATReferenceScan.cpp<br/>Reference Analysis"]
        PEPARSER["PeParser.cpp<br/>PE File Parsing"]
        IMPORTREB["ImportRebuilder.cpp<br/>IAT Reconstruction"]
        PROCLIST["ProcessLister.cpp<br/>Process Enumeration"]
    end
    
    subgraph "Plugin and Extension System"
        PLUGLOAD["PluginLoader.cpp<br/>Plugin Discovery"]
        DLLINJ["DllInjection.cpp<br/>Injection Core"]
        DLLINJPLUG["DllInjectionPlugin.cpp<br/>Plugin Execution"]
    end
    
    subgraph "Data Management"
        IMPHANDLE["ImportsHandling.cpp<br/>Import Tree Management"]
        TREEEXP["TreeImportExport.cpp<br/>XML Serialization"]
        CONFHOLD["ConfigurationHolder.cpp<br/>Settings Management"]
        CONFIG["Configuration.cpp<br/>Config Structures"]
    end
    
    subgraph "Utility Services"
        LOGGER["Logger.cpp<br/>Logging System"]
        DEVNAME["DeviceNameResolver.cpp<br/>Device Path Resolution"]
        STRCONV["StringConversion.cpp<br/>String Utilities"]
        NATIVEAPI["NativeWinApi.cpp<br/>Native API Wrappers"]
        SYSINFO["SystemInformation.cpp<br/>System Detection"]
        ARCH["Architecture.cpp<br/>Architecture Handling"]
        FUNCEXP["FunctionExport.cpp<br/>DLL Export Interface"]
    end
    
    MAIN --> SCYLLA
    SCYLLA --> MAINGUI
    MAINGUI --> PROCHELP
    MAINGUI --> IMPHANDLE
    PROCHELP --> APIREADER
    IMPHANDLE --> TREEEXP
```

**Sources:** [Scylla/Scylla.vcxproj.filters:30-125](), [Scylla/Scylla.vcxproj:178-211]()

### Header File Organization

The header files mirror the source file organization and follow consistent naming conventions:

| Component Category | Header Pattern | Example Headers |
|-------------------|----------------|-----------------|
| GUI Components | `*Gui.h` | `MainGui.h`, `OptionsGui.h`, `PickDllGui.h` |
| Core Analysis | Descriptive names | `ProcessAccessHelp.h`, `ApiReader.h`, `IATSearch.h` |
| Data Structures | Structural names | `Thunks.h`, `Configuration.h` |
| Utilities | Helper names | `Logger.h`, `StringConversion.h`, `multitree.h` |
| Third-party | External names | `hexedit.h` |

**Sources:** [Scylla/Scylla.vcxproj:212-248](), [Scylla/Scylla.vcxproj.filters:127-232]()

## Development Entry Points

### Primary Application Flow

For developers new to the codebase, understanding the main execution flow is crucial:

```mermaid
sequenceDiagram
    participant M as "main.cpp"
    participant S as "Scylla class"
    participant MG as "MainGui class"
    participant PAH as "ProcessAccessHelp"
    participant CH as "ConfigurationHolder"
    
    M->>S: initializeScylla()
    S->>CH: loadConfiguration()
    S->>PAH: initialize()
    S->>MG: create window
    MG->>MG: initializeGUI()
    MG->>PAH: setupProcessAccess()
    
    Note over M,CH: Application ready for user interaction
    
    MG->>PAH: attachToProcess()
    PAH->>MG: processAttached()
    MG->>S: beginAnalysis()
```

**Sources:** Based on class relationships documented in architectural diagrams

### Key Extension Points

Developers looking to extend Scylla functionality should focus on these key interfaces:

| Extension Area | Primary Classes | Entry Methods |
|----------------|-----------------|---------------|
| New GUI Dialogs | Inherit from WTL dialog classes | `DoModal()`, message handlers |
| Process Analysis | `ProcessAccessHelp`, `ApiReader` | `readMemory()`, `resolveApi()` |
| Import Processing | `ImportsHandling`, `ImportRebuilder` | `addImport()`, `rebuildImportTable()` |
| Plugin Development | `PluginLoader`, `DllInjectionPlugin` | `loadPlugin()`, `executePlugin()` |
| File Format Support | `PeParser` | `parseHeaders()`, `dumpProcess()` |

**Sources:** [Scylla/Scylla.vcxproj:178-211]()

## Development Workflow

### Build Process

The recommended build workflow follows this sequence:

1. **Clean Solution**: Remove all intermediate files
2. **Build Dependencies**: Ensure `tinyxml` and `diStorm` build successfully
3. **Build Main Project**: Compile Scylla with dependency libraries
4. **Verify Output**: Check for proper executable generation and manifest embedding

The build system generates these key outputs:

| Configuration | Output Location | Additional Files |
|---------------|-----------------|------------------|
| Debug\|Win32 | `Win32\Debug\Scylla.exe` | `.map`, `.pdb` files |
| Release\|Win32 | `Win32\Release\Scylla.exe` | `.map` file only |
| Debug\|x64 | `x64\Debug\Scylla.exe` | `.map`, `.pdb` files |
| Release\|x64 | `x64\Release\Scylla.exe` | `.map` file only |

**Sources:** [Scylla/Scylla.vcxproj:67-86](), [Scylla/Scylla.vcxproj:101-175]()

### Code Style and Conventions

Based on the existing codebase structure, developers should follow these patterns:

- **File naming**: Pascal case for classes (`MainGui.cpp`), descriptive names for utilities
- **Class organization**: Separate header and implementation files consistently
- **Resource management**: Use RAII patterns, especially for process handles and memory
- **Error handling**: Leverage the `Logger` class for consistent error reporting
- **Configuration**: Use `ConfigurationHolder` for persistent settings

**Sources:** [Scylla/Scylla.vcxproj.filters:1-252]()