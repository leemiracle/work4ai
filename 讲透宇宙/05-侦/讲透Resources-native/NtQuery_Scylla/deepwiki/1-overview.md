<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 1 Overview · fetched 2026-11-16 -->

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

