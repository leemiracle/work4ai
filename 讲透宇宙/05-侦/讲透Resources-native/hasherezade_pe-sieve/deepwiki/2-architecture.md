<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/pe_sieve_types.h](include/pe_sieve_types.h)
- [main.cpp](main.cpp)
- [pe_sieve.cpp](pe_sieve.cpp)
- [pe_sieve.h](pe_sieve.h)
- [scanners/scanner.cpp](scanners/scanner.cpp)

</details>



This document describes the overall system architecture of PE-sieve, including its core components, data flow, and how the various subsystems interact to provide process scanning functionality. For detailed information about individual scanner implementations, see [Scanner System](#3). For API usage details, see [API Reference](#9).

## System Overview

PE-sieve is architected as a modular malware detection system that can be built as either a standalone executable or a library (DLL/static). The system follows a pipeline architecture where a central orchestrator (`ProcessScanner`) coordinates multiple specialized scanning modules to analyze different aspects of a target process.

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main()"]
        API["scan_and_dump()"]
        DLL["pe_sieve_api.cpp"]
    end
    
    subgraph "Core Orchestration"
        PS["ProcessScanner"]
        OPEN["open_process()"]
    end
    
    subgraph "Specialized Scanners"
        HS["HeadersScanner"]
        CS["CodeScanner"] 
        IS["IATScanner"]
        WS["WorkingSetScanner"]
        AS["ArtefactScanner"]
        TS["ThreadScanner"]
        MS["MappingScanner"]
    end
    
    subgraph "Data Management"
        MD["ModuleData"]
        RMD["RemoteModuleData"]
        MPD["MemPageData"]
    end
    
    subgraph "Post-Processing"
        RD["ResultsDumper"]
        PR["PeReconstructor"]
        IR["ImpReconstructor"]
    end
    
    MAIN --> API
    DLL --> API
    API --> OPEN
    OPEN --> PS
    
    PS --> HS
    PS --> CS
    PS --> IS
    PS --> WS
    PS --> AS
    PS --> TS
    PS --> MS
    
    MD --> HS
    MD --> CS
    MD --> IS
    RMD --> HS
    RMD --> CS
    RMD --> IS
    MPD --> WS
    MPD --> AS
    
    PS --> RD
    RD --> PR
    RD --> IR
```

Sources: [main.cpp:1-100](), [pe_sieve.h:1-33](), [pe_sieve.cpp:198-272](), [scanners/scanner.cpp:82-296]()

## Core Components

### Main Entry Points

PE-sieve provides multiple entry points depending on how it's built and used:

| Component | File | Purpose |
|-----------|------|---------|
| `main()` | [main.cpp:48-100]() | Standalone executable entry point |
| `scan_and_dump()` | [pe_sieve.cpp:198-272]() | Primary API function for all builds |
| DLL exports | [pe_sieve_api.cpp]() | Library interface for external integration |

### Central Orchestrator

The `ProcessScanner` class serves as the central orchestrator that coordinates all scanning activities:

```mermaid
graph TD
    PS["ProcessScanner"] --> SM["scanModules()"]
    PS --> SWS["scanWorkingSet()"]  
    PS --> SIATS["scanModulesIATs()"]
    PS --> ST["scanThreads()"]
    
    SM --> SFH["scanForHollows()"]
    SM --> SFHK["scanForHooks()"] 
    SM --> SFMM["scanForMappingMismatch()"]
    
    SWS --> WSS["WorkingSetScanner"]
    SIATS --> ISIATS["scanForIATHooks()"]
    ST --> TSS["ThreadScanner"]
    
    PS --> RHT["resolveHooksTargets()"]
    PS --> FDR["filterDotNetReport()"]
```

Sources: [scanners/scanner.cpp:230-296](), [scanners/scanner.cpp:350-436]()

### Process Access Layer

Process access is abstracted through a set of utility functions that handle different access modes:

```mermaid
graph LR
    OP["open_process()"] --> BA["basic_access"]
    OP --> RA["reflection_access"]
    OP --> IC["is_scanner_compatible()"]
    
    BA --> PH["PROCESS_HANDLE"]
    RA --> PH
    
    PH --> PR["make_process_reflection()"]
    PR --> CPH["cloned_process_handle"]
    
    PH --> PS["ProcessScanner"]
    CPH --> PS
```

Sources: [pe_sieve.cpp:65-116](), [utils/process_reflection.cpp]()

## Data Flow Architecture

The scanning process follows a structured data flow from process access through analysis to reporting:

```mermaid
graph TD
    subgraph "Input Phase"
        ARGS["t_params"]
        PID["Process ID"]
    end
    
    subgraph "Access Phase" 
        OH["open_process()"]
        REFL["make_process_reflection()"]
    end
    
    subgraph "Data Acquisition"
        ENUM["enum_modules()"]
        WE["enum_workingset()"]
        MD["ModuleData.loadOriginal()"]
        RMD["RemoteModuleData"]
    end
    
    subgraph "Analysis Phase"
        HS["Headers Analysis"]
        CS["Code Analysis"] 
        IS["IAT Analysis"]
        WS["WorkingSet Analysis"]
        TS["Thread Analysis"]
    end
    
    subgraph "Reporting Phase"
        PSR["ProcessScanReport"]
        MSR["ModuleScanReport[]"]
        RF["report filtering"]
    end
    
    subgraph "Output Phase"
        RD["ResultsDumper"]
        JSON["JSON Report"]
        DUMPS["PE Dumps"]
        MINI["Minidumps"]
    end
    
    ARGS --> OH
    PID --> OH
    OH --> REFL
    OH --> ENUM
    ENUM --> MD
    ENUM --> RMD
    REFL --> WE
    
    MD --> HS
    RMD --> HS
    MD --> CS
    RMD --> CS
    MD --> IS
    RMD --> IS
    WE --> WS
    WE --> TS
    
    HS --> MSR
    CS --> MSR
    IS --> MSR
    WS --> MSR
    TS --> MSR
    MSR --> PSR
    PSR --> RF
    
    RF --> RD
    RD --> JSON
    RD --> DUMPS
    RD --> MINI
```

Sources: [pe_sieve.cpp:198-272](), [scanners/scanner.cpp:230-296](), [postprocessors/results_dumper.cpp]()

## Scanner Integration Pattern

All specialized scanners follow a consistent integration pattern with the `ProcessScanner`:

```mermaid
graph TB
    subgraph "Scanner Interface Pattern"
        PS["ProcessScanner"] --> SS["SpecializedScanner"]
        SS --> SR["scanRemote()"]
        SR --> MSR["ModuleScanReport*"]
        MSR --> PSR["ProcessScanReport.appendReport()"]
    end
    
    subgraph "Concrete Scanner Types"
        HS_IMPL["HeadersScanner::scanRemote()"]
        CS_IMPL["CodeScanner::scanRemote()"]
        IS_IMPL["IATScanner::scanRemote()"]
        WS_IMPL["WorkingSetScanner::scanRemote()"]
        TS_IMPL["ThreadScanner::scanRemote()"]
    end
    
    SR --> HS_IMPL
    SR --> CS_IMPL
    SR --> IS_IMPL
    SR --> WS_IMPL
    SR --> TS_IMPL
```

Sources: [scanners/scanner.cpp:92-162](), [scanners/module_scanner.h](), [scanners/process_feature_scanner.h]()

## Build System Architecture

PE-sieve supports multiple build configurations through CMake:

```mermaid
graph TB
    subgraph "Build Configurations"
        CMAKE["CMakeLists.txt"]
        EXE_BUILD["Executable Build"]
        DLL_BUILD["DLL Build"] 
        LIB_BUILD["Static Library Build"]
    end
    
    subgraph "Core Dependencies"
        PECONV["libpeconv"]
        SIGFIND["sig_finder"]
        PARAMKIT["paramkit"]
    end
    
    subgraph "Build Products"
        EXE["pe-sieve.exe"]
        DLL["pe-sieve.dll"]  
        LIB["pe-sieve.lib"]
    end
    
    subgraph "Source Organization"
        SCANNERS["scanners/"]
        UTILS["utils/"]
        POSTPROC["postprocessors/"]
        STATS["stats/"]
    end
    
    CMAKE --> EXE_BUILD
    CMAKE --> DLL_BUILD
    CMAKE --> LIB_BUILD
    
    PECONV --> EXE_BUILD
    PECONV --> DLL_BUILD
    PECONV --> LIB_BUILD
    
    SIGFIND --> EXE_BUILD
    SIGFIND --> DLL_BUILD
    SIGFIND --> LIB_BUILD
    
    PARAMKIT --> EXE_BUILD
    
    EXE_BUILD --> EXE
    DLL_BUILD --> DLL
    LIB_BUILD --> LIB
    
    SCANNERS --> CMAKE
    UTILS --> CMAKE
    POSTPROC --> CMAKE
    STATS --> CMAKE
```

Sources: [CMakeLists.txt:1-344](), [CMakeLists.txt:67-84](), [CMakeLists.txt:258-294]()

## Memory Management Strategy

PE-sieve employs a careful memory management strategy to handle process data safely:

```mermaid
graph LR
    subgraph "Original Process Data"
        OPH["Original Process Handle"]
        MD["ModuleData"]
        OFILE["Original PE File"]
    end
    
    subgraph "Remote Process Data"
        RPH["Remote Process Handle"] 
        RMD["RemoteModuleData"]
        RMEM["Remote Memory Copy"]
    end
    
    subgraph "Reflection Mode"
        CPH["Cloned Process Handle"]
        REFL["Process Reflection"]
        SAFE["Safe Memory Access"]
    end
    
    OPH --> MD
    MD --> OFILE
    
    RPH --> RMD
    RMD --> RMEM
    
    OPH --> CPH
    CPH --> REFL
    REFL --> SAFE
    SAFE --> RMD
```

Sources: [scanners/module_data.cpp](), [utils/process_reflection.cpp](), [scanners/scanner.cpp:227-235]()

---

