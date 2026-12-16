<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 3 Scanner System · fetched 2026-11-16 -->

# Scanner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/pe_sieve_types.h](include/pe_sieve_types.h)
- [scanners/scanner.cpp](scanners/scanner.cpp)

</details>



The Scanner System is the core modular architecture that enables PE-sieve to detect various types of code injection, process hollowing, and malware techniques. This document covers the scanner orchestration, specialized scanner components, and how they work together to provide comprehensive process analysis.

For detailed information about individual scanner implementations, see [Thread Scanner](#3.1), [Code Scanner](#3.4), [Hook Detection](#3.5), and other specialized scanner pages. For the overall scanning workflow, see [Scanning Workflow](#2.2).

## Scanner Architecture Overview

The scanner system is built around a modular architecture where the `ProcessScanner` class acts as the central orchestrator, coordinating multiple specialized scanners that each focus on specific malware detection techniques.

### Core Scanner Orchestration

```mermaid
graph TB
    subgraph "Scanner Entry Point"
        PS["ProcessScanner::scanRemote()"]
    end
    
    subgraph "Main Scanning Phases"
        SM["ProcessScanner::scanModules()"]
        SW["ProcessScanner::scanWorkingSet()"]
        SIA["ProcessScanner::scanModulesIATs()"]
        ST["ProcessScanner::scanThreads()"]
    end
    
    subgraph "Specialized Scanners"
        HS["HeadersScanner"]
        CS["CodeScanner"]
        MS["MappingScanner"]
        IS["IATScanner"]
        WS["WorkingSetScanner"]
        TS["ThreadScanner"]
    end
    
    subgraph "Post-Processing"
        HTR["HookTargetResolver::resolveAllHooks()"]
        DNF["ProcessScanner::filterDotNetReport()"]
    end
    
    PS --> SM
    PS --> SW
    PS --> SIA
    PS --> ST
    
    SM --> HS
    SM --> CS
    SM --> MS
    SW --> WS
    SIA --> IS
    ST --> TS
    
    PS --> HTR
    PS --> DNF
```

Sources: [scanners/scanner.cpp:230-296]()

### Scanner Type Mapping

The following table shows how different malware techniques map to specific scanner implementations:

| Malware Technique | Primary Scanner | Supporting Scanners | Detection Method |
|------------------|----------------|-------------------|------------------|
| Process Hollowing | `HeadersScanner` | `MappingScanner` | PE header comparison |
| Inline Hooks | `CodeScanner` | `HookTargetResolver` | Byte-level code comparison |
| IAT Hooks | `IATScanner` | - | Import table validation |
| Shellcode Injection | `WorkingSetScanner` | `ThreadScanner` | Pattern matching & statistical analysis |
| Reflective DLL Loading | `WorkingSetScanner` | `HeadersScanner` | PE artifact detection |
| Process Doppelgänging | `MappingScanner` | `HeadersScanner` | File mapping validation |

Sources: [scanners/scanner.cpp:18-24](), [include/pe_sieve_types.h:76-101]()

## ProcessScanner Orchestration

The `ProcessScanner` class coordinates all scanning activities through its `scanRemote()` method, which executes scanning phases in a specific order to maximize detection accuracy.

### Scanner Initialization and Configuration

```mermaid
graph TD
    subgraph "ProcessScanner Construction"
        PC["ProcessScanner(HANDLE, bool, t_params)"]
        SI["symbols.InitSymbols()"]
        IM["ignoredModules validation"]
    end
    
    subgraph "Scan Configuration"
        ARGS["t_params args"]
        DEP["isDEP detection"]
        WOW64["isWow64 detection"]
        REFL["isReflection mode"]
    end
    
    subgraph "Scanner States"
        HANDLE["processHandle"]
        SYMBOLS["PESieve_symbols symbols"]
        IGNORED["ignoredModules list"]
    end
    
    PC --> SI
    PC --> IM
    ARGS --> DEP
    ARGS --> WOW64
    ARGS --> REFL
    
    SI --> SYMBOLS
    IM --> IGNORED
    DEP --> HANDLE
```

Sources: [scanners/scanner.cpp:82-90](), [scanners/scanner.cpp:232-241]()

### Scanning Phase Execution

The `ProcessScanner::scanRemote()` method executes four main scanning phases, each with error handling and performance tracking:

```mermaid
sequenceDiagram
    participant Main as "scanRemote()"
    participant Modules as "scanModules()"
    participant WorkingSet as "scanWorkingSet()" 
    participant IATs as "scanModulesIATs()"
    participant Threads as "scanThreads()"
    participant PostProc as "Post-Processing"
    
    Main->>Modules: "Scan all loaded modules"
    Modules-->>Main: "modulesScanned count"
    
    Main->>WorkingSet: "Scan memory regions"
    WorkingSet-->>Main: "regionsScanned count"
    
    alt args.iat enabled
        Main->>IATs: "Scan Import Address Tables"
        IATs-->>Main: "iatsScanned count"
    end
    
    alt args.threads enabled
        Main->>Threads: "Scan thread call stacks"
        Threads-->>Main: "threadsScanned count"
    end
    
    Main->>PostProc: "resolveHooksTargets()"
    Main->>PostProc: "filterDotNetReport()"
```

Sources: [scanners/scanner.cpp:244-295]()

## Specialized Scanner Integration

Each specialized scanner is designed to detect specific types of malware techniques while sharing common infrastructure for data access and reporting.

### Module-Based Scanner Pattern

Most scanners follow a common pattern for analyzing modules:

```mermaid
graph LR
    subgraph "Input Data"
        MD["ModuleData<br/>(original file)"]
        RMD["RemoteModuleData<br/>(memory content)"]
    end
    
    subgraph "Scanner Logic"
        SCAN["Scanner::scanRemote()"]
        COMPARE["Content Comparison"]
        ANALYZE["Analysis Logic"]
    end
    
    subgraph "Output"
        REPORT["ModuleScanReport"]
        STATUS["t_scan_status"]
    end
    
    MD --> SCAN
    RMD --> SCAN
    SCAN --> COMPARE
    COMPARE --> ANALYZE
    ANALYZE --> REPORT
    ANALYZE --> STATUS
```

Sources: [scanners/scanner.cpp:92-122](), [scanners/scanner.cpp:148-162]()

### Scanner Registration and Invocation

The `ProcessScanner` maintains different invocation patterns for different scanner types:

| Scanner Type | Invocation Method | Iteration Pattern |
|-------------|-------------------|------------------|
| `HeadersScanner` | Per-module | Via `scanModules()` loop |
| `CodeScanner` | Per-module | Via `scanModules()` loop |
| `MappingScanner` | Per-module | Via `scanModules()` loop |
| `IATScanner` | Per-module | Via `scanModulesIATs()` loop |
| `WorkingSetScanner` | Per-memory-region | Via `scanWorkingSet()` loop |
| `ThreadScanner` | Per-thread | Via `scanThreads()` loop |

Sources: [scanners/scanner.cpp:350-436](), [scanners/scanner.cpp:298-339](), [scanners/scanner.cpp:438-482](), [scanners/scanner.cpp:484-534]()

## Scan Status and Result Aggregation

The scanner system uses a unified status reporting mechanism where each scanner returns a `t_scan_status` value that gets aggregated into the final `ProcessScanReport`.

### Status Flow and Decision Logic

```mermaid
graph TD
    subgraph "Individual Scanner Results"
        SS1["Scanner1::scanRemote()<br/>returns t_scan_status"]
        SS2["Scanner2::scanRemote()<br/>returns t_scan_status"]
        SS3["Scanner3::scanRemote()<br/>returns t_scan_status"]
    end
    
    subgraph "Status Processing"
        GSS["ModuleScanReport::get_scan_status()"]
        AGG["ProcessScanReport::appendReport()"]
    end
    
    subgraph "Status Types"
        SNS["SCAN_NOT_SUSPICIOUS"]
        SSUS["SCAN_SUSPICIOUS"]
        SERR["SCAN_ERROR"]
    end
    
    SS1 --> GSS
    SS2 --> GSS
    SS3 --> GSS
    
    GSS --> AGG
    AGG --> SNS
    AGG --> SSUS
    AGG --> SERR
```

Sources: [scanners/scanner.cpp:116-121](), [scanners/scanner.cpp:142-145]()

### Error Handling and Resilience

The scanner system implements comprehensive error handling to ensure that failures in individual scanners don't prevent other scans from completing:

```mermaid
graph LR
    subgraph "Error Handling Strategy"
        TRY["try { scanner.scan() }"]
        CATCH["catch (std::exception& e)"]
        LOG["errorsStr << e.what()"]
        CONTINUE["Continue next scanner"]
    end
    
    subgraph "Failure Conditions"
        NONE["No scans successful"]
        PARTIAL["Some scans successful"]
        THROW["throw runtime_error"]
        RETURN["return ProcessScanReport"]
    end
    
    TRY --> CATCH
    CATCH --> LOG
    LOG --> CONTINUE
    
    CONTINUE --> NONE
    CONTINUE --> PARTIAL
    NONE --> THROW
    PARTIAL --> RETURN
```

Sources: [scanners/scanner.cpp:246-289]()

## Performance and Optimization

The scanner system includes several performance optimizations and monitoring capabilities:

### Scan Timing and Progress Tracking

```mermaid
graph TB
    subgraph "Performance Monitoring"
        START["GetTickCount() start"]
        PROGRESS["Progress indicators"]
        END["GetTickCount() end"]
        PRINT["print_scan_time()"]
    end
    
    subgraph "Optimization Features"
        CACHE["args.use_cache"]
        QUIET["args.quiet mode"]
        RUNNING["is_running() checks"]
    end
    
    START --> PROGRESS
    PROGRESS --> END
    END --> PRINT
    
    CACHE --> START
    QUIET --> PRINT
    RUNNING --> PROGRESS
```

Sources: [scanners/scanner.cpp:306-337](), [scanners/scanner.cpp:451-481](), [scanners/scanner.cpp:503-532]()

The scanner system provides the foundation for PE-sieve's malware detection capabilities through its modular, extensible architecture. Each specialized scanner can focus on its specific detection domain while the `ProcessScanner` orchestrator ensures comprehensive coverage and proper result aggregation.

Sources: [scanners/scanner.cpp:1-535](), [include/pe_sieve_types.h:1-174]()

---

