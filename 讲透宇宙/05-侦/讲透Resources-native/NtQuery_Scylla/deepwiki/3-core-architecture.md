<!-- source: DeepWiki mcp.deepwiki.com · repo NtQuery/Scylla · page 3 Core Architecture · fetched 2026-11-16 -->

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

